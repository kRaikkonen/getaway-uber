// Bakes the exported cars (public/cars, 80k-1.3M triangles each) into what the game draws (public/vehicle):
//   <model>.0.binz   the player's car: body (paint | solid | glass), one wheel, a front and a rear caliper
//   <model>.1.binz   LOD1 (one opaque draw, instanced) and LOD2 (colours only)
//   <model>.webp     its texture atlas; a3rally.paint.webp the rally livery
//   cars.json        layout, wheel centres, sizes, lamp and exhaust places
// node tools/vehicle/build.mjs [model ...]
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import os from 'node:os'; import { spawnSync } from 'node:child_process';
import { ROOT, lin, readCar } from './source.mjs';
import { cloud, compact, depthMaps, dirs, dropBits, faceNormals, hull, join, pack, oneSided, refit, simplify, smooth, walk, weld } from './mesh.mjs';
import { LAMPS, bounds } from '../../src/vehicle/lampArt.ts';
const PY = 'D:/rally/geo/.venv/Scripts/python.exe', OUT = path.join(ROOT, 'public/vehicle'), TMP = path.join(os.tmpdir(), 'getaway-bake'); fs.mkdirSync(TMP, { recursive: true });
const DIR = { altima: 'Altima', bmw: 'BMW325i', s4: 'S4', mazda3: 'Mazda3', s3: 'S3', wrx: 'Impreza', a3rally: 'A3SP3', suv: 'S3' };
/** The police SUV: the S3's body drawn up and out into a tall five-metre wagon, wheels to match. */
export const SUV = { x: 1.16, z: 1.2, y: (y) => y * 1.3 - 0.02 + Math.max(0, y - 0.93) * 0.25, dy: (y) => 1.3 + (y > 0.93 ? 0.25 : 0), wheel: 1.23 };
const TIPS = { a3rally: [[0, 0.337, 2.173]], suv: [[-0.68, 0.385, 2.48], [0.68, 0.385, 2.48]], s3: [[-0.6, 0.31, 2.062], [0.6, 0.31, 2.062], [-0.5, 0.31, 2.083], [0.5, 0.31, 2.083]], s4: [[-0.4835, 0.314, 2.282], [0.4835, 0.314, 2.282]], bmw: [[-0.515, 0.312, 2.358]], mazda3: [[0.52, 0.3, 2.13], [-0.52, 0.3, 2.13]], wrx: [[0.47, 0.3, 2.331], [-0.47, 0.3, 2.329], [-0.58, 0.3, 2.299], [0.58, 0.3, 2.301]], altima: [[-0.56, 0.27, 2.42], [0.56, 0.27, 2.42]] };
export const K = { solid: 0, paint: 1, lampF: 2, lampR: 3, tyre: 4, window: 5, lens: 6, redlens: 7, interior: 8, disc: 9, chrome: 10, rim: 11, bar: 12, plate: 13 };
// (cars whose panels come in thousands of loose pieces)
const SKIN1 = new Set((process.env.SKIN1 ?? 's3 suv').split(' '));
const PAINT = { s3: 27000, mazda3: 25000, wrx: 25000 };
const BUDGET = { body2: 2000, paint0: 24000, body0: 63000, wheel0: 6100, cal0: 500, body1: 10400, wheel1: 820, total2: 2350 };

/** How a source material is drawn: the slot, its kind, colour, metalness, roughness, how much error its shape may take (x). */
function material(model, name, mi) {
  const p = mi.p, bc = p._BaseColor ?? [1, 1, 1, 1], base = p._BaseMap?.f ?? null, c = bc.slice(0, 3).map(lin), m = { name, color: c, metal: p._Metallic ?? 0, rough: 1 - (p._Smoothness ?? 0.5), tex: base, alpha: mi.kw.includes('ALPHATEST'), mg: mi.kw.includes('METALLICSPEC') ? p._MetallicGlossMap?.f : null, err: 1, slot: 'solid', kind: K.solid, dbl: p._Cull === 0 };
  const floor = (v) => { const l = Math.max(...m.color); if (l < v) { const k = v / Math.max(l, 1e-4); m.color = l < 1e-4 ? [v, v, v] : m.color.map((x) => Math.min(v, x * k)); } };
  const n = name.toLowerCase();
  if (mi.kw.includes('CLEARCOAT') && !/paint__63|prim_en01/.test(n)) { m.slot = 'paint'; m.kind = K.paint; m.err = 0.15; m.color = [1, 1, 1]; if (!/livery/.test(n)) m.tex = null; return m; }
  if (p._Surface === 1) {
    m.slot = 'glass'; m.err = 0.8; m.kind = /window|^glass$|window|_02[78]_/.test(n) ? K.window : /tail(?!_glass_clear)|red|029/.test(n) ? K.redlens : K.lens; m.rough = 0.02; m.metal = 0; if (m.kind !== K.redlens) m.tex = null;
    if (/altima/.test(model)) m.kind = /_027_/.test(n) ? K.window : K.lens;
    if (m.kind === K.redlens) m.color = m.tex ? [1, 1, 1] : /s3|suv/.test(model) ? [0.02, 0.02, 0.02] : [0.32, 0.006, 0.004];
    if (m.kind === K.lens) m.color = [0.05, 0.05, 0.05]; return m;
  }
  if (/interior|leather|cloth|headliner|gauge|stitch|mottled|cabin|^plastic$|bump_|defrost|digital/.test(n)) { m.kind = K.interior; m.err = 3.2; if (model === 's3' || model === 'suv') m.color = m.color.map((x) => x * 0.13 + 0.006); if (model === 'bmw') m.color = m.color.map((x) => Math.min(x, 0.42) * 0.8); floor(0.012); m.rough = Math.max(m.rough, 0.55); return m; }
  if (/undercarr|engine|mechanics/.test(n)) { m.err = 3; m.kind = K.solid; floor(0.012); m.rough = 0.9; return m; }
  if (/tyre|tire/.test(n)) { m.kind = K.tyre; m.err = 1; m.color = m.tex ? [1.5, 1.5, 1.5] : [0.0095, 0.0095, 0.01]; m.rough = 0.86; m.metal = 0; return m; }
  if (/brakerotor|disc|metal_[12]|matte__ff555555|change_brake1/.test(n) && !/caliper/.test(n)) { m.kind = K.disc; m.err = 1.6; m.metal = 0.9; m.rough = 0.36; if (!m.tex || model === 's3' || model === 'suv') { m.tex = null; m.color = [0.42, 0.42, 0.43]; } return m; }
  if (/rim|lugnut|wheel_black/.test(n) && !/trim/.test(n)) { m.kind = K.rim; m.err = 0.8; floor(0.02); return m; }
  if (/hub/.test(n)) { m.err = 1.6; floor(0.02); return m; }
  if (/caliper/.test(n)) { m.err = 1.6; m.metal = 0.2; m.rough = 0.4; return m; }
  if (/chrome|mirror/.test(n) && !/black/.test(n)) { m.kind = K.chrome; m.err = /badge|logo|emblem|alumin|^chrome_chrome$/.test(n) ? 0.15 : 0.6; m.metal = 1; m.rough = /mirror/.test(n) ? 0.02 : 0.1; m.color = m.color.map((x) => Math.min(x, 0.72)); return m; }
  if (/plate/.test(n) && m.tex) { m.kind = K.plate; m.rough = 0.45; return m; }
  if (/badge|logo|emblem/.test(n)) { m.err = 0.12; return m; }
  if (/63|glossy|black_glass|blackchrome/.test(n)) { floor(0.006); m.rough = 0.08; m.err = 0.9; return m; }
  if (/lamp|light|reflector|drl|led|indicator/.test(n)) { m.err = 0.35; m.metal = Math.min(m.metal, 0.75); return m; }
  if (model === 'bmw' && /charcoal_1/.test(n)) { m.color = [0.013, 0.013, 0.014]; m.rough = 0.18; return m; }
  floor(0.016); m.rough = Math.max(m.rough, 0.42); m.err = 0.95; return m;
}
const TEXSIZE = { altima: { 't0.png': [1024, 1024], 't1.jpg': [256, 256], 't2.jpg': [512, 512], 't3.jpg': [256, 256], 't4.png': [512, 256] }, bmw: { 't0.jpg': [64, 64], 't1.png': [512, 256] }, s4: { 't0.jpg': [512, 512], 't1.jpg': [768, 768], 't2.jpg': [64, 64], 't3.jpg': [512, 512], 't4.jpg': [512, 512], 't5.jpg': [128, 128], 't6.jpg': [512, 256], 't9.jpg': [128, 128], 't10.jpg': [512, 512], 't0_symbols.png': [512, 512] },
  suv: { 't0.jpg': [0, 0], 't1.jpg': [512, 512], 't2.jpg': [0, 0] }, mazda3: { 't0.jpg': [512, 512], 't1.jpg': [512, 512], 't2.jpg': [128, 128], 't3.png': [512, 256] }, s3: { 't0.jpg': [0, 0], 't1.jpg': [512, 512], 't2.jpg': [0, 0] }, wrx: { 't0.png': [512, 256] },
  a3rally: { 't0.jpg': [256, 256], 't2.png': [256, 256], 't5.png': [256, 256], 't9.png': [256, 256], 't12.png': [256, 256], 't14.png': [128, 128], 't17.jpg': [256, 256], 't18.jpg': [512, 512], 't21.png': [128, 128], 't24.png': [256, 256], 't27.png': [256, 256], 't7.jpg': [0, 0] } };

/** A wheel for the distance: tread, sidewall and a face with the colours of the real one at two rings. */
function plainWheel(w) {
  const N = 14, P = [], C = [], A = [], Q = [], I = []; let R = 0, x0 = 9, x1 = -9; for (let i = 0; i < w.pos.length; i += 3) { R = Math.max(R, Math.hypot(w.pos[i + 1], w.pos[i + 2])); x0 = Math.min(x0, w.pos[i]); x1 = Math.max(x1, w.pos[i]); }
  // the face seen from outside: mean colour of rim and what is behind it, per ring
  const ring = (a, b) => { const c = [0, 0, 0, 0, 0]; let n = 0; for (let i = 0; i < w.pos.length / 3; i++) { const r = Math.hypot(w.pos[3 * i + 1], w.pos[3 * i + 2]) / R; if (r < a || r > b || w.nrm[3 * i] > -0.3 || w.par[4 * i + 2] === K.tyre) continue; for (let k = 0; k < 3; k++) c[k] += (w.col[4 * i + k] / 255) ** 2.2 * (0.35 + 0.65 * (w.col[4 * i + 3] / 255)); c[3] += w.par[4 * i]; c[4] += w.par[4 * i + 1]; n++; } return n ? c.map((v) => v / n) : [0.05, 0.05, 0.05, 120, 100]; };
  const put = (x, y, z, n, c, m, r, k, ao = 1) => { P.push(x, y, z); Q.push(...n); C.push(...c.slice(0, 3).map((v) => Math.round(255 * Math.min(1, v) ** (1 / 2.2))), Math.round(ao * 255)); A.push(m, r, k, 0); return P.length / 3 - 1; }, T = [0.012, 0.012, 0.012], q = (a, b, c, d) => I.push(a, b, c, a, c, d);
  const dirs = Array.from({ length: N + 1 }, (_, i) => [Math.sin((i / N) * 2 * Math.PI), Math.cos((i / N) * 2 * Math.PI)]), hub = ring(0, 0.4), mid = ring(0.4, 0.78);
  const tr = dirs.map(([s, c]) => [put(x0 + 0.02, s * R, c * R, [0, s, c], T, 0, 220, K.tyre), put(x1, s * R, c * R, [0, s, c], T, 0, 220, K.tyre)]), sw = dirs.map(([s, c]) => [put(x0 + 0.02, s * R, c * R, [-0.8, s * 0.6, c * 0.6], T, 0, 220, K.tyre), put(x0 + 0.004, s * R * 0.77, c * R * 0.77, [-1, 0, 0], T, 0, 220, K.tyre)]);
  const fa = dirs.map(([s, c], i) => { const k = i % 2 ? 0.45 : 1; return put(x0 + 0.012, s * R * 0.77, c * R * 0.77, [-0.95, -s * 0.3, -c * 0.3], mid.slice(0, 3).map((v) => v * k), mid[3], mid[4], K.rim, 0.8); }), ce = put(x0 + 0.03, 0, 0, [-1, 0, 0], hub.slice(0, 3).map((v) => v * 0.8), hub[3], hub[4], K.rim, 0.7);
  for (let i = 0; i < N; i++) { q(tr[i][0], tr[i][1], tr[i + 1][1], tr[i + 1][0]); q(sw[i][1], sw[i][0], sw[i + 1][0], sw[i + 1][1]); I.push(ce, fa[i], fa[i + 1]); }
  // wind all of it to face the way its normals do
  for (let t = 0; t < I.length; t += 3) { const [a, b, c] = [I[t], I[t + 1], I[t + 2]].map((v) => 3 * v), u = [0, 1, 2].map((k) => P[b + k] - P[a + k]), v = [0, 1, 2].map((k) => P[c + k] - P[a + k]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; if (n[0] * Q[a] + n[1] * Q[a + 1] + n[2] * Q[a + 2] < 0) [I[t + 1], I[t + 2]] = [I[t + 2], I[t + 1]]; }
  return { pos: Float32Array.from(P), nrm: Float32Array.from(Q), uv: new Uint16Array((P.length / 3) * 2).fill(300), col: Uint8Array.from(C), par: Uint8Array.from(A), idx: Uint32Array.from(I) };
}
function bake(model) {
  const t0 = Date.now(), log = (...a) => console.log(`  ${((Date.now() - t0) / 1000).toFixed(1)}s`, ...a);
  const car = readCar(DIR[model]);
  if (model === 'suv') {
    const done = new Set(), P = car.pivots.map((p) => [...p]);
    for (const s of car.soups) if (!done.has(s.pos)) { done.add(s.pos); const c = s.part ? P[(s.part - 1) % 4] : null; for (let i = 0; i < s.pos.length; i += 3) { if (c) { for (let k = 0; k < 3; k++) s.pos[i + k] = (s.pos[i + k] - c[k]) * SUV.wheel + (k === 0 ? c[0] * SUV.x : k === 1 ? SUV.y(c[1]) : c[2] * SUV.z); } else { const y = s.pos[i + 1], d = SUV.dy(y); s.pos[i] *= SUV.x; s.pos[i + 1] = SUV.y(y); s.pos[i + 2] *= SUV.z; const nx = s.nrm[i] / SUV.x, ny = s.nrm[i + 1] / d, nz = s.nrm[i + 2] / SUV.z, l = Math.hypot(nx, ny, nz) || 1; s.nrm[i] = nx / l; s.nrm[i + 1] = ny / l; s.nrm[i + 2] = nz / l; } } }
    car.pivots = P.map((c) => [c[0] * SUV.x, SUV.y(c[1]), c[2] * SUV.z]); car.soups = car.soups.filter((s) => !/s_logo|Chrome_chrome$|s3logo/i.test(s.name));
  }
  if (model === 'bmw') for (const sd of [-1, 1]) {   // the model's front windows are down: wind them up
    const top = [[-0.7, 0.965], [-0.55, 1.05], [-0.4, 1.135], [-0.25, 1.21], [-0.1, 1.272], [0.05, 1.315], [0.2, 1.338], [0.32, 1.346], [0.46, 1.346]], pos = [], nrm = [], idx = [], R = 6;
    for (const [z, yt] of top) for (let r = 0; r <= R; r++) { const y = 0.94 + ((yt - 0.94) * r) / R; pos.push(sd * (0.797 - (y - 0.95) * 0.44 - (y - 0.95) ** 2 * 0.22 - Math.max(0, -z - 0.1) ** 2 * 0.1), y, z); nrm.push(sd * 0.9, 0.43, -0.06); }
    for (let i = 0; i < top.length - 1; i++) for (let r = 0; r < R; r++) { const a = i * (R + 1) + r, b = a + 1, c = a + R + 1, d = c + 1; sd > 0 ? idx.push(a, b, c, b, d, c) : idx.push(a, c, b, b, c, d); }
    car.soups.push({ ri: -1, sub: 0, path: 'window', mat: car.json.materials.findIndex((m) => /Window__0137_black_$/.test(m.name)), name: 'Window__0137_black_', pos: Float32Array.from(pos), nrm: Float32Array.from(nrm), uv: null, idx: Uint32Array.from(idx), part: 0 });
  }
  const mats = car.json.materials.map((mi) => material(model, mi.name.replace(/^M_[^_]+_/, ''), mi));
  // ---- textures
  const used = new Map(); for (const s of car.soups) for (const f of [mats[s.mat].tex, mats[s.mat].mg]) if (f && s.uv) used.set(f, (used.get(f) ?? false) || (mats[s.mat].alpha && f === mats[s.mat].tex));
  const job = { textures: [], out: path.join(OUT, `${model}.webp`), result: path.join(TMP, `${model}.json`) }, sizes = TEXSIZE[model] ?? {};
  for (const [f, alpha] of used) { const [w, h] = sizes[f] ?? [0, 0]; job.textures.push({ key: f, file: path.join(car.base, 'tex', f), raw: path.join(TMP, `${model}_${f}.raw`), alpha, w, h }); }
  if (model === 'a3rally') job.paint = { file: path.join(car.base, 'tex/t7.jpg'), size: 2048, out: path.join(OUT, 'a3rally.paint.webp') };
  const jf = path.join(TMP, `${model}_job.json`); fs.writeFileSync(jf, JSON.stringify(job)); const r = spawnSync(PY, [path.join(ROOT, 'tools/vehicle/atlas.py'), jf], { encoding: 'utf8' }); if (r.status) throw new Error(r.stderr + r.stdout);
  const atlas = JSON.parse(fs.readFileSync(job.result, 'utf8')), raws = {}; for (const t of job.textures) raws[t.key] = fs.readFileSync(t.raw);
  const texel = (f, u, v) => { const b = raws[f], x = Math.min(255, Math.floor((u - Math.floor(u)) * 256)), y = Math.min(255, Math.floor((1 - (v - Math.floor(v))) * 256)), o = 4 * (y * 256 + x); return [b[o] / 255, b[o + 1] / 255, b[o + 2] / 255, b[o + 3] / 255]; };
  // ---- one soup in the car frame; uv shifted into 0..1 per triangle
  const table = [], key = new Map(), matOf = (id, tex, extra) => { const k = `${id}|${tex}|${extra ?? ''}`; let i = key.get(k); if (i === undefined) { i = table.length; key.set(k, i); table.push({ ...mats[id], tex }); } return i; };
  const soup = (s) => {
    const m = mats[s.mat], n = s.idx.length, g = { pos: new Float32Array(n * 3), nrm: new Float32Array(n * 3), uv: new Float32Array(n * 2), mat: new Uint16Array(n), idx: new Uint32Array(n) }; const tx = m.tex && s.uv ? m.tex : null, id = matOf(s.mat, tx);
    for (let t = 0; t < n; t += 3) {
      const v = [s.idx[t], s.idx[t + 1], s.idx[t + 2]]; let u = [0, 0, 0, 0, 0, 0];
      if (tx) { u = v.flatMap((i) => [s.uv[2 * i], s.uv[2 * i + 1]]); for (const c of [0, 1]) { const lo = Math.min(u[c], u[2 + c], u[4 + c]), hi = Math.max(u[c], u[2 + c], u[4 + c]), f = Math.floor((lo + hi) / 2); for (const q of [0, 2, 4]) u[q + c] -= f; if (hi - lo > 1.02 || lo - f < -0.02 || hi - f > 1.02) { const a = Math.min(0.98, Math.max(0.02, (lo + hi) / 2 - f)); for (const q of [0, 2, 4]) u[q + c] = hi - lo > 1.02 ? a : Math.min(1, Math.max(0, u[q + c])); } } }
      for (let c = 0; c < 3; c++) { const i = t + c; g.idx[i] = i; for (let k = 0; k < 3; k++) { g.pos[3 * i + k] = s.pos[3 * v[c] + k]; g.nrm[3 * i + k] = s.nrm[3 * v[c] + k]; } g.uv[2 * i] = u[2 * c]; g.uv[2 * i + 1] = u[2 * c + 1]; g.mat[i] = id; }
    }
    return g;
  };
  const outer = (g) => { let id = -1; for (let t = 0; t < g.idx.length; t += 3) { const p = g.pos, n = g.nrm, a = 9 * t / 3; const x = (p[a] + p[a + 3] + p[a + 6]) / 3, y = (p[a + 1] + p[a + 4] + p[a + 7]) / 3, nx = (n[a] + n[a + 3] + n[a + 6]) / 3; if (y > 0.88 && Math.abs(x) > 0.45 && nx * Math.sign(x) > 0.3) { if (id < 0) { id = table.length; table.push({ name: 'door_frame', color: [0.012, 0.012, 0.013], metal: 0, rough: 0.12, tex: null, err: 1, slot: 'solid', kind: K.solid }); } for (let c = 0; c < 3; c++) g.mat[t + c] = id; } } return g; };
  const drop = (s) => { const n = mats[s.mat].name; return /roof_rack/.test(n) || /engine_mi_engine/i.test(n); };
  const body = car.soups.filter((s) => s.part === 0 && !drop(s)).map((s) => ({ s, g: model === 'bmw' && mats[s.mat].kind === K.interior ? outer(soup(s)) : soup(s) })), wheel = car.soups.filter((s) => s.part === 1).map((s) => ({ s, g: soup(s) })), cal = [5, 7].map((p) => car.soups.filter((s) => s.part === p).map((s) => ({ s, g: soup(s) })));
  const all = car.soups.filter((s) => !drop(s) && mats[s.mat].slot !== 'glass').map(soup), solidAll = join(all);
  log('soup', solidAll.idx.length / 3);
  // ---- what can be seen: depth maps of the opaque car from all round and slightly below
  const D = dirs(150, -0.42), dm = depthMaps(solidAll.pos, solidAll.idx, D, 1250); log('depth', D.length);
  const wg = join(wheel.map((w) => w.g)), wm = depthMaps(wg.pos, wg.idx, D.filter((d) => d[0] < 0.55), 420);
  const visible = (g, dmap, tol) => {
    const keep = [], kept = [], T = table[g.mat[0]], hits = new Uint16Array(g.idx.length / 3);
    for (const m of dmap.maps) for (let t = 0; t < g.idx.length; t += 3) {
      const a = 3 * g.idx[t], b = 3 * g.idx[t + 1], c = 3 * g.idx[t + 2], p = g.pos, q = g.nrm;
      const f = (q[a] + q[b] + q[c]) * m.d[0] + (q[a + 1] + q[b + 1] + q[c + 1]) * m.d[1] + (q[a + 2] + q[b + 2] + q[c + 2]) * m.d[2]; if (f < 0.05 && !T.dbl) continue;
      const cx = (p[a] + p[b] + p[c]) / 3, cy = (p[a + 1] + p[b + 1] + p[c + 1]) / 3, cz = (p[a + 2] + p[b + 2] + p[c + 2]) / 3;
      if (dmap.probe(m, cx, cy, cz) > -tol || dmap.probe(m, (p[a] + cx) / 2, (p[a + 1] + cy) / 2, (p[a + 2] + cz) / 2) > -tol || dmap.probe(m, (p[b] + cx) / 2, (p[b + 1] + cy) / 2, (p[b + 2] + cz) / 2) > -tol || dmap.probe(m, (p[c] + cx) / 2, (p[c + 1] + cy) / 2, (p[c + 2] + cz) / 2) > -tol) hits[t / 3]++;
    }
    for (let t = 0; t < g.idx.length; t += 3) if (hits[t / 3] > 0) { keep.push(g.idx[t], g.idx[t + 1], g.idx[t + 2]); kept.push(hits[t / 3]); }
    return oneSided({ ...g, idx: Uint32Array.from(keep) }, kept);
  };
  const cut = (list, dmap, tol) => { const by = new Map(); for (const { s, g } of list) { const v = visible(g, dmap, tol); if (!v.idx.length) continue; const m = mats[s.mat], k = `${m.slot}|${m.err}|${m.kind === K.interior}`; (by.get(k) ?? by.set(k, []).get(k)).push(compact(v)); } const o = [...by.values()].map((gs) => { const j = join(gs); let g = weld(j, 2e-4, table[j.mat[0]].kind === K.paint ? 3 : 10); if (g.pos.length > 0.3 * g.idx.length) g = smooth(weld(j, 2e-4, 32)); return { g, m: table[g.mat[0]] }; }); return o; };
  const cutBy = (list, dmap, tol, key) => { const by = new Map(); for (const { s: q, g } of list) { const v = visible(g, dmap, tol); if (!v.idx.length) continue; const k = key(mats[q.mat]); (by.get(k) ?? by.set(k, []).get(k)).push(compact(v)); } return [...by.values()].map((gs) => { const j = join(gs), g = weld(j, 2e-4, 32); return { g, wide: weld(j, 0.0012, 45), m: table[g.mat[0]] }; }); };
  const B = cut(body, dm, 0.006), W = cut(wheel, wm, 0.004), C = cal.map((c) => cut(c, dm, 0.05)); const tris = (gs) => gs.reduce((s, x) => s + x.g.idx.length / 3, 0);
  log('visible body', tris(B), 'wheel', tris(W), 'calipers', C.map(tris));
  /** the smallest error that meets the budget, shared by all parts (each with its own patience) */
  const fit = (gs, target, nw, flags, lo = 1e-5, hi = 0.08, k = (m) => m.err) => {
    let best = null; const l0 = lo, h0 = hi; for (let i = 0; i < 9; i++) { const e = Math.sqrt(lo * hi), o = gs.map((x) => ({ m: x.m, g: simplify(x.g, e * k(x.m), nw * (x.m.kind === K.paint ? 3 : 1), flags, 0.05) })), n = tris(o); if (n > target) lo = e; else { hi = e; best = { o, e, n }; } }
    if ((!best || best.e > h0 * 0.12) && !flags.includes('Permissive')) return fit(gs, target, nw, [...flags, 'Permissive'], l0, h0, k);
    best ??= { o: gs.map((x) => ({ m: x.m, g: simplify(x.g, hi * k(x.m), nw, flags) })), e: hi }; return best;
  };
  const isP = (x) => x.m.kind === K.paint, p0 = fit(B.filter(isP), PAINT[model] ?? BUDGET.paint0, 0.08, ['Prune']), b0 = fit(B.filter((x) => !isP(x)), BUDGET.body0 - tris(p0.o), 0.012, ['Prune']), w0 = fit(W, BUDGET.wheel0, 0.006, ['Prune']), c0 = C.map((c) => fit(c, BUDGET.cal0, 0.006, ['Prune'])); const Pp = B.filter(isP); p0.o = p0.o.map((x, i) => ({ m: x.m, g: refit(x.g, Pp[i].g) })); b0.o.push(...p0.o); log('lod0 error mm paint', (p0.e * 150).toFixed(2), 'n', tris(p0.o), 'rest', (b0.e * 1e3).toFixed(2), (w0.e * 1e3).toFixed(2), 'tris', tris(b0.o), tris(w0.o));
  // from here on the windows are opaque: whatever only shows through them goes, and hairline splits between panels close
  const shell = join([...body.filter(({ s: q }) => mats[q.mat].slot !== 'glass').map((x) => x.g), ...body.filter(({ s: q }) => mats[q.mat].kind === K.window || mats[q.mat].kind === K.redlens).map((x) => x.g)]), dm1 = depthMaps(shell.pos, shell.idx, D, 1250);
  const ext = (() => { const by = new Map(); for (const { s: q, g } of body) { const m = mats[q.mat]; if (m.kind === K.lens) continue; const v = visible(g, dm1, 0.004); if (!v.idx.length) continue; const k = m.kind === K.paint ? 'p' : m.kind === K.window ? 'w' : m.kind === K.redlens ? 'r' : m.err < 0.5 ? 's' : m.err > 2 ? 'x' : 'o'; (by.get(k) ?? by.set(k, []).get(k)).push(compact(v)); } return [...by.values()].map((gs) => { const j = join(gs), g = weld(j, 2e-4, 32); return { g, wide: weld(j, 0.0015, 38), m: table[g.mat[0]] }; }); })();
  const kk = (m) => (m.kind === K.window ? 0.5 : m.kind === K.paint ? 0.6 : m.kind === K.redlens ? 0.6 : m.err > 2 ? 2.5 : m.err < 0.5 ? 0.6 : 1); log('outside', tris(ext));
  // LOD1 wheel: a turned tyre (its tread is drawn by the shader) and the rim, brake and hub squeezed to what is left, small bits first
  const wheelLod = () => {
    const P0 = car.pivots[0], isT = (x) => x.m.kind === K.tyre, all1 = cutBy(wheel, wm, 0.004, (m) => (m.kind === K.tyre ? 't' : m.kind === K.disc ? 'd' : 'r')); let R = 0, x0 = 9, x1 = -9, rim = 0; for (const { g } of all1) for (const i of g.idx) { const r = Math.hypot(g.pos[3 * i + 1] - P0[1], g.pos[3 * i + 2] - P0[2]); R = Math.max(R, r); x0 = Math.min(x0, g.pos[3 * i]); x1 = Math.max(x1, g.pos[3 * i]); } for (const { g, m } of all1) if (m.kind === K.rim) for (const i of g.idx) rim = Math.max(rim, Math.hypot(g.pos[3 * i + 1] - P0[1], g.pos[3 * i + 2] - P0[2]));
    rim = Math.min(rim || R * 0.74, R * 0.8); const tm = table.length; table.push({ name: 'tyre1', color: [0.0095, 0.0095, 0.01], metal: 0, rough: 0.86, tex: null, err: 1, slot: 'solid', kind: K.tyre });
    const N = 22, w = x1 - x0, prof = [[rim * 0.985, x0 + w * 0.09], [(rim + R) / 2, x0 + 0.002], [R * 0.965, x0 + w * 0.05], [R, x0 + w * 0.14], [R, x1 - w * 0.1], [R * 0.95, x1]], t = { pos: [], nrm: [], uv: [], mat: [], idx: [] };
    prof.forEach(([r, x], k) => { const a = prof[Math.max(0, k - 1)], b = prof[Math.min(prof.length - 1, k + 1)], dr = b[0] - a[0], dx = b[1] - a[1], l = Math.hypot(dr, dx) || 1; for (let i = 0; i <= N; i++) { const q = (i / N) * 2 * Math.PI, s = Math.sin(q), c = Math.cos(q); t.pos.push(x, P0[1] + s * r, P0[2] + c * r); t.nrm.push(-dr / l, (s * dx) / l, (c * dx) / l); t.uv.push(0, 0); t.mat.push(tm); } });
    for (let k = 0; k < prof.length - 1; k++) for (let i = 0; i < N; i++) { const a = k * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1; t.idx.push(a, c, b, b, c, d); } const g = { pos: Float32Array.from(t.pos), nrm: Float32Array.from(t.nrm), uv: Float32Array.from(t.uv), mat: Uint16Array.from(t.mat), idx: Uint32Array.from(t.idx) };
    { const p = g.pos, I = g.idx, a = 3 * I[0], b = 3 * I[1], c = 3 * I[2], u = [0, 1, 2].map((k) => p[b + k] - p[a + k]), v = [0, 1, 2].map((k) => p[c + k] - p[a + k]); if ((u[1] * v[2] - u[2] * v[1]) * g.nrm[a] + (u[2] * v[0] - u[0] * v[2]) * g.nrm[a + 1] + (u[0] * v[1] - u[1] * v[0]) * g.nrm[a + 2] < 0) for (let i = 0; i < I.length; i += 3) [I[i + 1], I[i + 2]] = [I[i + 2], I[i + 1]]; }
    const rest = all1.filter((x) => !isT(x)); let best = null; for (const [c, wd] of [[0.004, 0], [0.012, 1], [0.03, 0], [0.03, 1], [0.06, 1], [0.1, 1]]) { const r = fit(rest.map((x) => ({ m: x.m, g: dropBits(wd ? x.wide : x.g, c) })), BUDGET.wheel1 - g.idx.length / 3, 0.012, ['Prune', 'Permissive'], 1e-4, 0.2, (m) => (m.kind === K.disc ? 3 : 1)); if (!best || r.e < best.e) best = r; if (r.e < 0.009) break; } best.o.push({ m: table[tm], g }); return best;
  };
  // LOD1: the visible shell; the little bits go first, and a black skin just inside closes what they leave open
  const black = table.length; table.push({ name: 'inside', color: [0.004, 0.004, 0.004], metal: 0, rough: 1, tex: null, err: 1, slot: 'solid', kind: K.solid });
  const in0 = dropBits(weld(hull(dm1, 0.045, 0.26, 0, 2), 1e-4, 80), 1); let inner = in0, ie = 0.008; for (; ie < 0.034; ie *= 1.25) { inner = simplify(in0, ie, 0, ['Prune']); if (inner.idx.length < 1800) break; } log('inner error mm', (ie * 1e3).toFixed(0)); inner.mat.fill(black);
  let b1 = null; for (const [cut1, wide] of [[0.01, 0], [0.01, 1], [0.03, 0], [0.03, 1], [0.05, 0], [0.05, 1], [0.08, 0], [0.12, 0], [0.18, 1]]) { const e1 = ext.map((x) => ({ m: x.m, g: dropBits(wide ? x.wide : x.g, x.m.kind === K.redlens ? cut1 * 0.6 : cut1) })), r = fit(e1, BUDGET.body1 - inner.idx.length / 3, 0.02, ['Prune', 'Permissive'], 1e-4, 0.2, kk); if (!b1 || r.e < b1.e) { b1 = r; b1.cut = cut1 + ' ' + wide; } if (r.e < 0.012) break; } b1.o.push({ m: table[black], g: inner }); log('inner', inner.idx.length / 3, 'bits under', b1.cut);
  const w1 = wheelLod(); log('lod1 error mm', (b1.e * 1e3).toFixed(1), (w1.e * 1e3).toFixed(1), 'tris', tris(b1.o), tris(w1.o));
  // ---- per vertex: colour, metal, rough, kind, sky seen
  const art = LAMPS[model], bf = art && bounds(art.front), br = art && bounds(art.rear);
  const upW = D.map((d) => (d[1] > 0 ? 1 : 0.55));
  const finish = (gs, dmap, texd, wheelAo) => {
    if (!gs.length) return null;
    // lamp surfaces get their own vertices
    let g = compact(join(gs.map((x) => compact(x.g)))); const n0 = g.pos.length / 3, kind = new Uint8Array(n0), T = (i) => table[g.mat[i]];
    for (let i = 0; i < n0; i++) kind[i] = T(i).kind;
    const extra = [], map = new Map(), idx = g.idx.slice();
    if (art && !wheelAo) for (let t = 0; t < idx.length; t += 3) {
      const v = [idx[t], idx[t + 1], idx[t + 2]], p = v.map((i) => g.pos.subarray(3 * i, 3 * i + 3)), z = (p[0][2] + p[1][2] + p[2][2]) / 3, m = T(v[0]), front = z < 0; if (Math.abs(z) < 1.2 || m.kind === K.paint || m.kind === K.window || m.kind === K.plate) continue;
      if (m.slot === 'glass' && !(art.glass && !front && m.kind === K.redlens)) continue; if (m.kind === K.lens) continue;
      const nz = v.reduce((s, i) => s + Math.abs(g.nrm[3 * i + 2]), 0) / 3; if (nz < 0.06) continue;
      const x0 = Math.min(...p.map((q) => Math.abs(q[0]))), x1 = Math.max(...p.map((q) => Math.abs(q[0]))), y0 = Math.min(...p.map((q) => q[1])), y1 = Math.max(...p.map((q) => q[1]));
      if (!(front ? bf : br).some((b) => x1 > b[0] && x0 < b[1] && y1 > b[2] && y0 < b[3])) continue; const k = front ? K.lampF : K.lampR;
      for (let c = 0; c < 3; c++) { const q = v[c] * 4 + (front ? 0 : 1); let j = map.get(q); if (j === undefined) { j = n0 + extra.length; map.set(q, j); extra.push([v[c], m.slot === 'glass' ? K.redlens : k]); } idx[t + c] = j; }
    }
    const n = n0 + extra.length, P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), M = new Uint16Array(n), kd = new Uint8Array(n);
    for (let i = 0; i < n; i++) { const s = i < n0 ? i : extra[i - n0][0]; P.set(g.pos.subarray(3 * s, 3 * s + 3), 3 * i); N.set(g.nrm.subarray(3 * s, 3 * s + 3), 3 * i); U.set(g.uv.subarray(2 * s, 2 * s + 2), 2 * i); M[i] = g.mat[s]; kd[i] = i < n0 ? kind[s] : extra[i - n0][1]; }
    g = { pos: P, nrm: N, uv: U, mat: M, kd, idx };
    // sky seen: gathered over the triangles, a vertex alone would smear what it sees over all of a big one
    const seen = (px, py, pz, nx, ny, nz) => { let sum = 0, tot = 0; for (const q of dmap.maps) { const d = q.d, dot = nx * d[0] + ny * d[1] + nz * d[2]; if (dot < 0.05) continue; let w = dot * (d[1] > 0 ? 1 : 0.5); tot += w; if (d[1] < 0 && !wheelAo) { const t = py / -d[1], gx = Math.abs(px + d[0] * t), gz = Math.abs(pz + d[2] * t); if (gx < 0.95 && gz < 2.4) w *= 0.15; } if (dmap.probe(q, px + nx * 0.012, py + ny * 0.012, pz + nz * 0.012) > -0.012) sum += w; } return tot > 0 ? sum / tot : 1; };
    const AO = new Float32Array(n), AW = new Float32Array(n);
    walk(g, 0.02, 14, (t, v, x, y, z, a, b, c, fn, A) => { const w = [a, b, c]; let nx = 0, ny = 0, nz = 0; for (let k = 0; k < 3; k++) { nx += w[k] * N[v[k]]; ny += w[k] * N[v[k] + 1]; nz += w[k] * N[v[k] + 2]; } const l = Math.hypot(nx, ny, nz) || 1, s = seen(x, y, z, nx / l, ny / l, nz / l); for (let k = 0; k < 3; k++) { const q = w[k] * w[k] * A; AO[v[k] / 3] += q * s; AW[v[k] / 3] += q; } });
    for (let i = 0; i < n; i++) AO[i] = AW[i] > 0 ? AO[i] / AW[i] : 1; const col = new Uint8Array(n * 4), par = new Uint8Array(n * 4), uv = new Uint16Array(n * 2);
    for (let i = 0; i < n; i++) {
      const m = table[M[i]]; let c = m.color, metal = m.metal, rough = m.rough;
      if (m.mg) { const q = texel(m.mg, U[2 * i], U[2 * i + 1]); metal = q[0] * (m.kind === K.disc ? 1 : 1); rough = 1 - q[3] * 0.92; if (m.kind === K.tyre) { metal = 0; rough = 0.86; } }
      const rect = texd && m.tex && atlas.rects[m.tex]; if (rect) { uv[2 * i] = ((rect[0] + U[2 * i] * rect[2]) / atlas.w) * 65535; uv[2 * i + 1] = ((rect[1] + (1 - U[2 * i + 1]) * rect[3]) / atlas.h) * 65535; } else { uv[2 * i] = (8 / atlas.w) * 65535; uv[2 * i + 1] = (8 / atlas.h) * 65535; }
      if (!rect && m.tex && m.kind !== K.paint) { const q = texel(m.tex, U[2 * i], U[2 * i + 1]); c = c.map((x, k) => x * lin(q[k])); }
      if (m.tex && m.kind === K.paint) { uv[2 * i] = U[2 * i] * 65535; uv[2 * i + 1] = (1 - U[2 * i + 1]) * 65535; if (!texd) { const q = texel(m.tex, U[2 * i], U[2 * i + 1]); c = q.slice(0, 3).map(lin); } }
      const ao = AO[i];
      for (let k = 0; k < 3; k++) col[4 * i + k] = Math.round(255 * Math.min(1, Math.max(0, c[k] / (m.kind === K.tyre && rect ? 2 : 1))) ** (1 / 2.2)); col[4 * i + 3] = Math.round(255 * Math.min(1, ao));
      par[4 * i] = Math.round(255 * Math.min(1, metal)); par[4 * i + 1] = Math.round(255 * Math.min(1, Math.max(0.02, rough))); par[4 * i + 2] = kd[i]; par[4 * i + 3] = 0;
    }
    return { pos: P, nrm: N, uv, col, par, idx };
  };
  const slotSort = (gs) => { const o = {}; for (const s of ['paint', 'solid', 'glass']) o[s] = gs.filter((x) => x.m.slot === s && x.g.idx.length); return o; };
  const write = (file, meshes) => {
    const parts = [], info = {}; let Q = 0; for (const k in meshes) if (!meshes[k]) delete meshes[k]; for (const k in meshes) for (const v of meshes[k].pos) Q = Math.max(Q, Math.abs(v)); Q *= 1.0001;
    for (const k in meshes) { const g = compact(meshes[k]), n = g.pos.length / 3; info[k] = { v: n, i: g.idx.length }; parts.push({ t: 'i16', s: 3, a: Int16Array.from(g.pos, (v) => Math.round((v / Q) * 32767)) }, { t: 'i16', s: 3, a: Int16Array.from(g.nrm, (v) => Math.round(Math.max(-1, Math.min(1, v)) * 2047)) }, { t: 'i16', s: 2, a: new Int16Array(g.uv.buffer.slice(0)) }, { t: 'u8', s: 4, a: g.col }, { t: 'u8', s: 4, a: g.par }, { t: 'idx', a: g.idx }); }
    const z = zlib.gzipSync(pack(parts), { level: 9 }); { const q = path.join(TMP, file); fs.writeFileSync(q, z); fs.copyFileSync(q, path.join(OUT, file + '.new')); fs.renameSync(path.join(OUT, file + '.new'), path.join(OUT, file)); }   // in one go: others may be loading it
    return { q: Q, meshes: info, bytes: z.length };
  };
  const S0 = slotSort(b0.o), sub = (g, p) => { if (!g) return g; for (let i = 0; i < g.pos.length; i++) g.pos[i] -= p[i % 3]; return g; };
  const l0 = write(`${model}.0.binz`, { paint: finish(S0.paint, dm, true), solid: finish(S0.solid, dm, true), glass: finish(S0.glass, dm, true), wheel: sub(finish(w0.o, wm, true, true), car.pivots[0]), calF: sub(finish(c0[0].o, dm, true), car.pivots[0]), calR: sub(finish(c0[1].o, dm, true), car.pivots[2]) }); log('lod0', l0.bytes >> 10, 'KB', JSON.stringify(l0.meshes));
  const body1 = finish(b1.o, dm, false), wheel1 = sub(finish(w1.o, wm, false, true), car.pivots[0]);
  // ---- LOD2 : one skin round the whole body, coloured by what is under it
  const near = cloud(ext.map((x) => x.g), 0.01), cls = (id) => { const m = table[id]; return m.kind === K.paint ? 1 : m.kind === K.window ? 2 : m.kind === K.redlens ? 3 : Math.max(...m.color) > 0.25 && !m.tex ? 4 : 0; }, code = [[0, 0], [1, 0], [0, 1], [1, 1], [0.5, 0.5]];
  let sill = 9; for (const { g } of ext) for (let i = 0; i < g.pos.length; i += 3) if (Math.abs(g.pos[i + 2]) < 0.7 && Math.abs(g.pos[i]) > 0.6) sill = Math.min(sill, g.pos[i + 1]); sill += 0.012; log('sill', sill.toFixed(3)); const extAll = join(ext.map((x) => ({ pos: x.g.pos, nrm: x.g.nrm, uv: x.g.uv, mat: x.g.mat, idx: x.g.idx })));
  const skinOf = (h, budget, nw, cw) => {
    const skin = weld(hull(dm1, h, sill), 1e-4, 80);
    for (let i = 0; i < skin.pos.length / 3; i++) { const o = 3 * i, q = near(skin.pos[o], skin.pos[o + 1], skin.pos[o + 2], skin.nrm[o], skin.nrm[o + 1], skin.nrm[o + 2], 0.35), c = code[q ? cls(q[6]) : 0]; skin.mat[i] = 0; if (q) { for (let k = 0; k < 3; k++) skin.nrm[o + k] = q[3 + k]; if (Math.hypot(q[0] - skin.pos[o], q[1] - skin.pos[o + 1], q[2] - skin.pos[o + 2]) < h * 0.9) for (let k = 0; k < 3; k++) skin.pos[o + k] = skin.pos[o + k] * 0.3 + q[k] * 0.7; } skin.uv[2 * i] = c[0]; skin.uv[2 * i + 1] = c[1]; }
    let lo2 = 5e-4, hi2 = 0.3, s2 = skin; for (let i = 0; i < 12; i++) { const e = Math.sqrt(lo2 * hi2), g = simplify(skin, e, nw, ['Prune'], cw); if (g.idx.length / 3 > budget) lo2 = e; else { hi2 = e; s2 = g; } }
    // each triangle takes the material most of it lies on
    const o2 = { pos: [], nrm: [], uv: [], mat: [], idx: [] }, vid = new Map(), p = s2.pos;
    for (let t = 0; t < s2.idx.length; t += 3) {
      const v = [0, 1, 2].map((k) => 3 * s2.idx[t + k]), u = [0, 1, 2].map((k) => p[v[1] + k] - p[v[0] + k]), w = [0, 1, 2].map((k) => p[v[2] + k] - p[v[0] + k]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n) || 1, votes = new Map(), uvOf = new Map();
      for (const [a, b] of [[1 / 3, 1 / 3], [0.6, 0.2], [0.2, 0.6], [0.2, 0.2], [0.45, 0.45], [0.1, 0.45], [0.45, 0.1]]) { const c = 1 - a - b, q = near(...[0, 1, 2].map((k) => p[v[0] + k] * c + p[v[1] + k] * a + p[v[2] + k] * b), n[0] / l, n[1] / l, n[2] / l, 0.1), id = q ? q[6] : black; votes.set(id, (votes.get(id) ?? 0) + 1); if (q && !uvOf.has(id)) uvOf.set(id, [q[7], q[8]]); }
      const byCls = new Map(); for (const [id, c] of votes) { const k = cls(id); byCls.set(k, (byCls.get(k) ?? 0) + c); } const K0 = [...byCls].sort((a, b) => b[1] - a[1])[0][0], m = [...votes].filter(([id]) => cls(id) === K0).sort((a, b) => b[1] - a[1])[0][0], T = table[m];
      for (const q of v) { const o = q / 3, key2 = T.tex ? `${t}|${o}` : o * 4096 + m; let j = vid.get(key2); if (j === undefined) { j = o2.pos.length / 3; vid.set(key2, j); const bad = s2.nrm[q] * n[0] + s2.nrm[q + 1] * n[1] + s2.nrm[q + 2] * n[2] < 0.25 * l; o2.pos.push(p[q], p[q + 1], p[q + 2]); for (let k = 0; k < 3; k++) o2.nrm.push(bad ? n[k] / l : s2.nrm[q + k]); o2.uv.push(...(uvOf.get(m) ?? [0, 0])); o2.mat.push(m); } o2.idx.push(j); }
    }
    const r = { pos: Float32Array.from(o2.pos), nrm: Float32Array.from(o2.nrm), uv: Float32Array.from(o2.uv), mat: Uint16Array.from(o2.mat), idx: Uint32Array.from(o2.idx) }; const fine = refit(r, extAll); r.nrm = fine.nrm; log('skin', h, skin.idx.length / 3, 'error mm', (hi2 * 1e3).toFixed(1), 'tris', r.idx.length / 3); return r;
  };
  const skin2 = skinOf(0.024, BUDGET.body2, 0.03, 0.09), skin1 = SKIN1.has(model) ? (() => {
    // paint from the full model's paint, everything else on its own allowance: one shared error starves the panels of these
    const room = BUDGET.body1 - inner.idx.length / 3, src = p0.o.map((x) => ({ m: x.m, g: compact(x.g) })); let paint = null; for (const [t, a] of [[2e-4, 32], [0.0012, 40], [0.0025, 50]]) { const r = fit(src.map((x) => ({ m: x.m, g: dropBits(weld(x.g, t, a), 0.05) })), Math.round(room * 0.6), 0.03, ['Prune', 'Permissive'], 1e-4, 0.1, () => 1); if (!paint || r.e < paint.e) paint = r; }
    const others = ext.filter((x) => x.m.kind !== K.paint), left = room - tris(paint.o); let rest = null; for (const [c, w] of [[0.02, 0], [0.04, 1], [0.07, 0], [0.07, 1], [0.12, 1], [0.2, 1]]) { const r = fit(others.map((x) => ({ m: x.m, g: dropBits(w ? x.wide : x.g, c) })), left, 0.015, ['Prune', 'Permissive'], 1e-4, 0.2, kk); if (!rest || r.e < rest.e) rest = r; if (r.e < 0.01) break; }
    log('split lod1: paint', tris(paint.o), (paint.e * 1e3).toFixed(1), 'rest', tris(rest.o), (rest.e * 1e3).toFixed(1)); return [...paint.o.map((x) => ({ m: x.m, g: refit(x.g, extAll) })), ...rest.o, { m: table[black], g: inner }];
  })() : null;
  const l1 = write(`${model}.1.binz`, { body: skin1 ? finish(skin1, dm, false) : body1, wheel: wheel1, body2: finish([{ m: table[skin2.mat[0]], g: skin2 }], dm, false), wheel2: plainWheel(wheel1, table) }); log('lod1', l1.bytes >> 10, 'KB', JSON.stringify(l1.meshes));
  // ---- the rally livery as the distant cars wear it: photographed from the left, the right and above into one square
  if (model === 'a3rally') {
    const S = 512, UV = new Float32Array(S * S * 2).fill(-1), Zb = new Float32Array(S * S).fill(-1e9), k = S / 5, draw = (P, n, f, ok) => { for (let t = 0; t < P.idx.length; t += 3) { const v = [P.idx[t], P.idx[t + 1], P.idx[t + 2]]; if (v.reduce((q, i) => q + n(P.nrm, 3 * i), 0) < 0.6) continue; const q = v.map((i) => f(P.pos[3 * i], P.pos[3 * i + 1], P.pos[3 * i + 2])), A = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]); if (Math.abs(A) < 1e-9) continue; for (let y = Math.max(0, Math.floor(Math.min(...q.map((p) => p[1])))); y <= Math.min(S - 1, Math.max(...q.map((p) => p[1]))); y++) for (let x = Math.max(0, Math.floor(Math.min(...q.map((p) => p[0])))); x <= Math.min(S - 1, Math.max(...q.map((p) => p[0]))); x++) { const b = ((x + 0.5 - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (y + 0.5 - q[0][1])) / A, c = ((q[1][0] - q[0][0]) * (y + 0.5 - q[0][1]) - (x + 0.5 - q[0][0]) * (q[1][1] - q[0][1])) / A; if (b < -0.02 || c < -0.02 || b + c > 1.02 || !ok(y)) continue; const z = q[0][2] + b * (q[1][2] - q[0][2]) + c * (q[2][2] - q[0][2]), o = y * S + x; if (z > Zb[o]) { Zb[o] = z; for (let w = 0; w < 2; w++) UV[2 * o + w] = P.uv[2 * v[0] + w] * (1 - b - c) + P.uv[2 * v[1] + w] * b + P.uv[2 * v[2] + w] * c; } } } };
    for (const { g } of p0.o) { draw(g, (n, i) => -n[i], (x, y, z) => [(z / 5 + 0.5) * S, (1.5 - y) * k, -x], (y) => y < S / 4); draw(g, (n, i) => n[i], (x, y, z) => [(0.5 - z / 5) * S, S / 4 + (1.5 - y) * k, x], (y) => y >= S / 4 && y < S / 2); draw(g, (n, i) => n[i + 1], (x, y, z) => [(z / 5 + 0.5) * S, S / 2 + (x + 1.25) * k, y], (y) => y >= S / 2); }
    const uf = path.join(TMP, 'a3uv.raw'); fs.writeFileSync(uf, Buffer.from(UV.buffer)); const r2 = spawnSync(PY, [path.join(ROOT, 'tools/vehicle/sheet_a3.py'), uf, path.join(car.base, 'tex/t7.jpg'), path.join(OUT, 'a3rally.sheet.webp')], { encoding: 'utf8' }); if (r2.status) throw new Error(r2.stderr);
  }
  // ---- lamp and size facts
  const bb = [[9, 9, 9], [-9, -9, -9]]; for (const { s, g } of body) if (!/mirror/i.test(mats[s.mat].name)) for (let i = 0; i < g.pos.length; i++) { const k = i % 3; bb[0][k] = Math.min(bb[0][k], g.pos[i]); bb[1][k] = Math.max(bb[1][k], g.pos[i]); }
  const depthAt = (x, y, s) => { let z = 0; for (const { g } of body) for (let i = 0; i < g.pos.length; i += 3) if (Math.hypot(Math.abs(g.pos[i]) - x, g.pos[i + 1] - y) < 0.05 && g.pos[i + 2] * s > z * s) z = g.pos[i + 2]; return z || s * 2; };
  const at = (p, s) => [...p, +depthAt(p[0], p[1], s).toFixed(3)], rw = car.soups.filter((s) => s.part === 1), rad = rw.reduce((r, s) => { for (let i = 0; i < s.pos.length; i += 3) r = Math.max(r, Math.hypot(s.pos[i + 1] - car.pivots[0][1], s.pos[i + 2] - car.pivots[0][2])); return r; }, 0); let wx0 = 9, wx1 = -9; for (const s of rw) for (const i of s.idx) { wx0 = Math.min(wx0, s.pos[3 * i]); wx1 = Math.max(wx1, s.pos[3 * i]); }
  const info = { pivots: car.pivots.map((p) => p.map((v) => +v.toFixed(4))), radius: +rad.toFixed(4), tyreW: +(wx1 - wx0).toFixed(3), box: bb.map((b) => b.map((v) => +v.toFixed(3))), tips: TIPS[model], lamps: { low: at(art.low0, -1), high: at(art.high0, -1), rear: at(art.rear0, 1) }, atlas: [atlas.w, atlas.h], lod0: l0, lod1: l1 };
  log('done', JSON.stringify(info.box), 'r', info.radius, 'w', info.tyreW);
  return info;
}
const want = process.argv.slice(2), file = path.join(OUT, 'cars.json'); let index = {}; try { index = JSON.parse(fs.readFileSync(file, 'utf8')); } catch {}
for (const m of want.length ? want : Object.keys(DIR)) { console.log('==', m); const r = bake(m); try { index = JSON.parse(fs.readFileSync(file, 'utf8')); } catch {} index[m] = r; fs.writeFileSync(file, JSON.stringify(index)); }
