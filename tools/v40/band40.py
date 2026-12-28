"""Extra source group, band acoustics only. Run from the BatChat repository root.

Example:
python3 tools/v40/band40.py --raw raw --bench bench40 --out bench40/band
"""
import os, sys
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
from datetime import datetime
import json, argparse
import numpy as np
from scipy.stats import rankdata
from scipy.special import ndtri,softmax
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
sys.path[:0]=['tools/colonies','tools/v38']
from design import CONTEXTS, ROSTERS
from expanding import ranks
SOURCES=(10,16,17)

def extract(band,lens):
    # 28 log-power bands, followed by a frame activity mask.
    x=band[:,:28].astype(float)
    active=band[:,28]>0
    assert active.any() and len(lens)>0
    a=x[active]
    p=np.exp((6*np.log(10))*a)
    energy=p.sum(axis=1)
    p/=energy[:,None]
    idx=np.arange(28)
    center=p@idx
    spread=np.sqrt(np.maximum(p@(idx*idx)-center**2,0.))
    energy=np.log(energy)
    # Level-invariant descriptors across active frames.
    shape=np.c_[center,spread,p.max(1),np.sum(p*p,axis=1),-(p*np.log(p)).sum(1),
                p.argmax(1),energy,p[:,:4].sum(1),p[:,4:10].sum(1),p[:,10:18].sum(1)]
    delta=np.diff(shape,axis=0) if len(shape)>1 else np.zeros_like(shape)
    chunk=max(1,len(shape)//3)
    # Local spectral modulation, including unvoiced gaps.
    bands=x.reshape(len(x),7,4).mean(2)
    changes=[]
    for step in (1,4,12):
        d=bands[step:]-bands[:-step] if len(x)>step else bands[-1:]-bands[:1]
        changes.append(np.abs(d).mean(0))
    mark=np.diff(np.r_[0,active,0].astype('i'))
    on=np.flatnonzero(mark==1)
    off=np.flatnonzero(mark==-1)
    w=off-on
    d=np.asarray(lens,dtype=float)+19
    rhythm=[len(d),d.sum(),d.mean(),d.std(),d.max(),d.min(),len(w),w.sum(),w.mean(),w.max(),
            w.std(),len(x),len(x)-len(a),len(a)/len(x),off[-1]-on[0],len(a)/(off[-1]-on[0])]
    return np.concatenate([a.mean(0),a.std(0),shape.mean(0),shape.std(0),
                           np.abs(delta).mean(0),shape[-chunk:].mean(0)-shape[:chunk].mean(0),
                           *changes,rhythm])

def source_rows(raw):
    seen=set()
    groups={g:[] for g in SOURCES}
    ids=set()
    # The summer cohorts are subsets of the 101–120 roster from Table 1.
    assert set(range(101,121)).isdisjoint(set.union(*(ROSTERS[g] for g in SOURCES)))
    for v in range(201,222):
        root=raw/f'files{v}'
        b=np.memmap(root/'bands.f32',dtype='<f4',mode='r').reshape(-1,29)
        for r in json.loads((root/'rows.json').read_text()):
            g=int(r['treatment'])
            if g not in groups or r['caller']<=0 or r['other']<=0 or r['code'] not in CONTEXTS:continue
            if r['digest'] in seen:continue
            assert {r['caller'],r['other']}<=ROSTERS[g]
            assert r['file'] not in ids
            ids.add(r['file'])
            seen.add(r['digest'])
            ts=datetime.strptime(r['day']+r['time'],'%y%m%d%H%M%S')
            x=extract(b[r['pos']:r['pos']+r['n']],r['lens'])
            groups[g].append((ts,r['file'],x,CONTEXTS.index(r['code'])))
    return groups,ids,seen

def design(x,t,cal=None):
    if cal is None:
        z=ndtri((rankdata(x,axis=0)-.5)/len(x)).clip(-4,4)
    else:
        z=ranks(x,t,cal)
    assert np.isfinite(z).all() and np.all(np.diff(t)>=0)
    # Tied events are withheld until all have been predicted.
    stop=np.searchsorted(t,t,side='left')
    acc=np.vstack((np.zeros((1,z.shape[1])),np.cumsum(z,0)))
    features=[z]
    for k in (4,24):
        start=(stop-k).clip(min=0)
        m=(acc[stop]-acc[start])/(stop-start).clip(min=1)[:,None]
        features.extend([m,np.abs(z-m)])
    return z,np.column_stack(features)

def fit(groups):
    designs=[]
    for g,rows in groups.items():
        ts,_,x,y=zip(*sorted(rows,key=lambda r:r[:2]))
        t=np.array([(a-ts[0]).total_seconds() for a in ts])
        designs.append((*design(np.stack(x),t),np.array(y)))
        print('Source',g,len(y),np.bincount(y).tolist(),flush=True)
    x,h,y=[np.concatenate(v) for v in zip(*designs)]
    lda=LinearDiscriminantAnalysis(solver='lsqr',shrinkage=.55,priors=[.25]*4).fit(x,y)
    def logit(a):
        return LogisticRegression(C=4/a.shape[1],class_weight='balanced',
                                  max_iter=700,tol=2e-5).fit(a,y)
    return lda,logit(x),logit(h)

def infer(models,x,t,n):
    a,b=design(x,t,n)
    logs=[model.predict_log_proba(v) for model,v in zip(models,(a,a,b))]
    return softmax(np.mean(logs,0),axis=1)

def run(raw,bench,out):
    groups,seen_ids,seen_audio=source_rows(raw)
    models=fit(groups)
    out.mkdir(exist_ok=True,parents=True)
    for g in (1,2):
        with np.load(bench/f'target{g}.npz') as r:
            ids,t=r['ids'],r['t']
            digest={v.decode() if isinstance(v,bytes) else str(v) for v in r['digest']}
            assert all(len(k)==64 for k in digest) and len(digest)==len(ids)==len(set(ids))
            assert seen_audio.isdisjoint(digest) and seen_ids.isdisjoint(ids)
            seen_audio.update(digest)
            seen_ids.update(ids)
            frames,lens=r['bands'],r['lens']
            lengths,ns=r['lengths'],r['ns']
            assert lengths.sum()==len(frames) and ns.sum()==len(lens)
            a,b=np.cumsum(lengths),np.cumsum(ns)
            x=np.stack([extract(frames[i-u:i],lens[j-v:j]) for i,j,u,v in zip(a,b,lengths,ns)])
        n=int(np.searchsorted(t,t[0]+604800))
        p=infer(models,x,t,n)
        stop=n+512
        sliced=infer(models,x[:stop],t[:stop]+17291,n)
        np.testing.assert_allclose(p[:stop],sliced,atol=1e-7)
        np.testing.assert_array_equal(p[:stop].argmax(1),sliced.argmax(1))
        np.testing.assert_allclose(p.sum(1),1.,atol=1e-7)
        assert p.shape==(len(ids),4) and np.isfinite(p).all()
        np.savez(out/f'p{g}.npz',ids=ids,p=p)
        print('Group',g,len(ids),'calibration',n,'prefix check',stop,'no overlaps',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--raw',type=Path,default=Path('raw'))
    ap.add_argument('--bench',type=Path,default=Path('bench40'))
    ap.add_argument('--out',type=Path,default=Path('bench40/band'))
    run(**vars(ap.parse_args()))
