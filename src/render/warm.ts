// Every shader before the first drive (a shader made in play holds the picture for a tenth of a second and more): each hidden or
// culled thing of the scene is drawn once behind the loading screen, a few per frame, with the pipelines compiled in parallel.
import * as THREE from 'three/webgpu';
import { U, light } from './kit';
import type { View } from './view';

/** choose: puts what is in view from the camera into the city's index, or nothing of it would be drawn here and all of it be made in the first frame of the first run. */
export async function warmUp(view: View, progress: (p: number) => void, choose: () => void = () => {}) {
  view.camera.position.set(0, 60, 0); view.camera.lookAt(100, 0, 0); view.camera.updateMatrixWorld(true); choose();
  const be = (view.renderer as any).backend, create = be.createRenderPipeline.bind(be), jobs: Promise<void>[] = []; let made = 0;
  be.createRenderPipeline = (ro: any, promises: any) => { if (promises || ro.scene !== view.scene) return create(ro, promises); const n = jobs.length; create(ro, jobs); for (const p of jobs.slice(n)) void p.then(() => { made++; }); };
  // (a mesh drawn in groups may have none in view here, so it does not stand for a plain one of the same material)
  const all: THREE.Mesh[] = [], seen = new Set<string>();
  view.scene.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.material || !m.geometry) return; const ms = Array.isArray(m.material) ? m.material : [m.material];
    const k = ms.map((x) => x.id).join() + (Array.isArray(m.material) ? 'g|' : '|') + Object.keys(m.geometry.attributes).sort().join() + m.receiveShadow + m.castShadow + m.layers.mask + ((m as any).isInstancedMesh ? 'i' : ''); if (seen.has(k)) return; seen.add(k); all.push(m);
  });
  const vis = new Map<THREE.Object3D, [boolean, boolean]>(); view.scene.traverse((o) => { vis.set(o, [o.visible, o.frustumCulled]); });
  const lone = (o: THREE.Object3D) => (o as THREE.Mesh).isMesh && (o as THREE.Mesh).material;
  view.scene.traverse((o) => { if (lone(o)) o.visible = false; else if (!(o as any).isLight) o.visible = true; });
  // the rain's own passes and the mix of two skies, too
  const rain = U.rain.value; U.rain.value = 1; view.lens.warm = true; view.lighting.show(0.5, 1);
  view.warming = true; const per = 4;
  for (let i = 0; i < all.length; i += per) {
    const now = all.slice(i, i + per); for (const m of now) { m.visible = true; m.frustumCulled = false; }
    light(0, 1, 0, 0.1, 0.1, 0.1, 5);   // (the pass of the moving lamps)
    try { view.render(1 / 60, { x: 0, y: 0, z: 0 }, 0, null); } catch (e) { console.warn('[warm]', e); }
    for (const m of now) m.visible = false;
    progress((0.7 * Math.min(i + per, all.length)) / all.length); await new Promise((r) => setTimeout(r));
  }
  const t = performance.now(); while (made < jobs.length && performance.now() - t < 30000) { progress(0.7 + (0.3 * made) / jobs.length); await new Promise((r) => setTimeout(r, 30)); }
  for (const [o, [v, c]] of vis) { o.visible = v; o.frustumCulled = c; }
  U.rain.value = rain; view.lighting.show(0, 1); view.warming = false; view.lightning.clear(); view.lens.warm = false; view.lens.clear(); be.createRenderPipeline = create; await be.device.queue.onSubmittedWorkDone();
}
