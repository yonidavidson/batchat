"""Vary calibration size while keeping exactly the same subsequent test rows."""
from week36 import *
from models import balanced

def curve(g):
    src=33-g
    rec,rows=patch.manifest(ROOT,(16,17))
    gx=np.array([r[1] for r in rec])
    data,stamps=embed(rec,src)
    seconds=np.array([(datetime.strptime(t,'%y%m%d%H%M%S')-datetime(2010,1,1)).total_seconds()
                      for t in stamps])
    train,test=gx==src,gx==g
    y=np.array([patch.LABELS.index(r['context']) for r in rows[src]])
    source={k:u[train] for k,u in data.items()}
    v,seq_a,x=prepare(source,seconds[train])
    a=cohort(source,seconds[train])
    target={k:u[test] for k,u in data.items()}
    outcome={}
    end=512
    for n in (32,128,512):
        _,seq_b,z=prepare(target,seconds[test],v,n)
        b=cohort(target,seconds[test],n)
        q=patch.outputs(seq_a,{k:u[end:] for k,u in seq_b.items()},y)['combined']
        p=seq.lda(x,y,z[end:])
        sound=np.mean([balanced(a[k],y,b[k][end:]) for k in BANDS],axis=0)
        outcome[str(n)]={'order':q.argmax(1),'full':seq.pool(p,q).argmax(1),'sound':sound.argmax(1)}
    gold=np.array([patch.LABELS.index(r['context']) for r in rows[g][end:]])
    models={n:{k:metrics(gold,p) for k,p in res.items()} for n,res in outcome.items()}
    for n,values in models.items():
        print(g,n,len(gold),[round(100*values[k]['ba'],2) for k in ['sound','order','full']],flush=True)
    return str(g),models

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as workers:
        values=dict(workers.map(curve,[16,17]))
    (build.BASE/'references.json').write_text(json.dumps(values,indent=2,allow_nan=False)+'\n')
