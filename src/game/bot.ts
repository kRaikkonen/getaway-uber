// An autopilot that plays: a mediocre driver with a plan. Tests, balance statistics and dev/game.html use it.
import type { Controls, Job, Poi, TierId } from '../core/types.ts';
import { Driver } from './ai/driver.ts';
import { RACER, Router } from './ai/astar.ts';
import { newLoc } from './ai/roadnet.ts';
import type { FakePlayer } from './fakePlayer.ts';
import type { Game } from './game.ts';

export const controls = (): Controls => ({ steer: 0, throttle: 0, brake: 0, handbrake: 0, nitro: false, press: { smoke: false, engine: false, camera: false, impound: false, refuel: false, tow: false, stash: false, horn: false, pause: false, crank: false } });
export interface Plan { /** deliveries before going home */ greed: number; /** takes robberies at all */ heists: boolean; fares: boolean; maxTier: number; steal: boolean; pit: boolean; /** stands still when chased */ surrender: boolean; /** backs up, floors it, whatever is there */ reckless: boolean; hide: boolean; smoke: boolean }
export const PLAN: Plan = { greed: 3, heists: true, fares: true, maxTier: 3, steal: false, pit: false, surrender: false, reckless: false, hide: true, smoke: true };
const here = newLoc(), there = newLoc(), tmp = newLoc(), WARY = { ...RACER, avoid: 4, uturn: 420 };

export class Bot {
  c = controls(); drv: Driver; mode = ''; plan: Plan; skill: number; private g: Game; private p: FakePlayer; private routeT = 0; private gx = 0; private gz = 0; private fleeT = 0; private tick = 0; private crank = 0; private hiding = false; private hidT = 0; private router: Router; private jobId = 0; private leg = -1; private wx = 0; private wz = 0; private wedged = 0; private wigT = 0; private wigD = 1; private wigS = 0;
  constructor(g: Game, p: FakePlayer, plan: Partial<Plan> = {}, skill = 0.72) { this.g = g; this.p = p; this.plan = { ...PLAN, ...plan }; this.skill = skill; this.drv = new Driver(p, g.world); this.router = new Router(g.world.net); this.drv.bold = 1; this.drv.cut = 0.5; this.drv.skill = skill; }
  private poi(kind: Poi['kind'], far = false): Poi | null { let b: Poi | null = null, bd = 1e9; for (const q of this.g.city.pois) { if (q.kind !== kind) continue; let d = Math.hypot(q.x - this.p.pos.x, q.z - this.p.pos.z); if (far) for (const c of this.g.police.cops) if (Math.hypot(q.x - c.car.pos.x, q.z - c.car.pos.z) < 90) d += 600; if (d < bd) { bd = d; b = q; } } return b; }
  /** Drives to a place and stops in it. */
  private to(dt: number, x: number, z: number, r: number, top: number, stop = true) {
    const w = this.g.world, p = this.p, D = this.drv, d = Math.hypot(x - p.pos.x, z - p.pos.z); if (Math.hypot(x - this.gx, z - this.gz) > 1) { this.gx = x; this.gz = z; this.routeT = 0; }
    if (stop && d < r * 0.7) { D.stop(); return; }
    // out of a building the way its door faces
    if (d > 30) for (const q of this.g.city.pois) if ((q.kind === 'hide' || q.kind === 'garage' || q.kind === 'paint') && Math.hypot(q.x - p.pos.x, q.z - p.pos.z) < q.r) { this.leave(dt, q); return; }
    if (d < 38 && !w.city.sightBlocked(p.pos.x, p.pos.z, x, z)) { D.direct(dt, w, x, z, stop ? Math.max(3.5, d * 0.55) : top); return; }
    if ((this.routeT -= dt) <= 0 || D.path.done) { this.routeT = 1.1; w.net.locate(p.pos.x, p.pos.z, here, p.fx, p.fz); w.net.locate(x, z, there, 0, 0, 1); this.shun(); this.router.route(D.path, here, p.fx, p.fz, there, WARY, p.u); }
    D.stopEnd = stop; D.lane = 1.5; if (!D.follow(dt, w, top)) D.direct(dt, w, x, z, 9);
  }
  step(dt: number): Controls {
    const g = this.g, p = this.p, c = this.c, P = c.press, v = g.view, s = v.survival, D = this.drv, w = g.world; for (const k in P) (P as any)[k] = false; this.tick++; c.nitro = false; if (!s) return c;
    if (v.phase === 'race' && v.race) { if (v.race.countdown > 0) { c.throttle = 1; c.brake = 0; c.steer = 0; c.handbrake = 0; return c; } D.skill = this.skill; D.cut = 0.9; D.lane = 0; D.stopEnd = false; if ((this.routeT -= dt) <= 0 || D.path.done || this.leg !== v.race.next) { this.routeT = 1.5; this.leg = v.race.next; g.race!.way(D.path, p, this.leg); } const q = v.race.checkpoints[v.race.next]; if (q && !D.follow(dt, w, 90)) D.direct(dt, w, q.x, q.z, 14); if (this.plan.surrender) D.stop(); c.nitro = p.u > 15 && p.throttle > 0.9 && Math.abs(p.steer) < 0.25; }
    else if (v.raid) this.raid(dt);
    // wedged somewhere for a quarter of a minute: any way out will do
    if (Math.hypot(p.pos.x - this.wx, p.pos.z - this.wz) > 7 || this.mode === 'hidden' || this.mode === 'lie low' || this.mode === 'wait' || this.mode === 'surrender' || s.refuel > 0) { this.wx = p.pos.x; this.wz = p.pos.z; this.wedged = 0; } else this.wedged += dt;
    if (this.wedged > 14 && !this.plan.reckless) { if ((this.wigT -= dt) <= 0) { this.wigT = w.rng.range(0.8, 2.6); this.wigD = -this.wigD; this.wigS = w.rng.int(3) - 1; } const back = this.wigD < 0; p.reverse = back; p.throttle = back ? 0 : 0.8; p.brake = back ? 0.8 : 0; p.handbrake = 0; p.steer = this.wigS; }
    c.steer = p.steer; c.throttle = p.throttle; c.brake = p.brake; c.handbrake = p.handbrake; if (p.reverse) { c.throttle = 0; }
    if (s.stalled) { c.throttle = 0; if (--this.crank <= 0) { this.crank = 14; P.crank = true; } }
    if (s.canRescue && s.refuel === 0 && s.fuel < s.tank * 0.06 && (v.raid?.heat ?? 0) < 0.5) P.refuel = true; if (s.fuel <= 0 && s.refuel === 0 && this.tick % 60 === 0) P.refuel = true;
    if (s.refuel > 0) { c.throttle = 0; c.brake = p.u > 0.3 ? 1 : 0; } return c;
  }
  private raid(dt: number) {
    const g = this.g, r = g.view.raid!, p = this.p, D = this.drv, P = this.c.press, plan = this.plan, s = g.view.survival!, x = p.pos.x, z = p.pos.z, v = p.speed; D.skill = r.active?.legal ? this.skill * 0.62 : this.skill;
    if (r.time < 1) this.home = null; if (this.hiding && r.heat <= 0) { this.hiding = false; }
    if (plan.surrender && r.heat > 0) { this.mode = 'surrender'; D.stop(); return; }
    if (plan.reckless && g.raid!.s.time > 3) { this.mode = 'reckless'; const q = g.raid!.s.time % 8; if (q < dt) this.rockS = g.world.rng.int(2) * 2 - 1; p.reverse = q < 1.8; p.throttle = q < 1.8 ? 0 : 1; p.brake = q < 1.8 ? 1 : 0; p.handbrake = 0; p.steer = q < 2.6 ? this.rockS : 0; return; }
    const near = g.police.nearest; if (plan.smoke && r.pursuit === 'CHASE' && near < 14 && s.smokes > 0 && v > 9 && this.tick % 90 === 0) P.smoke = true; this.c.nitro = r.pursuit === 'CHASE' && p.throttle > 0.9 && p.u > 12 && Math.abs(p.steer) < 0.3 && s.nitro > 15;
    if (this.mode !== 'hidden' && this.rock(dt, near)) return; const top = r.active?.legal ? 19 : r.active || r.heat > 0 ? 60 : 24;
    if (r.active) { this.mode = 'deliver'; const q = r.active.dropoff; this.to(dt, q.x, q.z, 9, top); return; }
    if (plan.steal && r.impound && !r.impound.taken && g.view.profile.cash + r.earned >= 1000) { this.mode = 'steal'; const q = r.impound.poi; this.to(dt, q.x, q.z, 14, top); if (r.impound.near && v < 8) P.impound = true; return; }
    if (r.heat > 0.01) { this.flee(dt, near); return; } this.hiding = false; if (g.surv!.engineOff && this.tick % 20 === 0) P.engine = true;
    if (s.fuel < s.tank * 0.22) { const f = this.poi('fuel'); if (f) { this.mode = 'fuel'; this.to(dt, f.x, f.z, f.r, 26); return; } }
    if (g.raid!.delivered >= plan.greed || (g.raid!.stolen && r.canExtract) || s.durability < s.durabilityMax * 0.35 || r.time > 600) { const q = (this.home ??= this.poi('garage')!); this.mode = 'home'; this.to(dt, q.x, q.z, q.r, 27); return; }
    if (plan.pit) for (const q of g.rivals.list) if (q.job && q.car.stun <= 0) { this.mode = 'pit'; const d = Math.hypot(q.car.pos.x - x, q.car.pos.z - z); if (d < 45) { D.target = q.car; D.direct(dt, g.world, q.car.pos.x + q.car.vel.x * 0.3, q.car.pos.z + q.car.vel.z * 0.3, 60); } else { D.target = null; this.to(dt, q.car.pos.x, q.car.pos.z, 1, 60, false); } return; } D.target = null;
    let best: Job | null = null, bs = 1e9; for (const j of r.jobs) { if (j.state !== 'waiting' || (j.legal ? !plan.fares : !plan.heists || j.tier > plan.maxTier)) continue; const d = Math.hypot(j.pickup.x - x, j.pickup.z - z); if (!j.legal && d / 13 > j.timeLeft - 3) continue; const q = d - (j.legal ? 0 : 250 + j.tier * 60) - (j.hold > 0 ? 300 : 0) - (this.jobId === j.id ? 200 : 0); if (q < bs) { bs = q; best = j; } }
    if (best) { this.jobId = best.id; this.mode = 'pickup'; this.to(dt, best.pickup.x, best.pickup.z, 9, 27); } else { this.mode = 'wait'; if (Math.abs(p.u) > 0.5) D.stop(); else { p.throttle = 0; p.brake = 0; p.reverse = false; } }
  }
  private leave(dt: number, q: Poi) {
    const p = this.p, D = this.drv, x = q.x + Math.sin(q.heading) * 22, z = q.z - Math.cos(q.heading) * 22, dx = x - p.pos.x, dz = z - p.pos.z, a = dx * p.fx + dz * p.fz;
    if (a > 0 || this.g.world.net.locate(p.pos.x, p.pos.z, tmp).dist < 8) { D.direct(dt, this.g.world, x, z, 8); return; } D.path.clear(); p.throttle = 0; p.brake = 0.7; p.reverse = true; p.handbrake = 0; const s = (dx * -p.fz + dz * p.fx) / Math.hypot(dx, dz); p.steer = Math.max(-1, Math.min(1, s * 2));
  }
  /** Boxed in: rock the car out, forwards and back, wheel to the open side. */
  private rock(dt: number, near: number): boolean {
    const p = this.p, g = this.g; if (this.rockT > 0) this.rockT -= dt;
    else if (p.speed < 3 && near < 9 && g.police.heat > 0) { // the way with the most air
      this.rockT = 1.3; let best = -1e9;
      for (const d of [1, -1]) for (const s of [0, 1, -1]) { let q = this.rockD === d ? 0 : 1.5; for (const l of [4, 6.5]) { const h = p.heading + s * d * l * 0.09, x = p.pos.x + Math.sin(h) * d * l, z = p.pos.z - Math.cos(h) * d * l; if (g.city.blocked(x, z, 1)) q -= 6; for (const b of g.world.bodies) if (b !== p) q -= Math.max(0, 4 - Math.hypot(b.pos.x - x, b.pos.z - z)); } if (q > best) { best = q; this.rockD = d; this.rockS = s; } }
    } else return false;
    const back = this.rockD < 0; p.reverse = back; p.throttle = back ? 0 : 1; p.brake = back ? 1 : 0; p.handbrake = 0; p.steer = this.rockS; this.mode = 'rock'; return true;
  }
  private rockT = 0; private rockD = 1; private home: Poi | null = null; private rockS = 1;
  /** Streets with police on them, as seen on the radar. */
  private shun() { const R = this.router, g = this.g, net = g.world.net; R.clearAvoid(); if (g.police.heat <= 0) return; for (const b of g.police.roadblocks) { net.locate(b.x, b.z, tmp); if (tmp.edge >= 0) R.avoid(tmp.edge); } for (const c of g.police.cops) if (c.dist < 450 && c.dist > 25) { net.locate(c.car.pos.x, c.car.pos.z, tmp); if (tmp.edge < 0) continue; R.avoid(tmp.edge); for (const n of [net.a[tmp.edge], net.b[tmp.edge]]) for (let i = net.adjStart[n]; i < net.adjStart[n + 1]; i++) if (net.len[net.adj[i] >> 1] < 60) R.avoid(net.adj[i] >> 1); } }
  private flee(dt: number, near: number) {
    const g = this.g, p = this.p, r = g.view.raid!, w = g.world, D = this.drv, cool = r.pursuit === 'COOLDOWN'; this.fleeT -= dt;
    if (this.hiding) { this.hidT += dt; if (near < 26 && r.pursuit === 'CHASE') { this.hiding = false; if (g.surv!.engineOff) this.c.press.engine = true; } else { this.mode = 'hidden'; D.stop(); if (p.speed < 1 && !g.surv!.engineOff && this.tick % 20 === 0) this.c.press.engine = true; return; } }
    if (this.plan.hide && cool) { const h = this.poi('hide', true); if (h && Math.hypot(h.x - p.pos.x, h.z - p.pos.z) < 420) { this.mode = 'to hide'; this.to(dt, h.x, h.z, h.r, 34); if (Math.hypot(h.x - p.pos.x, h.z - p.pos.z) < h.r) { this.hiding = true; this.hidT = 0; } return; } if (near > 160) { this.mode = 'lie low'; D.stop(); return; } }
    this.mode = 'flee'; if (this.fleeT <= 0 || Math.hypot(this.gx - p.pos.x, this.gz - p.pos.z) < 60) { // the junction farthest from every uniform
      this.fleeT = 25; let best = -1e9, bx = this.gx, bz = this.gz; for (let k = 0; k < 18; k++) { const n = w.rng.int(w.net.nodes); if (w.net.comp[n] !== w.net.mainComp) continue; const x = w.net.nx[n], z = w.net.nz[n], d = Math.hypot(x - p.pos.x, z - p.pos.z); if (d < 180 || d > 800) continue; let s = ((x - p.pos.x) * p.fx + (z - p.pos.z) * p.fz) * 0.7; for (const c of g.police.cops) if (c.dist < 400) s += Math.min(400, Math.hypot(c.car.pos.x - x, c.car.pos.z - z)) / 3; if (s > best) { best = s; bx = x; bz = z; } }
      this.gx = bx; this.gz = bz; this.routeT = 0;
    }
    this.to(dt, this.gx, this.gz, 8, 62, false);
  }
}

// ------------------------------------------------------------------ running it
export interface RaidStat { tier: TierId; outcome: string; time: number; cash: number; heists: number; fares: number; chases: number[]; stuckCops: number; copSeconds: number; stuckSeconds: number; maxHeat: number; spikes: number; near: number; hijacks: number; bad: string[]; inView: number; ms: number; steps: number; peakCars: number }
/** Plays one raid to its end (or `limit` seconds, then gives up). watch: called after every step. */
export function playRaid(g: Game, p: FakePlayer, bot: Bot, tier: TierId, limit = 900, dt = 1 / 60, watch?: (t: number) => void): RaidStat {
  const st: RaidStat = { tier, outcome: 'timeout', time: 0, cash: 0, heists: 0, fares: 0, chases: [], stuckCops: 0, copSeconds: 0, stuckSeconds: 0, maxHeat: 0, spikes: 0, near: 0, hijacks: 0, bad: [], inView: 0, ms: 0, steps: 0, peakCars: 0 };
  const off = [g.events.on('puncture', () => st.spikes++), g.events.on('nearMiss', () => st.near++), g.events.on('steal', () => st.hijacks++)], ok = g.cmd({ t: 'start', tier }); if (!ok.ok) { st.outcome = 'refused: ' + ok.why; off.forEach((f) => f()); return st; }
  let chase = 0; const b = g.city.bounds, stuck = new Set<number>();
  for (let t = 0; t < limit && g.view.phase === 'raid'; t += dt) {
    p.step(dt, bot.step(dt), g.mods()); const t0 = performance.now(); g.update(dt, bot.c); st.ms += performance.now() - t0; st.steps++; const r = g.raid; if (!r) break; st.time = r.s.time; watch?.(t);
    st.maxHeat = Math.max(st.maxHeat, r.s.heat); st.heists = r.heists; st.fares = r.legal; st.peakCars = Math.max(st.peakCars, g.world.bodies.length);
    if (r.s.heat > 0) chase += dt; else if (chase) { st.chases.push(chase); chase = 0; }
    for (const c of g.world.bodies) if (!(Number.isFinite(c.pos.x) && Number.isFinite(c.pos.z) && Number.isFinite(c.pos.y) && Number.isFinite(c.heading) && Number.isFinite(c.vel.x))) { if (st.bad.length < 5) st.bad.push(`NaN ${c.role}`); } else if (c.pos.x < b.x0 - 1 || c.pos.x > b.x1 + 1 || c.pos.z < b.z0 - 1 || c.pos.z > b.z1 + 1) { if (st.bad.length < 5) st.bad.push(`outside ${c.role} ${c.pos.x.toFixed(0)},${c.pos.z.toFixed(0)}`); }
    for (const c of g.police.cops) if (c.mode !== 'block' && !c.car.wrecked && c.car.stun <= 0) { st.copSeconds += dt; if (c.drv.stuckFor > 5) { st.stuckSeconds += dt; if (!stuck.has(c.car.id)) { stuck.add(c.car.id); st.stuckCops++; } } }
  }
  if (g.view.phase === 'raid') g.cmd({ t: 'abandon' }); else st.outcome = g.view.result!.outcome; if (chase) st.chases.push(chase); st.cash = g.view.result?.cash ?? 0; off.forEach((f) => f()); g.cmd({ t: 'continue' }); return st;
}
export class MemoryStore { m = new Map<string, string>(); getItem(k: string) { return this.m.get(k) ?? null; } setItem(k: string, v: string) { this.m.set(k, v); } removeItem(k: string) { this.m.delete(k); } }
