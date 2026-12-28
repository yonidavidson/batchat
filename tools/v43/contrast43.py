"""Learn feeding-like acoustic patterns from unlabelled, strictly earlier audio.
No calendar, channel identity, individual identity or target annotations.
"""
from experts43 import np,stream,P,TARGETS
from scipy.fft import idct
from calibration42 import fingerprints
import torch
torch.set_num_threads(1)

def spectra(d):
    mel=idct(d['mfcc'][:,:32].astype(float),n=128,norm='ortho',axis=1)
    outer=np.c_[mel[:,:48],mel[:,-32:]]
    detail=np.stack(list(fingerprints(d['bands'],d['lengths'])))
    return outer,detail,np.c_[outer,detail,d['mfcc'][:,:32]]

def learn(x,t,prior):
    # Fit independent logistic heads. A soft range of prevalences prevents collapse.
    n=len(t)
    ref=x[:n]
    x=((x-ref.mean(0))/ref.std(0).clip(1.e-6)).clip(-4,4)
    a=x[:n]
    # Joint objective uses the evidence from the two regimes in separate columns.
    y=(prior-prior.mean(0))/prior.std(0).clip(1.e-5)
    y=np.tile(y.clip(-2.5,2.5),(1,3))
    w0=np.linalg.solve(a.T@a+.03*n*np.eye(a.shape[1]),a.T@y)
    gen=np.random.default_rng(4349)
    w0+=np.repeat(gen.normal(size=(len(w0),3)),prior.shape[1],axis=1)*.12/np.sqrt(len(w0))
    tensor=lambda z:torch.tensor(z,dtype=torch.float)
    w=tensor(1.75*w0).requires_grad_()
    b=tensor(np.repeat([-.9,-.5,-.15],prior.shape[1])).requires_grad_()
    target=tensor(np.repeat([.19,.31,.43],prior.shape[1]))
    opt=torch.optim.Adam([w,b],lr=.035)
    a=tensor(a)
    y=tensor(y)
    r=t.searchsorted(t)
    links=np.stack([r-j for j in [1,2,3,4]],axis=1)
    i,j=np.where((links>=0)&(t[:,None]-t[links.clip(min=0)]<=1200))
    j=links[i,j]
    # Distant pairs are averaged within each anchor to limit the effect of bursts.
    l,r=t.searchsorted(t-50400),t.searchsorted(t-25200)
    valid=r>l
    if len(i)<8 or valid.sum()<8:return np.zeros((len(x)-n,prior.shape[1]))
    inv=tensor(1./(r-l).clip(1))[:,None]
    i,j,l,r=map(torch.as_tensor,(i,j,l,r))
    for step in range(75):
        opt.zero_grad()
        p=(a@w+b).sigmoid()
        mu=p.mean(0)
        near=((p[i]-mu)*(p[j]-mu)).mean(0)
        c=torch.cat([p.new_zeros((1,p.shape[1])),p.cumsum(0)])
        far=((c[r]-c[l])*inv*p)[valid].mean(0)
        # Descend on the sum across independent heads, without shared features.
        loss=(-near+1.2*far+3.0*(mu-target).square()-.12*(p*y).mean(0)
              +.003*w.square().sum(0))
        loss.sum().backward()
        opt.step()
    with torch.no_grad():
        p=(tensor(x)@w+b).sigmoid().numpy()
    h=(p[n:]-p[:n].mean(0))/p[:n].std(0).clip(.1)
    return h.reshape(len(h),3,-1).mean(1)

def adapt(v,t,n,prior):
    z=np.zeros_like(prior)
    for s in range(n,len(t),256):
        r=t.searchsorted(t[s])
        end=min(len(t),s+256)
        z[s:end]=np.mean([learn(x[:end],t[:r],prior[:r])[s-r:] for x in v],0)
    return z.clip(-1.75,2.25)
