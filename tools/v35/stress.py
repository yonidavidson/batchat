"""Use one week of unlabelled calls to calibrate, then freeze for future days."""
from datetime import datetime
from scipy.special import ndtri
import numpy as np
from inputs import load,OUT,manifest,CONTEXTS,PAIRS
from models import scale,balanced
from tally import count, metrics
from context import prior,minute
import sys, json


def calendar_days(rows):
    return np.array([datetime.strptime(r['day'],'%y%m%d').toordinal() for r in rows])


def transform(ref,x):
    ranks=[]
    for a,b in zip(ref.T,x.T):
        ordered=np.sort(a)
        ranks.append((np.searchsorted(ordered,b,'left')+np.searchsorted(ordered,b,'right'))*.5)
    return ndtri((np.column_stack(ranks)+.5)/(len(ref)+1)).clip(-4,4)


def calibrated(sets,source_y,cal,train,test):
    by_view=[]
    for name,x in sets.items():
        source,_=scale(x[train],x[cal],'rank')
        future=transform(x[cal],x[test])
        by_view.append(balanced(source,source_y,future))
    return np.mean(by_view,axis=0)


def run(v,groups):
    rows,gx,y,views=load(groups,'spec' in v)
    t=minute(rows)
    days=calendar_days(rows)
    report={}
    for g in groups:
        tr=gx==PAIRS[g]
        dest=gx==g
        limit=days[dest].min()+7
        cal=dest & (days<limit)
        test=dest & (days>=limit)
        assert not np.any(tr & dest) and not np.any(cal & test)
        sound=calibrated(views,y[tr],cal,tr,test)
        prior_score=prior(t[tr],y[tr],t[test])
        values={'week_audio':sound.argmax(1),'clock':prior_score.argmax(1),
                'week_clock':(sound*prior_score).argmax(1)}
        for mode in ['source','rank']:
            with np.load(OUT/f'{v}-time-{g}-{mode}.npz') as z:
                values[mode+'_clock']=z['views_time'][test[dest]].argmax(1)
        values['encoder']=np.array([CONTEXTS.index(int(r['encoder'])) for r in manifest(g)])[test[dest]]
        report[str(g)]={'calibration':int(cal.sum()),'test':int(test.sum()),'models':{}}
        for key,p in values.items():
            report[str(g)]['models'][key]=metrics(y[test],p)
            print(g,int(cal.sum()),key,count(y[test],p),flush=True)
        np.savez(OUT/f'{v}-week-{g}.npz',**values)
    (OUT/f'{v}-stress.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    run(sys.argv[1],(16,17) if 'adult' not in sys.argv[1] else (9,10))
