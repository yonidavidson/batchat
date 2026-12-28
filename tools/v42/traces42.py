"""Reproduce anonymous mean activations for the educational example. Pass N or Q."""
import os,sys
from pathlib import Path
here=Path('bench42')
here.mkdir(exist_ok=True,parents=True)
sys.path[:0]=['tools/v41','tools/v42']
from example42 import example
import json,numpy as np,torch
from scipy.special import softmax
cases,probs=example()
p=json.load(open('data/v42/example.json'))['scores']
X={} 
arm=sys.argv[1]
if arm=='Q':
 import sequence41 as q
 ids,digests=set(),set()
 rows=[]
 for g,file in [(9,'bench41/older9.npz'),(10,'bench40/adult10.npz')]:
  d=q.stream(Path(file),ids,digests,g)
  x,h=q.design(d)
  y=torch.tensor(d['y'],dtype=torch.long)
  k=y>=0
  rows.append((x[k],h[k],y[k]))
 model=[q.train([torch.cat(v) for v in zip(*rows)],s) for s in q.SEEDS]
 for g in (1,2):
  d=q.stream(Path('bench40/target%d.npz'%g),ids,digests)
  x,h=q.design(d,{1:407,2:213}[g])
  for group,i in cases:
   if group==g:X[group,i]=(x[i],h[i])
 with torch.inference_mode():
  x,h=[torch.stack(z) for z in zip(*(X[k] for k in cases))]
  preds=torch.stack([m(x,h) for m in model]).mean(0).double().softmax(1).numpy()
  net=model[0]
  prev=net.past(h[:,:,:-2])*h[:,:,-1:]
  history,state=net.gru(torch.cat((prev,h[:,:,-2:]),dim=-1))
  hist=history.mean(0).numpy()
  record=dict(history=hist.tolist(),current=net.current(x).mean(0).numpy().tolist())
if arm=='N':
 import neural41 as n42
 src,*_=n42.source(Path('raw'))
 model=[n42.train(src,s) for s in n42.SEEDS]
 for g in (1,2):
  with np.load('bench40/target%d.npz'%g) as d:
   t=d['t'];b=d['bands'];lens=d['lens'];widths=d['lengths'];ns=d['ns']
   x,z=zip(*(n42.convert(b[i-u:i],lens[j-v:j]) for i,j,u,v in zip(np.cumsum(widths),np.cumsum(ns),widths,ns)))
   x,h=n42.inputs(np.stack(x),np.stack(z),t,{1:407,2:213}[g])
   for group,i in cases:
    if group==g:X[group,i]=(x[i],h[i])
 with torch.inference_mode():
  x,h=[torch.stack(z) for z in zip(*(X[k] for k in cases))]
  preds=torch.stack([m(x,h) for m in model]).mean(0).softmax(1).numpy()
  net=model[0]
  conv=[]
  a=x
  for k,layer in enumerate(net.conv):
   a=layer(a)
   if k in (2,7,12):conv.append(a.mean(0).T.numpy().tolist())
  m=x.mean(0).T.numpy()[:,:28]
  print(x.shape, np.percentile(m,[.1,10,30,50,70,90,100]))
  record=dict(conv=conv,x=m.tolist(),summary=net.dense(h).mean(0).numpy().tolist())
np.testing.assert_allclose(preds,[probs[g][arm][i] for g,i in cases],atol=1e-6,rtol=1e-5)
np.testing.assert_allclose(softmax(np.log(preds).mean(0)),p[arm],atol=1e-6)
(here/(arm+'.json')).write_text(json.dumps(record))
print(arm, {k:[np.shape(x) for x in v] if k=='conv' else np.shape(v) for k,v in record.items()},'validated',softmax(np.log(preds).mean(0)))
