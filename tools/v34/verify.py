"""Verify the aggregate report, and optionally recount the local prediction CSVs."""
import csv
import json
import sys
from pathlib import Path
from statistics import mean
from math import isclose

LABELS = ('3','9','10','12')
OLD = ('gmm','bands','encoder','combined','same_input')
ALL = (*OLD,'timbre','flat','hierarchy','fusion')


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def count(rows, method):
    return [[sum(r['context']==truth and r[method]==output for r in rows)
             for output in LABELS] for truth in LABELS]


def verify(where, name):
    published = json.loads((where / (name+'.json')).read_text())
    legacy = read(Path('data/four') / (name+'.csv'))
    expected = 1363 if name == 'restricted' else 2130
    assert len(legacy) == expected == len({r['file'] for r in legacy})
    path = where / (name+'.csv')
    if path.exists():
        rows = read(path)
        assert len(rows) == len(legacy)
        for row, old in zip(rows,legacy):
            assert all(row[key]==old[key] for key in ('file','date','caller','listener','context',*OLD))
            assert all(row[key] in LABELS for key in ALL)
            scores = [float(row['score_'+key]) for key in LABELS]
            assert min(scores)>=0 and abs(sum(scores)-1)<1e-7
            assert abs(scores[LABELS.index(row['fusion'])]-max(scores))<1e-7
            assert (float(row['sleep_gate'])>=.5) == (row['hierarchy']=='12')
    folds = published.get('folds')
    callers = sorted({int(row['caller']) for row in legacy})
    if name=='caller' and not folds:
        sizes=[sum(str(b) not in (r['caller'],r['listener']) for r in legacy) for b in callers]
        assert published['fold_summary']==dict(n=len(callers),test_total=expected,
            min_train=min(sizes),max_train=max(sizes),background_per_fit=[3900])
    elif name=='caller':
        assert [fold['held'] for fold in folds]==callers
        for fold in folds:
            b = str(fold['held'])
            assert fold['train']==sum(b not in (row['caller'],row['listener']) for row in legacy)
            assert fold['test']==sum(b==row['caller'] for row in legacy)
            assert fold['background']==3900
    else:
        assert folds == dict(outer=expected,inner=expected-1,background=3900)
    models=published['models']
    assert set(models)==set(ALL)
    assert 0 < published['valid_draws'] <= 10000
    for key,model in models.items():
        m = model['matrix']
        if key in OLD:
            assert m==count(legacy,key)
        if path.exists():
            assert m==count(rows,key)
        assert [sum(a) for a in m]==[sum(r['context']==c for r in legacy) for c in LABELS]
        recall=[row[i]/sum(row) for i,row in enumerate(m)]
        assert recall==model['recall']
        assert isclose(mean(recall),model['ba'])
        assert sum(row[i] for i,row in enumerate(m))==model['correct']
        assert set(model['comparisons']) == set(ALL) - {key}
        for other, delta in model['comparisons'].items():
            reverse=models[other]['comparisons'][key]
            left,right = delta['paired95']
            assert -1 <= left <= right <= 1
            assert abs(left+reverse['paired95'][1]) < 1e-10
            if 'omit_one' in delta:
                assert len(delta['omit_one']) == len(callers)
                assert all(abs(a+b)<1e-10 for a,b in zip(delta['omit_one'],reverse['omit_one']))
    print(name, expected, 'calls checked', 'including local predictions' if path.exists() else 'against controls')


def extra(where):
    rows=read(Path('data/four/call.csv'))
    for name in ['month','control','ablation']:
        report=json.loads((where / (name+'.json')).read_text())
        totals=[sum(r['context']==c for r in rows) for c in LABELS]
        for k,m in report['models'].items():
            matrix=m['matrix']
            assert [sum(row) for row in matrix]==totals
            assert isclose(mean(row[i]/sum(row) for i,row in enumerate(matrix)),m['ba'])
            if name=='month' and (where/'month.csv').exists():
                held=read(where/'month.csv')
                assert len(held)==len(rows)
                assert all(r['file']==h['file'] and r['context']==h['context'] for r,h in zip(rows,held))
                assert matrix==count(held,k)
        print(name, 'checks passed')


if __name__ == '__main__':
    for name in ('call','caller','restricted'):
        verify(Path(sys.argv[1] if len(sys.argv)>1 else 'data/v34'), name)
    extra(Path(sys.argv[1] if len(sys.argv)>1 else 'data/v34'))
    where=Path(sys.argv[1] if len(sys.argv)>1 else 'data/v34')
    cohorts=json.loads((where/'adults.json').read_text())
    assert set(cohorts)=={'9_to_10','10_to_9'}
    for name,d in cohorts.items():
        legacy=read(Path('data/colonies')/(name+'.csv'))
        assert d['test']==len(legacy) and d['test']+d['train']==2130
        for k,m in d['models'].items():
            matrix=m['matrix']
            assert [sum(row) for row in matrix]==[sum(r['context']==c for r in legacy) for c in LABELS]
            assert isclose(mean(row[i]/sum(row) for i,row in enumerate(matrix)),m['ba'])
            if k in legacy[0]:
                assert count(legacy,k)==matrix
        print(name,'checks passed')
