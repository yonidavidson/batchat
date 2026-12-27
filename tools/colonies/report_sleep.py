"""Verify a run and export compact, permanent tables. Run the script at repository root."""
import csv
import json
import sys
from pathlib import Path

from sleep_verify import verify, read


def write_rows(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def export(root, out):
    for source in (16, 17):
        verify(root, source, True)
    out.mkdir(parents=True, exist_ok=True)
    summary, strata, tuning = [], [], []
    for source in (17, 16):
        info = json.loads((root / f'{source}.json').read_text())
        selection = info['tuning']
        for x in selection['grid']:
            tuning.append(dict(source=source, **x, C=(x['delta'] == selection['delta']),
                               E=(x['delta'] == selection['conservative'])))
        for group, test in info['tests'].items():
            filename = f'{source}_to_{group}.csv'
            # Use the numeric context codes from v33. Scores remain in the workflow artifact.
            calls = read(root / filename)
            cols = ('file', 'volume', 'date', 'channel', 'caller', 'listener', 'context', 'A', 'B', 'C', 'D', 'E', 'F')
            write_rows(out / filename, [{k: r[k] for k in cols} for r in calls])
            levels = [('overall', '', test['overall'])]
            levels.extend((field, value, scores) for field in ('caller', 'channel')
                          for value, scores in test[field].items())
            for field, value, by_arm in levels:
                for arm, x in by_arm.items():
                    row = dict(source=source, target=group, arm=arm)
                    if field != 'overall':
                        row.update(stratum=field, value=value)
                    row.update({k: x[k] for k in ('n', 'correct', 'ba', 'ba_delta', 'observed_macro',
                                                  'sleep_n', 'sleep_tp', 'sleep_predicted', 'sleep_precision',
                                                  'sleep_delta', 'rescued', 'lost', 'meets_goal')})
                    for c, matrix_row, recall in zip((3, 9, 10, 12), x['matrix'], x['recall']):
                        row[f'n_{c}'] = sum(matrix_row)
                        row[f'recall_{c}'] = recall
                    (summary if field == 'overall' else strata).append(row)
    write_rows(out / 'overall.csv', summary)
    write_rows(out / 'strata.csv', strata)
    write_rows(out / 'calibration.csv', tuning)


if __name__ == '__main__':
    export(Path(sys.argv[1]), Path(sys.argv[2]))
