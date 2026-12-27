"""Frozen v36 week-one calibration check, after v35 band/stress.

From the repository root run python tools/v36/week36.py. The full source
cohort is available for training. Only the first seven calendar days of each
destination supply ranks, projection moments and gap moments. Later calls can
contribute to strictly later histories but never update any fitted parameter.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
import os
from pathlib import Path
import sys

for env in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[env]='1'
sys.path.insert(0,str(Path('tools/v36').resolve()))

import numpy as np
from scipy.linalg import eigh
import build
import patch_order as patch
import sequence as seq
from stress import transform
from tally import metrics

ROOT=Path('.')
BANDS=('band','delta','cep','rhythm','envelope')


def embed(rec,src):
    # Fixed masked-frame learner, with all optimization and frame statistics
    # confined to the source colony. Inference on each recording is independent.
    W,P,a,b,mu,sd=patch.train(ROOT,[r for r in rec if r[1]==src])
    shape=np.empty((len(rec),112),dtype='f')
    contour=np.empty_like(shape)
    stamps=np.empty(len(rec),dtype='U12')
    for i,x,ix,t in patch.calls(ROOT,rec):
        u=(patch.acoustic(x)-mu)/sd
        z=patch.patch(u,ix)[:,:-1].reshape(len(ix),128)
        pred=np.maximum(0.,z@W+a)@P+b
        shape[i]=patch.summarize(u[ix])
        contour[i]=patch.summarize(pred)
        stamps[i]=t
    with np.load('bench35/band.npz') as raw:
        pos={v:i for i,v in enumerate(raw['ids'])}
        ix=[pos[r[0]] for r in rec]
        data={k:raw[k][ix].astype(float) for k in BANDS}
    data.update(shape=shape.astype(float),ssl_contour=contour.astype(float))
    return data,stamps


def cohort(data,times,ref=None):
    # transform is the exact v35 week-one empirical CDF with half-count smoothing.
    views={k:patch.rank_features(v) if ref is None else transform(v[:ref],v)
           for k,v in data.items()}
    ix,d=build.index(times)
    assert (ix[np.isfinite(d)]<np.broadcast_to(np.arange(len(times))[:,None],ix.shape)[np.isfinite(d)]).all()
    return dict(ix=ix,d=d,**views)


def project(a):
    x=seq.stacked(a)
    other=seq.lag(x,a,1,None)
    gram=x.T@other/len(x)
    cov=x.T@x/len(x)
    return eigh((gram+gram.T)/2,cov+20*np.eye(cov.shape[0]))[1][:,::-1][:,:4]


def standard(x,ref):
    sample=x[:ref]
    return ((x-sample.mean(0))/sample.std(0).clip(1e-5)).clip(-4,4)


def full_features(data,v,ref):
    x=standard(seq.stacked(data)@v,ref)
    history=seq.lag(x,data,seconds=1800)
    d=data['d']
    durations=np.log1p(np.minimum(d[:,[0,1,2,4,7,15,31]],86400))
    counts=[np.log1p((d<s).sum(1)) for s in (10,60,300,1200,3600,14400)]
    gaps=standard(np.column_stack([durations,*counts]),ref)
    return np.column_stack([x,history,np.abs(x-history),gaps])


def prepare(raw,times,v=None,ref=None):
    data=cohort(raw,times,ref)
    if v is None:
        v=project(data)
    order={k:patch.history(data[k],times) for k in patch.HEADS}
    return v,order,full_features(data,v,ref)


def predict(g):
    src=33-g
    rec,rows=patch.manifest(ROOT,(16,17))
    gx=np.array([r[1] for r in rec])
    data,stamps=embed(rec,src)
    seconds=np.array([(datetime.strptime(t,'%y%m%d%H%M%S')-datetime(2010,1,1)).total_seconds()
                      for t in stamps])
    train,test=gx==src,gx==g
    days=(seconds[test]//86400).astype(int)
    n=int(np.sum(days<days.min()+7))
    assert n=={16:32,17:95}[g] and days[n-1]<days[0]+7<=days[n]
    y=np.array([patch.LABELS.index(r['context']) for r in rows[src]])
    v,order_a,x=prepare({k:u[train] for k,u in data.items()},seconds[train])
    raw={k:u[test] for k,u in data.items()}
    _,order_b,z=prepare(raw,seconds[test],v,n)
    # Removing the entire future suffix must leave earlier feature rows unchanged.
    m=n+128
    _,prefix,short=prepare({k:u[:m] for k,u in raw.items()},seconds[test][:m],v,n)
    np.testing.assert_allclose(z[:m],short,rtol=1e-8,atol=1e-8)
    for k in patch.HEADS:
        np.testing.assert_allclose(order_b[k][:m],prefix[k])
    q=patch.outputs(order_a,{k:u[n:] for k,u in order_b.items()},y)['combined']
    p=seq.lda(x,y,z[n:])
    estimates={'order':q.argmax(1),'full':seq.pool(p,q).argmax(1)}
    return g,n,estimates


def run(out):
    with ThreadPoolExecutor(max_workers=2) as jobs:
        frozen=list(jobs.map(predict,[16,17]))
    _,rows=patch.manifest(ROOT,(16,17))
    report={}
    for g,n,estimates in frozen:
        y=np.array([patch.LABELS.index(r['context']) for r in rows[g][n:]])
        with np.load(f'bench35/band-week-{g}.npz') as old:
            estimates['week_audio']=old['week_audio']
            assert np.array_equal(old['encoder'],[patch.LABELS.index(r['encoder']) for r in rows[g][n:]])
        assert all(p.shape==y.shape for p in estimates.values())
        models={k:metrics(y,p) for k,p in estimates.items()}
        report[str(g)]={'calibration':n,'test':len(y),'models':models}
        for k,s in models.items():
            print(g,k,round(100*s['ba'],3),s['sleep_tp'],s['sleep_fp'],s['recall'])
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=Path('week36.json'))
    run(parser.parse_args().out)
