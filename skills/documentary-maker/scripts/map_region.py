#!/usr/bin/env python3
"""Cut a sharp close-up map from a large NASA Blue Marble picture you downloaded.
usage: map_region.py big.jpg name lon_west lon_east lat_south lat_north        example: map_region.py bm_21600.jpg paris -6 10 42 52"""
import sys
from pathlib import Path
from PIL import Image
from common import load, save, stop

if len(sys.argv) != 7:
    stop(__doc__)
Image.MAX_IMAGE_PIXELS = None; big, name = sys.argv[1:3]; w, e, s, n = map(float, sys.argv[3:])
if not (-180 <= w < e <= 180 and -90 <= s < n <= 90):
    stop("need west < east (-180 to 180) and south < north (-90 to 90)")
im = Image.open(big).convert("RGB")
if abs(im.width / im.height - 2) > .01:
    stop("this is not a whole-world picture: the width must be twice the height")
k = im.width / 360; r = im.crop((round((w + 180) * k), round((90 - n) * k), round((e + 180) * k), round((90 - s) * k)))
if r.width > 6000:
    r = r.resize((6000, round(r.height * 6000 / r.width)), Image.LANCZOS)
Path("video/public/maps").mkdir(parents=True, exist_ok=True); r.save(f"video/public/maps/{name}.jpg", quality=92)
R = [x for x in load("video/src/regions.json") if x["file"] != f"maps/{name}.jpg"] + [dict(file=f"maps/{name}.jpg", w=w, e=e, s=s, n=n)]
save("video/src/regions.json", R); print(f"maps/{name}.jpg {r.size}, {k:.0f} pixels a degree. The map uses it by itself when the camera is close.")
