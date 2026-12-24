// Ambient occlusion from the frame's own depth (after the rally game's render/screenAO): half resolution, taps on a spiral turned per
// pixel, normals from the depth; put back at full size over the nearest small texels weighted by depth, which also averages the turning
// pattern away. Near taps find creases (kerbs, steps, wheel arches), far ones the shade at walls, under cars, bushes and benches.
// It darkens finished colour, so it holds back where direct light dominates. ?ao=0 leaves it out.
import * as THREE from 'three/webgpu';
import { Fn, If, Loop, abs, clamp, cos, cross, dot, float, fract, length, max, min, mix, normalize, screenCoordinate, screenUV, sin, smoothstep, sqrt, texture, uniform, vec2, vec3, vec4 } from 'three/tsl';
import { by } from '../core/quality';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4, RADIUS = 1.8, REACH = 160, TAPS = by(8, 16);
export const AO = typeof location === 'undefined' || new URLSearchParams(location.search).get('ao') !== '0';

export class Ambient {
  readonly target = new THREE.RenderTarget(1, 1, { type: THREE.HalfFloatType, format: THREE.RGFormat, depthBuffer: false, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  readonly strength = uniform(2.3); /** the sky's light the own car keeps from the ground under it; more of it when there is no sun shadow to stand on */ readonly carShade = uniform(0.45);
  private size = uniform(new THREE.Vector2(1, 1)); private full = uniform(new THREE.Vector2(1, 1)); private tan = uniform(new THREE.Vector2(1, 1));
  /** viewPos: view space position from screen uv and depth; depthAt: the frame's depth */
  constructor(private viewPos: (uv: any, d: any) => any, private depthAt: (uv: any) => any) {}
  setSize(w: number, h: number) { const a = Math.max(1, w >> 1), b = Math.max(1, h >> 1); this.target.setSize(a, b); this.size.value.set(a, b); this.full.value.set(w, h); }
  setCamera(c: THREE.PerspectiveCamera) { const e = c.projectionMatrix.elements; this.tan.value.set(1 / e[0], 1 / e[5]); }
  /** Openness (1 = all of the sky's light arrives) and distance. */
  node(): any {
    // (each point from the middle of its own texel: a half texel beside it lifts a flat street out of its plane, in stripes)
    const at = (uv: any): any => { const q: any = uv.mul(this.full).floor().add(0.5).div(this.full).toVar(); return this.viewPos(q, this.depthAt(q)); }, T: any = this.tan;
    return Fn(() => {
      const uv: any = screenUV, P: any = at(uv).toVar(), z: any = P.z.negate().toVar(), res: any = v4(1, min(z, 60000), 0, 1).toVar();
      If(z.lessThan(REACH), () => {
        const px: any = v2(1, 1).div(this.size as any);
        // on each axis from the neighbour that lies nearer in depth: no bend at silhouettes
        const side = (o: any): any => { const a: any = at(uv.add(o)).toVar(), b: any = at(uv.sub(o)).toVar(); return abs(a.z.sub(P.z)).lessThan(abs(b.z.sub(P.z))).select(a.sub(P), P.sub(b)); };
        const N: any = normalize(cross(side(v2(px.x, 0)), side(v2(0, px.y.negate())))).toVar(), c: any = screenCoordinate.xy;
        const turn: any = fract(f(52.9829189).mul(fract(c.x.mul(0.06711056).add(c.y.mul(0.00583715))))).mul(6.2831853), reach: any = min(f(RADIUS * 0.5).div(z).div(T.y), 0.22).toVar(), asp: any = T.y.div(T.x), occ: any = f(0).toVar();
        Loop(TAPS, ({ i }: any) => {
          const k: any = f(i).add(0.5).div(TAPS), a: any = f(i).mul(2.3999632).add(turn), r: any = k.mul(k).mul(0.92).add(0.08).mul(reach), q: any = clamp(uv.add(v2(cos(a).mul(asp), sin(a)).mul(r)), 0.001, 0.999);
          const v: any = at(q).sub(P).toVar(), d2: any = dot(v, v).toVar();
          // the cosine over the surface, less what a hair of slope or the depth's steps would give; fading with distance
          occ.addAssign(max(dot(v, N).sub(z.mul(0.0025)).sub(0.004), 0).div(sqrt(max(d2, 1e-6))).mul(clamp(f(1).sub(d2.div(RADIUS * RADIUS * 1.6)), 0, 1)));
        });
        res.x.assign(clamp(f(1).sub(occ.div(TAPS).mul(this.strength).mul(smoothstep(REACH, REACH * 0.5, z)).mul(smoothstep(0.8, 1.6, z))), 0, 1));   // not in the cabin: it has its own
      });
      return res;
    })();
  }
  /** The colour with the occlusion on it. vp: this pixel in view space; car: the same place in the own car's axes. */
  apply(col: any, vp: any, car: any): any {
    return Fn(() => {
      const c: any = v3(col).toVar(), z: any = vp.z.negate().toVar();
      If(z.lessThan(REACH), () => {
        const S: any = this.size, p: any = screenUV.mul(S).sub(0.5), base: any = p.floor().toVar(), fr: any = p.sub(base).toVar(), sum: any = f(0).toVar(), ws: any = f(1e-4).toVar();
        for (const [x, y] of [[0, 0], [1, 0], [0, 1], [1, 1], [-1, 0], [2, 1], [0, 2], [1, -1]]) {
          const s: any = (texture as any)(this.target.texture, base.add(v2(x + 0.5, y + 0.5)).div(S)).toVar(), w: any = max(f(1.9).sub(length(v2(x, y).sub(fr))), 0.02).mul(max(f(1).sub(abs(s.y.sub(z)).div(z.mul(0.02).add(0.05))), 0.002)).toVar();
          sum.addAssign(s.x.mul(w)); ws.addAssign(w);
        }
        const ao: any = sum.div(ws).toVar();
        If(z.lessThan(40), () => {
          const e: any = abs(car.xz).sub(v2(0.78, 2.08)).toVar(), d: any = length(max(e, 0)).add(min(max(e.x, e.y), 0)), gap: any = max(car.y.negate(), 0);
          ao.mulAssign(f(1).sub(f(1).sub(smoothstep(gap.mul(-0.6).sub(0.42), gap.mul(1.5).add(0.5), d)).mul(this.carShade).mul(f(1).sub(smoothstep(0.05, 0.13, car.y))).mul(f(1).sub(clamp(gap.div(1.2), 0, 1)))));
        });
        // light in a corner still bounces: bright surfaces darken less; and hardly at all where the sun or a lamp lies on them
        const l: any = dot(c, v3(0.2126, 0.7152, 0.0722)), multi: any = mix(v3(ao, ao, ao), v3(1, 1, 1), clamp(c.mul(0.55), 0, 0.45).mul(ao)); c.mulAssign(mix(multi, v3(1, 1, 1), smoothstep(0.35, 1.8, l).mul(0.45)));
      });
      return c;
    })();
  }
}
