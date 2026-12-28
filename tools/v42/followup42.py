"""Supplementary score updates. No summer answers or post-calibration channels."""
from transfer42 import np,Path,softmax,eigh,c,norm,ranks,scale,boost

def covariance(x,t,lo,hi):
    left,right=t.searchsorted(t-3600*hi),t.searchsorted(t-3600*lo)
    cs=np.concatenate(([np.zeros(x.shape[1])],x.cumsum(0)),0)
    count=right-left
    # Give less leverage to the most crowded segments.
    z=(x/(count+1)[:,None]).T@(cs[right]-cs[left])
    return (z+z.T)/(2*(count/(count+1)).sum().clip(1.e-8))

def projection(x,t,r,y):
    z=(x-x[:r].mean(0))/x[:r].std(0).clip(1.e-5)
    z=z.clip(-5,5)
    a=z[:r]
    m=a.T@a/r+.1*np.eye(z.shape[1])
    d=covariance(a,t[:r],.1,2)-covariance(a,t[:r],7,14)
    ev,v=eigh(d,m,subset_by_index=[len(m)-8,len(m)-1])
    p=z@v
    p=(p-p[:r].mean(0))/p[:r].std(0).clip(1.e-8)
    weights=(p[:r].T@scale(y[:r]))/r
    h=p@(weights*ev[:,None].clip(0)**3)
    return (h-h[:r].mean(0))/h[:r].std(0).clip(1.e-8)

def adjustments(t,n,x,y):
    views=[x[:,:32],x,ranks(x[:,:32],t,n)]
    adj=np.zeros_like(y)
    for start in range(n,len(t),256):
        r=t.searchsorted(t[start])
        end=min(len(t),start+256)
        adj[start:end]=np.mean([projection(a[:end],t,r,y)[start:end] for a in views],0)
    close=t.searchsorted(t)-t.searchsorted(t-7200)
    far=t.searchsorted(t-7*3600)-t.searchsorted(t-14*3600)
    speed=norm(np.log((close+1)/2)-np.log((far+1)/7),t,n)
    return adj.clip(-2,2),speed.clip(-2,2)

def apply(t,n,x,arms,b):
    y=np.stack([np.log(a['F'][:,0]/a['F'][:,3]) for a in arms],axis=1)
    adj,speed=adjustments(t,n,x,y)
    out=[]
    for i,a in enumerate(arms):
        j=np.log(a['J'].clip(1.e-14))
        # J / S * F removes exactly the short-timescale adjustment before adding W.
        w=boost(j-np.log(a['S'])+np.log(a['F']),1.5*adj[:,i])
        xx=boost(j,.8*speed)
        out.append(dict(J=a['J'],W=softmax(w,1),X=softmax(xx,1),Y=softmax((w+xx)*.5,1),
                        E=softmax(boost(j,7*b-3),1),D=a['D'],L=a['L']))
    return out

def main():
    root=Path('bench42')
    for g in (1,2):
        d=c.summer(g)
        t,ids=d['t'],d['ids']
        n=t.searchsorted(t[0]+604800)
        x=d['mfcc'].astype(float)
        arms=[]
        for s in ('','no9'):
            with np.load(root/s/f'probs{g}.npz') as a,np.load(Path('bench41')/s/f'probs{g}.npz') as prev:
                np.testing.assert_array_equal(a['ids'],ids)
                np.testing.assert_array_equal(prev['ids'],ids)
                arms.append({**{k:a[k] for k in ('F','S','J','L')},'D':prev['D']})
        with np.load(root/'calibration'/f'p{g}.npz') as f:
            np.testing.assert_array_equal(f['ids'],ids)
            b=f['b']
            assert b.shape==ids.shape and ((b>=0)&(b<=1)).all()
        scores=apply(t,n,x,arms,b)
        h=n+684
        checks=apply(t[:h]+17291,n,x[:h],[{k:v[:h] for k,v in a.items()} for a in arms],b[:h])
        for folder,m,q in zip(('','no9'),scores,checks):
            for name,z in m.items():
                assert z.shape==(len(t),4) and np.isfinite(z).all()
                np.testing.assert_allclose(z.sum(1),1,atol=1.e-6)
                np.testing.assert_allclose(z[:h],q[name],atol=1.e-7)
                np.testing.assert_array_equal(z[:h].argmax(1),q[name].argmax(1))
            dest=root/folder/'extra'
            dest.mkdir(exist_ok=True,parents=True)
            np.savez(dest/f'probs{g}.npz',ids=ids,**m)
        print('Passed both regimes',g,flush=True)
if __name__=='__main__':main()
