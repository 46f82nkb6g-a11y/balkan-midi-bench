"""Original Macedonian lesnoto in 7/8 (3+2+2), A hijaz. Writes out.mid."""
import random
import mido

random.seed(7)
PPQ = 480
E = PPQ // 2            # eighth note
BAR = 7 * E
ORN = E // 4            # 32nd-note ornament
QPM = 108

NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def p(name):
    pc = NAMES[name[0]]
    rest = name[1:]
    if rest[0] == "#":
        pc += 1; rest = rest[1:]
    elif rest[0] == "b":
        pc -= 1; rest = rest[1:]
    return 12 * (int(rest) + 1) + pc


SCALE = [9, 10, 1, 2, 4, 5, 7]  # A hijaz: A Bb C# D E F G


def upper(n):
    n += 1
    while n % 12 not in SCALE:
        n += 1
    return n


# ---------------------------------------------------------------- melody
# (pitch, length in eighths, ornament): m=mordent, g=upper grace before the
# beat, t=trill, s=clarinet scoop (pitch bend), R=rest
A1 = [
    [("A4", 2, "m"), ("C#5", 1, ""), ("E5", 2, "g"), ("D5", 2, "")],
    [("C#5", 3, "m"), ("Bb4", 2, "g"), ("A4", 2, "")],
    [("Bb4", 2, ""), ("C#5", 1, ""), ("D5", 2, "g"), ("C#5", 1, ""), ("Bb4", 1, "")],
    [("A4", 3, "m"), ("G4", 2, ""), ("A4", 2, "g")],
    [("C#5", 2, ""), ("D5", 1, ""), ("E5", 2, "g"), ("F5", 1, ""), ("E5", 1, "")],
    [("D5", 3, "m"), ("E5", 1, ""), ("D5", 1, ""), ("C#5", 2, "g")],
    [("D5", 2, "g"), ("C#5", 1, ""), ("Bb4", 2, ""), ("C#5", 1, ""), ("Bb4", 1, "")],
    [("A4", 6, "t"), ("R", 1, "")],
]
B1 = [
    [("D5", 2, "s"), ("E5", 1, ""), ("F5", 2, "g"), ("G5", 2, "")],
    [("F5", 3, "m"), ("E5", 2, "g"), ("D5", 2, "")],
    [("E5", 2, ""), ("F5", 1, ""), ("E5", 2, "g"), ("D5", 1, ""), ("C#5", 1, "")],
    [("D5", 3, "m"), ("A4", 2, ""), ("C#5", 1, ""), ("E5", 1, "")],
    [("F5", 2, "s"), ("G5", 1, ""), ("F5", 2, "g"), ("E5", 2, "")],
    [("D5", 3, "m"), ("E5", 1, ""), ("D5", 1, ""), ("C#5", 2, "g")],
    [("D5", 2, "g"), ("C#5", 1, ""), ("Bb4", 2, ""), ("C#5", 1, ""), ("Bb4", 1, "")],
    [("A4", 6, "t"), ("R", 1, "")],
]
A2 = [
    [("C#5", 2, "m"), ("D5", 1, ""), ("E5", 2, "g"), ("D5", 1, ""), ("E5", .5, ""), ("D5", .5, "")],
    [("C#5", 3, "t"), ("Bb4", 1, ""), ("A4", .5, ""), ("Bb4", .5, ""), ("A4", 2, "")],
    [("Bb4", 1, ""), ("C#5", 1, ""), ("D5", 1, ""), ("E5", 1, "g"), ("D5", 1, ""), ("C#5", 1, ""), ("Bb4", 1, "")],
    [("A4", 3, "m"), ("G4", 1, ""), ("Bb4", 1, ""), ("A4", 2, "")],
    [("C#5", 2, "m"), ("D5", 1, ""), ("E5", 1, ""), ("F5", 1, ""), ("G5", 1, "g"), ("F5", .5, ""), ("E5", .5, "")],
    [("D5", 3, "t"), ("E5", 1, ""), ("D5", 1, ""), ("C#5", 2, "g")],
    [("D5", 1, ""), ("E5", .5, ""), ("D5", .5, ""), ("C#5", 1, ""), ("Bb4", 2, "g"), ("C#5", 1, ""), ("Bb4", 1, "")],
    [("A4", 6, "t"), ("R", 1, "")],
]
B2 = [
    [("D5", 2, "s"), ("E5", 1, ""), ("F5", 2, "g"), ("G5", 2, "")],
    [("A5", 3, "m"), ("G5", 2, "g"), ("F5", 2, "")],
    [("E5", 2, "g"), ("F5", 1, ""), ("E5", 2, "m"), ("D5", 1, ""), ("C#5", 1, "")],
    [("D5", 3, "m"), ("A4", 2, "g"), ("C#5", 1, ""), ("E5", 1, "")],
    [("F5", 2, "m"), ("G5", 1, ""), ("F5", 1, ""), ("E5", 1, ""), ("F5", 1, "g"), ("E5", 1, "")],
    [("D5", 3, "m"), ("E5", 1, ""), ("D5", 1, ""), ("C#5", 2, "g")],
    [("D5", 2, "g"), ("C#5", 1, ""), ("Bb4", 2, "g"), ("C#5", .5, ""), ("Bb4", .5, ""), ("A4", .5, ""), ("Bb4", .5, "")],
    [("A4", 7, "t")],
]
MELODY = A1 + B1 + A2 + B2
NBARS = len(MELODY)

# chords per bar as (chord, eighths) groups
CH_A = [[("A", 7)], [("A", 3), ("Bb", 2), ("A", 2)], [("Gm", 7)], [("A", 7)],
        [("A", 7)], [("Dm", 5), ("A", 2)], [("Gm", 7)], [("A", 7)]]
CH_B = [[("Dm", 7)], [("Bb", 7)], [("A", 7)], [("Dm", 3), ("A", 4)],
        [("Dm", 7)], [("Dm", 5), ("A", 2)], [("Gm", 7)], [("A", 7)]]
CHORDS = CH_A + CH_B + CH_A + CH_B
VOICE = {"A": [57, 61, 64], "Bb": [58, 62, 65], "Gm": [55, 58, 62], "Dm": [57, 62, 65]}
ROOT = {"A": 45, "Bb": 46, "Gm": 43, "Dm": 38}
FIFTH = {"A": 52, "Bb": 53, "Gm": 50, "Dm": 45}


def chord_at(bar, pos):
    acc = 0
    for name, ln in CHORDS[bar]:
        if acc <= pos < acc + ln:
            return name
        acc += ln
    return CHORDS[bar][-1][0]


def accent(pos):
    return {0: 102, 3: 94, 5: 90}.get(pos, 80)


# ---------------------------------------------------------------- builders
def build_melody():
    notes, bends, plain = [], [], []   # notes: [start, end, pitch, vel]
    for b, bar in enumerate(MELODY):
        assert abs(sum(x[1] for x in bar) - 7) < 1e-9, b
        pos = 0.0
        for name, ln, orn in bar:
            t = b * BAR + int(round(pos * E))
            d = int(round(ln * E))
            if name != "R":
                n = p(name)
                v = accent(pos) + random.randint(-3, 3)
                end = t + d - (14 if (ln >= 1 and ln < 7) else 0)
                plain.append((t, end, n, v))
                if orn == "g":
                    if notes and notes[-1][1] > t - ORN:
                        notes[-1][1] = t - ORN
                    notes.append([t - ORN, t, upper(n), v - 20])
                    notes.append([t, end, n, v])
                elif orn == "m":
                    notes.append([t, t + ORN, n, v])
                    notes.append([t + ORN, t + 2 * ORN, upper(n), v - 16])
                    notes.append([t + 2 * ORN, end, n, v - 6])
                elif orn == "t":
                    for k in range(4):
                        pk = n if k % 2 == 0 else upper(n)
                        notes.append([t + k * ORN, t + (k + 1) * ORN, pk, v - (0 if k == 0 else 14)])
                    notes.append([t + 4 * ORN, end, n, v - 8])
                else:
                    notes.append([t, end, n, v])
                    if orn == "s":
                        for k, val in enumerate([-2000, -1500, -1000, -500, 0]):
                            bends.append((t + k * 24, val))
            pos += ln
    return notes, bends, plain


def track(name, ch, prog, notes, vol=100, pan=64, bends=()):
    ev = []  # (tick, order, msg)
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage("track_name", name=name, time=0))
    if prog is not None:
        tr.append(mido.Message("program_change", channel=ch, program=prog, time=0))
    tr.append(mido.Message("control_change", channel=ch, control=7, value=vol, time=0))
    tr.append(mido.Message("control_change", channel=ch, control=10, value=pan, time=0))
    tr.append(mido.Message("control_change", channel=ch, control=91, value=45, time=0))
    for s, e, n, v in notes:
        v = max(1, min(127, int(v)))
        ev.append((s, 2, mido.Message("note_on", channel=ch, note=n, velocity=v)))
        ev.append((e, 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))
    for t, val in bends:
        ev.append((t, 1, mido.Message("pitchwheel", channel=ch, pitch=val)))
    ev.sort(key=lambda x: (x[0], x[1]))
    last = 0
    for t, _, m in ev:
        m.time = t - last
        last = t
        tr.append(m)
    tr.append(mido.MetaMessage("end_of_track", time=0))
    return tr


mel, bends, plain = build_melody()

# accordion: soft sustained chords throughout, doubles the tune from bar 17
acc = []
for b in range(NBARS):
    pos = 0
    for name, ln in CHORDS[b]:
        t = b * BAR + pos * E
        for n in VOICE[name]:
            acc.append([t, t + ln * E - 20, n, 50 if pos == 0 else 46])
        pos += ln
acc += [[s, e, n, v - 24] for s, e, n, v in plain if s >= 16 * BAR]

# kaval: answering fills at the long cadence notes, joins the tune for the last strain
kav = []
FILLS = {7: ["A5", "G5", "F5", "E5"], 15: ["E5", "F5", "E5", "D5"], 23: ["A5", "G5", "F5", "E5"]}
for b, ns in FILLS.items():
    for k, nm in enumerate(ns):
        t = b * BAR + (3 + k) * E
        kav.append([t, t + E - 12, p(nm), 84 if k % 2 == 0 else 74])
    t = b * BAR + 3 * E                      # grace into the fill
    kav.append([t - ORN, t, upper(p(ns[0])), 66])
kav += [[s, e, n, v - 14] for s, e, n, v in plain if s >= 24 * BAR]

# tambura: strummed chords on the 3+2+2 pulses, light upstroke before beat 2
tam = []
for b in range(NBARS):
    last = b == NBARS - 1
    hits = [(0, 88, 3), (3, 78, 3), (5, 74, 3)]
    if not last:
        hits.append((2, 52, 2))
        if b % 2 == 1:
            hits.append((6, 48, 2))
    for pos, vel, nn in hits:
        ch = VOICE[chord_at(b, pos)]
        ch = ch if nn == 3 else ch[1:]
        ln = {0: 2, 2: 1, 3: 2, 5: 1 if (b % 2 == 1 and not last) else 2, 6: 1}[pos]
        if last and pos == 5:
            ln = 2
        for k, n in enumerate(ch):
            t = b * BAR + pos * E + k * 8
            tam.append([t, b * BAR + (pos + ln) * E - 16, n, vel - 3 * k + random.randint(-2, 2)])

# bass: root on the long beat, fifth and root on the two short beats
bas = []
for b in range(NBARS):
    for pos, ln, vel in [(0, 3, 100), (3, 2, 86), (5, 2, 84)]:
        c = chord_at(b, pos)
        same = chord_at(b, 0) == c
        n = ROOT[c] if (pos != 3 or not same) else FIFTH[c]
        if b == NBARS - 1 and pos == 5:
            n = ROOT[c]
        bas.append([b * BAR + pos * E, b * BAR + (pos + ln) * E - 24, n, vel + random.randint(-3, 3)])

# tapan (36 heavy beater, 37 thin switch) + dajre (54 tambourine)
BD, SW, DJ = 36, 37, 54
drm = []


def hit(b, pos, n, v):
    t = b * BAR + int(round(pos * E))
    drm.append([t, t + 60, n, v + random.randint(-3, 3)])


for b in range(NBARS):
    soft = -10 if b < 8 else 0
    hit(b, 0, BD, 112 + soft)
    hit(b, 3, SW, 88 + soft)
    hit(b, 5, SW, 80 + soft)
    if b == NBARS - 1:
        hit(b, 3, BD, 84); hit(b, 5, BD, 100); hit(b, 5, DJ, 80)
    elif b % 4 == 3:                         # phrase-end roll
        hit(b, 3, BD, 80 + soft)
        for pos, v in [(5.5, 58), (6, 74), (6.5, 62)]:
            hit(b, pos, SW, v + soft)
    elif b % 2 == 1:
        hit(b, 6, SW, 50 + soft)
    if b >= 8:
        hit(b, 0, DJ, 60); hit(b, 3, DJ, 74); hit(b, 5, DJ, 68)

# ---------------------------------------------------------------- file
mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
cond = mido.MidiTrack()
cond.append(mido.MetaMessage("track_name", name="Lesnoto oro", time=0))
cond.append(mido.MetaMessage("time_signature", numerator=7, denominator=8,
                             clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(QPM), time=0))
cond.append(mido.MetaMessage("end_of_track", time=NBARS * BAR))
mid.tracks.append(cond)
mid.tracks.append(track("Melody", 0, 71, mel, vol=112, pan=64, bends=bends))     # clarinet
mid.tracks.append(track("Accordion", 1, 21, acc, vol=80, pan=48))
mid.tracks.append(track("Kaval", 2, 73, kav, vol=90, pan=82))
mid.tracks.append(track("Tambura", 3, 25, tam, vol=84, pan=38))
mid.tracks.append(track("Bass", 4, 32, bas, vol=98, pan=64))
mid.tracks.append(track("Tapan i dajre", 9, None, drm, vol=104, pan=64))
mid.save("out.mid")
print("bars", NBARS, "seconds", round(mid.length, 2))
