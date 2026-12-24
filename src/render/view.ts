// The renderer as the game sees it: make it once with the city's fields, set a mood, draw a frame.
import * as THREE from 'three/webgpu';
import { LITE, QUALITY, by } from '../core/quality';
import { strain } from '../core/recover';
import { tally } from '../core/tally';
import { U, clearFrameLights } from './kit';
import { FieldData, Fields } from './fields';
import { Sky } from './sky';
import { thrift } from './upload';
import { Lighting } from './lighting';
import { LOOK, Screen } from './screen';
import { Glows } from './glows';
import { Rain } from './rain';
import { LensWeather } from './lensRain';
import { MOODS, type Mood, type SkyId, applyMood, prepareTier, weatherMood } from './moods';
import { Snowfall } from './snow';
import { Lightning } from './lightning';
import type { TierId, WeatherView } from '../core/types';

export async function makeRenderer(canvasHost: HTMLElement): Promise<THREE.WebGPURenderer> {
  // desktops: the light needs a few more textures per material than the smallest number every device has
  const most = LITE ? 0 : ((await navigator.gpu?.requestAdapter({ powerPreference: 'high-performance' }).catch(() => null))?.limits.maxSampledTexturesPerShaderStage ?? 0), requiredLimits = most > 16 ? { maxSampledTexturesPerShaderStage: Math.min(most, 32) } : {};
  const r = new THREE.WebGPURenderer({ antialias: false, requiredLimits, alpha: false, depth: false, trackTimestamp: new URLSearchParams(location.search).has('gpu'), powerPreference: 'high-performance' } as any);
  await r.init(); tally((r.backend as any).device); await thrift(r);
  r.toneMapping = THREE.NoToneMapping; r.outputColorSpace = THREE.LinearSRGBColorSpace;   // render/screen prints the picture itself
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false;
  canvasHost.append(r.domElement); return r;
}
/** Pixels: at most 2 per CSS pixel and ~1.35 million on phones; a step down when frames stay slow. */
export class Pixels {
  scale = 1; private sum = 0; private n = 0; private slow = 0;
  size(): [number, number] {
    const d = Math.min(devicePixelRatio || 1, 2), w = innerWidth, h = innerHeight, budget = by(1.35e6, 3.2e6, 8e6) * [1, 0.72, 0.5][strain], k = Math.min(d, Math.sqrt(budget / (w * h))) * this.scale;
    return [Math.max(2, Math.round((w * k) / 2) * 2), Math.max(2, Math.round((h * k) / 2) * 2)];
  }
  /** ms of a played frame; true: the size changed */
  frame(ms: number) {
    if (ms > 200 || QUALITY === 'ultra') return false;
    this.sum += ms; if (++this.n < 90) return false;
    const mean = this.sum / this.n; this.sum = this.n = 0;
    if (mean > 18.4 && this.scale > 0.62) { if (++this.slow >= 2) { this.slow = 0; this.scale *= 0.88; return true; } } else this.slow = 0;
    return false;
  }
}

export class View {
  readonly scene = new THREE.Scene(); readonly camera = new THREE.PerspectiveCamera(58, 1, 0.25, 26000);
  /** the player is under a street (city/below.ts): no rain falls there */ roofed = false;
  readonly fields: Fields; readonly lighting: Lighting; readonly screen: Screen; readonly glows: Glows; readonly rain: Rain; readonly lens: LensWeather;
  /** the player's car's velocity: what moves the water on lens and windscreen */
  readonly carVel = new THREE.Vector3(); lensOwn = false;
  readonly snowfall: Snowfall; readonly lightning = new Lightning();
  /** the game's weather; null: the tiers' fixed moods (test pages, the loading screen) */
  weather: WeatherView | null = null; /** everything visible once, for its shaders */ warming = false; private tier: SkyId = 'day'; private live = false;
  mood: Mood = MOODS.day; private focus = new THREE.Vector3(); private ahead = new THREE.Vector3();
  constructor(readonly renderer: THREE.WebGPURenderer, data: FieldData, readonly sky: Sky) {
    this.fields = new Fields(renderer, data); this.lighting = new Lighting(renderer, this.fields, sky); this.screen = new Screen(renderer, this.fields, sky);
    this.lighting.attach(this.scene); this.scene.add(sky.dome); this.rain = new Rain(this.lighting); this.scene.add(this.rain.root); this.snowfall = new Snowfall(this.lighting); this.scene.add(this.snowfall.mesh, this.lightning.bolt);
    this.lens = new LensWeather(this.screen.lightTexture, this.screen.graded); this.screen.lens = (seen) => this.lens.composite(seen); this.screen.build();
    this.glows = new Glows(data.lamps); this.scene.add(this.glows.mesh, this.glows.fixed);
  }
  setTier(t: SkyId) {
    this.tier = t; this.lightning.clear(); this.live = !!this.weather;
    if (this.weather) { prepareTier(t, this.lighting); this.mood = weatherMood(t, this.weather, this.lighting); } else { this.mood = MOODS[t]; applyMood(this.mood, this.lighting); }
  }
  resize(w: number, h: number) { this.renderer.setPixelRatio(1); this.renderer.setSize(w, h, false); this.screen.setSize(w, h); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); }
  /** Everything has moved and called light() / glow(): draw. */
  render(dt: number, focus: { x: number; y: number; z: number }, heading: number, carMatrix: THREE.Matrix4 | null) {
    const r = this.renderer; r.info.reset();
    U.time.value = (U.time.value + dt) % 3600; U.dt.value = dt; this.focus.set(focus.x, focus.y, focus.z); (U.focus.value as THREE.Vector3).copy(this.focus);
    this.camera.updateMatrixWorld(); this.lighting.update(this.focus, this.ahead.set(Math.sin(heading), 0, -Math.cos(heading)));
    if (this.weather && this.live) this.mood = weatherMood(this.tier, this.weather, this.lighting);
    this.rain.update(dt, this.camera, this.warming); this.snowfall.update(dt, this.camera, this.warming); this.lightning.update(dt, this.camera, U.rain.value as number, U.night.value as number); if (this.warming) this.lightning.bolt.visible = true;
    // rain on the lens: its water goes with the car, from the helicopter with the camera's own turning only
    const wet = this.lens.inCar || this.roofed ? 0 : U.rain.value; if (this.lensOwn) this.lens.updateOwn(dt, this.camera, wet); else { this.lens.own(false); this.lens.update(dt, this.camera, this.carVel, 0, this.carVel.dot(this.ahead.set(Math.sin(heading), 0, -Math.cos(heading))), wet); }
    this.lens.render(r, this.screen.scene.width, this.screen.scene.height);
    this.ahead.set(Math.sin(heading), 0, -Math.cos(heading)); this.lighting.mirror?.update(this.focus); this.glows.update(); this.glows.fixed.visible = this.mood.night > 0; this.fields.drawFrame(this.focus);
    r.setRenderTarget(this.screen.scene); r.setClearColor(0, 1); r.render(this.scene, this.camera); r.setRenderTarget(null);
    this.screen.render(this.camera, carMatrix, this.mood.wet > 0); this.lens.hasFrame = true; clearFrameLights();
  }
  /** The garage: its own scene, lights and camera. */
  renderOther(dt: number, scene: THREE.Scene, camera: THREE.PerspectiveCamera) {
    const r = this.renderer, [w, h] = [this.screen.scene.width, this.screen.scene.height]; r.info.reset(); U.time.value = (U.time.value + dt) % 3600; U.dt.value = dt; U.snow.value = 0;   // a dry hall
    if (Math.abs(camera.aspect - w / h) > 1e-4) { camera.aspect = w / h; camera.updateProjectionMatrix(); }
    camera.updateMatrixWorld(); r.setRenderTarget(this.screen.scene); r.setClearColor(0, 1); r.render(scene, camera); r.setRenderTarget(null);
    this.screen.renderPlain(); clearFrameLights();
  }
  get blur() { return LOOK.blur; }
}
export { LITE };
