import mido, pretty_midi, numpy as np, collections
m = mido.MidiFile('out.mid')
print('type', m.type, 'tpq', m.ticks_per_beat, 'length', round(m.length, 2))
for i, t in enumerate(m.tracks):
    names = [x.name for x in t if x.type == 'track_name']
    progs = [(x.channel, x.program) for x in t if x.type == 'program_change']
    chans = sorted({x.channel for x in t if x.type == 'note_on'})
    print(i, names, 'prog', progs, 'chan', chans, 'notes', sum(1 for x in t if x.type == 'note_on'))
print('first meta:', [(x.type, x.time) for x in m.tracks[0][:3]])
E = 240; BAR = 9 * E
# absolute events
def notes_of(tr):
    t = 0; on = {}; out = []
    for x in tr:
        t += x.time
        if x.type == 'note_on' and x.velocity > 0: on[x.note] = (t, x.velocity)
        elif x.type in ('note_off', 'note_on') and x.note in on:
            s, v = on.pop(x.note); out.append((s, t, x.note, v))
    return sorted(out)
mel = notes_of(m.tracks[1])
print('melody first onset tick', mel[0][0], 'last end bar', mel[-1][1] / BAR)
ov = sum(1 for a, b in zip(mel, mel[1:]) if a[1] > b[0])
print('melody overlaps', ov, 'notes', len(mel), 'range', min(n[2] for n in mel), max(n[2] for n in mel))
# pitch classes by duration
names = ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
pc = collections.Counter()
for s, e, p, v in mel: pc[names[p % 12]] += (e - s)
tot = sum(pc.values()); print('melody pc share', {k: round(v / tot, 3) for k, v in pc.most_common()})
# accent profile per eighth position
for label, trs in (('melody', [1]), ('all', range(1, len(m.tracks)))):
    w = np.zeros(18); c = np.zeros(18)
    for ti in trs:
        for s, e, p, v in notes_of(m.tracks[ti]):
            k = int(round((s % BAR) / 120)) % 18
            w[k] += v; c[k] += 1
    print(label, 'vel-sum per 8th', [int(w[2*i] + 0) for i in range(9)])
    print(label, 'onsets per 8th ', [int(c[2*i]) for i in range(9)], 'off-8th', int(c[1::2].sum()))
short = sum(1 for s, e, p, v in mel if e - s <= 100)
print('ornamental short notes (<=100 ticks):', short)
iv = collections.Counter(abs(b[2] - a[2]) for a, b in zip(mel, mel[1:]))
print('interval hist', sorted(iv.items()))
pm = pretty_midi.PrettyMIDI('out.mid')
print('pm end', round(pm.get_end_time(), 2), [(i.name, i.program, i.is_drum, len(i.notes)) for i in pm.instruments])
print('ts', pm.time_signature_changes, 'tempo', pm.get_tempo_changes())
print('downbeats', len(pm.get_downbeats()))
allnotes = [n for t in m.tracks[1:] for n in notes_of(t)]
print('max end tick', max(n[1] for n in allnotes), 'bars', max(n[1] for n in allnotes) / BAR)
