"""GMM–UBM classification. See Prat et al. 2016 and Reynolds et al. 2000."""
import numpy as np
from scipy.special import logsumexp
from sklearn.cluster import KMeans


def component_logp(x, model):
    """Log density including mixture prior, dropping class-independent constant."""
    weight, mu, variance = model
    inv=1/variance
    bias=np.log(weight)-.5*(np.log(variance)+mu*mu*inv).sum(1)
    return bias + x @ (mu*inv).T - .5*(x*x) @ inv.T


def stats(x, model):
    s=component_logp(x,model)
    z=logsumexp(s,axis=1,keepdims=True)
    resp=np.exp(s-z)
    return (resp.sum(0,dtype=np.float64), (resp.T @ x).astype(float),
            (resp.T @ (x*x)).astype(float)), float(z.sum(dtype=np.float64))


def fit_ubm(x):
    assert np.isfinite(x).all()
    sample=np.random.default_rng(123).choice(len(x),min(16000,len(x)),replace=False)
    km=KMeans(n_clusters=16,n_init=2,random_state=123).fit(x[sample])
    means=km.cluster_centers_
    variance=np.stack([x[sample[km.labels_==j]].var(0) for j in range(16)])
    floor=np.maximum(x.var(0)*1.e-4,1.e-6)
    model=(np.full(16,1/16,dtype='f'),means,np.maximum(variance,floor))
    previous=-np.inf
    for _ in range(50):
        sums=None
        likelihood=0
        for start in range(0,len(x),32768):
            block,ll=stats(x[start:start+32768],model)
            sums=block if sums is None else tuple(a+b for a,b in zip(sums,block))
            likelihood+=ll/len(x)
        n,first,second=sums
        n=np.maximum(n,1e-8)
        mean=first/n[:,None]
        var=np.maximum(second/n[:,None]-mean*mean,floor)
        model=tuple(t.astype('f') for t in (n/n.sum(),mean,var))
        if abs(likelihood-previous)<.001:break
        previous=likelihood
    assert all(np.isfinite(v).all() for v in model)
    return model


def adapt(model, sufficient, relevance=16.):
    # MAP adaptation of mixture priors, first and second moments.
    w,m,v=model
    n,first,second=sufficient
    alpha=n/(n+relevance)
    weight=alpha*n/n.sum()+(1-alpha)*w
    denom=n[:,None]+relevance
    mu=(first+relevance*m)/denom
    var=(second+relevance*(v+m*m))/denom-mu*mu
    return weight/weight.sum(),mu,np.maximum(var,1e-6)


class Mixture:
    def __init__(self, background, rows, read):
        # Choose syllables, not frames. Both participant identities are known
        # but roles are ambiguous. These files are never prediction targets.
        segments=[]
        for r in background:
            start=r['offset']
            for length in r['lens']:
                segments.append((r['vol'],r['channel'],start,length))
                start+=length
        rng=np.random.default_rng(124)
        self.count=min(3900,len(segments))
        assert self.count>100
        picks=rng.choice(len(segments),self.count,replace=False)
        pool={}
        for idx in picks:
            vol,channel,start,n=segments[idx]
            pool.setdefault(channel,[]).append(read(vol,start,n))
        # Channel means use only the independent UBM sample. No test frames.
        blocks={ch:np.concatenate(v) for ch,v in pool.items()}
        center={ch:x.mean(0,dtype=float).astype('f') for ch,x in blocks.items()}
        fallback=np.average(list(center.values()),axis=0,weights=[len(v) for v in blocks.values()]).astype('f')
        self.background=[x-center[ch] for ch in pool for x in pool[ch]]
        self.fallback=sorted(set(r['channel'] for r in rows)-set(center))
        self.ubm=fit_ubm(np.concatenate(self.background))
        self.x=[read(r['vol'],r['offset'],sum(r['lens']))-center.get(r['channel'],fallback) for r in rows]
        values=[stats(x,self.ubm) for x in self.x]
        self.ss=tuple(np.stack(s) for s in zip(*(v[0] for v in values)))
        self.logp=np.array([v[1] for v in values])

    def classify(self,y,train,test,loo=False):
        # In leave-one-call-out mode subtract the excluded vector of statistics
        # before adapting. This gives the same model as pooling the remaining calls.
        if not loo:assert not np.intersect1d(train,test).size
        totals=[tuple(v[train[y[train]==k]].sum(0) for v in self.ss) for k in range(4)]
        fitted=[adapt(self.ubm,t) for t in totals]
        predictions=[]
        for i in test:
            candidates=fitted.copy()
            if loo:
                k=y[i]
                candidates[k]=adapt(self.ubm,tuple(v-a[i] for v,a in zip(totals[k],self.ss)))
            x=self.x[i]
            llr=[(logsumexp(component_logp(x,m),axis=1).sum()-self.logp[i])/len(x) for m in candidates]
            assert np.isfinite(llr).all()
            predictions.append(int(np.argmax(llr)))
        return np.array(predictions)
