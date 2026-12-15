"""Make the raw takes of the library with Magenta RealTime 2 (JAX).

Usage: python -m aula_ost.generate OUT [TRACK | TRACK:INSTRUMENT ...]

For each track (all, or the tracks named), each instrument (all, or the one named) and each take, it writes
OUT/raw/<name>.npy (`stem_name` of library.py: `pulse-0` for track 0, `minor-94-pulse-0` for the
others): 19 bars of 48 kHz stereo float32. The model files must be in $MAGENTA_HOME (README.md). The same machine and the
same backend give the same music for the same seed, but the bytes can differ by a small step.
"""
import hashlib
import os
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from magenta_rt import MagentaRT2Jax
from magenta_rt.config import DRUM_PIANOROLL, MUSICCOCA, PIANOROLL_WITH_ONSETS

from . import library as lib


def main():
    out = os.path.join(sys.argv[1], "raw")
    only = set(sys.argv[2:])
    os.makedirs(out, exist_ok=True)
    mrt = MagentaRT2Jax(size=lib.MODEL, cfg_scales=lib.CFG)
    spec = jax.ShapeDtypeStruct([mrt._num_channels], jnp.int32)

    def initial_state(seed):
        # The streaming state holds the sampling key: a new key gives a new take.
        rngs = {"params": jax.random.PRNGKey(42), "random": jax.random.PRNGKey(seed)}
        return mrt._sampler.apply(mrt._params, 1, spec, constants={}, training=False, rngs=rngs,
                                  method=mrt._sampler.get_initial_state)

    for track in lib.TRACKS:
        if only and not any(o.split(":")[0] == track["name"] for o in only):
            continue
        progression = track["progression"]
        for inst in lib.INSTRUMENTS:
            if only and track["name"] not in only and f"{track['name']}:{inst['name']}" not in only:
                continue
            style = mrt.embed_style(track["prompts"][inst["name"]], use_mapper=True)
            for take in range(inst["takes"]):
                seed = inst["seed_base"] + track["seed_offset"] + take
                state = jax.jit(lambda s=seed: initial_state(s))()
                parts = []
                t0 = time.time()
                for bar in range(lib.BARS):
                    for roll, frames in inst["plan"](track, progression[bar % len(progression)]):
                        cond = {MUSICCOCA.key: style, PIANOROLL_WITH_ONSETS.key: roll, DRUM_PIANOROLL.key: [0]}
                        wav, state = mrt.generate(conditioning=cond, frames=frames, state=state)
                        parts.append(wav.samples)
                x = np.concatenate(parts, axis=0).astype(np.float32)
                name = lib.stem_name(track, inst, take)
                np.save(os.path.join(out, f"{name}.npy"), x)
                print(f"{name}: {len(x) / 48000:.2f} s in {time.time() - t0:.0f} s, "
                      f"sha256 {hashlib.sha256(x.tobytes()).hexdigest()[:12]}", flush=True)


if __name__ == "__main__":
    main()
