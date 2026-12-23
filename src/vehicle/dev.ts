import * as THREE from 'three/webgpu';
import { Stage } from './devStage';
import { originalCar } from './devOriginal';
import { CarModel3 } from './carModel';
import { CAR_DIR, CarBody, CarModel, CityQuery, Controls, Ground, NEUTRAL_MODS } from '../core/types';
import { PlayerCar } from './playerCar';
import { CarsView } from './carsView';
import { ChaseCam } from './chaseCam';
import { Fx } from './fx';
import { Showroom } from './showroom';
import { U, clearFrameLights } from '../render/kit';
(import.meta as any).hot?.on('vite:beforeFullReload', () => { throw new Error('the page keeps its pose while others edit'); });
new MutationObserver(() => document.querySelectorAll('vite-error-overlay').forEach((e) => e.remove())).observe(document.body, { childList: true });   // others' half-written files
const renderer = new THREE.WebGPURenderer({ antialias: true }); await renderer.init(); renderer.setSize(innerWidth, innerHeight); renderer.setPixelRatio(devicePixelRatio); renderer.shadowMap.enabled = true; document.body.append(renderer.domElement);
const stage = await Stage.create(renderer), w = window as any, target = new THREE.Vector3(0, 0.6, 0);
let car: THREE.Object3D | null = null;
w.stage = stage; w.THREE = THREE;
w.mode = (m: any) => stage.set(m);
w.orbit = (deg: number, h = 1.3, d = 8, ty = 0.62, tx = 0, tz = 0, fov = 30) => { const a = deg * Math.PI / 180; target.set(tx, ty, tz); stage.camera.position.set(tx + Math.sin(a) * d, h, tz - Math.cos(a) * d); stage.camera.fov = fov; stage.camera.updateProjectionMatrix(); stage.camera.lookAt(target); };
w.original = async (m: CarModel) => { if (car) stage.scene.remove(car); car = await originalCar(CAR_DIR[m]); stage.scene.add(car); await new Promise((r) => setTimeout(r, 1500)); };
let live: CarModel3 | null = null;
w.show = async (m: any, paint = 0x2b3a55, livery = '', lod = 0) => {
  if (car) stage.scene.remove(car); live?.dispose(); live = null; if (lod === 0) { live = await CarModel3.load(m, paint, livery); car = live.root; stage.scene.add(car); }
  await new Promise((r) => setTimeout(r, 600)); return live && { tris: live.triangles, draws: live.meshes.length };
};
w.lamps = (low = 0, drl = 0, high = 0, fog = 0, tail = 0, brake = 0, rev = 0, siren = 0) => { live?.front.value.set(low, drl, high, fog); live?.rear.value.set(tail, brake, rev, siren); };
w.steer = (s: number, spin = 0) => live?.wheels(s, [spin, spin, spin, spin]);
w.car = () => live;
w.orbit(35);
// ---- a flat street with cars on it
const city = { ground: (_x: number, _z: number, _y: number, o: Ground) => { o.y = 0; o.nx = o.nz = 0; o.ny = 1; o.surface = 1; return o; }, blocked: () => false, height: () => 0, sightBlocked: () => false, bounds: { x0: -1e4, z0: -1e4, x1: 1e4, z1: 1e4 } } as unknown as CityQuery;
const player = new PlayerCar(city), cam = new ChaseCam(stage.camera, city), cars: CarBody[] = [], fx = new Fx(stage.scene, city), clouds: any[] = []; let view: CarsView | null = null, chase = false, clock = 0; const mods = { ...NEUTRAL_MODS };
const C: Controls = { steer: 0, throttle: 0, brake: 0, handbrake: 0, nitro: false, press: { smoke: false, engine: false, camera: false, impound: false, refuel: false, tow: false, stash: false, horn: false, pause: false, crank: false } };
/** the whole fleet view; list: [role, model, paint, livery, x, z, heading] */
w.fleet = async (list: any[] = [], m: CarModel = 'altima', paint = 0x7d8891, livery = '') => {
  if (car) { stage.scene.remove(car); live?.dispose(); live = null; car = null; } view ??= await CarsView.load(stage.scene, city, () => {}); player.setModel(m, paint, livery); player.place(0, 0, 0); await view.setPlayer(m, paint, livery); cars.length = 0;
  list.forEach(([role, model, p, l, x, z, h = 0, siren = role === 'cop' || role === 'interceptor' || role === 'suv', extra = {}], i) => cars.push({ id: i + 2, role, model, paint: p, livery: l, pos: { x, y: 0, z }, heading: h, pitch: 0, roll: 0, vel: { x: 0, y: 0, z: 0 }, yawRate: 0, hl: role === 'suv' ? 2.59 : 2.25, hw: role === 'suv' ? 1 : 0.88, hh: 0.7, mass: 1500, steer: 0, throttle: 0, brake: 0, handbrake: 0, wheelSpin: 0, slip: 0, headlights: false, siren, nitro: false, damage: 0, punctured: false, impulse() {}, push() {}, ...extra } as CarBody));
  await tick(2); return { draws: view.draws };
};
const step = (dt: number) => { if (!view) return; Object.assign(mods, NEUTRAL_MODS, { nitroActive: C.nitro }); player.step(dt, C, mods); clock += dt; U.time.value = clock; for (const c of cars) { c.pos.x += c.vel.x * dt; c.pos.z += c.vel.z * dt; c.wheelSpin += (Math.hypot(c.vel.x, c.vel.z) / 0.33) * dt; } if (chase) { cam.update(dt, player, C.nitro); target.set(player.pos.x, 0.6, player.pos.z); } view.update(dt, player, cars, stage.camera, U.night.value as number); for (const s of clouds) s.age += dt; fx.update(dt, player, cars, stage.camera, clouds); };
w.fx = fx; w.clouds = clouds;
const tick = (n: number) => new Promise<void>((r) => { let k = 0; const f = () => (k++ >= n ? r() : requestAnimationFrame(f)); f(); });
/** drives for s seconds; chase camera on unless view is false */
let busy = false;
w.drive = async (s: number, c: Partial<Controls> = {}, follow = true, fps = 60) => {
  busy = true; chase = follow; Object.assign(C, { steer: 0, throttle: 0, brake: 0, handbrake: 0, nitro: false }, c); if (follow && clock < 0.1) cam.snap(); for (let i = 0; i < s * fps; i++) { step(1 / fps); if (i % 8 === 7) { draw(); await tick(1); } else clearFrameLights(); } draw(); await tick(1); busy = false; return { kmh: Math.round(player.speed * 3.6), beta: Math.round(player.beta * 57.3), x: player.pos.x, z: player.pos.z, h: player.heading }; };
w.cam = (m: 0 | 1 | 2) => { cam.mode = m; cam.snap(); chase = true; }; w.free = () => { chase = false; }; w.player = player; w.cars = cars; w.view = () => view;
w.follow = (deg: number, h: number, d: number, fov = 30) => { chase = false; const a = deg * Math.PI / 180 + player.heading; target.set(player.pos.x, 0.62, player.pos.z); stage.camera.position.set(target.x + Math.sin(a) * d, h, target.z - Math.cos(a) * d); stage.camera.fov = fov; stage.camera.updateProjectionMatrix(); stage.camera.lookAt(target); };
const draw = () => { stage.focus(target.x, 0, target.z); stage.render(); clearFrameLights(); };
/** the garage of the menu; t: seconds into the walk */
let room: Showroom | null = null;
w.garage = async (m: CarModel, paint = 0x7a1020, livery = '', t = 0) => { room ??= new Showroom(); w.room = room; await room.show(m, paint, livery); room.camera.aspect = innerWidth / innerHeight; (room as any).t = t; (room as any).fade = 1; room.update(0); renderer.toneMappingExposure = 1; await tick(4); };
const frame = () => { if (busy) return; if (room) { room.update(1 / 60); clearFrameLights(); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.render(room.scene, room.camera); return; } if (view) { view.root.visible = !car; view.update(0, player, cars, stage.camera, U.night.value as number); fx.update(0, player, cars, stage.camera, clouds); } draw(); };
renderer.setAnimationLoop(frame);
w.__ready = true;
