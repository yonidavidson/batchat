# Sleep recognition across colonies · v33 follow-up

**A sleep threshold recovered 2,869 additional sleep interactions in group 16. No intervention met the proposed target in both juvenile directions.** Keep the research changes separate from the live classifier.

The comparison uses the expanded run on 27 archive volumes. We compared a replay of the balanced encoder (A) with five interventions (B–F) on identical calls. All effects below use the paired replay as the reference. The archived model recognized 427 of 4,259 group-16 sleep calls. Both new fits recognized 419. The [replication check](#replication-check) details the differences.

- **Highest group-16 sleep recall.** Changing the sleep decision threshold (C) reached 3,288 of 4,259 calls, up from 419. Every caller improved. False positives rose from 20 to 210 of 468 non-sleep calls. This is a 44.87% false-positive rate even though sleep precision is 94.00%, because 90.10% of the calls are sleep interactions.
- **Highest group-16 balanced accuracy.** Softer weighting (B) reached 39.09% BA and 54.92% sleep recall. It missed all 25 perch displays. Each display is worth a full percentage point of BA in this group. One caller provided 18 of the 25.
- **Transfer cost.** C raised BA by 0.80 points in group 16 but lowered it by 5.32 points in group 17. The direction of each change survived removal of any one test caller. B and C passed the proposed numeric screen on the three four-way destinations of source 17. Both missed every perch display in groups 9 and 10. The original screen needs a per-class safeguard before use in model selection.
- **What changed.** A constant logit shift can recover missed calls without improving the ordering of sleep and other calls. The combined binary head (D) had the best sleep discrimination in both juvenile transfers by ROC AUC. Its default decision threshold still missed the joint target. A conservative offset (E) gained 14.96 points in group 16, just short of 15. Channel centering (F) gained 0.59 points there and lost 2.46 points in the reverse direction.

**Recommended next test.** Keep D’s sleep score and compare operating points on new source colonies under explicit recall floors for each of the other contexts. Reserve a new cohort with all four labels for one final evaluation. The results here do not justify enabling live four-way classification.

[Predictions for group 16](17_to_16.csv) · [Predictions for group 17](16_to_17.csv) · [Results by arm](overall.csv) · [By caller and channel](strata.csv) · [Calibration](calibration.csv)

## Two primary transfers

Within each table, changes are paired against arm A in the same run. Sleep ROC AUC ranks the sleep logit minus the maximum of the other three logits, or the binary logit for D. Adding a constant in C or E cannot change this ranking. The other three context columns below each table are recalls. Counts of recovered and lost sleep calls are relative to A.

### Train 17, test 16 · 4,727 calls

| Arm | Correct sleep / total | Sleep recall | Precision | False sleep calls | 4-way BA | Δ BA (pp) | Sleep ROC AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · Replay | 419 / 4,259 | 9.84% | 95.44% | 20 | 37.75% | +0.00 | 0.706 |
| B · Softer weights | 2,339 / 4,259 | 54.92% | 94.77% | 129 | 39.09% | +1.34 | 0.716 |
| C · Maximum recall | 3,288 / 4,259 | 77.20% | 94.00% | 210 | 38.55% | +0.80 | 0.706 |
| D · Binary gate | 720 / 4,259 | 16.91% | 96.00% | 30 | 36.54% | -1.20 | 0.732 |
| E · Minimum offset | 1,056 / 4,259 | 24.79% | 95.05% | 55 | 38.52% | +0.77 | 0.706 |
| F · Channel centering | 444 / 4,259 | 10.42% | 96.10% | 18 | 38.12% | +0.37 | 0.676 |

| Arm | Feeding | Mating protest | Perch display | Sleep shifted to correct | Sleep shifted to wrong |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 71.70% | 45.45% | 24.00% | 0 | 0 |
| B | 64.31% | 37.12% | 0.00% | 1,920 | 0 |
| C | 59.16% | 9.85% | 8.00% | 2,869 | 0 |
| D | 71.06% | 46.21% | 12.00% | 390 | 89 |
| E | 70.10% | 43.18% | 16.00% | 637 | 0 |
| F | 59.16% | 62.88% | 20.00% | 79 | 54 |

| Caller | Sleep calls | A | B | C | D | E | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 208 | 227 | 11.01% | 40.97% | 59.91% | 16.74% | 21.59% | 12.78% |
| 211 | 1,033 | 8.52% | 50.73% | 73.09% | 15.00% | 21.39% | 9.87% |
| 216 | 1,148 | 7.58% | 50.26% | 77.79% | 14.20% | 22.13% | 8.28% |
| 221 | 191 | 14.14% | 49.74% | 73.30% | 16.75% | 22.51% | 10.47% |
| 231 | 1,660 | 11.57% | 63.25% | 82.17% | 20.00% | 29.46% | 11.93% |

### Train 16, test 17 · 7,369 calls

| Arm | Correct sleep / total | Sleep recall | Precision | False sleep calls | 4-way BA | Δ BA (pp) | Sleep ROC AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A · Replay | 3,149 / 6,503 | 48.42% | 92.10% | 270 | 37.89% | +0.00 | 0.630 |
| B · Softer weights | 5,276 / 6,503 | 81.13% | 90.19% | 574 | 33.87% | -4.02 | 0.640 |
| C · Maximum recall | 5,403 / 6,503 | 83.08% | 90.05% | 597 | 32.57% | -5.32 | 0.630 |
| D · Binary gate | 4,719 / 6,503 | 72.57% | 92.02% | 409 | 33.76% | -4.13 | 0.705 |
| E · Minimum offset | 4,172 / 6,503 | 64.16% | 91.17% | 404 | 34.88% | -3.01 | 0.630 |
| F · Channel centering | 2,989 / 6,503 | 45.96% | 90.88% | 300 | 35.10% | -2.79 | 0.595 |

| Arm | Feeding | Mating protest | Perch display | Sleep shifted to correct | Sleep shifted to wrong |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 39.52% | 23.62% | 40.00% | 0 | 0 |
| B | 40.55% | 7.81% | 6.00% | 2,127 | 0 |
| C | 31.96% | 7.24% | 8.00% | 2,254 | 0 |
| D | 41.24% | 19.24% | 2.00% | 1,717 | 147 |
| E | 38.14% | 15.24% | 22.00% | 1,023 | 0 |
| F | 41.58% | 18.86% | 34.00% | 455 | 615 |

| Caller | Sleep calls | A | B | C | D | E | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 207 | 306 | 41.50% | 81.70% | 82.68% | 64.71% | 58.17% | 40.52% |
| 210 | 679 | 58.03% | 90.13% | 90.13% | 82.33% | 73.78% | 54.79% |
| 215 | 3,152 | 61.68% | 92.93% | 91.59% | 91.12% | 77.66% | 55.65% |
| 220 | 689 | 40.49% | 75.91% | 77.50% | 60.96% | 56.31% | 47.61% |
| 230 | 1,677 | 24.15% | 57.36% | 66.61% | 39.95% | 39.18% | 24.51% |

## Additional tests

Each cell reports **sleep recall / four-way BA**. Both targets share residents with group 16, so only the model trained on 17 is eligible.

| Train → test | Sleep calls | A | B | C | D | E | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [17 → 9](17_to_9.csv) | 582 | 3.78% / 20.77% | 45.19% / 27.33% | 63.06% / 26.52% | 17.35% / 24.17% | 14.09% / 22.72% | 2.92% / 22.25% |
| [17 → 10](17_to_10.csv) | 742 | 6.33% / 32.11% | 31.54% / 34.83% | 54.85% / 31.63% | 13.48% / 31.51% | 14.02% / 32.84% | 5.26% / 26.31% |

### Earlier summer recordings

Each cell reports **sleep recall / mean recall over the three observed contexts**. These numbers cannot be compared directly with four-way BA.

| Train → test | Sleep calls | A | B | C | D | E | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [17 → 1](17_to_1.csv) | 107 | 27.10% / 35.27% | 78.50% / 49.06% | 83.18% / 41.29% | 51.40% / 42.20% | 55.14% / 43.45% | 28.04% / 36.53% |
| [17 → 2](17_to_2.csv) | 626 | 2.56% / 34.61% | 24.76% / 35.08% | 39.30% / 35.85% | 4.95% / 34.28% | 8.95% / 34.94% | 2.56% / 34.52% |
| [16 → 1](16_to_1.csv) | 107 | 28.04% / 27.07% | 71.96% / 32.80% | 71.96% / 33.72% | 46.73% / 30.54% | 44.86% / 30.44% | 33.64% / 29.24% |
| [16 → 2](16_to_2.csv) | 626 | 14.86% / 36.44% | 54.47% / 41.52% | 60.38% / 40.74% | 19.65% / 36.95% | 32.91% / 40.04% | 15.34% / 30.77% |

## Source validation

| Source | Source BA | C offset | C validation BA | E offset | E validation BA |
| --- | ---: | ---: | ---: | ---: | ---: |
| 17 | 36.22% | 2.2 | 34.44% | 0.7 | 36.17% |
| 16 | 42.87% | 2.1 | 41.53% | 0.8 | 42.75% |

## Replication check

The archived v33 CSVs contain hard decisions only. The original encoder weights and per-class scores are unavailable in those files. We retrained the encoder and checked the file order, labels, callers, listeners, preprocessing windows and code against v33. In the expanded run, the unmodified v33 logistic probe and the implementation of A also had to agree on **every** call using the same fresh features.

| Train → test | Archived v33 sleep | First replay sleep | Expanded replay sleep | A labels changed vs archive, expanded | A labels changed between replays | Direct band labels changed vs archive, expanded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 17 → 16 | 427 | 419 | 419 | 658 / 4,727 | 0 / 4,727 | 1 / 4,727 |
| 16 → 17 | 3,227 | 3,149 | 3,149 | 1,743 / 7,369 | 18 / 7,369 | 0 / 7,369 |

### Paired sensitivity to one caller

Ranges in percentage points after excluding each test caller from scoring in turn. Models and thresholds are unchanged. These are descriptive ranges.

| Train → test | Arm | Δ sleep recall | Δ four-way BA |
| --- | --- | ---: | ---: |
| 17 → 16 | B | +40.86 to +46.00 | -1.81 to +3.31 |
| 17 → 16 | C | +65.29 to +68.40 | +0.45 to +1.48 |
| 17 → 16 | D | +6.19 to +7.28 | -1.86 to +1.33 |
| 17 → 16 | E | +13.08 to +15.62 | -1.23 to +1.67 |
| 17 → 16 | F | +0.34 to +0.79 | -0.26 to +1.09 |
| 16 → 17 | B | +32.34 to +34.08 | -7.58 to -0.22 |
| 16 → 17 | C | +31.95 to +39.12 | -9.49 to -0.55 |
| 16 → 17 | D | +19.16 to +27.04 | -7.79 to -0.33 |
| 16 → 17 | E | +15.49 to +15.98 | -5.07 to -0.45 |
| 16 → 17 | F | -3.59 to +0.90 | -4.12 to -1.00 |

These two fits used the same recorded version of the acoustic extractor and neural model, the same dependency versions and the same seed as the archived benchmark. The raw-band comparison changed one decision across the two primary tests. The discrepancy is much larger with the trained representation. Its exact cause is unresolved. Neither the archived hard labels nor a new fit can recover the original logits. All headline deltas therefore compare predictions from the **same expanded fit**.

The original A–D run gave the same qualitative result. On group 16, C reached 77.20% sleep recall and 38.55% BA. On group 17, C reached 83.12% and 32.66%. No model or seed was selected by replay similarity.

### Channels in group 16

Channel 5 supplied 4,014 of 4,259 sleep calls. A recognized 357 of those, compared with 58 of 233 on channel 8 and 4 of 12 on channel 9. C recognized 3,102, 174 and 12 respectively. The small sample on channel 9 and the uneven distribution of contexts limit interpretation. None of these channels was represented in the group-17 training pool. F cannot learn a channel-specific target correction from these data without changing the evaluation protocol.

## How to read these tests

Codes 3, 9, 10 and 12 stand for feeding, mating protest, perch display and an interaction in the sleep cluster. Four-way balanced accuracy (BA) is the unweighted mean of the four recalls. The proposed screen for an improvement was **at least +15 percentage points of sleep recall with no more than 2 points of BA lost**, calculated before rounding. Precision, the other recalls and paired changes are reported even when the screen passes. A classifier that always chooses sleep has 25% four-way BA.

### Frozen comparisons

[Arms A–D](https://github.com/yonidavidson/batchat/blob/1096c2173fcf4b9137178c051d09b73f61c7446a/tools/colonies/sleep.py) were specified before their first replay. [Arms E and F](../../../tools/colonies/sleep.py) are follow-up checks motivated by that run, defined before scoring the additional groups. The same v33 28-band inputs, lag 6, random seed 122 and 1,250 predictive training steps were used in every arm. There is a fresh source encoder per direction. All six arms share its frozen features, training calls and test files. No classifier receives a caller ID, date, listener ID or group ID. Only F uses the channel in preprocessing.

| Arm | Change |
| --- | --- |
| A | Replay the [v33 probe](../../../tools/four/neural.py) with balanced multinomial logistic regression, C=1. Equal total class weights are already part of v33. |
| B | Replace inverse class frequencies with inverse square roots, normalized to the same total sample weight. Keep C=1. |
| C | Keep A fixed. Add a single source-selected offset to its sleep logit before argmax. This is a change of operating point. The scores are uncalibrated. |
| D | A balanced binary logistic head (C=0.001) uses the concatenated direct and encoded features. Choose sleep when its logit is positive. Otherwise take the highest of A’s three remaining scores. This tests a joint change of features and decision rule. |
| E | On the same validation grid as C, choose the smallest offset meeting both proposed criteria in the source. If none does, keep A. |
| F | Subtract each training channel’s mean shift from A’s latent features relative to the pooled training mean and refit the balanced head. Unseen channels keep their original features. No target statistics enter the correction. |

For C and E, hold out each source caller in turn. Remove every training interaction featuring that bat in either role from feature scaling, predictive pretraining and supervised fitting. Score only its calls in that fold, then pool the five out-of-fold sets. Search offsets from 0 to 3 in steps of 0.1. C maximizes sleep recall at a BA loss of at most 2 points on that pooled validation set, breaking ties by higher BA then smaller offset. E takes the first eligible offset instead. Refit on all source calls and apply the locked offset to every destination. No destination labels or aggregate destination statistics are used to fit or tune a model.

### Cohorts and limits

- **Primary.** The two juvenile groups were already examined in [v33](../README.md). Each direction replays its original recording manifest and order. Both are exploratory comparisons.
- **Additional four-way tests.** A model trained on 17 can be tested on the existing adult female calls in 9 and 10. The primary destination 16 shares residents with both. These are correlated checks. Training on 16 and testing on 9 or 10 is prohibited by the roster check.
- **Earlier cohorts.** In the original [Prat et al. recording table](https://doi.org/10.1038/sdata.2017.143), groups 1 and 2 share no residents with 16 or 17. The archive provides caller IDs but no listener IDs for these selected interactions. Only positive callers on the roster are used. Listener zero is retained as unknown in these test-only files. Neither group has code 10. The model still makes four-way predictions, so a perch prediction is an error. We give the mean recall over the three observed contexts separately and leave four-way BA and the success flag blank. These groups cannot confirm the four-class criterion.
- **Independence.** Source and destination rosters are disjoint in every experiment. Identical PCM digests are excluded. Different holdouts can share residents, and the same destination calls are reused across arms and training sources. The data come from one facility with different chambers, channels and cohorts. Per-caller results describe these recordings. They cannot establish precision for future colonies or attribute errors to rearing conditions.

## Files and reproduction

- [Full scores and audit files](scores.zip) contain the expanded run’s logits, validation folds, predictions and confusion matrices. The SHA-256 digest of the ZIP is `28401cbf38d9849b3fe6bad548dbdcf6e790c2a45584e22202b61e6b9a92bca5`.

- [All scores](overall.csv), [callers and recording channels](strata.csv) and [source validation grid](calibration.csv). Values in these files are proportions, including deltas. A blank cell indicates an undefined metric.
- Per-call decisions for [17 → 16](17_to_16.csv), [16 → 17](16_to_17.csv), [17 → 9](17_to_9.csv), [17 → 10](17_to_10.csv), [17 → 1](17_to_1.csv), [17 → 2](17_to_2.csv), [16 → 1](16_to_1.csv) and [16 → 2](16_to_2.csv).
- [Initial paired run](https://github.com/yonidavidson/batchat/actions/runs/52157048992) and [expanded run](https://github.com/yonidavidson/batchat/actions/runs/52157669558). The expanded run's `sleep-transfer-results` artifact includes all logits, source out-of-fold scores, confusion matrices and compact tables. GitHub retains the artifact for 30 days and may require sign-in.
- [Workflow](../../../.github/workflows/sleep-transfer.yml), [test coverage](../../../tools/colonies/sleep_test.py), [independent recount](../../../tools/colonies/sleep_verify.py) and [CSV export](../../../tools/colonies/report_sleep.py).

To recheck the saved scores, extract the ZIP outside the repository. From the repository root, use Python 3.12 to score it and compare the exported CSVs with these files.

```sh
python3 tools/colonies/sleep_verify.py /path/to/sleep-results --extra
python3 tools/colonies/report_sleep.py /path/to/sleep-results /tmp/sleep-recount
for file in /tmp/sleep-recount/*.csv; do
    cmp "$file" "data/colonies/sleep/$(basename "$file")"
done
```

The workflow also supports rebuilding from the public CC0 files. A cold run downloads tens of GB. For a local run, use the v33 dependencies pinned in the workflow. Prepare volumes 210–221 with `tools/four/colony_volumes.py`. For the expanded tests, also prepare 201–209 with the same script and 101–106 with `tools/colonies/summer_volumes.py`.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 tools/colonies/sleep_test.py
python3 tools/colonies/sleep.py 17 --extra
python3 tools/colonies/sleep.py 16 --extra
python3 tools/colonies/sleep_verify.py sleep-results --extra
```

For just the primary directions, omit `--extra` on all three commands. The website and the v33 result files are unchanged.
