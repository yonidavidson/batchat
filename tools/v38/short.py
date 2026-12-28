"""Stress test with frozen, first-week statistics. Refit the exact S/E recipes."""
from specialist import P,load,specialist
from compare38 import align,geometric,veto,OUT,metrics,save_table
from paired import KEYS,order
from sequence import lag,pool

from activity import secs
from filter37 import conditional,posterior
from build import index
from stress import transform
from week36 import standard
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from scipy.linalg import eigh
from pathlib import Path
import numpy as np,json

def normalize(x,t,n):
    if ONLINE and n is not None:
        from expanding import norm
        return norm(x,t,n)
    return standard(x,n)
def count_features(t,s,ref):
    """Count strictly previous events. Normalization optionally expands over the strict prefix."""
    assert (np.diff(s)>=0).all()
    left=s.searchsorted(t,side='left')
    def z(x):
        return normalize(x,t,ref)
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

def dest(d,g,n,end,all_t):
    mask=(d['g']==g)&~d['known']
    t=d['t'][mask][:end]
    ix,dt=index(t)
    stream=all_t[all_t<=t[-1]]
    c,h,b=count_features(t,t,n)
    f,j,r=count_features(t,stream,n)
    z=dict(ix=ix,d=dt,t=t,ids=d['ids'][mask][:end],archive=np.c_[c,h[:,6:],b,f,j,r])
    for k in KEYS:
        v=d[k][mask][:end].astype(float)
        if ONLINE:
            from expanding import ranks
            z[k]=ranks(v,t,n)
        else:z[k]=transform(v[:n],v)
    return z

def project(a):
    x=np.column_stack([a[k] for k in KEYS])
    gram=x.T@lag(x,a,1,None)/len(x)
    return eigh((gram+gram.T)/2,x.T@x/len(x)+20*np.eye(x.shape[1]))[1][:,::-1][:,:4]

def views(a,v,n):
    x=normalize(np.column_stack([a[k] for k in KEYS])@v,a['t'],n)
    h=lag(x,a)
    d=a['d']
    dt=np.log1p(np.minimum(d[:,[0,1,2,4,7,15,31]],86400))
    cnt=[np.log1p((d<s).sum(1)) for s in (10,60,300,1200,3600,14400)]
    gaps=normalize(np.column_stack([dt,*cnt]),a['t'],n)
    base=np.c_[x,h,np.abs(x-h),gaps,a['rhythm'][:,:8],a['shape'][:,:8],a['archive']]
    q=np.c_[a['mfcc'][:,:16],a['mfcc'][:,32:40],a['motion'][:,:8],a['rhythm']]
    r=lag(q,a,24,1800,.89)
    return base,np.c_[base,q,r,np.abs(r-q)]
def scores(a,b,n):
    assert 'y' not in b
    y=a['y']; v=project(a)
    s,u=views(a,v,None)
    t,w=views(b,v,n)
    m=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage=.15)
    z=pool(m.fit(s,y).predict_proba(t),order(a,b,True))
    a1=posterior(z[:,None,:],b['ix'],b['d'],*conditional(a['ix'],a['d'],y))[:,0]
    a2=np.mean([specialist(u,y,w,seed) for seed in [3801,3802,3803]],0)
    return a1,a2
def run():
    d=dict(np.load('audit37/cohort.npz'))
    rows=[];r={}
    for g in [16,17]:
        all_t=np.array(sorted(secs(i) for path in Path('raw').glob('*/rows.json') for i in json.loads(path.read_text()) if i['treatment']==str(g)))
        mask=(d['g']==g)&~d['known']
        n=int(np.sum(d['t'][mask]<7*86400))
        assert n=={16:42,17:148}[g]
        b=dest(d,g,n,None,all_t)
        pred={}
        for known in [True,False]:
            src=load(d,33-g,known,True)
            full=scores(src,b,n)
            m=n+256
            mini=scores(src,dest(d,g,n,m,all_t),n)
            for a,small in zip(full,mini):np.testing.assert_allclose(a[:m],small,atol=2e-6)
            pred[known]=full
        D,spec=pred[True];M,espec=pred[False]
        np.savez(P/f'{NAME}{g}.npz',ids=b['ids'],D=D,spec=spec,M=M,espec=espec)
        print('prefix passed',g,n,flush=True)
def evaluate():
    d=dict(np.load('audit37/cohort.npz'))
    rows=[];r={}
    for g in (16,17):
        z=dict(np.load(P/f'{NAME}{g}.npz'))
        D,spec,M,espec=[z[k] for k in ['D','spec','M','espec']]
        tr=dict(np.load(P/'transform'/f'{TAG}{g}.npz'))
        ix=align(tr,z['ids']); q=tr['ssl'][ix]
        p=dict(D=D.argmax(1),S=veto(geometric((.8,D),(.2,q)),spec),
            E=veto(geometric((.25,D),(.55,M),(.2,q)),espec),ssl=q.argmax(1))
        if 'supervised' in tr:p['supervised']=tr['supervised'][ix].argmax(1)
        mask=(d['g']==g)&~d['known']
        assert np.array_equal(d['ids'][mask],z['ids'])
        y=d['y'][mask]
        n=int((d['t'][mask]<7*86400).sum())
        r[g]={k:metrics(y[n:],a[n:]) for k,a in p.items()}
        for i in range(n,len(y)):
            rows.append(dict(file=z['ids'][i],group=g,truth=y[i],**{k:a[i] for k,a in p.items()}))
        print(g,n,[(k,round(m['ba']*100,2),m['sleep_tp'],m['sleep_fp']) for k,m in r[g].items()])
    save_table(P/f'{NAME}.csv',rows)
    (OUT/f'{NAME}.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--online',action='store_true')
    parser.add_argument('--score-only',action='store_true')
    args=parser.parse_args()
    ONLINE=args.online
    NAME='online' if ONLINE else 'short'
    TAG='online' if ONLINE else 'week'
    if not args.score_only:run()
    evaluate()
