// dev/city.html: the city under the game's renderer, with a free camera.
// window.view(x,y,z, lookx,looky,lookz), at(x,z,heading[,up,back,pitch]) at ground level, setNight, setWet, tier, info, perf.
import * as THREE from 'three/webgpu';
import './devData';
import { View, Pixels, makeRenderer } from '../render/view';
import { Sky } from '../render/sky';
import { loadFieldData } from '../render/loadFields';
import { U } from '../render/kit';
import { City } from './city';

const t0 = performance.now(), renderer = await makeRenderer(document.body), W = window as any;
const [data, sky, city] = await Promise.all([loadFieldData(), Sky.load(), City.load()]);
// the buildings modelled one by one (another part of the game) stand where the city leaves a gap
const marks = city.marks; if (marks) marks.patchRoofs(data as any, await fetch('/city/landmarks/outlines.json').then((r) => r.json()));
W.__loadMs = performance.now() - t0;
const view = new View(renderer, data, sky), px = new Pixels(), q = city.query; view.scene.add(city.root);
const eye = new THREE.Vector3(), aim = new THREE.Vector3(), dir = new THREE.Vector3(), focus = { x: 0, y: 0, z: 0 }; let cpu = 0;
const at = (x: number, z: number, h: number, up = 1.7, back = 0, pitch = 0) => {
  const s = Math.sin(h), c = -Math.cos(h), y = q.height(x - s * back, z - c * back) + up; eye.set(x - s * back, y, z - c * back);
  aim.set(x + s * 60, y + (q.height(x + s * 60, z + c * 60) - q.height(x, z)) * 0.7 + pitch * 60, z + c * 60);
};
/** window.still = true: the clock stands (wind, lamps), so that two pictures can be compared. */
const frame = (dt = 1 / 60) => {
  if (W.still) U.time.value = 100 - dt;
  const [w, h] = px.size(); view.resize(w, h); const c = view.camera; c.position.copy(eye); c.lookAt(aim); c.updateMatrixWorld(); c.getWorldDirection(dir);
  focus.x = eye.x + dir.x * 7; focus.z = eye.z + dir.z * 7; focus.y = q.height(focus.x, focus.z);
  const t = performance.now(); city.update(dt, c, focus); cpu = cpu * 0.95 + (performance.now() - t) * 0.05; view.render(dt, focus, Math.atan2(dir.x, -dir.z), null);
};
at(-1545, 200, 0); view.setTier('day');
const loop = () => frame(); renderer.setAnimationLoop(loop);
Object.assign(W, { poi: (i: number, dist = 22, up = 1.8, side = 0) => { const p = q.pois[i], s = Math.sin(p.heading), c = -Math.cos(p.heading); eye.set(p.x + s * dist - c * side, 0, p.z + c * dist + s * side); eye.y = q.height(eye.x, eye.z) + up; aim.set(p.x, p.y + 2.2, p.z); return p.kind + ' ' + p.name; },
  city, view3: view, renderer, U, THREE, at, tier: (t: any) => view.setTier(t), view: (x: number, y: number, z: number, lx: number, ly: number, lz: number) => { eye.set(x, y, z); aim.set(lx, ly, lz); },
  setNight: (n: number) => { view.setTier(n > 0.5 ? 'midnight' : 'day'); U.night.value = n; W.setWet(0); }, setWet: (w: number, rain = 0) => { U.wet.value = w; U.rain.value = rain; view.mood = { ...view.mood, wet: w, rain }; },
  info: () => { const i = renderer.info as any; return { calls: i.render.drawCalls, tris: i.render.triangles, geometries: i.memory.geometries, textures: i.memory.textures, mb: +((i.memory.texturesSize ?? 0) / 1e6).toFixed(1), cityCpuMs: +cpu.toFixed(3), loadMs: Math.round(W.__loadMs) }; },
  perf: async (n = 24) => {
    renderer.setAnimationLoop(null); const g: number[] = [], c: number[] = [];
    for (let i = 0; i < n; i++) { const t = performance.now(); frame(); c.push(performance.now() - t); await (renderer.backend as any).device.queue.onSubmittedWorkDone(); await (renderer as any).resolveTimestampsAsync('render'); g.push((renderer.info.render as any).timestamp); }
    g.sort((a, b) => a - b); c.sort((a, b) => a - b); renderer.setAnimationLoop(loop); return { gpu: +g[n >> 2].toFixed(2), cpu: +c[n >> 1].toFixed(2), size: px.size() };
  },
});
let n = 0; const wait = () => { if (++n > 20) W.__ready = true; else requestAnimationFrame(wait); }; wait();
