"""Original Serbian kolo in D major, 2/4, quarter = 152. Writes out.mid."""
import mido

TPB = 480
S16 = TPB // 4            # sixteenth = 120 ticks
BAR = 2 * TPB             # 2/4 bar
BPM = 152

PITCH = {'A': 69, 'B': 71, 'c': 73, 'd': 74, 'e': 76, 'f': 78, 'g': 79,
         'a': 81, 'b': 83, "c'": 85, "d'": 86}
SCALE_PC = [2, 4, 6, 7, 9, 11, 1]          # D E F# G A B C#


def upper(p):
    q = p + 1
    while q % 12 not in SCALE_PC:
        q += 1
    return q


# token = name[:len in 16ths][:ornament]   m = mordent, t = short trill, gu = grace from above
A = ["f:2:m f g a:1:gu g f e",
     "d e f g a:4:t",
     "e:2:m e f g:1:gu f e d",
     "c d e f g:4:t",
     "f:2:m f g a:1:gu g f e",
     "g a b a g f e d",
     "e f g e c d e c",
     "d:2:m f:2 d:4:m"]
A_H = ["D", "D", "A7", "A7", "D", "G", "A7", "D"]

B = ["a:2:m a b a:2 f:2",
     "a:1:gu b a g f:2:m d:2",
     "g:2:m g a g:2 e:2",
     "g:1:gu a g f e:2:m c:2",
     "b:2:m b c' d':1:gu c' b a",
     "a:2:m f:2 d e f g",
     "a:1:gu g f e c d e c",
     "d:2:m d:2 d:4"]
B_H = ["D", "D", "A7", "A7", "G", "D", "A7", "D"]

C = ["g:2:m b:2 a g f g",
     "a:2:m f:2 d:4:t",
     "e:2:m g:2 f e d e",
     "f:2:m d:2 A:4:t",
     "g:2:m b:2 a g f g",
     "a:2:m f:2 a:1:gu g f e",
     "g:2:m e:2 c d e c",
     "d:2 A:2 d:4:m"]
C_H = ["G", "D", "A7", "D", "G", "D", "A7", "D"]

FORM = [(A, A_H), (A, A_H), (B, B_H), (B, B_H), (C, C_H), (C, C_H),
        (A, A_H), (A, A_H), (B, B_H), (B, B_H)]

BASS = {"D": (38, 33), "A7": (45, 40), "G": (43, 38)}            # root, fifth
CHORD = {"D": (57, 62, 66), "A7": (55, 61, 64), "G": (55, 59, 62)}
ACCENT = {0: 110, 4: 104, 2: 90, 6: 90}


def melody_events():
    """Return list of [start, end, pitch, velocity] (monophonic)."""
    notes = []
    total_bars = len(FORM) * 8
    for si, (sec, _) in enumerate(FORM):
        for bi, bar in enumerate(sec):
            t0 = (si * 8 + bi) * BAR
            pos = 0
            for tok in bar.split():
                parts = tok.split(':')
                p = PITCH[parts[0]]
                ln = int(parts[1]) if len(parts) > 1 else 1
                orn = parts[2] if len(parts) > 2 else None
                start = t0 + pos * S16
                dur = ln * S16
                vel = ACCENT.get(pos, 82)
                last = (si * 8 + bi == total_bars - 1) and pos + ln == 8
                gap = 0 if last else (8 if ln == 1 else 24 if ln == 2 else 40)
                end = start + dur - gap
                if orn == 'gu':                       # grace note just before the beat
                    g0 = start - 40
                    if notes and notes[-1][1] > g0:
                        notes[-1][1] = g0
                    notes.append([g0, start, upper(p), 74])
                    notes.append([start, end, p, vel])
                elif orn == 'm':                      # upper mordent: main-upper-main
                    u = upper(p)
                    notes.append([start, start + 60, p, vel])
                    notes.append([start + 60, start + 120, u, vel - 24])
                    notes.append([start + 120, end, p, vel - 10])
                elif orn == 't':                      # short trill on a long note
                    u = upper(p)
                    for k in range(4):
                        notes.append([start + 60 * k, start + 60 * (k + 1),
                                      p if k % 2 == 0 else u,
                                      vel - (0 if k == 0 else 24 if k % 2 else 14)])
                    notes.append([start + 240, end, p, vel - 10])
                else:
                    notes.append([start, end, p, vel])
                pos += ln
            assert pos == 8, (si, bi, pos)
    return notes


def to_track(name, channel, program, notes):
    tr = mido.MidiTrack()
    tr.append(mido.MetaMessage('track_name', name=name, time=0))
    if program is not None:
        tr.append(mido.Message('program_change', channel=channel, program=program, time=0))
    ev = []
    for s, e, p, v in notes:
        ev.append((s, 1, p, v))
        ev.append((e, 0, p, 0))
    ev.sort(key=lambda x: (x[0], x[1]))               # note-offs before note-ons at same tick
    now = 0
    for t, on, p, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=channel,
                               note=p, velocity=v, time=t - now))
        now = t
    tr.append(mido.MetaMessage('end_of_track', time=0))
    return tr


def accompaniment():
    bass, gtr, drum = [], [], []
    harm = [h for _, hs in FORM for h in hs]
    n = len(harm)
    for i, h in enumerate(harm):
        t0 = i * BAR
        root, fifth = BASS[h]
        second = fifth
        if i == n - 1:
            second = root                              # final bar: tonic twice
        elif i % 8 == 7 and harm[i + 1] == "G":
            second = 42                                # F#2 leading into G
        bass.append([t0, t0 + 380, root, 120])
        bass.append([t0 + TPB, t0 + TPB + 380, second, 110])
        drum.append([t0, t0 + 60, 36, 98])
        drum.append([t0 + TPB, t0 + TPB + 60, 36, 84])
        offs = [(TPB // 2, 48)] if i == n - 1 else [(TPB // 2, 48), (TPB + TPB // 2, 44)]
        for off, v in offs:
            for p in CHORD[h]:
                gtr.append([t0 + off, t0 + off + 110, p, v])
    return bass, gtr, drum


def main():
    mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage('track_name', name='Kolo', time=0))
    meta.append(mido.MetaMessage('time_signature', numerator=2, denominator=4,
                                 clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
    meta.append(mido.MetaMessage('key_signature', key='D', time=0))
    meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
    meta.append(mido.MetaMessage('end_of_track', time=len(FORM) * 8 * BAR))
    mid.tracks.append(meta)

    bass, gtr, drum = accompaniment()
    mid.tracks.append(to_track('Melody', 0, 21, melody_events()))   # Accordion
    mid.tracks.append(to_track('Bass', 1, 32, bass))                # Acoustic Bass
    mid.tracks.append(to_track('Guitar', 2, 25, gtr))               # Steel guitar (tamburica-like)
    mid.tracks.append(to_track('Percussion', 9, None, drum))        # channel 10
    mid.save('out.mid')


if __name__ == '__main__':
    main()
