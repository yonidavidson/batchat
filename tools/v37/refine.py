"""Sensitivity to activity windows, neural residuals, and separate timing protocols."""
import sys
sys.path.insert(0,'tools/v36')
import activity as ac, json, glob
import numpy as np, torch
from neural37 import fit, values,SEEDS
from scipy.special import softmax
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA
from report import save_table
from filter37 import conditional,posterior
sys.path.insert(0,'tools/v36')
from build import index
from sequence import features,persistent,z
from pathlib import Path
D=Path('bench37/dev37')
D.mkdir(exist_ok=True,parents=True)
def views(a,x,g):
    t=a['t']
    ts=np.array([ac.secs(r) for p in sorted(glob.glob('raw/*/rows.json')) for r in json.load(open(p)) if int(r['treatment'])==g])
    idx,delta=index(-t)
    backwards=dict(ix=idx,d=delta)
    reg=features(x,a,'full')
    extr=np.c_[a['rhythm'][:,[0,1,2,4,6,7,16,18]],a['envelope'][:,[0,1,3,5,10,11,13,15]]]
    base=np.c_[reg,extr]
    ext=np.c_[base,a['aux']['context']]
    c,d,b=ac.count_features(-t,-t)
    f,j,r=ac.count_features(-t,-ts)
    fut=features(x,backwards,'full')[:,4:]
    return {'context':ext,'echo':np.c_[base,a['aux']['bouts'],a['aux']['burst']],
        'simple':np.c_[base,a['aux']['dense']],
        'offline':np.c_[ext,fut,c,d[:,6:],b,f,j,r],
        'offlineShort':np.c_[ext,fut],'offlineBouts':np.c_[base,fut,a['aux']['bouts'],r],
        'offlineDense':np.c_[base,fut,a['aux']['dense'],f,j,r]}
def outputs(g,a,b):
    x,t=persistent(a,b)
    A,B=views(a,x,33-g),views(b,t,g)
    y=a['y']
    orig={}
    for k,s in A.items():
        u=B[k]
        for shrink in [.04,.15,.35,.60,'auto']:
            m=LDA(priors=[.25]*4,solver='lsqr',shrinkage=shrink).fit(s,y)
            orig[k+'_'+str(shrink)]=m.predict_proba(u)
            if shrink==.15:
                data=[values(info,matrix[:,:4],m.decision_function(matrix),'compact',matrix) for info,matrix in ((a,s),(b,u))]
                for method in ['weighted','sample']:
                    nets=[fit(*data,torch.tensor(y,dtype=torch.long),'mlp',1,seed,method) for seed in SEEDS]
                    for ep in (8,16):
                        orig[k+'_'+method+str(ep)]=np.mean([q[ep] for q in nets],axis=0)
    prior,tran=conditional(a['ix'],a['d'],y)
    raw={}
    for k,p in orig.items():
        for w in [.2,1/3,.45,.55]:
            raw[k+f'_o{w:.3f}']=softmax((1-w)*np.log(p.clip(1e-15))+w*np.log(b['order'].clip(1e-15)),1)
    keys=list(raw)
    for j in range(0,len(keys),48):
        use=keys[j:j+48]
        q=posterior(np.stack([raw[k] for k in use],axis=1),b['ix'],b['d'],prior,tran)
        for i,k in enumerate(use):raw[k+'_T']=q[:,i,:]
    for k in list(raw):
        if 'offline' not in k:raw[k+'_clock']=raw[k]*b['timing']
    y=b['y']
    out={}
    pred={}
    for k,p in raw.items():
        pred[k]=p.argmax(1).astype('b')
        cm=np.bincount(4*y+pred[k],minlength=16).reshape(4,4)
        out[k]={f'{col}{g}':val for col,val in zip(['ba','tp','fp','feed','protest','perch'],
          [100*(cm.diagonal()/cm.sum(1)).mean(),cm[3,3],cm[:3,3].sum(),*cm.diagonal()[:3]])}
    np.savez(D/f'refine-{g}.npz',**pred)
    assert np.array_equal(pred['context_0.15_o0.333_T'],np.load(D/f'activity-{g}.npz')['extra_context-shrink-o0.33-T'])
    return out
if __name__=='__main__':
    ab={g:ac.build(g) for g in (16,17)}
    v,w=[outputs(g,ab[33-g],ab[g]) for g in (16,17)]
    rows=sorted([dict(setting=k,kind=ac.bucket(k),mean=(v[k]['ba16']+w[k]['ba17'])/2,**v[k],**w[k]) for k in v],key=lambda r:-r['mean'])
    save_table(D/'refine.csv',rows)
    for t in ('causal','offline','clock'):
        top=[r for r in rows if r['kind']==t]
        print(len(top),top[0])
        print([r for r in top if r['ba17']>56.21 and r['tp16']>=2815 and r['tp17']>=4216 and r['fp16']<=78 and r['fp17']<=237][:1])
