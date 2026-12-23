// The places of the game (garages, fuel, hiding places, paint shops, impound yards, breakers), the power lines, the edge of the
// map and the police's barriers: merged into one mesh cut into chunks; the breakers fall in the vertex shader.
import * as THREE from 'three/webgpu';
import { Fn, abs, attribute, cameraPosition, clamp, cos, cross, exp, float, int, length, max, mix, normalize, positionGeometry, positionWorld, sin, smoothstep, uniformArray, varying, vec3, vec4 } from 'three/tsl';
import type { BreakerState, PoiKind, Roadblock } from '../core/types';
import { by } from '../core/quality';
import { Rng } from '../core/math';
import { U } from '../render/kit';
import type { CityData, Lot } from './cityQuery';
import { Chunk, Chunks, Sight } from './chunks';
import type { Tiles } from './textures';
import { C, Flock, Prop, propMaterial, signUv } from './props';

const f: any = float, v3: any = vec3;
export const POI_COLOR: Partial<Record<PoiKind, [number, number, number]>> = { garage: [0.06, 1, 0.22], fuel: [0.05, 0.8, 1], hide: [0.08, 0.28, 1], paint: [1, 0.1, 0.5], breaker: [1, 0.36, 0.03], impound: [1, 0.66, 0.1] };
type V = [number, number, number];
/** signs.png: the last five shop signs belong to the places. */
const SIGN = { impound: 43, deck: 44, wash: 45, paint: 47, garage: 21 };

export interface Furn { lamps: number[][]; signals: number[][]; poles: number[][][]; small: number[][]; ends: number[][]; wire: number[][][]; masts: number[][]; fences?: number[][] }

export function fixedThings(T: Tiles, city: CityData, furn: Furn) {
  const p = new Prop(), marks: number[] = [], done = () => marks.push(p.i.length);
  for (const l of city.lots) { lot(p, l, city); done(); }
  for (const row of furn.poles) { wires(p, row, city); done(); }
  for (const row of furn.wire) for (let i = 0; i + 1 < row.length; i += 6) { contact(p, row.slice(i, i + 7)); done(); }
  for (const r of furn.fences ?? []) fence(p, r, city, done);
  for (const m of furn.masts) { mast(p, m); done(); }
  for (const e of furn.ends) { closed(p, e, city); done(); }
  border(p, city, done);
  const geo = p.still(), all = Uint32Array.from(p.i), chunks: Chunk[] = [];
  let s = 0; for (const e of marks) { if (e > s) { const c: Chunk = { x0: 1e9, y0: 1e9, z0: 1e9, x1: -1e9, y1: -1e9, z1: -1e9, start: s, count: e - s }; for (let i = s; i < e; i++) { const v = p.i[i] * 3; c.x0 = Math.min(c.x0, p.p[v]); c.x1 = Math.max(c.x1, p.p[v]); c.y0 = Math.min(c.y0, p.p[v + 1]); c.y1 = Math.max(c.y1, p.p[v + 1]); c.z0 = Math.min(c.z0, p.p[v + 2]); c.z1 = Math.max(c.z1, p.p[v + 2]); } chunks.push(c); } s = e; }
  const set = new Chunks(geo, all, chunks, by(420, 700), 0, 60, [6, 0]), mesh = set.mesh(propMaterial(T, { still: true }), 'fixed'); mesh.castShadow = true;
  return { mesh, set };
}

function lot(p: Prop, l: Lot, city: CityData) {
  const [tx, tz] = l.t, [nx, nz] = l.n, w = l.w / 2, d = l.d, at = (x: number, s: number): [number, number] => [l.front[0] + tx * x + nx * s, l.front[1] + tz * x + nz * s], [mx, mz] = at(0, d / 2), g = city.height(mx, mz);
  /** a box: from x0..x1 along the street, d0..d1 in depth, y0..y1 */
  const B = (x0: number, x1: number, d0: number, d1: number, y0: number, y1: number) => { const [x, z] = at((x0 + x1) / 2, (d0 + d1) / 2); p.box(x, g + y0, z, tx, tz, (x1 - x0) / 2, (d1 - d0) / 2, y1 - y0, p.code, true); };
  const face = (k: number, x: number, s: number, y: number, W: number, h: number) => { const [a, b] = at(x, s); p.set(C.sign, 1).plate(a, g + y, b, -nz, nx, W, h, signUv(k)); };
  const wall = (): Prop => p.set(C.brick, 0.17, 0.075, 0.05);
  if (l.kind === 'garage' || l.kind === 'paint') {
    const pink = l.kind === 'paint', c: V = pink ? [1, 0.08, 0.45] : [0.05, 1, 0.2], H = 5.4; if (pink) p.set(C.concrete, 0.2, 0.19, 0.2); else wall();
    B(-w, -w + 0.6, 2, d, -1, H); B(w - 0.6, w, 2, d, -1, H); B(-w, w, d - 0.6, d, -1, H); B(-w, -w + 2.6, 2, 2.6, -1, H); B(w - 2.6, w, 2, 2.6, -1, H); B(-w + 2.6, w - 2.6, 2, 2.6, 3.9, H);
    p.set(C.concrete, 0.24); B(-w - 0.25, w + 0.25, 1.75, d + 0.25, H, H + 0.35); p.set(C.sheet, 0.3); B(-w + 2.6, w - 2.6, 2.7, 3.1, 3.55, 3.9);
    p.set(C.neon, ...c); B(-w + 2.45, -w + 2.57, 1.9, 1.98, 0.2, 4.05); B(w - 2.57, w - 2.45, 1.9, 1.98, 0.2, 4.05); B(-w + 2.45, w - 2.45, 1.9, 1.98, 4.0, 4.12); B(-w + 0.1, w - 0.1, 1.72, 1.76, H + 0.08, H + 0.2);
    for (const x of [-w * 0.45, w * 0.45]) { p.set(C.neon, pink ? 1 : 0.75, pink ? 0.55 : 1, pink ? 0.8 : 0.8); B(x - 0.12, x + 0.12, 4.5, d - 3, H - 0.28, H - 0.2); }
    p.set(C.sheet, 0.12, 0.13, 0.14); B(-w + 0.8, -w + 1.5, 6, d - 2, 0, 1.9); p.set(C.paint, 0.3, 0.03, 0.02); B(w - 1.7, w - 0.8, 9, 11, 0, 1.35); B(w - 1.6, w - 0.9, 12, 13, 0, 1.0); p.set(C.wood, 0.2, 0.13, 0.08); B(-3, 3, d - 1.5, d - 0.8, 0.85, 0.95); if (pink) for (let k = 0; k < 7; k++) { const h = k / 7; p.set(C.paint, 0.5 * Math.abs(Math.sin(h * 6)), 0.45 * Math.abs(Math.sin(h * 6 + 2)), 0.5 * Math.abs(Math.sin(h * 6 + 4))); const [x, z] = at(-2.6 + k * 0.85, d - 1.15); p.pole(x, g + 0.95, z, 0.16, 0.16, 0.42, 8, true); }
    face(pink ? SIGN.paint : SIGN.garage, 0, 1.68, 4.22, pink ? 4.6 : 5.2, 1.05);
  } else if (l.kind === 'canopy') {                                            // a real filling station: its roof is a building; here the pumps under it (evenly set)
    const n = l.w < 11 ? 1 : l.w < 24 ? 2 : 4, rows = d > 13 ? [0.27, 0.73] : [0.5];
    for (let i = 0; i < n; i++) for (const r of rows) {
      const x = (-0.5 + (i + 0.5) / n) * l.w, s = r * d; p.set(C.concrete, 0.3); B(x - 0.5, x + 0.5, s - 2, s + 2, -0.4, 0.16);
      for (const o of [-1.1, 1.1]) { p.set(C.paint, 0.42, 0.43, 0.43); B(x - 0.3, x + 0.3, s + o - 0.42, s + o + 0.42, 0.16, 1.75); p.set(C.paint, 0.08, 0.085, 0.09); B(x - 0.32, x + 0.32, s + o - 0.44, s + o + 0.44, 1.45, 1.8); p.set(C.neon, 0.5, 0.8, 0.75); for (const e of [-0.325, 0.325]) B(x + e - 0.005, x + e + 0.005, s + o - 0.24, s + o + 0.24, 1.05, 1.3); p.set(C.paint, 0.02); B(x - 0.06, x + 0.06, s + o + 0.4, s + o + 0.48, 0.6, 1.4); }
    }
  } else if (l.kind === 'deck') {
    for (const y of [3.3, 6.6]) { p.set(C.concrete, 0.29); B(-w, w, 0.6, d, y, y + 0.35); B(-w, w, 0.6, 0.85, y + 0.35, y + 1.3); B(-w, -w + 0.25, 0.6, d, y + 0.35, y + 1.3); B(w - 0.25, w, 0.6, d, y + 0.35, y + 1.3); }
    p.set(C.concrete, 0.25); B(-w, w, d - 0.4, d, -1, 7); B(-w, -w + 0.4, 1, d, -1, 3.3); B(w - 0.4, w, 1, d, -1, 3.3); for (const x of [-w + 0.4, -4.6, 4.6, w - 0.4]) for (const s of [1.35, 9.15, 16.75]) B(x - 0.35, x + 0.35, s - 0.35, s + 0.35, -1, 6.6);
    p.set(C.neon, 0.25, 0.45, 1); for (const s of [5.5, 13, 20]) for (const x of [-8.5, 0, 8.5]) B(x - 0.9, x + 0.9, s - 0.08, s + 0.08, 3.2, 3.26); B(-w, w, 0.52, 0.58, 3.4, 3.5); p.set(C.hazard, 1); B(-4.2, 4.2, 0.95, 1.05, 2.95, 3.2); face(SIGN.deck, 0, 0.5, 3.72, 4.2, 0.85);
  } else if (l.kind === 'wash') {
    p.set(C.concrete, 0.36, 0.38, 0.4); B(-4.2, -3.6, 3, 19, -1, 4.2); B(3.6, 4.2, 3, 19, -1, 4.2); p.set(C.sheet, 0.12, 0.2, 0.32); B(-4.5, 4.5, 2.7, 19.3, 4.1, 4.6); p.set(C.neon, 0.1, 0.35, 1); B(-3.6, -3.5, 3, 19, 2.9, 3.0); B(3.5, 3.6, 3, 19, 2.9, 3.0); B(-4.5, 4.5, 2.62, 2.7, 4.2, 4.32); for (const s of [6, 11, 16]) B(-1.6, 1.6, s - 0.08, s + 0.08, 4.0, 4.06);
    for (const s of [7, 9.5, 14]) for (const e of [-1, 1]) { const [x, z] = at(e * 2.95, s); p.set(C.leafy, s > 12 ? 0.35 : 0.03, 0.06, s > 12 ? 0.05 : 0.3).pole(x, g + 0.25, z, 0.5, 0.5, 2.5, 10, true); } for (const s of [5, 12.5]) { const [a, b] = at(-3.4, s), [c, e] = at(3.4, s); p.set(C.metal, 0.4).rod([a, g + 3.6, b], [c, g + 3.6, e], 0.06, 6); } face(SIGN.wash, 0, 2.58, 4.66, 4.6, 1.0);
  } else if (l.kind === 'impound') {
    const fence = (x0: number, d0: number, x1: number, d1: number) => { const [a, b] = at(x0, d0), [c, e] = at(x1, d1), L = Math.hypot(c - a, e - b), n: V = [(e - b) / L, 0, -(c - a) / L]; p.set(C.mesh, 0.3); p.quad([a, city.height(a, b), b], [c, city.height(c, e), e], [c, city.height(c, e) + 3, e], [a, city.height(a, b) + 3, b], n, C.mesh, [0, 0, L, 0, L, 3, 0, 3]); const k = Math.ceil(L / 3); p.set(C.metal, 0.3); for (let i = 0; i <= k; i++) { const x = a + ((c - a) * i) / k, z = b + ((e - b) * i) / k; p.rod([x, city.height(x, z) - 0.2, z], [x, city.height(x, z) + 3.1, z], 0.04, 4); } p.set(C.metal, 0.4); for (const y of [3.15, 3.3]) p.rod([a, city.height(a, b) + y, b], [c, city.height(c, e) + y, e], 0.012, 3); };
    fence(-w, 0.35, -5, 0.35); fence(5, 0.35, w, 0.35); fence(-w + 0.15, 0.35, -w + 0.15, d - 0.15); fence(w - 0.15, 0.35, w - 0.15, d - 0.15); fence(-w, d - 0.15, w, d - 0.15);
    p.set(C.hazard, 1); B(-5.3, -4.9, 0.1, 0.5, 0, 3.4); B(4.9, 5.3, 0.1, 0.5, 0, 3.4); B(-4.9, 4.9, 0.2, 0.4, 3.3, 3.45); p.set(C.neon, 1, 0.62, 0.08); B(-5.3, 5.3, 0.1, 0.16, 3.5, 3.62);
    for (const [x, s] of [[-w + 1, 1.5], [w - 1, 1.5], [-w + 1, d - 1.5], [w - 1, d - 1.5]]) { const [a, b] = at(x, s); p.set(C.metal, 0.28).pole(a, g - 0.3, b, 0.13, 0.09, 9.2, 8); p.set(C.paint, 0.05); B(x - 0.9, x + 0.9, s - 0.12, s + 0.12, 8.8, 9.3); p.set(C.lamp, 1, 0.85, 0.55); B(x - 0.8, x + 0.8, s + (s < 9 ? 0.12 : -0.16), s + (s < 9 ? 0.16 : -0.12), 8.85, 9.25); }
    p.set(C.sheet, 0.33, 0.34, 0.33); B(-w + 1.2, -w + 7.2, d - 4, d - 1.4, 0, 2.7); p.set(C.room, 0.8, 0.75, 0.6); B(-w + 2, -w + 3.8, d - 4.04, d - 4.0, 1, 1.9);
    face(SIGN.impound, 0, 0.06, 3.7, 4.4, 0.95);
  }
}

/** A row of wooden poles (x, y, z, heading, height): cross-arms, a transformer here and there, the thin power lines on top and the thick bundled cables lower down. */
function wires(p: Prop, row: number[][], city: CityData) {
  row.forEach(([x, y, z, h, H = 10.8], i) => {
    const fx = Math.sin(h), fz = -Math.cos(h), rx = -fz, rz = fx, tall = H > 15, arms = tall ? [[0.35, 1.35], [1.75, 1.35], [H - 10.2, 1.2]] : H > 11.5 ? [[0.35, 1.25], [1.5, 1.1]] : [[0.35, 1.25]], low = Math.min(7.9, H * 0.68), grain = p.q.length;
    p.set(C.wood, 0.12, 0.09, 0.062).pole(x, y - 0.6, z, tall ? 0.23 : 0.17, tall ? 0.13 : 0.11, H + 0.6, 7, true); for (let k = grain; k + 2 < p.q.length; k += 3) { const u = p.q[k]; p.q[k] = p.q[k + 1]; p.q[k + 1] = u; }   // the grain runs up the pole
    for (const [d, w] of arms) { p.set(C.wood, 0.13, 0.1, 0.07).box(x + fx * 0.13, y + H - d, z + fz * 0.13, rx, rz, w, 0.055, 0.12, C.wood); p.set(C.metal, 0.2); for (const o of [-0.92, -0.38, 0.92]) p.pole(x + rx * o * w + fx * 0.13, y + H - d + 0.12, z + rz * o * w + fz * 0.13, 0.05, 0.03, 0.17, 5, true); for (const s of [-1, 1]) p.rod([x + fx * 0.13, y + H - d - 0.55, z + fz * 0.13], [x + rx * s * w * 0.6 + fx * 0.13, y + H - d, z + rz * s * w * 0.6 + fz * 0.13], 0.014, 3); }
    if (i % 3 === 1) { const Y = y + H - arms[arms.length - 1][0] - (tall ? 1.2 : 2.1); p.set(C.metal, 0.36, 0.37, 0.36).pole(x - fx * 0.42, Y, z - fz * 0.42, 0.25, 0.25, 0.85, 10, true); p.pole(x - fx * 0.42, Y + 0.85, z - fz * 0.42, 0.05, 0.035, 0.18, 5, true); }
    p.set(C.metal, 0.28).pole(x + rx * 0.17, y + low - 0.25, z + rz * 0.17, 0.05, 0.05, 0.5, 5, true);
    const n = row[i + 1]; if (!n) return; const L = Math.hypot(n[0] - x, n[2] - z), Hn = n[4] ?? 10.8, lowN = Math.min(7.9, Hn * 0.68), my = city.height((x + n[0]) / 2, (z + n[2]) / 2); if (L > 95) return;
    const line = (o: number, a: number, b: number, sag: number, r: number) => {      // hangs through, but never lower than a lorry
      const s = Math.max(0.12, Math.min(sag, (y + a + n[1] + b) / 2 - my - 5.6)), pt = (t: number): V => [x + (n[0] - x) * t + rx * o, y + a + (n[1] + b - y - a) * t - s * 4 * t * (1 - t), z + (n[2] - z) * t + rz * o];
      for (let k = 0; k < 6; k++) { const a = pt(k / 6), b = pt((k + 1) / 6), u: V = [rx, 0, rz]; p.quad([a[0], a[1] - r, a[2]], [b[0], b[1] - r, b[2]], [b[0], b[1] + r, b[2]], [a[0], a[1] + r, a[2]], u, C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); p.quad([a[0] - rx * r, a[1], a[2] - rz * r], [b[0] - rx * r, b[1], b[2] - rz * r], [b[0] + rx * r, b[1], b[2] + rz * r], [a[0] + rx * r, a[1], a[2] + rz * r], [0, 1, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); }
    };
    p.set(C.paint, 0.015); for (const [d, w] of arms) for (const o of [-0.92, -0.38, 0.92]) line(o * w, H - d + 0.3, Hn - Math.min(d, Hn - 8) + 0.3, L * L * 0.00042, 0.012);
    line(0.17, low, lowN, L * 0.017, 0.028); line(0.17, low - 0.4, lowN - 0.4, L * 0.02, 0.02);
  });
}

/** Fences and walls of osm (tools/city/barriers.py): [kind, height, x, z, x, z ...]. 0 chain-link 1 railing 2 boards 3 wall 4 retaining wall 5 hedge 6 handrail, and single things (tools/city/exact_data.py): 7 flexible posts 8 cabinets 9 block wall 10 iron fence with points 11 a car park's sign */
function fence(p: Prop, r: number[], city: CityData, done: () => void) {
  if (r[0] === 7) { flexible(p, r, city, done); return; }
  if (r[0] === 8) {                                                             // joined switch cabinets, light grey, on one concrete base: from, to
    const [, h, a, b, c, d] = r, x = (a + c) / 2, z = (b + d) / 2, y = city.height(x, z), l = Math.hypot(c - a, d - b) / 2; p.set(C.concrete, 0.3).at(x, y - 0.1, z, l + 0.12, 0.54, 0.26); p.set(C.paint, 0.46, 0.47, 0.46).at(x, y + 0.16, z, l, 0.42, h - 0.06).at(x, y + h + 0.1, z, l + 0.04, 0.47, 0.05);
    p.set(C.paint, 0.2); for (const s of [-1, 1]) { for (const u of [-0.99, 0, 0.99]) p.at(x + u * l, y + 0.2, z + s * 0.421, 0.008, 0.004, h - 0.14); for (const u of [-0.42, 0.58]) p.at(x + u * l, y + 0.75, z + s * 0.43, 0.02, 0.015, 0.14); } done(); return;
  }
  if (r[0] === 5 && r.length === 6 && Math.hypot(r[4] - r[2], r[5] - r[3]) < 2.5) {   // a single clipped shrub: round heads, dark, no two alike
    const [, h, a, b, c, d] = r, L = Math.hypot(c - a, d - b), n = Math.max(1, Math.round(L / 0.9));
    for (let k = 0; k < n; k++) {
      const s = (k + 0.5) / n, x = a + (c - a) * s, z = b + (d - b) * s, y = city.height(x, z) - 0.06, q = Math.abs(Math.sin(x * 12.9 + z * 78.2)), R = (0.4 + 0.1 * q) * Math.max(1, L / n), H = h * (0.86 + 0.2 * q), g = 0.8 + 0.4 * q; p.set(C.bush, 0.019 * g, 0.036 * g, 0.012 * g);
      const m = 9, rings = [[0.74, 0, -0.3], [1, 0.38, 0.1], [0.9, 0.7, 0.6], [0.55, 0.94, 1.8], [0.02, 1, 9]], v0 = p.p.length / 3;   // [width, height, how far up it looks]
      rings.forEach(([w, t, up], i) => { for (let j = 0; j <= m; j++) { const e = (j / m) * 6.2832, lump = i && i < 4 ? 1 + 0.07 * Math.sin(((j % m) * 2.4) + i * 3.1 + x * 5) : 1, l = Math.hypot(1, up), c0 = Math.cos(e), s0 = Math.sin(e); p.vert([x + c0 * w * R * lump, y + t * H, z + s0 * w * R * lump], [c0 / l, up / l, s0 / l], (j / m) * R * 6.28, t * H, 1, C.bush); } });
      for (let i = 0; i < 4; i++) for (let j = 0; j < m; j++) { const q0 = v0 + i * (m + 1) + j, q1 = q0 + m + 1; p.i.push(q0, q1, q0 + 1, q0 + 1, q1, q1 + 1); }
    }
    done(); return;
  }
  if (r[0] === 9) {                                                             // split-face blocks: red-brown, two pinkish grey courses on top, a red pier every 5.5 m
    const [, H, a, b, c, d] = r, L = Math.hypot(c - a, d - b), tx = (c - a) / L, tz = (d - b) / L, n = Math.max(2, Math.round(L / 2.75)), l = L / n / 2;
    for (let j = 0; j <= n; j++) {
      const s = (j * L) / n, x = a + tx * s, z = b + tz * s, g = 0.92 + 0.16 * Math.abs(Math.sin(x * 3.7)); if (j % 2 === 0) { const y = city.height(x, z); p.set(C.concrete, 0.135 * g, 0.056 * g, 0.044 * g).at(x, y - 0.3, z, 0.22, 0.22, H + 0.5, tx, tz).at(x, y + H + 0.2, z, 0.25, 0.25, 0.07, tx, tz); if (j % 6 === 0) done(); } if (j === n) break;
      const X = x + tx * l, Z = z + tz * l, y = Math.min(city.height(x, z), city.height(x + tx * l * 2, z + tz * l * 2)); p.set(C.concrete, 0.12 * g, 0.053 * g, 0.043 * g).at(X, y - 0.3, Z, l, 0.1, H - 0.1, tx, tz); p.set(C.concrete, 0.3 * g, 0.25 * g, 0.232 * g).at(X, y + H - 0.4, Z, l, 0.108, 0.4, tx, tz);
    } done(); return;
  }
  if (r[0] > 11) { deck(p, r, city); done(); return; }
  if (r[0] === 11) {                                                            // the tenants' sign: lower edge, x, z, where it looks
    const [, h, x, z, nx, nz] = r, y = city.height(x, z) + h; p.set(C.paint, 0.6).at(x, y, z, 0.24, 0.012, 0.62, -nz, nx); p.set(C.sign, 1).plate(x + nx * 0.016, y + 0.01, z + nz * 0.016, nz, -nx, 0.45, 0.6, [0.002, 0.998, 0.1855, 0.802]); done(); return;
  }
  if (r[0] === 10) {                                                            // iron bars as below, and a point on every one
    const [, H, a, b, c, d] = r, L = Math.hypot(c - a, d - b), n = Math.round(L / 0.11); p.set(C.metal, 0.018, 0.018, 0.02); for (let j = 0; j < n; j++) { const s = (j + 0.5) / n, x = a + (c - a) * s, z = b + (d - b) * s; p.pole(x, city.height(x, z) + H, z, 0.013, 0.001, 0.09, 4); }
    r = [1, H, a, b, c, d];
  }
  const [k, H] = r, col: V = k === 0 ? [0.34, 0.35, 0.35] : k === 1 ? [0.018, 0.018, 0.02] : k === 2 ? [0.2, 0.15, 0.105] : k === 5 ? [0.035, 0.06, 0.02] : k === 6 ? [0.4, 0.41, 0.42] : [0.33, 0.315, 0.285], code = k === 0 ? C.mesh : k === 1 ? C.bars : k === 2 ? C.wood : k === 5 ? C.bush : C.concrete, step = k === 3 || k === 4 || k === 5 ? 4 : 2.6, wide = [0, 0, 0.03, 0.14, 0.17, 0.38, 0][k];
  let run = 0, since = 0;
  for (let i = 2; i + 3 < r.length; i += 2) {
    const L = Math.hypot(r[i + 2] - r[i], r[i + 3] - r[i + 1]), n = Math.max(1, Math.round(L / step)), tx = (r[i + 2] - r[i]) / L, tz = (r[i + 3] - r[i + 1]) / L, nx = -tz, nz = tx;
    /** foot and top at s metres */
    const at = (s: number): [number, number, number, number] => { const x = r[i] + tx * s, z = r[i + 1] + tz * s; if (k !== 4) { const y = city.height(x, z); return [x, z, y, y + H]; } let lo = 1e9, hi = -1e9; for (const o of [-2, -0.8, 0.8, 2]) { const y = city.height(x + nx * o, z + nz * o); lo = Math.min(lo, y); hi = Math.max(hi, y); } return [x, z, lo, Math.max(hi + 0.1, lo + 0.4)]; };
    for (let j = 0; j < n; j++) {
      const a = at((L * j) / n), b = at((L * (j + 1)) / n), l = L / n, last = i + 5 >= r.length && j === n - 1, u0 = run, u1 = run + l; run = u1; since += l; p.set(code, ...col);
      if (wide) {                                                                 // a body: two faces, the top, the ends
        const y0 = [a[2] - 0.35, b[2] - 0.35]; for (const s of [-1, 1]) p.quad([a[0] + nx * s * wide, y0[0], a[1] + nz * s * wide], [b[0] + nx * s * wide, y0[1], b[1] + nz * s * wide], [b[0] + nx * s * wide, b[3], b[1] + nz * s * wide], [a[0] + nx * s * wide, a[3], a[1] + nz * s * wide], [nx * s, 0, nz * s], code, [u0, y0[0], u1, y0[1], u1, b[3], u0, a[3]]);
        const cap = k === 3 || k === 4 ? 0.04 : 0, w = wide + cap; p.quad([a[0] - nx * w, a[3], a[1] - nz * w], [b[0] - nx * w, b[3], b[1] - nz * w], [b[0] + nx * w, b[3], b[1] + nz * w], [a[0] + nx * w, a[3], a[1] + nz * w], [0, 1, 0], code, [u0, 0, u1, 0, u1, w * 2, u0, w * 2]);
        for (const [q, s] of [[a, -1], [b, 1]] as [number[], number][]) if (s < 0 ? i === 2 && j === 0 : last) p.quad([q[0] - nx * wide, q[2] - 0.35, q[1] - nz * wide], [q[0] + nx * wide, q[2] - 0.35, q[1] + nz * wide], [q[0] + nx * wide, q[3], q[1] + nz * wide], [q[0] - nx * wide, q[3], q[1] - nz * wide], [tx * s, 0, tz * s], code, [0, 0, wide * 2, 0, wide * 2, H, 0, H]);
      } else {
        const g = k === 0 ? 0.03 : 0.1, m: V = [nx, 0, nz]; if (k !== 6) p.quad([a[0], a[2] + g, a[1]], [b[0], b[2] + g, b[1]], [b[0], b[3], b[1]], [a[0], a[3], a[1]], m, code, k === 0 ? [u0, 2.9 - H, u1, 2.9 - H, u1, 2.9, u0, 2.9] : [u0, 0, u1, 0, u1, H, u0, H]);
        p.set(C.metal, ...col); p.rod([a[0], a[3], a[1]], [b[0], b[3], b[1]], k === 6 ? 0.024 : 0.02, k === 6 ? 5 : 4); if (k !== 0) p.rod([a[0], a[2] + (k === 6 ? 0.5 : g), a[1]], [b[0], b[2] + (k === 6 ? 0.5 : g), b[1]], 0.015, 3);
        for (const q of last ? [a, b] : [a]) p.pole(q[0], q[2] - 0.2, q[1], k === 0 ? 0.03 : 0.028, k === 0 ? 0.03 : 0.028, H + 0.24, 5, true);
      }
      if (since > 60) { since = 0; done(); }
    }
  }
  done();
}

/** The edge of a plaza on a deck (tools/city/terrace.py): 12 wall [top, line], 13 mouth of the garage below [height, line], 14 stairs [steps, top, width, from the top, to the foot], 15 the deck beside the wall [level, triangles] */
function deck(p: Prop, r: number[], city: CityData) {
  p.set(C.concrete, 0.33, 0.315, 0.285);
  if (r[0] === 15) { p.set(C.concrete, 0.4, 0.385, 0.355); for (let i = 2; i + 5 < r.length; i += 6) { const v = [0, 2, 4].map((k): V => [r[i + k], r[1], r[i + k + 1]]); p.tri(v[0], v[1], v[2], [0, 1, 0], C.concrete, v.flatMap((q) => [q[0] - r[2], q[2] - r[3]])); } return; }
  if (r[0] === 14) {
    const [, n, top, w, a, b, c, d] = r, L = Math.hypot(c - a, d - b), tx = (c - a) / L, tz = (d - b) / L, foot = city.height(c + tx * 0.5, d + tz * 0.5) + 0.15, rise = (top - foot) / n, go = L / n;
    for (let k = 0; k < n; k++) { const s = (k + 0.5) * go, y = top - rise * (k + 0.5) - rise / 2; if (k < n - 1) p.at(a + tx * s, foot - 0.4, b + tz * s, go / 2, w / 2, y - foot + 0.4, tx, tz); }
    return;
  }
  if (r[0] === 13) {
    const [, h, a, b, c, d] = r, L = Math.hypot(c - a, d - b), tx = (c - a) / L, tz = (d - b) / L, o = city.height((a + c) / 2 + tz * 1.5, (b + d) / 2 - tx * 1.5) < city.height((a + c) / 2 - tz * 1.5, (b + d) / 2 + tx * 1.5) ? 1 : -1, nx = tz * o, nz = -tx * o, y = city.height((a + c) / 2 + nx * 1.5, (b + d) / 2 + nz * 1.5) + 0.1;
    p.set(C.paint, 0.012).plate((a + c) / 2 + nx * 0.19, y, (b + d) / 2 + nz * 0.19, -nz, nx, L, h); return;
  }
  for (let i = 2; i + 3 < r.length; i += 2) {
    const L = Math.hypot(r[i + 2] - r[i], r[i + 3] - r[i + 1]), n = Math.max(1, Math.round(L / 6)), tx = (r[i + 2] - r[i]) / L, tz = (r[i + 3] - r[i + 1]) / L, l = L / n / 2;
    for (let j = 0; j < n; j++) { const s = (2 * j + 1) * l, x = r[i] + tx * s, z = r[i + 1] + tz * s; let y = 1e9; for (const e of [-1, 0, 1]) for (const o of [-1, 0, 1]) y = Math.min(y, city.height(x + tx * l * e - tz * o, z + tz * l * e + tx * o)); p.at(x, y - 0.4, z, l + (j === n - 1 ? 0.17 : 0), 0.17, r[1] - y + 0.4, tx, tz); }
  }
}

/** The light rail: contact wire and the messenger over it, sagging between poles; two crossed strips each, for they are seen from everywhere. */
function contact(p: Prop, row: number[][]) {
  p.set(C.paint, 0.012); for (let i = 0; i + 1 < row.length; i++) {
    const [x0, y0, z0] = row[i], [x1, y1, z1] = row[i + 1], L = Math.hypot(x1 - x0, z1 - z0) || 1, rx = -(z1 - z0) / L, rz = (x1 - x0) / L, r = 0.014;
    for (const h of [5.75, i % 2 ? 6.55 : 6.75]) { const H = h > 6 ? (i % 2 ? 6.75 : 6.55) : h; p.quad([x0, y0 + h - r, z0], [x1, y1 + H - r, z1], [x1, y1 + H + r, z1], [x0, y0 + h + r, z0], [rx, 0, rz], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); p.quad([x0 - rx * r, y0 + h, z0 - rz * r], [x1 - rx * r, y1 + H, z1 - rz * r], [x1 + rx * r, y1 + H, z1 + rz * r], [x0 + rx * r, y0 + h, z0 + rz * r], [0, 1, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); }
  }
}
/** Yellow flexible posts on the outer kerbs of Trolley station: two white bands near the top, a white tube on a cable to the next one. */
function flexible(p: Prop, r: number[], city: CityData, done: () => void) {
  const n = by(3, 6), wide = by<boolean>(false, true);
  for (let i = 2; i + 1 < r.length; i += 2) {
    const x = r[i], z = r[i + 1], y = city.height(x, z), lean = (Math.sin(x * 7.3 + z) ** 5) * 0.07; p.set(C.paint, 0.88, 0.62, 0.012).rod([x, y, z], [x + lean, y + 1, z + lean * 0.6], 0.04, n);
    p.set(C.paint, 0.75); for (const h of [0.8, 0.92]) p.rod([x + lean * h, y + h - 0.03, z + lean * 0.6 * h], [x + lean * h, y + h + 0.03, z + lean * 0.6 * h], 0.044, n); if (wide) p.set(C.paint, 0.02).box(x, y - 0.02, z, 1, 0, 0.1, 0.1, 0.05, C.paint);
    if (i + 3 < r.length) { const a = r[i + 2], c = r[i + 3], q = city.height(a, c), at = (t: number, h: number): V => [x + (a - x) * t, y + (q - y) * t + h, z + (c - z) * t]; p.set(C.paint, 0.72).rod(at(0.02, 0.86), at(0.42, 0.81), 0.03, n).rod(at(0.42, 0.81), at(0.82, 0.84), 0.03, n); if (wide) p.set(C.metal, 0.25).rod(at(0.82, 0.84), at(1, 0.86), 0.006, 3).rod(at(0, 0.35), at(1, 0.35), 0.006, 3); }
    if (i % 50 === 48) done();
  }
  done();
}

/** A heavy black pole between the tracks with an arm over each. how (tools/city/exact_data.py): 1 two globes, 2 a pair of columns, 3 and 4 the first one at a side street, its signs facing west or east. */
function mast(p: Prop, [x, y, z, h, a, how = 0]: number[]) {
  const rx = Math.cos(h), rz = Math.sin(h); for (const o of how === 2 ? [-0.5, 0.5] : [0]) p.set(C.paint, 0.014).pole(x + rz * o, y - 0.4, z - rx * o, 0.26, 0.24, 1.2, 8, true).pole(x + rz * o, y + 0.8, z - rx * o, 0.16, 0.12, 6.6, 8, true).pole(x + rz * o, y + 7.4, z - rx * o, 0.05, 0, 0.35, 5);
  if (how === 1) for (const s of [-1, 1]) { const X = x + rx * s * 0.62, Z = z + rz * s * 0.62; p.set(C.paint, 0.014).rod([x, y + 3.75, z], [X, y + 3.95, Z], 0.03, 5).pole(X, y + 3.9, Z, 0.07, 0.13, 0.14, 7); p.set(C.lamp, 1).pole(X, y + 4.04, Z, 0.15, 0.22, 0.2, 7).pole(X, y + 4.24, Z, 0.22, 0.08, 0.34, 7, true); p.set(C.paint, 0.014).pole(X, y + 4.56, Z, 0.05, 0, 0.16, 5); }
  if (how === 2) { p.set(C.paint, 0.014).rod([x - 0.5, y + 1.6, z], [x + 0.5, y + 1.6, z], 0.07, 6); for (const s of [-1, 1]) { p.set(C.paint, 0.012).at(x + s * 0.92, y + 2.7, z, 0.16, 0.17, 1.15).rod([x + s * 0.5, y + 3.2, z], [x + s * 0.8, y + 3.2, z], 0.03, 4); } }
  if (how > 2) {                                                                // no left turn, keep right, a yellow diamond; the foot in concrete with yellow blocks
    const s = how === 3 ? -1 : 1, X = x + s * 0.17, S = (Y: number, w: number, hh: number, o = 0) => p.plate(X + s * o, y + Y, z, 0, -s, w, hh), q = (u: number, v: number): V => [X + s * 0.012, y + v, z - s * u]; p.set(C.concrete, 0.3).pole(x, y, z, 0.5, 0.46, 0.42, 8, true); p.set(C.paint, 0.55, 0.36, 0.02); for (const e of [-1, 1]) p.box(x + s * 0.62, y, z + e * 0.3, 1, 0, 0.09, 0.16, 0.42, C.paint);
    p.set(C.paint, 0.55); S(3.35, 0.62, 0.62); S(2.5, 0.6, 0.76); p.set(C.paint, 0.015); S(3.5, 0.07, 0.26, 0.006); const flat4 = (a: V, b: V, c: V, d: V) => p.quad(a, b, c, d, [s, 0, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); flat4(q(-0.12, 3.02), q(-0.04, 3.02), q(-0.04, 3.18), q(-0.12, 3.18)); flat4(q(0.06, 2.72), q(0.14, 2.76), q(-0.04, 3.04), q(-0.12, 3.02)); flat4(q(0.2, 2.6), q(0.19, 2.82), q(0.1, 2.76), q(0.0, 2.69)); flat4(q(-0.19, 2.58), q(-0.07, 2.58), q(-0.09, 2.78), q(-0.17, 2.78)); p.quad(q(0.03, 3.7), q(-0.17, 3.7), q(-0.17, 3.77), q(0.03, 3.77), [s, 0, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]);
    p.set(C.paint, 0.45, 0.012, 0.015); for (let k = 0; k < 10; k++) { const c = (j: number, R: number) => q(Math.cos(j * 0.6283) * R, 3.66 + Math.sin(j * 0.6283) * R); p.quad(c(k, 0.23), c(k + 1, 0.23), c(k + 1, 0.285), c(k, 0.285), [s, 0, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } p.quad(q(-0.19, 3.51), q(-0.14, 3.47), q(0.19, 3.81), q(0.14, 3.85), [s, 0, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]);
    p.set(C.paint, 0.6, 0.4, 0.015); p.quad(q(0, 1.95), q(0.24, 2.19), q(0, 2.43), q(-0.24, 2.19), [s, 0, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]);
  }
  p.set(C.paint, 0.014);
  for (const s of [-1, 1]) p.rod([x, y + 6.75, z], [x + rx * s * (a + 0.4), y + 6.75, z + rz * s * (a + 0.4)], 0.035, 5).rod([x, y + 6.0, z], [x + rx * s * a, y + 6.6, z + rz * s * a], 0.025, 4).rod([x + rx * s * a, y + 6.7, z + rz * s * a], [x + rx * s * a, y + 5.8, z + rz * s * a], 0.018, 4);
}

/** Road works where a street leaves the map. */
function closed(p: Prop, [x, , z, h, w]: number[], city: CityData) {
  const B = city.bounds, ax = Math.abs(x - B.x0) < 2 ? 1 : Math.abs(x - B.x1) < 2 ? -1 : 0, az = Math.abs(z - B.z0) < 2 ? 1 : Math.abs(z - B.z1) < 2 ? -1 : 0, tx = az ? 1 : 0, tz = az ? 0 : 1; void h;
  const X = x + ax * 0.6, Z = z + az * 0.6, n = Math.ceil((w + 6) / 3.1);
  for (let k = 0; k < n; k++) { const s = (k - (n - 1) / 2) * 3.1, a = X + tx * s, b = Z + tz * s, y = city.height(a, b); p.set(C.concrete, 0.34); p.box(a, y - 0.1, b, tx, tz, 1.5, 0.3, 0.32, C.concrete); p.box(a, y + 0.2, b, tx, tz, 1.5, 0.13, 0.66, C.concrete); }
  for (const s of [-w * 0.3, 0, w * 0.3]) { const a = X + tx * s + ax * 1.6, b = Z + tz * s + az * 1.6, y = city.height(a, b); p.set(C.hazard, 1); for (const q of [0.55, 1.05, 1.55]) p.box(a, y + q, b, tx, tz, 1.25, 0.025, 0.24, C.hazard); p.set(C.paint, 0.35); for (const e of [-1, 1]) { p.box(a + tx * e, y, b + tz * e, tx, tz, 0.035, 0.05, 1.85, C.paint); p.box(a + tx * e, y, b + tz * e, tx, tz, 0.05, 0.6, 0.06, C.paint); } p.set(C.blink, 1); for (const e of [-1, 1]) p.box(a + tx * e, y + 1.85, b + tz * e, tx, tz, 0.09, 0.05, 0.2, C.blink); }
}
/** A board fence closes the yards between them; a plain wall downtown. */
function border(p: Prop, city: CityData, done: () => void) {
  const B = city.bounds, run = (x0: number, z0: number, x1: number, z1: number, nx: number, nz: number) => {
    const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 12), tx = (x1 - x0) / L, tz = (z1 - z0) / L;
    for (let k = 0; k < n; k++) {
      const s = (k * L) / n, e = ((k + 1) * L) / n, a = x0 + tx * s, b = z0 + tz * s, c = x0 + tx * e, d = z0 + tz * e; if (city.kerbDist((a + c) / 2 + nx, (b + d) / 2 + nz) < 0.5 || k % 1) { const wall = a < -1180 || a > 1490, h = wall ? 2.5 : 1.95, ya = city.height(a, b), yb = city.height(c, d); if (wall) p.set(C.concrete, 0.27); else p.set(C.wood, 0.16, 0.115, 0.075); for (const o of [0, 0.14]) { const y0 = o ? -1 : 1; p.quad([a - nx * o, ya - 0.8, b - nz * o], [c - nx * o, yb - 0.8, d - nz * o], [c - nx * o, yb + h, d - nz * o], [a - nx * o, ya + h, b - nz * o], [nx * y0, 0, nz * y0], p.code, wall ? [s, 0, e, 0, e, h, s, h] : [0, s, 0, e, h, e, h, s]); } p.quad([a, ya + h, b], [c, yb + h, d], [c - nx * 0.14, yb + h, d - nz * 0.14], [a - nx * 0.14, ya + h, b - nz * 0.14], [0, 1, 0], p.code, [0, 0, 1, 0, 1, 1, 0, 1]); }
      if (k % 12 === 11) done();
    }
    done();
  };
  run(B.x0, B.z0, B.x1, B.z0, 0, 1); run(B.x0, B.z1, B.x1, B.z1, 0, -1); run(B.x0, B.z0, B.x0, B.z1, 1, 0); run(B.x1, B.z0, B.x1, B.z1, -1, 0);
}

// ------------------------------------------------------------------ breakers
/** Scaffolds, water towers and billboards; every part carries its middle, so the shader can let it fall by itself. */
export class Breakers {
  readonly mesh: THREE.Mesh; private fallen: any; private index = new Map<number, number>();
  constructor(T: Tiles, city: CityData) {
    const dirs: V[] = [], p = new Prop(), rng = new Rng(77), list = city.pois.filter((q) => q.kind === 'breaker');
    list.forEach((q, i) => {
      this.index.set(q.id, i); p.id = i; const h = q.heading, fx = Math.sin(h), fz = -Math.cos(h), rx = -fz, rz = fx, y = city.height(q.x, q.z);
      /** x along the street, s towards it */
      const P = (x: number, yy: number, s: number): V => [q.x + rx * x + fx * s, y + yy, q.z + rz * x + fz * s], part = (c: V) => { const m = P(...c); p.pivot = [m[0], m[1], m[2], i * 4 + rng.next() * 0.999]; };
      const bar = (a: V, b: V, r: number, n = 5) => { part([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]); p.rod(P(...a), P(...b), r, n); }, box = (x: number, yy: number, s: number, hx: number, hs: number, hh: number) => { part([x, yy + hh / 2, s]); const m = P(x, yy, s); p.box(m[0], m[1], m[2], rx, rz, hx, hs, hh, p.code, true); };
      if (q.sub === 'scaffold') {
        p.set(C.metal, 0.32); for (let u = 0; u <= 4; u++) for (const s of [-1.5, 1.3]) for (let k = 0; k < 4; k++) bar([-4.8 + u * 2.4, k * 2.3 - 0.1, s], [-4.8 + u * 2.4, k * 2.3 + 2.3, s], 0.045); for (let k = 1; k <= 4; k++) for (const s of [-1.5, 1.3]) for (let u = 0; u < 4; u++) { bar([-4.8 + u * 2.4, k * 2.3, s], [-2.4 + u * 2.4, k * 2.3, s], 0.035, 4); if (s > 0 && (u + k) % 2) bar([-4.8 + u * 2.4, k * 2.3 - 2.2, s], [-2.4 + u * 2.4, k * 2.3 - 0.1, s], 0.03, 4); }
        for (let k = 1; k <= 4; k++) for (let u = 0; u < 4; u++) { p.set(C.wood, 0.24, 0.17, 0.1); box(-3.6 + u * 2.4, k * 2.3 + 0.03, -0.1, 1.2, 1.35, 0.05); } for (let k = 2; k <= 4; k++) for (let u = 0; u < 4; u++) { p.set(C.leafy, 0.42, 0.12, 0.015); box(-3.6 + u * 2.4, k * 2.3 - 1.15, 1.42, 1.18, 0.012, 2.1); } p.set(C.hazard, 1); box(0, 2.35, 1.5, 4.8, 0.03, 0.35); p.set(C.blink, 1); for (const x of [-4.8, 4.8]) box(x, 2.8, 1.5, 0.08, 0.08, 0.18); p.set(C.concrete, 0.33); for (let k = 0; k < 5; k++) box(-3.5 + k * 1.6, 9.3, rng.range(-1, 0.6), 0.5, 0.4, 0.6);
      } else if (q.sub === 'tower') {
        p.set(C.metal, 0.2, 0.1, 0.07); for (const a of [-1.7, 1.7]) for (const b of [-1.7, 1.7]) { bar([a * 1.15, -0.2, b * 1.15], [a, 4.4, b], 0.11, 6); bar([a, 4.4, b], [a * 0.9, 9, b * 0.9], 0.1, 6); } for (const yy of [2.8, 5.8]) for (const [a, b, c, d] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) { bar([a * 1.65, yy, b * 1.65], [c * 1.65, yy + 2.6, d * 1.65], 0.035, 4); bar([a * 1.65, yy, b * 1.65], [c * 1.65, yy, d * 1.65], 0.05, 4); }
        p.set(C.wood, 0.2, 0.13, 0.08); box(0, 9, 0, 2.3, 2.3, 0.16); part([0, 10.8, 0]); const m = P(0, 9.15, 0); p.set(C.wood, 0.23, 0.12, 0.07).pole(m[0], m[1], m[2], 2.15, 2.05, 3.4, 16); p.set(C.metal, 0.1); for (const yy of [0.5, 1.5, 2.6]) p.pole(m[0], m[1] + yy, m[2], 2.18, 2.17, 0.09, 16); p.set(C.sheet, 0.2, 0.09, 0.06).pole(m[0], m[1] + 3.4, m[2], 2.35, 0.05, 1.3, 16); p.set(C.hazard, 1); box(0, 2.5, 1.95, 1.8, 0.03, 0.35);
      } else {
        p.set(C.metal, 0.2); for (const x of [-3, 3]) bar([x, -0.3, -0.4], [x, 9.6, -0.4], 0.17, 8); for (const yy of [5, 9.4]) bar([-5, yy, -0.2], [5, yy, -0.2], 0.08, 5); for (const x of [-4, -1.3, 1.3, 4]) { p.set(C.metal, 0.2); bar([x, 4.7, 0], [x, 4.6, 1.3], 0.03, 4); p.set(C.lamp, 1, 0.85, 0.6); box(x, 4.62, 1.35, 0.22, 0.1, 0.08); } p.set(C.wood, 0.25, 0.18, 0.11); box(0, 4.55, 0.6, 5, 0.4, 0.05);
        for (let u = 0; u < 5; u++) for (let v = 0; v < 2; v++) { const x0 = -5 + u * 2, y0 = 5 + v * 2.3; part([x0 + 1, y0 + 1.15, 0]); p.set(C.paint, 0.44, 0.43, 0.41); p.quad(P(-x0, y0, 0.03), P(-x0 - 2, y0, 0.03), P(-x0 - 2, y0 + 2.3, 0.03), P(-x0, y0 + 2.3, 0.03), [fx, 0, fz], C.paint, [0, 0, 2, 0, 2, 2.3, 0, 2.3]); p.set(C.sheet, 0.2); p.quad(P(-x0, y0, -0.03), P(-x0 - 2, y0, -0.03), P(-x0 - 2, y0 + 2.3, -0.03), P(-x0, y0 + 2.3, -0.03), [-fx, 0, -fz], C.sheet, [0, 0, 2, 0, 2, 2.3, 0, 2.3]); }
      }
      dirs.push([fx, fz, y]);
    });
    this.fallen = uniformArray(new Array(Math.max(1, list.length)).fill(0), 'float'); const base: any = uniformArray(dirs.map((d) => new THREE.Vector3(...d)), 'vec3');
    const piv: any = attribute('ppiv', 'vec4'), k: any = piv.w.div(4).floor(), r: any = piv.w.sub(k.mul(4)), t: any = (this.fallen as any).element(int(k)), D: any = base.element(int(k)), h: any = piv.y.sub(D.z), go: any = clamp(t.sub(r.mul(0.28)).div(0.72), 0, 1), e: any = go.mul(go);
    const c: any = v3(piv.x.add(D.x.mul(h.mul(0.95).add(r.mul(5)).mul(e))).add(D.y.mul(r.sub(0.5)).mul(3).mul(e)), max(piv.y.sub(h.mul(e)).add(0.12).add(r.mul(0.7)), D.z.add(0.1)), piv.z.add(D.y.mul(h.mul(0.95).add(r.mul(5)).mul(e))).add(D.x.mul(r.sub(0.5)).mul(3).mul(e)));
    const ax: any = normalize(v3(D.y.negate(), r.sub(0.5).mul(0.7), D.x)), an: any = go.mul(r.mul(2.2).add(1.1)).negate(), rot = (v: any): any => v.mul(cos(an)).add(cross(ax, v).mul(sin(an))).add(ax.mul(ax.dot(v)).mul(f(1).sub(cos(an)))), stay: any = t.lessThan(0.001);
    const pos: any = attribute('position', 'vec3'), nor: any = attribute('normal', 'vec4').xyz;
    this.mesh = new THREE.Mesh(p.geometry(), propMaterial(T, { position: stay.select(pos, c.add(rot(pos.sub(piv.xyz)))), normal: stay.select(nor, rot(nor)) })); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.name = 'breakers';
    this.at = list.map((q) => [q.x, q.z]);
  }
  private at: number[][];
  update(s: Sight) { let v = false; for (const [x, z] of this.at) if (Math.hypot(x - s.x, z - s.z) < by(420, 700)) v = true; this.mesh.visible = v; }
  set(b: BreakerState[]) { for (const q of b) { const i = this.index.get(q.poi.id); if (i !== undefined) (this.fallen.array as number[])[i] = q.fallen; } }
}
// ------------------------------------------------------------------ light columns, roadblocks
export function columns(city: CityData) {
  const list = city.pois.filter((q) => POI_COLOR[q.kind]), n = list.length, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const a = new Float32Array(n * 4), c = new Float32Array(n * 3); list.forEach((q, i) => { a.set([q.x, q.y, q.z, q.kind === 'breaker' ? 0.55 : 1], i * 4); c.set(POI_COLOR[q.kind]!, i * 3); }); g.setAttribute('cp', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('cc', new THREE.InstancedBufferAttribute(c, 3)); g.instanceCount = n; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  const m = new THREE.NodeMaterial(); m.transparent = true; m.depthWrite = false; m.fog = false; m.side = THREE.DoubleSide; m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
  const P: any = attribute('cp', 'vec4'), to: any = P.xyz.sub(cameraPosition), d: any = length(to.xz), side: any = normalize(v3(to.z.negate(), 0, to.x)), W: any = mix(f(3.2), f(11), smoothstep(60, 900, d)), H: any = mix(f(60), f(150), smoothstep(100, 1200, d)).mul(P.w);
  m.positionNode = P.xyz.add(side.mul(positionGeometry.x.mul(W))).add(v3(0, positionGeometry.y.mul(H), 0)); const q: any = varying(positionGeometry.xy, 'colQ'), col: any = varying(attribute('cc', 'vec3'), 'colC'), vd: any = varying(d, 'colD');
  m.fragmentNode = Fn(() => {
    const x: any = q.x, core: any = exp(x.mul(x).mul(-26)), wide: any = exp(x.mul(x).mul(-5)).sub(0.0067).max(0), up: any = q.y.oneMinus(), fade: any = up.mul(up).mul(up.mul(0.5).add(0.5)).mul(smoothstep(0, 0.02, q.y)), near: any = smoothstep(16, 75, vd), far: any = mix(f(1), f(0.55), smoothstep(700, 2200, vd));
    const wob: any = sin((U.time as any).mul(0.9).sub(q.y.mul(22))).mul(0.10).add(0.92); return vec4(mix(col, v3(1), core.mul(0.25)).mul(core.mul(0.9).add(wide.mul(0.45))).mul(fade).mul(near).mul(far).mul(wob).mul(mix(f(2.6), f(0.5), U.night as any)), 1);
  })();
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 20; mesh.name = 'columns'; return mesh;
}

export class Blocks {
  private flock: Flock; readonly mesh: THREE.Mesh; private rows = new Float32Array(96 * 8); private sum = -1;
  constructor(T: Tiles, private city: CityData) {
    const p = new Prop(); p.id = 0; p.set(C.hazard, 1); for (const y of [0.55, 1.0]) p.at(0, y, 0, 1.15, 0.025, 0.26); p.set(C.paint, 0.4); for (const x of [-0.95, 0.95]) { p.at(x, 0, 0, 0.035, 0.05, 1.3); p.at(x, 0, 0, 0.05, 0.42, 0.06); } p.set(C.blink, 1); for (const x of [-0.95, 0.95]) p.at(x, 1.3, 0, 0.09, 0.05, 0.18);
    p.id = 1; p.set(C.paint, 0.02).at(0, 0.005, 0, 1.2, 0.2, 0.03); p.set(C.metal, 0.5); for (let k = 0; k < 14; k++) for (const z of [-0.12, 0, 0.12]) p.cone(-1.1 + k * 0.17 + z * 0.4, 0.03, z, 0.022, 0, 0.085, C.metal, 3, false); p.set(C.paint, 0.5, 0.3, 0.02); for (const x of [-1.2, 1.2]) p.at(x, 0.005, 0, 0.05, 0.22, 0.05);
    this.flock = new Flock(p, propMaterial(T, { inst: 'kind' }), this.rows, 400, 3, 96); this.mesh = this.flock.mesh; this.mesh.name = 'roadblocks';
  }
  /** Barriers across the street with a gap in the middle where the spikes lie. */
  set(b: Roadblock[], s: Sight) {
    let h = b.length; for (let i = 0; i < b.length; i++) h = (h * 31 + b[i].id * 7 + (b[i].spikes ? 1 : 0)) | 0; if (h === this.sum) return; this.sum = h; let n = 0; const R = this.rows; R.fill(0);
    for (const q of b) { const rx = Math.cos(q.heading), rz = Math.sin(q.heading); for (let x = -q.half + 1.2; x <= q.half - 1.1 && n < 96; x += 2.45) { const spike = Math.abs(x) < 3.6; if (spike && !q.spikes) continue; const X = q.x + rx * x, Z = q.z + rz * x; R.set([X, this.city.height(X, Z) + 0.01, Z, q.heading, spike ? 1 : 0, 0, 0, 0], n * 8); n++; } }
    this.flock.rows = R.subarray(0, n * 8); this.flock.update(s);
  }
  update(s: Sight) { this.flock.update(s); }
}
void abs; void positionWorld;
