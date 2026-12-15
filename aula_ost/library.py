"""The definition of the stem library: the tracks, the grid, the chords, the instruments and
their levels.

The library has tracks. A track has its own key, tempo and 4-chord cycle, and 4 takes of each
instrument. Every take of every instrument of one track follows the grid of the track, so any
choice of one take of each instrument of one track plays together. Takes of two tracks do not.

- Tempo: an eighth note is a whole number of codec frames of Magenta RealTime 2 (40 ms each):
  `eighth` of the track. 7 frames is 0.28 s (107.14 BPM), 8 is 0.32 s (93.75 BPM) and 6 is
  0.24 s (125 BPM). One bar of 4/4 is 8 eighths.
- Key and chords: one chord for each bar, the 4 chords of the track in a cycle.
- A take is 19 bars: 2 bars of lead-in, 16 bars of loop, and 1 bar of tail. The loop is bars 2
  to 18; its seam is a crossfade with the tail.
- The chords go to the model as its notes input (a 128-pitch piano roll at 25 frames a second),
  with an onset on the first frame of each note. Drums are off.

Track 0 is the library of v0.1.0, unchanged: its stems keep their names and bytes.

The levels (`gain_db`, `duck_db`) go into the manifest. aula adds `gain_db` to the level of each
stem. Since aula#785, aula does not use `duck_db`: its engine has one duck for every bed.
"""

VERSION = "0.2.0"

FRAME_RATE = 25  # codec frames a second
LEAD_BARS = 2
LOOP_BARS = 16
TAIL_BARS = 1
BARS = LEAD_BARS + LOOP_BARS + TAIL_BARS

SAMPLE_RATE = 24_000  # the rate of aula's narration
SEAM_SECONDS = 0.5

# The arpeggio of the pulse: the eighth notes of one bar, as indexes of `arp`.
ARPEGGIO = [0, 1, 2, 1, 3, 2, 1, 2]

# The tracks. `chords` has the MIDI notes of each chord: bass (root and fifth), pad, piano,
# arpeggio. The piano of `major-125` is above 380 Hz (G4 and up): with C4 and F4 in it, the band
# of 315 Hz was too loud under aula's narration (aula's music-level test). `prompts` has the prompt of each instrument. Each take of a track has its own
# sampling seed: the instrument's `seed_base`, plus `seed_offset` of the track, plus the take.
TRACKS = [
    {
        "name": "major-107",
        "key": "D major",
        "eighth": 7,  # 107.14 BPM
        "progression": ["D", "A", "Bm", "G"],  # I-V-vi-IV
        "chords": {
            "D": {"bass": [38, 45], "pad": [50, 54, 57, 62, 64], "piano": [62, 66, 69, 74], "arp": [74, 78, 81, 86]},
            "A": {"bass": [45, 52], "pad": [52, 57, 61, 64, 69], "piano": [61, 64, 69, 73], "arp": [73, 76, 81, 85]},
            "Bm": {"bass": [47, 54], "pad": [50, 54, 59, 62, 66], "piano": [62, 66, 71, 74], "arp": [74, 78, 83, 86]},
            "G": {"bass": [43, 50], "pad": [50, 55, 59, 62, 67], "piano": [62, 67, 71, 74], "arp": [74, 79, 83, 86]},
        },
        "prompts": {
            "pulse": "light plucked piano arpeggio, steady eighth notes, bright, gentle, uplifting, thin",
            "piano": "soft felt piano chords, warm, hopeful, documentary score",
            "pad": "warm ambient synth pad with soft strings, slow, cinematic, uplifting",
            "bass": "deep soft synth bass drone, sub bass, smooth, calm",
        },
        "seed_offset": 0,
    },
    {
        "name": "minor-94",
        "key": "E minor",
        "eighth": 8,  # 93.75 BPM
        "progression": ["Em", "C", "G", "D"],  # i-VI-III-VII
        "chords": {
            "Em": {"bass": [40, 47], "pad": [52, 55, 59, 64, 66], "piano": [64, 67, 71, 76], "arp": [71, 76, 79, 83]},
            "C": {"bass": [36, 43], "pad": [52, 55, 60, 64, 67], "piano": [64, 67, 72, 76], "arp": [72, 76, 79, 84]},
            "G": {"bass": [43, 50], "pad": [50, 55, 59, 62, 67], "piano": [62, 67, 71, 74], "arp": [71, 74, 79, 83]},
            "D": {"bass": [38, 45], "pad": [50, 54, 57, 62, 66], "piano": [62, 66, 69, 74], "arp": [74, 78, 81, 86]},
        },
        "prompts": {
            "pulse": "soft plucked piano arpeggio, steady eighth notes, gentle, reflective, thin",
            "piano": "soft felt piano chords, warm, thoughtful, calm documentary score",
            "pad": "warm ambient synth pad with soft strings, slow, cinematic, reflective",
            "bass": "deep soft synth bass drone, sub bass, smooth, calm",
        },
        "seed_offset": 100,
    },
    {
        "name": "major-125",
        "key": "F major",
        "eighth": 6,  # 125 BPM
        "progression": ["F", "Dm", "Bb", "C"],  # I-vi-IV-V
        "chords": {
            "F": {"bass": [41, 48], "pad": [53, 57, 60, 65, 67], "piano": [69, 72, 77, 81], "arp": [72, 77, 81, 84]},
            "Dm": {"bass": [38, 45], "pad": [50, 53, 57, 62, 64], "piano": [69, 74, 77, 81], "arp": [74, 77, 81, 86]},
            "Bb": {"bass": [46, 53], "pad": [50, 53, 58, 62, 65], "piano": [70, 74, 77, 82], "arp": [74, 77, 82, 86]},
            "C": {"bass": [36, 43], "pad": [52, 55, 60, 64, 67], "piano": [67, 72, 76, 79], "arp": [72, 76, 79, 84]},
        },
        "prompts": {
            "pulse": "light plucked piano arpeggio, steady eighth notes, bright, lively, optimistic, thin",
            "piano": "soft felt piano chords, warm, bright, optimistic documentary score",
            "pad": "warm ambient synth pad with soft strings, cinematic, bright, optimistic",
            "bass": "deep soft synth bass drone, sub bass, smooth, warm",
        },
        "seed_offset": 200,
    },
]


def bar_frames(track):
    return 8 * track["eighth"]


def bar_samples(track):
    return bar_frames(track) * SAMPLE_RATE // FRAME_RATE


def loop_samples(track):
    return LOOP_BARS * bar_samples(track)


def bpm(track):
    return round(60 * FRAME_RATE / (2 * track["eighth"]), 2)


def stem_name(track, inst, take):
    """The name of a take, with no extension. Track 0 keeps the names of v0.1.0."""
    prefix = "" if track is TRACKS[0] else f"{track['name']}-"
    return f"{prefix}{inst['name']}-{take}"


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


def plan_pulse(track, chord):
    out = []
    for i in ARPEGGIO:
        out += _held([track["chords"][chord]["arp"][i]], track["eighth"])
    return out


def plan_piano(track, chord):  # the chord on beats 1 and 3
    return _held(track["chords"][chord]["piano"], bar_frames(track) // 2) * 2


def plan_pad(track, chord):
    return _held(track["chords"][chord]["pad"], bar_frames(track))


def plan_bass(track, chord):
    return _held(track["chords"][chord]["bass"], bar_frames(track))


# The instruments, in the order of the manifest. `takes` is the number of takes of each track.
INSTRUMENTS = [
    {"name": "pulse", "plan": plan_pulse, "takes": 4, "seed_base": 1000, "gain_db": -10.0, "duck_db": -15.0},
    {"name": "piano", "plan": plan_piano, "takes": 4, "seed_base": 2000, "gain_db": -7.0, "duck_db": -15.0},
    {"name": "pad", "plan": plan_pad, "takes": 4, "seed_base": 3000, "gain_db": -12.0, "duck_db": -12.0},
    {"name": "bass", "plan": plan_bass, "takes": 4, "seed_base": 4000, "gain_db": -12.0, "duck_db": -12.0},
]

# The settings of Magenta RealTime 2.
MODEL = "mrt2_small"
CFG = {"musiccoca": 3.0, "notes": 3.0, "drums": 1.0}
