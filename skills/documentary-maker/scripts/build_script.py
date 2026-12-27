#!/usr/bin/env python3
"""script.md -> lines.json, voiceover.txt, out/script_for_reading.md. usage: build_script.py [--plain]"""
import re, sys
from pathlib import Path
from common import CJK, MOODS, clock, project, save, stop

P = project(); src = Path("script.md")
if not src.exists():
    stop("script.md is missing. See references/03-script.md for the format.")
ABBR = r"(?<!\bDr)(?<!\bMr)(?<!\bMrs)(?<!\bMs)(?<!\bSt)(?<!\bNo)(?<!\bvs)(?<!\b[A-Z])"
paras, chapters, visuals, bad = [], [], [], []
for n, raw in enumerate(src.read_text("utf-8").splitlines(), 1):
    s = raw.strip()
    if m := re.match(r"##\s*(\d+)\s*\|\s*(.+)", s):
        chapters.append(dict(n=int(m[1]), title=m[2].strip(), p=len(paras)))
    elif s.startswith("[VISUAL:"):
        visuals.append((len(paras), s[8:].rstrip("]").strip()))
    elif m := re.match(r"\[(\w+)(?:\|([\d.]+))?\]\s*(.+)", s):
        if m[1] not in MOODS:
            bad.append(f"line {n}: unknown mood [{m[1]}], use one of {', '.join(MOODS)}")
        if not chapters:
            stop(f"line {n}: narration before the first '## 00 | Title' line")
        paras.append(dict(mood=m[1], speed=float(m[2] or 1), raw=m[3], ch=len(chapters) - 1))
    elif s and not s.startswith(("#", ">", "-", "<!--")):
        bad.append(f"line {n}: not narration, visual or chapter: {s[:60]}")
if bad:
    stop("fix these lines in script.md:\n  " + "\n  ".join(bad))
if not paras:
    stop("script.md has no narration lines yet")
lines, pause = [], 0.0
for i, p in enumerate(paras):
    pause += sum(int(x) for x in re.findall(r'<break time="(\d+)ms"\s*/>', p["raw"])) / 1000
    p["text"] = re.sub(r"\s+", " ", re.sub(r"<break[^>]*>", " ", p["raw"])).strip()
    sents = [x.strip() for x in re.split(rf"{ABBR}(?<=[.!?।])[\"'”’)]*\s+|(?<=[。！？])", p["text"]) if x.strip()]
    lines += [dict(p=i, k=k, ch=p["ch"], text=t) for k, t in enumerate(sents)]


def words(t):
    c = len(re.findall(rf"[{CJK}]", t)); return len(re.sub(rf"[{CJK}]", " ", t).split()) + c / 1.8


wps = P.get("words_per_second", 2.5); total = sum(words(p["text"]) for p in paras); sec = total / wps + pause
save("lines.json", dict(lines=lines, chapters=chapters, moods=[p["mood"] for p in paras]))
say, plain = P.get("say_as", {}), "--plain" in sys.argv
out = []
for p in paras:
    t = p["raw"]
    for a, b in say.items():
        t = t.replace(a, b)
    t = re.sub(r'<break time="(\d+)ms"\s*/>', lambda m: "" if plain else "[long pause]" if int(m[1]) >= 400 else "[pause]", t)
    out.append(re.sub(r"\s+", " ", ("" if plain else f"[{p['mood']}] " + ("[slowly] " if p["speed"] < .93 else "")) + t).strip())
Path("voiceover.txt").write_text("\n\n".join(out) + "\n", "utf-8")
md, t = [f"# {P.get('title') or P['name']}", "", f"About {clock(sec)}, {round(total)} words. Numbers like 3.1 mean paragraph 3, sentence 1.", ""], 0
print(f"{round(total)} words, about {clock(sec)} (target {P['minutes']:g} min)")
for c, ch in enumerate(chapters):
    md += [f"## {ch['title']}", ""]; print(f"  {clock(t):>6}  {ch['title']}")
    for i, p in enumerate(paras):
        if p["ch"] != c:
            continue
        md += [f"> *{v}*" for q, v in visuals if q == i] + [""]
        md += [" ".join(f"`{x['p']}.{x['k']}` {x['text']}" for x in lines if x["p"] == i), ""]
        t += words(p["text"]) / wps
Path("out").mkdir(exist_ok=True); Path("out/script_for_reading.md").write_text("\n".join(md), "utf-8")
if abs(sec / 60 - P["minutes"]) > P["minutes"] * .2:
    print(f"NOTE: more than 20% away from the {P['minutes']:g}-minute target")
no = [i for i in range(len(paras)) if not any(q == i for q, _ in visuals)]
if len(no) > len(paras) * .5:
    print(f"NOTE: {len(no)} of {len(paras)} paragraphs have no [VISUAL: ...] line")
