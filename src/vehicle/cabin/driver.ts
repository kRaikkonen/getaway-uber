// The driver: gloved hands and arms (public/driver), seen from the driver's seat only. Both hands hold the steering wheel at a quarter to three and stay there up to about a right angle of
// turn. Beyond it they go hand over hand: the one that has been pulled down lets go, crosses over the other arm and takes
// the rim on the far side, then the other comes round to its place again, and back the same way; near straight ahead each
// returns to nine and three. The rim is a closed spline
// measured from the car's own wheel (tools/build_rim.py): a hand's place and direction are the curve's, so it holds the rim
// wherever it takes it, flat bottom or not. The hand may roll about the rim, and the wrist bend, towards the forearm;
// forearm and upper arm follow by two-bone inverse kinematics from the shoulder.

import * as THREE from 'three/webgpu';
import { attribute, dot, float, mix, normalGeometry, normalize, positionGeometry, smoothstep, transformNormalToView, uniform, vec3, vec4 } from 'three/tsl';
import type { LoadedCar } from './carModel';

interface MeshJson { off: number; vc: number; ic: number; len?: number; wrist?: number[] }
type Arms = Record<'hand' | 'fore' | 'upper', { geo: THREE.BufferGeometry; j: MeshJson }>;
let arms: Promise<Arms> | null = null;
let material: THREE.MeshStandardNodeMaterial | null = null;

function loadArms(): Promise<Arms> {
  return arms ??= (async () => {
    const [j, bin] = await Promise.all([
      fetch('/driver/arms.json').then((r) => r.json() as Promise<Record<string, MeshJson>>),
      fetch('/driver/arms.bin').then((r) => r.arrayBuffer())]);
    const out: any = {};
    for (const k in j) {
      const m = j[k], g = new THREE.BufferGeometry(), n = m.vc;
      g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(bin, m.off, n * 3), 3));
      g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(bin, m.off + n * 12, n * 3), 3));
      g.setAttribute('glove', new THREE.BufferAttribute(new Uint8Array(bin, m.off + n * 24, n * 4), 4, true));
      g.setIndex(new THREE.BufferAttribute(new Uint32Array(bin, m.off + n * 28, m.ic), 1));
      for (const a of [g.index!, ...Object.values(g.attributes)]) (a as any).keepArray = true;   // shared by every car's driver (render/freeUploaded)
      out[k] = { geo: g, j: m };
    }
    return out as Arms;
  })().catch((e) => { arms = null; throw e; });
}

const CUFF = new THREE.Vector3(-0.005, 0.004, 0.048).normalize();   // tools/build_driver.py: the cuff's axis at the wrist

/** bend: a hand's glove, whose cuff turns about the wrist into the forearm's direction (hand space). */
function cloth(bend?: { m: any; wrist: THREE.Vector3 }) {
  const m = new THREE.MeshStandardNodeMaterial();
  m.name = 'DriverCloth';
  const c: any = attribute('glove', 'vec4');
  m.colorNode = vec3(c.x.mul(c.x), c.y.mul(c.y), c.z.mul(c.z)) as any;
  m.aoNode = c.w; m.roughnessNode = float(0.82); m.metalnessNode = float(0);
  if (bend) {
    const W: any = vec3(bend.wrist.x, bend.wrist.y, bend.wrist.z), P: any = (positionGeometry as any).sub(W), N: any = normalGeometry;
    const w: any = smoothstep(-0.03, 0.016, (dot as any)(P, vec3(CUFF.x, CUFF.y, CUFF.z)));
    m.positionNode = W.add((mix as any)(P, bend.m.mul(vec4(P, 0)).xyz, w));
    m.normalNode = transformNormalToView(normalize((mix as any)(N, bend.m.mul(vec4(N, 0)).xyz, w)) as any).toVarying() as any;
  }
  return m;
}

const RIM = 0.0165;                       // the rim's section the hand was modelled round
const D2R = Math.PI / 180;
const HOLD_IN = 98 * D2R, HOLD_OUT = 112 * D2R;   // how far a hand goes with the rim: the one pulled down, the one pushed over the top
const SLIP = 40 * D2R;                    // so far beyond that the rim slips through it (the other is still on its way)
const CROSS = 128 * D2R;                  // the pulling hand's new grip: this far back against the turn, over the other arm
const REGRIP_S = 0.26;
const UPPER = 0.305, FORE = 0.27;

interface Hand {
  side: -1 | 1; home: number; grip: number; move: number; from: number; to: number; high: number; back: boolean;
  bend: any; hand: THREE.Mesh; fore: THREE.Mesh; upper: THREE.Mesh;
}

const _m = new THREE.Matrix4(), _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3();

export class Driver {
  readonly root = new THREE.Group();
  private hands: Hand[] = [];
  private c = new THREE.Vector3(); private X = new THREE.Vector3(); private Y = new THREE.Vector3(); private A = new THREE.Vector3();
  /** The rim's centre line in the wheel's own frame (x right, y up the wheel, z towards the driver), a point every 5 degrees
   *  from the right anticlockwise, and its half thickness against the one the hand was modelled round. */
  private rim!: THREE.CatmullRomCurve3; private grow = 1;
  private wrist = new THREE.Vector3();
  private seen = false;
  private last = 0; private dir = 0;
  private constructor() { this.root.name = 'Driver'; this.root.visible = false; }

  static async load(car: LoadedCar): Promise<Driver> {
    const d = new Driver(), steer = car.steer;
    if (!steer) return d;
    const a = await loadArms();
    material ??= cloth();
    d.c.set(steer.centre[0], steer.centre[1], -steer.centre[2]);
    d.A.set(steer.axis[0], steer.axis[1], -steer.axis[2]).normalize();
    d.X.set(0, 1, 0).cross(d.A).normalize(); d.Y.crossVectors(d.A, d.X);
    const rim = steer.rim ?? Array.from({ length: 24 }, () => [steer.radius - RIM, 0, RIM]), n = rim.length;
    d.rim = new THREE.CatmullRomCurve3(rim.map(([r, a], i) => new THREE.Vector3(Math.cos((i / n) * 2 * Math.PI) * r, Math.sin((i / n) * 2 * Math.PI) * r, a)), true);
    d.grow = Math.min(1.08, Math.max(0.9, rim.reduce((q, x) => q + x[2], 0) / n / RIM));
    d.wrist.fromArray(a.hand.j.wrist!);
    for (const side of [-1, 1] as const) {
      const bend = uniform(new THREE.Matrix4());
      const mk = (k: keyof Arms) => {
        const m = new THREE.Mesh(a[k].geo, k === 'hand' ? cloth({ m: bend, wrist: d.wrist }) : material!);
        m.matrixAutoUpdate = false; m.frustumCulled = false; m.receiveShadow = true; m.castShadow = false;
        d.root.add(m);
        return m;
      };
      const home = (side < 0 ? 180 : 0) * D2R;
      d.hands.push({ side, home, grip: home, move: -1, from: 0, to: home, high: 0, back: false, bend, hand: mk('hand'), fore: mk('fore'), upper: mk('upper') });
    }
    return d;
  }

  /** wheel: the steering wheel's angle (radians, + clockwise); eye: the driver's eye in the car frame. */
  update(dt: number, wheel: number, eye: THREE.Vector3, inside: boolean) {
    this.root.visible = inside && this.hands.length > 0;
    if (!this.root.visible) { this.seen = false; return; }
    if (!this.seen) { this.seen = true; for (const h of this.hands) { h.move = -1; h.grip = h.home + Math.min(HOLD_IN, Math.max(-HOLD_IN, -wheel)) + wheel; } this.last = wheel; this.dir = 0; }
    const phi = -wheel;
    // which way the wheel is going (+ anticlockwise, as the angles here), held over small corrections
    const rate = dt > 0 ? (this.last - wheel) / dt : 0; this.last = wheel;
    if (Math.abs(rate) > 0.5) this.dir = Math.sign(rate);
    for (const h of this.hands) {
      let th = h.grip + phi, lift = 0;
      const off = th - h.home, other = this.hands[h.side < 0 ? 1 : 0], free = h.move < 0 && other.move < 0;
      // turning left the left hand pulls down and the right one pushes over the top; the other way round to the right
      const pulls = this.dir * h.side < 0, along = off * this.dir;
      if (free && along > (pulls ? HOLD_IN : HOLD_OUT)) {
        h.move = 0; h.from = th; h.high = pulls ? 1.9 : 1; h.back = false;
        h.to = h.home - this.dir * (pulls ? CROSS : 8 * D2R);
        // the wheel nearly back where it belongs: no crossing, home
        if (phi * this.dir < 0.6) h.back = true;
      } else if (free && Math.abs(phi) < 40 * D2R && Math.abs(off - phi) > (Math.abs(phi) < 12 * D2R ? 6 : 25) * D2R) { h.move = 0; h.from = th; h.high = 1; h.back = true; }
      if (h.move >= 0) {
        h.move += dt / REGRIP_S;
        if (h.back) h.to = h.home + phi;   // to its own place on the rim, wherever that is by now
        const t = Math.min(1, h.move), s = t * t * (3 - 2 * t);
        th = h.from + (h.to - h.from) * s;
        lift = Math.sin(Math.PI * t) * h.high;
        h.grip = th - phi;
        if (h.move >= 1) h.move = -1;
      } else {
        const lim = (pulls ? HOLD_IN : HOLD_OUT) + SLIP;
        if (along > lim) { th = h.home + this.dir * lim; h.grip = th - phi; }
      }
      this.pose(h, th, phi, lift, eye);
    }
  }

  private pose(h: Hand, th: number, phi: number, lift: number, eye: THREE.Vector3) {
    // the grip on the wheel itself, turned with it into the car's frame
    const u = ((((th - phi) / (2 * Math.PI)) % 1) + 1) % 1, cs = Math.cos(phi), sn = Math.sin(phi);
    const toCar = (v: THREE.Vector3) => new THREE.Vector3().addScaledVector(this.X, v.x * cs - v.y * sn).addScaledVector(this.Y, v.x * sn + v.y * cs).addScaledVector(this.A, v.z);
    const p = toCar(this.rim.getPoint(u)).add(this.c), T = toCar(this.rim.getTangent(u)).normalize();
    const out = new THREE.Vector3().crossVectors(T, this.A).normalize(), face = new THREE.Vector3().crossVectors(out, T);
    p.addScaledVector(out, 0.03 * lift).addScaledVector(this.A, 0.045 * lift);
    const along = T.clone().multiplyScalar(h.side), g = this.grow;
    const wrist = new THREE.Vector3(), sh = new THREE.Vector3(), elbow = new THREE.Vector3();
    // the elbow swings out as the hand goes up the wheel
    const up = Math.max(0, Math.sin(th));
    for (let pass = 0; ; pass++) {
      h.hand.matrix.makeBasis(_x.copy(along).multiplyScalar(g), _y.copy(out).multiplyScalar(g), _z.copy(face).multiplyScalar(g)).setPosition(p);
      wrist.copy(this.wrist).applyMatrix4(h.hand.matrix);
      // the shoulder, brought forward if the arm is too short
      sh.set(eye.x + h.side * 0.2, eye.y - 0.29, eye.z + 0.03);
      const d = wrist.clone().sub(sh), max = UPPER + FORE - 0.012;
      let len = d.length();
      if (len > max) { sh.addScaledVector(d, (len - max) / len); len = max; }
      const dir = wrist.clone().sub(sh).normalize();
      const a = Math.min(1, Math.max(-1, (UPPER * UPPER + len * len - FORE * FORE) / (2 * UPPER * len)));
      const pole = new THREE.Vector3(h.side * (0.55 + 1.1 * up), -1 + 0.35 * up, 0.05);
      pole.addScaledVector(dir, -pole.dot(dir)).normalize();
      elbow.copy(sh).addScaledVector(dir, UPPER * a).addScaledVector(pole, UPPER * Math.sqrt(1 - a * a));
      if (pass) break;
      // the fist rolls about the rim (it stays closed round it) to spare the wrist
      const cuff = new THREE.Vector3().addScaledVector(along, CUFF.x).addScaledVector(out, CUFF.y).addScaledVector(face, CUFF.z), arm = elbow.clone().sub(wrist);
      cuff.addScaledVector(T, -cuff.dot(T)); arm.addScaledVector(T, -arm.dot(T));
      const roll = Math.min(0.6, Math.max(-0.45, 0.75 * Math.atan2(T.dot(cuff.clone().cross(arm)), cuff.dot(arm))));
      out.applyAxisAngle(T, roll); face.applyAxisAngle(T, roll);
    }
    const d2 = elbow.clone().sub(wrist).transformDirection(_m.copy(h.hand.matrix).invert());   // in hand space
    const ang = CUFF.angleTo(d2), ax = new THREE.Vector3().crossVectors(CUFF, d2);
    if (ax.lengthSq() > 1e-8) (h.bend.value as THREE.Matrix4).makeRotationAxis(ax.normalize(), Math.min(ang, 1.5)); else (h.bend.value as THREE.Matrix4).identity();
    bone(h.upper, sh, elbow, h.side, UPPER / 0.29); bone(h.fore, elbow, wrist, h.side, (FORE - 0.022) / 0.25);   // ends inside the cuff
  }
}

/** A limb's mesh (+z along it, +y its outer side) from a to b. */
function bone(m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3, side: number, stretch: number) {
  const z = b.clone().sub(a).normalize();
  const y = new THREE.Vector3(side * 0.6, 1, 0); y.addScaledVector(z, -y.dot(z)).normalize();
  m.matrix.copy(_m.makeBasis(new THREE.Vector3().crossVectors(y, z), y, z.multiplyScalar(stretch))).setPosition(a);
}

/** The steering wheel's shown angle: the road wheels' angle times a quick rack's ratio, at a speed hands could follow. */
export class SteeringWheel {
  angle = 0;
  private static RATIO = 9; private static MAX_RATE = 900 * D2R;
  update(dt: number, steerDeg: number) {
    const want = steerDeg * D2R * SteeringWheel.RATIO;
    if (!Number.isFinite(want)) return this.angle;
    const step = (want - this.angle) * (1 - Math.exp(-dt / 0.045)), lim = SteeringWheel.MAX_RATE * dt;
    this.angle += Math.min(lim, Math.max(-lim, step));
    return this.angle;
  }
}
