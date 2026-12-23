// dev/ui.html: every screen on demand, over a painted street. scene(name) for screenshots; no argument in the address: a drivable toy.
// ?sa=59 pretends the iPhone's safe areas, ?bg=day the bright backdrop.
import { Input } from '../input/input.ts';
import { FakeGame, freshProfile, loot } from './fakeGame.ts';
import { Ui } from './ui.ts';
import { Sound } from '../audio/audio.ts';
import { audioTest, wav } from '../audio/test.ts';

const Q = new URLSearchParams(location.search), sa = Q.get('sa');
if (sa) { const s = document.documentElement.style; s.setProperty('--sal', sa + 'px'); s.setProperty('--sar', sa + 'px'); s.setProperty('--sab', '21px'); s.setProperty('--sat', '0px'); }
localStorage.setItem('getaway.hint', '1');

// ------------------------------------------------------------------ the backdrop
const cv = document.createElement('canvas'); document.body.append(cv); cv.style.cssText = 'position:fixed;inset:0;width:100%;height:100%';
let bg = Q.get('bg') ?? 'night';
function paint(kind: string) {
  const W = (cv.width = 1600), H = (cv.height = Math.round(1600 * innerHeight / innerWidth)), g = cv.getContext('2d')!, hz = H * 0.42; let s = 9; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const lin = (y0: number, y1: number, ...c: string[]) => { const l = g.createLinearGradient(0, y0, 0, y1); c.forEach((x, i) => l.addColorStop(i / (c.length - 1), x)); return l; };
  if (kind === 'studio') {
    g.fillStyle = lin(0, H, '#17181b', '#24262a', '#0d0e10'); g.fillRect(0, 0, W, H); g.filter = 'blur(26px)'; g.fillStyle = '#6d7074'; g.fillRect(W * 0.42, H * 0.12, W * 0.5, H * 0.05); g.fillStyle = '#3a3c40'; g.beginPath(); g.ellipse(W * 0.66, H * 0.76, W * 0.3, H * 0.09, 0, 0, 7); g.fill(); g.filter = 'none';
    g.fillStyle = lin(H * 0.4, H * 0.8, '#8c1320', '#3b070d'); g.beginPath(); g.moveTo(W * 0.42, H * 0.7); g.bezierCurveTo(W * 0.42, H * 0.56, W * 0.47, H * 0.55, W * 0.53, H * 0.54); g.bezierCurveTo(W * 0.59, H * 0.4, W * 0.75, H * 0.4, W * 0.8, H * 0.54); g.bezierCurveTo(W * 0.9, H * 0.56, W * 0.91, H * 0.6, W * 0.9, H * 0.7); g.fill();
    g.fillStyle = '#090a0c'; for (const x of [0.51, 0.81]) { g.beginPath(); g.arc(W * x, H * 0.7, W * 0.035, 0, 7); g.fill(); } g.beginPath(); g.moveTo(W * 0.56, H * 0.54); g.bezierCurveTo(W * 0.61, H * 0.44, W * 0.73, H * 0.44, W * 0.77, H * 0.54); g.fill(); return;
  }
  const day = kind === 'day';
  g.fillStyle = day ? lin(0, hz, '#5f8fc0', '#b9cfdf', '#f1e4cb') : lin(0, hz, '#05070d', '#10141f', '#2a2630'); g.fillRect(0, 0, W, hz);
  for (let l = 0; l < 3; l++) for (let x = -40; x < W; x += 60 + r() * 60) {
    const mid = Math.abs(x + 40 - W / 2) / W, h = (40 + r() * 170) * (0.5 + mid * 2.4) * (0.7 + l * 0.4), w = 60 + r() * 60, a = day ? 200 - l * 40 : 26 - l * 6;
    if (mid < 0.07 + l * 0.05) continue; g.fillStyle = day ? `rgb(${a},${a - 8},${a - 20})` : `rgb(${a},${a},${a + 6})`; g.fillRect(x, hz - h, w, h + 6);
    for (let y = hz - h + 8; y < hz - 6; y += 11) for (let u = x + 5; u < x + w - 6; u += 10) if (r() > (day ? 0.2 : 0.7)) { g.fillStyle = day ? 'rgba(70,90,110,.5)' : `rgba(255,${190 + r() * 40},${120 + r() * 80},${0.2 + r() * 0.5})`; g.fillRect(u, y, 5, 6); }
  }
  g.fillStyle = day ? lin(hz, H, '#b8b2a6', '#8d8a85', '#77756f') : lin(hz, H, '#1b1a1d', '#0c0d10', '#08090b'); g.fillRect(0, hz, W, H - hz);
  if (!day) { g.filter = 'blur(14px)'; for (let i = 0; i < 46; i++) { const x = r() * W; g.fillStyle = ['rgba(255,160,70,.5)', 'rgba(255,60,50,.45)', 'rgba(90,140,255,.4)', 'rgba(255,220,170,.4)'][i % 4]; g.fillRect(x, hz + 4 + r() * 40, 5 + r() * 9, 40 + r() * H * 0.4); } g.filter = 'none'; }
  g.fillStyle = day ? '#f4efe2' : 'rgba(236,225,200,.35)'; for (let i = 0; i < 9; i++) { const t = (i + 0.4) / 9, y = hz + (H - hz) * t ** 1.8, w = 2 + 16 * t * t, h = 3 + 46 * t * t; g.fillRect(W / 2 - w / 2, y, w, h); }
  if (day) { g.fillStyle = '#fffdf4'; g.filter = 'blur(20px)'; g.beginPath(); g.arc(W * 0.58, hz * 0.5, 60, 0, 7); g.fill(); g.filter = 'none'; }
  g.filter = 'blur(6px)'; g.fillStyle = 'rgba(0,0,0,.6)'; g.fillRect(W * 0.44, H * 0.81, W * 0.12, H * 0.03); g.filter = 'none';
  g.fillStyle = day ? '#7b1420' : '#3a0a10'; g.beginPath(); g.roundRect(W * 0.445, H * 0.66, W * 0.11, H * 0.15, 18); g.fill(); g.fillStyle = '#101216'; g.beginPath(); g.roundRect(W * 0.46, H * 0.62, W * 0.08, H * 0.09, 14); g.fill(); g.fillStyle = '#ff3a2c'; g.fillRect(W * 0.45, H * 0.71, W * 0.022, 9); g.fillRect(W * 0.528, H * 0.71, W * 0.022, 9);
}

// ------------------------------------------------------------------ the game, the camera, the loop
const game = new FakeGame(), v = game.view, input = new Input(document.body), sound = new Sound(game.events), ui = new Ui(document.body, game, game.city, input);
let live = false; let t = 0;
const cam = { project(x: number, y: number, z: number): [number, number, boolean] {
  const p = v.player, s = Math.sin(p.heading), c = Math.cos(p.heading), dx = x - p.pos.x + s * 6, dz = z - p.pos.z - c * 6, f = dx * s - dz * c, r = dx * c + dz * s, k = innerHeight * 0.8 / Math.max(0.1, f); return [innerWidth / 2 + r * k, innerHeight * 0.42 - (y - 2.2) * k, f > 0.1];
} };
function frame(dt: number) {
  t += dt; const c = input.read(dt, !v.paused && (v.phase === 'raid' || v.phase === 'race')), p = v.player as any;
  if (live && !v.paused && v.survival) {
    p.speed = Math.max(-8, Math.min(60, p.speed + (c.throttle * 9 - c.brake * 18 - 1.4) * dt)); p.heading += c.steer * dt * 0.9; p.pos.x += Math.sin(p.heading) * p.speed * dt; p.pos.z -= Math.cos(p.heading) * p.speed * dt; p.gear = p.speed < 0 ? -1 : 1 + Math.floor(p.speed / 12); p.rpm = 1200 + (p.speed % 12) / 12 * 5000; p.nitro = c.nitro;
    if (v.survival.stalled && c.press.crank && ++v.survival.cranks >= 4) { v.survival.stalled = false; v.survival.cranks = 0; }
  }
  p.slip = live ? c.handbrake * 0.8 : 0; p.throttle = c.throttle; p.vel.x = Math.sin(p.heading) * p.speed; p.vel.z = -Math.cos(p.heading) * p.speed;
  ui.update(dt, cam); sound.update(dt, v, true, v.raid?.tier === 'midnight' ? 0.8 : 0, { x: p.pos.x, y: 2, z: p.pos.z }); input.endFrame();
}
let last = performance.now(); const loop = (n: number) => { frame(Math.min(0.05, (n - last) / 1000)); last = n; requestAnimationFrame(loop); }; requestAnimationFrame(loop);

const go = async (ms: number) => { await new Promise((r) => setTimeout(r, ms)); return document.querySelector('.over.on')?.className ?? v.phase; };
const rich = structuredClone({ ...v.profile });
const scenes: Record<string, () => void> = {
  garage: () => {}, tune: () => ui.garage.act('sub:tune'), parts: () => ui.garage.act('sub:parts'), paint: () => { ui.garage.act('sub:paint'); ui.garage.act('tint:' + 0x0f7a4d); },
  loaner: () => { v.profile = freshProfile(); ui.garage.render(true); }, dealer: () => { ui.garage.act('tab:dealer'); ui.garage.act('pick:wrx'); }, legend: () => { ui.garage.act('tab:dealer'); ui.garage.act('pick:La3'); }, market: () => ui.garage.act('tab:market'), turf: () => ui.garage.act('tab:turf'), slip: () => ui.garage.act('tab:slip'),
  start: () => ui.garage.act('start'), scrap: () => ui.garage.act('scrap'), stake: () => { ui.garage.act('tab:slip'); ui.garage.act('race'); }, settings: () => ui.garage.act('settings'), hint: () => ui.garage.sheet('hint'),
  hud: () => game.raid(0), legal: () => { game.raid(0); const r = v.raid!; r.active = r.jobs[1]; r.active.state = 'carrying'; r.active.stars = 4; r.objective = '城溪商务专车，平稳送达'; },
  chase: () => { game.raid(3.4); game.chase(4); const r = v.raid!; r.active = r.jobs[2]; r.active.state = 'carrying'; r.objective = '珠宝行洗劫，送到交接点'; r.trunk = [loot('watch'), loot('turbo', 2)]; r.roadblocks = [{ id: 1, x: 70, y: 0, z: 20, heading: 0, half: 8, spikes: true, age: 1 }]; game.events.emit('alert', { text: '警方在前方设了路障', tone: 'police' }); },
  cool: () => { game.raid(2.2); game.chase(2); const r = v.raid!; r.pursuit = 'COOLDOWN'; r.cooldown = 0.62; r.hidden = true; r.canExtract = true; r.objective = '躲在隐蔽区熄火，冷却更快'; },
  bust: () => { game.raid(4); game.chase(5); v.raid!.bust = 0.64; v.raid!.objective = '甩开警车'; (v.player as any).speed = 2; },
  stalled: () => { game.raid(1.4); game.chase(1); Object.assign(v.survival!, { stalled: true, cranks: 2, durability: 60, fuel: 20, nitro: 12 }); Object.assign(v.player, { speed: 3, rpm: 0 }); v.raid!.objective = '甩开警车'; },
  fuel: () => { game.raid(0); Object.assign(v.survival!, { fuel: 9, canRescue: true, canTow: true }); Object.assign(v.player, { speed: 11, rpm: 2100, gear: 2 }); },
  impound: () => { game.raid(0.4); v.raid!.impound!.near = true; v.raid!.objective = '扣押场：破门就是 4.5 星封锁'; Object.assign(v.player, { speed: 1, rpm: 900, gear: 1 }); },
  puncture: () => { game.raid(3.1); game.chase(3); v.survival!.puncture = 7.4; v.survival!.durability = 50; v.raid!.objective = '甩开警车'; game.events.emit('crash', { x: 0, y: 0, z: 0, force: 18, player: true }); },
  jackpot: () => { game.raid(1.8); game.events.emit('jackpot', { item: loot('diamond') }); v.raid!.trunk = [loot('diamond')]; }, legendpart: () => { game.raid(1.8); game.events.emit('jackpot', { item: loot('carbon') }); v.raid!.trunk = [loot('carbon')]; },
  lockdown: () => { game.raid(4.6); game.chase(6); v.raid!.objective = '甩掉警察，把传奇车开回绿库'; game.events.emit('heat', { from: 0.4, to: 4.5 }); }, small: () => { game.raid(0); game.events.emit('banner', { title: '连单 ×2.00', sub: '下一单报酬翻倍', tone: 'gold', big: false }); game.events.emit('nearMiss', { side: 1, speed: 38 }); },
  race: () => game.race(), count: () => { game.race(); Object.assign(v.race!, { next: 1, bossNext: 1, time: 0, position: 1, countdown: 2 }); Object.assign(v.player, { speed: 0, rpm: 3200, gear: 1 }); game.events.emit('countdown', { n: 2 }); },
  extracted: () => { game.raid(0); game.finish(WIN); }, busted: () => { game.raid(4); game.chase(5); game.finish(LOSE); }, wrecked: () => { game.raid(2); game.finish({ ...LOSE, outcome: 'wrecked', title: '车辆报废' }); },
  result: () => { game.raid(0); game.finish(WIN); }, lost: () => { game.raid(4); game.finish(LOSE); }, racewon: () => { game.race(); game.finish({ outcome: 'race-won', title: '你赢了', lines: [{ label: '对手', value: '#3 REN' }, { label: '用时', value: '2:14.6' }, { label: '领先', value: '1.8 秒', tone: 'good' }, { label: '奖金', value: '+$2,500', tone: 'gold' }], cash: 2500, loot: [], lostCar: null, newCar: '2021 Mazda3 2.5 Turbo 幽灵涡轮版' }); },
  pause: () => { game.raid(2); v.raid!.trunk = [loot('watch')]; v.paused = true; },
};
const WIN = { outcome: 'extracted' as const, title: '成功撤离', lines: [{ label: '市中心通勤白领', value: '+$312' }, { label: '珠宝行洗劫 ×1.25', value: '+$2,150' }, { label: '运钞车截击 ×1.50', value: '+$4,680' }, { label: '截胡奖金', value: '+$350', tone: 'good' as const }, { label: '最高连单', value: '×1.75' }, { label: '大红变现', value: '+$16,500', tone: 'gold' as const }], cash: 23992, loot: [loot('diamond'), loot('gold', 2), loot('turbo', 3)], lostCar: null, newCar: '★ 2025 Audi A3 Rally Car' };
const LOSE = { outcome: 'busted' as const, title: '被捕', lines: [{ label: '珠宝行洗劫', value: '没收', tone: 'bad' as const }, { label: '后备箱', value: '没收 2 件', tone: 'bad' as const }, { label: '车底暗格', value: '保住 1 件', tone: 'good' as const }], cash: 0, loot: [loot('watch')], lostCar: '2021 Mazda3 2.5 Turbo', newCar: null };
const W = window as any;
W.scenes = Object.keys(scenes);
W.scene = async (name: string, wait = 900) => {
  live = false; ui.garage.sheet(''); Object.assign(v, { phase: 'garage', paused: false, raid: null, race: null, result: null, survival: null, cars: [] }); v.profile = structuredClone(rich); Object.assign(v.player, { speed: 36, rpm: 5200, gear: 4, heading: 0.35 }); await go(60);
  ui.garage.act('tab:garage'); ui.garage.act('sub:state'); scenes[name](); paint(v.phase === 'garage' ? 'studio' : bg); return go(wait);
};
W.bg = (k: string) => { bg = k; }; W.play = () => { void W.scene('hud', 50).then(() => { live = true; }); };
W.audioTest = audioTest; W.wav = wav; W.sound = sound; W.game = game; W.ui = ui; W.input = input; W.frame = frame;
/** Average and worst UI time per frame, ms, over n frames of the scene that is on. */
W.cost = (n = 300) => { let s = 0, m = 0; live = true; input.controls.throttle = 1; for (let i = 0; i < n; i++) { const a = performance.now(); (v.player as any).speed = 20 + 20 * Math.sin(i / 20); v.player.pos.x += 0.4; ui.update(1 / 60, cam); const d = performance.now() - a; s += d; m = Math.max(m, d); } live = false; return { avg: +(s / n).toFixed(3), worst: +m.toFixed(2) }; };
/** Texts cut off, controls too small, and touch areas that overlap, on the screen that is showing. */
W.audit = () => {
  const bad: string[] = [], seen = (e: Element) => (e as HTMLElement).checkVisibility({ visibilityProperty: true, opacityProperty: true }), name = (e: Element) => (e.className || e.tagName) + ':' + (e.textContent ?? '').trim().slice(0, 14), hit: [string, DOMRect, Element][] = [];
  for (const e of document.querySelectorAll('.gu *, #touch *')) {
    if (!seen(e)) continue; const n = e as HTMLElement, r = n.getBoundingClientRect(); if (!r.width) continue;
    if (n.children.length === 0 && n.textContent && n.scrollWidth > n.clientWidth + 1 && getComputedStyle(n).overflowX === 'hidden') bad.push('cut ' + name(n));
    if (n.matches('button, .pad, .rocker')) { if (r.height < 39.5 || r.width < 40) bad.push(`small ${name(n)} ${r.width | 0}x${r.height | 0}`); if (!n.closest('.scroll')) { hit.push([name(n), r, n]); if (r.left < 0 || r.right > innerWidth + 0.5 || r.bottom > innerHeight + 0.5) bad.push('off screen ' + name(n)); } }
  }
  for (let i = 0; i < hit.length; i++) for (let j = 0; j < i; j++) { const a = hit[i][1], b = hit[j][1]; if (hit[i][2].contains(hit[j][2]) || hit[j][2].contains(hit[i][2])) continue; if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1) bad.push(`overlap ${hit[i][0]} / ${hit[j][0]}`); }
  return bad;
};
paint(Q.has('scene') || !Q.has('play') ? 'studio' : bg);
if (Q.get('scene')) void W.scene(Q.get('scene')); else if (Q.has('play')) W.play();
await document.fonts.ready; W.__ready = true;
