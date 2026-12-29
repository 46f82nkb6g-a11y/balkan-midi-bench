"""Original Macedonian lesnoto (7/8 = 3+2+2) in A hijaz. Writes out.mid."""
import random
import mido

random.seed(7)
TPB = 480                 # ticks per quarter
E = TPB // 2              # one eighth
BAR = 7 * E
TEMPO = mido.bpm2tempo(100)   # quarter = 100  ->  eighth = 200, bar = 2.1 s

NAMES = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7,
         'G#': 8, 'A': 9, 'Bb': 10, 'B': 11}


def n(name):
    return 12 * (int(name[-1]) + 1) + NAMES[name[:-1]]


# A hijaz: A Bb C# D E F G
PCS = {9, 10, 1, 2, 4, 5, 7}
SCALE = [p for p in range(36, 100) if p % 12 in PCS]


def step(p, k):
    return SCALE[SCALE.index(p) + k]


# ---------------------------------------------------------------- melody
# (pitch, length in eighths, ornament)
#   g = crushed grace from upper neighbour   l = grace from lower neighbour
#   m = upper mordent   t = short trill then held   s = scooped (pitch bend)
OTSVIR = [
    [('E5', 1, ''), ('F5', 1, ''), ('E5', 1, ''), ('D5', 2, ''), ('E5', 2, 'm')],
    [('F5', 2, 'g'), ('E5', 1, ''), ('D5', 2, 'm'), ('C#5', 2, '')],
    [('D5', 1, ''), ('E5', 1, ''), ('D5', 1, ''), ('C#5', 2, 'g'), ('Bb4', 2, '')],
    [('A4', 3, 't'), ('Bb4', 2, ''), ('C#5', 2, '')],
    [('E5', 1, 'g'), ('F5', 1, ''), ('E5', 1, ''), ('D5', 2, ''), ('E5', 2, 'm')],
    [('F5', 2, 'g'), ('E5', 1, ''), ('D5', 2, 'm'), ('C#5', 2, '')],
    [('D5', 1, ''), ('C#5', 1, ''), ('Bb4', 1, ''), ('C#5', 2, 'm'), ('Bb4', 2, '')],
    [('A4', 3, 't'), ('G4', 2, ''), ('A4', 2, '')],
]
VERSE = [
    [('A4', 2, ''), ('Bb4', 1, ''), ('C#5', 2, ''), ('D5', 2, '')],
    [('E5', 3, 'm'), ('E5', 2, 'g'), ('D5', 2, '')],
    [('C#5', 2, ''), ('D5', 1, ''), ('E5', 2, 'g'), ('D5', 2, '')],
    [('C#5', 3, 'm'), ('Bb4', 4, '')],
    [('A4', 2, ''), ('Bb4', 1, ''), ('C#5', 2, ''), ('D5', 2, '')],
    [('E5', 3, 'm'), ('F5', 2, 'g'), ('E5', 2, '')],
    [('D5', 2, 'g'), ('E5', 1, ''), ('D5', 2, ''), ('C#5', 2, '')],
    [('Bb4', 3, 'l'), ('A4', 4, 't')],
]
REFRAIN = [
    [('D5', 2, ''), ('D5', 1, 'g'), ('F5', 2, ''), ('G5', 2, '')],
    [('A5', 3, 's'), ('G5', 2, ''), ('F5', 2, '')],
    [('G5', 2, 'g'), ('F5', 1, ''), ('E5', 2, ''), ('D5', 2, '')],
    [('E5', 7, 't')],
    [('F5', 2, 'g'), ('F5', 1, 'g'), ('E5', 2, ''), ('D5', 2, '')],
    [('E5', 3, 'm'), ('D5', 2, ''), ('C#5', 2, '')],
    [('D5', 1, ''), ('C#5', 1, ''), ('Bb4', 1, ''), ('C#5', 2, 'm'), ('Bb4', 2, '')],
    [('A4', 7, 't')],
]
FINAL = [
    [('E5', 1, 'g'), ('F5', 1, ''), ('E5', 1, ''), ('D5', 2, 'g'), ('E5', 2, 'm')],
    [('F5', 2, 'm'), ('E5', 1, ''), ('D5', 2, 'm'), ('C#5', 2, '')],
    [('D5', 1, 'g'), ('E5', 1, ''), ('D5', 1, ''), ('C#5', 2, 'm'), ('Bb4', 2, '')],
    [('A4', 3, 't'), ('Bb4', 2, 'l'), ('C#5', 2, 'g')],
    [('E5', 1, 'g'), ('F5', 1, ''), ('G5', 1, ''), ('F5', 2, 'g'), ('E5', 2, 'm')],
    [('F5', 2, 'g'), ('E5', 1, ''), ('D5', 2, 'm'), ('C#5', 2, '')],
    [('D5', 1, ''), ('C#5', 1, ''), ('Bb4', 1, ''), ('C#5', 2, 'm'), ('Bb4', 2, '')],
    [('A4', 3, 't'), ('A4', 4, '')],
]
MELODY = OTSVIR + VERSE + REFRAIN + FINAL
NBARS = len(MELODY)
assert NBARS == 32 and all(sum(x[1] for x in b) == 7 for b in MELODY)

# chord per metric group (eighths 0-3, 3-5, 5-7)
CH = """A A A|Dm Dm A|Gm A Bb|A Gm A|A A A|Dm Dm A|Gm A Bb|A Gm A
A A A|A A A|A A A|A Gm Gm|A A A|A Dm A|Dm Dm A|Bb A A
Gm Dm A|Dm A Dm|A A Gm|A A A|Dm A Gm|A Gm A|Gm A Gm|A A A
A A A|Dm Dm A|Gm A Bb|A Gm A|A Dm A|Dm Gm A|Gm A Bb|A A A"""
CHORDS = [b.split() for line in CH.split('\n') for b in line.split('|')]
assert len(CHORDS) == 32 and all(len(c) == 3 for c in CHORDS)
GROUPS = [(0, 3), (3, 2), (5, 2)]

SECTION = lambda b: ('otsvir', 'verse', 'refrain', 'final')[b // 8]

# ---------------------------------------------------------------- helpers
events = {k: [] for k in ('Melody', 'Accordion', 'Tambura', 'Bass', 'Tapan')}
CHAN = {'Melody': 0, 'Accordion': 1, 'Tambura': 2, 'Bass': 3, 'Tapan': 9}


def vel(v):
    return max(1, min(127, int(round(v + random.uniform(-3, 3)))))


def note(trk, start, dur, pitch, v):
    ch = CHAN[trk]
    events[trk].append((start, 2, mido.Message('note_on', channel=ch, note=pitch, velocity=vel(v))))
    events[trk].append((start + dur, 0, mido.Message('note_off', channel=ch, note=pitch, velocity=0)))


def accent(pos):
    return {0: 10, 3: 5, 5: 4}.get(pos, -5)


# ---------------------------------------------------------------- Melody (clarinet)
SEC_DYN = {'otsvir': 96, 'verse': 90, 'refrain': 98, 'final': 102}
prev_pitch = None
for b, bar in enumerate(MELODY):
    pos = 0
    for i, (nm, d, orn) in enumerate(bar):
        p = n(nm)
        t0 = b * BAR + pos * E
        length = d * E
        base = SEC_DYN[SECTION(b)] + accent(pos)
        nxt = bar[i + 1][0] if i + 1 < len(bar) else (MELODY[b + 1][0][0] if b + 1 < NBARS else None)
        # articulation: legato, tongue repeated notes, breathe after long notes
        if d >= 4:
            sound = length - 170
        elif nxt == nm:
            sound = length - 36
        else:
            sound = length - 8
        if b == 0 and i == 0:
            orn = ''
        if orn in ('g', 'l'):
            gp = step(p, 1 if orn == 'g' else -1)
            note('Melody', t0, 38, gp, base - 14)
            note('Melody', t0 + 40, sound - 40, p, base)
        elif orn == 'm':
            note('Melody', t0, 54, p, base)
            note('Melody', t0 + 56, 54, step(p, 1), base - 12)
            note('Melody', t0 + 112, sound - 112, p, base - 4)
        elif orn == 't':
            up = step(p, 1)
            k = 0
            reps = 6 if d >= 7 else 4
            for r in range(reps):
                note('Melody', t0 + k, 58, p if r % 2 == 0 else up, base - (0 if r == 0 else 10))
                k += 60
            note('Melody', t0 + k, sound - k, p, base - 6)
        elif orn == 's':
            ch = CHAN['Melody']
            for j, bend in enumerate((-3400, -2600, -1800, -1000, -400, 0)):
                events['Melody'].append((t0 + j * 22, 1, mido.Message('pitchwheel', channel=ch, pitch=bend)))
            note('Melody', t0, sound, p, base)
        else:
            note('Melody', t0, sound, p, base)
        pos += d

# ---------------------------------------------------------------- Accordion
ACC_CH = {'A': [57, 61, 64], 'Dm': [57, 62, 65], 'Gm': [55, 58, 62], 'Bb': [58, 62, 65]}


def third_below(p):
    return p if p == n('A4') else step(p, -2)


def acc_mode(b):
    if b < 8 or 24 <= b < 28:
        return 'unison'
    if b < 16:
        return 'chords'
    return 'thirds'


for b, bar in enumerate(MELODY):
    mode = acc_mode(b)
    if mode == 'chords':
        segs = []
        for (gp, gl), c in zip(GROUPS, CHORDS[b]):
            if segs and segs[-1][2] == c:
                segs[-1][1] += gl
            else:
                segs.append([gp, gl, c])
        for gp, gl, c in segs:
            for p in ACC_CH[c]:
                note('Accordion', b * BAR + gp * E, gl * E - 20, p, 50 + (6 if gp == 0 else 0))
    else:
        pos = 0
        for nm, d, _ in bar:
            p = n(nm)
            q = p if mode == 'unison' else third_below(p)
            sound = d * E - (150 if d >= 4 else 14)
            v = (70 if mode == 'unison' else 76) + accent(pos) * 0.8
            if b >= 24:
                v += 4
            note('Accordion', b * BAR + pos * E, sound, q, v)
            pos += d

# ---------------------------------------------------------------- Tambura (strummed)
TAM_CH = {'A': [57, 61, 64, 69], 'Dm': [57, 62, 65, 69], 'Gm': [55, 58, 62, 67], 'Bb': [58, 62, 65, 70]}
for b in range(NBARS):
    sec = SECTION(b)
    soft = -8 if sec == 'verse' else 0
    t0 = b * BAR
    if b == NBARS - 1:
        plan = [(0, 'full', 88, 3), (3, 'full', 92, 4)]
    elif b % 2 == 0:
        plan = [(0, 'full', 86, 2), (2, 'up', 50, 1), (3, 'full', 74, 2), (5, 'full', 72, 1), (6, 'up', 50, 1)]
    else:
        plan = [(0, 'full', 86, 2), (2, 'up', 48, 1), (3, 'full', 74, 1), (4, 'up', 46, 1),
                (5, 'full', 72, 1), (6, 'up', 50, 1)]
    for pos, kind, v, d in plan:
        g = 0 if pos < 3 else (1 if pos < 5 else 2)
        tones = TAM_CH[CHORDS[b][g]]
        if kind == 'up':
            tones = tones[:1:-1]            # two top strings, upstroke
        for k, p in enumerate(tones):
            note('Tambura', t0 + pos * E + k * 7, d * E - 30 - k * 7, p, v + soft - k * 2)

# ---------------------------------------------------------------- Bass
ROOT = {'A': 45, 'Dm': 50, 'Gm': 43, 'Bb': 46}
FIFTH = {'A': 52, 'Dm': 45, 'Gm': 50, 'Bb': 53}
for b in range(NBARS):
    c = CHORDS[b]
    t0 = b * BAR
    if b == NBARS - 1:
        note('Bass', t0, 3 * E - 30, 45, 96)
        note('Bass', t0 + 3 * E, 4 * E - 60, 45, 100)
        continue
    if c[0] == c[1] == c[2]:
        ps = [ROOT[c[0]], FIFTH[c[0]], ROOT[c[0]]] if b % 2 == 0 else [ROOT[c[0]], ROOT[c[0]], FIFTH[c[0]]]
    else:
        ps = [ROOT[x] for x in c]
        if c[1] == c[0]:
            ps[1] = FIFTH[c[0]]
    for (gp, gl), p, v in zip(GROUPS, ps, (98, 86, 84)):
        note('Bass', t0 + gp * E, gl * E - 36, p, v)

# ---------------------------------------------------------------- Tapan (ch 10)
DUM, TEK = 36, 37
for b in range(NBARS):
    sec = SECTION(b)
    t0 = b * BAR
    if b == NBARS - 1:
        pat = [(0, DUM, 114), (3, DUM, 118), (3, TEK, 100)]
    elif b % 4 == 3:                       # phrase-end fill
        pat = [(0, DUM, 110), (2, TEK, 56), (3, DUM, 94), (4, TEK, 58), (5, TEK, 90), (6, TEK, 74)]
    elif sec == 'verse':
        pat = [(0, DUM, 102), (3, TEK, 76), (5, TEK, 80), (6, TEK, 44)]
    else:
        pat = [(0, DUM, 112), (2, TEK, 52), (3, DUM, 92), (5, TEK, 86), (6, TEK, 54)]
    for pos, p, v in pat:
        note('Tapan', t0 + pos * E, 90, p, v)

# ---------------------------------------------------------------- write file
PROGRAM = {'Melody': 71, 'Accordion': 21, 'Tambura': 25, 'Bass': 32}   # 0-based GM
VOLUME = {'Melody': 112, 'Accordion': 84, 'Tambura': 80, 'Bass': 98, 'Tapan': 104}
PAN = {'Melody': 64, 'Accordion': 44, 'Tambura': 86, 'Bass': 64, 'Tapan': 64}

mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
END = NBARS * BAR

cond = mido.MidiTrack()
cond.append(mido.MetaMessage('track_name', name='Lesnoto oro', time=0))
cond.append(mido.MetaMessage('time_signature', numerator=7, denominator=8,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage('set_tempo', tempo=TEMPO, time=0))
cond.append(mido.MetaMessage('end_of_track', time=END))
mid.tracks.append(cond)

for name in ('Melody', 'Accordion', 'Tambura', 'Bass', 'Tapan'):
    ch = CHAN[name]
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if name in PROGRAM:
        tr.append(mido.Message('program_change', channel=ch, program=PROGRAM[name], time=0))
    tr.append(mido.Message('control_change', channel=ch, control=7, value=VOLUME[name], time=0))
    tr.append(mido.Message('control_change', channel=ch, control=10, value=PAN[name], time=0))
    tr.append(mido.Message('control_change', channel=ch, control=91, value=46, time=0))
    if name == 'Melody':                    # pitch-bend range = 2 semitones
        for c, v in ((101, 0), (100, 0), (6, 2), (38, 0), (101, 127), (100, 127)):
            tr.append(mido.Message('control_change', channel=ch, control=c, value=v, time=0))
    last = 0
    for t, _, msg in sorted(events[name], key=lambda e: (e[0], e[1])):
        tr.append(msg.copy(time=t - last))
        last = t
    assert last <= END, (name, last, END)
    tr.append(mido.MetaMessage('end_of_track', time=END - last))
    mid.tracks.append(tr)

mid.save('out.mid')
print('bars', NBARS, 'seconds', mid.length)
