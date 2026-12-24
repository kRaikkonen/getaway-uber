// The player's own car from inside, for the driver view: the rally game's full model (public/cars) with its cabin, instruments, steering
// wheel and gloved hands, wipers and the rain on the windscreen. Loaded when the view is first asked for, behind the view before it, and
// shown once its textures are there and its shaders are made. The baked car (carModel) stays in the world: its paint is
// seen, the rest of it only casts its shadow.
import { MORE } from '../more';
import { mirrorGlass } from '../bmwMirror';
import * as THREE from 'three/webgpu';
import { float, max, screenUV, select, texture, uniform, vec2, vec4 } from 'three/tsl';
import { CAR_DIR, type CarModel, type PlayerVehicle } from '../../core/types';
import { LITE } from '../../core/quality';
import type { View } from '../../render/view';
import type { CarsView } from '../carsView';
import { dropCarTextures, fetchAhead, fetched, loadCar, releaseModel, texturesReady, type LoadedCar } from './carModel';
import { CarVisual } from './carVisual';
import { buildAltimaCabin } from './altimaCabin';
import { Gauges, dimmer } from './gauges';
import { Driver, SteeringWheel } from './driver';
import { Wipers } from './wipers';
import { setCabinRotation, updateScreens } from './cabinMaterials';
import { CabinGlass, lightCabin, setCabin } from './cabinLight';

const v2: any = vec2, v4: any = vec4, V = THREE.Vector3;
/** How much brighter the cabin's own light is than what falls on its surfaces through the scene's sky and lamps. */
const GAIN = 2.2;

/** The drivers' eyes in the Unity car frame, from the prefabs or from seat and steering wheel; tools/vehicle/cabin_slim.mjs looks from there. */
const EYES: Record<string, [number, number, number]> = { A3SP3: [-0.3427, 1.0347, -0.1974], S3: [-0.3523, 1.1465, -0.077], BMW325i: [-0.3745, 1.095, -0.0819], Mazda3: [-0.37, 1.1811, -0.1791], Impreza: [-0.3702, 1.118, 0.0165], M5: [-0.385, 1.2, -0.02], A7L: [-0.375, 1.165, -0.03], S4: [-0.3505, 1.1813, -0.2107], Altima: [-0.3658, 1.1887, -0.2562] };
const driverEye = (m: LoadedCar): THREE.Vector3 => { const a = EYES[m.name] ?? MORE[m.name].eye; return new V(a[0], a[1], -a[2]); };

/** The painted body is not taken from this model: the baked car's own paint (carMaterial: pigment, flakes, lacquer, livery, scuffs) is
 *  drawn in its place, so bonnet and mirrors look from the seat as the car does from outside. */
function dropPaint(root: THREE.Object3D) {
  const out: THREE.Mesh[] = []; root.traverse((o) => { const m = (o as THREE.Mesh).material as any; if (m?.isMeshPhysicalMaterial && m.clearcoat > 0.9 && m.roughness <= 0.5 && !/paint__63/i.test(m.name)) out.push(o as THREE.Mesh); });
  // where a model has no lining (BMW, Mazda3) the shell's back is what one sees of roof and pillars: kept, matt and dark, that side only
  for (const o of out) { const m = o.material as any; if (m.side === THREE.DoubleSide || m.userData.lining) { m.userData.lining = true; m.side = THREE.DoubleSide; m.color.setRGB(0.035, 0.034, 0.033); m.metalness = m.clearcoat = 0; m.roughness = 0.9; inwards(o); } else { o.removeFromParent(); o.geometry.dispose(); } }
}

/** The lining lies a little inside the paint, which is drawn over it wherever there is any. */
function inwards(o: THREE.Mesh) {
  const g = (o.geometry = o.geometry.clone()), p = g.getAttribute('position'), n = g.getAttribute('normal'), s = 0.0025 / Math.max(1e-6, o.getWorldScale(new THREE.Vector3()).x); if (!n) return; const a = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { a[i * 3] = p.getX(i) - n.getX(i) * s; a[i * 3 + 1] = p.getY(i) - n.getY(i) * s; a[i * 3 + 2] = p.getZ(i) - n.getZ(i) * s; } g.setAttribute('position', new THREE.BufferAttribute(a, 3));
}
/** The 328's model has mirror housings without glass. */
function bmwMirrors(root: THREE.Object3D) {
  const m = new THREE.MeshStandardMaterial({ color: 0xc4c8cc, metalness: 1, roughness: 0.04 }); m.name = 'mirror_glass';
  for (const s of [-1, 1]) { const q = mirrorGlass(s), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(q.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q.nrm, 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array((q.pos.length / 3) * 2), 2)); g.setIndex(new THREE.BufferAttribute(q.idx, 1)); root.add(new THREE.Mesh(g, m)); }
}

/** One loaded car. */
interface Cabin { dir: string; visual: CarVisual; wipers: Wipers; driver: Driver; gauges: Gauges; glass: CabinGlass; eye: THREE.Vector3; draws: number }

export class Cockpit {
  /** made and ready to be looked out of; what the camera needs of it */
  get eye(): THREE.Vector3 | null { return this.now && this.ready === this.key ? this.now.eye : null; }
  private now: Cabin | null = null; private ready = ''; private key = ''; private busy = false; private inside = false; private fresh = 0;
  private wheel = new SteeringWheel(); private q = new THREE.Quaternion(); private e = new THREE.Euler(); private m = new THREE.Matrix4(); private p = new V(); private vel = new V();
  // the light at the driver's head, drawn once a frame: one pixel for the cabin, one for the drops on the glass (they mirror the sky; of the
  // lamps' light only a little)
  private lamp = new THREE.RenderTarget(2, 1, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); private head = uniform(new V()); private probe: THREE.QuadMesh; private light: any; private sky: any;
  constructor(private view: View, private cars: CarsView) {
    const m = new THREE.NodeMaterial(); m.depthTest = m.depthWrite = false; m.fog = false; const all: any = (view.lighting as any).floating(this.head).toVar(), lamps: any = (view.fields as any).flux(this.head, float(1.1)).mul(0.05); m.fragmentNode = v4(select((screenUV as any).x.lessThan(0.5), all, max(all.sub(lamps.mul(0.75)), all.mul(0.2))), 1); this.probe = new THREE.QuadMesh(m);
    this.light = (texture as any)(this.lamp.texture, v2(0.25, 0.5)).level(0).xyz; this.sky = (texture as any)(this.lamp.texture, v2(0.75, 0.5)).level(0).xyz;
    view.lighting.sun.shadow.camera.layers.enable(1);     // what is there for its shadow only (hideBaked)
  }

  /** Every frame, before the camera is placed: on: the driver view is chosen. */
  want(on: boolean, model: CarModel) {
    const key = CAR_DIR[model]; if (!on || key !== this.key) this.failed = false;       // choosing the view again tries again
    this.key = key; if (this.now && this.now.dir !== this.key && !this.busy) this.drop();
    if (on && !this.now && !this.busy && !this.failed) { this.busy = true; this.stage = 0; void this.load(this.key).catch((e) => { console.error('[cockpit]', e); this.failed = true; }).finally(() => { this.busy = false; }); }
  }
  /** the last attempt came to nothing */ failed = false; private stage = 0;
  /** 0..1: how far the cabin of the car asked for is; most of it is the download. */
  get progress(): number { return this.eye ? 1 : this.stage ? 0.7 + 0.1 * this.stage : 0.7 * fetched(this.key); }
  /** Only its files, while the car stands in the garage. */
  ahead(model: CarModel) { if (this.now?.dir !== CAR_DIR[model]) fetchAhead(CAR_DIR[model]); }
  private async load(dir: string) {
    const model = await loadCar(dir); this.stage = 1; const visual = new CarVisual(model), view = this.view, S = view.screen;
    const wipers = new Wipers(model, visual, (texture as any)(S.lightTexture), (texture as any)(S.depthTexture), this.sky); visual.root.add(wipers.root); dropPaint(visual.root);
    const driver = await Driver.load(model); visual.root.add(driver.root); if (dir === 'Altima') buildAltimaCabin(visual); if (dir === 'BMW325i') bmwMirrors(visual.root);
    const gauges = new Gauges(model, visual, this.redline, this.mph); visual.root.add(gauges.root); visual.merge();
    lightCabin(visual.root, new Set(), this.light.mul(GAIN));
    const now: Cabin = { dir, visual, wipers, driver, gauges, glass: new CabinGlass(visual.root, new Set()), eye: driverEye(model), draws: 0 };
    visual.root.traverse((o) => { const x = o as THREE.Mesh; if (x.isMesh) { x.castShadow = false; now.draws++; } }); releaseModel(model); await texturesReady(); this.stage = 2;
    // its shaders, off the picture; the same targets and the same scene around it as when it is drawn
    gauges.root.visible = driver.root.visible = true; const r = view.renderer as any, cam = view.camera; visual.root.matrix.identity(); visual.root.updateMatrixWorld(true);
    const list: THREE.Object3D[] = []; visual.root.traverse((o) => { if ((o as THREE.Mesh).isMesh) { list.push(o); (o as any)._cull = o.frustumCulled; o.frustumCulled = false; } });
    const into = (rt: THREE.RenderTarget, root: THREE.Object3D, scene: THREE.Scene | null) => { const was = r.getRenderTarget(); r.setRenderTarget(rt); const p = r.compileAsync(root, cam, scene); r.setRenderTarget(was); return p as Promise<void>; };
    await into(S.scene, visual.root, view.scene); for (const o of list) o.frustumCulled = (o as any)._cull;
    if (wipers.glass) { S.glassScene.add(wipers.glass); wipers.glass.visible = true; await into(S.sheetTarget(), S.glassScene, null); wipers.warm(r); wipers.glass.visible = false; }
    if (this.key !== dir) { this.now = now; this.drop(); return; }
    visual.root.visible = false; view.scene.add(visual.root); this.now = now; this.ready = dir; this.inside = false; this.fresh = 0; if (LITE) this.forget(visual.root);   // what compileAsync has sent up
  }
  redline = 6500; mph = false;
  private drop() {
    const c = this.now; if (!c) return; this.now = null; this.ready = ''; if (this.inside) this.bakedLayer(false); this.inside = false; this.view.screen.glassOn.value = 0;
    if (c.wipers.glass) this.view.screen.glassScene.remove(c.wipers.glass); c.wipers.dispose(); const mats = new Set<THREE.Material>(); c.visual.root.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material; if (m && m.name !== 'DriverCloth') mats.add(m); }); c.driver.root.removeFromParent(); c.visual.root.removeFromParent(); c.visual.dispose(); for (const m of mats) { for (const v of Object.values(m) as any[]) { if (v?.isCanvasTexture) v.dispose(); else if (v?.isNode) v.traverse((n: any) => { if (n.isTextureNode && n.value?.isCanvasTexture) n.value.dispose(); }); } m.dispose(); }   // with the dials painted for it dropCarTextures(c.dir);
  }
  /** To the garage: the pane and the cabin off; on phones the full car goes. */
  leave() { if (this.inside) { this.inside = false; this.bakedLayer(false); if (this.now) this.now.visual.root.visible = false; } this.view.screen.glassOn.value = 0; if (LITE && !this.busy) this.drop(); }
  private bakedLayer(shadowOnly: boolean) { this.cars.player?.low(!shadowOnly); for (const m of this.cars.player?.meshes ?? []) m.layers.set(shadowOnly && (m.material as THREE.Material).name !== 'car_paint' ? 1 : 0); }

  /** A lump of puddle water smashes on to the windscreen, on its side, seen from inside (as in the rally game's main.ts). */
  splash(much: number, left: boolean, lump: number) { if (this.inside) this.now?.wipers.splash((left ? 0.12 : 0.58) + 0.3 * Math.random(), 0.16 + 0.5 * Math.random() ** 1.2, 0.12 + 0.17 * much, lump); }
  /** After the camera is placed. */
  update(dt: number, inside: boolean, player: PlayerVehicle, fuel: number, night: number) {
    const c = this.now; this.redline = player.redline; if (!c || this.ready !== this.key) return; if (inside) this.bakedLayer(true); else if (this.inside) this.bakedLayer(false);
    const P = player as PlayerVehicle & { rot?: ArrayLike<number>; wheelAngle?: number; reversing?: boolean }, root = c.visual.root; this.inside = inside; root.visible = inside;
    if (P.rot) this.q.set(P.rot[0], P.rot[1], P.rot[2], P.rot[3]); else this.q.setFromEuler(this.e.set(P.pitch, -P.heading, -P.roll, 'YXZ')); root.matrix.makeRotationFromQuaternion(this.q).setPosition(P.pos.x, P.pos.y, P.pos.z); root.matrixWorldNeedsUpdate = true;
    const a = this.wheel.update(dt, ((P.wheelAngle ?? P.steer * 0.55) * 180) / Math.PI); this.vel.set(P.vel.x, P.vel.y, P.vel.z); setCabin(root.matrix, c.eye, inside); c.glass.update(inside);
    c.wipers.update(dt, inside, this.vel, P.forwardSpeed, this.q, root.matrix); this.view.screen.glassOn.value = inside && c.wipers.glass?.visible ? 1 : 0; if (!inside) return;
    c.visual.setSteering(a); c.driver.update(dt, a, c.eye, true); dimmer.value = night > 0.3 ? 1 : 1.6; setCabinRotation(root.matrix); this.head.value.copy(c.eye).applyMatrix4(root.matrix);
    const kmh = P.speed * 3.6, gear = P.reversing ? 'R' : `D${Math.max(1, P.gear)}`; c.gauges.update(dt, true, kmh, P.rpm, gear, fuel); updateScreens(dt, true, { kmh, rpm: P.rpm, redline: P.redline, gear, mph: this.mph });
  }
  /** Before the picture: the light at the driver's head, the water on the glass. */
  render() {
    const c = this.now; if (!c || !this.inside) return; const r = this.view.renderer, was = r.getRenderTarget(); r.setRenderTarget(this.lamp); this.probe.render(r); r.setRenderTarget(was); c.wipers.render(r);
    if (LITE && ++this.fresh === 30) this.forget(c.visual.root);
  }
  /** Phones: the copies of what the GPU holds go (a tab has about a gigabyte). */
  private forget(root: THREE.Object3D) {
    const be = (this.view.renderer as any).backend; root.traverse((o) => { const g = (o as THREE.Mesh).geometry; if (!g) return; if (!g.boundingSphere) g.computeBoundingSphere(); for (const a of [g.index, ...Object.values(g.attributes)] as any[]) if (a && !a.keepArray && !a.isInterleavedBufferAttribute && a.version === 0 && a.usage === THREE.StaticDrawUsage && a.array.byteLength && be.has(a) && be.get(a).buffer) a.array = new a.array.constructor(0); });
  }
  get draws() { return this.now?.draws ?? 0; } get car() { return this.now; }
}
