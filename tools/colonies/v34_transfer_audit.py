"""Rebuild scores from the exported compact prediction tables. Python stdlib only."""
from pathlib import Path
import math
import sys

from v34_transfer_verify import ARMS, LABELS, SPLITS, read, write
from v34_transfer_guard import score, comparison


def check(value, recorded):
    if value is None:
        assert recorded == ''
    elif isinstance(value, float):
        assert math.isclose(value, float(recorded), rel_tol=0., abs_tol=1e-14)
    else:
        assert str(value) == recorded


def check_table(rows, expected, by_bat, guard):
    keys = ['anchor_A','G','Gcal'] if guard else ARMS
    assert len(expected) == len(keys) and {v['arm'] for v in expected} == set(keys)
    for e in expected:
        k = e['arm']
        assert all(r[k] in LABELS for r in rows)
        s = comparison(rows, k) if guard else score(rows, k)
        if not guard:
            a = score(rows, 'A')
            s.pop('sleep_fp')
            s['rescued'] = sum(r[k] == r['context'] == '12' != r['A'] for r in rows)
            s['lost'] = sum(r['A'] == r['context'] == '12' != r[k] for r in rows)
            s['ba_delta'] = None if a['ba'] is None else s['ba'] - a['ba']
            s['sleep_delta'] = None if not a['sleep_n'] else s['sleep'] - a['sleep']
            s['meets_goal'] = None if a['ba'] is None else s['ba_delta'] >= -.02 and s['sleep_delta'] >= .15
            s['with_floors'] = s['meets_goal'] and all(s[c] >= a[c]-.05 for c in ['feeding','protest','perch'])
        for field, value in s.items():
            check(value, e[field])
    if by_bat is not None:
        assert {r['caller'] for r in rows} == {s['caller'] for s in by_bat}
        for b in sorted({r['caller'] for r in rows}):
            check_table([r for r in rows if r['caller']==b],
                        [s for s in by_bat if s['caller']==b], None, guard)


def audit(root):
    data = Path('data/colonies')
    overall, speakers = {}, {}
    for sub in ['', 'guard']:
        overall[sub], speakers[sub] = [read(root/sub/f) for f in ('summary.csv','callers.csv')]
    extra = read(root/'guard/predictions.csv')
    held = []
    n = 0
    for src, targets in SPLITS.items():
        anchor = src.split('-')[0]
        for g in targets:
            rows = read(root/f'{src}_to_{g}.csv')
            prev = read(data/'sleep'/f'{anchor}_to_{g}.csv')
            subset = lambda table: [i for i in table if i['source']==src and int(i['destination'])==g]
            for r, old, p in zip(rows, prev, subset(extra), strict=True):
                assert all(r[c] == old[c] for c in ['file','caller','listener','context'])
                assert r['file'] == p['file']
                assert p['anchor_A'] == old['A']
                if src == anchor:
                    assert r['A'] == old['A'] and r['D'] == old['D']
                for k in ('G','Gcal'):
                    assert (p[k]=='10') == (p['anchor_A']=='10')
                r.update(p)
            n += len(rows)
            for sub in ('', 'guard'):
                check_table(rows, subset(overall[sub]), subset(speakers[sub]), bool(sub))
            if g in (16,17):
                archived = read(data/f'{anchor}_to_{g}.csv')
                for r, old in zip(rows, archived, strict=True):
                    assert r['file']==old['file'] and r['context']==old['context']
                    r['v33'] = old['encoder']
                for omitted in ['', *sorted({r['caller'] for r in rows})]:
                    subset_rows = [r for r in rows if r['caller']!=omitted]
                    for k in ('v33','anchor_A','A','R','V34','G','Gcal'):
                        held.append(dict(source=src, destination=g, removed=omitted, arm=k,
                                         **score(subset_rows, k)))
                if g==16 and src=='17-1-2':
                    assert sum(r['context']==r['v33']=='12' for r in rows)==427
                    assert sum(r['context']==r['R']=='12' != r['v33'] for r in rows)==728
                    assert sum(r['context']==r['v33']=='12' != r['R'] for r in rows)==63
            print('Recounted', src, 'to', g, len(rows))
    assert n==len(extra)
    sensitivity = root/'sensitivity.csv'
    if sensitivity.exists():
        for r, old in zip(held, read(sensitivity), strict=True):
            for k, v in r.items():
                check(v, old[k])
    else:
        write(sensitivity, held)
    print('Verified', n, 'predictions per arm across nine transfers')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
