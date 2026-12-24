// The cabins as the game loads them: public/cars/<car> (the whole model, up to 31 MB) -> public/cabins/<car>, with nothing in it that cannot be
// seen from the driver's seat. Run: node --no-warnings --experimental-transform-types tools/vehicle/cabin_slim.mjs [car...]
//  - wheels, brakes, the dirt overlays and what the prefab switches off go: the game never draws them from inside
//  - of the rest a triangle stays if any of 15 places round the driver's eye sees it (six 1024 px views each, everything solid in the way; glass,
//    cut-outs, paint, the steering wheel and the wipers hide nothing). The test errs on the side of keeping.
//  - the parts that move (steering wheel, wipers, needles) and the panes stay whole
// The order of the renderers and sub-meshes stays, for steer.json and wipers.json name them by number; their runs of triangles are counted anew.
//  - corners are packed to 16 bits a number (src/vehicle/cabin/pack.ts)
import fs from 'node:fs';
import zlib from 'node:zlib';
import { unpack } from '../../src/vehicle/cabin/pack.ts';
const ALL = ['A3SP3', 'Altima', 'BMW325i', 'Impreza', 'M5', 'A7L', 'Mazda3', 'S3', 'S4'], R = 1024, NEAR = 0.02;
const EYES = { A3SP3: [-0.3427, 1.0347, -0.1974], S3: [-0.3523, 1.1465, -0.077], BMW325i: [-0.3745, 1.095, -0.0819], Mazda3: [-0.37, 1.1811, -0.1791], Impreza: [-0.3702, 1.118, 0.0165], M5: [-0.385, 1.2, -0.02], A7L: [-0.375, 1.165, -0.03], S4: [-0.3505, 1.1813, -0.2107], Altima: [-0.3658, 1.1887, -0.2562] };   // as in cockpit.ts
/** An imported car's: as tools/vehicle/imports/catalog.mjs has it. */
const imported = (id) => { const f = `tools/vehicle/imports/${id}.json`, b = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')).bake ?? {} : {}, w = JSON.parse(fs.readFileSync(`public/cars/${id}/steer.json`, 'utf8')).centre ?? [-0.37, 0.9, 0.35], top = JSON.parse(fs.readFileSync(`public/cars/${id}/info.json`, 'utf8')).box[1][1]; return b.eye ?? [w[0], Math.min(w[1] + 0.275, top - 0.25), w[2] - 0.38]; };
const NEEDLES = /needle|Needle|pointer/;

/** Unity column-major matrix, z turned round on both sides (carModel.unityMatrix). */
const matrix = (m) => { const o = m.slice(); for (const i of [2, 6, 14, 8, 9, 11]) o[i] = -o[i]; return o; };

function slim(car) {
  const from = `public/cars/${car}/`, to = `${process.env.OUT ?? "public/cabins"}/${car}/`, j = JSON.parse(fs.readFileSync(from + 'car.json', 'utf8')), raw = zlib.gunzipSync(fs.readFileSync(from + 'mesh.binz')), buf = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength);
  const read = (f) => (fs.existsSync(from + f) ? JSON.parse(fs.readFileSync(from + f, 'utf8')) : null), steer = read('steer.json'), wipers = read('wipers.json');
  const T0 = performance.now(), mat = (id) => (id >= 0 ? j.materials[id] : null), n0 = j.renderers.length;
  // what is there at all
  const drawn = j.renderers.map((r) => r.en && !/^(Wheel|Caliper)_/.test(r.path)), slot = (r, s) => { const m = mat(j.renderers[r].mats[s]); return m && !m.shader.includes('CarDirt') ? m : null; };
  // whole and in nobody's way: what moves, by renderer and sub-mesh
  const moving = new Map(), take = (r, s, runs) => { const k = r + '/' + s; if (!moving.has(k)) moving.set(k, []); moving.get(k).push(...runs); };
  for (const p of steer?.parts ?? []) take(p.r, p.s, p.runs);
  if (wipers) { if (wipers.glass) take(...wipers.glass); for (const w of wipers.wipers) for (const part of [w.head, w.arm, w.blade]) for (const e of part) take(...e); }
  const X = [], tri = [];                                                          // corners of every candidate; [mesh, sub, triangle, blocks, keep, two-sided]
  j.renderers.forEach((r, ri) => {
    if (!drawn[ri]) return; const mi = j.meshes[r.mesh], P = new Float32Array(buf, mi.off, mi.vc * 3), M = matrix(r.m), needle = NEEDLES.test(r.path);
    const flip = M[0] * (M[5] * M[10] - M[6] * M[9]) - M[4] * (M[1] * M[10] - M[2] * M[9]) + M[8] * (M[1] * M[6] - M[2] * M[5]) < 0;
    mi.subs.forEach(([off, count], s) => {
      const m = slot(ri, s) ?? (s === mi.subs.length - 1 ? r.mats.slice(s).map((id) => mat(id)).find((q) => q && !q.shader.includes('CarDirt')) : null); if (!m) return;
      const ix = new Int32Array(buf, off, count), glass = m.p._Surface === 1 || /_glass|Window/i.test(m.name), pane = /Window/i.test(m.name), cut = m.p._AlphaClip === 1 || /_ALPHATEST_ON/.test(String(m.kw)), solid = !glass && !cut && !needle && !/Paint/i.test(m.name), runs = moving.get(ri + '/' + s) ?? [], cull = m.p._Cull ?? 2;
      for (let t = 0; t < count / 3; t++) {
        let own = false; for (let k = 0; k < runs.length && !own; k += 2) own = t >= runs[k] && t < runs[k] + runs[k + 1];
        for (const c of [0, 2, 1]) { const v = ix[t * 3 + c] * 3, x = P[v], y = P[v + 1], z = -P[v + 2]; X.push(M[0] * x + M[4] * y + M[8] * z + M[12], M[1] * x + M[5] * y + M[9] * z + M[13], M[2] * x + M[6] * y + M[10] * z + M[14]); }
        tri.push(r.mesh, s, t, solid && !own ? 1 : 0, own || pane || needle ? 1 : 0, cull === 0 ? 0 : (cull === 1) !== flip ? -1 : 1);
      }
    });
  });
  const N = tri.length / 6, A = Float32Array.from(X), seen = new Uint8Array(N); X.length = 0; for (let i = 0; i < N; i++) seen[i] = tri[i * 6 + 4];
  const e0 = EYES[car] ?? imported(car); if (!e0) throw new Error('no eye for ' + car); const eyes = [[0, 0, 0]]; for (const a of [-1, 1]) { eyes.push([a * 0.1, 0, 0], [0, a * 0.08, 0], [0, 0, a * 0.12]); for (const b of [-1, 1]) for (const c of [-1, 1]) eyes.push([a * 0.07, b * 0.06, c * 0.08]); }
  const FACES = [[[0, 0, -1], [1, 0, 0], [0, 1, 0]], [[0, 0, 1], [-1, 0, 0], [0, 1, 0]], [[1, 0, 0], [0, 0, 1], [0, 1, 0]], [[-1, 0, 0], [0, 0, -1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, 1]], [[0, -1, 0], [1, 0, 0], [0, 0, -1]]];
  const Z = new Float32Array(R * R), Q = new Float32Array(R * R), tmp = new Float32Array(R * R), H = R / 2, c = new Float64Array(9), poly = [];
  const fill = (x0, y0, w0, x1, y1, w1, x2, y2, w2) => {                           // screen corners and 1 / depth
    const D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (Math.abs(D) < 1e-9) return; const l = Math.max(0, Math.ceil(Math.min(x0, x1, x2) - 0.5)), h = Math.min(R - 1, Math.floor(Math.max(x0, x1, x2) - 0.5)), t = Math.max(0, Math.ceil(Math.min(y0, y1, y2) - 0.5)), b = Math.min(R - 1, Math.floor(Math.max(y0, y1, y2) - 0.5));
    for (let y = t; y <= b; y++) for (let x = l; x <= h; x++) { const px = x + 0.5, py = y + 0.5, u = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / D, v = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / D; if (u < 0 || v < 0 || u + v > 1) continue; const w = w0 + (w1 - w0) * u + (w2 - w0) * v, i = y * R + x; if (w > Z[i]) Z[i] = w; }
  };
  for (const d of eyes) for (const [F, U, V] of FACES) {
    const ex = e0[0] + d[0], ey = e0[1] + d[1], ez = -e0[2] + d[2], at = (i) => { for (let k = 0; k < 3; k++) { const p = i * 9 + k * 3, x = A[p] - ex, y = A[p + 1] - ey, z = A[p + 2] - ez; c[k * 3] = x * U[0] + y * U[1] + z * U[2]; c[k * 3 + 1] = x * V[0] + y * V[1] + z * V[2]; c[k * 3 + 2] = x * F[0] + y * F[1] + z * F[2]; } };
    Z.fill(0);
    for (let i = 0; i < N; i++) {
      if (!tri[i * 6 + 3]) continue; at(i); if (c[2] < NEAR && c[5] < NEAR && c[8] < NEAR) continue;
      if ((c[0] > c[2] && c[3] > c[5] && c[6] > c[8]) || (-c[0] > c[2] && -c[3] > c[5] && -c[6] > c[8]) || (c[1] > c[2] && c[4] > c[5] && c[7] > c[8]) || (-c[1] > c[2] && -c[4] > c[5] && -c[7] > c[8])) continue;
      const side = tri[i * 6 + 5]; if (side) { const nx = (c[4] - c[1]) * (c[8] - c[2]) - (c[5] - c[2]) * (c[7] - c[1]), ny = (c[5] - c[2]) * (c[6] - c[0]) - (c[3] - c[0]) * (c[8] - c[2]), nz = (c[3] - c[0]) * (c[7] - c[1]) - (c[4] - c[1]) * (c[6] - c[0]), hand = (U[1] * V[2] - U[2] * V[1]) * F[0] + (U[2] * V[0] - U[0] * V[2]) * F[1] + (U[0] * V[1] - U[1] * V[0]) * F[2]; if ((nx * c[0] + ny * c[1] + nz * c[2]) * hand * side >= 0) continue; }   // its back hides nothing
      poly.length = 0; for (let k = 0; k < 3; k++) { const p = k * 3, q = ((k + 1) % 3) * 3, wp = c[p + 2], wq = c[q + 2]; if (wp >= NEAR) poly.push([c[p], c[p + 1], wp]); if (wp >= NEAR !== wq >= NEAR) { const t = (NEAR - wp) / (wq - wp); poly.push([c[p] + (c[q] - c[p]) * t, c[p + 1] + (c[q + 1] - c[p + 1]) * t, NEAR]); } }
      const S = poly.map(([x, y, w]) => [H + (H * x) / w, H + (H * y) / w, 1 / w]); for (let k = 2; k < S.length; k++) fill(...S[0], ...S[k - 1], ...S[k]);
    }
    // the farthest thing in the nine pixels round each: what lies behind even that is hidden
    for (let y = 0; y < R; y++) for (let x = 0; x < R; x++) { const i = y * R + x; tmp[i] = Math.min(Z[i], x ? Z[i - 1] : 0, x < R - 1 ? Z[i + 1] : 0); }
    for (let y = 0; y < R; y++) for (let x = 0; x < R; x++) { const i = y * R + x; Q[i] = Math.min(tmp[i], y ? tmp[i - R] : 0, y < R - 1 ? tmp[i + R] : 0); }
    for (let i = 0; i < N; i++) {
      if (seen[i]) continue; at(i); if (c[2] < NEAR && c[5] < NEAR && c[8] < NEAR) continue;
      const far = Math.max(NEAR, Math.min(c[2], c[5], c[8])), size = Math.max(Math.hypot(c[0] - c[3], c[1] - c[4], c[2] - c[5]), Math.hypot(c[3] - c[6], c[4] - c[7], c[5] - c[8]), Math.hypot(c[6] - c[0], c[7] - c[1], c[8] - c[2])) / far, n = Math.max(2, Math.min(60, Math.ceil((size * H) / 1.5)));
      for (let a = 0; a <= n && !seen[i]; a++) for (let b = 0; a + b <= n; b++) {
        const u = a / n, v = b / n, k = 1 - u - v, w = c[2] * k + c[5] * u + c[8] * v; if (w < NEAR) continue; const x = H + (H * (c[0] * k + c[3] * u + c[6] * v)) / w, y = H + (H * (c[1] * k + c[4] * u + c[7] * v)) / w; if (x < 0 || y < 0 || x >= R || y >= R) continue;
        if (1 / w >= Q[(y | 0) * R + (x | 0)] * 0.996) { seen[i] = 1; break; }
      }
    }
  }
  // a mesh drawn by two renderers keeps what either shows
  const keep = new Map(); for (let i = 0; i < N; i++) if (seen[i]) { const k = tri[i * 6] + '/' + tri[i * 6 + 1]; if (!keep.has(k)) keep.set(k, new Set()); keep.get(k).add(tri[i * 6 + 2]); }
  // texture places and tangents only where a texture is: most of the cabins' materials are plain, and without them the corners grow together
  const bare = (m) => { const ps = j.renderers.flatMap((r, ri) => (drawn[ri] && r.mesh === m ? r.mats : [])).map(mat).filter((q) => q && !q.shader.includes('CarDirt')).flatMap((q) => Object.entries(q.p)).filter(([, v]) => v && typeof v === 'object' && v.f).map(([k]) => k); return { uv: !ps.length, tan: !ps.some((k) => /Bump|Normal/.test(k)) }; };
  let verts = 0, tris = 0; const before = new Map(), full = [];
  const pack = (a, n, w, floor = 0) => { const lo = Array(w).fill(1e30), hi = Array(w).fill(-1e30); for (let i = 0; i < n * w; i++) { const e = i % w; if (a[i] < lo[e]) lo[e] = a[i]; if (a[i] > hi[e]) hi[e] = a[i]; } return [...lo.map((v) => +v.toFixed(6)), ...lo.map((v, e) => Math.max(floor, (hi[e] - v) / 65534 + 1e-9))]; };
  // a pattern repeated hundreds of times over one mesh needs finer steps than 16 bits have: such a mesh keeps its floats
  const places = (k, a, n) => { const r = pack(a, n, 2); return r[2] > 5e-5 || r[3] > 5e-5 ? { [k]: 1 } : { [k]: r }; };
  const meshes = j.meshes.map((mi, m) => {
    const lists = mi.subs.map(([off, count], s) => { const k = keep.get(m + '/' + s); if (!k) return null; const ix = new Int32Array(buf, off, count), l = [...k].sort((a, b) => a - b), first = new Int32Array(count / 3 + 1); let g = 0; for (let t = 0; t < count / 3; t++) { first[t] = g; if (g < l.length && l[g] === t) g++; } first[count / 3] = g; before.set(m + '/' + s, first); const out = new Int32Array(l.length * 3); l.forEach((t, q) => { out[q * 3] = ix[t * 3]; out[q * 3 + 1] = ix[t * 3 + 1]; out[q * 3 + 2] = ix[t * 3 + 2]; }); return out; });
    if (!lists.some(Boolean)) { full.push(null); return { vc: 0, subs: mi.subs.map(() => [0, 0]), p: [], n: 0, t: 0, col: 0 }; }
    const no = bare(m), map = new Int32Array(mi.vc).fill(-1), order = [], same = new Map(), widths = [[3, 1], [mi.n ? 3 : 0, 1], [mi.t ? 4 : 0, !no.tan], [mi.uv ? 2 : 0, !no.uv], [mi.uv1 ? 2 : 0, 0], [mi.col ? 4 : 0, 0]], corner = (v) => { let k = '', at = mi.off; for (const [w, on] of widths) { if (w && on) k += String.fromCharCode(...new Uint16Array(buf, at + v * w * 4, w * 2)); at += mi.vc * w * 4; } return k; };   // corners alike in everything become one
    for (const l of lists) if (l) for (let q = 0; q < l.length; q++) { let v = map[l[q]]; if (v < 0) { const k = corner(l[q]); v = same.get(k) ?? -1; if (v < 0) { v = order.length; same.set(k, v); order.push(l[q]); } map[l[q]] = v; } l[q] = v; }
    let o = mi.off; const pass = (w) => { const a = new Float32Array(buf, o, mi.vc * w), b = new Float32Array(order.length * w); o += mi.vc * w * 4; order.forEach((v, q) => { for (let e = 0; e < w; e++) b[q * w + e] = a[v * w + e]; }); return b; }, n = order.length, f = { pos: pass(3), nrm: mi.n ? pass(3) : null, tan: mi.t ? pass(4) : null, uv: mi.uv ? pass(2) : null, uv1: null, col: null, subs: lists.map((l) => l ?? new Int32Array(0)) }; if (no.uv) f.uv = null; if (no.tan) f.tan = null;
    full.push(f); tris += f.subs.reduce((q, l) => q + l.length / 3, 0); verts += n; return { vc: n, subs: f.subs.map((l) => [0, l.length]), p: pack(f.pos, n, 3), ...(f.uv ? places('uv', f.uv, n) : {}), ...(f.uv1 ? places('uv1', f.uv1, n) : {}), n: f.nrm ? 1 : 0, t: f.tan ? 1 : 0, col: f.col ? 1 : 0 };
  });
  // the columns, one after the other over all meshes (unpack() reads them in this order)
  const out = [], column = (get) => { const l = []; meshes.forEach((m, k) => { if (m.vc) get(m, full[k], l); }); const a = new Uint8Array(l.length * 2); let p = 0; l.forEach((v, i) => { const q = (v - p) & 65535; p = v; a[i] = q & 255; a[l.length + i] = q >> 8; }); out.push(a); };
  const range = (key, r, w) => { for (let e = 0; e < w; e++) column((m, f, l) => { if (f[key] && !(r && m[r] === 1)) for (let i = 0; i < m.vc; i++) l.push(Math.max(0, Math.min(65535, Math.round((f[key][i * w + e] - (r ? m[r][e] : 0)) / (r ? m[r][w + e] : 1 / 65535))))); }); };
  const oct = (a, i) => { const s = Math.abs(a[i]) + Math.abs(a[i + 1]) + Math.abs(a[i + 2]) || 1; let x = a[i] / s, y = a[i + 1] / s; if (a[i + 2] < 0) { const q = x; x = (1 - Math.abs(y)) * (x < 0 ? -1 : 1); y = (1 - Math.abs(q)) * (y < 0 ? -1 : 1); } return [Math.round(x * 32767) + 32767, Math.round(y * 32767) + 32767]; }, ball = (key, w) => { for (const e of [0, 1]) column((m, f, l) => { if (f[key]) for (let i = 0; i < m.vc; i++) l.push(oct(f[key], i * w)[e]); }); };
  range('pos', 'p', 3); ball('nrm', 3); ball('tan', 4); { const l = []; for (const f of full) if (f?.tan) for (let i = 3; i < f.tan.length; i += 4) l.push(f.tan[i] < 0 ? 0 : 1); out.push(Uint8Array.from(l)); } for (const k of ['uv', 'uv1']) { range(k, k, 2); for (let e = 0; e < 4; e++) column((m, f, l) => { if (m[k] === 1) { const h = new Uint16Array(f[k].buffer, f[k].byteOffset, f[k].length * 2); for (let i = 0; i < m.vc; i++) l.push(h[i * 4 + e]); } }); } range('col', null, 4);
  { const l = []; let p = 0; for (const f of full) if (f) for (const q of f.subs) for (const v of q) { const d = v - p; p = v; l.push(((d << 1) ^ (d >> 31)) >>> 0); } const a = new Uint8Array(l.length * 3); l.forEach((v, i) => { if (v > 0xffffff) throw new Error('index'); a[i] = v & 255; a[l.length + i] = (v >> 8) & 255; a[l.length * 2 + i] = v >> 16; }); out.push(a); }
  const flatOut = Buffer.concat(out.map((a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength)));
  { const back = unpack(flatOut.buffer.slice(flatOut.byteOffset, flatOut.byteOffset + flatOut.byteLength), meshes); let dp = 0, dn = 0, du = 0; back.forEach((g, k) => { const f = full[k]; if (!f) return; const sc = Math.max(...j.renderers.filter((r) => r.mesh === k).map((r) => Math.hypot(r.m[0], r.m[1], r.m[2]))); for (let i = 0; i < f.pos.length; i++) dp = Math.max(dp, Math.abs(g.pos[i] - f.pos[i]) * sc); if (f.nrm) for (let i = 0; i < f.nrm.length; i += 3) { const l = Math.hypot(f.nrm[i], f.nrm[i + 1], f.nrm[i + 2]); if (l > 0.1) dn = Math.max(dn, Math.hypot(g.nrm[i] - f.nrm[i] / l, g.nrm[i + 1] - f.nrm[i + 1] / l, g.nrm[i + 2] - f.nrm[i + 2] / l)); } if (f.uv) for (let i = 0; i < f.uv.length; i++) du = Math.max(du, Math.abs(g.uv[i] - f.uv[i])); f.subs.forEach((q, s) => q.forEach((v, i) => { if (g.subs[s][i] !== v) throw new Error('triangles differ'); })); }); console.log(`${car.padEnd(8)} off by at most ${(dp * 1000).toFixed(3)} mm, normals ${(dn * 57.3).toFixed(3)} deg, uv ${du.toExponential(1)}`); }
  const renderers = j.renderers.map((r, ri) => { const mi = meshes[r.mesh], on = drawn[ri] && mi.vc > 0; return { ...r, en: on ? r.en : 0, mats: r.mats.map((id, s) => { const m = mat(id); return on && m && !m.shader.includes('CarDirt') && mi.subs[Math.min(s, mi.subs.length - 1)][1] ? id : -1; }) }; });
  const runs = (r, s, l) => { const f = before.get(j.renderers[r].mesh + "/" + s), out = []; if (!f) return []; /* only ever drawn as dirt */ for (let k = 0; k < l.length; k += 2) { const a = f[l[k]], n = f[l[k] + l[k + 1]] - a; if (n !== l[k + 1]) throw new Error(`${car}: a moving part lost triangles`); out.push(a, n); } return out; };
  fs.mkdirSync(to, { recursive: true });
  if (steer) fs.writeFileSync(to + 'steer.json', JSON.stringify({ ...steer, parts: steer.parts.map((p) => ({ ...p, runs: runs(p.r, p.s, p.runs) })).filter((p) => p.runs.length) }));
  if (wipers) fs.writeFileSync(to + 'wipers.json', JSON.stringify({ ...wipers, glass: wipers.glass ? [wipers.glass[0], wipers.glass[1], runs(...wipers.glass)] : wipers.glass, wipers: wipers.wipers.map((w) => ({ ...w, ...Object.fromEntries(['head', 'arm', 'blade'].map((k) => [k, w[k].map(([r, s, l]) => [r, s, runs(r, s, l)]).filter((e) => e[2].length)])) })) }));
  const z = zlib.gzipSync(flatOut, { level: 9 }); fs.writeFileSync(to + 'mesh.binz', z);
  fs.writeFileSync(to + 'car.json', JSON.stringify({ bytes: z.length, raw: flatOut.length, renderers, meshes, materials: j.materials }));
  console.log(`${car.padEnd(8)} ${N} -> ${tris} triangles, ${j.meshes.reduce((a, b) => a + b.vc, 0)} -> ${verts} corners${full.some((f) => f?.uv) ? '' : ', no textures'}, ${(fs.statSync(from + 'mesh.binz').size / 1e6).toFixed(1)} -> ${(z.length / 1e6).toFixed(2)} MB, ${((performance.now() - T0) / 1000).toFixed(0)} s`); void n0;
}
for (const c of process.argv.length > 2 ? process.argv.slice(2) : ALL) slim(c);
