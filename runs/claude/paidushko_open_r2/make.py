"""Original paidushko horo (5/8 = 2+3) in A hijaz for a bitov-style ensemble."""
import random
import mido

TPQ = 480
E = TPQ // 2          # eighth note
BAR = 5 * E           # 5/8
BPM = 210             # quarter notes per minute  (eighth = 420)
G = 60                # grace-note length in ticks (~36 ms)
rng = random.Random(11)

N = {'E4': 64, 'F4': 65, 'G4': 67, 'A4': 69, 'Bb4': 70, 'C#5': 73, 'D5': 74,
     'E5': 76, 'F5': 77, 'G5': 79, 'A5': 81, 'Bb5': 82}
SCALE = sorted(N.values())          # A hijaz: A Bb C# D E F G


def up(p, k=1):
    return SCALE[min(SCALE.index(p) + k, len(SCALE) - 1)]


def parse(txt):
    """'A4:1 Bb4:1 | C#5:2 D5:1 / ...' -> list of bars, each [(pitch, eighths)]"""
    bars = []
    for bar in txt.strip().split('/'):
        notes = []
        for tok in bar.replace('|', ' ').split():
            name, dur = tok.split(':')
            notes.append((N[name], float(dur)))
        assert abs(sum(d for _, d in notes) - 5) < 1e-9, bar
        bars.append(notes)
    return bars


# ---- the tune: four kolena of 8 bars (4+4) and a 4-bar coda -----------------
KOL = {
    'A': parse("""A4:1 Bb4:1 | C#5:2 D5:1 /
                  E5:1 D5:1 | C#5:2 Bb4:1 /
                  C#5:1 D5:1 | E5:1 D5:1 C#5:1 /
                  Bb4:2 | A4:3 /
                  A4:1 Bb4:1 | C#5:2 D5:1 /
                  E5:1 F5:1 | E5:2 D5:1 /
                  D5:1 C#5:1 | Bb4:1 A4:1 G4:1 /
                  A4:2 | A4:3"""),
    'B': parse("""E5:1 E5:1 | F5:2 E5:1 /
                  D5:1 E5:1 | F5:1 E5:1 D5:1 /
                  C#5:1 D5:1 | E5:2 D5:1 /
                  D5:2 | E5:3 /
                  G5:2 | F5:1 E5:1 D5:1 /
                  E5:1 F5:1 | E5:1 D5:1 C#5:1 /
                  D5:1 C#5:1 | Bb4:2 C#5:1 /
                  Bb4:2 | A4:3"""),
    'C': parse("""D5:1 E5:1 | F5:2 G5:1 /
                  A5:2 | G5:1 F5:1 E5:1 /
                  F5:1 G5:1 | F5:1 E5:1 D5:1 /
                  E5:2 | D5:3 /
                  D5:1 E5:1 | F5:2 G5:1 /
                  A5:1 G5:1 | F5:1 E5:1 D5:1 /
                  E5:1 D5:1 | C#5:2 Bb4:1 /
                  A4:2 | A4:3"""),
    'D': parse("""A4:1 A4:.5 Bb4:.5 | C#5:1 Bb4:1 A4:1 /
                  G4:1 A4:1 | Bb4:2 A4:1 /
                  C#5:1 C#5:.5 D5:.5 | E5:1 D5:1 C#5:1 /
                  Bb4:1 C#5:1 | Bb4:1 A4:2 /
                  A4:1 A4:.5 Bb4:.5 | C#5:1 Bb4:1 A4:1 /
                  G4:1 A4:1 | Bb4:2 C#5:1 /
                  D5:1 C#5:.5 Bb4:.5 | C#5:1 Bb4:1 G4:1 /
                  A4:2 | A4:3"""),
    'X': parse("""C#5:1 D5:1 | E5:1 D5:1 C#5:1 /
                  Bb4:2 | A4:1 G4:1 A4:1 /
                  D5:1 C#5:1 | Bb4:1 A4:1 G4:1 /
                  A4:2 | A4:3"""),
}
# harmony per bar; 'Gm/A' = Gm on the short beat, A on the long beat
HARM = {
    'A': ['A', 'A', 'A', 'Gm/A', 'A', 'Dm', 'Gm', 'A'],
    'B': ['A', 'Dm', 'A', 'A', 'Gm', 'A', 'Gm', 'Gm/A'],
    'C': ['Dm', 'Dm', 'Dm', 'A/Dm', 'Dm', 'Dm', 'A', 'A'],
    'D': ['A', 'Gm', 'A', 'Gm/A', 'A', 'Gm', 'Gm', 'A'],
    'X': ['A', 'Gm/A', 'Gm', 'A'],
}
CH = {  # bass on beat 1, bass on beat 2, chord tones (tambura register)
    'A':  (57, 52, [61, 64, 69]),
    'Gm': (55, 50, [62, 67, 70]),
    'Dm': (50, 57, [62, 65, 69]),
}
#        kolyano, ornament level, kaval?, gadulka?, tapan pattern set
FORM = [('A', 1, 0, 0, 0), ('A', 2, 1, 0, 1),
        ('B', 1, 0, 1, 1), ('B', 2, 1, 1, 2),
        ('C', 1, 1, 0, 1), ('C', 2, 1, 1, 2),
        ('D', 1, 0, 1, 1), ('D', 2, 1, 1, 2),
        ('A', 2, 1, 1, 2), ('A', 2, 1, 1, 2),
        ('X', 2, 1, 1, 2)]


def flat(bars, bar0):
    out = []
    for b, bar in enumerate(bars):
        pos = 0.0
        for p, d in bar:
            out.append({'start': int((bar0 + b) * BAR + pos * E), 'dur': int(d * E),
                        'pitch': p, 'pos': pos})
            pos += d
    return out


def vel_for(pos, base):
    v = base + (22 if pos == 0 else 12 if pos == 2 else 0)
    return max(1, min(127, v + rng.randint(-3, 3)))


def ornament(notes, level, style):
    """Return [(start, dur, pitch, vel)] with gaida/kaval/gadulka style ornaments."""
    base = {'gaida': 86, 'kaval': 74, 'gadulka': 72}[style]
    out, prev_main = [], None            # prev_main = index in out of previous sustained note
    for i, n in enumerate(notes):
        s, d, p, pos = n['start'], n['dur'], n['pitch'], n['pos']
        level = n.get('level', level)
        prev_p = notes[i - 1]['pitch'] if i else None
        v = vel_for(pos, base)
        # --- grace before the beat (stolen from the previous note) ---
        pre = None
        if style == 'gaida' and prev_main is not None:
            if prev_p == p:                       # gaida cannot tongue: split repeats
                pre = up(p, 2) if p <= 74 else up(p, 1)
            elif d >= E and pos == 0 and rng.random() < (0.25 if level == 1 else 0.6):
                pre = up(p, 1)
            elif d >= E and pos == 2 and level == 2 and rng.random() < 0.3:
                pre = up(p, 1)
        if style == 'kaval' and prev_main is not None and d >= E and pos == 0 \
                and rng.random() < 0.3:
            pre = up(p, 1)
        if pre is not None and pre == prev_p:
            pre = up(p, 2)
        if pre is not None and out[prev_main][1] > 2 * G:
            ps, pd, pp, pv = out[prev_main]
            out[prev_main] = (ps, pd - G, pp, pv)
            out.append((s - G, G, pre, base - 14))
        # --- mordent on long notes ---
        want = False
        if d >= 2 * E:
            if style == 'gaida':
                want = d >= 3 * E or level == 2 or rng.random() < 0.5
            elif style == 'kaval':
                want = d >= 3 * E or rng.random() < 0.35
            else:
                want = d >= 3 * E and rng.random() < 0.5
        if want:
            out.append((s, G, p, v))
            out.append((s + G, G, up(p, 1), base - 12))
            out.append((s + 2 * G, d - 2 * G, p, base - 6))
        else:
            out.append((s, d, p, v))
        prev_main = len(out) - 1
    if style == 'gadulka':                         # bowed: tiny gaps between notes
        out = [(s, max(30, d - 14), p, v) for s, d, p, v in out]
    return out


mel_plain, kav, gad, tam, drone, tap = [], [], [], [], [], []
bar0 = 0
for sec, (k, level, use_kav, use_gad, tp) in enumerate(FORM):
    bars = KOL[k]
    nb = len(bars)
    plain = flat(bars, bar0)
    final = (k == 'X')
    if final:                                      # last bar: one long tonic
        plain = plain[:-2] + [{'start': (bar0 + nb - 1) * BAR, 'dur': BAR,
                               'pitch': N['A4'], 'pos': 0.0}]
    mel_plain += [dict(n, level=level) for n in plain]
    if use_kav:
        kav += ornament(plain, level, 'kaval')
    if use_gad:
        gad += ornament(plain, level, 'gadulka')
    # gaida drone (ruchilo) on the tonic
    drone.append((bar0 * BAR, nb * BAR, 45, 62))
    for b in range(nb):
        t0 = (bar0 + b) * BAR
        lastbar = final and b == nb - 1
        # ---- tambura: bass+chord on the two accents, light strums between ----
        h = HARM[k][b].split('/')
        h1, h2 = h[0], h[-1]
        if lastbar:
            b1, _, ch = CH['A']
            for p in [45, b1] + ch:
                tam.append((t0, 2 * E, p, 100))
            for p in [45, b1] + ch:
                tam.append((t0 + 2 * E, 3 * E, p, 96))
        else:
            for pos, hh, bass_i, vch, vb in [(0, h1, 0, 84, 98), (1, h1, None, 52, 0),
                                             (2, h2, 1, 74, 88), (3, h2, None, 48, 0),
                                             (4, h2, None, 58, 0)]:
                c = CH[hh]
                if bass_i is not None:
                    tam.append((t0 + pos * E, E + 100, c[bass_i], vb + rng.randint(-3, 3)))
                for p in c[2]:
                    tam.append((t0 + pos * E, E - 50, p, vch + rng.randint(-3, 3)))
        # ---- tapan: mallet (36) on 1, switch (37) on 3, light taps between ----
        if lastbar:
            pat = [(0, 36, 122), (0, 37, 100), (2, 36, 116), (2, 37, 104)]
        elif b % 4 == 3 and tp >= 1:               # phrase-end fill
            pat = [(0, 36, 116), (2, 36, 96), (2, 37, 98), (3, 37, 62), (4, 37, 80)]
        elif tp == 0:
            pat = [(0, 36, 110), (2, 37, 88)]
        elif tp == 1 or b % 2 == 0:
            pat = [(0, 36, 114), (2, 37, 94), (4, 37, 58)]
        else:
            pat = [(0, 36, 116), (1, 37, 46), (2, 37, 96), (2, 36, 78), (3, 37, 48),
                   (4, 37, 60)]
        for pos, note, v in pat:
            tap.append((t0 + pos * E, 110, note, min(127, v + rng.randint(-3, 3))))
    bar0 += nb

TOTAL_BARS = bar0
mel = ornament(mel_plain, 1, 'gaida')


def track(name, ch, prog, events, vol=100, pan=64):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if prog is not None:
        tr.append(mido.Message('program_change', channel=ch, program=prog, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=7, value=vol, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=10, value=pan, time=0))
    evs = []
    for s, d, p, v in events:
        evs.append((s, 1, p, v))
        evs.append((s + d, 0, p, 0))
    evs.sort(key=lambda e: (e[0], e[1]))           # note-offs before note-ons
    t = 0
    for tick, on, p, v in evs:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p,
                               velocity=v, time=tick - t))
        t = tick
    tr.append(mido.MetaMessage('end_of_track', time=0))
    return tr


mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('track_name', name='Paidushko horo', time=0))
meta.append(mido.MetaMessage('time_signature', numerator=5, denominator=8,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage('key_signature', key='Dm', time=0))
meta.append(mido.MetaMessage('end_of_track', time=TOTAL_BARS * BAR))
mid.tracks.append(meta)
mid.tracks.append(track('Melody', 0, 109, mel, vol=112, pan=64))        # gaida
mid.tracks.append(track('Kaval', 1, 73, kav, vol=92, pan=44))           # flute
mid.tracks.append(track('Gadulka', 2, 110, gad, vol=88, pan=84))        # fiddle
mid.tracks.append(track('Tambura', 3, 25, tam, vol=84, pan=54))         # steel-string lute
mid.tracks.append(track('Gaida drone', 4, 109, drone, vol=74, pan=64))  # ruchilo on A
mid.tracks.append(track('Tapan', 9, None, tap, vol=110, pan=64))        # channel 10
mid.save('out.mid')
print('bars', TOTAL_BARS, 'seconds', round(mid.length, 2))
