"""Transformer first-week control. Neither fit nor pretraining sees target labels.

Run from the repository root after extracting audit37/cohort.npz:
    python tools/v38/firstweek38.py
The outputs include adaptation events for alignment. Exclude the first seven
calendar days from scoring. The two role partitions form one chronological stream.
"""
import argparse,time
from pathlib import Path
import long38 as L
from long38 import torch, np, F, eigh, rank, normalize, get, pretrain, Decoder

def prepare(a,b,n):
    x=rank(a['x'])
    lag=x[a['ix'][:,0]]*np.isfinite(a['d'][:,:1])
    cov=x.T@x/len(x)
    cross=x.T@lag/len(x)
    v=eigh((cross+cross.T)/2,cov+20*np.eye(x.shape[1]))[1][:,::-1][:,:8]
    u=eigh(cov)[1][:,::-1][:,:12]
    proj=np.c_[v,u]
    def pack(c,ref):
        q=x if ref is None else rank(c['x'],c['x'][:ref])
        latent=q@proj
        sound=np.c_[normalize(latent,latent[:ref]),q[:,[0,1,2,32,33,34,160,161,208,209,256,257]],q[:,-10:]]
        hist=normalize(c['h'],c['h'][:ref])
        return dict(sound=torch.tensor(sound,dtype=torch.float),
            h=torch.tensor(hist,dtype=torch.float),ix=torch.tensor(c['ix'],dtype=torch.long),
            age=torch.tensor(np.log1p(np.minimum(c['d'],86400))/5.-1.,dtype=torch.float),
            valid=torch.tensor(np.isfinite(c['d'])))
    return pack(a,None),pack(b,n)

def train(a,b,small,train_rows,y,seed,ssl):
    torch.manual_seed(seed)
    model=Decoder(a['sound'].shape[1],a['h'].shape[1])
    if ssl: pretrain(model,(a,),seed)
    torch.manual_seed(seed+1)
    optim=torch.optim.AdamW(model.parameters(),lr=.0025,weight_decay=.03)
    weights=.25*len(y)/y.bincount().float()
    for ep in range(L.EPOCHS):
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
    short=predict(small)
    np.testing.assert_allclose(pred[:len(short)],short,rtol=1e-5,atol=2e-6)
    np.testing.assert_array_equal(pred[:len(short)].argmax(1),short.argmax(1))
    print('prefix passed',len(short),seed,ssl,round(time.perf_counter()-L.START,2),flush=True)
    return pred

def run(f,g,out):
    L.START=time.perf_counter()
    data=dict(np.load(f))
    a,b=get(data,33-g),get(data,g)
    assert not set(a['ids'])&set(b['ids'])
    labeled=np.flatnonzero(data['known'][a['sel']])
    y=torch.tensor(data['y'][a['sel'][labeled]],dtype=torch.long)
    days=data['t'][b['sel']]//86400
    n=int(np.sum(days<days.min()+7))
    assert n=={16:74,17:243}[g]
    print('target, adaptation, score-only',g,n,len(days)-n,flush=True)
    # Delete all later destination events in the raw input and rebuild histories.
    m=n+512
    short=get({k:v[b['sel'][:m]] for k,v in data.items() if k not in ('y','known')},g)
    assert np.array_equal(short['ids'],b['ids'][:m])
    Am,Bm=prepare(a,b,n)
    _,small=prepare(a,short,n)
    for k,v in small.items():torch.testing.assert_close(Bm[k][:m],v,rtol=1.e-5,atol=1.e-6)
    scores={}
    for kind in ('supervised','ssl'):
        values=[train(Am,Bm,small,torch.from_numpy(labeled),y,s,kind=='ssl') for s in L.SEEDS]
        p=np.mean(values,axis=0)
        assert p.shape==(len(b['ids']),4) and np.isfinite(p).all()
        np.testing.assert_allclose(p.sum(1),1.,atol=1e-6)
        scores[kind]=p
    out.mkdir(parents=True,exist_ok=True)
    np.savez(out/f'week{g}.npz',ids=b['ids'],**scores)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,default=Path('audit37/cohort.npz'))
    p.add_argument('--out',type=Path,default=Path('bench38/transform'))
    p.add_argument('--target',type=int,choices=(16,17))
    args=p.parse_args()
    for g in ((args.target,) if args.target else (16,17)):
        run(args.input,g,args.out)
