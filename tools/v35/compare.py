"""Tabulate all acoustic and time screens without per-recording publication."""
from pathlib import Path
import csv
import sys
import numpy as np
from inputs import OUT,CONTEXTS,manifest
from tally import metrics


def passes(ref,model):
    change=np.array(model['recall'])-ref['recall']
    return bool(change[3]>=.15 and min(change[:3])>=-.05 and model['ba']>=ref['ba']-.02)


def grid(version):
    output={}
    for g in (16,17):
        records=manifest(g)
        codes=lambda key: np.array([CONTEXTS.index(int(r[key])) for r in records])
        y=codes('context')
        ref=metrics(y,codes('encoder'))
        for mode in ['source','z','rank']:
            for use_time in [False,True]:
                key=version+('-time' if use_time else '')
                with np.load(OUT/f'{key}-{g}-{mode}.npz') as z:
                    for head in z.files:
                        if head=='clock' and mode!='source':
                            continue
                        name=(version,mode,head)
                        m=metrics(y,z[head].argmax(1))
                        output.setdefault(name,{})[g]=dict(m,passed=passes(ref,m))
    return output


def write_report(versions,root):
    rows=[]
    for version in versions:
        for (v,mode,name),m in grid(version).items():
            both=all(m[g]['passed'] for g in (16,17))
            mean=(m[16]['ba']+m[17]['ba'])/2
            line=[v,mode,name,both,mean]
            for g in (16,17):
                r=m[g]
                line.extend([r['ba'],*r['recall'],r['sleep_tp'],r['sleep_fp'],r['passed']])
            rows.append(line)
    rows.sort(key=lambda r:(r[3],r[4]),reverse=True)
    head=['feature_set','scaling','model','passes_both','mean_ba']
    head.extend(f'{field}_{g}' for g in (16,17) for field in
                ('ba','feeding','protest','perch','sleep','sleep_hits','sleep_fp','passes'))
    with (root/'screen.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)
    print('Total',len(rows),'passing both',sum(v[3] for v in rows))
    for row in rows[:5]:
        print(row[:3], *(round(row[k]*100,2) for k in [4,5,13]))


if __name__=='__main__':
    write_report(sys.argv[2:],Path(sys.argv[1]))
