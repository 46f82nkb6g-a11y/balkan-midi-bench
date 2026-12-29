import collections
import mido
import pretty_midi

m = mido.MidiFile("out.mid")
print("type", m.type, "ppq", m.ticks_per_beat, "length", round(m.length, 2))
for i, tr in enumerate(m.tracks):
    t = 0
    first = None
    progs = set()
    chans = set()
    for msg in tr:
        t += msg.time
        if msg.is_meta and msg.type in ("time_signature", "set_tempo"):
            print("  meta", msg.type, "tick", t, msg.dict())
        if msg.type == "program_change":
            progs.add(msg.program)
        if msg.type == "note_on" and msg.velocity > 0:
            chans.add(msg.channel)
            if first is None:
                first = t
    print(i, repr(tr.name), "progs", progs, "chans(0-based)", chans, "first note tick", first)

pm = pretty_midi.PrettyMIDI("out.mid")
print("end", round(pm.get_end_time(), 2), "tsig", pm.time_signature_changes, "tempo", pm.get_tempo_changes())
bar = 7 * 0.5 * 60 / 108
print("bars", pm.get_end_time() / bar)
mel = [i for i in pm.instruments if i.name == "Melody"][0]
ns = sorted(mel.notes, key=lambda n: n.start)
ov = sum(1 for a, b in zip(ns, ns[1:]) if b.start < a.end - 1e-6)
print("melody notes", len(ns), "overlaps", ov, "range", min(n.pitch for n in ns), max(n.pitch for n in ns))
short = sum(1 for n in ns if n.end - n.start < 0.1)
print("ornament-length notes", short, "ratio", round(short / len(ns), 2))
pc = collections.Counter()
for n in ns:
    pc[pretty_midi.note_number_to_name(n.pitch)[:-1]] += n.end - n.start
print("melody pc dur", {k: round(v, 1) for k, v in pc.most_common()})
iv = collections.Counter(abs(b.pitch - a.pitch) for a, b in zip(ns, ns[1:]))
print("intervals", sorted(iv.items()))
e = 0.5 * 60 / 108
prof = [0.0] * 14
for inst in pm.instruments:
    for n in inst.notes:
        k = int(round((n.start % bar) / (e / 2))) % 14
        prof[k] += n.velocity
print("accent profile per 16th", [round(x / max(prof), 2) for x in prof])
print("last note", ns[-1].pitch, "first", ns[0].pitch)
