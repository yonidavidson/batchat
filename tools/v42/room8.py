"""One-microphone check. Save predictions before running with --score."""
from pathlib import Path
import csv,json,sys
from transfer42 import np,c,softmax,ranks,norm,boost,recent,persist
sys.path.insert(0,'tools/v39')
from score39 import matrix,metrics
P=Path('bench42/room8')
OUT=Path('data/v42')
SETS=['filtered','no9']
def combine(d,n,arms):
    t=d['t']
    logs=[]
    for a in arms:
        w={'C10':2,'N':2,'Q':2,'R':2,'T':1}
        z=sum(v*np.log(a[k].clip(1.e-14)) for k,v in w.items())/sum(w.values())
        logs.append(np.log(softmax(z+np.log([1.6,1.,.75,1.]),1).clip(1.e-14)))
    evidence=np.stack([z[:,0]-z[:,3] for z in logs],axis=1)
    signal=persist(ranks(c.origin(d),t,n),t,n,evidence)
    close=t.searchsorted(t)-t.searchsorted(t-7200)
    far=t.searchsorted(t-7*3600)-t.searchsorted(t-14*3600)
    speed=norm(np.log((close+1)/2)-np.log((far+1)/7),t,n)
    out=[]
    for i,z in enumerate(logs):
        j=boost(z,1.4*signal[:,i])+.45*recent(t,n,z)+np.log([1.,1.25,.5,1.])
        x=boost(j,.8*speed.clip(-2,2))
        out.append(dict(C10=arms[i]['C10'],F=softmax(z,1),J=softmax(j,1),X=softmax(x,1)))
    return out

def arrays():
    with np.load(P/'target8.npz') as f:return {k:f[k] for k in ['ids','t','digest']+c.KEYS}
def predict():
    d=arrays()
    n=d['t'].searchsorted(d['t'][0]+604800)
    arms=[]
    for folder in (P,P/'no9'):
        row={}
        for k in ('C10','N','Q','T','R'):
            with np.load((P if k=='C10' else folder)/(k+'.npz')) as z:
                np.testing.assert_array_equal(z['ids'],d['ids'])
                a=z['p'].astype(float)
                row[k]=a/a.sum(1,keepdims=True)
        arms.append(row)
    results=combine(d,n,arms)
    end=n+(len(d['ids'])-n)//2
    short={k:v[:end] for k,v in d.items()}
    short['t']=short['t']+17291
    checks=combine(short,n,[{k:v[:end] for k,v in a.items()} for a in arms])
    for regime,res,check in zip(SETS,results,checks):
        for k,a in res.items():
            np.testing.assert_allclose(a.sum(1),1,atol=1.e-6)
            np.testing.assert_allclose(a[:end],check[k],atol=1.e-7)
            np.testing.assert_array_equal(a[:end].argmax(1),check[k].argmax(1))
        np.savez(P/f'{regime}.npz',ids=d['ids'],**res)
    print('Saved both treatments',len(d['ids']),n)
def score():
    d=arrays()
    n=int(d['t'].searchsorted(d['t'][0]+604800))
    result={'total':len(d['ids']),'calibration':n,'regimes':{}}
    assert all((P/f'{regime}.npz').exists() for regime in SETS)
    with open(P/'answers.csv') as f:labels={int(r['file']):int(r['truth']) for r in csv.DictReader(f)}
    assert set(labels)==set(d['ids'])
    truth=np.array([labels[i] for i in d['ids']])
    idx=np.flatnonzero((np.arange(len(truth))>=n)&(truth>=0))
    records=[dict(file=d['ids'][i],truth=truth[i]) for i in idx]
    result['scored']=len(idx)
    for regime in SETS:
        p=dict(np.load(P/f'{regime}.npz'))
        np.testing.assert_array_equal(d['ids'],p.pop('ids'))
        scores={}
        for k,val in p.items():
            pred=val[idx].argmax(1)
            m=metrics(matrix(truth[idx],pred))
            m['feeding_sleep_mean']=(m['recall'][0]+m['recall'][3])/2
            del m['ba']
            scores[k]=m
            for row,v in zip(records,pred):row[regime+'_'+k]=v
            print(regime,k,m['matrix'],round(100*m['feeding_sleep_mean'],3))
        result['regimes'][regime]=scores
    with open(P/'predictions.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    (OUT/'room8.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':
    if '--score' in sys.argv:score()
    else:predict()
