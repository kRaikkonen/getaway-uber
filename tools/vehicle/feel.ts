// @ts-nocheck  (Node types are not installed)
// How the player's car answers, in numbers: the real keyboard, gamepad and touch code (src/input/input.ts on a stand-in page), the real
// physics (src/vehicle/playerCar.ts), the real wall bounce (src/game/collision.ts) and the real chase camera, without a browser.
//   node --no-warnings --experimental-transform-types tools/vehicle/feel.ts [--cars altima,m5] [--only yaw,lane] [--json out.json] [--against before.json]
//   --trace altima,130,0.6[,grass|wet|dry[,2]]: one press of 0.6 s, frame by frame.
//   --src DIR: another copy of src/ (an older state) instead of ours.   --against: shows "before > now" for every figure.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { registerHooks } from 'node:module';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), arg = (n, d = '') => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : process.argv[i + 1]; };
const SRC = path.resolve(arg('src', path.join(ROOT, 'src'))), from = (f) => import(pathToFileURL(path.join(SRC, f)).href), HERE = pathToFileURL(path.join(ROOT, 'src/main.ts')).href;
registerHooks({
  resolve(s, c, n) { if (s.endsWith('.css?raw')) return { url: 'data:text/javascript,export default ""', shortCircuit: true }; if (!/^[./]|^\w+:/.test(s)) return n(s, { ...c, parentURL: HERE }); try { return n(s, c); } catch (e) { if (s.startsWith('.')) return n(s + '.ts', c); throw e; } },
});

// ------------------------------------------------------------------ a page with just enough of itself for Input
const heard = new Map(), listen = (t, f) => { if (!heard.has(t)) heard.set(t, []); heard.get(t).push(f); }, tell = (t, e) => { for (const f of heard.get(t) ?? []) f({ preventDefault() {}, stopPropagation() {}, target: {}, ...e }); };
class Node0 {
  dataset = {}; style = { setProperty() {} }; classList = { toggle() {}, add() {}, remove() {}, contains: () => false }; children = []; kids = new Map(); on = new Map(); rect = { left: 0, top: 0, width: 0, height: 0 };
  constructor(sel = '') { this.sel = sel; } get content() { return { firstElementChild: new Node0('root') }; }
  addEventListener(t, f) { if (!this.on.has(t)) this.on.set(t, []); this.on.get(t).push(f); } send(t, e) { for (const f of this.on.get(t) ?? []) f({ preventDefault() {}, stopPropagation() {}, target: this, ...e }); }
  append() {} remove() {} setPointerCapture() {} closest() { return null; } getBoundingClientRect() { return this.rect; }
  querySelector(s) { let k = this.kids.get(s); if (!k) { this.kids.set(s, (k = new Node0(s))); if (s === '.rocker') k.rect = { left: 60, top: 280, width: 120, height: 60 }; } return k; }
  querySelectorAll(s) { let k = this.kids.get('*' + s); if (!k) this.kids.set('*' + s, (k = s === '.pad' ? PADS.map(([id, x, y, r]) => Object.assign(new Node0(id), { dataset: { pad: id }, rect: { left: x - r, top: y - r, width: 2 * r, height: 2 * r } })) : s === '.cx' ? ['impound', 'stash', 'refuel', 'tow'].map((p) => Object.assign(new Node0(p), { dataset: { p }, children: [new Node0(), new Node0()] })) : [])); return k; }
}
const PADS = [['nitro', 640, 230, 26], ['smoke', 640, 130, 22], ['engine', 560, 60, 20], ['camera', 620, 60, 20], ['drift', 680, 330, 34], ['brake', 590, 330, 34], ['gas', 790, 320, 40]];
Object.assign(globalThis, { matchMedia: () => ({ matches: false }), innerWidth: 852, innerHeight: 393, addEventListener: listen, HTMLInputElement: class {}, getComputedStyle: () => ({}),
  document: { createElement: (t) => new Node0(t), documentElement: { style: { setProperty() {} } }, head: new Node0(), body: new Node0(), getElementById: () => null, addEventListener() {} } });
let PAD = null; Object.defineProperty(globalThis, 'navigator', { value: { getGamepads: () => (PAD ? [PAD] : []), userAgent: 'node' }, configurable: true });

const { Input } = await from('input/input.ts'), { PlayerCar } = await from('vehicle/playerCar.ts'), { effective } = await from('game/data.ts'), { collideCity } = await from('game/collision.ts');
const THREE = await import('three/webgpu'), { ChaseCam } = await from('vehicle/chaseCam.ts');

// ------------------------------------------------------------------ places
const city = (shape, wall = 1e9) => ({
  bounds: { x0: -1e6, z0: -1e6, x1: 1e6, z1: 1e6 }, blocked: () => false,
  ground(x, z, _y, o) { const [y, s] = shape(x, z), e = 1.2, dx = shape.steep ? 0 : (shape(x + e, z)[0] - shape(x - e, z)[0]) / (2 * e), dz = shape.steep ? 0 : (shape(x, z + e)[0] - shape(x, z - e)[0]) / (2 * e), l = Math.hypot(dx, 1, dz); o.y = y; o.nx = -dx / l; o.ny = 1 / l; o.nz = -dz / l; o.surface = s; return o; },
  collide(x, z, h, hl, hw, out) { const fx = Math.sin(h), fz = -Math.cos(h), l = []; for (const [a, s] of [[1, 1], [1, -1], [-1, 1], [-1, -1], [0, 1], [0, -1], [1, 0], [-1, 0]]) { const X = x + fx * hl * a - fz * hw * s, Z = z + fz * hl * a + fx * hw * s; if (X > wall) l.push([X - wall, X, Z]); } l.sort((a, b) => b[0] - a[0]); const n = Math.min(l.length, out.length); for (let i = 0; i < n; i++) Object.assign(out[i], { nx: -1, nz: 0, depth: l[i][0], x: wall, z: l[i][2] }); return n; },
});
const flat = city(() => [0, 1]), lawn = city(() => [0, 4]), KERB = 0.15, ramp = (d) => { const t = Math.min(1, Math.max(0, d / 0.7)); return KERB * t * t * (3 - 2 * t); };
const kerb = (at) => { const f = (x) => [ramp(x - at), x > at ? 5 : 1]; f.steep = true; return city(f); };       // as cityQuery.ts: the step is in the height, not in the normal
const DT = 1 / 60, G = 9.81, deg = (r) => (r * 180) / Math.PI, wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), mean = (a) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length), DRY = { maxSpeedMult: 1, torqueMult: 1, gripMult: 1, steerBias: 0, brakeMult: 1, engineEnabled: true, nitroActive: false };
const tuned = (m) => { const e = effective({ model: m, upgrades: { engine: 3, tires: 3, armor: 0, reliability: 0, fuel: 0, gadgets: 0 }, parts: ['turbo', 'carbon'] }); return { ...DRY, maxSpeedMult: e.speed, torqueMult: e.torque, gripMult: e.grip, brakeMult: e.brake }; };
/** front drive; rear drive; heavy all-wheel drive; light all-wheel drive; the same with every upgrade */
const CARS = { altima: ['altima', DRY], bmw: ['bmw', DRY], m5: ['m5', DRY], a7l: ['a7l', DRY], mazda3: ['mazda3', DRY], s3tuned: ['s3', tuned('s3')], s4: ['s4', DRY], s3: ['s3', DRY], wrx: ['wrx', DRY], a3rally: ['a3rally', DRY] };

class Rig {
  t = 0; hits = 0; pt = null;
  constructor(car, o = {}) {
    const [m, mods] = CARS[car]; heard.clear(); PAD = null; this.down = new Set(); this.mods = { ...mods, gripMult: mods.gripMult * (o.wet ?? 1) }; this.city = o.city ?? flat; this.walls = !!o.walls; this.input = new Input(new Node0()); this.input.sync?.({ driving: true, stalled: false, crank: 0, nitro: 1, smokes: 0, impound: '', refuel: '', tow: '', stash: '' });
    this.p = new PlayerCar(this.city); this.p.setModel(m, 0, ''); this.p.place(o.x ?? 0, 0, o.heading ?? 0); this.dt = o.dt ?? DT;
  }
  key(code, on) { if (on === this.down.has(code)) return; if (on) this.down.add(code); else this.down.delete(code); tell(on ? 'keydown' : 'keyup', { code, repeat: false }); }
  /** -1 A, 1 D, 0 neither */
  steer(d) { this.key('KeyA', d < 0); this.key('KeyD', d > 0); }
  stick(x, gas = 0, brake = 0) { PAD ??= { connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })) }; PAD.axes[0] = x; PAD.buttons[7].value = gas; PAD.buttons[6].value = brake; }
  /** the left thumb, -1..1 of its travel; null lifts it */
  thumb(x) { const z = this.input.zone, e = { pointerId: 7, pointerType: 'touch', clientX: 120 + (x ?? 0) * 53, clientY: 310 }; if (x === null) { if (this.pt) z.send('pointerup', e); this.pt = null; } else { z.send(this.pt ? 'pointermove' : 'pointerdown', e); this.pt = 1; } }
  frame() { const c = (this.c = this.input.read(this.dt, true, this.p.speed)); this.p.step(this.dt, c, this.mods); if (this.walls) collideCity(this.p, this.city, () => this.hits++); this.input.endFrame(); this.t += this.dt; }
  get kmh() { return this.p.speed * 3.6; } get path() { return Math.atan2(this.p.vel.x, -this.p.vel.z); }
  /** W as a person holds a speed: on below it, off above */
  hold(kmh) { this.key('KeyW', this.p.forwardSpeed * 3.6 < kmh); }
  run(s, f) { const n = Math.round(s / this.dt), a = []; for (let i = 0; i < n; i++) { const k = f?.(i * this.dt); if (k === false) break; this.frame(); a.push({ t: (i + 1) * this.dt, yaw: this.p.yawRate, beta: this.p.beta, v: this.p.speed, x: this.p.pos.x, z: this.p.pos.z, h: this.p.heading, squeal: this.p.slip, roll: this.p.roll, pitch: this.p.pitch, wheel: this.p.wheelAngle }); } return a; }
  /** rolling at this speed, straight, all settled */
  at(kmh, heading = this.p.heading) { const p = this.p, v = kmh / 3.6; p.vel.x = Math.sin(heading) * v; p.vel.z = -Math.cos(heading) * v; p.omega?.fill(v / p.f.radius); p.speed = p.forwardSpeed = v; this.run(0.8, () => { this.hold(kmh); }); return this; }
}
/** g to the side, from the way itself */
const sideG = (a) => a.map((q, i) => { const p = a[Math.max(0, i - 1)], n = a[Math.min(a.length - 1, i + 1)], pa = Math.atan2(q.x - p.x, p.z - q.z), pb = Math.atan2(n.x - q.x, q.z - n.z); return i && i < a.length - 1 ? (wrap(pb - pa) / DT) * q.v / G : 0; }).map((g, i, l) => (i === l.length - 1 ? l[i - 1] : i ? g : l[1]));
const top = (car) => ({ altima: 160 }[car] ?? 180), SPEEDS = (car) => [40, 80, 130, top(car)];

/** The mean of three different hands. */
const thrice = (f) => { const l = [7, 41, 88].map(f), o = {}; for (const k in l[0]) o[k] = mean(l.map((q) => q[k])); return o; };
// ------------------------------------------------------------------ the measurements: each gives { name: number }
const M = {
  /** A direction pressed and held, then let go. */
  yaw(car) {
    const o = {};
    for (const [dev, press] of [['key', (r, on) => r.steer(on ? 1 : 0)], ['pad', (r, on, t) => r.stick(on ? Math.min(1, t / 0.06) : 0)], ['touch', (r, on, t) => r.thumb(on ? Math.min(1, t / 0.08) : null)]]) for (const v of SPEEDS(car)) {
      const r = new Rig(car).at(v), x0 = r.p.pos.x, a = r.run(1.6, (t) => { r.hold(v); press(r, true, t + DT); }), ss = mean(a.slice(60, 90).map((q) => q.yaw)), when = (k) => a.find((q) => q.yaw >= k * ss)?.t ?? 9, n = `${dev} ${v}`;
      o[`${n}: to 63% s`] = when(0.63); o[`${n}: to 90% s`] = when(0.9); if (dev === 'key') { const w = sideG(a), W = mean(w.slice(60, 90)); o[`${n}: side g to 63% s`] = (w.findIndex((g) => g >= 0.63 * W) + 1) * DT; o[`${n}: side g to 90% s`] = (w.findIndex((g) => g >= 0.9 * W) + 1) * DT; o[`${n}: overshoot %`] = (Math.max(...a.map((q) => q.yaw)) / ss - 1) * 100; o[`${n}: 1 m aside s`] = a.find((q) => q.x - x0 > 1)?.t ?? 9; }
      const h = r.p.heading, b = r.run(1.5, (t) => { r.hold(v); press(r, false, t); }), last = b.findLastIndex((q) => Math.abs(q.yaw) > 0.1 * ss); if (dev === 'key') { const w = sideG(b), W = sideG(a).at(-1); o[`${n}: side g gone (10%) s`] = (w.findLastIndex((g) => g > 0.1 * W) + 1) * DT; } if (dev !== 'touch') { o[`${n}: straight after s`] = (last + 1) * DT; o[`${n}: swings back %`] = Math.max(0, (-Math.min(...b.map((q) => q.yaw)) / ss) * 100); } void h;
    }
    return o;
  },
  /** One short press: how small a correction can be. */
  tap(car) {
    const o = {}; for (const ms of [50, 100]) for (const v of [80, 130, top(car)]) { const r = new Rig(car).at(v), h = r.p.heading; r.run(1.2, (t) => { r.hold(v); r.steer(t < ms / 1000 - 1e-6 ? 1 : 0); }); o[`${ms} ms at ${v}: turns deg`] = deg(r.path - h); } return o;
  },
  /** A lane change by a person on the keys. */
  lane: (car) => thrice((hand) => {
    const o = {}; for (const v of [80, 130, top(car)]) { const r = new Rig(car).at(v), D = new Person(r, car, v, () => 3.5, 0, hand), a = r.run(6, () => { r.hold(v); D.step(); }), last = a.findLastIndex((q) => Math.abs(q.x - 3.5) > 0.35); o[`${v}: overshoot m`] = Math.max(0, Math.max(...a.map((q) => q.x)) - 3.5); o[`${v}: settled s`] = (last + 1) * DT; o[`${v}: presses`] = D.presses; } return o;
  }),
  /** Staying in a lane that winds a little, 20 s. */
  keep: (car) => thrice((hand) => {
    const o = {}; for (const v of [80, 130, top(car)]) { const lane = (s) => 6 * (1 - Math.cos(s / 90)), r = new Rig(car).at(v), z0 = r.p.pos.z, D = new Person(r, car, v, (s) => lane(s), z0, hand), a = r.run(20, () => { r.hold(v); D.step(); }), e = a.map((q) => q.x - lane(z0 - q.z)); o[`${v}: off the line m (rms)`] = Math.sqrt(mean(e.map((x) => x * x))); o[`${v}: worst m`] = Math.max(...e.map(Math.abs)); o[`${v}: presses / 10 s`] = D.presses / 2; o[`${v}: jerk of the nose deg/s2`] = deg(mean(a.slice(1).map((q, i) => Math.abs(q.yaw - a[i].yaw) / DT))); } return o;
  }),
  /** Round and round with the key held; how much more lock more g needs. */
  corner(car) {
    const o = {}; for (const v of [...SPEEDS(car)]) { const r = new Rig(car).at(v), a = r.run(4, () => { r.hold(v); r.steer(1); }).slice(90); o[`${v}: g`] = mean(a.map((q) => (q.v * Math.abs(q.yaw)) / G)); o[`${v}: slips deg`] = deg(mean(a.map((q) => q.beta))); o[`${v}: squeal 0..1`] = mean(a.map((q) => q.squeal)); o[`${v}: speed kept %`] = (a.at(-1).v * 360) / v; if (v === 80) o['80: leans deg'] = deg(mean(a.map((q) => Math.abs(q.roll)))); }
    const pts = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8].map((x) => { const r = new Rig(car).at(80), a = r.run(3, () => { r.hold(80); r.stick(x); }).slice(120), y = mean(a.map((q) => q.yaw)), v = mean(a.map((q) => q.v)), L = r.p.az[2] - r.p.az[0]; return [(y * v) / G, deg(mean(a.map((q) => q.wheel)) - (L * y) / v)]; }).filter((q) => q[0] < 0.9);
    const mx = mean(pts.map((q) => q[0])), my = mean(pts.map((q) => q[1])); { const r = new Rig(car).at(18); r.run(1.5, () => { r.hold(18); r.steer(1); }); const a = r.run(1.5, () => { r.hold(18); r.steer(1); }); o['turning circle at 18 km/h m'] = 2 * mean(a.map((q) => q.v / Math.abs(q.yaw))); } o['understeer deg/g'] = pts.reduce((s, q) => s + (q[0] - mx) * (q[1] - my), 0) / pts.reduce((s, q) => s + (q[0] - mx) ** 2, 0); return o;
  },
  /** In a bend at 80, the stick at 0.8 or the key held: lift, floor it, brake; what that does 0.2 .. 0.6 s later to the sideways force and to the tail (+ steps out). */
  bend(car) {
    const o = {}; for (const [dev, turn] of [['key', (r) => r.steer(1)], ['pad', (r) => r.stick(0.8)]]) for (const [name, f] of [['lift', (r) => { r.key('KeyW', false); }], ['power', (r) => { r.key('KeyW', true); }], ['brake', (r) => { r.key('KeyW', false); r.key('KeyS', true); }]]) {
      const r = new Rig(car).at(80), a = r.run(1.8, () => { r.hold(80); turn(r); }).slice(-30), g0 = mean(a.map((q) => (q.yaw * q.v) / G)), b0 = mean(a.map((q) => q.beta)), b = r.run(1, () => { turn(r); f(r); }), e = b.slice(12, 36);
      o[`${dev} ${name}: side g %`] = (mean(e.map((q) => (q.yaw * q.v) / G)) / g0 - 1) * 100; o[`${dev} ${name}: tail deg`] = deg(b.slice(0, 40).reduce((m, q) => (Math.abs(q.beta - b0) > Math.abs(m) ? q.beta - b0 : m), 0)); if (name === 'brake') o[`${dev} brake: slows g`] = (b[5].v - b[35].v) / G / 0.5;
    } return o;
  },
  /** One key, then the other: how long until the nose goes the other way, and how far the tail swings. */
  flick(car) {
    const o = {}; for (const v of [80, 130]) { const r = new Rig(car).at(v); r.run(0.7, () => { r.hold(v); r.steer(1); }); const a = r.run(0.9, () => { r.hold(v); r.steer(-1); }), ss = mean(a.slice(40).map((q) => q.yaw)); o[`${v}: nose comes back s`] = a.find((q) => q.yaw < 0)?.t ?? 9; o[`${v}: to 90% the other way s`] = a.find((q) => q.yaw <= 0.9 * ss)?.t ?? 9; o[`${v}: overshoot %`] = (Math.min(...a.map((q) => q.yaw)) / ss - 1) * 100; o[`${v}: tail deg`] = deg(Math.max(...a.map((q) => Math.abs(q.beta)))); } return o;
  },
  /** Handbrake, then the throttle: a slide on keys, and out of it. */
  drift(car) {
    const o = {}, enter = (wet = 1) => { const r = new Rig(car, { wet }).at(70); r.key('KeyW', true); r.run(0.12, () => r.steer(1)); const a = r.run(0.45, () => { r.steer(1); r.key('Space', true); }); r.key('Space', false); return [r, a]; };
    { const [r, a] = enter(), v0 = 70, t = a.find((q) => deg(q.beta) > 12)?.t ?? 9, b = r.run(3, () => r.steer(1)), h = b.slice(60), B = h.map((q) => deg(q.beta)); o['to 12 deg s'] = t; o['nose swings in at deg/s'] = deg(Math.max(...a.map((q) => q.yaw))); o['held: angle deg'] = mean(B); o['held: from .. to deg'] = Math.max(...B) - Math.min(...B); o['held: km/h after 3 s'] = r.kmh; o['held: g'] = mean(h.map((q) => (Math.abs(q.yaw) * q.v) / G)); void v0;
      const c = r.run(3, () => r.steer(0)), last = c.findLastIndex((q) => Math.abs(deg(q.beta)) > 3 || Math.abs(q.yaw) > 0.12); o['let go: straight s'] = (last + 1) * DT; o['let go: swings over deg'] = Math.max(0, -deg(Math.min(...c.map((q) => q.beta)))); o['let go: turns on deg'] = Math.abs(deg(wrap(c.at(-1).h - b.at(-1).h))); }
    { const [r] = enter(); r.run(0.8, () => r.steer(1)); let over = false; const c = r.run(3, () => { if (deg(r.p.beta) < 6) over = true; r.steer(over ? 0 : -1); }), last = c.findLastIndex((q) => Math.abs(deg(q.beta)) > 3 || Math.abs(q.yaw) > 0.12); o['caught with the other key: straight s'] = (last + 1) * DT; o['caught: swings over deg'] = Math.max(0, -deg(Math.min(...c.map((q) => q.beta)))); }
    { const [r] = enter(); const c = r.run(4, (t) => { r.steer(t % 0.5 < 0.28 ? 1 : 0); }).slice(60), B = c.map((q) => deg(q.beta)); o['held with taps: angle deg'] = mean(B); o['with taps: from .. to deg'] = Math.max(...B) - Math.min(...B); }
    { const r = new Rig(car).at(45); const c = r.run(2, () => { r.steer(1); r.key('KeyW', true); }); o['power alone at 45: tail deg'] = Math.max(...c.map((q) => deg(q.beta))); }
    { const r = new Rig(car).at(70); r.key('KeyW', true); r.steer(1); r.key('Space', true); r.run(0.15); r.key('Space', false); const c = r.run(1.2, (s) => { if (s > 0.35) r.steer(0); }), l = c.findLastIndex((q) => Math.abs(deg(q.beta)) > 3); o['a dab of the handbrake: tail deg'] = Math.max(...c.map((q) => deg(q.beta))); o['a dab: straight s'] = (l + 1) * DT; }
    { const r = new Rig(car).at(120); r.key('KeyW', true); r.run(0.12, () => r.steer(1)); r.run(0.5, () => r.key('Space', true)); r.key('Space', false); const c = r.run(1, () => r.steer(1)), d = r.run(3, () => r.steer(0)), B = [...c, ...d].map((q) => Math.abs(deg(q.beta))), l = d.findLastIndex((q) => Math.abs(deg(q.beta)) > 3); o['at 120: tail at most deg'] = Math.max(...B); o['at 120: straight s'] = (l + 1) * DT; }
    { const [r] = enter(0.82); const c = r.run(2, () => { r.steer(1); }); o['wet: angle deg'] = mean(c.slice(60).map((q) => deg(q.beta))); const d = r.run(3, () => r.steer(0)), last = d.findLastIndex((q) => Math.abs(deg(q.beta)) > 3); o['wet: straight s'] = (last + 1) * DT; }
    return o;
  },
  line(car) {
    const o = {}, go = (w, q) => { const r = new Rig(car, { wet: w, city: q }); r.key('KeyW', true); let t = 0; while (r.kmh < 100 && t < 40) { r.frame(); t += DT; } return t; }, stop = (w, q) => { const r = new Rig(car, { wet: w, city: q }).at(100); r.key('KeyW', false); r.key('KeyS', true); const z = r.p.pos.z, v = r.p.speed; let worst = 0; while (r.p.forwardSpeed > 0.4 && r.t < 20) { r.frame(); worst = Math.max(worst, Math.abs(r.p.pitch)); } return [((z - r.p.pos.z) * (100 / 3.6) ** 2) / v ** 2, deg(worst)]; };
    o['0-100 s'] = go(1); const [d, n] = stop(1); o['100-0 m'] = d; o['nose dives deg'] = n; o['0-100 wet s'] = go(0.82); o['100-0 wet m'] = stop(0.82)[0]; { const r = new Rig(car, { city: lawn }); r.key('KeyW', true); let t = 0; while (r.kmh < 60 && t < 20) { r.frame(); t += DT; } o['0-60 grass s'] = t; } return o;
  },
  loose(car) {
    const o = {}; for (const [n, w, q] of [['wet', 0.82, flat], ['grass', 1, lawn]]) { const r = new Rig(car, { wet: w, city: q }).at(80), a = r.run(1.6, () => { r.hold(80); r.steer(1); }), ss = mean(a.slice(60, 90).map((s) => s.yaw)); o[`${n} 80: to 63% s`] = a.find((s) => s.yaw >= 0.63 * ss)?.t ?? 9; o[`${n} 80: side g`] = mean(sideG(a).slice(60)); o[`${n} 80: slips deg`] = Math.max(...a.map((s) => Math.abs(deg(s.beta)))); const b = r.run(2, () => { r.hold(80); r.steer(0); }), l = b.findLastIndex((s) => Math.abs(s.yaw) > 0.1 * ss); o[`${n} 80: straight after s`] = (l + 1) * DT; } return o;
  },
  /** Up a kerb at 6 degrees and 80; along it with two wheels up; at 25 degrees and 60; hands off the wheel. */
  kerb(car) {
    const o = {}; for (const [n, v, h] of [['6 deg at 80', 80, 6], ['25 deg at 60', 60, 25]]) { const a0 = (h * Math.PI) / 180, r = new Rig(car, { city: kerb((v / 3.6) * 0.8 * Math.sin(a0) + 1.5), heading: a0 }); r.at(v, a0); const s = r.p.speed, h0 = r.p.heading, a = r.run(2.2, () => { r.hold(v); }), hh = a.map((q) => deg(wrap(q.h - h0))); o[`${n}: turned off deg`] = hh.reduce((m, x) => (Math.abs(x) > Math.abs(m) ? x : m), 0); o[`${n}: nose jerks deg/s`] = deg(Math.max(...a.map((q) => Math.abs(q.yaw)))); o[`${n}: leans deg`] = deg(Math.max(...a.map((q) => Math.abs(q.roll)))); o[`${n}: speed kept %`] = (a.at(-1).v / s) * 100; } return o;
  },
  /** Into a wall at 8 degrees and 100, on the throttle, no answer for 0.4 s, then back to the lane by hand. */
  wall(car) {
    const h = (8 * Math.PI) / 180, r = new Rig(car, { city: city(() => [0, 1], 6), walls: true, heading: h, x: -4 }); r.at(100, h); r.key('KeyW', true); const o = {}; let t = 0; while (!r.hits && t < 4) { r.frame(); t += DT; } const v = r.p.speed, a = r.run(0.4), D = new Person(r, car, 100, () => 1), b = r.run(5, () => { r.key('KeyW', true); D.step(); }), all = [...a, ...b];
    o['speed 1 s later %'] = (all[60].v / v) * 100; o['nose jerks deg/s'] = deg(Math.max(...all.slice(0, 40).map((q) => Math.abs(q.yaw)))); o['nose from the wall after 0.4 s deg'] = -deg(a.at(-1).h); const l = b.findLastIndex((q) => Math.abs(q.x - 1) > 0.6); o['back in the lane s'] = 0.4 + (l + 1) * DT; o['frames on the wall'] = r.hits; o['past the lane m'] = Math.max(0, 1 - Math.min(...b.map((q) => q.x))); return o;
  },
  /** Off a crest at 100: how long until the body is quiet, and what the key held in the air does. */
  land(car) {
    const hill = (_x, z) => { const d = -z - 60; return [d < 0 ? 0 : d < 30 ? 2.2 * (d / 30) ** 2 : d < 31 ? 2.2 * (1 - (d - 30)) : 0, 1]; }, o = {}; const r = new Rig(car, { city: city(hill) }).at(100); let air = 0, down = -1, hop = 0; const a = []; r.run(6, () => { r.hold(100); if (r.p.airborne) { if (down < 0) air += DT; else hop += DT; } else if (air > 0.15 && down < 0) down = r.t; if (down > 0) a.push([r.t - down, r.p.pitch, r.p.pos.y, r.p.vel.y]); }); let last = 0; for (let i = 1; i < a.length; i++) if (Math.abs((a[i][1] - a[i - 1][1]) / DT) > 0.08 || Math.abs(a[i][3]) > 0.12) last = a[i][0];
    o['in the air s'] = air; o['in the air again s'] = hop; o['comes up by m'] = Math.max(...a.map((q) => q[2])); o['sinks m'] = -Math.min(...a.map((q) => q[2])); o['quiet after s'] = last; return o;
  },
  /** The chase camera (near): what the picture does. Degrees; + looks into the bend. */
  cam(car) {
    const o = {}; for (const v of [80, 130]) {
      const r = new Rig(car).at(v), cam = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 1000), cc = new ChaseCam(cam, r.city), d = new THREE.Vector3(), q = new THREE.Vector3(), rows = []; cc.mode = 0; const rec = (steer, s) => { for (let i = 0; i < s * 60; i++) { r.hold(v); r.steer(steer); r.frame(); cc.update(DT, r.p, false); cam.getWorldDirection(d); q.set(r.p.pos.x, r.p.pos.y + 0.6, r.p.pos.z).project(cam); const yaw = Math.atan2(d.x, -d.z), k = r.p.yawRate / Math.max(1, r.p.speed), w = 1.5 * r.p.speed, a = r.path, far = Math.abs(k) < 1e-5 ? [Math.sin(a) * w, -Math.cos(a) * w] : [(Math.cos(a) - Math.cos(a + k * w)) / k, -(Math.sin(a + k * w) - Math.sin(a)) / k], e = new THREE.Vector3(r.p.pos.x + far[0], r.p.pos.y + 0.3, r.p.pos.z + far[1]).project(cam); rows.push({ yaw, path: a, x: q.x, ahead: e.z < 1 ? e.x : 9, fov: cam.fov }); } };
      rec(0, 1.5); const n0 = rows.length; rec(1, 2); const n1 = rows.length; rec(0, 2); const steady = rows.slice(n1 - 30, n1), acc = rows.slice(3).map((w, i) => Math.abs(wrap(w.yaw - rows[i + 2].yaw) - wrap(rows[i + 2].yaw - rows[i + 1].yaw)) / DT / DT).slice(n0 - 10);
      o[`${v}: looks into the bend deg`] = deg(mean(steady.map((w) => wrap(w.yaw - w.path)))); o[`${v}: road 1.5 s ahead at (0 middle, 1 edge)`] = mean(steady.map((w) => w.ahead)); o[`${v}: car off the middle (1 = edge)`] = Math.max(...rows.map((w) => Math.abs(w.x))); { const w = rows.slice(1).map((q, i) => wrap(q.yaw - rows[i].yaw) / DT), W = mean(w.slice(n1 - 30, n1 - 1)); o[`${v}: picture turns at most x the bend's rate`] = Math.max(...w.slice(n0, n1)) / W; o[`${v}: and back by`] = -Math.min(...w.slice(n1)) / W; } o[`${v}: picture's turn jerks deg/s2`] = deg(Math.sqrt(mean(acc.map((x) => x * x)))); const l = rows.slice(n1).findLastIndex((w) => Math.abs(deg(wrap(w.yaw - w.path))) > 1); o[`${v}: straight again s`] = (l + 1) * DT; o[`${v}: lens deg (up-down)`] = rows[n0].fov;
    }
    { const r = new Rig(car).at(top(car)), cam = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 1000), cc = new ChaseCam(cam, r.city), d = new THREE.Vector3(), y = []; for (let i = 0; i < 240; i++) { r.hold(top(car)); r.frame(); cc.update(DT, r.p, false); cam.getWorldDirection(d); if (i > 90) y.push([deg(Math.atan2(d.x, -d.z)), deg(Math.asin(d.y))]); } const sd = (k) => { const m = mean(y.map((q) => q[k])); return Math.sqrt(mean(y.map((q) => (q[k] - m) ** 2))); }; o['fast: shakes deg (rms)'] = Math.hypot(sd(0), sd(1)); }
    { const r = new Rig(car).at(0), cam = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 1000), cc = new ChaseCam(cam, r.city), d = new THREE.Vector3(), off = []; r.key('KeyS', true); for (let i = 0; i < 300; i++) { r.steer(i > 120 && i < 210 ? 1 : 0); r.frame(); cc.update(DT, r.p, false); cam.getWorldDirection(d); off.push(Math.abs(deg(wrap(Math.atan2(d.x, -d.z) - r.p.heading)))); } o['reversing: km/h'] = -r.p.forwardSpeed * 3.6; o['reversing in a bend: picture off the car at most deg'] = Math.max(...off); o['reversing: straight again, off deg'] = off.at(-1); }
    return o;
  },
};
/** Somebody with a keyboard who knows the car: sees 0.15 s late, looks 0.9 s ahead, and when the car will miss the line presses for as long as that turn takes
 *  (give or take 12 ms of the hand), then waits 0.2 s to see what came of it. */
const LEARNT = new Map();
const learn = (car, kmh, wet) => { const n = `${car} ${kmh} ${wet}`; let l = LEARNT.get(n); if (!l) LEARNT.set(n, (l = [0, 3, 5, 8, 12, 18, 26].map((f) => { if (!f) return [0, 0]; const r = new Rig(car, { wet }).at(kmh), h = r.path; let i = 0; r.run(1, () => { r.hold(kmh); r.steer(i++ < f ? 1 : 0); }); return [f * DT, Math.abs(wrap(r.path - h))]; }))); return l; };
class Person {
  presses = 0; #seen = []; #dir = 0; #left = 0; #wait = 0; #n = 7;
  constructor(r, car, kmh, want, z0 = 0, hand = 7) { this.#n = hand; this.r = r; this.want = want; this.z0 = z0; const down = new Set(r.down), h = new Map(heard); this.hand = learn(car, kmh, 1); heard.clear(); for (const [k, v] of h) heard.set(k, v); r.down = down; }
  step() {
    const p = this.r.p; this.#seen.push([p.pos.x, (this.r.path + p.heading) / 2, this.z0 - p.pos.z]); const [x, h, s] = this.#seen[Math.max(0, this.#seen.length - 10)], v = p.speed, T = 0.9; this.#left -= DT; this.#wait -= DT;
    if (this.#dir && this.#left <= 1e-6) { this.#dir = 0; this.#wait = 0.2; }
    if (!this.#dir && this.#wait <= 1e-6) {
      const miss = this.want(s + v * T) - (x + v * T * Math.sin(h)), turn = Math.abs(miss) / (v * (T - 0.15)); if (Math.abs(miss) > 0.3) {
        const H = this.hand; let i = 1; while (i < H.length - 1 && H[i][1] < turn) i++; const k = Math.min(1.5, (turn - H[i - 1][1]) / Math.max(1e-6, H[i][1] - H[i - 1][1])), t = H[i - 1][0] + k * (H[i][0] - H[i - 1][0]);
        this.#n = (this.#n * 73 + 11) % 101; this.#dir = Math.sign(miss); this.#left = Math.max(0.034, t + 0.024 * (this.#n / 101 - 0.5)); this.presses++;
      }
    } this.r.steer(this.#dir);
  }
}

// ------------------------------------------------------------------ running it
if (arg('trace')) { const [c, v, s, on, len = 1.2] = arg('trace').split(','), r = new Rig(c, { city: on === 'grass' ? lawn : flat, wet: on === 'wet' ? 0.82 : 1 }).at(+v); const rows = r.run(+len, (t) => { r.hold(+v); r.steer(t < +s ? 1 : 0); }); console.log('t s | nose deg/s, path deg/s, tail deg, front wheels deg, side g, km/h'); rows.forEach((q, i) => { if (i % 2 === 0 && i > 1) { const a = rows[i - 2], w = Math.atan2(q.x - a.x, a.z - q.z), b = i > 3 ? rows[i - 4] : a, w0 = Math.atan2(a.x - b.x, b.z - a.z); console.log(q.t.toFixed(2), [deg(q.yaw), deg(w - w0) / (2 * DT), deg(q.beta), deg(q.wheel), ((w - w0) / (2 * DT) * q.v) / G, q.v * 3.6].map((x) => x.toFixed(2).padStart(8)).join('')); } }); process.exit(); }
const cars = arg('cars', 'altima,bmw,m5,mazda3,s3tuned').split(','), only = arg('only', Object.keys(M).join(',')).split(','), out = {}, old = arg('against') ? JSON.parse(fs.readFileSync(arg('against'), 'utf8')) : null;
for (const c of cars) { out[c] = {}; for (const k of only) out[c][k] = M[k](c); }
const num = (x) => (x === undefined || x === null ? '-' : Math.abs(x) >= 100 ? x.toFixed(0) : Math.abs(x) >= 10 ? x.toFixed(1) : x.toFixed(2)), W = old ? 15 : 9;
for (const k of only) { const names = Object.keys(out[cars[0]][k]).map((n) => n.replace(/\b160\b/, 'fast').replace(/\b180\b/, 'fast')); console.log(`\n${k.padEnd(46)}${cars.map((c) => c.padStart(W)).join('')}`); names.forEach((n, i) => console.log(`  ${n.padEnd(44)}${cars.map((c) => { const v = Object.entries(out[c][k])[i], b = old?.[c]?.[k]?.[v[0]]; return (old ? `${num(b)}>${num(v[1])}` : num(v[1])).padStart(W); }).join('')}`)); }
if (arg('json')) fs.writeFileSync(arg('json'), JSON.stringify(out, null, 1));
