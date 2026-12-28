"""Train the confidence router on held-out source predictions, then freeze it.

Run python tools/v43/router43.py from the repository root after experts43.py.
Only expert outputs enter the MLP. Source labels define the objective and
balanced sampling. No target labels, timestamps or IDs are model features.
"""
import json
from pathlib import Path
from experts43 import P,stream,ARMS,TARGETS,np
import torch
from torch import nn
from torch.nn import functional as F

torch.set_num_threads(1)
SEEDS=(4311,4337)
FIXED=torch.tensor([2.,2.,2.,1.,2.])/9
LEARNED=.60
WEEK=604800
assert ARMS==('C10','N','Q','T','R')

def aligned(g,d,mode):
    """Intersection in stream order. Each input must already be an ordered subset."""
    ids=d['ids']
    keep=np.ones(len(ids),bool)
    tables=[]
    for arm in ARMS:
        base=P/'folds' if mode=='source' else P/('target' if arm=='C10' else mode)/'paths'
        with np.load(base/f'{arm}-{g}.npz') as f:
            sub,p=f['ids'],f['p']
        found=np.isin(ids,sub)
        np.testing.assert_array_equal(ids[found],sub)
        assert p.shape==(len(sub),4) and np.isfinite(p).all() and p.min()>=0
        np.testing.assert_allclose(p.sum(1),1.,atol=1.e-6,rtol=0.)
        tables.append((found,p))
        keep &= found
    if mode=='source':
        t=d['t']
        keep &= (t>=t[0]+WEEK)&(d['y']>=0)
        for found,_ in tables:
            assert t[keep].min()>=t[found][0]+WEEK
    else:
        assert g in TARGETS and keep.all() and 'y' not in d
    return keep,torch.as_tensor(np.stack([p[keep[m]] for m,p in tables],1),dtype=torch.float32)

def design(p):
    lp=p.clamp_min(1.e-10).log()
    entropy=-(lp*p).sum(2)/float(np.log(4))
    confidence=p.amax(2)
    distance=(p-p.mean(1,keepdim=True)).abs().sum(2)
    x=torch.cat([lp.flatten(1)/4,entropy,confidence,distance],1)
    return x,lp

def fit(p,y,weight,seed):
    torch.manual_seed(seed)
    x,lp=design(p)
    model=nn.Sequential(nn.Linear(35,32),nn.GELU(),nn.Dropout(.20),
                        nn.Linear(32,16),nn.GELU(),nn.Dropout(.10),
                        nn.Linear(16,5),nn.Softmax(dim=1))
    opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.03)
    for _ in range(12):
        for idx in torch.multinomial(weight,12800,replacement=True).split(256):
            route=model(x[idx])
            w=LEARNED*route+(1-LEARNED)*FIXED
            scores=(w[:,:,None]*lp[idx]).sum(1)
            penalty=(w*(w.log()-FIXED.log())).sum(1).mean()
            loss=F.cross_entropy(scores,y[idx])+.08*penalty
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
    return model.eval()

@torch.inference_mode()
def infer(models,p):
    x,_=design(p)
    route=torch.stack([m(x) for m in models]).double().mean(0)
    w=LEARNED*route+(1-LEARNED)*FIXED.double()
    w=w.numpy()
    assert np.isfinite(w).all() and (w>0).all()
    np.testing.assert_allclose(w.sum(1),1.,rtol=0.,atol=2.e-7)
    return w/w.sum(1,keepdims=True)

def run(mode):
    no9=mode=='no9'
    counts={}
    batches=[]
    for g in ([10,16,17] if no9 else [9,10,16,17]):
        d=stream(g)
        keep,p=aligned(g,d,'source')
        y=d['y'][keep].astype(np.int64)
        c=np.bincount(y,minlength=4)
        assert len(c)==4 and c.min()>0
        counts[g]=c.tolist()
        batches.append((p,torch.from_numpy(y),torch.from_numpy(1./c[y])))
    data=[torch.cat(values) for values in zip(*batches)]
    models=[fit(*data,s) for s in SEEDS]
    params=sum(a.numel() for a in models[0].parameters())
    print(mode,counts,params,flush=True)
    targets={}
    for g in TARGETS:
        d=stream(g)
        _,p=aligned(g,d,mode)
        n=int(d['t'].searchsorted(d['t'][0]+WEEK))
        w=infer(models,p)
        end=n+(len(w)-n)//2
        np.testing.assert_allclose(w[:end],infer(models,p[:end]),atol=1.e-6,rtol=0.)
        np.savez(P/mode/f'weights{g}.npz',ids=d['ids'],w=w)
        targets[g]=dict(events=len(w)-n,warmup=n,mean=w[n:].mean(0).tolist(),
                        sd=w[n:].std(0).tolist())
        print(mode,g,targets[g],flush=True)
    doc=dict(arms=list(ARMS),counts=counts,params=params,seeds=list(SEEDS),
             fixed=[v/9 for v in [2,2,2,1,2]],learned_fraction=LEARNED,targets=targets,
             method='35→32→16→5 MLP with GELU and softmax, fit on the post-week '
                    'intersection of held-out source proxies. Inputs per path are '
                    'four scaled log probabilities, normalized entropy, peak probability '
                    'and L1 distance from the mean prediction. AdamW, 12 epochs, '
                    'equal expected mass per group and class. Cross-entropy on '
                    'weighted log probabilities plus 0.08 KL(final weights || fixed). '
                    'Mean of two routers blended with fixed weights. Aggregates cover '
                    'all post-week events. Population SD. Parameter count per seed.')
    out=Path('data/v43')/('no9' if no9 else '')
    out.mkdir(parents=True,exist_ok=True)
    (out/'router.json').write_text(json.dumps(doc,indent=2,allow_nan=False,ensure_ascii=False)+'\n')

if __name__=='__main__':
    for mode in ('target','no9'):
        run(mode)
