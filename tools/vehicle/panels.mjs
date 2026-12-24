// Parts the bake cuts out or measures on the source cars: the rear doors (they open when somebody gets in), the place for the rear
// number plate, and the outline of the wheel arches, sills and bumpers that the wide-body kits (src/vehicle/wideBody.ts) are fitted to.
import { K } from './kinds.mjs';
/** Outermost |x| of the body on one side, looked at square from that side: a grid of step metres over (z, y). */
export function sideView(meshes, side, step = 0.004) {
  const z0 = -2.8, y0 = 0, W = Math.round(5.6 / step), H = Math.round(1.7 / step), X = new Float32Array(W * H).fill(-1);
  for (const g of meshes) for (let t = 0; t < g.idx.length; t += 3) {
    const v = [0, 1, 2].map((k) => { const i = 3 * g.idx[t + k]; return [(g.pos[i + 2] - z0) / step, (g.pos[i + 1] - y0) / step, g.pos[i] * side]; }); if (v[0][2] < 0.2 && v[1][2] < 0.2 && v[2][2] < 0.2) continue;
    const A = (v[1][0] - v[0][0]) * (v[2][1] - v[0][1]) - (v[2][0] - v[0][0]) * (v[1][1] - v[0][1]); if (Math.abs(A) < 1e-9) continue;
    const a0 = Math.max(0, Math.floor(Math.min(v[0][0], v[1][0], v[2][0]))), a1 = Math.min(W - 1, Math.ceil(Math.max(v[0][0], v[1][0], v[2][0]))), b0 = Math.max(0, Math.floor(Math.min(v[0][1], v[1][1], v[2][1]))), b1 = Math.min(H - 1, Math.ceil(Math.max(v[0][1], v[1][1], v[2][1])));
    for (let y = b0; y <= b1; y++) for (let x = a0; x <= a1; x++) { const u = ((x - v[0][0]) * (v[2][1] - v[0][1]) - (v[2][0] - v[0][0]) * (y - v[0][1])) / A, w = ((v[1][0] - v[0][0]) * (y - v[0][1]) - (x - v[0][0]) * (v[1][1] - v[0][1])) / A; if (u < -0.01 || w < -0.01 || u + w > 1.01) continue; const d = v[0][2] + u * (v[1][2] - v[0][2]) + w * (v[2][2] - v[0][2]), q = y * W + x; if (d > X[q]) X[q] = d; }
  }
  return (z, y) => { const a = Math.round((z - z0) / step), b = Math.round((y - y0) / step); return a < 0 || b < 0 || a >= W || b >= H ? -1 : X[b * W + a]; };
}
/** What the wide body is fitted to, right side, metres: per axle [angle, lip radius, x at the lip, +3, +6, +9, +12 cm], the sill, nose and tail. */
export function outline(meshes, pivots) {
  const at = sideView(meshes, 1), r3 = (v) => +v.toFixed(4), arches = [1, 3].map((w) => {
    const [, cy, cz] = pivots[w], R = [], near = (r, a) => at(cz + Math.cos(a) * r, cy + Math.sin(a) * r);
    for (let d = -36; d <= 216; d += 6) { const a = (d * Math.PI) / 180; let lip = 0; for (let r = 0.3; r < 0.52; r += 0.002) if (near(r, a) > 0.66 && near(r + 0.012, a) > 0.66) { lip = r; break; } if (!lip) continue; if (cy + Math.sin(a) * lip < 0.16) continue; const x = [0, 0.03, 0.06, 0.09, 0.12].map((e) => near(lip + 0.004 + e, a)); R.push([d, lip, ...x]); }
    // little gaps and steps out of it: median of three, twice
    for (let p = 0; p < 2; p++) { const S = R.map((q) => [...q]); for (let i = 1; i < R.length - 1; i++) for (let k = 1; k < 7; k++) R[i][k] = [S[i - 1][k], S[i][k], S[i + 1][k]].sort((a, b) => a - b)[1]; } return R.map((q) => q.map(r3));
  });
  const sill = []; for (let z = pivots[1][2] + 0.36; z <= pivots[3][2] - 0.34; z += 0.08) { let y = 0; for (let h = 0.08; h < 0.6; h += 0.004) if (at(z, h) > 0.68) { y = h; break; } if (y) sill.push([r3(z), r3(y), r3(Math.max(at(z, y + 0.012), at(z, y + 0.03)))]); }
  // nose and tail from below: how far out the bodywork goes at each x, and its lower edge
  const end = (s) => { const o = []; for (let x = 0; x <= 0.86; x += 0.06) { let z = 0, y = 9; for (const g of meshes) for (let i = 0; i < g.pos.length; i += 3) { const p = g.pos; if (Math.abs(Math.abs(p[i]) - x) > 0.035 || p[i + 1] > 0.5 || p[i + 2] * s < 1.4) continue; if (p[i + 2] * s > z) z = p[i + 2] * s; } for (const g of meshes) for (let i = 0; i < g.pos.length; i += 3) { const p = g.pos; if (Math.abs(Math.abs(p[i]) - x) > 0.035 || p[i + 2] * s < z - 0.09) continue; if (p[i + 1] < y) y = p[i + 1]; } if (z) o.push([r3(x), r3(z * s), r3(y)]); } return o; };
  // the edge of the boot lid, for a lip or a wing: x, y, z of the highest point near the tail
  const deck = []; for (let x = 0; x <= 0.66; x += 0.06) { let best = null; for (const g of meshes) for (let i = 0; i < g.pos.length; i += 3) { const p = g.pos; if (Math.abs(Math.abs(p[i]) - x) > 0.03 || p[i + 1] < 0.75) continue; const q = p[i + 2] + p[i + 1] * 1.1; if (!best || q > best[3]) best = [x, p[i + 1], p[i + 2], q]; } if (best) deck.push(best.slice(0, 3).map(r3)); }
  return { front: arches[0], rear: arches[1], sill, nose: end(-1), tail: end(1), deck };
}
/** The rear doors: which triangles go with them. list: [{ g, m }] of the finished surface; paint: the source's painted soups. Returns a
 *  test (g, m, t) -> 0 | 1 (left) | 2 (right) and the hinges. */
export function rearDoors(paint, pivots) {
  const found = [null, null];
  const groups = (s) => {
    const P = s.pos, id = new Map(), re = new Int32Array(P.length / 3); for (let i = 0; i < re.length; i++) { const q = `${Math.round(P[3 * i] * 2000)},${Math.round(P[3 * i + 1] * 2000)},${Math.round(P[3 * i + 2] * 2000)}`; if (!id.has(q)) id.set(q, id.size); re[i] = id.get(q); }
    const u = Int32Array.from({ length: id.size }, (_, i) => i), f = (i) => { while (u[i] !== i) i = u[i] = u[u[i]]; return i; }; for (let t = 0; t < s.idx.length; t += 3) { const a = f(re[s.idx[t]]); u[f(re[s.idx[t + 1]])] = a; u[f(re[s.idx[t + 2]])] = f(a); }
    const G = new Map(); for (let t = 0; t < s.idx.length; t += 3) { const g = f(re[s.idx[t]]), b = G.get(g) ?? G.set(g, { t: [], l: [9, 9, 9], h: [-9, -9, -9] }).get(g); b.t.push(t); for (let q = 0; q < 3; q++) for (let w = 0; w < 3; w++) { const v = P[3 * s.idx[t + q] + w]; b.l[w] = Math.min(b.l[w], v); b.h[w] = Math.max(b.h[w], v); } }
    return G;
  };
  for (const s of paint) {
    const G = groups(s);
    for (const b of G.values()) for (const k of [0, 1]) { const sg = k ? 1 : -1, x0 = k ? b.l[0] : -b.h[0], x1 = k ? b.h[0] : -b.l[0]; if (x0 < 0.5 || x1 < 0.82 || b.l[2] < 0.12 || b.l[2] > 0.42 || b.h[2] < 0.85 || b.h[2] > 1.6 || b.l[1] > 0.42 || b.h[1] < 0.9) continue; if (!found[k] || b.t.length > found[k].n) found[k] = { n: b.t.length, s, b, sg }; }
  }
  if (!found[0] || !found[1]) { for (const s of paint) for (const [n, b] of groups(s)) if (b.t.length > 30 && Math.max(Math.abs(b.l[0]), Math.abs(b.h[0])) > 0.8) console.log('  no door:', b.t.length, b.l.map((v) => +v.toFixed(2)).join(' '), '|', b.h.map((v) => +v.toFixed(2)).join(' '), n); return null; }
  const S = 0.01, Z0 = -0.2, W = 220, H = 160, door = found.map(({ s, b, sg }) => {
    const M = new Uint8Array(W * H), P = s.pos; for (const t of b.t) { const v = [0, 1, 2].map((k) => { const i = 3 * s.idx[t + k]; return [(P[i + 2] - Z0) / S, P[i + 1] / S]; }), A = (v[1][0] - v[0][0]) * (v[2][1] - v[0][1]) - (v[2][0] - v[0][0]) * (v[1][1] - v[0][1]); const lo = [0, 1].map((k) => Math.max(0, Math.floor(Math.min(v[0][k], v[1][k], v[2][k])))), hi = [0, 1].map((k) => Math.ceil(Math.max(v[0][k], v[1][k], v[2][k]))); for (let y = lo[1]; y <= Math.min(H - 1, hi[1]); y++) for (let x = lo[0]; x <= Math.min(W - 1, hi[0]); x++) { if (Math.abs(A) < 1e-9) continue; const u = ((x + 0.5 - v[0][0]) * (v[2][1] - v[0][1]) - (v[2][0] - v[0][0]) * (y + 0.5 - v[0][1])) / A, w = ((v[1][0] - v[0][0]) * (y + 0.5 - v[0][1]) - (x + 0.5 - v[0][0]) * (v[1][1] - v[0][1])) / A; if (u >= 0 && w >= 0 && u + w <= 1) M[y * W + x] = 1; } }
    // holes (handle, mouldings) filled along the rows
    for (let y = 0; y < H; y++) { let a = -1, e = -1; for (let x = 0; x < W; x++) if (M[y * W + x]) { if (a < 0) a = x; e = x; } for (let x = a; a >= 0 && x <= e; x++) M[y * W + x] = 1; }
    let belt = 0; for (let y = 0; y < H; y++) { let n = 0; for (let x = 0; x < W; x++) n += M[y * W + x]; if (n * S > 0.45) belt = y * S; }
    const row = Math.round((belt - 0.02) / S); let a = W, e = 0; for (let x = 0; x < W; x++) if (M[row * W + x]) { a = Math.min(a, x); e = Math.max(e, x); } const z0 = Z0 + a * S, z1 = Z0 + e * S; return { M, belt, z0, z1, sg, lo: b.l, hi: b.h, keys: new Set(b.t.map((t) => [0, 1, 2].map((k) => { const i = 3 * s.idx[t + k]; return `${Math.round(P[i] * 1000)},${Math.round(P[i + 1] * 1000)},${Math.round(P[i + 2] * 1000)}`; })).flat()) };
  });
  const test = (g, m, t) => {
    const p = g.pos, v = [g.idx[t], g.idx[t + 1], g.idx[t + 2]].map((i) => 3 * i), x = (p[v[0]] + p[v[1]] + p[v[2]]) / 3, y = (p[v[0] + 1] + p[v[1] + 1] + p[v[2] + 1]) / 3, z = (p[v[0] + 2] + p[v[1] + 2] + p[v[2] + 2]) / 3, k = x > 0 ? 1 : 0, d = door[k], ax = Math.abs(x); if (ax < 0.5) return 0;
    if (m.kind === K.paint) { if (ax < Math.min(Math.abs(d.lo[0]), Math.abs(d.hi[0])) - 0.02) return 0; for (const i of v) if (!d.keys.has(`${Math.round(p[i] * 1000)},${Math.round(p[i + 1] * 1000)},${Math.round(p[i + 2] * 1000)}`)) { const a = Math.round((z - Z0) / S - 0.5), b = Math.round(y / S - 0.5); if (!(a > 2 && b >= 0 && a < W - 2 && b < H && d.M[b * W + a - 2] && d.M[b * W + a + 2] && ax > 0.72)) return 0; } return k + 1; }
    if (y > d.belt - 0.015) return z > d.z0 - 0.005 && z < d.z1 - 0.03 - Math.max(0, y - d.belt) * 0.55 && y < d.belt + 0.46 && ax > 0.52 && (m.slot === 'glass' || ax > 0.55) ? k + 1 : 0;
    const a = Math.round((z - Z0) / S - 0.5), b = Math.round(y / S - 0.5); return a >= 0 && b >= 0 && a < W && b < H && d.M[b * W + a] && a + 5 < W && d.M[b * W + a + 5] && ax > 0.62 ? k + 1 : 0;   // the lip of the wheel arch stays with the body
  };
  const hinge = door.map((d) => [d.sg * (Math.max(Math.abs(d.lo[0]), Math.abs(d.hi[0])) - 0.07), 0, d.lo[2] + 0.02]); void pivots;
  return { test, hinge, door: door.map((d) => { const cols = []; const top = Math.round((d.belt - 0.03) / S); for (let i = 0; i <= 10; i++) { const x = Math.round((d.z0 + 0.02 + ((d.z1 - d.z0 - 0.05) * i) / 10 - Z0) / S); let lo = -1; for (let y = 0; y < top; y++) if (d.M[y * W + x]) { lo = y; break; } if (lo >= 0) cols.push([Z0 + x * S, lo * S + 0.02, top * S]); } return { z0: d.lo[2], z1: d.hi[2], y0: d.lo[1], belt: d.belt, x: Math.max(Math.abs(d.lo[0]), Math.abs(d.hi[0])), cols }; }) };
}
