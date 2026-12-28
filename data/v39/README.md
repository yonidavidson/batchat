# BatChat v39 · Can the model recognize calls from new colonies?

[Interactive results](https://yonidavidson.github.io/batchat/?v=39#transfer39) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=39#transfer39) · [Captioned film](https://yonidavidson.github.io/batchat/?v=39#v39-cinema) · [Frozen plan](https://github.com/yonidavidson/batchat/blob/11f2a10d398cd9baf68d1f6e5d739aa2976b0de7/tools/v39/PLAN.md) · [Code](../../tools/v39/README.md)

We took the models developed on groups 16 and 17 and tested them on two earlier summer colonies. **Mean recall improved from 37.84% to 40.26%** with no hour of day or later calls. The extended model recognized 141 more feeding calls but lost 24 mating protests and 46 sleep-cluster interactions. A lot of feeding calls still looked like sleep. In colony 2 the extended model reached only 34.10%.

## Who was held out?

[Prat et al. (2017), Tables 1 and 2](https://doi.org/10.1038/sdata.2017.143) identify eight bats in colony 1 and seven in colony 2. The complete summer rosters are disjoint from the ten bats in groups 16 and 17 and from each other. We verified the annotation tables, checked recording IDs and compared SHA-256 hashes of decoded PCM against all 35,325 records in the two source streams. No matches or duplicate target waveforms were found. Many clips lack speaker identity and the summer annotations lack listener identity. Those clips were retained. The identity check relies on the documented colony membership.

These are new groups for the tested models within the [same CC0 research archive](https://doi.org/10.6084/m9.figshare.c.3666502). The summer colonies included adults and pups. The training groups consisted of young bats. The seasons, group compositions, available annotations and recording conditions differ. This design cannot isolate the effect of any one difference. It also cannot establish performance in an independent field study.

| Stream | All eligible clips | First seven days | Later, outside benchmark | Scored | Feeding | Protest | Sleep cluster |
|---|---:|---:|---:|---:|---:|---:|---:|
| Colony 1 | 4,003 | 407 | 2,836 | 760 | 393 | 102 | 265 |
| Colony 2 | 7,538 | 213 | 5,352 | 1,973 | 535 | 325 | 1,113 |
| Both | 11,541 | 620 | 8,188 | **2,733** | 928 | 427 | 1,378 |

All 11,541 single-interaction clips with usable audio entered the sequence. We retained calls outside the four contexts as history so the model could not infer the correct context from preselection. It received annotated segments rather than a continuous recording. True contexts were joined for scoring after predictions. The film plays a mating protest from the calibration week of colony 1 at one quarter of its original speed.

## How we scored the models

There are **no labeled threat displays** in either summer colony. All four outputs stayed active. We counted a prediction of threat display on any scored call as an error. We calculated recall for feeding, mating protest and interaction in a sleep cluster, averaged the three recalls equally within each colony, then gave both colonies equal weight. A constant prediction of any one observed class scores 33.33%. Uniform random guessing across all four outputs has expectation 25%. The new score is on a different scale from the four-class balanced accuracy in v38. A sleep-cluster interaction is a behavioral context, not evidence that the bat was asleep.

| Model | Colony 1 | Colony 2 | Mean recall | Correct / 2,733 | Sleep hits / 1,378 | False sleep alerts |
|---|---:|---:|---:|---:|---:|---:|
| D · previous activity model | 43.29% | 32.39% | 37.84% | 1,197 | 1,046 | 1,053 |
| **E · v38, expanding calibration** | **46.42%** | **34.10%** | **40.26%** | **1,268** | **1,000** | **923** |
| v38 archive, including later calls | 43.50% | 37.92% | 40.71% | 1,202 | 958 | 953 |

The archive model had the highest three-context mean, with 0.45 points more than E. It correctly classified 66 fewer calls overall. Raw accuracy counts calls equally and the primary metric gives equal weight to the three contexts and both colonies.

| Observed behavior | D correct | E correct | Archive correct | D → E recall, pooled calls |
|---|---:|---:|---:|---:|
| Feeding | 58 | 199 | 84 | 6.25% → 21.44% |
| Mating protest | 93 | 69 | 160 | 21.78% → 16.16% |
| Interaction in sleep cluster | 1,046 | 1,000 | 958 | 75.91% → 72.57% |

In colony 1, sleep hits rose from 221 to 228 and false alerts fell from 361 to 324. In colony 2, hits fell from 825 to 772 and false alerts fell from 692 to 599. E still classified 596 of 928 feeding calls as sleep. Of E's 1,923 sleep predictions only 1,000 were correct (52.00%). These errors limit practical use.

## What was fixed before prediction?

- We rebuilt the original v38 fits separately for source 16 and source 17 and verified them on the previous predictions. The new deployment rule averages their probability vectors equally before final classification. The individual fits are reported in [results.json](results.json). No summer label was used for training, pretraining, model selection or threshold tuning.
- D and E both use a week of unlabeled target sound for calibration. As calls arrive the reference expands using strictly earlier events. E combines D, a second fit using additional labeled training examples with uncertain speaker roles, and a Transformer that looks back up to 64 calls. A separate network can change sleep to feeding if the average feeding score reaches 0.70. We retained the v38 weights of 25%, 55% and 20%. The specialist and Transformer use only source labels or source pretraining data. The summer stream has no equivalent role partition, so both target activity inputs use the full sequence.
- Relative gaps and order are available. Hour, date, channel and identities are excluded as predictors. Shifting the time origin by 17,291 seconds and removing everything beyond the first 512 scored-period inputs preserved the earlier decisions in each source and target pair.
- The archive arm uses the previously selected v38 configuration with target-wide unlabeled normalization, earlier and later calls and a supervised Transformer. It was evaluated on the same post-calibration calls. It is unsuitable for a prediction at the instant of recording.
- We used the summer protocol recorded before inference. A conditional four-context analysis of older autumn colonies 9 and 10 required their full cached MFCC features. Those caches were unavailable. No autumn data enter these results.

## How stable is the result?

E gained **3.13 percentage points in colony 1** and **1.71 in colony 2**. When we omitted each of 13 shared calendar weeks from scoring in turn and recalculated the class denominators, the mean gain ranged from **1.82 to 3.01 points**. This is a sensitivity check. It is neither a confidence interval nor a test on independent colonies. Two held-out groups are insufficient for a population-level claim. The p values reported in v38 belong to a different comparison.

[Confusion matrices, diagnostics and deletion analysis](results.json) · [Matrices by week](weeks.json) · [Reproduce the analysis](../../tools/v39)
