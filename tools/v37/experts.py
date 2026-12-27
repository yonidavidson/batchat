"""Clock-free context classifiers trained on source labels only.

The two chambers' feature columns are rank-calibrated separately, requiring
an unlabeled destination batch. Timing inputs are strictly earlier gaps.
"""
from pathlib import Path
import argparse
import itertools
import sys
import numpy as np
from scipy.linalg import eigh
from scipy.special import softmax, expit
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

sys.path.insert(0,str(Path('tools/v36').resolve()))
import sequence as seq
from patch_order import rank_features


def load(g,pair,folder):
    a=dict(np.load(f'bench36/features{g}.npz'))
    ids=np.load(f'bench36/truth{g}.npz')['ids']
    assert np.all(a['d']>0)
    with np.load(folder/f'acoustic-{pair}.npz') as raw:
        pos={k:i for i,k in enumerate(raw['ids'])}
        ix=[pos[k] for k in ids]
        for k in raw.files:
            if k!='ids':
                a[k]=rank_features(raw[k][ix].astype(float))
    return a,ids


def persistent(a,b,keys):
    def stack(t):
        return np.column_stack([t[k] for k in keys])
    x,u=stack(a),stack(b)
    previous=seq.lag(x,a,1,None)
    cov=(x.T@x)/len(x)
    cross=(x.T@previous)/len(x)
    basis=eigh((cross+cross.T)*.5,cov+20*np.eye(cov.shape[0]),
               subset_by_index=(len(cov)-6,len(cov)-1))[1][:,::-1]
    return seq.z(x@basis),seq.z(u@basis)


def representation(x,a,mode):
    if mode=='compact':
        x=x[:,:4]
        h=seq.lag(x,a)
        return np.column_stack([x,h,abs(x-h),seq.density(a)])
    # Similarity to previous sounds at three time scales. Only events strictly
    # earlier than the query are candidates, regardless of their labels.
    ix,d=a['ix'][:,:20],a['d'][:,:20]
    shape=np.mean((x[:,None,:]-x[ix])**2,axis=2)
    weights=np.exp(-.5*shape)*np.exp(-d/3600.)
    scores=(weights[:,:,None]*x[ix]).sum(1)/weights.sum(1,keepdims=True).clip(1.)
    short=seq.lag(x,a,3,120,.75)
    long=seq.lag(x,a,16,7200,.92)
    near=np.column_stack([weights.max(1),np.log1p(weights.sum(1)),weights[:,0]])
    return np.column_stack([x,short,long,scores,abs(x-short),abs(x-long),seq.z(near),seq.density(a)])


def lda(x,y,u):
    classes=np.unique(y)
    model=LinearDiscriminantAnalysis(solver='lsqr',shrinkage='auto',
                                      priors=np.full(len(classes),1./len(classes)))
    return model.fit(x,y).decision_function(u)


def classify(x,y,u):
    flat=lda(x,y,u)
    pair=np.zeros((len(u),4,4))
    for i,j in itertools.combinations(range(4),2):
        keep=(y==i)|(y==j)
        v=lda(x[keep],y[keep],u)
        pair[:,j,i]=v
        pair[:,i,j]=-v
    # Complete graph least-squares reconciliation of all pairwise log odds.
    ls=pair.mean(2)
    # Geometric combination of opposing binary gates and a non-sleep head.
    gate=lda(x,y==3,u)-np.log(3.)
    keep=y!=3
    other=softmax(lda(x[keep],y[keep],u),axis=1)
    sleep=expit(gate)
    hierarchical=np.column_stack([(1-sleep[:,None])*other,sleep])
    return dict(flat=softmax(flat,axis=1),pair=softmax(ls,axis=1),
                hier=hierarchical,robust=softmax(pair.min(2),axis=1))


def combine(a,b,weight=.5):
    return softmax((1.-weight)*np.log(a.clip(1e-15))+weight*np.log(b.clip(1e-15)),axis=1)


def run(pair,out):
    groups=(16,17) if pair=='juvenile' else (9,10)
    base=['band','delta','cep','rhythm','envelope']
    curve=['texture','motion','active','modulation']
    ambient=['back','dry']
    designs={'v35':base,'curve':curve,'ambient':ambient,
             'all':base+curve+ambient,'plus':base+curve,'contrast':base+ambient}
    inputs={g:load(g,pair,out) for g in groups}
    for g in groups:
        src=sum(groups)-g
        a,aid=inputs[src]
        b,bid=inputs[g]
        assert set(aid).isdisjoint(bid)
        y=np.load(f'bench36/truth{src}.npz')['y']
        with np.load(f'bench36/scores{g}.npz') as cached:
            assert np.array_equal(bid,cached['ids'])
            full,order=cached['full'],cached['order']
        pred={}
        for name,keys in designs.items():
            x,u=persistent(a,b,keys)
            for mode in ['compact','echo']:
                left=representation(x,a,mode)
                right=representation(u,b,mode)
                methods=classify(left,y,right)
                for key,p in methods.items():
                    tag=f'{name}_{mode}_{key}'
                    pred[tag]=p
                    pred[tag+'_order']=combine(p,order,1/3)
                    pred[tag+'_mix']=combine(p,full,2/3)
            print(src,'to',g,name,flush=True)
        assert all(np.allclose(p.sum(1),1.) for p in pred.values())
        np.savez(out/f'experts-{g}.npz',ids=bid,**{k:v.astype('f') for k,v in pred.items()})


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--pair',choices=['juvenile','adult'],default='juvenile')
    p.add_argument('--out',type=Path,default=Path('bench37'))
    run(**vars(p.parse_args()))
