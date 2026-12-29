"""Download reference tunes (ABC) and convert them to MIDI.

Source: John Chambers' ABC collection (trillian.mit.edu/~jc/music/abc), which is
sorted by country. Balkan folders are the target style, West/North European
folders are the control. Both sides have the same transcriber and format, so the
style model cannot separate them by notation habits.

Usage: python -I bmb/fetch_refs.py <data dir> <abc2midi binary>
"""
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

BASE = "http://trillian.mit.edu/~jc/music/abc/"
BALKAN = ["Bulgaria", "Macedonia", "Serbia", "Greece", "Romania", "Balkan", "Croatia", "Albania", "lesnoto"]
CONTROL = ["Ireland", "Scotland", "England", "Sweden", "Norway", "France", "Germany", "Italy", "Denmark"]
CAP = 160  # files per folder, keeps the control set balanced and the crawl polite


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "balkan-midi-bench (research)"})
    return urllib.request.urlopen(req, timeout=30).read()


def base_name(fn):
    """BolenLezi_Bb.abc and BolenLezi_C.abc are one tune in two keys."""
    s = re.sub(r"\.abc$", "", fn)
    s = re.sub(r"_[A-G][b#]?(m|maj|min|dor|mix|phr)?\d*$", "", s)
    return s.lower()


def crawl(folder, out, depth, budget):
    """Download up to budget[0] tunes from a folder (and its subfolders)."""
    try:
        html = get(BASE + folder + "/").decode("latin-1")
    except Exception as e:
        print("skip", folder, e)
        return
    links = re.findall(r'href="([^"?/][^"?]*)"', html)
    for l in links:
        if budget[0] <= 0:
            return
        if l.endswith(".abc"):
            dst = out / (folder.replace("/", "_") + "__" + l.split("/")[-1])
            if not dst.exists():
                try:
                    dst.write_bytes(get(BASE + folder + "/" + l))
                    time.sleep(0.15)
                except Exception as e:
                    print("fail", l, e)
                    continue
            budget[0] -= 1
        elif l.endswith("/") and depth > 0 and re.match(r"^[A-Za-z0-9_]+/$", l):
            crawl(folder + "/" + l[:-1], out, depth - 1, budget)


def fix_key(k):
    """'Dphr^F' -> 'D phr ^f': abc2midi needs spaces and lower case to apply the extra accidentals."""
    m = re.match(r"^([A-G][b#]?)\s*([A-Za-z]*)\s*((?:\s*[\^_=]+[A-Ga-g])+)\s*(%.*)?$", k.strip())
    if not m:
        return k
    acc = " ".join(a.lower() for a in re.findall(r"[\^_=]+[A-Ga-g]", m.group(3)))
    return f"{m.group(1)} {m.group(2)} {acc}".replace("  ", " ")


def first_tune(text):
    """Header fields and body of the first tune, chord symbols removed."""
    m = re.search(r"^X:.*?(?=^X:|\Z)", text, re.S | re.M)
    if not m:
        return None, {}
    hdr, out = {}, []
    in_body = False
    for line in m.group(0).splitlines():
        f = re.match(r"^([A-Za-z]):\s*(.*)", line)
        if f and f.group(1) == "K":
            line = "K:" + fix_key(f.group(2))
        if f and not in_body:
            hdr.setdefault(f.group(1), f.group(2).strip())
            if f.group(1) == "K":
                in_body = True
        elif in_body and not f:
            line = re.sub(r'"[^"]*"', "", line)  # guitar chords would add an accompaniment
        out.append(line)
    return "\n".join(out) + "\n", hdr


def main(data, abc2midi):
    data = Path(data)
    rows, seen = [], set()
    for label, folders in (("balkan", BALKAN), ("control", CONTROL)):
        abc_dir = data / "abc" / label
        mid_dir = data / "mid" / label
        abc_dir.mkdir(parents=True, exist_ok=True)
        mid_dir.mkdir(parents=True, exist_ok=True)
        for f in folders:
            # Balkan: take everything incl. subfolders; control: CAP tunes per country
            crawl(f, abc_dir, 1 if label == "balkan" else 0, [10_000 if label == "balkan" else CAP * 2])
        per_country = {}
        for abc in sorted(abc_dir.glob("*.abc")):
            country = abc.name.split("__")[0].split("_")[0]
            tune = base_name(abc.name.split("__")[1])
            if (label, tune) in seen or (label == "control" and per_country.get(country, 0) >= CAP):
                continue
            body, hdr = first_tune(abc.read_text(encoding="latin-1"))
            if body is None or "M" not in hdr or "K" not in hdr:
                continue
            mid = mid_dir / (abc.stem + ".mid")
            tmp = mid.with_suffix(".abc.tmp")
            tmp.write_text(body, encoding="latin-1")
            subprocess.run([abc2midi, str(tmp), "-o", str(mid), "-silent"], capture_output=True, timeout=30)
            tmp.unlink()
            if not mid.exists() or mid.stat().st_size < 100:
                continue
            seen.add((label, tune))
            per_country[country] = per_country.get(country, 0) + 1
            rows.append(dict(file=str(mid.relative_to(data)), label=label, country=country, tune=tune,
                             title=hdr.get("T", ""), meter=hdr.get("M", ""), key=hdr.get("K", ""),
                             rhythm=hdr.get("R", ""), folder=abc.name.split("__")[0]))
        print(label, per_country)
    import csv
    with open(data / "refs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
