# BatChat v41 · Can small networks recover feeding interactions?

Fixed before computing **new** summer scores. This is a retrospective follow-up to v40. The two summer groups and their aggregate results are already known. We have inspected source data and unlabeled calibration features, including the channel counts and predictions during warm-up. This is not a fresh validation sample. Training for the band trees and short convolutional model has already run without target answers.

## Evaluation

Reuse the exact v40 C10 comparison on all 2,733 scored calls, with seven days of unlabeled calibration excluded in each group. Score four active outputs. Average recall over the three observed contexts within each colony, then give the colonies equal weight. Threat predictions count as errors. Aim for 60% and report both groups, pooled feeding hits, errors into sleep, sleep hits and false alarms, protest recall, total correct, all arms and paired week deletions. No search for a significant p-value. Compare the automatic systems separately from the additional sensors. Publish failures too.

All methods use current audio and/or strictly earlier history after calibration, never the hour, calendar, recipient, caller, target behavior labels or future calls. Separate the recording-channel experiments below. Source 9 excludes every event with either annotated participant in 101–120 before computing histories. Two bats originally in that room also lived in a target group. This filter cannot establish that no background voices were shared. Check for duplicate files and decoded audio.

## Fixed arms

* C10 is the unmodified v40 reference.
* N averages logits from two small convolutional networks operating over bins **within** each call, with a parallel summary and history path. T is boosted trees on complementary spectral and history features. Both train on known-role interactions from 9 (filtered), 10, 16 and 17.
* Q is a two-seed small neural sequence classifier using **across-call** history in the complete filtered adult 9 and 10 streams, with supervision only for the four contexts. Fit without access to summer outcomes.
* R fits each adult stream separately using wide and local v40 features. Average the scores of balanced logistic regression and shrinkage 0.55 LDA in both views. Subtract half of each earlier mean score and average the two source probability vectors.
* F is the primary channel-free comparison. Use a geometric pool with weights C10 2, N 2, Q 2, R 2 and T 1, then multiply feeding by 1.6 and display by 0.75 before normalizing. This is an explicit feeding preference motivated by v40 errors. Also report the unadjusted pool U.
* Two secondary tests use recording-channel metadata. Assign the more feeding-associated channel by the higher mean N feeding probability **only within the first week**. The source groups have a large channel contrast, and we make no claim about the physical placement in the target rooms. M adds +3.5 to the U feeding logit on that channel and −2.5 on the other. All other logits are unchanged. D is a student using channel only during calibration. Fit a balanced logistic channel classifier (C = 0.01) on first-week acoustic ranks and activity, then add its clipped decision score (±3) to the F feeding logit. No channel is read at inference for D.

Check alignment, normalized probabilities, invariance to constant time shifts and truncation. Freeze predictions before joining labels. Compare arms descriptively with no post-score changes to thresholds, weights or class lists.
