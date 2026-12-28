"""Weekly channel calibration followed by per-call inference from sound alone.

Run from the BatChat repository root after preparing the v40 acoustic inputs:
    python tools/v42/calibration42.py

No behavioral labels are needed. Channel IDs are looked up exclusively for
the unscored calibration prefixes. Their gap percentile determines direction.
The five-fold diagnostic is an exploratory check within that same week.
"""
import os,csv,argparse
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
from scipy.fft import idct
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,balanced_accuracy_score

def calibration(info,ids,t):
    # Both arrays are already restricted to the first week.
    wanted=set(ids)
    assert len(wanted)==len(ids)==len(t)
    channels={}
    with info.open() as f:
        for r in csv.DictReader(f):
            i=int(r['FileID'])
            if i not in wanted:continue
            assert i not in channels
            channels[i]=int(r['Recording channel'])
            if len(channels)==len(wanted):break
    assert channels.keys()==wanted
    ch=np.array([channels[i] for i in ids])
    values=np.unique(ch)
    assert len(values)==2
    def high_gap(times):
        return max(values,key=lambda v:np.quantile(np.diff(times[ch==v]),.99))
    key=high_gap(t)
    assert key==high_gap(t+17291)
    return ch==key,int(key)

def fingerprints(bands,widths):
    def shape(z):
        power=np.exp((6*np.log(10))*z)
        return np.sqrt(power/power.sum(1,keepdims=True)).mean(0)
    assert widths.sum()==len(bands)
    for j,w in zip(widths.cumsum(),widths):
        b=bands[j-w:j]
        x=b[:,:28].astype(float)
        q=x[b[:,28]<=0]
        if len(q)==0:q=x
        yield np.r_[np.diff(x.mean(0),2),shape(x),
                    (q-q.mean(1,keepdims=True)).mean(0),np.diff(q.mean(0),2),shape(q)]

def views(mfcc,bands,widths):
    # Zero-padding the mean cepstrum gives a smoothed log-Mel envelope.
    mel=idct(mfcc[:,:32].astype(float),n=128,norm='ortho',axis=1)
    outer=np.c_[mel[:,:48],mel[:,-32:]]
    detail=np.stack(list(fingerprints(bands,widths)))
    return outer,np.c_[outer,detail]

def estimate(x,y,train):
    # All centering, scaling and coefficients are fitted on calibration rows.
    logits=[]
    for view in x:
        ref=view[train]
        z=((view-ref.mean(0))/ref.std(0).clip(1.e-6)).clip(-4,4)
        m=LogisticRegression(C=.2,class_weight='balanced',max_iter=600)
        m.fit(z[train],y[train])
        logits.append(m.decision_function(z))
    return expit(np.mean(logits,axis=0))

def run(a):
    a.out.mkdir(parents=True,exist_ok=True)
    for g in (1,2):
        with np.load(a.bench/f'target{g}.npz',allow_pickle=False) as d:
            ids,t=d['ids'],d['t']
            assert len(set(ids))==len(t) and (np.diff(t)>=0).all()
            n=int(t.searchsorted(t[0]+604800))
            assert n=={1:407,2:213}[g]
            y,key=calibration(a.info,ids[:n],t[:n])
            mfcc,bands,widths=d['mfcc'],d['bands'],d['lengths']
        x=views(mfcc,bands,widths)
        cal=[v[:n] for v in x]
        oof=np.empty(n)
        for test in np.array_split(np.arange(n),5):
            train=np.setdiff1d(np.arange(n),test)
            oof[test]=estimate(cal,y,train)[test]
        print('Group',g,'first week',n,'channel',key,'selected count',sum(y),
              'exploratory calibration AUC',roc_auc_score(y,oof),
              'balanced accuracy',balanced_accuracy_score(y,oof>.5),flush=True)
        b=estimate(x,y,np.arange(n))
        assert b.shape==(len(ids),) and ((0<=b)&(b<=1)).all()
        # Deliberately remove a tied event and the entire remaining suffix.
        k=next(i for i in range(n+512,len(t)) if t[i]==t[i-1])
        short=views(mfcc[:k],bands[:widths[:k].sum()],widths[:k])
        check=estimate(short,y,np.arange(n))
        np.testing.assert_allclose(b[:k],check,atol=1.e-9)
        np.testing.assert_array_equal(b[:k]>.5,check>.5)
        np.savez(a.out/f'p{g}.npz',ids=ids,b=b)
        print('Passed shift and prefix checks',g,len(t),k,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--bench',type=Path,default=Path('bench40'))
    ap.add_argument('--info',type=Path,default=Path('bench39/source/FileInfo.csv'))
    ap.add_argument('--out',type=Path,default=Path('bench42/calibration'))
    run(ap.parse_args())
