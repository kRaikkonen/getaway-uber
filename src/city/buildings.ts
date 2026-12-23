// All houses as one mesh. tools/city/houses.py measured and cut them (public/city/buildings.bin): walls with what stands before them,
// roofs as they lie, parapets, machinery and name boards. Here they are only unpacked; facade.ts draws the windows.
import * as THREE from 'three/webgpu';
import { by as tier } from '../core/quality';
import type { CityData } from './cityQuery';
import { Chunks, Chunk } from './chunks';
import { houseAt, packHouse } from './pack';
/** (made out here: made beside the arrays it would hold all of them, 42 MB, for as long as the game runs) */
const pointsOf = (g: THREE.BufferGeometry) => () => houseAt(g);

/** What a triangle is made of (facade.ts, houses.py). */
export const PART = { wall: 0, shop: 1, blind: 2, roof: 3, slate: 4, trim: 5, machine: 6, awning: 7, sign: 8, stands: 9, dark: 10, slab: 11, gold: 12, brick: 13 };

type V = [number, number, number];
/** Grows a mesh; quads and triangles are turned to face along n. */
export class Build {
  p: number[] = []; n: number[] = []; q: number[] = []; w: number[] = []; i: number[] = []; id = 0;
  vert(a: V, n: V, u: number, v: number, l: number, part: number) { const k = this.p.length / 3; this.p.push(a[0], a[1], a[2]); this.n.push(n[0] * 127, n[1] * 127, n[2] * 127, 0); this.q.push(u, v, l); this.w.push(this.id, part); return k; }
  tri(a: V, b: V, c: V, n: V, part: number, uv: number[], l = 0) {
    const k = this.vert(a, n, uv[0], uv[1], l, part); this.vert(b, n, uv[2], uv[3], l, part); this.vert(c, n, uv[4], uv[5], l, part);
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2], d = (uy * vz - uz * vy) * n[0] + (uz * vx - ux * vz) * n[1] + (ux * vy - uy * vx) * n[2];
    if (d >= 0) this.i.push(k, k + 1, k + 2); else this.i.push(k, k + 2, k + 1);
  }
  /** a b c d round the quad; uv: 8 numbers */
  quad(a: V, b: V, c: V, d: V, n: V, part: number, uv: number[], l = 0) {
    const k = this.vert(a, n, uv[0], uv[1], l, part); this.vert(b, n, uv[2], uv[3], l, part); this.vert(c, n, uv[4], uv[5], l, part); this.vert(d, n, uv[6], uv[7], l, part);
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2], e = (uy * vz - uz * vy) * n[0] + (uz * vx - ux * vz) * n[1] + (ux * vy - uy * vx) * n[2];
    if (e >= 0) this.i.push(k, k + 1, k + 2, k, k + 2, k + 3); else this.i.push(k, k + 2, k + 1, k, k + 3, k + 2);
  }
  /** A box: centre of its floor, half sizes along t and n, height. */
  box(x: number, y: number, z: number, tx: number, tz: number, hl: number, hw: number, h: number, part: number, bottom = false, top = part) {
    const nx = -tz, nz = tx, c = (a: number, b: number, g: number): V => [x + tx * a * hl + nx * b * hw, y + g * h, z + tz * a * hl + nz * b * hw];
    this.quad(c(-1, 1, 0), c(1, 1, 0), c(1, 1, 1), c(-1, 1, 1), [nx, 0, nz], part, [0, 0, hl * 2, 0, hl * 2, h, 0, h], hl * 2); this.quad(c(1, -1, 0), c(-1, -1, 0), c(-1, -1, 1), c(1, -1, 1), [-nx, 0, -nz], part, [0, 0, hl * 2, 0, hl * 2, h, 0, h], hl * 2);
    this.quad(c(1, 1, 0), c(1, -1, 0), c(1, -1, 1), c(1, 1, 1), [tx, 0, tz], part, [0, 0, hw * 2, 0, hw * 2, h, 0, h], hw * 2); this.quad(c(-1, -1, 0), c(-1, 1, 0), c(-1, 1, 1), c(-1, -1, 1), [-tx, 0, -tz], part, [0, 0, hw * 2, 0, hw * 2, h, 0, h], hw * 2);
    this.quad(c(-1, -1, 1), c(1, -1, 1), c(1, 1, 1), c(-1, 1, 1), [0, 1, 0], top, [-hl, -hw, hl, -hw, hl, hw, -hl, hw]);
    if (bottom) this.quad(c(-1, -1, 0), c(1, -1, 0), c(1, 1, 0), c(-1, 1, 0), [0, -1, 0], part, [-hl, -hw, hl, -hw, hl, hw, -hl, hw]);
  }
  /** A round thing: radii at its foot and head. */
  cone(x: number, y: number, z: number, r0: number, r1: number, h: number, part: number, sides = 10, cap = true) {
    for (let k = 0; k < sides; k++) {
      const a = (k / sides) * 6.2832, b = ((k + 1) / sides) * 6.2832, m = (a + b) / 2, s = (r0 - r1) / Math.max(h, 0.01), l = Math.hypot(1, s), nn: V = [Math.cos(m) / l, s / l, Math.sin(m) / l], U = r0 * 6.2832;
      const p = (t: number, r: number, g: number): V => [x + Math.cos(t) * r, y + g, z + Math.sin(t) * r];
      if (r1 > 0.01) this.quad(p(a, r0, 0), p(b, r0, 0), p(b, r1, h), p(a, r1, h), nn, part, [(U * k) / sides, 0, (U * (k + 1)) / sides, 0, (U * (k + 1)) / sides, h, (U * k) / sides, h], U);
      else this.tri(p(a, r0, 0), p(b, r0, 0), [x, y + h, z], nn, part, [(U * k) / sides, 0, (U * (k + 1)) / sides, 0, (U * (k + 0.5)) / sides, h], U);
      if (cap && r1 > 0.01) this.tri(p(a, r1, h), p(b, r1, h), [x, y + h, z], [0, 1, 0], part, [0, 0, 1, 0, 0, 1]);
    }
  }
}

interface Set { walls: number; verts: number; tris: number; signs: number; cells: number[][] }
/** 20 bytes a corner. fa: along the wall (m + 5) * 100, length of the wall * 100, top and foot of the wall (m + 60) * 100 (roofs: red, green, blue; boards: u, v, light)
 *  | position: cm from the grid's corner, and what is left of x and z, the part and the row's high half (packHouse) | normal + 127, the row's low half */
export function buildingsGeometry(bin: ArrayBuffer, city: CityData) {
  const hn = new DataView(bin).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(bin, 4, hn))) as { cell: number; rows: number; stride: number; sets: Set[] }; let o = 4 + hn;
  const cut = <A>(C: { new (b: ArrayBuffer, o: number, n: number): A; BYTES_PER_ELEMENT: number }, n: number): A => { const q = new C(bin, o, n); o += Math.ceil((n * C.BYTES_PER_ELEMENT) / 4) * 4; return q; }, i32 = (n: number) => { const q = cut(Int32Array, n); for (let i = 1; i < n; i++) q[i] += q[i - 1]; return q; }, u16 = (n: number) => cut(Uint16Array, n);
  let V = 0, I = 0; for (const s of head.sets) { V += s.walls * 4 + s.verts + s.signs * 4; I += s.walls * 6 + s.tris * 3 + s.signs * 6; }
  const pos = new Float32Array(V * 3), nor = new Int8Array(V * 4), a = new Uint16Array(V * 4), rows = new Uint16Array(V), all = new Uint32Array(I), chunks: Chunk[] = [], extra: number[][] = [], key = new Map<string, number>(); let v = 0, k = 0;
  head.sets.forEach((s, set) => {                                                 // 0 tall houses, 1 low ones (not drawn as far), 2 what shows only near by
    const near = set === 2;
    const W = s.walls, x0 = i32(W), z0 = i32(W), x1 = i32(W), z1 = i32(W), ya0 = u16(W), yb0 = u16(W), ya1 = u16(W), yb1 = u16(W), u0 = u16(W), L = u16(W), row = u16(W), low = (u16(W), u16(W)), part = cut(Uint8Array, W), n = cut(Int8Array, W * 2);
    const N = s.verts, tx = i32(N), tz = i32(N), ty = u16(N), tr = u16(N), tp = cut(Uint8Array, N), tc = cut(Uint8Array, N * 3), tf = cut(Uint8Array, N), ti = i32(s.tris * 3), sg = cut(Float32Array, s.signs * 21), wv = v;
    const put = (x: number, y: number, z: number) => { pos[v * 3] = x; pos[v * 3 + 1] = y; pos[v * 3 + 2] = z; };
    for (let i = 0; i < W; i++) {
      const len = Math.hypot(x1[i] - x0[i], z1[i] - z0[i]); for (let c = 0; c < 4; c++) {
        const e = c === 1 || c === 2, up = c > 1; put((e ? x1 : x0)[i] * 0.01, (up ? (e ? yb1 : ya1) : e ? yb0 : ya0)[i] * 0.01 - 60, (e ? z1 : z0)[i] * 0.01);
        nor[v * 4] = n[i * 2]; nor[v * 4 + 2] = n[i * 2 + 1]; nor[v * 4 + 3] = part[i]; a[v * 4] = u0[i] + (e ? len : 0); a[v * 4 + 1] = L[i]; rows[v] = row[i]; a[v * 4 + 2] = (e ? yb1 : ya1)[i]; a[v * 4 + 3] = low[i]; v++;
      }
    }
    const tv = v; for (let i = 0; i < N; i++) { put(tx[i] * 0.01, ty[i] * 0.01 - 60, tz[i] * 0.01); nor[v * 4 + 3] = tp[i]; a[v * 4] = tc[i * 3] * 257; a[v * 4 + 1] = tc[i * 3 + 1] * 257; rows[v] = tr[i]; a[v * 4 + 2] = tc[i * 3 + 2] * 257; v++; }
    // roofs: every face's own normal, summed at shared corners (volumes are flat, so corners agree); down for what one sees from below
    const acc = new Float32Array(N * 3); for (let i = 0; i < ti.length; i += 3) {
      const p = ti[i], q = ti[i + 1], r = ti[i + 2], ux = tx[q] - tx[p], uy = ty[q] - ty[p], uz = tz[q] - tz[p], wx = tx[r] - tx[p], wy = ty[r] - ty[p], wz = tz[r] - tz[p]; let nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx; const g = ny < 0 !== !!tf[p] ? -1 : 1; nx *= g; ny *= g; nz *= g;
      for (const c of [p, q, r]) { acc[c * 3] += nx; acc[c * 3 + 1] += ny; acc[c * 3 + 2] += nz; } if (g < 0) { ti[i + 1] = r; ti[i + 2] = q; }
    }
    for (let i = 0; i < N; i++) { const l = 127 / (Math.hypot(acc[i * 3], acc[i * 3 + 1], acc[i * 3 + 2]) || 1), w = (tv + i) * 4; nor[w] = acc[i * 3] * l; nor[w + 1] = acc[i * 3 + 1] * l; nor[w + 2] = acc[i * 3 + 2] * l; }
    const sv = v; for (let i = 0; i < s.signs; i++) {
      const q = i * 21, col = Array.from(sg.subarray(q + 14, q + 21)), id = col.map((c) => c.toFixed(3)).join(); let e = key.get(id); if (e === undefined) { e = extra.length; key.set(id, e); extra.push(col); }
      for (let c = 0; c < 4; c++) { const r = c === 1 || c === 2, up = c > 1; put(sg[q + (r ? 2 : 0)], sg[q + (up ? 5 : 4)], sg[q + (r ? 3 : 1)]); nor[v * 4] = sg[q + 11] * 127; nor[v * 4 + 2] = sg[q + 12] * 127; nor[v * 4 + 3] = PART.sign; a[v * 4] = sg[q + (r ? 8 : 6)] * 65535; a[v * 4 + 1] = sg[q + (up ? 7 : 9)] * 65535; rows[v] = head.rows + e; a[v * 4 + 2] = sg[q + 13] * 65535; v++; }
    }
    const quad = (w: number) => { const p = w * 3, ux = pos[p + 3] - pos[p], uz = pos[p + 5] - pos[p + 2], nx = nor[w * 4], nz = nor[w * 4 + 2]; const f = -uz * nx + ux * nz > 0; all[k++] = w; all[k++] = f ? w + 1 : w + 2; all[k++] = f ? w + 2 : w + 1; all[k++] = w; all[k++] = f ? w + 2 : w + 3; all[k++] = f ? w + 3 : w + 2; };
    s.cells.forEach(([cx, cz, w0, w1, t0, t1, s0, s1]) => {
      const start = k; for (let i = w0; i < w1; i++) quad(wv + i * 4); for (let i = t0 * 3; i < t1 * 3; i++) all[k++] = tv + ti[i]; for (let i = s0; i < s1; i++) quad(sv + i * 4);
      if (near) { const at = (c: any) => c.cx === cx && c.cz === cz, c = chunks.find((c) => c.reach !== undefined && at(c)) ?? chunks.find(at); if (c) c.near = { start, count: k - start }; return; }
      const c = { x0: 1e9, y0: 1e9, z0: 1e9, x1: -1e9, y1: -1e9, z1: -1e9, start, count: k - start, cx, cz, reach: set ? tier(950, 1e5) : undefined } as Chunk; for (let i = start; i < k; i++) { const p = all[i] * 3; c.x0 = Math.min(c.x0, pos[p]); c.x1 = Math.max(c.x1, pos[p]); c.y0 = Math.min(c.y0, pos[p + 1]); c.y1 = Math.max(c.y1, pos[p + 1]); c.z0 = Math.min(c.z0, pos[p + 2]); c.z1 = Math.max(c.z1, pos[p + 2]); } chunks.push(c);
    });
  });
  // the rows of facts, eight texels each; the colours of the boards follow
  const T = 8, P = cut(Float32Array, head.rows * head.stride), count = head.rows + extra.length, w = 128, h = Math.ceil((count * T) / w), data = new Float32Array(w * h * 4); data.set(P); extra.forEach((c, i) => data.set(c, (head.rows + i) * T * 4));
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', packHouse(pos, nor, rows)); geo.setAttribute('normal', new THREE.BufferAttribute(new Uint8Array(nor.buffer), 4, true)); geo.setAttribute('fa', new THREE.BufferAttribute(a, 4, true)); geo.userData.at = pointsOf(geo); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5); void city;
  const table = new THREE.DataTexture(data, w, h, THREE.RGBAFormat, THREE.FloatType); table.needsUpdate = true;
  return { geo, set: new Chunks(geo, all, chunks, tier(3300, 1e5), tier(230, 620), 0, tier<[number, number]>([7, 4], [8, 5])), table };
}
export function hit(xz: number[], x: number, z: number) { let c = false; const m = xz.length / 2; for (let i = 0, j = m - 1; i < m; j = i++) { const zi = xz[i * 2 + 1], zj = xz[j * 2 + 1]; if (zi > z !== zj > z && x < ((xz[j * 2] - xz[i * 2]) * (z - zi)) / (zj - zi) + xz[i * 2]) c = !c; } return c; }
