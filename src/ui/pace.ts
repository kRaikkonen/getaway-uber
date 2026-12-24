// The race's way in one thin line at the top edge: the arrow of the next bend or checkpoint and how far it is, then a small one for what follows.
// No cards and no words: the road ahead stays free, the arrows on the road say the rest.
import type { RaceState } from '../core/types.ts';
import { wrap } from '../core/math.ts';
import { cls, el, q, style, text } from './dom.ts';

type V2 = [number, number];
/** One call: s metres ahead, the turn (radians, + right), which checkpoint stands there (-1: only a bend). */
interface Call { s: number; turn: number; cp: number; finish: boolean }
// arrows, -1 .. 1 of the half size, y up, for a turn to the right (the rally game's HudPaceIcon)
const STRAIGHT: V2[] = [[0, -0.78], [0, 0.1], [0, 0.62]], EASY: V2[] = [[-0.22, -0.78], [-0.2, -0.1], [-0.04, 0.28], [0.34, 0.62]], SQUARE: V2[] = [[-0.4, -0.78], [-0.4, 0.34], [0.38, 0.34]], HAIRPIN: V2[] = [[-0.42, -0.78], [-0.42, 0.16], [-0.34, 0.48], [-0.14, 0.68], [0.14, 0.68], [0.34, 0.48], [0.42, 0.16], [0.42, -0.32]];
const kindOf = (t: number) => { const a = Math.abs(t); return a < 0.42 ? 0 : a < 0.95 ? 1 : a < 2.5 ? 2 : 3; };
/** near-white while it is easy, then amber, then red */
const COLOUR = ['#f4f6f8', '#f4f6f8', '#ffb02e', '#ff5a4a'], FINISH = '#29ccff';

function arrow(cv: HTMLCanvasElement, c: Call) {
  const key = `${kindOf(c.turn)}${c.turn > 0}${c.finish}`; if (cv.dataset.k === key) return; cv.dataset.k = key; const S = (cv.width = cv.height = 128), g = cv.getContext('2d')!, h = S / 2, col = c.finish ? FINISH : COLOUR[kindOf(c.turn)]; g.fillStyle = g.strokeStyle = col;
  if (c.finish) { for (let r = 0; r < 3; r++) for (let k = 0; k < 4; k++) { g.globalAlpha = (r + k) & 1 ? 0.25 : 1; g.fillRect(h * 0.32 + (k * h * 1.36) / 4, h * 0.5 + (r * h * 0.96) / 3, (h * 1.36) / 4, (h * 0.96) / 3); } g.globalAlpha = 1; return; }
  const pts = [STRAIGHT, EASY, SQUARE, HAIRPIN][kindOf(c.turn)].map(([x, y]) => [h + (c.turn < 0 ? -x : x) * h, h - y * h] as V2), w = S * 0.058, a = pts[pts.length - 2], b = pts[pts.length - 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), d: V2 = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], s = w * 3;
  g.lineWidth = w * 2; g.lineJoin = 'round'; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke();
  g.beginPath(); g.moveTo(b[0] + d[0] * s * 0.95, b[1] + d[1] * s * 0.95); g.lineTo(b[0] - d[0] * s * 0.35 - d[1] * s * 0.88, b[1] - d[1] * s * 0.35 + d[0] * s * 0.88); g.lineTo(b[0] - d[0] * s * 0.35 + d[1] * s * 0.88, b[1] - d[1] * s * 0.35 - d[0] * s * 0.88); g.fill();
}

export class Pace {
  readonly root = el('<div class="pace"><div class="pc"><canvas></canvas><b class="d num"></b></div><div class="pn"><canvas></canvas><b class="g num"></b></div></div>');
  private $: Record<string, HTMLElement> = {}; private rev = -1; private calls: Call[] = []; private gone = 0; private last = '';
  constructor() { for (const k of ['.pc', '.pc canvas', '.pc .d', '.pn', '.pn canvas', '.pn .g']) this.$[k] = q(this.root, k); }
  private read(r: RaceState) {
    const G = r.guide, n = G.n, P = G.pts, out: Call[] = [], N = r.checkpoints.length, h = (i: number) => Math.atan2(P[i * 2 + 2] - P[i * 2], -(P[i * 2 + 3] - P[i * 2 + 1])), bend = (i: number) => wrap(h(Math.min(n - 2, i + 3)) - h(Math.max(0, i - 3)));
    for (let i = 1; i < n - 2; i++) { const b = bend(i), a = Math.abs(b); if (a < 0.42 || a < Math.abs(bend(i - 1)) || a <= Math.abs(bend(i + 1))) continue; const o = out[out.length - 1]; if (o && i * G.step - o.s < 45) { if (a > Math.abs(o.turn)) { o.s = i * G.step; o.turn = b; } } else out.push({ s: i * G.step, turn: b, cp: -1, finish: false }); }
    const post = (i: number, cp: number, turn: number) => { if (cp >= N) return; const s = i * G.step, near = out.find((c) => Math.abs(c.s - s) < 45); if (near) { near.cp = cp; near.s = s; near.finish = cp === N - 1; } else out.push({ s, turn: cp === N - 1 ? 0 : turn, cp, finish: cp === N - 1 }); };
    post(G.at, r.next, G.turn); if (G.leg) post(n - 1, r.next + 1, G.then); this.calls = out.sort((a, b) => a.s - b.s);
  }
  update(dt: number, r: RaceState | null, speed: number) {
    cls(this.root, 'on', !!r); if (!r) { this.rev = -1; return; } if (r.guide.rev !== this.rev) { this.rev = r.guide.rev; this.gone = 0; this.read(r); } else this.gone += Math.max(0, speed) * dt;
    const L = this.calls.filter((c) => c.s - this.gone > -6), a = L[0], b = L[1], $ = this.$; cls($['.pc'], 'on', !!a); cls($['.pn'], 'on', !!b); if (!a) return;
    const col = (c: Call) => (c.finish ? FINISH : COLOUR[kindOf(c.turn)]), d = a.s - this.gone;
    arrow($['.pc canvas'] as HTMLCanvasElement, a); style($['.pc'], '--c', col(a)); text($['.pc .d'], d <= 14 ? '' : `${d < 100 ? Math.round(d / 5) * 5 : Math.round(d / 10) * 10} m`); cls($['.pc'], 'soon', d < 160);
    const id = `${a.cp}|${kindOf(a.turn)}${a.turn > 0}`; if (id !== this.last) { this.last = id; $['.pc'].animate([{ transform: 'translateY(-3px)', opacity: 0.3 }, { transform: 'none', opacity: 1 }], { duration: 160, easing: 'ease-out' }); }
    if (b) { arrow($['.pn canvas'] as HTMLCanvasElement, b); text($['.pn .g'], `+${Math.round((b.s - a.s) / 10) * 10}`); }
  }
}
