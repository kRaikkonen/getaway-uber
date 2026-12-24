// Unpacking of the baked cars (tools/vehicle/build.mjs). Nothing of three.js in here: it runs in a worker (carWorker.ts).
export interface Part { v: number; i: number }
export interface Pack { q: number; bytes: number; meshes: Record<string, Part> }
export interface Mesh { pos: Int16Array; nrm: Int16Array; uv: Uint16Array; col: Uint8Array; par: Uint8Array; idx: Uint32Array }
/** What the materials switch on (par.z). */
export const K = { solid: 0, paint: 1, lampF: 2, lampR: 3, tyre: 4, window: 5, lens: 6, redlens: 7, interior: 8, disc: 9, chrome: 10, rim: 11, bar: 12, plate: 13 } as const;

export function decode(buf: ArrayBuffer, pack: Pack): Record<string, Mesh> {
  const b = new Uint8Array(buf); let o = 0; const out: Record<string, Mesh> = {};
  const i16 = (n: number, s: number) => { const a = new Int16Array(n * s), hi = o, lo = o + n * s; for (let c = 0; c < s; c++) { let q = 0; for (let i = 0; i < n; i++) { const z = (b[hi + c * n + i] << 8) | b[lo + c * n + i]; q = ((q + ((z >> 1) ^ -(z & 1))) << 16) >> 16; a[i * s + c] = q; } } o += 2 * n * s; return a; };
  const u8 = (n: number, s: number) => { const a = new Uint8Array(n * s); for (let c = 0; c < s; c++) { let q = 0; for (let i = 0; i < n; i++) { q = (q + b[o + c * n + i]) & 255; a[i * s + c] = q; } } o += n * s; return a; };
  for (const k in pack.meshes) {
    const { v, i } = pack.meshes[k], pos = i16(v, 3), nrm = i16(v, 3), uv = new Uint16Array(i16(v, 2).buffer), col = u8(v, 4), par = u8(v, 4), idx = new Uint32Array(i); let next = 0;
    for (let t = 0; t < i; t++) { const d = b[o + t] | (b[o + i + t] << 8) | (b[o + 2 * i + t] << 16); idx[t] = next - d; if (!d) next++; } o += 3 * i; out[k] = { pos, nrm, uv, col, par, idx };
  }
  return out;
}
/** Tyres whose picture did not get into the atlas carry its smeared, brightened colours: plain rubber instead. */
export function rubber(x: Record<string, Mesh>, [w, h]: number[]) { for (const m of Object.values(x)) for (let i = 0, j = 0; i < m.par.length; i += 4, j += 2) if (m.par[i + 2] === K.tyre && (m.uv[j] * w) / 65535 < 20 && (m.uv[j + 1] * h) / 65535 < 20) for (let k = 0; k < 3; k++) m.col[i + k] = Math.min(m.col[i + k], 31); return x; }
/** The packed file as it came to its meshes. atlas: a car's (its tyres are looked at); none: a wheel. */
export async function unpackMeshes(file: ArrayBuffer, pack: Pack, atlas: number[] | null): Promise<Record<string, Mesh>> {
  const raw = await new Response(new Blob([file]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); const need = Object.values(pack.meshes).reduce((s, p) => s + 24 * p.v + 3 * p.i, 0); if (raw.byteLength < need) throw new RangeError(`${raw.byteLength} of ${need} bytes`);
  const m = decode(raw, pack); return atlas ? rubber(m, atlas) : m;
}
