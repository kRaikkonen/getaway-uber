// The way of a pink-slip race, shown ahead of time: a light over the next checkpoint and a fainter one over the checkpoint after
// it, arrows on the road through the next one, and four standing arrows behind the crossing that point out of it.
import * as THREE from 'three/webgpu';
import { Fn, attribute, cameraPosition, exp, float, length, mix, normalize, positionGeometry, sin, smoothstep, varying, vec3, vec4 } from 'three/tsl';
import type { CityQuery, RaceState } from '../core/types';
import { U } from './kit';

const f: any = float, v3: any = vec3, GAP = 10, BACK = 9, FWD = 11, N = BACK + FWD, BOARDS = 4, AMBER = [1, 0.43, 0.04], NEXT = [0.1, 0.62, 1];
/** An arrow head: x right, y forward; two bars of four corners. */
const HEAD = [[-1, -0.55], [0, 0.45], [0, 1], [-1, 0], [1, -0.55], [0, 0.45], [0, 1], [1, 0]], TRI = [0, 1, 2, 0, 2, 3, 4, 6, 5, 4, 7, 6];

export class RaceGuide {
  readonly root = new THREE.Group();
  private a = new Float32Array(8); private pos: THREE.BufferAttribute; private info: THREE.BufferAttribute; private heads: THREE.Mesh; private posts: THREE.InstancedBufferAttribute; private seen = -1;
  constructor(private city: CityQuery) {
    this.root.name = 'race guide'; this.root.visible = false;
    { // the two lights
      const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = 2;
      this.posts = new THREE.InstancedBufferAttribute(this.a, 4); this.posts.setUsage(THREE.DynamicDrawUsage); g.setAttribute('gp', this.posts);
      const m = new THREE.NodeMaterial(); m.transparent = true; m.depthWrite = false; m.fog = false; m.side = THREE.DoubleSide; m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
      const P: any = attribute('gp', 'vec4'), to: any = P.xyz.sub(cameraPosition), d: any = length(to.xz), side: any = normalize(v3(to.z.negate(), 0, to.x));
      m.positionNode = P.xyz.add(side.mul(positionGeometry.x.mul(mix(f(3), f(12), smoothstep(60, 900, d))))).add(v3(0, positionGeometry.y.mul(mix(f(55), f(150), smoothstep(100, 1200, d))), 0));
      const q: any = varying(positionGeometry.xy, 'rgQ'), w: any = varying(P.w, 'rgW'), vd: any = varying(d, 'rgD');
      m.fragmentNode = Fn(() => {
        const x: any = q.x, core: any = exp(x.mul(x).mul(-26)), wide: any = exp(x.mul(x).mul(-5)).sub(0.0067).max(0), up: any = q.y.oneMinus(), run: any = sin((U.time as any).mul(2.2).sub(q.y.mul(26))).mul(0.14).add(0.9);
        const col: any = mix(v3(...NEXT), v3(...AMBER), w); return vec4(mix(col, v3(1), core.mul(0.3)).mul(core.add(wide.mul(0.5))).mul(up.mul(up)).mul(smoothstep(0, 0.02, q.y)).mul(smoothstep(14, 60, vd)).mul(run).mul(mix(f(0.6), f(1), w)).mul(mix(f(3.4), f(0.7), U.night as any)), 1);
      })();
      const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 21; this.root.add(mesh);
    }
    { // the arrows
      const n = N + BOARDS, g = new THREE.BufferGeometry(), ix: number[] = []; for (let i = 0; i < n; i++) for (const k of TRI) ix.push(i * 8 + k);
      this.pos = new THREE.BufferAttribute(new Float32Array(n * 24), 3); this.info = new THREE.BufferAttribute(new Float32Array(n * 16), 2); this.pos.setUsage(THREE.DynamicDrawUsage); this.info.setUsage(THREE.DynamicDrawUsage);
      g.setAttribute('position', this.pos); g.setAttribute('gi', this.info); g.setIndex(ix);
      const m = new THREE.NodeMaterial(); m.transparent = true; m.depthWrite = false; m.fog = false; m.side = THREE.DoubleSide; m.polygonOffset = true; m.polygonOffsetFactor = -4; m.polygonOffsetUnits = -8;
      const i: any = varying(attribute('gi', 'vec2'), 'rgI'), d: any = varying(length(positionGeometry.xz.sub(cameraPosition.xz)), 'rgE');
      m.fragmentNode = Fn(() => { const run: any = sin((U.time as any).mul(7).sub(i.x.mul(0.9))).mul(0.5).add(0.5); return vec4(v3(...AMBER).mul(mix(f(1.15), f(0.7), U.night as any)).mul(run.mul(0.6).add(0.7)), i.y.mul(run.mul(0.25).add(0.75)).mul(smoothstep(420, 260, d)).mul(smoothstep(3, 9, d))); })();
      this.heads = new THREE.Mesh(g, m); this.heads.frustumCulled = false; this.heads.renderOrder = 19; this.root.add(this.heads);
    }
  }
  update(race: RaceState | null) {
    this.root.visible = !!race; if (!race) { this.seen = -1; return; }
    const G = race.guide; if (G.rev === this.seen) return; this.seen = G.rev;
    const c = race.checkpoints[race.next], e = race.checkpoints[race.next + 1], far = -1e4, A = this.a;
    A[0] = c?.x ?? 0; A[1] = c ? c.y : far; A[2] = c?.z ?? 0; A[3] = 1; A[4] = e?.x ?? 0; A[5] = e ? e.y : far; A[6] = e?.z ?? 0; A[7] = 0; this.posts.needsUpdate = true;
    const P = this.pos.array as Float32Array, I = this.info.array as Float32Array; P.fill(0); I.fill(0);
    /** The point s metres along the line and the direction there. */
    const at = (s: number): [number, number, number, number] | null => {
      const u = s / G.step, i = Math.floor(u); if (i < 0 || i >= G.n - 1) return null; const t = u - i, x = G.pts[i * 2], z = G.pts[i * 2 + 1], dx = G.pts[i * 2 + 2] - x, dz = G.pts[i * 2 + 3] - z, l = Math.hypot(dx, dz) || 1; return [x + dx * t, z + dz * t, dx / l, dz / l];
    };
    const here = G.at * G.step, put = (k: number, v: number, x: number, y: number, z: number) => { const o = k * 8 + v; P[o * 3] = x; P[o * 3 + 1] = y; P[o * 3 + 2] = z; I[o * 2] = k; };
    for (let k = 0; k < N; k++) {
      const s = here + (k - BACK) * GAP, p = at(s); if (!p) continue;
      for (let v = 0; v < 8; v++) { const x = HEAD[v][0] * 1.7, y = HEAD[v][1] * 2.6, X = p[0] + p[2] * y - p[3] * x, Z = p[1] + p[3] * y + p[2] * x; put(k, v, X, this.city.height(X, Z) + 0.07, Z); I[(k * 8 + v) * 2 + 1] = 0.85; }
    }
    // behind the crossing, across the way in: they point to the side one leaves by, or up when it goes straight on
    const p = at(Math.max(0, here - 24)); if (p && e) {
      const back = 17, x0 = c.x + p[2] * back, z0 = c.z + p[3] * back, y0 = this.city.height(x0, z0) + 9.5, sx = Math.abs(G.turn) < 0.45 ? 0 : Math.sign(G.turn);
      for (let k = 0; k < BOARDS; k++) for (let v = 0; v < 8; v++) {
        const [a, b] = HEAD[v], u = sx ? b * 2.9 * sx + (k - 1.5) * 4.8 : a * 1.9 + (k - 1.5) * 4.8, h = sx ? a * 2.9 : b * 2.9; put(N + k, v, x0 - p[3] * u, y0 + h, z0 + p[2] * u); I[((N + k) * 8 + v) * 2 + 1] = 1;
      }
    }
    this.pos.needsUpdate = this.info.needsUpdate = true;
  }
}
