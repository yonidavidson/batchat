"""Compare locked predictions to the previously evaluated v41 call lists."""
from pathlib import Path
import csv,json,sys
import numpy as np
sys.path.insert(0,'tools/v39')
from score39 import metrics,matrix,summarize
def run(folder,extra=False):
    suffix='extra' if extra else ''
    primary='J' if extra else 'F'
    reference='L' if extra else 'M'
    P=Path('bench42')/folder/suffix
    OUT=Path('data/v42')/folder/suffix
    print(folder or 'Filtered')
    OUT.mkdir(exist_ok=True,parents=True)
    assert all((P/f'probs{g}.npz').exists() for g in [1,2])
    with (Path('bench42' if extra else 'bench41')/folder/'predictions.csv').open() as f:old=list(csv.DictReader(f))
    assert len(old)==len(set(r['file'] for r in old))==2733
    baseline=json.loads((Path('data/v42' if extra else 'data/v41')/folder/'results.json').read_text())
    reports={}; audit=[]; weekly={}
    for g in [1,2]:
        ref=[r for r in old if int(r['group'])==g]
        y=np.array([int(r['truth']) for r in ref])
        w=np.array([int(r['week']) for r in ref])
        assert set(y)=={0,1,3}
        z=dict(np.load(P/f'probs{g}.npz'))
        ids=z.pop('ids')
        pos={v:i for i,v in enumerate(ids)}
        idx=np.array([pos[int(r['file'])] for r in ref])
        assert (np.diff(idx)>0).all() and min(idx)>={1:407,2:213}[g]
        with np.load(Path('bench40')/f'target{g}.npz') as x:assert np.array_equal(x['ids'],ids)
        pr={}
        for k,v in z.items():
            assert v.shape==(len(ids),4) and np.isfinite(v).all()
            pr[k]=v[idx].argmax(1)
        np.testing.assert_array_equal(pr[primary],[int(r[primary]) for r in ref])
        np.testing.assert_array_equal(pr[reference],[int(r[reference]) for r in ref])
        reports[g]={k:metrics(matrix(y,v)) for k,v in pr.items()}
        assert reports[g][primary]['matrix']==baseline['groups'][str(g)][primary]['matrix']
        weekly[g]={int(t):{k:matrix(y[w==t],v[w==t]).tolist() for k,v in pr.items()} for t in np.unique(w)}
        for i,r in enumerate(ref):
            audit.append(dict(file=r['file'],group=g,week=w[i],truth=y[i],**{k:v[i] for k,v in pr.items()}))
    summary=summarize(reports,pr)
    omit={}
    for t in sorted(set(weekly[1])|set(weekly[2])):
        drop={g:{k:metrics(np.array(reports[g][k]['matrix'])-np.array(weekly[g].get(t,{}).get(k,np.zeros((4,4),int)))) for k in pr} for g in [1,2]}
        score=summarize(drop,pr)
        omit[t]={k:100*(score[k]['mean_ba']-score[primary]['mean_ba']) for k in pr if k!=primary}
    for k,m in summary.items():
        changes=[v[k] for v in omit.values()] if k!=primary else [0]
        print(k,*[round(100*reports[g][k]['ba'],3) for g in [1,2]],round(100*m['mean_ba'],3),
            m['correct'],m['sleep_tp'],m['sleep_fp'],np.diag(m['matrix']),round(min(changes),2),round(max(changes),2))
    with (P/'predictions.csv').open('w') as f:
        write=csv.DictWriter(f,list(audit[0]));write.writeheader();write.writerows(audit)
    out=dict(groups=reports,summary=summary,scored=len(audit),leave_one_week_out_delta_pp=omit)
    (OUT/'results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    (OUT/'weeks.json').write_text(json.dumps(weekly,separators=(',',':'))+'\n')
if __name__=='__main__':
    for folder in ('','no9'):run(folder,'--extra' in sys.argv)
