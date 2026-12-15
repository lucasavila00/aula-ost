# aula-ost

The music of [aula](https://github.com/lucasavila00/aula): the stem library of its music bed, and the code that makes it.

aula plays a quiet music bed under the narration of a video. The library has tracks. A track has its own key, tempo, chords and loop length, and takes of each instrument. A bed is one take of each instrument of one track: all takes of a track follow the same grid, so any choice of takes of one track plays together. A project sets `music: { seed: "…" }`, and the seed picks one take of each instrument. aula mixes the bed in its engine: low under the speech, up in the pauses and on the cards.

The stems are made with [Magenta RealTime 2](https://huggingface.co/google/magenta-realtime-2) (the 230M `mrt2_small` model). They are not in git. aula pins each stem by its path and SHA-256, and loads it from `https://aula.lucasavila.com/aula-ost/stems/<sha256>/<file>`.

## The library

The tracks of v0.2.0:

| Track | Key and chords | Tempo | Loop | Files |
| --- | --- | --- | --- | --- |
| 0 `major-107` | D major, I–V–vi–IV (D, A, Bm, G) | 107.14 BPM: an eighth note is 7 codec frames (0.28 s) | 16 bars, 35.84 s, 860,160 samples | `pulse-0.wav` … (the stems of v0.1.0, unchanged) |
| 1 `minor-94` | E minor, i–VI–III–VII (Em, C, G, D) | 93.75 BPM: an eighth note is 8 codec frames (0.32 s) | 16 bars, 40.96 s, 983,040 samples | `minor-94-pulse-0.wav` … |
| 2 `major-125` | F major, I–vi–IV–V (F, Dm, Bb, C) | 125 BPM: an eighth note is 6 codec frames (0.24 s) | 16 bars, 30.72 s, 737,280 samples | `major-125-pulse-0.wav` … |

The tempo of a track is a whole number of codec frames (40 ms) for each eighth note, so the notes fall on frames: 90 and 120 BPM are not possible, 93.75 and 125 are the nearest.

| | |
| --- | --- |
| Chords | one chord for each bar, the 4 chords of the track in a cycle |
| Format | WAV, mono, 16-bit PCM, 24,000 samples a second (the rate of aula's narration) |
| Instruments | `pulse` (a plucked arpeggio in eighth notes), `piano` (chords on beats 1 and 3), `pad` (held chords), `bass` (root and fifth) |
| Takes | 4 of each instrument in each track: 4 × 4 × 4 × 4 = 256 beds for each track |

`aula_ost/library.py` has the full definition: the tracks, the notes of each chord, the patterns, the prompts of each track, the seeds and the levels.

### How a take is made

1. The prompt of the instrument goes to MusicCoCa, the style model of Magenta RealTime 2.
2. The notes of each bar go to the model as its notes input: a 128-pitch piano roll at 25 frames a second, with an onset on the first frame of each note. So every take has the same chords on the same frames. Drums are off.
3. Each take has its own sampling seed. The model makes 19 bars: 2 bars of lead-in, the 16 bars of the loop, and 1 bar of tail.
4. `build` averages the two channels, resamples to 24 kHz, and cuts the loop. The first 0.5 s of the loop is an equal-power crossfade with the tail, so the loop has no seam. All takes of one instrument get the same RMS level: in track 0, the loudest of them peaks at -3 dBFS; in the other tracks, they get the level of track 0, or less if the loudest would peak over -3 dBFS. Then the `gainDb` of the instrument in the track has the difference added, so the track plays at the level of track 0.

## The manifest

Each release has `manifest.json`:

```json
{
  "library": "aula-ost",
  "version": "0.2.0",
  "sampleRate": 24000,
  "instruments": [{ "name": "pulse", "gainDb": -10, "duckDb": -15 }],
  "tracks": [
    {
      "name": "major-107",
      "key": "D major",
      "bpm": 107.14,
      "chords": ["D", "A", "Bm", "G"],
      "loopSamples": 860160,
      "barSamples": 53760,
      "instruments": [
        {
          "name": "pulse",
          "gainDb": -10,
          "prompt": "…",
          "takes": [{ "path": "pulse-0.wav", "bytes": 1720364, "sha256": "…" }]
        }
      ]
    }
  ],
  "model": "Magenta RealTime 2 (mrt2_small)",
  "credit": "Music made with Magenta RealTime 2 (Google)"
}
```

- `instruments` is in the order that aula uses to pick the takes. The `instruments` of each track are in the same order.
- `gainDb` is the level of the instrument relative to the others. aula adds it to the level of each stem. The `gainDb` of an instrument in a track is the same, plus the dB that its stems are under the RMS level of track 0 (`build`): its stems have sharper peaks, and are quieter in their files to keep their peaks at -3 dBFS.
- `duckDb` is a change under the speech of a paragraph. Since aula#785, aula does not use it: the engine has one level and one duck for every bed (`crates/aula-engine/src/music.rs` in aula). `aula_ost.demo` still uses it.
- `SHA256SUMS` has the SHA-256 of each file of the release.

## Make the library

You need [uv](https://docs.astral.sh/uv/), and about 2.4 GB for the model files. An NVIDIA GPU is fast (about 20 s for each take on an RTX 2070). A CPU works too, at about 0.1 times real time (about 7 minutes for each take).

```bash
uv sync --extra cuda            # or `uv sync` for the CPU
export MAGENTA_HOME="$PWD/magenta_home"
uv run mrt models init           # MusicCoCa and SpectroStream
uv run mrt checkpoints download mrt2_small

uv run python -m aula_ost.generate out minor-94 major-125   # out/raw/<file>.npy (no track named: all)
uv run python -m aula_ost.build out           # out/library/: the stems, manifest.json, SHA256SUMS
uv run python -m aula_ost.demo out minor-94 0 1 2 3   # out/demo/: a demo mix of one bed, for listening
```

`generate` with the names of tracks makes only their takes. With no raw take of track 0, `build` keeps the stems of track 0 that are in `out/library/`: put the stems of v0.1.0 there first (from `https://aula.lucasavila.com/aula-ost/stems/<sha256>/<file>`, with the SHA-256 of `stems/files.json`).

Use `JAX_PLATFORMS=cpu` to run on the CPU when a GPU is there. Two runs of the same seed give the same music, but not always the same bytes: on an RTX 2070, two runs differed by at most 1 step of a 16-bit sample (more than 80 dB down). Another GPU or the CPU can differ more. The release is the record, so aula pins the files of the release, not the generator.

## Publish a release

1. Change `aula_ost/library.py` (a new track, a take count, an instrument, a level) and set a new `VERSION`.
2. Make the library (above), and listen to the demos.
3. Upload each new stem to the R2 bucket `aula-assets` at `aula-ost/stems/<sha256>/<file>`, with an immutable cache header. Never overwrite or delete a stem there: a published aula version pins it.

   ```bash
   rclone copyto out/library/$FILE r2-assets:aula-assets/aula-ost/stems/$SHA/$FILE \
     --header-upload "Cache-Control: public, max-age=31536000, immutable" \
     --header-upload "Content-Type: audio/wav"
   curl -s https://aula.lucasavila.com/aula-ost/stems/$SHA/$FILE | sha256sum   # the same $SHA
   ```

4. In aula, set the paths, sizes and SHA-256 of the new stems in `MUSIC_LIBRARY` (`packages/aula-music/src/music.ts`). The bed of a seed can change with a new library.

Never commit audio or model files to git.

## License

The code is licensed under Apache 2.0 ([LICENSE](LICENSE)). The stems were made with Magenta RealTime 2: its code is Apache 2.0, and its weights are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Google claims no rights in the outputs. [NOTICE](NOTICE) has the attribution. Credit: "Music made with Magenta RealTime 2 (Google)".
