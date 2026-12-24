// The car as a machine that fails: fuel, body, reliability, tyres, nitro. Turns all of it into the player's VehicleMods.
import { T } from '../core/lang.ts';
import type { Controls, GameEvents, PlayerVehicle, RepairPart, Survival, VehicleMods } from '../core/types.ts';
import type { Bus } from '../core/events.ts';
import type { Rng } from '../core/math.ts';
import { STALLS, type Effective } from './data.ts';

export const SMOKE_AT = 0.6, STEER_AT = 0.4, POWER_AT = 0.3, LEAK_AT = 0.35, LOW_FUEL = 0.15;
export const FLAT_TIME = 10.5, FLAT_SPEED = 0.58, RUNFLAT_TIME = 3.5, RUNFLAT_SPEED = 0.82;
const NITRO_BURN = 28, NITRO_FILL = 4.5;

export class SurvivalSim {
  s: Survival; mods: VehicleMods = { maxSpeedMult: 1, torqueMult: 1, gripMult: 1, steerBias: 0, brakeMult: 1, engineEnabled: true, nitroActive: false };
  /** breakdowns that need the starter */ stalls = STALLS; /** the driver switched it off */ engineOff = false; wrecked = false; smokeWait = 0;
  private quiet = 3; private t = 0; private crankWait = 0; private gas = false; private air = 0; private nitroLock = false; private refuelling = 0; private outTold = false;
  constructor(public e: Effective, dur: number, fuel: number, rel: number, private rng: Rng, private events: Bus<GameEvents>) {
    this.s = { fuel, tank: e.tank, durability: dur, durabilityMax: e.durability, reliability: rel, stalled: false, cranks: 0, cranksNeeded: 3, misfire: 0, puncture: 0, nitro: e.nitro, nitroMax: e.nitro, smokes: e.smokes, refuel: 0, canRescue: false, canTow: false };
  }
  /** Another car under the same driver: the object stays, the UI holds it. */
  swap(e: Effective, dur: number, fuel: number, rel: number) {
    this.e = e; Object.assign(this.s, { fuel, tank: e.tank, durability: dur, durabilityMax: e.durability, reliability: rel, stalled: false, cranks: 0, misfire: 0, puncture: 0, nitro: e.nitro, nitroMax: e.nitro, smokes: e.smokes, refuel: 0 }); this.engineOff = false; this.refuelling = 0; this.quiet = 5;
  }
  get running() { return !this.s.stalled && !this.engineOff && this.s.fuel > 0 && !this.wrecked; }
  /** force: closing speed m/s. */
  hurt(amount: number): boolean {
    if (this.wrecked || amount <= 0) return false; const d = amount * this.e.resist; this.s.durability = Math.max(0, this.s.durability - d);
    if (d > 6 && !this.e.neverStall) this.s.reliability = Math.max(15, this.s.reliability - d * 0.12); if (this.s.durability <= 0) this.wrecked = true; return this.wrecked;
  }
  /** false: these tyres do not care. */
  spikes(): boolean { if (this.e.spikeProof) return false; this.s.puncture = this.e.runFlat ? RUNFLAT_TIME : FLAT_TIME; this.events.emit('puncture', {}); return true; }
  nearMiss() { this.s.nitro = Math.min(this.s.nitroMax, this.s.nitro + this.s.nitroMax * 0.22); }
  /** Points short of whole: seconds of a flat, body, reliability. */
  missing(k: RepairPart): number { const s = this.s; return k === 'tyre' ? s.puncture : Math.max(0, k === 'body' ? s.durabilityMax - s.durability : this.e.reliability - s.reliability); }
  /** n points of work on it. An engine made whole runs again. */
  mend(k: RepairPart, n: number) {
    const s = this.s, left = this.missing(k) - n, done = left < 1e-6;
    if (k === 'tyre') s.puncture = done ? 0 : left; else if (k === 'body') s.durability = done ? Math.max(s.durability, s.durabilityMax) : s.durabilityMax - left;
    else { s.reliability = done ? Math.max(s.reliability, this.e.reliability) : this.e.reliability - left; if (done) { s.misfire = 0; s.stalled = false; s.cranks = 0; this.quiet = Math.max(this.quiet, 4); } }
  }
  addFuel(l: number) { this.s.fuel = Math.min(this.s.tank, this.s.fuel + l); this.outTold = false; }

  /** wet: grip factor of the weather on the surface under the car; rescue pays and returns litres. */
  update(dt: number, c: Controls, p: PlayerVehicle, heat: number, tow: boolean, wet: number, say: (t: string, tone: 'info' | 'bad' | 'good') => void, rescue: () => number) {
    const s = this.s, e = this.e, v = Math.hypot(p.vel.x, p.vel.z), ratio = s.durability / s.durabilityMax, gas = c.throttle > 0.5, tap = gas && !this.gas; this.gas = gas; this.t += dt;
    if (this.quiet > 0) this.quiet -= dt; if (this.crankWait > 0) this.crankWait -= dt; if (this.smokeWait > 0) this.smokeWait -= dt; if (s.misfire > 0) s.misfire = Math.max(0, s.misfire - dt); if (s.puncture > 0) s.puncture = Math.max(0, s.puncture - dt);
    // the starter
    if (s.stalled) {
      s.cranksNeeded = s.reliability < 45 ? 4 : 3;
      if ((c.press.crank || c.press.engine || tap) && this.crankWait <= 0 && s.fuel > 0) { this.crankWait = 0.12; s.cranks++; const ok = s.cranks >= s.cranksNeeded; this.events.emit('crank', { ok }); if (ok) { s.stalled = false; s.cranks = 0; this.quiet = 5.5; say(T('打着火了，走！'), 'good'); } }
    } else if (c.press.engine) { this.engineOff = !this.engineOff; say(this.engineOff ? T('已熄火') : T('已点火'), 'info'); if (!this.engineOff) this.events.emit('crank', { ok: true }); }
    else if (this.engineOff && tap) { this.engineOff = false; this.events.emit('crank', { ok: true }); }
    // fuel
    if (s.fuel <= 0 && !this.outTold) { this.outTold = true; say(T('没油了！快叫应急送油'), 'bad'); }
    const nitroAsk = c.nitro && c.throttle > 0.1 && this.running && s.misfire <= 0; if (s.nitro < 1) this.nitroLock = true; else if (!c.nitro || s.nitro > s.nitroMax * 0.12) this.nitroLock = false; const nitro = nitroAsk && !this.nitroLock;
    if (this.running) s.fuel = Math.max(0, s.fuel - e.burn * Math.max(0.02, c.throttle) * (nitro ? 1.45 : 1) * (ratio < LEAK_AT ? 1.35 : 1) * dt);
    s.nitro = nitro ? Math.max(0, s.nitro - NITRO_BURN * dt) : Math.min(s.nitroMax, s.nitro + NITRO_FILL * dt);
    // wear: load, nitro, hard landings
    if (!e.neverStall) { let wear = this.running ? 0.035 * c.throttle + (nitro ? 0.24 : 0) + (p.slip > 0.5 ? 0.03 : 0) : 0; s.reliability = Math.max(15, s.reliability - wear * dt); }
    if (p.airborne) this.air += dt; else { if (this.air > 0.35) { const k = Math.min(2, this.air); if (!e.neverStall) s.reliability = Math.max(15, s.reliability - k * 2.2); if (k > 0.8) this.hurt((k - 0.6) * 14); } this.air = 0; }
    // failure: only when it is asked for something
    if (!e.neverStall && this.running && this.quiet <= 0 && s.misfire <= 0 && (c.throttle > 0.75 || nitro) && s.reliability < 92) {
      const u = (92 - s.reliability) / 100, rate = u * u * 0.42 * (nitro ? 2.3 : 1) * (ratio < 0.4 ? 1.8 : 1) * (tap ? 12 : 1);
      if (this.rng.next() < rate * dt) {
        if (this.rng.next() < (s.reliability < 60 ? 0.38 : 0.2)) { if (this.stalls) { s.stalled = true; s.cranks = 0; s.cranksNeeded = s.reliability < 45 ? 4 : 3; this.quiet = 7.5; this.events.emit('stall', {}); say(T('熄火了！连续点火'), 'bad'); } }
        else { s.misfire = 0.7; this.quiet = 4.2; this.events.emit('misfire', {}); }
      }
    }
    // help on the road
    const low = s.fuel < s.tank * LOW_FUEL; s.canRescue = low && this.refuelling <= 0; s.canTow = low && heat < 0.05 && tow;
    if (c.press.refuel && !this.refuelling) { if (low) { this.refuelling = 2.5; say(v > 2 ? T('先停稳，才能加油') : T('送油的来了，别动'), 'info'); } else say(T('油还够，不用送油'), 'info'); }
    if (this.refuelling > 0) { if (v < 2) this.refuelling -= dt; else this.refuelling = Math.min(2.5, this.refuelling + dt * 0.5); if (!low) this.refuelling = 0; else if (this.refuelling <= 0) { this.refuelling = 0; const l = rescue(); this.addFuel(l); s.stalled = false; this.engineOff = false; this.quiet = 4; this.events.emit('refuelled', {}); } }
    s.refuel = this.refuelling > 0 ? 1 - this.refuelling / 2.5 : 0;
    // what the car feels
    const m = this.mods, flat = s.puncture > 0;
    m.engineEnabled = this.running && s.misfire <= 0; m.nitroActive = nitro; m.maxSpeedMult = e.speed * (flat ? (e.runFlat ? RUNFLAT_SPEED : FLAT_SPEED) : 1); m.torqueMult = e.torque * (ratio < POWER_AT ? 0.72 : 1);
    m.gripMult = e.grip * wet * (flat ? (e.runFlat ? 0.85 : 0.5) : 1); m.brakeMult = e.brake * (flat ? 0.75 : 1);
    m.steerBias = (ratio < STEER_AT ? 0.045 * Math.sin(this.t * 0.7) + 0.03 : 0) + (flat ? (e.runFlat ? 0.04 : 0.12) * Math.sin(this.t * 6) : 0);
    p.damage = 1 - ratio; p.punctured = flat; p.nitro = nitro;
  }
}
