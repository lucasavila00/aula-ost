"""Proposal: Pure Dialogue Bed.

A quiet music set for heavy narration, technical explanations, and dense
interviews. No percussion. No melody. Only slow pads and soft bass.

This file is a proposal. It uses the same instrument fields as
aula_ost/library.py (name, prompt, plan, takes, seed_base, gain_db, duck_db).
It is not wired into generate or build yet. No audio is made from it until a
later change adopts it.

Each entry is one full bed (its own key and chords). Pick one entry per
project; do not mix entries. Within one entry, any take of each instrument
plays together, as in the main library.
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

SET_NAME = "pure-dialogue-bed"
SET_DESCRIPTION = (
    "Quiet dialogue beds: warm analog pads and deep sub-bass, very slow "
    "harmony, no percussion, no melody. For heavy narration and dense talk."
)

MODEL = "mrt2_small"
CFG = {"musiccoca": 3.0, "notes": 3.0, "drums": 1.0}


def _roll(on=(), onset=()):
    r = [0] * 128
    for n in on:
        r[n] = 1
    for n in onset:
        r[n] = 2
    return r


def _held(notes, frames):
    return [(_roll(onset=notes), 1), (_roll(on=notes), frames - 1)]


def _make_plans(chords):
    def plan_pad(chord):
        return _held(chords[chord]["pad"], BAR)

    def plan_bass(chord):
        return _held(chords[chord]["bass"], BAR)

    return plan_pad, plan_bass


# Entry 1: D major, warm and soft.
_D_CHORDS = {
    "D": {"bass": [38, 45], "pad": [50, 54, 57, 62]},
    "A": {"bass": [45, 52], "pad": [52, 57, 61, 64]},
    "Bm": {"bass": [47, 54], "pad": [50, 54, 59, 62]},
    "G": {"bass": [43, 50], "pad": [50, 55, 59, 62]},
}
_plan_pad_d, _plan_bass_d = _make_plans(_D_CHORDS)

# Entry 2: A minor, cool and dark.
_AM_CHORDS = {
    "Am": {"bass": [33, 40], "pad": [45, 48, 52, 57]},
    "F": {"bass": [29, 36], "pad": [41, 45, 48, 53]},
    "C": {"bass": [36, 43], "pad": [48, 52, 55, 60]},
    "G": {"bass": [31, 38], "pad": [43, 47, 50, 55]},
}
_plan_pad_am, _plan_bass_am = _make_plans(_AM_CHORDS)

# Entry 3: F major, open and airy.
_F_CHORDS = {
    "F": {"bass": [29, 36], "pad": [41, 45, 48, 53]},
    "C": {"bass": [36, 43], "pad": [48, 52, 55, 60]},
    "Dm": {"bass": [38, 45], "pad": [50, 53, 57, 62]},
    "Bb": {"bass": [34, 41], "pad": [46, 50, 53, 58]},
}
_plan_pad_f, _plan_bass_f = _make_plans(_F_CHORDS)

# Entry 4: E minor, deep and still.
_EM_CHORDS = {
    "Em": {"bass": [28, 35], "pad": [40, 43, 47, 52]},
    "C": {"bass": [36, 43], "pad": [48, 52, 55, 60]},
    "G": {"bass": [31, 38], "pad": [43, 47, 50, 55]},
    "D": {"bass": [26, 33], "pad": [38, 42, 45, 50]},
}
_plan_pad_em, _plan_bass_em = _make_plans(_EM_CHORDS)

ENTRIES = [
    {
        "name": "warm-d-major",
        "description": "Warm D major bed. Soft analog pad and deep sub-bass.",
        "key": "D major",
        "progression": ["D", "A", "Bm", "G"],
        "chords": _D_CHORDS,
        "instruments": [
            {
                "name": "pad",
                "prompt": (
                    "warm analog synth pad, soft low-pass filter, ultra-slow "
                    "harmonic movement, wide stereo field, quiet dialogue bed, "
                    "no percussion, no melody"
                ),
                "plan": _plan_pad_d,
                "takes": 4,
                "seed_base": 5000,
                "gain_db": -14.0,
                "duck_db": -14.0,
            },
            {
                "name": "bass",
                "prompt": (
                    "deep sub-bass drone, smooth analog, calm, quiet under "
                    "narration, no percussion, no melody"
                ),
                "plan": _plan_bass_d,
                "takes": 4,
                "seed_base": 6000,
                "gain_db": -14.0,
                "duck_db": -12.0,
            },
        ],
    },
    {
        "name": "cool-a-minor",
        "description": "Cool A minor bed. Dark pad and soft low bass.",
        "key": "A minor",
        "progression": ["Am", "F", "C", "G"],
        "chords": _AM_CHORDS,
        "instruments": [
            {
                "name": "pad",
                "prompt": (
                    "cool dark synth pad, soft low-pass filter, slow drifting "
                    "chords, wide stereo field, quiet under speech, no "
                    "percussion, no melody"
                ),
                "plan": _plan_pad_am,
                "takes": 4,
                "seed_base": 5100,
                "gain_db": -14.0,
                "duck_db": -14.0,
            },
            {
                "name": "bass",
                "prompt": (
                    "soft low synth bass, dark round tone, slow held notes, "
                    "calm dialogue bed, no percussion, no melody"
                ),
                "plan": _plan_bass_am,
                "takes": 4,
                "seed_base": 6100,
                "gain_db": -13.0,
                "duck_db": -12.0,
            },
        ],
    },
    {
        "name": "airy-f-major",
        "description": "Airy F major bed. Thin high pad and light bass.",
        "key": "F major",
        "progression": ["F", "C", "Dm", "Bb"],
        "chords": _F_CHORDS,
        "instruments": [
            {
                "name": "pad",
                "prompt": (
                    "airy high synth pad, very soft, thin texture, slow held "
                    "tones, wide stereo field, quiet dialogue bed, no "
                    "percussion, no melody"
                ),
                "plan": _plan_pad_f,
                "takes": 4,
                "seed_base": 5200,
                "gain_db": -16.0,
                "duck_db": -14.0,
            },
            {
                "name": "bass",
                "prompt": (
                    "light soft synth bass, warm and quiet, slow held root "
                    "notes, calm under speech, no percussion, no melody"
                ),
                "plan": _plan_bass_f,
                "takes": 4,
                "seed_base": 6200,
                "gain_db": -15.0,
                "duck_db": -12.0,
            },
        ],
    },
    {
        "name": "still-e-minor",
        "description": "Still E minor bed. Deep drone pad and sub-bass.",
        "key": "E minor",
        "progression": ["Em", "C", "G", "D"],
        "chords": _EM_CHORDS,
        "instruments": [
            {
                "name": "pad",
                "prompt": (
                    "deep still synth pad drone, soft low-pass filter, almost "
                    "no movement, wide stereo field, quiet under dense talk, "
                    "no percussion, no melody"
                ),
                "plan": _plan_pad_em,
                "takes": 4,
                "seed_base": 5300,
                "gain_db": -15.0,
                "duck_db": -14.0,
            },
            {
                "name": "bass",
                "prompt": (
                    "deep sub-bass drone, very smooth, still and calm, quiet "
                    "under interviews, no percussion, no melody"
                ),
                "plan": _plan_bass_em,
                "takes": 4,
                "seed_base": 6300,
                "gain_db": -14.0,
                "duck_db": -12.0,
            },
        ],
    },
]
