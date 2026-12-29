# BatChat for researchers

[Research brief](https://yonidavidson.github.io/batchat/research/) · [Review local WAV files](https://yonidavidson.github.io/batchat/research/review.html) · [Matched four-context study](../../data/v34) · [Two-colony T2 study](../../data/v46)

## Choose a question

| Question | Starting point | What runs locally |
|---|---|---|
| Where does the existing audio classifier disagree with my observations? | [Open the reviewer](../../dist/research/review.html) in a browser | A frozen two-way audio model, spectrogram, blind labels and CSV exports |
| Do earlier calls improve recognition in another colony? | [Sequence experiment](SEQUENCE.md) | Fit two matched classifiers on the same WAVs with and without up to 48 earlier calls |
| Can a direct weight edit improve a trained network without more examples? | [Neural experiment](NEURAL.md) | Train a small three-head attention network on WAVs and compare five variants on the same held-out colony |
| Can I check the published numbers? | [v47 aggregate tables](../../data/v47/summary.json) | Python standard-library verification of both source regimes |

The reviewer runs without installation. Choose **Try eight examples** or select your files. Record your observations before revealing predictions. The browser model distinguishes feeding from a sleep-cluster interaction. It records other labels separately. Export the summary to share counts. Keep the filename key and individual decisions at the recording site.

The downloadable WAV experiments train local models. The v46 T2 result requires precomputed acoustic model outputs, prior activity, segmented calls and a week of unlabeled calibration. The public WAV tools cannot reproduce that score from an isolated recording. The original research pipeline uses Python, PyTorch and scikit-learn. These small CPU experiments use NumPy, SciPy and scikit-learn. The browser uses JavaScript. The Rust WebAssembly core handles separate sound demonstrations.

## Quick start

From the repository root with Python 3.12, run the checks below. The first two checks need no additional packages.

```sh
python3 tools/v46/verify.py
python3 tools/research/verify.py
python3 -m pip install -r tools/research/requirements.txt
python3 tools/research/sequence.py demo
python3 tools/research/test_sequence.py
python3 tools/research/network.py
python3 tools/research/test_neural.py
```

The demo assigns artificial times and groups to public clips to illustrate the workflow. Its percentages cannot measure performance in new colonies. To run your own study, make a [CSV manifest](SEQUENCE.md) with columns `id,wav,colony,seconds,label`. Supply full-speed 16-bit PCM WAVs with one completed interaction per file and elapsed seconds on each colony's timeline. A blank label supplies history only. Use the same holdout for both tools if the eligible contexts match.

```sh
python3 tools/research/sequence.py run calls.csv --holdout B --out results
python3 tools/research/neural.py calls.csv --holdout B --out neural-results
```

The first command accepts feeding, mating protest, perch display and sleep-cluster interaction. The neural experiment covers feeding, mating protest and sleep-cluster interaction. It rejects labeled perch displays. Define eligibility before measuring performance. Each command writes a summary and a private per-call CSV. Rebuild the browser reviewer with `python3 tools/research/build_review.py`. Add `--check` to verify the embedded model and audio without modifying the file.

## What would make the evidence stronger?

A call can be informative on its own. Past calls and their spacing can also reveal the routine of a colony. Compare the same eligible calls under both conditions. Exclude timestamps, microphones, bat IDs and prior labels from model inputs. A sequence can still reflect a feeding schedule. Changes across schedules, sites and equipment matter.

- **Training hypothesis.** Additional video-labeled examples from several colonies may help distinguish mating protests from disputes in sleeping clusters. Adding examples of the same individuals on the same schedule may help less. Test this with a learning curve at fixed validation conditions.
- **Independent test.** Set aside at least one separate colony before development. Agree on labels, sampling, exclusions, metrics and how to treat uncertain clips. Keep shared individuals, repeated interactions and duplicates on one side of the split. Lock the protocol and predictions before unblinding. Use more independent colonies to estimate transfer uncertainty.
- **Local evaluation.** The example programs read labeled manifests for retrospective evaluation and never use holdout answers to fit. For a blinded collaboration, have a separate custodian retain the answers, archive the code and model versions, and release scores only after predictions are fixed. The tools alone cannot enforce blinding. Report class counts, confusion matrices, per-class recall, coverage and accuracy by colony. Include misses in the denominator of any all-call claim.

## Weight editing

The [MIT CSAIL research note](https://rikiyat.github.io/blog/weight-space-programming/) motivated a specific question. Can we change a small network's weights directly, using no new examples, and outperform either the same frozen network or a fresh fit?

We trained a new 3,854-parameter network on existing scores from earlier acoustic models, with the opposite summer colony as the sole source of summer labels for each fit. Its three heads use up to 48 previous calls. The first week supplies unlabeled calibration. The experiment uses the same two development colonies as v46. We lacked the original R2 feature tensors and checkpoint. This model uses different inputs from the WAV experiment above. Both use [the same network and edit function](network.py).

The correction removes 75% of the projection of the protest-versus-sleep contrast onto the feeding direction. It changes 64 output weights, keeps the feeding column and all biases fixed and takes no gradient steps. Five fits with seeds 4701–4705 were frozen after 20 epochs. We averaged their logits. A further five epochs tested continued training. Seeds 4801–4805 tested new starts. A fourth threat score from the original pipeline remained eligible in the archived experiment.

| Archived experiment | Correct out of 2,733 | Accuracy | Training group 9 excluded |
|---|---:|---:|---:|
| Frozen network | 2,320 | 84.89% | 80.61% |
| Direct edit | 2,319 | 84.85% | 80.72% |
| Five additional epochs | 2,314 | 84.67% | 80.35% |
| Fresh starts | 2,332 | 85.33% | 81.78% |

The edit fixed 7 errors and introduced 8. Its changes across individual seeds were −6, −5, +7, +2 and −1. Among 64 random edits of the same magnitude, 49 matched or exceeded the edited ensemble. This is a sensitivity check, with no claim of independent replication. The experiment gives no reason to deploy this edit. A fresh fit can also vary by chance.

### Separate changes to T2 and recent history

T2 classified 2,383 calls correctly (87.19%). Increasing R2’s weight for protest versus sleep from 32% to 52%, taking ten percentage points from each activity model, yielded 2,384. That gain reversed to a loss of 16 when group 9 was excluded. These are mixture coefficients, distinct from the neural parameters above.

The primary history adjustment, Local, used earlier scores over 90 and 1,200 seconds. It scored 2,389 (87.41%). The best secondary candidate, EpisodeLocal, combined that adjustment with a new activity model and scored 2,390 (87.45%). It gained 13 hits in colony 2 and lost 6 in colony 1. Mean recall fell from 86.42% to 86.23%. With group 9 excluded, Local tied T2 and EpisodeLocal lost 8 calls. Both main accuracy changes had p = 1.00 under two-sided colony sign flips with just two groups. T2 remains the displayed reference.

In the [tables](../../data/v47/summary.json), target filters known shared participants from group 9 and no9 removes the group. Rows are observed contexts and columns are predictions. The matrices are ordered by colony. Balanced scores weight the three observed contexts equally within each colony, then average both colonies equally. Clip includes complete file statistics and is a retrospective diagnostic. Verification recounts matrices and net changes. Verifying the paired decisions or repeating the full archived fits requires private inputs.

## How the original paper compares

[Prat, Taub and Yovel (2016), Fig. 3A](https://doi.org/10.1038/srep39419) reported 61% balanced accuracy on 5,255 interactions. On a different sample of 2,130 calls, the [matched v34 test](../../data/v34) scored 82.66% for fusion versus 63.21% for our reconstruction of their method. The gain fell to 1.64 and 2.41 points between adult groups. The later two-colony accuracy scores answer a different question.
