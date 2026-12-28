"""Post-hoc sensitivity test removing the entire shared source room.

From the BatChat repository root, after preparing v40 inputs and predictions:
    python tools/v41/no9.py
    python tools/v41/no9.py --score

Outputs, including results.json and weeks.json, go under bench41/no9.
The second command reads the original v40 scored rows, preserving the exact
evaluation population. The first command never reads summer labels.
"""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

OUT = Path('bench41/no9')
BASE = Path('tools/v41')

def run(name, changes, *args):
    # Keep the original code immutable. Stop if an expected declaration changed.
    source = (BASE / name).read_text()
    for old, new in changes:
        if source.count(old) != 1:
            raise RuntimeError(f'Unexpected declaration in {name}: {old}')
        source = source.replace(old, new, 1)
    with TemporaryDirectory() as tmp:
        script = Path(tmp) / name
        script.write_text(source)
        subprocess.run([sys.executable, '-B', '-u', script, *args], check=True)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--score', action='store_true', help='Only score frozen no9 predictions')
    ap.add_argument('--stage', choices=('N','T','Q','combine'), help='Run one prediction stage only')
    a = ap.parse_args()
    if a.stage and a.score:
        ap.error('Score separately after all predictions have been written.')
    dest = ("P=Path('bench41')", f"P=Path({str(OUT)!r})")
    if a.score:
        run('score41.py', [dest, ("OUT=Path('data/v41')", 'OUT=P')])
        return
    OUT.mkdir(exist_ok=True, parents=True)
    if a.stage in (None, 'N'):
        run('neural41.py', [('GROUPS=(9,10,16,17)', 'GROUPS=(10,16,17)')],
            '--out', OUT/'neural')
    if a.stage in (None, 'T'):
        run('trees41.py', [('SOURCES=(9,10,16,17)', 'SOURCES=(10,16,17)')],
            '--out', OUT/'trees')
    if a.stage in (None, 'Q'):
        run('sequence41.py',
            [("[(9,a.older9),(10,a.bench/'adult10.npz')]", "[(10,a.bench/'adult10.npz')]")],
            '--out', OUT/'neural')
    if a.stage in (None, 'combine'):
        # C10 already trains solely on 10, 16 and 17. R now has one adult.
        # Reapply the unchanged calibration, channel rule and ensemble weights.
        run('transfer41.py',
            [dest, ("[(9,P/'older9.npz'),(10,c.P/'adult10.npz')]", "[(10,c.P/'adult10.npz')]")])

if __name__ == '__main__':
    main()
