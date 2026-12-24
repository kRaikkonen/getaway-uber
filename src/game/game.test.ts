// @ts-nocheck  (Node types are not installed)
//   node --test --experimental-transform-types src/game/*.test.ts        (core/math.ts has a parameter property: strip-types refuses it)
//   RAIDS=200 (FROM=n: start at raid n) for the long run. The real city is used as well when docs/city_ready.txt is there.
import test from 'node:test'; import assert from 'node:assert/strict';
import { Rng } from '../core/math.ts';
import { ArcadeCar } from './ai/arcadeCar.ts';
import { CIVIL, RACER, Router } from './ai/astar.ts';
import { courseOf } from './ai/race.ts';
import { newLoc, Path, RoadNet } from './ai/roadnet.ts';
import { wouldBeSeen } from './ai/world.ts';
import { Bot, MemoryStore, controls, playRaid } from './bot.ts';
import { collideCity, collidePair } from './collision.ts';
import * as D from './data.ts';
import { FakePlayer } from './fakePlayer.ts';
import { Game } from './game.ts';
import { Garage, SAVE_KEY, SAVE_VERSION, freshProfile, migrate } from './profile.ts';
import { loadCity, realCityReady } from './tools/loadCity.ts';
import { shortest } from './tools/shortest.ts';

const cities = [['mock', await loadCity('mock')]]; if (realCityReady()) cities.push(['real', await loadCity('real')]);
const DT = 1 / 60, mock = cities[0][1];
function setup(city = mock, { seed = 1, car = 'wrx', lv = 0, cash = 1e5, store = new MemoryStore() } = {}) {
  const p = new FakePlayer(city), g = new Game(city, p, store, seed); g.garage.profile.cash = cash; let own = null;
  if (car) { own = g.garage.add(car); for (const k in own.upgrades) own.upgrades[k] = Math.min(3, lv); own.durability = own.fuel = own.reliability = 1e4; g.garage.clampCar(own); g.garage.profile.selected = own.uid; }
  const heard = {}; for (const k of ['alert', 'banner', 'pickup', 'dropoff', 'jackpot', 'steal', 'puncture', 'stall', 'misfire', 'breaker', 'painted', 'refuelled', 'end', 'countdown', 'checkpoint', 'nearMiss', 'roadblock', 'diverted', 'smoke', 'crash', 'pursuit', 'heat']) g.events.on(k, (e) => (heard[k] ??= []).push(e)); return { p, g, own, heard, store };
}
const stay = (g, p, s, over = {}, press = {}) => { const c = controls(); Object.assign(c, over); Object.assign(c.press, press); for (let t = 0; t < s && (g.view.phase === 'raid' || g.view.phase === 'race'); t += DT) { p.step(DT, c, g.mods()); g.update(DT, c); for (const k in c.press) c.press[k] = false; } };
const go = (g, p, q) => { p.place(q.x, q.z, q.heading ?? 0); g.px = p.pos.x; g.pz = p.pos.z; };
const start = (g, tier = 'day') => assert.deepEqual(g.cmd({ t: 'start', tier }), { ok: true });
/** An empty street: only the rules, no traffic, no police, no rivals. */
const alone = (g) => { g.world.bodies.length = 1; g.traffic.civs = []; g.rivals.list = []; g.police.cops.length = 0; g.police.desired = () => 0; };

test('data: the tables of the design document', () => {
  const top = { altima: [1200, 168, 150, 75, 58], bmw: [2800, 192, 175, 85, 76], s4: [5200, 216, 255, 100, 72], mazda3: [7600, 228, 195, 92, 91], s3: [10500, 244, 210, 95, 87], wrx: [14800, 256, 230, 110, 90], m5: [21000, 272, 260, 120, 84], a7l: [16500, 250, 240, 118, 86], a3rally: [0, 288, 265, 125, 95] };
  for (const s of D.SPECS) { if (top[s.model]) assert.deepEqual([s.price, s.topKmh, s.durability, s.tank, s.reliability], top[s.model], s.model); const min = s.tank / s.burn / 60; assert.ok(min >= 9 && min <= 16, `${s.model} ${min} min`); }
  assert.deepEqual(D.HEISTS.map((h) => [h.min, h.max, h.heat]), [[2000, 2900, 1.2], [4600, 6400, 2.1], [9500, 13000, 3], [18000, 25000, 4.2]]); assert.equal(D.HEISTS[0].time, 55); assert.equal(D.HEISTS[3].time, 72);
  assert.deepEqual(D.BOSSES.slice(0, D.LADDER).map((b) => [b.n, b.model, b.prize]), [[6, 'altima', 2500], [5, 'bmw', 4000], [4, 'mazda3', 7000], [3, 's3', 12000], [2, 'a7l', 16000], [1, 'wrx', 22000]]);
  assert.equal(D.streakMult(0), 1); assert.equal(D.streakMult(1), 1.25); assert.equal(D.streakMult(50), 3);
  const e = D.effective({ model: 'wrx', upgrades: { ...D.noUpgrades(), tires: 3 }, parts: ['ecu', 'carbon'] }); assert.ok(e.runFlat && e.spikeProof && e.neverStall && e.reliability === 99);
});

test('rivals: old saves keep the four that were beaten, the new ones are open where they stand', () => {
  const b = migrate({ ...freshProfile(), beaten: undefined, bosses: 3 }).beaten; assert.deepEqual(b, ['boss1', 'boss2', 'boss3']); assert.deepEqual(D.BOSSES.slice(0, D.LADDER).map((_, i) => D.bossOpen(b, i)), [true, true, true, true, true, false]);
  assert.deepEqual(D.BOSSES.slice(0, D.LADDER).map((_, i) => D.bossOpen([], i)), [true, false, false, false, false, false]);
});

test('garage: buying, upgrading, fitting, selling, never a dead end', () => {
  const s = new MemoryStore(), G = new Garage(new Rng(3), s), P = G.profile; assert.equal(P.cars.length, 1); assert.ok(P.cars[0].loaner); assert.equal(G.cmd({ t: 'buy', model: 'bmw' }).ok, false); assert.equal(G.cmd({ t: 'buy', model: 'a3rally' }).ok, false); P.cash = 30000;
  assert.ok(G.cmd({ t: 'buy', model: 'bmw' }).ok); assert.equal(P.cash, 27200); const c = G.selected; assert.equal(c.model, 'bmw');
  const d0 = c.durability; assert.ok(G.cmd({ t: 'upgrade', uid: c.uid, key: 'armor' }).ok); assert.ok(c.durability > d0); for (let i = 0; i < 3; i++) G.cmd({ t: 'upgrade', uid: c.uid, key: 'armor' }); assert.equal(G.cmd({ t: 'upgrade', uid: c.uid, key: 'armor' }).why, '已经满级');
  for (const q of ['turbo', 'ecu', 'carbon']) G.addPart(q); assert.ok(G.cmd({ t: 'fit', uid: c.uid, part: 'turbo' }).ok); assert.equal(G.cmd({ t: 'fit', uid: c.uid, part: 'turbo' }).ok, false); assert.ok(G.cmd({ t: 'fit', uid: c.uid, part: 'ecu' }).ok); assert.equal(G.cmd({ t: 'fit', uid: c.uid, part: 'carbon' }).why, '每车最多 2 件');
  const cash = P.cash; assert.ok(G.cmd({ t: 'sellPart', part: 'carbon' }).ok); assert.equal(P.cash - cash, 3600); assert.ok(G.cmd({ t: 'unfit', uid: c.uid, part: 'ecu' }).ok); assert.equal(P.stashParts.ecu, 1);
  c.durability = 10; c.fuel = 5; c.reliability = 30; for (const t of ['repair', 'refuel', 'service']) assert.ok(G.cmd({ t, uid: c.uid }).ok); const e = D.effective(c); assert.deepEqual([c.durability, c.fuel, c.reliability], [e.durability, e.tank, e.reliability]);
  assert.equal(G.cmd({ t: 'scrap', uid: 'loaner' }).ok, false); assert.equal(G.cmd({ t: 'upgrade', uid: 'loaner', key: 'engine' }).ok, false); assert.ok(G.cmd({ t: 'paint', uid: c.uid, color: 0x112233 }).ok);
  P.cash = 1e6; for (let i = 0; i < 2; i++) assert.ok(G.cmd({ t: 'turf', key: 'stash' }).ok); assert.equal(G.cmd({ t: 'turf', key: 'stash' }).ok, false); assert.equal(P.turf.stash, 2); const slots = D.garageSlots(P); while (P.cars.length - 1 < slots) assert.ok(G.cmd({ t: 'buy', model: 'altima' }).ok); assert.equal(G.cmd({ t: 'buy', model: 'altima' }).ok, false);
  assert.ok(G.cmd({ t: 'buyOffer', i: 0 }).ok); assert.equal(G.cmd({ t: 'buyOffer', i: 0 }).ok, false); const again = new Garage(new Rng(9), s); assert.deepEqual(again.profile, P);
  for (const x of [...P.cars]) G.cmd({ t: 'scrap', uid: x.uid }); assert.equal(P.cars.length, 1); assert.ok(G.selected.loaner); G.lose('loaner'); assert.equal(P.cars.length, 1);
  // tired cars: dearer, weaker, still worth something
  const t = G.add('wrx'), fresh = D.effective(t).reliability; t.durability = 100; const r0 = D.repairCost(P, t); t.raids = 25; assert.ok(D.repairCost(P, t) > r0 * 1.5); assert.ok(D.effective(t).reliability < fresh); assert.ok(D.scrapValue(t) > 1000);
});

test('save files: old, broken and hostile ones load', () => {
  for (const raw of [null, 7, [], {}, { cash: NaN, cars: 'x' }, { cars: [{ model: 'nope' }, null, { model: 'wrx', durability: -5, fuel: 1e9, upgrades: { engine: 99 }, parts: ['turbo', 'turbo', 'x', 'ecu', 'carbon'] }], selected: 'gone' }]) { const p = migrate(raw); assert.ok(p.cars.length >= 1 && p.cars[0].loaner && Number.isFinite(p.cash) && p.version === SAVE_VERSION && p.cars.some((c) => c.uid === p.selected)); const w = p.cars[1]; if (w) { assert.equal(w.upgrades.engine, 4); assert.equal(w.parts.length, 2); assert.ok(w.durability >= 1 && w.fuel <= D.effective(w).tank); } }
  const old = migrate({ version: 1, money: 777, fleet: [{ uid: 'a', model: 'bmw' }] }); assert.equal(old.cash, 777); assert.equal(old.cars[1].model, 'bmw'); const s = new MemoryStore(); s.setItem(SAVE_KEY, '{broken'); assert.equal(new Garage(new Rng(1), s).profile.cash, freshProfile().cash);
  const thrower = { getItem() { throw 1; }, setItem() { throw 1; }, removeItem() {} }; new Garage(new Rng(1), thrower).save();
});

test('collisions: nothing is jumped over at 80 m/s, mass counts, scraping is cheap', () => {
  const wall = { ground: (_x, _z, _y, o) => Object.assign(o, { y: 0, surface: 0 }), bounds: { x0: -1e4, z0: -1e4, x1: 1e4, z1: 1e4 }, collide(x, z, h, hl, hw, out) { const ex = Math.abs(Math.sin(h)) * hl + Math.abs(Math.cos(h)) * hw, near = 100 - 0.3, far = 100 + 0.3; if (x + ex < near || x - ex > far) return 0; const s = x < 100 ? -1 : 1; out[0].nx = s; out[0].nz = 0; out[0].depth = s < 0 ? x + ex - near : far - (x - ex); out[0].x = 100; out[0].z = z; return 1; } };
  const { g, p } = setup(); start(g); alone(g); g.world.city = wall; g.city = wall; g.raid.update = () => {}; let worst = 0; g.events.on('crash', (e) => (worst = Math.max(worst, e.force)));
  for (const dt of [1 / 120, 1 / 60, 1 / 30, 1 / 15]) { p.pos.x = 60; p.pos.z = 0; p.heading = Math.PI / 2; g.px = 60; g.pz = 0; p.yawRate = 0; p.vel.x = 80; p.vel.z = 0; for (let i = 0; i < 1.2 / dt && g.view.phase === 'raid'; i++) { p.pos.x += p.vel.x * dt; p.pos.z += p.vel.z * dt; g.surv.s.durability = 1e6; g.surv.wrecked = false; g.update(dt, controls()); assert.ok(p.pos.x < 100, `through the wall at dt ${dt}: ${p.pos.x}`); } } assert.ok(worst > 70);
  const car = (m, x, v, h) => { const c = new ArcadeCar(); c.setup({ role: 'civ', model: 'bmw', paint: 0, livery: '', hl: 2.3, hw: 0.9, hh: 0.7, mass: m, top: 40, accel: 5, grip: 1, durability: 100 }); c.pos.x = x; c.vel.x = v; c.heading = h; return c; };
  const a = car(1500, 0, 20, Math.PI / 2), b = car(3000, 4.55, 0, Math.PI / 2); let f = 0; assert.ok(collidePair(a, b, (_a, _b, n) => (f = n))); assert.ok(Math.abs(f - 20) < 0.01); assert.ok(Math.abs(a.vel.x * 1500 + b.vel.x * 3000 - 30000) < 1); assert.ok(b.vel.x > 7 && a.vel.x < 4);
  // along a wall at a shallow angle: keeps most of its speed and comes free
  const c = car(1500, 95, 0, 0.12); c.vel.x = Math.sin(0.12) * 30; c.vel.z = -Math.cos(0.12) * 30; let hard = 0; const flat = { ...wall, ground: (_x, _z, _y, o) => Object.assign(o, { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 }) }; c.throttle = 0.6; for (let i = 0; i < 180; i++) { c.steer = -0.1; c.step(DT, flat); collideCity(c, wall, (_a, _b, n) => (hard = Math.max(hard, n))); } assert.ok(Math.hypot(c.vel.x, c.vel.z) > 20, `stuck to the wall ${Math.hypot(c.vel.x, c.vel.z)}`); assert.ok(hard < 5);
});

test('survival: fuel, thresholds, failures, tyres, nitro', () => {
  const { g, p } = setup(mock, { car: 'altima' }); start(g); alone(g); const S = g.surv, c = controls(), run = (s, over = {}) => { Object.assign(c, { throttle: 0, nitro: false }, over); for (let t = 0; t < s; t += DT) S.update(DT, c, p, 0, true, 1, () => {}, () => 25); };
  S.s.reliability = 95; run(60, { throttle: 1 }); assert.ok(Math.abs(75 - S.s.fuel - 7.5) < 0.1, `burnt ${75 - S.s.fuel}`); const idle = S.s.fuel; run(60); assert.ok(idle - S.s.fuel < 0.2);
  S.s.reliability = 99; S.s.durability = S.s.durabilityMax * 0.29; run(0.1); assert.equal(S.mods.torqueMult, 0.72); S.s.durability = S.s.durabilityMax; S.quiet = 0; assert.ok(S.spikes()); run(0.1); assert.ok(Math.abs(S.mods.maxSpeedMult - 0.58) < 1e-6); run(10.5); assert.equal(S.mods.maxSpeedMult, 1);
  assert.equal(S.stalls, D.STALLS); S.stalls = false; let dead = 0; const deaf = g.events.on('stall', () => dead++); for (let k = 0; k < 40; k++) { S.quiet = 0; S.s.fuel = 70; S.s.reliability = 40; run(8, { throttle: 1 }); assert.ok(!S.s.stalled); } assert.equal(dead, 0); deaf(); S.stalls = true;
  S.s.reliability = 40; let stalls = 0, misses = 0; const off = [g.events.on('stall', () => stalls++), g.events.on('misfire', () => misses++)]; for (let k = 0; k < 40; k++) { S.quiet = 0; S.s.fuel = 70; S.s.reliability = 40; run(8, { throttle: 1 }); if (S.s.stalled) { assert.equal(S.mods.engineEnabled, false); let n = 0; while (S.s.stalled && n < 9) { c.press.crank = true; S.update(DT, c, p, 0, true, 1, () => {}, () => 0); c.press.crank = false; c.throttle = 0; run(0.2); n++; } assert.equal(n, 4); } } assert.ok(stalls > 3 && misses > 3, `${stalls} ${misses}`); off.forEach((f) => f());
  S.s.nitro = 0; S.nearMiss(); assert.ok(Math.abs(S.s.nitro - S.s.nitroMax * 0.22) < 1e-6);
  S.s.fuel = 1; run(0.1); assert.ok(S.s.canRescue && S.s.canTow); c.press.refuel = true; run(DT); c.press.refuel = false; run(2.3); assert.ok(S.s.refuel > 0.8 && S.s.fuel < 2); run(0.4); assert.ok(S.s.fuel > 20);
  S.s.fuel = 0; run(0.1); assert.equal(S.mods.engineEnabled, false); assert.equal(S.hurt(1e9), true);
});

test('raid rules: fare, refusal, robbery, streak, late job, stash, extraction, loss', () => {
  const { g, p, own, heard } = setup(mock, { car: 'bmw' }); g.garage.profile.turf.stash = 1; start(g); alone(g); const R = g.raid, s = R.s;
  for (const q of g.city.pois) if (q.kind === 'garage') assert.ok(Math.hypot(q.x - R.spawn.x, q.z - R.spawn.z) > 300); assert.equal(s.jobs.filter((j) => j.legal).length, 3); assert.equal(s.jobs.filter((j) => !j.legal).length, 3);
  const home = g.city.pois.find((q) => q.kind === 'garage'); go(g, p, home); stay(g, p, 2); assert.equal(g.view.phase, 'raid', 'no way out right after the start');
  const f = s.jobs.find((j) => j.legal); g.police.heat = 1; go(g, p, f.pickup); stay(g, p, 1.5); assert.equal(s.active, null); g.police.heat = 0; stay(g, p, 1.5); assert.equal(s.active, f); assert.ok(heard.pickup[0].legal); assert.equal(g.police.heat, 0); go(g, p, f.dropoff); stay(g, p, 1); assert.equal(s.active, null); assert.equal(s.earned, f.pay + f.tip); assert.equal(s.mult, 1.25);
  const h = s.jobs.find((j) => !j.legal); h.tier = 1; h.heat = 2.1; go(g, p, h.pickup); stay(g, p, 2.2); assert.equal(s.active, h); assert.ok(g.police.heat >= 2.1 && g.view.raid.pursuit === 'CHASE'); go(g, p, h.dropoff); const had = s.earned; stay(g, p, 1); assert.equal(s.earned - had, Math.round(h.pay * 1.25)); assert.equal(s.mult, 1.5);
  g.police.heat = 0; const k = s.jobs.find((j) => !j.legal); go(g, p, k.pickup); stay(g, p, 2.6); assert.equal(s.active, k); go(g, p, R.spawn); g.police.cooldown = 0; stay(g, p, k.timeMax + 1); assert.equal(s.active, null, 'too late'); assert.equal(s.mult, 1.5); assert.equal(s.jobs.filter((j) => !j.legal && j.state === 'waiting').length, 3);
  s.trunk.length = 0; R.give({ uid: 900, kind: 'relic', id: 'diamond', name: 'd', value: 12000 }); R.give({ uid: 901, kind: 'part', id: 'ecu', name: 'e', value: 1 }); assert.ok(g.cmd({ t: 'stash', uid: 901 }).ok); assert.equal(g.cmd({ t: 'stash', uid: 900 }).why, '暗格满了');
  g.police.heat = 2; go(g, p, home); stay(g, p, 0.5); assert.equal(g.view.phase, 'raid'); g.police.heat = 0; g.police.state = 'CLEAR'; const cash = g.garage.profile.cash, e = s.earned; stay(g, p, 2); assert.equal(g.view.phase, 'result'); assert.equal(g.view.result.outcome, 'extracted'); assert.equal(g.garage.profile.cash, cash + e + 12000); assert.equal(g.garage.profile.museum.diamond, 1); assert.equal(g.garage.profile.stashParts.ecu, 1); assert.ok(g.cmd({ t: 'continue' }).ok); assert.equal(own.raids, 1);
  // caught: car and trunk gone, the compartment kept
  start(g); alone(g); g.raid.give({ uid: 1, kind: 'relic', id: 'gold', name: 'g', value: 4500 }); g.raid.give({ uid: 2, kind: 'relic', id: 'watch', name: 'w', value: 2200 }); g.cmd({ t: 'stash', uid: 1 }); g.raid.s.earned = 500; const c2 = g.garage.profile.cash; g.police.bust = 1; g.police.heat = 2; g.police.pursuit = () => {}; stay(g, p, 0.1); assert.equal(g.view.result.outcome, 'busted'); assert.equal(g.garage.profile.cash, c2 + 4500); assert.equal(g.view.result.lostCar, own.name); assert.equal(g.garage.car(own.uid), undefined); assert.ok(g.garage.selected.loaner);
  g.cmd({ t: 'continue' }); start(g); g.surv.hurt(1e9); stay(g, p, 0.1); assert.equal(g.view.result.outcome, 'wrecked'); assert.equal(g.view.result.lostCar, null); g.cmd({ t: 'continue' }); assert.ok(g.garage.selected.durability === 150);
});

test('places: paint shop, fuel, tower, impound swap, hijack, tow, broke rescue, hiding', () => {
  const { g, p, own, heard } = setup(mock, { car: 's4' }), poi = (k) => g.city.pois.find((q) => q.kind === k); start(g); alone(g); const R = g.raid, P = g.garage.profile;
  g.police.heat = 2; g.police.state = 'COOLDOWN'; g.surv.s.puncture = 8; const cash = P.cash, paint = p.paint; go(g, p, poi('paint')); stay(g, p, 0.2); assert.equal(P.cash, cash - 300); assert.notEqual(p.paint, paint); assert.equal(g.police.heat, 0); assert.equal(g.surv.s.puncture, 0);
  g.surv.s.fuel = 10; go(g, p, poi('fuel')); stay(g, p, 6); assert.ok(g.surv.s.fuel > 99); assert.ok(P.cash < cash - 400);
  const b = R.s.breakers[0]; delete g.police.desired; g.police.heat = 3; for (let i = 0; i < 40 && g.police.cops.length < 2; i++) { g.police.spawnT = 0; g.police.spawn(false); } for (const c of g.police.cops) c.car.place(b.poi.x + 30, b.poi.z + 20 * g.police.cops.indexOf(c), 0); go(g, p, { x: b.poi.x, z: b.poi.z, heading: 0 }); p.vel.z = -20; stay(g, p, 2.5, { throttle: 1 }); assert.equal(heard.breaker.length, 1); assert.ok(b.fallen === 1); assert.ok(g.police.cops.filter((c) => c.car.stun > 0 || c.car.wrecked).length >= 2); alone(g); g.police.heat = 0;
  const im = R.s.impound; assert.ok(im); go(g, p, im.poi); p.pos.x += 8; g.px = p.pos.x; stay(g, p, 0.1); assert.ok(im.near); const c0 = P.cash; own.durability = 100; g.surv.s.durability = 77; stay(g, p, 0.1, {}, { impound: true }); assert.ok(im.taken); assert.equal(P.cash, c0 - 1000); assert.equal(p.model, im.model); assert.equal(p.livery, im.livery); assert.ok(g.police.heat >= 4.5); assert.equal(own.durability, 77);
  g.police.heat = 0; go(g, p, poi('garage')); stay(g, p, 2.5); assert.equal(g.view.result.outcome, 'extracted'); assert.ok(P.cars.some((c) => c.legendary && c.model === im.model)); assert.ok(P.cars.includes(own)); assert.ok(g.view.result.newCar); g.cmd({ t: 'continue' });
  // a stolen legend that is caught costs nothing but the fee
  P.selected = own.uid; own.durability = 200; own.fuel = 100; start(g); alone(g); const im2 = g.raid.s.impound; assert.ok(im2 && im2.model !== im.model); go(g, p, im2.poi); stay(g, p, 0.2, {}, { impound: true }); if (!im2.taken) stay(g, p, 0.2, {}, { impound: true }); assert.ok(im2.taken); g.cmd({ t: 'abandon' }); assert.equal(g.view.result.outcome, 'busted'); assert.ok(P.cars.includes(own)); g.cmd({ t: 'continue' });
  // ram a rival that carries
  P.selected = own.uid; start(g); const r = g.rivals.list[0], j = g.raid.s.jobs.find((q) => !q.legal); g.traffic.civs = []; g.police.cops.length = 0; g.police.desired = () => 0; g.world.bodies.length = 1; g.world.bodies.push(r.car); g.rivals.list = [r]; r.job = j; g.raid.rivalTook(r, j); r.rest = 0; const sp = g.raid.spawn, fx = Math.sin(sp.heading), fz = -Math.cos(sp.heading); go(g, p, sp); r.car.place(p.pos.x + fx * 8, p.pos.z + fz * 8, p.heading + 1.2); p.vel.x = fx * 18; p.vel.z = fz * 18; stay(g, p, 0.5, { throttle: 1 }); assert.equal(g.raid.s.active, j); assert.ok(r.car.stun > 2); assert.equal(g.raid.s.earned, 1500); assert.equal(heard.steal.length, 1);
  g.cmd({ t: 'abandon' }); g.cmd({ t: 'continue' });
  // no money, no fuel, no garage near: still not the end
  P.selected = 'loaner'; P.cash = 0; start(g); alone(g); g.surv.s.fuel = 0; g.surv.update(DT, controls(), p, 0, true, 1, () => {}, () => 0); assert.equal(g.mods().engineEnabled, false); stay(g, p, 3, {}, { refuel: true }); assert.ok(g.surv.s.fuel >= 17.9); assert.equal(P.cash, 0); assert.ok(g.mods().engineEnabled); g.surv.s.fuel = 2; stay(g, p, 0.1); g.raid.s.earned = 400; stay(g, p, 0.1, {}, { tow: true }); assert.equal(g.view.result.outcome, 'towed'); assert.equal(P.cash, 250); g.cmd({ t: 'continue' });
  // the blue zone with the engine off cools four times as fast
  const cool = (hide) => { start(g); alone(g); g.police.heat = 2; g.police.state = 'COOLDOWN'; g.police.lost = 9; if (hide) go(g, p, poi('hide')); g.surv.engineOff = hide; stay(g, p, 1); const v = g.police.cooldown; g.cmd({ t: 'abandon' }); g.cmd({ t: 'continue' }); return v; }; const x = cool(true) / cool(false); assert.ok(x > 3.8 && x < 4.2, `x${x}`);
});

test('loot: darker tiers and richer jobs drop more, relics are written into the museum', () => {
  const count = (tier) => { const { g } = setup(mock, { lv: 3 }); start(g, tier); let n = 0, d = 0; for (let i = 0; i < 4000; i++) { g.raid.s.streak = 0; g.raid.roll({ legal: false, tier: 1, dropoff: { x: -900 } }); } for (const it of g.raid.s.trunk) { n++; if (it.id === 'diamond') d++; } return [n / 4000, d]; }; const a = count('day'), b = count('midnight'), c = count('redalert');
  assert.ok(Math.abs(b[0] / a[0] - 2) < 0.35 && Math.abs(c[0] / a[0] - 3) < 0.45, `${a[0]} ${b[0]} ${c[0]}`); assert.ok(c[1] > b[1] && b[1] > a[1]);
});

test('tiers: what the car is worth and what it costs to enter', () => {
  const { g } = setup(mock, { car: 'altima' }); assert.equal(g.cmd({ t: 'start', tier: 'midnight' }).ok, false); const w = g.garage.add('wrx'); g.garage.profile.selected = w.uid; g.garage.profile.cash = 5000; assert.equal(g.cmd({ t: 'start', tier: 'redalert' }).ok, false); start(g, 'midnight'); assert.equal(g.garage.profile.cash, 4200); assert.equal(g.view.raid.heat, 1.5); assert.ok(g.view.raid.jobs.some((j) => !j.legal && j.tier >= 2)); assert.ok(g.view.raid.impound); g.cmd({ t: 'abandon' }); assert.equal(g.cmd({ t: 'start', tier: 'day' }).why, '先回车库');
});

for (const [name, city] of cities) {
  test(`${name}: A* finds good ways without opening the whole map`, () => {
    const net = new RoadNet(city.graph), R = new Router(net), p = new Path(net), rng = new Rng(5), a = newLoc(), b = newLoc(), q = city.bounds; let worst = 0, found = 0, spent = 0; const t0 = performance.now();
    for (let i = 0; i < 400; i++) { net.locate(rng.range(q.x0, q.x1), rng.range(q.z0, q.z1), a, 0, 0, 1); net.locate(rng.range(q.x0, q.x1), rng.range(q.z0, q.z1), b, 0, 0, 1); assert.ok(R.route(p, a, 0, 0, b, RACER)); for (let k = 1; k < p.n; k++) assert.equal(net.from(p.de[k]), net.to(p.de[k - 1]), 'a chain'); const crow = Math.abs(a.x - b.x) + Math.abs(a.z - b.z); if (crow > 300 && p.left() > 0) { found++; if (found % 4 === 0) { const t1 = performance.now(); worst = Math.max(worst, p.left() / shortest(city.graph, a, b)); spent += performance.now() - t1; } } }
    const ms = (performance.now() - t0 - spent) / 400; assert.ok(found > 200 && worst < 1.1, `x${worst} of the shortest way there is`); assert.ok(ms < 1.5, `${ms} ms`);   // against the streets, not the crow: round the hospital hill x3 is the only way void CIVIL;
  });

  test(`${name}: every star has its police, nobody pops up in sight`, () => {
    for (let star = 1; star <= 5; star++) {
      const { g, p } = setup(city, { seed: 40 + star, lv: 3 }), bot = new Bot(g, p, { greed: 99, hide: false }, 0.9); start(g, star > 3 ? 'redalert' : 'day'); const seen = new Set(), known = new Map(); let blocks = 0, inSight = 0, chased = 0, rhino = 0, alone = 0, longest = 0, run = 0; g.events.on('roadblock', () => blocks++);
      for (let t = 0; t < 60; t += DT) {
        g.police.heat = Math.max(0.01, star - 0.02); if (g.view.phase !== 'raid') break; g.surv.s.durability = g.surv.s.durabilityMax; g.police.bust = 0; p.step(DT, bot.step(DT), g.mods()); g.update(DT, bot.c); if (g.police.state === 'CHASE') chased += DT; if (star > 2 && g.police.state !== 'CHASE') g.police.addHeat(0);
        for (const c of g.police.cops) { const was = known.get(c.car), jump = !was || Math.hypot(was.x - c.car.pos.x, was.z - c.car.pos.z) > 12; if (jump && t > 1 && wouldBeSeen(g.world, c.car.pos.x, c.car.pos.z) && Math.hypot(c.car.pos.x - p.pos.x, c.car.pos.z - p.pos.z) < 250) inSight++; known.set(c.car, { ...c.car.pos }); if (c.mode !== 'block') seen.add(c.kind); if (c.kind === 'suv') rhino++; }
        if (t > 15) { run = g.police.cops.length ? 0 : run + DT; if (run) alone += DT; longest = Math.max(longest, run); }
      }
      if (process.env.ALONE) console.log(name, star, 'alone', alone.toFixed(1), 'longest', longest.toFixed(1));
      assert.equal(inSight, 0, `${star} stars: ${inSight} appeared in sight`); assert.ok(alone < 9, `${star} stars: ${alone.toFixed(1)} of 45 s without police`);      // over the whole raid: at any one moment a pair may just have been lost and the next not yet be on its way
      if (star >= 2) assert.ok(seen.has('interceptor') || star === 2, `interceptors at ${star}`); if (star >= 3) assert.ok(blocks > 0, `roadblock at ${star}`); if (star < 4) assert.equal(rhino, 0); if (star === 5) assert.ok(rhino > 0, 'rhinos');
    }
  });

  test(`${name}: the bot earns, escapes, is caught, wrecks`, () => {
    const all = []; for (let i = 0; i < 14 && !(all.some((s) => s.outcome === 'extracted' && s.heists) && all.some((s) => s.fares && s.outcome === 'extracted') && all.some((s) => s.chases.length && s.outcome === 'extracted')); i++) { const { g, p } = setup(city, { seed: 70 + i, car: 'mazda3', lv: 1 }); all.push(playRaid(g, p, new Bot(g, p, { greed: 2, heists: i % 3 !== 0, maxTier: 1 }, 0.8), 'day', 900, DT)); }
    assert.ok(all.some((s) => s.fares && s.outcome === 'extracted'), 'a fare'); assert.ok(all.some((s) => s.heists && s.outcome === 'extracted'), 'a robbery'); for (const s of all) assert.deepEqual(s.bad, []);
    const ends = [5, 6, 7, 8, 9].map((seed) => { const b = setup(city, { seed, car: 'altima' }); return playRaid(b.g, b.p, new Bot(b.g, b.p, { surrender: true, fares: false }), 'day', 600).outcome; }); assert.ok(ends.filter((e) => e === 'busted').length >= 3, `giving himself up: ${ends}`);   // one in six or so never meets the police within ten minutes, on the small map as well
    const heads = [6, 5, 8, 9, 10, 11], last = heads.map(() => ''); assert.ok(heads.some((seed, i) => { const w = setup(city, { seed, car: 'altima' }); return (last[i] = playRaid(w.g, w.p, new Bot(w.g, w.p, { reckless: true }), 'day', 900).outcome) === 'wrecked'; }), `never wrecked: ${last}`);   // on a dry street the police are often quicker than the wall
  });

  test(`${name}: a legend can be stolen and brought home`, () => {
    let ok = false; for (let i = 0; i < 14 && !ok; i++) { const { g, p } = setup(city, { seed: 200 + i, car: 'mazda3', lv: 2 }), s = playRaid(g, p, new Bot(g, p, { steal: true, greed: 0 }, 0.92), 'day', 900); ok = s.outcome === 'extracted' && g.garage.profile.cars.some((c) => c.legendary); } assert.ok(ok);
  });

  test(`${name}: pink slips`, () => {
    for (const b of D.BOSSES.slice(0, D.LADDER)) { // (the others drive the same ones) every course: aligned grid, a boss who finishes
      const { g, p } = setup(city, { seed: b.n, car: 'wrx' }); g.garage.profile.beaten = D.BOSSES.filter((o) => o.n > b.n).map((o) => o.livery); assert.ok(g.cmd({ t: 'race', boss: b.n }).ok); const boss = g.race.boss, d = Math.hypot(p.pos.x - boss.pos.x, p.pos.z - boss.pos.z), fx = Math.sin(p.heading), fz = -Math.cos(p.heading); assert.ok(d > 2.5 && d < 7, `grid ${d}`); assert.ok(Math.abs((boss.pos.x - p.pos.x) * fx + (boss.pos.z - p.pos.z) * fz) < 0.1 && Math.abs(boss.heading - p.heading) < 1e-6); assert.ok(!city.blocked(p.pos.x, p.pos.z, 1) && courseOf(g.world, b).length >= 3);
      const n = []; g.events.on('countdown', (e) => n.push(e.n)); const x0 = p.pos.x, z0 = p.pos.z; stay(g, p, 2.9, { throttle: 1 }); assert.ok(Math.hypot(p.pos.x - x0, p.pos.z - z0) < 0.1, 'held on the line'); stay(g, p, 0.3); assert.deepEqual(n, [3, 2, 1, 0]); let t = 0; while (g.view.phase === 'race' && t < 600) { stay(g, p, 1); t++; g.police.bust = 0; } assert.equal(g.view.result?.outcome, 'race-lost', `boss ${b.n} after ${t} s at ${g.race?.bossNext}/${g.race?.checkpoints.length}`); assert.ok(g.view.result.lostCar); assert.ok(!g.garage.profile.cars.some((c) => c.model === 'wrx'));
    }
    for (const b of D.BOSSES.slice(0, D.LADDER)) { // the way shown ahead: through the next checkpoint, to the one after it, with the turn the course makes there
      const { g } = setup(city, { seed: b.n, car: 'wrx' }); g.garage.profile.beaten = D.BOSSES.filter((o) => o.n > b.n).map((o) => o.livery); g.cmd({ t: 'race', boss: b.n }); const R = g.race, G = g.view.race.guide, C = R.checkpoints; assert.ok(G.n > 5, 'shown on the grid');
      for (let i = 1; i < C.length; i++) {
        const a = C[i - 1], c = C[i], e = C[i + 1], h = Math.atan2(c.x - a.x, -(c.z - a.z)), rev = G.rev; R.show({ pos: a, heading: h, speed: 20 }, i); assert.ok(G.rev > rev, 'renewed');
        assert.ok(Math.hypot(G.pts[G.at * 2] - c.x, G.pts[G.at * 2 + 1] - c.z) < 14, `#${b.n} way misses checkpoint ${i}`);
        if (!e) { assert.equal(G.leg, 0); continue; }
        assert.ok(G.leg > 0 && Math.hypot(G.pts[G.n * 2 - 2] - e.x, G.pts[G.n * 2 - 1] - e.z) < 40, `#${b.n} way ends short of checkpoint ${i + 1}`);
        if (process.env.SHOW) console.log(`#${b.n} checkpoint ${i + 1}: turn ${((G.turn * 180) / Math.PI).toFixed(0)}, then ${G.leg} m`);
      }
    }
    let won = false; for (let i = 0; i < 6 && !won; i++) { const { g, p } = setup(city, { seed: 30 + i, car: 'wrx', lv: 3 }), bot = new Bot(g, p, {}, 0.95); assert.ok(g.cmd({ t: 'race', boss: 6 }).ok); assert.equal(g.cmd({ t: 'start', tier: 'day' }).ok, false); for (let t = 0; t < 400 && g.view.phase === 'race'; t += DT) { p.step(DT, bot.step(DT), g.mods()); g.update(DT, bot.c); } won = g.view.result.outcome === 'race-won'; if (won) { assert.deepEqual(g.garage.profile.beaten, ['boss5']); assert.ok(g.garage.profile.cars.some((c) => c.livery === 'boss5')); } } assert.ok(won, 'the bot wins once');
    const { g } = setup(city, { car: null }); assert.equal(g.cmd({ t: 'race', boss: 6 }).ok, false); g.garage.profile.selected = g.garage.add('wrx').uid; assert.equal(g.cmd({ t: 'race', boss: 2 }).ok, false);
  });

  test(`${name}: the same seed gives the same raid; a reload keeps the profile`, () => {
    const run = () => { const { g, p, store } = setup(city, { seed: 77, car: 'bmw' }), s = playRaid(g, p, new Bot(g, p), 'day', 100); return [g, store, JSON.stringify([s.outcome, s.time, s.cash, p.pos, g.garage.profile])]; }; const [g, store, a] = run(), [, , b] = run(); assert.equal(a, b); const g2 = new Game(city, new FakePlayer(city), store, 5); assert.deepEqual(g2.garage.profile, g.garage.profile);
  });

  const N = +(process.env.RAIDS ?? 12), FROM = +(process.env.FROM ?? 0);
  test(`${name}: ${N} raids without a fault`, () => {
    const out = {}; let cop = 0, stuck = 0, ms = 0, steps = 0; for (let i = FROM; i < FROM + N; i++) { const tier = ['day', 'midnight', 'redalert'][i % 3], { g, p } = setup(city, { seed: 5000 + i, car: ['altima', 'mazda3', 'wrx'][i % 3], lv: i % 3 === 2 ? 3 : 1 }), bot = new Bot(g, p, { steal: i % 7 === 0, pit: i % 5 === 0, greed: 1 + (i % 4) }, 0.6 + (i % 5) * 0.08); let far = '', n = 0; const s = playRaid(g, p, bot, tier, 900, i % 4 === 3 ? 1 / 30 : DT, () => { if (n++ % 6000 === 0) far += ` ${p.pos.x.toFixed(0)},${p.pos.z.toFixed(0)} ${bot.mode}`; }); if (s.outcome === 'timeout') console.log(`    raid ${i} never ended: ${far}`); assert.deepEqual(s.bad, [], `raid ${i}`); assert.ok(!s.outcome.startsWith('refused'), s.outcome); assert.equal(g.view.phase, 'garage'); assert.ok(g.garage.profile.cars.length >= 1); out[s.outcome] = (out[s.outcome] ?? 0) + 1; cop += s.copSeconds; stuck += s.stuckSeconds; ms += s.ms; steps += s.steps; }
    console.log(`  ${name}: ${JSON.stringify(out)}, police stuck ${((100 * stuck) / cop).toFixed(1)}% of the time, ${(ms / steps).toFixed(3)} ms per update`); assert.ok(stuck / cop < 0.05); assert.ok((out.timeout ?? 0) <= N * 0.05, 'soft locks'); assert.ok(ms / steps < 1.5);
  });
}
