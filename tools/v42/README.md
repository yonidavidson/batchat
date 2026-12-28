# Reproduce BatChat v42

[Results](../../data/v42) · [First comparison](PLAN.md) · [Longer intervals](FOLLOWUP.md) · [Group 8](ROOM8.md)

Run in the repository root. Python 3 alone suffices to check the published tables, example calculation, weekly deletions and the separate group 8 comparison.

```sh
python3 tools/v42/verify.py
```

## Paired summer comparisons

Use [v41](../v41/) to reconstruct both source regimes, including the complete removal of room 9. Retain the v40 wave-derived summaries and unlabelled streams, bench41 probabilities and decision tables, original tables under bench39/source, raw training caches and audit37/cohort.npz. The fitting environment used Python 3.12, NumPy 2.3.5, SciPy 1.17, scikit-learn 1.8 and CPU PyTorch 2.8. Model seeds are in the scripts. Floating point differences may affect close decisions.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 tools/v42/multitask42.py
python3 tools/v42/multitask42.py --no9
python3 tools/v42/transfer42.py
python3 tools/v42/score42.py
python3 tools/v42/diagnostics42.py
python3 tools/v42/calibration42.py
python3 tools/v42/followup42.py
python3 tools/v42/score42.py --extra
python3 tools/v42/paired42.py
```

The two scoring invocations read the answers only after inference. Main week changes use F as the reference. Follow-up week changes use J. The paired calculation joins both comparisons and checks that every reference decision matches. Source settings remain fixed for both rooms. Calibration starts at the first recorded event. Shifted and truncated runs check the prefix of the stream, including a split through a tied timestamp for the new neural network.

S finds acoustic directions that persist between events up to five positions apart and separated by less than 20 minutes. A generalized eigensystem compares the symmetrized cross-covariance of those pairs with the within-stream covariance plus a ridge of 0.5. In each acoustic view, six directions receive weights proportional to the positive eigenvalue squared and the correlation with F's earlier log score ratio for feeding versus sleep. The result is standardized and averaged over views. The direction used for a block of 256 events uses only data before the block. K centers earlier log scores using the expanding mean and shrinks short histories. J adds both corrections to F and applies the fixed class factors.

X adds 0.8 times the clipped, standardized log ratio of two smoothed rates to the feeding score. The first rate uses one plus the count in the previous two hours divided by two. The second uses one plus the count seven to fourteen hours earlier divided by seven. No hour of day is reconstructed. Repeated schedules may still be informative. W and Y test alternative time contrasts.

V learns from source-group channel labels and has separate outputs for behavioral context and channel. H adds its evidence to J. E uses two balanced logistic regressions to estimate the first-week channel association from the current clip's acoustic envelope and background. Model design used block checks within that week, so their internal scores are development diagnostics. E only reads the initial week of channel IDs. L requires a channel ID on every clip. The two approaches use different inputs from X.

## Animation and interactive example

```sh
python3 tools/v42/example42.py
python3 tools/v42/extension42.py
python3 tools/v42/traces42.py N
python3 tools/v42/traces42.py Q
```

The first two scripts reproduce aggregate scores. The traces rerun both training seeds and compare the resulting decisions to the stored probabilities. They emit only mean layer activations from the first seed under bench42. The display uses 16 selected cases, with no recording identifiers. The site recomputes the geometric pool and adjustment for all 31 nonempty subsets of the five inputs. The later history-dependent adjustments are shown with the full ensemble.

## Single-microphone group

```sh
python3 tools/v42/room8input.py
for arm in C10 N Q T R
do
    python3 tools/v42/room8fit.py "$arm"
done
for arm in N Q T R
do
    python3 tools/v42/room8fit.py "$arm" --no9
done
python3 tools/v42/room8.py
python3 tools/v42/room8.py --score
cp bench41/predictions.csv bench42/reference41.csv
cp bench41/no9/predictions.csv bench42/no9/reference41.csv
python3 tools/v42/verify.py bench42
```

The input script downloads Figshare files106.zip (1.1 GB) and verifies its archive checksum. Alternatively supply the original ZIP with the --archive option. The script checks file IDs and hashes of decoded audio, applies the same segment filter and writes a label-free archive plus a separate answer file. Each model fits on source recordings only. C10 already excludes room 9. A single channel cannot support the two-channel calibration experiments.

Keep bench42 private. Only aggregate files under data/v42, code and public media are needed on the website.
