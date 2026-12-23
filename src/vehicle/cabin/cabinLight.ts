// Light inside the car for the driver view: the sky and the street's lamps as they come in through the windows. The car's opaque
// materials add albedo x this light where they lie inside the cabin box, a gradient from the windscreen side and from above. The light
// itself is measured once a frame at the driver's head (cockpit.ts), so passing a street lamp is seen on the dash and the hands.
import * as THREE from 'three/webgpu';
import { abs, clamp, diffuseColor, dot, float, materialEmissive, mix, normalWorld, positionWorld, smoothstep, step, uniform, vec3, vec4 } from 'three/tsl';

const toCar = uniform(new THREE.Matrix4());
const eyeU = uniform(new THREE.Vector3());
const ahead = uniform(new THREE.Vector3(0, 0, -1));   // world: from the cabin to the windscreen, tipped up

const seated = uniform(0);   // 1: seen from the driver's seat
export function setCabin(rootWorld: THREE.Matrix4, eye: THREE.Vector3, inCar = false) {
  seated.value = inCar ? 1 : 0;
  (toCar.value as THREE.Matrix4).copy(rootWorld).invert();
  (eyeU.value as THREE.Vector3).copy(eye);
  (ahead.value as THREE.Vector3).set(0, 0.75, -0.66).transformDirection(rootWorld);
}

/** 1 inside the car's cabin, 0 outside, for a world position: what must not come in there (snow and rain, a lake's surface
 *  when the car stands in one). The front slopes back with the windscreen. */
export const insideCabin = (world: any): any => {
  const q: any = (toCar as any).mul(vec4(world, 1)).xyz.toVar(), y: any = q.y.sub(eyeU.y), z: any = q.z.sub(eyeU.z);
  const front: any = mix(float(-1.2), float(-0.3), clamp(y.add(0.3).div(0.65), 0, 1));
  return step(abs(q.x), 0.84).mul(step(0.12, q.y)).mul(step(y, 0.4)).mul(step(front, z)).mul(step(z, 1.9));
};

/** The same for what falls, and from the driver's seat out past the glass: a flake or a drop between the eye and the
 *  windscreen is inside, however far forward a car's screen stands. */
export const dryCabin = (world: any): any => {
  const q: any = (toCar as any).mul(vec4(world, 1)).xyz.toVar(), y: any = q.y.sub(eyeU.y), z: any = q.z.sub(eyeU.z), s: any = seated;
  const front: any = mix(float(-1.2), float(-0.3), clamp(y.add(0.3).div(0.65), 0, 1)).sub(s.mul(0.75));
  return step(abs(q.x), s.mul(0.16).add(0.84)).mul(step(0.12, q.y)).mul(step(y, s.mul(0.15).add(0.4))).mul(step(front, z)).mul(step(z, 1.9));
};

/** The surface's colour with the bright ones held back (some models' trim is plain white: it would glare). */
const cabinAlbedo = (): any => { const c: any = (diffuseColor as any).rgb; return c.add(0.012).div(c.mul(5).add(1)); };

/** The windows from inside: tinted glass seen from the driver's seat hid the road (the BMW's), so in the driver view the
 *  car's plain glass keeps an eighth of its opacity. */
export class CabinGlass {
  private mats: { m: any; o: number }[] = [];
  private inCar = false;
  constructor(root: THREE.Object3D, skip: Set<THREE.Material>) {
    const seen = new Set<any>();
    root.traverse((o) => {
      const m = (o as THREE.Mesh).material as any;
      if (!m || Array.isArray(m) || seen.has(m) || !m.transparent || m.map || skip.has(m) || !m.isMeshStandardMaterial || m.colorNode) return;
      seen.add(m); this.mats.push({ m, o: m.opacity });
    });
  }
  update(inCar: boolean) {
    if (inCar === this.inCar) return;
    this.inCar = inCar;
    for (const g of this.mats) g.m.opacity = inCar ? g.o * 0.125 : g.o;
  }
}

/** The car's opaque lit materials under root (not the lamps', whose emission is driven elsewhere). */
export function lightCabin(root: THREE.Object3D, skip: Set<THREE.Material>, cabinLight: any) {
  root.traverse((o) => {
    const m = (o as THREE.Mesh).material as any;
    if (!m || Array.isArray(m) || !m.isMeshStandardMaterial || m.transparent || skip.has(m) || m.userData.cabin) return;
    m.userData.cabin = true;
    const p: any = (toCar as any).mul(vec4(positionWorld, 1)).xyz.sub(eyeU).toVarying();
    const inside: any = smoothstep(0.8, 1, abs(p.x.add(eyeU.x))).oneMinus().mul(smoothstep(-1.15, -0.95, p.z)).mul(smoothstep(0.3, 0.42, p.y).oneMinus());
    const n: any = normalWorld;
    const l: any = clamp(dot(n, ahead).mul(0.6).add(0.4), 0.12, 1);
    m.emissiveNode = (m.emissiveNode ?? materialEmissive).add(cabinAlbedo().mul(cabinLight).mul(l).mul(inside));
    m.needsUpdate = true;
  });
}
