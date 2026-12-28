"""Score the frozen predictions, checking X against the original v42 decisions."""
from pathlib import Path
import csv,json,sys
import numpy as np
sys.path.insert(0,'tools/v39')
from score39 import metrics,matrix,summarize
ROOT=Path('bench43')
EXTRA=('SD','P','U')
NAMES=('X','XR','A','G','S','B','H','D','HD')+EXTRA
def read(f):
    with f.open() as fp:return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(fp)]
def joined(folder,records,g,ref):
    with np.load(folder/f'pred{g}.npz') as p:
        ids=p['ids']
        assert len(ids)==len(set(ids))
        where={i:j for j,i in enumerate(ids)}
        idx=np.array([where[i['file']] for i in records])
        assert len(set(idx))==len(idx) and idx.min()>={1:407,2:213,8:110}[g]
        outputs={k:p['X' if k=='XR' else k][idx].argmax(1) for k in NAMES if k!='X' and k not in EXTRA}
        outputs['X']=np.array([r[ref] for r in records])
    with np.load(folder/f'follow{g}.npz') as extra:
        np.testing.assert_array_equal(ids,extra['ids'])
        outputs.update({k:extra[k][idx].argmax(1) for k in EXTRA})
    print('replay disagreement',folder,g,int((outputs['X']!=outputs['XR']).sum()))
    for i,r in enumerate(records):
        yield dict(file=r['file'],group=g,week=r.get('week',0),truth=r['truth'],
                    **{k:int(outputs[k][i]) for k in NAMES})
def evaluate(rows):
    def col(name):return np.array([r[name] for r in rows])
    group=col('group')
    week=col('week')
    y=col('truth')
    assert len(y)==len(set(col('file')))==2920
    assert (group==8).sum()==187 and np.array_equal(np.bincount(y[group!=8]),[928,427,0,1378])
    groups={g:{k:metrics(matrix(y[group==g],col(k)[group==g])) for k in NAMES} for g in (1,2)}
    summary=summarize(groups,NAMES)
    room8={}
    for k in NAMES:
        p=col(k)
        q=col('X')
        r=metrics(matrix(y[group==8],p[group==8]))
        r['feeding_sleep_mean']=float(np.mean([r['recall'][i] for i in (0,3)]))
        del r['ba']
        room8[k]=r
        m=summary[k]
        m['fixes']=int(((p==y)&(q!=y)&(group!=8)).sum())
        m['losses']=int(((p!=y)&(q==y)&(group!=8)).sum())
        assert m['correct']==summary['X']['correct']+m['fixes']-m['losses']
        m['vs_refit']={'fixes':int(((p==y)&(col('XR')!=y)&(group!=8)).sum()),
                       'losses':int(((p!=y)&(col('XR')==y)&(group!=8)).sum())}
        m['omit_week_delta']={}
        for j in sorted(set(week)-{0}):
            deltas=[]
            for g in [1,2]:
                for c in [0,1,3]:
                    test=(group==g)&(y==c)&(week!=j)
                    assert test.any()
                    deltas.append((p[test]==c).mean()-(q[test]==c).mean())
            m['omit_week_delta'][int(j)]=float(np.mean(deltas))
    return dict(groups=groups,summary=summary,room8=room8)
def run(prev,mode):
    suf='' if mode=='target' else 'no9'
    folder=ROOT/mode
    data=read(prev/suf/'extra/predictions.csv')
    rows=[]
    for g in (1,2):rows+=list(joined(folder,[r for r in data if r['group']==g],g,'X'))
    rows+=list(joined(folder,read(prev/'room8/predictions.csv'),8,(suf or 'filtered')+'_X'))
    result=evaluate(rows)
    old=json.loads((Path('data/v42')/suf/'extra/results.json').read_text())
    for g in [1,2]:
        assert result['groups'][g]['X']['matrix']==old['groups'][str(g)]['X']['matrix']
    with (folder/'predictions.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (Path('data/v43')/suf/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    for k,m in result['summary'].items():
        print(mode,k,*[round(result['groups'][g][k]['ba']*100,2) for g in [1,2]],
              round(m['mean_ba']*100,2),m['correct'],m['fixes'],m['losses'],np.diag(m['matrix']),m['sleep_fp'],
              '8:',round(result['room8'][k]['feeding_sleep_mean']*100,2),np.diag(result['room8'][k]['matrix']))
if __name__=='__main__':
    assert all((ROOT/mode/f'pred{g}.npz').exists() for g in [1,2,8] for mode in ['target','no9'])
    for mode in ['target','no9']:run(Path(sys.argv[1]),mode)
