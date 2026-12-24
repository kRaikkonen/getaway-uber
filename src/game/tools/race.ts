// @ts-nocheck  (Node types are not installed)
// The bosses alone on their courses, and against the bot: node --experimental-transform-types src/game/tools/race.ts real
import { Bot, MemoryStore, controls } from '../bot.ts';
import { BOSSES, LADDER } from '../data.ts';
import { FakePlayer } from '../fakePlayer.ts';
import { Game } from '../game.ts';
import { loadCity } from './loadCity.ts';

const [kind = 'real', trace = ''] = process.argv.slice(2), city = await loadCity(kind), DT = 1 / 60, CAR = { 6: ['altima', 2], 5: ['bmw', 2], 4: ['mazda3', 2], 3: ['s3', 3], 2: ['wrx', 3], 1: ['wrx', 3] };
for (const b of BOSSES.slice(0, LADDER)) for (const skill of [0, 0.75, 0.95]) {
  const p = new FakePlayer(city), g = new Game(city, p, new MemoryStore(), b.n), P = g.garage.profile, [m, lv] = CAR[b.n], c = g.garage.add(m); for (const k of Object.keys(c.upgrades)) c.upgrades[k] = lv; c.durability = c.fuel = c.reliability = 1e4; g.garage.clampCar(c); P.selected = c.uid; P.beaten = BOSSES.filter((o) => o.n > b.n).map((o) => o.livery);
  const r = g.cmd({ t: 'race', boss: b.n }), bot = new Bot(g, p, {}, skill), idle = controls(); if (!r.ok) { console.log(r.why); continue; } let t = 0, gap = 0, n = 0;
  let len = 0; const cp = [g.race.grid, ...g.race.checkpoints]; for (let i = 1; i < cp.length; i++) len += Math.abs(cp[i].x - cp[i - 1].x) + Math.abs(cp[i].z - cp[i - 1].z);
  for (; t < 400 && g.view.phase === 'race'; t += DT) { const q = skill ? bot.step(DT) : idle; p.step(DT, q, g.mods()); g.update(DT, q); if (!skill) g.police.bust = 0; if (trace && skill === 0 && n % 120 === 0) { const x = g.race.boss, D = g.race.drv; console.log(`  ${t.toFixed(0)} ${x.pos.x.toFixed(0)},${x.pos.z.toFixed(0)} ${(x.u * 3.6).toFixed(0)}km/h cp ${g.race.bossNext} left ${D.path.left().toFixed(0)} stuck ${D.stuckFor.toFixed(1)}`); } n++; if (skill && g.race) gap = g.race.progress(p.pos.x, p.pos.z, g.view.race.next) - g.race.progress(g.race.boss.pos.x, g.race.boss.pos.z, g.race.bossNext); }
  console.log(`#${b.n} ${b.name}, player ${skill ? 'skill ' + skill : 'parked'}: ${g.view.result?.outcome ?? 'unfinished'} after ${t.toFixed(0)} s, about ${len.toFixed(0)} m, ${((len / t) * 3.6).toFixed(0)} km/h mean; at the end ${g.view.race?.next}/${g.view.race?.checkpoints.length} against ${g.race?.bossNext}`);
}
