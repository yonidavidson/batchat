"""Check published aggregates and optional private call audits using the standard library."""
from pathlib import Path
from collections import defaultdict
import csv,json,sys
from statistics import mean
OUT=Path('data/v40')
if not OUT.is_dir():OUT=Path(__file__).resolve().parent
def read(p):return json.loads((OUT/p).read_text())
def empty():return [[0]*4 for _ in range(4)]
def total(xs):return [[sum(a[i][j] for a in xs) for j in range(4)] for i in range(4)]
def recall(cm):return mean(row[i]/sum(row) for i,row in enumerate(cm) if sum(row))
def rows(path):
    with Path(path).open() as f:return list(csv.DictReader(f))
def main():
    report=read('results.json')
    w=read('weeks.json')
    grid=rows(OUT/'source-grid.csv')
    selection=read('selection.json')
    assert len(grid)==len({(x['view'],x['fit'],x['center']) for x in grid})==140
    for x in grid:
        assert abs(float(x['mean'])-(float(x['ba16'])+float(x['ba17']))/2)<1e-12
    for name,views in [('A',{'mixed','local','wide'}),('sound',{'sound'}),('activity',{'activity'})]:
        best=max((x for x in grid if x['view'] in views),key=lambda x:float(x['mean']))
        assert all(str(v)==best[k] for k,v in selection[name].items())
    groups=report['groups']
    models=set(report['summary'])
    assert set(groups)==set(w)=={'1','2'}
    assert models=={'E','A','B','C','A10','C10','sound','activity'}
    assert report['scored']==2733
    old=OUT.parent/'v39'/'results.json'
    for g in groups:
        assert set(groups[g])==models
        if old.exists():
            assert groups[g]['E']['matrix']==json.loads(old.read_text())['groups'][g]['E']['matrix']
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
        assert set(result)==models-{'E'}
        assert all(abs(result[k]-100*(val[k]-val['E']))<1.e-10 for k in result)
    print('Verified source screening, locked selection, four-way predictions, three-class metric and 13 week deletions.')
    if len(sys.argv)>1:
        tables=defaultdict(empty)
        data=rows(sys.argv[1])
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
        if len(sys.argv)>2:
            previous=rows(sys.argv[2])
            assert len(data)==len(previous)
            for x,y in zip(data,previous):
                assert all(x[key]==y[key] for key in ('file','group','week','truth','E'))
        print('All 2,733 predictions per model match.')
if __name__=='__main__':main()
