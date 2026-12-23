// Dev: the real city under the real renderer, no game. cam(x, above ground, z, heading, pitch), setTier(t), perf().
import * as THREE from 'three/webgpu';
import { View, Pixels, makeRenderer } from './view'; import { Sky } from './sky'; import { loadFieldData } from './loadFields'; import { City } from '../city/city'; import { U, light, glow } from './kit'; import { LOOK } from './screen'; import { SKY } from './sky'; import { LAMP, BEAM } from './fields';
const renderer = await makeRenderer(document.body), [sky, f, city] = await Promise.all([Sky.load(), loadFieldData(), City.load(() => {})]);
const view = new View(renderer, f, sky), px = new Pixels(); view.scene.add(city.root);
const s = { x: -1300, y: 1.6, z: 330, h: Math.PI / 2, p: 0, cops: false };
const frame = (dt = 1 / 60) => {
  const [w, h] = px.size(); view.resize(w, h); const g = city.query.height(s.x, s.z), c = view.camera; c.position.set(s.x, g + s.y, s.z); c.rotation.set(s.p, -s.h, 0, 'YXZ'); c.updateMatrixWorld();
  if (U.night.value > 0) { const dx = Math.sin(s.h), dz = -Math.cos(s.h); for (const k of [-0.6, 0.6]) light(s.x + dx * 3 - dz * k, g + 0.7, s.z + dz * 3 + dx * k, 1, 0.95, 0.85, 55, dx, dz, 0.86);
    if (s.cops) { const on = Math.floor(U.time.value as number * 6) % 2, q = on ? [0.1, 0.25, 3] : [3, 0.08, 0.05], x = s.x + dx * 22 - dz * 3, z = s.z + dz * 22 + dx * 3, y = city.query.height(x, z) + 1.6; light(x, y, z, q[0], q[1], q[2], 40); glow(x, y, z, q[0] * 3, q[1] * 3, q[2] * 3, 1.5); } }
  const focus = { x: s.x, y: g, z: s.z }; city.update(dt, c, focus); view.render(dt, focus, s.h, null);
};
renderer.setAnimationLoop(() => frame()); view.setTier('day');
Object.assign(window as any, { view, city, U, LOOK, SKY, LAMP, BEAM, THREE, renderer, setTier: (t: any) => view.setTier(t), cam: (x: number, y: number, z: number, deg: number, pitch = 0, cops = false) => Object.assign(s, { x, y, z, h: (deg * Math.PI) / 180, p: (pitch * Math.PI) / 180, cops }),
  perf: async (n = 20) => { renderer.setAnimationLoop(null); const g: number[] = [], c: number[] = []; for (let i = 0; i < n; i++) { const t = performance.now(); frame(); c.push(performance.now() - t); await (renderer.backend as any).device.queue.onSubmittedWorkDone(); await (renderer as any).resolveTimestampsAsync('render'); g.push((renderer.info.render as any).timestamp); } g.sort((a, b) => a - b); c.sort((a, b) => a - b); const i = renderer.info.render as any; renderer.setAnimationLoop(() => frame()); return { gpu: +g[n >> 2].toFixed(2), cpu: +c[n >> 1].toFixed(2), calls: i.drawCalls, tris: i.triangles, size: px.size() }; } });
setTimeout(() => ((window as any).__ready = true), 2500);
