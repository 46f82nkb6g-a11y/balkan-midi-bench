#!/usr/bin/env python
"""Generate an original Thracian rachenitsa (7/8 = 2+2+3) as out.mid."""
import math
import random

import mido

TPQ = 480
E = TPQ // 2            # one eighth note
BAR = 7 * E
BPM = 232               # quarter = 232 -> eighth = 464/min, one bar = 0.905 s
GR = 60                 # grace note length (ticks, ~32 ms)
MO = 55                 # mordent note length (ticks)

STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
AMIN = {9, 11, 0, 2, 4, 5, 7}       # A B C D E F G
HIJAZ = {9, 10, 1, 2, 4, 5, 7}      # A Bb C# D E F G


def pitch(name):
    acc, rest = 0, name[1:]
    if rest[0] == '#':
        acc, rest = 1, rest[1:]
    elif rest[0] == 'b':
        acc, rest = -1, rest[1:]
    return 12 * (int(rest) + 1) + STEP[name[0]] + acc


def upper(p, scale):
    q = p + 1
    while q % 12 not in scale:
        q += 1
    return q


def parse_bar(s):
    out = []
    for tok in s.split():
        name, _, d = tok.partition(':')
        out.append((pitch(name), int(d) if d else 1))
    assert sum(d for _, d in out) == 7, s
    return out


# ---------------------------------------------------------------- the tune
# Each strain ("kolyano") is 4 bars, played twice (v0 then v1).
STRAINS = {
    'A': dict(scale=AMIN, v=[
        (["A4:2 B4 C5 D5 C5 B4", "C5:2 B4 A4 B4 A4 G4",
          "A4 B4 C5 D5 E5:2 D5", "C5:2 B4:2 A4:3"],
         ["Am Am Am", "Am Am G", "Am Am Am", "Am G Am"]),
        (["A4:2 B4 C5 D5 C5 B4", "C5:2 B4 A4 B4 A4 G4",
          "A4 B4 C5 D5 E5 D5 C5", "B4:2 A4 G4 A4:3"],
         ["Am Am Am", "Am Am G", "Am Am Am", "G G Am"])]),
    'B': dict(scale=AMIN, v=[
        (["E5 F5 G5 F5 E5:2 D5", "D5 E5 F5 E5 D5:2 C5",
          "C5 D5 E5 D5 C5 B4 A4", "B4:2 C5 B4 A4:3"],
         ["C C C", "Dm Dm Dm", "Am Am Am", "G G Am"]),
        (["E5:2 G5 F5 E5:2 D5", "D5:2 F5 E5 D5:2 C5",
          "C5 D5 E5 D5 C5 B4 A4", "B4:2 C5 B4 A4:3"],
         ["C C C", "Dm Dm Dm", "Am Am Am", "G G Am"])]),
    'C': dict(scale=AMIN, v=[
        (["C5:2 E5:2 G5 F5 E5", "D5:2 F5:2 E5 D5 C5",
          "B4 C5 D5 E5 F5 E5 D5", "E5:2 C5:2 C5:3"],
         ["C C C", "G G C", "G G G", "C C C"]),
        (["C5:2 E5:2 G5 F5 E5", "D5:2 F5:2 E5 D5 C5",
          "B4 C5 D5 E5 F5 E5 D5", "C5 D5 C5 B4 A4:3"],
         ["C C C", "G G C", "G G G", "Am G Am"])]),
    'D': dict(scale=HIJAZ, v=[
        (["C#5:2 D5 C#5 Bb4 C#5 D5", "E5:2 D5 C#5 D5:2 C#5",
          "D5 C#5 Bb4 A4 Bb4 C#5 Bb4", "A4:2 G4 Bb4 A4:3"],
         ["A A A", "A A A", "Gm Gm Gm", "A Gm A"]),
        (["C#5:2 D5 C#5 Bb4 C#5 D5", "E5 F5 E5 D5 C#5:2 D5",
          "D5 C#5 Bb4 A4 Bb4 C#5 Bb4", "A4:2 G4 Bb4 A4:3"],
         ["A A A", "A A A", "Gm Gm Gm", "A Gm A"])]),
    'E': dict(scale=AMIN, v=[
        (["E5:2 G5:2 F5 E5:2", "D5:2 F5:2 E5 D5:2",
          "C5 D5 E5 F5 E5 D5 C5", "D5 C5 B4 G4 A4:3"],
         ["C C C", "Dm Dm Dm", "Am Am Am", "G G Am"])] * 2),
    'F': dict(scale=AMIN, v=[
        (["C5 A4 D5 A4 E5 D5 C5", "D5 A4 E5 A4 F5 E5 D5",
          "E5 A4 F5 A4 G5 F5 E5", "D5:2 C5 B4 A4:3"],
         ["Am Am Am", "Dm Dm Dm", "Am Dm C", "G G Am"])] * 2),
}

# (strain, variant, gadulka on?, kaval transposition or None)
PLAN = [
    ('A', 0, False, None), ('A', 1, True, None),
    ('B', 0, True, None),  ('B', 1, True, 12),
    ('C', 0, True, 12),    ('C', 1, True, 12),
    ('D', 0, True, None),  ('D', 1, True, 0),
    ('E', 0, True, 12),    ('E', 1, True, 12),
    ('F', 0, False, None), ('F', 1, True, None),
    ('A', 0, True, 12),    ('A', 1, True, 12),
    ('B', 0, True, 12),    ('B', 1, True, 12),
]
NBARS = len(PLAN) * 4 + 1            # + final tonic bar
FINAL = (NBARS - 1) * BAR

CHORDS = {                            # bass root, bass alternate, strum
    'Am': (45, 52, [57, 60, 64]),
    'G':  (43, 50, [55, 59, 62]),
    'C':  (48, 55, [55, 60, 64]),
    'Dm': (50, 45, [57, 62, 65]),
    'A':  (45, 52, [57, 61, 64]),
    'Gm': (43, 50, [55, 58, 62]),
    'Bb': (46, 53, [58, 62, 65]),
}

ACC = {0: 114, 2: 100, 4: 107}        # 2+2+3 accents; other eighths = 86


# ------------------------------------------------------- melodic realisation
def main_notes(include, transpose=0):
    """Flatten the plan into grid notes for the plays selected by include()."""
    notes = []
    for k, (name, var, gad, kav) in enumerate(PLAN):
        if not include(k):
            continue
        tr = transpose(k) if callable(transpose) else transpose
        st = STRAINS[name]
        bars, _ = st['v'][var]
        for b, bar in enumerate(bars):
            t = (k * 4 + b) * BAR
            pos = 0
            for pch, d in parse_bar(bar):
                notes.append(dict(start=t + pos * E, dur=d * E, pitch=pch + tr,
                                  idx=pos, scale=st['scale'],
                                  phrase_end=(b == 3 and pos + d == 7)))
                pos += d
    notes.append(dict(start=FINAL, dur=4 * E, pitch=69 + (transpose(len(PLAN) - 1)
                      if callable(transpose) else transpose), idx=0, scale=AMIN,
                      phrase_end=True))
    return notes


def realize(notes, rng, p_mord, p_grace, p_short, cut, gap, breath, vibrato):
    out, bends = [], []
    for n in notes:
        vel = ACC.get(n['idx'], 86) + rng.randint(-3, 3)
        d_e = n['dur'] // E
        onbeat = n['idx'] in ACC
        prev = out[-1] if out else None
        adjacent = prev is not None and prev[0] + prev[1] == n['start']
        orn = None
        if cut and adjacent and prev[2] == n['pitch']:
            orn = 'grace'                       # bagpipe re-articulation
        elif onbeat and d_e >= 2:
            r = rng.random()
            orn = 'mordent' if r < p_mord else 'grace' if r < p_mord + p_grace else None
        elif onbeat and rng.random() < p_short:
            orn = 'grace'
        if orn == 'grace' and not (adjacent and prev[1] - GR >= 50):
            orn = 'mordent' if d_e >= 2 else None
        up = upper(n['pitch'], n['scale'])
        if orn == 'grace':
            if up == prev[2]:
                up = upper(up, n['scale'])
            prev[1] -= GR
            out.append([n['start'] - GR, GR, up, vel - 22])
            out.append([n['start'], n['dur'], n['pitch'], vel])
        elif orn == 'mordent':
            out.append([n['start'], MO, n['pitch'], vel])
            out.append([n['start'] + MO, MO, up, vel - 18])
            out.append([n['start'] + 2 * MO, n['dur'] - 2 * MO, n['pitch'], vel - 8])
        else:
            out.append([n['start'], n['dur'], n['pitch'], vel])
        if vibrato and d_e >= 3:                # finger vibrato on cadence notes
            t0, t1 = n['start'] + E, n['start'] + n['dur'] - 20
            for t in range(t0, t1, 24):
                bends.append((t, int(420 * math.sin(2 * math.pi * (t - t0) / 300))))
            bends.append((t1, 0))
        if n['phrase_end'] and breath:
            out[-1][1] -= breath
    for o in out:
        if o[1] > 2 * gap + 40:
            o[1] -= gap
    return out, bends


# ----------------------------------------------------------- accompaniment
def tambura():
    ev = []

    def strum(t, ch, vel, dur):
        for i, pch in enumerate(CHORDS[ch][2]):
            ev.append([t + 5 * i, dur, pch, vel - 3 * i])

    for k, (name, var, _, _) in enumerate(PLAN):
        _, chords = STRAINS[name]['v'][var]
        for b, cs in enumerate(chords):
            c1, c2, c3 = cs.split()
            t = (k * 4 + b) * BAR
            if b == 3:                          # cadence: three unison strokes
                for pos, c, v in ((0, c1, 108), (2, c2, 98), (4, c3, 104)):
                    ev.append([t + pos * E, 300, CHORDS[c][0], v])
                    strum(t + pos * E, c, v - 14, 300)
                strum(t + 6 * E, c3, 66, 130)
                continue
            ev.append([t, 215, CHORDS[c1][0], 104])
            strum(t + E, c1, 66, 130)
            ev.append([t + 2 * E, 215, CHORDS[c2][1 if c2 == c1 else 0], 92])
            strum(t + 3 * E, c2, 64, 130)
            ev.append([t + 4 * E, 215, CHORDS[c3][0], 98])
            strum(t + 5 * E, c3, 62, 130)
            strum(t + 6 * E, c3, 72, 130)
    ev.append([FINAL, 4 * E, 45, 110])
    strum(FINAL, 'Am', 100, 4 * E)
    return ev


def tapan():
    BOOM, BODY, STICK = 36, 41, 37
    ev = []

    def boom(t, v):
        ev.append([t, 120, BOOM, v])
        ev.append([t, 120, BODY, v - 28])

    for bar in range(NBARS - 1):
        t, b = bar * BAR, bar % 4
        if b in (0, 2):                         # DUM - tek - DUM tek tek
            boom(t, 120)
            for pos, v in ((2, 92), (5, 62), (6, 76)):
                ev.append([t + pos * E, 80, STICK, v])
            boom(t + 4 * E, 108)
        elif b == 1:
            boom(t, 118)
            for pos, v in ((1, 52), (2, 94), (3, 52), (6, 76)):
                ev.append([t + pos * E, 80, STICK, v])
            boom(t + 4 * E, 108)
        else:                                   # cadence bar: three heavy beats
            boom(t, 122)
            boom(t + 2 * E, 104)
            boom(t + 4 * E, 114)
            for pos, v in ((2, 90), (4, 94), (6, 80)):
                ev.append([t + pos * E, 80, STICK, v])
    boom(FINAL, 124)
    ev.append([FINAL, 80, STICK, 100])
    return ev


def drone():
    ev = [[k * 4 * BAR, 4 * BAR, 45, 62] for k in range(len(PLAN))]
    ev.append([FINAL, 4 * E, 45, 66])
    return ev


# ------------------------------------------------------------------ output
def track(name, channel, program, notes, bends=(), volume=100, pan=64):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    evs = []
    if program is not None:
        tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=7, value=volume, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=10, value=pan, time=0))
    for s, d, pch, v in notes:
        v = max(1, min(127, v))
        evs.append((s, 2, mido.Message('note_on', channel=channel, note=pch, velocity=v)))
        evs.append((s + d, 0, mido.Message('note_off', channel=channel, note=pch, velocity=0)))
    for t, val in bends:
        evs.append((t, 1, mido.Message('pitchwheel', channel=channel, pitch=val)))
    evs.sort(key=lambda e: (e[0], e[1]))
    now = 0
    for t, _, msg in evs:
        tr.append(msg.copy(time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=max(0, NBARS * BAR - now)))
    return tr


def main():
    mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage('time_signature', numerator=7, denominator=8,
                                 clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
    meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
    meta.append(mido.MetaMessage('key_signature', key='Am', time=0))
    meta.append(mido.MetaMessage('track_name', name='Trakiyska rachenitsa', time=0))
    meta.append(mido.MetaMessage('end_of_track', time=NBARS * BAR))
    mid.tracks.append(meta)

    gaida, bends = realize(main_notes(lambda k: True), random.Random(11),
                           p_mord=0.50, p_grace=0.30, p_short=0.20,
                           cut=True, gap=0, breath=0, vibrato=True)
    gadulka, _ = realize(main_notes(lambda k: PLAN[k][2]), random.Random(23),
                         p_mord=0.30, p_grace=0.25, p_short=0.08,
                         cut=False, gap=8, breath=40, vibrato=False)
    kaval, _ = realize(main_notes(lambda k: PLAN[k][3] is not None,
                                  transpose=lambda k: PLAN[k][3] or 0),
                       random.Random(37), p_mord=0.35, p_grace=0.20, p_short=0.10,
                       cut=False, gap=12, breath=110, vibrato=False)
    for part, scale in ((gadulka, 0.86), (kaval, 0.84)):
        for o in part:
            o[3] = int(o[3] * scale)

    mid.tracks.append(track('Melody', 0, 109, gaida, bends, volume=118, pan=64))   # gaida
    mid.tracks.append(track('Gadulka', 1, 110, gadulka, volume=92, pan=44))
    mid.tracks.append(track('Kaval', 2, 73, kaval, volume=88, pan=84))
    mid.tracks.append(track('Tambura', 3, 25, tambura(), volume=84, pan=54))
    mid.tracks.append(track('Gaida drone', 4, 109, drone(), volume=70, pan=64))
    mid.tracks.append(track('Tapan', 9, None, tapan(), volume=112, pan=64))
    mid.save('out.mid')


if __name__ == '__main__':
    main()
