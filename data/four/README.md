# Four-way context benchmark

We evaluated 2,130 recordings from 9 adult female Egyptian fruit bats, with the same test calls for each method. The live two-way demo remains a separate task.

With a new call from a familiar bat, the predictive model using the same features as the paper’s method improved balanced accuracy by **3.9 percentage points** over the reconstructed baseline (95% paired interval -2.0 to 10.2 points). The interval includes zero, so the advantage could reflect which bats we sampled. The original BatChat combination scored 62.7% on that test.

When we held out an entire bat, the original BatChat combination had the highest score. Its advantage over the reconstructed baseline was **6.0 points** (95% paired interval -7.0 to 12.5 points). The interval includes zero, so we cannot confidently say BatChat will do better on the next unfamiliar bat.

| Model | New call | New caller | Count filter, new call | Difference from GMM on new callers (pp) | 95% interval (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reconstructed GMM–UBM | 63.2% | 46.4% | 62.1% | 0.0 | Reference |
| Direct frequency bands | 64.0% | 50.5% | 65.3% | +4.2 | -3.6 to +9.5 |
| Predictive encoder alone | 63.3% | 48.7% | 63.1% | +2.4 | -9.0 to +10.4 |
| BatChat combined | 62.7% | 52.3% | 63.2% | +6.0 | -7.0 to +12.5 |
| Predictive model with matched MFCC input | 67.2% | 50.1% | 67.8% | +3.7 | -2.1 to +7.6 |

All percentages above are balanced accuracy. Differences are in percentage points (pp), computed before rounding. The additional filter retained 4 callers and 1,363 calls. The two background sets used 7,426 eligible files for the UBM pool and 1,551 separate clips for the BatChat encoder.

## Recall for each setting

| Setting | Calls | GMM, new call | BatChat, new call | Matched, new call | GMM, new caller | BatChat, new caller | Matched, new caller |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Food | 256 | 73.0% | 57.4% | 69.9% | 53.9% | 51.6% | 59.0% |
| Mating protest | 247 | 62.8% | 76.5% | 83.0% | 38.1% | 53.4% | 44.5% |
| Perch display | 303 | 50.5% | 58.1% | 52.5% | 26.4% | 48.5% | 32.3% |
| Sleep cluster | 1324 | 66.5% | 58.9% | 63.2% | 67.1% | 55.7% | 64.5% |

The new-caller gain came mainly from perch displays and mating protests. BatChat missed more sleep interactions. Those make up 1,324 of the 2,130 recordings, so raw accuracy tells a different story. BatChat got 1,149 calls right (53.9%) and the GMM got 1,200 right (56.3%). Predicting sleep every time would yield 62.2% raw accuracy but only 25% balanced accuracy.

## Inspect the predictions

[New call](call.csv) · [New caller](caller.csv) · [Count-filtered subset](restricted.csv) · [Call-level audit](call.json) · [Caller-level audit](caller.json) · [Source code](../../tools/four) · [Model comparison on BatChat](https://yonidavidson.github.io/batchat/?v=32#four-way)

The CSVs record the true context and each prediction with the numeric codes listed below. Dates use YYMMDD. The JSON files include fold sizes, background sample size, participant counts, confusion matrices and intervals.

## How sensitive is the new-caller result to one individual?

Each row compares the same calls from one held-out bat. “Only” counts raw disagreements where exactly one method was right. The final column gives the difference in pooled balanced accuracy if we omit that bat from scoring. The models are unchanged for this diagnostic. A large shift suggests a result that depends on that individual.

| Bat | Calls | BatChat only | GMM only | BatChat minus GMM without this bat (pp) |
| --- | ---: | ---: | ---: | ---: |
| 201 | 227 | 40 | 27 | 8.5 |
| 203 | 87 | 19 | 19 | 8.0 |
| 204 | 334 | 74 | 43 | 2.9 |
| 205 | 140 | 28 | 9 | 5.7 |
| 213 | 193 | 32 | 43 | 7.1 |
| 223 | 37 | 6 | 5 | 5.9 |
| 225 | 169 | 18 | 48 | 6.1 |
| 226 | 562 | 103 | 175 | 3.0 |
| 228 | 381 | 74 | 76 | 4.5 |

## What we tested

[Prat, Taub and Yovel (2016), Fig. 3A](https://doi.org/10.1038/srep39419) reported **61% balanced accuracy** across four contexts. Their confusion matrix covers 5,255 calls. The often-quoted 14,863 includes other calls used in other analyses. Chance for the four-way task is 25%.

The following comparison uses [Prat et al. (2017)](https://doi.org/10.1038/sdata.2017.143), [CC0 collection](https://doi.org/10.6084/m9.figshare.c.3666502). It is an independent reimplementation. We cannot map the paper’s anonymized F1–F7 calls to an exact list of archive file IDs or recover its random background sample. A direct comparison between trained models is possible within this experiment. A claim of beating the published experiment would require matching its cohort and processing.

### Recordings

We used volumes 201–210 for treatments 9 and 10, the two autumn colonies. Eligible callers are the adult females in Tables 1–2. Each labeled example is one file with one annotated interaction, positive IDs for two distinct participants, and at least one voice segment that fits a 20 ms frame. We checked for exact PCM duplicates. The public archive calls the contactless display “threat-like” ([example](https://doi.org/10.6084/m9.figshare.5212186)). Physical fighting is a separate label, excluded here.

| CSV code | Setting |
| --- | --- |
| 3 | Interaction involving food |
| 9 | Female protesting a mating attempt |
| 10 | Non-contact display, corresponding to perch aggression |
| 12 | Interaction in the sleep cluster |

### Protocol

- **New call.** Leave out each recording in turn. For the mixture model, subtract that call’s sufficient statistics before adapting the class mixture. The numerical test compares this with fitting the remaining calls from scratch. Every linear classifier and supervised scaler is refitted without the call.
- **New caller.** Hold out every call by one bat. Also exclude every training interaction, including background recordings, in which it was the other participant. Refit channel normalization, the universal background model and the matched encoder for that fold. This tests transfer within the study. Other bats, chambers and recording dates can recur.
- **Additional filter.** The paper required at least 15 calls in three or more settings. We also apply this count rule to the available calls, when there are enough eligible callers. This changes the cohort and does not identify the paper’s seven females.
- **Metric.** Compute recall separately for each class and average those four values. Pool out-of-fold predictions before scoring. Raw accuracy can favor the largest class. No uncertain examples are removed after scoring. The JSON files include confusion matrices (true rows and predicted columns) and descriptive 95% paired bootstrap intervals for each model’s difference from the baseline. We resample callers 10,000 times, keeping each caller’s examples together and omitting draws missing any class. Few callers and overlapping fits limit interpretation. These intervals describe the predictions we collected and do not account for all training variability.

### Models

**GMM–UBM.** Voiced segments from FileInfo.csv are clipped to the annotation boundaries. From the 250 kHz signal we take 64 mel-frequency cepstral coefficients every 1 ms with a 20 ms window. We fit a 16-component universal background mixture to 3,900 syllables from separate recordings with identified pairs but uncertain roles. We adapt class mixtures and choose the largest log likelihood ratio. The channel means use background frames alone. Our implementation choices include a periodic Hann window, a 5,000-point FFT, 128 triangular mel bands, diagonal covariances, seed 124 for sampling and [Reynolds et al. (2000)](https://doi.org/10.1006/dspr.1999.0361) adaptation of weights, means and variances with relevance 16. These choices are documented for reproducibility. The original authors’ exact extraction and fitting code was unavailable for this run.

**BatChat.** Use the existing 28 frequency bands at 32 kHz and up to 1.5 seconds per interaction. A small self-supervised encoder learns to predict the representation of a missing frame from two frames 30 ms away, with a moving-average target. It trains on a separate pool of audio from volume 219, filtered for eligibility before discarding labels. No target adult female appears in either role there. The model sees no labels during pretraining. Report the direct bands, the learned representation, and their combination as separate inputs to a four-way classifier. This compact encoder draws on the [Audio-JEPA](https://arxiv.org/abs/2507.02915) model.

**Matched input.** This control gives the predictive model the same 64-dimensional voiced frames, channel normalization, and 3,900 background syllables as the GMM–UBM for that fold. It combines the input and learned features. This controls for differences in the source material used for pretraining and the bandwidth of the signal.

All probes use training-only standardization, class-balanced multinomial logistic regression and the regularization settings fixed in advance from the two-class experiment. The input summaries are means, standard deviations and mean absolute frame changes. The website still performs two-way classification using its original trained model. Neither test measures translation or recognition of a bat’s intent.

## Reproduce

Run the manual **Four-context benchmark** workflow. It validates checksums, extracts 11 CC0 volumes, tests the mixture arithmetic, runs the comparisons and checks the exported scores against each individual prediction. Downloads total tens of GB on a cold run. Cached intermediate features may expire. The workflow returns artifacts and does not update the public site.

For a local run use Python 3.12, NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.6.1 and PyTorch 2.8.0 CPU. Run from the repository root.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 BAT_WORKERS=3
python tools/four/verify.py
for volume in 201 202 203 204 205 206 207 208 209 210 219
do
    python tools/four/volumes.py "$volume"
done
python tools/four/evaluate.py call
python tools/four/evaluate.py caller
python tools/four/verify.py evaluation
```
