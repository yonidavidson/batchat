"""Independent prediction, ID and chronological checks. Run from project root."""
from pathlib import Path
import argparse, csv, json
import numpy as np
from datetime import datetime

PAIRS={16:17,17:16,9:10,10:9}
ORDER=['3','9','10','12']

def run(out):
    tables={}
    ids={}
    participants={}
    calls={}
    rows=[]
    volumes=set()
    for g,s in PAIRS.items():
        with Path(f'data/colonies/{s}_to_{g}.csv').open() as f:
            tab=tables[g]=list(csv.DictReader(f))
        volumes.update(int(r['volume']) for r in tab)
        ids[g]=np.array([int(r['file']) for r in tab])
        participants[g]={int(r[k]) for r in tab for k in ('caller','listener')}
        calls[g]={int(r['caller']) for r in tab}
    allids=np.concatenate(list(ids.values()))
    assert len(set(allids))==len(allids)
    keep=set(allids)
    raw={}
    for v in sorted(volumes):
        for r in json.loads(Path(f'raw/files{v}/rows.json').read_text()):
            if r['file'] in keep:
                assert r['file'] not in raw
                raw[r['file']]=r
    assert len({r['digest'] for r in raw.values()})==len(keep)
    for g,s in PAIRS.items():
        assert not participants[g]&participants[s]
        raw_rows=[raw[j] for j in ids[g]]
        assert all(int(r['treatment'])==g for r in raw_rows)
        times=np.array([(datetime.strptime(r['day']+r['time'],'%y%m%d%H%M%S')-datetime(2010,1,1)).total_seconds()
                        for r in raw_rows])
        assert np.all(np.diff(times)>=0)
        a=np.load(f'bench36/features{g}.npz')
        ix,d=a['ix'],a['d']
        mask=np.isfinite(d)
        assert (d>0).all()
        np.testing.assert_array_equal((times[:,None]-times[ix])[mask],d[mask])
        y=np.array([ORDER.index(r['context']) for r in tables[g]])
        np.testing.assert_array_equal(y,np.load(f'bench36/truth{g}.npz')['y'])
        for mode in (['batch','week'] if g in (16,17) else ['batch']):
            tag=f'{mode}-{g}'
            start=0 if mode=='batch' else int(np.sum(times//86400<times[0]//86400+7))
            report=json.loads((out/f'{tag}.json').read_text())
            with np.load(out/f'{tag}.npz') as result:
                np.testing.assert_array_equal(result['ids'],ids[g][start:])
                np.testing.assert_array_equal(result['classes'],np.array(ORDER,dtype=int))
                for key,m in report['models'].items():
                    p=result[key]
                    assert np.isfinite(p).all() and (p>=0).all()
                    np.testing.assert_allclose(p.sum(1),1,atol=1e-6)
                    cm=np.zeros((4,4),int)
                    np.add.at(cm,(y[start:],p.argmax(1)),1)
                    assert cm.tolist()==m['matrix']
                    assert float(np.mean(np.diag(cm)/cm.sum(1)))==m['ba']
            print(tag,'verified',len(y)-start,flush=True)
    actual=(participants[16]|participants[17])&(participants[9]|participants[10])
    assert not (calls[16]|calls[17])&(calls[9]|calls[10])
    print('All',len(allids),'files have unique IDs and audio digests.')
    print('Between age conditions, recurring juvenile bats as listeners:',sorted(actual))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=Path('bench37/rnn37'))
    run(p.parse_args().out)
