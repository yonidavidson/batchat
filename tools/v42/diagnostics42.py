"""Post-score diagnostic comparisons. This step fits no models."""
import csv,json
from pathlib import Path
from itertools import product
from statistics import mean

def read(file):
    with file.open() as f:return list(csv.DictReader(f))

def paired(r,a,b):
    tab=[[0,0],[0,0]]
    for q in r:tab[q[a]==q['truth']][q[b]==q['truth']]+=1
    return tab

def report(test,old,results):
    assert len(test)==len(old)==2733
    for r,s in zip(test,old):
        assert all(r[k]==s[k] for k in ['file','group','week','truth','F','M'])
    diff={}
    for a,b in [('F','S'),('F','J'),('P','J'),('M','L'),('G','L'),('J','H')]:
        delta=[m[b]['ba']-m[a]['ba'] for m in results['groups'].values()]
        signs=[mean(i*j for i,j in zip(d,delta)) for d in product([-1,1],repeat=2)]
        diff[a+'_'+b]={'delta_points':100*mean(delta),'by_colony_points':[100*i for i in delta],
                     'paired':paired(test,a,b),'two_sided_sign_flip':sum(abs(z)>=abs(mean(delta))-1e-12 for z in signs)/4}
    agreement={}
    for cond,name in [(True,'agree'),(False,'disagree')]:
        rows=[r for r,s in zip(test,old) if (s['N']==s['Q'])==cond]
        agreement[name]={'n':len(rows),'F_J':paired(rows,'F','J'),
                         'feed':sum(x['truth']=='0' for x in rows),
                         'feed_F':sum(x['F']==x['truth']=='0' for x in rows),
                         'feed_J':sum(x['J']==x['truth']=='0' for x in rows)}
    return dict(comparisons=diff,network_votes=agreement)

if __name__=='__main__':
    for sub in ('','no9'):
        target=Path('data/v42')/sub
        r=report(read(Path('bench42')/sub/'predictions.csv'),read(Path('bench41')/sub/'predictions.csv'),
                 json.loads((target/'results.json').read_text()))
        (target/'diagnostics.json').write_text(json.dumps(r,indent=2)+'\n')
        print(sub,'N and Q',r['network_votes'])
        for k,v in r['comparisons'].items(): print(k,v['paired'],round(v['delta_points'],3),v['two_sided_sign_flip'])
