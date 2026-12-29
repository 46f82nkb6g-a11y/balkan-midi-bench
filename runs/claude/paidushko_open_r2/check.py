import mido, pretty_midi, numpy as np, collections
m = mido.MidiFile('out.mid')
print('type', m.type, 'tpq', m.ticks_per_beat, 'len', m.length)
for i,t in enumerate(m.tracks):
    first=[x for x in t if x.time==0][:6]
    print(i, t.name, len(t), [str(x) for x in t[:5] if x.is_meta or x.type=='program_change'])
pm = pretty_midi.PrettyMIDI('out.mid')
print('end', pm.get_end_time(), 'tempo', pm.get_tempo_changes(), 'ts', pm.time_signature_changes)
for ins in pm.instruments:
    print(ins.name, ins.program, ins.is_drum, len(ins.notes), min(n.start for n in ins.notes))
mel=[i for i in pm.instruments if i.name=='Melody'][0]
bar=2.5*60/210; e=bar/5
hist=collections.Counter(); 
for ins in pm.instruments:
    for n in ins.notes:
        pos=(n.start%bar)/e
        if abs(pos-round(pos))<0.05: hist[int(round(pos))%5]+=n.velocity
print('accent weight by eighth', sorted(hist.items()))
pc=collections.Counter()
for n in mel.notes: pc[pretty_midi.note_number_to_name(n.pitch)[:-1]]+= n.end-n.start
print({k:round(v,1) for k,v in pc.most_common()})
d=np.array([n.end-n.start for n in mel.notes])
print('melody notes', len(d), 'ornament (<60ms)', (d<0.06).sum(), 'range', min(n.pitch for n in mel.notes), max(n.pitch for n in mel.notes))
ns=sorted(mel.notes,key=lambda n:n.start)
ov=sum(1 for a,b in zip(ns,ns[1:]) if b.start<a.end-1e-6); print('overlaps',ov)
iv=collections.Counter(abs(b.pitch-a.pitch) for a,b in zip(ns,ns[1:])); print('intervals',sorted(iv.items()))
