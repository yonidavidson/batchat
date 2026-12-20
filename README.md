# BatChat 2.0 · The listening forest

**[Open the listening lab](https://yonidavidson.github.io/batchat/)** · [Watch the 72-second film](https://yonidavidson.github.io/batchat/batchat.mp4) · [English captions](https://yonidavidson.github.io/batchat/film.vtt) · [Static site files](https://github.com/yonidavidson/batchat/tree/gh-pages)

**Can a computer compose a call that a bat would recognize?** Explore how a bat finds a leaf roost, hear a simulated exchange and change the reply yourself.

[![Illustration of a disc-winged bat in a moonlit forest](dist/assets/flight.png)](https://yonidavidson.github.io/batchat/)

Open the [public lab](https://yonidavidson.github.io/batchat/) on a phone or computer. Choose **Watch the film** for the captioned short or **Hear the exchange** to start listening. At 0:43 and 0:53 in the film, listen for the same whistle followed by two different replies. Both exchanges play 20 times slower than the simulated calls.

### Explore the field lab

[Fly through the forest](https://yonidavidson.github.io/batchat/#forest) · [Predict a field trial](https://yonidavidson.github.io/batchat/#trials) · [Take the listening test](https://yonidavidson.github.io/batchat/#compare) · [Visit the Israeli colony](https://yonidavidson.github.io/batchat/#egypt) · [Inspect the tests](https://yonidavidson.github.io/batchat/#research)

**Try this first.** Choose **Load recordings**, play the original and the reconstruction, then take five blind rounds. The browser retrieves a 3.8 MB teaching archive directly from the researcher’s GitHub and checks its SHA-256 digest. It can also read an identical local RDS file. No raw recordings are copied into this repository. The comparison trims both versions to the same duration, fades the ends, matches RMS levels and slows playback by 20×. A reconstruction uses the measured contours of that same call. These are reconstructions of known examples. Recording noise alone could give away the answer.

**In the film** choose **Pause for experiments** to stop at chapter boundaries. Jump from the short or long example to the corresponding synthesizer settings and return to the same point in the film. The forest uses an articulated 3D model, simulated sound rings and a stereo pan that follows the camera against an illustrated background. A sampled field trial only determines whether the leaf answers. The path, scale, ambience and timing of that single illustration are invented.

### Take the lab offline

Download **BatChat.html** or the **BatChat** ZIP from a successful [Lab build](https://github.com/yonidavidson/batchat/actions/workflows/lab.yml). GitHub requires sign-in for these temporary downloads. The HTML contains the synthesizer, data, scenes and captioned film. For offline comparisons, save the [original RDS](https://raw.githubusercontent.com/maRce10/PR_BIR_2024/7cb5961bf73c48ce509aa8725334d33131131389/examples/response_calls.RDS) separately and use **Open local RDS** in a recent browser with Web Crypto and gzip support. Public web playback needs no sign-in.

## The listening experiment

1. Start with the short exchange. Listen for a downward whistle followed by a much higher burst of notes.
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
| Any response during a trial | 191/446 trials had no recorded response | Inquiry rate alone scored slightly worse than a constant prediction for unseen individuals |
| Earlier history of the same roosting bat | 0.2270 Brier vs 0.2626 | On 334 repeat trials, using only prior dates |
| Fruit bat departure | 0.0539 Brier vs 0.0663 | Context and arrival vs the training average, holding out identified listeners |
| Listener becomes next caller | 35/373 eligible pairs | Too sparse to establish conversational meaning |

Lower Brier scores mean smaller squared errors between a probability and a binary outcome. These are exploratory comparisons. Model choices were developed with these datasets. There is no independent validation cohort.

**No animals participated in this software demonstration.** The inquiry is a reconstruction using published duration and endpoint frequencies. Its intermediate pitch and amplitude are illustrative. The replies are synthetic interpolations of measured juvenile call patterns. No paired dataset establishes that either reply belongs with this inquiry. No playback experiment has validated the generated calls.

### Disc-winged bats · signal and timing

[Chaverri, Gillam & Vonhof (2010)](https://doi.org/10.1098/rsbl.2009.0964) report how Spix’s disc-winged bats use complementary contact calls to locate roosts. The timing reference and inquiry endpoints come from that paper. Group preferences are described in [Chaverri, Gillam & Kunz (2013)](https://academic.oup.com/beheco/article-abstract/24/2/481/250463).

The [Araya-Salas teaching collection](https://marce10.github.io/PR_BIR_2024/measure_acoustic_structure.html) contains 19 replies from eight juveniles, with 198 annotated syllables. We sample 16 points per syllable using a 400 kHz waveform and an 81-sample Hann window. Frequency estimates are power-squared weighted means on a 0.5 kHz grid inside annotation bounds. We normalize each amplitude envelope, align calls by fractional syllable position, interpolate delay and pitch, then integrate frequency to obtain phase. The two examples in the film use archive positions 17 and 10 at 40% and positions 18 and 19 at 48%, counting from one. Raw waveforms are excluded.

The detector uses 1 ms windows at labeled syllable centers and centers of immediately following unmarked gaps. Eligible syllables last at least 1 ms, with a gap of at least 2 ms. A regularized logistic regression uses total and peak fractional spectral power in the 38–85 kHz bins and log RMS relative to the recording peak. The training fold supplies the normalization. The older nearest-centroid classifier detected 168 centers and flagged 46 gaps in the same test. All nine false alarms in the updated test were from one bat. The interactive scanner refits on all eligible examples and slides over non-overlapping 1 ms windows. Each of seven eligible individuals was excluded in turn. The eighth had a single syllable. The largest contributor supplied 86 of 173 pairs. Gaps can contain other sounds. This is an exploratory balanced-window test. It cannot estimate performance on continuous field recordings or perform species identification.

Next-onset evaluation uses 161 known within-reply intervals after the first interval. We compare the upper median of intervals so far in the call with the previous interval and the upper median interval for all other bats. The model assumes another syllable occurs.

### Disc-winged bats · trial outcomes

[Chaverri et al. (2024)](https://doi.org/10.1098/rstb.2023.0195) report [paired field trials](https://github.com/morceglo/Vocal-interactions-Thyroptera-tricolor). The lab assigns local numbers to sorted individual labels. F means flying and R means roosting. These IDs have no connection to those in the audio collection. With 25 inquiries in five minutes, the same pair (F17, R40) produced 0 and 474 response calls on two different days. There are no onset-by-onset pairings here.

* **Unseen individual.** Exclude every appearance of the test roosting bat in either role. Compare the training fraction with rates in four inquiry bins (<5, 5–<10, 10–<20, ≥20 per minute), smoothed with 10 trials at that training fraction. Brier scores were 0.2481 and 0.2491 respectively. Counts cover the entire trial, so this is retrospective.
* **Returning individual.** Use only dates strictly earlier than the trial and add three observations at the earlier population rate to the individual's history as a roosting bat. The cards also display a nominal Wilson interval for the raw earlier fraction. It ignores dependence between trials. No history means the earlier population estimate, or 50% if there are no earlier dates. The repeat-trial comparison excludes first appearances.

### Egyptian fruit bats · behavior

[Prat et al. (2017)](https://doi.org/10.1038/sdata.2017.143) supply a distinct colony study. [Annotation mirror](https://github.com/mahika-c/bat-llm/blob/HEAD/starter_code/Annotations_Original.csv). We filter 91,080 rows down to 83,042 with known context and nonzero listener outcome. The new colony panel keeps four outcomes separate. It uses 31,971 interactions with 26 positive listener IDs. The colony distribution smooths context frequencies with 20 pseudo-observations, then context frequencies smooth the arrival groups in the same way. The interactive bars show a fit to the full eligible sample. For the held-out test we refit after excluding each target listener, files with its test examples and its known appearances as emitter. The benchmark combines flying and crawling away as departure. Colony, context, and context plus arrival scored 0.0663, 0.0599 and 0.0539 respectively.

In the earlier comparison, departure means flying or crawling away. File IDs divisible by five form a 16,688-row test split. The remaining 66,354 rows estimate departure probability by context, with 20 pseudo-observations at the training base rate. Individual bats and recording dates can recur in both splits. This model takes an observed context as input. It does not infer context from another species’ sound.

The next-caller check sorts annotations within a file by starting sample. Require nonoverlap, distinct positive current speaker and listener IDs, positive next speaker ID and known current context. Only four of 82 test pairs had the listener speak next. Adjacency alone does not demonstrate an answer.

## Listening test and privacy

Each session samples five distinct juveniles, one recording per juvenile and a randomly assigned A/B order per round. A visitor can export answers to a local CSV. Scores stay on the device by default. On the public lab only, a separate checkbox and button send consent and one integer score to the [optional counter](community/worker.mjs). Its [database](community/0000_trials.sql) stores only the count for each score. Aggregate accuracy is shown to contributors after ten sessions. Hosting providers may log requests. No identifying information, uploaded audio, or individual decisions are part of the score payload. Repeats and fabricated scores are possible. The results describe a voluntary demonstration of human listening, with no evidence of bat recognition.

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
```

Run `node tools/reproduce.mjs` from the root to fetch the three pinned inputs and regenerate the derived measurements. The specialized reader checks the input hashes and handles only the referenced RDS layout. The JavaScript fallback matches the Rust PCM within the tolerance in the parity test.

To include the movie locally, copy the movie, captions and poster from the gh-pages branch or extract the Film artifact, put **batchat.mp4** and **film.vtt** in **dist/** and **poster.jpg** in **dist/assets/**. Run `node tools/bundle.mjs` to create **release/BatChat.html**. To serve the website locally, run `python3 -m http.server 8000 --directory dist`. A static host can serve the contents of the Website artifact directly.

## Film production

*A voice in the leaves* is a narrated 4:5 science short. Original AI wildlife illustrations set the scene. The rendered listening sequences use Fourier spectra of the actual synthetic waveforms. A procedural stereo score drops out for the two calls. The narrator is a synthesized British English voice from Kokoro. The script, score, timing, captions and graphics are in **film/**. The [Film workflow](.github/workflows/film.yml) renders and decodes the MP4, then checks both stream durations. It has read-only repository permissions.

For a new cut, run **Film** first. In **Lab**, enter that film run ID when starting a manual build. Neither workflow pushes to a branch. Data and third-party components retain their original terms.

## Next scientific test

A controlled study with a qualified bat research group could compare natural, synthetic, time-shifted and silent stimuli. Define orientation and roost choice before testing, blind the behavioral scoring, hold out callers and account for repeated animals. A reliable difference in behavior would address one specific signal function. Free-form translation would require much stronger evidence.
