"""Stress-test an unknown global clock shift using unlabeled activity times."""
import sys,json
from inputs import OUT,load,PAIRS
from context import minute,prior
from scipy.ndimage import gaussian_filter1d
import numpy as np
from tally import metrics


def offset(t,u):
    """Estimate a single integer-hour correction. No context labels are inputs."""
    def activity(m):
        return gaussian_filter1d(np.bincount(m,minlength=1440).astype(float),60.,mode='wrap')
    a,b=activity(t),activity(u)
    scores=np.array([a@np.roll(b,j*60) for j in range(-12,12)])
    return int(scores.argmax()-12)


def assess(v,groups):
    rows,gx,y,views=load(groups,v=='spec')
    t=minute(rows)
    report={}
    for g in groups:
        tr=gx==PAIRS[g]
        test=gx==g
        audio=np.load(OUT/f'{v}-{g}-rank.npz')['views'] if g in (16,17) else None
        if audio is None:
            from models import balanced,scale
            models=[]
            for features in views.values():
                a,b=scale(features[tr],features[test],'rank')
                models.append(balanced(a,y[tr],b))
            audio=np.mean(models,axis=0)
        result={}
        for shift in range(24):
            target=(t[test]+shift*60)%1440
            correct=offset(t[tr],target)
            p=prior(t[tr],y[tr],(target+60*correct)%1440)
            prediction=(p*audio).argmax(1)
            if shift==0:
                first=prediction
            else:
                np.testing.assert_array_equal(first,prediction)
            if shift in (0,6):
                result[str(shift)]=dict(correction_hours=correct,**metrics(y[test],prediction))
        print(g,'correction',result['0']['correction_hours'],'shift-6',result['6']['correction_hours'],
              'BA',result['0']['ba'],'sleep',result['0']['sleep_tp'])
        report[str(g)]=result
    return report

if __name__=='__main__':
    v=sys.argv[1]
    result={**assess(v,(16,17)), **assess(v,(9,10))}
    (OUT/f'{v}-phase.json').write_text(json.dumps(result,indent=2)+'\n')
