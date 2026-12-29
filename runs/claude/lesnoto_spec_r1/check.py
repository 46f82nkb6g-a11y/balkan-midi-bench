"""Sanity checks for out.mid against the specification."""
import collections
import mido
import pretty_midi

SCALE = {9, 11, 0, 2, 4, 5, 8}
mid = mido.MidiFile('out.mid')
tpb = mid.ticks_per_beat
e8, bar = tpb // 2, 7 * tpb // 2

print('type', mid.type, 'tpb', tpb, 'length %.2f s' % mid.length)
for i, tr in enumerate(mid.tracks):
    t = 0
    first = []
    for m in tr:
        t += m.time
        if m.is_meta and m.type in ('time_signature', 'set_tempo'):
            first.append((t, m.type, m.dict()))
    print(i, repr(tr.name), first)

for i, tr in enumerate(mid.tracks):
    t = 0
    on, vel = collections.Counter(), collections.Counter()
    pcs, progs, chans, pitches = set(), set(), set(), []
    last_tick = 0
    for m in tr:
        t += m.time
        if m.type == 'program_change':
            progs.add(m.program)
        if m.type == 'note_on' and m.velocity > 0:
            pos = round((t % bar) / e8) % 7
            on[pos] += 1
            vel[pos] += m.velocity
            pcs.add(m.note % 12)
            chans.add(m.channel)
            pitches.append(m.note)
        if m.type in ('note_on', 'note_off'):
            last_tick = t
    if not pitches:
        continue
    print('\n%s: ch %s prog %s notes %d range %d-%d bars %.2f' % (
        tr.name, sorted(c + 1 for c in chans), sorted(progs), len(pitches),
        min(pitches), max(pitches), last_tick / bar))
    print('  onsets per eighth :', [on[p] for p in range(7)])
    print('  velocity per eighth:', [vel[p] for p in range(7)])
    if 9 not in chans:
        print('  out of scale:', sorted(pcs - SCALE), ' last pitch:', pitches[-1],
              pretty_midi.note_number_to_name(pitches[-1]))

pm = pretty_midi.PrettyMIDI('out.mid')
print('\npretty_midi end %.2f s' % pm.get_end_time(), 'tempo', pm.get_tempo_changes(),
      'ts', [(t.numerator, t.denominator, t.time) for t in pm.time_signature_changes])
for ins in pm.instruments:
    print(' ', repr(ins.name), ins.program, 'drum' if ins.is_drum else '', len(ins.notes),
          'first onset %.3f' % min(x.start for x in ins.notes))
mel = [i for i in pm.instruments if i.name == 'Melody'][0]
short = sum(1 for x in mel.notes if x.end - x.start < 0.1)
print('melody: %d notes, %d ornament notes (<100 ms)' % (len(mel.notes), short))
ivs = [abs(b.pitch - a.pitch) for a, b in zip(mel.notes, mel.notes[1:])]
print('interval histogram:', sorted(collections.Counter(ivs).items()))
bar_s = 7 * 60 / 216
def sect(k):
    lo, hi = k * 8 * bar_s - 0.1, (k + 1) * 8 * bar_s - 0.1
    return [(round(x.start - k * 8 * bar_s, 3), round(x.end - x.start, 3), x.pitch, x.velocity)
            for x in mel.notes if lo <= x.start < hi]
print('A repeat identical:', sect(0) == sect(1), ' B repeat identical:', sect(2) == sect(3),
      ' A != B:', sect(0) != sect(2))
