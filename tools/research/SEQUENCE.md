# Do earlier calls help in a different colony?

This CPU experiment trains two classifiers on your segmented WAV files. One uses the current call alone. The other adds the sound and spacing of up to 48 earlier calls. Both use exactly the same training and test examples, class weighting and logistic regression settings. The script works locally. This is a separate research baseline. Its scores cannot reproduce or validate BatChat v34, v46 or the browser model.

## Quick start

Run from the project root in a Python 3.12 environment. The tested versions were NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. Install the dependencies once if needed.

```sh
python3 -m pip install numpy scipy scikit-learn
python3 tools/research/test_sequence.py
python3 tools/research/sequence.py demo
```

The demo converts the 16 public examples in `dist/colony.json` and `dist/colony.pcm` to temporary WAVs. It assigns eight reference clips and eight example clips to **artificial groups with invented times**. This illustrates the workflow only. Ignore the demo percentages when assessing scientific performance. Add `--out demo-results` to inspect the output files.

## Test a held-out colony

Prepare a UTF-8 CSV with one row per completed clip. The sample below illustrates the format with placeholder paths.

```csv
id,wav,colony,seconds,label
A01,clips/A01.wav,A,0,feeding
A02,clips/A02.wav,A,5.6,sleep
A03,clips/A03.wav,A,20,feeding
B01,clips/B01.wav,B,1,
B02,clips/B02.wav,B,15,feeding
B03,clips/B03.wav,B,29.2,sleep
```

- Give each clip a unique ID. Paths are relative to the manifest directory or absolute. Use one full-speed isolated Egyptian fruit bat interaction per WAV, 16-bit PCM, 32–384 kHz, 0.2–12 seconds, mono or stereo. The model reads the first channel.
- Use one continuous timeline per colony. Enter nonnegative decimal seconds at which the entire clip became available, measured from a common origin within each colony. Use up to 12 digits before the point and 9 after. Keep real gaps. Never interleave unrelated sessions or reuse the same timeline after a clock reset.
- Allowed labels are `feeding` (food dispute), `mating` (mating protest), `perch` (perch display) and `sleep` (sleep-cluster interaction). Leave the final field empty to use a call only as history. Establish labels separately from the audio model, ideally from synchronized video.
- Choose the test colony before fitting. All other colonies train the models. Include at least two training classes and one labeled test clip. Aim for adequate examples of every target context in each colony. Keep shared individuals, repeated events and related recordings out of the opposing split. The script rejects duplicate IDs, duplicate first-channel PCM and identical analyzed audio crops throughout the manifest. It cannot identify all near-duplicates or shared bats.
- Input validation stops the run on bad WAVs, insufficient signal, malformed rows or invalid times. Record and report exclusions and reasons before comparing models. Never remove errors simply because a prediction failed.

```sh
python3 tools/research/sequence.py run calls.csv --holdout B --out results
```

Use a fresh results directory. The script refuses to replace previous output files. It prints the report and writes two files.

- **summary.json** contains support, confusion counts by observed row and predicted column, recall, accuracy, coverage and changes in correct calls. Positive gain in percentage points favors the sequence model. Balanced accuracy gives each observed test class equal weight. Classes absent from training still count when observed at test time. The model cannot predict those classes. Coverage is 100% of valid labeled test rows because neither classifier abstains.
- **predictions.csv** includes the held-out IDs, observed labels, number of prior clips and both decisions. Keep this file private. IDs starting with formula characters receive a leading apostrophe. Check identifiers and colony names before sharing any output.

## Method and interpretation

The script downsamples to 32 kHz and uses up to 1.5 seconds around the strongest 32 ms block. It summarizes 28 log-power bands from 0.5 to 14.5 kHz with means, standard deviations and average absolute changes over active frames. For each clip, only strictly earlier clips from the same colony can enter history, including unlabeled clips. Simultaneous clips never inform each other. A tied group that would straddle the 48-call boundary is omitted as a unit.

At each decay time of 10, 120 and 1,800 seconds, a prior clip receives weight exp(−mean squared feature difference / 0.02 − gap / decay time). The feature set adds the weighted mean change from the current clip, with 0.25 added to the denominator, log of one plus total weight, and decay of the most recent gap. These fixed attention weights require no label training. Each model standardizes its features on training rows only and fits class-balanced logistic regression with C = 0.05. Colony names, IDs, absolute times and earlier labels are excluded as predictors.

Compare both models on the same labeled clips and examine the corrected and lost counts. A single held-out group cannot establish generalization. Freeze decisions before collecting additional independent groups. For multiple groups, report each held-out result separately and account for within-group dependence. Calls used in model development cannot provide independent confirmation.
