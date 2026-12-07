"""The definition of the stem library: the grid, the chords, the instruments and their levels.

Every take of every instrument follows the same grid, so any choice of one take of each
instrument plays together:

- Tempo: an eighth note is 7 codec frames of Magenta RealTime 2 (40 ms each), 0.28 s, so a
  quarter note is 0.56 s (107.14 BPM). One bar of 4/4 is 56 frames, 2.24 s.
- Key and chords: D major, I-V-vi-IV (D, A, Bm, G), one chord for each bar.
- A take is 19 bars: 2 bars of lead-in, 16 bars of loop (35.84 s), and 1 bar of tail. The loop
  is bars 2 to 18; its seam is a crossfade with the tail.
- The chords go to the model as its notes input (a 128-pitch piano roll at 25 frames a second),
  with an onset on the first frame of each note. Drums are off.

The levels (`gain_db`, `duck_db`) go into the manifest. aula adds `gain_db` to the level of each
stem. Since aula#785, aula does not use `duck_db`: its engine has one duck for every bed.
"""

VERSION = "0.1.0"

FRAME_RATE = 25  # codec frames a second
EIGHTH = 7  # frames
BAR = 8 * EIGHTH  # 56 frames = 2.24 s
LEAD_BARS = 2
LOOP_BARS = 16
TAIL_BARS = 1
BARS = LEAD_BARS + LOOP_BARS + TAIL_BARS

SAMPLE_RATE = 24_000  # the rate of aula's narration
LOOP_SAMPLES = LOOP_BARS * BAR * SAMPLE_RATE // FRAME_RATE  # 860160
SEAM_SECONDS = 0.5

KEY = "D major"
PROGRESSION = ["D", "A", "Bm", "G"]

# MIDI notes for each chord: bass (root and fifth), pad, piano, arpeggio.
CHORDS = {
    "D": {"bass": [38, 45], "pad": [50, 54, 57, 62, 64], "piano": [62, 66, 69, 74], "arp": [74, 78, 81, 86]},
    "A": {"bass": [45, 52], "pad": [52, 57, 61, 64, 69], "piano": [61, 64, 69, 73], "arp": [73, 76, 81, 85]},
    "Bm": {"bass": [47, 54], "pad": [50, 54, 59, 62, 66], "piano": [62, 66, 71, 74], "arp": [74, 78, 83, 86]},
    "G": {"bass": [43, 50], "pad": [50, 55, 59, 62, 67], "piano": [62, 67, 71, 74], "arp": [74, 79, 83, 86]},
}
ARPEGGIO = [0, 1, 2, 1, 3, 2, 1, 2]  # the eighth notes of one bar, as indexes of `arp`


def _roll(on=(), onset=()):
    r = [0] * 128
    for n in on:
        r[n] = 1  # on, not the first frame
    for n in onset:
        r[n] = 2  # on, first frame
    return r


def _held(notes, frames):
    """Notes struck on the first frame and held for `frames` frames."""
    return [(_roll(onset=notes), 1), (_roll(on=notes), frames - 1)]


def plan_pulse(chord):
    out = []
    for i in ARPEGGIO:
        out += _held([CHORDS[chord]["arp"][i]], EIGHTH)
    return out


def plan_piano(chord):  # the chord on beats 1 and 3
    return _held(CHORDS[chord]["piano"], BAR // 2) * 2


def plan_pad(chord):
    return _held(CHORDS[chord]["pad"], BAR)


def plan_bass(chord):
    return _held(CHORDS[chord]["bass"], BAR)


# The instruments, in the order of the manifest. `takes` is the number of takes; each take has
# its own sampling seed (`seed_base + take`).
INSTRUMENTS = [
    {
        "name": "pulse",
        "prompt": "light plucked piano arpeggio, steady eighth notes, bright, gentle, uplifting, thin",
        "plan": plan_pulse,
        "takes": 4,
        "seed_base": 1000,
        "gain_db": -10.0,
        "duck_db": -15.0,
    },
    {
        "name": "piano",
        "prompt": "soft felt piano chords, warm, hopeful, documentary score",
        "plan": plan_piano,
        "takes": 4,
        "seed_base": 2000,
        "gain_db": -7.0,
        "duck_db": -15.0,
    },
    {
        "name": "pad",
        "prompt": "warm ambient synth pad with soft strings, slow, cinematic, uplifting",
        "plan": plan_pad,
        "takes": 4,
        "seed_base": 3000,
        "gain_db": -12.0,
        "duck_db": -12.0,
    },
    {
        "name": "bass",
        "prompt": "deep soft synth bass drone, sub bass, smooth, calm",
        "plan": plan_bass,
        "takes": 4,
        "seed_base": 4000,
        "gain_db": -12.0,
        "duck_db": -12.0,
    },
]

# The settings of Magenta RealTime 2.
MODEL = "mrt2_small"
CFG = {"musiccoca": 3.0, "notes": 3.0, "drums": 1.0}
