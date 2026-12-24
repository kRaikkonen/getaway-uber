// The valley and the Wasatch: rings of real heights under the satellite photo, snow on them (tools/city/ridge.py; finer on desktops). One draw call.
import * as THREE from 'three/webgpu';
import { Fn, attribute, float, max, mix, normalize, positionWorld, smoothstep, texture, transformNormalToView, varying, vec3 } from 'three/tsl';
import { U } from '../render/kit';
import type { CityData } from './cityQuery';
import { Chunk, Chunks } from './chunks';
import { noise2 } from './tsl';

const f: any = float, v3: any = vec3, tx: any = texture;
/** The file: a header with the directions and rings, then the heights in decimetres, row by row as differences. */
function points(bin: ArrayBuffer, F: { x0: number; z0: number; w1: number; h1: number }) {
  const len = new DataView(bin).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(bin, 4, len))) as { m: number; rows: number; off: number[]; th: number[]; cx: number; cz: number }, { m, rows } = H, d = new Uint16Array(bin.slice(4 + len)), pos = new Float32Array(m * rows * 3), x1 = F.x0 + F.w1, z1 = F.z0 + F.h1;
  for (let i = 0; i < m; i++) {
    const dx = Math.sin(H.th[i]), dz = -Math.cos(H.th[i]), edge = Math.min((dx > 0 ? x1 - H.cx : F.x0 - H.cx) / (dx || 1e-9), (dz > 0 ? z1 - H.cz : F.z0 - H.cz) / (dz || 1e-9));
    for (let j = 0, y = 0; j < rows; j++) { const k = j * m + i, r = edge + H.off[j]; y = (y + d[k]) & 65535; pos[k * 3] = H.cx + dx * r; pos[k * 3 + 1] = y / 10 - 200; pos[k * 3 + 2] = H.cz + dz * r; }
  }
  return { m, rows, pos, off: H.off };
}
export function farLand(bin: ArrayBuffer, photo: THREE.Texture, slopes: THREE.Texture, city: CityData) {
  // under the city a coarse floor, for the distance at which its streets are no longer drawn
  const F = city.json.fields, gw = Math.ceil(F.w1 / 60) + 1, gh = Math.ceil(F.h1 / 60) + 1, { m, rows, pos: rim, off } = points(bin, F), n0 = m * rows, pos = new Float32Array((n0 + gw * gh) * 3), uv = new Float32Array((n0 + gw * gh) * 2), ix = new Uint32Array((m - 1) * (rows - 1) * 6 + (gw - 1) * (gh - 1) * 6); let o = 0; pos.set(rim);
  for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) { const k = n0 + j * gw + i, x = Math.min(F.x0 + i * 60, F.x0 + F.w1), z = Math.min(F.z0 + j * 60, F.z0 + F.h1); pos[k * 3] = x; const low = (city.json.hollows ?? []).reduce((y: number, h: number[]) => (x > h[0] - 60 && x < h[2] + 60 && z > h[1] - 60 && z < h[3] + 60 ? Math.min(y, h[4]) : y), 1e9); pos[k * 3 + 1] = Math.min(city.base(x, z), low, city.lowest(x - 60, z - 60, x + 60, z + 60)) - 3.5; pos[k * 3 + 2] = z; uv[k * 2] = i / gw; }
  for (let j = 0; j < rows; j++) for (let i = 0; i < m; i++) { uv[(j * m + i) * 2] = i / (m - 1); uv[(j * m + i) * 2 + 1] = j / (rows - 1); }
  const chunks: Chunk[] = [], S = 16;                       // sixteen sectors, those in view are drawn
  for (let s = 0; s < S; s++) {
    const c: Chunk = { x0: 1e9, y0: 1e9, z0: 1e9, x1: -1e9, y1: -1e9, z1: -1e9, start: o, count: 0 }, i0 = Math.floor((s * (m - 1)) / S), i1 = Math.floor(((s + 1) * (m - 1)) / S);
    for (let j = 0; j < rows; j++) for (let i = i0; i <= i1; i++) { const p = (j * m + i) * 3; c.x0 = Math.min(c.x0, pos[p]); c.x1 = Math.max(c.x1, pos[p]); c.y0 = Math.min(c.y0, pos[p + 1]); c.y1 = Math.max(c.y1, pos[p + 1]); c.z0 = Math.min(c.z0, pos[p + 2]); c.z1 = Math.max(c.z1, pos[p + 2]); if (j === rows - 1 || i === i1) continue; const a = j * m + i, b = a + m; ix[o++] = a; ix[o++] = a + 1; ix[o++] = b; ix[o++] = a + 1; ix[o++] = b + 1; ix[o++] = b; }
    c.count = o - c.start; chunks.push(c);
  }
  { const start = o; for (let j = 0; j < gh - 1; j++) for (let i = 0; i < gw - 1; i++) { const a = n0 + j * gw + i, b = a + gw; ix[o++] = a; ix[o++] = a + 1; ix[o++] = b; ix[o++] = a + 1; ix[o++] = b + 1; ix[o++] = b; } chunks.push({ x0: F.x0, y0: 0, z0: F.z0, x1: F.x0 + F.w1, y1: 180, z1: F.z0 + F.h1, start, count: o - start }); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('fuv2', new THREE.BufferAttribute(uv, 2)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  const share = (d: number) => { let j = 0; while (j < rows - 2 && off[j + 1] < d) j++; return (j + (d - off[j]) / (off[j + 1] - off[j])) / (rows - 1); };
  const mat = new THREE.MeshStandardNodeMaterial(); mat.side = THREE.DoubleSide; const q: any = varying(attribute('fuv2', 'vec2'), 'farUv'), s: any = tx(slopes, q);
  mat.colorNode = Fn(() => {
    const p: any = positionWorld, c: any = tx(photo, q).xyz.toVar(), near: any = smoothstep(share(1700), share(48), q.y), grain: any = noise2(p.xz.div(5)).mul(0.5).add(noise2(p.xz.div(1.3)).mul(0.3)).add(0.6);   // close by the photo is only colour
    c.mulAssign(mix(f(1), grain, near)); c.assign(mix(c, v3(0.10, 0.092, 0.06).mul(grain), near.mul(0.45)));
    c.mulAssign(mix(v3(0.74, 0.7, 0.92), v3(0.8, 0.95, 1.22), smoothstep(0.22, 0.6, c.y)));   // photographed from the city snow is white to blue and the brush violet, though the sun on them is as warm as in the street
    return c.mul(s.z.mul(0.6).add(0.6)).mul(mix(f(1), f(0.6), (U.wet as any).mul(near)));
  })();
  const nx: any = s.x.mul(2).sub(1), nz: any = s.y.mul(2).sub(1); mat.normalNode = transformNormalToView(normalize(v3(nx, max(f(1).sub(nx.mul(nx)).sub(nz.mul(nz)), 0.05).sqrt(), nz))); mat.roughnessNode = f(0.97) as any;
  const set = new Chunks(g, ix, chunks, 1e6, 0, 0, [2, 0]), mesh = set.mesh(mat, 'far'); mesh.receiveShadow = false; return { mesh, set };
}
