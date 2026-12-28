"""Re-fit frozen no-channel pathways and predict one new stream. No test labels.
Run 'python tools/v42/room8fit.py C10', then repeat for N, Q, T and R.
Pass --no9 for the additional full exclusion runs of N, Q, T, R.
"""
from pathlib import Path
import os,sys,argparse,json
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
sys.path[:0]=['tools/v41','tools/v40']
from scipy.special import softmax
import numpy as np
import context40 as c
import transfer40 as base

P=Path('bench42/room8')
RAW=Path('raw')
def bands(d):
    w,s=d['lengths'],d['ns']
    assert w.sum()==len(d['bands']) and s.sum()==len(d['lens'])
    for a,b,u,v in zip(w.cumsum(),s.cumsum(),w,s):
        yield d['bands'][a-u:a],d['lens'][b-v:b]

def prepare(arm,no9):
    adult=[(10,Path('bench40/adult10.npz'))]
    if not no9:adult.insert(0,(9,Path('bench41/older9.npz')))
    if arm=='C10':
        import band40 as b
        assert not no9
        config={'A':json.loads(Path('data/v40/selection.json').read_text())['A']}
        fits={}; files=set(); hashes=set()
        for g in (16,17,10):
            fits[g],ids,dig=base.setup(g,config)
            files.update(ids);hashes.update(dig)
        groups,ids,audio=b.source_rows(RAW)
        model=b.fit(groups)
        def apply(d,n):
            x=np.stack([b.extract(s,l) for s,l in bands(d)])
            a=base.apply(d,n,fits,config)['A10']
            return base.pool(a,b.infer(model,x,d['t'],n))
        return apply,files|ids,hashes|{i.encode() for i in audio}
    if arm=='N':
        import neural41 as nn
        if no9:nn.GROUPS=(10,16,17)
        data,ids,dig=nn.source(RAW)
        m=[nn.train(data,s) for s in nn.SEEDS]
        def apply(d,n):
            x,z=zip(*(nn.convert(b,l) for b,l in bands(d)))
            return nn.predict(m,nn.inputs(np.stack(x),np.stack(z),d['t'],n))
        return apply,ids,dig
    if arm=='T':
        import trees41 as tr
        if no9:tr.SOURCES=(10,16,17)
        groups,dig,ids=tr.data(RAW)
        m=tr.train(groups)
        return lambda d,n:tr.predict(m,d['t'],np.stack([tr.acoustic(b,l) for b,l in bands(d)]),n),ids,{k.encode() for k in dig}
    ids=set();dig=set()
    if arm=='Q':
        import sequence41 as q
        parts=[]
        for g,path in adult:
            d=q.stream(path,ids,dig,g)
            x,h=q.design(d)
            y=q.torch.tensor(d['y'],dtype=q.torch.long)
            keep=y>=0
            parts.append((x[keep],h[keep],y[keep]))
        data=[q.torch.cat(v) for v in zip(*parts)]
        m=[q.train(data,s) for s in q.SEEDS]
        return lambda d,n:q.predict(m,d,n),ids,dig
    assert arm=='R'
    fits=[]
    for g,path in adult:
        with np.load(path) as f:d=dict(f)
        assert not set(np.abs(np.r_[d['caller'],d['other']])).intersection(range(101,121))
        ids.update(d['ids']);dig.update(d['digest'])
        keep=d['y']>=0
        x=c.features(d)
        fits.append([(v,c.learn(x[v][keep],d['y'][keep],kind))
                     for v in ('local','wide') for kind in ('logit','0.55')])
    def apply(d,n):
        x=c.features(d,ref=n)
        return np.mean([base.temperature(np.mean([m.decision_function(x[v]) for v,m in src],0),d['t'],n,.5) for src in fits],0)
    return apply,ids,dig

def short(d,k):
    x={key:v[:k] for key,v in d.items()}
    x['t']=x['t']+17291
    x['bands']=d['bands'][:x['lengths'].sum()]
    x['lens']=d['lens'][:x['ns'].sum()]
    return x

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('arm',choices=('C10','Q','R','N','T'))
    ap.add_argument('--no9',action='store_true')
    ap.add_argument('--wait',action='store_true',help='Allow parallel extraction of target8.npz')
    a=ap.parse_args()
    apply,ids,dig=prepare(a.arm,a.no9)
    dest=P/('no9' if a.no9 else '')
    dest.mkdir(exist_ok=True,parents=True)
    print('Trained',a.arm,a.no9,flush=True)
    if a.wait:
        import time
        for _ in range(600):
            if (P/'target8.npz').is_file():break
            time.sleep(1)
    with np.load(P/'target8.npz') as data:
        assert 'y' not in data
        d=dict(data)
    assert not ids.intersection(d['ids']) and not dig.intersection(d['digest'])
    n=int(d['t'].searchsorted(d['t'][0]+604800))
    p=apply(d,n)
    k=n+max(1,(len(p)-n)//2)
    q=apply(short(d,k),n)
    np.testing.assert_allclose(p[:k],q,atol=3.e-6,rtol=1.e-5)
    np.testing.assert_array_equal(p[:k].argmax(1),q.argmax(1))
    np.testing.assert_allclose(p.sum(1),1,atol=1.e-6)
    np.savez(dest/f'{a.arm}.npz',ids=d['ids'],p=p)
    print('Passed',a.arm,a.no9,n,len(p))
if __name__=='__main__':main()
