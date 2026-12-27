"""Small synthetic checks for the masked frame and sequence boundary rules."""
import unittest
import numpy as np
from patch_order import patch, history, outputs, HEADS


class BoundaryTests(unittest.TestCase):
    def test_boundary_exclusion(self):
        for n in (2,3,15,33,68,297):
            x=np.arange(n,dtype=float)[:,None]
            p=patch(x,np.arange(n))
            np.testing.assert_array_equal(p[:,-1,0],np.arange(n))
            self.assertFalse(np.any(p[:,:-1,0]==np.arange(n)[:,None]))

    def test_strict_history(self):
        x=np.arange(38,dtype=float).reshape(-1,1)
        times=np.arange(len(x))
        times[[1,12,13]]=times[[0,11,11]]
        v=history(x,times)
        np.testing.assert_array_equal(v,history(x,times+8192))
        for i,t in enumerate(times):
            for col,n in enumerate((4,24),1):
                selected=x[times<t][-n:]
                self.assertAlmostEqual(v[i,col],selected.mean() if len(selected) else 0.)

    def test_fixed_head_purity(self):
        rng=np.random.default_rng(36)
        x={k:rng.normal(size=(48,8)) for k in HEADS}
        z={k:rng.normal(size=(10,8)) for k in HEADS}
        p=outputs(x,z,np.arange(48)%4)
        np.testing.assert_allclose(p['combined'],np.mean([p[k] for k in HEADS],axis=0))
        for v in z.values():
            v[-1]=50.
        q=outputs(x,z,np.arange(48)%4)
        np.testing.assert_allclose(p['combined'][:-1],q['combined'][:-1])


if __name__=='__main__':
    unittest.main()
