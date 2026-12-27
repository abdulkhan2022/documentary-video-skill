#!/usr/bin/env python3
"""chars.txt + style.txt -> out/CHARACTER_PROMPTS*.txt, one paste per file. usage: build_prompts.py [--only C08,C14] [--split 25]"""
import argparse, re
from pathlib import Path
from common import SKILL, project, stop

a = argparse.ArgumentParser(); a.add_argument("--only"); a.add_argument("--split", type=int); a = a.parse_args(); P = project()
if not Path("chars.txt").exists():
    stop("chars.txt is missing. See references/05-characters.md")
L = [[y.strip() for y in x.split("|", 2)] for x in Path("chars.txt").read_text("utf-8").splitlines() if x.strip() and not x.startswith("#")]
for x in L:
    if len(x) != 3 or not re.fullmatch(r"[A-Z]\d\d[a-z]?", x[0]):
        stop(f"bad line in chars.txt (need id|who|how to draw, id like C01): {'|'.join(x)[:80]}")
ids = [x[0] for x in L]
if len(set(ids)) != len(ids):
    stop("an id is used twice in chars.txt")
if Path("script.md").exists():
    vis = " ".join(re.findall(r"\[VISUAL:.*", Path("script.md").read_text("utf-8")))
    used = set(re.findall(r"\b[CFV]\d\d[a-z]?\b", vis))
    if used - set(ids):
        print("In the script but not in chars.txt:", ", ".join(sorted(used - set(ids))))
    if set(ids) - used:
        print("In chars.txt but not in the script:", ", ".join(sorted(set(ids) - used)))
if a.only:
    want = [x.strip() for x in a.only.split(",")]
    if set(want) - set(ids):
        stop("not in chars.txt: " + ", ".join(sorted(set(want) - set(ids))))
    L = [x for x in L if x[0] in want]
key = {"green": "pure green (#00FF00)", "magenta": "pure magenta (#FF00FF)"}[P.get("key", "green")]
T = (SKILL / "templates/character_prompt_header.txt").read_text("utf-8"); style = Path("style.txt").read_text("utf-8").strip()
size = a.split or len(L); parts = [L[i:i + size] for i in range(0, len(L), size)]
desc = {x[0]: x for x in ([y.strip() for y in z.split("|", 2)] for z in Path("chars.txt").read_text("utf-8").splitlines() if z.strip() and not z.startswith("#"))}
Path("out").mkdir(exist_ok=True)
for n, part in enumerate(parts, 1):
    here = {x[0] for x in part}; body = []
    for i, who, draw in part:
        m = re.search(r"SAME FACE as (\w+)", who)
        if m and m[1] not in here and m[1] in desc:   # the master is in another file, so repeat its description
            draw += f" (For the face, {m[1]} is: {desc[m[1]][2]})"
        body.append(f"{i}\nWHO: {who}\nDRAW: {draw}")
    h = T
    for k, v in dict(N=len(part), FIRST=part[0][0], LAST=part[-1][0], KEY=key, KEYNAME=P.get("key", "green"), STYLE=style, ABOUT=P.get("title") or P["name"]).items():
        h = h.replace("{" + k + "}", str(v))
    name = "out/CHARACTER_PROMPTS" + ("_MISSING" if a.only else "") + (f"_{n}" if len(parts) > 1 else "") + ".txt"
    Path(name).write_text(h.rstrip() + "\n\n" + "\n\n".join(body) + "\n", "utf-8"); print(name, "-", len(part), "images")
if len(L) > 30 and not a.split:
    print("NOTE: long batches tend to repeat faces. --split 25 makes smaller files.")
