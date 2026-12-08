# aula-ost

The music of [aula](https://github.com/lucasavila00/aula): the stem library of its music bed, and the code that makes it.

aula plays a quiet music bed under the narration of a video. A bed is one take of each instrument of this library. All takes have the same key, tempo, chords and loop length, so any choice of takes plays together. A project sets `music: { seed: "…" }`, and the seed picks one take of each instrument. aula mixes the bed in its engine: low under the speech, up in the pauses and on the cards.

The stems are made with [Magenta RealTime 2](https://huggingface.co/google/magenta-realtime-2) (the 230M `mrt2_small` model). They are not in git. Each version of the library is a release of this repository, and aula pins one release by URL and SHA-256.

## The library

| | |
| --- | --- |
| Key and chords | D major, I–V–vi–IV (D, A, Bm, G), one chord for each bar |
| Tempo | 107.14 BPM: an eighth note is 7 codec frames (0.28 s), a bar is 2.24 s |
| Loop | 16 bars, 35.84 s, 860,160 samples |
| Format | WAV, mono, 16-bit PCM, 24,000 samples a second (the rate of aula's narration) |
| Instruments | `pulse` (a plucked arpeggio in eighth notes), `piano` (chords on beats 1 and 3), `pad` (held chords), `bass` (root and fifth) |
| Takes | 4 of each instrument: 4 × 4 × 4 × 4 = 256 beds |

`aula_ost/library.py` has the full definition: the notes of each chord, the patterns, the prompts, the seeds and the levels.

### How a take is made

1. The prompt of the instrument goes to MusicCoCa, the style model of Magenta RealTime 2.
2. The notes of each bar go to the model as its notes input: a 128-pitch piano roll at 25 frames a second, with an onset on the first frame of each note. So every take has the same chords on the same frames. Drums are off.
3. Each take has its own sampling seed. The model makes 19 bars: 2 bars of lead-in, the 16 bars of the loop, and 1 bar of tail.
4. `build` averages the two channels, resamples to 24 kHz, and cuts the loop. The first 0.5 s of the loop is an equal-power crossfade with the tail, so the loop has no seam. All takes of one instrument get the same RMS level.

## The manifest

Each release has `manifest.json`:

```json
{
  "library": "aula-ost",
  "version": "0.1.0",
  "sampleRate": 24000,
  "loopSamples": 860160,
  "barSamples": 53760,
  "bpm": 107.14,
  "key": "D major",
  "chords": ["D", "A", "Bm", "G"],
  "instruments": [
    {
      "name": "pulse",
      "gainDb": -10,
      "duckDb": -15,
      "prompt": "…",
      "takes": [{ "path": "pulse-0.wav", "bytes": 1720364, "sha256": "…" }]
    }
  ],
  "model": "Magenta RealTime 2 (mrt2_small)",
  "credit": "Music made with Magenta RealTime 2 (Google)"
}
```

- `instruments` is in the order that aula uses to pick the takes.
- `gainDb` is the level of the instrument relative to the others. aula adds it to the level of each stem.
- `duckDb` is a change under the speech of a paragraph. Since aula#785, aula does not use it: the engine has one level and one duck for every bed (`crates/aula-engine/src/music.rs` in aula). `aula_ost.demo` still uses it.
- `SHA256SUMS` has the SHA-256 of each file of the release.

## Make the library

You need [uv](https://docs.astral.sh/uv/), and about 2.4 GB for the model files. An NVIDIA GPU is fast (about 20 s for each take on an RTX 2070). A CPU works too, at about 0.1 times real time (about 7 minutes for each take).

```bash
uv sync --extra cuda            # or `uv sync` for the CPU
export MAGENTA_HOME="$PWD/magenta_home"
uv run mrt models init           # MusicCoCa and SpectroStream
uv run mrt checkpoints download mrt2_small

uv run python -m aula_ost.generate out        # out/raw/<instrument>-<take>.npy
uv run python -m aula_ost.build out           # out/library/: the stems, manifest.json, SHA256SUMS
uv run python -m aula_ost.demo out 0 1 2 3    # out/demo/: a demo mix of one bed, for listening
```

Use `JAX_PLATFORMS=cpu` to run on the CPU when a GPU is there. Two runs of the same seed give the same music, but not always the same bytes: on an RTX 2070, two runs differed by at most 1 step of a 16-bit sample (more than 80 dB down). Another GPU or the CPU can differ more. The release is the record, so aula pins the files of the release, not the generator.

## Publish a release

1. Change `aula_ost/library.py` (a new take count, an instrument, a level) and set a new `VERSION`. Merge the change.
2. On the merged commit of `main`, make the library (above), and listen to the demos.
3. Make the release with the tag `v<VERSION>`, on that commit:

   ```bash
   gh release create v0.1.0 --target main out/library/*.wav out/library/manifest.json out/library/SHA256SUMS
   ```

4. Add each new stem to `stems/files.json` (name, URL, bytes, SHA-256). Keep the old entries. After the merge, the Pages workflow serves each stem at `https://lucasavila00.github.io/aula-ost/stems/<sha256>/<file>`, with `LICENSE` and `NOTICE` in `stems/`. aula loads the stems from there.
5. In aula, set the new release and the values of `manifest.json` in `MUSIC_LIBRARY` (`packages/aula-narration/src/music.ts`). The bed of a seed can change with a new library.

Never commit audio or model files to git.

## License

The code is licensed under Apache 2.0 ([LICENSE](LICENSE)). The stems were made with Magenta RealTime 2: its code is Apache 2.0, and its weights are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Google claims no rights in the outputs. [NOTICE](NOTICE) has the attribution. Credit: "Music made with Magenta RealTime 2 (Google)".
