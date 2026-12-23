// Reads one exported car (public/cars/<dir>) into plain triangle soups in the car frame: three's axes, nose at -z, y up, on the ground.
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path';
export const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/i, '$1')), '../..');
export const WHEELS = ['FL', 'FR', 'RL', 'RR'];
export const lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
export const srgb = (c) => (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055);
export function readCar(dir) {
  const base = path.join(ROOT, 'public/cars', dir), json = JSON.parse(fs.readFileSync(path.join(base, 'car.json'), 'utf8')), comps = JSON.parse(fs.readFileSync(path.join(base, 'comps.json'), 'utf8'));
  const raw = zlib.gunzipSync(fs.readFileSync(path.join(base, 'mesh.binz'))), buf = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length);
  const pivots = WHEELS.map((w) => { const r = json.renderers.find((x) => x.path === 'Wheel_' + w) ?? json.renderers.find((x) => x.path.startsWith('Wheel_' + w + '/')); return [r.m[12], r.m[13], -r.m[14]]; });
  const steer = (() => { try { return JSON.parse(fs.readFileSync(path.join(base, 'steer.json'), 'utf8')); } catch { return null; } })();
  const soups = [];
  json.renderers.forEach((r, ri) => {
    if (!r.en) return;
    const mi = json.meshes[r.mesh], vc = mi.vc; if (!mi.subs.length) return;
    let o = mi.off; const take = (n) => { const a = new Float32Array(buf, o, n); o += n * 4; return a; };
    const P = take(vc * 3), N = mi.n ? take(vc * 3) : null, T = mi.t ? take(vc * 4) : null, uv = mi.uv ? take(vc * 2) : null; void T;
    const m = r.m, pos = new Float32Array(vc * 3), nrm = new Float32Array(vc * 3);
    const det = m[0] * (m[5] * m[10] - m[6] * m[9]) - m[4] * (m[1] * m[10] - m[2] * m[9]) + m[8] * (m[1] * m[6] - m[2] * m[5]);
    // normal matrix = cofactor of the upper 3x3
    const c = [m[5] * m[10] - m[6] * m[9], m[6] * m[8] - m[4] * m[10], m[4] * m[9] - m[5] * m[8], m[2] * m[9] - m[1] * m[10], m[0] * m[10] - m[2] * m[8], m[1] * m[8] - m[0] * m[9], m[1] * m[6] - m[2] * m[5], m[2] * m[4] - m[0] * m[6], m[0] * m[5] - m[1] * m[4]];
    for (let i = 0; i < vc; i++) {
      const x = P[3 * i], y = P[3 * i + 1], z = P[3 * i + 2];
      pos[3 * i] = m[0] * x + m[4] * y + m[8] * z + m[12]; pos[3 * i + 1] = m[1] * x + m[5] * y + m[9] * z + m[13]; pos[3 * i + 2] = -(m[2] * x + m[6] * y + m[10] * z + m[14]);
      if (N) { const a = N[3 * i], b = N[3 * i + 1], d = N[3 * i + 2]; let nx = c[0] * a + c[1] * b + c[2] * d, ny = c[3] * a + c[4] * b + c[5] * d, nz = c[6] * a + c[7] * b + c[8] * d; const l = (Math.hypot(nx, ny, nz) || 1) * Math.sign(det || 1); nrm[3 * i] = nx / l; nrm[3 * i + 1] = ny / l; nrm[3 * i + 2] = -nz / l; }
    }
    r.mats.forEach((id, k) => {
      if (id < 0) return; const mat = json.materials[id]; if (mat.shader.includes('Dirt') || mat.name.includes('LampGlow')) return;
      const [off, n] = mi.subs[Math.min(k, mi.subs.length - 1)], src = new Int32Array(buf, off, n), idx = new Uint32Array(n);
      for (let i = 0; i < n; i += 3) { idx[i] = src[i]; if (det > 0) { idx[i + 1] = src[i + 2]; idx[i + 2] = src[i + 1]; } else { idx[i + 1] = src[i + 1]; idx[i + 2] = src[i + 2]; } }
      const wi = WHEELS.findIndex((w) => r.path === 'Wheel_' + w || r.path.startsWith('Wheel_' + w + '/')), ci = WHEELS.findIndex((w) => r.path === 'Caliper_' + w || r.path.startsWith('Caliper_' + w + '/'));
      soups.push({ ri, sub: k, path: r.path, mat: id, name: mat.name.replace(/^M_[^_]+_/, ''), pos, nrm, uv, idx, part: wi >= 0 ? 1 + wi : ci >= 0 ? 5 + ci : 0 });
    });
  });
  return { dir, base, json, comps, soups, pivots, steer };
}
