"""Validate expanding calibration against explicit prior-only histories."""
from expanding import ranks,norm,ndtri,np

def test_reference(x,t,n):
    q=ranks(x,t,n)
    z=norm(x,t,n)
    for i in range(len(t)):
        stop=max(n,t.searchsorted(t[i],side='left'))
        prior=x[:stop]
        quantile=((prior<x[i]).sum(0)+0.5*(prior==x[i]).sum(0)+.5)/(stop+1)
        exp_rank=ndtri(quantile).clip(-4.,4.)
        exp_z=((x[i]-prior.mean(0))/np.maximum(prior.std(0),1.e-5)).clip(-4.,4.)
        np.testing.assert_allclose(q[i],exp_rank,atol=1.e-10)
        np.testing.assert_allclose(z[i],exp_z,atol=1.e-8)
    for m in (n,n+1,len(t)-11,len(t)-1):
        np.testing.assert_array_equal(q[:m],ranks(x[:m],t[:m],n))
        np.testing.assert_array_equal(z[:m],norm(x[:m],t[:m],n))
    # Replace every later feature with extreme values and test the prefix.
    m=len(t)//2
    altered=x.copy()
    altered[m:]=1e6
    np.testing.assert_array_equal(q[:m],ranks(altered,t,n)[:m])
    np.testing.assert_array_equal(z[:m],norm(altered,t,n)[:m])

if __name__=='__main__':
    rng=np.random.default_rng(38)
    t=np.arange(256)//4
    for x in [rng.normal(size=256),rng.integers(-5,25,(256,8)),np.ones((256,3))]:
        test_reference(x,t,40)
    print('Expanding calibration checked against the exact earlier-only reference, tied events and altered future data.')
