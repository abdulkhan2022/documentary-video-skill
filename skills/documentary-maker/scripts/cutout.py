#!/usr/bin/env python3
"""images/<id>.png on a flat green or magenta background -> transparent cut-outs in video/public/c. usage: cutout.py [C01 C02] [--strong]"""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from common import load, project, save, stop

KEY = project().get("key", "green"); strong = "--strong" in sys.argv; only = [x for x in sys.argv[1:] if not x.startswith("--")]


def cut(path):
    src = Image.open(path)
    if src.mode in ("RGBA", "LA") and np.mean(np.asarray(src.getchannel("A")) < 10) > .05:
        o = src.convert("RGBA")                                   # already transparent
    else:
        im = np.asarray(src.convert("RGB")).astype(np.float32); r, g, b = im[..., 0], im[..., 1], im[..., 2]
        excess = (lambda c: c[..., 1] - np.maximum(c[..., 0], c[..., 2])) if KEY == "green" else (lambda c: np.minimum(c[..., 0], c[..., 2]) - c[..., 1])
        ex = excess(im); bg = ex > (110 if strong else 150)
        lab, n = nd.label(bg); size = nd.sum(bg, lab, range(1, n + 1)); bg = np.isin(lab, [i + 1 for i, s in enumerate(size) if s > 25])
        if bg.mean() < .1:
            return None
        near = nd.binary_dilation(bg, iterations=6 if strong else 4)
        a = np.where(near, np.clip(1 - (ex - 12) / (120 if strong else 190), 0, 1), 1.0); a[bg] = 0
        a = np.where(a < .12, 0, np.where(a > .93, 1, a))
        kc = np.array([0, 255, 0] if KEY == "green" else [255, 0, 255], np.float32)
        c = np.where(near[..., None], np.clip((im - (1 - a[..., None]) * kc) / np.maximum(a, .15)[..., None], 0, 255), im)
        e2 = np.maximum(excess(c), 0); spill = near | (nd.binary_dilation(bg, iterations=14) & (e2 > 45))   # colour that leaked onto the edge
        for ch in ((1,) if KEY == "green" else (0, 2)):
            c[..., ch] = np.where(spill, c[..., ch] - e2, c[..., ch])
        if strong:
            a = np.minimum(a, nd.minimum_filter(a, 3))
        lab, n = nd.label(a > .3); s = nd.sum(a > .3, lab, range(1, n + 1)); ok = np.isin(lab, [i + 1 for i, v in enumerate(s) if v > 400])
        o = Image.fromarray(np.dstack([c, a * nd.binary_dilation(ok, iterations=2) * 255]).round().astype(np.uint8), "RGBA")
    box = o.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox()
    return o.crop(box) if box else None


files = {p.stem: p for p in sorted(Path("images").glob("*")) if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")}
want = [x.split("|")[0].strip() for x in Path("chars.txt").read_text("utf-8").splitlines() if x.strip() and not x.startswith("#")] if Path("chars.txt").exists() else []
odd = [n for n in files if not re.fullmatch(r"[A-Z]\d\d[a-z]?", n)]
if not files:
    stop("images/ is empty")
out = Path("video/public/c"); out.mkdir(parents=True, exist_ok=True); cuts = load("video/src/cuts.json") if Path("video/src/cuts.json").exists() else {}
done = []
for n, p in files.items():
    if n in odd or (only and n not in only):
        continue
    im = cut(p)
    if im is None:
        print(f"{n}: no flat {KEY} background found, look at {p}"); continue
    im.save(out / f"{n}.png"); cuts[n] = im.size; done.append(n)
save("video/src/cuts.json", cuts)
cols = 8; w = 220; h = 320; have = sorted(cuts); sheet = Image.new("RGB", (cols * w, -(-len(have) // cols) * h or h), "#6b7280"); d = ImageDraw.Draw(sheet)
for i, n in enumerate(have):
    im = Image.open(out / f"{n}.png"); im.thumbnail((w - 16, h - 36)); x, y = i % cols * w, i // cols * h
    if i % 2:
        d.rectangle([x, y, x + w, y + h], fill="#c9b79c")
    sheet.paste(im, (x + (w - im.width) // 2, y + h - 26 - im.height), im); d.text((x + 8, y + h - 20), n, fill="black")
Path("out").mkdir(exist_ok=True); sheet.save("out/cutouts_sheet.jpg", quality=88)
print(len(done), "cut-outs made. Look at out/cutouts_sheet.jpg")
if odd:
    print("Not named by id, skipped:", ", ".join(odd))
if [x for x in want if x not in cuts]:
    print("Still missing:", ", ".join(x for x in want if x not in cuts))
