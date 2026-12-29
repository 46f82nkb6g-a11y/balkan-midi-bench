"""Sanity checks on out.mid against the output contract."""
import collections

import mido
import pretty_midi

mid = mido.MidiFile('out.mid')
print('type', mid.type, 'tpq', mid.ticks_per_beat, 'length_s', round(mid.length, 2))
for i, tr in enumerate(mid.tracks):
    t = 0
    first = []
    progs, chans, n = set(), set(), 0
    for m in tr:
        t += m.time
        if m.is_meta and m.type in ('time_signature', 'set_tempo'):
            first.append((t, m.type, m.dict()))
        if m.type == 'program_change':
            progs.add((t, m.program))
        if m.type == 'note_on' and m.velocity:
            n += 1
            chans.add(m.channel + 1)
    print(i, repr(tr.name), 'notes', n, 'chan', chans, 'prog@tick', progs, first)

BAR = 9 * 240
names = 'C Db D Eb E F F# G Ab A Bb B'.split()
mel = next(t for t in mid.tracks if t.name == 'Melody')
t, on, pcs, pos, notes = 0, {}, collections.Counter(), collections.Counter(), []
for m in mel:
    t += m.time
    if m.type == 'note_on' and m.velocity:
        on[m.note] = (t, m.velocity)
    elif m.type in ('note_off', 'note_on') and m.note in on:
        s, v = on.pop(m.note)
        notes.append((s, t - s, m.note, v))
        pcs[names[m.note % 12]] += t - s
        pos[(s % BAR) // 240] += v
print('melody notes', len(notes), 'range', min(n[2] for n in notes), max(n[2] for n in notes))
print('first melody onset tick', notes[0][0], 'last note', names[notes[-1][2] % 12])
tot = sum(pcs.values())
print('pc share', {k: round(v / tot, 3) for k, v in pcs.most_common()})
print('melody velocity mass per eighth', [pos[i] for i in range(9)])
g = collections.defaultdict(list)
for s_, d_, p_, v_ in notes:
    if s_ % 240 == 0:
        g[(s_ % BAR) // 240].append((v_, d_))
print('melody on-grid: count / mean vel / mean dur per eighth')
for i in range(9):
    print('   ', i, len(g[i]), round(sum(v for v, _ in g[i]) / len(g[i]), 1), round(sum(d for _, d in g[i]) / len(g[i])))
ov = sum(1 for a, b in zip(notes, notes[1:]) if a[0] + a[1] > b[0])
iv = collections.Counter(abs(b[2] - a[2]) for a, b in zip(notes, notes[1:]))
print('overlaps', ov, 'intervals', sorted(iv.items()))
print('short ornament notes (<=80 ticks)', sum(1 for n in notes if n[1] <= 80))

allpos = collections.Counter()
for tr in mid.tracks:
    t = 0
    for m in tr:
        t += m.time
        if m.type == 'note_on' and m.velocity and t % 240 == 0:
            allpos[(t % BAR) // 240] += m.velocity
print('all-parts velocity mass per eighth', [allpos[i] for i in range(9)])

pm = pretty_midi.PrettyMIDI('out.mid')
print('pm end', round(pm.get_end_time(), 2), 'ts', pm.time_signature_changes, 'tempo', pm.get_tempo_changes())
print('bars', pm.get_end_time() / (4.5 * 60 / 152))
for ins in pm.instruments:
    print(' ', ins.name, ins.program, 'drum' if ins.is_drum else '', len(ins.notes), 'bends', len(ins.pitch_bends))
