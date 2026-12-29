"""Sanity checks for out.mid against the brief."""
import mido
import numpy as np
import pretty_midi

mid = mido.MidiFile('out.mid')
print('type', mid.type, 'ppq', mid.ticks_per_beat, 'tracks', [t.name for t in mid.tracks])
print('length s (mido):', round(mid.length, 3))
for tr in mid.tracks:
    t = 0
    for m in tr:
        t += m.time
        if m.type in ('set_tempo', 'time_signature', 'program_change'):
            print(' ', tr.name, 'tick', t, m)

pm = pretty_midi.PrettyMIDI('out.mid')
print('end time (pretty_midi):', round(pm.get_end_time(), 3))
print('tempo:', pm.get_tempo_changes())
bar = 4 * 60 / 126
print('bars:', pm.get_end_time() / bar)
SCALE = {7, 8, 11, 0, 2, 3, 5}
eighth = 60 / 126 / 2
for inst in pm.instruments:
    notes = sorted(inst.notes, key=lambda n: n.start)
    pcs = {n.pitch % 12 for n in notes}
    prof_v = np.zeros(8)
    prof_c = np.zeros(8)
    for n in notes:
        slot = int(round(n.start / eighth)) % 8
        prof_v[slot] += n.velocity
        prof_c[slot] += 1
    print(f'{inst.name!r} prog={inst.program} drum={inst.is_drum} notes={len(notes)} '
          f'range={min(n.pitch for n in notes)}-{max(n.pitch for n in notes)} '
          f'first={notes[0].start:.3f}')
    if not inst.is_drum:
        print('   in scale:', pcs <= SCALE, sorted(pcs))
    print('   vel profile :', (prof_v / prof_v.sum()).round(3))
    print('   count profile:', prof_c.astype(int))
    if inst.name == 'Melody':
        durs = np.array([n.end - n.start for n in notes])
        short = durs < 0.07
        print('   ornament strokes (<70 ms):', int(short.sum()), 'of', len(notes))
        print('   last note pitch:', notes[-1].pitch, pretty_midi.note_number_to_name(notes[-1].pitch),
              'ends', round(notes[-1].end, 3))
        # overlaps (monophony)
        ov = sum(1 for a, b in zip(notes, notes[1:]) if b.start < a.end - 1e-6)
        print('   overlaps:', ov)
        w = np.zeros(12)
        for n in notes:
            w[n.pitch % 12] += n.end - n.start
        names = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
        print('   pc duration:', {names[i]: round(w[i], 1) for i in np.argsort(-w) if w[i] > 0})
        iv = np.abs(np.diff([n.pitch for n in notes]))
        print('   steps<=3 st:', round(float((iv <= 3).mean()), 3), 'max leap', int(iv.max()))
        # AABB repeat check on bar contents
        def barsig(b):
            return [(round((n.start - b * bar) / eighth * 2), n.pitch) for n in notes
                    if b * bar - 0.06 <= n.start < (b + 1) * bar - 0.06]
        print('   A repeat identical:', all(barsig(b) == barsig(b + 8) for b in range(8)),
              ' B repeat identical:', all(barsig(b) == barsig(b + 8) for b in range(16, 24)))

# accompaniment (non-melody) combined profile
acc = np.zeros(8)
for inst in pm.instruments:
    if inst.name != 'Melody':
        for n in inst.notes:
            acc[int(round(n.start / eighth)) % 8] += n.velocity
print('accompaniment vel profile:', (acc / acc.sum()).round(3))
