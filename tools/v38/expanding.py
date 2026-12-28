"""Expanding unlabeled calibration with strict timestamp exclusions.

For an ordered stream and a calibration prefix n, the first n events use
the entire prefix. Every later event sees only events with smaller times.
The rows of returned arrays remain unchanged when appending future data.
"""
import numpy as np
from scipy.special import ndtri

def _prepare(x,t,n):
    x=np.asarray(x,dtype=np.float64)
    t=np.asarray(t)
    if x.ndim not in (1,2) or t.shape!=(len(x),) or not (0<n<=len(x)):
        raise ValueError('Expected a vector or matrix, ordered timestamps, and a nonempty calibration prefix.')
    if (np.diff(t)<0).any() or (n<len(t) and t[n-1]>=t[n]):
        raise ValueError('Times must be sorted and the calibration boundary cannot split a tie.')
    if not np.isfinite(x).all() or not np.isfinite(t).all():
        raise ValueError('Calibration cannot use non-finite values.')
    stop=np.maximum(n,t.searchsorted(t,side='left'))
    return x.reshape(len(x),-1),stop,x.shape

def norm(x,t,n):
    """Population z-score of each row using fixed prior rows, floored sd, clipped at ±4."""
    a,stop,shape=_prepare(x,t,n)
    # Subtract an initial offset to reduce cancellation in the second moment.
    a=a-a[:n].mean(0)
    mu=np.cumsum(a,axis=0)[stop-1]/stop[:,None]
    ss=np.cumsum(a*a,axis=0)[stop-1]/stop[:,None]
    sd=np.sqrt(np.maximum(1e-10,ss-mu*mu))
    return ((a-mu)/sd).clip(-4.,4.).reshape(shape)

def ranks(x,t,n):
    """Normal scores with a half-count offset and half credit for prior ties.

    Each column uses its own Fenwick frequency tree. The preliminary sort only
    assigns coordinate addresses. Future magnitudes and counts never enter a
    query. A suffix can change addresses without changing any prior rank.
    """
    a,stop,shape=_prepare(x,t,n)
    rows,cols=a.shape
    idx=np.arange(cols)
    addr=np.empty((rows,cols),dtype=np.int32)
    for j in range(cols):
        addr[:,j]=1+np.unique(a[:,j],return_inverse=True)[1]
    size=1<<int(rows).bit_length()
    counts=np.zeros((size+1,cols),dtype=np.int32)
    freq=np.zeros((rows+1,cols),dtype=np.int32)
    result=np.empty_like(a)
    end=0
    for i in range(rows):
        while end<stop[i]:
            k=addr[end]
            freq[k,idx]+=1
            while np.any(k<size):
                counts[k,idx]+=1
                k=np.minimum(size,k+(k&-k))
            end+=1
        # Query frequencies of values below current value. Index zero stores zero.
        k=addr[i]-1
        val=np.zeros(cols,dtype=np.int32)
        while k.any():
            val+=counts[k,idx]
            k=k&(k-1)
        result[i]=(val+.5*freq[addr[i],idx]+.5)/(end+1.)
    return ndtri(result).clip(-4.,4.).reshape(shape)
