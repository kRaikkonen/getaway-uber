// All cars against the city and against each other: oriented boxes in plan, impulses with restitution and friction at the contact.
import type { CarBody, CityQuery, Contact } from '../core/types.ts';
import { ArcadeCar } from './ai/arcadeCar.ts';

/** force: closing speed along the normal, m/s. n points from b (or the wall) towards a. */
export type HitFn = (a: CarBody, b: CarBody | null, force: number, nx: number, nz: number, x: number, z: number) => void;
const contacts: Contact[] = Array.from({ length: 4 }, () => ({ nx: 0, nz: 0, depth: 0, x: 0, z: 0 }));
const inertia = (c: CarBody) => (c.mass * (c.hl * c.hl + c.hw * c.hw)) / 3;
export const WALL = { e: 0.12, mu: 0.28 }, CARS = { e: 0.22, mu: 0.42 };

/** One body against the city, and the edge of the map. */
export function collideCity(c: CarBody, city: CityQuery, hit: HitFn) {
  const q = city as CityQuery & { forPlayer?: boolean; underground?: boolean; isBelow?: (x: number, y: number, z: number) => boolean }; q.forPlayer = !(c instanceof ArcadeCar); if (q.isBelow) q.underground = q.isBelow(c.pos.x, c.pos.y - 0.4, c.pos.z);      // some solids are only for the car a person drives, not for those the game drives (cityQuery.ts)
  const n = city.collide(c.pos.x, c.pos.z, c.heading, c.hl, c.hw, contacts); q.forPlayer = q.underground = false; let px = 0, pz = 0;
  for (let i = 0; i < n; i++) {
    const q = contacts[i], d = q.depth - (px * q.nx + pz * q.nz); if (d <= 0) continue;
    const step = Math.min(d, 1.2) + 0.005; px += q.nx * step; pz += q.nz * step; c.push(q.nx * step, q.nz * step); bounce(c, q.nx, q.nz, q.x - c.pos.x, q.z - c.pos.z, q.x, q.z, hit);
  }
  const b = city.bounds, r = 3;
  if (c.pos.x < b.x0 + r) edge(c, 1, 0, b.x0 + r - c.pos.x, hit); else if (c.pos.x > b.x1 - r) edge(c, -1, 0, c.pos.x - b.x1 + r, hit);
  if (c.pos.z < b.z0 + r) edge(c, 0, 1, b.z0 + r - c.pos.z, hit); else if (c.pos.z > b.z1 - r) edge(c, 0, -1, c.pos.z - b.z1 + r, hit);
}
function edge(c: CarBody, nx: number, nz: number, d: number, hit: HitFn) { c.push(nx * d, nz * d); bounce(c, nx, nz, -nx * c.hw, -nz * c.hw, c.pos.x, c.pos.z, hit); }
function bounce(c: CarBody, nx: number, nz: number, rx: number, rz: number, x: number, z: number, hit: HitFn) {
  const vx = c.vel.x - c.yawRate * rz, vz = c.vel.z + c.yawRate * rx, vn = vx * nx + vz * nz; if (vn >= 0) return;
  const I = inertia(c), k = rx * nz - rz * nx, jn = (-(1 + (vn < -3 ? WALL.e : 0)) * vn) / (1 / c.mass + (k * k) / I);
  const tx = -nz, tz = nx, vt = vx * tx + vz * tz, kt = rx * tz - rz * tx; let jt = -vt / (1 / c.mass + (kt * kt) / I); const m = WALL.mu * jn; jt = jt > m ? m : jt < -m ? -m : jt;
  c.impulse(nx * jn + tx * jt, nz * jn + tz * jt, rx, rz); if (vn < -1.2) hit(c, null, -vn, nx, nz, x, z);
}

// --- car against car
let sx = 0, sz = 0, sn = 0;
/** Corners of a inside b, summed into the contact point. */
function corners(a: CarBody, b: CarBody) {
  const fx = Math.sin(a.heading), fz = -Math.cos(a.heading), gx = Math.sin(b.heading), gz = -Math.cos(b.heading);
  for (let i = 0; i < 4; i++) {
    const l = i & 1 ? a.hl : -a.hl, w = i & 2 ? a.hw : -a.hw, x = a.pos.x + fx * l - fz * w, z = a.pos.z + fz * l + fx * w, dx = x - b.pos.x, dz = z - b.pos.z;
    if (Math.abs(dx * gx + dz * gz) <= b.hl + 0.05 && Math.abs(-dx * gz + dz * gx) <= b.hw + 0.05) { sx += x; sz += z; sn++; }
  }
}
export function collidePair(a: CarBody, b: CarBody, hit: HitFn): boolean {
  const dx = a.pos.x - b.pos.x, dz = a.pos.z - b.pos.z, R = a.hl + b.hl + 0.4; if (dx > R || dx < -R || dz > R || dz < -R || dx * dx + dz * dz > R * R) return false;
  if (Math.abs(a.pos.y - b.pos.y) > a.hh + b.hh + 0.5) return false;
  const ax = Math.sin(a.heading), az = -Math.cos(a.heading), bx = Math.sin(b.heading), bz = -Math.cos(b.heading), c = Math.abs(ax * bx + az * bz), s = Math.abs(ax * bz - az * bx);
  let best = 1e9, nx = 0, nz = 0;
  for (let i = 0; i < 4; i++) {
    const ux = i === 0 ? ax : i === 1 ? -az : i === 2 ? bx : -bz, uz = i === 0 ? az : i === 1 ? ax : i === 2 ? bz : bx, p = dx * ux + dz * uz;
    const ra = i === 0 ? a.hl : i === 1 ? a.hw : i === 2 ? a.hl * c + a.hw * s : a.hl * s + a.hw * c, rb = i === 2 ? b.hl : i === 3 ? b.hw : i === 0 ? b.hl * c + b.hw * s : b.hl * s + b.hw * c, d = ra + rb - Math.abs(p);
    if (d <= 0) return false; if (d < best) { best = d; const g = p < 0 ? -1 : 1; nx = ux * g; nz = uz * g; }
  }
  sx = sz = sn = 0; corners(a, b); corners(b, a); const x = sn ? sx / sn : (a.pos.x + b.pos.x) / 2, z = sn ? sz / sn : (a.pos.z + b.pos.z) / 2;
  const share = b.mass / (a.mass + b.mass), out = Math.min(best, 0.8) + 0.004; a.push(nx * out * share, nz * out * share); b.push(-nx * out * (1 - share), -nz * out * (1 - share));
  const rx = x - a.pos.x, rz = z - a.pos.z, qx = x - b.pos.x, qz = z - b.pos.z;
  const vx = a.vel.x - a.yawRate * rz - b.vel.x + b.yawRate * qz, vz = a.vel.z + a.yawRate * rx - b.vel.z - b.yawRate * qx, vn = vx * nx + vz * nz; if (vn >= 0) return true;
  const Ia = inertia(a), Ib = inertia(b), im = 1 / a.mass + 1 / b.mass, k = rx * nz - rz * nx, l = qx * nz - qz * nx, jn = (-(1 + (vn < -2 ? CARS.e : 0)) * vn) / (im + (k * k) / Ia + (l * l) / Ib);
  const tx = -nz, tz = nx, vt = vx * tx + vz * tz, kt = rx * tz - rz * tx, lt = qx * tz - qz * tx; let jt = -vt / (im + (kt * kt) / Ia + (lt * lt) / Ib); const m = CARS.mu * jn; jt = jt > m ? m : jt < -m ? -m : jt;
  const jx = nx * jn + tx * jt, jz = nz * jn + tz * jt; a.impulse(jx, jz, rx, rz); b.impulse(-jx, -jz, qx, qz);
  if (vn < -0.8) hit(a, b, -vn, nx, nz, x, z);
  return true;
}
