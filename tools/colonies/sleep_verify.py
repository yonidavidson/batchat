"""Recount the controlled experiments from saved scores using only the standard library."""
import csv
import json
import math
import sys
from pathlib import Path

from design import CONTEXTS, ROSTERS

DATA = Path('data/colonies')
MANIFEST = {16: '17_to_16', 17: '16_to_17', 9: '10_to_9', 10: '9_to_10'}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def key(r):
    return tuple(r[k] for k in ('file', 'volume', 'date', 'caller', 'listener', 'context'))


def winner(row, prefix, delta=0., choices=CONTEXTS):
    def score(c):
        logit = float(row[f'{prefix}logit_{c}'])
        assert math.isfinite(logit)
        return logit + (delta if c == 12 else 0.)
    return str(max(choices, key=score))


def check_calibration(root, source, info):
    rows = read(root / f'{source}_validation.csv')
    manifest = read(DATA / (MANIFEST[source] + '.csv'))
    assert len(rows) == info['train_n'] == len(manifest)
    assert all((a['file'], a['caller'], a['context']) == (b['file'], b['caller'], b['context'])
               for a, b in zip(rows, manifest))
    splits = info['tuning']['folds']
    assert len(splits) == 5 and {s['held_out'] for s in splits} == ROSTERS[source]
    for fold in splits:
        b = str(fold['held_out'])
        assert fold['test'] == sum(r['caller'] == b for r in manifest)
        train = [r for r in manifest if b not in (r['caller'], r['listener'])]
        assert len(train) == fold['train']
        assert [sum(int(r['context']) == c for r in train) for c in CONTEXTS] == fold['train_counts']
    by_class = [[r for r in rows if int(r['context']) == c] for c in CONTEXTS]
    grid = info['tuning']['grid']
    assert [t['delta'] for t in grid] == [i / 10 for i in range(31)]
    valid = []
    for i, t in enumerate(grid):
        d = t['delta']
        recalls = [sum(winner(r, '', d) == r['context'] for r in group) / len(group)
                   for group in by_class]
        ba = sum(recalls)/4
        assert math.isclose(ba, t['ba']) and math.isclose(recalls[-1], t['sleep_recall'])
        if i == 0:
            floor = ba - .02
        if ba >= floor:
            valid.append((recalls[-1], ba, -d))
    assert -max(valid)[-1] == info['tuning']['delta']
    constrained = [-t[2] for t in valid if t[0] >= grid[0]['sleep_recall'] + .15]
    assert info['tuning']['conservative'] == min(constrained, default=0.)


def recount(rows, stats):
    for arm in 'ABCDEF':
        s = stats[arm]
        mat = [[0]*4 for _ in range(4)]
        for r in rows:
            mat[CONTEXTS.index(int(r['context']))][CONTEXTS.index(int(r[arm]))] += 1
        assert mat == s['matrix'] and len(rows) == s['n']
        assert s['correct'] == sum(row[i] for i, row in enumerate(mat))
        recalls = [row[i] / sum(row) if sum(row) else None for i, row in enumerate(mat)]
        assert recalls == s['recall']
        seen = [v for v in recalls if v is not None]
        assert math.isclose(s['observed_macro'], sum(seen)/len(seen))
        assert s['ba'] == (s['observed_macro'] if len(seen) == 4 else None)
        assert s['sleep_n'] == sum(mat[-1]) and s['sleep_tp'] == mat[-1][-1]
        n_pred = sum(row[-1] for row in mat)
        assert s['sleep_predicted'] == n_pred
        assert s['sleep_precision'] == (mat[-1][-1] / n_pred if n_pred else None)
        sleep = [r for r in rows if r['context'] == '12']
        assert s['rescued'] == sum(r['A'] != '12' and r[arm] == '12' for r in sleep)
        assert s['lost'] == sum(r['A'] == '12' and r[arm] != '12' for r in sleep)
        assert s['sleep_tp'] == stats['A']['sleep_tp'] + s['rescued'] - s['lost']
        if s['ba'] is None:
            assert s['meets_goal'] is None
        else:
            assert s['meets_goal'] == (recalls[-1] - stats['A']['recall'][-1] >= .15 and
                                       s['ba'] - stats['A']['ba'] >= -.02)


def verify(root, source, extra):
    info = json.loads((root / f'{source}.json').read_text())
    assert info['source'] == source
    check_calibration(root, source, info)
    delta = info['tuning']['delta']
    expected = {33-source}
    if extra:
        expected.update({1, 2, 9, 10} if source == 17 else {1, 2})
    assert set(map(int, info['tests'])) == expected
    seen = {r['file'] for r in read(DATA / (MANIFEST[source] + '.csv'))}
    for group, test in info['tests'].items():
        dest = int(group)
        rows = read(root / f'{source}_to_{dest}.csv')
        assert rows
        for r in rows:
            assert r['file'] not in seen
            seen.add(r['file'])
            assert {int(r['caller']), int(r['listener'])}.isdisjoint(ROSTERS[source])
            assert (r['listener'] == '0') == (dest in (1, 2))
            assert r['A'] == winner(r, 'A_')
            assert r['B'] == winner(r, 'B_')
            assert r['C'] == winner(r, 'A_', delta)
            assert r['E'] == winner(r, 'A_', info['tuning']['conservative'])
            assert r['F'] == winner(r, 'F_')
            assert math.isfinite(float(r['D_sleep_logit']))
            assert r['D'] == ('12' if float(r['D_sleep_logit']) > 0
                              else winner(r, 'A_', choices=CONTEXTS[:3]))
        if dest in MANIFEST:
            archived = read(DATA / (MANIFEST[dest] + '.csv'))
            assert [key(r) for r in rows] == [key(r) for r in archived]
            if dest == 33-source:
                diff = sum(r['A'] != old['encoder'] for r, old in zip(rows, archived))
                assert diff == info['baseline_disagreements']
                print('v33 replay', source, dest, diff, 'differences out of', len(rows))
        recount(rows, test['overall'])
        for col in ('caller', 'channel'):
            assert {r[col] for r in rows} == set(test[col])
            for value, stats in test[col].items():
                recount([r for r in rows if r[col] == value], stats)
        print('Verified', source, 'to', dest, len(rows), 'calls, threshold', delta)


if __name__ == '__main__':
    for source in [16, 17]:
        verify(Path(sys.argv[1]), source, '--extra' in sys.argv)
