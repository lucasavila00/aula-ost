"""A demo mix of one bed from the library, for listening: 72 s with a fake narration timeline.

Usage: python -m aula_ost.demo OUT TRACK TAKE TAKE ... (the name of a track, and one take for
each instrument, in the order of the manifest)

It writes OUT/demo/<track>-<takes>.wav (24 kHz mono). The levels are the manifest's: `gainDb` in the
pauses, and `duckDb` more under the fake speech, with a 0.3 s ramp down and a 0.8 s ramp up, as
aula mixes them. There is no voice in it.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

SPEECH = [(12, 18), (19, 26), (27, 33), (44.5, 52), (53, 60), (61, 66)]
SECONDS = 72


def main():
    root, name, picks = sys.argv[1], sys.argv[2], [int(t) for t in sys.argv[3:]]
    manifest = json.load(open(os.path.join(root, "library", "manifest.json")))
    track = next(t for t in manifest["tracks"] if t["name"] == name)
    rate = manifest["sampleRate"]
    n = SECONDS * rate
    t = np.arange(n) / rate
    mix = np.zeros(n)
    names = [name]
    for inst, stems, take in zip(manifest["instruments"], track["instruments"], picks):
        x, _ = sf.read(os.path.join(root, "library", stems["takes"][take]["path"]))
        x = np.tile(x, -(-n // len(x)))[:n]
        pts = [(0, 0)]
        for s, e in SPEECH:
            pts += [(s - 0.3, 0), (s, inst["duckDb"]), (e, inst["duckDb"]), (e + 0.8, 0)]
        duck = np.interp(t, [p[0] for p in pts + [(SECONDS, 0)]], [p[1] for p in pts + [(SECONDS, 0)]])
        mix += x * 10 ** ((inst["gainDb"] + duck) / 20)
        names.append(f"{inst['name']}{take}")
    mix *= np.clip(t / 1.0, 0, 1) * np.clip((SECONDS - t) / 3.0, 0, 1)
    os.makedirs(os.path.join(root, "demo"), exist_ok=True)
    path = os.path.join(root, "demo", "-".join(names) + ".wav")
    sf.write(path, mix, rate, subtype="PCM_16")
    print(path, f"peak {np.abs(mix).max():.3f}")


if __name__ == "__main__":
    main()
