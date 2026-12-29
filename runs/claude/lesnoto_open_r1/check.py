import collections
import mido
import pretty_midi

m = mido.MidiFile('out.mid')
print('type', m.type, 'tpb', m.ticks_per_beat, 'length', round(m.length, 2))
for i, t in enumerate(m.tracks):
    first = [x for x in t[:6]]
    print(i, repr(t.name), len(t), [str(x) for x in first if x.is_meta or x.type == 'program_change'])

E = m.ticks_per_beat // 2
BAR = 7 * E
hist = collections.Counter()
whist = collections.Counter()
mel = []
for t in m.tracks:
    now = 0
    on = {}
    for x in t:
        now += x.time
        if x.type == 'note_on' and x.velocity > 0:
            pos = round((now % BAR) / E) % 7
            hist[pos] += 1
            whist[pos] += x.velocity
            if t.name == 'Melody':
                assert not on, ('overlap', now, on)
                on[x.note] = now
        elif x.type in ('note_off', 'note_on') and t.name == 'Melody':
            s = on.pop(x.note)
            mel.append((s, now - s, x.note))
print('onsets per eighth  ', [hist[i] for i in range(7)])
print('velocity per eighth', [whist[i] for i in range(7)])
print('melody notes', len(mel), 'first', mel[0], 'last', mel[-1])
print('melody range', min(p for *_, p in mel), max(p for *_, p in mel))
pc = collections.Counter()
for s, d, p in mel:
    pc[p % 12] += d
print('melody pc duration', sorted(pc.items()))
print('short notes (<90 ticks):', sum(1 for s, d, p in mel if d < 90), 'of', len(mel))
print('last note end tick', max(s + d for s, d, p in mel), 'bars', max(s + d for s, d, p in mel) / BAR)

pm = pretty_midi.PrettyMIDI('out.mid')
print('pm end', round(pm.get_end_time(), 2), 'ts', pm.time_signature_changes, 'tempo', pm.get_tempo_changes())
for ins in pm.instruments:
    print(ins.name, ins.program, ins.is_drum, len(ins.notes), 'bends', len(ins.pitch_bends))
