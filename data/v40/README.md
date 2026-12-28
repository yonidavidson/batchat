# BatChat v40 · Why fewer feeding calls looked like sleep

[Interactive results](https://yonidavidson.github.io/batchat/?v=40#transfer40) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=40#transfer40) · [Captioned film](https://yonidavidson.github.io/batchat/?v=40#v40-cinema) · [Comparison plan](https://github.com/yonidavidson/batchat/blob/c648828e6251eedd9039302c89c6ec9f9ea54e78/tools/v40/PLAN.md) · [Reproduce](../../tools/v40)

**On the same 2,733 summer calls, the best of the planned variants reached 55.34% mean recall, up from 40.26%.** It combined two acoustic models and added training examples from colony 10. Feeding calls mistaken for interactions in a sleep cluster fell from 596 to 333. The largest gain in correct classifications came from mating protests. The new system missed 93 more sleep interactions.

With just the original training groups 16 and 17, the primary model A reached 43.43%. That is a modest gain on average and a small decline in colony 2. The larger result above includes more source data. We cannot attribute the full change to a new classifier.

## The comparison

The [v39 evaluation](../v39/) supplied a fixed baseline E, recording list and test protocol. We examined those results before designing this follow-up. We chose settings using only reciprocal transfer between groups 16 and 17, then evaluated the planned models on the same two summer groups without adjusting thresholds. The best variant is descriptive. These groups are held out of training, but we have seen their results before.

| Variant | Training groups | Colony 1 | Colony 2 | Mean recall | Correct calls | Sleep hits | False sleep alerts |
|---|---|---:|---:|---:|---:|---:|---:|
| E · previous expanding model | 16, 17 | 46.42% | 34.10% | 40.26% | 1,268 | 1,000 | 923 |
| A · local acoustic contrast and activity | 16, 17 | 52.91% | 33.95% | 43.43% | 1,013 | 555 | 383 |
| A10 · A with another source fit | 10, 16, 17 | 60.17% | 40.12% | 50.15% | 1,221 | 718 | 276 |
| B · frequency bands | 10, 16, 17 | 57.51% | **49.07%** | 53.29% | 1,384 | 924 | 528 |
| C · combine A and B | 10, 16, 17 | 57.13% | 45.04% | 51.09% | 1,293 | 836 | 511 |
| **C10 · combine A10 and B** | **10, 16, 17** | **61.82%** | 48.86% | **55.34%** | **1,405** | **907** | **443** |
| Current sound only | 16, 17 | 51.37% | 32.22% | 41.79% | 961 | 514 | 283 |
| Activity only | 16, 17 | 37.04% | 31.97% | 34.50% | 1,042 | 735 | 373 |

The four output classes are feeding, mating protest, threat display and interaction in a sleep cluster. Only three occurred in the summer benchmark. Every prediction of a threat display counts as an error. Within each colony we averaged the recall of those three observed classes, then averaged the two colony scores equally. The metric differs from the earlier four-class balanced accuracy. Raw accuracy, counting each call once, rose from 46.40% to 51.41% for C10. Of the paired decisions, 417 errors became correct, 280 previously correct calls became errors, and 988 calls stayed correct.

## Where the errors moved

| Observed context | Calls | E correct | C10 correct | Change in correct calls |
|---|---:|---:|---:|---:|
| Feeding | 928 | 199 | 230 | +31 |
| Mating protest | 427 | 69 | 268 | +199 |
| Interaction in a sleep cluster | 1,378 | 1,000 | 907 | −93 |

- **Sleep alerts became more precise.** Precision rose from 52.00% to 67.19% while recall fell from 72.57% to 65.82%. Colony 1 lost 19 sleep hits and shed 146 false alerts. Colony 2 lost 74 hits and shed 334 false alerts. Sleep here describes a social context in a resting group.
- **Feeding remains difficult.** C10 identified only 24.78% of feeding calls. Although 263 fewer feeding calls were labeled sleep, many errors shifted to protest or display. In colony 1 specifically, feeding hits fell from 82 to 76. Across all contexts, predictions of the absent display class rose from 98 to 317.
- **The strongest model depends on the goal.** B had the highest mean recall in colony 2. A10 produced the fewest false sleep alerts. E retained the most true sleep calls. C10 led on the equal-colony mean and on overall correct calls.

## How we built the models

1. **Keep both summer groups out of training.** We verified file keys, decoded waveform hashes and colony rosters. Colony 10 added no summer animals. It does share animals with group 16, another training group. Group 9 was excluded entirely because its roster overlaps summer colony 2. All data come from the [Prat et al. archive](https://doi.org/10.1038/sdata.2017.143).
2. **Choose settings on the source groups.** We compared 140 settings across five feature sets, including the two controls. We trained on 16 and validated on 17, then reversed them. A used the highest mean four-class balanced accuracy among the three combined feature sets. The validation stage used each entire source archive for normalization. The target runs used expanding references from earlier calls only after a seven-day warmup. [Grid](source-grid.csv) · [Choices](selection.json)
3. **Compare a call with its immediate surroundings.** A uses spectral coefficients, motion, rhythm and shape. It contrasts a call with up to 4, 24 and 64 earlier events inside 45 seconds, ten minutes and an hour respectively. It also measures recent counts and silences. Each source supplies a separate regularized linear discriminant. A10 adds the 1,576 labeled examples from 10 and averages three probability vectors equally. Its group 10 histories include all 5,194 available events. A uses 26,282 labeled calls from groups 16 and 17, including calls with uncertain speaker roles.
4. **Look at frequency bands.** B uses 13,166 known-role calls including 1,070 from 10. It measures energy across 28 frequency bands, modulation and syllable structure. We combined three classifiers using the geometric mean of their probabilities. C and C10 use the same equal-weight rule to combine the two acoustic approaches. The views reuse some of the same training recordings.
5. **Replay the full summer streams.** The first seven days supplied 620 unlabeled calibration clips. All 11,541 eligible clips entered the chronological streams, including 8,188 later clips outside the scored contexts. Only the same 760 and 1,973 benchmark calls from v39 contributed to the scores. After calibration, no tied or later event supplies history. Shifting timestamps and deleting the suffix preserved earlier predictions. Date, hour, microphone channel and identities were excluded as predictors. The benchmark uses annotated segments and relative intervals, which may reflect recording schedules.

## What the test supports

For C10, the gain over E was +15.08 percentage points. Omitting one shared calendar week at a time from scoring and recomputing the denominators gave +13.68 to +15.90 points across 13 omissions. For A the range was +1.82 to +4.18 points. These are sensitivity ranges. With only two previously evaluated summer colonies in one archive, this study cannot establish population-level significance. The next independent check needs another collection with all four contexts and no model changes based on those outcomes.

[Confusion matrices and week omissions](results.json) · [Weekly counts](weeks.json) · [Code and standard-library verifier](../../tools/v40)
