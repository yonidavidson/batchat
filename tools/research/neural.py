"""Train, edit and compare a three-context attention model on local WAV clips."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import network
import sequence

CLASSES = ('feeding','mating','sleep')
SEEDS = list(range(4701,4706))
ARMS = ('original','edited','continued','retrain','random')


def prepare(groups, holdout):
    labels = {r[2] for rows in groups.values() for r in rows if r[2]}
    sequence.check(labels <= set(CLASSES),
                   'Unsupported labeled context (perch). Use sequence.py for four contexts.')
    train = [r for g,rows in groups.items() if g != holdout for r in rows if r[2]]
    missing = set(CLASSES)-{r[2] for r in train}
    sequence.check(not missing, 'Missing training contexts: '+', '.join(sorted(missing)))
    sequence.check(any(r[2] for r in groups[holdout]), 'Need labeled test clips')

    def audio(rows):
        x = np.stack([r[3] for r in rows])
        # Prepend nine broadband features for the history keys in network.pack.
        bands = x.reshape(len(x),3,28)
        keys = np.stack([v.mean(2) for v in np.array_split(bands,3,axis=2)],2)
        return np.c_[keys.reshape(len(x),9),x]

    a = audio(train)
    mu, scale = a.mean(0), a.std(0).clip(1.e-4)
    batches, targets = [], []
    for g,rows in groups.items():
        stamp = np.array([r[0] for r in rows],dtype=object)
        order = np.argsort(stamp,kind='stable')
        rows = [rows[i] for i in order]
        exact = stamp[order]
        times = np.array(exact-exact[0],dtype=float)
        sequence.check(np.all((np.diff(times)==0)==(exact[1:]==exact[:-1])),
                       'Time precision lost. Shorten the recording timeline.')
        x = ((audio(rows)-mu)/scale).clip(-4,4)
        data = network.pack(x,times)
        # If 48 would split a tied group at the oldest boundary, exclude that group.
        left = times.searchsorted(times)
        start = (left-48).clip(0)
        split = (start>0) & (times[start]==times[(start-1).clip(0)])
        begin = np.where(split,times.searchsorted(times[start],side='right'),start)
        count = left-begin
        omit = np.arange(48)[None,:] >= count[:,None]
        data[1][omit] = 0
        data[2][omit] = -1.e5
        ii = np.array([i for i,r in enumerate(rows) if r[2]],dtype=int)
        y = np.array([CLASSES.index(rows[i][2]) for i in ii],dtype=int)
        if g == holdout:
            test = network.take(data,ii), y, [(rows[i][1],int(count[i])) for i in ii]
        elif len(ii):
            batches.append(network.take(data,ii))
            targets.append(y)
    return tuple(np.concatenate(v) for v in zip(*batches)), np.concatenate(targets), test


def compare(groups,holdout):
    data,y,(test,truth,meta) = prepare(groups,holdout)
    outputs = {k:[] for k in ARMS}
    for seed in SEEDS:
        original, continued = network.train(data,y,seed)
        fresh, = network.train(data,y,seed+100,epochs=20)
        edited = network.edit(original)
        random = network.edit(original,random_seed=100*seed)
        np.testing.assert_allclose(np.linalg.norm(random['out']-original['out']),
                                   np.linalg.norm(edited['out']-original['out']))
        for arm, params in zip(ARMS,(original,edited,continued,fresh,random)):
            outputs[arm].append(network.forward(params,test))
    pred = {key:np.mean(scores,axis=0).argmax(axis=1) for key,scores in outputs.items()}
    before = pred['original']==truth
    summary = dict(model='Experimental three-context WAV attention',holdout=holdout,seeds=SEEDS,
                   training_labels=len(y),test_labels=len(truth),test_history_only=len(groups[holdout])-len(truth),
                   classes=CLASSES,variants={})
    for key,p in pred.items():
        hits = p==truth
        cm = np.bincount(3*truth+p,minlength=9).reshape(3,3)
        valid = cm.sum(1)>0
        summary['variants'][key]=dict(
            answers=len(p),coverage=len(p)/len(truth),correct=int(hits.sum()),accuracy=float(hits.mean()),
            balanced_accuracy=float((cm.diagonal()[valid]/cm.sum(1)[valid]).mean()),
            corrected=int((hits&~before).sum()),lost=int((~hits&before).sum()),
            gain_points=100*float(hits.mean()-before.mean()),matrix=cm.tolist(),
            seed_accuracy=[float((s.argmax(1)==truth).mean()) for s in outputs[key]])
    rows = []
    for i,(rid,n) in enumerate(meta):
        safe = ("'" if rid.startswith(('=', '+', '-', '@')) else '')+rid
        rows.append([safe,CLASSES[truth[i]],n]+[CLASSES[pred[k][i]] for k in ARMS])
    return summary,rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('--holdout',required=True)
    parser.add_argument('--out',required=True,type=Path)
    args = parser.parse_args()
    try:
        path = args.out
        path.mkdir(parents=True,exist_ok=True)
        files = [path/'neural-summary.json',path/'neural-predictions.csv']
        sequence.check(not any(p.exists() for p in files),'Choose a fresh results directory')
        with threadpool_limits(1):
            summary,rows = compare(sequence.read_manifest(args.manifest,args.holdout),args.holdout)
        report = json.dumps(summary,indent=2,allow_nan=False)
        with files[1].open('x',encoding='utf8',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id','observed','prior_calls',*ARMS])
            writer.writerows(rows)
        with files[0].open('x',encoding='utf8') as f:
            f.write(report+'\n')
        print(report)
    except (OSError,ValueError,csv.Error) as e:
        parser.error(str(e))


if __name__=='__main__':
    main()
