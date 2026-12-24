// What the police bolt onto a car, built here: an LED light bar on the roof, a push bar with its own flashers, pillar spotlights and
// aerials. Emission sits on the LED modules alone (kind `bar`: the shader flashes the cell named in par.x).
import { CarInfo, K, Mesh } from './carData';
import { FIT } from './liveries';

type C3 = [number, number, number];
const BLACK: C3 = [0.012, 0.012, 0.013], STEEL: C3 = [0.35, 0.35, 0.36], RED: C3 = [0.8, 0.012, 0.006], BLUE: C3 = [0.008, 0.05, 0.9], WHITE: C3 = [0.85, 0.85, 0.8];
/** Where the flashes come from, for halos and light on the road: x, y, z, cell (0 red 1 blue), car frame. */
export interface Flasher { x: number; y: number; z: number; cell: number }
export interface Gear { mesh: Mesh; flashers: Flasher[] }

export class Build {
  p: number[] = []; n: number[] = []; c: number[] = []; a: number[] = []; i: number[] = [];
  constructor(private q: number) {}
  v(x: number, y: number, z: number, nx: number, ny: number, nz: number, c: C3, metal: number, rough: number, kind: number, ao = 1) {
    this.p.push(x, y, z); this.n.push(nx, ny, nz); for (const k of c) this.c.push(Math.round(255 * Math.min(1, k) ** (1 / 2.2))); this.c.push(Math.round(255 * ao)); this.a.push(kind === K.bar ? metal : Math.round(metal * 255), Math.round(rough * 255), kind, 0); return this.p.length / 3 - 1;
  }
  quad(P: number[][], c: C3, metal: number, rough: number, kind: number, ao = 1) {
    const u = [0, 1, 2].map((k) => P[1][k] - P[0][k]), w = [0, 1, 2].map((k) => P[2][k] - P[0][k]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(n[0], n[1], n[2]) || 1;
    const b = P.map((q) => this.v(q[0], q[1], q[2], n[0] / l, n[1] / l, n[2] / l, c, metal, rough, kind, ao)); this.i.push(b[0], b[1], b[2], b[0], b[2], b[3]);
  }
  /** A box with bevelled edges all round (b: bevel, m). */
  box(x: number, y: number, z: number, w: number, h: number, d: number, c: C3, metal: number, rough: number, b = 0.006, kind: number = K.solid) {
    const X = w / 2, Y = h / 2, Z = d / 2, f = (s: number[][]) => this.quad(s.map((q) => [x + q[0], y + q[1], z + q[2]]), c, metal, rough, kind), x1 = X - b, y1 = Y - b, z1 = Z - b;
    f([[-x1, Y, z1], [x1, Y, z1], [x1, Y, -z1], [-x1, Y, -z1]]); f([[-x1, -Y, -z1], [x1, -Y, -z1], [x1, -Y, z1], [-x1, -Y, z1]]); f([[-x1, -y1, Z], [x1, -y1, Z], [x1, y1, Z], [-x1, y1, Z]]); f([[x1, -y1, -Z], [-x1, -y1, -Z], [-x1, y1, -Z], [x1, y1, -Z]]); f([[X, -y1, z1], [X, -y1, -z1], [X, y1, -z1], [X, y1, z1]]); f([[-X, -y1, -z1], [-X, -y1, z1], [-X, y1, z1], [-X, y1, -z1]]);
    f([[-x1, y1, Z], [x1, y1, Z], [x1, Y, z1], [-x1, Y, z1]]); f([[x1, y1, -Z], [-x1, y1, -Z], [-x1, Y, -z1], [x1, Y, -z1]]); f([[X, y1, z1], [X, y1, -z1], [x1, Y, -z1], [x1, Y, z1]]); f([[-X, y1, -z1], [-X, y1, z1], [-x1, Y, z1], [-x1, Y, -z1]]); f([[x1, -y1, Z], [X, -y1, z1], [X, y1, z1], [x1, y1, Z]]); f([[-X, -y1, z1], [-x1, -y1, Z], [-x1, y1, Z], [-X, y1, z1]]); f([[X, -y1, -z1], [x1, -y1, -Z], [x1, y1, -Z], [X, y1, -z1]]); f([[-x1, -y1, -Z], [-X, -y1, -z1], [-X, y1, -z1], [-x1, y1, -Z]]);
  }
  /** A tube along points. */
  tube(P: number[][], r: number, c: C3, metal: number, rough: number, seg = 8, cap = true) {
    let prev: number[] | null = null;
    P.forEach((q, k) => {
      const a = P[Math.max(0, k - 1)], b = P[Math.min(P.length - 1, k + 1)], t = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(t[0], t[1], t[2]); for (let j = 0; j < 3; j++) t[j] /= l; const up = Math.abs(t[0]) > 0.8 ? [0, 1, 0] : [1, 0, 0]; let u = [up[1] * t[2] - up[2] * t[1], up[2] * t[0] - up[0] * t[2], up[0] * t[1] - up[1] * t[0]]; const m = Math.hypot(u[0], u[1], u[2]); u = u.map((v) => v / m); const w = [t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0]];
      const ring = Array.from({ length: seg }, (_, i) => { const s = Math.sin((i / seg) * 6.2832), o = Math.cos((i / seg) * 6.2832), n = [0, 1, 2].map((j) => u[j] * o + w[j] * s); return this.v(q[0] + n[0] * r, q[1] + n[1] * r, q[2] + n[2] * r, n[0], n[1], n[2], c, metal, rough, K.solid); });
      if (prev) for (let i = 0; i < seg; i++) { const j = (i + 1) % seg; this.i.push(prev[i], prev[j], ring[j], prev[i], ring[j], ring[i]); }
      if (cap && (k === 0 || k === P.length - 1)) for (let i = 1; i < seg - 1; i++) k ? this.i.push(ring[0], ring[i], ring[i + 1]) : this.i.push(ring[0], ring[i + 1], ring[i]); prev = ring;
    });
  }
  mesh(): Mesh { const S = 32767 / this.q; return { pos: Int16Array.from(this.p, (v) => Math.round(v * S)), nrm: Int16Array.from(this.n, (v) => Math.round(v * 2047)), uv: new Uint16Array((this.p.length / 3) * 2).fill(400), col: Uint8Array.from(this.c), par: Uint8Array.from(this.a), idx: Uint32Array.from(this.i) }; }
}

/** q: the quantisation of the mesh it is joined to. far: a handful of boxes for the distance. roofAt: height of the roof over the bar. */
export function policeGear(model: string, info: CarInfo, q: number, roofY: number, opts: { bar: boolean; push: boolean; far?: boolean }): Gear {
  const b = new Build(q), fit = FIT[model], fl: Flasher[] = [], front = info.box[0][2], suv = model === 'explorerpd' || model === 'tahoepd';
  if (opts.bar) {
    const w = 2 * fit.roofW + 0.16, d = 0.27, h = 0.056, y = roofY + 0.062, z = fit.roof[0] + 0.42, n = opts.far ? 4 : 10, cw = (w - 0.05) / n;
    b.box(0, y - 0.024, z, w, 0.02, d, BLACK, 0, 0.5, 0.007); b.box(0, y + 0.036, z, w - 0.012, 0.014, d - 0.012, [0.004, 0.004, 0.005], 0, 0.05, 0.006);     // tray and smoked lid
    if (!opts.far) for (const s of [-1, 1]) { b.box(s * (w / 2 - 0.13), y - 0.05, z, 0.05, 0.05, 0.16, BLACK, 0, 0.5); b.box(s * (w / 2 - 0.02), y - 0.062, z, 0.05, 0.012, 0.1, STEEL, 0.9, 0.4); }
    for (let i = 0; i < n; i++) {
      const x = -w / 2 + 0.025 + (i + 0.5) * cw, mid = !opts.far && (i === 4 || i === 5), cell = mid ? 2 : x < 0 ? 0 : 1, c = mid ? WHITE : cell ? BLUE : RED, x0 = x - cw * 0.44, x1 = x + cw * 0.44, y0 = y - 0.012, y1 = y + 0.027;
      for (const s of [-1, 1]) {
        const zf = z + s * (d / 2 - 0.012), zi = zf - s * 0.018; if (opts.far) { b.quad(s < 0 ? [[x1, y0, zf], [x0, y0, zf], [x0, y1, zf], [x1, y1, zf]] : [[x0, y0, zf], [x1, y0, zf], [x1, y1, zf], [x0, y1, zf]], c, cell, 0.12, K.bar); continue; }
        // a module: a chromed trough round a strip of LEDs
        const Q = (a: number, c0: number, e: number, g: number, zz: number, col: C3, mt: number, rg: number, kd: number) => b.quad(s < 0 ? [[e, c0, zz], [a, c0, zz], [a, g, zz], [e, g, zz]] : [[a, c0, zz], [e, c0, zz], [e, g, zz], [a, g, zz]], col, mt, rg, kd);
        Q(x0, y0, x1, y1, zi, STEEL, 0.95, 0.18, K.solid); const rear = s > 0 && mid ? 2 : cell; for (let k = 0; k < 3; k++) { const a = x0 + ((x1 - x0) * (k + 0.14)) / 3, e = x0 + ((x1 - x0) * (k + 0.86)) / 3; Q(a, y - 0.001, e, y + 0.016, zi + s * 0.004, c, rear, 0.15, K.bar); }
      }
    }
    for (const s of [-1, 1]) { const x = s * (w / 2 - 0.004), c = s < 0 ? RED : BLUE; b.quad(s < 0 ? [[x, y - 0.01, z - d * 0.4], [x, y - 0.01, z + d * 0.4], [x, y + 0.026, z + d * 0.4], [x, y + 0.026, z - d * 0.4]] : [[x, y - 0.01, z + d * 0.4], [x, y - 0.01, z - d * 0.4], [x, y + 0.026, z - d * 0.4], [x, y + 0.026, z + d * 0.4]], c, s < 0 ? 0 : 1, 0.12, K.bar); }
    fl.push({ x: -w * 0.32, y: y + 0.01, z, cell: 0 }, { x: w * 0.32, y: y + 0.01, z, cell: 1 }); void h;
    if (!opts.far) {
      for (const x of [-0.3, 0.12]) b.tube([[x, roofY - 0.02, fit.roof[1] - 0.12], [x, roofY + 0.34, fit.roof[1] - 0.04]], 0.0032, BLACK, 0, 0.6, 5);
      // pillar spotlights
      for (const s of [-1, 1]) { const x = s * (fit.roofW + (suv ? 0.27 : 0.22)), y2 = fit.belt + 0.13, z2 = -0.86 * (suv ? 1.16 : 1); b.tube([[x, y2, z2 - 0.06], [x, y2, z2 + 0.02], [x, y2, z2 + 0.055]], 0.058, [0.5, 0.5, 0.5], 1, 0.12, 12); b.tube([[x, y2, z2 - 0.064], [x, y2, z2 - 0.061]], 0.049, [0.6, 0.6, 0.58], 0.6, 0.08, 12); b.tube([[x, y2 - 0.05, z2], [x - s * 0.1, y2 - 0.13, z2 + 0.05]], 0.012, BLACK, 0.2, 0.4, 6); }
    }
  }
  if (opts.push) {
    const y0 = suv ? 0.42 : 0.3, y1 = suv ? 0.98 : 0.74, z = front - 0.085, X = suv ? 0.42 : 0.36, r = 0.024, seg = opts.far ? 4 : 8, S: C3 = [0.02, 0.02, 0.021];
    for (const s of [-1, 1]) {
      // steel uprights leaning back at the top, wings round the lamps
      b.box(s * X, (y0 + y1) / 2, z + 0.008, 0.05, y1 - y0, 0.042, S, 0.35, 0.42, 0.008); if (opts.far) continue; b.box(s * X, y0 + 0.09, z + 0.11, 0.032, 0.09, 0.18, S, 0.35, 0.5); b.box(s * X, y1 - 0.14, z + 0.11, 0.032, 0.06, 0.18, S, 0.35, 0.5);
      b.box(s * X, (y0 + y1) / 2, z - 0.016, 0.034, y1 - y0 - 0.05, 0.012, [0.014, 0.014, 0.014], 0, 0.85, 0.004);                                    // rubber
      const xo = suv ? 0.88 : 0.76, xm = X + 0.05; b.tube([[s * xm, y1 - 0.06, z + 0.012], [s * (xo - 0.12), y1 - 0.07, z + 0.05], [s * xo, y1 - 0.13, z + 0.16], [s * (xo - 0.01), (y0 + y1) / 2 - 0.02, z + 0.17], [s * (xo - 0.15), y0 + 0.1, z + 0.06], [s * xm, y0 + 0.1, z + 0.012]], 0.017, S, 0.35, 0.4, seg);
    }
    b.tube([[-X, y1 - 0.045, z], [X, y1 - 0.045, z]], r, S, 0.35, 0.4, seg); b.tube([[-X, y0 + 0.06, z], [X, y0 + 0.06, z]], r, S, 0.35, 0.4, seg); if (!opts.far) b.tube([[-X, (y0 + y1) / 2, z], [X, (y0 + y1) / 2, z]], 0.016, S, 0.35, 0.4, seg);
    if (opts.bar) for (const s of [-1, 1]) { const x = s * 0.15, y = y1 - 0.105, c = s < 0 ? RED : BLUE; b.box(x, y, z - 0.012, 0.15, 0.036, 0.03, BLACK, 0, 0.4); b.quad([[x + 0.066, y - 0.011, z - 0.0285], [x - 0.066, y - 0.011, z - 0.0285], [x - 0.066, y + 0.011, z - 0.0285], [x + 0.066, y + 0.011, z - 0.0285]], c, s < 0 ? 0 : 1, 0.15, K.bar); fl.push({ x, y, z: z - 0.04, cell: s < 0 ? 0 : 1 }); }
  }
  return { mesh: b.mesh(), flashers: fl };
}
/** Height of the car's skin at (0, z) under the bar. */
export function roofHeight(m: Mesh, q: number, z: number) { const k = q / 32767; let y = 0; for (let i = 0; i < m.pos.length; i += 3) if (Math.abs(m.pos[i] * k) < 0.5 && Math.abs(m.pos[i + 2] * k - z) < 0.22) y = Math.max(y, m.pos[i + 1] * k); return y; }
export const wearsBar = (livery: string) => livery === 'police';
export const wearsPush = (livery: string, model: string) => livery === 'police' || (livery === 'legend' && model === 's4');
