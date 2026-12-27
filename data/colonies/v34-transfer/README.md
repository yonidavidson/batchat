# BatChat v34 · transferring to an unseen colony

**In group 16 the new three-colony model identified 1,092 of 4,259 sleep interactions.** The archived v33 encoder identified 427. Repeat comparisons using the same training data show how much of the gain comes from changing the model. Perch displays remain a problem.

## What changed in group 16?

Each row covers exactly the same 4,727 calls. Balanced accuracy (BA) is mean recall across four contexts. Sleep precision is the share of predicted sleep calls that were correct. The false positives come from 468 other calls.

| Training groups | Classifier | Sleep hits | Sleep recall | Precision | False positives | Perch hits | BA |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 17 | [Archived v33 encoder](../17_to_16.csv) | 427 | 10.03% | 95.31% | 21 | 7/25 | 38.06% |
| 17 | A · paired replay | 419 | 9.84% | 95.44% | 20 | 6/25 | 37.75% |
| 17 | R · hierarchy with temporal features | 830 | 19.49% | 96.29% | 32 | 2/25 | 41.07% |
| 17+1+2 | A · expanded training | 735 | 17.26% | 93.63% | 50 | 2/25 | 35.22% |
| 17+1+2 | R · expanded training | **1,092** | **25.64%** | 96.21% | 43 | 3/25 | **42.03%** |
| 17+1+2 | V34 · R with source calibration | 579 | 13.59% | 95.86% | 25 | 3/25 | 40.42% |

R with expanded training recovered 728 misses and lost 63 previous hits relative to the archived v33 encoder. The net gain was **665 sleep calls and 3.97 percentage points of BA**. Feeding recall fell from 73.31% to 71.38%, mating protest rose from 40.91% to 59.09%, and perch fell from 28% to 12%. One perch error costs one full point of BA. The original encoder sent 1,858 missed sleep calls to protest, 1,445 to feeding and 529 to perch.

**The paired control matters.** Holding the three training groups fixed, the change from A to R added 357 sleep hits, reduced false positives by seven and improved BA by 6.81 points. All four recalls increased. Holding R fixed and expanding its training data added 262 sleep hits and 0.95 points of BA. Single-source A and D reproduce every corresponding prediction in the [v33 sleep follow-up](../sleep/README.md). The archived 427 and the replay's 419 belong to different fits.

The expanded R model gained sleep hits for all five callers. The recordings are clustered within bats, and the same destinations have already been studied.

## Does the improvement travel?

The paired screen requires a 15-point increase in sleep recall, at most a two-point BA loss and at most a five-point loss for **each** other recall. No intervention passed all criteria on any transfer. Prior results from threshold shifting achieved higher sleep recall at the cost of other contexts. All six arms and their caller results use each fit's own A as reference. Values in CSV files are fractions. Missing classes leave four-way BA blank.

| Train → test | A BA | R BA | R sleep recall | Calibrated R BA | Calibrated R sleep recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| 17 → 16 | 37.75% | 41.07% | 19.49% | 40.09% | 6.36% |
| 16 → 17 | 37.89% | 40.29% | 69.83% | 42.58% | 49.64% |
| 17+1+2 → 16 | 35.22% | 42.03% | 25.64% | 40.42% | 13.59% |
| 16+1+2 → 17 | 39.34% | 40.32% | 61.16% | 40.65% | 46.36% |
| 16+9+10 → 17 | 37.65% | 38.10% | 74.10% | 39.08% | 69.28% |
| 17 → 9 | 20.77% | 37.28% | 22.16% | 33.95% | 3.78% |
| 17+10 → 9 | 30.34% | 38.49% | 26.29% | 38.49% | 26.29% |
| 17 → 10 | 32.11% | 31.69% | 15.09% | 31.99% | 4.04% |
| 17+9 → 10 | 32.04% | 29.50% | 17.79% | 30.11% | 21.43% |

**Exploratory follow-up.** After seeing the perch failures, we tested one additional routing rule G on the frozen scores. Preserve the first source colony's A perch predictions. For the rest, use R's binary sleep gate then choose feeding or mating protest using R's scores. This preserves every perch hit and every false perch prediction from the anchor. Relative to single-source A, G raised BA from 37.75% to **44.02%** on 17 → 16 and from 37.89% to **44.08%** on 16 → 17. Sleep hits rose from 419 to 691 and from 3,149 to 3,512 respectively. False sleep calls rose from 20 to 21 and from 270 to 284. All ten juvenile callers gained sleep hits. G still missed the sleep target. Group 10 exposes a weakness because the anchor fails to recognize any perch calls there.

## Experimental controls

- Each outer split excludes the full destination roster from training in both participant roles. Groups 16 and 17 are the two same-age cohorts. Groups 9 and 10 contain adult female callers. Some of their residents also lived in 16, so they never serve as sources for 16. Groups 1 and 2 add 1,514 summer calls. These chambers have no listener annotations and no perch labels. We rely on disjoint complete chamber rosters and retain unknown listeners as zero.
- The original 28-band front end and lag-six predictive encoder are fitted only on source recordings. Head A is balanced four-class logistic regression on learned summaries. D gates sleep using raw and learned summaries, then uses A's three remaining scores. H retrains a separate three-class classifier using only non-sleep examples. R adds 52 within-call descriptors of duration, active runs, energy changes and spectral trajectories to both heads. A uses C=1. Gate and three-way heads use C=0.001. Scalers see only their own fit data. No metadata enters the classifier.
- C and V34 add a source-calibrated offset to H and R respectively. For each of five held-out callers in the first source, we remove that bat from training in both roles and refit the encoder and heads. Pool these predictions and sweep logit offsets −3 through 3 by 0.1. Among candidates meeting all criteria, prefer maximum BA. If only the BA and non-sleep floors are feasible, prefer highest sleep recall within those floors. If none meet the floors, minimize the worst shortfall. Gcal repeats the same procedure relative to the anchor's A. All target scores are evaluated with fixed settings.
- These nine transfers reuse four destinations. They do not constitute nine independent replicates. The familiar-caller paper benchmark answers a different question. A decisive next test would lock A, R and G on a new four-context colony with disjoint residents, enough perch examples across callers and the same per-class screen.

## Reproduce and audit

[Training run 52161027435](https://github.com/yonidavidson/batchat/actions/runs/52161027435) used the [workflow](../../../.github/workflows/v34-transfer.yml) at [2c8db0f](https://github.com/yonidavidson/batchat/commit/2c8db0fbf0363022dd3b4ddb2aa439205ff16452). To regenerate local prediction tables from the seven short-lived workflow artifacts, download the seven v34-fit archives and unzip them into transfer-results/. Alternatively, rebuild the 27 feature directories from verified CC0 archives with the [sleep workflow](../../../.github/workflows/sleep-transfer.yml) and [extra volumes](../../../.github/workflows/summer-features.yml). Use Python 3.12 and the pinned CPU packages in the training workflow. From the repository root with raw/files101–106 and raw/files201–221 prepared, run the training loop if needed.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python tools/colonies/v34_transfer_test.py
for fit in 17 16 17-1-2 16-1-2 16-9-10 17-10 17-9
do
  python tools/colonies/v34_transfer.py "$fit"
done
```

The following checks use the standard library. They verify manifests, reconstruct logit decisions and all source thresholds, check every confusion matrix, run the exploratory routing rule, and independently recount the exported local predictions.

```bash
python tools/colonies/v34_transfer_verify.py transfer-results audit
python tools/colonies/v34_transfer_guard.py transfer-results audit/guard
python tools/colonies/v34_transfer_audit.py audit
```

Detailed tables are generated locally under audit/. Exact score files may differ across CPU builds. Recheck paired changes within any new fit.
