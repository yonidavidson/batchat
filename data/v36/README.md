# Listening without a clock

[Interactive experiment](https://yonidavidson.github.io/batchat/?v=36#sequence) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=36#sequence) · [90-second film](https://yonidavidson.github.io/batchat/sequence-v36.mp4) · [Reproduction code](../../tools/v36)

**In group 16, adding recent calls and learning from unlabeled recordings raised balanced accuracy from 45.15% to 61.17% without using the hour.** The system detected 235 additional sleep-cluster calls and made 43 fewer false sleep predictions than the v35 single-call acoustic model. Reversing the two colonies raised balanced accuracy from 39.19% to 56.21%.

The main model can measure pauses. Its order-only alternative uses neither the hour nor the duration of the pauses. It found more sleep interactions in group 16, at the cost of more false alerts. Adding the time of day as a separate experiment produced the highest balanced accuracy for both young groups.

## What did the classifier get right?

Each direction uses a different supervised fit. Group 17 supplied the training labels for group 16 and vice versa. The two chambers housed five young Egyptian fruit bats each, with no individual shared across this split. We used the same 4,727 and 7,369 segmented recordings as [v35](../v35/). Balanced accuracy gives equal weight to recall for feeding, mating protest, perch display and interactions in the sleeping cluster. Sleep accounts for 90.1% of group 16, so always guessing sleep gives only 25% balanced accuracy.

| Model | Test 16 | Test 17 | Sleep hits in 16, out of 4,259 | False sleep alerts in 16, out of 468 |
|---|---:|---:|---:|---:|
| v33 encoder | 38.06% | 36.46% | 427 | 21 |
| v35 audio, one call | 45.15% | 39.19% | 2,580 | 121 |
| v36 self-supervision, one call | 48.60% | 45.68% | 2,379 | 83 |
| v36 sequence with both self-supervised tasks removed | 57.11% | 52.47% | 2,876 | 91 |
| v36 order branch alone, no gap lengths | 57.56% | 45.56% | 3,049 | 107 |
| v36 both branches without gap lengths | 55.99% | 51.74% | 2,629 | 73 |
| Gap statistics alone | 33.55% | 39.26% | 1,326 | 121 |
| **v36 both branches with relative gaps** | **61.17%** | **56.21%** | **2,815** | **78** |
| v35 with time of day | 60.74% | 55.18% | 2,867 | 49 |
| v36 with time of day | **66.84%** | **61.54%** | **3,181** | **49** |

| Observed context | v35 audio in 16 | v36 with gaps in 16 | v35 audio in 17 | v36 with gaps in 17 |
|---|---:|---:|---:|---:|
| Feeding | 159 / 311 | 250 / 311 | 126 / 291 | 214 / 291 |
| Mating protest | 54 / 132 | 61 / 132 | 178 / 525 | 286 / 525 |
| Perch display | 7 / 25 | 13 / 25 | 8 / 50 | 16 / 50 |
| Sleep cluster | 2,580 / 4,259 | 2,815 / 4,259 | 4,132 / 6,503 | 4,216 / 6,503 |

The 1,444 missed sleep interactions in group 16 were classified as feeding (453), protest (522) or perch display (469). Relative to v35 audio, v36 recovered 819 sleep calls and lost 584 previous hits. Four of five callers gained sleep hits. The standalone order branch gained sleep hits for all five. In group 17, false sleep predictions fell from 334 to 237 with the full model, but rose to 348 with the order branch alone.

## What did the model actually learn?

1. **Reconstruct hidden sound.** A neural network predicts 16 acoustic measurements from eight nearby frames inside a call. A masked frame cannot appear in its own input, even at a boundary. A shared network trains on 12 sampled positions per call from both colonies, with no behavior labels. We summarize the predicted shapes, the original acoustic shape, spectral changes and energy profiles. Four balanced logistic classifiers use each view together with its averages over the preceding 4 and 24 eligible calls. Their mean score forms the order-only branch.
2. **Find sounds that persist across calls.** On the source alone, a second learner looks for four projections of the five v35 acoustic feature sets that agree most strongly between adjacent calls. It solves a regularized generalized eigenvalue problem using symmetrized lag-one covariance and feature covariance plus 20 times the identity. No behavior labels enter this step. A shrinkage linear discriminant classifier uses the projection, a weighted history of up to 12 prior calls, the absolute differences, and 13 statistics of relative spacing over up to 32 previous calls. Weights decay by a factor of 0.84 per call and exponentially with a 1,800-second time constant.
3. **Combine the predictions.** The geometric mean weights the persistent-pattern branch twice as heavily as the order branch. All supervised classifiers use only source labels. Ties in recording time are excluded from one another's histories. No calendar, hour, caller, listener, channel or file identifier enters these predictions. Scores are for ranking contexts. They have not been calibrated as probabilities.
4. **Test the clock separately.** Multiply the combined scores by the same source-only time density used in v35. Moving all test timestamps forward by six hours leaves the input to the untimed models unchanged. The timed model drops to 49.30% in group 16 and 47.63% in group 17.

**Prior calls explain much of the gain.** With both forms of pretraining, adding the histories and gaps raised balanced accuracy by 12.57 and 10.53 percentage points. Replacing the learned projection with four principal components and removing the reconstruction head reduced performance by 4.07 and 3.74 points, respectively. Removing only the reconstruction head changed balanced accuracy by less than 0.6 points in either direction, with opposite signs. The results give stronger support to the sequence than to the neural network by itself.

## How did we choose a model?

We chose one rule across both young groups using their mean balanced accuracy, requiring improvement in sleep hits and balanced accuracy over v35 audio in both directions. Both groups had been studied previously. These are exploratory development results. Target labels were used to compare methods, so the numbers can overestimate performance in another colony.

The [100-setting fusion comparison](screen.csv) covers five history designs, four projection sizes and five pooling options following earlier explorations of classifier type, representations and history length. We fixed the choice, corrected edge indexing in the masked learner and reran the comparison. The same choice led the repeat. The top two settings differed by only 0.05 points on average.

- The selected setting, `minimal4mask0.33`, averaged 58.69% across directions.
- The runner-up, `simple4mask0.5`, used three time scales and equal branch weights. It scored 61.23% and 56.06%, with 3,110 sleep hits and 88 false sleep alerts in group 16. That is 295 more hits and 10 more false alerts than the selected setting.
- The highest group 16 result in that grid, 61.86%, came from `simple4base0.5`. Its reverse score was 54.52%.
- A [small Transformer](transformer.csv) predicted a masked call from eight preceding calls before supervised fine-tuning. Its best pretrained checkpoint averaged 50.70% across directions. The corresponding supervised-only run averaged 50.74%. Three random seeds were averaged. Column labels use T followed by the gap flag, pretraining flag and epoch.

[Confusion matrices and caller resampling](results.json) list observed rows and predicted columns in the order above. With 10,000 paired resamples of callers, the descriptive 95% intervals for v36 with gaps minus v35 audio were +8.53 to +36.39 points for group 16 and +0.55 to +23.51 for group 17. We discarded samples missing a class. Omitting one caller at a time kept the gain positive in both groups. Comparing v36 without the hour to v35 **with** the hour, both intervals include zero. There are just 25 perch examples in group 16, so a single correct perch decision moves balanced accuracy by a full percentage point. These intervals ignore model selection and between-lab variation.

## What if the colony is new?

The headline comparison uses unlabeled target calls for neural pretraining, feature ranks and standardization. A history is strictly earlier, but calibration can use later calls. It is a batch study on eligible archive clips. The gaps can reflect data collection, annotation and filtering as well as bat activity. A model trained on these gaps may perform differently on a continuous stream.

In a [separate week-one test](week.json), we trained the neural network on the source alone, froze every target reference distribution after the first seven days and scored subsequent calls. Removing the rest of the target data left the first 128 test feature rows unchanged. All source dates remained available.

| Test group | Unlabeled reference calls | Later test calls | v35 sound | v36 order | v36 with gaps |
|---|---:|---:|---:|---:|---:|
| 16 | 32 | 4,695 | 42.71% | 48.48% | 48.89% |
| 17 | 95 | 7,274 | 41.12% | 41.72% | 56.28% |

This shorter calibration found only 1 of 25 perch displays in group 16. In group 17, the full model made 112 fewer false sleep predictions than the matched audio baseline but missed 481 additional sleep calls. A [fixed-test calibration check](references.json) used the same calls after the first 512 in each group. Increasing the unlabeled reference from 32 to 128 to 512 yielded 47.11%, 48.14% and 51.73% in group 16. Group 17 reached 54.10%, 58.33% and 54.58%. More calibration did not always help.

For an additional test we refit the frozen method on two groups of adults in the same facility, with a separate masked network. The score rose from 42.26% to 44.37% for group 9 and from 36.27% to 38.78% for group 10 relative to v35 audio. It recognized only **4 of 237** and **0 of 19** feeding calls. The adult chambers are disjoint within their split, but some residents also appear in the young-bat study. We still need a new facility with different schedules, a fixed calibration period and independent labels. There is no direct head-to-head comparison with the original paper in this transfer test.

## Reproduce

The [underlying archive](https://doi.org/10.1038/sdata.2017.143) and [v35 workflow](../v35/README.md) supply the inputs. Run the band branch of v35 through validation and stress testing. Skip the optional higher-bandwidth features. The repository-only check requires Python and the existing aggregate results.

```sh
python3 tools/v36/verify.py
```

For full replication on Python 3.12 with NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0, run from the repository root after preparing the v35 inputs.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 tools/v36/test_patch_order.py
python3 tools/v36/test_history.py
python3 tools/v36/build.py
python3 tools/v36/patch_order.py --pair juvenile
python3 tools/v36/patch_order.py --pair adult
python3 tools/v36/verify_order.py
python3 tools/v36/sequence.py
python3 tools/v36/report.py bench36/report
python3 tools/v36/verify.py --folder bench36/report --local
python3 tools/v36/screen.py
python3 tools/v36/week36.py --out bench36/week.json
python3 tools/v36/references.py
```

Compare the resulting tables in `bench36` with the checked-in tables. As an optional control, install PyTorch 2.8.0 CPU, run `python3 tools/v36/neural.py 16` and repeat for 17. Then run `python3 tools/v36/screen.py --transformer`. The main classifier does not require PyTorch. The original live two-context demonstration remains separate from these four-context research results.
