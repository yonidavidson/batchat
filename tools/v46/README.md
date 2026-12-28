# BatChat v46 · Verify the two-colony comparison

[Results and limitations](../../data/v46) · [Original study plan](PLAN.md) · [T2 implementation](boost46.py) · [Chart exporter](aggregate46.py)

Run this from the repository root with Python 3. It uses only the standard library.

```sh
python3 tools/v46/verify.py
```

The public verifier checks both source regimes, 13 model summaries in each and ten chart thresholds for T2. It recalculates accuracy, coverage, class coverage, recall and the colony-level sign-flip statistic from aggregate tables. It checks the net paired changes and consistency of the common-error counts. At the five cuts with confusion matrices, it also cross-checks the chart against those tables. Additional chart points have consistency checks only. Reconstructing paired decisions, individual weekly omissions, model agreement or fresh fits requires the private inputs.

## Reading the aggregates

[results.json](../../data/v46/results.json) uses filtered group 9. [no9/results.json](../../data/v46/no9/results.json) removes this group completely. Their shared evaluation has 760 calls from colony 1 and 1,973 from colony 2 after a week of unlabelled calibration. The two sources of summer supervision are used in opposite directions. The model for colony 1 learns from labelled colony 2 and vice versa.

For example, `models.T2["80"]["2"]` describes T2 in colony 2 at a minimum score of 0.80. It gives 1,276 hits among 1,368 answers. The rows of each matrix are true contexts and the columns are predictions, in the order feeding, mating protest, threat and sleep-cluster interaction. Threshold 0 covers all calls. Higher thresholds filter by the largest of four scores. Accuracy uses answered calls, coverage uses all calls and `all_accuracy` treats skips as misses. In the pooled record `recall_mean` uses pooled class counts, while `balanced` averages the two colony means equally.

The `routing` section compares the top decisions of 21 earlier methods with all 31 immediate methods. The original field `unanimous_wrong` refers to the 21 earlier methods. The fields ending in `before` and `after` refer to 21 and 31 respectively. For a given model, `rescues` counts calls that it got right among those missed by all 21 earlier methods.

[v46.json](../../data/v46/v46.json) holds the T2 chart. Every series follows the `cuts` array. Each entry of `acceptedClasses` gives counts answered by true context in matrix order. Divide by the counts at zero for class coverage, leaving unobserved classes undefined. The `balanced` value is null if a required class has no accepted cases in a relevant colony. The matrix and paired counts against H2 use all calls.

## Which components feed T2?

1. **R2** from v45 compares the current clip with up to 48 earlier calls. Three attention heads combine acoustic similarity and elapsed gaps. A feeding decision and a conditional protest decision split the three observed contexts.
2. **H2** from v45 adds earlier recording starts, counts of recent activity and summaries of completed segments. It combines logistic regression, boosted trees and extremely randomized trees.
3. **The v46 activity model** builds on acoustic scores, gaps, changes in activity, past segmentation and earlier acoustic evidence. It combines logistic regression (41%), extremely randomized trees (19%) and two boosted tree fits (20% each) in log space. It fits on features that precede reciprocal summer supervision. This prevents a model fitted using destination labels from feeding predictions back into training in the opposite direction.
4. **T2** combines the activity model (42%), R2 (32%) and H2 (26%) in log space on the destination side. It normalizes across feeding, protest and sleep-cluster interaction and assigns them the probability mass left after retaining the earlier C model's threat score. These percentages weight scores and do not measure the fraction of correct decisions attributable to each path.

J was the planned primary comparison. It averaged conditional log scores from T1, B1, M1, K1, H2 and R2. J2 used the second variants with H2 and R2. B tests bursts, M adapts scores using earlier history, and K fits kernels on changes in acoustic evidence and gaps. T2 had the highest observed accuracy after comparison. Names including M1 and R2 recur in different revisions. In `boost46.py` the input called R2 inside `features` is a v44 feature made before reciprocal supervision. The R2 added in `run` after fitting is the v45 sequence model.

## Optional replay with authorized private inputs

To regenerate the chart from the frozen local audit directory, use Python 3 with NumPy. Keep the input scores, labels and any individual decisions outside the public repository.

```sh
python3 tools/v46/aggregate46.py /path/to/lab46 > /tmp/batchat-v46.json
cmp /tmp/batchat-v46.json data/v46/v46.json
```

For a refit of T1 and T2, place a copy of `boost46.py` in a new private directory called `boost46` next to the archived directories `private43`, `explore44`, `history45` and `challenge45`. Run `python3 boost46/boost46.py` from their common parent with NumPy, SciPy, scikit-learn and threadpoolctl. This writes private score arrays for both source regimes. The script checks a truncated history with timestamps shifted by 90,409 seconds. Its outputs depend on prior archived scores. The public files alone support aggregate validation, and do not contain a complete pipeline for training from raw audio.
