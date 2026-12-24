// One car at full detail: the player's and the showroom's.
import { Stance, stanceOf } from './stance';
import { isCop, slipOf } from './slips';
import { bulge } from './bulge';
import * as THREE from 'three/webgpu';
import { float, texture, uniform, uniformArray, vec4 } from 'three/tsl';
import { by } from '../core/quality';
import { Body, CarInfo, GROW, assemble, carFiles, carIndex, carMeshes, carTexture, dropTexture, holdTexture, wheelParts } from './carData';
import { Live, carMaterial, dropLamps, lampColours, lampMap } from './carMaterial';
import { FIT, LIVERY_PAINT, drawLivery, drawn } from './liveries';
import { policeGear, roofHeight, wearsBar, wearsPush } from './policeGear';
import { LAMPS } from './lampArt';
import { wearsWide, wideBody, widen } from './wideBody';
import { RIM_OF, Rim, inboard, loadRim, rimUrl, withRim } from './carRims';
import { ownPlate } from './plates';

/** Paint colours that are flat (white, black, yellow, red...) keep less metal; greys, blues, greens and the rest are metallic. */
export function paintMetal(hex: number) { const c = new THREE.Color(hex), h = { h: 0, s: 0, l: 0 }; c.getHSL(h); const l = 0.21 * c.r + 0.72 * c.g + 0.07 * c.b; return l > 0.6 ? 0.12 : l < 0.012 ? 0.35 : h.s > 0.85 && (h.h < 0.03 || (h.h > 0.08 && h.h < 0.18)) ? 0.35 : 0.85; }

export class CarModel3 {
  readonly root = new THREE.Group();
  readonly info: CarInfo;
  readonly paint = uniform(new THREE.Color(1, 1, 1)); readonly metal = uniform(0.8); readonly liveryOn = uniform(0);
  readonly front = uniform(new THREE.Vector4(0, 0, 0, 0)); readonly rear = uniform(new THREE.Vector4(0, 0, 0, 0)); readonly damage = uniform(0); readonly phase = uniform(0); readonly heat = uniform(0); readonly lampColour = new THREE.Color(1, 1, 1);
  private pivots: THREE.Vector4[]; private steers: THREE.Vector4[];
  private liveryTex: THREE.CanvasTexture; private canvas: HTMLCanvasElement | null = null; readonly triangles: number;
  /** a pink-slip car's lean, toe and height: for the eye alone */ private stance: Stance | null; private drop = 0; private half = 0.12;
  readonly meshes: THREE.Mesh[] = []; private plateTex: THREE.CanvasTexture;
  /** the player's cars keep their number for the whole visit */
  private static seed = Math.floor(Math.random() * 1e6); static plateSeed = (m: string) => CarModel3.seed + [...m].reduce((s, c) => s * 31 + c.charCodeAt(0), 7) % 9973;
  /** The wheels a car wears that are not its own: the garage's choice, or a rival's. */
  private static rimOf = (model: Body, livery: string, wheels: string) => wheels || (wearsWide(livery, model) ? RIM_OF[livery] ?? slipOf(livery)?.rim : undefined);
  /** All files load() will ask for (carStore.ahead). */
  static async files(model: Body, livery: string, wheels = ''): Promise<string[]> { const r = CarModel3.rimOf(model, livery, wheels); return [...(await carFiles(model)), ...(r ? [rimUrl(r)] : [])]; }
  static async load(model: Body, paint: number, livery: string, wheels = ''): Promise<CarModel3> {
    const info = (await carIndex())[model], own = CarModel3.rimOf(model, livery, wheels), pics = [`${model}.webp`, ...(model === 'a3rally' ? ['a3rally.paint.webp'] : [])]; pics.forEach(holdTexture);
    try { const [m, atlas, ptex, rim] = await Promise.all([carMeshes(model, 0), carTexture(pics[0]), pics[1] ? carTexture(pics[1]) : null, own ? loadRim(own, true) : null]), c = new CarModel3(model, info, m, atlas, ptex, paint, livery, rim); c.pics = pics; return c; }
    catch (e) { pics.forEach(dropTexture); throw e; }
  }
  /** its pictures: given back with the car, so that a walk through all cars does not fill a phone's memory */ private pics: string[] = [];
  private constructor(readonly model: Body, info: CarInfo, m: Awaited<ReturnType<typeof carMeshes>>, atlas: THREE.Texture, ptex: THREE.Texture | null, paint: number, livery: string, rim: Rim | null = null) {
    const kit = wearsWide(livery, model) && info.wide ? wideBody(model, info, info.lod0.q * GROW, 0, m.wheel, info.lod0.q) : null; if (kit) { const q = info.lod0.q, src = m as Record<string, any>, out: Record<string, any> = {}; for (const k of ['paint', 'paintL', 'paintR', 'solid', 'solidL', 'solidR', 'liningL', 'liningR', 'panelL', 'panelR', 'glass', 'glassL', 'glassR']) if (src[k]) out[k] = bulge(src[k], q, kit.field); m = { ...m, ...out, wheel: widen(m.wheel, kit.tyre), ...(m.wheelR ? { wheelR: widen(m.wheelR, kit.tyre) } : {}) }; info = { ...info, pivots: info.pivots.map((p, i) => [Math.sign(p[0]) * kit.track[i >> 1], p[1], p[2]]) }; }
    if (rim) { const q = info.lod0.q, F = withRim(m.wheel, q, rim, model === 'rsq8'), B = m.wheelR ? withRim(m.wheelR, q, rim, model === 'rsq8') : F; m = { ...m, wheel: F.wheel, ...(m.wheelR ? { wheelR: B.wheel } : {}), calF: inboard(m.calF, F.brake, q)!, calR: inboard(m.calR, B.brake, q)! }; }
    this.info = info; const P = info.pivots; this.stance = stanceOf(livery); this.half = (info.tyreW / 2) * (kit?.tyre ?? 1) * 0.86;
    this.pivots = Array.from({ length: 15 }, (_, i) => { const p = i && i < 9 ? P[(i - 1) % 4] : [0, 0, 0]; return new THREE.Vector4(p[0], p[1], p[2], 0); }); this.steers = this.pivots.map(() => new THREE.Vector4(1, 0, 1, 0));
    this.plateTex = ownPlate(CarModel3.plateSeed(model), livery);
    const uP: any = uniformArray(this.pivots as any, 'vec4'), uS: any = uniformArray(this.steers as any, 'vec4');
    const size = drawn(livery) ? by(1024, 2048) : 4; this.canvas = document.createElement('canvas'); this.canvas.width = this.canvas.height = size; this.canvas.getContext('2d'); this.liveryTex = new THREE.CanvasTexture(this.canvas); this.liveryTex.flipY = false; this.liveryTex.colorSpace = THREE.SRGBColorSpace; this.liveryTex.anisotropy = 8;
    const art = LAMPS[model], live: Live = {
      part: (i) => { const s: any = uS.element(i); return { pivot: uP.element(i).xyz, steer: s.xy, spin: s.zw, ...(this.stance ? { camber: uP.element(i).w } : {}) }; }, paint: this.paint, metal: this.metal, livery: (uv, dx, dy) => (texture as any)(this.liveryTex, uv).grad(dx, dy), liveryOn: this.liveryOn,
      front: this.front, rear: this.rear, damage: this.damage, phase: this.phase, plate: (uv) => (texture as any)(this.plateTex, uv), q: float(info.lod0.q * GROW),
    };
    const o = { live, atlas, paintTex: ptex, lamps: (this.lampPic = lampMap(model, by(640, 1024))), colours: art ? lampColours(art).map((c) => uniform(c)) : [], near: true, radius: float(info.radius), heat: this.heat, crystal: model === 'bmw' }; if (art) this.lampColour.setRGB(...art.low);
    const add = (g: THREE.BufferGeometry, slot: 'paint' | 'solid' | 'glass', order: number) => { const mesh = new THREE.Mesh(g, carMaterial(slot, o)); mesh.castShadow = slot !== 'glass'; mesh.receiveShadow = true; mesh.renderOrder = order; mesh.userData.car = true; this.root.add(mesh); this.meshes.push(mesh); };
    const q = info.lod0.q * GROW, bar = wearsBar(livery) || (isCop(livery) && !info.flash), push = wearsPush(livery, model), gear = bar || push ? policeGear(model, info, q, Math.max(...[m.paint, m.solid, m.glass].map((x) => (x ? roofHeight(x, info.lod0.q, FIT[model].roof[0] + 0.42) : 0))), { bar, push }) : null;
    add(assemble([{ m: gear?.mesh, part: 0, own: true }, { m: kit?.solid, part: 0, own: true }, { m: m.solid, part: 0 }, { m: m.solidL, part: 9 }, { m: m.solidR, part: 10 }, { m: m.liningL, part: 11 }, { m: m.liningR, part: 12 }, { m: m.panelL, part: 13 }, { m: m.panelR, part: 14 }, ...(m.wheel ? wheelParts(m.wheel, m.calF, m.calR, m.wheelR) : [])], info.lod0, info), 'solid', 1); add(assemble([{ m: m.paint, part: 0 }, { m: kit?.paint, part: 0, own: true }, { m: m.paintL, part: 9 }, { m: m.paintR, part: 10 }], info.lod0, info), 'paint', 2); if (m.glass) add(assemble([{ m: m.glass, part: 0 }, { m: m.glassL, part: 9 }, { m: m.glassR, part: 10 }], info.lod0, info), 'glass', 1000);
    this.triangles = this.meshes.reduce((s, x) => s + x.geometry.index!.count / 3, 0); this.setPaint(paint, livery); this.low(true); this.doors(0, 0); void vec4;
  }
  setPaint(hex: number, livery: string) {
    const p = LIVERY_PAINT[livery] ?? hex; this.paint.value.setHex(p); const c = this.paint.value; for (const k of ['r', 'g', 'b'] as const) c[k] = Math.min(0.8, Math.max(0.006, c[k])); this.metal.value = this.model === 'a3rally' ? 0.05 : paintMetal(p);
    this.liveryOn.value = drawn(livery) && !(this.model === 'a3rally') ? 1 : 0; const S = drawn(livery) ? by(1024, 2048) : 4, cv = this.canvas!; if (cv.width !== S) { cv.width = cv.height = S; this.liveryTex.dispose(); }
    if (drawn(livery)) drawLivery(cv.getContext('2d')!, livery, FIT[this.model], 0, 0, S); this.liveryTex.needsUpdate = true;
  }
  /** steer: radians, + right; spin: radians, + forwards, per wheel; lift: suspension per wheel (metres up from rest). */
  wheels(steer: number, spin: ArrayLike<number>, lift?: ArrayLike<number>) {
    const S = this.stance;
    for (let i = 1; i < 9; i++) { const w = (i - 1) % 4, side = w % 2 ? 1 : -1, ax = w >> 1, s = (w < 2 ? -steer : 0) + (S ? side * S.toe[ax] : 0), a = i < 5 ? -spin[w] : 0; this.steers[i].set(Math.cos(s), Math.sin(s), Math.cos(a), Math.sin(a)); this.pivots[i].y = this.info.pivots[w][1] + (lift ? lift[w] : 0); if (S) { const c = S.camber[ax], t = Math.abs(c); this.pivots[i].w = -side * c; this.pivots[i].y += this.drop + this.half * Math.sin(t) - this.info.radius * (1 - Math.cos(t)); } }
  }
  /** Down on its springs, or (seen from the driver's seat, where the cabin's own model stands in) as it was built. */
  low(on: boolean) { const d = on && this.stance ? this.stance.drop : 0; if (d === this.drop) return; this.drop = d; for (const m of this.meshes) m.position.y = -d; }
  /** Rear doors, 0 shut .. 1 wide open. Shut, a door shows what lines the cabin there (parts 11 12); open, its panel (13 14). */
  doors(left: number, right: number) {
    const H = this.info.hinge; if (!H) return; [left, right].forEach((o, k) => { const a = (k ? 1 : -1) * o * 1.12, c = Math.cos(a), s = Math.sin(a), h = H[k]; this.steers[9 + k].set(c, s, 1, 0); this.pivots[9 + k].set(h[0] - (h[0] * c + h[2] * s), 0, h[2] - (h[2] * c - h[0] * s), 0); const open = o > 0.02; this.steers[11 + k].set(open ? 0 : 1, 0, 1, 0); this.steers[13 + k].copy(this.steers[9 + k]).multiplyScalar(open ? 1 : 0); this.pivots[13 + k].copy(this.pivots[9 + k]); });
  }
  private lampPic: THREE.Texture | null = null;
  dispose() { dropLamps(this.lampPic); this.pics.forEach(dropTexture); this.pics = []; for (const m of this.meshes) { m.geometry.dispose(); (m.material as THREE.Material).dispose(); } this.liveryTex.dispose(); this.plateTex.dispose(); this.root.removeFromParent(); }
}
