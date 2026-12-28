# BatChat v43 · Which calls matter?

[Explore the results](https://yonidavidson.github.io/batchat/?v=43#transfer43) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=43#winner43) · [Captioned film](https://yonidavidson.github.io/batchat/?v=43#v43-cinema) · [Code and replication](../../tools/v43)

**The best follow-up reached 81.31% mean recall on the two summer colonies, up from 72.93% for v42.** Model P corrected 317 mistakes while making 39 new ones. Its 2,212 correct decisions out of 2,733 give **80.94% raw accuracy**. The largest gain was in feeding. All three measured contexts improved in colony 2, and the mean there rose from 62.06% to 73.78%. In colony 1 the mean improved, but P recognized seven fewer mating protests.

The original question was whether a longer memory, acoustic self-supervision and a learned mixer together could improve on v42. The primary combination H reached 78.67%. HD added an earlier feeding pattern and reached 80.04%. We then tested three simpler combinations. **P keeps the previous five experts, including the short recurrent network. It omits the new Transformer and the new mixer.** These colonies had already shaped the design. The results warrant a new test.

## Every comparison

[Plan](https://github.com/yonidavidson/batchat/blob/c8210bb53d15ff378a38cf972255f7a49bc654a2/tools/v43/PLAN.md) · [Frozen predictors](https://github.com/yonidavidson/batchat/tree/8b2e6a0de04117468a0a54476e0fe0ab4dcc425d/tools/v43) · [Replay discrepancy](https://github.com/yonidavidson/batchat/blob/70436d6ae111e6f506c97772f74da7fa77c97d3b/tools/v43/REPLAY.md) · [Follow-up](https://github.com/yonidavidson/batchat/blob/b10f241ccc7bd57a1c75d621424a297093d9fc2f/tools/v43/FOLLOWUP.md) · [Matrices](results.json) · [Excluding group 9](no9/results.json)

| Model | Colony 1 | Colony 2 | Summer mean | Mean without 9 | Feeding / 928 | Protest / 427 | Sleep / 1,378 | False sleep | Group 8¹ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| X · v42 archive | 83.80% | 62.06% | 72.93% | 66.92% | 599 | 263 | 1072 | 240 | 78.20% |
| XR · v42 refit | 84.27% | 61.58% | 72.93% | 67.54% | 571 | 269 | 1088 | 256 | 79.08% |
| A · Transformer | 70.35% | 39.01% | 54.68% | 48.06% | 368 | 177 | 866 | 479 | 79.51% |
| G · Learned mixer | 85.76% | 61.74% | 73.75% | 68.34% | 627 | 272 | 1017 | 197 | 70.88% |
| S · Self-supervision | 89.00% | 70.73% | 79.86% | 74.70% | 784 | 262 | 1129 | 160 | 73.88% |
| B · G plus S | 88.59% | 69.31% | 78.95% | 74.67% | 799 | 260 | 1068 | 129 | 66.15% |
| H · Primary, B plus attention | 88.88% | 68.45% | 78.67% | 74.49% | 800 | 247 | 1087 | 145 | 70.52% |
| D · Earlier feeding scores | 86.48% | 65.33% | 75.90% | 69.33% | 612 | 292 | 1099 | 229 | 77.43% |
| HD · H plus D | 87.98% | 72.10% | 80.04% | 76.03% | 798 | 278 | 1098 | 155 | 73.24% |
| SD · Follow-up, S plus D | 88.84% | 73.20% | 81.02% | 75.72% | 786 | 284 | 1137 | 160 | 75.07% |
| **P · Follow-up, guarded SD** | 88.84% | 73.78% | 81.31% | 75.72% | 788 | 289 | 1135 | 154 | 77.43% |
| U · Follow-up, stronger correction | 87.80% | 74.51% | 81.15% | 75.94% | 816 | 280 | 1133 | 142 | 77.43% |

¹ Group 8 is a separate one-microphone check with a different two-context metric. The fourth numeric column shows only the summer mean after dropping all of group 9. The other columns use filtered training. P wins on the specified summer mean. U makes the most correct summer predictions (2,229) and leads in colony 2. HD leads when group 9 is excluded.

**Replay check.** We required an exact reproduction of X. That check failed before new scores were computed. The N and T experts gave different decisions after refitting with the documented versions and seeds. The cause remains unresolved. X and XR differed on 83 summer calls, although both averages rounded to 72.93%. They differed on 56 calls under full exclusion. We kept both references. P corrected 320 XR errors and introduced 36. Compared with the original X, the improvement in mean recall was 8.38 points. Leaving each of 13 weeks out of scoring in turn gave improvements of 6.96 to 9.31 points. History and fitted parameters were unchanged.

## What changed inside the model?

1. **Listen to individual calls and their context.** Five existing paths combine spectral measurements, convolution, a recurrent network over 12 previous calls, boosted trees and adult-group classifiers. Their original geometric pooling and earlier context corrections give XR. All four logits remain available. X and XR use elapsed intervals, including call rates in the last two hours and 7–14 hours earlier.
2. **Learn from the new room.** Every 256 calls, S fits logistic heads on earlier spectra. Each head rewards similar responses among up to four neighbors within 20 minutes. It discourages two strong responses 7–14 hours apart. Different target prevalences guard against uniform predictions. Earlier feeding-versus-sleep evidence from the five models anchors the direction. The three views use smoothed spectral envelopes, frequency-band details including quieter frames, and their combination with cepstral coefficients. No behavioral labels from the target enter the fits. Sound can carry signatures of the recorder and room.
3. **Ask which earlier calls sounded like feeding.** D measures the smoothed fraction of feeding-like scores among calls 7–14 hours earlier. A high relative fraction lowers the current feeding score. This differs from simply counting calls. The lag window can reflect feeding routines even with no hour of day.
4. **Scale the correction.** P adds D to XR. After 64 post-calibration events, P increases the influence of S from zero to full strength as the earlier correlation of S's change with XR's feeding-versus-sleep log odds rises from zero to 0.20. Only feeding logits change directly. On average P used 98.22%, 80.49% and 0% of S's correction in groups 1, 2 and 8. These values change in the stricter fit. Relative to adding S and D unconditionally, the guard gained 0.29 points. U scales the guarded contribution by 1.5.

The [attention experiment](attention.json) uses two 52,292-parameter fits. A current query attends to 48 earlier calls through two layers with four heads each. Longer activity summaries are available. In colony 2 the most recent 12 calls account for 35.44% of the average attention. Attention weights alone cannot establish predictive value. A reached just 39.01% in that colony.

The [mixer](router.json) learns from 13,831 labelled source predictions made by single-group models on other groups. Two 1,765-parameter networks use confidence and disagreement to allocate 60% of the weight. The rest follows the existing proportions. G swaps the five-model weights, retaining XR's context corrections. H replaces 15% of the mixed log evidence in B with A. Neither new network was needed for the highest summer mean.

## What does the gain mean?

The summer comparison uses 760 calls from colony 1 and 1,973 from colony 2. Within each colony we average recall of feeding, mating protest and sleep-cluster interactions, then give the colonies equal weight. Threat predictions count as mistakes because no threat was labelled in these evaluation sets. Sleep denotes social context, not measured physiological sleep. In colony 2, P recovered 413 of 535 feeding interactions, 208 of 325 protests and 892 of 1,113 sleep interactions. X recovered 309, 175 and 830 respectively.

Each stream starts with a week of unlabelled calibration. After that, prediction uses the present pre-segmented clip and strictly earlier history. The test does not measure detection in continuous audio. Prefix checks included a shift of 17,291 seconds. No absolute clock, animal identity or microphone ID was used as an input, including during calibration. Groups 10, 16 and 17 supplied training data. So did group 9 after removing events with identified summer residents, although background voices could remain. The stricter fit omits this entire group. The original group 16 failure was a different held-out test. These numbers cannot be used to claim a new group 16 score.

In [group 8](../v42/#one-microphone-in-group-8), P identified 55 of 65 feeding interactions and 85 of 121 sleep interactions. X found 56 and 85. Both missed the one protest. The feeding/sleep mean slipped from 78.20% to 77.43%. Two of four identified residents had appeared in the earlier group 1 evaluation. Results from this group helped motivate the follow-up, so it cannot serve as an independent confirmation.

Both summer colonies improved, giving a two-sided colony-level sign-flip p of 0.50. The comparison is exploratory, with repeated use of the same archive and several variants. No claim of statistical significance across colonies or superiority over a paper using a different protocol follows. A prospective study should freeze P and X, hold out independent rosters and compare several room layouts and feeding schedules with the same annotation rules.
