"""MIDI file -> notes -> musical descriptors used by the benchmark.

All times are in quarter notes. A "pulse" is the note value in the time
signature denominator (an eighth in 7/8, a sixteenth in 7/16).
"""
from dataclasses import dataclass, field
from itertools import product

import mido
import numpy as np

MODES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "aeolian": [0, 2, 3, 5, 7, 8, 10],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
    "hijaz": [0, 1, 4, 5, 7, 8, 10],          # phrygian dominant
    "hijazkar": [0, 1, 4, 5, 7, 8, 11],       # double harmonic
    "nikriz": [0, 2, 3, 6, 7, 9, 10],         # "ukrainian dorian"
}
PC_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


@dataclass
class Piece:
    notes: list            # dicts: track, ch, pitch, start, dur, vel, prog, drum
    timesigs: list         # (time, num, den)
    tempos: list           # (time, quarter bpm)
    track_names: dict
    seconds: float
    quarters: float
    midi_type: int
    extra: dict = field(default_factory=dict)


def load(path):
    mf = mido.MidiFile(path)
    tpb = mf.ticks_per_beat
    notes, tempos, timesigs, names = [], [], [], {}
    for ti, tr in enumerate(mf.tracks):
        t, on, prog = 0, {}, {}
        for m in tr:
            t += m.time
            if m.type == "track_name":
                names.setdefault(ti, m.name)
            elif m.type == "set_tempo":
                tempos.append((t / tpb, mido.tempo2bpm(m.tempo)))
            elif m.type == "time_signature":
                timesigs.append((t / tpb, m.numerator, m.denominator))
            elif m.type == "program_change":
                prog[m.channel] = m.program
            elif m.type == "note_on" and m.velocity > 0:
                on.setdefault((m.channel, m.note), []).append((t, m.velocity, prog.get(m.channel, 0)))
            elif m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                st = on.get((m.channel, m.note))
                if st:
                    t0, vel, pg = st.pop(0)
                    notes.append(dict(track=ti, ch=m.channel, pitch=m.note, start=t0 / tpb,
                                      dur=max((t - t0) / tpb, 1e-3), vel=vel, prog=pg, drum=m.channel == 9))
    notes.sort(key=lambda n: (n["start"], n["pitch"]))
    q = max((n["start"] + n["dur"] for n in notes), default=0.0)
    return Piece(notes, sorted(timesigs), sorted(tempos), names, mf.length, q, mf.type)


# ---------------------------------------------------------------- parts / melody

def parts(piece):
    """Pitched parts keyed by (track, channel)."""
    out = {}
    for n in piece.notes:
        if not n["drum"]:
            out.setdefault((n["track"], n["ch"]), []).append(n)
    return out


def melody_part(piece):
    """(key, notes, how). A track named "Melody" wins, otherwise the highest busy part."""
    ps = parts(piece)
    if not ps:
        return None, [], "none"
    for (tr, ch), ns in ps.items():
        if "melod" in (piece.track_names.get(tr) or "").lower() or "lead" in (piece.track_names.get(tr) or "").lower():
            return (tr, ch), ns, "named"
    top = max(len(ns) for ns in ps.values())
    cand = {k: ns for k, ns in ps.items() if len(ns) >= 0.3 * top}
    k = max(cand, key=lambda k: np.mean([n["pitch"] for n in cand[k]]))
    return k, cand[k], "heuristic"


def monophonic(ns):
    """Skyline: one note per onset (the highest), overlaps cut."""
    by = {}
    for n in ns:
        key = round(n["start"] * 48)
        if key not in by or n["pitch"] > by[key]["pitch"]:
            by[key] = dict(n)
    out = [by[k] for k in sorted(by)]
    for a, b in zip(out, out[1:]):
        a["dur"] = min(a["dur"], max(b["start"] - a["start"], 1e-3))
    return out


# ---------------------------------------------------------------- rhythm

def groupings(n):
    """All ways to split n pulses into groups of 2 and 3."""
    if n < 2:
        return []
    out = []
    for k in range(1, n // 2 + 1):
        for g in product((2, 3), repeat=k):
            if sum(g) == n:
                out.append(list(g))
    return out


def accent_profile(notes, bar, n_pulses, use_velocity=True, t0=0.0):
    """Accent weight on each pulse of the bar, summed over the piece.

    Pitched notes count by duration (long notes start groups), drums and
    velocity-carrying files also by loudness. Off-grid onsets (ornaments) are skipped.
    """
    pulse = bar / n_pulses
    prof = np.zeros(n_pulses)
    for n in notes:
        pos = ((n["start"] - t0) % bar) / pulse
        k = int(round(pos))
        if abs(pos - k) > 0.2:
            continue
        w = 1.0 if n["drum"] else np.sqrt(min(n["dur"] / pulse, 3.0))
        if n["drum"] and n["pitch"] in (35, 36, 41, 43, 45, 47):   # low drums carry the dance step
            w *= 1.5
        if use_velocity:
            w *= (n["vel"] / 100.0) ** 2
        prof[k % n_pulses] += w
    return prof


def grouping_fit(prof, grouping):
    """Correlation of the accent profile with the group-start template."""
    t = np.zeros(len(prof))
    pos = 0
    for g in grouping:
        t[pos] = 1.0
        pos += g
    if prof.std() < 1e-9:
        return 0.0
    return float(np.corrcoef(prof, t)[0, 1])


def rhythm_report(piece, notes, sig, grouping, use_velocity=True):
    """Fit of the requested grouping against every other 2/3 split of the same bar."""
    num, den = sig
    n_pulses = sum(grouping)
    bar = num * 4.0 / den
    prof = accent_profile(notes, bar, n_pulses, use_velocity)
    fits = {tuple(g): grouping_fit(prof, g) for g in groupings(n_pulses)}
    target = fits.get(tuple(grouping), grouping_fit(prof, grouping))
    best = max(fits, key=fits.get) if fits else tuple(grouping)
    return dict(profile=(prof / max(prof.sum(), 1e-9)).round(4).tolist(), fit=target,
                best="+".join(map(str, best)), top1=bool(target >= max(fits.values()) - 1e-9) if fits else True,
                bar=bar)


# ---------------------------------------------------------------- pitch / mode

def pc_weights(mel):
    w = np.zeros(12)
    for n in mel:
        w[n["pitch"] % 12] += n["dur"]
    return w / max(w.sum(), 1e-9)


def tonic_candidates(piece, mel):
    """Final melody note, heaviest pitch class, and the most common bass/drone pitch class."""
    w = pc_weights(mel)
    cands = [mel[-1]["pitch"] % 12, int(np.argmax(w))]
    low = [n for n in piece.notes if not n["drum"] and n["pitch"] < 55]
    if low:
        lw = np.zeros(12)
        for n in low:
            lw[n["pitch"] % 12] += n["dur"]
        cands.append(int(np.argmax(lw)))
    return list(dict.fromkeys(cands))


def mode_fit(w, tonic, mode):
    """(share of melody time inside the scale, share of the 7 degrees actually used)."""
    pcs = [(tonic + d) % 12 for d in MODES[mode]]
    return float(w[pcs].sum()), float(np.mean(w[pcs] >= 0.02))


def best_mode(piece, mel, modes=None, tonic=None):
    w = pc_weights(mel)
    tonics = [tonic] if tonic is not None else tonic_candidates(piece, mel)
    best = None
    for t in tonics:
        for m in (modes or MODES):
            ins, cov = mode_fit(w, t, m)
            sc = ins + 0.1 * cov
            if best is None or sc > best[0]:
                best = (sc, t, m, ins, cov)
    return dict(tonic=PC_NAMES[best[1]], mode=best[2], in_scale=best[3], coverage=best[4])


def aug2_rate(mel):
    """Share of melodic moves that are a 3-semitone *scale step* (no used pitch class in between)."""
    w = pc_weights(mel)
    used = w >= 0.02
    c = tot = 0
    for a, b in zip(mel, mel[1:]):
        iv = b["pitch"] - a["pitch"]
        if iv == 0:
            continue
        tot += 1
        if abs(iv) == 3:
            lo = min(a["pitch"], b["pitch"])
            if not used[(lo + 1) % 12] and not used[(lo + 2) % 12]:
                c += 1
    return c / max(tot, 1)


# ---------------------------------------------------------------- style descriptors

IV_BINS = list(range(-7, 8))
IOI_EDGES = [0.375, 0.75, 1.25, 1.75, 2.5, 3.5]          # in pulses
RATIO_EDGES = [0.4, 0.58, 0.85, 1.18, 1.75, 2.5]


def bars_of(mel, bar):
    out = {}
    for n in mel:
        b = int((n["start"] + 1e-6) // bar)
        out.setdefault(b, []).append((round(((n["start"]) % bar) * 12), n["pitch"]))
    return out


def scalars(mel, pulse, bar):
    """Tempo- and key-free descriptors of a monophonic melody."""
    p = np.array([n["pitch"] for n in mel])
    iv = np.diff(p)
    ioi = np.diff([n["start"] for n in mel]) / pulse
    dur = np.array([n["dur"] for n in mel]) / pulse
    w = pc_weights(mel)
    bs = bars_of(mel, bar)
    keys = sorted(bs)
    seen, rep = set(), 0
    for k in keys:
        # transposition-free bar content
        sig = tuple((t, pt - bs[k][0][1]) for t, pt in bs[k])
        rep += sig in seen
        seen.add(sig)
    used = np.where(w >= 0.03)[0]
    gaps = np.diff(np.concatenate([used, [used[0] + 12]])) if len(used) else np.array([12])
    return dict(
        ambitus=float(p.max() - p.min()),
        mean_abs_iv=float(np.abs(iv).mean()) if len(iv) else 0.0,
        step_share=float(np.mean((np.abs(iv) >= 1) & (np.abs(iv) <= 2))) if len(iv) else 0.0,
        unison_share=float(np.mean(iv == 0)) if len(iv) else 0.0,
        leap_share=float(np.mean(np.abs(iv) > 4)) if len(iv) else 0.0,
        aug2_rate=aug2_rate(mel),
        ornament_share=float(np.mean(dur < 0.45)),
        notes_per_pulse=float(len(mel) / max((mel[-1]["start"] + mel[-1]["dur"] - mel[0]["start"]) / pulse, 1e-9)),
        pc_entropy=float(-(w[w > 0] * np.log2(w[w > 0])).sum()),
        n_pcs=float(len(used)),
        gap1=float(np.mean(gaps == 1)), gap3=float(np.mean(gaps >= 3)),
        bar_repeat=rep / max(len(keys), 1),
        n_bars=float(len(keys)),
    )


def style_vector(mel, pulse, bar):
    """Feature vector for the Balkan-vs-control style model. No key, tempo or time signature inside."""
    p = np.array([n["pitch"] for n in mel])
    iv = np.diff(p)
    h_iv = np.array([np.mean(iv == b) for b in IV_BINS] + [np.mean(iv < -7), np.mean(iv > 7)])
    ioi = np.diff([n["start"] for n in mel]) / pulse
    ioi = ioi[ioi > 1e-6]
    h_ioi = np.bincount(np.digitize(ioi, IOI_EDGES), minlength=7) / max(len(ioi), 1)
    ratio = ioi[1:] / ioi[:-1] if len(ioi) > 1 else np.array([1.0])
    h_ratio = np.bincount(np.digitize(ratio, RATIO_EDGES), minlength=7) / max(len(ratio), 1)
    tonic = mel[-1]["pitch"] % 12
    h_pc = np.roll(pc_weights(mel), -tonic)
    s = scalars(mel, pulse, bar)
    sc = [s[k] for k in ("ambitus", "mean_abs_iv", "step_share", "unison_share", "leap_share", "aug2_rate",
                         "ornament_share", "notes_per_pulse", "pc_entropy", "n_pcs", "gap1", "gap3", "bar_repeat")]
    return np.concatenate([h_iv, h_ioi, h_ratio, h_pc, sc])


STYLE_NAMES = ([f"iv{b:+d}" for b in IV_BINS] + ["iv<-7", "iv>7"] + [f"ioi{i}" for i in range(7)]
               + [f"ratio{i}" for i in range(7)] + [f"deg{i}" for i in range(12)]
               + ["ambitus", "mean_abs_iv", "step_share", "unison_share", "leap_share", "aug2_rate",
                  "ornament_share", "notes_per_pulse", "pc_entropy", "n_pcs", "gap1", "gap3", "bar_repeat"])


# ---------------------------------------------------------------- texture

def drone_share(piece, mel_key, bar):
    """Share of the piece covered by a held or re-struck low pitch outside the melody part."""
    cover = 0.0
    best = 0.0
    for k, ns in parts(piece).items():
        if k == mel_key:
            continue
        by_pitch = {}
        for n in ns:
            by_pitch.setdefault(n["pitch"], []).append(n)
        for pitch, pn in by_pitch.items():
            if pitch > 67:
                continue
            bars_hit = {int(n["start"] // bar) for n in pn} | {
                int(b) for n in pn if n["dur"] >= bar for b in np.arange(n["start"] // bar, (n["start"] + n["dur"]) // bar)}
            best = max(best, len(bars_hit) / max(piece.quarters / bar, 1))
    cover = min(best, 1.0)
    return cover
