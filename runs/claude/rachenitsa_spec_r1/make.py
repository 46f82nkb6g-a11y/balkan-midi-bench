import mido

PPQ = 480
E = PPQ // 2            # eighth note
BAR = 7 * E             # 7/8 bar
GRACE = 60              # 1/32 grace note, played on the beat
MORD = 50               # each of the two quick notes of a mordent

P = {'C5': 72, 'D': 74, 'Eb': 75, 'F#': 78, 'G': 79, 'A': 81, 'Bb': 82, 'C6': 84, 'D6': 86}
HIJAZ = {2, 3, 6, 7, 9, 10, 0}
SCALE = [p for p in range(48, 100) if p % 12 in HIJAZ]

def step(p, n):
    return SCALE[SCALE.index(p) + n]

# (pitch, length in eighths, ornament)  g = grace note, m = upper mordent, l = lower mordent
A = [
 [('D',2,'m'),('F#',1,''),('G',1,''),('A',2,'g'),('G',1,'')],
 [('F#',1,'g'),('G',1,''),('F#',1,''),('Eb',1,''),('D',3,'m')],
 [('D',2,'g'),('F#',1,''),('G',1,''),('A',2,'g'),('Bb',1,'')],
 [('A',1,'g'),('G',1,''),('F#',1,''),('G',1,''),('A',3,'m')],
 [('Bb',1,'g'),('A',1,''),('G',1,''),('A',1,''),('Bb',2,'m'),('A',1,'')],
 [('A',1,'g'),('G',1,''),('F#',1,''),('G',1,''),('A',2,'m'),('G',1,'')],
 [('G',1,'g'),('F#',1,''),('Eb',1,''),('F#',1,''),('G',1,'g'),('F#',1,''),('Eb',1,'')],
 [('D',2,'m'),('Eb',1,''),('D',1,''),('D',3,'g')],
]
B = [
 [('A',2,'m'),('A',1,'g'),('Bb',1,''),('C6',2,'g'),('Bb',1,'')],
 [('A',1,'g'),('Bb',1,''),('A',1,''),('G',1,''),('A',3,'m')],
 [('A',2,'g'),('A',1,'g'),('Bb',1,''),('C6',1,''),('D6',1,''),('C6',1,'')],
 [('Bb',1,'g'),('A',1,''),('G',1,''),('Bb',1,''),('A',3,'m')],
 [('D6',2,'m'),('C6',1,''),('Bb',1,''),('A',1,'g'),('Bb',1,''),('C6',1,'')],
 [('D6',2,'g'),('C6',1,''),('Bb',1,''),('A',2,'m'),('G',1,'')],
 [('A',1,'g'),('G',1,''),('F#',1,''),('G',1,''),('A',1,'g'),('G',1,''),('F#',1,'')],
 [('Eb',2,'g'),('D',2,'m'),('D',3,'g')],
]
C = [
 [('F#',2,'m'),('F#',2,'g'),('G',2,'g'),('F#',1,'')],
 [('Eb',1,'g'),('F#',1,''),('G',1,''),('F#',1,''),('Eb',3,'l')],
 [('F#',2,'g'),('F#',2,'g'),('G',1,''),('A',1,''),('G',1,'')],
 [('F#',1,'g'),('G',1,''),('F#',1,''),('Eb',1,''),('D',3,'m')],
 [('C5',1,'g'),('D',1,''),('Eb',2,''),('D',2,'m'),('C5',1,'')],
 [('D',1,'g'),('Eb',1,''),('F#',2,'g'),('Eb',2,''),('D',1,'')],
 [('C5',1,'g'),('D',1,''),('Eb',1,''),('F#',1,''),('G',1,'g'),('F#',1,''),('Eb',1,'')],
 [('D',2,'m'),('C5',1,''),('D',1,''),('D',3,'g')],
]
D = [
 [('A',.5,''),('Bb',.5,''),('C6',1,''),('D6',2,'g'),('D6',2,'g'),('C6',1,'')],
 [('Bb',.5,''),('C6',.5,''),('D6',1,''),('C6',1,'g'),('Bb',1,''),('A',3,'m')],
 [('Bb',.5,''),('C6',.5,''),('D6',1,''),('D6',2,'g'),('C6',1,'g'),('Bb',1,''),('A',1,'')],
 [('G',.5,''),('A',.5,''),('Bb',1,''),('A',1,'g'),('G',1,''),('A',3,'m')],
 [('D6',1,'m'),('C6',1,''),('Bb',1,''),('C6',1,''),('D6',2,'g'),('C6',1,'')],
 [('Bb',.5,''),('C6',.5,''),('Bb',1,''),('A',1,'g'),('G',1,''),('A',2,'m'),('G',1,'')],
 [('F#',.5,''),('G',.5,''),('A',1,''),('G',1,'g'),('F#',1,''),('Eb',1,'g'),('F#',1,''),('Eb',1,'')],
 [('D',2,'m'),('D',2,'g'),('D',3,'g')],
]
CH = {'D': [57, 62, 66], 'Gm': [55, 58, 62], 'Cm': [55, 60, 63]}
HARM = {
 'A': ['D D D', 'D Cm D', 'D D D', 'D D D', 'Gm Gm Gm', 'D D D', 'Cm Cm Cm', 'D Cm D'],
 'B': ['D D Cm', 'D Gm D', 'D D Cm', 'Gm Gm D', 'D Gm Gm', 'D Gm D', 'D D D', 'Cm D D'],
 'C': ['D D D', 'Cm Cm Cm', 'D D D', 'D Cm D', 'Cm Cm Cm', 'D D D', 'Cm Cm Cm', 'D Cm D'],
 'D': ['Gm D D', 'Gm Gm D', 'Gm D Gm', 'Gm Gm D', 'D Gm D', 'Gm Gm D', 'D D Cm', 'D D D'],
}
SECT = {'A': A, 'B': B, 'C': C, 'D': D}
FORM = ['A', 'A', 'B', 'B', 'C', 'C', 'D', 'D']
NBARS = 8 * len(FORM)
END = NBARS * BAR

# ---------------- melody (gaida) ----------------
mel = []            # (start, end, pitch, vel)
prev = None
for si, s in enumerate(FORM):
    for bi, bar in enumerate(SECT[s]):
        t0 = (si * 8 + bi) * BAR
        pos = 0.0
        assert abs(sum(n[1] for n in bar) - 7) < 1e-9, (s, bi)
        for name, ln, orn in bar:
            p = P[name]
            st = t0 + int(round(pos * E)); en = t0 + int(round((pos + ln) * E))
            vel = {0.0: 118, 2.0: 104, 4.0: 110}.get(pos, 86 if pos == int(pos) else 78)
            if orn == '' and p == prev:
                orn = 'g'                       # a gaida can only separate equal notes by a grace
            if orn == 'g':
                g = step(p, 1)
                if g == prev:
                    g = step(p, 2)
                mel += [(st, st + GRACE, g, vel - 8), (st + GRACE, en, p, vel)]
            elif orn in ('m', 'l'):
                n = step(p, 1) if orn == 'm' else step(p, -1)
                mel += [(st, st + MORD, p, vel), (st + MORD, st + 2 * MORD, n, vel - 8),
                        (st + 2 * MORD, en, p, vel - 4)]
            else:
                mel.append((st, en, p, vel))
            prev = p
            pos += ln

# ---------------- drone ----------------
drone = [(0, END, 50, 72)]

# ---------------- tambura ----------------
tam = []
for si, s in enumerate(FORM):
    for bi, h in enumerate(HARM[s]):
        t0 = (si * 8 + bi) * BAR
        c1, c2, c3 = [CH[x] for x in h.split()]
        last = (si == len(FORM) - 1 and bi == 7)
        tam.append((t0, t0 + 2 * E - 20, 50, 100))
        tam += [(t0, t0 + E - 30, p, 88) for p in c1]
        tam += [(t0 + 2 * E, t0 + 3 * E - 30, p, 80) for p in c2]
        tam.append((t0 + 4 * E, t0 + 7 * E - (0 if last else 20), 50, 94))
        if last:
            tam += [(t0 + 4 * E, t0 + 7 * E, p, 90) for p in c3]
        else:
            tam += [(t0 + 4 * E, t0 + 5 * E - 30, p, 86) for p in c3]
            tam += [(t0 + 6 * E, t0 + 7 * E - 30, p, 56) for p in c3[1:]]

# ---------------- tapan (channel 10) ----------------
DUM, BOOM, TEK = 36, 41, 37
tap = []
for b in range(NBARS):
    t0 = b * BAR
    k = b % 16
    hits = [(0, DUM, 122), (0, BOOM, 98), (2, TEK, 96), (4, BOOM, 108), (4, TEK, 70)]
    if b == NBARS - 1:
        hits = [(0, DUM, 122), (0, BOOM, 98), (2, TEK, 96), (4, DUM, 124), (4, BOOM, 110)]
    elif k == 15:
        hits += [(5, TEK, 60), (6, BOOM, 84)]
    elif b % 2 == 1:
        hits += [(5, TEK, 46), (6, TEK, 62)]
    else:
        hits += [(6, TEK, 60)]
    for pos, n, v in hits:
        tap.append((t0 + pos * E, t0 + pos * E + 110, n, v))

# ---------------- write file ----------------
def track(name, ch, notes, program=None, volume=None):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(mido.Message('program_change', channel=ch, program=program, time=0))
    if volume is not None:
        tr.append(mido.Message('control_change', channel=ch, control=7, value=volume, time=0))
    ev = []
    for st, en, p, v in notes:
        ev.append((st, 1, p, v)); ev.append((en, 0, p, 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    t = 0
    for tick, on, p, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p,
                               velocity=v, time=tick - t))
        t = tick
    tr.append(mido.MetaMessage('end_of_track', time=END - t))
    return tr

mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
cond = mido.MidiTrack()
cond.append(mido.MetaMessage('time_signature', numerator=7, denominator=8,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(210), time=0))
cond.append(mido.MetaMessage('end_of_track', time=END))
mid.tracks.append(cond)
mid.tracks.append(track('Melody', 0, mel, 109, 118))
mid.tracks.append(track('Drone', 1, drone, 109, 74))
mid.tracks.append(track('Tambura', 2, tam, 25, 84))
mid.tracks.append(track('Tapan', 9, tap))
mid.save('out.mid')
print('bars', NBARS, 'melody notes', len(mel))
