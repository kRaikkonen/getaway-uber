// @ts-nocheck (Node types are not installed)
// node --experimental-transform-types src/game/tools/detours.ts [folder with city.json and city.bin]
// How long the router's ways are against the crow's, and whether the long ones are the town's fault (no shorter way exists) or the router's.
import fs from 'node:fs'; import zlib from 'node:zlib';
import { CityData } from '../../city/cityQuery.ts'; import { Rng } from '../../core/math.ts'; import { RACER, Router } from '../ai/astar.ts'; import { newLoc, Path, RoadNet } from '../ai/roadnet.ts'; import { shortest } from './shortest.ts';
const dir = process.argv[2] ?? 'public/city', raw = zlib.gunzipSync(fs.readFileSync(`${dir}/city.bin`)), city = new CityData(JSON.parse(fs.readFileSync(`${dir}/city.json`, 'utf8')), raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength));
const net = new RoadNet(city.graph), R = new Router(net), p = new Path(net), rng = new Rng(5), a = newLoc(), b = newLoc(), q = city.bounds;
const L = []; let ms = 0;
for (let i = 0; i < 400; i++) { net.locate(rng.range(q.x0, q.x1), rng.range(q.z0, q.z1), a, 0, 0, 1); net.locate(rng.range(q.x0, q.x1), rng.range(q.z0, q.z1), b, 0, 0, 1); const t = performance.now(), ok = R.route(p, a, 0, 0, b, RACER); ms += performance.now() - t; const crow = Math.abs(a.x - b.x) + Math.abs(a.z - b.z); if (!ok) console.log('no way', a, b); if (crow > 300) { const s = shortest(city.graph, a, b); L.push({ crow, way: p.left(), s, town: s / crow, router: p.left() / s, a: [a.x, a.z].map(Math.round), b: [b.x, b.z].map(Math.round) }); } }
const at = (k, f) => { const v = L.map((l) => l[k]).sort((x, y) => x - y); return +v[Math.min(v.length - 1, Math.floor(v.length * f))].toFixed(2); };
console.log(L.length, 'ways,', (ms / 400).toFixed(2), 'ms each'); for (const k of ['town', 'router']) console.log(k, 'median', at(k, 0.5), '95 %', at(k, 0.95), '99 %', at(k, 0.99), 'worst', at(k, 1));
for (const l of L.sort((x, y) => y.way / y.crow - x.way / x.crow).slice(0, 5)) console.log((l.way / l.crow).toFixed(2), 'town', l.town.toFixed(2), 'router', l.router.toFixed(2), l.a, '->', l.b, Math.round(l.way), 'm');
for (const l of L.sort((x, y) => y.router - x.router).slice(0, 4)) console.log('router', l.router.toFixed(2), l.a, '->', l.b, Math.round(l.way), 'm against', Math.round(l.s));
