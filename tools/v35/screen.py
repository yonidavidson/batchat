"""Fit and freeze a grid of paired, label-blind acoustic predictions before scoring."""
import sys
from joblib import Parallel,delayed
import numpy as np
from inputs import load,OUT,PAIRS
from models import scores


def run(g,mode,src_y,gx,views,version):
    idx=gx==PAIRS[g]
    target=gx==g
    out=scores(views,idx,src_y,target,mode)
    np.savez(OUT/f'{version}-{g}-{mode}.npz',**out)
    print('Ready',g,mode,flush=True)


if __name__=='__main__':
    version=sys.argv[1]
    groups=(16,17) if 'adult' not in version else (9,10)
    rows,gx,y,views=load(groups,'spec' in version)
    Parallel(n_jobs=3)(delayed(run)(g,m,y[gx==PAIRS[g]],gx,views,version)
            for g in groups for m in ['source','rank','z'])
