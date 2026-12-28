# BatChat v46 · One model, two colonies

[Explore the results](https://yonidavidson.github.io/batchat/?v=46#transfer46) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=46) · [Watch the film](https://yonidavidson.github.io/batchat/?v=46#v46-cinema) · [Inside the model](https://yonidavidson.github.io/batchat/?v=46#inside46) · [Aggregate results](data/v46) · [Verify the numbers](tools/v46)

[![BatChat v46 · Can we identify the context of 95% of calls?](dist/assets/batchat-v46-poster.jpg)](https://yonidavidson.github.io/batchat/?lang=he&v=46#v46-cinema)

**T2 correctly classified 2,383 of 2,733 bat calls (87.19%).** It reached 95.53% in colony 1 and 83.98% in colony 2. The model uses sound and prior activity without time of day, microphone ID or bat identity. A small attention network compares each call with up to 48 earlier calls. T2 blends those scores with two estimates based on activity history.

We trained the transfer layer on one labeled summer colony, tested it on the other and exchanged their roles. The first week of each stream provided unlabeled calibration. This is a different protocol from v43. Both colonies have already influenced design decisions.

| Test | Correct | Answered | Accuracy on answers |
|---|---:|---:|---:|
| All calls | 2,383 | 2,733 (100%) | 87.19% |
| Minimum score 0.80 | 1,921 | 2,021 (73.95%) | 95.05% |

The 95% goal on all calls remains open. At the 0.80 threshold, 712 calls went unanswered. Only 58.31% of mating protests received an answer. The [interactive threshold control](https://yonidavidson.github.io/batchat/?v=46#transfer46) shows this tradeoff by colony, training set and context.

We compared ten new variants. The planned combination J reached 86.79%. T2 led on accuracy, gaining four correct answers over H2 (37 corrections and 33 new errors). R2 still had the best mean recall at 87.68%. The T2 gain over H2 was not significant in a two-sided colony sign-flip test (p = 1.00). Testing on independent colonies remains essential.

The [66-second film](dist/batchat-v46.mp4) has Hebrew diagrams, English AI narration and captions in [Hebrew](dist/batchat-v46.he.vtt) and [English](dist/batchat-v46.en.vtt). The [animation source](tools/v46/render46.py) renders the silent visuals. Run `python3 tools/v46/verify.py` to check the published aggregates. The browser lab's original live classifier remains separate from this retrospective evaluation of pre-segmented calls.

## BatChat v43 · Which calls matter?

[Explore the winning model](https://yonidavidson.github.io/batchat/?v=43#winner43) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=43#winner43) · [Watch the film](https://yonidavidson.github.io/batchat/?v=43#v43-cinema) · [Full results](data/v43) · [Reproduce](tools/v43)

[![BatChat v43 film](dist/assets/routing-v43.jpg)](https://yonidavidson.github.io/batchat/?v=43#v43-cinema)

**We recognized 788 of 928 feeding interactions, up from 599.** The leading follow-up learned from earlier sounds in each room without new behavioral labels, time of day or microphone identity. Mean recall rose from 72.93% to **81.31%** across the two summer colonies. In colony 2 it rose from 62.06% to **73.78%**. The model corrected 317 previous mistakes and introduced 39.

The planned combination of a 48-call Transformer, a learned mixer and acoustic self-supervision reached 78.67%. The strongest planned variant reached 80.04%. The follow-up winner P kept the original five models and the acoustic adaptation. See [where the Transformer looked](https://yonidavidson.github.io/batchat/?v=43#memory43) and [compare all 12 results](https://yonidavidson.github.io/batchat/?v=43#transfer43).

P reached 75.72% after removing all of group 9 from training. In a separate one-microphone group it lost one correct decision. The original and refitted baselines differed on 83 calls, so we report both. These are previously studied groups. A test in new colonies is still needed.

## BatChat v42 · When the models disagree

[Try the interactive model](https://yonidavidson.github.io/batchat/?v=42#circuit42) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=42#circuit42) · [Watch the film](https://yonidavidson.github.io/batchat/?v=42#v42-cinema) · [Results](data/v42) · [Reproduce](tools/v42)

[![BatChat v42 film](dist/assets/circuit-v42.jpg)](https://yonidavidson.github.io/batchat/?v=42#v42-cinema)

**Two small neural networks disagreed on 1,574 of 2,733 summer calls.** One reads the changing spectrum inside the call. The other remembers the 12 calls that came before. See their internal activity, then mute any of five model paths to discover how their four scores change the result.

The strongest planned model without the hour or channel identity reached 72.14% mean recall, up from 67.44%. A follow-up using earlier call rates reached **72.93%**. It identified 599 feeding calls and 1,072 sleep-cluster interactions, up from 477 and 1,043. After removing the entire training room with two shared residents the score was 66.92%. A separate test using the microphone channel for every call reached 85.07%.

These summer colonies had been evaluated before. In a separate single-microphone group, both the previous and follow-up systems got 141 of 187 calls right. The follow-up recognized three more feeding interactions and three fewer sleep interactions. The [full comparison](data/v42) explains why the results are specific to this archive.

## BatChat v41 · Feeding or resting?

[Explore](https://yonidavidson.github.io/batchat/?v=41#transfer41) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=41#transfer41) · [Captioned film](https://yonidavidson.github.io/batchat/?v=41#v41-cinema) · [All results](data/v41) · [Reproduce](tools/v41)

[![Watch the BatChat v41 film](dist/assets/transfer-v41.jpg)](https://yonidavidson.github.io/batchat/?v=41#v41-cinema)

**Two small neural networks helped BatChat recognize 477 of 928 feeding calls, up from 230.** One reads a call's changing spectrum. The other uses the 12 preceding calls. Combined with three other models, mean recall rose from **55.34% to 67.44%** without time of day or microphone channel. Both summer colonies improved. The model found 136 more sleep interactions and 10 fewer mating protests.

After excluding a training room where two summer bats once lived, the score was **60.65%**. A separate model with the microphone channel on every call reached 83.32% but fell to 57.72% when that room was removed. The channel can reveal the recording setup. These are retrospective comparisons on 2,733 calls in two previously tested groups. The gain needs confirmation in new colonies.

## BatChat v40 · The feeding puzzle

[Explore](https://yonidavidson.github.io/batchat/?v=40#transfer40) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=40#transfer40) · [Captioned film](https://yonidavidson.github.io/batchat/?v=40#v40-cinema) · [Full results](data/v40) · [Reproduce](tools/v40)

[![BatChat v40 film](dist/assets/update-v40.jpg)](https://yonidavidson.github.io/batchat/?v=40#v40-cinema)

**How often does a feeding call sound like a sleep interaction?** In our previous summer test the model made that mistake 596 times. A combination of frequency bands, recent acoustic history and extra training examples from colony 10 cut that count to 333. The largest improvement was in recognizing mating protests.

On the same 2,733 calls from two summer colonies, the highest mean recall rose from **40.26% to 55.34%**. The new combination made 480 fewer false sleep predictions and missed 93 more sleep interactions. The model using only the original training groups reached 43.43%. After a week of unlabeled calibration we used only current and earlier sound, with no time of day. This retrospective comparison scores three observed contexts with all four outputs active. It cannot establish performance in new populations.

## BatChat v39 · Listening to two new colonies

[Explore](https://yonidavidson.github.io/batchat/?v=39#transfer39) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=39#transfer39) · [Watch with captions](https://yonidavidson.github.io/batchat/?v=39#v39-cinema) · [Results and limitations](data/v39) · [Reproduce](tools/v39)

[![BatChat v39 film](dist/assets/transfer-v39.jpg)](https://yonidavidson.github.io/batchat/?v=39#v39-cinema)

We tested the v38 models on **15 bats from two summer colonies** absent from training. After seven days of unlabeled calibration, mean recall rose from **37.84% to 40.26%** across 2,733 scored calls using only current sound and earlier calls, without time of day. The extended model prevented 130 false sleep alerts but missed 46 additional sleep interactions. A separate archive model that sees later calls reached 40.71%.

Only three of the four contexts appeared in the summer test. The models could still predict all four. A threat prediction counted as an error. Performance differed sharply between the colonies, and two colonies in the same archive cannot establish broader generalization.

## BatChat v38 · Feeding or resting?

[Explore in English](https://yonidavidson.github.io/batchat/?v=38#specialist) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=38#specialist) · [Film](https://yonidavidson.github.io/batchat/context-v38.mp4) · [English captions](dist/context-v38.en.vtt) · [כתוביות בעברית](dist/context-v38.he.vtt) · [Results and limitations](data/v38) · [Reproduce](tools/v38)

[![BatChat v38 film](dist/assets/context-v38.jpg)](https://yonidavidson.github.io/batchat/?v=38#specialist)

**Could we stop mistaking feeding for interactions in a resting group?** A 64-call Transformer and a specialist network improved mean four-class balanced accuracy from 46.37% to 48.58% on 14,186 recordings. Adding labeled examples from the training group raised it to **55.43%**, with 780 fewer false sleep alerts and 95 fewer correct sleep detections. The expanded model gained in 20 of 21 weeks (paired Holm p = 0.000019). We used the same two groups again. Testing a new colony remains an open question.

In a follow-up replay, calibration based on earlier calls gave 54.97% without future recordings or the hour of day. In a separate offline search on the original calls, we found **3,327 of 4,259** sleep interactions in group 16 with 64 false alerts. That search used later calls too. The statistical comparison applies only to the 14,186-call study.

## BatChat v37 · The rhythm of a colony

[Explore in English](https://yonidavidson.github.io/batchat/?v=37) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=37) · [Watch the film](https://yonidavidson.github.io/batchat/transfer-v37.mp4) · [English captions](dist/transfer-v37.en.vtt) · [כתוביות בעברית](dist/transfer-v37.he.vtt) · [Evidence, limitations and code](data/v37/README.md)

[![BatChat v37 film](dist/assets/transfer-v37.jpg)](https://yonidavidson.github.io/batchat/?v=37#rhythm)

**How much does a burst of calls tell us about the next one?** We measured how often a group called and how long it had been quiet. We combined those clues with acoustic patterns learned from unlabeled recordings. On a separate set of **14,186 calls** with unclear speaker roles, a model with activity history improved mean balanced accuracy from 42.07% to 46.37% against a matched sequence baseline. The difference was significant in a paired comparison by week after four tests (Holm p = 0.0075). It came with 311 more false sleep-cluster predictions. These recordings came from the same two groups. Generalization to a new colony remains open.

The highest scores without the hour came from **offline analysis** of the original 12,096 calls. It uses calls on both sides of each recording. In group 16, it found 3,101 of 4,259 sleep-cluster interactions, up from 2,815 in v36 and 427 in v33. False alerts fell from 78 in v36 to 65. The search covered 3,542 settings. The archive result is exploratory and its improvement over v36 did not reach significance after accounting for the search. The separate statistical test above used different acoustic inputs and earlier calls only.

| Balanced accuracy | v36 without hour | v37 fixed history | v37 offline without hour | v37 with hour |
|---|---:|---:|---:|---:|
| Train 17 → test 16 | 61.17% | 68.24% | **70.71%** | 73.06% |
| Train 16 → test 17 | 56.21% | 60.61% | **62.59%** | 63.72% |

## BatChat v36 · Listening without a clock

**[Explore the experiment](https://yonidavidson.github.io/batchat/?v=36)** · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=36) · [Watch the 90-second film](https://yonidavidson.github.io/batchat/sequence-v36.mp4) · [English captions](dist/sequence-v36.en.vtt) · [כתוביות בעברית](dist/sequence-v36.he.vtt) · [Methods, tests and results](data/v36/README.md)

[![Listening without a clock](dist/assets/sequence-v36.jpg)](https://yonidavidson.github.io/batchat/?v=36#sequence)

**Can earlier calls help identify what a bat is doing in another colony?** In a test of 12,096 calls from ten young bats, we hid the time of day and taught BatChat two tasks without behavior labels. A small neural network reconstructs missing parts of a sound. A second model learns which sound patterns persist across neighboring calls. The classifier then uses earlier calls and their relative spacing to distinguish four social settings.

| Balanced accuracy | v35 single call | v36 order branch, no gaps | v36 with gaps, no hour | v36 with hour |
|---|---:|---:|---:|---:|
| Train 17 → test 16 | 45.15% | 57.56% | **61.17%** | 66.84% |
| Train 16 → test 17 | 39.19% | 45.56% | **56.21%** | 61.54% |

In group 16 the model with gaps detected 2,815 of 4,259 sleep-cluster interactions with 78 false alerts. The order branch alone found 3,049 with 107 false alerts. Adding the hour produced the highest score and 3,181 hits, but that version can exploit the laboratory schedule.

The main comparison uses a batch of unlabeled recordings from the destination colony. With only 32 reference calls from the first week and pretraining confined to the source colony, group 16 scored 48.89% on later calls, compared with 42.71% for v35 audio. Both young groups were used for model selection and lived at the same facility. Results on adult groups were weaker. [Inspect the controls and limitations](data/v36/README.md).

## BatChat v35 · When the colony changes

**[Explore the results](https://yonidavidson.github.io/batchat/?v=36#v35)** · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=36#v35) · [Watch the 90-second film](https://yonidavidson.github.io/batchat/context-v35.mp4) · [English captions](dist/context-v35.en.vtt) · [כתוביות בעברית](dist/context-v35.he.vtt) · [Methods and results](data/v35/README.md)

[![When the colony changes](dist/assets/context-v35.jpg)](https://yonidavidson.github.io/batchat/?v=36#v35)

**How well can a model trained on one colony recognize calls in another?** We trained on one group of five young Egyptian fruit bats and tested on a separate group of five. We then reversed the roles, for a total of 12,096 calls. On group 16, the new model recognized **2,867 of 4,259 sleep-cluster calls**, up from 427 in v33 and 1,092 in the three-group v34 hierarchy. False sleep alarms rose from 21 in v33 to 49.

| Balanced accuracy | v33 encoder | v35 audio alone | Time alone | v35 audio and time |
| --- | ---: | ---: | ---: | ---: |
| Train 17 → test 16 | 38.06% | 45.15% | 46.00% | **60.74%** |
| Train 16 → test 17 | 36.46% | 39.19% | 48.30% | **55.18%** |

We ranked sound measurements within each colony, averaged five acoustic classifiers and weighted their scores by the times of day associated with each setting in the training group. This requires an unlabeled batch of segmented calls from the new colony. The chambers shared a laboratory, and the clock matters. Moving the test timestamps forward six hours reduced the scores to 36.15% and 33.19%. These comparisons are exploratory. [Try the clock shift](https://yonidavidson.github.io/batchat/?v=35#approach) or [inspect the full screen](data/v35/screen.csv).

## BatChat v34 · One call, four contexts

**[Explore the results](https://yonidavidson.github.io/batchat/?v=34#v34)** · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=34#v34) · [Watch the 1:25 film](https://yonidavidson.github.io/batchat/context-v34.mp4) · [English captions](dist/context-v34.en.vtt) · [כתוביות בעברית](dist/context-v34.he.vtt) · [Methods and results](data/v34/README.md)

[![BatChat four-context study film](dist/assets/context-v34.jpg)](https://yonidavidson.github.io/batchat/?v=34#v34)

**Can a bat call reveal the situation in which it was made?** We tested 2,130 Egyptian fruit bat calls from nine adult females. Our combined classifier identified 343 more calls correctly than our reconstruction of the method in [Prat, Taub and Yovel (2016)](https://doi.org/10.1038/srep39419). The original authors reported 61% on a different sample of 5,255 interactions. The table gives our paired results, using the same recordings for every method within each row.

| What was held out? | Reconstructed GMM–UBM | v34 direct | v34 fusion |
| --- | ---: | ---: | ---: |
| One call | 63.21% | **82.74%** | 82.66% |
| One caller | 46.36% | 63.44% | **63.59%** |
| One month | 52.59% | **67.81%** | 67.44% |

These scores average recall across four contexts. Spectral patterns, changes in sound and syllable lengths provide complementary clues. Direct classification and a blend with a separate sleep decision were nearly tied. Holding out an entire adult group was much harder. The combined model scored just 37.05% and 28.73% in the two directions.

In a [separate young-bat experiment](https://github.com/yonidavidson/batchat/blob/ff9ae25b96065f5015f204423525440200369508/data/colonies/v34-transfer/README.md), a hierarchy trained on three groups found 1,092 of 4,259 sleep calls in group 16. The direct model trained on those groups found 735 and the archived v33 encoder trained on one group found 427. Perch displays remain difficult. [Explore group 16](https://yonidavidson.github.io/batchat/?v=34#group16).

The four-way scores describe research evaluations on segmented recordings. The interactive live classifier below still handles two settings.

## The listening forest

**[Open the listening lab](https://yonidavidson.github.io/batchat/#lab)** · [עברית](https://yonidavidson.github.io/batchat/?lang=he#lab) · [Watch the 3:11 film](https://yonidavidson.github.io/batchat/batchat.mp4) · [English captions](https://yonidavidson.github.io/batchat/film.vtt) · [כתוביות בעברית](https://yonidavidson.github.io/batchat/film-he.vtt) · [Static site files](https://github.com/yonidavidson/batchat/tree/gh-pages)

**Can a computer compose a call that a bat would recognize?** Explore how a bat finds a leaf roost, hear a simulated exchange and change the reply yourself.

[![Illustration of a disc-winged bat in a moonlit forest](dist/assets/flight.png)](https://yonidavidson.github.io/batchat/#lab)

Open the [public lab](https://yonidavidson.github.io/batchat/#lab) on a phone or computer. Choose **Try a whistle** to hear a sample and a generated reply. **Use microphone** lets you whistle instead. Choose **Watch the film** for the documentary in English with English and Hebrew captions. At 0:43 and 0:53 in the film, listen for the same whistle followed by two different replies. Both exchanges play 20 times slower than the simulated calls.

## How well does the model transfer to a different colony?

[English](https://yonidavidson.github.io/batchat/?v=33#colonies) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=33#colonies) · [All eight comparisons and per-call predictions](data/colonies/README.md)

We tested 12,096 calls across two separate groups of five young bats. We trained on one group, tested on the other, then reversed the groups. The predictive encoder scored highest in both directions. More labels raised its average balanced accuracy from 34.8% to 37.3%. In group 16 it recognized only 10% of sleep calls. The live audio tool still distinguishes feeding from sleep.

## Four-way benchmark

[English](https://yonidavidson.github.io/batchat/?v=32#four-way) · [עברית](https://yonidavidson.github.io/batchat/?lang=he&v=32#four-way) · [Methods, predictions and uncertainty](data/four/README.md)

We compared five models on the same 2,130 calls from nine adult female Egyptian fruit bats. Each test covers feeding, mating protests, perch displays and sleep-cluster interactions. BatChat had the highest score for new callers. The predictive model using the paper’s sound features scored highest for new calls from familiar bats. With only nine bats, both leads are uncertain. The study used a different set of calls, so our results support a direct comparison only within this experiment.

## Classify a real call

[English](https://yonidavidson.github.io/batchat/#classify) · [עברית](https://yonidavidson.github.io/batchat/?lang=he#classify)

Listen to one of eight previously unseen Egyptian fruit bat calls at half speed. The browser analyzes full-speed sound. Reveal the setting recorded by the research team, then compare with the nearest of eight training examples. Try example 3 to hear a mistake. All audio processing stays in the browser. Opening the panel downloads the model and the listening examples. The standalone HTML has both built in.

Use **Open WAV** for 16-bit PCM at 32–384 kHz, 0.2–12 seconds, up to 20 MB. We use channel one. **Listen live** requests access for six seconds and updates about twice a second from a rolling 1.5 s buffer. Cancel or switch tabs to stop. Use only full-speed Egyptian fruit bat calls, keep away from roosts and listen on headphones. Other species, environments, phone audio and microphone input are unvalidated. Neither the score nor the distance filter establishes that a bat is present.

### How we selected the model

We used the [CC0 archive, volume 220](https://doi.org/10.6084/m9.figshare.4556095) and the [Prat et al. annotations](https://doi.org/10.1038/sdata.2017.143). We kept one annotated interaction per file, excluded multi-interaction files and required at least 200 ms. Code 3 describes interactions involving food. Code 12 records an interaction in a sleep cluster. Neither label assigns a sentence or an intention. The recordings span 22 April through 5 May 2013. Each day contributes equal numbers of both settings.

| Input | Selection accuracy | Test accuracy | Test Brier score |
| --- | ---: | ---: | ---: |
| Frequency bands | 79.0% | 77.8% | 0.153 |
| Predictive encoder | 81.3% | 77.2% | 0.158 |
| Combined, selected on validation days | 81.8% | 77.8% | 0.169 |

We fit on 590 clips from seven days, chose the model and temperature on 214 clips from four subsequent days, then tested on 158 clips from three later days. The combined model got 62/79 feeding and 61/79 sleep-cluster examples right. The direct frequency model tied it on accuracy and had a lower probability error. There is no demonstrated advantage from predictive pretraining here. [Clip-by-clip test predictions](data/context-test.csv) include every test clip before UI abstention. Random guessing averages 50%. This two-class task differs from the four-way context study. Bats can recur across days. Caller, recording conditions, time of day or other background cues may contribute. Validation on a different colony would be needed to generalize.

The model uses full-speed sound resampled to 32 kHz. A 512-sample Hann window advances 160 samples at a time. We summarize active frames in 28 frequency bands from 0.5 to 14.5 kHz. A small [JEPA-inspired](https://arxiv.org/abs/2507.02915) experiment uses two flanking frames to predict the latent representation of the hidden center under an exponential-moving-average target encoder. It uses training audio only and no pretrained weights. Logistic heads use mean, standard deviation and mean absolute change of active frames. Scores compare two alternatives on balanced data. Displayed scores are rounded to 1–99%. The interface withholds estimates for quiet clips and large distances from the eight training exemplars, using the 99th percentile of nearest-exemplar distance on validation clips. This is a heuristic. The closest exemplar can disagree with the classification.

### Reproduce this experiment

Run the **Fruit bat audio experiment** workflow manually to build the model artifact without publishing. To run locally, use Python 3.12 with NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.6.1 and PyTorch 2.8.0 CPU. The initial ZIP download is 2.9 GB. Only the derived model and 16 short, resampled CC0 clips ship with the website.

```sh
python tools/context/prepare.py
node tools/context/extract.cjs
python tools/context/fit.py
node tests/context.mjs
node tests/call-audio.mjs
```

### Try the new experiments

* [Whistle studio](https://yonidavidson.github.io/batchat/#talk) — whistle a descending note or play the example. Change pitch, spacing or level and compare A with B. Save the slowed WAV or export the experiment as JSON.
* [Echo trail](https://yonidavidson.github.io/batchat/#echo) — send a pulse and steer through the dark toward a clearing. The first tree is 5 m ahead. Its echo takes about 29.2 ms to return. The model uses a round trip at 343 m/s and plays it 20× slower. It selects up to four trunks within 12 m and a 68° cone. Stereo position and attenuation are illustrative. The 24 m trail is an acoustic simulation.
* [Bat profiles](https://yonidavidson.github.io/batchat/#profiles) — browse all 74 roosting individuals. Select a dot to inspect the date, the flying partner and the trial counts. Start with R40 and F17.
* [Two recorded bats](https://yonidavidson.github.io/batchat/#turns) — listen to both intervals together or separately in six original Egyptian fruit bat recordings. The moving marker follows the sound at 8× time expansion.
* [Evidence](https://yonidavidson.github.io/batchat/#research) — inspect forecast calibration, compare prediction errors and check the optional human listening totals.

### Explore the field lab

[Fly through the forest](https://yonidavidson.github.io/batchat/#forest) · [Predict a field trial](https://yonidavidson.github.io/batchat/#trials) · [Take the listening test](https://yonidavidson.github.io/batchat/#compare) · [Visit the Israeli colony](https://yonidavidson.github.io/batchat/#egypt) · [Inspect the tests](https://yonidavidson.github.io/batchat/#research)

**To compare a recording with its reconstruction**, choose **Load recordings**, play the original and the reconstruction, then take five blind rounds. The browser retrieves a 3.8 MB teaching archive directly from the researcher’s GitHub and checks its SHA-256 digest. It can also read an identical local RDS file. This teaching archive stays outside the repository. The six CC0 colony recordings are included separately. The comparison trims both versions to the same duration, fades the ends, matches RMS levels and slows playback by 20×. A reconstruction uses the measured contours of that same call. These are reconstructions of known examples. Recording noise alone could give away the answer.

**In the film** choose **Pause for experiments** to stop at chapter boundaries. Jump from the short or long example to the corresponding synthesizer settings and return to the same point in the film. The forest uses an articulated 3D model, simulated sound rings and a stereo pan that follows the camera against an illustrated background. A sampled field trial only determines whether the leaf answers. The path, scale, ambience and timing of that single illustration are invented.

### Take the lab offline

Download **BatChat.html** or the **BatChat** ZIP from a successful [Lab build](https://github.com/yonidavidson/batchat/actions/workflows/lab.yml). GitHub requires sign-in for these temporary downloads. The HTML contains the synthesizer, data, six colony recordings, scenes and captioned film. Microphone access depends on browser permissions and a secure context. The example whistle also works without permission. For offline comparisons, save the [original RDS](https://raw.githubusercontent.com/maRce10/PR_BIR_2024/7cb5961bf73c48ce509aa8725334d33131131389/examples/response_calls.RDS) separately and use **Open local RDS** in a recent browser with Web Crypto and gzip support. Public web playback needs no sign-in.

## The listening experiment

1. In **Studio**, start with the short exchange. Listen for a downward whistle followed by a much higher burst of notes.
2. Switch to Long. The inquiry stays fixed. The longer reply blends two different exemplars.
3. Move the blend and start-time sliders. Each adjustment synthesizes new PCM and recomputes the time-frequency plot. 178 ms is the mean onset-to-onset delay reported in one field study. Other delays are illustrative.
4. Open **Analyze** to try a synthetic example or an isolated ultrasonic recording. The browser reads up to 350 ms from channel one of a 16-bit PCM WAV sampled at 180–600 kHz. Your file stays local.
5. Inspect the evidence. Change the context in the Egyptian fruit bat panel to compare predicted departures with held-out observations.

Use headphones at a comfortable level. Audio export is slowed by 20× and intended for humans. Avoid playback around wildlife.

## What the data support

| Test | Result | Interpretation |
| --- | ---: | --- |
| Syllable centers and gaps | 170/173 detected, 9/173 gaps falsely flagged | Preselected windows, one eligible juvenile held out at a time |
| Next syllable interval | 0.71 ms mean absolute error | Copying the last interval gave 1.01 ms and the other-bat median gave 1.18 ms |
| Next syllable pitch | 1.70 kHz mean absolute error | Copying the previous pitch did slightly better at 1.67 kHz |
| Any response during a trial | 191/446 trials had no recorded response | Inquiry rate alone scored slightly worse than a constant prediction for unseen individuals |
| Earlier history of the same roosting bat | 0.2270 Brier vs 0.2626 | On 334 repeat trials, using only prior dates |
| Fruit bat departure | 0.0539 Brier vs 0.0663 | Context and arrival vs the training average, holding out identified listeners |
| Listener becomes next caller | 35/373 eligible pairs | The second listener may be unknown |
| Both identified participants exchange roles | 22 transitions in 18 files | Selected using known contexts and reversed IDs in both intervals |

Lower Brier scores mean smaller squared errors between a probability and a binary outcome. These are exploratory comparisons. Model choices were developed with these datasets. There is no independent validation cohort.

**No animals participated in this software demonstration.** The inquiry is a reconstruction using published duration and endpoint frequencies. Its intermediate pitch and amplitude are illustrative. The classic studio interpolates measured juvenile call patterns. The whistle studio generates sequences from transitions between syllables. No paired dataset establishes that either reply belongs with this inquiry. No playback experiment has validated the generated calls.

### Disc-winged bats · signal and timing

[Chaverri, Gillam & Vonhof (2010)](https://doi.org/10.1098/rsbl.2009.0964) report how Spix’s disc-winged bats use complementary contact calls to locate roosts. The timing reference and inquiry endpoints come from that paper. Group preferences are described in [Chaverri, Gillam & Kunz (2013)](https://academic.oup.com/beheco/article-abstract/24/2/481/250463).

The [Araya-Salas teaching collection](https://marce10.github.io/PR_BIR_2024/measure_acoustic_structure.html) contains 19 replies from eight juveniles, with 198 annotated syllables. We sample 16 points per syllable using a 400 kHz waveform and an 81-sample Hann window. Frequency estimates are power-squared weighted means on a 0.5 kHz grid inside annotation bounds. We normalize each amplitude envelope, align calls by fractional syllable position, interpolate delay and pitch, then integrate frequency to obtain phase. The two examples in the film use archive positions 17 and 10 at 40% and positions 18 and 19 at 48%, counting from one. The measurements in the repository exclude raw audio from this collection.

#### How the whistle studio generates sound

[acoustics.js](dist/acoustics.js) fits a first-order nearest-neighbor model to 179 consecutive syllable transitions. For each new syllable, the generator chooses two successors from nine neighbors and blends their contours, envelopes and start intervals. It ranks neighbors by squared distance in mean frequency, duration and within-syllable pitch change, scaled by 5 kHz, 1.5 ms and 8 kHz. Opening syllables come from the beginnings of calls. Sequences are limited to 142 ms before editing. JavaScript integrates the frequency curves into audio and plays it at 20× time expansion. The classic studio uses Rust compiled to WebAssembly, with a JavaScript fallback.

The microphone runs locally for at most three seconds. Normalized autocorrelation estimates a periodic tone around 350–3300 Hz. We map duration to 5–18 syllables and median whistle pitch to a shift of up to 4 kHz in either direction. We chose these controls for exploration. The source data contain no human whistles or paired inquiry and response waveforms. The lab stops the microphone before playback and sends no audio to a server.

A is the generated sequence. B changes one of pitch, onset spacing or gain. At zero they sound identical. The closest archive call minimizes summed squared differences in syllable count, total length, mean pitch and mean syllable length scaled by 5, 45 ms, 6 kHz and 1.5 ms. This similarity measure excludes gain. The export contains the seed, derived settings and both contour sets. The microphone waveform is excluded.

For evaluation, hold out all calls of one juvenile at a time. Given the current measured syllable, average the mean pitches of the nine neighbors’ successors and compare against the actual next syllable. Across 179 transitions, this achieved 1.704 kHz mean absolute error. Copying the current pitch achieved 1.666 kHz. The model did not improve on that simple baseline. The test evaluates one-step prediction only.

The detector uses 1 ms windows at labeled syllable centers and centers of immediately following unmarked gaps. Eligible syllables last at least 1 ms, with a gap of at least 2 ms. A regularized logistic regression uses total and peak fractional spectral power in the 38–85 kHz bins and log RMS relative to the recording peak. The training fold supplies the normalization. The older nearest-centroid classifier detected 168 centers and flagged 46 gaps in the same test. All nine false alarms in the updated test were from one bat. The interactive scanner refits on all eligible examples and slides over non-overlapping 1 ms windows. Each of seven eligible individuals was excluded in turn. The eighth had a single syllable. The largest contributor supplied 86 of 173 pairs. Gaps can contain other sounds. This is an exploratory balanced-window test. It cannot estimate performance on continuous field recordings or perform species identification.

Next-onset evaluation uses 161 known within-reply intervals after the first interval. We compare the upper median of intervals so far in the call with the previous interval and the upper median interval for all other bats. The model assumes another syllable occurs.

### Disc-winged bats · trial outcomes

[Chaverri et al. (2024)](https://doi.org/10.1098/rstb.2023.0195) report [paired field trials](https://github.com/morceglo/Vocal-interactions-Thyroptera-tricolor). The lab assigns local numbers to sorted individual labels. F means flying and R means roosting. These IDs have no connection to those in the audio collection. With 25 inquiries in five minutes, the same pair (F17, R40) produced 0 and 474 response calls on two different days. There are no onset-by-onset pairings here.

* **Unseen individual.** Exclude every appearance of the test roosting bat in either role. Compare the training fraction with rates in four inquiry bins (<5, 5–<10, 10–<20, ≥20 per minute), smoothed with 10 trials at that training fraction. Brier scores were 0.2481 and 0.2491 respectively. Counts cover the entire trial, so this is retrospective.
* **Returning individual.** Use only dates strictly earlier than the trial and add three observations at the earlier population rate to the individual's history as a roosting bat. The cards also display a nominal Wilson interval for the raw earlier fraction. It ignores dependence between trials. No history means the earlier population estimate, or 50% if there are no earlier dates. The repeat-trial comparison excludes first appearances.

Of 117 directed pairs observed on multiple dates, 50 had both a silent trial and a trial with a response. Among the 334 trials with earlier history for the roosting individual, 154 involved a previously unseen directed pair. For these, the Brier score improved from 0.2681 for the earlier population rate to 0.2428 using individual history. In the 180 previously seen pair trials, it improved from 0.2580 to 0.2135. The calibration table compares the mean forecast and the observed share in each 20-point probability band. Repeated measurements of the same animals are dependent.

### Egyptian fruit bats · behavior

[Prat et al. (2017)](https://doi.org/10.1038/sdata.2017.143) supply a distinct colony study. [Annotation mirror](https://github.com/mahika-c/bat-llm/blob/HEAD/starter_code/Annotations_Original.csv). We filter 91,080 rows down to 83,042 with known context and nonzero listener outcome. The new colony panel keeps four outcomes separate. It uses 31,971 interactions with 26 positive listener IDs. The colony distribution smooths context frequencies with 20 pseudo-observations, then context frequencies smooth the arrival groups in the same way. The interactive bars show a fit to the full eligible sample. For the held-out test we refit after excluding each target listener, files with its test examples and its known appearances as emitter. The benchmark combines flying and crawling away as departure. Colony, context, and context plus arrival scored 0.0663, 0.0599 and 0.0539 respectively.

In the earlier comparison, departure means flying or crawling away. File IDs divisible by five form a 16,688-row test split. The remaining 66,354 rows estimate departure probability by context, with 20 pseudo-observations at the training base rate. Individual bats and recording dates can recur in both splits. This model takes an observed context as input. It does not infer context from another species’ sound.

The next-caller check sorts annotations within a file by starting sample. Require nonoverlap, distinct positive current speaker and listener IDs, positive next speaker ID and known current context. Only four of 82 test pairs had the listener speak next. Adjacency alone does not demonstrate an answer.

### Egyptian fruit bats · recordings with reversed roles

The [Prat collection](https://doi.org/10.6084/m9.figshare.c.3666502) supports a stricter question. In adjacent, non-overlapping annotations in one file, did two distinct, positively identified bats exchange caller and listener roles with the context known in both intervals? [The index](dist/pairs.json) lists the 22 matching transitions across 18 files. The six recordings in [files220.zip](https://doi.org/10.6084/m9.figshare.4556095) are available in the lab. These are examples selected from one volume. The selection is unsuitable for estimating a population rate. Annotation boundaries mark interactions and cannot be used to estimate precise acoustic response latency or prove intent.

[The extraction script](tools/pair-source.py) checks the CC0 license metadata for the annotations, file index and audio. It concatenates the original 250 kHz mono 16-bit PCM in **dist/turns.bin**. The index records the sample offset and length, SHA-256 of each source WAV and a digest for the entire bundle. The browser checks the bundle before playback. It normalizes the two intervals together, fades clip edges and plays at 31,250 samples/s. These bats are a separate species from the ones used for the generator.

## Listening test and privacy

Each session samples five distinct juveniles, one recording per juvenile and a randomly assigned A/B order per round. A visitor can export answers to a local CSV. Scores stay on the device by default. On the public lab only, a separate checkbox and button send consent and one integer score to the [optional counter](community/worker.mjs). Its [database](community/0000_trials.sql) stores only the count for each score. Anyone can check aggregate accuracy after ten contributed sessions. Checking the totals never submits a score. Hosting providers may log requests. No identifying information, uploaded audio, or individual decisions are part of the score payload. Repeats and fabricated scores are possible. The results describe a voluntary demonstration of human listening, with no evidence of bat recognition.

## Reproduce

Rust stable, a recent Node 22 (22.13+) or Node 24 and the wasm32-unknown-unknown target are sufficient for the core. The Rust package has no third-party dependencies.

```sh
rustup target add wasm32-unknown-unknown
cargo test --release
cargo build --release --lib --target wasm32-unknown-unknown
cp target/wasm32-unknown-unknown/release/batchat.wasm dist/
node tests/check.mjs
node tests/parity.mjs
node tests/field.mjs
node tests/poll.mjs
node tests/night.mjs
node tools/bundle.mjs
npm install --no-save jsdom@26
node tests/offline.mjs
```

Run `node tools/reproduce.mjs` from the root to fetch the three pinned inputs and regenerate the derived measurements. The specialized reader checks the input hashes and handles only the referenced RDS layout. The JavaScript fallback matches the Rust PCM within the tolerance in the parity test.

Run `python3 tools/pair-source.py` to rebuild the six colony examples and index from Figshare. The script requests only the required ZIP ranges where supported. A fallback download can take several gigabytes. The [Colony recordings workflow](.github/workflows/pairs.yml) also produces these files.

The movie, poster, chapter times and both caption files are included in **dist/**. Run `node tools/bundle.mjs` to create **release/BatChat.html**. To serve the website locally, run `python3 -m http.server 8000 --directory dist`. A static host can serve the contents of the Website artifact directly.

## Film production

*A voice in the leaves* is a 3-minute, 11-second 4:5 documentary with 13 interactive chapters. It follows the roost search, compares two synthetic replies, visualizes field trials, demonstrates a stereo echo and visits the Israeli colony. Original AI wildlife illustrations set the scene. The rendered listening sequences use Fourier spectra of the actual synthetic waveforms. A procedural stereo score drops out for the two calls. The narrator is a synthesized British English voice from Kokoro. The script, score, timing, captions and graphics are in **film/**. The [Film workflow](.github/workflows/film.yml) renders and decodes the MP4, then checks both stream durations. It has read-only repository permissions.

For a new cut, run **Film** first. In **Lab**, enter that film run ID when starting a manual build. Neither workflow pushes to a branch. Data and third-party components retain their original terms.

## Next scientific test

A controlled study with a qualified bat research group could compare natural, synthetic, time-shifted and silent stimuli. Define orientation and roost choice before testing, blind the behavioral scoring, hold out callers and account for repeated animals. A reliable difference in behavior would address one specific signal function. Free-form translation would require much stronger evidence.
