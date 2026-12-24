// The wheels of the paint shop and of the boss cars: node tools/vehicle/rims/build.mjs [design ...]
// Geometry by the user's own parametric wheel generator (kernel.cjs, a copy of its kernel.js), ten of its designs. Each is written as
//   public/vehicle/rims/<id>.{h,0}.binz  a computer's / a phone's own car        public/vehicle/rims/far.binz  all of them for the others' cars
//   public/vehicle/rims/rims.json        sizes, and what carRims.ts needs to seat a rim in a car's own tyre
// Frame: the left wheel's (outboard -x), its outer flange at x = 0 and at a radius of 1. uv.x holds the group (carRims G), no colours.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { createRequire } from 'node:module';
import { MeshoptSimplifier as M } from '../../../node_modules/three/examples/jsm/libs/meshopt_simplifier.module.js';
import { compact, depthMaps, dirs, join, pack, walk, weld } from '../mesh.mjs'; import { ROOT } from '../source.mjs';
const K = createRequire(import.meta.url)('./kernel.cjs'), TAU = Math.PI * 2; await M.ready;
const OUT = path.join(ROOT, 'public/vehicle/rims'); fs.mkdirSync(OUT, { recursive: true });
/** groups: what a finish colours */ const G = { spoke: 0, face: 1, second: 2, third: 3, barrel: 4, lip: 5, cap: 6, nut: 7 };
const D = {
  star: { studs: 30, cut: 0, spec: { dia: 18, J: 10, ET: 5, tw: 265, ar: 35, pcd: 114.3, padT: 42, disc: 324, proc: 'forged' }, layers: [{ n: 5, wR: 70, wT: 42, fil: 24, sec: 'groove', relief: 5, edge: 3.6, T: 27, dj: -3.9, cone: 0.95, web: 15 }] },
  mesh: { studs: 30, cut: 0, spec: { dia: 18, J: 10.5, ET: 2, lugs: 5, pcd: 112, cb: 64, tw: 265, ar: 35, disc: 320, proc: 'forged', cap: 'hex', padT: 43 }, layers: [{ n: 15, br: 2, gap: 0, fork: 0, spread: 3, wR: 11.5, wT: 9, fil: 4, sec: 'arch', relief: 2.5, edge: 1.2, T: 20, dj: -3.7, cone: 1, web: 15 }] },
  step: { studs: 40, cut: 0, spec: { dia: 20, J: 10, ET: 20, tw: 285, ar: 30, disc: 380, proc: 'forged', step: 14, padT: 40 }, layers: [{ n: 5, br: 2, fork: 0, gap: 17, spread: 1, wR: 50, wT: 20, fil: 20, sec: 'ridge', flat: 0.3, relief: 6, edge: 1.6, es: 'flat', T: 27, under: 4, cone: 1.5, dj: -2.2, web: 17 }] },
  double: { spec: { dia: 20, J: 10, ET: 25, tw: 285, ar: 30, disc: 370, proc: 'forged' }, layers: [{ n: 5, wR: 58, wT: 34, fil: 18, sec: 'arch', relief: 4, T: 25, dj: -1.4, cone: 1.4, edge: 3 }, { n: 10, br: 2, fork: 0.42, spread: 1, wR: 17, wT: 12, phase: 0.5, fil: 9, sec: 'ridge', relief: 3, edge: 1.4, T: 18, lift: 8, dj: 0, cone: 1.8 }] },
  triple: { spec: { dia: 21, J: 10.5, ET: 20, tw: 295, ar: 30, disc: 390, padT: 38, proc: 'forged' }, layers: [{ n: 5, wR: 62, wT: 40, fil: 20, T: 26, dj: -2.6, cone: 1.1, sec: 'groove', relief: 5, edge: 3 }, { n: 5, br: 2, fork: 0.24, spread: 1.04, wR: 34, wT: 18, phase: 0.5, fil: 14, T: 21, lift: 8, dj: -1.2, cone: 1.5, sec: 'ridge', relief: 4, edge: 1.8 }, { n: 5, br: 2, fork: 0.24, spread: 1.04, from: 'free', r0: 0.08, wR: 17, wT: 7, phase: 0.5, fil: 9, T: 9, lift: 3.5, dj: -1.05, cone: 1.5, sec: 'flat', edge: 1, web: 3 }] },
  six: { spec: { dia: 18, J: 9.5, ET: 22, tw: 265, ar: 35, pcd: 114.3, padT: 44, disc: 324, proc: 'forged', hubMill: true }, layers: [{ n: 6, wR: 60, wT: 40, fil: 22, sec: 'arch', relief: 5, edge: 4, T: 28, cone: 1.7 }] },
  lock: { spec: { dia: 19, J: 10, ET: 30, tw: 285, ar: 30, disc: 380, proc: 'forged', cap: 'lock', padT: 40 }, layers: [{ n: 6, br: 2, fork: 0, gap: 22, spread: 0.7, wR: 40, wT: 15, fil: 12, sec: 'ridge', flat: 0.4, relief: 4, edge: 1.2, T: 26, under: 4, cone: 1.8 }] },
  aero: { spec: { dia: 19, J: 8.5, ET: 40, tw: 225, ar: 35, disc: 330, proc: 'flow', cap: 'cover', coverD: 142, padT: 34 }, layers: [{ kind: 'hole', n: 36, hc: 0.93, hl: 14, hi: 17, ho: 19, hr: 0.35, fil: 2, edge: 1, T: 18, cone: 1, web: 9 }] },
  rotor: { cut: 1, spec: { dia: 20, J: 9, ET: 28, tw: 265, ar: 30, disc: 370, proc: 'flow', padT: 38 }, layers: [{ n: 5, wR: 38, wT: 108, twist: 0.3, bias: 1, fil: 11, edge: 3.4, es: 'flat', T: 27, cone: 1.7 }] },
  turbine: { spec: { dia: 19, J: 9, ET: 32, tw: 245, ar: 40, disc: 370, proc: 'cast', padT: 40, padX: 8 }, layers: [{ n: 10, wR: 50, wT: 14, twist: 0.6, bias: 2.1, fil: 12, sec: 'arch', relief: 7, edge: 5, T: 26, cone: 1.5, web: 8 }] },
  // ---- the pink-slip cars' own (slips.ts): after kinds of wheel everybody knows
  y7: { studs: 35, spec: { dia: 19, J: 10, ET: 15, tw: 275, ar: 30, disc: 360, proc: 'forged', padT: 40 }, layers: [{ n: 7, br: 2, fork: 0.45, forkU: 0.2, spread: 1, wR: 34, wT: 15, fil: 14, sec: 'arch', relief: 4, edge: 1.8, T: 24, dj: -2.6, cone: 1.3, web: 14 }] },
  y5: { spec: { dia: 19, J: 10, ET: 20, tw: 275, ar: 30, disc: 370, proc: 'forged', padT: 40 }, layers: [{ n: 5, br: 2, fork: 0.35, forkU: 0.6, spread: 0.95, wR: 50, wT: 22, fil: 24, sec: 'groove', relief: 4, edge: 2.4, T: 26, dj: -1.4, cone: 1.4 }] },
  y9: { spec: { dia: 20, J: 10, ET: 22, tw: 285, ar: 30, disc: 380, proc: 'forged' }, layers: [{ n: 9, br: 2, fork: 0.55, spread: 1, wR: 26, wT: 12, fil: 9, sec: 'ridge', flat: 0.25, relief: 4, edge: 1.4, T: 24, dj: -1, cone: 1.7 }] },
  bbs: { studs: 40, spec: { dia: 17, J: 9.5, ET: 8, lugs: 5, pcd: 112, tw: 245, ar: 40, disc: 300, proc: 'forged', cap: 'hex', padT: 42 }, layers: [{ n: 20, br: 2, gap: 0, fork: 0, spread: 2, wR: 9.5, wT: 8, fil: 3, sec: 'arch', relief: 2.4, edge: 1, T: 18, dj: -3.2, cone: 1, web: 14 }] },
  weave: { spec: { dia: 19, J: 10, ET: 20, tw: 275, ar: 30, disc: 360, proc: 'forged', padT: 40 }, layers: [{ n: 10, br: 2, gap: 0, fork: 0.12, spread: 2, wR: 15, wT: 11, fil: 6, sec: 'ridge', relief: 3, edge: 1.2, T: 22, dj: -1.6, cone: 1.3 }] },
  dish3: { studs: 30, spec: { dia: 18, J: 11, ET: 0, tw: 285, ar: 30, pcd: 114.3, disc: 320, proc: 'forged', padT: 40 }, layers: [{ n: 3, br: 2, gap: 26, fork: 0, spread: 0.55, wR: 78, wT: 34, fil: 24, sec: 'arch', relief: 5, edge: 3, T: 28, dj: -4.4, cone: 0.9, web: 14 }] },
  eight: { studs: 32, spec: { dia: 16, J: 9, ET: 0, lugs: 4, pcd: 114.3, tw: 225, ar: 45, disc: 270, proc: 'cast', padT: 42 }, layers: [{ n: 8, wR: 40, wT: 30, fil: 16, sec: 'arch', relief: 6, edge: 4, T: 27, dj: -3.4, cone: 1, web: 14 }] },
  slots: { studs: 0, spec: { dia: 17, J: 9, ET: 10, tw: 255, ar: 45, disc: 300, proc: 'cast', padT: 38 }, layers: [{ kind: 'hole', n: 5, hc: 0.56, hl: 62, hi: 44, ho: 74, hr: 0.75, fil: 6, edge: 5, T: 24, cone: 1.2, dj: -2.4, web: 10 }] },
  drill: { spec: { dia: 19, J: 9.5, ET: 25, tw: 265, ar: 35, disc: 330, proc: 'forged', cap: 'lock', padT: 38 }, layers: [{ kind: 'hole', n: 20, hc: 0.68, hl: 34, hi: 24, ho: 34, hr: 0.9, fil: 3, edge: 2, T: 20, cone: 1.4, dj: -1, web: 9 }] },
  swirl: { spec: { dia: 20, J: 10, ET: 24, tw: 285, ar: 30, disc: 370, proc: 'forged' }, layers: [{ n: 7, br: 2, fork: 0.3, spread: 0.9, wR: 30, wT: 13, twist: 0.42, bias: 1.5, fil: 11, sec: 'ridge', flat: 0.2, relief: 4, edge: 1.5, T: 24, cone: 1.5, dj: -1 }] },
  blade: { cut: 1, spec: { dia: 21, J: 10, ET: 26, tw: 295, ar: 30, disc: 390, proc: 'forged' }, layers: [{ n: 9, wR: 34, wT: 56, twist: 0.34, bias: 1.3, fil: 7, sec: 'ridge', flat: 0.1, relief: 6, edge: 2.4, T: 25, cone: 1.5 }] },
  fan: { spec: { dia: 19, J: 9.5, ET: 20, tw: 265, ar: 35, disc: 360, proc: 'forged' }, layers: [{ n: 18, wR: 24, wT: 15, twist: 0.5, bias: 1.7, fil: 6, sec: 'arch', relief: 4, edge: 2, T: 22, cone: 1.3, dj: -1.4 }] },
  ten: { studs: 40, spec: { dia: 18, J: 10, ET: 12, tw: 275, ar: 35, disc: 340, proc: 'forged', padT: 42 }, layers: [{ n: 10, wR: 26, wT: 17, fil: 11, sec: 'arch', relief: 4, edge: 2.2, T: 25, dj: -3, cone: 1, web: 14 }] },
  fourteen: { spec: { dia: 20, J: 10, ET: 25, tw: 285, ar: 30, disc: 380, proc: 'forged' }, layers: [{ n: 14, wR: 21, wT: 12, fil: 8, sec: 'ridge', relief: 4, edge: 1.4, T: 24, cone: 1.8, dj: -0.6 }] },
  twist5: { spec: { dia: 20, J: 10.5, ET: 18, tw: 295, ar: 30, disc: 380, proc: 'forged' }, layers: [{ n: 5, br: 3, fork: 0.28, spread: 0.92, wR: 56, wT: 14, fil: 14, sec: 'ridge', flat: 0.3, relief: 4, edge: 1.6, T: 25, cone: 1.6, dj: -1.4 }] },
  star6: { studs: 36, spec: { dia: 19, J: 10.5, ET: 8, tw: 285, ar: 30, disc: 350, proc: 'forged', padT: 42 }, layers: [{ n: 6, wR: 70, wT: 24, waist: 0.86, fil: 22, sec: 'ridge', relief: 8, edge: 3, T: 28, dj: -3.6, cone: 1, web: 15 }] },
  bolt: { cut: 1, spec: { dia: 20, J: 9.5, ET: 28, tw: 275, ar: 30, disc: 370, proc: 'flow' }, layers: [{ n: 5, wR: 60, wT: 38, bend: 24, bendAt: 0.55, fil: 14, sec: 'flat', edge: 3, es: 'flat', T: 26, cone: 1.6 }] },
  shard: { cut: 1, spec: { dia: 21, J: 10, ET: 28, tw: 285, ar: 30, disc: 390, proc: 'flow' }, layers: [{ n: 10, br: 2, fork: 0.5, spread: 1.1, wR: 24, wT: 13, bend: 13, bendAt: 0.6, fil: 9, sec: 'ridge', flat: 0.4, relief: 3, edge: 1.8, T: 23, cone: 1.8 }] },
  under: { spec: { dia: 20, J: 10.5, ET: 16, tw: 295, ar: 30, disc: 380, proc: 'forged' }, layers: [{ n: 7, wR: 34, wT: 26, fil: 14, sec: 'arch', relief: 4, edge: 2.4, T: 23, cone: 1.1, dj: -3 }, { n: 7, wR: 26, wT: 13, phase: 0.5, fil: 10, sec: 'ridge', relief: 4, edge: 1.6, T: 17, lift: 9, dj: -0.4, cone: 1.8 }] },
  crown: { spec: { dia: 19, J: 10, ET: 18, tw: 275, ar: 35, disc: 360, proc: 'forged' }, layers: [{ n: 6, br: 2, fork: 0.5, spread: 1, wR: 38, wT: 16, fil: 14, sec: 'arch', relief: 5, edge: 2, T: 25, cone: 1.5, dj: -1.8 }] },
  tri: { spec: { dia: 18, J: 8.5, ET: 30, lugs: 4, pcd: 100, tw: 215, ar: 40, disc: 290, proc: 'cast', padT: 34 }, layers: [{ n: 3, wR: 96, wT: 70, waist: 0.8, fil: 26, sec: 'arch', relief: 7, edge: 5, T: 27, cone: 1.4 }] },
  turbo: { spec: { dia: 18, J: 9, ET: 30, tw: 245, ar: 40, disc: 320, proc: 'cast', padT: 34 }, layers: [{ n: 24, wR: 22, wT: 24, twist: 0.22, bias: 1, fil: 5, sec: 'ridge', flat: 0, relief: 5, edge: 2, T: 20, cone: 1.1, web: 26 }] },
  dub: { spec: { dia: 22, J: 10, ET: 26, tw: 285, ar: 25, disc: 390, proc: 'forged' }, layers: [{ n: 5, br: 2, gap: 30, fork: 0, spread: 0.72, wR: 78, wT: 26, fil: 16, sec: 'groove', relief: 4, edge: 2.4, T: 27, cone: 1.9, dj: -0.8 }, { n: 5, wR: 30, wT: 44, phase: 0.5, fil: 14, sec: 'flat', edge: 2, T: 14, lift: 5, dj: -1.6, cone: 1.6 }] },
  truck: { studs: 24, spec: { dia: 18, J: 9, ET: 0, lugs: 6, pcd: 139.7, cb: 78, tw: 285, ar: 60, disc: 340, proc: 'cast', padT: 40 }, layers: [{ kind: 'hole', n: 8, hc: 0.66, hl: 44, hi: 40, ho: 58, hr: 0.4, fil: 6, edge: 4, T: 24, cone: 1, dj: -3, web: 12 }] },
};
/** mm of error of the spokes and of the turned parts, segments round, the grid, and the triangles aimed at */
const LOD = { h: { e: 0.12, cell: 2.6, seg: 112, small: 1 }, 0: { e: 0.8, cell: 3.6, seg: 56, small: 0.5 }, far: { e: 2.6, cell: 7, seg: 24, small: 0 } };
const g0 = (m, mat) => ({ pos: Float32Array.from(m.pos), nrm: Float32Array.from(m.nor), uv: new Float32Array((m.pos.length / 3) * 2), mat: new Uint16Array(m.pos.length / 3).fill(mat), idx: Uint32Array.from(m.idx) });
/** the drawing's faces by group: idx up to n0 is the face, the rest edge and wall */
const two = (m, a, b) => { const g = g0(m, b), o = []; for (const [i0, i1, k] of [[0, m.n0, a], [m.n0, m.idx.length, b]]) if (i1 > i0) { const x = compact({ ...g, idx: g.idx.slice(i0, i1) }); x.mat.fill(k); o.push(x); } return o; };
const turn = (g, n, at = 0) => join(Array.from({ length: n }, (_, k) => { const c = Math.cos((TAU * k) / n + at), s = Math.sin((TAU * k) / n + at), r = (a) => { const o = new Float32Array(a.length); for (let i = 0; i < a.length; i += 3) { o[i] = a[i] * c - a[i + 1] * s; o[i + 1] = a[i] * s + a[i + 1] * c; o[i + 2] = a[i + 2]; } return o; }; return { ...g, pos: r(g.pos), nrm: r(g.nrm) }; }));
const shift = (g, x) => { const p = g.pos.slice(); for (let i = 0; i < p.length; i += 3) p[i] += x; return { ...g, pos: p }; };
/** mm in, mm out; the edges of a sector stay, so that its copies fit together */
function thin(g, err, flags = ['LockBorder']) {
  g = weld(g, 0.02, 24); if (g.idx.length < 30) return g; const n = g.pos.length / 3, w = 5; let R = 0; for (const v of g.pos) R = Math.max(R, Math.abs(v)); const nw = Math.max(err * 2.2, 0.3) / R; void w;
  const [idx] = M.simplifyWithAttributes(g.idx, g.pos, 3, g.nrm, 3, [nw, nw, nw], null, 0, err, ['ErrorAbsolute', ...flags]); return compact({ ...g, idx }) ;
}
function make(id, lod) {
  const d = D[id], L = LOD[lod], Ls = d.layers.map((l) => K.mkLayer(l)), p = K.prepare(d.spec, Ls), F = p.F, S = F.S, parts = [], far = lod === 'far';
  Ls.forEach((l, i) => { const r = K.layerMesh(F, Ls, p.objs, i, L.cell); for (const q of r.parts) { const [a, b] = i === 0 ? [d.cut ? G.face : G.spoke, G.spoke] : i === 1 ? [G.second, G.second] : [G.third, G.third], gs = a === b ? [g0(q, a)] : two(q, a, b); for (const g of gs) parts.push(turn(thin(g, L.e), q.G)); } });
  const lathe = (pts, o, m, seg = L.seg) => g0(K.lathe(pts, seg, o), m), loop = F.rim.loop, zc = F.hw - Math.max(6, S.step ? S.step + 4 : 0), rl = K.lathe(far ? loop.filter((_, i) => i % 3 === 0 || i > loop.length - 2) : loop, L.seg, { closed: true, split: (i) => (loop[far ? Math.min(i * 3, loop.length - 1) : i][1] > zc ? 1 : 0) }); rl.n0 = rl.n0 ?? 0;
  for (const g of two(rl, G.barrel, d.studs || d.cut ? G.lip : G.barrel)) parts.push(g);
  const top = Math.max(F.zH, ...p.objs.filter((o, i) => Ls[i].on && o.hub).map((o) => o.z0)), h = K.hardware(F, top), sm = (g, e = 1) => thin(g, L.e * e, []);
  if (!far && h.nut) { const nut = join([g0(h.nut, G.nut)].map((g) => turn(g, 6))); parts.push(turn(shift(sm(nut), F.lugR), F.lugs), turn(shift(sm(g0(h.seat, G.nut)), F.lugR), F.lugs)); }
  if (h.nutBig) parts.push(turn(thin(g0(h.nutBig, G.cap), L.e), h.nutBig.G)); parts.push(sm(g0(h.cap, G.cap), far ? 1 : 0.6));
  if (d.studs && !far && p.base) { const r = p.base.rI + p.base.L.web * 0.5, z = p.base.zL; parts.push(turn(shift(sm(g0(K.lathe(K.fillet([[0.01, z + 3.4, 0], [2.7, z + 3.4, 1], [3.3, z + 1.2, 0.6], [4.4, z + 0.9, 0.4], [4.4, z - 2, 0]], false), lod === 'h' ? 10 : 6, {}), G.nut)), r), d.studs, TAU / d.studs / 2)); }
  // into the wheel's frame: the axle along x, the outer flange at 0
  const Q = F.R + 17.5, Z = F.hw + 11, g = join(parts); for (const a of [g.pos, g.nrm]) for (let i = 0; i < a.length; i += 3) { const [x, y, z] = [a[i], a[i + 1], a[i + 2]]; if (a === g.pos) { a[i] = (Z - z) / Q; a[i + 1] = y / Q; a[i + 2] = x / Q; } else { a[i] = -z; a[i + 1] = y; a[i + 2] = x; } }
  // seen from outside only: what the spokes and the barrel hide goes
  const eyes = dirs(170, -1).filter((e) => e[0] < -0.16), dm = depthMaps(g.pos, g.idx, eyes, far ? 260 : 520), T = g.idx.length / 3, hit = new Uint8Array(T);
  const n = g.pos.length / 3, AO = new Float32Array(n), W = new Float32Array(n);
  walk(g, 0.02, 14, (t, v, x, y, z, a, b, c, _, A) => {
    const w = [a, b, c]; let nx = 0, ny = 0, nz = 0; for (let k = 0; k < 3; k++) { nx += w[k] * g.nrm[v[k]]; ny += w[k] * g.nrm[v[k] + 1]; nz += w[k] * g.nrm[v[k] + 2]; } let s = 0, all = 0;
    for (const m of dm.maps) { const q = m.d[0] * nx + m.d[1] * ny + m.d[2] * nz; if (q < 0.03) continue; all += q; if (dm.probe(m, x + nx * 0.02, y + ny * 0.02, z + nz * 0.02) > -0.016) s += q; } const o = all ? s / all : 0; if (o > 0) hit[t / 3] = 1;
    for (let k = 0; k < 3; k++) { const q = w[k] * w[k] * A; AO[v[k] / 3] += q * o * Math.min(1, all / 22); W[v[k] / 3] += q; }
  });
  const idx = []; for (let t = 0; t < T; t++) if (hit[t]) idx.push(g.idx[3 * t], g.idx[3 * t + 1], g.idx[3 * t + 2]);
  let o = compact({ ...g, ao: AO.map((a, i) => (W[i] ? a / W[i] : 1)), idx: Uint32Array.from(idx) });
  if (far) { const full = o; for (let e = 0.006; e < 0.2; e *= 1.25) { const nw = e * 1.6, [ix] = M.simplifyWithAttributes(full.idx, full.pos, 3, full.nrm, 3, [nw, nw, nw], null, 0, e, ['ErrorAbsolute', 'Prune', 'Permissive']); o = compact({ ...full, idx: ix }); if (ix.length / 3 < 620) break; } }
  return { g: o, F, Q, Z, hub: top, objs: p.objs, Ls };
}
const mesh = ({ g }) => { const n = g.pos.length / 3, col = new Uint8Array(4 * n), par = new Uint8Array(4 * n), uv = new Uint16Array(2 * n); for (let i = 0; i < n; i++) { col.fill(255, 4 * i, 4 * i + 3); col[4 * i + 3] = Math.round(255 * Math.min(1, g.ao[i])); par[4 * i + 2] = 11; uv[2 * i] = g.mat[i]; } return { pos: g.pos, nrm: g.nrm, uv, col, par, idx: g.idx }; };
const write = (file, meshes) => {
  const parts = [], info = {}; let q = 0; for (const k in meshes) for (const v of meshes[k].pos) q = Math.max(q, Math.abs(v)); q *= 1.0001;
  for (const k in meshes) { const g = meshes[k]; info[k] = { v: g.pos.length / 3, i: g.idx.length }; parts.push({ t: 'i16', s: 3, a: Int16Array.from(g.pos, (v) => Math.round((v / q) * 32767)) }, { t: 'i16', s: 3, a: Int16Array.from(g.nrm, (v) => Math.round(Math.max(-1, Math.min(1, v)) * 2047)) }, { t: 'i16', s: 2, a: new Int16Array(g.uv.buffer.slice(0)) }, { t: 'u8', s: 4, a: g.col }, { t: 'u8', s: 4, a: g.par }, { t: 'idx', a: g.idx }); }
  const z = zlib.gzipSync(pack(parts), { level: 9 }); fs.writeFileSync(path.join(OUT, file), z); return { q, meshes: info, bytes: z.length };
};
// --own: the pink-slip cars' only (no far shape: a rival is always drawn as a full car); they are added to the list
const own = process.argv[2] === '--own', want = own ? (process.argv.length > 3 ? process.argv.slice(3) : Object.keys(D).slice(10)) : process.argv.slice(2), index = {}, far = {};
for (const id of want.length ? want : Object.keys(D).slice(0, 10)) {
  const h = make(id, 'h'), l = make(id, '0'), f = own ? null : make(id, 'far'), { Q, Z, objs, Ls } = h; if (f) far[id] = mesh(f);
  // how far in (in flange radii) the spokes reach where the brake is: the disc and the caliper have to stay behind that
  let back = 0; for (let r = 0.35; r < 0.86; r += 0.02) for (let i = 0; i < objs.length; i++) { const o = objs[i], R = r * Q; if (Ls[i].on && R > o.rs && R < o.re) back = Math.max(back, (Z - o.back(R)) / Q); }
  index[id] = { whole: write(`${id}.h.binz`, { rim: mesh(h) }), lod0: write(`${id}.0.binz`, { rim: mesh(l) }), back: +back.toFixed(4) };
  console.log(id.padEnd(8), 'triangles', h.g.idx.length / 3, l.g.idx.length / 3, f ? f.g.idx.length / 3 : 0, 'KB', index[id].whole.bytes >> 10, index[id].lod0.bytes >> 10, 'behind the spokes at', back.toFixed(3));
}
if (!want.length) { const f = write('far.binz', far); fs.writeFileSync(path.join(OUT, 'rims.json'), JSON.stringify({ rims: index, far: f })); console.log('far', f.bytes >> 10, 'KB'); }
if (own) { const f = path.join(OUT, 'rims.json'), J = JSON.parse(fs.readFileSync(f, 'utf8')); Object.assign(J.rims, index); fs.writeFileSync(f, JSON.stringify(J)); }
