"""Create deterministic acoustic views. No recording metadata or labels are features."""
from pathlib import Path
import sys, json, csv
import numpy as np
from scipy.fft import idct
from scipy.special import softmax
from scipy.spatial.distance import pdist, squareform
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'four'))
from mixture import Mixture, component_logp
from inventory import LABELS

ROOT = Path('data/four')


def manifest():
    with (ROOT/'call.csv').open() as fh:
        return list(csv.DictReader(fh))


def load(root=Path('raw')):
    targets = manifest()
    wanted = {int(row['file']):row for row in targets}
    rows, background, inputs, seen = [], [], {}, set()
    for v in range(201,211):
        path = root/f'files{v}'
        inputs[v] = np.memmap(path/'mfcc.f32', mode='r', dtype='<f4').reshape(-1,64)
        for r in json.loads((path/'rows.json').read_text()):
            if r['digest'] in seen:
                continue
            seen.add(r['digest'])
            if r['treatment'] not in ('9','10'):
                continue
            if r['caller'] < 0 and r['other'] < 0:
                background.append(r)
            elif r['file'] in wanted:
                old = wanted[r['file']]
                assert (r['vol'],r['day'],r['caller'],r['other'],r['code']) == (
                    int(old['volume']),old['date'],int(old['caller']),int(old['listener']),int(old['context']))
                rows.append(r)
    assert len(rows)==2130 and len(background)==7426
    assert [r['file'] for r in rows]==list(wanted)
    assert not {r['digest'] for r in rows} & {r['digest'] for r in background}
    def read(v,i,n):
        return inputs[v][i:i+n]
    return rows, background, read


def describe(x, lens):
    # These rows consist exclusively of voiced 20 ms MFCC frames, at 1 ms hops.
    # Keep silence and annotation start/end positions out of the classifier.
    x = x.astype(float)
    t = np.array(lens) + 19.
    assert len(x) == sum(lens)
    q = np.quantile(x,[.1,.5,.9],axis=0)
    timbre = np.r_[x.mean(0), x.std(0), q.ravel()]
    diffs = []
    for k in (1,8,32):
        d = x[k:]-x[:-k] if len(x)>k else x[-1:]-x[:1]
        diffs.extend([np.abs(d).mean(0), d.std(0)])
    change = np.concatenate(diffs)
    thirds = np.array_split(x, 3) if len(x)>=3 else [x[:1],x[:1],x[-1:]]
    means = np.array([z.mean(0) for z in thirds])
    moving = np.r_[means.ravel(), means[2]-means[0], means[1]-.5*(means[0]+means[2])]
    # Approximate log-mel envelope from the retained coefficients, in their
    # original order. Quantities below describe each recording independently.
    mel = idct(x, n=128, norm='ortho', axis=1)[:, 4:100]
    distribution = softmax(mel,axis=1)
    pos = np.arange(mel.shape[1])
    centroid = distribution @ pos
    spread = np.sqrt(np.maximum(0,distribution @ (pos**2)-centroid**2))
    peak = mel.argmax(1)
    entropy = -(distribution*np.log(np.maximum(distribution,1e-15))).sum(1)
    measures = np.column_stack([x[:,:10],peak,centroid,spread,entropy,mel.max(1)])
    across = np.column_stack([measures.mean(0),measures.std(0),
                              *np.quantile(measures,[.1,.5,.9],axis=0)])
    pulse = np.log1p([len(t),sum(t),t.min(),t.mean(),t.std(),t.max(),t[0],t[-1],
                      *np.quantile(t,[.25,.5,.75]),t.std()/t.mean()])
    return timbre, change, moving, across.ravel(), pulse


def fisher(x, mixture):
    # First and second order deviations from the independent background model.
    w, mu, v = mixture
    r = softmax(component_logp(x,mixture),axis=1)
    cnt = r.sum(0)[:,None]
    a = r.T @ x
    b = r.T @ np.square(x)
    v = np.maximum(v, 1e-8)
    first = (a-cnt*mu) / np.sqrt(v)
    second = ((b-2*mu*a+cnt*mu**2)/v-cnt)/np.sqrt(2.)
    z = np.column_stack([first,second])/np.sqrt(w[:,None])
    z = np.sign(z)*np.sqrt(np.abs(z))
    return z.ravel()/max(1e-10,np.linalg.norm(z))


def extract(rows, background, read, held=None):
    # Leave out the held caller in both roles in all learned normalization.
    if held is not None:
        background = [r for r in background if held not in (-r['caller'],-r['other'])]
    assert len({r['file'] for r in rows+background}) == len(rows)+len(background)
    mix = Mixture(background, rows, read)
    assert mix.count == 3900
    views = list(zip(*(describe(x,r['lens']) for r,x in zip(rows,mix.x))))
    arrays = [np.stack(group) for group in views]
    arrays.append(np.stack([fisher(x,mix.ubm) for x in mix.x]))
    # Scale continuous features using only a deterministic sample of separate
    # background recordings, never the call or caller being predicted.
    rng = np.random.default_rng(348)
    reference = [background[i] for i in rng.choice(len(background), min(len(background),1000),replace=False)]
    refview = list(zip(*(describe(read(r['vol'],r['offset'],sum(r['lens'])),r['lens']) for r in reference)))
    for i, group in enumerate(refview):
        z = np.stack(group)
        # The reference supplies scales only. RBF distances are shift invariant.
        arrays[i] /= np.maximum(z.std(0),.0001)
    assert all(np.isfinite(v).all() for v in arrays)
    return arrays, mix


def kernels(xs):
    # Similarity scales are fixed. No median-distance heuristic on the test set.
    timbre,change,trajectory,shape,rhythm,fisher_view = xs
    def dist(x):
        return squareform(pdist(x,'sqeuclidean'))/x.shape[1]
    t,d,m,s,r = map(dist, [timbre,change,trajectory,shape,rhythm])
    f = np.clip(fisher_view.astype(float) @ fisher_view.astype(float).T,-1,1)
    joint = .35*t+.2*d+.15*m+.2*s+.10*r
    return {'spectrum':np.exp(-.38*t), 'motion':np.exp(-.35*d),
            'contour':np.exp(-.3*m), 'shape':np.exp(-.35*s),
            'timing':np.exp(-.25*r), 'fisher':f,
            'smooth':np.exp(-.08*joint), 'local':np.exp(-.85*joint),
            'mixed':.65*np.exp(-.35*joint)+.35*f}
