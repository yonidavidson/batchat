"""Independent public recount. Add --local to recheck all prediction rows."""
from pathlib import Path
from math import isclose
import argparse, csv, json

CODES=(3,9,10,12)
def read(path):
    with path.open() as f: return list(csv.DictReader(f))

def check(folder,local):
    archive=json.loads(Path('data/v35/results.json').read_text())
    results=json.loads((folder/'results.json').read_text())
    for src,dst in [(17,16),(16,17),(9,10),(10,9)]:
        manifest=read(Path(f'data/colonies/{src}_to_{dst}.csv'))
        truth=[int(i['context']) for i in manifest]
        assert len({i['file'] for i in manifest})==len(truth)
        if local:
            predictions=read(Path(f'bench36/calls-{dst}.csv'))
            assert len(predictions)==len(truth)
            assert all(a[k]==b[k] for a,b in zip(manifest,predictions)
                       for k in ('file','context','caller','listener'))
        scores=results[str(dst)]
        for k in ('sound','combined','v33','clock','shifted'):
            assert scores[k]['matrix']==archive[str(dst)][k]['matrix']
        for k,m in scores.items():
            cm=m['matrix']
            assert len(cm)==4 and all(len(r)==4 and min(r)>=0 for r in cm)
            if local or k=='v33':
                rows=predictions if local else manifest
                col=k if local else 'encoder'
                recount=[[0]*4 for _ in range(4)]
                for a,r in zip(truth,rows):
                    recount[CODES.index(a)][CODES.index(int(r[col]))]+=1
                assert cm==recount
            counts=[truth.count(code) for code in CODES]
            assert counts==[sum(row) for row in cm]
            hits=[cm[i][i] for i in range(4)]
            assert hits[3]==m['sleep_tp'] and sum(hits)==m['correct']
            assert sum(row[3] for row in cm[:3])==m['sleep_fp']
            assert isclose(m['sleep_precision'],hits[3]/sum(r[3] for r in cm))
            recalls=[h/t for h,t in zip(hits,counts)]
            assert recalls==m['recall'] and isclose(sum(recalls)/4,m['ba'])
        for k in ('full','order','no_gaps','timed'):
            s=scores[k]
            assert s['sleep_tp']==scores['sound']['sleep_tp']+s['sleep_rescued']-s['sleep_lost']
        print(dst,len(truth),'calls',len(scores),'models',round(scores['full']['ba']*100,2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--folder',type=Path,default=Path('data/v36'))
    parser.add_argument('--local',action='store_true')
    check(**vars(parser.parse_args()))
