"""Audit archived development predictions, including the family searched in v37."""
from pathlib import Path
import csv,sys,json
import numpy as np
from datetime import datetime
D=Path('bench37')
sys.path[:0]=['tools/v36','tools/v35']
from report import save_table,manifest,CONTEXTS,diagnostics,metrics
R=D/'rnn37'
OUT=Path('bench37/report')
OUT.mkdir(parents=True,exist_ok=True)
KEYS={'past':'activity/extra_context-shrink-o0.33-T','offline':'refine/offline_0.35_o0.200_T',
      'clock':'refine/context_0.35_o0.200_T_clock','past_alt':'refine/context_0.35_o0.450_T',
      'neural':'hmm/extra_1_mlp_sample_16_o0.333','conservative':'refine/context_0.35_o0.333'}
def predictions(g):
    f=np.load(f'bench36/truth{g}.npz')
    q=np.load(f'bench36/order/order-{g}.npz')['combined']
    out={}
    for k,sub in [('net','rnn37'),('hmm','rnn37'),('experts','alt37'),('persist','alt37'),('activity','dev37'),('refine','dev37')]:
        file=k+('' if k in ('net','hmm') else '-')+str(g)+'.npz'
        with np.load(D/sub/file) as d:
            if 'ids' in d:assert np.array_equal(d['ids'].astype(int),f['ids'].astype(int))
            for name in d.files:
                if name=='ids':continue
                a=d[name]
                if k=='net':
                    for w in [0,1/3,.5]:
                        score=(1-w)*np.log(a.clip(1e-15))+w*np.log(q.clip(1e-15))
                        out[f'{k}/{name}_o{w:.3f}']=score.argmax(1)
                else:out[k+'/'+name]=a if a.ndim==1 else a.argmax(1)
    assert len(out)==3542
    return out
def sign_stats(v):
    # Under joint symmetric blockwise signs, maximum absolute standardized
    # paired shift across every recorded v37 setting. Fix sign one, by symmetry.
    n=len(v)
    z=v/np.linalg.norm(v,axis=0).clip(1e-15)
    obs=np.abs(z.sum(0))
    indices=[names.index(k) for k in KEYS.values()]
    maxima=[];raw=np.zeros(len(indices))
    for off in range(0,1<<(n-1),1024):
        j=np.arange(off,min(off+1024,1<<(n-1)))
        signs=((j[:,None]>>np.arange(n))%2)*2-1
        st=np.abs(signs@z)
        maxima.extend(st.max(1))
        raw+=(st[:,indices]>=obs[indices]-1e-10).sum(0)
    maxima=np.array(maxima)
    return {label:dict(delta_pp=float(v[:,i].sum()),wins=int((v[:,i]>1e-12).sum()),
        unadjusted=float(count/len(maxima)),maxT=float(np.mean(maxima>=obs[i]-1e-10))) for label,i,count in zip(KEYS,indices,raw)}
blocks={};reports={};callers=[];allrows=[]
for g in [16,17]:
    rows=manifest(g);t=np.load(f'bench36/truth{g}.npz')
    y=t['y'];who=t['who'];ids=t['ids']
    assert np.array_equal(ids,[int(r['file']) for r in rows])
    ar=np.load(f'bench36/scores{g}.npz')
    old={'v36':ar['full'].argmax(1),'v36_time':ar['timed'].argmax(1),'order':ar['order'].argmax(1),
      'v33':np.array([CONTEXTS.index(int(r['encoder'])) for r in rows]),
      'v35':np.load(f'bench35/band-confirm-{g}.npz')['sound']}
    table=predictions(g)
    selected={**old,**{k:table[v] for k,v in KEYS.items()}}
    assert np.array_equal(selected['past'],np.load(D/'archive'/f'batch-{g}.npz')['final'].argmax(1))
    assert np.array_equal(selected['neural'],np.load(R/f'batch-{g}.npz')['final'].argmax(1))
    reports[g]={}
    weeks=np.array([(datetime.strptime(r['date'],'%y%m%d')-datetime(2012,12,18)).days//7 for r in rows])
    for i,r in enumerate(rows):
        allrows.append(dict(file=ids[i],group=g,caller=who[i],week=weeks[i],truth=y[i],**{k:v[i] for k,v in selected.items()}))
    for k,p in selected.items():
        rec=metrics(y,p);reports[g][k]=rec
        if k not in KEYS:continue
        comp='v36_time' if k=='clock' else 'v36'
        rec['baseline']=comp
        interval,valid,wins=diagnostics(y,selected,who,comp,k)
        rec.update(caller_ci_pp=[float(i*100) for i in interval],valid=valid,more_sleep_callers=wins)
        for c in np.unique(who):
            b=who==c
            ba=lambda t:metrics(y[~b],t[~b])['ba']
            callers.append(dict(group=g,caller=c,model=k,n=b.sum(),sleep_n=(b&(y==3)).sum(),sleep_tp=(b&(y==3)&(p==3)).sum(),
              sleep_tp_ref=(b&(y==3)&(selected[comp]==3)).sum(),fp=(b&(y!=3)&(p==3)).sum(),
              fp_ref=(b&(y!=3)&(selected[comp]==3)).sum(),omit_gain_pp=100*(ba(p)-ba(selected[comp]))))
    if g==16:names=list(table)
    assert names==list(table)
    yhat=np.stack([table[k] for k in names],1)
    timed=np.array([k.endswith('clock') for k in names])
    diff=(y[:,None]==yhat).astype('b')-np.where(timed[None,:],(y==old['v36_time'])[:,None],(y==old['v36'])[:,None]).astype('b')
    for key,unit in [('caller',who),('week',weeks),('fortnight',weeks//2)]:
        for a in np.unique(unit):
            m=unit==a
            blocks.setdefault(key,{}).setdefault(int(a),np.zeros(len(names)))
            blocks[key][int(a)]+=(100/(8*np.bincount(y)[y[m]]))@diff[m]
    for k in KEYS:
        print(g,k,round(100*reports[g][k]['ba'],3),np.round(reports[g][k]['caller_ci_pp'],2),flush=True)
save_table(OUT/'predictions.csv',allrows)
save_table(OUT/'caller-check.csv',callers)
(OUT/'results.json').write_text(json.dumps(reports,indent=2,allow_nan=False)+'\n')
res={}
for k in ['caller','fortnight','week']:
    arr=np.asarray(list(blocks[k].values()))
    res[k]=dict(n=len(arr),models=sign_stats(arr))
    for arm in ['past','offline']:print(k,arm,res[k]['models'][arm],flush=True)
    (OUT/'search-sensitivity.json').write_text(json.dumps(dict(settings=len(names),blocks=res),indent=2,allow_nan=False)+'\n')
