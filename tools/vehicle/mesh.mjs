// Geometry helpers of the bake: depth maps from all round (what can be seen, how much sky a point sees), welding, simplification, packing.
import { MeshoptSimplifier as M } from '../../node_modules/three/examples/jsm/libs/meshopt_simplifier.module.js';
await M.ready;
export const dirs = (n, minY) => { const o = [], g = Math.PI * (3 - Math.sqrt(5)); for (let i = 0; i < n; i++) { const y = 1 - (2 * (i + 0.5)) / n; if (y < minY) continue; const r = Math.sqrt(1 - y * y); o.push([Math.cos(i * g) * r, y, Math.sin(i * g) * r]); } return o; };
/** Orthographic depth maps (distance along the view, smaller = nearer the eye) of pos / idx from each direction (towards the eye). */
export function depthMaps(pos, idx, D, px) {
  const n = pos.length / 3; let cx = 0, cy = 0, cz = 0, R = 0; const lo = [9, 9, 9], hi = [-9, -9, -9];
  for (let i = 0; i < idx.length; i++) for (let k = 0; k < 3; k++) { const v = pos[3 * idx[i] + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; }
  [cx, cy, cz] = [0, 1, 2].map((k) => (lo[k] + hi[k]) / 2); R = Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2 + 0.02;
  const S = px, k = S / (2 * R), maps = [], X = new Float32Array(n), Y = new Float32Array(n), Z = new Float32Array(n);
  for (const d of D) {
    const up = Math.abs(d[1]) > 0.99 ? [0, 0, 1] : [0, 1, 0]; let r = [up[1] * d[2] - up[2] * d[1], up[2] * d[0] - up[0] * d[2], up[0] * d[1] - up[1] * d[0]]; const l = Math.hypot(...r); r = r.map((v) => v / l);
    const u = [d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0]], z = new Float32Array(S * S).fill(1e9);
    for (let i = 0; i < n; i++) { const x = pos[3 * i] - cx, y = pos[3 * i + 1] - cy, w = pos[3 * i + 2] - cz; X[i] = (x * r[0] + y * r[1] + w * r[2]) * k + S / 2; Y[i] = (x * u[0] + y * u[1] + w * u[2]) * k + S / 2; Z[i] = -(x * d[0] + y * d[1] + w * d[2]); }
    for (let t = 0; t < idx.length; t += 3) {
      const a = idx[t], b = idx[t + 1], c = idx[t + 2], xa = X[a], ya = Y[a], xb = X[b], yb = Y[b], xc = X[c], yc = Y[c];
      const A = (xb - xa) * (yc - ya) - (xc - xa) * (yb - ya); if (Math.abs(A) < 1e-9) continue;
      const x0 = Math.max(0, Math.ceil(Math.min(xa, xb, xc) - 0.5)), x1 = Math.min(S - 1, Math.floor(Math.max(xa, xb, xc) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(ya, yb, yc) - 0.5)), y1 = Math.min(S - 1, Math.floor(Math.max(ya, yb, yc) - 0.5));
      const i = 1 / A;
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const px_ = x + 0.5, py = y + 0.5, w1 = ((px_ - xa) * (yc - ya) - (xc - xa) * (py - ya)) * i, w2 = ((xb - xa) * (py - ya) - (px_ - xa) * (yb - ya)) * i;
        if (w1 < 0 || w2 < 0 || w1 + w2 > 1) continue; const zz = Z[a] + w1 * (Z[b] - Z[a]) + w2 * (Z[c] - Z[a]), q = y * S + x; if (zz < z[q]) z[q] = zz;
      }
    }
    maps.push({ d, r, u, z });
  }
  /** signed distance in front of the surface seen from map m (positive: seen, in the open) */
  const probe = (m, x, y, w) => { x -= cx; y -= cy; w -= cz; const q = m, sx = Math.floor((x * q.r[0] + y * q.r[1] + w * q.r[2]) * k + S / 2), sy = Math.floor((x * q.u[0] + y * q.u[1] + w * q.u[2]) * k + S / 2); if (sx < 0 || sy < 0 || sx >= S || sy >= S) return 1e9; return q.z[sy * S + sx] + (x * q.d[0] + y * q.d[1] + w * q.d[2]); };
  return { maps, probe, lo, hi, px: 1 / k };
}
/** A mesh: pos, nrm, uv (Float32Array), mat (Uint16Array per vertex), idx. Welds vertices closer than tol whose normals are within ang
 *  degrees (they get the mean normal): exports split them needlessly, and the simplifier cannot collapse across a split. */
export function weld(g, tol = 2e-4, ang = 28) {
  const n = g.pos.length / 3, cells = new Map(), re = new Uint32Array(n), PP = [], cosA = Math.cos((ang * Math.PI) / 180), key = (x, y, z) => (x + 32768) * 4294967296 + (y + 32768) * 65536 + (z + 32768), q = 1 / (tol * 2);
  const P = [], N = [], U = [], T = []; let c = 0; const at = [];   // at: vertices at each position
  for (let i = 0; i < n; i++) {
    const x = g.pos[3 * i], y = g.pos[3 * i + 1], z = g.pos[3 * i + 2], cx = Math.floor(x * q), cy = Math.floor(y * q), cz = Math.floor(z * q); let pid = -1;
    for (let a = 0; a < 8 && pid < 0; a++) { const dx = a & 1 ? (x * q - cx > 0.5 ? 1 : -1) : 0, dy = a & 2 ? (y * q - cy > 0.5 ? 1 : -1) : 0, dz = a & 4 ? (z * q - cz > 0.5 ? 1 : -1) : 0; const l = cells.get(key(cx + dx, cy + dy, cz + dz)); if (l) for (const j of l) if (Math.hypot(PP[3 * j] - x, PP[3 * j + 1] - y, PP[3 * j + 2] - z) < tol) { pid = j; break; } }
    if (pid < 0) { pid = PP.length / 3; PP.push(x, y, z); at.push([]); const k = key(cx, cy, cz), l = cells.get(k); l ? l.push(pid) : cells.set(k, [pid]); }
    const nx = g.nrm[3 * i], ny = g.nrm[3 * i + 1], nz = g.nrm[3 * i + 2], u = g.uv[2 * i], v = g.uv[2 * i + 1], m = g.mat[i]; let j = -1;
    for (const k of at[pid]) { const l = Math.hypot(N[3 * k], N[3 * k + 1], N[3 * k + 2]) || 1; if (T[k] === m && Math.abs(U[2 * k] - u) < 4e-4 && Math.abs(U[2 * k + 1] - v) < 4e-4 && (N[3 * k] * nx + N[3 * k + 1] * ny + N[3 * k + 2] * nz) / l > cosA) { j = k; break; } }
    if (j < 0) { j = c++; P.push(PP[3 * pid], PP[3 * pid + 1], PP[3 * pid + 2]); N.push(nx, ny, nz); U.push(u, v); T.push(m); at[pid].push(j); } else { N[3 * j] += nx; N[3 * j + 1] += ny; N[3 * j + 2] += nz; } re[i] = j;
  }
  for (let j = 0; j < c; j++) { const l = Math.hypot(N[3 * j], N[3 * j + 1], N[3 * j + 2]) || 1; N[3 * j] /= l; N[3 * j + 1] /= l; N[3 * j + 2] /= l; }
  const idx = []; const seen = new Set(); for (let t = 0; t < g.idx.length; t += 3) { const a = re[g.idx[t]], b = re[g.idx[t + 1]], d = re[g.idx[t + 2]]; if (a === b || b === d || a === d) continue; const m = Math.min(a, b, d), k = a === m ? `${a},${b},${d}` : b === m ? `${b},${d},${a}` : `${d},${a},${b}`; if (seen.has(k)) continue; seen.add(k); idx.push(a, b, d); }
  return { pos: Float32Array.from(P), nrm: Float32Array.from(N), uv: Float32Array.from(U), mat: Uint16Array.from(T), idx: Uint32Array.from(idx) };
}
/** Normals from the faces round each vertex (weighted by the corner's angle and the face's size). */
export function smooth(g) {
  const N = new Float32Array(g.nrm.length), p = g.pos;
  for (let t = 0; t < g.idx.length; t += 3) {
    const v = [g.idx[t], g.idx[t + 1], g.idx[t + 2]], e = [0, 1, 2].map((k) => { const a = 3 * v[k], b = 3 * v[(k + 1) % 3]; return [p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]]; });
    const n = [e[0][1] * e[1][2] - e[0][2] * e[1][1], e[0][2] * e[1][0] - e[0][0] * e[1][2], e[0][0] * e[1][1] - e[0][1] * e[1][0]], A = Math.hypot(...n); if (A < 1e-12) continue;
    for (let k = 0; k < 3; k++) { const a = e[k], b = e[(k + 2) % 3], c = -(a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (Math.hypot(...a) * Math.hypot(...b) || 1), w = Math.acos(Math.max(-1, Math.min(1, c))) * Math.sqrt(A) / A; for (let q = 0; q < 3; q++) N[3 * v[k] + q] += n[q] * w; }
  }
  for (let i = 0; i < N.length; i += 3) { const l = Math.hypot(N[i], N[i + 1], N[i + 2]), d = N[i] * g.nrm[i] + N[i + 1] * g.nrm[i + 1] + N[i + 2] * g.nrm[i + 2]; if (l < 1e-9 || d < 0.7 * l) { N[i] = g.nrm[i]; N[i + 1] = g.nrm[i + 1]; N[i + 2] = g.nrm[i + 2]; } else { N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } }
  return { ...g, nrm: N };
}
/** Calls f(triangle, [3 vertex offsets], x, y, z, three weights, face normal, area share) for points every step metres. */
export const walk = (m, step, max, f) => { const p = m.pos; for (let t = 0; t < m.idx.length; t += 3) { const v = [m.idx[t], m.idx[t + 1], m.idx[t + 2]].map((i) => 3 * i), [a, b, c] = v, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], wx = p[c] - p[a], wy = p[c + 1] - p[a + 1], wz = p[c + 2] - p[a + 2], n = [uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx], A = Math.hypot(...n) / 2; if (A < 1e-10) continue; const L = Math.max(Math.hypot(ux, uy, uz), Math.hypot(wx, wy, wz), Math.hypot(ux - wx, uy - wy, uz - wz)), k = Math.min(max, Math.max(1, Math.ceil(L / step))); for (let i = 0; i < k; i++) for (let j = 0; j < k - i; j++) { const u = (i + 1 / 3) / k, w = (j + 1 / 3) / k; f(t, v, p[a] + ux * u + wx * w, p[a + 1] + uy * u + wy * w, p[a + 2] + uz * u + wz * w, 1 - u - w, u, w, n, A / (k * (k + 1) / 2)); } } };
/** After simplification: vertex normals fitted to the source's, sampled all over the triangles, so that big flat ones shade flat
 *  instead of taking the tilt of an edge radius that is gone. */
export function refit(g, src) {
  const C = 0.012, cells = new Map(), key = (x, y, z) => (Math.floor(x / C) + 2048) * 16777216 + (Math.floor(y / C) + 2048) * 4096 + (Math.floor(z / C) + 2048), S = []; let ns = 0;
  walk(src, 0.007, 60, (t, v, x, y, z, a, b, c) => { const N = src.nrm, k = key(x, y, z), l = cells.get(k), i = ns++; S.push(x, y, z, a * N[v[0]] + b * N[v[1]] + c * N[v[2]], a * N[v[0] + 1] + b * N[v[1] + 1] + c * N[v[2] + 1], a * N[v[0] + 2] + b * N[v[1] + 2] + c * N[v[2] + 2]); l ? l.push(i) : cells.set(k, [i]); });
  const O = new Float32Array(g.nrm.length);
  walk(g, 0.012, 40, (t, v, x, y, z, a, b, c, n, A) => { let best = -1, bd = 1e9; const nl = Math.hypot(...n); for (let q = 0; q < 27; q++) { const l = cells.get(key(x + ((q % 3) - 1) * C, y + ((((q / 3) | 0) % 3) - 1) * C, z + (((q / 9) | 0) - 1) * C)); if (l) for (const i of l) { const o = 6 * i, d = (S[o] - x) ** 2 + (S[o + 1] - y) ** 2 + (S[o + 2] - z) ** 2; if (d < bd && (S[o + 3] * n[0] + S[o + 4] * n[1] + S[o + 5] * n[2]) > 0.3 * nl) { bd = d; best = o; } } } if (best < 0) return; for (const [i, w] of [[v[0], a], [v[1], b], [v[2], c]]) for (let q = 0; q < 3; q++) O[i + q] += w * w * A * S[best + 3 + q]; });
  for (let i = 0; i < O.length; i += 3) { const l = Math.hypot(O[i], O[i + 1], O[i + 2]), d = O[i] * g.nrm[i] + O[i + 1] * g.nrm[i + 1] + O[i + 2] * g.nrm[i + 2]; if (l < 1e-12 || d < 0.72 * l) { O[i] = g.nrm[i]; O[i + 1] = g.nrm[i + 1]; O[i + 2] = g.nrm[i + 2]; } else { O[i] /= l; O[i + 1] /= l; O[i + 2] /= l; } }
  return { ...g, nrm: O };
}
/** Of two coincident triangles facing opposite ways keeps the one seen more (hits per triangle). */
export function oneSided(g, hits) {
  const q = 5e3, vk = (i) => `${Math.round(g.pos[3 * i] * q)},${Math.round(g.pos[3 * i + 1] * q)},${Math.round(g.pos[3 * i + 2] * q)}`, best = new Map(), T = g.idx.length / 3, keys = [];
  for (let t = 0; t < T; t++) { const k = [vk(g.idx[3 * t]), vk(g.idx[3 * t + 1]), vk(g.idx[3 * t + 2])].sort().join('|'); keys.push(k); const b = best.get(k); if (b === undefined || hits[t] > hits[b]) best.set(k, t); }
  const idx = []; for (let t = 0; t < T; t++) if (best.get(keys[t]) === t) idx.push(g.idx[3 * t], g.idx[3 * t + 1], g.idx[3 * t + 2]); return { ...g, idx: Uint32Array.from(idx) };
}
export function compact(g) {
  const re = new Int32Array(g.pos.length / 3).fill(-1), idx = new Uint32Array(g.idx.length), order = []; for (let i = 0; i < idx.length; i++) { const v = g.idx[i]; if (re[v] < 0) { re[v] = order.length; order.push(v); } idx[i] = re[v]; }
  const o = { idx }; for (const k in g) { if (k === 'idx') continue; const s = g[k].length / re.length, a = new g[k].constructor(order.length * s); order.forEach((v, i) => { for (let c = 0; c < s; c++) a[i * s + c] = g[k][v * s + c]; }); o[k] = a; }
  return o;
}
export function join(gs) {
  const o = {}, keys = Object.keys(gs[0]); let base = 0; const lens = {}; for (const k of keys) lens[k] = gs.reduce((s, g) => s + g[k].length, 0);
  for (const k of keys) { const a = new gs[0][k].constructor(lens[k]); let p = 0; if (k === 'idx') { for (const g of gs) { for (let i = 0; i < g.idx.length; i++) a[p++] = g.idx[i] + base; base += g.pos.length / 3; } } else for (const g of gs) { a.set(g[k], p); p += g[k].length; } o[k] = a; }
  return o;
}
/** Simplifies to an absolute error (metres); nw: metres of error one radian of normal is worth. */
export function simplify(g, err, nw, flags = [], uvw = 0) {
  if (g.idx.length < 9) return g;
  const n = g.pos.length / 3; let lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { const v = g.pos[3 * i + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; }
  const ext = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], 1e-3), A = new Float32Array(n * 5); for (let i = 0; i < n; i++) { A.set(g.nrm.subarray(3 * i, 3 * i + 3), 5 * i); A[5 * i + 3] = g.uv[2 * i]; A[5 * i + 4] = g.uv[2 * i + 1]; }
  const w = nw / ext, [idx] = M.simplifyWithAttributes(g.idx, g.pos, 3, A, 5, [w, w, w, uvw / ext, uvw / ext], null, 0, err, ['ErrorAbsolute', ...flags]);
  return { ...g, idx };
}
// ---- packing: byte planes of deltas, which gzip then squeezes
export function pack(parts) {
  const out = [], put = (bytes) => out.push(Buffer.from(bytes.buffer ?? bytes, bytes.byteOffset ?? 0, bytes.byteLength));
  for (const p of parts) {
    if (p.t === 'i16') { const n = p.a.length / p.s, lo = new Uint8Array(p.a.length), hi = new Uint8Array(p.a.length); for (let c = 0; c < p.s; c++) { let q = 0; for (let i = 0; i < n; i++) { const v = p.a[i * p.s + c]; let d = (v - q) << 16 >> 16; q = v; d = ((d << 1) ^ (d >> 15)) & 0xffff; lo[c * n + i] = d & 255; hi[c * n + i] = d >> 8; } } put(hi); put(lo); }
    else if (p.t === 'u8') { const n = p.a.length / p.s, o = new Uint8Array(p.a.length); for (let c = 0; c < p.s; c++) { let q = 0; for (let i = 0; i < n; i++) { const v = p.a[i * p.s + c]; o[c * n + i] = (v - q) & 255; q = v; } } put(o); }
    else { const n = p.a.length, o = [new Uint8Array(n), new Uint8Array(n), new Uint8Array(n)]; let next = 0; for (let i = 0; i < n; i++) { const d = next - p.a[i]; if (d === 0) next++; o[0][i] = d & 255; o[1][i] = (d >> 8) & 255; o[2][i] = d >> 16; } o.forEach(put); }
  }
  return Buffer.concat(out);
}
// ---- a watertight skin from depth maps: what no view can see through is solid (surface nets on a grid of h metres)
// (open air: seen from four sides at least, not just through a door gap)
export function hull(dm, h, floorY, iso = 0, erode = 0) {
  const lo = dm.lo.map((v) => v - 2.5 * h), n = [0, 1, 2].map((k) => Math.ceil((dm.hi[k] - dm.lo[k] + 5 * h) / h)), [nx, ny, nz] = n, at = (i, j, k) => (k * ny + j) * nx + i, F = new Float32Array(nx * ny * nz);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = lo[0] + i * h, y = lo[1] + j * h, z = lo[2] + k * h; let s = floorY - y; if (s < h) { let a = -9, b = -9, c = -9, q = -9; for (const m of dm.maps) { const d = dm.probe(m, x, y, z); if (d > q) { if (d > a) { q = c; c = b; b = a; a = d; } else if (d > b) { q = c; c = b; b = d; } else if (d > c) { q = c; c = d; } else q = d; if (q > h) break; } } s = Math.max(s, q); } F[at(i, j, k)] = Math.min(h, s) - iso; }
  for (let e = 0; e < erode; e++) { const G = F.slice(); for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { let m = G[at(i, j, k)]; for (const q of [G[at(i - 1, j, k)], G[at(i + 1, j, k)], G[at(i, j - 1, k)], G[at(i, j + 1, k)], G[at(i, j, k - 1)], G[at(i, j, k + 1)]]) if (q > m) m = q; F[at(i, j, k)] = m; } }   // erode: cells taken off all round
  const id = new Int32Array(F.length).fill(-1), P = [], I = [], C = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const v = C.map((c) => F[at(i + c[0], j + c[1], k + c[2])]); let neg = 0; for (const q of v) if (q < 0) neg++; if (!neg || neg === 8) continue;
    let x = 0, y = 0, z = 0, c = 0; for (const [a, b] of E) if (v[a] < 0 !== v[b] < 0) { const t = v[a] / (v[a] - v[b]); x += C[a][0] + (C[b][0] - C[a][0]) * t; y += C[a][1] + (C[b][1] - C[a][1]) * t; z += C[a][2] + (C[b][2] - C[a][2]) * t; c++; } id[at(i, j, k)] = P.length / 3; P.push(lo[0] + (i + x / c) * h, lo[1] + (j + y / c) * h, lo[2] + (k + z / c) * h);
  }
  const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; flip ? I.push(a, c, b, a, d, c) : I.push(a, b, c, a, c, d); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const a = F[at(i, j, k)] < 0; if (a !== F[at(i + 1, j, k)] < 0) quad(id[at(i, j - 1, k - 1)], id[at(i, j, k - 1)], id[at(i, j, k)], id[at(i, j - 1, k)], !a); if (a !== F[at(i, j + 1, k)] < 0) quad(id[at(i - 1, j, k - 1)], id[at(i - 1, j, k)], id[at(i, j, k)], id[at(i, j, k - 1)], !a); if (a !== F[at(i, j, k + 1)] < 0) quad(id[at(i - 1, j - 1, k)], id[at(i, j - 1, k)], id[at(i, j, k)], id[at(i - 1, j, k)], !a); }
  const g = { pos: Float32Array.from(P), nrm: new Float32Array(P.length), uv: new Float32Array((P.length / 3) * 2), mat: new Uint16Array(P.length / 3), idx: Uint32Array.from(I) }; faceNormals(g); return g;
}
export function faceNormals(g) { const N = g.nrm, p = g.pos; N.fill(0); for (let t = 0; t < g.idx.length; t += 3) { const a = 3 * g.idx[t], b = 3 * g.idx[t + 1], c = 3 * g.idx[t + 2], ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const q of [a, b, c]) { N[q] += x; N[q + 1] += y; N[q + 2] += z; } } for (let i = 0; i < N.length; i += 3) { const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; } }
/** Points all over a mesh, to ask for the nearest one that faces the same way: [x, y, z, nx, ny, nz, mat, u, v]. */
export function cloud(gs, step) {
  const C = 0.04, cells = new Map(), S = [], key = (a, b, c) => (a + 2048) * 16777216 + (b + 2048) * 4096 + (c + 2048);
  for (const g of gs) walk(g, step, 60, (t, v, x, y, z, a, b, c) => { const N = g.nrm, i = S.length, k = key(Math.floor(x / C), Math.floor(y / C), Math.floor(z / C)), l = cells.get(k); S.push([x, y, z, a * N[v[0]] + b * N[v[1]] + c * N[v[2]], a * N[v[0] + 1] + b * N[v[1] + 1] + c * N[v[2] + 1], a * N[v[0] + 2] + b * N[v[1] + 2] + c * N[v[2] + 2], g.mat[v[0] / 3], a * g.uv[v[0] / 3 * 2] + b * g.uv[v[1] / 3 * 2] + c * g.uv[v[2] / 3 * 2], a * g.uv[v[0] / 3 * 2 + 1] + b * g.uv[v[1] / 3 * 2 + 1] + c * g.uv[v[2] / 3 * 2 + 1]]); l ? l.push(i) : cells.set(k, [i]); });
  return (x, y, z, nx, ny, nz, tight = 0.2) => { let best = null; const cx = Math.floor(x / C), cy = Math.floor(y / C), cz = Math.floor(z / C); for (let r = 1; r <= 3 && !best; r++) { let bd = 1e9; for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) for (let k = -r; k <= r; k++) { const l = cells.get(key(cx + i, cy + j, cz + k)); if (l) for (const q of l) { const s = S[q], dot = s[3] * nx + s[4] * ny + s[5] * nz; if (dot < tight) continue; const d = (s[0] - x) ** 2 + (s[1] - y) ** 2 + (s[2] - z) ** 2 + (1 - dot) * 2e-4; if (d < bd) { bd = d; best = s; } } } } return best; };
}
/** Drops separate bits smaller than size (metres, longest side). */
export function dropBits(g, size) {
  const n = g.pos.length / 3, par = Int32Array.from({ length: n }, (_, i) => i), find = (i) => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }, by = new Map(); for (let i = 0; i < n; i++) { const k = `${Math.round(g.pos[3 * i] * 2e3)},${Math.round(g.pos[3 * i + 1] * 2e3)},${Math.round(g.pos[3 * i + 2] * 2e3)}`, j = by.get(k); if (j === undefined) by.set(k, i); else par[find(i)] = find(j); }
  for (let t = 0; t < g.idx.length; t += 3) { const a = find(g.idx[t]); par[find(g.idx[t + 1])] = a; par[find(g.idx[t + 2])] = a; } const box = new Map(); for (const i of g.idx) { const r = find(i), b = box.get(r) ?? box.set(r, [9, 9, 9, -9, -9, -9]).get(r); for (let k = 0; k < 3; k++) { b[k] = Math.min(b[k], g.pos[3 * i + k]); b[k + 3] = Math.max(b[k + 3], g.pos[3 * i + k]); } }
  const idx = []; for (let t = 0; t < g.idx.length; t += 3) { const b = box.get(find(g.idx[t])); if (Math.max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) >= size) idx.push(g.idx[t], g.idx[t + 1], g.idx[t + 2]); } return { ...g, idx: Uint32Array.from(idx) };
}
/** Better edge flow without moving a vertex: turns the diagonal of two neighbouring triangles where the other one follows the surface
 *  (the vertex normals) more closely or makes better shaped triangles, as long as the two diagonals lie within gap metres of each other. */
export function flow(g, gap = 4e-4, rounds = 6) {
  const p = g.pos, N = g.nrm, I = g.idx.slice(), T = I.length / 3, nv = p.length / 3; let turned = 0;
  const nrm = (a, b, c) => { const ux = p[3 * b] - p[3 * a], uy = p[3 * b + 1] - p[3 * a + 1], uz = p[3 * b + 2] - p[3 * a + 2], wx = p[3 * c] - p[3 * a], wy = p[3 * c + 1] - p[3 * a + 1], wz = p[3 * c + 2] - p[3 * a + 2]; return [uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx]; };
  const len = (a, b) => Math.hypot(p[3 * a] - p[3 * b], p[3 * a + 1] - p[3 * b + 1], p[3 * a + 2] - p[3 * b + 2]);
  // how bad a triangle is: its face off the normals of its corners, and its shape (longest side over height)
  const bad = (a, b, c) => {
    const n = nrm(a, b, c), A = Math.hypot(...n); if (A < 1e-12) return 1e3; let off = 0; for (const v of [a, b, c]) off = Math.max(off, 1 - (n[0] * N[3 * v] + n[1] * N[3 * v + 1] + n[2] * N[3 * v + 2]) / A);
    const L = Math.max(len(a, b), len(b, c), len(c, a)); return off * 60 + Math.min(12, (L * L) / A) * 0.12;
  };
  const cost = Float64Array.from({ length: T }, (_, t) => bad(I[3 * t], I[3 * t + 1], I[3 * t + 2]));
  for (let r = 0; r < rounds; r++) {
    const E = new Map(); for (let t = 0; t < T; t++) for (let k = 0; k < 3; k++) { const a = I[3 * t + k], b = I[3 * t + ((k + 1) % 3)], q = Math.min(a, b) * nv + Math.max(a, b), e = E.get(q); if (e === undefined) E.set(q, 3 * t + k); else E.set(q, typeof e === 'number' && e >= 0 ? [e, 3 * t + k] : -1); }
    const busy = new Uint8Array(T); let n = 0;
    for (const e of E.values()) {
      if (typeof e === 'number') continue; const [h, j] = e, t = (h / 3) | 0, u = (j / 3) | 0; if (busy[t] || busy[u] || t === u) continue;
      const a = I[h], b = I[3 * t + ((h % 3) + 1) % 3], c = I[3 * t + ((h % 3) + 2) % 3], d = I[3 * u + ((j % 3) + 2) % 3]; if (I[j] !== b || c === d) continue;   // a-b shared, c and d across
      if (E.has(Math.min(c, d) * nv + Math.max(c, d))) continue; const was = cost[t] + cost[u], x = bad(a, d, c), y = bad(d, b, c); if (x + y > was - 0.05) continue;
      const n1 = nrm(a, d, c), n2 = nrm(d, b, c), m = nrm(a, b, c), o = nrm(b, a, d), dot = (q, w) => q[0] * w[0] + q[1] * w[1] + q[2] * w[2]; if (dot(n1, n2) <= 0 || dot(n1, m) <= 0 || dot(n2, m) <= 0 || dot(n1, o) <= 0) continue;
      // the distance of the two diagonals
      const s = [0, 1, 2].map((k) => p[3 * b + k] - p[3 * a + k]), w = [0, 1, 2].map((k) => p[3 * d + k] - p[3 * c + k]), cr = [s[1] * w[2] - s[2] * w[1], s[2] * w[0] - s[0] * w[2], s[0] * w[1] - s[1] * w[0]], l = Math.hypot(...cr); if (l < 1e-12) continue;
      if (Math.abs((p[3 * c] - p[3 * a]) * cr[0] + (p[3 * c + 1] - p[3 * a + 1]) * cr[1] + (p[3 * c + 2] - p[3 * a + 2]) * cr[2]) / l > gap && was < 100) continue;
      I[3 * t] = a; I[3 * t + 1] = d; I[3 * t + 2] = c; I[3 * u] = d; I[3 * u + 1] = b; I[3 * u + 2] = c; cost[t] = x; cost[u] = y; busy[t] = busy[u] = 1; n++;
    }
    turned += n; if (n < T * 5e-4) break;
  }
  return Object.defineProperty({ ...g, idx: I }, 'turned', { value: turned, enumerable: false });
}
/** One curved subdivision (PN triangles): every edge longer than min metres gets a middle on the surface its normals describe. Edges that
 *  several triangles or sheets share get one middle, so nothing opens up. */
export function curve(g, min = 0.03, most = 0.004) {
  const p = g.pos, N = g.nrm, n = p.length / 3, by = new Map(), pid = new Int32Array(n); for (let i = 0; i < n; i++) { const k = `${Math.round(p[3 * i] * 5e3)},${Math.round(p[3 * i + 1] * 5e3)},${Math.round(p[3 * i + 2] * 5e3)}`; let q = by.get(k); if (q === undefined) by.set(k, (q = i)); pid[i] = q; }
  const P = [...p], Q = [...N], U = [...g.uv], M = [...g.mat], mid = new Map(), shared = new Map(), I = [], ek = (a, b) => (a < b ? a * n + b : b * n + a);
  const middle = (a, b) => {   // the vertex half way (per sheet), and what it asks of the edge
    const k = ek(a, b); if (mid.has(k)) return mid.get(k); const d = [0, 1, 2].map((c) => p[3 * b + c] - p[3 * a + c]), L = Math.hypot(...d); let v = -1;
    if (L > min) {
      const wa = d[0] * N[3 * a] + d[1] * N[3 * a + 1] + d[2] * N[3 * a + 2], wb = -(d[0] * N[3 * b] + d[1] * N[3 * b + 1] + d[2] * N[3 * b + 2]), off = [0, 1, 2].map((c) => (-wa * N[3 * a + c] - wb * N[3 * b + c]) / 8), l = Math.hypot(...off), lim = Math.min(most, L * 0.06), s = l > lim ? lim / l : 1;
      const f = (2 * (d[0] * (N[3 * a] + N[3 * b]) + d[1] * (N[3 * a + 1] + N[3 * b + 1]) + d[2] * (N[3 * a + 2] + N[3 * b + 2]))) / (L * L), h = [0, 1, 2].map((c) => N[3 * a + c] + N[3 * b + c] - f * d[c]), hl = Math.hypot(...h) || 1, m = [0, 1, 2].map((c) => 0.25 * (N[3 * a + c] + N[3 * b + c]) + (0.5 * h[c]) / hl), ml = Math.hypot(...m) || 1;
      v = P.length / 3; for (let c = 0; c < 3; c++) { P.push((p[3 * a + c] + p[3 * b + c]) / 2 + off[c] * s); Q.push(m[c] / ml); } for (let c = 0; c < 2; c++) U.push((g.uv[2 * a + c] + g.uv[2 * b + c]) / 2); M.push(g.mat[a]);
      const e = ek(pid[a], pid[b]); (shared.get(e) ?? shared.set(e, []).get(e)).push(v);
    }
    mid.set(k, v); return v;
  };
  for (let t = 0; t < g.idx.length; t += 3) {
    const v = [g.idx[t], g.idx[t + 1], g.idx[t + 2]], m = [middle(v[0], v[1]), middle(v[1], v[2]), middle(v[2], v[0])], c = m.filter((x) => x >= 0).length;
    if (c === 3) I.push(v[0], m[0], m[2], m[0], v[1], m[1], m[2], m[1], v[2], m[0], m[1], m[2]); else if (!c) I.push(...v);
    else if (c === 1) { const k = m.findIndex((x) => x >= 0), a = v[k], b = v[(k + 1) % 3], d = v[(k + 2) % 3]; I.push(a, m[k], d, m[k], b, d); }
    else { const k = m.findIndex((x) => x < 0), a = v[k], b = v[(k + 1) % 3], d = v[(k + 2) % 3], e = m[(k + 1) % 3], f = m[(k + 2) % 3]; I.push(e, d, f, a, b, e, a, e, f); }   // a-b whole
  }
  for (const l of shared.values()) if (l.length > 1) { const a = [0, 1, 2].map((c) => l.reduce((s, v) => s + P[3 * v + c], 0) / l.length); for (const v of l) for (let c = 0; c < 3; c++) P[3 * v + c] = a[c]; }
  return { pos: Float32Array.from(P), nrm: Float32Array.from(Q), uv: Float32Array.from(U), mat: Uint16Array.from(M), idx: Uint32Array.from(I) };
}
/** Triangles thinner than 1 : 20, and corners more than 12 degrees off their face, in percent. */
export function shape(g) { const p = g.pos; let thin = 0, off = 0; for (let t = 0; t < g.idx.length; t += 3) { const v = [g.idx[t], g.idx[t + 1], g.idx[t + 2]], e = [0, 1, 2].map((k) => [0, 1, 2].map((c) => p[3 * v[(k + 1) % 3] + c] - p[3 * v[k] + c])), n = [e[0][1] * e[1][2] - e[0][2] * e[1][1], e[0][2] * e[1][0] - e[0][0] * e[1][2], e[0][0] * e[1][1] - e[0][1] * e[1][0]], A = Math.hypot(...n) || 1e-12, L = Math.max(...e.map((x) => Math.hypot(...x))); if ((L * L) / A > 20) thin++; if (v.some((i) => (n[0] * g.nrm[3 * i] + n[1] * g.nrm[3 * i + 1] + n[2] * g.nrm[3 * i + 2]) / A < 0.978)) off++; } const T = g.idx.length / 300; return `thin ${(thin / T).toFixed(1)}% bent ${(off / T).toFixed(1)}%`; }
// ---- what the cars in the distance are: their outer shell and four wheels, nothing else
/** Blocks for a depth map that stop the eye where nothing of the shell is left to see: in the arches behind the wheels, behind the grille, in the cabin. pivots of the wheels, their radius and width, the car's box. */
export function plugs({ pivots, radius, tyreW, box }) {
  const P = [], I = [], n = 28, [a, z] = box, mid = (a[2] + z[2]) / 2;
  for (const w of pivots) { const s = Math.sign(w[0]), x1 = w[0] - s * tyreW * 0.42, x0 = s * 0.3, b = P.length / 3; for (let i = 0; i < n; i++) { const q = (i / n) * 2 * Math.PI, y = w[1] + Math.sin(q) * radius * 1.3, v = w[2] + Math.cos(q) * radius * 1.3; P.push(x1, y, v, x0, y, v); } P.push(x1, w[1], w[2]); for (let i = 0; i < n; i++) { const p = b + 2 * i, q = b + 2 * ((i + 1) % n); I.push(p, q, p + 1, q, q + 1, p + 1, p, q, b + 2 * n); } }
  for (const [x, y0, y1, z0, z1] of [[0.52, 0.2, 0.7, a[2] + 0.12, z[2] - 0.14], [0.6, 0.2, z[1] * 0.72, mid - 0.5, mid + 0.9]]) { const b = P.length / 3; for (const u of [-x, x]) for (const v of [y0, y1]) for (const w of [z0, z1]) P.push(u, v, w); for (const f of [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]) I.push(b + f[0], b + f[1], b + f[2], b + f[0], b + f[2], b + f[3]); }
  return { pos: Float32Array.from(P), idx: Uint32Array.from(I) };
}
/** Only the triangles one sees from beside or above, and none of those inside a wheel's arch. */
export function outside(g, dm, { pivots, radius, tyreW }, tol = 0.012) {
  const p = g.pos, idx = [], maps = dm.maps.filter((m) => m.d[1] > -0.04);
  for (let t = 0; t < g.idx.length; t += 3) {
    const [a, b, c] = [3 * g.idx[t], 3 * g.idx[t + 1], 3 * g.idx[t + 2]], u = [0, 1, 2].map((k) => p[b + k] - p[a + k]), v = [0, 1, 2].map((k) => p[c + k] - p[a + k]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1, m = [0, 1, 2].map((k) => (p[a + k] + p[b + k] + p[c + k]) / 3);
    if (n[1] / l < -0.75) continue; if (pivots.some((w) => { const y = m[1] - w[1], z = m[2] - w[2], r = Math.hypot(y, z); if (w[0] * m[0] < 0 || r > radius * 1.34) return false; const deep = Math.abs(m[0]) < Math.abs(w[0]) - tyreW * 0.3; return deep || (n[1] * y + n[2] * z) / (l * r) < -0.6; })) continue;   // (the plug behind the wheel, and the arch's own inside, which looks at the axle)
    const spots = [m, ...[a, b, c].map((q) => [0, 1, 2].map((k) => (p[q + k] + m[k]) / 2))]; let seen = 0; for (const q of maps) { if ((q.d[0] * n[0] + q.d[1] * n[1] + q.d[2] * n[2]) / l < 0.08) continue; for (const s of spots) if (dm.probe(q, s[0] + (n[0] / l) * 0.006, s[1] + (n[1] / l) * 0.006, s[2] + (n[2] / l) * 0.006) > -tol) { seen++; break; } if (seen > 1) break; } if (seen > 1) idx.push(g.idx[t], g.idx[t + 1], g.idx[t + 2]);
  }
  return { ...g, idx: Uint32Array.from(idx) };
}
/** A black band round the upper part of each wheel, just inside its face: with the arches' insides gone one would look through the car there. */
export function bands({ pivots, radius, tyreW }, n = 9) {
  const pos = [], nrm = [], idx = []; for (const w of pivots) { const s = Math.sign(w[0]), x = w[0] + s * tyreW * 0.22, b = pos.length / 3; for (let i = 0; i <= n; i++) { const a = -0.35 + (i / n) * (Math.PI + 0.7); for (const r of [0.93, 1.32]) { pos.push(x, Math.max(0.2, w[1] + Math.sin(a) * radius * r), w[2] + Math.cos(a) * radius * r); nrm.push(s, 0, 0); } } for (let i = 0; i < n; i++) { const [p, q, r, t] = [0, 1, 2, 3].map((k) => b + 2 * i + k); idx.push(...(s > 0 ? [p, r, q, q, r, t] : [p, q, r, q, t, r])); } }
  const u = [1, 2].map((k) => pos.slice(3 * idx[k], 3 * idx[k] + 3).map((v, i) => v - pos[3 * idx[0] + i])), nx = u[0][1] * u[1][2] - u[0][2] * u[1][1]; if (nx * nrm[3 * idx[0]] < 0) for (let i = 0; i < idx.length; i += 3) [idx[i + 1], idx[i + 2]] = [idx[i + 2], idx[i + 1]];
  return { pos: Float32Array.from(pos), nrm: Float32Array.from(nrm), uv: new Float32Array((pos.length / 3) * 2), mat: new Uint16Array(pos.length / 3), idx: Uint32Array.from(idx) };
}
