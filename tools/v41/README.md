# Reproduce the small-network study

[Results](../../data/v41) · [Plan](PLAN.md) · [v40 inputs](../v40)

Run from the repository root. To verify all published matrices, class supports, week omissions and the previous reference with the Python 3 standard library, run

```sh
python3 tools/v41/verify.py
```

## Fit and score

Follow [v40](../v40/README.md) through scoring. Keep the complete raw volumes and summary caches. The two target archives contain unlabelled inputs from all 11,541 clips. We use the unaltered C10 probabilities from bench40, the original FileInfo.csv from bench39/source for recording channels, and the complete adult10.npz. Earlier extractions use their own pinned environments. For this stage we used Python 3.12, CPU PyTorch 2.8.0, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Small floating-point differences across platforms can change close decisions.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 tools/v41/older41.py
python3 tools/v41/neural41.py
python3 tools/v41/sequence41.py
python3 tools/v41/trees41.py
python3 tools/v41/transfer41.py
# Only after both complete, four-way probability tables have been saved
python3 tools/v41/score41.py
python3 tools/v41/diagnostics41.py
python3 tools/v41/verify.py bench41/predictions.csv bench40/predictions.csv
```

For distributed adult extraction, run older41.py --volume N for each of 201–210, collect the ten archives under bench41/older-parts, then use older41.py --merge. The waveform and event ID checks are run against the unlabelled streams. Ranks and summaries for target events after warm-up exclude the current timestamp. The shift test adds 17,291 seconds to an input prefix and checks the probabilities and decisions through the next 512 events. Predictions are joined to the v40 list only at scoring. Per-recording files remain local.

## Models

- **N** averages logits over seeds 4113 and 4121. A call is represented as 64 time bins with 28 spectral fractions, activity and log power. Three temporal convolutions have 32, 48 and 48 channels. Mean and maximum pooling join an 80-unit path over v40 spectral summaries and earlier activity. Each fit has 84,932 trainable parameters.
- **Q** uses seeds 4163 and 4177. A 32-unit GRU processes 12 earlier calls, elapsed gaps and a validity mask. Its state joins a 72-unit representation of the present event. Each fit has 50,836 parameters. Both neural models use 12 epochs with class-balanced sampling, AdamW and label smoothing of 0.055.
- **T** averages two histogram gradient boosting classifiers on spectral shape, modulation, temporal changes and prior statistics. **R** fits each adult stream separately with the two linear methods in the plan. R and Q can use unlabelled background history during training. N and T use the known-role subset.
- **U** averages log probabilities with weights 2 for each of C10, N, Q and R, and 1 for T. **F** multiplies U feeding by 1.6 and display by 0.75 and renormalizes. No class is disabled.
- **D** learns to predict the more feeding-associated channel from the first week's ranks and activity. Its clipped signed decision score adjusts the feeding logit of F. **M** uses the actual channel for every event and adjusts the feeding logit of U. See the [locked rules](PLAN.md) for details.

## Additional controls

The diagnostics script removes each network in turn and then both, rescales the remaining log weights and keeps F's class factors fixed. It also measures a two-choice microphone shortcut and swaps the two channel assignments in M. These are secondary checks after scoring.

To repeat the comparison without **any** training events from room 9, run

```sh
python3 tools/v41/no9.py
python3 tools/v41/no9.py --score
python3 tools/v41/channel41.py > bench41/no9/channel.json
python3 tools/v41/verify.py bench41/no9/predictions.csv bench40/predictions.csv no9
```

This run reuses C10, excludes room 9 from all other fits and repeats the original decision rules unchanged. The runner checks source declarations and uses temporary scripts. Outputs are kept separately under bench41/no9. The published no9 subdirectory contains aggregate files only.
