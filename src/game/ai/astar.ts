// Bounded A* over the road graph: flat arrays, one binary heap, nothing allocated per search.
import { Path, RoadNet, type Loc, type Pt } from './roadnet.ts';

export interface RouteOpts {
  /** nodes opened at most; then the best node so far is the goal */ limit: number;
  /** cost factor by road rank (alley, street, main) */ rank: [number, number, number];
  wrongWay: boolean;
  /** metres charged for turning round at the start */ uturn: number;
  /** cost factor of edges marked with avoid() */ avoid: number;
}
export const CIVIL: RouteOpts = { limit: 260, rank: [6, 1.15, 1], wrongWay: false, uturn: 160, avoid: 1 };
export const RACER: RouteOpts = { limit: 420, rank: [1.9, 1.05, 1], wrongWay: true, uturn: 70, avoid: 1 };
export const POLICE: RouteOpts = { limit: 320, rank: [2.4, 1.08, 1], wrongWay: true, uturn: 55, avoid: 1 };
export const FLANK: RouteOpts = { limit: 320, rank: [1.5, 1, 1], wrongWay: true, uturn: 55, avoid: 3.2 };

const HEAP = 8192, pin: Pt = { x: 0, z: 0, dx: 0, dz: 0 }, pout: Pt = { x: 0, z: 0, dx: 0, dz: 0 };
export class Router {
  searches = 0; expanded = 0;
  private g: Float32Array; private via: Int32Array; private stamp: Int32Array; private shut: Uint8Array; private run = 0;
  private hn = new Int32Array(HEAP); private hf = new Float32Array(HEAP); private hs = 0;
  private keep: Int32Array; private mark: Int32Array; private marks = 1; private chain = new Int32Array(1024);
  constructor(readonly net: RoadNet) { const n = net.nodes; this.g = new Float32Array(n); this.via = new Int32Array(n); this.stamp = new Int32Array(n); this.shut = new Uint8Array(n); this.mark = new Int32Array(net.edges); this.keep = new Int32Array(net.edges * 2); }
  clearAvoid() { this.marks++; }
  avoid(edge: number) { this.mark[edge] = this.marks; }
  private push(n: number, f: number) {
    if (this.hs >= HEAP) return; let i = this.hs++;
    while (i > 0) { const p = (i - 1) >> 1; if (this.hf[p] <= f) break; this.hn[i] = this.hn[p]; this.hf[i] = this.hf[p]; i = p; }
    this.hn[i] = n; this.hf[i] = f;
  }
  private pop(): number {
    const top = this.hn[0], n = this.hn[--this.hs], f = this.hf[this.hs]; let i = 0;
    for (;;) { let c = 2 * i + 1; if (c >= this.hs) break; if (c + 1 < this.hs && this.hf[c + 1] < this.hf[c]) c++; if (this.hf[c] >= f) break; this.hn[i] = this.hn[c]; this.hf[i] = this.hf[c]; i = c; }
    this.hn[i] = n; this.hf[i] = f; return top;
  }
  private open(n: number, g: number, via: number, gx: number, gz: number) {
    if (this.stamp[n] === this.run) { if (g >= this.g[n]) return; } else { this.stamp[n] = this.run; this.shut[n] = 0; }
    this.g[n] = g; this.via[n] = via; this.shut[n] = 0; this.push(n, g + Math.hypot(gx - this.net.nx[n], gz - this.net.nz[n]) * 0.98);
  }
  /** speed: corners he cannot brake for any more are dear. Fills path from `from` (heading hx, hz) to `to`. False when there is no way at all. */
  route(path: Path, from: Loc, hx: number, hz: number, to: Loc, o: RouteOpts, speed = 0): boolean {
    const net = this.net, e0 = from.edge, eg = to.edge; this.searches++; this.run++; this.hs = 0;
    // he keeps to what he has begun: the ways of the old path are a little cheaper, and its corners are being braked for already
    for (let k = path.i; k < path.n; k++) this.keep[path.de[k]] = this.run; path.clear(); if (e0 < 0 || eg < 0) return false;
    const along = hx * from.dx + hz * from.dz, L0 = net.len[e0], Lg = net.len[eg];
    if (e0 === eg) {
      const fwd = to.s >= from.s; if (fwd || o.wrongWay || !net.oneway[eg]) { path.de[0] = e0 * 2 + (fwd ? 0 : 1); path.n = 1; path.i = 0; path.s = fwd ? from.s : L0 - from.s; path.endS = fwd ? to.s : L0 - to.s; return true; }
    }
    const back0 = o.uturn + (speed > 9 ? speed * speed * 0.13 : 0), w = (e: number) => o.rank[net.rank[e] as 0 | 1 | 2] * (o.avoid !== 1 && this.mark[e] === this.marks ? o.avoid : 1);
    this.open(net.b[e0], (L0 - from.s) * w(e0) + (along < -0.2 && this.keep[e0 * 2] !== this.run ? back0 : 0), e0 * 2, to.x, to.z);
    if (o.wrongWay || !net.oneway[e0]) this.open(net.a[e0], from.s * w(e0) + (along > 0.2 && this.keep[e0 * 2 + 1] !== this.run ? back0 : 0), e0 * 2 + 1, to.x, to.z);
    let total = 1e9, last = -1, lastNode = -1, near = 1e9, nearNode = -1, left = o.limit;
    while (this.hs && left > 0) {
      if (this.hf[0] >= total) break;
      const n = this.pop(); if (this.shut[n]) continue; this.shut[n] = 1; left--; this.expanded++;
      const g = this.g[n], h = Math.hypot(to.x - net.nx[n], to.z - net.nz[n]); if (h < near) { near = h; nearNode = n; }
      if (n === net.a[eg] && g + to.s < total) { total = g + to.s; last = eg * 2; lastNode = n; }
      if (n === net.b[eg] && (o.wrongWay || !net.oneway[eg]) && g + Lg - to.s < total) { total = g + Lg - to.s; last = eg * 2 + 1; lastNode = n; }
      const back = this.via[n] >> 1, late = speed > 13 && g < 200 && 2 * 9 * Math.max(0, g - 6) < speed * speed - 220; if (late) net.at(this.via[n], net.len[back] - 1, pin);
      for (let i = net.adjStart[n]; i < net.adjStart[n + 1]; i++) {
        const de = net.adj[i], e = de >> 1; if (e === back || (!o.wrongWay && net.oneway[e] && de & 1)) continue;
        const m = net.to(de); if (this.stamp[m] === this.run && this.shut[m]) continue;
        const old = this.keep[de] === this.run; let turn = 4; if (late && !old) { net.at(de, 3, pout); turn += 1500 * Math.max(0, 0.9 - pin.dx * pout.dx - pin.dz * pout.dz); } this.open(m, g + net.len[e] * w(e) * (old ? 0.92 : 1) + turn, de, to.x, to.z);
      }
    }
    if (last < 0) { if (nearNode < 0) return false; lastNode = nearNode; }
    let c = 0, n = lastNode;
    while (c < this.chain.length) { const de = this.via[n]; this.chain[c++] = de; if (de >> 1 === e0) break; n = net.from(de); }
    const max = path.de.length; let k = 0;
    while (c > 0 && k < max - 1) path.de[k++] = this.chain[--c];
    if (last >= 0 && c === 0) path.de[k++] = last;
    path.n = k; path.i = 0; const first = path.de[0]; path.s = first & 1 ? L0 - from.s : from.s;
    path.endS = last >= 0 && c === 0 ? (last & 1 ? Lg - to.s : to.s) : net.len[path.de[k - 1] >> 1];
    return true;
  }
}
