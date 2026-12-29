"""Smoke test with synthetic sounds and arbitrary labels. No scientific scores."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import neural
import sequence

with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)
    rng=np.random.default_rng(61)
    path=root/'calls.csv'
    with path.open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(sequence.FIELDS)
        for group in ('A','B'):
            for i in [4,1,2,0,5,3]:
                name=group+str(i)
                tone=np.sin(np.arange(8000)*2*np.pi*(1000+i*100)/32000)
                with wave.open(str(root/(name+'.wav')),'wb') as w:
                    w.setparams((1,2,32000,0,'NONE',''))
                    w.writeframes((4000*tone+rng.normal(0,200,len(tone))).astype('<i2').tobytes())
                writer.writerow([name,name+'.wav',group,[0,1,1,2,3,4][i],'' if i==0 else neural.CLASSES[i%3]])
    groups=sequence.read_manifest(path,'B')
    subprocess.run([sys.executable,neural.__file__,str(path),'--holdout','B','--out',folder],
                   stdout=subprocess.DEVNULL,check=True)
    summary=json.loads((root/'neural-summary.json').read_text())
    assert all(m['coverage']==1 and m['answers']==5 for m in summary['variants'].values())
    with (root/'neural-predictions.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert [int(r['prior_calls']) for r in rows]==[1,1,3,4,5]
    original=neural.prepare(groups,'B')[2][0]
    groups['B'][1][3][:]=0
    changed=neural.prepare(groups,'B')[2][0]
    for a,b in zip(original,changed):
        np.testing.assert_array_equal(a[1],b[1])
    for label,expected in [('perch','Unsupported'),('','Missing training')]:
        bad={**groups,'A':[(t,rid,label if y=='feeding' else y,x) for t,rid,y,x in groups['A']]}
        try:
            neural.prepare(bad,'B')
        except ValueError as e:
            assert expected in str(e)
        else:
            raise AssertionError(expected)
print('Synthetic WAV training, five comparisons, time ties, history-only rows and class validation passed.')
