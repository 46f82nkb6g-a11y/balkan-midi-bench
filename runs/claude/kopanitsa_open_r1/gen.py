"""Original kopanitsa (gankino horo) in 11/16 = 2+2+3+2+2, A hijaz, Shope bitov ensemble."""
import random
import re
import mido

random.seed(11)
TPB = 480
S = TPB // 4            # one sixteenth
BAR = 11 * S
BEATS = [0, 2, 4, 7, 9]  # quick quick SLOW quick quick
QPM = 120               # sixteenth = 480/min, bar = 1.375 s

# A hijaz: A Bb C# D E F G (subtonic G below the tonic)
PITCH = {'E': 64, 'F': 65, 'G': 67, 'a': 69, 'b': 70, 'c': 73, 'd': 74,
         'e': 76, 'f': 77, 'g': 79, 'A': 81, 'B': 82}
SCALE = sorted(PITCH.values())


def up(p):
    return SCALE[SCALE.index(p) + 1]


# Ornaments: ~ upper mordent, t short trill, ^ upper grace, ! high "thumb-hole" cut
PH = {
    'A1': ["c1 d1 c1 b1 a2~ b1 c2 d2^",
           "e2~ d1 c1 b2 c1 d2^ c2",
           "c1 d1 c1 b1 a2~ b1 c2 d2",
           "e1 d1 c1 b1 c2~ b1 a4t"],
    'A2': ["c1 d1 c1 b1 a1 b1 c1 d1 c1 d2~",
           "e2^ d1 c1 b1 a1 b1 c1 d1 c2~",
           "c1 d1 c1 b1 a2~ b1 c1 b1 c1 d1",
           "e1 f1 e1 d1 c2~ b1 a4t"],
    'B1': ["e2~ e1! f1 e2 d1 e2^ f2",
           "g1 f1 e1 d1 e2~ f1 e2 d2^",
           "e2~ e1! f1 e2 d1 e2^ f2",
           "g1 f1 e1 d1 c2~ b1 a4t"],
    'B2': ["e1 f1 e1 f1 e2~ d1 e1 d1 e1 f1",
           "g1 f1 e1 d1 e1 f1 e1 d1 c1 d2~",
           "e2! e1! f1 e2~ d1 e2 f2^",
           "g1 f1 e1 d1 c2~ b1 a4t"],
    'C1': ["a2 a1! b1 c3~ a2^ G2",
           "a2^ a1! b1 c2~ d1 c2 b2^",
           "a2 a1! b1 c3~ a2^ G2",
           "a1 b1 c1 b1 a2~ G1 a4t"],
    'C2': ["a1 G1 a1 b1 c2~ b1 a1 b1 a1 G1",
           "a1 G1 a1 b1 c1 d1 c1 b1 c1 b2~",
           "a2^ a1! b1 c3t a2^ G2",
           "a1 b1 c1 b1 a2~ G1 a4t"],
    'D1': ["A2 g1 f1 e2~ f1 g2^ f2",
           "e1 f1 g1 f1 e2~ d1 c2 d2^",
           "A2! g1 f1 e2~ f1 g1 f1 e1 d1",
           "c1 d1 e1 d1 c2~ b1 a4t"],
    'D2': ["A1 g1 A1 g1 f1 e1 f1 g2^ f2",
           "e1 f1 g1 f1 e1 d1 c1 d1 c1 d2~",
           "A2~ g1 f1 e2 f1 g1 f1 e1 d1",
           "c1 d1 e1 d1 c2~ b1 a4t"],
}
A, Dm, Gm = 'A', 'Dm', 'Gm'
CH = {
    'A1': [[A] * 5, [A, A, Gm, Gm, A], [A] * 5, [A] * 5],
    'A2': [[A] * 5, [A, A, Gm, A, A], [A] * 5, [A] * 5],
    'B1': [[A] * 5, [Dm] * 5, [A] * 5, [Dm, Dm, A, A, A]],
    'B2': [[A] * 5, [Dm] * 5, [A] * 5, [Dm, Dm, A, A, A]],
    'C1': [[A, A, A, A, Gm], [A, A, A, A, Gm], [A, A, A, A, Gm], [A] * 5],
    'C2': [[A, A, A, A, Gm], [A, A, A, Gm, Gm], [A, A, A, A, Gm], [A] * 5],
    'D1': [[Dm] * 5, [Dm, Dm, A, A, Dm], [Dm] * 5, [A] * 5],
    'D2': [[Dm] * 5, [Dm, Dm, A, A, Dm], [Dm] * 5, [A] * 5],
}
VOICE = {  # root bass, alternate bass, strum
    A: (45, 52, [57, 61, 64, 69]),
    Dm: (50, 45, [57, 62, 65]),
    Gm: (43, 50, [55, 58, 62]),
}
FORM = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'D1', 'D2', 'A1', 'A2', 'B1', 'B2']
# kaval: None = tacet, else transposition
KAVAL = [None, None, 0, 0, 12, 12, 0, 0, None, 0, 0, 12]
NBARS = 4 * len(FORM)

TOK = re.compile(r'([A-Ga-g])(\d)([~^!t]?)')


def parse(bar):
    out = [(PITCH[m.group(1)], int(m.group(2)), m.group(3)) for m in TOK.finditer(bar)]
    assert sum(d for _, d, _ in out) == 11, bar
    return out


def accent(pos, base):
    if pos == 0:
        return base + 14
    if pos == 4:
        return base + 10
    if pos in (2, 7, 9):
        return base + 2
    return base - 10


def lead(bars, bar0, base, ornament=lambda bi, pos, p, d, o: o, transpose=0, legato=1.0):
    """Render one 4-bar phrase to [pitch, start, dur, vel] with written-out ornaments."""
    notes = []
    for bi, bar in enumerate(bars):
        pos = 0
        for p, d, o in parse(bar):
            o = ornament(bi, pos, p, d, o)
            t = (bar0 + bi) * BAR + pos * S
            L = d * S
            v = accent(pos, base) + random.randint(-3, 3)
            if o in ('^', '!') and notes and notes[-1][2] > 60:
                gp = up(p) if o == '^' else (76 if p < 76 else (81 if p < 81 else 82))
                notes[-1][2] -= 30
                notes.append([gp, t - 30, 30, v - 24])
                notes.append([p, t, L, v])
            elif o == '~' and L >= 2 * S:
                notes.append([p, t, 40, v])
                notes.append([up(p), t + 40, 40, v - 22])
                notes.append([p, t + 80, L - 80, v - 12])
            elif o == 't' and L >= 3 * S:
                notes.append([p, t, 45, v])
                notes.append([up(p), t + 45, 45, v - 22])
                notes.append([p, t + 90, 45, v - 16])
                notes.append([up(p), t + 135, 45, v - 24])
                notes.append([p, t + 180, L - 180, v - 12])
            else:
                notes.append([p, t, L, v])
            pos += d
    for i in range(len(notes) - 1):       # re-articulate repeated pitches
        if notes[i][0] == notes[i + 1][0]:
            notes[i][2] -= 14
    if legato < 1.0:
        for n in notes:
            if n[2] >= S:
                n[2] = int(n[2] * legato)
    return [[p + transpose, t, L, max(1, min(127, v))] for p, t, L, v in notes]


def gadulka_orn(bi, pos, p, d, o):
    if o == 't':
        return 't'
    if pos == 4 and d >= 2 and bi % 2 == 1:
        return '~'
    if pos == 9 and d == 2 and bi % 2 == 0:
        return '~'
    return ''


def kaval_orn(bi, pos, p, d, o):
    if o == 't':
        return 't'
    if pos == 0 and bi > 0 and d == 2:
        return '^'
    if pos == 7 and d == 2 and bi % 2 == 0:
        return '~'
    return ''


mel, gad, kav, tam, drone, drum = [], [], [], [], [], []
for pi, name in enumerate(FORM):
    bar0 = pi * 4
    bars = PH[name]
    mel += lead(bars, bar0, 100)
    gad += lead(bars, bar0, 76, gadulka_orn, legato=0.9)
    if KAVAL[pi] is not None:
        kav += lead(bars, bar0, 78, kaval_orn, transpose=KAVAL[pi], legato=0.95)
    drone.append([45, bar0 * BAR, 4 * BAR - (0 if pi < len(FORM) - 1 else 0), 62])
    hot = name[0] == 'D' or pi >= 8
    for bi in range(4):
        t0 = (bar0 + bi) * BAR
        last = (bar0 + bi == NBARS - 1)
        chords = CH[name][bi]
        # --- tambura: bass on beat 1 and on the slow beat, strums on the quick beats
        for k, pos in enumerate(BEATS):
            root, alt, strum = VOICE[chords[k]]
            length = (3 if k == 2 else 2) * S
            if last and k == 4:
                continue
            if last and k == 3:
                for p in [root] + strum:
                    tam.append([p, t0 + pos * S, 4 * S, 100])
                continue
            if k == 0:
                tam.append([root, t0, length - 10, 98 + random.randint(-3, 3)])
            elif k == 2:
                b = alt if chords[2] == chords[0] else root
                tam.append([b, t0 + pos * S, length - 10, 92 + random.randint(-3, 3)])
                tam.append([strum[0], t0 + pos * S, length - 10, 70])
            else:
                for p in strum:
                    tam.append([p, t0 + pos * S, length - 30, 74 + random.randint(-4, 4)])
        # --- tupan: heavy beater (36) on 1 and the slow beat, thin switch (37) on the rest
        D, T = 36, 37
        pat = [(0, D, 120), (2, T, 84), (4, D, 112), (7, T, 92), (9, T, 84)]
        if bi == 3:
            pat = [(0, D, 120), (2, T, 84), (4, D, 112), (6, T, 58), (7, D, 106), (7, T, 90), (9, T, 86)]
        elif bi == 1 and hot:
            pat = [(0, D, 120), (2, T, 84), (4, D, 112), (6, T, 56), (7, T, 92), (9, T, 86)]
        if last:
            pat = [(0, D, 120), (2, T, 86), (4, D, 114), (7, D, 124), (7, T, 100)]
        for pos, n, v in pat:
            drum.append([n, t0 + pos * S, 60, min(127, v + random.randint(-3, 3))])


def track(name, ch, prog, notes, vol=100, pan=64):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if prog is not None:
        tr.append(mido.Message('program_change', channel=ch, program=prog, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=7, value=vol, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=10, value=pan, time=0))
    ev = []
    for p, t, L, v in notes:
        assert L > 0 and t >= 0 and t + L <= NBARS * BAR, (name, p, t, L)
        ev.append((t, 1, p, v))
        ev.append((t + L, 0, p, 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    now = 0
    for t, on, p, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p,
                               velocity=v, time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=NBARS * BAR - now))
    return tr


mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('track_name', name='Kopanitsa (Gankino horo)', time=0))
meta.append(mido.MetaMessage('time_signature', numerator=11, denominator=16,
                             clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(QPM), time=0))
meta.append(mido.MetaMessage('end_of_track', time=NBARS * BAR))
mid.tracks.append(meta)
mid.tracks.append(track('Melody', 0, 109, mel, vol=112, pan=64))        # gaida (Bag pipe)
mid.tracks.append(track('Gadulka', 2, 110, gad, vol=92, pan=44))        # Fiddle
mid.tracks.append(track('Kaval', 1, 73, kav, vol=96, pan=84))           # Flute
mid.tracks.append(track('Tambura', 3, 25, tam, vol=90, pan=54))         # steel-string lute
mid.tracks.append(track('Gaida drone', 4, 109, drone, vol=66, pan=64))  # ruchilo on A
mid.tracks.append(track('Tupan', 9, None, drum, vol=108, pan=64))
mid.save('out.mid')
print('bars', NBARS, 'seconds', mid.length)
