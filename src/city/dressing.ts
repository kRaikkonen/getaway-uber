// What stands about in the streets: planted beds, planters, road works, site fences, scaffolds, cranes, flags, cabinets, statues.
// Rows come from public/city/dressing.json (tools/city/dressing.py, from the observers' notes; format in docs/STREET_FACTS.md).
//   Loose   many of the same, instanced with a full rotation: cones, drums and boards fly when the car hits them
//   built   one of a kind: merged into cells of 120 m
//   Plants  shrubs, flowers and grass tufts of real leaves (no alpha), thinner with distance
import * as THREE from 'three/webgpu';
import { Fn, abs, attribute, cos, cross, float, fract, length, max, mix, normalize, select, sin, smoothstep, transformNormalToView, uniform, varying, vec3, dot, positionWorld, cameraPosition } from 'three/tsl';
import { by } from '../core/quality';
import { U } from '../render/kit';
import type { V3 } from '../core/types';
import type { CityData } from './cityQuery';
import type { Sight } from './chunks';
import type { Tiles } from './textures';
import { C, Prop, propMaterial } from './props';
import { flat } from './tsl';

const f: any = float, v3: any = vec3, sel: any = select;
type V = [number, number, number]; type P2 = [number, number];
export interface Row { kind: string; p: P2[]; h?: number; size?: number[]; col?: string; edge?: string; edge_h?: number; up?: number; plants?: string; flower?: string; mesh?: string; chain?: boolean; flag?: string; note?: string; form?: string; /** greens: plants one by one, four numbers each: x, z and size in tenths, kind (tools/city/campus_green.py) */ s?: number[] }
const hex = (s: string | undefined, d: V): V => { const m = /^#([0-9a-f]{6})$/i.exec(s ?? ''); if (!m) return d; return [0, 2, 4].map((i) => ((parseInt(m[1].slice(i, i + 2), 16) / 255) ** 2.2) * 0.85) as V; };
const rnd = (seed: number) => () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };

/** The ball round points (three numbers each). */
const sphere = (p: number[]): THREE.Sphere => { const b = new THREE.Box3(), v = new THREE.Vector3(); for (let i = 0; i < p.length; i += 3) b.expandByPoint(v.set(p[i], p[i + 1], p[i + 2])); const c = b.getCenter(new THREE.Vector3()); let r = 0; for (let i = 0; i < p.length; i += 3) r = Math.max(r, c.distanceToSquared(v.set(p[i], p[i + 1], p[i + 2]))); return new THREE.Sphere(c, Math.sqrt(r) + 0.01); };

// ------------------------------------------------------------------ the loose things. x along, y up, z the front
const ORANGE: V = [0.62, 0.13, 0.012], WHITE: V = [0.62, 0.61, 0.58];
const K = { jersey: 0, waterO: 1, waterW: 2, barricade: 3, panel: 4, cone: 5, drum: 6, sign: 7, bollard: 8, news: 9, flagUS: 10, flagUT: 11, cabinet: 12, table: 13, pot: 14, box: 15, rack: 16, bench: 17, hydrant: 18, hoop: 19, wave: 20, bikeA: 21, bikeB: 22, cafe: 23 } as const;
const FLIES = new Set<number>([K.waterO, K.waterW, K.barricade, K.panel, K.cone, K.drum, K.sign, K.news, K.table, K.bikeA, K.bikeB, K.cafe]);
/** An outline (z, y) drawn out along x. */
function extrude(p: Prop, pts: P2[], half: number) {
  const n = pts.length; for (let i = 0; i < n - 1; i++) { const [z0, y0] = pts[i], [z1, y1] = pts[i + 1], l = Math.hypot(z1 - z0, y1 - y0) || 1; p.quad([-half, y0, z0], [half, y0, z0], [half, y1, z1], [-half, y1, z1], [0, -(z1 - z0) / l, (y1 - y0) / l].map((q, k) => (k === 1 ? -q : q)) as V, p.code, [0, y0, half * 2, y0, half * 2, y1, 0, y1]); }
  const cy = pts.reduce((s, q) => s + q[1], 0) / n, cz = pts.reduce((s, q) => s + q[0], 0) / n;
  for (const s of [-1, 1]) for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; p.tri([s * half, a[1], a[0]], [s * half, b[1], b[0]], [s * half, cy, cz], [s, 0, 0], p.code, [a[0], a[1], b[0], b[1], cz, cy]); }
}
function looseProp(): Prop {
  const p = new Prop(), c = (code: number, q: V) => p.set(code, q[0], q[1], q[2]);
  p.id = K.jersey; p.set(C.concrete, 0.44, 0.43, 0.40); extrude(p, [[0.305, 0], [0.305, 0.075], [0.18, 0.33], [0.085, 0.81], [-0.085, 0.81], [-0.18, 0.33], [-0.305, 0.075], [-0.305, 0]], 1.52);
  for (const [id, col] of [[K.waterO, ORANGE], [K.waterW, WHITE]] as const) {
    p.id = id; c(C.paint, col); extrude(p, [[0.23, 0], [0.23, 0.3], [0.13, 0.42], [0.11, 1.0], [-0.11, 1.0], [-0.13, 0.42], [-0.23, 0.3], [-0.23, 0]], 0.9);
    for (const x of [-0.6, -0.2, 0.2, 0.6]) for (const s of [-1, 1]) p.at(x, 0.46, s * 0.12, 0.05, 0.025, 0.46); p.pole(0.5, 1, 0, 0.06, 0.06, 0.04, 8, true);
  }
  p.id = K.barricade; for (const x of [-1.05, 1.05]) { p.set(C.metal, 0.4).rod([x, 0, -0.45], [x, 0, 0.45], 0.028).rod([x, 0, 0], [x, 1.55, 0], 0.028); } for (const y of [0.35, 0.8, 1.25]) p.set(C.hazard, 1).at(0, y, 0, 1.22, 0.02, 0.2);
  for (const x of [-1.0, 1.0]) { p.set(C.paint, 0.55, 0.3, 0.01).pole(x, 1.55, 0, 0.09, 0.09, 0.17, 8, true); p.set(C.blink, 1).pole(x, 1.6, 0, 0.095, 0.095, 0.09, 8); }
  p.id = K.panel; for (let k = -6; k < 7; k++) {   // broad slanting stripes, cut at the board's ends
    c(C.paint, k & 1 ? ORANGE : WHITE); const w = 0.42, x0 = k * w, cl = (x: number) => Math.max(-1.83, Math.min(1.83, x)); if (x0 > 2.4 || x0 < -2.9) continue;
    for (const z of [0.035, -0.035]) p.quad([cl(x0 - 0.55), 0.28, z], [cl(x0 - 0.55 + w), 0.28, z], [cl(x0 + 0.55 + w), 1.5, z], [cl(x0 + 0.55), 1.5, z], [0, 0, Math.sign(z)], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]);
  }
  p.set(C.wood, 0.26, 0.19, 0.12).at(0, 0.27, 0, 1.83, 0.03, 0.03).at(0, 1.5, 0, 1.83, 0.03, 0.03); for (const x of [-1.4, 1.4]) p.at(x, 0, 0, 0.045, 0.5, 0.09).at(x, 0.05, -0.05, 0.045, 0.03, 1.4);
  p.id = K.cone; p.set(C.paint, 0.03).at(0, 0, 0, 0.18, 0.18, 0.03); c(C.paint, ORANGE).pole(0, 0.03, 0, 0.135, 0.098, 0.25, 12); c(C.paint, WHITE).pole(0, 0.28, 0, 0.1, 0.078, 0.15, 12); c(C.paint, ORANGE).pole(0, 0.43, 0, 0.076, 0.069, 0.05, 12); c(C.paint, WHITE).pole(0, 0.48, 0, 0.07, 0.056, 0.1, 12); c(C.paint, ORANGE).pole(0, 0.58, 0, 0.055, 0.035, 0.13, 12, true);
  p.id = K.drum; p.set(C.paint, 0.02).pole(0, 0, 0, 0.36, 0.34, 0.07, 14, true); for (let k = 0; k < 6; k++) c(C.paint, k & 1 ? WHITE : ORANGE).pole(0, 0.07 + k * 0.155, 0, 0.292 - k * 0.008, 0.284 - k * 0.008, 0.155, 14, k === 5); p.set(C.paint, 0.03).at(0, 1.0, 0, 0.12, 0.02, 0.05);
  p.id = K.sign; p.set(C.metal, 0.35).rod([0, 0.1, 0], [0, 2.35, 0], 0.022); for (const [x, z] of [[-0.6, 0.5], [0.6, 0.5], [-0.6, -0.5], [0.6, -0.5]]) p.rod([0, 0.35, 0], [x, 0, z], 0.018);
  for (const [r, z, q] of [[0.86, 0.03, [0.02, 0.02, 0.02]], [0.82, 0.034, ORANGE]] as [number, number, V][]) { c(C.paint, q); p.quad([0, 1.5 - r, z], [r, 1.5, z], [0, 1.5 + r, z], [-r, 1.5, z], [0, 0, 1], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } c(C.paint, ORANGE); p.quad([0, 0.64, 0.02], [0.86, 1.5, 0.02], [0, 2.36, 0.02], [-0.86, 1.5, 0.02], [0, 0, -1], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]);
  p.set(C.paint, 0.02); for (const [y, w] of [[1.72, 0.36], [1.49, 0.5], [1.26, 0.36]]) p.at(0, y - 0.05, 0.036, w, 0.002, 0.1);   // three lines of lettering, seen from the road
  p.id = K.bollard; p.set(C.paint, 0.016).pole(0, 0, 0, 0.13, 0.11, 0.12, 10).pole(0, 0.12, 0, 0.075, 0.065, 0.7, 10).pole(0, 0.82, 0, 0.095, 0.095, 0.05, 10, true).pole(0, 0.87, 0, 0.05, 0.085, 0.06, 10).pole(0, 0.93, 0, 0.085, 0.03, 0.08, 10, true);
  p.id = K.news; p.set(C.paint, 0.03, 0.08, 0.2).at(0, 0.25, 0, 0.25, 0.2, 0.85); p.set(C.glass, 0.2).at(0, 0.62, 0.2, 0.2, 0.006, 0.38); p.set(C.metal, 0.1).at(0, 0, 0, 0.05, 0.05, 0.25).at(0, 0, 0, 0.2, 0.17, 0.03);
  for (const id of [K.flagUS, K.flagUT]) {
    p.id = id; p.set(C.concrete, 0.4).pole(0, 0, 0, 0.32, 0.28, 0.15, 10, true); p.set(C.metal, 0.6).pole(0, 0.1, 0, 0.075, 0.035, 9.2, 8, true); p.set(C.metal, 0.6, 0.42, 0.1).pole(0, 9.3, 0, 0.03, 0.08, 0.08, 8).pole(0, 9.38, 0, 0.08, 0.02, 0.08, 8, true);
    const W = 2.4, H = 1.35, wave = (x: number, y: number): V => [0.05 + x * 0.96, 7.8 + y - x * x * 0.05, Math.sin(x * 3.1) * 0.13 * x + Math.sin(x * 6.3 + y * 2) * 0.035 * x], cloth = (x0: number, x1: number, y0: number, y1: number, q: V, off = 0) => { c(C.paint, q); const n = Math.max(1, Math.ceil((x1 - x0) / 0.25)); for (let i = 0; i < n; i++) { const a = x0 + ((x1 - x0) * i) / n, b = x0 + ((x1 - x0) * (i + 1)) / n, m = (a + b) / 2, s = -(Math.cos(m * 3.1) * 0.4 * m * 0.9), l = Math.hypot(1, s); for (const e of off ? [off, -off] : [0]) { const o = (w: V): V => [w[0], w[1], w[2] + e]; p.quad(o(wave(a, y0)), o(wave(b, y0)), o(wave(b, y1)), o(wave(a, y1)), [s / l, 0, 1 / l], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } } };
    if (id === K.flagUS) {
      for (let k = 0; k < 13; k++) cloth(k > 5 ? W * 0.4 : 0, W, (k * H) / 13, ((k + 1) * H) / 13, k & 1 ? WHITE : [0.42, 0.012, 0.022]); cloth(0, W * 0.4, (6 * H) / 13, H, [0.016, 0.026, 0.12]);
      for (let r = 0; r < 9; r++) for (let q = 0; q < (r & 1 ? 5 : 6); q++) { const x = W * 0.4 * ((q + (r & 1 ? 1 : 0.5)) / 6), y = (6 * H) / 13 + ((7 * H) / 13) * ((r + 0.7) / 9.4); cloth(x - 0.022, x + 0.022, y - 0.022, y + 0.022, WHITE, 0.006); }
    } else { cloth(0, W, 0, H * 0.3, [0.33, 0.035, 0.03]); cloth(0, W, H * 0.3, H * 0.58, WHITE); cloth(0, W, H * 0.58, H, [0.008, 0.026, 0.10]); cloth(W * 0.4, W * 0.6, H * 0.36, H * 0.84, [0.62, 0.36, 0.03], 0.006); cloth(W * 0.43, W * 0.57, H * 0.4, H * 0.8, [0.008, 0.026, 0.10], 0.01); cloth(W * 0.46, W * 0.54, H * 0.47, H * 0.72, [0.62, 0.36, 0.03], 0.014); }
  }
  p.id = K.cabinet; p.set(C.concrete, 0.36).at(0, -0.05, 0, 0.72, 0.5, 0.16); p.set(C.paint, 0.155, 0.185, 0.15).at(0, 0.11, 0, 0.62, 0.4, 1.32).at(0, 1.43, 0, 0.66, 0.44, 0.05); for (const x of [-0.31, 0.31]) { p.set(C.paint, 0.125, 0.15, 0.12).at(x, 0.2, 0.402, 0.285, 0.006, 1.14); p.set(C.metal, 0.3).at(x * 0.25, 0.75, 0.415, 0.015, 0.012, 0.16); for (let k = 0; k < 6; k++) p.set(C.paint, 0.06, 0.07, 0.055).at(x, 0.3 + k * 0.05, 0.41, 0.2, 0.004, 0.018); }
  p.id = K.table; p.set(C.metal, 0.12).pole(0, 0, 0, 0.26, 0.24, 0.03, 10, true).pole(0, 0, 0, 0.025, 0.025, 2.3, 6).pole(0, 0.72, 0, 0.42, 0.42, 0.025, 14, true); c(C.paint, [0.18, 0.02, 0.02]).pole(0, 2.0, 0, 1.25, 0.05, 0.42, 8, true); for (const a of [0.4, 2.5, 4.6]) { const x = Math.cos(a) * 0.75, z = Math.sin(a) * 0.75; p.set(C.metal, 0.1).at(x, 0.44, z, 0.2, 0.2, 0.025).at(x * 1.24, 0.46, z * 1.24, 0.16, 0.02, 0.4, -Math.sin(a), Math.cos(a)); for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) p.rod([x + i * 0.18, 0, z + j * 0.18], [x + i * 0.18, 0.45, z + j * 0.18], 0.012); }
  p.id = K.pot; p.set(C.concrete, 0.5, 0.48, 0.43).pole(0, 0, 0, 0.36, 0.40, 0.08, 14).pole(0, 0.08, 0, 0.32, 0.55, 0.5, 14).pole(0, 0.58, 0, 0.6, 0.6, 0.08, 14, true); p.set(C.leafy, 0.045, 0.032, 0.023).pole(0, 0.655, 0, 0.53, 0.5, 0.015, 14, true);
  p.id = K.box; p.set(C.concrete, 0.46, 0.44, 0.40); for (const s of [-1, 1]) p.at(0, 0, s * 0.52, 1.2, 0.08, 0.62).at(s * 1.12, 0, 0, 0.08, 0.44, 0.62); p.set(C.leafy, 0.045, 0.032, 0.023).at(0, 0.1, 0, 1.06, 0.46, 0.44);
  p.id = K.rack; p.set(C.metal, 0.3); for (const x of [-0.9, 0, 0.9]) p.rod([x, 0, -0.35], [x, 0.85, -0.35], 0.026, 6).rod([x, 0.85, -0.35], [x, 0.85, 0.35], 0.026, 6).rod([x, 0.85, 0.35], [x, 0, 0.35], 0.026, 6);
  p.id = K.hoop; p.set(C.metal, 0.3).rod([0, 0, -0.35], [0, 0.72, -0.35], 0.026, 6).rod([0, 0.72, -0.35], [0, 0.85, -0.22], 0.026, 6).rod([0, 0.85, -0.22], [0, 0.85, 0.22], 0.026, 6).rod([0, 0.85, 0.22], [0, 0.72, 0.35], 0.026, 6).rod([0, 0.72, 0.35], [0, 0, 0.35], 0.026, 6);
  p.id = K.wave; p.set(C.metal, 0.3); { const at = (i: number): V => [-1 + i / 9, 0.62 - 0.25 * Math.cos((i / 18) * 6.2832 * 3), 0]; for (let i = 0; i < 18; i++) p.rod(at(i), at(i + 1), 0.028, 5); for (const x of [-1, 1]) p.rod([x, 0, 0], [x, 0.37, 0], 0.028, 5); }
  for (const [id, col] of [[K.bikeA, [0.02, 0.022, 0.025]], [K.bikeB, [0.03, 0.09, 0.2]]] as [number, V][]) {   // leaning on its stand, the wheels along z
    p.id = id; const v = (z: number, y: number, x = 0): V => [0.1 + x + y * 0.09, y, z], N = by(8, 14); for (const z of [-0.52, 0.52]) { p.set(C.paint, 0.014); for (let k = 0; k < N; k++) { const a = (k / N) * 6.2832, b = ((k + 1) / N) * 6.2832; p.rod(v(z + Math.cos(a) * 0.33, 0.34 + Math.sin(a) * 0.33), v(z + Math.cos(b) * 0.33, 0.34 + Math.sin(b) * 0.33), 0.018, 3); } p.set(C.metal, 0.35); for (let k = 0; k < by(2, 5); k++) { const a = (k / by(2, 5)) * 3.1416; p.rod(v(z - Math.cos(a) * 0.32, 0.34 - Math.sin(a) * 0.32), v(z + Math.cos(a) * 0.32, 0.34 + Math.sin(a) * 0.32), 0.004, 3); } }
    c(C.paint, col).rod(v(0.38, 0.78), v(-0.06, 0.3), 0.022, 4).rod(v(-0.06, 0.3), v(-0.2, 0.82), 0.018, 4).rod(v(0.36, 0.84), v(-0.17, 0.74), 0.018, 4).rod(v(-0.52, 0.34), v(-0.06, 0.3), 0.012, 3).rod(v(-0.52, 0.34), v(-0.17, 0.74), 0.01, 3).rod(v(0.52, 0.34), v(0.34, 0.96), 0.016, 4); p.set(C.paint, 0.014).rod(v(0.36, 0.98, -0.25), v(0.36, 0.98, 0.25), 0.014, 4).rod(v(-0.33, 0.88), v(-0.08, 0.88), 0.045, 5);
  }
  p.id = K.cafe; p.set(C.metal, 0.14).pole(0, 0, 0, 0.25, 0.23, 0.03, 10, true).pole(0, 0, 0, 0.03, 0.03, 0.72, 6).pole(0, 0.72, 0, 0.42, 0.42, 0.025, 14, true); for (const a of [0.3, 1.9, 3.4, 5.1]) { const x = Math.cos(a), z = Math.sin(a), s = (r: number, o: number, y: number): V => [x * r - z * o, y, z * r + x * o]; p.set(C.metal, 0.12); for (const r of [0.6, 0.94]) for (const o of [-0.18, 0.18]) p.rod(s(r, o, 0), s(r, o, r > 0.7 ? 0.84 : 0.44), 0.012, 3); p.at(x * 0.77, 0.43, z * 0.77, 0.19, 0.2, 0.02, x, z).at(x * 0.94, 0.62, z * 0.94, 0.012, 0.19, 0.22, x, z); }
  p.id = K.hydrant; p.set(C.paint, 0.72, 0.32, 0.018).pole(0, 0, 0, 0.18, 0.18, 0.05, 14, true).pole(0, 0.05, 0, 0.115, 0.11, 0.42, 14).pole(0, 0.47, 0, 0.17, 0.17, 0.045, 14, true).pole(0, 0.52, 0, 0.155, 0.155, 0.05, 14, true); p.set(C.paint, 0.018, 0.09, 0.045).pole(0, 0.57, 0, 0.14, 0.125, 0.05, 14, true).pole(0, 0.62, 0, 0.12, 0.05, 0.14, 14, true).pole(0, 0.76, 0, 0.032, 0.032, 0.06, 5, true); p.set(C.paint, 0.72, 0.32, 0.018).rod([-0.21, 0.34, 0], [0.21, 0.34, 0], 0.06, 10).rod([-0.24, 0.34, 0], [-0.2, 0.34, 0], 0.075, 10).rod([0.2, 0.34, 0], [0.24, 0.34, 0], 0.075, 10).rod([0, 0.3, 0], [0, 0.3, 0.2], 0.085, 10).rod([0, 0.3, 0.19], [0, 0.3, 0.23], 0.1, 10);
  p.id = K.bench; for (const x of [-0.8, 0.8]) p.set(C.paint, 0.016).at(x, 0, 0, 0.03, 0.26, 0.42).at(x, 0.42, -0.24, 0.03, 0.03, 0.42); for (const z of [-0.14, 0, 0.14]) p.set(C.wood, 0.2, 0.12, 0.06).at(0, 0.42, z, 0.95, 0.06, 0.04); for (const y of [0.56, 0.72]) p.at(0, y, -0.26, 0.95, 0.02, 0.12);
  return p;
}

/** Instances of a family of shapes that lie in one geometry: a mesh for every kind that occurs, so that an instance costs only its own triangles (the vertices are shared). */
class Kinds {
  readonly root = new THREE.Group(); private parts = new Map<number, { g: THREE.InstancedBufferGeometry; m: THREE.Mesh; a: THREE.InstancedBufferAttribute[]; n: number }>();
  /** id: the attribute whose first number is a vertex's kind; attr: instance attributes, four numbers each */
  constructor(src: THREE.BufferGeometry, id: string, attr: string[], count: Map<number, number>, cap: number, mat: THREE.Material, name: string, shadow: boolean) {
    const ids = src.getAttribute(id), ix = src.index!.array;
    for (const [k, n] of count) {
      const own: number[] = []; for (let i = 0; i < ix.length; i += 3) if (ids.getX(ix[i]) === k) own.push(ix[i], ix[i + 1], ix[i + 2]); if (!own.length) continue;
      const g = new THREE.InstancedBufferGeometry(); for (const q in src.attributes) g.setAttribute(q, src.attributes[q]); g.setIndex(own); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5); g.instanceCount = 0;
      const a = attr.map((q) => { const w = new THREE.InstancedBufferAttribute(new Float32Array(Math.max(1, Math.min(n, cap)) * 4), 4); w.setUsage(THREE.DynamicDrawUsage); g.setAttribute(q, w); return w; }), m = new THREE.Mesh(g, mat); m.name = `${name} ${k}`; m.frustumCulled = false; m.castShadow = shadow; m.receiveShadow = true; m.visible = false; this.root.add(m); this.parts.set(k, { g, m, a, n: 0 });
    }
  }
  begin() { for (const p of this.parts.values()) p.n = 0; }
  /** One more of kind k: its numbers, from[j] at at[j] for the j-th attribute. */
  put(k: number, from: Float32Array[], at: number[]) { const p = this.parts.get(k); if (!p || p.n * 4 >= p.a[0].array.length) return; const o = p.n++ * 4; for (let j = 0; j < from.length; j++) for (let i = 0; i < 4; i++) p.a[j].array[o + i] = from[j][at[j] + i]; }
  end() { for (const p of this.parts.values()) { p.m.visible = p.n > 0; p.g.instanceCount = p.n; if (p.n) for (const w of p.a) { w.clearUpdateRanges(); w.addUpdateRange(0, p.n * 4); w.needsUpdate = true; } } }
}
const tally = (n: number, k: (i: number) => number) => { const c = new Map<number, number>(); for (let i = 0; i < n; i++) c.set(k(i), (c.get(k(i)) ?? 0) + 1); return c; };

const HALF: Partial<Record<number, number>> = { [K.waterO]: 0.95, [K.waterW]: 0.95, [K.barricade]: 1.2, [K.panel]: 1.8 };
class Loose {
  readonly root: THREE.Group; private kinds: Kinds;
  /** x y z kind | quaternion | velocity | spin, per thing */
  private X: Float32Array; private Q: Float32Array; private Vv: Float32Array; private W: Float32Array; private moving = new Set<number>(); private home: Float32Array; private dirty = false; readonly n: number; private fx = 0; private fz = 0; private seen: number[] = [];
  constructor(T: Tiles, rows: number[][], private q: CityData, private cap = by(200, 700), private reach = by(75, 260)) {
    const n = (this.n = rows.length); this.X = new Float32Array(n * 4); this.Q = new Float32Array(n * 4); this.Vv = new Float32Array(n * 3); this.W = new Float32Array(n * 3);
    rows.forEach((r, i) => { this.X.set([r[0], r[1], r[2], r[3]], i * 4); const h = -r[4] / 2; this.Q.set([0, Math.sin(h), 0, Math.cos(h)], i * 4); }); this.home = Float32Array.from([...this.X, ...this.Q]);
    const X: any = attribute('iX', 'vec4'), Qn: any = attribute('iQ', 'vec4'), pid: any = attribute('pid', 'vec2'), turn = (v: any): any => { const t: any = cross(Qn.xyz, v).mul(2); return v.add(t.mul(Qn.w)).add(cross(Qn.xyz, t)); };
    const mat = propMaterial(T, { position: turn((attribute as any)('position', 'vec3')).mul(sel(abs(pid.x.sub(X.w)).lessThan(0.5), f(1), f(0))).add(X.xyz), normal: turn((attribute as any)('normal', 'vec4').xyz) });
    this.kinds = new Kinds(looseProp().geometry(true), 'pid', ['iX', 'iQ'], tally(n, (i) => rows[i][3]), cap, mat, 'loose things', true); this.root = this.kinds.root;
  }
  update(s: Sight) {
    const X = this.X, r2 = this.reach * this.reach; this.seen.length = 0;
    for (let i = 0; i < this.n && this.seen.length < this.cap; i++) { const x = X[i * 4], y = X[i * 4 + 1], z = X[i * 4 + 2], d = (x - s.x) ** 2 + (z - s.z) ** 2; if (d > r2 || (d > 1600 && !s.sees(x, y, z, x, y + 3, z, 3))) continue; this.seen.push(i); }
    this.write();
  }
  private write() { this.kinds.begin(); for (const i of this.seen) this.kinds.put(this.X[i * 4 + 3], [this.X, this.Q], [i * 4, i * 4]); this.kinds.end(); this.dirty = false; }
  /** Everything light in the way of a car (centre c, velocity taken from its movement) is thrown aside; what lies about falls and rolls out. */
  step(dt: number, c: V3): number {
    const vx = (c.x - this.fx) / Math.max(dt, 1e-3), vz = (c.z - this.fz) / Math.max(dt, 1e-3), v = Math.hypot(vx, vz); this.fx = c.x; this.fz = c.z; let hits = 0;
    if (v > 1.2 && v < 110) { const ux = vx / v, uz = vz / v; for (const i of this.seen) {
      const k = this.X[i * 4 + 3]; if (!FLIES.has(k)) continue; const dx = this.X[i * 4] - c.x, dz = this.X[i * 4 + 2] - c.z; if (dx * dx + dz * dz > 25 || Math.abs(this.X[i * 4 + 1] - c.y) > 2.5) continue;
      const along = dx * ux + dz * uz, side = -dx * uz + dz * ux, w = HALF[k] ?? 0.3; if (along < -1.8 || along > 2.4 + v * dt || Math.abs(side) > 0.95 + w) continue;
      if (this.moving.has(i) && this.Vv[i * 3] * ux + this.Vv[i * 3 + 2] * uz > v * 0.4) continue;   // already on its way
      const m = k === K.waterO || k === K.waterW ? 0.45 : 0.85, o = Math.sign(side || 1) * (0.5 + 0.5 * Math.random()); this.Vv.set([vx * m - uz * o * v * 0.22, 1 + Math.min(v * 0.16, 6) * (0.6 + Math.random() * 0.6), vz * m + ux * o * v * 0.22], i * 3); this.W.set([(uz * v * 0.35 + (Math.random() - 0.5) * 6), (Math.random() - 0.5) * 7, (-ux * v * 0.35 + (Math.random() - 0.5) * 6)], i * 3); this.moving.add(i); hits++;
    } }
    for (const i of this.moving) {
      const X = this.X, V = this.Vv, W = this.W, a = i * 4, b = i * 3; V[b + 1] -= 9.81 * dt; X[a] += V[b] * dt; X[a + 1] += V[b + 1] * dt; X[a + 2] += V[b + 2] * dt; const g = this.q.height(X[a], X[a + 2]) + 0.16;
      if (X[a + 1] < g) { X[a + 1] = g; V[b + 1] = Math.abs(V[b + 1]) > 1 ? -V[b + 1] * 0.32 : 0; const e = Math.exp(-3.2 * dt * (V[b + 1] ? 6 : 1)); for (const w of [V, W]) { w[b] *= e; w[b + 2] *= e; } W[b + 1] *= e; }
      const q = [this.Q[a], this.Q[a + 1], this.Q[a + 2], this.Q[a + 3]], h = dt / 2, x = W[b] * h, y = W[b + 1] * h, z = W[b + 2] * h, r = [q[0] + x * q[3] + y * q[2] - z * q[1], q[1] + y * q[3] + z * q[0] - x * q[2], q[2] + z * q[3] + x * q[1] - y * q[0], q[3] - x * q[0] - y * q[1] - z * q[2]], l = Math.hypot(r[0], r[1], r[2], r[3]); for (let j = 0; j < 4; j++) this.Q[a + j] = r[j] / l;
      if (Math.hypot(V[b], V[b + 1], V[b + 2]) < 0.12 && Math.hypot(W[b], W[b + 1], W[b + 2]) < 0.3) this.moving.delete(i); this.dirty = true;
    }
    if (this.dirty) this.write(); return hits;
  }
  /** A new run: everything stands again. */
  reset() { this.X.set(this.home.subarray(0, this.n * 4)); this.Q.set(this.home.subarray(this.n * 4)); this.moving.clear(); this.dirty = true; }
}

// ------------------------------------------------------------------ plants: every leaf two triangles, folded along its middle
const PLANT = { shrub: 0, flowers: 1, tuft: 2, hedge: 3, reed: 4 } as const;
function plantGeometry(lod: number): THREE.InstancedBufferGeometry {
  const p: number[] = [], n: number[] = [], e: number[] = [], idx: number[] = [], R = rnd(7 + lod);
  const leaf = (o: V, d: V, up: V, l: number, w: number, kind: number, tone: number, petal = 0) => {   // from o along d, facing up
    const s = new THREE.Vector3(...d).cross(new THREE.Vector3(...up)).normalize().multiplyScalar(w / 2), k = p.length / 3, m: V = [o[0] + d[0] * l * 0.45, o[1] + d[1] * l * 0.45, o[2] + d[2] * l * 0.45], t: V = [o[0] + d[0] * l, o[1] + d[1] * l - l * 0.12, o[2] + d[2] * l];
    p.push(...o, m[0] + s.x + up[0] * w * 0.2, m[1] + s.y + up[1] * w * 0.2, m[2] + s.z + up[2] * w * 0.2, ...t, m[0] - s.x + up[0] * w * 0.2, m[1] - s.y + up[1] * w * 0.2, m[2] - s.z + up[2] * w * 0.2); for (let i = 0; i < 4; i++) { n.push(up[0], up[1], up[2]); e.push(kind, tone, petal, lod); } idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
  };
  const dome = (kind: number, count: number, rx: number, ry: number, rz: number, y0: number, size: number, square = 1) => { for (let i = 0; i < count; i++) {
    const a = R() * 6.2832, y = R() ** 0.95, r = Math.sqrt(Math.max(0, 1 - (y * 0.96) ** (square > 1 ? 8 : 2))) * (0.8 + 0.2 * R()), q = square > 1 ? 1 / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))) : 1, o: V = [Math.cos(a) * r * rx * q, y0 + y * ry, Math.sin(a) * r * rz * q], u = new THREE.Vector3(Math.cos(a) * r + (R() - 0.5) * 0.9, y * 0.9 + 0.25 + (R() - 0.5) * 0.6, Math.sin(a) * r + (R() - 0.5) * 0.9).normalize(), d = new THREE.Vector3(R() - 0.5, R() * 0.6 - 0.15, R() - 0.5).cross(u).normalize();
    leaf(o, [d.x, d.y, d.z], [u.x, u.y, u.z], size * (0.75 + R() * 0.5), size * 0.55, kind, (0.35 + 0.65 * y) * (0.75 + 0.5 * R()));
  } };
  // the dark inside of a bush: a rough ball that no daylight comes through, the leaves stand on it
  const core = (kind: number, rx: number, ry: number, rz: number, y0: number, square: boolean) => {
    const M = lod ? 5 : 8, H = lod ? 2 : 4, b = p.length / 3; for (let j = 0; j <= H; j++) for (let i = 0; i < M; i++) {
      const a = (i / M) * 6.2832, t = j / H, w = (square ? Math.sqrt(1 - t ** 8 * 0.8) : Math.cos(t * 1.35)) * (0.9 + 0.2 * R()), q = square ? 1 / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))) : 1, y = square ? t : Math.sin(t * 1.5708);
      p.push(Math.cos(a) * rx * w * q, y0 + y * ry, Math.sin(a) * rz * w * q); const u = new THREE.Vector3(Math.cos(a) * w, y * 0.9 + 0.2, Math.sin(a) * w).normalize(); n.push(u.x, u.y, u.z); e.push(kind, lod ? 0.2 + 0.3 * t : 0.07 + 0.12 * t, 0, lod);
    }
    for (let j = 0; j < H; j++) for (let i = 0; i < M; i++) { const c = b + j * M + i, d = b + j * M + ((i + 1) % M); idx.push(c, d, d + M, c, d + M, c + M); } for (let i = 1; i < M - 1; i++) idx.push(b + H * M, b + H * M + i, b + H * M + i + 1);
  };
  { const q = lod ? 0.84 : 1; core(PLANT.shrub, 0.33 * q, 0.52 * q, 0.33 * q, 0, false); } core(PLANT.hedge, 0.4, 0.66, 0.25, 0, true);
  const N = lod ? by(26, 44) : by(170, 300, 420), S = lod ? by(0.3, 0.25) : by(0.165, 0.135, 0.115); dome(PLANT.shrub, N, 0.48, 0.72, 0.48, 0.04, S); dome(PLANT.hedge, Math.round(N * 1.4), 0.5, 0.8, 0.34, 0.02, S, 2);
  const stems = lod ? by(7, 10) : by(16, 26); for (let i = 0; i < stems; i++) {   // a clump of tulips: two broad leaves and a cup each
    const a = R() * 6.2832, r = Math.sqrt(R()) * 0.42, x = Math.cos(a) * r, z = Math.sin(a) * r, h = 0.3 + R() * 0.12; for (const q of [0, 2.4]) { const b = a + q + R(); leaf([x, 0.01, z], [Math.cos(b) * 0.42, 0.9, Math.sin(b) * 0.42], [-Math.cos(b) * 0.6, 0.6, -Math.sin(b) * 0.6], 0.24, lod ? 0.11 : 0.06, PLANT.flowers, 0.8); }
    if (!lod) leaf([x, 0, z], [0, 1, 0], [1, 0.1, 0], h, 0.012, PLANT.flowers, 0.7); const M = lod ? 2 : 5; for (let k = 0; k < M; k++) { const b = (k / M) * (lod ? 3.1416 : 6.2832), c = Math.cos(b), s = Math.sin(b); leaf([x - (lod ? 0 : 0) + c * 0.006, h - 0.01, z + s * 0.006], [c * 0.36, 0.93, s * 0.36], [c * 0.9, 0.35, s * 0.9], 0.085, lod ? 0.062 : 0.056, PLANT.flowers, 0.9 + R() * 0.2, 1); }
  }
  for (let i = 0; i < (lod ? 14 : 70); i++) { const a = R() * 6.2832, l = 0.15 + R() * 0.7; leaf([Math.cos(a) * 0.05 * R(), 0, Math.sin(a) * 0.05 * R()], [Math.cos(a) * l, 1 - l * 0.4, Math.sin(a) * l], [-Math.cos(a) * 0.5, 0.6, -Math.sin(a) * 0.5], 0.75 + R() * 0.35, lod ? 0.05 : 0.018, PLANT.tuft, 0.6 + R() * 0.6); }
  // feather reed grass in autumn: arching blades, and stiff stalks a man's chest high with their golden plumes
  for (let i = 0; i < (lod ? 10 : 60); i++) { const a = R() * 6.2832, l = 0.35 + R() * 0.6; leaf([Math.cos(a) * 0.09 * R(), 0, Math.sin(a) * 0.09 * R()], [Math.cos(a) * l, 1 - l * 0.3, Math.sin(a) * l], [-Math.cos(a) * 0.5, 0.6, -Math.sin(a) * 0.5], 0.55 + R() * 0.35, lod ? 0.06 : 0.014, PLANT.reed, 0.75 + R() * 0.6); }
  for (let i = 0; i < (lod ? 12 : by(48, 96)); i++) {
    const a = R() * 6.2832, l = 0.03 + R() * 0.3, r = 0.16 * Math.sqrt(R()), h = 0.92 + R() * 0.36, d: V = [Math.cos(a) * l, 1, Math.sin(a) * l], o: V = [Math.cos(a) * r, 0, Math.sin(a) * r], at = (t: number): V => [o[0] + d[0] * t * h, t * h, o[2] + d[2] * t * h], face: V = [Math.cos(a + 1.3), 0.25, Math.sin(a + 1.3)], tone = 0.75 + R() * 0.45;
    leaf(o, d, face, h * 0.8, lod ? 0.014 : 0.0045, PLANT.reed, tone * 0.8, 1); for (const q of lod ? [0] : [0, 1.6]) leaf(at(0.66), d, [Math.cos(a + 1.3 + q), 0.25, Math.sin(a + 1.3 + q)], h * 0.4, lod ? 0.036 : 0.0155, PLANT.reed, tone, 1);
  }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('leaf', new THREE.Float32BufferAttribute(e, 4)); g.setIndex(idx); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5); g.instanceCount = 0; return g;
}
class Plants {
  readonly root = new THREE.Group(); private K: Kinds[]; private D = by([9, 60], [22, 130], [38, 170]); private cap = by([60, 420], [260, 2200], [650, 2600]);
  /** squares of 16 m: middle, first and last row; the nearest are filled first, so that a full budget thins the far ones and never leaves a hole */
  private cells: { x: number; z: number; a: number; b: number; d: number }[] = []; private T: Float32Array;
  /** rows: x y z size | kind turn hue tone | petal r g b seed */
  constructor(src: Float32Array) {
    const by16 = new Map<string, number[]>(); for (let i = 0; i < src.length; i += 12) { const k = Math.floor(src[i] / 16) + ' ' + Math.floor(src[i + 2] / 16), l = by16.get(k); if (l) l.push(i); else by16.set(k, [i]); }
    const T = (this.T = new Float32Array(src.length)); let o = 0; for (const [k, l] of by16) { const [x, z] = k.split(' ').map(Number), a = o; for (const i of l) { T.set(src.subarray(i, i + 12), o); o += 12; } this.cells.push({ x: x * 16 + 8, z: z * 16 + 8, a, b: o, d: 0 }); }
    const mat = this.material(), count = tally(T.length / 12, (i) => T[i * 12 + 4]); this.K = [0, 1].map((l) => new Kinds(plantGeometry(l), 'leaf', ['iA', 'iB', 'iC'], count, this.cap[l], mat, 'plants ' + l, l === 0)); for (const k of this.K) this.root.add(k.root);
  }
  /** The camera, and how far the fine and the plain plants go now: nearer where there are more than fit. In the shader they grow and shrink over the last part of it. */
  private eye = uniform(new THREE.Vector3()); private to = uniform(new THREE.Vector2(...this.D)); private want = [...this.D]; private far = new Uint16Array(256); private close = new Uint16Array(256); private hits: number[] = []; private sight: Sight | null = null; private ux = 1e9; private uz = 1e9;
  /** Every frame. */
  follow(p: THREE.Vector3) {
    this.eye.value.copy(p); const t = this.to.value; for (const k of ['x', 'y'] as const) { const w = this.want[k === 'x' ? 0 : 1]; t[k] = w < t[k] ? w : Math.min(w, t[k] + Math.max(0.02, (w - t[k]) * 0.05)); }
    if (this.sight && (p.x - this.ux) ** 2 + (p.z - this.uz) ** 2 > 6) this.update(this.sight, p.x, p.z);
  }
  update(s: Sight, sx = s.x, sz = s.z) {
    this.sight = s; this.ux = sx; this.uz = sz; const T = this.T, n = [0, 0], EARLY = 3, from = [T, T, T], [D0, D1] = this.D, H = this.hits, bins = [this.close, this.far]; H.length = 0; bins[0].fill(0); bins[1].fill(0); for (const k of this.K) k.begin();
    for (const c of this.cells) { if ((c.x - sx) ** 2 + (c.z - sz) ** 2 > (D1 + 12) ** 2) continue; for (let i = c.a; i < c.b; i += 12) { const x = T[i], y = T[i + 1], z = T[i + 2], d = Math.sqrt((x - sx) ** 2 + (z - sz) ** 2); if (d > D1 || (d > 17 && !s.sees(x, y, z, x, y + 1.5, z, 1.5))) continue; H.push(i, d); if (d < D0 + EARLY) this.close[d | 0]++; this.far[d | 0]++; } }
    // as far as the budget goes, whole metres
    const reach = bins.map((b, l) => { let m = 0, k = 0; const end = Math.ceil(l ? D1 : D0 + EARLY); while (k < end && m + b[k] <= this.cap[l]) m += b[k++]; return k; });
    this.want = [Math.max(3, Math.min(D0, reach[0] - EARLY)), Math.max(6, Math.min(D1, reach[1] - (reach[1] < D1 ? EARLY : 0)))];
    const back = Math.min(this.to.value.x, this.want[0]) * 0.65 - EARLY;
    for (let h = 0; h < H.length; h += 2) { const i = H[h], d = H[h + 1]; for (let l = 0; l < 2; l++) { if (d >= reach[l] || (l && d < back) || n[l] >= this.cap[l]) continue; n[l]++; this.K[l].put(T[i + 4], from, [i, i + 4, i + 8]); } }
    for (const k of this.K) k.end();
  }
  private material() {
    const m = new THREE.MeshStandardNodeMaterial(); m.side = THREE.DoubleSide; m.shadowSide = THREE.DoubleSide; const A: any = attribute('iA', 'vec4'), B: any = attribute('iB', 'vec4'), Cc: any = attribute('iC', 'vec4'), e: any = attribute('leaf', 'vec4'), p: any = attribute('position', 'vec3'), n0: any = attribute('normal', 'vec3'), c: any = cos(B.y), s: any = sin(B.y);
    const away: any = length(A.xz.sub((this.eye as any).xz)), R: any = this.to, grown: any = sel(e.w.lessThan(0.5), smoothstep(1, 0.84, away.div(R.x)), smoothstep(0.65, 0.84, away.div(R.x)).mul(smoothstep(1, 0.72, away.div(R.y))));
    const turn = (v: any): any => v3(v.x.mul(c).sub(v.z.mul(s)), v.y, v.x.mul(s).add(v.z.mul(c))), q: any = turn(p).mul(A.w).mul(grown), t: any = U.time, sway: any = sin(t.mul(1.7).add(A.x.mul(0.7)).add(p.x.mul(5))).mul(0.6).add(sin(t.mul(0.6).add(A.z.mul(0.05)))).mul(p.y).mul(0.022);
    m.positionNode = q.add(v3(sway, 0, sway.mul(0.5))).mul(sel(abs(e.x.sub(B.x)).lessThan(0.5), f(1), f(0))).add(A.xyz);
    const N: any = varying(turn(n0), 'lN'), E: any = varying(e, 'lE'), I: any = flat(B, 'lI'), F: any = flat(Cc, 'lF'), OUT: any = v3(0).toVar('lOut');
    m.colorNode = Fn(() => { const h: any = I.z, leaf: any = mix(mix(v3(0.038, 0.075, 0.018), v3(0.10, 0.135, 0.024), smoothstep(0, 0.5, h)), v3(0.22, 0.075, 0.018), smoothstep(0.55, 1, h)), col: any = sel(E.z.greaterThan(0.5), F.xyz, leaf).mul(E.y).mul(I.w.mul(0.5).add(0.75)).toVar(); OUT.assign(col); return col.mul(mix(f(1), f(0.78), U.wet as any)); })();
    const V: any = normalize(positionWorld.sub(cameraPosition)), b: any = max(dot(V, U.sunDir as any), 0); m.emissiveNode = OUT.mul(U.sunColor as any).mul(b.mul(b).mul(0.09)); m.roughnessNode = mix(f(0.62), f(0.32), U.wet as any); m.normalNode = Fn(() => { const w: any = normalize(N).toVar(); return transformNormalToView(w); })(); return m;
  }
}

// ------------------------------------------------------------------ one of a kind
class Works {
  readonly root = new THREE.Group(); private cells = new Map<string, Prop>(); readonly loose: number[][] = []; readonly plants: number[] = [];
  constructor(private T: Tiles, private q: CityData) {}
  private cell(x: number, z: number) { const k = Math.floor(x / 120) + ' ' + Math.floor(z / 120); let p = this.cells.get(k); if (!p) this.cells.set(k, (p = new Prop())); return p; }
  private y(x: number, z: number) { return this.q.height(x, z); }
  /** Points every `step` along a line, with the direction there. */
  private along(p: P2[], step: number, put: (x: number, z: number, a: number, k: number) => void) {
    let left = step / 2, k = 0; for (let i = 1; i < p.length; i++) { const dx = p[i][0] - p[i - 1][0], dz = p[i][1] - p[i - 1][1], l = Math.hypot(dx, dz); if (l < 0.01) continue; let t = left; for (; t <= l; t += step) put(p[i - 1][0] + (dx * t) / l, p[i - 1][1] + (dz * t) / l, Math.atan2(dz, dx), k++); left = t - l; }
    if (!k) put(p[0][0], p[0][1], p.length > 1 ? Math.atan2(p[1][1] - p[0][1], p[1][0] - p[0][0]) : 0, 0);
  }
  private one(k: number, r: Row) { for (const [x, z] of r.p) this.loose.push([x, this.y(x, z), z, k, ((r.h ?? 0) * Math.PI) / 180 + Math.PI]); }
  private run(ks: number[], step: number, r: Row, scatter = 0) { if (r.p.length < 2) { this.one(ks[0], r); return; } this.along(r.p, step, (x, z, a, i) => { const R = rnd(i * 77 + Math.round(x)); this.loose.push([x + (R() - 0.5) * scatter, this.y(x, z), z + (R() - 0.5) * scatter, ks[i % ks.length], a + (R() - 0.5) * (scatter ? 0.6 : 0.04)]); }); }
  private plant(x: number, y: number, z: number, kind: number, size: number, hue: number, petal: V, R: () => number) { this.plants.push(x, y, z, size, kind, R() * 6.2832, hue, R(), petal[0], petal[1], petal[2], R()); }
  private grow(ring: P2[], y: (x: number, z: number) => number, plants: string, petal: V, R: () => number) {
    const inside = (x: number, z: number, m: number) => { let c = false, d = 1e9; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const [ax, az] = ring[i], [bx, bz] = ring[j]; if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) c = !c; const t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2 || 1))); d = Math.min(d, Math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az))); } return c && d > m ? d : 0; };
    const xs = ring.map((q) => q[0]), zs = ring.map((q) => q[1]), step = plants === 'flowers' ? 0.5 : plants === 'grass' ? 0.7 : 0.72;
    for (let x = Math.min(...xs) + step / 2; x < Math.max(...xs); x += step) for (let z = Math.min(...zs) + step / 2; z < Math.max(...zs); z += step) {
      const a = x + (R() - 0.5) * step * 0.6, b = z + (R() - 0.5) * step * 0.6, d = inside(a, b, 0.3); if (!d) continue; const mixd = plants === 'mixed', flower = plants === 'flowers' || (mixd && d < 0.95);
      if (flower) { this.plant(a, y(a, b), b, PLANT.flowers, 0.95 + R() * 0.3, R() * 0.3, petal, R); if (R() < 0.6) this.plant(a + 0.3, y(a, b), b + 0.25, PLANT.flowers, 0.9 + R() * 0.3, R() * 0.3, petal, R); }
      else if (plants === 'grass' || (mixd && R() < 0.2)) this.plant(a, y(a, b), b, PLANT.tuft, 0.8 + R() * 0.5, 0.35 + R() * 0.3, petal, R); else this.plant(a, y(a, b), b, PLANT.shrub, 1.05 + R() * 0.65, R() < 0.12 ? 0.8 + R() * 0.2 : R() * 0.5, petal, R);
    }
  }
  /** A flight of steps on the slope of the ground: every tread level, none under the ground; size: width, number; form 'rail': handrails on both sides. */
  private steps(p: Prop, r: Row) {
    const [w, n] = r.size!, L = r.p.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - r.p[i][0], q[1] - r.p[i][1]), 0), go = L / n;
    const at = (s: number) => { let i = 0; for (; i < r.p.length - 2; i++) { const l = Math.hypot(r.p[i + 1][0] - r.p[i][0], r.p[i + 1][1] - r.p[i][1]); if (s <= l) break; s -= l; } const [a, b] = r.p[i], [c, d] = r.p[i + 1], l = Math.hypot(c - a, d - b) || 1, tx = (c - a) / l, tz = (d - b) / l; return { x: a + tx * s, z: b + tz * s, tx, tz }; };
    const T: { x: number; z: number; tx: number; tz: number; y: number; lo: number }[] = [], a = at(0), b = at(L), top = this.y(a.x, a.z), foot = this.y(b.x, b.z);
    for (let k = 0; k < n; k++) { const m = at((k + 0.5) * go); let hi = -1e9, lo = 1e9; for (const u of [-0.5, 0, 0.5]) for (const v of [-0.5, 0, 0.5]) { const y = this.y(m.x + m.tx * u * go - m.tz * v * w, m.z + m.tz * u * go + m.tx * v * w); hi = Math.max(hi, y); lo = Math.min(lo, y); } T.push({ ...m, y: Math.max(top + ((foot - top) * (k + 1)) / n, hi + 0.02), lo }); }
    for (let k = n - 2; k >= 0; k--) T[k].y = Math.max(T[k].y, T[k + 1].y + 0.03);
    p.set(C.concrete, 0.4, 0.388, 0.36); for (const t of T) p.at(t.x, t.lo - 0.3, t.z, go / 2 + 0.012, w / 2, t.y - t.lo + 0.3, t.tx, t.tz);
    if (r.form !== 'rail') return; p.set(C.metal, 0.22); const m = Math.max(1, Math.round(L / 1.8));
    for (const o of [-1, 1]) { const P = Array.from({ length: m + 1 }, (_, i): V => { const k = Math.min(n - 1, Math.round((i / m) * (n - 1))), t = T[k], e = o * (w / 2 - 0.12); return [t.x - t.tz * e, t.y, t.z + t.tx * e]; }); P.forEach((q, i) => { p.rod(q, [q[0], q[1] + 0.92, q[2]], 0.02, 5); if (i) p.rod([P[i - 1][0], P[i - 1][1] + 0.92, P[i - 1][2]], [q[0], q[1] + 0.92, q[2]], 0.022, 5); }); }
  }
  add(r: Row) {
    if (!r.p?.length) return; const [x, z] = r.p[0], p = this.cell(x, z), R = rnd(Math.round(Math.abs(x * 13 + z * 7)) + 1), H = ((r.h ?? 0) * Math.PI) / 180, y0 = this.y(x, z); p.id = 0;
    if (r.form && this.special(p, r, x, y0, z, H)) return;
    switch (r.kind) {
      case 'greens': { const s = r.s ?? []; for (let i = 0; i + 3 < s.length; i += 4) { const a = s[i] / 10, b = s[i + 1] / 10, k = s[i + 3]; const S = s[i + 2] / 10, hue = k === PLANT.tuft ? (r.form === 'dry' ? 0.62 + R() * 0.38 : 0.3 + R() * 0.45) : R() < 0.12 ? 0.75 + R() * 0.25 : R() * 0.5, y = this.y(a, b) + (r.up ?? 0);
        if (k !== PLANT.shrub || S <= 1.5) { this.plant(a, y, b, k, S, k === PLANT.shrub && r.form === 'red' ? 1 : hue, k === PLANT.reed ? [0.6, 0.4, 0.11] : k === PLANT.flowers ? hex(r.flower, [0.5, 0.4, 0.25]) : [0, 0, 0], R); continue; }
        const t = R() * 6.2832; for (let j = 0; j < 5; j++) { const o = j < 4 ? S * 0.24 : 0, q = t + j * 1.5708; this.plant(a + Math.cos(q) * o, y + (j < 4 ? 0 : S * 0.32), b + Math.sin(q) * o, k, S * (j < 4 ? 0.52 + R() * 0.12 : 0.6), hue, [0, 0, 0], R); }   // a big bush is several small ones: its leaves stay leaves
      } return; }
      case 'jersey': return this.run([K.jersey], 3.06, r);
      case 'water_barrier': return this.run([K.waterO, K.waterW], 1.86, r);
      case 'barricade': return this.run([K.barricade], 2.7, r);
      case 'panel': return this.run([K.panel], 3.8, r);
      case 'cones': return this.run([K.cone], 2.6, r, 0.3);
      case 'drums': return this.run([K.drum], 4, r, 0.3);
      case 'works_sign': return this.one(K.sign, r);
      case 'newspaper_box': return this.one(K.news, r);
      case 'cabinet': return this.one(K.cabinet, r);
      case 'bench': return this.one(K.bench, r);
      case 'hydrant': return this.one(K.hydrant, r);
      case 'banner': for (const [a, b] of r.p) { const y = this.y(a, b), t: P2 = [Math.cos(H), Math.sin(H)], at = (o: number, h: number): V => [a + t[0] * o, y + h, b + t[1] * o], q = this.cell(a, b); q.id = 0; q.set(C.metal, 0.1).rod(at(0, 5.6), at(0.85, 5.6), 0.02, 4).rod(at(0, 3.9), at(0.85, 3.9), 0.02, 4); q.set(C.paint, ...hex(r.col, [0.35, 0.02, 0.03])); q.quad(at(0.1, 3.95), at(0.8, 3.95), at(0.8, 5.55), at(0.1, 5.55), [-t[1], 0, t[0]], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } return;
      case 'bike_rack': return this.one(K.rack, r);
      case 'steps': return this.steps(p, r);
      case 'cycle_stands': {   // a stand at every point; size[0]: how many of the places are taken
        const wave = r.form === 'wave', k = wave ? K.wave : K.hoop; this.one(k, r); for (const [a, b] of r.p) for (const o of wave ? [-0.78, -0.22, 0.34, 0.9] : [-0.02, -0.3]) if (R() < (r.size?.[0] ?? 0)) { const s = R() < 0.5 ? 0 : Math.PI, h = H + s, X = a + Math.cos(H) * (s ? -o : o), Z = b + Math.sin(H) * (s ? -o : o); this.loose.push([X, this.y(X, Z), Z, R() < 0.6 ? K.bikeA : K.bikeB, h + (R() - 0.5) * 0.12]); }
        return;
      }
      case 'tables': for (const [a, b] of r.p) this.loose.push([a, this.y(a, b), b, K.cafe, R() * 6.2832]); return;
      case 'map_board': {   // how they look is not known: a plain dark frame with a light board, or a post with arms
        const c = Math.cos(H), s = Math.sin(H); if (r.form === 'post') { p.set(C.paint, 0.03).pole(x, y0, z, 0.05, 0.045, 2.6, 8, true); for (let k = 0; k < 3; k++) { const a = H + k * 1.9; p.at(x + Math.cos(a) * 0.42, y0 + 2.3 - k * 0.24, z + Math.sin(a) * 0.42, 0.38, 0.015, 0.17, Math.cos(a), Math.sin(a)); } return; }
        p.set(C.paint, 0.03); for (const o of [-0.55, 0.55]) p.at(x + c * o, y0 - 0.1, z + s * o, 0.04, 0.04, 2.15, c, s); p.at(x, y0 + 0.75, z, 0.55, 0.035, 1.25, c, s); p.set(C.paint, 0.5, 0.5, 0.46).at(x, y0 + 0.82, z, 0.48, 0.042, 1.1, c, s); return;
      }
      case 'flag': return this.one(r.flag === 'utah' ? K.flagUT : K.flagUS, r);
      case 'awning_tables': return this.run([K.table], 2.6, r, 0.5);
      case 'bollards': this.run([K.bollard], r.chain ? 2.4 : 1.8, r); if (r.chain) { const q: V[] = []; this.along(r.p, 2.4, (a, b) => q.push([a, this.y(a, b) + 0.8, b])); p.set(C.metal, 0.5); for (let i = 1; i < q.length; i++) for (let k = 0; k < 6; k++) { const s = (t: number): V => [q[i - 1][0] + (q[i][0] - q[i - 1][0]) * t, q[i - 1][1] + (q[i][1] - q[i - 1][1]) * t - 0.8 * t * (1 - t), q[i - 1][2] + (q[i][2] - q[i - 1][2]) * t]; p.rod(s(k / 6), s((k + 1) / 6), 0.018, 3); } } return;
      case 'planter': { for (const [a, b] of r.p) { const big = (r.size?.[0] ?? 1) > 1.6, y = this.y(a, b), petal = hex(r.flower ?? r.col, [0.5, 0.06, 0.05]); this.loose.push([a, y, b, big ? K.box : K.pot, H + Math.PI]); if (big) for (const o of [-0.75, -0.4, 0, 0.4, 0.75]) this.plant(a + Math.cos(H) * o, y + 0.52, b + Math.sin(H) * o, o && Math.abs(o) < 0.7 ? PLANT.shrub : PLANT.flowers, 0.95, R() * 0.4, petal, R); else { this.plant(a, y + 0.62, b, PLANT.shrub, 0.95, R() * 0.5, petal, R); this.plant(a, y + 0.66, b, PLANT.flowers, 1.15, 0.2, petal, R); this.plant(a, y + 0.74, b, PLANT.flowers, 1.1, 0.3, petal, R); } } return; }
      case 'low_wall': {   // a garden wall of concrete with a capping, stepping with the ground
        const w = (r.size?.[0] ?? 0.3) / 2, h = r.size?.[1] ?? 1, k = hex(r.col, [0.33, 0.31, 0.27]);
        for (let i = 0; i + 1 < r.p.length; i++) { const [a, b] = [r.p[i], r.p[i + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / 4)), tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l; for (let j = 0; j < n; j++) { const s = ((j + 0.5) * l) / n, X = a[0] + tx * s, Z = a[1] + tz * s, y = this.y(X, Z), e = l / n / 2; p.set(C.concrete, ...k).at(X, y - 0.35, Z, e, w, h + 0.35 - 0.09, tx, tz); p.set(C.concrete, k[0] * 1.2, k[1] * 1.2, k[2] * 1.2).at(X, y + h - 0.09, Z, e, w + 0.04, 0.09, tx, tz); } } return;
      }
      case 'cover': {   // what lies on the ground where the city's mesh has bare paving: a lawn strip, soil under shrubs, river stones; flat, laid on the slope in strips of two metres
        const code = r.col === 'lawn' || r.col === 'dry' ? C.lawn : r.col === 'stones' || r.col === 'gravel' ? C.stones : C.bark, up = r.col === 'stones' || r.col === 'gravel' ? 0.06 : 0.045, c: V = r.col === 'dry' ? [0.185, 0.152, 0.062] : r.col === 'lawn' ? [0.066, 0.098, 0.034] : r.col === 'stones' ? [0.3, 0.28, 0.25] : r.col === 'gravel' ? [0.15, 0.155, 0.165] : [0.12, 0.085, 0.06]; p.set(code, ...c);
        const at = (a: number, b: number): V => [a, this.y(a, b) + up, b], split = (A: P2, B: P2, D: P2, n: number) => { const l = [Math.hypot(A[0] - B[0], A[1] - B[1]), Math.hypot(B[0] - D[0], B[1] - D[1]), Math.hypot(D[0] - A[0], D[1] - A[1])], k = l.indexOf(Math.max(...l)); if (l[k] < 2.5 || n > 12) { const [a, b, e] = [at(...A), at(...B), at(...D)]; p.tri(a, b, e, [0, 1, 0], code, [a[0], a[2], b[0], b[2], e[0], e[2]]); return; } const T3: P2[] = [A, B, D], u = T3[k], v = T3[(k + 1) % 3], w = T3[(k + 2) % 3], m: P2 = [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2]; split(u, m, w, n + 1); split(m, v, w, n + 1); };
        for (const t of THREE.ShapeUtils.triangulateShape(r.p.map((q) => new THREE.Vector2(q[0], q[1])), [])) split(r.p[t[0]], r.p[t[1]], r.p[t[2]], 0); return;
      }
      case 'bed': {
        const ring = r.p.length > 2 ? r.p : [[x - 2, z - 1], [x + 2, z - 1], [x + 2, z + 1], [x - 2, z + 1]] as P2[], n = ring.length, area = ring.reduce((s, q, i) => s + q[0] * ring[(i + 1) % n][1] - ring[(i + 1) % n][0] * q[1], 0), e = r.edge === 'none' ? 0 : r.edge_h ?? 0.4, w = 0.32;
        const inn = ring.map((q, i): P2 => { const a = ring[(i + n - 1) % n], b = ring[(i + 1) % n], u = (s: P2, t: P2): P2 => { const l = Math.hypot(t[0] - s[0], t[1] - s[1]) || 1; return [(-(t[1] - s[1]) / l) * Math.sign(area), ((t[0] - s[0]) / l) * Math.sign(area)]; }, m = u(a, q), o = u(q, b), k = w / Math.max(0.35, 1 + m[0] * o[0] + m[1] * o[1]); return [q[0] + (m[0] + o[0]) * k, q[1] + (m[1] + o[1]) * k]; });
        if (e) for (let i = 0; i < n; i++) {
          const a = ring[i], b = ring[(i + 1) % n], c = inn[(i + 1) % n], d = inn[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < 0.05) continue; const o: V = [((b[1] - a[1]) / l) * Math.sign(area), 0, (-(b[0] - a[0]) / l) * Math.sign(area)], ya = this.y(...a) + e, yb = this.y(...b) + e; p.set(r.edge === 'brick' ? C.brick : C.concrete, ...(r.edge === 'brick' ? ([0.22, 0.09, 0.06] as V) : hex(r.col, [0.46, 0.43, 0.37])));
          p.quad([a[0], ya - e - 0.4, a[1]], [b[0], yb - e - 0.4, b[1]], [b[0], yb, b[1]], [a[0], ya, a[1]], o, p.code, [0, -0.4, l, -0.4, l, e, 0, e]); p.quad([a[0], ya, a[1]], [b[0], yb, b[1]], [c[0], yb, c[1]], [d[0], ya, d[1]], [0, 1, 0], p.code, [0, 0, l, 0, l, w, 0, w]); p.quad([d[0], ya - e, d[1]], [c[0], yb - e, c[1]], [c[0], yb, c[1]], [d[0], ya, d[1]], [-o[0], 0, -o[2]], p.code, [0, 0, l, 0, l, e, 0, e]);
        }
        const top = (a: number, b: number) => this.y(a, b) + Math.max(0.05, e - 0.12); p.set(C.leafy, 0.062, 0.042, 0.03);   // bark mulch
        for (const t of THREE.ShapeUtils.triangulateShape(inn.map((q) => new THREE.Vector2(q[0], q[1])), [])) { const [a, b, c] = t.map((i): V => [inn[i][0], top(...inn[i]), inn[i][1]]); p.tri(a, b, c, [0, 1, 0], C.leafy, [a[0], a[2], b[0], b[2], c[0], c[2]]); }
        if (r.plants === 'none') return;   // its plants are given one by one (greens)
        this.grow(inn, top, r.plants ?? 'mixed', hex(r.flower, R() < 0.5 ? [0.55, 0.05, 0.04] : [0.62, 0.36, 0.03]), R); return;
      }
      case 'fence': {   // site fence: 3 m panels, posts in blocks, chain-link or cloth
        const FH = Math.max(1.6, r.size?.[2] ?? 2), cloth = r.mesh && r.mesh !== 'none' ? hex(r.mesh, [0.02, 0.07, 0.035]) : null; for (let i = 1; i < r.p.length; i++) {
          const a = r.p[i - 1], b = r.p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.round(l / 3)), tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l; for (let k = 0; k < m; k++) {
            const q = this.cell(a[0], a[1]), s = (k * l) / m, e = ((k + 1) * l) / m, A: V = [a[0] + tx * s, 0, a[1] + tz * s], B: V = [a[0] + tx * e, 0, a[1] + tz * e]; A[1] = this.y(A[0], A[2]); B[1] = this.y(B[0], B[2]); const up = (w: V, h: number): V => [w[0], w[1] + h, w[2]];
            q.id = 0; q.set(C.concrete, 0.4).at(A[0], A[1], A[2], 0.12, 0.35, 0.14, tx, tz); q.set(C.metal, 0.42).rod(A, up(A, FH + 0.05), 0.024, 5).rod(up(A, FH), up(B, FH), 0.018).rod(up(A, 0.16), up(B, 0.16), 0.018); if (cloth) q.set(C.paint, ...cloth); else q.set(C.mesh, 0.35); q.quad(up(A, 0.18), up(B, 0.18), up(B, FH - 0.02), up(A, FH - 0.02), [-tz, 0, tx], q.code, [0.1, 0.15, 2.9, 0.15, 2.9, 1.95, 0.1, 1.95]);
          } } return;
      }
      case 'scaffold': return this.scaffold(r);
      case 'crane': return this.crane(p, x, y0, z, r.size?.[0] ?? 45, r.size?.[2] ?? 55, H, hex(r.col, [0.55, 0.33, 0.02]));
      case 'statue': case 'sculpture': return this.statue(p, x, y0, z, r.size?.[2] ?? 7, H);
      case 'fountain': p.set(C.concrete, 0.48, 0.45, 0.4).pole(x, y0 - 0.2, z, 3, 3, 0.75, 24, false).pole(x, y0 + 0.55, z, 3, 2.7, 0.02, 24, false); p.set(C.glass, 0.2).pole(x, y0 + 0.3, z, 2.7, 2.7, 0.05, 24, true); p.set(C.concrete, 0.48, 0.45, 0.4).pole(x, y0, z, 0.35, 0.2, 1.5, 10).pole(x, y0 + 1.5, z, 0.2, 0.95, 0.25, 14, true); return;
      case 'kiosk': p.set(C.paint, 0.03).at(x, y0, z, 0.55, 0.12, 2.3, Math.cos(H), Math.sin(H)); p.set(C.room, 0.5, 0.5, 0.46).at(x + Math.sin(H) * 0.125, y0 + 0.5, z - Math.cos(H) * 0.125, 0.46, 0.006, 1.6, Math.cos(H), Math.sin(H)); return;
      case 'string_lights': { const h = r.size?.[2] ?? 6; for (let i = 1; i < r.p.length; i++) { const a = r.p[i - 1], b = r.p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(6, Math.round(l / 0.6)), ya = this.y(...a) + h, yb = this.y(...b) + h, s = (t: number): V => [a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t - l * 0.12 * t * (1 - t), a[1] + (b[1] - a[1]) * t]; for (let k = 0; k < n; k++) { if (k % 2 === 0) p.set(C.paint, 0.01).rod(s(k / n), s((k + 2) / n), 0.008, 3); const c = s((k + 0.5) / n); p.set(C.lamp, 1, 0.9, 0.76).at(c[0], c[1] - 0.1, c[2], 0.03, 0.03, 0.07); } } return; }
    }
  }
  /** The shapes of single things as they were seen: street clocks, wayfinding boards, railings, site walls, hired bikes... true when built. */
  private special(p: Prop, r: Row, x: number, y: number, z: number, H: number): boolean {
    const c = Math.cos(H), s = Math.sin(H), F = (o: number, u: number, f: number): V => [x + c * o + s * f, y + u, z + s * o - c * f], S = r.size ?? [], col = hex(r.col, [0.3, 0.3, 0.3]), w = S[0] ?? 1, h = S[2] ?? 2;
    const box = (o: number, u: number, f: number, hx: number, hz: number, hh: number) => p.at(...F(o, u, f), hx, hz, hh, c, s), plate = (o0: number, u0: number, o1: number, u1: number, f: number, code: number) => { const g = Math.sign(f) || 1; p.quad(F(o0, u0, f), F(o1, u0, f), F(o1, u1, f), F(o0, u1, f), [s * g, 0, -c * g], code, [o0, u0, o1, u0, o1, u1, o0, u1]); };
    const line = (step: number, put: (q: Prop, A: V, B: V, tx: number, tz: number) => void) => { for (let i = 1; i < r.p.length; i++) { const a = r.p[i - 1], b = r.p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.round(l / step)); for (let k = 0; k < m; k++) { const e = (t: number): V => { const X = a[0] + ((b[0] - a[0]) * t) / m, Z = a[1] + ((b[1] - a[1]) * t) / m; return [X, this.y(X, Z), Z]; }, q = this.cell(a[0], a[1]); q.id = 0; put(q, e(k), e(k + 1), (b[0] - a[0]) / l, (b[1] - a[1]) / l); } } }, up = (v: V, d: number): V => [v[0], v[1] + d, v[2]];
    switch (r.form) {
      case 'clock': {   // cast iron, four round faces
        p.set(C.paint, ...col).pole(x, y, z, 0.3, 0.26, 0.35, 10, true).pole(x, y + 0.35, z, 0.2, 0.15, 0.5, 10, true).pole(x, y + 0.85, z, 0.085, 0.06, h - 2.1, 10).pole(x, y + h - 1.25, z, 0.07, 0.2, 0.2, 10, true); const m = y + h - 0.62; p.at(x, m - 0.43, z, 0.3, 0.3, 0.86, c, s).pole(x, m + 0.43, z, 0.42, 0.1, 0.18, 8, true).pole(x, m + 0.6, z, 0.05, 0.02, 0.2, 6, true);
        for (let k = 0; k < 4; k++) { const a = H + (k * Math.PI) / 2, fx = Math.sin(a), fz = -Math.cos(a), rx = -fz, rz = fx, at = (o: number, u: number, f: number): V => [x + rx * o + fx * f, m + u, z + rz * o + fz * f]; for (const [R, f, q] of [[0.36, 0.305, 0], [0.31, 0.312, 1]]) { if (q) p.set(C.room, 0.72, 0.71, 0.66); else p.set(C.paint, 0.02); for (let i = 0; i < 20; i++) { const b = (i / 20) * 6.2832, e = ((i + 1) / 20) * 6.2832; p.tri(at(0, 0, f), at(Math.cos(b) * R, Math.sin(b) * R, f), at(Math.cos(e) * R, Math.sin(e) * R, f), [fx, 0, fz], p.code, [0, 0, 1, 0, 0, 1]); } }
          p.set(C.paint, 0.015); const hand = (t: number, l: number, W: number) => { const u = [Math.sin(t), Math.cos(t)], v = [u[1], -u[0]]; p.quad(at(-v[0] * W, -v[1] * W, 0.317), at(v[0] * W, v[1] * W, 0.317), at(u[0] * l + v[0] * W, u[1] * l + v[1] * W, 0.317), at(u[0] * l - v[0] * W, u[1] * l - v[1] * W, 0.317), [fx, 0, fz], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); }; hand(5.2, 0.17, 0.016); hand(1.05, 0.26, 0.011); for (let i = 0; i < 12; i++) { const t = (i / 12) * 6.2832, a0 = Math.sin(t), a1 = Math.cos(t); p.quad(at(a0 * 0.26 - a1 * 0.01, a1 * 0.26 + a0 * 0.01, 0.316), at(a0 * 0.26 + a1 * 0.01, a1 * 0.26 - a0 * 0.01, 0.316), at(a0 * 0.295 + a1 * 0.01, a1 * 0.295 - a0 * 0.01, 0.316), at(a0 * 0.295 - a1 * 0.01, a1 * 0.295 + a0 * 0.01, 0.316), [fx, 0, fz], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } }
        return true;
      }
      case 'pad': {   // a low transformer box of green sheet: a lid with a slight fall and a seam, on a concrete pad
        const [a, b, e] = [w / 2, (S[1] ?? 0.8) / 2, h]; p.set(C.concrete, 0.34, 0.33, 0.31); box(0, -0.1, 0, a + 0.09, b + 0.09, 0.16); p.set(C.paint, ...col); box(0, 0.06, 0, a, b, e - 0.2); p.set(C.paint, col[0] * 1.12, col[1] * 1.12, col[2] * 1.12); box(-a * 0.42, e - 0.15, 0, a * 0.6 - 0.006, b + 0.035, 0.15); box(a * 0.6, e - 0.15, 0, a * 0.42 - 0.006, b + 0.035, 0.15);
        p.set(C.paint, col[0] * 0.5, col[1] * 0.5, col[2] * 0.5); box(a * 0.18, 0.1, 0, 0.006, b + 0.004, e - 0.28); p.set(C.metal, 0.35); box(a * 0.62, e - 0.09, b + 0.036, 0.018, 0.006, 0.036); return true;
      }
      case 'plate_post': p.set(C.metal, 0.03); box(0, 0, 0, 0.028, 0.022, h); for (let k = 0; k < Math.floor(h / 0.16); k++) { p.set(C.paint, 0.004); box(0, 0.12 + k * 0.16, 0.0225, 0.007, 0.0012, 0.014); } p.set(C.metal, 0.42, 0.43, 0.44); box(0, h - 0.62, -0.03, w / 2, 0.004, 0.62); return true;   // a sign seen from behind: bare aluminium on a punched post
      case 'toilet': p.set(C.paint, ...col); box(0, 0.08, 0, 0.55, 0.55, 2.02); p.set(C.paint, 0.55); box(0, 2.1, 0, 0.58, 0.58, 0.05); box(0, 2.15, 0, 0.45, 0.45, 0.1); box(0, 0.16, 0.56, 0.4, 0.01, 1.85); p.set(C.paint, 0.05); box(0, 0, 0, 0.58, 0.58, 0.08); box(0.3, 1.05, 0.58, 0.05, 0.012, 0.06); for (const k of [0, 1, 2, 3]) box(0, 1.72 + k * 0.05, 0.573, 0.28, 0.004, 0.02); p.pole(...F(-0.4, 2.1, -0.4), 0.045, 0.045, 0.45, 6, true); return true;
      case 'booth': p.set(C.paint, ...col); box(0, 0, 0, w / 2, w / 2, 1.0); box(0, 2.1, 0, w / 2 + 0.12, w / 2 + 0.12, 0.14); for (const a of [-1, 1]) for (const b of [-1, 1]) box(a * (w / 2 - 0.05), 1, b * (w / 2 - 0.05), 0.05, 0.05, 1.1); p.set(C.glass, 0.2); box(0, 1, 0, w / 2 - 0.05, w / 2 - 0.05, 1.1); return true;
      case 'panel': {   // a board on posts, its two halves in two colours
        const two = /orange/i.test(r.note ?? ''), A: V = two ? [0.5, 0.16, 0.03] : col, B: V = two ? [0.03, 0.12, 0.33] : col; p.set(C.metal, 0.22); for (const o of [-1, 1]) box(o * (w / 2 - 0.06), 0, 0, 0.045, 0.045, h); for (const f of [0.05, -0.05]) { p.set(C.paint, ...A); plate(-w / 2 + 0.1, h * 0.62, w / 2 - 0.1, h - 0.06, f, C.paint); p.set(C.paint, ...B); plate(-w / 2 + 0.1, h * 0.26, w / 2 - 0.1, h * 0.62, f, C.paint); p.set(C.paint, 0.6); for (let k = 0; k < 5; k++) { const u = h * 0.56 - k * h * 0.055; plate(-w / 2 + 0.2, u, w / 2 - 0.25 - (k % 3) * 0.1, u + h * 0.02, f * 1.12, C.paint); } plate(-w / 2 + 0.2, h * 0.76, w / 2 - 0.4, h * 0.81, f * 1.12, C.paint); } return true;
      }
      case 'pylon': p.set(C.metal, 0.2); for (const o of [-1, 1]) box(o * w * 0.42, 0, 0, 0.07, 0.07, h); p.set(C.paint, ...col); box(0, h * 0.32, 0, w / 2, 0.14, h * 0.68); p.set(C.paint, 0.72); for (const f of [-0.146, 0.146]) { const pl = (a0: number, u0: number, a1: number, u1: number) => f > 0 ? plate(-a1, u0, -a0, u1, f, C.paint) : plate(a0, u0, a1, u1, f, C.paint), g = h * 0.84, a = w * 0.13; pl(-a * 1.5, g - w * 0.3, -a * 0.7, g + w * 0.3); pl(-a * 0.7, g + w * 0.18, a * 1.3, g + w * 0.3); pl(-a * 0.7, g - w * 0.06, a * 1.3, g + w * 0.05); pl(a * 0.6, g + w * 0.05, a * 1.3, g + w * 0.18); for (let k = 0; k < 3; k++) pl(-w * 0.34, h * 0.6 - k * 0.32, w * (0.34 - 0.08 * (k % 2)), h * 0.6 - k * 0.32 + 0.14); } return true;
      case 'windwheel': {   // a mast with a ring of twelve sails
        p.set(C.paint, ...col).pole(x, y, z, 0.13, 0.07, h - w * 0.45, 8); const m = h - w / 2, R = w / 2; for (let k = 0; k < 12; k++) { const a = (k / 12) * 6.2832, b = a + 0.36, e = (t: number, q: number, f = 0): V => F(Math.cos(t) * q, m + Math.sin(t) * q, 0.18 + f), A = e(a, R * 0.3), B = e(a, R), D = e(b, R * 0.92, 0.22), N: V = [s, 0, -c]; p.rod(e(a, 0.05), B, 0.018, 3); p.tri(A, B, D, N, C.paint, [0, 0, 1, 0, 0, 1]); p.tri(A, D, B, [-s, 0, c], C.paint, [0, 0, 0, 1, 1, 0]); p.rod(B, e(((k + 1) / 12) * 6.2832, R), 0.02, 3); } p.rod(F(0, m, 0), F(0, m, 0.3), 0.12, 8); return true;
      }
      case 'cutout': for (let k = 0; k < 9; k++) { const a = k / 9, o = (t: number) => Math.sin(t * 7) * 0.14 * w, g = (t: number) => w * (t < 0.72 ? 0.2 + 0.16 * Math.sin(t * 4.3) : t < 0.78 ? 0.1 : 0.19 * Math.sqrt(Math.max(0.05, 1 - ((t - 0.88) / 0.12) ** 2))), b = (k + 1) / 9; p.set(C.paint, ...col); for (const f of [-0.02, 0.02]) p.quad(F(o(a) - g(a), a * h, f), F(o(a) + g(a), a * h, f), F(o(b) + g(b), b * h, f), F(o(b) - g(b), b * h, f), [s * Math.sign(f), 0, -c * Math.sign(f)], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } return true;
      case 'pickets': line(1.8, (q, A, B, tx, tz) => { const g = h; q.set(C.paint, ...col).rod(up(A, g * 0.3), up(B, g * 0.3), 0.025, 4).rod(up(A, g * 0.75), up(B, g * 0.75), 0.025, 4); for (let k = 0; k < 12; k++) { const t = (k + 0.5) / 12; q.at(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t + 0.05, A[2] + (B[2] - A[2]) * t, 0.035, 0.01, g - 0.05, tx, tz); } }); return true;
      case 'octagon': { p.set(C.concrete, 0.4).pole(x, y, z, w / 2, w / 2, 0.12, 8, true); p.set(C.paint, ...col).pole(x, y + 0.12, z, w * 0.4, w * 0.4, h - 1.1, 8).pole(x, y + h - 1, z, w * 0.52, w * 0.5, 0.22, 8, true).pole(x, y + h - 0.78, z, w * 0.5, 0.06, 0.7, 8, true).pole(x, y + h - 0.1, z, 0.07, 0.02, 0.25, 6, true); const Q: V[] = [[0.5, 0.42, 0.12], [0.5, 0.1, 0.08], [0.1, 0.25, 0.45], [0.55, 0.53, 0.48]]; for (let k = 0; k < 8; k++) { const a = ((k + 0.5) / 8) * 6.2832, n: V = [Math.cos(a), 0, Math.sin(a)], R = w * 0.4 * Math.cos(Math.PI / 8) + 0.02, g = w * 0.115, e = (o: number, u: number): V => [x + n[0] * R - n[2] * o, y + u, z + n[2] * R + n[0] * o]; p.set(C.paint, ...Q[k % 4]); p.quad(e(-g, 0.75), e(g, 0.75), e(g, h - 1.2), e(-g, h - 1.2), n, C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); } return true; }
      case 'pergola': p.set(C.paint, ...col); { const d = S[1] ?? 3; for (const o of [-1, 1]) for (const f of [-1, 1]) box(o * w / 2, 0, f * d / 2, 0.05, 0.05, h); for (const f of [-1, 1]) box(0, h, f * d / 2, w / 2 + 0.2, 0.05, 0.14); for (let k = 0; k <= Math.round(w / 0.35); k++) box(-w / 2 + k * 0.35, h + 0.14, 0, 0.025, d / 2 + 0.2, 0.09); } return true;
      case 'railing': line(1.5, (q, A, B, tx, tz) => { const g = Math.min(1.3, h); q.set(C.paint, ...col).at(A[0], A[1], A[2], 0.025, 0.025, g, tx, tz).rod(up(A, g), up(B, g), 0.025, 4).rod(up(A, 0.12), up(B, 0.12), 0.016, 3); if (!/thin rails|yellow/i.test(r.note ?? '')) for (let k = 1; k < 11; k++) { const t = k / 11, v = (T: number, u: number): V => [A[0] + (B[0] - A[0]) * T, A[1] + (B[1] - A[1]) * T + u, A[2] + (B[2] - A[2]) * T], j = /branch/i.test(r.note ?? '') ? ((k % 3) - 1) * 0.12 : 0; q.rod(v(t, 0.12), v(Math.min(1, Math.max(0, t + j)), g), 0.009, 3); } else q.rod(up(A, g * 0.55), up(B, g * 0.55), 0.016, 3); }); return true;
      case 'wall': line(2.4, (q, A, B, tx, tz) => { const l = Math.hypot(B[0] - A[0], B[2] - A[2]), v = 0.94 + 0.1 * Math.abs(Math.sin(A[0] * 7 + A[2] * 3)), k = hex(r.mesh, [0.45, 0.42, 0.36]); q.set(C.sheet, k[0] * v, k[1] * v, k[2] * v).at((A[0] + B[0]) / 2, Math.min(A[1], B[1]) - 0.2, (A[2] + B[2]) / 2, l / 2 - 0.004, 0.02, h + 0.2, tx, tz); q.set(C.wood, 0.25, 0.18, 0.11).at(A[0], A[1], A[2], 0.045, 0.06, h - 0.05, tx, tz); }); return true;
      case 'bikes': case 'scooters': {   // a hired bicycle or scooter every half metre, standing across the row
        const n = Math.max(2, Math.round(w / (r.form === 'bikes' ? 1.0 : 0.62))), white: V = [0.6, 0.6, 0.58]; if (r.form === 'bikes') { p.set(C.metal, 0.3); box(0, 0, 0.75, w / 2, 0.16, 0.05); }
        for (let i = 0; i < n; i++) { const o = -w / 2 + ((i + 0.5) * w) / n, v = (f: number, u: number, e = 0): V => F(o + e, u, f), ring = (f: number, R: number) => { p.set(C.paint, 0.015); for (let k = 0; k < 12; k++) { const a = (k / 12) * 6.2832, b = ((k + 1) / 12) * 6.2832; p.rod(v(f + Math.cos(a) * R, R + 0.02 + Math.sin(a) * R), v(f + Math.cos(b) * R, R + 0.02 + Math.sin(b) * R), 0.02, 3); } p.set(C.metal, 0.4); for (let k = 0; k < 4; k++) { const a = (k / 4) * 3.1416; p.rod(v(f - Math.cos(a) * R, R + 0.02 - Math.sin(a) * R), v(f + Math.cos(a) * R, R + 0.02 + Math.sin(a) * R), 0.004, 3); } };
          if (r.form === 'bikes') { p.set(C.metal, 0.3).rod(v(0.75, 0.05), v(0.75, 0.75), 0.05, 5); ring(0.5, 0.31); ring(-0.5, 0.31); p.set(C.paint, ...(i & 1 ? white : col)).rod(v(0.42, 0.75), v(-0.1, 0.35), 0.035, 5).rod(v(-0.1, 0.35), v(-0.22, 0.8), 0.028, 5).rod(v(-0.5, 0.33), v(-0.1, 0.33), 0.02, 4).rod(v(0.5, 0.33), v(0.4, 0.95), 0.025, 5); p.set(C.paint, ...col); box(o, 0.62, -0.5, 0.05, 0.27, 0.04); p.set(C.paint, 0.02).rod(v(0.38, 1.0, -0.28), v(0.38, 1.0, 0.28), 0.016, 4); box(o, 0.84, -0.24, 0.08, 0.13, 0.05); }
          else { ring(0.42, 0.11); ring(-0.42, 0.11); p.set(C.paint, ...(i & 1 ? col : white)); box(o, 0.12, -0.02, 0.075, 0.38, 0.05); p.rod(v(0.42, 0.14), v(0.33, 1.1), 0.028, 5); p.set(C.paint, 0.02).rod(v(0.33, 1.1, -0.24), v(0.33, 1.1, 0.24), 0.016, 4); } }
        return true;
      }
      case 'seat': p.set(C.concrete, ...col); box(0, 0, 0, w / 2, (S[1] ?? 0.6) / 2, S[2] ?? 0.48); return true;
      case 'bins': for (const k of [-1, 0, 1]) { p.set(C.paint, ...col); box(k * 0.75, 0, 0, 0.33, 0.33, 1.05); box(k * 0.75, 1.05, 0, 0.35, 0.35, 0.08); p.set(C.paint, 0.01); box(k * 0.75, 0.82, 0.335, 0.2, 0.004, 0.13); } return true;
      case 'mailbox': p.set(C.paint, 0.02, 0.055, 0.2); for (const a of [-1, 1]) for (const b of [-1, 1]) box(a * 0.24, 0, b * 0.24, 0.03, 0.03, 0.2); box(0, 0.18, 0, 0.29, 0.28, 0.87); p.rod(F(-0.29, 1.03, 0), F(0.29, 1.03, 0), 0.27, 12); return true;
      case 'letter_u': p.set(C.concrete, 0.42); box(0, -0.1, 0, w / 2 + 0.4, 1, 0.35); { const g = w * 0.27, b = 0.25, d = 0.45; p.set(C.paint, ...col); for (const o of [-1, 1]) { box(o * (w / 2 - g / 2), b + w * 0.2, 0, g / 2, d, h - w * 0.2 - 0.35); box(o * (w / 2 - g / 2), b + h - 0.35, 0, g / 2 + 0.22, d, 0.35); } box(0, b, 0, w / 2 - w * 0.12, d, w * 0.3); for (const o of [-1, 1]) box(o * (w / 2 - w * 0.13), b + w * 0.09, 0, w * 0.1, d * 0.999, w * 0.2); } return true;
      case 'dome': p.set(C.paint, ...col); for (let k = 0; k < 6; k++) { const a = (k / 6) * 1.5708, b = ((k + 1) / 6) * 1.5708; p.pole(x, y + Math.sin(a) * h, z, Math.cos(a) * w * 0.62, Math.max(0.02, Math.cos(b) * w * 0.62), (Math.sin(b) - Math.sin(a)) * h, 18, k === 5); } return true;
      case 'spray': { p.set(C.paint, 0.015).pole(x, y, z, 0.12, 0.07, h * 0.72, 8); const R = rnd(5); for (let k = 0; k < 46; k++) { const a = R() * 6.2832, q = Math.sqrt(R()), e: V = [x + Math.cos(a) * q * w * 0.6, y + h * (0.74 + 0.26 * (1 - q * q) * (0.6 + 0.4 * R())), z + Math.sin(a) * q * w * 0.6]; p.set(C.metal, 0.05).rod([x, y + h * 0.7, z], e, 0.012, 3); p.set(C.paint, ...col).pole(e[0], e[1] - 0.09, e[2], 0.03, 0.12, 0.09, 7).pole(e[0], e[1], e[2], 0.12, 0.03, 0.09, 7, true); } return true; }
      case 'bird': p.set(C.paint, 0.02).pole(x, y, z, 0.1, 0.06, h - 1, 8); { const b = h - 0.75, W = (q: V[], n: V) => { p.quad(q[0], q[1], q[2], q[3], n, C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); p.quad(q[0], q[1], q[2], q[3], [-n[0], -n[1], -n[2]], C.paint, [0, 0, 1, 0, 1, 1, 0, 1]); }; p.set(C.paint, ...col); p.rod(F(-0.35, b, 0), F(0.3, b + 0.3, 0), 0.16, 8); p.pole(...F(0.36, b + 0.26, 0), 0.05, 0.14, 0.12, 8).pole(...F(0.36, b + 0.38, 0), 0.14, 0.04, 0.12, 8, true); p.set(C.paint, 0.55, 0.3, 0.02).rod(F(0.46, b + 0.38, 0), F(0.68, b + 0.35, 0), 0.03, 4); p.set(C.paint, 0.02, 0.04, 0.2); for (const f of [-1, 1]) W([F(-0.2, b + 0.1, f * 0.12), F(0.2, b + 0.25, f * 0.12), F(0.02, b + 0.75, f * 0.75), F(-0.4, b + 0.6, f * 0.8)], [0, 0.6, 0.8]); p.set(C.paint, 0.5, 0.06, 0.03); W([F(-0.3, b - 0.05, -0.05), F(-0.3, b + 0.1, 0.05), F(-0.95, b - 0.1, 0.22), F(-0.95, b - 0.25, -0.22)], [0, 1, 0]); } return true;
      case 'water_wall': p.set(C.concrete, 0.3); box(0, -0.1, 0.8, w / 2 + 0.3, 1.2, 0.5); p.set(C.glass, 0.2); box(0, 0.35, 0.8, w / 2, 0.95, 0.06); p.set(C.sheet, ...col); box(0, 0, 0, w / 2, 0.14, h); p.set(C.paint, 0.4); { const f = 0.15, g = 0.28; plate(-0.75, 1.0, -0.75 + g, h - 0.35, f, C.paint); plate(0.75 - g, 1.0, 0.75, h - 0.35, f, C.paint); plate(-0.75, 0.75, 0.75, 1.05, f, C.paint); } return true;
      case 'figure': if (/blades/i.test(r.note ?? '')) {   // two upright curved steel blades, leaning to each other
        p.set(C.concrete, 0.34); box(0, -0.1, 0, w * 0.55, 0.45, 0.25); p.set(C.metal, ...col); const m = 9, T = 0.035; for (const e of [-1, 1]) for (let k = 0; k < m; k++) {
          const g = (t: number): [number, number, number, number] => { const o = e * w * (0.12 + 0.3 * Math.sin(t * 2.7 + 0.25)), W = 0.05 + 0.2 * Math.sin(Math.min(1, t * 1.15 + 0.2) * 3.0); return [o - W, o + W, 0.15 + t * (h - 0.15) * (e > 0 ? 1 : 0.84), e * 0.14 + 0.16 * Math.sin(t * 3)]; }, A = g(k / m), B = g((k + 1) / m);
          for (const f of [-T, T]) p.quad(F(A[0], A[2], A[3] + f), F(A[1], A[2], A[3] + f), F(B[1], B[2], B[3] + f), F(B[0], B[2], B[3] + f), [s * Math.sign(f), 0, -c * Math.sign(f)], C.metal, [0, 0, 1, 0, 1, 1, 0, 1]);
          for (const i of [0, 1]) p.quad(F(A[i], A[2], A[3] - T), F(A[i], A[2], A[3] + T), F(B[i], B[2], B[3] + T), F(B[i], B[2], B[3] - T), [c * (i * 2 - 1), 0, s * (i * 2 - 1)], C.metal, [0, 0, 1, 0, 1, 1, 0, 1]);
        } return true; }
        p.set(C.concrete, 0.34); box(0, -0.1, 0, 0.5, 0.5, 0.4); this.statue(p, x, y + 0.28 - 0.0, z, -(h - 0.3), H); return true;
    }
    return false;
  }
  /** Tubes, planks, braces and guard rails in front of a wall: lifts of 2 m, bays of 2.4 m, 1.2 m deep, with green ladders inside. */
  private scaffold(r: Row) {
    const h = r.size?.[2] ?? 14, lift = 2, n = Math.max(1, Math.round(h / lift)), net = r.mesh && r.mesh !== 'none' ? hex(r.mesh, [0.05, 0.16, 0.09]) : null, steel: V = hex(r.col, [0.36, 0.35, 0.33]), slim = h > 20 && by(true, false); let bay = 0;
    for (let i = 1; i < r.p.length; i++) {
      const a = r.p[i - 1], b = r.p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < 0.5) continue; const m = Math.max(1, Math.round(l / 2.4)), tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l, nx = -tz, nz = tx, base = Math.min(this.y(...a), this.y(...b));
      const at = (k: number, d: number, y: number): V => [a[0] + (tx * l * k) / m + nx * d, base + y, a[1] + (tz * l * k) / m + nz * d];
      for (let k = 0; k <= m; k++, bay++) {
        const q = this.cell(a[0], a[1]); q.id = 0; q.set(C.metal, ...steel); for (const d of slim ? [0] : [0, 1.2]) q.rod(at(k, d, -0.2), at(k, d, n * lift + 1.1), 0.026, h > 20 ? 3 : 5);
        for (let j = 1; j <= n; j++) { q.set(C.metal, ...steel).rod(at(k, 0, j * lift), at(k, 1.2, j * lift), 0.024, 4); if (k === m) continue;
          for (const d of slim ? [0] : [0, 1.2]) q.rod(at(k, d, j * lift - 0.05), at(k + 1, d, j * lift - 0.05), 0.024, 3); if (!slim) q.rod(at(k, 0, j * lift + 0.5), at(k + 1, 0, j * lift + 0.5), 0.02, 3); q.rod(at(k, 0, j * lift + 1), at(k + 1, 0, j * lift + 1), 0.02, 3);
          const c = at(k + 0.5, 0.6, j * lift), R = rnd(bay * 31 + j); const g = 0.8 + R() * 0.4; q.set(C.wood, 0.32 * g, 0.23 * g, 0.13 * g).at(c[0], c[1], c[2], l / m / 2, 0.55, 0.05, tx, tz); const e = at(k + 0.5, 0.03, j * lift); q.at(e[0], e[1] + 0.05, e[2], l / m / 2, 0.015, 0.16, tx, tz);
          if (bay % 2 === 0) q.set(C.metal, ...steel).rod(at(k + (j & 1), 0, (j - 1) * lift), at(k + 1 - (j & 1), 0, j * lift), 0.022, 4);
          if (bay % 6 === 2) { q.set(C.paint, 0.02, 0.3, 0.1); const u = j & 1 ? 0.25 : 0.75, v = 1 - u; for (const d of [0.45, 0.8]) q.rod(at(k + u, d, (j - 1) * lift + 0.05), at(k + v, d, j * lift + 0.05), 0.022, 4); for (let s = 1; s < 8; s++) { const t = s / 8, w = u + (v - u) * t; q.rod(at(k + w, 0.45, (j - 1 + t) * lift + 0.05), at(k + w, 0.8, (j - 1 + t) * lift + 0.05), 0.018, 3); } }
          if (net) { q.set(C.mesh, ...net); q.quad(at(k, -0.05, (j - 1) * lift), at(k + 1, -0.05, (j - 1) * lift), at(k + 1, -0.05, j * lift), at(k, -0.05, j * lift), [-nx, 0, -nz], C.mesh, [0.1, 0.2, 2.8, 0.2, 2.8, 2.6, 0.1, 2.6]); }
        }
      }
    }
  }
  private crane(p: Prop, x: number, y: number, z: number, jib: number, h: number, H: number, Y: V) {
    const s = 0.9, dx = Math.sin(H), dz = -Math.cos(H); p.set(C.concrete, 0.4).at(x, y - 0.5, z, 3, 3, 1.2); p.set(C.paint, ...Y);
    for (const [i, k] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) p.rod([x + i * s, y, z + k * s], [x + i * s, y + h, z + k * s], 0.09, 4); const n = Math.round(h / 2.2); for (let j = 0; j < n; j++) for (let f0 = 0; f0 < 4; f0++) { const q = [[-1, -1], [1, -1], [1, 1], [-1, 1]], a = q[f0], b = q[(f0 + 1) % 4], ya = y + (j * h) / n, yb = y + ((j + 1) * h) / n; p.rod([x + a[0] * s, j & 1 ? ya : yb, z + a[1] * s], [x + b[0] * s, j & 1 ? yb : ya, z + b[1] * s], 0.045, 3).rod([x + a[0] * s, ya, z + a[1] * s], [x + b[0] * s, ya, z + b[1] * s], 0.04, 3); }
    const e = (t: number, u: number, o: number): V => [x + dx * t - dz * o, y + h + 1 + u, z + dz * t + dx * o]; for (const o of [-0.6, 0.6]) p.rod(e(-jib * 0.28, 0, o), e(jib, 0, o), 0.08, 4); p.rod(e(0, 1.4, 0), e(jib, 1.1, 0), 0.08, 4); const m = Math.round(jib / 2.4); for (let j = 0; j < m; j++) { const a = (j * jib) / m, b = ((j + 1) * jib) / m; for (const o of [-0.6, 0.6]) p.rod(e(a, 0, o), e((a + b) / 2, 1.3, 0), 0.04, 3).rod(e((a + b) / 2, 1.3, 0), e(b, 0, o), 0.04, 3); p.rod(e(a, 0, -0.6), e(a, 0, 0.6), 0.04, 3); }
    p.rod(e(0, 0, 0), e(0, 8, 0), 0.16, 5).rod(e(0, 8, 0), e(jib * 0.72, 1.3, 0), 0.035, 3).rod(e(0, 8, 0), e(-jib * 0.26, 0, 0), 0.035, 3); p.set(C.glass, 0.2).at(...e(1.6, -2.1, 1.3), 0.8, 0.6, 2, dx, dz); for (const o of [0, 1.3]) p.set(C.concrete, 0.42).at(...e(-jib * 0.25 + o, -2.2, 0), 0.5, 1.1, 2.4, dx, dz); p.set(C.metal, 0.1).rod(e(jib * 0.55, 0, 0), e(jib * 0.55, -h * 0.45, 0), 0.03, 3); p.set(C.paint, 0.5, 0.02, 0.02).at(...e(jib * 0.55, -h * 0.45 - 0.9, 0), 0.25, 0.25, 0.9); p.set(C.neon, 1, 0.02, 0.01).at(...e(jib, 1.3, 0), 0.12, 0.12, 0.2).at(...e(0, 8, 0), 0.12, 0.12, 0.2);
  }
  /** A bronze figure on a stepped granite pedestal. */
  private statue(p: Prop, x: number, y: number, z: number, h: number, H: number) {
    const alone = h < 0, b = alone ? 0 : h * 0.62, k = (alone ? -h : h - b) / 1.9, t: P2 = [Math.cos(H), Math.sin(H)], q = (a: number, u: number, d: number): V => [x + (t[0] * a + t[1] * -d) * k, y + b + u * k, z + (t[1] * a + t[0] * d) * k], g: V = [0.36, 0.34, 0.32];
    p.set(C.concrete, ...g); if (!alone) for (const [w, a, c] of [[0.34, 0, 0.07], [0.27, 0.07, 0.07], [0.2, 0.14, 0.12], [0.165, 0.26, 0.62], [0.2, 0.88, 0.05], [0.17, 0.93, 0.07]]) p.at(x, y + a * b - (a ? 0 : 0.3), z, w * h, w * h, c * b + (a ? 0 : 0.3), t[0], t[1]);
    p.set(C.metal, 0.07, 0.085, 0.065);
    // a body drawn as ovals from foot to crown (height, half width, half depth, forward), its normals smooth
    const lathe = (rows: number[][], cx = 0, n = 18) => { for (let i = 1; i < rows.length; i++) for (let k = 0; k < n; k++) { const v = (row: number[], a: number, e: number[]): [V, V] => { const A = (a / n) * 6.2832, sl = (row[1] - e[1]) / Math.max(1e-3, e[0] - row[0]) * (e === row ? 0 : 1), nn = [Math.cos(A) / row[1], sl * 0.6 / Math.max(row[1], 0.05), Math.sin(A) / row[2]], L = Math.hypot(nn[0], nn[1], nn[2]), P = q(cx + Math.cos(A) * row[1], row[0], (row[3] ?? 0) + Math.sin(A) * row[2]); return [P, [(t[0] * nn[0] - t[1] * nn[2]) / L, nn[1] / L, (t[1] * nn[0] + t[0] * nn[2]) / L]]; }, lo = rows[i - 1], hi = rows[i], up = rows[i + 1] ?? hi, V4 = [v(lo, k, hi), v(lo, k + 1, hi), v(hi, k + 1, up), v(hi, k, up)], o = V4.map(([P, nn]) => p.vert(P, nn, k / n, i, 1, C.metal)), m = V4[0][1], [a, b, c] = [V4[0][0], V4[1][0], V4[2][0]], d = ((b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])) * m[0] + ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) * m[2]; if (d >= 0) p.i.push(o[0], o[1], o[2], o[0], o[2], o[3]); else p.i.push(o[0], o[2], o[1], o[0], o[3], o[2]); } };
    for (const s of [-1, 1]) lathe([[0, 0.055, 0.14, -0.05], [0.06, 0.06, 0.13, -0.03], [0.1, 0.06, 0.07, 0], [0.4, 0.08, 0.09, 0], [0.75, 0.1, 0.11, 0]], s * 0.105, 12);
    lathe([[0.55, 0.25, 0.2], [0.75, 0.235, 0.19], [0.98, 0.19, 0.15], [1.08, 0.19, 0.15], [1.25, 0.225, 0.17], [1.4, 0.235, 0.155], [1.48, 0.19, 0.12], [1.52, 0.085, 0.085], [1.57, 0.062, 0.068], [1.6, 0.07, 0.085, -0.01], [1.66, 0.083, 0.105, -0.01], [1.74, 0.088, 0.112, -0.005], [1.8, 0.083, 0.105, 0], [1.855, 0.055, 0.075, 0.005], [1.875, 0.01, 0.01, 0.005]]);
    p.rod(q(-0.225, 1.41, 0), q(-0.29, 1.14, 0.03), 0.062 * k, 10).rod(q(-0.29, 1.14, 0.03), q(-0.27, 0.88, -0.1), 0.05 * k, 10).rod(q(-0.27, 0.89, -0.1), q(-0.265, 0.8, -0.13), 0.045 * k, 8).rod(q(0.225, 1.41, 0), q(0.3, 1.15, -0.02), 0.062 * k, 10).rod(q(0.3, 1.15, -0.02), q(0.36, 1.2, -0.3), 0.05 * k, 10).rod(q(0.36, 1.2, -0.3), q(0.37, 1.22, -0.41), 0.042 * k, 8);
  }
  finish(mat: THREE.Material) { for (const [k, p] of this.cells) { if (!p.i.length) continue; const g = p.still(); g.boundingSphere = sphere(p.p); const m = new THREE.Mesh(g, mat); m.name = 'works ' + k; m.castShadow = m.receiveShadow = true; this.root.add(m); } this.cells.clear(); }
  update(s: Sight) { const far = by(190, 900); for (const m of this.root.children as THREE.Mesh[]) { const b = m.geometry.boundingSphere!; m.visible = Math.hypot(b.center.x - s.x, b.center.z - s.z) < far + b.radius; } }
}

export class Dressing {
  readonly root = new THREE.Group(); private loose: Loose; private plants: Plants; private works: Works;
  constructor(T: Tiles, rows: Row[], q: CityData) {
    this.root.name = 'dressing'; const w = (this.works = new Works(T, q)); for (const r of rows) try { w.add(r); } catch (e) { console.warn('dressing', r.kind, e); }
    w.finish(propMaterial(T, { still: true })); this.loose = new Loose(T, w.loose, q); this.plants = new Plants(Float32Array.from(w.plants)); this.root.add(w.root, this.loose.root, this.plants.root);
  }
  static async load(T: Tiles, q: CityData): Promise<Dressing> { const r = await fetch('/city/dressing.json').then((a) => (a.ok ? a.json() : [])).catch(() => []); return new Dressing(T, r, q); }
  update(s: Sight) { this.works.update(s); this.loose.update(s); this.plants.update(s); }
  /** Every frame: the plants grow with the way driven. */
  follow(p: THREE.Vector3) { this.plants.follow(p); }
  /** Every frame, with the player's car; returns how many things it has just hit (for sound and dust). */
  step(dt: number, car: V3): number { return this.loose.step(dt, car); }
  reset() { this.loose.reset(); }
  get counts() { return { loose: this.works.loose.length, plants: this.works.plants.length / 12, cells: this.works.root.children.length }; }
}
void fract; void smoothstep;
