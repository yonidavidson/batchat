# Reproducing BatChat v38

[Results and caveats](../../data/v38) · [Plan](PLAN.md) · [Transformer](transformer.md) · [Frozen reference](week.md) · [Expanding reference](online.md)

Run from the repository root. The public reports contain aggregates. The training scripts write per-recording outputs locally under `bench38/`.

## Quick check

```sh
python3 tools/v38/verify.py
```

This uses only the Python standard library. It checks all confusion matrices, the v37 reference, weekly and fortnightly exact tests and selection from 3,600 settings.

## Training

Use Python 3.12, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 and PyTorch 2.8.0 CPU. Follow the [v37 input instructions](../v37/README.md#inputs) for the original raw volumes and the v35 and v36 acoustic features. Keep the raw event tables and MFCC archives from volumes 210–221. Use the v37 extraction step to create `audit37/cohort.npz` with both role partitions. The full v37 search is unnecessary.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 tools/v37/extract.py
python3 tools/v38/long38.py
python3 tools/v38/check_long38.py
python3 tools/v38/specialist.py
python3 tools/v38/compare38.py
```

The last step writes `data/v38/comparison.json` and `weeks.csv` plus the local `bench38/additional.csv`. D is the v37 baseline, S uses the same labeled source data and E adds labeled source contexts. All three share a target partition in each direction. The remaining columns are diagnostics.

## Replay and exploratory search

```sh
python3 tools/v38/firstweek38.py
python3 tools/v38/short.py
python3 tools/v38/test_expanding.py
python3 tools/v38/online38.py
python3 tools/v38/short.py --online
python3 tools/v38/history.py
python3 tools/v38/symmetric.py
python3 tools/v38/verify.py
```

The first five commands use only the extracted cohort and raw event times in addition to the code. The final two training programs require v35 band features, v36 features, order models and truth files from [v36](../../data/v36/README.md#reproduce) plus the v38 Transformer and specialist predictions above. Outputs include `short.json`, `online.json` and the two development grids. BA is a fraction in JSON and a percentage in the grids. The selection check uses the published v37 offline metrics. Training and floating-point differences between platforms may change borderline classifications.
