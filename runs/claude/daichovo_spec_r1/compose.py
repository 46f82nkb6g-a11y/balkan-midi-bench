"""Original daichovo horo in E phrygian, 9/8 (2+2+2+3), kaval + gaida drone + tambura + tapan."""
import mido

PPQ = 480
E8 = PPQ // 2            # eighth note = 240 ticks
BAR = 9 * E8
ORN = 60                 # grace / mordent sub-note length (a 32nd, ~30 ms)
GROUP_STARTS = (0, 2, 4, 6)

SCALE = [74, 76, 77, 79, 81, 83, 84, 86, 88, 89, 91]      # D5 E5 F5 G5 A5 B5 C6 D6 E6 F6 G6
NAMES = ["d", "e", "f", "g", "a", "b", "c'", "d'", "e'", "f'", "g'"]
PITCH = dict(zip(NAMES, SCALE))


def upper(p):
    return SCALE[SCALE.index(p) + 1]


# Notation: name[dur in eighths, default 1]; prefix ~ = mordent (main-upper-main),
# ^ = on-beat grace from the upper scale neighbour.  Bars are separated by "|".
A = """~e2 g a  ^b a  ^g f e | ~g2 f e  ^f g  ^f e d | ~e2 g a  ^b a  ^g f e | ~f2 ~g2  f e  ^d3 |
       ~e2 g a  ^b a  ^g f e | ~g2 f e  ^f g  ^f e d | ~e2 g a  ^b a  ^g f g | ~f2 e d  ~e2  ^e3"""
B = """~e f  ^g a  b a  ^g f e | ^g f  e f  ^g a  ^g f e | ~e f  ^g a  b c'  ^b a g | ~a2 ~b2  a g  ^a3 |
       ~e f  ^g a  b a  ^g f e | ^g f  e f  ^g a  ^g f e | a b  ^c' b  a g  ^f g f | e d  e f  ~e2  ^e3"""
C = """~e'2 d' c'  ^d' e'  ^d' c' b | ~c'2 b a  ^b c'  ~b2 a | ~e'2 d' c'  ^d' e'  ^d' c' b | ~d'2 ~c'2  b a  ^b3 |
       ~e'2 d' c'  ^d' e'  ^d' c' b | ~c'2 b a  ^b c'  ~b2 a | ^g a  b a  ^g f  ~e f g | ~g2 ~f2 ~e2 ^e3"""
D = """~e2 ~f2  e d  ~e f e | ~g2 ~a2  g f  ^g a g | ~e2 ~f2  e d  ~e f e | ^a g  ^f e  ~d2  ^e3 |
       ~e2 ~f2  e d  ~e f e | ~g2 ~a2  g f  ^g a g | ^g a  g f  ^e f  ^g f e | ~f2 e d  ~e2  ^e3"""
FORM = [A, A, B, B, C, C, D, D]


def parse(section):
    bars = []
    for bar in section.split("|"):
        notes = []
        for tok in bar.split():
            orn = tok[0] if tok[0] in "~^" else ""
            body = tok[len(orn):]
            dur = int(body[-1]) if body[-1].isdigit() else 1
            name = body[:-1] if body[-1].isdigit() else body
            notes.append((PITCH[name], dur, orn))
        assert sum(n[1] for n in notes) == 9, bar
        bars.append(notes)
    assert len(bars) == 8
    return bars


def melody_events():
    """Return list of (start_tick, end_tick, pitch, velocity)."""
    ev = []
    bar_no = 0
    prev = None
    for section in FORM:
        for bar in parse(section):
            pos = 0
            for pitch, dur, orn in bar:
                t0 = bar_no * BAR + pos * E8
                t1 = t0 + dur * E8
                vel = {0: 114, 2: 100, 4: 100, 6: 108}.get(pos, 86)
                if orn == "^":
                    cut = upper(pitch)
                    if cut == prev:            # arriving from the step above: cut from a third above
                        cut = upper(cut)
                    ev.append((t0, t0 + ORN, cut, vel))
                    ev.append((t0 + ORN, t1, pitch, vel - 4))
                elif orn == "~":
                    ev.append((t0, t0 + ORN, pitch, vel))
                    ev.append((t0 + ORN, t0 + 2 * ORN, upper(pitch), vel - 10))
                    ev.append((t0 + 2 * ORN, t1, pitch, vel - 6))
                else:
                    ev.append((t0, t1, pitch, vel))
                prev = pitch
                pos += dur
            bar_no += 1
    return ev, bar_no


def to_track(name, channel, program, events):
    """events: (start, end, pitch, vel) in absolute ticks."""
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage("track_name", name=name, time=0))
    if program is not None:
        tr.append(mido.Message("program_change", channel=channel, program=program, time=0))
    msgs = []
    for s, e, p, v in events:
        msgs.append((s, 1, mido.Message("note_on", channel=channel, note=p, velocity=v)))
        msgs.append((e, 0, mido.Message("note_off", channel=channel, note=p, velocity=0)))
    msgs.sort(key=lambda m: (m[0], m[1]))
    now = 0
    for t, _, m in msgs:
        tr.append(m.copy(time=t - now))
        now = t
    return tr, now


mel, n_bars = melody_events()
total = n_bars * BAR

# Gaida-style drone: E3 held without a gap, re-sounded at each 8-bar section.
drone = [(b * BAR, (b + 8) * BAR, 52, 62) for b in range(0, n_bars, 8)]

# Tambura: open fifth E-B, bass on the bar line, strums on every group start (2+2+2+3).
tambura = []
for b in range(n_bars):
    t = b * BAR
    last = b == n_bars - 1
    busy = (b // 16) in (1, 3)                      # B and D sections drive harder
    tambura.append((t, t + 2 * E8, 40, 106))        # E2 on the downbeat
    for pos, vel, ln in ((0, 96, 2), (2, 84, 2), (4, 86, 2), (6, 100, 3 if last else 2)):
        for p in (59, 64):                          # B3 + E4
            tambura.append((t + pos * E8, t + (pos + ln) * E8, p, vel))
    tambura.append((t + 6 * E8, t + (9 if last else 8) * E8, 47, 96))   # B2 marks the long beat
    if not last:
        if busy:
            tambura.append((t + 7 * E8, t + 8 * E8, 59, 54))
        for p in (59, 64):
            tambura.append((t + 8 * E8, t + 9 * E8, p, 62))

# Tapan: heavy beater (bass drum) on the strong beats, thin stick on the others.
KICK, STICK = 36, 37
tapan = []
for b in range(n_bars):
    t = b * BAR
    last = b == n_bars - 1
    busy = (b // 16) in (1, 3)
    fill = b % 8 == 7 and not last
    hits = [(0, KICK, 122), (2, STICK, 104), (4, KICK, 98), (6, KICK, 116), (6, STICK, 96)]
    if busy:
        hits += [(1, STICK, 44), (3, STICK, 46), (5, STICK, 46)]
    if fill:
        hits += [(2, KICK, 80), (7, STICK, 68), (8, STICK, 86)]
    elif not last:
        hits += [(7, STICK, 48), (8, STICK, 62)]
    for pos, note, vel in hits:
        tapan.append((t + pos * E8, t + pos * E8 + E8 // 2, note, vel))

mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
cond = mido.MidiTrack()
cond.append(mido.MetaMessage("track_name", name="Daichovo horo", time=0))
cond.append(mido.MetaMessage("time_signature", numerator=9, denominator=8,
                             clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(250), time=0))
cond.append(mido.MetaMessage("end_of_track", time=total))
mid.tracks.append(cond)

for name, ch, prog, evs in (("Melody", 0, 73, mel), ("Drone", 1, 109, drone),
                            ("Tambura", 2, 25, tambura), ("Tapan", 9, 0, tapan)):
    tr, end = to_track(name, ch, prog, evs)
    tr.append(mido.MetaMessage("end_of_track", time=total - end))
    mid.tracks.append(tr)

mid.save("out.mid")
print("bars", n_bars, "seconds", round(mid.length, 3), "melody notes", len(mel))
