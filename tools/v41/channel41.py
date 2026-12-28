"""Inspect the first-week channel decision with and without source group 9.
From the repository root, after transfer41 and no9:
    python tools/v41/channel41.py > bench41/no9/channel.json
No behavior labels are read.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np

def report(base, no9):
    with open('bench39/source/FileInfo.csv') as f:
        channel = {int(r['FileID']): int(r['Recording channel'])
                   for r in csv.DictReader(f) if r['Treatment ID'] in ('1','2')}
    result = {}
    for g in (1,2):
        with np.load(f'bench40/target{g}.npz') as data:
            t, ids = data['t'], data['ids']
        n = int(t.searchsorted(t[0]+604800))
        assert n == {1:407,2:213}[g]
        ch = np.array([channel[i] for i in ids[:n]])
        keys = [int(i) for i in np.unique(ch)]
        entry = {'warmup': n, 'counts': {k: int((ch == k).sum()) for k in keys}}
        for label, path in [('filtered9',base),('no9',no9)]:
            with np.load(path / f'probs{g}.npz') as archive:
                np.testing.assert_array_equal(archive['ids'],ids)
                pred = archive['N'][:n,0]
            scores = {k: float(pred[ch==k].mean()) for k in keys}
            entry[label] = {'mean_N_feeding': scores, 'selected': max(keys,key=scores.get)}
        result[g] = entry
    return result

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--base',type=Path,default=Path('bench41'))
    ap.add_argument('--no9',type=Path,default=Path('bench41/no9'))
    a = ap.parse_args()
    print(json.dumps(report(a.base,a.no9), indent=2))
