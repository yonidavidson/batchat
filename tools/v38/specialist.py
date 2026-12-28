"""Fit v37 D and the binary veto on each possible source, without reading test labels."""
from pathlib import Path
import sys
sys.path[:0]=['tools/v37','tools/v36','tools/v35']
import numpy as np
import torch
from torch import nn
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from scipy.special import softmax,expit
from sequence import features, pool, lag
from paired import streams, representation, order
from filter37 import conditional,posterior
torch.set_num_threads(1)
P=Path('bench38')
P.mkdir(exist_ok=True)
def load(d,g,known,train):
    # Separate available behavior labels from the input data before feature extraction.
    mask=(d['g']==g)&(d['known']==known)
    x=streams({**d,'y':np.zeros(len(mask),dtype=int)},g,known)
    x.pop('y',None)
    if train:x['y']=d['y'][mask].astype(int)
    return x

def inputs(a,x):
    small=np.c_[features(x,a,'full'),a['rhythm'][:,:8],a['shape'][:,:8],a['archive']]
    sound=np.c_[a['mfcc'][:,:16],a['mfcc'][:,32:40],a['motion'][:,:8],a['rhythm']]
    h=lag(sound,a,24,1800,.89)
    wide=np.c_[small,sound,h,np.abs(h-sound)]
    return small,wide

def specialist(x,y,t,seed):
    keep=(y==0)|(y==3)
    label=torch.tensor((y[keep]==0).astype('f'))
    X,Z=[torch.tensor(np.ascontiguousarray(v),dtype=torch.float) for v in (x[keep],t)]
    torch.manual_seed(seed)
    model=nn.Sequential(nn.Dropout(.20),nn.Linear(x.shape[1],64),nn.LayerNorm(64),nn.GELU(),
                        nn.Dropout(.35),nn.Linear(64,24),nn.GELU(),nn.Linear(24,1))
    optim=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.03)
    w=torch.where(label.bool(),.5/label.mean(),.5/(1.-label.mean()))
    for ep in range(12):
        for j in torch.randperm(len(label)).split(256):
            pred=model(X[j])[:,0]
            loss=nn.functional.binary_cross_entropy_with_logits(pred,.01+.98*label[j],weight=w[j])
            optim.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            optim.step()
    model.eval()
    with torch.no_grad():return torch.sigmoid(model(Z)[:,0]).numpy()

def transfer(a,b):
    assert 'y' not in b and not set(a['ids'])&set(b['ids'])
    x,t=representation(a,b)
    y=a['y']
    s,u=inputs(a,x)
    v,w=inputs(b,t)
    model=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage=.15)
    base=pool(model.fit(s,y).predict_proba(v),order(a,b,True))
    p=posterior(base[:,None,:],b['ix'],b['d'],*conditional(a['ix'],a['d'],y))[:,0]
    expert=np.mean([specialist(u,y,w,seed) for seed in [3801,3802,3803]],0)
    return p,expert

def run():
    d=dict(np.load('audit37/cohort.npz'))
    assert len(np.unique(d['ids']))==len(d['ids'])==26282
    for dst in [False,True]:
        for g in [16,17]:
            b=load(d,g,dst,False)
            estimates=dict(ids=b['ids'])
            for src,tag in [(True,'known'),(False,'uncertain')]:
                a=load(d,33-g,src,True)
                print('training',g,src,dst,len(a['y']),flush=True)
                estimates[tag],estimates[tag+'_expert']=transfer(a,b)
            np.savez(P/f'specialist-{g}-{int(dst)}.npz',**estimates)
if __name__=='__main__':run()
