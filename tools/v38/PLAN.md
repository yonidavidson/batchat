# BatChat v38 evaluation plan

Internal plan written after reviewing v37, before scoring any new challenger on the 14,186 role-uncertain calls. Both collections were inspected in earlier work. This reuse and the two reciprocal chambers make all evidence retrospective. No claims of independent colony validation. Never tune a threshold to a p value.

Primary comparison uses the same role-uncertain stream and v37 D scores as v37. Each target is scored using only labels from the other chamber. All models exclude wall clock, dates, caller, listener and file IDs. Relative elapsed time and recording order are allowed. Equal timestamps cannot provide history to each other. Full-stream rank adaptation without target labels is allowed and disclosed. Target behavior labels are joined for scoring only.

Two fixed models versus D:
1. Same-label model S uses the original known-role source training labels. Geometric pool 80% v37 D and 20% masked self-supervised Transformer. For a predicted sleep class, switch to feeding only when a balanced feed/sleep MLP on MFCC, activity and trajectory summaries gives feeding probability at least 0.70.
2. Expanded source model E additionally uses annotated contexts from role-uncertain calls of the source group only. Geometric pool 25% D, 55% of the same D pipeline refitted on the matched uncertain-role source stream and 20% masked Transformer. Use the same veto with the specialist fitted on the matched source stream.

Report both, including hits, false alerts and errors between feeding and sleep. Primary statistic is mean four-class balanced accuracy over directions. Compare S and E versus D by exact two-sided sign flips over all 21 shared calendar weeks, Holm across two comparisons, family alpha 0.05. Report 14-day sensitivity and descriptive fixed-contribution bootstrap intervals as in v37. These tests depend on block sign symmetry. Generalization to new colonies cannot be inferred. Extra source labels in E mean gains cannot be attributed only to architecture. Report additional ablations descriptively. No post-test changes to either S or E.

Secondary, exploratory development. Compare the role-known v37 history and offline scores with specialists, longer windows, self-supervised Transformer controls and activity refinements. Keep posterior and earlier-only analyses separate. Do not call a full-batch procedure live. Aim for 75% BA on 16 while increasing both groups' BA with stable or lower false sleep counts. Show costs when these aims compete. Use one common recipe across directions.
