import mido, pretty_midi, numpy as np

m = mido.MidiFile('out.mid')
print('type', m.type, 'tpb', m.ticks_per_beat, 'length', round(m.length, 2))
for i, tr in enumerate(m.tracks):
    print(i, repr(tr.name), [str(x) for x in tr[:4]])
pm = pretty_midi.PrettyMIDI('out.mid')
print('tempo', pm.get_tempo_changes(), 'ts', pm.time_signature_changes, 'end', round(pm.get_end_time(), 2))
bar = 4 * 60 / 126
print('bars', pm.get_end_time() / bar)
SCALE = {7, 8, 11, 0, 2, 3, 5}
for ins in pm.instruments:
    notes = sorted(ins.notes, key=lambda n: n.start)
    pcs = sorted({n.pitch % 12 for n in notes})
    print(ins.name, 'prog', ins.program, 'drum', ins.is_drum, 'n', len(notes),
          'range', min(n.pitch for n in notes), max(n.pitch for n in notes),
          'in-scale', ins.is_drum or set(pcs) <= SCALE, 'first', round(notes[0].start, 3))
    e8 = bar / 8
    cnt, vel = np.zeros(8), np.zeros(8)
    for n in notes:
        k = (pm.time_to_tick(n.start) // 240) % 8
        cnt[k] += 1
        vel[k] += n.velocity
    print('   count/8th', cnt.astype(int), ' velsum', vel.astype(int))
    if ins.name == 'Melody':
        ov = sum(1 for a, b in zip(notes, notes[1:]) if b.start < a.end - 1e-6)
        short = sum(1 for n in notes if n.end - n.start < 0.07)
        print('   overlaps', ov, 'short', short, 'ratio', round(short / len(notes), 2),
              'last', pretty_midi.note_number_to_name(notes[-1].pitch))
        q = [(round(n.start / (bar / 16), 2), n.pitch) for n in notes]
        a1 = [(round(s, 2), p) for s, p in q if s < 128]
        a2 = [(round(s - 128, 2), p) for s, p in q if 128 <= s < 256]
        b1 = [(round(s - 256, 2), p) for s, p in q if 256 <= s < 384]
        b2 = [(round(s - 384, 2), p) for s, p in q if s >= 384]
        print('   A repeated', a1 == a2, 'B repeated', b1 == b2, 'A!=B', a1 != b1)
        iv = np.abs(np.diff([n.pitch for n in notes]))
        print('   steps<=3', round(float(np.mean(iv <= 3)), 2), 'max leap', iv.max())
