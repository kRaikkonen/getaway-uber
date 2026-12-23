// What every AI sees.
import type { CarBody, CityQuery, GameEvents, SmokeCloud } from '../../core/types.ts';
import type { Bus } from '../../core/events.ts';
import type { Rng } from '../../core/math.ts';
import type { Router } from './astar.ts';
import type { RoadNet } from './roadnet.ts';

export interface World {
  city: CityQuery; net: RoadNet; router: Router; rng: Rng; events: Bus<GameEvents>;
  time: number; wet: number;
  player: CarBody; /** every car, the player first */ bodies: CarBody[]; smokes: SmokeCloud[];
  nextId: number;
}
/** Buildings or a smoke cloud in between. */
export function hiddenFrom(w: World, x0: number, z0: number, x1: number, z1: number): boolean {
  for (let i = 0; i < w.smokes.length; i++) {
    const s = w.smokes[i], dx = x1 - x0, dz = z1 - z0, l = dx * dx + dz * dz || 1, t = Math.min(1, Math.max(0, ((s.x - x0) * dx + (s.z - z0) * dz) / l)), ex = x0 + dx * t - s.x, ez = z0 + dz * t - s.z;
    if (ex * ex + ez * ez < s.r * s.r * 0.7) return true;
  }
  return w.city.sightBlocked(x0, z0, x1, z1);
}
/** A car appearing at x, z would be noticed. */
export function wouldBeSeen(w: World, x: number, z: number): boolean {
  const p = w.player, dx = x - p.pos.x, dz = z - p.pos.z, d = Math.hypot(dx, dz); if (d < 75) return true; if (d > 420) return false;
  const ahead = (dx * Math.sin(p.heading) - dz * Math.cos(p.heading)) / d;
  if (ahead < 0 && d > 190) return false;
  // both edges of the car, not only its middle
  const qx = (-dz / d) * 3.5, qz = (dx / d) * 3.5; return !w.city.sightBlocked(p.pos.x, p.pos.z, x + qx, z + qz) || !w.city.sightBlocked(p.pos.x, p.pos.z, x - qx, z - qz);
}
/** No car within r. */
export function free(w: World, x: number, z: number, r: number): boolean { for (const b of w.bodies) { const dx = b.pos.x - x, dz = b.pos.z - z; if (dx * dx + dz * dz < r * r) return false; } return true; }
