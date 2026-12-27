"""Post-hoc diagnostics for the new-call result with the same fusion head."""
import csv
import json
import os
import numpy as np
from bench import OUT, summarize
from model import one_out
from sound import load, extract, kernels, LABELS

rows,bg,read=load()
y=np.array([LABELS.index(r['code']) for r in rows])
callers=np.array([r['caller'] for r in rows])
with (OUT/'call.csv').open() as fh:
    ref=list(csv.DictReader(fh))
assert [int(r['file']) for r in ref]==[r['file'] for r in rows]
pred={name:np.array([LABELS.index(int(r[name])) for r in ref]) for name in ['gmm','fusion']}
arr,_=extract(rows,bg,read)
views=kernels(arr)
for name,keys in [
    ('spectrum_only',['spectrum']),
    ('timing_only',['timing']),
    ('five_views',['spectrum','motion','contour','shape','timing']),
]:
    out,_,_=one_out({k:views[k] for k in keys},y,int(os.getenv('BAT_WORKERS','2')))
    pred[name]=out[:,-1]
    print(name,summarize(y,{name:pred[name]},callers)['models'][name]['ba'],flush=True)
report=summarize(y,pred,callers)
(OUT/'ablation.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
