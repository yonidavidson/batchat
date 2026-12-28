"""Extract source-compatible acoustic features from Prat et al.'s summer volumes.
The acoustic archive contains no behavior labels, identities or predictions.
"""
import sys,io,tempfile,hashlib,wave,zipfile,json
from pathlib import Path
sys.path[:0]=['tools/four','tools/v37']
from inventory import index
from prepare import entry, download, features, bands, WINDOW, RATE
from extract import describe, WIDTH
import numpy as np
ART={101:4555921,102:4555918,103:4555906,104:4555912,105:4555915,106:4555909}

def select(it,v):
    for info,rows in it:
        if info[3]!=f'files{v}' or info[1] not in ('1','2') or len(rows)!=1: continue
        r=rows[0]
        seg=[(max(r[8],int(float(s)))-1,min(r[9],int(float(e)))) for s,e in zip(info[6::2],info[7::2]) if s.strip() and e.strip()]
        if any(x>=0 and y-x>=WINDOW for x,y in seg):
            yield (info,r,seg)

def save(v,rows,images=None):
    out=Path('extract39')
    out.mkdir(exist_ok=True)
    d={k:np.array([r[i] for r in rows],dtype='f') for i,k in enumerate(WIDTH)}
    d.update(position=[r[4] for r in rows],digest=np.array([r[5] for r in rows],dtype='S64'))
    if images is not None:
        d.update(lengths=[len(x) for x in images],bands=np.vstack(images),
                 lens=np.concatenate([r[6] for r in rows]),ns=[len(r[6]) for r in rows])
    np.savez_compressed(out/f'features-{v}.npz',**d)
    print('Usable audio segments',len(rows),flush=True)

def summer(v):
    selected={info[2].lower():(i,r,seg) for i,(info,r,seg) in enumerate(select(index(),v))}
    print('Candidate segments',len(selected),flush=True)
    meta=entry(ART[v])
    assert meta['name'].lower()==f'files{v}.zip'
    rows=[];images=[]
    with tempfile.TemporaryFile() as f:
        download(meta['download_url'],f,meta['computed_md5'])
        print('Verified checksum',meta['name'],flush=True)
        with zipfile.ZipFile(f) as src:
            for member in src.infolist():
                key=member.filename.split('/')[-1].lower()
                if key not in selected:continue
                i,r,seg=selected.pop(key)
                with wave.open(io.BytesIO(src.read(member))) as w:
                    assert w.getparams()[:3]==(1,2,RATE)
                    raw=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
                x=raw.astype('f')/32768
                blocks=[features(x[s:e]) for s,e in seg if s>=0 and min(len(x),e)-s>=WINDOW]
                if not blocks:continue
                image=bands(x[r[8]-1:r[9]])
                if image is None or len(image)<2 or not (image[:,28]>0).any():continue
                lengths=list(map(len,blocks))
                rows.append((*describe(np.vstack(blocks),lengths),i,hashlib.sha256(raw).hexdigest(),lengths))
                images.append(image)
    assert not selected
    save(v,rows,images)

def autumn(v):
    root=Path('raw')/f'files{v}'
    frames=np.memmap(root/'mfcc.f32',mode='r',dtype='<f4').reshape(-1,64)
    rows=[]
    for i,r in enumerate(json.loads((root/'rows.json').read_text())):
        if r['treatment'] not in ('9','10'):continue
        x=frames[r['offset']:r['offset']+sum(r['lens'])]
        rows.append((*describe(x,r['lens']),i,r['digest']))
    save(v,rows)

if __name__=='__main__':
    v=int(sys.argv[1])
    (summer if v in ART else autumn)(v)
