import mido, pretty_midi, collections
mid = mido.MidiFile('out.mid')
print('type', mid.type, 'ppq', mid.ticks_per_beat, 'length_s', round(mid.length, 2))
for i, tr in enumerate(mid.tracks):
    first = [m for m in tr if m.is_meta or m.type in ('program_change',)][:5]
    print(i, repr(tr.name), [str(m) for m in first])
BAR, E = 1200, 240
for tr in mid.tracks:
    t = 0; ons = []
    for m in tr:
        t += m.time
        if m.type == 'note_on' and m.velocity > 0:
            ons.append((t, m.note, m.velocity, m.channel))
    if not ons: continue
    print('---', tr.name, 'notes', len(ons), 'first tick', ons[0][0], 'channels', {o[3] for o in ons},
          'range', min(o[1] for o in ons), max(o[1] for o in ons))
    pos = collections.Counter(); velpos = collections.defaultdict(list)
    for tk, n, v, c in ons:
        p = (tk % BAR) // E
        pos[p] += 1; velpos[p].append(v)
    print(' onsets per eighth position:', dict(sorted(pos.items())))
    print(' mean velocity per position:', {p: round(sum(v)/len(v), 1) for p, v in sorted(velpos.items())})
    if tr.name == 'Melody':
        print(' pitch classes:', sorted({o[1] % 12 for o in ons}), 'allowed', sorted({7,9,11,0,2,4,5}))
        print(' last note:', ons[-1][1], 'last tick', ons[-1][0], 'bars', (ons[-1][0] // BAR) + 1)
pm = pretty_midi.PrettyMIDI('out.mid')
print('pm end', round(pm.get_end_time(), 2), 'tempo', pm.get_tempo_changes(), 'ts', pm.time_signature_changes)
for ins in pm.instruments:
    print(ins.name, 'program', ins.program, 'drum', ins.is_drum, 'n', len(ins.notes))
mel = [i for i in pm.instruments if i.name == 'Melody'][0]
dur = collections.Counter()
for n in mel.notes: dur[pretty_midi.note_number_to_name(n.pitch)[:-1]] += n.end - n.start
print('melody duration by pitch class:', {k: round(v, 1) for k, v in dur.most_common()})
short = sum(1 for n in mel.notes if n.end - n.start < 0.05)
print('ornament notes', short, 'of', len(mel.notes))
# overlap check (monophony)
ns = sorted(mel.notes, key=lambda n: n.start)
print('overlaps', sum(1 for a, b in zip(ns, ns[1:]) if a.end > b.start + 1e-6))
# repeats identical?
def sect(k):
    return [(round((n.start) / (pm.tick_to_time(BAR)) % 8, 4), n.pitch) for n in ns if k * 8 <= n.start / pm.tick_to_time(BAR) < (k + 1) * 8]
print('repeats equal:', [sect(2*i) == sect(2*i+1) for i in range(6)])
