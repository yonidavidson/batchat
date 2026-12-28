"""Expanding-reference version of the frozen first-week Transformer.

Run from project root with python tools/v38/online38.py after extracting
audit37/cohort.npz. Ignore the first seven calendar days in all metrics.
No future row updates the acoustic features attached to earlier events.
"""
import argparse,time
from pathlib import Path
import long38 as L
from long38 import torch, np, eigh, rank, normalize, get
from firstweek38 import train
from expanding import ranks,norm

def project(a):
    x=rank(a['x'])
    lag=x[a['ix'][:,0]]*np.isfinite(a['d'][:,:1])
    cov=x.T@x/len(x)
    cross=x.T@lag/len(x)
    v=eigh((cross+cross.T)/2,cov+20*np.eye(x.shape[1]))[1][:,::-1][:,:8]
    u=eigh(cov)[1][:,::-1][:,:12]
    return np.c_[v,u]

def pack(c,proj,t=None,n=None):
    if t is None:
        q=rank(c['x'])
        latent=normalize(q@proj)
        hist=normalize(c['h'])
    else:
        q=ranks(c['x'],t,n)
        latent=norm(q@proj,t,n)
        hist=norm(c['h'],t,n)
    sound=np.c_[latent,q[:,[0,1,2,32,33,34,160,161,208,209,256,257]],q[:,-10:]]
    return dict(sound=torch.tensor(sound,dtype=torch.float),h=torch.tensor(hist,dtype=torch.float),
        ix=torch.tensor(c['ix'],dtype=torch.long),
        age=torch.tensor(np.log1p(np.minimum(c['d'],86400))/5.-1.,dtype=torch.float),
        valid=torch.tensor(np.isfinite(c['d'])))

def run(f,g,out):
    L.START=time.perf_counter()
    data=dict(np.load(f))
    a,b=get(data,33-g),get(data,g)
    assert not set(a['ids'])&set(b['ids'])
    labeled=np.flatnonzero(data['known'][a['sel']])
    y=torch.tensor(data['y'][a['sel'][labeled]],dtype=torch.long)
    t=data['t'][b['sel']]
    days=t//86400
    n=int(np.sum(days<days.min()+7))
    assert n=={16:74,17:243}[g]
    print('target, adaptation, score-only',g,n,len(t)-n,flush=True)
    proj=project(a)
    Am=pack(a,proj)
    Bm=pack(b,proj,t,n)
    # Rebuild raw inputs with everything beyond the scored prefix removed.
    m=n+512
    short=get({k:v[b['sel'][:m]] for k,v in data.items() if k not in ('y','known')},g)
    assert np.array_equal(short['ids'],b['ids'][:m])
    small=pack(short,proj,t[:m],n)
    for k,v in small.items():torch.testing.assert_close(Bm[k][:m],v,rtol=1.e-5,atol=1.e-6)
    values=[train(Am,Bm,small,torch.from_numpy(labeled),y,s,True) for s in L.SEEDS]
    p=np.mean(values,axis=0)
    assert p.shape==(len(b['ids']),4) and np.isfinite(p).all()
    np.testing.assert_allclose(p.sum(1),1.,atol=1e-6)
    out.mkdir(parents=True,exist_ok=True)
    np.savez(out/f'online{g}.npz',ids=b['ids'],ssl=p)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,default=Path('audit37/cohort.npz'))
    p.add_argument('--out',type=Path,default=Path('bench38/transform'))
    p.add_argument('--target',type=int,choices=(16,17))
    args=p.parse_args()
    for g in ((args.target,) if args.target else (16,17)):
        run(args.input,g,args.out)
