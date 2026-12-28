"""Reconstruct the five frozen paths and their source-only, held-out predictions.
One arm per process. No target answers or recording-channel data.
"""
import sys,os,json,argparse
from pathlib import Path
for k in ('MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
sys.path[:0]=['tools/v42','tools/v41','tools/v40']
from room8fit import prepare,bands,RAW,c,base,short,np
from band40 import ROSTERS
P=Path('bench43')
TARGETS=(1,2,8)
ARMS=('C10','N','Q','T','R')

def stream(g,with_bands=False):
    if g in (16,17):
        with np.load('audit37/cohort.npz') as src:
            idx=np.flatnonzero(src['g']==g)
            idx=idx[np.lexsort((src['ids'][idx],src['t'][idx]))]
            d={k:src[k][idx] for k in c.KEYS+['t','ids','y']}
        dig={r['file']:r['digest'].encode() for v in range(210,222)
             for r in json.loads((RAW/f'files{v}'/'rows.json').read_text()) if int(r['treatment'])==g}
        d['digest']=np.array([dig[i] for i in d['ids']])
    else:
        path={9:'bench41/older9.npz',10:'bench40/adult10.npz',8:'bench42/room8/target8.npz'}.get(g,f'bench40/target{g}.npz')
        with np.load(path) as f:
            cols=c.KEYS+['t','ids','digest']
            if g in (9,10):
                assert not set(np.abs(np.r_[f['caller'],f['other']])).intersection(range(101,121))
                cols+=['y']
            else:
                assert 'y' not in f
                if with_bands:cols+=['lengths','bands','ns','lens']
            d={k:f[k] for k in cols}
    assert (np.diff(d['t'])>=0).all() and len(d['t'])==len(set(d['ids']))==len(set(d['digest']))
    if with_bands and g not in TARGETS:
        wanted=set(d['ids'])
        found={}
        for j in range(201,222):
            h=RAW/f'files{j}'
            raw=np.memmap(h/'bands.f32',mode='r',dtype='<f4').reshape(-1,29)
            for r in json.loads((h/'rows.json').read_text()):
                if r['file'] in wanted and 'pos' in r:
                    assert int(r['treatment'])==g and r['file'] not in found
                    found[r['file']]=(raw[r['pos']:r['pos']+r['n']],r['lens'])
        keep=np.isin(d['ids'],list(found))
        d={k:v[keep] for k,v in d.items()}
        x,l=zip(*(found[i] for i in d['ids']))
        d.update(bands=np.vstack(x),lengths=np.array(list(map(len,x))),ns=np.array(list(map(len,l))),lens=np.concatenate(l))
    return d

def single(arm,g):
    # Source-to-source predictions are from single-group versions of each path.
    if arm in ('N','T','C10'):
        if arm=='N':
            import neural41 as n
            n.GROUPS=(g,)
            data,_,_=n.source(RAW)
            model=[n.train(data,s) for s in n.SEEDS]
            def apply(d,k):
                x,z=zip(*(n.convert(b,l) for b,l in bands(d)))
                return n.predict(model,n.inputs(np.stack(x),np.stack(z),d['t'],k))
            return apply
        if arm=='T':
            import trees41 as tr
            tr.SOURCES=(g,)
            m=tr.train(tr.data(RAW)[0])
            return lambda d,k:tr.predict(m,d['t'],np.stack([tr.acoustic(b,l) for b,l in bands(d)]),k)
        import band40 as b
        b.SOURCES=(g,)
        m=b.fit(b.source_rows(RAW)[0])
        row=json.loads(Path('data/v40/selection.json').read_text())['A']
        fit=base.setup(g,{'A':row})[0]['A']
        def apply(d,k):
            v=c.features(d,ref=k)[row['view']]
            z=np.mean([clf.decision_function(v) for clf in fit],0)
            a=base.temperature(z,d['t'],k,row['center'])
            x=np.stack([b.extract(u,l) for u,l in bands(d)])
            return base.pool(a,b.infer(m,x,d['t'],k))
        return apply
    d=stream(g)
    keep=d['y']>=0
    if arm=='Q':
        import sequence41 as q
        x,h=q.design(d)
        data=[x[keep],h[keep],q.torch.tensor(d['y'][keep],dtype=q.torch.long)]
        m=[q.train(data,s) for s in q.SEEDS]
        return lambda d,k:q.predict(m,d,k)
    x=c.features(d)
    m=[(v,c.learn(x[v][keep],d['y'][keep],kind)) for v in ('local','wide') for kind in ('logit','0.55')]
    def apply(d,k):
        x=c.features(d,ref=k)
        return base.temperature(np.mean([clf.decision_function(x[v]) for v,clf in m],0),d['t'],k,.5)
    return apply

def output(arm,folder,g,apply,ids,hashes,check):
    d=stream(g,arm in ('N','C10','T'))
    assert ids.isdisjoint(d['ids']) and hashes.isdisjoint(d['digest'])
    t=d['t']
    n=t.searchsorted(t[0]+604800)
    z=apply(d,n).astype(float)
    assert z.shape==(len(t),4) and np.isfinite(z).all() and z.min()>=0
    np.testing.assert_allclose(z.sum(1),1,atol=1.e-6)
    if check:
        end=min(n+512,n+(len(t)-n)//2)
        if 'bands' in d:sub=short(d,end)
        else:
            sub={k:v[:end] for k,v in d.items()}
            sub['t']=sub['t']+17291
        pref=apply(sub,n)
        np.testing.assert_allclose(z[:end],pref,atol=3.e-6,rtol=1.e-5)
        np.testing.assert_array_equal(z[:end].argmax(1),pref.argmax(1))
    folder.mkdir(exist_ok=True,parents=True)
    np.savez(folder/f'{arm}-{g}.npz',ids=d['ids'],p=z/z.sum(1,keepdims=True))
    print('Saved',folder,arm,g,len(t),n,flush=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('arm',choices=ARMS)
    ap.add_argument('mode',choices=['target','no9','source'])
    a=ap.parse_args()
    if a.mode=='source':
        for src,tests in [(17,[10,16]),(10,[9,17])]:
            s=stream(src)
            apply=single(a.arm,src)
            for g in tests:
                assert ROSTERS[g].isdisjoint(ROSTERS[src])
                output(a.arm,P/'folds',g,apply,set(s['ids']),set(s['digest']),False)
    else:
        assert not (a.arm=='C10' and a.mode=='no9')
        apply,files,dig=prepare(a.arm,a.mode=='no9')
        for g in TARGETS:output(a.arm,P/a.mode/'paths',g,apply,files,dig,True)
if __name__=='__main__':main()
