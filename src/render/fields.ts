// The light of the whole city in a few textures, instead of lights:
//   shade   for the sun's direction, how high the shadow of the buildings stands over every square metre (made once per sun);
//   vis     how much sky a point sees between the buildings, at four heights (baked offline);
//   lamps   every street lamp, shop front and sign splatted into a 2 m map, shadowed by the buildings, with the mean direction
//           it comes from (made once);
//   frame   the same round the player, redrawn every frame: headlights, brake lights, police strobes.
// Any material asks them at its own position (render/lighting): hundreds of lights for the price of six texture reads.
import * as THREE from 'three/webgpu';
import {
  Fn, If, Loop, attribute, clamp, dot, exp, float, floor, fract, length, max, min, mix, normalize, positionGeometry, screenCoordinate, select, smoothstep, sqrt, step, texture, textureLoad, uniform, varying, vec2, vec3, vec4, ivec2,
} from 'three/tsl';
import { LITE } from '../core/quality';
import { once, squash } from './upload';
import { FrameLight, U, frameLights, lightCount } from './kit';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4, tex: any = texture;

export interface Lamp { x: number; y: number; z: number; r: number; g: number; b: number; i: number; reach: number; k: string }
export interface FieldData { x0: number; z0: number; w1: number; h1: number; w2: number; h2: number; ground: Uint16Array; roofs: Uint16Array; vis: Uint8Array | ImageBitmap; lamps: Lamp[] }

/** cm above y = 0 as half floats of metres. */
function heights(d: Uint16Array, w: number, h: number) {
  const o = new Uint16Array(w * h), H = THREE.DataUtils.toHalfFloat, lut = new Uint16Array(65536);
  for (let i = 0; i < 65536; i++) lut[i] = H(i / 100);
  for (let i = 0; i < o.length; i++) o[i] = lut[d[i]];
  const t = new THREE.DataTexture(o, w, h, THREE.RedFormat, THREE.HalfFloatType);
  t.minFilter = t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true;
  return once(t);
}
/** The roofs as heights over the ground field, one byte each, finer near the ground (v = sqrt(h / top)): 9 cm at a wall of 1 m, 30 cm at 10 m, half the memory. */
function overGround(d: FieldData): [THREE.DataTexture, number] {
  const { w1, h1, w2, h2, ground: G, roofs: R } = d, o = new Uint8Array(w1 * h1), W = Math.max(w1, h1), i0 = new Int32Array(W), i1 = new Int32Array(W), k = new Float32Array(W);
  const axis = (n: number, m: number) => { for (let i = 0; i < n; i++) { const q = Math.min(Math.max((i + 0.5) / 2 - 0.5, 0), m - 1); i0[i] = q; i1[i] = Math.min(i0[i] + 1, m - 1); k[i] = q - i0[i]; } };
  const row = new Float32Array(w1), each = (f: (i: number, h: number) => void) => { for (let j = 0; j < h1; j++) {
    const q = Math.min(Math.max((j + 0.5) / 2 - 0.5, 0), h2 - 1), a = Math.floor(q), b = Math.min(a + 1, h2 - 1), t = q - a;
    for (let i = 0; i < w1; i++) row[i] = (G[a * w2 + i0[i]] * (1 - k[i]) + G[a * w2 + i1[i]] * k[i]) * (1 - t) + (G[b * w2 + i0[i]] * (1 - k[i]) + G[b * w2 + i1[i]] * k[i]) * t;
    for (let i = 0; i < w1; i++) f(j * w1 + i, Math.max(R[j * w1 + i] - row[i], 0));
  } };
  axis(w1, w2); let top = 1; each((_, h) => { if (h > top) top = h; });
  const lut = new Uint8Array(Math.ceil(top) + 2); for (let i = 0; i < lut.length; i++) lut[i] = Math.min(255, Math.round(Math.sqrt(i / top) * 255));
  each((i, h) => { o[i] = lut[Math.round(h)]; });
  const t = new THREE.DataTexture(o, w1, h1, THREE.RedFormat, THREE.UnsignedByteType); t.minFilter = t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.unpackAlignment = 1; t.needsUpdate = true;
  return [once(t), top / 100];
}
const target = (w: number, h: number, type: THREE.TextureDataType = THREE.HalfFloatType, format: THREE.PixelFormat = THREE.RGBAFormat) => new THREE.RenderTarget(w, h, { type, format, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, colorSpace: THREE.NoColorSpace } as any);

const FRAME = 160, FRAME_N = LITE ? 256 : 384;   // metres round the player, texels
const MAX_FRAME = 192;

export class Fields {
  readonly ground: THREE.DataTexture; readonly roofs: THREE.DataTexture; readonly vis: THREE.Texture; private roofTop: number;
  readonly shade: THREE.RenderTarget; readonly lampA: THREE.RenderTarget; readonly lampB: THREE.RenderTarget;
  readonly frameA = target(FRAME_N, FRAME_N); readonly frameB = target(FRAME_N / 2, FRAME_N / 2);
  private origin = uniform(new THREE.Vector2()); private size1 = uniform(new THREE.Vector2()); private size2 = uniform(new THREE.Vector2());
  private frameAt = uniform(new THREE.Vector2());
  private quad: THREE.QuadMesh | null = null;
  private frameScene = [new THREE.Scene(), new THREE.Scene()]; private cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 2);
  private fPos = new THREE.InstancedBufferAttribute(new Float32Array(MAX_FRAME * 4), 4); private fCol = new THREE.InstancedBufferAttribute(new Float32Array(MAX_FRAME * 4), 4); private fDir = new THREE.InstancedBufferAttribute(new Float32Array(MAX_FRAME * 4), 4);
  private fGeo = new THREE.InstancedBufferGeometry();

  constructor(private renderer: THREE.WebGPURenderer, readonly d: FieldData) {
    this.ground = heights(d.ground, d.w2, d.h2); [this.roofs, this.roofTop] = overGround(d); d.ground = d.roofs = new Uint16Array(0);   // the GPU has them now
    this.origin.value.set(d.x0, d.z0); this.size1.value.set(d.w1, d.h1); this.size2.value.set(d.w2 * 2, d.h2 * 2);
    if (d.vis instanceof Uint8Array) this.vis = new THREE.DataTexture(d.vis, d.w2, d.h2, THREE.RGBAFormat, THREE.UnsignedByteType);
    else { this.vis = new THREE.Texture(d.vis as any); this.vis.flipY = false; }
    this.vis.minFilter = this.vis.magFilter = THREE.LinearFilter; this.vis.generateMipmaps = false; this.vis.colorSpace = THREE.NoColorSpace; this.vis.needsUpdate = true; squash(once(this.vis), true);
    this.shade = target(d.w1, d.h1, THREE.HalfFloatType, THREE.RedFormat);
    // colours only: three small floats in four bytes where the GPU can draw into them
    const thin = LITE && (renderer.backend as any).device?.features.has('rg11b10ufloat-renderable');
    this.lampA = thin ? target(d.w2, d.h2, THREE.UnsignedInt101111Type, THREE.RGBFormat) : target(d.w2, d.h2); this.lampB = target(Math.ceil(d.w2 / 2), Math.ceil(d.h2 / 2));
    this.buildLamps(); this.buildFrame();
  }

  uv1 = (p: any): any => p.sub(this.origin).div(this.size1);
  uv2 = (p: any): any => p.sub(this.origin).div(this.size2);
  groundAt = (xz: any): any => tex(this.ground, this.uv2(xz)).level(0).x;
  roofAt = (xz: any): any => { const v: any = tex(this.roofs, this.uv1(xz)).level(0).x.toVar(); return v.mul(v).mul(this.roofTop).add(this.groundAt(xz)); };

  /** keep: the material is wanted again (and is then given as the node). */
  private pass(node: any, rt: THREE.RenderTarget, keep?: (m: THREE.NodeMaterial) => void, steps = 1) {
    const m = node.isMaterial ? node as THREE.NodeMaterial : new THREE.NodeMaterial(); if (m !== node) m.fragmentNode = node; m.depthTest = m.depthWrite = false; m.fog = false;
    this.quad ??= new THREE.QuadMesh(m); this.quad.material = m;
    const r = this.renderer, prev = r.getRenderTarget(), auto = r.autoClear;
    // a large map in strips, each its own piece of work: a phone gives up on a single one that takes too long
    const W = rt.width, n = Math.max(1, Math.round((W * rt.height * steps) / 6e7)); rt.scissorTest = n > 1; r.autoClear = n < 2;
    for (let i = 0; i < n; i++) { const a = Math.floor((W * i) / n); if (n > 1) rt.scissor.set(a, 0, Math.floor((W * (i + 1)) / n) - a, rt.height); r.setRenderTarget(rt); this.quad.render(r); }
    rt.scissorTest = false; r.autoClear = auto; r.setRenderTarget(prev); if (keep) keep(m); else m.dispose();
  }

  private sunPass: { d: any; slope: any; reach: any; m: THREE.NodeMaterial | null } | null = null;
  /** The buildings' shadow for a sun: 1 m steps near, longer far; towers of 130 m under a 20 degree sun reach 350 m. */
  setSun(dir: THREE.Vector3) {
    const flat = Math.hypot(dir.x, dir.z), slope = dir.y / Math.max(flat, 1e-3), to = new THREE.Vector2(dir.x / Math.max(flat, 1e-3), dir.z / Math.max(flat, 1e-3));
    if (slope > 4) { this.pass(v4(-100, 0, 0, 1), this.shade); return; }
    const N = LITE ? 72 : 128, S = (this.sunPass ??= { d: uniform(new THREE.Vector2()), slope: uniform(1), reach: uniform(1), m: null }), d: any = S.d, reach: any = S.reach, rise: any = S.slope; S.d.value.copy(to); S.slope.value = slope; S.reach.value = Math.min(420, 150 / slope);
    this.pass(S.m ?? Fn(() => {
      const p: any = screenCoordinate.xy.add(this.origin).toVar(), top: any = f(-100).toVar();
      Loop(N, ({ i }: any) => {
        const t: any = f(i).add(1).div(N), s: any = t.mul(t.mul(0.75).add(0.25)).mul(reach).add(0.7);
        top.assign(max(top, this.roofAt(p.add(d.mul(s))).sub(s.mul(rise))));
      });
      return v4(top, 0, 0, 1);
    })(), this.shade, (m) => (S.m = m), N);
  }
  /** 1 in the sun, 0 behind a building; n: the surface (moved out of the wall it belongs to). Percentage-closer over 2 x 2. */
  sunlit = (p: any, n: any): any => {
    const q: any = p.xz.add(n.xz.mul(1.6)).sub(this.origin).sub(0.5).toVar(), i: any = floor(q).toVar(), w: any = fract(q).toVar(), y: any = p.y.add(max(n.y, 0).mul(0.35)).toVar();
    const at = (x: number, z: number): any => smoothstep(-0.25, 0.25, y.sub((textureLoad as any)(this.shade.texture, ivec2(clamp(i.add(v2(x, z)), v2(0, 0), this.size1.sub(1)) as any)).x));
    return mix(mix(at(0, 0), at(1, 0), w.x), mix(at(0, 1), at(1, 1), w.x), w.y);
  };
  /** Share of the sky a point sees; above: metres over the ground. */
  skyVis = (xz: any, above: any): any => {
    const k: any = tex(this.vis, this.uv2(xz)).level(0).toVar(), h: any = above;
    const a: any = mix(k.x, k.y, smoothstep(1, 7, h)), b: any = mix(a, k.z, smoothstep(7, 18, h));
    return mix(b, k.w, smoothstep(18, 45, h));
  };

  // ------------------------------------------------------------------ the fixed lamps
  /** What a light of height h over the ground leaves at distance d along it (1 right below), gone at its reach. */
  private static falloff = (d2: any, h2: any, reach: any): any => {
    const w: any = max(f(1).sub(d2.div(reach.mul(reach))), 0);
    return h2.div(d2.add(h2)).mul(w.mul(w));
  };
  private blocked = (ax: any, ay: any, b: any, by: any, steps: number, skip: number): any => {
    const open: any = f(1).toVar();
    Loop(steps, ({ i }: any) => {
      const t: any = f(i).add(0.5).div(steps).mul(1 - skip * 2).add(skip);
      open.mulAssign(smoothstep(-0.5, 1.5, mix(ay, by, t).sub(this.roofAt(mix(ax, b, t)))));
    });
    return open;
  };
  private buildLamps() {
    const L = this.d.lamps, n = L.length, pos = new Float32Array(n * 4), col = new Float32Array(n * 4);
    L.forEach((l, i) => { pos.set([l.x, l.y, l.z, l.reach], i * 4); col.set([l.r * l.i, l.g * l.i, l.b * l.i, l.k === 'street' ? 0 : l.k === 'poi' ? 0.05 : 0.12], i * 4); });
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('lp', new THREE.InstancedBufferAttribute(pos, 4)); g.setAttribute('lc', new THREE.InstancedBufferAttribute(col, 4)); g.instanceCount = n;
    const r = this.renderer, prev = r.getRenderTarget(), auto = r.autoClear;
    for (const [rt, second] of [[this.lampA, false], [this.lampB, true]] as const) {
      const m = this.splat(attribute('lp', 'vec4'), attribute('lc', 'vec4'), null, second, this.origin, this.size2, 10);
      const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; const s = new THREE.Scene(); s.add(mesh);
      r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); if (n) r.render(s, this.cam); m.dispose();
    }
    r.setRenderTarget(prev); r.autoClear = auto; g.dispose();
  }
  /** Additive quads over a map; second: the direction map (mean direction x brightness), else colour. */
  private splat(P: any, C: any, D: any, second: boolean, origin: any, size: any, steps: number) {
    const m = new THREE.NodeMaterial(); m.transparent = true; m.blending = THREE.CustomBlending; m.blendSrc = m.blendDst = m.blendSrcAlpha = m.blendDstAlpha = THREE.OneFactor; m.depthTest = m.depthWrite = false; m.fog = false; m.side = THREE.DoubleSide;
    const at: any = P.xz.add(positionGeometry.xy.mul(P.w)), ndc: any = (at as any).sub(origin).div(size);
    m.vertexNode = v4(ndc.x.mul(2).sub(1), f(1).sub(ndc.y.mul(2)), 0.5, 1);
    const vP: any = varying(P), vC: any = varying(C), vAt: any = varying(at), vD: any = D ? varying(D) : null;
    m.fragmentNode = Fn(() => {
      const gy: any = this.groundAt(vAt), h: any = max(vP.y.sub(gy), 0.6).toVar(), dv: any = vP.xz.sub(vAt).toVar(), d2: any = dot(dv, dv).toVar();
      const e: any = Fields.falloff(d2, h.mul(h).add(vD ? 1.5 : 0), vP.w).toVar();
      if (vD) {
        // a beam: a soft-edged fan thrown ahead, brighter some way out than right at the lamp (it looks along the road)
        const d: any = sqrt(d2).max(0.05), c: any = dot(dv.negate().div(d), vD.xy), beam: any = smoothstep(vD.z, mix(vD.z, f(1), 0.6), c);
        const far: any = max(f(1).sub(d.div(vP.w)), 0);
        const fan: any = beam.mul(far.mul(far)).mul(smoothstep(0.3, 5, d)).mul(f(9).div(d.add(9))).mul(3.0);
        e.assign(select(vD.z.greaterThan(0.001), fan, e));
      }
      If(e.greaterThan(0.002), () => { e.mulAssign(this.blocked(vP.xz, vP.y, vAt, gy.add(1), steps, vD ? 0.12 : 0.1)); });
      if (!second) return v4(vC.xyz.mul(e), 1);
      const l: any = dot(vC.xyz, v3(0.3, 0.6, 0.1)).mul(e), dir: any = normalize(v3(dv.x, vD ? h.add(sqrt(d2).mul(0.55).mul(step(0.001, vD.z))) : h, dv.y));   // a beam skims the road, whose grains stand up to it: lifted, or the street ahead stays black
      return v4(dir.mul(l), l);
    })();
    return m;
  }

  // ------------------------------------------------------------------ this frame's lights
  private buildFrame() {
    const g = this.fGeo;
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    for (const a of [this.fPos, this.fCol, this.fDir]) a.setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('lp', this.fPos); g.setAttribute('lc', this.fCol); g.setAttribute('ld', this.fDir); g.instanceCount = 0;
    const size = uniform(new THREE.Vector2(FRAME, FRAME));
    this.frameScene.forEach((s, k) => { const mesh = new THREE.Mesh(g, this.splat(attribute('lp', 'vec4'), attribute('lc', 'vec4'), attribute('ld', 'vec4'), k === 1, this.frameAt, size, LITE ? 5 : 8)); mesh.frustumCulled = false; s.add(mesh); });
  }
  /** Draws the frame's lights round the player (after every module has called light()). */
  drawFrame(focus: THREE.Vector3) {
    const t = FRAME / FRAME_N; this.frameAt.value.set(Math.round((focus.x - FRAME / 2) / t) * t, Math.round((focus.z - FRAME / 2) / t) * t);
    const a = this.fPos.array as Float32Array, c = this.fCol.array as Float32Array, d = this.fDir.array as Float32Array;
    let n = 0;
    for (let i = 0, m = lightCount(); i < m && n < MAX_FRAME; i++) {
      const l: FrameLight = frameLights[i];
      if (Math.abs(l.x - focus.x) > FRAME / 2 + l.reach || Math.abs(l.z - focus.z) > FRAME / 2 + l.reach) continue;
      const o = n * 4; a[o] = l.x; a[o + 1] = l.y; a[o + 2] = l.z; a[o + 3] = l.reach; c[o] = l.r; c[o + 1] = l.g; c[o + 2] = l.b; c[o + 3] = 0; d[o] = l.dirX!; d[o + 1] = l.dirZ!; d[o + 2] = l.cone!; n++;
    }
    this.fGeo.instanceCount = n;
    for (const b of [this.fPos, this.fCol, this.fDir]) { b.clearUpdateRanges(); b.addUpdateRange(0, Math.max(4, n * 4)); b.needsUpdate = true; }
    const r = this.renderer, prev = r.getRenderTarget(); r.setClearColor(0, 0);
    [this.frameA, this.frameB].forEach((rt, k) => { r.setRenderTarget(rt); r.clear(); if (n) r.render(this.frameScene[k], this.cam); });
    r.setRenderTarget(prev);
  }

  // ------------------------------------------------------------------ what a surface receives
  /** Light arriving round a point, before any normal: colour of all lamps and frame lights (for fog, rain, reflections). */
  flux = (p: any, above: any): any => {
    const up: any = exp(max(above.sub(7), 0).div(-5)), low: any = exp(max(above.sub(1.6), 0).div(-4)), q: any = p.xz.sub(this.frameAt).div(FRAME);
    const inside: any = step(0.002, min(min(q.x, q.y), min(f(1).sub(q.x), f(1).sub(q.y))));
    return tex(this.lampA.texture, this.uv2(p.xz)).level(0).xyz.mul(up).mul(U.night).mul(LAMP).add(tex(this.frameA.texture, q).level(0).xyz.mul(low).mul(inside).mul(BEAM));
  };
  /** Irradiance on a surface (three's units: the diffuse then multiplies by albedo / pi). */
  irradiance = (p: any, n: any, above: any): any => {
    const E: any = v3(0, 0, 0).toVar();
    const one = (A: any, B: any, fade: any, lampH: number): any => {
      const k: any = B.xyz.div(max(B.w, 1e-4)).toVar(), y: any = k.y.mul(clamp(f(1).sub(above.div(lampH)), -0.5, 1));   // the light's mean direction, from this height
      const L: any = v3(k.x, y, k.z), m: any = clamp(length(L), 0, 1);
      return A.xyz.mul(max(dot(n, L), 0).add(m.oneMinus().mul(0.4)).add(0.07)).mul(fade);
    };
    If((U.night as any).greaterThan(0.01), () => {
      E.addAssign(one(tex(this.lampA.texture, this.uv2(p.xz)).level(0), tex(this.lampB.texture, this.uv2(p.xz)).level(0), exp(max(above.sub(7), 0).div(-5)), 9).mul(U.night).mul(LAMP));
    });
    const q: any = p.xz.sub(this.frameAt).div(FRAME).toVar(), inside: any = smoothstep(0, 0.06, min(min(q.x, q.y), min(f(1).sub(q.x), f(1).sub(q.y)))).toVar();
    If(inside.greaterThan(0), () => {
      E.addAssign(one(tex(this.frameA.texture, q).level(0), tex(this.frameB.texture, q).level(0), exp(max(above.sub(1.6), 0).div(-4)), 6).mul(inside).mul(BEAM));
    });
    return E;
  };
}
/** Scales of the maps: a street lamp's pool, a headlamp's. */
export const LAMP: any = uniform(9), BEAM: any = uniform(9);
