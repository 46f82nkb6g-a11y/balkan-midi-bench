"""Original sevdalinka in A hijaz, 4/4 (2+2+2+2), quarter = 66. Writes out.mid."""
import mido

TPB = 480
S = TPB // 4            # sixteenth note
BAR = 16 * S
G = 40                  # ornament note length in ticks (~76 ms at 66 BPM)
BPM = 66

NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SCALE_PCS = {9, 10, 1, 2, 4, 5, 7}                 # A Bb C# D E F G
SCALE = [p for p in range(36, 100) if p % 12 in SCALE_PCS]


def pitch(name):
    pc = NAMES[name[0]]
    rest = name[1:]
    if rest[0] == '#':
        pc, rest = pc + 1, rest[1:]
    elif rest[0] == 'b':
        pc, rest = pc - 1, rest[1:]
    return 12 * (int(rest) + 1) + pc


def step(p, n):
    """Scale neighbour n steps away (so Bb <-> C# is one step: the hijaz augmented second)."""
    return SCALE[SCALE.index(p) + n]


# ---------------------------------------------------------------- melody
# (note, length in sixteenths, ornament)
# m = upper mordent, lm = lower mordent, g = grace from above, gb = grace from below,
# tr = short trill, tn = turn
A1 = [
    [('E5', 6, 'm'), ('F5', 1), ('E5', 1), ('D5', 4), ('C#5', 2), ('Bb4', 2)],
    [('C#5', 2, 'g'), ('Bb4', 2), ('A4', 4, 'm'), ('A4', 8, 'gb')],
    [('A4', 4), ('Bb4', 2), ('C#5', 2), ('D5', 4, 'g'), ('E5', 2), ('F5', 2)],
    [('G5', 4, 'm'), ('F5', 2), ('G5', 1), ('F5', 1), ('E5', 8, 'm')],
    [('F5', 4, 'g'), ('E5', 2), ('D5', 2), ('E5', 4, 'm'), ('D5', 2), ('C#5', 2)],
    [('D5', 4, 'g'), ('C#5', 2), ('Bb4', 2), ('C#5', 4, 'm'), ('Bb4', 4, 'g')],
    [('A4', 2), ('Bb4', 2), ('C#5', 2), ('D5', 2), ('E5', 4, 'm'), ('D5', 2), ('C#5', 2)],
    [('D5', 2, 'g'), ('C#5', 2), ('Bb4', 2), ('C#5', 1), ('Bb4', 1), ('A4', 8, 'm')],
]
# the repeat: same tune, the player varies the ornaments
A2 = [
    [('E5', 6, 'tr'), ('F5', 1), ('E5', 1), ('D5', 4, 'g'), ('C#5', 2), ('Bb4', 2)],
    [('C#5', 2, 'g'), ('Bb4', 2), ('A4', 4, 'm'), ('A4', 8, 'lm')],
    [('A4', 4, 'gb'), ('Bb4', 2), ('C#5', 2), ('D5', 4, 'g'), ('E5', 2), ('F5', 2)],
    [('G5', 4, 'm'), ('F5', 2), ('G5', 1), ('F5', 1), ('E5', 8, 'tr')],
    [('F5', 4, 'g'), ('E5', 2), ('D5', 2), ('E5', 4, 'm'), ('D5', 2), ('C#5', 2)],
    [('D5', 4, 'lm'), ('C#5', 2), ('Bb4', 2), ('C#5', 4, 'm'), ('Bb4', 4, 'g')],
    [('A4', 2), ('Bb4', 2), ('C#5', 2), ('D5', 2), ('E5', 4, 'tr'), ('D5', 2), ('C#5', 2)],
    [('D5', 2, 'g'), ('C#5', 2), ('Bb4', 2), ('C#5', 1), ('Bb4', 1), ('A4', 8, 'm')],
]
# closing phrase: climb to the upper tonic, then the opening line and the cadence again
CODA = [
    [('A5', 6, 'm'), ('G5', 2), ('F5', 4, 'g'), ('G5', 2), ('F5', 2)],
    [('E5', 6, 'tr'), ('F5', 1), ('E5', 1), ('D5', 4, 'g'), ('C#5', 2), ('Bb4', 2)],
    [('A4', 2), ('Bb4', 2), ('C#5', 2), ('D5', 2), ('E5', 4, 'm'), ('D5', 2), ('C#5', 2)],
    [('D5', 2, 'g'), ('C#5', 2), ('Bb4', 2), ('C#5', 1), ('Bb4', 1), ('A4', 8, 'm')],
]
MELODY = A1 + A2 + CODA
SECTION_GAIN = [0] * 8 + [3] * 8 + [8, 6, 4, 2]

# ---------------------------------------------------------------- harmony (one chord per beat)
H_A = [
    ['A', 'A', 'Dm', 'A'],
    ['A', 'A', 'A', 'A'],
    ['A', 'A', 'Dm', 'Dm'],
    ['Gm', 'Bb', 'A', 'A'],
    ['Dm', 'Dm', 'A', 'A'],
    ['Gm', 'A', 'A', 'Bb'],
    ['A', 'A', 'A', 'A'],
    ['Dm', 'Bb', 'A', 'A'],
]
H_CODA = [
    ['A', 'A', 'Bb', 'Bb'],
    ['A', 'A', 'Dm', 'A'],
    ['A', 'A', 'A', 'A'],
    ['Dm', 'Bb', 'A', 'A'],
]
HARMONY = H_A + H_A + H_CODA
VOICING = {'A': [57, 61, 64], 'Dm': [57, 62, 65], 'Gm': [55, 58, 62], 'Bb': [58, 62, 65]}
ROOT = {'A': 45, 'Dm': 38, 'Gm': 43, 'Bb': 46}
FIFTH = {'A': 40, 'Dm': 45, 'Gm': 38, 'Bb': 41}


def accent(pos16):
    """Velocity by metric position: every quarter (start of a 2-eighth group) is stressed."""
    if pos16 == 0:
        return 98
    if pos16 == 8:
        return 94
    if pos16 % 4 == 0:
        return 88
    if pos16 % 2 == 0:
        return 72
    return 66


def ornament(p, dur, kind, vel):
    """Return [(pitch, offset, length, velocity)]; ornaments start on the beat."""
    up, lo = step(p, 1), step(p, -1)
    soft = vel - 24
    if kind is None:
        return [(p, 0, dur, vel)]
    if kind == 'g':
        return [(up, 0, G, soft), (p, G, dur - G, vel)]
    if kind == 'gb':
        return [(lo, 0, G, soft), (p, G, dur - G, vel)]
    if kind == 'm':
        return [(p, 0, G, vel), (up, G, G, soft), (p, 2 * G, dur - 2 * G, vel - 6)]
    if kind == 'lm':
        return [(p, 0, G, vel), (lo, G, G, soft), (p, 2 * G, dur - 2 * G, vel - 6)]
    if kind == 'tr':
        return [(p, 0, G, vel), (up, G, G, soft), (p, 2 * G, G, soft + 4),
                (up, 3 * G, G, soft), (p, 4 * G, dur - 4 * G, vel - 6)]
    if kind == 'tn':
        return [(up, 0, G, soft), (p, G, G, vel - 4), (lo, 2 * G, G, soft),
                (p, 3 * G, dur - 3 * G, vel - 6)]
    raise ValueError(kind)


def build_melody():
    ev = []                                   # (tick, kind, a, b)
    for b, bar in enumerate(MELODY):
        pos = 0
        assert sum(n[1] for n in bar) == 16, f'bar {b + 1} is not 16 sixteenths'
        for n in bar:
            name, d16 = n[0], n[1]
            kind = n[2] if len(n) > 2 else None
            vel = min(118, accent(pos) + SECTION_GAIN[b])
            start = b * BAR + pos * S
            for p, off, ln, v in ornament(pitch(name), d16 * S, kind, vel):
                assert p % 12 in SCALE_PCS
                ev.append((start + off, 'on', p, v))
                ev.append((start + off + ln, 'off', p, 0))
            if d16 >= 4:                      # a little vibrato on the held notes
                ev.append((start + S, 'cc', 1, 38 if d16 < 8 else 52))
                ev.append((start + d16 * S, 'cc', 1, 0))
            pos += d16
    return ev


def build_accompaniment():
    acc, bass = [], []
    n_bars = len(HARMONY)
    acc_vel = [60, 48, 55, 48]
    for b, chords in enumerate(HARMONY):
        last = b == n_bars - 1
        for beat, ch in enumerate(chords):
            t = b * BAR + beat * TPB
            if last and beat == 3:
                continue                      # final chord rings through beat 4
            ln = 2 * TPB if (last and beat == 2) else TPB - 50
            for p in VOICING[ch]:
                acc.append((t, 'on', p, acc_vel[beat]))
                acc.append((t + ln, 'off', p, 0))
        # bass: beats 1 and 3, plus wherever the chord changes
        hits = []
        for beat, ch in enumerate(chords):
            changed = beat > 0 and ch != chords[beat - 1]
            if beat in (0, 2) or changed:
                same_all_bar = beat == 2 and chords[2] == chords[0] == chords[1]
                p = FIFTH[ch] if (same_all_bar and not last) else ROOT[ch]
                hits.append((beat, p))
        for i, (beat, p) in enumerate(hits):
            t = b * BAR + beat * TPB
            nxt = hits[i + 1][0] if i + 1 < len(hits) else 4
            ln = (nxt - beat) * TPB - 30
            if last and i == len(hits) - 1:
                ln = (4 - beat) * TPB
            v = {0: 70, 2: 64}.get(beat, 58)
            bass.append((t, 'on', p, v))
            bass.append((t + ln, 'off', p, 0))
    return acc, bass


def to_track(name, channel, program, events, total, volume, pan):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=7, value=volume, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=10, value=pan, time=0))
    tr.append(mido.Message('control_change', channel=channel, control=91, value=48, time=0))
    order = {'off': 0, 'cc': 1, 'on': 2}
    now = 0
    for t, kind, a, b in sorted(events, key=lambda e: (e[0], order[e[1]])):
        if kind == 'on':
            msg = mido.Message('note_on', channel=channel, note=a, velocity=b)
        elif kind == 'off':
            msg = mido.Message('note_off', channel=channel, note=a, velocity=0)
        else:
            msg = mido.Message('control_change', channel=channel, control=a, value=b)
        msg.time = t - now
        now = t
        tr.append(msg)
    tr.append(mido.MetaMessage('end_of_track', time=total - now))
    return tr


def main():
    total = len(MELODY) * BAR
    mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage('time_signature', numerator=4, denominator=4,
                                 clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
    meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
    meta.append(mido.MetaMessage('end_of_track', time=total))
    mid.tracks.append(meta)
    acc, bass = build_accompaniment()
    mid.tracks.append(to_track('Melody', 0, 40, build_melody(), total, 112, 64))
    mid.tracks.append(to_track('Accordion', 1, 21, acc, total, 84, 50))
    mid.tracks.append(to_track('Bass', 2, 32, bass, total, 88, 74))
    mid.save('out.mid')


if __name__ == '__main__':
    main()
