"""Evaluate one preselected model with full-batch and first-week calibration.

Run from project root after preparing the v36 features and order scores.
By default replay all four colonies in batch and the two juvenile week splits.
"""
from datetime import datetime
import json, argparse
from pathlib import Path

import neural37 as nn
from filter37 import conditional, posterior
import week36 as week
import patch_order as patch
import sequence as seq
import numpy as np
from scipy.special import softmax

BASE=nn.BASE

def model(a,b,fa,fb,y,q):
    lda=nn.LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage='auto').fit(fa,y)
    x=nn.values(a,fa[:,:4],lda.decision_function(fa),'extra',fa)
    t=nn.values(b,fb[:,:4],lda.decision_function(fb),'extra',fb)
    labels=nn.torch.tensor(y,dtype=nn.torch.long)
    p=np.mean([nn.fit(x,t,labels,'mlp',1,seed,'sample')[16] for seed in nn.SEEDS],axis=0)
    mixed=softmax((1-1/3)*np.log(p.clip(1e-15))+1/3*np.log(q.clip(1e-15)),1)
    prior,trans=conditional(a['ix'],a['d'],y)
    final=posterior(mixed[:,None,:],b['ix'],b['d'],prior,trans)[:,0].astype('f')
    base=seq.pool(lda.predict_proba(fb),q)
    return dict(v36=base,neural=p,blend=mixed,final=final)

def batch(g,out):
    src=nn.PAIRS[g]
    a,b=[dict(np.load(BASE/f'features{k}.npz')) for k in (src,g)]
    y=np.load(BASE/f'truth{src}.npz')['y']
    ids=np.load(BASE/f'truth{g}.npz')['ids'].astype(int)
    assert not set(ids)&set(np.load(BASE/f'truth{src}.npz')['ids'].astype(int))
    order=np.load(BASE/'order'/f'order-{g}.npz')
    np.testing.assert_array_equal(ids,order['ids'])
    x,t=seq.persistent(a,b)
    fa,fb=seq.features(x,a,'full'),seq.features(t,b,'full')
    result=model(a,b,fa,fb,y,order['combined'])
    previous=BASE/f'scores{g}.npz'
    if previous.exists():
        np.testing.assert_allclose(result['v36'],np.load(previous)['full'])
    if g in (16,17) and (out/f'hmm{g}.npz').exists():
        original=np.load(out/f'hmm{g}.npz')['extra_1_mlp_sample_16_o0.333']
        np.testing.assert_allclose(result['final'],original,atol=1e-6)
        np.testing.assert_array_equal(result['final'].argmax(1),original.argmax(1))
    return ids,0,result

def firstweek(g,out):
    src=nn.PAIRS[g]
    rec,rows=patch.manifest(Path('.'),(16,17))
    gx=np.array([r[1] for r in rec])
    data,stamps=week.embed(rec,src)
    seconds=np.array([(datetime.strptime(t,'%y%m%d%H%M%S')-datetime(2010,1,1)).total_seconds()
                      for t in stamps])
    train,test=gx==src,gx==g
    days=(seconds[test]//86400).astype(int)
    n=int(np.sum(days<days.min()+7))
    assert n=={16:32,17:95}[g] and days[n-1]<days[0]+7<=days[n]
    ids=np.array([r[0] for r in rec])[test]
    y=np.array([patch.LABELS.index(r['context']) for r in rows[src]])
    a=week.cohort({k:u[train] for k,u in data.items()},seconds[train])
    v=week.project(a)
    fa=week.full_features(a,v,None)
    order_a={k:patch.history(a[k],seconds[train]) for k in patch.HEADS}
    def predict(m):
        times=seconds[test][:m]
        b=week.cohort({k:u[test][:m] for k,u in data.items()},times,n)
        fb=week.full_features(b,v,n)
        order_b={k:patch.history(b[k],times) for k in patch.HEADS}
        q=patch.outputs(order_a,order_b,y)['combined']
        return model(a,b,fa,fb,y,q)
    result=predict(None)
    m=n+128
    short=predict(m)
    for k,p in result.items():
        np.testing.assert_allclose(p[:m],short[k],atol=2e-6)
        np.testing.assert_array_equal(p[:m].argmax(1),short[k].argmax(1))
    return ids[n:],n,{k:p[n:] for k,p in result.items()}

def run(g,mode,out):
    ids,n,result=(batch if mode=='batch' else firstweek)(g,out)
    assert len(set(ids))==len(ids)
    for p in result.values():
        assert p.shape==(len(ids),4) and np.isfinite(p).all()
        np.testing.assert_allclose(p.sum(1),1,atol=1e-6)
    tag=f'{mode}-{g}'
    # Save all probabilities before reading target labels for scoring.
    np.savez_compressed(out/f'{tag}.npz',ids=ids,classes=np.array([3,9,10,12]),**result)
    truth=np.load(BASE/f'truth{g}.npz')
    np.testing.assert_array_equal(ids,truth['ids'][n:].astype(int))
    y=truth['y'][n:]
    scores={k:nn.metrics(y,p.argmax(1)) for k,p in result.items()}
    if mode=='week':
        reference=json.loads(Path('data/v36/week.json').read_text())[str(g)]
        assert reference['models']['full']['matrix']==scores['v36']['matrix']
    report={'target':g,'source':nn.PAIRS[g],'protocol':mode,'calibration':n if n else len(ids),
            'test':len(ids),'models':scores}
    (out/f'{tag}.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    for k,s in scores.items():
        print(tag,k,round(100*s['ba'],4),s['sleep_tp'],s['sleep_fp'],s['recall'],flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=Path('bench37/rnn37'))
    parser.add_argument('--mode',choices=['batch','week','all'],default='all')
    parser.add_argument('--target',type=int)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for mode,groups in [('batch',(16,17,9,10)),('week',(16,17))]:
        if args.mode not in ('all',mode):continue
        for g in groups:
            if args.target in (None,g):run(g,mode,args.out)
