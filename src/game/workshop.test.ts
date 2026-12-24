// @ts-nocheck  (Node types are not installed)
//   node --test --experimental-transform-types src/game/workshop.test.ts        repairs at a gas station
import test from 'node:test'; import assert from 'node:assert/strict';
import { MemoryStore, controls } from './bot.ts';
import * as D from './data.ts';
import { FakePlayer } from './fakePlayer.ts';
import { Game } from './game.ts';
import { FLAT_TIME } from './survival.ts';
import { loadCity } from './tools/loadCity.ts';
import { BODY_TIME, ENGINE_TIME, TYRE_TIME } from './workshop.ts';

const DT = 1 / 60, city = await loadCity('mock');
/** A run on empty streets; the car stands at a pump with the tank full unless told otherwise. */
function at(kind = 'fuel', { car = 'wrx', cash = 1e5, earned = 0 } = {}) {
  const p = new FakePlayer(city), g = new Game(city, p, new MemoryStore(), 1), own = g.garage.add(car), alerts = [];
  own.durability = own.fuel = own.reliability = 1e4; g.garage.clampCar(own); g.garage.profile.selected = own.uid; g.garage.profile.cash = cash;
  g.cmd({ t: 'setting', key: 'weather', value: 'clear' }); g.events.on('alert', (e) => alerts.push(e.text)); assert.ok(g.cmd({ t: 'start', tier: 'day' }).ok);
  g.world.bodies.length = 1; g.traffic.civs = []; g.rivals.list = []; g.police.cops.length = 0; g.police.desired = () => 0; g.raid.s.earned = earned;
  const q = g.city.pois.find((o) => o.kind === kind), S = g.surv.s, money = () => g.raid.s.earned + g.garage.profile.cash;
  const go = (x, z) => { p.place(x, z, q.heading ?? 0); g.px = p.pos.x; g.pz = p.pos.z; };
  const run = (s) => { const c = controls(); for (let t = 0; t < s - 1e-9 && g.view.phase === 'raid'; t += DT) { p.step(DT, c, g.mods()); g.update(DT, c); } };
  /** Rolls at v without leaving the pump. */
  const roll = (v, s) => { for (let t = 0; t < s - 1e-9; t += DT) { p.pos.x = q.x; p.pos.z = q.z; g.px = p.pos.x; g.pz = p.pos.z; p.vel.x = v; p.vel.z = 0; g.raid.update(DT, controls()); } p.vel.x = 0; };
  go(q.x, q.z); return { p, g, own, S, q, alerts, money, go, run, roll, P: g.garage.profile, view: () => g.raid?.s.repair ?? null };
}
const hurt = (S, body, engine = 0, flat = 0) => { S.durability = S.durabilityMax * body; S.reliability -= engine; S.puncture = flat; };

test('price: a fifth above the garage, the bodyshop counts, the stated price is the price paid', () => {
  const { own, S, P, view, run, money } = at(), max = S.durabilityMax, rel = S.reliability;
  const garage = () => { const c = { ...own, durability: max * 0.5, reliability: rel - 20 }; return D.repairCost(P, c) + D.serviceCost(P, c); };
  const before = money(); hurt(S, 0.5, 20); run(DT); const quote = view().cost; assert.ok(Math.abs(quote / garage() - 1.2) < 0.01, `${quote} against ${garage()} in the garage`);
  run(12); assert.equal(view(), null); assert.equal(before - money(), quote);
  const repair = D.repairCost(P, { ...own, durability: max * 0.5 }); P.turf.bodyshop = 4; assert.ok(D.repairCost(P, { ...own, durability: max * 0.5 }) < repair * 0.53);
  hurt(S, 0.5, 20); run(DT); assert.ok(view().cost < quote * 0.8); assert.ok(Math.abs(view().cost / garage() - 1.2) < 0.01);
  // a fresh flat: its own price, less for one that is nearly over
  const f = at(); hurt(f.S, 1, 0, FLAT_TIME); f.run(DT); assert.ok(Math.abs(f.view().cost - D.TYRE_COST) <= 1); const h = at(); hurt(h.S, 1, 0, 3); h.run(DT); assert.ok(h.view().cost < 14);
});

test('full repair: body, engine, tyre, steering pull, lost power, a stalled engine, the car as it is drawn and as it goes home', () => {
  const { p, g, own, S, alerts, run, view, money } = at(), rel = S.reliability; hurt(S, 0.2, 30, FLAT_TIME); S.stalled = true; run(DT);
  const m = g.mods(); assert.ok(m.torqueMult < 0.8 && m.steerBias !== 0 && m.maxSpeedMult < 0.7 && m.gripMult < 0.8 && m.brakeMult < 1 && !m.engineEnabled);
  assert.ok(p.damage > 0.78 && p.punctured); assert.equal(view().state, 'work'); assert.equal(view().part, 'tyre');
  const seconds = TYRE_TIME + 0.8 * BODY_TIME + 0.3 * ENGINE_TIME, parts = new Set(); let last = 0, t = 0;
  while (view() && t < 30) {
    run(DT); t += DT; const v = view(); if (!v) break;
    parts.add(v.part); assert.ok(v.progress >= last && v.progress <= 1); last = v.progress; assert.ok(/^修(轮胎|车身|发动机) \d+% · 共 \$/.test(g.view.raid.objective), g.view.raid.objective);
  }
  assert.ok(Math.abs(t - seconds) < 0.3, `${t.toFixed(2)} s, expected ${seconds}`); assert.deepEqual([...parts], ['tyre', 'body', 'engine']); assert.ok(last > 0.97); run(DT);
  assert.deepEqual([S.durability, S.reliability, S.puncture, S.stalled, S.misfire], [S.durabilityMax, rel, 0, false, 0]); assert.equal(p.damage, 0); assert.equal(p.punctured, false);
  assert.deepEqual([m.torqueMult, m.maxSpeedMult, m.gripMult, m.brakeMult, m.steerBias, m.engineEnabled], [1, 1, 1, 1, 0, true]);
  assert.ok(alerts.some((a) => a.startsWith('车修好了，花了 $'))); assert.ok(!/^修/.test(g.view.raid.objective));
  const cash = money(); run(3); assert.equal(money(), cash, 'a whole car costs nothing'); g.raid.wear(own); assert.equal(own.durability, S.durabilityMax);
});

test('short of money: as far as it goes, never below zero, and what is missing is said once', () => {
  const { S, alerts, run, view, money, g } = at('fuel', { cash: 60, earned: 90 }); hurt(S, 0.3); const d0 = S.durability, rate = D.roadRates(g.garage.profile, g.garage.selected, FLAT_TIME).body;
  run(DT); assert.ok(alerts.some((a) => a.includes('能修多少修多少'))); run(9);
  assert.equal(money(), 0); assert.ok(Math.abs((S.durability - d0) * rate - 150) < 1.01, 'worth its 150 dollars'); assert.equal(view().state, 'broke'); assert.equal(view().paid, 150); assert.ok(view().progress > 0.1 && view().progress < 0.5);
  assert.ok(Math.abs(view().left - (S.durabilityMax - S.durability) * rate) <= 1); assert.equal(alerts.filter((a) => a.startsWith('钱花光了：修了 $150，还差 $')).length, 1); assert.ok(g.view.raid.objective.startsWith('钱不够，还差 $'));
  const n = at('fuel', { cash: 0 }); hurt(n.S, 0.3); n.S.fuel = 10; const b0 = n.S.durability; n.run(6);
  assert.equal(n.money(), 0); assert.equal(n.S.durability, b0); assert.equal(n.alerts.filter((a) => /^修车要 \$.*，钱不够$/.test(a)).length, 1); assert.ok(n.S.fuel > n.S.tank - 0.3, 'the pump still helps him out');
  // money that comes in later counts at the next stop
  n.go(n.q.x + 60, n.q.z); n.run(DT); n.g.raid.s.earned = 5000; n.go(n.q.x, n.q.z); n.run(9); assert.equal(n.S.durability, n.S.durabilityMax);
});

test('driving off interrupts: what was done stays and is paid, nothing more', () => {
  const { S, alerts, run, roll, go, q, view, money, g } = at(); hurt(S, 0.4); const d0 = S.durability, m0 = money(); run(2); const d1 = S.durability; assert.ok(d1 > d0 + S.durabilityMax * 0.2 && d1 < S.durabilityMax * 0.7);
  roll(4, 1); assert.equal(S.durability, d1, 'no work on a rolling car'); assert.equal(view().state, 'wait'); assert.equal(g.view.raid.objective, '停稳，接着修车');
  run(0.5); assert.ok(S.durability > d1 && view().state === 'work'); const d2 = S.durability;
  go(q.x + 60, q.z); run(DT); assert.equal(view(), null); const m1 = money(); run(3); assert.equal(S.durability, d2); assert.equal(money(), m1);
  const rate = D.roadRates(g.garage.profile, g.garage.selected, FLAT_TIME).body; assert.ok(Math.abs(m0 - m1 - (d2 - d0) * rate) <= 1); assert.equal(alerts.filter((a) => a === `没修完就开走了，已付 $${m0 - m1}`).length, 1);
});

test('rolling past a pump offers and charges nothing; small wear is left alone; the pump fills as before; elsewhere nothing', () => {
  const { S, roll, view, money, g } = at(); hurt(S, 0.6); const m = money(); roll(5, 1); assert.equal(view().state, 'offer'); assert.ok(g.view.raid.objective.startsWith('停稳就能修车，$'));
  assert.equal(money(), m); assert.equal(S.durability, S.durabilityMax * 0.6); roll(9.5, 0.1); assert.equal(view(), null, 'too fast for the pump too');
  const w = at(); w.S.reliability -= 2; w.run(1); assert.equal(w.view(), null); assert.equal(w.money(), 1e5);
  const both = at(); hurt(both.S, 0.6); both.S.fuel = 10; both.run(5); assert.ok(both.S.fuel > both.S.tank - 0.3); assert.equal(both.S.durability, both.S.durabilityMax);
  const away = at('hide'); hurt(away.S, 0.5); away.run(2); assert.equal(away.S.durability, away.S.durabilityMax * 0.5);
});

test('police: a wanted car is served, as at the pump, but an officer beside it arrests before a wreck is whole', () => {
  const free = at(); free.g.police.heat = 3; free.g.police.state = 'CHASE'; hurt(free.S, 0.6); free.S.fuel = 20; free.run(5);
  assert.equal(free.g.view.phase, 'raid'); assert.ok(free.g.police.heat > 0, 'the stars stay'); assert.equal(free.S.durability, free.S.durabilityMax); assert.ok(free.S.fuel > free.S.tank - 0.3);
  const c = at(), K = c.g.police; hurt(c.S, 0.1); delete K.desired; K.heat = 1; for (let i = 0; i < 60 && !K.cops.length; i++) { K.spawnT = 0; K.spawn(false); } K.desired = () => 1; assert.ok(K.cops.length); K.cops.length = 1; const cop = K.cops[0], ctl = controls(); let t = 0, mended = 0;
  while (c.g.view.phase === 'raid' && t < 20) { cop.car.place(c.p.pos.x + 5, c.p.pos.z, 0); cop.car.vel.x = cop.car.vel.z = 0; c.p.step(DT, ctl, c.g.mods()); c.g.update(DT, ctl); t += DT; if (c.view()?.state === 'work') mended += DT; }
  assert.equal(c.g.view.result?.outcome, 'busted'); assert.ok(t < 9 && mended > 3, `${t.toFixed(1)} s, mended for ${mended.toFixed(1)}`); assert.ok(c.S.durability < c.S.durabilityMax * 0.95);
});

test('a stolen legend is mended at its own price', () => {
  const { g, S, run, view } = at('fuel', { car: 'altima' }), cheap = D.roadRates(g.garage.profile, g.garage.selected, FLAT_TIME).body; g.raid.stolen = D.LEGENDS[0]; hurt(S, 0.5); run(DT); const v = view(); assert.ok(v.left / (S.durabilityMax - S.durability) > cheap * 1.5);
});

test('a paint shop mends the car as well: with the police after it the new colour first, once, then the repair; without them the repair alone', () => {
  const a = at('paint'), c0 = a.p.paint, before = a.money(); hurt(a.S, 0.5, 20, FLAT_TIME); a.run(DT); const quote = a.view().cost; assert.equal(a.view().state, 'work'); a.run(12);
  assert.equal(a.view(), null); assert.equal(a.S.durability, a.S.durabilityMax); assert.equal(a.S.puncture, 0); assert.ok(Math.abs(before - a.money() - quote) <= 5, 'a flat also runs out by itself'); assert.equal(a.p.paint, c0); assert.ok(a.S.fuel <= a.S.tank);
  const b = at('paint'), b0 = b.money(), c1 = b.p.paint; hurt(b.S, 0.5); b.g.police.heat = 2; b.g.police.state = 'COOLDOWN'; b.run(DT); assert.notEqual(b.p.paint, c1); const c2 = b.p.paint, paid = D.sprayCost(b.P); assert.ok(b0 - b.money() - paid <= 1);
  b.run(DT); const cost = b.view().cost; b.run(12); assert.equal(b.S.durability, b.S.durabilityMax); assert.equal(b.p.paint, c2); assert.equal(b0 - b.money(), paid + cost);
  const f = at('paint'); f.S.fuel = 10; hurt(f.S, 0.9); f.run(6); assert.ok(f.S.fuel <= 10, 'no petrol at a paint shop');
});
