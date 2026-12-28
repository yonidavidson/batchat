# BatChat v46 · How close did we get to 95%?

[Aggregate checks and model code](../../tools/v46) · [Study plan](../../tools/v46/PLAN.md) · [All models](results.json) · [Without group 9](no9/results.json) · [Interactive chart data](v46.json)

**T2 correctly classified 2,383 of 2,733 summer calls (87.19%).** Reaching 95% on the full test would take at least 2,597 correct classifications, another 214. The planned primary combination J reached 86.79%. T2 led on accuracy after comparing ten new variants. Among the models compared here, the earlier R2 still leads on mean recall at 87.68%.

| Model | Correct | Accuracy | Colony 1 | Colony 2 | Mean recall |
|---|---:|---:|---:|---:|---:|
| v45 H2 · recording activity | 2,379 | 87.05% | 95.66% | 83.73% | 85.82% |
| v45 R2 · attention over earlier calls | 2,352 | 86.06% | 95.92% | 82.26% | 87.68% |
| v46 J · primary combination | 2,372 | 86.79% | 95.66% | 83.38% | 86.34% |
| v46 T2 · activity plus R2 and H2 | 2,383 | 87.19% | 95.53% | 83.98% | 86.42% |

The colony columns show accuracy on all 760 and 1,973 calls respectively. For mean recall we average the recall of feeding, mating protest and sleep-cluster interaction within each colony, then average the two colonies equally. Sleep describes the social setting. No threat was labelled. The classifier retained all four choices and its 27 threat predictions in T2 count as errors.

## Which calls changed?

Relative to H2, T2 fixed 37 decisions and lost 33. Colony 1 lost one net correct call (726/760), while colony 2 gained five (1,657/1,973). Leaving out each of 13 weeks from scoring in turn gave pooled differences ranging from −0.04 to +0.52 percentage points. These checks kept the original history and fits. The two-sided sign-flip comparison of the two colony accuracy changes gives **p = 1.00**. This small difference does not establish an improvement across colonies.

In colony 2, the classifier recognized 455 of 535 feeding calls, 225 of 325 protests and 977 of 1,113 sleep-cluster interactions. It mistook 83 protests for sleep-cluster interactions and 71 sleep-cluster interactions for protests. Together these account for 154 of the 316 errors.

The 21 earlier methods that could answer immediately all missed the same 208 calls. With ten more methods, 197 calls still had no correct top choice, 183 in colony 2. Even with the true label to guide a choice between those 31 answers, at most 2,536 calls could be right (92.79%). This diagnostic applies only to choosing an existing top choice. A classifier combining scores or learning from new signals can make different decisions.

## What happens when the model can abstain?

At a minimum T2 score of 0.80, **1,921 of 2,021 answers were correct (95.05%)**. The model answered 73.95% of calls and skipped 712. Counting skips as misses yields 70.29% on the full sample. Among answers in colony 2 alone, 1,276 of 1,368 were correct (93.27%).

| True context | Answered at 0.80 | Coverage |
|---|---:|---:|
| Feeding | 762 / 928 | 82.11% |
| Mating protest | 249 / 427 | 58.31% |
| Sleep-cluster interaction | 1,010 / 1,378 | 73.29% |

The maximum class score is uncalibrated. A threshold affects the mix of calls that receive answers. The planned positive thresholds were 0.70, 0.80, 0.90 and 0.95. The other positive thresholds in the chart are exploratory. At 0.99 the main fit answers only 300 calls and includes no protest from colony 1, so the two-colony mean recall is undefined.

## How the protocol evolved

- [v43](../v43) trained its acoustic models on earlier groups. Follow-up P used self-supervision and earlier feeding-like scores. Its summer mean recall was 81.31%.
- v44 kept this training condition in one comparison. C2 gave 82.07% accuracy and M1 gave 83.71% mean recall. A separate experiment introduced a **fully labelled reference colony from the same summer**. Each direction learned from the other colony. With this extra supervision E reached 86.10% accuracy and N reached 86.26% mean recall.
- v45 explored sequence models and broader activity histories under the reciprocal protocol. R2 and H2 serve as references here. Methods requiring later calls were excluded from v46.
- v46 reused the saved acoustic scores and activity traces. In each direction the transfer layer learned from the opposite summer colony. Both colonies had already influenced model design. The reciprocal test represents a setting where that labelled reference is available before use.

The first week in each destination stream provided unlabelled calibration. For each pre-segmented clip the model uses current acoustic information and strictly earlier history. The inputs omit time of day, file identity, bat identity and microphone identity. Relative intervals can reflect feeding schedules and recordings may carry room or equipment cues. The evaluation does not measure detection in continuous audio.

Training used groups 10, 16, 17 and a filtered group 9. Events with identified shared residents were removed from 9, though background voices could remain. Dropping group 9 entirely yielded 85.03% for T2 and 84.34% for H2 on the same summer calls. The original v33 group 16 sleep result (427/4,259) used a different split. Group 16 now contributes training data. Group 8 shares residents with colony 1 and is outside this comparison.

The two summer colonies have been studied repeatedly. The full-coverage target remains open. Establishing generalization will require a frozen model and independent colonies. These results do not establish superiority over a paper with a different task or split.
