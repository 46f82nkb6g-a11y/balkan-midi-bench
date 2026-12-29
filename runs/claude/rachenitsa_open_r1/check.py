#!/usr/bin/env python
"""Sanity-check out.mid against the output contract."""
import collections

import mido
import pretty_midi

mid = mido.MidiFile('out.mid')
print('type', mid.type, 'tpq', mid.ticks_per_beat, 'length %.2f s' % mid.length)
for i, tr in enumerate(mid.tracks):
    t = 0
    first = {}
    for m in tr:
        t += m.time
        if m.type in ('time_signature', 'set_tempo', 'program_change', 'key_signature'):
            print(' ', i, tr.name, 'tick', t, m)
        if m.type == 'note_on' and m.velocity and 'note' not in first:
            first['note'] = t
    print('track', i, repr(tr.name), 'first note tick', first.get('note'))

pm = pretty_midi.PrettyMIDI('out.mid')
print('end %.2f s' % pm.get_end_time(), 'bars', pm.get_end_time() / (7 * 0.5 * 60 / 232))
E = 240
mel = [tr for tr in mid.tracks if tr.name == 'Melody'][0]
t, on, notes = 0, {}, []
for m in mel:
    t += m.time
    if m.type == 'note_on' and m.velocity:
        assert not on, ('overlap', t, on)
        on[m.note] = (t, m.velocity)
    elif m.type in ('note_off', 'note_on') and m.note in on:
        s, v = on.pop(m.note)
        notes.append((s, t - s, m.note, v))
print('melody notes', len(notes), 'ornament notes', sum(1 for n in notes if n[1] < 100),
      'range', min(n[2] for n in notes), max(n[2] for n in notes))
pos = collections.Counter()
velsum = collections.defaultdict(list)
dursum = collections.defaultdict(list)
for s, d, p, v in notes:
    if d >= 100:
        k = round((s % (7 * E)) / E) % 7
        pos[k] += 1
        velsum[k].append(v)
        dursum[k].append(d / E)
for k in range(7):
    print(' pos', k, 'onsets', pos[k], 'mean vel %.0f' % (sum(velsum[k]) / len(velsum[k])),
          'mean dur %.2f' % (sum(dursum[k]) / len(dursum[k])))
pc = collections.Counter()
for s, d, p, v in notes:
    pc[p % 12] += d
tot = sum(pc.values())
names = 'C C# D Eb E F F# G G# A Bb B'.split()
print(' pitch-class share:', {names[k]: round(v / tot, 3) for k, v in sorted(pc.items())})
print(' last note', notes[-1])
iv = collections.Counter(abs(b[2] - a[2]) for a, b in zip(notes, notes[1:]))
print(' intervals', sorted(iv.items()))
