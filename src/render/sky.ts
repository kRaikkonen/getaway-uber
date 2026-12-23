// The sky: two photographs (a summer sky with cloud, an overcast) in one shader that the dome, the haze, the reflections and
// the environment map all ask, so they always agree.
import * as THREE from 'three/webgpu';
import { Fn, atan, asin, clamp, cos, dot, exp, float, max, mix, normalize, positionWorld, cameraPosition, pow, smoothstep, sin, texture, uniform, vec2, vec3, vec4 } from 'three/tsl';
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
};
const PI = Math.PI;
export class Sky {
  readonly dome: THREE.Mesh;
  private constructor(private day: THREE.Texture, private overcast: THREE.Texture) {
    const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false, fog: false });
    m.colorNode = this.colour(normalize((positionWorld as any).sub(cameraPosition)), true); m.toneMapped = false;
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), m); this.dome.frustumCulled = false; this.dome.renderOrder = -1000;
    this.dome.onBeforeRender = (_r, _s, c) => { this.dome.position.copy(c.position); const k = (c as THREE.PerspectiveCamera).far * 0.9 || 1000; this.dome.scale.setScalar(k); this.dome.updateMatrixWorld(); };
  }
  static async load() { const [a, b] = await Promise.all([load('/render/sky_day.jpg'), load(by('/render/sky_cloud_half.jpg', '/render/sky_cloud.jpg'))]); return new Sky(a, b); }

  /** Radiance from a direction. The photograph's sun stands at 47.5 degrees; the elevations are bent so that it stands at 27. */
  colour = (dir: any, disc = false): any => Fn(() => {
    const d: any = normalize(dir).toVar(), e: any = asin(clamp(d.y, 0, 1)).div(PI / 2).toVar();
    const u: any = (atan as any)(d.z, d.x).div(2 * PI).add(0.5);
    const dec = (t: THREE.Texture, a: any): any => { const x: any = pow((texture as any)(t, a).level(0).xyz, v3(2.2, 2.2, 2.2)); return x.div(max(f(1).sub(x), 0.02)); };
    const day: any = dec(this.day, v2(u.sub(0.0033), f(1).sub(pow(max(e, 1e-4), 0.52)))), cloud: any = dec(this.overcast, v2(u, f(1).sub(pow(max(e, 1e-4), 0.75))));
    const c: any = mix(day, cloud.mul(0.42), SKY.cloud).mul(SKY.tint).mul(SKY.gain).toVar();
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
