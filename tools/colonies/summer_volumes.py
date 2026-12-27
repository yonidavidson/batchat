"""Inspect candidate holdouts and record their coverage before fitting."""
from collections import Counter
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'four'))
from inventory import index, LABELS


def describe():
    groups = Counter()
    examples = {}
    for info, rows in index():
        if info[3] not in {f'files{v}' for v in range(101, 107)}:
            continue
        if len(rows) != 1 or rows[0][3] not in LABELS:
            continue
        file, caller, other, code = rows[0][:4]
        def sign(x):
            return ('+' if x > 0 else '-' if x < 0 else '0')
        key = (info[1], sign(caller), sign(other))
        groups[key, code] += 1
        examples.setdefault(key, (info[:6], rows[0]))
    for k in sorted(examples):
        print('COVERAGE', k, [groups[k, c] for c in LABELS], examples[k])
    assert examples


if __name__ == '__main__':
    describe()
