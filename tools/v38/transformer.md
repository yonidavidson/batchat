# A 64-event Transformer decoder

We tested the matched MFCC archive used in the [v37 role comparison](../../data/v37/README.md). Both role partitions contribute to one event stream in each group. For group 16 we train on the role-known 7,369 labels of 17. For 17 we train on the role-known 4,727 labels of 16. No role-uncertain label enters the learner. The output consists of `ids` plus three N by 4 arrays of scores normalized with softmax in context order 3, 9, 10, 12. Scores are averaged over fixed seeds 3801 and 3802. They are class-balanced scores, so the values do not estimate the natural frequencies.

1. `source` fits all normalization and projections on the source chamber. It uses only the current call and earlier events at inference. No pretraining.
2. `supervised` uses exactly the same supervised network as `source`. We change the inference transformation to rank and standardize the target archive using its own unlabeled distribution. This is batch adaptation.
3. `ssl` applies the same batch adaptation as `supervised`, adding eight epochs of unlabeled denoising pretraining on all 26,282 calls before supervised training. This includes all 14,186 role-uncertain recordings. Thus it is a transductive comparison within an existing archive.

The decoder reads a query derived from current acoustics and time differences. Each of two decoder blocks has four cross-attention heads over up to 64 strictly earlier chamber events, an attention bias learned from relative lag and log gap, a residual connection and a feedforward layer. The 32-dimensional decoder uses both order and relative timing. No date, hour of day, role sign, individual or file ID enters the model as a predictor. The acoustic embedding concatenates eight source persistence directions, twelve principal components, twelve spectral or motion summaries, and ten rhythm features. The 26 relative-time features include counts in intervals up to 12 hours and summaries of activity after silence.

During masked pretraining the model must reconstruct missing current acoustic features. We mask all features on a quarter of queries in expectation. For the remainder each feature is hidden with probability 0.55. The loss is smooth L1 restricted to missing entries. Supervised training minimizes inverse-frequency-weighted cross entropy with label smoothing for 12 fixed epochs. We use AdamW and fixed seeds. There is no tuning or early stopping on target labels.

Run after generating `audit37/cohort.npz` as in v37 with Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and PyTorch 2.8.0 CPU.

```sh
python tools/v38/long38.py --input audit37/cohort.npz --out bench38/transform
python tools/v38/check_long38.py --input audit37/cohort.npz --out bench38/transform
```

The audit verifies that all temporal indices are strict predecessors, checks that truncating a target prefix leaves the source-only inputs and decoder scores unchanged for a fixed network, aligns IDs, and reports only the role-known matrices. The time transformation also checks invariance to adding 17,291 seconds to all timestamps. The rank-adapted and pretrained scores use unlabeled information from the whole batch even though their explicit attention windows exclude future and tied events.
