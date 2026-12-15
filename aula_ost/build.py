"""Make the library from the raw takes: the stems, manifest.json and SHA256SUMS.

Usage: python -m aula_ost.build OUT

It reads OUT/raw/ and writes OUT/library/:
- <name>.wav (`stem_name` of library.py): the loop of the take, mono 16-bit PCM at 24 kHz,
  exactly the loop length of its track. The channels are averaged, then resampled with a fixed
  filter (resample_poly, 48 kHz to 24 kHz). The loop is bars 2 to 18; its first SEAM_SECONDS are
  an equal-power crossfade with the tail, so the end of the loop goes on into its start.
- manifest.json: the library (README.md has the format).
- SHA256SUMS: the SHA-256 of each file, as `sha256sum` writes it.

The levels: in track 0, all takes of one instrument have the same RMS level, and the loudest
peak of them is -3 dBFS. In the other tracks, the takes of an instrument have the RMS level of
the instrument in track 0, or less if the loudest peak would pass -3 dBFS. A take with sharper
peaks than track 0 is then quieter in its file: the `gainDb` of the instrument in the track (the
manifest) has the difference added, so every track plays at the RMS level of track 0.

Track 0 is the library of v0.1.0. With no raw take of track 0 in OUT/raw/, it keeps the stems of
track 0 that are in OUT/library/ (the stems of v0.1.0, downloaded) as they are.
"""
import hashlib
import json
import os
import sys

import numpy as np
from scipy.signal import resample_poly

from . import library as lib

PEAK = 10 ** (-3 / 20)


def loop(x, track):
    a = lib.LEAD_BARS * lib.bar_samples(track)
    b = a + lib.loop_samples(track)
    xf = round(lib.SEAM_SECONDS * lib.SAMPLE_RATE)
    body = x[a:b].copy()
    t = np.linspace(0.0, np.pi / 2, xf)
    body[:xf] = x[a:a + xf] * np.sin(t) + x[b:b + xf] * np.cos(t)
    return body


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def pcm16(x):
    return np.round(np.clip(x, -1.0, 1.0) * 32767.0).astype("<i2")


def wav_bytes(samples):
    data = samples.tobytes()
    header = b"RIFF" + (36 + len(data)).to_bytes(4, "little") + b"WAVE"
    header += b"fmt " + (16).to_bytes(4, "little") + (1).to_bytes(2, "little") + (1).to_bytes(2, "little")
    header += lib.SAMPLE_RATE.to_bytes(4, "little") + (lib.SAMPLE_RATE * 2).to_bytes(4, "little")
    header += (2).to_bytes(2, "little") + (16).to_bytes(2, "little")
    header += b"data" + len(data).to_bytes(4, "little")
    return header + data


def wav_samples(data):
    """The samples of a WAV file that `wav_bytes` wrote, from -1 to 1."""
    assert data[36:40] == b"data", "not a stem of this library"
    return np.frombuffer(data[44:], dtype="<i2").astype(np.float64) / 32767.0


def main():
    root = sys.argv[1]
    out = os.path.join(root, "library")
    os.makedirs(out, exist_ok=True)
    sums = []
    tracks = []
    reference = {}  # the RMS level of each instrument in track 0
    for track in lib.TRACKS:
        first = track is lib.TRACKS[0]
        instruments = []
        for inst in lib.INSTRUMENTS:
            names = [lib.stem_name(track, inst, take) for take in range(inst["takes"])]
            raws = [os.path.join(root, "raw", f"{name}.npy") for name in names]
            makeup = 0.0  # dB under the RMS level of track 0
            if first and not os.path.exists(raws[0]):
                # Keep the stems of v0.1.0.
                files = []
                for name in names:
                    with open(os.path.join(out, f"{name}.wav"), "rb") as f:
                        files.append(f.read())
                reference[inst["name"]] = rms(wav_samples(files[0]))
            else:
                loops = []
                for path in raws:
                    raw = np.load(path).astype(np.float64)
                    loops.append(loop(resample_poly(raw.mean(axis=1), 1, 2), track))
                level = min(PEAK / np.abs(x).max() * rms(x) for x in loops)
                if first:
                    reference[inst["name"]] = level
                else:
                    makeup = max(0.0, 20 * np.log10(reference[inst["name"]] / level))
                    level = min(level, reference[inst["name"]])
                files = []
                for x in loops:
                    assert len(x) == lib.loop_samples(track), len(x)
                    files.append(wav_bytes(pcm16(x * (level / rms(x)))))
            takes = []
            for name, data in zip(names, files):
                path = f"{name}.wav"
                with open(os.path.join(out, path), "wb") as f:
                    f.write(data)
                sha = hashlib.sha256(data).hexdigest()
                takes.append({"path": path, "bytes": len(data), "sha256": sha})
                sums.append(f"{sha}  {path}")
                print(f"{path}: RMS {20 * np.log10(rms(wav_samples(data))):.2f} dBFS, "
                      f"peak {20 * np.log10(np.abs(wav_samples(data)).max()):.2f} dBFS", flush=True)
            instruments.append({
                "name": inst["name"],
                "gainDb": round(inst["gain_db"] + makeup, 2),
                "prompt": track["prompts"][inst["name"]],
                "takes": takes,
            })
        tracks.append({
            "name": track["name"],
            "key": track["key"],
            "bpm": lib.bpm(track),
            "chords": track["progression"],
            "loopSamples": lib.loop_samples(track),
            "barSamples": lib.bar_samples(track),
            "instruments": instruments,
        })
    manifest = {
        "library": "aula-ost",
        "version": lib.VERSION,
        "sampleRate": lib.SAMPLE_RATE,
        "instruments": [
            {"name": inst["name"], "gainDb": inst["gain_db"], "duckDb": inst["duck_db"]} for inst in lib.INSTRUMENTS
        ],
        "tracks": tracks,
        "model": f"Magenta RealTime 2 ({lib.MODEL})",
        "credit": "Music made with Magenta RealTime 2 (Google)",
    }
    data = (json.dumps(manifest, indent=2) + "\n").encode()
    with open(os.path.join(out, "manifest.json"), "wb") as f:
        f.write(data)
    sums.append(f"{hashlib.sha256(data).hexdigest()}  manifest.json")
    with open(os.path.join(out, "SHA256SUMS"), "w") as f:
        f.write("\n".join(sums) + "\n")
    print("\n".join(sums))


if __name__ == "__main__":
    main()
