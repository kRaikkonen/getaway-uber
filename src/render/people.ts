// The people of the runs: passengers and robbers, as src/game/boarding.ts moves them. Built from tapered rounded blocks (limbs, coat, head,
// bag), posed here every frame, all of them in one instanced draw. Beyond FAR nobody is drawn.
import * as THREE from 'three/webgpu';
import type { Person } from '../game/boarding';

const MOST = 9, PARTS = 25, FAR = 190;
/** A rounded block, 1 x 1 x 1, narrower at the foot. */
function block() {
  const g = new THREE.SphereGeometry(0.5, 12, 9), P = g.getAttribute('position'), v = new THREE.Vector3();
  for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).multiplyScalar(2); const e = (c: number, n: number) => Math.sign(c) * Math.abs(c) ** n; v.set(e(v.x, 0.62), e(v.y, 0.5), e(v.z, 0.62)); const k = 0.86 + 0.14 * v.y; P.setXYZ(i, v.x * 0.5 * k, v.y * 0.5, v.z * 0.5 * k); }
  g.computeVertexNormals(); g.deleteAttribute('uv'); return g;
}
type V = [number, number, number];
interface Look { skin: number; hair: number; coat: number; under: number; legs: number; shoes: number; bag: number; tall: number; wide: number; long: boolean }
const pick = <X>(a: X[], s: number) => a[Math.abs(Math.floor(s)) % a.length];
function look(p: Person): Look {
  const s = p.seed; if (!p.legal) return { skin: pick([0xa88570, 0x7a5c4a, 0xb89a86], s), hair: 0x101114, coat: pick([0x17191d, 0x23262b, 0x2b2a20, 0x1b2430], s / 7), under: 0x0d0e10, legs: pick([0x15171b, 0x24262c, 0x2a2c22], s / 31), shoes: 0x0c0c0d, bag: pick([0x3b3a24, 0x15161a, 0x4a3420], s / 57), tall: 0.98 + ((s % 13) / 13) * 0.08, wide: 1.08, long: false };
  return { skin: pick([0xc0a08c, 0xa88570, 0x7a5c4a, 0xcbb09e, 0x55402f], s), hair: pick([0x1a1410, 0x3a2516, 0x6b4a25, 0x0e0d0d, 0x8d7a5f], s / 5), coat: pick([0x7c1f24, 0x2d4a6b, 0x8a8f94, 0x3f5b3c, 0xb98c3a, 0x1f2226, 0x9c5a3c], s / 11), under: pick([0xd8d6cf, 0x33373d, 0x9fb3c4], s / 29), legs: pick([0x26344a, 0x1d1f23, 0x5a5344, 0x3a4656], s / 41), shoes: pick([0xc9c7c0, 0x1b1a19, 0x5a3d28], s / 53), bag: pick([0x24282e, 0x6b2f2a, 0x3c4f3a], s / 67), tall: 0.93 + ((s % 17) / 17) * 0.1, wide: 0.94 + ((s % 7) / 7) * 0.1, long: s % 3 === 0 };
}

export class People {
  private mesh: THREE.InstancedMesh; private gait = new Map<number, number>(); private looks = new Map<number, Look>(); private n = 0; private time = 0;
  private m = new THREE.Matrix4(); private c = new THREE.Color(); private X = new THREE.Vector3(); private Y = new THREE.Vector3(); private Z = new THREE.Vector3(); private O = new THREE.Vector3();
  private ox = 0; private oy = 0; private oz = 0; private s = 0; private k = 1; private tall = 1;
  constructor(scene: THREE.Scene) {
    const mat = new THREE.MeshStandardNodeMaterial(); mat.roughness = 0.82; mat.metalness = 0; this.mesh = new THREE.InstancedMesh(block(), mat, MOST * PARTS); this.mesh.name = 'people';
    this.mesh.setColorAt(0, this.c.setHex(0)); this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.mesh.instanceColor!.setUsage(THREE.DynamicDrawUsage); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true;
    this.mesh.setMatrixAt(0, this.m.makeScale(0, 0, 0)); this.mesh.count = 1; scene.add(this.mesh);
  }
  /** One block from a (its wide end) to b, in the person's frame: x right, y up, z back. w across, d deep. */
  private part(a: V, b: V, w: number, d: number, hex: number, over = 0) {
    if (this.n >= MOST * PARTS) return; const { X, Y, Z, O } = this, T = this.tall; Y.set(a[0] - b[0], a[1] - b[1], a[2] - b[2]); const l = Y.length() || 1e-3; Y.divideScalar(l); Z.set(0, 0, 1); if (Math.abs(Y.z) > 0.92) Z.set(0, 1, 0); X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y);
    O.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); const L = (l + over) * T; X.multiplyScalar(w * T); Y.multiplyScalar(L); Z.multiplyScalar(d * T); O.multiplyScalar(T);
    const { s, k } = this, r = (v: THREE.Vector3) => { const x = v.x, z = v.z; v.x = k * x - s * z; v.z = s * x + k * z; }; r(X); r(Y); r(Z); r(O);
    this.mesh.setMatrixAt(this.n, this.m.makeBasis(X, Y, Z).setPosition(O.x + this.ox, O.y + this.oy, O.z + this.oz)); this.mesh.setColorAt(this.n++, this.c.setHex(hex));
  }
  private draw(p: Person, dt: number) {
    let L = this.looks.get(p.id); if (!L) this.looks.set(p.id, (L = look(p))); if (this.looks.size > 60) this.looks.clear();
    const run = Math.min(1, p.pace / 5), go = Math.min(1, p.pace / 0.9), f = ((this.gait.get(p.id) ?? p.seed) + p.pace * dt * (3.6 - 1.5 * run)) % (Math.PI * 200); this.gait.set(p.id, f); if (this.gait.size > 60) this.gait.clear();
    this.ox = p.x; this.oy = p.y; this.oz = p.z; this.s = Math.sin(p.heading); this.k = Math.cos(p.heading); this.tall = L.tall;
    const u = p.seated, bob = Math.abs(Math.sin(f)) * 0.045 * go, lean = 0.05 * go + 0.2 * run + 0.35 * Math.sin(Math.PI * Math.min(1, u)), hip = 0.93 + bob - 0.05 * run - 0.45 * u, W = L.wide, breath = Math.sin(this.time * 1.7 + p.seed) * 0.006;
    const chest: V = [0, hip + 0.5 * Math.cos(lean), -0.5 * Math.sin(lean)], neck: V = [0, chest[1] + 0.015, chest[2] - 0.02 - 0.04 * run], turnHead = p.doing === 'wait' ? Math.sin(this.time * 0.5 + p.seed) * 0.05 : 0;
    // legs: thigh and shin from the hip, the foot along the ground
    for (const e of [-1, 1]) {
      const q = f + (e > 0 ? Math.PI : 0), a = Math.sin(q) * (0.42 + 0.45 * run) * go + 0.14 * run * go + 1.35 * u, b = (Math.max(0, Math.cos(q)) * (0.75 + 0.85 * run) + 0.12) * go + 1.3 * u + 0.03, h: V = [e * 0.092 * W, hip, 0], kn: V = [e * 0.1 * W, hip - 0.43 * Math.cos(a), -0.43 * Math.sin(a)], an: V = [e * 0.1 * W, kn[1] - 0.42 * Math.cos(a - b), kn[2] - 0.42 * Math.sin(a - b)], t = (a - b) * 0.8;
      this.part([h[0], h[1] + 0.04, h[2]], kn, 0.165 * W, 0.175, L.legs, 0.06); this.part([kn[0], kn[1] + 0.03, kn[2]], an, 0.118, 0.128, L.legs, 0.05);
      this.part([an[0], an[1] - 0.045 + 0.1 * Math.sin(t), an[2] + 0.07], [an[0], an[1] - 0.045 - 0.16 * Math.sin(t), an[2] - 0.17], 0.095, 0.085, L.shoes, 0.03);
    }
    // the coat: hips, chest, shoulders, collar
    this.part([0, hip + 0.16, -0.02], [0, hip - (p.legal ? 0.12 : 0.05), 0.01], 0.35 * W, 0.235, L.coat, 0.04); this.part([chest[0], chest[1] + breath, chest[2]], [0, hip + 0.06, 0], 0.42 * W, 0.25, L.coat, 0.05); this.part([0.2 * W, chest[1] - 0.02, chest[2]], [-0.2 * W, chest[1] - 0.02, chest[2]], 0.17, 0.2, L.coat, 0.1); this.part([0, neck[1] + 0.03, neck[2]], [0, chest[1] - 0.02, chest[2]], 0.15, 0.16, L.under, 0.03);
    if (p.legal) this.part([0, chest[1] - 0.02, chest[2] - 0.125], [0, chest[1] - 0.2, chest[2] - 0.115], 0.07, 0.02, L.under, 0);
    // arms: they swing against the legs; a robber holds the bag's grip, a passenger waves the car in
    const bag = !p.legal;
    for (const e of [-1, 1]) {
      const sh: V = [e * 0.225 * W, chest[1] - 0.03, chest[2]], q = f + (e > 0 ? 0 : Math.PI), held = bag && e > 0, wave = p.legal && e > 0 && (p.doing === 'wait' || (p.doing === 'run' && p.pace < 1)) && p.called; let el: V, ha: V;
      if (wave) { const w = Math.sin(this.time * 7) * 0.12; el = [sh[0] + 0.13, sh[1] + 0.2, sh[2] - 0.06]; ha = [el[0] + 0.02 + w, el[1] + 0.25, el[2] - 0.04]; }
      else { const a = held ? 0.12 + Math.sin(q) * 0.12 * go : Math.sin(q) * (0.4 + 0.5 * run) * go + 0.9 * u, b = held ? 0.1 : 0.2 + 0.25 * go + 1.05 * run; el = [sh[0] + e * 0.05, sh[1] - 0.29 * Math.cos(a), sh[2] - 0.29 * Math.sin(a)]; ha = [el[0] - e * 0.02 * run, el[1] - 0.26 * Math.cos(a + b), el[2] - 0.26 * Math.sin(a + b)]; }
      this.part(sh, el, 0.115 * W, 0.125, L.coat, 0.05); this.part(el, ha, 0.09, 0.095, L.coat, 0.05); const n = [ha[0] - el[0], ha[1] - el[1], ha[2] - el[2]]; this.part(ha, [ha[0] + n[0] * 0.33, ha[1] + n[1] * 0.33, ha[2] + n[2] * 0.33], 0.075, 0.08, p.legal ? L.skin : 0x111214, 0.03);
      if (held) { const y = Math.max(0.17, ha[1] - 0.3), z = ha[2]; this.part([ha[0] + 0.05, y, z - 0.3], [ha[0] + 0.05, y, z + 0.3], 0.25, 0.27, L.bag, 0); this.part([ha[0] + 0.05, y + 0.13, z - 0.15], [ha[0] + 0.05, y + 0.13, z + 0.15], 0.05, 0.03, 0x8f8a7a, 0); this.part([ha[0], ha[1] - 0.02, z], [ha[0] + 0.03, y + 0.1, z], 0.03, 0.16, L.bag, 0); }
    }
    // the head
    const hx = turnHead, hy = neck[1] + 0.03, hz = neck[2] - 0.015, up: V = [hx * 0.3, hy + 0.23, hz], chin: V = [hx * 0.3, hy, hz - 0.012];
    if (p.legal) {
      this.part(up, chin, 0.155, 0.19, L.skin, 0.01); this.part([up[0], up[1] + 0.02, hz + 0.012], [up[0], hy + 0.13, hz + 0.022], 0.172, 0.208, L.hair, 0.01); this.part([hx * 0.5, hy + 0.12, hz - 0.1], [hx * 0.5, hy + 0.07, hz - 0.11], 0.026, 0.03, L.skin, 0);
      if (L.long) this.part([up[0], hy + 0.17, hz + 0.06], [up[0], hy - 0.08, hz + 0.075], 0.17, 0.09, L.hair, 0);
      if (p.seed % 4) this.part([0, chest[1] + 0.02, chest[2] + 0.19], [0, hip + 0.1, 0.17], 0.27, 0.14, L.bag, 0.04);
    } else { this.part(up, chin, 0.172, 0.208, L.hair, 0.015); this.part([hx * 0.6 - 0.055, hy + 0.135, hz - 0.098], [hx * 0.6 + 0.055, hy + 0.135, hz - 0.098], 0.034, 0.02, L.skin, 0.01); this.part([0, hy + 0.05, hz + 0.09], [0, chest[1] - 0.05, chest[2] + 0.13], 0.25, 0.1, L.coat, 0.03); }
  }
  update(dt: number, list: readonly Person[], eye: THREE.Vector3) {
    this.time += dt; this.n = 0; let k = 0; for (const p of list) { if (p.seated > 0.93 || Math.hypot(p.x - eye.x, p.z - eye.z) > FAR || k >= MOST) continue; k++; this.draw(p, dt); }
    if (!this.n) { if (this.mesh.count) this.mesh.count = 0; this.mesh.visible = false; return; } this.mesh.visible = true; this.mesh.count = this.n; this.mesh.instanceMatrix.needsUpdate = true; this.mesh.instanceColor!.needsUpdate = true;
  }
}
