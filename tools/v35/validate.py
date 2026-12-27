"""Apply the selected five-view model unchanged to the two adult groups."""
import numpy as np
from inputs import OUT, load, PAIRS
from models import scale,balanced
from context import minute,prior
from tally import count

def fixed(groups,v):
    rows,gx,y,features=load(groups,v=='spec')
    t=minute(rows)
    for g in groups:
        source=gx==PAIRS[g]
        dest=gx==g
        p=[]
        for view in features.values():
            train,test=scale(view[source],view[dest],'rank')
            p.append(balanced(train,y[source],test))
        sound=np.mean(p,axis=0)
        clock=prior(t[source],y[source],t[dest])
        shifted=prior(t[source],y[source],(t[dest]+6*60)%1440)
        decisions={name:score.argmax(1) for name,score in
                   [('sound',sound),('clock',clock),('combined',sound*clock),('shifted',sound*shifted)]}
        np.savez(OUT/f'{v}-confirm-{g}.npz',**decisions)
        for k,answer in decisions.items():
            print(g,k,count(y[dest],answer))
        if g in (16,17):
            with np.load(OUT/f'{v}-time-{g}-rank.npz') as data:
                np.testing.assert_allclose(data['views_time'],sound*clock,rtol=1e-7)

if __name__=='__main__':
    import sys
    for pair in ((16,17),(9,10)):
        fixed(pair,sys.argv[1])
