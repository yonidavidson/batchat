# When the colony changes

[Interactive comparison](https://yonidavidson.github.io/batchat/?v=35#transfer) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=35#transfer) · [90-second film](https://yonidavidson.github.io/batchat/context-v35.mp4) · [Source](../../tools/v35)

**The model trained on group 17 found 2,867 of 4,259 sleep-cluster interactions in group 16.** The original v33 encoder found 427. Group 16 balanced accuracy rose from 38.06% to 60.74%. We used a batch of unlabeled recordings from the destination to adjust acoustic measurements and used the recording time as a separate input. With acoustic information alone, the new classifier scored 45.15%.

## What did the model learn?

A given syllable duration might be common in one room and unusual in another. We turned each measurement into a rank among recordings in its own colony. We then asked five models to predict the context from different properties of the call. Finally, we weighted the scores by the time of day when that context occurred in the training group. For example, group 17 had 4,408 labeled sleep interactions between 06:00 and 16:59 and no labeled feeding interactions in those hours.

The same procedure ran in both directions on 12,096 calls from ten young Egyptian fruit bats in two rooms of the same laboratory. The [archive](https://doi.org/10.1038/sdata.2017.143) covers both groups in parallel. The earlier [82.7% result](../v34/) tested another question, a held-out call from a familiar adult population.

| Test | Train 17, test 16 | Train 16, test 17 |
| --- | ---: | ---: |
| [v33 encoder](../colonies/) | 38.06% | 36.46% |
| [v34 hierarchy with two extra training groups](https://github.com/yonidavidson/batchat/blob/ff9ae25b96065f5015f204423525440200369508/data/colonies/v34-transfer/README.md) | 42.03% | 40.32% |
| v35 sound only, ranked within each colony | 45.15% | 39.19% |
| Time alone, learned on the source | 46.00% | 48.30% |
| Sound and time, standardized using only source statistics | 52.16% | 55.59% |
| **v35 sound and time, ranked within each colony** | **60.74%** | **55.18%** |
| Same model, test clocks moved forward six hours | 36.15% | 33.19% |

All values are balanced accuracy, the mean recall of four contexts. We chose one common rule for both groups. The source-only scaling variant did slightly better on group 17. The clock input is the recorded minute of day or, in the last row, that minute plus six hours. The date, file ID, channel and identities never enter a classifier.

The five-view model led the screen with a mean of **57.96%**. The highest group 16 score in isolation was 60.93% for spectral energy descriptors with time. That variant fell to 49.90% in reverse. Adding two higher-bandwidth MFCC views to the five-view rule raised group 16 sleep hits to 3,091 but reduced balanced accuracy to 56.4% and 52.4%. The full grid has 134 rows across two feature sets, including repeated controls. Eleven rows passed the bilateral screen.

## Who benefits, and where does it fail?

| Observed context | Group 16 recordings | v33 hits | v35 hits | Group 17 recordings | v33 hits | v35 hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Feeding | 311 | 228 | 268 | 291 | 127 | 207 |
| Mating protest | 132 | 54 | 60 | 525 | 150 | 296 |
| Perch display | 25 | 7 | 11 | 50 | 12 | 11 |
| Sleep cluster | 4,259 | 427 | 2,867 | 6,503 | 3,227 | 4,630 |

- In group 16, v35 recovered 2,493 sleep events that v33 missed and lost 53 previous hits. Recall rose from 10.03% to 67.32%. False sleep predictions rose from 21 to 49 among 468 other calls. Sleep precision was 98.32%, partly because sleep accounted for 90.1% of calls.
- In group 17, the net gain was 1,403 sleep events. False positives were unchanged at 242. Perch hits fell by one. With 25 perch examples in group 16, a single extra hit changes balanced accuracy by one full percentage point.
- All ten bats gained sleep hits over v33. For the change in balanced accuracy, resampling callers gave descriptive 95% paired intervals of +7.4 to +25.8 points in group 16 and +14.2 to +20.3 in group 17. The interval against time alone in group 16 spans −1.0 to +19.1 points. With only five callers per group the size of the extra acoustic contribution is uncertain.

## What happens without an entire target batch?

We froze the rank mapping after the [first seven calendar days](week.json) of available unlabeled destination calls. That took just 32 calls in group 16 and 95 in group 17. On the remaining 4,695 and 7,274 calls, balanced accuracy was 59.28% and 54.59%. All source dates were available, so this tests target calibration with a short reference period. It does not simulate predictions made before the source recordings were collected.

As another control, [adding the clock to the earlier guarded hierarchy](hierarchy.csv) with no target calibration reached 52.42% and 54.03%. The sleep hit counts were 1,499 and 4,428. This option can work from the first segmented call with a timestamp. The main model uses a batch and cannot operate on a lone first call.

## Does this generalize to another schedule?

The six-hour change above deliberately feeds wrong time information into the same model. It reveals strong sensitivity to the schedule. We also tried [aligning activity histograms](phase.json) by cross-correlation without context labels. It recovered 57.05% and 50.04% after an artificial shift, but incorrectly aligned the two adult groups by ten hours and gave just 26.78% and 17.30%. We left this correction out of the chosen model.

On a separate pair of adult groups, refitting the same five-view rule from group 10 to group 9 gave **54.39%**, compared with 37.95% for the previous best v33 method. In the other direction it gave **49.16%** compared with 40.02%. In group 10, time alone actually scored 49.47%. The adults lived at the same facility. Residents are disjoint within each split, but some adult-chamber residents also appear in the juvenile study.

The decisive next test is a colony at another facility, with a different feeding schedule and no shared residents. Freeze the weights, the clock rule and the calibration length before collecting labels. Report time alone, audio alone and both, including false sleep alarms and all four recalls. This experiment gives no evidence of translation or performance on wild colonies. The live two-way demonstration is separate.

## Implementation and reproducibility

Use the same archived [recording manifests and roster exclusions](../colonies/README.md) as v33. Each comparison checks the two rosters for overlap, matches all file IDs, observed contexts and participants, and excludes duplicate PCM hashes. Source and destination can share dates. Labels were used for scoring and method selection. No held-out label is passed to feature normalization, the clock estimator or supervised training. The target batch consists of the study's already segmented, eligible calls. Its composition can differ from a continuous stream.

1. Use the existing 28 frequency bands and voiced-interval lengths. Derive five sets of features from spectrum, temporal changes, cepstral shape, syllable and activity durations, and spectral energy distribution. The duration features rely on the archive's segmentation.
2. Within each colony convert each feature's average rank to a normal quantile, using (rank − 0.5)/n. Train one balanced logistic regression per feature set, C = 4 divided by the number of features. Average their class probabilities.
3. In the source only, count calls by minute separately for each context. Smooth on a circular 24-hour clock with a 60-minute Gaussian kernel and two uniformly distributed pseudo-observations per class. Multiply each acoustic score by its class-conditional time density and choose the largest product. These scores are for classification and are not calibrated probabilities.
4. Resample callers jointly 10,000 times, holding scores fixed, with seed 357. Retain only draws containing all four classes. This describes sampling variation across the observed individuals and does not account for model selection or new facilities.

[Score grid](screen.csv) · [Selection notes](../../tools/v35/selection.md) · [Web chart counts](summary.json) · [Confusion matrices and paired intervals](results.json) · [CC0 recordings](https://doi.org/10.6084/m9.figshare.c.3666502)

We screened methods on these previously examined groups. Among those gaining at least 15 percentage points of sleep recall in each direction while losing at most 2 points of balanced accuracy and at most 5 points of recall per other class relative to the archived v33 encoder, we ranked by mean balanced accuracy across directions. These are exploratory comparisons. The alternate v34 replay has different predictions. Against its single-source A model, group 17 perch hits fell from 20 to 11 of 50, outside the five-point limit.

Run from the repository root using Python 3.12. A cold rebuild downloads tens of gigabytes. The primary result needs only the band features and inventory. The additional spectral check uses the compact MFCC files generated locally or by the [v35 feature workflow](../../.github/workflows/v35-features.yml).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -m pip install numpy==2.2.6 scipy==1.15.3
for v in $(seq 201 221)
do
  python3 tools/four/colony_volumes.py "$v"
done
python3 -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0 joblib==1.5.3
python3 tools/v35/test_v35.py
for version in band spec
do
  python3 tools/v35/inputs.py "$version"
  python3 tools/v35/screen.py "$version"
  python3 tools/v35/context.py "$version"
  python3 tools/v35/validate.py "$version"
done
python3 tools/v35/stress.py band
python3 tools/v35/phase.py band
python3 tools/v35/summary.py band report35
python3 tools/v35/compare.py report35 band spec
cp bench35/band-stress.json report35/week.json
cp bench35/band-phase.json report35/phase.json
python3 tools/v35/verify.py report35 bench35
python3 tools/v35/verify.py data/v35
```

The extra hierarchy control needs the frozen single-source scores from [the v34 transfer branch](https://github.com/yonidavidson/batchat/tree/ff9ae25b96065f5015f204423525440200369508/data/colonies/v34-transfer). After producing those files in transfer-results, run `python3 tools/v35/v35_clock.py` and `python3 tools/v35/v35_clock_verify.py`. The resulting clock-results/summary.csv corresponds to hierarchy.csv. Floating point builds can change marginal decisions.
