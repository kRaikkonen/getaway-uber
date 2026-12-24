// node --test --experimental-strip-types src/vehicle/playerCar.test.ts     (PRINT=1 for the table)
// @ts-nocheck: Node types are not installed here
import { MORE } from './more.ts';
import test from 'node:test';
import assert from 'node:assert/strict';
import type { CarModel, CityQuery, Controls, Ground, VehicleMods } from '../core/types.ts';
import { PlayerCar } from './playerCar.ts';
import { CHARACTER } from './carSpecs.ts';

type Shape = (x: number, z: number) => [number, number];     // height, surface
const city = (shape: Shape): CityQuery => ({
  ground(x: number, z: number, _y: number, o: Ground) { const [y, s] = shape(x, z), e = 0.05, dx = (shape(x + e, z)[0] - shape(x - e, z)[0]) / (2 * e), dz = (shape(x, z + e)[0] - shape(x, z - e)[0]) / (2 * e), l = Math.hypot(dx, 1, dz); o.y = y; o.nx = -dx / l; o.ny = 1 / l; o.nz = -dz / l; o.surface = s as any; return o; },
}) as any;
const flat = city(() => [0, 1]), DT = 1 / 60;
const NEUTRAL: VehicleMods = { maxSpeedMult: 1, torqueMult: 1, gripMult: 1, steerBias: 0, brakeMult: 1, engineEnabled: true, nitroActive: false };
const press = { smoke: false, engine: false, camera: false, impound: false, refuel: false, tow: false, stash: false, horn: false, pause: false, crank: false };
const C = (throttle = 0, steer = 0, brake = 0, handbrake = 0): Controls => ({ throttle, steer, brake, handbrake, nitro: false, press });
const make = (m: CarModel, q = flat) => { const p = new PlayerCar(q); p.setModel(m, 0, ''); p.place(0, 0, 0); return p; };
const runTo = (p: PlayerCar, kmh: number) => { let t = 0; while (p.forwardSpeed * 3.6 < kmh && t < 90) { p.step(DT, C(1), NEUTRAL); t += DT; } return t; };
const deg = (r: number) => (r * 180) / Math.PI, turned = (h: number) => Math.abs(deg(Math.atan2(Math.sin(h), Math.cos(h))));
const span = (m: string): number[] => T100[m] ?? [MORE[m].t100 * 0.78, MORE[m].t100 * 1.24];
const MODELS = Object.keys(CHARACTER) as CarModel[], T100: Record<CarModel, [number, number]> = { altima: [5.8, 8.6], bmw: [5, 7.6], s4: [4.4, 6.4], mazda3: [4.4, 6.4], s3: [3.8, 5.4], wrx: [3.4, 5.2], m5: [3.0, 4.6], a7l: [4.0, 5.9], a3rally: [2.4, 3.9] };
const rows: Record<string, unknown>[] = [];

/** 80 km/h, handbrake and full lock until the car points 82 degrees round, then throttle and hands off. */
function handbrakeTurn(m: CarModel, q = flat) {
  const p = make(m, q); runTo(p, 80); const x0 = p.pos.x, z0 = p.pos.z; let done = false, t = 0, maxB = 0, v90 = 0, t90 = 0, ahead = 0;
  while (t < 5) { const h = turned(p.heading), stage = done || h >= 82 ? 1 : 0; done ||= h >= 82; p.step(DT, stage ? C(1, 0) : C(0.6, 1, 0, 1), NEUTRAL); t += DT; maxB = Math.max(maxB, Math.abs(deg(p.beta))); const path = turned(Math.atan2(p.vel.x, -p.vel.z)); if (!v90 && path > 72) { v90 = p.speed * 3.6; t90 = t; ahead = z0 - p.pos.z; } }
  return { t90, v90, ahead, side: p.pos.x - x0, maxB, end: turned(p.heading), endBeta: Math.abs(deg(p.beta)), endV: p.speed * 3.6 };
}

for (const m of MODELS) {
  test(`${m}: sprint, top speed, brakes, turn`, () => {
    const p = make(m), t100 = runTo(p, 100); for (let t = 0; t < 70; t += DT) p.step(DT, C(1), NEUTRAL); const top = p.speed * 3.6;
    const q = make(m); runTo(q, 100); const z = q.pos.z; let tb = 0; while (q.forwardSpeed > 0.3 && tb < 9) { q.step(DT, C(0, 0, 1), NEUTRAL); tb += DT; } const stop = z - q.pos.z;
    const h = handbrakeTurn(m), corner = (() => { const c = make(m); runTo(c, 70); let g = 0; for (let t = 0; t < 2.5; t += DT) { c.step(DT, C(0.45, 1), NEUTRAL); if (t > 1) g = Math.max(g, c.speed * Math.abs(c.yawRate)); } return g / 9.81; })();
    rows.push({ car: m, '0-100 s': +t100.toFixed(2), 'top km/h': Math.round(top), 'stop 100-0 m': +stop.toFixed(1), 'corner g': +corner.toFixed(2), 'turn 90 s': +h.t90.toFixed(2), 'exit km/h': Math.round(h.v90), 'runs on m': +h.ahead.toFixed(1), 'max slide': Math.round(h.maxB), 'end heading': Math.round(h.end), 'end slide': +h.endBeta.toFixed(1) });
    assert.ok(t100 > span(m)[0] && t100 < span(m)[1], `0-100 in ${t100}`); assert.ok(Math.abs(top - CHARACTER[m].topKmh) < CHARACTER[m].topKmh * 0.03, `top ${top}`); assert.ok(stop > 22 && stop < 42, `stop ${stop}`);
    assert.ok(h.t90 > 0.5 && h.t90 < 2.6, `90 degrees in ${h.t90}`); assert.ok(h.v90 > 32, `exit speed ${h.v90}`); assert.ok(h.maxB > 16 && h.maxB < 75, `slide ${h.maxB}`); assert.ok(h.endBeta < 6, `did not catch itself: ${h.endBeta}`); assert.ok(h.end > 70 && h.end < 115, `heading ${h.end}`); assert.ok(h.ahead < 30, `ran on ${h.ahead}`);
  });
}
test('stable at 250 km/h: a jab of the wheel does not turn it round', () => {
  for (const m of ['wrx', 'a3rally'] as CarModel[]) { const p = make(m); runTo(p, 245); let max = 0; for (let t = 0; t < 4; t += DT) { p.step(DT, C(1, t < 0.5 ? 1 : t < 1 ? -1 : 0), NEUTRAL); max = Math.max(max, Math.abs(deg(p.beta)), Math.abs(deg(p.roll)) * 3); } assert.ok(max < 30, `${m} ${max}`); assert.ok(Math.abs(deg(p.beta)) < 1.5); }
});
test('a slide holds as long as it is asked for: steady angle, no spin, and ends when let go', () => {
  for (const [m, thr, hand] of [['bmw', 1, 0], ['wrx', 1, 0.15], ['s3', 1, 0.3]] as [CarModel, number, number][]) {
    const p = make(m); runTo(p, 65); for (let t = 0; t < 1.2; t += DT) p.step(DT, C(thr, 0.8, 0, t < 0.35 ? 1 : hand), NEUTRAL); let lo = 99, hi = 0; for (let t = 0; t < 4; t += DT) { p.step(DT, C(thr, 0.8, 0, hand), NEUTRAL); const b = deg(p.beta); lo = Math.min(lo, b); hi = Math.max(hi, b); }
    const v = p.speed * 3.6; for (let t = 0; t < 1.3; t += DT) p.step(DT, C(0.6), NEUTRAL); if (process.env.PRINT) console.log(`${m}: slide ${lo.toFixed(0)}..${hi.toFixed(0)} deg at ${v.toFixed(0)} km/h, after ${deg(p.beta).toFixed(1)}`); assert.ok(lo > 10 && hi < 60 && hi - lo < 16, `${m} ${lo}..${hi}`); assert.ok(v > 40, `${v}`); assert.ok(Math.abs(deg(p.beta)) < 5);
  }
});
test('kerbs at an angle, sideways and fast: stays on its wheels', () => {
  const kerb = city((x) => [x > 6 ? 0.16 : x > 5.8 ? (0.16 * (x - 5.8)) / 0.2 : 0, x > 6 ? 5 : 1]);
  for (const m of MODELS) for (const hand of [0, 1]) { const p = make(m, kerb); runTo(p, 90); p.place(-4, 0, 0.9); p.vel.x = 20; p.vel.z = -14; let worst = 0; for (let t = 0; t < 4; t += DT) { p.step(DT, C(0.5, t < 1.2 ? -1 : 0, 0, hand && t < 1 ? 1 : 0), NEUTRAL); worst = Math.max(worst, Math.abs(deg(p.roll)), Math.abs(deg(p.pitch))); } assert.ok(worst < 32, `${m} leaned ${worst}`); }
});
test('a crest at speed: flies with weight, lands and drives on', () => {
  const hill = city((_x, z) => { const d = -z - 120; return [d < 0 ? 0 : d < 30 ? 2.6 * (d / 30) ** 2 : d < 30.8 ? 2.6 * (1 - (d - 30) / 0.8) : 0, 1]; });
  for (const m of ['altima', 'wrx'] as CarModel[]) { const p = make(m, hill); let air = 0, tilt = 0; for (let t = 0; t < 14; t += DT) { p.step(DT, C(1), NEUTRAL); if (p.airborne) air += DT; tilt = Math.max(tilt, Math.abs(deg(p.pitch)), Math.abs(deg(p.roll))); } assert.ok(air > 0.35 && air < 2, `${m} air ${air}`); assert.ok(tilt < 30, `tilt ${tilt}`); assert.ok(p.speed > 25 && !p.airborne); }
});
test('hooks: nitro, puncture, stalled engine, bias, reverse', () => {
  const p = make('s3'); runTo(p, 100); const v = p.speed; for (let t = 0; t < 1; t += DT) p.step(DT, C(1), { ...NEUTRAL, nitroActive: true }); const q = make('s3'); runTo(q, 100); for (let t = 0; t < 1; t += DT) q.step(DT, C(1), NEUTRAL); assert.ok(p.speed - v > q.speed - v + 2.5, `nitro ${p.speed - q.speed}`);
  const s = make('s3'); runTo(s, 200); for (let t = 0; t < 14; t += DT) s.step(DT, C(1), { ...NEUTRAL, maxSpeedMult: 0.58, gripMult: 0.5 }); assert.ok(s.speed * 3.6 < 244 * 0.58 + 6, `flat tyre ${s.speed * 3.6}`);
  const e = make('s3'); runTo(e, 60); for (let t = 0; t < 3; t += DT) e.step(DT, C(1), { ...NEUTRAL, engineEnabled: false }); assert.ok(e.speed * 3.6 < 60);
  const b = make('s3'); runTo(b, 60); for (let t = 0; t < 2; t += DT) b.step(DT, C(0.4), { ...NEUTRAL, steerBias: 0.1 }); assert.ok(b.heading > 0.05);
  const r = make('altima'); for (let t = 0; t < 2.5; t += DT) r.step(DT, C(0, 0, 1), NEUTRAL); assert.ok(r.forwardSpeed < -5 && r.gear === -1, `reverse ${r.forwardSpeed}`); for (let t = 0; t < 3; t += DT) r.step(DT, C(1), NEUTRAL); assert.ok(r.forwardSpeed > 5);
  const h = make('s4'); for (let t = 0; t < 3; t += DT) h.step(DT, C(), NEUTRAL); assert.ok(Math.hypot(h.vel.x, h.vel.z) < 0.02 && Math.abs(h.pos.y) < 0.02, `rest ${h.pos.y}`);
});
test('loose ground: the AWD rally car loses less than the front driver', () => {
  const grass = city(() => [0, 4]), lose = (m: CarModel) => { const c = (q: CityQuery) => { const p = make(m, q); runTo(p, 60); let g = 0; for (let t = 0; t < 2; t += DT) { p.step(DT, C(0.4, 1), NEUTRAL); if (t > 1) g = Math.max(g, p.speed * Math.abs(p.yawRate)); } return g; }; return c(grass) / c(flat); };
  const a = lose('altima'), w = lose('wrx'); assert.ok(w > a + 0.08 && w < 1.02, `wrx keeps ${w.toFixed(2)}, altima ${a.toFixed(2)}`);
});
test('same result at 30, 60 and 120 fps; a step costs under a millisecond', () => {
  const end = (dt: number) => { const p = make('bmw'); for (let t = 0; t < 6 - 1e-9; t += dt) p.step(dt, C(1, t > 3 && t < 4 ? 0.6 : 0), NEUTRAL); return [p.pos.x, p.pos.z, p.heading]; }, a = end(1 / 30), b = end(1 / 60), c = end(1 / 120); assert.ok(Math.hypot(a[0] - c[0], a[1] - c[1]) < 6 && Math.hypot(b[0] - c[0], b[1] - c[1]) < 4, `${a} ${b} ${c}`);
  const p = make('wrx'); runTo(p, 60); const t0 = performance.now(); for (let i = 0; i < 3000; i++) p.step(DT, C(0.7, Math.sin(i / 60)), NEUTRAL); const ms = (performance.now() - t0) / 3000; if (process.env.PRINT) { console.table(rows); console.log('ms per 60 Hz step', ms.toFixed(3)); } assert.ok(ms < 1, `${ms} ms`);
});
