// The baked cars (tools/vehicle/build.mjs) as three geometries. Car frame: metres, nose at -z, +x right, on the ground.
import * as THREE from 'three/webgpu';
import { squash } from '../render/upload';
import type { CarModel } from '../core/types';
export type Body = CarModel | 'suv';
interface Part { v: number; i: number }
interface Pack { q: number; bytes: number; meshes: Record<string, Part> }
export interface CarInfo {
  pivots: [number, number, number][]; radius: number; tyreW: number; box: [number[], number[]]; tips: number[][]; atlas: [number, number];
  lamps: { low: number[]; high: number[]; rear: number[]; bar?: number[] }; lod0: Pack; lod1: Pack;
}
export interface Mesh { pos: Int16Array; nrm: Int16Array; uv: Uint16Array; col: Uint8Array; par: Uint8Array; idx: Uint32Array }
/** What the materials switch on (par.z). */
export const K = { solid: 0, paint: 1, lampF: 2, lampR: 3, tyre: 4, window: 5, lens: 6, redlens: 7, interior: 8, disc: 9, chrome: 10, rim: 11, bar: 12, plate: 13 } as const;

// files added to public/ after the dev server started are only served under /public
const base = (import.meta as any).env?.DEV ? '/public/vehicle/' : '/vehicle/';
export const asset = (f: string) => base + f;
let index: Promise<Record<Body, CarInfo>> | null = null;
export const carIndex = () => (index ??= fetch(asset('cars.json')).then((r) => r.json()));

async function gunzip(url: string): Promise<ArrayBuffer> {
  for (let k = 0; ; k++) {
    try { const r = await fetch(url); if (!r.ok || !r.body) throw new Error(`${url}: ${r.status}`); return await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); } catch (e) { if (k > 1) throw e; await new Promise((r) => setTimeout(r, 400)); }
  }
}
function decode(buf: ArrayBuffer, pack: Pack): Record<string, Mesh> {
  const b = new Uint8Array(buf); let o = 0; const out: Record<string, Mesh> = {};
  const i16 = (n: number, s: number) => { const a = new Int16Array(n * s), hi = o, lo = o + n * s; for (let c = 0; c < s; c++) { let q = 0; for (let i = 0; i < n; i++) { const z = (b[hi + c * n + i] << 8) | b[lo + c * n + i]; q = ((q + ((z >> 1) ^ -(z & 1))) << 16) >> 16; a[i * s + c] = q; } } o += 2 * n * s; return a; };
  const u8 = (n: number, s: number) => { const a = new Uint8Array(n * s); for (let c = 0; c < s; c++) { let q = 0; for (let i = 0; i < n; i++) { q = (q + b[o + c * n + i]) & 255; a[i * s + c] = q; } } o += n * s; return a; };
  for (const k in pack.meshes) {
    const { v, i } = pack.meshes[k], pos = i16(v, 3), nrm = i16(v, 3), uv = new Uint16Array(i16(v, 2).buffer), col = u8(v, 4), par = u8(v, 4), idx = new Uint32Array(i); let next = 0;
    for (let t = 0; t < i; t++) { const d = b[o + t] | (b[o + i + t] << 8) | (b[o + 2 * i + t] << 16); idx[t] = next - d; if (!d) next++; } o += 3 * i; out[k] = { pos, nrm, uv, col, par, idx };
  }
  return out;
}
const cache = new Map<string, Promise<Record<string, Mesh>>>();
export async function carMeshes(m: Body, lod: 0 | 1): Promise<Record<string, Mesh>> {
  const k = `${m}.${lod}`, info = (await carIndex())[m]; let p = cache.get(k); if (!p) { p = gunzip(asset(`${k}.binz`)).then((b) => decode(b, lod ? info.lod1 : info.lod0)); if (lod) cache.set(k, p); } return p;
}
/** Pictures that lose nothing one can see as ASTC (over 44 dB, tools/astc); the small colourful ones stay as they are. */
const PLAIN = /^(altima|mazda3|s3|s4|suv|a3rally\.paint)\.webp$/;
const texLoader = new THREE.TextureLoader(), texes = new Map<string, Promise<THREE.Texture>>();
export function carTexture(f: string): Promise<THREE.Texture> {
  let t = texes.get(f); if (!t) { const get = (n: number): Promise<THREE.Texture> => texLoader.loadAsync(asset(f)).catch((e) => { if (n <= 0) throw new Error(`${f}: ${e?.message ?? 'not loaded'}`); return new Promise((r) => setTimeout(r, 2400 / n)).then(() => get(n - 1)); }); t = get(4); t.catch(() => texes.delete(f)); t = t.then((x) => { x.colorSpace = THREE.SRGBColorSpace; x.flipY = false; x.anisotropy = 8; if (PLAIN.test(f)) squash(x, f === 'altima.webp' || f === 'mazda3.webp'); x.needsUpdate = true; return x; }); texes.set(f, t); } return t;
}
export function dropTexture(f: string) { const t = texes.get(f); texes.delete(f); void t?.then((x) => x.dispose()); }

/** Joins meshes into one vertex buffer; own: already in the assembled scale (policeGear); part: 0 the body, 1..4 a wheel (FL FR RL RR: turned by its axle), 5..8 a caliper. mirror: the right side. */
export const GROW = 1.1;   // room around the car for what gets bolted on: every assembled mesh is stored in metres / (pack.q * GROW)
export function assemble(list: { m: Mesh | undefined; part: number; mirror?: boolean; own?: boolean }[], pack: Pack, info: CarInfo) {
  const L = list.filter((x) => x.m) as { m: Mesh; part: number; mirror?: boolean; own?: boolean }[], n = L.reduce((s, x) => s + x.m.pos.length / 3, 0), ni = L.reduce((s, x) => s + x.m.idx.length, 0);
  const pos = new Int16Array(n * 4), nrm = new Int16Array(n * 4), uv = new Uint16Array(n * 2), col = new Uint8Array(n * 4), par = new Uint8Array(n * 4), idx = n > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v0 = 0, i0 = 0;
  for (const { m, part, mirror, own } of L) {
    const c = m.pos.length / 3, s = mirror ? -1 : 1, S = own ? 1 : 1 / GROW;
    for (let i = 0; i < c; i++) { const a = 4 * (v0 + i); pos[a] = Math.round(s * m.pos[3 * i] * S); pos[a + 1] = Math.round(m.pos[3 * i + 1] * S); pos[a + 2] = Math.round(m.pos[3 * i + 2] * S); nrm[a] = s * m.nrm[3 * i] * 16; nrm[a + 1] = m.nrm[3 * i + 1] * 16; nrm[a + 2] = m.nrm[3 * i + 2] * 16; }
    uv.set(m.uv, 2 * v0); col.set(m.col, 4 * v0); par.set(m.par, 4 * v0); for (let i = 0; i < c; i++) par[4 * (v0 + i) + 3] = part;
    for (let t = 0; t < m.idx.length; t += 3) { idx[i0 + t] = m.idx[t] + v0; idx[i0 + t + 1] = m.idx[t + (mirror ? 2 : 1)] + v0; idx[i0 + t + 2] = m.idx[t + (mirror ? 1 : 2)] + v0; }
    v0 += c; i0 += m.idx.length;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 4, true)); g.setAttribute('normal', new THREE.BufferAttribute(nrm, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true)); g.setAttribute('col', new THREE.BufferAttribute(col, 4, true)); g.setAttribute('par', new THREE.BufferAttribute(par, 4, true));
  g.setIndex(new THREE.BufferAttribute(idx, 1)); const b = info.box, c = new THREE.Vector3((b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2, (b[0][2] + b[1][2]) / 2); g.boundingSphere = new THREE.Sphere(c, c.distanceTo(new THREE.Vector3(...(b[1] as [number, number, number]))) + 0.4);
  g.boundingBox = new THREE.Box3(new THREE.Vector3(...(b[0] as [number, number, number])), new THREE.Vector3(...(b[1] as [number, number, number]))); return g;
}
export const wheelParts = (w: Mesh, f: Mesh | undefined, r: Mesh | undefined) => [
  { m: w, part: 1 }, { m: w, part: 2, mirror: true }, { m: w, part: 3 }, { m: w, part: 4, mirror: true }, { m: f, part: 5 }, { m: f, part: 6, mirror: true }, { m: r, part: 7 }, { m: r, part: 8, mirror: true },
];
