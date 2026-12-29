"""Check the v47 aggregate scores from both colonies using only the standard library."""
from pathlib import Path
import json
from math import isclose
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]


def verify():
    summary = json.loads((ROOT/'data/v47/summary.json').read_text(encoding='utf8'))
    for mode, group in summary['regimes'].items():
        models = group['models']
        reference = ROOT/'data/v46'/('no9' if mode == 'no9' else '')/'results.json'
        baseline = json.loads(reference.read_text())['models']['T2']['0']
        for key, result in models.items():
            hits, recalls = 0, []
            for g, table in enumerate(result['matrices'], 1):
                gold = baseline[str(g)]['matrix']
                assert len(table) == 4 and all(len(row) == 4 for row in table)
                assert all(isinstance(x,int) and x >= 0 for row in table for x in row)
                assert list(map(sum,table)) == list(map(sum,gold))
                if key == 'T2':
                    assert table == gold
                hits += sum(row[i] for i,row in enumerate(table))
                recalls.append(mean(row[i]/sum(row) for i,row in enumerate(table) if sum(row)))
            assert len(recalls) == 2
            assert hits == result['correct'] and isclose(hits/2733, result['accuracy'])
            assert isclose(mean(recalls),result['balanced'])
            ref = models[result['compare_with']]['correct']
            assert hits-ref == result['fixed']-result['lost']
            assert 0 <= result['fixed'] <= 2733-ref and 0 <= result['lost'] <= ref
        rnd = group['controls']
        assert len(rnd['hits']) == 64
        assert rnd['equal_or_better'] == sum(n >= models['edited']['correct'] for n in rnd['hits'])
        assert all(len(hits) == 5 for hits in group['seed_hits'].values())
        print(mode, len(models), 'paired summaries checked, 2,733 calls each')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    verify()
