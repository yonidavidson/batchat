"""Rebuild the two frozen v38 fits before introducing any new data."""
import sys,time
sys.path.insert(0,'tools/v38')
import long38 as L
from long38 import np, torch, F, Path, get
from online38 import pack, project
P=Path('bench39')
P.mkdir(exist_ok=True)

def fit(a,idx,y,seed,ssl):
    # Same source-only optimisation as firstweek38.train. Preserve the weights.
    torch.manual_seed(seed)
    model=L.Decoder(a['sound'].shape[1],a['h'].shape[1])
    if ssl:L.pretrain(model,(a,),seed)
    torch.manual_seed(seed+1)
    optim=torch.optim.AdamW(model.parameters(),lr=.0025,weight_decay=.03)
    weights=.25*len(y)/y.bincount().float()
    for ep in range(L.EPOCHS):
        for j in torch.randperm(len(y)).split(384):
            logits=model(a,idx[j])
            loss=F.cross_entropy(logits,y[j],label_smoothing=.025,reduction='none')
            loss=(loss*weights[y[j]]).mean()
            optim.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2.)
            optim.step()
    return model.eval()

def predict(models,d):
    with torch.no_grad():
        return np.mean([torch.cat([m(d,i).softmax(1) for i in torch.arange(len(d['h'])).split(512)]).numpy() for m in models],0)

def restore(src,kind,pack):
    models=[]
    for seed in L.SEEDS:
        m=L.Decoder(pack['sound'].shape[1],pack['h'].shape[1])
        m.load_state_dict(torch.load(P/f'{src}-{kind}-{seed}.pt',weights_only=True))
        models.append(m.eval())
    return models

def rebuild(src,kind):
    L.START=time.perf_counter()
    d=dict(np.load('audit37/cohort.npz'))
    g=33-src
    a,b=get(d,src),get(d,g)
    assert not set(a['ids'])&set(b['ids'])
    sel=np.flatnonzero(d['known'][a['sel']])
    y=torch.tensor(d['y'][a['sel'][sel]],dtype=torch.long)
    idx=torch.from_numpy(sel)
    if kind=='ssl':
        v=project(a)
        am=pack(a,v)
        t=d['t'][b['sel']]
        bm=pack(b,v,t,int((t<604800).sum()))
        reference=f'online{g}.npz'
    else:
        assert kind=='supervised'
        am,bm,_=L.prepare(a,b)
        reference=f'p{g}.npz'
    for seed in L.SEEDS:
        m=fit(am,idx,y,seed,kind=='ssl')
        torch.save(m.state_dict(),P/f'{src}-{kind}-{seed}.pt')
    pred=predict(restore(src,kind,bm),bm)
    with np.load(Path('bench38/transform')/reference) as old:
        assert np.array_equal(old['ids'],b['ids'])
        np.testing.assert_allclose(pred,old[kind],rtol=1.e-5,atol=2.e-6)
        np.testing.assert_array_equal(pred.argmax(1),old[kind].argmax(1))
        print('v38 match',src,kind,len(pred),np.max(abs(pred-old[kind])),flush=True)
if __name__=='__main__':
    if len(sys.argv)==3:rebuild(int(sys.argv[1]),sys.argv[2])
    else:
        for s in [16,17]:
            for arm in ['supervised','ssl']:rebuild(s,arm)
