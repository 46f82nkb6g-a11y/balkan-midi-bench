import mido, pretty_midi, numpy as np

mid = mido.MidiFile('out.mid')
print('type', mid.type, 'tpb', mid.ticks_per_beat, 'len', round(mid.length, 2))
for i, tr in enumerate(mid.tracks):
    head = [m for m in tr[:6] if m.is_meta or m.type == 'program_change']
    print(i, tr.name, [(m.type, m.time, getattr(m, 'program', getattr(m, 'tempo', ''))) for m in head])

pm = pretty_midi.PrettyMIDI('out.mid')
print('end', round(pm.get_end_time(), 2), 'tempo', pm.get_tempo_changes(), 'ts', pm.time_signature_changes)
bar = 2 * 60 / 152
print('bars', pm.get_end_time() / bar)
for ins in pm.instruments:
    print(ins.name, ins.program, ins.is_drum, len(ins.notes))

mel = [i for i in pm.instruments if i.name == 'Melody'][0]
ns = sorted(mel.notes, key=lambda n: n.start)
print('first onset', ns[0].start, 'last pitch', ns[-1].pitch, pretty_midi.note_number_to_name(ns[-1].pitch))
print('range', min(n.pitch for n in ns), max(n.pitch for n in ns))
pcs = {n.pitch % 12 for n in ns}
print('pcs outside D major:', pcs - {2, 4, 6, 7, 9, 11, 1})
print('overlaps', sum(1 for a, b in zip(ns, ns[1:]) if a.end > b.start + 1e-6))
short = [n for n in ns if n.end - n.start < 0.06]
print('ornament notes', len(short), 'of', len(ns))

# key estimate (Krumhansl-Schmuckler, duration weighted)
h = np.zeros(12)
for n in ns:
    h[n.pitch % 12] += n.end - n.start
maj = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
mnr = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
names = 'C C# D D# E F F# G G# A A# B'.split()
sc = []
for k in range(12):
    sc.append((np.corrcoef(h, np.roll(maj, k))[0, 1], names[k] + ' maj'))
    sc.append((np.corrcoef(h, np.roll(mnr, k))[0, 1], names[k] + ' min'))
print('key', sorted(sc, reverse=True)[:3])

# accent profile per eighth position
e8 = 60 / 152 / 2
for label, group in [('melody', [mel]), ('accomp', [i for i in pm.instruments if i.name != 'Melody']),
                     ('accomp-no-drums', [i for i in pm.instruments if i.name != 'Melody' and not i.is_drum])]:
    s = np.zeros(4); c = np.zeros(4)
    for ins in group:
        for n in ins.notes:
            q = n.start / e8
            if abs(q - round(q)) < 0.05:
                s[int(round(q)) % 4] += n.velocity; c[int(round(q)) % 4] += 1
    print(label, 'vel sum', s.astype(int), 'count', c.astype(int), 'mean', (s / np.maximum(c, 1)).round(1))

# repeats: compare bars of section k with k+1
def barnotes(b):
    return [(round((n.start - b * bar) / bar, 3), n.pitch) for n in ns if b * bar - 1e-6 <= n.start < (b + 1) * bar - 1e-6]
secs = [[barnotes(s * 8 + b) for b in range(8)] for s in range(10)]
print('repeat equal', [secs[i] == secs[i + 1] for i in range(0, 10, 2)])
iv = np.diff([n.pitch for n in ns])
print('intervals: step', np.mean(np.abs(iv) <= 2).round(2), 'third', np.mean((np.abs(iv) > 2) & (np.abs(iv) <= 4)).round(2),
      'larger', np.mean(np.abs(iv) > 4).round(2))
