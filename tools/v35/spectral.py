"""Compact the public MFCC features of eligible calls for v35."""
import json
from pathlib import Path
import sys
from struct import pack

def stage(vol):
    path=Path('raw')/f'files{vol}'
    out=Path('spectral')
    out.mkdir(exist_ok=True)
    with (path/'mfcc.f32').open('rb') as src, (out/f'{vol}.bin').open('wb') as dest:
        for r in json.loads((path/'rows.json').read_text()):
            if r['treatment'] not in ('16','17','9','10') or r['caller']<=0:
                continue
            src.seek(r['offset']*256)
            # Retain every fourth 64-coefficient MFCC frame for each syllable.
            frames=[]
            for n in r['lens']:
                x=src.read(n*256)
                assert len(x)==n*256
                frames.extend(x[k:k+256] for k in range(0,len(x),4*256))
            dest.write(pack('<II',r['file'],len(frames)))
            dest.writelines(frames)

if __name__=='__main__':
    stage(int(sys.argv[1]))
