"""Filtered source colony 9. Apply the unchanged v37 frontend to every available context.

Exclude any interaction involving either participant from the summer ID range
before feature extraction, including ambiguous roles and background events.
Run in the repository root with raw/files201 through raw/files210 containing
rows.json and mfcc.f32 from tools/four/colony_volumes.py. Use --volume for
separate shards, then --merge to combine them. Never use role, identity or
absolute time as a predictor. Class -1 is outside the four scored contexts.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,'tools/v37')
from extract import CLASSES, WIDTH, ORIGIN, describe


def extract(folder, volume):
    rows = json.loads((folder/'rows.json').read_text())
    frames = np.memmap(folder/'mfcc.f32', mode='r', dtype='<f4').reshape(-1, 64)
    assert sum(sum(r['lens']) for r in rows) == len(frames)
    use = [r for r in rows if int(r['treatment']) == 9 and
           all(not 101 <= abs(r[k]) <= 120 for k in ('caller','other'))]
    outputs = {k: np.empty((len(use), n), dtype=np.float32) for k,n in WIDTH.items()}
    for i,r in enumerate(use):
        assert r['vol'] == volume and r['caller']*r['other'] > 0
        assert abs(r['caller']) != abs(r['other'])
        start = r['offset']
        block = frames[start:start+sum(r['lens'])]
        for k,value in zip(WIDTH,describe(block,r['lens'])):
            outputs[k][i] = value
    times = [datetime.strptime(r['day'] + r['time'],'%y%m%d%H%M%S') for r in use]
    outputs.update(
        ids=np.array([r['file'] for r in use],dtype='i8'),
        g=np.full(len(use),9,dtype='i4'),
        known=np.array([r['caller']>0 for r in use]),
        t=np.array([(t-ORIGIN).total_seconds() for t in times],dtype='i8'),
        y=np.array([CLASSES.index(r['code']) if r['code'] in CLASSES else -1 for r in use],dtype='i4'),
        code=np.array([r['code'] for r in use],dtype='i4'),
        caller=np.array([r['caller'] for r in use],dtype='i4'),
        other=np.array([r['other'] for r in use],dtype='i4'),
        digest=np.array([r['digest'] for r in use],dtype='S64'))
    assert all(np.isfinite(outputs[k]).all() for k in WIDTH)
    return outputs


def merge(parts):
    data = {k:np.concatenate([d[k] for d in parts]) for k in parts[0]}
    order = np.lexsort((data['ids'],data['t']))
    data = {k:v[order] for k,v in data.items()}
    assert len(np.unique(data['ids'])) == len(np.unique(data['digest'])) == len(order) == 3326
    assert data['known'].sum() == 1223
    for known, counts in ((True,[239,85,257,642]), (False,[128,12,97,105])):
        select = (data['known']==known)&(data['y']>=0)
        assert np.bincount(data['y'][select],minlength=4).tolist()==counts
    roster = {abs(key) for field in ('caller','other') for key in data[field]}
    assert len(roster)==7 and roster.isdisjoint(range(101,121))
    return data


def verify_targets(data, root):
    # The two colonies' feature caches contain the full preselection streams.
    for g in (1,2):
        with np.load(root/f'target{g}.npz', allow_pickle=False) as test:
            assert not np.intersect1d(test['ids'],data['ids']).size
            assert not np.intersect1d(test['digest'].astype('S64'),data['digest']).size
    print('No duplicate files or decoded audio shared with summer streams')


def main():
    p = argparse.ArgumentParser()
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--volume',type=int,choices=range(201,211))
    mode.add_argument('--merge',action='store_true')
    p.add_argument('--raw',type=Path,default=Path('raw'))
    p.add_argument('--parts',type=Path,default=Path('bench41/older-parts'))
    p.add_argument('--out',type=Path,default=Path('bench41/older9.npz'))
    p.add_argument('--targets',type=Path,default=Path('bench40'))
    args = p.parse_args()
    def part(v):
        return args.parts / f'colony9-{v}.npz'
    if args.volume:
        args.parts.mkdir(exist_ok=True,parents=True)
        data=extract(args.raw/f'files{args.volume}',args.volume)
        np.savez(part(args.volume),**data)
        print('Extracted',args.volume,len(data['ids']))
        return
    parts=[]
    for v in range(201,211):
        if args.merge:
            with np.load(part(v)) as z:
                parts.append(dict(z))
        else:
            parts.append(extract(args.raw/f'files{v}',v))
    data=merge(parts)
    verify_targets(data,args.targets)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    np.savez(args.out,**data)
    print('Colony 9',len(data['ids']),'records,',int((data['y']>=0).sum()),'in four contexts')


if __name__=='__main__':
    main()
