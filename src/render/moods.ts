// The hour of each run and what the weather makes of it. Every tier has three skies: fair (the hour under its clear sky), grey (closed cloud,
// rain) and white (snow falling); the weather's state says how much of each. Numbers are linear HDR in one scale: a white wall in the full sun ~3.
import * as THREE from 'three/webgpu';
import type { TierId, WeatherView } from '../core/types';
import { U } from './kit';
import { LAMP, BEAM } from './fields';
import { SKY } from './sky';
import { LOOK } from './screen';
import type { Lighting } from './lighting';

type RGB = [number, number, number];
/** zenith .. much: the clear sky and its clouds (render/sky.ts); gain, tint: the closed one. fill, own: the sky's light on things, by its brightness alone in this colour (own 0) or as the sky is (own 1). */
export interface Mood {
  night: number; wet: number; rain: number; sun: [number, number, number]; heading: number; elevation: number;   // the sun's compass heading and height in degrees
  cloud: number; gain: number; tint: [number, number, number]; zenith: RGB; middle: RGB; rim: RGB; west: RGB; falls: RGB; lit: RGB; shade: RGB; veil: RGB; much: RGB; haze: [number, number, number]; hazeUp: number; glow: [number, number, number]; glowUp: number; below: [number, number, number]; sunGlow: number;
  /** the sky after sunset (render/sky.ts) */ dusk: number; fill: RGB; own: number; fogTint: RGB; bounce: [number, number, number]; fog: number; low: number; air: number; exposure: number; lamp: number; beam: number; bloom: number; contrast: number; saturation: number; warm: [number, number, number]; toe: [number, number, number];
}
/** The hours without weather (the test pages use them as they are). */
/** What the sky shows: a tier's own hour, or the evening of a day run. */
export type SkyId = TierId | 'evening';
export const MOODS: Record<SkyId, Mood> = {
  day: {
    night: 0, wet: 0, rain: 0, sun: [11.9, 10.1, 7.7], heading: 236, elevation: 33, cloud: 0, gain: 1.55, tint: [1, 1, 1],
    zenith: [0.035, 0.075, 0.055], middle: [0.092, 0.382, 1.673], rim: [0.573, 0.613, 0], west: [0, 0, 0], falls: [1, 12.7, 4], lit: [2.4, 2.35, 2.25], shade: [0.55, 0.63, 0.8], veil: [1.4, 1.6, 1.95], much: [1, 0.6, 0.56],
    haze: [0.66, 0.98, 1.5], hazeUp: 30, glow: [0, 0, 0], glowUp: 5, below: [0.24, 0.21, 0.17], sunGlow: 1,
    dusk: 0, fill: [0.52, 0.58, 0.76], own: 0, fogTint: [0.8, 0.62, 0.5], bounce: [0.19, 0.172, 0.142], fog: 0.00014, low: 0.00008, air: 0.00035, exposure: 0.68, lamp: 9, beam: 5, bloom: 0.04, contrast: 1.06, saturation: 1.06, warm: [1, 1, 1], toe: [0.002, 0.003, 0.006],
  },
  // a quarter of an hour after sunset (photographed by the user from 400 South in front of Moda Newhouse): the light comes from the red west, the lamps are on, the last sun lies on the mountains
  evening: {
    night: 0.62, wet: 0, rain: 0, sun: [0.62, 0.2, 0.13], heading: 268, elevation: 3.2, cloud: 0, gain: 0.5, tint: [1, 0.86, 0.95],
    zenith: [0.1, 0.18, 0.37], middle: [0, 0, 0], rim: [0, 0, 0], west: [0, 0, 0], falls: [1, 12.7, 4], lit: [0.8, 0.3, 0.28], shade: [0.2, 0.17, 0.27], veil: [0.5, 0.3, 0.35], much: [0.8, 0.95, 0.06],
    haze: [0.44, 0.17, 0.17], hazeUp: 34, glow: [0, 0, 0], glowUp: 5, below: [0.05, 0.045, 0.05], sunGlow: 0,
    dusk: 1, fill: [0.19, 0.2, 0.275], own: 0, fogTint: [0.36, 0.72, 1.05], bounce: [0.05, 0.045, 0.045], fog: 0.0002, low: 0.0002, air: 0.0008, exposure: 0.98, lamp: 5.5, beam: 6, bloom: 0.075, contrast: 1.08, saturation: 1.06, warm: [1, 1, 1], toe: [0.002, 0.003, 0.008],
  },
  midnight: {
    night: 1, wet: 1, rain: 1, sun: [0.05, 0.065, 0.1], heading: 160, elevation: 58, cloud: 1, gain: 0.026, tint: [0.62, 0.85, 1.35],
    zenith: [0.0003, 0.0007, 0.003], middle: [0.0002, 0.0004, 0.0012], rim: [0, 0, 0], west: [0, 0, 0], falls: [1.5, 12, 4], lit: [0.006, 0.0095, 0.017], shade: [0.0022, 0.0036, 0.007], veil: [0.004, 0.006, 0.011], much: [1, 0.45, 0.5],
    haze: [0.010, 0.0125, 0.021], hazeUp: 4.5, glow: [0.020, 0.0135, 0.011], glowUp: 4, below: [0.008, 0.007, 0.007], sunGlow: 0,
    dusk: 0, fill: [1, 1, 1], own: 1, fogTint: [1, 1, 1], bounce: [0.010, 0.010, 0.011], fog: 0.00028, low: 0.0004, air: 0.0019, exposure: 1.5, lamp: 4.6, beam: 9, bloom: 0.075, contrast: 1.2, saturation: 1.06, warm: [1, 1, 1], toe: [0.002, 0.006, 0.014],
  },
  redalert: {
    night: 1, wet: 0.55, rain: 0, sun: [0.10, 0.045, 0.04], heading: 200, elevation: 50, cloud: 1, gain: 0.024, tint: [1.35, 0.7, 0.62],
    zenith: [0.002, 0.0011, 0.0012], middle: [0.0015, 0.0006, 0.0006], rim: [0, 0, 0], west: [0, 0, 0], falls: [1.5, 12, 4], lit: [0.02, 0.0095, 0.0075], shade: [0.008, 0.004, 0.0035], veil: [0.012, 0.006, 0.005], much: [1, 0.45, 0.5],
    haze: [0.036, 0.017, 0.015], hazeUp: 3.6, glow: [0.060, 0.021, 0.012], glowUp: 3.4, below: [0.010, 0.006, 0.005], sunGlow: 0,
    dusk: 0, fill: [1, 1, 1], own: 1, fogTint: [1, 1, 1], bounce: [0.016, 0.009, 0.008], fog: 0.0006, low: 0.0009, air: 0.0026, exposure: 1.38, lamp: 4.4, beam: 8.5, bloom: 0.085, contrast: 1.2, saturation: 1.05, warm: [1.01, 0.995, 0.98], toe: [0.012, 0.003, 0.004],
  },
};
type Skies = { fair: Mood; grey: Mood; white: Mood };
const D = MOODS.day, M = MOODS.midnight, A = MOODS.redalert, E = MOODS.evening;
// white uses grey's map in the reflections, only brighter (Lighting.overGain): its tint and haze stay near grey's proportions
export const SKIES: Record<SkyId, Skies> = {
  day: {
    fair: D,
    grey: {
      ...D, sun: [0.95, 0.98, 1.0], cloud: 1, gain: 1.05, tint: [0.93, 0.99, 1.06], haze: [0.44, 0.475, 0.51], hazeUp: 5, below: [0.085, 0.085, 0.083], sunGlow: 0, fill: [1, 1, 1], own: 1, fogTint: [1, 1, 1], bounce: [0.115, 0.118, 0.118], fog: 0.00042, low: 0.0007, air: 0.0004,
      exposure: 1.12, beam: 6, bloom: 0.07, contrast: 1.12, saturation: 0.9, warm: [0.985, 1, 1.015], toe: [0.002, 0.005, 0.01],
    },
    white: {
      ...D, sun: [1.0, 1.03, 1.08], cloud: 1, gain: 1.45, tint: [0.96, 1, 1.05], haze: [0.72, 0.76, 0.81], hazeUp: 3.4, below: [0.3, 0.31, 0.32], sunGlow: 0, fill: [1, 1, 1], own: 1, fogTint: [1, 1, 1], bounce: [0.2, 0.207, 0.215], fog: 0.0011, low: 0.0011, air: 0.0004,
      exposure: 0.86, beam: 6, bloom: 0.07, contrast: 1.08, saturation: 0.9, warm: [0.99, 1, 1.012], toe: [0.004, 0.007, 0.012],
    },
  },
  evening: {
    fair: E,
    grey: { ...E, sun: [0.02, 0.02, 0.025], cloud: 1, gain: 0.2, tint: [0.8, 0.92, 1.25], dusk: 0, haze: [0.085, 0.09, 0.12], hazeUp: 5, below: [0.02, 0.02, 0.022], fill: [1, 1, 1], own: 1, fogTint: [1, 1, 1], bounce: [0.03, 0.03, 0.033], fog: 0.00042, low: 0.0007, air: 0.0011, exposure: 1.25, beam: 8, contrast: 1.12, saturation: 0.98 },
    white: { ...E, sun: [0.02, 0.02, 0.025], cloud: 1, gain: 0.3, tint: [0.85, 0.94, 1.2], dusk: 0, haze: [0.15, 0.16, 0.2], hazeUp: 3.4, below: [0.07, 0.072, 0.08], fill: [1, 1, 1], own: 1, fogTint: [1, 1, 1], bounce: [0.06, 0.06, 0.066], fog: 0.0011, low: 0.0011, air: 0.0012, exposure: 1.0, beam: 7, contrast: 1.08, saturation: 0.96 },
  },
  midnight: {
    fair: { ...M, sun: [0.085, 0.105, 0.155], cloud: 0.12, gain: 0.0105, tint: [0.5, 0.78, 1.45], haze: [0.0085, 0.0105, 0.018], hazeUp: 6.5, glow: [0.0165, 0.0105, 0.0075], glowUp: 6.5, fog: 0.00016, low: 0.0002, air: 0.0011, contrast: 1.18 },
    grey: M,
    white: { ...M, gain: 0.04, haze: [0.021, 0.0235, 0.034], hazeUp: 3.2, glow: [0.036, 0.026, 0.021], below: [0.02, 0.019, 0.02], bounce: [0.022, 0.0215, 0.023], fog: 0.0011, low: 0.0012, air: 0.0025, exposure: 1.0, beam: 9 },
  },
  redalert: {
    fair: { ...A, cloud: 0.75, fog: 0.0005, low: 0.0007 },
    grey: { ...A, gain: 0.02, haze: [0.031, 0.0155, 0.0145], fog: 0.0007, low: 0.001 },
    white: { ...A, gain: 0.034, haze: [0.05, 0.026, 0.024], hazeUp: 3, below: [0.022, 0.014, 0.012], bounce: [0.03, 0.019, 0.017], fog: 0.0013, low: 0.0014, exposure: 0.95, beam: 8.5 },
  },
};
const KEYS = Object.keys(D) as (keyof Mood)[], soft = (x: number) => x * x * (3 - 2 * x);
function mixInto(o: any, a: any, b: any, t: number) {
  for (const k of KEYS) { const p = a[k], q = b[k]; if (typeof p === 'number') o[k] = p + (q - p) * t; else { const r = (o[k] ??= [0, 0, 0]); for (let i = 0; i < 3; i++) r[i] = p[i] + (q[i] - p[i]) * t; } }
}
const now = {} as Mood;
/** The picture's values for this hour in this weather (one object, used again and again). */
export function moodOf(t: SkyId, w: WeatherView): Mood {
  const s = SKIES[t], white = Math.min(1, w.flakes * 2) * w.cloud; mixInto(now, s.fair, s.grey, soft(w.cloud)); mixInto(now, now, s.white, white);
  now.wet = w.wet; now.rain = w.rain;
  // snow on the ground lights the street from below
  const g = w.snow * (1 - 0.6 * white); for (let i = 0; i < 3; i++) { now.bounce[i] *= 1 + 0.9 * g; now.below[i] *= 1 + 1.2 * g; } now.exposure *= 1 - 0.12 * g * (1 - now.night);
  return now;
}
const rgb = (u: any, c: [number, number, number]) => (u.value as THREE.Color).setRGB(...c);
/** The uniforms only: may be called every frame. */
export function setMood(m: Mood, L: Lighting) {
  U.night.value = m.night; U.wet.value = m.wet; U.rain.value = m.rain; rgb(U.sunColor, m.sun);
  SKY.cloud.value = m.cloud; SKY.gain.value = m.gain; rgb(SKY.tint, m.tint); rgb(SKY.zenith, m.zenith); rgb(SKY.middle, m.middle); rgb(SKY.low, m.rim); rgb(SKY.west, m.west); (SKY.falls.value as any).set(...m.falls); rgb(SKY.lit, m.lit); rgb(SKY.shade, m.shade); rgb(SKY.veil, m.veil); (SKY.much.value as any).set(...m.much); SKY.dusk.value = m.dusk; rgb(SKY.haze, m.haze); SKY.hazeUp.value = m.hazeUp; rgb(SKY.glow, m.glow); SKY.glowUp.value = m.glowUp; rgb(SKY.below, m.below); SKY.sunGlow.value = m.sunGlow;
  rgb(L.bounce, m.bounce); rgb(L.fill, m.fill); L.own.value = m.own; rgb(L.fogTint, m.fogTint); L.fogDensity.value = m.fog; L.fogLow.value = m.low; LAMP.value = m.lamp; BEAM.value = m.beam;
  LOOK.air.value = m.air; LOOK.exposure.value = m.exposure; LOOK.bloom.value = m.bloom; LOOK.contrast.value = m.contrast; LOOK.saturation.value = m.saturation; rgb(LOOK.warm, m.warm); rgb(LOOK.toe, m.toe);
}
function aim(m: Mood, L: Lighting) {
  const a = (m.heading * Math.PI) / 180, e = (m.elevation * Math.PI) / 180, d = U.sunDir.value as THREE.Vector3;
  d.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)); L.fields.setSun(d);
}
/** One mood without weather, with its sun's shadows and its reflections. */
export function applyMood(m: Mood, L: Lighting) { aim(m, L); setMood(m, L); L.bake(false); U.water.value = m.wet; U.snow.value = U.flakes.value = 0; }
/** An hour for all weathers: the city's shadows, and the reflections of its clear and of its closed sky. The weather then only mixes: nothing is baked in play. */
export function prepareTier(t: SkyId, L: Lighting) { const s = SKIES[t]; aim(s.fair, L); setMood(s.fair, L); L.bake(false); setMood(s.grey, L); L.bake(true); setMood(s.fair, L); }
/** The weather's picture: every frame before drawing. */
export function weatherMood(t: SkyId, w: WeatherView, L: Lighting): Mood {
  const m = moodOf(t, w), s = SKIES[t], over = soft(w.cloud); setMood(m, L);
  L.show(over, m.gain / (s.fair.gain * (1 - over) + s.grey.gain * over));   // falling snow brightens the closed sky
  U.water.value = w.water; U.snow.value = w.snow; U.flakes.value = w.flakes; return m;
}
