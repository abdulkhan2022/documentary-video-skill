#!/usr/bin/env python3
"""Look at stills, render, mix and check the film.
  render.py --stills [--only 12,40-44]   one still per shot + contact sheets
  render.py --until 60                   first 60 s with sound -> out/preview.mp4
  render.py [--fresh]                    whole film -> out/film.mp4 (finished parts are reused)"""
import argparse, hashlib, json, re, subprocess, sys
from pathlib import Path
from common import clock, load, project, stop, tool

a = argparse.ArgumentParser(); a.add_argument("--stills", action="store_true"); a.add_argument("--only"); a.add_argument("--until", type=float); a.add_argument("--fresh", action="store_true"); a.add_argument("--threads", type=int)
a = a.parse_args(); project(); V = Path("video"); TL = load("video/src/timeline.json", "Run build_timeline.py first."); SH, fps, dur = TL["shots"], TL["fps"], TL["dur"]; ff = tool("ffmpeg"); npx = tool("npx")
if not (V / "node_modules").exists():
    stop("the video engine is not installed yet: run  npm install  inside video/")
Path("out").mkdir(exist_ok=True); conc = ["--concurrency", str(a.threads)] if a.threads else []


def remotion(comp, out, frames, *more):
    r = subprocess.run([npx, "remotion", "render", "src/index.ts", comp, str(Path(out).resolve()), f"--frames={frames[0]}-{frames[1]}", "--log=error", *conc, *more], cwd=V, capture_output=True, text=True)
    if r.returncode:
        stop("render failed:\n" + (r.stderr + r.stdout)[-2500:])


if a.stills:
    from PIL import Image, ImageDraw
    pick = list(range(len(SH)))
    if a.only:
        pick = sorted({i for x in a.only.split(",") for i in (range(int(x.split("-")[0]), int(x.split("-")[-1]) + 1))} & set(pick))
    if not pick:
        stop("no such shots")
    d = Path("out/stills"); d.mkdir(exist_ok=True); runs = []
    for i in pick:
        if runs and runs[-1][1] == i - 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    for lo, hi in runs:
        t = Path(f"out/stills/run_{lo}_{hi}"); remotion("Check", t, (lo, hi), "--sequence", "--image-format=jpeg", "--scale=0.34")
        for k, f in enumerate(sorted(t.glob("*.jp*g"), key=lambda f: int(re.findall(r"\d+", f.stem)[-1]))):
            f.replace(d / f"{lo + k:04d}.jpg")
        t.rmdir()
    first = Image.open(d / f"{pick[0]:04d}.jpg"); w = 420; h = round(w * first.height / first.width) + 24; cols, rows = 4, max(1, 1400 // h)
    for old in Path("out").glob("stills_*.jpg"):
        old.unlink()
    for n in range(0, len(pick), cols * rows):
        part = pick[n:n + cols * rows]; s = Image.new("RGB", (cols * w, -(-len(part) // cols) * h), "white"); dr = ImageDraw.Draw(s)
        for k, i in enumerate(part):
            im = Image.open(d / f"{i:04d}.jpg").resize((w - 4, h - 26)); s.paste(im, (k % cols * w, k // cols * h)); dr.text((k % cols * w + 6, k // cols * h + h - 20), f"shot {i}   {clock(SH[i]['s'])}", fill="black")
        s.save(f"out/stills_{n // (cols * rows) + 1}.jpg", quality=88)
    print(len(pick), "stills. Look at out/stills_*.jpg"); sys.exit()


def mix(video, out, length):
    if not Path("voice/full.wav").exists():
        stop("voice/full.wav is missing. Run align.py")
    cmd = [ff, "-y", "-loglevel", "error", "-i", str(video), "-i", "voice/full.wav"]; v = f"[1:a]aresample=48000,apad=whole_dur={length},aformat=channel_layouts=stereo"
    if Path("music.wav").exists():       # the music drops by itself under the voice
        cmd += ["-stream_loop", "-1", "-i", "music.wav"]
        g = f"{v},asplit=2[v][k];[2:a]aresample=48000,volume=0.35,afade=t=out:st={max(0, length - 5)}:d=5[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=60:release=700[d];[v][d]amix=inputs=2:duration=first:normalize=0[x]"
    else:
        print("NOTE: no music.wav, the film has voice only"); g = v + "[x]"
    subprocess.run(cmd + ["-filter_complex", g + f";[x]atrim=0:{length},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)], check=True)


ENC = ("--codec=h264", "--crf=18", "--muted")
if a.until:
    n = min(a.until, dur); remotion("Film", "out/preview_silent.mp4", (0, round(n * fps) - 1), *ENC); mix("out/preview_silent.mp4", "out/preview.mp4", n); Path("out/preview_silent.mp4").unlink(); print("out/preview.mp4", clock(n)); sys.exit()
parts = Path("out/parts"); parts.mkdir(exist_ok=True); total = round(dur * fps); step = 45 * fps; names = []
code = hashlib.sha1(b"".join(p.read_bytes() for p in sorted((V / "src").glob("*")) if p.name not in ("timeline.json", "cuts.json"))).hexdigest()
for n, f0 in enumerate(range(0, total, step)):
    f1 = min(total, f0 + step) - 1; use = [s for s in SH if s["e"] + .5 > f0 / fps and s["s"] < (f1 + 1) / fps]
    files = {V / "public/c" / f"{x['id']}.png" for s in use for x in s.get("actors", [])} | {V / "public" / s["bg"][6:] for s in use if s["bg"].startswith("image:")}
    key = hashlib.sha1((code + json.dumps([f0, f1, fps, TL["w"], use]) + "".join(f"{p}{p.stat().st_mtime_ns}" for p in sorted(files))).encode()).hexdigest()
    mp, kp = parts / f"{n:03d}.mp4", parts / f"{n:03d}.key"; names.append(mp.name)
    if not a.fresh and mp.exists() and kp.exists() and kp.read_text() == key:
        print(f"part {n + 1}: kept"); continue
    kp.unlink(missing_ok=True); remotion("Film", mp, (f0, f1), *ENC); kp.write_text(key); print(f"part {n + 1} of {-(-total // step)} done", flush=True)
(parts / "list.txt").write_text("".join(f"file '{x}'\n" for x in names)); subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(parts / "list.txt"), "-c", "copy", "out/silent.mp4"], check=True)
mix("out/silent.mp4", "out/film.mp4", dur); Path("out/silent.mp4").unlink()
info = json.loads(subprocess.run([tool("ffprobe"), "-v", "error", "-show_entries", "format=duration:stream=codec_type,duration", "-of", "json", "out/film.mp4"], capture_output=True, text=True, check=True).stdout)
r = subprocess.run([ff, "-nostats", "-hide_banner", "-i", "out/film.mp4", "-af", "ebur128=peak=true", "-vf", "scale=320:-1,blackdetect=d=0.3:pix_th=0.05,freezedetect=n=-60dB:d=4", "-f", "null", "-"], capture_output=True, text=True).stderr
print("\nout/film.mp4", clock(float(info["format"]["duration"])), "| picture and sound:", " / ".join(s["codec_type"] + " " + clock(float(s.get("duration", 0))) for s in info["streams"]))
print("loudness:", (re.findall(r"I:\s+(-?[\d.]+ LUFS)", r) or ["?"])[-1], "| black:", re.findall(r"black_start:([\d.]+)", r) or "none", "| no movement for 4 s at:", re.findall(r"freeze_start: ([\d.]+)", r) or "none")
