"""Original kopanitsa (11/16 = 2+2+3+2+2) in A hijaz for a Shope bitov ensemble."""
import random
import mido

PPQ = 480
S = PPQ // 4            # one sixteenth
BAR = 11 * S
BPM = 132               # quarter-note tempo -> bar = 1.25 s
GROUP_STARTS = (0, 2, 4, 7, 9)
rng = random.Random(11)

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SCALE_PC = [9, 10, 1, 2, 4, 5, 7]          # A hijaz: A Bb C# D E F G


def pitch(name):
    pc = NOTE[name[0]]
    rest = name[1:]
    if rest[0] == '#':
        pc += 1; rest = rest[1:]
    elif rest[0] == 'b':
        pc -= 1; rest = rest[1:]
    return 12 * (int(rest) + 1) + pc


def neighbour(p, up=True):
    q = p + (1 if up else -1)
    while q % 12 not in SCALE_PC:
        q += 1 if up else -1
    return q


# ---------------------------------------------------------------- the tune
# token = [ornament]pitch[:sixteenths]
#   ~ mordent (main-upper before the beat)   ' upper grace   , lower grace
#   ^ gaida thumb-hole flick (high e'' / a'')
A1 = ["~E5:2 D5 C#5 ~D5:2 E5 D5:2 'C#5:2",
      "~D5:2 C#5 Bb4 ~C#5:2 D5 C#5:2 'Bb4:2",
      "C#5 D5 E5 D5 'C#5 Bb4 A4 Bb4 C#5 D5 C#5",
      "Bb4 A4 'G4:2 ~Bb4:3 ~A4:2 ^A4:2"]
A2 = ["E5 F5 E5 D5 ~D5:2 E5 'D5:2 C#5:2",
      "'D5 E5 D5 C#5 ~C#5:2 D5 'C#5:2 Bb4:2",
      "~C#5 D5 E5 D5 C#5 Bb4 A4 'Bb4 C#5 D5 C#5",
      "Bb4 A4 G4 A4 Bb4 C#5 Bb4 ~A4:2 ^A4:2"]

B1 = ["~E5:2 F5 G5 ~A5:2 G5 F5:2 'E5:2",
      "F5 G5 F5 E5 'D5 E5 F5 ~E5:2 D5:2",
      "~E5:2 'G5:2 ~A5:2 G5 F5 E5 D5 C#5",
      "D5 C#5 D5 E5 ~F5:2 E5 ~E5:2 ^E5:2"]
B2 = ["'E5:2 F5 G5 'A5:2 G5 ~F5:2 E5:2",
      "F5 G5 F5 E5 D5 E5 F5 'E5 F5 E5 D5",
      "~E5:2 F5 G5 ~A5:2 G5 F5 E5 D5 C#5",
      "D5 C#5 Bb4 A4 G4 A4 Bb4 ~A4:2 ^A4:2"]

C1 = ["~A4:2 'Bb4:2 ~C#5:2 Bb4 A4:2 'G4:2",
      "~A4:2 'Bb4:2 ~C#5:2 D5 C#5:2 'Bb4:2",
      "~A4:2 A4 Bb4 'C#5 D5 E5 D5 C#5 Bb4 A4",
      "G4:2 A4 Bb4 ~A4:2 G4 ~A4:2 ^A4:2"]
C2 = ["^A4:2 A4 Bb4 C#5 D5 C#5 Bb4 A4 'G4:2",
      "~A4:2 A4 Bb4 ~C#5:2 D5 E5 D5 C#5 Bb4",
      "A4 G4 A4 Bb4 'C#5 D5 E5 D5 C#5 Bb4 A4",
      "G4:2 A4 Bb4 ~A4:2 G4 ~A4:2 ^A4:2"]

D1 = ["~D5:2 D5 E5 ~F5:2 E5 D5 E5 F5 G5",
      "~A5:2 G5 F5 'E5 F5 G5 ~F5:2 'E5:2",
      "~D5:2 D5 E5 ~F5:2 E5 D5 C#5 D5 E5",
      "F5 E5 D5 C#5 ~D5:3 ~D5:2 ^D5:2"]
D2 = ["D5 C#5 D5 E5 ~F5:2 E5 D5 E5 F5 G5",
      "~A5:2 'G5:2 F5 E5 F5 'G5 F5 ~E5:2",
      "'D5:2 D5 E5 F5 G5 F5 E5 D5 C#5 D5",
      "E5 D5 C#5 Bb4 ~C#5:2 Bb4 ~A4:2 ^A4:2"]

E1 = ["~A4:2 A4 Bb4 C#5 D5 C#5 Bb4 A4 'G4:2",
      "~A4:2 A4 Bb4 'C#5 D5 E5 D5 C#5 Bb4 A4",
      "G4 A4 Bb4 C#5 ~D5:2 C#5 Bb4 A4 Bb4 C#5",
      "'Bb4 A4 G4 A4 ~Bb4:3 ~A4:2 ^A4:2"]
E2 = ["^A4:2 A4 Bb4 C#5 D5 C#5 Bb4 A4 'G4:2",
      "~A4:2 'Bb4:2 C#5 D5 E5 D5 C#5 Bb4 A4",
      "G4 A4 Bb4 C#5 ~D5:2 C#5 Bb4 A4 Bb4 C#5",
      "'Bb4 A4 'G4:2 ~Bb4:3 ~A4:4"]
CH_E = [['A'] * 4 + ['Gm'], ['A'] * 5, ['Gm', 'A', 'A', 'A', 'A'], ['Gm', 'Gm', 'Gm', 'A', 'A']]

V1 = ["~E5 F5 E5 D5 'C#5 D5 E5 D5 E5 D5 C#5",
      "'D5 E5 D5 C#5 'Bb4 C#5 D5 C#5 D5 C#5 Bb4",
      "~C#5 D5 E5 D5 'C#5 Bb4 A4 Bb4 C#5 D5 C#5",
      "Bb4 A4 G4 A4 ~Bb4:3 ~A4:2 ^A4:2"]
V2 = ["~E5:2 E5 D5 C#5 D5 E5 'D5 E5 D5 C#5",
      "~D5:2 D5 C#5 Bb4 C#5 D5 'C#5 D5 C#5 Bb4",
      "C#5 D5 E5 D5 'C#5 Bb4 A4 Bb4 C#5 D5 C#5",
      "Bb4 A4 G4 A4 Bb4 C#5 Bb4 ~A4:2 ^A4:2"]

# chords per metric group (2+2+3+2+2), played by the tambura
CH_A = [['A'] * 4 + ['Gm'], ['A'] * 4 + ['Gm'], ['A'] * 5, ['Gm', 'Gm', 'Gm', 'A', 'A']]
CH_B1 = [['Dm'] * 5, ['Dm'] * 5, ['Dm'] * 4 + ['A'], ['A'] * 5]
CH_B2 = [['Dm'] * 5, ['Dm'] * 5, ['Dm'] * 4 + ['A'], ['A', 'Gm', 'Gm', 'A', 'A']]
CH_C = [['A'] * 4 + ['Gm'], ['A'] * 5, ['A'] * 5, ['Gm', 'Gm', 'Gm', 'A', 'A']]
CH_D1 = [['Dm'] * 5, ['Dm'] * 4 + ['A'], ['Dm', 'Dm', 'Dm', 'A', 'A'], ['Dm', 'A', 'Dm', 'Dm', 'Dm']]
CH_D2 = [['Dm'] * 5, ['Dm'] * 5, ['Dm'] * 4 + ['A'], ['A'] * 5]
VOICING = {'A': [57, 61, 64, 69], 'Gm': [55, 58, 62, 67], 'Dm': [50, 57, 62, 65]}

# (name, melody bars, chords, kaval doubles?, gadulka: 'mel' / 'drone' / None, drum energy)
SECTIONS = [
    ('A',  A1 + A2,      CH_A + CH_A,    False, None,    0),
    ('B',  B1 + B2,      CH_B1 + CH_B2,  False, 'mel',   1),
    ('C',  C1 + C2,      CH_C + CH_C,    True,  'drone', 0),
    ('D',  D1 + D2,      CH_D1 + CH_D2,  True,  'mel',   1),
    ("A'", V1 + V2,      CH_A + CH_A,    True,  'drone', 1),
    ('E',  E1 + E2,      CH_E + CH_E,    True,  'mel',   1),
]


def parse_bar(text):
    out, pos = [], 0
    for tok in text.split():
        orn = ''
        if tok[0] in "~',^":
            orn, tok = tok[0], tok[1:]
        name, _, d = tok.partition(':')
        d = int(d) if d else 1
        out.append([pos, d, pitch(name), orn])
        pos += d
    assert pos == 11, (text, pos)
    return out


def accent(pos):
    if pos == 0:
        return 116
    if pos == 4:
        return 108
    if pos in GROUP_STARTS:
        return 98
    return 82


class Track:
    def __init__(self, name, channel, program=None, volume=100, pan=64):
        self.name, self.ch, self.ev = name, channel, []
        self.head = [mido.MetaMessage('track_name', name=name, time=0)]
        if program is not None:
            self.head.append(mido.Message('program_change', channel=channel, program=program, time=0))
        self.head.append(mido.Message('control_change', channel=channel, control=7, value=volume, time=0))
        self.head.append(mido.Message('control_change', channel=channel, control=10, value=pan, time=0))

    def note(self, start, dur, p, vel):
        vel = max(1, min(127, int(vel)))
        self.ev.append((int(start), 1, p, vel))
        self.ev.append((int(start + dur), 0, p, 0))

    def build(self, end_tick):
        tr = mido.MidiTrack(self.head)
        t = 0
        for tick, on, p, vel in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tr.append(mido.Message('note_on' if on else 'note_off', channel=self.ch,
                                   note=p, velocity=vel, time=tick - t))
            t = tick
        tr.append(mido.MetaMessage('end_of_track', time=max(0, end_tick - t)))
        return tr


def render_line(track, notes, gate=1.0, vel_scale=1.0, grace=30):
    """notes: list of (abs_tick, dur_ticks, pitch, ornament, bar_pos). Ornaments are
    played just before the beat, stealing time from the preceding note."""
    n = len(notes)
    for i, (t, d, p, orn, pos) in enumerate(notes):
        # ornaments in front of the *next* note shorten this one
        steal = 0
        if i + 1 < n and notes[i + 1][0] == t + d:
            nxt = notes[i + 1][3]
            steal = 2 * (grace - 2) if nxt == '~' else (grace if nxt else 0)
        vel = (accent(pos) + rng.randint(-4, 4)) * vel_scale
        length = d - steal if steal else max(40, int(d * gate))
        track.note(t, length, p, vel)
        prev_ok = i > 0 and notes[i - 1][0] + notes[i - 1][1] == t
        if not orn or not prev_ok:
            continue
        gv = vel * 0.72
        if orn == '~':
            g = grace - 2
            track.note(t - 2 * g, g, p, gv)
            track.note(t - g, g, neighbour(p, True), gv)
        elif orn == "'":
            track.note(t - grace, grace, neighbour(p, True), gv)
        elif orn == ',':
            track.note(t - grace, grace, neighbour(p, False), gv)
        elif orn == '^':
            hi = 76 if p < 76 else (81 if p < 81 else neighbour(p, True))
            track.note(t - grace, grace, hi, gv)


def reornament(notes, r, p_mord, p_grace, lower=False):
    """Own ornamentation for a doubling instrument (heterophony)."""
    out = []
    for i, (t, d, p, _, pos) in enumerate(notes):
        orn = ''
        same = i > 0 and notes[i - 1][2] == p and notes[i - 1][0] + notes[i - 1][1] == t
        x = r.random()
        if same:
            orn = "'"
        elif d >= 2 * S and pos in (0, 4) and x < p_mord:
            orn = '~'
        elif d >= 2 * S and x < p_grace:
            orn = ',' if lower else "'"
        elif pos in (0, 4, 7) and x < p_grace * 0.5:
            orn = "'"
        out.append((t, d, p, orn, pos))
    return out


melody = Track('Melody', 0, 109, volume=112, pan=64)        # gaida (bagpipe)
kaval = Track('Kaval', 1, 73, volume=92, pan=44)            # flute
gadulka = Track('Gadulka', 2, 110, volume=88, pan=84)       # fiddle
tambura = Track('Tambura', 3, 25, volume=84, pan=54)        # steel-string guitar
drone = Track('Gaida drone', 4, 109, volume=62, pan=64)     # bagpipe drone pipe
tupan = Track('Tupan', 9, None, volume=110, pan=64)         # percussion channel 10

BD, TOM, SW = 36, 41, 37
P1 = [(0, 'D', 120), (2, 't', 78), (4, 'D', 110), (6, 't', 54), (7, 't', 90), (9, 't', 80)]
P2 = [(0, 'D', 120), (2, 't', 78), (4, 'D', 110), (6, 't', 54), (7, 'D', 96), (9, 't', 84), (10, 't', 50)]
FILL = [(0, 'D', 120), (2, 't', 80), (3, 't', 48), (4, 'D', 112), (5, 't', 46), (6, 't', 56),
        (7, 'D', 104), (9, 't', 86), (10, 't', 54)]
END = [(0, 'D', 122), (2, 't', 82), (4, 'D', 114), (6, 't', 58), (7, 'D', 125)]

bar_no = 0
for name, bars, chords, with_kaval, gad_role, energy in SECTIONS:
    sec_start = bar_no * BAR
    line = []
    for b, text in enumerate(bars):
        t0 = (bar_no + b) * BAR
        for pos, d, p, orn in parse_bar(text):
            line.append((t0 + pos * S, d * S, p, orn, pos))
    # a chanter cannot re-tongue: repeated pitches are separated by a grace note
    for i in range(1, len(line)):
        if line[i][2] == line[i - 1][2] and not line[i][3]:
            line[i] = line[i][:3] + ("'",) + line[i][4:]
    render_line(melody, line)
    if with_kaval:
        render_line(kaval, reornament(line, random.Random(100 + bar_no), 0.55, 0.30),
                    gate=0.93, vel_scale=0.86)
    if gad_role == 'mel':
        render_line(gadulka, reornament(line, random.Random(200 + bar_no), 0.30, 0.35, lower=True),
                    gate=0.96, vel_scale=0.84)

    for b in range(len(bars)):
        t0 = (bar_no + b) * BAR
        last_bar = (bar_no + b) == 47
        # gadulka bowed drone (open strings e' + a') marking the long beat
        if gad_role == 'drone':
            for pos, d, v in ((0, 4, 78), (4, 3, 74), (7, 4, 66)):
                for p in (64, 69):
                    gadulka.note(t0 + pos * S, d * S - 14, p, v + rng.randint(-3, 3))
        # tambura strum
        grp = dict(zip(GROUP_STARTS, chords[b]))
        hits = [(0, 96, 4), (2, 70, 3), (4, 90, 4), (7, 82, 4), (9, 72, 3)]
        if energy:
            hits += [(6, 46, 2), (10, 44, 2)]
        if last_bar:
            hits = [(0, 98, 4), (2, 72, 3), (4, 92, 4), (7, 104, 4)]
        for pos, v, k in sorted(hits):
            ch = grp.get(pos) or grp[max(g for g in GROUP_STARTS if g <= pos)]
            ps = VOICING[ch][-k:] if k < 4 else VOICING[ch]
            nxt = min([h[0] for h in hits if h[0] > pos] + [11])
            dur = (nxt - pos) * S - 8 if not (last_bar and pos == 7) else 4 * S
            if pos in (6, 10):
                ps = ps[::-1]                     # up-stroke
            for j, p in enumerate(ps):
                tambura.note(t0 + pos * S + j * 4, dur - j * 4, p, v + rng.randint(-4, 4) - 2 * j)
        # tupan: heavy beater on 1 and on the long (3rd) beat, switch in between
        ph = b % 4
        if last_bar:
            pat = END
        elif ph == 3:
            pat = FILL
        elif energy and ph in (0, 2):
            pat = P2
        else:
            pat = P1
        for pos, kind, v in pat:
            v += rng.randint(-4, 4)
            if kind == 'D':
                tupan.note(t0 + pos * S, S, BD, v)
                tupan.note(t0 + pos * S, S, TOM, v * 0.6)
            else:
                tupan.note(t0 + pos * S, S // 2, SW, v)
    # drone pipe on A, re-sounded each section without a gap
    drone.note(sec_start, len(bars) * BAR, 57, 70)
    bar_no += len(bars)

END_TICK = bar_no * BAR
mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
cond = mido.MidiTrack([
    mido.MetaMessage('time_signature', numerator=11, denominator=16,
                     clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0),
    mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0),
    mido.MetaMessage('track_name', name='Kopanitsa (11/16, 2+2+3+2+2)', time=0),
    mido.MetaMessage('end_of_track', time=END_TICK),
])
mid.tracks.append(cond)
for tr in (melody, kaval, gadulka, tambura, drone, tupan):
    mid.tracks.append(tr.build(END_TICK))
mid.save('out.mid')
print('bars', bar_no, 'seconds', round(mid.length, 2))
