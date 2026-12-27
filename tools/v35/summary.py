"""Write aggregate charts and prediction diagnostics in fixed context order."""
import csv,json
import sys
from pathlib import Path
from inputs import OUT,manifest,PAIRS,CONTEXTS
from tally import metrics
import numpy as np


def summarize(version='band'):
    summary={}
    detail={}
    for g in PAIRS:
        data=manifest(g)
        y=np.array([CONTEXTS.index(int(r['context'])) for r in data])
        ids=np.array([int(r['caller']) for r in data])
        v33=np.array([CONTEXTS.index(int(r['encoder'])) for r in data])
        with np.load(OUT/f'{version}-confirm-{g}.npz') as m:
            preds={'v33':v33,**{k:m[k] for k in m.files}}
        if g in (16,17):
            with np.load(OUT/f'{version}-time-{g}-source.npz') as m:
                preds['source']=m['views_time'].argmax(1)
        score={k:metrics(y,p) for k,p in preds.items()}
        out={'total':np.bincount(y).tolist(),
             'fp':{k:m['sleep_fp'] for k,m in score.items()}}
        for k,p in preds.items():
            out[k]=np.bincount(y[y==p],minlength=4).tolist()
        summary[str(g)]=out
        both=preds['combined']
        score['combined']['sleep_rescued']=int(np.sum((y==3)&(v33!=3)&(both==3)))
        score['combined']['sleep_lost']=int(np.sum((y==3)&(v33==3)&(both!=3)))
        if g in (16,17):
            # Paired resampling of callers. Do not silently turn absent contexts into zeroes.
            who=np.unique(ids)
            draws=np.random.default_rng(357).multinomial(len(who),np.ones(len(who))/len(who),10000)
            den=np.array([np.bincount(y[ids==i],minlength=4) for i in who])
            valid=(draws@den>0).all(1)
            draws=draws[valid]
            hits={k:np.array([np.bincount(y[(ids==i)&(p==y)],minlength=4) for i in who])
                  for k,p in preds.items()}
            def ba(k):
                return (draws@hits[k]/(draws@den)).mean(1)
            score['combined']['draws']=int(valid.sum())
            score['combined']['paired_intervals']={k:np.percentile(ba('combined')-ba(k),[2.5,97.5]).tolist()
                                                     for k in ('v33','clock','sound','source')}
            score['combined']['sleep_gains_by_caller_count']=int(
                np.sum(hits['combined'][:,3]>hits['v33'][:,3]))
        detail[str(g)]=score
        print(g,'BA',round(score['combined']['ba']*100,3),'counts',out['combined'],
              'TP rescue + lost',score['combined']['sleep_rescued'],score['combined']['sleep_lost'])
        with (OUT/f'{version}-to{g}.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['file','caller','listener','context',*preds])
            for i,r in enumerate(data):
                w.writerow([r[c] for c in ['file','caller','listener','context']]+[CONTEXTS[p[i]] for p in preds.values()])
    return summary,detail


if __name__=='__main__':
    dest=Path(sys.argv[2])
    dest.mkdir(exist_ok=True,parents=True)
    summary,detail=summarize(sys.argv[1])
    for k,d in [('summary',summary),('results',detail)]:
        (dest/(k+'.json')).write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
