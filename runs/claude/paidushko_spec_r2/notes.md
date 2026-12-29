# Paidushko horo (original) — out.mid
- Meter: 5/8, accents 2+3 (short-long). Tapan plays the heavy beater on eighths 1 and 3, thin switch on the rest; melody cells are q|q., q|eee, ee|q e, with louder notes on eighths 1 and 3.
- Mode: G mixolydian (G A B C D E F), tonic G. F natural is used as subtonic in cadences (F-G, G-F-G); every section and the piece end on G.
- Tempo: quarter = 230 BPM (set_tempo 260870), 96 bars, about 62.6 s.
- Form: 8-bar sections, each repeated: AABBCCDDEEAA (A low tune, B around the fifth, C hugs the drone, D climax up to A5 with sixteenth runs, E short repeated motif).
- Lead: GM program 111 (Shanai, 0-based) as zurna, track `Melody`, channel 1, range F4-A5.
- Ornaments are written out on the beat as 32nd notes: upper grace "cuts" on repeated notes, mordents on accented quarters, short trills at half cadences, lower mordent G-F-G on tonic endings.
- Drone: second zurna (program 111, channel 2) holding G4, re-attacked every 4 bars, as in zurna-tapan pairs from Pirin/Macedonia.
- Tapan: channel 10, kick 35 + low floor tom 41 for the heavy beater, side stick 37 for the switch, with a sixteenth roll at the end of each section.
- Composed from scratch with `make.py` (mido); no existing tune was used.
