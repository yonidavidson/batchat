"""Post-score diagnostics, not candidates for model selection."""
from pathlib import Path
import csv, json, sys
from itertools import product
import numpy as np
sys.path.insert(0,'tools/v39')
from score39 import matrix,metrics,summarize
P=Path('bench41')
OUT=Path('data/v41')

def rows(path):
    with path.open() as f:return list(csv.DictReader(f))

def main():
    tests=rows(P/'predictions.csv')
    ch={int(r['FileID']):int(r['Recording channel']) for r in rows(Path('bench39/source/FileInfo.csv'))
        if r['Treatment ID'] in ('1','2')}
    result=json.loads((OUT/'results.json').read_text())
    groups={}; channel={}; paired={}
    for k in result['summary']:
        def ok(r,m):return r[m]==r['truth']
        paired[k]=[[sum(ok(r,'C10')==i and ok(r,k)==j for r in tests) for j in range(2)] for i in range(2)]
    for g in (1,2):
        ref=[r for r in tests if int(r['group'])==g]
        y=np.array([int(r['truth']) for r in ref])
        z=dict(np.load(P/f'probs{g}.npz'))
        ids=z.pop('ids')
        index={v:i for i,v in enumerate(ids)}
        idx=np.array([index[int(r['file'])] for r in ref])
        n={1:407,2:213}[g]
        mic=np.array([ch[i] for i in ids])
        key=max(np.unique(mic[:n]),key=lambda v:z['N'][:n][mic[:n]==v,0].mean())
        flag=mic[idx]==key
        channel[g]=dict(assigned=int(key),by_context=np.bincount(y[flag],minlength=4).tolist(),
                        other=np.bincount(y[~flag],minlength=4).tolist())
        w=dict(C10=2,N=2,Q=2,R=2,T=1)
        def drop(keys):
            weights={k:v for k,v in w.items() if k not in keys}
            s=sum(wt*np.log(z[k][idx].clip(1.e-14)) for k,wt in weights.items())/sum(weights.values())
            return (s+np.log([1.6,1,.75,1])).argmax(1)
        np.testing.assert_array_equal(drop([]),z['F'][idx].argmax(1))
        pred={'minus_N':drop(['N']),'minus_Q':drop(['Q']),'minus_both':drop(['N','Q'])}
        # A recording setup shortcut, incapable of distinguishing protest or threat.
        pred['channel_rule']=np.where(flag,0,3)
        s=np.log(z['U'][idx].clip(1.e-14))
        s[:,0]+=np.where(flag,-2.5,3.5)
        pred['reversed_M']=s.argmax(1)
        groups[g]={k:metrics(matrix(y,v)) for k,v in pred.items()}
    summary=summarize(groups,pred)
    delta=[a['F']['ba']-a['C10']['ba'] for a in result['groups'].values()]
    flips=[sum(a*b for a,b in zip(sign,delta))/2 for sign in product((-1,1),repeat=2)]
    p=sum(abs(a)>=abs(sum(delta)/2)-1.e-12 for a in flips)/len(flips)
    report=dict(groups=groups,summary=summary,channel=channel,paired_correctness=paired,
                colony_sign_flip=dict(differences=delta,permutations=flips,two_sided=p))
    (OUT/'diagnostics.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print('Additional controls',channel,'colony sign flip',p)
    for k,z in summary.items():
        print(k,*[round(groups[g][k]['ba']*100,3) for g in [1,2]],round(z['mean_ba']*100,3),np.diag(z['matrix']))
if __name__=='__main__':main()
