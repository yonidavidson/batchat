"""Pipeline check only. A single seeded permutation is not a significance test."""
import json
import numpy as np
import os
from bench import OUT
from model import ARMS, one_out
from sound import load, extract, kernels, LABELS

rows,bg,read=load()
y=np.array([LABELS.index(r['code']) for r in rows])
shuffled=np.random.default_rng(4267).permutation(y)
x,_=extract(rows,bg,read)
pred,_,_=one_out(kernels(x), shuffled, int(os.getenv('BAT_WORKERS','2')))
result={}
for name,p in zip(ARMS,pred.T):
    m=np.bincount(4*shuffled+p,minlength=16).reshape(4,4)
    result[name]=dict(matrix=m.tolist(),ba=float((m.diagonal()/m.sum(1)).mean()))
print(result)
(OUT/'control.json').write_text(json.dumps(dict(seed=4267,models=result),indent=2)+'\n')
