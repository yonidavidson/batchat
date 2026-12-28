"""Locked transfer and channel ablations. No summer behavior table is loaded."""
import sys,csv
from pathlib import Path
sys.path.insert(0,'tools/v40')
import context40 as c
from transfer40 import temperature
import numpy as np
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression

P=Path('bench41')

def adults():
    fits=[]; ids=set(); hashes=set()
    for g,file in [(9,P/'older9.npz'),(10,c.P/'adult10.npz')]:
        with np.load(file) as a:
            d={k:a[k] for k in c.KEYS+['t','y','digest','ids','other','caller','g']}
        assert (d['g']==g).all() and len(set(d['ids']))==len(d['ids'])==len(set(d['digest']))
        for role in ('other','caller'):
            assert not set(abs(d[role])).intersection(range(101,121))
        assert ids.isdisjoint(d['ids']) and hashes.isdisjoint(d['digest'])
        ids.update(d['ids']); hashes.update(d['digest'])
        keep=d['y']>=0
        x=c.features(d)
        m=[(view,c.learn(x[view][keep],d['y'][keep],kind))
           for view in ('local','wide') for kind in ('logit','0.55')]
        fits.append(m)
        print('R source',g,len(keep),np.bincount(d['y'][keep]),flush=True)
    return fits,ids,hashes

def bonus(p,x):
    z=np.log(p.clip(1e-14))
    z[:,0]+=x
    return softmax(z,axis=1)

def apply(d,n,fits,scores,channel):
    x=c.features(d,ref=n)
    def adult(fit):
        logit=np.mean([m.decision_function(x[view]) for view,m in fit],axis=0)
        return temperature(logit,d['t'],n,.5)
    p=dict(scores)
    p['R']=np.mean([adult(fit) for fit in fits],axis=0)
    weights=dict(C10=2,N=2,Q=2,R=2,T=1)
    joint=sum(w*np.log(p[k].clip(1e-14)) for k,w in weights.items())/sum(weights.values())
    p['U']=softmax(joint,1)
    p['F']=softmax(joint+np.log([1.6,1.,.75,1.]),1)
    # Secondary arms ONLY. Identify the channel using the unscored calibration week.
    ch=channel[:n]
    unique=np.unique(ch)
    assert len(unique)==2 and np.isin(channel,unique).all()
    key=max(unique,key=lambda v:p['N'][:n,0][ch==v].mean())
    p['M']=bonus(p['U'],np.where(channel==key,3.5,-2.5))
    a=np.column_stack([x['sound'],x['activity']])
    clf=LogisticRegression(C=.01,class_weight='balanced',max_iter=600).fit(a[:n],ch==key)
    p['D']=bonus(p['F'],clf.decision_function(a).clip(-3,3))
    print('Channel selected during calibration',key,flush=True)
    return p

def main():
    fits,ids,hashes=adults()
    with open('bench39/source/FileInfo.csv') as f:
        ch={int(r['FileID']):int(r['Recording channel']) for r in csv.DictReader(f)
            if r['Treatment ID'] in ('1','2')}
    for g in (1,2):
        d=c.summer(g)
        assert ids.isdisjoint(d['ids']) and hashes.isdisjoint(d['digest'])
        ids.update(d['ids']); hashes.update(d['digest'])
        n=int(d['t'].searchsorted(d['t'][0]+604800))
        assert n=={1:407,2:213}[g]
        channel=np.array([ch[i] for i in d['ids']])
        scores={}
        for k,path in [('C10',c.P/f'probs{g}.npz'),('N',P/f'neural/p{g}.npz'),
                       ('Q',P/f'neural/q{g}.npz'),('T',P/f'trees/p{g}.npz')]:
            with np.load(path) as a:
                assert np.array_equal(a['ids'],d['ids'])
                z=a['C10' if k=='C10' else 'p'].astype(float)
                np.testing.assert_allclose(z.sum(1),1,atol=1.e-6)
                scores[k]=z/z.sum(1,keepdims=True)
        res=apply(d,n,fits,scores,channel)
        end=n+512
        sub={k:v[:end] for k,v in d.items()}
        sub['t']=sub['t']+17291
        prefix=apply(sub,n,fits,{k:v[:end] for k,v in scores.items()},channel[:end])
        for k,z in res.items():
            assert z.shape==(len(channel),4) and np.isfinite(z).all() and np.min(z)>=0
            np.testing.assert_allclose(z.sum(1),1,atol=1.e-6)
            np.testing.assert_allclose(prefix[k],z[:end],atol=1.e-7,rtol=1.e-6)
            np.testing.assert_array_equal(prefix[k].argmax(1),z[:end].argmax(1))
        np.savez(P/f'probs{g}.npz',ids=d['ids'],**res)
        print('Checked',g,len(channel),list(res),flush=True)
if __name__=='__main__':main()
