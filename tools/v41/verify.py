"""Check published aggregates and optional private call audits using the standard library."""
from pathlib import Path
from collections import defaultdict
import csv,json,sys
from statistics import mean
OUT=Path('data/v41')
if not OUT.is_dir():OUT=Path(__file__).resolve().parent
ROOT=OUT
def read(p):return json.loads((OUT/p).read_text())
def empty():return [[0]*4 for _ in range(4)]
def total(xs):return [[sum(a[i][j] for a in xs) for j in range(4)] for i in range(4)]
def recall(cm):return mean(row[i]/sum(row) for i,row in enumerate(cm) if sum(row))
def rows(path):
    with Path(path).open() as f:return list(csv.DictReader(f))
def verify(strict=False,check_rows=False):
    global OUT
    OUT=ROOT/'no9' if strict else ROOT
    print('Room 9 omitted' if strict else 'Planned comparison')
    report=read('results.json')
    w=read('weeks.json')
    groups=report['groups']
    models=set(report['summary'])
    assert set(groups)==set(w)=={'1','2'}
    assert models=={'C10','N','Q','T','R','U','F','M','D'}
    assert report['scored']==2733
    old=ROOT.parent/'v40'/'results.json'
    for g in groups:
        assert set(groups[g])==models
        if old.exists():
            assert groups[g]['C10']['matrix']==json.loads(old.read_text())['groups'][g]['C10']['matrix']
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
        assert set(result)==models-{'C10'}
        assert all(abs(result[k]-100*(val[k]-val['C10']))<1.e-10 for k in result)
    print('Verified C10 comparison, four-way predictions, three-class metric and 13 week deletions.')
    if not strict:
        extra=read('diagnostics.json')
        assert set(extra['summary'])=={'minus_N','minus_Q','minus_both','channel_rule','reversed_M'}
        for k,z in extra['summary'].items():
            tables=[extra['groups'][g][k]['matrix'] for g in groups]
            assert total(tables)==z['matrix']
            assert abs(z['mean_ba']-mean(map(recall,tables)))<1.e-12
            for g in groups:
                mat=extra['groups'][g][k]['matrix']
                assert list(map(sum,mat))==groups[g]['C10']['support']
                if k=='channel_rule':
                    ch=extra['channel'][g]
                    assert mat==[[a,0,0,b] for a,b in zip(ch['by_context'],ch['other'])]
        for k,cm in extra['paired_correctness'].items():
            assert sum(map(sum,cm))==2733 and sum(cm[1])==report['summary']['C10']['correct']
            assert cm[0][1]+cm[1][1]==report['summary'][k]['correct']
        from itertools import product
        ds=[groups[g]['F']['ba']-groups[g]['C10']['ba'] for g in ('1','2')]
        vals=[(a*ds[0]+b*ds[1])/2 for a,b in product((-1,1),repeat=2)]
        test=extra['colony_sign_flip']
        assert all(abs(a-b)<1.e-12 for a,b in zip(test['permutations'],vals))
        assert test['two_sided']==sum(abs(x)>=abs(mean(ds))-1e-12 for x in vals)/4
    if check_rows:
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
        if not strict:
            for k in models:
                a=[[0,0],[0,0]]
                for row in data:a[row['C10']==row['truth']][row[k]==row['truth']]+=1
                assert a==extra['paired_correctness'][k]
        if len(sys.argv)>2:
            previous=rows(sys.argv[2])
            assert len(data)==len(previous)
            for x,y in zip(data,previous):
                assert all(x[key]==y[key] for key in ('file','group','week','truth','C10'))
        print('All 2,733 predictions per model match.')
if __name__=='__main__':
    if len(sys.argv)==1:
        verify()
        verify(strict=True)
    else:
        assert len(sys.argv)<=4 and (len(sys.argv)<4 or sys.argv[3]=='no9')
        verify(strict=len(sys.argv)==4,check_rows=True)
