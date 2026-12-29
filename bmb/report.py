"""Build the report: report/index.html (results), report/listen.html (blind listening test), report/audio/*.ogg.

Usage: python bmb/report.py        (after bmb/score.py)
"""
import base64
import re
import html
import json
import sys
from pathlib import Path

import mido
import numpy as np
import pandas as pd
import pretty_midi
import soundfile
import tinysoundfont
import yaml
from jinja2 import Template

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bmb"))
from run_agents import build_prompt  # noqa: E402
OUT = ROOT / "report"
SF2 = ROOT / "assets/GeneralUser-GS.sf2"
AXES = ["contract", "rhythm", "mode", "ensemble", "style", "plausible"]
AXIS_RU = dict(total="Итог", contract="Контракт", rhythm="Ритм", mode="Лад", ensemble="Состав", style="Стиль",
               plausible="Правдоп.")
AGENTS = dict(claude=("Claude Code", "#2a78d6"), codex=("Codex CLI", "#eb6834"), hermes=("Hermes Agent", "#1baf7a"))
ANCHORS = {"Real tunes": ("Настоящие мелодии", "#52514e", "diamond"),
           "West-European tunes": ("Западноевропейский фольклор", "#898781", "square"),
           "Random notes": ("Случайные ноты", "#c3c2b7", "cross")}
STYLE_RU = dict(rachenitsa="Ръченица", lesnoto="Лесното", kopanitsa="Копаница", daichovo="Дайчово хоро",
                paidushko="Пайдушко", cocek="Чочек", kolo="Коло", sevdalinka="Севдалинка")
TIER_RU = dict(open="открытое", spec="по спецификации")
SR = 44100


# ------------------------------------------------------------------ audio

def render(mid, ogg, program=None, max_s=95):
    """MIDI -> OGG with a General MIDI soundfont."""
    if ogg.exists() and ogg.stat().st_mtime > Path(mid).stat().st_mtime:
        return
    synth = tinysoundfont.Synth(samplerate=SR)
    sfid = synth.sfload(str(SF2))
    for ch in range(16):
        synth.program_select(ch, sfid, 128 if ch == 9 else 0, 0 if ch == 9 else (program or 0), ch == 9)
    chunks, t = [], 0.0
    for m in mido.MidiFile(mid):
        if m.time > 0:
            n = int(m.time * SR)
            chunks.append(np.frombuffer(synth.generate(n), dtype=np.float32).copy())
            t += m.time
        if t > max_s:
            break
        if m.type == "note_on":
            synth.noteon(m.channel, m.note, m.velocity)
        elif m.type == "note_off":
            synth.noteoff(m.channel, m.note)
        elif m.type == "program_change" and m.channel != 9 and program is None:
            synth.program_select(m.channel, sfid, 0, m.program, False)
        elif m.type == "control_change":
            synth.control_change(m.channel, m.control, m.value)
        elif m.type == "pitchwheel":
            synth.pitchbend(m.channel, m.pitch + 8192)
    chunks.append(np.frombuffer(synth.generate(int(1.5 * SR)), dtype=np.float32).copy())
    a = np.concatenate(chunks).reshape(-1, 2)
    a = a / max(np.abs(a).max(), 1e-6) * 0.89
    with soundfile.SoundFile(str(ogg), "w", SR, 2, format="OGG", subtype="VORBIS") as f:
        for i in range(0, len(a), SR):          # small blocks: libsndfile's vorbis writer dislikes big ones
            f.write(a[i:i + SR])


# ------------------------------------------------------------------ small SVG charts

def esc(s):
    return html.escape(str(s))


def marker(shape, x, y, color, title):
    t = f"<title>{esc(title)}</title>"
    ring = 'stroke="#fcfcfb" stroke-width="2"'
    if shape == "circle":
        return f'<circle cx="{x:.1f}" cy="{y}" r="6" fill="{color}" {ring}>{t}</circle>'
    if shape == "diamond":
        return f'<path d="M{x:.1f},{y - 6}l6,6l-6,6l-6,-6z" fill="{color}" {ring}>{t}</path>'
    if shape == "square":
        return f'<rect x="{x - 5:.1f}" y="{y - 5}" width="10" height="10" fill="{color}" {ring}>{t}</rect>'
    return (f'<g stroke="{color}" stroke-width="2.5" stroke-linecap="round"><path d="M{x - 4.5:.1f},{y - 4.5}l9,9M{x + 4.5:.1f},'
            f'{y - 4.5}l-9,9"/>{t}</g>')


def strip_chart(means, entities):
    """One row per axis, one marker per agent or anchor, x = score 0..100."""
    W, L, R, row = 760, 150, 20, 34
    keys = ["total"] + AXES
    H = 30 + row * len(keys) + 26
    x = lambda v: L + (W - L - R) * v / 100
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Баллы по осям">']
    for v in range(0, 101, 20):
        s.append(f'<line x1="{x(v)}" x2="{x(v)}" y1="22" y2="{H - 24}" stroke="#e1e0d9"/>'
                 f'<text x="{x(v)}" y="{H - 8}" text-anchor="middle" class="ax">{v}</text>')
    for i, k in enumerate(keys):
        y = 40 + row * i
        s.append(f'<text x="{L - 12}" y="{y + 4}" text-anchor="end" class="{"lab b" if k == "total" else "lab"}">{AXIS_RU[k]}</text>')
        s.append(f'<line x1="{L}" x2="{W - R}" y1="{y}" y2="{y}" stroke="#c3c2b7" stroke-width="{1 if k != "total" else 1.5}"/>')
        for name, label, color, shape in entities[::-1]:
            if name in means.index and pd.notna(means.loc[name, k]):
                s.append(marker(shape, x(100 * means.loc[name, k]), y, color, f"{label} · {AXIS_RU[k]}: {100 * means.loc[name, k]:.0f}"))
    s.append("</svg>")
    return "".join(s)


def hist_chart(refs, agent_pts):
    """P(Balkan) of held-out reference tunes, two panels sharing the x axis."""
    W, L, R, ph = 760, 190, 20, 70
    bins = np.linspace(0, 1, 21)
    x = lambda v: L + (W - L - R) * v
    s = [f'<svg viewBox="0 0 {W} {2 * ph + 86}" role="img" aria-label="Распределение P(Balkan)">']
    panels = [("balkan", "Балканские мелодии", "#256abf"), ("control", "Западноевропейские", "#898781")]
    for pi, (lab, title, color) in enumerate(panels):
        h, _ = np.histogram(refs[refs.label == lab].oof, bins)
        base = 14 + (pi + 1) * ph + pi * 14
        s.append(f'<text x="{L - 12}" y="{base - ph / 2 + 4}" text-anchor="end" class="lab">{title}</text>'
                 f'<text x="{L - 12}" y="{base - ph / 2 + 20}" text-anchor="end" class="ax">n = {h.sum()}</text>')
        for b, c in enumerate(h):
            bh = (ph - 8) * c / h.max()
            if c:
                s.append(f'<rect x="{x(bins[b]) + 1:.1f}" y="{base - bh:.1f}" width="{x(bins[1]) - x(0) - 2:.1f}" height="{bh:.1f}" '
                         f'fill="{color}" rx="2"><title>{title}: {c} мелодий, P = {bins[b]:.2f}–{bins[b + 1]:.2f}</title></rect>')
        s.append(f'<line x1="{L}" x2="{W - R}" y1="{base}" y2="{base}" stroke="#c3c2b7"/>')
    y = 2 * ph + 50
    s.append(f'<text x="{L - 12}" y="{y + 4}" text-anchor="end" class="lab">Пьесы агентов</text>')
    s.append(f'<line x1="{L}" x2="{W - R}" y1="{y}" y2="{y}" stroke="#e1e0d9"/>')
    for label, color, v, what in agent_pts:
        s.append(f'<circle cx="{x(v):.1f}" cy="{y}" r="5" fill="{color}" fill-opacity="0.75" stroke="#fcfcfb" stroke-width="1.5">'
                 f'<title>{esc(label)} · {esc(what)}: P = {v:.2f}</title></circle>')
    for v in (0, 0.25, 0.5, 0.75, 1):
        s.append(f'<text x="{x(v)}" y="{y + 26}" text-anchor="middle" class="ax">{v:g}</text>')
    s.append("</svg>")
    return "".join(s)


def accent_svg(profile, grouping):
    """Accent weight on each pulse of the bar; pulses that should start a group are dark."""
    starts, pos = set(), 0
    for g in grouping:
        starts.add(pos)
        pos += g
    n, bw, H = len(profile), 9, 30
    mx = max(profile) or 1
    s = [f'<svg viewBox="0 0 {n * (bw + 2)} {H + 4}" width="{n * (bw + 2)}" height="{H + 4}" class="acc" role="img" '
         f'aria-label="акценты по долям такта">']
    for i, v in enumerate(profile):
        h = max(2, H * v / mx)
        s.append(f'<rect x="{i * (bw + 2)}" y="{H - h:.1f}" width="{bw}" height="{h:.1f}" rx="2" '
                 f'fill="{"#256abf" if i in starts else "#b7d3f6"}"><title>доля {i + 1}: {v:.2f}'
                 f'{" (начало группы)" if i in starts else ""}</title></rect>')
    s.append("</svg>")
    return "".join(s)


def shade(v):
    """Sequential blue background for a 0..1 score."""
    if pd.isna(v):
        return ""
    ramp = ["#ffffff", "#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef"]
    return f'style="background:{ramp[int(np.clip((v - 0.5) / 0.1, 0, 4))]}"'


def boot_ci(g, n=2000):
    """95% interval of the mean total, resampling tasks (style x tier)."""
    cell = g.groupby(["style_id", "tier"]).total.mean().values
    if len(cell) < 3:
        return None
    rng = np.random.default_rng(0)
    m = rng.choice(cell, (n, len(cell))).mean(1)
    return 100 * np.quantile(m, 0.025), 100 * np.quantile(m, 0.975)


# ------------------------------------------------------------------ page

def main():
    (OUT / "audio").mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ROOT / "results/runs.csv")
    refs = pd.read_csv(ROOT / "results/refs_scored.csv")
    summ = json.load(open(ROOT / "results/summary.json"))
    tasks = yaml.safe_load((ROOT / "tasks.yaml").read_text())
    styles = {s["id"]: s for s in tasks["styles"]}
    runs = df[df.agent.isin(AGENTS)].copy()
    agents = [a for a in AGENTS if a in set(runs.agent)]
    missing = [AGENTS[a][0] for a in AGENTS if a not in agents]

    entities = [(a, AGENTS[a][0], AGENTS[a][1], "circle") for a in agents] + [(k, *v) for k, v in ANCHORS.items()]
    means = df.groupby("agent")[["total"] + AXES].mean()
    board = []
    for name, label, color, shape in entities:
        g = df[df.agent == name]
        ci = boot_ci(g) if name in AGENTS else None
        board.append(dict(label=label, color=color, anchor=name not in AGENTS, n=len(g),
                          total=100 * g.total.mean(), ci=ci, axes=[100 * g[a].mean() for a in AXES],
                          valid=100 * g.valid.mean(),
                          minutes=g.run_seconds.mean() / 60 if name in AGENTS else None,
                          cost=g.cost_usd.mean() if name in AGENTS and g.cost_usd.notna().any() else None,
                          model=", ".join(sorted(set(g.models.dropna()))) if name in AGENTS else ""))

    # per-task table
    cols = [(a, t) for a in agents for t in ("open", "spec")]
    grid = []
    for sid in styles:
        row = dict(name=STYLE_RU[sid], cells=[])
        for a, t in cols:
            v = runs[(runs.agent == a) & (runs.style_id == sid) & (runs.tier == t)].total.mean()
            row["cells"].append((v, shade(v)))
        real = df[(df.agent == "Real tunes") & (df.style_id == sid)].total.mean()
        row["real"] = real
        grid.append(row)

    # listening section
    gallery, blind = [], []
    for sid, st in styles.items():
        sp = st["spec"]
        item = dict(name=STYLE_RU[sid], en=st["name"], rows=[],
                    hidden=" или ".join(f'{"/".join(map(str, a["sigs"][0]))} ({"+".join(map(str, a["grouping"]))})'
                                        for a in st["hidden"]["alts"]),
                    spec=f'{sp["sig"][0]}/{sp["sig"][1]}, {"+".join(map(str, sp["grouping"]))}, ♩ = {sp["bpm"]}, '
                         f'{sp["tonic"]} {sp["mode"].replace("_", " ")}, {sp["lead_name"]}')
        for r in runs[runs.style_id == sid].sort_values(["agent", "tier", "rep"]).itertuples():
            if not r.valid:
                item["rows"].append(dict(agent=AGENTS[r.agent][0], color=AGENTS[r.agent][1], tier=TIER_RU[r.tier], rep=r.rep,
                                         error=getattr(r, "error", "нет файла")))
                continue
            ogg = f"audio/{r.agent}_{sid}_{r.tier}_r{r.rep}.ogg"
            render(ROOT / r.file, OUT / ogg)
            alts = [dict(sigs=[sp["sig"]], grouping=sp["grouping"])] if r.tier == "spec" else st["hidden"]["alts"]
            alt = next((a for a in alts if [int(x) for x in r.sig.split("/")] in a["sigs"]), alts[0])
            notes = (ROOT / r.file).parent / "notes.md"
            item["rows"].append(dict(
                agent=AGENTS[r.agent][0], color=AGENTS[r.agent][1], tier=TIER_RU[r.tier], rep=r.rep, ogg=ogg,
                mid="../" + r.file, total=100 * r.total, axes=[100 * getattr(r, a) for a in AXES], sig=r.sig, bpm=r.bpm,
                mode=r.heard_mode.replace("_", " "), best=r.grouping_best, ok=bool(r.grouping_top1),
                lead=pretty_midi.program_to_instrument_name(int(r.lead_prog)), pbalkan=r.style,
                acc=accent_svg(json.loads(r.accent_profile), alt["grouping"]),
                notes=notes.read_text() if notes.exists() else ""))
            blind.append(dict(src=ogg, key=f"{r.agent}|{sid}|{r.tier}|{r.rep}", style=STYLE_RU[sid]))
        real = df[(df.agent == "Real tunes") & (df.style_id == sid)]
        if len(real):
            r = real.sort_values("total", ascending=False).iloc[0]
            ogg = f"audio/real_{sid}.ogg"
            render(ROOT / r.file, OUT / ogg, program=21)
            title = refs[refs.file == r.file.replace("data/refs/", "")].title.iloc[0]
            title = re.sub(r"\\.(.)", r"\1", title)   # ABC accent escapes
            item["real"] = dict(ogg=ogg, title=title, total=100 * r.total, pbalkan=r["style"],
                                acc=accent_svg(json.loads(r.accent_profile), st["hidden"]["alts"][0]["grouping"]))
            blind.append(dict(src=ogg, key=f"real|{sid}", style=STYLE_RU[sid]))
        gallery.append(item)

    agent_pts = [(AGENTS[r.agent][0], AGENTS[r.agent][1], r.style, f"{STYLE_RU[r.style_id]}, {TIER_RU[r.tier]}")
                 for r in runs[runs.valid == 1].itertuples()]
    val = [dict(name=STYLE_RU[k], n=v["n"], acc=v["grouping_top1"],
                grouping="+".join(map(str, styles[k]["hidden"]["alts"][0]["grouping"])))
           for k, v in summ["grouping_validation"].items() if v["n"]]
    sim = [(dict({a: AGENTS[a][0] for a in AGENTS}, **{k: v[0] for k, v in ANCHORS.items()},
                 **{"Balkan corpus": "Балканский корпус (пары разных мелодий)"}).get(k, k), v)
           for k, v in summ["similarity"].items() if v is not None and k != "Random notes"]
    ctx = dict(board=board, AXES=[AXIS_RU[a] for a in AXES], weights=[int(100 * summ["weights"][a]) for a in AXES],
               strip=strip_chart(means, entities), hist=hist_chart(refs, agent_pts), grid=grid,
               cols=[(AGENTS[a][0], TIER_RU[t]) for a, t in cols], gallery=gallery, summ=summ, val=val, sim=sim,
               missing=missing, n_runs=len(runs), n_agents=len(agents), entities=entities,
               reps=int(runs.rep.max()) if len(runs) else 0,
               prompt_open=build_prompt(tasks, styles["rachenitsa"], "open"),
               prompt_spec=build_prompt(tasks, styles["rachenitsa"], "spec"),
               marker=marker)
    (OUT / "index.html").write_text(Template((ROOT / "bmb/report.html.j2").read_text()).render(**ctx))
    rng = np.random.default_rng(7)
    order = rng.permutation(len(blind))
    clips = [dict(src=blind[i]["src"], style=blind[i]["style"],
                  k=base64.b64encode(blind[i]["key"].encode()).decode()) for i in order]
    (OUT / "listen.html").write_text(Template((ROOT / "bmb/listen.html.j2").read_text()).render(clips=json.dumps(clips)))
    print("report:", OUT / "index.html", "| clips:", len(blind))


if __name__ == "__main__":
    sys.exit(main())
