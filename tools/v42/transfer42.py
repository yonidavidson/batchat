"""v42 transfer. The only target metadata beyond sound and intervals is in equipment()."""
from pathlib import Path
import csv,sys
sys.path[:0]=['tools/v40','tools/v38']
import context40 as c
from expanding import ranks,norm
from scipy.special import softmax,logit
from scipy.linalg import eigh
import numpy as np

def scale(x):
    return (x-x.mean(0))/x.std(0).clip(1.e-8)

def linked(t):
    a,b=np.concatenate([np.column_stack([np.arange(j,len(t)),np.arange(len(t)-j)])
                        for j in range(1,6)]).T
    dt=t[a]-t[b]
    k=(dt>0)&(dt<1200)
    return a[k],b[k]

def project(x,ref,a,b,y):
    # Each view has its own eigenspace, shared by both training regimes.
    width=x.shape[1]
    x=x-x[:ref].mean(0)
    z=x[:ref]
    marginal=z.T@z/ref+.5*np.eye(width)
    lag=x[a].T@x[b]/len(a)
    ev,vec=eigh((lag+lag.T)*.5,marginal,subset_by_index=[width-6,width-1])
    h=x@vec
    h=(h-h[:ref].mean(0))/h[:ref].std(0).clip(1.e-8)
    corr=h[:ref].T@scale(y[:ref])/ref
    axis=h@(ev.clip(0)[:,None]**2*corr)
    return (axis[ref:]-axis[:ref].mean(0))/axis[:ref].std(0).clip(1.e-8)

def persist(x,t,n,y):
    # A block boundary that splits a tie excludes the entire tied set from training.
    out=np.zeros_like(y)
    for start in range(n,len(t),256):
        end=min(len(t),start+256)
        ref=t.searchsorted(t[start],side='left')
        a,b=linked(t[:ref])
        if len(a)<6:continue
        out[start:end]=np.mean([project(x[:end,:w],ref,a,b,y)[start-ref:]
                                for w in [32,160,x.shape[1]]],0)
    return np.clip(out,-2,2)

def recent(t,n,ell):
    right=t.searchsorted(t,side='left')
    left=np.maximum(t.searchsorted(t-1200),right-12)
    cum=np.vstack((np.zeros(4),np.cumsum(ell,0)))
    ref=np.maximum(right,n)
    mean=cum[ref]/ref[:,None]
    count=(right-left)[:,None]
    return ((cum[right]-cum[left]-count*mean)/(count+2)).clip(-2,2)

def boost(z,h):
    r=z.copy()
    r[:,0]+=h
    return r

def independent(d,n,arms):
    t=d['t']
    acoustic=ranks(c.origin(d),t,n)
    assert acoustic.shape==(len(t),378)
    logF=[np.log(u['F'].clip(1.e-14)) for u in arms]
    evidence=np.stack([z[:,0]-z[:,3] for z in logF],axis=1)
    signal=persist(acoustic,t,n,evidence)
    ans=[]
    for k,u in enumerate(arms):
        z=logF[k]
        s=boost(z,1.4*signal[:,k])
        w=.45*recent(t,n,z)
        bias=np.log([1.,1.25,.5,1.])
        j=s+w+bias
        aux=norm(logit(u['b'].clip(1.e-10,1-1.e-10)),t,n).clip(-2,2)
        h=boost((4*j+np.log(u['V'].clip(1.e-14)))/5,.7*aux)
        ans.append(dict(F=u['F'],S=softmax(s,1),K=softmax(z+w,1),P=softmax(z+bias,1),
                        J=softmax(j,1),V=u['V'],H=softmax(h,1)))
    return ans

def equipment(t,n,ch,u,out):
    # Separate channel-enabled benchmark. Decisions fixed for the entire test stream.
    uniq=np.unique(ch[:n])
    assert len(uniq)==2 and np.isin(ch,uniq).all()
    gaps={v:np.quantile(np.diff(t[:n][ch[:n]==v]),.99) for v in uniq}
    key=max(gaps,key=gaps.get)
    flag=ch==key
    out['M']=u['M']
    out['G']=softmax(boost(np.log(u['U'].clip(1.e-14)),np.where(flag,3.5,-2.5)),1)
    out['L']=softmax(boost(np.log(out['J'].clip(1.e-14)),np.where(flag,4.,-3.)),1)
    return int(key)

def load(g,folder,ids):
    with np.load(Path('bench41')/folder/f'probs{g}.npz') as a:
        np.testing.assert_array_equal(ids,a['ids'])
        u={k:a[k] for k in ('F','U','M')}
    with np.load(Path('bench42')/folder/'v'/f'p{g}.npz') as a:
        np.testing.assert_array_equal(ids,a['ids'])
        u.update(V=a['p'],b=a['b'])
    return u

def main():
    with open('bench39/source/FileInfo.csv') as f:
        channels={int(r['FileID']):int(r['Recording channel']) for r in csv.DictReader(f)
                  if r['Treatment ID'] in ('1','2')}
    folders=['','no9']
    for g in (1,2):
        d=c.summer(g)
        ids,t=d['ids'],d['t']
        n=t.searchsorted(t[0]+604800)
        assert len(ids)==len(set(ids)) and n=={1:407,2:213}[g]
        arms=[load(g,k,ids) for k in folders]
        out=independent(d,n,arms)
        ch=np.array([channels[i] for i in ids])
        end=n+769
        short={k:v[:end] for k,v in d.items()}
        short['t']=short['t']+17291
        subset=[{k:v[:end] for k,v in r.items()} for r in arms]
        test=independent(short,n,subset)
        for folder,u,r,sub,check in zip(folders,arms,out,subset,test):
            key=equipment(t,n,ch,u,r)
            assert key==equipment(short['t'],n,ch[:end],sub,check)
            for name,a in r.items():
                assert np.isfinite(a).all() and a.shape==(len(ids),4) and a.min()>=0
                np.testing.assert_allclose(a.sum(1),1,atol=1.e-6)
                np.testing.assert_allclose(a[:end],check[name],rtol=1.e-6,atol=1.e-7)
                np.testing.assert_array_equal(a[:end].argmax(1),check[name].argmax(1))
            np.savez(Path('bench42')/folder/f'probs{g}.npz',ids=ids,**r)
            print('Checked group',g,folder or 'filtered','selected channel',key,'outputs',list(r),flush=True)
if __name__=='__main__':main()
