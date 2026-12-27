# Model selection notes

This is a secondary analysis of groups 16 and 17. Earlier versions and the initial band and clock grid have already been seen. Results on those two groups are exploratory.

The five-view classifier with within-colony rank normalization and a circular time-of-day term is the current choice. We compare each method as a single rule in both directions. To qualify for the highlighted claim we require at least 15 percentage points more sleep recall, at most two points less balanced accuracy, and at most five points less recall for each other class, relative to the archived v33 encoder on both tests. Maximize mean balanced accuracy across the two directions, giving each colony equal weight. A separate frozen v34 diagnostic uses its own replay as an additional reference.

Before seeing the seven-view results, lock the following robustness tests. Compare the same rank/time rule with two additional MFCC views, a different acoustic representation. Report all screened scores. Test the five-view finalist separately on the reciprocal adult pair without changing its settings. Assess a first-week-only rank calibration and a six-hour artificial phase shift to reveal dependence on the observation schedule. Do not use these diagnostic results to tune the model. A new colony in another laboratory is needed for confirmation.
