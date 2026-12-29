"""Original lesnoto oro in 7/8 (3+2+2), A harmonic minor. Writes out.mid."""
import random
from mido import Message, MetaMessage, MidiFile, MidiTrack, bpm2tempo

TPB = 480
E = TPB // 2            # one eighth note
BAR = 7 * E
BPM = 108
GRACE = 60              # on-the-beat grace note (a 32nd)
MORD = 50               # each of the two quick notes of a mordent

SCALE = {9, 11, 0, 2, 4, 5, 8}          # A B C D E F G#
PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def n(name):
    pc, rest = PC[name[0]], name[1:]
    if rest[0] == '#':
        pc, rest = pc + 1, rest[1:]
    return 12 * (int(rest) + 1) + pc


def step(p, d):
    """Neighbouring scale tone above (d=1) or below (d=-1)."""
    p += d
    while p % 12 not in SCALE:
        p += d
    return p


# ---------------------------------------------------------------- melody
# (pitch, length in eighths, ornament)
#   gu / gl = grace note from the upper / lower neighbour
#   m / lm  = upper / lower mordent
A = [
    [('A4', 2), ('B4', 1), ('C5', 2, 'gu'), ('D5', 2)],
    [('E5', 3, 'm'), ('F5', 1), ('E5', 1), ('D5', 1), ('E5', 1)],
    [('F5', 2, 'gl'), ('E5', 1), ('D5', 2, 'gu'), ('C5', 1), ('D5', 1)],
    [('E5', 2, 'gu'), ('D5', 1), ('C5', 2, 'm'), ('B4', 2)],
    [('A4', 2), ('B4', 1), ('C5', 2, 'gu'), ('D5', 2)],
    [('E5', 3, 'm'), ('F5', 1), ('E5', 1), ('D5', 1), ('C5', 1)],
    [('B4', 2, 'gu'), ('C5', 1), ('D5', 1), ('C5', 1), ('B4', 1), ('G#4', 1)],
    [('A4', 3, 'lm'), ('A4', 4)],
]
B = [
    [('A5', 3, 'm'), ('G#5', 1), ('A5', 1), ('B5', 1), ('A5', 1)],
    [('G#5', 2, 'gu'), ('F5', 1), ('E5', 2), ('E5', 2, 'gu')],
    [('F5', 2), ('G#5', 1), ('A5', 2, 'gu'), ('G#5', 1), ('F5', 1)],
    [('E5', 3, 'm'), ('E5', 2, 'gu'), ('E5', 2, 'gu')],
    [('F5', 2, 'gl'), ('E5', 1), ('D5', 2), ('D5', 2, 'gu')],
    [('E5', 2, 'gl'), ('D5', 1), ('C5', 2), ('C5', 2, 'gu')],
    [('D5', 1), ('C5', 1), ('B4', 1), ('C5', 2, 'm'), ('B4', 1), ('G#4', 1)],
    [('A4', 3, 'lm'), ('A4', 4)],
]

# ------------------------------------------------------------ harmony
CH_A = ['Am', 'Am', 'Dm', 'E', 'Am', 'Am', 'E7', 'Am']
CH_B = ['Am', 'E', 'Dm', 'E', 'Dm', 'Am', 'E7', 'Am']
VOICING = {                      # close position under the clarinet
    'Am': ['A3', 'C4', 'E4'],
    'Dm': ['A3', 'D4', 'F4'],
    'E':  ['G#3', 'B3', 'E4'],
    'E7': ['G#3', 'B3', 'D4'],
}
# bass: (pitch, length in eighths), root on 1, fifth / approach tones after
BASS_A = [
    [('A2', 3), ('E2', 2), ('A2', 2)],
    [('A2', 3), ('E2', 2), ('C3', 2)],
    [('D3', 3), ('A2', 2), ('F2', 2)],
    [('E2', 3), ('B2', 2), ('E2', 1), ('G#2', 1)],
    [('A2', 3), ('E2', 2), ('A2', 2)],
    [('A2', 3), ('C3', 2), ('D3', 2)],
    [('E3', 3), ('B2', 2), ('G#2', 2)],
    [('A2', 3), ('E2', 2), ('A2', 2)],
]
BASS_B = [
    [('A2', 3), ('E3', 2), ('A2', 2)],
    [('E2', 3), ('B2', 2), ('E2', 2)],
    [('D3', 3), ('A2', 2), ('F2', 2)],
    [('E2', 3), ('B2', 2), ('E3', 2)],
    [('D3', 3), ('A2', 2), ('D3', 2)],
    [('A2', 3), ('E2', 2), ('C3', 1), ('D3', 1)],
    [('E3', 3), ('B2', 2), ('G#2', 2)],
    [('A2', 3), ('E2', 2), ('A2', 2)],
]

ACCENT = {0: 106, 3: 96, 5: 92}          # 3+2+2 stress on eighths 0, 3, 5
rng = random.Random(7)


def melody_section(bars, lift=0):
    ev = []                               # (tick, pitch, dur, vel)
    for b, bar in enumerate(bars):
        assert sum(x[1] for x in bar) == 7, (b, bar)
        pos = 0
        for item in bar:
            name, ln = item[0], item[1]
            orn = item[2] if len(item) > 2 else None
            p, t, slot = n(name), b * BAR + pos * E, ln * E
            vel = ACCENT.get(pos, 80) + lift + rng.randint(-2, 2)
            gap = 0 if ln == 4 and b == 7 and lift else 24 if ln >= 2 else 14
            if orn in ('gu', 'gl'):
                g = step(p, 1 if orn == 'gu' else -1)
                ev.append((t, g, GRACE, vel - 4))
                ev.append((t + GRACE, p, slot - GRACE - gap, vel))
            elif orn in ('m', 'lm'):
                g = step(p, 1 if orn == 'm' else -1)
                ev.append((t, p, MORD, vel))
                ev.append((t + MORD, g, MORD, vel - 8))
                ev.append((t + 2 * MORD, p, slot - 2 * MORD - gap, vel - 2))
            else:
                ev.append((t, p, slot - gap, vel))
            pos += ln
    return ev


def accordion_section(chords, final=False):
    ev = []
    for b, c in enumerate(chords):
        full = VOICING[c]
        t = b * BAR
        if final and b == 7:              # closing bar: 3 + 4, let it ring
            ev += [(t, n(x), 3 * E - 20, 86) for x in full]
            ev += [(t + 3 * E, n(x), 4 * E, 70) for x in full]
            continue
        ev += [(t, n(x), 3 * E - 40, 84) for x in full]
        ev += [(t + 3 * E, n(x), 2 * E - 70, 66) for x in full]
        ev += [(t + 5 * E, n(x), 2 * E - 70, 60) for x in full]
    return ev


def bass_section(bars, final=False):
    ev = []
    for b, bar in enumerate(bars):
        assert sum(x[1] for x in bar) == 7
        t = b * BAR
        if final and b == 7:
            ev += [(t, n('A2'), 3 * E - 20, 104), (t + 3 * E, n('A2'), 4 * E, 90)]
            continue
        pos = 0
        for name, ln in bar:
            vel = {0: 102, 3: 84, 5: 88}.get(pos, 74)
            ev.append((t + pos * E, n(name), ln * E - 30, vel))
            pos += ln
    return ev


# GM percussion: 36 bass drum (tapan mallet), 37 side stick (tapan switch),
# 61 low bongo (tarabuka dum), 60 hi bongo (tek), 62 mute hi conga (ka)
def drum_section(kind):
    ev = []
    for b in range(8):
        t = b * BAR
        if kind == 'final' and b == 7:
            ev += [(t, 36, 60, 118), (t, 61, 60, 102),
                   (t + 3 * E, 36, 60, 84), (t + 3 * E, 60, 60, 90)]
            continue
        ev += [(t, 36, 60, 114), (t, 61, 60, 96),
               (t + 2 * E, 62, 60, 44),
               (t + 3 * E, 60, 60, 90),
               (t + 4 * E, 62, 60, 42),
               (t + 5 * E, 60, 60, 82), (t + 5 * E, 37, 60, 54)]
        # beat 2: thin switch on odd bars, soft second mallet stroke on even
        ev.append((t + 3 * E, 36, 60, 62) if b % 2 else (t + 3 * E, 37, 60, 60))
        if b == 7:                        # short roll into the next section
            ev += [(t + 5 * E + 120, 60, 50, 58), (t + 6 * E, 60, 50, 70),
                   (t + 6 * E + 120, 60, 50, 78)]
        else:
            ev.append((t + 6 * E, 62, 60, 46))
    return ev


def arrange(sections):
    out = []
    for i, sec in enumerate(sections):
        out += [(t + i * 8 * BAR, p, d, v) for t, p, d, v in sec]
    return out


def track(name, channel, notes, program=None, volume=100, pan=64):
    tr = MidiTrack()
    tr.append(MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(Message('program_change', channel=channel, program=program, time=0))
    tr.append(Message('control_change', channel=channel, control=7, value=volume, time=0))
    tr.append(Message('control_change', channel=channel, control=10, value=pan, time=0))
    raw = []
    for t, p, d, v in notes:
        raw.append((t, 1, p, max(1, min(127, v))))
        raw.append((t + d, 0, p, 0))
    raw.sort(key=lambda x: (x[0], x[1]))  # note-offs before note-ons
    now = 0
    for t, on, p, v in raw:
        tr.append(Message('note_on' if on else 'note_off', channel=channel,
                          note=p, velocity=v, time=t - now))
        now = t
    tr.append(MetaMessage('end_of_track', time=TOTAL - now))
    return tr


mel_a, mel_b = melody_section(A), melody_section(B, lift=4)
TOTAL = 32 * BAR

mid = MidiFile(type=1, ticks_per_beat=TPB)
meta = MidiTrack()
meta.append(MetaMessage('time_signature', numerator=7, denominator=8,
                        clocks_per_click=12, notated_32nd_notes_per_beat=8, time=0))
meta.append(MetaMessage('set_tempo', tempo=bpm2tempo(BPM), time=0))
meta.append(MetaMessage('key_signature', key='Am', time=0))
meta.append(MetaMessage('end_of_track', time=TOTAL))
mid.tracks.append(meta)

mid.tracks.append(track('Melody', 0, arrange([mel_a, mel_a, mel_b, mel_b]),
                        program=71, volume=112, pan=64))
mid.tracks.append(track('Accordion', 1, arrange([
    accordion_section(CH_A), accordion_section(CH_A),
    accordion_section(CH_B), accordion_section(CH_B, final=True)]),
    program=21, volume=74, pan=44))
mid.tracks.append(track('Acoustic Bass', 2, arrange([
    bass_section(BASS_A), bass_section(BASS_A),
    bass_section(BASS_B), bass_section(BASS_B, final=True)]),
    program=32, volume=102, pan=64))
mid.tracks.append(track('Tapan and Tarabuka', 9, arrange([
    drum_section('normal'), drum_section('normal'),
    drum_section('normal'), drum_section('final')]),
    volume=96, pan=80))
mid.save('out.mid')
print('written out.mid', mid.length, 's')
