"""Audit conditioning, ID joins, source calibration, timestamps and role-known metrics."""
import argparse
from long38 import get, prepare, L, Decoder, np, torch, Path
def audit(args):
    d=dict(np.load(args.input))
    for g in (16,17):
        train,z=get(d,33-g),get(d,g)
        assert np.intersect1d(train['ids'],z['ids']).size==0
        n=653
        prefix={k:v[:n] for k,v in z.items()}
        a,b,u=prepare(train,z)
        _,_,short=prepare(train,prefix)
        for k in u:
            torch.testing.assert_close(u[k][:n],short[k],rtol=1.e-5,atol=1.e-6)
        torch.manual_seed(38)
        model=Decoder(a['sound'].shape[1],a['h'].shape[1]).eval()
        with torch.no_grad():
            ix=torch.arange(n)
            torch.testing.assert_close(model(short,ix),model(u,ix),rtol=1.e-5,atol=1.e-6)
        rows=z['sel']
        t=d['t'][rows]
        ix=t.searchsorted(t,side='left')[:,None]-np.arange(1,L+1)
        assert np.all(ix.clip(min=0)==z['ix'])
        assert np.all(t[z['ix']][ix>=0]<np.broadcast_to(t[:,None],ix.shape)[ix>=0])
        print('verified strict history and source-only prefix',g,len(rows),flush=True)
        if args.prefix_only:continue
        with np.load(args.out/f'p{g}.npz') as f:
            assert (f['ids']==d['ids'][rows]).all()
            assert set(f.files)=={'ids','ssl','supervised','source'}
            keep=d['known'][rows]
            y=d['y'][rows[keep]]
            for k in ('source','supervised','ssl'):
                p=f[k]
                assert p.shape==(len(rows),4) and np.isfinite(p).all()
                np.testing.assert_allclose(p.sum(1),1.,atol=1e-6)
                pred=p[keep].argmax(1)
                m=np.bincount(4*y+pred,minlength=16).reshape(4,4)
                print(g,k,round(100*(m.diagonal()/m.sum(1)).mean(),4),m[3,3],m[:3,3].sum(),m[0,3],m.tolist())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,default=Path('audit37/cohort.npz'))
    p.add_argument('--out',type=Path,default=Path('bench38/transform'))
    p.add_argument('--prefix-only',action='store_true')
    audit(p.parse_args())
