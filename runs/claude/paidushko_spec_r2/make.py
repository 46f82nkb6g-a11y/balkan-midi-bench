"""Original paidushko horo, 5/8 (2+3), G mixolydian, zurna + drone zurna + tapan."""
import mido

PPQ = 480
E = PPQ // 2          # eighth note
BAR = 5 * E           # 5/8 bar
ORN = 60              # ornament note length (a 32nd)
GAP = 15              # articulation gap between main notes
ZURNA = 111           # GM Shanai, 0-based

NOTE = {'F4': 65, 'G4': 67, 'A4': 69, 'B4': 71, 'C5': 72, 'D5': 74,
        'E5': 76, 'F5': 77, 'G5': 79, 'A5': 81}
SCALE_PCS = {7, 9, 11, 0, 2, 4, 5}   # G A B C D E F


def step(p, d):
    p += d
    while p % 12 not in SCALE_PCS:
        p += d
    return p


# pitch:eighths[:ornament]   g = upper grace, m = upper mordent,
# w = lower mordent, t = short trill (all played on the beat)
SECTIONS = {
    'A': """G4:2:m A4:1 B4:1 C5:1 | D5:2:m D5:3:g | E5:1:g D5:1 C5:2:m B4:1 | A4:2:g A4:3:t |
            G4:2:m A4:1 B4:1 C5:1 | D5:2:m E5:1:g D5:1 C5:1 | B4:1:g A4:1 G4:2:m F4:1 | G4:2:g G4:3:g""",
    'B': """D5:2:m E5:1 F5:1 E5:1 | D5:1:g E5:1 D5:2:m C5:1 | D5:2:m E5:1 F5:1 G5:1 | F5:1:g E5:1 D5:3:t |
            E5:1:g E5:1:g F5:1 E5:1 D5:1 | C5:1:g C5:1:g D5:1 C5:1 B4:1 | A4:1 B4:1 C5:2:m B4:1 | A4:2:m G4:3:w""",
    'C': """G4:1 G4:1:g A4:2:m G4:1 | F4:2:g G4:3:m | G4:1:g A4:1 B4:2:m A4:1 | G4:2:g A4:3:t |
            B4:1:g B4:1:g C5:1 B4:1 A4:1 | A4:1:g A4:1:g B4:1 A4:1 G4:1 | F4:1 G4:1 A4:1:g G4:1 F4:1 | G4:2:m G4:3:g""",
    'D': """G5:2:m F5:1 E5:1 D5:1 | E5:1 F5:1 G5:3:t | G5:2:g A5:1 G5:1 F5:1 | E5:2:m D5:3:m |
            D5:.5 E5:.5 F5:.5 E5:.5 D5:1 C5:1 B4:1 | C5:.5 D5:.5 E5:.5 D5:.5 C5:1 B4:1 A4:1 |
            B4:1:g D5:1 C5:1:g B4:1 A4:1 | G4:2:m G4:3:g""",
    'E': """B4:1 C5:1 D5:2:m C5:1 | B4:1 A4:1 B4:3:m | B4:1:g C5:1 D5:2:m C5:1 | B4:1 A4:1 G4:3:w |
            C5:1 D5:1 E5:2:m D5:1 | C5:1 B4:1 A4:3:t | B4:1:g C5:1 D5:1:g C5:1 B4:1 | A4:2:m G4:3:w""",
}
FORM = ['A', 'A', 'B', 'B', 'C', 'C', 'D', 'D', 'E', 'E', 'A', 'A']


def parse(sec):
    bars = []
    for b in sec.replace('\n', ' ').split('|'):
        notes = []
        for tok in b.split():
            f = tok.split(':')
            notes.append((NOTE[f[0]], int(round(float(f[1]) * E)), f[2] if len(f) > 2 else None))
        assert sum(n[1] for n in notes) == BAR, b
        bars.append(notes)
    assert len(bars) == 8
    return bars


def render(start, p, dur, orn, vel):
    """Return [(tick, pitch, length, velocity)], ornaments written out on the beat."""
    if orn == 'g':
        seq = [step(p, +1), p]
    elif orn == 'm':
        seq = [p, step(p, +1), p]
    elif orn == 'w':
        seq = [p, step(p, -1), p]
    elif orn == 't':
        seq = [p, step(p, +1), p, step(p, +1), p]
    else:
        seq = [p]
    out, t = [], start
    for q in seq[:-1]:
        out.append((t, q, ORN, vel - 4))
        t += ORN
    out.append((t, seq[-1], start + dur - GAP - t, vel))
    return out


def melody_notes():
    out, t0 = [], 0
    for name in FORM:
        for bar in parse(SECTIONS[name]):
            t = t0
            for p, dur, orn in bar:
                pos = t - t0
                vel = 114 if pos == 0 else 106 if pos == 2 * E else 92 if pos % E == 0 else 86
                out += render(t, p, dur, orn, vel)
                t += dur
            t0 += BAR
    return out


def drum_notes():
    DUM, BOOM, TEK = 35, 41, 37      # heavy beater (kick + low tom), thin switch (side stick)
    out = []
    for i, name in enumerate(FORM):
        for b in range(8):
            t0 = (i * 8 + b) * BAR
            ev = [(0, DUM, 122), (0, BOOM, 94), (2 * E, DUM, 106), (2 * E, BOOM, 76),
                  (0, TEK, 70), (2 * E, TEK, 64)]
            if b == 7:                                   # roll into the next section
                ev += [(E, TEK, 58), (3 * E, TEK, 62), (3 * E + E // 2, TEK, 66),
                       (4 * E, TEK, 76), (4 * E + E // 2, TEK, 86)]
            elif b == 3:
                ev += [(E, TEK, 58), (E + E // 2, TEK, 46), (3 * E, TEK, 62), (4 * E, TEK, 76)]
            elif b % 2 == 1 or name == 'D':
                ev += [(E, TEK, 58), (3 * E, TEK, 62), (3 * E + E // 2, TEK, 48), (4 * E, TEK, 76)]
            else:
                ev += [(E, TEK, 58), (3 * E, TEK, 62), (4 * E, TEK, 74)]
            out += [(t0 + dt, n, 100, v) for dt, n, v in ev]
    return out


def drone_notes():
    total = len(FORM) * 8
    return [(b * BAR, NOTE['G4'], 4 * BAR - 12, 62) for b in range(0, total, 4)]


def track(name, ch, notes, end, program=None, volume=None, pan=None):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(mido.Message('program_change', channel=ch, program=program, time=0))
    if volume is not None:
        tr.append(mido.Message('control_change', channel=ch, control=7, value=volume, time=0))
    if pan is not None:
        tr.append(mido.Message('control_change', channel=ch, control=10, value=pan, time=0))
    ev = []
    for t, p, d, v in notes:
        ev.append((t, 1, p, v))
        ev.append((t + d, 0, p, 0))
    ev.sort(key=lambda e: (e[0], e[1]))      # note-offs before note-ons on the same tick
    now = 0
    for t, on, p, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p,
                               velocity=v, time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=end - now))
    return tr


def main():
    end = len(FORM) * 8 * BAR
    mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    cond = mido.MidiTrack()
    cond.append(mido.MetaMessage('time_signature', numerator=5, denominator=8,
                                 clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
    cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(230), time=0))
    cond.append(mido.MetaMessage('track_name', name='Paidushko horo', time=0))
    cond.append(mido.MetaMessage('end_of_track', time=end))
    mid.tracks.append(cond)
    mid.tracks.append(track('Melody', 0, melody_notes(), end, ZURNA, 118, 56))
    mid.tracks.append(track('Drone', 1, drone_notes(), end, ZURNA, 74, 76))
    mid.tracks.append(track('Tapan', 9, drum_notes(), end, None, 104, 64))
    mid.save('out.mid')


if __name__ == '__main__':
    main()
