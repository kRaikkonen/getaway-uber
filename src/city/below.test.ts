// @ts-nocheck (Node types are not installed)
// Finer ground and ways below the street, on a small made-up city.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { CityData } from './cityQuery.ts';
import { refine } from './below.ts';
import type { Sheet, Way } from './below.ts';

const W = 64, H2 = W / 2;                                                          // 64 m square, all of it street, 10 m up
function plain(): CityData {
  const h = new Uint16Array(H2 * H2).fill(1000), sdf = new Int8Array(W * W).fill(100), surf = new Uint8Array(W * W).fill(1), parts: [string, ArrayBufferView][] = [['height', h], ['ringXZ', new Float32Array(0)], ['ringOff', new Uint32Array([0])], ['posts', new Float32Array(0)], ['sdf', sdf], ['surf', surf]];
  const bin: Record<string, number[]> = {}, buf = new Uint8Array(1 << 15); let o = 0; for (const [n, a] of parts) { bin[n] = [o, (a as any).length]; buf.set(new Uint8Array(a.buffer, a.byteOffset, a.byteLength), o); o += (a.byteLength + 7) & ~7; }
  return new CityData({ bounds: { x0: 0, z0: 0, x1: W, z1: W }, fields: { x0: 0, z0: 0, w2: H2, h2: H2, w1: W, h1: W }, kerb: 0.15, heightScale: 0.01, bin, graph: { nodes: [], edges: [] }, pois: [], lots: [], spawns: [] }, buf.buffer);
}
/** a court 3 m deep right of x = 24 in one tile */
const court = () => { const c = plain(), t = new Int16Array(33 * 33); for (let j = 0; j < 33; j++) for (let i = 0; i < 33; i++) t[j * 33 + i] = i > 0 && i < 32 && j > 0 && j < 32 && i > 16 ? 700 : 1000; c.addGround({ cell: 16, tiles: [[1, 1]], walls: [{ p: [[24.25, 17], [24.25, 31]], hi: [10, 10], lo: [7, 7], w: 0.5 }] }, t.buffer, null); return c; };
const ramp: Way = { name: 'ramp', open: [[20, 20], [26, 20], [26, 44], [20, 44]], floor: [{ poly: [[20, 4], [26, 4], [26, 44], [20, 44]], line: [[23, 44, 10], [23, 20, 6.5], [23, 4, 6.5]] }], walls: [[[20, 44], [20, 4], [26, 4], [26, 44]]], roof: [{ poly: [[20, 4], [26, 4], [26, 20], [20, 20]], y: 9 }] };
const g = () => ({ y: 0, nx: 0, ny: 1, nz: 0, surface: 0 }) as any, hits = () => Array.from({ length: 4 }, () => ({ nx: 0, nz: 0, depth: 0, x: 0, z: 0 }));

test('a wall keeps both levels, the ground beside it is level, and the wall stops a car', () => {
  const c = court(); assert.ok(Math.abs(c.base(23, 24) - 10) < 0.01); assert.ok(Math.abs(c.base(25.2, 24) - 7) < 0.01); assert.equal(c.shift(4, 4), 0); assert.ok(Math.abs(c.shift(26, 24) + 3) < 0.01);
  const a = c.ground(23.6, 24, 10, g()), b = c.ground(25.0, 24, 7, g()); assert.ok(a.ny > 0.999 && b.ny > 0.999, `${a.ny} ${b.ny}`); assert.ok(c.collide(23.2, 24, 0, 2.2, 0.95, hits()) > 0); assert.equal(c.collide(21.5, 24, 0, 2.2, 0.95, hits()), 0);
});
test('one drives down a ramp, stays below under the street, and the street above is as before', () => {
  const c = plain(); c.addGround(null, null, [ramp]); let y = 10; for (let z = 46; z > 6; z -= 0.25) { const o = c.ground(23, z, y + 0.3, g()); assert.ok(Math.abs(o.y - y) < 0.12, `z ${z}: ${y} -> ${o.y}`); y = o.y; } assert.ok(Math.abs(y - 6.5) < 0.01);
  assert.ok(Math.abs(c.ground(23, 10, 10.3, g()).y - 10) < 0.02); assert.ok(c.isBelow(23, 6.6, 10)); assert.ok(!c.isBelow(23, 10, 10)); assert.ok(!c.blocked(20, 10, 1), 'the walls below are nothing to the street');
  assert.equal(c.collide(21, 10, 0, 2.2, 0.95, hits()), 0); c.underground = true; assert.ok(c.collide(20.5, 10, 0, 2.2, 0.95, hits()) > 0); c.underground = false; assert.equal(c.below!.ceiling(23, 10), 9); assert.equal(c.below!.ceiling(23, 30), 1e9);
});
test('the mesh follows a step, leaves a hole open and has no cracks', () => {
  const sheet = () => { const pos: number[] = [], index: number[] = []; for (let j = 0; j <= 4; j++) for (let i = 0; i <= 4; i++) pos.push(i * 16, 10, j * 16); for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const a = j * 5 + i; index.push(a, a + 5, a + 1, a + 1, a + 5, a + 6); } const n = pos.length / 3; return { pos: Float32Array.from(pos), uv: new Float32Array(n * 2), nor: new Int8Array(n * 4), mat: new Uint8Array(n * 4).fill(5), u: new Int16Array(n), index: Uint32Array.from(index), chunks: [[0, 0, 0, index.length]] as [number, number, number, number][] }; };
  const area = (s: Sheet, on?: (x: number, z: number) => boolean) => { let a = 0; for (let i = 0; i < s.index.length; i += 3) { const [p, q, r] = [0, 1, 2].map((k) => s.index[i + k] * 3), P = s.pos; if (on && !on((P[p] + P[q] + P[r]) / 3, (P[p + 2] + P[q + 2] + P[r + 2]) / 3)) continue; a += Math.abs((P[q] - P[p]) * (P[r + 2] - P[p + 2]) - (P[r] - P[p]) * (P[q + 2] - P[p + 2])) / 2; } return a; };
  const open = (s: Sheet) => { const e = new Map<string, number>(); for (let i = 0; i < s.index.length; i += 3) for (let k = 0; k < 3; k++) { const a = s.index[i + k], b = s.index[i + ((k + 1) % 3)], id = a < b ? `${a},${b}` : `${b},${a}`; e.set(id, (e.get(id) ?? 0) + 1); } let n = 0; for (const [id, k] of e) if (k === 1) { const [a, b] = id.split(',').map((v) => +v * 3), P = s.pos, rim = (v: number) => v === 0 || v === 64; if (!(rim(P[a]) && P[a] === P[b]) && !(rim(P[a + 2]) && P[a + 2] === P[b + 2])) n++; } return n; };
  const c = court(), s = refine(c, sheet()); assert.ok(Math.abs(area(s) - 4096) < 0.01); assert.equal(open(s), 0, 'edges without a neighbour'); let worst = 0; for (let i = 0; i < s.pos.length; i += 3) worst = Math.max(worst, Math.abs(s.pos[i + 1] - c.base(s.pos[i], s.pos[i + 2]))); assert.ok(worst < 0.02, `${worst}`); assert.ok(s.index.length / 3 < 9000, `${s.index.length / 3} triangles`);
  const d = plain(); d.addGround(null, null, [ramp]); const t = refine(d, sheet()), hole = 4096 - area(t); assert.ok(Math.abs(hole - 144) < 4, `the hole is ${hole} m2`);
});
