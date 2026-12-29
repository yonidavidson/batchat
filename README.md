# BatChat · Recognizing social context from Egyptian fruit bat calls

[Results](https://yonidavidson.github.io/batchat/#transfer46) · [עברית](https://yonidavidson.github.io/batchat/?lang=he#home) · [Watch the film](https://yonidavidson.github.io/batchat/?lang=en&v=46en#v46-cinema) · [For researchers](https://yonidavidson.github.io/batchat/research/) · [Review WAV files locally](https://yonidavidson.github.io/batchat/research/review.html)

**Can earlier calls help identify the setting of a new call?** BatChat v46 correctly classified 2,383 of 2,733 calls (87.19%) across two summer colonies. Accuracy differed sharply between colonies, at 95.53% and 83.98%. The labels describe observed interactions. They cannot establish what a bat intended to communicate.

[![BatChat v46 film · One model, two colonies](dist/assets/batchat-v46-poster.jpg)](https://yonidavidson.github.io/batchat/?lang=en&v=46en#v46-cinema)

The [66-second film](dist/batchat-v46.mp4) has English narration and diagrams. The player starts with [Hebrew subtitles](dist/batchat-v46.he.vtt) and offers [English captions](dist/batchat-v46.en.vtt). The [shareable MP4](dist/batchat-v46-en-he.mp4) embeds the Hebrew translation in the picture. The [rendering script](tools/v46/render46.py) produces both versions.

## The v46 study

[Inside T2](https://yonidavidson.github.io/batchat/#inside46) · [Compare models](https://yonidavidson.github.io/batchat/#compare46) · [Aggregate results](data/v46) · [Methods and verification](tools/v46)

We trained the transfer layer on labeled calls from one summer colony and tested on the other, then reversed their roles. Each colony supplied a week of unlabeled calibration. T2 combines an attention network that examines up to 48 earlier calls with two models of recent activity. It excludes time of day, microphone ID and bat identity. Gaps between calls can still reflect feeding schedules.

| Minimum model score | Answered | Correct | Accuracy on answers |
|---|---:|---:|---:|
| All calls | 2,733 (100%) | 2,383 | 87.19% |
| 0.80 | 2,021 (73.95%) | 1,921 | 95.05% |

At 0.80, the model skipped 712 calls and answered only 58.31% of mating protests. The [threshold control](https://yonidavidson.github.io/batchat/#transfer46) shows coverage by context, colony and training set.

T2 led ten new variants on accuracy. It corrected 37 of H2’s mistakes and introduced 33 errors. This gain was statistically inconclusive (two-sided colony sign-flip test, p = 1.00). R2 led on mean recall at 87.68%. That metric weights each of the three observed contexts equally within each colony, then averages the colonies. Both colonies influenced model development.

## For researchers

[Research brief and confusion matrices](https://yonidavidson.github.io/batchat/research/) · [Proposed independent test](https://yonidavidson.github.io/batchat/#research46) · [Python tools](tools/research)

- [Review calls locally](https://yonidavidson.github.io/batchat/research/review.html). Record observations before revealing predictions from a separate two-way classifier for feeding and sleep-cluster interactions. Audio stays in the browser.
- [Test whether history helps](tools/research/SEQUENCE.md). Compare the same held-out calls with and without up to 48 earlier calls. This experiment uses fixed attention weights and logistic regression.
- [Test a direct weight edit](tools/research/NEURAL.md). Fit a small attention network on local recordings and compare edited, frozen and retrained models.

The local tools use different models from T2. For training, we seek diverse recordings with behavior labels from synchronized video. Reserve a separate colony before development, keep its labels hidden until predictions are locked and share only aggregate results. Recordings can stay at the collection site.

### Exploratory v47 follow-up

On the same 2,733 calls, the primary history adjustment reached 87.41%. The strongest secondary candidate reached 87.45%, seven more correct calls than T2. It lost that advantage when we excluded training group 9. In a separate neural network, directly editing 64 output weights corrected seven errors and introduced eight. [Methods and controls](tools/research#weight-editing) · [Summary tables](data/v47/summary.json)

## Comparison with the original study

[Prat, Taub and Yovel (2016), Figure 3A](https://doi.org/10.1038/srep39419) reported 61% balanced accuracy for four contexts on 5,255 interactions. We could not identify their exact sample in the archive. The [v34 comparison](data/v34) uses the same 2,130 recordings from nine adult females for both BatChat and our reconstruction of their GMM–UBM method.

| Held out | Reconstructed GMM–UBM | BatChat v34 fusion | Gain in percentage points |
|---|---:|---:|---:|
| One call | 63.21% | 82.66% | +19.45 |
| One caller | 46.36% | 63.59% | +17.23 |
| One month | 52.59% | 67.44% | +14.85 |

Counting each call equally, fusion identified 1,719 calls correctly and the reconstructed method identified 1,376, a difference of 343. The paired 95% interval for the balanced accuracy gain was 15.39 to 24.95 points, resampling callers with predictions held fixed. With entire adult groups separated, the gain fell to 1.64 and 2.41 points in the two directions. The v46 summer study used a different sample, training protocol and primary metric.

## Earlier studies and data sources

| Research question | Archived evidence |
|---|---|
| How accurate is the two-way audio classifier? | [Test predictions](data/context-test.csv) |
| How does performance change for unfamiliar bats? | [Four contexts](data/four) · [Two young groups](data/colonies) · [Three-group training](https://github.com/yonidavidson/batchat/blob/ff9ae25b96065f5015f204423525440200369508/data/colonies/v34-transfer/README.md) |
| How much do timing and activity contribute? | [v35 Clock effects](data/v35) · [v36 Call spacing](data/v36) · [v37 Activity history](data/v37) · [v38 Sleep classification](data/v38) |
| What changed across summer colonies? | [v39 Initial transfer](data/v39) · [v40 Feeding errors](data/v40) · [v41 Neural classifiers](data/v41) · [v42 Model disagreement](data/v42) · [v43 Acoustic adaptation](data/v43) |

The recordings and annotations come from [Prat et al. (2017)](https://doi.org/10.1038/sdata.2017.143) and their [Figshare collection](https://doi.org/10.6084/m9.figshare.c.3666502). The browser reviewer uses short excerpts from [CC0 volume 220](https://doi.org/10.6084/m9.figshare.4556095). Data and third-party components retain their original terms.

## Check the results

From the repository root, use Python 3 to verify the v46 and v47 aggregate tables and serve the site locally.

```sh
python3 tools/v46/verify.py
python3 tools/research/verify.py
python3 -m http.server 8000 --directory dist
```

The checks recount published confusion matrices and compare summary statistics. Repeating the historical fits or reconstructing individual paired decisions requires additional inputs.
