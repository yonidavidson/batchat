# BatChat v41 · Recognizing feeding calls

[Explore the results](https://yonidavidson.github.io/batchat/?v=41#transfer41) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=41#transfer41) · [Film with captions](https://yonidavidson.github.io/batchat/?v=41#v41-cinema) · [Plan before scoring](https://github.com/yonidavidson/batchat/blob/5ec07eb5853ee1f78484cc3340936c557591bb8b/tools/v41/PLAN.md) · [Reproduce](../../tools/v41)

**The combined model F recognized 477 of 928 feeding calls, up from 230.** Its mean recall rose from 55.34% to 67.44% without time of day or recording-channel data. This gain held in both colonies. The complete exclusion of a source room with two shared residents reduced the score to **60.65%**. That is the most conservative estimate here for transfer across disjoint rosters. Both estimates come from the same previously studied summer groups.

## What changed?

One small network follows changes in the spectrum within a call. The other follows the 12 preceding calls and the intervals between them. We combined their scores with the v40 reference, two linear classifiers fitted per adult source and a tree model. We pooled log probabilities, gave feeding more weight and reduced the weight on threat display while keeping all four possibilities active. The choice of class weights was informed by the older experiment. We fixed the [comparison](../../tools/v41/PLAN.md) and [prediction code](https://github.com/yonidavidson/batchat/tree/6fca06948cca24c7e9ccb9e15562d242f159e218/tools/v41) before computing new scores. A scorer path was corrected to read the existing v40 input IDs.

| Model | Colony 1 | Colony 2 | Mean recall | Correct | Feeding hits | Protest hits | Sleep hits | False sleep |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| C10 · v40 | 61.82% | 48.86% | 55.34% | 1,405 | 230 | 268 | 907 | 443 |
| N · Within-call network | 59.79% | 55.37% | 57.58% | 1,530 | 431 | 254 | 845 | 371 |
| Q · Sequence network | 65.98% | 39.36% | 52.67% | 1,389 | 283 | 187 | 919 | 168 |
| R · Adult linear models | 72.16% | 44.88% | 58.52% | 1,460 | 391 | 248 | 821 | 127 |
| T · Trees | 53.54% | 46.72% | 50.13% | 1,461 | 124 | 204 | 1,133 | 944 |
| U · Combined | 73.20% | 57.44% | 65.32% | 1,726 | 358 | 287 | 1,081 | 303 |
| **F · Feeding preference** | 77.80% | 57.08% | 67.44% | 1,778 | 477 | 258 | 1,043 | 301 |
| D · Channel during calibration | 83.93% | 68.33% | 76.13% | 1,996 | 708 | 281 | 1,007 | 201 |
| M · Channel on every call | 87.10% | 79.54% | 83.32% | 2,306 | 837 | 301 | 1,168 | 146 |

The score gives equal weight to each of three observed contexts in each colony, then to both colonies. Counts pool all scored calls. There were 928 feeding interactions, 427 mating protests and 1,378 interactions in a sleep cluster. A sleep-cluster annotation identifies the social setting. It does not tell us whether the animal was asleep. No threat displays were labelled here. Any prediction of that fourth class counted as an error.

- **Paired calls.** F corrected 487 errors and introduced 114. It retained 1,291 previously correct decisions. The raw fraction correct rose from 51.41% to 65.06%. Feeding recall rose from 24.78% to 51.40%. Feeding calls mistaken for sleep fell from 333 to 208. The model recognized 136 more sleep interactions and made 142 fewer false sleep predictions. It missed 10 more protests than C10.
- **Trade-off.** U already reached 65.32%. Favoring feeding recovered 119 additional feeding interactions at the cost of 29 protests and 38 sleep interactions compared with U. Colony 2 benefited less from F than colony 1. Its feeding-to-sleep mistakes fell from 159 to 149, compared with 174 to 59 in colony 1.
- **Network contribution.** In a follow-up check, removing N scored 65.11%, removing Q scored 66.82% and removing both scored 64.22%. Keeping the networks added 3.23 points to that last comparison before rounding. The individual networks scored 57.58% and 52.67%. The overall gain of 12.10 points also reflects the changes in training data, other models and decision weights.

## What did the microphone tell us?

We observed a strong association between channel and feeding in the training rooms. For each summer group, we chose the channel with the higher mean N feeding score during the unlabelled calibration week. D learned to estimate that channel from acoustics and earlier activity. M received the actual channel for every clip. They reached 76.13% and 83.32% respectively. M identified 837 of 928 feeding interactions and made 42 feeding-to-sleep mistakes. These results are specific to the recording setup.

In colony 2, all 489 scored calls on the selected channel were labelled feeding. In colony 1, 372 of 431 were. After calibration, simply predicting feeding on that channel and sleep elsewhere scored 62.64%, with zero correct protests. Reversing the channel assignment in M dropped it to 27.65%. We did not verify the physical microphone locations. **We recommend F when transferring to an unfamiliar setup.**

## Could the animals have been heard before?

The summer streams come from the [Prat et al. archive](https://doi.org/10.6084/m9.figshare.c.3666502). Groups 1 and 2 were withheld from fitting. Group 9 once housed two animals also present in summer group 2. We excluded all 1,439 interactions with a matching participant in either role, even from the prior history. We also checked recording IDs and decoded audio hashes. Among the remaining 3,326 group 9 clips, 1,565 had a relevant context. Together with group 10, this provided 3,141 labels within 8,520 recordings for Q and R. N and T used 14,389 known-role clips from groups 9, 10, 16 and 17.

Filtering annotated participants cannot rule out a background voice. We repeated the entire comparison **after dropping room 9**, keeping all settings fixed. This additional check also removes useful recordings, so a decline cannot by itself identify leakage.

| Fully disjoint rosters | Colony 1 | Colony 2 | Mean recall | Feeding hits | Sleep hits |
|---|---:|---:|---:|---:|---:|
| C10 | 61.82% | 48.86% | 55.34% | 230 | 907 |
| F | 66.72% | 54.58% | **60.65%** | 331 | 1,070 |
| D | 51.13% | 62.96% | 57.04% | 386 | 985 |
| M | 40.96% | 74.49% | 57.72% | 434 | 1,110 |

With room 9 removed, the calibration rule picked channel 11 instead of channel 4 in colony 1. In colony 2 it still picked channel 9 by a narrow margin. The [first-week scores](channel.json) illustrate why the higher channel-assisted result is fragile.

## What the evidence supports

We kept the [v39 evaluation population](../v39/) and the [v40 reference](../v40/) unchanged. Of 11,541 eligible clips, 620 form the first seven days of calibration, 8,188 later calls are outside the four contexts and 2,733 later calls were scored. Inputs use pre-segmented clips. After calibration we use current sound and strictly earlier history, with elapsed intervals and no calendar or hour. The system has no access to the correct summer behavior during fitting or inference. One week of unlabelled target data is required.

Omitting each of 13 shared weeks from scoring left F ahead by 11.21–13.54 points. With room 9 removed the range was 4.40–6.59 points. Neither check retrains the model or removes that history. The two summer groups have been studied before. Treating colonies as the units of comparison gives only four possible sign assignments and an illustrative two-sided exact sign-flip p-value of 0.50 for F versus C10. The observed gain does not establish statistical significance across colonies. Calls from a shared group and week cannot be counted as independent replications. The earlier group 16 benchmark used four observed classes and a different split, so the scores do not support a head-to-head claim against that study.

The next test would freeze F trained on 10, 16 and 17 before collecting fresh colonies. Use independent rosters and multiple recording layouts, log microphone placement separately, retain every output, and report each colony's paired change. Select the number of colonies in advance using a prospective power analysis. Reserve the channel-based models for a separate equipment study.

[All matrices](results.json) · [Weeks](weeks.json) · [Follow-up controls](diagnostics.json) · [All results without room 9](no9/results.json) · [Weeks without room 9](no9/weeks.json)
