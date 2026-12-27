from inputs import OUT,manifest,CONTEXTS
import sys
import numpy as np

def metrics(y,p):
    cm=np.bincount(4*y+p,minlength=16).reshape(4,4)
    recalls=cm.diagonal()/cm.sum(1)
    return dict(ba=recalls.mean(),matrix=cm.tolist(),recall=recalls.tolist(),
                correct=int(cm.trace()),sleep_tp=int(cm[3,3]),
                sleep_fp=int(cm[:3,3].sum()),sleep_precision=float(cm[3,3]/max(cm[:,3].sum(),1)))


def count(b,d):
    m=metrics(b,d)
    return ' '.join(f'{x*100:4.1f}' for x in [m['ba'],*m['recall']])+'  %4d %3d'%(m['sleep_tp'],m['sleep_fp'])


def eval_scores(v,groups=(16,17)):
    y={g: np.array([CONTEXTS.index(int(r['context'])) for r in manifest(g)]) for g in groups}
    print('model'.ljust(21),' | '.join('BA   food prot perc sleep  TP   FP' for _ in groups))
    for name in ['source','z','rank']:
        paths={g:OUT/f'{v}-{g}-{name}.npz' for g in groups}
        if not all(p.exists() for p in paths.values()):
            continue
        arr={g:np.load(p) for g,p in paths.items()}
        for key in arr[groups[0]].files:
            print((name+'_'+key).ljust(21),' | '.join(count(y[g],arr[g][key].argmax(1)) for g in groups))

if __name__=='__main__':
    eval_scores(sys.argv[1],(9,10) if 'adult' in sys.argv[1] else (16,17))
