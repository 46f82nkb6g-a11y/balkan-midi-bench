#!/usr/bin/env python
"""Generates out.mid: an original Thracian rachenitsa, 7/8 (2+2+3), A hijaz.

Form: chain of 4-bar kolena, each repeated (K1..K8, then K1 again) + final bar.
Ensemble: gaida (lead + drone), kaval, gadulka, tambura, tapan.
"""
import random
import mido

random.seed(11)

PPQ = 480
E = PPQ // 2            # one eighth = the fast pulse
BAR = 7 * E
QPM = 232               # quarter = 232  ->  eighth = 464/min, bar ~0.905 s
GR = 70                 # grace-note length (ticks, ~38 ms)
MO = 55                 # mordent element length (ticks, ~30 ms)

STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SCALE = {9, 10, 1, 2, 4, 5, 7}          # A hijaz: A Bb C# D E F G


def pitch(name):
    letter, rest, acc = name[0], name[1:], 0
    while rest[0] in '#b':
        acc += 1 if rest[0] == '#' else -1
        rest = rest[1:]
    return 12 * (int(rest) + 1) + STEP[letter] + acc


def up(p, n=1):
    for _ in range(n):
        p += 1
        while p % 12 not in SCALE:
            p += 1
    return p


def down(p, n=1):
    for _ in range(n):
        p -= 1
        while p % 12 not in SCALE:
            p -= 1
    return p


# ---------------------------------------------------------------- melody
# token = Pitch:eighths[ornament]   g = upper grace, G = lower grace,
# m = upper mordent, t = mordent + second tap (long notes)
K = {
    '1a': ["A4:2m C#5:2 D5:1 C#5:1 Bb4:1",
           "C#5:2g D5:2 E5:3m",
           "F5:2g E5:2 D5:1 C#5:1 Bb4:1",
           "C#5:1 Bb4:1 A4:2g A4:3g"],
    '1b': ["A4:2m C#5:2g D5:1 C#5:1 Bb4:1",
           "C#5:2 D5:2m E5:3t",
           "F5:2g E5:2m D5:1 C#5:1 Bb4:1",
           "C#5:1 Bb4:1 A4:1 G4:1 A4:3m"],
    '2a': ["C#5:1g D5:1 C#5:1 Bb4:1 A4:1 Bb4:1 C#5:1",
           "D5:2m E5:1 D5:1 C#5:2 Bb4:1",
           "C#5:1 D5:1 C#5:1 Bb4:1 A4:1 Bb4:1 C#5:1",
           "Bb4:1 A4:1 G4:2 A4:3m"],
    '2b': ["C#5:1g D5:1 C#5:1 Bb4:1 A4:1 Bb4:1 C#5:1",
           "D5:2g E5:1 D5:1 C#5:2m Bb4:1",
           "C#5:1 D5:1 C#5:1 Bb4:1 A4:1 Bb4:1 C#5:1",
           "Bb4:1 A4:1 G4:2m A4:3g"],
    '3a': ["E5:2m G5:2g F5:1 E5:1 D5:1",
           "E5:1 F5:1 E5:1 D5:1 E5:3m",
           "E5:2g G5:2g F5:1 E5:1 D5:1",
           "C#5:1 D5:1 C#5:1 Bb4:1 A4:3g"],
    '3b': ["E5:2m G5:2m F5:1 E5:1 D5:1",
           "E5:1g F5:1 E5:1 D5:1 E5:3t",
           "E5:2g G5:2g F5:1 E5:1 D5:1",
           "C#5:1 D5:1 C#5:1 Bb4:1 A4:3m"],
    '4a': ["A5:2g G5:1 F5:1 G5:1 F5:1 E5:1",
           "F5:1 G5:1 A5:2g A5:3g",
           "A5:2g G5:1 F5:1 G5:1 F5:1 E5:1",
           "D5:1 C#5:1 Bb4:2m A4:3g"],
    '4b': ["A5:2m G5:1 F5:1 G5:1g F5:1 E5:1",
           "F5:1 G5:1 A5:2m A5:3g",
           "A5:2g G5:1 F5:1 G5:1 F5:1 E5:1",
           "D5:1 C#5:1 Bb4:2 A4:3m"],
    '5a': ["A4:2m D5:2g E5:2 F5:1",
           "G5:2g F5:1 E5:1 F5:3m",
           "D5:2m D5:2g E5:2 F5:1",
           "E5:1 D5:1 C#5:1 Bb4:1 A4:3m"],
    '5b': ["A4:2g D5:2g E5:2m F5:1",
           "G5:2m F5:1 E5:1 F5:3t",
           "D5:2m D5:2g E5:2 F5:1",
           "E5:1 D5:1 C#5:1 Bb4:1 A4:3g"],
    '6a': ["F5:1g G5:1 F5:1 E5:1 D5:1 E5:1 F5:1",
           "E5:1g F5:1 E5:1 D5:1 C#5:1 D5:1 E5:1",
           "D5:1g E5:1 D5:1 C#5:1 Bb4:1 C#5:1 D5:1",
           "C#5:2m Bb4:2 A4:3g"],
    '6b': ["F5:1g G5:1 F5:1 E5:1 D5:1 E5:1 F5:1",
           "E5:1g F5:1 E5:1 D5:1 C#5:1 D5:1 E5:1",
           "D5:1g E5:1 D5:1 C#5:1 Bb4:1 C#5:1 D5:1",
           "C#5:2g Bb4:2m A4:3m"],
    '7a': ["C#5:1 A4:1 D5:1 A4:1 E5:1 D5:1 C#5:1",
           "D5:1 C#5:1 Bb4:2m C#5:3m",
           "C#5:1g A4:1 D5:1 A4:1 E5:1 D5:1 C#5:1",
           "Bb4:1 C#5:1 Bb4:1 G4:1 A4:3m"],
    '7b': ["C#5:1g A4:1 D5:1 A4:1 E5:1 D5:1 C#5:1",
           "D5:1 C#5:1 Bb4:2 C#5:3t",
           "C#5:1g A4:1 D5:1 A4:1 E5:1 D5:1 C#5:1",
           "Bb4:1 C#5:1 Bb4:1 G4:1 A4:3g"],
    '8a': ["E5:1g F5:1 G5:1 A5:1 G5:1 F5:1 E5:1",
           "F5:1 E5:1 F5:1 G5:1 F5:1 E5:1 D5:1",
           "E5:1 D5:1 C#5:1 D5:1 E5:1 D5:1 C#5:1",
           "D5:1 C#5:1 Bb4:2m A4:3g"],
    '8b': ["E5:1g F5:1 G5:1 A5:1 G5:1 F5:1 E5:1",
           "F5:1g E5:1 F5:1 G5:1 F5:1 E5:1 D5:1",
           "E5:1 D5:1 C#5:1 D5:1 E5:1 D5:1 C#5:1",
           "D5:1 C#5:1 Bb4:2 A4:3m"],
    '9a': ["A4:2g C#5:2 D5:1 C#5:1 Bb4:1",
           "C#5:2g D5:2 E5:3m",
           "F5:2g E5:2 D5:1 C#5:1 Bb4:1",
           "C#5:1 Bb4:1 A4:2g A4:3g"],
    '9b': ["A4:2m C#5:2g D5:1 C#5:1 Bb4:1",
           "C#5:2 D5:2m E5:3t",
           "F5:2g E5:2m D5:1 C#5:1 Bb4:1",
           "C#5:1 Bb4:1 A4:1 G4:1 A4:1 Bb4:1 G4:1"],
    'end': ["A4:4m"],
}

# chords per bar: one name, or three (one per beat of 2+2+3)
CHORDS = {
    '1': ["A", "A", "Dm,Dm,Gm", "A"],
    '2': ["A", "Dm,Dm,A", "A", "Gm,Gm,A"],
    '3': ["A,A,Dm", "Dm,Dm,A", "A,A,Dm", "A,Gm,A"],
    '4': ["Dm,Gm,A", "Dm,A,A", "Dm,Gm,A", "Gm,Gm,A"],
    '5': ["Dm", "Gm,Gm,Dm", "Dm", "A,Gm,A"],
    '6': ["Dm", "A", "Gm", "A,Gm,A"],
    '7': ["A", "Gm,Gm,A", "A", "Gm,Gm,A"],
    '8': ["A", "Dm,Gm,Dm", "A", "Gm,Gm,A"],
    '9': ["A", "A", "Dm,Dm,Gm", "A"],
}
# tambura voicings: (bass on beat 1, bass on beat 3, upper strings)
VOICE = {
    'A':  (57, 52, [61, 64, 69]),
    'Dm': (50, 57, [57, 62, 65]),
    'Gm': (55, 50, [58, 62, 67]),
}

# arrangement: section -> (kaval transpose | None, gadulka, tambura, tapan)
ARR = [
    ('1a', None, False, False, 'basic'),
    ('1b', None, False, True,  'basic'),
    ('2a', None, True,  True,  'basic'),
    ('2b', None, True,  True,  'drive+fill'),
    ('3a', 0,    False, True,  'basic'),
    ('3b', 0,    True,  True,  'drive'),
    ('4a', 0,    True,  True,  'drive'),
    ('4b', 0,    True,  True,  'drive+fill'),
    ('5a', None, True,  True,  'basic'),
    ('5b', 12,   True,  True,  'drive'),
    ('6a', 0,    True,  True,  'drive'),
    ('6b', 0,    True,  True,  'drive+fill'),
    ('7a', None, False, False, 'solo'),
    ('7b', None, True,  True,  'drive+fill'),
    ('8a', 0,    True,  True,  'drive'),
    ('8b', 0,    True,  True,  'drive+fill'),
    ('9a', 12,   True,  True,  'drive'),
    ('9b', 12,   True,  True,  'drive+fill'),
]


def parse(bars, bar0):
    """-> list of (start_tick, dur_ticks, pitch, ornament, pos_in_bar)."""
    seq = []
    for i, bar in enumerate(bars):
        pos = 0
        for tok in bar.split():
            name, rest = tok.split(':')
            orn = rest[-1] if rest[-1].isalpha() else ''
            d = int(rest.rstrip('gGmt'))
            seq.append(((bar0 + i) * BAR + pos * E, d * E, pitch(name), orn, pos))
            pos += d
        assert pos in (7, 4), (bar, pos)
    return seq


def realize(seq, allowed, tr=0, base=92, gap=4):
    """Turn the skeleton into notes [start, end, pitch, vel] with ornaments."""
    out = []
    prev = None
    for start, dur, p, orn, pos in seq:
        p += tr
        acc = {0: 16, 2: 5, 4: 10}.get(pos, -7)
        v = max(30, min(127, base + acc + random.randint(-3, 3)))
        o = orn if orn in allowed else ''
        end = start + dur
        if o in ('g', 'G') and start > 0 and out and out[-1][1] == start:
            gp = up(p) if o == 'g' else down(p)
            if gp == prev:
                gp = up(p, 2)
            elif prev is not None and gp - prev > 7:   # wide join: flick from below
                gp = down(p)
            out[-1][1] = start - GR
            out.append([start - GR, start, gp, v - 24])
            out.append([start, end, p, v])
        elif o in ('m', 't') and dur >= 2 * E:
            u = up(p)
            out.append([start, start + MO, p, v])
            out.append([start + MO, start + 2 * MO, u, v - 22])
            if o == 't' and dur >= 3 * E:
                out.append([start + 2 * MO, start + E, p, v - 6])
                out.append([start + E, start + E + MO, u, v - 26])
                out.append([start + E + MO, end, p, v - 12])
            else:
                out.append([start + 2 * MO, end, p, v - 6])
        else:
            out.append([start, end, p, v])
        prev = p
    for n in out:                       # tiny articulation gap, keeps line monophonic
        if n[1] - n[0] > 60:
            n[1] -= gap
    return out


def tambura_bar(bar, spec, drive, base=70):
    names = spec.split(',')
    if len(names) == 1:
        names = names * 3
    t0 = bar * BAR
    hits = [(0, 0, 'full', 18), (2, 1, 'chord', 2), (4, 2, 'full', 10), (6, 2, 'up', -16)]
    if drive:
        hits.insert(3, (5, 2, 'up', -20))
    out = []
    for pos, slot, kind, dv in hits:
        b1, b3, ch = VOICE[names[slot]]
        t = t0 + pos * E
        v = base + dv + random.randint(-3, 3)
        if kind == 'full':
            bass = b1 if pos == 0 else b3
            ln = 200 if (drive and pos == 4) else 300
            out.append([t, t + ln, bass, v + 4])
            for i, n in enumerate(ch):
                if n != bass:
                    out.append([t + 6 * (i + 1), t + ln - 30, n, v - 8])
        elif kind == 'chord':
            for i, n in enumerate(ch):
                out.append([t + 6 * i, t + 220, n, v])
        else:                            # light up-stroke, top strings first
            for i, n in enumerate(reversed(ch[1:])):
                out.append([t + 5 * i, t + 150, n, v])
    return out


KICK, STICK = 36, 37                     # tapan: heavy beater / thin switch


def tapan_bar(bar, kind):
    pat = {
        'basic': [(0, KICK, 114), (2, STICK, 74), (4, KICK, 100), (6, STICK, 56)],
        'solo':  [(0, KICK, 116), (2, STICK, 78), (3, STICK, 46), (4, KICK, 102),
                  (5, STICK, 50), (6, STICK, 62)],
        'drive': [(0, KICK, 118), (2, STICK, 80), (4, KICK, 104), (5, STICK, 50),
                  (6, STICK, 64)],
        'fill':  [(0, KICK, 118), (1, STICK, 50), (2, STICK, 84), (3, STICK, 54),
                  (4, KICK, 108), (5, STICK, 66), (6, STICK, 78)],
        'end':   [(0, KICK, 124), (0, STICK, 96)],
    }[kind]
    t0 = bar * BAR
    return [[t0 + pos * E, t0 + pos * E + 80, n, v + random.randint(-3, 3)]
            for pos, n, v in pat]


# ---------------------------------------------------------------- build
tam, tap, drone = [], [], []
mel_seq, kav_seq, gad_seq = [], [], []
bar = 0
for sec, kv, gd, tb, tp in ARR:
    seq = parse(K[sec], bar)
    mel_seq += seq
    if kv is not None:
        kav_seq += [(s, d, p + kv, o, pos) for s, d, p, o, pos in seq]
    if gd:
        gad_seq += seq
    for i in range(4):
        if tb:
            tam += tambura_bar(bar + i, CHORDS[sec[0]][i], 'drive' in tp)
        kind = tp.split('+')[0]
        if tp.endswith('+fill') and i == 3:
            kind = 'fill'
        tap += tapan_bar(bar + i, kind)
    drone.append([bar * BAR, (bar + 4) * BAR - 10, 45, 60])
    bar += 4

# final bar: everybody lands on the tonic and stops
seq = parse(K['end'], bar)
mel_seq += seq
kav_seq += [(s, d, p + 12, o, pos) for s, d, p, o, pos in seq]
gad_seq += seq
mel = realize(mel_seq, 'gGmt', base=94)
kav = realize(kav_seq, 'mt', base=78, gap=14)
gad = realize(gad_seq, 'g', base=70, gap=8)
t0 = bar * BAR
tam.append([t0, t0 + 4 * E, 45, 92])
for i, n in enumerate([57, 61, 64, 69]):
    tam.append([t0 + 6 * (i + 1), t0 + 4 * E, n, 84])
tap += tapan_bar(bar, 'end')
drone.append([t0, t0 + 4 * E, 45, 60])
bar += 1
TOTAL = bar * BAR


def track(name, ch, program, notes, vol=100, pan=64):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    ev = []
    if program is not None:
        ev.append((0, 0, mido.Message('program_change', channel=ch, program=program)))
    ev.append((0, 0, mido.Message('control_change', channel=ch, control=7, value=vol)))
    ev.append((0, 0, mido.Message('control_change', channel=ch, control=10, value=pan)))
    for s, e, p, v in notes:
        v = max(1, min(127, v))
        ev.append((s, 2, mido.Message('note_on', channel=ch, note=p, velocity=v)))
        ev.append((e, 1, mido.Message('note_off', channel=ch, note=p, velocity=0)))
    ev.sort(key=lambda x: (x[0], x[1]))
    t = 0
    for tick, _, msg in ev:
        tr.append(msg.copy(time=tick - t))
        t = tick
    tr.append(mido.MetaMessage('end_of_track', time=0))
    return tr


mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
cond = mido.MidiTrack()
cond.append(mido.MetaMessage('time_signature', numerator=7, denominator=8,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(QPM), time=0))
cond.append(mido.MetaMessage('track_name', name='Rachenitsa (Thrace) 7/8 2+2+3', time=0))
cond.append(mido.MetaMessage('end_of_track', time=TOTAL))
mid.tracks.append(cond)
mid.tracks.append(track('Melody', 0, 109, mel, vol=112, pan=64))          # gaida
mid.tracks.append(track('Kaval', 1, 73, kav, vol=92, pan=44))            # flute
mid.tracks.append(track('Gadulka', 2, 110, gad, vol=84, pan=84))         # fiddle
mid.tracks.append(track('Tambura', 3, 25, tam, vol=90, pan=74))          # steel-string
mid.tracks.append(track('Gaida drone', 4, 109, drone, vol=72, pan=64))   # ruchilo on A
mid.tracks.append(track('Tapan', 9, None, tap, vol=110, pan=64))         # channel 10
mid.save('out.mid')
print('bars', bar, 'seconds', round(mid.length, 2))
