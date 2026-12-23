// Memory. A phone ends the page's GPU process when the whole city arrives in one frame, and keeps every array twice (here and there).
// So: what never changes goes up piece by piece behind the loading screen, and the page's own copy is let go right after.
import * as THREE from 'three/webgpu';
import { LITE } from '../core/quality';
import { simulator, squeezer } from './squeeze';

/** The picture's pixels are dropped once the GPU has them (its size stays known). For textures that are uploaded once and share their picture with no other. */
export function once<T extends THREE.Texture>(t: T): T {
  t.onUpdate = () => {
    const i = t.image as any; if (!i || i.gone) return; t.onUpdate = null as any;
    // three still reads the size of a picture, never its pixels again, as long as the version stays
    t.source.data = { width: i.width, height: i.height, depth: i.depth, data: null, gone: true } as any; if (typeof i.close === 'function') i.close();
  };
  return t;
}
/** The GPU's side of three, for those who write into a buffer whose copy here is gone. */
export const gpu: { backend: any } = { backend: null };
const small = new Map<THREE.Texture, boolean>();   // those not on the GPU yet
/** This picture never changes: on a phone it is kept as ASTC, a quarter of the size (render/squeeze). alpha: its fourth channel is used. Call it before the first use. */
export function squash<T extends THREE.Texture>(t: T, alpha: boolean): T { if (LITE) small.set(t, alpha); return t; }
/** Teaches the renderer both savings: squash(), and a shadow map without a colour picture of four bytes nobody looks at. ?squash=sim|off for tests. */
export async function thrift(renderer: THREE.WebGPURenderer): Promise<void> {
  gpu.backend = renderer.backend; if (!LITE) return;
  const T = (renderer as any)._textures, B = renderer.backend as any, how = new URLSearchParams(location.search).get('squash'), Q = how === 'off' ? null : how === 'sim' ? simulator(B.device) : await squeezer(B.device), up = T.updateTexture, rt = T.updateRenderTarget;
  if (Q) T.updateTexture = function (t: THREE.Texture, o?: object) {
    const g = up.call(this, t, o), alpha = small.get(t); if (alpha === undefined || t.version === 0) return g;
    const d = B.get(t); if (!d.texture || T.get(t).isDefaultTexture !== false) return g; small.delete(t); const s = Q(d.texture, alpha); if (s) d.texture = s; return g;
  };
  T.updateRenderTarget = function (r: THREE.RenderTarget, l?: number) { if (r.texture.name === 'ShadowMap' && r.texture.format === THREE.RGBAFormat) r.texture.format = THREE.RedFormat; return rt.call(this, r, l); };
}
/** Uploads the still geometry under root, some 8 MB at a time, and frees the page's copy of the large arrays. Nothing may read or change them afterwards. */
export async function settle(renderer: THREE.WebGPURenderer, root: THREE.Object3D, progress: (p: number) => void = () => {}): Promise<void> {
  const A = (renderer as any)._attributes, queue = (renderer.backend as any).device.queue, jobs = new Map<THREE.BufferAttribute, number>();
  root.traverse((o) => {
    const g = (o as THREE.Mesh).geometry; if (!g || !(o as any).isMesh) return;
    const still = (a: any) => a && a.isBufferAttribute && !a.isInstancedBufferAttribute && !a.isStorageBufferAttribute && a.usage === THREE.StaticDrawUsage && a.array.byteLength > 60000;
    if (!g.boundingSphere && g.attributes.position) g.computeBoundingSphere();
    for (const a of Object.values(g.attributes)) if (still(a)) jobs.set(a as THREE.BufferAttribute, 1); if (still(g.index)) jobs.set(g.index!, 2);   // 1 vertices, 2 index: three's own numbers
  });
  // the pictures one by one: the large original of each is really gone before the next comes
  for (const t of [...small.keys()]) if (t.version > 0) { renderer.initTexture(t); await queue.onSubmittedWorkDone(); }
  let sum = 0, n = 0;
  for (const [a, kind] of jobs) {
    A.update(a, kind); sum += a.array.byteLength; const C = a.array.constructor as any; (a as any).array = new C(0); progress(++n / jobs.size);
    if (sum > 8e6) { sum = 0; await queue.onSubmittedWorkDone(); await new Promise((r) => setTimeout(r)); }
  }
}
