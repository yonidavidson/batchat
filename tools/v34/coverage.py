"""Check the paper's sample counts against the full archive before extracting features."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'four'))
from inventory import index, LABELS

hist = defaultdict(Counter)
singles = defaultdict(Counter)
for info, rows in index():
    if info[1] not in ('9', '10'):
        continue
    for r in rows:
        if r[1] > 0 and r[2] > 0 and r[1] != r[2]:
            hist[r[1]][r[3]] += 1
            if len(rows) == 1:
                singles[r[1]][r[3]] += 1
for a in sorted(hist):
    print('CALLER', a, sum(hist[a].values()), [hist[a][c] for c in LABELS],
          'single', [singles[a][c] for c in LABELS])
eligible = [a for a in hist if sum(hist[a][c]>=15 for c in LABELS)>=3]
print('Eligible', sorted(eligible), [sum(hist[a][c] for a in eligible) for c in LABELS])
print('Paper counts', [578,1758,766,2153])
