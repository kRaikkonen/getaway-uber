// The sky: a gradient measured on photographs of the city with the clouds of a summer sky before it, and an overcast, in one shader that the dome, the haze, the reflections and
// the environment map all ask, so they always agree.
import * as THREE from 'three/webgpu';
import { Fn, If, atan, asin, clamp, cos, dot, exp, float, max, mix, normalize, positionWorld, cameraPosition, pow, smoothstep, sin, texture, uniform, vec2, vec3, vec4 } from 'three/tsl';
import { U } from './kit';
import { skyFlash } from './lightning';
import { once, squash } from './upload';
import { by } from '../core/quality';

const f: any = float, v2: any = vec2, v3: any = vec3;
const load = async (url: string) => {
  const t = await new THREE.TextureLoader().loadAsync(url);
  t.colorSpace = THREE.NoColorSpace; t.wrapS = THREE.RepeatWrapping; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.flipY = false; return squash(once(t), false);
};
export const SKY = {
  cloud: uniform(0), gain: uniform(1), tint: uniform(new THREE.Color(1, 1, 1)),
  /** the haze at the horizon and how far it climbs; a glow added there (the city's light under cloud) */
  haze: uniform(new THREE.Color(0.6, 0.66, 0.74)), hazeUp: uniform(7), glow: uniform(new THREE.Color(0, 0, 0)), glowUp: uniform(5),
  below: uniform(new THREE.Color(0.1, 0.1, 0.1)), sunGlow: uniform(1),
  /** the clear sky: its colour overhead, what comes to it lower down (gone as exp(-x * height)) and close to the horizon (exp(-y * height)); west: on the sun's side only, up to exp(-z * height) */
  zenith: uniform(new THREE.Color(0.035, 0.075, 0.055)), middle: uniform(new THREE.Color(0.09, 0.38, 1.67)), low: uniform(new THREE.Color(0.57, 0.61, 0)), west: uniform(new THREE.Color(0, 0, 0)), falls: uniform(new THREE.Vector3(1, 12.7, 4)),
  /** 1: the sky after sunset, by the user's photographs from 400 South and the library */ dusk: uniform(0),
  /** cumulus in the light and on its grey side, high thin cloud; how much there is of the two, and from which thickness on the thin one shows */
  lit: uniform(new THREE.Color(2, 2, 2)), shade: uniform(new THREE.Color(0.8, 0.9, 1.1)), veil: uniform(new THREE.Color(1.7, 1.75, 1.8)), much: uniform(new THREE.Vector3(1, 0.3, 0.5)),
};
const PI = Math.PI;
/** Colours by the sine of the height, measured on the user's evening photographs: the side where the sun went down, the side across. */
type Ramp = [number, number, number, number][];
const WEST: Ramp = [[0, 1.12, 0.115, 0.085], [0.075, 1.16, 0.13, 0.1], [0.115, 1.12, 0.24, 0.16], [0.155, 1.04, 0.76, 0.43], [0.22, 0.62, 0.55, 0.56], [0.32, 0.255, 0.325, 0.524], [0.8, 0.12, 0.21, 0.43]];
const EAST: Ramp = [[0, 0.22, 0.24, 0.38], [0.07, 0.31, 0.27, 0.38], [0.16, 0.36, 0.33, 0.44], [0.3, 0.21, 0.31, 0.49], [0.7, 0.11, 0.2, 0.39], [1, 0.1, 0.18, 0.37]];
const WEST_CLOUD: Ramp = [[0, 1.25, 0.16, 0.11], [0.1, 1.0, 0.19, 0.16], [0.16, 0.85, 0.33, 0.3], [0.24, 0.66, 0.36, 0.42], [0.4, 0.4, 0.32, 0.44], [1, 0.2, 0.22, 0.36]];
const EAST_CLOUD: Ramp = [[0, 0.3, 0.24, 0.35], [0.15, 0.42, 0.27, 0.36], [0.4, 0.28, 0.25, 0.39], [1, 0.2, 0.22, 0.36]];
const ramp = (h: any, r: Ramp): any => { let c: any = v3(r[0][1], r[0][2], r[0][3]); for (let i = 1; i < r.length; i++) c = mix(c, v3(r[i][1], r[i][2], r[i][3]), smoothstep(r[i - 1][0], r[i][0], h)); return c; };
export class Sky {
  readonly dome: THREE.Mesh;
  private constructor(private clouds: THREE.Texture, private overcast: THREE.Texture) {
    const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false, fog: false });
    m.colorNode = this.colour(normalize((positionWorld as any).sub(cameraPosition)), true); m.toneMapped = false;
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), m); this.dome.frustumCulled = false; this.dome.renderOrder = -1000;
    this.dome.onBeforeRender = (_r, _s, c) => { this.dome.position.copy(c.position); const k = (c as THREE.PerspectiveCamera).far * 0.9 || 1000; this.dome.scale.setScalar(k); this.dome.updateMatrixWorld(); };
  }
  static async load() { const [a, b] = await Promise.all([load('/render/sky_clouds.jpg'), load(by('/render/sky_cloud_half.jpg', '/render/sky_cloud.jpg'))]); return new Sky(a, b); }

  /** Radiance from a direction. The photograph's sun stands at 47.5 degrees; the elevations are bent so that it stands at 33. */
  colour = (dir: any, disc = false): any => Fn(() => {
    const d: any = normalize(dir).toVar(), e: any = asin(clamp(d.y, 0, 1)).div(PI / 2).toVar();
    const u: any = (atan as any)(d.z, d.x).div(2 * PI).add(0.5);
    const dec = (t: THREE.Texture, a: any): any => { const x: any = pow((texture as any)(t, a).level(0).xyz, v3(2.2, 2.2, 2.2)); return x.div(max(f(1).sub(x), 0.02)); };
    const h: any = max(d.y, 0).toVar(), P: any = SKY.falls, C: any = (texture as any)(this.clouds, v2(u.sub(0.0033), f(1).sub(pow(max(e, 1e-4), 0.637)))).level(0).xyz.toVar(), M: any = SKY.much;
    const flat: any = v2(d.x, d.z).div(max(v2(d.x, d.z).length(), 1e-4)), sun: any = v2((U.sunDir as any).x, (U.sunDir as any).z), side: any = pow(max(dot(flat, sun.div(max(sun.length(), 1e-4))).mul(0.5).add(0.5), 0), 1.6);   // (straight away from the sun rounding makes it a hair below nothing)
    const day: any = (SKY.zenith as any).add((SKY.middle as any).mul(exp(h.mul(P.x).negate()))).add((SKY.low as any).mul(exp(h.mul(P.y).negate()))).toVar(); day.addAssign((SKY.west as any).mul(side).mul(exp(h.mul(P.z).negate())));
    If((SKY.dusk as any).greaterThan(0.01), () => {
      const w: any = smoothstep(0.15, 0.95, side).toVar(), sky: any = mix(ramp(h, EAST), ramp(h, WEST), w), cl: any = mix(ramp(h, EAST_CLOUD), ramp(h, WEST_CLOUD), w);
      day.assign(mix(day, mix(sky, cl, smoothstep(M.z, M.z.add(0.42), C.z).mul(M.y)), SKY.dusk));
    }).Else(() => { day.assign(mix(day, SKY.veil, smoothstep(M.z, M.z.add(0.42), C.z).mul(M.y))); }); day.assign(mix(day, mix(SKY.shade, SKY.lit, C.y), C.x.mul(M.x)));
    const cloud: any = dec(this.overcast, v2(u, f(1).sub(pow(max(e, 1e-4), 0.75))));
    const c: any = mix(day, cloud.mul(0.42).mul(SKY.tint).mul(SKY.gain), SKY.cloud).toVar();
    const up: any = max(d.y, 0), s: any = max(dot(d, U.sunDir as any), 0).toVar(), warm: any = pow(s, 5).mul(0.35).add(pow(s, 40).mul(0.8)).mul(SKY.sunGlow);
    // haze climbing from the horizon, warmer towards the sun
    c.assign(mix(c, (SKY.haze as any).mul(warm.mul(v3(1.5, 1.05, 0.6)).add(1)), exp(up.mul(SKY.hazeUp).negate()).mul(0.92)));
    c.addAssign((SKY.glow as any).mul(exp(up.mul(SKY.glowUp).negate())));
    c.addAssign((U.sunColor as any).mul(pow(s, 350).mul(0.5).add(pow(s, 24).mul(0.035))).mul(SKY.sunGlow));
    c.addAssign(skyFlash(d).mul(0.5));
    if (disc) c.addAssign((U.sunColor as any).mul(smoothstep(0.99985, 0.99994, s).mul(140)).mul(SKY.sunGlow));
    return mix(c, SKY.below, smoothstep(0, -0.08, d.y));
  })();
}
