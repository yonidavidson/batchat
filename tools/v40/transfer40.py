"""Use only frozen source settings. No access to summer behavior labels."""
from context40 import source,summer,population,features,learn,P,OUT,np,json,softmax,sys
from pathlib import Path
def setup(g,config):
    d=source(g)
    ts,ids,dig=population(g)
    assert set(d['ids'])<=ids
    x=features(d,ts)
    fit={}
    mask=d['y']>=0
    for tag,row in config.items():
        if g==10 and tag!='A':continue
        X=x[row['view']][mask]
        fit[tag]=[learn(X,d['y'][mask],k) for k in row['fit'].split('+')]
    print('Source',g,np.bincount(d['y'][mask]),flush=True)
    return fit,ids,dig

def temperature(x,t,n,rho):
    # Center by earlier scores only. Neither current nor tied events update their own reference.
    idx=np.maximum(n,t.searchsorted(t,side='left'))
    mu=np.cumsum(x,axis=0)[idx-1]/idx[:,None]
    return softmax(x-rho*mu,1)

def pool(a,b):return softmax((np.log(a.clip(1e-14))+np.log(b.clip(1e-14)))*.5,1)

def apply(d,n,fits,config):
    x=features(d,ref=n)
    def single(src,tag):
        row=config[tag]
        log=np.mean([m.decision_function(x[row['view']]) for m in fits[src][tag]],0)
        return temperature(log,d['t'],n,row['center'])
    out={k:np.mean([single(g,k) for g in (16,17)],0) for k in config}
    if 10 in fits:out['A10']=(2*out['A']+single(10,'A'))/3
    return out

def main():
    config=json.loads((OUT/'selection.json').read_text())
    fits={};files=set();hashes=set()
    for s in (16,17,10):
        if s==10 and not (P/'adult10.npz').exists():continue
        m,i,h=setup(s,config)
        assert not files.intersection(i) and not hashes.intersection(h)
        files.update(i);hashes.update(h)
        fits[s]=m
    for g in [1,2]:
        d=summer(g)
        assert not files.intersection(d['ids']) and not hashes.intersection(d['digest'])
        n=int(d['t'].searchsorted(7*86400))
        res=apply(d,n,fits,config)
        end=n+512
        q={k:v[:end] for k,v in d.items()}
        q['t']=q['t']+17291
        prefix=apply(q,n,fits,config)
        for k,z in res.items():
            np.testing.assert_allclose(prefix[k],z[:end],atol=1.e-7,rtol=1.e-6)
            np.testing.assert_array_equal(prefix[k].argmax(1),z[:end].argmax(1))
        with np.load(P/'band'/f'p{g}.npz') as b:
            assert np.array_equal(b['ids'],d['ids'])
            res['B']=b['p']
        res['C']=pool(res['A'],res['B'])
        if 10 in fits:res['C10']=pool(res['A10'],res['B'])
        for v in res.values():
            assert v.shape==(len(d['ids']),4)
            np.testing.assert_allclose(v.sum(1),1,atol=1e-6)
        np.savez(P/f'probs{g}.npz',ids=d['ids'],**res)
        print('Passed overlap, probability, shift and prefix checks',g,len(d['ids']),list(res),flush=True)
if __name__=='__main__':main()
