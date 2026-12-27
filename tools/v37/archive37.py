"""Replay the fixed 101-column activity model, including frozen stress checks.

Run from the project root, with v35+v36 caches. Pass --expected with the
directory containing activity-16.npz and activity-17.npz to verify both
development prediction vectors before running any stress checks.
"""
from datetime import datetime
import argparse, json, os, sys
from pathlib import Path
for env in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[env]='1'
sys.path.insert(0,str(Path('tools/v36').resolve()))

import numpy as np
from scipy.special import softmax
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
import week36 as week
import patch_order as patch
import sequence as seq
from filter37 import conditional,posterior
from build import BASE,PAIRS,index
from tally import metrics

KEY='extra_context-shrink-o0.33-T'
ORIGIN=datetime(2010,1,1)
def seconds(stamp):
    return int((datetime.strptime(stamp,'%y%m%d%H%M%S')-ORIGIN).total_seconds())

def archive(groups):
    # No label, identity, role or context filter. Preserve every archive timestamp.
    events={g:[] for g in groups}
    rec,rows=patch.manifest(Path('.'),groups)
    needed={i:g for i,g,_ in rec}
    lookup={}
    for file in sorted(Path('raw').glob('*/rows.json')):
        for r in json.loads(file.read_text()):
            g=int(r['treatment'])
            if g in events:
                t=seconds(r['day']+r['time'])
                events[g].append(t)
                if r['file'] in needed:
                    assert needed[r['file']]==g and r['file'] not in lookup
                    lookup[r['file']]=t
    result={}
    for g in groups:
        ids=np.array([i for i,v,_ in rec if v==g])
        t=np.array([lookup[i] for i in ids])
        assert np.all(np.diff(t)>=0)
        result[g]=(ids,t,np.sort(events[g]))
    return result

def count_features(t,s,ref):
    """Count strictly previous events. All moments use only rows [:ref]."""
    assert (np.diff(s)>=0).all()
    left=s.searchsorted(t,side='left')
    def z(x):
        return week.standard(x,ref)
    edges=(0,5,20,60,180,600,1800,3600,7200,14400,21600,28800,43200)
    counts=z(np.column_stack([np.log1p(s.searchsorted(t-a)-s.searchsorted(t-b))
                              for a,b in zip(edges,edges[1:])]))
    elapsed=np.column_stack([np.where(left>=k,np.minimum(86400,t-s[(left-k).clip(min=0)]),86400)
                             for k in (1,2,3,5,8,16,32,64,128)])
    duration=z(np.log1p(elapsed))
    gap=np.diff(s,prepend=s[0]-86400)
    bursts=[]
    for tau in (60,600,1800,3600,7200,14400):
        last=np.maximum.accumulate(np.where(gap>=tau,np.arange(len(gap)),0))
        start=np.r_[0,last][left]
        bursts.extend([np.log1p(left-start),np.log1p(np.where(left==0,0,np.minimum(t-s[start],86400)))])
    return counts,duration,z(np.column_stack(bursts))

def expand(a,full,t,stream,ref=None):
    assert np.array_equal(index(t)[1],a['d'])
    c,h,b=count_features(t,t,ref)
    f,j,r=count_features(t,stream,ref)
    for actual,shifted in zip((f,j,r),count_features(t+40191,stream+40191,ref)):
        np.testing.assert_array_equal(actual,shifted)
    ex=np.c_[a['rhythm'][:,[0,1,2,4,6,7,16,18]],a['envelope'][:,[0,1,3,5,10,11,13,15]]]
    context=np.c_[c,h[:,6:],b,f,j,r]
    x=np.c_[full,ex,context]
    assert x.shape==(len(t),101) and np.isfinite(x).all()
    return x

def model(a,b,x,t,y,q):
    lda=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage=.15)
    p=lda.fit(x,y).predict_proba(t)
    mix=softmax((1-1/3)*np.log(p.clip(1e-15))+1/3*np.log(q.clip(1e-15)),1)
    prior,trans=conditional(a['ix'],a['d'],y)
    final=posterior(mix[:,None,:],b['ix'],b['d'],prior,trans)[:,0].astype('f')
    base=seq.pool(seq.lda(x[:,:25],y,t[:,:25]),q)
    return dict(v36=base,archive=p,blend=mix,final=final)

def batch(g,streams):
    src=PAIRS[g]
    a,b=[dict(np.load(BASE/f'features{k}.npz')) for k in (src,g)]
    y=np.load(BASE/f'truth{src}.npz')['y']
    ids,t,all_t=streams[g]
    source_ids,s,all_s=streams[src]
    np.testing.assert_array_equal(source_ids,np.load(BASE/f'truth{src}.npz')['ids'].astype(int))
    order=np.load(BASE/'order'/f'order-{g}.npz')
    np.testing.assert_array_equal(ids,order['ids'])
    x,u=seq.persistent(a,b)
    fa=expand(a,seq.features(x,a,'full'),s,all_s)
    fb=expand(b,seq.features(u,b,'full'),t,all_t)
    result=model(a,b,fa,fb,y,order['combined'])
    previous=BASE/f'scores{g}.npz'
    if previous.exists():
        np.testing.assert_allclose(result['v36'],np.load(previous)['full'])
    return ids,0,result

def firstweek(g,streams):
    src=PAIRS[g]
    rec,rows=patch.manifest(Path('.'),(16,17))
    gx=np.array([r[1] for r in rec])
    data,stamps=week.embed(rec,src)
    times=np.array([seconds(t) for t in stamps])
    train,test=gx==src,gx==g
    ids,t,all_t=streams[g]
    source_ids,s,all_s=streams[src]
    np.testing.assert_array_equal(t,times[test])
    np.testing.assert_array_equal(s,times[train])
    days=t//86400
    n=int(np.sum(days<days.min()+7))
    assert n=={16:32,17:95}[g] and days[n-1]<days[0]+7<=days[n]
    y=np.array([patch.LABELS.index(r['context']) for r in rows[src]])
    a=week.cohort({k:u[train] for k,u in data.items()},s)
    v=week.project(a)
    fa=expand(a,week.full_features(a,v,None),s,all_s)
    order_a={k:patch.history(a[k],s) for k in patch.HEADS}
    def predict(m):
        tt=t[:m]
        # Last-time and future events cannot influence any query in this prefix.
        stream=all_t if m is None else all_t[all_t<tt[-1]]
        b=week.cohort({k:u[test][:m] for k,u in data.items()},tt,n)
        fb=expand(b,week.full_features(b,v,n),tt,stream,n)
        order_b={k:patch.history(b[k],tt) for k in patch.HEADS}
        q=patch.outputs(order_a,order_b,y)['combined']
        return model(a,b,fa,fb,y,q),fb
    result,features=predict(None)
    m=n+128
    short,prefix=predict(m)
    np.testing.assert_allclose(features[:m],prefix,atol=1e-8)
    for k,p in result.items():
        np.testing.assert_allclose(p[:m],short[k],atol=2e-6)
        np.testing.assert_array_equal(p[:m].argmax(1),short[k].argmax(1))
    return ids[n:],n,{k:p[n:] for k,p in result.items()}

def run(g,mode,streams,out,expected):
    ids,n,result=(batch if mode=='batch' else firstweek)(g,streams)
    assert len(set(ids))==len(ids)
    for p in result.values():
        assert p.shape==(len(ids),4) and np.isfinite(p).all()
        np.testing.assert_allclose(p.sum(1),1,atol=1e-6)
    tag=f'{mode}-{g}'
    if expected and mode=='batch' and g in (16,17):
        dev=np.load(expected/f'activity-{g}.npz')[KEY]
        np.testing.assert_array_equal(result['final'].argmax(1),dev)
        print(tag,'identical predictions',len(dev),flush=True)
    np.savez_compressed(out/f'{tag}.npz',ids=ids,classes=np.array([3,9,10,12]),**result)
    truth=np.load(BASE/f'truth{g}.npz')
    np.testing.assert_array_equal(ids,truth['ids'][n:].astype(int))
    y=truth['y'][n:]
    scores={k:metrics(y,p.argmax(1)) for k,p in result.items()}
    if mode=='week':
        reference=json.loads(Path('data/v36/week.json').read_text())[str(g)]
        assert reference['models']['full']['matrix']==scores['v36']['matrix']
    report={'target':g,'source':PAIRS[g],'protocol':mode,'calibration':n if n else len(ids),
            'test':len(ids),'models':scores,'archive_events':len(streams[g][2]),'key':KEY}
    (out/f'{tag}.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    for k,s in scores.items():
        print(tag,k,round(100*s['ba'],4),s['sleep_tp'],s['sleep_fp'],s['recall'],flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=Path('bench37/archive'))
    parser.add_argument('--expected',type=Path)
    parser.add_argument('--mode',choices=['juvenile','adult','week','all'],default='all')
    parser.add_argument('--target',type=int)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for name,groups in [('juvenile',(16,17)),('adult',(9,10)),('week',(16,17))]:
        if args.mode not in ('all',name):continue
        streams=archive(groups)
        for g in groups:
            if args.target in (None,g):run(g,'week' if name=='week' else 'batch',streams,args.out,args.expected)
