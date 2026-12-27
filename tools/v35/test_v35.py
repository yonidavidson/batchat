"""Small numerical and robustness checks for the label-blind steps."""
import numpy as np
from models import scale,balanced
from context import prior
from phase import offset
from stress import transform
from compare import passes


def test():
    rng=np.random.default_rng(350)
    x=rng.normal(size=(80,10))
    z=rng.normal(size=(32,10))
    y=np.arange(80)%4
    a,b=scale(x,z,'rank')
    a2,b2=scale(x+7,np.exp(z),'rank')
    np.testing.assert_allclose(a,a2)
    np.testing.assert_allclose(b,b2)
    order=rng.permutation(len(b))
    _,shuffled=scale(x,z[order],'rank')
    np.testing.assert_allclose(shuffled,b[order])
    p=balanced(a,y,b)
    np.testing.assert_allclose(p.sum(1),1)
    assert np.isfinite(transform(z,np.array([[-1e6]*10,[1e6]*10]))).all()
    minutes=rng.integers(0,1440,size=len(y))
    entire=np.arange(1440)
    q=prior(minutes,y,entire)
    assert np.all(q>0)
    np.testing.assert_allclose(q.sum(0),1)
    np.testing.assert_allclose(prior((minutes+95)%1440,y,(entire+95)%1440),q)
    assert offset(minutes,(minutes+360)%1440)==-6
    r={'ba':.4,'recall':[.45,.45,.45,.25]}
    assert passes(r,{'ba':.45,'recall':[.45,.45,.45,.45]})
    assert not passes(r,{'ba':.5,'recall':[.38,.45,.45,.72]})
    print('Passed rank, timing, held reference and threshold checks.')


if __name__=='__main__':
    test()
