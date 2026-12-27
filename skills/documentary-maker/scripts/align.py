#!/usr/bin/env python3
"""voice/* + lines.json -> timing.json, voice/full.wav, out/subtitles.srt, out/chapters.txt. Runs on this computer; the speech model is downloaded once."""
import functools, hashlib, json, re, subprocess, unicodedata
from pathlib import Path
import numpy as np
from common import CJK, clock, load, project, save, stop, tokens, tool

P = project(); D = load("lines.json", "Run build_script.py first."); S = D["lines"]; ff = tool("ffmpeg")
# ---- 1. join the recordings
parts = [p for p in sorted(Path("voice").glob("*")) if p.suffix.lower() in (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg") and p.name != "full.wav"]
if not parts:
    stop("no recording in voice/")
cmd = [ff, "-y", "-loglevel", "error"] + [x for p in parts for x in ("-i", str(p))]
join = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono[a{i}];" for i in range(len(parts))) + "".join(f"[a{i}]" for i in range(len(parts)))
subprocess.run(cmd + ["-filter_complex", join + f"concat=n={len(parts)}:v=0:a=1[o]", "-map", "[o]", "voice/full.wav"], check=True)
pcm = np.frombuffer(subprocess.run([ff, "-loglevel", "error", "-i", "voice/full.wav", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
dur = len(pcm) / 16000; print("voice:", ", ".join(p.name for p in parts), clock(dur))
# ---- 2. transcribe (kept, so a second run is quick)
name = P.get("whisper_model", "small"); key = hashlib.sha1(pcm.tobytes() + name.encode()).hexdigest(); cache = Path("voice/heard.json")
heard = json.loads(cache.read_text("utf-8")) if cache.exists() else {}
if heard.get("key") != key:
    from faster_whisper import WhisperModel
    print(f"listening with the '{name}' speech model ...")
    seg, _ = WhisperModel(name, device="cpu", compute_type="int8").transcribe(pcm, language=P["language"], word_timestamps=True, condition_on_previous_text=False)
    heard = dict(key=key, words=[[w.word.strip(), round(w.start, 2), round(w.end, 2)] for s in seg for w in s.words]); save(cache, heard)
W = heard["words"]


# ---- 3. match script words to heard words
def norm(t):
    t = unicodedata.normalize("NFKD", t.lower()); return "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in t if c.isalpha() or c.isdigit())


@functools.lru_cache(None)
def sim(a, b):
    if a == b:
        return 1.0
    if max(len(a), len(b)) > 2.5 * min(len(a), len(b)):
        return 0.0
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1):
            c.append(min(p[j] + 1, c[-1] + 1, p[j - 1] + (x != y)))
        p = c
    return 1 - p[-1] / max(len(a), len(b))


A = [(i, norm(t)) for i, s in enumerate(S) for t in tokens(s["text"]) if norm(t)]; B = []
for w, s, e in W:
    q = [c for c in w if norm(c)] if re.search(f"[{CJK}]", w) else [w]
    B += [(norm(c), s + (e - s) * k / len(q), s + (e - s) * (k + 1) / len(q)) for k, c in enumerate(q) if norm(c)]
n, m = len(A), len(B)
if not m:
    stop("no speech found in the recording")
band = max(200, abs(n - m) + 150); Q = np.full((n + 1, m + 1), -1e9, np.float32); Q[0] = 0; Q[:, 0] = 0; K = np.zeros((n + 1, m + 1), np.int8)
for i in range(1, n + 1):
    c = int(i * m / n); wa = .5 + .25 * min(4, len(A[i - 1][1]))
    for j in range(max(1, c - band), min(m, c + band) + 1):
        v = Q[i - 1, j - 1] + (2 * sim(A[i - 1][1], B[j - 1][0]) - .8) * wa; u = Q[i - 1, j] - .25; l = Q[i, j - 1] - .25
        k = 0 if v >= u and v >= l else 1 if u >= l else 2; Q[i, j] = (v, u, l)[k]; K[i, j] = k
T = [None] * n; hit = [0] * n; said = [0] * m; i, j = n, int(np.argmax(Q[n]))
while i > 0 and j > 0:
    if K[i, j] == 0:
        if sim(A[i - 1][1], B[j - 1][0]) >= .5:
            T[i - 1] = (B[j - 1][1], B[j - 1][2]); hit[i - 1] = said[j - 1] = 1
        i -= 1; j -= 1
    elif K[i, j] == 1:
        i -= 1
    else:
        j -= 1
i = 0
while i < n:                                                      # words that were not matched share the time between their neighbours
    if T[i] is None:
        j = i
        while j < n and T[j] is None:
            j += 1
        p = T[i - 1][1] if i else 0; q = max(p, T[j][0]) if j < n else max(p, W[-1][2]); z = [len(A[k][1]) + 1 for k in range(i, j)]; t = p
        for k, l in zip(range(i, j), z):
            d = (q - p) * l / sum(z); T[k] = (t, t + d); t += d
        i = j
    else:
        i += 1
got = {}
for (i, _), t, h in zip(A, T, hit):
    got.setdefault(i, []).append((t, h))
for i, s in enumerate(S):
    g = got.get(i); prev = S[i - 1]["e"] if i else 0
    s["s"], s["e"] = (g[0][0][0], g[-1][0][1]) if g else (prev, prev); s["heard"] = round(sum(h for _, h in g) / len(g), 2) if g else 0
    it = iter(g or []); s["w"] = [[tk, *(next(it)[0] if norm(tk) else (None, None))] for tk in tokens(s["text"])]
# ---- 4. move each sentence start to the end of the pause before it
hop = 320; rms = np.sqrt(np.add.reduceat(pcm ** 2, np.arange(0, len(pcm), hop)) / hop + 1e-12); quiet = rms < max(.004, np.percentile(rms, 97) * .045); gaps = []; i = 0
while i < len(quiet):
    j = i
    while j < len(quiet) and quiet[j]:
        j += 1
    if j - i >= 8:
        gaps.append((i * .02, j * .02))
    i = max(j, i + 1)
for k in range(1, len(S)):
    x = S[k]["s"]; c = [(abs(g[1] - x) - .35 * min(1, g[1] - g[0]), g) for g in gaps if abs(g[1] - x) < .9 and g[1] > S[k - 1]["s"] + .25]
    if c:
        g = min(c)[1]; S[k]["s"] = g[1]; S[k - 1]["e"] = g[0]
for s in S:
    s["s"], s["e"] = round(s["s"], 2), round(max(s["e"], s["s"] + .1), 2)
# ---- 5. subtitles in the script's own spelling
cues = []
for s in S:
    cur = []
    for i, w in enumerate(s["w"]):
        cur.append(w); tx = "".join(x[0] for x in cur).strip(); rest = "".join(x[0] for x in s["w"][i + 1:]); wide = len(re.findall(f"[{CJK}]", tx)) > len(tx) / 2; lim = 20 if wide else 52
        if len(rest) > lim / 4 and (len(tx) > lim or (len(tx) > lim * .65 and tx[-1] in ",;:—、，।")):
            cues.append(cur); cur = []
    if cur:
        cues.append(cur)
C = []
for c in cues:
    t = [x for x in c if x[1] is not None]
    if t:
        C.append([t[0][1], t[-1][2], "".join(x[0] for x in c).strip()])
for i, a in enumerate(C):
    nx = C[i + 1][0] if i + 1 < len(C) else dur; a[1] = max(a[0] + .3, min(max(a[1] + .25, a[0] + .9), nx - .02))
Path("out").mkdir(exist_ok=True)
Path("out/subtitles.srt").write_text("\n".join(f"{i}\n{clock(a, True)} --> {clock(b, True)}\n{t}\n" for i, (a, b, t) in enumerate(C, 1)), "utf-8")
start = [0.0 if not i else next((s["s"] for s in S if s["p"] >= c["p"]), dur) for i, c in enumerate(D["chapters"])]
Path("out/chapters.txt").write_text("".join(f"{clock(int(t))} {c['title']}\n" for t, c in zip(start, D["chapters"])), "utf-8")
save("timing.json", dict(dur=round(dur + 1.5, 2), lines=S, chapters=[dict(c, s=round(t, 2)) for t, c in zip(start, D["chapters"])]))
# ---- 6. report
wps = len(A) / max(1, dur); print(f"{sum(hit)} of {n} words matched, {len(C)} subtitle cues, speed {wps:.2f} words a second")
rate = np.median([len(s["text"]) / max(.1, s["e"] - s["s"]) for s in S]); odd = []
for s in S:
    r = len(s["text"]) / max(.1, s["e"] - s["s"]); why = "not heard, maybe skipped" if s["heard"] < .25 else "very long, maybe a retake, or a number written differently" if r < rate * .4 and s["e"] - s["s"] > 3 else "very short" if r > rate * 2.5 else ""
    if why:
        odd.append(f"  {s['p']}.{s['k']} at {clock(s['s'])}, {s['e'] - s['s']:.1f} s: {why}: {s['text'][:60]}")
j = 0
while j < m:                                                      # speech that is not in the script
    k = j
    while k < m and not said[k]:
        k += 1
    if k - j >= 5 and B[k - 1][2] - B[j][1] > 1.2:
        a, b = B[j][1], B[k - 1][2]; odd.append(f"  extra speech from {clock(a)} to {clock(b)}, maybe a retake: " + " ".join(w[0] for w in W if a - .05 <= w[1] <= b)[:70])
    j = max(k, j + 1)
print("Every sentence has a normal length." if not odd else "Listen to these:\n" + "\n".join(odd))
