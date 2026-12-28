# Reproduce BatChat v40

[Study and results](../../data/v40) · [Plan](PLAN.md)

Run from the repository root. The quick check requires Python 3 only.

```sh
python3 tools/v40/verify.py
```

It checks selection from the 140 source settings, the v39 reference, all 4 × 4 matrices, pooled counts, the equal-colony score and 13 shared-week omissions. With local predictions available, the last command below also checks each call and its original v39 comparison.

## Inputs

Use the [v39 protocol](../v39/) to create the identical summer feature shards in extract39, the two original CSV tables under bench39/source and the baseline bench39/predictions.csv. For source data retain the raw event tables and band features for volumes 201–221, including all MFCC frames for 201–210. Create audit37/cohort.npz with [the v37 extraction](../v37/README.md#matched-test). The compressed every-fourth-frame spectral cache does not contain enough information for the original summaries. Rebuilding the raw features requires the public CC0 Figshare volumes and sufficient temporary disk space.

The original v37-compatible acoustic extraction used NumPy 2.2.6 and SciPy 1.15.3. We used Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0 for fitting and evaluation. The earlier v39 reference requires its own environment including PyTorch. The new estimators do not require PyTorch.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 tools/v40/inputs40.py
python3 tools/v40/adult40.py
python3 tools/v40/context40.py
python3 tools/v40/band40.py --raw raw --bench bench40 --out bench40/band
python3 tools/v40/transfer40.py
python3 tools/v40/score40.py
python3 tools/v40/verify.py bench40/predictions.csv bench39/predictions.csv
```

To process colony 10 by volume use `python3 tools/v40/adult40.py --volume N` for each N from 201 to 210, collect all ten shards under bench40/adult-parts, then use `--merge` instead of the second command above. The original run recovered the full source frames from the earlier acoustic extraction jobs. The overlapping source volume 210 yielded exactly the same v37 features.

The source screen uses four-class mean recall in two opposite directions. For each of five views it compares four classifiers, three log-score blends and four levels of class-score centering. The selected discriminant has shrinkage 0.55. We subtract half the cumulative earlier mean of each class score, then apply softmax. Source-only validation uses whole-source batch statistics. Each target instead uses an expanding reference, excluding the current timestamp after the initial week. The order and interval features carry no clock of day.

The final scorer is the only new step that reads the summer answers. It consumes only the archived v39 scored rows after inference. Results and aggregate diagnostics go under data/v40. Private per-call decisions stay in bench40. Group 10 must be present to reproduce all published models. Small numerical differences across platforms may affect borderline decisions.
