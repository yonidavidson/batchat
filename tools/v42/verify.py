"""Check published aggregates and optional private call audits using the standard library."""
from pathlib import Path
from collections import defaultdict
import csv,json,sys
from statistics import mean
OUT=Path('data/v42')
if not OUT.is_dir():OUT=Path(__file__).resolve().parent
ROOT=OUT
def read(p):return json.loads((OUT/p).read_text())
def empty():return [[0]*4 for _ in range(4)]
def total(xs):return [[sum(a[i][j] for a in xs) for j in range(4)] for i in range(4)]
def recall(cm):return mean(row[i]/sum(row) for i,row in enumerate(cm) if sum(row))
def rows(path):
    with Path(path).open() as f:return list(csv.DictReader(f))
def verify(strict,extra,local):
    global OUT
    OUT=ROOT/'no9' if strict else ROOT
    key='J' if extra else 'F'
    second='L' if extra else 'M'
    if extra:OUT=OUT/'extra'
    print(OUT)
    report=read('results.json')
    w=read('weeks.json')
    groups=report['groups']
    models=set(report['summary'])
    assert set(groups)==set(w)=={'1','2'}
    assert models==({'J','D','E','W','X','Y','L'} if extra else {'F','S','K','P','J','H','V','G','M','L'})
    assert report['scored']==2733
    old=ROOT.parent/'v41'/('no9' if strict else '')/'results.json'
    if extra:old=OUT.parent/'results.json'
    for g in groups:
        assert set(groups[g])==models
        if old.exists():
            for k in (key,second):
                assert groups[g][k]['matrix']==json.loads(old.read_text())['groups'][g][k]['matrix']
        for k,z in groups[g].items():
            cm=z['matrix']
            assert len(cm)==4 and all(len(row)==4 and min(row)>=0 for row in cm)
            assert [sum(a) for a in cm]==z['support']=={'1':[393,102,0,265],'2':[535,325,0,1113]}[g]
            assert z['recall']==[row[i]/sum(row) if sum(row) else None for i,row in enumerate(cm)]
            assert abs(recall(cm)-z['ba'])<1e-12
            assert z['correct']==sum(a[i] for i,a in enumerate(cm)) and z['accuracy']==z['correct']/sum(z['support'])
            assert z['sleep_tp']==cm[3][3] and z['sleep_fp']==sum(a[3] for a in cm[:3])
            assert total([week[k] for week in w[g].values()])==cm
    for k,z in report['summary'].items():
        assert abs(z['mean_ba']-mean(v[k]['ba'] for v in groups.values()))<1e-12
        assert all(z[key]==sum(v[k][key] for v in groups.values()) for key in ('correct','sleep_tp','sleep_fp'))
        assert z['matrix']==total([v[k]['matrix'] for v in groups.values()])
        print(k,round(100*z['mean_ba'],4),z['correct'],z['sleep_tp'],z['sleep_fp'])
    drop=report['leave_one_week_out_delta_pp']
    assert len(drop)==13 and set(drop)==set(w['1'])|set(w['2'])
    for week,result in drop.items():
        val={k:mean(recall(total([a[k] for t,a in ww.items() if t!=week])) for ww in w.values()) for k in models}
        assert set(result)==models-{key}
        assert all(abs(result[k]-100*(val[k]-val[key]))<1.e-10 for k in result)
    print('Verified paired comparison, four-way predictions, three-class metric and 13 week deletions.')
    if not extra:
        di=read('diagnostics.json')
        for pair,v in di['comparisons'].items():
            a,b=pair.split('_')
            m=v['paired']
            assert sum(map(sum,m))==2733 and sum(m[1])==report['summary'][a]['correct']
            assert m[0][1]+m[1][1]==report['summary'][b]['correct']
            assert abs(v['delta_points']-100*(report['summary'][b]['mean_ba']-report['summary'][a]['mean_ba']))<1.e-10
    if local:
        base=local/('no9' if strict else '')
        current=base/('extra' if extra else '')
        tables=defaultdict(empty)
        data=rows(current/'predictions.csv')
        assert len(data)==len(set(r['file'] for r in data))==2733
        for r in data:
            y=int(r['truth'])
            assert y in (0,1,3)
            for k in models:
                pred=int(r[k]);assert pred in range(4)
                tables[r['group'],r['week'],k][y][pred]+=1
        for g,group in w.items():
            for week,values in group.items():
                for k,cm in values.items():assert tables[g,week,k]==cm
        previous=rows(base/('predictions.csv' if extra else 'reference41.csv'))
        assert len(data)==len(previous)
        for x,y in zip(data,previous):
            assert all(x[k]==y[k] for k in ('file','group','week','truth',key,second))
        if not extra:
            from diagnostics42 import report as diagnostic
            assert diagnostic(data,previous,report)==di
        if extra:
            from paired42 import link
            linked=link(previous,data,json.loads(old.read_text()),report)
            assert linked==json.loads((OUT.parent/'paired.json').read_text())
        print('All 2,733 predictions per model match.')

def verify_example():
    import math
    data=json.loads((ROOT/'example.json').read_text())
    ext=json.loads((ROOT/'extension.json').read_text())
    assert data['n']==ext['n']==16 and data['scores']['F']==ext['scores']['F']
    def check(a,b):
        assert max(abs(x/sum(a)-y) for x,y in zip(a,b))<1.e-10
    w=data['weights']
    z=data['scores']
    check([math.prod(z[k][i]**(v/sum(w.values())) for k,v in w.items()) for i in range(4)],z['U'])
    check([x*b for x,b in zip(z['U'],[1.6,1,.75,1])],z['F'])
    f=ext['factors_relative_to_sleep']
    for k in f:
        check([x*b for x,b in zip(z['F'],f[k])],ext['scores'][k])
    check([x*math.prod(f[k][i] for k in f) for i,x in enumerate(z['F'])],ext['scores']['J'])
    print('Verified composite score flow.')

def room8(local):
    data=json.loads((ROOT/'room8.json').read_text())
    if local:
        items=rows(local/'room8'/'predictions.csv')
        assert len(items)==len(set(i['file'] for i in items))==data['scored']
    for section,group in data['regimes'].items():
        assert set(group)=={'C10','F','J','X'}
        for k,v in group.items():
            cm=v['matrix']
            assert v['support']==list(map(sum,cm)) and sum(v['support'])==data['scored']
            assert v['recall']==[row[i]/sum(row) if sum(row) else None for i,row in enumerate(cm)]
            assert v['feeding_sleep_mean']==mean([v['recall'][0],v['recall'][3]])
            assert v['correct']==sum(r[i] for i,r in enumerate(cm))
            if local:
                m=empty()
                for r in items:m[int(r['truth'])][int(r[section+'_'+k])]+=1
                assert m==cm
    print('Verified single-channel group separately.')

if __name__=='__main__':
    audit=Path(sys.argv[1]) if len(sys.argv)>1 else None
    verify_example()
    for strict in [False,True]:
        for extra in [False,True]:verify(strict,extra,audit)
    room8(audit)
