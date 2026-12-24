// Every car in the picture. The player's is the full model (carModel). All the others share two materials and one block of
// instance data: the nearest few as LOD1, one draw per model; the rest as LOD2, all models in a single draw that picks its vertices from
// a storage buffer. Under every car a soft contact shadow, one draw for all. Lamps, halos, beams and strobes go through render/kit.
import * as THREE from 'three/webgpu';
import {
  Fn, abs, attribute, cos, float, floor, instanceIndex, length, max, mod, positionGeometry, sin, smoothstep, storage, texture, varying, vec2, vec3, vec4, vertexIndex, min,
} from 'three/tsl';
import type { CarBody, CarModel, CityQuery, Ground, PlayerVehicle } from '../core/types';
import { PARKED } from '../core/parked';
import { by } from '../core/quality';
import { U, glow, light } from '../render/kit';
import { Body, CarInfo, GROW, Mesh, asset, assemble, carIndex, carMeshes, wheelParts } from './carData';
import { CarModel3, paintMetal } from './carModel';
import { Live, carMaterial, lampMap, strobe } from './carMaterial';
import { MORE } from './more';
import { FIT, LIVERY_PAINT, drawLivery } from './liveries';
import { LAMPS } from './lampArt';
import { COLS, ROWS, plateOf, plateSheet } from './plates';
import { RIM_OF, Rim, loadRim, withRim } from './carRims';
import { wearsWide, wideBody, widen } from './wideBody';
import { Flasher, policeGear, roofHeight, wearsBar, wearsPush } from './policeGear';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4;
export const MAX_CARS = 48;
const NEAR = by(5, 14), NEAR_AT = by(46, 130);
/** The force: real Utah cruisers, each in the city's black and white; and its fast ones: those of the first version (S4, WRX), an M5 and two supercars. */
const FORCE = ['crownvic', 'chargerpd', 'explorerpd', 'tahoepd'].filter((m) => m in MORE);
const EXOTIC = ['r8', 'gtr_pro'].filter((m) => m in MORE), FAST: Body[] = ['s4', 'wrx', 'm5', ...EXOTIC];
const BODIES: Body[] = ['altima', 'bmw', 's4', 'mazda3', 's3', 'wrx', 'a3rally', 'rav4', 'q5', 'm5', 'a7l', ...FORCE, ...EXOTIC];
/** The shared livery sheet: 4 x 3 cells; the A3's is its own rally livery, photographed off the model by the bake. (Rivals come as full models: setGuest.) */
const CELLS: [string, Body][] = [['police', 'crownvic'], ['police', 'chargerpd'], ['police', 'explorerpd'], ['police', 'tahoepd'], ['legend', 's4'], ['a3', 'a3rally'], ...FAST.map((m): [string, Body] => ['police', m])], A3 = 5, DOWN = 3;
const cellOf = (l: string, m: Body) => (m === 'a3rally' ? A3 : l ? CELLS.findIndex(([a, b]) => a === l && b === m) : -1);

/** A body as it is drawn: a model with or without police gear. */
interface Kit { body: Body; info: CarInfo; gear: string; slot: number; near: THREE.Mesh | null; far: { v0: number; n: number } | null; flashers: Flasher[]; lampCell: number; lamp: THREE.Color; track: [number, number] }
const bodyOf = (c: CarBody): Body => c.model;
const gearOf = (c: { livery: string }, m: Body) => (wearsBar(c.livery) ? 'police' : wearsPush(c.livery, m) ? 'legend' : wearsWide(c.livery, m) ? 'wide' : '');

/** Where a car's shader values come from, per instance. */
function liveFromInstances(sheet: THREE.Texture, plates: THREE.Texture): { live: Live; root: { pos: any; quat: any; y: any }; radius: any; slot: any; lampCell: any; lampCol: any } {
  const a = (i: number): any => attribute(`i${i}`, 'vec4'), i0 = a(0), i3 = a(3), i4 = a(4), i5 = a(5), i6 = a(6);
  const vary = (x: any): any => varying(x), code: any = i3.w, slot: any = floor(code.div(32)), P: any = vary(a(2)), E: any = vary(v4(i5.w, i0.w.mul(0.9).add(0.05).add(a(8).z), mod(code, 32).sub(1), i0.y)), F: any = vary(a(7)), cell: any = E.z;
  const live: Live = {
    part: (id: any) => {
      const n: any = f(id), w: any = mod(n.sub(1), 4), on: any = smoothstep(0.5, 0.6, n), left: any = smoothstep(0.4, 0.6, mod(w, 2)).mul(2).sub(1), front: any = smoothstep(1.6, 1.4, w), turns: any = smoothstep(4.6, 4.4, n).mul(on);
      const st: any = i3.x.mul(front).mul(on).negate(), sp: any = i3.y.mul(turns).negate(); return { pivot: v3(i6.w.add(f(1).sub(front).mul(a(8).w)).mul(left), i6.z, front.mix(i6.y, i6.x)).mul(on), steer: v2(cos(st), sin(st)), spin: v2(cos(sp), sin(sp)) };
    },
    paint: P.xyz, metal: P.w, livery: (uv: any, dx: any, dy: any) => { const c: any = floor(cell.max(0).add(0.5)), o: any = v2(mod(c, 4), floor(c.div(4))); return (texture as any)(sheet, uv.clamp(0.002, 0.998).add(o).div(v2(4, DOWN))).grad(dx.div(v2(4, DOWN)), dy.div(v2(4, DOWN))); }, liveryOn: smoothstep(-0.6, -0.4, cell),
    front: vary(v4(i4.x, i4.y, i4.z, 0)), rear: vary(v4(i4.w, i5.x, i5.y, i5.z)), damage: E.x, phase: E.y.fract().sub(0.05).div(0.9), q: a(8).x,
    plate: (uv: any) => { const c: any = floor(E.y), o: any = v2(mod(c, COLS), floor(c.div(COLS))); return (texture as any)(plates, uv.clamp(0.004, 0.996).add(o).div(v2(COLS, ROWS))); },
  };
  return { live, root: { pos: i0.xyz, quat: a(1), y: E.w }, radius: a(8).y, slot, lampCell: F.w, lampCol: F.xyz };
}

export class CarsView {
  readonly root = new THREE.Group(); player: CarModel3 | null = null; private wantPlayer = 0;
  private kits = new Map<string, Kit>(); private farData = new Float32Array(MAX_CARS * 36); private farBuf!: THREE.InstancedInterleavedBuffer; private far!: THREE.Mesh;
  private farVerts!: THREE.StorageBufferAttribute; private matNear!: THREE.Material; private blobs!: THREE.InstancedMesh; private sheet!: THREE.CanvasTexture; private lampSheet!: THREE.CanvasTexture;
  private order: { c: CarBody; k: Kit; d: number }[] = []; private pool: { c: CarBody; k: Kit; d: number }[] = []; private nearIds = new Set<number>();
  private q = new THREE.Quaternion(); private e = new THREE.Euler(); private m = new THREE.Matrix4(); private p = new THREE.Vector3(); private s = new THREE.Vector3(); private g: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 as any };
  private pLift = new Float64Array(4); private heat = 0; private time = 0;
  /** draws of all cars but the player's in the last frame, for the budget */
  draws = 0; nearest = NEAR;

  static async load(scene: THREE.Scene, city: CityQuery, onProgress: (p: number, text: string) => void): Promise<CarsView> {
    const v = new CarsView(city); let done = 0; const index = await carIndex();
    const rally = new Image(); rally.src = asset('a3rally.sheet.webp'); await rally.decode().catch(() => {}); const meshes = await Promise.all(BODIES.map((b) => carMeshes(b, 1).then((m) => { onProgress(++done / (BODIES.length + 1), '车辆进场'); return m; }))); const rims = Object.fromEntries(await Promise.all(Object.values(RIM_OF).map(async (id): Promise<[string, Rim]> => [id, await loadRim(id, false)]))); v.build(index, meshes, rally, rims); scene.add(v.root); await v.setPlayer('altima', 0x7d8891, ''); onProgress(1, '车辆进场'); return v;   // (its shaders are every player car's)
  }
  private constructor(private city: CityQuery) { this.root.name = 'cars'; }

  private build(index: Record<Body, CarInfo>, meshes: Record<string, Mesh>[], rally: HTMLImageElement, rims: Record<string, Rim>) {
    // ---- shared sheets: liveries, lamps
    const cell = by(256, 512), c = document.createElement('canvas'); c.width = cell * 4; c.height = cell * DOWN; const g = c.getContext('2d')!; CELLS.forEach(([l, b], i) => FIT[b] && drawLivery(g, l, FIT[b], (i % 4) * cell, Math.floor(i / 4) * cell, cell)); if (rally.naturalWidth) g.drawImage(rally, (A3 % 4) * cell, Math.floor(A3 / 4) * cell, cell, cell);
    this.sheet = new THREE.CanvasTexture(c); this.sheet.flipY = false; this.sheet.colorSpace = THREE.SRGBColorSpace; this.sheet.anisotropy = 4;
    const W = by(192, 320), one = lampMap('altima', W)!.image as HTMLCanvasElement, H = one.height, l = document.createElement('canvas'); l.width = W * BODIES.length; l.height = H; const lg = l.getContext('2d')!; BODIES.forEach((b, i) => lg.drawImage(lampMap(b, W)!.image as HTMLCanvasElement, i * W, 0));
    this.lampSheet = new THREE.CanvasTexture(l); this.lampSheet.flipY = false; this.lampSheet.colorSpace = THREE.NoColorSpace;
    // ---- kits and the far vertices
    const kinds: [Body, string][] = [...BODIES.map((b) => [b, ''] as [Body, string]), ...[...FORCE, ...FAST].map((b) => [b, 'police'] as [Body, string]), ['s4', 'legend']];
    const shod = (w: Mesh, b: Body, q: number) => { const l = CELLS.find(([l, x]) => x === b && RIM_OF[l])?.[0]; return l ? withRim(w, q, rims[RIM_OF[l]]).wheel : w; };
    const farGeos: THREE.BufferGeometry[] = []; let farMax = 0;
    kinds.forEach(([b, gear], slot) => {
      const i = BODIES.indexOf(b), info = index[b], m = meshes[i], q = info.lod1.q * GROW, own = !!info.flash, o = { bar: gear === 'police' && !own, push: !!gear && !own }, wide = gear === 'wide', kit = wide ? [1, 2].map((l) => wideBody(b, info, q, l as 1 | 2, m.wheel, info.lod1.q)) : null, roof = gear && !wide ? roofHeight(m.body, info.lod1.q, FIT[b].roof[0] + 0.42) : 0;
      const nearGear = gear && !wide ? policeGear(b, info, q, roof, o) : null, farGear = gear && !wide ? policeGear(b, info, q, roof, { ...o, far: true }) : null, far = assemble([{ m: m.body2, part: 0 }, { m: farGear?.mesh, part: 0, own: true }, { m: kit?.[1].paint, part: 0, own: true }, { m: kit?.[1].solid, part: 0, own: true }, ...wheelParts(kit ? widen(m.wheel2, kit[1].tyre) : m.wheel2, undefined, undefined)], info.lod1, info);
      farGeos.push(far); farMax = Math.max(farMax, far.index!.count); const a = LAMPS[b];
      this.kits.set(`${b}|${gear}`, { body: b, info, gear, slot, near: null, far: null, flashers: nearGear?.flashers.length ? nearGear.flashers : info.flash ?? [], lampCell: i, lamp: new THREE.Color(...a.low), track: kit ? kit[0].track : [info.pivots[1][0], info.pivots[1][0]] });
      (this.kits.get(`${b}|${gear}`) as any).make = () => assemble([{ m: m.body, part: 0 }, { m: nearGear?.mesh, part: 0, own: true }, { m: kit?.[0].paint, part: 0, own: true }, { m: kit?.[0].solid, part: 0, own: true }, ...wheelParts(kit ? shod(widen(m.wheel, kit[0].tyre), b, info.lod1.q) : m.wheel, undefined, undefined)], info.lod1, info);
    });
    const lampTex = this.lampSheet, sheet = this.sheet, plates = plateSheet(by(128, 256));
    const lampAt = (cell: any) => ({ cell, cells: BODIES.length });
    // ---- near: one material, one mesh per kit
    { const s = liveFromInstances(sheet, plates); this.matNear = carMaterial('all', { live: s.live, atlas: null, lamps: lampTex, lampCell: lampAt(s.lampCell), colours: this.colours(s.lampCol), near: false, radius: s.radius, root: s.root }); }
    for (const k of this.kits.values()) {
      if ((FORCE.includes(k.body) || EXOTIC.includes(k.body)) && !k.gear) continue;       // never without its colours
      this.makeNear(k);
    }
    // ---- far: all kits' triangles, unrolled, in one storage buffer: position + normal + colour + the rest in four words
    const words = new Uint32Array(farGeos.length * farMax * 4); const n8 = (v: number) => Math.round(Math.max(-1, Math.min(1, v / 32767)) * 127) & 255;
    farGeos.forEach((geo, slot) => {
      const P = geo.getAttribute('position').array as Int16Array, N = geo.getAttribute('normal').array as Int16Array, C = geo.getAttribute('col').array as Uint8Array, A = geo.getAttribute('par').array as Uint8Array, I = geo.index!.array;
      for (let t = 0; t < I.length; t++) { const i = I[t], o = (slot * farMax + t) * 4; words[o] = ((P[4 * i] & 0xffff) | ((P[4 * i + 1] & 0xffff) << 16)) >>> 0; words[o + 1] = ((P[4 * i + 2] & 0xffff) | (n8(N[4 * i]) << 16) | (n8(N[4 * i + 1]) << 24)) >>> 0; words[o + 2] = (C[4 * i] | (C[4 * i + 1] << 8) | (C[4 * i + 2] << 16) | (C[4 * i + 3] << 24)) >>> 0; words[o + 3] = (A[4 * i] | (A[4 * i + 1] << 8) | ((A[4 * i + 2] | (A[4 * i + 3] << 4)) << 16) | (n8(N[4 * i + 2]) << 24)) >>> 0; }
    });
    this.farVerts = new THREE.StorageBufferAttribute(words, 4);
    const fg = new THREE.InstancedBufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(farMax * 3), 3)); fg.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(farMax * 4).fill(127), 4, true)); this.farBuf = this.instances(fg, this.farData); fg.instanceCount = 0;
    { const s = liveFromInstances(sheet, plates), pull = (storage as any)(this.farVerts, 'uvec4', words.length / 4).toReadOnly().element((vertexIndex as any).add(s.slot.toUint().mul(farMax))); this.far = new THREE.Mesh(fg, carMaterial('all', { live: s.live, atlas: null, lamps: lampTex, lampCell: lampAt(s.lampCell), colours: this.colours(s.lampCol), near: false, radius: s.radius, root: s.root, pull })); }
    this.far.frustumCulled = false; this.far.castShadow = this.far.receiveShadow = true; this.far.userData.car = true; this.root.add(this.far);
    // ---- contact shadows
    const bg = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); bg.setAttribute('b', new THREE.InstancedBufferAttribute(new Float32Array((MAX_CARS + 1) * 4), 4)); const bm = new THREE.MeshBasicNodeMaterial(); bm.transparent = true; bm.depthWrite = false; bm.fog = false; bm.polygonOffset = true; bm.polygonOffsetFactor = -2; bm.polygonOffsetUnits = -4;
    bm.blending = THREE.CustomBlending; bm.blendSrc = THREE.ZeroFactor; bm.blendDst = THREE.OneMinusSrcAlphaFactor; bm.blendSrcAlpha = THREE.ZeroFactor; bm.blendDstAlpha = THREE.OneFactor;
    const b: any = varying(attribute('b', 'vec4')), q: any = varying((positionGeometry as any).xz), M: any = f(0.7), hp: any = q.mul(v2(b.x.add(M), b.y.add(M))), dd: any = abs(hp).sub(v2(b.x.sub(0.28), b.y.sub(0.3))), sd: any = length(max(dd, 0)).add(min(max(dd.x, dd.y), 0));
    const wheel: any = length(max(abs(v2(abs(hp.x).sub(b.x.sub(0.13)), abs(hp.y).sub(b.w))).sub(v2(0.1, 0.13)), 0)); bm.colorNode = v4(0, 0, 0, smoothstep(0.72, -0.35, sd).pow(1.5).mul(0.86).max(smoothstep(0.2, 0, wheel).mul(0.93)).mul(b.z)); void instanceIndex;
    this.blobs = new THREE.InstancedMesh(bg, bm, MAX_CARS + 1); this.blobs.count = 0; this.blobs.frustumCulled = false; this.blobs.renderOrder = -1; this.blobs.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.blobs.userData.car = true; this.root.add(this.blobs);
  }
  /** lamp colours by function; the red ones are the same for all */
  private colours(front: any): any[] { const L = [26, 6.5, 30, 1.9, 7.5, 5, 9], r = v3(1, 0.014, 0.008); return [front.mul(L[0]), front.mul(L[1]), front.mul(L[2]), r.mul(L[3]), r.mul(L[4]), v3(1, 0.97, 0.92).mul(L[5]), front.mul(L[6])]; }
  private instances(g: THREE.InstancedBufferGeometry, data: Float32Array) { const b = new THREE.InstancedInterleavedBuffer(data, 36, 1); b.setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 9; i++) g.setAttribute(`i${i}`, new THREE.InterleavedBufferAttribute(b, 4, i * 4)); return b; }
  private makeNear(k: Kit) {
    const src = (k as any).make() as THREE.BufferGeometry, g = new THREE.InstancedBufferGeometry(); g.index = src.index; for (const n of ['position', 'normal', 'uv', 'col', 'par']) g.setAttribute(n, src.getAttribute(n)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); const data = new Float32Array((NEAR + PARKED.max) * 36), buf = this.instances(g, data); g.instanceCount = 0;
    const mesh = new THREE.Mesh(g, this.matNear); mesh.frustumCulled = false; mesh.castShadow = mesh.receiveShadow = true; mesh.visible = false; mesh.userData = { car: true, data, buf }; k.near = mesh; this.root.add(mesh);
  }
  private kitOf(c: CarBody): Kit { const b = bodyOf(c), g = gearOf(c, b); return this.kits.get(`${b}|${g}`) ?? this.kits.get(`${b}|`) ?? this.kits.get('s4|')!; }

  async setPlayer(m: CarModel, paint: number, livery: string, rim = ''): Promise<void> {
    const n = ++this.wantPlayer, old = this.player; if (old && old.model === m && (old as any).rim === rim && gearOf({ livery }, m) === gearOf(old as any, m)) { old.setPaint(paint, livery); (old as any).livery = livery; return; }
    const car = await CarModel3.load(m, paint, livery, rim); if (n !== this.wantPlayer) { car.dispose(); return; } (car as any).livery = livery; (car as any).rim = rim; this.player?.dispose(); this.player = car; this.root.add(car.root);
  }
  /** The car of a rival from slips.ts: the full model, brought in for its race and let go after it. */
  guest: CarModel3 | null = null; private wantGuest = '';
  async setGuest(c: { model: CarModel; paint: number; livery: string } | null): Promise<void> {
    const k = c ? c.livery : ''; if (k === this.wantGuest) return; this.wantGuest = k; this.guest?.dispose(); this.guest = null; if (!c) return;
    const g = await CarModel3.load(c.model, c.paint, c.livery).catch((x) => { if (this.wantGuest === k) this.wantGuest = ''; throw x; }); if (this.wantGuest !== k) { g.dispose(); return; } this.guest = g; this.root.add(g.root);
  }
  show(on: boolean) { this.root.visible = on; }

  /** One car's 36 numbers: see liveFromInstances. */
  private write(D: Float32Array, i: number, c: CarBody, k: Kit, head: number) {
    const o = i * 36, I = k.info, cell = cellOf(c.livery, k.body), P = this.colour(c.livery ? LIVERY_PAINT[c.livery] ?? c.paint : c.paint); this.pose(c);
    D[o] = c.pos.x; D[o + 1] = c.pos.y; D[o + 2] = c.pos.z; D[o + 3] = (c.id * 0.377) % 1; D[o + 4] = this.q.x; D[o + 5] = this.q.y; D[o + 6] = this.q.z; D[o + 7] = this.q.w; D[o + 8] = P.c.r; D[o + 9] = P.c.g; D[o + 10] = P.c.b; D[o + 11] = k.body === 'a3rally' ? 0.05 : P.m;
    D[o + 12] = c.steer * 0.55; D[o + 13] = c.wheelSpin; D[o + 14] = I.radius; D[o + 15] = k.slot * 32 + cell + 1; D[o + 16] = head; D[o + 17] = c.damage > 0.95 ? 0 : 1; D[o + 18] = 0; D[o + 19] = head; D[o + 20] = c.brake > 0.05 || c.handbrake > 0.5 ? 1 : 0; D[o + 21] = 0; D[o + 22] = c.siren ? 1 : 0; D[o + 23] = c.damage;
    D[o + 24] = I.pivots[0][2]; D[o + 25] = I.pivots[2][2]; D[o + 26] = I.pivots[0][1]; D[o + 27] = k.track[0]; D[o + 28] = k.lamp.r; D[o + 29] = k.lamp.g; D[o + 30] = k.lamp.b; D[o + 31] = k.lampCell; D[o + 32] = I.lod1.q * GROW; D[o + 33] = I.radius; D[o + 34] = plateOf(c.id, c.livery); D[o + 35] = k.track[1] - k.track[0];
  }
  /** One that stands in a car park (core/parked): lamps out, wheels straight. */
  private writeParked(D: Float32Array, i: number, k: Kit, a: number) {
    const o = i * 36, I = k.info, A = PARKED.a, s = A[a + 12], id = A[a + 13]; D.fill(0, o, o + 36);
    D[o] = A[a]; D[o + 1] = A[a + 1]; D[o + 2] = A[a + 2]; D[o + 3] = (id * 0.377) % 1; for (let e = 0; e < 8; e++) D[o + 4 + e] = A[a + 4 + e]; D[o + 13] = (id * 1.7) % 6.28; D[o + 14] = I.radius * s; D[o + 15] = k.slot * 32;
    D[o + 24] = I.pivots[0][2] * s; D[o + 25] = I.pivots[2][2] * s; D[o + 26] = I.pivots[0][1] * s; D[o + 27] = k.track[0] * s; D[o + 28] = k.lamp.r; D[o + 29] = k.lamp.g; D[o + 30] = k.lamp.b; D[o + 31] = k.lampCell; D[o + 32] = I.lod1.q * GROW * s; D[o + 33] = I.radius * s; D[o + 34] = plateOf(id, ''); D[o + 35] = (k.track[1] - k.track[0]) * s;
  }
  private colours_ = new Map<number, { c: THREE.Color; m: number }>();
  private colour(hex: number) { let e = this.colours_.get(hex); if (!e) { const c = new THREE.Color(hex); for (const k of ['r', 'g', 'b'] as const) c[k] = Math.min(0.8, Math.max(0.006, c[k])); this.colours_.set(hex, (e = { c, m: paintMetal(hex) })); } return e; }
  private pose(c: { pitch: number; heading: number; roll: number }) { this.e.set(c.pitch, -c.heading, -c.roll, 'YXZ'); this.q.setFromEuler(this.e); }

  private lamps(c: CarBody, info: CarInfo, flashers: Flasher[], head: number, brake: boolean, reverse: boolean, night: number, d: number, low: THREE.Color, own: boolean) {
    const m = this.m, p = this.p, L = info.lamps, fx = Math.sin(c.heading), fz = -Math.cos(c.heading), at = (x: number, y: number, z: number) => p.set(x, y, z).applyMatrix4(m), dark = 0.35 + 0.65 * night;
    // the camera sees a lamp's halo only from the side it shines to
    const cx = this.s.x - c.pos.x, cz = this.s.z - c.pos.z, cl = Math.hypot(cx, cz) || 1, facing = (cx * fx + cz * fz) / cl;
    if (head > 0) {
      for (const s of [-1, 1]) {
        at(s * L.low[0], L.low[1], L.low[2] - 0.06); if (facing > 0.05) { const b = (0.12 + 1.5 * Math.pow(facing, 12)) * dark; glow(p.x, p.y, p.z, low.r * b, low.g * b, low.b * b, 0.26 + 0.42 * night * Math.pow(facing, 8)); }
        if (night > 0.05 && d < 95) { const b = (own ? 1.15 : 0.75) * night; light(p.x + fx * 0.3, p.y + 0.12, p.z + fz * 0.3, low.r * b, low.g * b * 0.97, low.b * b * 0.93, own ? 62 : 42, fx, fz, own ? 0.84 : 0.88); }
      }
      if (facing < 0.1) for (const s of [-1, 1]) { at(s * L.rear[0], L.rear[1], L.rear[2] + 0.05); const b = (brake ? 1.5 : 0.4) * dark * -(facing - 0.1); glow(p.x, p.y, p.z, b, b * 0.02, b * 0.012, brake ? 0.5 : 0.3); }
    } else if (brake && facing < 0.1) for (const s of [-1, 1]) { at(s * L.rear[0], L.rear[1], L.rear[2] + 0.05); const b = 1.2 * dark * -(facing - 0.1); glow(p.x, p.y, p.z, b, b * 0.02, b * 0.012, 0.42); }
    if (d < 70 && night > 0.05) {
      const b = (brake ? 0.8 : head > 0 ? 0.12 : 0) * night; if (b > 0) { at(0, 0.5, L.rear[2] + 1.5); light(p.x, p.y, p.z, b, b * 0.025, b * 0.012, brake ? 8 : 4.5); }
      if (reverse) { at(0, 0.6, L.rear[2] + 0.4); light(p.x, p.y, p.z, 0.6 * night, 0.57 * night, 0.5 * night, 9); }
    }
    if (c.siren && flashers.length) {
      const phase = (c.id * 0.377) % 1; let r = 0, b = 0; for (const q of flashers) { const on = strobe(U.time.value as number, phase, q.cell, q.x); if (!on) continue; at(q.x, q.y, q.z); const k = (0.55 + 0.45 * night) * (q.z < L.low[2] ? 0.45 : 1); if (q.cell) { b += k; glow(p.x, p.y, p.z, 0.12 * k, 0.4 * k, 3.4 * k, 0.95); } else { r += k; glow(p.x, p.y, p.z, 3.4 * k, 0.08 * k, 0.045 * k, 0.95); } }
      if (d < 130 && (r > 0 || b > 0)) { at(0, info.box[1][1] + 0.5, -0.1); const k = 0.25 + 0.75 * night; if (r > 0) light(p.x - fz * -0.5, p.y, p.z + fx * -0.5, 2.6 * k, 0.05 * k, 0.03 * k, 34); if (b > 0) light(p.x + fz * -0.5, p.y, p.z + fx * 0.5, 0.05 * k, 0.2 * k, 2.8 * k, 34); }
    }
  }

  update(dt: number, player: PlayerVehicle, cars: CarBody[], camera: THREE.Camera, night: number): void {
    if (!this.root.visible) return; this.time += dt; const cam = camera.matrixWorld.elements, cx = cam[12], cy = cam[13], cz = cam[14]; this.s.set(cx, cy, cz); let blob = 0;
    // ---- the player's
    const P = this.player, pc = player as PlayerVehicle & { rot?: Float64Array; lift?: Float64Array; spin?: Float64Array; wheelAngle?: number; reversing?: boolean; down?: Uint8Array };
    if (P) {
      if (pc.rot) this.q.set(pc.rot[0], pc.rot[1], pc.rot[2], pc.rot[3]); else this.pose(player); P.root.quaternion.copy(this.q); P.root.position.set(player.pos.x, player.pos.y, player.pos.z); P.root.updateMatrixWorld(); this.m.copy(P.root.matrixWorld);
      const rest = this.pLift; if (pc.spin) P.wheels(pc.wheelAngle ?? 0, pc.spin, pc.lift); else { rest.fill(player.wheelSpin); P.wheels(player.steer * 0.55, rest); }
      const head = night > 0.3 || player.headlights ? 1 : 0, brake = player.brake > 0.05 && !pc.reversing, wet = (U.rain.value as number) > 0.2 ? 1 : 0; P.front.value.set(head, 1, 0, head * wet); P.rear.value.set(head, brake ? 1 : 0, pc.reversing ? 1 : 0, player.siren ? 1 : 0); P.damage.value = player.damage;
      this.heat += ((brake && player.speed > 12 ? 1 : 0) - this.heat) * Math.min(1, dt * (brake ? 0.7 : 0.25)); P.heat.value = this.heat;
      this.lamps(player, P.info, [], head, brake, !!pc.reversing, night, 0, P.lampColour, true); blob = this.shade(blob, player, P.info, 1);
    }
    // ---- the rival's
    if (this.guest) {
      const G = this.guest; let c: CarBody | null = null; for (const x of cars) if ((x as unknown) !== player && x.livery === this.wantGuest) { c = x; break; } G.root.visible = !!c;
      if (c) {
        this.pose(c); G.root.quaternion.copy(this.q); G.root.position.set(c.pos.x, c.pos.y, c.pos.z); G.root.updateMatrixWorld(); this.m.copy(G.root.matrixWorld); G.wheels(c.steer * 0.55, this.pLift.fill(c.wheelSpin)); const head = c.headlights || night > 0.3 ? 1 : 0, brake = c.brake > 0.05, d = Math.hypot(c.pos.x - cx, c.pos.y - cy, c.pos.z - cz);
        G.front.value.set(head, 1, 0, 0); G.rear.value.set(head, brake ? 1 : 0, 0, 0); G.damage.value = c.damage; if (d < 320) this.lamps(c, G.info, [], head, brake, false, night, d, G.lampColour, false); if (d < 140) blob = this.shade(blob, c, G.info, 1);
      }
    }
    // ---- the others, nearest first
    const list = this.order; list.length = 0; for (let i = 0; i < cars.length && list.length < MAX_CARS; i++) { const c = cars[i]; if ((c as unknown) === player || (this.wantGuest && c.livery === this.wantGuest)) continue; const e = (this.pool[list.length] ??= {} as any); e.c = c; e.k = this.kitOf(c); e.d = Math.hypot(c.pos.x - cx, c.pos.y - cy, c.pos.z - cz) - (this.nearIds.has(c.id) ? 6 : 0); list.push(e); }
    for (let i = 1; i < list.length; i++) { const e = list[i]; let j = i - 1; while (j >= 0 && list[j].d > e.d) { list[j + 1] = list[j]; j--; } list[j + 1] = e; }       // nearly sorted: insertion, no garbage
    for (const k of this.kits.values()) if (k.near) (k.near.geometry as THREE.InstancedBufferGeometry).instanceCount = 0;
    let near = 0, far = 0; this.nearIds.clear();
    for (const { c, k, d } of list) {
      const head = c.headlights || night > 0.3 ? 1 : 0; if (near < this.nearest && d < NEAR_AT) { if (!k.near) this.makeNear(k); const g = k.near!.geometry as THREE.InstancedBufferGeometry; this.write(k.near!.userData.data, g.instanceCount++, c, k, head); this.nearIds.add(c.id); near++; } else this.write(this.farData, far++, c, k, head);
      this.m.compose(this.p.set(c.pos.x, c.pos.y, c.pos.z), this.q, ONE); if (d < 320) this.lamps(c, k.info, k.flashers, head, c.brake > 0.05, false, night, d, k.lamp, false); if (d < 140) blob = this.shade(blob, c, k.info, 1);
    }
    for (let j = 0; j < PARKED.n; j++) { const k = this.kits.get(PARKED.models[PARKED.a[j * 16 + 3]] + '|'); if (!k) continue; if (!k.near) this.makeNear(k); this.writeParked(k.near!.userData.data, (k.near!.geometry as THREE.InstancedBufferGeometry).instanceCount++, k, j * 16); }
    this.draws = 1 + (far ? 1 : 0); for (const k of this.kits.values()) if (k.near) { const n = (k.near.geometry as THREE.InstancedBufferGeometry).instanceCount; k.near.visible = n > 0; if (n) { this.draws++; const b = k.near.userData.buf as THREE.InstancedInterleavedBuffer; b.needsUpdate = true; } }
    (this.far.geometry as THREE.InstancedBufferGeometry).instanceCount = far; this.far.visible = far > 0; if (far) { this.farBuf.clearUpdateRanges(); this.farBuf.addUpdateRange(0, far * 36); this.farBuf.needsUpdate = true; }
    this.blobs.count = blob; this.blobs.instanceMatrix.needsUpdate = true; this.blobs.geometry.getAttribute('b').needsUpdate = true;
  }
  /** The dark under a car: on the ground below it, fading as it leaves it. */
  private shade(i: number, c: CarBody, info: CarInfo, k: number) {
    const g = this.city.ground(c.pos.x, c.pos.z, c.pos.y + 1, this.g), up = Math.max(0, c.pos.y - g.y), a = k * Math.max(0, 1 - up / 1.6), M = 0.7, fx = Math.sin(c.heading), fz = -Math.cos(c.heading), hw = c.hw, hl = c.hl, e = this.blobs.instanceMatrix.array as Float32Array, o = i * 16;
    // axes on the ground: along the car and across it, both square to the ground's normal
    const nx = g.nx, ny = g.ny, nz = g.nz, t = fx * nx + fz * nz; let ax = fx - nx * t, ay = -ny * t, az = fz - nz * t; const l = 1 / Math.hypot(ax, ay, az); ax *= l; ay *= l; az *= l; const rx = ay * nz - az * ny, ry = az * nx - ax * nz, rz = ax * ny - ay * nx, W = hw + M, L = hl + M, mz = -(info.box[0][2] + info.box[1][2]) / 2;
    e[o] = rx * W; e[o + 1] = ry * W; e[o + 2] = rz * W; e[o + 3] = 0; e[o + 4] = nx; e[o + 5] = ny; e[o + 6] = nz; e[o + 7] = 0; e[o + 8] = -ax * L; e[o + 9] = -ay * L; e[o + 10] = -az * L; e[o + 11] = 0; e[o + 12] = c.pos.x + ax * mz + nx * 0.012; e[o + 13] = g.y + ay * mz + ny * 0.012; e[o + 14] = c.pos.z + az * mz + nz * 0.012; e[o + 15] = 1;
    const b = this.blobs.geometry.getAttribute('b').array as Float32Array; b[4 * i] = hw; b[4 * i + 1] = hl; b[4 * i + 2] = a; b[4 * i + 3] = Math.abs(info.pivots[0][2]); return i + 1;
  }
}
const ONE = new THREE.Vector3(1, 1, 1);
