// Water on the camera's lens in the rain (the chase and bonnet cameras, replays), after DRIVECLUB's chase camera, measured
// frame by frame for it (heavy rain, about 150 km/h):
//   - the drops stand far out of focus: soft discs, half as bright again at half their radius, the middle half of them 1.0 to
//     1.6 % of the picture's width across, a little wider than tall. No outline and no picture inside but what is left of one:
//     the world on its head, so its lower part has the tone of the sky and its top that of the ground. They are pale before
//     dark woods, hardly to be seen before the road, dim smudges darker at the top before a bright sky, and glow near lamps;
//   - some 120 to be seen, evenly over the whole picture (more, counting those all but faded); on a standing car a fifth;
//   - they are there from one frame to the next, sit still whatever the speed, and fade over the second half of three to
//     five seconds;
//   - one that is too heavy lets go: two that met, or one that the car's g gets hold of. Drawn out to twice its length it is
//     off, faster and faster, a twentieth of the picture's width in a sixth of a second, and gone within a third. Slow or
//     standing, a heavy one crawls down the glass instead. It leaves a few specks behind, no trail.
// To these the user's other wishes: three depths (specks, drops, a few large pale ones), more the faster the car goes, water
// thrown on by a puddle, and for cameras of their own a lens that only its own turning moves.
// Here (Getaway) the picture is printed by render/screen: `graded` turns a pixel of the last frame's linear light into the
// linear display colour the drops were tuned in, and composite() works on the printed pixel, also in linear display colour.
import * as THREE from 'three/webgpu';
import {
  Fn, If, attribute, clamp, dot, exp, float, max, min, mix, positionGeometry, screenUV, select, smoothstep, sqrt, texture,
  uniform, varying, vec2, vec3, vec4, fract, luminance,
} from 'three/tsl';
import { LITE } from '../core/quality';
import { STANDS_AS } from '../vehicle/cabin/lensSim';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4;
const MAX = 480, ROWS = LITE ? 300 : 360;      // drops at most; the rows of the picture they are drawn into (soft as they are)
const U = 16 / 9;                              // sizes and speeds were measured as shares of a 16:9 picture's width; in heights that is this
const GATHER_W = 48, GATHER_H = 27;            // the frame, small, that they take their light from
const lerp = (a: number, b: number, t: number) => a + (b - a) * t, clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const luma = (c: any): any => (luminance as any)(c);

/** Places are in picture heights (x 0 .. the aspect, y 0 .. 1 up); r is where a drop's light has faded to nothing. */
interface Drop {
  x: number; y: number; r: number; peak: number; age: number; life: number;
  /** what it stands before it lets go (g, for a middling drop) */ hold: number;
  going: boolean; vx: number; vy: number; seed: number; left: number;
  /** thrown on by a puddle: on its way from (ox, oy) to (tx, ty), fly 0 .. 1 (1: it has landed) */
  fly: number; ox: number; oy: number; tx: number; ty: number;
}

export class LensWeather {
  enabled = true;
  /** the camera is inside the car: the rain is on the windscreen (car/wipers), not on the lens */
  inCar = false;
  /** drawn though there is nothing on it: its shaders are made before the drive (main's warm-up) */
  warm = false;
  readonly active = uniform(0);
  private drops: Drop[] = [];
  private aspect = 16 / 9;
  private carry = [0, 0, 0];
  private place = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4);   // x, y, half length, half width
  private way = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4);     // the way it goes, how much it covers, seed
  private geo = new THREE.InstancedBufferGeometry();
  private scene = new THREE.Scene(); private gatherScene = new THREE.Scene();
  private cam = new THREE.OrthographicCamera(0, 16 / 9, 1, 0, -1, 1); private flat = new THREE.OrthographicCamera(0, 1, 1, 0, -1, 1);
  private rt: THREE.RenderTarget; private gathered: THREE.RenderTarget;
  private W = uniform(16 / 9);
  /** the graded frame (the last one drawn) */
  private frame: any = (texture as any)(new THREE.Texture());
  /** the last frame has been drawn: set by View */
  hasFrame = false;
  /** the car's g on the water, for the drops that stay: they lean over and are drawn out that way */
  private lean = new THREE.Vector2();
  private focus = new THREE.Vector2(); private accel = new THREE.Vector3(); private lastVel = new THREE.Vector3(); private haveVel = false;

  constructor(frame: THREE.Texture, private graded: (c: any) => any) {
    this.frame.value = frame;
    const opt = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false };
    this.rt = new THREE.RenderTarget(Math.round(ROWS * 16 / 9), ROWS, opt); this.gathered = new THREE.RenderTarget(GATHER_W, GATHER_H, opt);
    // ---- the frame, small: every texel the mean of what lies under it, bright spots counting for more
    const g = new THREE.MeshBasicNodeMaterial({ depthTest: false, depthWrite: false, fog: false }); g.toneMapped = false; g.blending = THREE.NoBlending;
    const at: any = varying(v2(positionGeometry.x, f(1).sub(positionGeometry.y)));
    g.colorNode = Fn(() => {
      const sum: any = v3(0, 0, 0).toVar(), all: any = f(0).toVar();
      for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
        const c: any = this.graded(this.frame.sample(at.add(v2((i - 1.5) / 4 / GATHER_W, (j - 1.5) / 4 / GATHER_H))).level(0).xyz).toVar(), w: any = luma(c).pow(3).mul(6).add(1);
        sum.addAssign(c.mul(w)); all.addAssign(w);
      }
      return v4(sum.div(all), 1);
    })();
    const whole = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0.5, 0.5, 0), g); whole.frustumCulled = false; this.gatherScene.add(whole);
    // ---- the drops: discs of one tone, over one another
    this.geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); this.geo.setIndex([0, 1, 2, 0, 2, 3]);
    this.geo.setAttribute('lp', this.place); this.geo.setAttribute('lw', this.way); this.geo.instanceCount = 0;
    const m = new THREE.MeshBasicNodeMaterial({ depthTest: false, depthWrite: false, transparent: true, fog: false }); m.toneMapped = false;
    m.blending = THREE.CustomBlending; m.blendEquation = m.blendEquationAlpha = THREE.AddEquation;
    m.blendSrc = m.blendSrcAlpha = THREE.OneFactor; m.blendDst = m.blendDstAlpha = THREE.OneMinusSrcAlphaFactor;
    const A: any = attribute('lp', 'vec4'), B: any = attribute('lw', 'vec4'), q: any = positionGeometry.xy, side: any = v2(B.y.negate(), B.x);
    m.positionNode = v3(A.xy.add(B.xy.mul(q.x.mul(A.z))).add(side.mul(q.y.mul(A.w))), 0) as any;
    // its light: below, most of what stands in the upper half of the picture and round about itself; on top, more of the ground
    const S = (u: any): any => (texture as any)(this.gathered.texture, clamp(u, 0.02, 0.98)).level(0).xyz, c0: any = v2(A.x.div(this.W), f(1).sub(A.y));
    const mean = (spots: [any, number][], bright: number): any => varying((Fn as any)(() => {
      const sum: any = v3(0, 0, 0).toVar(), all: any = f(0).toVar();
      for (const [u, k] of spots) { const s: any = S(u).toVar(), w: any = luma(s).mul(bright).add(0.5).mul(k); sum.addAssign(s.mul(w)); all.addAssign(w); }
      return sum.div(all);
    })());
    const sky: any = mean([...[[0.14, 0.2], [0.38, 0.12], [0.62, 0.12], [0.86, 0.2], [0.5, 0.34]].map(([x, y]) => [v2(x, y), 1] as [any, number]), ...[[0, -0.16], [-0.1, -0.05], [0.1, -0.05], [0, 0.1]].map(([x, y]) => [c0.add(v2(x, y)), 1.4] as [any, number])], 0.8);
    const ground: any = mean([[0.2, 0.72], [0.5, 0.6], [0.8, 0.72], [0.35, 0.9], [0.65, 0.9]].map(([x, y]) => [v2(x, y), 1] as [any, number]), 0);
    const near: any = varying(S(c0));
    const p: any = varying(q), rise: any = varying(B.y.mul(q.x).mul(A.z).add(B.x.mul(q.y).mul(A.w)).div(A.w)), cover: any = varying(B.z), seed: any = varying(B.w);
    m.outputNode = (Fn as any)(() => {
      const d2: any = dot(p, p), a: any = exp(d2.mul(-2.2)).sub(0.111).div(0.889).max(0).mul(cover);
      const own: any = mix(mix(sky, ground, 0.14), ground.mul(0.8), smoothstep(-0.35, 0.85, rise).mul(0.7)).mul(fract(seed.mul(7.13)).mul(0.16).add(0.92)).toVar();
      const tone: any = mix(own, near, smoothstep(0, 0.2, sqrt(luma(near)).sub(sqrt(luma(own)))).mul(0.5));   // a bright sky shines through it
      return v4(tone.mul(a), a);
    })();
    const mesh = new THREE.Mesh(this.geo, m); mesh.frustumCulled = false; this.scene.add(mesh);
  }

  // ------------------------------------------------------------------ what lands, sits and goes

  private put(kind: number, x: number, y: number, speed: number): Drop | null {
    if (this.drops.length >= MAX) return null;
    const u = Math.random(), fast = clamp01(speed / 30);
    const d: Drop = {
      x, y, age: 0, going: false, vx: 0, vy: 0, seed: Math.random(), left: 0, fly: 1, ox: x, oy: y, tx: x, ty: y,
      //      a drop                               a speck                          a large pale one, further out of focus
      r: U * [0.0074 + 0.0056 * u ** 1.4, 0.0024 + 0.002 * u, 0.016 + 0.01 * u][kind],
      peak: [0.78 + 0.17 * Math.random(), 0.38 + 0.2 * Math.random(), 0.2 + 0.12 * Math.random()][kind],
      life: [lerp(9, 4.1, fast), lerp(5, 2.4, fast), lerp(9, 4.6, fast)][kind] * (0.75 + 0.5 * Math.random()),
      hold: kind === 1 ? 99 : 0.9 + 2.6 * Math.random(),
    };
    this.drops.push(d);
    return d;
  }

  /** gx, gy: the forces on the water (g, + right, + up) apart from its weight; speed: m/s; calm: a camera that stands by itself. */
  private step(dt: number, rain: number, speed: number, gx: number, gy: number, calm: boolean) {
    // (standing, it rains on it as at 5 km/h)
    const W = this.aspect, fast = clamp01((speed + STANDS_AS) / 42), air = clamp01((speed - 8) / 26), D = this.drops;
    // ---- landing: as many as keep the lens as full as it should be, the more the faster
    const wide = Math.min(1.35, W / U), many = (calm ? [90, 50, 7] : [lerp(44, 185, fast), lerp(20, 64, fast), lerp(4, 9, fast)]).map((n) => n * wide), stay = [lerp(8, 3.9, clamp01(speed / 30)), lerp(4.4, 2.2, clamp01(speed / 30)), lerp(8, 4.3, clamp01(speed / 30))];
    for (let kind = 0; kind < 3; kind++) {
      this.carry[kind] += rain * many[kind] / stay[kind] * dt;
      for (; this.carry[kind] >= 1; this.carry[kind]--) {
        const x = Math.random() * W, y = Math.random(), d = this.put(kind, x, y, speed);
        if (!d || kind) continue;
        // on top of another one: the two are one, and too heavy as a rule
        const o = D.find((e) => e !== d && e.hold < 90 && !e.going && Math.hypot(e.x - x, e.y - y) < 0.62 * (e.r + d.r));
        if (o) { o.r = Math.min(U * 0.0175, Math.cbrt(o.r ** 3 + d.r ** 3)); o.age = Math.min(o.age, 0.1); o.x = (o.x + x) / 2; o.y = (o.y + y) / 2; if (Math.random() < 0.35 + 0.5 * air) o.hold = 0; D.pop(); }
      }
    }
    // ---- its weight counts for less the faster the air holds it; what the car's g does to it, in full
    const fx = gx, fy = gy - lerp(1, 0.55, air), F = Math.hypot(fx, fy), out = 0.55 * air;
    const mid = 0.0091 * U, jerk = Math.hypot(gx, gy), soon = 1 - Math.exp(-dt / 0.1);
    this.lean.x += (gx - this.lean.x) * soon; this.lean.y += (gy - this.lean.y) * soon;
    for (let i = D.length - 1; i >= 0; i--) {
      const d = D[i];
      d.age += dt;
      if (d.age >= d.life || d.x < -0.05 || d.x > W + 0.05 || d.y < -0.05 || d.y > 1.05) { D[i] = D[D.length - 1]; D.pop(); continue; }
      if (d.fly < 1) {   // flung on: out from where the water hit, slower and slower
        d.fly = Math.min(1, d.fly + dt / 0.2); const e = 1 - (1 - d.fly) ** 3, x = lerp(d.ox, d.tx, e), y = lerp(d.oy, d.ty, e);
        if (dt > 0) { d.vx = (x - d.x) / dt; d.vy = (y - d.y) / dt; } d.x = x; d.y = y;
        if (d.fly >= 1) d.vx = d.vy = 0;
        continue;
      }
      const pull = (F + 0.7 * jerk) * (d.r / mid) ** 2;
      if (!d.going) {
        // what stays gives way to the car's g a little, the heavy ones more
        if (jerk > 0.25) { const c = U * 0.022 * (jerk - 0.25) * Math.min(2, (d.r / mid) ** 2) * dt / jerk; d.x += gx * c; d.y += gy * c; }
        if (d.hold < 90 && pull > d.hold && Math.random() < dt * (d.hold ? 4 + 5 * jerk : 60)) { d.going = true; d.life = Math.min(d.life, d.age + lerp(3.2, 0.36, air)); d.left = d.r * (2 + 2 * Math.random()); }
        continue;
      }
      // off it goes: along the force, at speed also away from where the car is heading
      let ax = fx, ay = fy;
      if (out > 0) { const ox = d.x - 0.5 * W - this.focus.x, oy = d.y - 0.5 - this.focus.y, l = Math.hypot(ox, oy) || 1; ax += out * ox / l; ay += out * oy / l; }
      const l = Math.hypot(ax, ay) || 1, goal = U * (0.03 + 0.3 * air + 0.13 * Math.hypot(gx, gy)) * Math.min(1.5, Math.max(0.55, pull / Math.max(0.8, d.hold)));
      const k = 1 - Math.exp(-dt * lerp(2.5, 7, air)), crook = air < 0.5 ? 0.35 * Math.sin(d.age * 3.1 + d.seed * 40) : 0;
      d.vx += (goal * (ax - crook * ay) / l - d.vx) * k; d.vy += (goal * (ay + crook * ax) / l - d.vy) * k;
      const s = Math.hypot(d.vx, d.vy) * dt;
      d.x += d.vx * dt; d.y += d.vy * dt; d.left -= s;
      if (d.left < 0 && D.length < MAX - 4) {
        const b = this.put(1, d.x - d.vx * dt * 3, d.y - d.vy * dt * 3, speed);
        if (b) { b.r = d.r * (0.26 + 0.2 * Math.random()); b.life = 0.7 + 0.9 * Math.random(); }
        d.left = d.r * (2 + 3.5 * Math.random()); d.r *= 0.965;
      }
      // it takes in what it meets
      for (const e of D) if (e !== d && !e.going && e.r < d.r * 1.3 && Math.hypot(e.x - d.x, e.y - d.y) < 0.45 * (e.r + d.r) && e.age > 0.25) { d.r = Math.min(U * 0.0175, Math.cbrt(d.r ** 3 + 0.5 * e.r ** 3)); e.life = Math.min(e.life, e.age + 0.02); }
    }
  }

  /** Water thrown at the lens (a puddle): how much, 0 .. 1; x: from which side, -1 .. 1. */
  splash(much: number, x = 0) {
    if (this.inCar || !this.enabled) return;
    const W = this.aspect, cx = W * (0.5 + 0.34 * x + 0.12 * (Math.random() - 0.5)), cy = 0.3 + 0.25 * Math.random();
    // a lump of it smashes on ..
    for (let k = 0; k < 3; k++) { const d = this.put(2, cx + (Math.random() - 0.5) * 0.03, cy + (Math.random() - 0.5) * 0.03, 30); if (!d) return; d.r *= 1.2 + 0.9 * much; d.peak = 0.75; d.life = 0.2 + 0.16 * Math.random(); d.hold = 99; }
    // .. and bursts: drops of all sizes fly out from it and stay where they stop
    for (let k = 0, n = Math.round(14 + 44 * much); k < n; k++) {
      const a = Math.random() * 2 * Math.PI, l = (0.07 + 0.42 * much) * (0.18 + 0.82 * Math.sqrt(Math.random())), d = this.put(Math.random() < 0.55 ? 0 : 1, cx, cy, 20);
      if (!d) return;
      d.ox = cx + Math.cos(a) * l * 0.12; d.oy = cy + Math.sin(a) * l * 0.12; d.tx = cx + Math.cos(a) * l * 1.25; d.ty = cy + Math.sin(a) * l; d.x = d.ox; d.y = d.oy; d.fly = 0; d.age = 0.05;
      if (d.hold < 90) { d.r *= 0.85 + 0.65 * Math.random(); d.hold *= 0.45; }
    }
  }

  /** vel: the car's velocity (world), rain: the rain's intensity (0 .. 1). */
  update(dt: number, camera: THREE.PerspectiveCamera, vel: THREE.Vector3, _speedKmh: number, forwardSpeed: number, rain: number) {
    this.aspect = camera.aspect;
    const m = camera.matrixWorld.elements, right = new THREE.Vector3(m[0], m[1], m[2]), up = new THREE.Vector3(m[4], m[5], m[6]), fwd = new THREE.Vector3(-m[8], -m[9], -m[10]);
    // where the car heads, in the picture: what lets go at speed runs away from there
    const t = 2 * Math.tan(0.5 * camera.fov * Math.PI / 180), ahead = Math.max(vel.dot(fwd), 4), k = 1 - Math.exp(-dt * 3);
    this.focus.x += (Math.min(0.15, Math.max(-0.15, vel.dot(right) / ahead / t)) - this.focus.x) * k; this.focus.y += (Math.min(0.15, Math.max(-0.15, vel.dot(up) / ahead / t)) - this.focus.y) * k;
    if (dt > 0) {
      if (this.haveVel) this.accel.lerp(vel.clone().sub(this.lastVel).divideScalar(dt).clampLength(0, 2.5 * 9.81), 1 - Math.exp(-dt / 0.12));
      this.lastVel.copy(vel); this.haveVel = true;
    }
    if (!Number.isFinite(this.accel.x + this.accel.y + this.accel.z + this.lastVel.x + this.lastVel.y + this.lastVel.z)) { this.accel.set(0, 0, 0); this.haveVel = false; }
    if (!Number.isFinite(this.focus.x + this.focus.y)) this.focus.set(0, 0);
    this.step(Math.min(dt, 0.1), clamp01(rain), Math.abs(forwardSpeed), -this.accel.dot(right) / 9.81, -this.accel.dot(up) / 9.81, false);
  }

  private camQ = new THREE.Quaternion(); private camP = new THREE.Vector3(); private haveCam = false;
  private turnRate = new THREE.Vector2();
  /** A replay's or the television cameras' view: the lens is the camera's, so the car has no say. Only its
   *  turning moves the water (against the turn); its travel does not count, since most of these cameras follow the car. */
  updateOwn(dt: number, camera: THREE.PerspectiveCamera, rain: number) {
    const q = camera.getWorldQuaternion(new THREE.Quaternion()), p = camera.getWorldPosition(new THREE.Vector3());
    const cut = !this.haveCam || p.distanceTo(this.camP) > 12 || q.angleTo(this.camQ) > 0.6;   // the first frame, a cut to another camera
    if (cut) this.turnRate.set(0, 0);
    else if (dt > 0) {
      const d = this.camQ.clone().invert().multiply(q), s = d.w < 0 ? -2 : 2, k = 1 - Math.exp(-dt / 0.12);
      this.turnRate.x += ((-d.y * s) / dt - this.turnRate.x) * k;   // + to the right (rad/s)
      this.turnRate.y += ((d.x * s) / dt - this.turnRate.y) * k;    // + upwards
    }
    this.camQ.copy(q); this.camP.copy(p); this.haveCam = true; this.haveVel = false; this.accel.set(0, 0, 0); this.focus.set(0, 0);
    this.aspect = camera.aspect;
    // the water stays behind the turning lens, about 0.9 g at a radian a second
    const lag = (v: number) => -Math.max(-1.6, Math.min(1.6, v * 0.9));
    this.step(Math.min(dt, 0.1), clamp01(rain), 0, lag(this.turnRate.x), lag(this.turnRate.y), true);
  }
  /** Leaves updateOwn: the next one starts afresh. */
  own(on: boolean) { if (!on && this.haveCam) { this.haveCam = false; this.haveVel = false; this.accel.set(0, 0, 0); } }

  // ------------------------------------------------------------------ drawing

  /** Draws the drops for a w x h frame (before the grade pipeline renders). */
  render(renderer: THREE.WebGPURenderer, _w: number, _h: number) {
    const has = this.enabled && !this.inCar && this.hasFrame && this.drops.length > 0;
    this.active.value = has ? 1 : 0;
    if (!has && !(this.warm && this.hasFrame)) return;
    const P = this.place.array as Float32Array, Q = this.way.array as Float32Array, W = this.aspect;
    const pull = Math.min(1, Math.max(0, this.lean.length() - 0.1) / 1.1), flip = this.lean.x < 0 ? -1 : 1, gl = Math.max(1e-4, this.lean.length()), turn = Math.min(1, pull * 4);
    let ax = 1 - turn + turn * this.lean.x * flip / gl, ay = turn * this.lean.y * flip / gl; { const l = Math.hypot(ax, ay) || 1; ax /= l; ay /= l; }
    this.drops.forEach((d, i) => {
      const v = Math.hypot(d.vx, d.vy), off = d.going || d.fly < 1, big = Math.min(1, d.r / (0.0125 * U));
      // on its way it is drawn out by its speed; standing, by the car's g
      const long = off ? 1 + Math.min(d.going ? 1.5 : 2.2, 4.6 * v / U) : 1.13 + 0.85 * pull * big, ux = off && v > 1e-4 ? d.vx / v : ax, uy = off && v > 1e-4 ? d.vy / v : ay;
      // there at once, then even for a while, then fading
      const t = d.age / d.life, a = Math.min(1, 0.35 + d.age / 0.06) * (t < 0.42 ? 1 : Math.max(0, 1 - (t - 0.42) / 0.58)), hang = off ? 0 : 0.6 * pull * big * d.r / gl;
      P[4 * i] = d.x + this.lean.x * hang; P[4 * i + 1] = d.y + this.lean.y * hang; P[4 * i + 2] = d.r * long; P[4 * i + 3] = d.r * (off ? 1 / Math.sqrt(long) + 0.12 : 0.89 / Math.sqrt(long / 1.13));
      Q[4 * i] = ux; Q[4 * i + 1] = uy; Q[4 * i + 2] = d.peak * a; Q[4 * i + 3] = d.seed;
    });
    for (const b of [this.place, this.way]) { b.clearUpdateRanges(); b.addUpdateRange(0, this.drops.length * 4); b.needsUpdate = true; }
    this.geo.instanceCount = this.drops.length;
    const wide = Math.min(1600, Math.max(64, Math.round(ROWS * W)));
    if (this.rt.width !== wide) this.rt.setSize(wide, ROWS);
    this.cam.right = W; this.cam.updateProjectionMatrix(); this.W.value = W;
    const prev = renderer.getRenderTarget(), cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
    renderer.setClearColor(0x000000, 0);
    renderer.setRenderTarget(this.gathered); renderer.clear(); renderer.render(this.gatherScene, this.flat);
    renderer.setRenderTarget(this.rt); renderer.clear(); renderer.render(this.scene, this.cam);
    renderer.setRenderTarget(prev); renderer.setClearColor(cc, ca);
  }

  /** This pixel's printed colour in, with the drops over it out (linear display colour both). */
  composite(seen: any): any {
    return Fn(() => {
      const c: any = v3(seen).toVar();
      If(this.active.greaterThan(0.5), () => { const d: any = (texture as any)(this.rt.texture, screenUV).level(0).toVar(); c.assign(c.mul(f(1).sub(d.w)).add(d.xyz)); });
      return c;
    })();
  }

  /** Screenshots: a minute's worth of drops on the lens at once. */
  prefill() { for (let i = 0; i < 90; i++) for (const k of i % 12 ? [0, 1] : [0, 1, 2]) { const d = this.put(k, Math.random() * this.aspect, Math.random(), 25); if (d) d.age = d.life * 0.6 * Math.random(); } }
  clear() { this.drops.length = 0; this.carry = [0, 0, 0]; }
  get primitives() { return this.drops.length; }
}
