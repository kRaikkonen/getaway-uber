// Everything a car throws at the air and the road, in four draws:
//   puffs   smoke of tyres, engines on fire, exhausts and smoke screens, dust, spray, flames: one sorted set of lit flipbook sprites,
//           premultiplied so that fire adds light and smoke covers what is behind it
//   jets    nitro flames with their shock diamonds, and the flash of a misfire: stretched sprites along the pipe
//   bits    sparks (burning streaks), stones, clods of turf, drops: streaks along their flight
//   skids   rubber and ruts on the ground: a ring of quads that darkens what lies under it
// Simulated here in plain arrays, nothing allocated while driving. Light on smoke: `scene.userData.floating` (a node function of a world
// place: the renderer's own light on small floating things) when there, else a guess from the sun and the hour; plus this frame's
// headlights and strobes, worked out per puff.
import * as THREE from 'three/webgpu';
import {
  Fn, abs, attribute, cameraPosition, cameraProjectionMatrix, cameraViewMatrix, clamp, cos, dot, exp, float, floor, fract, length, max, min, mix, normalize, positionGeometry, select, sin, smoothstep, sqrt, texture, varying, vec2, vec3, vec4,
} from 'three/tsl';
import type { CarBody, CityQuery, Ground, PlayerVehicle, SmokeCloud, V3 } from '../core/types';
import { LITE, by } from '../core/quality';
import { Rng, clamp as cl, smooth } from '../core/math';
import { U, frameLights, glow, light, lightCount } from '../render/kit';
import { CarInfo, carIndex } from './carData';
import { once, squash } from '../render/upload';
import { Puddles, Sheets } from './splash';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4, T: any = texture, at: any = attribute;
const PUFFS = by(230, 620), BITS = by(160, 420), SKIDS = by(700, 2600), JETS = 12, CLOUD = by(16, 30);
/** Covered picture area at most, in screens (all puffs together). */
const AREA = by(2.4, 7);
// what a puff is: [growth start, growth end (x size), drag 1/s, rise m/s, wander, first frame, last frame]
const enum Kind { Tyre, Dust, Spray, Engine, Fire, Exhaust, Steam, Powder }
const KIND: Record<number, number[]> = { [Kind.Tyre]: [0.55, 3.6, 1.5, 0.42, 0.45, 7, 62], [Kind.Dust]: [0.6, 3.2, 1.7, 0.2, 0.4, 8, 60], [Kind.Spray]: [0.5, 2.3, 2.6, -0.9, 0.3, 10, 56], [Kind.Engine]: [0.5, 3.4, 1.0, 1.5, 0.55, 6, 60], [Kind.Fire]: [0.7, 1.2, 2.2, 2.6, 0.5, 5, 34], [Kind.Exhaust]: [0.45, 3.0, 2.2, 0.5, 0.35, 8, 60], [Kind.Steam]: [0.5, 3.2, 1.3, 1.2, 0.5, 8, 62], [Kind.Powder]: [0.5, 2.8, 1.5, -0.35, 0.45, 8, 60] };
//                 none asphalt gravel dirt grass pavement: dust colour (linear) and how much of it
const DUST = [[0.3, 0.3, 0.3, 0], [0.3, 0.3, 0.3, 0], [0.42, 0.37, 0.3, 1], [0.34, 0.26, 0.18, 0.9], [0.3, 0.26, 0.17, 0.42], [0.3, 0.3, 0.3, 0]];

export class Fx {
  readonly root = new THREE.Group();
  private rng = new Rng(77); private info: Record<string, CarInfo> | null = null; private t = 0; private g: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 as any }; private cam = new THREE.Vector3(); private camF = new THREE.Vector3();
  // puffs
  private n = 0; private P = new Float32Array(PUFFS * 16); private order = new Int32Array(PUFFS + 256); private key = new Float32Array(PUFFS + 256);
  private pA = new Float32Array((PUFFS + 256) * 4); private pB = new Float32Array((PUFFS + 256) * 4); private pC = new Float32Array((PUFFS + 256) * 4); private pD = new Float32Array((PUFFS + 256) * 4); private puffMesh!: THREE.Mesh; private puffAt: THREE.InstancedBufferAttribute[] = [];
  /** scratch: the clouds' puffs, made anew every frame from the clouds themselves */
  private V = new Float32Array(256 * 16);
  // bits
  private bn = 0; private bNext = 0; private B = new Float32Array(BITS * 14); private bA = new Float32Array(BITS * 4); private bB = new Float32Array(BITS * 4); private bC = new Float32Array(BITS * 4); private bitMesh!: THREE.Mesh; private bitAt: THREE.InstancedBufferAttribute[] = [];
  // jets
  private jA = new Float32Array(JETS * 4); private jB = new Float32Array(JETS * 4); private jetMesh!: THREE.Mesh; private jetAt: THREE.InstancedBufferAttribute[] = [];
  // skids
  private sNext = 0; private sUsed = 0; private sPos = new Float32Array(SKIDS * 12); private sCol = new Float32Array(SKIDS * 16); private skidMesh!: THREE.Mesh; private skidAt: THREE.BufferAttribute[] = []; private trail = new Map<number, Float32Array>(); private dirtyFrom = -1; private dirtyN = 0;
  private acc = new Map<number, Float32Array>(); private flash = 0; private lastThrottle = 0; private lastCuts = 0;
  private puddles: Puddles; private sheets: Sheets; private roadAt = new Map<number, { r: ReturnType<Puddles['road']>; t: number }>();
  /** The player's wheel throws water: how much (0..1), a front one, on the left (for lens, windscreen, sound). */
  onSplash: ((much: number, front: boolean, left: boolean, first: boolean) => void) | null = null;
  /** covered area of the last frame (screens) and counts, for the budget */
  stats = { puffs: 0, area: 0, bits: 0, skids: 0 };

  constructor(scene: THREE.Scene, private city: CityQuery) {
    this.root.name = 'fx'; scene.add(this.root); void carIndex().then((i) => (this.info = i)); this.buildPuffs(scene); this.buildJets(); this.buildBits(scene); this.buildSkids(); this.puddles = new Puddles(city); this.sheets = new Sheets(this.lightAt(scene)); this.root.add(this.sheets.mesh);
  }

  // ================================================================ drawing
  private quad(attrs: [string, Float32Array][], out: THREE.InstancedBufferAttribute[]) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    for (const [n, a] of attrs) { const b = new THREE.InstancedBufferAttribute(a, 4); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); out.push(b); } g.instanceCount = 0; return g;
  }
  private over(m: THREE.Material) { m.transparent = true; m.depthWrite = false; m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor; m.side = THREE.DoubleSide; }
  private lightAt(scene: THREE.Scene) {
    const node = (p: any): any => { const own = (scene.userData as any).floating; if (own) return own(p); const day: any = f(1).sub(U.night); return v3(0.34, 0.4, 0.5).mul(day).add((U.sunColor as any).mul(day).mul(0.16)).add(v3(0.035, 0.028, 0.022)); }; return node;
  }
  private book(name: string) {
    const t = new THREE.Texture(); t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
    // a small neutral picture until the real one is there
    const c = document.createElement('canvas'); c.width = c.height = 8; c.getContext('2d'); t.image = c as any; t.needsUpdate = true;
    void (async () => { const b = await (await fetch(`/fx/${name}.webp`)).blob(), S = by(1024, 2048); const im = await createImageBitmap(b, { resizeWidth: S, resizeHeight: S, resizeQuality: 'high', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); t.dispose(); t.image = im as any; squash(once(t), true); t.needsUpdate = true; })().catch((e) => console.warn('[fx]', name, e)); return t;
  }
  private buildPuffs(scene: THREE.Scene) {
    const g = this.quad([['a', this.pA], ['b', this.pB], ['c', this.pC], ['d', this.pD]], this.puffAt), m = new THREE.MeshBasicNodeMaterial(); this.over(m); m.fog = true; m.depthTest = true;
    const A: any = at('a', 'vec4'), B: any = at('b', 'vec4'), C: any = at('c', 'vec4'), D: any = at('d', 'vec4'), pos = this.book('TyreSmoke_Pos'), neg = this.book('TyreSmoke_Neg'), q: any = positionGeometry.xy, cr: any = cos(B.x), sr: any = sin(B.x);
    const X: any = v3(cr, sr, 0), Y: any = v3(sr.negate(), cr, 0), vc: any = (cameraViewMatrix as any).mul(v4(A.xyz, 1)).xyz, p: any = vc.add(X.mul(q.x.mul(A.w))).add(Y.mul(q.y.mul(A.w)));
    // the corner's height, for a soft foot on the ground (y rises along the view's up axis)
    const V: any = cameraViewMatrix, upV: any = v3(V.element(0).y, V.element(1).y, V.element(2).y), wy: any = A.y.add(dot(p.sub(vc), upV)); m.vertexNode = (cameraProjectionMatrix as any).mul(v4(p, 1));
    m.positionNode = A.xyz;   // the fog's idea of where it is
    const lit: any = varying(this.lightAt(scene)(A.xyz).add(D.xyz)), sunV: any = varying((V as any).mul(v4(U.sunDir, 0)).xyz), Xv: any = varying(X), Yv: any = varying(Y), uvq: any = varying(q.mul(0.5).add(0.5)), Bv: any = varying(B), Cv: any = varying(C), Dv: any = varying(v4(wy.sub(D.w), vc.z.negate(), A.w, 0));
    const tile = (i: any): any => { const c: any = i.mod(8), r: any = floor(i.div(8)); return v2(c.add(uvq.x.clamp(0.01, 0.99)).div(8), r.add(f(1).sub(uvq.y.clamp(0.01, 0.99))).div(8)); };
    m.fragmentNode = Fn(() => {
      const fr: any = Bv.y.clamp(0, 62.99), i0: any = floor(fr), a: any = T(pos, tile(i0)), b: any = T(pos, tile(i0.add(1))), P0: any = mix(a, b, fract(fr)).toVar(), N0: any = T(neg, tile(i0)).toVar();
      const alpha: any = P0.w.mul(Cv.w).mul(smoothstep(-0.02, Dv.z.mul(0.42), Dv.x)).mul(smoothstep(0.25, 1.4, Dv.y)).toVar(); alpha.lessThan(0.004).discard();
      // six directions of light, baked: through the puff towards the sun, and what comes from everywhere
      const L: any = sunV, lx: any = dot(L, Xv), ly: any = dot(L, Yv), lz: any = L.z, six: any = select(lx.greaterThan(0), P0.x, N0.x).mul(lx.mul(lx)).add(select(ly.greaterThan(0), P0.y, N0.y).mul(ly.mul(ly))).add(select(lz.greaterThan(0), P0.z, N0.z).mul(lz.mul(lz)));
      const day: any = f(1).sub(U.night), up: any = v3(Xv.y, Yv.y, 0), soft: any = P0.x.add(P0.y).add(P0.z).add(N0.x).add(N0.y).add(N0.z).div(6), top: any = select(up.y.greaterThan(0), P0.y, N0.y).mul(abs(up.y)).add(select(up.x.greaterThan(0), P0.x, N0.x).mul(abs(up.x)));
      const shade: any = soft.mul(0.75).add(top.mul(0.4)).add(six.mul(day).mul(0.75)).add(0.16);
      // fire: hot where the puff is thick, cooling to red and to nothing
      const heat: any = Bv.z, hot: any = P0.w.mul(heat).mul(soft.mul(0.7).add(0.5)), flame: any = v3(1, 0.27, 0.035).mul(hot).add(v3(1, 0.62, 0.16).mul(hot.mul(hot).mul(0.5))).mul(Cv.w).mul(3.4);
      return v4(Cv.xyz.mul(lit).mul(shade).mul(alpha).mul(f(1).sub(Bv.w)).add(flame.mul(Bv.w)), alpha.mul(f(1).sub(Bv.w.mul(0.86))));
    })() as any;
    this.puffMesh = this.add(g, m, 1500);
  }
  private buildJets() {
    const g = this.quad([['a', this.jA], ['b', this.jB]], this.jetAt), m = new THREE.MeshBasicNodeMaterial(); this.over(m); m.fog = false;
    const A: any = at('a', 'vec4'), B: any = at('b', 'vec4'), dir: any = B.xyz, len: any = length(dir), d: any = dir.div(len.max(1e-3)), q: any = positionGeometry.xy, view: any = normalize((cameraPosition as any).sub(A.xyz)), side: any = normalize(d.cross(view).add(v3(1e-4, 0, 0))), along: any = q.y.mul(0.5).add(0.5), W: any = max(f(0.085), len.mul(0.13));
    m.positionNode = A.xyz.add(d.mul(along.mul(len))).add(side.mul(q.x.mul(W))); const u: any = varying(v2(q.x, along)), k: any = varying(v4(A.w, B.w, len, 0));   // k: strength, kind (0 nitro, 1 misfire)
    m.fragmentNode = Fn(() => {
      const x: any = abs(u.x), y: any = u.y, tm: any = (U.time as any).mul(37), wob: any = sin(y.mul(21).sub(tm)).mul(0.05).add(sin(y.mul(47).sub(tm.mul(1.7))).mul(0.03)).mul(y);
      const w: any = mix(f(0.5), f(0.1), y.pow(0.75)), body: any = smoothstep(w.mul(1.5), w.mul(0.3), x.add(wob)).mul(smoothstep(1, 0.55, y)).mul(smoothstep(0, 0.03, y));
      // shock diamonds: a train of bright knots, thinner and dimmer downstream
      const c: any = fract(y.mul(5.2)), knot: any = smoothstep(0.32, 0.0, abs(c.sub(0.45)).add(x.mul(2.1).div(f(1).sub(y.mul(0.6))))).mul(exp(y.mul(-2.4))), core: any = smoothstep(0.2, 0, x).mul(exp(y.mul(-4)));
      const blue: any = v3(0.09, 0.25, 1).mul(body.mul(1.8)).add(v3(0.55, 0.75, 1).mul(knot.mul(7))).add(v3(0.8, 0.9, 1).mul(core.mul(5)));
      const puff: any = smoothstep(1, 0.1, length(v2(x, y.sub(0.35).mul(1.5)))), orange: any = v3(1, 0.45, 0.1).mul(puff.mul(puff).mul(8)).add(v3(1, 0.85, 0.5).mul(puff.pow(6).mul(14)));
      return v4(select(k.y.greaterThan(0.5), orange, blue).mul(k.x), 0);
    })() as any;
    this.jetMesh = this.add(g, m, 1501);
  }
  private buildBits(scene: THREE.Scene) {
    const g = this.quad([['a', this.bA], ['b', this.bB], ['c', this.bC]], this.bitAt), m = new THREE.MeshBasicNodeMaterial(); this.over(m); m.fog = false;
    const A: any = at('a', 'vec4'), B: any = at('b', 'vec4'), C: any = at('c', 'vec4'), dir: any = B.xyz, len: any = length(dir), d: any = dir.div(len.max(1e-3)), q: any = positionGeometry.xy, toEye: any = (cameraPosition as any).sub(A.xyz), dist: any = length(toEye), side: any = normalize(d.cross(toEye).add(v3(0, 1e-4, 0))), W: any = max(A.w, dist.mul(0.0011));
    m.positionNode = A.xyz.add(d.mul(q.y.mul(len.mul(0.5).add(A.w)))).add(side.mul(q.x.mul(W))); const u: any = varying(q), Cv: any = varying(C), Bv: any = varying(v2(B.w, A.w.div(W))), lit: any = varying(this.lightAt(scene)(A.xyz));
    m.fragmentNode = Fn(() => { const r: any = max(abs(u.x), abs(u.y)), e: any = f(1).sub(u.x.mul(u.x)).mul(f(1).sub(u.y.mul(u.y).mul(u.y).mul(u.y))).max(0), solid: any = smoothstep(1, 0.75, r).mul(Cv.w); return v4(mix(Cv.xyz.mul(lit).mul(solid), Cv.xyz.mul(e.mul(e)).mul(Cv.w).mul(Bv.y), Bv.x), solid.mul(f(1).sub(Bv.x))); })() as any;
    this.bitMesh = this.add(g, m, 1502);
  }
  private buildSkids() {
    const g = new THREE.BufferGeometry(), p = new THREE.BufferAttribute(this.sPos, 3), c = new THREE.BufferAttribute(this.sCol, 4), I = new Uint16Array(SKIDS * 6); for (const a of [p, c]) a.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < SKIDS; i++) { const v = i * 4; I.set([v, v + 1, v + 2, v + 1, v + 3, v + 2], i * 6); }
    g.setAttribute('position', p); g.setAttribute('sk', c); g.setIndex(new THREE.BufferAttribute(I, 1)); this.skidAt = [p, c]; const m = new THREE.MeshBasicNodeMaterial(); this.over(m); m.blendSrc = THREE.OneFactor; m.fog = false; m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -3;
    const s: any = varying(at('sk', 'vec4')), x: any = abs(s.y), ribs: any = sin(s.y.mul(17)).mul(0.22).add(0.78), edge: any = smoothstep(1, 0.72, x), a: any = s.x.mul(edge).mul(ribs).mul(sin(s.z.mul(7)).mul(0.08).add(0.92));
    // rubber eats light; ruts show the soil
    m.colorNode = v4(0, 0, 0, a.mul(mix(f(0.78), f(0.55), s.w))); m.opacityNode = a.mul(mix(f(0.78), f(0.55), s.w)); this.skidMesh = this.add(g, m, -2); void sqrt; void min;
  }
  private add(g: THREE.BufferGeometry, m: THREE.Material, order: number) { const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.castShadow = false; mesh.renderOrder = order; mesh.userData.fx = true; this.root.add(mesh); return mesh; }

  // ================================================================ births
  private puff(k: Kind, x: number, y: number, z: number, vx: number, vy: number, vz: number, size: number, life: number, alpha: number, r: number, g: number, b: number, floorY: number, heat = 0) {
    let i = this.n; if (i >= PUFFS) { i = this.rng.int(PUFFS); if (this.P[i * 16 + 6] / this.P[i * 16 + 7] < 0.35 && this.rng.next() < 0.7) return; } else this.n++; const o = i * 16, P = this.P;
    P[o] = x; P[o + 1] = y; P[o + 2] = z; P[o + 3] = vx; P[o + 4] = vy; P[o + 5] = vz; P[o + 6] = 0; P[o + 7] = life * this.rng.range(0.8, 1.2); P[o + 8] = size * this.rng.range(0.82, 1.22); P[o + 9] = alpha; P[o + 10] = r; P[o + 11] = g; P[o + 12] = b; P[o + 13] = k + (heat > 0 ? 0.5 : 0); P[o + 14] = this.rng.range(0, 6.28); P[o + 15] = floorY;
  }
  /** kind 0: spark, 1: stone / clod / drop. */
  private bit(kind: number, x: number, y: number, z: number, vx: number, vy: number, vz: number, size: number, life: number, r: number, g: number, b: number) {
    const i = this.bNext; this.bNext = (i + 1) % BITS; this.bn = Math.min(BITS, this.bn + 1); const o = i * 14, B = this.B; B[o] = x; B[o + 1] = y; B[o + 2] = z; B[o + 3] = vx; B[o + 4] = vy; B[o + 5] = vz; B[o + 6] = 0; B[o + 7] = life * this.rng.range(0.6, 1.3); B[o + 8] = size; B[o + 9] = kind; B[o + 10] = r; B[o + 11] = g; B[o + 12] = b; B[o + 13] = this.city.ground(x, z, y, this.g).y;
  }
  /** A shower of sparks where metal meets something; force: m/s of closing speed. */
  sparks(x: number, y: number, z: number, force: number): void {
    const R = this.rng, n = Math.min(by(26, 60), Math.round(3 + force * 1.7)), v = 2 + force * 0.34; for (let i = 0; i < n; i++) { const a = R.range(0, 6.28), u = R.range(-0.2, 1), h = Math.sqrt(1 - u * u) * R.range(0.4, 1), s = v * R.range(0.5, 1.8), k = R.range(0.7, 1.3); this.bit(0, x, y, z, Math.cos(a) * h * s, u * s * 0.8 + 1.2, Math.sin(a) * h * s, R.range(0.004, 0.009), 0.5, 12 * k, 5.2 * k, 1.5 * k); }
    if (force > 5) { glow(x, y, z, 5, 2.6, 1, 0.9); for (let i = 0; i < Math.min(6, force * 0.4); i++) this.puff(Kind.Dust, x, y, z, R.range(-1.5, 1.5), R.range(0.2, 1.4), R.range(-1.5, 1.5), 0.35, 1.2, 0.35, 0.32, 0.31, 0.3, y - 0.6); }
  }
  /** Marks of tyre number w of car id: a strip from where it was. dark 0..1, rut 0 rubber .. 1 soil. */
  private skid(id: number, w: number, x: number, y: number, z: number, nx: number, ny: number, nz: number, dark: number, rut: number, width: number, snow = 0) { if (snow > 0.05) { dark = Math.max(dark * 0.7, 0.42 * snow); rut = 1; }
    let t = this.trail.get(id); if (!t) this.trail.set(id, (t = new Float32Array(4 * 9))); const o = w * 9; if (dark < 0.06) { t[o + 8] = 0; return; } const live = t[o + 8] > 0, dx = x - t[o], dy = y - t[o + 1], dz = z - t[o + 2], d = Math.hypot(dx, dy, dz);
    if (live && d < 0.22) return; if (!live || d > 4) { t[o] = x; t[o + 1] = y; t[o + 2] = z; t[o + 8] = 1; t[o + 6] = 0; t[o + 7] = 0; return; }
    // across: ground normal x way
    let ax = (ny * dz - nz * dy) / d, ay = (nz * dx - nx * dz) / d, az = (nx * dy - ny * dx) / d; const l = width / (Math.hypot(ax, ay, az) || 1); ax *= l; ay *= l; az *= l; const lift = 0.013, i = this.sNext, p = i * 12, c = i * 16, S = this.sPos, C = this.sCol, first = t[o + 6] === 0; this.sNext = (i + 1) % SKIDS; this.sUsed = Math.min(SKIDS, this.sUsed + 1);
    const bx = first ? ax : t[o + 3], by_ = first ? ay : t[o + 4], bz = first ? az : t[o + 5], x0 = t[o] + nx * lift, y0 = t[o + 1] + ny * lift, z0 = t[o + 2] + nz * lift, x1 = x + nx * lift, y1 = y + ny * lift, z1 = z + nz * lift, d0 = t[o + 6], s0 = t[o + 7], s1 = s0 + d;
    S[p] = x0 - bx; S[p + 1] = y0 - by_; S[p + 2] = z0 - bz; S[p + 3] = x0 + bx; S[p + 4] = y0 + by_; S[p + 5] = z0 + bz; S[p + 6] = x1 - ax; S[p + 7] = y1 - ay; S[p + 8] = z1 - az; S[p + 9] = x1 + ax; S[p + 10] = y1 + ay; S[p + 11] = z1 + az;
    for (let k = 0; k < 4; k++) { C[c + 4 * k] = k < 2 ? d0 : dark; C[c + 4 * k + 1] = k & 1 ? 1 : -1; C[c + 4 * k + 2] = k < 2 ? s0 : s1; C[c + 4 * k + 3] = rut; }
    if (this.dirtyFrom < 0) this.dirtyFrom = i; this.dirtyN++; t[o] = x; t[o + 1] = y; t[o + 2] = z; t[o + 3] = ax; t[o + 4] = ay; t[o + 5] = az; t[o + 6] = dark; t[o + 7] = s1 % 1000;
  }

  // ================================================================ a frame
  update(dt: number, player: PlayerVehicle, cars: CarBody[], camera: THREE.Camera, smokes: SmokeCloud[]): void {
    const e = camera.matrixWorld.elements; this.cam.set(e[12], e[13], e[14]); this.camF.set(-e[8], -e[9], -e[10]); this.t += dt;
    if (dt > 0) { this.car(dt, player, true); for (const c of cars) { const d = Math.hypot(c.pos.x - this.cam.x, c.pos.z - this.cam.z); if (d < 110) this.car(dt, c, false); } this.stepPuffs(dt); this.stepBits(dt); this.sheets.update(dt); }
    this.jets(dt, player, cars); this.write(camera as THREE.PerspectiveCamera, smokes); this.flushSkids();
  }

  private accOf(id: number) { let a = this.acc.get(id); if (!a) this.acc.set(id, (a = new Float32Array(24))); return a; }
  /** How many to make this frame at a rate per second. */
  private due(a: Float32Array, i: number, rate: number, dt: number) { a[i] += rate * dt; const n = Math.min(4, Math.floor(a[i])); a[i] = Math.min(1, a[i] - n); return n; }

  private car(dt: number, c: CarBody & Partial<PlayerVehicle>, own: boolean) {
    const R = this.rng, a = this.accOf(c.id), info = this.info?.[c.role === 'suv' ? 'suv' : c.model], fx = Math.sin(c.heading), fz = -Math.cos(c.heading), rx = -fz, rz = fx, sp = Math.hypot(c.vel.x, c.vel.z), P = c as any, detail = own && P.wheelSlip, wet = U.wet.value as number, far = own ? 1 : 0.55, hz = info ? Math.abs(info.pivots[0][2]) : 1.33, hx = info ? Math.abs(info.pivots[0][0]) : 0.77, airborne = !!c.airborne, k = by(0.62, 1);
    const snow = U.snow.value as number, water = wet * (0.4 + 0.6 * (U.water.value as number)) * (1 - smooth(0.05, 0.3, snow)), white = smooth(0.12, 0.6, snow), ux = sp > 0.5 ? c.vel.x / sp : fx, uz = sp > 0.5 ? c.vel.z / sp : fz, eye = Math.hypot(c.pos.x - this.cam.x, c.pos.z - this.cam.z);
    let road: ReturnType<Puddles['road']> = null; if (water > 0.05 && sp > 3 && eye < 60) { let e = this.roadAt.get(c.id); if (!e) this.roadAt.set(c.id, (e = { r: null, t: 0 })); if ((e.t -= dt) <= 0) { e.t = own ? 0.1 : 0.3; e.r = this.puddles.road(c.pos.x, c.pos.z); } road = e.r; }
    // ---- each tyre: smoke, dust, spray, marks
    for (let w = 0; w < 4; w++) {
      const front = w < 2, s = w & 1 ? 1 : -1; let x: number, y: number, z: number, nx = 0, ny = 1, nz = 0, slip: number, surf: number;
      if (detail) { if (!P.down[w]) { this.skid(c.id, w, 0, 0, 0, 0, 1, 0, 0, 0, 0); continue; } const o = 3 * w; x = P.contact[o]; y = P.contact[o + 1]; z = P.contact[o + 2]; nx = P.normal[o]; ny = P.normal[o + 1]; nz = P.normal[o + 2]; slip = P.wheelSlip[w]; surf = P.surface[w]; }
      else { const l = front ? hz : -hz; x = c.pos.x + fx * l + rx * s * hx; z = c.pos.z + fz * l + rz * s * hx; const g = this.city.ground(x, z, c.pos.y + 1, this.g); y = g.y; nx = g.nx; ny = g.ny; nz = g.nz; surf = g.surface as number; slip = airborne ? 0 : c.slip * (front ? 0.45 : 1); }
      const loose = surf === 2 || surf === 3 || surf === 4, hard = !loose, dry = 1 - 0.9 * wet;
      this.skid(c.id, w, x, y, z, nx, ny, nz, loose ? smooth(3, 10, sp) * 0.28 + slip * 0.6 : smooth(0.22, 0.85, slip) * (0.9 - 0.55 * wet), loose ? 1 : 0, own ? 0.105 : 0.095, white * smooth(0.5, 3, sp));
      const bx = -c.vel.x * 0.32 + 0, bz = -c.vel.z * 0.32; void bx; void bz;
      if (hard && slip > 0.28 && dry > 0.15) {
        // burning rubber: starts small and dense at the tyre, hangs in the street for seconds
        const heavy = smooth(0.28, 0.9, slip); for (let n = this.due(a, w, (front ? 9 : 26) * heavy * dry * far * k * smooth(1.5, 7, Math.max(sp, detail ? Math.abs(P.throttle) * 9 : 0)), dt); n > 0; n--) this.puff(Kind.Tyre, x + R.range(-0.12, 0.12), y + 0.14, z + R.range(-0.12, 0.12), c.vel.x * 0.36 + R.range(-0.7, 0.7) - fx * 1.2, R.range(0.2, 0.9), c.vel.z * 0.36 + R.range(-0.7, 0.7) - fz * 1.2, 0.36 + 0.24 * heavy, 2.4 + 3.2 * heavy * by(0.7, 1), 0.16 + 0.27 * heavy, 0.74, 0.74, 0.76, y);
      }
      if (loose && white > 0.5) { /* the ground is under snow */ } else if (loose && sp > 3) {
        const d = DUST[surf], amount = d[3] * (0.35 * smooth(5, 26, sp) + smooth(0.15, 0.8, slip)) * dry; for (let n = this.due(a, w, 24 * amount * (front ? 0.4 : 1) * far * k, dt); n > 0; n--) this.puff(Kind.Dust, x, y + 0.12, z, c.vel.x * 0.28 + R.range(-0.8, 0.8), R.range(0.3, 1.3), c.vel.z * 0.28 + R.range(-0.8, 0.8), 0.42 + 0.02 * sp, 2.4, 0.3 + 0.3 * amount, d[0], d[1], d[2], y);
        if (!front || slip > 0.4) for (let n = this.due(a, 4 + (w & 1), (surf === 4 ? 16 : 26) * smooth(0.1, 0.7, slip + sp * 0.012) * far * k, dt); n > 0; n--) { const v = 1.5 + sp * 0.28; this.bit(1, x, y + 0.05, z, c.vel.x * 0.5 - fx * v * R.range(0.4, 1.3) + R.range(-1.2, 1.2), R.range(1, 2.4 + sp * 0.12), c.vel.z * 0.5 - fz * v * R.range(0.4, 1.3) + R.range(-1.2, 1.2), surf === 4 ? R.range(0.012, 0.035) : R.range(0.006, 0.02), 1.1, surf === 4 && R.next() < 0.5 ? 0.06 : d[0] * 0.5, surf === 4 ? 0.09 : d[1] * 0.45, surf === 4 ? 0.025 : d[2] * 0.4); }
      }
      if (white > 0.05 && !airborne) {
        // loose snow: powder that hangs behind the car, clods, and a low sheet off the tyre
        const m = white * Math.min(1, smooth(2, 30, sp) + slip * smooth(1, 6, Math.max(sp, detail ? Math.abs(P.throttle) * 5 : 0)) * 0.8); for (let n = this.due(a, 6 + (w & 1) + (front ? 2 : 0), (front ? 8 : 24) * m * far * k, dt); n > 0; n--) this.puff(Kind.Powder, x - fx * 0.25, y + 0.14, z - fz * 0.25, c.vel.x * 0.5 + rx * s * R.range(0, 1.2) + R.range(-0.6, 0.6), R.range(0.6, 1.5 + sp * 0.03), c.vel.z * 0.5 + rz * s * R.range(0, 1.2) + R.range(-0.6, 0.6), 0.34 + 0.011 * sp, 1.1 + 0.02 * sp, 0.14 + 0.2 * m, 0.88, 0.91, 0.96, y);
        if (eye < 45) for (let n = this.due(a, 12 + w, (front ? 9 : 15) * m * far * k, dt); n > 0; n--) this.sheets.add(x - ux * 0.05, y, z - uz * 0.05, -ux + rx * s * R.range(0.05, 0.4), -uz + rz * s * R.range(0.05, 0.4), c.vel.x * R.range(0.84, 0.96), c.vel.z * R.range(0.84, 0.96), (0.45 + 0.75 * Math.min(1, sp / 32)) * R.range(0.6, 1.2), (0.25 + 0.5 * m) * R.range(0.4, 0.9), R.range(0.32, 0.5), R.next() < 0.3 ? 2 : 1);
        if (own && !front && R.next() < m * 0.35) this.bit(1, x, y + 0.05, z, c.vel.x * 0.5 - fx * (1 + sp * 0.2) + R.range(-1, 1), R.range(0.8, 2.2 + sp * 0.06), c.vel.z * 0.5 - fz * (1 + sp * 0.2) + R.range(-1, 1), R.range(0.008, 0.022), 0.9, 0.8, 0.83, 0.88);
      }
      if (water > 0.05 && !airborne && sp > 4 && eye < 60) {
        // the sheet off the tyre; into a puddle it is thrown out to the side, high and wide
        const lie = hard ? this.puddles.at(x, z, road) : 0, was = a[16 + w]; a[16 + w] = lie; a[20 + w] -= dt; const hit = water * (hard ? 1 : 0.5) * smooth(3, 20, sp) * (1 + lie);
        for (let n = this.due(a, 12 + w, (front ? 10 : 18) * hit * far * k, dt); n > 0; n--) this.sheets.add(x - ux * 0.05, y, z - uz * 0.05, -ux + rx * s * R.range(0.05, 0.45), -uz + rz * s * R.range(0.05, 0.45), c.vel.x * R.range(0.84, 0.97), c.vel.z * R.range(0.84, 0.97), (0.55 + 1.15 * Math.min(1, sp / 32)) * R.range(0.6, 1.2), Math.min(1, 0.3 + hit) * R.range(0.35, 0.75), R.range(0.32, 0.5), 0);
        if (lie > 0.35 && (was <= 0.35 || a[20 + w] <= 0)) {
          const into = was <= 0.35, much = cl(0.25 + lie * 0.75, 0, 1) * smooth(3, 22, sp) * (into ? 1 : 0.5) * R.range(0.7, 1.1); a[20 + w] = R.range(0.14, 0.32);
          if (much > 0.08) {
            for (let i = 0; i < (into ? 3 : 1); i++) this.sheets.add(x + rx * s * 0.1, y, z + rz * s * 0.1, rx * s * 0.9 - ux * R.range(0.1, 0.6), rz * s * 0.9 - uz * R.range(0.1, 0.6), c.vel.x * R.range(0.5, 0.75) + rx * s * 2.2, c.vel.z * R.range(0.5, 0.75) + rz * s * 2.2, (0.9 + 1.7 * much) * R.range(0.7, 1.15), Math.min(1, 0.45 + much * 0.6), R.range(0.4, 0.62), 0, 1.35);
            for (let i = 0; i < Math.round(much * by(5, 12)); i++) this.bit(1, x, y + 0.08, z, c.vel.x * R.range(0.3, 0.8) + rx * s * R.range(0.5, 4.5), R.range(1.2, 2.5 + 2.5 * much), c.vel.z * R.range(0.3, 0.8) + rz * s * R.range(0.5, 4.5), R.range(0.004, 0.011), 0.8, 0.7, 0.75, 0.8);
            if (own) this.onSplash?.(much, front, s < 0, into);
          }
        }
      }
      if (water > 0.1 && hard && sp > 6) { const m = Math.min(1, water * 1.2) * smooth(6, 34, sp); for (let n = this.due(a, 6 + (w & 1) + (front ? 2 : 0), (front ? 9 : 24) * m * far * k, dt); n > 0; n--) this.puff(Kind.Spray, x - fx * 0.3, y + 0.16, z - fz * 0.3, c.vel.x * 0.5 + rx * s * R.range(0, 1.4) + R.range(-0.5, 0.5), R.range(0.8, 1.6 + sp * 0.03), c.vel.z * 0.5 + rz * s * R.range(0, 1.4) + R.range(-0.5, 0.5), 0.34 + 0.012 * sp, 0.75 + 0.012 * sp, 0.1 + 0.16 * m, 0.62, 0.66, 0.7, y); if (own && detail && !front && R.next() < m * 0.5) this.bit(1, x - fx * 0.3, y + 0.1, z - fz * 0.3, c.vel.x * 0.6 + R.range(-1, 1), R.range(1, 3), c.vel.z * 0.6 + R.range(-1, 1), R.range(0.003, 0.007), 0.5, 0.7, 0.75, 0.8); }
    }
    // ---- a bare rim, a scraping belly
    if (c.punctured && sp > 4 && !airborne) for (let n = this.due(a, 10, 60 * smooth(4, 20, sp) * k, dt); n > 0; n--) { const s = c.id & 1 ? 1 : -1, x = c.pos.x + fx * hz + rx * s * hx, z = c.pos.z + fz * hz + rz * s * hx, y = this.city.ground(x, z, c.pos.y + 1, this.g).y + 0.03, q = R.range(0.6, 1.2); this.bit(0, x, y, z, c.vel.x * R.range(0.2, 0.7) + R.range(-1.5, 1.5), R.range(0.6, 3.2), c.vel.z * R.range(0.2, 0.7) + R.range(-1.5, 1.5), 0.006, 0.55, 13 * q, 5.5 * q, 1.4 * q); if (R.next() < 0.12) glow(x, y + 0.05, z, 2.5, 1.2, 0.4, 0.5); }
    if (own && (P.landing ?? 0) > 0.55 && sp > 9 && !airborne) for (let i = 0; i < 3; i++) { const s = R.range(-0.7, 0.7); this.bit(0, c.pos.x - fx * 1.9 + rx * s, c.pos.y + 0.06, c.pos.z - fz * 1.9 + rz * s, c.vel.x * 0.5 + R.range(-1, 1), R.range(0.5, 2.4), c.vel.z * 0.5 + R.range(-1, 1), 0.006, 0.5, 12, 5, 1.4); }
    // ---- a sick engine: white below 60 % health, black with sparks and flames below 30 %
    const hurt = c.damage; if (hurt > 0.4) {
      const nose = info ? info.box[0][2] + 0.62 : -1.7, bad = smooth(0.66, 0.74, hurt), x = c.pos.x - fx * nose, z = c.pos.z - fz * nose, y = c.pos.y + 0.92, rate = (7 + 15 * smooth(0.4, 1, hurt)) * far * k;
      for (let n = this.due(a, 8, rate, dt); n > 0; n--) { const dark = bad > 0.5 || R.next() < bad; this.puff(dark ? Kind.Engine : Kind.Steam, x + rx * R.range(-0.4, 0.4), y, z + rz * R.range(-0.4, 0.4), c.vel.x * 0.55 + R.range(-0.4, 0.4), R.range(0.8, 1.9), c.vel.z * 0.55 + R.range(-0.4, 0.4), 0.3 + 0.2 * hurt, dark ? 2.8 : 1.9, dark ? 0.62 : 0.3, dark ? 0.028 : 0.75, dark ? 0.026 : 0.75, dark ? 0.025 : 0.77, y - 2); }
      if (hurt > 0.7) { const fire = smooth(0.7, 0.97, hurt); for (let n = this.due(a, 9, (8 + 26 * fire) * k, dt); n > 0; n--) this.puff(Kind.Fire, x + rx * R.range(-0.5, 0.5) * fire, y - 0.06, z + rz * R.range(-0.5, 0.5) * fire, c.vel.x * 0.8, R.range(0.8, 2.2), c.vel.z * 0.8, 0.13 + 0.13 * fire, 0.42, 0.7, 1, 1, 1, y - 2, 1); if (R.next() < dt * 14 * fire) this.bit(0, x, y, z, c.vel.x * 0.7 + R.range(-1.5, 1.5), R.range(1.5, 4), c.vel.z * 0.7 + R.range(-1.5, 1.5), 0.005, 0.9, 11, 4, 1); if (fire > 0.25) { const q = fire * (0.8 + 0.3 * Math.sin(this.t * 31 + c.id)); light(x, y + 0.5, z, 1.5 * q, 0.62 * q, 0.16 * q, 13); glow(x, y + 0.2, z, 1.6 * q, 0.6 * q, 0.12 * q, 1.3); } }
    }
    // ---- exhaust: idling breath, a cough of dark on a stamped throttle
    if (own && info) { const kick = c.throttle > 0.8 && this.lastThrottle < 0.4 ? 1 : 0; this.lastThrottle += (c.throttle - this.lastThrottle) * Math.min(1, dt * 9); if (sp < 14 || kick) for (let n = this.due(a, 11, (sp < 4 ? 5 : 3) * k + kick * 60, dt); n > 0; n--) for (const t of info.tips) { if (R.next() < 0.4) continue; this.puff(Kind.Exhaust, c.pos.x + rx * t[0] - fx * t[2], c.pos.y + t[1], c.pos.z + rz * t[0] - fz * t[2], c.vel.x - fx * 1.6 + R.range(-0.15, 0.15), 0.15, c.vel.z - fz * 1.6 + R.range(-0.15, 0.15), 0.11, 1.3, kick ? 0.3 : 0.12 + 0.12 * wet, 0.5, 0.5, 0.52, c.pos.y - 1); } }
  }

  private stepPuffs(dt: number) {
    const P = this.P, t = this.t; for (let i = 0; i < this.n; i++) {
      const o = i * 16; P[o + 6] += dt; if (P[o + 6] >= P[o + 7]) { this.n--; if (i !== this.n) P.copyWithin(o, this.n * 16, this.n * 16 + 16); i--; continue; }
      const K = KIND[Math.floor(P[o + 13])], d = Math.exp(-K[2] * dt), w = K[4], x = P[o] * 0.4, y = P[o + 1] * 0.5, z = P[o + 2] * 0.4; P[o + 3] *= d; P[o + 4] *= d; P[o + 5] *= d;
      P[o] += (P[o + 3] + 0.7 + w * Math.sin(y * 3.1 + z * 2.3 + t * 1.5)) * dt; P[o + 1] += (P[o + 4] + K[3] + w * 0.6 * Math.sin(x * 2.9 - z * 2.1 + t * 1.2)) * dt; P[o + 2] += (P[o + 5] + 0.25 + w * Math.sin(x * 2.7 + y * 2.2 - t * 1.3)) * dt; const low = P[o + 15] + P[o + 8] * 0.3; if (P[o + 1] < low) P[o + 1] = low;
    }
  }
  private stepBits(dt: number) {
    const B = this.B; for (let i = 0; i < this.bn; i++) { const o = i * 14; if (B[o + 6] >= B[o + 7]) continue; B[o + 6] += dt; const spark = B[o + 9] < 0.5, d = Math.exp(-(spark ? 1.1 : 0.5) * dt); B[o + 3] *= d; B[o + 5] *= d; B[o + 4] -= 9.8 * dt; B[o] += B[o + 3] * dt; B[o + 1] += B[o + 4] * dt; B[o + 2] += B[o + 5] * dt; if (B[o + 1] < B[o + 13] + 0.01 && B[o + 4] < 0) { B[o + 1] = B[o + 13] + 0.01; B[o + 4] *= -0.35; B[o + 3] *= 0.6; B[o + 5] *= 0.6; } }
  }

  private jets(dt: number, player: PlayerVehicle, cars: CarBody[]) {
    let n = 0; const A = this.jA, B = this.jB, put = (c: CarBody, on: number, kind: number) => {
      const info = this.info?.[c.role === 'suv' ? 'suv' : c.model]; if (!info || on < 0.02) return; const fx = Math.sin(c.heading), fz = -Math.cos(c.heading), rx = -fz, rz = fx, sy = Math.sin(c.pitch); let mx = 0, my = 0, mz = 0, m = 0;
      for (const t of info.tips) { if (n >= JETS) break; const x = c.pos.x + rx * t[0] - fx * t[2], y = c.pos.y + t[1] - sy * t[2], z = c.pos.z + rz * t[0] - fz * t[2], L = kind ? 0.5 + 0.35 * on : (0.55 + 0.4 * on) * (0.86 + 0.14 * Math.sin(this.t * 71 + t[0] * 9)), o = n * 4; A[o] = x; A[o + 1] = y; A[o + 2] = z; A[o + 3] = on; B[o] = -fx * L; B[o + 1] = (-sy - 0.05) * L; B[o + 2] = -fz * L; B[o + 3] = kind; n++; mx += x; my += y; mz += z; m++; }
      if (m) { const q = on * (kind ? 1.6 : 1); mx /= m; my /= m; mz /= m; if (kind) { glow(mx, my, mz, 5 * q, 2.4 * q, 0.7 * q, 1.4); light(mx, my + 0.3, mz, 2.2 * q, 1 * q, 0.3 * q, 11); } else { light(mx - fx * 0.7, my + 0.25, mz - fz * 0.7, 0.18 * q, 0.42 * q, 1.35 * q, 10); } }
    };
    // a misfire: the engine drops dead for a moment at open throttle and what it did not burn goes off in the pipe
const cuts = ((player as any).cuts ?? 0) as number; if (cuts > this.lastCuts) this.backfire(player); this.lastCuts = cuts; this.flash = Math.max(0, this.flash - dt * 9);
    put(player, this.ease(player.id, player.nitro ? 1 : 0, dt), 0); if (this.flash > 0) put(player, this.flash, 1); for (const c of cars) if (c.nitro || this.nit.has(c.id)) put(c, this.ease(c.id, c.nitro ? 1 : 0, dt), 0);
    const g = this.jetMesh.geometry as THREE.InstancedBufferGeometry; g.instanceCount = n; this.jetMesh.visible = n > 0; if (n) for (const b of this.jetAt) b.needsUpdate = true;
  }
  private nit = new Map<number, number>();
  private ease(id: number, want: number, dt: number) { const v = (this.nit.get(id) ?? 0) + (want - (this.nit.get(id) ?? 0)) * Math.min(1, dt * (want ? 16 : 7)); this.nit.set(id, v); return v; }
  /** A backfire: flash and a bang of smoke. */
  backfire(player: PlayerVehicle) { this.flash = 1.2; const info = this.info?.[player.model]; if (!info) return; const fx = Math.sin(player.heading), fz = -Math.cos(player.heading), R = this.rng; for (const t of info.tips) for (let i = 0; i < 3; i++) this.puff(Kind.Engine, player.pos.x - fz * t[0] - fx * t[2], player.pos.y + t[1], player.pos.z + fx * t[0] - fz * t[2], player.vel.x - fx * R.range(2, 5), 0.3, player.vel.z - fz * R.range(2, 5), 0.16, 1.1, 0.5, 0.05, 0.05, 0.05, player.pos.y - 1); }

  // ---------------------------------------------------------------- puffs to the graphics card, far to near
  private write(camera: THREE.PerspectiveCamera, smokes: SmokeCloud[]) {
    const P = this.P, V = this.V, ord = this.order, key = this.key, c = this.cam, F = this.camF; let m = this.n, vn = 0;
    // smoke screens: big slow puffs whose places are fixed by the cloud, so that they need no keeping
    for (const s of smokes) {
      const life = cl(s.age / Math.max(s.life, 0.1), 0, 1), show = smooth(0, 0.05, life) * (1 - smooth(0.7, 1, life)); if (show < 0.01) continue; for (let i = 0; i < CLOUD && vn < 250; i++) { const h1 = (i * 0.618 + s.x * 0.13) % 1, h2 = Math.abs(i * 0.7549 + s.z * 0.17) % 1, a = Math.abs(h1) * 6.283 + s.age * 0.05 * (i % 2 ? 1 : -1), r = s.r * Math.sqrt(h2) * 0.8, o = vn * 16; V[o] = s.x + Math.cos(a) * r; V[o + 1] = s.y + 0.5 + s.r * (0.12 + 0.3 * Math.abs((i * 0.37) % 1)) + s.age * 0.1; V[o + 2] = s.z + Math.sin(a) * r; V[o + 6] = 0.18 + 0.5 * ((life * 1.2 + i * 0.13) % 1); V[o + 7] = 1; V[o + 8] = s.r * (0.5 + 0.2 * ((i * 0.29) % 1)); V[o + 9] = 0.85 * show; V[o + 10] = V[o + 11] = 0.7; V[o + 12] = 0.72; V[o + 13] = Kind.Tyre; V[o + 14] = i * 2.4 + s.age * 0.06 * (i % 2 ? 1 : -1); V[o + 15] = s.y; vn++; }
    }
    m += vn; const proj = camera.projectionMatrix.elements, ky = proj[5] / 2, kx = proj[0] / 2; for (let i = 0; i < m; i++) { const A = i < this.n ? P : V, o = (i < this.n ? i : i - this.n) * 16; ord[i] = i; key[i] = (A[o] - c.x) * F.x + (A[o + 1] - c.y) * F.y + (A[o + 2] - c.z) * F.z; }
    // insertion sort is enough: hundreds, and mostly sorted groups
    for (let i = 1; i < m; i++) { const q = ord[i], k = key[q]; let j = i - 1; while (j >= 0 && key[ord[j]] < k) { ord[j + 1] = ord[j]; j--; } ord[j + 1] = q; }
    let k = 0, area = 0; const nl = lightCount(), a = this.pA, b = this.pB, col = this.pC, d = this.pD;
    for (let s = 0; s < m; s++) {                                      // far to near: what no longer fits is the haze right in front of the lens
      const i = ord[s], z = key[i]; if (z < 0.2) { ord[s] = -1; continue; } const cloud = i >= this.n, A = cloud ? V : P, o = (cloud ? i - this.n : i) * 16, K = KIND[Math.floor(A[o + 13])], u = A[o + 6] / A[o + 7], size = cloud ? A[o + 8] * 1.5 : A[o + 8] * (K[0] + (K[1] - K[0]) * Math.sqrt(u)), h = (size / z) * 1.25, ar = Math.min(1, h * kx * 2) * Math.min(1, h * ky * 2); area += ar; if (area > AREA) { area -= ar; ord[s] = -1; }
    }
    for (let s = 0; s < m; s++) {
      const i = ord[s]; if (i < 0) continue; const cloud = i >= this.n, A = cloud ? V : P, o = (cloud ? i - this.n : i) * 16, kind = Math.floor(A[o + 13]), K = KIND[kind], u = A[o + 6] / A[o + 7], size = Math.min(cloud ? A[o + 8] * 1.5 : A[o + 8] * (K[0] + (K[1] - K[0]) * Math.sqrt(u)), key[i] * 1.1 + 0.5), fire = kind === Kind.Fire ? 1 : 0, q = k * 4, x = A[o], y = A[o + 1], z = A[o + 2];
      a[q] = x; a[q + 1] = y; a[q + 2] = z; a[q + 3] = size; b[q] = A[o + 14] + (cloud ? 0 : u * 0.6 * ((i & 1) * 2 - 1)); b[q + 1] = K[5] + (K[6] - K[5]) * u; b[q + 2] = fire ? 1.3 * (1 - u) : 0; b[q + 3] = fire; const fade = cloud ? 1 : Math.min(1, u * 14) * (1 - u) * (1 - 0.35 * u); col[q] = A[o + 10]; col[q + 1] = A[o + 11]; col[q + 2] = A[o + 12]; col[q + 3] = A[o + 9] * fade;
      // this frame's headlights and strobes on it
      let r = 0, g = 0, bl = 0; if (!fire) for (let l = 0; l < nl; l++) { const L = frameLights[l], dx = x - L.x, dy = y - L.y, dz = z - L.z, D = dx * dx + dy * dy + dz * dz; if (D > L.reach * L.reach) continue; let e = (1 - Math.sqrt(D) / L.reach) ** 2; if (L.cone) { const t = (dx * L.dirX! + dz * L.dirZ!) / Math.sqrt(D + 0.01); e *= smooth(L.cone, 1, t) * 0.8; } else e *= 0.42; r += L.r * e; g += L.g * e; bl += L.b * e; }
      d[q] = r; d[q + 1] = g; d[q + 2] = bl; d[q + 3] = A[o + 15]; k++;
    }
    const G = this.puffMesh.geometry as THREE.InstancedBufferGeometry; G.instanceCount = k; this.puffMesh.visible = k > 0; if (k) for (const x of this.puffAt) { x.clearUpdateRanges(); x.addUpdateRange(0, k * 4); x.needsUpdate = true; } this.stats.puffs = k; this.stats.area = area;
    // bits
    let n = 0; const B = this.B; for (let i = 0; i < this.bn; i++) { const o = i * 14, u = B[o + 6] / B[o + 7]; if (!(u < 1)) continue; const q = n * 4, spark = B[o + 9] < 0.5, s = spark ? 0.028 : 0.012; this.bA[q] = B[o]; this.bA[q + 1] = B[o + 1]; this.bA[q + 2] = B[o + 2]; this.bA[q + 3] = B[o + 8]; this.bB[q] = B[o + 3] * s; this.bB[q + 1] = B[o + 4] * s; this.bB[q + 2] = B[o + 5] * s; this.bB[q + 3] = spark ? 1 : 0; const f2 = spark ? (1 - u) * (1 - u) : 1; this.bC[q] = B[o + 10] * f2; this.bC[q + 1] = B[o + 11] * f2 * (spark ? 1 - 0.5 * u : 1); this.bC[q + 2] = B[o + 12] * f2 * (spark ? 1 - 0.8 * u : 1); this.bC[q + 3] = Math.min(1, (1 - u) * 5); n++; }
    const H = this.bitMesh.geometry as THREE.InstancedBufferGeometry; H.instanceCount = n; this.bitMesh.visible = n > 0; if (n) for (const x of this.bitAt) { x.clearUpdateRanges(); x.addUpdateRange(0, n * 4); x.needsUpdate = true; } this.stats.bits = n;
  }
  private flushSkids() {
    this.skidMesh.visible = this.sUsed > 0; this.skidMesh.geometry.setDrawRange(0, this.sUsed * 6); this.stats.skids = this.sUsed; if (this.dirtyFrom < 0) return; const wrap = this.dirtyFrom + this.dirtyN > SKIDS;
    for (const [a, w] of [[this.skidAt[0], 12], [this.skidAt[1], 16]] as [THREE.BufferAttribute, number][]) { a.clearUpdateRanges(); if (!wrap) a.addUpdateRange(this.dirtyFrom * w, this.dirtyN * w); a.needsUpdate = true; } this.dirtyFrom = -1; this.dirtyN = 0;
  }
  /** A new run: a clean street. */
  clear() { this.n = 0; this.bn = 0; this.B.fill(0); this.sUsed = this.sNext = 0; this.trail.clear(); this.acc.clear(); this.roadAt.clear(); this.sheets.clear(); this.nit.clear(); this.sPos.fill(0); this.sCol.fill(0); for (const a of this.skidAt) { a.clearUpdateRanges(); a.needsUpdate = true; } }
}
void LITE; void clamp;
export type { V3 };
