"""Original Sumadija-style kolo in 2/4, D major -> out.mid"""
import random
import mido

random.seed(7)
PPQ = 480
S = PPQ // 4            # one sixteenth
BAR = 8 * S             # 2/4 bar
BPM = 144

PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SCALE = {'D': {2, 4, 6, 7, 9, 11, 1}, 'A': {9, 11, 1, 2, 4, 6, 8}}
CHORD = {  # pitch classes, bass root, bass fifth, guitar voicing
    'D':  ({2, 6, 9},     38, 33, [57, 62, 66]),
    'A7': ({9, 1, 4, 7},  33, 40, [55, 61, 64]),
    'G':  ({7, 11, 2},    43, 38, [55, 59, 62]),
    'A':  ({9, 1, 4},     33, 40, [57, 61, 64]),
    'E7': ({4, 8, 11, 2}, 40, 35, [56, 62, 64]),
}


def pitch(name):
    pc = PC[name[0]]
    rest = name[1:]
    if rest[0] == '#':
        pc += 1
        rest = rest[1:]
    return 12 * (int(rest) + 1) + pc


def step(p, key, n):
    """Move n diatonic steps inside the scale of `key`."""
    d = 1 if n > 0 else -1
    for _ in range(abs(n)):
        p += d
        while p % 12 not in SCALE[key]:
            p += d
    return p


def third_below(p, key, chord):
    tones = CHORD[chord][0]
    t3 = step(p, key, -2)
    if p % 12 in tones and t3 % 12 not in tones:
        for n in (-3, -5):
            q = step(p, key, n)
            if q % 12 in tones:
                return q
    return t3


# token: NAME[:len in 16ths][flags]
#   m mordent, n mordent on the varied repeat, t trill, h grace from above on the repeat
PART_A = dict(key='D', bars=[
    ("F#5:2m A5 A5 B5 A5 G5 A5",        "D D"),
    ("F#5 G5 A5 F#5 D5:2n F#5:2",       "D D"),
    ("E5:2m G5 G5 A5 G5 F#5 G5",        "A7 A7"),
    ("E5 F#5 G5 E5 C#5:2n E5:2",        "A7 A7"),
    ("F#5:2m A5 A5 B5 A5 G5 A5",        "D D"),
    ("B5:2m D6 B5 A5 B5 A5 G5",         "G G"),
    ("F#5 G5 A5 F#5 E5 F#5 G5 E5",      "D A7"),
    ("D5:2 D5:2h D5:4",                 "D D"),
])
PART_B = dict(key='D', bars=[
    ("D6:2m D6:2h E6 D6 C#6 D6",        "D D"),
    ("F#6 E6 D6 C#6 D6:2n A5:2",        "D D"),
    ("C#6:2m C#6:2h D6 C#6 B5 C#6",     "A7 A7"),
    ("E6 D6 C#6 B5 C#6:2n A5:2",        "A7 A7"),
    ("G5 B5 D6 B5 G5 B5 D6 B5",         "G G"),
    ("F#5 A5 D6 A5 F#5 A5 D6 A5",       "D D"),
    ("E5 G5 C#6 B5 A5 G5 F#5 E5",       "A7 A7"),
    ("D5:2 D5:2h D5:4",                 "D D"),
])
PART_C = dict(key='A', bars=[
    ("E6:4t C#6 D6 E6 C#6",             "A A"),
    ("D6:4t B5 C#6 D6 B5",              "E7 E7"),
    ("G#5 A5 B5 G#5 E5:2m G#5:2",       "E7 E7"),
    ("A5 G#5 A5 B5 C#6:2m A5:2",        "A A"),
    ("E6:4t C#6 D6 E6 C#6",             "A A"),
    ("D6:4t B5 C#6 D6 B5",              "E7 E7"),
    ("G#5 A5 B5 C#6 D6 C#6 B5 G#5",     "E7 E7"),
    ("A5:2 A5:2h A5:4",                 "A A"),
])
C_BACK = ("A5:2m C#6:2 A5:2 G5:2", "A A7")   # second ending, turns back to D

# (part, varied repeat?, frula transposition or None, violin: None/'uni'/'3rd')
FORM = [
    (PART_A, 0, None, None),
    (PART_A, 1, 12,   None),
    (PART_B, 0, None, '3rd'),
    (PART_B, 1, 0,    '3rd'),
    (PART_C, 0, 0,    None),
    (PART_C, 1, 0,    '3rd'),
    (PART_A, 0, None, 'uni'),
    (PART_A, 1, 12,   '3rd'),
    (PART_B, 0, 0,    '3rd'),
    (PART_B, 1, 0,    '3rd'),
]

VEL = {0: 110, 4: 102, 2: 92, 6: 92}


def parse(bar):
    out = []
    for tok in bar.split():
        flags = ''
        while tok[-1] in 'mnth':
            flags = tok[-1] + flags
            tok = tok[:-1]
        name, _, ln = tok.partition(':')
        out.append((pitch(name), int(ln or 1), flags))
    assert sum(n for _, n, _ in out) == 8, bar
    return out


def render(tokens, t0, key, chords, active, shift=0, dv=0, harm=False):
    """One bar of a melodic voice -> list of (start, end, pitch, velocity)."""
    notes, t = [], t0
    for p, ln, flags in tokens:
        pos = (t - t0) // S
        chord = chords[0] if pos < 4 else chords[1]
        if harm:
            p = third_below(p, key, chord)
        up = step(p, key, 1) + shift
        q = p + shift
        v = VEL.get(pos, 84) + dv + random.randint(-3, 3)
        dur = ln * S
        gate = {1: 106, 2: 190, 4: 410}[ln]
        fl = set(flags) & active
        if 'h' in fl:
            notes.append((t - 44, t - 6, up, v - 16))
        if 't' in fl and ln >= 4:
            for i in range(6):
                notes.append((t + i * 60, t + i * 60 + 56,
                              up if i % 2 else q, v - (10 if i % 2 else 0) - 2 * i))
            notes.append((t + 360, t + dur - 14, q, v - 10))
        elif fl & {'m', 'n'} and ln >= 2:
            notes.append((t, t + 56, q, v))
            notes.append((t + 60, t + 116, up, v - 12))
            notes.append((t + 120, t + dur - 14, q, v - 6))
        else:
            notes.append((t, t + gate, q, v))
        t += dur
    return notes


def mono(notes):
    notes.sort()
    out = []
    for i, (s, e, p, v) in enumerate(notes):
        if i + 1 < len(notes):
            e = min(e, notes[i + 1][0] - 4)
        out.append((s, max(e, s + 20), p, max(1, min(127, v))))
    return out


melody, frula, violin, guitar, bass = [], [], [], [], []
t = 0
n_sections = len(FORM)
for si, (part, rep, fr, vn) in enumerate(FORM):
    for bi, (bar, ch) in enumerate(part['bars']):
        key = part['key']
        last_bar = bi == 7
        if part is PART_C and rep and last_bar:
            bar, ch = C_BACK
        chords = ch.split()
        final = last_bar and si == n_sections - 1
        toks = parse(bar)
        # the turn-back bar already uses G natural: read it in D
        k = 'D' if (bar, ch) == C_BACK else key

        melody += render(toks, t, k, chords, set('mt') | (set('nh') if rep else set()))
        if fr is not None:
            frula += render(toks, t, k, chords, set('mnth'), shift=fr, dv=-16)
        if vn:
            violin += render(toks, t, k, chords, set('t') if vn == 'uni' else set(),
                             dv=-20, harm=(vn == '3rd'))

        # bass on the beats, guitar "kontra" on the off-beats
        (_, r1, f1, g1), (_, r2, _, g2) = CHORD[chords[0]], CHORD[chords[1]]
        if (bar, ch) == C_BACK:
            for o, p, ln in ((0, 33, 400), (480, 43, 200), (720, 40, 200)):
                bass.append((t + o, t + o + ln, p, 100 if o == 0 else 90))
        elif last_bar:
            for o, p, ln in ((0, r1, 200), (240, f1, 200), (480, r1, 420)):
                bass.append((t + o, t + o + ln, p, 104 if o != 240 else 88))
        elif chords[0] == chords[1]:
            bass.append((t, t + 300, r1, 112 + random.randint(-3, 3)))
            bass.append((t + 480, t + 780, f1, 98 + random.randint(-3, 3)))
        else:
            bass.append((t, t + 300, r1, 104))
            bass.append((t + 480, t + 780, r2, 96))
        if final:
            hits = ((240, g1, 110, 54), (480, g2, 420, 84))
        else:
            hits = ((240, g1, 120, 54), (720, g2, 120, 50))
        gb = [(0, r1 + 12, 84)] if final else [(0, r1 + 12, 84), (480, (f1 if chords[0] == chords[1] else r2) + 12, 74)]
        for o, p, v in gb:
            guitar.append((t + o, t + o + 200, p, v + random.randint(-3, 3)))
        for o, voicing, ln, v in hits:
            for p in voicing:
                guitar.append((t + o, t + o + ln, p, v + random.randint(-3, 3)))
        t += BAR

TOTAL = t
melody, frula, violin = mono(melody), mono(frula), mono(violin)


def track(name, channel, program, notes):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    ev = []
    for s, e, p, v in notes:
        ev.append((s, 1, p, v))
        ev.append((e, 0, p, 0))
    ev.sort()
    now = 0
    for tick, on, p, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=channel,
                               note=p, velocity=v, time=tick - now))
        now = tick
    tr.append(mido.MetaMessage('end_of_track', time=TOTAL - now))
    return tr


mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('track_name', name='Kolo', time=0))
meta.append(mido.MetaMessage('time_signature', numerator=2, denominator=4,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage('key_signature', key='D', time=0))
meta.append(mido.MetaMessage('end_of_track', time=TOTAL))
mid.tracks.append(meta)
mid.tracks.append(track('Melody', 0, 21, melody))      # accordion (harmonika)
mid.tracks.append(track('Frula', 1, 73, frula))        # flute standing in for frula
mid.tracks.append(track('Violina', 2, 40, violin))     # violin
mid.tracks.append(track('Gitara', 3, 25, guitar))      # steel guitar, off-beat chords
mid.tracks.append(track('Bas', 4, 32, bass))           # plucked double bass
mid.save('out.mid')
print('bars', TOTAL // BAR, 'seconds', round(TOTAL / PPQ * 60 / BPM, 2))
