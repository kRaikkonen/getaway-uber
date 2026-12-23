// The water on a car's glass (the windscreen; the front side windows): one map of how high it stands, as on real glass and in
// CSP's rain (whose principle this is; the code is our own). Nothing is drawn on its own: whatever is seen is that one surface.
//   - The small rain is stamped into the map where it lands, some 1100 drops on a square metre in a second at 140 km/h, a
//     quarter of that on a car that stands. A drop stays where it is until something takes it; two that touch are one.
//   - Forces push the water: its weight, the airflow (out to the pillars; backwards on the side windows), the car's g. What
//     pulls by less than the glass holds stays; the rest slides and leaves a streak, which thins unevenly, necks and parts
//     into beads.
//   - Large drops run (weather/lensSim) and are pressed into the map as they go.
//   - Where more water stands than single drops can hold (where no blade comes, before the blades, where a puddle hits) it is
//     a film; a second, coarser map (film) says how much of it there is, pushed about by the same forces. The surface draws
//     together by that, all the time and never at once: a little water into round beads, more into beads that touch and flow
//     into one another, a lot into clear water like jelly that slow waves run through. Only while something pulls it
//     sideways is it drawn out across the pane, into the flat scales of DRIVECLUB's windscreen; when the pull goes it goes
//     back to beads.
//   - Blades wipe both maps; a heavy drop throws the film open; a lump of puddle water smashes on and bursts (splash).
// The light in it is car/wipers' (light): a drop stands the view on its head, flat water lets it through, and all that lies
// between them is in between.
import * as THREE from 'three/webgpu';
import {
  Fn, If, abs, atan, attribute, clamp, dot, exp, float, floor, fract, length, max, min, mix, normalize, positionGeometry,
  select, sin, smoothstep, sqrt, step, texture, uniform, varying, vec2, vec3, vec4,
} from 'three/tsl';
import { LITE } from '../../core/quality';
import { texNoise } from './noiseTex';
import { STANDS_AS } from './lensSim';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4;
const generator = (seed: number) => { let q = seed; return () => { q = (q + 0x6d2b79f5) >>> 0; let t = Math.imul(q ^ (q >>> 15), 1 | q); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

/** Drops landing on a square metre in a second of heavy rain, by the car's speed (m/s): the rain itself comes down at some
 *  11 m/s on the pane's slope; a standing car counts as one at 5 km/h. */
const landing = (speed: number) => 22 * (Math.max(0, speed) + STANDS_AS + 11);
/** drops stamped at most in one frame */
const LAND = 160;

let table: THREE.DataTexture | null = null;
/** Four random numbers for a cell. */
const rand4 = (id: any): any => {
  if (!table) {
    const N = 256, d = new Uint8Array(N * N * 4), r = generator(0x51a3c9e7);
    for (let i = 0; i < d.length; i++) d[i] = Math.floor(r() * 256);
    table = new THREE.DataTexture(d, N, N, THREE.RGBAFormat, THREE.UnsignedByteType);
    table.wrapS = table.wrapT = THREE.RepeatWrapping; table.minFilter = table.magFilter = THREE.NearestFilter; table.needsUpdate = true;
  }
  return (texture as any)(table, id.add(0.5).div(256)).level(0);
};

// ---- what a film draws together into
const TILE = 0.2;     // metres
let shapes: THREE.DataTexture | null = null;
/** A tile of the shapes a film takes. R, G: scales, lying across, 7 to 25 mm long (it is pulled); B, A: beads, 3 to 11 mm, none
 *  quite round (it is not). Of each: 1 in its middle, a half on its outline, less between them; how much water it takes
 *  for this one to stand. */
const shapesTexture = () => {
  if (shapes) return shapes;
  const N = LITE ? 256 : 512, mm = TILE / N, d = new Uint8Array(N * N * 4), rnd = generator(0x2545f491), byte = (v: number) => Math.max(0, Math.min(255, Math.round(255 * v)));
  for (let i = 0; i < d.length; i += 4) { d[i] = d[i + 2] = 0; d[i + 1] = d[i + 3] = 255; }
  const wrap = (v: number) => v - TILE * Math.round(v / TILE);
  type E = { x: number; y: number; a: number; b: number; bend: number; tilt: number; need: number; p: number; q: number };
  const lay = (sizes: number[][], beads: boolean, o0: number) => {
    const S = new Float32Array(N * N).fill(-1), all: E[] = [];
    // the large ones first, the small ones between them
    for (const [n, a0, a1] of sizes) for (let k = 0, got = 0; k < n * 14 && got < n; k++) {
      const x = rnd() * TILE, y = rnd() * TILE, a = a0 + (a1 - a0) * rnd(), b = beads ? a * (0.82 + 0.34 * rnd()) : 0.0032 * (0.78 + 0.44 * rnd());
      if (all.some((e) => (wrap(x - e.x) / (0.95 * (a + e.a))) ** 2 + (wrap(y - e.y) / (0.95 * (b + e.b))) ** 2 < 1)) continue;
      const need = 0.08 + (beads ? 0.5 * rnd() + 0.2 * a / 0.0056 : 0.42 * rnd() + 0.3 * (a / 0.0135) ** 0.8);
      all.push({ x, y, a, b, bend: beads ? 0.3 * (rnd() - 0.5) : 0.25 + 0.8 * rnd(), tilt: beads ? 0 : (rnd() - 0.5) * 0.24, need, p: rnd() * 6.283, q: rnd() * 6.283 }); got++;
    }
    for (const e of all) {
      const X = Math.ceil(1.45 * e.a / mm), Y = Math.ceil((1.45 * e.b + 1.2 * Math.abs(e.bend) * e.b * 2) / mm + 0.24 * X), cx = Math.floor(e.x / mm), cy = Math.floor(e.y / mm);
      for (let j = -Y; j <= Y; j++) for (let i = -X; i <= X; i++) {
        const dx = (cx + i + 0.5) * mm - e.x, u = dx / e.a, dy = (cy + j + 0.5) * mm - e.y - e.tilt * dx + e.bend * e.b * u * u;   // the ends hang: a small wave
        const an = Math.atan2(dy / e.b, u), w = beads ? 1 + 0.12 * Math.sin(2 * an + e.p) + 0.09 * Math.sin(3 * an + e.q) : 1, s = 1 - (u * u + (dy / e.b) ** 2) * w;
        if (s <= -1) continue;
        const o = (((cy + j) % N + N) % N) * N + ((cx + i) % N + N) % N;
        if (s <= S[o]) continue;
        S[o] = s; d[4 * o + o0] = byte(0.5 + 0.5 * s); d[4 * o + o0 + 1] = byte(e.need);
      }
    }
  };
  lay([[70, 0.0085, 0.0135], [150, 0.0052, 0.0085], [420, 0.0031, 0.0052]], false, 0);
  lay([[50, 0.0042, 0.006], [240, 0.003, 0.0042], [420, 0.0021, 0.003]], true, 2);
  const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true;
  return (shapes = t);
};

/** A tile of slow waves on thick water: R, G the slope of one height field (so what is seen through it swims as one). */
const SWELL = 0.17;
let waves: THREE.DataTexture | null = null;
const wavesTexture = () => {
  if (waves) return waves;
  const N = 128, d = new Uint8Array(N * N * 4), rnd = generator(0x7a31c5d9), K: number[][] = [];
  for (let i = 0; i < 46; i++) {     // whole numbers of waves over the tile, longer across than up: 14 to 60 mm
    const x = Math.round((rnd() - 0.5) * 14), y = Math.round((rnd() - 0.5) * 20), l = Math.hypot(x, y);
    if (l < 2.5 || l > 10) { i--; continue; }
    K.push([x, y, rnd() * 2 * Math.PI, 1 / l ** 1.5]);
  }
  const G = new Float32Array(N * N * 2); let most = 0;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    let a = 0, b = 0;
    for (const [x, y, p, h] of K) { const c = Math.cos(2 * Math.PI * (x * i + y * j) / N + p) * h; a += c * x; b += c * y; }
    G[2 * (j * N + i)] = a; G[2 * (j * N + i) + 1] = b; most = Math.max(most, Math.hypot(a, b));
  }
  for (let i = 0; i < N * N; i++) { d[4 * i] = 128 + 127 * G[2 * i] / most; d[4 * i + 1] = 128 + 127 * G[2 * i + 1] / most; d[4 * i + 3] = 255; }
  const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = t.minFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true;
  return (waves = t);
};

export interface GlassInput {
  dt: number; rain: number; /** m/s */ speed: number;
  /** the car's inertia on the water in g: across the pane (+ to the right) and up it */ gx: number; gy: number;
  /** which of the blades' strips count */ swept: boolean[];
}
interface Burst { x: number; y: number; r: number; much: number; age: number; seed: number }
/** A lump of water that hits the pane bursts over its patch in this time (s). */
const BURST = 0.45;

export class GlassWater {
  private film: THREE.RenderTarget[]; private water: THREE.RenderTarget[];
  private now = 0; private fresh = true;
  private filmWas: any; private filmIs: any; private waterWas: any; private waterIs: any;   // texture nodes, turned to the map in use every frame
  private filmScene = new THREE.Scene(); private waterScene = new THREE.Scene();
  private blades: THREE.Mesh[][] = [];
  private drop: number; private bit: number;           // a texel of the water, of the film (glass lengths)
  readonly tall: number;
  // the forces (g): push.x across, .y up the pane, .z outwards at the pillars; go: how far a g carries the water in the frame;
  // pulled: how much it has been pulled sideways of late, 0 .. 1
  private push = uniform(new THREE.Vector3()); private go = uniform(0); private pulled = uniform(0);
  private join = uniform(0); private dry = uniform(0); private feed = uniform(0); private fill = uniform(0);
  private hit = uniform(0); private throwBy = uniform(new THREE.Vector2()); private salt = uniform(new THREE.Vector2());
  private start = uniform(0);
  private together = uniform(0); private shrink = uniform(0); private sinks = uniform(1);
  private tug = uniform(0); private tearing = uniform(0); private healing = uniform(0);
  /** lumps of water bursting on the pane: x, y, how far they have come, their time (0 .. 1; 0 none); how much, their number */
  private bursts = [0, 1, 2].map(() => ({ at: uniform(new THREE.Vector4()), of: uniform(new THREE.Vector2()) }));
  private flying: Burst[] = [];
  private lineDry = uniform(0); private lineJoin = uniform(0);
  /** how much water the blades move, 0 .. 1 */
  readonly load = uniform(0);
  // how far the scales have gone with their water (metres: across, outwards, up), the waves (across, up)
  private gone = uniform(new THREE.Vector3()); private swim = uniform(new THREE.Vector2());
  // the drops that land in this frame: where, how large (glass lengths), how high; a number of their own
  private land = new THREE.InstancedBufferGeometry(); private carry = 0;
  private la = new THREE.InstancedBufferAttribute(new Float32Array(LAND * 4), 4); private lb = new THREE.InstancedBufferAttribute(new Float32Array(LAND), 1);

  /** W: the glass's width in glass lengths; len: a glass length in metres; up: the sine of its slope; rows: the water map's;
   *  drops: the simulation's quads (la: x, y, radius, kind; lb: direction, stretch, seed); blades: the strips swept since the
   *  last frame and those before them, and the spindles; low: the film map's rows; foot: how far the pane goes on below 0; side: not a windscreen but the two front
   *  side windows, one half of the maps each, x backwards. */
  constructor(private W: number, private len: number, private up: number, rows: number, drops: THREE.InstancedBufferGeometry, blades: { swept: THREE.BufferGeometry; front: THREE.BufferGeometry; x: number; y: number }[], low = LITE ? 224 : 320, private side = false, private foot = 0) {
    const opt = (format: any) => ({ type: THREE.HalfFloatType, format, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }) as any;
    this.film = [0, 1].map(() => new THREE.RenderTarget(Math.round(low * W / (1 + foot)), low, opt(THREE.RGBAFormat)));
    this.water = [0, 1].map(() => new THREE.RenderTarget(Math.round(rows * W / (1 + foot)), rows, opt(THREE.RGFormat)));
    this.drop = (1 + foot) / rows; this.bit = (1 + foot) / low; this.tall = side ? 1 : 1 / (1.3 * up);
    this.filmWas = (texture as any)(this.film[1].texture); this.filmIs = (texture as any)(this.film[0].texture);
    this.waterWas = (texture as any)(this.water[1].texture); this.waterIs = (texture as any)(this.water[0].texture);
    const flat = () => { const m = new THREE.MeshBasicNodeMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, fog: false }); m.toneMapped = false; m.blending = THREE.NoBlending; return m; };
    const onto = (m: THREE.MeshBasicNodeMaterial, how: THREE.BlendingEquation) => {
      m.transparent = true;
      m.blending = THREE.CustomBlending; m.blendEquation = m.blendEquationAlpha = how;
      m.blendSrc = m.blendDst = m.blendSrcAlpha = m.blendDstAlpha = THREE.OneFactor;
    };
    const put = (scene: THREE.Scene, g: THREE.BufferGeometry, m: THREE.Material, order: number) => { const q = new THREE.Mesh(g, m); q.renderOrder = order; q.frustumCulled = false; scene.add(q); return q; };
    const pane = new THREE.PlaneGeometry(W, 1 + foot).translate(W / 2, 0.5 - foot / 2, 0);
    this.buildFilm(put(this.filmScene, pane, flat(), 0).material as THREE.MeshBasicNodeMaterial);
    this.buildWater(put(this.waterScene, pane, flat(), 0).material as THREE.MeshBasicNodeMaterial);

    for (const { swept, front, x, y } of blades) {
      const at: any = varying(positionGeometry.xy.sub(v2(x, y)) as any), r: any = at.length(), an: any = (atan as any)(at.y, at.x);
      // wiped: nothing left (the smear behind the blade: car/wipers)
      const wiped = flat(); wiped.colorNode = v4(0, 0, 0, 0);
      // the water it pushes: thick at the rubber, running out unevenly before it
      const ahead: any = varying(attribute('ahead', 'float') as any), reach: any = texNoise(v2(r.mul(11), an.mul(4)), 11).mul(0.75).add(texNoise(v2(r.mul(31), an.mul(5)), 12).mul(0.3)).sub(0.2);
      const much: any = (smoothstep as any)(reach, reach.add(0.34), ahead).oneMinus().mul(smoothstep(0.7, 1, ahead).oneMinus()).mul(texNoise(at.mul(26), 13).mul(0.24).add(0.76)).mul(smoothstep(0, 0.35, this.load));
      const pushed = flat(); onto(pushed, THREE.MaxEquation); pushed.colorNode = v4(much, 0, 0, 0);
      this.blades.push([put(this.filmScene, swept, wiped, 1), put(this.filmScene, front, pushed, 2), put(this.waterScene, swept, wiped, 1), put(this.waterScene, front, pushed, 2)]);
    }

    const c: any = positionGeometry.xy, lump = (q: any, s: any): any => {      // a drop's height from its middle outwards, its outline bent
      const an: any = (atan as any)(q.y, q.x), w: any = sin(an.mul(2).add(s.mul(37))).mul(0.13).add(sin(an.mul(3).add(s.mul(91))).mul(0.1)).add(1.16);
      return (dot as any)(q, q).mul(w).oneMinus().max(0);
    };
    // the small rain, added to what stands there
    {
      this.land.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); this.land.setIndex([0, 1, 2, 0, 2, 3]);
      this.land.setAttribute('sa', this.la); this.land.setAttribute('sb', this.lb); this.land.instanceCount = 0;
      const m = flat(); onto(m, THREE.AddEquation);
      const A: any = attribute('sa', 'vec4'), s: any = varying(attribute('sb', 'float') as any), r: any = A.z.max(this.drop * 1.15);
      m.positionNode = v3(A.xy.add(c.mul(v2(r, r.mul(this.tall)).mul(1.15))), 0) as any;
      m.colorNode = v4(lump(varying(c.mul(1.15)), s).sqrt().mul(varying(A.w)), 0, 0, 0);
      put(this.waterScene, this.land, m, 3);
    }
    // the running drops: longer the way they go
    const dm = flat(); onto(dm, THREE.MaxEquation);
    const A: any = attribute('la', 'vec4'), B: any = attribute('lb', 'vec4');
    const dir: any = select((dot as any)(B.xy, B.xy).lessThan(1e-6), v2(0, -1), (normalize as any)(B.xy)), beside: any = v2(dir.y.negate(), dir.x);
    const long: any = B.z.mul(0.9).min(0.75), R: any = A.z.max(this.drop * 1.5);
    const p: any = A.xy.add(dir.mul(c.x.mul(R).mul(long.add(1.25)))).add(beside.mul(c.y.mul(R).mul(1.25)));
    dm.positionNode = select(A.w.lessThan(1.5), v3(p.x, p.y, 0), v3(-9, -9, 0)) as any;
    dm.colorNode = v4(0, lump(varying(c.mul(1.25)), varying(B.w)).pow(0.62).mul(clamp((varying as any)(A.z).mul(170), 0.4, 1)), 0, 1);   // small ones are lower, and so are gone the sooner
    put(this.waterScene, drops, dm, 4);
  }

  /** A map at d (glass lengths: x across, y up). */
  private at(map: any, d: any): any { return map.sample(v2(d.x.div(this.W), f(1).sub(d.y).div(1 + this.foot))).level(0); }
  /** -1 .. 1 across the pane, 0 in its middle. */
  private outwards(P: any): any { return P.x.div(this.W).sub(0.5).mul(2); }
  /** What pushes the water at P (g); on a windscreen the airflow parts to the pillars. */
  private force(P: any): any { return v2(this.side ? this.push.x : this.push.x.add(this.outwards(P).mul(this.push.z)), this.push.y); }
  /** 0 where water would come in from beyond the pane, or from the other window. */
  private inside(from: any, P: any): any {
    const k: any = step(0, from.x).mul(step(from.x, this.W)).mul(step(-this.foot, from.y)).mul(step(from.y, 1));
    return this.side ? k.mul(step(abs(floor(from.x.div(this.W / 2)).sub(floor(P.x.div(this.W / 2)))), 0.5)) : k;
  }
  /** A heavy drop throws the film open: what is left of it (a hole, a rim round it), and how torn it is there. */
  private struck(M: any): { left: any; torn: any } {
    const cell: any = M.add(this.throwBy).div(0.034), id: any = floor(cell), h: any = rand4(id.add(this.salt)).toVar();
    const rr: any = h.z.mul(h.z).mul(0.17).add(0.11), rho: any = length(fract(cell).sub(h.yw.mul(0.4).add(0.3)).mul(v2(1, this.up * 1.35))).div(rr);
    const on: any = step(h.x.add(h.y.div(256)), this.hit).toVar();
    return { left: f(1).sub(smoothstep(0.65, 1, rho).oneMinus().mul(on).mul(0.8)).add(smoothstep(0.85, 1.05, rho).mul(smoothstep(1.15, 1.5, rho).oneMinus()).mul(on).mul(0.12)), torn: smoothstep(1.2, 2.2, rho).oneMinus().mul(on).mul(0.35) };
  }
  /** Lumps of water smash on to the pane: a small thick jelly at first, that bursts outwards, thick at its rim and in the
   *  fingers it runs out into, thinner and thinner inside, and goes to pieces. For each: where it is (0 .. 1), how much water
   *  stands there, its time. */
  private bursting(P: any, M: any, each: (on: any, T: any, age: any, high: any) => void) {
    this.bursts.forEach(({ at: b, of }: any) => If(b.w.greaterThan(0), () => {
      const age: any = b.w, o: any = P.sub(b.xy).mul(v2(1, this.up * 1.15)).toVar(), l: any = length(o).max(1e-4), dir: any = o.div(l).toVar(), late: any = smoothstep(0.14, 0.65, age).toVar();
      // its outline: round at first, then fingers, some long, some short (noise round a circle, so that it closes)
      const finger: any = texNoise(dir.mul(2.3).add(of.y.mul(17)).add(9), 23).mul(0.55).add(texNoise(dir.mul(6.5).add(of.y.mul(29)).add(19), 27).mul(0.45));
      const far: any = l.div(b.z).div(mix(f(1), smoothstep(0.25, 0.75, finger).mul(1.05).add(0.45), late)).toVar();
      // the pieces: longer the way it flies, from the rim inwards
      const ray: any = texNoise(v2(dir.x.mul(21).add(dir.y.mul(9)).add(of.y.mul(41)), dir.y.mul(21).sub(dir.x.mul(9)).add(l.mul(this.len * 38))), 29), grain: any = texNoise(M.mul(150), 31).mul(0.45).add(ray.mul(0.55));
      const gaps: any = smoothstep(0.2, 0.7, age).mul(smoothstep(0.1, 0.9, far)).mul(0.66).toVar(), keeps: any = smoothstep(gaps.sub(0.1), gaps.add(0.12), grain);
      const rim: any = smoothstep(0.55, 0.88, far), T: any = mix(mix(f(1), f(0.13), smoothstep(0.18, 0.85, age)), mix(f(1), f(0.62), late), rim).mul(of.x.mul(0.35).add(0.65)).mul(mix(f(1), keeps, smoothstep(0.16, 0.4, age))).toVar();
      // it stands high and round at first: jelly; its edge is steep only when it is thin
      const round: any = sqrt(far.mul(far).oneMinus().max(0)).mul(1.5), high: any = mix(round, T, smoothstep(0.12, 0.5, age));
      each(smoothstep(0.9, 1.02, far).oneMinus().toVar(), T, age, high);
    }));
  }

  /** The film's next state: x how much of it, y how long the spot has been rained on since it was wiped, z how high a lump of
   *  water still stands there, w how torn it is. */
  private buildFilm(m: THREE.MeshBasicNodeMaterial) {
    const P: any = varying(positionGeometry.xy), was = (d: any): any => this.at(this.filmWas, d);
    m.colorNode = Fn(() => {
      const M: any = P.mul(this.len).toVar(), here: any = was(P).toVar();
      const F: any = this.force(P).toVar(), g: any = length(F).max(1e-3).toVar(), to: any = F.div(g).toVar();
      // it goes by bands along its way, quick beside slow, and only where there is enough of it: so it tears
      const across: any = smoothstep(0.35, 0.65, abs(to.x));
      const band: any = mix(texNoise(v2(M.x.mul(125), M.y.mul(13)), 3), texNoise(v2(M.x.mul(13), M.y.mul(125)), 5), across).toVar();
      const thick: any = max(here.x, was(P.sub(to.mul(this.bit * 1.6))).x);
      const pace: any = smoothstep(0.08, 0.5, thick).mul(band.mul(1.75).add(0.1)).mul(f(1).sub(f(0.1).div(g)).max(0));
      const from: any = P.sub(F.mul(pace).mul(this.go)).toVar(), e = this.bit * 1.5, came: any = was(from).toVar();
      const around: any = was(from.add(v2(e, 0))).x.add(was(from.sub(v2(e, 0))).x).add(was(from.add(v2(0, e))).x).add(was(from.sub(v2(0, e))).x).mul(0.25);
      const T: any = mix(came.x, around, this.join).mul(this.inside(from, P)).toVar();
      // it thins, unevenly; where nothing wipes, the rain makes it up
      T.subAssign(this.dry.mul(texNoise(M.mul(64), 7).mul(1.3).add(0.35)));
      T.addAssign(this.feed.mul(max(smoothstep(0.22, 0.6, here.y), smoothstep(0.2, 0.5, T).mul(0.8))).mul(texNoise(M.mul(41), 17).mul(1.2).add(0.4)).mul(f(1.02).sub(T).max(0)));
      T.assign(max(T, this.start.mul(texNoise(M.mul(22), 19).mul(0.75))));
      const { left, torn: open } = this.struck(M); T.mulAssign(left);
      // the car's g tears it, by its bands and not at once
      const goal: any = this.tug.mul(smoothstep(0.2, 0.75, band)).toVar(), torn: any = came.w.toVar();
      torn.addAssign(goal.sub(torn).mul(select(goal.greaterThan(torn), this.tearing, this.healing)).add(open));
      const lump: any = here.z.mul(this.sinks).toVar();
      this.bursting(P, M, (on, T1, age, high) => { lump.assign(max(lump.mul(on.mul(0.5).oneMinus()), high.mul(on).mul(smoothstep(0.45, 0.9, age).oneMinus()))); T.assign(mix(T, max(T1, T.mul(0.35)), on)); torn.assign(mix(torn, smoothstep(0.4, 1, age), on)); });
      return v4(clamp(T, 0, 1), max(here.y.add(here.y.oneMinus().mul(this.fill)), this.start), lump, clamp(torn, 0, 1));
    })();
  }

  /** The water's next state: x what stands or creeps, y what runs. */
  private buildWater(m: THREE.MeshBasicNodeMaterial) {
    const P: any = varying(positionGeometry.xy), was = (d: any): any => this.at(this.waterWas, d), N = LITE ? 256 : 512;
    m.colorNode = Fn(() => {
      const M: any = P.mul(this.len).toVar(), here: any = was(P).toVar(), film: any = this.at(this.filmIs, P).toVar(), T: any = film.x;
      // ---- what the glass cannot hold slides: a single drop when the car's g is on it, water that stands close together sooner
      const F: any = this.force(P).toVar(), g: any = length(F).max(1e-3).toVar(), to: any = F.div(g).toVar();
      const thick: any = max(here.x, was(P.sub(to.mul(this.drop * 1.7))).x).mul(0.5).add(T.mul(0.55)), hold: any = texNoise(M.mul(95), 51).mul(0.55).add(0.3).toVar();
      const from: any = P.sub(F.mul(smoothstep(hold, hold.add(0.45), thick.mul(g))).mul(this.go)).toVar();
      const h: any = was(from).x.mul(this.inside(from, P)).min(1.1).toVar();
      // ---- a film draws together: pulled sideways into scales that go with their water, else into beads
      const out: any = this.outwards(P), way: any = this.side ? f(1) : select(out.lessThan(0), f(-1), f(1)), gone: any = this.gone;
      const drawn: any = smoothstep(0.1, 0.36, this.side ? this.pulled : this.pulled.add(abs(out).mul(this.push.z)));
      const warp: any = v2(texNoise(M.mul(8), 41).sub(0.5), texNoise(M.mul(10), 43).sub(0.5)).mul(0.026).toVar();
      const p: any = v2(this.side ? M.x.sub(gone.x) : abs(M.x.sub(this.W * this.len / 2)).sub(gone.y).sub(gone.x.mul(way)), M.y.sub(gone.z)).add(warp);
      const lod = Math.max(0, Math.log2(this.drop * this.len / (TILE / N))), S = shapesTexture();
      const s: any = (texture as any)(S, p.div(TILE)).level(lod).xy.toVar(), b: any = (texture as any)(S, M.add(warp.mul(0.6)).div(TILE).add(0.37)).level(lod).zw.toVar();
      const dome = (a: any, round: number): any => {
        const stands: any = smoothstep(a.y.sub(0.1), a.y.add(0.3), T).toVar(), low: any = mix(f(1.02), f(-0.35), stands).toVar();
        return a.x.mul(2).sub(1).sub(low).div(low.oneMinus().max(0.05)).clamp(0, 1).pow(round).mul(stands.mul(0.35).add(0.6)).mul(step(0.01, stands));
      };
      // how far they have run together: by the water, not everywhere at the same depth, later where it is torn
      const sink: any = texNoise(M.sub(v2(gone.x, gone.z)).mul(v2(9.5, 12)), 63).mul(0.26).add(0.3).add(film.w.mul(0.3)), one: any = smoothstep(sink, sink.add(0.34), T);
      const goal: any = mix(mix(dome(b, 0.5), dome(s, 0.8), drawn), T.mul(0.35).add(0.62), one).toVar();
      h.addAssign(goal.sub(h).mul(this.together).mul(select(goal.greaterThan(h), smoothstep(0.05, 0.16, T), smoothstep(0.14, 0.5, T))));
      // ---- it dries, unevenly, what is thin much the sooner: a streak necks and parts into beads
      const spot: any = texNoise(M.mul(140), 57).toVar();
      h.subAssign(this.dry.mul(spot.mul(1.3).add(0.35))); h.mulAssign(exp(this.shrink.mul(spot.mul(1.6).add(0.2)).mul(smoothstep(0.12, 0.34, h).oneMinus()).negate()));
      h.assign(max(h, smoothstep(0.62, 0.8, b.x).mul(smoothstep(0.15, 0.5, this.start)).mul(0.8)));
      h.mulAssign(this.struck(M).left);
      this.bursting(P, M, (_on, _T, age, high) => { h.assign(mix(h, max(high, h.mul(0.35)), _on.mul(mix(f(1), f(0.4), smoothstep(0.5, 1, age))))); });
      // ---- running water takes the drops; what is left of its way goes by shares, all but at once in most spots and slowly in
      // some, so that it parts into beads and never narrows to a thread
      const e = this.drop * 1.5, round: any = was(P.add(v2(e, 0))).y.add(was(P.sub(v2(e, 0))).y).add(was(P.add(v2(0, e))).y).add(was(P.sub(v2(0, e))).y).mul(0.25);
      const run: any = mix(here.y, round, this.lineJoin).mul(exp(this.lineDry.mul(smoothstep(0.3, 0.52, texNoise(M.mul(135))).mul(13).add(0.55)).negate())).toVar();
      h.mulAssign(smoothstep(0.12, 0.3, run).mul(smoothstep(0.3, 0.55, T).oneMinus()).oneMinus());
      return v4(h.max(0), run, 0, 1);
    })();
  }

  /** Empties the glass; wet: as after rain for a while (0 .. 1). */
  clear(wet = 0) { this.fresh = true; this.start.value = wet; this.flying.length = 0; }
  /** Water thrown at the pane from outside: where (0 .. 1 across, up), how wide (metres), how much. */
  splash(x: number, y: number, r: number, much: number) { if (this.flying.length < 3) this.flying.push({ x: x * this.W, y, r: r / this.len, much: Math.min(1, much), age: 0, seed: Math.random() }); }

  /** The drops that land in dt: rate of them on a square metre in a second, and round a lump that bursts those that fly ahead. */
  private rainOn(dt: number, rate: number) {
    const A = this.la.array as Float32Array, B = this.lb.array as Float32Array, W = this.W; let k = 0;
    const one = (x: number, y: number, grow = 1) => {
      if (k >= LAND) return;
      const u = Math.random(), r = (0.0017 + 0.0017 * u + 0.0016 * Math.max(0, (u - 0.85) / 0.15)) * grow;      // 3.4 to 6.8 mm across, one in seven up to 10
      A[4 * k] = x; A[4 * k + 1] = y; A[4 * k + 2] = r / this.len; A[4 * k + 3] = 0.62 + 0.4 * u; B[k++] = Math.random();
    };
    this.carry += dt * rate * W * (1 + this.foot) * this.len * this.len;
    for (; this.carry >= 1; this.carry--) one(Math.random() * W, Math.random() * (1 + this.foot) - this.foot);
    for (const b of this.flying) {
      const t = b.age / BURST;
      if (t < 0.2) continue;
      for (let n = Math.round((120 + 320 * b.much) * dt / BURST * Math.random()); n > 0; n--) {
        const a = Math.random() * 2 * Math.PI, l = b.r * (0.5 + 0.6 * t) * (0.9 + 1.1 * Math.random() ** 1.6);
        one(b.x + Math.cos(a) * l, b.y + Math.sin(a) * l * 1.1, 1.15);
      }
    }
    for (const a of [this.la, this.lb]) { a.clearUpdateRanges(); a.addUpdateRange(0, Math.max(1, k) * a.itemSize); a.needsUpdate = true; }
    this.land.instanceCount = k;
  }

  render(renderer: THREE.WebGPURenderer, cam: THREE.Camera, o: GlassInput) {
    const { dt, rain, speed } = o, raining = rain > 0.02;
    // the airflow lifts the water and spreads it to the pillars; from about 110 km/h on it carries the water's weight. On the
    // side windows it takes it backwards, from some 40 km/h on more than its weight takes it down
    const q = (speed / 32) ** 2, air = Math.min(1, q), S = this.side, out = S ? 0 : 0.42 * Math.min(1.3, q);
    const across = o.gx + (S ? 1.1 * Math.min(1.2, (speed / 27) ** 1.6) : 0), up = (S ? 0.82 : 0.6) * air - this.up + o.gy;
    (this.push.value as THREE.Vector3).set(across, up, out);
    this.go.value = 0.11 / this.len * dt;                         // 11 cm/s for a g
    this.join.value = 1 - Math.exp(-dt * 1.6);
    this.dry.value = dt * (S ? 0.03 + 0.05 * air : 0.02 + 0.035 * air) * (raining ? 1 : 3.5);
    this.shrink.value = dt * 3.2 * (raining ? 1 : 1.6);
    this.together.value = 1 - Math.exp(-dt * 4); this.sinks.value = Math.exp(-dt * 6);
    this.feed.value = dt * rain * (S ? 0.05 + 0.13 * Math.min(1, speed / 30) : 0.03 + 0.24 * Math.min(1.5, (speed + STANDS_AS) / 25));
    const lands = rain * landing(S ? 0.35 * speed : speed);
    this.fill.value = 1 - Math.exp(-dt * lands / 6200);
    this.hit.value = 1 - Math.exp(-dt * rain * (36 + 5 * (speed + STANDS_AS) * (S ? 0.3 : 1)) / 865);
    (this.throwBy.value as THREE.Vector2).set(3 + Math.random() * 5, 3 + Math.random() * 5);
    (this.salt.value as THREE.Vector2).set(Math.floor(Math.random() * 256), Math.floor(Math.random() * 256));
    this.rainOn(dt, lands);
    this.bursts.forEach(({ at, of }, i) => {
      const v = at.value as THREE.Vector4, d = this.flying[i];
      if (!d) { v.w = 0; return; }
      d.age += dt; const t = Math.min(1, d.age / BURST);
      v.set(d.x, d.y, d.r * (0.13 + 0.35 * Math.min(t, 0.14) + 0.82 * (1 - (1 - Math.max(0, t - 0.14) / 0.86) ** 3)), t); (of.value as THREE.Vector2).set(d.much, d.seed);   // fast, then slower and slower
    });
    this.flying = this.flying.filter((d) => d.age < BURST);
    this.lineDry.value = dt * (1 + 1.2 * air) * (raining ? 1 : 1.6);
    this.lineJoin.value = Math.min(0.4, dt * 1.2);
    // the scales go with their water
    const k = 0.11 * 0.75 * dt, gone = this.gone.value as THREE.Vector3, turn = (v: number) => v - TILE * Math.round(v / TILE);
    gone.set(turn(gone.x + across * k), turn(gone.y + out * 0.7 * k), turn(gone.z + up * k));
    const swim = this.swim.value as THREE.Vector2, roll = (v: number) => v - 4 * SWELL * Math.round(v / (4 * SWELL));
    swim.set(roll(swim.x + (across * 0.05 + 0.004) * dt), roll(swim.y + (up * 0.05 - 0.012) * dt));   // the waves run on through it
    // pulled sideways it is drawn out within half a second; left alone it takes some two to draw together again
    const pull = Math.min(1, Math.abs(across)), was = this.pulled.value as number;
    this.pulled.value = was + (pull - was) * (1 - Math.exp(-dt / (pull > was ? 0.35 : 1.3)));
    // the car's g tears it within a second or so; it heals in some four
    this.tug.value = Math.min(1, Math.max(0, Math.hypot(o.gx, o.gy) - 0.35) / 0.9); this.tearing.value = 1 - Math.exp(-dt * 1.3); this.healing.value = 1 - Math.exp(-dt * 0.25);

    this.blades.forEach((b, i) => { for (const m of b) m.visible = o.swept[i] ?? false; });
    const a = this.now, b = 1 - a;
    if (this.fresh) for (const t of [this.film[a], this.water[a]]) { renderer.setRenderTarget(t); renderer.clear(); }
    this.filmWas.value = this.film[a].texture; this.waterWas.value = this.water[a].texture; this.filmIs.value = this.film[b].texture;
    renderer.setRenderTarget(this.film[b]); renderer.clear(); renderer.render(this.filmScene, cam);
    renderer.setRenderTarget(this.water[b]); renderer.clear(); renderer.render(this.waterScene, cam);
    this.now = b; this.waterIs.value = this.water[b].texture;
    if (this.fresh) { this.fresh = false; this.start.value = 0; }
  }

  /** What stands at d (glass lengths): the surface's tilt n (x right, y up; 0 flat .. 1 the rim), how much of the pixel is
   *  water (a), how much of a drop it is (drop: 1; 0 flat clear water), how much water stands round about (film: 0 .. 1),
   *  how high a lump of it (lump: 0 .. 1.5). */
  stand(d: any): { n: any; a: any; drop: any; film: any; lump: any } {
    const H = (x: number, y: number): any => { const t: any = this.at(this.waterIs, x || y ? d.add(v2(x, y)) : d); return max(t.x, t.y); };
    const e = this.drop * 1.2, E = this.drop * 3.6, h: any = H(0, 0).toVar();
    const X1: any = H(E, 0).toVar(), X0: any = H(-E, 0).toVar(), Y1: any = H(0, E).toVar(), Y0: any = H(0, -E).toVar(), wide: any = X1.add(X0).add(Y1).add(Y0).mul(0.25).toVar();
    const n: any = v2(0, 0).toVar(), a: any = f(0).toVar(), drop: any = f(1).toVar(), lump: any = f(0).toVar();
    If(max(h, wide).greaterThan(0.02), () => {
      const x1: any = H(e, 0).toVar(), x0: any = H(-e, 0).toVar(), y1: any = H(0, e).toVar(), y0: any = H(0, -e).toVar(), near: any = x1.add(x0).add(y1).add(y0).mul(0.25);
      const s: any = h.mul(0.45).add(near.mul(0.55)).toVar();
      a.assign(smoothstep(0.13, 0.26, s));
      // single water is round; where as much stands all about, or more, it is flat, its edges too, however thin it is
      const most: any = max(max(X1, X0), max(Y1, Y0)), flat: any = smoothstep(0.55, 1, wide.add(most).mul(0.5).div(max(s, 0.16))).toVar(); drop.assign(flat.oneMinus());
      // the small relief of its height; where it all but levels out only slow waves and its own bulge are left
      const least: any = min(min(min(X1, X0), min(Y1, Y0)), min(min(x1, x0), min(y1, y0))), calm: any = smoothstep(0.12, 0.45, most.sub(least).div(most.max(0.1))).oneMinus().mul(flat).toVar();
      n.assign(v2(x0.sub(x1), y0.sub(y1)).mul(0.0042 / (2 * e)).mul(calm.mul(0.9).oneMinus()).add(v2(X0.sub(X1), Y0.sub(Y1)).mul(0.005 / (2 * E)).mul(calm.mul(0.4).oneMinus())));
      If(flat.greaterThan(0.04), () => {
        const q: any = d.mul(this.len).sub(this.swim), w = (k: number, o: number): any => (texture as any)(wavesTexture(), q.mul(k).add(o).div(SWELL)).level(0).xy.mul(2).sub(1);
        const g = 0.011 / this.len, B = (x: number, y: number): any => { const t: any = this.at(this.filmIs, d.add(v2(x, y))).toVar(); return v2(t.x.mul(0.45).add(t.z.mul(0.9)), t.z); };
        const b1: any = B(g, 0).toVar(), b0: any = B(-g, 0).toVar(), c1: any = B(0, g).toVar(), c0: any = B(0, -g).toVar();
        lump.assign(b1.y.add(b0.y).add(c1.y).add(c0.y).mul(0.25).mul(flat));
        n.addAssign(v2(b0.x.sub(b1.x), c0.x.sub(c1.x)).mul(0.95).add(w(1, 0).add(w(2.25, 0.37).mul(0.3)).mul(0.8).mul(smoothstep(0.3, 0.9, wide))).mul(flat));
        drop.assign(max(drop, calm.oneMinus().mul(0.58).mul(lump.oneMinus().max(0))));
      });
      const k: any = length(n).max(1e-4); n.assign(n.div(k).mul(k.min(1)));
    });
    return { n, a, drop, film: smoothstep(0.12, 0.5, wide), lump };
  }

  dispose() { for (const r of [...this.film, ...this.water]) r.dispose(); }
}
