# Can BatChat recognize a situation in a different colony?

[View the bilingual results](https://yonidavidson.github.io/batchat/?v=33#colonies) · [Previous benchmark](../four/README.md)

We evaluated **14,226 unique labeled calls from 19 callers** in four groups. The primary test uses 12,096 recordings from two groups of young bats recorded in parallel. Each model trains on one entire group and predicts the four situations in the other. The two groups have no bats in common.

**The encoder alone scored highest in both directions.** Its mean balanced accuracy rose from 34.8% with 2,130 labels to 37.3% with all labels. The increase was 2.4 percentage points using unrounded scores. Its full-data advantage over the reconstructed baseline averaged 4.7 points and stayed positive when we left any single test caller out of scoring. We compared six models on these two groups, so this is an exploratory result.

**Sleep calls were the clearest failure.** The encoder recognized 427 of 4,259 sleep interactions in group 16 (10.0%) and 3,227 of 6,503 in group 17 (49.6%). Across all settings its raw accuracy was 15.1% and 47.7%, respectively. Group 16 had just 25 perch displays, including 18 from one bat. Use these scores to judge the research models. They are too inconsistent for reliable four-way live predictions.

| Model | Train 17, test 16 | Train 16, test 17 | Mean of both directions |
| --- | ---: | ---: | ---: |
| Reconstructed GMM–UBM | 34.9% | 30.2% | 32.6% |
| Direct frequency bands | 31.4% | 34.8% | 33.1% |
| Predictive encoder alone | 38.1% | 36.5% | 37.3% |
| BatChat combined | 34.4% | 36.2% | 35.3% |
| Direct MFCCs | 30.1% | 30.8% | 30.5% |
| Matched MFCCs and encoder | 32.4% | 30.9% | 31.6% |

The table shows balanced accuracy. Every situation gets equal weight. Each direction uses a fresh model. There are only two primary groups and the scores are descriptive.

## Did more labels help?

The training pool includes 7,369 calls for testing group 16 and 4,727 for testing group 17. We kept the recordings used for testing and unsupervised learning fixed. Change is the full score minus the five-run mean, in percentage points (pp).

| Test group | Model | 2,130 labels, mean | Range of five runs | All labels | Change (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 | Reconstructed GMM–UBM | 36.4% | 35.0%–37.9% | 34.9% | -1.4 |
| 16 | Direct frequency bands | 30.0% | 25.4%–33.8% | 31.4% | +1.3 |
| 16 | Predictive encoder alone | 36.0% | 32.0%–41.6% | 38.1% | +2.1 |
| 16 | BatChat combined | 36.3% | 31.9%–41.6% | 34.4% | -1.9 |
| 16 | Direct MFCCs | 30.7% | 27.1%–32.9% | 30.1% | -0.6 |
| 16 | Matched MFCCs and encoder | 32.7% | 28.9%–35.9% | 32.4% | -0.3 |
| 17 | Reconstructed GMM–UBM | 29.6% | 28.1%–30.6% | 30.2% | +0.5 |
| 17 | Direct frequency bands | 33.2% | 31.2%–34.5% | 34.8% | +1.6 |
| 17 | Predictive encoder alone | 33.7% | 30.3%–35.2% | 36.5% | +2.8 |
| 17 | BatChat combined | 35.8% | 32.6%–40.1% | 36.2% | +0.4 |
| 17 | Direct MFCCs | 29.2% | 26.9%–30.9% | 30.8% | +1.7 |
| 17 | Matched MFCCs and encoder | 29.5% | 27.0%–31.4% | 30.9% | +1.4 |

## Which settings transferred?

Each score is the fraction of true calls in that setting identified correctly. The caller count shows how many individuals contributed to each estimate.

| Test group | Context | Calls | Callers | GMM | Encoder | BatChat combined | Matched MFCCs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | Feeding | 311 | 5 | 88.7% | 73.3% | 77.5% | 81.7% |
| 16 | Mating protest | 132 | 5 | 40.9% | 40.9% | 31.8% | 37.9% |
| 16 | Perch display | 25 | 3 | 0.0% | 28.0% | 16.0% | 0.0% |
| 16 | Sleep cluster | 4,259 | 5 | 10.1% | 10.0% | 12.4% | 10.0% |
| 17 | Feeding | 291 | 5 | 85.9% | 43.6% | 48.1% | 55.0% |
| 17 | Mating protest | 525 | 5 | 8.2% | 28.6% | 18.9% | 10.9% |
| 17 | Perch display | 50 | 5 | 8.0% | 24.0% | 52.0% | 28.0% |
| 17 | Sleep cluster | 6,503 | 5 | 18.5% | 49.6% | 25.9% | 29.7% |

## All eight comparisons

For a given test group, every row scores identical recordings. These rows share data and cannot be added together as independent tests.

| Train | Test | Training calls | Test calls | GMM | Encoder | BatChat combined | Matched MFCCs | Predictions | Audit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 17 | 16 | 7,369 | 4,727 | 34.9% | 38.1% | 34.4% | 32.4% | [CSV](17_to_16.csv) | [JSON](17_to_16.json) |
| 16 | 17 | 4,727 | 7,369 | 30.2% | 36.5% | 36.2% | 30.9% | [CSV](16_to_17.csv) | [JSON](16_to_17.json) |
| 9 + 10 | 17 | 2,130 | 7,369 | 35.7% | 27.3% | 29.8% | 32.7% | [CSV](9-10_to_17.csv) | [JSON](9-10_to_17.json) |
| 9 + 10 + 16 | 17 | 6,857 | 7,369 | 32.6% | 35.2% | 37.3% | 35.5% | [CSV](9-10-16_to_17.csv) | [JSON](9-10-16_to_17.json) |
| 10 | 9 | 994 | 1,136 | 26.3% | 38.0% | 26.6% | 18.5% | [CSV](10_to_9.csv) | [JSON](10_to_9.json) |
| 10 + 17 | 9 | 8,363 | 1,136 | 31.2% | 30.3% | 32.1% | 35.9% | [CSV](10-17_to_9.csv) | [JSON](10-17_to_9.json) |
| 9 | 10 | 1,136 | 994 | 35.4% | 26.5% | 24.8% | 40.0% | [CSV](9_to_10.csv) | [JSON](9_to_10.json) |
| 9 + 17 | 10 | 8,505 | 994 | 34.8% | 30.3% | 30.7% | 30.7% | [CSV](9-17_to_10.csv) | [JSON](9-17_to_10.json) |

| Group | Callers | Feeding | Mating protest | Perch display | Sleep cluster | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 9 | 3 | 237 | 79 | 238 | 582 | 1,136 |
| 10 | 6 | 19 | 168 | 65 | 742 | 994 |
| 16 | 5 | 311 | 132 | 25 | 4,259 | 4,727 |
| 17 | 5 | 291 | 525 | 50 | 6,503 | 7,369 |

## Does one caller drive the result?

These are the scores after excluding one individual from the test predictions without refitting. A missing class leaves balanced accuracy undefined.

| Test group | Omitted bat | Remaining calls | GMM | Encoder | BatChat combined | Matched MFCCs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 208 | 4,422 | 35.2% | 37.7% | 34.3% | 32.4% |
| 16 | 211 | 3,615 | 36.3% | 37.6% | 35.8% | 33.5% |
| 16 | 216 | 3,442 | 30.7% | 37.5% | 31.5% | 28.5% |
| 16 | 221 | 4,465 | 35.1% | 38.6% | 34.6% | 32.9% |
| 16 | 231 | 2,964 | 34.8% | 38.3% | 36.7% | 32.0% |
| 17 | 207 | 6,996 | 29.7% | 37.3% | 36.9% | 30.4% |
| 17 | 210 | 6,545 | 30.0% | 35.8% | 35.1% | 30.4% |
| 17 | 215 | 3,759 | 30.6% | 32.9% | 34.2% | 29.5% |
| 17 | 220 | 6,622 | 30.0% | 37.4% | 36.0% | 31.0% |
| 17 | 230 | 5,554 | 31.1% | 40.0% | 41.9% | 35.0% |

## How we kept the colonies separate

The colony numbers are treatment IDs from [Prat et al. (2017), Tables 1 and 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5625625/). We used the [CC0 audio archive](https://doi.org/10.6084/m9.figshare.c.3666502), volumes 201–222. The colony observations came from the same laboratory. Microphones, housing and recording channels can influence these scores.

The main comparison uses groups 16 and 17, five young bats in each, recorded in separate chambers between December 2012 and May 2013. The study describes the pups in group 16 as having been raised with a colony and those in group 17 as having been raised separately with their mothers. The training and test recordings can share dates. This tests transfer across these groups at the same facility. It does not establish performance on wild colonies or translation of a call.

Groups 9 and 10 provide a second comparison on the adult female callers from our [first experiment](../four/README.md). Several pups in those chambers later formed group 16. We therefore never place group 16 on the opposite side of a split from either 9 or 10. Group 17 shares no residents with those three groups. We exclude later treatments in which animals moved again. The groups differ in age, sex distribution, recording conditions and frequency of situations. The adult comparisons that add a younger group change the type and amount of training data at the same time.

### Eligibility and separation

- Require one annotated interaction per recording, two distinct identified participants, a voiced segment of at least 20 ms and usable band features. Remove identical PCM audio by SHA-256 before splitting. Numeric context codes are 3 for food, 9 for mating protest, 10 for a non-contact perch display and 12 for a sleep-cluster interaction.
- Require both participants to belong to the published roster. Include all eligible callers in 16 and 17. For 9 and 10, retain adult females as callers. Recordings with uncertain caller and listener roles are eligible only for the background model when the pair is known.
- Check disjointness of entire resident lists, callers, listeners, background participants and audio digests. Start over for every training set. We do not reuse any earlier BatChat weights. Some group recordings were used as unlabeled audio in the earlier experiment, so this is a fresh split of an existing archive.
- Fit normalization, the background mixture, both predictive encoders and the classification heads on source audio only. A channel missing from the training set gets the source background mean weighted by frame count. Each audit lists these channels. The same channel number can recur across different treatment periods.

### What each model sees

The algorithms and regularization follow the [four-context protocol](../four/README.md). The GMM–UBM baseline reconstructs the approach of [Prat, Taub and Yovel (2016)](https://doi.org/10.1038/srep39419) with a 16-component background mixture trained on 3,900 source syllables. For comparison we include the 64 mel-frequency cepstral coefficients (MFCCs) directly, and the same inputs combined with a predictive encoder trained on those background syllables. Both MFCC probes use the same regularization.

BatChat uses 28 frequency bands. Its compact JEPA-inspired encoder predicts a hidden frame from its neighbors. Here we train that encoder on the training group's own calls with labels hidden. We report the bands, encoder and combined representation separately. None of the classifiers receives caller ID, date, group ID or file name as input. Predictions use the observed study labels as their reference. The live website classifier still handles two settings.

### Scoring and checks

Each test recording receives one prediction from each model. Balanced accuracy is the mean of the four recalls, giving rare settings as much weight as sleep interactions. Expected balanced accuracy for random guessing is 25%. Percentages and differences are calculated before rounding. The two-direction summary averages the two balanced accuracies equally. We keep the two directions visible because outcomes can differ.

The five smaller training samples use seeds 31–35 and preserve context proportions. We keep the full source audio for unsupervised learning in every trial and use only 2,130 labeled recordings to adapt the mixtures or fit the classification heads. This measures how many **labels** help with a fixed audio pool. Sample ranges describe variation between these five draws. Floating-point calculations can vary slightly across runners, even with fixed seeds. The tables here use the archived predictions from [the verified run](https://github.com/yonidavidson/batchat/actions/runs/51856774692). With only two primary groups, a population-level confidence interval for new colonies would be misleading.

## Reproduce and audit

Run the [Cross-colony benchmark workflow](../../.github/workflows/colonies.yml) with Python 3.12. A cold run downloads tens of GB, checks each archive license and checksum, and caches acoustic features. The workflow exports the verified CSV and JSON results as an artifact. [Source and tests](../../tools/colonies) use the [shared acoustic features and models](../../tools/four).

Each CSV contains the recording ID, archive volume, YYMMDD date, caller, listener, observed context and prediction codes. A suffix from 31 to 35 identifies a smaller training sample. JSON files include class counts, participant lists, training sizes, test confusion matrices in context order 3, 9, 10, 12 (true rows, predicted columns), and the results after excluding each test caller from scoring. The independent verifier reconstructs all scores from the prediction rows and compares the training counts with the corresponding held-out files.

To check the published results without audio downloads or third-party dependencies, run these commands from the repository root.

```sh
python3 tools/colonies/test_split.py
python3 tools/colonies/verify.py data/colonies
```
