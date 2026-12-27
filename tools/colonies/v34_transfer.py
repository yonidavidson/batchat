"""Hierarchical context classification on held-out resident rosters.

Run from the repository root. Each fit sees one anchor colony and optionally
additional sources. A threshold is selected using only held-out anchor callers.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from design import CONTEXTS
from sleep import ROSTER, CODES, SLEEP, load_groups, read_images, labels, summarize, metrics

# Same-age reciprocal test first, followed by adult transfer checks. First source
# is always the calibration anchor, kept fixed when adding other colonies.
DESIGNS = {
    '17': ((17,), (16, 9, 10)),
    '16': ((16,), (17,)),
    '17-1-2': ((17, 1, 2), (16,)),
    '16-1-2': ((16, 1, 2), (17,)),
    '16-9-10': ((16, 9, 10), (17,)),
    '17-10': ((17, 10), (9,)),
    '17-9': ((17, 9), (10,)),
}
ARMS = ('A', 'D', 'H', 'C', 'R', 'V34')
# A two-sided sweep can reduce excessive sleep predictions as well as recover misses.
GRID = [i / 10 for i in range(-30, 31)]
FEATURES = ('a3', 'a9', 'a10', 'a12', 'sleep', 'h3', 'h9', 'h10',
            'rhythm_sleep', 'r3', 'r9', 'r10')


def validate_design(sources, destinations):
    assert len(set(sources + destinations)) == len(sources) + len(destinations)
    assert sources[0] in (16, 17)
    train = set().union(*(ROSTER[g] for g in sources))
    for dest in destinations:
        assert train.isdisjoint(ROSTER[dest]), (sources, dest)


def anchor_folds(train, anchor):
    # Never calibrate on a summer caller with an unidentified partner.
    # No anchor bat could have participated in the summer chambers.
    for b in sorted(ROSTER[anchor]):
        tr = [i for i, r in enumerate(train) if b not in (r['caller'], r['other'])]
        val = [i for i, r in enumerate(train) if r['caller'] == b and int(r['treatment']) == anchor]
        assert val and {train[i]['code'] for i in tr} == set(CONTEXTS)
        assert not any(train[i]['other'] == 0 and b in ROSTER[int(train[i]['treatment'])] for i in tr)
        yield b, tr, val


def temporal(image):
    """A time-domain control derived only from the 28-band frame sequence.

    These descriptors contain neither recording times nor speaker metadata.
    They summarize changes inside the call, rather than absolute channel means.
    """
    x, active = image
    x = x.astype(float)
    energy = np.log10(np.maximum(1.e-8, (10 ** (6*x)).sum(axis=1)))
    power = 10 ** (6*x[active])
    power /= power.sum(axis=1, keepdims=True)
    centroid = power @ np.arange(28)
    spread = np.sqrt(np.maximum(0, power @ (np.arange(28)**2) - centroid**2))
    entropy = -(power*np.log(power+1.e-12)).sum(axis=1)
    edges = np.diff(np.r_[0, active.astype(int), 0])
    starts, ends = np.flatnonzero(edges > 0), np.flatnonzero(edges < 0)
    n = len(active)
    features = [np.log(n), np.log(active.sum()), active.mean(), len(starts)/n,
                np.log(len(starts)), (ends[-1]-starts[0])/n]
    for v in (ends-starts, starts[1:]-ends[:-1], energy-energy.max(), centroid,
              spread, entropy):
        if not len(v):
            v = np.zeros(1)
        d = np.diff(v)
        features += [v.mean(), v.std(), *np.percentile(v, [10, 50, 90]),
                     np.mean(abs(d)) if len(d) else 0.]
    for lag in (1, 3, 6, 12, 24):
        if n > lag:
            features.extend([np.mean(abs(energy[lag:]-energy[:-lag])),
                             np.mean(active[lag:] != active[:-lag])])
        else:
            features.extend([0., 0.])
    return np.asarray(features)


def fit_heads(latent, combined, timing, y):
    """Only the first len(y) vectors may be used for fitting."""
    n = len(y)
    keep = y != SLEEP
    assert set(y.tolist()) == {0, 1, 2, 3}
    def fit(x, target, reg, mask=None):
        train = x[:n] if mask is None else x[:n][mask]
        target = target if mask is None else target[mask]
        scale = StandardScaler().fit(train)
        model = LogisticRegression(C=reg, class_weight='balanced', max_iter=1500)
        model.fit(scale.transform(train), target)
        return model.decision_function(scale.transform(x[n:]))

    # The v33 baseline and binary control exactly share the encoder.
    a = fit(latent, y, 1.)
    gate = fit(combined, y == SLEEP, .001)
    tri = fit(combined, y, .001, keep)
    # V34 adds within-call timing and spectral trajectories to the same inputs.
    enriched = np.column_stack((combined, timing))
    rg = fit(enriched, y == SLEEP, .001)
    rt = fit(enriched, y, .001, keep)
    scores = np.column_stack((a, gate, tri, rg, rt))
    assert np.isfinite(scores).all()
    return scores


def fit(train, test, y, timing):
    from neural import embed
    assert len(train) == len(y)
    x = [a[g] for a, g in train + test]
    _, latent, combined, windows = embed(x, train, 6)
    return fit_heads(latent, combined, timing, y), windows


def decision(scores, offsets):
    a = scores[:, :4]
    gate, three = scores[:, 4], scores[:, 5:8].argmax(1)
    enriched, alt = scores[:, 8], scores[:, 9:].argmax(1)
    return dict(A=a.argmax(1), D=np.where(gate > 0, SLEEP, a[:, :3].argmax(1)),
                H=np.where(gate > 0, SLEEP, three),
                C=np.where(gate + offsets['C'] > 0, SLEEP, three),
                R=np.where(enriched > 0, SLEEP, alt),
                V34=np.where(enriched + offsets['V34'] > 0, SLEEP, alt))


def choose(y, scores):
    """Lock independent thresholds before evaluating any target.

    Prefer a point meeting the predeclared BA and non-sleep recall floors.
    If none exists, minimize the largest shortfall, breaking ties by BA,
    then sleep recall and then proximity to a neutral threshold.
    """
    a = metrics(y, scores[:, :4].argmax(1))
    chosen, diagnostics = {}, {}
    for key in ['C', 'V34']:
        sweep = []
        for offset in GRID:
            p = decision(scores, {'C': offset, 'V34': offset})[key]
            m = metrics(y, p)
            deficit = max(0., a['ba'] - .02 - m['ba'],
                          *(a['recall'][i] - .05 - m['recall'][i] for i in range(3)))
            sweep.append(dict(offset=offset, ba=m['ba'], recall=m['recall'], deficit=deficit))
        # Among safe candidates reaching the 15 pp gain, maximize BA. Otherwise
        # give priority to sleep recall subject to the same safety constraints.
        safe = [t for t in sweep if t['deficit'] == 0.]
        met = [t for t in safe if t['recall'][3] >= a['recall'][3] + .15]
        if met:
            best = max(met, key=lambda t: (t['ba'], t['recall'][3], -abs(t['offset'])))
        elif safe:
            best = max(safe, key=lambda t: (t['recall'][3], t['ba'], -abs(t['offset'])))
        else:
            best = max(sweep, key=lambda t: (-t['deficit'], t['ba'], t['recall'][3], -abs(t['offset'])))
        chosen[key] = best['offset']
        diagnostics[key] = dict(selected=best, safe=len(safe), meeting=len(met), sweep=sweep)
    return chosen, diagnostics


def save(path, rows, scores, pred):
    with path.open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['file', 'group', 'caller', 'listener', 'context', *ARMS, *FEATURES])
        for i, r in enumerate(rows):
            writer.writerow([r['file'], r['treatment'], r['caller'], r['other'], r['code'],
                             *[CODES[pred[a][i]] for a in ARMS], *scores[i]])


def run(name, root, out):
    sources, destinations = DESIGNS[name]
    validate_design(sources, destinations)
    groups, duplicates = load_groups(root, 17, True)
    train = [r for g in sources for r in groups[g]]
    test = [r for g in destinations for r in groups[g]]
    assert {r['file'] for r in train}.isdisjoint({r['file'] for r in test})
    assert {r['digest'] for r in train}.isdisjoint({r['digest'] for r in test})
    y = labels(train)
    images = read_images(root, train)
    timing = np.stack([temporal(x) for x in images])
    anchor = groups[sources[0]]
    oof = np.full((len(anchor), len(FEATURES)), np.nan)
    splits = []
    for b, tr, val in anchor_folds(train, sources[0]):
        assert np.isnan(oof[val]).all()
        pred, n = fit([images[i] for i in tr], [images[i] for i in val], y[tr], timing[tr+val])
        oof[val] = pred
        splits.append(dict(held=b, fit=len(tr), validation=len(val), windows=n))
    assert np.isfinite(oof).all()
    offsets, grid = choose(labels(anchor), oof)
    print('LOCKED', name, offsets, flush=True)
    out.mkdir(parents=True, exist_ok=True)
    inner = decision(oof, offsets)
    save(out/f'{name}_validation.csv', anchor, oof, inner)
    test_images = read_images(root, test)
    extra = np.stack([temporal(x) for x in test_images])
    scores, n = fit(images, test_images, y, np.vstack((timing, extra)))
    result = dict(sources=sources, training=len(train), train_counts=np.bincount(y).tolist(),
                  windows=n, duplicate_files=duplicates, splits=splits, offsets=offsets,
                  grid=grid, validation=summarize(labels(anchor), inner), tests={})
    start = 0
    for g in destinations:
        rows = groups[g]
        sub = scores[start:start+len(rows)]
        start += len(rows)
        pred = decision(sub, offsets)
        save(out/f'{name}_to_{g}.csv', rows, sub, pred)
        truth = labels(rows)
        stats = summarize(truth, pred)
        speakers = np.array([r['caller'] for r in rows])
        by_bat = {}
        for b in np.unique(speakers):
            mask = speakers == b
            by_bat[int(b)] = summarize(truth[mask], {k: p[mask] for k, p in pred.items()})
        result['tests'][g] = dict(overall=stats, callers=by_bat)
        for k, s in stats.items():
            print('RESULT', name, g, k, round(s['ba']*100, 3),
                  [round(v*100, 2) for v in s['recall']], flush=True)
    assert start == len(test)
    (out/f'{name}.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'four'))
    ap = argparse.ArgumentParser()
    ap.add_argument('design', choices=DESIGNS)
    ap.add_argument('--root', type=Path, default=Path('raw'))
    ap.add_argument('--out', type=Path, default=Path('transfer-results'))
    a = ap.parse_args()
    run(a.design, a.root, a.out)
