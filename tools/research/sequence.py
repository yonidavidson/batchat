"""Compare isolated and history-aware bat call baselines on a held-out colony."""
import argparse
import csv
import hashlib
import json
import math
import re
import sys
import tempfile
import wave
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FIELDS = ('id', 'wav', 'colony', 'seconds', 'label')
LABELS = ('feeding', 'mating', 'perch', 'sleep')
HORIZONS = (10, 120, 1800)
RATE = 32000
LIMIT = 48
DEMO = 'Illustration only. Archive clips assigned artificial groups and times. These numbers do not measure generalization.'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def features(path):
    """Use a centered-at-peak crop, 28 spectral bands and frame dynamics."""
    with wave.open(str(path), 'rb') as stream:
        channels, width, rate, n, codec, _ = stream.getparams()
        check(codec == 'NONE' and width == 2 and channels in (1, 2),
              'Expected 16-bit PCM, mono or stereo')
        check(RATE <= rate <= 384000 and .2 * rate <= n <= 12 * rate,
              'Expected 32–384 kHz and 0.2–12 seconds')
        raw = stream.readframes(n)
        check(len(raw) == 2 * n * channels, 'Truncated PCM')
    pcm = np.frombuffer(raw, dtype='<i2')[::channels]
    digest = hashlib.sha256(rate.to_bytes(4, 'little') + pcm.tobytes()).digest()
    k = math.gcd(RATE, rate)
    x = resample_poly(pcm.astype(np.float64) / 32768, RATE // k, rate // k)
    window = np.lib.stride_tricks.sliding_window_view
    power = window(x*x, 1024)[::512].sum(axis=1)
    start = max(0, min(int(np.argmax(power))*512 + 512 - 24000, len(x)-48000))
    x = x[start:start+48000]
    crop_digest = hashlib.sha256(np.rint(x*32768).astype('<i4').tobytes()).digest()
    spec = np.abs(np.fft.rfft(window(x, 512)[::160] * np.hanning(513)[:-1], axis=1))**2
    bands = spec[:, 8:232].reshape(len(spec), 28, 8).sum(axis=2)
    energy = bands.sum(axis=1)
    check(math.sqrt(energy.max()) / 512 >= .00004, 'Insufficient signal')
    active = bands[energy >= .003 * energy.max()]
    check(len(active) >= 5, 'Too few active frames')
    z = np.log10(np.maximum(active / energy.max(), 1.e-6)) / 6
    return np.r_[z.mean(0), z.std(0), np.abs(np.diff(z, axis=0)).mean(0)], digest, crop_digest


def read_manifest(path, holdout):
    groups, ids, fingerprints = defaultdict(list), set(), {}
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        check(reader.fieldnames and sorted(reader.fieldnames) == sorted(FIELDS),
              'Manifest must contain exactly id,wav,colony,seconds,label')
        for line, record in enumerate(reader, 2):
            check(None not in record and None not in record.values(), f'Row {line} has missing or extra fields')
            rid, wav, colony, seconds, label = (record[k].strip() for k in FIELDS)
            check(rid and rid not in ids, f'Row {line} has a missing or duplicate ID')
            check(wav and colony, f'Row {line} needs a WAV and colony')
            check(label in LABELS + ('',), f'Row {line} has an unknown label')
            check(re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,9})?', seconds),
                  f'Row {line} needs nonnegative decimal seconds')
            ids.add(rid)
            try:
                vector, digest, crop = features(path.parent / wav)
            except (wave.Error, EOFError, OSError, ValueError) as e:
                raise ValueError(f'Row {line}, {wav}: invalid input ({e})') from e
            for key in (digest, crop):
                old = fingerprints.setdefault(key, (colony, line))
                check(old[1] == line, f'Duplicate audio in rows {old[1]} and {line}. Remove repeated clips.')
            groups[colony].append((Decimal(seconds), rid, label, vector))
    check(holdout in groups and len(groups) >= 2, 'Provide a valid held-out colony and at least one other colony')
    return groups


def context(x, times):
    """Fixed acoustic attention. No trained projection, series labels or clock phase."""
    n, d = x.shape
    out = np.zeros((n, len(HORIZONS)*(d+2)))
    counts = np.zeros(n, dtype=int)
    left = 0
    for i, t in enumerate(times):
        while times[left] < t:
            left += 1
        start = max(0, left-LIMIT)
        # Never choose part of a tied group at the edge of the history window.
        while 0 < start < left and times[start-1] == times[start]:
            start += 1
        counts[i] = left-start
        if left == start:
            continue
        past = x[start:left]
        lag = np.array([float(t-s) for s in times[start:left]])
        cost = np.mean(((past-x[i])/.1)**2, axis=1) / 2
        for j, scale in enumerate(HORIZONS):
            weight = np.exp(-cost - lag/scale)
            mass = weight.sum()
            out[i, j*(d+2):(j+1)*(d+2)] = np.r_[
                (weight @ (past-x[i]))/(mass+.25), np.log1p(mass), np.exp(-lag[-1]/scale)]
    return np.column_stack([x, out]), counts


def evaluate(groups, holdout):
    train, test = [], []
    for name, rows in groups.items():
        rows = sorted(rows, key=lambda row: row[0])
        times, ids, labels, vectors = zip(*rows)
        xx, counts = context(np.stack(vectors), times)
        target = test if name == holdout else train
        target.extend((rid, label, v, int(count)) for rid, label, v, count
                      in zip(ids, labels, xx, counts) if label)
    check(len(set(r[1] for r in train)) >= 2, 'Need at least two labeled training contexts')
    check(test, 'Need at least one labeled held-out clip')
    classes = sorted(set(r[1] for r in train))
    y = np.array([r[1] for r in test])
    xtrain = np.stack([r[2] for r in train])
    xtest = np.stack([r[2] for r in test])
    total = len(groups[holdout])
    result = dict(holdout=holdout, training_rows=len(train), training_classes=classes,
                  test_stream_rows=total, labeled_test_rows=len(test), history_only_test_rows=total-len(test),
                  test_classes_missing_from_training=sorted(set(y.tolist())-set(classes)),
                  test_with_prior_calls=sum(r[3] > 0 for r in test),
                  notes=['Accuracy and coverage use every labeled test row, including unseen classes.',
                         'Balanced accuracy averages recall over observed test contexts.',
                         'Earlier clips from the same colony can supply acoustic history, never labels.',
                         'The model uses fixed attention and logistic regression. This is separate from BatChat v46.'])
    guesses = {}
    for name, end in [('isolated', len(vectors[0])), ('sequence', None)]:
        clf = make_pipeline(StandardScaler(), LogisticRegression(
            C=.05, class_weight='balanced', max_iter=1500, random_state=46))
        clf.fit(xtrain[:, :end], [r[1] for r in train])
        p = guesses[name] = clf.predict(xtest[:, :end])
        counts = {c: int((y == c).sum()) for c in LABELS}
        recall = {c: float((p[y == c] == c).mean()) if counts[c] else None for c in LABELS}
        result[name] = dict(answers=len(p), coverage=len(p)/len(y), correct=int((p == y).sum()),
                            accuracy=float((p == y).mean()), support=counts, recall=recall,
                            balanced_accuracy=float(np.mean([v for v in recall.values() if v is not None])),
                            confusion={c:{k: int(((y == c) & (p == k)).sum()) for k in LABELS} for c in LABELS})
    a, b = guesses.values()
    result.update(corrected=int(((a != y) & (b == y)).sum()), lost=int(((a == y) & (b != y)).sum()),
                  gain_points=100*(result['sequence']['accuracy']-result['isolated']['accuracy']))
    return result, [(r[0], r[1], r[3], p, q) for r, p, q in zip(test, a, b)]


def make_demo(folder):
    dist = Path(__file__).resolve().parents[2]/'dist'
    bank = (dist/'colony.pcm').read_bytes()
    info = json.loads((dist/'colony.json').read_text())
    path = folder/'demo.csv'
    with path.open('w', newline='', encoding='utf8') as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        for group, subset in [('mock_train','references'), ('mock_test','examples')]:
            for i, r in enumerate(info[subset]):
                name = f'{group}_{i}'
                s = r['offset']*2
                with wave.open(str(folder/(name+'.wav')), 'wb') as w:
                    w.setparams((1, 2, RATE, 0, 'NONE', ''))
                    w.writeframes(bank[s:s+2*r['length']])
                writer.writerow([name,name+'.wav',group,7*i,('feeding','sleep')[r['label']]])
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    run = commands.add_parser('run')
    run.add_argument('manifest',type=Path)
    run.add_argument('--holdout',required=True)
    run.add_argument('--out',type=Path,required=True)
    commands.add_parser('demo').add_argument('--out',type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'demo':
            with tempfile.TemporaryDirectory() as d:
                report, predictions = evaluate(read_manifest(make_demo(Path(d)), 'mock_test'), 'mock_test')
            report = {'warning': DEMO, **report}
        else:
            report, predictions = evaluate(read_manifest(args.manifest, args.holdout), args.holdout)
        formatted = json.dumps(report, indent=2, allow_nan=False)
        if args.out:
            args.out.mkdir(parents=True, exist_ok=True)
            dest = args.out/'predictions.csv'
            summary = args.out/'summary.json'
            check(not dest.exists() and not summary.exists(), 'Choose an output folder without previous results')
            with dest.open('x', newline='', encoding='utf8') as f:
                writer = csv.writer(f)
                writer.writerow(['id','observed','prior_calls','isolated','sequence','illustration_only'])
                for rid, *row in predictions:
                    writer.writerow([("'" if rid.startswith(('=', '+', '-', '@')) else '')+rid,*row,args.command=='demo'])
            with summary.open('x', encoding='utf8') as f:
                f.write(formatted+'\n')
        print(formatted)
    except (ValueError, OSError, csv.Error) as e:
        parser.error(str(e))


if __name__ == '__main__':
    main()
