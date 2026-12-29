#!/usr/bin/env python
"""Original sevdalinka (instrumental) -> out.mid.  A Hijaz, 4/4, 80 bpm, 24 bars."""
import random
import mido

random.seed(11)
TPQ = 480
BPM = 80
END = 96.5  # beats: 24 bars + a short fermata hold

NOTE = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7,
        'G#': 8, 'A': 9, 'Bb': 10, 'B': 11}


def P(name):
    return 12 * (int(name[-1]) + 1) + NOTE[name[:-1]]


# A Hijaz (Phrygian dominant): A Bb C# D E F G
SCALE = [p for p in range(24, 100) if p % 12 in {9, 10, 1, 2, 4, 5, 7}]
up = lambda p: SCALE[SCALE.index(p) + 1]
dn = lambda p: SCALE[SCALE.index(p) - 1]


class Part:
    def __init__(self, name, ch, prog, vol, pan, rev=55):
        self.name, self.ch = name, ch
        self.ev = []
        self.notes = []
        for o, m in enumerate([
            mido.Message('program_change', channel=ch, program=prog),
            mido.Message('control_change', channel=ch, control=7, value=vol),
            mido.Message('control_change', channel=ch, control=10, value=pan),
            mido.Message('control_change', channel=ch, control=91, value=rev),
            mido.Message('control_change', channel=ch, control=11, value=104),
        ]):
            self.ev.append((0, 1, o, m))

    def note(self, start, dur, pitch, vel, gap=8, shift=0):
        t0 = max(0, int(round(start * TPQ)) + shift)
        t1 = max(t0 + 20, int(round((start + dur) * TPQ)) - gap)
        vel = max(30, min(124, int(round(vel))))
        self.notes.append([t0, t1, pitch, vel])

    def cc(self, beat, num, val):
        self.ev.append((int(round(beat * TPQ)), 1, 0,
                        mido.Message('control_change', channel=self.ch, control=num,
                                     value=max(0, min(127, int(val))))))

    def bend(self, beat, val):
        self.ev.append((int(round(beat * TPQ)), 1, 0,
                        mido.Message('pitchwheel', channel=self.ch, pitch=int(val))))

    def swell(self, start, dur, lo, hi, end):
        """bellows / bow swell on a long note (CC11)."""
        n = max(4, int(dur * 4))
        for i in range(n + 1):
            x = i / n
            v = lo + (hi - lo) * (x / 0.4) if x < 0.4 else hi + (end - hi) * ((x - 0.4) / 0.6)
            self.cc(start + x * (dur - 0.05), 11, v)

    def slide(self, start, depth=-3000, length=0.16):
        """portamento into a note from below (pitch bend)."""
        for i in range(6):
            self.bend(start + length * i / 5, depth * (1 - i / 5))

    def track(self):
        tr = mido.MidiTrack()
        tr.append(mido.MetaMessage('track_name', name=self.name, time=0))
        sounding = {}
        for n in sorted(self.notes, key=lambda n: n[0]):   # a re-struck pitch cuts the ringing one
            prev = sounding.get(n[2])
            if prev is not None and prev[1] > n[0] - 4:
                prev[1] = max(prev[0] + 10, n[0] - 4)
            sounding[n[2]] = n
        for t0, t1, pitch, vel in self.notes:
            self.ev.append((t0, 2, 0, mido.Message('note_on', channel=self.ch, note=pitch, velocity=vel)))
            self.ev.append((t1, 0, 0, mido.Message('note_off', channel=self.ch, note=pitch, velocity=0)))
        last = 0
        for t, _, _, m in sorted(self.ev, key=lambda e: (e[0], e[1], e[2])):
            tr.append(m.copy(time=t - last))
            last = t
        end = int(round(END * TPQ))
        tr.append(mido.MetaMessage('end_of_track', time=max(0, end - last)))
        return tr


# ---------------------------------------------------------------- harmony
CH = {
    'A':  dict(root=33, alt=40, g_root=45, g_alt=40, tones=[52, 57, 61, 64]),
    'A7': dict(root=33, alt=40, g_root=45, g_alt=40, tones=[52, 55, 61, 64]),
    'Dm': dict(root=38, alt=33, g_root=50, g_alt=45, tones=[57, 62, 65]),
    'Gm': dict(root=31, alt=38, g_root=43, g_alt=50, tones=[55, 58, 62]),
    'Bb': dict(root=34, alt=41, g_root=46, g_alt=53, tones=[53, 58, 62]),
}
CHART = [
    [('A', 4)], [('Dm', 4)], [('Gm', 2), ('A', 2)], [('Gm', 1), ('A', 3)],          # intro
    [('A', 4)], [('Dm', 2), ('A', 2)], [('Dm', 2), ('A', 2)], [('Gm', 2), ('A', 2)],  # A
    [('A', 4)], [('Dm', 2), ('A', 2)], [('Dm', 2), ('A', 2)], [('Gm', 2), ('A', 2)],  # A'
    [('A7', 2), ('Dm', 2)], [('Gm', 2), ('A', 2)], [('Dm', 2), ('Gm', 2)], [('A', 4)],  # B
    [('Dm', 2), ('A', 2)], [('Dm', 2), ('Gm', 2)], [('A', 2), ('Gm', 2)], [('Bb', 1), ('A', 3)],  # B'
    [('A', 4)], [('Dm', 4)], [('Gm', 2), ('A', 2)], [('Gm', 1), ('A', 3)],          # outro
]
# dynamic level per bar (1.0 = mf)
DYN = [.90, .92, .94, .90, .92, .95, .97, .93, .98, 1.02, 1.03, .97,
       1.08, 1.12, 1.10, 1.05, 1.12, 1.06, 1.00, .94, .98, .97, .93, .84]

# ---------------------------------------------------------------- melody
MEL = [
    # intro: the refrain phrase, stated by the accordion
    [('E5', 1.5, 'm'), ('F5', .5), ('E5', .5), ('D5', .5), ('C#5', .5), ('D5', .5)],
    [('E5', .75, 'g'), ('F5', .25), ('E5', .5), ('C#5', .5), ('D5', 1.5, 'm'), ('r', .5)],
    [('D5', .75), ('E5', .25), ('F5', .5), ('D5', .5), ('C#5', 1.0, 'm'), ('Bb4', .5), ('C#5', .5)],
    [('D5', .5), ('C#5', .25), ('Bb4', .25), ('A4', 2.75, 'lm'), ('r', .25)],
    # A
    [('A4', 1.5), ('C#5', .25), ('D5', .25), ('E5', 1.5, 'm'), ('F5', .5)],
    [('E5', .5), ('D5', .5), ('C#5', .25), ('Bb4', .25), ('C#5', .25), ('D5', .25), ('E5', 2.0, 't')],
    [('F5', 1.0, 'g'), ('E5', .5), ('D5', .5), ('C#5', 1.0, 'm'), ('Bb4', .5), ('C#5', .5)],
    [('D5', .5), ('C#5', .5), ('Bb4', 1.0, 'm'), ('A4', 1.75), ('r', .25)],
    # A'
    [('A4', .75), ('Bb4', .25), ('C#5', .5), ('D5', .5), ('E5', 1.0, 'm'), ('F5', .5), ('G5', .5)],
    [('F5', .5, 'g'), ('E5', .5), ('D5', .5), ('E5', .5), ('F5', .5), ('E5', 1.5, 'tr')],
    [('F5', .5), ('G5', .25), ('F5', .25), ('E5', .5), ('D5', .5), ('C#5', .75), ('D5', .25), ('E5', .5), ('C#5', .5)],
    [('D5', .5), ('C#5', .25), ('Bb4', .25), ('A4', .5), ('G4', .5), ('A4', 1.75, 'm'), ('r', .25)],
    # B: climb to the upper tonic, lean on iv (Dm)
    [('E5', .5), ('F5', .5), ('G5', 1.0), ('A5', 2.0, 'm')],
    [('Bb5', .5), ('A5', .5), ('G5', .5), ('F5', .5), ('E5', 1.0, 'm'), ('F5', .5), ('G5', .5)],
    [('F5', 1.5, 'g'), ('E5', .5), ('D5', .5), ('E5', .5), ('F5', .5), ('D5', .5)],
    [('C#5', .5), ('D5', .5), ('E5', 2.5, 'tr'), ('r', .5)],
    # B': long descent back to the tonic
    [('A5', 1.5, 'm'), ('G5', .25), ('F5', .25), ('E5', 1.0, 'g'), ('D5', .5), ('E5', .5)],
    [('F5', .75), ('E5', .25), ('D5', .5), ('C#5', .5), ('D5', 1.5, 'm'), ('E5', .5)],
    [('C#5', 1.0, 'm'), ('Bb4', .5), ('C#5', .5), ('D5', .5), ('C#5', .5), ('Bb4', .5), ('A4', .5)],
    [('Bb4', .5, 'g'), ('A4', .25), ('G4', .25), ('A4', 2.75, 'lm'), ('r', .25)],
    # outro: refrain phrase again, more ornate
    [('E5', 1.5, 'm'), ('F5', .25), ('G5', .25), ('F5', .5), ('E5', .5), ('D5', .25), ('C#5', .25), ('D5', .5)],
    [('E5', .75, 'g'), ('F5', .25), ('E5', .5), ('D5', .5), ('D5', 1.0, 'm'), ('C#5', .25), ('D5', .25), ('E5', .25), ('F5', .25)],
    [('G5', .75), ('F5', .25), ('E5', .5), ('D5', .5), ('C#5', 1.0, 'm'), ('Bb4', .5), ('C#5', .5)],
    [('D5', .5), ('C#5', .25), ('Bb4', .25), ('A4', 3.5, 'lm')],
]
G = 0.125  # ornament note = 32nd (~94 ms)


def expand(p, d, orn):
    """-> list of (pitch, dur, is_ornament)"""
    if orn == 'm':    # upper mordent (praltriler)
        return [(p, G, 0), (up(p), G, 1), (p, d - 2 * G, 0)]
    if orn == 'lm':   # lower mordent through the subtonic
        return [(p, G, 0), (dn(p), G, 1), (p, d - 2 * G, 0)]
    if orn == 'g':    # accented upper grace
        return [(up(p), G, 1), (p, d - G, 0)]
    if orn == 'tr':   # short trill, then held
        return [(p, G, 0), (up(p), G, 1)] * 3 + [(p, d - 6 * G, 0)]
    if orn == 't':    # mordent at the start, turn at the end
        return [(p, G, 0), (up(p), G, 1), (p, d - 2 * G - 4 * G, 0),
                (up(p), G, 1), (p, G, 1), (dn(p), G, 1), (p, G, 1)]
    return [(p, d, 0)]


mel = Part('Melody', 0, 21, 114, 64)          # accordion
pos = 0.0
flat = []
for bar in MEL:
    for item in bar:
        name, d = item[0], item[1]
        orn = item[2] if len(item) > 2 else None
        if name != 'r':
            for p, dd, o in expand(P(name), d, orn):
                flat.append((pos, dd, p, o, d))
                pos += dd
        else:
            pos += d
for i, (s, d, p, o, full) in enumerate(flat):
    bar = min(23, int(s // 4))
    inbar = s - 4 * bar
    v = 92 * DYN[bar] + (p - 74) * 0.5
    if abs(inbar) < 1e-6:
        v += 7
    elif abs(inbar - 2) < 1e-6:
        v += 4
    elif abs(inbar % 1) > 1e-6:
        v -= 3
    if o:
        v -= 9
    v += random.uniform(-2, 2)
    nxt = flat[i + 1] if i + 1 < len(flat) else None
    gap = 40 if (nxt and nxt[2] == p and abs(nxt[0] - (s + d)) < 1e-6) else 6
    shift = 0 if (s == 0 or o or d <= G) else random.randint(0, 9)
    mel.note(s, d, p, v, gap=gap, shift=shift)
    if d >= 1.0:
        mel.swell(s, d, 100, 122, 90 if d < 2.4 else 74)
    elif not o and d > G:
        mel.cc(s, 11, 108)

# ---------------------------------------------------------------- violin
VLN = [
    [('A4', 4)],
    [('A4', 2), ('F4', 2)],
    [('Bb4', 2), ('A4', 2)],
    [('G4', 1), ('E4', 2.5), ('r', .5)],
    [('E4', 4)],
    [('F4', 2), ('E4', 2)],
    [('F4', 2), ('G4', 2)],
    [('G4', 2), ('E4', 1.5), ('r', .5)],
    [('E4', 2), ('C#5', 1), ('D5', .5), ('E5', .5)],
    [('D5', .5), ('C#5', .5), ('Bb4', .5), ('C#5', .5), ('D5', .5), ('C#5', 1.5)],
    [('D5', 1), ('C#5', .5), ('Bb4', .5), ('A4', 1), ('C#5', .5), ('A4', .5)],
    [('Bb4', 1), ('G4', 1), ('E4', 1.5), ('r', .5)],
    [('C#5', .5), ('D5', .5), ('E5', 1), ('F5', 2)],
    [('G5', .5), ('F5', .5), ('E5', .5), ('D5', .5), ('C#5', 1), ('D5', .5), ('E5', .5)],
    [('D5', 1.5), ('C#5', .5), ('Bb4', .5), ('C#5', .5), ('D5', .5), ('Bb4', .5)],
    [('A4', .5), ('Bb4', .5), ('C#5', 2.5), ('r', .5)],
    [('F5', 1.5), ('E5', .25), ('D5', .25), ('C#5', 1), ('Bb4', .5), ('C#5', .5)],
    [('D5', .75), ('C#5', .25), ('Bb4', .5), ('A4', .5), ('Bb4', 1.5), ('C#5', .5)],
    [('A4', 1), ('G4', .5), ('A4', .5), ('Bb4', .5), ('A4', .5), ('G4', 1)],
    [('F4', 1), ('E4', 2.5), ('r', .5)],
    [('C#5', 1.5), ('D5', .5), ('D5', .5), ('C#5', .5), ('Bb4', 1)],
    [('A4', 2), ('F4', 2)],
    [('Bb4', 2), ('A4', 1), ('G4', .5), ('A4', .5)],
    [('Bb4', .5), ('G4', .5), ('E4', 3.5)],
]
VL_LEVEL = [56] * 4 + [48] * 4 + [66] * 4 + [76] * 4 + [76, 74, 70, 62] + [66, 62, 60, 54]
vln = Part('Violin', 1, 40, 86, 42)
vln.cc(0, 1, 28)
pos = 0.0
for b, bar in enumerate(VLN):
    first = True
    for name, d in bar:
        if name != 'r':
            p = P(name)
            vln.note(pos, d, p, VL_LEVEL[b] + random.uniform(-3, 3), gap=10,
                     shift=0 if pos == 0 else random.randint(0, 12))
            if d >= 1.5:
                vln.swell(pos, d, 82, 112, 78)
            else:
                vln.cc(pos, 11, 100)
            if first and b >= 8 and b % 2 == 0:   # slide into phrase starts
                vln.slide(pos + 0.01)
        first = False
        pos += d

# ---------------------------------------------------------------- clarinet
cl = Part('Clarinet', 2, 71, 82, 88)
CLAR = {  # bar index -> [(rel_start, name, dur, vel)]
    3:  [(2.0, 'C#5', .25, 74), (2.25, 'D5', .25, 76), (2.5, 'E5', .5, 80), (3.0, 'F5', .25, 80),
         (3.25, 'E5', .25, 76), (3.5, 'D5', .25, 72), (3.75, 'C#5', .25, 68)],
    7:  [(2.0, 'E5', .75, 78), (2.75, 'D5', .25, 72), (3.0, 'C#5', .25, 72), (3.25, 'Bb4', .25, 70),
         (3.5, 'C#5', .5, 68)],
    11: [(2.0, 'A4', .25, 72), (2.25, 'C#5', .25, 74), (2.5, 'D5', .25, 76), (2.75, 'E5', .25, 78),
         (3.0, 'F5', .5, 82), (3.5, 'E5', .25, 78), (3.75, 'D5', .25, 76)],
    12: [(0, 'G4', 2, 52), (2, 'F4', 2, 52)],
    13: [(0, 'Bb4', 2, 54), (2, 'A4', 2, 54)],
    14: [(0, 'A4', 2, 54), (2, 'G4', 2, 52)],
    15: [(0, 'A4', 2, 52), (2.0, 'C#5', .25, 78), (2.25, 'E5', .25, 80), (2.5, 'F5', .25, 82),
         (2.75, 'G5', .25, 84), (3.0, 'A5', .25, 88), (3.25, 'G5', .25, 82), (3.5, 'F5', .25, 80),
         (3.75, 'G5', .25, 82)],
    16: [(0, 'A4', 2, 54), (2, 'G4', 2, 52)],
    17: [(0, 'F4', 2, 52), (2, 'G4', 2, 52)],
    18: [(0, 'E4', 2, 50), (2, 'D4', 2, 50)],
    19: [(0, 'D4', 1, 50), (1, 'C#4', 1, 50), (2.0, 'C#5', .5, 74), (2.5, 'D5', .25, 74),
         (2.75, 'E5', .25, 76), (3.0, 'F5', .5, 80), (3.5, 'E5', .25, 76), (3.75, 'D5', .25, 72)],
    20: [(0, 'E4', 4, 48)],
    21: [(0, 'F4', 4, 48)],
    22: [(0, 'D4', 2, 48), (2, 'E4', 2, 48)],
    23: [(0, 'D4', 1, 48), (2.0, 'E5', .5, 70), (2.5, 'D5', .5, 66), (3.0, 'C#5', 1.5, 62)],
}
for b, notes in CLAR.items():
    for rel, name, d, v in notes:
        s = 4 * b + rel
        cl.note(s, d, P(name), v + random.uniform(-2, 2), gap=8,
                shift=0 if d < .5 else random.randint(0, 8))
        if d >= 1.5:
            cl.swell(s, d, 84, 106, 80)
        else:
            cl.cc(s, 11, 104)
    if b in (3, 7, 11, 15, 19):  # scoop into the first note of each fill
        cl.slide(4 * b + 2.0 + 0.01, depth=-2400, length=0.12)

# ---------------------------------------------------------------- guitar + bass
gtr = Part('Guitar', 3, 24, 92, 74)
bas = Part('Bass', 4, 32, 104, 60, rev=35)


def strum(start, tones, vel, dur, spread=7):
    for i, t in enumerate(tones):
        gtr.note(start, dur, t, vel - 2 * (len(tones) - 1 - i) + random.uniform(-2, 2),
                 gap=20, shift=i * spread + (0 if start == 0 else random.randint(0, 4)))


def pluck(start, pitch, vel, dur):
    gtr.note(start, dur, pitch, vel + random.uniform(-2, 2), gap=10,
             shift=0 if start == 0 else random.randint(0, 5))


APPROACH = {0: 37, 5: 37, 9: 37, 15: 37, 20: 37}   # C#2 leading into Dm

for b, segs in enumerate(CHART):
    k = DYN[b]
    arp = b < 4                       # intro: pure arpeggio
    last = b == 23
    rel = 0.0
    for name, ln in segs:
        c = CH[name]
        s = 4 * b + rel
        strong = rel == 0
        # ---- bass
        if last and rel > 0:
            bas.note(s, END - s, c['root'], 84 * k, gap=0)
        elif ln == 4:
            bas.note(s, 1.9, c['root'], 96 * k)
            short = b in APPROACH
            bas.note(s + 2, 1.45 if short else 1.8, c['alt'], 84 * k)
            if short:
                bas.note(s + 3.5, .5, APPROACH[b], 74 * k)
        elif ln == 3:
            bas.note(s, 1.9, c['root'], 86 * k)
            bas.note(s + 2, .95, c['alt'], 76 * k)
        elif ln == 2:
            bas.note(s, 1.85, c['root'], (96 if strong else 86) * k)
        else:
            bas.note(s, .95, c['root'], 96 * k)
        # ---- guitar
        t = c['tones']
        if last and rel > 0:          # final rolled chord, let ring
            pluck(s, c['g_root'], 70 * k, END - s)
            strum(s, t, 62 * k, END - s, spread=38)
        elif ln == 1:
            pluck(s, c['g_root'], 78 * k, .95)
            strum(s, t[-3:], 58 * k, .9)
            pluck(s + .5, t[1], 44 * k, .45)
        else:
            off = 0.0
            while off < ln - 1e-6:
                on_beat = abs(off % 1) < 1e-6
                bar_pos = rel + off
                if off == 0:
                    pluck(s, c['g_root'], (80 if strong else 72) * k, min(ln, 2) * .95)
                    if ln == 3:       # chord arrives on beat 2: mark it
                        strum(s, t[-3:], 56 * k, .9)
                elif abs(bar_pos - 2) < 1e-6:
                    pluck(s + off, c['g_alt'], 70 * k, 1.8)
                elif on_beat:
                    if arp:
                        pluck(s + off, t[1], 54 * k, 1.4)
                    else:
                        strum(s + off, t[-3:], 58 * k, .9)
                else:
                    idx = 0 if (off % 2) < 1 else (2 if arp else 1)
                    pluck(s + off, t[min(idx, len(t) - 1)], 44 * k, .95 if arp else .48)
                off += .5
        rel += ln

# ---------------------------------------------------------------- write
mid = mido.MidiFile(type=1, ticks_per_beat=TPQ)
cond = mido.MidiTrack()
cond.append(mido.MetaMessage('track_name', name='Sevdalinka', time=0))
cond.append(mido.MetaMessage('time_signature', numerator=4, denominator=4,
                             clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
cond.append(mido.MetaMessage('end_of_track', time=int(round(END * TPQ))))
mid.tracks.append(cond)
for part in (mel, vln, cl, gtr, bas):
    mid.tracks.append(part.track())
mid.save('out.mid')
print('saved', mid.length)
