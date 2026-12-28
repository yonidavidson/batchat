# BatChat v38 · Feeding or resting?

[Interactive comparison](https://yonidavidson.github.io/batchat/?v=38#specialist) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=38#specialist) · [Film](https://yonidavidson.github.io/batchat/context-v38.mp4) · [Code and reproduction](../../tools/v38) · [Time-stamped comparison plan](https://github.com/yonidavidson/batchat/blob/2bc578cb7c06b798a44a4a323be3f479355dd71d/tools/v38/PLAN.md)

Of 1,410 false sleep alerts in v37, 1,177 were feeding calls. We added a network that checks the distinction and a Transformer that uses up to 64 earlier events. The largest gain came when we also trained on examples with uncertain speaker roles from the other group. The new model made **780 fewer false alerts** at the cost of **95 more missed sleep interactions**.

## Two planned comparisons on 14,186 calls

We reused recordings from groups 16 and 17 where the context was known but speaker roles were uncertain. Each direction uses the other group's training labels only. For example, to score 16, the baseline learns from 7,369 known-role examples in 17. The expanded model also uses 7,035 uncertain-role examples from 17. In reverse, the corresponding counts are 4,727 and 7,151. Neither target's answers are supplied to its own model.

The four rows of each [confusion matrix](comparison.json) are observed feeding (3), mating protest (9), threat-like display (10) and interaction in a sleep cluster (12). Columns follow the same order. Sleep here means social interaction in a resting group. Balanced accuracy (BA) averages the four recalls. We average the directions equally and pool counts across directions. There are 10,985 sleep interactions in this comparison.

| Model | BA 16 | BA 17 | Mean BA | Sleep hits | False sleep alerts | Of which feeding |
|---|---:|---:|---:|---:|---:|---:|
| D · v37 activity and acoustics | 47.84% | 44.91% | 46.37% | 8,619 | 1,410 | 1,177 |
| S · same training labels | 48.90% | 48.27% | 48.58% | 8,701 | 1,190 | 958 |
| E · extra source labels | 56.26% | 54.59% | **55.43%** | 8,524 | 630 | 429 |

In group 16, E reduced false alerts from 585 to 257 and hits from 4,271 to 4,206. In group 17, false alerts fell from 825 to 373 and hits from 4,348 to 4,318. S retained more true sleep interactions in both directions.

- D combines MFCC summaries, call history, intervals and a transition filter. We reproduced its v37 decisions on all 14,186 calls.
- S combines D and the masked Transformer with weights 0.80 and 0.20 in log space. E uses 0.25 D, 0.55 D refitted on uncertain-role source examples and 0.20 Transformer. A three-seed binary network can change a sleep prediction to feeding when its feeding score reaches 0.70. We trained this specialist on known-role source examples for S and uncertain-role source examples for E.
- Both use order and relative gaps, with no hour, date or identity as a predictor. The target distribution sets acoustic ranks without target labels. The masked Transformer learned to reconstruct missing sound features on all 26,282 calls, including the evaluation inputs. These archive methods require an unlabeled batch. Stored call density can reflect the recording and annotation schedule.

### How consistent was the difference?

| Paired change | BA change | Descriptive 95% interval | Positive weeks | Weekly Holm p | Fortnight Holm p |
|---|---:|---:|---:|---:|---:|
| S − D | +2.21 points | +0.73 to +3.53 | 18/21 | 0.007151 | 0.039063 |
| E − D | +9.06 points | +6.08 to +12.13 | 20/21 | 0.000019 | 0.003906 |

The [weekly contributions](weeks.csv) sum each call's paired change in correctness, weighted by 100 divided by eight times its group and class count. We grouped both chambers together into seven-day blocks from 18 December 2012 and enumerated all 2²¹ two-sided sign assignments. Holm correction covers the two planned comparisons. The sensitivity check pairs consecutive blocks and retains the final week. The interval resamples the fixed weekly contributions 50,000 times, holding denominators and trained models fixed.

The test assumes that under the null the joint signs can be flipped independently by block. Dependence across weeks, reciprocal training, reuse of the same groups and prior inspection of v37 limit the interpretation. These p values describe consistency conditional on these data and assumptions. They do not measure performance in a new colony. The archive search and follow-up replay below are outside this test family. The [original paper](https://doi.org/10.1038/srep39419) used a different design. A head-to-head ranking would require identical samples, labels, inputs and splits.

### Which changes helped?

For the standalone Transformer, source-only normalization gave 48.36%. Using the target's unlabeled sound distribution gave 51.65%. Adding masked pretraining gave 48.05%. Self-supervision by itself did not improve that comparison. E without the specialist reached 54.84% with 8,749 hits and 756 false alerts. The specialist therefore removed 126 false alerts and 225 true hits. A further exploratory variant using only the matched source model and its specialist reached 56.45% but lost 1,015 hits versus D. These diagnostics are descriptive.

## Replay with no later target recordings

After seven days for calibration we scored the same 13,996 subsequent uncertain-role calls in both runs. The Transformer pretrains on the source only. For the frozen version, target calibration stays fixed. For the expanding version, each new timestamp updates the reference available at later timestamps, without access to target answers. Calls at the same time cannot supply each other's history. We checked the predictions after removing future calls.

| Calibration | D mean BA | S mean BA | E mean BA | D → E sleep hits | D → E false alerts |
|---|---:|---:|---:|---:|---:|
| [Frozen](short.json) | 38.02% | 38.45% | 40.86% | 6,937 → 9,248 | 1,722 → 1,940 |
| [Expanding](online.json) | 46.27% | 47.82% | **54.97%** | 8,547 → 8,620 | 1,315 → 698 |

With expanding calibration in both models, E found 138 more sleep calls in 16 and 65 fewer in 17. False alerts fell from 559 to 331 and from 756 to 367. The follow-up simulates arrival order on an existing archive. A prospective test would lock E and the expanding reference, warm up on unlabeled recordings from fresh colonies, then score subsequent calls once and report colony-level uncertainty.

## Group 16 on the original 12,096 known-role calls

This is a separate exploratory search. The offline models use both earlier and later calls, without time of day. The denominators are 4,259 sleep interactions in 16 and 6,503 in 17.

| Model | BA 16 | Hits / false alerts 16 | BA 17 | Hits / false alerts 17 |
|---|---:|---:|---:|---:|
| v33 encoder | 38.06% | 427 / 21 | 36.46% | 3,227 / 242 |
| v37 offline | 70.71% | 3,101 / 65 | 62.59% | 4,982 / 237 |
| v38 selected | **74.57%** | **3,327 / 64** | **62.61%** | **5,022 / 233** |
| v38 highest BA in 16 | 75.04% | 3,347 / 61 | 61.06% | 5,044 / 260 |

We searched [2,304 history settings](development.csv) and [1,296 offline refinements](symmetric.csv). We selected the highest mean BA among configurations that improved BA in both groups, preserved or increased sleep hits and avoided additional false alerts in either. The best unrestricted mean was 68.72% with three extra false alerts in 16. The selected mean was 68.59%. The highest earlier-only mean in the first grid yielded 69.81% and 60.69% using unlabeled batch calibration.

The selected configuration, `sound_0.75_split_0.45_mean_0.2_raw`, combines a shrinkage discriminant on activity and acoustic histories with a classifier using separate summaries from each side of the call. We combine forward and backward transition scores geometrically and give 20% weight to the supervised Transformer. It uses no feeding override. The 75.04% setting traded away performance in 17. Both choices were evaluated on the same calls used to choose them.

Run `python3 tools/v38/verify.py` from the repository root to check the aggregates, comparisons and selection using the Python standard library.
