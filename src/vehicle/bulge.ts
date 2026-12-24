// The wide bodies' panels: the car's own metal pushed out round the wheels and along the sills, by a smooth field. Nothing is stuck on, so
// wings, doors and bumpers flow into each other, no edge can stand over the bonnet, and every panel gap stays where it was.
import { Mesh } from './carData';

export const ease = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };
/** An arch: axle height and z, radius of the lip, how far it comes out, how far it reaches upwards, towards the doors, towards the bumper. */
export interface Haunch { y: number; z: number; r: number; w: number; up: number; door: number; end: number; /** where the doors are: +1 behind it, -1 before it */ side: 1 | -1 }
export interface Field { arches: [Haunch, Haunch]; sill: number; skirt: number; skirtUp: number; /** fades out up to the belt line */ belt: number; /** |x| from which the metal moves, and from which it moves in full */ x0: number; x1: number; /** 1 = an even swell, more = held out longer and then falling quicker (a shoulder) */ hold: number }
/** How far the side of the car moves out at height y, z (m). */
export function outAt(f: Field, y: number, z: number): number {
  const top = Math.max(f.arches[0].w, f.arches[1].w), high = 1 - ease((y - f.belt + 0.26) / 0.3); if (high <= 0) return 0; let keep = 1;
  for (const a of f.arches) { const dy = y - a.y, dz = z - a.z, R = Math.hypot(dy, dz) || 1e-6, d = R - a.r; if (d <= 0) { keep *= 1 - a.w / top; continue; } const u = Math.max(0, dy / R) ** 2, L = a.up * u + (dz * a.side > 0 ? a.door : a.end) * (1 - u); keep *= 1 - (a.w / top) * (1 - ease(Math.min(1, d / L) ** f.hold)); }
  const z0 = f.arches[0].z + f.arches[0].r, z1 = f.arches[1].z - f.arches[1].r, s = f.skirt * (1 - ease((y - f.sill - 0.05) / f.skirtUp)) * ease((z - z0 + 0.12) / 0.12) * ease((z1 + 0.12 - z) / 0.12); keep *= 1 - Math.min(1, s / top);
  return top * (1 - keep) * high;
}
const EDGE = 0.055;
/** The mesh with its panels out; long edges are split where it bends (by their ends alone, so neighbours agree and nothing opens). */
export function bulge(m: Mesh, q: number, f: Field): Mesh {
  const u = q / 32767, pos = Array.from(m.pos), nrm = Array.from(m.nrm), uv = Array.from(m.uv), col = Array.from(m.col), par = Array.from(m.par); let idx: number[] = Array.from(m.idx);
  const gx = (x: number) => ease((Math.abs(x) - f.x0) / (f.x1 - f.x0)), F = (x: number, y: number, z: number) => outAt(f, y, z) * gx(x);
  const hot = (i: number) => F(pos[3 * i] * u, pos[3 * i + 1] * u, pos[3 * i + 2] * u);
  for (let pass = 0; pass < 5; pass++) {
    const mids = new Map<number, number>(), H = new Map<number, number>(), h = (i: number) => { let v = H.get(i); if (v === undefined) H.set(i, (v = hot(i))); return v; }, next: number[] = []; let cut = 0;
    const half = (a: number, b: number): number => {
      const k = a < b ? a * 4194304 + b : b * 4194304 + a, old = mids.get(k); if (old !== undefined) return old; let r = -1; const dx = (pos[3 * a] - pos[3 * b]) * u, dy = (pos[3 * a + 1] - pos[3 * b + 1]) * u, dz = (pos[3 * a + 2] - pos[3 * b + 2]) * u;
      if (dx * dx + dy * dy + dz * dz > EDGE * EDGE) { const mx = ((pos[3 * a] + pos[3 * b]) / 2) * u, my = ((pos[3 * a + 1] + pos[3 * b + 1]) / 2) * u, mz = ((pos[3 * a + 2] + pos[3 * b + 2]) / 2) * u, hm = F(mx, my, mz), ha = h(a), hb = h(b); if (Math.abs(ha - hm) + Math.abs(hb - hm) > 0.0035) { r = pos.length / 3; for (let j = 0; j < 3; j++) { pos.push(Math.round((pos[3 * a + j] + pos[3 * b + j]) / 2)); nrm.push((nrm[3 * a + j] + nrm[3 * b + j]) / 2); } for (let j = 0; j < 2; j++) uv.push(Math.round((uv[2 * a + j] + uv[2 * b + j]) / 2)); for (let j = 0; j < 4; j++) { col.push((col[4 * a + j] + col[4 * b + j]) >> 1); par.push(j < 2 && par[4 * a + 2] === par[4 * b + 2] ? (par[4 * a + j] + par[4 * b + j]) >> 1 : par[4 * a + j]); } cut++; } }
      mids.set(k, r); return r;
    };
    for (let t = 0; t < idx.length; t += 3) {
      const a = idx[t], b = idx[t + 1], c = idx[t + 2]; if (Math.max(Math.abs(pos[3 * a]), Math.abs(pos[3 * b]), Math.abs(pos[3 * c])) * u < f.x0) { next.push(a, b, c); continue; }
      const p = half(a, b), r = half(b, c), s = half(c, a), n = +(p >= 0) + +(r >= 0) + +(s >= 0);
      if (!n) next.push(a, b, c); else if (n === 3) next.push(a, p, s, p, b, r, s, r, c, p, r, s); else if (n === 1) { if (p >= 0) next.push(a, p, c, p, b, c); else if (r >= 0) next.push(a, b, r, a, r, c); else next.push(a, b, s, s, b, c); }
      else if (p < 0) next.push(a, b, r, a, r, s, s, r, c); else if (r < 0) next.push(a, p, s, p, b, c, p, c, s); else next.push(p, b, r, a, p, r, a, r, c);
    }
    idx = next; if (!cut) break;
  }
  const n = pos.length / 3, P = new Int16Array(pos.length), N = new Int16Array(pos.length), e = 0.004;
  for (let i = 0; i < n; i++) {
    const x = pos[3 * i] * u, y = pos[3 * i + 1] * u, z = pos[3 * i + 2] * u, s = x < 0 ? -1 : 1, d = F(x, y, z); let a = nrm[3 * i], b = nrm[3 * i + 1], c = nrm[3 * i + 2]; const len = Math.hypot(a, b, c) || 1;
    if (Math.abs(x) > f.x0) { const k = 1 + (s * (F(x + e, y, z) - F(x - e, y, z))) / (2 * e); a /= k; b -= ((s * (F(x, y + e, z) - F(x, y - e, z))) / (2 * e)) * a; c -= ((s * (F(x, y, z + e) - F(x, y, z - e))) / (2 * e)) * a; const l = len / (Math.hypot(a, b, c) || 1); a *= l; b *= l; c *= l; }
    P[3 * i] = Math.max(-32767, Math.min(32767, Math.round((x + s * d) / u))); P[3 * i + 1] = pos[3 * i + 1]; P[3 * i + 2] = pos[3 * i + 2]; N[3 * i] = Math.round(a); N[3 * i + 1] = Math.round(b); N[3 * i + 2] = Math.round(c);
  }
  return { pos: P, nrm: N, uv: Uint16Array.from(uv), col: Uint8Array.from(col), par: Uint8Array.from(par), idx: Uint32Array.from(idx) };
}
