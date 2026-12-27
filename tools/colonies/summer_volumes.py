"""Supplementary evaluation only. Summer groups have no listener IDs or code 10.

Use the same voice and band checks as v33. Preserve an unknown listener as
zero and require a positive caller ID. Whole chamber rosters are checked
against both juvenile groups in sleep.py before evaluation.
"""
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'four'))
from prepare import RATE, WINDOW, bands
from inventory import index, LABELS
from colony import download, entry

# Figshare collection 3666502. Confirm the CC0 license, archive name and MD5.
ARTICLES = {101: 4555921, 102: 4555918, 103: 4555906, 104: 4555912, 105: 4555915, 106: 4555909}


def extract(volume):
    folder = f'files{volume}'
    selected = {}
    for info, rows in index():
        if info[3] != folder or int(info[1]) not in (1, 2) or len(rows) != 1:
            continue
        r = rows[0]
        if r[1] > 0 and r[3] in LABELS:
            assert r[2] == 0, 'Recheck summer eligibility if listener annotation changes'
            selected[info[2].lower()] = (info, r)
    out = Path('raw') / folder
    out.mkdir(parents=True, exist_ok=True)
    records = []
    with tempfile.TemporaryFile() as f, (out / 'bands.f32').open('wb') as bf:
        if selected:
            meta = entry(ARTICLES[volume])
            assert meta['name'] == folder + '.zip'
            download(meta['download_url'], f, meta['computed_md5'])
            print('Verified', meta['name'])
            with zipfile.ZipFile(f) as z:
                for member in z.infolist():
                    name = member.filename.split('/')[-1].lower()
                    if name not in selected:
                        continue
                    info, r = selected.pop(name)
                    with wave.open(io.BytesIO(z.read(member))) as wav:
                        assert wav.getparams()[:3] == (1, 2, RATE)
                        raw = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2')
                    voiced = [(max(r[8], int(float(s))) - 1, min(r[9], int(float(e)), len(raw)))
                              for s, e in zip(info[6::2], info[7::2]) if s.strip() and e.strip()]
                    if not any(i >= 0 and j-i >= WINDOW for i, j in voiced):
                        continue
                    image = bands(raw[r[8]-1:r[9]].astype('f') / 32768)
                    if image is None:
                        continue
                    records.append(dict(file=r[0], caller=r[1], other=0, code=r[3],
                                        channel=info[4], day=name[:6], treatment=info[1],
                                        vol=volume, digest=hashlib.sha256(raw).hexdigest(),
                                        pos=bf.tell() // 116, n=len(image)))
                    image.tofile(bf)
    assert not selected
    print('Holdout calls', Counter((r['treatment'], r['code']) for r in records))
    (out / 'rows.json').write_text(json.dumps(sorted(records, key=lambda r: r['file'])))


if __name__ == '__main__':
    extract(int(sys.argv[1]))
