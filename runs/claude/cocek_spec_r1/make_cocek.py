"""Original Romani brass-band cocek in G hijaz, 4/4 felt 3+3+2, 126 BPM.
Form: A A B B, 8-bar sections (32 bars).  Writes out.mid."""
import mido

TPB = 480
S = TPB // 4            # one sixteenth
BAR = 16 * S
ACCENTS = (0, 6, 12)    # 3+3+2 eighths, counted in sixteenths

P = {'F4': 65, 'G4': 67, 'Ab4': 68, 'B4': 71, 'C5': 72, 'D5': 74,
     'Eb5': 75, 'F5': 77, 'G5': 79, 'Ab5': 80}
SCALE = (7, 8, 11, 0, 2, 3, 5)          # G Ab B C D Eb F


def neighbour(p, step):
    q = p + step
    while q % 12 not in SCALE:
        q += step
    return q


# (pitch, length in sixteenths, ornament)
# m = upper mordent, w = lower mordent, gu/gl = grace from above/below, tr = short trill
A = [
    [('D5', 4, 'm'), ('D5', 2), ('Eb5', 2), ('D5', 2), ('C5', 2), ('B4', 2, 'gu'), ('C5', 2)],
    [('D5', 6, 'tr'), ('C5', 1), ('D5', 1), ('C5', 1), ('B4', 1), ('Ab4', 2), ('G4', 4, 'm')],
    [('G4', 2), ('Ab4', 2), ('B4', 2), ('C5', 4, 'm'), ('B4', 2), ('C5', 2), ('D5', 2)],
    [('Eb5', 4, 'gu'), ('D5', 2), ('C5', 3), ('B4', 1), ('C5', 2), ('D5', 4, 'm')],
    [('D5', 4, 'm'), ('D5', 2), ('Eb5', 2), ('D5', 2), ('C5', 2), ('B4', 2, 'gu'), ('C5', 2)],
    [('D5', 6, 'm'), ('C5', 1), ('D5', 1), ('C5', 1), ('B4', 1), ('C5', 2), ('D5', 4)],
    [('Eb5', 2, 'gu'), ('D5', 2), ('C5', 2), ('D5', 2, 'gu'), ('C5', 2), ('B4', 2),
     ('C5', 1), ('B4', 1), ('Ab4', 2)],
    [('G4', 4, 'm'), ('F4', 2), ('G4', 6), ('G4', 4)],
]
B = [
    [('C5', 2), ('Eb5', 2), ('G5', 2), ('G5', 4, 'm'), ('F5', 2), ('Eb5', 2), ('F5', 2)],
    [('G5', 6, 'tr'), ('F5', 1), ('G5', 1), ('F5', 1), ('Eb5', 1), ('D5', 2), ('C5', 4, 'm')],
    [('F5', 4), ('G5', 2), ('Ab5', 4, 'w'), ('G5', 2), ('F5', 4)],
    [('Eb5', 2, 'gu'), ('D5', 2), ('C5', 2), ('B4', 2), ('C5', 2), ('D5', 2), ('D5', 4, 'm')],
    [('G5', 2, 'gu'), ('G5', 2), ('F5', 2), ('Eb5', 4, 'm'), ('D5', 2), ('C5', 2), ('D5', 2)],
    [('Eb5', 2, 'gu'), ('Eb5', 2), ('D5', 2), ('C5', 4, 'm'), ('B4', 2), ('Ab4', 2), ('B4', 2)],
    [('C5', 2, 'gu'), ('B4', 2), ('Ab4', 2), ('G4', 2), ('Ab4', 2), ('B4', 2),
     ('C5', 1), ('B4', 1), ('Ab4', 2)],
    [('G4', 4, 'm'), ('F4', 2), ('G4', 6), ('G4', 4)],
]
# one chord per accent group (3, 3, 2)
A_CH = [('G', 'G', 'G'), ('G', 'G', 'G'), ('G', 'Cm', 'Cm'), ('Cm', 'G', 'G'),
        ('G', 'G', 'G'), ('G', 'G', 'G'), ('Cm', 'G', 'Fm'), ('G', 'G', 'G')]
B_CH = [('Cm', 'Cm', 'Cm'), ('Cm', 'Cm', 'Cm'), ('Fm', 'Fm', 'Fm'), ('Cm', 'G', 'G'),
        ('Cm', 'Cm', 'Cm'), ('Ab', 'Ab', 'G'), ('Fm', 'G', 'Fm'), ('G', 'G', 'G')]

MELODY = A + A + B + B
CHORDS = A_CH + A_CH + B_CH + B_CH
NBARS = len(MELODY)

ROOT = {'G': 43, 'Cm': 48, 'Fm': 41, 'Ab': 44}          # tuba
FIFTH = {'G': 38, 'Cm': 43, 'Fm': 48, 'Ab': 51}
HORN = {'G': (55, 59, 62), 'Cm': (55, 60, 63), 'Fm': (56, 60, 65), 'Ab': (56, 60, 63)}


def melody_events():
    ev = []
    for b, bar in enumerate(MELODY):
        assert sum(n[1] for n in bar) == 16, b
        slot = 0
        for n in bar:
            p, d = P[n[0]], n[1]
            orn = n[2] if len(n) > 2 else None
            t0 = b * BAR + slot * S
            end = t0 + d * S - max(10, int(d * S * 0.08))
            if slot in ACCENTS:
                vel = {0: 116, 6: 110, 12: 112}[slot]
            else:
                vel = 84 if slot % 2 == 0 else 77
            up, lo = neighbour(p, 1), neighbour(p, -1)
            if orn == 'm':
                parts = [(p, 50, vel), (up, 50, vel - 16), (p, None, vel - 4)]
            elif orn == 'w':
                parts = [(p, 50, vel), (lo, 50, vel - 16), (p, None, vel - 4)]
            elif orn == 'gu':
                parts = [(up, 40, vel - 12), (p, None, vel)]
            elif orn == 'gl':
                parts = [(lo, 40, vel - 12), (p, None, vel)]
            elif orn == 'tr':
                parts = [(p, 60, vel), (up, 60, vel - 16), (p, 60, vel - 10),
                         (up, 60, vel - 16), (p, None, vel - 4)]
            else:
                parts = [(p, None, vel)]
            t = t0
            for q, ln, v in parts:
                e = end if ln is None else t + ln
                ev.append((t, e, q, v))
                t = e
            slot += d
    return ev


def tuba_events():
    ev = []
    for b, (c1, c2, c3) in enumerate(CHORDS):
        t = b * BAR
        last = b == NBARS - 1
        third = ROOT[c3] if (c3 != c2 or last) else FIFTH[c3]
        ev.append((t, t + 540, ROOT[c1], 114))
        ev.append((t + 6 * S, t + 6 * S + 540, ROOT[c2], 106))
        if b % 4 == 3 and not last:                 # walk into the next phrase
            nxt = ROOT[CHORDS[b + 1][0]]
            if nxt == 48:
                third, walk = 43, 47                # G  B -> C
            else:
                walk = 41                           # D  F -> G
            ev.append((t + 12 * S, t + 12 * S + 210, third, 108))
            ev.append((t + 14 * S, t + 14 * S + 210, walk, 92))
        else:
            ev.append((t + 12 * S, t + 12 * S + (460 if last else 380), third, 108))
    return ev


def horn_events():
    ev = []
    for b, ch in enumerate(CHORDS):
        t = b * BAR
        last = b == NBARS - 1
        for slot, grp, vel in ((2, 0, 58), (4, 0, 64), (8, 1, 58), (10, 1, 64), (14, 2, 62)):
            if last and slot == 14:
                continue
            for p in HORN[ch[grp]]:
                ev.append((t + slot * S, t + slot * S + 125, p, vel))
        if last:                                    # closing tutti chord on the last accent
            for p in HORN['G']:
                ev.append((t + 12 * S, t + 12 * S + 440, p, 96))
    return ev


def drum_events():
    KICK, SNARE = 36, 38
    ev = []
    for b in range(NBARS):
        t = b * BAR
        last = b == NBARS - 1
        for slot, kv, sv in ((0, 122, 104), (6, 112, 108), (12, 116, 106)):
            x = t + slot * S
            ev.append((x, x + 60, KICK, kv))
            ev.append((x, x + 12, SNARE, 62))               # flam
            ev.append((x + 14, x + 70, SNARE, sv))
        ghosts = [(1, 50), (5, 44), (7, 50), (11, 44)]
        if last:
            pass
        elif b % 4 == 3:
            ghosts += [(13, 66), (14, 80), (15, 94)]        # roll into the next phrase
        else:
            ghosts += [(13, 50)]
        for slot, v in ghosts:
            x = t + slot * S
            ev.append((x, x + 50, SNARE, v))
    return ev


def build_track(name, events, channel, program=None):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    msgs = []
    for on, off, p, v in events:
        msgs.append((on, 1, mido.Message('note_on', channel=channel, note=p, velocity=v)))
        msgs.append((off, 0, mido.Message('note_off', channel=channel, note=p, velocity=0)))
    msgs.sort(key=lambda m: (m[0], m[1]))
    now = 0
    for tick, _, m in msgs:
        tr.append(m.copy(time=tick - now))
        now = tick
    tr.append(mido.MetaMessage('end_of_track', time=NBARS * BAR - now))
    return tr


mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
cond = mido.MidiTrack()
cond.append(mido.MetaMessage('time_signature', numerator=4, denominator=4,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(126), time=0))
cond.append(mido.MetaMessage('track_name', name='Cocek in G hijaz', time=0))
cond.append(mido.MetaMessage('end_of_track', time=NBARS * BAR))
mid.tracks.append(cond)
mid.tracks.append(build_track('Melody', melody_events(), 0, 56))   # trumpet
mid.tracks.append(build_track('Tuba', tuba_events(), 1, 58))       # tuba
mid.tracks.append(build_track('Horns', horn_events(), 2, 61))      # brass section
mid.tracks.append(build_track('Drums', drum_events(), 9))          # GM percussion (channel 10)
mid.save('out.mid')
print('bars', NBARS, 'seconds', round(mid.length, 2))
