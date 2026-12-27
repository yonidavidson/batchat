"""Clock-free masked interpolation on the frozen BatChat v35 call set.

Run from repository root after tools/v35/inputs.py band. Fits use no day,
clock, channel or bat features. Both cohorts contribute *unlabeled* frames to
a shared self-supervised encoder. Rank calibration is also transductive.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scipy.special import ndtri
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression

LABELS = ('3','9','10','12')
PAIRS = {'juvenile': (16,17), 'adult': (9,10)}
LAGS = np.array([-32,-12,-4,-1,1,4,12,32])
HEADS = ('envelope','delta','shape','ssl_contour')


def manifest(root,pair):
    records, rows = [], {}
    for g in pair:
        with (root/f'data/colonies/{sum(pair)-g}_to_{g}.csv').open() as f:
            rows[g]=list(csv.DictReader(f))
        for r in rows[g]:
            records.append((int(r['file']),g,int(r['volume'])))
    assert len(set(r[0] for r in records))==len(records)
    bat=lambda g: {r[k] for r in rows[g] for k in ('caller','listener')}
    assert bat(pair[0]).isdisjoint(bat(pair[1]))
    return records,rows


def calls(root,rec):
    seen=set()
    for vol in sorted({v for _,_,v in rec}):
        folder = root / 'raw'/f'files{vol}'
        rows = {r['file']:r for r in json.loads((folder/'rows.json').read_text())}
        signal = np.memmap(folder/'bands.f32',dtype='<f4',mode='r').reshape(-1,29)
        for i,(file,g,v) in enumerate(rec):
            if v!=vol:
                continue
            r=rows[file]
            assert int(r['treatment'])==g and r['digest'] not in seen
            seen.add(r['digest'])
            x=signal[r['pos']:r['pos']+r['n']]
            assert len(x)==r['n'] and (x[:,28]>0).any()
            yield i,x[:,:28],np.flatnonzero(x[:,28]>0),r['day']+r['time']


def acoustic(x):
    power=10**(6*x)
    energy=power.sum(1)
    p=power/energy[:,None]
    center=p@np.arange(28,dtype='f')
    dev=np.arange(28,dtype='f')-center[:,None]
    spread=np.sqrt(np.maximum(1.e-8,np.sum(p*dev**2,axis=1)))
    entropy=-np.sum(p*np.log(p),axis=1)
    bands=[p[:,:4].sum(1),p[:,4:10].sum(1),p[:,10:18].sum(1),p[:,18:].sum(1)]
    shape=np.column_stack([center,spread,p.argmax(1),entropy,p.max(1),np.log(energy),
        *bands,*[np.log(v) for v in bands],np.sum(np.abs(np.diff(p,axis=1)),axis=1),
        np.sqrt((p*p).sum(1))])
    return shape.astype('f')


def patch(x,idx):
    # A clipped neighbor of the first or last frame can equal the masked
    # target. Replace that neighbor with the nearest distinct frame.
    assert len(x)>=2
    ix=np.clip(idx[:,None]+LAGS,0,len(x)-1)
    ix=np.where(ix==idx[:,None],np.where(ix==0,1,len(x)-2),ix)
    assert not (ix==idx[:,None]).any()
    return x[np.column_stack([ix,idx])]


def train(root,rec,seed=3606):
    rng=np.random.default_rng(seed)
    z=np.empty((len(rec),12,len(LAGS)+1,16),dtype='f')
    for i,x,ix,_ in calls(root,rec):
        z[i]=patch(acoustic(x),rng.choice(ix,12))
    z=z.reshape(-1,len(LAGS)+1,16)
    mu=z.mean((0,1),dtype=float).astype('f')
    sd=z.std((0,1),dtype=float).astype('f')
    z-=mu
    z/=sd
    # A one-hidden-layer MLP predicts the masked central spectrum. Adam
    # minimizes the Huber loss from 16 standardized acoustic descriptors.
    rng=np.random.default_rng(seed+1)
    W=rng.normal(0,.1,(128,64)).astype('f')
    P=rng.normal(0,.1,(64,16)).astype('f')
    a,b=np.zeros(64,dtype='f'),np.zeros(16,dtype='f')
    pars=[W,P,a,b]
    mom,var=([np.zeros_like(v) for v in pars]for _ in range(2))
    for i in range(1,1601):
        batch=z[rng.integers(len(z),size=256)]
        batch[:,:-1]*=(rng.random((256,8,1))>.12)
        x=batch[:,:-1].reshape(256,128)
        h=np.maximum(0.,x@W+a)
        e=h@P+b-batch[:,-1]
        d=np.clip(e,-1.,1.)/256
        g=(d@P.T)*(h>0)
        grad=[x.T@g,h.T@d,g.sum(0),d.sum(0)]
        lr=.002*np.sqrt(1-.999**i)/(1-.9**i)
        for p,m,v,delta in zip(pars,mom,var,grad):
            m*=.9
            m+=.1*delta
            v*=.999
            v+=.001*delta**2
            p-=lr*m/(np.sqrt(v)+1.e-8)
        if i in (1,1600):
            print('Training minibatch MAE',i,float(np.abs(e).mean()),flush=True)
    return W,P,a,b,mu,sd


def summarize(x):
    change=np.abs(np.diff(x,axis=0)).mean(0) if len(x)>1 else np.zeros(x.shape[1])
    n=max(1,len(x)//3)
    return np.concatenate([x.mean(0),x.std(0),change,x[-n:].mean(0)-x[:n].mean(0),
                           *np.quantile(x,[.1,.5,.9],axis=0)])


def encode(root,rec):
    W,P,a,b,mu,sd=train(root,rec)
    shape=np.empty((len(rec),112),dtype='f')
    contour=np.empty_like(shape)
    stamps=np.empty(len(rec),dtype='U12')
    for i,x,ix,ts in calls(root,rec):
        u=(acoustic(x)-mu)/sd
        z=patch(u,ix)[:,:-1].reshape(len(ix),128)
        prediction=np.maximum(0.,z@W+a)@P+b
        shape[i]=summarize(u[ix])
        contour[i]=summarize(prediction)
        stamps[i]=ts
    return shape,contour,stamps


def rank_features(x):
    return np.clip(ndtri((rankdata(x,axis=0)-.5)/len(x)),-4.,4.)


def history(x,stamps):
    # Search for the first equal timestamp. Exclude all simultaneous calls.
    assert (stamps[1:]>=stamps[:-1]).all()
    end=stamps.searchsorted(stamps,side='left')
    cum=np.vstack([np.zeros_like(x[0]),x.cumsum(0)])
    def previous(n):
        a=np.maximum(end-n,0)
        return (cum[end]-cum[a])/np.maximum(1,end-a)[:,None]
    return np.column_stack([x,previous(4),previous(24)])


def outputs(a,b,y):
    # Input labels cover the training colony only.
    scores={}
    for key,x in a.items():
        model=LogisticRegression(C=4./x.shape[1],class_weight='balanced',max_iter=700,tol=2.e-5)
        scores[key]=model.fit(x,y).predict_proba(b[key])
    pool=lambda keys:np.mean([scores[k] for k in keys],axis=0)
    return {'combined':pool(HEADS), 'without_ssl':pool(HEADS[:3]),
            'ssl_only':scores['ssl_contour'], 'v35_pair':pool(HEADS[:2]), **scores}


def run(root,out,pair):
    groups=PAIRS[pair]
    rec,table=manifest(root,groups)
    out.mkdir(exist_ok=True,parents=True)
    ids=np.array([file for file,g,v in rec])
    group=np.array([g for file,g,v in rec])
    shape,contour,stamps=encode(root,rec)
    np.savez(out/f'patch-{pair}.npz',ids=ids,shape=shape,ssl_contour=contour)
    with np.load(root/'bench35/band.npz') as raw:
        pos={v:i for i,v in enumerate(raw['ids'])}
        order=np.array([pos[v] for v in ids])
        views={k:raw[k][order].astype(float) for k in HEADS[:2]}
    views.update(shape=shape.astype(float),ssl_contour=contour.astype(float))
    local={g:{k:rank_features(x[group==g]) for k,x in views.items()} for g in groups}
    context={g:{k:history(x,stamps[group==g]) for k,x in local[g].items()} for g in groups}
    for g in groups:
        src=sum(groups)-g
        y=np.array([LABELS.index(r['context']) for r in table[src]])
        result=outputs(context[src],context[g],y)
        current=outputs(local[src],local[g],y)
        result.update({'local_'+k:v for k,v in current.items()})
        np.savez(out/f'order-{g}.npz',ids=ids[group==g],**result)
        print('Frozen',g,len(table[g]),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=Path('.'))
    p.add_argument('--out',type=Path,default=Path('bench36/order'))
    p.add_argument('--pair',choices=PAIRS,default='juvenile')
    run(**vars(p.parse_args()))
