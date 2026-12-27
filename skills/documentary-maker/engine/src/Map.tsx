import { geoEquirectangular, geoPath } from "d3-geo";
import React, { useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useVideoConfig } from "remotion";
import { feature } from "topojson-client";
import WORLD from "world-atlas/countries-50m.json";
import REGIONS from "./regions.json";
import { FONT, GOLD, INK, lerp, out, ramp, Shot, soft } from "./util";

// A real satellite map (NASA Blue Marble). view = [[longitude, latitude, degrees of longitude across the frame], ...]
/* eslint-disable @typescript-eslint/no-explicit-any */
const LAND = (feature(WORLD as any, (WORLD as any).objects.countries) as any).features as any[];
const cache: Record<string, Promise<HTMLImageElement>> = {};
const loadImage = (f: string) => (cache[f] ??= new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error("cannot load " + f)); i.src = staticFile(f); }));

export const WorldMap: React.FC<{ shot: Shot; t: number; d: number }> = ({ shot, t, d }) => {
  const { width: W, height: H } = useVideoConfig(); const cv = useRef<HTMLCanvasElement>(null); const [im, setIm] = useState<HTMLImageElement[] | null>(null); const [hold] = useState(() => delayRender("map pictures"));
  useLayoutEffect(() => { Promise.all(REGIONS.map((r) => loadImage(r.file))).then(setIm).catch(cancelRender); }, []);
  const V = shot.view!, n = V.length - 1, u = n ? ramp(t, 0, d) * n : 0, i = Math.min(Math.floor(u), Math.max(0, n - 1)), a = V[i], b = V[Math.min(i + 1, n)], k = soft(u - i);
  const deg = Math.exp(lerp(Math.log(a[2]), Math.log(b[2]), k)), r = b[2] / a[2];
  // when zooming, the camera centre moves so that the target stays steady on screen
  const q = Math.abs(r - 1) < 0.05 ? k : (deg - a[2]) / (b[2] - a[2]), s = W / deg;
  const lon = lerp(a[0], b[0], q), lat0 = lerp(a[1], b[1], q), hh = H / 2 / s, lat = hh >= 90 ? 0 : Math.max(-90 + hh, Math.min(90 - hh, lat0));
  const P = (x: number, y: number): [number, number] => [W / 2 + (x - lon) * s, H / 2 - (y - lat) * s];
  useLayoutEffect(() => {
    const g = cv.current?.getContext("2d"); if (!g || !im) return;
    g.fillStyle = "#06182b"; g.fillRect(0, 0, W, H); g.imageSmoothingQuality = "high";
    REGIONS.map((z, j) => ({ ...z, im: im[j], res: im[j].width / (z.e - z.w) })).filter((z, j) => j === 0 || s > z.res * 0.12).sort((x, y) => x.res - y.res).forEach((z) => {
      const x0 = Math.max(z.w, lon - W / 2 / s), x1 = Math.min(z.e, lon + W / 2 / s), y1 = Math.min(z.n, lat + H / 2 / s), y0 = Math.max(z.s, lat - H / 2 / s); if (x1 <= x0 || y1 <= y0) return;
      const [dx, dy] = P(x0, y1), kx = z.im.width / (z.e - z.w), ky = z.im.height / (z.n - z.s);
      g.drawImage(z.im, (x0 - z.w) * kx, (z.n - y1) * ky, (x1 - x0) * kx, (y1 - y0) * ky, dx, dy, (x1 - x0) * s, (y1 - y0) * s);
    });
    continueRender(hold);
  });
  const path = geoPath(geoEquirectangular().scale((s * 180) / Math.PI).translate([W / 2 - lon * s, H / 2 + lat * s]).clipExtent([[-50, -50], [W + 50, H + 50]])), Z = Math.min(W, H) / 1080;
  const vis = (o: { at?: number; out?: number }) => out(ramp(t, o.at ?? 0.2, (o.at ?? 0.2) + 0.5)) * (o.out != null ? 1 - ramp(t, o.out, o.out + 0.4) : 1);
  return (
    <AbsoluteFill>
      <canvas ref={cv} width={W} height={H} style={{ filter: "saturate(1.1) brightness(0.88) contrast(1.06)" }} />
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {shot.borders !== false && deg < 120 && LAND.map((f, j) => <path key={j} d={path(f) ?? ""} fill="none" stroke="#fff" strokeOpacity={0.35} strokeWidth={1.5 * Z} />)}
        {(shot.countries ?? []).map((c, j) => { const f = LAND.find((x) => x.properties.name === c.name); if (!f) throw new Error(`no country called "${c.name}" in the map data`); return <path key={j} d={path(f) ?? ""} fill={c.color ?? GOLD} fillOpacity={0.5 * vis(c)} stroke={c.color ?? GOLD} strokeOpacity={vis(c)} strokeWidth={4 * Z} strokeLinejoin="round" />; })}
        {(shot.routes ?? []).map((l, j) => { const p = "M" + l.points.map(([x, y]) => P(x, y).join(",")).join("L"), g = soft(ramp(t, l.at ?? 0.3, (l.at ?? 0.3) + (l.seconds ?? 2))); return g > 0 && <g key={j} fill="none" strokeLinecap="round" strokeLinejoin="round"><path d={p} pathLength={1} strokeDasharray={`${g} 2`} stroke={INK} strokeWidth={15 * Z} /><path d={p} pathLength={1} strokeDasharray={`${g} 2`} stroke={l.color ?? GOLD} strokeWidth={8 * Z} /></g>; })}
        {(shot.pins ?? []).map((p, j) => { const o = vis(p), [x, y] = P(p.lon, p.lat), w = ((t - (p.at ?? 0.2)) * 0.8) % 1; return o > 0 && <g key={j} opacity={o}><circle cx={x} cy={y} r={(12 + 44 * Math.max(0, w)) * Z} fill="none" stroke={GOLD} strokeWidth={4 * Z} opacity={1 - Math.max(0, w)} /><circle cx={x} cy={y} r={12 * Z} fill="#fff" stroke={INK} strokeWidth={5 * Z} />{p.text && <text x={x + 28 * Z} y={y + 18 * Z} fontFamily={FONT} fontSize={56 * Z} fill="#fff" stroke={INK} strokeWidth={10 * Z} paintOrder="stroke" letterSpacing={2}>{p.text}</text>}</g>; })}
      </svg>
    </AbsoluteFill>
  );
};
