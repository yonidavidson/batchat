"""Generate the public BatChat v46 counts with Python 3 and NumPy.

    python3 aggregate46.py /path/to/extracted/lab46 > v46.json

Only the research team needs the private row-level inputs. No per-call data
is emitted. Matrix rows are labels and columns are decisions at full coverage.
Cuts use the largest of all four output scores. The planned comparison
included 0.70, 0.80, 0.90 and 0.95. Other positive cuts are exploratory.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np


CUTS = [0, .5, .6, .7, .75, .8, .85, .9, .95, .99]
CLASSES = ['feeding', 'protest', 'threat', 'sleep']


def read_group(root, mode, group):
    with (root / 'labels.csv').open(newline='') as stream:
        labels = [(int(r['file']), int(r['truth'])) for r in csv.DictReader(stream)
                  if int(r['group']) == group]
    keys, truth = np.array(labels).T
    assert len(set(keys)) == len(keys) == {1: 760, 2: 1973}[group]
    assert set(truth) == {0, 1, 3}
    with np.load(root / mode / f'all{group}.npz', allow_pickle=False) as data:
        ids = data['ids']
        assert np.unique(ids).size == ids.size
        sort = ids.argsort()
        idx = sort[np.searchsorted(ids, keys, sorter=sort)]
        np.testing.assert_array_equal(ids[idx], keys)
        assert idx.min() >= {1: 407, 2: 213}[group]
        scores, old = data['T2'][idx], data['H2'][idx]
        for array in (scores, old):
            assert array.shape == (len(keys), 4)
            assert np.isfinite(array).all() and (array >= 0).all()
            np.testing.assert_allclose(array.sum(axis=1), 1, atol=1e-7)
        np.testing.assert_allclose(scores[:, 2], old[:, 2], atol=1e-7)
    return truth, scores.argmax(1), scores.max(1), old.argmax(1)


def summarize(groups):
    truth, pred, score, old = (np.concatenate(xs) for xs in zip(*groups))
    cm = np.zeros((4, 4), dtype=int)
    np.add.at(cm, (truth, pred), 1)
    hits = truth == pred
    before = truth == old
    out = dict(total=len(truth), answered=[], correct=[], balanced=[], acceptedClasses=[],
               matrix=cm.tolist(), fixed=int((hits & ~before).sum()),
               lost=int((~hits & before).sum()))
    for cut in CUTS:
        mask = score >= cut
        out['answered'].append(int(mask.sum()))
        out['correct'].append(int(hits[mask].sum()))
        out['acceptedClasses'].append(np.bincount(truth[mask], minlength=4).tolist())
        # Equal weight per observed class within each group and per group.
        recalls = []
        for y, p, s, _ in groups:
            for cls in (0, 1, 3):
                rows = (y == cls) & (s >= cut)
                if rows.any():
                    recalls.append((p[rows] == cls).mean())
        value = float(np.mean(recalls)) if len(recalls) == 3 * len(groups) else None
        out['balanced'].append(value)
    return out


def aggregate(root):
    report = dict(cuts=CUTS, classes=CLASSES)
    for mode in ('target', 'no9'):
        g1, g2 = [read_group(root, mode, g) for g in (1, 2)]
        report[mode] = dict(all=summarize([g1, g2]), g1=summarize([g1]), g2=summarize([g2]))
    return report


if __name__ == '__main__':
    print(json.dumps(aggregate(Path(sys.argv[1])), separators=(',', ':'), allow_nan=False))
