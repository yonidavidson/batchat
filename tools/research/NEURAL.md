# Test a weight edit on new bat recordings

This local experiment fits a new three-class neural network on your WAV files. It uses the attention and weight-editing code in [network.py](network.py). The private experiment used scores from earlier models as inputs. Here the inputs are spectral features extracted from WAVs, so the results cannot reproduce the private scores or validate v46.

## Run from the repository root

Use the same Python environment and [manifest rules](SEQUENCE.md) as the isolated-versus-sequence experiment. Python 3.12 with NumPy, SciPy, scikit-learn and threadpoolctl is sufficient.

```sh
python3 -m pip install numpy scipy scikit-learn threadpoolctl
python3 tools/research/network.py
python3 tools/research/test_neural.py
python3 tools/research/neural.py calls.csv --holdout B --out neural-results
```

The smoke test creates temporary synthetic WAVs with arbitrary labels. It exercises training and export, then deletes these files. Its results carry no scientific interpretation.

The CSV header is `id,wav,colony,seconds,label`. Use unique IDs, one full-speed clip per row and increasing elapsed times within each colony, with ties permitted. WAV paths are relative to the manifest. Supply 16-bit PCM mono or stereo, 32–384 kHz and 0.2–12 seconds. Mark a clip available when it is complete. Blank labels supply acoustic history only.

Include **feeding, mating and sleep** in training and at least one labeled clip in the held-out colony. The program rejects labeled perch displays. Use the [four-context baseline](SEQUENCE.md) if your protocol covers them. Choose the eligible population before seeing any results. Record all exclusions. Avoid repeated interactions and shared bats across splits.

## What changes?

Each fit standardizes 84 spectral statistics and nine broad-band summaries using labeled training rows only. The three attention heads use the nine summaries from up to 48 strictly earlier clips in the same colony. Their time priors decay over 90, 900 and 7,200 seconds. Equal-time calls never enter one another’s history. A tied set crossing the 48-call limit is omitted as a unit. The model never receives identity or clock phase as a feature.

Each variant predicts exactly the same labeled test rows. Decisions use the mean logits of five fits. Seeds 4701 through 4705 give the original 20-epoch networks.

- **Edited** removes 75% of the projection of the mating-versus-sleep weight contrast onto the feeding direction. Only the last layer changes. There is no additional fitting.
- **Continued** performs five extra training epochs on each original fit.
- **Retrain** starts over for 20 epochs with seeds 4801 through 4805.
- **Random** replaces the directed edit with one deterministic random direction of equal norm per fit, seeded by 100 times the original seed.

## Read the local results

The file `neural-summary.json` reports accuracy, mean recall across contexts observed in the test labels, coverage, seed accuracies, and correct calls gained and lost relative to the original. Matrices use observed rows and predicted columns in feeding, mating, sleep order. All valid labeled clips receive an answer. Keep `neural-predictions.csv` private because it contains clip IDs. An apostrophe protects IDs beginning with formula characters in spreadsheets.

Positive changes in one colony are exploratory. Retraining seeds and random directions are sensitivity checks. Freeze the comparison before evaluating another independent colony.
