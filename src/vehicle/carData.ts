// The baked cars (tools/vehicle/build.mjs) as three geometries. Car frame: metres, nose at -z, +x right, on the ground.
import * as THREE from 'three/webgpu';
import { squash } from '../render/upload';
import { LITE } from '../core/quality';
import type { CarModel } from '../core/types';
import { K, type Mesh, type Pack } from './carDecode';
import { arrived, file, forget, meshesOf } from './carStore';
export type Body = CarModel;
export { K, type Mesh } from './carDecode';
export interface CarInfo {
  /** height of the bonnet over the front axle */ hood?: number;
  /** its own flashing lamps (police cars) */ flash?: { x: number; y: number; z: number; cell: number }[];
  pivots: [number, number, number][]; radius: number; tyreW: number; box: [number[], number[]]; tips: number[][]; atlas: [number, number];
  /** where the rear doors turn (left, right), and what the wide-body kits are fitted to */
  hinge?: number[][]; wide?: unknown;
  lamps: { low: number[]; high: number[]; rear: number[]; bar?: number[] }; lod0: Pack; lod1: Pack; /** all of the original, for a computer (in the scale of lod0) */ whole?: Pack;
}
// files added to public/ after the dev server started are only served under /public
const base = (import.meta as any).env?.DEV ? '/public/vehicle/' : '/vehicle/';
export const asset = (f: string) => base + f;
let index: Promise<Record<Body, CarInfo>> | null = null, known: Record<Body, CarInfo> | null = null;
export const carIndex = () => (index ??= fetch(asset('cars.json')).then((r) => r.json()).then((x) => (known = x)));

export const rimFile = (f: string, p: Pack) => meshesOf(asset('rims/' + f), p, null);
const cache = new Map<string, Promise<Record<string, Mesh>>>();
export async function carMeshes(m: Body, lod: 0 | 1): Promise<Record<string, Mesh>> {
  const info = (await carIndex())[m], whole = !lod && !LITE && info.whole, k = `${m}.${whole ? 'h' : lod}`; let p = cache.get(k); if (!p) { p = meshesOf(asset(`${k}.binz`), whole || (lod ? info.lod1 : info.lod0), info.atlas); if (lod) { cache.set(k, p); void p.then(() => forget(asset(`${k}.binz`)), () => cache.delete(k)); } } return p;
}
/** What a car seen near is made of: its meshes and its picture; and how much of the first is here, 0..1. */
export async function carFiles(m: Body): Promise<string[]> { const i = (await carIndex())[m]; return [asset(`${m}.${!LITE && i.whole ? 'h' : 0}.binz`), asset(`${m}.webp`)]; }
export function carArrived(m: Body): number { const i = known?.[m]; if (!i) return 0; const w = !LITE && i.whole; return Math.min(1, arrived(asset(`${m}.${w ? 'h' : 0}.binz`)) / (w || i.lod0).bytes); }
/** Pictures that lose nothing one can see as ASTC (over 44 dB, tools/astc); the small colourful ones stay as they are. */
const PLAIN = /^(altima|mazda3|s3|s4|a3rally\.paint)\.webp$/;
const texLoader = new THREE.TextureLoader(), texes = new Map<string, Promise<THREE.Texture>>();
export function carTexture(f: string): Promise<THREE.Texture> {
  let t = texes.get(f); if (!t) { const get = (n: number): Promise<THREE.Texture> => file(asset(f)).then((b) => { const u = URL.createObjectURL(new Blob([b], { type: 'image/webp' })); return texLoader.loadAsync(u).finally(() => URL.revokeObjectURL(u)); }).catch((e) => { if (n <= 0) throw new Error(`${f}: ${e?.message ?? 'not loaded'}`); return new Promise((r) => setTimeout(r, 2400 / n)).then(() => get(n - 1)); }); t = get(4); t.catch(() => texes.delete(f)); t = t.then((x) => { x.colorSpace = THREE.SRGBColorSpace; x.flipY = false; x.anisotropy = 8; if (PLAIN.test(f)) squash(x, f === 'altima.webp' || f === 'mazda3.webp'); x.needsUpdate = true; return x; }); texes.set(f, t); } return t;
}
/** Counted: the picture goes when the last car that holds it does. */
const holders = new Map<string, number>();
export function holdTexture(f: string) { holders.set(f, (holders.get(f) ?? 0) + 1); }
export function dropTexture(f: string) { const n = (holders.get(f) ?? 1) - 1; if (n > 0) { holders.set(f, n); return; } holders.delete(f); const t = texes.get(f); texes.delete(f); void t?.then((x) => x.dispose()); }

/** Joins meshes into one vertex buffer; own: already in the assembled scale (policeGear); part: 0 the body, 1..4 a wheel (FL FR RL RR: turned by its axle), 5..8 a caliper, 9 10 the rear doors (left, right). mirror: the right side. */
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
export const wheelParts = (w: Mesh, f: Mesh | undefined, r: Mesh | undefined, back: Mesh = w) => [
  { m: w, part: 1 }, { m: w, part: 2, mirror: true }, { m: back, part: 3 }, { m: back, part: 4, mirror: true }, { m: f, part: 5 }, { m: f, part: 6, mirror: true }, { m: r, part: 7 }, { m: r, part: 8, mirror: true },
];
