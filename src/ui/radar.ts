// The radar: the street net is drawn once into an off-screen canvas; a frame is one rotated drawImage plus a few sprites.
import type { CarBody, CityQuery, GameView, PoiKind, RoadGraph, V3 } from '../core/types.ts';
import { LITE } from '../core/quality.ts';
import { cls, el, q } from './dom.ts';
import { iconPaths, type Icon } from './icons.ts';

export const HUE = { garage: '#63d39a', fuel: '#5cc6d6', hide: '#7aa2ff', paint: '#f08bb8', impound: '#e9bd57', fare: '#f3f0e9', heist: '#ffd23a', drop: '#63d39a', rival: '#b08cff', cop: '#ff4038', race: '#ffb03d', raceNext: '#6fc3ff', breaker: '#c98d55' };
const POI_ICON: Partial<Record<PoiKind, [Icon, string]>> = { garage: ['garage', HUE.garage], fuel: ['fuel', HUE.fuel], hide: ['hide', HUE.hide], paint: ['spray', HUE.paint] };
/** Its size in CSS pixels of the design: a strip under the thumb on phones, a square below on the left elsewhere (hud.css). */
let W = 128, H = 74;
/** How far ahead of the car it reaches, metres: standing still, and so many more for every metre a second (about five seconds of driving). */
const ahead = (speed: number) => (H > 100 ? 230 : 150) + Math.min(speed, 75) * (H > 100 ? 5.8 : 5);

function bakeStreets(g: RoadGraph, b: CityQuery['bounds'], ppm: number) {
  const c = document.createElement('canvas'), pad = 60; c.width = Math.ceil((b.x1 - b.x0 + 2 * pad) * ppm); c.height = Math.ceil((b.z1 - b.z0 + 2 * pad) * ppm);
  const x = c.getContext('2d')!; x.setTransform(ppm, 0, 0, ppm, (pad - b.x0) * ppm, (pad - b.z0) * ppm);
  x.lineCap = x.lineJoin = 'round';
  for (const minor of [true, false]) for (const e of g.edges) {
    const small = e.kind === 'alley' || e.width < 7; if (small !== minor) continue;
    x.beginPath(); for (let i = 0; i < e.pts.length; i += 2) i ? x.lineTo(e.pts[i], e.pts[i + 1]) : x.moveTo(e.pts[i], e.pts[i + 1]);
    x.lineWidth = minor ? Math.max(5, e.width) : Math.max(11, e.width * 0.95); x.strokeStyle = minor ? 'rgba(236,233,226,.2)' : 'rgba(236,233,226,.42)'; x.stroke();
  }
  return { c, ox: b.x0 - pad, oz: b.z0 - pad };
}

export class Radar {
  readonly root: HTMLElement;
  /** North stays up instead of turning with the car. */
  northUp = false;
  private g: CanvasRenderingContext2D; private streets: ReturnType<typeof bakeStreets>; private ppm = LITE ? 0.5 : 0.75;
  private sprites = new Map<string, HTMLCanvasElement>(); private wide = false; private zoom = 0; private then = 0; private odd = false;   // zoom: CSS pixels of the design per metre
  private w = 0; private dpr = 1; private k = 1;
  // the transform of this frame
  private px = 0; private pz = 0; private cs = 1; private sn = 0;
  constructor(private city: CityQuery) {
    this.root = el('<div class="radar"><canvas></canvas><i class="n">N</i></div>');
    this.g = (q(this.root, 'canvas') as HTMLCanvasElement).getContext('2d')!;
    this.streets = bakeStreets(city.graph, city.bounds, this.ppm);
    this.root.addEventListener('pointerdown', (e) => { e.preventDefault(); this.wide = !this.wide; this.tap = 0.6; });
  }
  private sprite(name: Icon, col: string, disc = true) {
    const key = name + col + disc; let c = this.sprites.get(key); if (c) return c;
    const s = Math.round(14 * this.k); c = document.createElement('canvas'); c.width = c.height = s; this.sprites.set(key, c);
    const img = new Image(), paint = disc ? '#0b0c0e' : col;
    img.onload = () => { const x = c!.getContext('2d')!; if (disc) { x.fillStyle = col; x.beginPath(); x.arc(s / 2, s / 2, s / 2, 0, 7); x.fill(); } const m = disc ? s * 0.16 : 0; x.drawImage(img, m, m, s - 2 * m, s - 2 * m); };
    img.src = 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="${paint}" stroke-width="2.4"><style>.f{fill:${paint};stroke:none}</style>${iconPaths(name)}</svg>`);
    return c;
  }
  private X = 0; private Y = 0; private tap = 0;
  /** World to radar pixels in X, Y; true if inside the frame. */
  private at(x: number, z: number, clampIn = false) {
    const dx = (x - this.px) * this.zoom, dz = (z - this.pz) * this.zoom;
    let X = dx * this.cs + dz * this.sn, Y = -dx * this.sn + dz * this.cs;
    const hx = W / 2 - 7, up = H * 0.64 - 7, dn = H * 0.36 - 7;
    const over = Math.max(Math.abs(X) / hx, Y < 0 ? -Y / up : Y / dn);
    if (over > 1 && clampIn) { X /= over; Y /= over; }
    this.X = X * this.k; this.Y = Y * this.k; return over <= 1.12;
  }
  private put(name: Icon, col: string, x: number, z: number, keep = false) { if (this.at(x, z, keep) || keep) { const s = this.sprite(name, col); this.g.drawImage(s, this.X - s.width / 2, this.Y - s.height / 2); } }
  private dot(x: number, z: number, r: number, col: string) { if (!this.at(x, z)) return; const g = this.g; g.fillStyle = col; g.beginPath(); g.arc(this.X, this.Y, r * this.k, 0, 7); g.fill(); }
  private wedge(c: CarBody, col: string) {
    if (!this.at(c.pos.x, c.pos.z)) return;
    const g = this.g, a = c.heading - Math.atan2(this.sn, this.cs) - Math.PI / 2, r = 62 * this.zoom * this.k;
    g.fillStyle = col; g.beginPath(); g.moveTo(this.X, this.Y); g.arc(this.X, this.Y, r, a - 0.45, a + 0.45); g.fill();
  }
  /** target: the point the objective leads to; always kept on the rim. */
  update(v: GameView, target: V3 | null, targetHue: string, time: number, scanner: number) {
    this.odd = !this.odd; if (LITE && this.odd) return;
    const g = this.g, cv = g.canvas, dpr = Math.min(2, devicePixelRatio);
    if (this.w !== cv.clientWidth || dpr !== this.dpr) { this.w = cv.clientWidth; if (this.w) { const tall = cv.clientHeight > cv.clientWidth * 0.8; W = tall ? 133 : 128; H = tall ? 133 : 74; } this.dpr = dpr; cv.width = Math.round(this.w * dpr); this.k = cv.width / W; cv.height = Math.round(H * this.k); this.sprites.clear(); }
    if (!this.w) return;
    const p = v.player, goal = (H * 0.64) / (ahead(Math.abs(p.speed)) * (this.wide ? 2.6 : 1)), dt = Math.min(Math.max(time - this.then, 0), 0.1); this.then = time;
    // out quickly, in again slowly: braking for a corner does not make it pump; a tap on it answers at once
    const tau = this.tap > 0 ? 0.12 : goal < this.zoom ? 0.7 : 1.6; this.tap -= dt; this.zoom = this.zoom ? this.zoom * (goal / this.zoom) ** (1 - Math.exp(-dt / tau)) : goal;
    this.px = p.pos.x; this.pz = p.pos.z; const h = this.northUp ? 0 : p.heading; this.cs = Math.cos(h); this.sn = Math.sin(h);
    const k = this.k, cx = W * k / 2, cy = H * k * 0.64, night = Math.sin(time * 14) > 0;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height);
    // streets
    const s = this.zoom * k / this.ppm, S = this.streets;
    g.setTransform(this.cs * s, -this.sn * s, this.sn * s, this.cs * s, cx, cy);
    g.drawImage(S.c, -(this.px - S.ox) * this.ppm, -(this.pz - S.oz) * this.ppm);
    g.setTransform(1, 0, 0, 1, cx, cy);
    const r = v.raid, race = v.race;
    if (race) {
      // along the streets: to the next checkpoint, then thinner to the one after it; the rest of the course as dots
      const G = race.guide, line = (a: number, b: number, col: string, w: number) => { g.strokeStyle = col; g.lineWidth = w * k; g.beginPath(); for (let i = a; i <= b; i++) { this.at(G.pts[i * 2], G.pts[i * 2 + 1]); if (i === a) g.moveTo(this.X, this.Y); else g.lineTo(this.X, this.Y); } g.stroke(); };
      g.lineJoin = 'round'; if (G.leg) line(G.at, G.n - 1, HUE.raceNext, 1.8); line(0, Math.min(G.at, G.n - 1), HUE.race, 2.8);
      for (let i = race.next + 2; i < race.checkpoints.length; i++) { const c = race.checkpoints[i]; this.dot(c.x, c.z, 1.8, HUE.race); }
      const e = race.checkpoints[race.next + 1]; if (e) { this.at(e.x, e.z, true); g.strokeStyle = HUE.raceNext; g.lineWidth = 1.8 * k; g.beginPath(); g.arc(this.X, this.Y, 4 * k, 0, 7); g.stroke(); }
    }
    for (const o of this.city.pois) {
      const ic = POI_ICON[o.kind]; if (!ic || race) continue;
      if (o.kind === 'garage') { g.globalAlpha = r?.canExtract ? 1 : 0.5; } else if (this.wide && o.kind !== 'fuel' && o.kind !== 'paint') continue;
      this.put(ic[0], ic[1], o.x, o.z); g.globalAlpha = 1;
    }
    if (r) {
      for (const b of r.breakers) if (b.fallen < 0.1 && !this.wide) this.dot(b.poi.x, b.poi.z, 2, HUE.breaker);
      for (const b of r.roadblocks) if (scanner > 0 || this.near(b.x, b.z, 260)) this.put('block', HUE.cop, b.x, b.z);
      if (r.impound && !r.impound.taken && (scanner > 0 || this.near(r.impound.poi.x, r.impound.poi.z, 420))) this.put('lock', HUE.impound, r.impound.poi.x, r.impound.poi.z, scanner > 0 && !r.active);
      if (!r.active) for (const j of r.jobs) if (j.state === 'waiting') this.put(j.legal ? 'person' : 'bag', j.legal ? HUE.fare : HUE.heist, j.pickup.x, j.pickup.z, !j.legal);
    }
    for (const c of v.cars) if (c.role === 'cop' || c.role === 'interceptor' || c.role === 'suv') this.wedge(c, r?.pursuit === 'CHASE' ? 'rgba(255,64,56,.3)' : 'rgba(122,162,255,.3)');
    for (const c of v.cars) {
      if (c.role === 'civ') continue;
      const cop = c.role !== 'rival' && c.role !== 'boss';
      this.dot(c.pos.x, c.pos.z, c.role === 'suv' ? 3.3 : 2.5, cop ? (r?.pursuit === 'CHASE' && night === (c.id % 2 === 0) ? '#5d8bff' : HUE.cop) : HUE.rival);
    }
    if (target) {
      this.at(target.x, target.z, true); g.strokeStyle = targetHue; g.lineWidth = 1.8 * k; g.beginPath(); g.arc(this.X, this.Y, (5.5 + Math.sin(time * 4)) * k, 0, 7); g.stroke();
      g.fillStyle = targetHue; g.beginPath(); g.arc(this.X, this.Y, 2 * k, 0, 7); g.fill();
    }
    g.save(); g.rotate(p.heading - h); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, -5.5 * k); g.lineTo(4 * k, 4.5 * k); g.lineTo(0, 2 * k); g.lineTo(-4 * k, 4.5 * k); g.fill(); g.restore();
    const n = q3(this.root); const rx = -Math.sin(h), ry = -Math.cos(h), m = Math.max(Math.abs(rx) / (W / 2 - 6), Math.abs(ry) / (H / 2 - 6));
    n.style.transform = `translate(${(rx / m * k / dpr).toFixed(1)}px,${(ry / m * k / dpr).toFixed(1)}px)`;
    cls(this.root, 'hid', !!r?.hidden);
  }
  private near(x: number, z: number, d: number) { return (x - this.px) ** 2 + (z - this.pz) ** 2 < d * d; }
}
let nEl: HTMLElement | null = null;
const q3 = (r: HTMLElement) => (nEl && r.contains(nEl) ? nEl : (nEl = q(r, '.n')));
