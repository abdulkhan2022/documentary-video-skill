#!/usr/bin/env python3
"""shots.json + timing.json -> video/src/timeline.json, with checks. See references/06-build.md for the keys."""
import re
from pathlib import Path
from common import load, project, save, stop

P = project(); T = load("timing.json", "Run align.py first."); SH = load("shots.json"); cuts = load("video/src/cuts.json"); X = {(s["p"], s["k"]): s for s in T["lines"]}
sets = Path("video/src/sets.tsx").read_text("utf-8"); known = set(re.findall(r"^\s{2}(\w+): ", sets[sets.index("export const SETS"):], re.M)) | {"map"}
err, note = [], []


def sec(a):
    m = re.fullmatch(r"(\d+)\.(\d+)(?:~([\d.]+))?(?:([+-])([\d.]+))?", str(a))
    if not m or (int(m[1]), int(m[2])) not in X:
        err.append(f'"{a}" is not a sentence in the script'); return 0.0
    s = X[int(m[1]), int(m[2])]; return s["s"] + (s["e"] - s["s"]) * float(m[3] or 0) + float(m[5] or 0) * (-1 if m[4] == "-" else 1)


def rel(o, s):
    if isinstance(o, dict):
        return {k: (round(sec(v) - s, 2) if k in ("at", "out") and isinstance(v, str) else rel(v, s)) for k, v in o.items()}
    return [rel(v, s) for v in o] if isinstance(o, list) else o


R = []
for i, x in enumerate(SH):
    x = dict(x); R.append((0.0 if i == 0 else round(sec(x.pop("at")), 2), x)); x.pop("at", None)
out = []
for i, (s, x) in enumerate(R):
    e = R[i + 1][0] if i + 1 < len(R) else T["dur"]; d = e - s; bg = x.get("bg", "")
    if d <= 0:
        err.append(f"shot {i} starts at or after the next one ({SH[i]['at']})")
    elif d > 7:
        note.append(f"shot {i} ({SH[i]['at']}) is long: {d:.1f} s")
    elif d < .8:
        note.append(f"shot {i} ({SH[i]['at']}) is very short: {d:.1f} s")
    if bg.startswith("image:"):
        if not (Path("video/public") / bg[6:]).exists():
            err.append(f"shot {i}: video/public/{bg[6:]} is missing")
    elif bg not in known:
        err.append(f"shot {i}: no place called '{bg}' in sets.tsx")
    if bg == "map" and not x.get("view"):
        err.append(f"shot {i}: a map needs a view")
    err += [f"shot {i}: no cut-out {a['id']}" for a in x.get("actors", []) if a["id"] not in cuts]
    if i and x == R[i - 1][1]:
        note.append(f"shot {i} is the same picture as the one before")
    out.append(dict(rel(x, s), s=s, e=round(e, 2)))
if err:
    stop("fix shots.json:\n  " + "\n  ".join(err))
W, H = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}[P.get("format", "16:9")]
save("video/src/timeline.json", dict(dur=T["dur"], fps=P.get("fps", 30), w=W, h=H, shots=out))
print(len(out), "shots, average", round(T["dur"] / len(out), 1), "s"); print("\n".join("NOTE: " + x for x in note))
