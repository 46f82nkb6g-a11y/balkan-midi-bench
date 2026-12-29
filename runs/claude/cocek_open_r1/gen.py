#!/usr/bin/env python
"""Original Romani brass-band cocek in 9/8 (2+2+2+3), D Hijaz. Writes out.mid."""
import re
import mido

TPQ = 480
E = TPQ // 2          # eighth note
BAR = 9 * E
QPM = 172             # quarter = 172  ->  eighth = 344 / min

# ---------------------------------------------------------------- pitch helpers
SCALE = [2, 3, 6, 7, 9, 10, 0]            # D Eb F# G A Bb C  (D Hijaz)
ALL = [p for p in range(20, 100) if p % 12 in SCALE]
NN = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def step(p, n):
    return ALL[ALL.index(p) + n]


def n2m(s):
    m = re.fullmatch(r'([A-G])([#b]?)(\d)', s)
    v = NN[m[1]] + (1 if m[2] == '#' else -1 if m[2] == 'b' else 0)
    return v + 12 * (int(m[3]) + 1)


TOK = re.compile(r'([A-G][#b]?\d|r):([\d.]+)([a-zA-Z^]*)')


def parse(bar, check_groups=True):
    out, pos = [], 0.0
    groups = [g.strip() for g in bar.split('|')]
    for gi, g in enumerate(groups):
        gs = pos
        for t in g.split():
            m = TOK.fullmatch(t)
            assert m, t
            d = float(m[2])
            p = None if m[1] == 'r' else n2m(m[1])
            out.append(dict(pos=pos, dur=d, p=p, orn=m[3], gstart=(pos == gs), group=gi))
            pos += d
        if check_groups and len(groups) == 4:
            assert abs((pos - gs) - [2, 2, 2, 3][gi]) < 1e-9, (bar, gi)
    assert abs(pos - 9) < 1e-9, (bar, pos)
    return out


# ---------------------------------------------------------------- the tune
# durations in eighths; | separates the accent groups 2+2+2+3
# ornaments: m = upper mordent, g = grace from below, G = grace from above,
#            t = trill with upper neighbour, ^ = scoop (bend up into note), v = fall-off
I1 = 'A4:2g | A4:2 | A4:1 Bb4:1 | A4:3t'
I2 = 'C5:1 Bb4:1 | A4:1 G4:1 | F#4:1 Eb4:1 | D4:3m'

A1 = 'A4:2m | Bb4:1 A4:1 | G4:2 | F#4:1 G4:1 A4:1'
A2 = 'Bb4:2G | A4:1 G4:1 | F#4:1 Eb4:1 | D4:3t'
A3 = 'D4:1 F#4:1 | G4:2m | A4:1 Bb4:1 | C5:1 Bb4:1 A4:1'
A4 = 'G4:1 F#4:1 | Eb4:1 F#4:1 | G4:1 F#4:1 | Eb4:1 D4:2'
A5 = 'A4:2m | Bb4:.5 C5:.5 Bb4:.5 A4:.5 | G4:1.5 A4:.5 | F#4:1 G4:1 A4:1'
A6 = 'Bb4:2m | A4:.5 Bb4:.5 A4:.5 G4:.5 | F#4:1 Eb4:1 | D4:3t'
A7 = 'D4:.5 Eb4:.5 F#4:1 | G4:2m | A4:1 Bb4:1 | C5:.5 D5:.5 C5:.5 Bb4:.5 A4:1'
A8 = 'G4:1 F#4:1 | Eb4:1 F#4:1 | G4:.5 A4:.5 G4:.5 F#4:.5 | Eb4:1 D4:2G'

B1 = 'Eb5:2g | D5:1 C5:1 | D5:2m | Eb5:1 D5:1 C5:1'
B2 = 'D5:2m | C5:1 Bb4:1 | A4:1 Bb4:1 | A4:3t'
B3 = 'C5:2g | Eb5:1 D5:1 | C5:2m | D5:1 C5:1 Bb4:1'
B4 = 'A4:1 Bb4:1 | C5:1 Bb4:1 | A4:1 G4:1 | F#4:3t'
B5 = 'Eb5:2g | D5:.5 Eb5:.5 D5:.5 C5:.5 | D5:2m | Eb5:1 F#5:1 G5:1'
B6 = 'G5:2^ | F#5:1 Eb5:1 | D5:1 Eb5:1 | D5:3t'
B7 = 'C5:1 D5:1 | Eb5:1 D5:1 | C5:1 Bb4:1 | A4:1 Bb4:1 C5:1'
B8 = 'Bb4:1 A4:1 | G4:1 F#4:1 | G4:.5 A4:.5 G4:.5 F#4:.5 | Eb4:1 D4:2G'

C1 = 'G4:1 Bb4:1 | D5:2m | D5:1 C5:1 | Bb4:3^'
C2 = 'A4:1 Bb4:1 | C5:2m | C5:1 Bb4:1 | A4:3t'
C3 = 'G4:1 Bb4:1 | D5:2m | Eb5:1 D5:1 | C5:1 Bb4:2v'
C4 = 'A4:1 G4:1 | F#4:1 Eb4:1 | D4:1 Eb4:1 | D4:3t'
C5 = 'G4:.5 A4:.5 Bb4:1 | D5:2m | D5:.5 Eb5:.5 D5:.5 C5:.5 | Bb4:3^'
C6 = 'A4:1 Bb4:1 | C5:2m | C5:.5 D5:.5 C5:.5 Bb4:.5 | A4:3t'
C7 = 'C5:.5 D5:.5 Eb5:1 | D5:1 C5:1 | Bb4:1 A4:1 | G4:1 F#4:1 Eb4:1'
C8 = 'D4:1 F#4:1 | A4:1 D5:1 | C5:1 Bb4:1 | A4:3t'

K1 = 'D5:1 C5:1 | Bb4:1 A4:1 | G4:1 F#4:1 | Eb4:1 F#4:1 Eb4:1'
K2 = 'D4:6t | D4:1 r:2'

# baritone answer riffs (fill the long beat while the lead holds a note)
R1 = 'r:6 | A3:.5 Bb3:.5 C4:.5 Bb3:.5 A3:1'
R2 = 'r:6 | F#3:.5 G3:.5 A3:.5 Bb3:.5 A3:1'
R3 = 'r:6 | D4:.5 C4:.5 Bb3:.5 A3:.5 F#3:1'
R4 = 'r:6 | A3:.5 Bb3:.5 C4:.5 Bb3:.5 A3:.5 G3:.5'
R5 = 'r:6 | D4:.5 C4:.5 Bb3:.5 A3:.5 G3:1'
R6 = 'r:6 | D4:.5 C4:.5 Bb3:.5 A3:.5 F#3:.5 A3:.5'

D_, Gm, Cm, Eb = 'D', 'Gm', 'Cm', 'Eb'
CAD = 'CAD'   # long beat = bII eighth -> I quarter (cadence hit)


def bar(mel, ch, tp2=None, bari=None, drums='n', vel=100, kind='n', crash=False, mark=None):
    return dict(mel=mel, ch=ch, tp2=tp2, bari=bari, drums=drums, vel=vel, kind=kind,
                crash=crash, mark=mark)


T, U, Dbl = 'thirds', 'unison', 'double'
FORM = [
    # intro: tutti signal + full descending Hijaz run
    bar(I1, [D_] * 4, U, Dbl, 'intro1', 108, 'hits', True, 'Intro'),
    bar(I2, [D_] * 4, U, Dbl, 'run', 110, 'run'),
    # A
    bar(A1, [D_] * 4, None, None, 'n', 98, crash=True, mark='A'),
    bar(A2, [Gm, Gm, D_, D_], None, R1, 'v', 98),
    bar(A3, [D_] * 4, None, None, 'n', 98),
    bar(A4, [Eb, Eb, Eb, CAD], None, None, 'cad', 100),
    bar(A5, [D_] * 4, T, None, 'n', 102),
    bar(A6, [Gm, Gm, D_, D_], T, R2, 'v', 102),
    bar(A7, [D_] * 4, T, None, 'n', 102),
    bar(A8, [Eb, Eb, Eb, CAD], T, None, 'cad', 104),
    # B
    bar(B1, [Cm] * 4, T, None, 'n', 106, crash=True, mark='B'),
    bar(B2, [D_] * 4, T, R3, 'v', 106),
    bar(B3, [Cm] * 4, T, None, 'n', 106),
    bar(B4, [D_] * 4, T, R4, 'fill', 106),
    bar(B5, [Cm] * 4, T, Dbl, 'n', 110),
    bar(B6, [D_] * 4, T, Dbl, 'v', 112),
    bar(B7, [Cm] * 4, T, Dbl, 'n', 110),
    bar(B8, [Gm, Gm, Eb, CAD], T, Dbl, 'cad', 110),
    # C
    bar(C1, [Gm] * 4, None, R5, 'n', 100, crash=True, mark='C'),
    bar(C2, [D_] * 4, None, R2, 'v', 100),
    bar(C3, [Gm] * 4, None, None, 'n', 100),
    bar(C4, [D_] * 4, None, R1, 'fill', 100),
    bar(C5, [Gm] * 4, T, R5, 'n', 104),
    bar(C6, [D_] * 4, T, R2, 'v', 104),
    bar(C7, [Cm, Cm, Cm, Eb], T, Dbl, 'n', 106),
    bar(C8, [D_] * 4, T, R6, 'fill', 106),
    # A reprise
    bar(A1, [D_] * 4, T, None, 'n', 108, crash=True, mark="A'"),
    bar(A2, [Gm, Gm, D_, D_], T, R1, 'v', 108),
    bar(A3, [D_] * 4, T, None, 'n', 108),
    bar(A4, [Eb, Eb, Eb, CAD], T, None, 'cad', 108),
    bar(A5, [D_] * 4, T, Dbl, 'n', 110),
    bar(A6, [Gm, Gm, D_, D_], T, Dbl, 'v', 110),
    bar(A7, [D_] * 4, T, Dbl, 'n', 110),
    bar(A8, [Eb, Eb, Eb, CAD], T, Dbl, 'cad', 112),
    # B second half as the climax
    bar(B5, [Cm] * 4, T, Dbl, 'n', 112, crash=True, mark="B'"),
    bar(B6, [D_] * 4, T, Dbl, 'v', 114),
    bar(B7, [Cm] * 4, T, Dbl, 'n', 112),
    bar(B8, [Gm, Gm, Eb, CAD], T, Dbl, 'cad', 114),
    # coda
    bar(K1, [D_] * 4, U, Dbl, 'run', 116, 'run', True, 'Coda'),
    bar(K2, [D_] * 4, None, None, 'end', 118, 'end'),
]
NBARS = len(FORM)

# ---------------------------------------------------------------- event store
tracks = {k: [] for k in ('mel', 'tp2', 'horns', 'bari', 'tuba', 'drums')}
bends = []


def add(trk, tick, dur, pitch, vel):
    tracks[trk].append((int(round(tick)), max(20, int(round(dur))), int(pitch),
                        max(1, min(127, int(round(vel))))))


def gate(d):
    if d >= 2 * E:
        return d * 0.90
    if d >= E:
        return d * 0.86
    return d * 0.93


# ---------------------------------------------------------------- melody
def render_melody(b0, notes, base):
    for n in notes:
        if n['p'] is None:
            continue
        t0 = b0 + n['pos'] * E
        d = n['dur'] * E
        g = gate(d)
        p, orn = n['p'], n['orn']
        v = base + (10 if n['pos'] == 0 else 5 if n['gstart'] else -6)
        ov = v - 14
        if 't' in orn and d >= 3 * E:
            head = 180 if d < 6 * E else 240
            tail = 180 if d < 6 * E else 120
            add('mel', t0, head, p, v)
            t = t0 + head
            up = step(p, 1)
            while t + 180 <= t0 + d - tail:
                add('mel', t, 90, up, ov)
                add('mel', t + 90, 90, p, ov + 4)
                t += 180
            # extend last main note to the end of the gate
            last = tracks['mel'].pop()
            add('mel', last[0], t0 + g - last[0], p, last[3])
        elif 'm' in orn:
            add('mel', t0, 60, p, v)
            add('mel', t0 + 60, 60, step(p, 1), ov)
            add('mel', t0 + 120, g - 120, p, v - 4)
        elif 'g' in orn or 'G' in orn:
            add('mel', t0, 55, step(p, -1 if 'g' in orn else 1), ov)
            add('mel', t0 + 55, g - 55, p, v)
        else:
            add('mel', t0, g, p, v)
        if '^' in orn:           # scoop up into the note
            for i, val in enumerate((-3000, -2000, -1000, 0)):
                bends.append((int(t0 + i * 25), val))
        if 'v' in orn:           # short fall-off at the end
            te = t0 + g
            for i, val in enumerate((-800, -1800, -3000)):
                bends.append((int(te - 90 + i * 30), val))
            bends.append((int(te + 5), 0))


def second_voice(n, chord):
    p = n['p']
    if p % 12 == 2 and chord in ('D', CAD) and n['dur'] >= 2:
        return p if n['group'] == 3 else step(p, -3)     # cadence: unison, else a 4th below
    return step(p, -2)                                  # parallel third below, in the mode


# ---------------------------------------------------------------- accompaniment
VOICE = {'D': (54, 57, 62), 'Gm': (55, 58, 62), 'Cm': (55, 60, 63), 'Eb': (55, 58, 63)}
ROOT = {'D': 38, 'Gm': 31, 'Cm': 36, 'Eb': 39}
FIFTH = {'D': 33, 'Gm': 38, 'Cm': 31, 'Eb': 34}
GPOS = [0, 2, 4, 6]


def render_normal_acc(b0, chords, nxt, idx, loud):
    # tuba on the four accents, tenor horns answer on the off-beats
    cad = chords[3] == CAD
    prev, was_root = None, False
    for gi in range(4):
        c = chords[gi]
        if c == CAD:
            add('tuba', b0 + 6 * E, E * 0.9, ROOT['Eb'], 104 + loud)
            add('tuba', b0 + 7 * E, 2 * E * 0.85, ROOT['D'], 114 + loud)
            continue
        if c != prev or not was_root:
            pitch, was_root = ROOT[c], True
        else:
            pitch, was_root = FIFTH[c], False
        prev = c
        d = 1.6 * E if gi < 3 else 1.7 * E
        add('tuba', b0 + GPOS[gi] * E, d, pitch, (110 if gi == 0 else 100 if gi == 3 else 96) + loud)
    if not cad:
        last, first_next = chords[3], nxt
        if first_next is not None and (first_next != last or idx % 2 == 1):
            pk = {'D': 39 if last in ('Cm', 'Eb', 'Gm') else 33, 'Gm': 30, 'Cm': 34, 'Eb': 38}[first_next]
            add('tuba', b0 + 8 * E, E * 0.85, pk, 90 + loud)
    for pos, gi in ((1, 0), (3, 1), (5, 2), (7, 3), (8, 3)):
        c = chords[gi]
        if c == CAD:
            c = 'D'
        acc = cad and pos == 7
        for p in VOICE[c]:
            add('horns', b0 + pos * E, E * (0.9 if acc else 0.55), p, (84 if acc else 68) + loud // 2)


BD, ST, SN, CR, SPL = 36, 37, 38, 49, 55


def dr(b0, pos, note, vel):
    add('drums', b0 + pos * E, 60, note, vel)


def render_drums(b0, kind, crash, loud):
    if kind in ('n', 'v', 'fill', 'cad'):
        dr(b0, 0, BD, 116 + loud)
        dr(b0, 2, ST, 86)
        dr(b0, 4, BD, 94 + loud)
        dr(b0, 6, BD, 106 + loud)
        for pos, v in ((1, 58), (3, 66), (5, 58)):
            dr(b0, pos, SN, v)
        if kind == 'v':
            dr(b0, 5.5, SN, 50)
        if kind in ('n', 'v'):
            dr(b0, 7, SN, 70)
            dr(b0, 8, SN, 74)
            dr(b0, 8, ST, 72)
            if kind == 'v':
                dr(b0, 8.5, SN, 56)
        elif kind == 'fill':
            for i in range(6):
                dr(b0, 6 + i * 0.5, SN, 62 + i * 8)
        elif kind == 'cad':
            dr(b0, 6.5, SN, 70)
            dr(b0, 7, BD, 112 + loud)
            dr(b0, 7, SN, 104)
            dr(b0, 8, SN, 72)
            dr(b0, 8.5, SN, 84)
        dr(b0, 0, CR if crash else SPL, 96 if crash else 46)
    elif kind == 'intro1':
        for pos, v in ((0, 118), (2, 104), (4, 104), (6, 112)):
            dr(b0, pos, BD, v)
            dr(b0, pos, SN, v - 22)
        dr(b0, 0, CR, 100)
        for i in range(11):                      # roll through the long beat
            dr(b0, 6.25 + i * 0.25, SN, 48 + i * 4)
    elif kind == 'run':
        for pos, v in ((0, 116), (2, 100), (4, 100), (6, 114)):
            dr(b0, pos, BD, v)
        if crash:
            dr(b0, 0, CR, 100)
        for i in range(12):
            dr(b0, i * 0.5, SN, 58 + i * 4)
        dr(b0, 6, SN, 108)
        dr(b0, 8, SN, 76)
        dr(b0, 8.5, SN, 88)
    elif kind == 'end':
        dr(b0, 0, BD, 120)
        dr(b0, 0, CR, 104)
        for i in range(1, 24):                   # long snare roll under the final trill
            dr(b0, i * 0.25, SN, 46 + i * 2)
        dr(b0, 6, BD, 124)
        dr(b0, 6, SN, 118)
        dr(b0, 6, CR, 112)


# ---------------------------------------------------------------- build
for bi, b in enumerate(FORM):
    b0 = bi * BAR
    loud = (b['vel'] - 100) // 2
    notes = parse(b['mel'], check_groups=(b['kind'] != 'end'))
    render_melody(b0, notes, b['vel'])
    chords = b['ch']

    # second trumpet
    if b['tp2']:
        for n in notes:
            if n['p'] is None:
                continue
            p = n['p'] if b['tp2'] == U else second_voice(n, chords[n['group']])
            v = b['vel'] - 10 + (8 if n['pos'] == 0 else 4 if n['gstart'] else -5)
            add('tp2', b0 + n['pos'] * E, gate(n['dur'] * E), p, v)

    # baritone: octave doubling or answer riff
    if b['bari'] == Dbl:
        for n in notes:
            if n['p'] is None:
                continue
            v = b['vel'] - 12 + (8 if n['pos'] == 0 else 4 if n['gstart'] else -5)
            add('bari', b0 + n['pos'] * E, gate(n['dur'] * E), n['p'] - 12, v)
    elif b['bari']:
        for n in parse(b['bari'], check_groups=False):
            if n['p'] is None:
                continue
            add('bari', b0 + n['pos'] * E, gate(n['dur'] * E), n['p'], 92 + (6 if n['pos'] == 6 else 0))

    # tuba + tenor horns
    if b['kind'] == 'n':
        nxt = FORM[bi + 1]['ch'][0] if bi + 1 < NBARS and FORM[bi + 1]['kind'] == 'n' else None
        render_normal_acc(b0, chords, nxt, bi, loud)
    elif b['kind'] == 'hits':
        for pos in GPOS:
            add('tuba', b0 + pos * E, 1.5 * E, 38, 112)
            for p in VOICE['D']:
                add('horns', b0 + pos * E, 1.0 * E, p, 84)
    elif b['kind'] == 'run':
        for n in notes:                          # tuba doubles the unison run two octaves down
            v = 108 if n['gstart'] else 96
            add('tuba', b0 + n['pos'] * E, gate(n['dur'] * E), n['p'] - 24, v)
        if notes[-1]['dur'] >= 3:                # intro: band lands on the tonic chord
            for p in VOICE['D']:
                add('horns', b0 + 6 * E, 2.2 * E, p, 88)
        else:
            for pos in GPOS:
                for p in VOICE['D' if pos < 6 else 'Eb']:
                    add('horns', b0 + pos * E, 0.6 * E, p, 82)
    elif b['kind'] == 'end':
        add('tuba', b0, 5.6 * E, 38, 116)
        add('tuba', b0 + 6 * E, 0.9 * E, 38, 124)
        for p in VOICE['D']:
            add('horns', b0, 5.6 * E, p, 92)
            add('horns', b0 + 6 * E, 0.9 * E, p, 108)
        add('tp2', b0, 5.6 * E, 66, 104)
        add('tp2', b0 + 6 * E, 0.9 * E, 66, 118)
        add('bari', b0, 5.6 * E, 57, 100)
        add('bari', b0 + 6 * E, 0.9 * E, 57, 114)

    render_drums(b0, b['drums'], b['crash'], loud)

# ---------------------------------------------------------------- write file
mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)

meta = mido.MidiTrack()
mid.tracks.append(meta)
meta.append(mido.MetaMessage('time_signature', numerator=9, denominator=8,
                             clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(QPM), time=0))
meta.append(mido.MetaMessage('track_name', name='Cocek 9/8 (2+2+2+3) in D Hijaz', time=0))
t_prev = 0
for bi, b in enumerate(FORM):
    if b['mark']:
        meta.append(mido.MetaMessage('marker', text=b['mark'], time=bi * BAR - t_prev))
        t_prev = bi * BAR
END_TICK = (NBARS - 1) * BAR + 7 * E
meta.append(mido.MetaMessage('end_of_track', time=END_TICK - t_prev))

SPEC = [  # key, track name, channel, GM program (0-based), volume, pan
    ('mel', 'Melody', 0, 56, 118, 58),
    ('tp2', 'Trumpet 2', 1, 56, 100, 72),
    ('horns', 'Tenor Horns', 2, 60, 96, 48),
    ('bari', 'Baritone Horn', 3, 57, 98, 40),
    ('tuba', 'Tuba (Helikon)', 4, 58, 112, 64),
    ('drums', 'Tapan and Snare', 9, None, 108, 64),
]
for key, name, ch, prog, vol, pan in SPEC:
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    ev = []   # (tick, order, message)
    for (t, d, p, v) in tracks[key]:
        ev.append((t, 2, mido.Message('note_on', channel=ch, note=p, velocity=v)))
        ev.append((t + d, 0, mido.Message('note_off', channel=ch, note=p, velocity=0)))
    if key == 'mel':
        for t, val in bends:
            ev.append((t, 1, mido.Message('pitchwheel', channel=ch, pitch=val)))
    ev.sort(key=lambda x: (x[0], x[1]))
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if prog is not None:
        tr.append(mido.Message('program_change', channel=ch, program=prog, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=7, value=vol, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=10, value=pan, time=0))
    now = 0
    for t, _, msg in ev:
        tr.append(msg.copy(time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=max(0, END_TICK - now)))

mid.save('out.mid')
print('bars', NBARS, 'seconds', round(mid.length, 2))
