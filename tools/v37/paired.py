"""Fixed role-uncertain transfer comparison. Run from repository root."""
import sys,json,csv,glob
from pathlib import Path
ROOT=Path('audit37')
sys.path[:0]=['tools/v36','tools/v35']
import numpy as np
from scipy.linalg import eigh
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
import torch
import activity as ac
import neural37 as nn
from patch_order import history,rank_features
from sequence import pool,z,lag,features,lda
from filter37 import conditional,posterior
from build import index
from tally import metrics
from report import save_table
KEYS=('mfcc','motion','rhythm','shape')
ARMS='ABCD'
TESTS=['CB','CA','DB','DA']
def streams(data,g,known):
    sel=(data['g']==g)&(data['known']==known)
    t=data['t'][sel]
    assert (np.diff(t)>=0).all()
    ix,d=index(t)
    assert np.all(t[ix][np.isfinite(d)]<np.broadcast_to(t[:,None],d.shape)[np.isfinite(d)])
    a=dict(ix=ix,d=d,t=t,ids=data['ids'][sel])
    if known:a['y']=data['y'][sel].astype(int)
    for k in KEYS:a[k]=rank_features(data[k][sel].astype(float))
    tt=np.array([ac.secs(r) for p in sorted(glob.glob('raw/*/rows.json')) for r in json.load(open(p)) if int(r['treatment'])==g])
    assert len(tt)=={16:16404,17:18921}[g]
    c,h,b=ac.count_features(t,t)
    f,j,r=ac.count_features(t,tt)
    a['archive']=np.c_[c,h[:,6:],b,f,j,r]
    return a
def order(a,b,previous):
    def view(z,k):return history(z[k],z['t']) if previous else z[k]
    out=[]
    for k in KEYS:
        x,t=view(a,k),view(b,k)
        model=LogisticRegression(C=4/x.shape[1],class_weight='balanced',max_iter=700,tol=2e-5)
        out.append(model.fit(x,a['y']).predict_proba(t))
    return np.mean(out,0)
def representation(a,b):
    x,u=[np.column_stack([m[k] for k in KEYS]) for m in (a,b)]
    gram=x.T@lag(x,a,1,None)/len(x)
    v=eigh((gram+gram.T)/2,x.T@x/len(x)+20*np.eye(x.shape[1]))[1][:,::-1][:,:4]
    return z(x@v),z(u@v)
def predict(a,b):
    assert 'y' not in b and not set(a['ids'])&set(b['ids'])
    x,t=representation(a,b)
    y=a['y']
    q=order(a,b,True)
    single=pool(lda(x,y,t),order(a,b,False))
    fa,fb=features(x,a,'full'),features(t,b,'full')
    m=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage='auto').fit(fa,y)
    base=pool(m.predict_proba(fb),q)
    ea,eb=[np.c_[f,c['rhythm'][:,:8],c['shape'][:,:8]] for c,f in [(a,fa),(b,fb)]]
    X=nn.values(a,x,m.decision_function(fa),'compact',ea)
    Z=nn.values(b,t,m.decision_function(fb),'compact',eb)
    learned=np.mean([nn.fit(X,Z,torch.tensor(y,dtype=torch.long),'mlp',1,seed,'sample')[16] for seed in nn.SEEDS],axis=0)
    new=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage=.15)
    rich=new.fit(np.c_[ea,a['archive']],y).predict_proba(np.c_[eb,b['archive']])
    pri,trans=conditional(a['ix'],a['d'],y)
    nnout,context=posterior(np.stack([pool(learned,q),pool(rich,q)],axis=1),b['ix'],b['d'],pri,trans).transpose(1,0,2)
    return dict(A=single,B=base,C=nnout,D=context)
def exact(contrib):
    # Enumerate absolute signed sums in halves to avoid a full 2^n by n matrix.
    mid=len(contrib)//2
    def sums(arr):
        s=np.zeros(1)
        for a in arr:s=np.r_[s+a,s-a]
        return s
    dist=np.abs(sums(contrib[:mid])[:,None]+sums(contrib[mid:]))
    return float(np.mean(dist>=abs(np.sum(contrib))-1e-12))
def holm(p):
    order=np.argsort(p)
    adjusted=np.empty(len(p))
    adjusted[order]=np.maximum.accumulate(np.array(p)[order]*np.arange(len(p),0,-1)).clip(max=1.)
    return adjusted.tolist()
def test(contrib):
    n=len(contrib)
    draws=np.random.default_rng(3737).multinomial(n,np.repeat(1/n,n),50000)
    return dict(delta_pp=float(contrib.sum()),blocks=n,positive=int((contrib>1e-12).sum()),
        exact_p=exact(contrib),ci_fixed_pp=np.percentile(draws@contrib,[2.5,97.5]).tolist())
def evaluate(allpred,d):
    reports,rows,blocks={},[],[]
    bytest={k:np.zeros(21) for k in TESTS}
    for g in [16,17]:
        mask=(d['g']==g)&(~d['known'])
        y=d['y'][mask].astype(int)
        ids=d['ids'][mask]
        wk=d['t'][mask]//604800
        answers=allpred[g]
        assert np.array_equal(ids,answers['ids']) and np.array_equal(np.unique(wk),np.arange(21))
        p={k:answers[k].argmax(1) for k in ARMS}
        reports[g]={k:metrics(y,v) for k,v in p.items()}
        for i,ident in enumerate(ids):
            rows.append(dict(file=ident,group=g,week=wk[i],truth=y[i],**{k:p[k][i] for k in ARMS}))
        for k in TESTS:
            gain=(p[k[0]]==y).astype(float)-(p[k[1]]==y)
            diff=100*gain/(8*np.bincount(y)[y])
            bytest[k]+=np.bincount(wk,weights=diff,minlength=21)
    for i in range(21):
        blocks.append(dict(week=i,**{k:bytest[k][i] for k in TESTS}))
    save_table(ROOT/'secondary_predictions.csv',rows)
    save_table(ROOT/'week_contributions.csv',blocks)
    results=dict(cohorts=reports,mean_ba={k:float(np.mean([reports[g][k]['ba'] for g in (16,17)])) for k in ARMS})
    for length in [1,2]:
        r={k:test(np.add.reduceat(bytest[k],np.arange(0,21,length))) for k in TESTS}
        p=[r[k]['exact_p'] for k in TESTS]
        for k,v in zip(TESTS,holm(p)):
            r[k]['holm_4']=v
            assert abs(100*(results['mean_ba'][k[0]]-results['mean_ba'][k[1]])-r[k]['delta_pp'])<1e-9
        for k,v in zip(TESTS[:2],holm(p[:2])):r[k]['original_holm_2']=v
        results['weeks'+str(length)]=r
    (ROOT/'secondary.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    print(results['mean_ba'],results['weeks1'],results['weeks2'])
def main():
    d=dict(np.load(ROOT/'cohort.npz'))
    estimates={}
    for g in (16,17):
        source,target=streams(d,33-g,True),streams(d,g,False)
        pred=predict(source,target)
        for k,v in pred.items():
            assert np.isfinite(v).all()
            np.testing.assert_allclose(v.sum(1),1.,atol=1e-6)
        estimates[g]=dict(ids=target['ids'],**pred)
        np.savez(ROOT/f'prob-{g}.npz',**estimates[g])
    evaluate(estimates,d)
if __name__=='__main__':main()
