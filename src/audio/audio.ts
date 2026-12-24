// All the game's sound. Three worklets (engine, the bed of continuous noises, the score) and one buffer source per event, through one limiter.
import engineUrl from './engineWorklet.ts?worker&url';
import bedUrl from './bedWorklet.ts?worker&url';
import musicUrl from './musicWorklet.ts?worker&url';
import enginesUrl from './engines.json?url';
import PaintWorker from './paintWorker.ts?worker';
import type { Bus } from '../core/events.ts';
import { clamp, damp } from '../core/math.ts';
import { Surface, type CarBody, type CarModel, type CityQuery, type GameEvents, type GameView, type Ground, type V3 } from '../core/types.ts';
import { P, P_SIZE, SIRENS, SIREN_N } from './bed.ts';
import { MORE } from '../vehicle/more.ts';
import type { Mood } from './music.ts';
import { SR, type SoundName } from './oneshots.ts';

/** The 328i has no simulation of its own: the 330i's straight six (N53, the same E90) stands in. */
export const ENGINE_KEYS: Record<CarModel, string> = { altima: 'altima35', bmw: '330i', s4: 's4b6', mazda3: 'mazda3sky25', s3: 's3ea888', wrx: 'impreza24', m5: 'bmwv8', a7l: 'rs5', a3rally: 'a3sp3', ...Object.fromEntries(Object.entries(MORE).map(([k, m]) => [k, m.engine])) };
/** Levels of the groups before the limiter. */
export const LEVEL = { engine: 0.62, bed: 0.8, sfx: 0.85, music: 0.62, master: 0.9 };
type EngineData = { preset: unknown; tables: unknown; voicing: unknown; torque: unknown };
let lib: Promise<Record<string, EngineData>> | null = null;
const more = new Map<string, Promise<EngineData>>();
/** One engine's sound: the first ones come together, those of the imported cars each on its own. */
const engineOf = (k: string): Promise<EngineData> => engineLib().then((l) => { if (l[k]) return l[k]; let p = more.get(k); if (!p) { p = fetch(`/vehicle/engines/${k}.json`).then((r) => { if (!r.ok) throw new Error(r.statusText); return r.json(); }); p.catch(() => more.delete(k)); more.set(k, p); } return p; });
/** The eight engines, taken out of the rally game's library of 124 (public/enginesim) into engines.json. */
export const engineLib = () => (lib ??= fetch(enginesUrl).then((r) => r.json()));

interface Play { gain?: number; rate?: number; pan?: number; at?: number; far?: number }

export class Sound {
  /** Give it the city and the tyres know what they roll on; without it everything is asphalt. */
  city: CityQuery | null = null;
  ctx: AudioContext | null = null;
  private master!: GainNode; private sfx!: GainNode; private bedG!: GainNode; private engG!: GainNode; private musG!: GainNode; private musLp!: BiquadFilterNode;
  private engine: AudioWorkletNode | null = null; private bed: AudioWorkletNode | null = null; private music: AudioWorkletNode | null = null;
  private raw = new Map<string, { l: Float32Array; r: Float32Array }>(); private bufs = new Map<string, AudioBuffer>(); private live = 0;
  private model: CarModel = 'altima'; private sent: CarModel | '' = ''; private muted = false; private p = new Float32Array(P_SIZE); private odd = 0;
  private gear = 0; private shiftT = 0; private scrape = 0; private nitro = false; private slot = new Int32Array(SIRENS).fill(-1); private near: CarBody[] = [];
  private mood: Mood = 'off'; private moodKey = ''; private bustT = 0; private quiet = 0; private duck = 1; private crashT = 0; private randomT = 12; private now = 0;
  private cam: V3 = { x: 0, y: 0, z: 0 }; private face = 0; private player: V3 = { x: 0, y: 0, z: 0 }; private ground: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: Surface.Asphalt };

  constructor(events: Bus<GameEvents>) {
    if (typeof window === 'undefined') return;
    // iOS lets sound begin only inside a gesture, and takes it away again on a call or a tab switch: every gesture asks for it
    const unlock = () => this.unlock();
    for (const t of ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown']) window.addEventListener(t, unlock, { capture: true, passive: true });
    document.addEventListener('visibilitychange', () => { if (!this.ctx) return; if (document.hidden) void this.ctx.suspend().catch(() => {}); else if (!this.muted) void this.ctx.resume().catch(() => {}); });
    addEventListener('pageshow', () => { if (this.ctx && !this.muted) void this.ctx.resume().catch(() => {}); });
    const w = new PaintWorker(); w.onmessage = (e: MessageEvent<{ name: string; l: Float32Array; r: Float32Array }>) => { this.raw.set(e.data.name, e.data); };
    void engineLib(); this.wire(events);
  }
  get running() { return this.ctx?.state === 'running'; }
  /** Inside a gesture: makes or wakes the context, synchronously. */
  unlock() {
    if (this.ctx) { if (this.ctx.state !== 'running' && !this.muted && !document.hidden) void this.ctx.resume().catch(() => {}); return; }
    try { const s = (navigator as { audioSession?: { type: string } }).audioSession; if (s) s.type = 'playback'; } catch { /* older Safari */ }
    const c = (this.ctx = new AudioContext({ latencyHint: 'interactive' })), G = (v: number, to: AudioNode) => { const g = c.createGain(); g.gain.value = v; g.connect(to); return g; };
    void c.resume().catch(() => {});
    const lim = c.createDynamicsCompressor(); lim.threshold.value = -9; lim.knee.value = 5; lim.ratio.value = 14; lim.attack.value = 0.002; lim.release.value = 0.16; // the last guard: straight up to 0.8, then rounded off
    const clip = c.createWaveShaper(), curve = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const x = (i / 512 - 1) * 2, a = Math.abs(x); curve[i] = Math.sign(x) * (a < 0.8 ? a : 0.8 + 0.19 * Math.tanh((a - 0.8) / 0.19)); } clip.curve = curve; const half = G(0.5, clip); lim.connect(half); clip.connect(c.destination);
    this.master = G(this.muted ? 0 : LEVEL.master, lim); this.sfx = G(LEVEL.sfx, this.master); this.bedG = G(LEVEL.bed, this.master); this.engG = G(0, this.master); this.musG = G(LEVEL.music, this.master);
    this.musLp = c.createBiquadFilter(); this.musLp.type = 'lowpass'; this.musLp.frequency.value = 18000; this.musLp.connect(this.musG);
    const node = (name: string, url: string, to: AudioNode) => c.audioWorklet.addModule(url).then(() => { const n = new AudioWorkletNode(c, name, { numberOfInputs: 0, outputChannelCount: [2] }); n.connect(to); return n; });
    void node('music', musicUrl, this.musLp).then((n) => { this.music = n; this.moodKey = ''; }).then(() => node('bed', bedUrl, this.bedG)).then((n) => { this.bed = n; }).then(() => node('engine-sim', engineUrl, this.engG)).then((n) => { this.engine = n; n.port.onmessage = (e) => { if (e.data !== 'ready') console.error('[engine]', e.data); }; this.sendCar(); }).catch((e) => console.error('[audio]', e));
  }
  setCar(m: CarModel) { this.model = m; this.sendCar(); }
  private sendCar() { const m = this.model; if (!this.engine || this.sent === m) return; this.sent = m; void engineOf(ENGINE_KEYS[m]).then((d) => { if (this.model === m) this.engine!.port.postMessage({ type: 'init', ...d }); }, () => { this.sent = ''; }); }
  setMuted(b: boolean) {
    if (b === this.muted) return; this.muted = b; const c = this.ctx; if (!c) return;
    this.master.gain.setTargetAtTime(b ? 0 : LEVEL.master, c.currentTime, 0.04);
    if (!b) void c.resume().catch(() => {}); else setTimeout(() => { if (this.muted) void c.suspend().catch(() => {}); }, 300);
  }
  ui(kind: 'tap' | 'buy' | 'deny' | 'equip') { this.play(kind === 'buy' ? 'cash' : kind, { gain: kind === 'tap' ? 0.5 : 0.75 }); }
  horn() { this.play('horn', { gain: 0.7 }); }
  /** Thunder of a strike dist metres away, when its sound has come; energy ~1. */
  thunder(dist: number, energy: number, pan: number) { const near = dist < 1500; this.play(near ? 'thunder' : 'thunderFar', { gain: Math.min(1, energy * (near ? 1.05 - dist / 3000 : 0.75 * Math.exp(-(dist - 1500) / 5000))), pan: pan * 0.6, rate: 0.9 + 0.2 * Math.random(), at: Math.min(14, dist / 343), far: near ? dist * 0.12 : 0 }); }
  /** A wheel runs into standing water, much 0 .. 1; inside: heard from the driver's seat; lump: how much of it smashes on to the windscreen. */
  splash(much: number, left: boolean, inside = false, lump = 0) {
    if (this.now - this.splashT < 0.12 && !lump) return; this.splashT = this.now;
    this.play(lump ? 'splashGlass' : inside ? 'splashIn' : much > 0.5 ? 'splash' : 'splashLow', { gain: 0.15 + 0.65 * Math.max(much, lump * 0.9), rate: 1.12 - 0.24 * much + 0.1 * Math.random(), pan: left ? -0.45 : 0.45 });
  }
  private splashT = 0;

  // ------------------------------------------------------------------ one buffer source per event
  play(name: SoundName, o: Play = {}) {
    const c = this.ctx; if (!c || c.state !== 'running' || this.live > 22) return;
    const twin = this.raw.has(name + '_') && Math.random() < 0.5 ? name + '_' : name; let b = this.bufs.get(twin);
    if (!b) { const d = this.raw.get(twin); if (!d) return; b = c.createBuffer(2, d.l.length, SR); b.copyToChannel(d.l as Float32Array<ArrayBuffer>, 0); b.copyToChannel(d.r as Float32Array<ArrayBuffer>, 1); this.bufs.set(twin, b); if (this.raw.has(name + '_') || twin === name) { d.l = d.r = new Float32Array(0); } }
    const s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.playbackRate.value = o.rate ?? 1; g.gain.value = o.gain ?? 1; let end: AudioNode = s;
    if (o.far && o.far > 40) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 9000 / (1 + o.far / 45); end.connect(f); end = f; }
    if (o.pan) { const p = c.createStereoPanner(); p.pan.value = clamp(o.pan, -1, 1); end.connect(p); end = p; }
    end.connect(g).connect(this.sfx); this.live++; s.onended = () => { this.live--; g.disconnect(); }; s.start(c.currentTime + (o.at ?? 0));
  }
  private pan = 0;
  /** Bearing and distance from the listener; the picture looks the way the car points. */
  private place(x: number, z: number) { const dx = x - this.cam.x, dz = z - this.cam.z, d = Math.hypot(dx, dz); this.pan = d > 1 ? ((dx * Math.cos(this.face) + dz * Math.sin(this.face)) / d) * Math.min(1, d / 8) : 0; return d; }
  private at(name: SoundName, x: number, z: number, gain: number, o: Play = {}) { const d = this.place(x, z); this.play(name, { ...o, gain: gain / (1 + d / 28), pan: this.pan * 0.85, far: d, at: (o.at ?? 0) + Math.min(0.6, d / 343) }); }
  private wire(ev: Bus<GameEvents>) {
    const r = (a: number, b: number) => a + (b - a) * Math.random(), hush = (s: number) => { this.quiet = Math.max(this.quiet, s); };
    ev.on('ui', (e) => this.ui(e.kind));
    ev.on('crash', (e) => {
      const f = e.force; if (e.player) this.scrape = Math.max(this.scrape, clamp(f / 13, 0.15, 1)); if (this.now - this.crashT < 0.07 && f < 9) return; this.crashT = this.now;
      const n: SoundName = f < 5 ? 'crash1' : f < 12 ? 'crash2' : 'crash3', lv = f < 5 ? 0.25 + f * 0.09 : f < 12 ? 0.5 + (f - 5) * 0.05 : Math.min(1, 0.8 + (f - 12) * 0.015);
      if (e.player) { this.play(n, { gain: lv, rate: r(0.9, 1.1) }); if (f > 8) this.play('boom', { gain: Math.min(0.9, f / 26) }); } else this.at(n, e.x, e.z, lv * 0.9, { rate: r(0.88, 1.08) });
    });
    ev.on('nearMiss', (e) => this.play('whoosh', { gain: clamp(e.speed / 55, 0.4, 0.95), rate: clamp(e.speed / 38, 0.8, 1.5), pan: e.side * 0.75 }));
    ev.on('pickup', (e) => this.play(e.legal ? 'door' : 'bagIn', { gain: 0.8 }));
    ev.on('dropoff', () => { this.play('door', { gain: 0.7 }); this.play('cash', { gain: 0.8, at: 0.28 }); this.play('drop', { gain: 0.6, at: 0.3 }); });
    ev.on('jackpot', () => { hush(4.2); this.play('jackpot', { at: 0.12 }); });
    ev.on('heat', (e) => { if (e.to >= 4.5 && e.from < 4.5) { hush(1.6); this.play('braam', { gain: 0.95 }); } else if (Math.floor(e.to) > Math.floor(e.from) || (e.from === 0 && e.to > 0.5)) this.play('heat', { gain: 0.7, rate: 1 + 0.04 * Math.floor(e.to) }); });
    ev.on('pursuit', (e) => { if (e.state === 'CHASE') this.play('radio', { gain: 0.6, rate: r(0.92, 1.1), at: 0.25 }); else if (e.state === 'CLEAR') this.play('clear', { gain: 0.75 }); });
    ev.on('misfire', () => this.play('misfire', { gain: 0.85, rate: r(0.9, 1.1) })); ev.on('stall', () => this.play('stall', { gain: 0.9 }));
    ev.on('crank', (e) => { this.play('crank', { gain: 0.9, rate: r(0.94, 1.06) }); if (e.ok) this.play('catch', { gain: 0.9, at: 0.16 }); });
    ev.on('puncture', () => this.play('puncture', { gain: 1 })); ev.on('smoke', () => this.play('smoke', { gain: 0.8 })); ev.on('painted', () => this.play('spray', { gain: 0.9 })); ev.on('refuelled', () => this.play('fuel', { gain: 0.8 }));
    ev.on('breaker', (e) => this.at('breaker', e.poi.x, e.poi.z, 1.1)); ev.on('roadblock', () => this.play('radio', { gain: 0.55, rate: r(0.9, 1.05) })); ev.on('steal', () => this.play('heat', { gain: 0.6, rate: 1.12 }));
    ev.on('countdown', (e) => { if (e.n > 0) this.play('count', { gain: 0.85 }); else this.play('go', { gain: 0.95 }); }); ev.on('checkpoint', () => this.play('gate', { gain: 0.75 }));
    ev.on('end', (e) => { hush(3.4); if (e.outcome === 'extracted') this.play('safe', { gain: 0.95, at: 0.1 }); else if (e.outcome === 'race-won') this.play('win', { gain: 0.95, at: 0.1 }); else if (e.outcome === 'towed') this.play('door'); else { if (e.outcome === 'wrecked') { this.play('crash3'); this.play('boom', { gain: 0.9 }); } this.play('lost', { gain: 0.95, at: 0.2 }); } });
  }

  // ------------------------------------------------------------------ every frame
  update(dt: number, v: GameView, playing: boolean, rain: number, camera: V3) {
    this.now += dt; this.setMuted(v.profile.settings.muted); const c = this.ctx; if (!c || c.state !== 'running') return;
    const pl = v.player, on = playing && !v.paused && (v.phase === 'raid' || v.phase === 'race'), s = v.survival, sp = Math.abs(pl.speed), t = c.currentTime;
    this.cam.x = camera.x; this.cam.y = camera.y; this.cam.z = camera.z; this.face = pl.heading; this.player.x = pl.pos.x; this.player.z = pl.pos.z;
    // engine
    if (pl.model !== this.model) this.setCar(pl.model);
    if (pl.gear !== this.gear) { if (pl.gear > 1 && this.gear > 0) this.shiftT = 0.13; this.gear = pl.gear; } this.shiftT -= dt;
    const alive = on && !s?.stalled && pl.rpm > 250;
    this.engine?.port.postMessage({ type: 'input', on, pov: v.profile.settings.camera === 2 ? 'cockpit' : 'chase', input: { Rpm: Math.max(250, pl.rpm), Throttle: s && s.misfire > 0 ? 0 : clamp(pl.throttle, 0, 1), SpeedMs: sp, Gear: Math.max(0, pl.gear), Ignition: alive, Shifting: this.shiftT > 0 } });
    this.engG.gain.setTargetAtTime(on ? LEVEL.engine : 0, t, 0.06);
    // events that last
    if (pl.nitro && !this.nitro && on) this.play('nitro', { gain: 0.8 }); this.nitro = pl.nitro; this.scrape = Math.max(0, this.scrape - dt * 2.4);
    if (on && (this.randomT -= dt) <= 0) { const night = v.raid && v.raid.tier !== 'day', x = Math.random() * 1.6 - 0.8; this.randomT = night ? 45 + Math.random() * 90 : 14 + Math.random() * 32; if (!night || Math.random() < 0.45) this.play('farHorn', { gain: 0.35 + 0.3 * Math.random(), pan: x, rate: 0.88 + 0.25 * Math.random() }); else this.play('train', { gain: 0.6, pan: x, rate: 0.95 + 0.08 * Math.random() }); }
    if (++this.odd & 1) this.bedParams(v, on, rain, sp);
    this.score(dt, v, on, sp);
  }
  private bedParams(v: GameView, on: boolean, rain: number, sp: number) {
    const p = this.p, pl = v.player, s = v.survival, garage = v.phase === 'garage'; p.fill(0); p[P.gain] = v.paused ? 0 : 1; p[P.night] = v.raid && v.raid.tier !== 'day' ? 1 : garage ? 1 : 0; p[P.city] = garage ? 0.35 : 1; p[P.rain] = garage ? rain * 0.25 : rain; p[P.roof] = garage ? 0.9 : v.profile.settings.camera === 1 ? 0.55 : 0.22;
    if (on) {
      let f: Surface = Surface.Asphalt; if (this.city && !pl.airborne) f = this.city.ground(pl.pos.x, pl.pos.z, pl.pos.y, this.ground).surface; const w = pl.airborne ? 0 : 1;
      p[P.speed] = sp; p[f === Surface.Gravel ? P.gravel : f === Surface.Dirt ? P.dirt : f === Surface.Grass ? P.grass : P.asphalt] = w; p[P.slip] = pl.airborne ? 0 : pl.slip; p[P.lock] = pl.handbrake; p[P.wet] = clamp(Math.max(rain * 1.6, v.weather?.wet ?? 0), 0, 1); p[P.air] = sp; p[P.nitro] = pl.nitro ? 1 : 0;
      const flat = !!s && s.puncture > 0; p[P.flap] = flat ? Math.min(1, sp / 9) : 0; p[P.scrape] = Math.min(1, sp / 6 + 0.2) * Math.max(this.scrape, flat ? 0.3 : 0);
      this.traffic(v);
    }
    this.bed?.port.postMessage(p);
  }
  private traffic(v: GameView) {
    const p = this.p, pl = v.player, near = this.near; let best = 34, pass: CarBody | null = null, pan = 0; near.length = 0;
    for (const c of v.cars) {
      const dx = c.pos.x - this.cam.x, dz = c.pos.z - this.cam.z, d2 = dx * dx + dz * dz;
      if (c.siren && d2 < 160000) near.push(c); if (d2 < best * best) { best = Math.sqrt(d2); pass = c; }
    }
    if (pass) { this.place(pass.pos.x, pass.pos.z); pan = this.pan; const rel = Math.hypot(pass.vel.x - pl.vel.x, pass.vel.z - pl.vel.z); p[P.passGain] = (1 - best / 34) ** 1.6 * Math.min(1, rel / 24) * 0.5; p[P.passPan] = pan; p[P.passRate] = Math.min(1, rel / 45); }
    // the four nearest sirens; a car keeps its voice as long as it is one of them
    const d = (c: CarBody) => (c.pos.x - this.cam.x) ** 2 + (c.pos.z - this.cam.z) ** 2; if (near.length > SIRENS) { near.sort((a, b) => d(a) - d(b)); near.length = SIRENS; }
    for (let i = 0; i < SIRENS; i++) if (this.slot[i] >= 0 && !near.some((c) => c.id === this.slot[i])) this.slot[i] = -1;
    for (const c of near) { let i = this.slot.indexOf(c.id); if (i < 0) { i = this.slot.indexOf(-1); if (i < 0) continue; this.slot[i] = c.id; }
      const r = Math.max(1, this.place(c.pos.x, c.pos.z)), o = P.siren + i * SIREN_N, ux = (c.pos.x - this.cam.x) / r, uz = (c.pos.z - this.cam.z) / r, away = (c.vel.x - pl.vel.x) * ux + (c.vel.z - pl.vel.z) * uz;
      p[o] = 0.85 / (1 + r / 20) ** 1.25 / Math.sqrt(near.length); p[o + 1] = this.pan; p[o + 2] = 343 / (343 + clamp(away, -90, 90)); p[o + 3] = r < 45 || c.role === 'interceptor' ? 1 : 0; p[o + 4] = 1 / (1 + r / 70); }
  }
  private score(dt: number, v: GameView, on: boolean, sp: number) {
    const r = v.raid, t = this.ctx!.currentTime; if (this.quiet > 0) this.quiet -= dt;
    this.bustT = r && r.bust > 0.22 ? 1.2 : this.bustT - dt;
    const m: Mood = v.phase === 'garage' || v.phase === 'result' ? 'garage' : v.race ? (v.race.countdown > 0 ? 'off' : 'race') : r?.pursuit === 'CHASE' ? (this.bustT > 0 ? 'bust' : 'chase') : 'calm';
    const heat = Math.round(((r ? r.heat / 5 : 0.6) * 0.7 + Math.min(1, sp / 65) * 0.3) * 20) / 20, key = m + heat; this.mood = m;
    if (key !== this.moodKey && this.music) { this.moodKey = key; this.music.port.postMessage({ mood: m, heat }); }
    // the engine speaks first; paused, the score goes behind a door
    const load = on ? clamp(v.player.throttle, 0, 1) * clamp(v.player.rpm / Math.max(1, v.player.redline), 0, 1) : 0;
    this.duck = damp(this.duck, this.quiet > 0 ? 0.12 : v.paused ? 0.5 : 1 - 0.42 * load, this.quiet > 0 ? 9 : 2.5, dt);
    this.musG.gain.setTargetAtTime(LEVEL.music * this.duck, t, 0.05); this.musLp.frequency.setTargetAtTime(v.paused ? 420 : 18000, t, 0.12);
  }
}
