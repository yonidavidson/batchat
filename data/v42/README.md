# BatChat v42 · When the models disagree

[Interactive model](https://yonidavidson.github.io/batchat/?v=42#circuit42) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=42#circuit42) · [Three-minute film](https://yonidavidson.github.io/batchat/?v=42#v42-cinema) · [Reproduce](../../tools/v42) · [Single-channel check](#one-microphone-in-group-8)

**The strongest follow-up without the hour or microphone identity reached 72.93% mean recall in the two summer colonies, up from 67.44%.** Model X recognized 599 of 928 feeding interactions and 1,072 of 1,378 sleep-cluster interactions. The previous model F recognized 477 and 1,043 respectively. False sleep predictions fell from 301 to 240. When we excluded the entire training room with two shared residents, X reached 66.92% versus 60.65% for F.

The separate model L reached **85.07%** when given the microphone channel for every clip. In one summer group, all 489 scored calls on a particular channel were feeding interactions. That result depends on the recording setup. We also tested a one-microphone group, where the new and old channel-free systems made the same number of correct decisions overall.

## How the networks connect

1. **Inside a call.** A small convolutional network N processes 64 time bins. Three layers follow changing frequency patterns. The network combines these with summaries of the call and its recent acoustic history.
2. **Across calls.** A second network Q updates a 32-unit memory from the previous 12 calls and elapsed gaps. It joins that memory with a separate representation of the current call.
3. **Pooling.** The two networks, adult linear models R, boosted trees T and the earlier C10 model each send four scores. The pooled model U takes a weighted geometric mean. The trees have weight 1 and each other path has weight 2. F then multiplies feeding by 1.6 and threat display by 0.75 and normalizes.
4. **History.** J adds evidence from recurring acoustic patterns, predictions in the last 20 minutes and a fixed preference for protests over threat displays. X adds the contrast between the last two hours of activity and a window seven to fourteen hours earlier. This requires relative intervals and can exploit recurrent schedules even though no clock of day is used.

N and Q disagreed on 1,574 of 2,733 summer calls. On the 668 feeding calls in that subset, J identified 418 versus 318 for F. On the other 260 feeding calls it identified 191 versus 159. These are descriptive breakdowns after scoring.

The animation uses [a composite of 16 deliberately selected feeding calls](example.json). N chose feeding while Q disagreed, C10 missed, U favored threat and F changed to feeding. Scores were pooled geometrically across those cases. The chart shows an average of internal activations from one seed for each network. The final scores reflect both seeds. A visitor can mute individual paths to see U and F recomputed. [Later adjustments](extension.json) use complete model histories. Scores for a selected illustration cannot be interpreted as predictive accuracy.

## How much did each change help?

[Plan fixed before new scores](https://github.com/yonidavidson/batchat/blob/f4fc2878bb9b01b9b83ba7f89a4df0836003a525/tools/v42/PLAN.md) · [Frozen estimators](https://github.com/yonidavidson/batchat/tree/1ef220730a46192a6d3d00f89431b4a1cf185bf0/tools/v42) · [All matrices](results.json) · [Week counts](weeks.json)

| Model | Colony 1 | Colony 2 | Mean recall | No room 9¹ | Feeding | Protest | Sleep | False sleep |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F · v41 reference | 77.80% | 57.08% | 67.44% | 60.65% | 477 | 258 | 1,043 | 301 |
| S · Repeated acoustic patterns | 83.21% | 56.37% | 69.79% | 62.46% | 589 | 230 | 1,002 | 252 |
| K · Recent predictions | 77.80% | 59.71% | 68.76% | 61.53% | 490 | 281 | 1,025 | 238 |
| P · Class weights only | 79.61% | 60.56% | 70.08% | 61.93% | 487 | 293 | 1,044 | 322 |
| **J · Combined update** | 83.69% | 60.60% | 72.14% | 65.75% | 609 | 262 | 994 | 232 |
| V · Two training tasks | 68.21% | 39.14% | 53.67% | 47.02% | 329 | 199 | 855 | 197 |
| H · J with V | 82.12% | 54.80% | 68.46% | 63.16% | 574 | 230 | 995 | 235 |
| M · v41 with channel | 87.10% | 79.54% | 83.32% | 57.72% | 837 | 301 | 1,168 | 146 |
| G · Gap-based assignment | 87.10% | 79.54% | 83.32% | 80.07% | 837 | 301 | 1,168 | 146 |
| L · J with channel | 87.36% | 82.78% | 85.07% | 83.53% | 864 | 318 | 1,168 | 115 |

¹ Only this column reports the average obtained after omitting all of room 9. Other columns use the filtered training set. See [complete exclusion results](no9/results.json).

The primary planned change S improved the average by 2.35 points but lost 0.71 points in colony 2. J performed best among the planned channel-free comparisons. It recovered 132 more feeding calls than F, lost 49 sleep hits and removed 69 false sleep predictions. P alone reached 70.08%, so changing the class weights explains part of the gain. J added 2.06 points over P. The additional neural model V did not improve J when combined in H.

V and H use an auxiliary task with source-room channel labels during training. M, G and L require the target channel for each call. M assigns channels by N's initial feeding scores. G and L assign the channel with the larger 99th percentile of gaps in the first week. Its association with feeding was already known from earlier work. M and G made identical decisions in the filtered run. When room 9 was omitted, they diverged.

## A second look at colony 2

[Follow-up plan after the first comparison](https://github.com/yonidavidson/batchat/blob/7a75a4102ea228a66fa806760806c8b955605f2e/tools/v42/FOLLOWUP.md) · [Results](extra/results.json) · [Excluding room 9](no9/extra/results.json)

| Model | Colony 1 | Colony 2 | Mean recall | No room 9¹ | Feeding | Protest | Sleep | False sleep |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| W · Longer acoustic contrast | 81.33% | 59.01% | 70.17% | 62.96% | 590 | 255 | 1,016 | 245 |
| **X · J with call rates** | 83.80% | 62.06% | 72.93% | 66.92% | 599 | 263 | 1,072 | 240 |
| Y · W and X | 83.29% | 60.46% | 71.87% | 65.29% | 593 | 258 | 1,052 | 244 |
| D · v41 channel calibration | 83.93% | 68.33% | 76.13% | 57.04% | 708 | 281 | 1,007 | 201 |
| E · Acoustic channel estimate | 77.48% | 70.52% | 74.00% | 70.93% | 875 | 226 | 959 | 100 |

With X, colony 2 gained 78 sleep hits over J, from 752 to 830. The gain in colony 1 was zero for that context. Across both colonies X lost 10 feeding hits relative to J, gained one protest and made eight more false sleep predictions. Against the previous F it corrected **255 errors** while introducing 99. It got 1,934 of 2,733 calls right (70.76% raw accuracy). The [paired gain](paired.json) in mean recall stayed between 5.06 and 5.81 points after omitting each week from scoring. All 13 omissions reuse the original history.

D and E require first-week microphone identities and infer channel association from sound thereafter. E found 875 feeding interactions but sacrificed too many protests and sleep hits to exceed D in the original source setup. We did not choose E for the channel-free comparison.

## One microphone in group 8

[Separate plan](https://github.com/yonidavidson/batchat/blob/a00cacaef2b0555e2c15802cd41a71d6a5bf085d/tools/v42/ROOM8.md) · [All confusion matrices](room8.json)

We retrieved a later group from [files106](https://doi.org/10.6084/m9.figshare.4555909), verified the archive checksum and applied the fixed models. Of 378 eligible clips, 110 entered the first week, 81 later clips supplied history outside the four target contexts and 187 were scored. No recording or decoded waveform was shared with the training set. None of the four named animals appeared in the training labels. Two appeared in the earlier evaluation of group 1. Some roles in the original annotation are unknown.

| Model | Feeding / 65 | Sleep / 121 | Protest / 1 | Total / 187 | Mean of feeding and sleep recalls |
|---|---:|---:|---:|---:|---:|
| C10 | 53 | 85 | 0 | 138 | 75.89% |
| F | 53 | 88 | 0 | 141 | 77.13% |
| J | 54 | 81 | 0 | 135 | 75.01% |
| X | 56 | 85 | 0 | 141 | 78.20% |

X identified three more feeding calls and three fewer sleep interactions than F. The only protest was missed by all models. With room 9 removed, X identified 53 feeding calls and 98 sleep interactions versus 47 and 106 for F. No two-channel model was applicable. The two-context mean must be kept separate from the three-context summer score.

## Limits

We used the same [summer calls](../v39/) as [v41](../v41/), with seven days of unlabelled calibration for each colony. Four outputs remain active. The summer metric averages the recalls of feeding, mating protests and sleep-cluster interactions within each colony and then weights the two colonies equally. Threat display was never annotated in these tests, so every such prediction counted as an error. Sleep describes the social group during a call. Actual sleep was not measured.

Our earlier errors and knowledge of these two groups influenced the design. Every model sees the current pre-segmented clip and may use the past. Later calls and behavior labels are excluded from inference. The filtered room 9 run removed any annotated interaction with either shared bat but cannot exclude background voices. Complete removal also reduces available training data. A two-sided sign flip of the two colony changes gives p = 0.50 for J versus F. X also improved in both colonies, with the same limitation. These results do not establish population significance or superiority to an earlier paper with different groups and scoring. A future test needs independent rosters, new room layouts and a fixed choice of model before data collection.
