# Reproduce the summer transfer test

[Results](../../data/v39) · [Plan](PLAN.md) · [Original model](../v38) · [CC0 archive](https://doi.org/10.6084/m9.figshare.c.3666502)

## Check published results

Run `python3 tools/v39/verify.py` from the repository root. This uses only the Python standard library. It checks matrix dimensions, missing-class handling, counts, exact model summaries, weekly contributions and leave-one-week-out sensitivity. To verify a local replay against every scored call, append `bench39/predictions.csv`.

## Rebuild the original fits

We used Python 3.12, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 and PyTorch 2.8 CPU for local training. First rebuild the [v38 inputs and prediction caches](../v38/README.md). This includes the v36 band and order features, v37 cohort and v38 reference outputs for expanding calibration and the selected symmetric model. Use the source data in raw/files201 through raw/files221. The checks below validate the rebuilt models against the original v38 settings before testing the new data.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 tools/v39/fit39.py
python3 tools/v39/archive39.py
python3 tools/v39/predict39.py --check
```

The Transformer weights are reconstructed with two seeds for each source and each information regime. The specialist uses the original three seeds. No hyperparameters are selected on the summer data. In the original run the reconstructed Transformer probabilities matched the original arrays exactly. The archive rule reproduced all 12,096 decisions. Other numerical libraries may introduce minor differences.

## Prepare and score the new targets

Use NumPy 2.2.6 and SciPy 1.15.3 for the original acoustic frontend in the first loop. Six independent extraction jobs can run in parallel on separate machines. The script checks the Figshare MD5 for each ZIP and discards the downloaded audio after extracting the features. Collect the resulting `extract39/features-*.npz` files on the training machine. The remaining steps use the local training environment.

```sh
for v in 101 102 103 104 105 106
do
    python3 tools/v39/prepare39.py "$v"
done
python3 tools/v39/assemble39.py
python3 tools/v39/predict39.py
python3 tools/v39/score39.py
python3 tools/v39/verify.py bench39/predictions.csv
```

The assembly script checks the two archive tables against their original checksums. It separates context and identity from acoustic inputs and checks for overlapping rosters, recordings and decoded waveform hashes. It processes clips with a single annotation and at least one 20 ms voiced window, using the annotated interval and the original preprocessing. Relative seconds follow the timestamp in the recording filename, consistent with v38. The full input stream is built before any context filtering.

`predict39.py` never reads the summer labels. It refits the source-only statistical heads and specialist, restores the Transformer weights and checks earlier-only predictions after shifting time by 17,291 seconds and dropping every event beyond the first 512 post-calibration calls. The archive arm uses future calls by design. `score39.py` joins the sealed contexts after prediction. It exports aggregates under `data/v39/` and keeps the record-level audit under `bench39/`.
