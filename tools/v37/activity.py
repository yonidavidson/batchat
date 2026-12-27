"""Exploratory context sweep. The foreground includes eligible test calls only.
The archive also includes earlier ambiguous calls, with no labels, role or ID predictors.
All normalization is transductive within a chamber as in the v36 development study.
"""
import sys,glob,json,csv
from pathlib import Path
from datetime import datetime
import numpy as np
from scipy.special import softmax
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
sys.path.insert(0,'tools/v36')
from build import index
from sequence import z,lag,features,persistent,pool,lda
from inputs import rows_for
from filter37 import conditional,posterior
from report import save_table
D=Path('bench37/dev37')
D.mkdir(exist_ok=True,parents=True)
R=D.parent/'rnn37'
pairs=(16,17)
def secs(r):
    return int((datetime.strptime(r['day']+r['time'],'%y%m%d%H%M%S')-datetime(2012,12,18)).total_seconds())
def count_features(t,stream):
    s=np.sort(stream)
    left=s.searchsorted(t)
    # Relative timings only. Omit events tied with the query.
    def until(sec):return s.searchsorted(t-sec)
    def period(a,b):return np.log1p(until(a)-until(b))
    bins=[0,5,20,60,180,600,1800,3600,7200,14400,21600,28800,43200]
    cnt=z(np.column_stack([period(a,b) for a,b in zip(bins,bins[1:])]))
    d=np.column_stack([np.where(left>=k,np.minimum(86400,t-s[(left-k).clip(min=0)]),86400) for k in (1,2,3,5,8,16,32,64,128)])
    duration=z(np.log1p(d))
    # Silence, burst position, long and short term activity.
    u=np.diff(s,prepend=s[0]-86400)
    out=[]
    for tau in [60,600,1800,3600,7200,14400]:
        start=np.r_[0,np.maximum.accumulate(np.where(u>=tau,np.arange(len(u)),0))][left]
        out.extend([np.log1p(left-start),np.log1p(np.where(left==0,0,np.minimum(t-s[start],86400)))])
    burst=z(np.column_stack(out))
    return cnt,duration,burst
def build(g):
    a=dict(np.load(f'bench36/features{g}.npz'))
    truth=dict(np.load(f'bench36/truth{g}.npz'))
    rows=rows_for([g]);t=np.array([secs(r) for r in rows])
    assert np.all(np.diff(t)>=0)
    assert np.array_equal([r['file'] for r in rows],truth['ids'])
    ts=np.array([secs(r) for p in sorted(glob.glob('raw/*/rows.json')) for r in json.load(open(p)) if int(r['treatment'])==g])
    assert np.array_equal(index(t)[1],a['d'])
    c,h,b=count_features(t,t);f,j,r=count_features(t,ts)
    assert all(np.allclose(x,y) for x,y in zip((f,j,r),count_features(t+40191,ts+40191)))
    aux=dict(short=c[:,:8],long=c[:,7:],bins=c,history=h[:,5:],burst=b,wide=f,archive=j,bouts=r,
             activity=np.c_[c,h[:,6:],b],dense=np.c_[f,j,r],multi=np.c_[f,j,c,h[:,6:]],context=np.c_[c,h[:,6:],b,f,j,r])
    a['aux']=aux
    a['order']=np.load(f'bench36/order/order-{g}.npz')['combined']
    a['t']=t
    a['y']=truth['y']
    a['nn']=np.load(R/f'batch-{g}.npz')['neural'].astype(float)
    a['timing']=np.load(f'bench36/scores{g}.npz')['timed']/np.load(f'bench36/scores{g}.npz')['full']
    return a

def get_views(a,x):
    t=a['t']
    ix,d=index(-t)
    rev=dict(ix=ix,d=d)
    m=features(x,a,'full')
    short=features(x,a,'no_gaps')
    f=features(x,rev,'full')
    q=features(x,rev,'no_gaps')
    assert ((ix>np.arange(len(t))[:,None]) | ~np.isfinite(d)).all()
    o=dict(base=m,nogap=short,offline=np.c_[m,f[:,4:]],offlineNoGap=np.c_[short,q[:,4:]])
    ex=np.c_[a['rhythm'][:,[0,1,2,4,6,7,16,18]],a['envelope'][:,[0,1,3,5,10,11,13,15]]]
    o.update(extra=np.c_[m,ex],offlineExtra=np.c_[m,f[:,4:],ex],nogapExtra=np.c_[short,ex],offlineNoGapExtra=np.c_[short,q[:,4:],ex])
    for k,v in a['aux'].items():
        o[k]=np.c_[m,v]
        o['new_'+k]=np.c_[short,v]
        o['extra_'+k]=np.c_[m,ex,v]
    return o

def train(a,b):
    x,u=persistent(a,b)
    v,w=get_views(a,x),get_views(b,u)
    y=a['y']
    preds={}
    for k,s in v.items():
        for name,model in [
          ('LDA',LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage='auto')),
          ('shrink',LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage=.15)),
          ('lr',LogisticRegression(class_weight='balanced',C=.07,max_iter=500))]:
            preds[k+'-'+name]=model.fit(s,y).predict_proba(w[k])
    return preds
def scoring(g,b,a):
    orig=train(a,b)
    raw={}
    for k,v in orig.items():
        for w in [0,1/3,.5]:
            raw[k+f'-o{w:.2f}']=softmax((1-w)*np.log(v.clip(1e-15))+w*np.log(b['order'].clip(1e-15)),1)
        if not ('nogap' in k.lower()):
            raw[k+'-nn']=softmax((np.log(b['nn'].clip(1e-15))+np.log(v.clip(1e-15))+np.log(b['order'].clip(1e-15)))/3,1)
    coef=conditional(a['ix'],a['d'],a['y'])
    eligible=[k for k in raw if 'nogap' not in k.lower()]
    for j in range(0,len(eligible),64):
        keys=eligible[j:j+64]
        filt=posterior(np.stack([raw[k] for k in keys],axis=1),b['ix'],b['d'],*coef)
        for l,k in enumerate(keys):
            raw[k+'-T']=filt[:,l,:].astype('f')
    for k in list(raw):
        if not ('nogap' in k.lower() or 'offline' in k):
            raw[k+'-clock']=raw[k]*b['timing']
    raw['v37']=np.load(R/f'batch-{g}.npz')['final']
    raw['v37-clock']=raw['v37']*b['timing']
    y=b['y']
    out={}
    for k,v in raw.items():
        p=v.argmax(1)
        cm=np.bincount(4*y+p,minlength=16).reshape(4,4)
        out[k]={f'{col}{g}':val for col,val in zip(['ba','tp','fp','feed','protest','perch'],
          [100*(cm.diagonal()/cm.sum(1)).mean(),cm[3,3],cm[:3,3].sum(),*cm.diagonal()[:3]])}
    np.savez(D/f'activity-{g}.npz',**{k:v.argmax(1).astype('b') for k,v in raw.items()})
    return out
def bucket(k):
    if 'offline' in k:return 'offlineNoGap' if 'NoGap' in k else 'offline'
    if 'nogap' in k:return 'nogap'
    if 'clock' in k:return 'clock'
    return 'causal'
if __name__=='__main__':
    ab={g:build(g) for g in pairs}
    v,w=[scoring(g,ab[g],ab[33-g]) for g in pairs]
    rows=sorted([dict(setting=k,kind=bucket(k),mean=(v[k]['ba16']+w[k]['ba17'])/2,**v[k],**w[k]) for k in v],key=lambda r:-r['mean'])
    save_table(D/'activity.csv',rows)
    for t in ['causal','offline','nogap','offlineNoGap','clock']:
        top=[r for r in rows if r['kind']==t]
        print(len(top),top[0])
        if t=='causal':
            print([r for r in top if r['ba17']>56.21 and r['tp16']>=2815 and r['tp17']>=4216 and r['fp16']<=78 and r['fp17']<=237][:2])
