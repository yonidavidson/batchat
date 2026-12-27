"""Self-supervised acoustic persistence shared between chambers.

Both unlabeled batches contribute covariance statistics. All classification
fits use source labels alone. Current events have only strict predecessors.
"""
from pathlib import Path
import argparse
import numpy as np
from scipy.linalg import eigh
from experts import load,seq,classify,combine,rank_features


def shared(a,b,keys,mode):
    grouped=[]
    for data in [a,b]:
        x=np.column_stack([data[k] for k in keys])
        h=seq.lag(x,data,1,None)
        cov=x.T@x/len(x)
        gram=x.T@h/len(x)
        grouped.append((x,cov,(gram+gram.T)/2))
    (x,c,r),(t,d,s)=grouped
    if mode=='source':
        num,den=r,c
    else:
        num,den=(r+s)/2,(c+d)/2
        if mode=='stable':
            diff=c-d
            den=den+diff@diff/len(c)
    q=eigh(num,den+20*np.eye(len(den)),subset_by_index=(len(den)-8,len(den)-1))[1][:,::-1]
    return seq.z(x@q),seq.z(t@q)


def recurrence(x,a):
    # Summarize how often a call type recurs among preceding 32 events.
    # Never inspect a later recording to infer the local history.
    h=seq.lag(x,a)
    d,ix=a['d'],a['ix']
    distances=np.mean((x[:,None,:]-x[ix])**2,axis=2)
    sim=np.exp(-distances*.5)
    records=[x,h,abs(x-h),seq.density(a)]
    s1=seq.lag(x,a,4,120.,.75)
    s2=seq.lag(x,a,32,14400.,.95)
    records.extend([s1,s2,abs(s1-s2)])
    for seconds in [60,3600,21600]:
        w=sim*np.exp(-d/seconds)
        m=w.max(1)
        total=w.sum(1)
        records.append(seq.z(np.column_stack([m,np.log1p(total),
                            total/np.exp(-d/seconds).sum(1).clip(1.)])))
    return np.column_stack(records)


def design(x,a,layout):
    if layout=='compact':
        v=x[:,:4]
        h=seq.lag(v,a)
        return np.column_stack([v,h,abs(v-h),seq.density(a)])
    if layout=='recurrence':
        return recurrence(x[:,:6],a)
    v=rank_features(x[:,:4])
    h=seq.lag(v,a)
    return np.column_stack([v,h,abs(v-h),seq.density(a)])


def run(pair,out):
    groups=(16,17) if pair=='juvenile' else (9,10)
    base=['band','delta','cep','rhythm','envelope']
    curves=['texture','motion','active','modulation']
    ambient=['back','dry']
    designs={'base':base,'curve':base+curves,'ambient':base+ambient,'rich':base+curves+ambient}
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
            for mode in ('source','shared','stable'):
                x,t=shared(a,b,keys,mode)
                for layout in ('compact','rank','recurrence'):
                    if mode=='source' and layout=='compact':
                        continue
                    left=design(x,a,layout)
                    right=design(t,b,layout)
                    scores=classify(left,y,right)
                    methods={'flat':scores['flat'],'hier':scores['hier'],
                             'pairmix':combine(scores['pair'],scores['flat'],.5)}
                    for key,p in methods.items():
                        tag=f'{name}_{mode}_{layout}_{key}'
                        pred[tag]=combine(p,order,1/3).astype('f')
                        pred[tag+'_avg']=combine(p,full,.5).astype('f')
            print(src,'to',g,name,flush=True)
        np.savez(out/f'persist-{g}.npz',ids=bid,**pred)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--pair',choices=['juvenile','adult'],default='juvenile')
    p.add_argument('--out',type=Path,default=Path('bench37'))
    run(**vars(p.parse_args()))
