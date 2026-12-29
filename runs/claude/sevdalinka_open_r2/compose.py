"""Original sevdalinka (instrumental) -- D hijaz, slow 4/4, written to out.mid."""
import random
import mido

random.seed(7)
PPQ = 480
BPM = 80
BAR = 4.0

C4, D4, Eb4, Fs4, G4, A4, Bb4, C5, D5, Eb5 = 60, 62, 63, 66, 67, 69, 70, 72, 74, 75
ORN = 0.125  # ornament note length in beats (a 32nd)


def n(p, d): return ('n', p, d)
def m(p, d, aux): return ('m', p, d, aux)          # mordent: main-aux-main
def t(p, d, aux, k): return ('t', p, d, aux, k)    # short trill then hold
def g(p): return ('g', p)                          # grace before the next note
def r(d): return ('r', d)


# ---------------------------------------------------------------- melody
MELODY = [
    # intro (accordion states the mode: 5th -> tonic through the augmented 2nd)
    [m(A4, 2, Bb4), n(G4, .5), n(A4, .5), n(Bb4, .5), n(A4, .25), n(G4, .25)],
    [m(Fs4, 1.5, G4), n(G4, .25), n(Fs4, .25), n(Eb4, 1), n(D4, 1)],
    [n(D4, .5), n(Eb4, .5), n(Fs4, .5), n(G4, .5), m(A4, 1, Bb4), n(G4, .5), n(Fs4, .5)],
    [n(G4, .75), n(Fs4, .25), n(Eb4, .5), n(D4, .25), n(C4, .25), t(D4, 2, Eb4, 2)],
    # A
    [n(D4, 1), n(Fs4, .5), n(G4, .5), m(A4, 1.5, Bb4), n(Bb4, .5)],
    [n(A4, .5), n(Bb4, .25), n(A4, .25), n(G4, .5), n(Fs4, .5), g(A4), n(G4, 2)],
    [n(Bb4, 1), n(A4, .5), n(G4, .5), m(Fs4, 1, G4), n(Eb4, .5), n(Fs4, .5)],
    [n(G4, .5), n(Fs4, .5), n(Eb4, 1), m(D4, 2, Eb4)],
    # A'
    [n(D4, .5), n(Eb4, .5), n(Fs4, .5), n(G4, .5), m(A4, 1.5, Bb4), n(Bb4, .25), n(C5, .25)],
    [n(Bb4, .5), n(A4, .5), n(G4, .25), n(A4, .25), n(G4, .25), n(Fs4, .25), t(G4, 2, A4, 2)],
    [m(Bb4, 1, C5), n(A4, .25), n(Bb4, .25), n(A4, .25), n(G4, .25), n(Fs4, .75), n(G4, .25),
     n(A4, .5), n(G4, .5)],
    [n(Fs4, .5), n(Eb4, .5), n(D4, .5), n(C4, .5), m(D4, 2, Eb4)],
    # B (upper tetrachord)
    [m(D5, 1.5, Eb5), n(C5, .5), n(Bb4, .5), n(C5, .5), n(D5, 1)],
    [n(Eb5, .5), n(D5, .5), n(C5, .5), n(Bb4, .5), m(A4, 2, Bb4)],
    [g(C5), n(Bb4, 1), n(A4, .75), n(G4, .25), n(Fs4, .5), n(G4, .5), n(A4, .5), n(G4, .5)],
    [n(Fs4, .5), n(Eb4, .5), n(Fs4, .25), n(G4, .25), n(Fs4, .25), n(Eb4, .25), m(D4, 2, Eb4)],
    # B'
    [g(C5), n(D5, 1), n(Eb5, .5), n(D5, .5), n(C5, .5), n(Bb4, .5), n(C5, .5), n(D5, .5)],
    [n(C5, .5), n(Bb4, .5), n(A4, .25), n(Bb4, .25), n(A4, .25), n(G4, .25), t(A4, 2, Bb4, 2)],
    [n(Bb4, .75), n(A4, .25), n(G4, .5), n(Fs4, .5), n(G4, .5), n(A4, .25), n(G4, .25),
     n(Fs4, .5), n(Eb4, .5)],
    [n(D4, .5), n(C4, .5), n(Eb4, .5), n(D4, .25), n(C4, .25), t(D4, 2, Eb4, 2)],
    # outro (intro idea, broadened)
    [m(A4, 1.5, Bb4), n(Bb4, .5), n(A4, .5), n(G4, .5), n(Fs4, .5), n(G4, .5)],
    [n(A4, .5), n(G4, .25), n(Fs4, .25), n(Eb4, 1), n(D4, 1), n(Eb4, .5), n(Fs4, .5)],
    [m(G4, 1, A4), m(Fs4, 1, G4), n(Eb4, 1.5), n(D4, .25), n(C4, .25)],
    [t(D4, 5, Eb4, 3)],            # final tonic, held one beat past the bar
]
NBARS = len(MELODY)

D, Gm, Cm = 'D', 'Gm', 'Cm'
CHORDS = [
    [D, D, D, Gm], [D, D, Cm, D], [D, D, D, D], [Cm, Cm, D, D],
    [D, D, D, D], [D, D, Gm, Gm], [Gm, Gm, D, D], [Cm, Cm, D, D],
    [D, D, D, D], [D, D, Gm, Gm], [Gm, Gm, D, D], [D, Cm, D, D],
    [Gm, Gm, Gm, Gm], [Cm, Cm, D, D], [Gm, Gm, D, D], [D, Cm, D, D],
    [Gm, Cm, Cm, Gm], [Cm, D, D, D], [Gm, Gm, Cm, D], [Cm, Cm, D, D],
    [D, D, D, D], [D, Cm, D, D], [Gm, D, Cm, Cm], [D, D, D, D],
]
assert len(CHORDS) == NBARS
BASS = {D: (38, 45), Gm: (43, 38), Cm: (36, 43)}          # root, fifth
GTR_BASS = {D: (50, 45), Gm: (43, 50), Cm: (48, 43)}
GTR_CH = {D: (57, 62, 66), Gm: (55, 58, 62), Cm: (55, 60, 63)}


def render(tokens, start, ornaments=True, transpose=0):
    """tokens -> list of [start_beat, dur, pitch, is_ornament]."""
    out, pos, pending = [], start, None
    for tk in tokens:
        k = tk[0]
        if k == 'r':
            pos += tk[1]
        elif k == 'g':
            if ornaments:
                pending = tk[1]
        else:
            p, d = tk[1] + transpose, tk[2]
            s, dur = pos, d
            if pending is not None:
                gp = pending + transpose
                pending = None
                if out and out[-1][1] >= 0.375 and abs(out[-1][0] + out[-1][1] - pos) < 1e-9:
                    out[-1][1] -= ORN                      # grace before the beat
                    out.append([pos - ORN, ORN, gp, True])
                else:                                      # grace on the beat
                    out.append([pos, ORN, gp, True])
                    s, dur = pos + ORN, d - ORN
            if k == 'm' and ornaments:
                aux = tk[3] + transpose
                out.append([s, ORN, p, False])
                out.append([s + ORN, ORN, aux, True])
                out.append([s + 2 * ORN, dur - 2 * ORN, p, False])
            elif k == 't' and ornaments:
                aux, reps = tk[3] + transpose, tk[4]
                for i in range(reps):
                    out.append([s + 2 * i * ORN, ORN, p, i > 0])
                    out.append([s + (2 * i + 1) * ORN, ORN, aux, True])
                out.append([s + 2 * reps * ORN, dur - 2 * reps * ORN, p, False])
            else:
                out.append([s, dur, p, False])
            pos += d
    return out


def bar_tokens(a, b):
    """flat tokens of melody bars a..b (1-based, inclusive)."""
    return [tk for bar in MELODY[a - 1:b] for tk in bar]


for i, bar in enumerate(MELODY[:-1]):
    assert abs(sum(tk[2] for tk in bar if tk[0] != 'g') - BAR) < 1e-9, i + 1


class Track:
    def __init__(self, name, ch, prog, vol, pan, rev=48):
        self.name, self.ch = name, ch
        self.ev = [(0, 0, mido.Message('program_change', channel=ch, program=prog)),
                   (0, 0, mido.Message('control_change', channel=ch, control=7, value=vol)),
                   (0, 0, mido.Message('control_change', channel=ch, control=10, value=pan)),
                   (0, 0, mido.Message('control_change', channel=ch, control=91, value=rev))]

    def note(self, start, dur, pitch, vel, shift=0):
        a = int(round(start * PPQ)) + shift
        b = int(round((start + dur) * PPQ))
        a = max(a, 0)
        self.ev.append((a, 2, mido.Message('note_on', channel=self.ch, note=pitch,
                                           velocity=max(1, min(127, int(vel))))))
        self.ev.append((b, 1, mido.Message('note_off', channel=self.ch, note=pitch, velocity=0)))

    def cc(self, beat, ctl, val):
        self.ev.append((int(round(beat * PPQ)), 0,
                        mido.Message('control_change', channel=self.ch, control=ctl,
                                     value=max(0, min(127, int(val))))))

    def bend(self, beat, val):
        self.ev.append((int(round(beat * PPQ)), 0,
                        mido.Message('pitchwheel', channel=self.ch, pitch=int(val))))

    def to_midi(self):
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage('track_name', name=self.name, time=0))
        last = 0
        for tick, _, msg in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tr.append(msg.copy(time=tick - last))
            last = tick
        tr.append(mido.MetaMessage('end_of_track', time=0))
        return tr


def play_line(track, notes, vel, breathe=True, swell=False, scoop=False):
    """monophonic legato line; long notes are released early (breath / bow change)."""
    for s, d, p, orn in notes:
        beat_in_bar = s % BAR
        v = vel - 12 if orn else vel
        if not orn:
            if abs(beat_in_bar) < 1e-6:
                v += 8                                   # bar accent
            elif abs(beat_in_bar - 2) < 1e-6:
                v += 4                                   # secondary accent
            elif abs(s * 2 - round(s * 2)) > 1e-6 or (s % 1) > 1e-6:
                v -= 4                                   # off-beat notes lighter
        v += random.randint(-3, 3)
        gate = d - 0.02
        if breathe and d >= 4:
            gate = d
        elif breathe and d >= 1.5:
            gate = d - 0.3
        track.note(s, gate, p, v)
        if swell and d >= 1.0:                           # bellows swell on long notes
            for i in range(9):
                x = i / 8.0
                val = 100 + 24 * (1 - abs(2 * x - 0.9) ** 1.5) if x < 0.95 else 100
                track.cc(s + x * (d - 0.05), 11, val)
        if scoop and d >= 1.0 and not orn:               # small violin slide into the note
            track.bend(s, -1300)
            track.bend(s + 0.06, -600)
            track.bend(s + 0.12, 0)


# ---------------------------------------------------------------- tracks
mel = Track('Melody', 0, 21, 112, 64)        # accordion
vln = Track('Violin', 1, 40, 84, 40)
cla = Track('Clarinet', 2, 71, 84, 90)
gtr = Track('Guitar', 3, 24, 82, 54, 36)     # nylon guitar
bas = Track('Bass', 4, 32, 98, 64, 24)       # acoustic (double) bass

mel.cc(0, 11, 112)
play_line(mel, render(bar_tokens(1, NBARS), 0.0), 98, swell=True)


def at(bar, beat):                # 1-based bar/beat -> absolute beat
    return (bar - 1) * BAR + (beat - 1)


# violin: answers, then heterophonic doubling of the tune
vln.cc(0, 1, 30)
V = []
V += render([r(.5), n(D5, .25), n(C5, .25), n(Bb4, .25), n(A4, .25), n(Bb4, .25), n(C5, .25),
             n(D5, 1)], at(6, 3))
V += render(bar_tokens(9, 12), at(9, 1), ornaments=False)
V += render([r(.5), n(A4, .25), n(Bb4, .25), n(C5, .5), n(Bb4, .25), n(C5, .25)], at(16, 3))
V += render(bar_tokens(17, 20), at(17, 1), ornaments=False)
V += render(bar_tokens(21, 24), at(21, 1), ornaments=False, transpose=12)
play_line(vln, V, 70, scoop=True)

# clarinet: fills in the gaps of the tune, unison in the outro
K = []
K += render([r(.5), n(A4, .25), n(Bb4, .25), n(C5, .25), n(Bb4, .25), n(A4, .25), n(G4, .25),
             n(Fs4, .75)], at(4, 3))
K += render([r(.25), n(Fs4, .25), n(G4, .25), n(A4, .25), m(Bb4, .5, C5), n(A4, .25), n(G4, .25),
             n(A4, .75)], at(8, 3))
K += render([r(.5), n(Bb4, .25), n(A4, .25), n(G4, .25), n(A4, .25), n(Bb4, .25), n(C5, .25),
             n(D5, .75)], at(10, 3))
K += render([r(.5), n(Fs4, .25), n(G4, .25), n(A4, .25), n(Bb4, .25), n(C5, .5),
             n(Bb4, 1)], at(12, 3))
K += render([r(.5), n(D5, .25), n(Eb5, .25), n(D5, .25), n(C5, .25), n(Bb4, .25), n(A4, .25),
             n(G4, .75)], at(14, 3))
K += render([r(.25), n(C5, .25), n(D5, .25), n(Eb5, .25), m(D5, .5, Eb5), n(C5, .25), n(Bb4, .25),
             n(D5, .75)], at(18, 3))
K += render([r(.5), n(Fs4, .25), n(G4, .25), n(A4, .25), n(Bb4, .25), n(A4, .25), n(G4, .25)],
            at(20, 3))
K += render(bar_tokens(21, 24), at(21, 1), ornaments=False)
play_line(cla, K, 72)

# guitar + bass: bass on 1 and 3, chord after-beats on 2 and 4
for b in range(NBARS):
    ch = CHORDS[b]
    t0 = b * BAR
    soft = -8 if b < 4 else 0
    if b == NBARS - 1:                                    # final rolled tonic chord
        bas.note(t0, 5, 38, 90)
        for i, p in enumerate((50, 57, 62, 66)):
            gtr.note(t0, 5, p, 66 - 2 * i, shift=i * 22)
        break
    nxt = CHORDS[b + 1][0]
    lead = None
    if nxt != ch[3] and b % 2 == 1:      # walking eighth into the next bar
        lead = {(D, Gm): 42, (D, Cm): 38, (Cm, D): 39, (Gm, D): 40,
                (Gm, Cm): 38, (Cm, Gm): 41}.get((ch[3], nxt))
    for beat in range(4):
        c = ch[beat]
        prev = ch[beat - 1] if beat else None
        tb = t0 + beat
        if beat == 0:
            bas.note(tb, 0.95 if ch[1] != c else 1.8, BASS[c][0], 94 + soft + random.randint(-3, 3))
            gtr.note(tb, 0.9, GTR_BASS[c][0], 70 + soft + random.randint(-3, 3))
        elif beat == 2:
            idx = 1 if c == ch[0] else 0
            bas.note(tb, 0.95 if ch[3] != c else (1.45 if lead else 1.7), BASS[c][idx], 84 + soft + random.randint(-3, 3))
            gtr.note(tb, 0.9, GTR_BASS[c][idx], 62 + soft + random.randint(-3, 3))
        else:
            if c != prev:                                 # harmony moves on a weak beat
                bas.note(tb, 0.45 if (lead and beat == 3) else 0.9, BASS[c][0],
                         74 + soft + random.randint(-3, 3))
            for i, p in enumerate(GTR_CH[c]):
                gtr.note(tb, 0.55, p, 50 + soft + random.randint(-3, 3),
                         shift=i * 10 + random.randint(0, 4))
            if beat == 3 and b % 2 == 1 and b < NBARS - 2:  # light push into the next bar
                for i, p in enumerate(GTR_CH[c]):
                    gtr.note(tb + 0.5, 0.4, p, 42 + soft + random.randint(-3, 3), shift=i * 8)
    if lead:
        bas.note(t0 + 3.5, 0.45, lead, 70 + soft)

# ---------------------------------------------------------------- write
mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
meta = mido.MidiTrack()
meta.append(mido.MetaMessage('track_name', name='Sevdalinka', time=0))
meta.append(mido.MetaMessage('time_signature', numerator=4, denominator=4,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage('end_of_track', time=0))
mid.tracks.append(meta)
for tr in (mel, vln, cla, gtr, bas):
    mid.tracks.append(tr.to_midi())
mid.save('out.mid')
print('saved', mid.length, 's')
