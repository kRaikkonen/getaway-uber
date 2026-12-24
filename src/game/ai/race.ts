// Pink slips: a course over real streets, a grid along the first leg, and a boss who drives like one.
import type { CarModel, RaceWay, V3 } from '../../core/types.ts';
import { clamp, headingOf, wrap } from '../../core/math.ts';
import { DIMS, effective, spec, type BossRow } from '../data.ts';
import { ArcadeCar } from './arcadeCar.ts';
import { RACER } from './astar.ts';
import { Driver } from './driver.ts';
import { newLoc, Path, type Loc, type Pt } from './roadnet.ts';
import type { World } from './world.ts';

/** m/s, m/s² and grip of an arcade car standing in for this model. */
export const topOf = (m: CarModel) => spec(m).topKmh / 3.6;
export const accelOf = (m: CarModel) => 3.6 + 0.6 * spec(m).accel;
export const gripOf = (m: CarModel) => 0.86 + 0.03 * spec(m).handling;
const here = newLoc(), B0 = newLoc(), B1 = newLoc(), pt: Pt = { x: 0, z: 0, dx: 0, dz: 0 };

/** Junction nearest to x, z on the main network, -1 when none within max. */
function snap(w: World, x: number, z: number, max: number): number {
  const net = w.net; let best = -1, bd = max;
  for (let n = 0; n < net.nodes; n++) {
    if (net.comp[n] !== net.mainComp || net.adjStart[n + 1] - net.adjStart[n] < 3) continue; let main = 0; for (let i = net.adjStart[n]; i < net.adjStart[n + 1]; i++) main = Math.max(main, net.rank[net.adj[i] >> 1]); if (main < 1) continue;
    const d = Math.hypot(net.nx[n] - x, net.nz[n] - z) + (main < 2 ? 25 : 0); if (d < bd) { bd = d; best = n; }
  }
  return best;
}
/** Junctions of the course, the start first. */
export function courseOf(w: World, b: BossRow): number[] {
  const c = b.at.map(([x, z]) => snap(w, x, z, 120));
  if (c.every((n) => n >= 0) && c.every((n, i) => i === 0 || n !== c[i - 1])) return c;
  // another city: a loop round its middle, longer for the better drivers
  const q = w.city.bounds, cx = (q.x0 + q.x1) / 2, cz = (q.z0 + q.z1) / 2, k = [0, 0.8, 0.74, 0.68, 0.56, 0.49, 0.42][b.n], rx = ((q.x1 - q.x0) / 2) * k, rz = ((q.z1 - q.z0) / 2) * k, out: number[] = [];
  for (const [x, z] of [[-1, 1], [-1, -1], [0, -1], [1, -1], [1, 1], [0, 1], [-1, 1]]) { const n = snap(w, cx + x * rx, cz + z * rz, 400); if (n >= 0 && n !== out[out.length - 1]) out.push(n); }
  return out;
}

export class Race {
  readonly row: BossRow; course: number[]; checkpoints: V3[]; boss: ArcadeCar; drv: Driver; bossNext = 0; radius = 20; /** where the player starts */ grid = { x: 0, z: 0, heading: 0 };
  private w: World; private tmp: Path; private legT = 0; private who: () => { x: number; z: number; next: number };
  constructor(w: World, row: BossRow, player: () => { x: number; z: number; next: number }) {
    this.w = w; this.row = row; this.who = player; const net = w.net; this.course = courseOf(w, row); this.checkpoints = this.course.slice(1).map((n) => ({ x: net.nx[n], y: w.city.height(net.nx[n], net.nz[n]), z: net.nz[n] }));
    const b = (this.boss = new ArcadeCar()), [hl, hw, hh, mass] = DIMS[row.model], e = effective({ model: row.model, upgrades: row.upgrades, parts: [] }); b.id = w.nextId++;
    b.setup({ role: 'boss', model: row.model, paint: row.paint, livery: row.livery, hl, hw, hh, mass, top: (e.topKmh / 3.6) * (0.55 + 0.4 * row.skill), accel: accelOf(row.model) * e.torque * (0.6 + 0.35 * row.skill), grip: gripOf(row.model) * e.grip * 0.97, durability: e.durability * 1.2 }); b.headlights = true;
    this.drv = new Driver(b, w); this.drv.bold = 1; this.drv.cut = 0.9; this.drv.skill = 0.62 + 0.36 * row.skill; this.tmp = new Path(net); this.line();
  }
  private node(n: number, out: Loc): Loc { const net = this.w.net; return net.locate(net.nx[n], net.nz[n], out, 0, 0, 1); }
  /** Both cars past the first crossing, side by side, pointing along the first street of the course. */
  private line() {
    const w = this.w, net = w.net, p = this.drv.path; w.router.route(p, this.node(this.course[0], B0), 0, 0, this.node(this.course[1], B1), { ...RACER, uturn: 0 });
    if (p.n > 1 && net.len[p.de[0] >> 1] - p.s < 8) { p.i = 1; p.s = 0; }
    const de = p.de[p.i], e = de >> 1; net.at(de, Math.min(net.len[e] * 0.5, (de & 1 ? net.trimB[e] : net.trimA[e]) + 5), pt); const g = clamp(net.width[e] * 0.17, 1.7, 3), h = headingOf(pt.dx, pt.dz), rx = -pt.dz * g, rz = pt.dx * g;
    this.grid = { x: pt.x + rx, z: pt.z + rz, heading: h }; this.boss.place(pt.x - rx, pt.z - rz, h, w.city); this.drv.reset(); this.plan();
  }
  /** The way to the next checkpoint and on to the one after it, so that he sees the corner coming. */
  private plan() { this.way(this.drv.path, this.boss, this.bossNext); }
  way(p: Path, b: { pos: V3; fx: number; fz: number; u: number }, next: number) {
    const w = this.w, net = w.net, q = this.tmp, n = this.course[Math.min(this.course.length - 1, next + 1)], m = this.course[next + 2]; net.locate(b.pos.x, b.pos.z, here, b.fx, b.fz);
    if (!w.router.route(p, here, b.fx, b.fz, this.node(n, B0), RACER, b.u) || m === undefined) return;
    const last = p.de[p.n - 1]; net.at(last, p.endS, pt); if (!w.router.route(q, B0, pt.dx, pt.dz, this.node(m, B1), RACER) || !q.n) return;
    // join the two where they meet: at the node after the last edge, or at the one before it when that edge is only touched
    let i = q.de[0] >> 1 === last >> 1 ? 1 : 0; if (q.de[0] !== last) { if (i >= q.n) return; const from = net.from(q.de[i]); if (from !== net.to(last)) { if (from !== net.from(last) || p.n < 2 || p.endS > 28) return; p.n--; } }
    while (i < q.n && p.n < p.de.length) p.de[p.n++] = q.de[i++]; p.endS = q.endS;
  }
  /** The same way for the player, as points for the map, the arrows and the words on the screen. */
  readonly guide: RaceWay = { pts: new Float32Array(1200), n: 0, step: 10, at: 0, turn: 0, leg: 0, then: 0, rev: 0 }; private after = -1; private ways: Path | null = null; private mine: Path | null = null;
  show(P: { pos: V3; heading: number; speed: number }, next: number) {
    const G = this.guide, p = (this.mine ??= new Path(this.w.net)), c = this.checkpoints[next], max = G.pts.length / 2; if (!c) return;
    this.way(p, { pos: P.pos, fx: Math.sin(P.heading), fz: -Math.cos(P.heading), u: P.speed }, next); if (!p.n) return;
    const L = p.left(); let n = 0, bd = 1e9, at = 0; for (let s = 0; s < L && n < max; s += G.step) { p.ahead(s, 0, pt); G.pts[n * 2] = pt.x; G.pts[n * 2 + 1] = pt.z; const d = Math.hypot(pt.x - c.x, pt.z - c.z); if (d < bd) { bd = d; at = n; } n++; }
    G.n = n; G.at = at; G.rev++; const last = next >= this.checkpoints.length - 1; G.leg = last ? 0 : (n - 1 - at) * G.step; G.turn = 0; if (last || n - at < 3) return;
    if (this.after !== next && next + 2 < this.checkpoints.length) { // the turn at the one after it, once for each leg
      const e = this.checkpoints[next + 1], q = (this.ways ??= new Path(this.w.net)), i = Math.min(at + 2, n - 2), dx = G.pts[i * 2 + 2] - G.pts[i * 2], dz = G.pts[i * 2 + 3] - G.pts[i * 2 + 1], l = Math.hypot(dx, dz) || 1; this.way(q, { pos: { x: G.pts[i * 2], y: 0, z: G.pts[i * 2 + 1] }, fx: dx / l, fz: dz / l, u: 15 }, next + 1);
      let best = 1e9, s0 = 0; const L2 = q.left(); for (let s = 0; s < L2; s += 6) { q.ahead(s, 0, pt); const d = Math.hypot(pt.x - e.x, pt.z - e.z); if (d < best) { best = d; s0 = s; } }
      const dir = (s: number) => { q.ahead(Math.max(0, Math.min(L2 - 1, s)), 0, pt); return headingOf(pt.dx, pt.dz); }; G.then = q.n ? wrap(dir(s0 + 45) - dir(s0 - 45)) : 0; this.after = next;
    }
    const h = (i: number, j: number) => headingOf(G.pts[j * 2] - G.pts[i * 2], G.pts[j * 2 + 1] - G.pts[i * 2 + 1]), b = Math.min(n - 1, at + 5); G.turn = wrap(h(b - 2 > at ? b - 2 : at, b) - (at > 1 ? h(Math.max(0, at - 5), Math.max(1, at - 3)) : P.heading));
  }
  /** How far along the course somebody is; only differences mean anything. */
  progress(x: number, z: number, next: number) { const c = this.checkpoints[Math.min(next, this.checkpoints.length - 1)]; return next * 1000 - Math.min(999, Math.hypot(c.x - x, c.z - z)); }
  update(dt: number, go: boolean) {
    const w = this.w, b = this.boss, D = this.drv; if (!go) { b.throttle = 0.4; b.brake = 1; b.vel.x = b.vel.z = 0; return; }
    if (b.stun <= 0) for (const s of w.smokes) if (Math.hypot(b.pos.x - s.x, b.pos.z - s.z) < s.r) { b.stun = 2; b.loose = 1; }
    const c = this.checkpoints[this.bossNext]; if (c && Math.hypot(b.pos.x - c.x, b.pos.z - c.z) < this.radius) { this.bossNext++; this.legT = 0; }
    if (this.bossNext >= this.checkpoints.length || b.wrecked || b.stun > 0) { b.throttle = 0; b.step(dt, w.city, w.wet); return; }
    if ((this.legT -= dt) <= 0) { this.legT = 2.5; this.plan(); if (D.path.done) this.legT = 0.9; }
    // a mild elastic: he waits a little for you, and digs a little deeper when you are gone
    const P = this.who(), lead = this.progress(b.pos.x, b.pos.z, this.bossNext) - this.progress(P.x, P.z, P.next), band = clamp(-lead / 2500, -0.07, 0.07); D.lane = 0;
    if (!D.follow(dt, w, b.top * (1 + band))) { D.direct(dt, w, c.x, c.z, 14); this.legT = Math.min(this.legT, 0.9); }
    b.nitro = band > 0.03 && b.throttle > 0.95 && b.u > 22; b.step(dt, w.city, w.wet, (1 + band) * (b.nitro ? 1.15 : 1), 1 + band);
    if (D.stuckFor > 7) { w.net.locate(b.pos.x, b.pos.z, here, b.fx, b.fz, 1); const h = headingOf(here.dx, here.dz); b.place(here.x, here.z, Math.abs(wrap(h - b.heading)) < 1.6 ? h : h + Math.PI, w.city); D.reset(); this.legT = 0; }
  }
}
