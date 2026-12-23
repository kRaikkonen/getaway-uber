// Touch, keyboard and gamepad into Controls. The pads are hit-tested by position, not by element: one thumb may roll from the throttle onto
// drift or nitro and hold both, the other slides between left and right without lifting.
import { T } from '../core/lang.ts';
import type { Controls } from '../core/types.ts';
import { clamp } from '../core/math.ts';
import { U, addCss, bar, cls, el, q, style, text, wireScale } from '../ui/dom.ts';
import { icon } from '../ui/icons.ts';
import css from './input.css?raw';
import { startTips, type Device } from '../ui/controls.ts';

/** What the UI tells the controls every frame, taken from the GameView. */
export interface InputContext {
  driving: boolean; stalled: boolean; crank: number; nitro: number; smokes: number;
  /** Labels of the big buttons that make sense now; '' hides one. */
  impound: string; refuel: string; tow: string; stash: string;
}
type Press = keyof Controls['press'];
type PadId = 'gas' | 'brake' | 'drift' | 'nitro' | 'smoke' | 'camera' | 'engine';
interface Pad { id: PadId; el: HTMLElement; x: number; y: number; w: number; h: number; round: boolean }
interface Finger { origin: PadId | null; on: Set<PadId> }

const KEYS: Record<string, Press> = { KeyC: 'camera', KeyE: 'smoke', KeyG: 'impound', KeyH: 'refuel', KeyT: 'tow', KeyQ: 'stash', KeyB: 'horn', Escape: 'pause', KeyP: 'pause' };
// B and RB (1 and 5) are the nitro
const PADKEYS: [number, Press | 'mute'][] = [[15, 'impound'], [3, 'camera'], [4, 'smoke'], [8, 'mute'], [9, 'pause'], [10, 'horn'], [12, 'refuel'], [13, 'tow'], [14, 'stash']];
const KEYLABEL = { impound: 'G', refuel: 'H', tow: 'T', stash: 'Q' }, PADLABEL = { impound: '→', refuel: '↑', tow: '↓', stash: '←' };
const noPress = (): Controls['press'] => ({ smoke: false, engine: false, camera: false, impound: false, refuel: false, tow: false, stash: false, horn: false, pause: false, crank: false });

export class Input {
  readonly controls: Controls = { steer: 0, throttle: 0, brake: 0, handbrake: 0, nitro: false, press: noPress() };
  /** The last device used was the touch screen: its controls are shown while driving. */
  touch = matchMedia('(pointer: coarse)').matches;
  /** ... or a gamepad; for the page that explains the controls and the labels of the big buttons. */
  pad = false;
  get device(): Device { return this.pad ? 'pad' : this.touch ? 'touch' : 'keys'; }
  /** M / the gamepad's back button (not part of Controls): the UI reads and clears it. */
  mute = false;
  /** Called inside the first gesture (iOS lets sound start only there). */
  onGesture: (() => void) | null = null;
  private keys = new Set<string>();
  private queued = new Set<Press>();
  private kb = 0; private slide = 0; private steer = 0;
  private fingers = new Map<number, Finger>();
  private steerId = -1; private centre = 0;
  private held = new Set<PadId>();
  private pads: Pad[] = [];
  private padWas: boolean[] = [];
  private ctx: InputContext = { driving: false, stalled: false, crank: 0, nitro: 0, smokes: 0, impound: '', refuel: '', tow: '', stash: '' };
  private playing = false;
  private readonly root: HTMLElement; private zone: HTMLElement; private rocker: HTMLElement; private needle: HTMLElement;
  private ctxBtn = {} as Record<'impound' | 'refuel' | 'tow' | 'stash', HTMLElement>;

  constructor(host: HTMLElement) {
    wireScale(); addCss(css, 'css-input');
    const pad = (id: PadId, label: string, ic: Parameters<typeof icon>[0], extra = '') => `<div class="pad ${id}" data-pad="${id}">${extra}${icon(ic)}<b>${label}</b></div>`;
    const ring = '<svg class="ring" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30"/><circle class="v" cx="32" cy="32" r="30" pathLength="100"/></svg>';
    this.root = el(`<div id="touch">
      <div class="steer-zone"><div class="rocker">${icon('left')}${icon('right')}<i class="needle"></i></div></div>
      <div class="pad-zone">${pad('nitro', T('氮气'), 'nitro', ring)}${pad('smoke', '', 'smoke', '<em>0</em>')}${pad('engine', T('熄火'), 'engine', '<u></u>')}${pad('camera', '', 'camera')}${pad('drift', T('漂移'), 'drift')}${pad('brake', T('刹车'), 'brake')}${pad('gas', T('油门'), 'gas')}</div>
      <div class="ctx">
        <button class="cx gold" data-p="impound">${icon('unlock')}<span></span><kbd>G</kbd></button>
        <button class="cx" data-p="stash">${icon('safe')}<span></span><kbd>Q</kbd></button>
        <button class="cx" data-p="refuel">${icon('fuel')}<span></span><kbd>H</kbd></button>
        <button class="cx" data-p="tow">${icon('tow')}<span></span><kbd>T</kbd></button>
      </div><div class="tips"><button><b>${T('操作')}</b><kbd>K</kbd>${icon('next')}</button><div></div></div></div>`);
    q(this.root, '.tips button').addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); this.foldTips(); });
    host.append(this.root);
    this.zone = q(this.root, '.steer-zone'); this.rocker = q(this.root, '.rocker'); this.needle = q(this.root, '.needle');
    for (const n of this.root.querySelectorAll<HTMLElement>('.pad')) { const id = n.dataset.pad as PadId; this.pads.push({ id, el: n, x: 0, y: 0, w: 0, h: 0, round: !['gas', 'brake', 'drift'].includes(id) }); }
    for (const n of this.root.querySelectorAll<HTMLElement>('.cx')) {
      const p = n.dataset.p as 'impound'; this.ctxBtn[p] = n;
      n.addEventListener('pointerdown', (e) => { e.preventDefault(); this.queued.add(p); });
    }
    this.wireSteer(); this.wirePads(q(this.root, '.pad-zone')); this.wireGlobal();
  }

  // ------------------------------------------------------------------ touch
  private wireSteer() {
    const z = this.zone;
    const at = (e: PointerEvent) => {
      const reach = 84 * U, dx = e.clientX - this.centre;
      if (dx > reach) this.centre = e.clientX - reach; else if (dx < -reach) this.centre = e.clientX + reach;   // the middle follows a far thumb: turning back is always short
      const d = e.clientX - this.centre, t = clamp((Math.abs(d) - 7 * U) / (46 * U), 0, 1);
      this.slide = Math.sign(d) * t ** 1.25;
    };
    z.addEventListener('pointerdown', (e) => {
      e.preventDefault(); if (this.steerId >= 0) return;
      this.steerId = e.pointerId; try { z.setPointerCapture(e.pointerId); } catch { /* synthetic */ }
      const r = this.rocker.getBoundingClientRect(); this.centre = r.left + r.width / 2;
      at(e); cls(this.rocker, 'down', true);
    });
    z.addEventListener('pointermove', (e) => { if (e.pointerId === this.steerId) at(e); });
    const up = (e: PointerEvent) => { if (e.pointerId === this.steerId) { this.steerId = -1; this.slide = 0; cls(this.rocker, 'down', false); } };
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture'] as const) z.addEventListener(t, up);
  }
  private measure() {
    for (const p of this.pads) { const r = p.el.getBoundingClientRect(); p.x = r.left; p.y = r.top; p.w = r.width; p.h = r.height; }
  }
  private dist(p: Pad, x: number, y: number) {
    if (p.w === 0) return 1e9;
    if (p.round) return Math.hypot(x - p.x - p.w / 2, y - p.y - p.h / 2) - p.w / 2;
    return Math.hypot(Math.max(p.x - x, 0, x - p.x - p.w), Math.max(p.y - y, 0, y - p.y - p.h));
  }
  private press(id: PadId) {
    const s = this.ctx.stalled;
    if (id === 'smoke') this.queued.add('smoke'); else if (id === 'camera') this.queued.add('camera'); else if (id === 'engine') this.queued.add(s ? 'crank' : 'engine');
    if (id === 'gas' && s) this.queued.add('crank');
  }
  /** Which pads a finger holds: the nearest within reach, the throttle too when the thumb came from it or lies across the gap. */
  private place(f: Finger, x: number, y: number) {
    let best: Pad | null = null, bd = 18 * U, gas = 1e9, drift = 1e9, nitro = 1e9;
    for (const p of this.pads) {
      const d = this.dist(p, x, y);
      if (p.id === 'gas') gas = d; else if (p.id === 'drift') drift = d; else if (p.id === 'nitro') nitro = d;
      if (d < bd) { bd = d; best = p; }
    }
    const was = f.on, on = new Set<PadId>();
    if (!best) { if (was.size && Math.min(gas, drift, nitro) < 60 * U) return; }
    else {
      if (f.origin === null) f.origin = best.id;
      const tap = best.id === 'camera' || best.id === 'engine';
      if (!tap || f.origin === best.id) on.add(best.id);
      const wide = 20 * U;
      if (gas < wide && drift < wide) { on.add('gas'); on.add('drift'); }
      if (f.origin === 'gas' && best.id !== 'brake') on.add('gas');
    }
    for (const id of on) if (!was.has(id)) this.press(id);
    f.on = on; this.refresh();
  }
  private refresh() {
    this.held.clear(); for (const f of this.fingers.values()) for (const id of f.on) this.held.add(id);
    for (const p of this.pads) cls(p.el, 'down', this.held.has(p.id));
  }
  private wirePads(z: HTMLElement) {
    z.addEventListener('pointerdown', (e) => {
      e.preventDefault(); try { z.setPointerCapture(e.pointerId); } catch { /* synthetic */ }
      this.measure();
      const f: Finger = { origin: null, on: new Set() }; this.fingers.set(e.pointerId, f); this.place(f, e.clientX, e.clientY);
    });
    z.addEventListener('pointermove', (e) => { const f = this.fingers.get(e.pointerId); if (f) this.place(f, e.clientX, e.clientY); });
    const up = (e: PointerEvent) => { if (this.fingers.delete(e.pointerId)) this.refresh(); };
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture'] as const) z.addEventListener(t, up);
  }
  private release() { this.fingers.clear(); this.held.clear(); this.steerId = -1; this.slide = 0; cls(this.rocker, 'down', false); for (const p of this.pads) cls(p.el, 'down', false); }

  // ------------------------------------------------------------------ keys, and everything iOS does with a finger that is not driving
  private wireGlobal() {
    const gesture = () => this.onGesture?.();
    addEventListener('pointerdown', (e) => { if (e.pointerType === 'touch') { this.touch = true; this.pad = false; } gesture(); }, { capture: true });
    addEventListener('touchend', gesture, { capture: true, passive: true });
    addEventListener('keydown', (e) => {
      gesture();
      if (e.target instanceof HTMLInputElement || e.metaKey || e.ctrlKey) return;
      this.touch = this.pad = false; this.keys.add(e.code);
      if (/^Arrow|^Space$|^Tab$/.test(e.code)) e.preventDefault();
      if (e.repeat) return;
      if (KEYS[e.code]) this.queued.add(KEYS[e.code]);
      if (e.code === 'KeyM') this.mute = true;
      if (e.code === 'KeyK' && this.playing) this.foldTips();
      if (e.code === 'KeyF') this.queued.add(this.ctx.stalled ? 'crank' : 'engine');
      if ((e.code === 'KeyW' || e.code === 'ArrowUp') && this.ctx.stalled) this.queued.add('crank');
    });
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('blur', () => { this.keys.clear(); this.release(); });
    for (const t of ['gesturestart', 'gesturechange', 'dblclick', 'contextmenu', 'selectstart', 'dragstart']) document.addEventListener(t, (e) => e.preventDefault(), { passive: false });
    document.addEventListener('touchmove', (e) => { if (!(e.target as Element).closest?.('.scroll')) e.preventDefault(); }, { passive: false });
    for (const n of [this.zone, q(this.root, '.pad-zone')]) n.addEventListener('touchstart', (e) => e.preventDefault(), { passive: false });
  }

  // ------------------------------------------------------------------ every frame
  /** From the UI: which big buttons to show, how full the nitro is, whether every tap now cranks the engine. */
  sync(c: InputContext) {
    Object.assign(this.ctx, c);
    const r = this.root;
    cls(r, 'on', c.driving); cls(r, 'fingers', c.driving && this.touch); cls(r, 'stalled', c.stalled);
    if (!c.driving) { if (this.fingers.size || this.steerId >= 0) this.release(); return; }
    for (const k of ['impound', 'refuel', 'tow', 'stash'] as const) { const n = this.ctxBtn[k]; cls(n, 'show', !!c[k]); if (c[k]) text(n.children[1] as HTMLElement, c[k]); }
    const d = this.device, L = d === 'pad' ? PADLABEL : KEYLABEL; if (d !== this.told) { this.told = d; for (const k of ['impound', 'refuel', 'tow', 'stash'] as const) text(q(this.ctxBtn[k], 'kbd'), L[k]); this.tips(d); }
    if (!this.touch) return;
    style(q2(r, '.ring .v'), 'stroke-dashoffset', String(100 - Math.round(clamp(c.nitro, 0, 1) * 50) * 2));
    cls(this.pads[0].el, 'empty', c.nitro < 0.04);
    text(q2(r, '.smoke em'), String(c.smokes)); cls(this.pads[1].el, 'empty', c.smokes < 1);
    text(q2(r, '.engine b'), c.stalled ? T('点火') : T('熄火')); bar(q2(r, '.engine u'), c.stalled ? c.crank : 0);
  }
  private told: Device | '' = ''; private tipT = 0; private tipsLeft = 3;
  /** The main keys, in the corner: a small tab that opens and folds (K, R3 or a click). The first few runs open it for a while; what the player chose stays. */
  private tips(d: Device) {
    const n = q(this.root, '.tips'); cls(n, 'on', d !== 'touch'); if (d === 'touch') return;
    let own: string | null = null; try { own = localStorage.getItem('getaway.tipsOpen'); } catch { /* private mode */ }
    q(n, 'div').innerHTML = startTips(d); text(q(n, 'kbd'), d === 'pad' ? 'R3' : 'K');
    const first = own === null && this.tipsLeft > 0; this.tipT = first ? 14 : 0; cls(n, 'open', first || own === '1');
  }
  private foldTips() {
    const n = q(this.root, '.tips'), open = !n.classList.contains('open'); if (!n.classList.contains('on')) return;
    this.tipT = 0; cls(n, 'open', open); try { localStorage.setItem('getaway.tipsOpen', open ? '1' : '0'); } catch { /* private mode */ }
  }
  start() { try { this.tipsLeft = 3 - (+localStorage.getItem('getaway.tips')! || 0); if (this.tipsLeft > 0 && !this.touch) localStorage.setItem('getaway.tips', String(4 - this.tipsLeft)); } catch { /* private mode */ } this.told = ''; }
  read(dt: number, playing: boolean): Controls {
    if (playing && this.tipT > 0 && (this.tipT -= dt) <= 0) cls(q(this.root, '.tips'), 'open', false);
    const c = this.controls, k = this.keys;
    this.playing = playing;
    const dir = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0);
    this.kb = approach(this.kb, dir, (dir === 0 ? 7 : Math.sign(dir) !== Math.sign(this.kb) ? 9 : 3.6) * dt);
    const s = this.slide, away = Math.abs(s) > Math.abs(this.steer) && Math.sign(s) === (Math.sign(this.steer) || Math.sign(s));
    this.steer = approach(this.steer, s, (away ? 5.5 : 11) * dt);
    let steer = Math.abs(this.steer) > Math.abs(this.kb) ? this.steer : this.kb;
    const h = this.held;
    let gas = k.has('KeyW') || k.has('ArrowUp') || h.has('gas') ? 1 : 0, brake = k.has('KeyS') || k.has('ArrowDown') || h.has('brake') ? 1 : 0;
    let hand = k.has('Space') || h.has('drift') ? 1 : 0, nitro = k.has('ShiftLeft') || k.has('ShiftRight') || h.has('nitro');
    const pads = navigator.getGamepads?.();
    if (pads) for (let i = 0; i < pads.length; i++) {
      const p = pads[i]; if (!p?.connected || p.buttons.length < 8 || (p.mapping !== 'standard' && p.buttons.length < 10)) continue;   // an unknown pad of that many buttons is numbered the same way as a rule
      const ax = p.axes[0], a = Math.max(0, (Math.abs(ax) - 0.09) / 0.91) ** 1.4 * Math.sign(ax);
      if (Math.abs(a) > Math.abs(steer)) steer = a;
      if (Math.abs(a) > 0.25 || p.buttons.some((b) => b.pressed)) { this.pad = true; this.touch = false; }
      gas = Math.max(gas, p.buttons[7].value); brake = Math.max(brake, p.buttons[6].value);
      hand = Math.max(hand, p.buttons[0].pressed ? 1 : 0); nitro ||= p.buttons[5].pressed || p.buttons[1].pressed;
      for (const [b, name] of PADKEYS) { const on = !!p.buttons[b]?.pressed; if (on && !this.padWas[b]) { if (name === 'mute') this.mute = true; else this.queued.add(name); } this.padWas[b] = on; }
      const r3 = !!p.buttons[11]?.pressed; if (r3 && !this.padWas[11] && playing) this.foldTips(); this.padWas[11] = r3;
      const x = p.buttons[2].pressed; if (x && !this.padWas[2]) this.queued.add(this.ctx.stalled ? 'crank' : 'engine'); this.padWas[2] = x;
      break;
    }
    c.steer = playing ? clamp(steer, -1, 1) : 0; c.throttle = playing ? gas : 0; c.brake = playing ? brake : 0; c.handbrake = playing ? hand : 0; c.nitro = playing && nitro;
    for (const p of this.queued) if (playing || p === 'pause') c.press[p] = true;
    this.queued.clear();
    if (this.touch && this.ctx.driving) style(this.needle, 'transform', `translateX(${Math.round(c.steer * 40) / 10 * 1.1}em)`);
    return c;
  }
  /** After everybody has seen the presses of this frame. */
  endFrame() { const p = this.controls.press; for (const k in p) p[k as Press] = false; }
  /** A press from elsewhere on the screen (the UI's pause button). */
  tap(p: Press) { if (this.playing || p === 'pause') this.queued.add(p); }
}
const approach = (v: number, to: number, step: number) => (Math.abs(to - v) <= step ? to : v + Math.sign(to - v) * step);
const found = new WeakMap<HTMLElement, Map<string, HTMLElement>>();
/** querySelector once, then from memory. */
function q2(r: HTMLElement, s: string) { let m = found.get(r); if (!m) found.set(r, (m = new Map())); let n = m.get(s); if (!n) m.set(s, (n = q(r, s))); return n; }
