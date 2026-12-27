import React from "react";
import { INK } from "./util";

// Starter places. Copy one, rename it and draw the real place: far, middle and near layers, one light source, ink outlines.
// Each set fills a 1920 x 1080 box. Feet stand at about y = 1000. t is the time in the shot, for small movements.
type Set = React.FC<{ t: number }>;
const L = { stroke: INK, strokeWidth: 5, strokeLinejoin: "round" as const };
const rnd = (n: number) => { const x = Math.sin(n * 127.1) * 43758.5; return x - Math.floor(x); };
const Sky: React.FC<{ a: string; b: string; id: string }> = ({ a, b, id }) => <><defs><linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={a} /><stop offset="1" stopColor={b} /></linearGradient></defs><rect x={-200} y={-200} width={2320} height={1480} fill={`url(#${id})`} /></>;
const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => <path transform={`translate(${x},${y}) scale(${s})`} d="M0,40Q-50,40-45,5Q-40,-25-5,-20Q10,-60 55,-45Q95,-70 120,-25Q165,-25 160,15Q155,40 120,40Z" fill="#fff" opacity={0.85} />;
const Hills: React.FC<{ y: number; c: string }> = ({ y, c }) => <path d={`M-200,${y}Q150,${y - 170} 520,${y - 30}T1150,${y - 60}T1700,${y - 90}T2120,${y}V1300H-200Z`} fill={c} {...L} />;

const Room: Set = ({ t }) => <><rect x={-200} y={-200} width={2320} height={1080} fill="#8a5f45" /><rect x={-200} y={640} width={2320} height={240} fill="#6d4533" {...L} />
  <rect x={-200} y={870} width={2320} height={420} fill="#4c3126" {...L} />{[0, 1, 2, 3, 4, 5].map((i) => <path key={i} d={`M${i * 420 - 200},880L${i * 560 - 540},1290`} stroke={INK} strokeWidth={3} opacity={0.5} />)}
  <rect x={1230} y={120} width={380} height={440} fill="#f6d99a" {...L} strokeWidth={14} /><path d="M1420,120V560M1230,330H1610" stroke={INK} strokeWidth={9} /><path d="M1230,560L760,1290H1500L1610,560Z" fill="#ffe9ae" opacity={0.17 + 0.02 * Math.sin(t)} />
  <rect x={250} y={170} width={270} height={330} fill="#c9a24a" {...L} /><rect x={280} y={200} width={210} height={270} fill="#58705f" {...L} /></>;
const Street: Set = ({ t }) => <><Sky a="#8fc3dd" b="#f7e6c0" id="st" /><Cloud x={300 + t * 9} y={170} s={1.3} /><Cloud x={1350 + t * 6} y={110} s={1} />
  {[0, 1, 2, 3, 4, 5, 6].map((i) => { const h = 380 + rnd(i) * 240, x = i * 300 - 120; return <g key={i}><path d={`M${x},880V${880 - h}L${x + 150},${800 - h}L${x + 300},${880 - h}V880Z`} fill={["#c98a5e", "#d9b27c", "#a86f55", "#cfa58a"][i % 4]} {...L} />{[0, 1].map((a) => [0, 1, 2].map((b) => 880 - h + 60 + b * 130 < 740 && <rect key={`${a}${b}`} x={x + 55 + a * 120} y={880 - h + 50 + b * 130} width={64} height={82} fill="#425a66" {...L} />))}<rect x={x + 118} y={770} width={66} height={110} fill="#5a3a2a" {...L} /></g>; })}
  <rect x={-200} y={878} width={2320} height={420} fill="#b9a488" {...L} /><path d="M-200,935H2120" stroke={INK} strokeWidth={3} opacity={0.4} /></>;
const Field: Set = ({ t }) => <><Sky a="#7fb7d9" b="#f4eccb" id="fi" /><Cloud x={200 + t * 9} y={200} s={1.5} /><Cloud x={1200 + t * 7} y={130} s={1.1} /><Hills y={720} c="#8fae8c" /><Hills y={820} c="#7a9a5e" /><rect x={-200} y={860} width={2320} height={430} fill="#94a858" />
  {Array.from({ length: 40 }, (_, i) => { const x = rnd(i) * 2100 - 90, y = 890 + rnd(i + 50) * 190; return <path key={i} d={`M${x},${y}q${4 + 3 * Math.sin(t * 2 + i)},-22 2,-34M${x + 9},${y}q8,-16 12,-26`} stroke="#5d7437" strokeWidth={5} fill="none" strokeLinecap="round" />; })}</>;
const Sea: Set = ({ t }) => <><Sky a="#9cc4d8" b="#f3dcb4" id="se" /><circle cx={1420} cy={430} r={80} fill="#fff3cf" /><Cloud x={260 + t * 8} y={210} s={1.4} />
  {[0, 1, 2, 3, 4].map((i) => { const y = 600 + i * 120, o = ((t * (18 + i * 8)) % 240) - 240; return <path key={i} d={`M${o - 200},${y}` + Array.from({ length: 13 }, () => `q60,${-20 - i * 5} 120,0t120,0`).join("") + `V1300H-400Z`} fill={["#5e97ae", "#4c849e", "#3b708c", "#2d5c78", "#214a64"][i]} stroke={INK} strokeWidth={3} strokeOpacity={0.45} />; })}</>;
const Night: Set = ({ t }) => <><Sky a="#0a1430" b="#33406b" id="ni" />{Array.from({ length: 70 }, (_, i) => <circle key={i} cx={rnd(i) * 1920} cy={rnd(i + 99) * 620} r={1.5 + rnd(i + 7) * 2.5} fill="#fff" opacity={0.5 + 0.4 * Math.sin(t * 1.5 + i)} />)}<circle cx={1500} cy={230} r={85} fill="#f6efd2" /><Hills y={830} c="#1c2748" /><rect x={-200} y={900} width={2320} height={400} fill="#121a33" {...L} /></>;
const Plain: Set = () => <><Sky a="#3a3148" b="#171320" id="pl" /><ellipse cx={960} cy={620} rx={900} ry={520} fill="#8f7a94" opacity={0.22} /></>;

export const SETS: Record<string, Set> = {
  room: Room,
  street: Street,
  field: Field,
  sea: Sea,
  night: Night,
  plain: Plain,
};
