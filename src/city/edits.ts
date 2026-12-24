// What people changed on the map by hand, with the editor (dev/edit.html): public/city/edits.json, laid over the baked city whenever it is loaded.
// The bake never touches that file, so nobody's work is lost when the city is made again.
import type { Row } from './dressing.ts';
import { lineRings } from './below.ts';

type P2 = [number, number];
/** s: 0 round, 1 tall, 2 needles; h height, r radius of the crown, metres; hue 0 green .. 1 rust; turn in radians */
export interface TreeEdit { id: string; x: number; z: number; s: number; h: number; r: number; hue: number; turn: number }
/** k: 0 street lamp, 1 globe, 2 lamp on a wooden pole, 3 five globes; turn in radians: 0 puts the arm to the north */
export interface LampEdit { id: string; x: number; z: number; k: number; turn: number }
/** A place where fares wait, moved from where the bake has it. */
export interface StopEdit { from: P2; to: P2 }
export interface Edits {
  v: 1; things: (Row & { id: string })[]; trees: TreeEdit[]; lamps: LampEdit[]; stops: StopEdit[];
  /** what is taken away of the baked city, known by where it stood; lamps: x, z, kind, turn */
  hide: { things: { kind: string; p: P2[] }[]; trees: P2[]; lamps: [number, number, number, number][] };
}
export const noEdits = (): Edits => ({ v: 1, things: [], trees: [], lamps: [], stops: [], hide: { things: [], trees: [], lamps: [] } });

const num = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v), pair = (v: any): v is P2 => Array.isArray(v) && num(v[0]) && num(v[1]);
/** A file as it may come from anybody's hand or a bad merge: what cannot be read is left out, the rest stays. */
export function readEdits(j: any): Edits {
  const e = noEdits(), L = (v: any): any[] => (Array.isArray(v) ? v : []), H = j?.hide ?? {};
  e.things = L(j?.things).filter((r) => r && typeof r.kind === 'string' && L(r.p).length && r.p.every(pair)); e.trees = L(j?.trees).filter((t) => t && [t.x, t.z, t.h, t.r, t.hue, t.turn].every(num) && [0, 1, 2].includes(t.s));
  e.lamps = L(j?.lamps).filter((l) => l && [l.x, l.z, l.turn].every(num) && [0, 1, 2, 3].includes(l.k)); e.stops = L(j?.stops).filter((s) => s && pair(s.from) && pair(s.to));
  e.hide.things = L(H.things).filter((r) => r && typeof r.kind === 'string' && L(r.p).length && r.p.every(pair)); e.hide.trees = L(H.trees).filter(pair); e.hide.lamps = L(H.lamps).filter((l) => Array.isArray(l) && l.length === 4 && l.every(num)); return e;
}
/** One thing a line: two people's changes then meet in git without a conflict, as long as they did not touch the same thing. */
export function writeEdits(e: Edits): string {
  const l = (a: unknown[], pad = '  ') => (a.length ? `[\n${a.map((x) => pad + ' ' + JSON.stringify(x)).join(',\n')}\n${pad}]` : '[]');
  return `{\n  "v": 1,\n  "things": ${l(e.things)},\n  "trees": ${l(e.trees)},\n  "lamps": ${l(e.lamps)},\n  "stops": ${l(e.stops)},\n  "hide": {\n   "things": ${l(e.hide.things, '   ')},\n   "trees": ${l(e.hide.trees, '   ')},\n   "lamps": ${l(e.hide.lamps, '   ')}\n  }\n}\n`;
}
let once: Promise<Edits> | null = null;
export const loadEdits = (): Promise<Edits> => (once ??= fetch('/city/edits.json').then((r) => (r.ok ? r.json() : null)).then(readEdits).catch(noEdits));

// ------------------------------------------------------------------ laying them over the city
const near = (a: number, b: number, c: number, d: number, r: number) => Math.abs(a - c) < r && Math.abs(b - d) < r;
export const sameThing = (r: { kind: string; p: P2[] }, h: { kind: string; p: P2[] }) => r.kind === h.kind && r.p.length === h.p.length && near(r.p[0][0], r.p[0][1], h.p[0][0], h.p[0][1], 0.06);
export const things = (rows: Row[], e: Edits): Row[] => [...(e.hide.things.length ? rows.filter((r) => !e.hide.things.some((h) => sameThing(r, h))) : rows), ...e.things];
/** Rows as Trees takes them: x y z, shape, height, crown radius, colour, turn. */
export const treeRows = (e: Edits, y: (x: number, z: number) => number): number[][] => e.trees.map((t) => [t.x, y(t.x, t.z), t.z, t.s, t.h, t.r, t.hue, t.turn]);
/** Rows of the lamps' family: eight numbers each. */
export function lampRows(rows: Float32Array, e: Edits, y: (x: number, z: number) => number): Float32Array {
  const o: number[] = []; for (let i = 0; i < rows.length; i += 8) if (!e.hide.lamps.some((h) => near(rows[i], rows[i + 2], h[0], h[1], 0.06))) for (let k = 0; k < 8; k++) o.push(rows[i + k]);
  for (const l of e.lamps) o.push(l.x, y(l.x, l.z), l.z, l.turn, l.k, l.k === 1 ? 0 : 1, 0, 0); return Float32Array.from(o);
}
/** Per kind of lamp: height of the light, length of the arm, how far it reaches, green and blue to a red of 1. */
const LIGHT = [[9.2, 2.6, 30, 0.94, 0.88], [4.6, 0, 16, 0.86, 0.68], [7.6, 1.9, 24, 0.94, 0.88], [4.6, 0, 16, 0.86, 0.68]];
const lightAt = (x: number, z: number, k: number, turn: number): P2 => [x + Math.sin(turn) * LIGHT[k][1], z - Math.cos(turn) * LIGHT[k][1]];
/** The lights themselves (public/city/lamps.json). */
export function lights<L extends { k: string; x: number; z: number }>(all: L[], e: Edits, y: (x: number, z: number) => number): L[] {
  const off = e.hide.lamps.map((h) => lightAt(h[0], h[1], h[2], h[3])), keep = off.length ? all.filter((l) => l.k !== 'street' || !off.some((o) => near(l.x, l.z, o[0], o[1], 0.4))) : all;
  return [...keep, ...e.lamps.map((l) => { const [x, z] = lightAt(l.x, l.z, l.k, l.turn), q = LIGHT[l.k]; return { k: 'street', x, y: y(l.x, l.z) + q[0], z, r: 1, g: q[3], b: q[4], i: 1, reach: q[2] } as unknown as L; })];
}

const box = (x: number, z: number, w: number, d: number, deg: number): number[] => { const c = Math.cos((deg * Math.PI) / 180), s = Math.sin((deg * Math.PI) / 180), o: number[] = []; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) o.push(x + (c * a * w - s * b * d) / 2, z + (s * a * w + c * b * d) / 2); return o; };
/** What a car cannot drive through. Cones, drums, boards and tables fly instead (dressing.ts). */
export function solidsOf(e: Edits): { rings: number[][]; posts: number[] } {
  const rings: number[][] = [], posts: number[] = [], line = (p: P2[], w: number) => rings.push(...lineRings(p, w / 2));
  for (const r of e.things) {
    const S = r.size ?? [], h = r.h ?? 0, each = (w: number, d: number) => { for (const [x, z] of r.p) rings.push(box(x, z, w, d, h)); };
    switch (r.kind) {
      case 'bed': if (r.edge !== 'none' && (r.edge_h ?? 0.4) >= 0.15 && r.p.length > 2) rings.push(r.p.flat()); break;
      case 'fence': line(r.p, 0.2); break; case 'low_wall': line(r.p, S[0] ?? 0.3); break; case 'jersey': line(r.p, 0.6); break;
      case 'planter': if ((S[0] ?? 1) > 1.6) each(2.4, 1.24); else for (const [x, z] of r.p) posts.push(x, z, 0.5); break;
      case 'bench': each(1.9, 0.6); break; case 'bike_rack': each(2, 0.7); break; case 'cabinet': each(1.3, 0.85); break; case 'map_board': each(1.2, 0.2); break;
      case 'kiosk': case 'sculpture': case 'fountain': each(Math.max(0.5, S[0] ?? 1), Math.max(0.5, S[1] ?? 1)); break; case 'statue': { const w = Math.max(0.8, (S[2] ?? 4) * 0.5); each(w, w); break; }
      case 'hydrant': for (const [x, z] of r.p) posts.push(x, z, 0.2); break; case 'flag': for (const [x, z] of r.p) posts.push(x, z, 0.3); break;
      case 'bollards': for (let i = 1; i < r.p.length; i++) { const [a, b] = [r.p[i - 1], r.p[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / (r.chain ? 2.4 : 1.8))); for (let k = i > 1 ? 1 : 0; k <= n; k++) posts.push(a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n, 0.12); } break;
    }
  }
  for (const t of e.trees) posts.push(t.x, t.z, Math.min(0.45, 0.1 + t.h * 0.015)); for (const l of e.lamps) posts.push(l.x, l.z, 0.16); return { rings, posts };
}
