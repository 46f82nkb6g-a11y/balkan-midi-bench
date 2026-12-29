"""Run the agents on the task set.

Usage: python bmb/run_agents.py --agents claude codex hermes --reps 3 --jobs 4
       [--styles rachenitsa ...] [--tiers open spec]

Each run gets an empty sandbox in /tmp (outside any project, so no project
instructions leak in). Kept per run in runs/<agent>/<style>_<tier>_r<k>/:
out.mid, notes.md, the agent's scripts, prompt.txt, agent.log, meta.json.
Finished runs are skipped, so the command can be repeated.
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SANDBOX = Path("/tmp/bmb_runs")
UNITS = {4: "quarter", 8: "eighth", 16: "sixteenth"}
sys.path.insert(0, str(ROOT / "bmb"))
from features import MODES, PC_NAMES  # noqa: E402


def build_prompt(tasks, style, tier):
    contract = tasks["contract"].format(python=ROOT / ".venv/bin/python")
    if tier == "open":
        body = tasks["open_prompt"].format(name=style["name"], blurb=style["blurb"])
    else:
        s = style["spec"]
        t = PC_NAMES.index(s["tonic"])
        body = tasks["spec_prompt"].format(
            name=style["name"], num=s["sig"][0], den=s["sig"][1],
            grouping="+".join(map(str, s["grouping"])), unit=UNITS[s["sig"][1]] if sum(s["grouping"]) == s["sig"][0] else "eighth",
            bpm=s["bpm"], tonic=s["tonic"], mode_name=s["mode"].replace("_", " "),
            scale=" ".join(PC_NAMES[(t + d) % 12] for d in MODES[s["mode"]]),
            lead_gm=s["lead"], lead_name=s["lead_name"], accomp=s["accomp"])
    return body.strip() + "\n\n" + contract.strip() + "\n"


def run_one(agent, cfg, timeout, style, tier, rep, prompt):
    rid = f"{style['id']}_{tier}_r{rep}"
    dst = ROOT / "runs" / agent / rid
    if (dst / "meta.json").exists():
        return rid, "cached"
    box = SANDBOX / agent / rid
    shutil.rmtree(box, ignore_errors=True)
    box.mkdir(parents=True)
    cmd = [c.replace("{prompt}", prompt) for c in cfg["cmd"]]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=box, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        out, code = p.stdout + "\n--- stderr ---\n" + p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out, code = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else str(e.stdout), -9
    except FileNotFoundError:
        return rid, f"{cmd[0]} is not installed"
    meta = dict(agent=agent, style=style["id"], tier=tier, rep=rep, seconds=round(time.time() - t0, 1), exit=code)
    if cfg.get("parse") == "claude_json":
        try:
            j = json.loads(p.stdout)
            meta.update(cost_usd=j.get("total_cost_usd"), turns=j.get("num_turns"),
                        models=sorted((j.get("modelUsage") or {}).keys()),
                        out_tokens=(j.get("usage") or {}).get("output_tokens"), is_error=j.get("is_error"))
            out = j.get("result", "") + "\n--- raw ---\n" + out
        except Exception:
            pass
    dst.mkdir(parents=True, exist_ok=True)
    for f in box.iterdir():
        if f.is_file() and f.stat().st_size < 2_000_000 and f.suffix in (".mid", ".md", ".py", ".txt", ".abc"):
            shutil.copy(f, dst / f.name)
    (dst / "prompt.txt").write_text(prompt)
    (dst / "agent.log").write_text(out[-200_000:])
    meta["has_midi"] = (dst / "out.mid").exists()
    (dst / "meta.json").write_text(json.dumps(meta, indent=1))
    return rid, f"exit {code}, {meta['seconds']} s, midi={meta['has_midi']}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agents", nargs="+", default=["claude"])
    ap.add_argument("--styles", nargs="+")
    ap.add_argument("--tiers", nargs="+", default=["open", "spec"])
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--print-prompt", action="store_true")
    a = ap.parse_args()
    tasks = yaml.safe_load((ROOT / "tasks.yaml").read_text())
    acfg = yaml.safe_load((ROOT / "agents.yaml").read_text())
    styles = [s for s in tasks["styles"] if not a.styles or s["id"] in a.styles]
    if a.print_prompt:
        for s in styles:
            for t in a.tiers:
                print(f"===== {s['id']} / {t}\n" + build_prompt(tasks, s, t))
        return
    jobs = [(ag, acfg["agents"][ag], acfg["timeout_s"], s, t, r, build_prompt(tasks, s, t))
            for ag in a.agents for s in styles for t in a.tiers for r in range(1, a.reps + 1)]
    with ThreadPoolExecutor(a.jobs) as ex:
        for j, f in [(j, ex.submit(run_one, *j)) for j in jobs]:
            rid, msg = f.result()
            print(j[0], rid, msg, flush=True)


if __name__ == "__main__":
    main()
