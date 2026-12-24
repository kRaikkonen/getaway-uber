// The packed vertices of public/cabins/<car>/mesh.binz (made by tools/vehicle/cabin_slim.mjs): every number a 16 bit step within its mesh's own
// range, stored as the difference to the corner before, all low bytes first, then all high bytes; gzip makes little of the rest. Unpacked they are
// the float arrays the whole model has: a corner is off by less than 0.05 mm, a normal by less than 0.01 degrees.
export interface PackedMesh { vc: number; subs: [number, number][]; /** lowest value and step of x y z */ p: number[]; /** u v, u1 v1; 1: as floats */ uv?: number[] | 1; uv1?: number[] | 1; n: number; t: number; col: number }
export interface Unpacked { pos: Float32Array; nrm: Float32Array | null; tan: Float32Array | null; uv: Float32Array | null; uv1: Float32Array | null; col: Float32Array | null; subs: Int32Array[] }

export function unpack(buf: ArrayBuffer, meshes: PackedMesh[]): (Unpacked | null)[] {
  const b = new Uint8Array(buf); let o = 0;
  const column = (n: number): Uint16Array => { const a = new Uint16Array(n); for (let i = 0, v = 0; i < n; i++) { v = (v + (b[o + i] | (b[o + n + i] << 8))) & 65535; a[i] = v; } o += n * 2; return a; };
  const total = (f: (m: PackedMesh) => unknown) => meshes.reduce((s, m) => s + (f(m) ? m.vc : 0), 0), has = { n: total((m) => m.n), t: total((m) => m.t), uv: total((m) => Array.isArray(m.uv)), uvf: total((m) => m.uv === 1), uv1: total((m) => Array.isArray(m.uv1)), uv1f: total((m) => m.uv1 === 1), col: total((m) => m.col) }, all = total(() => 1);
  const P = [0, 1, 2].map(() => column(all)), N = [0, 1].map(() => column(has.n)), T = [0, 1].map(() => column(has.t)), W = b.subarray(o, (o += has.t)), A = [0, 1].map(() => column(has.uv)), AF = [0, 1, 2, 3].map(() => column(has.uvf)), B = [0, 1].map(() => column(has.uv1)), BF = [0, 1, 2, 3].map(() => column(has.uv1f)), C = [0, 1, 2, 3].map(() => column(has.col));
  const ni = meshes.reduce((s, m) => s + m.subs.reduce((q, e) => q + e[1], 0), 0), I = new Int32Array(ni); for (let i = 0, v = 0; i < ni; i++) { const q = b[o + i] | (b[o + ni + i] << 8) | (b[o + ni * 2 + i] << 16); v += (q >>> 1) ^ -(q & 1); I[i] = v; }
  const at = { p: 0, n: 0, t: 0, uv: 0, uvf: 0, uv1: 0, uv1f: 0, col: 0, i: 0 }, ball = (c: Uint16Array[], k: number, out: Float32Array, w: number, i: number) => {     // a direction laid out on a square (octahedron)
    let x = (c[0][k] - 32767) / 32767, y = (c[1][k] - 32767) / 32767; const z = 1 - Math.abs(x) - Math.abs(y); if (z < 0) { const s = x; x = (1 - Math.abs(y)) * (x < 0 ? -1 : 1); y = (1 - Math.abs(s)) * (y < 0 ? -1 : 1); } const l = Math.hypot(x, y, z) || 1; out[i * w] = x / l; out[i * w + 1] = y / l; out[i * w + 2] = z / l;
  };
  const flat = (c: Uint16Array[], from: number, n: number, r: number[]): Float32Array => { const w = c.length, a = new Float32Array(n * w); for (let i = 0; i < n; i++) for (let e = 0; e < w; e++) a[i * w + e] = r[e] + c[e][from + i] * r[w + e]; return a; };
  const floats = (c: Uint16Array[], from: number, n: number): Float32Array => { const h = new Uint16Array(n * 4); for (let i = 0; i < n; i++) for (let e = 0; e < 4; e++) h[i * 4 + e] = c[e][from + i]; return new Float32Array(h.buffer); };
  return meshes.map((m) => {
    const n = m.vc; if (!n) return null; const pos = flat(P, at.p, n, m.p); at.p += n; let nrm: Float32Array | null = null, tan: Float32Array | null = null, uv: Float32Array | null = null, uv1: Float32Array | null = null, col: Float32Array | null = null;
    if (m.n) { nrm = new Float32Array(n * 3); for (let i = 0; i < n; i++) ball(N, at.n + i, nrm, 3, i); at.n += n; }
    if (m.t) { tan = new Float32Array(n * 4); for (let i = 0; i < n; i++) { ball(T, at.t + i, tan, 4, i); tan[i * 4 + 3] = W[at.t + i] ? 1 : -1; } at.t += n; }
    if (m.uv === 1) { uv = floats(AF, at.uvf, n); at.uvf += n; } else if (m.uv) { uv = flat(A, at.uv, n, m.uv); at.uv += n; }
    if (m.uv1 === 1) { uv1 = floats(BF, at.uv1f, n); at.uv1f += n; } else if (m.uv1) { uv1 = flat(B, at.uv1, n, m.uv1); at.uv1 += n; } if (m.col) { col = flat(C, at.col, n, [0, 0, 0, 0, 1 / 65535, 1 / 65535, 1 / 65535, 1 / 65535]); at.col += n; }
    const subs = m.subs.map(([, c]) => { const a = I.subarray(at.i, at.i + c); at.i += c; return a; }); return { pos, nrm, tan, uv, uv1, col, subs };
  });
}
