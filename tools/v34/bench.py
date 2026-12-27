"""Four-way paired benchmark against the recorded GMM and prior v32 results."""
from pathlib import Path
import csv, json, os, sys
import numpy as np
from model import one_out, group_out, ARMS
from sound import extract, load, kernels, ROOT, LABELS

OUT=Path(os.getenv('BAT_OUT', 'evaluation34'))
OUT.mkdir(exist_ok=True)


def summarize(y, pred, callers):
    bs = np.unique(callers)
    mat = np.array([[np.bincount((4*y+p)[callers==b],minlength=16).reshape(4,4)
                     for p in pred.values()] for b in bs])
    den = mat[:,0].sum(axis=2)
    rng = np.random.default_rng(427)
    draws = rng.multinomial(len(bs),np.ones(len(bs))/len(bs),size=10000)
    draws = draws[np.all(draws @ den>0,axis=1)]
    def scores(w):
        return (np.einsum('ij,jkl->ikl',w,np.diagonal(mat,axis1=2,axis2=3))/
                (w @ den)[:,None,:]).mean(2)
    boot = scores(draws)
    jack = scores(1-np.eye(len(bs)))
    report = {'valid_draws':len(draws),'models':{}}
    for i,name in enumerate(pred):
        m = mat[:,i].sum(0)
        r = np.diag(m)/m.sum(1)
        rec = dict(matrix=m.tolist(), ba=float(r.mean()), recall=r.tolist(),
                   correct=int(m.trace()), comparisons={})
        for j,base in enumerate(pred):
            if j == i:
                continue
            delta = boot[:,i]-boot[:,j]
            rec['comparisons'][base] = dict(paired95=np.percentile(delta,[2.5,97.5]).tolist(),
                                             omit_one=(jack[:,i]-jack[:,j]).tolist())
        report['models'][name]=rec
    return report


def save(rows, mode, predictions, scores, p, folds):
    with (ROOT/(mode+'.csv')).open() as f:
        old = list(csv.DictReader(f))
    assert [int(r['file']) for r in old]==[r['file'] for r in rows]
    y = np.array([LABELS.index(r['code']) for r in rows])
    callers = np.array([r['caller'] for r in rows])
    assert all((int(a['file']),int(a['caller']),int(a['listener']),int(a['context']))==
               (r['file'],r['caller'],r['other'],r['code']) for a,r in zip(old,rows))
    assert np.allclose(scores.sum(axis=1),1.) and np.array_equal(scores.argmax(1),predictions[:,-1])
    oldnames = ['gmm','bands','encoder','combined','same_input']
    preds = {k:np.array([LABELS.index(int(r[k])) for r in old]) for k in oldnames}
    preds.update({k:predictions[:,i] for i,k in enumerate(ARMS)})
    analysis = summarize(y, preds, callers)
    analysis['folds']=folds
    print('SCORES',mode,{k:round(m['ba']*100,3) for k,m in analysis['models'].items()},flush=True)
    with (OUT/(mode+'.csv')).open('w', newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['file','date','caller','listener','context',*preds,'sleep_gate',
                    *[f'score_{c}' for c in LABELS]])
        for i,r in enumerate(rows):
            w.writerow([r['file'],r['day'],r['caller'],r['other'],r['code'],
                        *[LABELS[z[i]] for z in preds.values()],f'{p[i]:.8f}',
                        *[f'{a:.8f}' for a in scores[i]]])
    (OUT/(mode+'.json')).write_text(json.dumps(analysis,indent=2,allow_nan=False)+'\n')


def main(mode):
    rows,bg,read=load()
    caller=np.array([r['caller'] for r in rows])
    listener=np.array([r['other'] for r in rows])
    y=np.array([LABELS.index(r['code']) for r in rows])
    if mode=='caller':
        pred=np.full((len(rows),len(ARMS)),-1,dtype=int)
        scores=np.zeros((len(rows),4))
        gate=np.zeros(len(rows))
        folds=[]
        from joblib import Parallel, delayed
        def fold(held):
            train=np.flatnonzero((caller!=held)&(listener!=held))
            test=np.flatnonzero(caller==held)
            assert held not in caller[train] and held not in listener[train]
            arr,mix=extract(rows,bg,read,int(held))
            out=group_out(kernels(arr),y,train,test)
            info=dict(held=int(held),train=len(train),test=len(test),background=mix.count)
            print('FOLD',info,flush=True)
            return test, out, info
        runs = Parallel(n_jobs=int(os.getenv('BAT_WORKERS','2')))(
            delayed(fold)(held) for held in np.unique(caller))
        for test, out, info in runs:
            pred[test], scores[test],gate[test]=out
            folds.append(info)
        assert (pred>=0).all()
        save(rows,mode,pred,scores,gate,folds)
    else:
        arr,mix=extract(rows,bg,read)
        print('Acoustic summaries ready',len(rows),mix.count,flush=True)
        for name in ['call','restricted']:
            idx=np.arange(len(rows))
            if name=='restricted':
                eligible=[b for b in np.unique(caller) if (np.bincount(y[caller==b],minlength=4)>=15).sum()>=3]
                idx=idx[np.isin(caller,eligible)]
            views = kernels([x[idx] for x in arr])
            pred,scores,gate=one_out(views,y[idx],int(os.getenv('BAT_WORKERS','2')))
            save([rows[i] for i in idx],name,pred,scores,gate,
                 dict(outer=len(idx),inner=len(idx)-1,background=mix.count))


if __name__=='__main__':
    main(sys.argv[1])
