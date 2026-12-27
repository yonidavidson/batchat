"""Verify the aggregate tables in a clean BatChat checkout with Python 3."""
from pathlib import Path
from statistics import mean
from bisect import bisect_left, bisect_right
import json,csv
p=Path('data/v37')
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

def verify():
    report=load('results')
    sr=load('secondary')
    study=load('search-sensitivity')
    screens=['grid','hmm','activity','refine','experts-juvenile','persist-juvenile']
    assert sum(len((p/(n+'.csv')).read_text().splitlines())-1 for n in screens)==study['settings']==3542
    for r in [report,sr['cohorts']]:
        for g in ['16','17']:
            first=None
            for k,m in r[g].items():
                cm=m['matrix']
                assert len(cm)==4 and all(len(row)==4 and min(row)>=0 for row in cm)
                counts=list(map(sum,cm))
                if first is None:first=counts
                assert first==counts
                assert abs(mean(row[i]/sum(row) for i,row in enumerate(cm))-m['ba'])<1e-12
                assert m['sleep_tp']==cm[3][3] and m['sleep_fp']==sum(row[3] for row in cm[:3])
    assert sum(sum(map(sum,report[g]['offline']['matrix'])) for g in ['16','17'])==12096
    assert sum(sum(map(sum,sr['cohorts'][g]['A']['matrix'])) for g in ['16','17'])==14186
    for arm in 'ABCD':
        assert abs(sr['mean_ba'][arm]-mean(sr['cohorts'][g][arm]['ba'] for g in ['16','17']))<1e-12
    with (p/'week_contributions.csv').open() as f:
        series=list(csv.DictReader(f))
    assert [int(r['week']) for r in series]==list(range(21))
    for key in ('weeks1','weeks2'):
        rec=sr[key]
        cur=0
        for j,k in enumerate(sorted(rec,key=lambda k:rec[k]['exact_p'])):
            weekly=[float(r[k]) for r in series]
            length=int(key[-1])
            blocks=[sum(weekly[i:i+length]) for i in range(0,len(weekly),length)]
            assert abs(sum(blocks)-rec[k]['delta_pp'])<1e-10
            assert abs(exact(blocks)-rec[k]['exact_p'])<1e-12
            cur=min(1,max(cur,(4-j)*rec[k]['exact_p']))
            assert abs(cur-rec[k]['holm_4'])<1.e-12
            assert abs(100*(sr['mean_ba'][k[0]]-sr['mean_ba'][k[1]])-rec[k]['delta_pp'])<1.e-9
    print('Verified 3542 settings, matrices, cohort sizes, changes, exact tests and Holm correction.')
if __name__=='__main__':verify()
