// @ts-nocheck  (Node types are not installed)
// Many raids by the bot, and what came of them.
//   node --experimental-transform-types src/game/tools/balance.ts [mock|real] [raids per tier] [seed] [tier] [good|-] [phys: the real car instead of the stand-in]
import { Rng } from '../../core/math.ts';
import type { CarModel, TierId } from '../../core/types.ts';
import { Bot, MemoryStore, playRaid, type RaidStat } from '../bot.ts';
import { FakePlayer } from '../fakePlayer.ts';
import { Game } from '../game.ts';
import { Pilot } from './pilot.ts';
import { loadCity } from './loadCity.ts';

const [kind = 'mock', count = '20', seed0 = '1', only = '', good = '', phys = ''] = process.argv.slice(2), city = await loadCity(kind), n = +count;
const CARS: Record<TierId, [CarModel, number]> = { day: ['altima', 0], midnight: ['mazda3', 1], redalert: ['wrx', 3] };
const avg = (a: number[]) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0);
for (const tier of ['day', 'midnight', 'redalert'] as TierId[]) {
  if (only && only !== tier) continue; const harm = {}, all: RaidStat[] = [], rng = new Rng(+seed0);
  for (let i = 0; i < n; i++) {
    const p = phys ? new Pilot(city) : new FakePlayer(city), g = new Game(city, p, new MemoryStore(), +seed0 * 1000 + i), P = g.garage.profile, [m, lv] = CARS[tier]; P.cash = 1e5;
    const c = g.garage.add(m); for (const k of Object.keys(c.upgrades) as (keyof typeof c.upgrades)[]) c.upgrades[k] = Math.min(3, lv); c.durability = c.fuel = c.reliability = 1e4; g.garage.clampCar(c); P.selected = c.uid;
    const s = playRaid(g, p, new Bot(g, p, { greed: good === 'good' ? 1 : 2 + rng.int(3), maxTier: tier === 'day' ? 2 : 3 }, good === 'good' ? 0.92 : rng.range(0.62, 0.82)), tier); all.push(s); for (const k in g.harm) harm[k] = (harm[k] ?? 0) + g.harm[k] / n; if (s.bad.length || s.outcome.startsWith('ref') || s.outcome === 'timeout') console.log(' ', tier, i, s.outcome, s.bad.join('; '));
  }
  const share = (o: string) => ((all.filter((s) => s.outcome === o).length / n) * 100).toFixed(0) + '%', ch = all.flatMap((s) => s.chases);
  console.log(`${tier.padEnd(9)} extracted ${share('extracted')} busted ${share('busted')} wrecked ${share('wrecked')} timeout ${share('timeout')} | ${(avg(all.map((s) => s.time)) / 60).toFixed(1)} min, $${avg(all.map((s) => s.cash)).toFixed(0)} per raid, ${avg(all.map((s) => s.heists)).toFixed(1)} heists ${avg(all.map((s) => s.fares)).toFixed(1)} fares | chases ${ch.length}, ${avg(ch).toFixed(0)} s mean, ${Math.max(0, ...ch).toFixed(0)} max, heat max ${avg(all.map((s) => s.maxHeat)).toFixed(1)} | spikes ${avg(all.map((s) => s.spikes)).toFixed(2)} near ${avg(all.map((s) => s.near)).toFixed(1)} | cops stuck ${((all.reduce((a, s) => a + s.stuckSeconds, 0) / Math.max(1, all.reduce((a, s) => a + s.copSeconds, 0))) * 100).toFixed(1)}% of time | ${(all.reduce((a, s) => a + s.ms, 0) / all.reduce((a, s) => a + s.steps, 0)).toFixed(3)} ms, up to ${Math.max(...all.map((s) => s.peakCars))} cars\n          damage per raid: ${Object.entries(harm).map(([k, v]) => k + ' ' + v.toFixed(0)).join(', ')}`);
}
