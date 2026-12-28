# BatChat v39 · New summer colonies

Written after looking at archive metadata and before computing any new predictions. Source revision 416a9b0. No search, model selection or threshold changes on these recordings. Request and report both groups, whatever the scores.

## Eligibility and inputs

- Primary targets are summer colonies 1 and 2 of Prat et al. (2017), disjoint from both v38 training rosters (16, 17). Archive annotations for the summer lack addressee IDs. Retain both known and unknown speakers. Check the rosters, file keys and SHA-256 of decoded audio against training. Keep one copy per exact waveform. We cannot screen unknown individuals outside the recorded roster.
- Pass all valid, single-annotation target segments through the models in recording order, including those outside the benchmark. No filtering the model stream by true context. Use the same 20 ms minimum voiced window and MFCC frontend as before. Scores use only the original four contexts after seven days of unlabeled calibration measured from the first retained event in each group. All models get the same scored rows. This is a test on annotated clips, not raw continuous sound.
- No time of day, date, channel, file key or bat identity as predictors. Relative intervals are allowed. Ties are excluded from history. Check a time shift and a truncated prefix. Never pretrain or tune on a summer colony. Earlier data from these animals in other projects, if any, are excluded from the fitted models.

## Models

Recreate both source fits of v38 with the original seeds and verify predictions on the old evaluation before scoring. No saved v38 checkpoint is required. For each target, give the fits from 16 and 17 equal weight by averaging probabilities, and average each specialist score before a single threshold decision. Also report each fit separately. No cross-colony histories.

1. D is the reference activity model with expanding calibration. E is the v38 expanding model. Each fit uses the original log pool of 25% D, 55% matched uncertain-role model and 20% masked Transformer, then a feeding override at 0.70 for sleep predictions only. For both D and E, after the first seven days target reference statistics update only from strictly earlier observations. In the absence of a comparable target role split both target activity inputs use the full eligible event stream.
2. As a separate archive analysis use the selected v38 offline recipe sound_0.75_split_0.45_mean_0.2_raw, including unlabeled target ranks and later calls. Its masked acoustic encoder was trained on the original 16/17 pair, and its supervised Transformer on the source. Use the full target series for each view. Score the same post-calibration examples.
3. If cached autumn MFCCs are available, check all four labels separately in 9 and 10 using **only** the source 17 expanding fit, which has no animals in common with either. Those autumn groups appeared in earlier BatChat benchmarks. This is a secondary test with different membership and label availability.

## Metrics

- The summer metadata have no threat displays. Keep all four outputs active. Count any prediction of display on a scored trial as an error. Primary statistic is macro recall on the three represented classes, then the equal mean across the two summer colonies. Report confusion matrices, support, raw accuracy, sleep hits and false alerts per colony, including any deterioration. Use only represented classes in any subgroup. No comparisons between three-context scores and historic four-way BA.
- Primary comparison is E versus D. The offline comparison is descriptive. With only two new groups we will not claim population significance. Report the variation by colony and sensitivity to omission of a calendar block, keeping both colonies paired. All per-recording predictions stay local.
