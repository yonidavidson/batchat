"""Compact, frozen predictive encoder and the BatChat 3.1 heads."""
import numpy as np
import copy
import torch
from torch import nn
from torch.nn import functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def summarize(x):
    change=np.abs(np.diff(x,axis=0)).mean(0) if len(x)>1 else np.zeros(x.shape[1])
    return np.concatenate([x.mean(0),x.std(0),change])


def pretrain(clips,gates,lag):
    # Use only disjoint background recordings. No labels are passed in.
    torch.manual_seed(122)
    torch.set_num_threads(1)
    scaler=StandardScaler().fit(np.concatenate([x[gate] for x,gate in zip(clips,gates)]))
    def windows(x,g):
        mask=g[lag:-lag]
        return np.stack([x[:-2*lag],x[lag:-lag],x[2*lag:]],axis=1)[mask]
    w=np.concatenate([windows(x,g) for x,g in zip(clips,gates) if len(x)>2*lag])
    windows_in=torch.tensor((w-scaler.mean_)/scaler.scale_,dtype=torch.float32)
    encoder=nn.Sequential(nn.Linear(w.shape[-1],40),nn.ReLU(),nn.Linear(40,20),nn.ReLU())
    target=copy.deepcopy(encoder).requires_grad_(False)
    predictor=nn.Sequential(nn.Linear(40,48),nn.ReLU(),nn.Linear(48,20))
    opt=torch.optim.AdamW([*encoder.parameters(),*predictor.parameters()],lr=.002)
    for _ in range(1250):
        a,b,c=windows_in[torch.randint(len(w),(256,))].unbind(1)
        z=torch.cat([encoder(a),encoder(c)],dim=1)
        with torch.no_grad():
            goal=F.layer_norm(target(b),(20,))
        loss=F.smooth_l1_loss(predictor(z),goal)+.25*F.relu(.6-z.std(dim=0)).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        with torch.no_grad():
            for t,p in zip(target.parameters(),encoder.parameters()):
                t.lerp_(p,.01)
    @torch.no_grad()
    def transform(x):
        return encoder(torch.tensor(scaler.transform(x),dtype=torch.float32)).numpy()
    return transform, len(w)


def embed(inputs,pre,lag):
    transform,n=pretrain([r[0] for r in pre],[r[1] for r in pre],lag)
    original=np.stack([summarize(x) for x in inputs]).astype(float)
    learned=np.stack([summarize(transform(x)) for x in inputs]).astype(float)
    return original,learned,np.hstack([original,learned]),n


def probe(x,y,train,test,c):
    assert len(np.intersect1d(train,test))==0
    scaler=StandardScaler().fit(x[train])
    lr=LogisticRegression(C=c,class_weight='balanced',max_iter=1500)
    lr.fit(scaler.transform(x[train]),y[train])
    return lr.predict(scaler.transform(x[test]))
