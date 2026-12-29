#!/usr/bin/env python
"""Original rachenitsa in D hijaz, 7/8 (2+2+3), gaida + drone + tambura + tapan.

Writes out.mid in the current directory.
"""
import mido

TPQ = 480
E = TPQ // 2            # eighth note
BAR = 7 * E             # one 7/8 bar
GROUPS = (0, 2 * E, 4 * E)   # 2+2+3 group starts inside a bar

GRACE = 40              # single grace note ("cut"), played on the beat
MORD = (30, 28)         # mordent: main, upper neighbour, then main held

PITCH = {'A4': 69, 'Bb4': 70, 'C5': 72, 'D5': 74, 'Eb5': 75, 'F#5': 78,
         'G5': 79, 'A5': 81, 'Bb5': 82, 'C6': 84, 'D6': 86, 'Eb6': 87}
LADDER = sorted(PITCH.values())          # D hijaz: D Eb F# G A Bb C
DUR = {'s': E // 2, 'e': E, 'q': 2 * E, 'd': 3 * E}

# ---------------------------------------------------------------- melody
# token = pitch/duration[/ornament]; ornament: m = upper mordent, gX = grace X
A = [
    "F#5/e/gG5 G5/e A5/q/m A5/e/gBb5 Bb5/e A5/e",
    "G5/e/gA5 F#5/e G5/e A5/e G5/d/m",
    "F#5/e/gG5 G5/e A5/q/m Bb5/e/gC6 A5/e G5/e",
    "F#5/e/m Eb5/e F#5/e G5/e F#5/d/m",
    "F#5/e/gG5 G5/e A5/q/m A5/e/gBb5 Bb5/e A5/e",
    "G5/e/gA5 F#5/e G5/e/gA5 A5/e G5/e/m F#5/e Eb5/e",
    "D5/e/gF#5 Eb5/e F#5/e G5/e F#5/q/m Eb5/e",
    "D5/q/gA5 D5/q/gEb5 D5/d/m",
]
B = [
    "A5/q/m D6/q/gC6 C6/e/gD6 Bb5/e A5/e",
    "Bb5/e/gC6 C6/e Bb5/e A5/e G5/d/m",
    "A5/q/m C6/q/gD6 Bb5/e/gC6 A5/e G5/e",
    "A5/e/gBb5 Bb5/e A5/e G5/e F#5/d/m",
    "A5/q/m D6/q/gC6 C6/e/gD6 Bb5/e A5/e",
    "Bb5/e/gC6 C6/e Bb5/e A5/e G5/e/m F#5/e Eb5/e",
    "F#5/e/gA5 G5/e A5/e/gBb5 G5/e F#5/q/m Eb5/e",
    "D5/e/gA5 Eb5/e D5/q/gF#5 D5/d/m",
]
C = [
    "D5/q/m Eb5/e D5/e C5/q/gEb5 D5/e",
    "Eb5/e/gF#5 F#5/e G5/q/m F#5/q/gG5 Eb5/e",
    "D5/q/m Eb5/e D5/e C5/q/gEb5 D5/e",
    "Eb5/e/gF#5 F#5/e Eb5/e D5/e C5/d/m",
    "G5/q/m G5/e/gA5 A5/e Bb5/e/gC6 A5/e G5/e",
    "F#5/e/gA5 G5/e A5/e G5/e F#5/q/m Eb5/e",
    "D5/e/gF#5 Eb5/e F#5/e Eb5/e D5/q/m C5/e",
    "Eb5/q/gF#5 D5/q/gA5 D5/d/m",
]
D = [
    "A5/s Bb5/s A5/s G5/s F#5/e/gA5 G5/e A5/d/m",
    "Bb5/s C6/s Bb5/s A5/s G5/e/gBb5 A5/e Bb5/q/m A5/e",
    "A5/s Bb5/s A5/s G5/s F#5/e/gA5 G5/e A5/e/gBb5 G5/e F#5/e",
    "G5/e/m F#5/e G5/e Bb5/e A5/d/m",
    "D6/q/gC6 C6/e/gD6 Bb5/e A5/e/m Bb5/e C6/e",
    "Bb5/e/gC6 A5/e G5/e/gA5 A5/e Bb5/e/gC6 A5/e G5/e",
    "F#5/s G5/s F#5/s Eb5/s D5/e/gF#5 Eb5/e F#5/q/m Eb5/e",
    "D5/q/gA5 D5/q/gEb5 D5/d/m",
]
CHORDS = {
    'A': ['D', 'Gm', 'D', 'D', 'D', 'Cm', 'D', 'D'],
    'B': ['D', 'Gm', 'D', 'D', 'D', 'Gm', 'D', 'D'],
    'C': ['D', 'D', 'D', 'Cm', 'Gm', 'D', 'D', 'D'],
    'D': ['D', 'Gm', 'D', 'D', 'D', 'Gm', 'D', 'D'],
}
SECTIONS = {'A': A, 'B': B, 'C': C, 'D': D}
FORM = ['A', 'A', 'B', 'B', 'C', 'C', 'D', 'D']      # 8 x 8 = 64 bars

# tambura voicings, all above the D3 drone: (bass, alternate bass, triad)
VOICE = {
    'D':  (50, 57, (62, 66, 69)),
    'Gm': (55, 50, (62, 67, 70)),
    'Cm': (55, 60, (63, 67, 72)),
}

KICK, TOM, STICK = 36, 41, 37     # tapan: beater (dum) and thin switch (tek)
TAPAN = {
    'P1': [(0, KICK, 122), (0, TOM, 72), (2, STICK, 88), (4, KICK, 106)],
    'P2': [(0, KICK, 122), (0, TOM, 72), (2, STICK, 90), (4, KICK, 108),
           (5, STICK, 52), (6, STICK, 68)],
    'FILL': [(0, KICK, 122), (0, TOM, 72), (1, STICK, 50), (2, STICK, 92),
             (3, STICK, 56), (4, KICK, 112), (5, STICK, 74), (6, STICK, 90)],
    'END': [(0, KICK, 124), (0, TOM, 80), (2, KICK, 110), (2, STICK, 92),
            (4, KICK, 126), (4, TOM, 86)],
}


def accent(pos):
    """Melody velocity for a note starting at tick `pos` inside the bar."""
    if pos == GROUPS[0]:
        return 116
    if pos == GROUPS[2]:
        return 108
    if pos == GROUPS[1]:
        return 102
    return 86 if pos % E == 0 else 80


def melody_bar(spec, t0):
    """Return [(start, dur, pitch, vel)] for one bar, ornaments realised."""
    out, t = [], t0
    for tok in spec.split():
        parts = tok.split('/')
        p, d = PITCH[parts[0]], DUR[parts[1]]
        orn = parts[2] if len(parts) > 2 else None
        v = accent(t - t0)
        if orn == 'm':                       # upper mordent, on the beat
            up = LADDER[LADDER.index(p) + 1]
            out += [(t, MORD[0], p, v), (t + MORD[0], MORD[1], up, v - 6),
                    (t + sum(MORD), d - sum(MORD), p, v)]
        elif orn:                            # single grace note, on the beat
            out += [(t, GRACE, PITCH[orn[1:]], v - 4),
                    (t + GRACE, d - GRACE, p, v)]
        else:
            out.append((t, d, p, v))
        t += d
    assert t - t0 == BAR, (spec, t - t0)
    return out


def build():
    melody, tambura, tapan, markers = [], [], [], []
    nbars = len(FORM) * 8
    for si, name in enumerate(FORM):
        second = si % 2 == 1
        markers.append((si * 8 * BAR, name))
        for bi in range(8):
            bar = si * 8 + bi
            t0 = bar * BAR
            last = bar == nbars - 1
            melody += melody_bar(SECTIONS[name][bi], t0)

            # tambura: bass + strum on the three group starts, light upbeat
            bass, alt, tri = VOICE[CHORDS[name][bi]]
            hits = [(0, [bass], 108, 2), (0, tri, 94, 2),
                    (2, [alt], 86, 2), (2, tri, 80, 2),
                    (4, [bass], 100, 3 if last else 2),
                    (4, tri, 88, 3 if last else 2)]
            if not last:
                hits.append((6, tri[1:], 56, 1))
            for pos, notes, vel, length in hits:
                for n in notes:
                    tambura.append((t0 + pos * E, length * E - 12, n, vel))

            if last:
                pat = 'END'
            elif bi == 7 and second:
                pat = 'FILL'
            else:
                pat = 'P2' if bi % 2 else 'P1'
            for pos, n, vel in TAPAN[pat]:
                tapan.append((t0 + pos * E, E // 2, n, vel))
    return melody, tambura, tapan, markers, nbars * BAR


def track(name, channel, program, notes, total, volume=100, pan=64):
    ev = []
    for start, dur, pitch, vel in notes:
        ev.append((start, 1, mido.Message('note_on', channel=channel,
                                          note=pitch, velocity=vel)))
        ev.append((start + dur, 0, mido.Message('note_off', channel=channel,
                                                note=pitch, velocity=0)))
    ev.sort(key=lambda e: (e[0], e[1]))
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(mido.Message('program_change', channel=channel,
                               program=program, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=7,
                           value=volume, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=10,
                           value=pan, time=0))
    now = 0
    for tick, _, msg in ev:
        tr.append(msg.copy(time=tick - now))
        now = tick
    tr.append(mido.MetaMessage('end_of_track', time=total - now))
    return tr


def main():
    melody, tambura, tapan, markers, total = build()
    mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)

    cond = mido.MidiTrack()
    cond.append(mido.MetaMessage('track_name', name='Rachenitsa', time=0))
    cond.append(mido.MetaMessage('time_signature', numerator=7, denominator=8,
                                 clocks_per_click=24,
                                 notated_32nd_notes_per_beat=8, time=0))
    cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(210),
                                 time=0))
    now = 0
    for tick, name in markers:
        cond.append(mido.MetaMessage('marker', text=name, time=tick - now))
        now = tick
    cond.append(mido.MetaMessage('end_of_track', time=total - now))
    mid.tracks.append(cond)

    mid.tracks.append(track('Melody', 0, 109, melody, total, volume=118))
    # gaida drone pipe (ruchilo): one unbroken D3 under the whole tune
    mid.tracks.append(track('Drone', 1, 109, [(0, total, 50, 78)], total,
                            volume=84))
    mid.tracks.append(track('Tambura', 2, 25, tambura, total, volume=88,
                            pan=50))
    mid.tracks.append(track('Tapan', 9, None, tapan, total, volume=112))
    mid.save('out.mid')


if __name__ == '__main__':
    main()
