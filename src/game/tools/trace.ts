// @ts-nocheck  (Node types are not installed)
// One raid of balance.ts again, second by second: node --experimental-transform-types src/game/tools/trace.ts real day 2 [seed0] [every s] [from s] [to s]
import { Rng } from '../../core/math.ts';
import { Bot, MemoryStore, playRaid } from '../bot.ts';
import { FakePlayer } from '../fakePlayer.ts';
import { Game } from '../game.ts';
import { loadCity } from './loadCity.ts';
const [kind, tier, idx, seed0 = '1', every = '5', from = '0', to = '1e9'] = process.argv.slice(2), city = await loadCity(kind), rng = new Rng(+seed0), CARS = { day: ['altima', 0], midnight: ['mazda3', 1], redalert: ['wrx', 3] };
let o; for (let i = 0; i <= +idx; i++) o = [{ greed: 2 + rng.int(3), maxTier: tier === 'day' ? 2 : 3 }, rng.range(0.62, 0.82)];
const p = new FakePlayer(city), g = new Game(city, p, new MemoryStore(), +seed0 * 1000 + +idx), P = g.garage.profile, [m, lv] = CARS[tier]; P.cash = 1e5; const c = g.garage.add(m); for (const k of Object.keys(c.upgrades)) c.upgrades[k] = Math.min(3, lv); c.durability = c.fuel = c.reliability = 1e4; g.garage.clampCar(c); P.selected = c.uid;
const bot = new Bot(g, p, o[0], o[1]); let n = 0; const T = () => g.view.raid?.time ?? 0, on = () => T() >= +from && T() <= +to, s = (x) => on() && console.log('        ', x);
g.events.on('alert', (e) => s(e.text)); g.events.on('banner', (e) => s(e.title + ' ' + e.sub)); g.events.on('pursuit', (e) => s(e.state)); g.events.on('crash', (e) => { if (e.player && e.force > 3) s('crash ' + e.force.toFixed(1)); });
const st = playRaid(g, p, bot, tier, 900, 1 / 60, (t) => { if (n++ % Math.round(+every * 60) || !on() || !g.view.raid) return; const r = g.view.raid, q = r.active; console.log(`${T().toFixed(1).padStart(6)} ${bot.mode.padEnd(8)} ${p.pos.x.toFixed(0)},${p.pos.z.toFixed(0)} h${p.heading.toFixed(1)} ${(p.u * 3.6).toFixed(0)}km/h st ${p.steer.toFixed(2)} th ${p.throttle.toFixed(1)} br ${p.brake.toFixed(1)} rev ${bot.drv.reversing ? 1 : 0} lim ${bot.drv.limit.toFixed(0)} blk ${bot.drv.block.toFixed(0)} left ${bot.drv.path.left().toFixed(0)} | *${r.heat.toFixed(1)} ${r.pursuit} ${(r.cooldown * 100).toFixed(0)}% bust ${(r.bust * 100).toFixed(0)} | dur ${g.surv.s.durability.toFixed(0)} fuel ${g.surv.s.fuel.toFixed(0)} | ${q ? `goal ${Math.hypot(q.dropoff.x - p.pos.x, q.dropoff.z - p.pos.z).toFixed(0)} t ${q.timeLeft.toFixed(0)}` : ''} | ${g.police.cops.map((c) => `${c.kind[0]}${c.mode.slice(0, 3)}${c.sees ? '*' : ''}${c.dist.toFixed(0)}@${(c.car.speed * 3.6).toFixed(0)}${c.drv.stuckFor > 3 ? '!' + c.drv.stuckFor.toFixed(0) : ''}`).join(' ')}`); });
console.log(st);
