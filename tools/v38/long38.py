"""64-event decoder with masked acoustic pretraining. Both role partitions in one history.
Run from the project root: python tools/v38/long38.py --input audit37/cohort.npz --out bench38/transform
"""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[k]='1'
import argparse, time, json
from pathlib import Path
import numpy as np
from scipy.special import ndtri
from scipy.stats import rankdata
from scipy.linalg import eigh
import torch
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(1)
L=64
SEEDS=(3801,3802)
PRE=8
EPOCHS=12
WIDTH=32
HEADS=4

def normalize(x,ref=None):
    ref=x if ref is None else ref
    return ((x-ref.mean(0))/ref.std(0).clip(1e-5)).clip(-4,4)
def rank(x,ref=None):
    if ref is None:
        return ndtri((rankdata(x,axis=0)-.5)/len(x)).clip(-4,4)
    ordered=np.sort(ref,axis=0)
    def column(u,v):
        m=(u.searchsorted(v,'left')+u.searchsorted(v,'right'))*.5
        return ndtri((m+.5)/(1+len(u))).clip(-4,4)
    return np.column_stack([column(u,v) for u,v in zip(ordered.T,x.T)])
def context(t):
    assert np.all(np.diff(t)>=0)
    stop=t.searchsorted(t,side='left')
    ix=stop[:,None]-np.arange(1,L+1)
    valid=ix>=0
    ix=ix.clip(min=0)
    d=np.where(valid,t[:,None]-t[ix],np.inf)
    assert (d>0).all() and np.all(ix[valid]<np.broadcast_to(np.arange(len(t))[:,None],ix.shape)[valid])
    features=[np.log1p(np.minimum(d[:,[0,1,2,4,7,15,31,47,63]],86400))]
    bins=[0,10,60,300,1200,3600,7200,14400,28800,43200]
    for a,b in zip(bins,bins[1:]):
        features.append(np.log1p(t.searchsorted(t-a)-t.searchsorted(t-b)))
    silence=np.diff(t,prepend=t[0]-86400)
    for tau in (60,600,3600,14400):
        start=np.r_[0,np.maximum.accumulate(np.where(silence>=tau,np.arange(len(t)),0))][stop]
        features.extend([np.log1p(stop-start),np.log1p(np.minimum(t-t[start],86400))])
    return ix,d,np.column_stack(features)
def get(data,g):
    sel=np.flatnonzero(data['g']==g)
    sel=sel[np.argsort(data['t'][sel],kind='stable')]
    t=data['t'][sel]
    i,d,h=context(t)
    assert all(np.array_equal(a,b) for a,b in zip((i,d,h),context(t+17291)))
    x=np.column_stack([data[k][sel].astype(float) for k in ('mfcc','motion','shape','rhythm')])
    return dict(ids=data['ids'][sel],ix=i,d=d,h=h,x=x,sel=sel)
def prepare(a,b):
    # Projection basis uses no target acoustics or behavior labels.
    x=rank(a['x'])
    lag=x[a['ix'][:,0]]*np.isfinite(a['d'][:,:1])
    cov=x.T@x/len(x)
    cross=x.T@lag/len(x)
    v=eigh((cross+cross.T)/2,cov+20*np.eye(x.shape[1]))[1][:,::-1][:,:8]
    u=eigh(cov)[1][:,::-1][:,:12]
    proj=np.c_[v,u]
    def pack(c,local=True):
        q=rank(c['x'],None if local else a['x'])
        sound=np.c_[normalize(q@proj,None if local else x@proj),q[:,[0,1,2,32,33,34,160,161,208,209,256,257]],q[:,-10:]]
        hist=normalize(c['h'],None if local else a['h'])
        return dict(sound=torch.tensor(sound,dtype=torch.float),
            h=torch.tensor(hist,dtype=torch.float), ix=torch.tensor(c['ix'],dtype=torch.long),
            age=torch.tensor(np.log1p(np.minimum(c['d'],86400))/5.-1.,dtype=torch.float),
            valid=torch.tensor(np.isfinite(c['d'])))
    return pack(a),pack(b),pack(b,False)

class Block(nn.Module):
    """Decoder attention over the previous 64 event embeddings plus a null sentinel."""
    def __init__(self):
        super().__init__()
        self.q=nn.Linear(WIDTH,WIDTH,bias=False)
        self.kv=nn.Linear(WIDTH,2*WIDTH,bias=False)
        self.out=nn.Linear(WIDTH,WIDTH)
        self.ln=nn.LayerNorm(WIDTH)
        self.norm=nn.LayerNorm(WIDTH)
        self.ff=nn.Sequential(nn.Linear(WIDTH,64),nn.GELU(),nn.Dropout(.15),nn.Linear(64,WIDTH))
        self.dropout=nn.Dropout(.12)
        self.decay=nn.Parameter(torch.tensor([[0.,0.],[.4,.1],[1.,.2],[.5,.5]]))
        self.register_buffer('order',torch.arange(1,L+1).float().log())
    def forward(self,q,bank,ix,age,valid):
        n=len(ix)
        h=self.q(self.ln(q)).reshape(n,HEADS,1,-1)
        key,val=self.kv(bank).reshape(len(bank),2,HEADS,-1).unbind(1)
        k=key[ix].transpose(1,2)
        v=val[ix].transpose(1,2)
        score=(h@k.transpose(-1,-2)).squeeze(2)/(WIDTH//HEADS)**.5
        score=score-self.decay[None,:,0,None]*age[:,None,:]-self.decay[None,:,1,None]*self.order
        # Score sentinel zero, value sentinel zero, so no-history items are well-defined.
        w=F.pad(score.masked_fill(~valid[:,None,:],-1e9),(0,1)).softmax(-1)[:,:,:-1]
        att=(self.dropout(w).unsqueeze(2)@v).reshape(n,WIDTH)
        z=q+self.dropout(self.out(att))
        return z+self.dropout(self.ff(self.norm(z)))

class Decoder(nn.Module):
    def __init__(self,dim,n):
        super().__init__()
        self.sound=nn.Linear(dim,WIDTH)
        self.context=nn.Linear(n,WIDTH)
        self.missing=nn.Linear(dim,WIDTH,bias=False)
        self.query=nn.LayerNorm(WIDTH)
        self.blocks=nn.ModuleList([Block(),Block()])
        self.read=nn.LayerNorm(WIDTH)
        self.synth=nn.Linear(WIDTH,dim)
        self.predict=nn.Linear(WIDTH+dim+n,4)
    def forward(self,data,j,denoise=False):
        x,h=data['sound'][j],data['h'][j]
        obs=x;mask=torch.zeros_like(x)
        if denoise:
            mask=((torch.rand_like(x)<.55)|(torch.rand(len(x),1)<.25)).float()
            obs=x*(1.-mask)
        else:
            obs=F.dropout(obs,.20,self.training)
        q=self.query(self.sound(obs)+self.missing(mask)+self.context(F.dropout(h,.1,self.training)))
        bank=self.sound(data['sound'])
        for b in self.blocks:
            q=b(q,bank,data['ix'][j],data['age'][j],data['valid'][j])
        q=self.read(q)
        if denoise:
            return (F.smooth_l1_loss(self.synth(q),x,reduction='none')*mask).sum()/mask.sum().clamp(min=1)
        return self.predict(F.dropout(torch.cat((q,obs,h),1),.25,self.training))

def pretrain(model,streams,seed):
    torch.manual_seed(seed+3000)
    opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.015)
    for ep in range(PRE):
        loss=[]
        work=[(c,j) for c in streams for j in torch.randperm(len(c['sound'])).split(512)]
        for k in torch.randperm(len(work)):
            c,j=work[k]
            z=model(c,j,True)
            opt.zero_grad()
            z.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            opt.step()
            loss.append(z.item())
        print('masked',seed,ep+1,round(np.mean(loss),5),round(time.perf_counter()-START,2),flush=True)
def train(a,b,base,train_rows,y,seed,ssl):
    torch.manual_seed(seed)
    model=Decoder(a['sound'].shape[1],a['h'].shape[1])
    if ssl:pretrain(model,(a,b),seed)
    torch.manual_seed(seed+1)
    optim=torch.optim.AdamW(model.parameters(),lr=.0025,weight_decay=.03)
    weights=.25*len(y)/y.bincount().float()
    for ep in range(EPOCHS):
        for j in torch.randperm(len(y)).split(384):
            logits=model(a,train_rows[j])
            loss=F.cross_entropy(logits,y[j],label_smoothing=.025,reduction='none')
            loss=(loss*weights[y[j]]).mean()
            optim.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            optim.step()
    model.eval()
    def predict(d):
        with torch.no_grad():
            return torch.cat([model(d,i).softmax(1) for i in torch.arange(len(d['h'])).split(512)]).numpy()
    pred=predict(b)
    print('finished',seed,ssl,round(time.perf_counter()-START,2),flush=True)
    return {'ssl':pred} if ssl else {'supervised':pred,'source':predict(base)}

def run(f,g,out):
    data=dict(np.load(f))
    a,b=get(data,33-g),get(data,g)
    assert not set(a['ids'])&set(b['ids'])
    labeled=np.flatnonzero(data['known'][a['sel']])
    idx=torch.from_numpy(labeled)
    y=torch.tensor(data['y'][a['sel'][labeled]],dtype=torch.long)
    Am,Bm,Bold=prepare(a,b)
    accum=[]
    for seed in SEEDS:
        scores={}
        for ssl in (False,True):
            scores.update(train(Am,Bm,Bold,idx,y,seed,ssl))
        accum.append(scores)
    final={k:np.mean([v[k] for v in accum],axis=0) for k in accum[0]}
    for p in final.values():
        assert p.shape==(len(b['ids']),4) and np.isfinite(p).all()
        np.testing.assert_allclose(p.sum(1),1.,atol=1e-6)
    out.mkdir(parents=True,exist_ok=True)
    np.savez(out/f'p{g}.npz',ids=b['ids'],**final)
if __name__=='__main__':
    START=time.perf_counter()
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,default=Path('audit37/cohort.npz'))
    p.add_argument('--out',type=Path,default=Path('bench38/transform'))
    p.add_argument('--target',type=int,choices=(16,17))
    args=p.parse_args()
    for g in ((args.target,) if args.target else (16,17)):
        run(args.input,g,args.out)
