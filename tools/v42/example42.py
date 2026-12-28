"""Reproduce the deliberately selected 16-call educational example."""
import json,csv
import numpy as np
from scipy.special import softmax
from pathlib import Path

def example():
    with open('bench41/predictions.csv') as f:
        rows=[r for r in csv.DictReader(f) if r['truth']=='0' and r['C10']!='0' and r['N']=='0'
              and r['Q']!='0' and r['U']=='2' and r['F']=='0']
    assert len(rows)==16
    data={g:dict(np.load(f'bench41/probs{g}.npz')) for g in (1,2)}
    pos={v:(g,i) for g in (1,2) for i,v in enumerate(data[g]['ids'])}
    return [pos[int(r['file'])] for r in rows],data

def main():
    ids,data=example()
    score={k:softmax(np.log([data[g][k][i] for g,i in ids]).mean(0))
           for k in ['N','Q','T','C10','R','U','F']}
    w=dict(C10=2,N=2,Q=2,R=2,T=1)
    z=sum(v*np.log(score[k]) for k,v in w.items())/sum(w.values())
    np.testing.assert_allclose(softmax(z),score['U'])
    np.testing.assert_allclose(softmax(z+np.log([1.6,1.,.75,1.])),score['F'])
    record=dict(n=len(ids),truth='feeding',aggregation='normalized geometric means',
        order=['feeding','protest','display','sleep'],weights=w,scores={k:a.tolist() for k,a in score.items()})
    Path('data/v42').mkdir(exist_ok=True,parents=True)
    Path('data/v42/example.json').write_text(json.dumps(record,indent=2)+'\n')
if __name__=='__main__':main()
