// Falling rain and its splashes, drawn by the light that is really there: a streak is invisible in the dark and flares amber under a street
// lamp, white in a headlight, red and blue beside a police car (the same light maps as the street, read in the vertex shader).
import { dryCabin } from '../vehicle/cabin/cabinLight';
import * as THREE from 'three/webgpu';
import { attribute, cameraPosition, cameraProjectionMatrix, cameraViewMatrix, cross, dot, exp, float, floor, fract, hash, length, max, min, mix, normalize, positionGeometry, sin, smoothstep, step, uniform, uv, varying, vec2, vec3, vec4 } from 'three/tsl';
import { by } from '../core/quality';
import { U } from './kit';
import { indoors } from './relief';
import type { Lighting } from './lighting';
import { SKY } from './sky';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4;
const quad = (n: number) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2)); g.setIndex([0, 1, 2, 0, 2, 3]); const s = new Float32Array(n * 4); let q = 7; for (let i = 0; i < s.length; i++) { q = (q * 16807) % 2147483647; s[i] = q / 2147483647; } g.setAttribute('seed', new THREE.InstancedBufferAttribute(s, 4)); g.instanceCount = n; return g; };

export class Rain {
  readonly root = new THREE.Group();
  private drift = uniform(new THREE.Vector3()); private camVel = uniform(new THREE.Vector3()); private last = new THREE.Vector3(); private streaks: THREE.Mesh; private splash: THREE.Mesh;
  constructor(L: Lighting) {
    const box = v3(26, 15, 26), S: any = attribute('seed', 'vec4');
    // ---- streaks: a box of drops that wraps round the eye
    const speed: any = S.w.mul(2.5).add(8), fall: any = v3(1.4, speed.negate(), 0.6);
    const base: any = S.xyz.mul(box).add(v3(1.4, 0, 0.6).mul(U.time)).sub(v3(0, speed.mul(U.time), 0));
    const c0: any = (cameraPosition as any).add(this.drift), rel: any = base.sub(c0).add(box.mul(0.5)), at: any = c0.sub(box.mul(0.5)).add(rel.sub(floor(rel.div(box)).mul(box))).toVar();
    const vel: any = fall.sub(this.camVel), streak: any = vel.mul(1 / 60).mul(1.15), eye: any = normalize(at.sub(cameraPosition)), side: any = normalize(cross(streak, eye));
    const dist: any = length(at.sub(cameraPosition)), wide: any = max(f(0.0035), dist.mul(0.00085)).mul(S.y.mul(0.5).add(0.75));
    const p: any = at.add(streak.mul((positionGeometry as any).y)).add(side.mul((positionGeometry as any).x.mul(wide)));
    const m = new THREE.NodeMaterial(); m.transparent = true; m.depthWrite = false; m.fog = false; m.side = THREE.DoubleSide; m.blending = THREE.CustomBlending; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
    m.vertexNode = (cameraProjectionMatrix as any).mul((cameraViewMatrix as any).mul(v4(p, 1)));
    const lit: any = varying(L.floating(at).mul(1.5).add(SKY.haze)), a: any = varying(smoothstep(0.5, 1.6, dist).mul(smoothstep(14, 8, dist)).mul(f(0.0035).div(wide).mul(0.55).add(0.25)).mul(U.rain).mul(step(indoors(at), 0.05)).mul(dryCabin(at).oneMinus()));
    const u: any = uv(); m.fragmentNode = v4(lit, a.mul(smoothstep(0, 0.35, u.y).mul(smoothstep(1, 0.7, u.y))).mul(f(1).sub(u.x.sub(0.5).abs().mul(2).pow(2))).mul(0.42));
    this.streaks = new THREE.Mesh(quad(by(2600, 7000)), m);
    // ---- splashes: a crown of water for a tenth of a second where a drop lands
    const T: any = (U.time as any).mul(4.2).add(S.w.mul(17)), k: any = floor(T), age: any = fract(T);
    const h1: any = hash(S.x.mul(9973).add(k.mul(1.37))), h2: any = hash(S.y.mul(7919).add(k.mul(2.11))), r: any = 24;
    const fwd: any = (cameraPosition as any).xz.add(this.drift.xz.mul(1.4)), cell: any = v2(h1, h2).mul(r), g0: any = cell.sub(fwd).add(r / 2), q: any = fwd.sub(r / 2).add(g0.sub(floor(g0.div(r)).mul(r)));
    const ground: any = L.fields.groundAt(q), sp: any = v3(q.x, ground.add(0.02), q.y).toVar(), sd: any = length(sp.sub(cameraPosition)), size: any = S.z.mul(0.03).add(0.022).mul(age.mul(0.9).add(0.5));
    const right: any = v3((cameraViewMatrix as any).element(0).x, (cameraViewMatrix as any).element(1).x, (cameraViewMatrix as any).element(2).x);
    const s = new THREE.NodeMaterial(); s.transparent = true; s.depthWrite = false; s.fog = false; s.side = THREE.DoubleSide; s.blending = m.blending; s.blendSrc = m.blendSrc; s.blendDst = m.blendDst; s.blendSrcAlpha = m.blendSrcAlpha; s.blendDstAlpha = m.blendDstAlpha;
    s.vertexNode = (cameraProjectionMatrix as any).mul((cameraViewMatrix as any).mul(v4(sp.add(right.mul((positionGeometry as any).x.mul(size))).add(v3(0, (positionGeometry as any).y.mul(size).mul(1.5), 0)), 1)));
    const sl: any = varying(L.floating(sp.add(v3(0, 0.3, 0))).mul(1.6).add(SKY.haze)), sa: any = varying(age.oneMinus().mul(smoothstep(14, 5, sd)).mul(U.rain).mul(step(indoors(sp), 0.05))), su: any = u.sub(v2(0.5, 0)), rnd: any = varying(S.z.mul(50));
    // a few beads thrown up in a fan, the lowest thickest; no outline
    const fan: any = smoothstep(0.35, 1, sin(su.x.mul(31).add(rnd)).mul(0.5).add(0.5)).mul(smoothstep(0.5, 0.05, su.x.abs().add(u.y.mul(0.25)))).mul(smoothstep(1, 0.1, u.y.add(sin(su.x.mul(57).add(rnd)).mul(0.25))));
    const foot: any = smoothstep(0.42, 0, length(v2(su.x, u.y.mul(1.6))));
    s.fragmentNode = v4(sl, sa.mul(fan.mul(0.6).add(foot.mul(0.55))).mul(0.55));
    this.splash = new THREE.Mesh(quad(by(420, 1100)), s);
    for (const x of [this.streaks, this.splash]) { x.frustumCulled = false; x.renderOrder = 70; this.root.add(x); }
  }
  update(dt: number, cam: THREE.Camera, force = false) {
    this.root.visible = force || U.rain.value > 0.02; if (!this.root.visible) return;
    const v = this.camVel.value, p = cam.position; if (dt > 0) { v.subVectors(p, this.last).divideScalar(dt); if (v.lengthSq() > 9000) v.set(0, 0, 0); } this.last.copy(p);
    this.drift.value.set(v.x, 0, v.z).multiplyScalar(0.16);   // the box rides ahead at speed
  }
}
void exp; void min; void mix; void dot;
