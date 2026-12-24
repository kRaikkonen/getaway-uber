// Pointers to places: a fine icon on a thin stem over what is on the screen; at the edge, with an arrowhead and its name, what is not.
import { T as say } from '../core/lang.ts';
import type { CityQuery, GameView, Poi, PoiKind } from '../core/types.ts';
import { LEGAL_HEAT } from '../game/data.ts';
import { SAFE, U, cls, el, html, q, style, text } from './dom.ts';
import { icon, type Icon } from './icons.ts';
import { HUE } from './radar.ts';

export interface Mark { x: number; y: number; z: number; icon: Icon; hue: string; label: string; main: boolean; edge: boolean; d: number }
export interface Projector { project(x: number, y: number, z: number): [number, number, boolean] }

/** What is worth pointing at now, the most important first. */
export class Targets {
  readonly list: Mark[] = Array.from({ length: 10 }, () => ({ x: 0, y: 0, z: 0, icon: 'flag', hue: '', label: '', main: false, edge: false, d: 0 }));
  n = 0;
  constructor(private city: CityQuery) {}
  get main(): Mark | null { return this.n && this.list[0].main ? this.list[0] : null; }
  private add(x: number, y: number, z: number, ic: Icon, hue: string, label: string, main: boolean, edge: boolean, v: GameView) {
    if (this.n >= this.list.length) return;
    const m = this.list[this.n++], p = v.player.pos; m.x = x; m.y = y; m.z = z; m.icon = ic; m.hue = hue; m.label = label; m.main = main; m.edge = edge; m.d = Math.hypot(x - p.x, z - p.z);
  }
  private nearest(kind: PoiKind, v: GameView): Poi | null {
    let b: Poi | null = null, bd = 1e12; const p = v.player.pos;
    for (const o of this.city.pois) if (o.kind === kind) { const d = (o.x - p.x) ** 2 + (o.z - p.z) ** 2; if (d < bd) { bd = d; b = o; } }
    return b;
  }
  private poi(kind: PoiKind, ic: Icon, hue: string, label: string, main: boolean, edge: boolean, v: GameView) { const o = this.nearest(kind, v); if (o) this.add(o.x, o.y, o.z, ic, hue, label, main, edge, v); }
  update(v: GameView) {
    this.n = 0; const r = v.raid, race = v.race, s = v.survival;
    if (race) { const c = race.checkpoints[race.next]; if (c) this.add(c.x, c.y, c.z, 'flag', HUE.race, race.next >= race.checkpoints.length - 1 ? say('终点') : say`检查点 ${race.next + 1}`, true, true, v); return; }
    if (!r) return;
    const hot = r.heat > 0.05;
    if (r.active) this.add(r.active.dropoff.x, r.active.dropoff.y, r.active.dropoff.z, r.active.legal ? 'person' : 'bag', HUE.drop, r.active.legal ? say('下车点') : say('交接点'), true, true, v);
    else if (r.canExtract && (r.earned > 0 || r.trunk.length + r.safe.length > 0 || r.impound?.taken)) this.poi('garage', 'garage', HUE.garage, say('绿色车库'), true, true, v);
    if (hot && r.pursuit !== 'CLEAR') { this.poi('hide', 'hide', HUE.hide, say('藏身处'), !this.n, true, v); this.poi('paint', 'spray', HUE.paint, say('喷漆店'), false, !r.active, v); }
    if (!r.active) {
      let nf = -1, nh = -1, bf = 1e9, bh = 1e9; const p = v.player.pos;
      for (let i = 0; i < r.jobs.length; i++) { const j = r.jobs[i]; if (j.state !== 'waiting') continue; const d = Math.hypot(j.pickup.x - p.x, j.pickup.z - p.z); if (j.legal) { if (d < bf) { bf = d; nf = i; } } else if (d < bh) { bh = d; nh = i; } }
      if (nh >= 0) { const j = r.jobs[nh]; this.add(j.pickup.x, j.pickup.y, j.pickup.z, 'bag', HUE.heist, say('劫案'), !this.n, true, v); }
      if (nf >= 0 && r.heat < LEGAL_HEAT) { const j = r.jobs[nf]; this.add(j.pickup.x, j.pickup.y, j.pickup.z, 'person', HUE.fare, say('乘客'), !this.n, true, v); }
      const im = r.impound; if (im && !im.taken) { const d = Math.hypot(im.poi.x - p.x, im.poi.z - p.z); if (d < 350 || v.profile.turf.scanner > 0) this.add(im.poi.x, im.poi.y, im.poi.z, 'lock', HUE.impound, say('扣押的传奇车'), false, d < 700, v); }
    }
    const dry = !!s && s.fuel < s.tank * 0.28;
    if (s && (dry || s.durability < s.durabilityMax * 0.4)) {   // both kinds of shop mend the car, only one fills the tank: the nearer that will do; next to the main thing, as only the first two at an edge are shown
      const p = v.player.pos, far = (o: { x: number; z: number } | null | undefined) => (o ? Math.hypot(o.x - p.x, o.z - p.z) : 1e9), spray = !dry && far(this.nearest('paint', v)) < far(this.nearest('fuel', v));
      if (spray) { const L = this.list, k = L.findIndex((m, i) => i < this.n && m.icon === 'spray'); if (k >= 0) L.splice(--this.n, 0, ...L.splice(k, 1)); this.poi('paint', 'spray', HUE.paint, say('喷漆店 · 修车'), false, true, v); } else this.poi('fuel', 'fuel', HUE.fuel, say('加油站 · 修车'), false, true, v);
      const L = this.list, i = this.n - 1; if (i > 1 && L[i].icon === (spray ? 'spray' : 'fuel')) L.splice(1, 0, ...L.splice(i, 1));
    }
  }
}

interface Node { el: HTMLElement; ic: HTMLElement; tx: HTMLElement; nm: HTMLElement; ar: HTMLElement; x: number; y: number; live: boolean; /** behind a more important one on the screen */ under: boolean }
export class Markers {
  readonly root = el('<div class="marks"></div>');
  private nodes: Node[] = [];
  constructor(n = 10) {
    for (let i = 0; i < n; i++) { const e = el('<div class="mk"><i class="ar"></i><div class="bx"><i class="ic"></i><p><b class="num"></b><span></span></p></div></div>'); this.root.append(e); this.nodes.push({ el: e, ic: q(e, '.ic'), tx: q(e, 'b'), nm: q(e, 'span'), ar: q(e, '.ar'), x: 0, y: 0, live: false, under: false }); }
  }
  hide() { for (const n of this.nodes) { cls(n.el, 'on', false); n.live = false; } }
  update(dt: number, t: Targets, v: GameView, cam: Projector, touch: boolean) {
    // the edges: left under the money, right under the map (touch) or the buttons, above what the thumbs hold
    const W = innerWidth, H = innerHeight, u = U, L = SAFE.l + 14 * u, R = W - SAFE.r - 14 * u, T = SAFE.t + (H > W ? 246 : touch ? 124 : 112) * u, B = H - SAFE.b - (touch ? 172 : 60) * u, k = 1 - Math.exp(-14 * dt), p = v.player;
    let onL = 0, onR = 0;
    for (let i = 0; i < this.nodes.length; i++) {
      const n = this.nodes[i]; if (i >= t.n) { cls(n.el, 'on', false); n.live = false; continue; }
      const m = t.list[i], s = cam.project(m.x, m.y + 3.2, m.z);
      const on = s[2] && s[0] > L + 40 * u && s[0] < R - 40 * u && s[1] > SAFE.t + 84 * u && s[1] < H - 76 * u;
      if ((!on && !m.edge) || (on && v.race)) {   // in a race the light and the arrows on the road mark the place; only what is off the screen gets a sign
        cls(n.el, 'on', false); n.live = false; continue; }
      if (on) { const w = (n.under ? 62 : 48) * u; n.under = false; for (let j = 0; j < i; j++) { const o = this.nodes[j]; if (o.live && !o.el.$c?.edge && Math.abs(o.x - s[0]) < w && Math.abs(o.y - s[1]) < w) n.under = true; } if (n.under) { cls(n.el, 'on', false); n.live = false; continue; } }
      let x = s[0], y = s[1], rel = 0;
      if (!on) {
        rel = Math.atan2(m.x - p.pos.x, -(m.z - p.pos.z)) - p.heading; rel = Math.atan2(Math.sin(rel), Math.cos(rel));
        const right = s[2] ? s[0] > W / 2 : rel > 0;
        if ((right ? onR : onL) >= 2) { cls(n.el, 'on', false); n.live = false; continue; }
        // under one another at the edge; on a phone the right thumb's buttons begin lower down, so side by side under the map
        if (right && touch) { x = R - onR * 112 * u; y = T; onR++; } else if (right) { x = R; y = T + onR * 38 * u; onR++; } else { x = L; y = Math.min(B, T + onL * 38 * u); onL++; }
        cls(n.el, 'rt', right);
      }
      if (!n.live || n.el.$c?.edge === on) { n.x = x; n.y = y; n.live = true; } else if (on) { n.x += (x - n.x) * Math.min(1, k * 3); n.y += (y - n.y) * Math.min(1, k * 3); } else { n.x += (x - n.x) * k; n.y += (y - n.y) * k; }
      style(n.el, 'transform', `translate3d(${n.x.toFixed(1)}px,${n.y.toFixed(1)}px,0)`);
      style(n.el, '--hue', m.hue); html(n.ic, icon(m.icon)); cls(n.el, 'on', true); cls(n.el, 'edge', !on); cls(n.el, 'main', m.main); cls(n.el, 'far', on && !m.main && m.d > 420);
      const d = m.d < 100 ? Math.round(m.d / 5) * 5 : Math.round(m.d / 10) * 10; text(n.tx, d < 1000 ? d + ' m' : (d / 1000).toFixed(1) + ' km'); text(n.nm, m.label);
      if (!on) style(n.ar, 'transform', `rotate(${Math.round(rel * 57.3 / 3) * 3}deg)`);
    }
  }
}
