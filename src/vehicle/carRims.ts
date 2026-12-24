// Other wheels for a car: a rim from tools/vehicle/rims (the user's own wheel generator) seated in the car's own tyre, with a plain disc
// behind it (its colours are its own: it reads the blank corner of the car's texture sheet). A wheel mesh is the left one's: outboard -x, the axle at 0.
import type { Mesh } from './carData';
import { K, asset, rimFile } from './carData';
import { LITE } from '../core/quality';

type C3 = [number, number, number];
/** colour, metalness, roughness (linear) */ type Coat = [C3, number, number];
const ALU: Coat = [[0.72, 0.725, 0.73], 1, 0.12], DARK: Coat = [[0.02, 0.0205, 0.021], 0.3, 0.4], STEEL: Coat = [[0.42, 0.42, 0.43], 0.95, 0.3];
/** What a finish paints: the spokes, a machined face, second and third layer, barrel, lip, cap, nuts (the groups of rims/build.mjs). */
const GOLD: Coat = [[0.52, 0.34, 0.11], 0.9, 0.3], WHITE: Coat = [[0.66, 0.665, 0.67], 0, 0.3];
const GUN: Coat = [[0.09, 0.093, 0.1], 0.9, 0.3], SILVER: Coat = [[0.6, 0.605, 0.615], 0.9, 0.26], BLACK: Coat = [[0.012, 0.012, 0.013], 0.2, 0.28], BRONZE: Coat = [[0.24, 0.13, 0.055], 0.9, 0.34], RED: Coat = [[0.42, 0.012, 0.014], 0.1, 0.3];
/** The garage's finishes: one colour with a cut lip where that is how such wheels are made. */
const one = (c: Coat, lip: Coat = c): Coat[] => [c, c, c, c, lip === c ? c : ALU, lip, c === BLACK ? BLACK : DARK, STEEL];
const COATS: Record<string, Coat[]> = { black: one(BLACK), gunmetal: one(GUN), silver: one(SILVER, ALU), bronze: one(BRONZE), gold: one(GOLD, ALU), white: one(WHITE), red: one(RED), cut: [BLACK, ALU, BLACK, BLACK, BLACK, ALU, DARK, STEEL],
  // the rivals' only
  chrome: one([[0.8, 0.805, 0.81], 0.72, 0.2]), champagne: one([[0.5, 0.43, 0.33], 0.9, 0.3], ALU), copper: one([[0.46, 0.2, 0.1], 0.95, 0.26], ALU), blue: [[[0.012, 0.05, 0.2], 0.7, 0.25], ALU, BLACK, BLACK, BLACK, BLACK, DARK, STEEL], purple: one([[0.12, 0.03, 0.2], 0.8, 0.25], ALU) };
export const RIMS: Record<string, { back: number; coats: Coat[] }> = {
  mesh: { back: 0.55, coats: [GOLD, ALU, GOLD, GOLD, ALU, ALU, GOLD, STEEL] },
  star: { back: 0.525, coats: [WHITE, WHITE, WHITE, WHITE, ALU, ALU, DARK, STEEL] },
};
/** The rivals' own. */
export const RIM_OF: Record<string, string> = { boss5: 'star', boss6: 'mesh' };
export interface Rim { back: number; coats: Coat[]; mesh: Mesh; /** metres (flange radii) a step */ q: number; id: string }
let index: Promise<any> | null = null; const far = new Map<string, Promise<Rim>>();
export const rimUrl = (want: string) => asset(`rims/${want.split('.')[0]}.${LITE ? 0 : 'h'}.binz`);
/** id: a design, or "design.finish" as the garage writes it */
export async function loadRim(want: string, near: boolean): Promise<Rim> {
  const [id, finish] = want.split('.');
  const J = await (index ??= fetch(asset('rims/rims.json')).then((r) => r.json()));
  const back = RIMS[id]?.back ?? J.rims[id].back, coats = COATS[finish] ?? RIMS[id]?.coats ?? COATS.silver;
  if (near) { const p = LITE ? J.rims[id].lod0 : J.rims[id].whole; return { mesh: (await rimFile(`${id}.${LITE ? 0 : 'h'}.binz`, p)).rim, q: p.q, id, back, coats }; }
  let f = far.get(id); if (!f) far.set(id, (f = rimFile('far.binz', J.far).then((m) => ({ mesh: m[id], q: J.far.q, id, back, coats })))); return f;
}
const enc = (v: number) => Math.round(255 * Math.min(1, Math.max(0, v)) ** (1 / 2.2));
/** The wheel (its tyre's shape kept) with the rim in it, q metres a unit; and how far inboard the brake has to move. */
/** plain: the tyre's picture is a photograph of the whole old wheel, so bare rubber instead */
export function withRim(w: Mesh, q: number, rim: Rim, plain = false): { wheel: Mesh; brake: number } {
  const n = w.pos.length / 3, u = q / 32767, tyre = (i: number) => w.par[4 * i + 2] === K.tyre, rad = (i: number) => Math.hypot(w.pos[3 * i + 1], w.pos[3 * i + 2]) * u; let x0 = 9, x1 = -9, R = 0, rd = 0, xd = 9;
  for (let i = 0; i < n; i++) { const x = w.pos[3 * i] * u; if (tyre(i)) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); R = Math.max(R, rad(i)); } else if (w.par[4 * i + 2] === K.disc) { rd = Math.max(rd, rad(i)); xd = Math.min(xd, x); } }
  const mid = (x0 + x1) / 2; let bead = R; for (let i = 0; i < n; i++) if (tyre(i) && w.pos[3 * i] * u < mid) bead = Math.min(bead, rad(i)); bead = Math.max(bead, R * 0.68); let xb = 9; for (let i = 0; i < n; i++) if (tyre(i) && w.pos[3 * i] * u < mid && rad(i) < bead + 0.012) xb = Math.min(xb, w.pos[3 * i] * u); if (xb > 8) xb = x0 + 0.02;
  const S = bead + 0.004, at = xb - 0.003, { coats, back } = rim, pos: number[] = [], nrm: number[] = [], uv: number[] = [], col: number[] = [], par: number[] = [], idx: number[] = []; let c = 0;
  const put = (x: number, y: number, z: number, a: ArrayLike<number>, b: Coat, ao: number, kind: number) => { pos.push(x / u, y / u, z / u); nrm.push(a[0], a[1], a[2]); uv.push(128, 128); col.push(enc(b[0][0]), enc(b[0][1]), enc(b[0][2]), ao); par.push(b[1] * 255, b[2] * 255, kind, 0); return c++; };
  const re = new Map<number, number>(); for (let t = 0; t < w.idx.length; t += 3) { const v = [w.idx[t], w.idx[t + 1], w.idx[t + 2]]; if (!v.every(tyre)) continue; for (const i of v) { let j = re.get(i); if (j === undefined) { j = c++; re.set(i, j); for (let k = 0; k < 3; k++) { pos.push(w.pos[3 * i + k]); nrm.push(w.nrm[3 * i + k]); } uv.push(plain ? 128 : w.uv[2 * i], plain ? 128 : w.uv[2 * i + 1]); for (let k = 0; k < 4; k++) { col.push(plain && k < 3 ? 31 : w.col[4 * i + k]); par.push(w.par[4 * i + k]); } } idx.push(j); } }
  const g = rim.mesh, k = (rim.q / 32767) * S, b0 = c; for (let i = 0; i < g.pos.length / 3; i++) put(at + g.pos[3 * i] * k, g.pos[3 * i + 1] * k, g.pos[3 * i + 2] * k, g.nrm.subarray(3 * i, 3 * i + 3), coats[g.uv[2 * i]] ?? coats[0], g.col[4 * i + 3], K.rim); for (const i of g.idx) idx.push(b0 + i);
  // the disc, behind the spokes, and its hat
  rd = Math.min(rd || S * 0.8, S * 0.84); const xs = at + back * S + 0.012, brake = xd < 8 ? Math.max(0, xs - xd) : 0, x = Math.max(xs, xd < 8 ? xd : xs), seg = g.idx.length > 9000 ? 64 : 24, ring = (r: number, xx: number, coat: Coat, ao: number, N: C3) => Array.from({ length: seg + 1 }, (_, i) => { const a = (i / seg) * 2 * Math.PI, s = Math.sin(a), co = Math.cos(a); return put(xx, s * r, co * r, [N[0] * 2047, N[1] * s * 2047, N[1] * co * 2047], coat, ao, K.disc); });
  const band = (A: number[], B: number[]) => { for (let i = 0; i < seg; i++) idx.push(A[i], B[i + 1], B[i], A[i], A[i + 1], B[i + 1]); };
  band(ring(rd, x, STEEL, 110, [-1, 0, 0]), ring(rd * 0.6, x, STEEL, 90, [-1, 0, 0])); band(ring(rd * 0.6, x - 0.002, DARK, 90, [-1, 0, 0]), ring(0.02, x - 0.002, DARK, 60, [-1, 0, 0]));
  return { wheel: { pos: Int16Array.from(pos, (v) => Math.max(-32767, Math.min(32767, Math.round(v)))), nrm: Int16Array.from(nrm), uv: Uint16Array.from(uv), col: Uint8Array.from(col), par: Uint8Array.from(par), idx: Uint32Array.from(idx) }, brake };
}
export const inboard = (m: Mesh | undefined, by: number, q: number): Mesh | undefined => { if (!m || !by) return m; const pos = m.pos.slice(); for (let i = 0; i < pos.length; i += 3) pos[i] = Math.min(32767, pos[i] + (by / q) * 32767); return { ...m, pos }; };
