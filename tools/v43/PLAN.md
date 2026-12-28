# BatChat v43 · A longer memory and an adaptive mixer

Plan before scoring the new predictions. The v42 labels, aggregate errors and earlier work on the same groups informed the hypotheses. This is a retrospective comparison. No repeated testing until significance.

**Primary question.** Does H exceed X on the equal average of two summer colony scores? Each is mean recall of feeding, mating protest and sleep-cluster interactions. Keep all four outputs, including threat. The stretch target is 80%. Report colony 2 separately and check for losses in colony 1. Also report paired changes, sleep false positives, weekly sensitivity and the stricter variant excluding all of room 9. Keep the separate group 8 check on feeding and sleep with the single protest scored separately. No tuning from its answers.

Use the same data and warm-up as X. Training uses groups 16, 17, 10 and filtered 9. The stricter run omits 9 from base fits, attention and the router. No time of day, date, named animal or recording channel as features, even during calibration. Elapsed gaps and activity summaries are allowed and may exploit feeding schedules. No labels from targets for adaptation. Exclude tied timestamps from earlier history.

## Comparisons

* X reproduces v42 on the same recordings. Require exact agreement in decisions with the archived reference.
* A is a two-seed Transformer. It queries up to 48 earlier calls and can also see longer activity summaries.
* G changes the five fixed weights with a confidence-based network. Learn on disjoint source-group transfers using one-group proxies of the five paths. Mix 60% learned with 40% fixed weights. Keep the context corrections of X.
* S adds a self-supervised feeding score to X. Learn from past spectra by favoring agreement within 20 minutes and discouraging joint positive assignments 7–14 hours apart. Use previous classifier evidence to orient it. Update every 256 events.
* B applies both changes G and S. H adds a modest Transformer contribution to B, replacing 15% of the original five-path log evidence with A.
* Diagnostic D checks whether past feeding-like acoustics 7–14 hours earlier help beyond call counts. Compare D added to X and to H (HD). Feeding interactions are rare in that interval before other feeding interactions in training groups 9 and 10.

Freeze implementation before reading target scores. Check time shifts and truncation. Publish all comparisons, including failures. Paired estimates are descriptive for these streams. Two previously studied colonies cannot establish significance of generalization to new colonies. Group 16 is a training source here.
