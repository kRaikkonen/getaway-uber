// What the driver feels, in g: a dot in a fine circle, and the greatest values so far. Off unless the settings ask for it.
import type { PlayerVehicle } from '../core/types.ts';
import { U, el, q } from './dom.ts';

/** Its canvas and the radius of 1.5 g, in pixels of the design. */
const S = 96, R = 31, FULL = 1.5, FONT = '"DIN Alternate", Bahnschrift, "Roboto Condensed", sans-serif';
export class GMeter {
  readonly root = el('<div class="gm"><canvas></canvas></div>');
  private cv = q(this.root, 'canvas') as HTMLCanvasElement; private c = this.cv.getContext('2d')!; private k = 0;
  private x = 0; private y = 0; private vx = NaN; private vz = 0; private settle = 1.5; private peak = [0, 0, 0, 0]; private trail: [number, number][] = []; private trailT = 0;
  reset() { this.x = this.y = 0; this.vx = NaN; this.settle = 1.5; this.peak.fill(0); this.trail.length = 0; }
  update(dt: number, p: PlayerVehicle) {
    if (dt <= 0) return; this.settle = Math.max(0, this.settle - dt);
    if (!Number.isNaN(this.vx)) {   // across (+ right) and along (+ under power)
      let ax = (p.vel.x - this.vx) / dt / 9.81, az = (p.vel.z - this.vz) / dt / 9.81; const m = Math.hypot(ax, az); if (m > 3) { ax *= 3 / m; az *= 3 / m; }
      const s = Math.sin(p.heading), c = Math.cos(p.heading), e = 2 ** (-dt / 0.08); this.x += (-(ax * c + az * s) - this.x) * (1 - e); this.y += (ax * s - az * c - this.y) * (1 - e);
    }
    this.vx = p.vel.x; this.vz = p.vel.z; const { x, y, peak: P } = this; if (!this.settle) { P[0] = Math.max(P[0], y); P[1] = Math.max(P[1], -y); P[2] = Math.max(P[2], -x); P[3] = Math.max(P[3], x); }
    if ((this.trailT -= dt) <= 0) { this.trailT = 0.05; this.trail.unshift([x, y]); if (this.trail.length > 12) this.trail.pop(); }
    const c = this.c, k = U * Math.min(3, devicePixelRatio || 1); if (k !== this.k) { this.k = k; this.cv.width = this.cv.height = Math.round(S * k); this.cv.style.width = this.cv.style.height = S * U + 'px'; }
    c.setTransform(k, 0, 0, k, (S / 2) * k, (S / 2) * k); c.clearRect(-S / 2, -S / 2, S, S); c.lineWidth = 0.8;
    for (const [r, a] of [[R, 0.55], [R * 2 / 3, 0.22], [R / 3, 0.22]]) { c.strokeStyle = `rgba(244,246,248,${a})`; c.beginPath(); c.arc(0, 0, r, 0, 7); c.stroke(); }
    c.strokeStyle = 'rgba(244,246,248,.22)'; c.beginPath(); c.moveTo(-R, 0); c.lineTo(R, 0); c.moveTo(0, -R); c.lineTo(0, R); c.stroke();
    const at = (g: [number, number]): [number, number] => { const m = Math.max(1, Math.hypot(g[0], g[1]) / FULL); return [(g[0] / m / FULL) * R, (-g[1] / m / FULL) * R]; };
    this.trail.forEach((g, i) => { const [a, b] = at(g); c.fillStyle = `rgba(41,204,255,${0.3 * (1 - i / 12)})`; c.beginPath(); c.arc(a, b, 1.3, 0, 7); c.fill(); }); const [a, b] = at([x, y]); c.fillStyle = '#29ccff'; c.beginPath(); c.arc(a, b, 2.8, 0, 7); c.fill();
    c.font = `600 8px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = 'rgba(244,246,248,.7)'; [[0, -R - 8], [0, R + 8], [-R - 10, 0], [R + 10, 0]].forEach(([u, w], i) => c.fillText((Math.floor(P[i] * 10) / 10).toFixed(1), u, w));
  }
}
