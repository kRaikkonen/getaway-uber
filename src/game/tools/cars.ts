// @ts-nocheck  (Node types are not installed)
// The free cars, as most people drive them, with the real car's physics:
//   node --experimental-transform-types src/game/tools/cars.ts real 12 [bot skill] [tier]
import { Bot, MemoryStore, playRaid } from '../bot.ts';
import { Game } from '../game.ts';
import { Pilot } from './pilot.ts';
import { loadCity } from './loadCity.ts';

const [kind = 'real', n = '10', skill = '0.8', only = ''] = process.argv.slice(2), city = await loadCity(kind);
const avg = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0);
for (const tier of ['day', 'midnight', 'redalert']) for (const car of ['loaner', 'try-wrx']) {
  if (only && only !== tier) continue;
  const all = []; let near = 0, seen = 0, hits = 0, speed = 0, heat = 0;
  for (let i = 0; i < +n; i++) {
    const p = new Pilot(city), g = new Game(city, p, new MemoryStore(), 1000 + i); g.trial(true); g.garage.profile.selected = car; g.barred = () => null;
    const each = () => { if (g.police.heat > 0) { heat++; if (g.police.nearest < 25) near++; if (g.police.seen) seen++; speed += p.speed; } };
    all.push(playRaid(g, p, new Bot(g, p, { greed: 3, maxTier: tier === 'day' ? 2 : 3 }, +skill), tier, 600, 1 / 60, each)); hits += g.police.hits;
  }
  const share = (o) => Math.round((all.filter((s) => s.outcome === o).length / n) * 100) + '%', pc = (a) => ((100 * a) / Math.max(1, heat)).toFixed(0) + '%';
  console.log(`${tier.padEnd(9)}${car.padEnd(8)} out ${share('extracted')} busted ${share('busted')} wrecked ${share('wrecked')} | ${(avg(all.map((s) => s.time)) / 60).toFixed(1)} min $${avg(all.map((s) => s.cash)).toFixed(0)} ${avg(all.map((s) => s.heists)).toFixed(1)} heists | wanted: ${((speed / heat) * 3.6).toFixed(0)} km/h, seen ${pc(seen)}, a unit within 25 m ${pc(near)}, hits ${(hits / n).toFixed(1)} a run, chase ${avg(all.flatMap((s) => s.chases)).toFixed(0)} s`);
}
