"""Check coverage of the two earlier summer colonies in the public CC0 archive."""
from collections import Counter,defaultdict
from pathlib import Path
import sys,io,json
sys.path.insert(0,'tools/four')
from inventory import index,LABELS,download

def inventory():
    counts=defaultdict(Counter)
    vols=Counter()
    for info,rows in index():
        if len(rows)!=1 or info[1] not in ('1','2'): continue
        r=rows[0]
        # Summer annotations permit missing identity in either role.
        if r[3] in LABELS:
            counts[(info[1],info[3],r[1]>0)][r[3]]+=1
            vols[info[3]]+=1
    print('coverage before audio filters',sorted(vols.items()))
    for k,v in sorted(counts.items()): print('coverage',k,[v[j] for j in LABELS])
    articles=json.load(download('https://api.figshare.com/v2/collections/3666502/articles?page_size=100',io.BytesIO()))
    print('Figshare volumes',[(a['title'],a['id']) for a in articles if 'files' in a['title'].lower()])
if __name__=='__main__':inventory()
