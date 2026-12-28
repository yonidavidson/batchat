# Reproduce the v43 comparison

[Results](../../data/v43) · [Plan](PLAN.md) · [Replay discrepancy](REPLAY.md) · [Exploratory additions](FOLLOWUP.md)

Run from the repository root. Public checks need only Python 3.

```sh
python3 tools/v43/verify.py
```

The public verifier checks the confusion matrices, counts, paired differences, attention and routing summaries, and the exact two-colony sign-flip calculation. With the private audit directory as an argument, it also reconstructs the results, pairs and 13 weekly omissions from the archived decisions.

## Inputs

Follow the [v40](../v40), [v41](../v41) and [v42 group 8](../v42) preparation steps. Keep raw/files201 through raw/files221 with rows.json and bands.f32, audit37/cohort.npz, bench40/adult10.npz and target1.npz and target2.npz, bench41/older9.npz and bench42/room8/target8.npz. Use the same decoded samples and ordering. The experiment used Python 3.12, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 and CPU PyTorch 2.8.0. The v42 calibration module supplies only the function that extracts spectral features from power bands. No call to its channel assignment or classifier is made.

## Fit and predict

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for arm in C10 N Q T R; do
    python3 tools/v43/experts43.py "$arm" source
    python3 tools/v43/experts43.py "$arm" target
    if [ "$arm" != C10 ]; then python3 tools/v43/experts43.py "$arm" no9; fi
done
python3 tools/v43/attention43.py
python3 tools/v43/attention43.py --no9
cp bench43/attention/attention.json data/v43/
cp bench43/no9/attention/attention.json data/v43/no9/
python3 tools/v43/router43.py
for g in 1 2 8; do python3 tools/v43/fusion43.py "$g"; done
python3 tools/v43/follow43.py
```

The source proxies train on 17 for predictions in 10 and 16, and on 10 for predictions in 9 and 17. Their rosters must be disjoint. Use only post-calibration labelled source events covered by every path. Proxies have less training diversity than deployed experts. The C10 model configuration was previously chosen using groups 16 and 17, so these are separate fits with a shared historical design. The stricter run excludes group 9 from all training and routing. The interval hypothesis was informed by past work including that group.

For a full replay of the original scoring, supply the **archived** v42 evaluation files in a local directory. It must contain extra/predictions.csv, no9/extra/predictions.csv and room8/predictions.csv from the v42 audit. Use the same file list and labels for all arms. Never put private predictions in the public site.

```sh
python3 tools/v43/score43.py /path/to/unpacked-v42-audit
python3 tools/v43/verify.py
```

The saved X decisions provide the historical reference. XR is independently recomputed and is the base for v43 corrections. Preserve both. Recomputing the v42 paths with the documented versions changed the decisions of N and T. The underlying reason is unresolved. A new fit may differ again. The v43 private archive includes probabilities and weights for audit without refitting.
