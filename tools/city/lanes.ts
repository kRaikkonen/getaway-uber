// @ts-nocheck   Where the game's own cars drive (both ways, inner and outer lane, every 1.5 m), for tools/city/solids_fit.py: no new solid may stand there.
// node --no-warnings --experimental-transform-types tools/city/lanes.ts  ->  tools/city/.cache/drawn/lanes.f32 (x, z)
import fs from 'node:fs'; import zlib from 'node:zlib';
import { CityData } from '../../src/city/cityQuery.ts'; import { RoadNet } from '../../src/game/ai/roadnet.ts'; import { laneOf } from '../../src/game/ai/traffic.ts';
const dir = new URL('../../public/city/', import.meta.url), raw = zlib.gunzipSync(fs.readFileSync(new URL('city.bin', dir))), c = new CityData(JSON.parse(fs.readFileSync(new URL('city.json', dir), 'utf8')), raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength));
const net = new RoadNet(c.graph), w = { net, city: c }, pt = { x: 0, z: 0, dx: 0, dz: 0 }, out = [];
c.graph.edges.forEach((e) => { for (const back of e.oneway ? [0] : [0, 1]) for (const inner of [true, false]) { const de = e.id * 2 + back, o = laneOf(w, de, inner); for (let s = 0; s <= e.len; s += 1.5) { net.at(de, s, pt); out.push(pt.x - pt.dz * o, pt.z + pt.dx * o); } } });
fs.writeFileSync(new URL('./.cache/drawn/lanes.f32', import.meta.url), Buffer.from(Float32Array.from(out).buffer)); console.log(out.length / 2, 'points');
