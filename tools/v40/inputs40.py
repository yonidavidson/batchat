"""Rebuild the unchanged summer input in v39 chronological order. No target answer columns."""
from pathlib import Path
import numpy as np,sys,hashlib,json,csv
from collections import defaultdict
from datetime import datetime
sys.path.insert(0,'tools/v39')
from prepare39 import select,ART,WIDTH
P=Path("bench40")
P.mkdir(exist_ok=True)
def metadata():
    root=Path('bench39/source')
    def table(name,checksum):
        p=root/name
        assert hashlib.md5(p.read_bytes()).hexdigest()==checksum
        with p.open(encoding='utf-8-sig') as f:
            c=csv.reader(f)
            next(c)
            for r in c:
                if r:yield r
    labels=defaultdict(list)
    for r in table('Annotations.csv','7781a3725d6f2277de74da84b1383ce0'):
        # Keep only the segment bounds and file key, never the context.
        labels[int(r[0])].append([int(r[0])]+[0]*7+list(map(int,r[8:10])))
    for f in table('FileInfo.csv','b27252490ac5618bd55a9038110809d5'):
        if f[1] in ('1','2') and int(f[0]) in labels:
            yield f,labels[int(f[0])]
def summer():
    pairs=list(metadata())
    groups=defaultdict(list)
    for v in ART:
        seg=list(select(pairs,v))
        data=dict(np.load(f'extract39/features-{v}.npz'))
        a=b=0
        for j,(n,m) in enumerate(zip(data['lengths'],data['ns'])):
            f,r,_=seg[data['position'][j]]
            time=int((datetime.strptime(f[2][:12],'%y%m%d%H%M%S')-datetime(2012,6,1)).total_seconds())
            groups[int(f[1])].append((time,r[0],data['digest'][j],data['bands'][a:a+n],data['lens'][b:b+m],*[data[k][j] for k in WIDTH]))
            a+=n
            b+=m
        assert a==len(data['bands']) and b==len(data['lens'])
    seen=set()
    for g in [1,2]:
        t,ids,digest,images,segs,*x=zip(*sorted(groups[g],key=lambda r:r[:2]))
        assert len(ids)==len(set(ids))==len(set(digest))=={1:4003,2:7538}[g]
        assert not seen.intersection(digest)
        seen.update(digest)
        t=np.array(t)-t[0]
        assert t.searchsorted(604800)=={1:407,2:213}[g]
        np.savez(P/f'target{g}.npz',t=t,ids=ids,digest=digest,bands=np.vstack(images),lengths=list(map(len,images)),
                 lens=np.concatenate(segs),ns=list(map(len,segs)),**dict(zip(WIDTH,x)))
        print('Prepared',g,len(t),flush=True)
if __name__=='__main__':summer()
