"""Source-only fits in both directions on the two adult recording groups."""
import csv
import json
from pathlib import Path
import numpy as np
from bench import OUT
from model import ARMS, group_out
from sound import extract, load, kernels, LABELS

rows,bg,read=load()
y=np.array([LABELS.index(r['code']) for r in rows])
report={}
for src,dst in [('9','10'),('10','9')]:
    name=f'{src}_to_{dst}'
    train=np.array([i for i,r in enumerate(rows) if r['treatment']==src])
    test=np.array([i for i,r in enumerate(rows) if r['treatment']==dst])
    background=[r for r in bg if r['treatment']==src]
    def ids(pool):
        return {abs(r[k]) for r in pool for k in ('caller','other')}
    assert ids([rows[i] for i in train]+background).isdisjoint(ids([rows[i] for i in test]))
    with (Path('data/colonies')/(name+'.csv')).open() as f:
        ref=list(csv.DictReader(f))
    assert [int(r['file']) for r in ref]==[rows[i]['file'] for i in test]
    assert [int(r['context']) for r in ref]==[rows[i]['code'] for i in test]
    pred={k:np.array([LABELS.index(int(r[k])) for r in ref])
          for k in ('gmm','bands','encoder','combined','mfcc','matched')}
    arr,mix=extract(rows,background,read)
    output,_,_=group_out(kernels(arr),y,train,test)
    for j,key in enumerate(ARMS):
        pred[key]=output[:,j]
    scores={}
    for key,p in pred.items():
        m=np.bincount(4*y[test]+p,minlength=16).reshape(4,4)
        scores[key]=dict(matrix=m.tolist(),ba=float((m.diagonal()/m.sum(1)).mean()))
    print(name,{k:round(m['ba']*100,2) for k,m in scores.items()},flush=True)
    report[name]=dict(train=len(train),test=len(test),background=mix.count,models=scores)
(OUT/'adults.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
