"""Compare locked v38 variants with the earlier MFCC sequence/transition model."""
from specialist import P
from pathlib import Path
import json,csv
import numpy as np
from scipy.special import softmax
from paired import holm,test
from tally import metrics
from report import save_table
OUT=Path('data/v38')
OUT.mkdir(exist_ok=True,parents=True)

def geometric(*weighted):
    return softmax(sum(w*np.log(p.clip(1.e-12)) for w,p in weighted),axis=1)
def veto(p,expert,threshold=.70):
    ans=p.argmax(1)
    ans[(ans==3)&(expert>=threshold)]=0
    return ans
def align(src,ids):
    loc={k:i for i,k in enumerate(src['ids'])}
    assert len(loc)==len(src['ids']) and len(set(ids))==len(ids)
    return np.asarray([loc[v] for v in ids])

def join(g,dst=0):
    sp=dict(np.load(P/f'specialist-{g}-{dst}.npz'))
    tr=dict(np.load(P/'transform'/f'p{g}.npz'))
    ix=align(tr,sp['ids'])
    return sp,{k:v[ix] for k,v in tr.items() if k!='ids'}

def evaluate():
    d=dict(np.load('audit37/cohort.npz'))
    prev=json.loads(Path('data/v37/secondary.json').read_text())
    weeks={k:np.zeros(21) for k in ['S','E']}
    report={'groups':{}}
    rows=[]
    for g in [16,17]:
        sp,tr=join(g)
        matched=sp['uncertain']
        baseline=sp['known']
        S=geometric((.8,baseline),(.2,tr['ssl']))
        E=geometric((.25,baseline),(.55,matched),(.20,tr['ssl']))
        predictions=dict(D=baseline.argmax(1),S=veto(S,sp['known_expert']),E=veto(E,sp['uncertain_expert']),
            S_no_veto=S.argmax(1),E_no_veto=E.argmax(1),matched=matched.argmax(1),
            S_only_veto=veto(baseline,sp['known_expert']),E_matched_veto=veto(matched,sp['uncertain_expert']),
            **{k:v.argmax(1) for k,v in tr.items()})
        mask=(d['g']==g)&(~d['known'])
        assert np.array_equal(sp['ids'],d['ids'][mask])
        y=d['y'][mask]
        wk=d['t'][mask]//604800
        m={k:metrics(y,pr) for k,pr in predictions.items()}
        assert m['D']['matrix']==prev['cohorts'][str(g)]['D']['matrix']
        report['groups'][g]=m
        for k in weeks:
            gain=(predictions[k]==y).astype(float)-(predictions['D']==y)
            weeks[k]+=np.bincount(wk,weights=100*gain/(8*np.bincount(y)[y]),minlength=21)
        for i,item in enumerate(sp['ids']):
            rows.append(dict(file=item,group=g,week=wk[i],truth=y[i],**{k:v[i] for k,v in predictions.items()}))
    save_table(P/'additional.csv',rows)
    save_table(OUT/'weeks.csv',[dict(week=i,**{k:v[i] for k,v in weeks.items()}) for i in range(21)])
    report['summary']={}
    for k in m:
        t=[s[k] for s in report['groups'].values()]
        z=dict(mean_ba=sum(a['ba'] for a in t)/2,**{key:sum(a[key] for a in t) for key in ['sleep_tp','sleep_fp']},feed_sleep=sum(a['matrix'][0][3] for a in t))
        report['summary'][k]=z
        print(k,*[round(100*a['ba'],3) for a in t],round(z['mean_ba']*100,3),z['sleep_tp'],z['sleep_fp'],z['feed_sleep'])
    for length in [1,2]:
        tests={k:test(np.add.reduceat(v,np.arange(0,len(v),length))) for k,v in weeks.items()}
        for k,p in zip(tests,holm([w['exact_p'] for w in tests.values()])):
            tests[k]['holm2']=p
            assert abs(100*(report['summary'][k]['mean_ba']-report['summary']['D']['mean_ba'])-tests[k]['delta_pp'])<1e-8
        print(length,tests)
        report['weeks'+str(length)]=tests
    (OUT/'comparison.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':evaluate()
