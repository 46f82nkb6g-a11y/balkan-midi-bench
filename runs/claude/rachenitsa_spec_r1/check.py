import mido, pretty_midi, collections
m = mido.MidiFile('out.mid')
print('type', m.type, 'ppq', m.ticks_per_beat, 'length s', round(m.length, 3))
for i, tr in enumerate(m.tracks):
    first = [str(x) for x in tr[:4]]
    print(i, repr(tr.name), len(tr), first)
pm = pretty_midi.PrettyMIDI('out.mid')
print('end', pm.get_end_time(), 'tempo', pm.get_tempo_changes(), 'ts', pm.time_signature_changes)
for ins in pm.instruments:
    print(ins.name, ins.program, ins.is_drum, len(ins.notes), min(n.start for n in ins.notes))
E, BAR = 240, 1680
HIJAZ = {2, 3, 6, 7, 9, 10, 0}
names = ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
for tr in m.tracks[1:]:
    t = 0; on = {}; notes = []
    for msg in tr:
        t += msg.time
        if msg.type == 'note_on' and msg.velocity > 0:
            on[msg.note] = (t, msg.velocity)
        elif msg.type in ('note_off', 'note_on') and msg.note in on:
            s, v = on.pop(msg.note); notes.append((s, t, msg.note, v))
    notes.sort()
    prof = collections.Counter(); cnt = collections.Counter()
    for s, e, p, v in notes:
        prof[(s % BAR) // E] += v; cnt[(s % BAR) // E] += 1
    print('\n', tr.name, 'velocity sum per eighth slot:', [prof[i] for i in range(7)], 'onsets:', [cnt[i] for i in range(7)])
    if tr.name == 'Melody':
        bad = [n for n in notes if n[2] % 12 not in HIJAZ]
        print(' out-of-scale notes:', len(bad), '| range', min(n[2] for n in notes), max(n[2] for n in notes))
        dur = collections.Counter()
        for s, e, p, v in notes: dur[names[p % 12]] += e - s
        tot = sum(dur.values())
        print(' pc share by duration:', {k: round(v / tot, 3) for k, v in dur.most_common()})
        short = [n for n in notes if n[1] - n[0] <= 60]
        print(' ornament notes:', len(short), 'of', len(notes), '| main notes', len(notes) - len(short))
        print(' last note:', names[notes[-1][2] % 12], notes[-1], '| first onset', notes[0][0])
        gaps = sum(1 for a, b in zip(notes, notes[1:]) if b[0] != a[1])
        print(' gaps/overlaps:', gaps)
        iv = collections.Counter(abs(b[2] - a[2]) for a, b in zip(notes, notes[1:]))
        print(' intervals:', sorted(iv.items()))
        # repeats identical?
        def sec(k): return [(s - k * 8 * BAR, e - k * 8 * BAR, p) for s, e, p, v in notes if k * 8 * BAR <= s < (k + 1) * 8 * BAR]
        print(' repeats exact:', [sec(k) == sec(k + 1) for k in (0, 2, 4, 6)])
