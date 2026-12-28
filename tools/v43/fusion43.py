"""Generate and save v43 predictions before opening any answers."""
from experts43 import np,stream,P,TARGETS,ARMS
from contrast43 import spectra,adapt
from room8 import combine,norm,boost,softmax
from scipy.special import expit
import sys
REGIMES=('target','no9')
MODELS=('X','A','G','S','B','H','D','HD')

def arrays(g,ids):
    def read(path,col='p'):
        with np.load(path) as a:
            np.testing.assert_array_equal(ids,a['ids'])
            return a[col].astype(float)
    data=[]
    for mode in REGIMES:
        scores={k:read(P/('target' if k=='C10' else mode)/'paths'/f'{k}-{g}.npz') for k in ARMS}
        data.append((scores,read(P/mode/'weights{}.npz'.format(g),'w'),
                     read(P/('' if mode=='target' else mode)/'attention'/f'p{g}.npz')))
    return data

def forward(d,n,v,data):
    t=d['t']
    base=combine(d,n,[a[0] for a in data])
    prior=np.stack([np.log(a['F'][:,0]/a['F'][:,3]) for a in base],axis=1)
    ss=adapt(v,t,n,prior)
    out=[]
    for j,((scores,w,a),b) in enumerate(zip(data,base)):
        log=lambda x:np.log(x.clip(1.e-14))
        z=log(b['X'])
        ell=np.stack([log(scores[k]) for k in ARMS],1)
        np.testing.assert_allclose(w.sum(1),1,atol=1.e-6)
        fixed=np.average(ell,axis=1,weights=[2,2,2,1,2])
        mix=(w[:,:,None]*ell).sum(1)
        gate=z+mix-fixed
        adjust=1.85*ss[:,j]
        blend=boost(gate,adjust)
        h=blend+.15*(log(a)-mix)
        # Low concentration of feeding-like calls 7–14 hours earlier.
        p=expit(2*norm(prior[:,j],t,n)-1.4)
        r=t.searchsorted(t-25200)
        l=t.searchsorted(t-50400)
        mass=np.r_[0.,p.cumsum()]
        prop=(mass[r]-mass[l]+1.)/(r-l+4.)
        delta=-.9*norm(np.log(prop),t,n).clip(-2,2)
        out.append(dict(X=b['X'],A=a,G=softmax(gate,1),S=softmax(boost(z,adjust),1),
                        B=softmax(blend,1),H=softmax(h,1),D=softmax(boost(z,delta),1),
                        HD=softmax(boost(h,delta),1)))
    return out

def main(g):
    d=stream(g,True)
    v=spectra(d)
    d={k:a for k,a in d.items() if k not in ('bands','lengths','lens','ns')}
    n=d['t'].searchsorted(d['t'][0]+604800)
    data=arrays(g,d['ids'])
    ans=forward(d,n,v,data)
    k=min(n+537,n+(len(d['t'])-n)//2)
    sub={name:x[:k] for name,x in d.items()}
    sub['t']=sub['t']+17291
    checks=forward(sub,n,[x[:k] for x in v],[({key:z[:k] for key,z in a.items()},w[:k],p[:k]) for a,w,p in data])
    # Verify that the strict adaptation alone gives the same strict result.
    one=forward(sub,n,[x[:k] for x in v],[({key:z[:k] for key,z in a.items()},w[:k],p[:k]) for a,w,p in data[1:]])[0]
    for mode,res,check in zip(REGIMES,ans,checks):
        assert tuple(res)==MODELS
        for name,p in res.items():
            assert np.isfinite(p).all() and p.shape==(len(d['t']),4)
            np.testing.assert_allclose(p.sum(1),1,atol=1.e-6)
            np.testing.assert_allclose(p[:k],check[name],atol=1.e-6)
            np.testing.assert_array_equal(p[:k].argmax(1),check[name].argmax(1))
            if mode=='no9':np.testing.assert_allclose(check[name],one[name],atol=1.e-5)
        np.savez(P/mode/f'pred{g}.npz',ids=d['ids'],**res)
        print('Saved and checked',mode,g,n,flush=True)
if __name__=='__main__':main(int(sys.argv[1]))
