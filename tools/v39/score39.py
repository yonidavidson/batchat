"""Open held-out contexts only after all predictions have been written."""
from pathlib import Path
import csv,json
import numpy as np
P=Path('bench39')
OUT=Path('data/v39')
OUT.mkdir(exist_ok=True,parents=True)
CORE=['D','E','offline']
def matrix(y,p):
    return np.bincount(4*y.astype(int)+p,minlength=16).reshape(4,4)
def metrics(m):
    n=m.sum(1)
    recall=np.divide(m.diagonal(),n,out=np.zeros(4),where=n>0)
    return dict(matrix=m.tolist(),recall=[float(r) if k else None for r,k in zip(recall,n)],
        ba=float(recall[n>0].mean()),sleep_tp=int(m[3,3]),sleep_fp=int(m[:3,3].sum()),
        correct=int(m.trace()),accuracy=float(m.trace()/m.sum()),support=n.tolist())
def summarize(groups,keys):
    out={}
    for k in keys:
        r=[v[k] for v in groups.values()]
        out[k]=dict(mean_ba=float(np.mean([h['ba'] for h in r])),
            **{f:sum(h[f] for h in r) for f in ('sleep_tp','sleep_fp','correct')},
            matrix=np.sum([h['matrix'] for h in r],0).tolist())
    return out

def run():
    inv=json.loads((P/'inventory.json').read_text())
    assert all((P/f'pred-{g}.npz').exists() for g in (1,2))
    groups={}; audit=[]; weekly={}; diagnostic={}
    for g in [1,2]:
        i=inv[str(g)]
        pred=dict(np.load(P/f'pred-{g}.npz'))
        labels=dict(np.load(P/f'labels-{g}.npz'))
        ids=pred.pop('ids')
        assert np.array_equal(labels['ids'],ids)
        assert len(ids)==i['total']==len(set(ids))
        eligible=(np.arange(len(ids))>=i['warmup'])&(labels['y']>=0)
        use=np.flatnonzero(eligible)
        assert len(use)==i['scored']
        y=labels['y'][use]
        assert set(y)=={0,1,3}
        w=labels['week'][use]
        r={k:metrics(matrix(y,p[use])) for k,p in pred.items()}
        groups[g]=dict(**i,**{k:r[k] for k in CORE})
        diagnostic[g]={k:r[k] for k in r if k not in CORE}
        for j in use:
            audit.append(dict(file=ids[j],group=g,week=labels['week'][j],truth=labels['y'][j],
                              **{k:p[j] for k,p in pred.items()}))
        weekly[g]={int(j):{k:matrix(y[w==j],pred[k][use][w==j]).tolist() for k in CORE} for j in np.unique(w)}
        for k in CORE:
            a=r[k]
            print(g,k,'mean recall',round(100*a['ba'],3),'correct',a['correct'],'sleep',a['sleep_tp'],a['sleep_fp'],a['matrix'])
    assert len({r['file'] for r in audit})==len(audit)
    with (P/'predictions.csv').open('w') as f:
        wr=csv.DictWriter(f,fieldnames=list(audit[0]));wr.writeheader();wr.writerows(audit)
    summary=summarize(groups,CORE)
    omit={}
    for w in sorted(set(weekly[1])|set(weekly[2])):
        reduced={g:{k:metrics(np.array(groups[g][k]['matrix'])-np.array(weekly[g].get(w,{}).get(k,np.zeros((4,4),int)))) for k in CORE} for g in groups}
        t=summarize(reduced,CORE)
        omit[w]=100*(t['E']['mean_ba']-t['D']['mean_ba'])
    out=dict(groups=groups,summary=summary,scored=len(audit),
        classes=['feeding','mating protest','threat display','interaction in sleep cluster'],
        source_fits=diagnostic,leave_one_week_out_delta_pp=omit)
    print('Post-calibration calls',len(audit),'summary',summary, 'week deletion',min(omit.values()),max(omit.values()))
    for name,z in [('results',out),('weeks',weekly)]:
        (OUT/(name+'.json')).write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':run()
