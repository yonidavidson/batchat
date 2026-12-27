"""Replay the pilot's empirical transition rule after each trained NN and two order blends."""
import numpy as np
import csv,argparse
from pathlib import Path
from scipy.special import softmax

BASE=Path('bench36')
BINS=np.array([10,60,300,1800,7200,21600])
STRENGTH=.25

def conditional(source_i,source_d,y):
    prev=source_i[:,0]
    age=source_d[:,0]
    freq=np.bincount(y)/len(y)
    group=np.searchsorted(BINS,age)
    transitions=[]
    for i in range(len(BINS)+1):
        idx=(group==i)&np.isfinite(age)
        counts=np.bincount(4*y[prev[idx]]+y[idx],minlength=16).reshape(4,4)
        transitions.append((counts+10*freq)/(counts.sum(1,keepdims=True)+10))
    return freq,np.array(transitions)

def posterior(raw,ix,d,freq,transitions):
    # Vectorized over models. All temporal input indices are strictly earlier.
    age=np.searchsorted(BINS,d[:,0])
    previous=ix[:,0]
    assert ((previous<np.arange(len(ix)))|~np.isfinite(d[:,0])).all()
    output=np.empty_like(raw)
    evidence=np.empty_like(raw)
    for i,j in enumerate(previous):
        last=evidence[j]@transitions[age[i]] if np.isfinite(d[i,0]) else freq
        out=raw[i]*(last/freq)**STRENGTH
        weight=out*freq
        evidence[i]=weight/weight.sum(-1,keepdims=True)
        output[i]=out/out.sum(-1,keepdims=True)
    return output

def calculate(source,test,out):
    with np.load(out/f'net{test}.npz') as net:
        names=net.files
        q=np.load(BASE/'order'/f'order-{test}.npz')['combined']
        names2=[]
        raw=[]
        for name in names:
            p=net[name]
            for weight in (0,1/3,.5):
                names2.append(f'{name}_o{weight:.3f}')
                raw.append(softmax((1-weight)*np.log(p.clip(1.e-15))+weight*np.log(q.clip(1.e-15)),1))
    del q
    a=np.load(BASE/f'features{source}.npz')
    b=np.load(BASE/f'features{test}.npz')
    y=np.load(BASE/f'truth{source}.npz')['y']
    prior,trans=conditional(a['ix'],a['d'],y)
    probs=posterior(np.stack(raw,1),b['ix'],b['d'],prior,trans)
    np.savez(out/f'hmm{test}.npz',**{k:probs[:,j].astype('f') for j,k in enumerate(names2)})
    return dict(zip(names2,probs.argmax(2).T))

def run(out):
    answers={g:calculate(33-g,g,out) for g in (16,17)}
    actual={g:np.load(BASE/f'truth{g}.npz')['y'] for g in answers}
    rows=[]
    for k in answers[16]:
        if k not in answers[17]: continue
        row=dict(name=k)
        for g in [16,17]:
            cm=np.bincount(4*actual[g]+answers[g][k],minlength=16).reshape(4,4)
            row[f'ba_{g}']=np.mean(np.diag(cm)/cm.sum(1))
            row[f'sleep_tp_{g}']=cm[3,3]
            row[f'sleep_fp_{g}']=cm[:3,3].sum()
            for label,n in zip(('food','protest','perch'),np.diag(cm)[:3]):
                row[f'{label}_{g}']=n
        row['mean_ba']=(row['ba_16']+row['ba_17'])/2
        rows.append(row)
    rows.sort(key=lambda r:-r['mean_ba'])
    with (out/'hmm.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for mode in ('all','hits','strict'):
        matches=[r for r in rows if mode=='all' or (r['sleep_tp_16']>=2815 and r['sleep_tp_17']>=4216
                    and (mode=='hits' or (r['sleep_fp_16']<=78 and r['sleep_fp_17']<=237)))]
        print(mode,len(matches))
        for r in matches[:5]:
            print(*[round(float(v),4) if isinstance(v,float) else v for v in r.values()])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('bench37/rnn37'))
    run(p.parse_args().out)
