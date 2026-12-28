"""Neural transfer with a supervised 1-D convolutional and a dense path.
Run from repository root:
    python3 tools/v41/neural41.py --out bench41/neural
Uses source training images and answer-free v40 input archives only.
"""
import os,sys,json,argparse
from pathlib import Path
from datetime import datetime
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
sys.path.insert(0,'tools/v40')
from band40 import extract,design,ROSTERS,CONTEXTS
torch.set_num_threads(2)
torch.set_num_interop_threads(1)
SEEDS=(4113,4121)
GROUPS=(9,10,16,17)
SIZE=64

def convert(b,lens):
    # The same short-time spectral powers used in v40, summarized over 64 bins.
    z=extract(b,lens)
    x=b[:,:28].astype('f')
    power=np.exp(x*(6*np.log(10)))
    peak=np.maximum(power.sum(1,keepdims=True),1e-12)
    norm=power/peak
    active=b[:,28:29].astype('f')
    features=np.column_stack((np.sqrt(norm)*active,active,np.log(peak).clip(-8,0)/8))
    if len(features)<SIZE:
        features=features[np.floor(np.arange(SIZE)*len(features)/SIZE).astype(int)]
    else:
        bins=np.linspace(0,len(features),SIZE+1).astype(int)
        features=np.add.reduceat(features,bins[:-1],axis=0)/np.diff(bins)[:,None]
    return features.T.astype('f'),z

def inputs(frames,summary,t,n=None):
    # Acoustic ranks and prior summaries only. No calendar or role inputs.
    _,history=design(summary,t,n)
    return torch.as_tensor(frames,dtype=torch.float32),torch.as_tensor(history,dtype=torch.float32)

def source(raw):
    ids=set()
    digests=set()
    groups={g:[] for g in GROUPS}
    for v in range(201,222):
        root=raw/f'files{v}'
        b=np.memmap(root/'bands.f32',mode='r',dtype='<f4').reshape(-1,29)
        for r in json.loads((root/'rows.json').read_text()):
            g=int(r['treatment'])
            if g not in GROUPS or r['caller']<=0 or r['other']<=0 or r['code'] not in CONTEXTS:continue
            pair={r['caller'],r['other']}
            if pair.intersection({111,120}):continue
            assert pair<=ROSTERS[g] and not pair.intersection(range(101,121))
            if r['digest'].encode() in digests:continue
            assert r['file'] not in ids
            ids.add(r['file'])
            digests.add(r['digest'].encode())
            t=datetime.strptime(r['day']+r['time'],'%y%m%d%H%M%S')
            x,d=convert(b[r['pos']:r['pos']+r['n']],r['lens'])
            groups[g].append((t,r['file'],x,d,CONTEXTS.index(r['code'])))
    rows=[]
    for g in GROUPS:
        times,_,x,z,y=zip(*sorted(groups[g],key=lambda r:r[:2]))
        t=np.array([(v-times[0]).total_seconds() for v in times])
        rows.append((*inputs(np.stack(x),np.stack(z),t),torch.tensor(y,dtype=torch.long)))
        print('source',g,len(t),np.bincount(y),flush=True)
    return [torch.cat(a) for a in zip(*rows)],ids,digests

class Net(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.conv=nn.Sequential(
            nn.Conv1d(30,32,5,padding=2),nn.BatchNorm1d(32),nn.SiLU(),
            nn.AvgPool1d(2),nn.Dropout1d(.12),
            nn.Conv1d(32,48,5,padding=2),nn.BatchNorm1d(48),nn.SiLU(),
            nn.AvgPool1d(2),nn.Dropout1d(.12),
            nn.Conv1d(48,48,3,padding=1),nn.BatchNorm1d(48),nn.SiLU())
        self.dense=nn.Sequential(nn.Dropout(.3),nn.Linear(n,80),nn.LayerNorm(80),nn.SiLU(),nn.Dropout(.30))
        self.read=nn.Sequential(nn.Linear(80+96,64),nn.LayerNorm(64),nn.SiLU(),nn.Dropout(.22),nn.Linear(64,4))
    def forward(self,x,z):
        y=self.conv(x)
        return self.read(torch.cat((y.mean(2),y.amax(2),self.dense(z)),dim=1))

def train(data,seed):
    torch.manual_seed(seed)
    x,z,y=data
    net=Net(z.shape[1])
    weights=1./y.bincount()[y].float()
    optim=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.035)
    for ep in range(12):
        idx=torch.multinomial(weights,len(y),replacement=True)
        losses=[]
        for i in idx.split(256):
            optim.zero_grad(set_to_none=True)
            scores=net(x[i],z[i])
            loss=F.cross_entropy(scores,y[i],label_smoothing=.055)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.)
            optim.step()
            losses.append(loss.item())
        if ep in [0,5,11]:print('fit',seed,ep+1,np.mean(losses),flush=True)
    return net.eval()

@torch.inference_mode()
def predict(models,X):
    x,z=X
    result=[]
    for i in torch.arange(len(x)).split(256):
        score=torch.stack([model(x[i],z[i]) for model in models]).mean(0)
        result.append(score.softmax(1).numpy())
    return np.vstack(result)

def main(args):
    data,ids,digests=source(args.raw)
    models=[train(data,s) for s in SEEDS]
    args.out.mkdir(parents=True,exist_ok=True)
    for g in [1,2]:
        with np.load(args.bench/f'target{g}.npz',allow_pickle=False) as d:
            t=d['t']
            key=d['ids']
            digest=d['digest']
            assert len(key)==len(set(key))==len(set(digest))==len(t)
            assert not ids.intersection(key) and not digests.intersection(digest)
            ids.update(key);digests.update(digest)
            b=d['bands']
            lens=d['lens']
            widths,ns=d['lengths'],d['ns']
            assert sum(widths)==len(b) and sum(ns)==len(lens)
            x,z=zip(*(convert(b[i-u:i],lens[j-v:j]) for i,j,u,v in zip(np.cumsum(widths),np.cumsum(ns),widths,ns)))
            x,z=np.stack(x),np.stack(z)
        n=int(t.searchsorted(t[0]+604800))
        assert n=={1:407,2:213}[g]
        p=predict(models,inputs(x,z,t,n))
        k=n+512
        q=predict(models,inputs(x[:k],z[:k],t[:k]+17291,n))
        np.testing.assert_allclose(p[:k],q,atol=2e-6,rtol=1e-5)
        np.testing.assert_array_equal(p[:k].argmax(1),q.argmax(1))
        assert p.shape==(len(key),4) and np.isfinite(p).all()
        np.testing.assert_allclose(p.sum(1),1.,atol=1e-6)
        np.savez(args.out/f'p{g}.npz',ids=key,p=p)
        print('Passed overlap and prefix checks',g,len(key),n,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--raw',type=Path,default=Path('raw'))
    ap.add_argument('--bench',type=Path,default=Path('bench40'))
    ap.add_argument('--out',type=Path,default=Path('bench41/neural'))
    main(ap.parse_args())
