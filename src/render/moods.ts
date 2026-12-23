// The hour of each run and what the weather makes of it. Every tier has three skies: fair (the hour under its clear sky), grey (closed cloud,
// rain) and white (snow falling); the weather's state says how much of each. Numbers are linear HDR in one scale: a white wall in the full sun ~3.
import * as THREE from 'three/webgpu';
import type { TierId, WeatherView } from '../core/types';
import { U } from './kit';
import { LAMP, BEAM } from './fields';
import { SKY } from './sky';
import { LOOK } from './screen';
import type { Lighting } from './lighting';

export interface Mood {
  night: number; wet: number; rain: number; sun: [number, number, number]; heading: number; elevation: number;   // the sun's compass heading and height in degrees
  cloud: number; gain: number; tint: [number, number, number]; haze: [number, number, number]; hazeUp: number; glow: [number, number, number]; glowUp: number; below: [number, number, number]; sunGlow: number;
  bounce: [number, number, number]; fog: number; low: number; air: number; exposure: number; lamp: number; beam: number; bloom: number; contrast: number; saturation: number; warm: [number, number, number]; toe: [number, number, number];
}
/** The hours without weather (the test pages use them as they are). */
export const MOODS: Record<TierId, Mood> = {
  day: {
    night: 0, wet: 0, rain: 0, sun: [10.9, 9.3, 7.0], heading: 236, elevation: 27, cloud: 0, gain: 1.4, tint: [1.02, 1, 0.97], haze: [0.95, 0.99, 1.08], hazeUp: 9, glow: [0, 0, 0], glowUp: 5, below: [0.24, 0.21, 0.17], sunGlow: 1,
    bounce: [0.27, 0.245, 0.205], fog: 0.00013, low: 0.00012, air: 0.0006, exposure: 0.76, lamp: 9, beam: 5, bloom: 0.04, contrast: 1.14, saturation: 1.0, warm: [1.004, 1, 0.996], toe: [0.004, 0.006, 0.012],
  },
  midnight: {
    night: 1, wet: 1, rain: 1, sun: [0.05, 0.065, 0.1], heading: 160, elevation: 58, cloud: 1, gain: 0.026, tint: [0.62, 0.85, 1.35], haze: [0.010, 0.0125, 0.021], hazeUp: 4.5, glow: [0.020, 0.0135, 0.011], glowUp: 4, below: [0.008, 0.007, 0.007], sunGlow: 0,
    bounce: [0.010, 0.010, 0.011], fog: 0.00028, low: 0.0004, air: 0.0019, exposure: 1.55, lamp: 11, beam: 12, bloom: 0.075, contrast: 1.2, saturation: 1.06, warm: [1, 1, 1], toe: [0.002, 0.006, 0.014],
  },
  redalert: {
    night: 1, wet: 0.55, rain: 0, sun: [0.10, 0.045, 0.04], heading: 200, elevation: 50, cloud: 1, gain: 0.024, tint: [1.35, 0.7, 0.62], haze: [0.036, 0.017, 0.015], hazeUp: 3.6, glow: [0.060, 0.021, 0.012], glowUp: 3.4, below: [0.010, 0.006, 0.005], sunGlow: 0,
    bounce: [0.016, 0.009, 0.008], fog: 0.0006, low: 0.0009, air: 0.0026, exposure: 1.4, lamp: 9.5, beam: 11, bloom: 0.085, contrast: 1.2, saturation: 1.05, warm: [1.01, 0.995, 0.98], toe: [0.012, 0.003, 0.004],
  },
};
type Skies = { fair: Mood; grey: Mood; white: Mood };
const D = MOODS.day, M = MOODS.midnight, A = MOODS.redalert;
// white uses grey's map in the reflections, only brighter (Lighting.overGain): its tint and haze stay near grey's proportions
export const SKIES: Record<TierId, Skies> = {
  day: {
    fair: D,
    grey: {
      ...D, sun: [0.95, 0.98, 1.0], cloud: 1, gain: 1.05, tint: [0.93, 0.99, 1.06], haze: [0.44, 0.475, 0.51], hazeUp: 5, below: [0.085, 0.085, 0.083], sunGlow: 0, bounce: [0.115, 0.118, 0.118], fog: 0.00042, low: 0.0007, air: 0.0004,
      exposure: 1.12, beam: 6, bloom: 0.07, contrast: 1.12, saturation: 0.9, warm: [0.985, 1, 1.015], toe: [0.002, 0.005, 0.01],
    },
    white: {
      ...D, sun: [1.0, 1.03, 1.08], cloud: 1, gain: 1.45, tint: [0.96, 1, 1.05], haze: [0.72, 0.76, 0.81], hazeUp: 3.4, below: [0.3, 0.31, 0.32], sunGlow: 0, bounce: [0.2, 0.207, 0.215], fog: 0.0011, low: 0.0011, air: 0.0004,
      exposure: 0.86, beam: 6, bloom: 0.07, contrast: 1.08, saturation: 0.9, warm: [0.99, 1, 1.012], toe: [0.004, 0.007, 0.012],
    },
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
export function moodOf(t: TierId, w: WeatherView): Mood {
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
  SKY.cloud.value = m.cloud; SKY.gain.value = m.gain; rgb(SKY.tint, m.tint); rgb(SKY.haze, m.haze); SKY.hazeUp.value = m.hazeUp; rgb(SKY.glow, m.glow); SKY.glowUp.value = m.glowUp; rgb(SKY.below, m.below); SKY.sunGlow.value = m.sunGlow;
  rgb(L.bounce, m.bounce); L.fogDensity.value = m.fog; L.fogLow.value = m.low; LAMP.value = m.lamp; BEAM.value = m.beam;
  LOOK.air.value = m.air; LOOK.exposure.value = m.exposure; LOOK.bloom.value = m.bloom; LOOK.contrast.value = m.contrast; LOOK.saturation.value = m.saturation; rgb(LOOK.warm, m.warm); rgb(LOOK.toe, m.toe);
}
function aim(m: Mood, L: Lighting) {
  const a = (m.heading * Math.PI) / 180, e = (m.elevation * Math.PI) / 180, d = U.sunDir.value as THREE.Vector3;
  d.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)); L.fields.setSun(d);
}
/** One mood without weather, with its sun's shadows and its reflections. */
export function applyMood(m: Mood, L: Lighting) { aim(m, L); setMood(m, L); L.bake(false); U.water.value = m.wet; U.snow.value = U.flakes.value = 0; }
/** An hour for all weathers: the city's shadows, and the reflections of its clear and of its closed sky. The weather then only mixes: nothing is baked in play. */
export function prepareTier(t: TierId, L: Lighting) { const s = SKIES[t]; aim(s.fair, L); setMood(s.fair, L); L.bake(false); setMood(s.grey, L); L.bake(true); setMood(s.fair, L); }
/** The weather's picture: every frame before drawing. */
export function weatherMood(t: TierId, w: WeatherView, L: Lighting): Mood {
  const m = moodOf(t, w), s = SKIES[t], over = soft(w.cloud); setMood(m, L);
  L.show(over, m.gain / (s.fair.gain * (1 - over) + s.grey.gain * over));   // falling snow brightens the closed sky
  U.water.value = w.water; U.snow.value = w.snow; U.flakes.value = w.flakes; return m;
}
