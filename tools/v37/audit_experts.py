"""Independently tally all frozen scoring rules from the v37 acoustic screen."""
from pathlib import Path
import argparse,csv
import numpy as np


def metrics(y,v):
    p=v.argmax(1)
    cm=np.bincount(4*y+p,minlength=16).reshape(4,4)
    recalls=cm.diagonal()/cm.sum(1)
    return dict(ba=recalls.mean(),sleep_tp=cm[3,3],sleep_fp=cm[:3,3].sum(),perch_tp=cm[2,2],
                feeding=recalls[0],protest=recalls[1],perch=recalls[2],sleep=recalls[3])


def evaluate(pair,out,stem):
    groups=(16,17) if pair=='juvenile' else (9,10)
    allrows={}
    for g in groups:
        y=np.load(f'bench36/truth{g}.npz')
        with np.load(out/f'{stem}-{g}.npz') as f:
            assert np.array_equal(y['ids'],f['ids'])
            for k in f.files:
                if k=='ids':
                    continue
                assert np.isfinite(f[k]).all() and f[k].shape==(len(y['ids']),4)
                assert np.allclose(f[k].sum(1),1.,atol=1.e-6)
                row=allrows.setdefault(k,{'setting':k})
                for key,val in metrics(y['y'],f[k]).items():
                    row[f'{key}_{g}']=val
    records=list(allrows.values())
    for r in records:
        r['mean_ba']=np.mean([r[f'ba_{g}'] for g in groups])
    records.sort(key=lambda r:-r['mean_ba'])
    with (out/f'{stem}-{pair}.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0].keys()),lineterminator='\n')
        w.writeheader()
        w.writerows(records)
    for r in records[:20]:
        print('%-29s'%r['setting'],round(100*r['mean_ba'],3),
              *[f"{100*r[f'ba_{g}']:.3f} {r[f'sleep_tp_{g}']} {r[f'sleep_fp_{g}']} {r[f'perch_tp_{g}']}" for g in groups])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--pair',choices=['juvenile','adult'],default='juvenile')
    p.add_argument('--out',type=Path,default=Path('bench37'))
    p.add_argument('--stem',default='experts')
    evaluate(**vars(p.parse_args()))
