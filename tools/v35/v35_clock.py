"""BatChat v35 · exploratory time-of-day diagnostic on frozen v34 outputs.

From the repository root, after v34 transfer fits 17 and 16:
    python tools/v35/v35_clock.py

G_static_clock uses individual acoustic scores and recording time, without
target calibration. The z controls need an entire unlabeled destination.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d

CODES = ('3', '9', '10', '12')
SCORES = ('a3','a9','a10','a12','sleep','h3','h9','h10',
          'rhythm_sleep','r3','r9','r10')
CLASSES = ('feeding','protest','perch','sleep')
DATA = Path('data/colonies')


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def minutes(root):
    times = {}
    for v in range(210, 222):
        for r in json.loads((root / f'files{v}' / 'rows.json').read_text()):
            k, s = str(r['file']), r['time']
            assert len(s) == 6 and s.isdigit() and k not in times
            h, m, sec = int(s[:2]), int(s[2:4]), int(s[4:])
            assert 0 <= h < 24 and 0 <= m < 60 and 0 <= sec < 60
            times[k] = h*60 + m
    return times


def log_density(t):
    # Gaussian kernel with circular boundaries, one-hour sigma, four-sigma
    # support. Two uniformly distributed pseudo-observations per density.
    hist = np.bincount(t, minlength=1440).astype(float)
    assert len(t) and len(hist) == 1440
    p = (gaussian_filter1d(hist, 60., mode='wrap', truncate=4.) + 2./1440)/(len(t)+2.)
    assert np.all(p > 0) and np.isclose(p.sum(), 1.)
    return np.log(p)


def classify(x, y, t, u, w):
    """Source scores, source labels, source minutes, target scores, target minutes."""
    ll = np.column_stack([log_density(t[y==k])[w] for k in range(4)])
    odds = ll[:,3] - log_density(t[y!=3])[w]
    pred = {'clock': ll.argmax(1)}
    perch = u[:,:4].argmax(1) == 2
    # All static rules work on one new observation. Alignment is used only by z.
    for mode in ('static', 'z'):
        v = u if mode == 'static' else (u-u.mean(0))/u.std(0)*x.std(0) + x.mean(0)
        assert np.isfinite(v).all()
        for clock in (False, True):
            suffix = mode + ('_clock' if clock else '')
            d = ll if clock else np.zeros_like(ll)
            sleep = v[:,8] + (odds if clock else 0.) > 0.
            other = v[:,9:] + d[:,:3]
            pred['G_'+suffix] = np.where(perch, 2, np.where(sleep, 3, other[:,:2].argmax(1)))
            pred['R_'+suffix] = np.where(sleep, 3, other.argmax(1))
            pred['A_'+suffix] = (v[:,:4]+d).argmax(1)
    return pred


def codes(rows, key):
    return np.array([CODES.index(r[key]) for r in rows])


def produce(src, dest, scores, times, out):
    name = f'{src}_to_{dest}.csv'
    fit = read(scores/f'{src}_validation.csv')
    test = read(scores/name)
    assert {r['file'] for r in fit}.isdisjoint(r['file'] for r in test)
    def features(rows):
        return (np.array([[float(r[k]) for k in SCORES] for r in rows]),
                np.array([times[r['file']] for r in rows]))
    x, t = features(fit)
    u, w = features(test)
    p = classify(x, codes(fit,'context'), t, u, w)
    path = out/('clock_'+name)
    write(path, [dict(file=r['file'], **{k:CODES[a[i]] for k,a in p.items()})
                 for i,r in enumerate(test)])
    print(path, hashlib.sha256(path.read_bytes()).hexdigest())
    return fit, test, read(path)


def metrics(y, p, refs):
    m = np.bincount(4*y+p, minlength=16).reshape(4,4)
    den = m.sum(1)
    recalls = [v[i]/den[i] if den[i] else None for i,v in enumerate(m)]
    tp, fp = m[3,3], m[:,3].sum()-m[3,3]
    s = dict(n=len(y), ba=sum(recalls)/4 if all(den) else None,
             **dict(zip(CLASSES,recalls)), perch_tp=m[2,2], perch_n=den[2],
             sleep_tp=tp, sleep_n=den[3], sleep_fp=fp,
             sleep_precision=tp/(tp+fp) if tp+fp else None)
    for name, b in refs.items():
        bs, _ = metrics(y, b, {})
        ba = s['ba']-bs['ba'] if all(den) else None
        sleep = s['sleep']-bs['sleep'] if den[3] else None
        passed = None if not all(den) else bool(ba >= -.02 and sleep >= .15 and
                  all(s[k] >= bs[k]-.05 for k in CLASSES[:3]))
        s.update({name+'_ba_delta':ba, name+'_sleep_delta':sleep, name+'_pass':passed,
                  name+'_rescued':int(((y==3)&(p==3)&(b!=3)).sum()),
                  name+'_lost':int(((y==3)&(p!=3)&(b==3)).sum())})
    return s, m


def audit(src, dest, fit, test, decoded, tables):
    name = f'{src}_to_{dest}.csv'
    archived = read(DATA/name)
    source = read(DATA/f'{dest}_to_{src}.csv')
    for old, current in [(archived,test),(source,fit)]:
        for a,b in zip(old, current, strict=True):
            assert all(a[k]==b[k] for k in ('file','caller','listener','context'))
    for a,b in zip(decoded, test, strict=True):
        assert a['file']==b['file'] and a['A_static']==b['A'] and a['R_static']==b['R']
        for k in ('G_static','G_static_clock','G_z','G_z_clock'):
            assert (a[k]=='10') == (b['A']=='10')
    y = codes(test,'context')
    callers = np.array([r['caller'] for r in test])
    refs = dict(v33=codes(archived,'encoder'), A=codes(test,'A'))
    pred = {'v33':refs['v33'], **{k:codes(decoded,k) for k in decoded[0] if k!='file'}}
    for arm,p in pred.items():
        meta = dict(train=src,target=dest,arm=arm)
        s,m = metrics(y,p,refs)
        tables['summary'].append(dict(**meta,**s))
        for i,v in enumerate(m):
            tables['confusion'].append(dict(**meta,truth=CODES[i],**dict(zip(CODES,v))))
        for b in np.unique(callers):
            for table, keep in [('callers',callers==b),('omissions',callers!=b)]:
                z,_ = metrics(y[keep], p[keep], {k:r[keep] for k,r in refs.items()})
                tables[table].append(dict(**meta,caller=b,**z))
        if arm=='G_static_clock':
            print(src, 'to', dest, arm, s)


def run(raw, scores, out):
    out.mkdir(parents=True, exist_ok=True)
    clock = minutes(raw)
    pairs = [(17,16),(16,17)]
    frozen = [produce(a,b,scores,clock,out) for a,b in pairs]
    tables = {k:[] for k in ('summary','confusion','callers','omissions')}
    for (a,b), data in zip(pairs, frozen):
        audit(a,b,*data,tables)
    for k,table in tables.items():
        write(out/(k+'.csv'),table)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, default=Path('raw'))
    parser.add_argument('--scores', type=Path, default=Path('transfer-results'))
    parser.add_argument('--out', type=Path, default=Path('clock-results'))
    run(**vars(parser.parse_args()))
