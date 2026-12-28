"""Standard library checks of the summer results. Optionally supply predictions.csv."""
import csv,json,sys
from pathlib import Path
from statistics import mean
from collections import defaultdict
OUT=Path('data/v39')
if not OUT.is_dir(): OUT=Path(__file__).resolve().parent
CORE=('D','E','offline')
def empty():return [[0 for _ in range(4)] for _ in range(4)]
def combine(matrices):
    return [[sum(m[r][c] for m in matrices) for c in range(4)] for r in range(4)]
def ba(cm):
    return mean(row[j]/sum(row) for j,row in enumerate(cm) if sum(row))

def main():
    r=json.loads((OUT/'results.json').read_text())
    weeks=json.loads((OUT/'weeks.json').read_text())
    groups=r['groups']
    assert set(groups)==set(weeks)=={'1','2'}
    assert sum(z['scored'] for z in groups.values())==r['scored']
    for g,z in groups.items():
        assert z['overlap_files']==z['overlap_roster']==z['overlap_audio']==0
        assert z['total']>z['scored']+z['warmup'] and z['warmup']>0
        for k in (*CORE,*r['source_fits'][g]):
            val=z[k] if k in CORE else r['source_fits'][g][k]
            cm=val['matrix']
            assert len(cm)==4 and all(len(row)==4 and min(row)>=0 for row in cm)
            assert list(map(sum,cm))==z['D']['support']==val['support']
            assert sum(val['support'])==z['scored'] and [i for i,row in enumerate(cm) if not sum(row)]==[2]
            assert abs(ba(cm)-val['ba'])<1e-12 and val['recall'][2] is None
            assert val['sleep_tp']==cm[3][3] and val['sleep_fp']==sum(row[3] for row in cm[:3])
            assert sum(row[j] for j,row in enumerate(cm))==val['correct']
            assert abs(val['accuracy']-val['correct']/z['scored'])<1e-12
            if k in CORE:assert combine([w[k] for w in weeks[g].values()])==cm
    for k in CORE:
        d=r['summary'][k]
        assert abs(mean(ba(v[k]['matrix']) for v in groups.values())-d['mean_ba'])<1.e-12
        assert d['matrix']==combine([v[k]['matrix'] for v in groups.values()])
        assert all(sum(v[k][f] for v in groups.values())==d[f] for f in ('correct','sleep_tp','sleep_fp'))
        print(k,round(100*d['mean_ba'],4),'mean recall (%)',d['sleep_tp'],'hits',d['sleep_fp'],'false alerts')
    assert set(r['leave_one_week_out_delta_pp'])==set(weeks['1'])|set(weeks['2'])
    for w,delta in r['leave_one_week_out_delta_pp'].items():
        vals={k:mean(ba(combine([week[k] for t,week in group.items() if t!=w])) for group in weeks.values()) for k in ('D','E')}
        assert abs(delta-100*(vals['E']-vals['D']))<1.e-10
    print('Verified two colonies, four possible predictions, three observed classes and weekly sensitivity.')
    if len(sys.argv)>1:
        unique=set()
        mats=defaultdict(empty)
        with Path(sys.argv[1]).open() as f:
            for row in csv.DictReader(f):
                assert row['file'] not in unique
                unique.add(row['file'])
                g=row['group']
                y=int(row['truth'])
                assert y in (0,1,3)
                for k in (*CORE,*r['source_fits'][g]):
                    pred=int(row[k])
                    assert pred in range(4)
                    mats[g,k][y][pred]+=1
                    if k in CORE:mats[g,k,row['week']][y][pred]+=1
        assert len(unique)==r['scored']
        for g,z in groups.items():
            for k in (*CORE,*r['source_fits'][g]):
                assert mats[g,k]==(z[k] if k in CORE else r['source_fits'][g][k])['matrix']
            for w,rec in weeks[g].items():
                for k in CORE:assert mats[g,k,w]==rec[k]
        print('Verified every prediction against overall and weekly matrices.')
if __name__=='__main__':main()
