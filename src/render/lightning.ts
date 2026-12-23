// Lightning in heavy rain, after the original's (weather/lightning.ts): strikes at random round the camera, a quarter of them close; 2 - 5
// return strokes; the cloud deck lights up around the flash, the street is lit through U.flash, and a near strike shows its channel.
import * as THREE from 'three/webgpu';
import { abs, attribute, exp, float, mix, uniform, varying, vec3, vec4 } from 'three/tsl';
import { clamp, lerp } from '../core/math';
import { U } from './kit';

const STROKES = 5, VERTS = 2048, INDEX = 4608, rnd = (a: number, b: number) => a + Math.random() * (b - a), int = (a: number, b: number) => Math.floor(rnd(a, b));
const inBall = (o: THREE.Vector3) => { do o.set(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)); while (o.lengthSq() > 1); return o; };

export class Lightning {
  readonly bolt: THREE.Mesh;
  /** a strike: metres away, energy 0.6 .. 1.5, return strokes, from the left -1 .. 1 right */
  onStrike: ((dist: number, energy: number, strokes: number, pan: number) => void) | null = null;
  private wait = -1; private on = false; private t = 0; private n = 0; private at = new Float32Array(STROKES); private strength = 0; private seen = 0; private glow = uniform(0);
  private ground = new THREE.Vector3(); private cloud = new THREE.Vector3(); private v = new THREE.Vector3();
  private pos = new THREE.BufferAttribute(new Float32Array(VERTS * 3), 3); private side = new THREE.BufferAttribute(new Float32Array(VERTS), 1); private lit = new THREE.BufferAttribute(new Float32Array(VERTS), 1); private index = new THREE.BufferAttribute(new Uint16Array(INDEX), 1); private nv = 0; private ni = 0;

  constructor() {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', this.pos); g.setAttribute('bU', this.side); g.setAttribute('bA', this.lit); g.setIndex(this.index); g.setDrawRange(0, 3);
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false }); m.blending = THREE.CustomBlending; m.blendSrc = m.blendDst = THREE.OneFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
    const x: any = abs(varying(attribute('bU', 'float')) as any), core: any = exp(x.mul(x).mul(-6)), hot: any = exp(x.mul(x).mul(-40)), v3: any = vec3, v4: any = vec4;
    m.fragmentNode = v4((mix as any)(v3(0.571, 0.674, 1), v3(1, 1, 1), hot).mul(core.add(hot)).mul((this.glow as any).mul(varying(attribute('bA', 'float')))), float(0));
    this.bolt = new THREE.Mesh(g, m); this.bolt.frustumCulled = false; this.bolt.visible = false; this.bolt.name = 'lightning'; this.bolt.renderOrder = -900;
  }
  strike(cam: THREE.PerspectiveCamera, near = false) { this.begin(cam, near); }
  clear() { this.on = false; this.wait = -1; this.bolt.visible = false; U.flash.value.set(0, 1, 0, 0); }

  update(dt: number, cam: THREE.PerspectiveCamera, rain: number, night: number) {
    if (!(dt > 0)) return;
    const storm = clamp((rain - 0.6) / 0.4, 0, 1);
    if (storm > 0 && !this.on) {
      if (this.wait < 0) this.wait = rnd(3, 10);
      if ((this.wait -= dt) <= 0) { this.begin(cam, Math.random() < 0.25); this.wait = -Math.log(rnd(1e-4, 1)) * lerp(60, 14, storm) + 2; }
    } else if (storm <= 0) this.wait = -1;
    if (this.on) this.step(dt, cam, night);
  }
  private begin(cam: THREE.PerspectiveCamera, near: boolean) {
    const c = cam.position, d = near ? rnd(250, 1200) : Math.exp(rnd(Math.log(1200), Math.log(9000))), a = rnd(0, 2 * Math.PI), flat = new THREE.Vector3(Math.sin(a), 0, Math.cos(a)), across = new THREE.Vector3(flat.z, 0, -flat.x);
    this.ground.copy(c).addScaledVector(flat, d); this.ground.y = c.y - 5; this.cloud.copy(this.ground).addScaledVector(flat, rnd(-300, 300)).addScaledVector(across, rnd(-500, 500)); this.cloud.y += rnd(1100, 1600);
    const energy = rnd(0.6, 1.4) * (near ? 1.1 : 1); this.strength = energy * lerp(4, 0.6, clamp((d - 300) / 8700, 0, 1));
    this.n = int(2, STROKES + 1); this.at[0] = 0; for (let i = 1; i < this.n; i++) this.at[i] = this.at[i - 1] + rnd(0.04, 0.15);
    this.t = 0; this.on = true; this.seen = Math.exp(-d / 3500); this.bolt.visible = this.seen > 0.09; if (this.bolt.visible) this.build(cam, d);
    this.onStrike?.(d, energy, this.n, this.v.setFromMatrixColumn(cam.matrixWorld, 0).dot(flat));
  }
  private step(dt: number, cam: THREE.PerspectiveCamera, night: number) {
    const t = (this.t += dt); let pulse = 0;
    for (let i = 0; i < this.n; i++) { const a = t - this.at[i]; if (a >= 0) pulse = Math.max(pulse, (i ? 0.55 + 0.35 * ((i * 0.618) % 1) : 1) * Math.exp(-a / 0.06)); }
    const last = this.at[this.n - 1], flow = t < last + 0.25 ? 0.12 * clamp((last + 0.25 - t) / 0.25, 0, 1) : 0, level = Math.max(pulse, flow) * (0.85 + 0.15 * Math.sin(t * 210));
    this.v.copy(this.cloud).lerp(this.ground, 0.3).sub(cam.position).normalize();
    U.flash.value.set(this.v.x, this.v.y, this.v.z, this.strength * level * lerp(1, 0.16, night)); this.glow.value = lerp(40, 14, night) * this.seen * Math.max(level, flow > 0 ? 0.08 : 0);
    if (t > last + 0.3) { this.on = false; this.bolt.visible = false; U.flash.value.set(0, 1, 0, 0); }
  }

  // ---------------------------------------------------------------- the channel: a broken line and its branches, as ribbons towards the eye
  private build(cam: THREE.PerspectiveCamera, dist: number) {
    const eye = cam.position, w = Math.max(1.2, dist * 0.0009), main = this.path(this.cloud, this.ground, 7, 0.13), len = this.cloud.distanceTo(this.ground); this.nv = this.ni = 0; this.ribbon(main, eye, w, 1);
    for (let b = int(3, 8); b > 0; b--) {
      const s = main[int(Math.floor(main.length / 10), Math.floor((main.length * 2) / 3))], d = new THREE.Vector3(0, -rnd(0.6, 1), 0).add(inBall(this.v).multiplyScalar(0.9)).normalize(); if (d.y > -0.2) d.y = -0.2;
      this.ribbon(this.path(s, s.clone().addScaledVector(d.normalize(), len * rnd(0.12, 0.35)), 5, 0.18), eye, w * rnd(0.35, 0.6), rnd(0.3, 0.6));
    }
    for (const a of [this.pos, this.side, this.lit, this.index]) a.needsUpdate = true; this.bolt.geometry.setDrawRange(0, this.ni);
  }
  private path(a: THREE.Vector3, b: THREE.Vector3, levels: number, rough: number) {
    const p = [a.clone(), b.clone()], r = new THREE.Vector3();
    for (let l = 0; l < levels; l++) for (let i = p.length - 1; i > 0; i--) p.splice(i, 0, p[i - 1].clone().add(p[i]).multiplyScalar(0.5).add(inBall(r).multiplyScalar(p[i - 1].distanceTo(p[i]) * rough)));
    return p;
  }
  private ribbon(p: THREE.Vector3[], eye: THREE.Vector3, w: number, lit: number) { this.strip(p, eye, w, lit); this.strip(p, eye, w * 8, lit * 0.12); }
  private strip(p: THREE.Vector3[], eye: THREE.Vector3, w: number, lit: number) {
    const n = p.length; if (this.nv + 2 * n > VERTS || this.ni + 6 * (n - 1) > INDEX) return;
    const from = this.nv, along = new THREE.Vector3(), side = new THREE.Vector3(), to = new THREE.Vector3(), I = this.index.array as Uint16Array;
    for (let i = 0; i < n; i++) {
      along.copy(p[Math.min(i + 1, n - 1)]).sub(p[Math.max(i - 1, 0)]).normalize(); to.copy(eye).sub(p[i]).normalize(); side.crossVectors(along, to); if (side.lengthSq() < 1e-8) side.set(1, 0, 0);
      side.normalize().multiplyScalar(0.5 * w * lerp(1, 0.6, i / (n - 1))); const v = this.nv;
      this.pos.setXYZ(v, p[i].x - side.x, p[i].y - side.y, p[i].z - side.z); this.pos.setXYZ(v + 1, p[i].x + side.x, p[i].y + side.y, p[i].z + side.z); this.side.setX(v, -1); this.side.setX(v + 1, 1); this.lit.setX(v, lit); this.lit.setX(v + 1, lit); this.nv += 2;
      if (i) { const k = from + 2 * i; I.set([k - 2, k - 1, k, k - 1, k + 1, k], this.ni); this.ni += 6; }
    }
  }
}
/** What the cloud deck adds round the flash (d: view direction). */
export const skyFlash = (d: any): any => {
  const F: any = U.flash, lobe: any = d.dot(F.xyz).mul(0.5).add(0.5).clamp(0, 1).pow(8), up: any = d.y.mul(4).add(0.3).clamp(0, 1);
  return (vec3 as any)(0.9, 0.95, 1.1).mul(F.w.mul(up).mul(lobe.mul(3.6).add(0.4)));
};
