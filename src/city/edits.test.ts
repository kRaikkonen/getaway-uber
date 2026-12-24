// @ts-nocheck
// People's changes to the map (edits.ts) on the real city: what is put down stops a car, what is taken away does not, and a file nobody can read harms nothing.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import zlib from 'node:zlib';
import { CityData } from './cityQuery.ts';
import { lampRows, lights, noEdits, readEdits, solidsOf, things, writeEdits } from './edits.ts';
import type { Row } from './dressing.ts';

const J = fs.readFileSync('public/city/city.json', 'utf8'), raw = zlib.gunzipSync(fs.readFileSync('public/city/city.bin')), load = () => new CityData(JSON.parse(J), raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer), posts = (c: CityData, x: number, z: number) => { let n = 0; for (let i = 0; i < c.posts.length; i += 3) if (Math.hypot(c.posts[i] - x, c.posts[i + 1] - z) < 0.3) n++; return n; };
test('the file in public/city can be read whole and written again as it is', () => { const s = fs.readFileSync('public/city/edits.json', 'utf8'), j = JSON.parse(s), e = readEdits(j); for (const k of ['things', 'trees', 'lamps', 'stops'] as const) assert.equal(e[k].length, j[k].length); for (const k of ['things', 'trees', 'lamps'] as const) assert.equal(e.hide[k].length, j.hide[k].length); assert.deepEqual(JSON.parse(writeEdits(e)), j); });
test('what cannot be read is left out', () => { assert.deepEqual(readEdits(null), noEdits()); const e = readEdits({ things: [{ kind: 'bed', p: [[1, 'x']] }, { kind: 'bench', p: [[1, 2]] }, 7], trees: [{ x: 1 }], lamps: 'no' }); assert.equal(e.things.length, 1); assert.equal(e.trees.length + e.lamps.length, 0); });
test('things put down are solid; the bake\'s own that are taken away are not', () => {
  const c = load(), was = c.posts.length, x = c.posts[0], z = c.posts[1], e = noEdits(); assert.equal(posts(c, x, z) > 0, true); e.hide.trees.push([x, z]); e.trees.push({ id: 'a', x: -1448, z: 153, s: 0, h: 9, r: 3, hue: 0.4, turn: 0 }); e.things.push({ id: 'b', kind: 'low_wall', p: [[-1460, 153], [-1452, 153]], size: [0.3, 0.9] }); c.lay(e);
  assert.equal(posts(c, x, z), 0); assert.equal(c.posts.length, was + 3); assert.equal(posts(c, -1448, 153), 1); assert.equal(solidsOf(e).rings.length, 1); const stop = c.pois.find((p) => p.kind === 'stop')!, d = load(), m = noEdits(); m.stops.push({ from: [stop.x, stop.z], to: [stop.x + 5, stop.z] }); d.lay(m); assert.equal(d.pois[stop.id].x, stop.x + 5);
});
test('rows and lamps', () => {
  const rows = [{ kind: 'bench', p: [[1, 2]] }, { kind: 'bench', p: [[5, 2]] }] as Row[], e = noEdits(); e.hide.things.push({ kind: 'bench', p: [[1, 2]] }); assert.deepEqual(things(rows, e), [rows[1]]);
  e.hide.lamps.push([10, 20, 0, 0]); e.lamps.push({ id: 'l', x: 30, z: 40, k: 1, turn: 0 }); const L = lampRows(Float32Array.from([10, 0, 20, 0, 0, 1, 0, 0]), e, () => 3); assert.deepEqual([...L].slice(0, 5), [30, 3, 40, 0, 1]);
  const q = lights([{ k: 'street', x: 10, z: 17.4 }, { k: 'shop', x: 10, z: 17.4 }], e, () => 3); assert.deepEqual(q.map((l) => l.k), ['shop', 'street']); assert.equal((q[1] as any).y, 7.6);
});
