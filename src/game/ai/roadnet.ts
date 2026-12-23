// The road graph as flat arrays: distances along edges, junction sizes, a grid to find the nearest road, and the driving line of a path.
import type { RoadGraph } from '../../core/types.ts';

export interface Loc { edge: number; s: number; lat: number; dist: number; x: number; z: number; dx: number; dz: number }   // s: from a; lat: + right of a->b
export interface Pt { x: number; z: number; dx: number; dz: number }
export const newLoc = (): Loc => ({ edge: -1, s: 0, lat: 0, dist: 1e9, x: 0, z: 0, dx: 0, dz: -1 });
const CELL = 48;

export class RoadNet {
  nodes: number; edges: number;
  nx: Float32Array; nz: Float32Array;
  a: Int32Array; b: Int32Array; len: Float32Array; width: Float32Array; lanes: Uint8Array; oneway: Uint8Array;
  /** 0 alley, 1 small street, 2 main road */ rank: Uint8Array;
  pStart: Int32Array; pts: Float32Array; cum: Float32Array;                    // points of edge e: pStart[e] .. pStart[e + 1]
  adjStart: Int32Array; adj: Int32Array;                                       // directed edges leaving a node: edge * 2 + (1 when b -> a)
  trimA: Float32Array; trimB: Float32Array;                                    // how far the junction reaches into the edge
  signal: Uint8Array;                                                          // nodes with traffic lights
  comp: Int32Array; mainComp = 0;                                              // connected parts of the network
  x0 = 1e9; z0 = 1e9; x1 = -1e9; z1 = -1e9;
  private gw = 0; private gh = 0; private gStart!: Int32Array; private gSeg!: Int32Array; private segEdge!: Int32Array;

  constructor(g: RoadGraph) {
    const N = (this.nodes = g.nodes.length), E = (this.edges = g.edges.length);
    const idx = new Map<number, number>(); g.nodes.forEach((n, i) => idx.set(n.id, i));
    this.nx = Float32Array.from(g.nodes, (n) => n.x); this.nz = Float32Array.from(g.nodes, (n) => n.z);
    this.a = Int32Array.from(g.edges, (e) => idx.get(e.a)!); this.b = Int32Array.from(g.edges, (e) => idx.get(e.b)!);
    this.width = Float32Array.from(g.edges, (e) => Math.max(4, e.width)); this.lanes = Uint8Array.from(g.edges, (e) => Math.max(1, e.lanes | 0)); this.oneway = Uint8Array.from(g.edges, (e) => (e.oneway ? 1 : 0));
    this.rank = Uint8Array.from(g.edges, (e) => (e.kind === 'alley' || e.kind === 'track' || e.kind === 'path' || (e.kind === 'service' && e.width < 7) ? 0 : /primary|secondary|trunk|motorway|tertiary/.test(e.kind) || e.width >= 14 ? 2 : 1));
    this.len = new Float32Array(E); this.pStart = new Int32Array(E + 1);
    let P = 0; for (let e = 0; e < E; e++) { this.pStart[e] = P; P += g.edges[e].pts.length / 2; } this.pStart[E] = P;
    this.pts = new Float32Array(P * 2); this.cum = new Float32Array(P); this.segEdge = new Int32Array(P);
    for (let e = 0; e < E; e++) {
      const q = g.edges[e].pts, o = this.pStart[e], n = q.length / 2;
      for (let i = 0; i < n; i++) {
        const x = (this.pts[(o + i) * 2] = q[i * 2]), z = (this.pts[(o + i) * 2 + 1] = q[i * 2 + 1]);
        this.segEdge[o + i] = e; this.cum[o + i] = i ? this.cum[o + i - 1] + Math.hypot(x - q[i * 2 - 2], z - q[i * 2 - 1]) : 0;
        if (x < this.x0) this.x0 = x; if (x > this.x1) this.x1 = x; if (z < this.z0) this.z0 = z; if (z > this.z1) this.z1 = z;
      }
      this.len[e] = Math.max(0.01, this.cum[o + n - 1]);
    }
    const deg = new Int32Array(N + 1); for (let e = 0; e < E; e++) { deg[this.a[e]]++; deg[this.b[e]]++; }
    this.adjStart = new Int32Array(N + 1); for (let i = 0; i < N; i++) this.adjStart[i + 1] = this.adjStart[i] + deg[i];
    const at = this.adjStart.slice(0, N); this.adj = new Int32Array(E * 2);
    for (let e = 0; e < E; e++) { this.adj[at[this.a[e]]++] = e * 2; this.adj[at[this.b[e]]++] = e * 2 + 1; }
    // junctions: half the widest road that crosses this one
    this.trimA = new Float32Array(E); this.trimB = new Float32Array(E); this.signal = new Uint8Array(N);
    const d0: Pt = { x: 0, z: 0, dx: 0, dz: 0 }, d1: Pt = { x: 0, z: 0, dx: 0, dz: 0 };
    for (let n = 0; n < N; n++) {
      let big = 0, arms = 0;
      for (let i = this.adjStart[n]; i < this.adjStart[n + 1]; i++) {
        const de = this.adj[i], e = de >> 1; let t = 1.5; this.end(de, d0);
        for (let j = this.adjStart[n]; j < this.adjStart[n + 1]; j++) if (j !== i) {
          this.end(this.adj[j], d1); const cross = Math.abs(d0.dx * d1.dz - d0.dz * d1.dx);
          if (cross > 0.35 || d0.dx * d1.dx + d0.dz * d1.dz > 0.5) t = Math.max(t, this.width[this.adj[j] >> 1] * 0.5 * Math.min(1.4, 1 / Math.max(0.5, cross)));
        }
        t = Math.min(t, this.len[e] * 0.45); if (de & 1) this.trimB[e] = t; else this.trimA[e] = t;
        arms++; if (this.rank[e] === 2) big++;
      }
      if (arms >= 3 && big >= 3) this.signal[n] = 1;
    }
    this.comp = new Int32Array(N).fill(-1); let best = 0; const stack: number[] = [];
    for (let s = 0, c = 0; s < N; s++) if (this.comp[s] < 0) {
      let size = 0; stack.push(s); this.comp[s] = c;
      while (stack.length) { const n = stack.pop()!; size++; for (let i = this.adjStart[n]; i < this.adjStart[n + 1]; i++) { const m = this.to(this.adj[i]); if (this.comp[m] < 0) { this.comp[m] = c; stack.push(m); } } }
      if (size > best) { best = size; this.mainComp = c; } c++;
    }
    this.grid();
  }
  from(de: number) { return de & 1 ? this.b[de >> 1] : this.a[de >> 1]; }
  to(de: number) { return de & 1 ? this.a[de >> 1] : this.b[de >> 1]; }
  /** Direction in which the directed edge leaves its node. */
  private end(de: number, out: Pt) { this.at(de, 2, out); }
  /** The centre line at distance s in the direction of travel, and that direction. */
  at(de: number, s: number, out: Pt): Pt {
    const e = de >> 1, back = de & 1, o = this.pStart[e], last = this.pStart[e + 1] - 1; let t = back ? this.len[e] - s : s;
    let i = o; while (i < last - 1 && this.cum[i + 1] < t) i++;
    const x = this.pts[i * 2], z = this.pts[i * 2 + 1], w = this.pts[i * 2 + 2], v = this.pts[i * 2 + 3], L = Math.max(1e-3, this.cum[i + 1] - this.cum[i]);
    const dx = (w - x) / L, dz = (v - z) / L; t -= this.cum[i];
    out.x = x + dx * t; out.z = z + dz * t; out.dx = back ? -dx : dx; out.dz = back ? -dz : dz; return out;
  }
  private grid() {
    this.x0 -= 1; this.z0 -= 1; this.gw = Math.ceil((this.x1 - this.x0) / CELL) + 1; this.gh = Math.ceil((this.z1 - this.z0) / CELL) + 1;
    const cells: number[][] = Array.from({ length: this.gw * this.gh }, () => []);
    for (let e = 0; e < this.edges; e++) for (let i = this.pStart[e]; i < this.pStart[e + 1] - 1; i++) {
      const x = this.pts[i * 2], z = this.pts[i * 2 + 1], w = this.pts[i * 2 + 2], v = this.pts[i * 2 + 3], n = Math.ceil(Math.hypot(w - x, v - z) / (CELL * 0.4)) + 1; let prev = -1;
      for (let k = 0; k <= n; k++) { const c = this.cell(x + ((w - x) * k) / n, z + ((v - z) * k) / n); if (c !== prev) { if (!cells[c].includes(i)) cells[c].push(i); prev = c; } }
    }
    this.gStart = new Int32Array(cells.length + 1); cells.forEach((c, i) => (this.gStart[i + 1] = this.gStart[i] + c.length)); this.gSeg = Int32Array.from(cells.flat());
  }
  private cell(x: number, z: number) { return Math.min(this.gw - 1, Math.max(0, ((x - this.x0) / CELL) | 0)) + this.gw * Math.min(this.gh - 1, Math.max(0, ((z - this.z0) / CELL) | 0)); }
  /** Nearest road. hx, hz: prefers roads along that direction. minRank: ignores lesser ones. */
  locate(x: number, z: number, out: Loc, hx = 0, hz = 0, minRank = 0): Loc {
    out.edge = -1; out.dist = 1e9; let best = 1e9;
    const cx = Math.min(this.gw - 1, Math.max(0, Math.floor((x - this.x0) / CELL))), cz = Math.min(this.gh - 1, Math.max(0, Math.floor((z - this.z0) / CELL)));
    for (let r = 0; r < 14; r++) {
      if (out.edge >= 0 && out.dist < (r - 1) * CELL) break;
      for (let j = cz - r; j <= cz + r; j++) {
        if (j < 0 || j >= this.gh) continue;
        const step = r === 0 || j === cz - r || j === cz + r ? 1 : 2 * r;
        for (let i = cx - r; i <= cx + r; i += step) {
          if (i < 0 || i >= this.gw) continue;
          const c = i + j * this.gw;
          for (let k = this.gStart[c]; k < this.gStart[c + 1]; k++) {
            const q = this.gSeg[k], e = this.segEdge[q]; if (this.rank[e] < minRank) continue;
            const ax = this.pts[q * 2], az = this.pts[q * 2 + 1]; let dx = this.pts[q * 2 + 2] - ax, dz = this.pts[q * 2 + 3] - az; const L = Math.hypot(dx, dz) || 1e-3; dx /= L; dz /= L;
            const t = Math.min(L, Math.max(0, (x - ax) * dx + (z - az) * dz)), px = ax + dx * t, pz = az + dz * t, d = Math.hypot(x - px, z - pz);
            const score = Math.max(0, d - this.width[e] * 0.3) + (hx || hz ? (1 - Math.abs(hx * dx + hz * dz)) * 10 : 0);
            if (score < best) { best = score; out.edge = e; out.s = this.cum[q] + t; out.dist = d; out.x = px; out.z = pz; out.dx = dx; out.dz = dz; out.lat = (x - px) * -dz + (z - pz) * dx; }
          }
        }
      }
    }
    return out;
  }
  /** Which directed edge continues most nearly straight on (-1: dead end). bias: 0 any road, 1 prefers main roads. */
  straightOn(de: number, bias = 0.3, wrongWay = false): number {
    const n = this.to(de), e = de >> 1; this.at(de, this.len[e] - 1, pa); let best = -1, bs = -9;
    for (let i = this.adjStart[n]; i < this.adjStart[n + 1]; i++) {
      const d2 = this.adj[i], f = d2 >> 1; if (f === e || (!wrongWay && this.oneway[f] && d2 & 1)) continue;
      this.at(d2, 3, pb); const s = pa.dx * pb.dx + pa.dz * pb.dz + this.rank[f] * bias * 0.5; if (s > bs) { bs = s; best = d2; }
    }
    return best;
  }
}
const pa: Pt = { x: 0, z: 0, dx: 0, dz: 0 }, pb: Pt = { x: 0, z: 0, dx: 0, dz: 0 };

/** The traffic lights: green for this heading at this time (seconds). Same phase for every reader. */
export function signalGreen(net: RoadNet, node: number, dx: number, dz: number, time: number): boolean {
  const ns = Math.abs(dz) > Math.abs(dx), t = (time + ((node * 7) % 26)) % 26;
  return ns ? t < 11 : t >= 13 && t < 24;
}

const MAXE = 128;
/** A route over directed edges with the driver's place on it. */
export class Path {
  de = new Int32Array(MAXE); n = 0; i = 0; s = 0; endS = 0; lat = 0;
  constructor(readonly net: RoadNet) {}
  get done() { return this.n === 0; }
  clear() { this.n = 0; this.i = 0; }
  /** Length still to go. */
  left() { let d = -this.s; for (let k = this.i; k < this.n; k++) d += k === this.n - 1 ? this.endS : this.net.len[this.de[k] >> 1]; return this.n ? d : 0; }
  /** Moves the place on the path to where the car is; false when the car is nowhere near it. */
  track(x: number, z: number): boolean {
    if (!this.n) return false; const net = this.net;
    let best = 1e9, bi = this.i, bs = this.s, bl = 0;
    for (let k = this.i; k < Math.min(this.n, this.i + 2); k++) {
      const de = this.de[k], e = de >> 1, back = de & 1, L = net.len[e], here = k === this.i;
      const lo = here ? this.s - 10 : 0, hi = here ? this.s + 26 : 30;
      for (let q = net.pStart[e]; q < net.pStart[e + 1] - 1; q++) {
        const c0 = back ? L - net.cum[q + 1] : net.cum[q], c1 = back ? L - net.cum[q] : net.cum[q + 1]; if (c1 < lo || c0 > hi) continue;
        const ax = net.pts[q * 2], az = net.pts[q * 2 + 1]; let dx = net.pts[q * 2 + 2] - ax, dz = net.pts[q * 2 + 3] - az; const l = Math.hypot(dx, dz) || 1e-3; dx /= l; dz /= l;
        const t = Math.min(l, Math.max(0, (x - ax) * dx + (z - az) * dz)), ex = x - ax - dx * t, ez = z - az - dz * t, d = Math.hypot(ex, ez) + (here ? 0 : 1.5);
        if (d < best) { best = d; bi = k; bs = back ? L - net.cum[q] - t : net.cum[q] + t; bl = (ex * -dz + ez * dx) * (back ? -1 : 1); }
      }
    }
    this.i = bi; this.s = bs; this.lat = bl;
    if (this.i < this.n - 1 && this.s > net.len[this.de[this.i] >> 1] - 0.6) { this.i++; this.s = 0; }
    return best < 32;
  }
  /** The driving line `ahead` metres on, `lat` right of the centre line, corners rounded; cut widens the corner (0 none .. 1). */
  ahead(ahead: number, lat: number, out: Pt, cut = 0): Pt {
    const net = this.net; let k = this.i, d = this.s + ahead;
    while (k < this.n - 1) { const L = net.len[this.de[k] >> 1]; if (d <= L) break; d -= L; k++; }
    const de = this.de[k], e = de >> 1, L = net.len[e];
    let ka = -1, u = 0, ta = 0, tb = 0;
    const tEnd = this.trimOf(de, true, cut), tBeg = this.trimOf(de, false, cut);
    if (k < this.n - 1 && d > L - tEnd) { ka = k; ta = tEnd; tb = this.trimOf(this.de[k + 1], false, cut); u = (d - (L - ta)) / (ta + tb); }
    else if (k > 0 && d < tBeg) { ka = k - 1; ta = this.trimOf(this.de[k - 1], true, cut); tb = tBeg; u = (d + ta) / (ta + tb); }
    if (ka < 0) { net.at(de, d, out); out.x += -out.dz * lat; out.z += out.dx * lat; return out; }
    const A = this.de[ka], B = this.de[ka + 1];
    net.at(A, net.len[A >> 1] - ta, pa); net.at(B, tb, pb);
    const ax = pa.x - pa.dz * lat, az = pa.z + pa.dx * lat, bx = pb.x - pb.dz * lat, bz = pb.z + pb.dx * lat;
    const cr = pa.dx * pb.dz - pa.dz * pb.dx; let cx = (ax + bx) / 2, cz = (az + bz) / 2;
    if (Math.abs(cr) > 0.15) { const t = ((bx - ax) * pb.dz - (bz - az) * pb.dx) / cr; if (t > 0 && t < 80) { cx = ax + pa.dx * t; cz = az + pa.dz * t; } }
    const v = 1 - u; out.x = v * v * ax + 2 * v * u * cx + u * u * bx; out.z = v * v * az + 2 * v * u * cz + u * u * bz;
    let dx = v * (cx - ax) + u * (bx - cx), dz = v * (cz - az) + u * (bz - cz); const l = Math.hypot(dx, dz) || 1; out.dx = dx / l; out.dz = dz / l; return out;
  }
  private trimOf(de: number, end: boolean, cut: number) {
    const e = de >> 1, t = (de & 1) !== 0 !== end ? this.net.trimB[e] : this.net.trimA[e];
    return Math.min(this.net.len[e] * 0.48, t * (1 + cut));
  }
}
