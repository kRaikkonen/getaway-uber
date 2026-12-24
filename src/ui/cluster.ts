// The instrument: one shallow arc for the revs that thickens towards the red line, the gear and the speed under it, and what a getaway
// runs on (nitro, fuel, body, engine) as hairline bars that keep quiet until one runs low. The arc is a small canvas, its scale drawn once;
// everything else is text and bars that are only touched when they change. Lower right on a desktop; on a phone between the thumbs.
import { T } from '../core/lang.ts';
import type { GameView } from '../core/types.ts';
import { LITE } from '../core/quality.ts';
import { U, bar, cls, el, q, text } from './dom.ts';
import { GMeter } from './gmeter.ts';
import { icon, type Icon } from './icons.ts';

/** Its face in pixels of the design: the arc's width, radius and top (in the canvas), where along the width it is highest, and how thick it gets. */
interface Face { w: number; r: number; top: number; peak: number; t0: number; t1: number; nums: boolean }
const DESK: Face = { w: 232, r: 470, top: 24, peak: 0.93, t0: 1.8, t1: 8.5, nums: true }, PHONE: Face = { w: 236, r: 640, top: 10, peak: 0.5, t0: 1.6, t1: 6, nums: false };
/** Room at the canvas' sides, for the end ticks and the last number. */
const PAD = 7, N = 72, FONT = '"DIN Alternate", Bahnschrift, "Roboto Condensed", sans-serif';
const WHITE = '#f4f6f8', AMBER = '#ffb02e', RED = '#ff4a3d';
/** The amber part begins so many revs before the red line. */
const SHIFT = 900;

export const CELLS = ['nitro', 'fuel', 'body', 'engine'] as const;
export type Cell = (typeof CELLS)[number];
const ICONS: Record<Cell, Icon> = { nitro: 'nitro', fuel: 'fuel', body: 'shield', engine: 'engine' }, NAMES: Record<Cell, string> = { nitro: T('氮气'), fuel: T('油量'), body: T('耐久'), engine: T('可靠') };

export class Cluster {
  readonly root = el(`<div class="clu"><canvas class="rev"></canvas><div class="fig"><b class="ge num"></b><b class="sp num">0</b><span class="un num"></span></div>
    <div class="cells">${CELLS.map((k) => `<div class="ce ${k}" title="${NAMES[k]}">${icon(ICONS[k])}<i class="tk"><i></i></i><b class="num"></b></div>`).join('')}<div class="ce smk">${icon('smoke')}<b class="num"></b></div></div></div>`);
  private cv = q(this.root, '.rev') as HTMLCanvasElement; private g = this.cv.getContext('2d')!; private scale = document.createElement('canvas');
  private sp = q(this.root, '.sp'); private ge = q(this.root, '.ge'); private un = q(this.root, '.un'); private smk = q(this.root, '.smk b');
  private cells = CELLS.map((k) => { const n = q(this.root, '.' + k); return { n, fill: q(n, '.tk i'), num: q(n, 'b') }; });
  private meter: GMeter | null = null;
  private speed = 0; private shown = 0; private rpm = 0; private t = 0; private odd = false; private gear = 99;
  private f = DESK; private k = 1; private key = ''; private drawn = ''; private xs = new Float32Array(N + 1); private ys = new Float32Array(N + 1); private nx = new Float32Array(N + 1); private ny = new Float32Array(N + 1);
  reset() { this.meter?.reset(); this.gear = 99; }
  /** v 0..1; level: 0 fine, 1 low, 2 nearly gone; live: being used, or being mended, now. */
  cell(k: Cell, v: number, level: number, live = false) {
    const c = this.cells[CELLS.indexOf(k)]; bar(c.fill, v); cls(c.n, 'low', level === 1); cls(c.n, 'crit', level === 2); cls(c.n, 'live', live); text(c.num, level || (live && k !== 'nitro') ? String(Math.round(v * 100)) : '');
  }

  update(dt: number, v: GameView, kmh: boolean, touch: boolean, smokes: number, seated = false, race = false, gforce = false) {
    const p = v.player, red = p.redline || 7000, stalled = !!v.survival?.stalled, damp = (c: number, to: number, half: number) => (dt <= 0 ? c : to + (c - to) * 2 ** (-dt / half)); this.t += dt;
    this.speed = damp(this.speed, Math.abs(p.speed) * (kmh ? 3.6 : 2.23694), 0.06); if (Math.abs(this.speed - this.shown) > 0.6) this.shown = Math.round(this.speed); this.rpm = damp(this.rpm, stalled ? 0 : p.rpm, 0.035);
    // on a phone in the driver's seat the car's own dials are right behind it; in a race there only speed and gear stay, the car is kept in sight
    const own = touch && seated, r = this.root; cls(r, 'own', own); cls(r, 'race', race); cls(r, 'plain', race && touch);
    text(this.sp, String(this.shown)); text(this.un, kmh ? 'km/h' : 'mph'); text(this.smk, String(smokes));
    const g = stalled ? 0 : p.gear; if (g !== this.gear) { const up = g > this.gear; this.gear = g; text(this.ge, stalled ? '–' : g < 0 ? 'R' : g === 0 ? 'N' : String(g)); this.ge.animate([{ transform: `translateY(${up ? 22 : -22}%)`, opacity: 0.2 }, { transform: 'none', opacity: 1 }], { duration: 140, easing: 'ease-out' }); }
    const limit = this.rpm >= red - 20, blink = limit && (this.t * 9) % 1 < 0.5; cls(this.ge, 'up', this.rpm > red - SHIFT * 0.45); cls(this.ge, 'cut', limit);
    if (gforce && !touch && !race) { if (!this.meter) r.append((this.meter = new GMeter()).root); this.meter.update(dt, p); } else if (this.meter) { this.meter.root.remove(); this.meter = null; }
    this.odd = !this.odd; if ((LITE && this.odd) || own || (race && touch)) return;
    this.draw(red, touch ? PHONE : DESK, blink);
  }

  /** The arc's points and normals, then its scale: drawn again only when the car, the window or the device changes. */
  private face(f: Face, red: number, top: number, k: number) {
    this.f = f; this.k = k; const cx = PAD + f.w * f.peak, a0 = -Math.asin((f.w * f.peak) / f.r), a1 = Math.asin((f.w * (1 - f.peak)) / f.r), drop = f.r * (1 - Math.cos(Math.max(-a0, a1)));
    for (let i = 0; i <= N; i++) { const a = a0 + ((a1 - a0) * i) / N; this.nx[i] = Math.sin(a); this.ny[i] = -Math.cos(a); this.xs[i] = cx + f.r * this.nx[i]; this.ys[i] = f.top + f.r + f.r * this.ny[i]; }
    const W = f.w + 2 * PAD, H = f.top + drop + f.t1 + 3, c = this.cv, s = this.scale; for (const e of [c, s]) { e.width = Math.round(W * k); e.height = Math.round(H * k); } c.style.width = W * U + 'px'; c.style.height = H * U + 'px';
    const g = s.getContext('2d')!; g.setTransform(k, 0, 0, k, 0, 0); g.shadowColor = 'rgba(4,8,14,.55)'; g.shadowBlur = 2.5 * k; g.shadowOffsetY = 0.5 * k;
    g.fillStyle = 'rgba(244,246,248,.24)'; this.blade(g, 0, red / top); g.fillStyle = 'rgba(255,74,61,.62)'; this.blade(g, red / top + 0.004, 1);
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `600 8.6px ${FONT}`; g.lineCap = 'butt';
    for (let n = 0; n <= top + 1; n += 250) {
      const kilo = n % 1000 === 0, half = n % 500 === 0; if (!half && !f.nums) continue; const [x, y, a, b] = this.at(n / top), hot = n >= red - 1, l = kilo ? 5.5 : half ? 3.4 : 2;
      g.lineWidth = kilo ? 1 : 0.7; g.strokeStyle = hot ? RED : `rgba(244,246,248,${kilo ? 0.85 : 0.45})`; g.beginPath(); g.moveTo(x + a * 2.4, y + b * 2.4); g.lineTo(x + a * (2.4 + l), y + b * (2.4 + l)); g.stroke();
      if (kilo && n && f.nums) { g.fillStyle = hot ? RED : 'rgba(244,246,248,.78)'; g.fillText(String(n / 1000), x + a * 15.5, y + b * 15.5); }
    }
  }
  private at(s: number): [number, number, number, number] { const u = Math.max(0, Math.min(1, s)) * N, i = Math.min(N - 1, u | 0), t = u - i, m = (a: Float32Array) => a[i] + (a[i + 1] - a[i]) * t; return [m(this.xs), m(this.ys), m(this.nx), m(this.ny)]; }
  /** The strip between two shares of the scale; its outer edge is the arc, the inner one moves away from it. */
  private blade(g: CanvasRenderingContext2D, s0: number, s1: number) {
    if (s1 <= s0) return; const { t0, t1 } = this.f, th = (s: number) => t0 + (t1 - t0) * s ** 1.5, put = (s: number, inner: boolean) => { const [x, y, a, b] = this.at(s), d = inner ? th(s) : 0; g.lineTo(x - a * d, y - b * d); };
    const i0 = Math.floor(s0 * N) + 1, i1 = Math.ceil(s1 * N) - 1; g.beginPath(); put(s0, false); for (let i = i0; i <= i1; i++) g.lineTo(this.xs[i], this.ys[i]); put(s1, false);
    put(s1, true); for (let i = i1; i >= i0; i--) { const d = th(i / N); g.lineTo(this.xs[i] - this.nx[i] * d, this.ys[i] - this.ny[i] * d); } put(s0, true); g.fill();
  }
  private draw(red: number, f: Face, blink: boolean) {
    const top = Math.floor(red / 1000 + 1e-4) * 1000 + 1000, k = U * Math.min(3, devicePixelRatio || 1), key = `${f.w}|${red}|${k}`, now = `${Math.round(this.rpm / 12)}|${blink}`;
    if (key !== this.key) { this.key = key; this.drawn = ''; this.face(f, red, top, k); } if (now === this.drawn) return; this.drawn = now;
    const g = this.g, s = Math.min(1, this.rpm / top), warm = (red - SHIFT) / top, end = red / top; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, this.cv.width, this.cv.height); g.drawImage(this.scale, 0, 0); g.setTransform(k, 0, 0, k, 0, 0);
    if (s < 0.004) return; const [x, y, a, b] = this.at(s), l = g.createLinearGradient(PAD, 0, x, 0); l.addColorStop(0, blink ? RED : 'rgba(244,246,248,.5)'); l.addColorStop(1, blink ? RED : WHITE);
    g.fillStyle = l; this.blade(g, 0, Math.min(s, warm)); if (s > warm) { g.fillStyle = blink ? RED : AMBER; this.blade(g, warm, Math.min(s, end)); } if (s > end) { g.fillStyle = RED; this.blade(g, end, s); }
    const d = f.t0 + (f.t1 - f.t0) * s ** 1.5 + 2; g.strokeStyle = s > end || blink ? RED : s > warm ? AMBER : WHITE; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x + a * 5.5, y + b * 5.5); g.lineTo(x - a * d, y - b * d); g.stroke();
  }
}
