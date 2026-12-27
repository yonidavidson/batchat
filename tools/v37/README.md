# Reproducing BatChat v37

Run from the project root. The [results](../../data/v37/README.md) describe the scoring populations, uncertainty and the separate temporal test. Public tables contain aggregates. The training and evaluation programs write record-level predictions locally.

## Quick audit

```sh
python3 tools/v37/verify.py
```

This standard-library check validates the reported matrices and class counts, the count of screened settings, contributions from 21 shared calendar weeks, exact two-sided sign flips, 14-day regrouping and Holm correction. It uses no downloaded recordings.

## Inputs

Use Python 3.12 with NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 and PyTorch 2.8.0 CPU. Follow the [v36 preparation](../../data/v36/README.md#reproduce) including v35 band validation. Keep the complete MFCC cache from raw/files210 through raw/files221 for the role-uncertain test. The v35 compact spectral files alone exclude the additional clips. Source volumes can be rebuilt with `python3 tools/four/colony_volumes.py NUMBER`. Allow substantial disk space for the raw data.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
```

## Matched test

Run these steps independently of the development sweeps. [Plan](PLAN.md) and [addendum](ADDENDUM.md) record the comparison family. Group 16 and group 17 each contribute one labeled training stream and one evaluation stream with uncertain speaker roles. All arrays have class order 3, 9, 10, 12. The extracted views are per-call MFCC location and spread, within-syllable differences, log rhythm statistics and a coarse contour. We compare four balanced classifiers. All use the same four original views and their own stream's empirical ranks. Model A uses current sound. B adds earlier calls. C adds a neural residual and a transition filter. D uses additional activity and sound summaries, a different discriminant shrinkage value and the transition filter.

```sh
python3 tools/v37/extract.py
python3 tools/v37/paired.py
```

For distributed extraction, use `python3 tools/v37/extract.py --volume NUMBER` for each volume and put all 12 resulting cohort-NUMBER.npz files under audit37/. Use `python3 tools/v37/extract.py --merge` in place of the first command. The original run used NumPy 2.2.6 to extract the four views before scoring with the versions above. Compare audit37/secondary.json and audit37/week_contributions.csv with the published files.

## Replay the frozen history checks

```sh
python3 tools/v37/archive37.py
python3 tools/v37/audit37.py --out bench37/archive
python3 tools/v37/frozen37.py
python3 tools/v37/audit37.py --out bench37/rnn37
```

The first two commands replay activity history and the last two replay the residual neural network. Each scores two young groups in batch and with first-week calibration, then two adult groups in batch. Full training is repeated on the other chamber in each comparison. The short calibration tests remove the future suffix and check prefix invariance. The v36 matrices must match the archived reference. The second script independently checks event order, paired identities and unique audio hashes.

## Replay the development search

First run both frozen checks above. The acoustic and neural grids are independent. The final audit consumes both.

```sh
python3 tools/v37/neural37.py --target 16
python3 tools/v37/neural37.py --target 17
python3 tools/v37/neural37.py
python3 tools/v37/filter37.py
python3 tools/v37/trajectories.py --out bench37/alt37
python3 tools/v37/experts.py --out bench37/alt37
python3 tools/v37/audit_experts.py --out bench37/alt37
python3 tools/v37/persistence.py --out bench37/alt37
python3 tools/v37/audit_experts.py --stem persist --out bench37/alt37
python3 tools/v37/activity.py
python3 tools/v37/refine.py
python3 tools/v37/evaluate37.py
```

The combined evaluation writes to bench37/report. The `past` rule is extra_context-shrink-o0.33-T. The other selected rules are listed in KEYS in evaluate37.py. The two activity grids express balanced accuracy in percent. Other CSV grids report fractions. A repeated rule can appear in more than one stage. The sign-flip search sensitivity enumerates all signs up to global symmetry and takes the maximum absolute normalized paired change over all 3,542 entries on each draw. Use the separate matched test for the fixed comparisons. Cross-platform numerical differences may alter isolated borderline predictions.
