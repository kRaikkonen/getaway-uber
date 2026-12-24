// How a pink-slip car sits: to look at only, nothing of it reaches the handling (carFigures, playerCar).
// Degrees: camber front, rear (- : the tops lean in), toe front, rear a wheel (+ : in, - : out); centimetres the body sits lower.
import { slipModel } from './slips';
type Row = [number, number, number, number, number];
const OF: Record<string, Row> = {
  // the ladder
  boss1: [-6, -2.5, -0.8, 0.3, 4], boss2: [-3.5, -5, 0, 0.3, 5.5], boss3: [-3.2, -2, -0.3, 0.2, 3.5], boss4: [-1.5, -1, 0, 0.1, 0], boss5: [-5, -8, 0.3, 0.6, 6], boss6: [-4, -6.5, 0, 0.4, 6.5],
  // police and other heavy ones: planted, or left high
  explorerpd: [-1.5, -2.5, 0, 0.2, 4], chargerpd: [-3, -4.5, -0.2, 0.3, 4.5], crownvic: [-4, -7, 0.4, 0.5, 7], tahoepd: [-1, -1.5, 0, 0, 3], x5: [-3, -5, 0, 0.3, 6], q5: [-3.5, -5.5, 0, 0.3, 6], rsq8: [-2.5, -4, 0, 0.2, 5.5], g63: [-1, -1.5, 0, 0, 3], gle63: [-3, -5, 0, 0.3, 6], rav4: [-5, -8, 0.3, 0.5, 7],
  // drifters: the front leaning hard and toed out, the rear nearly upright
  e36: [-7, -2, -1.2, 0.3, 4.5], s13: [-7.5, -2.5, -1.3, 0.3, 5], chaser: [-7, -3, -1.1, 0.3, 5.5], m2g87: [-6, -2.5, -0.9, 0.2, 4], m4f82: [-6, -3, -0.9, 0.3, 4.5], c63s: [-5.5, -2.5, -0.8, 0.2, 4], supra5: [-6, -2.5, -0.9, 0.2, 4], z34: [-5.5, -3.5, -0.7, 0.3, 5], gr86: [-6.5, -2.5, -1, 0.2, 4.5],
  // track cars: a working camber, low, a little toe out in front
  m3e30: [-3.5, -2.2, -0.2, 0.2, 4], m3e46: [-3.8, -2.5, -0.2, 0.2, 4], m3e92: [-3.8, -2.6, -0.2, 0.2, 4], gtr_pro: [-3.2, -2.4, -0.2, 0.2, 2.5], nsxr: [-3.4, -2.6, -0.2, 0.3, 3], r8: [-3, -2.6, -0.1, 0.2, 3], r35: [-3, -2.4, -0.1, 0.2, 3], r34: [-3.4, -2.8, -0.2, 0.2, 4], r32: [-3.6, -2.8, -0.2, 0.2, 4.5], s2000: [-4.2, -3.6, -0.2, 0.3, 4.5], supra4: [-3.5, -4, -0.1, 0.3, 4.5],
  // front drive, the tail loose: toed out in front and behind
  ek9: [-4.5, -2, -0.6, -0.4, 5], dc2: [-4.5, -2, -0.6, -0.4, 4.5], gryaris: [-2, -1.5, -0.2, 0, 1], rs3: [-3.6, -2.4, -0.4, 0.1, 4], ttrs: [-3.6, -3, -0.3, 0.1, 4],
  // show cars: down on the floor, the rear tucked deep
  m3g80: [-4, -5.5, 0, 0.4, 5], m3g81: [-4.5, -6.5, 0, 0.4, 6], m5: [-3.5, -5, 0, 0.3, 5], m5e39: [-5, -7, 0.2, 0.5, 6.5], i8: [-3, -5, 0, 0.3, 3.5], s4: [-3.5, -5, 0, 0.3, 5], rs4b7: [-4, -5.5, 0, 0.4, 5.5], rs4b9: [-4.5, -6.5, 0, 0.4, 6.5], rs5: [-4.5, -7, 0, 0.5, 6], rs5b10: [-4, -6, 0, 0.4, 5.5], rs7: [-4, -6, 0, 0.4, 6], sl63: [-3.5, -5.5, 0, 0.4, 4.5], s580: [-5, -8, 0.2, 0.6, 7.5], e320: [-6, -9, 0.3, 0.7, 7], cls53: [-4.5, -7, 0, 0.5, 6],
  camry: [-6, -9, 0.4, 0.7, 7], prius: [-7, -10, 0.5, 0.8, 7], accord: [-6, -8.5, 0.4, 0.6, 7],
};
export interface Stance { camber: [number, number]; toe: [number, number]; drop: number }
export function stanceOf(livery: string): Stance | null { const r = OF[slipModel(livery) || livery], d = Math.PI / 180; return r ? { camber: [r[0] * d, r[1] * d], toe: [r[2] * d, r[3] * d], drop: r[4] / 100 } : null; }
