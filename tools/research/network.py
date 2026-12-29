"""A small three-head attention classifier. NumPy only. Times are relative seconds."""
import numpy as np

def softmax(x):
    a=np.exp(x-x.max(-1,keepdims=True))
    return a/a.sum(-1,keepdims=True)

def pack(x,t):
    assert np.all(np.diff(t)>=0)
    i=t.searchsorted(t)[:,None]-np.arange(1,49)
    valid=i>=0
    i=i.clip(0)
    age=t[:,None]-t[i]
    assert (age[valid]>0).all()
    h=x[i,:9]*valid[:,:,None]
    # Three learned score functions, each with its own time prior.
    penalty=-age[:,:,None]/np.array([90.,900.,7200.])
    penalty[~valid]=-1.e5
    return x,h,penalty

def take(data,ii):
    return tuple(x[ii] for x in data)

def init(width,seed):
    rng=np.random.default_rng(seed)
    def w(a,b):
        return rng.normal(0,1/np.sqrt(a),(a,b))
    return dict(q=w(width,27)*.25,k=w(9,3)*.25,hidden=w(width+27,32),
                bias=np.zeros(32),out=w(32,3),intercept=np.zeros(3))

def forward(p,batch,grad=False):
    x,h,gap=batch
    q=(x@p['q']).reshape(-1,9,3)/3 + p['k']
    a=h@q+gap
    # Include a null key with unit mass, for sparse or empty history.
    att=softmax(np.pad(a.transpose(0,2,1),((0,0),(0,0),(0,1))))[:,:,:-1]
    features=np.c_[x,(att@h).reshape(len(x),27)]
    hidden=np.tanh(features@p['hidden']+p['bias'])
    logits=hidden@p['out']+p['intercept']
    if grad:return logits,(x,h,att,features,hidden)
    return logits

def back(p,c,d):
    x,h,att,f,z=c
    dz=(d@p['out'].T)*(1.-z*z)
    da=(dz@p['hidden'][-27:].T).reshape(-1,3,9)@h.transpose(0,2,1)
    da=att*(da-(da*att).sum(2,keepdims=True))
    dq=h.transpose(0,2,1)@da.transpose(0,2,1)
    return dict(out=z.T@d,intercept=d.sum(0),bias=dz.sum(0),hidden=f.T@dz,
                k=dq.sum(0),q=x.T@dq.reshape(len(x),27)/3)

def train(data,y,seed,epochs=25):
    rng=np.random.default_rng(seed+1000)
    p=init(data[0].shape[1],seed)
    m={k:np.zeros_like(x) for k,x in p.items()}
    v={k:np.zeros_like(x) for k,x in p.items()}
    w=np.bincount(y)[y]**(-.60)
    w=w/w.mean()
    target=.96*np.eye(3)[y]+.04/3
    step=0
    for epoch in range(1,epochs+1):
        for ii in np.array_split(rng.permutation(len(y)),int(np.ceil(len(y)/80))):
            step+=1
            a,c=forward(p,take(data,ii),True)
            grads=back(p,c,(softmax(a)-target[ii])*w[ii,None]/len(ii))
            for k,d in grads.items():
                m[k]=.9*m[k]+.1*d
                v[k]=.999*v[k]+.001*d*d
                p[k]-=.003*((m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1.e-8)+.035*p[k])
        if epoch in (20,25):yield {k:a.copy() for k,a in p.items()}

def edit(p,random_seed=None):
    """Edit the output weights only. Column order is feeding, mating protest, sleep."""
    model={k:a.copy() for k,a in p.items()}
    W=model['out']
    feeding=W[:,0]-.5*(W[:,1]+W[:,2])
    contrast=W[:,1]-W[:,2]
    delta=-.75*feeding*(feeding@contrast)/(feeding@feeding)
    if random_seed is not None:
        direction=np.random.default_rng(random_seed).normal(size=len(delta))
        delta=direction*(np.linalg.norm(delta)/np.linalg.norm(direction))
    W[:,1]+=.5*delta
    W[:,2]-=.5*delta
    np.testing.assert_allclose(W[:,1]+W[:,2],p['out'][:,1]+p['out'][:,2],atol=1e-14)
    if random_seed is None:
        np.testing.assert_allclose(feeding@(W[:,1]-W[:,2]),.25*(feeding@contrast),atol=1e-12)
    return model

def check():
    rng=np.random.default_rng(4701)
    x=rng.normal(size=(70,12))
    t=np.arange(70)*7
    t[15]=t[14]
    b=pack(x,t)
    p=init(12,47)
    y,c=forward(p,b,True)
    d=rng.normal(size=y.shape)
    for k,g in back(p,c,d).items():
        r=rng.normal(size=g.shape)
        def err(v):return np.sum(forward({**p,k:p[k]+v*r},b)*d)
        np.testing.assert_allclose((err(1e-6)-err(-1e-6))/2.e-6,(r*g).sum(),rtol=2.e-6,atol=1.e-7)
    np.testing.assert_allclose(y[:50],forward(p,pack(x[:50],t[:50]+27000)),atol=1e-12)
    x[14]*=-2.
    np.testing.assert_allclose(y[15],forward(p,pack(x,t))[15],atol=1e-12)
    e=edit(p)
    assert np.count_nonzero(e['out']!=p['out'])==64
    print('Passed gradient, tie, prefix, clock shift, weight edit and projection tests.')
if __name__=='__main__':check()
