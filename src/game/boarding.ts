// Getting in and out. Whoever waits stands on the pavement, runs to the nearer rear door of the car that stops for them, pulls it open and
// drops into the seat; at the end of the ride they climb out on the pavement's side and walk off. Rules only: src/render/people.ts draws them.
import type { CarBody, CityQuery, Poi } from '../core/types.ts';

const RUN = 6.4, WALK = 1.9, /** seconds: the door swings, then the body goes in */ DOOR = 0.24, IN = 0.5;
/** slower than this and one can get in (m/s) */
export const STILL = 3;
export type Doing = 'wait' | 'run' | 'in' | 'out' | 'leave';
export interface Person {
  id: number; legal: boolean; seed: number; x: number; y: number; z: number; /** where they look, like a car's */ heading: number; home: { x: number; z: number };
  doing: Doing; /** seconds of getting in or out, or of leaving */ t: number; /** m/s over the ground now */ pace: number; /** 0 on their feet .. 1 in the seat */ seated: number;
  car: CarBody | null; side: 0 | 1; /** how far it was to the door when they set off */ from: number; /** somebody stopped for them this frame */ called: boolean;
}

/** On the pavement behind a kerbside place, clear of walls. */
export function kerb(city: CityQuery, q: Poi): { x: number; z: number } {
  const n = city.nearestRoad(q.x, q.z, 30); if (!n) return { x: q.x, z: q.z };
  let dx = q.x - n.x, dz = q.z - n.z, l = Math.hypot(dx, dz); if (l < 0.3) { dx = Math.cos(n.heading); dz = Math.sin(n.heading); l = 1; } dx /= l; dz /= l;
  for (const e of [1.7, 1, 2.6, 0.4]) { const d = Math.max(n.width / 2 + e, 0), x = n.x + dx * d, z = n.z + dz * d; if (Math.hypot(x - q.x, z - q.z) < 9 && !city.blocked(x, z, 0.4)) return { x, z }; }
  return { x: q.x, z: q.z };
}
export function waiting(id: number, legal: boolean, seed: number, city: CityQuery, q: Poi): Person {
  const home = kerb(city, q), n = city.nearestRoad(q.x, q.z, 30), heading = n ? Math.atan2(n.x - home.x, home.z - n.z) : q.heading;
  return { id, legal, seed, x: home.x, y: city.height(home.x, home.z), z: home.z, heading, home, doing: 'wait', t: 0, pace: 0, seated: 0, car: null, side: 1, from: 1, called: false };
}
const turn = (p: Person, dx: number, dz: number, dt: number) => { let a = Math.atan2(dx, -dz) - p.heading; a -= Math.round(a / (2 * Math.PI)) * 2 * Math.PI; p.heading += a * Math.min(1, dt * 12); };
/** A place in the car's frame: x to the right, z to the rear. */
const spot = (c: CarBody, x: number, z: number) => { const s = Math.sin(c.heading), k = Math.cos(c.heading); return { x: c.pos.x + k * x - s * z, z: c.pos.z + s * x + k * z }; };
const DOORZ = 0.62, OUT = 0.45;

/** Runs for the rear door of car c, moving at v; how far along they are: 0 .. 1 = in the seat. */
export function board(p: Person, c: CarBody, v: number, dt: number, city: CityQuery): number {
  if (p.car && p.car !== c && p.doing === 'in') return 0; p.called = true;
  const s = Math.sin(c.heading), k = Math.cos(c.heading), dx = p.x - c.pos.x, dz = p.z - c.pos.z, lx = dx * k + dz * s, lz = -dx * s + dz * k;
  if (p.car !== c || p.doing === 'wait') { p.car = c; p.doing = 'run'; p.side = lx >= 0 ? 1 : 0; p.from = Math.max(1, Math.hypot(Math.abs(lx) - c.hw - OUT, lz - DOORZ)); p.t = 0; }
  const e = p.side ? 1 : -1;
  if (p.doing === 'in') {
    if (v > STILL + 1.5 && p.t < DOOR) { p.doing = 'run'; p.t = 0; p.seated = 0; return 0.4; }
    p.t += dt; const u = Math.min(1, Math.max(0, (p.t - DOOR) / IN)), q = spot(c, e * (c.hw + OUT + (-0.62 - OUT) * u), DOORZ - 0.12 * u); p.x = q.x; p.z = q.z; p.y = c.pos.y; p.seated = u; p.pace = 0;
    p.heading = c.heading - e * (Math.PI / 2) * (1 - u); return Math.min(1, 0.5 + (0.5 * p.t) / (DOOR + IN));
  }
  if (Math.abs(lx) > c.hw + 0.7 && lx * e < 0) p.side = lx >= 0 ? 1 : 0;      // the car came to stand on their other side
  // round the bonnet or the boot, never through it
  const across = lx * e < c.hw + 0.25, tx = e * (c.hw + OUT), tz = across && Math.abs(lz) > 0.9 ? Math.sign(lz) * Math.max(Math.abs(lz), c.hl + 0.4) : DOORZ, q = spot(c, tx, tz), gx = q.x - p.x, gz = q.z - p.z, d = Math.hypot(gx, gz), go = Math.min(d, RUN * dt), left = Math.hypot(lx - e * (c.hw + OUT), lz - DOORZ);
  if (d > 1e-4) { p.x += (gx / d) * go; p.z += (gz / d) * go; } p.y = city.height(p.x, p.z); p.pace += (Math.min(RUN, d / Math.max(dt, 1e-3)) - p.pace) * Math.min(1, dt * 14);
  if (d > 0.25) turn(p, gx, gz, dt); else turn(p, -e * k, -e * s, dt);
  if (left < 0.3 && v < STILL) { p.doing = 'in'; p.t = 0; } return 0.5 * Math.min(1, Math.max(0, 1 - left / p.from));
}
/** Out of the car, on the side of the place they wanted. */
export function alight(p: Person, c: CarBody, city: CityQuery, q: Poi) {
  p.home = kerb(city, q); const s = Math.sin(c.heading), k = Math.cos(c.heading); p.side = (p.home.x - c.pos.x) * k + (p.home.z - c.pos.z) * s >= 0 ? 1 : 0; p.car = c; p.doing = 'out'; p.t = 0; p.seated = 1; p.pace = 0;
}
/** What nobody else decides: walking back when the car has gone, climbing out, walking off. False: gone from sight. */
export function live(p: Person, dt: number, city: CityQuery): boolean {
  if (p.doing === 'out') {
    const c = p.car!, e = p.side ? 1 : -1, u = Math.min(1, Math.max(0, ((p.t += dt) - DOOR) / IN)), q = spot(c, e * (c.hw + OUT - (0.62 + OUT) * (1 - u)), DOORZ); p.x = q.x; p.z = q.z; p.y = c.pos.y; p.seated = 1 - u; p.heading = c.heading + e * (Math.PI / 2) * u;
    if (u >= 1) { p.doing = 'leave'; p.t = 0; } return true;
  }
  if (p.doing === 'leave') { p.t += dt; if (p.t > 0.5) p.car = null; const dx = p.home.x - p.x, dz = p.home.z - p.z, d = Math.hypot(dx, dz), v = p.legal ? WALK : RUN * 0.8; if (d > 0.4) step(p, dx / d, dz / d, v, dt); else { p.home.x += Math.sin(p.heading) * 6; p.home.z -= Math.cos(p.heading) * 6; if (city.blocked(p.home.x, p.home.z, 0.4)) { p.home.x = p.x; p.home.z = p.z; p.pace = 0; } } p.y = city.height(p.x, p.z); return p.t < (p.legal ? 9 : 6); }
  if (p.called) { p.called = false; return true; }
  if (p.doing !== 'wait') { p.doing = 'wait'; p.car = null; p.seated = 0; p.t = 0; }
  const dx = p.home.x - p.x, dz = p.home.z - p.z, d = Math.hypot(dx, dz); if (d > 0.3) { step(p, dx / d, dz / d, WALK, dt); p.y = city.height(p.x, p.z); } else p.pace *= Math.max(0, 1 - dt * 8); return true;
}
function step(p: Person, ux: number, uz: number, v: number, dt: number) { p.x += ux * v * dt; p.z += uz * v * dt; p.pace += (v - p.pace) * Math.min(1, dt * 10); turn(p, ux, uz, dt); }
/** Which rear door of car c somebody holds open: [left, right], 0 or 1. */
export function doorsOf(list: Person[], c: CarBody, out: [number, number]) {
  out[0] = out[1] = 0; for (const p of list) if (p.car === c && (p.doing === 'in' || p.doing === 'out' || (p.doing === 'leave' && p.t < 0.3))) out[p.side] = 1; return out;
}
