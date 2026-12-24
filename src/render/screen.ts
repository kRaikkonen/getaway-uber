// What happens between the opaque picture and the eye: the wet street's mirror image, light standing in the air, motion blur, bloom, the
// print. Every step is one full-screen quad; the scene is drawn once.
import * as THREE from 'three/webgpu';
import {
  Fn, If, Break, Loop, abs, clamp, cos, dot, exp, float, floor, fract, getViewPosition, length, luminance, max, min, mix, normalize, pow, reflect, screenCoordinate, screenUV, select, sin, smoothstep, sqrt, step, texture, uniform, vec2, vec3, vec4,
} from 'three/tsl';
import { LITE, by } from '../core/quality';
import { strain } from '../core/recover';
import { U } from './kit';
import { AO, Ambient } from './ambient';
import { Fields } from './fields';
import { SKY, Sky } from './sky';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4, tex: any = texture;
const half = (w = 1, h = 1, o: object = {}) => new THREE.RenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, ...o } as any);
const ign = (p: any): any => fract(f(52.9829189).mul(fract(dot(p, v2(0.06711056, 0.00583715)))));

export const LOOK = {
  exposure: uniform(1), contrast: uniform(1.06), saturation: uniform(1.04), bloom: uniform(0.07), vignette: uniform(0.28), grain: uniform(0.018),
  /** colour of the deep shadows and of the lights */
  toe: uniform(new THREE.Color(0.0, 0.0, 0.0)), warm: uniform(new THREE.Color(1, 1, 1)),
  air: uniform(0.0), blur: uniform(0.5), flash: uniform(new THREE.Vector4(0, 0, 0, 0)),
};

export class Screen {
  readonly scene: THREE.RenderTarget; private depth: THREE.DepthTexture;
  private lit = half(); private air = half(); private mips: THREE.RenderTarget[] = []; private ups: THREE.RenderTarget[] = [];
  private quads: Record<string, THREE.QuadMesh> = {};
  private projInv = uniform(new THREE.Matrix4()); private proj = uniform(new THREE.Matrix4()); private camWorld = uniform(new THREE.Matrix4()); private view = uniform(new THREE.Matrix4()); private camPos = uniform(new THREE.Vector3());
  private prevVP = uniform(new THREE.Matrix4()); private hasPrev = false; private carInv = uniform(new THREE.Matrix4());
  /** a last hand on the printed picture (rain on the lens): this pixel's linear display colour in and out */
  lens: ((seen: any) => any) | null = null;
  /** the frame behind the lens, linear light, before bloom and print: what lens and windscreen drops take their light from */
  get lightTexture() { return this.lit.texture; } get depthTexture() { return this.depth; }
  /** the water on the windscreen (src/vehicle/cabin): drawn over the lit frame into a sheet of its own, laid over motion blur and bloom
   *  (it goes with the car). glassOn: 0 leaves it out, and its sheet a single pixel until it is first wanted */
  readonly glassScene = new THREE.Scene(); readonly glassOn = uniform(0); private sheet = half();
  sheetTarget() { if (this.sheet.width !== this.w || this.sheet.height !== this.h) this.sheet.setSize(this.w, this.h); return this.sheet; }
  /** linear light -> linear display colour, as the print makes it (no bloom, no vignette) */
  graded = (c: any): any => pow(clamp(tone(mix(c.mul(LOOK.exposure), (LOOK.flash as any).xyz, (LOOK.flash as any).w)), 0, 1), v3(2.2, 2.2, 2.2));
  private w = 1; private h = 1;

  constructor(private renderer: THREE.WebGPURenderer, private fields: Fields, private sky: Sky) {
    this.depth = new THREE.DepthTexture(1, 1); this.depth.type = THREE.FloatType;
    this.scene = new THREE.RenderTarget(1, 1, { type: THREE.HalfFloatType, samples: strain > 1 ? 1 : 4, depthTexture: this.depth, storeMultisampledColorBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter } as any);
    for (let i = 0; i < by(5, 6); i++) { this.mips.push(half()); this.ups.push(half()); }
  }
  private quad(node: any) { const m = new THREE.NodeMaterial(); m.fragmentNode = node; m.depthTest = m.depthWrite = false; m.fog = false; return new THREE.QuadMesh(m); }

  setSize(w: number, h: number) {
    if (w === this.w && h === this.h) return;
    this.w = w; this.h = h; this.scene.setSize(w, h); this.lit.setSize(w, h); this.ambient?.setSize(w, h);
    const a = by(4, 3); this.air.setSize(Math.ceil(w / a), Math.ceil(h / a));
    let x = w, y = h; this.mips.forEach((m, i) => { x = Math.max(2, x >> 1); y = Math.max(2, y >> 1); m.setSize(x, y); this.ups[i].setSize(x, y); });
  }

  private viewPos = (uv: any, d: any): any => (getViewPosition as any)(uv, d, this.projInv);
  private depthAt = (uv: any): any => tex(this.depth, uv).x;
  readonly ambient = AO ? new Ambient(this.viewPos, this.depthAt) : null;

  build() {
    const sceneT = this.scene.texture, F = this.fields;
    const world = (v: any): any => (this.camWorld as any).mul(v4(v, 1)).xyz;

    // ---- light in the air: a few steps along each ray through the lamp map, the strobes and the sun between the buildings
    this.quads.air = this.quad(Fn(() => {
      const uv: any = screenUV, d: any = this.depthAt(uv), vp: any = this.viewPos(uv, d).toVar(), far: any = min(length(vp), 110).toVar(), dir: any = normalize(world(vp).sub(this.camPos)).toVar();
      const N = LITE ? 8 : 16, j: any = ign(screenCoordinate.xy), sum: any = v3(0, 0, 0).toVar();
      Loop(N, ({ i }: any) => {
        const t0: any = f(i).add(j).div(N), t: any = t0.mul(t0).mul(far), dt: any = t0.mul(2).div(N).mul(far), p: any = (this.camPos as any).add(dir.mul(t)).toVar();
        const above: any = max(p.y.sub(F.groundAt(p.xz)), 0);
        const sun: any = (U.sunColor as any).mul(F.sunlit(p, v3(0, 0, 0))).mul(pow(max(dot(dir, U.sunDir as any), 0), 6).mul(0.5).add(0.05));
        sum.addAssign(F.flux(p, above).mul(0.08).add(sun).mul(exp(above.div(-22))).mul(dt));
      });
      return v4(sum.mul(LOOK.air), 1);
    })());

    if (this.ambient) this.quads.ao = this.quad(this.ambient.node());
    // ---- the street's mirror. Its share is in the picture's alpha (1 - share): water lies flat on the ground
    this.quads.wet = this.quad(Fn(() => {
      const uv: any = screenUV, c: any = tex(sceneT, uv).toVar(), out: any = c.xyz.toVar(), share: any = f(1).sub(c.w).toVar();
      const d: any = this.depthAt(uv).toVar(), vp: any = this.viewPos(uv, d).toVar();
      if (this.ambient) out.assign(this.ambient.apply(out, vp, (this.carInv as any).mul(v4(world(vp), 1)).xyz.toVar()));
      If(share.greaterThan(0.02).and(d.lessThan(0.99999)), () => {
        const wp: any = world(vp).toVar(), V: any = normalize(wp.sub(this.camPos)).toVar(), e = 1.5;
        const g: any = v2(F.groundAt(wp.xz.sub(v2(e, 0))).sub(F.groundAt(wp.xz.add(v2(e, 0)))), F.groundAt(wp.xz.sub(v2(0, e))).sub(F.groundAt(wp.xz.add(v2(0, e))))).div(2 * e);
        // rings of raindrops near by, wind on the film, the grain of the asphalt coming through where the water is thin
        const near: any = smoothstep(45, 6, length(vp)), thin: any = smoothstep(0.85, 0.3, share);
        const wob: any = v2(sin(wp.x.mul(2.1).add(wp.z.mul(1.3)).add(U.time)), cos(wp.z.mul(2.3).sub(wp.x.mul(0.9)).add((U.time as any).mul(1.3)))).mul(0.0035);
        const n: any = normalize(v3(g.x, 1, g.y).add(v3(wob.x, 0, wob.y)).add(this.rings(wp.xz).mul(near).mul(U.rain).mul(0.55)));
        const R: any = normalize(reflect(V, n)).toVar(), fres: any = pow(clamp(f(1).add(dot(V, n)), 0, 1), 5).mul(0.98).add(0.02);
        const vr: any = normalize((this.view as any).mul(v4(R, 0)).xyz).toVar(), o: any = vp.add(v3(0, 0, 0.02)).toVar();
        const rise: any = max(dot(R, n), 0.004), low: any = length(vp).mul(0.0022).add(0.035), N = by(18, 36), hit: any = f(0).toVar(), huv: any = v2(0, 0).toVar(), t: any = f(0).toVar(), prev: any = f(0).toVar(), was: any = f(-1).toVar(), travelled: any = f(0).toVar(), j: any = ign(screenCoordinate.xy).toVar();
        const at = (p: any): any => { const q: any = (this.proj as any).mul(v4(p, 1)); return v2(q.x.div(q.w).mul(0.5).add(0.5), f(0.5).sub(q.y.div(q.w).mul(0.5))); };
        Loop(N, ({ i }: any) => {
          prev.assign(t); const k: any = f(i).add(j).add(0.4).div(N); t.assign(k.mul(k).mul(k).mul(260).add(k.mul(6)));
          const p: any = o.add(vr.mul(t)).toVar(), q: any = at(p).toVar();
          If(p.z.greaterThan(-0.2).or(q.x.lessThan(0)).or(q.x.greaterThan(1)).or(q.y.lessThan(0)).or(q.y.greaterThan(1)), () => { Break(); });
          const z: any = this.viewPos(q, this.depthAt(q)).z, gap: any = z.sub(p.z).toVar(); If(t.mul(rise).lessThan(low), () => { gap.assign(min(gap, 0)); });   // (still in the street's own skin: not a thing to be mirrored)
          If(gap.greaterThan(0).and(was.lessThanEqual(0)), () => {   // the ray has gone behind something: where, and is it there or only behind an edge of it?
            const a: any = prev.toVar(), b: any = t.toVar();
            Loop(by(4, 6), () => { const m: any = a.add(b).mul(0.5), r: any = o.add(vr.mul(m)); const zz: any = this.viewPos(at(r), this.depthAt(at(r))).z; If(zz.greaterThan(r.z), () => { b.assign(m); }).Else(() => { a.assign(m); }); });
            const e: any = o.add(vr.mul(b)), left: any = this.viewPos(at(e), this.depthAt(at(e))).z.sub(e.z);
            If(left.lessThan(b.mul(0.035).add(0.35)), () => { huv.assign(at(e)); travelled.assign(b); hit.assign(1); Break(); });
          });
          was.assign(gap);
        });
        const above: any = f(1), Vs: any = F.skyVis(wp.xz, above), open: any = smoothstep(f(1).sub(Vs).mul(0.95).sub(0.2), f(1).sub(Vs).mul(0.95).add(0.2), R.y);
        const skyC: any = mix(F.flux(wp, above).mul(0.02), this.sky.colour(R), open), refl: any = skyC.toVar();
        If(hit.greaterThan(0.5), () => {
          // wet asphalt is rough along the line of sight: lights stretch into streaks, the longer the farther they stand
          const len: any = clamp(travelled.mul(0.0022), 0.0015, 0.085).mul(thin.mul(1.3).add(0.12)), s: any = v3(0, 0, 0).toVar(), ws: any = f(0).toVar(), T = by(7, 11);
          Loop(T, ({ i }: any) => {
            const x: any = f(i).add(j).div(T).mul(2).sub(1), w: any = exp(x.mul(x).mul(-2.2)), q: any = huv.add(v2(x.mul(len).mul(0.10).mul(sin(f(i).mul(2.4))), x.mul(len)));
            s.addAssign(min(tex(sceneT, clamp(q, v2(0.001, 0.001), v2(0.999, 0.999))).xyz, v3(24, 24, 24)).mul(w)); ws.addAssign(w);
          });
          const edge: any = smoothstep(0, 0.06, min(min(huv.x, f(1).sub(huv.x)), min(huv.y, f(1).sub(huv.y))));
          refl.assign(mix(skyC, s.div(ws), edge));
        });
        // the haze between lies over both
        const k: any = pow(share, 0.6).mul(mix(fres, f(1), share.mul(0.16)));
        out.assign(out.mul(f(1).sub(k)).add(refl.mul(k)));
      });
      return v4(out, 1);
    })());

    // ---- bloom: halved six times and added up again
    const down = (src: THREE.Texture, first: boolean) => this.quad(Fn(() => {
      const e: any = v2(1, 1).div(v2(tex(src).size(0) as any)), uv: any = screenUV, s: any = v4(0, 0, 0, 0).toVar();
      for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
        const c: any = max(tex(src, uv.add(e.mul(v2(x, y)))).xyz, v3(0, 0, 0)), w: any = first ? f(1).div(luminance(c).mul(LOOK.exposure).add(1)) : f(1);
        s.addAssign(v4(c.mul(w), w));
      }
      return v4(s.xyz.div(s.w), 1);
    })());
    const n = this.mips.length;
    this.mips.forEach((_, i) => { this.quads['down' + i] = down(i ? this.mips[i - 1].texture : this.lit.texture, i === 0); });
    for (let i = n - 2; i >= 0; i--) {
      const small = i === n - 2 ? this.mips[n - 1].texture : this.ups[i + 1].texture, own = this.mips[i].texture;
      this.quads['up' + i] = this.quad(Fn(() => {
        const e: any = v2(1, 1).div(v2(tex(small).size(0) as any)), uv: any = screenUV, s: any = v3(0, 0, 0).toVar();
        for (const [x, y, w] of [[0, 0, 4], [1, 0, 2], [-1, 0, 2], [0, 1, 2], [0, -1, 2], [1, 1, 1], [-1, 1, 1], [1, -1, 1], [-1, -1, 1]]) s.addAssign(tex(small, uv.add(e.mul(v2(x, y)))).xyz.mul(w / 16));
        return v4(mix(tex(own, uv).xyz, s, 0.62), 1);
      })());
    }

    // ---- wet + air, blurred by the camera's movement (the player's car stands still in the picture)
    const lit = this.lit.texture, airT = this.air.texture;
    const airAt = (uv: any): any => { const e: any = v2(1, 1).div(v2(tex(airT).size(0) as any)); return tex(airT, uv.add(e.mul(v2(0.5, 0.5)))).xyz.add(tex(airT, uv.add(e.mul(v2(-0.5, 0.5)))).xyz).add(tex(airT, uv.add(e.mul(v2(0.5, -0.5)))).xyz).add(tex(airT, uv.add(e.mul(v2(-0.5, -0.5)))).xyz).mul(0.25); };
    const picture = (uv: any): any => {
      const c: any = tex(lit, uv).xyz.toVar();
      const d: any = this.depthAt(uv), wp: any = world(this.viewPos(uv, d)), q: any = (this.prevVP as any).mul(v4(wp, 1)), was: any = v2(q.x.div(q.w).mul(0.5).add(0.5), f(0.5).sub(q.y.div(q.w).mul(0.5)));
      const at: any = (this.carInv as any).mul(v4(wp, 1)).xyz.toVar(), car: any = abs(at), own: any = step(car.x, 1.15).mul(step(at.y, 1.9)).mul(smoothstep(0.03, 0.12, at.y)).mul(step(car.z, 2.6));   // the road under the car moves
      const vel: any = uv.sub(was).mul(LOOK.blur).mul(own.oneMinus()).toVar(), l: any = length(vel); vel.assign(vel.mul(min(f(0.035).div(max(l, 1e-5)), 1)));
      If(l.greaterThan(0.0012), () => {
        const j: any = ign(screenCoordinate.xy).sub(0.5), s: any = c.toVar(), T = by(5, 9);
        Loop({ start: 1, end: T }, ({ i }: any) => { s.addAssign(tex(lit, uv.sub(vel.mul(f(i).add(j).div(T)))).xyz); });
        c.assign(s.div(T));
      });
      return c;
    };
    this.quads.out = this.quad(Fn(() => {
      const uv0: any = screenUV, r: any = uv0.sub(0.5), uv: any = uv0;
      const c: any = picture(uv).add(airAt(uv)).toVar();
      c.assign(mix(c, tex(this.ups[0].texture, uv).xyz, LOOK.bloom));
      If(this.glassOn.greaterThan(0.5), () => { const g: any = tex(this.sheet.texture, uv).toVar(); c.assign(c.mul(f(1).sub(g.w)).add(g.xyz)); });
      c.mulAssign((LOOK.exposure as any)); c.mulAssign(f(1).sub(dot(r, r).mul(v2(1.1, 1.1).x).mul(LOOK.vignette).mul(1.6)));
      c.assign(mix(c, (LOOK.flash as any).xyz, (LOOK.flash as any).w));
      const o: any = tone(c).toVar(); if (this.lens) o.assign(pow(clamp(this.lens(pow(clamp(o, 0, 1), v3(2.2, 2.2, 2.2))), 0, 1), v3(1 / 2.2, 1 / 2.2, 1 / 2.2)));
      const l: any = luminance(o);
      const g: any = fract(sin(dot(screenCoordinate.xy.add((U.time as any).mul(61.7)), v2(12.9898, 78.233))).mul(43758.5453)).sub(0.5);
      return v4(clamp(o.add(g.mul(LOOK.grain).mul(sqrt(max(l, 0.0)).oneMinus().mul(0.7).add(0.3))), 0, 1), 1);
    })());
  }
  private buildPlain() {
    const sceneT = this.scene.texture, lit = this.lit.texture;
    this.quads.copy = this.quad(v4(max(tex(sceneT, screenUV).xyz, v3(0, 0, 0)), 1));
    this.quads.plain = this.quad(Fn(() => {
      const uv: any = screenUV, r: any = uv.sub(0.5), c: any = tex(lit, uv).xyz.toVar();
      c.assign(mix(c, tex(this.ups[0].texture, uv).xyz, 0.07)); c.mulAssign(f(1).sub(dot(r, r).mul(0.75)));
      const o: any = film(c).toVar(), l: any = luminance(o); o.assign(mix(v3(l, l, l), o, 1.03)); o.assign(o.sub(0.4).mul(1.07).add(0.4));
      const g: any = fract(sin(dot(screenCoordinate.xy.add((U.time as any).mul(61.7)), v2(12.9898, 78.233))).mul(43758.5453)).sub(0.5);
      return v4(clamp(o.add(g.mul(0.014)), 0, 1), 1);
    })());
  }
  /** A scene that is not the city (the garage): bloom and the print only. */
  renderPlain() {
    if (!this.quads.plain) this.buildPlain();
    const r = this.renderer, go = (name: string, rt: THREE.RenderTarget | null) => { r.setRenderTarget(rt); this.quads[name].render(r); };
    go('copy', this.lit); this.mips.forEach((m, i) => go('down' + i, m)); for (let i = this.mips.length - 2; i >= 0; i--) go('up' + i, this.ups[i]);
    go('plain', null); r.setRenderTarget(null); this.hasPrev = false;
  }
  /** Drops on the street: rings spreading from random spots, a new set of them four times a second. xz -> tilt. */
  private rings = (xz: any): any => {
    const s: any = v3(0, 0, 0).toVar();
    for (const [k, size] of [[0, 0.55], [1, 0.8]] as const) {
      const p: any = xz.div(size), c: any = floor(p), T: any = (U.time as any).mul(1.7).add(fract(sin(dot(c, v2(127.1 + k * 7, 311.7))).mul(43758.5)));
      const age: any = fract(T), h: any = fract(sin(v2(dot(c, v2(269.5, 183.3)).add(floor(T).mul(17.3)), dot(c, v2(113.5, 271.9)).add(floor(T).mul(9.1)))).mul(43758.5));
      const d: any = fract(p).sub(h.mul(0.5).add(0.25)), r: any = length(d).toVar(), ring: any = sin(r.sub(age.mul(0.34)).mul(75)).mul(exp(r.sub(age.mul(0.34)).abs().mul(-26))).mul(age.oneMinus());
      const dir: any = d.div(max(r, 0.01)).mul(ring); s.addAssign(v3(dir.x, 0, dir.y));
    }
    return s;
  };

  private vp = new THREE.Matrix4(); private last = new THREE.Vector3();
  /** The scene is in this.scene; draws the picture to the canvas (or target). */
  render(cam: THREE.PerspectiveCamera, carMatrix: THREE.Matrix4 | null, wet: boolean, target: THREE.RenderTarget | null = null) {
    const r = this.renderer;
    this.projInv.value.copy(cam.projectionMatrixInverse); this.proj.value.copy(cam.projectionMatrix); this.camWorld.value.copy(cam.matrixWorld); this.view.value.copy(cam.matrixWorldInverse); this.camPos.value.setFromMatrixPosition(cam.matrixWorld);
    this.vp.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    if (!this.hasPrev || this.last.distanceToSquared(this.camPos.value) > 64) this.prevVP.value.copy(this.vp);
    if (carMatrix) this.carInv.value.copy(carMatrix).invert(); else this.carInv.value.makeTranslation(0, -9999, 0);
    const go = (name: string, rt: THREE.RenderTarget | null) => { r.setRenderTarget(rt); this.quads[name].render(r); };
    if (this.ambient) { this.ambient.setCamera(cam); this.ambient.carShade.value = 0.45 + 0.35 * Math.min(1, (U.rain.value as number) * 2); go('ao', this.ambient.target); }
    go('air', this.air); go('wet', this.lit);
    if (this.glassOn.value > 0.5) { r.setRenderTarget(this.sheetTarget()); r.setClearColor(0, 0); r.render(this.glassScene, cam); r.setClearColor(0, 1); }
    this.mips.forEach((m, i) => go('down' + i, m)); for (let i = this.mips.length - 2; i >= 0; i--) go('up' + i, this.ups[i]);
    go('out', target); r.setRenderTarget(null);
    this.prevVP.value.copy(this.vp); this.hasPrev = true; this.last.copy(this.camPos.value); void wet;
  }
}

/** The print: a photographic curve (long shoulder, a real toe) on each colour after a little cross-talk, so that lights burn
 *  towards white instead of going neon. Linear in, display out (sRGB encoding included). */
const film = (x: any): any => {
  const m: any = v3(dot(x, v3(0.86, 0.10, 0.04)), dot(x, v3(0.06, 0.88, 0.06)), dot(x, v3(0.05, 0.10, 0.85))).max(0);
  const y: any = m.mul(m.mul(2.35).add(0.05)).div(m.mul(m.mul(2.2).add(0.72)).add(0.16));   // toe, straight, shoulder to 1.07
  const c: any = v3(dot(y, v3(1.176, -0.13, -0.046)), dot(y, v3(-0.078, 1.153, -0.075)), dot(y, v3(-0.06, -0.128, 1.188)));
  return pow(clamp(c, 0, 1), v3(1 / 2.2, 1 / 2.2, 1 / 2.2));
};
/** The print with the hour's colours: exposed linear light in, display out. */
const tone = (c: any): any => Fn(() => {
  const o: any = film(c).toVar(), l: any = luminance(o).toVar();
  o.assign(mix(v3(l, l, l), o, LOOK.saturation)); o.assign(o.sub(0.42).mul(LOOK.contrast).add(0.42)); o.assign(o.mul(LOOK.warm).add((LOOK.toe as any).mul(exp(l.mul(-7))))); return o;
})();
void select;
