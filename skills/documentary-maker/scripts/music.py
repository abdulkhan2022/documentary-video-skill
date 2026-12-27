#!/usr/bin/env python3
"""A quiet, original background score, made from nothing but maths, so there is no copyright claim. Mood follows the chapters.
timing.json + lines.json -> music.wav      usage: music.py [--seconds 60]"""
import collections, sys, wave
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter
from common import load, stop

T = load("timing.json", "Run align.py first."); L = load("lines.json"); SR = 44100
dur = float(sys.argv[sys.argv.index("--seconds") + 1]) if "--seconds" in sys.argv else T["dur"]
MODE = dict(calm="major", excited="minor", scared="sombre", sad="elegy")
PROG = dict(minor=[[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]], sombre=[[50, 53, 57], [43, 46, 50], [46, 50, 53], [45, 49, 52]],
            elegy=[[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 48, 52]], major=[[50, 54, 57], [45, 49, 52], [47, 50, 54], [43, 47, 50]])
para = {s["p"]: s["ch"] for s in L["lines"]}
sect = [(c["s"], MODE[collections.Counter(m for p, m in enumerate(L["moods"]) if para.get(p) == i).most_common(1)[0][0]] if i in para.values() else "major") for i, c in enumerate(T["chapters"])]
hz = lambda m: 440 * 2 ** ((m - 69) / 12); BEAT = 60 / 72; BAR = 4 * BEAT; bars = int(dur / BAR) + 2
mode = [next(m for s, m in reversed(sect) if s <= b * BAR + .01) if sect[0][0] <= b * BAR + .01 else sect[0][1] for b in range(bars)]
chord = lambda b: PROG[mode[min(b, bars - 1)]][b % 4]; notes = []
for b in range(bars):
    c = chord(b); up = [c[0] + 12, c[1] + 12, c[2] + 12, c[0] + 24, c[2] + 12, c[1] + 24]
    if mode[b] == "elegy":
        notes += [((b * 4 + s) * BEAT, [c[0] + 24, c[2] + 12, c[1] + 24, c[0] + 24][k], .055, 2.2) for k, s in enumerate((0, 1.5, 2, 3))]
    elif mode[b] == "minor":
        notes += [((b * 4 + k / 2) * BEAT, up[k % 6], .03, 1.1) for k in range(8)]
    else:
        notes += [((b * 4 + k) * BEAT, up[k], .035, 1.8) for k in range(4)]


def pads(t):
    o = np.zeros(len(t)); bi = (t / BAR).astype(int)
    for b in np.unique(bi):
        m = bi == b; tt = t[m]; f = np.clip((tt - b * BAR) / 1.2, 0, 1)
        for bb, w in ((b, f), (b - 1, 1 - f)):
            if bb < 0:
                continue
            c = chord(bb)
            for k, x in enumerate(c + [c[0] + 12]):
                for det in (-.0035, 0, .0035):
                    ph = 2 * np.pi * hz(x) * (1 + det) * tt + .8 * np.sin(2 * np.pi * .17 * tt + k); o[m] += (np.sin(ph) + .18 * np.sin(2 * ph)) * w * .011
            o[m] += np.sin(2 * np.pi * hz(c[0] - 12) * tt) * w * .045
    return o


def piano(t):
    o = np.zeros(len(t))
    for s, x, a, d in notes:
        if s > t[-1] or s + d * 3 < t[0]:
            continue
        i = max(0, int((s - t[0]) * SR)); tt = t[i:] - s; tt = tt[tt < d * 3]
        if len(tt):
            f = hz(x); o[i:i + len(tt)] += a * np.minimum(1, tt / .008) * np.exp(-tt / d) * (np.sin(2 * np.pi * f * tt) + .35 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 2))
    return o


n = int(SR * dur); ti = np.arange(int(2.4 * SR)) / SR; ir = lfilter(*butter(2, 3500 / (SR / 2)), np.random.default_rng(11).standard_normal(len(ti)) * np.exp(-ti * 2.6))
ir[0] = 0; ir *= .14 / np.abs(ir).max(); lb, la = butter(2, 1400 / (SR / 2)); zi = np.zeros(2); tail = np.zeros(len(ir) - 1)
with wave.open("music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    for a in range(0, n, SR * 10):
        t = np.arange(a, min(n, a + SR * 10)) / SR; dry, zi = lfilter(lb, la, pads(t) + piano(t), zi=zi); wet = fftconvolve(dry, ir); wet[:len(tail)] += tail[:len(wet)]
        y = (dry * .8 + wet[:len(dry)]) * np.minimum(1, t / 3) * np.clip((dur - t) / 5, 0, 1); z = wet[len(dry):]; tail = np.concatenate([z, np.zeros(max(0, len(ir) - 1 - len(z)))])[:len(ir) - 1]
        w.writeframes((np.clip(np.stack([y, np.roll(y, 220) * .96], 1) * .6, -1, 1) * 32767).astype(np.int16).tobytes())
print("music.wav", round(dur), "s,", len(sect), "chapters")
