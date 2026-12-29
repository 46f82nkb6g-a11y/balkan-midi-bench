"""Original Serbian kolo in D major, 2/4 (2+2 eighths), quarter = 152.
Form: A A B B C C D D A A, every section 8 bars.  Writes out.mid."""
import mido

TPB = 480
S = TPB // 4            # sixteenth
BAR = 8 * S             # 2/4 bar
BPM = 152
SCALE = {2, 4, 6, 7, 9, 11, 1}          # D E F# G A B C#
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def pitch(name):
    pc = NAMES[name[0]]
    rest = name[1:]
    if rest[0] == '#':
        pc += 1
        rest = rest[1:]
    return 12 * (int(rest) + 1) + pc


def neighbour(p, d):
    p += d
    while p % 12 not in SCALE:
        p += d
    return p


# token: [^|_]Pitch[~|t]:len   ^/_ = grace from above/below, ~ = mordent, t = trill
# len in sixteenths; r = rest
A = [
    "A5~:2 F#5:1 G5:1 A5:2 B5:1 A5:1",
    "G5:1 F#5:1 E5:1 F#5:1 D5:2 ^F#5:2",
    "E5~:2 C#5:1 D5:1 E5:2 F#5:1 E5:1",
    "D5:1 C#5:1 B4:1 C#5:1 A4:2 ^C#5:2",
    "A5~:2 F#5:1 G5:1 A5:2 B5:1 A5:1",
    "^B5:2 G5:1 B5:1 A5~:2 F#5:2",
    "G5:1 F#5:1 E5:1 D5:1 C#5:1 D5:1 E5:1 C#5:1",
    "_D5:2 D5:2 D5:2 r:2",
]
A_H = ["D D", "D D", "A A", "A A", "D D", "G D", "A A", "D D"]

B = [
    "D6~:2 C#6:1 D6:1 E6:2 D6:1 C#6:1",
    "D6:1 C#6:1 B5:1 A5:1 ^B5:2 A5:2",
    "G5:1 A5:1 B5:1 G5:1 ^D6:2 B5:2",
    "C#6:1 B5:1 A5:1 G5:1 A5t:4",
    "D6~:2 C#6:1 D6:1 E6:2 D6:1 C#6:1",
    "D6:1 C#6:1 B5:1 A5:1 ^B5:2 G5:2",
    "A5:1 B5:1 C#6:1 D6:1 E6~:2 C#6:2",
    "D6:2 A5:2 _D6:4",
]
B_H = ["D D", "D D", "G G", "A A", "D D", "D G", "A A", "D D"]

C = [
    "F#5~:2 F#5:2 ^A5:2 F#5:2",
    "E5:1 F#5:1 G5:1 F#5:1 E5~:2 D5:2",
    "_E5:2 E5:2 ^G5:2 E5:2",
    "D5:1 E5:1 F#5:1 E5:1 D5~:2 C#5:2",
    "F#5~:2 F#5:2 ^A5:2 F#5:2",
    "_G5:2 G5:2 ^B5:2 G5:2",
    "A5:1 G5:1 F#5:1 E5:1 G5:1 F#5:1 E5:1 C#5:1",
    "D5:2 F#5:1 E5:1 D5~:4",
]
C_H = ["D D", "D D", "A A", "A A", "D D", "G G", "A A", "D D"]

D = [
    "F#5:1 G5:1 A5:1 B5:1 A5:1 G5:1 F#5:1 A5:1",
    "D6~:2 A5:2 B5:1 A5:1 G5:1 F#5:1",
    "E5:1 F#5:1 G5:1 A5:1 G5:1 F#5:1 E5:1 G5:1",
    "C#6~:2 A5:2 B5:1 A5:1 G5:1 E5:1",
    "F#5:1 G5:1 A5:1 B5:1 A5:1 G5:1 F#5:1 A5:1",
    "D6~:2 B5:2 G5:1 A5:1 B5:1 G5:1",
    "A5:1 B5:1 A5:1 G5:1 F#5:1 E5:1 D5:1 C#5:1",
    "_D5:2 D5:2 D5:2 r:2",
]
D_H = ["D D", "D D", "A A", "A A", "D D", "G G", "D A", "D D"]

FORM = [(A, A_H), (A, A_H), (B, B_H), (B, B_H), (C, C_H), (C, C_H),
        (D, D_H), (D, D_H), (A, A_H), (A, A_H)]

GRACE = 45      # ticks, played just before the beat
ORN = 60        # 32nd note, mordent / trill grain


def melody_notes():
    """-> list of (start, end, pitch, velocity), strictly monophonic."""
    out = []
    bar_no = 0
    for sec, _ in FORM:
        for bar in sec:
            pos = 0
            for tok in bar.split():
                body, ln = tok.split(':')
                dur = int(ln) * S
                t0 = bar_no * BAR + pos * S
                if body != 'r':
                    grace = body[0] if body[0] in '^_' else ''
                    if grace:
                        body = body[1:]
                    orn = body[-1] if body[-1] in '~t' else ''
                    if orn:
                        body = body[:-1]
                    p = pitch(body)
                    up = neighbour(p, +1)
                    if pos % 8 == 0:
                        vel = 112                    # beat 1
                    elif pos % 4 == 0:
                        vel = 106                    # beat 2
                    elif pos % 2 == 0:
                        vel = 90                     # off-beat eighth
                    else:
                        vel = 80                     # weak sixteenth
                    gate = dur - 12 if dur <= S else int(dur * 0.86)
                    if grace:
                        g = neighbour(p, +1 if grace == '^' else -1)
                        gs = t0 - GRACE
                        if out and out[-1][1] > gs - 4:      # trim previous note
                            s, e, pp, vv = out[-1]
                            out[-1] = (s, gs - 4, pp, vv)
                        out.append((gs, t0, g, 72))
                    if orn == '~':
                        out.append((t0, t0 + ORN, p, vel))
                        out.append((t0 + ORN, t0 + 2 * ORN, up, 74))
                        out.append((t0 + 2 * ORN, t0 + gate, p, vel - 14))
                    elif orn == 't':
                        out.append((t0, t0 + ORN, p, vel))
                        out.append((t0 + ORN, t0 + 2 * ORN, up, 72))
                        out.append((t0 + 2 * ORN, t0 + 3 * ORN, p, 78))
                        out.append((t0 + 3 * ORN, t0 + 4 * ORN, up, 72))
                        out.append((t0 + 4 * ORN, t0 + gate, p, vel - 14))
                    else:
                        out.append((t0, t0 + gate, p, vel))
                pos += int(ln)
            assert pos == 8, (bar, pos)
            bar_no += 1
    return out, bar_no


BASS = {'D': (38, 45), 'A': (45, 40), 'G': (43, 38)}        # root, fifth
CHORD = {'D': (57, 62, 66), 'A': (57, 61, 64, 67), 'G': (59, 62, 67)}


def accompaniment(nbars):
    bass, gtr = [], []
    bar_no = 0
    for _, harm in FORM:
        for i, h in enumerate(harm):
            h1, h2 = h.split()
            t = bar_no * BAR
            last = bar_no == nbars - 1
            cadence = i == 7
            # bass on the beats: root on 1, fifth (or new root) on 2
            b1 = BASS[h1][0]
            b2 = BASS[h2][0] if (h2 != h1 or cadence) else BASS[h1][1]
            if h == "D A":
                b1, b2 = 45, 40                               # D/A -> A7
            bass.append((t, t + 200, b1, 108))
            bass.append((t + 4 * S, t + 4 * S + 200, b2, 98))
            # off-beat chords on the "and" of each beat
            gtr += [(t + 2 * S, t + 2 * S + 110, n, 74) for n in CHORD[h1]]
            if not last:
                gtr += [(t + 6 * S, t + 6 * S + 110, n, 70) for n in CHORD[h2]]
            bar_no += 1
    return bass, gtr


def track(name, ch, prog, notes, end_tick):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    tr.append(mido.Message('program_change', channel=ch, program=prog, time=0))
    ev = []
    for s, e, p, v in notes:
        ev.append((s, 1, mido.Message('note_on', channel=ch, note=p, velocity=v)))
        ev.append((e, 0, mido.Message('note_off', channel=ch, note=p, velocity=0)))
    ev.sort(key=lambda x: (x[0], x[1]))
    now = 0
    for t, _, m in ev:
        tr.append(m.copy(time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=end_tick - now))
    return tr


def main():
    mel, nbars = melody_notes()
    bass, gtr = accompaniment(nbars)
    end = nbars * BAR
    mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
    cond = mido.MidiTrack()
    cond.append(mido.MetaMessage('track_name', name='Kolo', time=0))
    cond.append(mido.MetaMessage('time_signature', numerator=2, denominator=4,
                                 clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
    cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
    cond.append(mido.MetaMessage('key_signature', key='D', time=0))
    cond.append(mido.MetaMessage('end_of_track', time=end))
    mid.tracks.append(cond)
    mid.tracks.append(track('Melody', 0, 21, mel, end))       # Accordion
    mid.tracks.append(track('Bass', 1, 32, bass, end))        # Acoustic Bass
    mid.tracks.append(track('Tamburica', 2, 25, gtr, end))    # Steel Guitar
    mid.save('out.mid')
    print('bars', nbars, 'melody notes', len(mel))


if __name__ == '__main__':
    main()
