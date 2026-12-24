// Three violet drivers after the same robberies. Knock one that carries and the passenger changes cars.
import { T } from '../../core/lang.ts';
import type { CarModel, Job } from '../../core/types.ts';
import { headingOf } from '../../core/math.ts';
import { DIMS, spec } from '../data.ts';
import { ArcadeCar } from './arcadeCar.ts';
import { RACER } from './astar.ts';
import { Driver } from './driver.ts';
import { newLoc, type Pt } from './roadnet.ts';
import { laneOf, startPath, wander } from './traffic.ts';
import { free, wouldBeSeen, type World } from './world.ts';

export interface Rival { car: ArcadeCar; drv: Driver; name: string; /** the robber on board */ job: Job | null; /** on the way to */ aim: Job | null; hold: number; rest: number; routeT: number; pickT: number; dead: number }
export interface RivalHooks { take(r: Rival, j: Job): void; /** delivered, or lost with the car */ left(r: Rival, j: Job): void; /** the robber runs for the car: 0 .. 1 in the seat */ board(r: Rival, j: Job, dt: number): number }
const CARS: [CarModel, string][] = [['bmw', T('阿飞')], ['mazda3', T('夜猫')], ['s3', T('老鬼')]], VIOLET = [0x7a2fd0, 0x9a4be0, 0x5a1fa8];
const here = newLoc(), there = newLoc(), pt: Pt = { x: 0, z: 0, dx: 0, dz: 0 };

export class Rivals {
  list: Rival[] = []; private w: World; private hooks: RivalHooks;
  constructor(w: World, hooks: RivalHooks) { this.w = w; this.hooks = hooks; }
  reset(skill: number, grace: number) {
    const w = this.w; this.list = [];
    CARS.forEach(([m, name], i) => {
      const car = new ArcadeCar(), [hl, hw, hh, mass] = DIMS[m]; car.id = w.nextId++;
      car.setup({ role: 'rival', model: m, paint: VIOLET[i], livery: 'rival', hl, hw, hh, mass, top: (spec(m).topKmh / 3.6) * (0.78 + 0.16 * skill), accel: 6.4 + i * 0.7, grip: 1 + 0.05 * i, durability: 150 }); car.headlights = true;
      const r: Rival = { car, drv: new Driver(car, w), name, job: null, aim: null, hold: 0, rest: grace + i * 4, routeT: 0, pickT: 0, dead: 0 }; r.drv.skill = 0.8 * skill; r.drv.bold = 1; r.drv.cut = 0.4;
      this.place(r, true); this.list.push(r); w.bodies.push(car);
    });
  }
  private place(r: Rival, start: boolean): boolean {
    const w = this.w, net = w.net, P = w.player.pos;
    for (let k = 0; k < 60; k++) {
      const e = w.rng.int(net.edges), L = net.len[e]; if (net.rank[e] < 1 || L < 25 || net.comp[net.a[e]] !== net.mainComp) continue;
      net.at(e * 2, L / 2, pt); const lane = laneOf(w, e * 2, true), x = pt.x - pt.dz * lane, z = pt.z + pt.dx * lane, d = Math.hypot(x - P.x, z - P.z);
      if (d < 90 || (k < 40 && (d < 180 || d > 900)) || !free(w, x, z, 9) || w.city.blocked(x, z, 1.3) || (!start && wouldBeSeen(w, x, z))) continue;
      r.car.place(x, z, headingOf(pt.dx, pt.dz), w.city); r.drv.reset(); r.routeT = 0; return true;
    }
    return false;
  }
  of(b: unknown): Rival | null { for (const r of this.list) if (r.car === b) return r; return null; }
  /** Out of the game for a while: spun round, the passenger is out. */
  spin(r: Rival, t = 3.2) { r.car.stun = t; r.car.loose = t; r.car.yawRate += this.w.rng.next() < 0.5 ? 2.5 : -2.5; r.job = r.aim = null; r.hold = 0; r.rest = t + 7; r.drv.path.clear(); }

  update(dt: number, jobs: Job[]) {
    const w = this.w, city = w.city;
    for (const r of this.list) {
      const c = r.car, D = r.drv; r.rest -= dt; r.pickT -= dt; r.routeT -= dt; c.nitro = false;
      if (c.stun <= 0 && !c.wrecked) for (const s of w.smokes) if (Math.hypot(c.pos.x - s.x, c.pos.z - s.z) < s.r) { c.stun = 2; break; }
      if (c.wrecked) {
        if (r.job) { this.hooks.left(r, r.job); r.job = null; }
        if ((r.dead += dt) > 14 && !wouldBeSeen(w, c.pos.x, c.pos.z) && this.place(r, false)) { c.health = c.durability; c.damage = 0; c.wrecked = false; r.dead = 0; r.rest = 8; }
      }
      if (c.wrecked || c.stun > 0) { c.throttle = 0; c.step(dt, city, w.wet); continue; }
      if (D.stuckFor > 8 && !wouldBeSeen(w, c.pos.x, c.pos.z)) this.place(r, false);
      if (r.job && r.job.state !== 'taken') r.job = null; if (r.aim && r.aim.state !== 'waiting') { r.aim = null; r.hold = 0; }
      if (!r.job && !r.aim && r.rest <= 0 && r.pickT <= 0) {
        r.pickT = 1.2; let bd = 750; for (const j of jobs) { if (j.legal || j.state !== 'waiting' || this.wanted(j)) continue; const d = Math.hypot(c.pos.x - j.pickup.x, c.pos.z - j.pickup.z); if (d < bd && d / 15 < j.timeLeft) { bd = d; r.aim = j; } } if (r.aim) r.routeT = 0;
      }
      const goal = r.job ? r.job.dropoff : r.aim ? r.aim.pickup : null;
      if (!goal) { // cruising for work
        if (D.path.done) startPath(D.path, w, c); if (D.path.n - D.path.i < 3) wander(D.path, w, 4, 0.3); D.stopEnd = false; D.lane = D.path.done ? 0 : laneOf(w, D.path.de[D.path.i], true);
        if (!D.follow(dt, w, 17)) { w.net.locate(c.pos.x, c.pos.z, here); D.direct(dt, w, here.x, here.z, 7); } c.step(dt, city, w.wet); continue;
      }
      const d = Math.hypot(goal.x - c.pos.x, goal.z - c.pos.z);
      if (d < goal.r + 1.5) { // at the kerb
        D.stop(); if (r.aim) r.hold = this.hooks.board(r, r.aim, dt); else if (Math.abs(c.u) < 4) r.hold += dt / 0.6; if (r.hold >= 1) { r.hold = 0; r.routeT = 0; if (r.job) { const j = r.job; r.job = null; r.rest = w.rng.range(7, 15); this.hooks.left(r, j); } else if (r.aim) { r.job = r.aim; r.aim = null; this.hooks.take(r, r.job); } }
        c.step(dt, city, w.wet); continue;
      }
      if (d < 34 && !city.sightBlocked(c.pos.x, c.pos.z, goal.x, goal.z)) D.direct(dt, w, goal.x, goal.z, Math.max(4, d * 0.5));
      else {
        if (r.routeT <= 0 || D.path.done) { r.routeT = 0.9 + w.rng.next() * 0.3; w.net.locate(c.pos.x, c.pos.z, here, c.fx, c.fz); w.net.locate(goal.x, goal.z, there, 0, 0, 1); w.router.route(D.path, here, c.fx, c.fz, there, RACER, c.u); }
        D.stopEnd = true; D.lane = D.path.left() < 60 ? 3 : 1.6; if (!D.follow(dt, w, c.top)) D.direct(dt, w, goal.x, goal.z, 9);
      }
      c.nitro = !!r.job && c.throttle > 0.95 && c.u > 25; c.step(dt, city, w.wet, c.nitro ? 1.15 : 1);
    }
  }
  private wanted(j: Job) { for (const o of this.list) if (o.aim === j) return true; return false; }
}
