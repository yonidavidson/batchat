"""Q: supervised short-memory GRU on the two adult streams.
Run from the repository root: python tools/v41/sequence41.py
Only source rows with a four-class label contribute to the training loss.
"""
import os,sys,argparse
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
sys.path.insert(0,'tools/v40')
from context40 import KEYS,features
torch.set_num_threads(2)
torch.set_num_interop_threads(1)
SEEDS=(4163,4177)
LENGTH=12

def design(d,ref=None):
    t=d['t']
    a=features(d,ref=ref)
    x=np.c_[a['sound'],a['activity']].astype('f')
    first=t.searchsorted(t,side='left')
    prior=first[:,None]+np.arange(-LENGTH,0)
    ok=prior>=0
    prior=prior.clip(min=0)
    dt=t[:,None]-t[prior]
    assert np.all(dt[ok]>0) and np.isfinite(x).all()
    # Elapsed time relative to this call, rescaled to a bounded range.
    gap=np.log1p(dt.clip(0,86400))/np.log1p(86400)
    history=np.concatenate((x[prior],gap[:,:,None],ok[:,:,None]),2).astype('f')
    history[~ok]=0
    return torch.from_numpy(x),torch.from_numpy(history)

def stream(path,ids,digests,group=None):
    with np.load(path,allow_pickle=False) as f:
        d={k:f[k] for k in KEYS+['t','ids']}
        if group is not None:
            assert np.all(f['g']==group)
            assert not np.isin(np.abs(np.r_[f['caller'],f['other']]),np.arange(101,121)).any()
            d['y']=f['y'].astype(int)
            assert set(d['y'])=={-1,0,1,2,3}
        dig=f['digest']
        assert len(set(dig))==len(set(d['ids']))==len(d['t'])
        assert ids.isdisjoint(d['ids']) and digests.isdisjoint(dig)
        ids.update(d['ids'])
        digests.update(dig)
    return d

class Sequence(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.current=nn.Sequential(nn.Dropout(.36),nn.Linear(n,72),nn.LayerNorm(72),nn.SiLU(),nn.Dropout(.30))
        self.past=nn.Sequential(nn.Dropout(.40),nn.Linear(n,32),nn.LayerNorm(32),nn.SiLU())
        self.gru=nn.GRU(34,32,batch_first=True)
        self.head=nn.Sequential(nn.Dropout(.18),nn.Linear(72+32,4))
    def forward(self,x,h):
        prev=self.past(h[:,:,:-2])*h[:,:,-1:]
        _,state=self.gru(torch.cat((prev,h[:,:,-2:]),dim=-1))
        return self.head(torch.cat((self.current(x),state[0]),dim=-1))

def train(data,seed):
    torch.manual_seed(seed)
    x,h,y=data
    m=Sequence(x.shape[1])
    opt=torch.optim.AdamW(m.parameters(),lr=.0025,weight_decay=.04)
    weights=1./y.bincount()[y].float()
    for ep in range(12):
        loss=[]
        for i in torch.multinomial(weights,len(y),replacement=True).split(128):
            opt.zero_grad(set_to_none=True)
            cost=F.cross_entropy(m(x[i],h[i]),y[i],label_smoothing=.055)
            cost.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),1.5)
            opt.step()
            loss.append(cost.item())
        if ep in (0,5,11):print('fit',seed,ep+1,float(np.mean(loss)),flush=True)
    return m.eval()

@torch.inference_mode()
def predict(models,d,n):
    x,h=design(d,n)
    p=[]
    for i in torch.arange(len(x)).split(128):
        z=torch.stack([m(x[i],h[i]) for m in models]).mean(0)
        p.append(z.double().softmax(1).numpy())
    return np.vstack(p)

def run(a):
    ids,digests=set(),set()
    parts=[]
    for g,path in [(9,a.older9),(10,a.bench/'adult10.npz')]:
        d=stream(path,ids,digests,g)
        x,h=design(d)
        y=torch.tensor(d['y'],dtype=torch.long)
        k=y>=0
        parts.append((x[k],h[k],y[k]))
        print('source',g,len(y),y[k].bincount().tolist(),flush=True)
    data=[torch.cat(v) for v in zip(*parts)]
    models=[train(data,s) for s in SEEDS]
    a.out.mkdir(parents=True,exist_ok=True)
    for g in (1,2):
        d=stream(a.bench/f'target{g}.npz',ids,digests)
        t=d['t']
        n=int(t.searchsorted(t[0]+604800))
        assert n=={1:407,2:213}[g]
        p=predict(models,d,n)
        assert p.shape==(len(t),4) and np.isfinite(p).all()
        np.testing.assert_allclose(p.sum(1),1.,atol=1e-10)
        k=n+512
        short={name:x[:k] for name,x in d.items()}
        short['t']=short['t']+17291
        q=predict(models,short,n)
        np.testing.assert_allclose(p[:k],q,atol=2e-6,rtol=1.e-5)
        np.testing.assert_array_equal(p[:k].argmax(1),q.argmax(1))
        np.savez(a.out/f'q{g}.npz',ids=d['ids'],p=p)
        print('Passed prefix, overlap, tie checks',g,len(t),n,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--bench',type=Path,default=Path('bench40'))
    ap.add_argument('--older9',type=Path,default=Path('bench41/older9.npz'))
    ap.add_argument('--out',type=Path,default=Path('bench41/neural'))
    run(ap.parse_args())
