#!/usr/bin/env python
"""Original daichovo horo (9/8 = 2+2+2+3) for a bitov ensemble: kaval, gadulka, gaida, tambura, tupan."""
import math
import random
import re

import mido

random.seed(11)
TPQ = 480
P = TPQ // 2            # one eighth-note pulse
BAR = 9 * P
BPM = 228               # quarter notes/min -> 456 eighth pulses/min, 1.18 s per bar
GROUPS = (2, 2, 2, 3)

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SCALE = {9, 11, 1, 2, 4, 6, 8}          # A major


def n(s):
    m = re.match(r'^([A-G])([#b]?)(\d)$', s)
    return 12 * (int(m.group(3)) + 1) + NOTE[m.group(1)] + {'#': 1, 'b': -1, '': 0}[m.group(2)]


def up(p):
    q = p + 1
    while q % 12 not in SCALE:
        q += 1
    return q


def down(p):
    q = p - 1
    while q % 12 not in SCALE:
        q -= 1
    return q


def bar(s):
    """'C#5:1 D5:1 | E5:2m | ...' -> [(pos, dur, pitch, orn)] in pulses; checks the 2+2+2+3 grouping."""
    out, pos = [], 0
    groups = [g.split() for g in s.split('|')]
    assert len(groups) == 4, s
    for g, glen in zip(groups, GROUPS):
        tot = 0
        for tok in g:
            m = re.match(r'^([A-G][#b]?\d):(\d)([a-z]*)$', tok)
            assert m, tok
            d = int(m.group(2))
            out.append((pos, d, n(m.group(1)), m.group(3)))
            pos += d
            tot += d
        assert tot == glen, (s, g)
    return out


# ---------------------------------------------------------------- the tune
# m = mordent (note-upper-note), t = short trill, c = cut (grace from above, before the beat)
K = {
    'A': dict(
        bars=["C#5:1 D5:1 | E5:2m | E5:1c F#5:1 | E5:1 D5:1 C#5:1",
              "D5:2m | D5:1c E5:1 | D5:1 C#5:1 | B4:2m C#5:1",
              "C#5:1 D5:1 | E5:2m | E5:1c F#5:1 | E5:1 D5:1 C#5:1"],
        end1="D5:1m E5:1 | D5:1 C#5:1 | B4:1 G#4:1 | A4:2m B4:1",
        end2="D5:1m E5:1 | D5:1 C#5:1 | B4:1 G#4:1 | A4:3m",
        harm=["A A A A", "E E E E", "A A A A"], h1="E E E A", h2="E E E A"),
    'B': dict(
        bars=["E5:1 A5:1 | A5:2m | G#5:1 A5:1 | B5:1m A5:1 G#5:1",
              "A5:1m G#5:1 | F#5:1 E5:1 | F#5:2m | E5:3t",
              "E5:1 A5:1 | A5:2m | G#5:1 A5:1 | B5:1m A5:1 G#5:1"],
        end1="G#5:1m F#5:1 | E5:1 D5:1 | C#5:1 B4:1 | A4:2m C#5:1",
        end2="G#5:1m F#5:1 | E5:1 D5:1 | C#5:1 B4:1 | A4:3m",
        harm=["A A A A", "D D D E", "A A A A"], h1="E E E A", h2="E E E A"),
    'C': dict(
        bars=["F#5:2m | E5:1 F#5:1 | G#5:2 | F#5:2m E5:1",
              "F#5:1m E5:1 | D5:1 E5:1 | D5:2m | C#5:3t",
              "F#5:2m | E5:1 F#5:1 | G#5:2 | A5:2m G#5:1"],
        end1="F#5:1m G#5:1 | F#5:1 E5:1 | D5:1 E5:1 | F#5:3m",
        end2="F#5:1m G#5:1 | F#5:1 E5:1 | D5:1 C#5:1 | B4:2m G#4:1",
        harm=["F#m F#m F#m F#m", "F#m Bm Bm C#5", "F#m F#m F#m F#m"],
        h1="F#m F#m E F#m", h2="F#m F#m Bm E"),
    'D': dict(
        bars=["A4:1 B4:1 | C#5:1 D5:1 | E5:1m F#5:1 | E5:1 D5:1 C#5:1",
              "B4:1 C#5:1 | D5:1 E5:1 | F#5:1m G#5:1 | F#5:1 E5:1 D5:1",
              "C#5:1 D5:1 | E5:1 F#5:1 | G#5:1m A5:1 | G#5:1 F#5:1 E5:1"],
        end1="F#5:1m E5:1 | D5:1 C#5:1 | B4:1 G#4:1 | A4:2m G#4:1",
        end2="F#5:1m E5:1 | D5:1 C#5:1 | B4:1 G#4:1 | A4:3m",
        harm=["A A A A", "Bm Bm Bm E", "A A A E"], h1="D D E A", h2="D D E A"),
    'E': dict(
        bars=["E5:2m | E5:2c | F#5:1 G#5:1 | A5:2m B5:1",
              "A5:2 | G#5:1 F#5:1 | G#5:2m | E5:3t",
              "E5:2m | E5:2c | F#5:1 G#5:1 | A5:2m B5:1"],
        end1="A5:1m G#5:1 | F#5:1 E5:1 | F#5:1 G#5:1 | A5:3m",
        end2="A5:1m G#5:1 | F#5:1 E5:1 | F#5:1 G#5:1 | A5:3t",
        harm=["A A E A", "A E E E", "A A E A"], h1="A D E A", h2="A D E A",
        # gadulka second voice (thirds / sixths under the kaval), northern style
        second=["C#5:2 | C#5:2c | D5:1 E5:1 | E5:3",
                "E5:2 | E5:1 D5:1 | E5:2 | B4:3",
                "C#5:2 | C#5:2c | D5:1 E5:1 | E5:3",
                "F#5:1 E5:1 | D5:1 C#5:1 | D5:1 E5:1 | C#5:3"]),
}
ORDER = ['A', 'B', 'C', 'D', 'E', 'A', 'B']          # each kolyano played twice -> 56 bars
DYN = [0, 6, -6, 4, 8, 4, 9]

CH = {  # chord tones for the tambura strum, and bass (root, alternate)
    'A': ([57, 61, 64], 45, 52), 'E': ([56, 59, 64], 40, 47), 'D': ([57, 62, 66], 50, 45),
    'F#m': ([57, 61, 66], 42, 49), 'Bm': ([59, 62, 66], 47, 42), 'C#5': ([56, 61, 68], 49, 44),
}
DBL = {  # gadulka drone double-stops for kolyano C
    'F#m': (66, 73), 'Bm': (66, 71), 'C#5': (68, 73), 'E': (64, 71), 'A': (64, 69), 'D': (66, 69),
}

# ---------------------------------------------------------------- lay out the form
bars = []   # dict(idx, sec, kol, rep, notes, harm, dyn, last)
for si, kol in enumerate(ORDER):
    k = K[kol]
    for rep in (1, 2):
        seq = k['bars'] + [k['end1'] if rep == 1 else k['end2']]
        hs = k['harm'] + [k['h1'] if rep == 1 else k['h2']]
        for j in range(4):
            bars.append(dict(idx=len(bars), sec=si, kol=kol, rep=rep, j=j, notes=bar(seq[j]),
                             harm=hs[j].split(), dyn=DYN[si] + (2 if rep == 2 else 0),
                             second=bar(k['second'][j]) if 'second' in k else None))
NB = len(bars)
ACC = {0: 112, 2: 98, 4: 100, 6: 106}


def flat(blist, key='notes'):
    out = []
    for b in blist:
        for pos, d, p, o in b[key]:
            out.append(dict(t=b['idx'] * BAR + pos * P, d=d * P, p=p, o=o, pos=pos, dyn=b['dyn'], rep=b['rep']))
    return out


def realize(notes, style, shift=0, gap=18):
    """Turn main notes + ornament marks into (start, dur, pitch, vel) with style-specific ornaments."""
    out = []
    prev_p = None
    for x in notes:
        t, d, p, o, pos = x['t'], x['d'], x['p'] + shift, x['o'], x['pos']
        vel = ACC.get(pos, 86) + x['dyn'] + random.randint(-3, 3)
        if style == 'gadulka':
            if o == 't':
                o = 'm'
            if o == 'm' and d < 2 * P:
                o = ''
        elif style == 'gaida':
            if o == 'm' and p >= n('B5'):          # top of the chanter: no upper neighbour
                o = ''
            if not o and prev_p == p:
                o = 'c'
            elif not o and pos == 0 and random.random() < 0.6:
                o = 'c'
        elif style == 'kaval':
            if not o and x['rep'] == 2 and pos in (2, 4) and d == P and random.random() < 0.3:
                o = 'm'
        if style == 'second' and o == 'm':
            o = ''
        vel = max(40, min(124, vel))
        aux = max(36, vel - 16)
        if o == 'c':
            G = 56
            gp = up(p) if style != 'gaida' or p >= n('E5') else (n('E5') if random.random() < 0.5 else up(p))
            if t - G >= 0 and (not out or out[-1][0] + out[-1][1] <= t - G or out[-1][1] > G + 60):
                if out and out[-1][0] + out[-1][1] > t - G:
                    s0, d0, p0, v0 = out[-1]
                    out[-1] = (s0, t - G - s0, p0, v0)
                out.append((t - G, G, gp, aux))
            out.append((t, d - gap, p, vel))
        elif o == 'm':
            a = 80
            out += [(t, a, p, vel), (t + a, a, up(p), aux), (t + 2 * a, d - 2 * a - gap, p, vel - 6)]
        elif o == 't' and d >= 2 * P:
            a = 80
            out += [(t, a, p, vel), (t + a, a, up(p), aux), (t + 2 * a, a, p, vel - 8),
                    (t + 3 * a, a, up(p), aux), (t + 4 * a, d - 4 * a - gap, p, vel - 6)]
        else:
            out.append((t, d - gap, p, vel))
        prev_p = p
    return out


# ---------------------------------------------------------------- parts
ev = {name: [] for name in ('Melody', 'Gadulka', 'Gaida', 'Tambura', 'Tupan')}
ORD = {'note_off': 0, 'pitchwheel': 1, 'control_change': 1, 'program_change': 1, 'note_on': 2}


def add_note(tr, ch, t, d, p, v):
    ev[tr].append((t, 'note_on', dict(channel=ch, note=p, velocity=int(v))))
    ev[tr].append((t + max(d, 20), 'note_off', dict(channel=ch, note=p, velocity=0)))


# Kaval (lead) - whole piece
kav = realize(flat(bars), 'kaval')
for t, d, p, v in kav:
    add_note('Melody', 0, t, d, p, v)
# finger vibrato on the long held notes (pitch bend, about +-14 cents)
TPS = TPQ * BPM / 60.0
for t, d, p, v in kav:
    if d >= 300:
        t0, t1 = t + 90, t + d
        tt = t0
        while tt < t1 - 10:
            ramp = min(1.0, (tt - t0) / 200.0)
            val = int(570 * ramp * math.sin(2 * math.pi * 5.8 * (tt - t0) / TPS))
            ev['Melody'].append((tt, 'pitchwheel', dict(channel=0, pitch=val)))
            tt += 22
        ev['Melody'].append((t1, 'pitchwheel', dict(channel=0, pitch=0)))

# Gadulka: enters on the repeat of the first kolyano; drone double-stops in C; second voice in E
for si in range(len(ORDER)):
    sb = [b for b in bars if b['sec'] == si]
    kol = ORDER[si]
    if kol == 'C':
        for b in sb:
            for g, pos in enumerate((0, 2, 4, 6)):
                lo, hi = DBL[b['harm'][g]]
                dur = (3 if g == 3 else 2) * P - 30
                v = ACC[pos] - 30 + random.randint(-3, 3)
                add_note('Gadulka', 1, b['idx'] * BAR + pos * P, dur, lo, v)
                add_note('Gadulka', 1, b['idx'] * BAR + pos * P, dur, hi, v - 4)
    elif kol == 'E':
        for t, d, p, v in realize(flat(sb, 'second'), 'second', gap=24):
            add_note('Gadulka', 1, t, d, p, v - 8)
    else:
        if si == 0:
            sb = [b for b in sb if b['rep'] == 2]
        for t, d, p, v in realize(flat(sb), 'gadulka', gap=24):
            add_note('Gadulka', 1, t, d, p, v - 6)

# Gaida: melody + drone on A in B, D and the reprise
gaida_spans = [[b for b in bars if b['sec'] == 1], [b for b in bars if b['sec'] == 3],
               [b for b in bars if b['sec'] in (5, 6)]]
for sb in gaida_spans:
    t0, t1 = sb[0]['idx'] * BAR, (sb[-1]['idx'] + 1) * BAR
    add_note('Gaida', 2, t0, t1 - t0 - 10, 45, 74)          # ruchilo drone (A)
    for t, d, p, v in realize(flat(sb), 'gaida', gap=0):
        add_note('Gaida', 2, t, d, p, v - 12)

# Tambura: bass string on the two heavy beats, strummed chords on every beat of 2+2+2+3
for b in bars:
    t0 = b['idx'] * BAR
    soft = -12 if b['kol'] == 'C' else 0
    last = b['idx'] == NB - 1
    for g, pos in enumerate((0, 2, 4, 6)):
        tones, root, alt = CH[b['harm'][g]]
        v = {0: 104, 2: 80, 4: 84, 6: 98}[pos] + soft + b['dyn'] // 2 + random.randint(-3, 3)
        dur = int(P * (2.6 if (g == 3 and last) else 1.5 if g == 3 else 1.1))
        if pos in (0, 6):
            bass = root if (pos == 0 or b['harm'][g] != b['harm'][0]) else alt
            add_note('Tambura', 3, t0 + pos * P, int(P * (2.8 if pos == 6 else 1.8)), bass, v + 4)
        for i, tone in enumerate(tones):
            add_note('Tambura', 3, t0 + pos * P + 5 * i, dur, tone, v - 10 - 2 * i)
    if not last and b['kol'] != 'C':
        tones = CH[b['harm'][3]][0]
        for i, tone in enumerate(reversed(tones[1:])):          # light up-stroke on the last eighth
            add_note('Tambura', 3, t0 + 8 * P + 4 * i, int(P * 0.7), tone, 56 + random.randint(-3, 3))

# Tupan: DUM . tek . tek . DUM . tek  (heavy mallet on 1 and on the long beat, thin stick between)
DUM, TEK = 36, 37
for b in bars:
    t0 = b['idx'] * BAR
    last = b['idx'] == NB - 1
    soft = -14 if b['kol'] == 'C' else 0
    pat = [(0, DUM, 116), (2, TEK, 84), (4, TEK, 90), (6, DUM, 106)]
    if not last:
        pat.append((8, TEK, 66))
        if b['j'] == 3:                                   # little fill into the next phrase
            pat += [(7, TEK, 58), (5, TEK, 54)]
        elif b['j'] == 1 and b['kol'] != 'C':
            pat += [(7, TEK, 52)]
    for pos, note, v in pat:
        add_note('Tupan', 9, t0 + pos * P, 100, note, max(30, min(127, v + soft + b['dyn'] // 2 + random.randint(-3, 3))))

# ---------------------------------------------------------------- write the file
mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)
cond = mido.MidiTrack()
cond.append(mido.MetaMessage('track_name', name='Daichovo horo', time=0))
cond.append(mido.MetaMessage('time_signature', numerator=9, denominator=8, clocks_per_click=24,
                             notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
cond.append(mido.MetaMessage('key_signature', key='A', time=0))
cond.append(mido.MetaMessage('end_of_track', time=NB * BAR))
mid.tracks.append(cond)

SETUP = [  # name, channel, GM program (0-based), volume, pan
    ('Melody', 0, 73, 122, 64),     # Flute  -> kaval
    ('Gadulka', 1, 110, 92, 44),    # Fiddle -> gadulka
    ('Gaida', 2, 109, 66, 84),      # Bag pipe -> gaida
    ('Tambura', 3, 25, 88, 54),     # Acoustic Guitar (steel) -> tambura
    ('Tupan', 9, None, 108, 64),
]
for name, ch, prog, vol, pan in SETUP:
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if prog is not None:
        tr.append(mido.Message('program_change', channel=ch, program=prog, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=7, value=vol, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=10, value=pan, time=0))
    tr.append(mido.Message('control_change', channel=ch, control=91, value=36, time=0))
    last = 0
    for t, typ, kw in sorted(ev[name], key=lambda e: (e[0], ORD[e[1]])):
        tr.append(mido.Message(typ, time=t - last, **kw))
        last = t
    tr.append(mido.MetaMessage('end_of_track', time=max(0, NB * BAR - last)))
    mid.tracks.append(tr)
mid.save('out.mid')
print('bars', NB, 'seconds', round(mid.length, 2))
