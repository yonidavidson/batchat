"""Train from scratch for each group. Usage: python tools/colonies/run.py to16"""
import csv
import json
import sys
from pathlib import Path
import numpy as np
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import StratifiedShuffleSplit

from design import (ROSTERS, CONTEXTS, METHODS, SPLITS, LIMIT, SEEDS, participants,
                    read_inventory, residents, select, tag)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'four'))
from neural import embed, probe
from mixture import Mixture

OUT = Path('results')
OUT.mkdir(exist_ok=True)

class Archive:
    def __init__(self, rows):
        self.mfcc,self.bands = {},{}
        for v in sorted({r['vol'] for r in rows}):
            root = Path('raw')/f'files{v}'
            for arrays,key,width in ((self.mfcc,'mfcc',64),(self.bands,'bands',29)):
                arrays[v] = np.memmap(root/(key+'.f32'),mode='r',dtype='<f4').reshape(-1,width)

    def read(self,v,i,n):
        return self.mfcc[v][i:i+n]

    def spectrogram(self,r):
        x = self.bands[r['vol']][r['pos']:r['pos']+r['n']]
        return x[:,:28],x[:,28]>0

def summary(y,preds):
    results = {}
    for name,values in zip(METHODS,preds.T):
        m = confusion_matrix(y,values,labels=range(4))
        recall = m.diagonal()/m.sum(axis=1)
        results[name] = dict(ba=float(recall.mean()), correct=int(m.trace()), matrix=m.tolist())
    return results

def sensitivity(test,y,full):
    # Fix predictions. Omit one caller at a time when computing the score.
    callers = np.array([r['caller'] for r in test])
    out = {}
    for b in sorted(set(callers.tolist())):
        keep = callers!=b
        if len(set(y[keep]))<4:
            out[b] = None
            continue
        reduced = summary(y[keep],full[keep])
        out[b] = {k:v['ba'] for k,v in reduced.items()}
    return out

def compare(labeled,background,skipped,source,dest):
    name = tag(source,dest)
    train,test,bg = select(labeled,background,source,dest)
    rows = train+test
    clips = Archive(rows+bg)
    y = np.array([CONTEXTS.index(r['code']) for r in rows])
    tr = np.arange(len(train))
    te = np.arange(len(train),len(rows))
    print('FOLD',name,len(tr),len(te),'labels',np.bincount(y[tr]),np.bincount(y[te]),flush=True)
    # Same algorithms and fixed regularization as the first experiment.
    # Retrain the band encoder with only unlabeled source-colony inputs.
    images = [clips.spectrogram(r) for r in rows]
    raw,latent,combined,n = embed([x[g] for x,g in images],images[:len(train)],6)
    mix = Mixture(bg,rows,clips.read)
    direct,_,matched,m = embed(mix.x,[(x,np.ones(len(x),bool)) for x in mix.background],30)
    features = [(raw,.1),(latent,1.),(combined,.001),(direct,.001),(matched,.001)]
    assert mix.count==3900
    def predict(ids):
        return np.column_stack([mix.classify(y,ids,te)]+[
            probe(x,y,ids,te,c) for x,c in features])
    full = predict(tr)
    stats = summary(y[te],full)
    audit = dict(name=name,source=source,destination=dest,train_n=len(train),test_n=len(test),
        train_class=np.bincount(y[tr]).tolist(),test_class=np.bincount(y[te]).tolist(),
        train_residents=sorted(residents(source)),test_residents=sorted(ROSTERS[dest]),
        train_participants=sorted(participants(train+bg)),test_participants=sorted(participants(test)),
        train_callers=sorted({r['caller'] for r in train}),test_callers=sorted({r['caller'] for r in test}),
        background_files=len(bg),syllables=mix.count,unseen_channels=mix.fallback,
        band_windows=n,mfcc_windows=m,excluded=skipped,metrics=stats,
        test_counts_by_caller={b:[sum(r['caller']==b and r['code']==c for r in test)
                                  for c in CONTEXTS] for b in sorted({r['caller'] for r in test})})
    audit['without_caller'] = sensitivity(test,y[te],full)
    print('SCORES',name,{k:round(v['ba']*100,2) for k,v in stats.items()},flush=True)
    predictions = [full]
    columns = list(METHODS)
    # Isolate label budget. All versions can use the same *unlabeled* source
    # recordings. Only the labels available for adaptation and probes change.
    if source in ((16,),(17,)) and dest in (16,17) and len(tr)>LIMIT:
        audit['subsets'] = {}
        for seed in SEEDS:
            split = StratifiedShuffleSplit(n_splits=1,train_size=LIMIT,random_state=seed)
            idx,_ = next(split.split(tr,y[tr]))
            assert len(set(idx))==LIMIT
            trial = predict(np.sort(idx))
            predictions.append(trial)
            columns.extend(f'{method}_{seed}' for method in METHODS)
            audit['subsets'][seed] = dict(counts=np.bincount(y[idx]).tolist(),metrics=summary(y[te],trial))
        print('SMALL',name,{k:round(100*np.mean([r['metrics'][k]['ba'] for r in
                  audit['subsets'].values()]),2) for k in METHODS},flush=True)
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['file','volume','date','caller','listener','context']+columns)
        for r,p in zip(test,np.column_stack(predictions),strict=True):
            writer.writerow([r['file'],r['vol'],r['day'],r['caller'],r['other'],r['code']]
                            +[CONTEXTS[i] for i in p])
    (OUT/(name+'.json')).write_text(json.dumps(audit,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':
    data = read_inventory()
    for groups,held in SPLITS[sys.argv[1]]:
        compare(*data,groups,held)
