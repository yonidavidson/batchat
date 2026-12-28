"""Additional development screen, restricted to role-known calls. No wall time as input."""
from compare38 import join, P, OUT, geometric, veto, save_table, metrics
from sequence import features,persistent,z,lag
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from filter37 import conditional,posterior
from activity import secs,count_features
from build import index
from pathlib import Path
from inputs import rows_for
import numpy as np, json,csv
from scipy.special import softmax
def stream(g):
    data=dict(np.load(f'bench36/features{g}.npz'))
    truth=dict(np.load(f'bench36/truth{g}.npz'))
    data.update(truth)
    data['t']=np.array([secs(r) for r in rows_for([g])])
    data['timeline']=np.array(sorted(secs(r) for f in sorted(Path('raw').glob('*/rows.json')) for r in json.loads(f.read_text()) if r['treatment']==str(g)))
    assert np.all(np.diff(data['t'])>=0) and len(data['timeline'])=={16:16404,17:18921}[g]
    order=np.load(f'bench36/order/order-{g}.npz')
    assert np.array_equal(data['ids'],order['ids'])
    data['order']=order['combined']
    return data
def extras(t,s):
    # Density in preceding intervals across several scales. The optional recurrence
    # view uses known 24-hour spacing only, never an absolute time of day.
    s=np.sort(s)
    end=s.searchsorted(t)
    def count(hi,lo=0):return s.searchsorted(t-lo)-s.searchsorted(t-hi)
    rates=[]; contrasts=[]
    for h in (30,120,300,600,1200,2400,3600,7200,14400,21600,43200):
        rates.append(np.log1p(count(h)))
        contrasts.append(np.log1p(count(h))-np.log1p(count(2*h,h)))
    repeat=[]
    for h in (600,1800,3600,7200,14400):
        n=np.zeros(len(t))
        for day in range(1,8):
            n+=count(day*86400+h,day*86400-h)
            if day in (1,3,7):repeat.append(np.log1p(n))
    return z(np.column_stack(rates+contrasts)),z(np.column_stack(repeat))
def direction(a,x,sign):
    t,s=a['t']*sign,a['timeline']*sign
    ix,d=index(t)
    ixmap=dict(ix=ix,d=d)
    reg=features(x,ixmap,'full')
    c,h,b=count_features(t,t)
    f,j,r=count_features(t,s)
    core=np.c_[c,h[:,6:],b,f,j,r]
    v,w=extras(t,s)
    v2,w2=extras(t,t)
    # Prior sound means by time windows, independent of the index of the call.
    T=np.argsort(t,kind='stable');axis=t[T]
    A=np.vstack((np.zeros((1,x.shape[1])),np.cumsum(x[T],axis=0)))
    end=axis.searchsorted(t)
    lags=[]
    for tau in [30,120,600,1800,7200,21600]:
        start=axis.searchsorted(t-tau)
        hist=(A[end]-A[start])/np.maximum(1,end-start)[:,None]
        lags.extend([hist,np.abs(x-hist)])
    return dict(reg=reg,core=core,slope=np.c_[v,v2],period=np.c_[w,w2],sound=np.column_stack(lags))
def views(a,x,offline):
    b=direction(a,x,1)
    ex=np.c_[a['rhythm'][:,[0,1,2,4,6,7,16,18]],a['envelope'][:,[0,1,3,5,10,11,13,15]]]
    basic=np.c_[b['reg'],ex,b['core']]
    if offline:
        c=direction(a,x,-1)
        basic=np.c_[basic,c['reg'][:,4:],c['core']]
        for k in ('slope','sound','period'):b[k]=np.c_[b[k],c[k]]
    return {'base':basic,'slope':np.c_[basic,b['slope']],'sound':np.c_[basic,b['sound']],
            'extended':np.c_[basic,b['sound'],b['slope']],'period':np.c_[basic,b['period']],
            'all':np.c_[basic,b['sound'],b['slope'],b['period']]}
def cache(g,a,b):
    x,t=persistent(a,b)
    pri,trans=conditional(a['ix'],a['d'],a['y'])
    out={}
    for offline in (False,True):
        src,dst=views(a,x,offline),views(b,t,offline)
        raw={}
        for key,X in src.items():
            for shrink in [.15,.35,.55,.75]:
                m=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage=shrink)
                u=m.fit(X,a['y']).predict_proba(dst[key])
                for order in [0,.2,1/3,.45]:
                    k=('offline' if offline else 'earlier')+f'_{key}_{shrink}_{order:.2f}'
                    raw[k]=geometric((1-order,u),(order,b['order']))
        pred=posterior(np.stack(list(raw.values()),1),b['ix'],b['d'],pri,trans)
        for i,k in enumerate(raw):out[k]=pred[:,i,:].astype('f')
    v37=json.loads(Path('data/v37/results.json').read_text())[str(g)]
    for name,key in [('offline','offline_base_0.35_0.20'),('past','earlier_base_0.15_0.33'),('past_alt','earlier_base_0.35_0.45')]:
        assert metrics(b['y'],out[key].argmax(1))['matrix']==v37[name]['matrix']
    np.savez(P/f'history{g}.npz',ids=b['ids'],**out)
    return out
def grid(g,b,estimates):
    sp,tr=join(g,1)
    assert np.array_equal(sp['ids'],b['ids'])
    Q={'ssl':tr['ssl'],'supervised':tr['supervised'],'matched':sp['uncertain']}
    results={}
    y=b['y']
    for key,p in estimates.items():
        blends={'alone':p,**{n:geometric((.8,p),(.2,v)) for n,v in Q.items()}}
        for n,q in blends.items():
            for k,pred in [('none',q.argmax(1)),('known',veto(q,sp['known_expert'])),('extra',veto(q,sp['uncertain_expert']))]:
                cm=np.bincount(4*y+pred,minlength=16).reshape(4,4)
                results[key+'_'+n+'_'+k]={f'{col}{g}':val for col,val in zip(['ba','tp','fp','feed','protest','perch','feed_as_sleep'],
                    [100*(cm.diagonal()/cm.sum(1)).mean(),cm[3,3],cm[:3,3].sum(),*cm.diagonal()[:3],cm[0,3]])}
    return results
def run():
    data={g:stream(g) for g in (16,17)}
    A,B=[grid(g,data[g],cache(g,data[33-g],data[g])) for g in (16,17)]
    rows=sorted([dict(setting=k,mean=(A[k]['ba16']+B[k]['ba17'])/2,**A[k],**B[k]) for k in A],key=lambda r:-r['mean'])
    save_table(OUT/'development.csv',rows)
    for regime in ['earlier','offline']:
        cutoff=(70.0189,59.43555,3076,4830,71,247) if regime=='earlier' else (70.7052,62.59329,3101,4982,65,237)
        top=[r for r in rows if r['setting'].startswith(regime)]
        strict=[r for r in top if all(r[k]>=v for k,v in zip(['ba16','ba17','tp16','tp17'],cutoff)) and r['fp16']<=cutoff[4] and r['fp17']<=cutoff[5]]
        for tag,rr in [('mean',top),('strict',strict),('group16',sorted(top,key=lambda r:-r['ba16']))]:
            print(regime,tag,len(rr),list(rr[0].values()) if rr else None)
if __name__=='__main__':run()
