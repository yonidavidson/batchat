"""Exploratory acoustic + clock controls. No day, colony or caller identifiers."""
from inputs import load,OUT,PAIRS
from models import scale,balanced,forest
from scipy.ndimage import gaussian_filter1d
import numpy as np
from joblib import Parallel,delayed
import sys


def minute(rows):
    return np.array([60*int(r['time'][:2])+int(r['time'][2:4]) for r in rows])


def prior(t,y,u):
    def density(b):
        z=gaussian_filter1d(np.bincount(t[b],minlength=1440).astype(float),60,mode='wrap')
        return (z+2/1440.)/(b.sum()+2.)
    return np.column_stack([density(y==i)[u] for i in range(4)])


def calendar(t):
    phase=t[:,None]*np.arange(1,7)[None,:]*(2*np.pi/1440)
    return np.column_stack([np.sin(phase),np.cos(phase)])


def contextual(v,g,mode,y,gx,t,views):
    idx=gx==PAIRS[g]
    to=gx==g
    likelihood=prior(t[idx],y,t[to])
    scores={'clock':likelihood}
    with np.load(OUT/f'{v}-{g}-{mode}.npz') as old:
        for k in old.files:
            scores[k+'_time']=old[k]*likelihood
    a,b=calendar(t[idx]),calendar(t[to])
    for key in ['envelope','joint']:
        view=np.column_stack(list(views.values())) if key=='joint' else views[key]
        x,z=scale(view[idx],view[to],mode)
        # Fixed ratio between the number of acoustic and clock features.
        weight=np.sqrt(x.shape[1]/a.shape[1])
        aa=np.column_stack([x,a*weight])
        bb=np.column_stack([z,b*weight])
        scores[key+'_phase']=balanced(aa,y,bb)
    np.savez(OUT/f'{v}-time-{g}-{mode}.npz',**scores)
    print('Finished',v,g,mode,flush=True)


def run(v):
    groups=(16,17) if 'adult' not in v else (9,10)
    rows,gx,y,views=load(groups,'spec' in v)
    t=minute(rows)
    Parallel(n_jobs=3)(delayed(contextual)(v,g,mode,y[gx==PAIRS[g]],gx,t,views)
            for g in groups for mode in ('source','z','rank'))


if __name__=='__main__':
    run(sys.argv[1])
