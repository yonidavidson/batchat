"""Recount predictions using only the standard library. Accept a result directory."""
import csv
import json
import sys
from pathlib import Path
from collections import Counter

from design import (CONTEXTS, METHODS, ROSTERS, SPLITS, LIMIT, SEEDS, ADULT_FEMALES,
                    tag, residents, check_split)

def verify(root):
    by_dest = {}
    by_split = {}
    all_files = set()
    for splits in SPLITS.values():
        for source,dest in splits:
            name = tag(source,dest)
            check_split(source,dest)
            a = json.loads((root/(name+'.json')).read_text())
            assert a['name']==name and a['source']==list(source) and a['destination']==dest
            assert set(a['train_participants']) <= residents(source)==set(a['train_residents'])
            assert set(a['test_participants']) <= ROSTERS[dest]==set(a['test_residents'])
            assert not set(a['test_participants']) & set(a['train_participants'])
            assert a['syllables']==3900
            assert a['band_windows']>0 and a['mfcc_windows']>0
            assert sum(a['train_class'])==a['train_n'] and min(a['train_class'])>0
            with (root/(name+'.csv')).open() as f:
                rows = list(csv.DictReader(f))
            files = {int(r['file']):(int(r['caller']),int(r['listener']),int(r['context'])) for r in rows}
            assert len(files)==len(rows)==a['test_n']
            assert {b for b,_,_ in files.values()}==set(a['test_callers'])
            assert {i for b,l,_ in files.values() for i in (b,l)}==set(a['test_participants'])
            assert all(b!=l and c in CONTEXTS for b,l,c in files.values())
            if dest in (9,10):
                assert set(a['test_callers'])<=ADULT_FEMALES
            count = Counter(c for _,_,c in files.values())
            assert [count[c] for c in CONTEXTS]==a['test_class'] and min(a['test_class'])>0
            for b in a['test_callers']:
                freq = Counter(c for caller,_,c in files.values() if caller==b)
                assert [freq[c] for c in CONTEXTS]==a['test_counts_by_caller'][str(b)]
            if dest not in by_dest:
                assert not set(files)&all_files
                all_files.update(files)
                by_dest[dest] = files
            assert by_dest[dest]==files
            checks = [('',a['metrics'])]
            if source in ((16,),(17,)) and dest in (16,17) and a['train_n']>LIMIT:
                assert set(map(int,a['subsets']))==set(SEEDS)
                for seed in SEEDS:
                    sub = a['subsets'][str(seed)]
                    assert sum(sub['counts'])==LIMIT and min(sub['counts'])>0
                    checks.append(('_'+str(seed),sub['metrics']))
            for suffix,metrics in checks:
                for k in METHODS:
                    matrix = [[0]*4 for _ in CONTEXTS]
                    for r in rows:
                        y = CONTEXTS.index(int(r['context']))
                        pred = CONTEXTS.index(int(r[k+suffix]))
                        matrix[y][pred]+=1
                    score = sum(row[i]/sum(row) for i,row in enumerate(matrix))/4
                    assert matrix==metrics[k]['matrix']
                    assert sum(row[i] for i,row in enumerate(matrix))==metrics[k]['correct']
                    assert abs(score-metrics[k]['ba'])<1e-12
            for b in a['test_callers']:
                kept = [r for r in rows if int(r['caller'])!=b]
                groups = [[r for r in kept if int(r['context'])==c] for c in CONTEXTS]
                result = a['without_caller'][str(b)]
                if not all(groups):
                    assert result is None
                    continue
                for k in METHODS:
                    score = sum(sum(r[k]==r['context'] for r in g)/len(g) for g in groups)/4
                    assert abs(result[k]-score)<1e-12
            by_split[source,dest] = a
            print(name, a['train_n'],a['test_n'],a['test_class'],
                  {k:round(a['metrics'][k]['ba']*100,2) for k in METHODS})
    # Each colony is scored somewhere, so we can reconstruct every train set
    # from the other folds and check exact class and caller counts.
    for (source,dest),a in by_split.items():
        y = [v for g in source for v in by_dest[g].values()]
        counts = Counter(c for _,_,c in y)
        assert len(y)==a['train_n'] and [counts[c] for c in CONTEXTS]==a['train_class']
        assert set(a['train_callers'])=={b for b,_,_ in y}
    print('Verified',len(all_files),'unique files across',len(by_dest),'groups,',
          len(by_split),'comparisons and all label-budget repeats.')

if __name__=='__main__':
    verify(Path(sys.argv[1]))
