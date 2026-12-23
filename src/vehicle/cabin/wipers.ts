// Windscreen wipers and the rain on the windscreen.
// Wipers: the car's own (tools/build_wipers.py found them in the model and measured their joints; CarVisual splits them
// off), moved as the real ones are: the head turns on its spindle, the arm behind it is hinged and pressed onto the curved
// glass, the blade rocks on the arm's pin. A car modelled without any (the BMW) gets its own made here. They run in the rain (light: with a pause; heavy: continuously), finish the sweep and park.
// Rain on the glass, as the driver sees it, after DRIVECLUB's cockpit rain (the user's reference): car/glassWater holds
// the water - the small pinned drops, the film, the running drops - and this file the light in it (light), the smear right
// behind the blades and the breath on the inside. The front side windows have the same water; nothing wipes them, and the
// airflow takes it backwards.

import * as THREE from 'three/webgpu';
import { Fn, If, atan, attribute, cameraFar, cameraNear, cameraProjectionMatrix, cameraViewMatrix, clamp, exp, float, fwidth, length, max, mix, perspectiveDepthToViewZ, positionView, screenUV, sin, smoothstep, step, texture, uniform, vec2, vec3, vec4 } from 'three/tsl';
import type { LoadedCar, WiperJson } from './carModel';
import type { CarVisual } from './carVisual';
import { LITE } from '../../core/quality';
import { U } from '../../render/kit';
import { GlassBlade, GlassSettings, LensDropSim, type LensSettings, MAX_PRIMITIVES, SideSettings } from './lensSim';
import { GlassWater } from './glassWater';
import { texNoise } from './noiseTex';

const SWEEP_LIGHT = 2.1, SWEEP_HEAVY = 1.65, PAUSE_LIGHT = 2.6;
const POSES = 49;         // the car's own wipers: poses over the sweep
const LIFT = 0.012;       // the blade's middle above the glass
const TEX_H = LITE ? 480 : 768;   // the water's map

interface Pose { p: THREE.Vector3; q: THREE.Quaternion }
/** The running drops of a pane and how they reach its maps. */
class Runs {
  readonly geo = new THREE.InstancedBufferGeometry();
  private a = new THREE.InstancedBufferAttribute(new Float32Array(MAX_PRIMITIVES * 4), 4);
  private b = new THREE.InstancedBufferAttribute(new Float32Array(MAX_PRIMITIVES * 4), 4);
  readonly sim: LensDropSim;
  /** len: the pane's length up the slope (the settings are for the S4's windscreen, 0.645 m: a drop is as large and runs as
   *  fast on every glass); width: in such lengths. */
  constructor(S: LensSettings, len: number, width: number, weight: number, seed: number) {
    const k = 0.645 / len, by = (v: [number, number]) => [v[0] * k, v[1] * k] as [number, number];
    this.sim = new LensDropSim({ ...S, scale: k, dropRadius: by(S.dropRadius), largest: by(S.largest!), runRadius: S.runRadius * k, runSpeed: S.runSpeed * k, maxRunSpeed: S.maxRunSpeed * k, gravity: [0, -weight] }, seed);
    this.sim.setWidth(width); this.sim.speedStretchScale = 1;
    this.geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
    this.geo.setIndex([0, 1, 2, 0, 2, 3]);
    this.geo.setAttribute('la', this.a); this.geo.setAttribute('lb', this.b); this.geo.instanceCount = 0;
  }
  send() {
    const count = this.sim.fill(this.a.array as Float32Array, this.b.array as Float32Array, 0, 0);
    for (const a of [this.a, this.b]) { a.clearUpdateRanges(); a.addUpdateRange(0, Math.max(count, 1) * 4); a.needsUpdate = true; }
    this.geo.instanceCount = count;
  }
}
/** head, arm, blade and their poses over the sweep; shape: the blade to its real length, in the car frame */
interface Own { parts: THREE.Group[]; poses: Pose[][]; shape: THREE.Matrix4 | null }

export class Wipers {
  /** The driver's switch (O, the WIPERS button): off, the blades finish their sweep and park. Kept from car to car. */
  static enabled = true;
  readonly root = new THREE.Group();
  private own: Own[] = [];
  /** the blades in the simulation's units and their angles at rest and at the far end (degrees) */
  private arcs: (GlassBlade & { park: number; end: number })[] = [];
  private t = 0; private sweep = SWEEP_LIGHT; private cycle = SWEEP_LIGHT + PAUSE_LIGHT;
  private on = false; private u = 0; private rising = true;
  private frame: number[] = [];
  private get sim(): LensDropSim | null { return this.runs?.sim ?? null; }
  private glassMesh: THREE.Mesh | null = null;
  private x0 = 0; private len = 1;

  constructor(loaded: LoadedCar, visual: CarVisual, private sceneColour: any, private sceneDepth: any,
    /** the light of the sky (and of the street's lamps), for the glints: a node */ private sky: any) {
    this.root.name = 'Wipers';
    const wj = loaded.wipers;
    if (!wj) return;
    const F = this.frame = wj.frame;
    // the windscreen's triangles as x, v (up the glass), n (out of the wiper plane), and in the car frame
    const tris: number[] = [], car: number[] = [];
    {
      const [r, s, runs] = wj.glass, part = loaded.parts[r], g = loaded.geometries[part.info.mesh][s], P = g.getAttribute('position'), ix = g.index!, v = new THREE.Vector3();
      for (let k = 0; k < runs.length; k += 2) for (let i = runs[k] * 3; i < (runs[k] + runs[k + 1]) * 3; i++) {
        v.fromBufferAttribute(P as THREE.BufferAttribute, ix.getX(i)).applyMatrix4(part.group.matrix);
        const dy = v.y - F[0], dz = -v.z - F[1];
        tris.push(v.x, dy * F[2] + dz * F[3], -dy * F[3] + dz * F[2]);
        car.push(v.x, v.y, v.z);
      }
    }
    if (!tris.length) return;
    let x1 = -Infinity, v1 = -Infinity; this.x0 = Infinity;
    for (let i = 0; i < tris.length; i += 3) { this.x0 = Math.min(this.x0, tris[i]); x1 = Math.max(x1, tris[i]); v1 = Math.max(v1, tris[i + 1]); }
    this.len = v1;
    const height = (x: number, v: number) => {
      let best = -Infinity;
      for (let i = 0; i < tris.length; i += 9) {
        const ax = tris[i], av = tris[i + 1], bx = tris[i + 3], bv = tris[i + 4], cx = tris[i + 6], cv = tris[i + 7];
        const d = (bv - cv) * (ax - cx) + (cx - bx) * (av - cv);
        if (Math.abs(d) < 1e-12) continue;
        const u = ((bv - cv) * (x - cx) + (cx - bx) * (v - cv)) / d, w = ((cv - av) * (x - cx) + (ax - cx) * (v - cv)) / d;
        if (u < -1e-3 || w < -1e-3 || u + w > 1.002) continue;
        best = Math.max(best, u * tris[i + 2] + w * tris[i + 5] + (1 - u - w) * tris[i + 8]);
      }
      return best;
    };
    wj.wipers.forEach((w, i) => {
      const g = visual.wipers[i];
      this.addOwn(w, w.build ? this.make(w, w.build, height) : [g.head, g.arm, g.blade], height);
    });
    this.buildRain(car, (x1 - this.x0) / this.len);
    if (this.glassMesh) this.buildSide(loaded);
    this.place(0);
  }

  /** A point of the wiper plane (x, v up the glass, n out of it) in the car frame. */
  private at(x: number, v: number, n: number) {
    const F = this.frame;
    return new THREE.Vector3(x, F[0] + v * F[2] - n * F[3], -(F[1] + v * F[3] + n * F[2]));
  }

  /** The glass's height; below or beside the pane, that of the nearest point up the slope and inwards. */
  private onGlass(height: (x: number, v: number) => number, x: number, v: number) {
    for (let k = 0; k < 40; k++) { const y = height(x, v); if (y > -1e3) return y; v += 0.012; x *= 0.985; }
    return 0;
  }

  /** The poses of one of the car's wipers over its sweep, joint by joint as the real one moves. The motor turns the head on
   *  the spindle, in the plane of the glass and nothing else; behind the head the arm is hinged and pressed down until its
   *  blade lies on the glass, which bulges; the blade rocks on the arm's pin to lie along it. Parked they are as modelled. */
  private addOwn(w: WiperJson, parts: THREE.Group[], height: (x: number, v: number) => number) {
    const F = this.frame, D = Math.PI / 180;
    const plane = (p: number[]) => { const dy = p[1] - F[0], dz = p[2] - F[1]; return [p[0], dy * F[2] + dz * F[3]]; };
    const three = (p: number[]) => new THREE.Vector3(p[0], p[1], -p[2]);
    const [px, pv] = plane(w.pivot), [bx, bv] = plane(w.pin), R = Math.hypot(bx - px, bv - pv), mid = 0.5 * (w.r0 + w.r1) - R;
    const out = this.at(0, 0, 1).sub(this.at(0, 0, 0)), h = (x: number, v: number) => this.onGlass(height, x, v);
    const basis = (dir: THREE.Vector3, up: THREE.Vector3) => {
      const X = dir.clone().normalize(), Y = up.clone().addScaledVector(X, -up.dot(X)).normalize();
      return new THREE.Matrix4().makeBasis(X, Y, new THREE.Vector3().crossVectors(X, Y));
    };
    const P0 = three(w.pivot), H0 = three(w.hinge), B0 = three(w.pin), M0 = three(w.mid), along = three(w.dir);
    const swung = !!w.stretch || Math.abs(this.angle(along) - w.park - w.lie) > 2;   // modelled askew: parked, too, it is set right
    // which way the parked blade is up: the glass's slope above it (far to a side it leans well over with the pane)
    const slope = (x: number, v: number) => {
      const a = this.at(x + 0.05, v, h(x + 0.05, v)).sub(this.at(x - 0.05, v, h(x - 0.05, v))), b = this.at(x, v + 0.05, h(x, v + 0.05)).sub(this.at(x, v, h(x, v)));
      const q = a.cross(b).normalize();
      return q.dot(out) < 0 ? q.negate() : q;
    };
    const [mx, mv] = plane(w.mid), blade0 = basis(along, slope(mx, Math.max(mv, 0.06))).invert(), arm0 = basis(B0.clone().sub(H0), out).invert();
    const lift = swung ? 0.012 : B0.clone().sub(M0).dot(out);   // the pin above the blade's middle
    const move = (from: THREE.Vector3, to: THREE.Vector3, rot: THREE.Matrix4) =>
      new THREE.Matrix4().makeTranslation(to.x, to.y, to.z).multiply(rot).multiply(new THREE.Matrix4().makeTranslation(-from.x, -from.y, -from.z));
    const pose = (m: THREE.Matrix4): Pose => { const p = new THREE.Vector3(), q = new THREE.Quaternion(); m.decompose(p, q, new THREE.Vector3()); return { p, q }; };
    const half = 0.4 * (w.r1 - w.r0), poses: Pose[][] = [[], [], []];
    for (let k = 0; k < POSES; k++) {
      const th = (w.park + (w.end - w.park) * k / (POSES - 1)) * D, ph = th + w.lie * D, cx = Math.cos(ph), cy = Math.sin(ph);
      // the head: a turn on the spindle (out of the glass, so against the clock is negative)
      const turn = new THREE.Matrix4().makeRotationAxis(out, w.park * D - th), H = H0.clone().sub(P0).applyMatrix4(turn).add(P0);
      // the blade on the glass
      const x = px + Math.cos(th) * R + mid * cx, v = pv + Math.sin(th) * R + mid * cy;
      const ends = [-1, 1].map((s) => this.at(x + s * cx * half, v + s * cy * half, h(x + s * cx * half, v + s * cy * half)));
      const side = [-1, 1].map((s) => this.at(x - s * cy * 0.04, v + s * cx * 0.04, h(x - s * cy * 0.04, v + s * cx * 0.04)));
      const dir = ends[1].clone().sub(ends[0]), up = new THREE.Vector3().crossVectors(dir, side[1].clone().sub(side[0])).normalize();
      if (up.dot(out) < 0) up.negate();
      let blade = move(M0, this.at(x, v, h(x, v)).addScaledVector(up, LIFT), basis(dir, up).multiply(blade0));
      const s = Math.min(1, k / (POSES * 0.14)), e = s * s * (3 - 2 * s);
      if (e < 1 && !swung) {   // leaving the rest: from the pose it is modelled in
        const a = pose(move(P0, P0, turn)), b = pose(blade);
        blade = new THREE.Matrix4().compose(a.p.lerp(b.p, e), a.q.slerp(b.q, e), ONE);
      }
      // the arm, from the hinge to the pin over the blade; it is as long as it is, so the blade gives way along it
      const pin = swung ? M0.clone().addScaledVector(along.clone().normalize(), -mid).applyMatrix4(blade).addScaledVector(up, lift) : B0.clone().applyMatrix4(blade);
      const reach = pin.clone().sub(H), L = B0.distanceTo(H0), arm = move(H0, H, basis(reach, out).multiply(arm0));
      blade.premultiply(new THREE.Matrix4().makeTranslation(reach.clone().normalize().multiplyScalar(L).sub(reach)));
      [move(P0, P0, turn), arm, blade].forEach((m, i) => poses[i].push(pose(m)));
    }
    let shape: THREE.Matrix4 | null = null;
    if (w.stretch) {
      const B = basis(along, out), I = B.clone().invert();
      shape = move(M0, M0, B.multiply(new THREE.Matrix4().makeScale(w.stretch, 1, 1)).multiply(I));
    }
    this.own.push({ parts, poses, shape });
    // where the blade's ends run, seen from the spindle
    const tip = (o: number) => { const x = R + (o - R) * Math.cos(w.lie * D), y = (o - R) * Math.sin(w.lie * D); return [Math.hypot(x, y), Math.atan2(y, x) / D]; };
    const [r0, d0] = tip(w.r0), [r1, d1] = tip(w.r1);
    this.arcs.push({ x: (px - this.x0) / this.len, y: pv / this.len, r0: r0 / this.len, r1: r1 / this.len, d0, d1, park: w.park, end: w.end });
  }

  /** A direction's angle in the glass plane (degrees, + x = 0, up the slope = 90). */
  private angle(d: THREE.Vector3) { return Math.atan2(d.y * this.frame[2] - d.z * this.frame[3], d.x) * 180 / Math.PI; }

  /** Head, arm and flat blade for a car modelled without wipers, lying parked. */
  private make(w: WiperJson, length: number, height: (x: number, v: number) => number): THREE.Group[] {
    const mat = new THREE.MeshStandardNodeMaterial({ color: 0x0a0a0b, roughness: 0.55, metalness: 0 });
    mat.name = 'WiperBlade'; mat.side = THREE.DoubleSide;
    const out = this.at(0, 0, 1).sub(this.at(0, 0, 0)), three = (p: number[]) => new THREE.Vector3(p[0], p[1], -p[2]);
    const P = three(w.pivot), H = three(w.hinge), B = three(w.pin), M = three(w.mid), X = three(w.dir).normalize();
    /** a bar through sections: middle, half width, bottom and top (along out) */
    const bar = (g: THREE.Group, sec: [THREE.Vector3, number, number, number][]) => {
      const pos: number[] = [], idx: number[] = [], run = sec[sec.length - 1][0].clone().sub(sec[0][0]).normalize(), side = new THREE.Vector3().crossVectors(out, run).normalize();
      for (const [c, hw, lo, hi] of sec) for (const [a, b] of [[-1, lo], [1, lo], [0.62, hi], [-0.62, hi]]) { const q = c.clone().addScaledVector(side, a * hw).addScaledVector(out, b); pos.push(q.x, q.y, q.z); }
      const n = sec.length;
      for (let k = 0; k + 1 < n; k++) for (let c = 0; c < 4; c++) { const o = 4 * k, d = (c + 1) % 4; idx.push(o + c, o + d, o + 4 + d, o + c, o + 4 + d, o + 4 + c); }
      for (const o of [0, 4 * (n - 1)]) idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
      let geo: THREE.BufferGeometry = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx);
      geo = geo.toNonIndexed(); geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, mat); m.castShadow = false; m.receiveShadow = true; m.frustumCulled = false; g.add(m);
    };
    const groups = ['WiperHead', 'WiperArm', 'WiperBlade'].map((n) => { const g = new THREE.Group(); g.name = n; g.matrixAutoUpdate = false; this.root.add(g); return g; });
    const on = (a: THREE.Vector3, b: THREE.Vector3, t: number, up = 0) => a.clone().lerp(b, t).addScaledVector(out, up);
    // the head: a cap over the spindle's nut, then the two cheeks that hold the hinge
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.0135, 0.02, 18), mat);
    cap.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), out); cap.position.copy(P); cap.receiveShadow = true; groups[0].add(cap);
    bar(groups[0], [[P, 0.0125, -0.007, 0.006], [on(P, H, 0.5, 0.004), 0.0115, -0.006, 0.007], [H, 0.0105, -0.006, 0.007]]);
    // the arm: a channel that narrows to a flat bar, bowed over the glass
    bar(groups[1], [[on(P, H, 0.82), 0.0092, -0.005, 0.009], [on(H, B, 0.22, 0.008), 0.0088, -0.005, 0.007], [on(H, B, 0.5, 0.011), 0.0068, -0.004, 0.005], [on(H, B, 0.55, 0.011), 0.0042, -0.0015, 0.0025], [on(H, B, 0.85, 0.007), 0.0042, -0.0015, 0.0025], [B, 0.0042, -0.0015, 0.0025]]);
    // the blade: its clip, and a flat spring with a spoiler and the rubber's lip, bent like the glass half way round
    bar(groups[2], [[M.clone().addScaledVector(X, -0.032), 0.007, -0.012, -0.002], [M.clone().addScaledVector(X, -0.022), 0.0085, -0.012, 0.004], [M.clone().addScaledVector(X, 0.022), 0.0085, -0.012, 0.004], [M.clone().addScaledVector(X, 0.032), 0.007, -0.012, -0.002]]);
    const F = this.frame, a = (0.5 * (w.park + w.end) + w.lie) * Math.PI / 180, t = 0.5 * (w.park + w.end) * Math.PI / 180, pv = (w.pivot[1] - F[0]) * F[2] + (w.pivot[2] - F[1]) * F[3], R = 0.5 * (w.r0 + w.r1);
    const lie = (o: number) => this.onGlass(height, w.pivot[0] + R * Math.cos(t) + o * Math.cos(a), pv + R * Math.sin(t) + o * Math.sin(a));
    const h0 = lie(-0.4 * length), h1 = lie(0.4 * length), N = 14;
    const line = Array.from({ length: N + 1 }, (_, k) => {
      const o = (k / N - 0.5) * length, bow = lie(o) - lie(0) - (h1 - h0) * o / (0.8 * length), e = Math.min(1, (0.5 * length - Math.abs(o)) / 0.03);
      return { c: M.clone().addScaledVector(X, o).addScaledVector(out, bow - LIFT), e };
    });
    bar(groups[2], line.map(({ c, e }) => [c, 0.0014, 0, 0.007]  as [THREE.Vector3, number, number, number]));
    bar(groups[2], line.map(({ c, e }) => [c, 0.0075 * (0.6 + 0.4 * e), 0.005, 0.008 + 0.005 * e] as [THREE.Vector3, number, number, number]));
    return groups;
  }

  /** Both blades at u (0 parked, 1 the far end). */
  private place(u: number) {
    const f = Math.min(1, Math.max(0, u)) * (POSES - 1), i = Math.min(POSES - 2, Math.floor(f)), t = f - i;
    for (const o of this.own) o.parts.forEach((g, k) => {
      const l = o.poses[k];
      g.matrix.compose(_p.lerpVectors(l[i].p, l[i + 1].p, t), _q.copy(l[i].q).slerp(l[i + 1].q, t), ONE);
      if (k === 2 && o.shape) g.matrix.multiply(o.shape);
      g.matrixWorldNeedsUpdate = true;
    });
  }

  // ------------------------------------------------------------------ the rain on the glass

  private cam = new THREE.OrthographicCamera(0, 1, 1, 0, -1, 1);
  private runs: Runs | null = null;
  private accel = new THREE.Vector3(); private lastVel = new THREE.Vector3(); private haveVel = false;
  private inCar = false;
  private fan: { swept: THREE.BufferGeometry; front: THREE.BufferGeometry; now: any; moved: boolean }[] = [];   // what each blade swept since the last frame
  private water: GlassWater | null = null; private passed = 0; private speed = 0; private push = new THREE.Vector2();
  /** the front side windows, left and right in one domain, half of it each */
  private side: { mesh: THREE.Mesh; runs: Runs; water: GlassWater; cam: THREE.OrthographicCamera; up: number; passed: number; skip: boolean; gx: number; gy: number } | null = null;
  /** Breath on the inside of the glass, in the rain: a rim of it round the edge, the view stays clear. */
  private mist = uniform(0);

  /** The rain on the glass, for the scene drawn over the main one (it follows the car's root matrix). */
  get glass(): THREE.Mesh | null { return this.glassMesh; }

  private buildRain(car: number[], width: number) {
    if (!this.sceneColour) return;
    const F = this.frame;
    this.runs = new Runs(GlassSettings, this.len, width, Math.min(1, Math.max(0.2, F[2])), 0x7f4a7c15);
    const W = this.runs.sim.width;
    let foot = 0;     // the pane goes on below its middle's foot at the sides
    for (let i = 0; i < car.length; i += 3) foot = Math.max(foot, -((car[i + 1] - F[0]) * F[2] + (-car[i + 2] - F[1]) * F[3]) / this.len);
    foot = Math.min(0.3, foot);
    this.cam.right = W; this.cam.bottom = -foot; this.cam.updateProjectionMatrix();
    for (let i = 0; i < this.arcs.length; i++) {
      const swept = new THREE.BufferGeometry(), front = new THREE.BufferGeometry();
      for (const q of [swept, front]) { q.setAttribute('position', new THREE.BufferAttribute(new Float32Array(12), 3).setUsage(THREE.DynamicDrawUsage)); q.setIndex([0, 1, 2, 2, 1, 3]); }
      front.setAttribute('ahead', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 1]), 1));
      this.fan.push({ swept, front, now: uniform(new THREE.Vector4(1, 0, 0, 0)), moved: false });
    }
    const water = (this.water = new GlassWater(W, this.len, F[2], TEX_H, this.runs.geo, this.fan.map((x, i) => ({ swept: x.swept, front: x.front, x: this.arcs[i].x, y: this.arcs[i].y })), undefined, false, foot));
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(car), 3));
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide });
    m.name = 'WindscreenRain'; m.fog = false;
    const pos: any = attribute('position', 'vec3');
    // the glass's own coordinates, as the simulation's: x across, y up the slope
    const duv: any = vec2(pos.x.sub(this.x0).div(this.len), pos.y.sub(F[0]).mul(F[2]).add(pos.z.negate().sub(F[1]).mul(F[3])).div(this.len)).toVarying('vGlass');
    const viewZ: any = (positionView as any).z.negate();
    m.colorNode = Fn(() => {
      const d: any = duv;
      const sceneZ: any = perspectiveDepthToViewZ(this.sceneDepth.sample(screenUV).x, cameraNear, cameraFar).negate();
      const open: any = step(viewZ.sub(0.004), sceneZ);   // not behind the wheel, the hands or the dashboard
      const clearOf: any = smoothstep(0.05, 0.14, sceneZ.sub(viewZ)).toVar();   // 0 where a blade or its arm lies on the glass
      const on = water.stand(d);
      // before a blade it is the water it pushes that shows, white on the black, and little else
      const a: any = on.a.mul(clearOf.mul(mix(float(0.8), float(0.5), on.film)).add(mix(float(0.2), float(0.5), on.film))).toVar();
      const wet: any = vec4(this.light(on.n, a, on.drop, on.lump, viewZ, open, clearOf)).toVar();
      // right behind a blade the glass is still covered by what it smeared out: a film in fine lines along its way, gone at once
      this.fan.forEach((fan, i) => {
        const b = this.arcs[i], N: any = fan.now, v: any = d.sub(vec2(b.x, b.y)), r: any = length(v).toVar();
        If(N.z.abs().greaterThan(0.01).and(r.greaterThan(b.r0)).and(r.lessThan(b.r1)), () => {
          const back: any = (atan as any)(N.x.mul(v.y).sub(N.y.mul(v.x)), N.x.mul(v.x).add(N.y.mul(v.y))).sub(mix(float(b.d0 * Math.PI / 180), float(b.d1 * Math.PI / 180), r.sub(b.r0).div(b.r1 - b.r0).clamp(0, 1))).mul(N.z.sign()).negate().toVar();   // the angle behind it
          If(back.greaterThan(0).and(back.lessThan(0.9)), () => {
            const an: any = (atan as any)(v.y, v.x), fine: any = texNoise(vec2(r.mul(210), an.mul(1.7)), 21).toVar(), broad: any = texNoise(vec2(r.mul(47), an.mul(2.3)), 23);
            const film: any = exp(back.mul(-5.5)).mul(N.z.abs()).mul(smoothstep(0.25, 0.8, fine.mul(0.6).add(broad.mul(0.4)))).mul(0.75).mul(open).mul(clearOf).toVar();
            const seen: any = this.sceneColour.sample(screenUV.add(vec2(fine.sub(0.5).mul(0.006), broad.sub(0.5).mul(0.016))).clamp(0.004, 0.996)).xyz;
            const total: any = wet.w.add(film.mul(wet.w.oneMinus()));
            wet.assign(vec4((mix as any)(mix(seen, this.sky, 0.2), wet.xyz, wet.w.div(max(total, 1e-3))), total));
          });
        });
      });
      If(this.mist.greaterThan(0.01), () => {
        const cx: any = d.x.div(W).sub(0.5).mul(2).abs(), ny: any = d.y;
        const puff: any = sin(d.x.mul(5.1).add(sin(d.y.mul(4.3)).mul(1.4))).mul(sin(d.y.mul(6.7).add(sin(d.x.mul(3.9)).mul(1.8)))).mul(0.5).add(sin(d.x.mul(17).add(d.y.mul(9))).mul(sin(d.y.mul(21).sub(d.x.mul(6)))).mul(0.18));
        // the outer rim only: four fifths of the pane, across and up, stay clear to see the road by
        const cy: any = ny.mul(2).sub(1).abs(), e: any = cx.pow(8).add(cy.pow(8)).pow(1 / 8).add(puff.mul(0.03));
        const fog: any = smoothstep(0.83, 1.04, e).mul(this.mist).mul(0.75).mul(open).toVar();
        // drops outside still show through it, dimmed
        const total: any = fog.add(wet.w.mul(fog.oneMinus()));
        wet.assign(vec4((mix as any)(wet.xyz, this.sky.mul(0.62), fog.div(max(total, 1e-3))), total));
      });
      return wet;
    })();
    const mesh = new THREE.Mesh(g, m);
    mesh.renderOrder = -10; mesh.castShadow = false; mesh.receiveShadow = false;
    mesh.matrixAutoUpdate = false; mesh.frustumCulled = false; mesh.visible = false;
    this.glassMesh = mesh;
  }

  /** What water of tilt n (x right, y up; 0 flat .. 1 the rim) and cover a shows; drop: 1 a drop or a single scale of the film,
   *  0 flat clear water, anything between while the one becomes the other.
   *  A drop is a wide lens that stands the world on its head: the sky fills its lower two thirds, the ground lies in a thin
   *  cap on top. Averaged over DRIVECLUB's drops: before dark trees the lower part is as bright as the sky and the cap all but
   *  the trees' own tone; before the sky there is only that cap, 13 % darker - so it lets most of what is behind it through.
   *  Flat water lets the view through, bent this way and that by its slope; where that is steep it is darker towards the top and
   *  catches the sky at the foot. A lump of it (lump: how high) is milky as jelly is, light within, its rim dark. */
  private light(n: any, a: any, drop: any, lump: any, viewZ: any, open: any, clearOf: any): any {
    // where the picture has its horizon (the camera pitches with the car)
    const up: any = (cameraViewMatrix as any).mul(vec4(0, 1, 0, 0)).xyz, horizon: any = float(0.5).sub(up.z.div(up.y.max(0.2)).mul((cameraProjectionMatrix as any).element(1).y).mul(0.5));
    const high: any = n.y.negate().mul(1.05).add(0.34).sub(n.x.mul(n.x).mul(0.42)).toVar();      // over (+) or under the horizon, in radians or so
    const soft: any = clamp((fwidth as any)(high).mul(0.75), 0.16, 0.7), sky: any = smoothstep(soft.negate(), soft, high).toVar();
    const tilt: any = length(n).clamp(0, 1).toVar(), flat: any = drop.oneMinus().toVar(), bend: any = tilt.mul(tilt).mul(0.6).add(0.2).mul(clearOf.mul(0.85).add(0.15));
    // where in the frame it looks; what the frame does not hold (past its edge, or the car's own inside) is the plain sky or the
    // dark ground, in flat water what lies straight behind it
    const through: any = screenUV.add(vec2(n.x.mul(-0.17), n.y.mul(0.3)).mul(bend)), over: any = vec2(screenUV.x.sub(n.x.mul(0.15)), horizon.sub(high.mul(0.27)));
    const at: any = mix(through, over, smoothstep(0.1, 0.9, drop)).clamp(0.006, 0.994).toVar();
    const atZ: any = perspectiveDepthToViewZ(this.sceneDepth.sample(at).x, cameraNear, cameraFar).negate(), out: any = step(viewZ.add(0.3), atZ);
    const seen: any = this.sceneColour.sample(at).xyz.min(40), plain: any = this.sky.mul(mix(float(0.16), float(1), sky));
    const asDrop: any = mix(plain, seen, out.mul(mix(float(0.6), float(0.42), sky)));
    const rim: any = smoothstep(0.5, 0.95, tilt), top: any = smoothstep(-0.2, 0.75, n.y), glint: any = smoothstep(0.3, 0.75, tilt).mul(smoothstep(0.05, 0.7, n.y.negate())).mul(clearOf).mul(0.55);
    const asFlat: any = mix(mix(this.sceneColour.sample(screenUV).xyz.min(40), seen, out).mul(rim.mul(top.mul(0.42).add(0.1).add(lump.mul(0.05))).oneMinus()), this.sky, glint.mul(lump.mul(0.7).add(1)).add(lump.mul(rim.mul(0.65).oneMinus()).mul(0.13)));
    const col: any = mix(asDrop, asFlat, flat);
    const cover: any = a.mul(mix(mix(mix(float(0.36), float(0.66), smoothstep(0, 0.3, flat)), float(0.95), sky), float(0.97), flat));
    const haze: any = clamp(U.rain as any, 0, 1).mul(0.01);   // the wet glass between them
    const all: any = max(cover, haze);
    return vec4(mix(this.sky.mul(0.7), col, cover.div(max(all, 1e-3)).clamp(0, 1)), all.mul(open));
  }

  /** The front side windows: their panes, and the same water on them as on the windscreen. */
  private buildSide(loaded: LoadedCar) {
    const v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
    const none = () => ({ area: 0, lean: 0, P: [] as number[] }), best = [none(), none()];
    for (const part of loaded.parts) {
      const subs = loaded.geometries[part.info.mesh];
      if (!part.info.en || !subs?.length) continue;
      part.info.mats.forEach((id, k) => {
        const mi = loaded.json.materials[id], g = subs[Math.min(k, subs.length - 1)];
        if (!mi || (mi.p._Surface !== 1 && !/glass|window/i.test(mi.name)) || mi.shader.includes('CarDirt') || !g.index) return;
        const pos = g.getAttribute('position') as THREE.BufferAttribute, out = [none(), none()];
        for (let i = 0; i < g.index.count; i += 3) {
          for (let c = 0; c < 3; c++) v[c].fromBufferAttribute(pos, g.index.getX(i + c)).applyMatrix4(part.group.matrix);
          const x = (v[0].x + v[1].x + v[2].x) / 3, y = (v[0].y + v[1].y + v[2].y) / 3, z = -(v[0].z + v[1].z + v[2].z) / 3;
          if (Math.abs(x) < 0.42 || y < 0.85 || z < -0.33 || z > 0.95) continue;
          e1.subVectors(v[1], v[0]); e2.subVectors(v[2], v[0]); e1.cross(e2);
          const A = e1.length();
          if (A < 1e-9 || Math.abs(e1.x) / A < 0.55) continue;
          const o = out[x < 0 ? 0 : 1]; o.area += A / 2; o.lean += Math.abs(e1.y) / Math.abs(e1.x) * A / 2;
          for (const q of v) o.P.push(q.x, q.y, q.z);
        }
        out.forEach((o, i) => { if (o.area > best[i].area) best[i] = o; });
      });
    }
    const P = [...best[0].P, ...best[1].P];
    if (best[0].area + best[1].area < 0.05) return;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide });
    m.name = 'SideWindowRain'; m.fog = false;
    // their coordinates: backwards, and up the pane, which leans inwards
    const lean = Math.atan((best[0].lean + best[1].lean) / (best[0].area + best[1].area)), C = Math.cos(lean), S = Math.sin(lean), rise = (x: number, y: number) => y * C - Math.abs(x) * S;
    let z0 = Infinity, z1 = -Infinity, v0 = Infinity, v1 = -Infinity;
    for (let i = 0; i < P.length; i += 3) { const u = rise(P[i], P[i + 1]); z0 = Math.min(z0, P[i + 2]); z1 = Math.max(z1, P[i + 2]); v0 = Math.min(v0, u); v1 = Math.max(v1, u); }
    const len = v1 - v0, runs = new Runs(SideSettings, len, 2 * (z1 - z0) / len, 0.9 * C, 0x3c6ef372), W = runs.sim.width;
    const water = new GlassWater(W, len, C, LITE ? 256 : 384, runs.geo, [], LITE ? 144 : 208, true);
    const uvw: any = (attribute('position', 'vec3') as any).toVarying('vSide'), viewZ: any = (positionView as any).z.negate();
    m.colorNode = Fn(() => {
      const sceneZ: any = perspectiveDepthToViewZ(this.sceneDepth.sample(screenUV).x, cameraNear, cameraFar).negate();
      const open: any = step(viewZ.sub(0.004), sceneZ), right: any = step(0, uvw.x), up: any = uvw.y.mul(C).sub(uvw.x.abs().mul(S)).sub(v0).div(len);
      const d: any = vec2(uvw.z.sub(z0).div(len).add(right.mul(W / 2)), up).toVar();
      const on = water.stand(d);
      return this.light(vec2(on.n.x.mul(right.mul(2).sub(1)), on.n.y), on.a, on.drop, on.lump, viewZ, open, float(1));   // backwards is to the left in the left one
    })();
    const mesh = new THREE.Mesh(g, m);
    mesh.renderOrder = -11; mesh.matrixAutoUpdate = false; mesh.frustumCulled = false; mesh.visible = false; mesh.castShadow = mesh.receiveShadow = false;
    const cam = new THREE.OrthographicCamera(0, W, 1, 0, -1, 1);
    this.side = { mesh, runs, water, cam, up: C, passed: 0, skip: false, gx: 0, gy: 0 };
    this.glassMesh!.add(mesh);
  }

  /** Draws the drops' height map (before the frame that shows the glass). */
  render(renderer: THREE.WebGPURenderer) {
    if (!this.sim || !this.water || !this.glassMesh?.visible) return;
    if (this.entering && this.last) {
      // the driver looks out: the rain and the wipers have long been at it, not a pane full of drops that then goes away
      this.entering = false;
      const accel = this.accel.clone(), splashed = this.splashed;
      for (let k = 0; k < 13; k++) { this.update(0.1, true, ...this.last); this.paint(renderer); }
      this.accel.copy(accel); this.splashed = splashed;
      return;
    }
    this.paint(renderer);
  }
  private entering = false;
  private last: [vel: THREE.Vector3, speed: number, rot: THREE.Quaternion, root: THREE.Matrix4] | null = null;

  private paint(renderer: THREE.WebGPURenderer) {
    if (!this.sim || !this.water) return;
    this.runs!.send();
    const prev = renderer.getRenderTarget(), cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
    renderer.setClearColor(0x000000, 0);
    this.water.render(renderer, this.cam, { dt: Math.min(this.passed, 0.1), rain: Math.min(1, U.rain.value), speed: this.speed, gx: this.push.x, gy: this.push.y, swept: this.fan.map((f) => f.moved) });
    this.passed = 0; for (const f of this.fan) f.moved = false;
    const S = this.side;
    if (S && (S.skip = !S.skip)) {   // every other frame will do
      S.runs.send();
      S.water.render(renderer, S.cam, { dt: Math.min(S.passed, 0.1), rain: Math.min(1, U.rain.value), speed: this.speed, gx: S.gx, gy: S.gy, swept: [] });
      S.passed = 0;
    }
    renderer.setRenderTarget(prev);
    renderer.setClearColor(cc, ca);
  }

  /** The water's shaders, before anyone looks: a step with nothing on the pane. */
  warm(renderer: THREE.WebGPURenderer) { for (const f of this.fan) f.moved = true; for (let i = 0; i < 2; i++) { this.passed = 1 / 60; this.render(renderer); for (const f of this.fan) f.moved = true; } this.water?.clear(0); this.sim?.clear(); }

  /** vel: the car's velocity, speed: m/s along its nose, rot / root: its attitude and root matrix. */
  update(dt: number, driverView: boolean, vel: THREE.Vector3, speed: number, rot: THREE.Quaternion, root: THREE.Matrix4) {
    const rain = Math.min(1, Math.max(0, U.rain.value)), before = this.u;
    this.runWipers(dt, rain);
    if (!this.sim || !this.glassMesh) return;
    // the water's inertia (as the lens's): the car's acceleration, smoothed, at most 2.5 g; the water goes the other way
    if (dt > 0) {
      if (this.haveVel) {
        const a = vel.clone().sub(this.lastVel).divideScalar(dt).clampLength(0, 2.5 * 9.81);
        if (Number.isFinite(a.x + a.y + a.z)) this.accel.lerp(a, 1 - Math.exp(-dt / 0.12));
      }
      this.lastVel.copy(vel); this.haveVel = true;
    }
    this.splashed -= dt;
    const show = driverView && (rain > 0.01 || this.sim.hasContent || this.splashed > 0);   // (a puddle in the dry, too)
    this.last = [vel, speed, rot, root];
    if (driverView && !this.inCar) {   // it rained before the driver looked
      const wet = rain > 0.03;
      for (const [sim, water, n, film] of [[this.sim, this.water, 24, 0.5], [this.side?.runs.sim, this.side?.water, 24, 0]] as [LensDropSim, GlassWater, number, number][]) {
        sim?.clear(); water?.clear(wet ? film * rain : 0); if (wet) sim?.prefill(Math.round(n * rain));
      }
      this.entering = wet;
      if (wet && Wipers.enabled) { this.on = true; this.t = 0; this.pace(rain); }   // render() then lets a whole sweep go by
    }
    this.inCar = driverView;
    this.glassMesh.visible = show;
    for (const f of this.fan) f.now.value.z = 0;
    if (!show || dt <= 0) return;
    this.glassMesh.matrix.copy(root); this.glassMesh.matrixWorldNeedsUpdate = true;
    // slowly on (a minute or so of heavy rain), as slowly off
    this.mist.value += ((rain > 0.03 ? 0.35 + 0.5 * rain : 0) - this.mist.value) * (1 - Math.exp(-dt / (rain > 0.03 ? 40 : 25)));
    if (this.side) { this.side.mesh.visible = rain > 0.01 || this.side.runs.sim.hasContent || this.splashed > 0; this.side.mesh.matrix.identity(); }
    this.passed += dt; this.speed = Math.abs(speed);
    const push = this.accel.clone().multiplyScalar(-1 / 9.81).applyQuaternion(_q.copy(rot).invert());   // in g, car frame
    this.push.set(push.x, push.y * this.frame[2] - push.z * this.frame[3]); if (this.force) this.push.copy(this.force);
    const flow = { rain, speedKmh: Math.abs(speed) * 3.6, forwardSpeed: speed, focusX: 0, focusY: 0 };
    this.sim.step({ ...flow, inertiaX: this.push.x, inertiaY: this.push.y }, dt);
    if (this.side) {
      const s = this.side; s.passed += dt; s.gx = this.force ? -this.force.y : push.z; s.gy = this.force ? 0 : push.y * s.up;
      s.runs.sim.step({ ...flow, inertiaX: s.gx, inertiaY: s.gy }, dt);
    }
    if (this.u !== before) {
      this.rising = this.u >= before;
      const load = rain * Math.min(1, 0.08 + (Math.max(0, speed) / 32) ** 1.4);   // next to nothing to push on a car that stands
      if (this.water) { this.water.load.value = load; }
      this.arcs.forEach((b, i) => {
        const a0 = b.park + (b.end - b.park) * before, a1 = b.park + (b.end - b.park) * this.u;
        this.sim!.wipe(b, a0, a1);
        // the strip the blade passed, a little overlapped
        const f = this.fan[i], s = Math.sign(a1 - a0) * 0.6, D = Math.PI / 180, bulge = 1 / Math.cos((a1 - a0 + 2 * s) * D / 2), S0 = f.swept.getAttribute('position') as THREE.BufferAttribute;
        [[a0 - s, b.r0, b.d0], [a0 - s, b.r1 * bulge, b.d1], [a1 + s, b.r0, b.d0], [a1 + s, b.r1 * bulge, b.d1]].forEach(([a, r, d], k) => S0.setXYZ(k, b.x + Math.cos((a + d) * D) * r, b.y + Math.sin((a + d) * D) * r, 0));
        S0.needsUpdate = true; f.moved = true;
        // the water before it, more the further it has come, and which way and how fast it goes
        const way = Math.sign(a1 - a0) || 1, come = this.rising ? this.u : 1 - this.u, C = Math.cos(a1 * D), S = Math.sin(a1 * D), wide = load * (0.012 + (i ? 0.065 : 0.11) * come) * 0.645 / this.len;
        const F = f.front.getAttribute('position') as THREE.BufferAttribute;
        [[b.r0, 0, b.d0], [b.r1, 0, b.d1], [b.r0, wide * 0.6, b.d0], [b.r1, wide, b.d1]].forEach(([r, o, d], k) => {
          const c = Math.cos((a1 + d) * D), q = Math.sin((a1 + d) * D);
          F.setXYZ(k, b.x + c * r - q * way * o, b.y + q * r + c * way * o, 0);
        });
        F.needsUpdate = true;
        f.now.value.set(C, S, way * load * Math.min(1, (Math.abs(this.u - before) / dt) * this.sweep / 2.6), 0);
      });
    }
  }

  private runWipers(dt: number, rain: number) {
    if (!this.arcs.length) return;
    const want = (rain > 0.03 || this.splashed > 8.2) && Wipers.enabled;   // a splash in the dry: one sweep
    if (!this.on) {
      if (!want) return;
      this.on = true; this.t = 0;
      this.pace(rain);
    }
    this.t += dt;
    if (this.t >= this.cycle) { this.t %= this.cycle; if (!want) { this.on = false; this.t = 0; } this.pace(rain); }
    this.u = this.t < this.sweep ? 0.5 - 0.5 * Math.cos((2 * Math.PI * this.t) / this.sweep) : 0;
    this.place(this.u);
  }
  private pace(rain: number) {
    const k = Math.min(1, Math.max(0, (rain - 0.35) / 0.5));
    this.sweep = SWEEP_LIGHT + (SWEEP_HEAVY - SWEEP_LIGHT) * k;
    this.cycle = this.sweep + PAUSE_LIGHT * (1 - k);
  }
  /** Water thrown at the pane (0 .. 1 across and up; its radius in metres; how much, 0 .. 1). */
  splash(x: number, y: number, r: number, much: number) { this.water?.splash(x, y, r, much); this.sim?.burst(x * this.sim.width, y, r / this.len, much); this.splashed = 9; }
  private splashed = 0;
  /** Dev: the car's inertia on the water (g, across and up the pane) instead of its own. */
  force: THREE.Vector2 | null = null;
  /** Dev: the blades at u. */
  dev(u: number) { this.place(u); }
  dispose() { this.side?.mesh.geometry.dispose(); this.side?.water.dispose(); this.water?.dispose(); this.glassMesh?.geometry.dispose(); }
}

const _p = new THREE.Vector3(), _q = new THREE.Quaternion(), ONE = new THREE.Vector3(1, 1, 1);
