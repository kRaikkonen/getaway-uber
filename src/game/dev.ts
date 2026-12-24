// dev/game.html: the rules seen from above, the bot at the wheel (or you: WASD, Space, Shift, E smoke, F engine, G impound).
//   ?city=mock|real &tier=day|midnight|redalert &seed=1 &car=wrx &lv=2 &race=4 &human &zoom=2.2 &plan={"steal":true}
//   window.go(seconds) runs ahead without drawing; window.zoom = px per metre; window.trails = seconds of track shown.
import { BOSSES } from './data.ts';
import type { CarModel, CityQuery, TierId } from '../core/types.ts';
import { Bot, MemoryStore, controls } from './bot.ts';
import { FakePlayer } from './fakePlayer.ts';
import { Game } from './game.ts';
import { MockCity } from './mockCity.ts';
import type { Pt } from './ai/roadnet.ts';

const q = new URLSearchParams(location.search), W = window as any, cv = document.getElementById('c') as HTMLCanvasElement, x = cv.getContext('2d')!, T = document.getElementById('t')!, L = document.getElementById('l')!;
const real = (q.get('city') ?? 'real') === 'real', city: CityQuery = real ? await (await import('../city/cityQuery.ts')).loadCityData('/city/') : new MockCity();
const p = new FakePlayer(city), g = new Game(city, p, new MemoryStore(), +(q.get('seed') ?? 1)), P = g.garage.profile; P.cash = 1e5;
const own = g.garage.add((q.get('car') ?? 'wrx') as CarModel), lv = +(q.get('lv') ?? 2); for (const k of Object.keys(own.upgrades) as (keyof typeof own.upgrades)[]) own.upgrades[k] = Math.min(3, lv); own.durability = own.fuel = own.reliability = 1e4; g.garage.clampCar(own); P.selected = own.uid;
const bot = new Bot(g, p, JSON.parse(q.get('plan') ?? '{}'), +(q.get('skill') ?? 0.75)), human = q.has('human'), ctl = controls(), keys = new Set<string>(), log: string[] = [];
const say = (t: string) => { log.unshift(`${(g.view.raid?.time ?? g.view.race?.time ?? 0).toFixed(0).padStart(4)}s ${t}`); log.length = Math.min(log.length, 16); };
g.events.on('alert', (e) => say(e.text)); g.events.on('banner', (e) => say(`【${e.title}】${e.sub}`)); g.events.on('pursuit', (e) => say(e.state)); g.events.on('crash', (e) => { if (e.player && e.force > 4) say(`crash ${e.force.toFixed(0)}`); }); g.events.on('nearMiss', () => say('near miss'));
const start = () => { const n = +(q.get('race') ?? 0); if (n) P.beaten = BOSSES.filter((b) => b.n > n).map((b) => b.livery); const r = g.cmd(n ? { t: 'race', boss: n } : { t: 'start', tier: (q.get('tier') ?? 'day') as TierId }); if (!r.ok) say(r.why); }; start();
onkeydown = (e) => { if (!keys.has(e.code)) { if (e.code === 'KeyE') ctl.press.smoke = true; if (e.code === 'KeyF') ctl.press.engine = true; if (e.code === 'KeyG') ctl.press.impound = true; if (e.code === 'KeyH') ctl.press.refuel = true; if (e.code === 'Enter' && g.view.phase === 'result') { g.cmd({ t: 'continue' }); start(); } } keys.add(e.code); }; onkeyup = (e) => keys.delete(e.code);
const trail = new Map<number, number[]>(); let n = 0; W.zoom = +(q.get('zoom') ?? 2.2); W.trails = +(q.get('trails') ?? 6); W.game = g; W.auto = !q.has('still');
function step(dt: number) {
  let c = ctl; if (human) { c.steer = (keys.has('KeyD') ? 1 : 0) - (keys.has('KeyA') ? 1 : 0); c.throttle = keys.has('KeyW') ? 1 : 0; c.brake = keys.has('KeyS') ? 1 : 0; c.handbrake = keys.has('Space') ? 1 : 0; c.nitro = keys.has('ShiftLeft'); } else c = bot.step(dt);
  if (g.view.phase === 'raid' || g.view.phase === 'race') p.step(dt, c, g.mods()); g.update(dt, c); for (const k in ctl.press) (ctl.press as any)[k] = false;
  if (n++ % 6 === 0) for (const b of g.world.bodies) { if (b.role === 'civ') continue; let t = trail.get(b.id); if (!t) trail.set(b.id, (t = [])); t.push(b.pos.x, b.pos.z); while (t.length > W.trails * 20) t.splice(0, 2); }
}
W.go = (s: number) => { for (let i = 0; i < s * 60; i++) step(1 / 60); draw(); return { phase: g.view.phase, heat: g.police.heat, state: g.police.state, result: g.view.result, mode: bot.mode }; };
/** Runs until f() is true or s seconds pass. */ W.until = (f: () => boolean, s: number) => { for (let i = 0; i < s * 60 && !f(); i++) step(1 / 60); draw(); return f(); };
const COL: Record<string, string> = { player: '#ffd23c', cop: '#4d8dff', interceptor: '#36e0ff', suv: '#ff5a5a', rival: '#b368ff', boss: '#ff8a1e', civ: '#7b828c' };
function draw() {
  const w = (cv.width = innerWidth), h = (cv.height = innerHeight), Z = W.zoom; x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = '#1c1f24'; x.fillRect(0, 0, w, h); x.setTransform(Z, 0, 0, Z, w / 2 - p.pos.x * Z, h / 2 - p.pos.z * Z);
  const x0 = p.pos.x - w / 2 / Z, x1 = p.pos.x + w / 2 / Z, z0 = p.pos.z - h / 2 / Z, z1 = p.pos.z + h / 2 / Z; x.lineCap = 'round'; x.lineJoin = 'round';
  for (const e of city.graph.edges) { const a = e.pts; x.strokeStyle = e.kind === 'alley' ? '#3a352c' : '#33373e'; x.lineWidth = e.width; x.beginPath(); for (let i = 0; i < a.length; i += 2) x.lineTo(a[i], a[i + 1]); x.stroke(); }
  x.strokeStyle = '#4a4f57'; x.lineWidth = 0.25; for (const e of city.graph.edges) { if (e.kind === 'alley') continue; const a = e.pts; x.beginPath(); for (let i = 0; i < a.length; i += 2) x.lineTo(a[i], a[i + 1]); x.stroke(); }
  x.fillStyle = '#4b4640'; const C = city as any; if (C.boxes) for (const b of C.boxes) x.fillRect(b.x0, b.z0, b.x1 - b.x0, b.z1 - b.z0); else for (let r = 0; r < C.ringOff.length - 1; r++) { const a = C.ringOff[r], b = C.ringOff[r + 1], u = C.xz[a * 2], v = C.xz[a * 2 + 1]; if (u < x0 - 150 || u > x1 + 150 || v < z0 - 150 || v > z1 + 150) continue; x.beginPath(); for (let i = a; i < b; i++) x.lineTo(C.xz[i * 2], C.xz[i * 2 + 1]); x.fill(); }
  if (C.posts) { x.fillStyle = '#77694f'; for (let i = 0; i < C.posts.length; i += 3) x.fillRect(C.posts[i] - 0.3, C.posts[i + 1] - 0.3, 0.6, 0.6); }
  const PC: Record<string, string> = { garage: '#2ee66b', fuel: '#25d5d5', hide: '#3e7bff', paint: '#ff6ec7', breaker: '#ff9b2f', impound: '#ffc400' }; for (const o of city.pois) if (o.kind !== 'stop') { x.strokeStyle = PC[o.kind]; x.lineWidth = 0.6; x.beginPath(); x.arc(o.x, o.z, o.r, 0, 7); x.stroke(); }
  const ring = (a: { x: number; z: number }, r: number, c: string) => { x.strokeStyle = c; x.lineWidth = 1; x.beginPath(); x.arc(a.x, a.z, r, 0, 7); x.stroke(); };
  for (const j of g.view.raid?.jobs ?? []) { ring(j.state === 'waiting' ? j.pickup : j.dropoff, 10, j.legal ? '#fff' : '#ffe14d'); } for (const k of g.view.race?.checkpoints ?? []) ring(k, g.race!.radius, '#ff6ec7');
  for (const s of g.world.smokes) { x.fillStyle = 'rgba(220,225,230,.45)'; x.beginPath(); x.arc(s.x, s.z, s.r, 0, 7); x.fill(); }
  for (const b of g.police.roadblocks) { const fx = Math.sin(b.heading), fz = -Math.cos(b.heading); x.strokeStyle = b.spikes ? '#ff3030' : '#803030'; x.lineWidth = 0.7; x.beginPath(); x.moveTo(b.x + fz * b.half, b.z - fx * b.half); x.lineTo(b.x - fz * b.half, b.z + fx * b.half); x.stroke(); }
  const pt: Pt = { x: 0, z: 0, dx: 0, dz: 0 }; const way = (d: any, c: string) => { if (d.path.done) return; x.strokeStyle = c; x.lineWidth = 0.35; x.beginPath(); const l = Math.min(400, d.path.left()); for (let s = 0; s < l; s += 5) { d.path.ahead(s, d.shift, pt, d.cut); x.lineTo(pt.x, pt.z); } x.stroke(); };
  for (const c of g.police.cops) way(c.drv, c.mode === 'cutoff' ? 'rgba(54,224,255,.8)' : 'rgba(77,141,255,.5)'); for (const r of g.rivals.list) way(r.drv, 'rgba(179,104,255,.4)'); if (!human) way(bot.drv, 'rgba(255,210,60,.7)'); if (g.race) way(g.race.drv, 'rgba(255,138,30,.7)');
  for (const b of g.world.bodies) { const t = trail.get(b.id); if (!t) continue; x.strokeStyle = COL[b.role]; x.globalAlpha = 0.45; x.lineWidth = 0.8; x.beginPath(); for (let i = 0; i < t.length; i += 2) { if (i && Math.hypot(t[i] - t[i - 2], t[i + 1] - t[i - 1]) > 30) x.moveTo(t[i], t[i + 1]); else x.lineTo(t[i], t[i + 1]); } x.stroke(); x.globalAlpha = 1; }
  for (const b of g.world.bodies) { x.save(); x.translate(b.pos.x, b.pos.z); x.rotate(b.heading); x.fillStyle = b.livery === 'legend' ? '#ffc400' : COL[b.role]; if (b.damage >= 1) x.fillStyle = '#442'; x.fillRect(-b.hw, -b.hl, b.hw * 2, b.hl * 2); x.fillStyle = '#111'; x.fillRect(-b.hw * 0.8, -b.hl * 0.45, b.hw * 1.6, b.hl * 0.35); x.restore(); }
  x.font = `${11 / Z}px system-ui`; x.fillStyle = '#dfe6ee'; for (const c of g.police.cops) x.fillText(`${c.mode}${c.sees ? '*' : ''} ${(c.car.speed * 3.6).toFixed(0)}`, c.car.pos.x + 3, c.car.pos.z - 3);
  const s = g.view.survival, r = g.view.raid, k = g.view.race; T.textContent = `${g.view.phase} ${bot.mode} ${(p.speed * 3.6).toFixed(0)} km/h  ★${g.police.heat.toFixed(1)} ${g.police.state} cool ${(g.police.cooldown * 100).toFixed(0)}% bust ${(g.police.bust * 100).toFixed(0)}%\n` + (s ? `dur ${s.durability.toFixed(0)}/${s.durabilityMax} fuel ${s.fuel.toFixed(0)}/${s.tank} rel ${s.reliability.toFixed(0)} nitro ${s.nitro.toFixed(0)} smoke ${s.smokes}\n` : '') + (r ? `$${r.earned} x${r.mult} jobs ${r.jobs.length} ${r.objective}` : k ? `P${k.position} cp ${k.next}/${k.checkpoints.length} boss ${k.bossNext} go ${k.countdown.toFixed(1)}` : ''); L.textContent = log.join('\n');
}
let last = performance.now(); const loop = (t: number) => { const dt = Math.min(0.05, (t - last) / 1000); last = t; if (W.auto && dt > 0) step(dt); draw(); requestAnimationFrame(loop); }; requestAnimationFrame(loop); W.__ready = true;
