"""Episode-aware transfer from the other summer colony. No target answers needed.
Use the parent directory with extracted private43, explore44, challenge45 and history45.
"""
import os,csv
from pathlib import Path
for k in ('MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier,ExtraTreesClassifier
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
CL=[0,1,3]

def load(g,mode):
    with np.load(ROOT/'private43'/('' if mode=='target' else 'no9')/f'scores{g}.npz') as z:
        d=dict(z)
    with np.load(ROOT/f'explore44/{mode}/joined{g}.npz') as z:
        np.testing.assert_array_equal(z['ids'],d['ids'])
        for k in ['F1','S1','S2','R1','R2','M1','M2','C','C2']:d[k]=z[k]
    with np.load(ROOT/f'history45/intervals{g}.npz') as f:
        np.testing.assert_array_equal(f['ids'],d['ids'])
        np.testing.assert_array_equal(f['t'],d['elapsed'])
        a={k:f[k] for k in ['s','end','cur']}
    return d,a

def earlier(t,n,x):
    r=t.searchsorted(t).clip(n)
    mu=x.cumsum(0)[r-1]/r[:,None]
    var=(x*x).cumsum(0)[r-1]/r[:,None]-mu*mu
    return ((x-mu)/np.sqrt(var.clip(.01))).clip(-3.,3.)

def odds(p):
    return np.log(p[:,:3].clip(1.e-9)/p[:,3,None].clip(1.e-9)).clip(-8,8)

def sums(v):
    return np.r_[np.zeros((1,v.shape[1])),v.cumsum(0)]

def features(d,a):
    t=d['elapsed']
    n=t.searchsorted(t[0]+604800)
    r=t.searchsorted(t)
    # Collapse earlier timestamps only. Record multiplicity at preceding events,
    # avoiding the number of files captured at the current instant.
    s,counts=np.unique(a['s'],return_counts=True)
    j=s.searchsorted(t,'left')
    end=a['end']
    order=np.argsort(end,kind='stable')
    e=end[order]
    assert np.all(end>a['s'])
    k=e.searchsorted(t,'left')
    # Completed segment duration/fragmentation, never the current catalog entry.
    num,total,mx,mn,span=a['cur'][order].T
    raw=np.c_[np.log1p(num),np.log1p(total*10),np.log1p(mx*10),np.log1p(span*10),
              total/span.clip(.01),num>=4,total<.10]
    live=earlier(e,int(max(e.searchsorted(t[n]),1)),raw)
    ordinary=np.r_[0,np.diff(s)]
    breaks=np.c_[counts>=2,ordinary<=5,ordinary<=30,ordinary>=300,
                 np.log1p(ordinary),np.log1p(ordinary)**2]
    time=sums(breaks)
    sound=sums(live)
    total_history=[]
    def delay(tt,b,c):
        return np.log1p(np.where(b>=c,t-tt[(b-c).clip(0)],21600))
    for lag in [1,4,16,64,256]:
        total_history.extend([delay(s,j,lag),delay(t,r,lag)])
    for dt in [10,45,180,900,3600,10800,43200]:
        left=s.searchsorted(t-dt)
        right=s.searchsorted(t-2*dt)
        count=j-left
        nc=np.log1p(count)
        selected=r-t.searchsorted(t-dt)
        total_history.extend([nc,nc-np.log1p(left-right),np.log1p(selected)-nc])
        if dt in (45,900,10800):
            stats=(time[j]-time[left])/(count[:,None]+1.0)
            l=e.searchsorted(t-dt)
            avg=(sound[k]-sound[l])/((k-l)[:,None]+1.)
            total_history.extend([stats,avg])
    for gap in [30,180,1200]:
        starts=np.maximum.accumulate(np.where(ordinary>=gap,np.arange(len(s)),0))
        first=np.r_[0,starts][j]
        active=(j>0)&(t-s[(j-1).clip(0)]<gap)
        total_history.extend([np.log1p(np.where(active,j-first,0)),
                       np.log1p(np.where(active,t-s[first],0))])
    total_history=np.column_stack(total_history)
    activity=earlier(t,n,total_history)
    expert=np.column_stack([odds(d[model]) for model in ['expert_N','expert_Q','expert_R','expert_T','expert_C10','A','XR','P','C','C2']])
    op=odds(d['P'])
    delta=np.c_[odds(d['S'])[:,0]-odds(d['XR'])[:,0],odds(d['D'])[:,0]-odds(d['XR'])[:,0],
                odds(d['S1'])[:,0]-op[:,0],odds(d['R2'])[:,1]-op[:,1],
                odds(d['M1'])[:,[0,1]]-op[:,[0,1]],odds(d['F1'])[:,[0,1]]-op[:,[0,1]]]
    # Recurrent acoustic evidence, sensitive to both intervening sound events and
    # elapsed gaps. The most recent bout fades when interrupted.
    targets=np.c_[d['C2'][:,CL],d['expert_N'][:,1],d['M1'][:,1],delta[:,0]]
    agg=sums(targets)
    context=[]
    for dt,begin in [(60,0),(300,0),(1800,0),(7200,1200),(50400,25200)]:
        b=t.searchsorted(t-begin);l=t.searchsorted(t-dt)
        context.append((agg[b]-agg[l])/((b-l)[:,None]+1.))
    idx=r[:,None]-np.arange(1,17)
    valid=idx>=0
    idx=idx.clip(0)
    age=t[:,None]-t[idx]
    intervening=j[:,None]-j[idx]
    assert (age[valid]>0).all()
    for dt,scale in [(120,4),(1200,16)]:
        w=valid*np.exp(-age.clip(0)/dt-intervening.clip(0)/scale)
        context.append(np.einsum('ij,ijk->ik',w,targets[idx])/(w.sum(1,keepdims=True)+.5))
    x=np.column_stack([expert,delta,*context,activity])
    assert np.isfinite(x).all()
    return x
def checked(g,mode):
    d,a=load(g,mode)
    x=features(d,a)
    t=d['elapsed']
    stop=next((i for i in range(len(t)//2,len(t)) if t[i]==t[i-1]),len(t)//2)
    prefix={k:v[:stop] for k,v in d.items()}
    # Exclude the entire tied catalog group, including current and all later
    # starts, when verifying the last available prefix row.
    sub={k:v[a['s']<t[stop-1]] for k,v in a.items()}
    prefix['elapsed']=prefix['elapsed']+90409
    sub['s']=sub['s']+90409
    sub['end']=sub['end']+90409
    xp=features(prefix,sub)
    np.testing.assert_allclose(x[:stop],xp,atol=1.e-7)
    return d,x,xp

def train(train,y,test,stop):
    scaler=StandardScaler().fit(train)
    x=scaler.transform(train).clip(-4,4)
    z=scaler.transform(test).clip(-4,4)
    c=np.bincount(y)
    def models():
        # Fit before seeing any target scores. Diverse learners emphasize
        # different forms of evidence: linear shifts, partitions and interactions.
        yield .41,.61,LogisticRegression(C=.018,max_iter=700)
        yield .19,.47,ExtraTreesClassifier(n_estimators=270,max_features=.15,min_samples_leaf=4,random_state=4601,n_jobs=1)
        for seed in [4607,4619]:
            yield .20,.5,HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=7,
                max_features=.38,learning_rate=.07,l2_regularization=3.,min_samples_leaf=16,
                early_stopping=False,random_state=seed)
    u=0
    for share,exponent,m in models():
        weight=c[y]**(-exponent)
        m.fit(x,y,sample_weight=weight/weight.mean())
        p=m.predict_proba(z)
        np.testing.assert_allclose(m.predict_proba(z[:stop]),p[:stop],atol=1.e-7)
        u+=share*np.log(p.clip(.0001))
    return u

def run(mode):
    dest=OUT/mode
    dest.mkdir(exist_ok=True)
    raw={i:checked(i,mode) for i in [1,2]}
    for g in [1,2]:
        src=3-g
        s,x,_=raw[src]
        d,z,short=raw[g]
        idx={v:i for i,v in enumerate(s['ids'])}
        assert set(idx).isdisjoint(d['ids'])
        with open(ROOT/'private43/predictions.csv') as f:
            pairs=[(idx[int(r['file'])],CL.index(int(r['truth']))) for r in csv.DictReader(f) if int(r['group'])==src]
        ii,y=np.array(pairs).T
        assert len(set(ii))==len(ii)=={1:760,2:1973}[src] and min(s['elapsed'][ii])>=604800
        u=train(x[ii],y,z,len(short))
        # Only destination-side frozen predictions may be mixed after fitting.
        with np.load(ROOT/f'challenge45/{mode}/pred{g}.npz') as a:
            np.testing.assert_array_equal(d['ids'],a['ids'])
            ref=d['C']
            np.testing.assert_array_equal(ref[:,2],a['H2'][:,2])
            log=lambda v:np.log(v[:,CL].clip(1.e-9))
            pz=.84*u+.16*log(ref)
            qz=.42*u+.32*log(a['R2'])+.26*log(a['H2'])
        def wrap(z):
            v=ref.copy()
            v[:,CL]=softmax(z,axis=1)*(1.-ref[:,2,None])
            assert np.isfinite(v).all() and v.min()>=0
            np.testing.assert_allclose(v.sum(1),1.)
            np.testing.assert_array_equal(v[:,2],ref[:,2])
            return v
        np.savez_compressed(dest/f'p{g}.npz',ids=d['ids'],p=wrap(pz),q=wrap(qz))
        print('Passed',mode,g,'training reference',src,len(ii),'prefix',len(short),'fields',z.shape[1],flush=True)
if __name__=='__main__':
    with threadpool_limits(1):
        for mode in ('target','no9'):run(mode)
