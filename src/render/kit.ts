// What the other modules use of the renderer. (Lead's file.) Materials: use MeshStandardNodeMaterial / MeshPhysicalNodeMaterial
// as they come: sun with the city's baked shadows, sky light with street-canyon occlusion, street lamps, neon, headlights and
// police lights all reach every lit material by themselves (render/lighting.ts). Nothing may add a three.js light.
import * as THREE from 'three/webgpu';
import { uniform, vec4, float, output } from 'three/tsl';

export const U = {
  time: uniform(0), dt: uniform(0.016),
  /** 0 day .. 1 night: lamps, windows, signs come on with it */
  night: uniform(0),
  /** 0 dry .. 1 soaked; rain: how hard it falls */
  wet: uniform(0), rain: uniform(0),
  /** standing water 0 .. 1 (hollows, gutters); snow: the cover on everything 0 .. 1; flakes: how hard it snows */
  water: uniform(0), snow: uniform(0), flakes: uniform(0),
  /** lightning: the direction towards it and its strength now */
  flash: uniform(new THREE.Vector4(0, 1, 0, 0)),
  sunDir: uniform(new THREE.Vector3(0.4, 0.7, 0.3).normalize()), sunColor: uniform(new THREE.Color(1, 1, 1)),
  /** the player's car (ground point) */
  focus: uniform(new THREE.Vector3()),
};

/** Ground surfaces: how much of the street this pixel mirrors when wet (0 none .. 1 a puddle). The alpha of the opaque pass
 *  carries it to the reflection pass (render/wet.ts), so ground materials must be opaque and everything else leaves alpha 1. */
export function reflective(m: THREE.NodeMaterial, amount: any) { (m as any).outputNode = vec4((output as any).rgb, float(1).sub(amount)); return m; }

/** A light for this frame only: a pool or a beam thrown on road, walls and cars (a texture around the player: hundreds are
 *  fine). dir + cone for beams; without dir a round pool. Colour is linear, intensity in lux-like units (a street lamp's pool: ~1). */
export interface FrameLight { x: number; y: number; z: number; r: number; g: number; b: number; reach: number; dirX?: number; dirZ?: number; cone?: number }
export const frameLights: FrameLight[] = [];
let used = 0;
export function light(x: number, y: number, z: number, r: number, g: number, b: number, reach: number, dirX = 0, dirZ = 0, cone = 0) {
  let l = frameLights[used]; if (!l) frameLights.push((l = {} as FrameLight)); used++;
  l.x = x; l.y = y; l.z = z; l.r = r; l.g = g; l.b = b; l.reach = reach; l.dirX = dirX; l.dirZ = dirZ; l.cone = cone;
}
export const lightCount = () => used;
/** A glowing point as the lens sees it (a halo facing the camera, hidden behind things). size: metres. */
export interface Glow { x: number; y: number; z: number; r: number; g: number; b: number; size: number }
export const glows: Glow[] = [];
let gUsed = 0;
export function glow(x: number, y: number, z: number, r: number, g: number, b: number, size: number) {
  let l = glows[gUsed]; if (!l) glows.push((l = {} as Glow)); gUsed++;
  l.x = x; l.y = y; l.z = z; l.r = r; l.g = g; l.b = b; l.size = size;
}
export const glowCount = () => gUsed;
/** Lead's loop: at the start of every frame. */
export function clearFrameLights() { used = 0; gUsed = 0; }
