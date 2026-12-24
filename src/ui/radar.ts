// The map: a round glass with the streets as light strokes by their width, green areas as a faint tint, the way to go in one bright line and small
// pins. The streets are paths by quarter, so they are sharp at every zoom and no picture of the whole town lies in memory.
import type { CarBody, CityQuery, GameView, PoiKind, RoadGraph, V3 } from '../core/types.ts';
import { LITE } from '../core/quality.ts';
import { wrap } from '../core/math.ts';
import { U, el, q } from './dom.ts';
import { iconPaths, type Icon } from './icons.ts';
import { Way } from './route.ts';

/** The colours of places, on the map and over the street. The one accent is the way and the place it leads to. */
export const HUE = { garage: '#74dba6', fuel: '#a5dfe9', hide: '#9ab8ff', paint: '#f2a3c7', impound: '#e9c46a', fare: '#f4f6f8', heist: '#ffcf4a', drop: '#29ccff', rival: '#bfa8f0', cop: '#ff4a3d', race: '#ffb02e', raceNext: '#8fd0ff', breaker: '#a89279' };
const POI_ICON: Partial<Record<PoiKind, [Icon, string]>> = { garage: ['garage', HUE.garage], fuel: ['fuel', HUE.fuel], hide: ['hide', HUE.hide], paint: ['spray', HUE.paint] };
/** Its diameter in pixels of the design, on a phone (upper right) and elsewhere (lower left). */
const PHONE = 98, DESK = 146;
/** How far ahead of the car it reaches, metres: standing still, and so many more for every metre a second (about five seconds of driving). */
const ahead = (speed: number, small: boolean) => (small ? 150 : 230) + Math.min(speed, 75) * (small ? 5 : 5.8);
/** Where the car stands: this share of the glass from the top. */
const LOW = 0.63;

// ------------------------------------------------------------------ streets
interface Kind { colour: string; /** share of the true width that is drawn, and its limits in pixels of the design */ share: number; min: number; max: number }
const KINDS: Kind[] = [{ colour: '#48515c', share: 0.8, min: 0.6, max: 1.1 }, { colour: '#707a86', share: 0.6, min: 0.8, max: 1.7 }, { colour: '#9aa4af', share: 0.55, min: 1.1, max: 2.5 }, { colour: '#d3d9df', share: 0.55, min: 1.6, max: 3.6 }];
const kindOf = (e: { kind: string; width: number }) => (e.kind === 'alley' || e.width < 7 ? 0 : e.width < 12 ? 1 : e.width < 20 ? 2 : 3);
interface Quarter { x0: number; z0: number; x1: number; z1: number; ways: (Path2D | null)[] }
function quarters(g: RoadGraph): Quarter[] {
  const S = 420, all = new Map<string, Quarter>();
  for (const e of g.edges) {
    const P = e.pts, m = (P.length >> 2) * 2, key = `${Math.floor(P[m] / S)}|${Math.floor(P[m + 1] / S)}`; let c = all.get(key); if (!c) all.set(key, (c = { x0: 1e9, z0: 1e9, x1: -1e9, z1: -1e9, ways: KINDS.map(() => null) }));
    const w = (c.ways[kindOf(e)] ??= new Path2D()); for (let i = 0; i < P.length; i += 2) { const x = P[i], z = P[i + 1]; i ? w.lineTo(x, z) : w.moveTo(x, z); c.x0 = Math.min(c.x0, x); c.x1 = Math.max(c.x1, x); c.z0 = Math.min(c.z0, z); c.z1 = Math.max(c.z1, z); }
  }
  return [...all.values()];
}
/** What lies between the streets, very faint: large lawns, parks and the hills (the city's 1 m ground kinds, thinned to 8 m and smoothed) and the houses' outlines. */
const GRASS = 4, CELL = 8, FINE = LITE ? 4 : 2.5;
interface Land { surf: Uint8Array; w1: number; h1: number; fx0: number; fz0: number; ringOff: Uint32Array; xz: Float32Array; json: { houses?: number } }
function landOf(city: CityQuery): { c: HTMLCanvasElement; x: number; z: number; w: number; h: number } | null {
  const s = city as unknown as Partial<Land>; if (!s.surf || !s.w1 || !s.h1) return null; const w = Math.floor(s.w1 / CELL), h = Math.floor(s.h1 / CELL), a = new Uint8Array(w * h);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { let n = 0; for (let v = 1; v < CELL; v += 3) for (let u = 1; u < CELL; u += 3) if (s.surf[(j * CELL + v) * s.w1 + i * CELL + u] === GRASS) n++; a[j * w + i] = n; }
  const t = document.createElement('canvas'); t.width = w; t.height = h; const q = t.getContext('2d')!, d = q.createImageData(w, h);
  for (let j = 2; j < h - 2; j++) for (let i = 2; i < w - 2; i++) { let n = 0; for (let v = -2; v <= 2; v++) for (let u = -2; u <= 2; u++) n += a[(j + v) * w + i + u]; const e = Math.max(0, Math.min(1, (n / 225 - 0.6) / 0.28)), k = (j * w + i) * 4; d.data[k] = 70; d.data[k + 1] = 118; d.data[k + 2] = 92; d.data[k + 3] = 96 * e; }
  q.putImageData(d, 0, 0); const c = document.createElement('canvas'), W = w * CELL, H = h * CELL; c.width = Math.ceil(W / FINE); c.height = Math.ceil(H / FINE); const g = c.getContext('2d')!; g.scale(1 / FINE, 1 / FINE); g.drawImage(t, 0, 0, W, H);
  const R = s.ringOff, X = s.xz, N = Math.min(s.json?.houses ?? 0, (R?.length ?? 1) - 1); if (R && X) { g.translate(-s.fx0!, -s.fz0!); g.fillStyle = 'rgba(150,166,186,.2)'; g.beginPath(); for (let r = 0; r < N; r++) { for (let i = R[r]; i < R[r + 1]; i++) i > R[r] ? g.lineTo(X[i * 2], X[i * 2 + 1]) : g.moveTo(X[i * 2], X[i * 2 + 1]); g.closePath(); } g.fill(); }
  return { c, x: s.fx0!, z: s.fz0!, w: W, h: H };
}

export interface Goal { at: V3; hue: string; /** taken on, not only the nearest offer */ firm: boolean }
export class Radar {
  readonly root: HTMLElement;
  /** North stays up instead of turning with the car. */
  northUp = false;
  private g: CanvasRenderingContext2D; private town: Quarter[]; private land: ReturnType<typeof landOf>; private way: Way;
  private sprites = new Map<string, HTMLCanvasElement>(); private wide = false; private tap = 0; private zoom = 0; private then = 0; private odd = false;   // zoom: pixels of the design per metre
  private D = DESK; private k = 0; private small: boolean | null = null; private glass: HTMLCanvasElement | null = null; private rim: HTMLCanvasElement | null = null;
  // the transform of this frame
  private px = 0; private pz = 0; private cs = 1; private sn = 0; private turn = NaN; private X = 0; private Y = 0;
  constructor(private city: CityQuery) {
    this.root = el('<div class="radar"><canvas></canvas></div>'); this.g = (q(this.root, 'canvas') as HTMLCanvasElement).getContext('2d')!;
    this.town = quarters(city.graph); this.land = landOf(city); this.way = new Way(city);
    this.root.addEventListener('pointerdown', (e) => { e.preventDefault(); this.wide = !this.wide; this.tap = 0.6; });
  }
  private fit(small: boolean) {
    const k = U * Math.min(LITE ? 2 : 3, devicePixelRatio || 1); if (k === this.k && small === this.small) return; this.k = k; this.small = small; const D = (this.D = small ? PHONE : DESK), n = Math.round(D * k), cv = this.g.canvas;
    this.root.style.width = this.root.style.height = D * U + 'px'; cv.width = cv.height = n; this.sprites.clear(); const make = () => { const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d')!; g.setTransform(k, 0, 0, k, n / 2, n / 2); return [c, g] as const; }, r = D / 2;
    { const [c, g] = make(), f = g.createRadialGradient(0, 0, r * 0.7, 0, 0, r); f.addColorStop(0, '#000'); f.addColorStop(0.75, 'rgba(0,0,0,.75)'); f.addColorStop(1, 'rgba(0,0,0,.12)'); g.fillStyle = f; g.beginPath(); g.arc(0, 0, r - 1, 0, 7); g.fill(); this.rim = c; }   // what is drawn fades towards the edge
    { const [c, g] = make(), f = g.createRadialGradient(0, 0, r * 0.4, 0, 0, r); f.addColorStop(0, 'rgba(9,13,19,.76)'); f.addColorStop(1, 'rgba(9,13,19,.66)'); g.fillStyle = f; g.beginPath(); g.arc(0, 0, r - 1, 0, 7); g.fill(); this.glass = c; }
  }
  private sprite(name: Icon, col: string) {
    const key = name + col; let c = this.sprites.get(key); if (c) return c; const s = Math.round((this.small ? 9.5 : 10.5) * this.k); c = document.createElement('canvas'); c.width = c.height = s; this.sprites.set(key, c); const img = new Image();
    img.onload = () => c!.getContext('2d')!.drawImage(img, 0, 0, s, s); img.src = 'data:image/svg+xml,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="${col}" stroke-width="2.1"><style>.f{fill:${col};stroke:none}</style>${iconPaths(name)}</svg>`); return c;
  }
  /** World to pixels of the design from the middle of the glass, in X, Y; true if on it. */
  private at(x: number, z: number, clampIn = false) {
    const dx = (x - this.px) * this.zoom, dz = (z - this.pz) * this.zoom, R = this.D / 2 - 6; this.X = dx * this.cs + dz * this.sn; this.Y = -dx * this.sn + dz * this.cs + (LOW - 0.5) * this.D;
    const o = Math.hypot(this.X, this.Y) / R; if (o > 1 && clampIn) { this.X /= o; this.Y /= o; } return o <= 1;
  }
  private put(name: Icon, col: string, x: number, z: number, keep = false) { if (this.at(x, z, keep) || keep) { const s = this.sprite(name, col), n = s.width / this.k; this.g.drawImage(s, this.X - n / 2, this.Y - n / 2, n, n); } }
  /** A pin: a dot with a dark edge, so that it stands clear of the streets. */
  private pin(x: number, z: number, r: number, col: string, keep = false) { if (!this.at(x, z, keep) && !keep) return; const g = this.g; g.beginPath(); g.arc(this.X, this.Y, r, 0, 7); g.lineWidth = 1.6; g.strokeStyle = 'rgba(9,13,19,.85)'; g.stroke(); g.fillStyle = col; g.fill(); }
  private wedge(c: CarBody, col: string) { if (!this.at(c.pos.x, c.pos.z)) return; const g = this.g, a = c.heading - this.turn - Math.PI / 2; g.fillStyle = col; g.beginPath(); g.moveTo(this.X, this.Y); g.arc(this.X, this.Y, 62 * this.zoom, a - 0.42, a + 0.42); g.fill(); }
  private line(P: Float32Array, a: number, b: number, col: string, w: number, fromCar = false) {
    if (b - a < 1) return; const g = this.g; g.beginPath(); if (fromCar) { this.at(this.px, this.pz); g.moveTo(this.X, this.Y); if (b - a > 1) a++; } for (let i = a; i <= b; i++) { this.at(P[i * 2], P[i * 2 + 1]); if (i === a && !fromCar) g.moveTo(this.X, this.Y); else g.lineTo(this.X, this.Y); }
    g.strokeStyle = 'rgba(9,13,19,.7)'; g.lineWidth = w + 1.8; g.stroke(); g.strokeStyle = col; g.lineWidth = w; g.stroke();
  }

  update(v: GameView, goal: Goal | null, time: number, scanner: number, small: boolean) {
    this.odd = !this.odd; if (LITE && this.odd && small === this.small) return; this.fit(small);
    const g = this.g, p = v.player, r = v.raid, race = v.race, D = this.D, k = this.k, n = g.canvas.width, dt = Math.min(Math.max(time - this.then, 0), 0.1); this.then = time;
    // out quickly, in again slowly: braking for a corner does not make it pump; a tap on it answers at once
    const to = (D * LOW) / (ahead(Math.abs(p.speed), small) * (this.wide ? 2.6 : 1)), tau = this.tap > 0 ? 0.12 : to < this.zoom ? 0.7 : 1.6; this.tap -= dt; this.zoom = this.zoom ? this.zoom * (to / this.zoom) ** (1 - Math.exp(-dt / tau)) : to;
    const h = this.northUp ? 0 : p.heading; this.turn = Number.isNaN(this.turn) || dt === 0 ? h : this.turn + wrap(h - this.turn) * (1 - Math.exp(-dt / 0.07)); this.cs = Math.cos(this.turn); this.sn = Math.sin(this.turn); this.px = p.pos.x; this.pz = p.pos.z;
    this.way.update(dt, p, race || !goal ? null : goal.at);
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, n, n);
    // ---- the town: straight in world metres
    const s = this.zoom * k, reach = (D * LOW * 1.02) / this.zoom; g.setTransform(this.cs * s, -this.sn * s, this.sn * s, this.cs * s, n / 2, n * LOW); g.translate(-this.px, -this.pz); g.lineCap = g.lineJoin = 'round';
    if (this.land) { const l = this.land; g.drawImage(l.c, l.x, l.z, l.w, l.h); }
    const seen = this.town.filter((c) => c.x0 < this.px + reach && c.x1 > this.px - reach && c.z0 < this.pz + reach && c.z1 > this.pz - reach);
    KINDS.forEach((K, i) => { const real = [4, 9, 15, 26][i] * K.share * this.zoom; g.strokeStyle = K.colour; g.lineWidth = Math.max(K.min, Math.min(K.max, real)) / this.zoom; for (const c of seen) if (c.ways[i]) g.stroke(c.ways[i]!); });
    g.setTransform(k, 0, 0, k, n / 2, n / 2);
    // ---- the way
    if (race) {   // as the lights and arrows on the road: to the next checkpoint in amber, then to the one after it
      const G = race.guide; if (G.leg) this.line(G.pts, G.at, G.n - 1, HUE.raceNext, 1.3); this.line(G.pts, 0, Math.min(G.at, G.n - 1), HUE.race, 2.4);
      for (let i = race.next + 2; i < race.checkpoints.length; i++) { const c = race.checkpoints[i]; this.pin(c.x, c.z, 1.4, HUE.race); }
    } else if (goal && this.way.n) { g.globalAlpha = goal.firm ? 1 : 0.6; this.line(this.way.pts, this.way.i, this.way.n - 1, HUE.drop, goal.firm ? 2.4 : 1.5, true); g.globalAlpha = 1; }
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'destination-in'; g.drawImage(this.rim!, 0, 0); g.globalCompositeOperation = 'destination-over'; g.drawImage(this.glass!, 0, 0); g.globalCompositeOperation = 'source-over'; g.setTransform(k, 0, 0, k, n / 2, n / 2);
    // ---- the rim, and where north is on it
    const chase = r?.pursuit === 'CHASE', R = D / 2 - 1; g.lineWidth = r?.hidden || chase ? 1.3 : 0.8; g.strokeStyle = r?.hidden ? HUE.hide : chase ? 'rgba(255,74,61,.75)' : 'rgba(244,246,248,.3)'; g.beginPath(); g.arc(0, 0, R, 0, 7); g.stroke();
    { const a = -Math.PI / 2 - this.turn, x = Math.cos(a) * (R - 6), y = Math.sin(a) * (R - 6); g.font = '600 7.5px "DIN Alternate", Bahnschrift, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(244,246,248,.7)'; g.fillText('N', x, y + 0.3); }
    // ---- places and people
    if (!race) for (const o of this.city.pois) { const ic = POI_ICON[o.kind]; if (!ic || (this.wide && o.kind !== 'fuel' && o.kind !== 'paint' && o.kind !== 'garage')) continue; g.globalAlpha = o.kind === 'garage' && !r?.canExtract ? 0.5 : 0.9; this.put(ic[0], ic[1], o.x, o.z); } g.globalAlpha = 1;
    if (r) {
      for (const b of r.breakers) if (b.fallen < 0.1 && !this.wide) this.pin(b.poi.x, b.poi.z, 1.2, HUE.breaker);
      for (const b of r.roadblocks) if (scanner > 0 || this.near(b.x, b.z, 260)) this.put('block', HUE.cop, b.x, b.z);
      if (r.impound && !r.impound.taken && (scanner > 0 || this.near(r.impound.poi.x, r.impound.poi.z, 420))) this.put('lock', HUE.impound, r.impound.poi.x, r.impound.poi.z, scanner > 0 && !r.active);
      if (!r.active) for (const j of r.jobs) if (j.state === 'waiting') this.pin(j.pickup.x, j.pickup.z, j.legal ? 2 : 2.5, j.legal ? HUE.fare : HUE.heist, !j.legal);
    }
    const lit = chase && (time * 3) % 1 < 0.5; for (const c of v.cars) if (c.role === 'cop' || c.role === 'interceptor' || c.role === 'suv') this.wedge(c, chase ? 'rgba(255,74,61,.24)' : 'rgba(154,184,255,.2)');
    for (const c of v.cars) { if (c.role === 'civ') continue; const cop = c.role !== 'rival' && c.role !== 'boss'; this.pin(c.pos.x, c.pos.z, c.role === 'suv' ? 2.8 : 2.1, !cop ? HUE.rival : !chase ? HUE.hide : lit === (c.id % 2 === 0) ? '#7ea6ff' : HUE.cop); }
    if (race) { const e = race.checkpoints[race.next + 1]; if (e && this.at(e.x, e.z, true)) this.ring(HUE.raceNext, 3, 0); }
    if (goal) { this.at(goal.at.x, goal.at.z, true); this.ring(goal.hue, 4.4, 1.7); }
    // ---- the car, and the sight ahead of it
    g.translate(0, (LOW - 0.5) * D); g.rotate(p.heading - this.turn); g.beginPath(); g.moveTo(0, -5.4); g.lineTo(3.9, 4.4); g.lineTo(0, 2.3); g.lineTo(-3.9, 4.4); g.closePath(); g.lineJoin = 'round'; g.lineWidth = 2; g.strokeStyle = 'rgba(9,13,19,.8)'; g.stroke(); g.fillStyle = '#fff'; g.fill();
  }
  private ring(col: string, r: number, dot: number) { const g = this.g; g.beginPath(); g.arc(this.X, this.Y, r, 0, 7); g.fillStyle = 'rgba(9,13,19,.7)'; g.fill(); g.lineWidth = 1.4; g.strokeStyle = col; g.stroke(); if (dot) { g.beginPath(); g.arc(this.X, this.Y, dot, 0, 7); g.fillStyle = col; g.fill(); } }
  private near(x: number, z: number, d: number) { return (x - this.px) ** 2 + (z - this.pz) ** 2 < d * d; }
}
