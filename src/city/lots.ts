// Car parks and street edges: what tools/city/lots.py puts there (public/city/lots.bin.gz), drawn in a handful of calls.
//   Paint   bays, blue bays, arrows, fire lanes, patches, lids: polygons in the ground's own material (wet look, wear and rain come with it)
//   Kit     islands, lamps, corrals, trolleys, wheel stops, shop goods, hydrants...: every shape unrolled into one storage buffer, one instanced
//           draw for the small ones and one for the big ones; an instance says where its shape begins. Light things fly when the car hits them.
//   Cars    parked cars: closed low bodies that wear photographs of the full models (tools/city/lotcars.mjs), the nearest few with more triangles
//   Marks   what only darkens the ground: the shade under a car, oil in the bays, tar in the cracks
import * as THREE from 'three/webgpu';
import { Fn, If, abs, attribute, cameraPosition, clamp, dot, float, floor, fract, length, max, min, mix, normalize, positionLocal, positionViewDirection, positionWorld, reflectVector, select, smoothstep, storage, transformNormalToView, varying, texture, vec2, vec3, vec4, vertexIndex } from 'three/tsl';
import { by } from '../core/quality';
import { U } from '../render/kit';
import { PARKED } from '../core/parked';
import type { V3 } from '../core/types';
import { once } from '../render/upload';
import { Chunks, type Chunk, type Sight } from './chunks';
import { fetchBin, type CityData } from './cityQuery';
import type { Row } from './dressing';
import { K } from './ground';
import { C, Prop, propMaterial } from './props';
import { image, type Tiles } from './textures';
import { flat, hash2, hash22, noise2 } from './tsl';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4, sel: any = select, at: any = attribute;
type P3 = [number, number, number];
/** The same numbers as in tools/city/lots.py. */
// The parking deck of Smith's on 500 East: what is parked there stands on top (corner heights as in tools/landmarks/defs/shops2.py, deck()).
const DK = { x: [-551.4, -515, -488.2], z: [455.1, 490, 527], y: [[20.5, 20.6, 20.5], [20.9, 21.15, 21.3], [20.5, 20.65, 20.75]] };
const onDeck = (x: number, z: number, c = 0) => c !== 1 && x > DK.x[0] && x < DK.x[2] && z > DK.z[0] && z < DK.z[2];
const standAt = (c: { height(x: number, z: number): number }, x: number, z: number, low = 0) => { if (!onDeck(x, z, low)) return c.height(x, z); const i = x > DK.x[1] ? 1 : 0, j = z > DK.z[1] ? 1 : 0, u = (x - DK.x[i]) / (DK.x[i + 1] - DK.x[i]), v = (z - DK.z[j]) / (DK.z[j + 1] - DK.z[j]), a = DK.y[j], b = DK.y[j + 1]; return (a[i] * (1 - u) + a[i + 1] * u) * (1 - v) + (b[i] * (1 - u) + b[i + 1] * u) * v; };
export const T = {
  car: 1, row: 2, lamp: 10, corral: 11, cartrow: 12, cart: 13, stops: 14, bollard: 15, bin: 16, ice: 17, propane: 18, pallet: 19, pumpkin: 20, bench: 21, rack: 22, news: 23, vend: 24, planter: 25, mat: 26, aboard: 27, accsign: 28, hydrant: 29, pay: 30, cabinet: 31,
  mail: 32, grate: 33, cone: 34, dumpster: 35, flowers: 36, wheelie: 37, island: 40, lines: 50, blue: 51, hatch: 52, arrow: 53, stopbar: 54, fire: 55, zebra: 56, kerbred: 57, seal: 61, patch: 62, manhole: 63, drain: 64, tree: 70,
};
const STEP = 0.145, CELL = 64;

interface Items { n: number; k: Uint8Array; x: Float32Array; z: Float32Array; w: Float32Array; a: Uint16Array; b: Uint16Array; c: Uint8Array }
function read(buf: ArrayBuffer): Items {   // (a run of wheel stops is one entry: how many, how far apart)
  const B = new Uint8Array(buf), n = new DataView(buf).getUint32(0, true); let o = 4; const u8 = () => B.subarray(o, (o += n)).slice(), u16 = () => { const r = new Uint16Array(n); for (let i = 0; i < n; i++) r[i] = B[o + i] | (B[o + n + i] << 8); o += 2 * n; return r; };
  const place = () => { const r = new Float32Array(n); let q = 0; for (let i = 0; i < n; i++) { const v = B[o + i] | (B[o + n + i] << 8) | (B[o + 2 * n + i] << 16) | (B[o + 3 * n + i] << 24); q += (v >>> 1) ^ -(v & 1); r[i] = q * 0.01; } o += 4 * n; return r; };
  const I: Items = { n, k: u8(), x: place(), z: place(), w: Float32Array.from(u16(), (v) => (v / 65535) * Math.PI * 2), a: u16(), b: u16(), c: u8() }; let m = 0; for (let i = 0; i < n; i++) m += I.k[i] === T.stops ? I.a[i] : 1;
  const O: Items = { n: m, k: new Uint8Array(m), x: new Float32Array(m), z: new Float32Array(m), w: new Float32Array(m), a: new Uint16Array(m), b: new Uint16Array(m), c: new Uint8Array(m) }; let j = 0;
  for (let i = 0; i < n; i++) for (let e = 0; e < (I.k[i] === T.stops ? I.a[i] : 1); e++, j++) { const d = (e * I.b[i]) / 100; O.k[j] = I.k[i]; O.x[j] = I.x[i] + (e ? d * Math.cos(I.w[i]) : 0); O.z[j] = I.z[i] + (e ? d * Math.sin(I.w[i]) : 0); O.w[j] = I.w[i]; O.a[j] = I.a[i]; O.b[j] = I.b[i]; O.c[j] = I.c[i]; } return O;
}

// ------------------------------------------------------------------ paint: polygons for the ground's material
/** Strokes of the letters painted on tar and put on boxes, in a cell of 4 x 6 (x right, y up). */
const FONT: Record<string, number[][]> = { F: [[0, 0, 0, 6], [0, 6, 4, 6], [0, 3.2, 3, 3.2]], I: [[2, 0, 2, 6]], R: [[0, 0, 0, 6], [0, 6, 4, 6], [4, 6, 4, 3], [4, 3, 0, 3], [1.6, 3, 4, 0]], E: [[4, 0, 0, 0], [0, 0, 0, 6], [0, 6, 4, 6], [0, 3.1, 3, 3.1]], L: [[0, 6, 0, 0], [0, 0, 4, 0]], A: [[0, 0, 2, 6], [2, 6, 4, 0], [0.8, 2.1, 3.2, 2.1]], N: [[0, 0, 0, 6], [0, 6, 4, 0], [4, 0, 4, 6]], S: [[4, 6, 0, 6], [0, 6, 0, 3], [0, 3, 4, 3], [4, 3, 4, 0], [4, 0, 0, 0]], T: [[2, 0, 2, 6], [0, 6, 4, 6]], O: [[0, 0, 0, 6], [0, 6, 4, 6], [4, 6, 4, 0], [4, 0, 0, 0]], P: [[0, 0, 0, 6], [0, 6, 4, 6], [4, 6, 4, 3], [4, 3, 0, 3]], C: [[4, 6, 0, 6], [0, 6, 0, 0], [0, 0, 4, 0]] };
/** Calls put(x0, y0, x1, y1) for every stroke of a word h high, centred on 0, its foot at 0; returns how wide it is. */
function word(t: string, h: number, put: (x0: number, y0: number, x1: number, y1: number) => void, wide = 1): number { const s = h / 6, w = s * wide, W = (t.length * 5.6 - 1.6) * w; [...t].forEach((c, i) => { for (const q of FONT[c] ?? []) put((i * 5.6 + q[0]) * w - W / 2, q[1] * s, (i * 5.6 + q[2]) * w - W / 2, q[3] * s); }); return W; }

export interface PaintSoup { pos: Float32Array; uv: Float32Array; nor: Int8Array; mat: Uint8Array; index: Uint32Array; chunks: Chunk[] }
const WHITE = 0, BLUE = 10, RED = 11;
function paint(I: Items, q: CityData): PaintSoup {
  const cells = new Map<number, { p: number[]; m: number[]; uv: number[]; i: number[]; y0: number; y1: number }>(), S = 128;
  let cx = 0, cz = 0, cos = 1, sin = 0, cell: { p: number[]; m: number[]; uv: number[]; i: number[]; y0: number; y1: number };
  const go = (i: number) => { cx = I.x[i]; cz = I.z[i]; cos = Math.cos(I.w[i]); sin = Math.sin(I.w[i]); const k = Math.floor((cx + 8192) / S) * 1000 + Math.floor((cz + 8192) / S); cell = cells.get(k)!; if (!cell) cells.set(k, (cell = { p: [], m: [], uv: [], i: [], y0: 1e9, y1: -1e9 })); };
  /** a polygon in the item's own frame (x along it, z square to it) */
  const poly = (pts: number[][], aux: number, lift = 0, uv?: number[][], z2 = 0, w2 = 0) => {
    const o = cell.p.length / 3; for (let j = 0; j < pts.length; j++) { const [a, b] = pts[j], x = cx + a * cos - b * sin, z = cz + a * sin + b * cos, y = q.base(x, z) + (q.kerbDist(x, z) < 0 ? STEP : 0.002) + lift; cell.p.push(x, y, z); cell.uv.push(uv ? uv[j][0] : a + 20, uv ? uv[j][1] : b + 50); cell.m.push(K.paint, aux, z2, w2); cell.y0 = Math.min(cell.y0, y); cell.y1 = Math.max(cell.y1, y); }
    for (let j = 1; j < pts.length - 1; j++) cell.i.push(o, o + j, o + j + 1);
  };
  const rect = (x: number, z: number, hx: number, hz: number, aux: number, lift = 0) => poly([[x - hx, z - hz], [x + hx, z - hz], [x + hx, z + hz], [x - hx, z + hz]], aux, lift);
  const stroke = (x0: number, z0: number, x1: number, z1: number, w: number, aux: number, lift = 0) => { const dx = x1 - x0, dz = z1 - z0, l = Math.hypot(dx, dz) || 1, nx = (-dz / l) * w / 2, nz = (dx / l) * w / 2, ex = (dx / l) * w * 0.4, ez = (dz / l) * w * 0.4; poly([[x0 - ex + nx, z0 - ez + nz], [x1 + ex + nx, z1 + ez + nz], [x1 + ex - nx, z1 + ez - nz], [x0 - ex - nx, z0 - ez - nz]], aux, lift); };
  const text = (t: string, h: number, x: number, z: number, w: number, aux: number, wide = 1, turn = 1) => word(t, h, (a, b, c, d) => stroke(x + a * turn, z - b * turn, x + c * turn, z - d * turn, w, aux), wide);
  for (let i = 0; i < I.n; i++) {
    const a = I.a[i] / 100, b = I.b[i] / 100;
    switch (I.k[i]) {
      case T.lines: { go(i); const per = b, dep = I.c[i] / 10; for (let k = 0; k <= I.a[i]; k++) rect(k * per, dep / 2, 0.05, dep / 2, WHITE); break; }
      case T.blue: {   // the blue square with the person in a wheelchair, upright for who drives in
        go(i); rect(0, 0, 0.74, 0.74, BLUE); for (const s of [-1, 1]) rect(s * a / 2, 0, 0.066, b / 2 + 0.03, BLUE, 0.006); const L = 0.009, s = (x0: number, y0: number, x1: number, y1: number, w = 0.085) => stroke(-x0, y0, -x1, y1, w, WHITE, L);
        const disc = (x: number, y: number, r: number) => poly([0, 1, 2, 3, 4, 5].map((k) => [-x + Math.cos(k * 1.0472) * r, y + Math.sin(k * 1.0472) * r]), WHITE, L); disc(-0.1, 0.5, 0.085); s(-0.1, 0.36, -0.06, 0.02); s(-0.09, 0.2, 0.17, 0.2); s(-0.06, 0.02, 0.24, 0.02); s(0.24, 0.02, 0.36, -0.34); s(0.36, -0.34, 0.46, -0.3);
        for (let k = 0; k < 7; k++) { const p = (j: number) => { const w = 2.1 + j * 0.62; return [-0.02 + Math.cos(w) * 0.36, -0.16 + Math.sin(w) * 0.36]; }, [x0, y0] = p(k), [x1, y1] = p(k + 1); s(x0, y0, x1, y1, 0.075); } break;
      }
      case T.hatch: { go(i); const hx = a / 2 - 0.1, hz = b / 2, n = Math.ceil((hz * 2 + hx * 2) / 0.95); for (let k = 0; k < n; k++) { let z0 = -hz + (k + 0.5) * 0.95, x0 = -hx, x1 = hx, z1 = z0 - 2 * hx; if (z0 > hz) { x0 += z0 - hz; z0 = hz; } if (z1 < -hz) { x1 -= -hz - z1; z1 = -hz; } if (x1 - x0 > 0.15) stroke(x0, z0, x1, z1, 0.11, BLUE); } for (const s of [-1, 1]) rect(s * a / 2, 0, 0.055, hz, BLUE); rect(0, -hz, a / 2, 0.055, BLUE); break; }
      case T.arrow: go(i); rect(0, 0.45, 0.07, 0.75, WHITE); poly([[-0.33, -0.28], [0.33, -0.28], [0, -1.25]], WHITE); break;
      case T.stopbar: go(i); rect(0, 0, a / 2, 0.17, WHITE); if (I.c[i] && a > 1.9) text('STOP', 1.25, 0, 2.0, 0.13, WHITE, 0.42); break;
      case T.fire: { go(i); for (let x = -a / 2; x < a / 2 - 0.1; x += 6) { const h = Math.min(3, (a / 2 - x) / 2); rect(x + h, 0.62, h, 0.05, RED); } for (let x = -a / 2 + 4; x < a / 2 - 3; x += 9) text('FIRE LANE', 0.55, x, 0.28, 0.095, RED); break; }
      case T.zebra: go(i); for (let x = -a / 2 + 0.2; x < a / 2; x += 0.75) rect(x, 0, 0.2, b / 2, WHITE); break;
      case T.kerbred: go(i); rect(0, 0, a / 2, 0.062, RED, 0.002); break;
      case T.patch: { go(i); const hl = Math.min(8, Math.max(0.6, a / 2)), hw = Math.min(2.4, Math.max(0.4, b / 2)); poly([[-hl, -hw], [hl, -hw], [hl, hw], [-hl, hw]], 8, 0, [[0, 0], [hl * 2, 0], [hl * 2, hw * 2], [0, hw * 2]], Math.round(hl * 30), Math.round(hw * 100)); break; }
      case T.manhole: go(i); poly([[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]], 3, -0.003, [[0.5, 0.5], [1.5, 0.5], [1.5, 1.5], [0.5, 1.5]]); break;
      case T.drain: go(i); poly([[-0.46, -0.2125], [0.46, -0.2125], [0.46, 0.2125], [-0.46, 0.2125]], 5, -0.003, [[0, 0], [0.92, 0], [0.92, 0.425], [0, 0.425]]); break;
    }
  }
  let nv = 0, ni = 0; for (const c of cells.values()) { nv += c.p.length / 3; ni += c.i.length; }
  const pos = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), nor = new Int8Array(nv * 4), mat = new Uint8Array(nv * 4), index = new Uint32Array(ni), chunks: Chunk[] = []; let v = 0, i = 0;
  for (const [k, c] of cells) {
    pos.set(c.p, v * 3); uv.set(c.uv, v * 2); mat.set(c.m, v * 4); for (let j = 0; j < c.i.length; j++) index[i + j] = c.i[j] + v; const x0 = Math.floor(k / 1000) * S - 8192, z0 = (k % 1000) * S - 8192;
    chunks.push({ x0: x0 - 8, z0: z0 - 8, x1: x0 + S + 8, z1: z0 + S + 8, y0: c.y0 - 1, y1: c.y1 + 1, start: i, count: c.i.length }); v += c.p.length / 3; i += c.i.length;
  }
  for (let j = 0; j < nv; j++) { const n = normalAt(q, pos[j * 3], pos[j * 3 + 2]); nor[j * 4] = n[0] * 127; nor[j * 4 + 1] = n[1] * 127; nor[j * 4 + 2] = n[2] * 127; }
  return { pos, uv, nor, mat, index, chunks };
}
function normalAt(q: CityData, x: number, z: number): P3 { const e = 1.2, gx = (q.base(x + e, z) - q.base(x - e, z)) / (2 * e), gz = (q.base(x, z + e) - q.base(x, z - e)) / (2 * e), l = 1 / Math.sqrt(1 + gx * gx + gz * gz); return [-gx * l, l, -gz * l]; }

// ------------------------------------------------------------------ the shapes. x right, y up, -z the front; ground at 0
/** a thing's way of being: reach near and far version; lies: tilts with the ground; post: radius of what stops a car; box: half sizes of the same; fly: how high its middle, thrown when hit; pad: size for the view test */
interface Kind { make: (p: Prop, n: number) => void; variants?: number; reach: [number, number]; lies?: boolean; post?: number; box?: P3; fly?: number; pad?: number }
const white: P3 = [0.62, 0.62, 0.6];
/** The wire basket of a trolley at z, and what carries it. */
function trolley(p: Prop, z: number, whole: boolean) {
  const S = 2.6, net = (a: P3, b: P3, c: P3, d: P3, n: P3) => { p.set(C.mesh, 0.4); const w = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) * S, h = Math.hypot(d[0] - a[0], d[1] - a[1], d[2] - a[2]) * S; p.quad(a, b, c, d, n, C.mesh, [0.3, 0.1, 0.3 + w, 0.1, 0.3 + w, 0.1 + Math.min(2.6, h), 0.3, 0.1 + Math.min(2.6, h)]); };
  const f0 = z - 0.46, b0 = z + 0.36, T1 = 0.98, B = 0.55; for (const s of [-1, 1]) net([s * 0.19, B, f0 + 0.12], [s * 0.24, B - 0.03, b0], [s * 0.29, T1 + 0.03, b0], [s * 0.22, T1 - 0.05, f0], [s, 0, 0]);
  net([-0.19, B, f0 + 0.12], [0.19, B, f0 + 0.12], [0.22, T1 - 0.05, f0], [-0.22, T1 - 0.05, f0], [0, 0, -1]); if (whole) { net([-0.24, B - 0.03, b0], [0.24, B - 0.03, b0], [0.29, T1 + 0.03, b0], [-0.29, T1 + 0.03, b0], [0, 0, 1]); net([-0.19, B, f0 + 0.12], [0.19, B, f0 + 0.12], [0.24, B - 0.03, b0], [-0.24, B - 0.03, b0], [0, 1, 0]); }
  p.set(C.paint, 0.42, 0.02, 0.02).rod([-0.29, T1 + 0.07, b0 + 0.1], [0.29, T1 + 0.07, b0 + 0.1], 0.019, 3); p.set(C.metal, 0.42); for (const s of [-1, 1]) { p.rod([s * 0.29, T1 + 0.06, b0 + 0.1], [s * 0.25, 0.14, b0 - 0.02], 0.013, 3); p.rod([s * 0.25, 0.14, b0 - 0.02], [s * 0.18, 0.14, f0 + 0.08], 0.013, 3); if (whole || s) p.rod([s * 0.18, 0.14, f0 + 0.08], [s * 0.19, B, f0 + 0.14], 0.012, 3); }
  p.set(C.metal, 0.5); if (whole) for (const s of [-1, 1]) p.rod([s * 0.29, T1 + 0.03, b0], [s * 0.22, T1 - 0.05, f0], 0.011, 3).rod([s * 0.22, T1 - 0.05, f0], [s * 0.19, B, f0 + 0.12], 0.009, 3); p.rod([-0.22, T1 - 0.05, f0], [0.22, T1 - 0.05, f0], 0.011, 3);
  p.set(C.paint, 0.025); for (const s of [-1, 1]) for (const w of whole ? [f0 + 0.1, b0 - 0.02] : [b0 - 0.02]) for (const h of [0, 1]) p.quad([s * 0.2, h * 0.12, w - 0.03], [s * 0.2, h * 0.12, w + 0.03], [s * 0.2, 0.06, w + 0.06], [s * 0.2, 0.06, w - 0.06], [s, 0, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]);
}
const letters = (p: Prop, t: string, x: number, y: number, z: number, h: number, w: number, wide = 1) => word(t, h, (a, b, c, d) => { const l = Math.hypot(c - a, d - b) || 1, nx = (-(d - b) / l) * w / 2, ny = ((c - a) / l) * w / 2, q = (u: number, v: number): P3 => [x - u, y + v, z]; p.quad(q(a + nx, b + ny), q(c + nx, d + ny), q(c - nx, d - ny), q(a - nx, b - ny), [0, 0, -1], p.code, [0, 0, 1, 0, 1, 1, 0, 1]); }, wide);
const KINDS: Record<number, Kind> = {
  [T.lamp]: { reach: [230, 420], post: 0.36, pad: 9, make: (p) => {   // a square bronze pole on a concrete foot, two flat heads
    p.set(C.concrete, 0.34).pole(0, -0.3, 0, 0.31, 0.31, 1.15, 10, true); p.set(C.paint, 0.05, 0.044, 0.038).at(0, 0.85, 0, 0.17, 0.17, 0.05); p.pole(0, 0.9, 0, 0.1, 0.075, 7.05, 4, true);
    for (const s of [-1, 1]) { p.set(C.paint, 0.05, 0.044, 0.038).at(s * 0.32, 7.78, 0, 0.27, 0.035, 0.08).at(s * 0.86, 7.75, 0, 0.32, 0.2, 0.13); p.set(C.lamp, 1, 0.94, 0.88).at(s * 0.86, 7.725, 0, 0.22, 0.13, 0.03); } } },
  [T.corral]: { reach: [110, 200], lies: true, pad: 4, make: (p) => {   // stretched to the bay: rails on both sides and at the back, a sign at the mouth
    p.set(C.metal, 0.38); const e = 0.02; for (const y of [0.38, 0.92]) { for (const s of [-1, 1]) p.rod([s * e, y, -e], [s * e, y, e], 0.026, 4); p.rod([-e, y, e], [e, y, e], 0.026, 4); } for (const s of [-1, 1]) for (const z of [-e, e]) p.pole(s * e, 0, z, 0.03, 0.03, 0.95, 5, true);
    p.pole(e, 0.9, -e, 0.026, 0.026, 1.75, 4, true); p.set(C.paint, 0.03, 0.09, 0.3).at(e, 2.0, -e, 0.27, 0.012, 0.62); p.set(C.paint, ...white); letters(p, 'CART', e, 2.36, -e - 0.02, 0.13, 0.022, 0.8); letters(p, 'RETRN', e, 2.13, -e - 0.02, 0.1, 0.018, 0.8); } },
  [T.cartrow]: { reach: [95, 180], variants: 3, lies: true, box: [0.3, 0.8, 0.7], pad: 2, make: (p, n) => { for (let k = 0; k < n + 2; k++) trolley(p, 0.35 * (n + 1) * 0.5 - k * 0.3, k === n + 1 || k === 0); } },
  [T.cart]: { reach: [90, 170], lies: true, fly: 0.45, pad: 1, make: (p) => trolley(p, 0, true) },
  [T.stops]: { reach: [48, 110], lies: true, pad: 1, make: (p) => { p.set(C.concrete, 0.4); const w = 0.9, a = 0.085, b = 0.045, h = 0.13; p.quad([-w, 0, -a], [w, 0, -a], [w, h, -b], [-w, h, -b], [0, 0.35, -0.94], C.concrete, [0, 0, 2, 0, 2, 0.2, 0, 0.2]); p.quad([-w, 0, a], [w, 0, a], [w, h, b], [-w, h, b], [0, 0.35, 0.94], C.concrete, [0, 0, 2, 0, 2, 0.2, 0, 0.2]); p.quad([-w, h, -b], [w, h, -b], [w, h, b], [-w, h, b], [0, 1, 0], C.concrete, [0, 0, 2, 0, 2, 0.1, 0, 0.1]); for (const s of [-1, 1]) p.quad([s * w, 0, -a], [s * w, 0, a], [s * w, h, b], [s * w, h, -b], [s, 0, 0], C.concrete, [0, 0, 0.2, 0, 0.2, 0.2, 0, 0.2]); } },
  [T.bollard]: { reach: [70, 150], post: 0.14, make: (p) => { p.set(C.paint, 0.55, 0.36, 0.02).pole(0, -0.05, 0, 0.085, 0.085, 1.02, 7).pole(0, 0.97, 0, 0.085, 0.03, 0.06, 7, true); p.set(C.paint, 0.5, 0.03, 0.02).pole(0, 0.72, 0, 0.087, 0.087, 0.09, 7); } },
  [T.bin]: { reach: [75, 150], fly: 0.5, make: (p) => { p.set(C.paint, 0.05, 0.075, 0.06).pole(0, 0.03, 0, 0.25, 0.29, 0.8, 9); p.set(C.paint, 0.03).pole(0, 0.83, 0, 0.31, 0.31, 0.05, 9, true); p.set(C.paint, 0.05, 0.075, 0.06).pole(0, 0.88, 0, 0.26, 0.1, 0.2, 9, true); } },
  [T.ice]: { reach: [90, 170], box: [0.85, 0.42, 1.9], pad: 2, make: (p) => { p.set(C.paint, 0.5, 0.53, 0.56).at(0, 0.08, 0, 0.84, 0.4, 1.85); p.set(C.paint, 0.03, 0.14, 0.4).at(0, 1.45, -0.405, 0.82, 0.012, 0.46); p.set(C.paint, ...white); letters(p, 'ICE', 0, 1.52, -0.425, 0.32, 0.075, 1.1); p.set(C.paint, 0.4, 0.43, 0.46).at(-0.41, 0.2, -0.41, 0.385, 0.015, 1.18).at(0.41, 0.2, -0.41, 0.385, 0.015, 1.18); p.set(C.metal, 0.2).at(-0.09, 0.6, -0.44, 0.015, 0.02, 0.4).at(0.09, 0.6, -0.44, 0.015, 0.02, 0.4); } },
  [T.propane]: { reach: [80, 160], box: [0.75, 0.42, 1.7], pad: 2, make: (p) => { p.set(C.paint, 0.3, 0.31, 0.32).at(0, 0.02, 0, 0.74, 0.4, 0.08).at(0, 0.86, 0, 0.72, 0.38, 0.03).at(0, 1.66, 0, 0.74, 0.4, 0.05); for (const x of [-0.72, 0, 0.72]) p.at(x, 0.1, -0.38, 0.025, 0.025, 1.56); p.set(C.mesh, 0.4); for (const s of [-1, 1]) p.quad([s * 0.73, 0.1, -0.38], [s * 0.73, 0.1, 0.38], [s * 0.73, 1.66, 0.38], [s * 0.73, 1.66, -0.38], [s, 0, 0], C.mesh, [0.3, 0.1, 1.8, 0.1, 1.8, 2.8, 0.3, 2.8]); for (const y of [0.1, 0.89]) for (const x of [-0.52, -0.18, 0.18, 0.52]) { p.set(C.paint, 0.58, 0.58, 0.56).pole(x, y + 0.02, -0.12, 0.15, 0.15, 0.34, 7).pole(x, y + 0.36, -0.12, 0.15, 0.06, 0.09, 7, true); } } },
  [T.pallet]: { reach: [70, 150], box: [0.62, 0.52, 0.9], pad: 1.5, make: (p) => { p.set(C.wood, 0.3, 0.2, 0.11); for (const z of [-0.42, 0, 0.42]) p.at(0, 0, z, 0.6, 0.06, 0.13); p.set(C.paint, 0.42, 0.33, 0.2); for (let y = 0; y < 5; y++) for (const x of [-0.3, 0.3]) { p.set(C.paint, ...((y + (x > 0 ? 1 : 0)) % 2 ? [0.42, 0.33, 0.2] : [0.36, 0.28, 0.17]) as P3).at(x + (y % 2 ? 0.015 : -0.015), 0.14 + y * 0.145, 0, 0.285, 0.47, 0.135); } } },
  [T.pumpkin]: { reach: [70, 150], box: [0.62, 0.52, 0.8], pad: 1.5, make: (p) => { p.set(C.wood, 0.34, 0.24, 0.13).at(0, 0, 0, 0.6, 0.5, 0.52); let r = 3; const R = () => (r = (r * 16807) % 2147483647) / 2147483647; for (const x of [-0.39, 0, 0.39]) for (const z of [-0.3, 0.02, 0.32]) { const s = 0.14 + R() * 0.05, y = 0.5 + R() * 0.07, k = 0.8 + R() * 0.3; p.set(C.paint, 0.55 * k, 0.17 * k, 0.012).pole(x + R() * 0.05, y, z, s * 0.75, s, s * 0.55, 6).pole(x + R() * 0.05, y + s * 0.55, z, s, s * 0.35, s * 0.6, 6, true); } } },
  [T.bench]: { reach: [70, 150], post: 0.3, pad: 1.5, make: (p) => { for (const x of [-0.75, 0.75]) p.set(C.paint, 0.02).at(x, 0, 0, 0.03, 0.24, 0.42).at(x, 0.42, 0.22, 0.03, 0.03, 0.42); p.set(C.paint, 0.05, 0.13, 0.075); for (const z of [-0.17, 0, 0.13]) p.at(0, 0.42, z, 0.9, 0.065, 0.035); for (const y of [0.55, 0.72]) p.at(0, y, 0.24, 0.9, 0.02, 0.11); } },
  [T.rack]: { reach: [65, 140], make: (p) => { p.set(C.metal, 0.4); for (const x of [-0.6, 0, 0.6]) p.rod([x, 0, -0.33], [x, 0.82, -0.3], 0.026, 4).rod([x, 0.82, -0.3], [x, 0.82, 0.3], 0.026, 4).rod([x, 0.82, 0.3], [x, 0, 0.33], 0.026, 4); } },
  [T.news]: { reach: [70, 150], fly: 0.6, make: (p) => { [[0.03, 0.09, 0.28], [0.4, 0.05, 0.03], [0.5, 0.36, 0.04]].forEach((c, k) => { const x = (k - 1) * 0.5; p.set(C.paint, 0.05).at(x, 0, 0, 0.05, 0.05, 0.5); p.set(C.paint, ...(c as P3)).at(x, 0.48, 0, 0.225, 0.2, 0.62); p.set(C.glass, 0.1).at(x, 0.72, -0.205, 0.17, 0.008, 0.3); }); } },
  [T.vend]: { reach: [90, 170], box: [0.95, 0.42, 1.85], pad: 2, make: (p) => { for (const [x, c] of [[-0.48, [0.36, 0.02, 0.02]], [0.48, [0.02, 0.08, 0.3]]] as [number, P3][]) { p.set(C.paint, ...c).at(x, 0.04, 0, 0.45, 0.4, 1.8); p.set(C.room, 0.5, 0.52, 0.55).at(x - 0.08, 0.45, -0.405, 0.31, 0.01, 1.28); p.set(C.paint, 0.03).at(x + 0.34, 0.8, -0.41, 0.06, 0.012, 0.5).at(x - 0.08, 0.2, -0.41, 0.28, 0.012, 0.16); for (const y of [0.68, 0.92, 1.16, 1.4]) p.set(C.paint, ...c).at(x - 0.08, y, -0.42, 0.29, 0.01, 0.05); } } },
  [T.planter]: { reach: [85, 170], post: 0.5, pad: 1.5, make: (p) => { p.set(C.concrete, 0.36, 0.34, 0.31).pole(0, 0, 0, 0.38, 0.5, 0.55, 8); p.set(C.concrete, 0.4, 0.38, 0.35).pole(0, 0.5, 0, 0.53, 0.53, 0.07, 8); p.set(21, 0.09, 0.06, 0.04).pole(0, 0.52, 0, 0.5, 0.5, 0.02, 8, true); p.set(C.bush, 0.06, 0.1, 0.03).pole(0, 0.52, 0, 0.36, 0.44, 0.3, 8).pole(0, 0.82, 0, 0.44, 0.16, 0.32, 8, true); p.set(C.bush, 0.35, 0.09, 0.02).pole(0.26, 0.55, -0.2, 0.18, 0.05, 0.3, 6, true).pole(-0.24, 0.55, 0.2, 0.17, 0.05, 0.28, 6, true); } },
  [T.mat]: { reach: [40, 90], lies: true, make: (p) => { p.set(C.leafy, 0.045, 0.045, 0.05).at(0, 0, 0, 0.03, 0.03, 0.014); } },
  [T.aboard]: { reach: [65, 140], fly: 0.4, make: (p) => { p.set(C.wood, 0.2, 0.12, 0.06); const w = 0.3, h = 0.95, d = 0.24; for (const s of [-1, 1]) { p.set(C.wood, 0.2, 0.12, 0.06).quad([-w, 0, s * d], [w, 0, s * d], [w, h, s * 0.02], [-w, h, s * 0.02], [0, 0.23, s * 0.97], C.wood, [0, 0, 0.6, 0, 0.6, 1, 0, 1]); const e = s * 0.008, q = (x: number, t: number): P3 => [x, h * t, s * (d + (0.02 - d) * t) + e]; p.set(C.paint, 0.02, 0.022, 0.024).quad(q(-w * 0.86, 0.12), q(w * 0.86, 0.12), q(w * 0.86, 0.94), q(-w * 0.86, 0.94), [0, 0.23, s * 0.97], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } } },
  [T.accsign]: { reach: [70, 150], post: 0.05, make: (p) => { p.set(C.metal, 0.4).pole(0, 0, 0, 0.028, 0.028, 2.15, 5, true); p.set(C.paint, 0.02, 0.1, 0.36).at(0, 1.62, -0.035, 0.155, 0.008, 0.5); p.set(C.paint, ...white).at(0, 1.68, -0.045, 0.05, 0.004, 0.2).at(-0.03, 1.92, -0.045, 0.03, 0.004, 0.06).at(0.05, 1.74, -0.045, 0.05, 0.004, 0.03); } },
  [T.hydrant]: { reach: [80, 160], post: 0.2, make: (p) => { p.set(C.paint, 0.72, 0.32, 0.018).pole(0, 0, 0, 0.17, 0.15, 0.09, 8, true).pole(0, 0.09, 0, 0.105, 0.105, 0.5, 8).pole(0, 0.56, 0, 0.14, 0.14, 0.05, 8, true); p.set(C.paint, 0.018, 0.09, 0.045).pole(0, 0.61, 0, 0.12, 0.03, 0.15, 8, true).pole(0, 0.76, 0, 0.03, 0.03, 0.05, 5, true); p.set(C.paint, 0.72, 0.32, 0.018); p.rod([-0.19, 0.43, 0], [0.19, 0.43, 0], 0.055, 6).rod([0, 0.4, 0], [0, 0.4, -0.2], 0.07, 6); p.at(-0.2, 0.39, 0, 0.012, 0.03, 0.08).at(0.2, 0.39, 0, 0.012, 0.03, 0.08).at(0, 0.35, -0.21, 0.05, 0.012, 0.1); } },
  [T.pay]: { reach: [75, 150], post: 0.16, make: (p) => { p.set(C.paint, 0.045, 0.05, 0.055).at(0, 0, 0, 0.14, 0.11, 1.05).at(0, 1.05, 0, 0.19, 0.14, 0.52); p.set(C.paint, 0.03, 0.13, 0.4).at(0, 1.57, 0, 0.19, 0.03, 0.3); p.set(C.paint, ...white); letters(p, 'P', 0, 1.62, -0.035, 0.2, 0.04); p.set(C.room, 0.22, 0.3, 0.26).at(-0.04, 1.33, -0.145, 0.09, 0.006, 0.12); p.set(C.metal, 0.3).at(0.1, 1.2, -0.145, 0.03, 0.01, 0.12); } },
  [T.cabinet]: { reach: [100, 190], box: [0.55, 0.36, 1.35], pad: 2, make: (p) => { p.set(C.concrete, 0.3).at(0, -0.05, 0, 0.6, 0.42, 0.14); p.set(C.paint, 0.15, 0.19, 0.145).at(0, 0.09, 0, 0.53, 0.34, 1.2).at(0, 1.29, 0, 0.56, 0.37, 0.04); p.set(C.paint, 0.11, 0.145, 0.11).at(-0.26, 0.18, -0.345, 0.24, 0.008, 1.02).at(0.26, 0.18, -0.345, 0.24, 0.008, 1.02); p.set(C.metal, 0.25).at(0.06, 0.66, -0.36, 0.015, 0.02, 0.16); p.set(C.paint, 0.55, 0.38, 0.03).at(-0.26, 0.9, -0.356, 0.07, 0.003, 0.12); } },
  [T.mail]: { reach: [80, 160], post: 0.3, make: (p) => { p.set(C.paint, 0.02, 0.05, 0.19); for (const [x, z] of [[-0.23, -0.19], [0.23, -0.19], [-0.23, 0.19], [0.23, 0.19]]) p.at(x, 0, z, 0.03, 0.03, 0.2); p.at(0, 0.18, 0, 0.27, 0.24, 0.82); for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI, b = ((k + 1) / 6) * Math.PI, q = (t: number, x: number): P3 => [x, 1 + Math.sin(t) * 0.24, -Math.cos(t) * 0.24]; p.quad(q(a, -0.27), q(a, 0.27), q(b, 0.27), q(b, -0.27), [0, Math.sin((a + b) / 2), -Math.cos((a + b) / 2)], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); for (const s of [-1, 1]) p.tri([s * 0.27, 1, 0], q(a, s * 0.27), q(b, s * 0.27), [s, 0, 0], C.paint, [0, 0, 1, 0, 0, 1]); } p.set(C.paint, 0.45, 0.46, 0.5).at(0, 0.72, -0.243, 0.17, 0.004, 0.14); } },
  [T.grate]: { reach: [45, 100], lies: true, make: (p) => { p.set(C.paint, 0.05, 0.042, 0.036); for (let k = 0; k < 5; k++) for (const s of [-1, 1]) { const o = 0.3 + k * 0.11, w = 0.035; p.quad([-0.78, 0.012, s * o - w], [0.78, 0.012, s * o - w], [0.78, 0.012, s * o + w], [-0.78, 0.012, s * o + w], [0, 1, 0], C.paint, [0, 0, 1, 0, 1, 0.1, 0, 0.1]); } for (const s of [-1, 1]) for (const o of [0.32, 0.75]) p.quad([s * o - 0.03, 0.014, -0.78], [s * o + 0.03, 0.014, -0.78], [s * o + 0.03, 0.014, 0.78], [s * o - 0.03, 0.014, 0.78], [0, 1, 0], C.paint, [0, 0, 0.1, 0, 0.1, 1, 0, 1]); } },
  [T.dumpster]: { reach: [110, 200], box: [1.0, 0.8, 1.3], pad: 2.5, make: (p) => { const g: P3 = [0.05, 0.12, 0.085]; p.set(C.paint, ...g); const a = 0.95, b = 0.62, c = 0.8; p.quad([-a, 0.15, -b], [a, 0.15, -b], [a, 1.0, -c], [-a, 1.0, -c], [0, -0.2, -0.98], C.paint, [0, 0, 2, 0, 2, 1, 0, 1]); p.quad([-a, 0.15, 0.7], [a, 0.15, 0.7], [a, 1.35, 0.7], [-a, 1.35, 0.7], [0, 0, 1], C.paint, [0, 0, 2, 0, 2, 1, 0, 1]); for (const s of [-1, 1]) { p.quad([s * a, 0.15, -b], [s * a, 0.15, 0.7], [s * a, 1.35, 0.7], [s * a, 1.0, -c], [s, 0, 0], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); p.set(C.paint, 0.03, 0.07, 0.05).at(s * (a + 0.05), 0.72, 0, 0.05, 0.5, 0.14); p.set(C.paint, 0.022).quad([s * 0.02, 1.02, -c - 0.03], [s * a, 1.02, -c - 0.03], [s * a, 1.38, 0.72], [s * 0.02, 1.38, 0.72], [0, 0.97, -0.24], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); p.set(C.paint, 0.02).rod([s * 0.75 - 0.03, 0.08, -0.45], [s * 0.75 + 0.03, 0.08, -0.45], 0.08, 5).rod([s * 0.75 - 0.03, 0.08, 0.5], [s * 0.75 + 0.03, 0.08, 0.5], 0.08, 5); p.set(C.paint, ...g); } } },
  [T.flowers]: { reach: [75, 150], box: [0.7, 0.45, 1.0], pad: 1.5, make: (p) => { let r = 5; const R = () => (r = (r * 16807) % 2147483647) / 2147483647, tone: P3[] = [[0.5, 0.06, 0.12], [0.5, 0.36, 0.03], [0.32, 0.05, 0.3], [0.5, 0.2, 0.02], [0.5, 0.47, 0.4]]; for (let k = 0; k < 3; k++) { p.set(C.wood, 0.22, 0.15, 0.08).at(0, 0.12 + k * 0.27, -0.26 + k * 0.27, 0.68, 0.14, 0.03); for (let j = 0; j < 4; j++) { const x = -0.5 + j * 0.335, z = -0.26 + k * 0.27, y = 0.15 + k * 0.27; p.set(C.paint, 0.02).pole(x, y, z, 0.07, 0.09, 0.12, 5); p.set(C.bush, ...tone[Math.floor(R() * 5)]).pole(x, y + 0.11, z, 0.13, 0.05, 0.16, 5, true); } } p.set(C.metal, 0.2); for (const s of [-1, 1]) p.rod([s * 0.66, 0, -0.38], [s * 0.66, 0.72, 0.36], 0.02, 3).rod([s * 0.66, 0.72, 0.36], [s * 0.66, 0, 0.38], 0.02, 3); } },
  [T.wheelie]: { reach: [75, 150], fly: 0.5, make: (p) => { p.set(C.paint, 0.03, 0.05, 0.12); const w = 0.27, q = (y: number, k: number): P3[] => [[-w * k, y, -0.3 * k], [w * k, y, -0.3 * k], [w * k, y, 0.3 * k], [-w * k, y, 0.3 * k]], a = q(0.05, 0.82), b = q(0.95, 1); for (let k = 0; k < 4; k++) { const j = (k + 1) % 4; p.quad(a[k], a[j], b[j], b[k], ([[0, 0, -1], [1, 0, 0], [0, 0, 1], [-1, 0, 0]] as P3[])[k], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } p.at(0, 0.95, -0.01, 0.3, 0.34, 0.07).at(0, 0.94, 0.35, 0.24, 0.03, 0.05); p.set(C.paint, 0.02).rod([-0.28, 0.1, 0.27], [-0.2, 0.1, 0.27], 0.1, 6).rod([0.2, 0.1, 0.27], [0.28, 0.1, 0.27], 0.1, 6); } },
  [T.island]: { reach: [170, 330], variants: 3, lies: true, pad: 4, make: (p, n) => {   // a kerb with round corners, stretched to its size: 0 bark, 1 lawn, 2 river stones
    const r = 0.42, w = 0.15, M = by(3, 5), E = 0.001, ring: [number, number, number, number][] = []; for (let q = 0; q < 4; q++) for (let k = 0; k <= M; k++) { const a = ((q + k / M) * Math.PI) / 2, sx = q === 0 || q === 3 ? 1 : -1, sz = q < 2 ? 1 : -1; ring.push([Math.cos(a), Math.sin(a), sx * E, sz * E]); }
    const at = (k: number, R: number, y: number): P3 => { const [c, s, ex, ez] = ring[k % ring.length]; return [ex + c * R, y, ez + s * R]; }, soil = 21 + n, col: P3 = n === 0 ? [0.066, 0.045, 0.031] : n === 1 ? [0.06, 0.085, 0.03] : [0.3, 0.27, 0.235];
    for (let k = 0; k < ring.length; k++) { const j = (k + 1) % ring.length, m: P3 = [(ring[k][0] + ring[j][0]) / 2, 0, (ring[k][1] + ring[j][1]) / 2], l = Math.hypot(m[0], m[2]); m[0] /= l; m[2] /= l; p.set(C.concrete, 0.42, 0.4, 0.365); p.quad(at(k, r, -0.1), at(j, r, -0.1), at(j, r - 0.02, 0.145), at(k, r - 0.02, 0.145), m, C.concrete, [k * 0.3, 0, k * 0.3 + 0.3, 0, k * 0.3 + 0.3, 0.2, k * 0.3, 0.2]); p.quad(at(k, r - 0.02, 0.145), at(j, r - 0.02, 0.145), at(j, r - w, 0.15), at(k, r - w, 0.15), [0, 1, 0], C.concrete, [k * 0.3, 0.3, k * 0.3 + 0.3, 0.3, k * 0.3 + 0.3, 0.45, k * 0.3, 0.45]);
      p.set(soil, ...col); p.quad(at(k, r - w, 0.13), at(j, r - w, 0.13), at(j, 0, 0.21), at(k, 0, 0.21), [m[0] * 0.25, 0.97, m[2] * 0.25], soil, [0, 0, 1, 0, 1, 1, 0, 1]); } p.quad([-E, 0.21, -E], [E, 0.21, -E], [E, 0.21, E], [-E, 0.21, E], [0, 1, 0], soil, [0, 0, 1, 0, 1, 1, 0, 1]); } },
};
/** half the size a stretched shape already has at nought */
const BASE: Record<number, number> = { [T.island]: 0.42, [T.corral]: 0.02, [T.mat]: 0.03 };

/** Quaternion of a turn by w (local x along (cos w, sin w)) on ground of normal n, into a at o. */
function lie(a: Float32Array, o: number, w: number, n: P3 | null) {
  const s = Math.sin(-w / 2), c = Math.cos(w / 2); if (!n) { a[o] = 0; a[o + 1] = s; a[o + 2] = 0; a[o + 3] = c; return; }
  const x = n[2], z = -n[0], W = 1 + n[1], l = Math.hypot(x, z, W), X = x / l, Z = z / l, V = W / l;                // up to n, the short way; then times the turn
  a[o] = X * c - Z * s; a[o + 1] = V * s; a[o + 2] = Z * c + X * s; a[o + 3] = V * c;
}
const rotQ = (q: any, v: any): any => { const t: any = q.xyz.cross(v).mul(2); return v.add(t.mul(q.w)).add(q.xyz.cross(t)); };

/** Things by squares of 64 m; the nearest first when there are more than fit. */
class Near {
  private cells: { x: number; z: number; i: Uint32Array }[] = []; readonly out: Uint32Array; readonly d: Float32Array; n = 0; private bin = new Uint16Array(512);
  constructor(ids: number[], private x: Float32Array, private z: Float32Array, private cap: number, room = 4096) { const m = new Map<number, number[]>(); for (const i of ids) { const k = Math.floor((x[i] + 8192) / CELL) * 1000 + Math.floor((z[i] + 8192) / CELL), l = m.get(k); if (l) l.push(i); else m.set(k, [i]); } for (const [k, l] of m) this.cells.push({ x: (Math.floor(k / 1000) + 0.5) * CELL - 8192, z: ((k % 1000) + 0.5) * CELL - 8192, i: Uint32Array.from(l) }); this.out = new Uint32Array(room); this.d = new Float32Array(room); }
  /** reach: metres, for one thing; far: the longest of them */
  pick(s: Sight, far: number, reach: (i: number) => number, pad: (i: number) => number, y: Float32Array, keep = 30) {
    const { out, d, bin } = this; let n = 0; bin.fill(0);
    for (const c of this.cells) { if (Math.hypot(c.x - s.x, c.z - s.z) > far + CELL * 0.71) continue; for (const i of c.i) { const X = this.x[i], Z = this.z[i], l = Math.hypot(X - s.x, Z - s.z); if (l > reach(i) || n >= out.length) continue; if (l > keep) { const p = pad(i), Y = y[i]; if (!s.sees(X, Y, Z, X, Y + p, Z, p)) continue; } out[n] = i; d[n++] = l; bin[Math.min(511, l | 0)]++; } }
    if (n > this.cap) { let k = 0, m = 0; while (k < 512 && m + bin[k] <= this.cap) m += bin[k++]; let o = 0; for (let j = 0; j < n; j++) if (d[j] < k) { out[o] = out[j]; d[o++] = d[j]; } n = o; } this.n = n;
  }
}

// ------------------------------------------------------------------ the kit: every shape in one storage buffer
const SPAN = 12;
class Kit {
  readonly root = new THREE.Group(); private D: { mesh: THREE.Mesh; g: THREE.InstancedBufferGeometry; buf: THREE.InstancedInterleavedBuffer; n: number; cap: number; max: number }[] = []; private from = new Map<number, [number, number]>();
  readonly ids: number[] = []; private near: Near; private Q: Float32Array; private Y: Float32Array; private slot: Uint8Array; private moving = new Map<number, Float32Array>(); private hit = new Set<number>(); private dirty = false; private fx = 0; private fz = 0;
  constructor(tiles: Tiles, private I: Items, private q: CityData) {
    // ---- the shapes unrolled: x y | z, code (5 bits), red 6, blue 5 | normal, green 6 | the coordinates of the picture on it
    const words: number[] = [], fit = (v: number, k: number) => Math.round(Math.max(-1, Math.min(1, v)) * k); let small = 0, big = 0; const SMALL = 40 * 3, sizes: [number, number][] = [];
    for (const k in KINDS) for (let v = 0; v < (KINDS[k].variants ?? 1); v++) {
      const p = new Prop(); p.id = 0; KINDS[k].make(p, v); const o = words.length / 4, n = p.i.length;
      for (const j of p.i) { const c = (e: number, b: number) => Math.round((p.c[j * 4 + e] / 255) * b), g = (e: number) => fit(p.n[j * 4 + e] / 127, 127) & 255, u = (e: number) => Math.min(65535, Math.max(0, Math.round((p.q[j * 3 + e] + 4) * 4096))), at = (e: number) => fit(p.p[j * 3 + e] / SPAN, 32767) & 0xffff; words.push((at(0) | (at(1) << 16)) >>> 0, (at(2) | (p.w[j * 2 + 1] << 16) | (c(0, 63) << 21) | (c(2, 31) << 27)) >>> 0, (g(0) | (g(1) << 8) | (g(2) << 16) | (c(1, 63) << 24)) >>> 0, (u(0) | (u(1) << 16)) >>> 0); }
      this.from.set(+k * 4 + v, [o, n]); sizes.push([+k * 4 + v, n]); if (n <= SMALL) small = Math.max(small, n); else big = Math.max(big, n);
    }
    const verts = new THREE.StorageBufferAttribute(Uint32Array.from(words), 4), A: any = at('i0', 'vec4'), Q: any = at('i1', 'vec4'), S: any = at('i2', 'vec4'), vi: any = (vertexIndex as any).toFloat();
    const W: any = (storage as any)(verts, 'uvec4', words.length / 4).toReadOnly().element((vertexIndex as any).add(A.w.toUint())).toVar(), s16 = (v: any): any => f(v.shiftLeft(16).toInt().shiftRight(16)).div(32767), h16 = (v: any): any => f(v.toInt().shiftRight(16)).div(32767), s8 = (v: any): any => f(v.toInt().shiftRight(24)).div(127), bits = (v: any, k: number, n: number): any => f(v.shiftRight(k).bitAnd(n)).div(n);
    const P: any = v3(s16(W.x), h16(W.x), s16(W.y)).mul(SPAN), sg = (v: any): any => sel(v.greaterThan(1e-4), f(1), sel(v.lessThan(-1e-4), f(-1), f(0))), wide: any = P.add(v3(sg(P.x).mul(S.x), 0, sg(P.z).mul(S.y))), on: any = sel(vi.lessThan(S.z), f(1), f(0)), nor: any = v3(s8(W.z.shiftLeft(24)), s8(W.z.shiftLeft(16)), s8(W.z.shiftLeft(8)));
    const mat = propMaterial(tiles, { src: { position: rotQ(Q, wide).mul(on).add(A.xyz), normal: rotQ(Q, nor), code: f(W.y.shiftRight(16).bitAnd(31)), col: v3(bits(W.y, 21, 63), bits(W.z, 24, 63), bits(W.y, 27, 31)).mul(S.w), uv: v3(f(W.w.bitAnd(65535)).div(4096).sub(4), f(W.w.shiftRight(16)).div(4096).sub(4), 0) } });
    for (const [max, cap, shadow] of [[small, by(300, 1100), by<boolean>(false, true)], [big, by(170, 620), true]] as [number, number, boolean][]) {
      const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Uint8Array(max * 4), 4, true)); const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(cap * 12), 12, 1); buf.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 3; i++) g.setAttribute('i' + i, new THREE.InterleavedBufferAttribute(buf, 4, i * 4)); g.instanceCount = 0;
      const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.castShadow = shadow; mesh.receiveShadow = true; mesh.name = max === small ? 'lot things' : 'lot shapes'; this.root.add(mesh); this.D.push({ mesh, g, buf, n: 0, cap, max });
    }
    // ---- where they stand
    const n = I.n; this.Q = new Float32Array(n * 4); this.Y = new Float32Array(n); this.slot = new Uint8Array(n);
    for (let i = 0; i < n; i++) { const k = I.k[i], K_ = KINDS[k]; if (!K_) continue; this.ids.push(i); this.Y[i] = q.height(I.x[i], I.z[i]); lie(this.Q, i * 4, I.w[i], K_.lies ? normalAt(q, I.x[i], I.z[i]) : null); const v = k === T.island ? Math.min(2, I.c[i]) : k === T.cartrow ? Math.max(0, Math.min(2, I.a[i] - 2)) : 0; this.slot[i] = v; }
    this.near = new Near(this.ids, I.x, I.z, by(430, 1600));
  }
  private far = Math.max(...Object.values(KINDS).map((k) => k.reach[by(0, 1)]));
  update(s: Sight) { const k = this.I.k, h = by(0, 1); this.near.pick(s, this.far, (i) => KINDS[k[i]].reach[h], (i) => KINDS[k[i]].pad ?? 1, this.Y); this.write(); }
  private write() {
    const { I, near } = this; for (const d of this.D) d.n = 0;
    for (let j = 0; j < near.n; j++) {
      const i = near.out[j], k = I.k[i], [o, n] = this.from.get(k * 4 + this.slot[i])!, D = this.D[n <= 120 ? 0 : 1]; if (D.n >= D.cap) continue; const A = D.buf.array as Float32Array, a = D.n++ * 12, m = this.moving.get(i), b = BASE[k];
      if (m) A.set(m.subarray(0, 3), a); else { A[a] = I.x[i]; A[a + 1] = this.Y[i]; A[a + 2] = I.z[i]; } A[a + 3] = o; for (let e = 0; e < 4; e++) A[a + 4 + e] = m ? m[3 + e] : this.Q[i * 4 + e]; A[a + 8] = b === undefined ? 0 : I.a[i] / 100 - b; A[a + 9] = b === undefined ? 0 : I.b[i] / 100 - b; A[a + 10] = n; A[a + 11] = 0.86 + ((i * 0.618) % 1) * 0.22;
    }
    for (const d of this.D) { d.g.instanceCount = d.n; d.mesh.visible = d.n > 0; if (d.n) { d.buf.clearUpdateRanges(); d.buf.addUpdateRange(0, d.n * 12); d.buf.needsUpdate = true; } } this.dirty = false;
  }
  /** Light things in the way of the car are thrown aside, fall and come to rest. A mover: place 3, turn 4, speed 3, spin 3. */
  step(dt: number, c: V3): number {
    const vx = (c.x - this.fx) / Math.max(dt, 1e-3), vz = (c.z - this.fz) / Math.max(dt, 1e-3), v = Math.hypot(vx, vz), I = this.I, near = this.near; this.fx = c.x; this.fz = c.z; let hits = 0;
    if (v > 1.2 && v < 110) { const ux = vx / v, uz = vz / v; for (let j = 0; j < near.n; j++) {
      const i = near.out[j], fly = KINDS[I.k[i]].fly; if (!fly) continue; let m = this.moving.get(i); const dx = (m ? m[0] : I.x[i]) - c.x, dz = (m ? m[2] : I.z[i]) - c.z; if (dx * dx + dz * dz > 30 || Math.abs((m ? m[1] : this.Y[i]) - c.y) > 2.5) continue; const along = dx * ux + dz * uz, side = -dx * uz + dz * ux; if (along < -1.8 || along > 2.6 + v * dt || Math.abs(side) > 1.3) continue;
      if (m && m[7] * ux + m[9] * uz > v * 0.4) continue; if (!m) { m = new Float32Array(13); m.set([I.x[i], this.Y[i], I.z[i]]); m.set(this.Q.subarray(i * 4, i * 4 + 4), 3); this.moving.set(i, m); } this.hit.add(i);
      const e = Math.sign(side || 1) * (0.5 + 0.5 * Math.random()), k = I.k[i] === T.cart ? 0.8 : 0.65; m.set([vx * k - uz * e * v * 0.25, 0.8 + Math.min(v * 0.12, 4.5) * (0.6 + Math.random() * 0.6), vz * k + ux * e * v * 0.25, uz * v * 0.25 + (Math.random() - 0.5) * 5, (Math.random() - 0.5) * 7, -ux * v * 0.25 + (Math.random() - 0.5) * 5], 7); hits++;
    } }
    for (const i of this.hit) {
      const m = this.moving.get(i)!, r = KINDS[I.k[i]].fly!; m[8] -= 9.81 * dt; for (let e = 0; e < 3; e++) m[e] += m[7 + e] * dt; const uy = 1 - 2 * (m[3] * m[3] + m[5] * m[5]), low = this.q.height(m[0], m[2]) + (1 - Math.abs(uy)) * r * 0.55 + (uy < 0 ? r * 1.6 * -uy : 0);   // its foot is its middle: lying down it rests on its side
      if (m[1] < low) { m[1] = low; m[8] = Math.abs(m[8]) > 1 ? -m[8] * 0.28 : 0; const e = Math.exp(-2.6 * dt * (m[8] ? 6 : 1)); m[7] *= e; m[9] *= e; for (let k = 10; k < 13; k++) m[k] *= e; }
      const h = dt / 2, x = m[10] * h, y = m[11] * h, z = m[12] * h, [a, b, c1, d] = [m[3], m[4], m[5], m[6]], q = [a + x * d + y * c1 - z * b, b + y * d + z * a - x * c1, c1 + z * d + x * b - y * a, d - x * a - y * b - z * c1], l = Math.hypot(q[0], q[1], q[2], q[3]); for (let k = 0; k < 4; k++) m[3 + k] = q[k] / l; this.dirty = true;
      if (Math.hypot(m[7], m[8], m[9]) < 0.12 && Math.hypot(m[10], m[11], m[12]) < 0.3) this.hit.delete(i);
    }
    if (this.dirty) this.write(); return hits;
  }
  reset() { this.moving.clear(); this.hit.clear(); this.dirty = true; }
}

// ------------------------------------------------------------------ parked cars
/** The bodies in lotcars.bin.gz, in its order. */
const MODELS = ['rav4', 'q5', 'bmw', 'wrx', 'altima', 'mazda3'];
/** What stands there: a body and its size (across, up, along; no car is stretched into another): an SUV, a hatchback, another SUV, four sedans. */
const SORT: [number, number, number, number][] = [[0, 1, 1, 1], [5, 1, 1, 1], [1, 1, 1, 1], [4, 1, 1, 1], [2, 1, 1, 1], [3, 1, 1, 1], [4, 1, 1, 1]];
/** white, black, dark grey, silver, blue, red, light grey, champagne, green, navy, brown, orange, gold, teal: linear, and how metallic */
const INK: [number, number, number, number][] = [[0.68, 0.68, 0.66, 0], [0.012, 0.012, 0.013, 0.3], [0.075, 0.08, 0.086, 0.7], [0.42, 0.43, 0.44, 0.8], [0.03, 0.08, 0.21, 0.6], [0.30, 0.016, 0.014, 0.3], [0.24, 0.25, 0.26, 0.8], [0.36, 0.31, 0.24, 0.6], [0.035, 0.075, 0.05, 0.5], [0.016, 0.026, 0.07, 0.5], [0.09, 0.055, 0.035, 0.5], [0.45, 0.13, 0.02, 0.2], [0.33, 0.24, 0.10, 0.6], [0.02, 0.12, 0.14, 0.5]];
/** half width, front and back end of each, metres (x, -z, +z) */
const SIZE: P3[] = SORT.map(([b, x, , z]) => { const q = ([[0.93, 2.31, 2.31], [0.95, 2.35, 2.35], [0.92, 2.33, 2.28], [0.90, 2.30, 2.25], [0.93, 2.35, 2.45], [0.90, 2.28, 2.15]] as P3[])[b]; return [q[0] * x, q[1] * z, q[2] * z]; });
class Cars {
  readonly root = new THREE.Group(); readonly ids: number[] = []; private near: Near; private Q: Float32Array; private Y: Float32Array; private D: { mesh: THREE.Mesh; g: THREE.InstancedBufferGeometry; buf: THREE.InstancedInterleavedBuffer; n: number; cap: number; from: number[][] }[] = [];
  /** those in the picture, for their shade on the ground */
  shown: Uint32Array; n = 0; /** those that wear the good shells */ private good = new Set<number>(); private reach = by(150, 330); private close = by(20, 42);
  constructor(private I: Items, private city: CityData, small: ArrayBuffer, look: Look) {
    for (let i = 0; i < I.n; i++) if (I.k[i] === T.car) this.ids.push(i); this.Q = new Float32Array(I.n * 4); this.Y = new Float32Array(I.n); for (const i of this.ids) { this.Y[i] = standAt(city, I.x[i], I.z[i], I.c[i]); lie(this.Q, i * 4, I.w[i], onDeck(I.x[i], I.z[i], I.c[i]) ? null : normalAt(city, I.x[i], I.z[i])); }
    this.near = new Near(this.ids, I.x, I.z, by(120, 420)); this.shown = new Uint32Array(512);
    // ---- the file: byte planes, for each car the body further off and the close one, both ready to draw
    const V = new DataView(small), h = V.getUint32(0, true), head: { cars: { name: string; far: number; near: number }[] } = JSON.parse(new TextDecoder().decode(new Uint8Array(small, 4, h))); let o = (4 + h + 3) & ~3;
    const all = head.cars.reduce((n, e) => n + e.far + e.near, 0) * 3, words = new Uint8Array(all * 16), from: number[][][] = [[], []], max = [0, 0]; let w = 0;
    for (const e of head.cars) for (const k of [0, 1]) { const n = (k ? e.near : e.far) * 3, B = new Uint8Array(small, o, n * 16); for (let c = 0; c < 16; c++) for (let i = 0; i < n; i++) words[(w + i) * 16 + c] = B[c * n + i]; from[k][MODELS.indexOf(e.name)] = [w, n]; max[k] = Math.max(max[k], n); w += n; o += n * 16; }
    const verts = new THREE.StorageBufferAttribute(new Uint32Array(words.buffer), 4); this.add(verts, max[0], by(120, 440), from[0], 'parked cars', look); this.add(verts, max[1], by(5, 20), from[1], 'parked cars near', look);
  }
  private add(verts: THREE.StorageBufferAttribute, max: number, cap: number, from: number[][], name: string, look: Look) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Uint8Array(max * 4), 4, true)); const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(cap * 16), 16, 1); buf.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 4; i++) g.setAttribute('i' + i, new THREE.InterleavedBufferAttribute(buf, 4, i * 4)); g.instanceCount = 0;
    const mesh = new THREE.Mesh(g, parkedPaint(verts, verts.count, look)); mesh.frustumCulled = false; mesh.castShadow = mesh.receiveShadow = true; mesh.name = name; mesh.userData.car = true; this.root.add(mesh); this.D.push({ mesh, g, buf, n: 0, cap, from });
  }
  update(s: Sight) {
    const { I, near } = this; near.pick(s, this.reach, () => this.reach, () => 2.6, this.Y, 26); for (const d of this.D) d.n = 0; this.n = 0; const [far, fine] = this.D; let edge = 0, best = 0; PARKED.n = 0;
    // the nearest of all wear the traffic's shells; one that did last time keeps it a little longer
    if (PARKED.max) { const l: number[] = []; for (let j = 0; j < near.n; j++) if (near.d[j] < PARKED.reach + 3) l.push(near.d[j] - (this.good.has(near.out[j]) ? 3 : 0)); l.sort((a, b) => a - b); best = l.length > PARKED.max ? l[PARKED.max] : PARKED.reach; }
    { const l: number[] = []; for (let j = 0; j < near.n; j++) if (near.d[j] < this.close) l.push(near.d[j]); l.sort((a, b) => a - b); edge = l.length ? (l.length > fine.cap ? l[fine.cap] : l[l.length - 1] + 0.01) : 0; }
    for (let j = 0; j < near.n; j++) {
      const i = near.out[j], y = this.Y[i], sort = I.a[i] % SORT.length, [m, sx, sy, sz] = SORT[sort], c = INK[I.b[i] % INK.length], k = 0.93 + ((i * 0.618) % 1) * 0.14, put = (D: typeof far) => {
        if (D.n >= D.cap) return; const A = D.buf.array as Float32Array, a = D.n++ * 16; A[a] = I.x[i]; A[a + 1] = y; A[a + 2] = I.z[i]; A[a + 3] = D.from[m][0]; for (let e = 0; e < 4; e++) A[a + 4 + e] = this.Q[i * 4 + e]; A[a + 8] = c[0] * k; A[a + 9] = c[1] * k; A[a + 10] = c[2] * k; A[a + 11] = c[3]; A[a + 12] = 3 * sx; A[a + 13] = 3 * sy; A[a + 14] = 3 * sz; A[a + 15] = D.from[m][1];
      };
      if (PARKED.n < PARKED.max && near.d[j] - (this.good.has(i) ? 3 : 0) < best) {
        const A = PARKED.a, a = PARKED.n++ * 16; A[a] = I.x[i]; A[a + 1] = y; A[a + 2] = I.z[i]; A[a + 3] = m; for (let e = 0; e < 4; e++) A[a + 4 + e] = this.Q[i * 4 + e]; A[a + 8] = c[0] * k; A[a + 9] = c[1] * k; A[a + 10] = c[2] * k; A[a + 11] = c[3]; A[a + 12] = (sx + sy + sz) / 3; A[a + 13] = i;
      } else put(near.d[j] < edge && fine.n < fine.cap ? fine : far);
      if (near.d[j] < by(75, 130) && this.n < this.shown.length) this.shown[this.n++] = i;
    }
    this.good.clear(); for (let j = 0; j < PARKED.n; j++) this.good.add(PARKED.a[j * 16 + 13]);
    for (const d of this.D) { d.g.instanceCount = d.n; d.mesh.visible = d.n > 0; if (d.n) { d.buf.clearUpdateRanges(); d.buf.addUpdateRange(0, d.n * 16); d.buf.needsUpdate = true; } }
  }
  /** The four corners of car i as x, z pairs. */
  ring(i: number): number[] { const I = this.I, [w, a, b] = SIZE[I.a[i] % SORT.length], c = Math.cos(I.w[i]), s = Math.sin(I.w[i]), W = w - 0.04, o: number[] = []; for (const [x, z] of [[-W, -a + 0.1], [W, -a + 0.1], [W, b - 0.1], [-W, b - 0.1]]) o.push(I.x[i] + x * c - z * s, I.z[i] + x * s + z * c); return o; }
}
/** The look of a car that stands: paint under lacquer as one glossy coat, dark glass, no lamps, nothing that moves. Its vertices are four words each, laid out as in src/vehicle/carsView.ts. */
/** The photographs: colour (none where paint is), [paint and its shade, metal, rough], and two of the three parts of each direction. */
interface Look { colour: THREE.Texture; mask: THREE.Texture; dirs: THREE.Texture }
async function lookOf(small: ArrayBuffer): Promise<Look> {
  const V = new DataView(small), h = V.getUint32(0, true), { size: [w, H] }: { size: number[] } = JSON.parse(new TextDecoder().decode(new Uint8Array(small, 4, h))), n = w * H, B = new Uint8Array(small, small.byteLength - 2 * n), D = new Uint8Array(2 * n);
  for (let c = 0; c < 2; c++) for (let y = 0; y < H; y++) for (let x = 0; x < w; x++) { const i = 2 * (y * w + x) + c, l = x ? D[i - 2] : 0, u = y ? D[i - 2 * w] : 0, d = x && y ? D[i - 2 * w - 2] : 0, g = l + u - d; D[i] = B[c * n + y * w + x] + Math.max(Math.min(l, u), Math.min(Math.max(l, u), g)); }
  const dirs = new THREE.DataTexture(D, w, H, THREE.RGFormat, THREE.UnsignedByteType); dirs.minFilter = THREE.LinearMipmapLinearFilter; dirs.magFilter = THREE.LinearFilter; dirs.generateMipmaps = true; dirs.anisotropy = by(2, 8); dirs.needsUpdate = true;
  const f = ((import.meta as any).env?.DEV ? '/public' : '') + '/city/lotcars' + by('.lite', ''), [colour, mask] = await Promise.all([image(f + '.webp', true, false), image(f + '.mask.webp', false, false)]); return { colour, mask, dirs: once(dirs) };
}
function parkedPaint(verts: THREE.StorageBufferAttribute, count: number, look: Look): THREE.Material {
  const m = new THREE.MeshStandardNodeMaterial(); m.name = 'car_parked'; m.shadowSide = THREE.DoubleSide; const A: any = at('i0', 'vec4'), Q: any = at('i1', 'vec4'), P: any = at('i2', 'vec4'), X: any = at('i3', 'vec4');
  const w: any = (storage as any)(verts, 'uvec4', count).toReadOnly().element((vertexIndex as any).add(A.w.toUint())).toVar(), s16 = (v: any): any => f(v.shiftLeft(16).toInt().shiftRight(16)).div(32767), h16 = (v: any): any => f(v.toInt().shiftRight(16)).div(32767), s8 = (v: any): any => f(v.toInt().shiftRight(24)).div(127), T: any = texture;
  const lp: any = v3(s16(w.x), h16(w.x), s16(w.y)).mul(X.xyz), on: any = sel((vertexIndex as any).toFloat().lessThan(X.w), f(1), f(0)), way: any = w.y.shiftRight(16).bitAnd(15);
  m.positionNode = rotQ(Q, lp).mul(on).add(A.xyz); const uv: any = varying(v2(f(w.z.bitAnd(65535)).div(65535), f(w.z.shiftRight(16)).div(65535)), 'kU'), own: any = varying(v4(s8(w.w.shiftLeft(24)), s8(w.w.shiftLeft(16)), s8(w.w.shiftLeft(8)), f(w.y.shiftRight(24)).div(255)), 'kO'), from: any = flat(f(way), 'kW'), right: any = floor(from.div(8)), view: any = from.sub(right.mul(8)), turn: any = flat(Q, 'kQ');
  // the photographed direction: what the picture does not hold points at whoever took it (0 from the left, the right side wears that mirrored; 1 above, 2 front, 3 behind; 4 none, the body's own)
  const V: any = varying(v4(lp, fract(A.x.mul(0.37))), 'kV'), ao: any = own.w, ink: any = flat(P, 'kP'), is = (k: number): any => abs(view.sub(k)).lessThan(0.5);
  const d: any = T(look.dirs, uv).xy.mul(2).sub(1).toVar(), c: any = max(f(1).sub(dot(d, d)), 0.0004).sqrt(), side: any = right.mul(2).sub(1), n: any = sel(is(0), v3(c.mul(side), d.y, d.x), sel(is(1), v3(d.x, c, d.y), sel(is(2), v3(d.x, d.y, c.negate()), sel(is(3), v3(d.x, d.y, c), own.xyz))));
  const nView: any = normalize(transformNormalToView(normalize(rotQ(turn, n)))).toVar(); m.normalNode = nView;
  const base: any = T(look.colour, uv).xyz, mk: any = T(look.mask, uv).xyz.toVar(), pt: any = clamp(mk.x.div(0.35), 0, 1), nv: any = clamp(dot(nView, positionViewDirection), 0, 1), dust: any = noise2(V.xz.mul(3).add(V.w.mul(50))).mul(0.5).add(smoothstep(0.9, 0.2, V.y).mul(0.5)).mul(0.35).toVar(), dry: any = f(1).sub(U.wet as any);
  const flop: any = mix(f(1), mix(f(0.45), f(1.25), nv.pow(1.5)), ink.w);
  m.colorNode = Fn(() => mix(base.add(ink.xyz.mul(flop).mul(mk.x)), v3(0.17, 0.15, 0.125), dust.mul(0.22).mul(dry)))();
  m.roughnessNode = mix(mk.z, mix(f(0.13), f(0.22), ink.w), pt).add(dust.mul(mix(f(0.12), f(0.3), pt)).mul(dry)); m.metalnessNode = mix(mk.y, ink.w.mul(0.45), pt);
  // what a panel mirrors when it looks down is the dark tar beside the car, not the sky
  const down: any = max(reflectVector.y.negate(), 0.02), run: any = max(V.y, 0.05).div(down).mul(length(reflectVector.xz)), under: any = mix(f(1), mix(f(0.25), f(1), smoothstep(0.05, 1.5, run)), smoothstep(0, 0.25, reflectVector.y.negate())); m.aoNode = ao.mul(mix(f(1), under, 0.8));
  return m;
}

// ------------------------------------------------------------------ what only darkens the ground: one draw that multiplies
class Marks {
  readonly mesh: THREE.Mesh; private near: Near; private Y: Float32Array; private buf: THREE.InstancedInterleavedBuffer; private g: THREE.InstancedBufferGeometry; private cap = by(170, 520); private x: Float32Array; private z: Float32Array; private D: Float32Array;
  constructor(private I: Items, private city: CityData, private cars: Cars) {
    // the oil of a row of bays in pieces of four, so that each lies on its bit of ground: x z angle | half length, half depth, kind, seed
    const L: number[] = []; for (let i = 0; i < I.n; i++) {
      const c = Math.cos(I.w[i]), s = Math.sin(I.w[i]); if (I.k[i] === T.seal) L.push(I.x[i], I.z[i], I.w[i], I.a[i] / 200, 0.6, 2, I.c[i]);
      else if (I.k[i] === T.row) { const per = I.b[i] / 100, dep = I.c[i] / 10; for (let k = 0; k < I.a[i]; k += 4) { const n = Math.min(4, I.a[i] - k), a = (k + n / 2) * per, b = dep / 2; L.push(I.x[i] + a * c - b * s, I.z[i] + a * s + b * c, I.w[i], (n * per) / 2, b, 1, per * 1000 + (k + i * 7) % 997 / 1000); } }
    }
    const D = (this.D = Float32Array.from(L)), n = D.length / 7; this.x = new Float32Array(n); this.z = new Float32Array(n); this.Y = new Float32Array(n); for (let i = 0; i < n; i++) { this.x[i] = D[i * 7]; this.z[i] = D[i * 7 + 1]; this.Y[i] = city.height(this.x[i], this.z[i]); }
    this.near = new Near([...Array(n).keys()], this.x, this.z, by(70, 260));
    const g = (this.g = new THREE.InstancedBufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1], 3)); g.setIndex([0, 2, 1, 0, 3, 2]); this.buf = new THREE.InstancedInterleavedBuffer(new Float32Array(this.cap * 12), 12, 1); this.buf.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 3; i++) g.setAttribute('i' + i, new THREE.InterleavedBufferAttribute(this.buf, 4, i * 4)); g.instanceCount = 0;
    const m = new THREE.MeshBasicNodeMaterial(); m.transparent = true; m.depthWrite = false; m.fog = false; m.side = THREE.DoubleSide; m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -4; m.blending = THREE.CustomBlending; m.blendSrc = THREE.ZeroFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
    const A: any = at('i0', 'vec4'), Q: any = at('i1', 'vec4'), S: any = at('i2', 'vec4'), p: any = positionLocal, hp: any = v2(p.x.mul(S.x), p.z.mul(S.y)), P: any = varying(hp, 'mP'), H: any = flat(S, 'mS'), kind: any = flat(A.w, 'mK');
    m.positionNode = Fn(() => { const w: any = A.xyz.add(rotQ(Q, v3(hp.x, 0, hp.y))).toVar(), to: any = cameraPosition.sub(w).toVar(), d: any = length(to).toVar(); return w.add(to.div(max(d, 0.01)).mul(min(d.mul(0.002).add(0.02), d.mul(0.3)))); })();
    m.colorNode = Fn(() => {
      const a: any = f(0).toVar(), far: any = length(positionWorld.sub(cameraPosition)).toVar();
      If(kind.lessThan(0.5), () => { const dd: any = abs(P).sub(H.xy.sub(v2(0.98, 1.0))), sd: any = length(max(dd, 0)).add(min(max(dd.x, dd.y), 0)); a.assign(smoothstep(0.72, -0.35, sd).pow(1.5).mul(0.88)); })          // under a car
        .ElseIf(kind.lessThan(1.5), () => {                                       // a row of bays: drips where the engines stand, the tar polished by tyres
          const per: any = floor(H.z).div(1000), u: any = P.x.add(H.x).div(per).toVar(), c: any = hash22(v2(floor(u).add(fract(H.z).mul(997)), H.w)).toVar(), q: any = v2(fract(u).sub(0.5).mul(per), P.y).toVar(), n: any = noise2(P.mul(5).add(H.w)).toVar(), side: any = sel(c.x.greaterThan(0.75), f(-1), f(1));
          const drip = (o: any, r: any): any => smoothstep(1, 0.35, length(q.sub(o).div(r)).add(n.sub(0.5).mul(0.9)));
          a.assign(max(drip(v2(c.y.sub(0.5).mul(0.5), H.y.mul(0.42).mul(side)), v2(0.38, 0.52).mul(c.x.mul(0.6).add(0.55))), drip(v2(c.x.sub(0.5).mul(0.7), H.y.mul(0.05)), v2(0.16, 0.2))).mul(c.y.mul(0.5).add(0.18)));
          a.assign(max(a, smoothstep(0.24, 0.08, abs(abs(q.x).sub(0.76))).mul(smoothstep(0.35, 0.7, noise2(P.mul(1.1).add(H.w)))).mul(0.16))); const e: any = smoothstep(1, 0.86, abs(P.y).div(H.y)); a.mulAssign(e).mulAssign(smoothstep(62, 40, far)); })
        .Else(() => {                                                              // tar poured into a crack: it wanders and forks
          const x: any = P.x.add(H.w.mul(3)).toVar(), way: any = noise2(v2(x.mul(0.45), H.w)).sub(0.5).mul(0.7).add(noise2(v2(x.mul(2.1), H.w)).sub(0.5).mul(0.22)).toVar(), way2: any = noise2(v2(x.mul(0.8), H.w.add(9))).sub(0.5).mul(0.9).toVar(), w: any = noise2(v2(x.mul(3), 5)).mul(0.03).add(0.03).toVar(), px: any = far.mul(0.0022).toVar();
          const ln = (d: any): any => clamp(w.sub(abs(d)).div(px).add(0.5), 0, 1).mul(min(w.mul(2).div(px), 1)); a.assign(max(ln(P.y.sub(way)), ln(P.y.sub(way2)).mul(smoothstep(0.5, 0.6, noise2(v2(x.mul(0.3), 3))))).mul(smoothstep(1, 0.93, abs(P.x).div(H.x))).mul(0.72).mul(smoothstep(70, 45, far))); });
      return v4(0, 0, 0, a);
    })();
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = -1; this.mesh.name = 'lot marks'; void hash2;
  }
  update(s: Sight) {
    const A = this.buf.array as Float32Array, I = this.I, D = this.D; let n = 0; const put = (x: number, y: number, z: number, w: number, kind: number, a: number, b: number, c: number, d: number) => { if (n >= this.cap) return; const o = n++ * 12; A[o] = x; A[o + 1] = y; A[o + 2] = z; A[o + 3] = kind; lie(A, o + 4, w, normalAt(this.city, x, z)); A[o + 8] = a; A[o + 9] = b; A[o + 10] = c; A[o + 11] = d; };
    const C_ = this.cars; for (let j = 0; j < C_.n; j++) { const i = C_.shown[j], [w, a, b] = SIZE[I.a[i] % SORT.length], m = (b - a) / 2; put(I.x[i] - m * Math.sin(I.w[i]), standAt(this.city, I.x[i], I.z[i], I.c[i]), I.z[i] + m * Math.cos(I.w[i]), I.w[i], 0, w + 0.7, (a + b) / 2 + 0.7, 0, 0); }
    this.near.pick(s, by(62, 90), () => by(62, 90), () => 6, this.Y, 14); for (let j = 0; j < this.near.n; j++) { const i = this.near.out[j], o = i * 7; put(D[o], this.Y[i], D[o + 1], D[o + 2], D[o + 5], D[o + 3], D[o + 4], D[o + 6], (i % 61) + 1); }
    this.g.instanceCount = n; this.mesh.visible = n > 0; if (n) { this.buf.clearUpdateRanges(); this.buf.addUpdateRange(0, n * 12); this.buf.needsUpdate = true; }
  }
}

// ------------------------------------------------------------------ all of it
export class Lots {
  readonly root = new THREE.Group(); /** rows for the dressing's plants and for the trees */ readonly greens: Row[] = []; readonly trees: number[][] = []; readonly paint: PaintSoup;
  private kit: Kit; private cars: Cars; private marks: Marks;
  private constructor(tiles: Tiles, I: Items, small: ArrayBuffer, q: CityData, look: Look) {
    this.root.name = 'lots'; this.paint = paint(I, q); this.kit = new Kit(tiles, I, q); this.cars = new Cars(I, q, small, look); this.marks = new Marks(I, q, this.cars); this.root.add(this.kit.root, this.cars.root, this.marks.mesh);
    let r = 7; const R = () => (r = (r * 16807) % 2147483647) / 2147483647, s: number[] = [];
    for (let i = 0; i < I.n; i++) {
      if (I.k[i] === T.tree) { const h = I.b[i] / 100; this.trees.push([I.x[i], q.height(I.x[i], I.z[i]) + 0.12, I.z[i], I.a[i], h, h * (I.a[i] === 1 ? 0.2 : 0.3), I.c[i] / 255, I.w[i]]); }
      if (I.k[i] !== T.island) continue; const hx = I.a[i] / 100 - 0.45, hz = I.b[i] / 100 - 0.45, c = Math.cos(I.w[i]), d = Math.sin(I.w[i]), kind = I.c[i], n = Math.round(Math.max(1.4, hx * hz * 4 * (kind === 2 ? 0.45 : 0.95))), look = R();
      for (let k = 0; k < n; k++) { const a = (R() * 2 - 1) * hx, b = (((k + R()) / n) * 2 - 1) * hz; if (a * a + b * b < 0.16) continue; const t = R(), pick = look < 0.35 ? 2 : look < 0.8 ? (t < 0.7 ? 0 : 2) : t < 0.45 ? 0 : t < 0.6 ? 1 : 2; s.push(Math.round((I.x[i] + a * c - b * d) * 10), Math.round((I.z[i] + a * d + b * c) * 10), Math.round((pick === 2 ? 0.75 : 0.7 + R() * 0.55) * 10), pick); }
    }
    this.greens.push({ kind: 'greens', p: [[0, 0]], s });
    q.addSolids(this.solids(I));
  }
  /** What a car stops at. Asked for once, before anything drives; light things are not in it. */
  private solids(I: Items) {
    const rings: number[][] = [], posts: number[] = [], bumps: number[] = []; for (const i of this.cars.ids) if (!onDeck(I.x[i], I.z[i], I.c[i])) rings.push(this.cars.ring(i));   // what stands on the deck stops nobody below it
    for (const i of this.kit.ids) {
      const k = I.k[i], K_ = KINDS[k], x = I.x[i], z = I.z[i], c = Math.cos(I.w[i]), s = Math.sin(I.w[i]), box = (cx: number, cz: number, a: number, b: number) => rings.push([[-a, -b], [a, -b], [a, b], [-a, b]].flatMap(([u, v]) => [x + (cx + u) * c - (cz + v) * s, z + (cx + u) * s + (cz + v) * c]));
      if (K_.post) posts.push(x, z, K_.post); if (K_.box) box(0, 0, K_.box[0], K_.box[1]); if (k === T.corral) { const a = I.a[i] / 100, b = I.b[i] / 100; box(-a, 0, 0.05, b); box(a, 0, 0.05, b); box(0, b, a, 0.05); } if (k === T.island) bumps.push(x, z, c, s, I.a[i] / 100, I.b[i] / 100, 0.15, 0.25, 0.25);
    }
    return { rings, posts, bumps };
  }
  static async load(tiles: Tiles, q: CityData): Promise<Lots | null> {
    try { const [a, b] = await Promise.all([fetchBin('/city/lots.bin.gz'), fetchBin('/city/lotcars.bin.gz')]), l = new Lots(tiles, read(a), b, q, await lookOf(b)); return l; } catch (e) { console.warn('lots', e); return null; }
  }
  /** The ground's painter has its picture: the marks become a second mesh of it. */
  ground(geometry: (s: PaintSoup) => THREE.BufferGeometry, material: THREE.Material): Chunks { const p = this.paint, g = geometry(p), c = new Chunks(g, p.index, p.chunks, by(130, 280), 0, 0, [by(2, 4), 0]); this.root.add(c.mesh(material, 'lot paint')); return c; }
  update(s: Sight) { this.kit.update(s); this.cars.update(s); this.marks.update(s); }
  step(dt: number, car: V3): number { return this.kit.step(dt, car); }
  reset() { this.kit.reset(); }
}
