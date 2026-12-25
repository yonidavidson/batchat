"""Inventory context counts and identify recordings with unambiguous roles."""
import json
import io
import sys
from collections import defaultdict,Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'context'))
from colony import table,download

LABELS = (3,9,10,12)

def index():
    annotations = defaultdict(list)
    for r in table(4555903):
        if r:
            annotations[int(r[0])].append(list(map(int,r)))
    for r in table(4555897):
        if r and int(r[0]) in annotations:
            yield r, annotations[int(r[0])]

if __name__=='__main__':
    counts=defaultdict(Counter)
    emitters=defaultdict(Counter)
    allrows=defaultdict(Counter)
    for info,rows in index():
        for r in rows:
            if r[3] not in LABELS: continue
            allrows[info[3]][r[3]]+=1
            if r[1]>0 and r[2]>0:
                counts[info[3]][r[3]]+=1
                emitters[r[1]][r[3]]+=1
    for desc,group in [('folder',counts),('emitter',emitters)]:
        for k,c in sorted(group.items()):
            print(desc,k,*[c[l] for l in LABELS], 'all',*[allrows[k][l] for l in LABELS] if desc=='folder' else [])
    for a in json.load(download('https://api.figshare.com/v2/collections/3666502/articles?page_size=100',io.BytesIO())):
        print(a['id'], a['title'])
