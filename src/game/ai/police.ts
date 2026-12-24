// The police: heat, the chase / cooldown / bust state machine, and the units. Units share one radio (`known`), so whoever sees the
// player tells the rest. Tails push and PIT, interceptors take the parallel streets to a crossing ahead, at three stars the road ahead
// is closed, at four the rhinos come. Between two attacks a unit falls back: the pressure comes in waves.
import type { CarBody, Pursuit, Roadblock } from '../../core/types.ts';
import { clamp, headingOf, lerp } from '../../core/math.ts';
import { ArcadeCar } from './arcadeCar.ts';
import { FLANK, POLICE } from './astar.ts';
import { Driver } from './driver.ts';
import { newLoc, type Loc, type Pt } from './roadnet.ts';
import { laneOf, startPath, wander } from './traffic.ts';
import { free, hiddenFrom, wouldBeSeen, type World } from './world.ts';

export type CopKind = 'cop' | 'interceptor' | 'suv';
export type CopMode = 'patrol' | 'pursue' | 'cutoff' | 'search' | 'divert' | 'block';
export interface Cop {
  car: ArcadeCar; drv: Driver; kind: CopKind; mode: CopMode; sees: boolean; eyeT: number; routeT: number; gx: number; gz: number; goal: boolean;
  /** seconds until it attacks again */ strike: number; /** how long this attack has lasted */ push: number; side: number; blind: number;
  mark: ArcadeCar | null; markT: number; block: Roadblock | null; dead: number; dist: number; slot: number; age: number;
}
export interface PoliceSetup { heat: number; skill: number; count: number; max: number; roadblock: number; bust: number; sight: number; /** stars per second of chase, up to growTo */ grow: number; growTo: number; /** cools slower */ cool: number; /** what the hunted car can do, m/s and m/s²: the garage at the station keeps up with it */ rival?: { top: number; accel: number } }
export interface Quarry { car: ArcadeCar; carrying: boolean }
const KINDS: Record<CopKind, { /** taken in turn */ models: CarBody['model'][]; paint: number; hl: number; hw: number; hh: number; mass: number; top: number; accel: number; grip: number; durability: number }> = {
  cop: { models: ['crownvic', 'chargerpd', 's4', 'explorerpd'], paint: 0x15171b, hl: 2.22, hw: 0.88, hh: 0.6, mass: 1750, top: 50, accel: 7, grip: 0.98, durability: 115 },
  interceptor: { models: ['wrx', 'chargerpd', 'r8', 'm5', 'gtr_pro'], paint: 0x15171b, hl: 2.27, hw: 0.89, hh: 0.6, mass: 1680, top: 61, accel: 9, grip: 1.1, durability: 135 },
  suv: { models: ['tahoepd', 'explorerpd'], paint: 0x0d0f12, hl: 2.59, hw: 1, hh: 0.9, mass: 2850, top: 53, accel: 7.6, grip: 1, durability: 260 },
};
/** their share of the hunted car's speed and pull, before the tier's skill */
const MATCH: Record<CopKind, number> = { cop: 0.96, interceptor: 1.1, suv: 0.98 };
/** units on the street by stars */
const COUNT = [2, 3, 5, 6, 8, 10];
const here: Loc = newLoc(), there: Loc = newLoc(), pt: Pt = { x: 0, z: 0, dx: 0, dz: 0 };
const NR = 24, /** street that one car across it closes */ CARLEN = 4.9;

export class Police {
  heat = 0; state: Pursuit = 'CLEAR'; cooldown = 0; bust = 0; lost = 0; seen = false; pinning = 0; nearest = 1e9;
  cops: Cop[] = []; roadblocks: Roadblock[] = []; known = { x: 0, z: 0, vx: 0, vz: 0, age: 99 };
  /** the street the player will probably take: nodes with the distance to them, and the directed edges */
  rn = 0; rnode = new Int32Array(NR); rdist = new Float32Array(NR); redge = new Int32Array(NR);
  /** set by the rules */ hidden = false; inHide = false; frozen = false;
  onSpikes: () => void = () => {}; onDivert: () => void = () => {}; onRoadblock: (b: Roadblock) => void = () => {};
  /** statistics */ spawnedInView = 0; hits = 0;
  private cfg: PoliceSetup = { heat: 0, skill: 1, count: 1, max: 10, roadblock: 14, bust: 3, sight: 180, grow: 0.03, growTo: 5, cool: 1 };
  private think = 0; private spawnT = 0; private blockT = 0; private blockId = 1; private px = 0; private pz = 0; private spikeT = 0; private pool: Cop[] = [];
  constructor(private w: World) {}

  reset(cfg: PoliceSetup) {
    const P = this.w.player; this.cfg = cfg; this.heat = cfg.heat; this.state = 'CLEAR'; this.cooldown = this.bust = this.lost = 0; this.cops.length = 0; this.pool.length = 0; this.roadblocks.length = 0; this.think = 0; this.spawnT = 0; this.blockT = cfg.roadblock * 0.7; this.hidden = this.inHide = this.frozen = this.seen = false;
    this.px = P.pos.x; this.pz = P.pos.z; this.known.x = P.pos.x; this.known.z = P.pos.z; this.known.vx = this.known.vz = 0; this.known.age = cfg.heat > 0 ? 0 : 99; this.pinning = 0; this.nearest = 1e9; this.rn = 0;
    if (cfg.heat > 0) { this.lost = 3; this.set('COOLDOWN'); }   // they know a car is out, not where
    const n = this.desired(); for (let i = 0; i < n; i++) this.spawn(true);
  }
  private set(s: Pursuit) { if (s === this.state) return; this.state = s; this.w.events.emit('pursuit', { state: s }); }
  /** More heat; the police know where you are. */
  /** No reinforcements for so long: a head start. */ hold(s: number) { this.spawnT = Math.max(this.spawnT, s); this.blockT = Math.max(this.blockT, s); }
  addHeat(n: number, atLeast = 0) {
    const from = this.heat; this.heat = clamp(Math.max(from + n, atLeast), 0, 5); if (Math.floor(from) !== Math.floor(this.heat) || from === 0) this.w.events.emit('heat', { from, to: this.heat });
    const p = this.w.player; this.known.x = p.pos.x; this.known.z = p.pos.z; this.known.vx = p.vel.x; this.known.vz = p.vel.z; this.known.age = 0; this.lost = 0; this.cooldown = 0; this.set('CHASE');
  }
  dropHeat(to: number) { const from = this.heat; this.heat = Math.max(0, to); this.cooldown = 0; this.w.events.emit('heat', { from, to: this.heat }); if (this.heat < 0.05) { this.heat = 0; this.set('CLEAR'); this.standDown(); } }
  private standDown() { for (const c of this.cops) if (c.mode !== 'block') this.mode(c, 'patrol'); this.bust = 0; }
  /** A tower comes down among them. */
  crush(x: number, z: number, r: number): number {
    let n = 0; for (const c of this.cops) { const d = Math.hypot(c.car.pos.x - x, c.car.pos.z - z); if (d < r && !c.car.wrecked) { c.car.stun = 5; c.car.loose = 5; c.car.yawRate += this.w.rng.range(-3, 3); c.car.hurt(70); c.sees = false; n++; } } return n;
  }
  desired() { const h = clamp(this.heat, 0, 4.99), i = Math.floor(h + 0.25); let b = 0; for (const c of this.cops) if (c.mode === 'block') b++; return Math.max(1, Math.min(this.cfg.max, Math.round(COUNT[i] * this.cfg.count)) - (b >> 1)); }
  of(b: CarBody) { for (const c of this.cops) if (c.car === b) return c; return null; }
  /** The player and a unit touched. */
  struck(c: Cop, force: number) { this.hits++; if (force > 2) { c.strike = this.w.rng.range(2, 4) / this.cfg.skill; c.push = 0; } }

  update(dt: number, rivals: Quarry[]) {
    const w = this.w, P = w.player, x = P.pos.x, z = P.pos.z, ps = Math.hypot(P.vel.x, P.vel.z);
    if (this.frozen) { for (const c of this.cops) c.car.step(dt, w.city, w.wet); return; }
    this.watch(dt); this.pursuit(dt, ps); this.predict(x, z, ps);
    if ((this.think -= dt) <= 0) { this.think = 0.4; this.direct(ps, rivals); }
    this.blocks(dt, ps);
    this.known.age += dt;
    for (const c of this.cops) this.drive(c, dt, ps);
    this.px = x; this.pz = z;
  }

  // ---------------------------------------------------------------- eyes and the state machine
  private watch(dt: number) {
    const w = this.w, P = w.player, range = this.hidden ? 15 : this.cfg.sight * (this.heat >= 1 ? 1 : 0.7); let any = false; this.nearest = 1e9;
    for (const c of this.cops) {
      const b = c.car; c.dist = Math.hypot(b.pos.x - P.pos.x, b.pos.z - P.pos.z); c.age += dt; if (c.dist < this.nearest && !b.wrecked) this.nearest = c.dist;
      if (c.blind > 0) c.blind -= dt;
      if (b.wrecked || b.stun > 0) { c.sees = false; continue; }
      if (c.blind <= 0) for (const s of w.smokes) if (Math.hypot(b.pos.x - s.x, b.pos.z - s.z) < s.r) { b.stun = 2.4; b.loose = 2.4; b.yawRate += w.rng.range(-2.5, 2.5); c.blind = 6; c.sees = false; break; }
      if ((c.eyeT -= dt) <= 0) { c.eyeT = 0.16; c.sees = this.heat > 0 && c.dist < range && (c.dist < 9 || !hiddenFrom(w, b.pos.x, b.pos.z, P.pos.x, P.pos.z)); }
      if (c.sees) any = true;
    }
    this.seen = any && this.heat > 0;
    if (this.seen) { this.known.x = P.pos.x; this.known.z = P.pos.z; this.known.vx = P.vel.x; this.known.vz = P.vel.z; this.known.age = 0; }
  }
  private pursuit(dt: number, ps: number) {
    if (this.heat <= 0) { this.set('CLEAR'); this.cooldown = this.bust = 0; return; }
    if (this.seen) { this.lost = 0; this.cooldown = 0; this.set('CHASE'); if (this.heat < this.cfg.growTo) { const f = this.heat; this.heat = Math.min(this.cfg.growTo, f + dt * this.cfg.grow); if (Math.floor(f) !== Math.floor(this.heat)) this.w.events.emit('heat', { from: f, to: this.heat }); } }
    else if ((this.lost += dt) > 2.4) {
      this.set('COOLDOWN'); const rate = (0.115 - 0.012 * this.heat) * this.cfg.cool * (this.hidden ? 4 : this.inHide ? 1.5 : 1);
      if ((this.cooldown += rate * dt) >= 1) { const f = this.heat; this.heat = 0; this.cooldown = 0; this.w.events.emit('heat', { from: f, to: 0 }); this.set('CLEAR'); this.standDown(); return; }
    }
    let pin = 0; for (const c of this.cops) if (c.dist < 7.6 && !c.car.wrecked && c.car.stun <= 0 && c.sees) pin++; this.pinning = pin;
    if (pin && ps < 3) this.bust += (dt / this.cfg.bust) * (pin === 1 ? 0.62 : pin === 2 ? 1 : 1.2); else this.bust = Math.max(0, this.bust - dt * (ps > 6 ? 0.8 : 0.35)); this.bust = Math.min(1, this.bust);
  }
  /** Follows the player's street onwards. */
  private predict(x: number, z: number, ps: number) {
    const w = this.w, P = w.player, net = w.net, hx = ps > 4 ? P.vel.x / ps : Math.sin(P.heading), hz = ps > 4 ? P.vel.z / ps : -Math.cos(P.heading); if (this.think > 0.02 && this.rn) return;
    net.locate(x, z, here, hx, hz, 0); this.rn = 0; if (here.edge < 0) return;
    let de = here.edge * 2 + (hx * here.dx + hz * here.dz >= 0 ? 0 : 1), d = de & 1 ? here.s : net.len[here.edge] - here.s; w.router.clearAvoid();
    while (this.rn < NR && d < 620) { this.redge[this.rn] = de; this.rnode[this.rn] = net.to(de); this.rdist[this.rn] = d; this.rn++; if (d < 330) w.router.avoid(de >> 1); const n = net.straightOn(de, 0.5, true); if (n < 0) break; de = n; d += net.len[de >> 1]; }
  }

  // ---------------------------------------------------------------- the dispatcher
  private mode(c: Cop, m: CopMode) { if (c.mode === m) return; c.mode = m; c.goal = false; c.routeT = 0; c.push = 0; c.drv.target = null; }
  private direct(ps: number, rivals: Quarry[]) {
    const w = this.w, P = w.player; let units = 0; this.spawnT -= 0.4;
    for (let i = this.cops.length - 1; i >= 0; i--) {
      const c = this.cops[i], b = c.car; if (b.wrecked) { c.dead += 0.4; if (c.block) c.block = null; }
      if (c.mode === 'block') { if (c.block && !this.roadblocks.includes(c.block)) c.block = null; if (!c.block) { b.frozen = false; this.mode(c, 'pursue'); } continue; }
      const far = c.dist > (this.heat > 0 ? 430 : 560), stuck = c.drv.stuckFor > 6, surplus = units >= this.desired() && c.dist > 90;
      if ((far || stuck || surplus || (b.wrecked && (c.dead > 7 || c.dist > 160))) && !wouldBeSeen(w, b.pos.x, b.pos.z)) { this.remove(i); continue; }
      if (!b.wrecked) units++;
    }
    if (units < this.desired() && this.spawnT <= 0 && this.spawn(false)) this.spawnT = (this.heat >= 4 ? 2.8 : this.heat >= 3 ? 4 : 5.5) / this.cfg.count;   // reinforcements take their time: a lead is worth something
    // roles
    let cut = 0, tail = 0; const order = this.cops; for (let i = 1; i < order.length; i++) { const c = order[i]; let j = i; while (j > 0 && order[j - 1].dist > c.dist) { order[j] = order[j - 1]; j--; } order[j] = c; }
    for (const c of order) {
      if (c.mode === 'block' || c.car.wrecked) continue;
      if (c.mode === 'divert') { c.markT -= 0.4; const m = c.mark; if (!m || m.wrecked || c.markT <= 0 || c.sees || Math.hypot(m.pos.x - c.car.pos.x, m.pos.z - c.car.pos.z) > 230) c.mark = null; else continue; }
      if (this.state !== 'CLEAR' ? !c.sees && c.dist > 25 : true) { // somebody else's getaway car: more interesting than an empty street
        for (const r of rivals) { if (r.car.wrecked || (this.state === 'CLEAR' && !r.carrying)) continue; const d = Math.hypot(r.car.pos.x - c.car.pos.x, r.car.pos.z - c.car.pos.z); if (d < (r.carrying ? 90 : 65) && !w.city.sightBlocked(c.car.pos.x, c.car.pos.z, r.car.pos.x, r.car.pos.z)) { this.mode(c, 'divert'); c.mark = r.car; c.markT = 13; if (this.state !== 'CLEAR' && c.dist < 220) this.onDivert(); break; } }
        if (c.mode === 'divert') continue;
      }
      if (this.state === 'CLEAR') this.mode(c, 'patrol');
      else if (this.state === 'COOLDOWN') this.mode(c, 'search');
      else if (ps > 9 && c.dist > 50 && cut < 3 && this.heat >= 1.9 && (c.kind === 'interceptor' || (tail >= 3 && c.kind === 'cop'))) { this.mode(c, 'cutoff'); c.slot = cut++; }
      else { this.mode(c, 'pursue'); c.slot = tail++; }
    }
    void P;
  }
  private remove(i: number) { const c = this.cops[i]; this.cops.splice(i, 1); const k = this.w.bodies.indexOf(c.car); if (k >= 0) this.w.bodies.splice(k, 1); this.pool.push(c); }
  private make(kind: CopKind): Cop {
    const w = this.w, k = KINDS[kind]; let c = this.pool.pop();
    if (!c) { const car = new ArcadeCar(); car.id = w.nextId++; c = { car, drv: new Driver(car, w), kind, mode: 'patrol', sees: false, eyeT: 0, routeT: 0, gx: 0, gz: 0, goal: false, strike: 0, push: 0, side: 1, blind: 0, mark: null, markT: 0, block: null, dead: 0, dist: 0, slot: 0, age: 0 }; }
    const R = this.cfg.rival, m = MATCH[kind], fast = R ? Math.max(k.top, R.top * m) : k.top, pull = R ? Math.max(k.accel, R.accel * m) : k.accel;
    c.car.setup({ role: kind, livery: 'police', ...k, model: k.models[c.car.id % k.models.length], top: fast * this.cfg.skill, accel: pull }); c.car.headlights = true; c.kind = kind; c.mode = 'patrol'; c.sees = c.goal = false; c.eyeT = w.rng.next() * 0.16; c.routeT = 0; c.strike = w.rng.range(0, 1.5); c.push = c.blind = c.dead = c.age = 0; c.mark = null; c.block = null; c.dist = 200; c.side = w.rng.next() < 0.5 ? -1 : 1;
    c.drv.skill = kind === 'interceptor' ? 0.95 * this.cfg.skill : 0.82 * this.cfg.skill; return c;
  }
  /** Out of sight, on a street, by preference where the player is heading. */
  private spawn(start: boolean): boolean {
    const w = this.w, net = w.net, P = w.player, rng = w.rng, r = rng.next(), hot = this.heat > 0;
    const suvs = this.cops.reduce((n, c) => n + (c.kind === 'suv' ? 1 : 0), 0), kind: CopKind = this.heat >= 3.95 && suvs < (this.heat >= 4.5 ? 3 : 2) && r < 0.5 ? 'suv' : this.heat >= 1.9 && r < 0.72 ? 'interceptor' : 'cop';
    for (let k = 0; k < 16; k++) {
      const front = hot && rng.next() < 0.55, a = front ? P.heading + rng.range(-1, 1) : rng.next() * Math.PI * 2, d = start ? rng.range(hot ? 170 : 200, 430) : hot ? rng.range(120, 300) : rng.range(220, 480);
      net.locate(P.pos.x + Math.sin(a) * d, P.pos.z - Math.cos(a) * d, here, 0, 0, 1); if (here.edge < 0) continue; const e = here.edge, L = net.len[e]; if (net.comp[net.a[e]] !== net.mainComp) continue;
      const s = clamp(here.s, Math.min(8, L / 2), Math.max(L / 2, L - 8)); net.at(e * 2, s, pt); const fwd = net.oneway[e] ? true : hot ? pt.dx * (P.pos.x - pt.x) + pt.dz * (P.pos.z - pt.z) >= 0 : rng.next() < 0.5, g = fwd ? 1 : -1, dx = pt.dx * g, dz = pt.dz * g, lane = laneOf(w, e * 2, true), x = pt.x - dz * lane, z = pt.z + dx * lane;
      const D = Math.hypot(x - P.pos.x, z - P.pos.z); if (D < 95 || D > 470 || !free(w, x, z, 9) || w.city.blocked(x, z, 1.3)) continue; if (wouldBeSeen(w, x, z) || wouldBeSeen(w, x + dx * 9, z + dz * 9)) { if (!start || D < 150) continue; }   // nor just behind a corner it is about to leave
      const c = this.make(kind); c.car.place(x, z, headingOf(dx, dz), w.city); const v = hot ? 17 : 9; c.car.vel.x = dx * v; c.car.vel.z = dz * v; c.car.u = v; c.drv.lane = lane; c.drv.reset(); this.cops.push(c); w.bodies.push(c.car); return true;
    }
    return false;
  }

  // ---------------------------------------------------------------- roadblocks and spike strips
  private blocks(dt: number, ps: number) {
    const w = this.w, P = w.player; if (this.spikeT > 0) this.spikeT -= dt;
    for (let i = this.roadblocks.length - 1; i >= 0; i--) {
      const b = this.roadblocks[i]; b.age += dt; const dx = P.pos.x - b.x, dz = P.pos.z - b.z, d = Math.hypot(dx, dz), fx = Math.sin(b.heading), fz = -Math.cos(b.heading), s1 = dx * fx + dz * fz, s0 = (this.px - b.x) * fx + (this.pz - b.z) * fz;
      if (b.spikes && this.spikeT <= 0 && s0 * s1 <= 0 && Math.abs(-dx * fz + dz * fx) < b.half + P.hw * 0.7 && ps > 1.5) { b.spikes = false; this.spikeT = 2; this.onSpikes(); }
      // passed, or grown pointless: the crews join the hunt
      if ((s1 > 6 && d < 90) || b.age > 38 || this.heat < 1 || d > 620) { for (const c of this.cops) if (c.block === b) c.block = null; if (d > 90 && (d > 420 || !this.sees(b.x, b.z)) || b.age > 90) this.roadblocks.splice(i, 1); }
    }
    if (this.heat < 2.05 || this.state !== 'CHASE') return; if ((this.blockT -= dt) > 0) return;
    this.blockT = this.roadblocks.length < 2 && ps > 8 && this.close(ps) ? this.cfg.roadblock * lerp(1.3, 0.7, clamp((this.heat - 2) / 3, 0, 1)) : 1.2;
  }
  private sees(x: number, z: number) { return wouldBeSeen(this.w, x, z); }
  private close(ps: number): boolean {
    const w = this.w, net = w.net, rng = w.rng, P = w.player;
    for (let i = 0; i < this.rn; i++) {
      const de = this.redge[i], e = de >> 1, L = net.len[e], W = net.width[e], d0 = this.rdist[i] - L; if (i === 0 || net.rank[e] < 1 || W < 8.5 || L < 45) continue; const s = L * 0.5, d = d0 + s; if (d < 120 + ps * 1.3) continue; if (d > 470) break;
      net.at(de, s, pt); const cx = pt.x - P.pos.x, cz = pt.z - P.pos.z, crow = Math.hypot(cx, cz); if (crow < 110) continue; if (this.roadblocks.some((b) => Math.hypot(b.x - pt.x, b.z - pt.z) < 150)) continue;
      const rx = -pt.dz, rz = pt.dx, n = clamp(Math.floor((W - 5) / CARLEN), 1, 4), gap = W - n * CARLEN, at = rng.int(n + 1), h = headingOf(pt.dx, pt.dz); let q = -W / 2, clear = true;
      for (let k = 0; k <= n; k++) { if (k !== at) { const x = pt.x + rx * (q + CARLEN / 2), z = pt.z + rz * (q + CARLEN / 2); if (!free(w, x, z, 4.2) || (crow < 262 && wouldBeSeen(w, x, z))) clear = false; q += CARLEN; } else q += gap; } if (!clear) continue;
      const gx = -W / 2 + at * CARLEN + gap / 2, b: Roadblock = { id: this.blockId++, x: pt.x + rx * gx, y: w.city.height(pt.x + rx * gx, pt.z + rz * gx), z: pt.z + rz * gx, heading: h, half: clamp(gap / 2 - 0.25, 1.6, 4), spikes: true, age: 0 }; this.roadblocks.push(b); q = -W / 2;
      for (let k = 0; k <= n; k++) { if (k === at) { q += gap; continue; } const c = this.make(this.heat >= 4 && k === 0 ? 'suv' : 'cop'); c.mode = 'block'; c.block = b; c.car.frozen = true; c.car.siren = true; c.car.place(pt.x + rx * (q + CARLEN / 2), pt.z + rz * (q + CARLEN / 2), h + Math.PI / 2 + rng.range(-0.22, 0.22), w.city); c.drv.reset(); this.cops.push(c); w.bodies.push(c.car); q += CARLEN; }
      this.onRoadblock(b); w.events.emit('roadblock', { block: b }); return true;
    }
    return false;
  }

  // ---------------------------------------------------------------- behind the wheel
  private route(c: Cop, x: number, z: number, flank: boolean) {
    const w = this.w, b = c.car; w.net.locate(b.pos.x, b.pos.z, here, b.fx, b.fz, 0); w.net.locate(x, z, there, 0, 0, 0); w.router.route(c.drv.path, here, b.fx, b.fz, there, flank ? FLANK : POLICE, b.u);
  }
  private go(c: Cop, dt: number, x: number, z: number, speed: number, flank: boolean) {
    const D = c.drv; if ((c.routeT -= dt) <= 0) { c.routeT = 0.9 + this.w.rng.next() * 0.2; this.route(c, x, z, flank); }
    if (D.path.done || !D.follow(dt, this.w, speed)) D.direct(dt, this.w, x, z, Math.min(speed, 16));
  }
  private drive(c: Cop, dt: number, ps: number) {
    const w = this.w, b = c.car, D = c.drv, P = w.player; if (c.strike > 0) c.strike -= dt;
    b.siren = !b.wrecked && (c.mode !== 'patrol'); b.grip = KINDS[c.kind].grip * (c.kind === 'suv' || b.surface === 1 || b.surface === 5 ? 1 : 0.86);
    if (c.mode === 'block') { if (Math.hypot(b.vel.x, b.vel.z) > 0.05 || w.time < 1) { b.throttle = 0; b.brake = 1; b.steer = 0; b.step(dt, w.city, w.wet); } return; }
    if (b.wrecked || b.stun > 0) { b.throttle = 0; b.step(dt, w.city, w.wet); return; }
    const chase = c.mode === 'pursue' || c.mode === 'cutoff'; D.bold = chase || c.mode === 'divert' ? 1 : 0; D.cut = chase ? 0.7 : 0.2;
    // a unit far behind and out of sight finds a gear the player's friends would call unfair
    const boost = chase && c.dist > 120 ? 1.18 : 1; let top = b.top * boost;
    if (c.mode === 'patrol' || (c.mode === 'search' && !c.goal && c.age > 2 && this.known.age > 40)) {
      if (D.path.done) startPath(D.path, w, b); if (!D.path.done && D.path.n - D.path.i < 3) wander(D.path, w, 4, 0.35);
      D.lane = D.path.done ? 0 : laneOf(w, D.path.de[D.path.i], true); D.skill = 0.5; if (!D.follow(dt, w, 11.5)) { w.net.locate(b.pos.x, b.pos.z, here); D.direct(dt, w, here.x, here.z, 6); } b.step(dt, w.city, w.wet); return;
    }
    D.skill = (c.kind === 'interceptor' ? 0.92 : 0.8) * this.cfg.skill * this.cfg.skill;
    if (c.mode === 'search') { this.search(c, dt); b.step(dt, w.city, w.wet); return; }
    if (c.mode === 'divert' && c.mark) { const m = c.mark, d = Math.hypot(m.pos.x - b.pos.x, m.pos.z - b.pos.z), ms = m.speed; if (d < 45 && !w.city.sightBlocked(b.pos.x, b.pos.z, m.pos.x, m.pos.z)) this.engage(c, dt, m, ms, d); else this.go(c, dt, m.pos.x, m.pos.z, top, false); b.step(dt, w.city, w.wet, 1, boost); return; }
    const k = this.known, t = Math.min(k.age, 2.5), kx = k.x + k.vx * t, kz = k.z + k.vz * t;
    if (c.mode === 'cutoff') this.cutoff(c, dt, ps, top);
    else if (c.sees && c.dist < 62) this.engage(c, dt, P, ps, c.dist);
    else { D.target = null; const lane = c.slot % 2 ? 2.6 : -1.5; D.lane = c.slot === 0 ? 0 : lane; this.go(c, dt, kx, kz, this.pace(c, ps, top), c.slot >= 2); }
    // it does not run away from its own tail: near the player everybody plays the same game
    b.step(dt, w.city, w.wet, 1, boost);
  }
  /** Near him no faster than it takes, and slowly when he comes the other way. */
  private pace(c: Cop, ps: number, top: number) {
    if (!c.sees || c.dist > 130) return top; const P = this.w.player, b = c.car, dx = P.pos.x - b.pos.x, dz = P.pos.z - b.pos.z, d = c.dist || 1, his = -(P.vel.x * dx + P.vel.z * dz) / d;
    return his > 6 ? clamp(c.dist * 0.2, 9, 20) : c.dist < 90 ? Math.min(top, ps + 13 * this.cfg.skill) : top;
  }
  private search(c: Cop, dt: number) {
    const w = this.w, b = c.car, k = this.known;
    if (!c.goal || Math.hypot(c.gx - b.pos.x, c.gz - b.pos.z) < 22 || c.drv.stuckFor > 4) {
      // first where it was last seen, then rings that grow with the time gone by, each unit its own sector
      const t = Math.min(14, k.age), i = this.cops.indexOf(c), first = !c.goal && c.dist > 60 && i < 2, r = first ? 0 : 45 + t * 11 + w.rng.range(0, 50), h = (Math.hypot(k.vx, k.vz) > 3 ? headingOf(k.vx, k.vz) : 0) + (i - this.cops.length / 2) * 0.9 + w.rng.range(-0.5, 0.5);
      w.net.locate(k.x + k.vx * Math.min(3, t) + Math.sin(h) * r, k.z + k.vz * Math.min(3, t) - Math.cos(h) * r, there, 0, 0, w.rng.next() < 0.3 ? 0 : 1); if (there.edge >= 0) { c.gx = there.x; c.gz = there.z; c.goal = true; c.routeT = 0; }
    }
    c.drv.bold = 0.6; c.drv.lane = 1.5; this.go(c, dt, c.gx, c.gz, 21 * this.cfg.skill, false);
  }
  /** To a crossing the player has yet to reach, by another street; then out in front of him. */
  private cutoff(c: Cop, dt: number, ps: number, top: number) {
    const w = this.w, net = w.net, b = c.car, D = c.drv; D.target = null;
    if (c.sees && c.dist < 48) { this.engage(c, dt, w.player, ps, c.dist); return; }
    if (c.routeT <= 0 || !c.goal) {
      let best = -1, seenN = 0; const want = 135 * (1 + 0.45 * c.slot);
      for (let i = 0; i < this.rn; i++) { if (this.rdist[i] < want) continue; const n = this.rnode[i], d = Math.hypot(net.nx[n] - b.pos.x, net.nz[n] - b.pos.z); best = i; if (d * 1.25 < this.rdist[i] * ((0.62 * top) / Math.max(8, ps)) || ++seenN > 5) break; }
      if (best < 0) best = this.rn - 1; if (best >= 0) { c.gx = net.nx[this.rnode[best]]; c.gz = net.nz[this.rnode[best]]; c.goal = true; } else { c.gx = this.known.x; c.gz = this.known.z; }
    }
    const d = Math.hypot(c.gx - b.pos.x, c.gz - b.pos.z);
    if (d < 14 && ps > 5) { // there first: across his bows, engine running
      const a = this.known; D.path.clear(); if (b.u > 3) { b.throttle = 0; b.brake = 0.8; b.steer = clamp(Math.sin(headingOf(a.x - b.pos.x, a.z - b.pos.z) - b.heading), -1, 1); b.handbrake = b.u > 7 ? 1 : 0; b.reverse = false; } else D.stop(); if (c.age > 0 && c.routeT > -4) c.routeT -= dt; if (c.routeT < -2.5) c.goal = false; return;
    }
    D.lane = 0; this.go(c, dt, c.gx, c.gz, this.pace(c, ps, top), true);
  }
  /** Close work. */
  private engage(c: Cop, dt: number, T: CarBody, ps: number, dist: number) {
    const w = this.w, b = c.car, D = c.drv; D.target = T; c.routeT = 0; const fx = Math.sin(T.heading), fz = -Math.cos(T.heading), rx = -fz, rz = fx, ox = b.pos.x - T.pos.x, oz = b.pos.z - T.pos.z, a = ox * fx + oz * fz, s = ox * rx + oz * rz;
    if (ps < 6.5) { // box him in: every unit its own side
      let best = 0, bd = 1e9; for (let i = 0; i < 6; i++) { const [la, ls] = SLOT[i], q = Math.hypot(la * (T.hl + b.hl) - a, ls * (T.hw + b.hw) - s) + (this.taken(c, T, i) ? 30 : 0); if (q < bd) { bd = q; best = i; } } c.slot = best + 10;
      const [la, ls] = SLOT[best], gx = la * (T.hl + b.hl - 0.1), gs = ls * (T.hw + b.hw - 0.1), x = T.pos.x + fx * gx + rx * gs, z = T.pos.z + fz * gx + rz * gs, d = Math.hypot(x - b.pos.x, z - b.pos.z);
      if (d < 1.6 || (dist < T.hl + b.hl + 0.6 && bd < 3.5)) { D.path.clear(); D.stop(); return; } D.direct(dt, w, x, z, clamp(d * 0.8, 2.5, 15)); if (dist < 9) D.stuckFor = 0; return;
    }
    const v = Math.max(8, Math.hypot(b.vel.x, b.vel.z)), lead = clamp(dist / Math.max(16, v), 0, 1.4);
    if (c.kind === 'suv' && c.strike <= 0) { D.direct(dt, w, T.pos.x + T.vel.x * lead, T.pos.z + T.vel.z * lead, Math.min(b.top, a > 0 ? 19 : ps + 14)); return; }
    if (a > 4) { // in front: turn in on him, or slow him down with your tail
      if (b.fx * fx + b.fz * fz > 0.45) { D.direct(dt, w, T.pos.x + fx * (a + 14) + rx * s * 0.25, T.pos.z + fz * (a + 14) + rz * s * 0.25, Math.max(6, a < 26 ? ps * 0.72 : ps * 0.9)); return; }
      // head on: a rhino comes straight at him; the rest brake, slip past his flank and spin round behind him, or at three stars stand in his way
      const t = clamp(dist / (ps + v), 0, 2), sd = s > 1.5 ? 1 : -1, off = this.heat >= 3.5 && c.strike <= 0 ? 0 : T.hw + b.hw + 2; if (dist > 12 || ps < 12) { D.direct(dt, w, T.pos.x + T.vel.x * t + rx * sd * off, T.pos.z + T.vel.z * t + rz * sd * off, clamp(dist * 0.3, 7, 17)); return; }
      D.direct(dt, w, T.pos.x + T.vel.x * 1.6, T.pos.z + T.vel.z * 1.6, 9); return;
    }
    if (c.strike > 0 || c.slot > (this.heat >= 2.95 ? 2 : 1)) { // the wave ebbs: on his tail, fanned out
      const back = 8.5 + (c.slot % 10) * 4.5, side = (c.slot % 2 ? 1 : -1) * 2.4, x = T.pos.x - fx * back + rx * side + T.vel.x * 0.4, z = T.pos.z - fz * back + rz * side + T.vel.z * 0.4; D.direct(dt, w, dist > 26 ? T.pos.x : x, dist > 26 ? T.pos.z : z, ps + clamp((dist - back) * 0.7, -5, 11)); return;
    }
    c.push += dt; if (c.push > 6) { c.push = 0; c.strike = w.rng.range(1.2, 2.6); } if (Math.abs(s) > 0.8 || c.push < 0.1) c.side = s >= 0 ? 1 : -1;
    if (a > -(T.hl + b.hl) + 0.7 && Math.abs(s) < T.hw + b.hw + 1.4) D.direct(dt, w, T.pos.x + T.vel.x * 0.35 - fx * T.hl * 0.55, T.pos.z + T.vel.z * 0.35 - fz * T.hl * 0.55, ps + 5);   // the PIT: nose into the rear wheel
    else if (Math.abs(s) < 1.3 && a < -(T.hl + b.hl) && w.rng.next() < 0.004) c.strike = 0.8;
    else { const x = T.pos.x + T.vel.x * 0.45 - fx * T.hl * 0.7 + rx * c.side * (T.hw + b.hw + 0.45), z = T.pos.z + T.vel.z * 0.45 - fz * T.hl * 0.7 + rz * c.side * (T.hw + b.hw + 0.45); D.direct(dt, w, x, z, ps + clamp(2.5 + dist * 0.45, 3, 11 * this.cfg.skill)); }
  }
  private taken(c: Cop, T: CarBody, slot: number) { for (const o of this.cops) if (o !== c && o.slot === slot + 10 && o.drv.target === T && o.dist < c.dist + 2 && o.dist < 16) return true; return false; }
}
const SLOT: [number, number][] = [[1, 0], [-1, 0], [0.45, 1], [0.45, -1], [-0.55, 1], [-0.55, -1]];
