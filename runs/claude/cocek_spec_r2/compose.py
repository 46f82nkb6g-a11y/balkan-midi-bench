"""Original Romani brass-band cocek in G hijaz, 4/4 grouped 3+3+2, q = 126.

Writes out.mid (type 1): conductor, Melody (trumpet), Tuba, Horns, Drums.
"""
import mido

PPQ = 480
S = PPQ // 4            # one sixteenth
E = PPQ // 2            # one eighth
BAR = 4 * PPQ
BPM = 126
ORN = 48                # length of a grace / mordent stroke (~48 ms)

SCALE = {7, 8, 11, 0, 2, 3, 5}          # G Ab B C D Eb F
P = {'F4': 65, 'G4': 67, 'Ab4': 68, 'B4': 71, 'C5': 72, 'D5': 74,
     'Eb5': 75, 'F5': 77, 'G5': 79, 'Ab5': 80}


def up(p):
    p += 1
    while p % 12 not in SCALE:
        p += 1
    return p


def down(p):
    p -= 1
    while p % 12 not in SCALE:
        p -= 1
    return p


# ---------------------------------------------------------------- melody
# (start in sixteenths, length in sixteenths, pitch, ornament)
# ornaments: g+ / g- grace from the upper / lower neighbour (before the beat),
#            m+ / m- upper / lower mordent (on the beat), t short trill
def n(s, d, p, o=None):
    return (s, d, P[p], o)


A1 = [n(0, 4, 'G4', 'm+'), n(4, 2, 'Ab4'), n(6, 4, 'B4', 'g+'), n(10, 2, 'C5'), n(12, 4, 'D5', 'g+')]
A2 = [n(0, 2, 'Eb5'), n(2, 2, 'D5'), n(4, 2, 'C5'), n(6, 4, 'D5', 'm+'), n(10, 2, 'C5'), n(12, 4, 'B4', 'g+')]
A3 = [n(0, 4, 'B4', 'g+'), n(4, 2, 'Ab4'), n(6, 4, 'G4', 'm+'), n(10, 2, 'Ab4'), n(12, 4, 'B4')]
A4 = [n(0, 2, 'C5', 'g+'), n(2, 2, 'B4'), n(4, 2, 'Ab4'), n(6, 6, 'G4', 't'), n(12, 2, 'F4'), n(14, 2, 'Ab4')]
A7 = [n(0, 4, 'C5', 'g+'), n(4, 2, 'Ab4'), n(6, 4, 'C5', 'm+'), n(10, 2, 'Ab4'), n(12, 2, 'B4'), n(14, 2, 'Ab4')]
A8 = [n(0, 4, 'G4', 'm+'), n(4, 2, 'Ab4'), n(6, 4, 'G4', 'm-'), n(10, 2, 'F4'), n(12, 4, 'G4', 'g+')]
SEC_A = [A1, A2, A3, A4, A1, A2, A7, A8]

B1 = [n(0, 2, 'D5', 'g+'), n(2, 1, 'Eb5'), n(3, 1, 'F5'), n(4, 2, 'G5'), n(6, 4, 'G5', 'm+'), n(10, 2, 'F5'), n(12, 4, 'Eb5', 'g+')]
B2 = [n(0, 2, 'D5'), n(2, 1, 'Eb5'), n(3, 1, 'D5'), n(4, 2, 'C5'), n(6, 4, 'D5', 'g+'), n(10, 2, 'Eb5'), n(12, 4, 'D5', 'm+')]
B3 = [n(0, 2, 'D5'), n(2, 1, 'Eb5'), n(3, 1, 'F5'), n(4, 2, 'G5'), n(6, 4, 'Ab5', 'm-'), n(10, 2, 'G5'), n(12, 4, 'F5', 'g+')]
B4 = [n(0, 2, 'Eb5', 'g+'), n(2, 1, 'D5'), n(3, 1, 'C5'), n(4, 2, 'B4'), n(6, 4, 'C5'), n(10, 2, 'Eb5'), n(12, 4, 'D5', 'm+')]
B7 = ([n(0, 1, 'Eb5', 'g+')] +
      [n(i + 1, 1, p) for i, p in enumerate(
          ['D5', 'C5', 'D5', 'C5', 'B4', 'C5', 'B4', 'Ab4', 'B4', 'Ab4', 'G4'])] +
      [n(12, 2, 'F4'), n(14, 2, 'Ab4')])
SEC_B = [B1, B2, B3, B4, B1, B2, B7, A8]

# chords per 3+3+2 group
CH_A = [('G', 'G', 'G'), ('Cm', 'G', 'G'), ('G', 'G', 'G'), ('Fm', 'G', 'Fm'),
        ('G', 'G', 'G'), ('Cm', 'G', 'G'), ('Fm', 'Fm', 'Fm'), ('G', 'G', 'G')]
CH_B = [('G', 'G', 'Cm'), ('G', 'G', 'G'), ('Fm', 'Fm', 'Fm'), ('Cm', 'Cm', 'G'),
        ('G', 'G', 'Cm'), ('G', 'G', 'G'), ('Cm', 'G', 'Fm'), ('G', 'G', 'G')]

FORM = [('A', SEC_A, CH_A), ('A', SEC_A, CH_A), ('B', SEC_B, CH_B), ('B', SEC_B, CH_B)]
MEL_BARS = [bar for _, sec, _ in FORM for bar in sec]
CHORDS = [c for _, _, ch in FORM for c in ch]
NBARS = len(MEL_BARS)
SECTION_OF_BAR = [name for name, sec, _ in FORM for _ in sec]

HORN = {'G': [55, 59, 62], 'Cm': [55, 60, 63], 'Fm': [56, 60, 65], 'Ab': [56, 60, 63]}
ROOT = {'G': 43, 'Cm': 48, 'Fm': 41, 'Ab': 44}
FIFTH = {'G': 38, 'Cm': 43, 'Fm': 36, 'Ab': 39}


def render_melody():
    flat = []
    for bi, bar in enumerate(MEL_BARS):
        for j, (s, d, p, o) in enumerate(bar):
            flat.append(dict(start=bi * BAR + s * S, dur=d * S, pitch=p, orn=o, pos=s,
                             bar=bi, last_in_bar=(j == len(bar) - 1)))
    out = []
    for i, x in enumerate(flat):
        nxt = flat[i + 1] if i + 1 < len(flat) else None
        st, p = x['start'], x['pitch']
        nominal_end = st + x['dur']
        if nxt is None:
            end = nominal_end
        else:
            assert nominal_end == nxt['start'], (x, nxt)
            gap = 24 if x['dur'] >= 4 * S else (34 if x['dur'] == 2 * S else 10)
            if x['last_in_bar'] and x['bar'] % 2 == 1 and x['dur'] >= 4 * S:
                gap = 110                       # breath at the end of a 2-bar phrase
            lead = ORN if nxt['orn'] in ('g+', 'g-') else 0
            end = min(nominal_end - gap, nxt['start'] - lead)
        boost = 4 if SECTION_OF_BAR[x['bar']] == 'B' else 0
        if x['pos'] == 0:
            vel = 116 + boost
        elif x['pos'] in (6, 12):
            vel = 112 + boost
        else:
            vel = (94 if x['dur'] >= 2 * S else 90) + boost
        o = x['orn']
        if o in ('g+', 'g-'):
            gp = up(p) if o == 'g+' else down(p)
            out.append((st - ORN, st, gp, 84))
            out.append((st, end, p, vel))
        elif o in ('m+', 'm-'):
            aux = up(p) if o == 'm+' else down(p)
            out.append((st, st + ORN, p, vel))
            out.append((st + ORN, st + 2 * ORN, aux, 88))
            out.append((st + 2 * ORN, end, p, vel - 10))
        elif o == 't':
            aux = up(p)
            out.append((st, st + ORN, p, vel))
            out.append((st + ORN, st + 2 * ORN, aux, 88))
            out.append((st + 2 * ORN, st + 3 * ORN, p, 96))
            out.append((st + 3 * ORN, st + 4 * ORN, aux, 88))
            out.append((st + 4 * ORN, end, p, vel - 10))
        else:
            out.append((st, end, p, vel))
    return out


def render_tuba():
    out = []
    for b, (c1, c2, c3) in enumerate(CHORDS):
        t = b * BAR
        last = b == NBARS - 1
        out.append((t, t + 3 * E - 80, ROOT[c1], 110))
        out.append((t + 3 * E, t + 6 * E - 80, ROOT[c2], 104))
        if last:
            out.append((t + 6 * E, t + BAR, ROOT['G'], 112))
            continue
        third = FIFTH[c3] if c3 == c2 else ROOT[c3]
        if b % 8 == 7:                                  # walk back up to the tonic
            out.append((t + 6 * E, t + 7 * E - 30, third, 106))
            out.append((t + 7 * E, t + 8 * E - 30, 41, 90))
        else:
            out.append((t + 6 * E, t + 8 * E - 50, third, 106))
    return out


def render_horns():
    out = []
    for b, (c1, c2, c3) in enumerate(CHORDS):
        t = b * BAR
        last = b == NBARS - 1
        plan = [(1, c1, 54), (2, c1, 60), (4, c2, 54), (5, c2, 60)]
        if not last:
            plan.append((7, c3, 58))
        for slot, ch, vel in plan:
            for p in HORN[ch]:
                out.append((t + slot * E, t + slot * E + 130, p, vel))
        if last:                                        # closing stab with the whole band
            for p in HORN['G']:
                out.append((t + 6 * E, t + BAR, p, 72))
    return out


def render_drums():
    KICK, SNARE = 36, 38
    out = []
    for b in range(NBARS):
        t = b * BAR
        last = b == NBARS - 1
        for slot, vel in ((0, 120), (3, 114), (6, 116)):
            out.append((t + slot * E, t + slot * E + 60, KICK, 124 if (last and slot == 6) else vel))
        if last:
            sn = {0: 102, 2: 48, 4: 58, 6: 106, 8: 60, 9: 70, 10: 82, 11: 94, 12: 120}
        elif b % 4 == 3:                                # roll into the next phrase
            sn = {0: 102, 2: 48, 4: 58, 6: 106, 8: 48, 10: 58, 12: 106, 13: 66, 14: 80, 15: 94}
        else:
            sn = {0: 102, 2: 48, 4: 58, 6: 106, 8: 48, 10: 58, 12: 106, 14: 62}
        for idx, vel in sn.items():
            out.append((t + idx * S, t + idx * S + 50, SNARE, vel))
    return out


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
    for st, en, p, v in notes:
        assert en > st >= 0, (name, st, en, p)
        ev.append((st, 1, p, v))
        ev.append((en, 0, p, 0))
    ev.sort(key=lambda e: (e[0], e[1]))                 # note-offs first on ties
    now = 0
    for tick, on, p, v in ev:
        tr.append(mido.Message('note_on' if on else 'note_off', channel=channel,
                               note=p, velocity=v, time=tick - now))
        now = tick
    tr.append(mido.MetaMessage('end_of_track', time=NBARS * BAR - now))
    return tr


def main():
    mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    cond = mido.MidiTrack()
    cond.append(mido.MetaMessage('track_name', name='Cocek in G hijaz', time=0))
    cond.append(mido.MetaMessage('time_signature', numerator=4, denominator=4,
                                 clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))
    cond.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
    cond.append(mido.MetaMessage('end_of_track', time=NBARS * BAR))
    mid.tracks.append(cond)
    mid.tracks.append(make_track('Melody', 0, 56, render_melody(), volume=118, pan=64))
    mid.tracks.append(make_track('Tuba', 1, 58, render_tuba(), volume=112, pan=58))
    mid.tracks.append(make_track('Horns', 2, 61, render_horns(), volume=84, pan=74))
    mid.tracks.append(make_track('Drums', 9, 0, render_drums(), volume=104))
    mid.save('out.mid')


if __name__ == '__main__':
    main()
