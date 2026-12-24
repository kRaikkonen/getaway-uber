// Civilians: keep their lane, stop at red, follow the car in front, flinch and honk, and are reused where nobody looks.
import type { CarModel } from '../../core/types.ts';
import { headingOf } from '../../core/math.ts';
import { DIMS } from '../data.ts';
import { ArcadeCar } from './arcadeCar.ts';
import { Driver } from './driver.ts';
import { newLoc, signalGreen, type Path, type Pt } from './roadnet.ts';
import { free, wouldBeSeen, type World } from './world.ts';

const MODELS: CarModel[] = ['altima', 'altima', 'altima', 'bmw', 'mazda3', 'mazda3', 's4', 's3', 'wrx', 'rav4', 'rav4', 'rav4', 'q5', 'q5'];
const PAINT = [0xd9dadb, 0x17181a, 0x7d8286, 0x9aa0a4, 0x2b3a52, 0x6d1a1e, 0x3c4a3f, 0x8a7f6b, 0xc8c4ba, 0x20466f];
const loc = newLoc(), pt: Pt = { x: 0, z: 0, dx: 0, dz: 0 };
export interface Civ { car: ArcadeCar; drv: Driver; cruise: number; fast: boolean; wait: number; scared: number }

/** Begins a path on the street under the car, in the direction it points. */
export function startPath(p: Path, w: World, c: ArcadeCar): boolean {
  w.net.locate(c.pos.x, c.pos.z, loc, c.fx, c.fz, 0); if (loc.edge < 0) return false; const f = !!w.net.oneway[loc.edge] || c.fx * loc.dx + c.fz * loc.dz >= 0;
  p.de[0] = loc.edge * 2 + (f ? 0 : 1); p.n = 1; p.i = 0; p.s = f ? loc.s : w.net.len[loc.edge] - loc.s; return true;
}
/** Keeps at least `want` edges ahead on a path that wanders; true when it could. */
export function wander(p: Path, w: World, want: number, turn: number, minRank = 1): boolean {
  if (p.i > 0) { p.de.copyWithin(0, p.i, p.n); p.n -= p.i; p.i = 0; }
  const net = w.net;
  while (p.n < want && p.n > 0) {
    const last = p.de[p.n - 1]; let next = net.straightOn(last, 0.6);
    if (w.rng.next() < turn || next < 0) { const n = net.to(last), k = net.adjStart[n + 1] - net.adjStart[n], o = w.rng.int(k); for (let i = 0; i < k; i++) { const d = net.adj[net.adjStart[n] + ((i + o) % k)], e = d >> 1; if (e !== last >> 1 && !(net.oneway[e] && d & 1) && net.rank[e] >= minRank) { next = d; break; } } }
    if (next < 0) next = last ^ 1;                                             // the end of the world: turn round
    p.de[p.n++] = next;
  }
  p.endS = p.n ? net.len[p.de[p.n - 1] >> 1] : 0; return p.n > 0;
}

export class Traffic {
  civs: Civ[] = [];
  constructor(private w: World) {}
  reset(count: number) {
    const w = this.w; this.civs = [];
    for (let i = 0; i < count; i++) {
      const car = new ArcadeCar(); car.id = w.nextId++; const c: Civ = { car, drv: new Driver(car, w), cruise: 12, fast: false, wait: 0, scared: 0 };
      if (!this.spawn(c, 55, 330, true)) continue; this.civs.push(c); w.bodies.push(car);
    }
  }
  private spawn(c: Civ, r0: number, r1: number, start = false): boolean {
    const w = this.w, net = w.net, P = w.player.pos, rng = w.rng;
    for (let k = 0; k < 14; k++) {
      const a = rng.next() * Math.PI * 2, r = rng.range(r0, r1); net.locate(P.x + Math.sin(a) * r, P.z - Math.cos(a) * r, loc, 0, 0, 1); if (loc.edge < 0) continue;
      const e = loc.edge, L = net.len[e]; if (L < 22 || net.comp[net.a[e]] !== net.mainComp) continue;
      const s = Math.min(L - 10, Math.max(10, loc.s)), de = e * 2 + (net.oneway[e] ? 0 : rng.int(2)); net.at(de, de & 1 ? L - s : s, pt); const lane = laneOf(w, de, rng.next() < 0.4), x = pt.x - pt.dz * lane, z = pt.z + pt.dx * lane;
      const d = Math.hypot(x - P.x, z - P.z); if (d < r0 || d > r1 + 60 || !free(w, x, z, 11) || w.city.blocked(x, z, 1.2) || (start ? d < 45 : wouldBeSeen(w, x, z))) continue;
      const m = rng.pick(MODELS), [hl, hw, hh, mass] = DIMS[m]; c.cruise = rng.range(11, 15.5); c.fast = rng.next() < 0.4; c.wait = c.scared = 0;
      c.car.setup({ role: 'civ', model: m, paint: rng.pick(PAINT), livery: '', hl, hw, hh, mass, top: 38, accel: 3.6, grip: 0.92, durability: 90 }); c.car.place(x, z, headingOf(pt.dx, pt.dz), w.city);
      const v = start ? c.cruise * 0.7 : c.cruise; c.car.vel.x = pt.dx * v; c.car.vel.z = pt.dz * v; c.car.u = v;
      const D = c.drv; D.lane = lane; D.skill = 0.35; D.bold = 0; D.reset(); D.path.de[0] = de; D.path.n = 1; D.path.i = 0; D.path.s = de & 1 ? L - s : s; wander(D.path, w, 4, 0.22); return true;
    }
    return false;
  }
  /** The player leans on the horn: whoever is in front makes room. */
  horn() { const P = this.w.player, fx = Math.sin(P.heading), fz = -Math.cos(P.heading); for (const c of this.civs) { const dx = c.car.pos.x - P.pos.x, dz = c.car.pos.z - P.pos.z, a = dx * fx + dz * fz; if (a > 0 && a < 45 && Math.abs(-dx * fz + dz * fx) < 6) c.scared = Math.max(c.scared, 2.2); } }
  update(dt: number) {
    const w = this.w, net = w.net, P = w.player;
    for (const c of this.civs) {
      const car = c.car, D = c.drv, d = Math.hypot(car.pos.x - P.pos.x, car.pos.z - P.pos.z);
      c.wait -= dt;
      if (c.wait <= 0) { // twice a second: out of the way and out of sight? come round again nearer the player
        c.wait = 0.5; const lost = car.wrecked || D.stuckFor > 9 || D.path.done; if ((d > 330 || (lost && d > 60)) && wouldBeSeen(w, car.pos.x, car.pos.z) === false && this.spawn(c, 95, 300)) continue;
      }
      if (car.wrecked || car.stun > 0) { car.throttle = 0; car.brake = 0.7; car.step(dt, w.city, w.wet); continue; }
      const p = D.path; if (!p.done && p.n - p.i < 3) wander(p, w, 4, 0.22);
      const de = p.de[p.i], e = de >> 1; D.lane = p.done ? 0 : laneOf(w, de, c.fast);
      let v = c.cruise * (net.rank[e] === 2 ? 1.12 : net.rank[e] === 1 ? 0.88 : 0.5);
      if (!p.done && p.n - p.i > 1) { // the junction ahead
        const n = net.to(de), t = de & 1 ? net.trimA[e] : net.trimB[e], gap = net.len[e] - p.s - t - car.hl - 2.5;
        if (net.signal[n] && gap > -1.5 && gap < 60) { net.at(de, net.len[e] - 1, pt); const need = (car.u * car.u) / 9; if (!signalGreen(net, n, pt.dx, pt.dz, w.time) && gap > need - 3) v = Math.min(v, gap < 0.6 ? 0 : Math.sqrt(2 * 2.6 * gap)); }
        else if (!net.signal[n] && net.adjStart[n + 1] - net.adjStart[n] > 2 && net.rank[e] < 2 && gap > 0 && gap < 25) v = Math.min(v, 5 + gap * 0.35);
      }
      // sirens behind or a mad driver coming: to the kerb, on the horn
      if (c.scared > 0) { c.scared -= dt; D.lane += 1.7; v *= 0.45; }
      else if (d < 34) { const dx = car.pos.x - P.pos.x, dz = car.pos.z - P.pos.z, cl = ((P.vel.x - car.vel.x) * dx + (P.vel.z - car.vel.z) * dz) / (d || 1), miss = Math.abs(P.vel.x * dz - P.vel.z * dx) / Math.max(1, Math.hypot(P.vel.x, P.vel.z)); if (cl > 14 && miss < 4.5) { c.scared = 1.6; car.honk = 0.9; } }
      if (D.behind && car.u < 1 && D.stuckFor > 3 && car.honk <= 0 && w.rng.next() < dt * 0.25) car.honk = 0.6;
      if (!D.follow(dt, w, v)) { net.locate(car.pos.x, car.pos.z, loc); D.direct(dt, w, loc.x, loc.z, 5); if (loc.dist < 6 && startPath(p, w, car)) wander(p, w, 4, 0.2); }
      if (v < 1) D.stuckFor = 0;
      car.step(dt, w.city, w.wet);
    }
  }
}
/** Right of the centre line: the kerb lane, or the inner one. */
export function laneOf(w: World, de: number, inner: boolean): number {
  const e = de >> 1, W = w.net.width[e], one = w.net.oneway[e];
  if (one) return inner ? -W * 0.14 : W * 0.2;
  return W < 7 ? 0.2 : W < 14 ? W * 0.22 : inner ? W * 0.14 : W * 0.3;
}
