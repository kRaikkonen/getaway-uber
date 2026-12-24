// What the city really draws, measured for tools/city/solids_fit.py (open tools/city/drawn.html on the dev server; tools/city/solids_fit.py says how).
// tri_*.f32: everything between 0.3 and 1.6 m over the ground, as pieces of triangles in plan: kind, id, lowest, highest (m over the ground), x z x z x z.
// cover.u8: 0.4 m grid: 0 open sky, 1 a roof seen from above only (a house's inside), 2 a drawn underside (one stands under something), 3 as 2 but lower than 2.2 m.
import '/src/city/devData.ts';
import { City } from '/src/city/city.ts';
import { unpack } from '/src/city/cityQuery.ts';
import { houseAt } from '/src/city/pack.ts';
import { lampProp, signalProp, smallProp } from '/src/city/props.ts';
const W = window as any, LO = 0.3, HI = 1.6; W.__log = [];
const c: any = await City.load(); const q = c.query, h = (x: number, z: number) => q.height(x, z);
let buf = new Float32Array(1 << 22), n = 0; const put = (...v: number[]) => { if (n + 10 > buf.length) { const b = new Float32Array(buf.length * 2); b.set(buf); buf = b; } for (const a of v) buf[n++] = a; };
const out = async (name: string) => { await fetch('http://127.0.0.1:5999/' + name, { method: 'POST', body: buf.slice(0, n) }); W.__log.push([name, n / 10]); n = 0; };
const CQ = 0.4, F = q.json.fields, CW = Math.round(F.w1 / CQ), CH = Math.round(F.h1 / CQ), low = new Int16Array(CW * CH).fill(32767), face = new Uint8Array(CW * CH);
/** The lowest thing overhead, and which side of it is drawn. */
function cover(ax: number, ay: number, az: number, bx: number, by: number, bz: number, cx: number, cy: number, cz: number) {
  const D = (bx - ax) * (cz - az) - (cx - ax) * (bz - az); if (Math.abs(D) < 0.004) return; const up = D < 0;   // seen from above it runs anticlockwise (z south)
  const x0 = Math.max(0, Math.ceil((Math.min(ax, bx, cx) - F.x0) / CQ - 0.5)), x1 = Math.min(CW - 1, Math.floor((Math.max(ax, bx, cx) - F.x0) / CQ - 0.5)), z0 = Math.max(0, Math.ceil((Math.min(az, bz, cz) - F.z0) / CQ - 0.5)), z1 = Math.min(CH - 1, Math.floor((Math.max(az, bz, cz) - F.z0) / CQ - 0.5));
  for (let j = z0; j <= z1; j++) for (let i = x0; i <= x1; i++) {
    const x = F.x0 + (i + 0.5) * CQ, z = F.z0 + (j + 0.5) * CQ, u = ((x - ax) * (cz - az) - (cx - ax) * (z - az)) / D, v = ((bx - ax) * (z - az) - (x - ax) * (bz - az)) / D; if (u < 0 || v < 0 || u + v > 1) continue;
    const y = ay + (by - ay) * u + (cy - ay) * v - h(x, z); if (y < 1.6) continue; const k = j * CW + i, c = Math.min(32000, Math.round(y * 100)); if (c < low[k]) { low[k] = c; face[k] = up ? 1 : c < 220 ? 3 : 2; }
  }
}
function clip(p: number[][], k: number, side: number) { const o: number[][] = []; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], da = (a[1] - k) * side, db = (b[1] - k) * side; if (da >= 0) o.push(a); if (da >= 0 !== db >= 0) { const t = da / (da - db); o.push([a[0] + (b[0] - a[0]) * t, k, a[2] + (b[2] - a[2]) * t]); } } return o; }
function tri(kind: number, id: number, ax: number, ay: number, az: number, bx: number, by: number, bz: number, cx: number, cy: number, cz: number, depth = 0) {
  const lo = Math.min(ay, by, cy), hi = Math.max(ay, by, cy), g = h((ax + bx + cx) / 3, (az + bz + cz) / 3), ab = Math.hypot(ax - bx, az - bz), bc = Math.hypot(bx - cx, bz - cz), ca = Math.hypot(cx - ax, cz - az), L = Math.max(ab, bc, ca), m = L * 0.12 + 0.3;
  if (lo > g + HI + m || hi < g + LO - m) return;
  if (L > 4 && depth < 12) { if (L === ab) { const x = (ax + bx) / 2, y = (ay + by) / 2, z = (az + bz) / 2; tri(kind, id, ax, ay, az, x, y, z, cx, cy, cz, depth + 1); tri(kind, id, x, y, z, bx, by, bz, cx, cy, cz, depth + 1); } else if (L === bc) { const x = (cx + bx) / 2, y = (cy + by) / 2, z = (cz + bz) / 2; tri(kind, id, ax, ay, az, bx, by, bz, x, y, z, depth + 1); tri(kind, id, ax, ay, az, x, y, z, cx, cy, cz, depth + 1); } else { const x = (cx + ax) / 2, y = (cy + ay) / 2, z = (cz + az) / 2; tri(kind, id, ax, ay, az, bx, by, bz, x, y, z, depth + 1); tri(kind, id, x, y, z, bx, by, bz, cx, cy, cz, depth + 1); } return; }
  let p = clip([[ax, ay - h(ax, az), az], [bx, by - h(bx, bz), bz], [cx, cy - h(cx, cz), cz]], LO, 1); if (p.length < 3) return; p = clip(p, HI, -1); if (p.length < 3) return;
  let a = 1e9, b = -1e9; for (const v of p) { a = Math.min(a, v[1]); b = Math.max(b, v[1]); }
  for (let i = 1; i + 1 < p.length; i++) put(kind, id, a, b, p[0][0], p[0][2], p[i][0], p[i][2], p[i + 1][0], p[i + 1][2]);
}
const mesh = (kind: number, id: number, P: ArrayLike<number>, I: ArrayLike<number>, from = 0, to = I.length) => { for (let k = from; k < to; k += 3) { const a = I[k] * 3, b = I[k + 1] * 3, d = I[k + 2] * 3; if (kind < 2) cover(P[a], P[a + 1], P[a + 2], P[b], P[b + 1], P[b + 2], P[d], P[d + 1], P[d + 2]); tri(kind, id, P[a], P[a + 1], P[a + 2], P[b], P[b + 1], P[b + 2], P[d], P[d + 1], P[d + 2]); } };
/** packPoints back */
const still = (g: any) => { const o = g.attributes.position.array, m = o.length / 4, p = new Float32Array(m * 3); for (let k = 0; k < m; k++) { const w = o[k * 4 + 3]; p[k * 3] = (o[k * 4] + (w & 127) * 65536) / 1000 - 3072; p[k * 3 + 1] = (o[k * 4 + 1] + (w >> 13) * 65536) / 1000 - 64; p[k * 3 + 2] = (o[k * 4 + 2] + ((w >> 7) & 63) * 65536) / 1000 - 2048; } return p; };
const named = (s: string) => c.root.getObjectByName(s) as any;
// 0 houses
{ const g = named('buildings').geometry; const P = houseAt(g), I = g.index.array; mesh(0, 0, P, I); await out('tri_houses.f32'); }
// 1 landmarks, whole
{ const un = (b: Uint8Array, at: number, N: number, C: number, B: number): any => { const T: any = B === 1 ? Uint8Array : B === 2 ? Uint16Array : Uint32Array, o = new T(N * C); for (let k = 0; k < C; k++) { let v = 0; for (let i = 0; i < N; i++) { let d = 0; for (let j = 0; j < B; j++) d |= b[at + j * N + i] << (8 * j); v = v + d; o[i * C + k] = v; } at += N * B; } return [o, at]; };
  for (const part of c.marks.parts) { const f = await unpack(part.pack), b = new Uint8Array(f), hn = new DataView(f).getUint32(0, true), H = part.head, N = H.verts; let a = 4 + hn, lp: any, _: any, I: any; [lp, a] = un(b, a, N, 4, 2); [_, a] = un(b, a, N, 4, 1); [_, a] = un(b, a, N, 2, 2); [_, a] = un(b, a, N, 3, 1); [I, a] = un(b, a, H.tris[0] * 3, 1, 4);
    const P = new Float32Array(N * 3), B = part.box; for (let k = 0; k < N; k++) { P[k * 3] = lp[k * 4] * 0.01 + B[0]; P[k * 3 + 1] = lp[k * 4 + 1] * 0.01 + B[1]; P[k * 3 + 2] = lp[k * 4 + 2] * 0.01 + B[2]; } mesh(1, part.n, P, I); }
  await out('tri_marks.f32'); await fetch('http://127.0.0.1:5999/marks.json', { method: 'POST', body: JSON.stringify(c.marks.parts.map((p: any) => ({ id: p.head.id, name: p.head.name, box: p.box }))) }); }
// 2 poles, fences, lots, border
{ const m = named('fixed'); mesh(2, 0, still(m.geometry), m.geometry.index.array); await out('tri_fixed.f32'); }
// 3 lamps 4 signals 5 small things
{ const F = (await (await fetch('/city/scene.json')).json()).furn; const inst = (kind: number, p: any, rows: number[][], use: (r: number[], id: number) => boolean) => { rows.forEach((r, j) => { const s = Math.sin(r[3]), k = Math.cos(r[3]); for (let i = 0; i < p.i.length; i += 3) { if (!use(r, p.w[p.i[i] * 2])) continue; const v: number[] = []; for (let e = 0; e < 3; e++) { const a = p.i[i + e] * 3, x = p.p[a], y = p.p[a + 1], z = p.p[a + 2]; if (y > 3) break; v.push(x * k - z * s + r[0], y + r[1], x * s + z * k + r[2]); } if (v.length === 9) tri(kind, j, v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8]); } }); };
  inst(3, lampProp(), F.lamps, (r, id) => Math.abs(id - r[4]) < 0.5); inst(4, signalProp(), F.signals, (_r, id) => id === 0); inst(5, smallProp(), F.small, (r, id) => Math.abs(id - r[4]) < 0.5); await out('tri_furn.f32'); }
// 6 works, 7 loose
{ const d = c.dressing, w = d.works.root.children; w.forEach((m: any, i: number) => mesh(6, i, still(m.geometry), m.geometry.index.array)); await out('tri_works.f32');
  const L = d.loose; for (let i = 0; i < L.n; i++) { const k = L.X[i * 4 + 3], p = L.kinds.parts.get(k); if (!p) continue; const P = p.g.attributes.position.array, I = p.g.index.array, qy = L.Q[i * 4 + 1], qw = L.Q[i * 4 + 3], s = 2 * qy * qw, co = 1 - 2 * qy * qy; for (let e = 0; e < I.length; e += 3) { const v: number[] = []; for (let j = 0; j < 3; j++) { const a = I[e + j] * 3; v.push(P[a] * co + P[a + 2] * s + L.X[i * 4], P[a + 1] + L.X[i * 4 + 1], -P[a] * s + P[a + 2] * co + L.X[i * 4 + 2]); } tri(7, k * 10000 + 0, v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8]); } } await out('tri_loose.f32'); }
// 8 trunks: x z r at 0.9 m, height
{ const T = c.trees.T, g = [0, 1, 2].map((s) => { const G = c.trees.g[s * 2], P = G.attributes.position.array, X = G.attributes.tex.array; let r = 0; for (let i = 0; i < X.length / 4; i++) if (X[i * 4 + 2] < 128 && P[i * 3 + 1] > 0.4 && P[i * 3 + 1] < 1.6) r = Math.max(r, Math.hypot(P[i * 3], P[i * 3 + 2])); return r; }); W.__log.push(['trunk radius', g]); n = 0; const own = new Set<string>(((c.parts as any[]).find((q) => q.kit && q.trees)?.trees ?? []).map((q: number[]) => `${q[0].toFixed(1)} ${q[2].toFixed(1)}`));   // the car parks' trees bring their own posts (lots.ts)
  for (let i = 0; i < T.length; i += 8) if (!own.has(`${T[i].toFixed(1)} ${T[i + 2].toFixed(1)}`)) put(8, T[i + 5], T[i + 1], T[i + 3], T[i], T[i + 2], g[T[i + 5]] * T[i + 7], T[i + 7], 0, 0); await out('trees.f32'); }
await fetch('http://127.0.0.1:5999/cover.u8', { method: 'POST', body: face }); await fetch('http://127.0.0.1:5999/cover_cm.i16', { method: 'POST', body: low });
await fetch('http://127.0.0.1:5999/done', { method: 'POST', body: '1' }); W.__ready = true;
