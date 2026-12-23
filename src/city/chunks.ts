// One mesh and one static index for a whole kind of thing (the ground, all buildings). Its chunks lie along a Hilbert curve in the index, so
// that what is in view is a handful of long runs: those are drawn as geometry groups. Nothing is uploaded, nothing allocated.
import * as THREE from 'three/webgpu';

/** near: the finer part (kerb faces, cornices, awnings), drawn close by only; coarse: what stands in for it further off (it may lie under the near part unseen). */
export interface Chunk { x0: number; y0: number; z0: number; x1: number; y1: number; z1: number; start: number; count: number; near?: { start: number; count: number }; coarse?: { start: number; count: number }; reach?: number }

/** The view, a little wider than it is, so that small movements change nothing. */
export class Sight {
  readonly planes = new Float32Array(24); x = 0; y = 0; z = 0;
  private last = new Float32Array(8).fill(1e9); private m = new THREE.Matrix4(); private p = new THREE.PerspectiveCamera(); private fr = new THREE.Frustum();
  /** true when the view has moved enough to choose again */
  update(c: THREE.PerspectiveCamera): boolean {
    const e = c.matrixWorld.elements, l = this.last;
    const moved = Math.abs(e[12] - l[0]) + Math.abs(e[13] - l[1]) + Math.abs(e[14] - l[2]), turned = Math.abs(e[8] - l[3]) + Math.abs(e[9] - l[4]) + Math.abs(e[10] - l[5]);
    if (moved < 7 && turned < 0.09 && l[6] === Math.fround(c.fov) && l[7] === Math.fround(c.aspect)) return false;
    l[0] = e[12]; l[1] = e[13]; l[2] = e[14]; l[3] = e[8]; l[4] = e[9]; l[5] = e[10]; l[6] = c.fov; l[7] = c.aspect;
    const p = this.p; p.fov = Math.min(150, c.fov + 16); p.aspect = c.aspect * 1.06; p.near = 0.1; p.far = 20000; (p as any).coordinateSystem = c.coordinateSystem; p.updateProjectionMatrix();
    this.m.copy(c.matrixWorld).invert().premultiply(p.projectionMatrix); this.fr.setFromProjectionMatrix(this.m, c.coordinateSystem);
    for (let i = 0; i < 6; i++) { const q = this.fr.planes[i], o = i * 4, P = this.planes; P[o] = q.normal.x; P[o + 1] = q.normal.y; P[o + 2] = q.normal.z; P[o + 3] = q.constant; }
    this.x = e[12]; this.y = e[13]; this.z = e[14]; return true;
  }
  sees(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, pad: number): boolean {
    const p = this.planes;
    for (let i = 0; i < 24; i += 4) { const a = p[i], b = p[i + 1], c = p[i + 2]; if (a * (a > 0 ? x1 : x0) + b * (b > 0 ? y1 : y0) + c * (c > 0 ? z1 : z0) + p[i + 3] < -pad) return false; }
    return true;
  }
  dist(c: Chunk): number { const dx = Math.max(c.x0 - this.x, this.x - c.x1, 0), dz = Math.max(c.z0 - this.z, this.z - c.z1, 0); return Math.sqrt(dx * dx + dz * dz); }
}

/** Place of a cell on the Hilbert curve through 256 x 256 cells. */
function hilbert(x: number, y: number): number { let d = 0; for (let s = 128; s; s >>= 1) { const a = x & s ? 1 : 0, b = y & s ? 1 : 0; d += s * s * ((3 * a) ^ b); if (!b) { if (a) { x = 255 - x; y = 255 - y; } const t = x; x = y; y = t; } } return d; }
/** Neighbours on the ground become neighbours in the index: a view then needs half as many triangles beside its own as with rows. What is drawn less far comes after the rest, the near parts last. */
function arrange(all: Uint32Array, chunks: Chunk[]): Uint32Array {
  const at = (v: number) => Math.min(255, Math.max(0, Math.floor((v + 8192) / 64))), key = new Map(chunks.map((c) => [c, (c.reach === undefined ? 0 : 65536) + hilbert(at((c.x0 + c.x1) / 2), at((c.z0 + c.z1) / 2))])), out = new Uint32Array(all.length); let o = 0;
  chunks.sort((a, b) => key.get(a)! - key.get(b)!); const put = (p: { start: number; count: number }) => { out.set(all.subarray(p.start, p.start + p.count), o); p.start = o; o += p.count; };
  for (const c of chunks) { put(c); if (c.coarse) put(c.coarse); } for (const c of chunks) if (c.near) put(c.near); return out;
}

type Group = { start: number; count: number; materialIndex: number };
export class Chunks {
  private pool: Group[] = []; private runs = new Int32Array(1024); private n = 0; shown = 0;
  /** reach: beyond it nothing; nearAt: how far the near parts are drawn; keep: chunks this close are always in (their shadows); most: draw calls for the main and for the near parts. */
  constructor(readonly geometry: THREE.BufferGeometry, all: Uint32Array, readonly chunks: Chunk[], private reach: number, private nearAt = 0, private keep = 0, private most: [number, number] = [8, 4]) {
    if (chunks.length > 20) all = arrange(all, chunks);
    geometry.setIndex(new THREE.BufferAttribute(all, 1)); geometry.groups = []; for (let i = 0; i < 64; i++) this.pool.push({ start: 0, count: 0, materialIndex: 0 });
  }
  /** The mesh: its material as an array, as groups need it. */
  mesh(m: THREE.Material, name: string): THREE.Mesh { const q = new THREE.Mesh(this.geometry, [m]); q.frustumCulled = false; q.receiveShadow = true; q.name = name; return q; }
  private add(start: number, count: number, from: number) {
    if (!count) return; const R = this.runs, n = this.n;
    if (n > from && R[n * 2 - 1] === start) R[n * 2 - 1] = start + count; else if (n < 511) { R[n * 2] = start; R[n * 2 + 1] = start + count; this.n++; }
  }
  /** Fewer, longer runs: the smallest gaps are drawn along. */
  private join(from: number, most: number) {
    const R = this.runs;
    while (this.n - from > most) {
      let b = from, g = 1e9; for (let i = from; i < this.n - 1; i++) { const d = R[i * 2 + 2] - R[i * 2 + 1]; if (d < g) { g = d; b = i; } }
      R[b * 2 + 1] = R[b * 2 + 3]; R.copyWithin(b * 2 + 2, b * 2 + 4, this.n * 2); this.n--;
    }
  }
  update(s: Sight) {
    const cs = this.chunks; this.n = 0;
    for (let i = 0; i < cs.length; i++) { const c = cs[i], d = s.dist(c); if (d < (c.reach ?? this.reach) && (d < this.keep || s.sees(c.x0, c.y0, c.z0, c.x1, c.y1, c.z1, 6))) { this.add(c.start, c.count, 0); if (c.coarse && d >= this.nearAt) this.add(c.coarse.start, c.coarse.count, 0); } }
    this.join(0, this.most[0]); const from = this.n;
    if (this.nearAt) { for (let i = 0; i < cs.length; i++) { const c = cs[i]; if (c.near && s.dist(c) < this.nearAt && s.sees(c.x0, c.y0, c.z0, c.x1, c.y1, c.z1, 6)) this.add(c.near.start, c.near.count, from); } this.join(from, this.most[1]); }
    const g = this.geometry.groups; g.length = 0; this.shown = 0;
    for (let i = 0; i < this.n; i++) { const q = this.pool[i]; q.start = this.runs[i * 2]; q.count = this.runs[i * 2 + 1] - q.start; this.shown += q.count; g.push(q); }
  }
}
