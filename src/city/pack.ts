// Small vertices. What stands still for ever is kept on one grid for the whole city, 1 mm fine (24 to 48 bits a point instead of 96): one
// point is the same number wherever it occurs, so nothing can gape between two chunks. Everything here is written over the array it is made of.
import * as THREE from 'three/webgpu';
import { attribute, float, int, uint, uvec2, uvec4, vec2, vec3 } from 'three/tsl';

const f: any = float, u: any = uint, i: any = int;
/** 16 bits as the whole numbers they are. (three makes 32 bits of them on the GPU unless they are called normalized; back from 0 .. 1 they are exact.) */
const whole = (name: string, type: 'vec2' | 'vec4'): any => { const a: any = (attribute as any)(name, type).mul(65535).add(0.5); return type === 'vec2' ? uvec2(a) : uvec4(a); };
const X0 = -3072, Y0 = -64, Z0 = -2048;                                                        // the corner of the grid, metres: it reaches 8388, 524 and 4194 m from there
const odd = { n: 0 }, lim = (v: number, top: number) => { if (v >= 0 && v <= top) return v; if (!odd.n++) console.warn('[pack] a point outside the grid'); return v < 0 ? 0 : v > top ? top : 0; };

/** Points in metres (3 floats each) as 4 x 16 bits: the low halves of x, y, z, and what is left of them (7, 3 and 6 bits). */
export function packPoints(p: Float32Array): THREE.BufferAttribute {
  const n = p.length / 3, o = new Uint16Array(p.buffer, p.byteOffset, n * 4);
  for (let k = 0; k < n; k++) {
    const x = lim(Math.round(p[k * 3] * 1000) - X0 * 1000, 0x7fffff), y = lim(Math.round(p[k * 3 + 1] * 1000) - Y0 * 1000, 0x7ffff), z = lim(Math.round(p[k * 3 + 2] * 1000) - Z0 * 1000, 0x3fffff), q = k * 4;
    o[q] = x; o[q + 1] = y; o[q + 2] = z; o[q + 3] = (x >> 16) | ((z >> 16) << 7) | ((y >> 16) << 13);
  }
  return new THREE.BufferAttribute(o, 4, true);
}
/** The same in the shader, in metres. */
export const points = (): any => {
  const p: any = whole('position', 'vec4'), w: any = p.w, at = (low: any, high: any, o: number): any => f(i(low.add(high.mul(u(65536)))).sub(i(o * 1000))).mul(0.001);
  return vec3(at(p.x, w.bitAnd(u(127)), -X0), at(p.y, w.shiftRight(u(13)), -Y0), at(p.z, w.shiftRight(u(7)).bitAnd(u(63)), -Z0));
};

// ---- the ground's own coordinates: across in mm (-32 .. 426 m), along in steps of 5 mm (to 10 km); the high parts go where the normal has a byte to spare
const U0 = 32768;
export function packRoad(uv: Float32Array, nor: Int8Array): THREE.BufferAttribute {
  const n = uv.length / 2, o = new Uint16Array(uv.buffer, uv.byteOffset, n * 2);
  for (let k = 0; k < n; k++) { const a = lim(Math.round(uv[k * 2] * 1000) + U0, 0x6ffff), b = lim(Math.round(uv[k * 2 + 1] * 200), 0x1effff); o[k * 2] = a; o[k * 2 + 1] = b; nor[k * 4 + 3] = (a >> 16) * 32 + (b >> 16) - 127; }
  return new THREE.BufferAttribute(o, 2, true);
}
export const road = (): any => {
  const q: any = whole('guv', 'vec2'), h: any = u((attribute as any)('normal', 'vec4').w.mul(127).add(127.5));
  return vec2(f(i(q.x.add(h.shiftRight(u(5)).mul(u(65536)))).sub(i(U0))).mul(0.001), f(q.y.add(h.bitAnd(u(31)).mul(u(65536)))).mul(0.005));
};

// ---- the coordinates of the props: half millimetres up to some hundred metres, 16 mm beyond; pictures (0 .. 1) 32 times as fine
export const PICTURE = 32;
/** Two coordinates as 2 x 16 bits and a byte: 4 more bits of the first, 3 of the second, and which of the two steps. */
export function packUv(a: number, b: number, o: Uint16Array, k: number): number {
  a += 64; b += 64; const wide = !(a >= 0 && a < 511.9 && b >= 0 && b < 255.9); if (wide) { a = (a + 1984) / 32; b = (b + 1984) / 32; }
  const x = lim(Math.round(a * 2048), 0xfffff), y = lim(Math.round(b * 2048), 0x7ffff); o[k] = x; o[k + 1] = y; return (x >> 16) | ((y >> 16) << 4) | (wide ? 128 : 0);
}
export const propUv = (name: string, high: any): any => {
  const q: any = whole(name, 'vec2'), h: any = u(high.mul(255).add(0.5)), wide: any = h.greaterThan(u(127)), a: any = f(q.x.add(h.bitAnd(u(15)).mul(u(65536)))).div(2048), b: any = f(q.y.add(h.shiftRight(u(4)).bitAnd(u(7)).mul(u(65536)))).div(2048);
  return vec2(wide.select(a.mul(32).sub(2048), a.sub(64)), wide.select(b.mul(32).sub(2048), b.sub(64)));
};

// ---- the houses: whole centimetres (as they are measured), so a point leaves room for what it is part of and for its row of facts
const HX = -3072, HZ = -1638, HY = -60, NX = 12, NZ = 5, NP = 16;                                // 12 x 655 m, 5 x 655 m, 16 parts
/** Points in metres, normals with the part behind them (4 bytes, turned into bytes above nought with the row's low half) and rows. */
export function packHouse(p: Float32Array, nor: Int8Array, rows: Uint16Array): THREE.BufferAttribute {
  const n = p.length / 3, o = new Uint16Array(p.buffer, p.byteOffset, n * 4), b = new Uint8Array(nor.buffer, nor.byteOffset, n * 4);
  for (let k = 0; k < n; k++) {
    const x = lim(Math.round(p[k * 3] * 100) - HX * 100, NX * 65536 - 1), y = lim(Math.round(p[k * 3 + 1] * 100) - HY * 100, 65535), z = lim(Math.round(p[k * 3 + 2] * 100) - HZ * 100, NZ * 65536 - 1), q = k * 4, part = nor[q + 3], row = lim(rows[k], 68 * 256 - 1);
    o[q] = x; o[q + 1] = y; o[q + 2] = z; o[q + 3] = (x >> 16) + NX * ((z >> 16) + NZ * (part + NP * (row >> 8)));
    for (let c = 0; c < 3; c++) b[q + c] = nor[q + c] + 127; b[q + 3] = row;
  }
  return new THREE.BufferAttribute(o, 4, true);
}
/** In the shader: where (metres), the normal, the part, the row. */
export const house = (): { at: any; normal: any; part: any; row: any } => {
  const p: any = whole('position', 'vec4'), b: any = uvec4((attribute as any)('normal', 'vec4').mul(255).add(0.5)), w: any = p.w, cm = (low: any, high: any, o: number): any => f(i(low.add(high.mul(u(65536)))).add(i(o * 100))).mul(0.01);
  return { at: vec3(cm(p.x, w.mod(u(NX)), HX), cm(p.y, u(0), HY), cm(p.z, w.div(u(NX)).mod(u(NZ)), HZ)), normal: vec3(b.xyz).sub(127).div(127), part: f(w.div(u(NX * NZ)).mod(u(NP))), row: f(b.w.add(w.div(u(NX * NZ * NP)).mul(u(256)))) };
};
/** The houses' points in metres again, three floats each (for tools; only before the arrays are given to the GPU). */
export function houseAt(g: THREE.BufferGeometry): Float32Array {
  const a = g.attributes.position.array, n = a.length / 4, o = new Float32Array(n * 3);
  for (let k = 0; k < n; k++) { const w = a[k * 4 + 3]; o[k * 3] = (a[k * 4] + (w % NX) * 65536) * 0.01 + HX; o[k * 3 + 1] = a[k * 4 + 1] * 0.01 + HY; o[k * 3 + 2] = (a[k * 4 + 2] + (Math.floor(w / NX) % NZ) * 65536) * 0.01 + HZ; }
  return o;
}
