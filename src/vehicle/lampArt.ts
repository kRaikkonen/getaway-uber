// What lights up on each car: drawn by hand from photographs of the real cars and placed on the models' own lamp parts (car frame,
// metres). Only the light sources themselves - rings, bars, LED cells, projector lenses - never a whole lamp cluster.
// front map: R low beam (below FOG_TOP: the fog lamps), G daytime light, B high beam; rear map: R tail, G brake, B reversing. |x| mirrors.
/** The front map starts lower, for the fog lamps: what is drawn in it below FOG_TOP (red channel) is theirs. */
import { MORE } from './more.ts';
export const PANEL = { x: 0.96, y0: 0.45, front: 0.66, rear: 0.96, frontY0: 0.27 };
export const FOG_TOP = 0.45;
export type P = [number, number];
type Ch = 0 | 1 | 2;
type Shape =
  | { t: 'line'; p: P[]; w: number }                    // a light guide, w metres wide
  | { t: 'ring'; c: P; r: number; w: number; a?: P }    // a: from .. to, degrees (0 = outwards, 90 = up)
  | { t: 'lens'; c: P; r: number }                      // a projector: a hot core in a lens
  | { t: 'glow'; c: P; r: P }                           // a bulb behind a diffusing glass
  | { t: 'cell'; p: P[] }                               // an LED module, evenly lit
  | { t: 'leds'; p: P[]; r: number };                   // single LEDs
export interface Lit { ch: Ch; k?: number; s: Shape }
/** Colours (linear, luminance about 1) and how the lamps are built. */
export interface LampArt {
  front: Lit[]; rear: Lit[];
  low: P3; high: P3; drl: P3; tail: P3; brake: P3; reverse: P3;
  /** the daytime light stays on (dimmed to this) beside the low beam */
  drlWithLow: number;
  /** the rear lamps' coloured glass is the lit surface (bulbs behind it) */
  glass?: boolean;
  /** the front fog lamps' colour; the cars without any light their rear fog lamps alone */
  fog?: P3;
  /** halos: front low, high; rear tail / brake */
  low0: P; high0: P; rear0: P;
}
export type P3 = [number, number, number];
const LED: P3 = [0.93, 0.98, 1.08], XENON: P3 = [0.9, 0.98, 1.16], HALOGEN: P3 = [1.22, 0.98, 0.62], CORONA: P3 = [1.2, 0.98, 0.66];
const RED: P3 = [1, 0.012, 0.008], BULB_RED: P3 = [1, 0.03, 0.008], WHITE: P3 = [1, 0.97, 0.92];
const box = (x0: number, y0: number, x1: number, y1: number, slant = 0): Shape => ({ t: 'cell', p: [[x0, y0], [x1, y0], [x1 + slant, y1], [x0 + slant, y1]] });

const quad = (q: number[]): Shape => ({ t: 'cell', p: [0, 2, 4, 6].map((i): P => [q[i], q[i + 1]]) });
const pixels = (x0: number, y0: number, w: number, h: number, nx: number, ny: number): Lit[] => {
  const o: Lit[] = [];
  // the S3's signature: the cells brighten outwards and upwards
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) o.push({ ch: 1, k: 0.55 + 0.45 * ((i / (nx - 1) + j / (ny - 1)) / 2), s: box(x0 + (w * i) / nx + w * 0.02, y0 + (h * j) / ny + h * 0.03, x0 + (w * (i + 0.84)) / nx, y0 + (h * (j + 0.66)) / ny) });
  return o;
};

export const LAMPS: Record<string, LampArt> = {
  wrx: {
    front: [
      { ch: 0, s: { t: 'glow', c: [0.7285, 0.3235], r: [0.036, 0.022] } }, { ch: 0, s: { t: 'leds', p: [[0.7285, 0.3235]], r: 0.011 } },
      { ch: 1, s: { t: 'line', p: [[0.60, 0.7135], [0.70, 0.7365], [0.797, 0.757], [0.800, 0.735], [0.796, 0.69], [0.783, 0.665], [0.745, 0.651]], w: 0.009 } },
      { ch: 0, s: { t: 'lens', c: [0.689, 0.677], r: 0.029 } }, { ch: 2, s: { t: 'lens', c: [0.689, 0.677], r: 0.031 } },
    ],
    rear: [
      { ch: 0, s: { t: 'line', p: [[0.545, 0.936], [0.66, 0.934], [0.738, 0.925], [0.757, 0.905], [0.757, 0.875], [0.735, 0.848], [0.62, 0.814], [0.475, 0.783]], w: 0.014 } },
      { ch: 1, s: { t: 'line', p: [[0.735, 0.905], [0.742, 0.888], [0.725, 0.862], [0.63, 0.832], [0.49, 0.798]], w: 0.03 } },
      { ch: 2, s: { t: 'glow', c: [0.61, 0.886], r: [0.05, 0.026] } },
      { ch: 1, s: { t: 'line', p: [[0, 1.355], [0.1, 1.354]], w: 0.012 } },
    ],
    low: LED, high: LED, drl: LED, tail: RED, brake: RED, reverse: WHITE, drlWithLow: 0.6, fog: LED, low0: [0.689, 0.677], high0: [0.689, 0.677], rear0: [0.70, 0.86],
  },
  mazda3: {
    front: [
      { ch: 1, s: { t: 'ring', c: [0.71, 0.68], r: 0.0475, w: 0.0085, a: [-222, 32] } },
      { ch: 0, s: { t: 'lens', c: [0.71, 0.678], r: 0.03 } },
      { ch: 2, s: { t: 'lens', c: [0.71, 0.678], r: 0.032 } }, { ch: 2, s: box(0.578, 0.644, 0.628, 0.672) },
    ],
    rear: [
      { ch: 0, s: { t: 'ring', c: [0.65, 0.931], r: 0.0555, w: 0.013 } }, { ch: 0, s: { t: 'ring', c: [0.502, 0.927], r: 0.0415, w: 0.011 } },
      { ch: 0, k: 0.8, s: { t: 'cell', p: [[0.706, 0.902], [0.738, 0.905], [0.752, 0.925], [0.754, 0.97], [0.706, 0.972]] } },
      { ch: 1, s: { t: 'ring', c: [0.65, 0.931], r: 0.0555, w: 0.016 } }, { ch: 1, s: { t: 'ring', c: [0.502, 0.927], r: 0.0415, w: 0.014 } },
      { ch: 1, s: { t: 'leds', p: [[0.65, 0.944], [0.65, 0.918], [0.637, 0.931], [0.663, 0.931]], r: 0.0075 } },
      { ch: 2, s: { t: 'leds', p: [[0.402, 0.945], [0.429, 0.945], [0.403, 0.916], [0.43, 0.915]], r: 0.008 } },
      { ch: 1, s: { t: 'line', p: [[0, 1.313], [0.23, 1.311]], w: 0.011 } },
    ],
    low: LED, high: LED, drl: LED, tail: RED, brake: RED, reverse: WHITE, drlWithLow: 0.8, low0: [0.71, 0.68], high0: [0.71, 0.68], rear0: [0.62, 0.93],
  },
  s3: {
    front: [
      ...pixels(0.725, 0.6, 0.071, 0.055, 3, 5),
      { ch: 1, k: 0.9, s: { t: 'line', p: [[0.45, 0.711], [0.60, 0.7265], [0.70, 0.735]], w: 0.006 } },
      { ch: 0, s: { t: 'lens', c: [0.712, 0.682], r: 0.016 } }, { ch: 0, s: { t: 'lens', c: [0.674, 0.682], r: 0.016 } },
      { ch: 2, s: { t: 'lens', c: [0.603, 0.677], r: 0.016 } }, { ch: 2, s: { t: 'lens', c: [0.565, 0.676], r: 0.016 } },
    ],
    rear: [
      { ch: 0, s: { t: 'line', p: [[0.40, 0.849], [0.565, 0.8545]], w: 0.011 } },
      { ch: 0, s: { t: 'line', p: [[0.605, 0.836], [0.736, 0.834], [0.755, 0.79], [0.758, 0.768]], w: 0.008 } },
      ...[0.622, 0.672, 0.723].flatMap((x, i): Lit[] => [{ ch: 0, k: 0.45, s: box(x - 0.012, 0.842, x + 0.012, 0.876 + 0.002 * i, 0.003) }, { ch: 1, s: box(x - 0.014, 0.84, x + 0.013, 0.878 + 0.002 * i, 0.003) }]),
      { ch: 1, s: { t: 'line', p: [[0, 1.281], [0.195, 1.279]], w: 0.012 } },
    ],
    low: LED, high: LED, drl: LED, tail: RED, brake: RED, reverse: WHITE, drlWithLow: 0.7, low0: [0.692, 0.682], high0: [0.585, 0.677], rear0: [0.68, 0.86],
  },
  m5: {
    front: [
      { ch: 1, s: { t: 'line', p: [[0.80, 0.712], [0.829, 0.748], [0.823, 0.790], [0.802, 0.792]], w: 0.013 } }, { ch: 1, s: { t: 'line', p: [[0.661, 0.695], [0.688, 0.730], [0.683, 0.768], [0.664, 0.771]], w: 0.013 } },
      { ch: 0, s: { t: 'lens', c: [0.757, 0.749], r: 0.02 } }, { ch: 0, k: 0.9, s: { t: 'lens', c: [0.619, 0.734], r: 0.02 } }, { ch: 2, s: { t: 'lens', c: [0.619, 0.734], r: 0.022 } }, { ch: 2, s: { t: 'lens', c: [0.757, 0.749], r: 0.022 } },
    ],
    rear: [
      { ch: 0, s: { t: 'line', p: [[0.30, 0.882], [0.60, 0.882], [0.815, 0.894], [0.838, 0.904]], w: 0.009 } }, { ch: 0, s: { t: 'line', p: [[0.37, 0.944], [0.62, 0.948], [0.79, 0.962]], w: 0.009 } },
      { ch: 1, s: { t: 'line', p: [[0.30, 0.882], [0.60, 0.882], [0.815, 0.894], [0.838, 0.904]], w: 0.014 } }, { ch: 1, s: { t: 'line', p: [[0.37, 0.944], [0.62, 0.948], [0.79, 0.962]], w: 0.014 } },
      { ch: 1, s: { t: 'line', p: [[0, 1.389], [0.168, 1.387]], w: 0.01 } }, { ch: 2, s: { t: 'line', p: [[0.42, 0.910], [0.58, 0.910]], w: 0.012 } },
    ],
    low: LED, high: LED, drl: LED, tail: RED, brake: RED, reverse: WHITE, drlWithLow: 0.8, glass: true, low0: [0.72, 0.748], high0: [0.62, 0.738], rear0: [0.62, 0.918],
  },
  a7l: {   // the outlines of the model's own light parts: twelve upright bars a side in front, thirteen behind over a strip from side to side
    front: [
      ...([[0.524, 0.708, 0.534, 0.709, 0.547, 0.743, 0.537, 0.742], [0.545, 0.692, 0.555, 0.693, 0.575, 0.747, 0.566, 0.746], [0.575, 0.695, 0.584, 0.695, 0.604, 0.751, 0.595, 0.749], [0.604, 0.697, 0.613, 0.698, 0.629, 0.743, 0.622, 0.746], [0.633, 0.7, 0.642, 0.701, 0.653, 0.732, 0.645, 0.735], [0.659, 0.702, 0.671, 0.703, 0.677, 0.725, 0.666, 0.726],
        [0.69, 0.705, 0.699, 0.706, 0.705, 0.727, 0.696, 0.726], [0.718, 0.708, 0.728, 0.709, 0.733, 0.729, 0.724, 0.728], [0.747, 0.71, 0.756, 0.711, 0.762, 0.731, 0.752, 0.73], [0.776, 0.713, 0.785, 0.714, 0.789, 0.733, 0.78, 0.732], [0.804, 0.716, 0.814, 0.717, 0.828, 0.778, 0.82, 0.777], [0.833, 0.718, 0.842, 0.719, 0.856, 0.782, 0.847, 0.781]] as number[][]).map((q): Lit => ({ ch: 1, s: quad(q) })),
      { ch: 0, s: box(0.745, 0.748, 0.787, 0.768) }, { ch: 0, k: 0.9, s: box(0.682, 0.743, 0.724, 0.762) }, { ch: 2, s: { t: 'lens', c: [0.741, 0.688], r: 0.016 } }, { ch: 2, k: 0.8, s: box(0.682, 0.743, 0.724, 0.762) },
    ],
    rear: [
      ...([0, 1] as const).flatMap((ch): Lit[] => [
        { ch, k: ch ? 1 : 0.8, s: { t: 'line', p: [[0, 0.8745], [0.563, 0.8745], [0.7, 0.8715], [0.766, 0.868]], w: ch ? 0.012 : 0.009 } },
        ...([[0.313, 0.886, 0.326, 0.885, 0.33, 0.9, 0.315, 0.898], [0.35, 0.887, 0.365, 0.887, 0.368, 0.902, 0.352, 0.901], [0.387, 0.887, 0.402, 0.887, 0.405, 0.905, 0.39, 0.904], [0.424, 0.887, 0.437, 0.885, 0.442, 0.91, 0.427, 0.907], [0.462, 0.885, 0.476, 0.887, 0.48, 0.912, 0.465, 0.911], [0.498, 0.887, 0.513, 0.887, 0.518, 0.915, 0.503, 0.914], [0.535, 0.887, 0.55, 0.887, 0.555, 0.917, 0.54, 0.917],
          [0.569, 0.887, 0.585, 0.887, 0.59, 0.921, 0.576, 0.919], [0.604, 0.886, 0.619, 0.887, 0.624, 0.922, 0.609, 0.922], [0.638, 0.887, 0.653, 0.887, 0.657, 0.922, 0.642, 0.922], [0.672, 0.886, 0.687, 0.886, 0.69, 0.924, 0.675, 0.924], [0.706, 0.885, 0.722, 0.885, 0.723, 0.922, 0.708, 0.923], [0.741, 0.882, 0.755, 0.88, 0.755, 0.901, 0.741, 0.913]] as number[][]).map((q): Lit => ({ ch, k: ch ? 1 : 0.55, s: quad(q) }))]),
      { ch: 1, s: { t: 'line', p: [[0, 1.3475], [0.21, 1.3455]], w: 0.008 } }, { ch: 2, s: box(0.404, 0.821, 0.506, 0.834, 0) },
    ],
    low: LED, high: LED, drl: LED, tail: RED, brake: RED, reverse: WHITE, drlWithLow: 0.8, low0: [0.735, 0.755], high0: [0.741, 0.7], rear0: [0.62, 0.89],
  },
  a3rally: {
    front: [
      ...pixels(0.698, 0.518, 0.064, 0.026, 3, 3),
      { ch: 1, k: 0.9, s: { t: 'line', p: [[0.44, 0.622], [0.60, 0.638], [0.755, 0.654]], w: 0.006 } },
      { ch: 0, s: { t: 'lens', c: [0.722, 0.583], r: 0.0145 } }, { ch: 0, s: { t: 'lens', c: [0.68, 0.582], r: 0.0145 } },
      { ch: 2, s: { t: 'lens', c: [0.605, 0.573], r: 0.013 } }, { ch: 2, s: { t: 'lens', c: [0.565, 0.572], r: 0.013 } },
    ],
    rear: [
      { ch: 0, s: { t: 'line', p: [[0.615, 0.804], [0.728, 0.80], [0.742, 0.768]], w: 0.009 } },
      { ch: 0, s: { t: 'line', p: [[0.40, 0.807], [0.565, 0.8]], w: 0.008 } },
      ...[0.445, 0.49, 0.535, 0.625, 0.69].flatMap((x): Lit[] => { const p: P[] = [[x - 0.014, 0.861], [x + 0.008, 0.839], [x - 0.014, 0.821]]; return [{ ch: 0, k: 0.4, s: { t: 'line', p, w: 0.008 } }, { ch: 1, s: { t: 'line', p, w: 0.011 } }]; }),
    ],
    low: LED, high: LED, drl: LED, tail: RED, brake: RED, reverse: WHITE, drlWithLow: 0.7, low0: [0.70, 0.583], high0: [0.585, 0.573], rear0: [0.66, 0.835],
  },
  bmw: {
    front: [
      { ch: 0, s: { t: 'glow', c: [0.685, 0.353], r: [0.036, 0.034] } }, { ch: 0, s: { t: 'leds', p: [[0.685, 0.353]], r: 0.011 } },
      { ch: 1, s: { t: 'ring', c: [0.632, 0.657], r: 0.0415, w: 0.0085 } }, { ch: 1, s: { t: 'ring', c: [0.513, 0.651], r: 0.0415, w: 0.0085 } },
      { ch: 0, s: { t: 'lens', c: [0.632, 0.657], r: 0.027 } }, { ch: 2, s: { t: 'lens', c: [0.513, 0.651], r: 0.027 } },
    ],
    rear: [
      { ch: 0, s: { t: 'line', p: [[0.405, 0.851], [0.645, 0.851], [0.685, 0.836], [0.704, 0.81], [0.707, 0.76]], w: 0.0085 } },
      { ch: 0, s: { t: 'line', p: [[0.43, 0.809], [0.618, 0.809], [0.65, 0.795], [0.659, 0.76]], w: 0.0085 } },
      { ch: 1, k: 0.9, s: { t: 'line', p: [[0.405, 0.851], [0.645, 0.851], [0.685, 0.836], [0.704, 0.81], [0.707, 0.76]], w: 0.012 } },
      { ch: 1, k: 0.9, s: { t: 'line', p: [[0.43, 0.809], [0.618, 0.809], [0.65, 0.795], [0.659, 0.76]], w: 0.012 } },
      { ch: 1, k: 0.55, s: { t: 'glow', c: [0.62, 0.829], r: [0.06, 0.016] } },
      { ch: 2, s: { t: 'glow', c: [0.465, 0.91], r: [0.055, 0.018] } },
    ],
    low: XENON, high: XENON, drl: CORONA, tail: RED, brake: RED, reverse: WHITE, drlWithLow: 0.8, glass: true, fog: HALOGEN, low0: [0.632, 0.657], high0: [0.513, 0.651], rear0: [0.62, 0.83],
  },
  s4: {
    front: [
      { ch: 0, s: { t: 'glow', c: [0.628, 0.3275], r: [0.035, 0.035] } }, { ch: 0, s: { t: 'leds', p: [[0.628, 0.3275]], r: 0.012 } },
      { ch: 0, s: { t: 'lens', c: [0.632, 0.632], r: 0.03 } },
      { ch: 2, s: { t: 'glow', c: [0.51, 0.631], r: [0.046, 0.046] } }, { ch: 2, s: { t: 'leds', p: [[0.509, 0.629]], r: 0.011 } },
      { ch: 1, k: 0.8, s: { t: 'leds', p: [[0.55, 0.617]], r: 0.0085 } }, { ch: 1, k: 0.28, s: { t: 'glow', c: [0.545, 0.62], r: [0.03, 0.03] } },
    ],
    rear: [
      { ch: 0, s: { t: 'glow', c: [0.575, 0.812], r: [0.05, 0.04] } }, { ch: 0, k: 0.55, s: { t: 'glow', c: [0.69, 0.812], r: [0.045, 0.036] } },
      { ch: 1, s: { t: 'glow', c: [0.575, 0.812], r: [0.07, 0.052] } },
      { ch: 2, s: { t: 'glow', c: [0.578, 0.918], r: [0.04, 0.032] } },
      { ch: 1, s: { t: 'line', p: [[0, 1.057], [0.175, 1.056]], w: 0.013 } },
    ],
    low: XENON, high: HALOGEN, drl: HALOGEN, tail: BULB_RED, brake: BULB_RED, reverse: HALOGEN, drlWithLow: 1, glass: true, fog: HALOGEN, low0: [0.632, 0.632], high0: [0.51, 0.63], rear0: [0.58, 0.812],
  },
  altima: {
    front: [
      { ch: 0, s: { t: 'glow', c: [0.643, 0.342], r: [0.036, 0.036] } }, { ch: 0, s: { t: 'leds', p: [[0.643, 0.342]], r: 0.012 } },
      { ch: 0, s: { t: 'glow', c: [0.752, 0.65], r: [0.046, 0.044] } }, { ch: 0, s: { t: 'leds', p: [[0.752, 0.65]], r: 0.013 } },
      { ch: 2, s: { t: 'glow', c: [0.648, 0.638], r: [0.04, 0.032] } }, { ch: 2, s: { t: 'leds', p: [[0.652, 0.64]], r: 0.011 } },
      { ch: 1, k: 0.7, s: { t: 'leds', p: [[0.748, 0.735]], r: 0.01 } }, { ch: 1, k: 0.22, s: { t: 'glow', c: [0.748, 0.735], r: [0.035, 0.035] } },
    ],
    rear: [
      { ch: 0, s: { t: 'glow', c: [0.669, 0.85], r: [0.056, 0.056] } }, { ch: 0, k: 0.5, s: { t: 'ring', c: [0.669, 0.85], r: 0.05, w: 0.008 } },
      { ch: 1, s: { t: 'glow', c: [0.669, 0.85], r: [0.074, 0.074] } },
      { ch: 2, s: { t: 'glow', c: [0.577, 0.801], r: [0.034, 0.034] } },
      { ch: 1, s: { t: 'cell', p: [[0, 1.092], [0.075, 1.092], [0.072, 1.12], [0, 1.12]] } },
    ],
    low: HALOGEN, high: HALOGEN, drl: HALOGEN, tail: BULB_RED, brake: BULB_RED, reverse: HALOGEN, drlWithLow: 1, fog: HALOGEN, low0: [0.752, 0.65], high0: [0.65, 0.638], rear0: [0.669, 0.85],
  },
};

/** The same lamps on a body drawn out by f (|x|, y) and k across. */
export function warpLamps(a: LampArt, f: (p: P) => P, k: number): LampArt {
  const sh = (s: Shape): Shape => (s.t === 'line' ? { ...s, p: s.p.map(f), w: s.w * k } : s.t === 'cell' ? { ...s, p: s.p.map(f) } : s.t === 'leds' ? { ...s, p: s.p.map(f), r: s.r * k } : s.t === 'glow' ? { ...s, c: f(s.c), r: [s.r[0] * k, s.r[1] * k] } : s.t === 'ring' ? { ...s, c: f(s.c), r: s.r * k, w: s.w * k } : { ...s, c: f(s.c), r: s.r * k });
  const l = (x: Lit[]) => x.map((q) => ({ ...q, s: sh(q.s) })).filter((q) => bounds([q])[0][3] < PANEL.y0 + PANEL.rear); return { ...a, front: l(a.front), rear: l(a.rear), low0: f(a.low0), high0: f(a.high0), rear0: f(a.rear0) };
}
const CH = ['#ff0000', '#00ff00', '#0000ff'];
/** Draws one map into a canvas area (x, y, w pixels wide); returns its height. */
export function drawLamps(g: CanvasRenderingContext2D, lit: Lit[], h: number, y0: number, ox: number, oy: number, W: number): number {
  const k = W / PANEL.x, H = Math.round(h * k);
  g.save(); g.beginPath(); g.rect(ox, oy, W, H); g.clip(); g.translate(ox, oy);
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; g.lineJoin = 'round';
  const X = (p: P) => p[0] * k, Y = (p: P) => H - (p[1] - y0) * k;
  const rgba = (ch: number, a: number) => `rgba(${ch === 0 ? 255 : 0},${ch === 1 ? 255 : 0},${ch === 2 ? 255 : 0},${a})`;
  const path = (p: P[], close: boolean) => { g.beginPath(); p.forEach((q, i) => (i ? g.lineTo(X(q), Y(q)) : g.moveTo(X(q), Y(q)))); if (close) g.closePath(); };
  for (const { ch, k: a = 1, s } of lit) {
    g.strokeStyle = g.fillStyle = CH[ch];
    const guide = (trace: () => void, w: number) => { for (const [f, o] of [[2.6, 0.05], [1.6, 0.1], [1, 0.45], [0.55, 0.4]]) { g.globalAlpha = o * a; g.lineWidth = Math.max(1, w * k * f); trace(); g.stroke(); } };
    const radial = (x: number, y: number, rx: number, ry: number, stops: [number, number][]) => {
      g.save(); g.globalAlpha = 1; g.translate(x, y); g.scale(1, ry / rx); const q = g.createRadialGradient(0, 0, 0, 0, 0, rx);
      for (const [t, o] of stops) q.addColorStop(t, rgba(ch, o * a)); g.fillStyle = q; g.beginPath(); g.arc(0, 0, rx, 0, 7); g.fill(); g.restore();
    };
    if (s.t === 'line') guide(() => path(s.p, false), s.w);
    else if (s.t === 'ring') { const [a0, a1] = s.a ?? [0, 360]; guide(() => { g.beginPath(); g.arc(X(s.c), Y(s.c), s.r * k, (-a0 * Math.PI) / 180, (-a1 * Math.PI) / 180, true); }, s.w); }
    else if (s.t === 'lens') radial(X(s.c), Y(s.c), s.r * k * 1.35, s.r * k * 1.35, [[0, 1], [0.38, 0.95], [0.6, 0.55], [0.72, 0.4], [0.76, 0.12], [1, 0]]);
    else if (s.t === 'glow') radial(X(s.c), Y(s.c), s.r[0] * k, s.r[1] * k, [[0, 1], [0.25, 0.8], [0.55, 0.38], [0.8, 0.14], [1, 0]]);
    else if (s.t === 'leds') for (const p of s.p) radial(X(p), Y(p), s.r * k * 1.3, s.r * k * 1.3, [[0, 1], [0.45, 0.95], [0.75, 0.35], [1, 0]]);
    else { for (const [w, o] of [[6, 0.08], [2, 0.2]]) { g.globalAlpha = o * a; g.lineWidth = w; path(s.p, true); g.stroke(); } g.globalAlpha = 0.85 * a; path(s.p, true); g.fill(); }
  }
  g.restore(); return H;
}
const LIGHTS: Record<string, P3> = { LED, XENON, HALOGEN, CORONA, RED, BULB_RED, WHITE, AMBER: [1.55, 0.66, 0.05] };
/** Lamps written down short (tools/vehicle/imports/<id>.json): { ch, k?, box | quad | line + w | ring | lens | glow | leds + r }, colours by name. */
export function lampOf(j: any): LampArt {
  const lit = (a: any[]): Lit[] => a.map((e) => ({ ch: e.ch, ...(e.k !== undefined ? { k: e.k } : {}), s: e.box ? box(e.box[0], e.box[1], e.box[2], e.box[3], e.box[4] ?? 0) : e.quad ? (e.quad.length === 8 ? quad(e.quad) : { t: 'cell', p: Array.from({ length: e.quad.length / 2 }, (_, i): P => [e.quad[2 * i], e.quad[2 * i + 1]]) }) : e.line ? { t: 'line', p: e.line, w: e.w ?? 0.012 }
    : e.ring ? { t: 'ring', c: [e.ring[0], e.ring[1]], r: e.ring[2], w: e.ring[3] ?? 0.006, ...(e.a ? { a: e.a } : {}) } : e.lens ? { t: 'lens', c: [e.lens[0], e.lens[1]], r: e.lens[2] } : e.glow ? { t: 'glow', c: [e.glow[0], e.glow[1]], r: [e.glow[2], e.glow[3] ?? e.glow[2]] } : { t: 'leds', p: e.leds, r: e.r ?? 0.004 } }));
  const c = (v: any, d: P3): P3 => (typeof v === 'string' ? LIGHTS[v] ?? d : v ?? d), front = lit(j.front), rear = lit(j.rear), low = c(j.low, HALOGEN);
  return { front, rear, low, high: c(j.high, low), drl: c(j.drl, low), tail: c(j.tail, RED), brake: c(j.brake, RED), reverse: c(j.reverse, WHITE), drlWithLow: j.drlWithLow ?? 0.8, ...(j.glass ? { glass: true } : {}), ...(j.fog ? { fog: c(j.fog, HALOGEN) } : {}), low0: j.low0, high0: j.high0 ?? j.low0, rear0: j.rear0 };
}
for (const [k, m] of Object.entries(MORE)) if (m.lamps) LAMPS[k] = lampOf(m.lamps);
/** |x|, y ranges the drawn shapes cover (for picking the surfaces that carry them). */
export function bounds(lit: Lit[]): [number, number, number, number][] {
  return lit.map(({ s }) => {
    const pts: P[] = s.t === 'line' || s.t === 'cell' || s.t === 'leds' ? s.p : [s.c];
    const m = s.t === 'line' ? s.w * 1.3 : s.t === 'ring' ? s.r + s.w : s.t === 'lens' ? s.r * 1.4 : s.t === 'glow' ? Math.max(...s.r) : s.t === 'leds' ? s.r * 1.3 : 0.004;
    return [Math.min(...pts.map((p) => p[0])) - m, Math.max(...pts.map((p) => p[0])) + m, Math.min(...pts.map((p) => p[1])) - m, Math.max(...pts.map((p) => p[1])) + m];
  });
}
