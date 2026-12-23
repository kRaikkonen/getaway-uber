// @ts-nocheck (Node types are not installed)
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import zlib from 'node:zlib';
import { CityData } from './cityQuery.ts';
const dir = new URL('../../public/city/', import.meta.url);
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
