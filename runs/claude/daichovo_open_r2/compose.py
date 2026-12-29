#!/usr/bin/env python
"""Original daichovo horo (9/8 = 2+2+2+3) in A major for a Bulgarian bitov ensemble."""
import re
import random
import mido

random.seed(9)
TPB = 480
E8 = TPB // 2            # one eighth = one metric pulse
BAR = 9 * E8
BPM = 248                # quarter-note bpm -> 496 eighths per minute
BEATS = (0, 2, 4, 6)     # 2+2+2+3

PITCH = {'E': 64, 'F': 66, 'G': 68, 'A': 69, 'B': 71, 'c': 73, 'd': 74,
         'e': 76, 'f': 78, 'g': 80, 'a': 81, 'b': 83}
SCALE = sorted({p + 12 * k for p in (69, 71, 73, 74, 76, 78, 80) for k in (-2, -1, 0, 1, 2)})


def up(p, n=1):
    return SCALE[SCALE.index(p) + n]


# ~ = upper mordent on the beat, ^ = grace note before the beat, t = trill
MELODY = """
e2~ e2^ f e d c B | c2~ c2^ d c B A G | A^ B c d e^ f e d c | B c B G A2~ A^ c d |
e2~ c e f e d c B | c2~ A c d^ c B A G | A2~ c d e^ f e d c | B c B G A2~ A3^ |

a2~ g f e~ f e d c | d f e d c~ d c B A | B^ d c B A2~ c d e | f~ e d c B c d2~ e |
a2~ g f e f e d~ c | d^ f e d c d c~ B A | B d c B A2~ c d e | f~ e d c B2~ A3~ |

A2^~ c2~ c^ B A2~ B | c2~ e2~ e^ d c2~ d | e2~ d c B~ c d c B | c B A B c d e3t |
B2~ d2~ d^ c B2~ c | d2 f2~ f^ e d2~ e | f~ e d c B~ c d c B | A c B G A2~ A3^ |
A^ B c2~ c^ B A2~ B | c d e2~ e^ d c2~ d | e2~ d c B~ c d c B | c B A B c d e3~ |
B^ c d2~ d^ c B2 c | d e f2~ f^ e d2~ e | f~ e d c B~ c d c B | A c B G A2~ A3^ |

A^ c B d c e d f e | f~ d e c d B c2~ A | A^ c B d c e d f e | d B c A B G A3~ |
A^ c B d c^ e d f e | f~ d e c d B c2~ A | A^ c B d c e d f e | d B c A B G A3~ |

e2~ a2~ a^ g f g a | g2~ f2~ f^ e d e f | e2~ d2~ d^ c B c d | c e d B A2~ c d e |
e2^ a2~ a^ g f g a | g2~ f g f e d e f | e2~ d e d c B~ c d | c e d B A2~ A3^ |

e2~ e2^ f e d c B | c2~ c2^ d c B A G | A^ B c d e^ f e d c | B c B G A2~ A^ c d |
e2~ c e f e d~ c B | c2~ A c d^ c B A G | A2~ c d e^ f e d c | B c B G A2~ A3^
"""

K1 = ["A A A E", "A A A E", "A A D A", "E E A A"]
K2a = ["A A A A", "D D A A", "E E A A", "D D E E"]
K2b = ["A A A A", "D D A A", "E E A A", "D D E A"]
K3 = ["A A A A", "A A A A", "A A E E", "A A A E",
      "Bm Bm Bm Bm", "D D D D", "D D E E", "A E A A"]
K4 = ["A A A D", "D A E A", "A A A D", "E A E A"]
K5 = ["A A A D", "E D D D", "A E E E", "A E A A"]
CHORDS = [c.split() for c in K1 * 2 + K2a + K2b + K3 * 2 + K4 * 2 + K5 * 2 + K1 * 2]

# (first bar, last bar+1, name, dynamics, kaval transposition or None, gaida on?)
SECTIONS = [
    (0, 8, 'K1', 1.00, None, True),
    (8, 16, 'K2', 0.96, 0, False),
    (16, 24, 'K3a', 0.88, None, False),
    (24, 32, 'K3b', 0.97, 0, True),
    (32, 40, 'K4', 0.96, None, True),
    (40, 48, 'K5', 1.03, 0, False),
    (48, 56, 'K1r', 1.06, 12, True),
]
CADENCE_BARS = {7, 15, 23, 31, 39, 47, 55}   # bars that close a kolyano


def section_of(bar):
    for s in SECTIONS:
        if s[0] <= bar < s[1]:
            return s
    raise ValueError(bar)


def parse(text):
    bars = [b.split() for b in text.replace('\n', ' ').split('|') if b.strip()]
    notes = []
    for bi, bar in enumerate(bars):
        pos = 0
        for tok in bar:
            m = re.fullmatch(r'([A-Ga-g])(\d?)([~^t]*)', tok)
            assert m, tok
            notes.append(dict(bar=bi, pos=pos, dur=int(m.group(2) or 1),
                              pitch=PITCH[m.group(1)], orn=m.group(3)))
            pos += notes[-1]['dur']
        assert pos == 9, (bi + 1, bar, pos)
    return notes, len(bars)


def clamp(v):
    return max(1, min(127, int(round(v))))


def render_line(notes, style, base_vel, bars=None, transpose=0):
    """Turn the note list into [start, end, pitch, vel] events with ornaments."""
    ev = []
    for i, n in enumerate(notes):
        if bars is not None and not bars(n['bar']):
            continue
        dyn = section_of(n['bar'])[3]
        start = n['bar'] * BAR + n['pos'] * E8
        length = n['dur'] * E8
        p = n['pitch'] + transpose
        prev = notes[i - 1] if i else None
        nxt = notes[i + 1] if i + 1 < len(notes) else None
        accent = {0: 12, 2: 2, 4: 4, 6: 8}.get(n['pos'], -8)
        vel = clamp((base_vel + accent + random.randint(-3, 3)) * dyn)

        last_of_kolyano = n['bar'] in CADENCE_BARS and n['pos'] + n['dur'] == 9
        if last_of_kolyano:
            gap = 150
        elif nxt and nxt['pitch'] == n['pitch']:
            gap = 0 if style == 'gaida' else 40
        else:
            gap = 0 if style == 'gaida' else (8 if style == 'gadulka' else 14)
        end = start + length - gap

        orn = n['orn']
        repeated = prev is not None and prev['pitch'] == n['pitch']
        if style == 'kaval':      # lighter ornamentation -> heterophony with the lead
            orn = ''.join(c for c in orn if c == 't' or (c == '~' and n['dur'] >= 2 and n['pos'] in (0, 6)))
        elif style == 'gaida':    # mordents on long notes, finger "cuts" on repeated notes
            orn = ''.join(c for c in orn if c == 't' or (c == '~' and n['dur'] >= 2 and n['pitch'] < 78)
                          or (c == '^' and repeated))
            if repeated and '^' not in orn:
                orn += '^'

        if '^' in orn and start > 0 and ev:
            g = up(n['pitch'])
            if prev is not None and prev['pitch'] == g:
                g = up(n['pitch'], 2)
            if style == 'gaida' and g > 78:          # top of the chanter: tap from below instead
                g = up(n['pitch'], -1)
            gl = 54
            gs = start - gl
            if ev[-1][1] > gs:
                ev[-1][1] = gs
            ev.append([gs, start, g + transpose, clamp(vel - 16)])

        if 't' in orn:
            step, t = 84, start
            for k in range(4):
                ev.append([t, t + step, p if k % 2 == 0 else up(n['pitch']) + transpose,
                           clamp(vel - (0 if k == 0 else 10))])
                t += step
            ev.append([t, end, p, clamp(vel - 6)])
        elif '~' in orn:
            ml = 72 if n['dur'] >= 2 else 58
            ev.append([start, start + ml, p, vel])
            ev.append([start + ml, start + 2 * ml, up(n['pitch']) + transpose, clamp(vel - 12)])
            ev.append([start + 2 * ml, end, p, clamp(vel - 5)])
        else:
            ev.append([start, end, p, vel])
    return ev


def make_track(name, channel, program, events, volume, pan, reverb=48):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if channel != 9:
        tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=7, value=volume, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=10, value=pan, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=91, value=reverb, time=0))
    msgs = []
    for s, e, p, v in events:
        assert e > s >= 0, (name, s, e, p)
        msgs.append((s, 1, mido.Message('note_on', channel=channel, note=p, velocity=v)))
        msgs.append((e, 0, mido.Message('note_off', channel=channel, note=p, velocity=0)))
    msgs.sort(key=lambda x: (x[0], x[1]))
    t = 0
    for tick, _, msg in msgs:
        tr.append(msg.copy(time=tick - t))
        t = tick
    tr.append(mido.MetaMessage('end_of_track', time=0))
    return tr


notes, NBARS = parse(MELODY)
assert NBARS == len(CHORDS) == 56, (NBARS, len(CHORDS))

# ---- lead + doubling voices -------------------------------------------------
melody = render_line(notes, 'gadulka', 98)

kaval = []
for a, b, _, _, tr_, _ in SECTIONS:
    if tr_ is not None:
        kaval += render_line(notes, 'kaval', 84, bars=lambda x, a=a, b=b: a <= x < b, transpose=tr_)

gaida = []
for a, b, _, dyn, _, on in SECTIONS:
    if on:
        gaida += render_line(notes, 'gaida', 76, bars=lambda x, a=a, b=b: a <= x < b)
# drone (ruchilo) on A, held through every stretch where the gaida plays
for a, b in ((0, 8), (24, 40), (48, 56)):
    gaida.append([a * BAR, b * BAR - 60, 57, 60])

# ---- tambura (strummed chords on every beat) -------------------------------
VOICING = {'A': [57, 61, 64, 69], 'D': [57, 62, 66, 69], 'E': [56, 59, 64, 68], 'Bm': [59, 62, 66, 71]}
tambura = []
for bar, chords in enumerate(CHORDS):
    dyn = section_of(bar)[3]
    t0 = bar * BAR
    final = bar == NBARS - 1
    plan = [(0, chords[0], 90, 300, 'down'), (2, chords[1], 66, 250, 'down'),
            (4, chords[2], 72, 250, 'down'), (6, chords[3], 84, 400, 'down'),
            (8, chords[3], 54, 170, 'up')]
    if final:
        plan = [(0, chords[0], 90, 300, 'down'), (2, chords[1], 68, 250, 'down'),
                (4, chords[2], 92, 380, 'down'), (6, chords[3], 100, 700, 'down')]
    for pos, ch, vel, dur, direction in plan:
        v = VOICING[ch]
        order = v if direction == 'down' else list(reversed(v[1:]))
        for k, p in enumerate(order):
            s = t0 + pos * E8 + k * 7
            tambura.append([s, t0 + pos * E8 + dur, p, clamp((vel - 2 * k + random.randint(-3, 3)) * dyn)])

# ---- bass -------------------------------------------------------------------
ROOT = {'A': 45, 'D': 38, 'E': 40, 'Bm': 47}
FIFTH = {'A': 40, 'D': 45, 'E': 47, 'Bm': 42}
bass = []
for bar, ch in enumerate(CHORDS):
    dyn = section_of(bar)[3]
    t0 = bar * BAR
    hits = [(0, ROOT[ch[0]], 102)]
    if ch[1] != ch[0]:
        hits.append((2, ROOT[ch[1]], 84))
    if ch[2] != ch[1]:
        hits.append((4, ROOT[ch[2]], 88))
    moved = ch[3] != ch[2] or len(hits) > 1
    hits.append((6, ROOT[ch[3]] if moved else FIFTH[ch[3]], 94))
    for k, (pos, p, vel) in enumerate(hits):
        nxt_pos = hits[k + 1][0] if k + 1 < len(hits) else 9
        dur = (nxt_pos - pos) * E8 - 30
        if bar == NBARS - 1 and pos == 6:
            dur = 700
        bass.append([t0 + pos * E8, t0 + pos * E8 + dur, p, clamp((vel + random.randint(-3, 3)) * dyn)])

# ---- tupan (channel 10): heavy beater = 36 (+41), thin switch = 37 ----------
DUM, BOOM, TEK = 36, 41, 37
PAT_MAIN = [(0, 'D', 118), (2, 't', 72), (4, 't', 80), (6, 'D', 104), (8, 't', 62)]
PAT_ALT = [(0, 'D', 118), (2, 't', 74), (4, 'D', 84), (6, 'D', 106), (8, 't', 62)]
PAT_FILL = [(0, 'D', 118), (2, 't', 74), (4, 't', 82), (6, 'D', 108), (7, 't', 56), (8, 't', 70)]
PAT_CAD = [(0, 'D', 118), (2, 't', 76), (4, 'D', 98), (6, 'D', 114)]
tupan = []
for bar in range(NBARS):
    name, dyn = section_of(bar)[2], section_of(bar)[3]
    if bar in CADENCE_BARS:
        pat = PAT_CAD
    else:
        pat = (PAT_MAIN, PAT_ALT, PAT_MAIN, PAT_FILL)[bar % 4]
    if name == 'K3a' and bar not in CADENCE_BARS:
        pat = [h for h in PAT_MAIN if h[0] != 8]
    for pos, kind, vel in pat:
        s = bar * BAR + pos * E8
        v = clamp((vel + random.randint(-4, 4)) * dyn)
        if kind == 'D':
            tupan.append([s, s + 200, DUM, v])
            tupan.append([s, s + 200, BOOM, clamp(v * 0.62)])
        else:
            tupan.append([s, s + 100, TEK, v])

# ---- file -------------------------------------------------------------------
mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('time_signature', numerator=9, denominator=8,
                             clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage('key_signature', key='A', time=0))
meta.append(mido.MetaMessage('track_name', name='Daichovo horo', time=0))
meta.append(mido.MetaMessage('end_of_track', time=NBARS * BAR))
mid.tracks.append(meta)
mid.tracks.append(make_track('Melody', 0, 110, melody, 118, 64))          # gadulka -> Fiddle
mid.tracks.append(make_track('Kaval', 1, 73, kaval, 90, 46))              # kaval -> Flute
mid.tracks.append(make_track('Gaida', 2, 109, gaida, 74, 84))             # gaida -> Bagpipe
mid.tracks.append(make_track('Tambura', 3, 25, tambura, 86, 34))          # tambura -> steel guitar
mid.tracks.append(make_track('Bass', 4, 32, bass, 104, 64, reverb=20))    # double bass
mid.tracks.append(make_track('Tupan', 9, 0, tupan, 108, 64, reverb=30))   # tupan
mid.save('out.mid')
print('bars', NBARS, 'seconds', round(mid.length, 2))
