// Photo mode, after the rally game's (render/photoMode.ts there): time stands still, the display is gone and the camera flies free from
// where it was. 0 or F4 in and out. Drag to look, W A S D to move, Q / E down / up, Shift fast, Alt slow, the wheel for the lens, Backspace
// for the first lens, H hides the writing, Enter or F12 takes the picture. By touch: one finger looks, two move, their distance is the lens.
import { T } from '../core/lang.ts';
import * as THREE from 'three/webgpu';
import { addCss, cls, el, q } from './dom.ts';
import css from './photo.css?raw';

const MOVE = 6, LOOK = 0.12 * Math.PI / 180, FOV_MIN = 8, FOV_MAX = 100, UP = 89 * Math.PI / 180;
/** Where the camera may go: puts the point back inside. */
export type Bounds = (p: THREE.Vector3) => void;

export class PhotoMode {
  active = false; busy = false;
  private yaw = 0; private pitch = 0; private first = 60; private fov = 60; private wheel = 0; private keys = new Set<string>(); private cam: THREE.PerspectiveCamera | null = null; private bounds: Bounds = () => {};
  private at = new Map<number, [number, number]>(); private dx = 0; private dy = 0; private mx = 0; private my = 0; private pinch = 1;
  private e = new THREE.Euler(); private v = new THREE.Vector3(); private said = 0; private readonly root: HTMLElement;
  /** toggle: 0 was pressed or the button; shoot: takes the picture and says what became of it. */
  constructor(host: HTMLElement, private toggle: () => void, private shoot: () => Promise<string>) {
    addCss(css, 'css-photo'); const r = (this.root = el(`<div class="photo"><div class="tip"></div><div class="does"><button data-a="hide">${T('隐藏文字')}</button><button data-a="exit">${T('退出')}</button><button class="shoot" data-a="shoot">${T('拍下')}</button></div><div class="said"></div></div>`)); host.append(r);
    r.addEventListener('pointerdown', (e) => { if ((e.target as Element).closest('button')) return; if (r.classList.contains('bare') && e.pointerType === 'touch' && !this.at.size) cls(r, 'bare', false); try { r.setPointerCapture(e.pointerId); } catch { /* synthetic */ } this.at.set(e.pointerId, [e.clientX, e.clientY]); });
    r.addEventListener('pointermove', (e) => {
      const p = this.at.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1];
      if (this.at.size === 1) { this.dx += dx; this.dy += dy; } else {
        const o = [...this.at].find(([id]) => id !== e.pointerId)![1], was = Math.hypot(p[0] - o[0], p[1] - o[1]), now = Math.hypot(e.clientX - o[0], e.clientY - o[1]);
        this.mx += dx / 2; this.my += dy / 2; if (was > 20 && now > 20) this.pinch *= now / was;
      }
      p[0] = e.clientX; p[1] = e.clientY;
    });
    for (const t of ['pointerup', 'pointercancel', 'lostpointercapture'] as const) r.addEventListener(t, (e) => this.at.delete(e.pointerId));
    r.addEventListener('wheel', (e) => { this.wheel += Math.sign(e.deltaY); e.preventDefault(); }, { passive: false });
    r.addEventListener('click', (e) => { const a = (e.target as Element).closest<HTMLElement>('button')?.dataset.a; if (a === 'exit') this.toggle(); else if (a === 'hide') this.hide(); else if (a === 'shoot') this.take(); });
    // before everybody else: while it is on, no key drives the car or opens a menu
    addEventListener('keydown', (e) => {
      if (e.ctrlKey || e.metaKey || e.target instanceof HTMLInputElement) return; const c = e.code, own = c === 'Digit0' || c === 'Numpad0' || c === 'F4';
      if (!this.active) { if (own && !e.altKey) { e.preventDefault(); if (!e.repeat) this.toggle(); } return; }
      if (/^F([1235-9]|1[01])$/.test(c)) return; e.preventDefault(); e.stopImmediatePropagation(); this.keys.add(c); if (e.repeat) return;
      if (own || c === 'Escape') this.toggle(); else if (c === 'Enter' || c === 'NumpadEnter' || c === 'F12') this.take(); else if (c === 'KeyH') this.hide(); else if (c === 'Backspace') this.fov = this.first;
    }, true);
    addEventListener('keyup', (e) => this.keys.delete(e.code), true); addEventListener('blur', () => { this.keys.clear(); this.at.clear(); });
  }
  private hide() { cls(this.root, 'bare', !this.root.classList.contains('bare')); }
  private take() { if (this.busy) return; this.busy = true; void this.shoot().catch((e) => { console.warn('[photo]', e); return T('拍照失败'); }).then((s) => { this.busy = false; this.say(s); }); }
  private say(s: string) { const n = q(this.root, '.said'); n.textContent = s; n.classList.add('on'); clearTimeout(this.said); this.said = setTimeout(() => n.classList.remove('on'), 2600) as unknown as number; }

  enter(cam: THREE.PerspectiveCamera, touch: boolean, bounds: Bounds) {
    this.active = true; this.cam = cam; this.bounds = bounds; this.first = this.fov = cam.fov; this.e.setFromQuaternion(cam.quaternion, 'YXZ'); this.yaw = this.e.y; this.pitch = this.e.x;
    this.keys.clear(); this.at.clear(); this.dx = this.dy = this.mx = this.my = this.wheel = 0; this.pinch = 1; cls(this.root, 'bare', false); cls(this.root, 'on', true);
    q(this.root, '.tip').innerHTML = (touch ? [[T('单指'), T('转镜头')], [T('双指'), T('移动')], [T('捏合'), T('变焦')]] : [[T('拖动'), T('转镜头')], ['W A S D', T('移动')], ['Q / E', T('降 / 升')], ['Shift / Alt', T('快 / 慢')], [T('滚轮'), T('变焦')], ['H', T('隐藏文字')], ['Enter', T('拍下')], ['0', T('退出')]]).map(([k, t]) => `<span><b>${k}</b>${t}</span>`).join('');
  }
  exit() { this.active = false; cls(this.root, 'on', false); this.keys.clear(); const c = this.cam; if (c) { c.fov = this.first; c.updateProjectionMatrix(); } this.cam = null; }
  /** Each frame while active, in real time. */
  update(dt: number) {
    const c = this.cam; if (!c) return; dt = Math.min(dt, 0.1); const k = this.keys, has = (a: string) => k.has(a), zoom = Math.min(1, this.fov / 60);   // a long lens turns slower
    this.yaw -= this.dx * LOOK * zoom; this.pitch = THREE.MathUtils.clamp(this.pitch - this.dy * LOOK * zoom, -UP, UP);
    this.fov = THREE.MathUtils.clamp((this.fov + this.wheel * 2) / this.pinch, FOV_MIN, FOV_MAX); if (Math.abs(c.fov - this.fov) > 1e-4) { c.fov = this.fov; c.updateProjectionMatrix(); }
    c.up.set(0, 1, 0); c.quaternion.setFromEuler(this.e.set(this.pitch, this.yaw, 0, 'YXZ'));
    const on = (a: string, b: string) => (has(a) || has(b) ? 1 : 0), m = this.v.set(on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft'), 0, on('KeyS', 'ArrowDown') - on('KeyW', 'ArrowUp')).applyQuaternion(c.quaternion);
    m.y += on('KeyE', 'PageUp') - on('KeyQ', 'PageDown'); if (m.lengthSq() > 1e-6) c.position.addScaledVector(m.normalize(), MOVE * (on('ShiftLeft', 'ShiftRight') ? 5 : 1) * (on('AltLeft', 'AltRight') ? 0.2 : 1) * dt);
    if (this.mx || this.my) c.position.add(this.v.set(-this.mx * 0.03, 0, -this.my * 0.03).applyQuaternion(c.quaternion));
    this.dx = this.dy = this.mx = this.my = this.wheel = 0; this.pinch = 1; this.bounds(c.position); c.updateMatrixWorld();
  }
}
/** Gives the picture to the player: on a phone the share sheet (into the photos), else a file. */
export async function handOver(blob: Blob, touch: boolean): Promise<string> {
  const d = new Date(), p = (n: number) => String(n).padStart(2, '0'), name = `getaway_${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}_${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}.png`;
  if (touch) { const file = new File([blob], name, { type: 'image/png' }); if (navigator.canShare?.({ files: [file] })) { try { await navigator.share({ files: [file] }); return T('已交给系统保存'); } catch (e) { if ((e as Error).name === 'AbortError') return T('没有保存'); } } }
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 20000); return T`已保存 ${name}`;
}
