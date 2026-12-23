// The player's own car from inside, for the driver view: the rally game's full model (public/cars) with its cabin, instruments, steering
// wheel and gloved hands, wipers and the rain on the windscreen. Loaded when the view is first asked for, behind the view before it, and
// shown once its textures are there and its shaders are made. The baked car (carModel) stays in the world: its paint is
// seen, the rest of it only casts its shadow.
import * as THREE from 'three/webgpu';
import { float, max, screenUV, select, texture, uniform, vec2, vec4 } from 'three/tsl';
import { CAR_DIR, type CarModel, type PlayerVehicle } from '../../core/types';
import { LITE } from '../../core/quality';
import type { View } from '../../render/view';
import type { CarsView } from '../carsView';
import { dropCarTextures, loadCar, releaseModel, texturesReady, type LoadedCar } from './carModel';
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

/** The drivers' eyes as the prefabs have them (Unity car frame); the others are found from seat and steering wheel. */
const EYES: Record<string, [number, number, number]> = { A3SP3: [-0.3427, 1.0347, -0.1974], S3: [-0.3523, 1.1465, -0.077], BMW325i: [-0.3745, 1.095, -0.0819], Mazda3: [-0.37, 1.1811, -0.1791], Impreza: [-0.3702, 1.118, 0.0165] };
function driverEye(m: LoadedCar): THREE.Vector3 {
  const box = m.comps.comps['BodyCollider|BoxCollider'], a = EYES[m.name]; if (a) return new V(a[0], a[1], -a[2]);
  let wheel: THREE.Box3 | null = null, left: THREE.Box3 | null = null, right: THREE.Box3 | null = null, named: THREE.Box3 | null = null;
  const merge = (q: THREE.Box3 | null, b: THREE.Box3) => (q ? q.union(b) : b.clone()), v = new V();
  for (const p of m.parts) {
    const n = (p.info.path.split('/').pop() ?? '').toLowerCase(), isWheel = n.includes('steering_wheel') || n.includes('steeringwheel'); if (!isWheel && !n.includes('seat')) continue;
    const b = new THREE.Box3(); for (const g of m.geometries[p.info.mesh] ?? []) { if (!g.boundingBox) g.computeBoundingBox(); b.union(g.boundingBox!.clone().applyMatrix4(p.group.matrix)); } if (b.isEmpty()) continue;
    const u = new THREE.Box3(new V(b.min.x, b.min.y, -b.max.z), new V(b.max.x, b.max.y, -b.min.z));
    if (isWheel) wheel = merge(wheel, u); else { if (u.getCenter(v).x < 0) left = merge(left, u); else right = merge(right, u); if (n.includes('seatl')) named = merge(named, u); }
  }
  const seat = wheel ? (wheel.getCenter(v).x < 0 ? left : right) : (named ?? left); let e = box ? [box.center[0] - 0.21 * box.size[0], box.center[1] + 0.3 * box.size[1], box.center[2] - 0.04 * box.size[2]] : [-0.37, 1.12, -0.25];
  if (wheel) { const c = wheel.getCenter(new V()); e = [c.x, c.y + 0.3, c.z - 0.62]; if (seat) { e[1] = Math.min(e[1], seat.max.y - 0.02); e[2] = Math.max(e[2], seat.min.z + 0.25); } }
  else if (seat) e = [seat.getCenter(v).x, seat.max.y - 0.08, seat.min.z + Math.min(0.3, 0.25 * (seat.max.z - seat.min.z)) + 0.05];
  return new V(e[0], e[1], -e[2]);
}

/** The painted body is not taken from this model: the baked car's own paint (carMaterial: pigment, flakes, lacquer, livery, scuffs) is
 *  drawn in its place, so bonnet and mirrors look from the seat as the car does from outside. */
function dropPaint(root: THREE.Object3D) {
  const out: THREE.Mesh[] = []; root.traverse((o) => { const m = (o as THREE.Mesh).material as any; if (m?.isMeshPhysicalMaterial && m.clearcoat > 0.9 && m.roughness <= 0.5 && !/paint__63/i.test(m.name)) out.push(o as THREE.Mesh); });
  // where a model has no lining (BMW, Mazda3) the shell's back is what one sees of roof and pillars: kept, matt and dark, that side only
  for (const o of out) { const m = o.material as any; if (m.side === THREE.DoubleSide || m.userData.lining) { m.userData.lining = true; m.side = THREE.BackSide; m.color.setRGB(0.035, 0.034, 0.033); m.metalness = m.clearcoat = 0; m.roughness = 0.9; } else { o.removeFromParent(); o.geometry.dispose(); } }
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
    this.key = CAR_DIR[model]; if (this.now && this.now.dir !== this.key && !this.busy) this.drop();
    if (on && !this.now && !this.busy) { this.busy = true; void this.load(this.key).catch((e) => { console.error('[cockpit]', e); this.failed = true; }).finally(() => { this.busy = false; }); }
  }
  failed = false;
  private async load(dir: string) {
    if (this.failed) return; const model = await loadCar(dir), visual = new CarVisual(model), view = this.view, S = view.screen;
    const wipers = new Wipers(model, visual, (texture as any)(S.lightTexture), (texture as any)(S.depthTexture), this.sky); visual.root.add(wipers.root); dropPaint(visual.root);
    const driver = await Driver.load(model); visual.root.add(driver.root); if (dir === 'Altima') buildAltimaCabin(visual);
    const gauges = new Gauges(model, visual, this.redline, this.mph); visual.root.add(gauges.root); visual.merge();
    lightCabin(visual.root, new Set(), this.light.mul(GAIN));
    const now: Cabin = { dir, visual, wipers, driver, gauges, glass: new CabinGlass(visual.root, new Set()), eye: driverEye(model), draws: 0 };
    visual.root.traverse((o) => { const x = o as THREE.Mesh; if (x.isMesh) { x.castShadow = false; now.draws++; } }); releaseModel(model); await texturesReady();
    // its shaders, off the picture; the same targets and the same scene around it as when it is drawn
    gauges.root.visible = driver.root.visible = true; const r = view.renderer as any, cam = view.camera; visual.root.matrix.identity(); visual.root.updateMatrixWorld(true);
    const list: THREE.Object3D[] = []; visual.root.traverse((o) => { if ((o as THREE.Mesh).isMesh) { list.push(o); (o as any)._cull = o.frustumCulled; o.frustumCulled = false; } });
    const into = (rt: THREE.RenderTarget, root: THREE.Object3D, scene: THREE.Scene | null) => { const was = r.getRenderTarget(); r.setRenderTarget(rt); const p = r.compileAsync(root, cam, scene); r.setRenderTarget(was); return p as Promise<void>; };
    await into(S.scene, visual.root, view.scene); for (const o of list) o.frustumCulled = (o as any)._cull;
    if (wipers.glass) { S.glassScene.add(wipers.glass); wipers.glass.visible = true; await into(S.sheetTarget(), S.glassScene, null); wipers.warm(r); wipers.glass.visible = false; }
    if (this.key !== dir) { this.now = now; this.drop(); return; }
    visual.root.visible = false; view.scene.add(visual.root); this.now = now; this.ready = dir; this.inside = false; this.fresh = 0;
  }
  redline = 6500; mph = false;
  private drop() {
    const c = this.now; if (!c) return; this.now = null; this.ready = ''; if (this.inside) this.bakedLayer(false); this.inside = false; this.view.screen.glassOn.value = 0;
    if (c.wipers.glass) this.view.screen.glassScene.remove(c.wipers.glass); c.wipers.dispose(); const mats = new Set<THREE.Material>(); c.visual.root.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material; if (m && m.name !== 'DriverCloth') mats.add(m); }); c.driver.root.removeFromParent(); c.visual.root.removeFromParent(); c.visual.dispose(); for (const m of mats) m.dispose(); dropCarTextures(c.dir);
  }
  /** To the garage: the pane and the cabin off; on phones the full car goes. */
  leave() { if (this.inside) { this.inside = false; this.bakedLayer(false); if (this.now) this.now.visual.root.visible = false; } this.view.screen.glassOn.value = 0; if (LITE && !this.busy) this.drop(); }
  private bakedLayer(shadowOnly: boolean) { for (const m of this.cars.player?.meshes ?? []) m.layers.set(shadowOnly && (m.material as THREE.Material).name !== 'car_paint' ? 1 : 0); }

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
    const be = (this.view.renderer as any).backend; root.traverse((o) => { const g = (o as THREE.Mesh).geometry; if (!g) return; for (const a of [g.index, ...Object.values(g.attributes)] as any[]) if (a && !a.keepArray && !a.isInterleavedBufferAttribute && a.version === 0 && a.usage === THREE.StaticDrawUsage && a.array.byteLength && be.has(a) && be.get(a).buffer) a.array = new a.array.constructor(0); });
  }
  get draws() { return this.now?.draws ?? 0; } get car() { return this.now; }
}
