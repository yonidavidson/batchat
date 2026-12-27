"""Recount the aggregate public site and optionally audit local predictions."""
import json
import csv
from math import isclose
from pathlib import Path
import sys

LABELS=(3,9,10,12)
BASE=Path('data/colonies')


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def check(cm,model):
    assert cm==model['matrix']
    assert len(cm)==4 and all(len(row)==4 and min(row)>=0 for row in cm)
    tp=[row[i] for i,row in enumerate(cm)]
    rates=[correct/sum(row) for correct,row in zip(tp,cm)]
    assert isclose(sum(rates)/4,model['ba']) and rates==model['recall']
    assert sum(tp)==model['correct']
    assert tp[-1]==model['sleep_tp'] and sum(row[-1] for row in cm[:3])==model['sleep_fp']
    assert isclose(model['sleep_precision'],tp[-1]/max(1,sum(row[-1] for row in cm)))
    return tp


def verify(root,local):
    get=lambda s: json.loads((root/(s+'.json')).read_text())
    small,results,week=get('summary'),get('results'),get('week')
    for g,s in [('16','17'),('17','16'),('9','10'),('10','9')]:
        old=read(BASE/f'{s}_to_{g}.csv')
        ref=small[g]
        assert len({r['file'] for r in old})==len(old)==sum(ref['total'])
        assert ref['total']==[sum(int(r['context'])==k for r in old) for k in LABELS]
        if local:
            rows=read(local/f'band-to{g}.csv')
            assert len(rows)==len(old)
            assert all(all(r[k]==r0[k] for k in ['file','caller','listener','context'])
                       for r,r0 in zip(rows,old))
        for k,model in results[g].items():
            matrix=model['matrix']
            if local or k=='v33':
                data,col=(old,'encoder') if k=='v33' else (rows,k)
                matrix=[[0]*4 for _ in range(4)]
                for r in data:
                    matrix[LABELS.index(int(r['context']))][LABELS.index(int(r[col]))]+=1
            assert ref[k]==check(matrix,model)
            assert [sum(row) for row in matrix]==ref['total']
            assert ref['fp'][k]==model['sleep_fp']
        c=results[g]['combined']
        assert c['sleep_rescued']-c['sleep_lost']==ref['combined'][3]-ref['v33'][3]
        if g in week:
            assert week[g]['test']+week[g]['calibration']==len(old)
            for m in week[g]['models'].values():
                check(m['matrix'],m)
                assert sum(map(sum,m['matrix']))==week[g]['test']
            scores=read(root/'screen.csv')
            winner=scores[0]
            assert winner['passes_both']=='True'
            assert all(float(winner['mean_ba'])>=float(r['mean_ba'])
                       for r in scores if r['passes_both']=='True')
            assert isclose(float(winner['ba_'+g]),c['ba'])
            for col,i in [('feeding',0),('protest',1),('perch',2),('sleep',3)]:
                assert isclose(float(winner[col+'_'+g]),c['recall'][i])
        print(g,len(old),'verified, combined BA',round(100*c['ba'],3))


if __name__=='__main__':
    verify(Path(sys.argv[1] if len(sys.argv)>1 else 'data/v35'),
           Path(sys.argv[2]) if len(sys.argv)>2 else None)
