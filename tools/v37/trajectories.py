"""Extract per-call spectral trajectories and modulation without metadata.

Run from a batchat checkout with frozen v35/v36 artifacts available.
"""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.ndimage import gaussian_filter1d


def describe(z):
    return np.r_[z.mean(0),z.std(0),*np.quantile(z,[.1,.5,.9],axis=0)]


def changes(x):
    vals=[]
    for k in (1,5,20):
        d=(x[k:]-x[:-k]) if len(x)>k else x[-1:]-x[:1]
        vals.extend([abs(d).mean(0),d.std(0)])
    return np.concatenate(vals)


def acoustic(data):
    x=data[:,:28].astype(float)
    live=data[:,28]>0
    power=10**(6*x)
    energy=power.sum(1)
    power/=energy[:,None]
    e=np.log(energy)
    centroid=power@np.arange(28)
    spread=np.sqrt(np.maximum(0.,power@(np.arange(28)**2)-centroid**2))
    entropy=-(power*np.log(power)).sum(1)
    flux=np.r_[0.,np.abs(np.diff(power,axis=0)).sum(1)]
    rough=np.sum(abs(np.diff(power,axis=1)),axis=1)
    bands=np.log(np.column_stack([power[:,i:j].sum(1) for i,j in [
        (0,2),(2,5),(5,10),(10,16),(16,22),(22,28)]]))
    contour=np.column_stack([e,centroid,spread,entropy,flux,rough,bands])
    # Quiet-frame spectrum and contrast to loud frames characterize local
    # backgrounds. They may capture chamber conditions and require controls.
    n=max(1,len(x)//5)
    order=np.argsort(e)
    quiet=x[order[:n]]
    loud=x[order[-n:]]
    contrast=loud.mean(0)-quiet.mean(0)
    background=np.r_[quiet.mean(0),quiet.std(0),contrast,x.min(0)]
    # Relative spectral shape after removing each call's noise floor.
    dry=np.maximum(0,x-np.median(quiet,axis=0))
    signal=np.r_[dry[live].mean(0),dry[live].std(0),np.quantile(dry[live],.9,axis=0)]
    # Slow and fast variation in energy and shape across the call.
    variation=[]
    for lag in (2.,8.,24.):
        sm=gaussian_filter1d(contour,lag,axis=0,mode='nearest')
        variation.append((sm-contour).std(0))
    edges=np.diff(np.r_[0,live.astype(int),0])
    widths=np.flatnonzero(edges<0)-np.flatnonzero(edges>0)
    variation.append(np.r_[len(x),live.mean(),len(widths),widths.mean(),widths.std(),widths.max()])
    return dict(back=background,dry=signal,texture=describe(contour),motion=changes(contour),
                modulation=np.concatenate(variation),active=describe(contour[live]))


def run(pair,out):
    groups=(16,17) if pair=='juvenile' else (9,10)
    idlist={g:np.load(f'bench36/truth{g}.npz')['ids'] for g in groups}
    ids=np.concatenate(list(idlist.values()))
    lookup={int(k):i for i,k in enumerate(ids)}
    assert len(lookup)==len(ids)
    result={}
    done=set()
    volumes=range(210,222) if pair=='juvenile' else range(201,211)
    for v in volumes:
        sub=Path('raw')/f'files{v}'
        x=np.memmap(sub/'bands.f32',dtype='<f4',mode='r').reshape(-1,29)
        for r in json.loads((sub/'rows.json').read_text()):
            if r['file'] not in lookup:
                continue
            i=lookup[r['file']]
            assert i not in done
            done.add(i)
            values=acoustic(x[r['pos']:r['pos']+r['n']])
            if not result:
                result={k:np.empty((len(ids),len(v)),dtype='f') for k,v in values.items()}
            for k,v in values.items():
                result[k][i]=v
    assert len(done)==len(ids) and all(np.isfinite(v).all() for v in result.values())
    out.mkdir(parents=True,exist_ok=True)
    np.savez(out/f'acoustic-{pair}.npz',ids=ids,**result)
    print(pair,len(ids),{k:v.shape[1] for k,v in result.items()})


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--pair',choices=['juvenile','adult'],default='juvenile')
    p.add_argument('--out',type=Path,default=Path('bench37'))
    run(**vars(p.parse_args()))
