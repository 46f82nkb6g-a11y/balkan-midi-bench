#!/usr/bin/env python
"""Sanity checks for out.mid against the specification."""
import collections
import mido
import pretty_midi

SCALE = {2, 3, 6, 7, 9, 10, 0}
mid = mido.MidiFile('out.mid')
TPQ = mid.ticks_per_beat
E, BAR = TPQ // 2, 7 * TPQ // 2
print('type', mid.type, 'tpq', TPQ, 'tracks', [t.name for t in mid.tracks])

first = [m for m in mid.tracks[0] if m.is_meta][:4]
print('track0 head:', first)
for m in mid.tracks[0]:
    if m.type == 'set_tempo':
        print('tempo bpm', mido.tempo2bpm(m.tempo))


def notes_of(tr):
    t, on, out = 0, {}, []
    for m in tr:
        t += m.time
        if m.type == 'note_on' and m.velocity > 0:
            assert (m.channel, m.note) not in on, ('overlap', t, m)
            on[(m.channel, m.note)] = (t, m.velocity)
        elif m.type in ('note_off', 'note_on'):
            s, v = on.pop((m.channel, m.note))
            out.append((s, t - s, m.note, v, m.channel))
    assert not on
    return sorted(out)


for tr in mid.tracks[1:]:
    ns = notes_of(tr)
    progs = [(m.channel, m.program) for m in tr if m.type == 'program_change']
    chans = {n[4] for n in ns}
    end = max(s + d for s, d, *_ in ns)
    print(f'{tr.name:8s} notes={len(ns):4d} chans={chans} progs={progs} '
          f'end_bar={end / BAR:.3f}')
    if 9 not in chans:
        bad = [n for n in ns if n[2] % 12 not in SCALE]
        print('   out-of-scale notes:', len(bad),
              ' range', min(n[2] for n in ns), max(n[2] for n in ns))
    cnt, vel = collections.Counter(), collections.Counter()
    for s, d, p, v, c in ns:
        pos = (s % BAR) // E
        cnt[pos] += 1
        vel[pos] += v
    print('   onsets/eighth :', [cnt[i] for i in range(7)])
    print('   velsum/eighth :', [vel[i] for i in range(7)])

mel = notes_of([t for t in mid.tracks if t.name == 'Melody'][0])
# monophony and gaplessness
for a, b in zip(mel, mel[1:]):
    assert a[0] + a[1] == b[0], ('gap/overlap', a, b)
short = [n for n in mel if n[1] < E // 2]
main = [n for n in mel if n[1] >= E // 2]
print('melody: main notes', len(main), 'ornament notes', len(short),
      'first tick', mel[0][0], 'last pitch', mel[-1][2],
      'last dur', mel[-1][1])
iv = collections.Counter(abs(b[2] - a[2]) for a, b in zip(main, main[1:]))
print('melody intervals (semitones):', sorted(iv.items()))
# repeats identical?
bars = collections.defaultdict(list)
for s, d, p, v, c in mel:
    bars[s // BAR].append((s % BAR, d, p))
nb = max(bars) + 1
print('bars', nb, 'repeat check',
      [all(bars[s * 16 + i] == bars[s * 16 + 8 + i] for i in range(8))
       for s in range(nb // 16)])

pm = pretty_midi.PrettyMIDI('out.mid')
print('pretty_midi end', pm.get_end_time(),
      'tempi', pm.get_tempo_changes(),
      'ts', [(t.numerator, t.denominator, t.time)
             for t in pm.time_signature_changes])
for i in pm.instruments:
    print('  ', repr(i.name), 'program', i.program, 'drum', i.is_drum,
          'notes', len(i.notes))
