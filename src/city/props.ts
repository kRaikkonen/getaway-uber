// Things made of painted metal, wood and concrete: one material for all, colours in the vertices, and one instanced mesh per
// family (lamps, signals, small things) that shows what is near.
import * as THREE from 'three/webgpu';
import {
  Discard, Fn, If, abs, attribute, clamp, int, ivec2, textureLoad, dFdx, dFdy, float, floor, fract, length, max, mix, normalize, positionWorld, cameraPosition, screenCoordinate, select, smoothstep, sin, step, texture, transformNormalToView, varying, vec2, vec3, dot, cos,
} from 'three/tsl';
import { U } from '../render/kit';
import { by } from '../core/quality';
import { Build } from './buildings';
import type { Sight } from './chunks';
import { L, Tiles } from './textures';
import { flat, noise2 } from './tsl';
import { PICTURE, packPoints, packUv, points, propUv } from './pack';

const f: any = float, v2: any = vec2, v3: any = vec3, tx: any = texture, sel: any = select, night: any = U.night;
/** What a prop's surface is. */
export const C = { paint: 0, metal: 1, lamp: 2, neon: 3, sign: 4, glass: 5, wood: 6, concrete: 7, red: 8, amber: 9, green: 10, brick: 11, sheet: 12, blink: 13, room: 14, hazard: 15, mesh: 16, leafy: 17, name: 18, bars: 19, bush: 20, /** beds, laid out by where they are: bark, lawn, river stones */ bark: 21, lawn: 22, stones: 23 };
type V = [number, number, number];

/** Build with a colour and a surface; `id` is free (the kind, or how far out on a signal's arm). */
export class Prop extends Build {
  col: number[] = [0.4, 0.4, 0.4]; code = 0; c: number[] = []; e: number[] = []; pivot: number[] | null = null;
  vert(a: V, n: V, u: number, v: number, l: number, part: number) { const q = (x: number) => Math.sqrt(Math.min(1, Math.max(0, x))) * 255; this.c.push(q(this.col[0]), q(this.col[1]), q(this.col[2]), 255); if (this.pivot) this.e.push(...this.pivot); return super.vert(a, n, u, v, l, part); }
  set(code: number, r = 0.4, g = r, b = r) { this.code = code; this.col = [r, g, b]; return this; }
  at(x: number, y: number, z: number, hx: number, hz: number, h: number, tx1 = 1, tz1 = 0) { this.box(x, y, z, tx1, tz1, hx, hz, h, this.code, true); return this; }
  pole(x: number, y: number, z: number, r0: number, r1: number, h: number, sides = 8, cap = false) { this.cone(x, y, z, r0, r1, h, this.code, by(Math.min(sides, Math.max(r0, r1) > 0.13 ? 6 : 5), sides), cap); return this; }
  /** A rod between two points. */
  rod(a: V, b: V, r: number, sides = 4) {
    const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), l = d.length(); d.normalize(); const s = new THREE.Vector3(0.3, 0.1, 1).cross(d).normalize(), t = new THREE.Vector3().crossVectors(d, s);
    for (let k = 0; k < sides; k++) { const p = (j: number, e: V): V => { const w = (j / sides) * 6.2832; return [e[0] + (s.x * Math.cos(w) + t.x * Math.sin(w)) * r, e[1] + (s.y * Math.cos(w) + t.y * Math.sin(w)) * r, e[2] + (s.z * Math.cos(w) + t.z * Math.sin(w)) * r]; }, w = ((k + 0.5) / sides) * 6.2832, n: V = [s.x * Math.cos(w) + t.x * Math.sin(w), s.y * Math.cos(w) + t.y * Math.sin(w), s.z * Math.cos(w) + t.z * Math.sin(w)]; this.quad(p(k, a), p(k + 1, a), p(k + 1, b), p(k, b), n, this.code, [0, 0, r * 2, 0, r * 2, l, 0, l]); }
    return this;
  }
  /** A flat plate facing n with its own picture area. */
  plate(x: number, y: number, z: number, rx: number, rz: number, w: number, h: number, uv = [0, 1, 1, 0], both = false) {
    const n: V = [-rz, 0, rx], p = (a: number, b: number): V => [x + rx * a * w / 2, y + b * h, z + rz * a * w / 2];
    this.quad(p(-1, 0), p(1, 0), p(1, 1), p(-1, 1), n, this.code, [uv[0], uv[1], uv[2], uv[1], uv[2], uv[3], uv[0], uv[3]]);
    if (both) this.quad(p(1, 0), p(-1, 0), p(-1, 1), p(1, 1), [-n[0], 0, -n[2]], this.code, [uv[0], uv[1], uv[2], uv[1], uv[2], uv[3], uv[0], uv[3]]); return this;
  }
  disc(x: number, y: number, z: number, r: number, sides = 8) { sides = by(Math.min(sides, 8), sides); for (let k = 0; k < sides; k++) { const a = (k / sides) * 6.2832, b = ((k + 1) / sides) * 6.2832; this.tri([x, y, z], [x + Math.cos(a) * r, y + Math.sin(a) * r, z], [x + Math.cos(b) * r, y + Math.sin(b) * r, z], [0, 0, 1], this.code, [0, 0, 1, 0, 0, 1]); } return this; }
  /** What stands still for ever, 20 bytes a corner instead of 40 (propMaterial's still). The ids are not in it. */
  still(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry(), n = this.p.length / 3, nor = Int8Array.from(this.n), col = Uint8Array.from(this.c), uv = new Uint16Array(n * 2);
    for (let k = 0; k < n; k++) { const c = this.w[k * 2 + 1], s = c === C.sign ? PICTURE : 1; nor[k * 4 + 3] = c; col[k * 4 + 3] = packUv(this.q[k * 3] * s, this.q[k * 3 + 1] * s, uv, k * 2); }
    g.setAttribute('position', packPoints(new Float32Array(this.p))); g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true)); g.setAttribute('puv', new THREE.BufferAttribute(uv, 2, true)); g.setAttribute('pcol', new THREE.BufferAttribute(col, 4, true));
    g.setIndex(this.i); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5); return g;
  }
  geometry(instanced = false): THREE.BufferGeometry {
    const g: THREE.BufferGeometry = instanced ? new THREE.InstancedBufferGeometry() : new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Int8Array.from(this.n), 4, true));
    g.setAttribute('puv', new THREE.Float32BufferAttribute(this.q, 3)); g.setAttribute('pid', new THREE.Float32BufferAttribute(this.w, 2)); g.setAttribute('pcol', new THREE.BufferAttribute(Uint8Array.from(this.c), 4, true)); if (this.e.length) g.setAttribute('ppiv', new THREE.Float32BufferAttribute(this.e, 4));
    g.setIndex(this.i); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5); return g;
  }
}
/** Picture area of shop sign k (0..47), street name k (48..63) or poster k (64, 65) on signs.png. */
export const signUv = (k: number): number[] => { const e = 0.003; if (k >= 64) return [(k - 64) * 0.5 + e, 1 - e, (k - 64) * 0.5 + 0.5 - e, 0.8 + e]; const u = (k % 4) / 4, v = (k >> 2) * 0.05; return [u + e, v + 0.05 - e, u + 0.25 - e, v + e]; };

/** how far out on a signal's arm the street's name hangs: the id of its plate, which a signal without a name (iB.w -1) does not show */
const NAME_AT = 0.26;
export interface PropOptions { /** instances: iA (x, y, z, heading), iB (four numbers). kind: iB.x picks the part whose id it is; arm: id runs out along the arm of iB.x metres */ inst?: 'kind' | 'arm'; position?: any; normal?: any; /** for Prop.still() */ still?: boolean; /** everything about a corner given by who asks (src/city/lots.ts takes it from a storage buffer) */ src?: { position: any; normal: any; code: any; col: any; uv: any } }
export function propMaterial(T: Tiles, o: PropOptions = {}) {
  const m = new THREE.MeshStandardNodeMaterial(); m.side = THREE.DoubleSide; m.shadowSide = THREE.DoubleSide;
  const n4: any = o.src ? null : attribute('normal', 'vec4'), col4: any = o.src ? o.src.col : attribute('pcol', 'vec4'), pid: any = o.src ? v2(0, o.src.code) : o.still ? v2(0, n4.w.mul(127)) : attribute('pid', 'vec2'), iA: any = o.inst ? attribute('iA', 'vec4') : null, iB: any = o.inst ? attribute('iB', 'vec4') : null, n0: any = o.src ? o.src.normal : n4.xyz;
  const turn = (p: any): any => { const c: any = cos(iA.w), s: any = sin(iA.w); return v3(p.x.mul(c).sub(p.z.mul(s)), p.y, p.x.mul(s).add(p.z.mul(c))); };
  let wn: any = o.normal ?? n0; if (o.src) m.positionNode = o.src.position; else if (o.position) m.positionNode = o.position; else if (o.still) m.positionNode = points();
  if (o.inst) {
    const p: any = attribute('position', 'vec3'); wn = turn(n0);
    m.positionNode = o.inst === 'kind' ? turn(p).mul(sel(abs(pid.x.sub(iB.x)).lessThan(0.5), f(1), f(0))).add(iA.xyz) : turn(v3(p.x.sub(pid.x.sub(sel(pid.x.greaterThan(1.5), f(2), f(0))).mul(iB.x)), p.y, p.z).mul(sel(pid.x.greaterThan(1.5).and(abs(iB.x).lessThan(13)).or(abs(pid.x.sub(NAME_AT)).lessThan(0.005).and(iB.w.lessThan(-0.5))), f(0), f(1)))).add(iA.xyz);   // from 2 on: only on a long arm; the name's plate: only with a name
  }
  const N: any = varying(wn, 'pN'), uv: any = varying(o.src ? o.src.uv : o.still ? propUv('puv', col4.w).mul(sel(abs(pid.y.sub(C.sign)).lessThan(0.5), f(1 / PICTURE), f(1))) : attribute('puv', 'vec3'), 'pUv'), code: any = flat(pid.y, 'pCode'), nameR: any = o.inst ? flat((textureLoad as any)(T.rects, ivec2(int(max(o.inst === 'arm' ? iB.w : sel(attribute('puv', 'vec3').z.greaterThan(0.5), iB.w, iB.z), 0)), 0)), 'pName') : null, c0: any = varying(col4.xyz, 'pCol'), B: any = iB ? flat(iB, 'pB') : null;
  const OUT: any = { rough: f(0.7).toVar('pRough'), metal: f(0).toVar('pMetal'), glow: v3(0).toVar('pGlow') };
  m.colorNode = Fn(() => {
    const k: any = code.add(0.5).floor().toVar(), is = (a: number): any => abs(k.sub(a)).lessThan(0.5), col: any = c0.mul(c0).toVar(), rough: any = f(0.62).toVar(), metal: any = f(0).toVar(), glow: any = v3(0).toVar(), P: any = positionWorld;
    const bed: any = k.greaterThan(20.5), q: any = (o.src ? sel(bed, P.xz, uv.xy) : uv.xy).toVar(), dx: any = dFdx(q), dy: any = dFdy(q), layer: any = sel(bed, sel(is(C.bark), f(L.litter), sel(is(C.lawn), f(L.grass), f(L.gravel))), sel(is(C.wood), f(L.wood), sel(is(C.concrete), f(L.concrete), sel(is(C.brick), f(L.brick), sel(is(C.sheet), f(L.metal), f(L.plaster)))))).toVar(), sc: any = sel(is(C.wood), f(0.55), sel(is(C.brick), f(0.476), sel(is(C.concrete), f(0.3), f(0.5)))).toVar();
    const rel: any = T.rel(q.mul(sc), layer, dx.mul(sc), dy.mul(sc)).toVar(), dirt: any = tx(T.street, P.xz.add(P.y).div(5)).z.toVar(); col.mulAssign(mix(v3(1), rel, 0.85).mul(dirt.mul(0.4).add(0.8)));
    If(is(C.metal), () => { metal.assign(0.55); rough.assign(0.48); })
      .ElseIf(is(C.lamp), () => { const w: any = B ? mix(v3(1, 0.86, 0.68), v3(1, 0.94, 0.88), step(0.5, B.y)) : c0.mul(c0); glow.assign(w.mul(night).mul(9)); col.assign(v3(0.62, 0.6, 0.55)); rough.assign(0.25); })
      .ElseIf(is(C.neon), () => { col.assign(c0.mul(c0).mul(0.5)); glow.assign(c0.mul(c0).mul(mix(f(1.3), f(2.8), night))); })
      .ElseIf(is(C.sign), () => { const c: any = tx(T.signs, q).xyz.toVar(); col.assign(c.mul(0.85)); rough.assign(0.4); glow.assign(c.mul(c).mul(night).mul(o.inst ? 0.25 : 1.9)); })
      .ElseIf(is(C.glass), () => { col.assign(v3(0.20, 0.235, 0.24)); rough.assign(0.05); metal.assign(0.6); })
      .ElseIf(is(C.wood), () => { rough.assign(0.85); }).ElseIf(is(C.concrete), () => { rough.assign(0.88); }).ElseIf(is(C.brick), () => { rough.assign(0.88); })
      .ElseIf(is(C.sheet), () => { metal.assign(0.25); rough.assign(0.5); })
      .ElseIf(is(C.blink), () => { const on: any = step(0.5, fract((U.time as any).mul(1.1).add(P.x.mul(0.37)))); col.assign(v3(0.5, 0.22, 0.02)); glow.assign(v3(3.2, 1.2, 0.08).mul(on)); })
      .ElseIf(is(C.room), () => { glow.assign(col.mul(night.mul(0.75).add(0.12))); })
      .ElseIf(is(C.hazard), () => { const s: any = step(0.5, fract(q.x.add(q.y).mul(1.6))); col.assign(mix(v3(0.55, 0.53, 0.48), v3(0.52, 0.10, 0.02), s).mul(dirt.mul(0.4).add(0.8))); rough.assign(0.5); })
      .ElseIf(is(C.mesh), () => {                                                // chain-link: wires near, a veil far off
        const a: any = fract(v2(q.x.add(q.y), q.x.sub(q.y)).mul(9)), w: any = max(length(dx), length(dy)).mul(9).toVar(), wire: any = max(step(abs(a.x.sub(0.5)), w.mul(0.5).add(0.045)), step(abs(a.y.sub(0.5)), w.mul(0.5).add(0.045))), veil: any = fract(fract(dot(screenCoordinate.xy, v2(0.06711056, 0.00583715))).mul(52.9829189));
        const rail: any = step(q.y, 0.06).add(step(2.92, q.y)).add(step(fract(q.x.div(3)), 0.02)); If(rail.lessThan(0.5).and(sel(w.greaterThan(0.22), f(0.26), wire).lessThan(sel(w.greaterThan(0.22), veil, f(0.5)))), () => { Discard(); }); col.assign(v3(0.34, 0.35, 0.35)); metal.assign(0.5); rough.assign(0.45);
      })
      .ElseIf(is(C.bars), () => {                                                // a railing's uprights, 11 cm apart; far off a veil of the same share
        const w: any = max(length(dx), length(dy)).mul(9.1).toVar(), on: any = step(abs(fract(q.x.mul(9.1)).sub(0.5)), w.mul(0.35).add(0.075)), veil: any = fract(fract(dot(screenCoordinate.xy, v2(0.06711056, 0.00583715))).mul(52.9829189));
        If(sel(w.greaterThan(0.4), f(0.2), on).lessThan(sel(w.greaterThan(0.4), veil, f(0.5))), () => { Discard(); }); metal.assign(0.3); rough.assign(0.5);
      })
      .ElseIf(is(C.leafy).or(bed), () => { rough.assign(0.9); })
      .ElseIf(is(C.bush), () => {                                                // clipped leaves: light and dark spots, even far off
        const w: any = max(length(dx), length(dy)).mul(26).toVar(), n: any = noise2(P.xz.add(P.y.mul(0.73)).mul(26)).mul(0.6).add(noise2(P.zx.sub(P.y.mul(1.31)).mul(61)).mul(0.4)); rough.assign(0.9); col.mulAssign(mix(n.mul(n).mul(2.6).add(0.25), f(1), smoothstep(0.4, 1.4, w)));
      });
    if (nameR) If(is(C.name), () => {                                            // a street's name, white on green, as wide as it is
      const w: any = nameR.zw.sub(nameR.xy).toVar(), k: any = max(f(4.1).div(w.x.div(max(w.y, 1e-5)).mul(T.shape)), 1), x: any = q.x.sub(0.5).mul(k).add(0.5).toVar(), a: any = tx(T.names, nameR.xy.add(w.mul(v2(x, q.y)))).x.mul(step(0, x)).mul(step(x, 1)).mul(step(1e-5, w.x));
      col.assign(mix(v3(0.012, 0.115, 0.055), v3(0.6, 0.6, 0.58), a)); rough.assign(0.4); glow.assign(mix(v3(0.02, 0.42, 0.15), v3(0.95, 1, 0.95), a).mul(night).mul(o.inst === 'arm' ? 0.75 : 0.1));
    });
    if (o.inst === 'arm') If(k.greaterThan(7.5).and(k.lessThan(10.5)), () => {   // a signal's lamp: two phases of 21 s, the axes take turns
      const t: any = fract((U.time as any).div(42).add(B.y.div(7)).add(B.z.mul(0.5))).mul(42).toVar(), g: any = step(t, 16), y: any = step(16, t).mul(step(t, 19.5)), r: any = step(19.5, t), on: any = sel(is(C.red), r, sel(is(C.amber), y, g)), w: any = sel(is(C.red), v3(1, 0.045, 0.02), sel(is(C.amber), v3(1, 0.42, 0.02), v3(0.03, 0.85, 0.42)));
      col.assign(w.mul(0.025).add(0.008)); glow.assign(w.mul(on).mul(mix(f(4.2), f(4.8), night))); rough.assign(0.3);
    });
    const lie: any = (U.wet as any).mul(smoothstep(0.3, 0.8, N.y)); rough.assign(mix(rough, f(0.25), lie)); col.mulAssign(f(1).sub(lie.mul(0.35)));
    OUT.rough.assign(clamp(rough, 0.04, 1)); OUT.metal.assign(metal); OUT.glow.assign(glow); return col;
  })();
  m.roughnessNode = OUT.rough; m.metalnessNode = OUT.metal; m.emissiveNode = OUT.glow;
  const V: any = cameraPosition.sub(positionWorld); m.normalNode = Fn(() => { const n: any = normalize(N).toVar(); return transformNormalToView(n.mul(sel(dot(n, V).lessThan(0), f(-1), f(1)))); })(); return m;
}

/** Many of the same: rows of 8 numbers (x, y, z, heading, four more); only those near and in view are drawn. */
export class Flock {
  readonly mesh: THREE.Mesh; private a: THREE.InstancedBufferAttribute; private b: THREE.InstancedBufferAttribute; private g: THREE.InstancedBufferGeometry; private ra = { start: 0, count: 0 }; private rb = { start: 0, count: 0 }; count = 0;
  constructor(prop: Prop, mat: THREE.Material, public rows: Float32Array, private reach: number, private size: number, cap: number, shadow = true, private keep = 45) {
    this.g = prop.geometry(true) as THREE.InstancedBufferGeometry; const at = () => { const q = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); q.setUsage(THREE.DynamicDrawUsage); return q; };
    this.a = at(); this.b = at(); this.g.setAttribute('iA', this.a); this.g.setAttribute('iB', this.b); this.g.instanceCount = 0; this.mesh = new THREE.Mesh(this.g, mat); this.mesh.frustumCulled = false; this.mesh.castShadow = shadow; this.mesh.receiveShadow = true;
  }
  update(s: Sight) {
    const R = this.rows, A = this.a.array as Float32Array, B = this.b.array as Float32Array, cap = A.length / 4, r2 = this.reach * this.reach, k2 = this.keep * this.keep, z = this.size; let n = 0;
    for (let i = 0; i < R.length && n < cap; i += 8) {
      const x = R[i], zz = R[i + 2], dx = x - s.x, dz = zz - s.z, d = dx * dx + dz * dz; if (d > r2) continue; const y = R[i + 1]; if (d > k2 && !s.sees(x, y, zz, x, y + 8, zz, z)) continue;
      const o = n * 4; A[o] = x; A[o + 1] = y; A[o + 2] = zz; A[o + 3] = R[i + 3]; B[o] = R[i + 4]; B[o + 1] = R[i + 5]; B[o + 2] = R[i + 6]; B[o + 3] = R[i + 7]; n++;
    }
    this.commit(n);
  }
  commit(n: number) { this.count = n; this.g.instanceCount = n; this.mesh.visible = n > 0; this.ra.count = this.rb.count = Math.max(4, n * 4); this.a.updateRanges.length = this.b.updateRanges.length = 0; this.a.updateRanges.push(this.ra); this.b.updateRanges.push(this.rb); this.a.needsUpdate = this.b.needsUpdate = true; }
}

// ------------------------------------------------------------------ the shapes. x right, y up, -z the front (towards the street)
export function lampProp(): Prop {
  const p = new Prop();
  p.id = 0; p.set(C.concrete, 0.3).pole(0, -0.4, 0, 0.3, 0.3, 0.75, 8, true); p.set(C.metal, 0.33, 0.33, 0.32).pole(0, 0.3, 0, 0.115, 0.07, 8.75, 8); p.rod([0, 8.9, 0], [0, 9.35, -1.2], 0.045).rod([0, 9.35, -1.2], [0, 9.45, -2.35], 0.04);
  p.at(0, 9.38, -2.6, 0.17, 0.36, 0.13); p.set(C.lamp, 1).at(0, 9.33, -2.62, 0.13, 0.26, 0.05);
  p.id = 1; p.set(C.paint, 0.022, 0.03, 0.026).pole(0, -0.2, 0, 0.19, 0.15, 0.75, 8, true).pole(0, 0.55, 0, 0.075, 0.055, 3.6, 8); p.pole(0, 4.1, 0, 0.13, 0.2, 0.16, 8); p.set(C.lamp, 1).pole(0, 4.26, 0, 0.16, 0.24, 0.26, 8).pole(0, 4.52, 0, 0.24, 0.17, 0.3, 8, true); p.set(C.paint, 0.022, 0.03, 0.026).pole(0, 4.82, 0, 0.2, 0.02, 0.2, 8);
  p.id = 2; p.set(C.wood, 0.13, 0.095, 0.065).pole(0, -0.5, 0, 0.16, 0.11, 9.6, 7, true); p.set(C.metal, 0.32).rod([0, 7.3, 0], [0, 7.75, -1.1], 0.03).rod([0, 7.75, -1.1], [0, 7.78, -1.75], 0.03); p.at(0, 7.68, -1.95, 0.15, 0.3, 0.13); p.set(C.lamp, 1).at(0, 7.6, -1.97, 0.12, 0.2, 0.08);
  // a fluted black post with a cluster of globes, one higher in the middle
  p.id = 3; p.set(C.paint, 0.012).pole(0, -0.2, 0, 0.21, 0.17, 0.7, 8, true).pole(0, 0.5, 0, 0.12, 0.09, 0.35, 8).pole(0, 0.85, 0, 0.075, 0.055, 2.9, 8).pole(0, 3.7, 0, 0.1, 0.07, 0.25, 6); p.rod([-0.48, 3.72, 0], [0.48, 3.72, 0], 0.03, 4).rod([0, 3.72, -0.48], [0, 3.72, 0.48], 0.03, 4);
  for (const [x, y, z, R] of [[-0.48, 3.78, 0, 0.17], [0.48, 3.78, 0, 0.17], [0, 3.78, -0.48, 0.17], [0, 3.78, 0.48, 0.17], [0, 4.05, 0, 0.21]]) p.set(C.lamp, 1).pole(x, y, z, R * 0.45, R, R * 0.65, 7).pole(x, y + R * 0.65, z, R, R, R * 0.5, 7).pole(x, y + R * 1.15, z, R, R * 0.4, R * 0.75, 7, true);
  return p;
}
export function signalProp(): Prop {
  const p = new Prop(), head = (x: number, y: number) => { p.set(C.paint, 0.012, 0.012, 0.013).at(x, y, 0.02, 0.29, 0.02, 1.3); p.set(C.paint, 0.5, 0.3, 0.015).at(x, y + 0.08, 0.1, 0.18, 0.1, 1.14).at(x, y + 0.08, -0.08, 0.17, 0.08, 1.14); for (const [k, c] of [[0, C.green], [1, C.amber], [2, C.red]] as const) { p.set(c, 1).disc(x, y + 0.27 + k * 0.37, 0.205, 0.145, 10); p.set(C.paint, 0.5, 0.3, 0.015).at(x, y + 0.27 + k * 0.37 + 0.15, 0.27, 0.16, 0.08, 0.02); } };
  p.id = 0; p.set(C.concrete, 0.3).pole(0, -0.4, 0, 0.36, 0.36, 0.65, 8, true); p.set(C.paint, 0.022).pole(0, 0.2, 0, 0.15, 0.10, 6.5, 9, true); head(-0.42, 2.75); p.set(C.paint, 0.35, 0.33, 0.05).at(0.25, 1.1, 0, 0.09, 0.1, 0.24);
  p.set(C.paint, 0.022); const q = (fr: number, r: number): V[] => [[0, 6.25 - r + fr * 0.25, -r], [0, 6.25 - r + fr * 0.25, r], [0, 6.25 + r + fr * 0.25, r], [0, 6.25 + r + fr * 0.25, -r]];   // the arm: its far end carries id 1
  const a = q(0, 0.09), b = q(1, 0.05); for (let k = 0; k < 4; k++) { const j = (k + 1) % 4, n: V = k === 0 ? [0, -1, 0] : k === 1 ? [0, 0, 1] : k === 2 ? [0, 1, 0] : [0, 0, -1]; const s = p.p.length / 3; p.id = 0; const i0 = p.vert(a[k], n, 0, 0, 1, C.paint), i1 = p.vert(a[j], n, 0, 1, 1, C.paint); p.id = 1; p.vert(b[j], n, 1, 1, 1, C.paint); p.vert(b[k], n, 1, 0, 1, C.paint); p.i.push(i0, i1, s + 2, i0, s + 2, s + 3); }
  p.id = 0.95; head(0, 5.75); p.id = 0.55; head(0, 5.65); p.id = 2.75; head(0, 5.7); p.id = 2.4; head(0, 5.6); p.id = NAME_AT; p.set(C.name, 1).plate(0, 5.72, 0.06, 1, 0, 1.75, 0.42, [0, 1, 1, 0]); p.set(C.paint, 0.02, 0.12, 0.06).at(0, 5.72, 0.02, 0.88, 0.02, 0.42); return p;
}
export function smallProp(): Prop {
  const p = new Prop();
  p.id = 0; p.set(C.paint, 0.72, 0.32, 0.018).pole(0, 0, 0, 0.17, 0.15, 0.1, 8, true).pole(0, 0.1, 0, 0.11, 0.11, 0.5, 8); p.set(C.paint, 0.018, 0.09, 0.045).pole(0, 0.58, 0, 0.14, 0.03, 0.2, 8, true); p.set(C.paint, 0.72, 0.32, 0.018);   // the city's hydrants: yellow, the bonnet green (the user's photograph at Trolley Square)
  for (const [x, z] of [[-0.17, 0], [0.17, 0], [0, -0.18]]) p.at(x, 0.38, z, 0.055, 0.055, 0.11);
  p.id = 1; p.set(C.metal, 0.05, 0.065, 0.055).pole(0, 0, 0, 0.26, 0.3, 0.85, 10).pole(0, 0.85, 0, 0.32, 0.17, 0.16, 10, true);
  p.id = 2; for (const x of [-0.78, 0.78]) { p.set(C.paint, 0.02).at(x, 0, 0, 0.03, 0.26, 0.42); p.at(x, 0.42, 0.24, 0.03, 0.03, 0.42); } p.set(C.wood, 0.2, 0.12, 0.06); for (const z of [-0.2, -0.05, 0.1]) p.at(0, 0.42, z, 0.92, 0.06, 0.04); for (const y of [0.58, 0.74]) p.at(0, y, 0.26, 0.92, 0.02, 0.11);
  p.id = 3; p.set(C.metal, 0.35); for (const x of [-0.45, 0.45]) p.rod([x, 0, -0.35], [x, 0.85, -0.35], 0.028, 5).rod([x, 0.85, -0.35], [x, 0.85, 0.35], 0.028, 5).rod([x, 0.85, 0.35], [x, 0, 0.35], 0.028, 5);
  p.id = 4; p.set(C.metal, 0.33).pole(0, 0, 0, 0.032, 0.032, 2.75, 6, true); for (let k = 0; k < 8; k++) for (const [R, z, c] of [[0.38, -0.05, 0], [0.345, -0.056, 1]] as const) { const a = (k - 0.5) * 0.7854, b = (k + 0.5) * 0.7854; if (c) p.set(C.paint, 0.36, 0.014, 0.018); else p.set(C.paint, 0.55); p.tri([0, 2.35, z], [Math.cos(a) * R, 2.35 + Math.sin(a) * R, z], [Math.cos(b) * R, 2.35 + Math.sin(b) * R, z], [0, 0, -1], C.paint, [0, 0, 1, 0, 0, 1]); if (!c) p.tri([0, 2.35, z + 0.01], [Math.cos(a) * R, 2.35 + Math.sin(a) * R, z + 0.01], [Math.cos(b) * R, 2.35 + Math.sin(b) * R, z + 0.01], [0, 0, 1], C.paint, [0, 0, 1, 0, 0, 1]); }
  p.set(C.paint, 0.6); { const bar = (x: number, y: number, w: number, h: number) => p.quad([x - w, y - h, -0.06], [x + w, y - h, -0.06], [x + w, y + h, -0.06], [x - w, y + h, -0.06], [0, 0, -1], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]), W = 0.011; for (const y of [0.075, 0, -0.075]) bar(0.225, 2.35 + y, 0.045, W); bar(0.26, 2.39, W, 0.03); bar(0.19, 2.31, W, 0.03); bar(0.075, 2.425, 0.055, W); bar(0.075, 2.35, W, 0.085); for (const x of [-0.03, -0.115]) bar(x, 2.35, W, 0.085); for (const y of [0.075, -0.075]) bar(-0.072, 2.35 + y, 0.042, W); bar(-0.175, 2.35, W, 0.085); bar(-0.25, 2.392, W, 0.04); for (const y of [0.075, 0]) bar(-0.212, 2.35 + y, 0.042, W); }
  p.id = 5; p.set(C.paint, 0.025, 0.05, 0.16); for (const [x, z] of [[-0.24, -0.2], [0.24, -0.2], [-0.24, 0.2], [0.24, 0.2]]) p.at(x, 0, z, 0.03, 0.03, 0.2); p.at(0, 0.18, 0, 0.28, 0.25, 0.85); p.rod([-0.28, 1.0, 0], [0.28, 1.0, 0], 0.24, 8);
  p.id = 6; p.set(C.metal, 0.12); for (const x of [-1.9, 1.9]) for (const z of [-0.55, 0.65]) p.at(x, 0, z, 0.04, 0.04, 2.5); p.set(C.paint, 0.09, 0.095, 0.1).at(0, 2.5, -0.05, 2.15, 0.9, 0.1); p.set(C.lamp, 1).at(0, 2.46, -0.05, 1.5, 0.05, 0.03); p.set(C.glass, 0.1).at(0, 0.25, 0.65, 1.85, 0.012, 2.1).at(-1.9, 0.25, 0.05, 0.012, 0.5, 2.1);
  p.set(C.wood, 0.2, 0.13, 0.07).at(0, 0.46, 0.35, 1.3, 0.2, 0.06); p.set(C.metal, 0.12).at(0, 0, 0.35, 0.9, 0.05, 0.46); 
  p.id = 7; p.set(C.concrete, 0.28).pole(0, 0, 0, 0.5, 0.62, 0.62, 8); p.set(C.paint, 0.04, 0.03, 0.022).disc(0, 0, 0, 0.001, 3); p.set(C.leafy, 0.045, 0.07, 0.022).pole(0, 0.55, 0, 0.56, 0.62, 0.28, 8).pole(0, 0.83, 0, 0.62, 0.3, 0.34, 8, true); p.set(C.leafy, 0.26, 0.12, 0.02).pole(0.18, 0.9, -0.1, 0.24, 0.05, 0.42, 6); p.set(C.leafy, 0.22, 0.04, 0.03).pole(-0.22, 0.9, 0.12, 0.2, 0.05, 0.36, 6);
  p.id = 8; p.set(C.concrete, 0.28).at(0, -0.05, 0, 0.6, 0.42, 0.14); p.set(C.paint, 0.16, 0.185, 0.15).at(0, 0.09, 0, 0.52, 0.34, 1.35); p.set(C.paint, 0.09, 0.1, 0.085).at(0, 0.2, -0.345, 0.45, 0.01, 1.1);
  p.id = 9; p.set(C.metal, 0.33).pole(0, 0, 0, 0.035, 0.035, 2.9, 6, true); p.set(C.paint, 0.02, 0.09, 0.25).at(0.22, 2.2, 0, 0.2, 0.01, 0.6);
  p.id = 10; p.set(C.metal, 0.33).pole(0, 0, 0, 0.032, 0.032, 2.95, 6, true); p.set(C.name, 1).plate(0, 2.95, 0.012, 1, 0, 0.95, 0.23, [0, 1, 1, 0]).plate(0, 2.95, -0.012, -1, 0, 0.95, 0.23, [0, 1, 1, 0]); { const n0 = p.q.length; p.plate(0.012, 3.2, 0, 0, -1, 0.95, 0.23, [0, 1, 1, 0]).plate(-0.012, 3.2, 0, 0, 1, 0.95, 0.23, [0, 1, 1, 0]); for (let k = n0 + 2; k < p.q.length; k += 3) p.q[k] = 1; } return p;
}
