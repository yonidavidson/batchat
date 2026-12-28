"""Join CC0 feature shards by metadata position, then seal labels separately."""
import csv,hashlib
from collections import defaultdict,Counter
from datetime import datetime
from prepare39 import select, WIDTH, ART, download, entry
from archive39 import P, np, Path, band_inputs
from extract import CLASSES,ROSTERS
import json
TRAIN=ROSTERS[16]|ROSTERS[17]

def metadata():
    root=P/'source'
    root.mkdir(exist_ok=True)
    def table(filename,article,md5):
        p=root/filename
        if not p.exists():
            meta=entry(article)
            with p.open('wb+') as f:download(meta['download_url'],f,meta['computed_md5'])
        assert hashlib.md5(p.read_bytes()).hexdigest()==md5
        with p.open(encoding='utf-8-sig') as f:
            reader=csv.reader(f)
            next(reader)
            for r in reader:
                if r:yield r
    calls=defaultdict(list)
    for row in table('Annotations.csv',4555903,'7781a3725d6f2277de74da84b1383ce0'):
        calls[int(row[0])].append(list(map(int,row)))
    for f in table('FileInfo.csv',4555897,'b27252490ac5618bd55a9038110809d5'):
        if f[1] in ('1','2') and int(f[0]) in calls:yield f,calls[int(f[0])]

def original():
    rows=[r for path in sorted(Path('raw').glob('*/rows.json')) for r in json.loads(path.read_text()) if int(r['treatment']) in ROSTERS]
    assert {abs(r[k]) for r in rows for k in ['caller','other']}==TRAIN
    assert set(np.load('audit37/cohort.npz')['ids'])<={r['file'] for r in rows}
    return {r['file'] for r in rows},{r['digest'] for r in rows}

def main():
    train_files,train_audio=original()
    sel=list(metadata())
    # Identities recover all roster entries in Prat et al., Table 1, even though
    # many individual recordings do not specify the speaker.
    SUMMER={g:{abs(r[k]) for f,aa in sel if int(f[1])==g for r in aa
               for k in [1,2] if r[k]} for g in [1,2]}
    assert [len(SUMMER[g]) for g in (1,2)]==[8,7]
    assert all(r.isdisjoint(TRAIN) for r in SUMMER.values()) and SUMMER[1].isdisjoint(SUMMER[2])
    enc=dict(np.load(P/'encoder.npz'))
    params=list(enc.values())
    combined=defaultdict(list)
    for v in ART:
        candidates=list(select(iter(sel),v))
        z=dict(np.load(f'extract39/features-{v}.npz'))
        assert len(set(z['position']))==len(z['position']) and max(z['position'])<len(candidates)
        print('volume',v,len(candidates),len(z['position']),flush=True)
        bi=si=0
        for j,(n,nseg) in enumerate(zip(z['lengths'],z['ns'])):
            f,r,_=candidates[z['position'][j]]
            g=int(f[1])
            assert {abs(r[k]) for k in (1,2)}<=(SUMMER[g]|{0})
            ident=int(f[0])
            digest=z['digest'][j].decode()
            assert ident not in train_files and digest not in train_audio
            assert r[0]==ident
            stamp=int((datetime.strptime(f[2][:12],'%y%m%d%H%M%S')-datetime(2012,6,1)).total_seconds())
            band=band_inputs(z['bands'][bi:bi+n],z['lens'][si:si+nseg],params)
            bi+=n
            si+=nseg
            feats={k:z[k][j] for k in WIDTH}
            feats.update({'band_'+k:x.astype('f') for k,x in band.items()})
            y=CLASSES.index(r[3]) if r[3] in CLASSES else -1
            combined[g].append((stamp,ident,digest,y,r[1],feats))
        assert bi==len(z['bands']) and si==len(z['lens'])
    seen=set()
    info={}
    for g,rows in sorted(combined.items()):
        orig=len(rows)
        assert not seen.intersection(r[2] for r in rows)
        unique={}
        for r in sorted(rows,key=lambda r:r[:2]):unique.setdefault(r[2],r)
        seen.update(unique)
        rows=list(unique.values())
        t,ids,dig,y,who,feats=zip(*rows)
        assert len(set(ids))==len(rows)
        n=int(np.searchsorted(t,t[0]+604800))
        assert 0<n<len(rows)
        # Do not include context, caller, calendar or digest fields in the input.
        x={k:np.stack([d[k] for d in feats]) for k in feats[0]}
        assert all(np.isfinite(a).all() for a in x.values())
        np.savez(P/f'inputs-{g}.npz',g=np.full(len(ids),g),ids=ids,t=np.array(t)-t[0],**x)
        np.savez(P/f'labels-{g}.npz',ids=ids,y=y,caller=who,week=np.array(t)//604800)
        info[g]=dict(total=len(rows),warmup=n,duplicates=orig-len(rows),scored=int((np.array(y[n:])>=0).sum()),
            roster=len(SUMMER[g]),overlap_audio=0,overlap_files=0,overlap_roster=0)
        print('group',g,info[g],Counter(y[n:]),flush=True)
    (P/'inventory.json').write_text(json.dumps(info,indent=2))
if __name__=='__main__':main()
