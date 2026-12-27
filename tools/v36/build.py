"""Frozen call set. Dates are only used to construct relative gaps."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v35'))
import numpy as np
from inputs import load, PAIRS
from datetime import datetime
from models import scale
BASE=Path('bench36')

def index(seconds,n=32):
    """Strict predecessors within a chamber. Equal timestamps never see each other."""
    order=np.argsort(seconds,kind='stable')
    left=seconds[order].searchsorted(seconds)
    ix=left[:,None]-1-np.arange(n)
    j=order[ix.clip(min=0)]
    delta=np.where(ix<0,np.inf,seconds[:,None]-seconds[j])
    assert (delta>0).all()
    return j,delta

def prepare():
    BASE.mkdir(exist_ok=True)
    rows,gx,y,views=load(list(PAIRS))
    t=np.array([(datetime.strptime(r['day']+r['time'],'%y%m%d%H%M%S')-datetime(2010,1,1)).total_seconds() for r in rows])
    for g in PAIRS:
        m=gx==g
        z={k:scale(x[m],x[m],'rank')[0] for k,x in views.items()}
        ix,d=index(t[m])
        i2,d2=index(t[m]+21600)
        assert np.array_equal(i2,ix) and np.array_equal(d,d2)
        np.savez(BASE/f'features{g}.npz',ix=ix,d=d,**z)
        np.savez(BASE/f'truth{g}.npz',y=y[m],who=[r['caller'] for r in rows if int(r['treatment'])==g],ids=[r['file'] for r in rows if int(r['treatment'])==g])
        print(g,m.sum())
if __name__=='__main__':prepare()
