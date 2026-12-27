"""Small causal transformer. Predict acoustic vectors in the next call, then fit source labels."""
from sequence import BASE, PAIRS, np, stacked as stacks, density as gaps
from tally import count

def read(g):
    return dict(np.load(BASE/f'features{g}.npz'))

def truth(g):
    return np.load(BASE/f'truth{g}.npz')['y']

import torch
from torch import nn
import torch.nn.functional as F
torch.set_num_threads(1)

def sequence(a,n,use_gap):
    x=torch.tensor(stacks(a),dtype=torch.float32)
    x=F.pad(x,(0,0,0,1))
    d=a['d'][:,:n]
    idx=np.column_stack([np.arange(len(x)-1),np.where(np.isfinite(d),a['ix'][:,:n],len(x)-1)])
    dg=np.column_stack([np.zeros(len(x)-1),d])
    gap=np.log1p(np.minimum(dg,86400))
    gaps_encoded=np.stack([gap/6,np.exp(-dg/60.),np.exp(-dg/7200.)],axis=-1)
    density=gaps(a)
    return (x,torch.tensor(idx.copy(),dtype=torch.long),
            torch.tensor(gaps_encoded*use_gap,dtype=torch.float32),
            torch.tensor(density*use_gap,dtype=torch.float32))

class Context(nn.Module):
    def __init__(self,nf,n):
        super().__init__()
        dim=48
        self.encode=nn.Sequential(nn.Dropout(.3),nn.Linear(nf,dim),nn.LayerNorm(dim),nn.GELU())
        self.position=nn.Parameter(torch.randn(1,n+1,dim)*.15)
        self.gap=nn.Linear(3,dim,bias=False)
        self.att=nn.TransformerEncoderLayer(dim,4,96,dropout=.2,batch_first=True,norm_first=True,activation='gelu')
        self.decode=nn.Linear(dim,nf)
        self.classify=nn.Sequential(nn.Dropout(.25),nn.Linear(dim+13,4))
    def forward(self,a,i,ssl=False):
        x,ix,dt,d=a
        j=ix[i]
        s=self.encode(x[j])
        if ssl:
            s=torch.cat([torch.zeros_like(s[:,:1]),s[:,1:]],1)
        h=s+self.position+self.gap(dt[i])
        h=self.att(h,src_key_padding_mask=(j==len(x)-1))[:,0]
        if ssl:
            return F.mse_loss(self.decode(h),x[i])
        return self.classify(torch.cat([h,d[i]],1))

def fit(train,test,y,seed,use_gap=1,pretrain=True,n=8):
    torch.manual_seed(seed)
    a=sequence(train,n,use_gap)
    b=sequence(test,n,use_gap)
    model=Context(a[0].shape[1],n)
    if pretrain:
        opt=torch.optim.AdamW(model.parameters(),lr=.0018)
        for epoch in range(8):
            for i in torch.randperm(len(y)).split(192):
                loss=model(a,i,True)
                opt.zero_grad()
                loss.backward()
                opt.step()
    opt=torch.optim.AdamW(model.parameters(),lr=.001)
    out={}
    truth=torch.tensor(y,dtype=torch.long)
    weight=len(y)/(4*truth.bincount().float())
    for epoch in range(1,17):
        model.train()
        for i in torch.randperm(len(y)).split(192):
            loss=F.cross_entropy(model(a,i),truth[i],weight=weight)
            opt.zero_grad()
            loss.backward()
            opt.step()
        if epoch in (3,6,10,16):
            model.eval()
            with torch.no_grad():
                pred=torch.cat([model(b,i).softmax(-1) for i in torch.arange(len(b[1])).split(256)])
                out[str(epoch)]=pred.numpy()
    return out

def run(g):
    a,b=read(PAIRS[g]),read(g)
    pred={}
    for gaps,pretrain in [(True,True),(False,True),(True,False)]:
        models=[]
        for seed in (36,37,38):
            models.append(fit(a,b,truth(PAIRS[g]),seed,gaps,pretrain))
            for k in models[0]:
                name=f'T{int(gaps)}{int(pretrain)}e{k}'
                pred[name]=np.mean([p[k] for p in models],axis=0)
            print(g,name,seed,count(truth(g),pred[name].argmax(1)),flush=True)
            np.savez(BASE/f'transformer{g}.npz',**pred)

if __name__=='__main__':
    import sys
    run(int(sys.argv[1]))
