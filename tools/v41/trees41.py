"""A fixed frequency-band classifier using only previous history after warmup.
From project root: python3 tools/v41/trees41.py --out bench41/trees
"""
import os,sys
for env in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[env]='2' if env=='OMP_NUM_THREADS' else '1'
from pathlib import Path
import argparse,json
from datetime import datetime
from collections import defaultdict
import numpy as np
from scipy.special import softmax,ndtri
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingClassifier
sys.path[:0]=['tools/v38','tools/colonies']
from expanding import ranks
from design import CONTEXTS, ROSTERS
SOURCES=(9,10,16,17)
SUMMER=set(range(101,121)) # Conservative superset. Excludes any pair with an earlier-season bat.
SEEDS=[4103,4117]

def acoustic(band,lens):
    """Band frames are spaced 5 ms apart. Spectrum derivatives include the quiet gaps."""
    x=band[:,:28].astype(float)
    active=band[:,28]>0
    assert active.any() and len(lens)
    a=x[active]
    energy=np.exp((6*np.log(10))*x)
    total=energy.sum(axis=1)
    power=energy/total[:,None]
    p=power[active]
    envelope=total**.5
    energy_db=np.log(total)
    idx=np.arange(28)
    center=p@idx
    sd=np.sqrt((p@(idx**2)-center**2).clip(0))
    ent=-(p*np.log(p)).sum(1)
    shape=np.c_[center,sd,p.max(1),np.sum(p*p,1),ent,p.argmax(1),
                energy_db[active],p[:,:4].sum(1),p[:,4:10].sum(1),p[:,10:18].sum(1),p[:,18:].sum(1)]
    smooth=x.reshape(len(x),7,4).mean(2)
    change=[]
    for lag in (1,5,20):
        delta=smooth[lag:]-smooth[:-lag] if len(smooth)>lag else smooth[-1:]-smooth[:1]
        change.extend(np.abs(delta).mean(0))
    # Temporal modulation power 0.8–100 Hz for amplitude and four spectral regions.
    env=np.c_[envelope, np.sqrt(energy.reshape(len(x),4,7).sum(2))]
    f=np.fft.rfftfreq(512,.005)
    freq=np.abs(np.fft.rfft(env-env.mean(0),axis=0,n=512))**2
    bounds=np.searchsorted(f,[.8,3,7,14,30,57,101])
    psd=np.array([freq[i:j].sum(0) for i,j in zip(bounds,bounds[1:])])
    psd/=psd.sum(0).clip(1e-12)
    mark=np.diff(np.r_[0,active,0].astype('i'))
    begin,end=np.flatnonzero(mark==1),np.flatnonzero(mark==-1)
    w=end-begin
    d=np.asarray(lens,dtype=float)+19
    rhythm=[len(d),d.sum(),d.mean(),d.std(),d.min(),d.max(),d[0],d[-1],
            len(w),w.sum(),w.mean(),w.std(),w.max(),w.min(),len(x),len(a)/len(x),
            end[-1]-begin[0],len(a)/(end[-1]-begin[0]),envelope.mean(),envelope.std(),envelope.max()]
    return np.concatenate([rhythm,shape.mean(0),shape.std(0),a.mean(0),a.std(0),
                           np.quantile(shape,[.1,.5,.9],axis=0).ravel(),psd.ravel(),change])

def data(raw):
    groups=defaultdict(list)
    seen=set();uids=set();roster=set()
    for v in range(201,222):
        p=raw/f'files{v}'
        a=np.memmap(p/'bands.f32',mode='r',dtype='<f4').reshape(-1,29)
        for r in json.loads((p/'rows.json').read_text()):
            g=int(r['treatment'])
            if g not in SOURCES or r['code'] not in CONTEXTS:continue
            if r['caller']<=0 or r['other']<=0:continue
            pair={abs(r['caller']),abs(r['other'])}
            if pair & SUMMER:continue
            assert pair<=ROSTERS[g]
            if r['digest'] in seen:continue
            seen.add(r['digest']);roster.update(pair)
            assert r['file'] not in uids
            uids.add(r['file'])
            t=datetime.strptime(r['day']+r['time'],'%y%m%d%H%M%S')
            feat=acoustic(a[r['pos']:r['pos']+r['n']],r['lens'])
            groups[g].append((t,r['file'],feat,CONTEXTS.index(r['code'])))
    assert roster.isdisjoint(SUMMER)
    return groups,seen,uids

def design(t,x,n=None):
    assert (np.diff(t)>=0).all()
    z=ranks(x,t,n) if n is not None else ndtri((rankdata(x,axis=0)-.5)/len(t)).clip(-4,4)
    current=z[:,:43] # syllable counts and shape means & SDs
    prefix=np.vstack((np.zeros((1,current.shape[1])),current.cumsum(0)))
    right=t.searchsorted(t,side='left')
    out=[z]
    for count,seconds in [(6,120),(30,1800)]:
        left=np.maximum(t.searchsorted(t-seconds),right-count)
        mu=(prefix[right]-prefix[left])/(right-left).clip(min=1)[:,None]
        out.extend([mu,np.abs(mu-current)])
    return np.column_stack(out).astype(np.float32)

def train(groups):
    xx=[];yy=[]
    for g in SOURCES:
        ts,ids,x,y=zip(*sorted(groups[g],key=lambda q:q[:2]))
        t=np.array([(a-ts[0]).total_seconds() for a in ts])
        print('Training',g,len(t),np.bincount(y),flush=True)
        yy.append(np.array(y))
        xx.append(design(t,np.stack(x)))
    X=np.vstack(xx); Y=np.concatenate(yy)
    weight=np.bincount(Y)[Y].astype(float)**(-.8)
    weight[Y==0]*=1.7
    weight/=weight.mean()
    models=[]
    for seed in SEEDS:
        m=HistGradientBoostingClassifier(max_iter=110,learning_rate=.065,max_leaf_nodes=15,
            min_samples_leaf=25,max_bins=63,max_features=.55,l2_regularization=3,
            random_state=seed,early_stopping=False)
        m.fit(X,Y,sample_weight=weight)
        assert np.array_equal(m.classes_,np.arange(4))
        models.append(m)
        print('Fit',seed,flush=True)
    return models

def predict(models,t,x,n):
    X=design(t,x,n)
    return np.mean([model.predict_proba(X) for model in models],axis=0)

def run(raw,bench,out):
    groups,seen,uids=data(raw)
    models=train(groups)
    out.mkdir(exist_ok=True,parents=True)
    for g in (1,2):
        with np.load(bench/f'target{g}.npz') as z:
            ids,t=z['ids'],z['t']
            audio=set(b.decode() for b in z['digest'])
            assert len(audio)==len(ids)==len(set(ids))
            assert uids.isdisjoint(ids) and seen.isdisjoint(audio)
            uids.update(ids);seen.update(audio)
            w,s=z['lengths'],z['ns']
            bands,lens=z['bands'],z['lens']
            assert sum(w)==len(bands) and sum(s)==len(lens)
            x=np.stack([acoustic(bands[a-i:a],lens[b-j:b]) for a,b,i,j in zip(w.cumsum(),s.cumsum(),w,s)])
        n=t.searchsorted(t[0]+604800)
        end=n+512
        p=predict(models,t,x,n)
        assert p.shape==(len(ids),4) and np.isfinite(p).all()
        np.testing.assert_allclose(p.sum(1),1,atol=1e-7)
        q=predict(models,t[:end]+17291,x[:end],n)
        np.testing.assert_allclose(p[:end],q,atol=1e-7)
        np.testing.assert_array_equal(p[:end].argmax(1),q.argmax(1))
        np.savez(out/f'p{g}.npz',ids=ids,p=p)
        print('Passed prefix, shift and overlap',g,len(ids),n,end,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--raw',type=Path,default=Path('raw'))
    ap.add_argument('--bench',type=Path,default=Path('bench40'))
    ap.add_argument('--out',type=Path,default=Path('bench41/trees'))
    run(**vars(ap.parse_args()))
