"""Exploratory after seeing the v43 results. No test labels used by predictors."""
from pathlib import Path
import numpy as np
from scipy.special import softmax
import sys
P=Path('bench43')
EXTRA=('SD','P','U')
def update(t,n,p):
    # D and S change only the feeding logit. Recover their increments.
    def odds(k):return np.log(p[k][:,0]/p[k][:,3])
    x=np.log(p['XR'])
    old=odds('XR')
    s=odds('S')-old
    d=odds('D')-old
    # Confidence in the spectral correction from earlier unlabelled events.
    # Before sufficient evidence, shrink to D. Tied events are not earlier.
    r=t.searchsorted(t).clip(min=n)
    count=(r-n).clip(min=1)
    def avg(y):
        total=np.r_[0.,y.cumsum()]
        return (total[r]-total[n])/count
    def var(y):return (avg(y*y)-avg(y)**2).clip(min=1.e-8)
    corr=(avg(s*old)-avg(s)*avg(old))/np.sqrt(var(s)*var(old))
    gate=np.where(r>=n+64,(corr/.2).clip(0,1),0.)
    def score(a):
        z=x.copy()
        z[:,0]+=d+a*s
        return softmax(z,axis=1)
    return dict(SD=score(1.),P=score(gate),U=score(1.5*gate)),gate
def run():
    for mode in ('target','no9'):
        for g in (1,2,8):
            with np.load('bench40/target%d.npz'%g if g!=8 else 'bench42/room8/target8.npz') as f:
                t,ids=f['t'],f['ids']
            n=t.searchsorted(t[0]+604800)
            path=P/mode/f'pred{g}.npz'
            with np.load(path) as f:
                np.testing.assert_array_equal(f['ids'],ids)
                data={('XR' if k=='X' else k):f[k] for k in ('X','S','D')}
            extra,gate=update(t,n,data)
            h=n+(len(t)-n)//2
            check,cg=update(t[:h]+17291,n,{k:v[:h] for k,v in data.items()})
            np.testing.assert_allclose(cg,gate[:h])
            for k in EXTRA:
                np.testing.assert_allclose(extra[k][:h],check[k])
                np.testing.assert_array_equal(extra[k][:h].argmax(1),check[k].argmax(1))
            np.savez(P/mode/f'follow{g}.npz',ids=ids,**extra)
            print(mode,g,'mean gate',gate[n:].mean())
if __name__=='__main__':run()
