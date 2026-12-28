"""Source selection before transfer. Uses no summer labels or v39 predictions."""
import os,sys
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from datetime import datetime
import json,csv
import numpy as np
from scipy.special import ndtri,softmax
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
sys.path.insert(0,'tools/v38')
from expanding import ranks,norm
P=Path('bench40')
OUT=Path('data/v40')
OUT.mkdir(exist_ok=True,parents=True)
KEYS=['mfcc','motion','shape','rhythm']
def origin(d):
    return np.column_stack([d[k].astype(float) for k in KEYS])
def source(g):
    with np.load('audit37/cohort.npz' if g!=10 else P/'adult10.npz') as f:
        ix=np.flatnonzero(f['g']==g)
        ix=ix[np.lexsort((f['ids'][ix],f['t'][ix]))]
        d={k:f[k][ix] for k in ['t','ids','y']+KEYS}
    return d
def summer(g):
    with np.load(P/f'target{g}.npz') as f:return {k:f[k] for k in KEYS+['t','ids','digest']}
def population(g):
    rows=[r for f in sorted(Path('raw').glob('*/rows.json')) for r in json.loads(f.read_text()) if int(r['treatment'])==g]
    times=np.sort([int((datetime.strptime(r['day']+r['time'],'%y%m%d%H%M%S')-datetime(2012,12,18)).total_seconds()) for r in rows])
    return times,set(r['file'] for r in rows),set(r['digest'].encode() for r in rows)

def features(d,timeline=None,ref=None):
    t=d['t']
    s=t if timeline is None else timeline
    assert np.all(np.diff(t)>=0) and (np.diff(s)>=0).all()
    def z(x):
        if ref is None:return ((x-x.mean(0))/x.std(0).clip(1.e-5)).clip(-4,4)
        return norm(x,t,ref)
    def rank(x):
        if ref is None:return ndtri((rankdata(x,axis=0)-.5)/len(x)).clip(-4,4)
        return ranks(x,t,ref)
    def activity(ts):
        j=ts.searchsorted(t,side='left')
        parts=[]
        for k in (1,2,4,8,16,32,64,128,256):
            parts.append(np.log1p(np.where(j<k,86400,np.minimum(86400,t-ts[(j-k).clip(min=0)]))))
        for tau in [10,30,120,300,600,1200,3600,7200,14400,21600,43200]:
            a,b=ts.searchsorted(t-tau),ts.searchsorted(t-2*tau)
            parts.extend([np.log1p(j-a),np.log1p(j-a)-np.log1p(a-b)])
        for tau in [60,600,1800,3600,7200]:
            starts=np.maximum.accumulate(np.where(np.diff(ts,prepend=ts[0]-86400)>=tau,np.arange(len(ts)),0))
            at=np.r_[0,starts][j]
            parts.extend([np.log1p(j-at),np.log1p(np.minimum(86400,t-ts[at]))])
        return z(np.column_stack(parts))
    count=activity(s)
    x=rank(origin(d))
    # Protect short-term acoustic contrast from differences in levels across colonies.
    small=x[:,np.r_[0:12,32:40,160:168,304:312,368:378]]
    spans=[]
    j=t.searchsorted(t,side='left')
    sums=np.vstack([np.zeros(small.shape[1]),np.cumsum(small,0)])
    for dur,k in ((45,4),(600,24),(3600,64)):
        left=np.maximum(t.searchsorted(t-dur),j-k)
        mu=(sums[j]-sums[left])/np.maximum(1,j-left)[:,None]
        spans.extend([mu,np.abs(small-mu)])
    short=np.column_stack(spans)
    return {'sound':x,'activity':count,'local':np.c_[small,count,short],
            'wide':np.c_[x,count,short],'mixed':np.c_[x,count,activity(t),short]}

def learn(x,y,key):
    if key=='logit':
        m=LogisticRegression(C=4/x.shape[1],max_iter=600,class_weight='balanced',tol=2.e-5)
    else:
        m=LinearDiscriminantAnalysis(solver='lsqr',priors=[.25]*4,shrinkage=float(key))
    return m.fit(x,y)
def fit_models(x,y):
    return {k:learn(x,y,k) for k in ['logit','0.15','0.55','0.85']}
def infer(models,x):
    log={k:m.decision_function(x) for k,m in models.items()}
    for k in ('0.15','0.55','0.85'):log[k+'+logit']=(log[k]+log['logit'])/2.
    return log
def cal(z,rho):
    return softmax(z-rho*z.mean(0),1)
def bal(y,p):
    cm=np.bincount(4*y.astype(int)+p,minlength=16).reshape(4,4)
    return (cm.diagonal()/cm.sum(1)).mean()
def validate():
    # Fit within source data only. Each chamber in turn is the validation fold.
    tables={};dev={};raw={}
    for g in (16,17):
        d=source(g);raw[g]=d
        timeline,ids,_=population(g)
        assert set(d['ids'])<=ids
        dev[g]=features(d,timeline)
    for g in (16,17):
        s=33-g
        for view,x in dev[s].items():
            z=infer(fit_models(x,raw[s]['y']),dev[g][view])
            for k,xlog in z.items():
                for rho in [0.,.25,.5,.75]:
                    q=cal(xlog,rho)
                    tables.setdefault((view,k,rho),{})[g]=bal(raw[g]['y'],q.argmax(1))
            print('Source fold',s,g,view,flush=True)
    rows=[dict(view=v,fit=k,center=r,ba16=m[16],ba17=m[17],mean=(m[16]+m[17])/2) for (v,k,r),m in tables.items()]
    rows.sort(key=lambda r:(-r['mean'],r['view'],r['fit'],r['center']))
    with (OUT/'source-grid.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    chosen={k:next(row for row in rows if row['view'] in choices) for k,choices in
           [('A',('mixed','local','wide')),('sound',('sound',)),('activity',('activity',))]}
    print('Selection',chosen,flush=True)
    (OUT/'selection.json').write_text(json.dumps(chosen,indent=2)+'\n')
if __name__=='__main__':validate()
