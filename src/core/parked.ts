import { by } from './quality';
/** The parked cars nearest the camera, drawn by the traffic's own good shells instead of the car park's light ones (desktops only).
 *  The car park fills the list before the cars are drawn, every frame. 16 numbers each: place 3, model, turn 4, colour 3, metal, scale, number. */
export const PARKED = { max: by(0, 12), reach: 26, n: 0, a: new Float32Array(12 * 16), models: ['rav4', 'q5', 'bmw', 'wrx', 'altima', 'mazda3'] as const };
