"""A small current-query Transformer over up to 48 earlier calls.

From the project root after preparing the v40, v41 and optional group 8 inputs:
    python tools/v43/attention43.py
    python tools/v43/attention43.py --no9
The fit uses four source contexts. Out-of-scope source calls are history only.
Only ranks, earlier activity, relative lag and elapsed time enter the network.
"""
import argparse,json,os,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
sys.path.insert(0,'tools/v40')
import context40 as c
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(2)
torch.set_num_interop_threads(1)
SEEDS=(4301,4327)
WIDTH=32
WINDOW=48
# Historical token subset: mean cepstrum and 12 spreads, motion, shape, rhythm,
# and eight measures of earlier activity. Current token uses the full vector.
HIST=np.r_[0:44,160:172,304:312,368:378,378:386]

def check(d,keys,hashes):
    assert (np.diff(d['t'])>=0).all()
    assert len(d['t'])==len(set(d['ids']))==len(set(d['digest']))
    assert keys.isdisjoint(d['ids']) and hashes.isdisjoint(d['digest'])
    keys.update(d['ids']);hashes.update(d['digest'])

def read_source(group):
    if group in (16,17):
        d=c.source(group)
        hashes={r['file']:r['digest'].encode() for v in range(210,222)
                for r in json.loads(Path('raw',f'files{v}','rows.json').read_text())
                if int(r['treatment'])==group}
        d['digest']=np.array([hashes[i] for i in d['ids']])
    else:
        path='bench41/older9.npz' if group==9 else 'bench40/adult10.npz'
        with np.load(path) as f:
            assert np.all(f['g']==group)
            assert not np.isin(np.abs(np.r_[f['caller'],f['other']]),np.arange(101,121)).any()
            d={k:f[k] for k in c.KEYS+['t','ids','digest','y']}
    return d

def design(d,n=None,offset=0):
    a=c.features(d,ref=n)
    x=np.column_stack((a['sound'],a['activity'])).astype('f')
    t=d['t']
    # Lag 1 is the most recent strictly earlier event, never a tied event.
    indices=t.searchsorted(t,side='left')[:,None]-np.arange(1,WINDOW+1)
    valid=indices>=0
    indices=indices.clip(min=0)
    delta=t[:,None]-t[indices]
    assert (delta[valid]>0).all() and np.isfinite(x).all()
    gap=np.log1p(delta.clip(0,86400))/np.log1p(86400)
    ages=np.stack([gap]+[np.exp(-delta/tau) for tau in [10,60,300,1800,7200]],2).astype('f')
    return tuple(torch.from_numpy(v) for v in (x,x[:,HIST].copy(),indices+offset,valid,ages))

def sources(no9,keys,hashes):
    chunks=[];weights=[];labels=[];offset=0
    for g in ([10,16,17] if no9 else [9,10,16,17]):
        d=read_source(g)
        check(d,keys,hashes)
        chunks.append(design(d,offset=offset))
        offset+=len(d['t'])
        y=d['y'].astype('int64')
        assert set(y)<=set(range(-1,4))
        mask=y>=0
        counts=np.bincount(y[mask],minlength=4)
        # Within each class, source mass is proportional to sqrt(sample count).
        w=np.zeros(len(y))
        w[mask]=1./np.sqrt(counts[y[mask]])
        weights.append(w);labels.append(y)
        print('Source',g,len(y),counts,flush=True)
    y=np.concatenate(labels)
    w=np.concatenate(weights)
    for k in range(4):w[y==k]/=w[y==k].sum()
    assert np.all(w[y<0]==0)
    return [torch.cat(v) for v in zip(*chunks)],torch.from_numpy(y),torch.from_numpy(w)

class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.query_norm=nn.LayerNorm(WIDTH)
        self.attention=nn.MultiheadAttention(WIDTH,4,batch_first=True)
        self.drop=nn.Dropout(.15)
        self.ff=nn.Sequential(nn.LayerNorm(WIDTH),nn.Linear(WIDTH,64),nn.GELU(),
                              nn.Dropout(.20),nn.Linear(64,WIDTH))
    def forward(self,q,bank,blocked):
        update,s=self.attention(self.query_norm(q),bank,bank,key_padding_mask=blocked,
                                need_weights=True,average_attn_weights=False)
        q=q+self.drop(update)
        return q+self.drop(self.ff(q)),s.squeeze(2)

class Memory(nn.Module):
    def __init__(self,dim):
        super().__init__()
        self.current=nn.Sequential(nn.Dropout(.33),nn.Linear(dim,64),nn.LayerNorm(64),nn.GELU())
        self.query=nn.Linear(64,WIDTH)
        self.sound=nn.Sequential(nn.Dropout(.27),nn.Linear(len(HIST),WIDTH))
        self.gaps=nn.Sequential(nn.Linear(6,WIDTH),nn.GELU(),nn.Linear(WIDTH,WIDTH))
        self.order=nn.Parameter(.02*torch.randn(1,WINDOW,WIDTH))
        self.bank_norm=nn.LayerNorm(WIDTH)
        self.blocks=nn.ModuleList(Block() for _ in range(2))
        self.head=nn.Sequential(nn.LayerNorm(64+WIDTH),nn.Dropout(.20),nn.Linear(64+WIDTH,4))
    def forward(self,data,idx):
        x,h,previous,valid,ages=data
        skip=self.current(x[idx])
        q=self.query(skip).unsqueeze(1)
        bank=self.bank_norm(self.sound(h[previous[idx]])+self.order+self.gaps(ages[idx]))
        blocked=~valid[idx]
        # Give streams starting with no earlier events one empty placeholder.
        blank=blocked.all(1)
        blocked[blank,0]=False
        bank=bank.masked_fill(blank[:,None,None],0)
        flows=[]
        for block in self.blocks:
            q,s=block(q,bank,blocked)
            flows.append(s)
        return self.head(torch.cat((skip,q.squeeze(1)),1)),torch.stack(flows,1)

def train(data,y,w,seed):
    torch.manual_seed(seed)
    net=Memory(data[0].shape[1])
    print('Weights',sum(p.numel() for p in net.parameters()),flush=True)
    opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.04)
    for epoch in range(12):
        losses=[]
        for idx in torch.multinomial(w,12800,replacement=True).split(256):
            assert y[idx].min()>=0
            opt.zero_grad(set_to_none=True)
            z,_=net(data,idx)
            loss=F.cross_entropy(z,y[idx],label_smoothing=.06)
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.5)
            opt.step()
            losses.append(float(loss.detach()))
        if epoch in (0,5,11):print('fit',seed,epoch+1,np.mean(losses),flush=True)
    return net.eval()

@torch.inference_mode()
def predict(models,d,n):
    data=design(d,n)
    z=[];flow=[]
    for idx in torch.arange(len(d['t'])).split(256):
        scores,weights=zip(*(m(data,idx) for m in models))
        z.append(torch.stack(scores).double().mean(0).softmax(1).numpy())
        flow.append(torch.stack(weights).double().mean(0).numpy())
    return np.vstack(z),np.concatenate(flow)

def summary(d,n,flow):
    t=d['t']
    idx=t.searchsorted(t[n:],side='left')[:,None]-np.arange(1,WINDOW+1)
    age=t[n:,None]-t[idx]
    assert (idx>=0).all() and (age>0).all()
    w=flow[n:].mean((1,2))
    np.testing.assert_allclose(w.sum(1),1,atol=1.e-6)
    bins={'under_1min':age<60,'1_to_10min':(age>=60)&(age<600),
          '10_to_60min':(age>=600)&(age<3600),'at_least_1h':age>=3600}
    return dict(events=len(w),warmup=int(n),layers=2,heads_per_layer=4,seeds=list(SEEDS),
                mean_attention_by_lag=w.mean(0).tolist(),
                by_age={name:{'attention':float((w*mask).sum(1).mean()),
                              'share_of_positions':float(mask.mean())} for name,mask in bins.items()})

def main(a):
    keys=set();hashes=set()
    data=sources(a.no9,keys,hashes)
    models=[train(*data,s) for s in SEEDS]
    del data
    out=a.out/('no9' if a.no9 else '')/'attention'
    out.mkdir(parents=True,exist_ok=True)
    extra=Path('bench42/room8/target8.npz')
    stats={}
    for g in ([1,2,8] if extra.exists() else [1,2]):
        path=extra if g==8 else Path('bench40')/f'target{g}.npz'
        with np.load(path) as f:d={k:f[k] for k in c.KEYS+['ids','t','digest']}
        check(d,keys,hashes)
        t=d['t']
        n=t.searchsorted(t[0]+604800)
        assert n=={1:407,2:213,8:110}[g]
        p,f=predict(models,d,n)
        assert p.shape==(len(t),4) and np.isfinite(p).all()
        np.testing.assert_allclose(p.sum(1),1,atol=1.e-6)
        k=next((j for j in range(n+512,len(t)) if t[j-1]==t[j]),n+(len(t)-n)//2)
        short={k1:v[:k] for k1,v in d.items()}
        short['t']=short['t']+17291
        q,w=predict(models,short,n)
        np.testing.assert_allclose(p[:k],q,atol=2.e-6,rtol=1.e-5)
        np.testing.assert_array_equal(p[:k].argmax(1),q.argmax(1))
        np.testing.assert_allclose(f[:k],w,atol=2.e-6,rtol=1.e-5)
        stats[g]=summary(d,n,f)
        np.savez(out/f'p{g}.npz',ids=d['ids'],p=p)
        print('Passed prefix, shift and overlap',g,len(t),n,k,flush=True)
    (out/'attention.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--no9',action='store_true')
    ap.add_argument('--out',type=Path,default=Path('bench43'))
    main(ap.parse_args())
