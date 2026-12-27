"""Assemble complete confusion matrices and audit changes by caller."""
from build import BASE, PAIRS, Path, np
from inputs import manifest, CONTEXTS
from tally import metrics
import csv,json,sys

def save_table(path,items):
    with path.open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=items[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(items)

def diagnostics(y,p,who,baseline,model):
    bats=np.unique(who)
    denominator=np.stack([np.bincount(y[who==i],minlength=4) for i in bats])
    draws=np.random.default_rng(360).multinomial(len(bats),[1/len(bats)]*len(bats),10000)
    draws=draws[(draws@denominator>0).all(1)]
    def hits(k):
        return np.stack([np.bincount(y[(who==i)&(p[k]==y)],minlength=4) for i in bats])
    change=hits(model)-hits(baseline)
    sampled=((draws@change)/(draws@denominator)).mean(1)
    return np.percentile(sampled,[2.5,97.5]).tolist(),len(sampled),int((change[:,3]>0).sum())

def report(g):
    raw=manifest(g)
    data=np.load(BASE/f'truth{g}.npz')
    arr=np.load(BASE/f'scores{g}.npz')
    assert np.array_equal(arr['ids'],data['ids'])
    with np.load(f'bench35/band-confirm-{g}.npz') as old:
        pred={'v33':np.array([CONTEXTS.index(int(r['encoder'])) for r in raw]),
              **{k:old[k] for k in old.files}}
    pred.update({k:arr[k].argmax(1) for k in arr.files if k!='ids'})
    y=data['y']
    who=data['who']
    score={k:metrics(y,p) for k,p in pred.items()}
    rows=[]
    for i,r in enumerate(raw):
        rows.append(dict(file=r['file'],caller=r['caller'],listener=r['listener'],context=r['context'],
                         **{k:CONTEXTS[p[i]] for k,p in pred.items()}))
    save_table(BASE/f'calls-{g}.csv',rows)
    for k in ('full','order','timed','no_gaps'):
        pair={}
        for v in ('sound','combined','sequence','ssl','order_no_mask','no_mask','no_gaps','local_order','order'):
            if k==v: continue
            pair[v],valid,n=diagnostics(y,pred,who,v,k)
            if v=='sound':
                score[k]['sleep_gains_by_caller_count']=n
                score[k]['sleep_rescued']=int(((y==3)&(pred[v]!=3)&(pred[k]==3)).sum())
                score[k]['sleep_lost']=int(((y==3)&(pred[v]==3)&(pred[k]!=3)).sum())
        score[k].update(paired_intervals=pair,draws=valid)
    print(g,score['full']['paired_intervals']['sound'],score['full']['paired_intervals']['combined'])
    by_caller=[]
    for i in np.unique(who):
        for k,p in pred.items():
            for mode,ix in [('only',who==i),('omitted',who!=i)]:
                matrix=np.bincount(4*y[ix]+p[ix],minlength=16).reshape(4,4)
                total=matrix.sum(1)
                ba=float(np.mean(matrix.diagonal()/total)) if total.min() else None
                by_caller.append(dict(caller=int(i),subset=mode,model=k,n=int(ix.sum()),ba=ba,
                      sleep_n=int(total[3]),sleep_tp=int(matrix[3,3]),sleep_fp=int(matrix[:3,3].sum()),
                      matrix=json.dumps(matrix.tolist())))
    save_table(BASE/f'callers-{g}.csv',by_caller)
    return score

if __name__=='__main__':
    path=Path(sys.argv[1] if len(sys.argv)>1 else 'data/v36')
    path.mkdir(exist_ok=True,parents=True)
    result={str(g):report(g) for g in PAIRS}
    (path/'results.json').write_text(json.dumps(result,allow_nan=False,indent=2)+'\n')
