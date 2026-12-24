// Puts the parts together and runs the loop: input -> the player's physics -> the game (AI, rules, collisions) -> views -> picture.
import { BOSSES } from './game/data.ts';
import { T } from './core/lang.ts';
import * as THREE from 'three/webgpu';
import type { Phase } from './core/types';
import type { SkyId } from './render/moods';
import { LITE, QUALITY } from './core/quality';
import { clamp, damp, smooth } from './core/math';
import { Pixels, View, makeRenderer } from './render/view';
import { Mirror } from './render/mirror';
import { Sky } from './render/sky';
import { LOOK } from './render/screen';
import { MOODS, SKIES } from './render/moods';
import { U } from './render/kit';
import { loadFieldData } from './render/loadFields';
import { warmUp } from './render/warm';
import { settle } from './render/upload';
import { install } from './core/net';
import { isDead, isLoss, lastEnd, pulse, recover } from './core/recover';
import { snowOnAll } from './render/snow';
import { RaceGuide } from './render/raceGuide';
import { People } from './render/people';
import { City } from './city/city';
import { PlayerCar } from './vehicle/playerCar';
import { CarsView } from './vehicle/carsView';
import { CarModel3 } from './vehicle/carModel';
import { carArrived } from './vehicle/carData';
import { ahead } from './vehicle/carStore';
import { CamMode, ChaseCam } from './vehicle/chaseCam';
import { Cockpit } from './vehicle/cabin/cockpit';
import { Fx } from './vehicle/fx';
import { Showroom } from './vehicle/showroom';
import { Game } from './game/game';
import { Ui } from './ui/ui';
import { PhotoMode, handOver } from './ui/photo';
import { Input } from './input/input';
import { Sound } from './audio/audio';
import type { GoogleTiles } from './google/tiles';

const $ = (id: string) => document.getElementById(id)!;
let doing = T('加载');   // where we are, for the note of a lost GPU
const fail = (e: unknown) => { if (isDead()) return; if (isLoss(e)) { console.error(e); recover(String((e as Error)?.message ?? e), doing); return; } const b = $('fail'); b.style.display = 'block'; b.textContent = (e instanceof Error ? `${e.message}\n${(e.stack ?? '').split('\n').slice(1, 3).join('\n')}` : String(e)).slice(0, 500); console.error(e); };
addEventListener('error', (e) => fail(e.error ?? e.message)); addEventListener('unhandledrejection', (e) => fail(e.reason));
let bootAt = 0;
const boot = (p: number, text: string) => { bootAt = Math.max(bootAt, p); ($('boot').querySelector('.bar i') as HTMLElement).style.transform = `scaleX(${bootAt})`; $('bootText').textContent = text; $('bootPct').textContent = `${Math.round(bootAt * 100)}%`; };

/** Where the career is kept; null-like where the browser forbids it. */
const store = () => { try { return localStorage; } catch { return undefined; } };
const noGpu = () => {
  const here = location.href, phone = /iPhone|iPad|Android/.test(navigator.userAgent);
  $('boot').innerHTML = `<h1>GETAWAY<br><b>UBER</b></h1><div style="font-size:16px;line-height:1.7;max-width:34em"><b>${T('这个浏览器打不开本游戏')}</b><br>${!isSecureContext ? T('手机上必须用 https 网址打开。') : /Android/.test(navigator.userAgent) ? T('需要新版 Chrome。') : phone ? T('需要 iOS 26 或更新版本的 Safari。') : T('请换 Edge 或 Chrome，把下面的网址粘贴进去：')}<br><span style="color:#ff9d2e;user-select:text;-webkit-user-select:text">${here}</span></div>`;
};
async function main() {
  // no WebGPU (or a browser that names it but hands out no adapter, as Firefox may): say so at once instead of dying half way
  const adapter = await (navigator as any).gpu?.requestAdapter?.().catch(() => null);
  if (!adapter) { noGpu(); return; }
  const q = new URLSearchParams(location.search);
  boot(0.02, T('启动显卡')); if (LITE) { const l = lastEnd(); pulse(() => doing); if (l) { const s = document.createElement('small'); s.style.cssText = 'opacity:.5;max-width:40em'; s.textContent = l; $('boot').append(s); } }
  install();   // files are read with patience from here on
  const renderer = await makeRenderer($('stage')); void (renderer.backend as any).device.lost.then((i: any) => { if (i.reason !== 'destroyed') recover(`${i.reason}: ${i.message}`, doing); });
  boot(0.06, T('读取盐湖城'));
  const city = City.load((p, t) => boot(0.06 + 0.4 * p, t));
  const [sky, fields] = await Promise.all([Sky.load(), loadFieldData()]);
  const view = new View(renderer, fields, sky), px = new Pixels();
  const world = await city; view.scene.add(world.root); if (world.query.below) view.lighting.cover(world.query.below.covers()); if (view.lighting.houses) for (const c of world.casters()) view.lighting.houses.add(c); doing = T('搭建城市'); await settle(renderer, world.root, (p) => boot(0.46 + 0.02 * p, T('搭建城市'))); const guide = new RaceGuide(world.query), places = world.root.getObjectByName('columns'); view.scene.add(guide.root);
  boot(0.48, T('准备车辆'));
  const cars = await CarsView.load(view.scene, world.query, (p: number, t: string) => boot(0.48 + 0.22 * p, t));
  const player = new PlayerCar(world.query), game = new Game(world.query, player, store()), input = new Input($('ui')), sound = new Sound(game.events), ui = new Ui($('ui'), game, world.query, input);
  sound.city = world.query; game.trial(localStorage.getItem('getaway.free') !== '0');   // for now every car may be driven; the settings lead to the career
  const cam = new ChaseCam(view.camera, world.query), fx = (view.scene.userData.floating = view.lighting.floating, new Fx(view.scene, world.query)), room = await Showroom.load?.() ?? new (Showroom as any)();
  const cabin = new Cockpit(view, cars), people = new People(view.scene), NOBODY: never[] = []; doing = T('准备画面');
  boot(0.74, T('准备画面'));

  let google: GoogleTiles | null = null;
  if (q.has('google')) { const M = await import('./google/mode'); if (!M.googleKey()) fail(T('还没有填谷歌密钥。请在 D:\\rally\\Getaway\\.env.local 里 VITE_GOOGLE_MAPS_KEY= 后面粘贴，保存后刷新。')); else google = await M.startGoogle(view, world).catch((x) => { fail(x); return null; }); }
  const resize = () => { const [w, h] = px.size(); view.resize(w, h); };
  addEventListener('resize', resize); addEventListener('orientationchange', () => setTimeout(resize, 300)); resize();

  let due = 0, nextLook = 0, looked = '';   // the garage's car on its way in; the cars fetched ahead
  let from: { x: number; z: number; heading: number } | null = null;   // the map editor's place
  let chosen = 0, sorry = false, manual = q.has('manual');
  let phase: Phase | '' = '', tier: SkyId | '' = '', shown = '', worn = '', last = performance.now(), fade = 1, crash = 0;
  const G = game.view;
  const hour = (): SkyId => (G.evening ? 'evening' : (G.raid?.tier ?? 'day'));
  const setTier = (t: SkyId) => { if (t !== tier) { tier = t; view.setTier(t); } };
  game.events.on('crash', (e) => { if (e.player) { cam.kick(clamp(e.force / 18, 0.05, 1)); crash = Math.max(crash, clamp(e.force / 30, 0, 0.5)); } if (e.force > 3) fx.sparks(e.x, e.y + 0.5, e.z, e.force); });
  const project = (() => { const v = new THREE.Vector3(); return (x: number, y: number, z: number): [number, number, boolean] => { v.set(x, y, z).project(view.camera); return [(v.x * 0.5 + 0.5) * innerWidth, (0.5 - v.y * 0.5) * innerHeight, v.z < 1 && v.z > 0]; }; })();
  const carMatrix = new THREE.Matrix4(), e = new THREE.Euler();

  // On the way into the map the loading picture stands until the player's car, its cabin (the driver's view must be there when it is asked for)
  // and the houses round it are there; time stands still behind it. Driven by hand (the tests) nobody waits, but for ?gate.
  const wait = { on: false, car: false, since: 0, frames: 0, up: false }, curtain = (on: boolean) => { const b = $('boot'); wait.up = on; b.style.transition = on ? 'none' : ''; b.style.display = 'flex'; b.style.opacity = on ? '1' : '0'; b.style.pointerEvents = on ? '' : 'none'; if (on) { bootAt = 0; $('ui').style.visibility = 'hidden'; } else { $('ui').style.visibility = ''; setTimeout(() => { if (!wait.up) b.style.display = 'none'; }, 700); } };
  const arrive = () => {
    const ms = performance.now() - wait.since, cabinIn = !!cabin.eye || cabin.failed; wait.frames++;
    if ((wait.car && cabinIn && wait.frames > 8 && (world.marks?.settled ?? true)) || ms > 120000) {
      wait.on = false; if (wait.up) curtain(false); fade = 1; cam.snap(); if (!cabin.eye) game.events.emit('alert', { text: T('车内视角没载入，切换镜头会重试'), tone: 'bad' }); return;
    }
    fade = 1; if (!wait.up && ms > 300) curtain(true); if (wait.up) boot(0.1 * (wait.car ? 1 : 0) + 0.8 * cabin.progress + 0.1 * Math.min(1, wait.frames / 60), !wait.car ? T('车辆进场') : !cabinIn ? T('载入车内') : T('载入街区'));
  };
  const enter = () => {
    phase = G.phase; doing = { garage: T('车库'), raid: T('出车中'), race: T('比赛'), result: T('结算') }[phase as string] ?? phase; const drive = phase === 'raid' || phase === 'race'; looked = ''; if (drive) ahead([]); if (from && phase === 'raid') { (game as any).put(from); from = null; }
    if (drive) { world.dressing.reset(); setTier(hour()); { const here = (wait.car = false, wait.frames = 0, wait.since = performance.now()); { const im = phase === 'raid' ? G.raid?.impound : null, foe = phase === 'race' ? BOSSES.find((b) => b.n === G.race?.boss) : im && !im.taken && im.livery.startsWith('cop:') ? im : null; void cars.setGuest(foe ?? null).catch((x) => console.error(x)).then(() => cars.setPlayer(player.model, player.paint, player.livery, player.rim)).catch((x) => console.error(x)).finally(() => { if (here === wait.since) wait.car = true; }); } wait.on = !manual || q.has('gate'); } worn = player.model + player.paint + player.livery; sound.setCar(player.model); cam.mode = G.profile.settings.camera; cam.snap(); fade = 1; }
    if (!drive) { wait.on = false; if (wait.up) curtain(false); }
    cars.show(phase !== 'garage'); if (!drive) { cabin.leave(); void cars.setGuest(null); } fx.root && (fx.root.visible = phase !== 'garage');
  };
  // ---- photo mode: 0 (src/ui/photo.ts). Nothing moves but the camera.
  const gnd = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 as any }, eyeAt = new THREE.Vector3(), aim = new THREE.Vector3();
  const free = (p: THREE.Vector3) => {   // not under the ground, nor out of the town
    const c = player.pos, d = Math.hypot(p.x - c.x, p.z - c.z), far = 600; if (d > far) { p.x = c.x + ((p.x - c.x) * far) / d; p.z = c.z + ((p.z - c.z) * far) / d; }
    p.y = clamp(p.y, world.query.ground(p.x, p.z, p.y, gnd).y + 0.15, c.y + 400);
  }, hall = (p: THREE.Vector3) => { p.set(clamp(p.x, -5.6, 5.6), clamp(p.y, 0.12, 3.4), clamp(p.z, -4.6, 5.6)); };
  const photoOn = (on: boolean) => {
    if (on === photo.active || photo.busy || wait.on || (on && G.phase === 'result')) return; ui.root.style.visibility = on ? 'hidden' : ''; $('touch').style.visibility = on ? 'hidden' : '';
    if (!on) { photo.exit(); if (G.phase !== 'garage') cam.snap(); LOOK.blur.value = LITE ? 0.35 : 0.5; guide.root.visible = phase === 'race'; return; }
    const inside = G.phase === 'garage', c = inside ? room.camera : view.camera; if (inside) { c.clearViewOffset(); c.updateProjectionMatrix(); } photo.enter(c, input.touch, inside ? hall : free);
  };
  const still = (dt: number) => {
    input.read(dt, false); input.endFrame(); photo.update(dt); LOOK.flash.value.set(0, 0, 0, 0); LOOK.blur.value = 0;
    if (phase === 'garage') { sound.update(dt, G, false, 0, room.camera.position); view.renderOther(0, room.scene, room.camera); return; }
    const c = view.camera, far = c.position.distanceTo(eyeAt.set(player.pos.x, player.pos.y, player.pos.z)) > 45; if (far) eyeAt.set(c.position.x, world.query.ground(c.position.x, c.position.z, c.position.y, gnd).y, c.position.z);
    c.getWorldDirection(aim); if (places) places.visible = false; guide.root.visible = false; view.lens.inCar = true;   // no water on this lens
    world.update(0, c, player.pos); cars.update(0, player, G.cars, c, Math.max(U.night.value as number, 0.4 * smooth(0.45, 0.9, game.weather.cloud))); fx.update(0, player, G.cars, c, G.raid?.smokes ?? []); sound.update(dt, G, false, U.rain.value as number, c.position);
    e.set(player.pitch, -player.heading, -player.roll, 'YXZ'); carMatrix.makeRotationFromEuler(e).setPosition(player.pos.x, player.pos.y, player.pos.z); cabin.update(0, false, player, 0.6, U.night.value as number); view.carVel.set(0, 0, 0);
    view.render(0, eyeAt, far ? Math.atan2(aim.x, -aim.z) : player.heading, carMatrix);
  };
  const photo: PhotoMode = new PhotoMode($('ui'), () => photoOn(!photo.active), async () => {
    const d = devicePixelRatio || 1, k = Math.min((LITE ? 1 : 2) * d, (LITE ? 2560 : 3840) / Math.max(innerWidth, innerHeight)); let blob: Blob | null = null;
    try {
      view.resize(Math.round((innerWidth * k) / 2) * 2, Math.round((innerHeight * k) / 2) * 2); await new Promise((r) => requestAnimationFrame(r)); still(0); still(0);
      blob = await new Promise<Blob | null>((r) => renderer.domElement.toBlob(r, 'image/png'));   // in the same task as the picture, or it is gone
    } finally { resize(); }
    if (!blob) throw new Error('no picture'); lastPhoto = blob; return handOver(blob, input.touch);
  });
  let lastPhoto: Blob | null = null; ui.onPhoto = () => photoOn(true);
  /** One frame of the world, dt seconds. Also the tests' clock. */
  const frame = (dt: number) => {
    if (G.phase !== phase) enter();
    if (photo.active) { still(dt); return; }
    if (wait.on) arrive();
    const playing = (phase === 'raid' || phase === 'race') && !G.paused && !wait.on, c = input.read(dt, playing, player.speed);
    if (phase === 'garage') {
      game.update(dt, c);
      const o = ui.showroom, key = o ? o.model + o.paint + o.livery + (o.rim ?? '') : '';
      if (o && key !== shown) { shown = key; chosen = performance.now(); const t = (due = performance.now()); void room.show(o.model, o.paint, o.livery, o.rim).catch((x) => console.error(x)).finally(() => { if (t === due) due = 0; }); sound.setCar(o.model); }
      ui.waiting(o && due && performance.now() - due > 250 ? carArrived(o.model) : -1);
      if (performance.now() > nextLook) { nextLook = performance.now() + 300; const L = ui.coming.slice(0, LITE ? 8 : 24), k = L.map((x) => x.model + x.livery + x.rim).join(); if (k !== looked) { looked = k; void Promise.all(L.map((x) => CarModel3.files(x.model, x.livery, x.rim))).then((f) => { if (k === looked) ahead(f.flat()); }).catch(() => {}); } }
      if (o && chosen && performance.now() - chosen > 1200) { chosen = 0; cabin.ahead(o.model); }   // while one looks round the garage its cabin comes in
      ui.update(dt, { project }); room.update(dt); sound.update(dt, G, false, 0, room.camera.position); input.endFrame();
      view.renderOther(dt, room.scene, room.camera); return;
    }
    if (playing) { if (c.press.horn) sound.horn(); if (c.press.camera) { cam.next(); game.cmd({ t: 'setting', key: 'camera', value: cam.mode }); } player.step(dt, c, game.mods()); game.update(dt, c); } else game.update(playing ? dt : 0, c);
    const look = player.model + player.paint + player.livery + player.rim; if (look !== worn) { worn = look; void cars.setPlayer(player.model, player.paint, player.livery, player.rim); sound.setCar(player.model); }
    const step = G.paused || wait.on ? 0 : dt;
    cars.player?.doors(G.raid?.doors[0] ?? 0, G.raid?.doors[1] ?? 0); people.update(step, G.raid?.people ?? NOBODY, view.camera.position);
    if (G.raid) { world.setBreakers(G.raid.breakers); world.setRoadblocks(G.raid.roadblocks); }
    guide.update(phase === 'race' ? G.race : null); if (places) places.visible = phase !== 'race';   // only the race's own lights then
    cabin.mph = !G.profile.settings.kmh; cabin.want(wait.on || cam.mode === CamMode.Driver, player.model); cam.eye = cabin.eye; if (cabin.failed && !wait.on && cam.mode === CamMode.Driver && !sorry) game.events.emit('alert', { text: T('车内视角没载入，切换镜头会重试'), tone: 'bad' }); sorry = cabin.failed;
    if (cam.mode !== G.profile.settings.camera) cam.mode = G.profile.settings.camera;   // chosen in the settings
    cam.update(step, player, player.nitro); view.camera.updateMatrixWorld(); view.carVel.set(player.vel.x, player.vel.y, player.vel.z); view.lens.inCar = cam.inside; view.lensOwn = cam.shown === CamMode.Above;
    google?.update(view.camera, view.screen.scene.height); world.update(step, view.camera, player.pos); if (playing && step && world.dressing.step(step, player.pos)) { sound.play('crash1', { gain: 0.35 }); cam.kick(0.12); }   // cones, boards and barrels fly
    if (phase === 'raid' || phase === 'race') setTier(hour());
    cars.update(step, player, G.cars, view.camera, Math.max(U.night.value as number, 0.4 * smooth(0.45, 0.9, game.weather.cloud))); fx.update(step, player, G.cars, view.camera, G.raid?.smokes ?? []);
    view.roofed = world.query.covered(player.pos.x, player.pos.y, player.pos.z); ui.update(dt, { project }); sound.update(dt, G, playing, (U.rain.value as number) * (view.roofed ? 0.15 : 1), view.camera.position); input.endFrame();
    // the eye: black at the start of a run, a dark pulse on a crash, blur with speed
    fade = damp(fade, 0, 2.2, dt); crash = damp(crash, 0, 4, dt); LOOK.flash.value.set(0, 0, 0, clamp(fade * 1.05 + crash, 0, 1)); LOOK.blur.value = LITE ? 0.35 : 0.5;
    e.set(player.pitch, -player.heading, -player.roll, 'YXZ'); carMatrix.makeRotationFromEuler(e).setPosition(player.pos.x, player.pos.y, player.pos.z);
    cabin.update(step, cam.inside, player, G.survival ? G.survival.fuel / Math.max(1, G.survival.tank) : 0.62, U.night.value as number); cabin.render();
    view.render(step, player.pos, player.heading, carMatrix);
  };

  view.lightning.onStrike = (d, energy, _n, pan) => sound.thunder(d, energy, pan); 
  // a wheel in standing water: heard from anywhere; of what a front one throws up in deep water a lump smashes on to the pane now and
  // then, on its side; a camera behind the car gets what the rear ones throw, the one on the bonnet what the front ones do
  let glassWait = 0;
  fx.onSplash = (much, front, left, first) => {
    const now = performance.now() / 1000, bonnet = cam.mode === CamMode.Bonnet; let lump = 0;
    if (cam.inside) { if (front && first && much > 0.55 && now > glassWait) { lump = Math.min(1, 0.45 + 0.6 * much); glassWait = now + 1.4 + 2.2 * Math.random(); cabin.splash(much, left, lump); } }
    else if (first && much > 0.3 && !view.lensOwn && front === bonnet) view.lens.splash(0.6 * much, left ? -0.6 : 0.6);
    sound.splash(much * (front ? 1 : 0.7), left, cam.inside, lump);
  };
  // snow settles on the city's own materials; the street and the cars have their own terms for it
  snowOnAll(world.root, (mesh, m) => (mesh.name === 'ground' || m.userData.ownSnow ? null : { leaves: /tree|leaf|foliage/i.test(mesh.name + mesh.parent?.name) }));
  if (!LITE && q.get('mirror') !== '0') { const m = (view.lighting.mirror = new Mirror(renderer, sky, view.lighting.whole)); for (const t of world.reflected()) m.add(t); }
  view.setTier('midnight'); tier = 'midnight';
  view.lens.prefill(); await warmUp(view, (p) => boot(0.74 + 0.25 * p, T('准备画面')), () => { world.update(0, view.camera, { x: 0, y: 0, z: 0 }); world.update(0, view.camera, { x: 0, y: 0, z: 0 }); }); view.lens.clear();
  boot(1, T('准备就绪')); view.weather = game.weather; tier = '';
  { const r = q.get('rain'), s = q.get('snow'); if (r === 'light' || r === 'heavy') game.weather.forced = { kind: r, power: 1 }; else if (s !== null) game.weather.forced = { kind: 'snow', power: s === 'light' ? 0.35 : 1 }; }
  // F5 clear, F6 rain, F7 snow, as in the rally game; F5 reloads the page as ever while not driving
  addEventListener('keydown', (e) => { if ((e.code === 'F5' || e.code === 'F6' || e.code === 'F7') && !e.ctrlKey && !e.shiftKey && !e.altKey && !e.metaKey && (G.phase === 'raid' || G.phase === 'race')) { e.preventDefault(); if (!e.repeat) game.weather.key(e.code); } });
  if (manual) for (const k of ['pointerdown', 'keydown']) addEventListener(k, (e) => { if (e.isTrusted && manual) { manual = false; last = performance.now(); } }, true);   // a person at the controls: the picture runs by itself
  const loop = (now: number) => {
    if (isDead()) return; requestAnimationFrame(loop); if (manual) return;
    const ms = now - last; if (LITE && ms < 1000 / 64) return; last = now;   // a 120 Hz screen gets 60
    if (document.hidden) return;
    if (phase && phase !== 'garage' && px.frame(ms)) resize();
    frame(Math.min(ms / 1000, 0.05));
  };
  Object.assign(window as any, { __game: { game, view, player, get google() { return google; }, city: world, cars, cam, cabin, fx, room, input, ui, photo, get lastPhoto() { return lastPhoto; }, sound, renderer, px, U, LOOK, MOODS, SKIES, QUALITY, frame, manual: (b: boolean) => { manual = b; last = performance.now(); },
    /** n frames back to back, each waited for; returns ms */
    run: async (n: number, dt = 1 / 60) => { const t = performance.now(); for (let i = 0; i < n; i++) { frame(dt); if (i % 4 === 3) await (renderer.backend as any).device.queue.onSubmittedWorkDone(); } return performance.now() - t; } } });
  requestAnimationFrame(loop);
  // from the map editor (dev/edit.html): at once at the wheel, in the street nearest to that place
  if ((import.meta as any).env?.DEV && q.get('at')) { const [x, z] = q.get('at')!.split(',').map(Number), r = world.query.nearestRoad(x, z, 300); from = { x: r?.x ?? x, z: r?.z ?? z, heading: r?.heading ?? 0 }; game.weather.forced = { kind: 'clear', power: 0 }; game.cmd({ t: 'start', tier: 'day' }); }
  setTimeout(() => { $('boot').style.opacity = '0'; setTimeout(() => { $('boot').querySelector('small')?.remove(); if (!wait.up) $('boot').style.display = 'none'; }, 700); (window as any).__ready = true; }, 200);
}
void main().catch(fail);
