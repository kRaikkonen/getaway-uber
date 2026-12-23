// One car at full detail: the player's and the showroom's.
import * as THREE from 'three/webgpu';
import { float, texture, uniform, uniformArray, vec4 } from 'three/tsl';
import { by } from '../core/quality';
import { Body, CarInfo, GROW, assemble, carIndex, carMeshes, carTexture, wheelParts } from './carData';
import { Live, carMaterial, lampColours, lampMap } from './carMaterial';
import { FIT, LIVERY_PAINT, drawLivery } from './liveries';
import { policeGear, roofHeight, wearsBar, wearsPush } from './policeGear';
import { LAMPS } from './lampArt';

/** Paint colours that are flat (white, black, yellow, red...) keep less metal; greys, blues, greens and the rest are metallic. */
export function paintMetal(hex: number) { const c = new THREE.Color(hex), h = { h: 0, s: 0, l: 0 }; c.getHSL(h); const l = 0.21 * c.r + 0.72 * c.g + 0.07 * c.b; return l > 0.6 ? 0.12 : l < 0.012 ? 0.35 : h.s > 0.85 && (h.h < 0.03 || (h.h > 0.08 && h.h < 0.18)) ? 0.35 : 0.85; }

export class CarModel3 {
  readonly root = new THREE.Group();
  readonly info: CarInfo;
  readonly paint = uniform(new THREE.Color(1, 1, 1)); readonly metal = uniform(0.8); readonly liveryOn = uniform(0);
  readonly front = uniform(new THREE.Vector4(0, 0, 0, 0)); readonly rear = uniform(new THREE.Vector4(0, 0, 0, 0)); readonly damage = uniform(0); readonly phase = uniform(0); readonly heat = uniform(0); readonly lampColour = new THREE.Color(1, 1, 1);
  private pivots: THREE.Vector4[]; private steers: THREE.Vector4[];
  private liveryTex: THREE.CanvasTexture; private canvas: HTMLCanvasElement | null = null; readonly triangles: number;
  readonly meshes: THREE.Mesh[] = [];
  static async load(model: Body, paint: number, livery: string): Promise<CarModel3> {
    const info = (await carIndex())[model], [m, atlas, ptex] = await Promise.all([carMeshes(model, 0), carTexture(`${model}.webp`), model === 'a3rally' ? carTexture('a3rally.paint.webp') : null]);
    return new CarModel3(model, info, m, atlas, ptex, paint, livery);
  }
  private constructor(readonly model: Body, info: CarInfo, m: Awaited<ReturnType<typeof carMeshes>>, atlas: THREE.Texture, ptex: THREE.Texture | null, paint: number, livery: string) {
    this.info = info; const P = info.pivots;
    this.pivots = [0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => { const p = i ? P[(i - 1) % 4] : [0, 0, 0]; return new THREE.Vector4(p[0], p[1], p[2], 0); }); this.steers = this.pivots.map(() => new THREE.Vector4(1, 0, 1, 0));
    const uP: any = uniformArray(this.pivots as any, 'vec4'), uS: any = uniformArray(this.steers as any, 'vec4');
    const size = livery ? by(1024, 2048) : 4; this.canvas = document.createElement('canvas'); this.canvas.width = this.canvas.height = size; this.canvas.getContext('2d'); this.liveryTex = new THREE.CanvasTexture(this.canvas); this.liveryTex.flipY = false; this.liveryTex.colorSpace = THREE.SRGBColorSpace; this.liveryTex.anisotropy = 8;
    const art = LAMPS[model], live: Live = {
      part: (i) => { const s: any = uS.element(i); return { pivot: uP.element(i).xyz, steer: s.xy, spin: s.zw }; }, paint: this.paint, metal: this.metal, livery: (uv) => (texture as any)(this.liveryTex, uv), liveryOn: this.liveryOn,
      front: this.front, rear: this.rear, damage: this.damage, phase: this.phase, q: float(info.lod0.q * GROW),
    };
    const o = { live, atlas, paintTex: ptex, lamps: lampMap(model, by(640, 1024)), colours: art ? lampColours(art).map((c) => uniform(c)) : [], near: true, radius: float(info.radius), heat: this.heat }; if (art) this.lampColour.setRGB(...art.low);
    const add = (g: THREE.BufferGeometry, slot: 'paint' | 'solid' | 'glass', order: number) => { const mesh = new THREE.Mesh(g, carMaterial(slot, o)); mesh.castShadow = slot !== 'glass'; mesh.receiveShadow = true; mesh.renderOrder = order; mesh.userData.car = true; this.root.add(mesh); this.meshes.push(mesh); };
    const q = info.lod0.q * GROW, bar = wearsBar(livery), push = wearsPush(livery, model), gear = bar || push ? policeGear(model, info, q, roofHeight(m.paint, info.lod0.q, FIT[model].roof[0] + 0.42), { bar, push }) : null;
    add(assemble([{ m: gear?.mesh, part: 0, own: true }, { m: m.solid, part: 0 }, ...(m.wheel ? wheelParts(m.wheel, m.calF, m.calR) : [])], info.lod0, info), 'solid', 1); add(assemble([{ m: m.paint, part: 0 }], info.lod0, info), 'paint', 2); if (m.glass) add(assemble([{ m: m.glass, part: 0 }], info.lod0, info), 'glass', 1000);
    this.triangles = this.meshes.reduce((s, x) => s + x.geometry.index!.count / 3, 0); this.setPaint(paint, livery); void vec4;
  }
  setPaint(hex: number, livery: string) {
    const p = LIVERY_PAINT[livery] ?? hex; this.paint.value.setHex(p); const c = this.paint.value; for (const k of ['r', 'g', 'b'] as const) c[k] = Math.min(0.8, Math.max(0.006, c[k])); this.metal.value = this.model === 'a3rally' ? 0.05 : paintMetal(p);
    this.liveryOn.value = livery && !(this.model === 'a3rally') ? 1 : 0; const S = livery ? by(1024, 2048) : 4, cv = this.canvas!; if (cv.width !== S) { cv.width = cv.height = S; this.liveryTex.dispose(); }
    if (livery) drawLivery(cv.getContext('2d')!, livery, FIT[this.model], 0, 0, S); this.liveryTex.needsUpdate = true;
  }
  /** steer: radians, + right; spin: radians, + forwards, per wheel; lift: suspension per wheel (metres up from rest). */
  wheels(steer: number, spin: ArrayLike<number>, lift?: ArrayLike<number>) {
    for (let i = 1; i < 9; i++) { const w = (i - 1) % 4, s = w < 2 ? -steer : 0, a = i < 5 ? -spin[w] : 0; this.steers[i].set(Math.cos(s), Math.sin(s), Math.cos(a), Math.sin(a)); this.pivots[i].y = this.info.pivots[w][1] + (lift ? lift[w] : 0); }
  }
  dispose() { for (const m of this.meshes) { m.geometry.dispose(); (m.material as THREE.Material).dispose(); } this.liveryTex.dispose(); this.root.removeFromParent(); }
}
