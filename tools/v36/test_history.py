"""Sequence integrity tests. Standardization is intentionally batch-based."""
from build import np,index
from sequence import lag,density,features
from patch_order import history

def test():
    t=np.array([1,1,2,4,6,830,900,900,1700,90000])
    x=np.arange(len(t)*4,dtype=float).reshape(-1,4)
    def prep(time):
        ix,d=index(time)
        for i in range(len(time)):
            j=ix[i,np.isfinite(d[i])]
            assert (time[j]<time[i]).all()
            np.testing.assert_array_equal(j,np.where(time<time[i])[0][::-1][:32])
        return {'ix':ix,'d':d}
    a,b=prep(t),prep(t+21600)
    for k in ['full','no_gaps','gaps']:
        np.testing.assert_array_equal(features(x,a,k),features(x,b,k))
    other=prep(t*137)
    np.testing.assert_array_equal(features(x,a,'no_gaps'),features(x,other,'no_gaps'))
    np.testing.assert_array_equal(history(x,t),history(x,t*137))
    assert not np.array_equal(density(a),density(other))
    masked=x.copy()
    masked[6:]+=100.
    np.testing.assert_array_equal(lag(x,a)[:8],lag(masked,a)[:8])
    np.testing.assert_array_equal(lag(x,a)[:2],np.zeros((2,4)))
    print('Strict history, ties, six-hour shift and relative spacing checks passed.')

if __name__=='__main__': test()
