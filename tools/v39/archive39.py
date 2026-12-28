"""The single selected offline rule from tools/v38/symmetric.py, with weights frozen."""
from fit39 import P,np,Path
from symmetric import (stream, local_context, views, direction_cache, persistent,
    posterior, conditional, geometric, index, LinearDiscriminantAnalysis)
from inputs import band_features
import patch_order as po
from models import scale

def encoder():
    rec=po.manifest(Path('.'),(16,17))[0]
    params=po.train(Path('.'),rec)
    np.savez(P/'encoder.npz',*params)
    # Compare independent examples in the archived encoder output.
    old=np.load('bench36/order/patch-juvenile.npz')
    for i,x,ix,_ in po.calls(Path('.'),rec):
        if i%251:continue
        shape,contour=encode(x,ix,params)
        for key,p in zip(['shape','ssl_contour'],[shape,contour]):
            np.testing.assert_allclose(p,old[key][i],atol=2e-5,rtol=1e-5)
    print('Source masked encoder matches v38.',flush=True)

def encode(x,ix,params):
    W,Q,a,b,mu,sd=params
    u=(po.acoustic(x)-mu)/sd
    z=po.patch(u,ix)[:,:-1].reshape(len(ix),128)
    forecast=np.maximum(0.,z@W+a)@Q+b
    return po.summarize(u[ix]).astype('f'),po.summarize(forecast).astype('f')

def band_inputs(image,lens,params):
    h=band_features(image,lens)
    h['shape'],h['ssl_contour']=encode(image[:,:28],np.flatnonzero(image[:,28]>0),params)
    return h

def pack_archive(d):
    t=d['t']
    i,dt=index(t)
    b=dict(t=t,timeline=t,ix=i,d=dt)
    split={}
    for k in ('band','delta','cep','rhythm','envelope','shape','ssl_contour'):
        x=d['band_'+k].astype(float)
        if k not in ('shape','ssl_contour'):b[k]=scale(x,x,'rank')[0]
        if k in po.HEADS:
            z=po.rank_features(x)
            n=z.shape[1]
            pre=po.history(z,t)[:,n:]
            post=po.history(z[::-1],-t[::-1])[::-1,n:]
            split[k]=np.c_[z,pre,post]
    return b,split

def classify(a,b,split,tr):
    assert 'y' not in b
    y=a['y']
    x,t=persistent(a,b)
    A=views(a,x,True)['sound']
    B=views(b,t,True)['sound']
    order=po.outputs(local_context(a)[1],split,y)['combined']
    model=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage=.75)
    p=model.fit(A,y).predict_proba(B)
    raw=geometric((.55,p),(.45,order))[:,None,:]
    f=posterior(raw,b['ix'],b['d'],*conditional(a['ix'],a['d'],y))[:,0]
    rev=posterior(raw[::-1],*direction_cache(b),*conditional(*direction_cache(a),y[::-1]))[::-1,0]
    return geometric((.8,np.sqrt(f*rev)),(.2,tr))

def check():
    for g in [16,17]:
        a,b=stream(33-g),stream(g)
        b.pop('y')
        with np.load(f'bench38/transform/p{g}.npz') as q:
            pos={i:n for n,i in enumerate(q['ids'])}
            tr=q['supervised'][[pos[i] for i in b['ids']]]
        pred=classify(a,b,local_context(b)[1],tr)
        old=np.load(f'bench38/symmetric{g}.npz')
        assert np.array_equal(old['ids'],b['ids'])
        np.testing.assert_array_equal(pred.argmax(1),old['sound_0.75_split_0.45_mean_0.2_raw'])
        print('Offline match',g,len(pred),flush=True)
if __name__=='__main__':
    encoder()
    check()
