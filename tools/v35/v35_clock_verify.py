"""Independent clock and G_static_clock audit using the Python standard library."""
import argparse
from collections import Counter
import csv
import json
from math import exp, fsum, isclose, log
from pathlib import Path

CODES = ('3','9','10','12')


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def likelihood(minutes):
    counts = Counter(minutes)
    kernel = [exp(-.5*(j/60.)**2) for j in range(-240,241)]
    norm = fsum(kernel)
    mass = [2./1440]*1440
    for t,n in counts.items():
        for j,k in enumerate(kernel):
            mass[(t+j-240)%1440] += n*k/norm
    assert isclose(fsum(mass), len(minutes)+2.)
    return [x/(len(minutes)+2.) for x in mass]


def audit(rows, summary):
    count = Counter((r['truth'],r['pred']) for r in rows)
    hit = [count[c,c] for c in CODES]
    size = [sum(count[c,d] for d in CODES) for c in CODES]
    recalls = [t/n if n else None for t,n in zip(hit,size)]
    false = sum(count[c,'12'] for c in CODES[:3])
    for key,x in dict(n=len(rows),perch_tp=hit[2],perch_n=size[2],sleep_tp=hit[3],
                      sleep_n=size[3],sleep_fp=false).items():
        assert int(summary[key]) == x
    for key,x in zip(('feeding','protest','perch','sleep','ba'),
                     [*recalls, fsum(recalls)/4 if all(size) else None]):
        assert (not summary[key] if x is None else isclose(float(summary[key]),x))
    for base in ('A','v33'):
        for field,x in [('rescued',sum(r['truth']==r['pred']=='12'!=r[base] for r in rows)),
                        ('lost',sum(r['truth']==r[base]=='12'!=r['pred'] for r in rows))]:
            assert int(summary[base+'_'+field]) == x
        if all(size):
            base_hits = Counter(r['truth'] for r in rows if r['truth']==r[base])
            delta = [(hit[i]-base_hits[c])/size[i] for i,c in enumerate(CODES)]
            assert isclose(float(summary[base+'_ba_delta']), fsum(delta)/4, abs_tol=1.e-14)
            assert isclose(float(summary[base+'_sleep_delta']),delta[3],abs_tol=1.e-14)
            passed = delta[3]>=.15 and fsum(delta)/4>=-.02 and min(delta[:3])>=-.05
            assert summary[base+'_pass'] == str(passed)


def verify(raw, scores, out):
    times = {}
    for vol in range(210,222):
        for r in json.loads((raw/f'files{vol}'/'rows.json').read_text()):
            times[str(r['file'])] = 60*int(r['time'][:2])+int(r['time'][2:4])
    for a,b in [(17,16),(16,17)]:
        name = f'{a}_to_{b}.csv'
        source = read(Path('data/colonies')/f'{b}_to_{a}.csv')
        by_code = {c:likelihood([times[r['file']] for r in source if r['context']==c])
                   for c in CODES}
        other = likelihood([times[r['file']] for r in source if r['context']!='12'])
        checked = []
        for v,old,p in zip(read(scores/name), read(Path('data/colonies')/name),
                           read(out/('clock_'+name)), strict=True):
            assert p['file']==old['file']==v['file']
            j = times[p['file']]
            a_pred = max(CODES, key=lambda c:float(v['a'+c]))
            if a_pred=='10':
                pred = '10'
            elif float(v['rhythm_sleep']) > log(other[j]/by_code['12'][j]):
                pred = '12'
            else:
                pred = max(('3','9'),key=lambda c:float(v['r'+c])+log(by_code[c][j]))
            assert pred==p['G_static_clock']
            assert p['clock']==max(CODES,key=lambda c:by_code[c][j])
            checked.append(dict(truth=old['context'],caller=old['caller'],pred=pred,A=a_pred,
                                v33=old['encoder']))
        for table in ('summary','callers','omissions'):
            results = [s for s in read(out/(table+'.csv'))
                       if int(s['train'])==a and s['arm']=='G_static_clock']
            assert len(results)==(1 if table=='summary' else 5)
            for s in results:
                subset = checked if table=='summary' else [
                    r for r in checked if (r['caller']==s['caller'])==(table=='callers')]
                audit(subset,s)
        print('Verified clock-only and G_static_clock for',a,'to',b,len(checked),'calls')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, default=Path('raw'))
    parser.add_argument('--scores', type=Path, default=Path('transfer-results'))
    parser.add_argument('--out', type=Path, default=Path('clock-results'))
    verify(**vars(parser.parse_args()))
