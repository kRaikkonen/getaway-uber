// Desktops: the shadows of the city's own geometry. The sun of an hour stands still, so two large maps are drawn from the houses once and again
// only when the player has gone on some way: a fine one round the car, a wide one for the blocks about it. Beyond them the field's baked shadow.
import * as THREE from 'three/webgpu';
import { Fn, abs, clamp, float, max, mix, smoothstep, texture, uniform, vec2, vec3, vec4 } from 'three/tsl';
import type { Chunk } from '../city/chunks';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4;
/** What throws shadows: a geometry whose groups are the parts to draw, and where its vertices are. */
export interface Caster { geometry: THREE.BufferGeometry; position: any; /** sets the groups to all that can shade the box */ pick(x0: number, z0: number, x1: number, z1: number, fine: boolean): void; version(): number }
const BACK = 700, SIZE = 4096;

class Level {
  readonly cam: THREE.OrthographicCamera; readonly m = uniform(new THREE.Matrix4()); readonly at = new THREE.Vector3(1e9, 0, 0);
  constructor(readonly layer: number, readonly half: number, readonly step: number, readonly fine: boolean) {
    this.cam = new THREE.OrthographicCamera(-half, half, half, -half, 1, BACK * 2);
  }
}
export class SunMap {
  private levels = [new Level(0, 95, 26, true), new Level(1, 430, 110, false)]; private rt: THREE.RenderTarget; private depth: THREE.DepthTexture; private scene = new THREE.Scene(); private casters: Caster[] = []; private seen = -1; private dir = new THREE.Vector3();
  readonly on = uniform(0); private inv = new THREE.Matrix4(); private p = new THREE.Vector3(); private up = new THREE.Vector3(0, 1, 0); private o = new THREE.Vector3();
  constructor(private renderer: THREE.WebGPURenderer) {
    const n = this.levels.length, d = (this.depth = new (THREE.DepthTexture as any)(SIZE, SIZE, THREE.FloatType, undefined, undefined, undefined, undefined, undefined, undefined, undefined, n)) as THREE.DepthTexture; d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; d.name = 'city shadow';
    this.rt = new THREE.RenderTarget(SIZE, SIZE, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depth: n, depthTexture: d, generateMipmaps: false } as any); (this.rt.texture as any).isArrayTexture = true;
  }
  /** False when the device has too few texture places for it. */
  get able() { return ((this.renderer.backend as any).device?.limits.maxSampledTexturesPerShaderStage ?? 0) > 16; }
  add(c: Caster) {
    const m = new THREE.NodeMaterial(); m.positionNode = c.position; m.fragmentNode = v4(0, 0, 0, 1); m.side = THREE.DoubleSide; m.fog = false; m.colorWrite = false;
    const mesh = new THREE.Mesh(c.geometry, [m]); mesh.frustumCulled = false; this.scene.add(mesh); this.casters.push(c); this.on.value = 1; this.levels[0].at.x = this.levels[1].at.x = 1e9;
  }
  /** Before the picture: draws what has gone out of date, at most one map a frame. */
  update(focus: THREE.Vector3, ahead: THREE.Vector3, sun: THREE.Vector3) {
    if (!this.casters.length) return;
    if (sun.distanceToSquared(this.dir) > 1e-8) { this.dir.copy(sun); for (const l of this.levels) l.at.x = 1e9; }
    const v = this.casters.reduce((s, c) => s + c.version(), 0); if (v !== this.seen) { this.seen = v; this.levels[0].at.y = 1e6; this.levels[1].at.y = 1e6; }
    for (const l of this.levels) {
      this.p.copy(focus).addScaledVector(ahead, l.half * 0.42); const far = Math.abs(l.at.x) > 1e8; if (Math.hypot(this.p.x - l.at.x, this.p.z - l.at.z) < l.step && l.at.y < 1e5) continue;
      this.draw(l, this.p); if (!far) return;
    }
  }
  private draw(l: Level, c: THREE.Vector3) {
    const t = (l.half * 2) / SIZE, cam = l.cam, d = this.dir; this.o.set(0, 0, 0); this.up.set(0, Math.abs(d.y) > 0.98 ? 0 : 1, Math.abs(d.y) > 0.98 ? 1 : 0);
    // whole texels in the sun's own axes: the edges stay where they are from one map to the next
    this.inv.lookAt(d, this.o, this.up).invert(); l.at.copy(c); const q = c.clone().applyMatrix4(this.inv); q.x = Math.round(q.x / t) * t; q.y = Math.round(q.y / t) * t; q.applyMatrix4(this.inv.invert());
    cam.up.copy(this.up); cam.position.copy(q).addScaledVector(d, BACK); cam.lookAt(q); cam.coordinateSystem = this.renderer.coordinateSystem; cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
    // the ground the map covers, and the houses that can shade it: up to 150 m high
    const s = l.half * (1 + 1 / Math.max(d.y, 0.25)), reach = 150 / Math.max(d.y / Math.max(Math.hypot(d.x, d.z), 1e-3), 0.3), fx = d.x > 0 ? d.x * reach : 0, gx = d.x < 0 ? d.x * reach : 0, fz = d.z > 0 ? d.z * reach : 0, gz = d.z < 0 ? d.z * reach : 0, w = Math.min(s, l.half * 1.9);
    for (const k of this.casters) k.pick(c.x - w + gx, c.z - w + gz, c.x + w + fx, c.z + w + fz, l.fine);
    const r = this.renderer, prev = r.getRenderTarget(), sm = r.shadowMap.enabled; r.shadowMap.enabled = false; r.setRenderTarget(this.rt, l.layer); r.clear(); r.render(this.scene, cam); r.setRenderTarget(prev); r.shadowMap.enabled = sm;
    (l.m.value as THREE.Matrix4).multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  }
  /** 1 in the sun; field: the baked shadow there, for what lies beyond the maps. */
  lit = (p: any, n: any, field: any): any => Fn(() => {
    const one = (l: Level): [any, any] => {
      const t = (l.half * 2) / SIZE, q: any = (l.m as any).mul(v4(p.add(n.mul(t * 1.8 + 0.02)), 1)).xyz.toVar(), uv: any = v2(q.x.mul(0.5).add(0.5), f(0.5).sub(q.y.mul(0.5))).toVar(), z: any = q.z.sub((t * 0.9 + 0.02) / (BACK * 2)), e = 1 / SIZE; let s: any = f(0);
      // a tent over 4 x 4 texels by the sampler's own weighing
      for (const [x, y, w] of [[0, 0, 4], [1.33, 0, 2], [-1.33, 0, 2], [0, 1.33, 2], [0, -1.33, 2], [1.2, 1.2, 1], [-1.2, 1.2, 1], [1.2, -1.2, 1], [-1.2, -1.2, 1]]) s = s.add((texture as any)(this.depth, uv.add(v2(x * e, y * e))).depth(l.layer).compare(z).mul(w / 16));
      return [s, smoothstep(1, 0.9, max(abs(q.x), abs(q.y)))];
    };
    const [a, ia] = one(this.levels[0]), [b, ib] = one(this.levels[1]); return mix(field, mix(mix(field, b, ib), a, ia), this.on);
  })();
}
/** Groups for the chunks in a box: the house parts of one large mesh. */
export function chunkCaster(src: THREE.BufferGeometry, chunks: Chunk[], position: any): Caster {
  const g = new THREE.BufferGeometry(); for (const k in src.attributes) g.setAttribute(k, src.attributes[k]); g.setIndex(src.index); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
  return {
    geometry: g, position, version: () => 0,
    pick(x0, z0, x1, z1, fine) {
      const R: [number, number][] = []; for (const c of chunks) { if (c.x1 < x0 || c.x0 > x1 || c.z1 < z0 || c.z0 > z1) continue; if (c.count) R.push([c.start, c.count]); const m = fine ? c.near : c.coarse; if (m?.count) R.push([m.start, m.count]); }
      R.sort((a, b) => a[0] - b[0]); const out: [number, number][] = []; for (const r of R) { const l = out[out.length - 1]; if (l && r[0] - (l[0] + l[1]) < 1500) l[1] = Math.max(l[1], r[0] + r[1] - l[0]); else out.push([r[0], r[1]]); }
      g.groups = out.map(([start, count]) => ({ start, count, materialIndex: 0 }));
    },
  };
}
void clamp; void v3;
