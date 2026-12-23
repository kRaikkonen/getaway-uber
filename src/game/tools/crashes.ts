// @ts-nocheck  (Node types are not installed)
// What the bot runs into: node --experimental-transform-types src/game/tools/crashes.ts real midnight 12
import { Bot, MemoryStore, playRaid } from '../bot.ts';
import { FakePlayer } from '../fakePlayer.ts';
import { Game } from '../game.ts';
import { Pilot } from './pilot.ts';
import { loadCity } from './loadCity.ts';
const [kind, tier, n, phys] = process.argv.slice(2), city = await loadCity(kind), CARS = { day: ['altima', 0], midnight: ['mazda3', 1], redalert: ['wrx', 3] };
for (let i = 0; i < +n; i++) {
  const p = phys ? new Pilot(city) : new FakePlayer(city), g = new Game(city, p, new MemoryStore(), 1000 + i), P = g.garage.profile, [m, lv] = CARS[tier]; P.cash = 1e5; const c = g.garage.add(m); for (const k of Object.keys(c.upgrades)) c.upgrades[k] = Math.min(3, lv); c.durability = c.fuel = c.reliability = 1e4; g.garage.clampCar(c); P.selected = c.uid;
  const bot = new Bot(g, p, {}, 0.72), h = []; let last = 'none', lastT = -9;
  g.events.on('crash', (e) => { if (!e.player || e.force < 9) return; const o = g.world.bodies.slice(1).filter((b) => Math.hypot(b.pos.x - p.pos.x, b.pos.z - p.pos.z) < 6).map((b) => b.role + (b.speed * 3.6).toFixed(0)); const q = h[Math.max(0, h.length - 30)]; if (process.env.LONG) for (let k = 240; k > 0; k -= 15) console.log("      ", h[h.length - k]); console.log(i, `t${g.raid.s.time.toFixed(0)}`, `force ${e.force.toFixed(0)}`, o.join(',') || 'WALL', `mode ${bot.mode}`, `0.5s ago: ${q}`, `road ${g.world.net.locate(p.pos.x, p.pos.z, { }).dist.toFixed(1)}/${(g.world.net.width[g.world.net.locate(p.pos.x, p.pos.z, {}).edge] / 2).toFixed(1)}`, `surf ${p.surface} flat ${p.punctured}`); });
  playRaid(g, p, bot, tier, 400, 1 / 60, () => { const D = bot.drv; h.push(`${(p.speed * 3.6).toFixed(0)}km/h lim ${(D.limit * 3.6).toFixed(0)} blk ${(D.block * 3.6).toFixed(0)} a ${D.alpha.toFixed(2)} yaw ${p.yawRate.toFixed(1)} w ${p.w.toFixed(1)} thr ${p.throttle.toFixed(1)} pos ${p.pos.x.toFixed(0)},${p.pos.z.toFixed(0)} left ${D.path.left().toFixed(0)} i ${D.path.i}/${D.path.n} s ${D.path.s.toFixed(0)} shift ${D.shift.toFixed(1)} lat ${D.path.lat.toFixed(1)} near ${g.police.nearest.toFixed(0)}${D.path.done ? ' DIRECT' : ''}`); });
}
