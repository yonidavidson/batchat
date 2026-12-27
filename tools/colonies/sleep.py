"""Controlled sleep-recognition tests on v33. Run from the repository root."""
import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from design import ADULT_FEMALES, CONTEXTS, ROSTERS, participants

# Prat et al. 2017, Table 1. Summer annotations have no listener IDs.
SUMMER = {1: {101, 107, 108, 112, 113, 114, 115, 118},
          2: {102, 109, 110, 111, 116, 119, 120}}
ROSTER = {**SUMMER, **ROSTERS}
MANIFEST = {16: '17_to_16', 17: '16_to_17', 9: '10_to_9', 10: '9_to_10'}
CODES = np.array(CONTEXTS)
SLEEP = CONTEXTS.index(12)
OFFSETS = tuple(k / 10 for k in range(31))
BA_LIMIT = 0.02
GOAL = 0.15
ARMS = ('A', 'B', 'C', 'D', 'E', 'F')
DATA = Path('data/colonies')


def targets(source, extra):
    # Groups 9 and 10 overlap with 16. They are never scored from source 16.
    result = [33 - source]
    if extra:
        result.extend([1, 2])
        if source == 17:
            result.extend([9, 10])
    assert all(ROSTER[source].isdisjoint(ROSTER[t]) for t in result)
    return result


def load_groups(root, source, extra):
    """Match the frozen juvenile manifests exactly. Never train on the summer data."""
    groups = {g: [] for g in [source, *targets(source, extra)]}
    volumes = list(range(210, 222))
    if extra:
        volumes.extend(range(101, 107))
        if source == 17:
            volumes.extend(range(201, 210))
    digests, ids, duplicates = set(), set(), []
    for v in volumes:
        path = root / f'files{v}' / 'rows.json'
        for r in json.loads(path.read_text()):
            group = int(r['treatment'])
            if group not in groups or r['caller'] <= 0:
                continue
            if group in SUMMER:
                assert r['other'] == 0 and r['caller'] in ROSTER[group]
            elif r['other'] <= 0 or not participants([r]) <= ROSTER[group]:
                continue
            if group in (9, 10) and r['caller'] not in ADULT_FEMALES:
                continue
            assert r['caller'] != r['other'] and r['vol'] == v and r['code'] in CONTEXTS
            if r['digest'] in digests:
                duplicates.append(r['file'])
                continue
            assert r['file'] not in ids
            digests.add(r['digest'])
            ids.add(r['file'])
            groups[group].append(r)
    for g, rows in groups.items():
        rows.sort(key=lambda r: (r['vol'], r['file']))
        assert rows and (participants(rows) - {0}) <= ROSTER[g]
        if g in MANIFEST:
            with (DATA / (MANIFEST[g] + '.csv')).open() as f:
                expected = [(int(r['file']), int(r['volume']), r['date'], int(r['caller']),
                             int(r['listener']), int(r['context'])) for r in csv.DictReader(f)]
            observed = [(r['file'], r['vol'], r['day'], r['caller'], r['other'], r['code'])
                        for r in rows]
            assert observed == expected, f'Files, order or metadata changed in group {g}'
    return groups, duplicates


def read_images(root, rows):
    arrays = {v: np.memmap(root / f'files{v}' / 'bands.f32', dtype='<f4',
                           mode='r').reshape(-1, 29) for v in {r['vol'] for r in rows}}
    result = []
    for r in rows:
        a = arrays[r['vol']][r['pos']:r['pos'] + r['n']]
        assert len(a) == r['n'] and (a[:, 28] > 0).any()
        result.append((a[:, :28], a[:, 28] > 0))
    return result


def folds(rows):
    """An inner test caller is excluded from training in both roles, including pretraining."""
    for bat in sorted({r['caller'] for r in rows}):
        tr = [i for i, r in enumerate(rows) if bat not in (r['caller'], r['other'])]
        val = [i for i, r in enumerate(rows) if r['caller'] == bat]
        assert {rows[i]['code'] for i in tr} == set(CONTEXTS)
        assert bat not in participants([rows[i] for i in tr])
        yield bat, tr, val


def soft_weights(y):
    counts = np.bincount(y, minlength=4)
    assert np.all(counts > 0)
    w = 1 / np.sqrt(counts)
    # Keep total sample weight, and hence the effective regularization scale, fixed.
    w = w / np.average(w, weights=counts)
    return dict(enumerate(w))


def center_channels(latent, channels, n):
    # Estimate channel shifts on the source only. The mean for a new channel
    # falls back to the pooled source mean, yielding no shift for that channel.
    x = latent.copy()
    center = latent[:n].mean(0)
    channels = np.asarray(channels)
    for c in np.unique(channels[:n]):
        correction = latent[:n][channels[:n] == c].mean(0) - center
        x[channels == c] -= correction
    return x


def fit_heads(latent, combined, y, channels=None):
    """The first len(y) rows are the sole fit set. Other rows have no labels here."""
    def logits(x, target, c, weights):
        scaler = StandardScaler().fit(x[:len(y)])
        head = LogisticRegression(C=c, class_weight=weights, max_iter=1500)
        head.fit(scaler.transform(x[:len(y)]), target)
        return head.decision_function(scaler.transform(x[len(y):]))

    a = logits(latent, y, 1., 'balanced')
    b = logits(latent, y, 1., soft_weights(y))
    d = logits(combined, y == SLEEP, .001, 'balanced')
    assert np.isfinite(a).all() and np.isfinite(b).all() and np.isfinite(d).all()
    if channels is None:
        return a, b, d
    f = logits(center_channels(latent, channels, len(y)), y, 1., 'balanced')
    assert np.isfinite(f).all()
    return a, b, d, f


def encode(train, test, y, channels=None):
    # Same neural.embed as v33. The supervised and unsupervised fit use the same source.
    from neural import embed
    assert len(y) == len(train)
    inputs = [x[gate] for x, gate in train + test]
    raw, latent, combined, windows = embed(inputs, train, 6)
    if channels is None:
        return fit_heads(latent, combined, y), windows
    scores = fit_heads(latent, combined, y, channels)
    # Direct comparison to the untouched v33 probe on these exact features.
    from neural import probe
    tr = np.arange(len(y))
    te = np.arange(len(y), len(inputs))
    a_check = probe(latent, y, tr, te, 1.)
    assert np.array_equal(a_check, scores[0].argmax(1))
    return scores, windows, {'encoder': a_check, 'bands': probe(raw, y, tr, te, .1),
                             'combined': probe(combined, y, tr, te, .001)}



def offset_predictions(a, delta):
    scores = a.copy()
    scores[:, SLEEP] += delta
    return scores.argmax(1)


def decisions(scores, delta, conservative):
    a, b, d, f = scores
    return {'A': a.argmax(1), 'B': b.argmax(1), 'C': offset_predictions(a, delta),
            'D': np.where(d > 0, SLEEP, a[:, :SLEEP].argmax(1)),
            'E': offset_predictions(a, conservative), 'F': f.argmax(1)}


def metrics(y, p):
    """Retain all four output columns. Never assign zero recall to an absent class."""
    assert len(y) == len(p) > 0
    mat = np.bincount(4*y + p, minlength=16).reshape(4, 4)
    n = mat.sum(1)
    recall = [float(row[i] / n[i]) if n[i] else None for i, row in enumerate(mat)]
    mean = float(np.mean([v for v in recall if v is not None]))
    tp, n_pred = int(mat[SLEEP, SLEEP]), int(mat[:, SLEEP].sum())
    return dict(n=len(y), matrix=mat.tolist(), recall=recall, ba=mean if n.all() else None,
                observed_macro=mean, correct=int(mat.trace()), sleep_tp=tp,
                sleep_n=int(n[SLEEP]), sleep_predicted=n_pred,
                sleep_precision=tp/n_pred if n_pred else None)


def choose_offset(y, a):
    """Lock a logit offset using only pooled out-of-fold predictions from the source."""
    trials = []
    for delta in OFFSETS:
        s = metrics(y, offset_predictions(a, delta))
        assert s['ba'] is not None
        trials.append(dict(delta=delta, ba=s['ba'], sleep_recall=s['recall'][SLEEP]))
    safe = [t for t in trials if t['ba'] >= trials[0]['ba'] - BA_LIMIT]
    best = max(safe, key=lambda t: (t['sleep_recall'], t['ba'], -t['delta']))
    return best['delta'], trials


def minimal_offset(grid):
    # Exploratory control after seeing the primary C trade-off. Choose before
    # scoring any extra groups, using only the original source validation grid.
    for t in grid:
        if (t['ba'] >= grid[0]['ba'] - BA_LIMIT and
                t['sleep_recall'] >= grid[0]['sleep_recall'] + GOAL):
            return t['delta']
    return 0.


def calibrate(rows, images, y, encode_fn=encode):
    """No target features, predictions or labels enter model selection."""
    result = np.full((len(y), 4), np.nan)
    splits = []
    for bat, tr, val in folds(rows):
        (a, _, _), windows = encode_fn([images[i] for i in tr], [images[i] for i in val], y[tr])
        assert np.isnan(result[val]).all()
        result[val] = a
        splits.append(dict(held_out=bat, train=len(tr), test=len(val), windows=windows,
                           train_counts=np.bincount(y[tr], minlength=4).tolist()))
    assert np.isfinite(result).all()
    delta, grid = choose_offset(y, result)
    return delta, result, dict(folds=splits, grid=grid, delta=delta, conservative=minimal_offset(grid))


def labels(rows):
    return np.array([CONTEXTS.index(r['code']) for r in rows])


def summarize(y, pred):
    z = {k: metrics(y, p) for k, p in pred.items()}
    baseline = z['A']
    for k, x in z.items():
        sleep = y == SLEEP
        x['rescued'] = int(np.sum(sleep & (pred[k] == SLEEP) & (pred['A'] != SLEEP)))
        x['lost'] = int(np.sum(sleep & (pred[k] != SLEEP) & (pred['A'] == SLEEP)))
        x['ba_delta'] = x['ba'] - baseline['ba'] if x['ba'] is not None else None
        x['sleep_delta'] = (x['recall'][SLEEP] - baseline['recall'][SLEEP]
                            if x['sleep_n'] else None)
        x['meets_goal'] = (bool(x['sleep_delta'] >= GOAL and x['ba_delta'] >= -BA_LIMIT)
                           if x['ba'] is not None else None)
    return z


def write_predictions(out, rows, scores, pred):
    a, b, d, channel = scores
    with out.open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['file', 'volume', 'date', 'channel', 'caller', 'listener', 'context',
                    *ARMS, *[f'{arm}_logit_{c}' for arm in ('A', 'B', 'F') for c in CONTEXTS],
                    'D_sleep_logit'])
        for i, r in enumerate(rows):
            w.writerow([r['file'], r['vol'], r['day'], r['channel'], r['caller'], r['other'],
                        r['code'], *[CODES[pred[k][i]] for k in ARMS], *a[i], *b[i], *channel[i], d[i]])


def experiment(root, out, source, extra):
    other = 33 - source
    groups, duplicates = load_groups(root, source, extra)
    train = groups[source]
    y = labels(train)
    train_x = read_images(root, train)
    delta, oof, tuning = calibrate(train, train_x, y)
    with (out / f'{source}_validation.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['file', 'caller', 'context', *[f'logit_{c}' for c in CONTEXTS]])
        for r, logits in zip(train, oof, strict=True):
            w.writerow([r['file'], r['caller'], r['code'], *logits])
    print('LOCKED', source, delta, 'source BA', tuning['grid'][0], flush=True)
    test_groups = targets(source, extra)
    test = [r for g in test_groups for r in groups[g]]
    assert participants(train).isdisjoint(participants(test))
    assert {r['digest'] for r in train}.isdisjoint({r['digest'] for r in test})
    channels = [r['channel'] for r in train + test]
    scores, n, replay = encode(train_x, read_images(root, test), y, channels)
    result = dict(source=source, train_n=len(train), windows=n, tuning=tuning,
                  duplicates=duplicates, tests={})
    offset = 0
    for g in test_groups:
        rows = groups[g]
        scores_g = tuple(s[offset:offset+len(rows)] for s in scores)
        offset += len(rows)
        pred = decisions(scores_g, delta, tuning['conservative'])
        name = f'{source}_to_{g}'
        if g == other:
            with (DATA / (name + '.csv')).open() as f:
                archived = list(csv.DictReader(f))
            result['archive_diff'] = {
                k: int(np.sum(CODES[values[:len(rows)]] != [int(r[k]) for r in archived]))
                for k, values in replay.items()}
            result['baseline_disagreements'] = result['archive_diff']['encoder']
            print('V33 CHECK', name, result['archive_diff'], 'different predictions')
        write_predictions(out / (name + '.csv'), rows, scores_g, pred)
        truth = labels(rows)
        stats = summarize(truth, pred)
        details = dict(overall=stats)
        for key in ('caller', 'channel'):
            values = np.array([r[key] for r in rows])
            details[key] = {}
            for v in np.unique(values):
                mask = values == v
                details[key][str(v)] = summarize(truth[mask], {k: p[mask] for k, p in pred.items()})
        result['tests'][g] = details
        for k, s in stats.items():
            print('RESULT', name, k, json.dumps(s))
    assert offset == len(test)
    (out / f'{source}.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'four'))
    ap = argparse.ArgumentParser()
    ap.add_argument('source', type=int, choices=(16, 17))
    ap.add_argument('--extra', action='store_true')
    ap.add_argument('--root', type=Path, default=Path('raw'))
    ap.add_argument('--out', type=Path, default=Path('sleep-results'))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    experiment(args.root, args.out, args.source, args.extra)
