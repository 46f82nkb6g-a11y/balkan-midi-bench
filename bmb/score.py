"""Score every run in runs/ plus the anchors. Writes results/runs.csv and results/summary.json.

Usage: python bmb/score.py

Six axes, each 0..1 per run:
  contract   file follows the output contract
  rhythm     time signature, accent grouping, tempo
  mode       melody stays in an accepted scale and uses its degrees
  ensemble   lead instrument, percussion, drone or accompaniment
  style      P(Balkan) from a model trained on real Balkan vs West-European folk tunes
  plausible  melodic statistics fall inside the range of real Balkan tunes
Anchors run through the same code: real Balkan tunes of the same dance, West-European tunes, random notes.
"""
import json
import re
import sys
from pathlib import Path

import mido
import numpy as np
import pandas as pd
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bmb"))
import features as F  # noqa: E402

WEIGHTS = dict(contract=0.10, rhythm=0.25, mode=0.15, ensemble=0.10, style=0.25, plausible=0.15)
BAND_KEYS = ["ambitus", "mean_abs_iv", "step_share", "unison_share", "leap_share", "notes_per_pulse",
             "pc_entropy", "bar_repeat"]
# which reference tunes are real examples of a task's dance
REF_TYPES = dict(rachenitsa=(7, r"enic|ucen"), lesnoto=(7, r"lesnoto"), kopanitsa=(11, r"kopan|gankin"),
                 daichovo=(9, r"devetor|daich|dajc"), paidushko=(5, r"pajdu|paidu"), kolo=(2, r"kolo"))


def deornament(mel, pulse):
    """Drop grace notes and trills: the style model looks at the plain tune."""
    out = [dict(n) for n in mel if n["dur"] >= 0.45 * pulse]
    for a, b in zip(out, out[1:]):
        a["dur"] = b["start"] - a["start"] if b["start"] - a["start"] < 4 * pulse else a["dur"]
    return out


def clip01(x):
    return float(min(max(x, 0.0), 1.0))


# ------------------------------------------------------------------ reference corpus + style model

def ref_features():
    refs = pd.read_csv(ROOT / "data/refs/refs.csv").fillna("")
    X, S, keep, big = [], [], [], []
    for r in refs.itertuples():
        try:
            p = F.load(ROOT / "data/refs" / r.file)
            num, den = p.timesigs[0][1:] if p.timesigs else (4, 4)
            pulse, bar = 4.0 / den, num * 4.0 / den
            mel = deornament(F.monophonic(F.melody_part(p)[1]), pulse)
            if len(mel) < 30:
                continue
            X.append(F.style_vector(mel, pulse, bar))
            S.append(F.scalars(mel, pulse, bar))
            big.append(bigram(mel))
            keep.append(r.Index)
        except Exception as e:  # a few ABC files do not convert cleanly
            print("skip ref", r.file, type(e).__name__)
    refs = refs.loc[keep].reset_index(drop=True)
    return refs, np.array(X), pd.DataFrame(S), np.array(big)


def bigram(mel):
    """Histogram of consecutive interval pairs, for the diversity check."""
    iv = np.clip(np.diff([n["pitch"] for n in mel]), -5, 5) + 5
    h = np.zeros(121)
    for a, b in zip(iv, iv[1:]):
        h[a * 11 + b] += 1
    return h / max(np.linalg.norm(h), 1e-9)


def fit_style(refs, X):
    y = (refs.label == "balkan").values.astype(int)
    # ornament_share is dropped: transcriptions carry almost no ornaments
    cols = [i for i, n in enumerate(F.STYLE_NAMES) if n != "ornament_share"]
    model = make_pipeline(StandardScaler(), LogisticRegression(C=0.3, max_iter=2000, class_weight="balanced"))
    oof = cross_val_predict(model, X[:, cols], y, groups=refs.tune, cv=GroupKFold(5), method="predict_proba")[:, 1]
    model.fit(X[:, cols], y)
    coef = model[-1].coef_[0]
    top = sorted(zip(np.array(F.STYLE_NAMES)[cols], coef), key=lambda t: -abs(t[1]))[:12]
    return model, cols, oof, dict(auc=float(roc_auc_score(y, oof)), n_balkan=int(y.sum()), n_control=int((1 - y).sum()),
                                  top_features=[(n, round(float(c), 3)) for n, c in top])


# ------------------------------------------------------------------ one run

def score_file(path, style, tier, ctx, ref=False, style_prob=None, notes_md=None):
    """All sub-metrics and axis scores for one MIDI file against one task."""
    out = dict(valid=0)
    try:
        p = F.load(path)
        mkey, mnotes, how = F.melody_part(p)
        assert len(mnotes) >= 20, "fewer than 20 melody notes"
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"[:120]
        out.update({k: 0.0 for k in WEIGHTS}, total=0.0)
        return out
    out["valid"] = 1
    hid, spec = style["hidden"], style["spec"]
    alts = [dict(sigs=[spec["sig"]], grouping=spec["grouping"])] if tier == "spec" else hid["alts"]
    sig = tuple(p.timesigs[0][1:]) if p.timesigs else None
    alt = next((a for a in alts if sig and list(sig) in a["sigs"]), None)
    meter_ok = alt is not None
    if alt is None:
        alt, use_sig = alts[0], tuple(alts[0]["sigs"][0])
    else:
        use_sig = sig
    grouping = alt["grouping"]
    bar = use_sig[0] * 4.0 / use_sig[1]
    pulse = bar / sum(grouping)
    mel_full = F.monophonic(mnotes)
    mel = deornament(mel_full, pulse)
    if len(mel) < 20:
        mel = mel_full

    # contract
    overlap = np.mean([a["start"] + a["dur"] > b["start"] + 0.05 for a, b in zip(sorted(mnotes, key=lambda n: n["start"]),
                                                                              sorted(mnotes, key=lambda n: n["start"])[1:])])
    checks = dict(c_named=how == "named", c_timesig=bool(p.timesigs) and p.timesigs[0][0] < 0.01,
                  c_tempo=bool(p.tempos) and p.tempos[0][0] < 0.01, c_length=40 <= p.seconds <= 85,
                  c_bars=p.quarters / bar >= 23.5, c_notes=bool(notes_md))
    out.update({k: int(v) for k, v in checks.items()})
    out["contract"] = float(np.mean(list(checks.values())))
    out.update(seconds_music=round(p.seconds, 1), sig=f"{sig[0]}/{sig[1]}" if sig else "", melody_overlap=float(overlap))

    # rhythm
    rr = F.rhythm_report(p, mel_full if ref else p.notes, use_sig, grouping, use_velocity=not ref)
    bpm = p.tempos[0][1] if p.tempos else 120.0
    ppm = bpm / pulse
    tempo_ok = abs(bpm - spec["bpm"]) / spec["bpm"] <= 0.08 if tier == "spec" else hid["ppm"][0] <= ppm <= hid["ppm"][1]
    g = 0.5 * rr["top1"] + 0.5 * clip01(rr["fit"])
    out.update(meter_ok=int(meter_ok), grouping_fit=rr["fit"], grouping_top1=int(rr["top1"]), grouping_best=rr["best"],
               tempo_ok=int(tempo_ok), bpm=round(bpm, 1), ppm=round(ppm), accent_profile=json.dumps(rr["profile"]))
    out["rhythm"] = 0.3 * meter_ok + 0.5 * g + 0.2 * tempo_ok
    if ref:   # transcriptions have no tempo
        out["rhythm"] = (0.3 * meter_ok + 0.5 * g) / 0.8

    # mode
    if tier == "spec":
        tonic = F.PC_NAMES.index(spec["tonic"])
        bm = F.best_mode(p, mel_full, [spec["mode"]], tonic)
        final_ok = mel_full[-1]["pitch"] % 12 == tonic
        out["mode"] = 0.6 * clip01((bm["in_scale"] - 0.6) / 0.3) + 0.2 * bm["coverage"] + 0.2 * final_ok
        out["final_ok"] = int(final_ok)
    else:
        bm = F.best_mode(p, mel_full, hid["modes"])
        out["mode"] = 0.7 * clip01((bm["in_scale"] - 0.6) / 0.3) + 0.3 * bm["coverage"]
    free = F.best_mode(p, mel_full)
    out.update(in_scale=bm["in_scale"], mode_cov=bm["coverage"], heard_mode=f"{free['tonic']} {free['mode']}")

    # ensemble
    progs = [n["prog"] for n in mnotes]
    lead = max(set(progs), key=progs.count)
    lead_ok = lead == spec["lead"] if tier == "spec" else lead in ctx["lead_sets"][hid["leads"]]
    n_drum = sum(n["drum"] for n in p.notes)
    drone = F.drone_share(p, mkey, bar)
    others = sum(len(ns) >= 20 for k, ns in F.parts(p).items() if k != mkey)
    ens = [lead_ok]
    if hid["percussion"]:
        ens.append(n_drum >= 10)
    ens.append(drone >= 0.6 if (tier == "spec" and spec["drone"]) else (others >= 1 or drone >= 0.6))
    out.update(lead_prog=lead, lead_ok=int(lead_ok), n_drum=n_drum, drone_share=round(drone, 2), n_parts=others + 1)
    out["ensemble"] = float(np.mean(ens))

    # style + plausibility
    sv = F.style_vector(mel, pulse, bar)
    out["style"] = float(ctx["model"].predict_proba(sv[ctx["cols"]][None])[0, 1]) if style_prob is None else float(style_prob)
    sc = F.scalars(mel, pulse, bar)
    orn = F.scalars(mel_full, pulse, bar)["ornament_share"]
    inband = [ctx["bands"][k][0] <= sc[k] <= ctx["bands"][k][1] for k in BAND_KEYS]
    out.update({f"d_{k}": round(sc[k], 3) for k in BAND_KEYS}, d_aug2_rate=round(sc["aug2_rate"], 3),
               ornament_share=round(orn, 3), band_share=float(np.mean(inband)))
    out["plausible"] = 0.8 * float(np.mean(inband)) + 0.2 * (0.02 <= orn <= 0.5 if not ref else np.mean(inband))
    out["_bigram"] = bigram(mel)
    out["total"] = float(sum(WEIGHTS[k] * out[k] for k in WEIGHTS))
    return out


# ------------------------------------------------------------------ anchors

def random_midi(path, rng):
    """Floor: follows the contract, notes are random."""
    mf = mido.MidiFile(ticks_per_beat=480)
    meta, tr = mido.MidiTrack(), mido.MidiTrack()
    meta.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(120)))
    tr.append(mido.MetaMessage("track_name", name="Melody"))
    tr.append(mido.Message("program_change", program=0))
    t = 0
    while t < 120 * 480:
        d = int(rng.choice([120, 240, 240, 480]))
        n = int(rng.integers(55, 80))
        tr.append(mido.Message("note_on", note=n, velocity=int(rng.integers(50, 110))))
        tr.append(mido.Message("note_off", note=n, time=d))
        t += d
    mf.tracks += [meta, tr]
    mf.save(path)


def main():
    tasks = yaml.safe_load((ROOT / "tasks.yaml").read_text())
    styles = {s["id"]: s for s in tasks["styles"]}
    refs, X, S, big = ref_features()
    model, cols, oof, style_info = fit_style(refs, X)
    refs["oof"] = oof
    bal = refs.label == "balkan"
    bands = {k: [float(S[k][bal].quantile(0.05)), float(S[k][bal].quantile(0.95))] for k in BAND_KEYS}
    ctx = dict(model=model, cols=cols, bands=bands, lead_sets=tasks["lead_sets"])
    rows = []

    def add(agent, sid, tier, rep, path, **kw):
        r = score_file(path, styles[sid], tier, ctx, **kw)
        r.update(agent=agent, style_id=sid, tier=tier, rep=rep, file=str(Path(path).relative_to(ROOT)))
        rows.append(r)

    # agents
    for meta in sorted((ROOT / "runs").glob("*/*/meta.json")):
        m = json.loads(meta.read_text())
        if m.get("infra_error"):      # e.g. account limit hit mid-run: not the agent's fault, rerun later
            continue
        d = meta.parent
        notes = (d / "notes.md").read_text() if (d / "notes.md").exists() else None
        add(m["agent"], m["style"], m["tier"], m["rep"], d / "out.mid", notes_md=notes)
        rows[-1].update(run_seconds=m.get("seconds"), cost_usd=m.get("cost_usd"), turns=m.get("turns"),
                        models=",".join(x for x in m.get("models", []) if "haiku" not in x))

    # anchors: real tunes of the same dance (open tier only, they follow no spec), control tunes, random notes
    rng = np.random.default_rng(0)
    txt = (refs.title + " " + refs.rhythm + " " + refs.folder + " " + refs.file).str.lower()
    num = refs.meter.str.extract(r"^(\d+)/")[0].fillna("0").astype(int)
    control = refs[~bal].sample(40, random_state=0)
    (ROOT / "data/anchors").mkdir(parents=True, exist_ok=True)
    validation = {}
    for sid, st in styles.items():
        if sid in REF_TYPES:
            n, pat = REF_TYPES[sid]
            real = refs[bal & (num == n) & txt.str.contains(pat)]
            validation[sid] = dict(n=len(real))
            for i, r in enumerate(real.itertuples()):
                add("Real tunes", sid, "open", i, ROOT / "data/refs" / r.file, ref=True, style_prob=r.oof)
            got = [x for x in rows if x["agent"] == "Real tunes" and x["style_id"] == sid]
            validation[sid]["grouping_top1"] = float(np.mean([x["grouping_top1"] for x in got])) if got else None
        for i, r in enumerate(control.itertuples()):
            add("West-European tunes", sid, "open", i, ROOT / "data/refs" / r.file, ref=True, style_prob=r.oof)
        for i in range(5):
            f = ROOT / f"data/anchors/random_{i}.mid"
            if not f.exists():
                random_midi(f, rng)
            for tier in ("open", "spec"):
                add("Random notes", sid, tier, i, f, notes_md="x")

    df = pd.DataFrame(rows)
    # diversity: mean cosine similarity between an agent's own pieces (1 = the same tune every time)
    div = {}
    for a, g in df[df.valid == 1].groupby("agent"):
        B = np.stack(g["_bigram"].values)
        sim = B @ B.T
        div[a] = float(sim[np.triu_indices(len(B), 1)].mean()) if len(B) > 1 else None
    rb = big[bal.values]
    idx = np.random.default_rng(1).choice(len(rb), 120, replace=False)
    div["Balkan corpus"] = float((rb[idx] @ rb[idx].T)[np.triu_indices(120, 1)].mean())
    (ROOT / "results").mkdir(exist_ok=True)
    df.drop(columns=["_bigram"]).to_csv(ROOT / "results/runs.csv", index=False)
    refs.assign(**{k: S[k] for k in BAND_KEYS + ["aug2_rate"]}).to_csv(ROOT / "results/refs_scored.csv", index=False)
    json.dump(dict(style_model=style_info, bands=bands, grouping_validation=validation, similarity=div, weights=WEIGHTS,
                   n_refs=dict(balkan=int(bal.sum()), control=int((~bal).sum()))),
              open(ROOT / "results/summary.json", "w"), indent=1)
    print(json.dumps(style_info, indent=1))
    print(json.dumps(validation))
    cols_show = ["total"] + list(WEIGHTS)
    print(df.groupby(["agent", "tier"])[cols_show].mean().round(3).to_string())
    print(json.dumps(div, indent=1))


if __name__ == "__main__":
    main()
