"""Cross-colony design fixed before reading scores. Numbers are treatment IDs."""
from pathlib import Path
import json

# Prat et al. (2017), Table 1. These are full resident rosters, including
# listeners, juveniles and animals with no qualifying recordings.
ROSTERS = {
    9: {111,120,213,214,216,221,226,228,233},
    10: {201,202,203,204,205,208,211,218,222,223,225,231},
    16: {208,211,216,221,231},
    17: {207,210,215,220,230},
}
ADULT_FEMALES = {201,203,204,205,213,223,225,226,228}
CONTEXTS = (3,9,10,12)
METHODS = ('gmm','bands','encoder','combined','mfcc','matched')
# Primary comparison is reciprocal transfer for the simultaneous, same-age
# cohorts. Remaining splits isolate the effect of adding another colony.
SPLITS = {
    'to16': [((17,),16)],
    'to17': [((16,),17), ((9,10),17), ((9,10,16),17)],
    'to9': [((10,),9), ((10,17),9)],
    'to10': [((9,),10), ((9,17),10)],
}
LIMIT = 2130
SEEDS = (31,32,33,34,35)

def tag(source, dest):
    return '-'.join(map(str,source)) + '_to_' + str(dest)

def residents(groups):
    return set().union(*(ROSTERS[g] for g in groups))

def check_split(source, dest):
    assert not residents(source) & ROSTERS[dest], (source,dest)

def participants(rows):
    return {abs(r[k]) for r in rows for k in ('caller','other')}

def read_inventory():
    seen, files = set(), set()
    labeled, background = [], []
    skipped = {'resident_mismatch':0,'duplicate_audio':0}
    for volume in range(201,223):
        path = Path('raw')/f'files{volume}'/'rows.json'
        for r in json.loads(path.read_text()):
            assert r['vol']==volume
            g = r['group'] = int(r['treatment'])
            if g not in ROSTERS:
                continue
            if not participants([r]) <= ROSTERS[g]:
                skipped['resident_mismatch']+=1
                continue
            if r['caller']>0 and g in (9,10) and r['caller'] not in ADULT_FEMALES:
                continue
            if r['digest'] in seen:
                skipped['duplicate_audio']+=1
                continue
            assert r['file'] not in files
            files.add(r['file'])
            seen.add(r['digest'])
            if r['caller']<0:
                assert r['other']<0
                background.append(r)
            else:
                assert r['caller']>0 and r['other']>0 and r['code'] in CONTEXTS
                labeled.append(r)
    print('Inventory exclusions',skipped,flush=True)
    return labeled,background,skipped

def select(labeled,background,source,dest):
    check_split(source,dest)
    train = [r for r in labeled if r['group'] in source]
    test = [r for r in labeled if r['group']==dest]
    bg = [r for r in background if r['group'] in source]
    assert participants(train+bg) <= residents(source)
    assert participants(test) <= ROSTERS[dest]
    assert not participants(train+bg) & participants(test)
    assert not {r['digest'] for r in train+bg} & {r['digest'] for r in test}
    for subset in (train,test):
        assert {r['code'] for r in subset}==set(CONTEXTS)
    return train,test,bg
