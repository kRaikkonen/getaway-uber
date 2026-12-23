// What tyres throw up from a street that holds water or snow: ragged sheets standing at the contact, leaning the way they are flung (the baked
// splashes of the original, public/fx/splash.png: 64 frames, red water, green snow, blue snow with lumps), and where the puddles stand, so
// that a wheel knows when it runs into one: the same blotch map and the same rule as the street's material (city/ground.ts, `pool`).
import * as THREE from 'three/webgpu';
import { Fn, abs, attribute, cameraPosition, cameraProjectionMatrix, cameraViewMatrix, clamp, dot, float, floor, fract, mix, normalize, positionGeometry, select, smoothstep, step, texture, varying, vec2, vec3, vec4 } from 'three/tsl';
import type { CityQuery, NearRoad } from '../core/types';
import { by } from '../core/quality';
import { smooth } from '../core/math';
import { U, frameLights, lightCount } from '../render/kit';

const adot = (a: any, b: any): any => (abs as any)((dot as any)(a, b));
const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4, MAX = by(56, 150);

/** How deep a wheel at x, z stands in water: 0 none .. 1 a full puddle. */
export class Puddles {
  private n = 0; private z = new Float32Array(0);
  constructor(private city: CityQuery) {
    void (async () => { const b = await createImageBitmap(await (await fetch('/city/tex/street.png')).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none', resizeWidth: 256, resizeHeight: 256, resizeQuality: 'high' }), c = new OffscreenCanvas(256, 256), g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(b, 0, 0); const d = g.getImageData(0, 0, 256, 256).data, o = new Float32Array(65536); for (let i = 0; i < 65536; i++) o[i] = d[i * 4 + 2] / 255; this.z = o; this.n = 256; })().catch(() => {});
  }
  private map(u: number, v: number) { const n = this.n; u = (u - Math.floor(u)) * n - 0.5; v = (v - Math.floor(v)) * n - 0.5; const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, z = this.z, m = n - 1, q = (x: number, y: number) => z[((y & m) << 8) | (x & m)]; return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b; }
  at(x: number, z: number, road: NearRoad | null): number {
    const w = U.water.value as number; if (!this.n || w < 0.02 || (U.snow.value as number) > 0.4) return 0;
    let edge = 9; if (road) edge = road.width / 2 - Math.abs((x - road.x) * Math.cos(road.heading) + (z - road.z) * Math.sin(road.heading));
    const mid = this.map(z / 37, x / 37), st = this.map(x / 16, z / 16), wide = this.map((x * 0.83 + z * 0.55) / 93, (z * 0.83 - x * 0.55) / 93), level = 1 - 0.24 * smooth(0, 0.7, w);
    return smooth(level, level + 0.07, mid * 0.55 + st * 0.45 + (wide - 0.5) * 0.35 + (edge > -0.2 ? (1 - smooth(0, 1.4, edge)) * 0.4 : 0));
  }
  road(x: number, z: number) { return this.city.nearestRoad(x, z, 20); }
}

/** The sheets. */
export class Sheets {
  readonly mesh: THREE.Mesh; private a = new Float32Array(MAX * 4); private b = new Float32Array(MAX * 4); private c = new Float32Array(MAX * 4); private S = new Float32Array(MAX * 14); private n = 0; private at: THREE.InstancedBufferAttribute[] = [];
  constructor(light: (p: any) => any) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    for (const [k, x] of [['a', this.a], ['b', this.b], ['c', this.c]] as [string, Float32Array][]) { const t = new THREE.InstancedBufferAttribute(x, 4); t.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, t); this.at.push(t); } g.instanceCount = 0;
    const A: any = attribute('a', 'vec4'), B: any = attribute('b', 'vec4'), C: any = attribute('c', 'vec4'), q: any = positionGeometry.xy, cam: any = normalize((cameraPosition as any).sub(A.xyz)), flat: any = normalize(v3(cam.z.negate(), 1e-4, cam.x)), out: any = v3(B.x, 0, B.y);
    // from behind the car one looks along the throw: the sheet then opens sideways instead of standing edge-on
    const outer: any = select(dot(flat, out).greaterThan(0), flat, flat.negate()), edgeOn: any = clamp(adot(v3(cam.x, 0, cam.z), out).sub(0.35).div(0.5), 0, 1), across: any = normalize((mix as any)(out, outer.add(out.mul(0.25)), edgeOn));
    const p: any = A.xyz.add(across.mul(q.x.sub(0.05).mul(A.w).mul(f(1).sub(edgeOn.mul(0.35))).mul(B.w))).add(v3(0, q.y.sub(0.1).mul(A.w), 0));
    const m = new THREE.NodeMaterial(); m.transparent = true; m.depthWrite = false; m.fog = false; m.side = THREE.DoubleSide; m.blending = THREE.CustomBlending; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
    m.vertexNode = (cameraProjectionMatrix as any).mul((cameraViewMatrix as any).mul(v4(p, 1)));
    const map = new THREE.TextureLoader().load('/fx/splash.png'); map.colorSpace = THREE.NoColorSpace; map.generateMipmaps = false; map.minFilter = THREE.LinearFilter; map.flipY = false;
    const Q: any = varying(q), K: any = varying(v4(B.z, C.w, step(0.5, B.z), 0)), fr: any = varying(C.x), lit: any = varying(light(A.xyz.add(v3(0, 0.3, 0))).add(v3(C.y, C.y.mul(0.97), C.z)));
    m.fragmentNode = Fn(() => {
      const pick: any = v3(step(K.x, 0.5), step(0.5, K.x).mul(step(K.x, 1.5)), step(1.5, K.x)), cell = (i: any): any => dot((texture as any)(map, v2(i.mod(8).add(Q.x.clamp(0.01, 0.99)).div(8), floor(i.div(8)).add(f(1).sub(Q.y.clamp(0.01, 0.99))).div(8))).level(0).xyz, pick);
      const i0: any = floor(fr), cover: any = mix(cell(i0), cell(i0.add(1).min(63)), fract(fr));
      return v4(mix(v3(0.72, 0.76, 0.8), v3(0.93, 0.95, 1), K.z).mul(lit), cover.mul(K.y).mul(smoothstep(0.05, 0.22, Q.y)));
    })() as any;
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 1499; this.mesh.name = 'splash';
  }
  /** One sheet: where, thrown towards (dx, dz) (unit), its speed, size in metres, how solid, how long, wide; kind 0 water, 1 snow, 2 lumps of snow. */
  add(x: number, y: number, z: number, dx: number, dz: number, vx: number, vz: number, size: number, alpha: number, life: number, kind: number, wide = 1) {
    if (this.n >= MAX) return; const o = this.n++ * 14, S = this.S; S[o] = x; S[o + 1] = y; S[o + 2] = z; S[o + 3] = dx; S[o + 4] = dz; S[o + 5] = vx; S[o + 6] = vz; S[o + 7] = size; S[o + 8] = alpha; S[o + 9] = 0; S[o + 10] = life; S[o + 11] = kind; S[o + 12] = wide;
  }
  update(dt: number) {
    const S = this.S, d = Math.exp(-1.5 * dt), { a, b, c } = this, nl = lightCount();
    for (let i = 0; i < this.n; i++) {
      const o = i * 14; S[o + 9] += dt; if (S[o + 9] >= S[o + 10]) { this.n--; if (i !== this.n) S.copyWithin(o, this.n * 14, this.n * 14 + 14); i--; continue; }
      S[o] += S[o + 5] * dt; S[o + 2] += S[o + 6] * dt; S[o + 5] *= d; S[o + 6] *= d; const q = i * 4; a[q] = S[o]; a[q + 1] = S[o + 1]; a[q + 2] = S[o + 2]; a[q + 3] = S[o + 7]; b[q] = S[o + 3]; b[q + 1] = S[o + 4]; b[q + 2] = S[o + 11]; b[q + 3] = S[o + 12];
      let r = 0, bl = 0; for (let l = 0; l < nl; l++) { const L = frameLights[l], ex = S[o] - L.x, ez = S[o + 2] - L.z, D = ex * ex + ez * ez + 0.2; if (D > L.reach * L.reach) continue; let e = (1 - Math.sqrt(D) / L.reach) ** 2 * 0.42; if (L.cone) e *= 2 * smooth(L.cone, 1, (ex * L.dirX! + ez * L.dirZ!) / Math.sqrt(D)); r += (L.r * 0.6 + L.g * 0.4) * e; bl += L.b * e; }
      c[q] = Math.min(62.99, (S[o + 9] / S[o + 10]) * 63); c[q + 1] = r; c[q + 2] = bl; c[q + 3] = S[o + 8];
    }
    const n = this.n; (this.mesh.geometry as THREE.InstancedBufferGeometry).instanceCount = n; this.mesh.visible = n > 0; if (n) for (const x of this.at) { x.clearUpdateRanges(); x.addUpdateRange(0, n * 4); x.needsUpdate = true; }
  }
  clear() { this.n = 0; }
}
