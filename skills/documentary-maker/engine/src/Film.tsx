import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import CUTS from "./cuts.json";
import { WorldMap } from "./Map";
import { SETS } from "./sets";
import TL from "./timeline.json";
import { Actor, FONT, GOLD, INK, lerp, out, ramp, Shot, soft } from "./util";

const SHOTS = TL.shots as unknown as Shot[];
const SIZE = CUTS as unknown as Record<string, [number, number]>;
const FADE = 0.4;

const Person: React.FC<{ a: Actor; t: number; d: number }> = ({ a, t, d }) => {
  const { width: W, height: H } = useVideoConfig(); const [w, h] = SIZE[a.id], ph = a.h * H, pw = (ph * w) / h, at = a.at ?? 0;
  const k = out(ramp(t, at, at + 0.55)), gone = a.out != null ? ramp(t, a.out, a.out + 0.35) : 0, go = a.to != null ? soft(ramp(t, at, d)) : 0;
  const x = lerp(a.x, a.to ?? a.x, go) * W + (a.enter === "left" ? -(1 - k) * W * 0.5 : a.enter === "right" ? (1 - k) * W * 0.5 : 0), foot = (a.y ?? 0.95) * H + (a.enter === "up" ? (1 - k) * ph : 0);
  const person = /^[CF]/.test(a.id), step = a.to != null && person ? Math.abs(Math.sin(t * 6)) * ph * 0.012 : 0, breathe = person ? 1 + 0.006 * Math.sin(t * 2.2 + a.x * 9) : 1;
  if (t < at) return null;
  return (
    <div style={{ position: "absolute", left: x - pw / 2, top: foot - ph - step, width: pw, height: ph, opacity: (a.enter === "fade" || at > 0 ? ramp(t, at, at + 0.3) : 1) * (1 - gone) }}>
      {(a.y ?? 0.95) > 0.75 && <div style={{ position: "absolute", left: "8%", width: "84%", height: ph * 0.045, top: ph * 0.978 + step, borderRadius: "50%", background: "#000", opacity: 0.28, filter: "blur(6px)" }} />}
      <Img src={staticFile(`c/${a.id}.png`)} style={{ position: "absolute", width: "100%", height: "100%", transformOrigin: "50% 100%", transform: `scale(${a.flip ? -1 : 1},${breathe}) rotate(${a.to != null && person ? Math.sin(t * 6) * 0.8 : 0}deg)` }} />
    </div>
  );
};

const Scene: React.FC<{ s: Shot; time: number }> = ({ s, time }) => {
  const { width: W, height: H } = useVideoConfig(); const d = s.e - s.s, real = Math.max(0, time - s.s), t = s.freeze != null ? Math.min(real, s.freeze) : real, Z = Math.min(W, H) / 1080, Place = SETS[s.bg];
  const [a, b] = s.bg === "map" ? [[0.5, 0.5, 1], [0.5, 0.5, 1]] : [s.view?.[0] ?? [0.5, 0.5, 1.02], s.view?.[s.view.length - 1] ?? [0.5, 0.52, 1.1]], k = soft(ramp(t, 0, d));
  const z = Math.max(1, lerp(a[2], b[2], k)), half = 0.5 / z, cx = Math.max(half, Math.min(1 - half, lerp(a[0], b[0], k))), cy = Math.max(half, Math.min(1 - half, lerp(a[1], b[1], k)));
  const show = (at: number) => out(ramp(real, at, at + 0.35));
  return (
    <AbsoluteFill style={{ background: "#111", overflow: "hidden" }}>
      <AbsoluteFill style={{ transformOrigin: "0 0", transform: `translate(${W / 2 - cx * z * W}px,${H / 2 - cy * z * H}px) scale(${z})` }}>
        {s.bg === "map" ? <WorldMap shot={s} t={t} d={d} /> : s.bg.startsWith("image:") ? <Img src={staticFile(s.bg.slice(6))} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : <svg width={W} height={H} viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMax slice"><Place t={t} /></svg>}
        {s.tint && <AbsoluteFill style={{ background: s.tint }} />}
        {(s.actors ?? []).map((p, i) => <Person key={i} a={p} t={t} d={d} />)}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,.42))" }} />
      {s.label && <div style={{ position: "absolute", left: 70 * Z, top: 60 * Z, fontFamily: FONT, fontSize: 50 * Z, letterSpacing: 2, color: INK, background: GOLD, padding: `${8 * Z}px ${24 * Z}px`, border: `${4 * Z}px solid ${INK}`, opacity: show(0.3) }}>{s.label}</div>}
      {s.big && <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", textAlign: "center", fontFamily: FONT, fontSize: 210 * Z, lineHeight: 1.05, color: "#fff", WebkitTextStroke: `${14 * Z}px ${INK}`, paintOrder: "stroke fill", opacity: show(0.2), transform: `scale(${lerp(0.9, 1, show(0.2))})` }}>{s.big}</AbsoluteFill>}
    </AbsoluteFill>
  );
};

const At: React.FC<{ time: number; only?: boolean }> = ({ time, only }) => {
  let i = SHOTS.length - 1; while (i > 0 && time < SHOTS[i].s) i--;
  const s = SHOTS[i], fading = !only && i > 0 && s.cut === false && time < s.s + FADE;
  return <AbsoluteFill>{fading && <Scene key={i - 1} s={SHOTS[i - 1]} time={time} />}<AbsoluteFill key={i} style={{ opacity: fading ? ramp(time, s.s, s.s + FADE) : 1 }}><Scene s={s} time={time} /></AbsoluteFill></AbsoluteFill>;
};
export const Film: React.FC = () => <At time={useCurrentFrame() / useVideoConfig().fps} />;
export const Check: React.FC = () => { const s = SHOTS[useCurrentFrame()]; return <At only time={s.s + (s.e - s.s) * 0.75} />; };
