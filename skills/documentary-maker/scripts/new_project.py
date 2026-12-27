#!/usr/bin/env python3
"""Create a video project folder. usage: new_project.py my-video-name [--channel channel.md] [--minutes 10] [--language en]"""
import argparse, json, shutil
from pathlib import Path
from common import SKILL, stop

a = argparse.ArgumentParser()
a.add_argument("name"); a.add_argument("--channel"); a.add_argument("--minutes", type=float, default=10); a.add_argument("--language", default="en")
a = a.parse_args()
d = Path(a.name)
if d.exists():
    stop(f"{d} already exists. Choose another name, or work inside it.")
for f in ("voice", "images", "out"):
    (d / f).mkdir(parents=True)
shutil.copytree(SKILL / "engine", d / "video", ignore=shutil.ignore_patterns("node_modules"))
p = json.loads((SKILL / "templates/project.json").read_text("utf-8"))
p.update(name=d.name, minutes=a.minutes, language=a.language)
(d / "project.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), "utf-8")
for f in ("facts.md", "style.txt"):
    shutil.copy(SKILL / "templates" / f, d / f)
c = Path(a.channel) if a.channel else d.parent / "channel.md"
if not c.exists():
    shutil.copy(SKILL / "templates/channel.md", c); print("Made", c, "- fill it in once per channel")
print("Project ready:", d.resolve())
