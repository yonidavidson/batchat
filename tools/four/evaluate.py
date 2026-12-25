"""Paired four-way evaluation with disjoint calls and disjoint callers."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import time
import os
from joblib import Parallel,delayed
import numpy as np
from sklearn.metrics import confusion_matrix
from inventory import LABELS
from mixture import Mixture
from neural import embed,probe

# Adult female IDs, Prat et al. Scientific Data 2017, Tables 1-2.
FEMALES={201,203,204,205,213,223,225,226,228}
METHODS=['gmm','bands','encoder','combined','same_input']
SEED=427


def load():
    root=Path('raw')
    allrows=[]
    mfcc={}
    bands={}
    for vol in [*range(201,211),219]:
        d=root/f'files{vol}'
        allrows.extend(json.loads((d/'rows.json').read_text()))
        mfcc[vol]=np.memmap(d/'mfcc.f32',mode='r',dtype='<f4').reshape(-1,64)
        bands[vol]=np.memmap(d/'bands.f32',mode='r',dtype='<f4').reshape(-1,29)
    def read(v,i,n):
        return mfcc[v][i:i+n]
    def image(r):
        x=bands[r['vol']][r['pos']:r['pos']+r['n']]
        return x[:,:28],x[:,28]>0
    # Annotated recordings are already channel selected. Remove exact PCM
    # duplicates and any repeated file IDs before any fold assignment.
    rows=[];background=[];other=[];seen=set()
    for r in allrows:
        if r['digest'] in seen:continue
        seen.add(r['digest'])
        if r['vol']==219:
            if r['caller']>0 and not {r['caller'],r['other']}&FEMALES:
                other.append(r)
            continue
        if r['treatment'] not in ('9','10'):continue
        if r['caller']<0:
            assert r['other']<0
            background.append(r)
        elif r['caller'] in FEMALES:
            assert r['other']>0 and r['code'] in LABELS
            rows.append(r)
    assert len(set(r['file'] for r in rows+background+other))==len(rows+background+other)
    assert set(r['day'] for r in rows).isdisjoint(r['day'] for r in other)
    assert all(abs(r[k]) not in FEMALES for r in other for k in ('caller','other'))
    return rows,background,other,read,image


def score(y,p,caller):
    out={}
    for k,name in enumerate(METHODS):
        m=confusion_matrix(y,p[:,k],labels=range(4))
        out[name]=dict(ba=float(np.mean(np.diag(m)/m.sum(1))),matrix=m.tolist(),
                       correct=int(np.trace(m)))
    # Paired resampling of callers keeps all that individual's calls together.
    # Descriptive uncertainty only: few clusters and overlapping training sets.
    n=[];wins=[]
    for b in np.unique(caller):
        ix=caller==b
        n.append(np.bincount(y[ix],minlength=4))
        wins.append([np.bincount(y[ix & (pred==y)],minlength=4) for pred in p.T])
    counts=np.random.default_rng(SEED).multinomial(len(n),np.ones(len(n))/len(n),size=10000)
    den=counts@np.array(n)
    keep=np.all(den>0,axis=1)
    scores=np.mean(np.einsum('ij,jkl->ikl',counts[keep],np.array(wins))/den[keep,None,:],axis=2)
    out['complete_draws']=int(keep.sum())
    for k,name in enumerate(METHODS):
        out[name]['delta95']=np.percentile(scores[:,k]-scores[:,0],[2.5,97.5]).tolist()
    return out


def probes(train,test,features,y,unseen):
    pairs=[(train,test)] if unseen else ((train[train!=i],np.array([i])) for i in test)
    out=[]
    for a,b in pairs:
        out.append(np.column_stack([probe(x,y,a,b,c) for x,c in features]))
    return np.vstack(out)


def main(mode):
    rows,bg,other,read,image=load()
    caller=np.array([r['caller'] for r in rows])
    listener=np.array([r['other'] for r in rows])
    y=np.array([LABELS.index(r['code']) for r in rows])
    hist={int(b):np.bincount(y[caller==b],minlength=4).tolist() for b in np.unique(caller)}
    strict=[b for b,v in hist.items() if sum(n>=15 for n in v)>=3]
    print('CALLERS',hist,'eligible under 15x3',strict)
    print('Calls',len(rows),'other unlabeled inputs',len(other),'background',len(bg))
    active=[]
    for r in rows:
        x,g=image(r)
        active.append(x[g])
    raw,latent,combined,n=embed(active,[image(r) for r in other],6)
    output=Path('evaluation')
    output.mkdir(exist_ok=True)
    reports={}
    jobs=int(os.environ.get("BAT_WORKERS","1"))
    # Only the universal background data can contribute to feature learning.
    def make_background(held):
        examples=[r for r in bg if held not in (-r['caller'],-r['other'])]
        mix=Mixture(examples,rows,read)
        same=embed(mix.x,[(x,np.ones(len(x),dtype=bool)) for x in mix.background],30)
        return mix,same[2],same[3]

    # Pools contain the exact same calls for every method. All parameters
    # (including probe regularization) are fixed before looking at results.
    def benchmark(title,subset,unseen=False,shared=None):
        preds=np.full((len(rows),len(METHODS)),-1,dtype=int)
        folds=[]
        heldouts=np.unique(caller[subset]) if unseen else [None]
        def predict(held):
            t=time.monotonic()
            if unseen:
                train=subset[(caller[subset]!=held)&(listener[subset]!=held)]
                test=subset[caller[subset]==held]
                assert held not in caller[train] and held not in listener[train]
                mix,matched,k=make_background(held)
            else:
                train=test=subset
                mix,matched,k=shared
            assert set(y[train])==set(range(4))
            baseline=mix.classify(y,train,test,loo=not unseen)
            fold=dict(held=int(held) if unseen else None,training=len(train)-int(not unseen),
                      test=len(test),syllables=mix.count,missing_channels=mix.fallback,triplets=k)
            features=[(raw,.1),(latent,1.),(combined,.001),(matched,.001)]
            if unseen:
                rest=probes(train,test,features,y,True)
            else:
                chunks=np.array_split(test,min(len(test),jobs*6))
                rest=np.vstack(Parallel(n_jobs=jobs)(
                    delayed(probes)(train,chunk,features,y,False) for chunk in chunks))
            print('FOLD',title,fold,round(time.monotonic()-t,2),flush=True)
            return test,np.column_stack((baseline,rest)),fold
        results=(Parallel(n_jobs=jobs)(delayed(predict)(held) for held in heldouts)
                 if unseen else [predict(None)])
        for test,pred,fold in results:
            assert np.all(preds[test]==-1)
            preds[test]=pred
            folds.append(fold)
        assert np.all(preds[subset]>=0) and sum(f['test'] for f in folds)==len(subset)
        metrics=score(y[subset],preds[subset],caller[subset])
        reports[title]=dict(n=len(subset),folds=folds,metrics=metrics)
        print('SCORES',title,[(m,round(metrics[m]['ba'],5)) for m in METHODS])
        with (output/(title+'.csv')).open('w',newline='') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(['file','volume','date','caller','listener','context']+METHODS)
            for idx in subset:
                r=rows[idx]
                writer.writerow([r['file'],r['vol'],r['day'],r['caller'],r['other'],r['code']]+[LABELS[v] for v in preds[idx]])

    ids=np.arange(len(rows))
    if mode=='call':
        shared=make_background(None)
        benchmark('call',ids,shared=shared)
        selected=ids[np.isin(caller,strict)]
        if len(strict)>=2 and np.all(np.bincount(y[selected],minlength=4)>1):
            benchmark('restricted',selected,shared=shared)
    else:
        benchmark('caller',ids,unseen=True)
    report=dict(labels=LABELS,counts=hist,threshold_group=strict,
                pretraining_clips=len(other),pretraining_triplets=n,
                background_files=len(bg),reports=reports)
    (output/(mode+'.json')).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('mode',choices=['call','caller'])
    main(args.parse_args().mode)
