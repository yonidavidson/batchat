"""Diagnostic only. Hold out one calendar month and embargo a day on either side."""
import csv
from datetime import datetime
import json
import numpy as np
from bench import OUT, summarize
from model import ARMS, group_out
from sound import extract, load, kernels, LABELS


def day(r):
    return datetime.strptime(r['day'], '%y%m%d').date().toordinal()


def main():
    rows, bg, read=load()
    y=np.array([LABELS.index(r['code']) for r in rows])
    callers=np.array([r['caller'] for r in rows])
    pred={k:np.full(len(y),-1,dtype=int) for k in ['gmm',*ARMS]}
    folds=[]
    for month in sorted({r['day'][:4] for r in rows}):
        test=np.array([i for i,r in enumerate(rows) if r['day'][:4]==month])
        first=datetime.strptime(month+'01','%y%m%d').date()
        from calendar import monthrange
        lo=first.toordinal()-1
        hi=lo+1+monthrange(first.year,first.month)[1]
        keep=lambda r: day(r)<lo or day(r)>hi
        train=np.array([i for i,r in enumerate(rows) if keep(r)])
        background=[r for r in bg if keep(r)]
        assert not set(train) & set(test)
        assert {r['day'][:4] for r in background}.isdisjoint({month})
        arr,mix=extract(rows,background,read)
        gmm=mix.classify(y,train,test)
        output,_,_=group_out(kernels(arr),y,train,test)
        pred['gmm'][test]=gmm
        for j,key in enumerate(ARMS):
            pred[key][test]=output[:,j]
        folds.append(dict(held=month,train=len(train),test=len(test),background=mix.count,
                          counts=np.bincount(y[test],minlength=4).tolist(),
                          correct={k:int((v[test]==y[test]).sum()) for k,v in pred.items()}))
        print(folds[-1],flush=True)
    assert all(min(v)>=0 for v in pred.values())
    report=summarize(y,pred,callers)
    report['folds']=folds
    print({k:round(m['ba']*100,3) for k,m in report['models'].items()})
    (OUT/'month.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    with (OUT/'month.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['file','date','caller','listener','context',*pred])
        for i,r in enumerate(rows):
            w.writerow([r['file'],r['day'],r['caller'],r['other'],r['code'],
                        *[LABELS[v[i]] for v in pred.values()]])


if __name__=='__main__':
    main()
