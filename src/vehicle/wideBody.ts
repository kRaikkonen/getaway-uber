// Wide bodies for the boss cars, built here and fitted to each car's own panels as the bake measured them (cars.json `wide`): arch flares,
// skirts, a front lip, a diffuser and something on the tail. The tyres are wider and stand flush with the flares. Painted parts go into the
// paint mesh, so the livery runs over them; lips, blades and rivets are bare black and steel.
import { bodyKind } from './slips';
import { CarInfo, K, Mesh } from './carData';
import { Build } from './policeGear';
import { Field, Haunch, ease, outAt } from './bulge';
import { FIT } from './liveries';

type P3 = [number, number, number]; type C3 = [number, number, number];
interface Wide { front: number[][]; rear: number[][]; sill: number[][]; nose: number[][]; tail: number[][]; deck: number[][] }
interface Style { front: number; rear: number; flange: number; skirt: number; lip: number; tail: 'duck' | 'low' | 'wing' | 'roof' | 'none'; rivets: boolean; tyre: number; /** a bigger wing: half width, height over the boot, depth, how far back; small wings on the corners of the nose */ wing?: [number, number, number, number]; canards?: number;
  /** how the flare rises out of the panel: 'box' bolted on with a square shoulder, 'round' moulded into it */ shape?: 'box' | 'round'; /** flares and skirts in bare carbon */ carbon?: boolean; /** louvres over the front wheels */ vents?: number; /** a second blade under the lip, plates at its ends */ lip2?: boolean; /** upright winglets on the skirts */ fins?: number; /** an intake in the skirt before the rear wheels */ scoop?: boolean; /** the skirt's upper edge swings up in the middle (m) */ wave?: number; /** fins of the diffuser, how far they reach out */ blades?: [number, number]; /** one piece, no swan necks: a wing on its own feet, bowed */ bow?: number }
/** How far each kit stands out (metres a side). */
const STYLE: Record<string, Style> = {
  bmw: { front: 0.05, rear: 0.074, flange: 0.1, skirt: 0.04, lip: 0.05, tail: 'duck', rivets: true, tyre: 1.12 },
  mazda3: { front: 0.042, rear: 0.056, flange: 0.112, skirt: 0.032, lip: 0.042, tail: 'low', rivets: false, tyre: 1.14 },
  s3: { front: 0.046, rear: 0.062, flange: 0.09, skirt: 0.036, lip: 0.045, tail: 'roof', rivets: false, tyre: 1.12 },
  altima: { front: 0.052, rear: 0.07, flange: 0.1, skirt: 0.042, lip: 0.05, tail: 'duck', rivets: true, tyre: 1.12 },
  a7l: { front: 0.085, rear: 0.112, flange: 0.125, skirt: 0.066, lip: 0.105, tail: 'wing', rivets: true, tyre: 1.24, wing: [0.9, 0.3, 0.31, 0.07], canards: 2 },
  wrx: { front: 0.05, rear: 0.064, flange: 0.096, skirt: 0.04, lip: 0.055, tail: 'wing', rivets: true, tyre: 1.08 },
};
/** They come with a wing of their own. */
const WINGED = new Set(['supra4', 'gtr_pro', 'nsxr', 'r34', 'r32', 'dc2', 'ek9', 'm3e30', 'r35', 'gryaris']);
/** Six schools of kit; what is not listed wears the bolted one (after the workshops everybody knows, without their names or badges). */
const SCHOOL: Record<string, string> = Object.fromEntries(Object.entries({
  // square bolt-on arches, big rivets, deep lip, tall wing or a duck tail: the drift yards
  bunny: 'gr86 s13 z34 e36 supra5 m2g87 r32 s2000 ek9 m4f82',
  // bare carbon, louvres, winglets one over the other: money
  carbon: 'g63 rsq8 gle63 x5 s580 sl63 rs7 i8 tahoepd m5 cls53',
  // moulded round arches, double lip with end plates, a big diffuser: the expressway
  smooth: 'r34 r35 supra4 nsxr chaser accord m3e92 m5e39',
  // close-fitting, sharp blades, winglets on the skirts, a low tail
  sharp: 'rs3 rs4b7 rs4b9 rs5 rs5b10 ttrs r8 q5 s4 rav4',
  // flowing: swollen arches, waving skirts with an intake, a bowed one-piece wing
  flow: 'gtr_pro dc2 camry e320 prius c63s',
}).flatMap(([k, v]) => v.split(' ').map((m) => [m, k])));
/** The kits of the other rivals (slips.ts), by school and by the shape of the car. */
function styleOf(model: string): Style {
  const k = bodyKind(model), n = [...model].reduce((s, c) => s * 31 + c.charCodeAt(0), 7) % 6, u = k === 'u', rear = u || k === 'w' || k === 'h', own = WINGED.has(model), v = 0.004 * n, tail = (t: Style['tail']): Style['tail'] => (own ? 'none' : rear ? 'roof' : t), wing = (w: number, up: number, ch: number, aft: number) => (rear || own ? {} : { wing: [w, up, ch, aft] as [number, number, number, number] });
  switch (SCHOOL[model]) {
    case 'bunny': return { front: 0.078 + v / 2, rear: 0.1 + v / 2, flange: 0.112, skirt: 0.062, lip: 0.095 + v, tail: tail(n % 2 ? 'wing' : 'duck'), rivets: true, tyre: 1.22, shape: 'box', canards: 1, blades: [4, 0.03], ...wing(0.84, 0.31, 0.27, 0.06) };
    case 'carbon': return { front: 0.066 + v / 2, rear: 0.084 + v / 2, flange: u ? 0.12 : 0.1, skirt: 0.058, lip: u ? 0.065 : 0.075, tail: tail(n % 2 ? 'low' : 'duck'), rivets: false, tyre: 1.18, shape: 'round', carbon: true, vents: 4, canards: u ? 1 : 2, fins: 2, blades: [8, 0.03] };
    case 'smooth': return { front: 0.07 + v / 2, rear: 0.092 + v / 2, flange: 0.13, skirt: 0.052, lip: 0.08 + v, tail: tail('wing'), rivets: false, tyre: 1.2, shape: 'round', lip2: true, vents: 3, blades: [6, 0.09], ...wing(0.88, 0.27, 0.28, 0.05) };
    case 'sharp': return { front: 0.05 + v / 2, rear: 0.066 + v / 2, flange: 0.09, skirt: 0.044, lip: u ? 0.05 : 0.06, tail: tail('low'), rivets: false, tyre: 1.14, lip2: true, fins: 1, blades: [5, 0.04], canards: 1 };
    case 'flow': return { front: 0.078, rear: 0.108, flange: 0.14, skirt: 0.066, lip: 0.07, tail: tail('wing'), rivets: false, tyre: 1.22, shape: 'round', scoop: true, wave: 0.05, blades: [4, 0.05], ...wing(0.72, 0.17, 0.3, 0.0), bow: 0.055 };
  }
  const w = [0.082, 0.07, 0.076, 0.088, 0.066, 0.079][n];
  return { front: w, rear: w * 1.3, flange: u ? 0.13 : 0.108 + 0.003 * n, skirt: w * 0.76, lip: u ? 0.06 : 0.07 + 0.006 * n, tail: tail(n % 3 ? 'wing' : 'duck'), rivets: true, tyre: 1.2, ...(n % 3 ? wing(0.82 + 0.02 * n, 0.2 + 0.025 * n, 0.26, 0.05) : {}), ...(!u && n % 2 ? { canards: 1 + (n === 3 ? 1 : 0) } : {}) };
}
const OF: Record<string, string> = { boss1: 'bmw', boss2: 'mazda3', boss3: 's3', boss4: 'wrx', boss5: 'altima', boss6: 'a7l' };
/** 'wide': the kit on its own, in any colour (the Altima's, from the paint shop). */
export const wearsWide = (livery: string, model: string) => OF[livery] === model || livery === 'slip:' + model || livery === 'cop:' + model || (livery === 'wide' && model === 'altima');
export interface WideKit { paint: Mesh; solid: Mesh; /** where the wheels stand now (|x|, front and rear) and how much wider they are */ track: [number, number]; tyre: number; /** where the car's own panels go */ field: Field }

const BLACK: C3 = [0.012, 0.012, 0.013], STEEL: C3 = [0.42, 0.42, 0.43], CARBON: C3 = [0.018, 0.018, 0.02], WHITE: C3 = [1, 1, 1];
const mid = (a: number[]) => [...a].sort((x, y) => x - y)[a.length >> 1];

/** A net of points with smooth normals; it looks towards `out`. */
function net(b: Build, R: P3[][], out: P3, c: C3, metal: number, rough: number, kind: number, ao: (i: number, j: number) => number = () => 1) {
  const n = R.length, m = R[0].length, N = R.map((r) => r.map(() => [0, 0, 0])); let look = 0;
  const F = (A: P3, B: P3, C: P3) => { const u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], w = [C[0] - A[0], C[1] - A[1], C[2] - A[2]]; return [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; };
  for (let i = 0; i + 1 < n; i++) for (let j = 0; j + 1 < m; j++) for (const T of [[[i, j], [i + 1, j], [i + 1, j + 1]], [[i, j], [i + 1, j + 1], [i, j + 1]]]) { const f = F(R[T[0][0]][T[0][1]], R[T[1][0]][T[1][1]], R[T[2][0]][T[2][1]]); look += f[0] * out[0] + f[1] * out[1] + f[2] * out[2]; for (const [p, q] of T) for (let k = 0; k < 3; k++) N[p][q][k] += f[k]; }
  const s = look < 0 ? -1 : 1, id = R.map((r, i) => r.map((p, j) => { const v = N[i][j], l = Math.hypot(v[0], v[1], v[2]) || 1; return b.v(p[0], p[1], p[2], (s * v[0]) / l, (s * v[1]) / l, (s * v[2]) / l, c, metal, rough, kind, ao(i, j)); }));
  for (let i = 0; i + 1 < n; i++) for (let j = 0; j + 1 < m; j++) { const q = [id[i][j], id[i + 1][j], id[i + 1][j + 1], id[i][j + 1]]; if (s > 0) b.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); else b.i.push(q[0], q[2], q[1], q[0], q[3], q[2]); }
}

/** An arch as measured, without its gaps: angle (degrees, 0 = towards the tail), lip radius, x of the skin at 0, 3, 6, 9, 12 cm from the lip. */
function clean(rows: number[][]): number[][] {
  const r0 = mid(rows.map((r) => r[1])), top = Math.max(...rows.map((r) => r[3])); let R = rows.map((r) => [r[0], Math.abs(r[1] - r0) < 0.035 ? r[1] : NaN, ...r.slice(2).map((x) => (x > top - 0.13 ? x : NaN))]);
  for (let k = 1; k < 7; k++) { const ok = R.map((r, i) => [i, r[k]]).filter((q) => !Number.isNaN(q[1])); if (!ok.length) { for (const r of R) r[k] = k === 1 ? r0 : top; continue; } R.forEach((r, i) => { if (!Number.isNaN(r[k])) return; const a = [...ok].reverse().find((q) => q[0] < i), z = ok.find((q) => q[0] > i); r[k] = a && z ? a[1] + ((z[1] - a[1]) * (i - a[0])) / (z[0] - a[0]) : (a ?? z)![1]; }); }
  for (let p = 0; p < 3; p++) R = R.map((r, i) => r.map((v, k) => (k && i && i < R.length - 1 ? (R[i - 1][k] + 2 * v + R[i + 1][k]) / 4 : v))); for (const r of R) r[2] = Math.max(r[2], r[3] - 0.002);
  return R;
}

/** q: the quantisation of the mesh it is joined to; far: 0 the player's, 1 the nearest others, 2 the distance. */
export function wideBody(model: string, info: CarInfo, q: number, far: 0 | 1 | 2, wheel: Mesh, wheelQ: number): WideKit {
  const S = STYLE[model] ?? styleOf(model), W = info.wide as unknown as Wide, p = new Build(q), b = new Build(q), PV = info.pivots, A = [clean(W.front), clean(W.rear)].map((R) => R.filter((r) => r[0] > -5 && r[0] < 185)), step = far === 2 ? 5 : far ? 2 : 1, rows = far === 2 ? 2 : far ? 4 : 7, D = 0.006;
  const lips: number[] = [];
  const sy = mid(W.sill.map((r) => r[1])), sx = W.sill.filter((r) => Math.abs(r[1] - sy) < 0.03), xAt = (z: number) => { let m = sx[0]; for (const r of sx) if (Math.abs(r[0] - z) < Math.abs(m[0] - z)) m = r; return m[2]; };
  const skin = (r: number[], e: number) => { const t = Math.min(3.999, Math.max(0, e / 0.03)), i = Math.floor(t); return r[2 + i] + (r[3 + i] - r[2 + i]) * (t - i); };
  // ---- the car's own panels, out round the wheels and along the sills
  const belt = FIT[model]?.belt ?? 0.94, box = S.shape === 'box' || S.rivets, tops = A.map((arch) => arch.reduce((m, r) => (Math.abs(r[0] - 90) < Math.abs(m[0] - 90) ? r : m)));
  const field: Field = { arches: A.map((arch, ax): Haunch => ({ y: PV[ax ? 3 : 1][1], z: PV[ax ? 3 : 1][2], r: mid(arch.map((r) => r[1])), w: ax ? S.rear : S.front, up: box ? 0.3 : 0.36, door: (box ? 0.34 : 0.5) + (ax ? 0.08 : 0), end: ax ? 0.44 : 0.36, side: ax ? -1 : 1 })) as [Haunch, Haunch], sill: sy, skirt: S.skirt, skirtUp: 0.26 + (S.wave ?? 0), belt, x0: 0, x1: 0, hold: box ? 1.5 : 1.15 };
  const side = Math.min(skin(tops[0], 0.03), skin(tops[1], 0.03)); field.x0 = side * 0.6; field.x1 = side * 0.88; const wide = (y: number, z: number) => outAt(field, y, z);
  A.forEach((arch, ax) => {
    const [, cy, cz] = PV[ax ? 3 : 1], H = field.arches[ax]; void arch; lips.push(skin(tops[ax], 0) + wide(cy + H.r, cz));
  });
  // ---- a blade under the sills, and what stands on it
  const z0 = field.arches[0].z + field.arches[0].r + 0.03, z1 = field.arches[1].z - field.arches[1].r - 0.03, nz = far === 2 ? 2 : far ? 6 : 24, sillX = (z: number) => xAt(z) + wide(sy + 0.01, z);
  for (const s of [-1, 1]) {
    const prof = Array.from({ length: nz + 1 }, (_, i) => { const z = z0 + ((z1 - z0) * i) / nz; return { z, x: xAt(z), o: sillX(z) + 0.004 }; });
    net(b, prof.map(({ z, x, o }) => [[s * (o - 0.03), sy + 0.004, z], [s * (o + 0.02), sy - 0.002, z], [s * (o + 0.02), sy - 0.014, z], [s * (x - 0.08), sy - 0.014, z]] as P3[]), [s * 0.2, -1, 0], BLACK, 0, 0.3, K.solid, (_, j) => [1, 1, 0.8, 0.25][j]);
    if (!far) net(b, prof.map(({ z, o }) => [[s * (o - 0.03), sy + 0.0042, z], [s * (o + 0.02), sy - 0.0018, z]] as P3[]), [0, 1, 0], BLACK, 0, 0.3, K.solid);
    if (S.fins && far < 2) for (let i = 0; i < S.fins; i++) { const z = z1 - 0.34 - i * 0.2, o = sillX(z) + 0.014, L = 0.16, blade = (dx: number) => [[[s * (o + dx), sy - 0.012, z], [s * (o + dx + 0.004), sy + 0.012, z]], [[s * (o + dx), sy - 0.012, z + L], [s * (o + dx + 0.02), sy + 0.075, z + L]]] as P3[][]; net(b, blade(0.003), [s, 0, 0], BLACK, 0, 0.3, K.solid); net(b, blade(-0.003), [-s, 0, 0], BLACK, 0, 0.4, K.solid, () => 0.7); }
  }
  // ---- front lip: a blade that follows the bumper and wraps round to the flares
  { const y = mid(W.nose.map((r) => r[2])) - 0.004, N = W.nose.filter((r) => r[0] <= 0.8), sm = N.map((r, i) => (i && i < N.length - 1 ? (N[i - 1][1] + r[1] + N[i + 1][1]) / 3 : r[1])), H: [number, number][] = N.map((r, i) => [r[0], sm[i] - S.lip * (1 - 0.35 * (r[0] / 0.8) ** 2)]), f = A[0][A[0].length - 1], fz = PV[1][2] - f[1] - 0.03, fx = skin(f, 0) + wide(PV[1][1], PV[1][2] - f[1]) - 0.01; H.push([fx - 0.012, Math.min(fz - 0.12, H[H.length - 1][1] + 0.12)], [fx + 0.006, fz]);
    const pts = far === 2 ? H.filter((_, i) => i % 4 === 0 || i >= H.length - 2) : far ? H.filter((_, i) => i % 2 === 0 || i >= H.length - 2) : H, full = [...pts.slice(1).reverse().map(([x, z]) => [-x, z]), ...pts], back = (x: number, z: number): [number, number] => [x * 0.86, Math.min(z + 0.2, fz + 0.02)], th = 0.013;
    net(b, full.map(([x, z]) => { const k = back(x, z); return [[k[0], y, k[1]], [x, y, z]] as P3[]; }), [0, 1, 0], BLACK, 0, 0.38, K.solid, (_, j) => (j ? 1 : 0.35)); net(b, full.map(([x, z]) => [[x, y, z], [x, y - th, z]] as P3[]), [0, 0, -1], BLACK, 0, 0.38, K.solid);
    if (far < 2) { net(b, full.map(([x, z]) => { const k = back(x, z); return [[x, y - th, z], [k[0], y - th, k[1]]] as P3[]; }), [0, -1, 0], BLACK, 0, 0.5, K.solid, () => 0.4); for (const s of [-1, 1]) { for (const u of [0.34]) b.tube([[s * u, y, sm[Math.round(u / 0.06)] - S.lip + 0.016], [s * u, y + 0.1, sm[Math.round(u / 0.06)] + 0.004]], 0.004, STEEL, 0.9, 0.3, far ? 4 : 6); } }
  }
  // ---- a second blade under it and plates at its ends
  if (S.lip2 && far < 2) { const y = mid(W.nose.map((r) => r[2])) - 0.036, N = W.nose.filter((r) => r[0] <= 0.8), H = N.map((r, i) => [r[0] * 1.02, (i && i < N.length - 1 ? (N[i - 1][1] + r[1] + N[i + 1][1]) / 3 : r[1]) - S.lip * 0.62 * (1 - 0.35 * (r[0] / 0.8) ** 2)]), full = [...H.slice(1).reverse().map(([x, z]) => [-x, z]), ...H];
    net(b, full.map(([x, z]) => [[x * 0.86, y, z + 0.18], [x, y, z]] as P3[]), [0, 1, 0], BLACK, 0, 0.3, K.solid, (_, j) => (j ? 0.9 : 0.35)); net(b, full.map(([x, z]) => [[x, y, z], [x, y - 0.009, z], [x * 0.86, y - 0.009, z + 0.18]] as P3[]), [0, -1, -0.4], BLACK, 0, 0.4, K.solid, (_, j) => [1, 0.8, 0.3][j]);
    const [x, z] = H[H.length - 1]; for (const s of [-1, 1]) for (const o of [-1, 1]) net(b, [[[s * x + o * 0.004, y - 0.009, z - 0.05], [s * x + o * 0.004, y + 0.075, z + 0.0]], [[s * x + o * 0.004, y - 0.009, z + 0.13], [s * x + o * 0.004, y + 0.09, z + 0.12]]], [o, 0, 0], BLACK, 0, 0.3, K.solid); }
  // ---- small wings on the corners of the nose, one over the other, rising to the rear
  if (S.canards && far < 2) { const f = A[0][A[0].length - 1], zb = PV[1][2] - f[1] - 0.09, x0 = skin(f, 0.03) + wide(sy + 0.2, zb), y0 = mid(W.nose.map((r) => r[2])) + 0.13;
    for (const s of [-1, 1]) for (let i = 0; i < S.canards; i++) { const y = y0 + i * 0.095, L = 0.27 - i * 0.05, o = 0.075, row = (dy: number) => [0, 0.35, 0.7, 1].map((t) => { const zz = zb - L * (1 - t), into = 0.16 * (1 - t) ** 1.6; return [[s * (x0 - 0.05 - into), y + 0.055 * t * t + dy, zz], [s * (x0 + 0.012 + o * Math.sin(Math.PI * Math.min(1, t * 0.62 + 0.12)) - into), y + 0.055 * t * t + dy, zz]] as P3[]; }); net(b, row(0.004), [0, 1, 0], BLACK, 0, 0.3, K.solid); net(b, row(-0.004), [0, -1, 0], BLACK, 0, 0.4, K.solid, () => 0.6); } }
  // ---- diffuser: it follows the bumper's curve and ends just inside it
  { const y = mid(W.tail.map((r) => r[2])), T = W.tail.filter((r) => r[0] < 0.72), zAt = (x: number) => { const u = Math.min(T.length - 1.001, Math.abs(x) / 0.06), i = Math.floor(u), q = (k: number) => mid(T.slice(Math.max(0, k - 1), k + 2).map((r) => r[1])); return q(i) + (q(i + 1) - q(i)) * (u - i) - 0.022 + 0.3 * (S.blades?.[1] ?? 0); }, w = 0.5, X = Array.from({ length: far ? 3 : 9 }, (_, i, n = far ? 2 : 8) => -w + (2 * w * i) / n), y1 = Math.min(y, sy + 0.12);
    net(b, X.map((x) => [[x * 0.9, y1 - 0.1, zAt(x) - 0.4], [x, y1 - 0.014, zAt(x)], [x, y1 + 0.004, zAt(x)]] as P3[]), [0, -0.4, 1], BLACK, 0, 0.45, K.solid, (_, j) => [0.3, 0.9, 1][j]); net(b, X.map((x) => [[x * 0.9, y1 - 0.098, zAt(x) - 0.4], [x, y1 - 0.012, zAt(x)]] as P3[]), [0, 1, 0], BLACK, 0, 0.6, K.solid, () => 0.4);
    const nb = far ? 2 : S.blades?.[0] ?? 5; if (far < 2) for (let i = 0; i < nb; i++) { const x = -0.42 + (0.84 * i) / (nb - 1), z = zAt(x) - 0.006; for (const s of [-1, 1]) net(b, [[[x + s * 0.004, y1 - 0.075, z - 0.3], [x + s * 0.004, y1 - 0.014, z]], [[x + s * 0.004, y1 - 0.088, z - 0.3], [x + s * 0.004, y1 - 0.052, z - 0.045]]], [s, 0, 0], BLACK, 0, 0.45, K.solid, () => 0.8); } }
  // ---- the tail
  if (S.tail !== 'none' && W.deck.filter((r) => (S.tail === 'roof' ? r[1] > 1.2 : r[1] < 1.2)).length > 5) { const roof = S.tail === 'roof', R = W.deck.filter((r) => (roof ? r[1] > 1.2 : r[1] < 1.2)), my = mid(R.map((r) => r[1])), mz = mid(R.map((r) => r[2])), D0 = R.filter((r) => Math.abs(r[1] - my) < 0.05 && Math.abs(r[2] - mz) < 0.16), X = roof ? [0, 0.12, 0.24, 0.36, 0.47] : [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.58], near = (x: number) => { const q = [...D0].sort((a, c) => Math.abs(a[0] - x) - Math.abs(c[0] - x)).slice(0, 2); return [(q[0][1] + (q[1] ?? q[0])[1]) / 2, (q[0][2] + (q[1] ?? q[0])[2]) / 2]; }, e0 = X.map((x) => [x, ...near(x)]), sm = e0.map((r, i) => (i && i < e0.length - 1 ? [r[0], (e0[i - 1][1] + r[1] + e0[i + 1][1]) / 3, (e0[i - 1][2] + r[2] + e0[i + 1][2]) / 3] : r)), E = [...sm.slice(1).reverse().map((r) => [-r[0], r[1], r[2]]), ...sm], use = far === 2 ? E.filter((_, i) => i % 3 === 0) : E, xm = X[X.length - 1];
    if (S.tail !== 'wing') {
      const up = S.tail === 'duck' ? 0.062 : roof ? 0.012 : 0.04, back = S.tail === 'duck' ? 0.035 : roof ? 0.13 : 0.03, run = roof ? 0.03 : 0.17;
      net(p, use.map(([x, y, z]) => { const k = 1 - 0.7 * ease((Math.abs(x) / xm - 0.72) / 0.28); return [[x, y - 0.006, z - run], [x, y + up * k * 0.36, z - run * 0.45], [x, y + up * k, z + back * k]] as P3[]; }), [0, 1, -0.3], WHITE, 0, 0.4, K.paint);
      net(b, use.map(([x, y, z]) => { const k = 1 - 0.7 * ease((Math.abs(x) / xm - 0.72) / 0.28); return [[x, y + up * k, z + back * k], [x, y + up * k - 0.012, z + back * k - 0.002], [x, y - 0.012, z - 0.012]] as P3[]; }), [0, -0.3, 1], BLACK, 0, 0.45, K.solid, (_, j) => [1, 0.9, 0.5][j]);
      for (const s of [-1, 1]) { const r = E[s < 0 ? 0 : E.length - 1], k = 0.3; b.quad([[r[0], r[1] - 0.006, r[2] - run], [r[0], r[1] + up * k, r[2] + back * k], [r[0], r[1] - 0.012, r[2] - 0.012]].concat([[r[0], r[1] - 0.012, r[2] - 0.05]]).map((v) => v) as P3[], BLACK, 0, 0.45, K.solid, 0.7); }
    }
    if (S.tail === 'wing') {   // two swan necks and a wing over the boot
      const [w, up, ch, aft] = S.wing ?? [0.74, 0.235, 0.25, 0.02], y = my + up, z = mz + aft, cam = [[0, 0], [0.12, 0.021], [0.35, 0.03], [0.7, 0.036], [1, 0.062]], low = [[0, 0], [0.12, -0.012], [0.35, -0.012], [0.7, 0.006], [1, 0.056]], seg = far ? 2 : S.bow ? 10 : 6, row = (L: number[][]) => Array.from({ length: seg + 1 }, (_, i) => { const x = -w + (2 * w * i) / seg; return L.map(([t, h]) => [x, y + h - (S.bow ?? 0) * (x / w) ** 2, z - ch * 0.62 + ch * t] as P3); });
      net(b, row(cam), [0, 1, 0], BLACK, 0, 0.28, K.solid); net(b, row(low), [0, -1, 0], BLACK, 0, 0.4, K.solid, () => 0.7);
      for (const s of [-1, 1]) { b.box(s * (w + 0.004), y - 0.012 - (S.bow ?? 0), z + 0.01, 0.008, 0.13, ch + 0.05, BLACK, 0, 0.35, 0.003); const x = s * 0.42; for (const o of [-1, 1]) net(b, [[[x + o * 0.006, my - 0.02, z - 0.17], [x + o * 0.006, my - 0.02, z - 0.05]], [[x + o * 0.006, y + 0.05, z - 0.13], [x + o * 0.006, y + 0.05, z - 0.02]], [[x + o * 0.006, y + 0.075, z - 0.03], [x + o * 0.006, y + 0.032, z + 0.02]]], [o, 0, 0], BLACK, 0, 0.35, K.solid); if (far < 2) net(b, [[[x - 0.006, my - 0.02, z - 0.05], [x + 0.006, my - 0.02, z - 0.05]], [[x - 0.006, y + 0.05, z - 0.02], [x + 0.006, y + 0.05, z - 0.02]]], [0, 0, 1], BLACK, 0, 0.35, K.solid); }
    }
  }
  // ---- wheels: flush with the lips
  let o = 0; for (let i = 0; i < wheel.pos.length; i += 3) o = Math.max(o, (-wheel.pos[i] / 32767) * wheelQ);
  return { paint: p.mesh(), solid: b.mesh(), track: [lips[0] - 0.004 - o * S.tyre, lips[1] - 0.004 - o * S.tyre], tyre: S.tyre, field };
}
/** A wheel made wider about its middle. */
export function widen(w: Mesh, k: number): Mesh { const pos = w.pos.slice(); for (let i = 0; i < pos.length; i += 3) pos[i] = Math.max(-32767, Math.min(32767, Math.round(pos[i] * k))); return { ...w, pos }; }
