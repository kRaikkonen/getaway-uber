// The instruments, drawn as in our rally game (HudCluster there): the rev ribbon that bends into the flat with its shift lights,
// speed and gear, the G meter, and rings: here for what a getaway runs on, fuel, nitro, body and engine. One small canvas.
// Lengths are those of the original's 1920 x 1080 layout, y up from the cluster's origin.
import { T } from '../core/lang.ts';
import type { GameView } from '../core/types.ts';
import { LITE } from '../core/quality.ts';
import { U, el, q } from './dom.ts';
import { iconPaths, type Icon } from './icons.ts';

type RGBA = [number, number, number, number]; type V2 = [number, number];
const css = (c: RGBA, a = 1) => `rgba(${Math.round(c[0] * 255)},${Math.round(c[1] * 255)},${Math.round(c[2] * 255)},${c[3] * a})`;
const clamp01 = (x: number) => (x > 0 ? (x < 1 ? x : 1) : 0), damp = (c: number, t: number, half: number, dt: number) => (dt <= 0 ? c : t + (c - t) * 2 ** (-dt / half));
const mixC = (a: RGBA, b: RGBA, t: number): RGBA => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t], withA = (c: RGBA, a: number): RGBA => [c[0], c[1], c[2], a];
const Ink: RGBA = [1, 1, 1, 0.96], Muted: RGBA = [1, 1, 1, 0.78], Accent: RGBA = [0.16, 0.82, 1, 1], Red: RGBA = [1, 0.24, 0.2, 1], Amber: RGBA = [1, 0.66, 0.2, 1];
const FONT = 'Bahnschrift, "DIN Alternate", "Roboto Condensed", "PingFang SC", "Microsoft YaHei UI", Arial, sans-serif';
const G_SCALE = 1.5, SHIFT_ZONE = 2500, SHIFT_WINDOW = 300;
/** green, yellow, orange, red */
const rainbow = (t: number): RGBA => { const g: RGBA = [0.25, 0.88, 0.45, 1], y: RGBA = [0.98, 0.86, 0.22, 1], o: RGBA = [1, 0.52, 0.16, 1], r: RGBA = [1, 0.22, 0.2, 1]; t = clamp01(t); return t < 0.4 ? mixC(g, y, t / 0.4) : t < 0.75 ? mixC(y, o, (t - 0.4) / 0.35) : mixC(o, r, (t - 0.75) / 0.25); };

/** a -> corner -> b with the corner rounded, points every 3, looked up by length. */
class Ribbon {
  private p: V2[] = []; private cum: number[] = []; private length = 0;
  constructor(a: V2, k: V2, b: V2, r: number) {
    const dir = (u: V2, v: V2): V2 => { const l = Math.hypot(v[0] - u[0], v[1] - u[1]); return [(v[0] - u[0]) / l, (v[1] - u[1]) / l]; }, d1 = dir(a, k), d2 = dir(k, b), turn = Math.atan2(d1[0] * d2[1] - d1[1] * d2[0], d1[0] * d2[0] + d1[1] * d2[1]), t = r * Math.tan(Math.abs(turn) / 2);
    const t1: V2 = [k[0] - d1[0] * t, k[1] - d1[1] * t], t2: V2 = [k[0] + d2[0] * t, k[1] + d2[1] * t], s = Math.sign(turn), c: V2 = [t1[0] - d1[1] * r * s, t1[1] + d1[0] * r * s], a1 = Math.atan2(t1[1] - c[1], t1[0] - c[0]);
    const add = (q: V2) => { const l = this.p[this.p.length - 1]; if (l) { const d = Math.hypot(q[0] - l[0], q[1] - l[1]); if (d < 1e-3) return; this.length += d; } this.p.push(q); this.cum.push(this.length); };
    const line = (u: V2, v: V2) => { const n = Math.max(1, Math.ceil(Math.hypot(v[0] - u[0], v[1] - u[1]) / 3)); for (let i = 0; i <= n; i++) add([u[0] + ((v[0] - u[0]) * i) / n, u[1] + ((v[1] - u[1]) * i) / n]); };
    line(a, t1); const n = Math.ceil((Math.abs(turn) * r) / 3); for (let i = 1; i <= n; i++) { const w = a1 + (turn * i) / n; add([c[0] + Math.cos(w) * r, c[1] + Math.sin(w) * r]); } line(t2, b);
  }
  /** The point at the share f of the length, and the left normal there. */
  at(f: number): [V2, V2] { const d = clamp01(f) * this.length; let i = 0; while (i < this.p.length - 2 && this.cum[i + 1] <= d) i++; const a = this.p[i], b = this.p[i + 1], l = this.cum[i + 1] - this.cum[i], t = (d - this.cum[i]) / l; return [[a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]]; }
  sub(f0: number, f1: number, off = 0): V2[] {
    if (f1 <= f0) return []; const out: V2[] = [], put = (f: number) => { const [p, n] = this.at(f); out.push([p[0] + n[0] * off, p[1] + n[1] * off]); }; put(f0);
    for (const c of this.cum) if (c > f0 * this.length + 0.5 && c < f1 * this.length - 0.5) put(c / this.length); put(f1); return out;
  }
}

interface Ring { icon: Icon; name: string; v: number; level: number; live: boolean }
export class Cluster {
  readonly root = el('<div class="clu"><canvas></canvas></div>');
  private c: CanvasRenderingContext2D; private ribbon = new Ribbon([-212, -122], [-136, 76], [232, 76], 34); private icons = new Map<string, HTMLCanvasElement>();
  private speed = 0; private shown = 0; private rpm = 0; private t = 0; private odd = false; private px = 0; private trip = 0; private w = 0; private h = 0; private small: boolean | null = null;
  private g: V2 = [0, 0]; private peak = [0, 0, 0, 0]; private trail: V2[] = []; private trailT = 0; private last: V2 | null = null; private settle = 1.5;
  private rings: Ring[] = [{ icon: 'fuel', name: T('油量'), v: 1, level: 0, live: false }, { icon: 'nitro', name: T('氮气'), v: 1, level: 0, live: false }, { icon: 'shield', name: T('车身'), v: 1, level: 0, live: false }, { icon: 'gear', name: T('机械'), v: 1, level: 0, live: false }];
  constructor() { this.c = (q(this.root, 'canvas') as HTMLCanvasElement).getContext('2d')!; }
  reset() { this.g = [0, 0]; this.peak.fill(0); this.trail.length = 0; this.last = null; this.settle = 1.5; this.trip = 0; }
  ring(i: number, v: number, level: number, live = false) { const r = this.rings[i]; r.v = v; r.level = level; r.live = live; }

  update(dt: number, v: GameView, kmh: boolean, touch: boolean, smokes: number, seated = false) {
    const p = v.player, s = Math.abs(p.speed); this.t += dt; this.speed = damp(this.speed, s * (kmh ? 3.6 : 2.23694), 0.06, dt); if (Math.abs(this.speed - this.shown) > 0.6) this.shown = Math.round(this.speed); this.rpm = damp(this.rpm, v.survival?.stalled ? 0 : p.rpm, 0.035, dt); this.trip += s * dt;
    // what the driver feels, in g: across (+ right) and along (+ under power)
    if (dt > 0) {
      const l = this.last; this.last = [p.vel.x, p.vel.z]; this.settle = Math.max(0, this.settle - dt);
      if (l) { let ax = (p.vel.x - l[0]) / dt / 9.81, az = (p.vel.z - l[1]) / dt / 9.81; const m = Math.hypot(ax, az); if (m > 3) { ax *= 3 / m; az *= 3 / m; } const f: V2 = [Math.sin(p.heading), -Math.cos(p.heading)], gx = -(ax * -f[1] + az * f[0]), gy = ax * f[0] + az * f[1]; this.g = [damp(this.g[0], gx, 0.08, dt), damp(this.g[1], gy, 0.08, dt)]; }
      if (!this.settle) { const P = this.peak, [x, y] = this.g; P[0] = Math.max(P[0], y); P[1] = Math.max(P[1], -y); P[2] = Math.max(P[2], -x); P[3] = Math.max(P[3], x); }
      if ((this.trailT -= dt) <= 0) { this.trailT = 0.05; this.trail.unshift([this.g[0], this.g[1]]); if (this.trail.length > 14) this.trail.pop(); }
    }
    this.odd = !this.odd; if (LITE && this.odd) return;
    this.draw(p.redline || 7000, p.gear, kmh, touch, smokes, !!v.survival?.stalled, touch && seated);
  }

  private sprite(n: Icon, col: RGBA, size: number) {
    const s = Math.max(8, Math.round(size)), key = n + css(col) + s; let c = this.icons.get(key); if (c) return c; c = document.createElement('canvas'); c.width = c.height = s; this.icons.set(key, c);
    const img = new Image(), k = css(col); img.onload = () => c!.getContext('2d')!.drawImage(img, 0, 0, s, s); img.src = 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="${k}" stroke-width="2"><style>.f{fill:${k};stroke:none}</style>${iconPaths(n)}</svg>`); return c;
  }
  private draw(red: number, gear: number, kmh: boolean, small: boolean, smokes: number, stalled: boolean, own: boolean) {
    // the part of the original's layout that is shown: x0 .. x1, y1 down to y0, at K CSS pixels a unit
    const X0 = small ? -478 : -492, X1 = small ? 222 : 252, Y1 = small ? 116 : 326, Y0 = small ? -146 : -212, K = U * (small ? 0.43 : 0.555), dpr = Math.min(2, devicePixelRatio || 1), c = this.c, cv = c.canvas;
    const w = Math.round((X1 - X0) * K * dpr), h = Math.round((Y1 - Y0) * K * dpr); if (cv.width !== w || cv.height !== h || this.small !== small) { cv.width = w; cv.height = h; cv.style.width = w / dpr + 'px'; cv.style.height = h / dpr + 'px'; this.small = small; this.icons.clear(); }
    const k = K * dpr; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, w, h); c.setTransform(k, 0, 0, k, -X0 * k, Y1 * k); this.px = k;
    const poly = (p: V2[], width: number, col: RGBA) => { if (p.length < 2) return; c.beginPath(); p.forEach((a, i) => (i ? c.lineTo(a[0], -a[1]) : c.moveTo(a[0], -a[1]))); c.lineWidth = width; c.lineCap = 'butt'; c.lineJoin = 'round'; c.strokeStyle = css(col); c.stroke(); };
    const disc = (x: number, y: number, r: number, col: RGBA) => { c.beginPath(); c.arc(x, -y, r, 0, 7); c.fillStyle = css(col); c.fill(); }, circle = (x: number, y: number, r: number, width: number, col: RGBA) => { c.beginPath(); c.arc(x, -y, r, 0, 7); c.lineWidth = width; c.strokeStyle = css(col); c.stroke(); };
    const label = (s: string, x: number, y: number, size: number, col: RGBA, align: CanvasTextAlign = 'center') => { c.font = `${size > 30 ? 700 : 600} ${size}px ${FONT}`; c.textAlign = align; c.textBaseline = 'middle'; c.fillStyle = `rgba(0,0,0,${0.6 * col[3]})`; c.fillText(s, x + 1.5, -y + 1.5); c.fillStyle = css(col); c.fillText(s, x, -y); };
    // a dark breath behind it on phones, none at the edges; elsewhere the corner of the screen darkens (hud.css)
    if (small && !own) { const g = c.createRadialGradient(0, 0, 0, 0, 0, 1); for (let i = 0; i <= 6; i++) g.addColorStop(i / 6, `rgba(3,5,9,${(0.66 * (1 - (i / 6) ** 2) ** 2).toFixed(3)})`); c.save(); c.translate((X0 + X1) / 2, -(Y0 + Y1) / 2); c.scale((X1 - X0) / 2, (Y1 - Y0) / 2); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); c.restore(); }

    // ---- the rev ribbon (not on a phone in the driver's seat: the car's own dials are right behind it)
    if (!own) {
    const scale = Math.floor(red / 1000 + 1e-4) * 1000 + 1000, R = this.ribbon, H = 6, ox = -20, rpm = this.rpm, fill = clamp01(rpm / scale), from = Math.max(1000, red - SHIFT_ZONE), fRed = red / scale, flash = rpm >= red - 20 && (this.t * 10) % 1 < 0.5, lit = flash ? Red : Ink;
    const at = (p: V2[]) => p.map((a) => [a[0] + ox, a[1]] as V2);
    poly(at(R.sub(0, 1)), 2 * H, [1, 1, 1, 0.24]);
    for (let n = 0; n <= scale + 1; n += 500) { const major = n % 1000 === 0, [p, m] = R.at(n / scale), col: RGBA = n >= red - 1 ? Red : [1, 1, 1, 0.5], a0 = H + 4, a1 = a0 + (major ? 11 : 6); poly([[p[0] - m[0] * a0 + ox, p[1] - m[1] * a0], [p[0] - m[0] * a1 + ox, p[1] - m[1] * a1]], major ? 2 : 1.4, withA(col, col[3] * (major ? 1 : 0.55))); }
    if (fRed < 1) poly(at(R.sub(fRed, 1, H + 3.75)), 2.5, Red);
    const white = Math.min(fill, from / scale); if (white > 0) { const p = at(R.sub(0, white)); poly(p, 2 * H + 9, withA(lit, 0.13)); poly(p, 2 * H, lit); }
    for (let b = from; b < red - 1; b += 250) { const b1 = Math.min(red, b + 250), p = at(R.sub(b / scale + 0.0025, b1 / scale - 0.0025)); let col = rainbow((b + 125 - from) / (red - from)); if (rpm < b + 100) { poly(p, 2 * H, withA(col, 0.24)); continue; } if (flash) col = Red; poly(p, 2 * H + 14, withA(col, 0.16)); poly(p, 2 * H + 4, col); }
    if (fill > fRed) poly(at(R.sub(fRed, fill)), 2 * H, Red);
    for (let i = 1; i * 1000 <= scale + 1; i++) { const [p, m] = R.at((i * 1000) / scale), isRed = i * 1000 >= red - 1, on = i <= Math.floor(rpm / 1000), d = H + (small ? 20 : 19); label(String(i), ox + p[0] + m[0] * d, p[1] + m[1] * d, small ? 25 : 20, isRed ? withA(Red, on ? 1 : 0.7) : on ? Ink : Muted); }
    // ---- speed and gear
    label(String(this.shown), 45, 0, 112, Ink); label(kmh ? 'KM/H' : 'MPH', small ? 128 : 45, small ? -98 : -62, small ? 22 : 14, Muted);
    { const y = small ? -98 : -109; c.beginPath(); (c as any).roundRect(7, -y - 22, 76, 44, 7); c.fillStyle = 'rgba(255,255,255,.07)'; c.fill(); c.lineWidth = 1.6; c.strokeStyle = css(flash ? Red : [1, 1, 1, 0.55]); c.stroke(); label(stalled ? '–' : gear < 0 ? 'R' : gear === 0 ? 'N' : 'D' + gear, 45, y + 1, 30, flash ? Red : Ink); if (!small) label('AUTO', 45, -147, 12, Muted); }
    }
    // ---- rings
    this.rings.forEach((r, i) => {
      const x = small ? -424 + (i % 2) * 104 : -196 + i * 124, y = small ? 58 - Math.floor(i / 2) * 124 : 236, rad = small ? 41 : 44, th = small ? 8 : 7, v = clamp01(r.v), blink = r.level === 2 && (this.t * 1.6) % 1 < 0.4;
      const to: RGBA = r.level === 2 ? Red : r.level === 1 ? Amber : r.live ? [1, 1, 1, 1] : Accent, fr: RGBA = r.level || r.live ? to : [0.06, 0.42, 0.85, 1], A = (d: number) => (-d * Math.PI) / 180;
      const arc = (a0: number, a1: number, width: number, col: RGBA, cap: CanvasLineCap = 'butt') => { c.beginPath(); c.arc(x, -y, rad, A(a0), A(a1)); c.lineWidth = width; c.lineCap = cap; c.strokeStyle = css(col); c.stroke(); };
      if (!small) for (let j = 0; j <= 10; j++) { const a = ((225 - 27 * j) * Math.PI) / 180, major = j % 5 === 0, r0 = rad + th / 2 + 4, r1 = r0 + (major ? 7 : 4), d: V2 = [Math.cos(a), Math.sin(a)]; poly([[x + d[0] * r0, y + d[1] * r0], [x + d[0] * r1, y + d[1] * r1]], major ? 2 : 1.3, [1, 1, 1, major ? 0.35 : 0.21]); }
      arc(225, -45, th, [1, 1, 1, 0.16], 'round');
      if (v > 0.004) { arc(225, 225 - 270 * v, th + 11, withA(to, 0.13)); const n = Math.max(2, Math.ceil(v * 16)); arc(225, 224, th, fr, 'round'); for (let s = 0; s < n; s++) arc(225 - (270 * v * s) / n, 225 - (270 * v * (s + 1)) / n - 0.4, th, mixC(fr, to, ((s + 0.5) / n) * v)); }
      label(String(Math.round(v * 100)), x, y + 4, small ? 32 : 32, blink ? withA(to, 0.35) : r.level ? to : Ink);
      const is = small ? 27 : 20, sp = this.sprite(r.icon, r.level ? to : [1, 1, 1, 0.72], is * k); c.drawImage(sp, x - is / 2, -y + rad * 0.74 - (small ? 4 : 8), is, is); if (!small) label(r.name, x, y - 62, 13, Muted);
    });
    if (small) return;
    // ---- G meter
    const gx = -385, gy = 12, GR = 62, ring: RGBA = [1, 1, 1, 0.2]; label('G-FORCE', gx, gy + 112, 13, Muted); circle(gx, gy, GR, 1.6, [1, 1, 1, 0.32]); circle(gx, gy, (GR * 2) / 3, 1.1, ring); circle(gx, gy, GR / 3, 1.1, ring); poly([[gx - GR, gy], [gx + GR, gy]], 1.1, ring); poly([[gx, gy - GR], [gx, gy + GR]], 1.1, ring);
    const dot = (g: V2): V2 => { const m = Math.max(1, Math.hypot(g[0], g[1]) / G_SCALE); return [gx + (g[0] / m / G_SCALE) * GR, gy + (g[1] / m / G_SCALE) * GR]; };
    this.trail.forEach((g, i) => { const [x, y] = dot(g); disc(x, y, 2.6, withA(Accent, 0.32 * (1 - (i + 1) / 15))); }); const [dx, dy] = dot(this.g); disc(dx, dy, 10, withA(Accent, 0.12)); disc(dx, dy, 5.5, Accent); disc(dx, dy, 2, [1, 1, 1, 1]);
    [[0, 82], [0, -82], [-88, 0], [88, 0]].forEach(([x, y], i) => label((Math.floor(this.peak[i] * 10) / 10).toFixed(1), gx + x, gy + y, 15, Muted));
    // ---- the bottom row
    c.fillStyle = 'rgba(255,255,255,.12)'; c.fillRect(-230, 166, 470, 1); label('TRIP', -228, -190, 12, Accent, 'left'); label((this.trip / 1000).toFixed(1) + ' KM', -196, -190, 17, Ink, 'left'); label(T('烟雾弹'), -40, -190, 13, Accent, 'left'); label(String(smokes), 8, -190, 17, Ink, 'left');
    const now = new Date(); label(`${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`, 240, -190, 17, Muted, 'right');
  }
}
