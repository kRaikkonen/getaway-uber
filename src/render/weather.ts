// The weather's state, without a picture: which weather it is, and the slow things that follow it (clouds, rain, wet streets, standing water,
// snow on the ground). The game owns one and steps it (src/game); the picture (moods, rain, sky, materials), the sound and the grip read it.
// Rates after the original's rainState / season / randomWeather. Runs in Node: no three here.
import { T } from '../core/lang.ts';
import { Rng, clamp, smooth } from '../core/math.ts';
import type { TierId, WeatherKind, WeatherSetting, WeatherView } from '../core/types.ts';

export const WEATHER_NAMES: Record<WeatherSetting, string> = { random: T('随机'), clear: T('晴'), light: T('小雨'), heavy: T('大雨'), snow: T('下雪') };
/** Snow is off until it looks better (user, 12-23): not in the dice, the settings or on F7. ?snow= still shows it for work on it. */
export const SNOW_ON: boolean = false;
export const WEATHER_KINDS: readonly WeatherSetting[] = SNOW_ON ? ['random', 'clear', 'light', 'heavy', 'snow'] : ['random', 'clear', 'light', 'heavy'];
const falls = (k: WeatherKind) => SNOW_ON || k !== 'snow';
/** Seconds. */
const R = { rain: 10, flakes: 8, sky: 5, wetLight: 60, dry: 240, dryNight: 420, fillLight: 420, fillHeavy: 150, drain: 720, cover: 38, melt: 300, meltRain: 80 };
const LIGHT = 0.35;
/** A light rain is already mostly overcast (the original's RainMath.Overcast). */
const overcastOf = (i: number) => clamp(Math.sqrt(clamp(i, 0, 1) / LIGHT) * 0.75 + i * 0.25, 0, 1);
const to = (v: number, t: number, d: number) => (Math.abs(t - v) <= d ? t : v + Math.sign(t - v) * d);

export class Weather implements WeatherView {
  kind: WeatherKind = 'clear';
  /** how hard it falls: rain 0.35 light, 1 heavy; flakes the same for snow */
  rain = 0; flakes = 0;
  /** 0 dry .. 1 soaked surfaces; water: how full the hollows and gutters stand; snow: the cover on ground, roofs, trees, cars */
  wet = 0; water = 0; snow = 0;
  /** 0 the clear sky of the hour .. 1 closed cloud */
  cloud = 0;
  /** strength of the snow asked for: 0.35 light, 1 heavy */
  power = 1;
  /** Another weather was chosen in play: the message for the player. */
  onChange: ((text: string) => void) | null = null;
  /** ?rain= / ?snow=: every run starts with it and keeps it. */
  forced: { kind: WeatherKind; power: number } | null = null;
  private random = false; private timer = 0; private last: WeatherKind | '' = ''; private rng = new Rng(1); private night = false;

  /** A run begins: the chosen weather stands at once. Random is dry four times in five, as the city mostly is, and always after a run that ended in rain. */
  start(tier: TierId, setting: WeatherSetting, seed: number) {
    this.rng = new Rng(seed ^ 0x57ea7e4); this.night = tier !== 'day'; this.random = !this.forced && setting === 'random'; this.power = 1;
    let k: WeatherKind;
    if (this.forced) { k = this.forced.kind; this.power = this.forced.power; }
    else if (setting !== 'random') k = falls(setting) ? setting : 'clear';
    else k = this.last !== '' && this.last !== 'clear' || this.rng.next() < 0.8 ? 'clear' : this.shower();
    this.kind = this.last = k; this.timer = this.span(); this.snap();
    // the state of siege starts on streets still wet from the last rain
    if (k === 'clear' && tier === 'redalert') { this.wet = 0.5; this.water = 0.35; }
  }
  /** Which wet weather: two in three light rain. */
  private shower(): WeatherKind { const pool = (['light', 'light', 'heavy', 'snow'] as const).filter((x) => falls(x)); return this.rng.pick(pool); }
  /** Seconds until the weather may turn: a shower passes, dry weather lasts. */
  private span() { return this.kind === 'clear' ? this.rng.range(240, 420) : this.rng.range(90, 150); }
  private get fall() { return this.kind === 'light' ? LIGHT : this.kind === 'heavy' ? 1 : 0; }
  private get drift() { return this.kind === 'snow' ? this.power : 0; }
  /** The values this weather comes to, at once. */
  snap() {
    this.rain = this.fall; this.flakes = this.drift; this.cloud = this.sky(); const s = this.kind === 'snow';
    this.wet = this.rain > 0 ? 1 : s ? 0.45 : 0; this.water = this.kind === 'heavy' ? 0.75 : this.kind === 'light' ? 0.35 : 0; this.snow = s ? (this.power < 0.6 ? 0.4 : 0.8) : 0;
  }
  private sky() { return Math.max(overcastOf(this.rain), clamp(this.flakes * 2.4, 0, 1)); }
  set(kind: WeatherKind, power = 1, say = true) { if (kind === this.kind && power === this.power) return; this.kind = this.last = kind; this.power = power; if (say) this.onChange?.(T`天气：${kind === 'snow' ? (power < 0.6 ? T('小雪') : T('大雪')) : WEATHER_NAMES[kind]}`); }
  /** The setting was changed during a run. */
  choose(setting: WeatherSetting) { this.forced = null; this.random = setting === 'random'; if (setting === 'random') this.timer = 0; else this.set(setting); }
  /** F5 clear; F6 rain: light, heavy, off; F7 snow: light, heavy, off. A choice by hand ends the random weather of this run. */
  key(k: 'F5' | 'F6' | 'F7') {
    if (k === 'F7' && !SNOW_ON) return;
    this.random = false; this.forced = null;
    if (k === 'F5') this.set('clear'); else if (k === 'F6') this.set(this.kind === 'light' ? 'heavy' : this.kind === 'heavy' ? 'clear' : 'light');
    else if (this.kind !== 'snow') this.set('snow', LIGHT); else if (this.power < 0.6) this.set('snow', 1); else this.set('clear');
  }
  step(dt: number) {
    if (!(dt > 0)) return;
    if (this.random && (this.timer -= dt) <= 0) { const p = this.rng.next() < 0.4 ? LIGHT : 1, k: WeatherKind = this.kind !== 'clear' || this.rng.next() < 0.8 ? 'clear' : this.shower(); this.set(k, k === 'snow' ? p : 1); this.timer = this.span(); }
    const ease = (v: number, t: number, s: number) => { const n = v + (t - v) * (1 - Math.exp((-dt * 4) / s)); return Math.abs(n - t) < 1e-3 ? t : n; };
    this.rain = ease(this.rain, this.fall, R.rain); this.flakes = ease(this.flakes, this.drift, R.flakes);
    this.cloud = to(this.cloud, this.sky(), dt / R.sky);
    const i = this.rain, off = 1 - clamp(i / 0.05, 0, 1), dry = off * (1 - clamp(this.flakes * 4, 0, 1)) * (0.4 + 0.6 * (1 - this.cloud));
    // standing water: minutes to fill, longer to drain; surfaces: soaked within a minute, dry in four
    const fill = i <= LIGHT ? i / LIGHT / R.fillLight : 1 / R.fillLight + ((1 / R.fillHeavy - 1 / R.fillLight) * (i - LIGHT)) / (1 - LIGHT);
    this.water = clamp(this.water + (fill - off / R.drain) * dt, 0, 1);
    const melt = (this.snow > 0 ? i / R.meltRain + (dry * (this.night ? 0.5 : 1)) / R.melt : 0) * dt;
    this.snow = clamp(this.snow + Math.max(0, (this.power < 0.6 ? 0.45 : 1) - this.snow > 0 ? this.flakes / R.cover : 0) * dt - melt, 0, 1);
    this.wet = clamp(this.wet + (i / LIGHT / R.wetLight - dry / (this.night ? R.dryNight : R.dry)) * dt, Math.max(this.water * 0.5, 0.45 * smooth(0, 0.3, this.snow)), 1);
  }
  /** The grip of streets: 0.82 soaked, 0.7 under snow, 1 dry. */
  get grip() { return Math.min(1 - 0.18 * smooth(0.3, 0.95, this.wet), 1 - 0.3 * smooth(0.05, 0.8, this.snow)); }
}
