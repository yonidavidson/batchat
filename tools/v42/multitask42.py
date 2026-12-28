"""V, joint context classification and source-channel prediction.

From the BatChat repository root after v40 and older41 preparation:
    python tools/v42/multitask42.py
    python tools/v42/multitask42.py --no9   # group 10 alone

No target channels, behavior labels or model outputs are used. FileInfo is
consulted only to create source supervision, before opening the target data.
"""
import os, sys, argparse, csv
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
sys.path.insert(0,'tools/v40')
from context40 import features, KEYS
torch.set_num_threads(2)
torch.set_num_interop_threads(1)
SEEDS=(4217,4241)

def load(path,ids,digests,group=None):
    with np.load(path,allow_pickle=False) as f:
        d={k:f[k] for k in KEYS+['ids','t']}
        dig=f['digest']
        if group is not None:
            assert (f['g']==group).all()
            assert not np.isin(np.abs(np.r_[f['caller'],f['other']]),np.arange(101,121)).any()
            d['y']=f['y'].astype(int)
            assert set(d['y'])=={-1,0,1,2,3}
        assert len(set(dig))==len(set(d['ids']))==len(d['t'])
        assert digests.isdisjoint(dig) and ids.isdisjoint(d['ids'])
        ids.update(d['ids'])
        digests.update(dig)
    return d

def inputs(d,n=None):
    a=features(d,ref=n)
    sound=a['sound']
    # Wide consists of sound followed by activity and contrasts with the
    # latest 4/24/64 earlier calls inside the 45/600/3600-second windows.
    hist=a['wide'][:,sound.shape[1]:]
    assert np.isfinite(sound).all() and np.isfinite(hist).all()
    return tuple(torch.tensor(x,dtype=torch.float32) for x in (sound,hist))

def source(a,ids,digests):
    files={10:a.bench/'adult10.npz'} if a.no9 else {9:a.older9,10:a.bench/'adult10.npz'}
    data={g:load(path,ids,digests,g) for g,path in files.items()}
    lookup={int(i):str(g) for g,d in data.items() for i in d['ids']}
    mic={}
    with a.info.open() as f:
        for r in csv.DictReader(f):
            i=int(r['FileID'])
            if i not in lookup:continue
            assert i not in mic and r['Treatment ID']==lookup[i]
            mic[i]=int(r['Recording channel'])
    assert mic.keys()==lookup.keys()
    blocks=[]
    for g,d in data.items():
        c=np.array([mic[i] for i in d['ids']])
        y=d['y']
        rates={v:(y[(c==v)&(y>=0)]==0).mean() for v in np.unique(c)}
        assert len(rates)==2 and len(set(rates.values()))==2
        key=max(rates,key=rates.get)
        b=(c==key).astype(int)
        print('source',g,'calls',len(c),'supervised',sum(y>=0),'channel',key,'counts',np.bincount(b),flush=True)
        # Each source-channel stratum gets the same share of auxiliary loss.
        weight=1./np.bincount(b)[b]
        blocks.append((*inputs(d),torch.from_numpy(y),torch.tensor(b,dtype=torch.float32),
                       torch.tensor(weight,dtype=torch.float32)))
    x,h,y,b,w=[torch.cat(v) for v in zip(*blocks)]
    keep=y>=0
    cw=torch.zeros_like(b)
    cw[keep]=1./torch.bincount(y[keep])[y[keep]].float()
    return x,h,y,b,cw/cw.mean(),w/w.mean()

class Network(nn.Module):
    def __init__(self,dim,history):
        super().__init__()
        def branch(n,k,p):
            return nn.Sequential(nn.Dropout(p),nn.Linear(n,k),nn.LayerNorm(k),nn.SiLU())
        self.shared=branch(dim,96,.32)
        self.aux=nn.Sequential(nn.Dropout(.20),nn.Linear(96,1))
        self.history=branch(history,48,.33)
        self.classifier=nn.Sequential(branch(144,64,.30),nn.Dropout(.23),nn.Linear(64,4))
    def forward(self,x,h):
        s=self.shared(x)
        return self.classifier(torch.cat((s,self.history(h)),1)),self.aux(s).squeeze(1)

def train(data,seed):
    x,h,y,b,cy,cb=data
    torch.manual_seed(seed)
    model=Network(x.size(1),h.size(1))
    opt=torch.optim.AdamW(model.parameters(),lr=.0025,weight_decay=.04)
    for epoch in range(12):
        losses=[]
        for i in torch.randperm(len(y)).split(192):
            opt.zero_grad(set_to_none=True)
            z,r=model(x[i],h[i])
            main=F.cross_entropy(z,y[i],label_smoothing=.05,ignore_index=-1,reduction='none')
            aux=F.binary_cross_entropy_with_logits(r,b[i],reduction='none')
            loss=(cy[i]*main+cb[i]*aux).mean()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
            losses.append(loss.item())
        if epoch in (0,11):print('fit',seed,epoch+1,np.mean(losses),flush=True)
    return model.eval()

@torch.inference_mode()
def infer(models,x,h):
    z,b=zip(*(m(x,h) for m in models))
    p=torch.stack(z).double().mean(0).softmax(1).numpy()
    b=torch.stack(b).double().mean(0).sigmoid().numpy()
    return p,b

def run(a):
    ids,digests=set(),set()
    data=source(a,ids,digests)
    models=[train(data,s) for s in SEEDS]
    out=(a.out/'no9' if a.no9 else a.out)/'v'
    out.mkdir(exist_ok=True,parents=True)
    for g in (1,2):
        d=load(a.bench/f'target{g}.npz',ids,digests)
        t=d['t']
        n=int(t.searchsorted(t[0]+604800))
        assert n=={1:407,2:213}[g]
        p,b=infer(models,*inputs(d,n))
        assert p.shape==(len(t),4) and b.shape==(len(t),)
        assert np.isfinite(p).all() and ((b>=0)&(b<=1)).all()
        np.testing.assert_allclose(p.sum(1),1.,atol=1e-10)
        # Deliberately cut through a tie. Exclude a simultaneous event and
        # every later event, then shift timestamps and verify both outputs.
        k=next(j for j in range(n+512,len(t)) if t[j-1]==t[j])
        short={name:v[:k] for name,v in d.items()}
        short['t']=short['t']+17291
        q,c=infer(models,*inputs(short,n))
        np.testing.assert_allclose(q,p[:k],atol=2e-6,rtol=1e-5)
        np.testing.assert_allclose(c,b[:k],atol=2e-6,rtol=1e-5)
        np.testing.assert_array_equal(q.argmax(1),p[:k].argmax(1))
        np.savez(out/f'p{g}.npz',ids=d['ids'],p=p,b=b)
        print('Passed disjoint, shift and tied-prefix checks',g,len(t),n,k,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--bench',type=Path,default=Path('bench40'))
    ap.add_argument('--older9',type=Path,default=Path('bench41/older9.npz'))
    ap.add_argument('--info',type=Path,default=Path('bench39/source/FileInfo.csv'))
    ap.add_argument('--out',type=Path,default=Path('bench42'))
    ap.add_argument('--no9',action='store_true')
    run(ap.parse_args())
