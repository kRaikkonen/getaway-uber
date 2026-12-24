// The city's trees in their October colours: geometry near, cards further out, swaying a little (tools/city/trees.py).
import * as THREE from 'three/webgpu';
import { Discard, Fn, If, abs, attribute, cameraPosition, cos, dFdx, dFdy, dot, float, floor, fract, length, max, min, mix, normalize, positionWorld, screenCoordinate, select, sin, smoothstep, step, texture, uniform, transformNormalToView, varying, vec2, vec3 } from 'three/tsl';
import { LITE, by } from '../core/quality';
import { U } from '../render/kit';
import type { CityData } from './cityQuery';
import type { Sight } from './chunks';
import { flat, hash2, noise2 } from './tsl';

const f: any = float, v2: any = vec2, v3: any = vec3, tx: any = texture, sel: any = select;
export interface TreeJson { name: string; h: number; w: number; lods: { at: number; n: number; i: number }[] }
const FAR = by(900, 1800, 2600), CAP = [by(80, 230, 340), by(340, 660, 1100), by(5200, 12000, 15000)];
/** Between these distances a tree goes over from the fine model to the plain one, and from that to its picture: first the new one grows in, leaf by leaf, then the old one goes. */
const N0 = by(18, 44, 64), N1 = by(27, 60, 85), M0 = by(62, 118, 185), M1 = by(84, 152, 232);
/** What is drawn is chosen anew every 7 m only (Sight): so much earlier a tree is there already, still without size. */
const EARLY = 8;
/** 0 to 1 while u goes from 0 to 1, every leaf (w: its own number, 0..1) at its own time. */
const turnOf = (u: any, w: any): any => smoothstep(0, 1, u.clamp(0, 1).mul(1.4).sub(w).div(0.4).clamp(0, 1));

/** What a leaf's colour is this week: green, olive, gold, orange, rust; by tree and, a little, by twig. */
const autumn = (t: any): any => { const a: any = v3(0.05, 0.068, 0.027), b: any = v3(0.086, 0.088, 0.034), c: any = v3(0.205, 0.142, 0.042), d: any = v3(0.18, 0.086, 0.032), e: any = v3(0.112, 0.043, 0.028); return mix(mix(mix(mix(a, b, smoothstep(0.2, 0.5, t)), c, smoothstep(0.52, 0.74, t)), d, smoothstep(0.78, 0.9, t)), e, smoothstep(0.9, 1, t)); };
const spruce: any = v3(0.026, 0.046, 0.026);
const wind = (base: any, h: any, sway: any, ph: any): any => { const t: any = U.time, g: any = sin(t.mul(0.5).add(base.x.mul(0.013)).add(base.z.mul(0.011))).mul(0.5).add(0.6), s: any = sin(t.mul(1.5).add(ph)).mul(0.6).add(0.5); return v3(1, 0, 0.35).mul(g.mul(s).mul(h.mul(h)).mul(0.0011)).add(v3(sin(t.mul(3.3).add(ph.mul(5)).add(h.mul(2))), cos(t.mul(2.7).add(ph.mul(3)).add(h.mul(3))).mul(0.6), cos(t.mul(3.9).add(h.mul(2.3)))).mul(sway.mul(sway).mul(0.035).mul(g))); };

export class Trees {
  /** Where the camera is in this frame (in the shadow pass cameraPosition is the sun's). */
  readonly eye = uniform(new THREE.Vector3());
  readonly root = new THREE.Group(); private g: THREE.InstancedBufferGeometry[] = []; private a: THREE.InstancedBufferAttribute[] = []; private b: THREE.InstancedBufferAttribute[] = []; private n = new Int32Array(7); private r: { start: number; count: number }[] = []; private T: Float32Array; private meshes: THREE.Mesh[] = [];
  private json: TreeJson[]; private cardsMap: THREE.Texture;
  constructor(json: TreeJson[], bin: ArrayBuffer, leaf: THREE.Texture, cards: THREE.Texture, at: ArrayBuffer, more: number[][], city: CityData, xs = 14) {
    // measured trees (tools/city/furnish.py): x y z, height, crown radius, colour (0 green .. 1 rust), turn, shape (0 round 1 tall 2 needles)
    const q = new Uint16Array(at), m = q.length / 8, n = m + more.length, T = (this.T = new Float32Array(n * 8)), v = new Uint16Array(8);
    const put = (i: number, x: number, y: number, z: number, h: number, r: number, hue: number, turn: number, s: number) => { const j = json[s], sy = h / j.h, sx = Math.min(Math.max(r / (j.w * 0.86), sy * 0.3), sy * 1.7); T[i * 8] = x; T[i * 8 + 1] = y; T[i * 8 + 2] = z; T[i * 8 + 3] = sy; T[i * 8 + 4] = turn; T[i * 8 + 5] = s; T[i * 8 + 6] = hue; T[i * 8 + 7] = sx; };
    for (let i = 0; i < m; i++) { for (let k = 0; k < 8; k++) v[k] += q[k * m + i]; const x = v[0] / xs - 2200, z = v[2] / 28 - 1000; put(i, x, v[1] * 0.01 + city.shift(x, z), z, v[3] * 0.01, v[4] * 0.001, v[5] * 0.001, v[6] * 0.001, v[7]); }
    more.forEach((r, i) => put(m + i, r[0], r[1], r[2], r[4], r[5], r[6], r[7], r[3]));
    this.json = json; this.cardsMap = cards; const near = this.meshMaterial(leaf);
    for (let s = 0; s < 3; s++) for (let l = 0; l < 2; l++) {
      const j = json[s].lods[l], g = new THREE.InstancedBufferGeometry(); let o = j.at; const cut = (C: any, k: number) => { const q = new C(bin, o, k); o += q.byteLength; return q; };
      g.setAttribute('position', new THREE.BufferAttribute(cut(Float32Array, j.n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(cut(Int8Array, j.n * 4), 4, true)); g.setAttribute('tuv', new THREE.BufferAttribute(cut(Float32Array, j.n * 2), 2)); g.setAttribute('tex', new THREE.BufferAttribute(cut(Uint8Array, j.n * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(cut(Uint16Array, j.i), 1));
      // the middle of every leaf (four corners each), and which model this is
      { const P = g.getAttribute('position').array, X = g.getAttribute('tex').array, M = new Float32Array(j.n * 4); for (let i = 0; i < j.n; i++) M[i * 4 + 3] = l; for (let i = 0; i < j.n; ) { if (X[i * 4 + 2] < 128) { i++; continue; } for (let k = 0; k < 3; k++) { const c = (P[i * 3 + k] + P[i * 3 + 3 + k] + P[i * 3 + 6 + k] + P[i * 3 + 9 + k]) / 4; for (let v = 0; v < 4; v++) M[(i + v) * 4 + k] = c; } i += 4; } g.setAttribute('mid', new THREE.BufferAttribute(M, 4)); }
      this.add(g, near, CAP[l], true, `trees ${json[s].name} ${l}`);
    }
    const c = new THREE.InstancedBufferGeometry(); c.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); c.setIndex([0, 1, 2, 0, 2, 3]); this.add(c, this.cardMaterial(cards, json), CAP[2], false, 'tree cards');
  }
  private whole: Float32Array | null = null;
  /** People's changes (city/edits.ts): rows as the constructor's 'more', and where trees are gone. keep: they may change again (the editor). */
  edit(more: number[][], gone: [number, number][], keep = false) {
    if (!more.length && !gone.length && !this.whole) return; const W = this.whole ?? this.T, T = new Float32Array(W.length + more.length * 8); T.set(W); if (keep) this.whole = W;
    if (gone.length) for (let i = 0; i < W.length; i += 8) if (gone.some((q) => Math.abs(q[0] - W[i]) < 0.06 && Math.abs(q[1] - W[i + 2]) < 0.06)) T[i] = 1e7;
    more.forEach((r, k) => { const i = W.length + k * 8, j = this.json[r[3]], sy = r[4] / j.h; T.set([r[0], r[1], r[2], sy, r[7], r[3], r[6], Math.min(Math.max(r[5] / (j.w * 0.86), sy * 0.3), sy * 1.7)], i); }); this.T = T;
  }
  /** Every tree of the bake, for the editor: x, z, shape, height, crown radius, colour, turn. */
  list(): number[][] { const T = this.whole ?? this.T, o: number[][] = []; for (let i = 0; i < T.length; i += 8) { const j = this.json[T[i + 5]]; o.push([T[i], T[i + 2], T[i + 5], T[i + 3] * j.h, T[i + 7] * j.w * 0.86, T[i + 6], T[i + 4]]); } return o; }
  private add(g: THREE.InstancedBufferGeometry, m: THREE.Material, cap: number, shadow: boolean, name: string) {
    const at = () => { const q = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); q.setUsage(THREE.DynamicDrawUsage); return q; }, a = at(), b = at(); g.setAttribute('iA', a); g.setAttribute('iB', b); g.instanceCount = 0; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
    const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.castShadow = shadow; q.receiveShadow = true; q.name = name; this.root.add(q); this.g.push(g); this.a.push(a); this.b.push(b); this.r.push({ start: 0, count: 0 }); this.meshes.push(q);
  }
  update(s: Sight) {
    const T = this.T, n = this.n; n.fill(0); const sq = (v: number) => v * v, n1 = sq(N1 + EARLY), m0 = sq(N0 - EARLY), m1 = sq(M1 + EARLY), c0 = sq(M0 - EARLY), f2 = FAR * FAR, SH = by(46 * 46, 78 * 78);
    for (let i = 0; i < T.length; i += 8) {
      const x = T[i], z = T[i + 2], dx = x - s.x, dz = z - s.z, d = dx * dx + dz * dz; if (d > f2) continue; const y = T[i + 1], k = T[i + 3]; if (d > SH && !s.sees(x, y, z, x, y + 12 * k, z, 6)) continue;
      for (let w = 0; w < 3; w++) { if (w === 0 ? d > n1 : w === 1 ? d < m0 || d > m1 : d < c0) continue; const b = w === 2 ? 6 : T[i + 5] * 2 + w; if (n[b] >= CAP[w]) continue;
      const o = n[b]++ * 4, A = this.a[b].array as Float32Array, B = this.b[b].array as Float32Array; A[o] = x; A[o + 1] = y; A[o + 2] = z; A[o + 3] = k; B[o] = T[i + 4]; B[o + 1] = T[i + 5]; B[o + 2] = T[i + 6]; B[o + 3] = T[i + 7]; }
    }
    for (let b = 0; b < 7; b++) { this.g[b].instanceCount = n[b]; this.meshes[b].visible = n[b] > 0; const r = this.r[b]; r.count = Math.max(4, n[b] * 4); for (const q of [this.a[b], this.b[b]]) { q.updateRanges.length = 0; q.updateRanges.push(r); q.needsUpdate = true; } }
  }

  /** For the cars' mirror: the pictures of the trees round a place. */
  reflected() {
    const c = this.g[6], g = new THREE.InstancedBufferGeometry(), N = 700; g.setAttribute('position', c.getAttribute('position')); g.setIndex(c.index); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
    const at = () => { const q = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); q.setUsage(THREE.DynamicDrawUsage); return q; }, a = at(), b = at(); g.setAttribute('iA', a); g.setAttribute('iB', b); g.instanceCount = 0;
    const m = this.cardMaterial(this.cardsMap, this.json, true); return { geometry: g as THREE.BufferGeometry, material: m as THREE.Material, pick: (x: number, z: number, r: number) => {
      const T = this.T, A = a.array as Float32Array, B = b.array as Float32Array; let n = 0; r = Math.min(r, 130); for (let i = 0; i < T.length && n < N; i += 8) { const dx = T[i] - x, dz = T[i + 2] - z; if (dx * dx + dz * dz > r * r || dx * dx + dz * dz < 4) continue; const o = n++ * 4; A[o] = T[i]; A[o + 1] = T[i + 1]; A[o + 2] = T[i + 2]; A[o + 3] = T[i + 3]; B[o] = T[i + 4]; B[o + 1] = T[i + 5]; B[o + 2] = T[i + 6]; B[o + 3] = T[i + 7]; }
      g.instanceCount = n; a.needsUpdate = b.needsUpdate = true; } };
  }
  private meshMaterial(leaf: THREE.Texture) {
    const m = new THREE.MeshStandardNodeMaterial(); m.side = THREE.DoubleSide; m.shadowSide = THREE.DoubleSide; const A: any = attribute('iA', 'vec4'), B: any = attribute('iB', 'vec4'), p: any = attribute('position', 'vec3'), e: any = attribute('tex', 'vec4'), n0: any = attribute('normal', 'vec4').xyz, c: any = cos(B.x), s: any = sin(B.x);
    const turn = (v: any): any => v3(v.x.mul(c).sub(v.z.mul(s)), v.y, v.x.mul(s).add(v.z.mul(c))), M: any = attribute('mid', 'vec4'), plain: any = M.w.greaterThan(0.5), leafy: any = e.z.greaterThan(0.5);
    const d: any = length(A.xz.sub((this.eye as any).xz)), t: any = d.sub(N0).div(N1 - N0), o: any = d.sub(M0).div(M1 - M0), go: any = sel(plain, o, t).mul(2).sub(1), come: any = sel(plain, turnOf(t.mul(2), e.w), f(1));
    const size: any = sel(leafy, come.mul(f(1).sub(turnOf(go, e.w))), step(go, 1).mul(sel(plain, step(0, t), f(1)))), q: any = turn(mix(M.xyz, p, size)).mul(v3(B.w, A.w, B.w));
    m.positionNode = sel(size.lessThan(0.002), A.xyz, q.add(A.xyz).add(wind(A.xyz, q.y, e.x.mul(e.z.mul(0.8).add(0.2)), B.x)));
    const N: any = varying(turn(n0), 'tN'), uv: any = varying(attribute('tuv', 'vec2'), 'tUv'), ex: any = varying(e, 'tE'), I: any = flat(B, 'tI');
    const tl: any = tx(leaf, uv), isLeaf: any = ex.z.greaterThan(0.5), OUT: any = v3(0).toVar('tCol'), LIT: any = v3(0).toVar('tLit');
    m.colorNode = Fn(() => {
      const q2: any = tl.toVar(), cov: any = sel(isLeaf, q2.z, f(1)); If(cov.lessThan(0.42), () => { Discard(); });
      const hue: any = I.z.add(ex.w.sub(0.5).mul(0.09)).add(q2.x.sub(0.5).mul(0.22)).add(N.y.mul(0.07)), lum: any = q2.x.mul(2).toVar(); const fol: any = sel(I.y.greaterThan(1.5), spruce, autumn(hue)).mul(lum.mul(lum).mul(0.8).add(0.2));
      const fur: any = abs(noise2(v2(uv.x.mul(17), uv.y.mul(2.6))).sub(0.5)).mul(2), grain: any = noise2(v2(uv.x.mul(46), uv.y.mul(11))), bark: any = v3(0.128, 0.108, 0.09).mul(smoothstep(0.02, 0.42, fur).mul(0.62).add(0.38)).mul(grain.mul(0.4).add(0.8));   // long furrows, plates between them
      const col: any = sel(isLeaf, mix(fol, v3(0.09, 0.07, 0.05), q2.y.mul(0.7)), bark).toVar();
      col.mulAssign(ex.y.mul(0.85).add(0.15)); { const g: any = v2(uv.x.mul(5), positionWorld.y.mul(4.5).add(uv.x.mul(2.2))), c2: any = floor(g), o2: any = hash2(c2), dt: any = length(fract(g).sub(v2(o2.mul(0.5).add(0.25), 0.5)).mul(v2(0.7, 1))), px2: any = max(length(dFdx(g)), length(dFdy(g))), on: any = mix(smoothstep(0.17, 0.09, dt).mul(9), f(0.55), smoothstep(0.15, 0.6, px2));
        LIT.assign(strings(I.x).mul(sel(isLeaf, f(0.004), on)).mul(U.night as any)); }
      OUT.assign(sel(isLeaf, fol.mul(ex.y), v3(0))); return col.mul(mix(f(1), f(0.75), U.wet as any));
    })();
    // desktops: every spray of leaves turns its own way, so the crown glitters and has depth instead of one round shade
    const NL: any = LITE ? N : varyingNormal(N, uv, tl, isLeaf);
    m.maskShadowNode = isLeaf.not().or(tl.z.greaterThan(0.4)); m.roughnessNode = f(0.97) as any;
    m.emissiveNode = (through(OUT, NL) as any).add(LIT); m.normalNode = transformNormalToView(facing(NL)); return m;
  }
  private cardMaterial(map: THREE.Texture, json: TreeJson[], always = false) {
    const m = new THREE.MeshStandardNodeMaterial(); m.side = THREE.DoubleSide; const A: any = attribute('iA', 'vec4'), B: any = attribute('iB', 'vec4'), p: any = attribute('position', 'vec3');
    const alt: any = step(0.5, fract(B.x.mul(9.7))), k: any = B.y, size: any = sel(k.lessThan(0.5), mix(v2(json[0].w, json[0].h), v2(json[3].w, json[3].h), alt), sel(k.lessThan(1.5), v2(json[1].w, json[1].h), v2(json[2].w, json[2].h))), tile: any = sel(k.lessThan(0.5), alt.mul(v2(0.5, 0.5)), sel(k.lessThan(1.5), v2(0.5, 0), v2(0, 0.5)));
    const to: any = A.xyz.sub(cameraPosition), right: any = normalize(v3(to.z.negate(), 0, to.x)), flip: any = sel(fract(B.x.mul(23.3)).greaterThan(0.5), f(1), f(-1)); m.positionNode = A.xyz.add(right.mul(p.x.mul(size.x).mul(B.w))).add(v3(0, p.y.mul(size.y).mul(A.w), 0));
    const uv: any = varying(v2(p.x.mul(flip).mul(0.248).add(0.25), f(0.499).sub(p.y.mul(0.498))).add(tile), 'cUv'), I: any = flat(B, 'cI'), q: any = varying(v2(p.x, p.y), 'cQ'), R: any = varying(right, 'cR'), D: any = varying(to, 'cD'), dc: any = length(A.xz.sub((this.eye as any).xz)), C: any = varying(v2(dc.sub(M0).div((M1 - M0) / 2), dc.sub(FAR * 0.84).div(FAR * 0.15)), 'cC'), OUT: any = v3(0).toVar('cCol'), LIT: any = v3(0).toVar('cLit');
    const N: any = normalize(R.mul(q.x.mul(0.9)).add(v3(0, q.y.sub(0.5).mul(1.3).add(0.15), 0)).add(normalize(v3(D.x, 0, D.z)).mul(-0.55)));
    m.colorNode = Fn(() => {
      const t: any = tx(map, uv).toVar(), d: any = length(D), dit: any = fract(fract(dot(floor(screenCoordinate.xy), v2(0.06711056, 0.00583715))).mul(52.9829189)); If(t.z.lessThan(mix(f(0.45), dit.mul(0.5).add(0.12), smoothstep(150, 500, d))), () => { Discard(); });
      { const g: any = hash2(floor(uv.mul(150)).add(3.7)); if (!always) If(g.greaterThan(C.x).or(g.lessThan(C.y)), () => { Discard(); }); }   // comes and goes in tufts that stay in their place
      const hue: any = I.z.add(hash2(floor(uv.mul(42))).sub(0.5).mul(0.12)).add(q.y.sub(0.5).mul(0.1)), l: any = t.x.mul(2), fol: any = sel(I.y.greaterThan(1.5), spruce, autumn(hue)).mul(l.mul(0.95)); OUT.assign(fol.mul(f(1).sub(t.y))); LIT.assign(strings(I.x).mul(U.night as any).mul(max(t.y.mul(1.3), step(0.93, hash2(floor(uv.mul(150)))).mul(smoothstep(0.95, 0.4, abs(q.x))).mul(1.6)))); return mix(fol, v3(0.095, 0.075, 0.058), t.y).mul(mix(f(1), f(0.75), U.wet as any));
    })();
    m.roughnessNode = f(0.97) as any; m.emissiveNode = (through(OUT, N) as any).add(LIT); m.normalNode = transformNormalToView(facing(N)); return m;
  }
}
/** Strings of lights, for a tree whose turn is past 10 (white) or 20 (blue). */
const strings = (turn: any): any => sel(turn.greaterThan(19.5), v3(0.16, 0.42, 1), v3(1, 0.93, 0.82)).mul(step(9.5, turn));
const varyingNormal = (N: any, uv: any, t: any, leaf: any): any => { const c: any = floor(uv.mul(v2(34, 68))), h: any = hash2(c.add(t.x.mul(37).floor())), r: any = v3(h.x.sub(0.5), h.y.sub(0.35), h.x.mul(7.31).add(h.y.mul(3.7)).fract().sub(0.5)); return normalize(normalize(N).add(r.mul(sel(leaf, f(1.25), f(0))))); };
/** The side of a leaf that is seen: against the sun the lit side is the other one, else the rim of a crown glares white like snow. */
const facing = (N: any): any => { const V: any = normalize(cameraPosition.sub(positionWorld)), n: any = normalize(N); return normalize(n.add(V.mul(max(f(0.35).sub(dot(n, V)), 0).mul(1.1)))); };
/** Sun through the leaves, seen from behind them. */
const through = (col: any, N: any): any => { const V: any = normalize(positionWorld.sub(cameraPosition)), s: any = max(dot(V, U.sunDir as any), 0), b: any = s.mul(s).mul(0.13).add(max(dot(N, U.sunDir as any).negate(), 0).mul(0.05)); return col.mul(U.sunColor as any).mul(b); };
void abs; void min;
