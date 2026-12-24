// @ts-nocheck (Node types are not installed)
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import zlib from 'node:zlib';
import { CityData } from './cityQuery.ts';
const dir = new URL('../../public/city/', import.meta.url);
const masts: number[][] = JSON.parse(fs.readFileSync(new URL('scene.json', dir), 'utf8')).furn.masts;      // they stand between the tracks, where no lane runs
const json = JSON.parse(fs.readFileSync(new URL('city.json', dir), 'utf8'));
const raw = zlib.gunzipSync(fs.readFileSync(new URL('city.bin', dir)));
const c = new CityData(json, raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer);
const contacts = () => Array.from({ length: 4 }, () => ({ nx: 0, nz: 0, depth: 0, x: 0, z: 0 }));
const B = c.bounds;
let seed = 7; const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) & 0x7fffffff) / 0x7fffffff);
const path = (from: number) => { const d = new Float64Array(c.graph.nodes.length).fill(Infinity); d[from] = 0; const q = [from]; while (q.length) { q.sort((a, b) => d[b] - d[a]); const u = q.pop()!; for (const e of c.graph.nodes[u].edges) { const E = c.graph.edges[e], v = E.a === u ? E.b : E.a; if (d[u] + E.len < d[v]) { d[v] = d[u] + E.len; q.push(v); } } } return d; };

test('graph: connected, sane, inside', () => {
  const { nodes, edges } = c.graph, d = path(0); assert.ok(nodes.length > 250 && edges.length > 400);
  for (const n of nodes) { assert.ok(Number.isFinite(d[n.id]), `node ${n.id} cut off`); assert.ok(n.x > B.x0 && n.x < B.x1 && n.z > B.z0 && n.z < B.z1); }
  let dead = 0; for (const n of nodes) if (n.edges.length === 1) dead++; assert.ok(dead < nodes.length * 0.11, `dead ends ${dead} of ${nodes.length}`);   // real cul-de-sacs, service lanes that end in yards, and long streets that leave the map (driven up to its edge)
  for (const e of edges) { const a = nodes[e.a], b = nodes[e.b], p = e.pts; assert.ok(Math.hypot(p[0] - a.x, p[1] - a.z) < 0.1 && Math.hypot(p[p.length - 2] - b.x, p[p.length - 1] - b.z) < 0.1, `edge ${e.id} ends`); assert.ok(e.len > 6 && e.width >= 5, `edge ${e.id} ${e.len} ${e.width}`); }
  assert.ok(edges.filter((e) => e.kind === 'alley').length > 25);
});
/** The platforms of the light rail are islands in the middle of the wide streets; the cars' lanes pass beside them. */
const platform = (x: number, z: number) => (c.json.platforms as number[][]).some((q) => { for (let i = 0; i < q.length; i += 2) if (Math.hypot(q[i] - x, q[i + 1] - z) < 1.5) return true; let on = false; for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2) if (q[i + 1] > z !== q[j + 1] > z && x < ((q[j] - q[i]) * (z - q[i + 1])) / (q[j + 1] - q[i + 1]) + q[i]) on = !on; return on; });
test('streets are free, asphalt and drive well', () => {
  let where = '', wl = '', worst = 0, worstC = 0, bad = 0, lat = 0;
  for (const e of c.graph.edges) {
    const p = e.pts; let s = 0;
    for (let i = 2; i < p.length; i += 2) {
      const L = Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]), tx = (p[i] - p[i - 2]) / L, tz = (p[i + 1] - p[i - 1]) / L;
      for (let u = 0; u < L; u += 4) {
        const x = p[i - 2] + tx * u, z = p[i - 1] + tz * u;
        if (c.blocked(x, z, 1.6)) { bad++; if (bad < 8) console.log('blocked', e.id, e.kind, x | 0, z | 0); }
        if (e.kind !== 'alley' && !platform(x, z)) assert.equal(c.surface(x, z), 1, `surface at ${x} ${z} edge ${e.id}`);
        const g = (c.base(x + tx * 3, z + tz * 3) - c.base(x - tx * 3, z - tz * 3)) / 6, k = Math.abs(c.base(x + tx * 4, z + tz * 4) + c.base(x - tx * 4, z - tz * 4) - 2 * c.base(x, z)) / 16;
        if (e.kind === 'alley') assert.ok(Math.abs(g) < 0.27); else if (Math.abs(g) > worst) { worst = Math.abs(g); where = `${e.id} ${e.kind} ${e.name} ${x | 0} ${z | 0}`; } if (k > worstC) worstC = k;
        if (e.kind !== 'alley' && s + u > 60 && s + u < e.len - 60) { const v = Math.abs(c.base(x - tz * 4, z + tx * 4) - c.base(x + tz * 4, z - tx * 4)) / 8; if (v > lat) { lat = v; wl = `${e.id} ${e.kind} ${x | 0} ${z | 0}`; } }
      }
      s += L;
    }
  }
  console.log('steepest', worst.toFixed(3), 'sharpest curve 1/m', worstC.toFixed(4), 'cross slope', lat.toFixed(3), wl, where);
  assert.equal(bad, 0); assert.ok(worst < 0.2); assert.ok(worstC < 0.02); assert.ok(lat < 0.09);
});
test('places: all there, reachable, spawns far from garages', () => {
  const n: Record<string, number> = {}; for (const p of c.pois) n[p.kind] = (n[p.kind] ?? 0) + 1;
  assert.deepEqual([n.garage, n.fuel, n.hide, n.paint, n.impound], [4, 5, 6, 2, 3]); assert.ok(n.breaker >= 8 && n.breaker <= 10); assert.ok(n.stop >= 60);
  for (const p of c.pois) {
    assert.ok(!c.blocked(p.x, p.z, p.kind === 'breaker' ? 0.3 : 1.7), `${p.kind} ${p.name} ${p.x} ${p.z} blocked`);
    const r = c.nearestRoad(p.x, p.z, 80); assert.ok(r, `${p.kind} ${p.name} no street`);
    if (p.kind === 'stop') { assert.equal(c.surface(p.x, p.z), 1, `${p.name} ${p.x} ${p.z} ${c.kerbDist(p.x, p.z)}`); continue; }
    if (p.kind === 'breaker') continue;
    // a car's width free all the way from the street
    const dx = p.x - r!.x, dz = p.z - r!.z, L = Math.hypot(dx, dz); for (let s = 0; s < L; s += 0.5) assert.ok(!c.blocked(r!.x + dx * s / L, r!.z + dz * s / L, 1.35), `${p.kind} ${p.name} way blocked at ${(r!.x + dx * s / L).toFixed(1)} ${(r!.z + dz * s / L).toFixed(1)}`);
  }
  assert.ok(c.spawns.length >= 8); for (const s of c.spawns) { assert.ok(!c.blocked(s.x, s.z, 2.6)); for (const p of c.pois) if (p.kind === 'garage') assert.ok(Math.hypot(p.x - s.x, p.z - s.z) > 300); }
});
test('kerb: six inches, gentle; raised crossings and lowered kerbs are felt', () => {
  const e = c.graph.edges.find((e) => e.name === 'State Street' && e.len > 150)!, p = e.pts, x = (p[0] + p[p.length - 2]) / 2, z = (p[1] + p[p.length - 1]) / 2; let max = 0;
  assert.ok(Math.abs(c.height(x, z) - c.base(x, z)) < 0.03); for (let s = 0; s < 20; s += 0.1) max = Math.max(max, (c.height(x + s + 0.1, z) - c.height(x + s, z)) / 0.1); assert.ok(max > 0.08 && max < 0.4, `ramp ${max}`);
  assert.ok(Math.abs(c.height(x + e.width / 2 + 2.5, z) - c.base(x + e.width / 2 + 2.5, z) - c.kerb) < 0.002); assert.ok(c.kerb >= 0.12 && c.kerb <= 0.16);
  const Q = c.bumps; let n = 0; for (let k = 0; k < Q.length; k += 9) { let top = 0, step = 0; for (let s = -Q[k + 4] - 0.5; s < Q[k + 4] + 0.5; s += 0.05) { const a = c.bump(Q[k] + Q[k + 2] * s, Q[k + 1] + Q[k + 3] * s), b = c.bump(Q[k] + Q[k + 2] * (s + 0.05), Q[k + 1] + Q[k + 3] * (s + 0.05)); top = Math.max(top, a); step = Math.max(step, Math.abs(b - a)); } assert.ok(top >= Q[k + 6] * 0.99 && top < 0.2, `bump ${top}`); assert.ok(step < 0.03, `bump step ${step}`); n++; }
  const D = c.dips; let low = 0; for (let k = 0; k < D.length; k += 6) { const h = c.height(D[k] + D[k + 2] * 0.45, D[k + 1] + D[k + 3] * 0.45) - c.base(D[k] + D[k + 2] * 0.45, D[k + 1] + D[k + 3] * 0.45); if (h < c.kerb * 0.55) low++; } console.log('bumps', n, 'lowered kerbs', low, 'of', D.length / 6); if (D.length) assert.ok(low > D.length / 6 * 0.95);
});
test('collide pushes out along the wall and settles', () => {
  const out = contacts(); let hits = 0, stuck = 0, wedged = 0;
  for (let t = 0; t < 20000; t++) {
    let x = B.x0 + 20 + rnd() * (B.x1 - B.x0 - 40), z = B.z0 + 20 + rnd() * (B.z1 - B.z0 - 40); if (c.blocked(x, z, 1.5)) continue; const h = rnd() * 6.283;
    let n = c.collide(x, z, h, 2.3, 0.95, out); if (!n) continue; hits++;
    for (let i = 0; i < n; i++) { assert.ok(Math.abs(Math.hypot(out[i].nx, out[i].nz) - 1) < 1e-4); assert.ok(out[i].depth > 0 && out[i].depth < 5, `depth ${out[i].depth}`); if (i) assert.ok(out[i].depth <= out[i - 1].depth + 1e-9); }
    for (let k = 0; k < 24 && n; k++) { x += out[0].nx * (out[0].depth + 0.002); z += out[0].nz * (out[0].depth + 0.002); n = c.collide(x, z, h, 2.3, 0.95, out); }
    if (n && out[0].depth > 0.05) {
      // between two walls closer than the box is wide or long there is no place to settle: pushed off one it stands in the other
      const ax = out[0].nx, az = out[0].nz, m = c.collide(x + ax * (out[0].depth + 0.002), z + az * (out[0].depth + 0.002), h, 2.3, 0.95, out); if (m && ax * out[0].nx + az * out[0].nz < -0.9) { wedged++; continue; }
      stuck++; if (stuck < 7) console.log('stuck', x.toFixed(1), z.toFixed(1), h.toFixed(2), JSON.stringify(out.slice(0, n))); }
  }
  console.log('hits', hits, 'wedged in gaps too narrow', wedged, 'stuck', stuck); assert.ok(stuck < hits * 0.01); assert.ok(wedged < hits * 0.06);
});
test('the border holds', () => { const o = contacts(); assert.ok(c.collide(B.x0 + 1, -565, Math.PI / 2, 2.3, 0.95, o) > 0); assert.ok(o[0].nx > 0.9); assert.ok(c.collide(-1545, B.z1 - 0.5, 0, 2.3, 0.95, o) > 0 && o[0].nz < -0.9); });
test('sight and speed', () => {
  let seen = 0; for (const e of c.graph.edges) { if (e.pts.length === 4 && e.len < 200 && !c.sightBlocked(e.pts[0], e.pts[1], e.pts[2], e.pts[3])) seen++; } assert.ok(seen > 200);
  const g = { y: 0, nx: 0, ny: 0, nz: 0, surface: 0 as any }, o = contacts(); const N = 20000, P = Array.from({ length: N }, () => [B.x0 + rnd() * (B.x1 - B.x0), B.z0 + rnd() * (B.z1 - B.z0)]);
  const time = (n: string, f: (x: number, z: number, i: number) => void) => { for (let i = 0; i < N; i++) f(P[i][0], P[i][1], i); let us = Infinity; for (let r = 0; r < 8; r++) { const t = performance.now(); for (let i = 0; i < N; i++) f(P[i][0], P[i][1], i); us = Math.min(us, (performance.now() - t) / N * 1000); }   /* the best of 8: other programs run beside */ console.log(n, us.toFixed(2), 'us'); assert.ok(us < 12, n); };
  time('ground', (x, z) => c.ground(x, z, 0, g)); time('collide', (x, z, i) => c.collide(x, z, i, 2.3, 0.95, o)); time('nearestRoad', (x, z) => c.nearestRoad(x, z)); time('sight 80 m', (x, z) => c.sightBlocked(x, z, x + 60, z + 50));
});
// ---- the solids against what is drawn (tools/city/solids_fit.py)
test('open ground is open: forecourts, canopies, arcades; the insides of houses are not', () => {
  for (const [x, z, what] of [[-113.6, 505.9, 'empty lot at 700 East'], [-1235.4, 174.4, 'under a canopy'], [-1794.2, -435, 'under the jutting hall on 100 South'], [-1517.7, -404.3, 'the arcade by Harmons'], [-1965.8, 131, 'under a porch']] as [number, number, string][]) assert.ok(!c.inSolid(x, z), what);
  for (const [x, z, what] of [[-1439, -390, 'Harmons'], [-1950, -382, 'the Marriott'], [2822, -811, 'the hospital'], [-1590, 210, 'the 324'], [-992, 448, 'Avia']] as [number, number, string][]) assert.ok(c.inSolid(x, z), what);
});
test('what is drawn stops a car: chained posts, fences, trunks', () => {
  const across = (x: number, z: number, dx: number, dz: number, what: string) => { let hit = false; const o = contacts(); c.forPlayer = true; for (let s = -3; s <= 3; s += 0.5) if (c.collide(x + dx * s, z + dz * s, Math.atan2(dx, -dz), 2.3, 0.95, o)) hit = true; c.forPlayer = false; assert.ok(hit, what); };
  across(2944.2, 325, 1, 0, 'iron fence on the campus');
  across(-1784, -211, 1, 0, 'chained posts along the tracks on Main Street'); across(-1774, 26, 1, 0, 'the other side of the tracks'); across(2556.7, 448.3, 0, 1, 'screen fence by the tracks'); across(-1655, -573, 0, 1, 'planted median on North Temple'); across(-1675, -332, 0, 1, 'railing in the middle of South Temple');
  const rows: { kind: string; p: number[][] }[] = JSON.parse(fs.readFileSync(new URL('dressing.json', dir), 'utf8')), low = rows.filter((r) => r.kind === 'low_wall'); assert.ok(low.length > 0);
  for (const r of low) for (let i = 1; i < r.p.length; i++) { const [a, b] = [r.p[i - 1], r.p[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); across((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (b[1] - a[1]) / l, (a[0] - b[0]) / l, 'garden wall'); }
  for (const r of rows.filter((r) => r.kind === 'cover')) assert.ok(!r.p.some((q) => c.inSolid(q[0], q[1] - 0.6) && c.inSolid(q[0], q[1] + 0.6)), 'lawn, soil and stones are flat');
  let n = 0, all = 0; const o = contacts(); for (const own of [false, true]) for (const m of masts) { c.forPlayer = own; if (c.collide(m[0], m[2], 0, 0.3, 0.3, o)) own ? all++ : n++; } c.forPlayer = false; console.log('masts of the tram wire', n, 'for the player', all, 'of', masts.length); assert.ok(all > masts.length * 0.95 && n < all);
  assert.ok(!c.blocked(-1655, -573, 1) && !c.inSolid(-1655, -573), 'the other cars take the middle of a street for their own');
});
test('an outline looked up by its rows is the same outline', () => {
  const inside = (r: number, x: number, z: number) => { let q = false; const a = c.ringOff[r], e = c.ringOff[r + 1], P = c.xz; for (let i = a, j = e - 1; i < e; j = i++) { const zi = P[i * 2 + 1], zj = P[j * 2 + 1]; if (zi > z !== zj > z && x < ((P[j * 2] - P[i * 2]) * (z - zi)) / (zj - zi) + P[i * 2]) q = !q; } return q; };
  let n = 0, long = 0; for (let r = 0; r < c.ringOff.length - 1; r++) { const a = c.ringOff[r], m = c.ringOff[r + 1] - a; if (m <= 20) continue; long++; for (let k = 0; k < 12; k++) { const i = a + Math.floor(rnd() * m), x = c.xz[i * 2] + (rnd() - 0.5) * 6, z = c.xz[i * 2 + 1] + (rnd() - 0.5) * 6; assert.equal((c as any).inRing(r, x, z), inside(r, x, z), `ring ${r} at ${x} ${z}`); n++; } } assert.ok(long > 200 && n > 2000);
});
test('thrown at walls at up to 80 m/s: nothing is passed through, no wild leaps', () => {
  const o = contacts(); let thrown = 0, inside = 0, leap = 0;
  for (let t = 0; t < 30000 && thrown < 4000; t++) {
    const i = Math.floor(rnd() * c.xz.length / 2), a = rnd() * 6.283, X = c.xz[i * 2] + Math.cos(a) * 7, Z = c.xz[i * 2 + 1] + Math.sin(a) * 7; if (X < B.x0 + 8 || X > B.x1 - 8 || Z < B.z0 + 8 || Z > B.z1 - 8 || c.blocked(X, Z, 2.5)) continue; thrown++;
    let x = X, z = Z; const step = [0.1, 0.7, 1.33][t % 3], h = Math.atan2(-Math.cos(a), Math.sin(a)) + (rnd() - 0.5) * 0.8, fx = Math.sin(h), fz = -Math.cos(h); let vx = fx * step, vz = fz * step;      // a step at 60 Hz: 6, 42, 80 m/s; the speed into a wall is lost there, as in collision.ts
    for (let s = 0; s < 14; s += step) { x += vx; z += vz; const n = c.collide(x, z, h, 2.3, 0.95, o); let px = 0, pz = 0; for (let k = 0; k < n; k++) { const d = o[k].depth - (px * o[k].nx + pz * o[k].nz); if (d > 0) { px += o[k].nx * Math.min(d, 1.2); pz += o[k].nz * Math.min(d, 1.2); } const w = vx * o[k].nx + vz * o[k].nz; if (w < 0) { vx -= w * o[k].nx; vz -= w * o[k].nz; } } if (Math.hypot(px, pz) > 1.6) leap++; x += px; z += pz; }
    if (c.inSolid(x, z)) inside++;
  }
  console.log('thrown', thrown, 'inside at the end', inside, 'leaps', leap); assert.ok(inside < thrown * 0.001, 'a box that cannot turn may be wedged in a corner, no more'); assert.ok(leap < thrown * 0.004);
});
test('solids added while loading', () => {
  const q = new CityData(JSON.parse(JSON.stringify(json)), raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer), e = q.graph.edges.find((g) => g.len > 80 && g.name === 'State Street')!, x = (e.pts[0] + e.pts[2]) / 2, z = (e.pts[1] + e.pts[3]) / 2, o = contacts(), n = q.ringOff.length;
  assert.ok(!q.blocked(x, z, 1.5) && !q.sightBlocked(x - 6, z, x + 6, z)); const y = q.height(x + 3, z);
  q.addSolids({ rings: [[x - 1, z - 1, x + 1, z - 1, x + 1, z + 1, x - 1, z + 1], [x - 1, z + 9, x + 1, z + 9, x + 1, z + 7, x - 1, z + 7]], posts: [x, z - 8, 0.2], bumps: [x + 3, z, 1, 0, 1, 1, 0.15, 0.2, 0.2] });
  assert.equal(q.ringOff.length, n + 2); for (const s of [0, 8]) { assert.ok(q.inSolid(x, z + s)); assert.ok(q.collide(x - 1.8, z + s, 0, 2.3, 0.95, o) > 0 && o[0].nx < -0.9, 'out of it, whichever way round the ring ran'); }
  assert.ok(q.blocked(x, z - 8, 0.1)); assert.ok(!q.sightBlocked(x - 6, z, x + 6, z), 'low: one looks over it'); assert.ok(Math.abs(q.height(x + 3, z) - y - 0.15) < 0.01);
});
