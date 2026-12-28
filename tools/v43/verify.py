"""Check BatChat v43 aggregates anywhere with Python 3. Private audit adds paired checks."""
import csv,json,math,sys
from itertools import product
from pathlib import Path
from statistics import mean
NAMES='X XR A G S B H D HD SD P U'.split()
def close(a,b):assert math.isclose(a,b,abs_tol=1.e-10),(a,b)
def rate(m,classes=(0,1,3)):return mean(m[i][i]/sum(m[i]) for i in classes)
def total(m):return sum(map(sum,m))
def correct(m):return sum(m[i][i] for i in range(4))
def matrix(rows,k):
    m=[[0]*4 for _ in range(4)]
    for r in rows:
        assert 0<=r[k]<=3 and r['truth'] in [0,1,3]
        m[r['truth']][r[k]]+=1
    return m
def signflip(delta):
    obs=abs(sum(delta))
    return sum(abs(sum(s*x for s,x in zip(signs,delta)))>=obs-1.e-12
               for signs in product([-1,1],repeat=len(delta)))/2**len(delta)

def check(path):
    load=lambda name:json.loads((path/name).read_text())
    d=load('results.json')
    a=load('attention.json')
    router=load('router.json')
    assert router['params']==1765
    assert set(router['counts'])==({'10','16','17'} if path.name=='no9' else {'9','10','16','17'})
    for g,n in [('1',3596),('2',7325),('8',268)]:
        assert a[g]['events']==n==router['targets'][g]['events']
        close(sum(router['targets'][g]['mean']),1.)
        assert len(a[g]['mean_attention_by_lag'])==48
        assert abs(sum(a[g]['mean_attention_by_lag'])-1.)<1.e-6
        for attr in ('attention','share_of_positions'):
            assert abs(sum(v[attr] for v in a[g]['by_age'].values())-1.)<1.e-6
    groups=d['groups']
    summary=d['summary']
    assert set(summary)==set(NAMES)
    for k,item in summary.items():
        mats=[]
        for g in ['1','2','8']:
            r=d['room8'][k] if g=='8' else groups[g][k]
            m=r['matrix']
            assert r['support']==list(map(sum,m)) and len(m)==4
            assert all(len(row)==4 and all(isinstance(i,int) and i>=0 for i in row) for row in m)
            assert correct(m)==r['correct'] and m[3][3]==r['sleep_tp']
            assert sum(row[3] for row in m[:3])==r['sleep_fp']
            close(r['accuracy'],correct(m)/total(m))
            for i,row in enumerate(m):
                if sum(row):close(r['recall'][i],row[i]/sum(row))
                else:assert r['recall'][i] is None
            if g=='8':
                assert r['support']==[65,1,0,121]
                close(rate(m,[0,3]),r['feeding_sleep_mean'])
            else:
                close(rate(m),r['ba'])
                mats.append(m)
        comb=[[sum(m[i][j] for m in mats) for j in range(4)] for i in range(4)]
        assert item['matrix']==comb and list(map(sum,comb))==[928,427,0,1378]
        close(mean(rate(m) for m in mats),item['mean_ba'])
        assert item['correct']==correct(comb)
        assert item['sleep_tp']==comb[3][3] and item['sleep_fp']==sum(row[3] for row in comb[:3])
        for ref,p in [('X',item),('XR',item['vs_refit'])]:
            assert item['correct']-summary[ref]['correct']==p['fixes']-p['losses']
        assert set(item['omit_week_delta'])==set(map(str,range(1,14)))
    for k in ['H','HD','P']:
        delta=[g[k]['ba']-g['X']['ba'] for g in groups.values()]
        print(k,round(100*summary[k]['mean_ba'],3),'two-colony two-sided sign flip',signflip(delta))
    archive=path/'predictions.csv'
    if not archive.is_file():return
    with archive.open() as f:rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
    assert len(rows)==len(set(r['file'] for r in rows))==2920
    summer=[r for r in rows if r['group'] in (1,2)]
    assert len(summer)==2733 and set(r['week'] for r in summer)==set(range(1,14))
    for k,item in summary.items():
        for g in [1,2,8]:
            exp=(groups[str(g)] if g!=8 else d['room8'])[k]['matrix']
            assert matrix([r for r in rows if r['group']==g],k)==exp
        for ref,p in [('X',item),('XR',item['vs_refit'])]:
            assert p['fixes']==sum(r[ref]!=r['truth']==r[k] for r in summer)
            assert p['losses']==sum(r[k]!=r['truth']==r[ref] for r in summer)
        for w,v in item['omit_week_delta'].items():
            res=[]
            for g in [1,2]:
                part=[r for r in summer if r['group']==g and r['week']!=int(w)]
                res.append(rate(matrix(part,k))-rate(matrix(part,'X')))
            close(mean(res),v)
    assert sum(r['X']!=r['XR'] for r in summer)==(56 if path.name=='no9' else 83)
    print('All calls, weekly deletions and paired changes verified.')
    return [(r['file'],r['group'],r['week'],r['truth']) for r in rows]
if __name__=='__main__':
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path('data/v43')
    a=check(path)
    b=check(path/'no9')
    assert a==b
    print('Both training regimes verified.')
