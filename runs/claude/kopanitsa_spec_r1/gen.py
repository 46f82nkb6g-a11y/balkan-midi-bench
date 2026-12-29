"""Original kopanitsa (gankino horo) in 11/16 (2+2+3+2+2), A aeolian, q = 140."""
import re
import mido

TPB = 480
S = TPB // 4            # one sixteenth = 120 ticks
BAR = 11 * S
GROUPS = [0, 2, 4, 7, 9]
BPM = 140

PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SCALE = {9, 11, 0, 2, 4, 5, 7}          # A B C D E F G


def pitch(name):
    return 12 * (int(name[1]) + 1) + PC[name[0]]


def neighbour(p, step):
    p += step
    while p % 12 not in SCALE:
        p += step
    return p


# ---------------------------------------------------------------- melody
# token: [^ upper grace | _ lower grace] NOTE [:len in 16ths] [~ mordent | ~~ short trill]
A = [
    "A4 B4 | C5 D5 | E5:2~ D5 | E5:2 | ^E5:2",
    "F5 E5 | D5 E5 | F5:2~ E5 | D5:2 | ^E5:2",
    "^D5 E5 | D5 C5 | B4:2~ C5 | ^D5:2 | C5:2",
    "B4 C5 | B4 A4 | G4:2~ A4 | B4:2 | ^B4:2",
    "A4 B4 | C5 D5 | E5:2~ D5 | E5:2 | ^E5:2",
    "F5 E5 | D5 E5 | F5:2~ E5 | D5:2 | ^E5:2",
    "^D5 E5 | D5 C5 | B4 C5 D5 | C5:2~ | B4:2",
    "A4 G4 | A4 B4 | A4:3~~ | A4:2 | _A4:2",
]
B = [
    "E5:2 | A5:2~ | ^A5:2 G5 | F5 G5 | A5:2~",
    "G5 A5 | G5 F5 | E5:2~ F5 | G5:2 | ^E5:2",
    "F5 G5 | F5 E5 | D5:2~ E5 | F5:2 | ^D5:2",
    "E5 F5 | E5 D5 | C5:2~ B4 | C5:2 | ^C5:2",
    "E5:2 | A5:2~ | ^A5:2 G5 | F5 G5 | A5:2~",
    "G5 A5 | G5 F5 | E5:2~ F5 | G5:2 | ^E5:2",
    "F5 G5 | F5 E5 | D5 E5 F5 | E5:2~ | D5:2",
    "C5 B4 | A4 B4 | C5:2~ B4 | _A4:4",
]
C = [
    "E5 F5 | E5 D5 | E5 F5 G5 | A5:2~ | ^A5:2",
    "A5 G5 | F5 G5 | A5 G5 F5 | E5:2~ | ^E5:2",
    "F5 E5 | D5 E5 | F5 E5 D5 | C5:2~ | ^C5:2",
    "D5 C5 | B4 C5 | D5 C5 B4 | C5 D5 | E5:2~",
    "E5 F5 | E5 D5 | E5 F5 G5 | A5:2~ | ^A5:2",
    "A5 G5 | F5 G5 | A5 G5 F5 | E5:2~ | ^E5:2",
    "^F5 E5 | D5 C5 | B4 C5 D5 | E5 D5 | C5 B4",
    "A4 G4 | A4 B4 | A4:3~~ | _A4:4",
]
# chords per bar: list of (start position in 16ths, chord)
HA = [[(0, 'Am')], [(0, 'Dm')], [(0, 'G')], [(0, 'Em')],
      [(0, 'Am')], [(0, 'Dm')], [(0, 'G'), (7, 'Em')], [(0, 'Am')]]
HB = [[(0, 'Am')], [(0, 'C')], [(0, 'Dm')], [(0, 'Am')],
      [(0, 'Am')], [(0, 'C')], [(0, 'Dm'), (7, 'Em')], [(0, 'Am')]]
HC = [[(0, 'Am')], [(0, 'F'), (7, 'Am')], [(0, 'Dm'), (7, 'Am')], [(0, 'G'), (7, 'C')],
      [(0, 'Am')], [(0, 'F'), (7, 'Am')], [(0, 'Dm'), (4, 'Em')], [(0, 'Am')]]

FORM = [(A, HA), (A, HA), (B, HB), (B, HB), (C, HC), (C, HC)]   # AABBCC, 48 bars
MEL_BARS = [b for sec, _ in FORM for b in sec]
HARM = [h for _, hs in FORM for h in hs]
NBARS = len(MEL_BARS)

TOK = re.compile(r'^([\^_]?)([A-G]\d)(?::(\d))?(~{0,2})$')
MEL_VEL = {0: 112, 2: 98, 4: 106, 7: 100, 9: 98}
GRACE = 38      # ticks, on-the-beat crushed grace
MORD = 29       # ticks per mordent note (tail still rounds to the accent slot)


def melody_notes():
    out = []                                   # (start, end, pitch, vel)
    for bi, bar in enumerate(MEL_BARS):
        pos = 0
        for group in bar.split('|'):
            assert pos in GROUPS, (bi, bar, pos)   # every group starts on an accent
            for tok in group.split():
                pre, name, ln, orn = TOK.match(tok).groups()
                n = int(ln) if ln else 1
                p = pitch(name)
                t = bi * BAR + pos * S
                vel = MEL_VEL.get(pos, 80)
                end = t + n * S - (8 if n == 1 else 22)
                if pre:
                    g = neighbour(p, 1 if pre == '^' else -1)
                    out.append((t, t + GRACE, g, vel - 6))
                    out.append((t + GRACE, end, p, vel))
                elif orn == '~':
                    u = neighbour(p, 1)
                    out.append((t, t + MORD, p, vel))
                    out.append((t + MORD, t + 2 * MORD, u, vel - 10))
                    out.append((t + 2 * MORD, end, p, vel - 4))
                elif orn == '~~':
                    u = neighbour(p, 1)
                    m = 30
                    for k in range(4):
                        out.append((t + k * m, t + (k + 1) * m, u if k % 2 else p,
                                    vel - (10 if k % 2 else 0)))
                    out.append((t + 4 * m, end, p, vel - 4))
                else:
                    out.append((t, end, p, vel))
                pos += n
        assert pos == 11, (bi, bar, pos)
    return out


# ---------------------------------------------------------------- accompaniment
# tambura voicings on the top four strings (D3 G3 B3 E4 tuning)
VOICE = {'Am': [52, 57, 60, 64], 'G': [50, 55, 59, 67], 'C': [52, 55, 60, 64],
         'Dm': [50, 57, 62, 65], 'Em': [52, 55, 59, 64], 'F': [53, 57, 60, 65]}
ROOT = {'Am': (45, 40), 'G': (43, 38), 'C': (36, 43),
        'Dm': (38, 45), 'Em': (40, 47), 'F': (41, 36)}   # (root, fifth)


def chord_at(bi, pos):
    cur = HARM[bi][0][1]
    for p, c in HARM[bi]:
        if pos >= p:
            cur = c
    return cur


def tambura_notes():
    out = []
    vel = {0: 104, 2: 82, 4: 98, 7: 86, 9: 82}
    for bi in range(NBARS):
        last = bi == NBARS - 1
        hits = [0, 2, 4, 7] if last else GROUPS
        up = (bi % 2 == 1) and not last          # light up-stroke inside the long beat
        for i, pos in enumerate(hits):
            t = bi * BAR + pos * S
            nxt = hits[i + 1] if i + 1 < len(hits) else 11
            if pos == 4 and up:
                nxt = 6
            end = bi * BAR + nxt * S - 14
            for k, p in enumerate(VOICE[chord_at(bi, pos)]):   # down-stroke, low to high
                out.append((t + 5 * k, end, p, vel[pos] - 3 * (3 - k)))
        if up:
            t = bi * BAR + 6 * S
            top = VOICE[chord_at(bi, 6)][2:]
            for k, p in enumerate(reversed(top)):
                out.append((t + 5 * k, t + S - 14, p, 52))
    return out


def bass_notes():
    out = []
    for bi in range(NBARS):
        t0 = bi * BAR
        c0, c4, c7 = chord_at(bi, 0), chord_at(bi, 4), chord_at(bi, 7)
        out.append((t0, t0 + 4 * S - 20, ROOT[c0][0], 108))
        p4 = ROOT[c4][1] if c4 == c0 else ROOT[c4][0]
        out.append((t0 + 4 * S, t0 + 7 * S - 20, p4, 100))
        if bi == NBARS - 1:
            out.append((t0 + 7 * S, t0 + 11 * S - 20, ROOT[c7][0], 100))
            continue
        out.append((t0 + 7 * S, t0 + 9 * S - 20, ROOT[c7][0], 92))
        cur, nxt = ROOT[chord_at(bi, 9)][0], ROOT[chord_at(bi + 1, 0)][0]
        if nxt > cur:
            p9 = neighbour(nxt, -1)
        elif nxt < cur:
            p9 = neighbour(nxt, 1)
        else:
            p9 = ROOT[chord_at(bi, 9)][1]
        out.append((t0 + 9 * S, t0 + 11 * S - 20, p9, 86))
    return out


DUM, DUM2, TEK = 36, 41, 37      # tapan: heavy beater (bass drum + low tom), thin switch


def tapan_notes():
    out = []

    def hit(t, p, v):
        out.append((t, t + 60, p, v))

    for bi in range(NBARS):
        t0 = bi * BAR
        last = bi == NBARS - 1
        hit(t0, DUM, 122); hit(t0, DUM2, 92)
        hit(t0 + 2 * S, TEK, 86)
        hit(t0 + 4 * S, DUM, 114); hit(t0 + 4 * S, DUM2, 84)
        hit(t0 + 6 * S, TEK, 54)
        if last:
            hit(t0 + 7 * S, DUM, 120); hit(t0 + 7 * S, DUM2, 90); hit(t0 + 7 * S, TEK, 96)
            continue
        hit(t0 + 7 * S, TEK, 94)
        hit(t0 + 9 * S, TEK, 86)
        if bi % 4 == 3:                          # small fill at phrase ends
            hit(t0 + 8 * S, TEK, 56)
            hit(t0 + 10 * S, TEK, 60)
    return out


# ---------------------------------------------------------------- file
def make_track(name, channel, program, notes, volume=None, pan=None):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    if volume is not None:
        tr.append(mido.Message('control_change', channel=channel, control=7, value=volume, time=0))
    if pan is not None:
        tr.append(mido.Message('control_change', channel=channel, control=10, value=pan, time=0))
    ev = []
    for s, e, p, v in notes:
        assert e > s and 0 <= s and e <= NBARS * BAR
        ev.append((s, 1, p, max(1, min(127, v))))
        ev.append((e, 0, p, 0))
    ev.sort(key=lambda x: (x[0], x[1]))          # note-offs before note-ons on the same tick
    now = 0
    for t, on, p, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=channel,
                               note=p, velocity=v, time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=NBARS * BAR - now))
    return tr


mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('time_signature', numerator=11, denominator=16,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage('key_signature', key='Am', time=0))
meta.append(mido.MetaMessage('track_name', name='Kopanitsa', time=0))
meta.append(mido.MetaMessage('end_of_track', time=NBARS * BAR))
mid.tracks.append(meta)
mid.tracks.append(make_track('Melody', 0, 110, melody_notes(), volume=118, pan=64))
mid.tracks.append(make_track('Tambura', 1, 25, tambura_notes(), volume=84, pan=44))
mid.tracks.append(make_track('Bass', 2, 32, bass_notes(), volume=104, pan=70))
mid.tracks.append(make_track('Tapan', 9, None, tapan_notes(), volume=100))
mid.save('out.mid')
print('bars', NBARS, 'seconds', round(mid.length, 2))
