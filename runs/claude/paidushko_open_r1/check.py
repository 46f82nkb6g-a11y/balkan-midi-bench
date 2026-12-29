import collections
import mido
import pretty_midi

m = mido.MidiFile('out.mid')
print('type', m.type, 'tpb', m.ticks_per_beat, 'length s', round(m.length, 2))
for i, tr in enumerate(m.tracks):
    t = 0
    first = []
    for msg in tr:
        t += msg.time
        if msg.is_meta and msg.type in ('time_signature', 'set_tempo'):
            first.append((t, msg))
    progs = [(x.channel, x.program) for x in tr if x.type == 'program_change']
    chans = sorted({x.channel for x in tr if x.type == 'note_on'})
    print(i, repr(tr.name), 'progs', progs, 'chans', chans, 'end', t, first)

pm = pretty_midi.PrettyMIDI('out.mid')
print('pm end', round(pm.get_end_time(), 2), 'ts', pm.time_signature_changes, 'tempo', pm.get_tempo_changes())
BAR, E = 1200, 240
mel = [tr for tr in m.tracks if tr.name == 'Melody'][0]
t, on, notes = 0, {}, []
maxpoly = 0
for msg in mel:
    t += msg.time
    if msg.type == 'note_on' and msg.velocity > 0:
        on[msg.note] = (t, msg.velocity)
        maxpoly = max(maxpoly, len(on))
    elif msg.type in ('note_off', 'note_on') and msg.note in on:
        s, v = on.pop(msg.note)
        notes.append((s, t - s, msg.note, v))
print('melody notes', len(notes), 'max polyphony', maxpoly, 'first onset', notes[0][0],
      'range', min(n[2] for n in notes), max(n[2] for n in notes))
names = 'C C# D Eb E F F# G G# A Bb B'.split()
pc = collections.Counter()
for s, d, p, v in notes:
    pc[names[p % 12]] += d
tot = sum(pc.values())
print('melody pc by duration', {k: round(v / tot, 3) for k, v in pc.most_common()})
short = sum(1 for n in notes if n[1] < 100)
print('ornamental notes (<100 ticks)', short, 'of', len(notes))
iv = collections.Counter(abs(b[2] - a[2]) for a, b in zip(notes, notes[1:]))
print('melodic intervals', sorted(iv.items()))
allpc = collections.Counter()
pos = collections.Counter()
posv = collections.Counter()
for tr in m.tracks:
    t = 0
    for msg in tr:
        t += msg.time
        if msg.type == 'note_on' and msg.velocity > 0:
            if msg.channel != 9:
                allpc[names[msg.note % 12]] += 1
            q = round((t % BAR) / E) % 5
            pos[q] += 1
            posv[q] += msg.velocity
print('all pitch classes', dict(allpc))
print('onsets per eighth position', sorted(pos.items()))
print('velocity sum per eighth position', sorted(posv.items()))
print('bars', m.tracks[0][-1].time / BAR if False else sum(x.time for x in mel) / BAR)
