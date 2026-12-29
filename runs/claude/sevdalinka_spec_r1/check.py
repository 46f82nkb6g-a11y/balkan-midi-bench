"""Sanity checks on out.mid against the brief."""
import collections
import mido
import pretty_midi

PCN = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
SCALE = {9, 10, 1, 2, 4, 5, 7}

mid = mido.MidiFile('out.mid')
print('type', mid.type, 'tpb', mid.ticks_per_beat, 'length %.3f s' % mid.length)
for i, tr in enumerate(mid.tracks):
    head = [m for m in tr if m.is_meta or m.type == 'program_change'][:4]
    print(i, repr(tr.name), [str(m) for m in head])
t0 = [m for m in mid.tracks[0] if m.time == 0 and m.is_meta]
print('meta at tick 0:', [m.type for m in t0])
print('tempo bpm:', [mido.tempo2bpm(m.tempo) for tr in mid.tracks for m in tr if m.type == 'set_tempo'])
print('channels:', sorted({m.channel for tr in mid.tracks for m in tr if not m.is_meta}))

pm = pretty_midi.PrettyMIDI('out.mid')
bar = 4 * 60 / 66
print('end %.3f s, bars %.2f' % (pm.get_end_time(), pm.get_end_time() / bar))
for ins in pm.instruments:
    notes = sorted(ins.notes, key=lambda n: n.start)
    pcs = collections.Counter()
    for n in notes:
        pcs[n.pitch % 12] += n.end - n.start
    out = {PCN[k]: round(v, 1) for k, v in pcs.items() if k not in SCALE}
    print(f'{ins.name!r} prog {ins.program} drum {ins.is_drum} notes {len(notes)} '
          f'range {min(n.pitch for n in notes)}-{max(n.pitch for n in notes)} '
          f'first {notes[0].start:.3f} last {PCN[notes[-1].pitch % 12]} out-of-scale {out}')
    print('   seconds per pitch class:',
          {PCN[k]: round(v, 1) for k, v in sorted(pcs.items(), key=lambda kv: -kv[1])})
    eighth = 60 / 66 / 2
    cnt, wt = [0] * 8, [0.0] * 8
    for n in notes:
        slot = int(round(n.start / eighth - 1e-6 + 0.0)) % 8 if False else int(n.start / eighth + 1e-6) % 8
        cnt[slot] += 1
        wt[slot] += n.velocity
    print('   onsets per eighth slot:', cnt, 'velocity sum:', [int(w) for w in wt])
    if ins.name == 'Melody':
        short = [n for n in notes if n.end - n.start < 0.1]
        print('   ornament notes (<100 ms):', len(short), 'of', len(notes))
        overlap = sum(1 for a, b in zip(notes, notes[1:]) if b.start < a.end - 1e-6)
        print('   overlapping notes:', overlap)
        steps = collections.Counter(abs(b.pitch - a.pitch) for a, b in zip(notes, notes[1:]))
        print('   interval histogram (semitones):', dict(sorted(steps.items())))
