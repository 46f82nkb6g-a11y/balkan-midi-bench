"""Original daichovo horo in E phrygian, 9/8 (2+2+2+3). Writes out.mid."""
import re
import mido

TPQ = 480
E8 = TPQ // 2            # eighth note
BAR = 9 * E8
GRACE = 50               # ornament note length in ticks (~25 ms)
GROUPS = [2, 2, 2, 3]

# E phrygian, tonic E5 (kaval middle register)
SCALE = [72, 74, 76, 77, 79, 81, 83, 84, 86, 88, 89]
PITCH = {"d": 74, "e": 76, "f": 77, "g": 79, "a": 81, "b": 83,
         "c'": 84, "d'": 86, "e'": 88}

# token = pitch + length in eighths + ornament (~ mordent, ^ upper grace, v lower grace)
A = [
    "e1 b1 | b1^ a1 | b1 c'1 | b2~ a1",
    "g1 a1 | b1 a1 | g1 f1 | g3~",
    "e1 b1 | b1^ a1 | b1 c'1 | b2~ a1",
    "g1 a1 | g1 f1 | e2~ | e3^",
    "e1 b1 | b1^ c'1 | d'1 c'1 | b2~ a1",
    "g1 a1 | b1 a1 | g1 f1 | g3~",
    "a1^ g1 | f1 g1 | a1 g1 | f2~ g1",
    "f1 e1 | d1 e1 | e2~ | e3",
]
B = [
    "e'2~ | d'1 e'1 | d'1 c'1 | b2~ c'1",
    "d'1 c'1 | b1 c'1 | d'2~ | d'3^",
    "e'2~ | d'1 e'1 | d'1 c'1 | b2~ c'1",
    "d'1 c'1 | b1 a1 | b2~ | b3^",
    "c'2~ | b1 c'1 | b1 a1 | g2~ a1",
    "b1 a1 | g1 f1 | g2~ | g3^",
    "a1^ g1 | f1 g1 | a1 g1 | f2~ g1",
    "f1 e1 | d1 e1 | e2~ | e3",
]
C = [
    "e2^ | e1 f1 | g2~ | g2^ a1",
    "g1 f1 | e1 f1 | g2~ | f3^",
    "e2^ | e1 f1 | g2~ | g2^ a1",
    "b1 a1 | g1 f1 | g2~ | a3^",
    "a2^ | a1 b1 | c'2~ | c'2^ b1",
    "a1 b1 | a1 g1 | f2~ | g3^",
    "g1 f1 | e1 d1 | e1v f1 | g2~ f1",
    "e1 f1 | e1 d1 | e2~ | e3",
]
D = [
    "a1 b1 | c'1 b1 | a1 b1 | c'1^ d'1 c'1",
    "b1^ a1 | g1 a1 | b1 c'1 | b2~ a1",
    "a1 b1 | c'1 b1 | a1 b1 | c'1^ d'1 c'1",
    "b1^ a1 | g1 f1 | g1 a1 | b3~",
    "e'1^ d'1 | c'1 b1 | c'1 d'1 | e'2~ d'1",
    "c'1^ b1 | a1 b1 | c'1 b1 | a2~ g1",
    "a1^ g1 | f1 g1 | a1 g1 | f2~ g1",
    "f1 e1 | d1 e1 | e2~ | e3",
]
# tambura root per bar (open fifths, all inside the scale)
CH_A = "E E E E E E F E".split()
CH_B = "E G E E A G F E".split()
CH_C = "E E E A A D D E".split()
CH_D = "A E A E E A F E".split()
CHORD = {  # bass, dyad
    "E": (52, (59, 64)), "F": (53, (60, 65)), "G": (55, (62, 67)),
    "A": (57, (64, 69)), "D": (50, (57, 62)),
}

FORM = [(A, CH_A, False), (A, CH_A, False), (B, CH_B, False), (B, CH_B, False),
        (C, CH_C, True), (C, CH_C, True), (D, CH_D, True), (D, CH_D, True)]

TOK = re.compile(r"^([a-g]'?)(\d)([~^v]?)$")
ACCENT = {0: 114, 2: 100, 4: 100, 6: 108}


def parse_bar(text):
    """-> list of (pos_in_eighths, midi_pitch, length_in_eighths, ornament)"""
    out, pos = [], 0
    groups = [g.split() for g in text.split("|")]
    assert len(groups) == 4, text
    for want, grp in zip(GROUPS, groups):
        total = 0
        for tok in grp:
            m = TOK.match(tok)
            assert m, tok
            n = int(m.group(2))
            out.append((pos, PITCH[m.group(1)], n, m.group(3)))
            pos += n
            total += n
        assert total == want, (text, grp)
    return out


def neighbour(p, step):
    return SCALE[SCALE.index(p) + step]


class Track:
    def __init__(self, name, channel, program=None):
        self.name, self.channel, self.program = name, channel, program
        self.ev = []  # (tick, order, message)

    def note(self, start, length, pitch, vel):
        self.ev.append((start, 1, mido.Message("note_on", channel=self.channel, note=pitch, velocity=vel)))
        self.ev.append((start + length, 0, mido.Message("note_off", channel=self.channel, note=pitch, velocity=0)))

    def build(self, end_tick):
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage("track_name", name=self.name, time=0))
        if self.program is not None:
            tr.append(mido.Message("program_change", channel=self.channel, program=self.program, time=0))
        now = 0
        for tick, _, msg in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tr.append(msg.copy(time=tick - now))
            now = tick
        tr.append(mido.MetaMessage("end_of_track", time=end_tick - now))
        return tr


melody = Track("Melody", 0, 73)     # flute = kaval
drone = Track("Drone", 1, 109)      # bagpipe = gaida drone
tambura = Track("Tambura", 2, 25)   # steel guitar = tambura
gadulka = Track("Gadulka", 3, 110)  # fiddle = gadulka
tapan = Track("Tapan", 9)

DUM, DUM2, TEK = 36, 41, 37
n_bars = len(FORM) * 8
end_tick = n_bars * BAR

bar = 0
for sec_i, (section, chords, with_gadulka) in enumerate(FORM):
    sec_start = bar * BAR
    drone.note(sec_start, 8 * BAR, 52, 66)          # E3, re-struck per section, no gap
    for r, text in enumerate(section):
        t0 = bar * BAR
        last_bar = bar == n_bars - 1

        # --- melody (kaval) ---
        for pos, pitch, n, orn in parse_bar(text):
            start = t0 + pos * E8
            vel = ACCENT.get(pos, 84)
            gap = {1: 14, 2: 24, 3: 60}[n]
            end = start + n * E8 - gap
            if orn == "~":                             # upper mordent, on the beat
                up = neighbour(pitch, +1)
                melody.note(start, GRACE, pitch, vel)
                melody.note(start + GRACE, GRACE, up, vel - 14)
                melody.note(start + 2 * GRACE, end - start - 2 * GRACE, pitch, vel - 4)
            elif orn in "^v" and orn:                  # single grace note, on the beat
                g = neighbour(pitch, +1 if orn == "^" else -1)
                melody.note(start, GRACE, g, vel - 8)
                melody.note(start + GRACE, end - start - GRACE, pitch, vel)
            else:
                melody.note(start, end - start, pitch, vel)
            if with_gadulka:                           # plain doubling an octave below
                gadulka.note(start, n * E8 - gap - 6, pitch - 12, vel - 34)

        # --- tambura: bass on 1 and 4, open-fifth strums on 2 and 3 ---
        bass, dyad = CHORD[chords[r]]
        tambura.note(t0, 2 * E8 - 20, bass, 100)
        for pos, v in ((2, 80), (4, 80)):
            for p in dyad:
                tambura.note(t0 + pos * E8, E8 - 20, p, v)
        long_len = 3 * E8 - 20 if last_bar else 2 * E8 - 20
        tambura.note(t0 + 6 * E8, long_len, bass, 96)
        for p in dyad:
            tambura.note(t0 + 6 * E8, long_len, p, 84)
        if not last_bar:
            for p in dyad:
                tambura.note(t0 + 8 * E8, E8 - 20, p, 58)

        # --- tapan: dum on 1 and on the long 4th beat, tek on 2 and 3 ---
        if last_bar:
            pat = [(0, DUM, 122), (2, TEK, 92), (4, TEK, 94), (6, DUM, 124), (6, TEK, 100)]
        elif r == 7:
            pat = [(0, DUM, 120), (2, TEK, 92), (4, TEK, 94), (5, TEK, 62), (6, DUM, 116), (7, TEK, 66), (8, TEK, 88)]
        elif r == 3:
            pat = [(0, DUM, 120), (2, TEK, 90), (4, TEK, 92), (5, TEK, 58), (6, DUM, 112), (7, TEK, 58), (8, TEK, 82)]
        elif r % 2 == 1:
            pat = [(0, DUM, 118), (2, TEK, 90), (3, TEK, 52), (4, TEK, 90), (6, DUM, 112), (8, TEK, 78)]
        else:
            pat = [(0, DUM, 120), (2, TEK, 90), (4, TEK, 90), (6, DUM, 112), (7, TEK, 54), (8, TEK, 78)]
        for pos, key, v in pat:
            tapan.note(t0 + pos * E8, 100, key, v)
            if key == DUM:
                tapan.note(t0 + pos * E8, 100, DUM2, v - 28)
        bar += 1

drone.note(0, end_tick, 40, 58)                      # E2 held through the whole piece

mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage("track_name", name="Daichovo horo", time=0))
meta.append(mido.MetaMessage("time_signature", numerator=9, denominator=8,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(250), time=0))
meta.append(mido.MetaMessage("end_of_track", time=end_tick))
mid.tracks.append(meta)
for t in (melody, drone, tambura, gadulka, tapan):
    mid.tracks.append(t.build(end_tick))
mid.save("out.mid")
print("bars", n_bars, "seconds", mid.length)
