"""Prepare real-speed 32 kHz excerpts. No synthesis or clip splitting across sets."""
import io
import json
import random
import tempfile
import wave
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from colony import download, entry, sources

ROOT = Path('raw/colony')
ROOT.mkdir(parents=True, exist_ok=True)
rng = random.Random(129)
by_day = defaultdict(lambda: defaultdict(list))
for name, row in sources()['files220']:
    by_day[name[:6]][row[3]].append((name, row))

# Balance within each date to avoid classifying the recording date.
records = {}
for day, groups in sorted(by_day.items()):
    n = min(len(groups[3]), len(groups[12]))
    print(day, n, 'per context')
    for k in (3, 12):
        for name, row in rng.sample(groups[k], n):
            records[name.lower()] = row

meta = entry(4556095)
assert meta['name'] == 'files220.zip'
assert meta['size'] < 5_000_000_000
items = []
with tempfile.TemporaryFile() as archive:
    download(meta['download_url'], archive, meta['computed_md5'])
    print('Verified original archive')
    with zipfile.ZipFile(archive) as source:
        for member in source.infolist():
            name = member.filename.split('/')[-1].lower()
            if name not in records:
                continue
            row = records[name]
            with wave.open(io.BytesIO(source.read(member))) as wav:
                assert wav.getparams()[:3] == (1, 2, 250000)
                data = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2')
            assert 1 <= row[8] <= row[9] <= len(data)
            x = data[row[8]-1:row[9]].astype(np.float32)
            # Preserve the audible part of the call and suppress ultrasonic aliases.
            x = resample_poly(x, 16, 125)
            samples = np.clip(np.rint(x), -32768, 32767).astype('<i2')
            samples.tofile(ROOT / f'{row[0]}.pcm')
            items.append(dict(file=row[0], name=name, day=name[:6], caller=row[1], label=int(row[3]==12),
                              start=row[8], end=row[9]))
assert len(items) == len(records) and len(items) >= 200
(ROOT/'items.json').write_text(json.dumps(sorted(items, key=lambda r: r['file'])))
print('Saved', len(items), 'recordings', Counter(x['day'] for x in items))
