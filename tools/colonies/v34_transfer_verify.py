"""Recount v34 predictions and independently check the calibration sweep. Python stdlib only."""
import csv
import json
import math
from pathlib import Path
import sys

LABELS = ('3', '9', '10', '12')
ARMS = ('A', 'D', 'H', 'C', 'R', 'V34')
SPLITS = {'17': [16, 9, 10], '16': [17], '17-1-2': [16], '16-1-2': [17],
          '16-9-10': [17], '17-10': [9], '17-9': [10]}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def matrix(rows, arm):
    m = [[0]*4 for _ in range(4)]
    for r in rows:
        m[LABELS.index(r['context'])][LABELS.index(r[arm])] += 1
    return m


def ba4(recalls):
    # Match NumPy's 4-element sum, even on Python with compensated sum().
    a, b, c, d = recalls
    return (a + b + c + d)/4


def recount(rows, stats):
    for k in ARMS:
        m = matrix(rows, k)
        s = stats[k]
        assert m == s['matrix'] and len(rows) == s['n']
        recalls = [v[i] / sum(v) if sum(v) else None for i, v in enumerate(m)]
        assert s['recall'] == recalls
        assert sum(m[-1]) == s['sleep_n'] and m[-1][-1] == s['sleep_tp']
        pp = sum(v[-1] for v in m)
        assert s['sleep_precision'] == (m[-1][-1]/pp if pp else None)
        assert s['ba'] == (ba4(recalls) if None not in recalls else None)
        assert s['rescued'] == sum(r['context'] == r[k] == '12' != r['A'] for r in rows)
        assert s['lost'] == sum(r['context'] == r['A'] == '12' != r[k] for r in rows)
        if s['ba'] is not None:
            assert s['ba_delta'] == s['ba'] - stats['A']['ba']
            assert s['sleep_delta'] == recalls[-1] - stats['A']['recall'][-1]
            assert s['meets_goal'] == (s['sleep_delta'] >= .15 and s['ba_delta'] >= -.02)


def verify_rows(rows, reference, stats, offsets):
    for r, old in zip(rows, reference, strict=True):
        for col in ['file', 'caller', 'listener', 'context']:
            assert r[col] == old[col]
        def argmax(prefix, n):
            values = [float(r[prefix+c]) for c in LABELS[:n]]
            assert all(math.isfinite(s) for s in values)
            return LABELS[values.index(max(values))]
        assert r['A'] == argmax('a', 4)
        for k, col, head in [('D', 'sleep', 'a'), ('H', 'sleep', 'h'), ('C', 'sleep', 'h'),
                             ('R', 'rhythm_sleep', 'r'), ('V34', 'rhythm_sleep', 'r')]:
            assert math.isfinite(float(r[col]))
            decision = '12' if float(r[col])+offsets.get(k, 0.) > 0 else argmax(head, 3)
            assert r[k] == decision
    recount(rows, stats)


def threshold(rows, info, arm):
    a = info['validation']['A']
    field, prefix = ('sleep', 'h') if arm == 'C' else ('rhythm_sleep', 'r')
    groups = [[(float(r[field]), max(LABELS[:3], key=lambda k: float(r[prefix+k])))
               for r in rows if r['context'] == code] for code in LABELS]
    sweep = info['grid'][arm]['sweep']
    assert len(sweep) == 61
    for i, t in enumerate(sweep):
        d = (i-30)/10
        recalls = [sum(('12' if logit+d > 0 else pred) == y for logit, pred in group)/len(group)
                   for y, group in zip(LABELS, groups)]
        deficit = max([0., a['ba']-.02-ba4(recalls)] +
                      [a['recall'][j]-.05-recalls[j] for j in range(3)])
        assert t['recall'] == recalls and t['offset'] == d and t['ba'] == ba4(recalls)
        assert deficit == t['deficit']
    safe = [t for t in sweep if t['deficit'] == 0]
    eligible = [t for t in safe if t['recall'][3] >= a['recall'][3]+.15]
    if eligible:
        best = min(eligible, key=lambda x: (-x['ba'], -x['recall'][3], abs(x['offset'])))
    elif safe:
        best = min(safe, key=lambda x: (-x['recall'][3], -x['ba'], abs(x['offset'])))
    else:
        best = min(sweep, key=lambda x: (x['deficit'], -x['ba'], -x['recall'][3], abs(x['offset'])))
    assert best['offset'] == info['offsets'][arm]


def verify(root, out):
    data = Path('data/colonies/sleep')
    manifests = {g: read(data / f'{16 if g==17 else 17}_to_{g}.csv') for g in (1, 2, 9, 10, 16, 17)}
    allrows = [r['file'] for records in manifests.values() for r in records]
    assert len(set(allrows)) == len(allrows)
    out.mkdir(parents=True, exist_ok=True)
    summary, by_caller, tuning = [], [], []
    for name, targets in SPLITS.items():
        src = list(map(int, name.split('-')))
        train = [r for g in src for r in manifests[g]]
        val = read(root / f'{name}_validation.csv')
        info = json.loads((root / f'{name}.json').read_text())
        assert info['sources'] == src and len(train) == info['training']
        assert [sum(r['context'] == c for r in train) for c in LABELS] == info['train_counts']
        assert set(map(int, info['tests'])) == set(targets)
        assert set(str(f['held']) for f in info['splits']) == {r['caller'] for r in val}
        for f in info['splits']:
            b = str(f['held'])
            assert f['fit'] == sum(b not in (r['caller'], r['listener']) for r in train)
            assert f['validation'] == sum(r['caller']==b for r in val)
        verify_rows(val, manifests[src[0]], info['validation'], info['offsets'])
        for k in ('C', 'V34'):
            threshold(val, info, k)
            t = info['grid'][k]
            tuning.append(dict(source=name, arm=k, offset=info['offsets'][k],
                               safe_thresholds=t['safe'], meeting_goal=t['meeting'],
                               largest_floor_shortfall=t['selected']['deficit'],
                               ba=t['selected']['ba'], sleep=t['selected']['recall'][3]))
        for g in targets:
            target = info['tests'][str(g)]
            filename = f'{name}_to_{g}.csv'
            rows = read(root / filename)
            assert all(int(r['group']) == g for r in rows)
            verify_rows(rows, manifests[g], target['overall'], info['offsets'])
            cols = ['file', 'caller', 'listener', 'context', *ARMS]
            write(out / filename, [{c:r[c] for c in cols} for r in rows])
            def record(arm, vals):
                s = vals[arm]
                base = vals['A']
                delta = [a-b if a is not None else None for a, b in zip(s['recall'], base['recall'])]
                return dict(source=name, destination=g, arm=arm, n=s['n'], ba=s['ba'], ba_delta=s['ba_delta'],
                            feeding=s['recall'][0], protest=s['recall'][1], perch=s['recall'][2],
                            sleep=s['recall'][3], sleep_delta=s['sleep_delta'], sleep_tp=s['sleep_tp'],
                            sleep_n=s['sleep_n'], sleep_precision=s['sleep_precision'], rescued=s['rescued'],
                            lost=s['lost'], meets_goal=s['meets_goal'],
                            with_floors=(s['meets_goal'] and min(delta[:3])>=-.05) if s['ba'] is not None else None)
            summary.extend(record(arm,target['overall']) for arm in ARMS)
            for b, stats in target['callers'].items():
                recount([r for r in rows if r['caller']==b], stats)
                by_caller.extend(dict(caller=b, **record(arm,stats)) for arm in ARMS)
            print('Verified', name, 'to', g, len(rows), 'calls')
    write(out/'summary.csv',summary)
    write(out/'callers.csv',by_caller)
    write(out/'selection.csv',tuning)


if __name__ == '__main__':
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
