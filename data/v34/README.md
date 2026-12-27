# One call, four contexts

[Open the comparison](https://yonidavidson.github.io/batchat/?v=34#results) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=34#results) · [Watch the 85-second film](https://yonidavidson.github.io/batchat/context-v34.mp4) · [Source](../../tools/v34)

**On the same 2,130 recordings, BatChat v34 classified 1,719 calls correctly and our reconstruction of the study method classified 1,376.** The combined model corrected 460 mistakes while losing 117 previous hits. It improved recall in all four contexts. Balanced accuracy rose from **63.21% to 82.66%**. The best direct classifier scored 82.74%. The two approaches are close enough that both round to 82.7% at one decimal place.

## What did the original study measure?

[Prat, Taub and Yovel (2016), Figure 3A](https://doi.org/10.1038/srep39419), reported **61%** balanced accuracy for pooled four-way classification, with 5,255 interactions from seven females. Their separate per-emitter analysis averaged **75%**. Our main comparison is the pooled task. We could not identify the exact paper sample from the released archive, and the paper's original predictions were unavailable.

We used the [2017 recording archive](https://doi.org/10.1038/sdata.2017.143), the nine adult females in the [v32 benchmark](../four) and its archived GMM–UBM reconstruction. Our results exceed the published pooled number on a different sample. The evidence for an improvement comes from the paired comparisons below. These results describe observed settings. They cannot identify the meaning of an individual call.

## Which method did best?

Each score gives the same weight to feeding, mating protest, non-contact perch display and a dispute in a sleeping cluster. We pool held-out predictions, then average the four within-context hit rates. The chance reference is 25%. The score would also be 25% if we always predicted sleep, despite getting 62.2% of recordings right.

| Test | GMM–UBM | Previous best on this split | Direct v34 | Hard hierarchy | Fusion v34 | Fusion gain vs GMM in points, paired 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [One call out](call.json) | 63.21% | 67.15% | **82.74%** | 80.14% | 82.66% | +19.45 [15.39, 24.95] |
| [One caller out](caller.json) | 46.36% | 52.31% | 63.44% | 60.50% | **63.59%** | +17.23 [12.30, 21.00] |
| [One month out](month.json) | 52.59% | — | **67.81%** | 63.99% | 67.44% | +14.85 [9.44, 19.00] |
| [Count filter, one call out](restricted.json) | 62.12% | 67.83% | **83.80%** | 81.18% | 83.07% | +20.95 [16.87, 25.92] |

Differences are calculated before rounding. The previous best was the matched MFCC predictive model for calls and the combined bands and encoder for callers. Fusion gained 15.50 and 11.27 points over those two models respectively. We kept fusion as the primary comparison throughout. Direct and fusion differ by only 0.09 points on new calls and 0.15 points in the other direction on new callers. The paired intervals for those differences both cross zero. The hard hierarchy recognizes more sleep events and gives up recall on rarer classes.

| Observed context | Number | GMM, new call | Fusion, new call | GMM, new caller | Fusion, new caller |
| --- | ---: | ---: | ---: | ---: | ---: |
| Feeding | 256 | 187 | 230 | 138 | 204 |
| Mating protest | 247 | 155 | 215 | 94 | 123 |
| Perch display | 303 | 153 | 226 | 80 | 155 |
| Sleep cluster | 1,324 | 881 | 1,048 | 888 | 976 |

## What helps the model?

The mixture baseline measures how typical a call sounds in each setting. We also measure how the sound changes across short intervals, how the beginning differs from the end and how many syllables of each duration are present. A set of classifiers can give different weights to those clues. In a [follow-up comparison](ablation.json) we changed the acoustic inputs and kept the fusion rule fixed.

| Inputs to the same decision rule | New-call balanced accuracy |
| --- | ---: |
| Syllable counts and lengths | 44.01% |
| Spectral summaries alone | 75.67% |
| Five views including changes over time, contour, spectral shape and timing | 79.91% |
| All nine views, including background residuals and different similarity scales | **82.66%** |

These diagnostics suggest that the range of acoustic information matters more here than a separate sleep decision. They do not isolate every feature's contribution. In a [single shuffled-label check](control.json) the same fusion pipeline scored 27.30%. This check tests the pipeline and does not supply a p-value.

### How a prediction is made

1. Start with the same annotated, single-interaction calls as v32, from groups 9 and 10. Remove exact PCM duplicates before splitting. Use the archive's voiced boundaries and channel for preprocessing. Callers, listeners, group numbers, timestamps and video are excluded from classifier inputs. The model relies on segmented audio.
2. Reuse the 64 MFCCs from 20 ms windows at a 1 ms hop. Estimate channel means and a 16-component background mixture on 3,900 separate syllables with ambiguous roles. A seeded sample of up to 1,000 separate background recordings supplies feature scales. The background pool contains 7,426 recordings before exclusions.
3. Train nine kernel ridge classifiers with ridge 0.18. Five use individual acoustic views. A sixth describes first and second order deviations from the background mixture. Two use the joint acoustic distance at different scales, and one blends joint and background similarities. Each gives four scores.
4. Fit the combination on predictions made without the recording being scored. In a call-level outer fold, an inner score for recording j excludes both j and the outer test recording. An exact matrix deletion formula makes this feasible. [Tests](../../tools/v34/test_model.py) compare against explicit refits and perturb the held label. The final fits use class-balanced logistic regression with C = 0.4 and the Newton–Cholesky solver. We replaced an initial optimizer that reached its iteration limit.
5. The direct path scores all four classes. The hierarchical path estimates sleep and scores the other three separately. For hard routing the sleep threshold is 0.5. For fusion, rescale the balanced binary score p to p/(3−2p) to reflect one sleep class among four equally weighted classes. Allocate the remaining mass to the three-way scores, average this vector with the direct scores and take the maximum. These scores serve classification and are not calibrated field probabilities.

### How difficult is each test?

- **New call.** Each of 2,130 calls is held out once. Other calls from the same bat, pair and nearby exchange can remain in training. This is the easiest test.
- **New caller.** Hold out each adult female as caller. Remove her as either identified participant from all training and background recordings. Fit all learned transformations within that split. This leaves other bats in the same facility and can leave other bats from the same chamber.
- **New month.** To reduce dependence between neighboring calls, withhold October, November and December 2012 in turn, also excluding the adjacent day on each side from training and background. Refit both models, including GMM–UBM. This is blocked cross-validation with three periods. Training may include later months.
- **Count sensitivity.** Restrict to the four callers with at least 15 calls in at least three classes, for a total of 1,363 recordings. This post-selection diagnostic uses class counts and cannot reproduce the paper's original seven females.
- **Uncertainty.** Resample callers jointly for each model pair 10,000 times, holding their predictions fixed. Drop resamples missing a class. Report percentile intervals for differences. Nine callers, overlapping training sets and repeated use of this archive limit the conclusions. These intervals reflect caller composition, with no adjustment for model exploration or variability across recording months and colonies.

## What still fails?

With the [two adult recording groups separated](adults.json), fusion scored 37.05% from group 9 to 10 and 28.73% from 10 to 9. The reconstructed baseline scored 35.41% and 26.33%, while the strongest previous methods scored 40.02% and 37.95%. This uses only source-group background and training examples. Recording conditions and participant composition change together. The next decisive test would freeze the models and score an independent colony recorded elsewhere.

The [young-bat transfer experiment](https://github.com/yonidavidson/batchat/blob/ff9ae25b96065f5015f204423525440200369508/data/colonies/v34-transfer/README.md) uses a **different model**. On the same 4,727 calls from group 16, v33's encoder recognized 427 of 4,259 sleep events. A hierarchy using temporal descriptors and three training groups found 1,092. In a matched comparison on those same training groups, direct classification found 735. The hierarchy therefore added 357 hits while reducing false positives from 50 to 43. Against archived v33 it lost four of seven correct perch predictions. None of the interventions passed every planned transfer criterion. The website's live two-way classifier remains separate.

## Reproduce and audit

The JSON files contain aggregate confusion matrices in the order 3, 9, 10, 12 with observed classes in rows. Each model's comparisons are signed relative to the named comparator. The scripts regenerate individual predictions locally and check the archived [four-way](../four) and [colony](../colonies) controls by recording ID.

Run from the repository root with Python 3.12. The existing [v34 acoustic features](../../.github/workflows/v34-features.yml) workflow verifies the source archives and exports intermediate features, one volume per artifact. For a local rebuild use the following commands. A cold run downloads tens of GB. Floating point libraries and the mixture fit can cause small variations across machines.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 BAT_WORKERS=3
python3 -m pip install numpy==2.2.6 scipy==1.15.3
for volume in 201 202 203 204 205 206 207 208 209 210
do
    python3 tools/four/colony_volumes.py "$volume"
done
python3 -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0 joblib==1.5.3
python3 tools/v34/test_model.py
python3 tools/v34/bench.py call
python3 tools/v34/bench.py caller
python3 tools/v34/month.py
python3 tools/v34/control.py
python3 tools/v34/ablate.py
python3 tools/v34/adults.py
python3 tools/v34/verify.py evaluation34
python3 tools/v34/aggregate.py evaluation34 report34
python3 tools/v34/verify.py report34
python3 tools/v34/verify.py data/v34
```

[Archive and release terms](https://doi.org/10.6084/m9.figshare.c.3666502) · [Original study](https://doi.org/10.1038/srep39419) · [Previous implementation details](../four/README.md)
