"""No target answers are needed by any prediction path. Run from repository root."""
import sys,json
from fit39 import P, np, Path, get, pack, project, L, torch, restore, predict
from archive39 import pack_archive, classify, stream
import short
from specialist import load
from compare38 import geometric,veto
from activity import secs
short.ONLINE=True

def base(sources,group,n,d,timeline):
    b=short.dest(d,group,n,None,timeline)
    (D,spec),(M,espec)=[short.scores(src,b,n) for src in sources]
    return dict(D=D,spec=spec,M=M,espec=espec)

def check(source,g):
    # The reference data have a role-specific foreground plus a broader archive.
    d=dict(np.load('audit37/cohort.npz'))
    sources=[load(d,source,known,True) for known in (True,False)]
    tt=np.array(sorted(secs(r) for p in Path('raw').glob('*/rows.json') for r in json.loads(p.read_text()) if int(r['treatment'])==g))
    mask=(d['g']==g)&~d['known']
    n=int((d['t'][mask]<604800).sum())
    observed=base(sources,g,n,{k:v for k,v in d.items() if k!='y'},tt)
    with np.load(f'bench38/online{g}.npz') as old:
        assert np.array_equal(old['ids'],d['ids'][mask])
        for k in observed:np.testing.assert_allclose(observed[k],old[k],atol=1.e-7,rtol=1.e-6)
    print('Reference classifier and specialist matched',source,'to',g,flush=True)

def expanding(d,g,n,src,a,source):
    t=d['t']
    assert 'y' not in d and 'caller' not in d and len(np.unique(d['ids']))==len(t)
    assert np.all(np.diff(t)>=0) and t[n-1]<t[n]
    q=get(d,g)
    assert np.array_equal(q['ids'],d['ids'])
    b=pack(q,project(a),t,n)
    ssl=predict(restore(src,'ssl',b),b)
    # Summer annotations have no addressee. All inputs share one target stream.
    z=base(source,g,n,{**d,'known':np.zeros(len(t),bool)},t)
    e=geometric((.25,z['D']),(.55,z['M']),(.20,ssl))
    return dict(D=z['D'],S=geometric((.8,z['D']),(.2,ssl)),E=e,spec=z['spec'],espec=z['espec'])

def answers(p):
    out=dict(D=p['D'].argmax(1),S=veto(p['S'],p['spec']),E=veto(p['E'],p['espec']))
    if 'offline' in p:out['offline']=p['offline'].argmax(1)
    return out

def main(g):
    d=dict(np.load(P/f'inputs-{g}.npz'))
    n=int(d['t'].searchsorted(d['t'][0]+604800))
    common={k:d[k] for k in ['g','ids','t','mfcc','shape','motion','rhythm']}
    source=dict(np.load('audit37/cohort.npz'))
    fits={}
    summer=g in [1,2]
    if summer:archive,split=pack_archive(d)
    for src in ([16,17] if summer else [17]):
        a=get(source,src)
        assert not set(a['ids'])&set(d['ids'])
        train=[load(source,src,known,True) for known in (True,False)]
        p=expanding(common,g,n,src,a,train)
        # Simultaneously truncate and shift the entire time axis. Recompute all
        # features and probabilities. No events beyond this prefix are accessible.
        m=min(n+512,len(d['t'])-1)
        early={k:v[:m] for k,v in common.items()}
        early['t']=early['t']+17291
        shortp=expanding(early,g,n,src,a,train)
        for k,v in p.items():np.testing.assert_allclose(v[:m],shortp[k],atol=2.e-6,rtol=1.e-5)
        for k,v in answers(p).items():np.testing.assert_array_equal(v[:m],answers(shortp)[k])
        print('Passed prefix, shift, and alignment checks',src,g,n,m,flush=True)
        if summer:
            _,bm,_=L.prepare(a,get(common,g))
            tr=predict(restore(src,'supervised',bm),bm)
            p['offline']=classify(stream(src),archive,split,tr)
        fits[src]=p
    mean={k:np.mean([p[k] for p in fits.values()],0) for k in p}
    for k,z in mean.items():
        assert np.all(np.isfinite(z))
        if z.ndim==2:np.testing.assert_allclose(z.sum(1),1,atol=1.e-6)
    out=answers(mean)
    for src,p in fits.items():out.update({f'{k}_{src}':v for k,v in answers(p).items()})
    np.savez(P/f'pred-{g}.npz',ids=d['ids'],**out)
    print('Predictions written',g,len(d['ids']),flush=True)

if __name__=='__main__':
    if '--check' in sys.argv:
        for g in (16,17):check(33-g,g)
    else:
        for group in (list(map(int,sys.argv[1:])) or [1,2]):main(group)
