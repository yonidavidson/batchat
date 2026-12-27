"""Generate aggregate reports with no per-recording scores or individual folds."""
import json
import sys
from pathlib import Path


def aggregate(report):
    if isinstance(report.get('folds'),list) and 'held' in report['folds'][0]:
        folds=report.pop('folds')
        report['fold_summary']={
            'n':len(folds), 'test_total':sum(f['test'] for f in folds),
            'min_train':min(f['train'] for f in folds), 'max_train':max(f['train'] for f in folds),
            'background_per_fit':sorted({f['background'] for f in folds})}
    for model in report['models'].values():
        for pair in model.get('comparisons',{}).values():
            pair.pop('omit_one', None)
    return report


if __name__=='__main__':
    directory=Path(sys.argv[1])
    out=Path(sys.argv[2])
    assert directory.resolve()!=out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    for mode in ('call','caller','restricted','month','control','ablation'):
        name=mode+'.json'
        report=aggregate(json.loads((directory/name).read_text()))
        (out/name).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    cohorts=json.loads((directory/'adults.json').read_text())
    (out/'adults.json').write_text(json.dumps(cohorts,indent=2,allow_nan=False)+'\n')
