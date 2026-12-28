"""Link the pre-existing F decisions and follow-up X decisions without refitting."""
from pathlib import Path
import json
from statistics import mean
from diagnostics42 import read,paired

def link(main,follow,report,extra):
    assert len(main)==len(follow)==2733
    merged=[]
    for x,y in zip(main,follow):
        assert all(x[k]==y[k] for k in ['file','group','week','truth','J','L'])
        merged.append(dict(x,X=y['X']))
    changes=[100*(extra['groups'][g]['X']['ba']-report['groups'][g]['F']['ba']) for g in ('1','2')]
    weeks={k:v['J']+extra['leave_one_week_out_delta_pp'][k]['X']
           for k,v in report['leave_one_week_out_delta_pp'].items()}
    return dict(paired_F_X=paired(merged,'F','X'),mean_delta_points=mean(changes),
                colony_delta_points=changes,omit_week_delta_points=weeks)
if __name__=='__main__':
    for sub in ('','no9'):
        p=Path('bench42')/sub
        d=Path('data/v42')/sub
        result=link(read(p/'predictions.csv'),read(p/'extra/predictions.csv'),
                    json.loads((d/'results.json').read_text()),json.loads((d/'extra/results.json').read_text()))
        (d/'paired.json').write_text(json.dumps(result,indent=2)+'\n')
        vals=result['omit_week_delta_points'].values()
        print(sub,result['paired_F_X'],result['mean_delta_points'],result['colony_delta_points'],min(vals),max(vals))
