"""Fast numerical checks for the reference implementation and exported predictions."""
from pathlib import Path
import csv
import json
import sys
import numpy as np


def verify_algorithm():
    from mixture import component_logp,stats,adapt,fit_ubm,Mixture
    from scipy.stats import multivariate_normal
    from scipy.special import logsumexp
    from neural import embed,probe
    rng=np.random.default_rng(17)
    dim=7
    model=(np.array([.35,.65]),rng.normal(size=(2,dim)),rng.uniform(.3,2,size=(2,dim)))
    x=rng.normal(size=(150,dim))
    expected=np.column_stack([multivariate_normal.logpdf(x,mean=m,cov=v)+np.log(w) for w,m,v in zip(*model)])
    np.testing.assert_allclose(component_logp(x,model)-.5*dim*np.log(2*np.pi),expected,atol=1e-8)
    data=[rng.normal(i%4,.8,(30+i,dim)) for i in range(16)]
    g=Mixture.__new__(Mixture)
    g.ubm=fit_ubm(rng.normal(size=(800,dim)).astype('f'))
    g.x=data
    ss=[stats(r,g.ubm) for r in data]
    g.ss=tuple(np.stack(s) for s in zip(*(v[0] for v in ss)))
    g.logp=np.array([v[1] for v in ss])
    ids=np.arange(len(data))
    truth=ids%4
    predictions=g.classify(truth,ids,ids,loo=True)
    for i in ids:
        scores=[]
        for k in range(4):
            remaining=np.concatenate([d for j,d in enumerate(data) if j!=i and truth[j]==k])
            summary,ll=stats(remaining,g.ubm)
            params=adapt(g.ubm,summary)
            np.testing.assert_allclose(params[0].sum(),1)
            assert params[2].min()>0
            scores.append(logsumexp(component_logp(data[i],params),axis=1).sum())
        assert np.argmax(scores)==predictions[i]
    raw,latent,vec,n=embed(data,[(x,np.ones(len(x),bool))],6)
    assert n==138 and vec.shape==(16,81)
    assert probe(vec,truth,ids[:12],ids[12:],.001).shape==(4,)
    print('Density check, brute-force leave-one-out refits, encoder and probe passed.')


def verify_report(root):
    def read(mode):
        return json.loads((root/(mode+'.json')).read_text())
    call,caller=read('call'),read('caller')
    assert call['counts']==caller['counts']
    modes={**call['reports'],**caller['reports']}
    keep={}
    for name,report in modes.items():
        with (root/(name+'.csv')).open() as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==len(set(r['file'] for r in rows))==report['n']
        labels=call['labels']
        keep[name]={r['file']:(r['caller'],r['listener'],r['context']) for r in rows}
        for method,value in report['metrics'].items():
            if not isinstance(value,dict):continue
            matrix=np.zeros((4,4),dtype=int)
            for r in rows:
                matrix[labels.index(int(r['context'])),labels.index(int(r[method]))]+=1
            assert matrix.tolist()==value['matrix']
            assert abs(np.mean(matrix.diagonal()/matrix.sum(1))-value['ba'])<1e-12
        for fold in report['folds']:
            assert fold['syllables']==3900
            if name=='caller':
                bat=str(fold['held'])
                assert fold['test']==sum(r['caller']==bat for r in rows)
                assert fold['training']==sum(bat not in (r['caller'],r['listener']) for r in rows)
            else:assert fold['training']==len(rows)-1
        print(name,report['n'],[(k,round(float(d['ba'])*100,2)) for k,d in report['metrics'].items() if isinstance(d,dict)])
    assert keep['call']==keep['caller']
    if 'restricted' in keep:
        assert keep['restricted']=={k:v for k,v in keep['call'].items() if int(v[0]) in call['threshold_group']}
    print('All paired files, callers, fold counts and confusion matrices verified.')


if __name__=='__main__':
    if len(sys.argv)==1: verify_algorithm()
    else: verify_report(Path(sys.argv[1]))
