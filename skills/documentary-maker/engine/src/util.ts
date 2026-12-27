export const INK = "#1e1a16";
export const GOLD = "#ffd23f";
export const FONT = "Anton, Impact, 'Arial Narrow Bold', 'Noto Sans', sans-serif";
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const ramp = (t: number, a: number, b: number) => Math.max(0, Math.min(1, (t - a) / (b - a || 1e-6)));
export const soft = (k: number) => k * k * (3 - 2 * k);
export const out = (k: number) => 1 - Math.pow(1 - k, 3);

export type Actor = { id: string; x: number; h: number; y?: number; to?: number; flip?: boolean; enter?: "left" | "right" | "up" | "fade"; at?: number; out?: number };
export type Pin = { lon: number; lat: number; text?: string; at?: number; out?: number };
export type Route = { points: [number, number][]; at?: number; seconds?: number; color?: string };
export type Country = { name: string; color?: string; at?: number; out?: number };
export type Shot = {
  s: number; e: number; bg: string; view?: number[][]; actors?: Actor[]; pins?: Pin[]; routes?: Route[]; countries?: Country[]; borders?: boolean;
  label?: string; big?: string; freeze?: number; cut?: boolean; tint?: string; tone?: string;
};
