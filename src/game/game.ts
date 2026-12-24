// The whole game without a picture: garage, raids, races. Main loop: player.step(dt, controls, game.mods()), then game.update(dt, controls).
import { T } from '../core/lang.ts';
import { Bus } from '../core/events.ts';
import { Rng, clamp } from '../core/math.ts';
import type { CarBody, CarSpecRow, CityQuery, Command, CommandResult, Controls, GameEvents, GameView, Ground, LootItem, PlayerVehicle, RunResult, TierId, Tone, VehicleMods } from '../core/types.ts';
import { ArcadeCar } from './ai/arcadeCar.ts';
import { Router } from './ai/astar.ts';
import { Police, type Quarry } from './ai/police.ts';
import { Race } from './ai/race.ts';
import { Rivals } from './ai/rivals.ts';
import { RoadNet } from './ai/roadnet.ts';
import { Traffic } from './ai/traffic.ts';
import type { World } from './ai/world.ts';
import { collideCity, collidePair } from './collision.ts';
import { BOSSES, bossOpen, rankOf, SPECS, TIERS, carValue, effective, spec } from './data.ts';
import { Garage, type Store } from './profile.ts';
import { Raid } from './raid.ts';
import { SurvivalSim } from './survival.ts';
import { Weather } from '../render/weather.ts';

const OK: CommandResult = { ok: true }, no = (why: string): CommandResult => ({ ok: false, why });
const money = (n: number) => `$${Math.round(n).toLocaleString('en-US')}`;
const NEAR_SPEED = 95 / 3.6, /** m/s of closing speed that leave no mark */ SOFT = 5, STEP = 1 / 60, SPENDS = new Set(['buy', 'upgrade', 'turf', 'buyOffer', 'repair', 'refuel', 'service', 'sellPart', 'scrap']), EQUIPS = new Set(['fit', 'unfit', 'paint', 'body', 'wheels']);
/** seconds before the police notice a race */
const RACE_CALM = 15;
const gnd: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 };
const IDLE: Controls = { steer: 0, throttle: 0, brake: 0, handbrake: 0, nitro: false, press: { smoke: false, engine: false, camera: false, impound: false, refuel: false, tow: false, stash: false, horn: false, pause: false, crank: false } };

export class Game {
  readonly events = new Bus<GameEvents>(); readonly view: GameView; specs: CarSpecRow[] = SPECS; readonly city: CityQuery; readonly player: PlayerVehicle; readonly seed: number;
  // the insides, open to tests and dev/game.html
  readonly garage: Garage; readonly world: World; readonly police: Police; readonly traffic: Traffic; readonly rivals: Rivals; raid: Raid | null = null; race: Race | null = null; surv: SurvivalSim | null = null;
  readonly weather = new Weather();
  /** damage taken by what was hit, for the balance sheet */ harm: Record<string, number> = {};
  private rng: Rng; private px = 0; private pz = 0; private knocked = false; private beep = 0; private next = 0; private pinSaid = false; private passing = new Map<number, number>(); private quarry: Quarry[] = []; private nobody: Quarry[] = [];
  // seconds until the same thing counts again
  private crashT = 0; private touchT = 0; private blameT = 0; private nearT = 0; private divertT = 0;
  private idle: VehicleMods = { maxSpeedMult: 1, torqueMult: 1, gripMult: 1, steerBias: 0, brakeMult: 1, engineEnabled: true, nitroActive: false };

  /** The same seed, controls and steps give the same game. */
  constructor(city: CityQuery, player: PlayerVehicle, storage?: Store, seed: number = Date.now() >>> 0) {
    this.city = city; this.player = player; this.seed = seed; this.rng = new Rng(seed); this.garage = new Garage(this.rng, storage); const net = new RoadNet(city.graph);
    const w: World = (this.world = { city, net, router: new Router(net), rng: this.rng, events: this.events, time: 0, wet: 1, player, bodies: [player], smokes: [], nextId: 100 });
    this.police = new Police(w); this.traffic = new Traffic(w); this.rivals = new Rivals(w, { take: (r, j) => this.raid?.rivalTook(r, j), left: (r, j) => this.raid?.rivalLeft(j, r), board: (r, j, dt) => this.raid?.rivalBoards(r, j, dt) ?? 0 });
    this.police.onSpikes = () => this.spikes();
    this.police.onDivert = () => { if (this.divertT <= 0) { this.divertT = 12; this.events.emit('diverted', {}); this.say(T('有警察改追对手了！'), 'good'); } };
    this.police.onRoadblock = () => this.say(this.garage.profile.turf.scanner >= 2 ? T('监听站：前面有路障，绕开！') : T('前方有路障！'), 'police');
    this.view = { phase: 'garage', profile: this.garage.profile, raid: null, race: null, survival: null, result: null, cars: [], player, paused: false, weather: this.weather, evening: false }; this.dress();
  }
  private say = (text: string, tone: Tone) => this.events.emit('alert', { text, tone });
  private banner = (title: string, sub: string, tone: Tone, big: boolean) => this.events.emit('banner', { title, sub, tone, big });
  /** The player's car looks like the one selected in the garage. */
  private dress() { const c = this.garage.selected, P = this.player; if (P.model !== c.model || P.paint !== c.paint || P.livery !== c.livery || (P.rim ?? '') !== (c.rim ?? '')) P.setModel(c.model, c.paint, c.livery, c.rim ?? ''); P.damage = 1 - c.durability / effective(c).durability; P.punctured = P.nitro = P.siren = false; }
  mods(): VehicleMods { const i = this.idle, held = !!this.view.race && this.view.race.countdown > 0; if (this.surv && !held) return this.surv.mods; i.torqueMult = held ? 0 : 1; return i; }

  /** All cars free to choose, or a career from the borrowed Altima on; asked without a value it answers. */
  trial(on?: boolean): boolean { if (on !== undefined && this.view.phase === 'garage') { this.garage.setTrial(on); this.dress(); this.garage.save(); } return this.garage.trial; }
  // ---------------------------------------------------------------- commands
  cmd(c: Command): CommandResult { const r = this.command(c); this.events.emit('ui', { kind: !r.ok ? 'deny' : SPENDS.has(c.t) ? 'buy' : EQUIPS.has(c.t) ? 'equip' : 'tap' }); return r; }
  private command(c: Command): CommandResult {
    const v = this.view, live = v.phase === 'raid' || v.phase === 'race';
    switch (c.t) {
      case 'pause': if (!live) return no(T('现在不能暂停')); v.paused = c.on; return OK;
      case 'setting': { const r = this.garage.cmd(c)!; if (r.ok && c.key === 'weather' && live) this.weather.choose(c.value); if (r.ok && c.key === 'hour' && live && this.view.raid?.tier !== 'midnight' && this.view.raid?.tier !== 'redalert') this.view.evening = this.dusk(); return r; }
      case 'continue': if (v.phase !== 'result') return no(T('还没结束')); this.leave(); return OK;
      case 'stash': { if (v.phase !== 'raid') return no(T('出车时才能用')); const why = this.raid!.stash(c.uid); return why ? no(why) : OK; }
      case 'abandon': // leaving a chase is being caught; leaving in peace costs the takings
        if (v.phase === 'race') this.finish('race-lost'); else if (v.phase !== 'raid') return no(T('现在没出车')); else if (this.police.heat > 0) this.finish('busted'); else { this.raid!.s.earned = 0; this.raid!.s.trunk.length = 0; this.raid!.stolen = null; this.finish('towed'); }
        return OK;
    }
    if (v.phase !== 'garage') return no(T('先回车库'));
    if (c.t === 'start') return this.startRaid(c.tier); if (c.t === 'race') return this.startRace(c.boss);
    const r = this.garage.cmd(c) ?? no(T('操作无效')); if (r.ok) this.dress(); return r;
  }
  /** Why the selected car may not go there, or null. */
  barred(tier: TierId): string | null {
    const t = TIERS[tier]; if (!t) return T('没有这个场次'); if (this.garage.selected.trial) return null; if (carValue(this.garage.selected) < t.minValue) return T`车要值 ${money(t.minValue)} 才能进`; return this.garage.profile.cash < t.fee ? T`入场费 ${money(t.fee)}，钱不够` : null;
  }
  private startRaid(tier: TierId): CommandResult {
    const why = this.barred(tier); if (why) return no(why); const G = this.garage, p = G.profile, t = TIERS[tier], car = G.selected; if (car.trial) G.freshenTrial(); else p.cash -= t.fee; if (car.loaner) G.freshenLoaner(); const e = effective(car);
    car.fuel = Math.min(e.tank, car.fuel + e.tank * 0.15 * p.turf.tank); G.clampCar(car); this.clean(); this.sky(tier); const surv = (this.surv = new SurvivalSim(e, car.durability, car.fuel, car.reliability, this.rng, this.events));
    const raid = (this.raid = new Raid({ w: this.world, garage: G, police: this.police, rivals: this.rivals, surv, player: this.player, say: this.say, banner: this.banner }, tier)); this.dress(); this.put(raid.spawn); this.traffic.reset(t.traffic); raid.begin();
    this.police.reset({ heat: t.heat, skill: t.copSkill, count: t.cops, max: 10, roadblock: t.roadblock, bust: t.bust, sight: t.sight, grow: t.grow, growTo: t.growTo, cool: t.cool, rival: this.pace(e) });
    raid.s.heat = this.police.heat; raid.s.pursuit = this.police.state; raid.s.roadblocks = this.police.roadblocks; if (!car.loaner && !car.trial) car.raids++; p.stats.raids++; G.save(); this.view.raid = raid.s; this.enter('raid'); this.banner(t.name, t.desc, tier === 'redalert' ? 'police' : 'info', true); return OK;
  }
  private startRace(n: number): CommandResult {
    const row = BOSSES.find((b) => b.n === n), G = this.garage, car = G.selected; if (!row) return no(T('没有这位对手')); if (car.loaner) return no(T('借来的车不能押')); if (G.profile.beaten.includes(row.livery)) return no(T('他已经输给你了')); if (!bossOpen(G.profile.beaten, BOSSES.indexOf(row))) return no(T('先赢下前一位'));
    if (car.trial) G.freshenTrial(); const e = effective(car); if (car.fuel < e.tank * 0.2) return no(T('油不够跑完，先加油')); this.clean(); this.sky('day'); this.surv = new SurvivalSim(e, car.durability, car.fuel, car.reliability, this.rng, this.events); this.next = 0;
    const race = (this.race = new Race(this.world, row, () => ({ x: this.player.pos.x, z: this.player.pos.z, next: this.next }))); this.dress(); this.put(race.grid); this.world.bodies.push(race.boss); this.traffic.reset(12);
    this.police.reset({ heat: 0, skill: 0.8 + 0.03 * (6 - n), count: 0.6, max: 5, roadblock: 25, bust: 3.4, sight: 130, grow: 0.01, growTo: 3, cool: 1, rival: this.pace(e) }); this.beep = 4; if (!car.trial) car.raids++; G.save();
    this.guideT = 1; race.show(this.player, 0); this.view.race = { guide: race.guide, boss: n, bossName: `${row.title} · ${row.name}`, countdown: 3, time: 0, checkpoints: race.checkpoints, next: 0, bossNext: 0, position: 2, pot: `${row.car} + ${money(row.prize)}` }; this.enter('race'); this.banner(`${rankOf(row)} ${row.name}`, T`押车赛 · ${row.route}`, 'gold', true); return OK;
  }
  private pace(e: ReturnType<typeof effective>) { return { top: e.topKmh / 3.6, accel: spec(this.garage.selected.model).accel * e.torque }; }
  /** Day runs go in turn through noon and evening, unless one of them is asked for. */
  private dusk() { const h = this.garage.profile.settings.hour; return h === 2 || (h !== 1 && this.garage.profile.stats.raids % 2 === 1); }
  /** The weather of this run; its own dice, so that the run itself stays the same in any weather. */
  private sky(tier: TierId) { this.view.evening = tier === 'day' && this.dusk(); this.weather.start(tier, this.garage.profile.settings.weather, this.seed + this.garage.profile.stats.raids * 7919 + this.garage.selected.raids * 104729); this.world.wet = this.weather.grip; }
  private enter(phase: 'raid' | 'race') { this.view.phase = phase; this.view.survival = this.surv!.s; this.surv!.update(1e-4, IDLE, this.player, 0, phase === 'raid', 1, () => {}, () => 0); this.list(); }
  private put(g: { x: number; z: number; heading: number }) { this.player.place(g.x, g.z, g.heading); this.px = this.player.pos.x; this.pz = this.player.pos.z; }
  private clean() {
    const w = this.world, v = this.view; w.bodies.length = 1; w.smokes.length = 0; this.police.cops.length = 0; this.police.roadblocks.length = 0; this.police.heat = 0; this.traffic.civs.length = 0; this.rivals.list.length = 0; this.passing.clear();
    this.raid = this.race = this.surv = null; v.raid = v.race = v.survival = v.result = null; v.paused = false; this.crashT = this.touchT = this.blameT = this.nearT = this.divertT = 0;
  }
  private leave() { this.clean(); this.view.phase = 'garage'; this.view.cars.length = 0; this.garage.freshenLoaner(); this.garage.freshenTrial(); this.dress(); this.garage.save(); }
  private list() { const v = this.view.cars, b = this.world.bodies; v.length = b.length - 1; for (let i = 1; i < b.length; i++) v[i - 1] = b[i]; }

  // ---------------------------------------------------------------- the end of a run
  private finish(outcome: RunResult['outcome']) {
    const G = this.garage, p = G.profile, car = G.selected, raid = this.raid, race = this.race, name = car.name, S = this.surv!, lines: RunResult['lines'] = [], loot: LootItem[] = []; let cash = 0, lost: string | null = null, won: string | null = null, title: string;
    const keep = (it: LootItem, label: string) => { loot.push(it); if (it.kind === 'relic') { cash += it.value; G.addRelic(it.id); lines.push({ label, value: `${it.name} +${money(it.value)}`, tone: 'gold' }); } else { G.addPart(it.id); lines.push({ label, value: it.name, tone: 'gold' }); } };
    const forfeit = (label: string) => { lost = name; G.lose(car.uid); lines.push({ label, value: name, tone: 'bad' }); };
    if (raid) {
      const s = raid.s, home = outcome === 'extracted' || outcome === 'towed';
      if (home) {
        title = outcome === 'towed' ? T('拖车回库') : raid.stolen ? T('传奇车入库！') : T('成功撤离'); if (s.earned) { cash += s.earned; lines.push({ label: T('本局收入'), value: `+${money(s.earned)}`, tone: 'good' }); }
        for (const it of s.safe) keep(it, it.kind === 'relic' ? T('带出大红') : T('传奇件入库')); for (const it of s.trunk) keep(it, it.kind === 'relic' ? T('带出大红') : T('传奇件入库'));
        if (raid.stolen) { const g = raid.stolen, c = G.add(g.model, { legendary: true, name: g.name, paint: g.paint, livery: g.livery, upgrades: { ...g.upgrades } }); raid.wear(c); won = c.name; p.selected = c.uid; lines.push({ label: T('传奇车归你'), value: c.name, tone: 'gold' }); this.events.emit('unlock', { model: c.model }); } else if (!raid.legend?.body || !s.impound?.taken) raid.wear(car);
        if (outcome === 'extracted') { p.stats.extracted++; G.refreshMarket(); } lines.push({ label: T('战绩'), value: T`劫案 ${raid.heists} · 载客 ${raid.legal}${raid.hijacks ? T` · 截胡 ${raid.hijacks}` : ''}` });
      } else {
        title = outcome === 'busted' ? T('被捕') : T('撞毁'); for (const it of s.safe) keep(it, T('暗格保住')); if (s.earned) lines.push({ label: outcome === 'busted' ? T('收入没收') : T('收入丢失'), value: `-${money(s.earned)}`, tone: 'bad' }); for (const it of s.trunk) lines.push({ label: T('丢失'), value: it.name, tone: 'bad' });
        if (raid.stolen) lines.push({ label: raid.stolen.name, value: T('没带出来，你的车还在'), tone: 'bad' }); else if (car.loaner || car.trial) lines.push({ label: car.trial ? T('试驾车') : T('借来的车'), value: T('不用赔') }); else forfeit(T('永久失去')); if (outcome === 'busted') p.stats.busted++; else p.stats.wrecked++;
      }
    } else {
      const b = race!.row;
      if (outcome === 'race-won') {
        title = T`击败 ${b.name}`; cash = b.prize; Object.assign(car, { durability: S.s.durability, fuel: S.s.fuel, reliability: S.s.reliability }); G.clampCar(car); if (!p.beaten.includes(b.livery)) p.beaten.push(b.livery);
        const c = G.add(b.model, { name: b.car, paint: b.paint, livery: b.livery, upgrades: { ...b.upgrades } }); won = c.name; p.selected = c.uid; lines.push({ label: T('奖金'), value: `+${money(cash)}`, tone: 'good' }, { label: T('赢来的车'), value: b.car, tone: 'gold' }, { label: T('已击败对手'), value: `${p.beaten.length} / ${BOSSES.length}` }); this.events.emit('unlock', { model: b.model });
      } else { title = outcome === 'race-lost' ? T`${b.name} 赢了` : outcome === 'busted' ? T('比赛中被捕') : T('比赛中撞毁'); if (car.trial) lines.push({ label: T('试驾车'), value: T('不用交车') }); else forfeit(T('车归对手')); if (outcome === 'busted') p.stats.busted++; else if (outcome === 'wrecked') p.stats.wrecked++; }
    }
    p.cash += cash; p.stats.earned += cash; lines.push({ label: T('现金'), value: money(p.cash) });
    this.view.result = { outcome, title, lines, cash, loot, lostCar: lost, newCar: won }; this.view.phase = 'result'; this.view.paused = false; G.save(); this.events.emit('end', { outcome });
  }

  // ---------------------------------------------------------------- the clock
  update(dt: number, c: Controls) {
    const v = this.view; if (v.paused || (v.phase !== 'raid' && v.phase !== 'race') || !(dt > 0)) return; dt = Math.min(dt, 0.12); this.weather.step(dt); this.world.wet = this.weather.grip;
    const w = this.world, P = this.player, S = this.surv!, raid = this.raid, race = this.race, rs = v.race, held = !!rs && rs.countdown > 0; this.crashT -= dt; this.touchT -= dt; this.blameT -= dt; this.nearT -= dt; this.divertT -= dt;
    if (held) this.countdown(dt); if (c.press.horn) this.traffic.horn();
    // The player's own step was one long move: take it back and walk it in short pieces, the others stepping alongside, so that nothing is jumped over.
    const mx = P.pos.x - this.px, mz = P.pos.z - this.pz, far = Math.hypot(mx, mz), n = Math.max(1, Math.ceil(dt / STEP - 0.05)), split = far < 25 ? Math.max(n, Math.ceil(far / 0.7)) : n, h = dt / n; let ai = 0; this.knocked = false; if (split > 1 && far < 25) P.push(-mx * (1 - 1 / split), -mz * (1 - 1 / split));
    for (let j = 0; j < split; j++) {
      if (j && far < 25) { if (this.knocked) P.push((P.vel.x * dt) / split, (P.vel.z * dt) / split); else P.push(mx / split, mz / split); }
      if (ai * split <= j * n && ai < n) { ai++; this.others(h, held); }
      collideCity(P, this.city, this.hit); for (let i = 1; i < w.bodies.length; i++) collidePair(P, w.bodies[i], this.hit);
    }
    this.px = P.pos.x; this.pz = P.pos.z;
    let wet = 1; if (w.wet < 1) { this.city.ground(P.pos.x, P.pos.z, P.pos.y, gnd); wet = gnd.surface === 1 || gnd.surface === 5 ? w.wet : (1 + w.wet) / 2; }
    S.update(dt, c, P, this.police.heat, !!raid, wet, this.say, this.rescue); this.nearMisses();
    const pin = this.police.bust; if (pin > 0.12 && !this.pinSaid) { this.pinSaid = true; this.say(T('被夹住了，快冲出去！'), 'police'); } else if (pin <= 0) this.pinSaid = false;
    if (raid) raid.update(dt, c); else if (!held) this.racing(dt);
    this.list(); const raceEnd = race && rs && v.phase === 'race' ? (this.next >= race.checkpoints.length || race.boss.wrecked ? 'race-won' : race.bossNext >= race.checkpoints.length ? 'race-lost' : null) : null;
    if (S.wrecked) this.finish('wrecked'); else if (pin >= 1) this.finish('busted'); else if (raid?.done) this.finish(raid.done); else if (raceEnd) this.finish(raceEnd);
  }
  private rescue = () => (this.raid ? this.raid.rescue() : 18);
  /** Everybody but the player moves. */
  private others(h: number, held: boolean) {
    const w = this.world, b = w.bodies; w.time += h; for (let i = w.smokes.length - 1; i >= 0; i--) { const q = w.smokes[i]; q.age += h; q.r = Math.min(13, q.r + h * 6); if (q.age >= q.life) w.smokes.splice(i, 1); }
    if (this.race) this.race.update(h, !held); if (held) return; this.traffic.update(h);
    if (this.raid) { const l = this.rivals.list, q = this.quarry; this.rivals.update(h, this.raid.s.jobs); q.length = l.length; for (let i = 0; i < l.length; i++) { q[i] ??= { car: l[i].car, carrying: false }; q[i].car = l[i].car; q[i].carrying = !!l[i].job; } this.police.update(h, q); } else this.police.update(h, this.nobody);
    for (let i = 1; i < b.length; i++) { const a = b[i] as ArcadeCar; if (!a.frozen || a.vel.x || a.vel.z) collideCity(a, this.city, this.hit); for (let k = i + 1; k < b.length; k++) collidePair(a, b[k], this.hit); }
  }
  private countdown(dt: number) {
    const P = this.player, g = this.race!.grid, rs = this.view.race!; P.vel.x = P.vel.y = P.vel.z = 0; P.yawRate = 0; if (Math.hypot(P.pos.x - g.x, P.pos.z - g.z) > 0.02) P.push(g.x - P.pos.x, g.z - P.pos.z); this.px = P.pos.x; this.pz = P.pos.z;
    rs.countdown = Math.max(0, rs.countdown - dt); const k = Math.ceil(rs.countdown); if (k >= this.beep) return; this.beep = k; this.events.emit('countdown', { n: k }); if (k) return; this.banner('GO!', '', 'good', true);
  }
  private guideT = 0;
  private racing(dt: number) {
    const r = this.race!, rs = this.view.race!, P = this.player, N = r.checkpoints.length, q = r.checkpoints[this.next]; rs.time += dt; const t = rs.time, heat = r.row.heat; if (heat && t >= RACE_CALM && t - dt < RACE_CALM) { this.police.addHeat(heat); this.say(T('警察盯上了比赛'), 'police'); }
    if (q && Math.hypot(P.pos.x - q.x, P.pos.z - q.z) < r.radius) { this.next++; this.guideT = 0; this.events.emit('checkpoint', { n: this.next }); if (this.next === N - 1) this.say(T('最后一个检查点！'), 'good'); }
    if ((this.guideT -= dt) <= 0) { this.guideT = 0.8; r.show(P, this.next); }
    rs.next = this.next; rs.bossNext = r.bossNext; rs.position = r.progress(P.pos.x, P.pos.z, this.next) >= r.progress(r.boss.pos.x, r.boss.pos.z, r.bossNext) ? 1 : 2;
  }

  // ---------------------------------------------------------------- hits
  private hit = (a: CarBody, b: CarBody | null, f: number, nx: number, nz: number, x: number, z: number) => {
    const P = this.player;
    if (a !== P && b !== P) {
      const A = a as ArcadeCar, B = b as ArcadeCar | null; if (f > 7) { A.hurt((f - 6) * 1.5 * (B ? Math.min(1.8, B.mass / A.mass) : 1)); B?.hurt((f - 6) * 1.5 * Math.min(1.8, A.mass / B.mass)); }
      if (f > 5 && Math.hypot(x - P.pos.x, z - P.pos.z) < 130) this.events.emit('crash', { x, y: a.pos.y, z, force: f, player: false }); return;
    }
    this.knocked = true; this.touchT = 0.6; const o = (a === P ? b : a) as ArcadeCar | null, s = a === P ? 1 : -1; if (f > 1.5 && (this.crashT <= 0 || f > 6)) { this.crashT = 0.12; this.events.emit('crash', { x, y: P.pos.y, z, force: f, player: true }); }
    // closing speed hurts, scraping does not
    if (f > SOFT) { const d = (f - SOFT) * (o ? 1.15 * clamp(o.mass / P.mass, 0.7, 1.6) : 1.6); this.surv!.hurt(d); this.harm[o ? o.role : 'wall'] = (this.harm[o ? o.role : 'wall'] ?? 0) + d; } this.raid?.jolt(f); if (!o) return; o.hurt(Math.max(0, f - 4) * 2.4 * clamp(P.mass / o.mass, 0.5, 1.5));
    // whose fault? his who drove into the other
    const guilty = -(P.vel.x * nx + P.vel.z * nz) * s > (o.vel.x * nx + o.vel.z * nz) * s, cop = this.police.of(o);
    if (cop) { this.police.struck(cop, f); if (guilty && f > (this.police.heat < 1 ? 3 : 6) && this.blameT <= 0) { this.blameT = 2.5; const calm = this.police.heat < 1; if (calm) this.say(T('撞了警车，被通缉了！'), 'police'); this.police.addHeat(calm ? 0 : 0.15, 1.1); } }
    else if (o.role === 'civ') { if (guilty && f > 9 && this.blameT <= 0 && this.raid) { this.blameT = 4; this.police.addHeat(0.5, 1.1); this.say(T('撞了别人的车，被报警了'), 'police'); } }
    else if (this.raid) { const r = this.rivals.of(o); if (r && r.car.stun <= 0 && (guilty || f > 9) && (f > 6 || (f > 3 && Math.abs(o.yawRate) > 1.1))) this.raid.hijack(r); }
  };
  private spikes() { const S = this.surv!; if (!S.spikes()) this.say(T('碳纤胎，不怕钉刺带'), 'good'); else { this.say(S.e.runFlat ? T('扎胎了，防爆胎还能开') : T('爆胎！稳住方向'), 'bad'); this.raid?.jolt(4); } }
  /** Hull to hull past a civilian above 95 km/h, without touching. */
  private nearMisses() {
    const P = this.player, v = Math.hypot(P.vel.x, P.vel.z), fx = Math.sin(P.heading), fz = -Math.cos(P.heading);
    for (const c of this.traffic.civs) {
      const b = c.car, dx = b.pos.x - P.pos.x, dz = b.pos.z - P.pos.z; if (dx * dx + dz * dz > 600) { if (this.passing.size) this.passing.delete(b.id); continue; }
      const ahead = dx * fx + dz * fz, side = dx * -fz + dz * fx, gap = Math.abs(side) - P.hw - b.hw, was = this.passing.get(b.id); this.passing.set(b.id, ahead);
      if (was !== undefined && was > 0 && ahead <= 0 && v > NEAR_SPEED && gap > 0 && gap < 1.9 && this.nearT <= 0 && this.touchT <= 0) { this.nearT = 0.5; this.surv!.nearMiss(); this.events.emit('nearMiss', { side: side < 0 ? -1 : 1, speed: v }); }
    }
  }
}
