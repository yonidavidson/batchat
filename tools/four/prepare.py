"""Convert one CC0 volume to aligned MFCC and band features. See README for cohort rules."""
import hashlib
import io
import json
import sys
import tempfile
import wave
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import fft,signal,sparse
from inventory import LABELS,index
from colony import entry,download

ARTICLES = {203:4556047,204:4556053,208:4556059,209:4556065,210:4556074,219:4556098}
RATE, WINDOW, HOP = 250000,5000,250
# Paper reports 64 coefficients but no filter spacing convention. HTK mel,
# 128 triangular filters, periodic Hann, 5000 point FFT, natural log power.
edges = 700 * np.expm1(np.linspace(0,np.log1p(RATE/1400),130))
freq = np.fft.rfftfreq(WINDOW,1/RATE)
a,b,c = [col[:,None] for col in (edges[:-2],edges[1:-1],edges[2:])]
filters = sparse.csr_matrix(np.maximum(0,np.minimum((freq-a)/(b-a),(c-freq)/(c-b))).astype('f'))
window = signal.windows.hann(WINDOW, sym=False).astype('f')

def features(samples):
    rows = np.lib.stride_tricks.sliding_window_view(samples, WINDOW)[::HOP]
    power = np.abs(fft.rfft(rows*window))**2
    mel = np.log(np.maximum((filters@power.T).T,1e-14))
    return fft.dct(mel,norm='ortho',axis=1)[:,:64].copy()

def bands(x):
    # Match the original BatChat frontend at 32 kHz on a full annotated interval.
    x = signal.resample_poly(x,16,125)
    if len(x)<512: return None
    if len(x)>48000:
        rms = np.mean(np.lib.stride_tricks.sliding_window_view(x,1024)[::512]**2,axis=1)
        start = min(max(0,512*int(rms.argmax())+512-24000), len(x)-48000)
        x=x[start:start+48000]
    frames=np.lib.stride_tricks.sliding_window_view(x,512)[::160]
    power=np.abs(fft.rfft(frames*signal.windows.hann(512,sym=False).astype('f')))[:,8:232]**2
    p=power.reshape(len(frames),28,8).sum(2)
    energy=p.sum(1)
    if energy.max()<=0:return None
    f=np.maximum(-1,np.log10(np.maximum(p/energy.max(),1e-8))/6)
    return np.column_stack((f,energy>=.003*energy.max())).astype('f')

def process(volume):
    key='files'+str(volume)
    selected={}
    for info,rows in index():
        if info[3]!=key or len(rows)!=1:continue
        r=rows[0]
        if not (r[1]>0 and r[2]>0 and r[3] in LABELS or r[1]<0 and r[2]<0):continue
        if abs(r[1])==abs(r[2]):continue
        selected[info[2].lower()]=(info,r)
    print('eligible',len(selected),'first',str(next(iter(selected.values())))[:390])
    meta=entry(ARTICLES[volume])
    assert meta['name']==key+'.zip' and meta['size']<5_000_000_000
    out=Path('raw')/key
    out.mkdir(parents=True,exist_ok=True)
    examples=[]
    with tempfile.TemporaryFile() as f, (out/'mfcc.f32').open('wb') as mf, (out/'bands.f32').open('wb') as bf:
        download(meta['download_url'],f,meta['computed_md5'])
        print('Verified',meta['name'])
        with zipfile.ZipFile(f) as z:
            for member in z.infolist():
                name=member.filename.split('/')[-1].lower()
                if name not in selected:continue
                info,r=selected.pop(name)
                with wave.open(io.BytesIO(z.read(member))) as wav:
                    assert wav.getparams()[:3]==(1,2,RATE)
                    raw=np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2')
                x=raw.astype('f')/32768
                voiced=[(max(r[8],int(float(s)))-1,min(r[9],int(float(e)),len(x))) for s,e in zip(info[6::2],info[7::2]) if s.strip() and e.strip()]
                parts=[(start,end) for start,end in voiced if start>=0 and end-start>=WINDOW]
                if not parts:continue
                item=dict(file=r[0],caller=r[1],other=r[2],code=r[3],channel=info[4],
                          day=name[:6],time=name[6:12],treatment=info[1],vol=volume,
                          offset=mf.tell()//256,lens=[],digest=hashlib.sha256(raw).hexdigest())
                if r[1]>0:
                    image=bands(x[r[8]-1:r[9]])
                    if image is None:continue
                    item.update(pos=bf.tell()//116,n=len(image))
                    image.tofile(bf)
                for start,end in parts:
                    frame=features(x[start:end])
                    frame.tofile(mf)
                    item['lens'].append(len(frame))
                examples.append(item)
    assert not selected
    print('clips',Counter(r['code'] for r in examples if r['caller']>0),
          'UBM syllables',sum(len(r['lens']) for r in examples if r['caller']<0),
          'channels',Counter(r['channel'] for r in examples),'treatments',Counter(r['treatment'] for r in examples))
    (out/'rows.json').write_text(json.dumps(sorted(examples,key=lambda x:x['file'])))

if __name__=='__main__':
    process(int(sys.argv[1]))
