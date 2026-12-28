"""Verify the aggregate tables in a clean BatChat checkout with Python 3."""
from pathlib import Path
from statistics import mean
from bisect import bisect_left, bisect_right
import json,csv
p=Path('data/v38')
def load(key):
    return json.loads((p/(key+'.json')).read_text())
def exact(values):
    # Two half-lists let us count all 2^21 assignments without a large array.
    def permutations(xs):
        sums=[0.]
        for x in xs:
            sums=[a+b for a in sums for b in (x,-x)]
        return sorted(sums)
    n=len(values)//2
    a,b=permutations(values[:n]),permutations(values[n:])
    bound=abs(sum(values))-1e-11
    if bound<=0:return 1.
    count=sum(bisect_right(b,-bound-x)+len(b)-bisect_left(b,bound-x) for x in a)
    return count/(len(a)*len(b))

def rows(name):
    with (p / (name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def validate(groups, size):
    counts={}
    for g in ('16','17'):
        for k,m in groups[g].items():
            cm=m['matrix']
            assert len(cm)==4 and all(len(row)==4 and min(row)>=0 for row in cm)
            totals=list(map(sum,cm))
            assert counts.setdefault(g,totals)==totals
            recall=[row[i]/totals[i] for i,row in enumerate(cm)]
            assert recall==m['recall'] and abs(mean(recall)-m['ba'])<1e-12
            assert m['correct']==sum(row[i] for i,row in enumerate(cm))
            assert m['sleep_tp']==cm[3][3] and m['sleep_fp']==sum(row[3] for row in cm[:3])
    assert sum(map(sum,counts.values()))==size
    return counts

def verify():
    report=load('comparison')
    groups=report['groups']
    validate(groups,14186)
    assert validate(load('short'),13996)==validate(load('online'),13996)
    prev=json.loads((p.parent/'v37'/'secondary.json').read_text())
    for g in groups:
        assert prev['cohorts'][g]['D']['matrix']==groups[g]['D']['matrix']
    for k,t in report['summary'].items():
        parts=[group[k] for group in groups.values()]
        assert abs(t['mean_ba']-mean(m['ba'] for m in parts))<1e-12
        assert all(t[f]==sum(m[f] for m in parts) for f in ['sleep_tp','sleep_fp'])
        assert t['feed_sleep']==sum(m['matrix'][0][3] for m in parts)
    series=rows('weeks')
    assert [int(r['week']) for r in series]==list(range(21))
    for length in (1,2):
        tests=report['weeks'+str(length)]
        assert set(tests)=={'S','E'}
        adjusted=0
        for j,k in enumerate(sorted(tests,key=lambda k:tests[k]['exact_p'])):
            t=tests[k]
            weekly=[float(r[k]) for r in series]
            blocks=[sum(weekly[i:i+length]) for i in range(0,len(weekly),length)]
            assert len(blocks)==t['blocks'] and sum(x>0 for x in blocks)==t['positive']
            delta=100*(report['summary'][k]['mean_ba']-report['summary']['D']['mean_ba'])
            assert abs(delta-t['delta_pp'])<1e-10 and abs(sum(blocks)-delta)<1e-10
            raw=exact(blocks)
            adjusted=min(1,max(adjusted,(2-j)*raw))
            assert abs(raw-t['exact_p'])<1e-12 and abs(adjusted-t['holm2'])<1e-12
            print(length,'week blocks',k,'vs D',round(delta,4),'pp, Holm p',adjusted)

    ref=json.loads((p.parent/'v37'/'results.json').read_text())
    grids=rows('development'),rows('symmetric')
    assert [len(x) for x in grids]==[2304,1296]
    records=sum(grids,[])
    assert len({r['setting'] for r in records})==3600
    def allowed(r):
        for g in groups:
            v=ref[g]['offline']
            if float(r['ba'+g])<=100*v['ba'] or int(r['tp'+g])<v['sleep_tp'] or int(r['fp'+g])>v['sleep_fp']:
                return False
        return True
    for r in records:
        vals=[]
        for g in groups:
            totals=map(sum,ref[g]['offline']['matrix'])
            vals.append(25*sum(int(r[f+g])/n for f,n in zip(['feed','protest','perch','tp'],totals)))
            assert abs(vals[-1]-float(r['ba'+g]))<1e-10
        assert abs(mean(vals)-float(r['mean']))<1e-10
    choice=max(filter(allowed,records),key=lambda r:float(r['mean']))
    peak=max(records,key=lambda r:float(r['ba16']))
    assert choice['setting']=='sound_0.75_split_0.45_mean_0.2_raw'
    assert peak['setting']=='sound_0.55_sym_0.45_f_0_raw'
    for r in (choice,peak):
        print(r['setting'],r['ba16'],r['ba17'])
    print('Verified all matrices, 3,600 development settings, paired tests and selection.')

if __name__=='__main__':
    verify()
