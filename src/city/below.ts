// Ground finer than the 2 m field, and ground under the ground.
//   Steps  (public/city/steps.json, steps.bin.gz; tools/city/steps.py): tiles of 16 m with heights every half metre where the lidar has walls, sunken
//          courts, ramps to docks: they stand in for the field. The walls themselves are models (tools/landmarks/defs/ground_walls.py); their lines stop cars.
//   Ways   (public/city/below.json; tools/city/below/*.json): ways down under a street. 'open' is the hole in the street, 'floor' what one drives on
//          below, level across its line; what stands at the street stops nobody down there and the other way round.
// Only numbers here, no three.js: the game's tests run it in node.
import type { CityData } from './cityQuery.ts';

export type Pt = [number, number];
export interface StepWall { p: Pt[]; hi: number[]; lo: number[]; w?: number; solid?: boolean }
export interface StepsJson { cell: number; tiles: Pt[]; walls: StepWall[] }
export interface Way { name: string; open: Pt[]; floor: { poly: Pt[]; line: [number, number, number][] }[]; walls: Pt[][]; roof: { poly: Pt[]; y: number }[] }
export const TILE = 16, NODES = 33;

export const inside = (P: ArrayLike<ArrayLike<number>>, x: number, z: number): boolean => { let on = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if (a[1] > z !== b[1] > z && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) on = !on; } return on; };
const box = (P: Pt[], m = 0): [number, number, number, number] => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const [x, z] of P) { a = Math.min(a, x); b = Math.min(b, z); c = Math.max(c, x); d = Math.max(d, z); } return [a - m, b - m, c + m, d + m]; };
const within = (b: number[], x: number, z: number) => x >= b[0] && x <= b[2] && z >= b[1] && z <= b[3];

/** The ways down, ready to be asked. */
export class Below {
  readonly ways: (Way & { box: number[]; hole: number[] })[];
  constructor(ways: Way[]) { this.ways = ways.map((w) => ({ ...w, hole: box(w.open), box: box([...w.open, ...w.floor.flatMap((f) => f.poly)]) })); }
  /** No street here: one looks down into a way. */
  open(x: number, z: number): boolean { for (const w of this.ways) if (within(w.hole, x, z) && inside(w.open, x, z)) return true; return false; }
  /** Height of the floor below, NaN where there is none. */
  floor(x: number, z: number): number {
    for (const w of this.ways) if (within(w.box, x, z)) for (const f of w.floor) if (inside(f.poly, x, z)) {
      const L = f.line; let best = 1e18, y = L[0][2];
      for (let i = 1; i < L.length; i++) { const a = L[i - 1], b = L[i], dx = b[0] - a[0], dz = b[1] - a[1]; let t = ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1); t = t < 0 ? 0 : t > 1 ? 1 : t; const d = (x - a[0] - dx * t) ** 2 + (z - a[1] - dz * t) ** 2; if (d < best) { best = d; y = a[2] + (b[2] - a[2]) * t; } }
      return y;
    }
    return NaN;
  }
  /** Underside of what covers a place below, 1e9 under the open sky. */
  ceiling(x: number, z: number): number { for (const w of this.ways) if (within(w.box, x, z)) for (const r of w.roof) if (inside(r.poly, x, z)) return r.y; return 1e9; }
  /** What the light has to know (render/lighting.ts): the covered part of every way (x0, z0, x1, z1), its height, and the place where daylight comes in. */
  covers(): { box: number[]; y: number; door: Pt }[] {
    return this.ways.filter((w) => w.roof.length).map((w) => {
      let door: Pt = [w.roof[0].poly[0][0], w.roof[0].poly[0][1]], seen = false;
      for (const f of w.floor) for (let i = 1; i < f.line.length && !seen; i++) { const a = f.line[i - 1], b = f.line[i], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.5) || 1; for (let k = 1; k <= n && !seen; k++) { const at = (t: number): Pt => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], p = at((k - 1) / n), q = at(k / n); if (inside(w.open, p[0], p[1]) !== inside(w.open, q[0], q[1])) { const c = inside(w.open, p[0], p[1]) ? q : p; if (w.roof.some((r) => inside(r.poly, c[0], c[1]))) { door = c; seen = true; } } } }
      return { box: box(w.roof.flatMap((r) => r.poly)), y: Math.max(...w.roof.map((r) => r.y)), door };
    });
  }
  /** The walls below as thin closed rings (flat x, z pairs). */
  rings(): number[][] { return this.ways.flatMap((w) => w.walls.flatMap((l) => lineRings(l, 0.1))); }
}
/** A line as one thin box a piece, a little longer than the piece so that corners hold. */
export function lineRings(l: Pt[], half: number): number[][] {
  const o: number[][] = []; for (let i = 1; i < l.length; i++) { const [ax, az] = l[i - 1], [bx, bz] = l[i], L = Math.hypot(bx - ax, bz - az); if (L < 0.02) continue; const tx = ((bx - ax) / L) * half, tz = ((bz - az) / L) * half; o.push([ax - tx + tz, az - tz - tx, bx + tx + tz, bz + tz - tx, bx + tx - tz, bz + tz + tx, ax - tx - tz, az - tz + tx]); } return o;
}

/** The ground's triangles where the ground is finer than they are: split until they lie on it. Whether an edge is split hangs on that edge alone, so
 *  neighbours always agree and no cracks open. Triangles over a way's hole are left out. All arrays are replaced; chunks: x, z, start, count. */
export interface Sheet { pos: Float32Array; uv: Float32Array; nor: Int8Array; mat: Uint8Array; u: Int16Array; index: Uint32Array; chunks: [number, number, number, number][] }
/** least: the shortest edge that is split, dm. rough(vertex): of the floor that is only seen from afar: pieces of 3 m do, laid under the lowest ground about. */
export function refine(city: CityData, S: Sheet, least = 5, rough: (i: number) => boolean = () => false): Sheet {
  if (!city.finer) return S; const MOST = 5e5, n0 = S.pos.length / 3, A = new Float32Array((n0 + MOST + 8) * 3), E = new Int32Array((MOST + 8) * 2), X = (i: number) => A[i * 3], Y = (i: number) => A[i * 3 + 1], Z = (i: number) => A[i * 3 + 2]; let ne = 0; A.set(S.pos);
  // the middle of an edge, made once for both its sides: a table of the edges split so far
  const SLOTS = 1 << 20, slots = new Int32Array(SLOTS), mid = (a: number, b: number): number => {
    if (a > b) { const t = a; a = b; b = t; } let h = (Math.imul(a, 0x9e3779b1) ^ Math.imul(b, 0x85ebca6b)) >>> 12; for (let k; (k = slots[h]); h = (h + 1) & (SLOTS - 1)) if (E[k * 2 - 2] === a && E[k * 2 - 1] === b) return n0 + k - 1;
    const xa = X(a), za = Z(a), xb = X(b), zb = Z(b), x = (xa + xb) / 2, z = (za + zb) / 2, i = n0 + ne; E[ne * 2] = a; E[ne * 2 + 1] = b; slots[h] = ++ne; A[i * 3] = x; A[i * 3 + 1] = city.base(x, z) + (Y(a) - city.base(xa, za) + Y(b) - city.base(xb, zb)) / 2; A[i * 3 + 2] = z; return i;
  };
  // how long an edge may be at a place (city.sizes(): short at breaks, growing slowly away from them): whichever way it runs, so the pieces keep a good shape,
  // and a pit in the middle of a big triangle makes itself felt at its edges
  const B = city.sizes(), F = B.f, size = (x: number, z: number): number => { const i = (x - B.x0) | 0, j = (z - B.z0) | 0; return i >= 0 && j >= 0 && i < B.w && j < B.h ? F[j * B.w + i] || 1e4 : 1e4; };   // in dm
  let LEAST = least; const whole = new Set<number>(), wants = (a: number, b: number): boolean => {
    if (a > b) { const t = a; a = b; b = t; } const x = X(a), z = Z(a), dx = X(b) - x, dz = Z(b) - z, L = Math.hypot(dx, dz) * 10; if (L <= LEAST || ne > MOST || (whole.size && whole.has(a * 67108864 + b))) return false;
    const n = Math.max(2, Math.ceil(L / 8)); for (let i = 0; i <= n; i++) if (size(x + (dx * i) / n, z + (dz * i) / n) < L) return true; return false;
  };
  const out: number[] = [], chunks: Sheet['chunks'] = [], st: number[] = [];
  for (const [cx, cz, start, count] of S.chunks) {
    const s0 = out.length;
    for (let i = start; i < start + count; i += 3) {
      const a0 = S.index[i], b0 = S.index[i + 1], c0 = S.index[i + 2], x0 = Math.min(X(a0), X(b0), X(c0)), z0 = Math.min(Z(a0), Z(b0), Z(c0)), x1 = Math.max(X(a0), X(b0), X(c0)), z1 = Math.max(Z(a0), Z(b0), Z(c0)), m = TILE + 1;
      if (!city.finerNear(x0 - m, z0 - m, x1 + m, z1 + m)) { out.push(a0, b0, c0); continue; }
      LEAST = rough(a0) ? 30 : least; st.push(a0, b0, c0);
      while (st.length) {
        const c = st.pop()!, b = st.pop()!, a = st.pop()!, p = wants(a, b), q = wants(b, c), r = wants(c, a);
        if (!p && !q && !r) { out.push(a, b, c); continue; }
        // the longest edge that has to be split, one at a time: a thin sliver goes into as many pieces as it is long, not into the square of that. In one without
        // any width the new edge between its halves (nobody else's) stays whole, or splitting would go round in circles
        const l = (i: number, j: number) => (X(i) - X(j)) ** 2 + (Z(i) - Z(j)) ** 2, lp = p ? l(a, b) : 0, lq = q ? l(b, c) : 0, lr = r ? l(c, a) : 0, flat = Math.abs((X(b) - X(a)) * (Z(c) - Z(a)) - (X(c) - X(a)) * (Z(b) - Z(a))) < 0.02 * Math.sqrt(Math.max(l(a, b), l(b, c), l(c, a)));
        const cut = (i: number, j: number, o: number) => { const k = mid(i, j); if (flat) whole.add(Math.min(k, o) * 67108864 + Math.max(k, o)); st.push(i, k, o, k, j, o); };
        if (lp >= lq && lp >= lr) cut(a, b, c); else if (lq >= lr) cut(b, c, a); else cut(c, a, b);
      }
    }
    chunks.push([cx, cz, s0, out.length - s0]);
  }
  const n = n0 + ne, pos = A.slice(0, n * 3), uv = new Float32Array(n * 2), nor = new Int8Array(n * 4), mat = new Uint8Array(n * 4), u = new Int16Array(n), g = { dx: 0, dz: 0 }; uv.set(S.uv); nor.set(S.nor); mat.set(S.mat); u.set(S.u);
  for (let i = n0; i < n; i++) {
    const a = E[(i - n0) * 2], b = E[(i - n0) * 2 + 1]; for (let e = 0; e < 2; e++) uv[i * 2 + e] = (uv[a * 2 + e] + uv[b * 2 + e]) / 2; for (let e = 0; e < 4; e++) mat[i * 4 + e] = (mat[a * 4 + e] + mat[b * 4 + e] + 1) >> 1; u[i] = (u[a] + u[b]) / 2;
  }
  for (let i = 0; i < n; i++) { let k = i; while (k >= n0) k = E[(k - n0) * 2]; const x = pos[i * 3], z = pos[i * 3 + 2]; if (!rough(k) || !city.finerAt(x, z)) continue; let y = 1e9; for (let a = -3; a <= 3; a += 1.5) for (let b = -3; b <= 3; b += 1.5) y = Math.min(y, city.base(x + a, z + b)); pos[i * 3 + 1] = Math.min(pos[i * 3 + 1], y - 0.8); }
  if (city.below) {                                                                // the rim of a hole: corners near it go onto it, what lies within is left out
    const over = (i: number, y: number) => pos[i * 3 + 1] - y;
    for (const w of city.below.ways) for (let i = 0; i < n; i++) {
      const x = pos[i * 3], z = pos[i * 3 + 2], b = w.hole; if (x < b[0] - 1 || x > b[2] + 1 || z < b[1] - 1 || z > b[3] + 1) continue; let best = 0.24 ** 2, X1 = x, Z1 = z;
      for (let q = 0, r = w.open.length - 1; q < w.open.length; r = q++) { const [ax, az] = w.open[r], dx = w.open[q][0] - ax, dz = w.open[q][1] - az; let t = ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1); t = t < 0 ? 0 : t > 1 ? 1 : t; const d = (x - ax - dx * t) ** 2 + (z - az - dz * t) ** 2; if (d < best) { best = d; X1 = ax + dx * t; Z1 = az + dz * t; } }
      const o = over(i, city.base(x, z)); pos[i * 3] = X1; pos[i * 3 + 2] = Z1; pos[i * 3 + 1] = city.base(X1, Z1) + o;
    }
    let k = 0; for (const c of chunks) { const from = c[2], to = from + c[3]; c[2] = k; for (let i = from; i < to; i += 3) { const p = out[i] * 3, q = out[i + 1] * 3, r = out[i + 2] * 3; if (city.below.open((pos[p] + pos[q] + pos[r]) / 3, (pos[p + 2] + pos[q + 2] + pos[r + 2]) / 3)) continue; const a = out[i], b = out[i + 1], d = out[i + 2]; out[k++] = a; out[k++] = b; out[k++] = d; } c[3] = k - c[2]; } out.length = k;
  }
  for (let i = 0; i < n; i++) if (i >= n0 || city.finerAt(pos[i * 3], pos[i * 3 + 2])) { city.slope(pos[i * 3], pos[i * 3 + 2], g); const l = 127 / Math.sqrt(1 + g.dx * g.dx + g.dz * g.dz); nor[i * 4] = -g.dx * l; nor[i * 4 + 1] = l; nor[i * 4 + 2] = -g.dz * l; }
  return { pos, uv, nor, mat, u, index: Uint32Array.from(out), chunks };
}
