// Snow: the flakes in the air round the camera, and the cover it leaves on everything that is not street (the ground has its own terms, in
// city/ground.ts, because cars wear tracks into it). One uniform, U.snow; without snow a surface pays one branch.
import { dryCabin } from '../vehicle/cabin/cabinLight';
import * as THREE from 'three/webgpu';
import {
  Fn, If, attribute, cameraPosition, cameraProjectionMatrix, cameraViewMatrix, cos, dot, float, floor, fract, length, max, min, mix, normalWorld, positionGeometry, positionWorld, sin, smoothstep, step, uniform, varying, vec2, vec3, vec4,
} from 'three/tsl';
import { by } from '../core/quality';
import { U } from './kit';
import type { Lighting } from './lighting';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4;
/** Fresh snow, linear albedo; its roughness. */
export const SNOW: any = v3(0.74, 0.77, 0.82), SNOW_ROUGH = 0.72;
const cell: any = Fn(([p0]: any) => { const p: any = fract(p0.mul(v2(0.1031, 0.1030))).toVar(); p.addAssign(dot(p, p.yx.add(33.33))); return fract(p.x.add(p.y).mul(p.x)); });
export const snowNoise: any = Fn(([p]: any) => { const i: any = floor(p).toVar(), w: any = fract(p).toVar(), u: any = w.mul(w).mul(f(3).sub(w.mul(2))).toVar(); return mix(mix(cell(i), cell(i.add(v2(1, 0))), u.x), mix(cell(i.add(v2(0, 1))), cell(i.add(v2(1, 1))), u.x), u.y); });
/** How much snow lies on a surface facing n at p: an edge that wanders, flat places first. hold: 1 the ordinary, less for what sheds it. */
export const lies = (p: any, n: any, hold: any = 1): any => {
  const q: any = p.xz.add(p.y.mul(0.37)), b: any = snowNoise(q.mul(0.45)).mul(0.6).add(snowNoise(q.mul(2.7)).mul(0.4));
  return smoothstep(0.42, 0.62, smoothstep(0.35, 0.85, n.y).mul((U.snow as any).mul(1.25)).mul(hold).add(b.sub(0.5).mul(0.42)));
};
export interface SnowOpts { hold?: any; /** where, for the pattern: a thing that moves gives its own coordinates */ at?: any; /** foliage: all round, mostly above */ leaves?: boolean; /** the material's colour has an alpha */ four?: boolean }
/** Lets snow settle on a finished material: colour, roughness, metal, lacquer and own light are covered where it lies. */
export function snowOn(m: any, o: SnowOpts = {}) {
  if (!m.colorNode || m.userData.snow) return m; m.userData.snow = true;
  const S: any = f(0).toVar('gSnowLies'), colour = m.colorNode, p: any = o.at ?? positionWorld;
  m.colorNode = Fn(() => {
    const c: any = (o.four ? v4 : v3)(colour).toVar(), n: any = v3(normalWorld as any).toVar(); S.assign(0);
    If((U.snow as any).greaterThan(0.002), () => {
      S.assign(o.leaves ? smoothstep(-0.25, 0.75, n.y.add(snowNoise(p.xz.mul(1.9)).add(snowNoise(v2(p.y, p.x.sub(p.z)).mul(2.3))).sub(1).mul(1.15))).mul(smoothstep(0.05, 0.8, U.snow)).mul(0.8) : lies(p, n, o.hold ?? 1));
      if (o.four) c.assign(v4(mix(c.xyz, SNOW, S), c.w)); else c.assign(mix(c, SNOW, S));
    });
    return c;
  })();
  const bare: any = S.oneMinus(); if (m.roughnessNode) m.roughnessNode = mix(m.roughnessNode, f(SNOW_ROUGH), S);
  for (const k of ['metalnessNode', 'emissiveNode', 'clearcoatNode']) if (m[k]) m[k] = m[k].mul(bare);
  m.needsUpdate = true; return m;
}
/** Every lit, opaque material under root for which pick gives options. */
export function snowOnAll(root: THREE.Object3D, pick: (mesh: THREE.Mesh, m: THREE.Material) => SnowOpts | null) {
  root.traverse((x) => {
    const mesh = x as THREE.Mesh; if (!mesh.isMesh) return;
    for (const m of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) { if ((!(m as any).isMeshStandardNodeMaterial && !(m as any).isMeshPhysicalNodeMaterial) || m.transparent) continue; const o = pick(mesh, m); if (o) snowOn(m, o); }
  });
}

/** Falling snow: flakes that keep their place in the world, drift, flutter, and wrap round a box that rides ahead of the camera. */
export class Snowfall {
  readonly mesh: THREE.Mesh; private centre = uniform(new THREE.Vector3()); private camVel = uniform(new THREE.Vector3()); private vel = new THREE.Vector3(); private last = new THREE.Vector3(); private v = new THREE.Vector3();
  constructor(L: Lighting) {
    const n = by(2600, 7500), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    let q = 11; const r = () => (q = (q * 16807) % 2147483647) / 2147483647, s = new Float32Array(n * 4), w = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) { s.set([r(), r(), r(), r()], i * 4); w.set([0.9 + (r() - 0.5) * 0.7, -1.25 * (0.8 + r() * 0.5), -(0.4 + (r() - 0.5) * 0.7), 0.012 + r() * 0.02], i * 4); }
    g.setAttribute('seed', new THREE.InstancedBufferAttribute(s, 4)); g.setAttribute('fall', new THREE.InstancedBufferAttribute(w, 4)); g.instanceCount = n;
    const S: any = attribute('seed', 'vec4'), V: any = attribute('fall', 'vec4'), box: any = v3(by(38, 52), 17, by(38, 52)), t: any = U.time, ph: any = S.w.mul(6.2831853);
    const flutter: any = v3(sin(t.mul(0.9).add(ph)), sin(t.mul(0.7).add(ph.mul(1.7))).mul(0.5), cos(t.mul(0.8).add(ph.mul(2.3)))).mul(0.4), raw: any = S.xyz.mul(box).add(V.xyz.mul(t)).add(flutter);
    const lo: any = (this.centre as any).sub(box.mul(0.5)), p: any = lo.add(raw.sub(lo).sub(floor(raw.sub(lo).div(box)).mul(box))).toVar(), rel: any = p.sub(this.centre).div(box).mul(2).abs(), at: any = length(p.sub(cameraPosition)).toVar(), size: any = max(V.w, at.mul(0.00085)).toVar();
    // at speed a flake is a short streak along its way past the lens; near the lens and at the faces of the box it fades
    const M: any = cameraViewMatrix, view: any = M.mul(v4(p, 1)).xyz.toVar(), run: any = M.mul(v4(V.xyz.sub(this.camVel).mul(1 / 90), 0)).xyz.toVar();
    const along: any = v2(run.x.sub(view.x.div(view.z).mul(run.z)), run.y.sub(view.y.div(view.z).mul(run.z))).toVar(), len: any = length(along).toVar(), dir: any = mix(v2(0, 1), along.div(max(len, 1e-5)), step(1e-4, len)).toVar(), k: any = min(len.mul(0.5), 0.5), c: any = positionGeometry;
    const m = new THREE.NodeMaterial(); m.transparent = true; m.depthWrite = false; m.fog = false; m.side = THREE.DoubleSide; m.blending = THREE.CustomBlending; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
    m.vertexNode = (cameraProjectionMatrix as any).mul(v4(view.add(v3(dir.mul(c.y.mul(size.add(k))).add(v2(dir.y, dir.x.negate()).mul(c.x.mul(size))), 0)), 1));
    const lit: any = varying(L.floating(p).mul(0.95)), a: any = varying(smoothstep(1, 0.8, max(rel.x, max(rel.y, rel.z))).mul(step(S.w, U.flakes)).mul(smoothstep(0.7, 2.2, at)).mul(V.w.div(size).mul(0.75).add(0.25)).mul(size.div(size.add(k.mul(0.6)))).mul(dryCabin(p).oneMinus())), e: any = varying(c.xy);
    m.fragmentNode = v4(lit, a.mul(smoothstep(1, 0.25, length(e))).mul(0.92)); this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 71; this.mesh.name = 'snowfall';
  }
  update(dt: number, cam: THREE.Camera, force = false) {
    this.mesh.visible = force || (U.flakes.value as number) > 0.01; const p = cam.position, v = this.v;
    if (dt > 0) { v.subVectors(p, this.last).divideScalar(dt); if (v.lengthSq() < 9000) this.vel.lerp(v, 1 - Math.exp(-dt * 5)); else this.vel.set(0, 0, 0); } this.last.copy(p);
    this.camVel.value.copy(this.vel); v.set(this.vel.x, 0, this.vel.z).multiplyScalar(0.42); const l = v.length(); if (l > 14) v.multiplyScalar(14 / l); this.centre.value.copy(p).add(v); this.centre.value.y += 3.5;
  }
}
