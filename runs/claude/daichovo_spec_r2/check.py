"""Sanity checks for out.mid against the spec."""
import collections
import mido
import pretty_midi

mid = mido.MidiFile("out.mid")
E8, BAR = mid.ticks_per_beat // 2, 9 * mid.ticks_per_beat // 2
print("type", mid.type, "tpq", mid.ticks_per_beat, "length_s", round(mid.length, 3))
print("track0 start:", [m for m in mid.tracks[0] if m.is_meta][:4])

PHRYG = {4, 5, 7, 9, 11, 0, 2}
for tr in mid.tracks:
    t, notes, progs, chans = 0, [], [], set()
    on = {}
    for m in tr:
        t += m.time
        if m.type == "program_change":
            progs.append((t, m.channel, m.program))
        if m.type == "note_on" and m.velocity > 0:
            on[m.note] = (t, m.velocity)
            chans.add(m.channel)
        elif m.type in ("note_off", "note_on") and m.note in on:
            s, v = on.pop(m.note)
            notes.append((s, t - s, m.note, v))
    if not notes:
        continue
    notes.sort()
    pcs = {n[2] % 12 for n in notes}
    print(f"\n{tr.name}: {len(notes)} notes ch{sorted(chans)} prog{progs} "
          f"range {min(n[2] for n in notes)}-{max(n[2] for n in notes)} "
          f"in_scale={pcs <= PHRYG if 9 not in chans else 'n/a'} end_tick={t}")
    if tr.name == "Melody":
        short = [n for n in notes if n[1] < 100]
        print("  ornament notes:", len(short), "main notes:", len(notes) - len(short))
        print("  first onset tick:", notes[0][0], "last note pitch:", notes[-1][2], "(E=76)")
        overlap = sum(1 for a, b in zip(notes, notes[1:]) if a[0] + a[1] > b[0])
        print("  overlaps:", overlap)
        ivs = collections.Counter(abs(b[2] - a[2]) for a, b in zip(notes, notes[1:]))
        print("  intervals:", sorted(ivs.items()))
        bars = collections.defaultdict(list)
        for s, d, p, v in notes:
            if d >= 100:
                bars[s // BAR].append((round((s % BAR) / E8), p))
        same = all(bars[b] == bars[b + 8] for sec in range(0, 64, 16) for b in range(sec, sec + 8))
        print("  repeats identical:", same, "bars:", len(bars))
    if tr.name in ("Melody", "Tapan", "Tambura"):
        acc = collections.defaultdict(list)
        for s, d, p, v in notes:
            acc[int((s % BAR) // E8)].append(v)
        print("  pos: count/meanvel ->",
              {k: (len(v), round(sum(v) / len(v))) for k, v in sorted(acc.items())})
    if tr.name == "Drone":
        print("  drone notes:", [(s / BAR, d / BAR, p) for s, d, p, v in notes])

pm = pretty_midi.PrettyMIDI("out.mid")
print("\npretty_midi end", round(pm.get_end_time(), 3), "tempo", pm.get_tempo_changes(),
      "ts", [(x.numerator, x.denominator, x.time) for x in pm.time_signature_changes])
print([(i.name, i.program, i.is_drum) for i in pm.instruments])
