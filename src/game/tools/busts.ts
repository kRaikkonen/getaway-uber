// @ts-nocheck  (Node types are not installed)
// How arrests begin: what happened in the seconds before the car stood still.
//   node --experimental-transform-types src/game/tools/busts.ts real day 12 [bot skill]
import { Bot, MemoryStore, playRaid } from '../bot.ts';
import { FakePlayer } from '../fakePlayer.ts';
import { Game } from '../game.ts';
import { loadCity } from './loadCity.ts';

const [kind, tier, n, skill = '0.72'] = process.argv.slice(2), city = await loadCity(kind), CARS = { day: ['altima', 0], midnight: ['mazda3', 1], redalert: ['wrx', 3] };
for (let i = 0; i < +n; i++) {
  const p = new FakePlayer(city), g = new Game(city, p, new MemoryStore(), 1000 + i), P = g.garage.profile, [m, lv] = CARS[tier]; P.cash = 1e5;
  const c = g.garage.add(m); for (const k of Object.keys(c.upgrades)) c.upgrades[k] = Math.min(3, lv); c.durability = c.fuel = c.reliability = 1e4; g.garage.clampCar(c); P.selected = c.uid;
  const bot = new Bot(g, p, {}, +skill), ev = []; let t = 0, why = '', was = 0; const note = (x) => ev.push([t, x]);
  const near = () => g.world.bodies.slice(1).filter((b) => Math.hypot(b.pos.x - p.pos.x, b.pos.z - p.pos.z) < 6).map((b) => b.role).join('+') || 'wall';
  g.events.on('crash', (e) => { if (e.player && e.force > 4) note('hit ' + e.force.toFixed(0) + ' ' + near()); }); g.events.on('stall', () => note('stall')); g.events.on('puncture', () => note('flat'));
  const st = playRaid(g, p, bot, tier, 600, 1 / 60, (T) => { t = T; const b = g.police.bust; if (b > 0 && was <= 0) why = bot.mode + ' after ' + (ev.filter((e) => T - e[0] < 5).map((e) => (e[0] - T).toFixed(1) + ' ' + e[1]).join(', ') || 'nothing'); was = b; });
  console.log(i, st.outcome, st.time.toFixed(0) + 's', st.outcome === 'busted' ? why : '', '$' + st.cash, st.heists, st.fares);
}
