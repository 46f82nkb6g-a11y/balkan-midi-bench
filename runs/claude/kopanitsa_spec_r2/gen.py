"""Original kopanitsa / gankino horo in A aeolian, 11/16 (2+2+3+2+2). Writes out.mid."""
import random
import mido

random.seed(11)
TPB = 480
S = TPB // 4            # one sixteenth
BAR = 11 * S
GPOS = [0, 2, 4, 7, 9]  # group starts (sixteenths)
GLEN = [2, 2, 3, 2, 2]
PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SCALE = {9, 11, 0, 2, 4, 5, 7}  # A aeolian


def p(name):
    return 12 * (int(name[1]) + 1) + PC[name[0]]


def upper(n):
    return n + 1 if (n + 1) % 12 in SCALE else n + 2


# token = pitch:len16[:orn]  orn: m mordent, g grace (both passes); M / G = repeat only
A = [
    "A4:2 C5:1 B4:1 C5:2 D5:1 E5:2 E5:2:g",
    "F5:1 E5:1 D5:2 C5:3:m D5:1 C5:1 B4:2:G",
    "A4:2:M C5:1 B4:1 C5:2 D5:1 E5:2 E5:2:g",
    "D5:1 C5:1 B4:2 C5:3:m B4:2 A4:2:G",
    "E5:2:l G5:1 F5:1 E5:2 F5:1 E5:1 D5:1 C5:2",
    "D5:2:M F5:1 E5:1 D5:2 E5:1 D5:1 C5:1 B4:2",
    "C5:2 D5:2:G E5:3:m D5:2 C5:2",
    "B4:1 C5:1 D5:1 C5:1 B4:3:m A4:2 A4:2:g",
]
B = [
    "A5:2:m A5:1:g G5:1 A5:2 B5:1 C6:2 B5:2",
    "A5:2 G5:2:G F5:3:m G5:1 F5:1 E5:2",
    "A5:2:M A5:1:g G5:1 A5:2 B5:1 C6:2 B5:2",
    "A5:1 G5:1 F5:1 E5:1 F5:3:m E5:1 D5:1 E5:2:G",
    "G5:2:L G5:1:g F5:1 E5:2 F5:1 G5:1 A5:1 G5:2",
    "F5:2 F5:1:g E5:1 D5:2 E5:1 F5:1 G5:1 F5:2",
    "E5:2:M D5:2 C5:3:m D5:1 C5:1 B4:2",
    "C5:1 B4:1 A4:1 G4:1 A4:3:m A4:2 A4:2:g",
]
C = [
    "C5:2 C5:1:g D5:1 E5:3:m D5:1 C5:1 D5:2:G",
    "B4:2 B4:1:g C5:1 D5:3:m C5:1 B4:1 C5:2:G",
    "A4:1 B4:1 C5:1 D5:1 E5:2:M F5:1 E5:1 D5:1 C5:1 B4:1",
    "C5:2 A4:2 B4:3:m B4:2:g B4:2:g",
    "E5:2:l G5:2 G5:3:m F5:1 E5:1 F5:2",
    "D5:2:L F5:2 F5:3:m E5:1 D5:1 E5:2",
    "C5:1 D5:1 E5:1 F5:1 E5:2 D5:1 C5:2 B4:1 G4:1",
    "A4:2:M C5:1 B4:1 A4:3:m A4:2:g A4:2:g",
]
C_END = "A4:2:m C5:1 B4:1 A4:3:m A4:4:g"   # last bar of the piece: long tonic

# one chord per accent group (5 per bar)
HA = ["Am Am Am Am Am", "Dm Dm Am G G", "Am Am Am Am Am", "G G Am G Am",
      "C C C C C", "G G G G G", "Am Am Am G Am", "G G G Am Am"]
HB = ["Am Am Am Am G", "Am G F Em Em", "Am Am Am Am G", "Dm Dm Dm Em Em",
      "C C C C C", "Dm Dm Dm Dm Dm", "Am Am Am G G", "Am G Am Am Am"]
HC = ["C C C G G", "G G G Am Am", "Am Am Am Am Am", "Am Am Em Em Em",
      "C C C F F", "Dm Dm Dm Em Em", "Am Am Am Am G", "Am G Am Am Am"]

VOICING = {  # tambura, low string -> high string
    "Am": [57, 60, 64, 69], "G": [55, 59, 62, 67], "C": [55, 60, 64, 67],
    "F": [53, 57, 60, 65], "Dm": [57, 62, 65, 69], "Em": [52, 59, 64, 67],
}
BASS = {"Am": (45, 40), "G": (43, 38), "C": (48, 43), "F": (41, 48),
        "Dm": (50, 45), "Em": (40, 47)}  # (root, fifth)

sections = [(A, HA), (B, HB), (C, HC)]
bars, harm = [], []          # (tokens, is_repeat)
for mel, h in sections:
    for rep in (False, True):
        for i in range(8):
            bars.append((mel[i], rep))
            harm.append(h[i].split())
bars[-1] = (C_END, True)
NB = len(bars)
LAST = NB - 1

# ---------------------------------------------------------------- melody
main = []  # [start, dur, pitch, orn]
for b, (txt, rep) in enumerate(bars):
    t = b * BAR
    total = 0
    for tok in txt.split():
        f = tok.split(":")
        n, d = p(f[0]), int(f[1])
        o = f[2] if len(f) > 2 else ""
        if o in ("M", "G", "L"):
            o = o.lower() if rep else ""
        main.append([t + total * S, d * S, n, o])
        total += d
    assert total == 11, (b, txt, total)

GR = 40   # crushed on-beat grace note (~36 ms)
MO = 28   # mordent element (~25 ms): main-upper-main inside half a sixteenth
ACC = {0: 114, 2: 100, 4: 110, 7: 102, 9: 98}


def lower(n):
    return n - 1 if (n - 1) % 12 in SCALE else n - 2


mel_notes = []  # (start, end, pitch, vel)
for i, (st, du, n, o) in enumerate(main):
    pos = (st % BAR) // S
    vel = ACC.get(pos, 78) + random.randint(-3, 3)
    end = st + du - 6
    if o in ("g", "l") and i > 0:
        gn = upper(n) if o == "g" else lower(n)
        mel_notes.append((st, st + GR, gn, vel - 8))
        mel_notes.append((st + GR, end, n, vel))
    elif o == "m":
        mel_notes.append((st, st + MO, n, vel))
        mel_notes.append((st + MO, st + 2 * MO, upper(n), vel - 14))
        mel_notes.append((st + 2 * MO, end, n, vel - 6))
    else:
        mel_notes.append((st, end, n, vel))
mel_notes.sort()
for a, b2 in zip(mel_notes, mel_notes[1:]):
    assert a[1] <= b2[0], (a, b2)     # strictly monophonic
assert all(n[2] % 12 in SCALE for n in mel_notes)

# ---------------------------------------------------------------- tambura
tam_notes = []
TV = [100, 76, 96, 82, 76]
for b in range(NB):
    for g in range(5):
        if b == LAST and g == 4:
            continue
        st = b * BAR + GPOS[g] * S
        ln = GLEN[g] * S
        if b == LAST and g == 3:
            ln = 4 * S
        v = TV[g] + random.randint(-4, 4)
        for k, n in enumerate(VOICING[harm[b][g]]):
            tam_notes.append((st + 5 * k, st + ln - 12, n, v - 3 * (3 - k) // 2))

# ---------------------------------------------------------------- bass
bass_notes = []
for b in range(NB):
    h = harm[b]
    t0 = b * BAR
    hits = [(0, h[0], 0, 106)]
    if h[1] != h[0]:
        hits.append((2, h[1], 0, 92))
    hits.append((4, h[2], 0, 100))
    if b == LAST:
        hits.append((7, h[3], 0, 104))
    else:
        hits.append((7, h[3], 0 if h[3] != h[2] else 1, 92))
        if h[4] != h[3] or b % 4 == 3:
            hits.append((9, h[4], 0, 90))
    for j, (pos, ch, deg, v) in enumerate(hits):
        nxt = hits[j + 1][0] if j + 1 < len(hits) else 11
        bass_notes.append((t0 + pos * S, t0 + nxt * S - 10, BASS[ch][deg],
                           v + random.randint(-3, 3)))

# ---------------------------------------------------------------- tapan
DUM, DUM2, TEK = 36, 41, 37
drum_notes = []


def hit(t, kind, v):
    v += random.randint(-3, 3)
    if kind == "D":
        drum_notes.append((t, t + 60, DUM, v))
        drum_notes.append((t, t + 60, DUM2, v - 22))
    else:
        drum_notes.append((t, t + 40, TEK, v))


for b in range(NB):
    t0 = b * BAR
    hit(t0, "D", 116)
    hit(t0 + 2 * S, "T", 80)
    hit(t0 + 4 * S, "D", 108)
    if b == LAST:
        hit(t0 + 7 * S, "D", 112)
        hit(t0 + 7 * S, "T", 90)
        continue
    hit(t0 + 7 * S, "T", 94)
    if b % 2 == 1:
        hit(t0 + 7 * S, "D", 84)       # "dum tek DUM dum-tek" answer bar
    hit(t0 + 9 * S, "T", 84)
    if b % 4 == 3:
        hit(t0 + 10 * S, "T", 62)      # light pickup into next phrase

# ---------------------------------------------------------------- write file
mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
END = NB * BAR

meta = mido.MidiTrack()
meta.append(mido.MetaMessage("time_signature", numerator=11, denominator=16,
                             clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(140), time=0))
meta.append(mido.MetaMessage("key_signature", key="Am", time=0))
meta.append(mido.MetaMessage("track_name", name="Kopanitsa (Gankino horo)", time=0))
meta.append(mido.MetaMessage("end_of_track", time=END))
mid.tracks.append(meta)


def make_track(name, ch, prog, notes, vol, pan):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage("track_name", name=name, time=0))
    if prog is not None:
        tr.append(mido.Message("program_change", channel=ch, program=prog, time=0))
    tr.append(mido.Message("control_change", channel=ch, control=7, value=vol, time=0))
    tr.append(mido.Message("control_change", channel=ch, control=10, value=pan, time=0))
    ev = []
    for st, en, n, v in notes:
        ev.append((st, 1, n, max(1, min(127, v))))
        ev.append((en, 0, n, 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    now = 0
    for t, on, n, v in ev:
        tr.append(mido.Message("note_on" if on else "note_off", channel=ch,
                               note=n, velocity=v, time=t - now))
        now = t
    tr.append(mido.MetaMessage("end_of_track", time=END - now))
    mid.tracks.append(tr)


make_track("Melody", 0, 110, mel_notes, 118, 64)
make_track("Tambura", 1, 25, tam_notes, 78, 44)
make_track("Bass", 2, 32, bass_notes, 100, 64)
make_track("Tapan", 9, None, drum_notes, 100, 72)
mid.save("out.mid")
print("bars", NB, "seconds", round(mid.length, 2), "melody notes", len(mel_notes))
