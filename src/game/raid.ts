// The rules of a raid: jobs, streak, loot, places in the city, the impounded legend, the way out.
import { LANG, T } from '../core/lang.ts';
import { alight, board, doorsOf, live, waiting, type Person } from './boarding.ts';
import type { CarBody, Controls, Job, LootItem, OwnedCar, PlayerVehicle, Poi, RaidState, TierId, Tone } from '../core/types.ts';
import { clamp, headingOf } from '../core/math.ts';
import { ArcadeCar } from './ai/arcadeCar.ts';
import type { Police } from './ai/police.ts';
import type { Rival, Rivals } from './ai/rivals.ts';
import { newLoc, type Pt } from './ai/roadnet.ts';
import { laneOf } from './ai/traffic.ts';
import type { World } from './ai/world.ts';
import { DIMS, FARES, FARE_DROP, HEISTS, HIJACK_BONUS, IMPOUND_COST, IMPOUND_HEAT, LEGAL_HEAT, LEGENDS, PAINTS, PARTS, RELICS, TIERS, TOW_COST, effective, rescueCost, roadRates, sprayCost, streakMult, type LegendRow, type TierRow } from './data.ts';
import type { Garage } from './profile.ts';
import { FLAT_TIME, type SurvivalSim } from './survival.ts';
import { Workshop } from './workshop.ts';

export interface Core { w: World; garage: Garage; police: Police; rivals: Rivals; surv: SurvivalSim; player: PlayerVehicle; say(t: string, tone: Tone): void; banner(title: string, sub: string, tone: Tone, big: boolean): void }
const loc = newLoc(), pt: Pt = { x: 0, z: 0, dx: 0, dz: 0 }, NONE: Poi[] = [];
const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z);
/** Every raid begins here: Rice-Eccles Stadium's west car park, in the aisle, the stadium ahead. */
export const STADIUM = { x: 1590, z: 509.5, heading: Math.PI / 2 };
const OPEN_HEISTS = 3, OPEN_FARES = 3, SPAWN_CLEAR = 300, LEAVE_DIST = 80, LEAVE_TIME = 12, EXTRACT_HOLD = 1.4, BREAKER_REACH = 85;
/** East of downtown the money gets older. */
export const district = (x: number, b: { x0: number; x1: number }) => { const t = (x - b.x0) / (b.x1 - b.x0); return t < 0.4 ? CENTRE : t < 0.72 ? EAST : CAMPUS; };
const CENTRE = { name: T('市中心'), loot: 1 }, EAST = { name: T('东中央'), loot: 1.1 }, CAMPUS = { name: T('大学城'), loot: 1.25 };

export class Raid {
  s: RaidState; tier: TierRow; spawn = { x: 0, z: 0, heading: 0 }; delivered = 0; legal = 0; heists = 0; hijacks = 0;
  legend: { row: LegendRow; body: ArcadeCar } | null = null; stolen: LegendRow | null = null; done: 'extracted' | 'towed' | null = null;
  private pois: Partial<Record<Poi['kind'], Poi[]>> = {}; private c: Core; private shop: Workshop;
  private jobId = 1; private lootId = 1; private boarding: Job | null = null; private rider: Person | null = null; private want: [number, number] = [0, 0]; private comfort = 5; private bill = 0; private goalKey = '';
  // seconds until the same thing is said or done again
  private refuseT = 0; private gateT = 0; private sprayT = 0; private pumpT = 0;

  constructor(c: Core, tier: TierId) {
    this.c = c; this.tier = TIERS[tier]; for (const q of c.w.city.pois) (this.pois[q.kind] ??= []).push(q); this.pois.stop = this.stops();
    this.s = { people: [], doors: [0, 0], tier, time: 0, heat: 0, pursuit: 'CLEAR', cooldown: 0, bust: 0, hidden: false, earned: 0, streak: 0, mult: 1, jobs: [], active: null, trunk: [], safe: [], safeSlots: c.garage.profile.turf.stash, canExtract: false, atGarage: 0, impound: null, breakers: this.of('breaker').map((poi) => ({ poi, fallen: 0 })), roadblocks: c.police.roadblocks, smokes: c.w.smokes, repair: null, objective: '' };
    const p = c.garage.profile, own = c.garage.selected; this.shop = new Workshop(c.surv, { funds: () => this.s.earned + p.cash, pay: (n) => this.pay(n), rates: () => roadRates(p, this.stolen ? { model: this.stolen.model, legendary: true, loaner: false, raids: 0 } : own, FLAT_TIME) }, (t, tone) => c.say(t, tone), () => c.w.events.emit('ui', { kind: 'equip' }));
    this.pickSpawn();
  }
  private of(k: Poi['kind']): Poi[] { return this.pois[k] ?? NONE; }
  private at(k: Poi['kind'], x: number, z: number, more: number): Poi | null { const a = this.of(k); for (let i = 0; i < a.length; i++) if (Math.hypot(x - a[i].x, z - a[i].z) < a[i].r + more) return a[i]; return null; }
  /** Kerbside places that a car can reach; made up from the streets when the city names too few. */
  private stops(): Poi[] {
    const { net, city, rng } = this.c.w, ok = this.of('stop').filter((q) => { net.locate(q.x, q.z, loc, 0, 0, 1); return loc.edge >= 0 && loc.dist < 24 && net.comp[net.a[loc.edge]] === net.mainComp && !city.blocked(q.x, q.z, 0.9); });
    for (let k = 0; ok.length < 16 && k < 600; k++) {
      const e = rng.int(net.edges); if (net.rank[e] < 1 || net.len[e] < 40 || net.comp[net.a[e]] !== net.mainComp) continue;
      net.at(e * 2, net.len[e] * 0.5, pt); const o = net.width[e] / 2 - 2.2, x = pt.x - pt.dz * o, z = pt.z + pt.dx * o;
      if (!city.blocked(x, z, 1.2)) ok.push({ id: 100000 + k, kind: 'stop', name: '', x, y: city.height(x, z), z, heading: headingOf(pt.dx, pt.dz), r: 9 });
    }
    return ok;
  }
  /** In the stadium's car park; where there is none (another city, or it is built over), on a street more than 300 m from every garage. */
  private pickSpawn() {
    const { net, city, rng } = this.c.w; let best = -1; const B = city.bounds, S = STADIUM;
    if (S.x > B.x0 && S.x < B.x1 && S.z > B.z0 && S.z < B.z1 && this.of('garage').some((g) => Math.hypot(g.x - S.x, g.z - S.z) < 160) && !city.blocked(S.x, S.z, 2.6)) { this.spawn = { ...S }; return; }
    for (let k = 0; k < 200; k++) {
      const e = rng.int(net.edges); if (net.rank[e] < (k < 140 ? 2 : 1) || net.len[e] < 40 || net.comp[net.a[e]] !== net.mainComp) continue;
      const de = e * 2 + (net.oneway[e] ? 0 : rng.int(2)); net.at(de, net.len[e] * 0.5, pt); const o = laneOf(this.c.w, de, true), x = pt.x - pt.dz * o, z = pt.z + pt.dx * o; if (city.blocked(x, z, 1.8)) continue;
      let d = 1e9, near = 0; for (const g of this.of('garage')) d = Math.min(d, Math.hypot(g.x - x, g.z - z)); for (const q of this.of('stop')) if (Math.hypot(q.x - x, q.z - z) < 700) near++;
      const score = Math.min(d, SPAWN_CLEAR + 30) * 4 + Math.min(60, near); if (score > best) { best = score; this.spawn = { x, z, heading: headingOf(pt.dx, pt.dz) }; if (d > SPAWN_CLEAR + 30 && near > 24) break; }
    }
  }
  begin() {
    const { w, rivals, garage } = this.c, p = garage.profile; rivals.reset(this.tier.rivalSkill, this.tier.id === 'day' ? 14 : 6);
    const pool = LEGENDS.filter((l) => !p.cars.some((x) => x.legendary && x.model === l.model)), sites = this.of('impound');
    if (pool.length && sites.length) {
      const site = w.rng.pick(sites), row = w.rng.pick(pool), body = new ArcadeCar(), [hl, hw, hh, mass] = DIMS[row.model]; body.id = w.nextId++;
      body.setup({ role: 'civ', model: row.model, paint: row.paint, livery: row.livery, hl, hw, hh, mass, top: 10, accel: 1, grip: 1, durability: 1e6 }); body.frozen = true; body.brake = 1; body.place(site.x, site.z, site.heading, w.city); w.bodies.push(body);
      this.legend = { row, body }; this.s.impound = { poi: site, model: row.model, name: row.name, paint: row.paint, livery: row.livery, cost: IMPOUND_COST, taken: false, near: false };
      if (p.turf.scanner || this.tier.id !== 'day') this.c.say(T`扣押场停着 ${row.name}`, 'gold');
    }
    this.fill();
  }

  // ---------------------------------------------------------------- money
  /** From the pot first, then from the bank. */
  pay(n: number): boolean { const p = this.c.garage.profile; if (this.s.earned + p.cash < n) return false; const a = Math.min(this.s.earned, n); this.s.earned -= a; p.cash -= n - a; return true; }
  rescue(): number { if (this.pay(rescueCost(this.c.garage.profile))) { this.c.say(T('油加好了，+25 升'), 'good'); return 25; } this.c.say(T('没钱？白送你 18 升'), 'good'); return 18; }

  // ---------------------------------------------------------------- jobs
  private fill() {
    let h = 0, f = 0, big = this.tier.always === 0; for (const j of this.s.jobs) if (j.state === 'waiting') { if (j.legal) f++; else { h++; if (j.tier >= this.tier.always) big = true; } }
    for (; h < OPEN_HEISTS; h++) { if (!this.offer(false, !big && h === OPEN_HEISTS - 1 ? this.tier.always : -1)) break; if (this.s.jobs[this.s.jobs.length - 1].tier >= this.tier.always) big = true; }
    for (; f < OPEN_FARES; f++) if (!this.offer(true, -1)) break;
  }
  private stopAway(from: { x: number; z: number }, lo: number, hi: number): Poi | null {
    const { rng } = this.c.w, a = this.of('stop'); let best: Poi | null = null, bs = 1e9;
    for (let k = 0; k < 50; k++) {
      const q = rng.pick(a); if (this.s.jobs.some((j) => flat(j.pickup, q) < 25 || flat(j.dropoff, q) < 25)) continue;
      const d = flat(q, from), s = d < lo ? (lo - d) * 2 : d > hi ? d - hi : 0; if (s < bs) { bs = s; best = q; if (!s) break; }
    }
    return best;
  }
  private offer(legal: boolean, tier: number): boolean {
    const { w, garage } = this.c, rng = w.rng, scan = garage.profile.turf.scanner; if (this.of('stop').length < 8) return false;
    if (!legal && tier < 0) { const W = this.tier.weights; let r = rng.next() * (W[0] + W[1] + W[2] + W[3]); tier = 0; while (tier < 3 && (r -= W[tier]) > 0) tier++; }
    const k = legal ? rng.int(FARES.length) : tier, row = legal ? FARES[k] : HEISTS[k], pickup = this.stopAway(w.player.pos, legal ? 90 : 180, legal ? 480 : 620); if (!pickup) return false;
    const dropoff = this.stopAway(pickup, legal ? 420 : 450, legal ? 1100 : 720 + 70 * k); if (!dropoff || dropoff === pickup) return false;
    const time = legal ? 0 : HEISTS[k].time + 3 * scan;
    this.s.jobs.push({ id: this.jobId++, legal, tier: k, title: legal ? row.title : district(pickup.x, w.city.bounds).name + (LANG === 'zh' ? '' : ' ') + row.title, pay: Math.round(rng.range(row.min, row.max) / 10) * 10, tip: legal ? FARES[k].tip : 0, heat: legal ? 0 : HEISTS[k].heat, pickup, dropoff, state: 'waiting', hold: 0, timeLeft: time, timeMax: time, stars: 5, by: 0 }); this.s.people.push(waiting(this.jobId - 1, legal, rng.int(1e6), w.city, pickup));
    if (!legal && k >= 2 && scan && this.s.time > 5) this.c.say(T`监听到大单：${HEISTS[k].title}`, 'gold'); return true;
  }
  who(j: Job): Person | undefined { return this.s.people.find((p) => p.id === j.id && p.doing !== 'leave' && p.doing !== 'out'); }
  /** The rider climbs out of car c. */
  private letOut(j: Job, c: CarBody) { let p = this.rider; if (!p || p.id !== j.id) p = { ...waiting(j.id, j.legal, j.id * 7919, this.c.w.city, j.dropoff) }; alight(p, c, this.c.w.city, j.dropoff); this.s.people.push(p); this.rider = null; }
  private crowd(dt: number) {
    const s = this.s, L = s.people; for (let i = L.length - 1; i >= 0; i--) { const p = L[i]; if (!live(p, dt, this.c.w.city) || ((p.doing === 'wait' || p.doing === 'run' || p.doing === 'in') && !s.jobs.some((j) => j.id === p.id && j.state === 'waiting'))) L.splice(i, 1); }
    doorsOf(L, this.c.player, this.want); if (this.shutT > 0) { this.shutT -= dt; this.want[this.shut] = 1; } for (const k of [0, 1]) s.doors[k] += Math.max(-dt / 0.2, Math.min(dt / 0.2, this.want[k] - s.doors[k]));
  }
  private shutT = 0; private shut = 0;
  private remove(j: Job) { const i = this.s.jobs.indexOf(j); if (i >= 0) this.s.jobs.splice(i, 1); if (this.s.active === j) this.s.active = null; if (this.boarding === j) this.boarding = null; }
  private take(j: Job, heat = j.heat) {
    const p = this.who(j); if (p) { this.shut = p.side; this.shutT = 0.05; this.rider = p; const i = this.s.people.indexOf(p); if (i >= 0) this.s.people.splice(i, 1); }
    j.state = 'carrying'; j.hold = 0; j.by = 0; j.timeLeft = j.timeMax; this.s.active = j; this.boarding = null; this.comfort = 5; this.c.w.events.emit('pickup', { legal: j.legal });
    if (j.legal) this.c.say(T('乘客上车，开稳点'), 'good'); else { this.c.police.addHeat(heat, j.heat); this.c.say(T('劫匪上车，踩死油门！'), 'police'); }
  }
  private deliver(j: Job) {
    const s = this.s, mult = streakMult(s.streak), tip = j.legal ? Math.round((j.tip * (this.comfort - 1)) / 4) : 0, pay = Math.round((j.pay + tip) * mult), st = this.c.garage.profile.stats;
    s.earned += pay; s.streak++; s.mult = streakMult(s.streak); this.delivered++; if (j.legal) this.legal++; else this.heists++; st.bestStreak = Math.max(st.bestStreak, s.streak);
    this.letOut(j, this.c.player); j.state = 'done'; this.remove(j); this.c.w.events.emit('dropoff', { pay, legal: j.legal, mult }); const next = T`下一单 ×${s.mult.toFixed(2)}`;
    this.c.say(j.legal ? T`${j.stars} 星评价 +$${pay}，${next}` : T`劫匪付款 +$${pay}，${next}`, 'good'); this.roll(j);
  }
  /** Better robberies, darker tiers, longer streaks, richer streets. */
  dropChance(j: Job) { return Math.min(0.95, (j.legal ? FARE_DROP : HEISTS[j.tier].drop * 0.5) * this.tier.loot * district(j.dropoff.x, this.c.w.city.bounds).loot + this.s.streak * 0.02); }
  private roll(j: Job) {
    const rng = this.c.w.rng, t = this.tier.loot; if (rng.next() > this.dropChance(j)) return; const uid = this.lootId++;
    if (rng.next() < 0.5) {
      const W = [RELICS[0].weight * t * (1 + 0.4 * j.tier), RELICS[1].weight * (1 + 0.25 * j.tier), RELICS[2].weight]; let r = rng.next() * (W[0] + W[1] + W[2]), i = 0; while (i < 2 && (r -= W[i]) > 0) i++;
      const q = RELICS[i]; this.give({ uid, kind: 'relic', id: q.id, name: q.name, value: q.value });
    } else { let r = rng.next() * 100, i = 0; while (i < PARTS.length - 1 && (r -= PARTS[i].weight) > 0) i++; const q = PARTS[i]; this.give({ uid, kind: 'part', id: q.id, name: q.name, value: q.value }); }
  }
  give(item: LootItem) { this.s.trunk.push(item); this.c.w.events.emit('jackpot', { item }); const r = item.kind === 'relic'; this.c.banner(r ? T('出大红！') : T('出传奇件了！'), r ? `${item.name} · $${item.value.toLocaleString('en-US')}` : item.name, r ? 'gold' : 'good', true); }
  /** Null when done, else why not. */
  stash(uid: number): string | null {
    const s = this.s, i = s.trunk.findIndex((x) => x.uid === uid); if (i < 0) return T('后备箱里没有'); if (!s.safeSlots) return T('还没有车底暗格'); if (s.safe.length >= s.safeSlots) return T('暗格满了');
    s.safe.push(s.trunk.splice(i, 1)[0]); this.c.say(T('藏进暗格，丢不了'), 'gold'); return null;
  }

  // ---- what others do to jobs
  rivalBoards(r: Rival, j: Job, dt: number): number { const p = this.who(j); return (j.hold = p ? board(p, r.car, Math.abs(r.car.u), dt, this.c.w.city) : 1); }
  rivalTook(r: Rival, j: Job) { j.state = 'taken'; j.hold = 0; j.by = r.car.id; j.timeLeft = j.timeMax; this.c.say(T`${r.name}抢走了劫匪，撞停他！`, 'bad'); }
  rivalLeft(j: Job, r?: Rival) { if (r && !r.car.wrecked && r.car.stun <= 0) this.letOut(j, r.car); this.remove(j); }
  hijack(r: Rival) {
    const j = r.job; this.c.rivals.spin(r); if (!j) return;
    if (this.s.active) { this.letOut(j, r.car); this.remove(j); this.c.say(T('你车上有人，劫匪跑了'), 'good'); return; }
    this.s.earned += HIJACK_BONUS; this.hijacks++; this.c.w.events.emit('steal', { rivalId: r.car.id }); this.take(j, 0.6); this.c.banner(T('截胡！'), T`劫匪上你的车了 +$${HIJACK_BONUS}`, 'gold', false);
  }
  /** A knock with a passenger on board. */
  jolt(force: number) { if (force >= 2.5) this.upset(force > 12 ? 2 : force > 6 ? 1.2 : 0.6); }
  private upset(n: number) { const j = this.s.active; if (!j || !j.legal) return; this.comfort = Math.max(1, this.comfort - n); const k = Math.round(this.comfort); if (k < j.stars) { j.stars = k; this.c.say(T`开太猛，评分掉到 ${k} 星`, 'bad'); } }

  // ---------------------------------------------------------------- every frame
  update(dt: number, ctl: Controls) {
    const s = this.s, { police, surv, player: P } = this.c, v = Math.hypot(P.vel.x, P.vel.z), x = P.pos.x, z = P.pos.z; s.time += dt;
    this.refuseT -= dt; this.gateT -= dt; this.sprayT -= dt; this.pumpT -= dt;
    this.jobs(dt, x, z, v); this.crowd(dt); this.places(dt, x, z, v);
    if (ctl.press.impound) { const why = this.steal(v); if (why) this.c.say(why, 'bad'); }
    if (ctl.press.smoke && surv.smokeWait <= 0) { if (surv.s.smokes > 0) this.smoke(); else this.c.say(T('烟雾弹用光了'), 'bad'); }
    if (ctl.press.stash) { const it = s.trunk.reduce<LootItem | null>((a, b) => (!a || b.value > a.value ? b : a), null), why = it ? this.stash(it.uid) : T('后备箱是空的'); if (why) this.c.say(why, 'bad'); }
    s.heat = police.heat; s.pursuit = police.state; s.cooldown = police.cooldown; s.bust = police.bust;
    // the way out
    const carrying = this.delivered > 0 || s.earned > 0 || s.trunk.length + s.safe.length > 0 || !!this.stolen, away = s.time > LEAVE_TIME && Math.hypot(x - this.spawn.x, z - this.spawn.z) > LEAVE_DIST; s.canExtract = s.heat <= 0.01 && (carrying || away);
    if (v < 6 && this.at('garage', x, z, 2)) {
      if (s.canExtract) { s.atGarage = Math.min(1, s.atGarage + dt / EXTRACT_HOLD); if (s.atGarage >= 1) this.done = 'extracted'; }
      else { s.atGarage = 0; if (this.gateT <= 0) { this.gateT = 4; this.c.say(s.heat > 0 ? T('警星消掉才能进车库') : T('刚出门，先跑一单'), 'info'); } }
    } else s.atGarage = Math.max(0, s.atGarage - dt * 2);
    if (ctl.press.tow) this.tow();
    this.goal();
  }
  private jobs(dt: number, x: number, z: number, v: number) {
    const s = this.s, P = this.c.player;
    for (let i = s.jobs.length - 1; i >= 0; i--) {
      const j = s.jobs[i]; if (j.legal || (j.timeLeft -= dt) > 0) continue;
      if (j === s.active) this.c.say(T('超时！劫匪被抓，没钱拿'), 'bad'); else if (j.state === 'taken') { for (const r of this.c.rivals.list) if (r.job === j) r.job = null; } this.remove(j);
    }
    let open = 0; for (const j of s.jobs) if (j.state === 'waiting') open++; if (open < OPEN_HEISTS + OPEN_FARES) this.fill();
    const a = s.active;
    if (a) {
      if (a.legal && (Math.abs(P.yawRate * v) > 9.5 || P.slip > 0.75)) this.upset(dt * 0.22);
      if (v < 4 && Math.hypot(x - a.dropoff.x, z - a.dropoff.z) < Math.max(10, a.dropoff.r + 2)) { a.hold = Math.min(1, a.hold + dt / 0.3); if (a.hold >= 1) this.deliver(a); } else a.hold = Math.max(0, a.hold - dt);
      return;
    }
    let at: Job | null = null; if (v < 9) for (const j of s.jobs) if (j.state === 'waiting' && Math.hypot(x - j.pickup.x, z - j.pickup.z) < Math.max(12, j.pickup.r + 4)) { at = j; break; }
    if (at && at.legal && s.heat >= LEGAL_HEAT) { if (this.refuseT <= 0) { this.refuseT = 4; this.c.say(T('有警星，乘客不敢上车'), 'bad'); } at = null; }
    if (this.boarding && this.boarding !== at) { this.boarding.hold = 0; this.boarding = null; }
    if (at) { this.boarding = at; const p = this.who(at); at.hold = p ? board(p, P, v, dt, this.c.w.city) : 1; if (at.hold >= 1) this.take(at); }
  }
  private places(dt: number, x: number, z: number, v: number) {
    const s = this.s, { w, police, surv, player: P, garage } = this.c, sv = surv.s;
    police.inHide = !!this.at('hide', x, z, 2) || !!(w.city as { covered?: (x: number, y: number, z: number) => boolean }).covered?.(x, P.pos.y, z); /* under a street nobody looks */ police.hidden = police.inHide && surv.engineOff && v < 2.5; s.hidden = police.hidden;
    const pump = v < 9 && !!this.at('fuel', x, z, 1);
    if (pump && sv.fuel < sv.tank - 0.2) {
      const l = Math.min(sv.tank - sv.fuel, 24 * dt); surv.addFuel(l); this.bill += l * 1.6; const n = Math.floor(this.bill); if (n >= 1) { this.bill -= n; if (!this.pay(n)) this.bill = 0; }
      if (this.pumpT <= 0) this.c.say(T('正在加油'), 'info'); this.pumpT = 3; if (sv.fuel >= sv.tank - 0.2) w.events.emit('refuelled', {});
    }
    const paint = v < 9 && !!this.at('paint', x, z, 1);                       // the paint shops mend a car as the gas stations do; a new colour comes first, but only for one the police look for and never in the middle of a repair
    if (paint && this.sprayT <= 0 && police.heat > 0.2 && s.repair?.state !== 'work') {
      const cost = sprayCost(garage.profile); this.sprayT = 7;
      if (!this.pay(cost)) this.c.say(T`喷漆要 $${cost}，钱不够`, 'bad');
      else { let c = P.paint; while (c === P.paint) c = w.rng.pick(PAINTS); P.paint = c; sv.puncture = 0; police.dropHeat(police.seen ? police.heat - 2.4 : 0); w.events.emit('painted', { color: c }); this.c.banner(T('换色成功'), T('车换了颜色，警星大降'), 'good', false); }
    }
    this.shop.update(dt, pump || paint, v); s.repair = this.shop.view;
    for (const b of s.breakers) {
      if (b.fallen > 0 && b.fallen < 1) {
        const was = b.fallen; b.fallen = Math.min(1, was + dt * (0.35 + was * 1.6));
        if (was < 0.55 && b.fallen >= 0.55) { const n = police.crush(b.poi.x, b.poi.z, BREAKER_REACH); for (const r of this.c.rivals.list) if (flat(r.car.pos, b.poi) < 40) { r.car.stun = 4; r.car.loose = 4; } if (n) this.c.banner(T`砸翻 ${n} 辆警车`, b.poi.name, 'gold', false); else this.c.say(T`${b.poi.name}塌了`, 'good'); }
      } else if (!b.fallen && v > 12 && Math.hypot(x - b.poi.x, z - b.poi.z) < Math.min(b.poi.r, 6.5)) { b.fallen = 0.02; w.events.emit('breaker', { poi: b.poi }); }
    }
    const im = s.impound; if (im) im.near = !im.taken && Math.hypot(x - im.poi.x, z - im.poi.z) < im.poi.r + 6;
  }
  tow() { const sv = this.c.surv.s; if (this.s.heat > 0.05) this.c.say(T('通缉中，拖车不敢来'), 'bad'); else if (!sv.canTow) this.c.say(T('油还够，不用叫拖车'), 'info'); else { this.pay(Math.min(TOW_COST, this.s.earned + this.c.garage.profile.cash)); this.done = 'towed'; } }
  private smoke() {
    const { w, surv, player: P } = this.c, fx = Math.sin(P.heading), fz = -Math.cos(P.heading); surv.s.smokes--; surv.smokeWait = 1.6;
    for (let i = 0; i < 3; i++) { const d = 5 + i * 5.5; w.smokes.push({ x: P.pos.x - fx * d + w.rng.range(-1.2, 1.2), y: P.pos.y + 0.5, z: P.pos.z - fz * d + w.rng.range(-1.2, 1.2), r: 3.5, age: 0, life: 6.5 }); } w.events.emit('smoke', {});
  }
  private steal(v: number): string | null {
    const im = this.s.impound, lg = this.legend; if (!im || im.taken || !lg) return T('没有可偷的车'); if (!im.near) return T('先开进扣押场'); if (v > 12) return T('开慢点才能破门'); if (!this.pay(IMPOUND_COST)) return T`破门要 $${IMPOUND_COST}，钱不够`;
    const { w, surv, police, garage, player: P } = this.c, e = effective({ model: lg.row.model, upgrades: lg.row.upgrades, parts: [], livery: lg.row.livery, legendary: true }); this.wear(garage.selected);
    const k = w.bodies.indexOf(lg.body); if (k >= 0) w.bodies.splice(k, 1); im.taken = true; im.near = false; this.stolen = lg.row; P.setModel(lg.row.model, lg.row.paint, lg.row.livery); surv.swap(e, e.durability, e.tank, e.reliability);
    const b = lg.body, h = b.heading, out = (d: number) => w.city.nearestRoad(b.pos.x + Math.sin(h) * d, b.pos.z - Math.cos(h) * d)?.dist ?? 99; P.place(b.pos.x, b.pos.z, out(12) <= out(-12) ? h : h + Math.PI);   // you get in where it stands, nose to the gate
    police.addHeat(0, IMPOUND_HEAT); police.hold(8); this.c.banner(T('传奇车到手'), T`${lg.row.name} · 全城封锁！`, 'gold', true); return null;
  }
  /** Writes the state of the car on the road back into the garage. */
  wear(car: OwnedCar) { const s = this.c.surv.s; if (car.loaner || car.trial) return; car.durability = s.durability; car.fuel = s.fuel; car.reliability = s.reliability; if (!car.livery || car.livery === 'wide') car.paint = this.c.player.paint; this.c.garage.clampCar(car); }
  private goal() {
    const s = this.s, im = s.impound, k = s.heat > 0 && s.pursuit === 'COOLDOWN' ? (s.hidden ? 'hidden' : this.c.police.inHide ? 'hide' : 'cool') : s.active ? (s.active.legal ? 'fare' : 'run') : s.heat > 0 ? 'lose' : im?.near ? 'impound' : s.canExtract && (s.earned > 0 || s.trunk.length || this.stolen) ? 'greed' : 'find';
    const mend = this.shop.line(); if (mend) { this.goalKey = ''; s.objective = mend; return; }
    if (k !== this.goalKey) { this.goalKey = k; s.objective = GOALS[k]; }
  }
}
const GOALS: Record<string, string> = { hidden: T('熄火躲好了，别动'), hide: T('停下熄火，警星消得更快'), cool: T('躲开警察，等警星消掉'), fare: T('送乘客去下车点，开稳点'), run: T('送劫匪去交接点，要快'), lose: T('甩掉警察，别被看见'), impound: T('破门换车'), greed: T('再接一单，或回绿色车库'), find: T('白色小人载客，黄色袋子劫案') };
