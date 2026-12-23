// Lamps as the eye and the lens see them: a small burning core and a soft halo, one instanced draw. Faded by what stands in front (a
// depth read at the middle, not a hard cut), never smaller than a pixel or two so that distant streets still sparkle.
import * as THREE from 'three/webgpu';
import { attribute, cameraProjectionMatrix, cameraViewMatrix, dot, exp, float, length, max, min, positionGeometry, smoothstep, screenSize, uv, varying, vec2, vec4, vec3 } from 'three/tsl';
import { U, glowCount, glows } from './kit';
import type { Lamp } from './fields';

const f: any = float, MAX = 512;
export class Glows {
  readonly mesh: THREE.Mesh; readonly fixed: THREE.Mesh;
  private p = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); private c = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4);
  constructor(lamps: Lamp[]) {
    this.mesh = this.make(this.p, this.c, MAX, false);
    const L = lamps.filter((l) => l.k === 'street'), P = new Float32Array(L.length * 4), C = new Float32Array(L.length * 4);
    L.forEach((l, i) => { P.set([l.x, l.y, l.z, 1.15], i * 4); C.set([l.r * 1.7, l.g * 1.7, l.b * 1.7, 1], i * 4); });
    this.fixed = this.make(new THREE.InstancedBufferAttribute(P, 4), new THREE.InstancedBufferAttribute(C, 4), L.length, true);
    (this.fixed.geometry as THREE.InstancedBufferGeometry).instanceCount = L.length;
  }
  private make(p: THREE.InstancedBufferAttribute, c: THREE.InstancedBufferAttribute, _n: number, night: boolean) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('gp', p); g.setAttribute('gc', c); g.instanceCount = 0;
    const m = new THREE.NodeMaterial(); m.transparent = true; m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor; m.depthWrite = false; m.depthTest = true; m.fog = false;
    const P: any = attribute('gp', 'vec4'), C: any = attribute('gc', 'vec4');
    const v: any = (cameraViewMatrix as any).mul(vec4(P.xyz, 1)).toVar(), dist: any = length(v.xyz);
    const px: any = dist.mul(2).div((screenSize as any).y.mul((cameraProjectionMatrix as any).element(1).y)), size: any = max(P.w, px.mul(3.5));
    const near: any = v.xyz.mul(f(1).sub(min(size.mul(0.35).div(dist), 0.5)));   // a little towards the eye, so that the lamp's own glass does not hide it
    m.vertexNode = (cameraProjectionMatrix as any).mul(vec4(near.add(vec3((positionGeometry as any).xy.mul(size), 0)), 1));
    const fade: any = varying(P.w.div(size).pow(1.4).mul(smoothstep(900, 250, dist)).mul(exp(dist.mul(-0.0022))));
    const q: any = (uv() as any).sub(0.5).mul(2), r2: any = dot(q, q), e: any = max(f(1).sub(r2), 0);
    m.fragmentNode = vec4((varying(C) as any).xyz.mul(exp(r2.mul(-28)).mul(3).add(e.mul(e).mul(e).mul(0.055))).mul(fade).mul(night ? U.night : f(1)), 0);
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 60; mesh.castShadow = false; return mesh;
  }
  update() {
    const n = Math.min(MAX, glowCount()), P = this.p.array as Float32Array, C = this.c.array as Float32Array;
    for (let i = 0; i < n; i++) { const l = glows[i], o = i * 4; P[o] = l.x; P[o + 1] = l.y; P[o + 2] = l.z; P[o + 3] = l.size; C[o] = l.r; C[o + 1] = l.g; C[o + 2] = l.b; C[o + 3] = 1; }
    (this.mesh.geometry as THREE.InstancedBufferGeometry).instanceCount = n;
    for (const b of [this.p, this.c]) { b.clearUpdateRanges(); b.addUpdateRange(0, Math.max(4, n * 4)); b.needsUpdate = true; }
  }
}
void vec2;
