# BatChat v37 · What the surrounding calls add

[Interactive site](https://yonidavidson.github.io/batchat/?v=37#rhythm) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=37#rhythm) · [Film](https://yonidavidson.github.io/batchat/transfer-v37.mp4) · [Source](../../tools/v37)

There are two questions here. How well can we describe existing recordings if we see the entire archive? And does a fixed activity model help on other recordings? The archive search produced the highest scores. The second test gave us the clearest statistical evidence.

## A separate test on 14,186 recordings

The [public archive](https://doi.org/10.1038/sdata.2017.143) contains interactions in which the behavior is known but the two animals' speaking and listening roles are uncertain. We set aside those labels for evaluation. The 7,151 observations in group 16 and 7,035 in group 17 have no recording IDs or audio digests in common with the development sample. Some earlier BatChat systems used such sounds as unlabeled background. Their timestamps also contribute to the archive activity stream. They are from the same animals, dates and lab as the development sample.

For target 16 we trained only on the 7,369 role-known calls from 17. For target 17 we trained only on the 4,727 role-known calls from 16. Neither direction used role-uncertain behavior labels for fitting, model selection or threshold adjustment. We used matching MFCC inputs for all four methods because the earlier band cache does not cover these extra recordings. This is a separate comparison of methods. Its baseline is a v36-style sequence model on these inputs.

| Method | Group 16 | Group 17 | Mean balanced accuracy | Sleep hits | False sleep predictions |
|---|---:|---:|---:|---:|---:|
| A · Current sound | 38.23% | 34.40% | 36.31% | 6,689 | 891 |
| B · Sound and earlier calls | 44.16% | 39.98% | 42.07% | 7,606 | 1,099 |
| C · Residual neural network with transitions | 44.50% | 39.63% | 42.07% | 8,448 | 1,239 |
| D · Activity model with transitions | 47.84% | 44.91% | **46.37%** | **8,619** | 1,410 |

D gained **4.30 percentage points** over B. The increase was 3.67 points in 16 and 4.93 in 17. Across both groups it found 1,013 additional sleep-cluster calls and made 311 extra false sleep predictions. In 16 it found 4,271 of 5,689, up from 3,957, with false alerts rising from 438 to 585. The neural network alone did not improve mean balanced accuracy over B. D changes several components together, including acoustic inputs, shrinkage and a transition filter, so the test cannot isolate the effect of one feature.

### What is statistically significant?

We froze the [first two comparisons](https://github.com/yonidavidson/batchat/blob/810c3b9bd7cf622d8ab9de49b13a40ad2c8c848a/tools/v37/PLAN.md), added [two comparisons for D](https://github.com/yonidavidson/batchat/blob/d741f7d1a630fff263f24ee34f75afd5f401fc53/tools/v37/ADDENDUM.md) after the initial development screen, then [fixed the scoring implementation](https://github.com/yonidavidson/batchat/commit/14443ff7cd657b6f1ccbcdb4e8d559cbab626848) before scoring the role-uncertain recordings. This is an internal, time-ordered protocol. All four comparisons are reported. We made one evaluation and used Holm correction over all four tests at family level 0.05.

| Comparison | Change in points | Two-sided weekly p | Holm p | Holm p with 14-day blocks |
|---|---:|---:|---:|---:|
| C vs B | −0.005 | 0.99424 | 0.99424 | 1.00000 |
| C vs A | +5.75 | 0.00333 | 0.00749 | 0.05469 |
| D vs B | **+4.30** | **0.00250** | **0.00749** | **0.01465** |
| D vs A | +10.06 | 0.00000095 | 0.00000381 | 0.00391 |

Each call's contribution is its change in correctness times 100 divided by eight times the number of observations of that class in that group. We sum these contributions by calendar week, starting 18 December 2012. Both chambers share a sign per block. The two-sided test compares the absolute observed sum to all 2²¹ sign assignments. We fix all class denominators to retain weeks that have no observations of a rare class. D versus B had positive contributions in 17 of 21 weeks and 10 of 11 fortnight blocks. The last block is shorter. A descriptive 95% interval from 50,000 resamples of the fixed-weight weekly contributions was +1.72 to +7.41 points. It is unadjusted for multiple comparisons.

This is evidence **within these cohorts under the block sign-symmetry assumption**. Repeated animals, shared schedules, dependence between weeks and full-batch calibration can violate the assumption. The 14-day analysis checks sensitivity to block size. There are only two young chambers and each serves as the other's source. We cannot establish a population effect for new colonies from these data. A future test should freeze the model, calibration and endpoint in advance and recruit independent colonies across labs, avoiding repeated testing during collection.

[Aggregate matrices, tests and intervals](secondary.json) · [Weekly contributions](week_contributions.csv)

## Development on the original 12,096 role-known calls

The four labels in matrix order are feeding (3), mating protest (9), threat-like display (10, called perch display in the earlier benchmarks) and interaction in the sleep cluster (12). Label 12 concerns an interaction in a resting group. It does not establish physiological sleep. Balanced accuracy gives each context one quarter of the weight. The mean gives each direction one half. Sleep results show true positives and false positives. The denominators are 4,259 sleep interactions in group 16 and 6,503 in 17.

| Model | BA 16 | BA 17 | Mean | Hits / false alerts 16 | Hits / false alerts 17 |
|---|---:|---:|---:|---:|---:|
| v33 encoder | 38.06% | 36.46% | 37.26% | 427 / 21 | 3,227 / 242 |
| v36 previous calls and gaps | 61.17% | 56.21% | 58.69% | 2,815 / 78 | 4,216 / 237 |
| v37 residual MLP | 65.32% | 57.00% | 61.16% | 3,088 / 77 | 4,677 / 267 |
| v37 fixed activity history | 68.24% | 60.61% | 64.43% | 3,044 / 73 | 4,896 / 256 |
| v37 higher-mean history setting | 70.02% | 59.44% | 64.73% | 3,076 / 71 | 4,830 / 247 |
| v37 history with fewer false alerts | 69.33% | 59.58% | 64.45% | 2,935 / 70 | 4,619 / 230 |
| **v37 offline, before and after** | **70.71%** | **62.59%** | **66.65%** | **3,101 / 65** | **4,982 / 237** |
| v36 including hour | 66.84% | 61.54% | 64.19% | 3,181 / 49 | 4,663 / 199 |
| v37 including hour | 73.06% | 63.72% | 68.39% | 3,103 / 56 | 4,927 / 205 |

The offline model added 286 and 766 sleep hits over v36 without the hour. All ten callers gained sleep hits. It found 269 feeding, 68 protest and 18 display calls in 16, up from 250, 61 and 13. Of the 1,158 missed sleep calls, 322 were called feeding, 447 protest and 389 display. The rarest class has just 25 calls in 16. A single correct display changes its balanced accuracy by one point. The offline improvement over v36 in 16 ranges from +4.90 to +11.25 points when any one caller is removed from scoring. A caller bootstrap interval still crosses zero (−4.53 to +11.68). In 17 the interval is +0.32 to +8.40. These descriptive intervals use 10,000 draws, excluding draws missing a class. They ignore selection.

### How we searched

- We trained 128 neural fits across both directions. We crossed a dense network, a recurrent GRU, temporal convolutions and learned pooling with two input widths, a discriminant residual switch, two class-balancing schemes and two seeds. We checked three epochs, three mixing weights and a transition filter. The best neural setting used balanced sampling, the residual MLP, 16 epochs, seeds 371 and 372 and one-third weight on v36's order model. [Neural grid](grid.csv) · [Transition grid](hmm.csv)
- We also screened flat and hierarchical classifiers, spectral trajectories and recurrence across calls. [Acoustic models](experts-juvenile.csv) · [Persistent components](persist-juvenile.csv)
- We retained v36's self-supervised masked-frame predictions and slow acoustic projection. To measure activity we counted events in bins extending up to 12 hours, measured gaps over several numbers of past calls, and located bursts after silences of one minute to four hours. We used the eligible sequence and the wider archive, including uncertain roles, without feeding the labels or identities into the history. These 16,404 and 18,921 archived events are a filtered sample. Annotation and recording practices can affect the apparent density. Silence here means an interval without a stored event.
- The fixed history model combines 101 inputs in a class-balanced shrinkage discriminant (0.15), mixes its scores 2:1 in log space with the order model and applies a source-fitted transition update of strength 0.25. The higher-mean history variant uses 0.35 shrinkage and 45% order weight. The conservative setting uses 0.35 and one third without the transition update. The offline model adds symmetric summaries from later calls and uses 0.35 and 20% order weight. The hour-enabled model takes the earlier-only version of this last setting and multiplies by the source time-of-day densities. [Activity grid](activity.csv) · [Refinements](refine.csv)
- Relative gaps can capture schedule patterns. All no-hour variants omit absolute date and time of day. Earlier-only history excludes ties and future events. The main scores use unlabeled batch normalization and shared unlabeled acoustic learning. The offline model also explicitly looks ahead. Neither is a live deployment claim.

The search examined 3,542 settings, including repeated rules and hour-enabled controls, on previously seen groups. The highest mean in each information regime is descriptive. In a sensitivity analysis, we jointly flipped paired contributions for every setting by shared week, fortnight or caller. Each change was standardized by the root sum of squared block contributions. We compared each absolute statistic with the largest absolute statistic across the search, using the hour-enabled v36 comparator for clock variants. For the offline model the unadjusted weekly p was 0.00063 and the search-wide maximum-statistic p was 0.99427. This conservative global-null diagnostic assumes joint sign symmetry. It cannot account for every earlier design decision. We do not claim a significant archive win or a direct win over the [2016 paper](https://doi.org/10.1038/srep39419), which used a different task and sample.

[Development matrices](results.json) · [Sensitivity to the search](search-sensitivity.json)

### Short calibration and adult transfer

For the first-week test, the masked learner sees only the source. We estimate target transformations from the first seven days (32 or 95 calls), freeze them and score only subsequent calls. Removing the future suffix leaves the tested prefix unchanged. For adults we refit the frozen rule in both directions. Some bats in the juvenile experiment recur as listeners in adult recordings.

| Test | Scored | v36 BA | Fixed activity BA | Sleep hits, v36 → activity | False alerts, v36 → activity |
|---|---:|---:|---:|---:|---:|
| Week one, 16 | 4,695 | 48.89% | 57.94% | 2,973 → 3,423 | 135 → 192 |
| Week one, 17 | 7,274 | 56.28% | 59.98% | 2,432 → 3,812 | 53 → 172 |
| Adults, 9 | 1,136 | 44.37% | 46.47% | 432 → 481 | 255 → 284 |
| Adults, 10 | 994 | 38.78% | 40.37% | 366 → 415 | 31 → 29 |

In group 16 with a short calibration, display hits rose from 1 to 15, feeding hits fell from 169 to 134 and protest hits fell from 87 to 62. In adults only 2 of 237 and 0 of 19 feeding calls were recognized. [Activity stress results](stress-activity.json) · [Neural stress results](stress-neural.json)

## Reproduction

Run `python3 tools/v37/verify.py` from the repository root to check the published matrices, count the settings and recompute the exact paired tests and Holm correction from the weekly contributions. This uses Python's standard library. For training use [the full protocol](../../tools/v37/README.md).
