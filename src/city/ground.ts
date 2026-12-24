// The streets, yards and lots: geometry from tools/city/mesh.py, one mesh, one material. In a street it knows for every point how far
// it lies from the middle and from the next painted line (a table, one row a street); elsewhere the ground has the aerial photo's colour,
// and is lawn, soil, paving or asphalt where the map or the photo says so. Crossings, stop lines, arrows, bays are polygons on top.
import { refine } from './below';
import * as THREE from 'three/webgpu';
import { specularF90,
  Fn, If, abs, attribute, cameraPosition, clamp, dFdx, dFdy, dot, float, floor, fract, int, ivec2, length, max, min, mix, normalize, positionWorld, select, smoothstep, step, texture, textureLoad, transformNormalToView, varying, vec2, vec3,
} from 'three/tsl';
import { by } from '../core/quality';
import { U, reflective } from '../render/kit';
import { SNOW, SNOW_ROUGH } from '../render/snow';
import type { CityData } from './cityQuery';
import { Chunks, Chunk } from './chunks';
import { packPoints, packRoad, points, road } from './pack';
import { L, Tiles } from './textures';
import { band, dash, flat, hash2, hash22, joint, line, noise2, px1, sat } from './tsl';

const f: any = float, v2: any = vec2, v3: any = vec3, tx: any = texture, sel: any = select, wetness: any = U.wet;
/** Paint (K.paint), by its second number: 0 white 1 yellow 2 plates for the blind 3 manhole 4 valve 5 grate 6 inlet 8 patch 9 brick 10 blue 11 red */
export const K = { road: 0, cross: 1, walk: 2, kerb: 3, grass: 4, lot: 5, plaza: 6, gravel: 7, poi: 8, drive: 9, track: 10, turf: 11, paint: 12, seam: 13, pan: 14 };
/** rib: ribbons and the points on them, things of one profile of which only the line is sent (kerbs, the curbs of the tracks, joints between materials) */
export interface GroundJson { n: number; tri: number; cell: number; chunks: number[][]; roads: [number, number]; rib?: [number, number]; enc?: number; /** lids, inlets and patches are in the mesh */ iron?: number }

/** Rows across a ribbon: metres to its left, height, own coordinate u. near: drawn close by only; up: the last row lies flat. h: the ribbon's height there. */
interface Row { o: number; y: (h: number) => number; u: number }
interface Part { near: boolean; mat: number; rows: Row[]; up?: boolean }
const row = (o: number, k: number, y = 0, u = o): Row => ({ o, y: (h) => h * k + y, u });
/** The street's edge: a concrete pan, the upright face with a rounded nose, its top. u runs from the nose: below nought is the face. */
const KERB: Part[] = [
  { near: true, mat: K.pan, rows: [row(-0.5, 0, 0.003, 0.5), row(0, 0, 0.003, 0)] },
  { near: true, mat: K.kerb, up: true, rows: by(true, false) ? [row(0, 0, -0.012, -0.15), row(0.012, 0.86, 0, -0.022), row(0.042, 1, 0, 0)] : [row(0, 0, -0.012, -0.15), row(0.010, 0.78, 0, -0.035), row(0.020, 0.94, 0, -0.012), row(0.042, 1, 0, 0)] },
  { near: false, mat: K.kerb, rows: [row(0.042, 1, 0, 0.001), row(0.168, 1, -0.002, 0.126)] },
];
const RIDGE: Part[] = [
  { near: true, mat: K.kerb, up: true, rows: [row(0, 0, -0.012, -0.13), row(0.012, 0.78, 0, -0.032), row(0.024, 0.95, 0, -0.01), row(0.045, 1, 0, 0)] },
  { near: false, mat: K.kerb, rows: [row(0.045, 1, 0, 0.001), row(0.255, 1, 0, 0.21)] },
  { near: true, mat: K.kerb, rows: [row(0.255, 1, 0, 0), row(0.276, 0.95, 0, -0.01), row(0.288, 0.78, 0, -0.032), row(0.30, 0, -0.012, -0.13)] },
];
const seam = (...r: [number, number][]): Part[] => [{ near: true, mat: K.seam, rows: r.map(([o, y]) => row(o, 1, y)) }];
/** Joints further than this from a kerb are not made: from the street nobody sees them. */
const JOINTS = by(4.5, 12);
/** turf or soil over a slab; over tar without a kerb; a slab beside tar; lawn beside a bed */
const SEAMS = by<boolean>(true, false) ? [seam([0, 0.001], [0.06, 0.031], [0.42, 0.003]), seam([-0.5, 0.002], [0.06, 0.017], [0.45, 0.003]), seam([-0.28, 0.002], [0.012, 0.012], [0.25, 0.002]), seam([0, 0.001], [0.05, 0.018], [0.35, 0.003])] : [seam([-0.05, 0.002], [0, 0.001], [0.03, 0.026], [0.10, 0.031], [0.42, 0.003]), seam([-0.5, 0.002], [0, 0.004], [0.08, 0.017], [0.45, 0.003]), seam([-0.28, 0.002], [0, 0.002], [0.012, 0.011], [0.05, 0.013], [0.25, 0.002]), seam([-0.22, 0.002], [0, 0.001], [0.05, 0.018], [0.35, 0.003])];
const profile = (kind: number, a: number, b: number): Part[] => (kind === 0 ? KERB : kind === 1 ? RIDGE : a === 1 || a === 6 ? SEAMS[2] : b === 2 ? SEAMS[1] : b === 4 ? SEAMS[3] : SEAMS[0]);

export function groundMesh(g: GroundJson, bin: ArrayBuffer, city: CityData, T: Tiles, yard: THREE.Texture) {
  const n = g.n; let m = g.tri * 3, o = 0, cells = g.chunks as [number, number, number, number][];
  const i32 = (k: number) => { const a = new Int32Array(bin, o, k); o += k * 4; return a; }, i16 = (k: number) => { const a = new Int16Array(bin, o, k); o += k * 2; return a; };
  // enc 2: numbers sent as byte planes (all first bytes, all second bytes...), small ones of either sign as small ones; an index as how far it lies below the next new vertex
  const planes = (k: number, w: number, out: Int32Array | Int16Array): any => { const b = new Uint8Array(bin, o, k * w); o += k * w; for (let i = 0; i < k; i++) { let q = 0; for (let j = 0; j < w; j++) q |= b[j * k + i] << (8 * j); out[i] = (q >>> 1) ^ -(q & 1); } return out; };
  const sum = (a: Int16Array) => { for (let i = 1; i < a.length; i++) a[i] += a[i - 1]; return a; }, top = (a: Int32Array) => { let h = -1, p = 0; for (let i = 0; i < a.length; i++) { const q = h + 1 - a[i]; if (q > h) h = q; a[i] = q - p; p = q; } return a; };
  const E = g.enc === 2, dx: Int32Array = E ? planes(n, 4, new Int32Array(n)) : i32(n), dz: Int32Array = E ? planes(n, 4, new Int32Array(n)) : i32(n), di: Int32Array = E ? top(planes(m, 4, new Int32Array(m))) : i32(m), lines = new Float32Array(bin.slice(o, (o += g.roads[0] * g.roads[1] * 16)));
  let u: Int16Array = E ? sum(planes(n, 2, new Int16Array(n))) : i16(n); const v: Int16Array = E ? sum(planes(n, 2, new Int16Array(n))) : i16(n), dy: Int16Array = E ? planes(n, 2, new Int16Array(n)) : i16(n); let mat = new Uint8Array(bin, o, n * 4); o += n * 4;
  let pos = new Float32Array(n * 3), uv = new Float32Array(n * 2), nor = new Int8Array(n * 4), index = new Uint32Array(m); const slope = { dx: 0, dz: 0 };
  for (let i = 0, x = 0, z = 0; i < n; i++) {
    x += dx[i]; z += dz[i]; const X = x * 0.01, Z = z * 0.01, e = 1.2;
    pos[i * 3] = X; pos[i * 3 + 1] = city.base(X, Z) + dy[i] * 0.001 - (mat[i * 4] === K.lot && !mat[i * 4 + 1] && mat[i * 4 + 3] === 1 ? 0.8 : 0);   /* the coarse floor for afar: joined draw calls take it along close by too, where it must not come through the tar */ pos[i * 3 + 2] = Z; uv[i * 2] = u[i] * 0.01; uv[i * 2 + 1] = v[i] * 0.1;
    city.slope(X, Z, slope); const gx = slope.dx, gz = slope.dz, l = 127 / Math.sqrt(1 + gx * gx + gz * gz);
    nor[i * 4] = -gx * l; nor[i * 4 + 1] = l; nor[i * 4 + 2] = -gz * l;
  }
  for (let i = 0, a = 0; i < m; i++) { a += di[i]; index[i] = a; if (mat[a * 4] === K.lot || mat[a * 4] === K.paint) uv[a * 2 + 1] = v[a] * 0.01; }
  if (city.finer) { const r = refine(city, { pos, uv, nor, mat, u, index, chunks: cells }, by(8, 5), (i) => mat[i * 4] === K.lot && !mat[i * 4 + 1] && mat[i * 4 + 3] === 1); ({ pos, uv, nor, mat, u, index } = r as any); cells = r.chunks; m = index.length; }
  // the upright kerb faces go behind everything else: far away they are left out
  const parts = g.chunks.map(() => [0, 0, 0, 0, 0, 0]); let coarse = false; { const src = index.slice(), face = new Uint8Array(m / 3); let o = 0;
    for (let i = 0; i < m; i += 3) { const q = mat[src[i] * 4]; if (q === K.kerb && (u[src[i]] < 0 || u[src[i + 1]] < 0 || u[src[i + 2]] < 0) || q === K.paint && (E || by<boolean>(true, false))) face[i / 3] = 1; else if (E && q === K.lot) { if (mat[src[i] * 4 + 1] || mat[src[i] * 4 + 3] !== 1) face[i / 3] = 1; else { face[i / 3] = 2; coarse = true; } } }   // on the phone the paint goes too: far off it is thinner than a pixel
    for (let w = 0; w < 3; w++) cells.forEach(([, , start, count], c) => { parts[c][w * 2] = o; for (let i = start; i < start + count; i += 3) if (face[i / 3] === w) { index[o++] = src[i]; index[o++] = src[i + 1]; index[o++] = src[i + 2]; } parts[c][w * 2 + 1] = o - parts[c][w * 2]; }); }
  // the upright faces of the kerbs look at the street
  for (let i = 0; i < m; i += 3) {
    const a = index[i] * 3, b = index[i + 1] * 3, c = index[i + 2] * 3; if (mat[index[i] * 4] !== K.kerb) continue;
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], wx = pos[c] - pos[a], wy = pos[c + 1] - pos[a + 1], wz = pos[c + 2] - pos[a + 2];
    let x = uy * wz - uz * wy, y = uz * wx - ux * wz, z = ux * wy - uy * wx; const l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l; if (Math.abs(y) > 0.9) continue;
    if (y < 0) { x = -x; y = -y; z = -z; }
    for (let k = 0; k < 3; k++) { const q = index[i + k] * 4; nor[q] = x * 127; nor[q + 1] = y * 127; nor[q + 2] = z * 127; }
  }
  const F = city.json.fields, at = (o + 3) & ~3, all = g.rib ? ribbons(g, bin, at, city, { pos, uv, nor, mat, index }, parts, false) : { pos, uv, nor, mat: new Uint8Array(mat), index };
  const shape = (s: Soup) => {   // (over the soup's own arrays: to be called when nothing needs them any more)
     const geo = new THREE.BufferGeometry(); geo.setAttribute('position', packPoints(s.pos)); geo.setAttribute('guv', packRoad(s.uv, s.nor)); geo.setAttribute('normal', new THREE.BufferAttribute(s.nor, 4, true)); geo.setAttribute('gmat', new THREE.BufferAttribute(s.mat, 4, true)); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5); return geo;
  };
  const chunks: Chunk[] = g.chunks.map(([cx, cz], c) => {
    const [start, count, ns, nc, cs, cc] = parts[c];
    const x0 = F.x0 + cx * g.cell, z0 = F.z0 + cz * g.cell; let y0 = 1e9, y1 = -1e9; for (const [s, n] of [[start, count], [ns, nc], [cs, cc]]) for (let i = s; i < s + n; i += 7) { const y = all.pos[all.index[i] * 3 + 1]; if (y < y0) y0 = y; if (y > y1) y1 = y; }   // all three parts: in the middle of a block there is no street, only yards
    return { x0: x0 - 6, z0: z0 - 6, x1: x0 + g.cell + 6, z1: z0 + g.cell + 6, y0: y0 - 1, y1: y1 + 1, start, count, near: { start: ns, count: nc }, ...(coarse ? { coarse: { start: cs, count: cc } } : {}) };
  });
  const geo = shape(all), set = new Chunks(geo, all.index, chunks, by(coarse ? 1500 : 1200, 1e5), coarse ? by(230, 450) : by(130, 300), 0, by<[number, number]>([6, 3], [7, 4]));
  const params = new THREE.DataTexture(lines, g.roads[0], g.roads[1], THREE.RGBAFormat, THREE.FloatType); params.minFilter = params.magFilter = THREE.NearestFilter; params.needsUpdate = true;
  const material = groundMaterial(T, params, g.roads[0], yard, F, !!g.iron); material.userData.ownSnow = true; const sets = [set], meshes = [set.mesh(material, 'ground')];
  if (g.rib) {                                                                   // the joints between materials are fine work, for close by only
    const q = g.chunks.map(() => [0, 0, 0, 0, 0, 0]), s = ribbons(g, bin, at, city, { pos: new Float32Array(0), uv: new Float32Array(0), nor: new Int8Array(0), mat: new Uint8Array(0), index: new Uint32Array(0) }, q, true), jg = shape(s);
    const js = new Chunks(jg, s.index, chunks.map((c, i) => ({ x0: c.x0, y0: c.y0, z0: c.z0, x1: c.x1, y1: c.y1, z1: c.z1, start: q[i][2], count: q[i][3] })), by(70, 150), 0, 0, by<[number, number]>([2, 0], [4, 0])); sets.push(js); meshes.push(js.mesh(material, 'joints'));
  }
  return { meshes, sets, material, shape };
}

interface Soup { pos: Float32Array; uv: Float32Array; nor: Int8Array; mat: Uint8Array; index: Uint32Array }
/** Draws the ribbons out along their lines and puts their triangles with those of the chunk they lie in (parts: start and count of the main and of the near part of every chunk, updated). */
function ribbons(g: GroundJson, bin: ArrayBuffer, o: number, city: CityData, S: Soup, parts: number[][], joints: boolean): Soup {
  const [nr, np] = g.rib!, at = new Int32Array(bin, o, nr * 2); o += nr * 8; const xy = (): Int16Array => { const a = new Int16Array(np), b = new Uint8Array(bin, o, np * 2); if (g.enc === 2) for (let i = 0; i < np; i++) { const q = b[i] | (b[np + i] << 8); a[i] = (q >>> 1) ^ -(q & 1); } else a.set(new Int16Array(bin, o, np)); o += np * 2; return a; }, dx = xy(), dz = xy(); const count = new Uint16Array(bin, o, nr); o += nr * 2;
  const info = new Uint8Array(bin, o, nr * 4); o += nr * 4; const share = new Uint8Array(bin, o, np), F = city.json.fields, nc = parts.length, cellOf = new Map(g.chunks.map(([cx, cz], c) => [cz * 1000 + cx, c]));
  const wanted = new Uint8Array(nr); for (let r = 0, k = 0; r < nr; k += count[r++]) { if ((info[r * 4] === 2) !== joints) continue; if (joints && g.enc === 2 && by<boolean>(true, false)) { const a = info[r * 4 + 1], b = info[r * 4 + 2]; if (a === 1 || a === 6 || b === 2 || b === 4) continue; } if (!joints) { wanted[r] = 1; continue; } let x = at[r * 2], z = at[r * 2 + 1]; for (let i = 0; i < count[r]; i++) { x += dx[k + i]; z += dz[k + i]; if (city.kerbDist(x * 0.01, z * 0.01) > -JOINTS) { wanted[r] = 1; break; } } }
  let nv = 0, nt = 0; for (let r = 0; r < nr; r++) if (wanted[r]) for (const p of profile(info[r * 4], info[r * 4 + 1], info[r * 4 + 2])) { nv += p.rows.length * count[r]; nt += (p.rows.length - 1) * (count[r] - 1) * 2; }
  const n0 = S.pos.length / 3, N = n0 + nv, pos = new Float32Array(N * 3), uv = new Float32Array(N * 2), nor = new Int8Array(N * 4), mat = new Uint8Array(N * 4); pos.set(S.pos); uv.set(S.uv); nor.set(S.nor); mat.set(S.mat);
  const tri = new Uint32Array(nt * 3), where = new Int32Array(nt), size = new Int32Array(nc * 3); let q = n0, t = 0, k0 = 0; const X = new Float32Array(4096), Z = new Float32Array(4096), A = new Float32Array(4096), B = new Float32Array(4096), V = new Float32Array(4096), C = new Int32Array(4096);
  for (let r = 0; r < nr; r++) {
    if (!wanted[r]) { k0 += count[r]; continue; }
    const n = count[r], kind = info[r * 4], a = info[r * 4 + 1], b = info[r * 4 + 2], h0 = info[r * 4 + 3] * 0.005; let x = at[r * 2], z = at[r * 2 + 1], v = 0;
    for (let i = 0; i < n; i++) { x += dx[k0 + i]; z += dz[k0 + i]; X[i] = x * 0.01; Z[i] = z * 0.01; if (i) v += Math.hypot(X[i] - X[i - 1], Z[i] - Z[i - 1]); V[i] = v; }
    const closed = Math.abs(X[0] - X[n - 1]) + Math.abs(Z[0] - Z[n - 1]) < 0.02;
    for (let i = 0; i < n; i++) {                                                // across: to the left of the line, on the bisector
      const i0 = i ? i - 1 : closed ? n - 2 : 0, i1 = i ? i : 1, j0 = i < n - 1 ? i : closed ? 0 : n - 2, j1 = i < n - 1 ? i + 1 : closed ? 1 : n - 1; let ax = X[i1] - X[i0], az = Z[i1] - Z[i0], bx = X[j1] - X[j0], bz = Z[j1] - Z[j0]; if (!i && !closed) { ax = bx; az = bz; }
      const la = Math.hypot(ax, az) || 1, lb = Math.hypot(bx, bz) || 1; ax /= la; az /= la; bx /= lb; bz /= lb; let nx = -(az + bz), nz = ax + bx; const s = Math.max(0.45, (nx * -bz + nz * bx)); A[i] = nx / s; B[i] = nz / s;
      if (i < n - 1) { const cx = Math.floor(((X[i] + X[i + 1]) / 2 - F.x0) / g.cell), cz = Math.floor(((Z[i] + Z[i + 1]) / 2 - F.z0) / g.cell); C[i] = cellOf.get(cz * 1000 + cx) ?? 0; }
    }
    for (const p of profile(kind, a, b)) {
      const R = p.rows, m = R.length, m1 = kind === 2 ? a * 16 + b : p.mat === K.kerb && kind === 1 ? 2 + a : a;
      for (let i = 0; i < n; i++) {
        const f = kind === 2 ? 1 : share[k0 + i] / 255, h = h0 * f, e = 1.2, gx = (city.base(X[i] + e, Z[i]) - city.base(X[i] - e, Z[i])) / (2 * e), gz = (city.base(X[i], Z[i] + e) - city.base(X[i], Z[i] - e)) / (2 * e), w = 1 / Math.max(1, Math.hypot(A[i], B[i]));
        for (let j = 0; j < m; j++) {
          const d = R[j].o, px = X[i] + A[i] * d, pz = Z[i] + B[i] * d; pos[q * 3] = px; pos[q * 3 + 1] = city.base(px, pz) + R[j].y(h); pos[q * 3 + 2] = pz; uv[q * 2] = R[j].u; uv[q * 2 + 1] = V[i]; mat[q * 4] = p.mat; mat[q * 4 + 1] = m1;
          let no = 0, ny = 0; if (p.up && j === m - 1) ny = 1; else for (let k = Math.max(0, j - 1); k < Math.min(m - 1, j + 1); k++) { const dO = R[k + 1].o - R[k].o, dy = R[k + 1].y(h) - R[k].y(h), l = Math.hypot(dO, dy) || 1; no -= dy / l; ny += dO / l; }
          let vx = no * A[i] * w - gx * ny, vz = no * B[i] * w - gz * ny, vy = ny; const l = 127 / (Math.hypot(vx, vy, vz) || 1); nor[q * 4] = vx * l; nor[q * 4 + 1] = vy * l; nor[q * 4 + 2] = vz * l;
          if (i < n - 1 && j < m - 1) { for (let k = 0; k < 2; k++) { where[t] = C[i] * 3 + (p.near ? 1 : 0); size[where[t]]++; tri[t * 3] = q; tri[t * 3 + 1] = k ? q + m + 1 : q + 1; tri[t * 3 + 2] = k ? q + m : q + m + 1; t++; } }
          q++;
        }
      }
    }
    k0 += n;
  }
  const index = new Uint32Array(S.index.length + nt * 3), fill = new Int32Array(nc * 3); let w = 0;
  for (let near = 0; near < 3; near++) for (let c = 0; c < nc; c++) { const P = parts[c], s = P[near * 2], k = P[near * 2 + 1]; index.set(S.index.subarray(s, s + k), w); P[near * 2] = w; w += k; fill[c * 3 + near] = w; w += size[c * 3 + near] * 3; P[near * 2 + 1] = w - P[near * 2]; }
  for (let i = 0; i < nt; i++) { const d = fill[where[i]]; index[d] = tri[i * 3]; index[d + 1] = tri[i * 3 + 1]; index[d + 2] = tri[i * 3 + 2]; fill[where[i]] = d + 3; }
  return { pos, uv, nor, mat, index };
}

/** Distance to a pointed oval turned by its cell's number. */
const leafShape = (p: any, h: any): any => { const a: any = h.x.mul(6.28), c: any = a.cos(), s: any = a.sin(), x: any = p.x.mul(c).add(p.y.mul(s)), y: any = p.y.mul(c).sub(p.x.mul(s)); return length(v2(x, y.mul(h.y.mul(6).fract().mul(1.2).add(1.9)))).add(abs(x).mul(abs(y)).mul(2)); };

function groundMaterial(T: Tiles, params: THREE.DataTexture, TEX: number, yard: THREE.Texture, F: { x0: number; z0: number; w1: number; h1: number }, iron: boolean) {
  const m = new THREE.MeshStandardNodeMaterial(); m.side = THREE.DoubleSide;
  const gm: any = attribute('gmat', 'vec4'), id: any = gm.mul(255).add(0.5).floor();
  const kind: any = flat(id.x, 'vKind'), aux: any = flat(id.y, 'vAux'), slab: any = flat(id.zw.mul(0.02), 'vSlab'), row: any = int(id.y.add(id.z.mul(256)));
  const rowF: any = flat(f(row), 'vRow'), tar: any = flat(gm.w, 'vTar'), get = (k: any): any => (textureLoad as any)(params, ivec2(k, int(rowF.add(0.5)))), uv: any = varying(road(), 'vGuv');
  { const p: any = points(), to: any = cameraPosition.sub(p), d: any = length(to); m.positionNode = p.add(v3(0, sel(id.x.equal(K.paint), min(d.mul(0.0007), 0.05), f(0)), 0)).add(to.div(max(d, 0.01)).mul(sel(id.x.equal(K.paint).or(id.x.equal(K.seam)).or(id.x.equal(K.pan)), min(d.mul(0.0016).add(0.012), d.mul(0.3)), sel(id.x.equal(K.track), min(d.mul(0.0007).add(0.004), d.mul(0.2)), f(0))))); }
  const xz: any = positionWorld.xz;
  // One function works everything out: colour, roughness, normal slopes, mirror, metal.
  const packed: any = Fn(() => {
    const col: any = v3(0).toVar(), rough: any = f(0.9).toVar(), nor: any = v2(0, 0).toVar(), mirror: any = f(0).toVar(), metal: any = f(0).toVar(), worn: any = f(0).toVar();
    const k: any = kind.add(0.5).floor().toVar(), u: any = uv.x.toVar(), v: any = uv.y.toVar(), au: any = abs(u).toVar(), pu: any = px1(uv.x).toVar(), pv: any = px1(uv.y).toVar();
    const DX: any = dFdx(xz).toVar(), DY: any = dFdy(xz).toVar(), dist: any = length(positionWorld.sub(cameraPosition)).toVar(), px: any = max(length(DX), length(DY)).toVar();
    const is = (a: number): any => abs(k.sub(a)).lessThan(0.5), on = (c: any): any => sel(c, f(1), f(0));
    const asphalt: any = k.lessThan(1.5).or(is(K.track)).or(is(K.paint)).or(is(K.pan)).toVar(), isPan: any = on(is(K.pan)).toVar(), roadK: any = on(is(K.road)).toVar();
    // where the coordinate s grows on the ground (per metre, in x and z), and a groove or an edge in it as a bent normal: rise is dh/ds
    const det: any = DX.x.mul(DY.y).sub(DX.y.mul(DY.x)).toVar(), idet: any = sel(abs(det).lessThan(1e-9), f(0), f(1).div(det)).toVar(), grad = (s: any): any => v2(dFdx(s).mul(DY.y).sub(dFdy(s).mul(DX.y)), dFdy(s).mul(DX.x).sub(dFdx(s).mul(DY.x))).mul(idet);
    const gu: any = grad(uv.x).toVar(), gv: any = grad(uv.y).toVar(), bend = (g: any, rise: any): any => v2(g.x.negate(), g.y).mul(rise).mul(1.25), off = (x: any, p: any): any => fract(f(x).div(p).add(0.5)).sub(0.5).mul(p), groove = (d: any, w: any, s: any, p: any): any => sel(abs(d).lessThan(w), sel(f(d).lessThan(0), f(-1), f(1)), f(0)).mul(s).mul(min(f(w).div(p), 1));
    // large and middle blotches (one map, three scales), the same for every surface
    const st: any = tx(T.street, xz.div(16)).toVar(), wide: any = tx(T.street, xz.mul(0.83).add(v2(xz.y, xz.x.negate()).mul(0.55)).div(93)).z.toVar(), mid: any = tx(T.street, v2(xz.y, xz.x).div(37)).z.toVar();
    const blot: any = wide.sub(0.5).mul(1.1).add(mid.sub(0.5).mul(0.7)).toVar();
    const yu: any = xz.sub(v2(F.x0, F.z0)).div(v2(F.w1, F.h1)).toVar(), photo: any = tx(yard, yu).xyz.div(1.5).toVar(), cls: any = f(0).toVar();   // cls: 1 concrete 2 asphalt 3 lawn 4 planting 5 water 6 paving 7 turf 8 sand
    // ---- what it is made of: a layer, its scale, its albedo
    const layer: any = f(L.asphalt).toVar(), size: any = f(2.6).toVar(), tint: any = v3(0.074, 0.073, 0.071).toVar(), bump: any = f(1).toVar(), paint: any = f(0).toVar(), strip: any = f(0).toVar(), inner: any = f(0).toVar(), turf: any = f(0).toVar(), tarB: any = f(0).toVar(), hardB: any = f(0).toVar();
    If(asphalt, () => { tint.assign(v3(1, 1.01, 1).mul(sel(tar.greaterThan(0.01), tar.mul(0.36), f(0.11)))); tint.mulAssign(blot.mul(0.45).add(1)); layer.assign(sel(wide.add(st.z.mul(0.14)).greaterThan(0.6), f(L.asphalt2), f(L.asphalt))); })
      .ElseIf(is(K.kerb), () => { layer.assign(L.asphalt2); size.assign(1.7); tint.assign(v3(0.285, 0.279, 0.264).mul(blot.mul(0.4).add(1))); bump.assign(0.6); })
      .ElseIf(is(K.lot).or(is(K.seam)), () => {
                If(is(K.seam), () => {                                             // a joint: u is the distance from it, growing into the softer or higher side
          const A: any = floor(aux.div(16)).toVar(), B: any = aux.sub(A.mul(16)).toVar(), blade: any = noise2(v2(v.mul(130), u.mul(24))).mul(0.5).add(noise2(v2(v.mul(47), u.mul(9))).mul(0.3)).add(noise2(v2(v.mul(6), 3)).mul(0.2)).toVar(); hardB.assign(B);
          turf.assign(on(A.greaterThan(1.5).and(abs(A.sub(6)).greaterThan(0.5)))); tarB.assign(on(abs(B.sub(2)).lessThan(0.5)));
          inner.assign(sel(turf.greaterThan(0.5), sel(tarB.greaterThan(0.5), smoothstep(-0.012, 0.012, u.sub(blade.mul(0.22)).add(0.03)), smoothstep(-0.004, 0.004, u.sub(blade.mul(0.055)).add(0.012))), step(0, u))); cls.assign(sel(inner.greaterThan(0.5), A, sel(B.greaterThan(8.5), f(1), B)));
        }).Else(() => { cls.assign(sel(aux.greaterThan(0.5), aux, sel(photo.y.greaterThan(max(photo.x, photo.z).mul(1.08)), f(3), sel(photo.y.greaterThan(0.2), f(1), f(2))))); }); const c: any = cls.add(0.5).floor().toVar(), at = (q: number): any => abs(c.sub(q)).lessThan(0.5), lum: any = dot(photo, v3(0.3, 0.59, 0.11)).toVar();
        If(at(3), () => { const dry: any = smoothstep(0.9, 1.15, photo.x.div(max(photo.y, 0.01))).toVar(); layer.assign(sel(dry.add(mid.mul(0.3)).greaterThan(0.95), f(L.grassDry), f(L.grass))); size.assign(2.1); tint.assign(mix(mix(v3(0.062, 0.088, 0.030), v3(0.13, 0.115, 0.055), dry), photo.mul(v3(0.85, 0.95, 0.7)), 0.6)); bump.assign(1.4); strip.assign(1); })
          .ElseIf(at(4), () => { layer.assign(sel(mid.greaterThan(0.5), f(L.litter), f(L.dirt))); size.assign(2.2); tint.assign(mix(v3(0.105, 0.082, 0.056), photo.min(v3(0.2, 0.17, 0.13)), 0.3)); bump.assign(1.5); strip.assign(0.6); })
          .ElseIf(at(7), () => { layer.assign(L.grass); size.assign(3); tint.assign(v3(0.035, 0.085, 0.035)); strip.assign(0.01); })
          .ElseIf(at(8), () => { layer.assign(L.dirt); size.assign(2.4); tint.assign(v3(0.36, 0.29, 0.2)); })
          .ElseIf(at(5), () => { layer.assign(L.plaster); tint.assign(v3(0.022, 0.045, 0.05)); bump.assign(0.1); })
          .ElseIf(at(2), () => { layer.assign(L.asphalt2); size.assign(3.1); tint.assign(mix(v3(0.095, 0.093, 0.089).mul(blot.mul(0.6).add(1)), v3(lum).mul(v3(1.02, 1, 0.97)), 0.55)); })
          .Else(() => { layer.assign(L.asphalt2); size.assign(2.3); tint.assign(mix(v3(0.262, 0.256, 0.243).mul(blot.mul(0.35).add(1)), clamp(photo, 0.1, 0.5), sel(aux.greaterThan(0.5), f(0.35), f(0.7)))); bump.assign(0.6); });
      })
      .ElseIf(is(K.poi), () => { layer.assign(L.asphalt2); size.assign(2.7); tint.assign(mix(v3(0.23, 0.22, 0.205), v3(0.10, 0.098, 0.094), step(4.5, aux)).mul(blot.mul(0.8).add(1))); bump.assign(0.7); })
      .Else(() => { layer.assign(L.asphalt2); size.assign(2.4); tint.assign(v3(0.26, 0.254, 0.241).mul(blot.mul(0.5).add(1))); bump.assign(0.6); });
    const P: any = xz.toVar(); If(is(K.kerb).and(u.lessThan(0.0005)), () => { P.assign(v2(v, u)); DX.assign(v2(dFdx(uv.y), dFdx(uv.x))); DY.assign(v2(dFdy(uv.y), dFdy(uv.x))); });   // an upright face: its own coordinates, or the grain would run down it in streaks
    // near grain, and a second larger copy, turned, against the repeat
    const s1: any = f(1).div(size).toVar(), s2: any = s1.mul(0.23).toVar(), turn = (p: any): any => v2(p.x.mul(0.8).sub(p.y.mul(0.6)), p.x.mul(0.6).add(p.y.mul(0.8)));
    const a1: any = T.rel(P.mul(s1), layer, DX.mul(s1), DY.mul(s1)).toVar(), a2: any = T.rel(turn(P).mul(s2), layer, turn(DX).mul(s2), turn(DY).mul(s2)).toVar(), sf: any = T.surf(P.mul(s1), layer, DX.mul(s1), DY.mul(s1)).toVar();
    col.assign(tint.mul(a1).mul(mix(v3(1), a2, 0.55))); rough.assign(clamp(sf.z.mul(0.5).add(0.45), 0, 1)); nor.assign(sf.xy.mul(bump));
    // ---- streets
    If(asphalt, () => {
      const A: any = get(int(0)).toVar(), B: any = get(int(1)).toVar(), Q: any = get(int(clamp(u.mul(4).add((TEX - 2) / 2), 0, TEX - 3)).add(2)).toVar(), W: any = A.x.mul(0.5).toVar(), len: any = A.y.toVar();
      const trax: any = on(is(K.track)).toVar(), edge: any = sel(isPan.greaterThan(0.5), u, mix(f(20), W.sub(au), roadK)).toVar(), eIn: any = min(v.sub(A.z), A.w.sub(v)).toVar(), cIn: any = sel(v.sub(A.z).lessThan(A.w.sub(v)), B.x, B.y).toVar();
      const inLane: any = u.sub(Q.z).toVar(), isLane: any = on(abs(inLane).lessThan(2.2)).mul(roadK).toVar();
      // patches of newer and older tar along the street
      const pc: any = v2(floor(v.div(11)), floor(u.div(3.4)).add(aux.mul(17))).toVar(), ph: any = hash22(pc).toVar(), q: any = v2(fract(v.div(11)), fract(u.div(3.4))).toVar(), pe: any = max(px.div(3), 0.004).toVar();
      const pat: any = iron ? f(0).toVar() : step(0.86, ph.x).mul(roadK).mul(smoothstep(0, pe, q.x.sub(ph.y.mul(0.3)))).mul(smoothstep(0, pe, ph.y.mul(0.25).add(0.7).sub(q.x))).mul(smoothstep(0, pe, q.y.sub(0.06))).mul(smoothstep(0, pe, f(0.93).sub(q.y))).toVar();
      col.mulAssign(mix(f(1), mix(f(0.62), f(1.35), step(0.94, ph.x)), pat));
      // tyres polish two tracks, oil drips between them
      const wheel: any = smoothstep(0.42, 0.08, abs(abs(inLane).sub(0.82))).mul(isLane).toVar(), oil: any = smoothstep(0.55, 0.05, abs(inLane)).mul(isLane).mul(mid.mul(0.8).add(0.35)).mul(smoothstep(70, 12, eIn).mul(0.55).add(0.45)).toVar();
      col.mulAssign(f(1).sub(wheel.mul(0.17)).mul(f(1).sub(oil.mul(0.42)))); rough.subAssign(wheel.mul(0.10).add(oil.mul(0.12)));
      // sealed cracks: glossy black snakes; open ones thin and dark
      const seal: any = st.x.mul(step(0.56, wide.add(0.05))).toVar(), crack: any = st.y.mul(f(1).sub(pat)).toVar();
      col.assign(mix(col, v3(0.026, 0.026, 0.027), seal.mul(0.6))); rough.assign(mix(rough, f(0.6), seal)); col.mulAssign(f(1).sub(crack.mul(0.42)));
      const g1: any = hash22(floor(xz.mul(3.1))).toVar(), gd: any = length(fract(xz.mul(3.1)).sub(g1.mul(0.6).add(0.2))); col.mulAssign(f(1).sub(step(0.8, g1.x).mul(smoothstep(0.16, 0.05, gd)).mul(0.4).mul(smoothstep(30, 10, dist))));
      // ---- paint
      const wear: any = smoothstep(0.30, 0.62, st.z.mul(0.55).add(a1.x.mul(0.22)).add(mid.mul(0.35)).sub(wheel.mul(0.2))).mul(0.45).add(0.52).toVar(), ww = 0.055, d: any = u.sub(Q.x).toVar(), kd: any = Q.y.add(0.5).floor().toVar(), ln = (a: number): any => on(abs(kd.sub(a)).lessThan(0.5));
      const near: any = smoothstep(18.5, 18, eIn).mul(step(0.5, cIn)).toVar(), da: any = max(dash(v, 12.2, 3.05, pv), near).toVar(), out: any = d.mul(sel(kd.lessThan(2.5), f(-1), f(1))).toVar(), whole: any = clamp(eIn.div(pv).add(0.5), 0, 1).mul(roadK).toVar();
      const yellow: any = ln(1).mul(line(abs(d).sub(0.13), ww, pu)).add(ln(2).add(ln(3)).mul(max(line(out.sub(0.13), ww, pu), line(out.add(0.13), ww, pu).mul(dash(v, 12.2, 3.05, pv))))).add(line(d, ww, pu).mul(ln(7).mul(da).add(ln(8)))).mul(whole).toVar(), white: any = line(d, ww, pu).mul(ln(4).mul(da).add(ln(5)).add(ln(6))).mul(whole).toVar();
      const over: any = on(is(K.paint)).toVar(); yellow.assign(max(yellow, over.mul(band(aux, 0.5, 1.5, 0.01)))); white.assign(max(white, over.mul(step(aux, 0.5))));
      paint.assign(max(yellow, white).mul(wear));
      const hue: any = over.mul(step(9.5, aux)).toVar(); paint.assign(max(paint, hue.mul(wear))); col.assign(mix(col, sel(hue.greaterThan(0.5), mix(v3(0.035, 0.12, 0.42), v3(0.42, 0.035, 0.025), step(10.5, aux)), sel(yellow.greaterThan(white), v3(0.55, 0.33, 0.03), v3(0.62, 0.61, 0.58))).mul(a1.x.mul(0.3).add(0.7)), paint)); rough.assign(mix(rough, f(0.55), paint.mul(0.8)));
      If(over.mul(band(aux, 1.5, 2.5, 0.01)).greaterThan(0.5), () => {                               // plates with domes for the feet of the blind: brick red at the kerbs, yellow along the platforms
        const dv: any = v2(off(u, 0.06), off(v, 0.06)).toVar(), dl: any = length(dv).toVar(), far: any = smoothstep(0.012, 0.03, px).toVar(), dome: any = smoothstep(0.017, 0.011, dl).mul(f(1).sub(far)).toVar(), rim: any = step(abs(dl.sub(0.013)), 0.0045).mul(f(1).sub(far)).toVar();
        col.assign(mix(v3(0.235, 0.072, 0.045), v3(0.60, 0.40, 0.035), step(0.01, slab.x)).mul(a1).mul(wear.mul(0.35).add(0.7)).mul(dome.mul(0.3).add(0.85)).mul(f(1).sub(joint(u, 0.61, 0.008, pu).mul(0.6)))); rough.assign(0.7); paint.assign(0); nor.addAssign(bend(gu, dv.x.div(max(dl, 0.001)).mul(rim).mul(-0.8)).add(bend(gv, dv.y.div(max(dl, 0.001)).mul(rim).mul(-0.8))));
      });
      If(over.mul(band(aux, 8.5, 9.5, 0.01)).greaterThan(0.5), () => {                                         // concrete stamped as dark red brick, in a running bond: a crossing to a TRAX station
        const row2: any = floor(v.div(0.1)).toVar(), ub: any = u.add(row2.mod(2).mul(0.1)).toVar(), h1: any = hash2(v2(floor(ub.div(0.2)), row2)).toVar(); col.assign(v3(0.150, 0.062, 0.048).mul(h1.mul(0.3).add(0.85)).mul(a1).mul(blot.mul(0.5).add(1)).mul(f(1).sub(max(joint(ub, 0.2, 0.01, pu), joint(v, 0.1, 0.01, pv)).mul(0.45))).mul(f(1).sub(wheel.mul(0.22)))); rough.assign(0.72); paint.assign(0);
      });
      const green: any = step(0.5, Q.w).mul(whole).mul(f(1).sub(paint)).mul(wear).toVar(); col.assign(mix(col, v3(0.045, 0.235, 0.085).mul(a1), green)); rough.assign(mix(rough, f(0.7), green));
      // ---- the tracks: a concrete bed, four rails in their grooves
      If(trax.greaterThan(0.5), () => {
        const bed: any = f(1).sub(step(0.5, aux).mul(smoothstep(0.24, 0.32, abs(au.sub(0.7525))))).toVar(), sl: any = joint(v, 4.6, 0.02, pv).toVar(), c: any = v3(0.24, 0.225, 0.20).mul(a1).mul(blot.mul(0.6).add(1)).mul(f(1).sub(sl.mul(0.5))).toVar();
        const rx: any = au.sub(0.7525).toVar(), ra: any = abs(rx).toVar(), band1: any = clamp(f(0.24).sub(ra).div(pu).add(0.5), 0, 1).toVar(); c.mulAssign(mix(v3(1.12, 1.1, 1.04), v3(0.72, 0.63, 0.53), band1)); c.mulAssign(f(1).sub(line(ra.sub(0.24), 0.008, pu).mul(0.6)));
        const gr: any = line(rx.add(0.058), 0.024, pu).add(line(rx.sub(0.05), 0.012, pu).mul(0.7)).min(1).toVar(), top: any = line(rx, 0.035, pu).toVar(), sg: any = sel(u.lessThan(0), f(-1), f(1)); nor.addAssign(bend(gu, groove(rx.add(0.058), 0.03, 1.3, pu).add(groove(rx.sub(0.05), 0.016, 0.9, pu)).mul(sg)));
        c.assign(mix(c, v3(0.02, 0.018, 0.016), gr)); c.assign(mix(c, v3(0.26, 0.25, 0.24), top)); col.assign(mix(col, c, bed)); rough.assign(mix(rough, mix(f(0.82), f(0.28), top), bed)); metal.assign(top.mul(bed)); paint.mulAssign(f(1).sub(bed));
      });
      // ---- the gutter: a concrete pan with dirt and leaves along the kerb
      const pan: any = max(clamp(f(0.5).sub(edge).div(pu).add(0.5), 0, 1).mul(roadK), isPan).toVar(), dirt: any = smoothstep(0.16, 0.0, edge.sub(mid.mul(0.07))).toVar(), panCol: any = v3(0.265, 0.25, 0.225).mul(blot.mul(0.5).add(1)).mul(a1).mul(f(1).sub(joint(v, 3.05, 0.016, pv).mul(0.6))).mul(f(1).sub(dirt.mul(0.62))).mul(f(1).sub(line(edge.sub(0.49), 0.012, pu).mul(0.7)));
      nor.addAssign(bend(gu, isPan.mul(smoothstep(0.5, 0.42, edge).mul(0.07).add(groove(edge.sub(0.485), 0.014, 0.7, pu)))).add(bend(gv, groove(off(v, 3.05), 0.012, 0.8, pv).mul(isPan))));
      col.assign(mix(col, panCol, pan)); rough.assign(mix(rough, f(0.85), pan));
      const leaf: any = hash22(floor(xz.mul(9))).toVar(), ld: any = leafShape(fract(xz.mul(9)).sub(leaf.mul(0.5).add(0.25)), leaf), many: any = smoothstep(1.5, 0.1, edge).mul(smoothstep(0.35, 0.7, mid)).mul(0.65).add(0.015);
      const lf: any = step(leaf.y, many).mul(smoothstep(0.24, 0.15, ld)).mul(smoothstep(42, 14, dist)).mul(max(roadK, isPan)).toVar(); col.assign(mix(col, mix(v3(0.36, 0.20, 0.035), v3(0.16, 0.065, 0.025), leaf.x), lf.mul(0.85)));
      // manholes and drains
      if (iron) If(over.mul(band(aux, 2.5, 8.5, 0.01)).greaterThan(0.5), () => {              // tools/city/iron.py: 3 manhole, 4 valve cover, 5 grate, 6 the slot in the kerb, 8 a patch; u, v metres from the corner
        const is_ = (a: number): any => on(abs(aux.sub(a)).lessThan(0.5)), c: any = v2(u.sub(1), v.sub(1)).toVar(), r: any = length(c).toVar(), R: any = sel(is_(3).greaterThan(0.5), f(0.36), f(0.11)).toVar(), round: any = max(is_(3), is_(4)).toVar(), e: any = clamp(R.sub(r).div(px).add(0.5), 0, 1).mul(round).toVar(), clear: any = smoothstep(0.03, 0.012, px).toVar();
        const cast: any = v3(0.075, 0.068, 0.062).mul(blot.mul(0.6).add(1)), stud: any = step(0.42, fract(c.x.mul(15))).mul(step(0.42, fract(c.y.mul(15)))).mul(clear), gap: any = smoothstep(0.016, 0.006, abs(r.sub(R.sub(0.022)))).mul(clear);
        const collar: any = sel(is_(3).greaterThan(0.5), smoothstep(0.46, 0.44, r), smoothstep(0.17, 0.155, r)).mul(round).toVar();
        col.assign(mix(col, v3(0.115, 0.112, 0.105).mul(a1), collar.mul(0.55).mul(f(1).sub(e))));                    // fresh tar round it
        col.assign(mix(col, cast.mul(stud.mul(0.55).add(0.75)).mul(f(1).sub(gap.mul(0.75))), e)); rough.assign(mix(rough, f(0.62), e)); metal.assign(max(metal, e.mul(0.2)));
        nor.addAssign(bend(gu, c.x.div(max(r, 0.01)).mul(gap).mul(-0.5)).add(bend(gv, c.y.div(max(r, 0.01)).mul(gap).mul(-0.5))));
        const bar: any = step(0.55, fract(u.mul(14))).mul(step(0.05, u)).mul(step(u, 0.87)).mul(step(0.05, v)).mul(step(v, 0.375)).toVar(), hole: any = f(1).sub(clear).mul(0.45).mul(step(0.05, u)).mul(step(u, 0.87)); If(is_(5).greaterThan(0.5), () => { col.assign(mix(cast.mul(1.15), v3(0.006), max(bar.mul(clear), hole))); rough.assign(0.6); metal.assign(f(0.2).mul(f(1).sub(bar))); });
        If(is_(6).greaterThan(0.5), () => { col.assign(v3(0.008)); rough.assign(1); });
        If(is_(8).greaterThan(0.5), () => {                                       // slab: half length / .6 and half width / 2 of the patch: how far from its edge
          const hl: any = slab.x.div(0.02).div(30), hw: any = slab.y.div(0.02).div(100), ed: any = min(min(u, hl.mul(2).sub(u)), min(v, hw.mul(2).sub(v))).toVar(), age: any = hash22(v2(slab.x.mul(50).floor(), slab.y.mul(50).floor())).toVar();
          col.mulAssign(mix(f(0.62), f(1.22), step(0.72, age.x))); rough.subAssign(step(age.x, 0.3).mul(0.07)); const seam: any = smoothstep(0.045, 0.02, ed.add(noise2(v2(u.mul(9), v.mul(9))).mul(0.02))); col.assign(mix(col, v3(0.017, 0.017, 0.018), seam.mul(step(age.y, 0.6)).mul(0.85))); rough.assign(mix(rough, f(0.6), seam.mul(step(age.y, 0.6))));
        });
      });
      if (!iron) { const mh: any = hash22(v2(floor(v.div(38)), aux).add(7)).toVar(), mp: any = v2(v.sub(floor(v.div(38)).add(0.25).add(mh.x.mul(0.5)).mul(38)), u.sub(sel(mh.y.greaterThan(0.5), f(2.1), f(-2.1)))).toVar(), md: any = length(mp).toVar();
      const lid: any = clamp(f(0.36).sub(md).div(px).add(0.5), 0, 1).mul(roadK).mul(step(0.25, mh.x)).toVar(), ring: any = smoothstep(0.03, 0.01, abs(md.sub(0.33))), stud: any = step(0.5, fract(mp.x.mul(9))).mul(step(0.5, fract(mp.y.mul(9))));
      col.assign(mix(col, v3(0.06, 0.055, 0.05).mul(stud.mul(0.7).add(0.6)).mul(f(1).sub(ring.mul(0.7))), lid)); rough.assign(mix(rough, f(0.45), lid)); metal.assign(max(metal, lid.mul(0.7))); }
      const drain: any = iron ? over.mul(on(abs(aux.sub(5.5)).lessThan(1))).toVar() : band(edge, 0.05, 0.44, pu).mul(band(off(v.sub(9), 42), -0.4, 0.4, pv)).mul(isPan).toVar(); if (!iron) col.assign(mix(col, v3(0.012).add(v3(0.12).mul(step(0.55, fract(v.mul(14))))), drain));
      // water: gutters first, then the wheel tracks and every hollow
      const pool: any = mid.mul(0.55).add(st.z.mul(0.45)).add(wide.sub(0.5).mul(0.35)).add(smoothstep(1.4, 0.0, edge).mul(0.40)).add(wheel.mul(0.10)).toVar(), level: any = mix(f(1.0), f(0.76), smoothstep(0, 0.7, U.water)).toVar(); worn.assign(roadK.mul(wheel.mul(0.62).add(0.2)));
      const water: any = smoothstep(level, level.add(0.07), pool).mul(smoothstep(0.1, 0.4, wetness)).mul(f(1).sub(drain)).toVar();
      mirror.assign(wetness.mul(mix(f(0.40).add(wheel.mul(0.07)).sub(pan.mul(0.1)), f(1), water)));
      nor.mulAssign(f(1).sub(water)); col.mulAssign(mix(f(1), f(0.5), wetness.mul(f(1).sub(paint.mul(0.6)))).mul(f(1).sub(water.mul(0.35)))); rough.assign(mix(mix(rough, rough.mul(0.62), wetness), f(0.06), water));
    }).Else(() => {
      // ---- what is not street
      const grassy: any = strip.toVar(), walkC: any = on(abs(cls.sub(1)).lessThan(0.5).or(abs(cls.sub(6)).lessThan(0.5))).toVar(), J: any = f(0).toVar(), soil: any = f(0).toVar();
      If(is(K.kerb), () => { J.assign(joint(v, 3.05, 0.014, pv)); nor.addAssign(bend(gv, groove(off(v, 3.05), 0.012, 0.9, pv))); const low: any = smoothstep(-0.02, -0.15, u).toVar(), tyre: any = smoothstep(0.45, 0.75, noise2(v2(v.mul(0.8), 1)).mul(0.6).add(mid.mul(0.5))).mul(low).toVar(); col.mulAssign(f(1).sub(low.mul(0.42)).mul(f(1).sub(tyre.mul(0.35)))); col.mulAssign(f(1).sub(smoothstep(0.105, 0.126, u).mul(0.45).mul(on(aux.lessThan(1.5))))); col.assign(mix(col, v3(0.56, 0.36, 0.03).mul(a1), on(aux.greaterThan(2.5)).mul(smoothstep(0.3, 0.55, st.z.mul(0.6).add(mid.mul(0.5)).add(0.1))).mul(smoothstep(-0.09, -0.06, u))));  const scr: any = smoothstep(0.55, 0.8, noise2(v2(v.mul(1.7), u.mul(9)))).mul(smoothstep(0.02, -0.03, u)); col.mulAssign(f(1).sub(scr.mul(0.35))); });
      If(is(K.lot).or(is(K.seam)), () => {
        const c: any = cls.add(0.5).floor().toVar(), pav: any = on(abs(c.sub(6)).lessThan(0.5)).toVar(), con: any = on(abs(c.sub(1)).lessThan(0.5)).toVar(), s: any = mix(f(1.52), f(0.6), pav).toVar(), own: any = on(slab.y.greaterThan(0.1)).mul(on(is(K.lot))).toVar(), sx: any = max(slab.x, 0.1).toVar(), sy: any = max(slab.y, 0.1).toVar(), hx: any = step(0.1, slab.x).mul(own).toVar();
        J.assign(mix(max(joint(xz.x, s, 0.016, px), joint(xz.y, s, 0.016, px)).mul(on(is(K.lot))), max(joint(u, sx, 0.013, pu).mul(hx), joint(v, sy, 0.013, pv)), own).mul(max(con, pav)));
        nor.addAssign(bend(gu, groove(off(u, sx), 0.011, 0.8, pu).mul(hx)).add(bend(gv, groove(off(v, sy), 0.011, 0.8, pv).mul(own))).mul(max(con, pav)));
        col.mulAssign(mix(f(1), hash2(mix(floor(xz.div(s)), v2(floor(u.div(sx)).mul(hx), floor(v.div(sy))).add(aux.mul(7)), own)).mul(0.2).add(0.9), max(con, pav).mul(on(is(K.lot)))));
        const asp: any = on(abs(c.sub(2)).lessThan(0.5)).toVar(); col.mulAssign(f(1).sub(st.y.mul(0.5).mul(asp))); col.assign(mix(col, v3(0.02), st.x.mul(0.7).mul(asp))); const o: any = smoothstep(0.55, 0.8, st.z.mul(0.6).add(mid.mul(0.5))).mul(asp).toVar(); col.mulAssign(f(1).sub(o.mul(0.25)));
        rough.assign(sel(abs(c.sub(5)).lessThan(0.5), f(0.08), rough));
      });
      If(is(K.poi), () => { J.assign(max(joint(u, 4.5, 0.02, pu), joint(v, 4.5, 0.02, pv)).mul(step(aux, 4.5))); const o: any = smoothstep(0.52, 0.75, st.z.mul(0.6).add(mid.mul(0.5))).toVar(); col.mulAssign(f(1).sub(o.mul(0.42))); rough.subAssign(o.mul(0.2)); });
      If(is(K.drive), () => { J.assign(max(joint(v, 1.5, 0.013, pv), line(u.sub(0.165), 0.007, pu))); nor.addAssign(bend(gv, groove(off(v, 1.5), 0.011, 0.8, pv))); });
      If(is(K.seam), () => {
        const lump: any = noise2(xz.mul(31)).toVar(), grit: any = noise2(xz.mul(70)).toVar();
        col.assign(mix(col, v3(0.30, 0.285, 0.258).mul(a1).mul(blot.mul(0.4).add(1)), on(hardB.greaterThan(8.5)).mul(f(1).sub(inner))));
        If(turf.greaterThan(0.5), () => {
          If(tarB.greaterThan(0.5), () => {                                                // no kerb: the tar crumbles, gravel and dirt lie between
            const m: any = smoothstep(0.0, 1.0, lump.mul(0.7).add(grit.mul(0.45)).add(smoothstep(-0.42, 0.04, u).mul(1.15)).sub(0.75)).mul(f(1).sub(inner)).toVar(); soil.assign(0);
            col.assign(mix(col, mix(v3(0.085, 0.068, 0.05), v3(0.24, 0.215, 0.18), step(0.62, grit)).mul(lump.mul(0.5).add(0.7)), m)); nor.addAssign(v2(grit.sub(0.5), lump.sub(0.5)).mul(m).mul(0.9)); bump.assign(1);
          }).Else(() => {                                                                  // a cut edge: dark earth between slab and turf, blades leaning over
            const gap: any = smoothstep(-0.016 , -0.009, u).mul(f(1).sub(inner)).mul(min(f(0.03).div(pu), 1)).toVar(); col.assign(mix(col, v3(0.028, 0.021, 0.014).mul(grit.mul(0.8).add(0.6)), gap)); col.mulAssign(f(1).sub(smoothstep(-0.05, -0.012, u).mul(f(1).sub(inner)).mul(f(1).sub(gap)).mul(0.35))); grassy.mulAssign(inner);
          });
          col.mulAssign(mix(f(1), smoothstep(0.0, 0.075, u).mul(0.55).add(0.5), inner.mul(f(1).sub(tarB.mul(0.5)))));                   // the turf's side is in its own shade
        }).Else(() => {                                                                    // slab beside tar: a sealed joint, the tar's rim worn
          const w: any = smoothstep(-0.13, -0.01, u.sub(lump.mul(0.06))).mul(f(1).sub(inner)).toVar(); col.assign(mix(col, col.mul(1.3).add(v3(0.03, 0.027, 0.022).mul(step(0.55, grit))), w.mul(0.8)));
          const s: any = line(u.add(0.002), 0.009, pu).toVar(); col.assign(mix(col, v3(0.014), s.mul(0.92))); rough.assign(mix(rough, f(0.5), s)); nor.addAssign(bend(gu, groove(u.add(0.002), 0.012, 0.9, pu)));
        });
      });
      col.mulAssign(f(1).sub(J.mul(0.55)).mul(f(1).sub(soil.mul(0.35))));
      const spot: any = hash22(floor(xz.mul(5))).toVar(), sd: any = length(fract(xz.mul(5)).sub(spot.mul(0.5).add(0.25))); col.mulAssign(f(1).sub(step(0.9, spot.x).mul(smoothstep(0.2, 0.08, sd)).mul(0.35).mul(f(1).sub(grassy)).mul(smoothstep(30, 8, dist))));
      // fallen leaves on lawns and walks
      const leaf: any = hash22(floor(xz.mul(8.3))).toVar(), ld: any = leafShape(fract(xz.mul(8.3)).sub(leaf.mul(0.5).add(0.25)), leaf), many: any = smoothstep(0.42, 0.75, mid).mul(mix(f(0.10), f(0.5), grassy)), lf: any = step(leaf.y, many).mul(smoothstep(0.24, 0.15, ld)).mul(smoothstep(45, 14, dist)).toVar();
      col.assign(mix(col, mix(v3(0.38, 0.22, 0.04), v3(0.17, 0.07, 0.03), leaf.x), lf.mul(0.8)));
      const face: any = on(is(K.kerb).and(u.lessThan(-0.002))).toVar(), level: any = mix(f(1), f(0.74), smoothstep(0, 0.7, U.water)).toVar(), water: any = smoothstep(0.1, 0.4, wetness).mul(smoothstep(level, level.add(0.06), mid.mul(0.6).add(st.z.mul(0.4)))).mul(f(1).sub(grassy)).mul(f(1).sub(on(is(K.kerb)))).add(on(abs(cls.sub(5)).lessThan(0.5))).min(1).toVar(); void walkC;
      mirror.assign(max(wetness.mul(mix(f(1).sub(grassy).mul(0.24).mul(f(1).sub(face)), f(1), water)), on(abs(cls.sub(5)).lessThan(0.5)).mul(0.8)));
      nor.mulAssign(f(1).sub(water)); col.mulAssign(mix(f(1), mix(f(0.52), f(0.7), grassy), wetness).mul(f(1).sub(water.mul(0.3)))); rough.assign(mix(mix(rough, rough.mul(0.72), wetness), f(0.07), water));
    });
    // snow: from thin patches to a cover; worn to slush where the wheels run, hardly any on a kerb's face
    If((U.snow as any).greaterThan(0.002), () => {
      const b: any = mid.mul(0.45).add(st.z.mul(0.55)).toVar(), face: any = on(is(K.kerb).and(u.lessThan(-0.002))), s: any = smoothstep(0.38, 0.6, (U.snow as any).mul(1.25).mul(f(1).sub(worn.mul(f(1.15).sub(b.mul(0.7)).min(1)))).mul(f(1).sub(face.mul(0.7))).add(b.sub(0.5).mul(0.55))).toVar(), slush: any = worn.mul(1.3).min(1).mul(smoothstep(0.1, 0.6, U.snow)).mul(b.mul(0.7).add(0.35)).mul(s.oneMinus()).toVar();
      col.assign(mix(col, v3(0.2, 0.205, 0.215), slush.mul(0.55))); col.assign(mix(col, SNOW.mul(a1.x.mul(0.1).add(0.92)).mul(f(1).sub(worn.mul(0.35))), s)); rough.assign(mix(rough, f(SNOW_ROUGH), s)); nor.mulAssign(f(1).sub(s.mul(0.55))); metal.mulAssign(s.oneMinus()); mirror.mulAssign(f(1).sub(s).mul(f(1).sub(slush.mul(0.4))));
    });
    nor.mulAssign(smoothstep(60, 20, dist)); rough.assign(clamp(rough, 0.05, 1));
    OUT.rough.assign(rough); OUT.nor.assign(nor); OUT.mirror.assign(mirror); OUT.metal.assign(metal); OUT.graze.assign(mix(f(1), f(0.12), strip.min(1))); 
    return col;
  });
  const OUT: any = { rough: f(0.9).toVar('gRough'), nor: v2(0, 0).toVar('gNor'), mirror: f(0).toVar('gMirror'), metal: f(0).toVar('gMetal'), graze: f(1).toVar('gGraze') };
  m.colorNode = packed(); m.roughnessNode = OUT.rough; m.metalnessNode = OUT.metal;
  const vn: any = varying(attribute('normal', 'vec4').xyz, 'vGn');
  m.normalNode = transformNormalToView(normalize(v3(vn.x.add(OUT.nor.x.mul(0.8)), vn.y, vn.z.sub(OUT.nor.y.mul(0.8)))));
  // blades stand up and shade each other: a lawn seen low against the sun does not glare like a slab
  const spec = m.setupSpecular.bind(m); (m as any).setupSpecular = () => { spec(); (specularF90 as any).assign(OUT.graze); };
  reflective(m, OUT.mirror); return m;
}
