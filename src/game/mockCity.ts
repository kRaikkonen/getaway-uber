// A small stand-in for the real city: Salt Lake's grid in boxes. Same contract, no files. Tests and dev/game.html use it.
import type { CityQuery, Contact, Ground, NearRoad, Poi, PoiKind, RoadEdge, RoadGraph, RoadNode, Surface } from '../core/types.ts';
import { Rng, headingOf } from '../core/math.ts';

interface Box { x0: number; z0: number; x1: number; z1: number }
const CELL = 50;
export class MockCity implements CityQuery {
  bounds: { x0: number; z0: number; x1: number; z1: number }; graph: RoadGraph; pois: Poi[] = []; boxes: Box[] = []; parks: Box[] = [];
  private grid: Box[][] = []; private gw = 0; private gh = 0; private roads: Box[] = []; private alleys: Box[] = [];
  constructor(cols = 10, rows = 7, block = 200, seed = 7) {
    const rng = new Rng(seed), nodes: RoadNode[] = [], edges: RoadEdge[] = [], X = (i: number) => (i - cols / 2) * block, Z = (j: number) => (j - rows / 2) * block;
    this.bounds = { x0: X(0) - 60, z0: Z(0) - 60, x1: X(cols) + 60, z1: Z(rows) + 60 };
    const at = new Map<string, number>();
    const node = (x: number, z: number) => { const k = `${x.toFixed(1)},${z.toFixed(1)}`; let id = at.get(k); if (id === undefined) { id = nodes.length; at.set(k, id); nodes.push({ id, x, y: this.height(x, z), z, edges: [] }); } return id; };
    const edge = (a: number, b: number, width: number, lanes: number, kind: string, surface: number, name: string) => { const A = nodes[a], B = nodes[b], id = edges.length; edges.push({ id, a, b, len: Math.hypot(B.x - A.x, B.z - A.z), width, lanes, oneway: false, kind, name, surface: surface as Surface, pts: [A.x, A.z, B.x, B.z] }); A.edges.push(id); B.edges.push(id); };
    const wide = (k: number) => k % 2 === 0;
    const alleyAt = new Set<string>(); for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) if (rng.next() < 0.45) alleyAt.add(`${i},${j}`);
    for (let j = 0; j <= rows; j++) for (let i = 0; i < cols; i++) { // streets running east
      const w = wide(j) ? 24 : 15, mid = alleyAt.has(`${i},${j}`) || alleyAt.has(`${i},${j - 1}`), a = node(X(i), Z(j)), b = node(X(i + 1), Z(j)), nm = `${j + 1}00 South`, k = wide(j) ? 'primary' : 'residential', l = wide(j) ? 4 : 2;
      if (mid) { const m = node(X(i) + block / 2, Z(j)); edge(a, m, w, l, k, 1, nm); edge(m, b, w, l, k, 1, nm); } else edge(a, b, w, l, k, 1, nm);
    }
    for (let i = 0; i <= cols; i++) for (let j = 0; j < rows; j++) edge(node(X(i), Z(j)), node(X(i), Z(j + 1)), wide(i) ? 24 : 15, wide(i) ? 4 : 2, wide(i) ? 'secondary' : 'residential', 1, `${i + 1}00 East`);
    for (const k of alleyAt) { const [i, j] = k.split(',').map(Number); edge(node(X(i) + block / 2, Z(j)), node(X(i) + block / 2, Z(j + 1)), 6, 1, 'alley', 2, ''); }
    this.graph = { nodes, edges };
    for (const e of edges) { const A = nodes[e.a], B = nodes[e.b], h = e.width / 2; (e.kind === 'alley' ? this.alleys : this.roads).push({ x0: Math.min(A.x, B.x) - h, z0: Math.min(A.z, B.z) - h, x1: Math.max(A.x, B.x) + h, z1: Math.max(A.z, B.z) + h }); }
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { // buildings and parks
      const x0 = X(i) + 17, x1 = X(i + 1) - 17, z0 = Z(j) + 17, z1 = Z(j + 1) - 17, al = alleyAt.has(`${i},${j}`);
      if (rng.next() < 0.12) { this.parks.push({ x0, z0, x1, z1 }); for (let k = 0; k < 9; k++) { const tx = rng.range(x0 + 6, x1 - 6), tz = rng.range(z0 + 6, z1 - 6); if (Math.abs(tx - (x0 + x1) / 2) > 7) this.boxes.push({ x0: tx - 0.3, z0: tz - 0.3, x1: tx + 0.3, z1: tz + 0.3 }); } continue; }
      const n = 3; for (let c = 0; c < 2; c++) for (let r = 0; r < n; r++) {
        const mid = (x0 + x1) / 2, ax = c ? mid + (al ? 5 : 2) : x0, bx = c ? x1 : mid - (al ? 5 : 2), h = (z1 - z0) / n, az = z0 + r * h, bz = az + h - (rng.next() < 0.5 ? 9 : 0);
        this.boxes.push({ x0: ax + rng.range(0, 5), z0: az + rng.range(0, 2), x1: bx - rng.range(0, 5), z1: bz });
      }
    }
    const b = this.bounds, W = 4; this.boxes.push({ x0: b.x0 - W, z0: b.z0 - W, x1: b.x1 + W, z1: b.z0 }, { x0: b.x0 - W, z0: b.z1, x1: b.x1 + W, z1: b.z1 + W }, { x0: b.x0 - W, z0: b.z0, x1: b.x0, z1: b.z1 }, { x0: b.x1, z0: b.z0, x1: b.x1 + W, z1: b.z1 });
    this.gw = Math.ceil((b.x1 - b.x0 + 20) / CELL) + 1; this.gh = Math.ceil((b.z1 - b.z0 + 20) / CELL) + 1; this.grid = Array.from({ length: this.gw * this.gh }, () => []);
    for (const q of this.boxes) for (let j = this.cz(q.z0); j <= this.cz(q.z1); j++) for (let i = this.cx(q.x0); i <= this.cx(q.x1); i++) this.grid[i + j * this.gw].push(q);
    const poi = (kind: PoiKind, name: string, x: number, z: number, heading: number, r: number) => this.pois.push({ id: this.pois.length, kind, name, x, y: this.height(x, z), z, heading, r });
    const side = (e: RoadEdge, t: number, off: number): [number, number, number] => { const A = nodes[e.a], B = nodes[e.b], dx = (B.x - A.x) / e.len, dz = (B.z - A.z) / e.len; return [A.x + (B.x - A.x) * t - dz * off, A.z + (B.z - A.z) * t + dx * off, headingOf(dx, dz)]; };
    const streets = edges.filter((e) => e.kind !== 'alley'), main = streets.filter((e) => e.width > 20);
    const spread = (kind: PoiKind, names: string[], from: RoadEdge[], off: (e: RoadEdge) => number, r: number, t = 0.5) => names.forEach((nm, i) => {
      let best = from[0], bd = -1; for (let k = 0; k < 40; k++) { const e = rng.pick(from), [x, z] = side(e, t, 0); let d = 1e9; for (const p of this.pois) d = Math.min(d, Math.hypot(p.x - x, p.z - z) * (p.kind === kind ? 0.4 : 1)); if (d > bd) { bd = d; best = e; } } void i;
      const [x, z, h] = side(best, t, off(best)); poi(kind, nm, x, z, h, r);
    });
    spread('garage', ['城溪地下车库', '图书馆广场车库', '700 East 黑市车厂', '体育场撤离库'], streets, (e) => e.width / 2 - 3, 11);
    spread('fuel', ['State 加油站', '700 East 加油站', '南寺加油站', '1100 East 加油站', '1300 East 加油站'], streets, (e) => e.width / 2 - 3, 13);
    spread('hide', ['摄政街暗巷', '500 East 林荫巷', '900 East 小巷', '华盛顿广场后巷', '图书馆盲区', '校长环道'], edges.filter((e) => e.kind === 'alley'), () => 0, 12);
    spread('paint', ['300 East 地下喷漆', '1100 East 黑市喷漆'], streets, (e) => e.width / 2 - 3, 10);
    spread('impound', ['警方扣押场'], main, (e) => e.width / 2 - 3, 14);
    spread('breaker', Array.from({ length: 9 }, (_, i) => (i % 3 === 0 ? '水塔' : i % 3 === 1 ? '脚手架' : '广告牌')), main, (e) => e.width / 2 - 1.5, 5, 0.32);
    for (const e of streets) for (const t of [0.25, 0.75]) for (const s of [1, -1]) { const [x, z, h] = side(e, t, s * (e.width / 2 - 2.5)); poi('stop', e.name, x, z, s > 0 ? h : h + Math.PI, 9); }
  }
  private cx(x: number) { return Math.min(this.gw - 1, Math.max(0, Math.floor((x - this.bounds.x0 + 10) / CELL))); }
  private cz(z: number) { return Math.min(this.gh - 1, Math.max(0, Math.floor((z - this.bounds.z0 + 10) / CELL))); }
  height(x: number, z: number) { return 20 + x * 0.018 + 4 * Math.sin(x * 0.004) * Math.cos(z * 0.005); }
  ground(x: number, z: number, _r: number, out: Ground): Ground {
    out.y = this.height(x, z); const e = 0.5, dx = (this.height(x + e, z) - this.height(x - e, z)) / (2 * e), dz = (this.height(x, z + e) - this.height(x, z - e)) / (2 * e), l = Math.sqrt(1 + dx * dx + dz * dz);
    out.nx = -dx / l; out.ny = 1 / l; out.nz = -dz / l; out.surface = 5 as Surface;
    const i = this.near(this.roads, x, z); if (i) out.surface = 1 as Surface; else if (this.near(this.alleys, x, z)) out.surface = 2 as Surface; else if (this.near(this.parks, x, z)) out.surface = 4 as Surface;
    return out;
  }
  private near(a: Box[], x: number, z: number) { for (let i = 0; i < a.length; i++) { const b = a[i]; if (x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1) return true; } return false; }
  nearestRoad(x: number, z: number, max = 1e9): NearRoad | null {
    let best: NearRoad | null = null, bd = max;
    for (const e of this.graph.edges) { const p = e.pts, dx = p[2] - p[0], dz = p[3] - p[1], t = Math.min(1, Math.max(0, ((x - p[0]) * dx + (z - p[1]) * dz) / (e.len * e.len))), px = p[0] + dx * t, pz = p[1] + dz * t, d = Math.hypot(x - px, z - pz); if (d < bd) { bd = d; best = { edge: e.id, t, x: px, z: pz, dist: d, heading: headingOf(dx, dz), width: e.width }; } }
    return best;
  }
  blocked(x: number, z: number, r: number): boolean {
    for (let j = this.cz(z - r); j <= this.cz(z + r); j++) for (let i = this.cx(x - r); i <= this.cx(x + r); i++) for (const b of this.grid[i + j * this.gw]) { const dx = x - Math.min(b.x1, Math.max(b.x0, x)), dz = z - Math.min(b.z1, Math.max(b.z0, z)); if (dx * dx + dz * dz < r * r) return true; }
    return false;
  }
  collide(x: number, z: number, h: number, hl: number, hw: number, out: Contact[]): number {
    const fx = Math.sin(h), fz = -Math.cos(h), ex = Math.abs(fx) * hl + Math.abs(fz) * hw, ez = Math.abs(fz) * hl + Math.abs(fx) * hw; let n = 0;
    for (let j = this.cz(z - ez); j <= this.cz(z + ez); j++) for (let i = this.cx(x - ex); i <= this.cx(x + ex); i++) for (const b of this.grid[i + j * this.gw]) {
      if (x + ex < b.x0 || x - ex > b.x1 || z + ez < b.z0 || z - ez > b.z1 || n >= out.length) continue;
      const bx = (b.x0 + b.x1) / 2, bz = (b.z0 + b.z1) / 2, hx = (b.x1 - b.x0) / 2, hz = (b.z1 - b.z0) / 2, dx = x - bx, dz = z - bz;
      let best = 1e9, nx = 0, nz = 0, d = ex + hx - Math.abs(dx); if (d < best) { best = d; nx = Math.sign(dx) || 1; nz = 0; }
      d = ez + hz - Math.abs(dz); if (d < best) { best = d; nx = 0; nz = Math.sign(dz) || 1; }
      let s = dx * fx + dz * fz; d = hl + hx * Math.abs(fx) + hz * Math.abs(fz) - Math.abs(s); if (d < best) { best = d; nx = fx * (Math.sign(s) || 1); nz = fz * (Math.sign(s) || 1); }
      s = dx * -fz + dz * fx; d = hw + hx * Math.abs(fz) + hz * Math.abs(fx) - Math.abs(s); if (d < best) { best = d; nx = -fz * (Math.sign(s) || 1); nz = fx * (Math.sign(s) || 1); }
      if (best <= 0) continue; let dup = false; for (let k = 0; k < n; k++) if (Math.abs(out[k].nx - nx) + Math.abs(out[k].nz - nz) < 0.05 && Math.abs(out[k].depth - best) < 0.02) dup = true; if (dup) continue;
      const c = out[n++]; c.nx = nx; c.nz = nz; c.depth = best; const p = fx * -nx + fz * -nz, q = -fz * -nx + fx * -nz;
      const sl = Math.abs(p) < 0.2 ? 0 : Math.sign(p) * hl, sw = Math.abs(q) < 0.2 ? 0 : Math.sign(q) * hw; c.x = Math.min(b.x1, Math.max(b.x0, x + fx * sl - fz * sw)); c.z = Math.min(b.z1, Math.max(b.z0, z + fz * sl + fx * sw));
    }
    for (let i = 1; i < n; i++) for (let j = i; j > 0 && out[j].depth > out[j - 1].depth; j--) { const t = out[j]; out[j] = out[j - 1]; out[j - 1] = t; }
    return n;
  }
  sightBlocked(x0: number, z0: number, x1: number, z1: number): boolean {
    const L = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(L / 20); let last: Box[] | null = null;
    for (let k = 0; k <= n; k++) { const x = x0 + ((x1 - x0) * k) / (n || 1), z = z0 + ((z1 - z0) * k) / (n || 1), c = this.grid[this.cx(x) + this.cz(z) * this.gw]; if (c === last) continue; last = c; for (const b of c) if (b.x1 - b.x0 > 2 && seg(b, x0, z0, x1, z1)) return true; }
    return false;
  }
}
function seg(b: Box, x0: number, z0: number, x1: number, z1: number) {
  let t0 = 0, t1 = 1; const dx = x1 - x0, dz = z1 - z0;
  for (let k = 0; k < 2; k++) { const o = k ? z0 : x0, d = k ? dz : dx, lo = k ? b.z0 : b.x0, hi = k ? b.z1 : b.x1; if (Math.abs(d) < 1e-9) { if (o < lo || o > hi) return false; continue; } let a = (lo - o) / d, c = (hi - o) / d; if (a > c) { const q = a; a = c; c = q; } t0 = Math.max(t0, a); t1 = Math.min(t1, c); if (t0 > t1) return false; }
  return true;
}
