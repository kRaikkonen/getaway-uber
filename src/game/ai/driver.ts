// The hands on the wheel, the same for police, rivals, bosses and civilians: follow a path or go straight for a point,
// brake for corners, go round what is in the way, get unstuck.
import type { CarBody } from '../../core/types.ts';
import { clamp, headingOf, wrap } from '../../core/math.ts';
import { Path, type Pt } from './roadnet.ts';
import type { World } from './world.ts';

export interface DriveCar extends CarBody { u: number; grip: number; top: number; reverse: boolean; maxSteer(): number }
const pt: Pt = { x: 0, z: 0, dx: 0, dz: 0 }, p0: Pt = { x: 0, z: 0, dx: 0, dz: 0 };
const G = 9.81, MAXC = 11, cost = new Float32Array(MAXC), slow = new Float32Array(MAXC), OFFS = [0, 0.22, -0.22, 0.48, -0.48, 0.85, -0.85, 1.3, -1.3];

export class Driver {
  path: Path;
  /** where it likes to drive, metres right of the centre line */ lane = 0;
  /** 0 keeps its lane .. 1 uses the whole street */ bold = 0;
  /** share of the tyres' grip it dares to use */ skill = 0.8;
  /** widens the line through corners */ cut = 0;
  /** brake to a stand at the end of the path */ stopEnd = false;
  /** not an obstacle */ target: CarBody | null = null;
  /** seconds it has wanted to move and has not */ stuckFor = 0;
  /** the car in front that holds it up */ behind: CarBody | null = null;
  shift = 0; limit = 99; block = 99; alpha = 0;
  private want = 0; private planT: number; private stuckT = 0; private revT = 0; private revS = 1; private tries = 0; private ax = 0; private az = 0; private dirH = 0; private near = false; private waitT = 0; private orbit = 0;
  constructor(readonly car: DriveCar, w: World) { this.path = new Path(w.net); this.planT = (car.id % 8) * 0.012; }
  reset() { this.path.clear(); this.shift = this.want = this.lane; this.limit = this.block = 99; this.waitT = this.stuckFor = this.stuckT = this.revT = this.tries = 0; this.target = this.behind = null; this.ax = this.car.pos.x; this.az = this.car.pos.z; }
  get reversing() { return this.revT > 0; }

  private aim(x: number, z: number) {
    const c = this.car, dx = x - c.pos.x, dz = z - c.pos.z, d = Math.max(2.5, Math.hypot(dx, dz)), L = c.hl * 1.22; this.alpha = wrap(headingOf(dx, dz) - c.heading);
    const s = Math.abs(this.alpha) > 1.5 ? Math.sign(this.alpha) : Math.atan((2 * L * Math.sin(this.alpha)) / d) / c.maxSteer(); c.steer = clamp(s, -1, 1);
  }
  private pedals(v: number) {
    const c = this.car, e = v - c.u; c.reverse = false; c.handbrake = 0;
    if (v < 0.4) { c.throttle = 0; c.brake = c.u > 0.1 ? clamp(c.u * 0.35, 0.25, 1) : 0.3; return; }
    c.throttle = e > 0 ? clamp(0.12 + e * 0.45, 0, 1) : 0; c.brake = e < -0.7 ? clamp(-e * 0.22, 0, 1) : 0;
  }
  /** Too fast to turn round: brake in a straight line first. */
  private haul() { const c = this.car; c.throttle = 0; c.brake = 1; c.handbrake = 0; c.steer = clamp(-c.yawRate * 0.8, -0.4, 0.4); }
  stop() { this.car.steer *= 0.9; this.pedals(0); this.stuckFor = 0; }
  /** Backing out. True while at it. */
  private unstick(dt: number, w: World, v: number): boolean {
    const c = this.car, dx = c.pos.x - this.ax, dz = c.pos.z - this.az;
    if (dx * dx + dz * dz > 25) { this.ax = c.pos.x; this.az = c.pos.z; this.stuckFor = 0; if (this.tries > 0) this.tries -= 0.5; } else if (v > 1) this.stuckFor += dt;
    if (this.revT > 0) {
      this.revT -= dt; c.reverse = true; c.throttle = 0; c.brake = 0.9; c.handbrake = 0; c.steer = this.revS;
      if (c.u < -1 && w.city.blocked(c.pos.x - Math.sin(c.heading) * (c.hl + 1.1), c.pos.z + Math.cos(c.heading) * (c.hl + 1.1), 0.7)) this.revT = 0;
      if (this.revT <= 0) c.reverse = false; return true;
    }
    if (v > 1.5 && Math.abs(c.u) < 0.8) this.stuckT += dt; else this.stuckT = Math.max(0, this.stuckT - dt * 2);
    // round and round a point inside his turning circle: back out of it
    if (Math.abs(this.alpha) > 0.9 && Math.abs(c.u) < 9) { if ((this.orbit += dt) > 4) { this.orbit = 0; this.revT = 1.5; this.revS = -Math.sign(this.alpha); } } else this.orbit = 0;
    if (this.stuckT > (this.behind ? (this.bold > 0.5 ? 1.1 : 3.5) : 0.8)) { this.stuckT = 0; this.tries++; this.revT = 0.8 + 0.35 * Math.min(4, this.tries); this.revS = Math.abs(this.alpha) > 0.12 ? -Math.sign(this.alpha) : w.rng.next() < 0.5 ? -1 : 1; if (this.tries % 3 === 0) this.revS *= -1; }
    return false;
  }

  /** One step along the path at up to `speed`. False: there is no path here any more. */
  follow(dt: number, w: World, speed: number): boolean {
    const c = this.car, p = this.path; if (!p.track(c.pos.x, c.pos.z)) { p.clear(); this.pedals(4); return false; }
    if (this.unstick(dt, w, Math.min(speed, this.limit))) return true;
    if ((this.planT -= dt) <= 0) { this.planT += 0.1; if (this.planT < 0) this.planT = 0.1; this.plan(w); }
    const v = Math.abs(c.u), rate = (this.bold > 0.5 ? 2.5 + v * 0.16 : 1 + v * 0.09) * dt; this.shift += clamp(this.want - this.shift, -rate, rate);
    p.ahead(clamp(4.5 + v * 0.42, 6, 30), this.shift, pt, this.cut); this.aim(pt.x, pt.z);
    let go = Math.min(speed, this.limit, this.block); const off = Math.abs(this.alpha), hold = c.grip * G * w.wet * (0.45 + 0.6 * this.skill);
    // the bend he has to drive to get back to his line; and crossing the street at an angle, he must still be able to straighten up on it
    if (off > 1.1) go = Math.min(go, 7.5); else if (off > 0.08) go = Math.min(go, Math.max(8, Math.sqrt((hold * Math.hypot(pt.x - c.pos.x, pt.z - c.pos.z)) / (2 * Math.sin(off)))));
    const out = Math.abs(p.lat - this.shift); if (out > 5) go = Math.min(go, 9 + 60 / out);
    this.pedals(go);
    if (off > 1.35 && v > 11.5) this.haul(); else if (this.bold > 0.5 && off > 0.75 && v > 10) { c.handbrake = 1; c.throttle = 0.6; c.brake = 0; }
    return true;
  }
  private plan(w: World) {
    const c = this.car, p = this.path, v = Math.max(1, Math.abs(c.u)), hold = c.grip * G * w.wet * (0.45 + 0.6 * this.skill), dec = c.grip * G * w.wet * (0.35 + 0.42 * this.skill);
    // corners
p.ahead(0, this.shift, p0, this.cut); const dirx = p0.dx, dirz = p0.dz, step = clamp(v * 0.2, 3.5, 8), left = p.left(), sight = Math.min(left + step, (v * v) / (2 * dec) + v * 0.4 + 12); let lx = p0.dx, lz = p0.dz, lim = 99;
    for (let d = step; d <= sight; d += step) {
      p.ahead(d, this.shift, pt, this.cut); const dot = clamp(pt.dx * lx + pt.dz * lz, -1, 1); lx = pt.dx; lz = pt.dz;
      if (dot < 0.9995) lim = Math.min(lim, Math.sqrt((hold * step) / Math.acos(dot) + 2 * dec * Math.max(0, d - step * 1.2 - v * 0.15)));
    }
    if (this.stopEnd) lim = Math.min(lim, left < 2.5 ? 0 : Math.sqrt(2 * dec * 0.7 * (left - 1.5)));
    this.limit = Math.max(lim, this.stopEnd ? 0 : 5);
    // the street ahead: which strip of it is free
    const de = p.de[p.i], e = de >> 1, half = Math.max(0.4, w.net.width[e] / 2 - c.hw - 0.45), lane = clamp(this.lane, -half, half);
    if (this.behind && Math.hypot(this.behind.vel.x, this.behind.vel.z) < 1) this.waitT += 0.1; else if (this.waitT > 0) this.waitT -= 0.05;
    const round = this.waitT > 2, lo = this.bold > 0.5 ? -half : Math.max(-half, round ? -1.6 : lane - 0.9), hi = this.bold > 0.5 ? half : Math.min(half, lane + 1.6), N = this.bold > 0.5 || round ? MAXC : 4, look = Math.min(v * 2.8 + 10, left + 10), rx = -dirz, rz = dirx, sideSpeed = 1 + v * 0.1;
    for (let k = 0; k < N; k++) { const o = k === N - 1 ? lane : lo + ((hi - lo) * k) / (N - 2); cost[k] = Math.abs(o - lane) * (this.bold > 0.5 ? 0.35 : 0.9) + Math.abs(o - this.want) * 0.3; slow[k] = 99; }
    this.behind = null; let nearest = 99;
    for (const b of w.bodies) {
      if (b === c || b === this.target) continue; const dx = b.pos.x - c.pos.x, dz = b.pos.z - c.pos.z; if (dx * dx + dz * dz > look * look) continue; let ax = dx * dirx + dz * dirz, al = p.lat + dx * rx + dz * rz, tx = dirx, tz = dirz; if (ax < -4) continue;
      if (ax > 9) { p.ahead(ax, 0, pt, 0); let ex = (b.pos.x - pt.x) * pt.dx + (b.pos.z - pt.z) * pt.dz; if (Math.abs(ex) > 3) { ax += ex; if (ax < 0) continue; p.ahead(ax, 0, pt, 0); ex = 0; } tx = pt.dx; tz = pt.dz; al = -(b.pos.x - pt.x) * tz + (b.pos.z - pt.z) * tx; }   // where it stands along my way, round the corner too
      if (Math.abs(al) > half + 6) continue; const vj = b.vel.x * tx + b.vel.z * tz, vl = -b.vel.x * tz + b.vel.z * tx, s = Math.abs(-Math.sin(b.heading) * tz - Math.cos(b.heading) * tx), wj = b.hw * (1 - s) + b.hl * s, lj = b.hl * (1 - s) + b.hw * s, gap = ax - c.hl - lj, closing = v - vj;
      if (gap > 6 && closing < 0.6) continue; const t = Math.max(0, gap) / Math.max(0.6, closing); if (t > 3.2 && gap > 9) continue;
      const need = c.hw + wj + (this.bold > 0.5 ? 0.45 : 0.55), ot = al + vl * Math.min(t, 1.4);
      for (let k = 0; k < N; k++) {
        const o = k === N - 1 ? lane : lo + ((hi - lo) * k) / (N - 2), far = o - p.lat, mine = p.lat + clamp(far, -sideSpeed * t, sideSpeed * t); if (Math.abs(mine - ot) > need) continue;
        cost[k] += 6 + 24 * Math.max(0, 1 - t / 3.2); if (gap < -1.2) continue;   // side by side: no reason to brake
        const s2 = Math.max(0, vj) + Math.sqrt(2 * dec * 0.8 * Math.max(0, gap - 2.2)); if (s2 < slow[k]) { slow[k] = s2; if (gap < nearest) { nearest = gap; this.behind = b; } }
      }
    }
    if (this.bold > 0.5) for (const d of [clamp(v * 0.5, 7, 14), clamp(v, 12, 30)]) if (d < left) for (let k = 0; k < N; k++) { const o = k === N - 1 ? lane : lo + ((hi - lo) * k) / (N - 2); p.ahead(d, o, pt, this.cut); if (w.city.blocked(pt.x, pt.z, c.hw + 0.25)) cost[k] += 9; }
    let best = N - 1; for (let k = 0; k < N; k++) if (cost[k] < cost[best] - 1e-3) best = k;
    this.want = best === N - 1 ? lane : lo + ((hi - lo) * best) / (N - 2); this.block = slow[best]; if (this.block > 98) this.behind = null; if (this.bold > 0.5 && this.tries > 0) this.block = Math.max(this.block, 4);   // enough: shove
  }

  /** Straight for a point across whatever ground lies between. */
  direct(dt: number, w: World, x: number, z: number, speed: number) {
    const c = this.car, dx = x - c.pos.x, dz = z - c.pos.z, dist = Math.hypot(dx, dz), v = Math.abs(c.u); this.path.clear();
    if (this.unstick(dt, w, speed)) return;
    if ((this.planT -= dt) <= 0) {
      this.planT += 0.1; if (this.planT < 0) this.planT = 0.1; const to = headingOf(dx, dz), look = Math.min(clamp(v * 0.6 + 4, 6, 28), dist + 1); let best = 1e9; this.behind = null;
      for (let i = 0; i < OFFS.length; i++) {
        const h = to + OFFS[i], sx = Math.sin(h), sz = -Math.cos(h); let q = Math.abs(OFFS[i]) + Math.abs(wrap(h - c.heading)) * 0.12, close = false;
        if (w.city.blocked(c.pos.x + sx * look * 0.45, c.pos.z + sz * look * 0.45, c.hw + 0.3)) { q += 7; close = true; } else if (w.city.blocked(c.pos.x + sx * look, c.pos.z + sz * look, c.hw + 0.3)) q += 2.5;
        for (const b of w.bodies) { if (b === c || b === this.target) continue; const ex = b.pos.x - c.pos.x, ez = b.pos.z - c.pos.z, a = ex * sx + ez * sz; if (a < 1 || a > look) continue; if (Math.abs(ex * -sz + ez * sx) < c.hw + b.hw + 0.6 && v - (b.vel.x * sx + b.vel.z * sz) > 1) q += 1.6 * (1.3 - a / (look + 1)); }
        if (q < best) { best = q; this.dirH = OFFS[i]; this.near = close; }
      }
    }
    const h = headingOf(dx, dz) + this.dirH, r = Math.min(clamp(5 + v * 0.35, 5, 18), Math.max(4, dist)); this.aim(c.pos.x + Math.sin(h) * r, c.pos.z - Math.cos(h) * r);
    const a = Math.abs(this.alpha), hold = c.grip * G * w.wet * (0.5 + 0.55 * this.skill); let go = speed;
    if (a > 0.2) go = Math.min(go, a > 1.4 ? 7 : Math.max(7, Math.sqrt((hold * Math.max(8, dist)) / (2 * Math.sin(a))))); if (this.near) go = Math.min(go, 9);
    this.pedals(go); if (a > 1.35 && v > 13) this.haul(); else if (a > 1.1 && v > 10) { c.handbrake = 1; c.brake = 0; c.throttle = 0.4; }
  }
}
