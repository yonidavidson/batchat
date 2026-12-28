"""Recover treatment 8 with the v39 eligibility rule and v40 acoustic representation.

Run from the repository root after preparing v40, retaining its source tables:
    python tools/v42/room8input.py
or supply the exact original Figshare archive with --archive files106.zip.
The default download temporarily requires about 1.1 GB of disk space.
"""
from pathlib import Path
import argparse,csv,hashlib,io,json,os,sys,tempfile,time,wave,zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.request import Request,urlopen
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
sys.path[:0]=['tools/v39','tools/colonies']
from prepare39 import WIDTH, WINDOW, RATE, features, bands, describe
from design import CONTEXTS,ROSTERS

# Prat et al., Figshare article 4555909, files106.zip, archive file 8879578.
URL='https://ndownloader.figshare.com/files/8879578'
SIZE=1100400154
MD5='0d3d5c7b580a915e1fe7a65c4829fb43'

def verify(path,digest):
    hasher=hashlib.md5()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):hasher.update(chunk)
    if hasher.hexdigest()!=digest:raise ValueError(f'Checksum error: {path}')

def fetch(path):
    step=32_000_000
    def part(start):
        stop=min(SIZE,start+step)
        request=Request(URL,headers={'Range':f'bytes={start}-{stop-1}'})
        for attempt in range(4):
            try:
                with urlopen(request,timeout=120) as r:
                    if r.status!=206 or r.getheader('Content-Range')!=f'bytes {start}-{stop-1}/{SIZE}':
                        raise IOError('Unexpected archive range')
                    payload=r.read(stop-start+1)
                if len(payload)!=stop-start:raise IOError('Truncated archive range')
                break
            except OSError:
                if attempt==3:raise
                time.sleep(2**attempt)
        with path.open('r+b') as f:
            f.seek(start)
            f.write(payload)
    with path.open('wb') as f:f.truncate(SIZE)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(part,range(0,SIZE,step)))

def table(name,md5):
    path=Path('bench39/source')/name
    verify(path,md5)
    with path.open(encoding='utf-8-sig') as f:
        rows=csv.reader(f)
        next(rows)
        for r in rows:
            if r:yield r

def metadata():
    ann=defaultdict(list)
    for r in table('Annotations.csv','7781a3725d6f2277de74da84b1383ce0'):
        ann[int(r[0])].append(tuple(map(int,r)))
    actors=defaultdict(set)
    selected={}
    truth={}
    for f in table('FileInfo.csv','b27252490ac5618bd55a9038110809d5'):
        if f[1] not in ('1','2','8'):continue
        group=int(f[1])
        key=int(f[0])
        if key not in ann:continue
        for r in ann[key]:actors[group].update(abs(v) for v in r[1:3] if v)
        if group!=8 or len(ann[key])!=1:continue
        assert f[3]=='files106' and f[4]=='7'
        r,=ann[key]
        lo,hi=r[8:10]
        seg=[(max(lo,int(float(a)))-1,min(hi,int(float(b))))
             for a,b in zip(f[6::2],f[7::2]) if a.strip() and b.strip()]
        if not any(i>=0 and j-i>=WINDOW for i,j in seg):continue
        name=f[2].lower()
        assert name not in selected and key not in truth
        selected[name]=(datetime.strptime(name[:12],'%y%m%d%H%M%S'),key,lo,hi,seg)
        truth[key]=CONTEXTS.index(r[3]) if r[3] in CONTEXTS else -1
    assert actors[8]=={103,105,108,115}
    assert actors[8].isdisjoint(set.union(*ROSTERS.values()))
    assert actors[8]&actors[1]=={108,115} and actors[8].isdisjoint(actors[2])
    print('Reported participants',sorted(actors[8]),'also observed in group 1',sorted(actors[8]&actors[1]))
    assert len(selected)==378
    return selected,truth

def recover(path,selected):
    if path.stat().st_size!=SIZE:raise ValueError('Incorrect files106.zip length')
    verify(path,MD5)
    print('Archive MD5 verified',MD5,flush=True)
    rows=[]
    with zipfile.ZipFile(path) as src:
        for member in src.infolist():
            name=member.filename.split('/')[-1].lower()
            if name not in selected:continue
            stamp,key,lo,hi,seg=selected.pop(name)
            # Reading to EOF also verifies the ZIP member CRC.
            with wave.open(io.BytesIO(src.read(member))) as w:
                assert w.getparams()[:3]==(1,2,RATE)
                raw=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
                assert len(raw)==w.getnframes()
            x=raw.astype('f')/32768
            blocks=[features(x[i:j]) for i,j in seg if i>=0 and min(len(x),j)-i>=WINDOW]
            if not blocks:continue
            image=bands(x[lo-1:hi])
            if image is None or len(image)<2 or not (image[:,28]>0).any():continue
            lens=list(map(len,blocks))
            rows.append((stamp,key,hashlib.sha256(raw).hexdigest().encode(),image,lens,
                         *describe(np.vstack(blocks),lens)))
    assert not selected
    stamp,ids,digest,images,segs,*cols=zip(*sorted(rows,key=lambda r:r[:2]))
    t=np.array([int((s-stamp[0]).total_seconds()) for s in stamp])
    assert len(set(ids))==len(set(digest))==len(t)
    keys,hashes=set(ids),set(digest)
    for g in (1,2):
        with np.load(f'bench40/target{g}.npz',allow_pickle=False) as a:
            assert keys.isdisjoint(a['ids']) and hashes.isdisjoint(a['digest'])
    for v in range(201,222):
        for r in json.loads((Path('raw')/f'files{v}/rows.json').read_text()):
            if int(r['treatment']) in ROSTERS:
                assert r['file'] not in keys and r['digest'].encode() not in hashes
    z={name:np.asarray(col,dtype='f') for name,col in zip(WIDTH,cols)}
    assert all(x.shape==(len(t),WIDTH[k]) and np.isfinite(x).all() for k,x in z.items())
    return dict(t=t,ids=ids,digest=np.array(digest,dtype='S64'),bands=np.vstack(images),
                lengths=list(map(len,images)),lens=np.concatenate(segs),ns=list(map(len,segs)),**z)

def main(a):
    selected,truth=metadata()
    a.out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=a.out) as tmp:
        path=a.archive or Path(tmp)/'files106.zip'
        if a.archive is None:fetch(path)
        data=recover(path,selected)
    np.savez(a.out/'target8.npz',**data)
    with (a.out/'answers.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(('file','truth'))
        writer.writerows((i,truth[i]) for i in data['ids'])
    print('Calls',len(data['ids']),'warmup',data['t'].searchsorted(604800),
          'disjoint file IDs and decoded SHA-256 values verified')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--archive',type=Path)
    ap.add_argument('--out',type=Path,default=Path('bench42/room8'))
    main(ap.parse_args())
