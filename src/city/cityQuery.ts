// The baked city as the game sees it: heights, surfaces, walls, streets. No three.js; no allocation in the queries.
import { T } from '../core/lang.ts';
import type { CityQuery, Contact, Ground, NearRoad, Poi, RoadEdge, RoadGraph, RoadNode, Surface } from '../core/types.ts';

export interface CityPoi extends Poi { sub: string }
/** A place's plot: front = middle of its street side, t along the street, n away from it (x, z). */
export interface Lot { kind: string; poi: number; w: number; d: number; front: [number, number]; t: [number, number]; n: [number, number] }
export interface Spawn { x: number; z: number; heading: number }

const CELL = 16, RCELL = 32;
const RAMP = 0.7;                       // the kerb rises over this width (m)
const FLARE = 0.9, LOW = 0.1;           // a lowered kerb comes up again over this length at its sides; what is left of its height (as in tools/city/relief.py)

/** Plain or gzipped (magic bytes), whatever the server does with it. */
/** Differences in x and z back to values, in place (wraps round in the array's own number type). */
function undelta(a: Uint16Array | Int8Array, w: number) { for (let i = 0; i < a.length; i += w) { let s = 0; for (let k = i; k < i + w; k++) { s += a[k]; a[k] = i ? s + a[k - w] : s; } } }
/** A height grid that was sent as differences: 'DXZ2', width, height, int16. */
function grid(b: ArrayBuffer): ArrayBuffer { const h = b.byteLength > 12 ? new Uint32Array(b, 0, 3) : null; if (!h || h[0] !== 0x325a5844) return b; const w = h[1], o = b.slice(12); undelta(new Uint16Array(o), w); return o; }
export async function unpack(buf: ArrayBuffer): Promise<ArrayBuffer> {
  const b = new Uint8Array(buf);
  if (b[0] !== 0x1f || b[1] !== 0x8b) return grid(buf);
  return grid(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}
export async function fetchBin(url: string): Promise<ArrayBuffer> {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  return unpack(await r.arrayBuffer());
}
export async function loadCityData(base = 'city/'): Promise<CityData> {
  const [j, b] = await Promise.all([fetch(base + 'city.json').then((r) => { if (!r.ok) throw new Error(`city.json: HTTP ${r.status}`); return r.json(); }), fetchBin(base + 'city.bin')]);
  return new CityData(j, b);
}

export class CityData implements CityQuery {
  bounds: { x0: number; z0: number; x1: number; z1: number };
  graph: RoadGraph; pois: CityPoi[]; lots: Lot[]; spawns: Spawn[];
  readonly json: any;
  readonly fx0: number; readonly fz0: number; readonly w2: number; readonly h2: number; readonly w1: number; readonly h1: number;
  readonly kerb: number;
  /** ground without kerbs, 2 m grid, times hs = metres; distance to the kerb in dm (+ on the street), surface: 1 m grid */
  readonly H: Uint16Array; readonly hs: number; readonly sdf: Int8Array; readonly surf: Uint8Array;
  /** solids: closed rings (x,z pairs; counted by ringOff) and round posts (x, z, r) */
  readonly ringOff: Uint32Array; readonly xz: Float32Array; readonly posts: Float32Array;
  /** solids from this one on are low: they stop a car but hide nothing */
  private low: number;
  private box: Float32Array;                                 // per ring x0,z0,x1,z1
  private gx: number; private gz: number;
  private rStart: Uint32Array; private rItem: Uint32Array;   // rings per cell
  private sStart: Uint32Array; private sItem: Uint32Array; private sRing: Uint32Array;   // wall pieces per cell (vertex index, ring)
  private pStart: Uint32Array; private pItem: Uint32Array;
  private rgx: number; private rgz: number; private eStart: Uint32Array; private eItem: Uint32Array; private eOwner: Uint32Array; private seg: Float32Array;   // street pieces: x0,z0,x1,z1,s0,len
  /** what stands above the street (raised crossings, curbs along the tracks, platforms): 9 numbers each: middle, along (x, z), half length, half width, height, slope along, slope across.
   *  dips: kerbs lowered for a crossing or a drive, 6 each: the kerb line's point, inwards (x, z), half width, depth over which the ground reaches the pavement */
  readonly bumps: Float32Array; readonly dips: Float32Array;
  /** what wear leaves in a roadway, 7 each: centre, along (x, z), half length, half width, mm up or down (sunken lids, patches of tar) */
  readonly wear: Float32Array;
  private bStart: Uint32Array; private bItem: Uint32Array; private dStart: Uint32Array; private dItem: Uint32Array; private wStart: Uint32Array; private wItem: Uint32Array;
  private stamp: Uint32Array; private tick = 1;

  constructor(json: any, bin: ArrayBuffer) {
    this.json = json; this.bounds = json.bounds;
    const f = json.fields; this.fx0 = f.x0; this.fz0 = f.z0; this.w2 = f.w2; this.h2 = f.h2; this.w1 = f.w1; this.h1 = f.h1;
    this.kerb = json.kerb; this.hs = json.heightScale;
    const S = json.bin, at = (n: string) => S[n] as [number, number];
    this.H = new Uint16Array(bin, at('height')[0], at('height')[1]); this.sdf = new Int8Array(bin, at('sdf')[0], at('sdf')[1]); this.surf = new Uint8Array(bin, at('surf')[0], at('surf')[1]);
    if (json.delta && !(bin as any).whole) { undelta(this.H, this.w2); undelta(this.sdf, this.w1); (bin as any).whole = true; }
    this.ringOff = new Uint32Array(bin, at('ringOff')[0], at('ringOff')[1]); this.xz = new Float32Array(bin, at('ringXZ')[0], at('ringXZ')[1]); this.posts = new Float32Array(bin, at('posts')[0], at('posts')[1]);
    this.low = json.low ?? 1e9;
    // graph
    const nodes: RoadNode[] = json.graph.nodes.map((n: number[], id: number) => ({ id, x: n[0], y: n[1], z: n[2], edges: [] }));
    const edges: RoadEdge[] = json.graph.edges.map((e: any, id: number) => {
      const pts = Float32Array.from(e.p as number[]); let len = 0;
      for (let i = 2; i < pts.length; i += 2) len += Math.hypot(pts[i] - pts[i - 2], pts[i + 1] - pts[i - 1]);
      nodes[e.a].edges.push(id); nodes[e.b].edges.push(id);
      return { id, a: e.a, b: e.b, len, width: e.w, lanes: e.l, oneway: !!e.o, kind: e.t, name: e.n, surface: e.s as Surface, pts };
    });
    this.graph = { nodes, edges };
    this.pois = json.pois.map((p: any, id: number) => ({ id, ...p, name: T(p.name ?? '') })); this.lots = json.lots; this.spawns = json.spawns;
    // grids
    const gx = this.gx = Math.ceil((f.w1) / CELL) + 1, gz = this.gz = Math.ceil((f.h1) / CELL) + 1, nr = this.ringOff.length - 1;
    this.box = new Float32Array(nr * 4); const rl: number[] = [], sl: number[] = [], pl: number[] = [];
    const cell = (x: number, z: number) => this.cz(z) * gx + this.cx(x);
    for (let r = 0; r < nr; r++) {
      let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; const a = this.ringOff[r], b = this.ringOff[r + 1];
      for (let i = a; i < b; i++) { const x = this.xz[i * 2], z = this.xz[i * 2 + 1]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
      this.box.set([x0, z0, x1, z1], r * 4);
      for (let j = this.cz(z0); j <= this.cz(z1); j++) for (let i = this.cx(x0); i <= this.cx(x1); i++) rl.push(j * gx + i, r);
      for (let i = a; i < b; i++) {
        const k = i + 1 < b ? i + 1 : a, ax = this.xz[i * 2], az = this.xz[i * 2 + 1], bx = this.xz[k * 2], bz = this.xz[k * 2 + 1];
        walk(ax - this.fx0, az - this.fz0, bx - this.fx0, bz - this.fz0, CELL, gx, gz, (c) => { sl.push(c, i, r); });
      }
    }
    for (let i = 0; i < this.posts.length; i += 3) pl.push(cell(this.posts[i], this.posts[i + 1]), i);
    [this.rStart, [this.rItem]] = bucket(rl, 2, gx * gz); [this.sStart, [this.sItem, this.sRing]] = bucket(sl, 3, gx * gz); [this.pStart, [this.pItem]] = bucket(pl, 2, gx * gz);
    this.bumps = Float32Array.from((json.bumps ?? []).flat()); this.dips = Float32Array.from((json.dips ?? []).flat()); { const w = json.bin.wear ? new Int16Array(bin, json.bin.wear[0], json.bin.wear[1]) : [], k = [0.1, 0.1, 1 / 32000, 1 / 32000, 0.01, 0.01, 1]; this.wear = Float32Array.from(w as ArrayLike<number>, (v, i) => v * k[i % 7] + (i % 7 === 0 ? this.fx0 : i % 7 === 1 ? this.fz0 : 0)); } const bl: number[] = [], dl: number[] = [], wl: number[] = [];
    const spread = (l: number[], k: number, x: number, z: number, rx: number, rz: number) => { for (let j = this.cz(z - rz); j <= this.cz(z + rz); j++) for (let i = this.cx(x - rx); i <= this.cx(x + rx); i++) l.push(j * gx + i, k); };
    for (let k = 0; k < this.bumps.length; k += 9) { const Q = this.bumps, c = Math.abs(Q[k + 2]), s = Math.abs(Q[k + 3]); spread(bl, k, Q[k], Q[k + 1], c * Q[k + 4] + s * Q[k + 5], s * Q[k + 4] + c * Q[k + 5]); }
    for (let k = 0; k < this.dips.length; k += 6) { const r = this.dips[k + 4] + FLARE + 1; spread(dl, k, this.dips[k], this.dips[k + 1], r, r); }
    [this.bStart, [this.bItem]] = bucket(bl, 2, gx * gz); [this.dStart, [this.dItem]] = bucket(dl, 2, gx * gz);
    for (let k = 0; k < this.wear.length; k += 7) { const Q = this.wear, c = Math.abs(Q[k + 2]), s = Math.abs(Q[k + 3]); spread(wl, k, Q[k], Q[k + 1], c * Q[k + 4] + s * Q[k + 5], s * Q[k + 4] + c * Q[k + 5]); }
    [this.wStart, [this.wItem]] = bucket(wl, 2, gx * gz);
    const sg: number[] = [], el: number[] = []; const rgx = this.rgx = Math.ceil(f.w1 / RCELL) + 1, rgz = this.rgz = Math.ceil(f.h1 / RCELL) + 1; const own: number[] = [];
    for (const e of edges) {
      let s = 0; const p = e.pts;
      for (let i = 2; i < p.length; i += 2) {
        const L = Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]), k = own.length; sg.push(p[i - 2], p[i - 1], p[i], p[i + 1], s, L); own.push(e.id); s += L;
        walk(p[i - 2] - this.fx0, p[i - 1] - this.fz0, p[i] - this.fx0, p[i + 1] - this.fz0, RCELL, rgx, rgz, (c) => { el.push(c, k); });
      }
    }
    this.seg = Float32Array.from(sg); this.eOwner = Uint32Array.from(own); [this.eStart, [this.eItem]] = bucket(el, 2, rgx * rgz);
    this.stamp = new Uint32Array(Math.max(nr, own.length, this.xz.length / 2));
  }
  private cx(x: number) { const i = Math.floor((x - this.fx0) / CELL); return i < 0 ? 0 : i >= this.gx ? this.gx - 1 : i; }
  private cz(z: number) { const j = Math.floor((z - this.fz0) / CELL); return j < 0 ? 0 : j >= this.gz ? this.gz - 1 : j; }

  /** Ground without the kerb step. */
  base(x: number, z: number): number {
    let u = (x - this.fx0) * 0.5 - 0.5, v = (z - this.fz0) * 0.5 - 0.5; const w = this.w2, h = this.h2;
    u = u < 0 ? 0 : u > w - 1.001 ? w - 1.001 : u; v = v < 0 ? 0 : v > h - 1.001 ? h - 1.001 : v;
    const i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * w + i, H = this.H;
    return ((H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + w] * (1 - a) + H[k + w + 1] * a) * b) * this.hs;
  }
  /** Distance to the kerb line, metres (+ on the street), true within 12 m. */
  kerbDist(x: number, z: number): number {
    let u = x - this.fx0 - 0.5, v = z - this.fz0 - 0.5; const w = this.w1, h = this.h1;
    u = u < 0 ? 0 : u > w - 1.001 ? w - 1.001 : u; v = v < 0 ? 0 : v > h - 1.001 ? h - 1.001 : v;
    const i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * w + i, S = this.sdf;
    return ((S[k] * (1 - a) + S[k + 1] * a) * (1 - b) + (S[k + w] * (1 - a) + S[k + w + 1] * a) * b) * 0.1;
  }
  height(x: number, z: number): number {
    const d = this.kerbDist(x, z), y = this.base(x, z) + this.bump(x, z);
    if (d >= 0) return d > 0.5 && this.wear.length ? y + this.worn(x, z) : y;
    const t = d <= -RAMP ? 1 : -d / RAMP, k = t * t * (3 - 2 * t); return y + this.kerb * (d > -1.6 ? Math.min(k, this.lowered(x, z)) : k);
  }
  /** A used street is not a table: long shallow waves of a few millimetres, sunken lids, patches. Always the same at the same place. */
  worn(x: number, z: number): number {
    const c = this.cz(z) * this.gx + this.cx(x), Q = this.wear; let h = 0.0022 * Math.sin(x * 0.91 + z * 0.37 + 1.7 * Math.sin(z * 0.083)) + 0.0018 * Math.sin(z * 1.13 - x * 0.29 + 1.9 * Math.sin(x * 0.071));
    for (let i = this.wStart[c]; i < this.wStart[c + 1]; i++) {
      const k = this.wItem[i], dx = x - Q[k], dz = z - Q[k + 1], a = Q[k + 4] - Math.abs(dx * Q[k + 2] + dz * Q[k + 3]), b = Q[k + 5] - Math.abs(dz * Q[k + 2] - dx * Q[k + 3]);
      if (a > 0 && b > 0) h += Math.min(1, a / 0.06, b / 0.06) * Q[k + 6] * 0.001;
    }
    return h;
  }
  /** What stands on the street here, metres above it: raised crossings, the curbs of the light rail, platforms (what they have over the kerb's height). */
  bump(x: number, z: number): number {
    const c = this.cz(z) * this.gx + this.cx(x), Q = this.bumps; let h = 0;
    for (let i = this.bStart[c]; i < this.bStart[c + 1]; i++) {
      const k = this.bItem[i], dx = x - Q[k], dz = z - Q[k + 1], a = Q[k + 4] - Math.abs(dx * Q[k + 2] + dz * Q[k + 3]), b = Q[k + 5] - Math.abs(dz * Q[k + 2] - dx * Q[k + 3]); if (a <= 0 || b <= 0) continue;
      const s = Math.min(1, a / Q[k + 7], b / Q[k + 8]) * Q[k + 6]; if (s > h) h = s;
    }
    return h;
  }
  /** Share of the kerb's height that is left where it comes down for a crossing or a drive (1 elsewhere). */
  private lowered(x: number, z: number): number {
    const c = this.cz(z) * this.gx + this.cx(x), Q = this.dips; let f = 1;
    for (let i = this.dStart[c]; i < this.dStart[c + 1]; i++) {
      const k = this.dItem[i], dx = x - Q[k], dz = z - Q[k + 1], s = Math.abs(dz * Q[k + 2] - dx * Q[k + 3]) - Q[k + 4]; if (s >= FLARE) continue;
      const v = Math.max(s / FLARE, (dx * Q[k + 2] + dz * Q[k + 3]) / Q[k + 5], 0); if (v < f) f = v;
    }
    return LOW + (1 - LOW) * f;
  }
  surface(x: number, z: number): Surface {
    if (this.kerbDist(x, z) >= 0) return 1 as Surface;            // Asphalt (Node cannot strip an enum: no value import)
    let i = Math.floor(x - this.fx0), j = Math.floor(z - this.fz0);
    i = i < 0 ? 0 : i >= this.w1 ? this.w1 - 1 : i; j = j < 0 ? 0 : j >= this.h1 ? this.h1 - 1 : j;
    return this.surf[j * this.w1 + i] as Surface;
  }
  ground(x: number, z: number, _refY: number, out: Ground): Ground {
    out.y = this.height(x, z); out.surface = this.surface(x, z);
    const e = 1.2, c = this.cz(z) * this.gx + this.cx(x); let dx = (this.base(x + e, z) - this.base(x - e, z)) / (2 * e), dz = (this.base(x, z + e) - this.base(x, z - e)) / (2 * e);
    if (this.bStart[c] !== this.bStart[c + 1]) { dx += (this.bump(x + e, z) - this.bump(x - e, z)) / (2 * e); dz += (this.bump(x, z + e) - this.bump(x, z - e)) / (2 * e); }
    const l = 1 / Math.sqrt(dx * dx + dz * dz + 1);
    out.nx = -dx * l; out.ny = l; out.nz = -dz * l; return out;
  }

  private near: NearRoad = { edge: 0, t: 0, x: 0, z: 0, dist: 0, heading: 0, width: 0 };
  /** The returned object is reused by the next call. t: metres from a along the edge. */
  nearestRoad(x: number, z: number, maxDist = 80): NearRoad | null {
    const ci = Math.min(this.rgx - 1, Math.max(0, Math.floor((x - this.fx0) / RCELL))), cj = Math.min(this.rgz - 1, Math.max(0, Math.floor((z - this.fz0) / RCELL)));
    let best = maxDist, hit = -1, bt = 0; const S = this.seg, rings = Math.ceil(maxDist / RCELL) + 1;
    for (let r = 0; r <= rings; r++) {
      if (hit >= 0 && best < (r - 1) * RCELL) break;
      for (let j = cj - r; j <= cj + r; j++) {
        if (j < 0 || j >= this.rgz) continue; const edge = j === cj - r || j === cj + r;
        for (let i = ci - r; i <= ci + r; i += edge || r === 0 ? 1 : 2 * r) {
          if (i < 0 || i >= this.rgx) continue; const c = j * this.rgx + i;
          for (let k = this.eStart[c]; k < this.eStart[c + 1]; k++) {
            const s = this.eItem[k] * 6, ax = S[s], az = S[s + 1], dx = S[s + 2] - ax, dz = S[s + 3] - az, L = S[s + 5];
            let t = L > 0 ? ((x - ax) * dx + (z - az) * dz) / (L * L) : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
            const d = Math.hypot(x - ax - dx * t, z - az - dz * t); if (d < best) { best = d; hit = this.eItem[k]; bt = t; }
          }
        }
      }
    }
    if (hit < 0) return null;
    const s = hit * 6, e = this.graph.edges[this.eOwner[hit]], o = this.near, dx = S[s + 2] - S[s], dz = S[s + 3] - S[s + 1];
    o.edge = e.id; o.t = S[s + 4] + bt * S[s + 5]; o.x = S[s] + dx * bt; o.z = S[s + 1] + dz * bt; o.dist = best; o.heading = Math.atan2(dx, -dz); o.width = e.width; return o;
  }

  private inRing(r: number, x: number, z: number): boolean {
    const b = r * 4, B = this.box; if (x < B[b] || x > B[b + 2] || z < B[b + 1] || z > B[b + 3]) return false;
    let inside = false; const P = this.xz, a = this.ringOff[r], e = this.ringOff[r + 1];
    for (let i = a, j = e - 1; i < e; j = i++) { const zi = P[i * 2 + 1], zj = P[j * 2 + 1]; if ((zi > z) !== (zj > z) && x < ((P[j * 2] - P[i * 2]) * (z - zi)) / (zj - zi) + P[i * 2]) inside = !inside; }
    return inside;
  }
  /** Inside a building or wall. */
  inSolid(x: number, z: number): boolean {
    const c = this.cz(z) * this.gx + this.cx(x);
    for (let k = this.rStart[c]; k < this.rStart[c + 1]; k++) if (this.inRing(this.rItem[k], x, z)) return true;
    return false;
  }
  blocked(x: number, z: number, r: number): boolean {
    if (this.inSolid(x, z)) return true;
    const P = this.xz, i0 = this.cx(x - r), i1 = this.cx(x + r), j0 = this.cz(z - r), j1 = this.cz(z + r);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const c = j * this.gx + i;
      for (let k = this.sStart[c]; k < this.sStart[c + 1]; k++) {
        const v = this.sItem[k], q = this.sRing[k], n = v + 1 < this.ringOff[q + 1] ? v + 1 : this.ringOff[q], ax = P[v * 2], az = P[v * 2 + 1], dx = P[n * 2] - ax, dz = P[n * 2 + 1] - az;
        let t = ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz + 1e-9); t = t < 0 ? 0 : t > 1 ? 1 : t;
        const ex = x - ax - dx * t, ez = z - az - dz * t; if (ex * ex + ez * ez < r * r) return true;
      }
      for (let k = this.pStart[c]; k < this.pStart[c + 1]; k++) { const p = this.pItem[k], q = this.posts, ex = x - q[p], ez = z - q[p + 1], s = r + q[p + 2]; if (ex * ex + ez * ez < s * s) return true; }
    }
    return false;
  }

  private cN = 0; private cOut: Contact[] = [];
  private add(nx: number, nz: number, depth: number, x: number, z: number) {
    const o = this.cOut, cap = o.length;
    // contacts of the same wall are one: keep the deepest of each direction unless they lie far apart
    for (let i = 0; i < this.cN; i++) { const c = o[i]; if (c.nx * nx + c.nz * nz > 0.985 && Math.abs(c.x - x) + Math.abs(c.z - z) < 0.8) { if (depth > c.depth) { c.nx = nx; c.nz = nz; c.depth = depth; c.x = x; c.z = z; this.sift(i); } return; } }
    if (this.cN < cap) { const c = o[this.cN]; if (!c) return; c.nx = nx; c.nz = nz; c.depth = depth; c.x = x; c.z = z; this.sift(this.cN++); }
    else if (cap && depth > o[cap - 1].depth) { const c = o[cap - 1]; c.nx = nx; c.nz = nz; c.depth = depth; c.x = x; c.z = z; this.sift(cap - 1); }
  }
  private sift(i: number) { const o = this.cOut; while (i > 0 && o[i].depth > o[i - 1].depth) { const t = o[i]; o[i] = o[i - 1]; o[i - 1] = t; i--; } }

  collide(x: number, z: number, h: number, hl: number, hw: number, out: Contact[]): number {
    this.cN = 0; this.cOut = out; const fx = Math.sin(h), fz = -Math.cos(h), rx = -fz, rz = fx;      // forward, right
    const R = Math.hypot(hl, hw), P = this.xz, i0 = this.cx(x - R), i1 = this.cx(x + R), j0 = this.cz(z - R), j1 = this.cz(z + R);
    const tick = (this.tick = (this.tick + 1) >>> 0 || 1), st = this.stamp;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const c = j * this.gx + i;
      // corners (and the middles of the sides) of the box inside a solid: out through the nearest wall
      for (let k = this.rStart[c]; k < this.rStart[c + 1]; k++) {
        const r = this.rItem[k], b = r * 4; if (st[r] === tick) continue; st[r] = tick;
        if (x + R < this.box[b] || x - R > this.box[b + 2] || z + R < this.box[b + 1] || z - R > this.box[b + 3]) continue;
        let any = false;
        for (let q = 0; q < 8; q++) {
          const a = q < 4 ? (q & 1 ? hl : -hl) : q === 4 ? hl : q === 5 ? -hl : 0, s = q < 4 ? (q & 2 ? hw : -hw) : q === 6 ? hw : q === 7 ? -hw : 0;
          const px = x + fx * a + rx * s, pz = z + fz * a + rz * s; if (!this.inRing(r, px, pz)) continue;
          any = true; this.exit(r, px, pz, x, z);
        }
        // corners of the solid inside the box: out through the nearest side of the box
        const s0 = this.ringOff[r], s1 = this.ringOff[r + 1];
        for (let v = s0; v < s1; v++) {
          const dx = P[v * 2] - x, dz = P[v * 2 + 1] - z; if (dx * dx + dz * dz > R * R) continue;
          const a = dx * fx + dz * fz, s = dx * rx + dz * rz, da = hl - Math.abs(a), ds = hw - Math.abs(s); if (da <= 0 || ds <= 0) continue;
          any = true;
          if (da < ds) { const g = a > 0 ? -1 : 1; this.add(fx * g, fz * g, da, P[v * 2], P[v * 2 + 1]); } else { const g = s > 0 ? -1 : 1; this.add(rx * g, rz * g, ds, P[v * 2], P[v * 2 + 1]); }
        }
        if (!any) for (let v = s0; v < s1; v++) {           // a thin wall right across the box
          const n = v + 1 < s1 ? v + 1 : s0, ax = P[v * 2] - x, az = P[v * 2 + 1] - z, bx = P[n * 2] - x, bz = P[n * 2 + 1] - z;
          const a0 = ax * fx + az * fz, u0 = ax * rx + az * rz, da = (bx - ax) * fx + (bz - az) * fz, du = (bx - ax) * rx + (bz - az) * rz;
          let t0 = 0, t1 = 1;                               // clip to the box
          if (Math.abs(da) < 1e-9) { if (Math.abs(a0) > hl) continue; } else { const p = (-hl - a0) / da, q = (hl - a0) / da; t0 = Math.max(t0, Math.min(p, q)); t1 = Math.min(t1, Math.max(p, q)); }
          if (Math.abs(du) < 1e-9) { if (Math.abs(u0) > hw) continue; } else { const p = (-hw - u0) / du, q = (hw - u0) / du; t0 = Math.max(t0, Math.min(p, q)); t1 = Math.min(t1, Math.max(p, q)); }
          if (t0 >= t1) continue;
          const L = Math.hypot(bx - ax, bz - az), nx = (bz - az) / L, nz = -(bx - ax) / L, dist = -(ax * nx + az * nz);     // of the box's middle, + outside
          if (dist < 0) continue;
          const depth = hl * Math.abs(nx * fx + nz * fz) + hw * Math.abs(nx * rx + nz * rz) - dist, t = (t0 + t1) / 2;
          if (depth > 0) this.add(nx, nz, depth, x + ax + (bx - ax) * t, z + az + (bz - az) * t);
        }
      }
      for (let k = this.pStart[c]; k < this.pStart[c + 1]; k++) {
        const q = this.posts, p = this.pItem[k], pr = q[p + 2], dx = q[p] - x, dz = q[p + 1] - z, a = dx * fx + dz * fz, s = dx * rx + dz * rz;
        const ca = a < -hl ? -hl : a > hl ? hl : a, cs = s < -hw ? -hw : s > hw ? hw : s, ea = a - ca, es = s - cs, d = Math.hypot(ea, es); if (d >= pr) continue;
        if (d > 1e-5) this.add(-(fx * ea + rx * es) / d, -(fz * ea + rz * es) / d, pr - d, x + fx * ca + rx * cs, z + fz * ca + rz * cs);
        else { const da = hl - Math.abs(a), ds = hw - Math.abs(s); if (da < ds) { const g = a > 0 ? -1 : 1; this.add(fx * g, fz * g, da + pr, q[p], q[p + 1]); } else { const g = s > 0 ? -1 : 1; this.add(rx * g, rz * g, ds + pr, q[p], q[p + 1]); } }
      }
    }
    return this.cN;
  }
  /** The shortest way out of ring r for a point in it, among walls that face the box's middle if there are such. */
  private exit(r: number, px: number, pz: number, bx: number, bz: number) {
    const P = this.xz, s0 = this.ringOff[r], s1 = this.ringOff[r + 1]; let best = 1e9, nx = 0, nz = 0, qx = 0, qz = 0;
    for (let v = s0; v < s1; v++) {
      const n = v + 1 < s1 ? v + 1 : s0, ax = P[v * 2], az = P[v * 2 + 1], dx = P[n * 2] - ax, dz = P[n * 2 + 1] - az, L = Math.hypot(dx, dz); if (L < 1e-4) continue;
      const mx = dz / L, mz = -dx / L;                      // outward: rings run so that the inside is on the left in (x, z)
      let t = ((px - ax) * dx + (pz - az) * dz) / (L * L); t = t < 0 ? 0 : t > 1 ? 1 : t;
      const cx = ax + dx * t, cz = az + dz * t; let d = Math.hypot(px - cx, pz - cz);
      if ((bx - ax) * mx + (bz - az) * mz < 0) d += 3;      // the box did not come through this wall
      if (d < best) { best = d; nx = mx; nz = mz; qx = cx; qz = cz; }
    }
    if (best < 1e8) this.add(nx, nz, Math.max((qx - px) * nx + (qz - pz) * nz, 0.001), qx, qz);
  }

  sightBlocked(x0: number, z0: number, x1: number, z1: number): boolean {
    const P = this.xz, dx = x1 - x0, dz = z1 - z0; let i = this.cx(x0), j = this.cz(z0); const ie = this.cx(x1), je = this.cz(z1), si = dx > 0 ? 1 : -1, sj = dz > 0 ? 1 : -1;
    const tdx = dx ? CELL / Math.abs(dx) : 1e9, tdz = dz ? CELL / Math.abs(dz) : 1e9;
    let tx = dx ? ((i + (dx > 0 ? 1 : 0)) * CELL + this.fx0 - x0) / dx : 1e9, tz = dz ? ((j + (dz > 0 ? 1 : 0)) * CELL + this.fz0 - z0) / dz : 1e9;
    for (let guard = 0; guard < 600; guard++) {
      const c = j * this.gx + i;
      for (let k = this.sStart[c]; k < this.sStart[c + 1]; k++) {
        const v = this.sItem[k], q = this.sRing[k]; if (q >= this.low) continue;   // a barrier or a stone bed: one looks over it
        const n = v + 1 < this.ringOff[q + 1] ? v + 1 : this.ringOff[q], ax = P[v * 2], az = P[v * 2 + 1], ex = P[n * 2] - ax, ez = P[n * 2 + 1] - az;
        const den = dx * ez - dz * ex; if (den > -1e-9 && den < 1e-9) continue;
        const t = ((ax - x0) * ez - (az - z0) * ex) / den, u = ((ax - x0) * dz - (az - z0) * dx) / den; if (t >= 0 && t <= 1 && u >= 0 && u <= 1) return true;
      }
      if (i === ie && j === je) return false;
      if (tx < tz) { i += si; tx += tdx; } else { j += sj; tz += tdz; }
      if (i < 0 || j < 0 || i >= this.gx || j >= this.gz) return false;
    }
    return false;
  }
}

/** Cells a line passes (a little generously). */
function walk(x0: number, z0: number, x1: number, z1: number, cell: number, gx: number, gz: number, f: (c: number) => void) {
  const i0 = Math.max(0, Math.floor(Math.min(x0, x1) / cell)), i1 = Math.min(gx - 1, Math.floor(Math.max(x0, x1) / cell)), j0 = Math.max(0, Math.floor(Math.min(z0, z1) / cell)), j1 = Math.min(gz - 1, Math.floor(Math.max(z0, z1) / cell));
  const dx = x1 - x0, dz = z1 - z0, L = Math.hypot(dx, dz) || 1, nx = -dz / L, nz = dx / L, r = cell * 0.5 * (Math.abs(nx) + Math.abs(nz)) + 0.01;
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const d = ((i + 0.5) * cell - x0) * nx + ((j + 0.5) * cell - z0) * nz; if (Math.abs(d) <= r) f(j * gx + i); }
}
/** Tuples (cell, a, b..) -> a counting-sorted table. */
function bucket(l: number[], k: number, n: number): [Uint32Array, Uint32Array[]] {
  const start = new Uint32Array(n + 2), m = l.length / k; for (let i = 0; i < m; i++) start[l[i * k] + 2]++;
  for (let i = 2; i < n + 2; i++) start[i] += start[i - 1];
  const cols = Array.from({ length: k - 1 }, () => new Uint32Array(m));
  for (let i = 0; i < m; i++) { const p = start[l[i * k] + 1]++; for (let c = 1; c < k; c++) cols[c - 1][p] = l[i * k + c]; }
  return [start.subarray(0, n + 1), cols];
}
