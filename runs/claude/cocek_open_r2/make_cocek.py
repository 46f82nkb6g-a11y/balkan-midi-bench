"""Original Romani brass-band cocek in 9/8 (2+2+2+3), D Hijaz. Writes out.mid."""
import random
import re

import mido

random.seed(11)

TPQ = 480
S = TPQ // 4            # sixteenth
E = TPQ // 2            # eighth
BAR = 9 * E             # 9/8 bar
QPM = 152               # quarter = 152  ->  eighth = 304
TRANSPOSE = -2          # tune is notated in D (as Bb brass read it); sounds in C Hijaz

# ---------------------------------------------------------------- pitch helpers
NOTE = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}
HIJAZ = [0, 2, 3, 6, 7, 9, 10]          # D Eb F# G A Bb C  (tonic D)
CHORD = {'D': {2, 6, 9}, 'Cm': {0, 3, 7}, 'Gm': {7, 10, 2}, 'Eb': {3, 7, 10}}


def pitch(name):
    m = re.fullmatch(r'([a-g])([b#]?)(\d)', name)
    acc = {'#': 1, 'b': -1, '': 0}[m[2]]
    return 12 * (int(m[3]) + 1) + NOTE[m[1]] + acc


def step(p, k):
    """Move k scale steps inside D Hijaz."""
    o, pc = divmod(p, 12)
    i = HIJAZ.index(pc) + k
    return 12 * (o + i // 7) + HIJAZ[i % 7]


TOK = re.compile(r'([\^_mw~/]?)([a-g][b#]?\d|r):(\d+)')


def parse(bar):
    out, pos = [], 0
    for orn, name, dur in TOK.findall(bar):
        dur = int(dur)
        out.append((pos, dur, None if name == 'r' else pitch(name), orn))
        pos += dur
    assert pos == 18, (bar, pos)
    return out


# ---------------------------------------------------------------- the tune
# token = [ornament]pitch:length-in-16ths ; bar = 18 sixteenths grouped 4+4+4+6
# ornaments: ^ upper grace, _ lower grace, m mordent, w lower mordent, ~ trill, / scoop
A = [
    "d5:2 d5:2 | eb5:1 d5:1 c5:2 | d5:2 ^f#5:2 | mg5:4 f#5:2",
    "eb5:2 f#5:1 eb5:1 | d5:2 c5:2 | d5:1 eb5:1 f#5:1 eb5:1 | ~d5:6",
    "g5:2 g5:2 | a5:1 g5:1 f#5:1 eb5:1 | g5:2 g5:2 | a5:1 g5:1 f#5:1 eb5:1 d5:2",
    "_c5:2 eb5:2 | d5:1 eb5:1 f#5:1 g5:1 | mf#5:2 eb5:2 | ~d5:6",
    "d5:2 d5:2 | eb5:1 d5:1 c5:2 | d5:1 eb5:1 f#5:2 | mg5:4 f#5:2",
    "eb5:2 f#5:1 eb5:1 | d5:2 c5:2 | bb4:1 c5:1 d5:1 eb5:1 | ~d5:6",
    "^g5:2 g5:2 | a5:1 g5:1 f#5:1 eb5:1 | mg5:2 g5:2 | a5:1 g5:1 f#5:1 eb5:1 d5:2",
    "_c5:2 eb5:2 | d5:1 eb5:1 f#5:1 g5:1 | a5:1 g5:1 f#5:1 eb5:1 | wd5:4 r:2",
]
A_CH = ['D', 'D', 'Cm', 'D', 'D', 'D', 'Cm', 'D']

B = [
    "mbb5:4 | a5:1 bb5:1 a5:1 g5:1 | a5:2 g5:2 | f#5:2 g5:2 a5:2",
    "bb5:2 a5:1 g5:1 | a5:2 g5:1 f#5:1 | g5:1 f#5:1 eb5:1 f#5:1 | ~g5:6",
    "eb5:2 g5:2 | ^g5:1 f#5:1 eb5:2 | eb5:2 g5:2 | g5:1 f#5:1 eb5:1 d5:1 c5:2",
    "d5:2 ^f#5:2 | eb5:1 d5:1 c5:1 d5:1 | eb5:2 f#5:1 eb5:1 | ~d5:6",
    "/bb5:2 c6:1 bb5:1 | a5:1 bb5:1 a5:1 g5:1 | ma5:2 g5:2 | f#5:2 g5:2 a5:2",
    "bb5:2 a5:1 g5:1 | a5:2 g5:1 f#5:1 | g5:1 f#5:1 eb5:1 f#5:1 | ~g5:6",
    "bb5:2 g5:2 | bb5:1 a5:1 g5:1 f#5:1 | mg5:2 eb5:2 | g5:1 f#5:1 eb5:1 d5:1 eb5:2",
    "f#5:1 eb5:1 d5:1 c5:1 | d5:1 eb5:1 f#5:1 g5:1 | f#5:1 eb5:1 d5:1 c5:1 | wd5:4 r:2",
]
B_CH = ['Gm', 'Gm', 'Cm', 'D', 'Gm', 'Gm', 'Eb', 'D']

C = [
    "~a5:8 | a5:1 bb5:1 a5:1 g5:1 | f#5:2 g5:2 a5:2",
    "bb5:1 a5:1 g5:1 f#5:1 | g5:1 f#5:1 eb5:1 d5:1 | eb5:1 f#5:1 g5:1 f#5:1 | eb5:2 md5:4",
    "~g5:8 | g5:1 a5:1 g5:1 f#5:1 | eb5:2 f#5:2 g5:2",
    "a5:1 g5:1 f#5:1 eb5:1 | f#5:1 eb5:1 d5:1 c5:1 | d5:1 c5:1 bb4:1 c5:1 | ~d5:6",
    "d5:3 eb5:3 d5:2 | _c5:2 d5:2 | r:6",
    "d5:3 eb5:3 d5:2 | ^f#5:2 g5:2 | /a5:6",
    "bb5:2 a5:1 g5:1 | a5:2 g5:1 f#5:1 | g5:2 f#5:1 eb5:1 | f#5:2 eb5:2 d5:2",
    "_c5:2 d5:2 | eb5:1 d5:1 c5:1 d5:1 | eb5:1 f#5:1 g5:1 f#5:1 | eb5:2 wd5:4",
]
C_CH = ['D', 'D', 'Cm', 'D', 'D', 'D', 'Eb', 'D']

CODA = B[4:7] + [
    "f#5:1 eb5:1 d5:1 c5:1 | d5:1 eb5:1 f#5:1 g5:1 | a5:1 g5:1 f#5:1 eb5:1 | d5:2 d5:2 d5:2",
]
CODA_CH = ['Gm', 'Gm', 'Eb', 'D']

A2 = list(A)
A2[4] = "d5:2 d5:2 | eb5:1 d5:1 c5:2 | d5:1 eb5:1 f#5:1 g5:1 | ma5:4 g5:1 f#5:1"
MEL = A + B + C + A2 + CODA                # 36 bars
CH = A_CH + B_CH + C_CH + A_CH + CODA_CH
NB = len(MEL)
assert NB == 36
SECTION_START = {1, 9, 17, 25, 33}
SOLO = set(range(17, 21))                  # trumpet solo over a quiet vamp
TPT2_BARS = set(range(5, 17)) | {23, 24} | set(range(25, 37))
OCT_BARS = set(range(13, 17)) | {23, 24} | set(range(33, 37))   # baritone doubles 8vb

BARI = {   # answers / fills from the tenor-baritone horn
    2: "r:12 d4:1 eb4:1 f#4:1 g4:1 a4:2",
    4: "r:12 a4:1 g4:1 f#4:1 eb4:1 d4:2",
    6: "r:12 d4:1 eb4:1 f#4:1 g4:1 a4:2",
    8: "r:12 d4:2 f#4:2 a4:2",
    10: "r:12 d4:1 g4:1 bb4:1 a4:1 g4:2",
    12: "r:12 f#4:1 g4:1 a4:1 bb4:1 a4:2",
    17: "a3:18", 18: "a3:18", 19: "g3:18", 20: "a3:12 r:6",
    21: "r:12 f#4:1 g4:1 a4:1 g4:1 f#4:2",
    22: "r:12 d4:2 f#4:2 a4:2",
    26: "r:12 d4:1 eb4:1 f#4:1 g4:1 a4:2",
    28: "r:12 a4:1 g4:1 f#4:1 eb4:1 d4:2",
    30: "r:12 d4:1 eb4:1 f#4:1 g4:1 a4:2",
    32: "r:12 d4:2 f#4:2 a4:2",
}


# ---------------------------------------------------------------- event store
class Part:
    def __init__(self, name, channel, program=None, vol=100, pan=64):
        self.name, self.ch, self.prog, self.vol, self.pan = name, channel, program, vol, pan
        self.notes = []      # [start, dur, pitch, vel]
        self.bends = []      # (tick, value)

    def add(self, t, d, p, v):
        self.notes.append([int(t), int(d), int(p), max(1, min(127, int(v)))])

    def mono(self):
        """Clip overlaps so a monophonic line stays monophonic."""
        self.notes.sort(key=lambda n: n[0])
        for a, b in zip(self.notes, self.notes[1:]):
            if a[0] + a[1] > b[0]:
                a[1] = max(20, b[0] - a[0])

    def track(self, total):
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage('track_name', name=self.name, time=0))
        ev = []
        if self.prog is not None:
            ev.append((0, 0, mido.Message('program_change', channel=self.ch, program=self.prog)))
        ev.append((0, 0, mido.Message('control_change', channel=self.ch, control=7, value=self.vol)))
        ev.append((0, 0, mido.Message('control_change', channel=self.ch, control=10, value=self.pan)))
        for t, v in self.bends:
            ev.append((t, 2, mido.Message('pitchwheel', channel=self.ch, pitch=v)))
        for t, d, p, v in self.notes:
            p += 0 if self.ch == 9 else TRANSPOSE
            ev.append((t, 3, mido.Message('note_on', channel=self.ch, note=p, velocity=v)))
            ev.append((t + d, 1, mido.Message('note_off', channel=self.ch, note=p, velocity=0)))
        ev.sort(key=lambda e: (e[0], e[1]))
        now = 0
        for t, _, msg in ev:
            tr.append(msg.copy(time=t - now))
            now = t
        tr.append(mido.MetaMessage('end_of_track', time=max(0, total - now)))
        return tr


mel = Part('Melody', 0, 56, vol=112, pan=58)          # trumpet (flugelhorn lead)
tp2 = Part('Trumpet 2', 1, 56, vol=92, pan=72)        # second trumpet, thirds below
hrn = Part('Tenor Horns', 2, 60, vol=98, pan=44)      # after-beat chords
bar_ = Part('Baritone Horn', 3, 57, vol=92, pan=80)   # answers, octave doubling
tub = Part('Tuba (Helikon)', 4, 58, vol=112, pan=64)
drm = Part('Tapan (Goc) + Snare', 9, None, vol=108, pan=64)

KICK, SNARE, CYM, CRASH = 36, 38, 42, 49


def jit(v, r=4):
    return v + random.randint(-r, r)


# ---------------------------------------------------------------- lead trumpet
def lead_vel(pos, bar_no):
    v = 96
    if pos == 0:
        v += 16
    elif pos in (4, 8, 12):
        v += 10
    elif pos % 2:
        v -= 7
    if bar_no in SOLO:
        v -= 2
    return jit(v, 3)


def write_lead(bar_no, toks):
    t0 = (bar_no - 1) * BAR
    for i, (pos, dur, p, orn) in enumerate(toks):
        if p is None:
            continue
        t, D = t0 + pos * S, dur * S
        v = lead_vel(pos, bar_no)
        nxt = toks[i + 1][2] if i + 1 < len(toks) else None
        if dur == 1:
            gate = int(D * 0.94)
        elif dur <= 3:
            gate = int(D * (0.62 if nxt == p else 0.88))
        else:
            gate = D - 50
        if orn == '^':                       # grace from the scale step above
            mel.add(t - 60, 60, step(p, 1), v - 14)
            mel.add(t, gate, p, v)
        elif orn == '_':                     # grace from below
            mel.add(t - 60, 60, step(p, -1), v - 14)
            mel.add(t, gate, p, v)
        elif orn in 'mw' and orn:            # mordent (upper / lower)
            n = step(p, 1 if orn == 'm' else -1)
            mel.add(t, 60, p, v)
            mel.add(t + 60, 60, n, v - 16)
            mel.add(t + 120, gate - 120, p, v - 6)
        elif orn == '~':                     # trill with the upper neighbour, then hold
            n = step(p, 1)
            pairs = int(D * 0.62) // 160
            for k in range(pairs):
                mel.add(t + k * 160, 80, p, v - (0 if k == 0 else 14))
                mel.add(t + k * 160 + 80, 80, n, v - 20)
            mel.add(t + pairs * 160, gate - pairs * 160, p, v - 8)
        elif orn == '/':                     # lip scoop into the note
            for k, b in enumerate((-3400, -2300, -1200, -400, 0)):
                mel.bends.append((t + k * 26, b))
            mel.add(t, gate, p, v)
        else:
            mel.add(t, gate, p, v)


def harm(p, dur, chord):
    pcs = CHORD[chord]
    q = step(p, -2)
    if dur >= 4 and chord == 'D' and p % 12 == 2:
        return p - 8                          # cadence: sixth below the tonic (F#)
    if dur >= 2 and p % 12 in pcs and q % 12 not in pcs:
        for d in range(3, 10):
            if (p - d) % 12 in pcs:
                return p - d
    return q


def write_plain(part, bar_no, toks, transpose=0, vel=86, chord=None):
    t0 = (bar_no - 1) * BAR
    for i, (pos, dur, p, _) in enumerate(toks):
        if p is None:
            continue
        nxt = toks[i + 1][2] if i + 1 < len(toks) else None
        D = dur * S
        gate = int(D * 0.94) if dur == 1 else int(D * (0.62 if nxt == p else 0.88)) if dur <= 3 else D - 60
        q = harm(p, dur, chord) if chord else p + transpose
        v = vel + (10 if pos == 0 else 6 if pos in (4, 8, 12) else -5 if pos % 2 else 0)
        part.add(t0 + pos * S, gate, q, jit(v, 3))


# ---------------------------------------------------------------- rhythm section
VOICING = {'D': (57, 62, 66), 'Cm': (55, 60, 63), 'Gm': (58, 62, 67), 'Eb': (58, 63, 67)}
ROOT = {'D': 38, 'Cm': 48, 'Gm': 43, 'Eb': 39}
FIFTH = {'D': 45, 'Cm': 43, 'Gm': 50, 'Eb': 46}


def write_horns(bar_no, chord, last=False):
    t0 = (bar_no - 1) * BAR
    soft = -8 if bar_no in SOLO else 0
    if last:                                   # tutti stops on the closing 3-group
        for e, v in ((1, 54), (3, 58), (5, 54)):
            for p in VOICING[chord]:
                hrn.add(t0 + e * E, 105, p, jit(v, 3))
        for e in (6, 7, 8):
            for p in VOICING[chord]:
                hrn.add(t0 + e * E, 130, p, jit(92, 3))
        return
    for e, v in ((1, 54), (3, 58), (5, 54), (7, 60), (8, 56)):   # um-PA um-PA um-PA um-PA-PA
        for p in VOICING[chord]:
            hrn.add(t0 + e * E, 105, p, jit(v + soft, 3))


def write_tuba(bar_no, chord, nxt, last=False):
    t0 = (bar_no - 1) * BAR
    R, F = ROOT[chord], FIFTH[chord]
    line = [(0, R, 300, 120), (2, F, 280, 104), (4, R, 300, 110), (6, F, 380, 116)]
    if last:
        line = line[:3] + [(6, 38, 150, 118), (7, 38, 150, 112), (8, 38, 150, 118)]
    elif chord == 'D' and nxt == 'D' and bar_no % 4 == 0:        # A - F# - Eb -> D turnaround
        line = line[:3] + [(6, 45, 200, 112), (7, 42, 200, 96), (8, 39, 210, 100)]
    else:
        lead = {('D', 'Cm'): 46, ('Cm', 'D'): 39, ('D', 'Gm'): 42,
                ('Gm', 'Cm'): 46, ('Eb', 'D'): 39}.get((chord, nxt))
        if lead:
            line[3] = (6, F, 300, 112)
            line.append((8, lead, 210, 96))
    for e, p, d, v in line:
        tub.add(t0 + e * E, d, p, jit(v, 3))


def write_drums(bar_no, last=False):
    t0 = (bar_no - 1) * BAR
    soft = -10 if bar_no in SOLO else 0
    if bar_no in SECTION_START:
        drm.add(t0, 400, CRASH, 104)
    # goc: heavy mallet on the four pulses of 2+2+2+3, cymbal with the accents
    for e, v in ((0, 122), (2, 98), (4, 106), (6, 116)):
        drm.add(t0 + e * E, 100, KICK, jit(v + soft, 3))
    for e, v in ((0, 86), (2, 62), (4, 68), (6, 80)):
        drm.add(t0 + e * E, 80, CYM, jit(v + soft, 3))
    if last:
        for e in (7, 8):
            drm.add(t0 + e * E, 100, KICK, 112)
        for s16, v in ((2, 66), (6, 72), (10, 66), (12, 104), (14, 104), (16, 110)):
            drm.add(t0 + s16 * S, 60, SNARE, v)
        return
    fill = bar_no % 4 == 0
    big = bar_no % 8 == 0
    # snare (dobos): after-beats plus ghosted sixteenths leaning into each pulse
    for s16, v in ((2, 60), (3, 38), (6, 66), (7, 40), (10, 60), (11, 40)):
        drm.add(t0 + s16 * S, 60, SNARE, jit(v + soft, 3))
    if big:                                     # 32nd roll into the next section
        for k in range(8):
            drm.add(t0 + 12 * S + k * 60, 50, SNARE, 58 + k * 6)
        drm.add(t0 + 16 * S, 60, SNARE, 108)
        drm.add(t0 + 17 * S, 60, SNARE, 114)
    elif fill:                                  # sixteenth run on the 3-group
        for k, v in enumerate((70, 62, 84, 70, 98, 108)):
            drm.add(t0 + (12 + k) * S, 60, SNARE, v + soft)
    else:
        for s16, v in ((14, 72), (16, 78), (17, 40)):
            drm.add(t0 + s16 * S, 60, SNARE, jit(v + soft, 3))


# ---------------------------------------------------------------- assemble
for i in range(NB):
    n = i + 1
    chord = CH[i]
    nxt = CH[i + 1] if i + 1 < NB else 'D'
    toks = parse(MEL[i])
    last = n == NB
    write_lead(n, toks)
    if n in TPT2_BARS:
        write_plain(tp2, n, toks, vel=84, chord=chord)
    if n in OCT_BARS:
        write_plain(bar_, n, toks, transpose=-12, vel=88)
    elif n in BARI:
        write_plain(bar_, n, parse(BARI[n]), vel=74 if n in SOLO else 90)
    write_horns(n, chord, last)
    write_tuba(n, chord, nxt, last)
    write_drums(n, last)

# final tutti hit on the downbeat of bar 37
t_end = NB * BAR
mel.add(t_end, 420, pitch('d5'), 118)
tp2.add(t_end, 420, pitch('f#4'), 104)
bar_.add(t_end, 420, pitch('d4'), 104)
for p in VOICING['D']:
    hrn.add(t_end, 420, p, 96)
tub.add(t_end, 440, 38, 122)
drm.add(t_end, 120, KICK, 124)
drm.add(t_end, 120, SNARE, 116)
drm.add(t_end, 480, CRASH, 112)

for part in (mel, tp2, bar_, tub):
    part.mono()

TOTAL = t_end + 2 * E
mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('time_signature', numerator=9, denominator=8,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(QPM), time=0))
meta.append(mido.MetaMessage('track_name', name='Cocek 9/8 (2+2+2+3)', time=0))
meta.append(mido.MetaMessage('end_of_track', time=TOTAL))
mid.tracks.append(meta)
for part in (mel, tp2, hrn, bar_, tub, drm):
    mid.tracks.append(part.track(TOTAL))
mid.save('out.mid')
print('bars', NB, 'seconds', round(mid.length, 2))
