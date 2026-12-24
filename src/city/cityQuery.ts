// The baked city as the game sees it: heights, surfaces, walls, streets. No three.js; no allocation in the queries.
import { T } from '../core/lang.ts';
import { Below, NODES, TILE, lineRings } from './below.ts';
import type { StepsJson, Way } from './below.ts';
import { loadEdits, solidsOf } from './edits.ts';
import type { Edits } from './edits.ts';
import type { CityQuery, Contact, Ground, NearRoad, Poi, RoadEdge, RoadGraph, RoadNode, Surface } from '../core/types.ts';

export interface CityPoi extends Poi { sub: string }
/** A place's plot: front = middle of its street side, t along the street, n away from it (x, z). */
export interface Lot { kind: string; poi: number; w: number; d: number; front: [number, number]; t: [number, number]; n: [number, number] }
export interface Spawn { x: number; z: number; heading: number }

const CELL = 8, RCELL = 32, ROW = 4, LONG = 20;   // ROW: an outline of more than LONG corners has its walls listed by rows this deep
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
  const c = new CityData(j, b), some = <T>(p: Promise<T>) => p.catch(() => null), json = (f: string) => some(fetch(base + f).then((r) => (r.ok ? r.json() : null)));   // (a server may answer a missing file with its start page)
  const [steps, tiles, ways] = await Promise.all([json('steps.json'), some(fetchBin(base + 'steps.bin.gz')), json('below.json')]); c.addGround(steps?.tiles && tiles ? steps : null, tiles, ways?.ways ?? null); c.lay(await loadEdits()); return c;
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
  ringOff: Uint32Array; xz: Float32Array; posts: Float32Array;
  /** solids from this one on are low: they stop a car but hide nothing */
  private low: number;
  private box!: Float32Array;                                // per ring x0,z0,x1,z1
  private gx: number; private gz: number;
  private rStart!: Uint32Array; private rItem!: Uint32Array;   // rings per cell
  private sStart!: Uint32Array; private sItem!: Uint32Array; private sRing!: Uint32Array;   // wall pieces per cell (vertex index, ring)
  private pStart!: Uint32Array; private pItem!: Uint32Array;
  private rgx: number; private rgz: number; private eStart: Uint32Array; private eItem: Uint32Array; private eOwner: Uint32Array; private seg: Float32Array;   // street pieces: x0,z0,x1,z1,s0,len
  /** what stands above the street (raised crossings, curbs along the tracks, platforms): 9 numbers each: middle, along (x, z), half length, half width, height, slope along, slope across.
   *  dips: kerbs lowered for a crossing or a drive, 6 each: the kerb line's point, inwards (x, z), half width, depth over which the ground reaches the pavement */
  bumps: Float32Array; readonly dips: Float32Array;
  /** what wear leaves in a roadway, 7 each: centre, along (x, z), half length, half width, mm up or down (sunken lids, patches of tar) */
  readonly wear: Float32Array;
  private bStart!: Uint32Array; private bItem!: Uint32Array; private dStart: Uint32Array; private dItem: Uint32Array; private wStart: Uint32Array; private wItem: Uint32Array;
  private rowAt!: Int32Array; private rowStart!: Uint32Array; private rowItem!: Uint32Array;   // per ring: its first row (-1: short), the rows' walls (end corners)
  /** Solids for the player's car alone: what stands in the middle of a street or beside a lane (tram masts, medians, chained posts). The other cars take the middle line
   *  of a street for their own and look ahead in too few places to miss a mast. Rings own[0]..own[1], posts own[2]..own[3] (numbers in posts). */
  private readonly own: number[]; /** set round collide() by collision.ts */ forPlayer = false;
  private stamp!: Uint32Array; private met!: Uint32Array; private tick = 1;

  constructor(json: any, bin: ArrayBuffer) {
    this.json = json; this.bounds = json.bounds;
    const f = json.fields; this.fx0 = f.x0; this.fz0 = f.z0; this.w2 = f.w2; this.h2 = f.h2; this.w1 = f.w1; this.h1 = f.h1;
    this.kerb = json.kerb; this.hs = json.heightScale;
    const S = json.bin, at = (n: string) => S[n] as [number, number];
    this.H = new Uint16Array(bin, at('height')[0], at('height')[1]); this.sdf = new Int8Array(bin, at('sdf')[0], at('sdf')[1]); this.surf = new Uint8Array(bin, at('surf')[0], at('surf')[1]);
    if (json.delta && !(bin as any).whole) { undelta(this.H, this.w2); undelta(this.sdf, this.w1); (bin as any).whole = true; }
    this.ringOff = new Uint32Array(bin, at('ringOff')[0], at('ringOff')[1]); this.xz = new Float32Array(bin, at('ringXZ')[0], at('ringXZ')[1]); this.posts = new Float32Array(bin, at('posts')[0], at('posts')[1]);
    this.low = json.low ?? 1e9; this.own = json.own ?? [0, 0, 0, 0];
    // graph
    const nodes: RoadNode[] = json.graph.nodes.map((n: number[], id: number) => ({ id, x: n[0], y: n[1], z: n[2], edges: [] }));
    const edges: RoadEdge[] = json.graph.edges.map((e: any, id: number) => {
      const pts = Float32Array.from(e.p as number[]); let len = 0;
      for (let i = 2; i < pts.length; i += 2) len += Math.hypot(pts[i] - pts[i - 2], pts[i + 1] - pts[i - 1]);
      nodes[e.a].edges.push(id); nodes[e.b].edges.push(id);
      return { id, a: e.a, b: e.b, len, width: e.w, lanes: e.l, oneway: !!e.o, kind: e.t, name: e.n, surface: e.s as Surface, pts };
    });
    this.graph = { nodes, edges }; this.tx = Math.ceil(f.w1 / TILE); this.tz = Math.ceil(f.h1 / TILE);
    this.pois = json.pois.map((p: any, id: number) => ({ id, ...p, name: T(p.name ?? '') })); this.lots = json.lots; this.spawns = json.spawns;
    // grids
    const gx = this.gx = Math.ceil((f.w1) / CELL) + 1, gz = this.gz = Math.ceil((f.h1) / CELL) + 1; this.gridSolids();
    this.bumps = Float32Array.from((json.bumps ?? []).flat()); this.dips = Float32Array.from((json.dips ?? []).flat()); { const w = json.bin.wear ? new Int16Array(bin, json.bin.wear[0], json.bin.wear[1]) : [], k = [0.1, 0.1, 1 / 32000, 1 / 32000, 0.01, 0.01, 1]; this.wear = Float32Array.from(w as ArrayLike<number>, (v, i) => v * k[i % 7] + (i % 7 === 0 ? this.fx0 : i % 7 === 1 ? this.fz0 : 0)); } this.gridBumps(); const dl: number[] = [], wl: number[] = [];
    const spread = (l: number[], k: number, x: number, z: number, rx: number, rz: number) => { for (let j = this.cz(z - rz); j <= this.cz(z + rz); j++) for (let i = this.cx(x - rx); i <= this.cx(x + rx); i++) l.push(j * gx + i, k); };
    for (let k = 0; k < this.dips.length; k += 6) { const r = this.dips[k + 4] + FLARE + 1; spread(dl, k, this.dips[k], this.dips[k + 1], r, r); }
    [this.dStart, [this.dItem]] = bucket(dl, 2, gx * gz);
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
  }
  /** Which cells every wall, ring and post lies in. */
  private gridSolids() {
    const gx = this.gx, gz = this.gz, nr = this.ringOff.length - 1;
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
    this.rowAt = new Int32Array(nr).fill(-1); const rs: number[] = [0], ri: number[] = [];
    for (let r = 0; r < nr; r++) {
      const a = this.ringOff[r], b = this.ringOff[r + 1], z0 = this.box[r * 4 + 1]; if (b - a <= LONG) continue; const rows: number[][] = Array.from({ length: Math.floor((this.box[r * 4 + 3] - z0) / ROW) + 1 }, () => []);
      for (let i = a, j = b - 1; i < b; j = i++) { const p = this.xz[i * 2 + 1], q = this.xz[j * 2 + 1]; for (let k = Math.floor((Math.min(p, q) - z0) / ROW); k <= Math.floor((Math.max(p, q) - z0) / ROW); k++) rows[k].push(i); }
      this.rowAt[r] = rs.length - 1; for (const l of rows) { for (const i of l) ri.push(i); rs.push(ri.length); }
    }
    this.rowStart = Uint32Array.from(rs); this.rowItem = Uint32Array.from(ri);
    this.stamp = new Uint32Array(nr); this.met = new Uint32Array(nr); this.tick = 1;
  }
  private gridBumps() {
    const l: number[] = [], Q = this.bumps, gx = this.gx;
    for (let k = 0; k < Q.length; k += 9) { const c = Math.abs(Q[k + 2]), s = Math.abs(Q[k + 3]), rx = c * Q[k + 4] + s * Q[k + 5], rz = s * Q[k + 4] + c * Q[k + 5]; for (let j = this.cz(Q[k + 1] - rz); j <= this.cz(Q[k + 1] + rz); j++) for (let i = this.cx(Q[k] - rx); i <= this.cx(Q[k] + rx); i++) l.push(j * gx + i, k); }
    [this.bStart, [this.bItem]] = bucket(l, 2, gx * this.gz);
  }
  /** Things that are not in the bake (public/city/lots.json), once, before the game asks for anything. rings: flat x, z pairs, whichever way round: low walls
   *  (they stop a car, one looks over them). posts: x, z, r. bumps: 9 numbers each, as json.bumps. */
  addSolids(s: { rings?: number[][]; posts?: number[]; bumps?: number[] }): void {
    const area = (r: number[]) => { let a = 0; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) a += r[j] * r[i + 1] - r[i] * r[j + 1]; return a; };
    const rings = (s.rings ?? []).filter((r) => r.length >= 6 && Math.abs(area(r)) > 1e-4).map((r) => { if (area(r) > 0) return r; const o: number[] = []; for (let i = r.length - 2; i >= 0; i -= 2) o.push(r[i], r[i + 1]); return o; });
    if (rings.length) {
      const n = this.ringOff.length, off = new Uint32Array(n + rings.length), xz = new Float32Array(this.xz.length + rings.reduce((k, r) => k + r.length, 0)); off.set(this.ringOff); xz.set(this.xz); this.low = Math.min(this.low, n - 1);
      let o = this.xz.length; rings.forEach((r, i) => { xz.set(r, o); o += r.length; off[n + i] = o / 2; }); this.ringOff = off; this.xz = xz;
    }
    if (s.posts?.length) { const p = new Float32Array(this.posts.length + s.posts.length); p.set(this.posts); p.set(s.posts, this.posts.length); this.posts = p; }
    if (rings.length || s.posts?.length) this.gridSolids();
    if (s.bumps?.length) { const b = new Float32Array(this.bumps.length + s.bumps.length); b.set(this.bumps); b.set(s.bumps, this.bumps.length); this.bumps = b; this.gridBumps(); }
  }
  /** People's changes to the map (city/edits.ts): what they put there stops a car, what they took away does not any more, and fares wait where they moved them. Once. */
  lay(e: Edits): void {
    const H = [...e.hide.things.map((t) => t.p), ...e.hide.trees.map((t) => [t]), ...e.hide.lamps.map((l) => [[l[0], l[1]] as [number, number]])]; let gone = false;
    const to = (p: [number, number][], x: number, z: number) => { let d = 1e9; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[Math.min(i + 1, p.length - 1)], dx = b[0] - a[0], dz = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1))); d = Math.min(d, Math.hypot(a[0] + dx * t - x, a[1] + dz * t - z)); } return d; };
    const within = (p: [number, number][], x: number, z: number) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i][1] > z !== p[j][1] > z && x < ((p[j][0] - p[i][0]) * (z - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
    for (const p of H) {
      const x0 = Math.min(...p.map((q) => q[0])) - 1.5, x1 = Math.max(...p.map((q) => q[0])) + 1.5, z0 = Math.min(...p.map((q) => q[1])) - 1.5, z1 = Math.max(...p.map((q) => q[1])) + 1.5, P = this.posts;
      // (their numbers must stay: they are put away in the far corner of the fields)
      for (let i = 0; i < P.length; i += 3) if (P[i] > x0 && P[i] < x1 && P[i + 1] > z0 && P[i + 1] < z1 && to(p, P[i], P[i + 1]) < 0.7) { P[i] = this.fx0; P[i + 1] = this.fz0; P[i + 2] = 0.01; gone = true; }
      for (let r = Math.max(0, this.low); r < this.ringOff.length - 1; r++) { const o = r * 4, B = this.box; if (B[o] < x0 || B[o + 2] > x1 || B[o + 1] < z0 || B[o + 3] > z1) continue; const x = (B[o] + B[o + 2]) / 2, z = (B[o + 1] + B[o + 3]) / 2; if (to(p, x, z) > 0.9 && !(p.length > 2 && within(p, x, z))) continue; for (let i = this.ringOff[r]; i < this.ringOff[r + 1]; i++) { this.xz[i * 2] = this.fx0; this.xz[i * 2 + 1] = this.fz0; } gone = true; }
    }
    const s = solidsOf(e); if (s.rings.length || s.posts.length) this.addSolids(s); else if (gone) this.gridSolids();
    for (const m of e.stops) { const p = this.pois.find((q) => q.kind === 'stop' && Math.abs(q.x - m.from[0]) < 0.06 && Math.abs(q.z - m.from[1]) < 0.06); if (p) { p.x = m.to[0]; p.z = m.to[1]; p.y = this.height(p.x, p.z); } }
  }
  /** Finer ground: heights in cm every half metre in some tiles (city/below.ts), and what lies below the streets. Once, before anything asks for a height. */
  addGround(s: StepsJson | null, tiles: ArrayBuffer | null, ways: Way[] | null): void {
    if (s && tiles) {
      const t = (this.fineAt = new Int32Array(this.tx * this.tz).fill(-1)); this.fine = new Int16Array(tiles); if (this.fine.length !== s.tiles.length * NODES * NODES) throw new Error('steps.bin.gz does not go with steps.json');
      s.tiles.forEach(([i, j], k) => { if (i >= 0 && j >= 0 && i < this.tx && j < this.tz) t[j * this.tx + i] = k * NODES * NODES; });
      const rings = s.walls.flatMap((w) => (w.solid === false ? [] : lineRings(w.p, (w.w ?? 0.5) / 2))); if (rings.length) this.addSolids({ rings });
    }
    if (ways?.length) { this.below = new Below(ways); const n = this.ringOff.length - 1; this.addSolids({ rings: this.below.rings() }); this.deep = [n, this.ringOff.length - 1]; }
  }
  fine: Int16Array | null = null; below: Below | null = null; private fineAt: Int32Array | null = null; private readonly tx: number; private readonly tz: number;
  /** the walls below the streets, numbers of their rings; underground is set round collide() by collision.ts */
  private deep = [-1, -1]; underground = false;
  get finer(): boolean { return !!this.fine || !!this.below; }
  /** Is there finer ground, or a way down, here? */
  finerAt(x: number, z: number): boolean { if (this.fineAt) { const i = (x - this.fx0) / TILE, j = (z - this.fz0) / TILE; if (i >= 0 && j >= 0 && i < this.tx && j < this.tz && this.fineAt[(j | 0) * this.tx + (i | 0)] >= 0) return true; } if (this.below) for (const w of this.below.ways) { const b = w.hole; if (x > b[0] - 1 && x < b[2] + 1 && z > b[1] - 1 && z < b[3] + 1) return true; } return false; }
  /** Does any lie in this box? */
  finerNear(x0: number, z0: number, x1: number, z1: number): boolean {
    if (this.fineAt) { const c = (v: number, n: number) => Math.min(n - 1, Math.max(0, Math.floor(v / TILE))), i1 = c(x1 - this.fx0, this.tx), j1 = c(z1 - this.fz0, this.tz); for (let j = c(z0 - this.fz0, this.tz); j <= j1; j++) for (let i = c(x0 - this.fx0, this.tx); i <= i1; i++) if (this.fineAt[j * this.tx + i] >= 0) return true; }
    if (this.below) for (const w of this.below.ways) { const b = w.hole; if (x1 > b[0] - 1 && x0 < b[2] + 1 && z1 > b[1] - 1 && z0 < b[3] + 1) return true; } return false;
  }
  /** For the mesh (city/below.ts): how long an edge may be, dm, in cells of 1 m: half a metre where the ground breaks (walls, the rims of the ways down), as long as the
   *  ground's bend allows elsewhere in the finer tiles, and never growing faster than 0.4 m a metre. 0: as it likes. */
  sizes(): { f: Uint8Array; w: number; h: number; x0: number; z0: number } {
    const w = this.w1, h = this.h1, f = new Uint8Array(w * h), F = this.fine, X = this.fx0, Z = this.fz0, on = new Uint8Array(this.tx * this.tz), least = (x: number, z: number, v: number) => { const i = (x - X) | 0, j = (z - Z) | 0; if (i >= 0 && j >= 0 && i < w && j < h) { const k = j * w + i; if (v < f[k]) f[k] = v; } };
    const mark = (x: number, z: number) => { const i = ((x - X) / TILE) | 0, j = ((z - Z) / TILE) | 0; for (let b = Math.max(0, j - 1); b <= Math.min(this.tz - 1, j + 1); b++) for (let a = Math.max(0, i - 1); a <= Math.min(this.tx - 1, i + 1); a++) on[b * this.tx + a] = 1; };
    if (this.fineAt) for (let c = 0; c < this.fineAt.length; c++) if (this.fineAt[c] >= 0) mark(X + ((c % this.tx) + 0.5) * TILE, Z + (((c / this.tx) | 0) + 0.5) * TILE);
    const rim = (go: (x: number, z: number) => void) => { if (this.below) for (const q of this.below.ways) q.open.forEach((a, i) => { const b = q.open[(i + 1) % q.open.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let s = 0; s <= L; s += 0.5) go(a[0] + ((b[0] - a[0]) * s) / L, a[1] + ((b[1] - a[1]) * s) / L); }); }; rim(mark);
    const cells = (back: boolean, go: (k: number) => void) => { for (let n = 0; n < h; n++) { const j = back ? h - 1 - n : n, t = ((j / TILE) | 0) * this.tx; for (let m = 0; m < this.tx; m++) { const c = back ? this.tx - 1 - m : m; if (!on[t + c]) continue; const i0 = c * TILE, i1 = Math.min(w, i0 + TILE); if (back) for (let i = i1 - 1; i >= i0; i--) go(j * w + i); else for (let i = i0; i < i1; i++) go(j * w + i); } } };
    cells(false, (k) => { f[k] = 80; }); rim((x, z) => least(x, z, 5));
    if (F && this.fineAt) for (let c = 0; c < this.fineAt.length; c++) {
      const o = this.fineAt[c]; if (o < 0) continue; const x0 = X + (c % this.tx) * TILE, z0 = Z + ((c / this.tx) | 0) * TILE;
      for (let j = 2; j < NODES - 2; j++) for (let i = 2; i < NODES - 2; i++) { const k = o + j * NODES + i, near = Math.max(Math.abs(F[k + 1] + F[k - 1] - 2 * F[k]), Math.abs(F[k + NODES] + F[k - NODES] - 2 * F[k])); if (near > 14) { least(x0 + i * 0.5, z0 + j * 0.5, 5); continue; } const wide = Math.max(Math.abs(F[k + 2] + F[k - 2] - 2 * F[k]), Math.abs(F[k + 2 * NODES] + F[k - 2 * NODES] - 2 * F[k])); if (wide > 6) least(x0 + i * 0.5, z0 + j * 0.5, Math.max(9, Math.sqrt(48 / wide) * 10)); }
    }
    const pass = (back: boolean) => { const s = back ? -1 : 1; cells(back, (k) => { const i = k % w; let v = f[k]; const t = (q: number, d: number) => { const u = f[q]; if (u && u + d < v) v = u + d; }; if (i - s >= 0 && i - s < w) t(k - s, 4); const r = k - s * w; if (r >= 0 && r < f.length) { t(r, 4); if (i > 0) t(r - 1, 6); if (i < w - 1) t(r + 1, 6); } f[k] = v; }); }; pass(false); pass(true);
    return { f, w, h, x0: X, z0: Z };
  }
  /** The lowest finer ground, or way below the streets, in a box; 1e9 where there is none. */
  lowest(x0: number, z0: number, x1: number, z1: number): number {
    let y = 1e9; if (this.fineAt) for (let c = 0; c < this.fineAt.length; c++) { const o = this.fineAt[c], x = this.fx0 + (c % this.tx) * TILE, z = this.fz0 + ((c / this.tx) | 0) * TILE; if (o < 0 || x > x1 || x + TILE < x0 || z > z1 || z + TILE < z0) continue; for (let k = o; k < o + NODES * NODES; k += 3) y = Math.min(y, this.fine![k] * 0.01); }
    if (this.below) for (const w of this.below.ways) if (w.box[0] < x1 && w.box[2] > x0 && w.box[1] < z1 && w.box[3] > z0) for (const f of w.floor) for (const p of f.line) y = Math.min(y, p[2]); return y;
  }
  /** Is a car at height y down in one of the ways below? (over the hole itself always) */
  isBelow(x: number, y: number, z: number): boolean { const f = this.below ? this.below.floor(x, z) : NaN; return f === f && (this.below!.open(x, z) || y < this.height(x, z) - 1.2); }
  /** Down there and with a roof overhead. */
  covered(x: number, y: number, z: number): boolean { return !!this.below && this.below.ceiling(x, z) < 1e8 && this.isBelow(x, y - 0.4, z); }
  /** By how much the finer ground differs from the field: what was baked onto the field goes up or down by this. */
  shift(x: number, z: number): number { return this.fine && this.finerAt(x, z) ? this.base(x, z) - this.coarse(x, z) : 0; }
  /** The ground's slope, metres a metre along x and along z. Beside a wall it is that of the side one stands on. */
  slope(x: number, z: number, o: { dx: number; dz: number }): void {
    if (!this.finer || !this.finerAt(x, z)) { const e = 1.2; o.dx = (this.base(x + e, z) - this.base(x - e, z)) / (2 * e); o.dz = (this.base(x, z + e) - this.base(x, z - e)) / (2 * e); return; }
    const e = 0.7, y = this.base(x, z), a = this.base(x + e, z) - y, b = y - this.base(x - e, z), c = this.base(x, z + e) - y, d = y - this.base(x, z - e); o.dx = (Math.abs(a - b) < 0.25 ? (a + b) / 2 : Math.abs(a) < Math.abs(b) ? a : b) / e; o.dz = (Math.abs(c - d) < 0.25 ? (c + d) / 2 : Math.abs(c) < Math.abs(d) ? c : d) / e;
  }
  private cx(x: number) { const i = Math.floor((x - this.fx0) / CELL); return i < 0 ? 0 : i >= this.gx ? this.gx - 1 : i; }
  private cz(z: number) { const j = Math.floor((z - this.fz0) / CELL); return j < 0 ? 0 : j >= this.gz ? this.gz - 1 : j; }

  /** Ground without the kerb step. */
  base(x: number, z: number): number {
    if (this.fineAt) {
      const i = (x - this.fx0) / TILE, j = (z - this.fz0) / TILE;
      if (i >= 0 && j >= 0 && i < this.tx && j < this.tz) { const o = this.fineAt[(j | 0) * this.tx + (i | 0)]; if (o >= 0) { const u = (i - (i | 0)) * (NODES - 1), v = (j - (j | 0)) * (NODES - 1), p = u | 0, q = v | 0, a = u - p, b = v - q, k = o + q * NODES + p, F = this.fine!; return ((F[k] * (1 - a) + F[k + 1] * a) * (1 - b) + (F[k + NODES] * (1 - a) + F[k + NODES + 1] * a) * b) * 0.01; } }
    }
    return this.coarse(x, z);
  }
  private coarse(x: number, z: number): number {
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
  /** refY: the asker's own height: under a street, on the floor below, that floor is the ground. */
  ground(x: number, z: number, refY: number, out: Ground): Ground {
    if (this.below) {
      const y = this.below.floor(x, z);
      if (y === y && (this.below.open(x, z) || refY < this.height(x, z) - 1.2)) {
        const e = 0.8, F = this.below, s = (a: number, b: number) => (a === a && b === b ? (a - b) / (2 * e) : a === a ? (a - y) / e : b === b ? (y - b) / e : 0), dx = s(F.floor(x + e, z), F.floor(x - e, z)), dz = s(F.floor(x, z + e), F.floor(x, z - e)), l = 1 / Math.sqrt(dx * dx + dz * dz + 1);
        out.y = y; out.surface = 1 as Surface; out.nx = -dx * l; out.ny = l; out.nz = -dz * l; return out;
      }
    }
    out.y = this.height(x, z); out.surface = this.surface(x, z);
    const e = 1.2, c = this.cz(z) * this.gx + this.cx(x), g = this.tilt; this.slope(x, z, g); let dx = g.dx, dz = g.dz;
    if (this.bStart[c] !== this.bStart[c + 1]) { dx += (this.bump(x + e, z) - this.bump(x - e, z)) / (2 * e); dz += (this.bump(x, z + e) - this.bump(x, z - e)) / (2 * e); }
    const l = 1 / Math.sqrt(dx * dx + dz * dz + 1);
    out.nx = -dx * l; out.ny = l; out.nz = -dz * l; return out;
  }

  private readonly tilt = { dx: 0, dz: 0 };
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
    let inside = false; const P = this.xz, a = this.ringOff[r], e = this.ringOff[r + 1], row = this.rowAt[r];
    if (row >= 0) {
      const w = row + Math.floor((z - B[b + 1]) / ROW);
      for (let k = this.rowStart[w]; k < this.rowStart[w + 1]; k++) { const i = this.rowItem[k], j = i > a ? i - 1 : e - 1, zi = P[i * 2 + 1], zj = P[j * 2 + 1]; if ((zi > z) !== (zj > z) && x < ((P[j * 2] - P[i * 2]) * (z - zi)) / (zj - zi) + P[i * 2]) inside = !inside; }
      return inside;
    }
    for (let i = a, j = e - 1; i < e; j = i++) { const zi = P[i * 2 + 1], zj = P[j * 2 + 1]; if ((zi > z) !== (zj > z) && x < ((P[j * 2] - P[i * 2]) * (z - zi)) / (zj - zi) + P[i * 2]) inside = !inside; }
    return inside;
  }
  /** Inside a building or wall. */
  inSolid(x: number, z: number): boolean {
    const c = this.cz(z) * this.gx + this.cx(x);
    for (let k = this.rStart[c]; k < this.rStart[c + 1]; k++) { const r = this.rItem[k]; if ((r < this.own[0] || r >= this.own[1]) && (r < this.deep[0] || r >= this.deep[1]) && this.inRing(r, x, z)) return true; }
    return false;
  }
  blocked(x: number, z: number, r: number): boolean {
    if (this.inSolid(x, z)) return true;
    const P = this.xz, i0 = this.cx(x - r), i1 = this.cx(x + r), j0 = this.cz(z - r), j1 = this.cz(z + r);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const c = j * this.gx + i;
      for (let k = this.sStart[c]; k < this.sStart[c + 1]; k++) {
        const v = this.sItem[k], q = this.sRing[k]; if (q >= this.own[0] && q < this.own[1] || q >= this.deep[0] && q < this.deep[1]) continue;
        const n = v + 1 < this.ringOff[q + 1] ? v + 1 : this.ringOff[q], ax = P[v * 2], az = P[v * 2 + 1], dx = P[n * 2] - ax, dz = P[n * 2 + 1] - az;
        let t = ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz + 1e-9); t = t < 0 ? 0 : t > 1 ? 1 : t;
        const ex = x - ax - dx * t, ez = z - az - dz * t; if (ex * ex + ez * ez < r * r) return true;
      }
      for (let k = this.pStart[c]; k < this.pStart[c + 1]; k++) { const p = this.pItem[k]; if (p >= this.own[2] && p < this.own[3]) continue; const q = this.posts, ex = x - q[p], ez = z - q[p + 1], s = r + q[p + 2]; if (ex * ex + ez * ez < s * s) return true; }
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
    const tick = (this.tick = (this.tick + 1) >>> 0 || 1), st = this.stamp, met = this.met, mine = this.forPlayer, o0 = mine ? 0 : this.own[0], o1 = mine ? 0 : this.own[1], o2 = mine ? 0 : this.own[2], o3 = mine ? 0 : this.own[3], down = this.underground, d0 = this.deep[0], d1 = this.deep[1];   // below the street its walls alone count
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const c = j * this.gx + i;
      // corners (and the middles of the sides) of the box inside a solid: out through the nearest wall
      for (let k = this.rStart[c]; k < this.rStart[c + 1]; k++) {
        const r = this.rItem[k], b = r * 4; if (st[r] === tick || (r >= o0 && r < o1) || (r >= d0 && r < d1) !== down) continue; st[r] = tick;
        if (x + R < this.box[b] || x - R > this.box[b + 2] || z + R < this.box[b + 1] || z - R > this.box[b + 3]) continue;
        for (let q = 0; q < 8; q++) {
          const a = q < 4 ? (q & 1 ? hl : -hl) : q === 4 ? hl : q === 5 ? -hl : 0, s = q < 4 ? (q & 2 ? hw : -hw) : q === 6 ? hw : q === 7 ? -hw : 0;
          const px = x + fx * a + rx * s, pz = z + fz * a + rz * s; if (!this.inRing(r, px, pz)) continue;
          met[r] = tick; this.exit(r, px, pz, x, z);
        }
      }
      // corners of a solid inside the box: out through the nearest side of the box
      for (let k = this.sStart[c]; k < this.sStart[c + 1]; k++) {
        const v = this.sItem[k], dx = P[v * 2] - x, dz = P[v * 2 + 1] - z; if (dx * dx + dz * dz > R * R) continue; const r = this.sRing[k]; if ((r >= o0 && r < o1) || (r >= d0 && r < d1) !== down) continue;
        const a = dx * fx + dz * fz, s = dx * rx + dz * rz, da = hl - Math.abs(a), ds = hw - Math.abs(s); if (da <= 0 || ds <= 0) continue;
        met[r] = tick;
        if (da < ds) { const g = a > 0 ? -1 : 1; this.add(fx * g, fz * g, da, P[v * 2], P[v * 2 + 1]); } else { const g = s > 0 ? -1 : 1; this.add(rx * g, rz * g, ds, P[v * 2], P[v * 2 + 1]); }
      }
      for (let k = this.pStart[c]; k < this.pStart[c + 1]; k++) {
        const p = this.pItem[k]; if (down || (p >= o2 && p < o3)) continue; const q = this.posts, pr = q[p + 2], dx = q[p] - x, dz = q[p + 1] - z, a = dx * fx + dz * fz, s = dx * rx + dz * rz;
        const ca = a < -hl ? -hl : a > hl ? hl : a, cs = s < -hw ? -hw : s > hw ? hw : s, ea = a - ca, es = s - cs, d = Math.hypot(ea, es); if (d >= pr) continue;
        if (d > 1e-5) this.add(-(fx * ea + rx * es) / d, -(fz * ea + rz * es) / d, pr - d, x + fx * ca + rx * cs, z + fz * ca + rz * cs);
        else { const da = hl - Math.abs(a), ds = hw - Math.abs(s); if (da < ds) { const g = a > 0 ? -1 : 1; this.add(fx * g, fz * g, da + pr, q[p], q[p + 1]); } else { const g = s > 0 ? -1 : 1; this.add(rx * g, rz * g, ds + pr, q[p], q[p + 1]); } }
      }
    }
    // a thin wall right across the box, of a ring that has not been met in another way
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) for (let c = j * this.gx + i, k = this.sStart[c]; k < this.sStart[c + 1]; k++) {
      const v = this.sItem[k], r = this.sRing[k]; if (met[r] === tick || (r >= o0 && r < o1) || (r >= d0 && r < d1) !== down) continue;
      const n = v + 1 < this.ringOff[r + 1] ? v + 1 : this.ringOff[r], ax = P[v * 2] - x, az = P[v * 2 + 1] - z, bx = P[n * 2] - x, bz = P[n * 2 + 1] - z;
      const a0 = ax * fx + az * fz, u0 = ax * rx + az * rz, a1 = bx * fx + bz * fz, u1 = bx * rx + bz * rz; if ((a0 > hl && a1 > hl) || (a0 < -hl && a1 < -hl) || (u0 > hw && u1 > hw) || (u0 < -hw && u1 < -hw)) continue;
      const da = a1 - a0, du = u1 - u0; let t0 = 0, t1 = 1;                                    // clip to the box
      if (Math.abs(da) > 1e-9) { const p = (-hl - a0) / da, q = (hl - a0) / da; t0 = Math.max(t0, Math.min(p, q)); t1 = Math.min(t1, Math.max(p, q)); }
      if (Math.abs(du) > 1e-9) { const p = (-hw - u0) / du, q = (hw - u0) / du; t0 = Math.max(t0, Math.min(p, q)); t1 = Math.min(t1, Math.max(p, q)); }
      if (t0 >= t1) continue;
      const L = Math.hypot(bx - ax, bz - az), nx = (bz - az) / L, nz = -(bx - ax) / L, dist = -(ax * nx + az * nz); if (dist < 0) continue;     // of the box's middle, + outside
      const depth = hl * Math.abs(nx * fx + nz * fz) + hw * Math.abs(nx * rx + nz * rz) - dist, t = (t0 + t1) / 2;
      if (depth > 0) this.add(nx, nz, depth, x + ax + (bx - ax) * t, z + az + (bz - az) * t);
    }
    return this.cN;
  }
  /** The shortest way out of ring r for a point in it, among walls that face the box's middle if there are such. */
  private exit(r: number, px: number, pz: number, bx: number, bz: number) {
    const P = this.xz, s0 = this.ringOff[r], s1 = this.ringOff[r + 1]; let best = 1e9, nx = 0, nz = 0, qx = 0, qz = 0;
    // first the walls in the cells round about; all of them only if none of those is near enough to be sure
    const NEAR = 5, few = s1 - s0 > LONG, i1 = this.cx(px + NEAR), j1 = this.cz(pz + NEAR); let i = this.cx(px - NEAR), j = this.cz(pz - NEAR), c = few ? j * this.gx + i : 0, k = few ? this.sStart[c] : s0, end = few ? this.sStart[c + 1] : s1, all = !few; const i0 = i;
    for (;;) {
      if (k >= end) {
        if (all) break;
        if (i < i1) i++; else if (j < j1) { i = i0; j++; } else { if (best < NEAR) break; all = true; k = s0; end = s1; continue; }
        c = j * this.gx + i; k = this.sStart[c]; end = this.sStart[c + 1]; continue;
      }
      let v = k; if (!all) { v = this.sItem[k]; if (this.sRing[k] !== r) { k++; continue; } } k++;
      const n = v + 1 < s1 ? v + 1 : s0, ax = P[v * 2], az = P[v * 2 + 1], dx = P[n * 2] - ax, dz = P[n * 2 + 1] - az, L = Math.hypot(dx, dz); if (L < 1e-4) continue;
      const mx = dz / L, mz = -dx / L;                      // outward: rings run so that the inside is on the left in (x, z)
      let t = ((px - ax) * dx + (pz - az) * dz) / (L * L); t = t < 0 ? 0 : t > 1 ? 1 : t;
      const cx = ax + dx * t, cz = az + dz * t; let d = Math.hypot(px - cx, pz - cz);
      if ((bx - ax) * mx + (bz - az) * mz < 0) d += 3;      // the box did not come through this wall
      // two walls that share the nearest corner: the one the point lies deeper behind
      if (d < best - 1e-6 || (d < best + 1e-6 && (cx - px) * mx + (cz - pz) * mz > (qx - px) * nx + (qz - pz) * nz)) { best = d; nx = mx; nz = mz; qx = cx; qz = cz; }
    }
    if (best < 1e8) this.add(nx, nz, Math.max((qx - px) * nx + (qz - pz) * nz, 0.001), qx, qz);
  }

  sightBlocked(x0: number, z0: number, x1: number, z1: number): boolean {
    const P = this.xz, dx = x1 - x0, dz = z1 - z0; let i = this.cx(x0), j = this.cz(z0); const ie = this.cx(x1), je = this.cz(z1), si = dx > 0 ? 1 : -1, sj = dz > 0 ? 1 : -1;
    const tdx = dx ? CELL / Math.abs(dx) : 1e9, tdz = dz ? CELL / Math.abs(dz) : 1e9;
    let tx = dx ? ((i + (dx > 0 ? 1 : 0)) * CELL + this.fx0 - x0) / dx : 1e9, tz = dz ? ((j + (dz > 0 ? 1 : 0)) * CELL + this.fz0 - z0) / dz : 1e9;
    for (let guard = 0; guard < 1200; guard++) {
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
