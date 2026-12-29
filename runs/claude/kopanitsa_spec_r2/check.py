import collections
import mido
import pretty_midi

m = mido.MidiFile("out.mid")
print("type", m.type, "tpb", m.ticks_per_beat, "len", round(m.length, 3))
for i, tr in enumerate(m.tracks):
    t = 0
    first = []
    for msg in tr:
        t += msg.time
        if t == 0 and (msg.is_meta or msg.type == "program_change"):
            first.append(str(msg))
    print(i, repr(tr.name), first)

pm = pretty_midi.PrettyMIDI("out.mid")
print("end", round(pm.get_end_time(), 3), "tempo", pm.get_tempo_changes(),
      "ts", pm.time_signature_changes)
S = 60 / 140 / 4
BAR = 11 * S
for ins in pm.instruments:
    hist = collections.Counter()
    vel = collections.defaultdict(list)
    for n in ins.notes:
        pos = int(round(n.start / S)) % 11
        hist[pos] += 1
        vel[pos].append(n.velocity)
    print(ins.name, "prog", ins.program, "drum", ins.is_drum, "notes", len(ins.notes),
          "first", round(min(n.start for n in ins.notes), 4))
    print("   onsets/pos", [hist[k] for k in range(11)])
    print("   meanvel/pos", [round(sum(vel[k]) / len(vel[k])) if vel[k] else 0 for k in range(11)])
mel = [i for i in pm.instruments if i.name == "Melody"][0]
ns = sorted(mel.notes, key=lambda n: n.start)
pcs = collections.Counter(pretty_midi.note_number_to_name(n.pitch)[:-1] for n in ns)
print("pcs", dict(pcs))
print("range", pretty_midi.note_number_to_name(min(n.pitch for n in ns)),
      pretty_midi.note_number_to_name(max(n.pitch for n in ns)))
print("last", pretty_midi.note_number_to_name(ns[-1].pitch), "bars", pm.get_end_time() / BAR)
short = [n for n in ns if n.end - n.start < 0.06]
print("ornament notes", len(short), "of", len(ns))
iv = collections.Counter(abs(b.pitch - a.pitch) for a, b in zip(ns, ns[1:]))
print("intervals", sorted(iv.items()))
ov = sum(1 for a, b in zip(ns, ns[1:]) if a.end > b.start + 1e-6)
print("overlaps", ov)
import numpy as np
w = np.zeros(12)
for n in ns:
    w[n.pitch % 12] += n.end - n.start
names = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
print("melody dur-weighted", {names[i]: round(w[i], 1) for i in range(12) if w[i]})
allw = np.zeros(12)
for ins in pm.instruments:
    if ins.is_drum: continue
    for n in ins.notes:
        allw[n.pitch % 12] += n.end - n.start
maj = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
mnr = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
for label, h in (("melody", w), ("all", allw)):
    sc = []
    for k in range(12):
        sc.append((np.corrcoef(np.roll(maj, k), h)[0, 1], names[k] + " maj"))
        sc.append((np.corrcoef(np.roll(mnr, k), h)[0, 1], names[k] + " min"))
    print(label, "KS top3", [(n, round(c, 3)) for c, n in sorted(sc, reverse=True)[:3]])
# main-note (>= 60 ms) onset grid, per bar coverage of group starts
mainn = [n for n in ns if n.end - n.start >= 0.06]
hist = collections.Counter(int(round(n.start / S)) % 11 for n in mainn)
print("main-note onsets/pos", [hist[k] for k in range(11)])
bars_ok = 0
for b in range(48):
    got = {int(round(n.start / S)) - b * 11 for n in ns if b * 11 <= round(n.start / S) < (b + 1) * 11}
    bars_ok += {0, 2, 4, 7}.issubset(got)
print("bars with onsets on 0,2,4,7:", bars_ok)
