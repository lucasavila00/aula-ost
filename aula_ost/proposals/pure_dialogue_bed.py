"""Proposal: Pure Dialogue Bed.

A quiet music bed for heavy narration, technical explanations, and dense
interviews. No percussion. No melody. Only slow pads and soft bass.

This file is a proposal in the same shape as aula_ost/library.py. It is not
wired into generate or build yet. No audio is made from it until a later
change adopts it.
"""

VERSION = "0.2.0-proposal"

FRAME_RATE = 25
EIGHTH = 7
BAR = 8 * EIGHTH
LEAD_BARS = 2
LOOP_BARS = 16
TAIL_BARS = 1
BARS = LEAD_BARS + LOOP_BARS + TAIL_BARS

SAMPLE_RATE = 24_000
LOOP_SAMPLES = LOOP_BARS * BAR * SAMPLE_RATE // FRAME_RATE
SEAM_SECONDS = 0.5

# Set name and short description for aula / release notes.
SET_NAME = "pure-dialogue-bed"
SET_DESCRIPTION = (
    "Quiet dialogue bed: warm analog pads and deep sub-bass, very slow "
    "harmony, no percussion, no melody. For heavy narration and dense talk."
)

KEY = "D major"
PROGRESSION = ["D", "A", "Bm", "G"]

# MIDI notes: bass (root and fifth), pad only. No pulse or piano.
CHORDS = {
    "D": {"bass": [38, 45], "pad": [50, 54, 57, 62]},
    "A": {"bass": [45, 52], "pad": [52, 57, 61, 64]},
    "Bm": {"bass": [47, 54], "pad": [50, 54, 59, 62]},
    "G": {"bass": [43, 50], "pad": [50, 55, 59, 62]},
}


def _roll(on=(), onset=()):
    r = [0] * 128
    for n in on:
        r[n] = 1
    for n in onset:
        r[n] = 2
    return r


def _held(notes, frames):
    return [(_roll(onset=notes), 1), (_roll(on=notes), frames - 1)]


def plan_pad(chord):
    return _held(CHORDS[chord]["pad"], BAR)


def plan_bass(chord):
    return _held(CHORDS[chord]["bass"], BAR)


# Instruments of this set, same fields as aula_ost/library.py.
# Variety is in prompt mood and texture; all stay quiet dialogue beds.
INSTRUMENTS = [
    {
        "name": "pad-warm",
        "prompt": (
            "warm analog synth pad, soft low-pass filter, ultra-slow harmonic "
            "movement, wide stereo field, quiet dialogue bed, no percussion, "
            "no melody"
        ),
        "plan": plan_pad,
        "takes": 4,
        "seed_base": 5000,
        "gain_db": -14.0,
        "duck_db": -14.0,
    },
    {
        "name": "pad-cool",
        "prompt": (
            "cool dark synth pad, soft low-pass filter, slow drifting chords, "
            "wide stereo field, quiet under speech, no percussion, no melody"
        ),
        "plan": plan_pad,
        "takes": 4,
        "seed_base": 5100,
        "gain_db": -14.0,
        "duck_db": -14.0,
    },
    {
        "name": "pad-air",
        "prompt": (
            "airy high synth pad, very soft, thin texture, slow held tones, "
            "wide stereo field, quiet dialogue bed, no percussion, no melody"
        ),
        "plan": plan_pad,
        "takes": 4,
        "seed_base": 5200,
        "gain_db": -16.0,
        "duck_db": -14.0,
    },
    {
        "name": "bass-deep",
        "prompt": (
            "deep sub-bass drone, smooth analog, calm, quiet under narration, "
            "no percussion, no melody"
        ),
        "plan": plan_bass,
        "takes": 4,
        "seed_base": 6000,
        "gain_db": -14.0,
        "duck_db": -12.0,
    },
    {
        "name": "bass-soft",
        "prompt": (
            "soft low synth bass, warm round tone, slow held notes, calm "
            "dialogue bed, no percussion, no melody"
        ),
        "plan": plan_bass,
        "takes": 4,
        "seed_base": 6100,
        "gain_db": -13.0,
        "duck_db": -12.0,
    },
]

MODEL = "mrt2_small"
CFG = {"musiccoca": 3.0, "notes": 3.0, "drums": 1.0}
