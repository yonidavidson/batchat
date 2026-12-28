"""Verify published BatChat v46 aggregates, without row-level inputs or dependencies."""
import json
import math
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'data' / 'v46'
GROUPS = {'1': [393, 102, 0, 265], '2': [535, 325, 0, 1113], 'all': [928, 427, 0, 1378]}
MODELS = 'H2 R2 Pair T1 T2 B1 B2 M1 M2 K1 K2 J J2'.split()
PLANNED = ['0', '70', '80', '90', '95']
CUTS = [0, .5, .6, .7, .75, .8, .85, .9, .95, .99]


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def near(a, b):
    if a is None or b is None:
        assert a is b
    else:
        assert math.isclose(a, b, abs_tol=1e-12, rel_tol=0), (a, b)


def mean(values):
    return None if None in values else sum(values) / len(values)


def check_table(t, support, full):
    matrix = t['matrix']
    assert len(matrix) == 4 and all(len(row) == 4 for row in matrix)
    assert all(type(x) is int and x >= 0 for row in matrix for x in row)
    counts = list(map(sum, matrix))
    assert all(x <= y for x, y in zip(counts, support))
    if full:
        assert counts == support
    n, accepted = sum(support), sum(counts)
    hits = sum(matrix[i][i] for i in range(4))
    assert (n, accepted, hits) == (t['total'], t['accepted'], t['hits'])
    near(t['accuracy'], hits / accepted if accepted else None)
    near(t['all_accuracy'], hits / n)
    near(t['coverage'], accepted / n)
    assert len(t['class_coverage']) == 4
    for actual, kept, total in zip(t['class_coverage'], counts, support):
        near(actual, kept / total if total else None)
    near(t['recall_mean'], mean([matrix[i][i] / counts[i] if counts[i] else None for i in (0, 1, 3)]))


def compare(record, baseline, paired):
    diff = [record['0'][g]['hits'] - baseline['0'][g]['hits'] for g in ('1', '2')]
    assert sum(diff) == paired['fixed'] - paired['lost']
    assert len(paired['omit_week_raw']) == 13
    assert all(-1 <= d <= 1 for d in paired['omit_week_raw'])
    change = [diff[0] / 760, diff[1] / 1973]
    assert len(paired['group_accuracy_change']) == 2
    for d, a in zip(change, paired['group_accuracy_change']):
        near(d, a)
    observed = abs(sum(change))
    flips = [abs(a * change[0] + b * change[1]) for a, b in product((-1, 1), repeat=2)]
    near(paired['p_colony_flip'], sum(v >= observed - 1e-10 for v in flips) / len(flips))


def check_slider(slider, models):
    t2 = models['T2']
    for group, key in (('1', 'g1'), ('2', 'g2'), ('all', 'all')):
        s = slider[key]
        assert s['total'] == sum(GROUPS[group])
        assert s['matrix'] == t2['0'][group]['matrix']
        assert s['fixed'] - s['lost'] == s['correct'][0] - models['H2']['0'][group]['hits']
        for field in ('answered', 'correct', 'acceptedClasses', 'balanced'):
            assert len(s[field]) == len(CUTS)
        previous = GROUPS[group]
        for i, cut in enumerate(CUTS):
            counts = s['acceptedClasses'][i]
            n, hits = s['answered'][i], s['correct'][i]
            assert len(counts) == 4 and sum(counts) == n and 0 <= hits <= n
            assert all(type(x) is int and 0 <= x <= old for x, old in zip(counts, previous))
            if i:
                assert 0 <= s['correct'][i-1] - hits <= s['answered'][i-1] - n
            previous = counts
            b = s['balanced'][i]
            if group == 'all':
                a, c = slider['g1'], slider['g2']
                for field in ('answered', 'correct'):
                    assert s[field][i] == a[field][i] + c[field][i]
                assert counts == [x + y for x, y in zip(a['acceptedClasses'][i], c['acceptedClasses'][i])]
                near(b, mean([a['balanced'][i], c['balanced'][i]]))
            else:
                assert (b is None) == any(counts[k] == 0 for k in (0, 1, 3))
                assert b is None or 0 <= b <= 1
            k = str(round(cut * 100))
            if k in PLANNED:
                table = t2[k][group]
                assert counts == list(map(sum, table['matrix']))
                assert (n, hits) == (table['accepted'], table['hits'])
                near(b, table['balanced' if group == 'all' else 'recall_mean'])
    for field in ('fixed', 'lost'):
        assert slider['g1'][field] + slider['g2'][field] == slider['all'][field] == t2['vs_H2'][field]


def check(mode, slider):
    source = load((ROOT if mode == 'target' else ROOT / 'no9') / 'results.json')
    models, routing = source['models'], source['routing']
    assert set(models) == set(MODELS)
    for r in models.values():
        for ref in ('H2', 'R2'):
            compare(r, models[ref], r['vs_' + ref])
        for idx, cut in enumerate(PLANNED):
            tables = r[cut]
            for g, support in GROUPS.items():
                check_table(tables[g], support, idx == 0)
                if idx:
                    prior = r[PLANNED[idx-1]][g]['matrix']
                    assert all(x <= y for row, old in zip(tables[g]['matrix'], prior)
                               for x, y in zip(row, old))
            near(tables['all']['balanced'], mean([tables[g]['recall_mean'] for g in ('1', '2')]))
            for u, v, w in zip(*(tables[g]['matrix'] for g in GROUPS)):
                assert w == [x + y for x, y in zip(u, v)]
    for g, support in GROUPS.items():
        b = routing[g]
        assert b['samples'] == sum(support)
        assert 0 <= b['unanimous_wrong'] <= b['missed_before']
        assert all(0 <= x <= y <= z for x, y, z in zip(b['after_by_class'], b['before_by_class'], support))
        for stage in ('before', 'after'):
            counts = b[stage + '_by_class']
            assert len(counts) == 4 and sum(counts) == b['missed_' + stage]
            near(b['ceiling_' + stage], 1 - sum(counts) / b['samples'])
            assert routing['all'][stage + '_by_class'] == [
                x + y for x, y in zip(routing['1'][stage + '_by_class'], routing['2'][stage + '_by_class'])]
    check_slider(slider, models)
    s = slider['all']
    index = CUTS.index(.8)
    expected = (2383, 2021, 1921, 197) if mode == 'target' else (2324, 1977, 1836, 241)
    assert (s['correct'][0], s['answered'][index], s['correct'][index], routing['all']['missed_after']) == expected
    print(mode, 'verified', len(models), 'models and', len(CUTS), 'T2 thresholds')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Please run Python without -O to enable checks.')
    data = load(ROOT / 'v46.json')
    assert data['cuts'] == CUTS and data['classes'] == ['feeding', 'protest', 'threat', 'sleep']
    for test in ('target', 'no9'):
        check(test, data[test])
