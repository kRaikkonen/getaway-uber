// The way over the streets to the place the objective leads to, for the map. Looked up again once a second, or when the place changes.
import type { CityQuery, PlayerVehicle, V3 } from '../core/types.ts';
import { Router, type RouteOpts } from '../game/ai/astar.ts';
import { Path, RoadNet, newLoc, type Pt } from '../game/ai/roadnet.ts';

const STEP = 9, MAX = 420, WAY: RouteOpts = { limit: 900, rank: [3, 1.08, 1], wrongWay: false, uturn: 90, avoid: 1 };
const here = newLoc(), there = newLoc(), pt: Pt = { x: 0, z: 0, dx: 0, dz: 0 };

export class Way {
  /** x, z of point i .. n - 1, i being the first one ahead of the car. */
  readonly pts = new Float32Array(MAX * 2); n = 0; i = 0;
  private net: RoadNet; private router: Router; private path: Path; private wait = 0; private tx = NaN; private tz = NaN;
  constructor(city: CityQuery) { this.net = new RoadNet(city.graph); this.router = new Router(this.net); this.path = new Path(this.net); }
  update(dt: number, p: PlayerVehicle, to: V3 | null) {
    if (!to) { this.n = this.i = 0; this.tx = NaN; this.path.clear(); return; }
    if ((this.wait -= dt) <= 0 || to.x !== this.tx || to.z !== this.tz) { if (to.x !== this.tx || to.z !== this.tz) this.path.clear(); this.wait = 1; this.tx = to.x; this.tz = to.z; this.find(p, to); return; }
    const P = this.pts, d = (i: number) => (P[i * 2] - p.pos.x) ** 2 + (P[i * 2 + 1] - p.pos.z) ** 2; while (this.i < this.n - 1 && d(this.i + 1) <= d(this.i)) this.i++;   // what lies behind goes
  }
  private find(p: PlayerVehicle, to: V3) {
    const fx = Math.sin(p.heading), fz = -Math.cos(p.heading), net = this.net, P = this.pts; this.n = this.i = 0;
    net.locate(p.pos.x, p.pos.z, here, fx, fz); net.locate(to.x, to.z, there, 0, 0, 1); if (!this.router.route(this.path, here, fx, fz, there, WAY)) return;
    const L = this.path.left(); for (let s = 0; s < L && this.n < MAX - 1; s += STEP) { this.path.ahead(s, 0, pt); P[this.n * 2] = pt.x; P[this.n++ * 2 + 1] = pt.z; }
    if (this.n && Math.hypot(P[this.n * 2 - 2] - to.x, P[this.n * 2 - 1] - to.z) < 80) { P[this.n * 2] = to.x; P[this.n++ * 2 + 1] = to.z; }
  }
}
