import collections
import mido
import pretty_midi

mid = mido.MidiFile('out.mid')
print('type', mid.type, 'tpq', mid.ticks_per_beat, 'len s', round(mid.length, 2))
for i, tr in enumerate(mid.tracks):
    head = [m for m in tr[:6] if m.is_meta or m.type == 'program_change']
    print(i, repr(tr.name), len(tr), head)

BAR, E = 1200, 240
mel = [t for t in mid.tracks if t.name == 'Melody'][0]
now, on, notes = 0, {}, []
for m in mel:
    now += m.time
    if m.type == 'note_on' and m.velocity:
        on[m.note] = (now, m.velocity)
    elif m.type in ('note_off', 'note_on') and m.note in on:
        s, v = on.pop(m.note)
        notes.append((s, now, m.note, v))
notes.sort()
print('melody notes', len(notes), 'first onset', notes[0][0], 'last pitch', notes[-1][2],
      'end tick', notes[-1][1], 'bars', notes[-1][1] / BAR)
print('out of scale:', [n for n in notes if n[2] % 12 not in {7, 9, 11, 0, 2, 4, 5}])
print('range', min(n[2] for n in notes), max(n[2] for n in notes))
print('overlaps:', sum(1 for a, b in zip(notes, notes[1:]) if a[1] > b[0]))
orn = [n for n in notes if n[1] - n[0] <= 60]
print('ornament notes', len(orn), 'main notes', len(notes) - len(orn))
acc = collections.Counter()
for s, e, p, v in notes:
    if e - s > 60:
        assert s % 120 == 0, s
    if e - s > 60 and s % E == 0:
        acc[(s % BAR) // E] += v
print('melody velocity mass per eighth position', sorted(acc.items()))
# repeat check: bars 1-8 == bars 9-16 etc.
def sect(k):
    return [(s - k * 8 * BAR, e - k * 8 * BAR, p) for s, e, p, _ in notes
            if k * 8 * BAR <= s < (k + 1) * 8 * BAR]
for k in range(0, 12, 2):
    a, b = sect(k), sect(k + 1)
    print('section', k, 'main-note repeat equal:',
          [x for x in a if x[1] - x[0] > 60] == [x for x in b if x[1] - x[0] > 60])

pm = pretty_midi.PrettyMIDI('out.mid')
print('pm end', round(pm.get_end_time(), 2), 'tempo', pm.get_tempo_changes(),
      'ts', pm.time_signature_changes)
for ins in pm.instruments:
    print(ins.name, ins.program, ins.is_drum, len(ins.notes))

cnt = collections.Counter(); vel = collections.defaultdict(list); dur = collections.defaultdict(list)
for s, e, p, v in notes:
    if e - s > 60 and s % E == 0:
        k = (s % BAR) // E; cnt[k] += 1; vel[k].append(v); dur[k].append(e - s)
for k in sorted(cnt):
    print('pos', k, 'onsets', cnt[k], 'mean vel', round(sum(vel[k]) / len(vel[k]), 1),
          'mean dur', round(sum(dur[k]) / len(dur[k])))
mains = [n for n in notes if n[1] - n[0] > 60]
iv = collections.Counter(abs(b[2] - a[2]) for a, b in zip(mains, mains[1:]))
print('main-note interval histogram (semitones)', sorted(iv.items()))
exact = all(sect(k) == sect(k + 1) for k in range(0, 12, 2))
print('repeats identical incl. ornaments (except last held note):', exact)
