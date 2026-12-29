"""Veselo gruzansko kolo -- an original Sumadija kolo ("u sest" type), 2/4, D major.

Form: A A B B C C A A, 8-bar strains (4+4), 64 bars at 140 BPM.
Writes out.mid in the current directory.
"""
import random
import mido

PPQ = 480
S = PPQ // 4          # one sixteenth
BAR = 8 * S           # 2/4 bar
BPM = 140
rng = random.Random(1389)

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
D_MAJOR = {2, 4, 6, 7, 9, 11, 1}
A_MAJOR = {9, 11, 1, 2, 4, 6, 8}


def pitch(name):
    acc, rest = 0, name[1:]
    while rest[0] in '#b':
        acc += 1 if rest[0] == '#' else -1
        rest = rest[1:]
    return 12 * (int(rest) + 1) + NOTE[name[0]] + acc


def upper(p, scale):
    return p + 1 if (p + 1) % 12 in scale else p + 2


# --------------------------------------------------------------------------
# Melody.  Token = Pitch:len[flags], len in sixteenths.
#   m  upper mordent (main-upper-main)      w  lower chromatic mordent
#   g  pre-beat grace from a semitone below G  pre-beat grace from above
#   t  trill                                 3  sixteenth-triplet turn
# --------------------------------------------------------------------------
A_BODY = [
    "A5:2m A5:1 B5:1 | A5:1 G5:1 F#5:1 G5:1",
    "A5:1 F#5:1 D5:1 F#5:1 | A5:2 D6:2g",
    "G5:2m G5:1 A5:1 | G5:1 F#5:1 E5:1 F#5:1",
    "G5:1 E5:1 C#5:1 E5:1 | G5:2 E5:2",
    "E5:1 G5:1 A5:1 C#6:1 | E6:2m C#6:2",
    "D6:1 C#6:1 B5:1 A5:1 | B5:1 A5:1 G5:1 E5:1",
    "F#5:1 G5:1 A5:1 F#5:1 | E5:1 F#5:1 G5:1 E5:1",
]
A_VAR = [   # repeat: denser ornaments, chromatic lower neighbours
    "A5:2m A5:1 B5:1 | A5:1 G#5:1 A5:1 F#5:1",
    "A5:1 F#5:1 D5:1 F#5:1 | A5:23 D6:2g",
    "G5:2m G5:1 A5:1 | G5:1 F#5:1 E5:1 F#5:1",
    "G5:1 E5:1 C#5:1 E5:1 | G5:23 E5:2",
    "E5:1 G5:1 A5:1 C#6:1 | E6:1 D6:1 E6:1 C#6:1",
    "D6:1 C#6:1 B5:1 A5:1 | B5:1 A5:1 G5:1 E5:1",
    "F#5:2w A5:1 F#5:1 | E5:1 F#5:1 G5:1 E5:1",
]
A_END_REP = "D5:2 D5:2 | D5:2 F#5:1 G5:1"
A_END_TO_B = "D5:2 D5:2 | E5:1 G#5:1 B5:1 D6:1"
A_END_FIN = "D5:2 D5:2 | D5:4"

B_BODY = [
    "C#6:1 B5:1 C#6:1 D6:1 | E6:2 E6:2",
    "F#6:1 E6:1 D6:1 C#6:1 | E6:2m C#6:2",
    "B5:1 A5:1 B5:1 C#6:1 | D6:2 D6:2",
    "E6:1 D6:1 C#6:1 B5:1 | D6:2m B5:2",
    "G#5:1 B5:1 E6:1 D6:1 | C#6:1 B5:1 A5:1 G#5:1",
    "F#5:1 G#5:1 A5:1 B5:1 | C#6:1 D6:1 B5:1 G#5:1",
    "A5:1 C#6:1 E6:1 C#6:1 | B5:1 D6:1 C#6:1 B5:1",
]
B_VAR = [
    "C#6:1 C6:1 C#6:1 D6:1 | E6:2 E6:2g",
    "F#6:1 E6:1 D6:1 C#6:1 | E6:23 C#6:2",
    "B5:1 A#5:1 B5:1 C#6:1 | D6:2 D6:2g",
    "E6:1 D6:1 C#6:1 B5:1 | D6:23 B5:2",
    "G#5:1 B5:1 E6:1 D6:1 | C#6:1 B5:1 A5:1 G#5:1",
    "F#5:1 G#5:1 A5:1 B5:1 | C#6:1 D6:1 B5:1 G#5:1",
    "A5:1 C#6:1 E6:1 C#6:1 | B5:1 D6:1 C#6:1 B5:1",
]
B_END_REP = "A5:2 A5:2 | A5:2 A5:1 B5:1"
B_END_TO_C = "A5:2 A5:2 | F#5:1 A5:1 C6:1 A5:1"

C_BODY = [
    "B5:2 D6:2g | B5:1 C#6:1 D6:1 B5:1",
    "G5:2 B5:2 | G5:1 A5:1 B5:1 G5:1",
    "F#5:2 A5:2g | F#5:1 G5:1 A5:1 F#5:1",
    "D5:1 E5:1 F#5:1 G5:1 | A5:4t",
    "C#6:1 B5:1 A5:1 G5:1 | A5:1 G5:1 F#5:1 E5:1",
    "G5:1 F#5:1 E5:1 D5:1 | E5:1 C#5:1 E5:1 G5:1",
    "F#5:1 A5:1 D6:1 A5:1 | G5:1 F#5:1 E5:1 C#5:1",
]
C_VAR = [
    "B5:2m D6:2 | B5:1 C#6:1 D6:1 B5:1",
    "G5:2m B5:2 | G5:1 A5:1 B5:1 G5:1",
    "F#5:2m A5:2 | F#5:1 G5:1 A5:1 F#5:1",
    "D5:1 E5:1 F#5:1 G5:1 | A5:4t",
    "C#6:2m A5:1 G5:1 | A5:1 G5:1 F#5:1 E5:1",
    "G5:1 F#5:1 E5:1 D5:1 | E5:1 C#5:1 E5:1 G5:1",
    "F#5:1 A5:1 D6:1 A5:1 | G5:1 F#5:1 E5:1 C#5:1",
]
C_END_REP = "D5:2 D5:2 | D5:2 F#5:1 A5:1"
C_END_TO_A = "D5:2 D5:2 | D5:2 F#5:1 G5:1"

# second voice (violin "sekund", mostly thirds below) for the C strain
C_SEK = [
    "G5:2 B5:2 | G5:1 A5:1 B5:1 G5:1",
    "D5:2 G5:2 | D5:1 F#5:1 G5:1 D5:1",
    "D5:2 F#5:2 | D5:1 E5:1 F#5:1 D5:1",
    "A4:1 C#5:1 D5:1 E5:1 | F#5:4",
    "A5:1 G5:1 F#5:1 E5:1 | F#5:1 E5:1 D5:1 C#5:1",
    "E5:1 D5:1 C#5:1 B4:1 | C#5:1 A4:1 C#5:1 E5:1",
    "D5:1 F#5:1 A5:1 F#5:1 | E5:1 D5:1 C#5:1 A4:1",
]
C_SEK_END_REP = "F#4:2 F#4:2 | F#4:2 D5:1 F#5:1"
C_SEK_END_TO_A = "F#4:2 F#4:2 | F#4:2 D5:1 E5:1"

# harmony: (beat 1, beat 2) per bar
A_CH = [('D', 'D'), ('D', 'D'), ('A7', 'A7'), ('A7', 'A7'),
        ('A7', 'A7'), ('G', 'A7'), ('D', 'A7'), ('D', 'D')]
B_CH = [('A', 'A'), ('A', 'A'), ('E7', 'E7'), ('E7', 'E7'),
        ('E7', 'E7'), ('E7', 'E7'), ('A', 'E7'), ('A', 'A')]
C_CH = [('G', 'G'), ('G', 'G'), ('D', 'D'), ('D', 'D'),
        ('A7', 'A7'), ('A7', 'A7'), ('D', 'A7'), ('D', 'D')]


def ch(base, last):
    return base[:7] + [last]


# contrabass root / fifth, accordion left-hand bass + chord button, guitar kontra
CHORDS = {
    'D':  dict(b=(38, 33), lb=(50, 45), lh=[62, 66], g=[62, 66, 69]),
    'A7': dict(b=(33, 40), lb=(45, 52), lh=[55, 61], g=[61, 64, 67]),
    'A':  dict(b=(45, 40), lb=(45, 52), lh=[61, 64], g=[61, 64, 69]),
    'E7': dict(b=(40, 47), lb=(52, 47), lh=[56, 62], g=[62, 64, 68]),
    'G':  dict(b=(43, 38), lb=(43, 50), lh=[59, 62], g=[62, 67, 71]),
    'D7': dict(b=(38, 42), lb=(50, 45), lh=[54, 60], g=[60, 66, 69]),
}

# (name, melody bars, chords, scale, bar-8 bass line, dynamics, orchestration)
SECTIONS = [
    dict(n='A1', mel=A_BODY + [A_END_REP], chords=ch(A_CH, ('D', 'A7')), scale=D_MAJOR,
         bass8=[(38, 4), (33, 2), (37, 2)], dyn=0.92, frula=None, violin=None),
    dict(n='A2', mel=A_VAR + [A_END_TO_B], chords=ch(A_CH, ('D', 'E7')), scale=D_MAJOR,
         bass8=[(38, 4), (40, 2), (44, 2)], dyn=1.00, frula=None, violin=0),
    dict(n='B1', mel=B_BODY + [B_END_REP], chords=ch(B_CH, ('A', 'E7')), scale=A_MAJOR,
         bass8=[(45, 4), (40, 2), (44, 2)], dyn=1.00, frula=0, violin=None),
    dict(n='B2', mel=B_VAR + [B_END_TO_C], chords=ch(B_CH, ('A', 'D7')), scale=A_MAJOR,
         bass8=[(45, 4), (38, 2), (42, 2)], dyn=1.05, frula=0, violin=-12),
    dict(n='C1', mel=C_BODY + [C_END_REP], chords=ch(C_CH, ('D', 'D')), scale=D_MAJOR,
         bass8=[(38, 4), (38, 2), (42, 2)], dyn=0.86, frula=None,
         violin=C_SEK + [C_SEK_END_REP]),
    dict(n='C2', mel=C_VAR + [C_END_TO_A], chords=ch(C_CH, ('D', 'A7')), scale=D_MAJOR,
         bass8=[(38, 4), (33, 2), (37, 2)], dyn=0.94, frula=12,
         violin=C_SEK + [C_SEK_END_TO_A]),
    dict(n='A3', mel=A_BODY + [A_END_REP], chords=ch(A_CH, ('D', 'A7')), scale=D_MAJOR,
         bass8=[(38, 4), (33, 2), (37, 2)], dyn=1.02, frula=12, violin=0),
    dict(n='A4', mel=A_VAR + [A_END_FIN], chords=ch(A_CH, ('D', 'D')), scale=D_MAJOR,
         bass8=None, dyn=1.08, frula=12, violin=0, final=True),
]

POS_VEL = {0: 110, 4: 101, 2: 91, 6: 91}


def clampv(v):
    return max(1, min(127, int(round(v))))


def render_line(bars, scale, t0, transpose=0, dyn=1.0, drop='', vel_off=0, legato=0.88):
    """Return monophonic list of [start, end, pitch, velocity]."""
    out = []
    for bi, bar in enumerate(bars):
        toks = bar.replace('|', ' ').split()
        pos = 0
        assert sum(int(t.split(':')[1][0]) for t in toks) == 8, bar
        for tok in toks:
            name, rest = tok.split(':')
            d, flags = int(rest[0]), ''.join(f for f in rest[1:] if f not in drop)
            start = t0 + bi * BAR + pos * S
            p = pitch(name) + transpose
            v = (POS_VEL.get(pos, 84) + vel_off) * dyn + rng.randint(-3, 3)
            total = d * S
            sound = int(total * (legato if d == 1 else 0.80 if d == 2 else 0.86))
            up = upper(p - transpose, scale) + transpose

            if ('g' in flags or 'G' in flags) and out:
                gp = p - 1 if 'g' in flags else up
                gs = start - 50
                if out[-1][1] > gs - 6:
                    out[-1][1] = gs - 6
                out.append([gs, start - 2, gp, clampv(v - 16)])

            if 'm' in flags or 'w' in flags:
                aux = up if 'm' in flags else p - 1
                out.append([start, start + 56, p, clampv(v)])
                out.append([start + 60, start + 116, aux, clampv(v - 12)])
                out.append([start + 120, start + max(sound, 170), p, clampv(v - 6)])
            elif '3' in flags:
                third = total // 3
                out.append([start, start + third - 6, p, clampv(v)])
                out.append([start + third, start + 2 * third - 6, up, clampv(v - 10)])
                out.append([start + 2 * third, start + total - 30, p, clampv(v - 5)])
            elif 't' in flags:
                for k in range(4):
                    out.append([start + 60 * k, start + 60 * k + 56,
                                p if k % 2 == 0 else up, clampv(v - (10 if k % 2 else 0))])
                out.append([start + 240, start + sound, p, clampv(v - 6)])
            else:
                out.append([start, start + sound, p, clampv(v)])
            pos += d
    return out


def accompaniment(sec, t0):
    bass, lh, gtr = [], [], []
    dyn = sec['dyn']
    for bi, (c1, c2) in enumerate(sec['chords']):
        bt = t0 + bi * BAR
        if sec.get('final') and bi == 7:      # tutti stamp: tam - tam - TAM
            c = CHORDS['D']
            for pos, bp, dur, acc in ((0, 38, 200, 0), (2, 33, 200, -6), (4, 38, 430, 10)):
                t = bt + pos * S
                bass.append([t, t + dur, bp, clampv((100 + acc) * dyn)])
                lh.append([t, t + dur, bp + 12, clampv((84 + acc) * dyn)])
                for p in c['lh']:
                    lh.append([t, t + dur, p, clampv((72 + acc) * dyn)])
                for k, p in enumerate([50] + c['g'] + [74]):
                    gtr.append([t + 4 * k, t + dur, p, clampv((80 + acc) * dyn)])
            continue
        # contrabass: root on 1, fifth on 2 (or the two roots); bar 8 walks into next strain
        if bi == 7 and sec['bass8']:
            pos = 0
            for bp, d in sec['bass8']:
                t = bt + pos * S
                v = 112 if pos == 0 else 98 if pos == 4 else 86
                bass.append([t, t + int(d * S * 0.8), bp, clampv(v * dyn + rng.randint(-3, 3))])
                pos += d
        else:
            notes = [CHORDS[c1]['b'][0], CHORDS[c1]['b'][1] if c1 == c2 else CHORDS[c2]['b'][0]]
            for beat, bp in enumerate(notes):
                t = bt + beat * 4 * S
                v = 112 if beat == 0 else 98
                bass.append([t, t + 380, bp, clampv(v * dyn + rng.randint(-3, 3))])
        # accordion left hand and guitar: bass note on the beat, light "kontra" chord off the beat
        for beat, c in enumerate((c1, c2)):
            t = bt + beat * 4 * S
            cd = CHORDS[c]
            lb = cd['lb'][0] if (beat == 0 or c1 != c2) else cd['lb'][1]
            lh.append([t, t + 190, lb, clampv((92 if beat == 0 else 82) * dyn + rng.randint(-3, 3))])
            gtr.append([t, t + 200, lb, clampv((86 if beat == 0 else 76) * dyn + rng.randint(-3, 3))])
            to = t + 2 * S
            for p in cd['lh']:
                lh.append([to, to + 150, p, clampv(52 * dyn + rng.randint(-3, 3))])
            for k, p in enumerate(cd['g']):
                gtr.append([to + 4 * k, to + 165, p, clampv(60 * dyn + rng.randint(-3, 3))])
    return bass, lh, gtr


melody, frula, violin, bass, lh, gtr = [], [], [], [], [], []
for si, sec in enumerate(SECTIONS):
    t0 = si * 8 * BAR
    melody += render_line(sec['mel'], sec['scale'], t0, dyn=sec['dyn'])
    if sec['frula'] is not None:
        frula += render_line(sec['mel'], sec['scale'], t0, transpose=sec['frula'],
                             dyn=sec['dyn'], drop='g3', vel_off=-10, legato=0.80)
    if isinstance(sec['violin'], list):
        violin += render_line(sec['violin'], sec['scale'], t0, dyn=sec['dyn'],
                              vel_off=-12, legato=0.94)
    elif sec['violin'] is not None:
        violin += render_line(sec['mel'], sec['scale'], t0, transpose=sec['violin'],
                              dyn=sec['dyn'], drop='gw3', vel_off=-14, legato=0.94)
    b, l, g = accompaniment(sec, t0)
    bass += b
    lh += l
    gtr += g

TOTAL = len(SECTIONS) * 8 * BAR


def make_track(name, channel, program, notes, volume, pan):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=7, value=volume, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=10, value=pan, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=91, value=36, time=0))
    ev = []
    for s, e, p, v in notes:
        assert e > s >= 0, (name, s, e)
        ev.append((s, 1, p, v))
        ev.append((e, 0, p, 0))
    ev.sort(key=lambda x: (x[0], x[1]))
    now = 0
    for t, on, p, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=channel,
                               note=p, velocity=v, time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=TOTAL - now))
    return tr


mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('time_signature', numerator=2, denominator=4,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage('key_signature', key='D', time=0))
meta.append(mido.MetaMessage('track_name', name='Veselo gruzansko kolo', time=0))
meta.append(mido.MetaMessage('end_of_track', time=TOTAL))
mid.tracks.append(meta)
mid.tracks.append(make_track('Melody', 0, 21, melody, 118, 64))          # accordion (harmonika)
mid.tracks.append(make_track('Frula', 1, 74, frula, 88, 82))             # recorder = frula
mid.tracks.append(make_track('Violina', 2, 40, violin, 86, 46))          # violin
mid.tracks.append(make_track('Harmonika bas', 3, 21, lh, 78, 60))        # accordion left hand
mid.tracks.append(make_track('Gitara kontra', 4, 25, gtr, 82, 92))       # steel guitar
mid.tracks.append(make_track('Kontrabas', 5, 32, bass, 108, 64))         # plucked double bass
mid.save('out.mid')
print('wrote out.mid', TOTAL / PPQ / BPM * 60, 'sec', TOTAL // BAR, 'bars')
