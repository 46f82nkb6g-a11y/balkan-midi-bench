import mido, pretty_midi, numpy as np, collections
m = mido.MidiFile('out.mid')
print('type', m.type, 'tpb', m.ticks_per_beat, 'len', round(m.length,2))
for i,t in enumerate(m.tracks):
    name = [x.name for x in t if x.type=='track_name']
    progs = [(x.channel,x.program) for x in t if x.type=='program_change']
    chans = sorted({x.channel for x in t if x.type=='note_on'})
    first = None; tick=0
    for x in t:
        tick += x.time
        if x.type=='note_on' and x.velocity>0:
            first = tick; break
    print(i, name, progs, 'chan', chans, 'first note tick', first, 'n', sum(1 for x in t if x.type=='note_on' and x.velocity>0))
tick=0
for x in m.tracks[0]:
    tick+=x.time
    print('  meta', tick, x)
pm = pretty_midi.PrettyMIDI('out.mid')
print('end', round(pm.get_end_time(),2), 'ts', pm.time_signature_changes, 'tempo', pm.get_tempo_changes())
E8=240; BAR=2160
for inst in pm.instruments:
    print(inst.name, inst.program, inst.is_drum, len(inst.notes), 'range', min(n.pitch for n in inst.notes), max(n.pitch for n in inst.notes))
# melody analysis on ticks
tr = [t for t in m.tracks if any(x.type=='track_name' and x.name=='Melody' for x in t)][0]
tick=0; on={}; notes=[]
for x in tr:
    tick+=x.time
    if x.type=='note_on' and x.velocity>0: on[x.note]=(tick,x.velocity)
    elif x.type in('note_off','note_on') and x.note in on:
        s,v=on.pop(x.note); notes.append((s,tick,x.note,v))
notes.sort()
ov = sum(1 for a,b in zip(notes,notes[1:]) if a[1]>b[0])
print('melody notes', len(notes), 'overlaps', ov, 'last end bar', notes[-1][1]/BAR)
short=[n for n in notes if n[1]-n[0]<100]
print('ornamental short notes', len(short), 'per bar', round(len(short)/56,2))
main=[n for n in notes if n[1]-n[0]>=100]
prof=collections.Counter(); velp=collections.defaultdict(list)
for s,e,p,v in notes:
    if s%E8==0:
        prof[(s%BAR)//E8]+=1; velp[(s%BAR)//E8].append(v)
print('onset profile by eighth', [prof[i] for i in range(9)])
print('mean vel by eighth', [round(np.mean(velp[i])) for i in range(9)])
names=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
h=collections.Counter()
for s,e,p,v in notes: h[names[p%12]]+=e-s
tot=sum(h.values()); print('pc dur %', {k:round(100*v/tot,1) for k,v in sorted(h.items(), key=lambda kv:-kv[1])})
iv=collections.Counter(abs(b[2]-a[2]) for a,b in zip(main,main[1:]))
print('intervals(main)', sorted(iv.items()))
print('first note', notes[0], 'last note', notes[-1], names[notes[-1][2]%12])
# drums accent profile
dr=[i for i in pm.instruments if i.is_drum][0]
spb=60/248/2
dp=collections.defaultdict(float)
for n in dr.notes:
    pos=round(n.start/spb)%9; dp[pos]+=n.velocity
print('drum vel-sum by eighth', [round(dp[i]) for i in range(9)])
# Krumhansl-Schmuckler key estimate (melody only, and all pitched parts)
maj=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
mnr=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def ks(hist):
    res=[]
    for k in range(12):
        res.append((np.corrcoef(np.roll(maj,k),hist)[0,1], names[k]+' maj'))
        res.append((np.corrcoef(np.roll(mnr,k),hist)[0,1], names[k]+' min'))
    return sorted(res, reverse=True)[:4]
hm=np.zeros(12)
for s,e,p,v in notes: hm[p%12]+=e-s
print('KS melody', [(round(a,3),b) for a,b in ks(hm)])
ha=np.zeros(12)
for inst in pm.instruments:
    if inst.is_drum: continue
    for n in inst.notes: ha[n.pitch%12]+=n.end-n.start
print('KS all', [(round(a,3),b) for a,b in ks(ha)])
