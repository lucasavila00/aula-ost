"""Make the library from the raw takes: the stems, manifest.json and SHA256SUMS.

Usage: python -m aula_ost.build OUT

It reads OUT/raw/ and writes OUT/library/:
- <instrument>-<take>.wav: the loop of the take, mono 16-bit PCM at 24 kHz, exactly
  LOOP_SAMPLES samples. The channels are averaged, then resampled with a fixed filter
  (resample_poly, 48 kHz to 24 kHz). The loop is bars 2 to 18; its first SEAM_SECONDS are an
  equal-power crossfade with the tail, so the end of the loop goes on into its start.
  All takes of one instrument have the same RMS level, and the loudest peak of them is -3 dBFS.
- manifest.json: the library (README.md has the format).
- SHA256SUMS: the SHA-256 of each file, as `sha256sum` writes it.
"""
import hashlib
import json
import os
import sys

import numpy as np
from scipy.signal import resample_poly

from . import library as lib

BAR_SAMPLES = lib.BAR * lib.SAMPLE_RATE // lib.FRAME_RATE


def loop(x):
    a = lib.LEAD_BARS * BAR_SAMPLES
    b = a + lib.LOOP_SAMPLES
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


def main():
    root = sys.argv[1]
    out = os.path.join(root, "library")
    os.makedirs(out, exist_ok=True)
    sums = []
    instruments = []
    for inst in lib.INSTRUMENTS:
        loops = []
        for take in range(inst["takes"]):
            raw = np.load(os.path.join(root, "raw", f"{inst['name']}-{take}.npy")).astype(np.float64)
            loops.append(loop(resample_poly(raw.mean(axis=1), 1, 2)))
        level = min(10 ** (-3 / 20) / np.abs(x).max() * rms(x) for x in loops)
        takes = []
        for take, x in enumerate(loops):
            assert len(x) == lib.LOOP_SAMPLES, len(x)
            data = wav_bytes(pcm16(x * (level / rms(x))))
            name = f"{inst['name']}-{take}.wav"
            with open(os.path.join(out, name), "wb") as f:
                f.write(data)
            sha = hashlib.sha256(data).hexdigest()
            takes.append({"path": name, "bytes": len(data), "sha256": sha})
            sums.append(f"{sha}  {name}")
        instruments.append({
            "name": inst["name"],
            "gainDb": inst["gain_db"],
            "duckDb": inst["duck_db"],
            "prompt": inst["prompt"],
            "takes": takes,
        })
    manifest = {
        "library": "aula-ost",
        "version": lib.VERSION,
        "sampleRate": lib.SAMPLE_RATE,
        "loopSamples": lib.LOOP_SAMPLES,
        "barSamples": BAR_SAMPLES,
        "bpm": round(60 * lib.FRAME_RATE / (2 * lib.EIGHTH), 2),
        "key": lib.KEY,
        "chords": lib.PROGRESSION,
        "instruments": instruments,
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
