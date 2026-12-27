"""Assemble archived test IDs and derive independent per-call descriptors."""
from pathlib import Path
from struct import unpack
import sys, csv, json
import numpy as np
from scipy.fft import dct

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'colonies'))
from design import ROSTERS,check_split,CONTEXTS
OUT=Path('bench35')
OUT.mkdir(exist_ok=True)
PAIRS={16:17,17:16,9:10,10:9}
FILES={g:Path('data/colonies')/f'{s}_to_{g}.csv' for g,s in PAIRS.items()}


def manifest(g):
    check_split((PAIRS[g],),g)
    with FILES[g].open() as f:
        return list(csv.DictReader(f))


def rows_for(groups):
    expected={int(r['file']):(g,r) for g in groups for r in manifest(g)}
    found={}
    for v in sorted({int(r['volume']) for _,r in expected.values()}):
        path=Path('raw')/f'files{v}'
        for r in json.loads((path/'rows.json').read_text()):
            if r['file'] not in expected:
                continue
            g,old=expected[r['file']]
            assert tuple(int(old[k]) for k in ['volume','caller','listener','context'])==(
                r['vol'],r['caller'],r['other'],r['code'])
            assert old['date']==r['day'] and int(r['treatment'])==g
            assert {r['caller'],r['other']}<=ROSTERS[g] and r['file'] not in found
            found[r['file']]=r
    assert set(found)==set(expected)
    rows=[found[i] for i in expected]
    assert len({r['digest'] for r in rows})==len(rows)
    return rows


def describe(x):
    q=np.quantile(x,[.1,.5,.9],axis=0)
    return np.concatenate([x.mean(0),x.std(0),q[0],q[1],q[2]])


def differences(x):
    records=[]
    for step in (1,4):
        d=x[step:]-x[:-step] if len(x)>step else x[-1:]-x[:1]
        records.extend((np.abs(d).mean(0),d.std(0)))
    n=max(1,len(x)//3)
    return np.concatenate([*records,x[-n:].mean(0)-x[:n].mean(0)])


def band_features(data, lengths):
    x=data[:,:28].astype(float)
    powered=np.exp(x*(6*np.log(10)))
    total=powered.sum(1)
    live=data[:,28]>0
    assert live.any()
    a=x[live]
    norm=powered[live]/total[live,None]
    t=np.arange(28)
    mid=norm@t
    low=np.maximum(1.e-14,norm@t**2-mid**2)**.5
    shape=np.column_stack((mid,low, norm.argmax(1), -(norm*np.log(norm)).sum(1),
                           norm.max(1),np.log(total[live]),norm[:,:4].sum(1),
                           norm[:,4:10].sum(1),norm[:,10:18].sum(1),norm[:,18:].sum(1)))
    onset=np.flatnonzero(np.diff(np.r_[0,live,0].astype(int))>0)
    end=np.flatnonzero(np.diff(np.r_[0,live,0].astype(int))<0)
    widths=end-onset
    dur=np.array(lengths,dtype=float)+19
    info=[]
    for seq in (dur,widths):
        info.extend([len(seq),sum(seq),seq.min(),seq.mean(),seq.std(),seq.max(),seq[0],seq[-1]])
    info.extend([len(x),len(a),len(x)-len(a),end[-1]-onset[0],end[-1]-onset[0]-len(a)])
    cep=dct(a,norm='ortho',axis=1)[:,:14]
    return dict(band=describe(a), delta=differences(x), cep=describe(cep),
                rhythm=np.log1p(info), envelope=np.r_[describe(shape),differences(shape)])


def spectral_features(x):
    return dict(mfcc=describe(x),motion=differences(x))


def create(which):
    data=rows_for([16,17,9,10])
    result={}
    for v in sorted({r['vol'] for r in data}):
        path=Path('raw')/f'files{v}'
        if which=='band':
            signal=np.memmap(path/'bands.f32',mode='r',dtype='<f4').reshape(-1,29)
            for r in data:
                if r['vol']==v:
                    result[r['file']]=band_features(signal[r['pos']:r['pos']+r['n']],r['lens'])
        elif which=='spec':
            from spectral import stage
            if not (Path('spectral')/f'{v}.bin').exists():
                stage(v)
            with (Path('spectral')/f'{v}.bin').open('rb') as f:
                while raw:=f.read(8):
                    ident,n=unpack('<II',raw)
                    x=np.frombuffer(f.read(n*256),dtype='<f4').reshape(n,64)
                    result[ident]=spectral_features(x.astype(float))
        print('Extracted',which,v,len(result),flush=True)
    selected=[result[r['file']] for r in data]
    views={k:np.stack([i[k] for i in selected]).astype('f') for k in selected[0]}
    assert all(np.isfinite(v).all() for v in views.values())
    np.savez(OUT/(which+'.npz'),ids=[r['file'] for r in data],**views)


def load(groups=(16,17),spec=False):
    rows=rows_for(groups)
    gx=np.array([int(r['treatment']) for r in rows])
    y=np.array([CONTEXTS.index(r['code']) for r in rows])
    views={}
    for name in (('band','spec') if spec else ('band',)):
        z=np.load(OUT/(name+'.npz'))
        pos={v:i for i,v in enumerate(z['ids'])}
        index=np.array([pos[r['file']] for r in rows])
        views.update({k:z[k][index].astype(float) for k in z.files if k!='ids'})
    return rows,gx,y,views

if __name__=='__main__':
    create(sys.argv[1])
