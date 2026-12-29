"""Original paidushko horo, 5/8 (2+3), G mixolydian, zurna + drone zurna + tapan."""
import mido

TPQ = 480
E = TPQ // 2            # eighth note
BAR = 5 * E
GRACE = 60              # 32nd-note grace (cut), played before the beat
MORD = 55               # each of the two quick notes of a mordent
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SCALE = {7, 9, 11, 0, 2, 4, 5}          # G A B C D E F


def pitch(name):
    return 12 * (int(name[1]) + 1) + NAMES[name[0]]


def step(p, n):
    """Move n scale steps (n may be negative) inside G mixolydian."""
    d = 1 if n > 0 else -1
    for _ in range(abs(n)):
        p += d
        while p % 12 not in SCALE:
            p += d
    return p


# note:eighths[:ornament]   g = upper grace, G = grace a third above,
# l = lower grace, m = upper mordent.  '|' marks the 2+3 split.
A = ["G4:2 | D5:2:m D5:1:g",
     "E5:1 D5:1 | C5:2:m B4:1",
     "C5:1 D5:1 | C5:1 B4:1 A4:1",
     "B4:2:g | A4:3:m",
     "G4:2 | D5:2:m D5:1:g",
     "E5:1 D5:1 | C5:2 B4:1",
     "C5:1:g B4:1 | A4:2:m F4:1",
     "G4:2:g | G4:3:m"]
B = ["D5:1 E5:1 | F5:2:m E5:1",
     "D5:2:g | E5:1 D5:1 C5:1",
     "D5:1 E5:1 | F5:2:m E5:1",
     "D5:2:g | D5:3:m",
     "F5:1 E5:1 | D5:2:m E5:1",
     "D5:1 C5:1 | B4:2:m C5:1",
     "D5:1:g C5:1 | B4:1 A4:1 B4:1",
     "A4:2:m | G4:3:m"]
C = ["G5:2 | G5:1:g F5:1 E5:1",
     "F5:2:m | F5:1:g E5:1 D5:1",
     "E5:1 F5:1 | G5:2:m F5:1",
     "E5:2:g | D5:3:m",
     "G5:2:m | G5:1:g F5:1 E5:1",
     "F5:2 | F5:1:g E5:1 D5:1",
     "E5:1:g D5:1 | C5:1 B4:1 A4:1",
     "B4:1 A4:1 | G4:3:m"]
D = ["G4:2 | B4:1 A4:1 G4:1",
     "A4:2:m | C5:1 B4:1 A4:1",
     "B4:1 C5:1 | D5:1 E5:.5 D5:.5 C5:1",
     "B4:2:g | A4:3:m",
     "G4:2:m | B4:1 A4:1 G4:1",
     "A4:2:m | C5:1 B4:1 A4:1",
     "B4:1:g A4:1 | G4:2:m F4:1",
     "G4:2:g | G4:3:m"]
FORM = [A, A, B, B, C, C, D, D, A, A, B, B]
SECTION_NAMES = "AABBCCDDAABB"


def melody_notes():
    notes = []                                   # dicts: start, end, pitch, vel
    for si, sec in enumerate(FORM):
        for bi, bar in enumerate(sec):
            t0 = (si * 8 + bi) * BAR
            left, right = bar.split('|')
            assert sum(float(x.split(':')[1]) for x in left.split()) == 2, bar
            assert sum(float(x.split(':')[1]) for x in right.split()) == 3, bar
            pos = 0.0
            toks = left.split() + right.split()
            for ti, tok in enumerate(toks):
                f = tok.split(':')
                p, dur = pitch(f[0]), int(float(f[1]) * E)
                orn = f[2] if len(f) > 2 else ''
                t = t0 + int(pos * E)
                vel = 114 if pos == 0 else 106 if pos == 2 else 88
                end = t + dur
                if bi in (3, 7) and ti == len(toks) - 1:
                    end -= 90                    # breath at phrase end
                lead = {'g': GRACE, 'G': GRACE, 'l': GRACE, 'm': 2 * MORD}.get(orn, 0)
                if lead:
                    assert notes and bi + ti > 0, 'no ornament on a section start'
                    prev = notes[-1]
                    prev['end'] = min(prev['end'], t - lead)
                    assert prev['end'] - prev['start'] >= 120, (bar, tok)
                if orn in ('g', 'G', 'l'):
                    gp = step(p, {'g': 1, 'G': 2, 'l': -1}[orn])
                    notes.append(dict(start=t - GRACE, end=t, pitch=gp, vel=78))
                elif orn == 'm':             # main - upper neighbour - main
                    notes.append(dict(start=t - 2 * MORD, end=t - MORD,
                                      pitch=p, vel=80))
                    notes.append(dict(start=t - MORD, end=t,
                                      pitch=step(p, 1), vel=76))
                notes.append(dict(start=t, end=end, pitch=p, vel=vel))
                pos += float(f[1])
    notes[-1]['end'] = len(FORM) * 8 * BAR       # final G held to the end
    return notes


def drone_notes(nbars):
    out = []
    for b in range(0, nbars, 4):                 # re-blown every 4 bars
        out.append(dict(start=b * BAR, end=(b + 4) * BAR - 40, pitch=67, vel=70))
    out[-1]['end'] = nbars * BAR
    return out


DUM, TEK = 36, 37       # heavy beater (kiyak) / thin switch (prachka)


def tapan_notes(nbars):
    out = []

    def hit(bar, pos, note, vel):
        t = bar * BAR + int(pos * E)
        out.append(dict(start=t, end=t + 100, pitch=note, vel=vel))

    for b in range(nbars):
        sec = SECTION_NAMES[b // 8]
        k = b % 8
        hit(b, 0, DUM, 124)                      # accent of the "2"
        hit(b, 2, DUM, 110)                      # accent of the "3"
        if k == 7:                               # closing fill
            hit(b, 1, TEK, 66)
            for p, v in ((3, 72), (3.5, 60), (4, 80), (4.5, 68)):
                hit(b, p, TEK, v)
        elif k == 3:
            hit(b, 1, TEK, 60)
            hit(b, 3, TEK, 66)
            hit(b, 4, TEK, 76)
            hit(b, 4.5, TEK, 60)
        elif sec in 'AD' and k % 2 == 1:         # sparser answer bar
            hit(b, 3, TEK, 64)
            hit(b, 4, TEK, 74)
        else:
            hit(b, 1, TEK, 58 if sec != 'C' else 68)
            hit(b, 3, TEK, 62 if sec != 'C' else 70)
            hit(b, 4, TEK, 72 if sec != 'C' else 80)
            if sec == 'C' and k % 2 == 0:
                hit(b, 1.5, TEK, 54)
    return out


def to_track(name, notes, channel, program=None, end_tick=None, extra=()):
    ev = []
    for n in notes:
        ev.append((n['start'], 1, mido.Message('note_on', channel=channel,
                                               note=n['pitch'], velocity=n['vel'])))
        ev.append((n['end'], 0, mido.Message('note_off', channel=channel,
                                             note=n['pitch'], velocity=0)))
    ev.sort(key=lambda e: (e[0], e[1]))
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(mido.Message('program_change', channel=channel,
                               program=program, time=0))
    for m in extra:
        tr.append(m)
    now = 0
    for t, _, m in ev:
        tr.append(m.copy(time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=end_tick - now))
    return tr


def main():
    nbars = len(FORM) * 8
    total = nbars * BAR
    mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage('time_signature', numerator=5, denominator=8,
                                 clocks_per_click=24,
                                 notated_32nd_notes_per_beat=8, time=0))
    meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(230), time=0))
    meta.append(mido.MetaMessage('track_name', name='Paidushko horo', time=0))
    meta.append(mido.MetaMessage('end_of_track', time=total))
    mid.tracks.append(meta)

    cc = lambda ch, c, v: mido.Message('control_change', channel=ch, control=c,
                                       value=v, time=0)
    mid.tracks.append(to_track('Melody', melody_notes(), 0, 111, total,
                               [cc(0, 7, 115), cc(0, 10, 54)]))
    mid.tracks.append(to_track('Drone', drone_notes(nbars), 1, 111, total,
                               [cc(1, 7, 78), cc(1, 10, 76)]))
    mid.tracks.append(to_track('Tapan', tapan_notes(nbars), 9, None, total,
                               [cc(9, 7, 112)]))
    mid.save('out.mid')


if __name__ == '__main__':
    main()
