// Salt Lake City's own buildings, modelled one by one (tools/landmarks). All share one vertex buffer and one material: near ones are
// drawn whole, one call each; all the others together as one call of their simple shapes. Only the simple shapes are always on the GPU: the
// whole ones wait packed (6 MB for all) and are laid into a fixed room there as the player comes near, whoever is furthest off making way.
import * as THREE from 'three/webgpu';
import type { V3 } from '../../core/types';
import { by } from '../../core/quality';
import { unpack } from '../cityQuery';
import { gpu } from '../../render/upload';
import { Sight } from '../chunks';
import { Tiles } from '../textures';
import { landmarkMaterial } from './material';

export interface LandmarkInfo { id: string; name: string; x: number; y: number; z: number; size: [number, number, number]; ground: number; at: [number, number]; tris: [number, number]; lift: number }
interface Head extends LandmarkInfo { uv: [number, number]; verts: number; far: number; flood: number[]; mats: number[][]; pats: number[][]; refs: [number, number, number][]; roof: [number, number, number, number] }
interface Slot { v: number; vn: number; i: number; in: number }
interface Part { head: Head; box: [number, number, number, number, number, number]; n: number; pack: ArrayBuffer; slot: Slot | null; far: Uint32Array; on: boolean; seen: boolean; roof: Uint16Array; /** no room for it now */ vain?: boolean }
/** Metres above sea of y = 0 (city.json: base). */
const BASE = 1291;

/** The byte planes of tools/landmarks/kit.py back into interleaved integers. */
function unplane(b: Uint8Array, at: number, n: number, comps: number, bytes: 1 | 2 | 4): [ArrayLike<number> & { buffer: ArrayBufferLike }, number] {
  const T = bytes === 1 ? Uint8Array : bytes === 2 ? Uint16Array : Uint32Array, out = new T(n * comps);
  for (let c = 0; c < comps; c++) { let v = 0; for (let i = 0; i < n; i++) { let d = 0; for (let k = 0; k < bytes; k++) d |= b[at + k * n + i] << (8 * k); v = v + d; out[i * comps + c] = v; } at += n * bytes; }
  return [out as any, at];
}

const KEYS = ['lp', 'ln', 'lu', 'le'] as const;
/** A landmark out of its file, its indices from 0. rest: the simple shape and the roof, for the start; else the whole one. */
function decode(file: ArrayBuffer, i: number, rest: boolean) {
  const b = new Uint8Array(file), hn = new DataView(file).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(file, 4, hn))) as Head, N = head.verts, le = new Uint8Array(N * 4); let a = 4 + hn, lp: any, n: any, lu: any, q: any, near: any, far: any, roof: any;
  [lp, a] = unplane(b, a, N, 4, 2); [n, a] = unplane(b, a, N, 4, 1); [lu, a] = unplane(b, a, N, 2, 2); [q, a] = unplane(b, a, N, 3, 1);
  for (let k = 0; k < N; k++) { le[k * 4] = q[k * 3]; le[k * 4 + 1] = q[k * 3 + 1]; le[k * 4 + 2] = q[k * 3 + 2]; le[k * 4 + 3] = i; lp[k * 4 + 3] += (i >> 8) * 4096; }   // the landmark's number: its low byte here, the rest over the pattern's 12 bits
  if (rest) { a += head.tris[0] * 12; [far, a] = unplane(b, a, head.tris[1] * 3, 1, 4); [roof, a] = unplane(b, a, head.roof[2] * head.roof[3], 1, 2); } else [near, a] = unplane(b, a, head.tris[0] * 3, 1, 4);
  return { head, lp: lp as Uint16Array, ln: new Int8Array(n.buffer), lu: lu as Uint16Array, le, near: near as Uint32Array | undefined, far: far as Uint32Array | undefined, roof: roof as Uint16Array | undefined };
}
/** The first gap of n in a room of size, between what is taken; -1: none. */
function gap(taken: [number, number][], n: number, size: number): number { taken.sort((a, b) => a[0] - b[0]); let at = 0; for (const [s, c] of taken) { if (s - at >= n) return at; at = Math.max(at, s + c); } return size - at >= n ? at : -1; }

export class Landmarks {
  readonly root = new THREE.Group(); readonly info: LandmarkInfo[] = [];
  private sight = new Sight(); private parts: Part[] = []; private nearGeo = new THREE.BufferGeometry(); private farGeo = new THREE.BufferGeometry(); private farMesh!: THREE.Mesh; private farIndex!: THREE.BufferAttribute;
  private pool: { start: number; count: number; materialIndex: number }[] = []; private key = '';
  /** near: metres to the walls within which a landmark is drawn whole; reach: beyond it nothing; most: whole ones at once */
  near = by(190, 420); reach = by(3200, 1e5); most = by(6, 12);
  /** the room for whole ones: vertices, indices (the densest 260 m of the city need 350 000 and 540 000); how far ahead and how many are brought in */
  private room = by([420000, 640000], [580000, 860000]); private ahead = by(270, 540); private many = by(8, 16); private busy = false; private stale = false; private wanted: Part[] = [];
  private constructor() { this.root.name = 'landmarks'; }

  /** height: the city's own ground, so that the buildings stand on it (CityQuery.height); without it they stand at their true height. */
  static async load(onProgress: (p: number) => void = () => {}, height?: (x: number, z: number) => number, tiles?: Tiles, dir = '/city/landmarks/'): Promise<Landmarks> {
    const L = new Landmarks(), list: string[] = await fetch(dir + 'index.json').then((r) => r.json()); let done = 0;
    const [T, ...packs] = await Promise.all([tiles ?? Tiles.load(), ...list.map((id) => fetch(`${dir}${id}.bin.gz`).then((r) => { if (!r.ok) throw new Error(`${id}: HTTP ${r.status}`); onProgress(++done / (list.length + 1)); return r.arrayBuffer(); }))]) as [Tiles, ...ArrayBuffer[]];
    const at = new Float32Array(list.length * 12), mats: number[][] = [], pats: number[][] = [], simple: Record<string, any>[] = []; let o = 0;
    for (let i = 0; i < packs.length; i++) {
      const m = decode(await unpack(packs[i]), i, true), h = m.head, to = new Int32Array(h.verts).fill(-1); let k = 0;
      // the vertices of the simple shape alone stay on the GPU for good
      const x = m.far!.map((v) => (to[v] < 0 ? (to[v] = k++) : to[v]) + o), few = (a: any, c: number) => { const q = new a.constructor(k * c); for (let v = 0; v < h.verts; v++) if (to[v] >= 0) for (let j = 0; j < c; j++) q[to[v] * c + j] = a[v * c + j]; return q; };
      simple.push({ lp: few(m.lp, 4), ln: few(m.ln, 4), lu: few(m.lu, 2), le: few(m.le, 4) }); o += k;
      const d = height && h.refs.length ? h.refs.map(([rx, rz, g]) => height(rx, rz) - (g - BASE)).sort((s, t) => s - t) : [0]; h.lift = d[d.length >> 1]; const y = h.ground - BASE + h.y + h.lift;
      at.set([h.x, y, h.z, h.uv[0] / 100, ...h.flood, h.uv[1] / 100, mats.length, pats.length, 0, 0], i * 12); mats.push(...h.mats); pats.push(...h.pats);
      L.parts.push({ head: h, n: i, pack: packs[i], box: [h.x, y, h.z, h.x + h.size[0], y + h.size[1], h.z + h.size[2]], slot: null, far: x, on: false, seen: false, roof: m.roof! }); L.info.push(h);
    }
    const table = new THREE.DataTexture(at, 3, L.parts.length, THREE.RGBAFormat, THREE.FloatType); table.needsUpdate = true;
    const mat = landmarkMaterial(T, mats, pats, table);
    const whole = (k: string) => { const l = simple.map((q) => q[k]), a = new l[0].constructor(l.reduce((s, q) => s + q.length, 0)); let n = 0; for (const q of l) { a.set(q, n); n += q.length; } return a; };
    const sets = [[L.nearGeo, (k: string) => new (simple[0][k].constructor)(L.room[0] * (k === 'lu' ? 2 : 4))], [L.farGeo, whole]] as const;
    for (const [g, make] of sets) { for (const k of KEYS) g.setAttribute(k, new THREE.BufferAttribute(make(k), k === 'lu' ? 2 : 4, true)); g.setAttribute('position', g.getAttribute('lp')); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5); g.boundingBox = new THREE.Box3(new THREE.Vector3(-1e5, -1e5, -1e5), new THREE.Vector3(1e5, 1e5, 1e5)); }
    L.nearGeo.setIndex(new THREE.BufferAttribute(new Uint32Array(L.room[1]), 1)); L.farIndex = new THREE.BufferAttribute(new Uint32Array(L.parts.reduce((s, q) => s + q.far.length, 0)), 1); L.farIndex.setUsage(THREE.DynamicDrawUsage); L.farGeo.setIndex(L.farIndex);
    const a = new THREE.Mesh(L.nearGeo, [mat]), b = (L.farMesh = new THREE.Mesh(L.farGeo, mat)); a.name = 'landmarks near'; b.name = 'landmarks far';
    for (const q of [a, b]) { q.frustumCulled = false; q.receiveShadow = true; q.castShadow = false; L.root.add(q); }
    for (let i = 0; i < 32; i++) L.pool.push({ start: 0, count: 0, materialIndex: 0 }); L.farGeo.setDrawRange(0, 0); onProgress(1); return L;
  }

  /** Writes the landmarks' true heights into the roofs field (cm above y = 0, 1 m) before the light is baked from it: shadows fall from the
   *  real setbacks and spires, not from blocks. ground: the 2 m field. Outlines of what stood there are cleared first (outlines.json). */
  patchRoofs(d: { x0: number; z0: number; w1: number; h1: number; w2: number; h2: number; roofs: Uint16Array; ground: Uint16Array }, outlines: number[][] = []) {
    const g = (i: number, j: number) => d.ground[Math.min(d.h2 - 1, j >> 1) * d.w2 + Math.min(d.w2 - 1, i >> 1)];
    for (const o of outlines) {
      let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; const n = o.length / 2; for (let k = 0; k < n; k++) { x0 = Math.min(x0, o[k * 2]); x1 = Math.max(x1, o[k * 2]); z0 = Math.min(z0, o[k * 2 + 1]); z1 = Math.max(z1, o[k * 2 + 1]); }
      for (let j = Math.max(0, Math.floor(z0 - d.z0) - 2); j < Math.min(d.h1, z1 - d.z0 + 2); j++) for (let i = Math.max(0, Math.floor(x0 - d.x0) - 2); i < Math.min(d.w1, x1 - d.x0 + 2); i++) {
        const x = d.x0 + i + 0.5, z = d.z0 + j + 0.5; let c = false; for (let a = 0, b = n - 1; a < n; b = a++) { const za = o[a * 2 + 1], zb = o[b * 2 + 1]; if (za > z !== zb > z && x < ((o[b * 2] - o[a * 2]) * (z - za)) / (zb - za) + o[a * 2]) c = !c; } if (c) d.roofs[j * d.w1 + i] = g(i, j);
      }
    }
    for (const q of this.parts) { const h = q.head, [x0, z0, w, n] = h.roof, base = (h.ground - BASE + h.lift) * 100; for (let j = 0; j < n; j++) for (let i = 0; i < w; i++) { const v = q.roof[j * w + i], a = x0 - d.x0 + i, b = z0 - d.z0 + j; if (v > 50 && a >= 0 && b >= 0 && a < d.w1 && b < d.h1) { const k = b * d.w1 + a, y = Math.min(65535, Math.max(0, base + v)); if (y > d.roofs[k]) d.roofs[k] = y; } } }
  }

  /** For the sun's map (render/sunMap.ts): the whole ones where they are drawn whole, the simple shapes of all others. */
  casters() {
    const src = [this.nearGeo, this.farGeo], ver = { n: 0 }, copy = (g: THREE.BufferGeometry, ix: THREE.BufferAttribute) => { const q = new THREE.BufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(ix); q.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); return q; };
    const all = new Uint32Array(this.parts.reduce((s, q) => s + q.far.length, 0)), at: number[] = []; let o = 0; for (const q of this.parts) { at.push(o); all.set(q.far, o); o += q.far.length; }
    const near = copy(src[0], src[0].index!), far = copy(src[1], new THREE.BufferAttribute(all, 1)), position = (this.farMesh.material as any).positionNode; this.changed = () => ver.n++;
    const inside = (q: Part, x0: number, z0: number, x1: number, z1: number) => q.box[3] > x0 && q.box[0] < x1 && q.box[5] > z0 && q.box[2] < z1;
    return [
      { geometry: near, position, version: () => ver.n, pick: (x0: number, z0: number, x1: number, z1: number) => { near.groups = this.parts.filter((q) => q.on && q.slot && inside(q, x0, z0, x1, z1)).map((q) => ({ start: q.slot!.i, count: q.slot!.in, materialIndex: 0 })); } },
      { geometry: far, position, version: () => 0, pick: (x0: number, z0: number, x1: number, z1: number) => { far.groups = []; this.parts.forEach((q, i) => { if (!(q.on && q.slot) && inside(q, x0, z0, x1, z1)) far.groups.push({ start: at[i], count: q.far.length, materialIndex: 0 }); }); } },
    ];
  }
  /** The simple shapes of all of them, for the cars' mirror. */
  simple() {
    const g = new THREE.BufferGeometry(), all = new Uint32Array(this.parts.reduce((s, q) => s + q.far.length, 0)), at: number[] = []; for (const k in this.farGeo.attributes) g.setAttribute(k, this.farGeo.attributes[k]); let o = 0; for (const q of this.parts) { at.push(o); all.set(q.far, o); o += q.far.length; } g.setIndex(new THREE.BufferAttribute(all, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
    return { geometry: g, position: null, version: () => 0, pick: (x0: number, z0: number, x1: number, z1: number, _fine: boolean) => { g.groups = []; this.parts.forEach((q, i) => { const b = q.box; if (b[3] > x0 && b[0] < x1 && b[5] > z0 && b[2] < z1) g.groups.push({ start: at[i], count: q.far.length, materialIndex: 0 }); }); } };
  }
  private changed: () => void = () => {}; private shown = '';
  /** Nothing on its way any more: what is near is drawn whole (for pictures). */
  get settled() { return !this.busy && !this.stale && this.wanted.every((q) => q.slot || q.vain); }
  private off(q: Part) { const b = q.box, s = this.sight, x = Math.max(b[0] - s.x, s.x - b[3], 0), z = Math.max(b[2] - s.z, s.z - b[5], 0); return Math.sqrt(x * x + z * z); }
  private write(g: THREE.BufferAttribute, at: number, d: any) { const b = gpu.backend?.get(g)?.buffer; if (b) gpu.backend.device.queue.writeBuffer(b, at * d.BYTES_PER_ELEMENT, d); else (g.array as any).set(d, at); }
  private place(q: Part): Slot | null {
    const vn = q.head.verts, n = q.head.tris[0] * 3, held = this.parts.filter((p) => p.slot);
    for (;;) {
      const v = gap(held.map((p) => [p.slot!.v, p.slot!.vn]), vn, this.room[0]), i = gap(held.map((p) => [p.slot!.i, p.slot!.in]), n, this.room[1]); if (v >= 0 && i >= 0) return { v, vn, i, in: n };
      let out = -1; held.forEach((p, k) => { if (!p.on && this.off(p) > this.off(q) && (out < 0 || this.off(p) > this.off(held[out]))) out = k; }); if (out < 0) return null; held[out].slot = null; held.splice(out, 1);
    }
  }
  /** Brings in the nearest wanted one that is not there yet, one after the other. */
  private async bring() {
    if (this.busy) return; this.busy = true;
    try {
      for (let q: Part | undefined; (q = this.wanted.find((p) => !p.slot && !p.vain)); ) {
        const m = decode(await unpack(q.pack), q.n, false), s = this.place(q); if (!s) { q.vain = true; continue; }
        const ix = m.near!, A = this.nearGeo.attributes as Record<string, THREE.BufferAttribute>; for (let k = 0; k < ix.length; k++) ix[k] += s.v;
        for (const k of KEYS) this.write(A[k], s.v * A[k].itemSize, m[k]); this.write(this.nearGeo.index!, s.i, ix); q.slot = s; this.stale = true; await new Promise((f) => setTimeout(f));
      }
    } catch (e) { console.warn('landmarks', e); } finally { this.busy = false; }
  }
  private order: Part[] = [];
  update(camera: THREE.PerspectiveCamera, _focus: V3): void {
    if (!this.sight.update(camera) && !this.stale) return; this.stale = false;
    const s = this.sight, d = (q: Part) => this.off(q);
    this.wanted = this.parts.filter((q) => { q.vain = false; return d(q) < this.ahead; }).sort((a, b) => d(a) - d(b)); if (this.wanted.length > this.many) this.wanted.length = this.many; void this.bring();
    this.order.length = 0; for (const q of this.parts) if (q.slot && d(q) < this.near * (q.on ? 1.1 : 1)) this.order.push(q); this.order.sort((a, b) => d(a) - d(b)); if (this.order.length > this.most) this.order.length = this.most;
    for (const q of this.parts) q.on = false; for (const q of this.order) q.on = true; { const k = this.parts.map((q) => (q.on ? q.n + '.' + q.slot!.i : '')).join(''); if (k !== this.shown) { this.shown = k; this.changed(); } }
    const g = this.nearGeo.groups; g.length = 0; for (const q of this.order) { const b = q.box; if (s.sees(b[0], b[1], b[2], b[3], b[4], b[5], 3)) { const r = this.pool[g.length]; r.start = q.slot!.i; r.count = q.slot!.in; g.push(r); } }
    // the far ones in view, with a wide margin that is wider still for leaving: turning the head changes the list rarely
    let key = ''; for (const q of this.parts) { const b = q.box; q.seen = !q.on && d(q) <= this.reach && s.sees(b[0], b[1], b[2], b[3], b[4], b[5], q.seen ? 110 : 40); key += q.seen ? '1' : '0'; }
    if (key !== this.key) {
      const a = this.farIndex.array as Uint32Array, old = this.key; let n = 0, from = -1; this.key = key;
      this.parts.forEach((q, i) => { if (from < 0 && key[i] !== old[i]) from = n; if (q.seen) { if (from >= 0) a.set(q.far, n); n += q.far.length; } });      // what stands before the first change stays
      if (n > from) { this.farIndex.addUpdateRange(from, n - from); this.farIndex.needsUpdate = true; } this.farGeo.setDrawRange(0, n); this.farMesh.visible = n > 0;
    }
  }
}
