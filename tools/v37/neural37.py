"""Run from the project root. CPU neural transfer grid on the v36 recordings."""
import os,sys,csv,argparse
from pathlib import Path
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
sys.path.insert(0,str(Path('tools/v36').resolve()))
from sequence import BASE, PAIRS, density, features, persistent, z, metrics
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from scipy.special import softmax
torch.set_num_threads(1)

EPOCHS=(3,8,16)
SEEDS=(371,372)

def values(a,x,anchor,kind,full=None):
    # A decreasing lag index reverses previous observations to chronological order.
    i,d=a['ix'][:,:8],a['d'][:,:8]
    assert ((i<np.arange(len(x))[:,None])|~np.isfinite(d)).all() and (d>0).all()
    u=x
    if kind=='extra':
        # envelope and rhythm summaries, with no IDs or wall clock
        u=np.column_stack([x,a['rhythm'][:,[0,1,2,4,6,7,16,18]],
                            a['envelope'][:,[0,1,3,5,10,11,13,15]]])
    v=u[i]
    age=np.log1p(np.minimum(d,86400))/6-1
    weight=np.exp(-d/900)
    diff=np.abs(v[:,:,:4]-x[:,None,:])
    prefix=np.concatenate([v,diff,age[:,:,None],weight[:,:,None]],axis=2)
    prefix[~np.isfinite(d)]=0
    h=features(x,a,'full') if full is None else full
    if kind=='extra':h=np.column_stack([h,u[:,4:]])
    return tuple(torch.as_tensor(np.ascontiguousarray(t),dtype=torch.float) for t in (h,prefix[:,::-1,:],anchor))

def inputs(src,dst):
    a,b=[dict(np.load(BASE/f'features{g}.npz')) for g in (src,dst)]
    x,t=persistent(a,b)
    y=np.load(BASE/f'truth{src}.npz')['y']
    m=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage='auto')
    fa,fb=features(x,a,'full'),features(t,b,'full')
    m.fit(fa,y)
    return {k:(values(a,x,m.decision_function(fa),k),values(b,t,m.decision_function(fb),k))
             for k in ['compact','extra']},torch.tensor(y,dtype=torch.long)

class Model(nn.Module):
    def __init__(self,arch,n,d,anchor,drop=0.25):
        super().__init__()
        self.arch=arch
        self.anchor=anchor
        size=16
        self.drop=nn.Dropout(drop)
        if arch=='gru':
            self.net=nn.GRU(d,size,batch_first=True)
        elif arch=='tcn':
            self.net=nn.Sequential(nn.Conv1d(d,size,3),nn.GELU(),nn.Conv1d(size,size,3),nn.GELU())
        elif arch=='pool':
            self.net=nn.Sequential(nn.Linear(d,size),nn.GELU())
        else: size=0
        self.head=nn.Sequential(nn.Linear(n+size,48),nn.GELU(),nn.Dropout(drop),
                                nn.Linear(48,4))
    def forward(self,x,p,base):
        if self.arch=='gru':
            _,u=self.net(self.drop(p))
            h=u[-1]
        elif self.arch=='tcn':
            h=self.net(self.drop(p).transpose(1,2)).mean(2)
        elif self.arch=='pool':
            h=self.net(self.drop(p)).mean(1)
        else:h=None
        r=self.head(self.drop(x if h is None else torch.cat([x,h],1)))
        return r+self.anchor*base

def fit(a,b,y,arch,anchor,seed,strategy):
    torch.manual_seed(seed)
    model=Model(arch,a[0].shape[1],a[1].shape[2],anchor)
    opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.03)
    n=len(y)
    freq=y.bincount().float()/n
    # Two equivalent class-balancing objectives, with different gradient noise.
    weight=.25/freq
    result={}
    for epoch in range(1,max(EPOCHS)+1):
        model.train()
        if strategy=='sample':
            idx=torch.multinomial(weight[y],n,replacement=True)
        else: idx=torch.randperm(n)
        for ii in idx.split(384):
            logits=model(*(v[ii] for v in a))
            loss=F.cross_entropy(logits,y[ii],reduction='none',label_smoothing=.02)
            if strategy=='weighted':loss=loss*weight[y[ii]]
            if anchor:loss=loss+.13*(logits-a[2][ii]*anchor).square().mean(1)
            opt.zero_grad()
            loss.mean().backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),3.)
            opt.step()
        if epoch in EPOCHS:
            model.eval()
            with torch.no_grad():
                result[epoch]=torch.cat([model(*(v[i] for v in b)).softmax(1) for i in
                                          torch.arange(len(b[0])).split(512)]).numpy()
    return result

def train(g,out):
    data,y=inputs(PAIRS[g],g)
    results={}
    for kind in ['compact','extra']:
        for anchor in [1,0]:
            for arch in ['mlp','pool','tcn','gru']:
                for strategy in ['weighted','sample']:
                    ans=[fit(*data[kind],y,arch,anchor,seed,strategy) for seed in SEEDS]
                    for ep in EPOCHS:
                        key=f'{kind}_{anchor}_{arch}_{strategy}_{ep}'
                        results[key]=np.mean([p[ep] for p in ans],axis=0)
                    print(g,key,len(results),flush=True)
                file=out/f'net{g}.npz'
                tmp=out/f'tmp{g}.npz'
                np.savez(tmp,**results)
                tmp.replace(file)

def evaluate(pair,out):
    tables={g:dict(np.load(out/f'net{g}.npz')) for g in pair}
    y={g:np.load(BASE/f'truth{g}.npz')['y'] for g in pair}
    q={g:np.load(BASE/'order'/f'order-{g}.npz')['combined'] for g in pair}
    rows=[]
    for key in tables[pair[0]]:
        if key not in tables[pair[1]]:continue
        for weight in (0,1/3,.5):
            row=dict(model=key,order_weight=weight)
            for g in pair:
                p=tables[g][key]
                v=(1-weight)*np.log(p.clip(1e-15))+weight*np.log(q[g].clip(1e-15))
                m=metrics(y[g],v.argmax(1))
                for k in ['ba','sleep_tp','sleep_fp']:row[f'{k}_{g}']=m[k]
                for k,r in enumerate(m['recall']):row[f'recall{k}_{g}']=r
            row['mean_ba']=np.mean([row[f'ba_{g}'] for g in pair])
            rows.append(row)
    rows.sort(key=lambda r:-r['mean_ba'])
    with (out/'grid.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for row in rows[:10]:
        print(row['model'],round(row['order_weight'],3),*[round(float(row[f'{k}_{g}']),4)
              for g in pair for k in ('ba','sleep_tp','sleep_fp')],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('bench37/rnn37'))
    p.add_argument('--target',type=int)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    if args.target:train(args.target,args.out)
    else:evaluate((16,17),args.out)
