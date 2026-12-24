// The garage behind the menu: a concrete unit at night, rows of strip lights over a polished floor, a bench, tools, tyres, a shutter -
// and the chosen car, on a long lens that walks slowly round it. What the car mirrors is worked out from the same lights and walls.
import * as THREE from 'three/webgpu';
import { Fn, abs, attribute, dot, float, floor, fract, mix, mx_fractal_noise_float, mx_noise_float, normalView, positionViewDirection, positionWorld, reflector, smoothstep, varying, vec2, vec3, vec4, length, max, normalWorld } from 'three/tsl';
import type { CarModel } from '../core/types';
import { by } from '../core/quality';
import { damp, lerp, smooth } from '../core/math';
import { wearsWide } from './wideBody';
import { CarModel3 } from './carModel';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4, noise: any = mx_noise_float, fbm: any = mx_fractal_noise_float;
type C3 = [number, number, number];
/** The room: x left / right wall, z back / front, height. */
const ROOM = { x0: -7.2, x1: 7.2, z0: -6.4, z1: 11, h: 4.3 };
/** Strips of light: centre, half size (x, y, z), radiance. */
const STRIPS: { c: C3; h: C3; e: C3 }[] = [];
const WARM: C3 = [1, 0.86, 0.66], COOL: C3 = [0.86, 0.95, 1];
for (const x of [-3.3, -1.1, 1.1, 3.3]) for (const z of [-3.2, 0.1, 3.4]) STRIPS.push({ c: [x, 3.72, z], h: [0.05, 0.03, 1.45], e: [COOL[0] * 13, COOL[1] * 13, COOL[2] * 13] });
for (const x of [-6.1, 6.1]) STRIPS.push({ c: [x * 1.165, 2.2, 0.5], h: [0.03, 0.045, 3.6], e: [WARM[0] * 9, WARM[1] * 9, WARM[2] * 9] });
STRIPS.push({ c: [-4.9, 1.92, -6.06], h: [1.25, 0.025, 0.05], e: [WARM[0] * 11, WARM[1] * 11, WARM[2] * 11] });

class Boxes {
  p: number[] = []; n: number[] = []; c: number[] = []; i: number[] = [];
  /** w: roughness 0..1, plus 2 for metal */
  box(x: number, y: number, z: number, w: number, h: number, d: number, c: C3, rough = 0.6, b = 0.01, ry = 0) {
    const X = w / 2, Y = h / 2, Z = d / 2, x1 = X - b, y1 = Y - b, z1 = Z - b, cs = Math.cos(ry), sn = Math.sin(ry);
    const q = (P: number[][]) => { const u = [0, 1, 2].map((k) => P[1][k] - P[0][k]), v = [0, 1, 2].map((k) => P[2][k] - P[0][k]), m = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(m[0], m[1], m[2]) || 1, o = this.p.length / 3; for (const s of P) { this.p.push(x + s[0] * cs + s[2] * sn, y + s[1], z - s[0] * sn + s[2] * cs); this.n.push((m[0] * cs + m[2] * sn) / l, m[1] / l, (-m[0] * sn + m[2] * cs) / l); this.c.push(c[0], c[1], c[2], rough); } this.i.push(o, o + 1, o + 2, o, o + 2, o + 3); };
    q([[-x1, Y, z1], [x1, Y, z1], [x1, Y, -z1], [-x1, Y, -z1]]); q([[-x1, -Y, -z1], [x1, -Y, -z1], [x1, -Y, z1], [-x1, -Y, z1]]); q([[-x1, -y1, Z], [x1, -y1, Z], [x1, y1, Z], [-x1, y1, Z]]); q([[x1, -y1, -Z], [-x1, -y1, -Z], [-x1, y1, -Z], [x1, y1, -Z]]); q([[X, -y1, z1], [X, -y1, -z1], [X, y1, -z1], [X, y1, z1]]); q([[-X, -y1, -z1], [-X, -y1, z1], [-X, y1, z1], [-X, y1, -z1]]);
    if (b > 0) { q([[-x1, y1, Z], [x1, y1, Z], [x1, Y, z1], [-x1, Y, z1]]); q([[x1, y1, -Z], [-x1, y1, -Z], [-x1, Y, -z1], [x1, Y, -z1]]); q([[X, y1, z1], [X, y1, -z1], [x1, Y, -z1], [x1, Y, z1]]); q([[-X, y1, -z1], [-X, y1, z1], [-x1, Y, z1], [-x1, Y, -z1]]); q([[x1, -y1, Z], [X, -y1, z1], [X, y1, z1], [x1, y1, Z]]); q([[-X, -y1, z1], [-x1, -y1, Z], [-x1, y1, Z], [-X, y1, z1]]); }
  }
  /** A body of revolution about the y axis (or lying along x): profile [r, y] pairs. */
  lathe(x: number, y: number, z: number, prof: [number, number][], c: C3, rough: number, seg = 20, lie = false) {
    const o = this.p.length / 3; prof.forEach(([r, h], k) => { const a = prof[Math.max(0, k - 1)], b = prof[Math.min(prof.length - 1, k + 1)], dr = b[0] - a[0], dh = b[1] - a[1], l = Math.hypot(dr, dh) || 1; for (let i = 0; i <= seg; i++) { const t = (i / seg) * 6.2832, s = Math.sin(t), u = Math.cos(t), P = [s * r, h, u * r], N = [(s * dh) / l, -dr / l, (u * dh) / l]; if (lie) { this.p.push(x + P[1], y + P[0], z + P[2]); this.n.push(N[1], N[0], N[2]); } else { this.p.push(x + P[0], y + P[1], z + P[2]); this.n.push(N[0], N[1], N[2]); } this.c.push(c[0], c[1], c[2], rough); } });
    const w = seg + 1; for (let k = 0; k < prof.length - 1; k++) for (let i = 0; i < seg; i++) { const a = o + k * w + i, b = a + 1, c2 = a + w, d = c2 + 1; lie ? this.i.push(a, c2, b, b, c2, d) : this.i.push(a, b, c2, b, d, c2); }
  }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('tint', new THREE.Float32BufferAttribute(this.c, 4)); g.setIndex(this.i); return g; }
}

export class Showroom {
  readonly scene = new THREE.Scene(); readonly camera = new THREE.PerspectiveCamera(24, 2, 0.1, 80);
  /** The part of the picture the menu leaves free: how far the car sits from the middle, in shares of the picture (+ right, + up). */
  shift = { x: 0, y: 0.03 };
  private car: CarModel3 | null = null; private want = 0; private t = 0; private fade = 0; private stage = new THREE.Group(); private key!: THREE.SpotLight; private spin = 0;
  private yaw = 0.62; private dist = 7.6; private high = 1.25;

  constructor() {
    this.scene.background = new THREE.Color(0.003, 0.0035, 0.005); this.scene.environment = this.mirror(); this.scene.environmentIntensity = 1; this.build(); this.scene.add(this.stage); this.update(0);
  }
  static async load() { const s = new Showroom(); return s; }

  /** What a point over the middle of the floor sees all round: the walls and every strip of light (an equirectangular picture). */
  private mirror() {
    const W = 512, H = 256, D = new Float32Array(W * H * 4), O = [0, 0.85, 0];
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
      const v = (0.5 - (j + 0.5) / H) * Math.PI, u = ((i + 0.5) / W - 0.5) * 2 * Math.PI, d = [Math.cos(v) * Math.cos(u), Math.sin(v), Math.cos(v) * Math.sin(u)]; let r = 0, g = 0, b = 0;
      const tx = d[0] > 0 ? (ROOM.x1 - O[0]) / d[0] : (ROOM.x0 - O[0]) / d[0], ty = d[1] > 0 ? (ROOM.h - O[1]) / d[1] : -O[1] / d[1], tz = d[2] > 0 ? (ROOM.z1 - O[2]) / d[2] : (ROOM.z0 - O[2]) / d[2], t = Math.min(tx, ty, tz), p = [O[0] + d[0] * t, O[1] + d[1] * t, O[2] + d[2] * t];
      // walls lit by the strips: brighter high up, a dark band below, the open front fades into black
      const albedo = t === ty ? (d[1] > 0 ? 0.04 : 0.07) : t === tz && d[2] > 0 ? 0.03 : p[1] < 1.25 ? 0.03 : 0.14, lit = t === ty && d[1] < 0 ? 1.15 * Math.exp(-(p[0] ** 2 + p[2] ** 2) / 60) : 0.75 * smooth(0, 3.2, p[1]) + 0.12; r = albedo * lit * 0.98; g = albedo * lit; b = albedo * lit * 1.03;
      for (const s of STRIPS) { let a = -1e9, z = 1e9; for (let k = 0; k < 3; k++) { const pad = 0.02, q = 1 / (d[k] || 1e-9), t0 = (s.c[k] - s.h[k] - pad - O[k]) * q, t1 = (s.c[k] + s.h[k] + pad - O[k]) * q; a = Math.max(a, Math.min(t0, t1)); z = Math.min(z, Math.max(t0, t1)); } if (z > Math.max(a, 0)) { r = s.e[0]; g = s.e[1]; b = s.e[2]; } }
      const o = 4 * ((H - 1 - j) * W + i); D[o] = r; D[o + 1] = g; D[o + 2] = b; D[o + 3] = 1;
    }
    const t = new THREE.DataTexture(D, W, H, THREE.RGBAFormat, THREE.FloatType); t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.LinearSRGBColorSpace; t.needsUpdate = true; return t;
  }

  private build() {
    const s = this.scene, R = ROOM, mid = (R.z0 + R.z1) / 2;
    // ---- floor: ground and polished concrete, old oil, saw-cut joints; mirrors more the flatter one looks at it
    const fl = new THREE.MeshStandardNodeMaterial(), xz: any = positionWorld.xz, n1: any = fbm(xz.mul(0.55), 4).mul(0.5).add(0.5), n2: any = fbm(xz.mul(5.1).add(9), 3).mul(0.5).add(0.5), oil: any = smoothstep(0.6, 0.74, fbm(xz.mul(0.8).add(31), 4).mul(0.5).add(0.5)), jt = (c: any): any => smoothstep(0.012, 0.004, abs(fract(c.div(3.6).add(0.5)).sub(0.5).mul(3.6))), joint: any = max(jt(xz.x.add(1.8)), jt(xz.y.add(0.7)));
    const yellow: any = smoothstep(0.055, 0.045, abs(abs(xz.x).sub(2.05))).mul(smoothstep(3.1, 3.05, abs(xz.y))).max(smoothstep(0.055, 0.045, abs(xz.y.add(3.1))).mul(smoothstep(2.1, 2.05, abs(xz.x)))).mul(smoothstep(0.3, 0.5, n2)), rough: any = mix(f(0.16), f(0.42), n1).add(n2.sub(0.5).mul(0.18)).sub(oil.mul(0.1)).clamp(0.06, 0.8);
    fl.colorNode = v4(mix(mix(v3(0.045, 0.046, 0.048), v3(0.105, 0.103, 0.098), n1).mul(n2.mul(0.35).add(0.82)).mul(oil.mul(0.55).oneMinus()), v3(0.42, 0.27, 0.03), yellow.mul(0.75)).mul(joint.mul(0.75).oneMinus()), 1); fl.roughnessNode = rough; fl.metalness = 0; fl.envMapIntensity = 0.3;
    const refl: any = (reflector as any)({ resolutionScale: by(0.4, 0.6), bounces: false, generateMipmaps: true }); refl.target.rotateX(-Math.PI / 2); s.add(refl.target); const wob: any = v2(noise(xz.mul(9)), noise(xz.mul(9).add(40))).mul(0.0035).add(v2(noise(xz.mul(1.3)), noise(xz.mul(1.3).add(7))).mul(0.004)); refl.uvNode = refl.uvNode.add(wob);
    const nv: any = dot(normalView, positionViewDirection).clamp(0, 1), fres: any = f(1).sub(nv).pow(5).mul(0.9).add(0.055), blurred: any = refl.level ? refl.level(rough.mul(6)) : refl; fl.emissiveNode = blurred.rgb.mul(fres).mul(smoothstep(0.62, 0.08, rough)).mul(1.5);
    const floorM = new THREE.Mesh(new THREE.PlaneGeometry(R.x1 - R.x0, R.z1 - R.z0).rotateX(-Math.PI / 2), fl); floorM.position.set(0, 0, mid); floorM.receiveShadow = true; s.add(floorM);
    // ---- walls: painted blockwork, a dark dado, damp and drill holes; a little light grows towards the strips
    const wl = new THREE.MeshStandardNodeMaterial({ roughness: 0.82 }); const p: any = positionWorld, along: any = mix(p.x, p.z, smoothstep(0.5, 0.6, abs(normalWorld.x))), row: any = floor(p.y.div(0.2)), bx: any = fract(along.div(0.4).add(row.mul(0.5))), by_: any = fract(p.y.div(0.2)), mortar: any = max(smoothstep(0.035, 0.012, bx.min(f(1).sub(bx))), smoothstep(0.07, 0.025, by_.min(f(1).sub(by_)))), stain: any = fbm(v3(along.mul(0.5), p.y.mul(0.28), 3), 4).mul(0.5).add(0.5), grain: any = noise(v3(along.mul(38), p.y.mul(38), 1)).mul(0.5).add(0.5), dado: any = smoothstep(1.215, 1.225, p.y);
    wl.colorNode = v4(mix(v3(0.012, 0.015, 0.019), v3(0.135, 0.137, 0.135), dado).mul(stain.mul(0.5).add(0.62)).mul(grain.mul(0.16).add(0.92)).mul(mortar.mul(0.42).oneMinus()), 1); const flat = (w: number, h: number, x: number, y: number, z: number, ry: number) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wl); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; s.add(m); };
    flat(R.x1 - R.x0, R.h, 0, R.h / 2, R.z0, 0); flat(R.z1 - R.z0, R.h, R.x0, R.h / 2, mid, Math.PI / 2); flat(R.z1 - R.z0, R.h, R.x1, R.h / 2, mid, -Math.PI / 2); flat(R.x1 - R.x0, R.h, 0, R.h / 2, R.z1, Math.PI);
    // ---- everything built from boxes, one draw
    const b = new Boxes(), DARK: C3 = [0.018, 0.018, 0.02], STEEL: C3 = [0.32, 0.33, 0.34], RED: C3 = [0.42, 0.018, 0.014], WOOD: C3 = [0.2, 0.115, 0.055], ALU = 2.32;
    b.box(0, R.h + 0.05, mid, R.x1 - R.x0, 0.1, R.z1 - R.z0, [0.035, 0.036, 0.04], 0.9, 0); for (let z = R.z0 + 1; z < R.z1; z += 2.2) b.box(0, R.h - 0.14, z, R.x1 - R.x0, 0.26, 0.09, [0.05, 0.052, 0.056], 0.6, 0.012); for (const x of [-2.2, 2.2]) b.box(x, R.h - 0.34, mid, 0.06, 0.06, R.z1 - R.z0, STEEL, ALU, 0.01);
    for (const q of STRIPS) if (q.c[1] > 3) { b.box(q.c[0], q.c[1] + 0.055, q.c[2], 0.2, 0.05, 3.0, [0.4, 0.4, 0.4], 0.5, 0.01); for (const e of [-1.2, 1.2]) b.box(q.c[0], q.c[1] + 0.25, q.c[2] + e, 0.008, 0.4, 0.008, DARK, 0.6, 0); } else b.box(q.c[0] + (q.h[0] < 0.1 ? Math.sign(q.c[0]) * 0.05 : 0), q.c[1], q.c[2] - (q.h[2] < 0.1 ? 0.06 : 0), q.h[0] * 2 + 0.05, q.h[1] * 2 + 0.05, q.h[2] * 2 + 0.05, DARK, 0.5, 0.006);
    // the shutter at the back, with a man door beside it
    for (let y = 0.06; y < 2.95; y += 0.105) b.box(1.6, y, R.z0 + 0.09, 3.9, 0.098, 0.05, [0.085, 0.09, 0.1], 0.42, 0.018); for (const x of [-0.42, 3.62]) b.box(x, 1.5, R.z0 + 0.1, 0.14, 3, 0.16, [0.36, 0.25, 0.02], 0.55, 0.01); b.box(1.6, 3.12, R.z0 + 0.22, 4.25, 0.42, 0.42, [0.06, 0.062, 0.068], 0.5, 0.03); b.box(1.6, 0.02, R.z0 + 0.14, 3.9, 0.05, 0.08, DARK, 0.8, 0.01);
    b.box(5.4, 1.05, R.z0 + 0.05, 0.98, 2.1, 0.06, [0.03, 0.06, 0.05], 0.5, 0.008); b.box(5.02, 1.02, R.z0 + 0.1, 0.03, 0.14, 0.05, STEEL, ALU, 0.005);
    // bench, vice, tool wall under the warm strip
    const Z = R.z0 + 0.42; b.box(-4.9, 0.9, Z, 2.7, 0.07, 0.75, WOOD, 0.55, 0.008); for (const x of [-6.15, -3.65]) for (const z of [-0.28, 0.28]) b.box(x, 0.43, Z + z, 0.06, 0.86, 0.06, DARK, 0.5, 0.004); b.box(-4.9, 0.22, Z, 2.5, 0.03, 0.6, DARK, 0.6, 0.004); b.box(-5.7, 0.62, Z, 0.75, 0.46, 0.62, RED, 0.28, 0.012); for (let k = 0; k < 3; k++) { b.box(-5.7, 0.48 + k * 0.14, Z + 0.32, 0.69, 0.115, 0.015, RED, 0.26, 0.005); b.box(-5.7, 0.52 + k * 0.14, Z + 0.333, 0.5, 0.014, 0.02, STEEL, ALU, 0.003); }
    b.box(-3.95, 1.03, Z + 0.12, 0.13, 0.16, 0.3, [0.03, 0.09, 0.16], 0.45, 0.015); b.box(-3.95, 1.12, Z + 0.3, 0.17, 0.07, 0.05, STEEL, 2.4, 0.006); b.box(-4.9, 1.45, R.z0 + 0.03, 2.6, 0.85, 0.025, [0.1, 0.1, 0.1], 0.75, 0.004);
    for (let k = 0; k < 11; k++) { const x = -6.05 + k * 0.21, h = 0.42 - k * 0.022; b.box(x, 1.72 - h / 2, R.z0 + 0.055, 0.018 + 0.0008 * (11 - k), h, 0.01, STEEL, ALU, 0.003); b.box(x, 1.73, R.z0 + 0.055, 0.046, 0.04, 0.012, STEEL, ALU, 0.008); b.box(x, 1.72 - h, R.z0 + 0.055, 0.04, 0.034, 0.012, STEEL, ALU, 0.008); } for (let k = 0; k < 4; k++) { b.box(-3.9 + k * 0.085, 1.42, R.z0 + 0.06, 0.02, 0.22, 0.02, k % 2 ? [0.35, 0.03, 0.02] : [0.45, 0.28, 0.02], 0.4, 0.006); b.box(-3.9 + k * 0.085, 1.25, R.z0 + 0.06, 0.008, 0.13, 0.008, STEEL, ALU, 0); }
    for (let k = 0; k < 6; k++) { const h = 0.11 + 0.05 * ((k * 7) % 3), c: C3 = ([[0.02, 0.09, 0.26], [0.4, 0.4, 0.38], [0.5, 0.2, 0.015], [0.03, 0.03, 0.03], [0.3, 0.02, 0.02], [0.45, 0.36, 0.05]] as C3[])[k]; b.lathe(-5.25 + k * 0.17, 0.935, Z - 0.2 + 0.06 * (k % 2), [[0, 0], [0.045, 0], [0.045, h], [0.03, h + 0.02], [0.028, h + 0.045], [0, h + 0.045]], c, 0.35, 12); }
    // the tall red chest on wheels
    b.box(-6.55, 0.62, -3.3, 0.6, 1.02, 1.05, RED, 0.24, 0.02); for (let k = 0; k < 6; k++) { b.box(-6.24, 0.24 + k * 0.155, -3.3, 0.02, 0.135, 0.98, RED, 0.22, 0.006); b.box(-6.222, 0.285 + k * 0.155, -3.3, 0.025, 0.014, 0.8, STEEL, ALU, 0.003); } b.box(-6.55, 1.15, -3.3, 0.62, 0.03, 1.07, DARK, 0.7, 0.006); for (const z of [-3.7, -2.9]) b.lathe(-6.4, 0.06, z, [[0, -0.02], [0.06, -0.02], [0.06, 0.02], [0, 0.02]], DARK, 0.7, 12, true);
    // stacks of tyres, a spare wheel against the wall, two drums, a trolley jack
    const TYRE: [number, number][] = [[0.2, 0.03], [0.205, 0.0], [0.27, 0.0], [0.312, 0.025], [0.325, 0.06], [0.325, 0.17], [0.312, 0.205], [0.27, 0.23], [0.205, 0.23], [0.2, 0.2]], RUB: C3 = [0.013, 0.013, 0.014]; for (const [x, z, k] of [[6.35, -5.35, 4], [6.42, -4.55, 3], [5.75, -4.95, 2]] as const) for (let i = 0; i < k; i++) b.lathe(x + 0.015 * ((i * 5) % 3), i * 0.232, z + 0.012 * ((i * 7) % 3), TYRE, RUB, 0.75, 26);
    for (const [x, z, c] of [[6.5, -2.6, [0.02, 0.07, 0.2]], [6.5, -1.95, [0.38, 0.3, 0.03]]] as [number, number, C3][]) b.lathe(x, 0, z, [[0, 0], [0.285, 0], [0.292, 0.02], [0.285, 0.05], [0.285, 0.29], [0.294, 0.305], [0.285, 0.32], [0.285, 0.56], [0.294, 0.575], [0.285, 0.59], [0.285, 0.85], [0.292, 0.87], [0.275, 0.875], [0.27, 0.855], [0, 0.855]], c, 0.38, 28);
    b.box(-4.0, 0.1, -3.9, 0.3, 0.09, 0.72, RED, 0.3, 0.02, 0.5); b.box(-3.87, 0.17, -3.66, 0.12, 0.1, 0.12, STEEL, ALU, 0.02, 0.5); b.box(-4.33, 0.52, -4.5, 0.035, 0.98, 0.035, STEEL, ALU, 0.01, 0.5);
    // shelves on the right wall
    for (const y of [1.5, 2.0, 2.5]) { b.box(6.92, y, 1.9, 0.42, 0.03, 2.6, [0.12, 0.12, 0.125], 0.5, 0.004); for (let k = 0; k < 9; k++) { const r = (k * 37 + y * 100) % 10, h = 0.14 + 0.022 * r, c: C3 = r < 3 ? [0.16, 0.1, 0.055] : r < 5 ? [0.05, 0.055, 0.06] : r < 7 ? [0.24, 0.03, 0.02] : [0.3, 0.3, 0.28]; if (r === 9) continue; b.box(6.92, y + 0.015 + h / 2, 0.8 + k * 0.275, 0.26, h, 0.17 + 0.006 * r, c, 0.7, 0.006); } } for (const z of [0.64, 3.16]) b.box(7.08, 1.95, z, 0.05, 1.3, 0.05, DARK, 0.5, 0.004);
    const bm = new THREE.MeshStandardNodeMaterial(), tint: any = varying(attribute('tint', 'vec4')), metal: any = smoothstep(1.4, 1.6, tint.w), wear: any = fbm(positionWorld.mul(7), 3).mul(0.5).add(0.5); bm.colorNode = v4(tint.xyz.mul(wear.mul(0.35).add(0.8)), 1); bm.metalnessNode = metal; bm.roughnessNode = tint.w.sub(metal.mul(2)).add(wear.sub(0.5).mul(0.2)).clamp(0.08, 1);
    const props = new THREE.Mesh(b.geometry(), bm); props.castShadow = props.receiveShadow = true; s.add(props);
    // ---- the strips themselves
    const e = new Boxes(); for (const q of STRIPS) e.box(q.c[0], q.c[1], q.c[2], q.h[0] * 2, q.h[1] * 2, q.h[2] * 2, q.e, 1, 0.004); const em = new THREE.MeshBasicNodeMaterial(); em.colorNode = v4(varying(attribute('tint', 'vec4')).xyz.mul(1.0), 1); s.add(new THREE.Mesh(e.geometry(), em));
    // ---- lights: one overhead with the shadow, one low from behind to draw the roof line, one warm from the bench
    const spot = (c: number, i: number, x: number, y: number, z: number, tx: number, ty: number, tz: number, a: number, pen: number, reach: number) => { const l = new THREE.SpotLight(c, i, reach, a, pen, 1.6); l.position.set(x, y, z); l.target.position.set(tx, ty, tz); s.add(l, l.target); return l; };
    this.key = spot(0xdfeaff, 60, 1.4, 4.1, 1.6, 0, 0.2, -0.2, 1.05, 0.9, 18); this.key.castShadow = true; this.key.shadow.mapSize.set(1024, 1024); this.key.shadow.bias = -0.0004; this.key.shadow.normalBias = 0.02; this.key.shadow.radius = 5; this.key.shadow.camera.near = 0.5; this.key.shadow.camera.far = 12;
    spot(0xcfe0ff, 46, -3.4, 3.4, -5.2, 0, 0.8, 0, 0.9, 0.9, 14); spot(0xffc58a, 26, -5.2, 2.3, -5.4, -3.4, 0.3, -2.6, 1.15, 1, 9); s.add(new THREE.HemisphereLight(0xbfd0e6, 0x2a2622, 0.08));
    // ---- the soft dark under the car
    const sm = new THREE.MeshBasicNodeMaterial(); sm.transparent = true; sm.depthWrite = false; const q: any = positionWorld.xz.div(v2(0.98, 2.35)), sd: any = length(max(abs(q).sub(v2(0.62, 0.8)), 0).div(v2(0.55, 0.28))); sm.colorNode = v3(0, 0, 0); sm.opacityNode = Fn(() => smoothstep(1.15, 0.05, sd).pow(1.4).mul(0.9))(); const blob = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 6).rotateX(-Math.PI / 2), sm); blob.position.y = 0.004; blob.renderOrder = 1; s.add(blob);
  }

  /** Puts a car on the floor (the one before stays until this one is there). */
  async show(model: CarModel, paint: number, livery: string, rim = ''): Promise<void> {
    const n = ++this.want, old = this.car as (CarModel3 & { livery?: string; rim?: string }) | null, geared = (l: string) => wearsWide(l, model) ? 'wide' : l === 'police' || (l === 'legend' && model === 's4') ? l : ''; if (old && old.model === model && old.rim === rim && geared(old.livery ?? '') === geared(livery)) { old.setPaint(paint, livery); old.livery = livery; return; }
    const car = (await CarModel3.load(model, paint, livery, rim)) as CarModel3 & { livery?: string; rim?: string }; if (n !== this.want) { car.dispose(); return; } car.livery = livery; car.rim = rim; old?.dispose(); this.car = car; this.stage.add(car.root); this.fade = 0; car.front.value.set(0, 1, 0, 0); car.rear.value.set(1, 0, 0, 0); car.wheels(-0.38, ZERO);
  }
  update(dt: number): void {
    this.t += dt; const c = this.camera, a = c.aspect; this.fade = damp(this.fade, 1, 2.4, dt);
    // the walk: mostly the front three-quarter, drifting round to the flank and the tail and back
    const w = this.t * 0.075, yaw = this.yaw + Math.sin(w) * 1.05 + Math.sin(w * 0.41 + 1) * 0.35 + this.spin, wide = lerp(1.2, 1, smooth(0.9, 1.9, a)), far = (this.dist - 0.7 * Math.sin(w * 1.3 + 0.6)) * wide * lerp(1.12, 1, this.fade), d = Math.min(far, 5.7 / Math.max(0.2, Math.abs(Math.sin(yaw)))), h = this.high + 0.42 * Math.sin(w * 0.83 + 2);
    c.fov = 24; c.position.set(Math.sin(yaw) * d, h, Math.cos(yaw + Math.PI) * d); c.position.z = Math.max(-4.6, c.position.z); c.lookAt(0, 0.64, 0);
    c.setViewOffset(1000 * a, 1000, -this.shift.x * 1000 * a, this.shift.y * 1000, 1000 * a, 1000); c.updateProjectionMatrix();
  }
  /** The player's finger turns the car (radians). */
  turn(a: number) { this.spin += a; }
  dispose() { this.car?.dispose(); this.car = null; }
}
const ZERO = [0.35, 0.35, 0.35, 0.35];
