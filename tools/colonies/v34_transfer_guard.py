"""Exploratory rare-class routing, using already frozen v34 scores.

Pair the single-anchor and expanded fits by file. The anchor sees the rare
class in its own colony while the summer groups contribute no such examples.
Keep each anchor's original perch calls. All other predictions use R's
sleep gate and its feeding versus mating protest contrast.
"""
from pathlib import Path
import sys

from v34_transfer_verify import SPLITS, matrix, read, write


def link(base, rows):
    for a, r in zip(base, rows, strict=True):
        for c in ('file', 'group', 'caller', 'listener', 'context'):
            assert a[c] == r[c]
        r['anchor_A'] = a['A']
        r['gate'] = float(r['rhythm_sleep'])
        r['other'] = '3' if float(r['r3']) >= float(r['r9']) else '9'


def decide(r, offset):
    if r['anchor_A'] == '10':
        return '10'
    return '12' if r['gate'] + offset > 0. else r['other']


def score(rows, arm):
    m = matrix(rows, arm)
    recalls = [v[i] / sum(v) if sum(v) else None for i, v in enumerate(m)]
    tp, positives = m[-1][-1], sum(v[-1] for v in m)
    return dict(n=len(rows), ba=sum(recalls)/4 if None not in recalls else None,
                feeding=recalls[0], protest=recalls[1], perch=recalls[2], sleep=recalls[3],
                sleep_tp=tp, sleep_n=sum(m[-1]), sleep_fp=positives-tp,
                sleep_precision=tp/positives if positives else None)


def comparison(rows, arm):
    s = score(rows, arm)
    a = score(rows, 'anchor_A')
    assert a['perch'] == s['perch']
    if s['ba'] is not None:
        deficit = max(0., a['ba'] - .02 - s['ba'], a['feeding'] - .05 - s['feeding'],
                      a['protest'] - .05 - s['protest'])
        s.update(ba_delta=s['ba']-a['ba'], sleep_delta=s['sleep']-a['sleep'],
                 deficit=deficit, passes=deficit == 0 and s['sleep']-a['sleep'] >= .15)
    else:
        s.update(ba_delta=None, sleep_delta=None if not s['sleep_n'] else s['sleep']-a['sleep'],
                 deficit=None, passes=None)
    return s


def calibration(val):
    sweep = []
    for i in range(-30, 31):
        for r in val:
            r['Gcal'] = decide(r, i/10)
        sweep.append(dict(offset=i/10, **comparison(val, 'Gcal')))
    safe = [t for t in sweep if not t['deficit']]
    met = [t for t in safe if t['passes']]
    if met:
        best = max(met, key=lambda t: (t['ba'], t['sleep'], -abs(t['offset'])))
    elif safe:
        best = max(safe, key=lambda t: (t['sleep'], t['ba'], -abs(t['offset'])))
    else:
        best = max(sweep, key=lambda t: (-t['deficit'], t['ba'], t['sleep'], -abs(t['offset'])))
    return best['offset'], sweep


def evaluate(root, out):
    out.mkdir(exist_ok=True, parents=True)
    summary, callers, selections, predictions = [], [], [], []
    for name, targets in SPLITS.items():
        anchor = name.split('-')[0]
        val = read(root / f'{name}_validation.csv')
        link(read(root / f'{anchor}_validation.csv'), val)
        offset, sweep = calibration(val)
        selections.extend(dict(source=name, selected=(t['offset']==offset), **t) for t in sweep)
        for g in targets:
            rows = read(root / f'{name}_to_{g}.csv')
            link(read(root / f'{anchor}_to_{g}.csv'), rows)
            for r in rows:
                r['G'] = decide(r, 0.)
                r['Gcal'] = decide(r, offset)
                predictions.append(dict(source=name, destination=g, file=r['file'],
                                        anchor_A=r['anchor_A'], G=r['G'], Gcal=r['Gcal']))
            for arm in ('anchor_A', 'G', 'Gcal'):
                meta = dict(source=name, destination=g, arm=arm, offset=offset if arm=='Gcal' else 0.)
                summary.append(dict(**meta, **comparison(rows, arm)))
                for b in sorted({r['caller'] for r in rows}):
                    subset = [r for r in rows if r['caller']==b]
                    callers.append(dict(**meta, caller=b, **comparison(subset, arm)))
    for f, table in [('summary', summary), ('callers', callers), ('calibration', selections),
                     ('predictions', predictions)]:
        write(out / f'{f}.csv', table)


if __name__ == '__main__':
    evaluate(Path(sys.argv[1]), Path(sys.argv[2]))
