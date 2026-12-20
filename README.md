# BatChat

**[Open the listening lab](https://yonidavidson.github.io/batchat/)** · [Watch the 72-second film](https://yonidavidson.github.io/batchat/batchat.mp4) · [English captions](https://yonidavidson.github.io/batchat/film.vtt) · [Static site files](https://github.com/yonidavidson/batchat/tree/gh-pages)

**Can a computer compose a call that a bat would recognize?** Explore how a bat finds a leaf roost, hear a simulated exchange and change the reply yourself.

[![Illustration of a disc-winged bat in a moonlit forest](dist/assets/flight.png)](https://yonidavidson.github.io/batchat/)

Open the [public lab](https://yonidavidson.github.io/batchat/) on a phone or computer. Choose **Watch the film** for the captioned short or **Hear the exchange** to start listening. At 0:43 and 0:53 in the film, listen for the same whistle followed by two different replies. Both exchanges play 20 times slower than the simulated calls.

### Take the lab offline

[Portable HTML](https://github.com/yonidavidson/batchat/actions/runs/50598927671/artifacts/17354608909) · [Film, captions and lab ZIP](https://github.com/yonidavidson/batchat/actions/runs/50598927671/artifacts/17354628652)

Download **BatChat.html** and open it in a browser. This file includes the audio engine, data and captioned film. GitHub requires sign-in for these two offline builds, which expire on March 20, 2027. The public lab and MP4 above are served separately by GitHub Pages. For new downloads, see [Lab runs](https://github.com/yonidavidson/batchat/actions/workflows/lab.yml) or run [Film](https://github.com/yonidavidson/batchat/actions/workflows/film.yml) and supply its run ID to Lab.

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
| Detect annotated syllables | 168/173 | Correctly identified central windows |
| False positives in unmarked gaps | 46/173 | The detector needs human review |
| Estimate the next interval | 1.01 ms mean absolute error | Copying the previous interval beat a 1.18 ms population median baseline |
| Listener departure | 0.0554 Brier score | A context model modestly improved on the constant 0.0581 baseline |
| Listener becomes next caller | 35/373 eligible pairs | Too sparse to establish conversational meaning |

**No animals participated in this software demonstration.** The inquiry is a reconstruction using published duration and endpoint frequencies. Its intermediate pitch and amplitude are illustrative. The replies are synthetic interpolations of measured juvenile call patterns. No paired dataset establishes that either reply belongs with this inquiry. No playback experiment has validated the generated calls.

### Disc-winged bats · signal and timing

[Chaverri, Gillam & Vonhof (2010)](https://doi.org/10.1098/rsbl.2009.0964) report how Spix’s disc-winged bats use complementary contact calls to locate roosts. The timing reference and inquiry endpoints come from that paper. Group preferences are described in [Chaverri, Gillam & Kunz (2013)](https://academic.oup.com/beheco/article-abstract/24/2/481/250463).

The [Araya-Salas teaching collection](https://marce10.github.io/PR_BIR_2024/measure_acoustic_structure.html) contains 19 replies from eight juveniles, with 198 annotated syllables. We sample 16 points per syllable using a 400 kHz waveform and an 81-sample Hann window. Frequency estimates are power-squared weighted means on a 0.5 kHz grid inside annotation bounds. We normalize each amplitude envelope, align calls by fractional syllable position, interpolate delay and pitch, then integrate frequency to obtain phase. The two examples in the film use archive positions 17 and 10 at 40% and positions 18 and 19 at 48%, counting from one. Raw waveforms are excluded.

The detector uses 1 ms windows at labeled syllable centers and centers of immediately following unmarked gaps. Eligible syllables last at least 1 ms, with a gap of at least 2 ms. A nearest-centroid classifier uses total and peak fractional spectral power in the 38–85 kHz bins. Each of seven eligible individuals was excluded in turn. The eighth had a single syllable. The largest contributor supplied 86 of 173 pairs. Gaps can contain other sounds. This is an exploratory balanced-window test. It cannot estimate performance on continuous field recordings or perform species identification.

Next-onset evaluation uses 161 known within-reply intervals after the first interval. Each previous gap is compared with the next one. The alternative is the upper median interval for all other bats. The model assumes another syllable occurs.

### Egyptian fruit bats · behavior

[Prat et al. (2017)](https://doi.org/10.1038/sdata.2017.143) supply a distinct colony study. [Annotation mirror](https://github.com/mahika-c/bat-llm/blob/HEAD/starter_code/Annotations_Original.csv). We filter 91,080 rows down to 83,042 with known context and nonzero listener outcome. Departure means flying or crawling away. File IDs divisible by five form a 16,688-row test split. The remaining 66,354 rows estimate departure probability by context, with 20 pseudo-observations at the training base rate. Individual bats and recording dates can recur in both splits. This model takes an observed context as input. It does not infer context from another species’ sound.

The next-caller check sorts annotations within a file by starting sample. Require nonoverlap, distinct positive current speaker and listener IDs, positive next speaker ID and known current context. Only four of 82 test pairs had the listener speak next. Adjacency alone does not demonstrate an answer.

## Reproduce

Rust stable, Node 22 and the wasm32-unknown-unknown target are sufficient for the core. The Rust package has no third-party dependencies.

```sh
rustup target add wasm32-unknown-unknown
cargo test --release
cargo build --release --lib --target wasm32-unknown-unknown
cp target/wasm32-unknown-unknown/release/batchat.wasm dist/
node tests/check.mjs
node tests/parity.mjs
```

Run `node tools/reproduce.mjs` from the root to fetch the two pinned inputs and regenerate the derived measurements. The specialized reader checks the input hashes and handles only the referenced RDS layout. The JavaScript fallback matches the Rust PCM within the tolerance in the parity test.

To include the movie locally, extract the Film artifact, put **batchat.mp4** and **film.vtt** in **dist/** and **poster.jpg** in **dist/assets/**. Run `node tools/bundle.mjs` to create **release/BatChat.html**. To serve the website locally, run `python3 -m http.server 8000 --directory dist`. A static host can serve the contents of the Website artifact directly.

## Film production

*A voice in the leaves* is a narrated 4:5 science short. Original AI wildlife illustrations set the scene. The rendered listening sequences use Fourier spectra of the actual synthetic waveforms. A procedural stereo score drops out for the two calls. The narrator is a synthesized British English voice from Kokoro. The script, score, timing, captions and graphics are in **film/**. The [Film workflow](.github/workflows/film.yml) renders and decodes the MP4, then checks both stream durations. It has read-only repository permissions.

For a new cut, run **Film** first. In **Lab**, enter that film run ID when starting a manual build. Neither workflow pushes to a branch. Data and third-party components retain their original terms.

## Next scientific test

A controlled study with a qualified bat research group could compare natural, synthetic, time-shifted and silent stimuli. Define orientation and roost choice before testing, blind the behavioral scoring, hold out callers and account for repeated animals. A reliable difference in behavior would address one specific signal function. Free-form translation would require much stronger evidence.
