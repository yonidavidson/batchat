"""Build BatChat's paired cohorts using the v33 unnormalized 64-MFCC frame cache.

From the repository root, run python tools/v37/extract.py to process raw/files210
through raw/files221. For distributed runs use --volume N on each shard and
--merge after collecting the shards under --parts. No classifier runs here.
"""
from argparse import ArgumentParser
from datetime import datetime
import json
from pathlib import Path
import numpy as np

VOLUMES = range(210, 222)
CLASSES = (3, 9, 10, 12)
ROSTERS = {16: {208, 211, 216, 221, 231}, 17: {207, 210, 215, 220, 230}}
ORIGIN = datetime(2012, 12, 18)
WIDTH = dict(mfcc=160, motion=144, rhythm=10, shape=64)
EXPECTED = {(16, True): [311, 132, 25, 4259], (17, True): [291, 525, 50, 6503],
            (16, False): [1266, 122, 74, 5689], (17, False): [1519, 131, 89, 5296]}


def describe(x, lens):
    """Summaries in original coefficient units, never differencing across syllables."""
    x = np.asarray(x[:, :32], dtype=np.float64)
    n = np.asarray(lens, dtype=np.int64)
    assert n.size and n.min() > 0 and n.sum() == len(x)
    mfcc = np.concatenate((x.mean(0), x.std(0), *np.quantile(x, [.1, .5, .9], axis=0)))
    # No valid within-syllable pair at a given lag means zero change features.
    part = np.repeat(np.arange(n.size), n)
    motion = np.zeros((3, 2, 24))
    for j, k in enumerate((1, 8, 32)):
        valid = part[k:] == part[:-k]
        if valid.any():
            delta = (x[k:, :24] - x[:-k, :24])[valid]
            motion[j] = np.abs(delta).mean(0), delta.std(0)
    # Syllable count, frame count, then summaries of syllable lengths in frames.
    rhythm = np.log1p([n.size, len(x), n.mean(), n.std(), n.min(), n.max(),
                       *np.quantile(n, [.1, .25, .5, .9])])
    thirds = np.array_split(x[:, :16], 3)
    shape = np.concatenate([z.mean(0) if len(z) else x[-1, :16] for z in thirds] +
                           [x[-1, :16] - x[0, :16]])
    return mfcc, motion.ravel(), rhythm, shape


def extract(raw, vol):
    root = raw / f'files{vol}'
    rows = [r for r in json.loads((root / 'rows.json').read_text())
            if int(r['treatment']) in ROSTERS and r['code'] in CLASSES and
            r['caller'] * r['other'] > 0 and abs(r['caller']) != abs(r['other'])]
    data = {k: np.empty((len(rows), d), np.float32) for k, d in WIDTH.items()}
    data.update({k: np.empty(len(rows), dtype=d) for k, d in
                 dict(ids='i8', g='i4', y='i4', t='i8', known=bool, digest='S64').items()})
    frames = np.memmap(root / 'mfcc.f32', dtype='<f4', mode='r').reshape(-1, 64)
    for i, r in enumerate(rows):
        g = int(r['treatment'])
        assert r['vol'] == vol and {abs(r['caller']), abs(r['other'])} <= ROSTERS[g]
        assert len(r['digest']) == 64
        time = datetime.strptime(r['day'] + r['time'], '%y%m%d%H%M%S')
        data['ids'][i], data['digest'][i] = r['file'], r['digest']
        data['g'][i], data['known'][i] = g, r['caller'] > 0
        data['y'][i] = CLASSES.index(r['code'])
        data['t'][i] = int((time - ORIGIN).total_seconds())
        start = r['offset']
        block = frames[start:start + sum(r['lens'])]
        for key, values in zip(WIDTH, describe(block, r['lens'])):
            data[key][i] = values
    print(f'Volume {vol} yielded {len(rows)} calls', flush=True)
    return data


def merge(shards):
    data = {k: np.concatenate([d[k] for d in shards]) for k in shards[0]}
    # Retain the first copy, favoring an unambiguous annotation if needed.
    first = np.argsort(~data['known'], kind='stable')
    unique = first[np.unique(data.pop('digest')[first], return_index=True)[1]]
    order = np.lexsort(tuple(data[k][unique] for k in ('ids', 't', 'known', 'g')))
    data = {k: v[unique[order]] for k, v in data.items()}
    assert len(np.unique(data['ids'])) == len(data['ids']) == 26282
    assert data['t'].min() >= 0
    for k in WIDTH:
        assert np.isfinite(data[k]).all()
    for (g, known), counts in EXPECTED.items():
        mask = (data['g'] == g) & (data['known'] == known)
        assert np.bincount(data['y'][mask], minlength=4).tolist() == counts
        assert np.all(np.diff(data['t'][mask]) >= 0)
    return data


def main():
    p = ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--volume', type=int, choices=VOLUMES)
    mode.add_argument('--merge', action='store_true')
    p.add_argument('--raw', type=Path, default=Path('raw'))
    p.add_argument('--parts', type=Path, default=Path('audit37'))
    p.add_argument('--output', type=Path, default=Path('audit37/cohort.npz'))
    a = p.parse_args()
    def path(v):
        return a.parts / f'cohort-{v}.npz'
    if a.volume:
        a.parts.mkdir(exist_ok=True, parents=True)
        np.savez(path(a.volume), **extract(a.raw, a.volume))
        return
    shards = []
    for v in VOLUMES:
        if a.merge:
            with np.load(path(v), allow_pickle=False) as z:
                shards.append(dict(z))
        else:
            shards.append(extract(a.raw, v))
    data = merge(shards)
    a.output.parent.mkdir(exist_ok=True, parents=True)
    np.savez(a.output, **data)
    print(a.output, {k: v.shape for k, v in data.items()})


if __name__ == '__main__':
    main()
