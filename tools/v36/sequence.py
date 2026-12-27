"""Fixed v36 transfer procedure. No clock fields enter the two untimed variants."""
import csv
import json
import numpy as np
from scipy.linalg import eigh
from scipy.special import softmax
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from build import BASE, PAIRS, Path
from tally import metrics
from inputs import manifest, rows_for, CONTEXTS
from context import minute, prior

def z(x):
    return ((x-x.mean(0))/x.std(0).clip(1e-5)).clip(-4,4)

def lag(x,a,n=12,seconds=1800,decay=.84):
    ix,d=a['ix'][:,:n],a['d'][:,:n]
    w=np.isfinite(d)*decay**np.arange(n)
    if seconds:
        w*=np.exp(-d/seconds)
    result=np.zeros_like(x)
    for j in range(n):
        result+=w[:,j,None]*x[ix[:,j]]
    return result/w.sum(1,keepdims=True).clip(1)

def density(a):
    d=a['d']
    durations=np.log1p(np.minimum(d[:,[0,1,2,4,7,15,31]],86400))
    counts=[np.log1p((d<s).sum(1)) for s in (10,60,300,1200,3600,14400)]
    return z(np.column_stack([durations,*counts]))

def stacked(a):
    return np.column_stack([a[k] for k in ['band','delta','cep','rhythm','envelope']])

def persistent(a,b,control=False):
    """Learn a source projection by agreement with the previous call.
    The PCA control sees the same values, but does not use their order."""
    x,t=stacked(a),stacked(b)
    if control:
        v=eigh(x.T@x)[1][:,::-1][:,:4]
    else:
        other=lag(x,a,1,None)
        gram=x.T@other/len(x)
        cov=x.T@x/len(x)
        v=eigh((gram+gram.T)/2,cov+20*np.eye(cov.shape[0]))[1][:,::-1][:,:4]
    return z(x@v),z(t@v)

def features(x,a,kind):
    if kind=='single': return x
    if kind=='gaps': return density(a)
    h=lag(x,a,seconds=None if kind=='no_gaps' else 1800)
    features=[x,h,np.abs(x-h)]
    if kind!='no_gaps':
        features.append(density(a))
    return np.column_stack(features)

def lda(x,y,t):
    model=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage='auto')
    return model.fit(x,y).predict_proba(t)

def pool(p,q):
    # Geometric average with 2/3 weight for persistent patterns, 1/3 for order.
    return softmax((1-1/3)*np.log(p.clip(1e-30))+1/3*np.log(q.clip(1e-30)),axis=1)

def predict(a,b,source_y,order):
    x,t=persistent(a,b)
    s,u=persistent(a,b,control=True)
    def branch(kind,x=x,t=t):
        return lda(features(x,a,kind),source_y,features(t,b,kind))
    main=branch('full')
    return dict(full=pool(main,order['combined']),
                order=order['combined'],order_no_mask=order['without_ssl'],
                local_order=order['local_combined'],
                sequence=pool(branch('full',s,u),order['without_ssl']),
                ssl=pool(branch('single'),order['local_combined']),
                single=pool(branch('single',s,u),order['local_without_ssl']),
                no_gaps=pool(branch('no_gaps'),order['combined']),
                gaps=branch('gaps'),persistent=main,
                no_mask=pool(main,order['without_ssl']))

def run(g):
    source=PAIRS[g]
    a,b=[dict(np.load(BASE/f'features{k}.npz')) for k in [source,g]]
    src=np.load(BASE/f'truth{source}.npz')['y']
    order=dict(np.load(BASE/'order'/f'order-{g}.npz'))
    ids=np.array([int(r['file']) for r in manifest(g)])
    assert np.array_equal(ids,order['ids'])
    p=predict(a,b,src,order)
    # Only this separate comparison sees minute of day.
    t,u=minute(rows_for([source])),minute(rows_for([g]))
    p['timed']=p['full']*prior(t,src,u)
    p['shifted_timed']=p['full']*prior(t,src,(u+360)%1440)
    np.savez(BASE/f'scores{g}.npz',ids=ids,**p)
    return p

if __name__=='__main__':
    for g in PAIRS:
        p=run(g)
        y=np.load(BASE/f'truth{g}.npz')['y']
        for k,v in p.items():
            m=metrics(y,v.argmax(1))
            print(g,k,round(m['ba']*100,3),m['sleep_tp'],m['sleep_fp'],[round(a*100,2) for a in m['recall']],flush=True)
