"""Original paidushko horo in A hijaz, 5/8 (2+3), bitov-style ensemble."""
import random
import mido

random.seed(5)
TPB = 480            # ticks per quarter
E = TPB // 2         # eighth
BAR = 5 * E
BPM = 210            # quarter notes per minute -> eighth = 420/min, 84 bars/min
GR = 48              # grace / mordent unit in ticks (~29 ms)

PITCH = {'g': 67, 'A': 69, 'Bb': 70, 'C#': 73, 'D': 74, 'E': 76, 'F': 77,
         'G': 79, 'a': 81, 'bb': 82}
SCALE = [67, 69, 70, 73, 74, 76, 77, 79, 81, 82]
UP = {SCALE[i]: SCALE[i + 1] for i in range(len(SCALE) - 1)}
FLICK = {69: 76, 74: 81, 76: 81}          # gaida "cut" from a high finger

# ---------------------------------------------------------------- melody
# token = pitch + length in eighths + ornament (m mordent, ~ trill, ' grace, ^ high flick)
K1a = ["A2m C#2 D1", "E2m E2 D1", "C#1 D1 E1 D1 C#1", "D2m C#2 Bb1",
       "A2' C#2m D1", "E1 F1 E2m D1", "C#1 Bb1 A2m Bb1", "A2 A3^"]
K1b = ["A1 Bb1 C#2m D1", "E2m F1 E1 D1", "C#1 D1 E1 D1 C#1", "D2m C#2' Bb1",
       "A1 Bb1 C#2m D1", "E1 F1 E2m D1", "C#1 Bb1 A2m g1", "A2' A3"]
K2a = ["E2m G2 F1", "E1 F1 G1 a1 G1", "F2m E2 D1", "E2m E3~",
       "a2m G2 F1", "G1 F1 E2m D1", "E1 D1 C#2m Bb1", "A2m A3^"]
K2b = ["E1 F1 G2m F1", "E1 F1 G1 a1 G1", "F.5 G.5 F1 E2m D1", "E2' E3~",
       "E1 G1 a2m G1", "F1 G1 F1 E1 D1", "E.5 F.5 E.5 D.5 C#2m Bb1", "A2m A3"]
K3a = ["D1 D1 F2m E1", "D2m E2 F1", "G1 G1 F1 E1 F1", "E2m D3~",
       "F2 a2m G1", "F1 E1 D2m C#1", "D1 C#1 Bb2 g1", "A2m A3"]
K3b = ["D1 D1 F2m E1", "D.5 E.5 D1 E2m F1", "G1 G1 F1 E1 F1", "E2m D3~",
       "F2 a2m G1", "F1 E1 D2m C#1", "D1 C#1 Bb2 g1", "A2' A3"]
K1c = ["A2m C#2m D1", "E2m E2 D1", "C#1 D1 E1 D1 C#1", "D2m C#2' Bb1",
       "A2' C#2m D1", "E1 F1 E2m D1", "C#1 Bb1 A2m Bb1", "A2 A3^"]
K1d = ["A1 Bb1 C#2m D1", "E.5 F.5 E1 E2 D1", "C#1 D1 E1 D1 C#1", "D.5 E.5 D1 C#2m Bb1",
       "A1 Bb1 C#2m D1", "E1 F1 E2m D1", "C#1 Bb1 A2m g1", "A2' A3"]
K4a = ["a1 G1 a2m G1", "G1 F1 G2m F1", "F1 E1 F2m E1", "D2m C#3~",
       "E1 F1 E1 D1 C#1", "D1 E1 D1 C#1 Bb1", "C#1 Bb1 A2m g1", "A2' A3^"]
K4b = ["a1 G1 a2m G1", "G1 F1 G2m F1", "F1 E1 F2m E1", "E1 D1 C#2m Bb1",
       "A1 Bb1 C#1 D1 E1", "F1 E1 D1 C#1 Bb1", "C#1 Bb1 A2m g1", "A2' A3m"]
SECTIONS = [K1a, K1b, K2a, K2b, K3a, K3b, K1c, K1d, K4a, K4b]
BARS = [b for s in SECTIONS for b in s]
NBARS = len(BARS)

# chords per bar (short beat, long beat)
A, Dm, Gm = 'A', 'Dm', 'Gm'
C1a = [(A, A), (A, A), (A, A), (Dm, A), (A, A), (A, Dm), (A, A), (A, A)]
C1b = [(A, A), (A, A), (A, A), (Dm, A), (A, A), (A, Dm), (A, Gm), (A, A)]
C2a = [(A, Gm), (A, Gm), (Dm, A), (A, A), (A, Gm), (Gm, A), (A, A), (A, A)]
C2b = [(A, Gm), (A, Gm), (Dm, A), (A, A), (A, A), (Dm, A), (A, A), (A, A)]
C3 = [(Dm, Dm), (Dm, Dm), (Gm, Dm), (A, Dm), (Dm, Dm), (Dm, Dm), (Gm, Gm), (A, A)]
C4a = [(A, A), (Gm, Gm), (Dm, Dm), (Dm, A), (A, A), (Gm, Gm), (A, Gm), (A, A)]
C4b = [(A, A), (Gm, Gm), (Dm, Dm), (A, A), (A, A), (Dm, Gm), (A, Gm), (A, A)]
CHORDS = C1a + C1b + C2a + C2b + C3 + C3 + C1a + C1b + C4a + C4b
assert len(CHORDS) == NBARS == 80


def parse(tok):
    name = tok[:2] if tok[:2] in PITCH else tok[:1]
    rest = tok[len(name):]
    orn = ''
    while rest and rest[-1] in "m~'^":
        orn = rest[-1] + orn
        rest = rest[:-1]
    return PITCH[name], int(round(float(rest) * E)), orn


def notes_plain():
    """[(start, dur, pitch, orn)] with bar check."""
    out, t = [], 0
    for i, bar in enumerate(BARS):
        t0 = t
        for tok in bar.split():
            p, d, o = parse(tok)
            out.append((t, d, p, o))
            t += d
        assert t - t0 == BAR, (i + 1, bar)
    return out


def vel_at(t, base=0):
    pos = t % BAR
    if pos == 0:
        v = 110
    elif pos == 2 * E:
        v = 100
    elif pos % E == 0:
        v = 86
    else:
        v = 80
    return max(1, min(127, v + base))


def render(notes, graces=True, mordents=True, trills=True, base=0, gap=0, jitter=0):
    """Expand ornaments -> segments [start, end, pitch, vel] (monophonic)."""
    segs = []
    prev_pitch = None
    for (t, d, p, o) in notes:
        v = vel_at(t, base) + (random.randint(-jitter, jitter) if jitter else 0)
        repeated = prev_pitch == p
        g = None
        if graces and t > 0:
            if '^' in o:
                g = FLICK.get(p, UP[p])
            elif "'" in o or repeated:
                g = UP[p]
        if g is not None and segs and segs[-1][2] == g:
            g = FLICK.get(p) if repeated else None
        if g is not None and segs and segs[-1][1] - segs[-1][0] >= 2 * GR:
            segs[-1][1] = t - GR
            segs.append([t - GR, t, g, max(1, v - 30)])
        if '~' in o and trills and d >= 3 * E:
            u, s = UP[p], E // 2
            segs += [[t, t + s, p, v], [t + s, t + 2 * s, u, v - 18],
                     [t + 2 * s, t + 3 * s, p, v - 12], [t + 3 * s, t + 4 * s, u, v - 20],
                     [t + 4 * s, t + d, p, v - 10]]
        elif 'm' in o and mordents and not (graces and repeated and g is not None):
            u = UP[p]
            segs += [[t, t + GR, p, v], [t + GR, t + 2 * GR, u, v - 20],
                     [t + 2 * GR, t + d, p, v - 6]]
        else:
            segs.append([t, t + d, p, v])
        prev_pitch = p
    if gap:
        for i, s in enumerate(segs):
            nxt = segs[i + 1] if i + 1 < len(segs) else None
            if s[1] - s[0] > 2 * gap and (nxt is None or nxt[1] - nxt[0] > GR):
                s[1] -= gap
    return segs


def to_track(name, channel, program, segs, volume=100, pan=64):
    """segs: [start, end, pitch, vel] (may overlap for chords)."""
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if channel != 9:
        tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=7, value=volume, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=10, value=pan, time=0))
    ev = []
    for s, e, p, v in segs:
        e = min(e, NBARS * BAR)
        ev.append((s, 1, 'note_on', p, max(1, min(127, v))))
        ev.append((e, 0, 'note_off', p, 0))
    ev.sort(key=lambda x: (x[0], x[1]))
    now = 0
    for t, _, typ, p, v in ev:
        tr.append(mido.Message(typ, channel=channel, note=p, velocity=v, time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=NBARS * BAR - now))
    return tr


def in_bars(segs, ranges):
    """keep notes whose start lies in any 1-based inclusive bar range."""
    out = []
    for s in segs:
        b = s[0] // BAR + 1
        if any(lo <= b <= hi for lo, hi in ranges):
            out.append(s)
    return out


plain = notes_plain()

# ---- Melody: gaida (bagpipe), fully legato, rich fingered ornaments
melody = render(plain)
for a, b in zip(melody, melody[1:]):
    assert a[1] == b[0] and a[1] > a[0], (a, b)
assert melody[0][0] == 0 and melody[-1][1] == NBARS * BAR

# ---- gaida drone (ruchilo): A two octaves under the chanter tonic
drone = [[b * BAR, min(NBARS, b + 8) * BAR, 45, 58] for b in range(0, NBARS, 8)]

# ---- kaval: heterophonic unison, tongued, mordents/trills only
kaval_all = render(plain, graces=False, base=-10, gap=14, jitter=4)
kaval = in_bars(kaval_all, [(17, 32), (41, 48), (57, 64), (65, 80)])

# ---- gadulka: bowed A/E (or chord) double stops, melody in K3 and K4
gad = in_bars(render(plain, graces=False, trills=False, base=-14, gap=10, jitter=4),
              [(33, 48), (65, 80)])
STOPS = {'A': (57, 64), 'Dm': (57, 62), 'Gm': (55, 62)}
for b in list(range(8, 32)) + list(range(48, 64)):
    c1, c2 = CHORDS[b]
    t = b * BAR
    for p in STOPS[c1]:
        gad.append([t, t + 2 * E - 20, p, 80 + random.randint(-3, 3)])
    for p in STOPS[c2]:
        gad.append([t + 2 * E, t + 5 * E - 30, p, 70 + random.randint(-3, 3)])

# ---- tambura: bass + strum on the two dance beats, light fill on the rest
BASS = {'A': (45, 45), 'Dm': (50, 45), 'Gm': (43, 50)}
CH = {'A': (57, 61, 64), 'Dm': (57, 62, 65), 'Gm': (55, 58, 62)}
tamb = []
for b in range(NBARS):
    c1, c2 = CHORDS[b]
    t = b * BAR
    last = b == NBARS - 1
    tamb.append([t, t + 2 * E - 10, BASS[c1][0], 104])
    for i, p in enumerate(CH[c1]):
        tamb.append([t + 4 * i, t + E + 60, p, 88 + random.randint(-4, 4)])
    if b % 2 == 1 and not last:
        tamb.append([t + E, t + 2 * E - 20, CH[c1][0], 52])
    tamb.append([t + 2 * E, t + 4 * E, BASS[c2][1], 94])
    for i, p in enumerate(CH[c2] if last else CH[c2][1:]):
        tamb.append([t + 2 * E + 4 * i, t + 3 * E + (600 if last else 40), p, 78 + random.randint(-4, 4)])
    if not last:
        tamb.append([t + 3 * E, t + 4 * E - 30, CH[c2][1], 50])
        for p in CH[c2][:2]:
            tamb.append([t + 4 * E, t + 5 * E - 30, p, 62 + random.randint(-4, 4)])

# ---- tapan: heavy beater on 1 and 3 (2+3), thin switch on the off pulses
DUM, LOW, TEK = 36, 41, 37
tapan = []


def hit(t, n, v, d=60):
    tapan.append([t, t + d, n, v])


for b in range(NBARS):
    t = b * BAR
    last = b == NBARS - 1
    hit(t, DUM, 116)
    hit(t, LOW, 84)
    hit(t + 2 * E, DUM, 100)
    if last:
        hit(t + 2 * E, LOW, 90)
        hit(t + 2 * E, TEK, 90)
        continue
    if b % 8 == 7:                       # phrase-end roll on the switch
        hit(t + E, TEK, 58)
        for i, v in enumerate((60, 68, 78, 88)):
            hit(t + 3 * E + i * (E // 2), TEK, v)
    else:
        if b % 2 == 1 or b >= 64:
            hit(t + E, TEK, 50)
        hit(t + 3 * E, TEK, 56)
        hit(t + 4 * E, TEK, 70)
        if b % 4 == 2 and b >= 16:
            hit(t + 4 * E + E // 2, TEK, 58)

# ---------------------------------------------------------------- file
mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('track_name', name='Paidushko horo', time=0))
meta.append(mido.MetaMessage('time_signature', numerator=5, denominator=8,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage('end_of_track', time=NBARS * BAR))
mid.tracks.append(meta)
mid.tracks.append(to_track('Melody', 0, 109, melody, volume=112, pan=64))       # gaida
mid.tracks.append(to_track('Gaida drone', 1, 109, drone, volume=62, pan=64))
mid.tracks.append(to_track('Kaval', 2, 73, kaval, volume=92, pan=44))
mid.tracks.append(to_track('Gadulka', 3, 110, gad, volume=84, pan=84))
mid.tracks.append(to_track('Tambura', 4, 25, tamb, volume=86, pan=54))
mid.tracks.append(to_track('Tapan', 9, 0, tapan, volume=104, pan=64))
mid.save('out.mid')
print('bars', NBARS, 'seconds', round(mid.length, 2))
