// The cars that stand in the car parks. Each is an outer shell with four plain wheels (no floor, no insides), and wears photographs of the full model (public/vehicle,
// all of the original's triangles): from the side, from above, from the front and from behind: colour, what is paint or metal and how rough, and the
// directions of the surface. -> public/city/lotcars.bin.gz (bodies, directions), lotcars.webp (colour, black where paint is), lotcars.mask.webp (paint and its shade, metal, rough) and
// the same two at half the size for phones (lotcars.lite*.webp); read by src/city/lots.ts. Rerun after a new bake of the cars:
//   node tools/city/lotcars.mjs [model…]   (with models: only a look at these, shots/mesh/lot_<model>.png)
import fs from 'node:fs'; import zlib from 'node:zlib'; import { spawnSync } from 'node:child_process';
import { bands, cloud, depthMaps, dirs, dropBits, hull, outside, plugs, simplify, weld } from '../vehicle/mesh.mjs';
const V = 'public/vehicle/', TMP = 'shots/tmp/', PY = 'D:/rally/geo/.venv/Scripts/python.exe', cars = JSON.parse(fs.readFileSync(V + 'cars.json', 'utf8')), only = process.argv.slice(2);
/** The order src/city/lots.ts knows them in. */
const MODELS = ['rav4', 'q5', 'bmw', 'wrx', 'altima', 'mazda3'], FAR = 700, NEAR = 3000, T = 1024, SS = 3, COLS = 3, S = 3;
const KIND = { paint: 1, tyre: 4, window: 5, lens: 6, redlens: 7, plate: 13 };
/** A plate from afar: pale, a row of dark figures nobody can read, a warm strip above. */
const plate = (u, v, k) => { const f = ((u - 0.1) / 0.8) * 7, i = Math.floor(f), x = f - i, on = v > 0.3 && v < 0.72 && f > 0 && f < 7 && i !== 3 && x > 0.18 && x < 0.86 && ((x < 0.4 || x > 0.64) || (i * 5 + Math.floor((v - 0.3) * 7.1)) % 2 === 0); return on ? [0.03, 0.03, 0.06][k] : v > 0.78 && Math.abs(u - 0.5) < 0.3 ? [0.5, 0.2, 0.08][k] : 0.62; };
/** As src/vehicle/carData.ts reads them. */
function decode(b, pack) {
  let o = 0; const out = {}, i16 = (n, s) => { const a = new Int16Array(n * s), hi = o, lo = o + n * s; for (let c = 0; c < s; c++) { let q = 0; for (let i = 0; i < n; i++) { const z = (b[hi + c * n + i] << 8) | b[lo + c * n + i]; q = ((q + ((z >> 1) ^ -(z & 1))) << 16) >> 16; a[i * s + c] = q; } } o += 2 * n * s; return a; };
  const u8 = (n, s) => { const a = new Uint8Array(n * s); for (let c = 0; c < s; c++) { let q = 0; for (let i = 0; i < n; i++) { q = (q + b[o + c * n + i]) & 255; a[i * s + c] = q; } } o += n * s; return a; };
  for (const k in pack.meshes) { const { v, i } = pack.meshes[k], pos = i16(v, 3), nrm = i16(v, 3), uv = new Uint16Array(i16(v, 2).buffer), col = u8(v, 4), par = u8(v, 4), idx = new Uint32Array(i); let next = 0; for (let t = 0; t < i; t++) { const d = b[o + t] | (b[o + i + t] << 8) | (b[o + 2 * i + t] << 16); idx[t] = next - d; if (!d) next++; } o += 3 * i; out[k] = { pos: Float32Array.from(pos, (x) => (x / 32767) * pack.q), nrm: Float32Array.from(nrm, (x) => x / 2047), uv, col, par, idx }; }
  return out;
}
const python = (code, ...a) => { const r = spawnSync(PY, ['-X', 'utf8', '-c', code, ...a.map(String)], { encoding: 'utf8' }); if (r.status) throw new Error(r.stderr); return r.stdout; };
// ---- where each view lies on a car's square of 1024 pixels: [axis it looks along, sign of the normals it shows, metres -> pixels]
let PX = 190, H0 = 1.84;   // set for each car, so that it fills its square
const sideH = 330, topH = 366, y1 = sideH + topH;
const VIEWS = [
  { axis: 0, box: [0, 0, T, sideH], at: (x, y, z, m) => [(z - m) * PX + T / 2, (H0 - y) * PX] },                             // 0 the side (the left one; the right one wears it mirrored)
  { axis: 1, box: [0, sideH, T, y1], at: (x, y, z, m) => [(z - m) * PX + T / 2, sideH + topH / 2 + x * PX * 0.94] },          // 1 from above
  { axis: 2, box: [0, y1, 418, T], at: (x, y, z) => [209 + x * PX, y1 + (H0 - y) * PX * 0.98] },                              // 2 the front
  { axis: 2, box: [418, y1, 836, T], at: (x, y, z) => [627 + x * PX, y1 + (H0 - y) * PX * 0.98] },                            // 3 the back
  { axis: 0, box: [838, y1, T, y1 + 96], at: (x, y, z, m, c) => [931 + (z - c[2]) * PX, y1 + 48 - (y - c[1]) * PX] },         // 4 the mirror, which stands before the window in the first
  { axis: 0, box: [840, y1 + 100, T, y1 + 284], at: (x, y, z, m, c, r) => [932 + ((z - c[2]) / r) * 88, y1 + 192 - ((y - c[1]) / r) * 88] },   // 5 a wheel
];
const RUBBER = [848, T - 22], BLACK = [900, T - 22];   // two plain spots
function photograph(name) {
  const I = cars[name], whole = I.whole && fs.existsSync(`${V}${name}.h.binz`), pack = whole ? I.whole : I.lod0, M = decode(zlib.gunzipSync(fs.readFileSync(`${V}${name}.${whole ? 'h' : 0}.binz`)), pack);
  const size = python("import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB');open(sys.argv[2],'wb').write(im.tobytes());print(im.width,im.height)", `${V}${name}.webp`, TMP + 'lotatlas.raw').trim().split(' ').map(Number), atlas = fs.readFileSync(TMP + 'lotatlas.raw');
  const body = Object.keys(M).filter((k) => !/^(wheel|cal|lining|panel)/.test(k)).map((k) => M[k]), mid = (I.box[0][2] + I.box[1][2]) / 2, W = I.pivots[0], R = I.radius; H0 = I.box[1][1] + 0.05; PX = Math.min(192, (sideH - 2) / (H0 - 0.1), (T - 10) / (I.box[1][2] - I.box[0][2] + 0.04), (topH - 4) / 0.94 / (2 * I.box[1][0] + 0.04), 208 / (I.box[1][0] + 0.02)); console.log('  pixels a metre', PX.toFixed(0));
  // the mirrors: what stands out beside the windows
  const tall = I.box[1][1]; let wide = 0; for (const m of body) for (let i = 0; i < m.pos.length; i += 3) if (m.pos[i + 1] > 0.35 * tall && m.pos[i + 1] < 0.55 * tall && Math.abs(m.pos[i + 2] - mid) < 0.5) wide = Math.max(wide, Math.abs(m.pos[i]));
  const out = (x, y, z) => y > 0.56 * tall && y < 0.9 * tall && z < mid + 0.2 && Math.abs(x) > wide + 0.012, mc = [0, 0, 0]; let mn = 0; for (const m of body) for (let i = 0; i < m.pos.length; i += 3) if (m.pos[i] < 0 && out(m.pos[i], m.pos[i + 1], m.pos[i + 2])) { for (let k = 0; k < 3; k++) mc[k] += m.pos[i + k]; mn++; } if (mn) for (let k = 0; k < 3; k++) mc[k] /= mn;
  const N = T * SS, Z = new Float32Array(N * N).fill(-1e9), lens = new Float32Array(N * N).fill(-1e9), C = new Float32Array(N * N * 3), D = new Float32Array(N * N * 3), Q = new Float32Array(N * N * 3);   // depth, cover glass, colour (linear), direction, [paint, metal, rough]
  const shoot = (m, v, w, use, flip) => {
    const { axis, box, at } = VIEWS[v], P = m.pos, s = v === 1 || v === 3 ? 1 : -1, b = box.map((x) => x * SS), centre = v === 4 ? mc : W, X = new Float32Array(P.length / 3), Y = new Float32Array(P.length / 3); for (let i = 0; i < X.length; i++) { const q = at(P[3 * i], P[3 * i + 1], P[3 * i + 2], mid, centre, R); X[i] = q[0] * SS; Y[i] = q[1] * SS; }
    for (let t = 0; t < m.idx.length; t += 3) {
      const a = m.idx[t], e = m.idx[t + 1], c = m.idx[t + 2], xa = X[a], ya = Y[a], xb = X[e], yb = Y[e], xc = X[c], yc = Y[c], A = (xb - xa) * (yc - ya) - (xc - xa) * (yb - ya); if (Math.abs(A) < 1e-7) continue; if (use && !use((P[3 * a] + P[3 * e] + P[3 * c]) / 3, (P[3 * a + 1] + P[3 * e + 1] + P[3 * c + 1]) / 3, (P[3 * a + 2] + P[3 * e + 2] + P[3 * c + 2]) / 3)) continue;
      const lid = m.par[4 * a + 2], kind = lid === KIND.lens && P[3 * a + 1] > 0.62 * I.box[1][1] ? KIND.window : lid; if (s * (m.nrm[3 * a + axis] + m.nrm[3 * e + axis] + m.nrm[3 * c + axis]) < (kind === KIND.paint ? -0.6 : 0.02)) continue;   // the back of something: the inner skin of a door lies right behind the paint
      const x0 = Math.max(b[0], Math.ceil(Math.min(xa, xb, xc) - 0.5)), x1 = Math.min(b[2] - 1, Math.floor(Math.max(xa, xb, xc) - 0.5)), y0 = Math.max(b[1], Math.ceil(Math.min(ya, yb, yc) - 0.5)), y1_ = Math.min(b[3] - 1, Math.floor(Math.max(ya, yb, yc) - 0.5)), f = 1 / A;
      for (let y = y0; y <= y1_; y++) for (let x = x0; x <= x1; x++) {
        const px = x + 0.5, py = y + 0.5, w1 = ((px - xa) * (yc - ya) - (xc - xa) * (py - ya)) * f, w2 = ((xb - xa) * (py - ya) - (px - xa) * (yb - ya)) * f, w0 = 1 - w1 - w2; if (w1 < 0 || w2 < 0 || w0 < 0) continue;
        const z = s * (P[3 * a + axis] * w0 + P[3 * e + axis] * w1 + P[3 * c + axis] * w2) + (kind === KIND.paint ? 0.002 : 0), q = y * N + x; if (kind === KIND.lens) { if (z > lens[q]) lens[q] = z; continue; } if (z <= Z[q]) continue; Z[q] = z;
        const u = Math.min(size[0] - 1, Math.floor(((m.uv[2 * a] * w0 + m.uv[2 * e] * w1 + m.uv[2 * c] * w2) / 65535) * size[0])), v_ = Math.min(size[1] - 1, Math.floor(((m.uv[2 * a + 1] * w0 + m.uv[2 * e + 1] * w1 + m.uv[2 * c + 1] * w2) / 65535) * size[1])), tx = 3 * (v_ * size[0] + u), pt = kind === KIND.paint, ao = (m.col[4 * a + 3] * w0 + m.col[4 * e + 3] * w1 + m.col[4 * c + 3] * w2) / 255;
        for (let k = 0; k < 3; k++) { D[3 * q + k] = m.nrm[3 * a + k] * w0 + m.nrm[3 * e + k] * w1 + m.nrm[3 * c + k] * w2; const g = ((m.col[4 * a + k] * w0 + m.col[4 * e + k] * w1 + m.col[4 * c + k] * w2) / 255) ** 2.2; C[3 * q + k] = pt ? 0 : kind === KIND.window ? 0.007 : kind === KIND.plate ? plate((m.col[4 * a] * w0 + m.col[4 * e] * w1 + m.col[4 * c] * w2) / 255, (m.col[4 * a + 1] * w0 + m.col[4 * e + 1] * w1 + m.col[4 * c + 1] * w2) / 255, k) : g * (atlas[tx + k] / 255) ** 2.2 * (kind === KIND.tyre ? 2.4 : 1) * (0.4 + 0.6 * ao); }
        if (s * D[3 * q + axis] < 0) for (let k = 0; k < 3; k++) D[3 * q + k] *= -1; Q[3 * q] = pt ? 0.35 + 0.65 * ao : 0; Q[3 * q + 1] = pt ? 0 : (m.par[4 * a] * w0 + m.par[4 * e] * w1 + m.par[4 * c] * w2) / 255; Q[3 * q + 2] = pt ? 0.16 : kind === KIND.window || kind === KIND.redlens ? 0.05 : (m.par[4 * a + 1] * w0 + m.par[4 * e + 1] * w1 + m.par[4 * c + 1] * w2) / 255;
      }
    }
  };
  for (const m of body) { shoot(m, 0, 0, (x, y, z) => x < (y < 0.4 ? -0.6 : -0.36) && !out(x, y, z)); shoot(m, 1, 0, (x, y) => y > 0.4 * tall); shoot(m, 2, 0, (x, y, z) => z < mid + 0.3); shoot(m, 3, 0, (x, y, z) => z > mid - 0.3); if (mn) shoot(m, 4, 0, (x, y, z) => x < 0 && out(x, y, z)); }
  for (const k of ['wheel', 'calF']) if (M[k]) shoot({ ...M[k], pos: M[k].pos.map((x, i) => x + W[i % 3]) }, 5);
  for (let q = 0; q < N * N; q++) if (lens[q] > Z[q] - 0.001 && Z[q] > -1e8) Q[3 * q + 2] = 0.06;   // behind the lamp's cover: as smooth as that
  // ---- three by three samples make a pixel; what nobody photographed takes on what lies beside it
  const c = new Float32Array(T * T * 3), d = new Float32Array(T * T * 3), p = new Float32Array(T * T * 3), have = new Uint8Array(T * T), sum = (a, b, i, q) => { for (let k = 0; k < 3; k++) a[3 * i + k] += b[3 * q + k]; };
  for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) { const i = y * T + x; let n = 0; for (let e = 0; e < SS; e++) for (let f = 0; f < SS; f++) { const q = (y * SS + e) * N + x * SS + f; if (Z[q] < -1e8) continue; n++; sum(c, C, i, q); sum(d, D, i, q); sum(p, Q, i, q); } if (n) { have[i] = 1; for (let k = 0; k < 3; k++) { c[3 * i + k] /= n; p[3 * i + k] /= n; } } }
  const spot = ([x, y], col, rough) => { for (let e = -7; e <= 7; e++) for (let f = -7; f <= 7; f++) { const i = (y + e) * T + x + f; have[i] = 1; for (let k = 0; k < 3; k++) { c[3 * i + k] = col; d[3 * i + k] = k === 0 ? -1 : 0; p[3 * i + k] = k === 2 ? rough : 0; } } }; spot(RUBBER, 0.028, 0.88); spot(BLACK, 0.006, 0.9);
  const seen = have.slice(); for (let r = 0; r < 24; r++) { const was = have.slice(); for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) { const i = y * T + x; if (was[i]) continue; let n = 0; for (const [e, f] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) { const X = x + e, Y = y + f, j = Y * T + X; if (X < 0 || Y < 0 || X >= T || Y >= T || !was[j]) continue; n++; sum(c, c, i, j); sum(p, p, i, j); const l = Math.hypot(d[3 * j], d[3 * j + 1], d[3 * j + 2]) || 1; for (let k = 0; k < 3; k++) d[3 * i + k] += d[3 * j + k] / l; } if (n) { have[i] = 1; for (let k = 0; k < 3; k++) { c[3 * i + k] /= n; p[3 * i + k] /= n; } } } }
  // depth at a place of a view, for the bodies
  const depth = (v, x, y, z) => { const [a, b] = VIEWS[v].at(x, y, z, mid, v === 4 ? mc : W, R), q = Math.floor(b * SS) * N + Math.floor(a * SS); return Z[q] > -1e8 ? Z[q] : -1e9; };
  return { I, body, c, d, p, seen, depth, mid, mc, out, W, R };
}
/** A closed body of about so many triangles, each with the view that sees it best. */
function shape(F, skin, want) {
  const to = (n) => { let lo = 5e-4, hi = 0.25, g = skin, err = 0; for (let i = 0; i < 14; i++) { const e = Math.sqrt(lo * hi), s = simplify(skin, e, 0.012, ['Prune'], 0); if (s.idx.length / 3 > n) lo = e; else { hi = err = e; g = s; } } return [g, err]; };   // the closed skin first: its cut edges would hold on to every little triangle
  let g, err, n = want * 1.3; for (let k = 0; k < 3; k++) { [g, err] = to(n); const all = g.idx.length / 3; g = dropBits(outside(g, F.dm, F.I, Math.max(0.03, err)), 0.12); const left = g.idx.length / 3; if (left > want * 0.92 && left < want * 1.05) break; n *= (want / left) * 0.98; } const hi = err;
  const tri = [], P = g.pos; let blind = 0; const why = {};
  for (let t = 0; t < g.idx.length; t += 3) {
    const v = [g.idx[t], g.idx[t + 1], g.idx[t + 2]], p = v.map((i) => [P[3 * i], P[3 * i + 1], P[3 * i + 2]]), a = [0, 1, 2].map((k) => p[1][k] - p[0][k]), b = [0, 1, 2].map((k) => p[2][k] - p[0][k]), n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], l = Math.hypot(...n) || 1; for (let k = 0; k < 3; k++) n[k] /= l;
    const c = [0, 1, 2].map((k) => (p[0][k] + p[1][k] + p[2][k]) / 3), right = n[0] > 0, aside = F.out(...c), high = c[1] > 0.64 * F.I.box[1][1] && Math.abs(c[0]) > 0.3, left = (q) => (right ? [-q[0], q[1], q[2]] : q);
    // what faces a view and lies on what that view saw
    const look = (near) => [[aside ? 4 : 0, Math.abs(n[0]) * 1.12], [1, n[1]], [2, -n[2] * (high ? 0.4 : 1)], [3, n[2] * (high ? 0.4 : 1)]].map(([w, s]) => { if (s < 0.12) return [w, -1]; let ok = 0; for (const m of [[1 / 3, 1 / 3, 1 / 3], [0.7, 0.15, 0.15], [0.15, 0.7, 0.15], [0.15, 0.15, 0.7]]) { let q = [0, 1, 2].map((k) => p[0][k] * m[0] + p[1][k] * m[1] + p[2][k] * m[2]); const side = w === 0 || w === 4; if (side) q = left(q); const z = q[side ? 0 : w === 1 ? 1 : 2] * (w === 1 || w === 3 ? 1 : -1); if (Math.abs(F.depth(w, ...q) - z) < near) ok++; } return [w, ok ? s * (0.1 + 0.9 * (ok / 4) ** 2) : -1]; }).sort((x, y) => y[1] - x[1])[0]; let view = look(0.045); if (view[1] < 0.2) view = look(0.11);
    const w = view[1] > 0 ? view[0] : -1; if (w < 0) { blind++; const k = c[1] < 0.24 ? 'low' : F.I.pivots.some((q) => Math.hypot(c[1] - q[1], c[2] - q[2]) < F.R * 1.45) ? 'arch' : 'else'; why[k] = (why[k] ?? 0) + 1; } tri.push(v.map((i, k) => ({ p: p[k], n: [g.nrm[3 * i], g.nrm[3 * i + 1], g.nrm[3 * i + 2]], w, right: (w === 0 || w === 4) && right, uv: w < 0 ? BLACK : VIEWS[w].at(...(w === 0 || w === 4 ? left(p[k]) : p[k]), F.mid, w === 4 ? F.mc : F.W, F.R) })));
  }
  console.log('   ', tri.length, 'triangles, error mm', (hi * 1e3).toFixed(1), 'in no picture', blind, JSON.stringify(why)); return tri;
}
/** Four wheels: a tread, the sidewall falling away to it, and the photographed face (a little inside the tyre when it is close). */
function wheels(F, n, fine) {
  const tri = [], half = F.I.tyreW / 2, r = F.R; for (const w of F.I.pivots) {
    const s = Math.sign(w[0]), x1 = w[0] + s * half, x0 = w[0] - s * half, at = (a, R, x) => [x, w[1] + Math.sin(a) * R, w[2] + Math.cos(a) * R], put = (l) => tri.push(s > 0 ? l : [l[0], l[2], l[1]]);
    const tread = (a, R, x) => ({ p: at(a, R, x), n: [0, Math.sin(a), Math.cos(a)], w: -1, right: false, uv: RUBBER }), face = (a, R, x) => ({ p: at(a, R, x), n: [s, 0, 0], w: 5, right: s > 0, uv: [932 + Math.cos(a) * (R / r) * 88, y1 + 192 - Math.sin(a) * (R / r) * 88] });
    const ring = fine ? [[r * 0.985, x1 - s * 0.012], [r * 0.93, x1], [r * 0.74, x1 - s * 0.004], [r * 0.7, x1 - s * 0.03]] : [[r * 0.985, x1 - s * 0.004]];
    for (let k = 0; k < n; k++) {
      const a = (k / n) * 2 * Math.PI, b = ((k + 1) / n) * 2 * Math.PI, xt = ring[0][1]; put([tread(a, r, xt), tread(b, r, xt), tread(b, r, x0)]); put([tread(a, r, xt), tread(b, r, x0), tread(a, r, x0)]);
      let out = [r, xt]; for (const q of ring) { if (out[0] !== q[0]) { put([face(a, q[0], q[1]), face(b, out[0], out[1]), face(a, out[0], out[1])]); put([face(a, q[0], q[1]), face(b, q[0], q[1]), face(b, out[0], out[1])]); } out = q; } put([face(a, out[0], out[1]), face((a + b) / 2, 0, out[1]), face(b, out[0], out[1])]);
    }
  } return tri;
}
const COLS_ = COLS * T, ROWS = Math.ceil(MODELS.length / COLS) * T, sheet = [0, 1].map(() => Buffer.alloc(COLS_ * ROWS * 3)), H = T / 2, dirsOut = Buffer.alloc((COLS_ / 2) * (ROWS / 2) * 2, 128), head = [], parts = [];
for (const [m, name] of MODELS.entries()) {
  if (only.length && !only.includes(name)) continue; console.log(name); const F = photograph(name), ox = (m % COLS) * T, oy = Math.floor(m / COLS) * T, srgb = (x) => Math.round(Math.min(1, Math.max(0, x)) ** (1 / 2.2) * 255);
  for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) { const i = y * T + x, o = 3 * ((oy + y) * COLS_ + ox + x); for (let k = 0; k < 3; k++) { sheet[0][o + k] = srgb(F.c[3 * i + k]); sheet[1][o + k] = Math.round(Math.min(1, Math.max(0, F.p[3 * i + k])) * 255); } }
  // the two directions within the picture; the third follows from them
  const plane = (x, y) => (y < sideH ? [2, 1] : y < y1 ? [0, 2] : x < 836 ? [0, 1] : [2, 1]); for (let y = 0; y < H; y++) for (let x = 0; x < H; x++) { const n = [0, 0, 0]; for (const [e, f] of [[0, 0], [1, 0], [0, 1], [1, 1]]) for (let k = 0; k < 3; k++) n[k] += F.d[3 * ((2 * y + f) * T + 2 * x + e) + k]; const l = Math.hypot(...n), [a, b] = plane(2 * x, 2 * y), o = 2 * ((oy / 2 + y) * (COLS_ / 2) + ox / 2 + x); if (l) { dirsOut[o] = Math.round(((n[a] / l) * 0.5 + 0.5) * 255); dirsOut[o + 1] = Math.round(((n[b] / l) * 0.5 + 0.5) * 255); } }
  // the closed skin round everything but the wheels, drawn onto the surface
  let n = 0, k = 0; for (const b of F.body) { n += b.pos.length; k += b.idx.length; } const pos = new Float32Array(n), nrm = new Float32Array(n), idx = new Uint32Array(k), shade = new Uint8Array(n / 3); n = k = 0; for (const b of F.body) { pos.set(b.pos, n); nrm.set(b.nrm, n); for (let i = 0; i < b.idx.length; i++) idx[k + i] = b.idx[i] + n / 3; for (let i = 0; i < b.pos.length / 3; i++) shade[n / 3 + i] = b.col[4 * i + 3]; n += b.pos.length; k += b.idx.length; }
  const all = { pos, nrm, idx, mat: new Uint16Array(n / 3), uv: Float32Array.from({ length: (n / 3) * 2 }, (_, i) => shade[i >> 1] / 255) }, plug = plugs(F.I), dm = depthMaps(Float32Array.from([...pos, ...plug.pos]), Uint32Array.from([...idx, ...plug.idx.map((i) => i + n / 3)]), dirs(110, -0.35), 640), sill = 0.21, skin = dropBits(weld(hull(dm, 0.02, sill, 0.017), 1e-4, 80), 0.1), near = cloud([all], 0.012);
  const ao = new Float32Array(skin.pos.length / 3).fill(0.4); for (let i = 0; i < ao.length; i++) { const o = 3 * i, q = near(skin.pos[o], skin.pos[o + 1], skin.pos[o + 2], skin.nrm[o], skin.nrm[o + 1], skin.nrm[o + 2], 0.35); if (!q) continue; ao[i] = q[7]; for (let e = 0; e < 3; e++) skin.nrm[o + e] = q[3 + e]; if (Math.hypot(q[0] - skin.pos[o], q[1] - skin.pos[o + 1], q[2] - skin.pos[o + 2]) < 0.04 && (skin.pos[o + 1] > 0.3 || (skin.nrm[o + 1] > -0.4 && skin.pos[o + 1] > 0.235))) for (let e = 0; e < 3; e++) skin.pos[o + e] = skin.pos[o + e] * 0.1 + q[e] * 0.9; } F.dm = dm; console.log('  skin', skin.idx.length / 3);
  const shadeAt = (p) => { let b = 1e9, a = 1; for (let i = 0; i < ao.length; i++) { const d = (skin.pos[3 * i] - p[0]) ** 2 + (skin.pos[3 * i + 1] - p[1]) ** 2 + (skin.pos[3 * i + 2] - p[2]) ** 2; if (d < b) { b = d; a = ao[i]; } } return a; }, known = new Map();
  const g = bands(F.I), arch = []; for (let t = 0; t < g.idx.length; t += 3) arch.push([0, 1, 2].map((k) => { const i = 3 * g.idx[t + k]; return { p: [...g.pos.subarray(i, i + 3)], n: [...g.nrm.subarray(i, i + 3)], w: -1, right: false, uv: BLACK }; }));
  const lod = [[...shape(F, skin, FAR), ...arch, ...wheels(F, 10, false)], [...shape(F, skin, NEAR), ...arch, ...wheels(F, 26, true)]];
  for (const l of lod) {
    const b = Buffer.alloc(l.length * 3 * 16); let o = 0; const i16 = (v) => Math.max(-32767, Math.min(32767, Math.round((v / S) * 32767))), i8 = (v) => Math.max(-127, Math.min(127, Math.round(v * 127)));
    for (const t of l) for (const v of t) { const key = v.p.join(); let a = known.get(key); if (a === undefined) known.set(key, (a = v.w === 5 || v.uv === RUBBER ? 0.75 : shadeAt(v.p))); b.writeInt16LE(i16(v.p[0]), o); b.writeInt16LE(i16(v.p[1]), o + 2); b.writeInt16LE(i16(v.p[2]), o + 4); b.writeUInt8([0, 1, 2, 3, 0, 0][v.w] ?? 4, o + 6); if (v.right) b[o + 6] |= 8; b.writeUInt8(Math.round(Math.min(1, v.w >= 0 ? Math.max(a, 0.78) : a) * 255), o + 7); b.writeUInt16LE(Math.round(((ox + Math.min(T - 1, Math.max(1, v.uv[0]))) / COLS_) * 65535), o + 8); b.writeUInt16LE(Math.round(((oy + Math.min(T - 1, Math.max(1, v.uv[1]))) / ROWS) * 65535), o + 10); for (let e = 0; e < 3; e++) b.writeInt8(i8(v.n[e]), o + 12 + e); o += 16; }
    const pb = Buffer.alloc(b.length), q = b.length / 16; for (let e = 0; e < 16; e++) for (let i = 0; i < q; i++) pb[e * q + i] = b[i * 16 + e]; parts.push(pb);   // byte planes: gzip finds twice as much in them
  }
  head.push({ name, far: lod[0].length, near: lod[1].length });
}
fs.writeFileSync(TMP + 'lot0.raw', sheet[0]); fs.writeFileSync(TMP + 'lot1.raw', sheet[1]);
console.log(python(`import sys;from PIL import Image;W,H=int(sys.argv[1]),int(sys.argv[2]);look=sys.argv[3]
for i,n in enumerate(('','.mask')):
    im=Image.frombytes('RGB',(W,H),open('shots/tmp/lot%d.raw'%i,'rb').read())
    if look: im.save('shots/mesh/lot%d.png'%i); continue
    im.save('public/city/lotcars%s.webp'%n,quality=88,method=6); im.resize((W//2,H//2),Image.BOX).save('public/city/lotcars.lite%s.webp'%n,quality=90,method=6)`, COLS_, ROWS, only.length ? '1' : ''));
if (!only.length) {
  const w = COLS_ / 2, h = ROWS / 2, dn = Buffer.alloc(dirsOut.length); for (let c = 0; c < 2; c++) for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = 2 * (y * w + x) + c, l = x ? dirsOut[i - 2] : 0, u = y ? dirsOut[i - 2 * w] : 0, d = x && y ? dirsOut[i - 2 * w - 2] : 0, g = l + u - d, e = Math.max(Math.min(l, u), Math.min(Math.max(l, u), g)); dn[c * w * h + y * w + x] = (dirsOut[i] - e) & 255; }   // what the pixels beside it do not foretell
  const j = Buffer.from(JSON.stringify({ size: [w, h], cars: head })), z = Buffer.alloc((4 + j.length + 3) & ~3, 32); z.writeUInt32LE(j.length, 0); j.copy(z, 4); const file = zlib.gzipSync(Buffer.concat([z, ...parts, dn]), { level: 9 }); fs.writeFileSync('public/city/lotcars.bin.gz', file); console.log(file.length, 'bytes');
}
