"""Offline refinement of the development grid using both directions of time."""
from history import *
from patch_order import rank_features,history,outputs,HEADS
def locals_for(a):
    local={}
    for path,keys in [('bench35/band.npz',HEADS[:2]),('bench36/order/patch-juvenile.npz',HEADS[2:])]:
        with np.load(path) as raw:
            pos={v:i for i,v in enumerate(raw['ids'])}
            sel=[pos[i] for i in a['ids']]
            for k in keys:local[k]=rank_features(raw[k][sel].astype(float))
    return local
def local_context(a):
    t=a['t']
    sym,split={},{}
    for k,x in locals_for(a).items():
        n=x.shape[1]
        before=history(x,t)[:,n:]
        after=history(x[::-1],-t[::-1])[::-1,n:]
        sym[k]=np.c_[x,(before+after)/2]
        split[k]=np.c_[x,before,after]
    return sym,split
def direction_cache(a):
    t=-a['t'][::-1]
    i,d=index(t)
    return i,d
def run_group(g,a,b):
    y=a['y']; x,t=persistent(a,b)
    A,B=views(a,x,True),views(b,t,True)
    aa=local_context(a);bb=local_context(b)
    orders={'prev':b['order']}
    for n,name in enumerate(['sym','split']):
        orders[name]=outputs(aa[n],bb[n],y)['combined']
    sp,tr=join(g,1)
    assert np.array_equal(sp['ids'],b['ids'])
    ix,d=direction_cache(b)
    prior=conditional(a['ix'],a['d'],y)
    reverse=conditional(*direction_cache(a),y[::-1])
    pred={}; summaries={}
    for feat in ['sound','extended']:
        for shrink in [.55,.75,.9]:
            model=LinearDiscriminantAnalysis(priors=[.25]*4,solver='lsqr',shrinkage=shrink)
            p=model.fit(A[feat],y).predict_proba(B[feat])
            mix={}
            for k,v in orders.items():
                for w in [.25,.35,.45]:
                    mix[f'{feat}_{shrink}_{k}_{w}']=geometric((1-w,p),(w,v))
            raw=np.stack(list(mix.values()),axis=1)
            f=posterior(raw,b['ix'],b['d'],*prior)
            r=posterior(raw[::-1],ix,d,*reverse)[::-1]
            for alg,answer in [('f',f),('mean',np.sqrt(f*r)),('both',f*r/raw.clip(1e-12))]:
                for i,key in enumerate(mix):
                    v=answer[:,i]
                    for w in [0,.1,.2,.3]:
                        q=geometric((1-w,v),(w,tr['supervised']))
                        for kind,ans in [('raw',q.argmax(1)),('veto',veto(q,sp['known_expert']))]:
                            nm=f'{key}_{alg}_{w}_{kind}'
                            cm=np.bincount(4*b['y']+ans,minlength=16).reshape(4,4)
                            pred[nm]=ans.astype('b')
                            summaries[nm]={f'{col}{g}':val for col,val in zip(['ba','tp','fp','feed','protest','perch','feed_as_sleep'],
                             [100*(cm.diagonal()/cm.sum(1)).mean(),cm[3,3],cm[:3,3].sum(),*cm.diagonal()[:3],cm[0,3]])}
    np.savez(P/f'symmetric{g}.npz',ids=b['ids'],**pred)
    return summaries
if __name__=='__main__':
    data={g:stream(g) for g in (16,17)}
    A,B=[run_group(g,data[33-g],data[g]) for g in (16,17)]
    rows=sorted([dict(setting=k,mean=(A[k]['ba16']+B[k]['ba17'])/2,**A[k],**B[k]) for k in A],key=lambda r:-r['mean'])
    save_table(OUT/'symmetric.csv',rows)
    for tag,top in [('mean',rows),('strict',[r for r in rows if r['fp16']<=65 and r['fp17']<=237 and r['tp16']>=3101 and r['tp17']>=4982 and r['ba17']>62.5933]),('best16',sorted(rows,key=lambda r:-r['ba16'])),('75plus',[r for r in rows if r['ba16']>=75 and r['ba17']>=62.5933])]:
        print(tag,len(top),list(top[0].values()) if top else None)
