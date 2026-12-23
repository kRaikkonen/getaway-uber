// Dev: the renderer on a crude Salt Lake City (boxes from the footprints), before and beside the real one.
import * as THREE from 'three/webgpu';
import { Fn, abs, attribute, float, floor, fract, max, min, mix, mx_noise_float, normalWorld, positionWorld, smoothstep, step, vec2, vec3, dot, sin, texture, clamp } from 'three/tsl';
import { View, Pixels, makeRenderer } from './view';
import { Sky } from './sky';
import { FieldData, Lamp } from './fields';
import { U, glow, light, reflective } from './kit';
const D = (window as any).SLC_OSM_DATA, f: any = float;
const x0 = -2080, z0 = -850, w1 = 4240, h1 = 1600, w2 = w1 / 2, h2 = h1 / 2;
const ground = new Uint16Array(w2 * h2).fill(200), roofs = new Uint16Array(w1 * h1).fill(200), pos: number[] = [], nor: number[] = [], seed: number[] = [], idx: number[] = [];
for (const [bi, b] of D.buildings.entries()) {
  const P: [number, number][] = b.p.map(([x, y]: number[]) => [x, -y]); if (P.length > 3 && P[0][0] === P.at(-1)![0] && P[0][1] === P.at(-1)![1]) P.pop();
  const H = b.h + 2;
  let area = 0; P.forEach((a, i) => { const c = P[(i + 1) % P.length]; area += a[0] * c[1] - c[0] * a[1]; }); if (area < 0) P.reverse();
  P.forEach((a, i) => { const c = P[(i + 1) % P.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, n = [(c[1] - a[1]) / l, 0, -(c[0] - a[0]) / l], o = pos.length / 3; pos.push(a[0], 2, a[1], c[0], 2, c[1], c[0], H, c[1], a[0], H, a[1]); for (let k = 0; k < 4; k++) { nor.push(...n); seed.push(bi % 97 / 97); } idx.push(o, o + 2, o + 1, o, o + 3, o + 2); });
  const o = pos.length / 3; for (const a of P) { pos.push(a[0], H, a[1]); nor.push(0, 1, 0); seed.push(bi % 97 / 97); }
  for (const t of THREE.ShapeUtils.triangulateShape(P.map((a) => new THREE.Vector2(a[0], a[1])), [])) idx.push(o + t[0], o + t[2], o + t[1]);
  const [ax, , bx] = [b.b[0], 0, b.b[2]], az = -b.b[3], bz = -b.b[1];
  for (let z = Math.max(z0, Math.floor(az)); z < Math.min(z0 + h1, bz); z++) for (let x = Math.max(x0, Math.floor(ax)); x < Math.min(x0 + w1, bx); x++) {
    let inside = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > z + 0.5 !== P[j][1] > z + 0.5 && x + 0.5 < ((P[j][0] - P[i][0]) * (z + 0.5 - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) inside = !inside;
    if (inside) { const i = (z - z0) * w1 + x - x0; roofs[i] = Math.max(roofs[i], H * 100); }
  }
}
// a rough sky visibility: eight directions
const vis = new Uint8Array(w2 * h2 * 4);
for (let j = 0; j < h2; j++) for (let i = 0; i < w2; i++) [1, 7, 18, 45].forEach((a, k) => {
  let s = 0; for (let d = 0; d < 8; d++) { let t = 0; const cx = Math.cos((d * Math.PI) / 4), cz = Math.sin((d * Math.PI) / 4); for (const r of [6, 14, 26, 45, 75, 120]) { const x = Math.round(i * 2 + cx * r), z = Math.round(j * 2 + cz * r); if (x >= 0 && z >= 0 && x < w1 && z < h1) t = Math.max(t, (roofs[z * w1 + x] / 100 - 2 - a) / r); } s += 1 / (1 + t * t); }
  vis[(j * w2 + i) * 4 + k] = (s / 8) * 255;
});
const lamps: Lamp[] = [];
for (const r of D.roads) if (r.w >= 14) { let acc = 15; for (let i = 1; i < r.p.length; i++) { const a = r.p[i - 1], b = r.p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), dx = (b[0] - a[0]) / l, dy = (b[1] - a[1]) / l; for (; acc < l; acc += 34) { const sd = lamps.length % 2 ? 1 : -1, o = r.w / 2 - 1; lamps.push({ x: a[0] + dx * acc - dy * o * sd, y: 11, z: -(a[1] + dy * acc + dx * o * sd), r: 1, g: 0.62, b: 0.28, i: 1, reach: 34, k: 'street' }); } acc -= l; } }
const data: FieldData = { x0, z0, w1, h1, w2, h2, ground, roofs, vis, lamps };

const renderer = await makeRenderer(document.body), view = new View(renderer, data, await Sky.load()), px = new Pixels();
{
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('seed', new THREE.Float32BufferAttribute(seed, 1)); g.setIndex(idx);
  const m = new THREE.MeshStandardNodeMaterial(); const s: any = attribute('seed', 'float'), p: any = positionWorld, n: any = normalWorld, u: any = p.x.mul(n.z.negate()).add(p.z.mul(n.x)), c: any = vec2(u.div(3.4), p.y.sub(2).div(3.7)), fr: any = fract(c), id: any = floor(c);
  const win: any = step(0.22, fr.x).mul(step(fr.x, 0.78)).mul(step(0.25, fr.y)).mul(step(fr.y, 0.85)).mul(step(n.y, 0.5)), h: any = fract(sin(dot(id.add(s.mul(91)), vec2(12.9, 78.2))).mul(43758.5));
  m.colorNode = mix(mix(vec3(0.34, 0.31, 0.27), vec3(0.24, 0.13, 0.09), step(0.55, s)).mul((mx_noise_float as any)(p.mul(0.4)).mul(0.12).add(1)), vec3(0.02, 0.025, 0.03), win) as any; m.roughnessNode = mix(f(0.85), f(0.08), win) as any;
  m.emissiveNode = (vec3 as any)(1, 0.72, 0.42).mul(win).mul(step(0.66, h)).mul(U.night).mul(h.mul(1.2)) as any;
  const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; view.scene.add(mesh);
  const tl = new THREE.TextureLoader(), T = (n: string, srgb = false) => { const t = tl.load('/tex/' + n + '.jpg'); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  const road = new THREE.MeshStandardNodeMaterial(), xz: any = p.xz, A = T('road_asphalt_albedo', true), pud: any = smoothstep(0.12, 0.35, (mx_noise_float as any)(xz.mul(0.13)).add((mx_noise_float as any)(xz.mul(0.7)).mul(0.25)));
  road.colorNode = (texture as any)(A, xz.div(3)).xyz.mul(mix(f(1), f(0.45), U.wet)).mul((mx_noise_float as any)(xz.mul(0.06)).mul(0.15).add(1)); road.roughnessNode = mix(f(0.88), f(0.6), U.wet) as any;
  reflective(road, (U.wet as any).mul(mix(f(0.42), f(1), pud)));
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(9000, 5000).rotateX(-Math.PI / 2), road); plane.position.set(0, 2, 0); plane.receiveShadow = true; view.scene.add(plane);
}
// a stand-in car: a dark box with lamps
const car = new THREE.Mesh(new THREE.BoxGeometry(1.85, 1.1, 4.5), new THREE.MeshPhysicalNodeMaterial({ color: 0x7a0d10, roughness: 0.35, metalness: 0.3, clearcoat: 1, clearcoatRoughness: 0.03 })); car.castShadow = true; car.receiveShadow = true; view.scene.add(car);
let at = [-813, 0], head = 0, cops = false, look: number[] | null = null;
const frame = (dt = 1 / 60) => {
  const [w, h] = px.size(); view.resize(w, h);
  const [x, z] = at, s = Math.sin(head), c = -Math.cos(head); car.position.set(x, 2.8, z); car.rotation.y = -head; car.updateMatrixWorld();
  if (look) { view.camera.position.set(look[0], look[1], look[2]); view.camera.lookAt(look[3], look[4], look[5]); } else { view.camera.position.set(x - s * 6.2, 4.3, z - c * 6.2); view.camera.lookAt(x + s * 6, 3.1, z + c * 6); }
  if (U.night.value > 0) {
    for (const k of [-1, 1]) { const lx = x + s * 2.3 - c * 0.65 * k, lz = z + c * 2.3 + s * 0.65 * k; light(lx, 2.7, lz, 1, 0.95, 0.85, 55, s, c, 0.86); const rx = x - s * 2.3 - c * 0.7 * k, rz = z - c * 2.3 + s * 0.7 * k; light(rx, 2.8, rz, 0.35, 0.01, 0.005, 7); glow(rx, 2.85, rz, 1.5, 0.04, 0.02, 0.7); }
    if (cops) for (const [d, col] of [[14, [0.1, 0.25, 3]], [16, [3, 0.08, 0.05]]] as const) { const px2 = x + s * d + c * 4, pz = z + c * d - s * 4; light(px2, 3.7, pz, col[0], col[1], col[2], 38); glow(px2, 3.7, pz, col[0] * 3, col[1] * 3, col[2] * 3, 1.6); }
  }
  view.render(dt, { x, y: 2, z }, head, car.matrixWorld);
};
renderer.setAnimationLoop(() => frame());
view.setTier('day');
import { LOOK } from './screen'; import { SKY } from './sky'; import { LAMP, BEAM } from './fields';
Object.assign(window as any, { view, LOOK, SKY, LAMP, BEAM, U, frame, THREE, setTier: (t: any) => view.setTier(t), go: (x: number, z: number, h: number, c = false) => { at = [x, z]; head = h; cops = c; look = null; }, cam: (...a: number[]) => { look = a; },
  perf: async (n = 24) => { renderer.setAnimationLoop(null); const g: number[] = [], c: number[] = []; for (let i = 0; i < n; i++) { const t = performance.now(); frame(); c.push(performance.now() - t); await (renderer.backend as any).device.queue.onSubmittedWorkDone(); await (renderer as any).resolveTimestampsAsync('render'); g.push((renderer.info.render as any).timestamp); } g.sort((a, b) => a - b); c.sort((a, b) => a - b); renderer.setAnimationLoop(() => frame()); return { gpu: +g[n >> 2].toFixed(2), cpu: +c[n >> 1].toFixed(2), size: px.size() }; },
  info: async () => { const i = renderer.info.render as any; return { calls: i.drawCalls, tris: i.triangles }; } });
setTimeout(() => ((window as any).__ready = true), 1500);
void abs; void max; void min; void clamp; void Fn;
