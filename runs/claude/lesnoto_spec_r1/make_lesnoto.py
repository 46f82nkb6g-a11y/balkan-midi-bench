"""Original lesnoto oro in 7/8 (3+2+2), A harmonic minor. Writes out.mid."""
import random
import mido

random.seed(71)

TPB = 480
E8 = TPB // 2            # one eighth note
BAR = 7 * E8             # one 7/8 bar
GROUPS = (0, 3, 5)       # accent positions (in eighths) of 3+2+2
ORN = 50                 # length of a grace / mordent note in ticks (~58 ms)

SCALE = (9, 11, 0, 2, 4, 5, 8)   # A B C D E F G#(=Ab)
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def n(name):
    """'G#4' -> MIDI number (C4 = 60)."""
    pc = NAMES[name[0]] + (1 if '#' in name else 0)
    return 12 * (int(name[-1]) + 1) + pc


def step(p, d):
    """Neighbour scale tone above (d=+1) or below (d=-1)."""
    q = p + d
    while q % 12 not in SCALE:
        q += d
    return q


# ---------------------------------------------------------------- melody
# (note, length in eighths, ornament)
#   g+ / g- : grace note from the scale tone above / below, before the beat
#   m / lm  : upper / lower mordent on the beat
#   gm      : upper grace + mordent (short trill)
A = [
    [('A4', 2, 'm'), ('B4', 1, ''), ('C5', 2, ''), ('D5', 2, 'g+')],
    [('E5', 3, 'm'), ('E5', 2, 'g+'), ('D5', 1, ''), ('C5', 1, '')],
    [('D5', 1, ''), ('E5', 1, ''), ('F5', 1, ''), ('F5', 2, 'g+'), ('E5', 1, ''), ('D5', 1, '')],
    [('E5', 3, 'm'), ('F5', 2, ''), ('E5', 2, '')],
    [('F5', 2, 'g+'), ('E5', 1, ''), ('D5', 2, 'm'), ('C5', 2, '')],
    [('E5', 2, 'm'), ('D5', 1, ''), ('C5', 2, ''), ('B4', 1, ''), ('C5', 1, '')],
    [('D5', 2, ''), ('C5', 1, ''), ('B4', 2, ''), ('G#4', 1, 'g+'), ('B4', 1, '')],
    [('A4', 3, 'lm'), ('A4', 4, 'g+')],
]
B = [
    [('E5', 2, 'm'), ('F5', 1, ''), ('G#5', 2, ''), ('A5', 2, 'g+')],
    [('A5', 3, 'm'), ('G#5', 2, ''), ('F5', 1, ''), ('E5', 1, '')],
    [('F5', 2, ''), ('E5', 1, ''), ('D5', 2, 'm'), ('E5', 1, ''), ('F5', 1, '')],
    [('E5', 3, 'm'), ('E5', 4, 'gm')],
    [('A5', 2, 'm'), ('G#5', 1, ''), ('F5', 2, ''), ('E5', 2, '')],
    [('F5', 2, 'g+'), ('E5', 1, ''), ('D5', 2, 'm'), ('C5', 2, '')],
    [('D5', 1, ''), ('C5', 1, ''), ('B4', 1, ''), ('C5', 2, 'm'), ('B4', 1, ''), ('G#4', 1, '')],
    [('A4', 3, 'lm'), ('A4', 4, 'g+')],
]
FORM = [A, A, B, B]

# ------------------------------------------------------------ harmony
CH = {
    'Am': ['A3', 'C4', 'E4'],
    'Dm': ['A3', 'D4', 'F4'],
    'E':  ['G#3', 'B3', 'E4'],
    'E7': ['G#3', 'B3', 'D4', 'E4'],
}
# one chord per accent group (3 | 2 | 2)
A_CH = [('Am',) * 3, ('Am',) * 3, ('Dm',) * 3, ('E',) * 3,
        ('Dm',) * 3, ('Am',) * 3, ('E7',) * 3, ('Am',) * 3]
B_CH = [('E',) * 3, ('Am', 'E', 'E'), ('Dm',) * 3, ('E',) * 3,
        ('Dm', 'Dm', 'E'), ('Dm',) * 3, ('Am', 'Am', 'E7'), ('Am',) * 3]
# bass: (note, start eighth, length in eighths)
A_BS = [
    [('A2', 0, 3), ('E2', 3, 2), ('A2', 5, 2)],
    [('A2', 0, 3), ('C3', 3, 2), ('B2', 5, 1), ('C3', 6, 1)],
    [('D3', 0, 3), ('A2', 3, 2), ('D3', 5, 2)],
    [('E2', 0, 3), ('B2', 3, 2), ('E2', 5, 2)],
    [('D3', 0, 3), ('A2', 3, 2), ('D3', 5, 1), ('B2', 6, 1)],
    [('A2', 0, 3), ('E2', 3, 2), ('A2', 5, 1), ('F2', 6, 1)],
    [('E2', 0, 3), ('B2', 3, 2), ('E2', 5, 1), ('G#2', 6, 1)],
    [('A2', 0, 3), ('E2', 3, 2), ('A2', 5, 2)],
]
B_BS = [
    [('E2', 0, 3), ('B2', 3, 2), ('E2', 5, 1), ('G#2', 6, 1)],
    [('A2', 0, 3), ('E2', 3, 2), ('B2', 5, 1), ('C3', 6, 1)],
    [('D3', 0, 3), ('A2', 3, 2), ('D3', 5, 1), ('F2', 6, 1)],
    [('E2', 0, 3), ('B2', 3, 2), ('E2', 5, 2)],
    [('D3', 0, 3), ('A2', 3, 2), ('E2', 5, 2)],
    [('D3', 0, 3), ('A2', 3, 2), ('D3', 5, 1), ('B2', 6, 1)],
    [('A2', 0, 3), ('C3', 3, 2), ('E2', 5, 1), ('G#2', 6, 1)],
    [('A2', 0, 3), ('E2', 3, 2), ('A2', 5, 2)],
]
CH_FORM = [A_CH, A_CH, B_CH, B_CH]
BS_FORM = [A_BS, A_BS, B_BS, B_BS]
NBARS = 8 * len(FORM)


def hum(v, spread=3):
    return max(1, min(127, v + random.randint(-spread, spread)))


def build_melody():
    """Returns list of [start, end, pitch, velocity]."""
    random.seed(7)
    one_pass = {}          # identical ornaments/velocities on the repeat
    notes = []
    bar = 0
    for sec in FORM:
        key = id(sec)
        if key not in one_pass:
            sec_notes = []
            for b, cells in enumerate(sec):
                pos = 0
                for name, dur, orn in cells:
                    p = n(name)
                    t0 = b * BAR + pos * E8
                    t1 = t0 + dur * E8 - 8
                    vel = hum({0: 108, 3: 99, 5: 95}.get(pos, 76))
                    if orn in ('g+', 'g-', 'gm'):
                        g = step(p, -1 if orn == 'g-' else 1)
                        if sec_notes and sec_notes[-1][1] > t0 - ORN:
                            sec_notes[-1][1] = t0 - ORN
                        sec_notes.append([t0 - ORN, t0, g, vel - 22])
                    if orn in ('m', 'lm', 'gm'):
                        nb = step(p, -1 if orn == 'lm' else 1)
                        sec_notes.append([t0, t0 + ORN, p, vel])
                        sec_notes.append([t0 + ORN, t0 + 2 * ORN, nb, vel - 22])
                        sec_notes.append([t0 + 2 * ORN, t1, p, vel - 8])
                    else:
                        sec_notes.append([t0, t1, p, vel])
                    pos += dur
                assert pos == 7, (b, pos)
            one_pass[key] = sec_notes
        for s, e, p, v in one_pass[key]:
            notes.append([s + bar * BAR, e + bar * BAR, p, v])
        bar += 8
    return notes


def build_accordion():
    notes = []
    bar = 0
    for sec in CH_FORM:
        for chords in sec:
            last = bar == NBARS - 1
            for gi, pos in enumerate(GROUPS):
                if last and gi == 2:
                    continue            # final chord is held through the bar
                length = (3, 2, 2)[gi] * E8
                if last and gi == 1:
                    length = 4 * E8
                cut = 30 if gi == 0 or last else 70
                t0 = bar * BAR + pos * E8
                vel = (88, 76, 73)[gi]
                for name in CH[chords[gi]]:
                    notes.append([t0, t0 + length - cut, n(name), hum(vel, 2)])
            bar += 1
    return notes


def build_bass():
    notes = []
    bar = 0
    for sec in BS_FORM:
        for line in sec:
            if bar == NBARS - 1:
                line = [('A2', 0, 3), ('A2', 3, 4)]
            for name, pos, dur in line:
                t0 = bar * BAR + pos * E8
                vel = {0: 104, 3: 90, 5: 86}.get(pos, 72)
                notes.append([t0, t0 + dur * E8 - 16, n(name), hum(vel, 2)])
            bar += 1
    return notes


def build_drums():
    """Tapan/tarabuka: dum on 1, tek on the two short beats, soft ka fills."""
    DUM, TAPAN, TEK, KA, DAIRE = 64, 36, 60, 61, 54
    hits = []                           # (tick, note, vel)
    for bar in range(NBARS):
        t = bar * BAR
        last = bar == NBARS - 1
        hits += [(t, TAPAN, 114), (t, DUM, 98), (t, DAIRE, 64)]
        hits += [(t + 3 * E8, TEK, 99), (t + 3 * E8, DAIRE, 54)]
        if last:
            hits.append((t + 3 * E8, TAPAN, 84))
            continue
        hits.append((t + 2 * E8, KA, 50))
        hits += [(t + 5 * E8, TEK, 94), (t + 5 * E8, DAIRE, 52)]
        if bar % 2 == 1:
            hits += [(t + 3 * E8, TAPAN, 70), (t + 4 * E8, KA, 44)]
        if bar % 8 == 7:                # little roll closing each 8-bar strain
            hits += [(t + 5 * E8 + 120, KA, 56), (t + 6 * E8, TEK, 66),
                     (t + 6 * E8 + 120, KA, 58)]
        else:
            hits.append((t + 6 * E8, KA, 55))
    return [[t, t + 100, p, hum(v, 2)] for t, p, v in hits]


def track(name, ch, notes, program=None, volume=100, pan=64):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(mido.Message('program_change', channel=ch, program=program, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=7, value=volume, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=10, value=pan, time=0))
    ev = []
    for s, e, p, v in notes:
        assert e > s >= 0, (name, s, e, p)
        ev.append((s, 1, mido.Message('note_on', channel=ch, note=p, velocity=v)))
        ev.append((e, 0, mido.Message('note_off', channel=ch, note=p, velocity=0)))
    ev.sort(key=lambda x: (x[0], x[1]))
    now = 0
    for t, _, msg in ev:
        tr.append(msg.copy(time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=NBARS * BAR - now))
    return tr


mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
cond = mido.MidiTrack()
cond.append(mido.MetaMessage('track_name', name='Lesnoto oro', time=0))
cond.append(mido.MetaMessage('time_signature', numerator=7, denominator=8,
                             clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(108), time=0))
cond.append(mido.MetaMessage('key_signature', key='Am', time=0))
cond.append(mido.MetaMessage('end_of_track', time=NBARS * BAR))
mid.tracks.append(cond)
mid.tracks.append(track('Melody', 0, build_melody(), program=71, volume=112, pan=64))
mid.tracks.append(track('Accordion', 1, build_accordion(), program=21, volume=74, pan=44))
mid.tracks.append(track('Bass', 2, build_bass(), program=32, volume=98, pan=70))
mid.tracks.append(track('Tapan-Tarabuka', 9, build_drums(), volume=92, pan=64))
mid.save('out.mid')
print('wrote out.mid:', NBARS, 'bars')
