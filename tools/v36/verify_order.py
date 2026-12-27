"""Score output from patch_order.py after freezing both pairs."""
import csv, argparse
from pathlib import Path
import numpy as np
from patch_order import PAIRS, LABELS, HEADS, manifest


def score(y,p):
    m=np.bincount(4*y+p,minlength=16).reshape(4,4)
    recalls=[row[i]/sum(row) if sum(row) else None for i,row in enumerate(m)]
    tp=m[3,3]
    fp=m[:3,3].sum()
    return dict(n=len(y),ba=sum(recalls)/4 if None not in recalls else None,
                feeding=recalls[0],protest=recalls[1],perch=recalls[2],sleep=recalls[3],
                sleep_tp=tp,sleep_n=m[3].sum(),sleep_fp=fp,perch_tp=m[2,2],
                sleep_precision=tp/(tp+fp) if tp+fp else None)


def write(path,rows):
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def verify(root,out):
    summary=[]
    by_caller=[]
    for groups in PAIRS.values():
        _,tables=manifest(root,groups)
        for g,table in tables.items():
            y=np.array([LABELS.index(r['context']) for r in table])
            bats=np.array([r['caller'] for r in table])
            v33=np.array([LABELS.index(r['encoder']) for r in table])
            arr=np.load(out/f'order-{g}.npz')
            assert np.array_equal(arr['ids'],[int(r['file']) for r in table])
            for prefix in ('','local_'):
                if prefix+'delta' in arr.files:
                    avg=np.mean([arr[prefix+k] for k in HEADS],axis=0)
                    np.testing.assert_allclose(avg,arr[prefix+'combined'])
            models={'v33':v33}
            for key in arr.files:
                if key=='ids':continue
                np.testing.assert_allclose(arr[key].sum(1),1.)
                models[key]=arr[key].argmax(1)
            for k,p in models.items():
                s=score(y,p)
                summary.append(dict(group=g,head=k,**s))
                for b in np.unique(bats):
                    ix=bats==b
                    by_caller.append(dict(group=g,head=k,caller=b,**score(y[ix],p[ix])))
                if k in ('v33','combined','without_ssl','local_combined'):
                    print(g,k,' '.join('%6.3f'%(100*s[c]) for c in ('ba','feeding','protest','perch','sleep')),
                          s['sleep_tp'],s['sleep_fp'],s['perch_tp'])
    write(out/'summary.csv',summary)
    write(out/'by_caller.csv',by_caller)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',type=Path,default=Path('.'))
    ap.add_argument('--out',type=Path,default=Path('bench36/order'))
    verify(**vars(ap.parse_args()))
