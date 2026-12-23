// dev/landmarks.html: the landmarks under the game's renderer, standing in the city without the plain houses they replace.
//   view(id, azimuthDeg (where the camera stands, compass), distance, height above ground[, aim height, fov])   look(x, z, up, lx, lz, lup, fov)   setTier('day'|'midnight')   dry(true)
import * as THREE from 'three/webgpu';
import { View, Pixels, makeRenderer } from '../../render/view';
import { Sky } from '../../render/sky';
import { loadFieldData } from '../../render/loadFields';
import { U } from '../../render/kit';
import { applyMood } from '../../render/moods';
import { City } from '../city';
import { hit } from '../buildings';
import { Landmarks } from './landmarks';

const W = window as any, Q = new URLSearchParams(location.search), only = Q.get('only')?.split(','), raw = window.fetch.bind(window);
// houses whose middle lies in a landmark are left out here; in the game the city's bake does that
const outlines: number[][] = await raw('/city/landmarks/outlines.json').then((r) => r.json());
window.fetch = (async (a: any, b: any) => {
  if (only && String(a).endsWith('/landmarks/index.json')) return { ok: true, json: async () => only };
  return raw(a, b);
}) as any;
const renderer = await makeRenderer(document.body), [data, sky, city] = await Promise.all([loadFieldData(), Sky.load(), City.load()]), t0 = performance.now(), marks = await Landmarks.load(() => {}, (x, z) => city.query.height(x, z)); W.__loadMs = Math.round(performance.now() - t0);
marks.patchRoofs(data, outlines);
// until the next bake leaves them out: the plain houses on the ground of every landmark are folded away
const plots: number[][][] = await raw('/docs/landmarks.json').then((r) => r.json()).then((l: any[]) => l.filter((q) => marks.info.some((m) => m.id === q.id)).flatMap((q) => [q.footprint, ...(q.others ?? [])])).catch(() => []);
plots.push(...((await raw('/city/landmarks/skip.json').then((r) => r.json()).catch(() => [])) as any[]).flatMap((q) => q.areas));
city.root.traverse((o: any) => {
  if (!o.geometry?.attributes.fa) return; const P = o.geometry.attributes.position, A = (o.geometry.userData.at?.() ?? P.array) as Float32Array, gone = new Uint8Array(A.length / 3), C = plots.map((p) => { const f = p.flat(); return { f, x0: Math.min(...p.map((q) => q[0])) - 1, x1: Math.max(...p.map((q) => q[0])) + 1, z0: Math.min(...p.map((q) => q[1])) - 1, z1: Math.max(...p.map((q) => q[1])) + 1 }; });
  for (let i = 0; i < A.length; i += 3) { const x = A[i], z = A[i + 2]; for (const c of C) if (x > c.x0 && x < c.x1 && z > c.z0 && z < c.z1 && [[0, 0], [0.8, 0], [-0.8, 0], [0, 0.8], [0, -0.8]].some(([a, b]) => hit(c.f, x + a, z + b))) { gone[i / 3] = 1; break; } }
  const I = o.geometry.index.array as Uint32Array; for (let i = 0; i < I.length; i += 3) if (gone[I[i]] && gone[I[i + 1]] && gone[I[i + 2]]) I[i + 1] = I[i + 2] = I[i]; o.geometry.index.needsUpdate = true;
});
const view = new View(renderer, data, sky), px = new Pixels(), q = city.query; view.scene.add(city.root, marks.root);
const eye = new THREE.Vector3(-1700, 60, -600), aim = new THREE.Vector3(-1847, 30, -692), dir = new THREE.Vector3(), focus = { x: 0, y: 0, z: 0 }; let fov = 50;
const frame = (dt = 1 / 60) => {
  const [w, h] = px.size(); view.camera.fov = fov; view.resize(w, h); const c = view.camera; c.position.copy(eye); c.lookAt(aim); c.updateMatrixWorld(); c.getWorldDirection(dir);
  focus.x = eye.x + dir.x * 7; focus.z = eye.z + dir.z * 7; focus.y = q.height(focus.x, focus.z); city.update(dt, c, focus); marks.update(c, focus); view.render(dt, focus, Math.atan2(dir.x, -dir.z), null);
};
view.setTier('day'); const loop = () => frame(); renderer.setAnimationLoop(loop); const g = (x: number, z: number) => q.height(x, z);
Object.assign(W, { city, marks, view3: view, renderer, U, THREE,
  view: (id: string, az: number, dist: number, up = 1.7, aimUp?: number, fv = 50) => { const m = marks.info.find((k) => k.id === id)!, a = (az * Math.PI) / 180, [x, z] = m.at, gy = m.ground - 1291 + m.lift; fov = fv; eye.set(x + Math.sin(a) * dist, 0, z - Math.cos(a) * dist); eye.y = up > 30 ? gy + up : g(eye.x, eye.z) + up; aim.set(x, gy + (aimUp ?? m.size[1] * 0.45), z); return m.id; },
  look: (x: number, z: number, up: number, lx: number, lz: number, lup: number, fv = 50) => { fov = fv; eye.set(x, g(x, z) + up, z); aim.set(lx, g(lx, lz) + lup, lz); },
  setTier: (t: any) => view.setTier(t), /** the photograph's hour: compass heading and height of the sun, share of clouds */ sun: (heading: number, elevation: number, cloud = 0) => { applyMood({ ...view.mood, heading, elevation, cloud, sun: [8.6, 8.1, 7.3], warm: [1, 1, 1], tint: [1, 1, 1] }, view.lighting); }, dry: () => { U.wet.value = 0; U.rain.value = 0; view.mood = { ...view.mood, wet: 0, rain: 0 }; }, trees: (on: boolean) => { for (const o of city.root.children) if (o.type === 'Group') o.visible = on; }, far: () => { marks.near = 0; },
  settle: (n = 12) => new Promise<void>((r) => { let k = 0; const f = () => (++k > n ? r() : requestAnimationFrame(f)); f(); }),
  info: () => { const i = renderer.info.render as any, a = marks.root.visible; void a; return { calls: i.drawCalls, tris: i.triangles, near: (marks.root.children[0] as any).geometry.groups.length, farTris: (marks.root.children[1] as any).geometry.drawRange.count / 3, loadMs: W.__loadMs }; },
});
let n = 0; const wait = () => { if (++n > 20) W.__ready = true; else requestAnimationFrame(wait); }; wait();
