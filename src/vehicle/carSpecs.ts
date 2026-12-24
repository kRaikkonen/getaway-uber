// What each car is in this game: the real figures (carFigures) bent to the design table's top speeds, and a character on top.
import type { CarModel } from '../core/types.ts';
import { MORE } from './more.ts';
import { FIGURES, type Figures } from './carFigures.ts';

export interface Character {
  topKmh: number;
  /** engine torque x (0-100 km/h) */
  power: number;
  /** share of the drive on the front axle */
  front: number;
  /** tyre grip on dry asphalt, x; loose: how well it copes with gravel, dirt and grass (0.6 .. 1) */
  grip: number; loose: number;
  /** how far the tail comes round by itself under power (0 never .. 1 at once) */
  tail: number;
  /** slide angle it settles at, degrees: a breath of lock, full lock */
  slide: [number, number];
  /** how fast the nose answers, 1/s */
  turn: number;
  /** springs and roll bars x */
  stiff: number;
  mass: number;
}
export const CHARACTER: Record<CarModel, Character> = {
  // front driven: pulls itself straight, washes wide on the power, the handbrake is the only way to bring the tail round
  altima: { topKmh: 168, power: 0.92, front: 1, grip: 1.0, loose: 0.66, tail: 0, slide: [14, 30], turn: 4.6, stiff: 0.8, mass: 1 },
  // rear driven: any crossing sideways on the throttle alone
  bmw: { topKmh: 192, power: 1.3, front: 0, grip: 1.06, loose: 0.64, tail: 1, slide: [24, 44], turn: 5.8, stiff: 0.95, mass: 0.96 },
  // heavy, planted, pushes others around
  s4: { topKmh: 216, power: 1.02, front: 0.45, grip: 1.08, loose: 0.76, tail: 0.25, slide: [17, 33], turn: 4.8, stiff: 0.95, mass: 1.16 },
  mazda3: { topKmh: 228, power: 0.97, front: 0.55, grip: 1.14, loose: 0.76, tail: 0.2, slide: [16, 32], turn: 6.2, stiff: 1.05, mass: 0.96 },
  s3: { topKmh: 244, power: 0.98, front: 0.5, grip: 1.22, loose: 0.76, tail: 0.25, slide: [16, 33], turn: 6.6, stiff: 1.2, mass: 1 },
  // the one for alleys, lawns and rain: hardly notices loose ground
  wrx: { topKmh: 256, power: 1.32, front: 0.42, grip: 1.2, loose: 0.93, tail: 0.5, slide: [20, 38], turn: 6.4, stiff: 1.05, mass: 1 },
  // two and a half tonnes and more power than anything else: unbeatable in a straight line, pushes in the tight ones
  m5: { topKmh: 272, power: 0.84, front: 0.36, grip: 1.24, loose: 0.7, tail: 0.45, slide: [18, 36], turn: 5.4, stiff: 1.15, mass: 1 },
  // long, quiet and planted: quick on the wide roads, in no hurry to turn
  a7l: { topKmh: 250, power: 0.95, front: 0.42, grip: 1.2, loose: 0.72, tail: 0.3, slide: [17, 34], turn: 5.2, stiff: 1.05, mass: 1 },
  a3rally: { topKmh: 290, power: 0.64, front: 0.42, grip: 1.42, loose: 0.95, tail: 0.5, slide: [20, 40], turn: 7.4, stiff: 1.35, mass: 1.12 },
};
export type { Figures };
for (const [k, m] of Object.entries(MORE)) { CHARACTER[k] = m.ch as Character; FIGURES[k] = m.fig as Figures; }
export const figures = (m: CarModel): Figures => FIGURES[m];
