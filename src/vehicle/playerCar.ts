// The player's car: a rigid body on four ray-cast wheels (from the rally game, 500 Hz), rebuilt for chases through a city.
// The tyres do the driving; on top sits a driver's helper that knows two things a keyboard cannot: how much lock the tyres can use at
// this speed, and what slide the player is asking for. It steers into a slide, holds its angle while steering and throttle ask for it,
// lets the car catch itself when they do not, and never lets it spin past the point of no return.
// Plain numbers, no three: runs in Node. World axes as in core/types; body axes +x right, +y up, -z ahead.
import type { CarBody, CarModel, CarRole, CityQuery, Controls, Ground, PlayerVehicle, V3, VehicleMods } from '../core/types.ts';
import { CHARACTER, type Character, type Figures, figures } from './carSpecs.ts';
import { Drivetrain } from './drivetrain.ts';

const G = 9.81, D2R = Math.PI / 180, SUB = 1 / 500, AIR_G = 1.28;
/** Tyres. BITE: how steeply the force builds from nothing (1.5 limp .. 3 nervous), with a round top; the slip angles of the top, front and rear, deg: the rear
 *  gets there first, so the tail settles early and stays put; the rear's grip against the front's. */
const BITE = 2.4, FRONT_TOP = 7.5, REAR_TOP = 6, REAR_GRIP = 1.1;
/** Tyre forces act this far above the road (m), the more grip the higher: the car leans, dives and squats, but no kerb trips it and no wheel leaves the road in a bend. */
const LEVER = 0.14, MORE_LEVER = 0.13;
/** The wheels follow the way the car really goes (as a self-centring rack does) by this share: the stick then asks for grip, not for an angle. */
const FOLLOW = 0.85;
const clamp = (v: number, a: number, b: number) => (v < a ? a : v > b ? b : v);
const smooth = (a: number, b: number, v: number) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
/** Share of the peak tyre force at a slip: up to the peak, then easing to a plateau. */
const tyre = (s: number, peak: number, fall: number, tail: number) => {
  s = Math.abs(s); if (s <= peak) { const t = s / peak; return (BITE * t) / (1 + (BITE - 2) * t + t * t); } if (s >= fall) return tail;
  const t = (s - peak) / (fall - peak); return 1 + (tail - 1) * t * t * (3 - 2 * t);
};
/** tyre() the other way round: the slip, as a share of the top's, that gives this share f of the force. */
const slipFor = (f: number) => { if (f < 1e-3) return f / BITE; f *= 0.985; const b = BITE - f * (BITE - 2); return (b - Math.sqrt(b * b - 4 * f * f)) / (2 * f); };
//              none asphalt gravel dirt grass pavement: grip of a car that minds loose ground fully; loose; rolling drag
const SURFACE = [1, 1, 0.74, 0.7, 0.6, 1], LOOSE = [0, 0, 1, 1, 1, 0], DRAG = [0, 0, 0.012, 0.018, 0.028, 0];
const NEUTRAL: VehicleMods = { maxSpeedMult: 1, torqueMult: 1, gripMult: 1, steerBias: 0, brakeMult: 1, engineEnabled: true, nitroActive: false };

export class PlayerCar implements PlayerVehicle, CarBody {
  id = 1; role: CarRole = 'player'; model: CarModel = 'altima'; paint = 0x7d8891; livery = ''; rim = '';
  readonly pos: V3 = { x: 0, y: 0, z: 0 }; heading = 0; pitch = 0; roll = 0; readonly vel: V3 = { x: 0, y: 0, z: 0 }; yawRate = 0;
  hl = 2.2; hw = 0.88; hh = 0.7; mass = 1500; steer = 0; throttle = 0; brake = 0; handbrake = 0; wheelSpin = 0; slip = 0;
  headlights = false; siren = false; nitro = false; damage = 0; punctured = false;
  speed = 0; forwardSpeed = 0; rpm = 800; redline = 6500; gear = 1; airborne = false; reversing = false;
  // ---- for the views
  /** the body's rotation (quaternion); per wheel (FL FR RL RR): height over its rest place (m), turn (rad), tyre slip 0..1, on the ground, what it stands on */
  readonly rot = new Float64Array([0, 0, 0, 1]); readonly lift = new Float64Array(4); readonly spin = new Float64Array(4);
  readonly wheelSlip = new Float64Array(4); readonly down = new Uint8Array(4); readonly surface = new Uint8Array(4); readonly load = new Float64Array(4);
  readonly contact = new Float64Array(12); readonly normal = new Float64Array(12);
  /** front wheels, rad, + right; beta: the nose this far right of the path, rad; drift 0..1: sliding on purpose; landing: how hard it just came down, 0..1 */
  wheelAngle = 0; beta = 0; drift = 0; landing = 0;
  /** how often the engine cut out while pulling: the effects make a backfire of each */
  cuts = 0; private wasOn = true; readonly accel: V3 = { x: 0, y: 0, z: 0 };
  spec: Character;

  private f: Figures; private engine: Drivetrain; private drag = 0.4; private city: CityQuery;
  // rigid body: centre of mass, angular velocity (world), inertia (body axes), force and torque of the step
  private px = 0; private py = 0; private pz = 0; private wx = 0; private wy = 0; private wz = 0; private Ix = 1; private Iy = 1; private Iz = 1;
  private fx = 0; private fy = 0; private fz = 0; private tx = 0; private ty = 0; private tz = 0;
  private readonly ax = new Float64Array(4); private readonly az = new Float64Array(4); private ay = 0; private readonly comp = new Float64Array(4); private readonly omega = new Float64Array(4);
  /** share of the weight on the front axle at rest */ private share = 0.5; private rest = 0; private travel = 0.19; private spring = 45000; private damper = 5000; private rollF = 4000; private rollR = 3000;
  private readonly g: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 as any };
  private stick = 0; private shove = 0; private air = 0; private still = 0; private sinceHit = 1; private bendRate = 0; /** how far out the tail was asked, rad */ private angle = 0;
  // body axes in the world: right, up, forward
  private Rx = 1; private Ry = 0; private Rz = 0; private Ux = 0; private Uy = 1; private Uz = 0; private Fx = 0; private Fy = 0; private Fz = -1;

  constructor(city: CityQuery) { this.city = city; this.spec = CHARACTER.altima; this.f = figures('altima'); this.engine = new Drivetrain(this.f, 50); this.setModel('altima', this.paint, ''); }

  setModel(m: CarModel, paint: number, livery: string, rim = '') { this.rim = rim;
    const c = (this.spec = CHARACTER[m]), f = (this.f = figures(m)); this.model = m; this.paint = paint; this.livery = livery;
    this.mass = f.mass * c.mass; const W = f.size[0], H = f.size[1], L = f.size[2], k = this.mass / 12;
    this.Ix = k * (H * H + L * L) * 1.05; this.Iy = k * (W * W + L * L); this.Iz = k * (W * W + H * H) * 1.35; this.hl = L / 2; this.hw = W / 2; this.hh = H / 2;
    this.spring = f.spring * c.stiff * c.mass; this.damper = f.damper * Math.sqrt(c.stiff) * c.mass * 0.92; this.rollF = f.rollF * c.stiff * 1.3; this.rollR = f.rollR * c.stiff * 1.23;
    for (let i = 0; i < 4; i++) { const a = i < 2 ? f.front : f.rear; this.ax[i] = i & 1 ? a[0] : -a[0]; this.az[i] = a[1]; }
    this.share = (f.rear[1] - f.com[2]) / (f.rear[1] - f.front[1]); this.rest = (this.mass * G) / 4 / this.spring; this.ay = f.radius + this.travel - this.rest; const top = c.topKmh / 3.6; this.engine.set(f, top); this.redline = f.redline;
    // air drag that eats the pull just above the top speed, so the last tenth of it takes a while
    this.drag = Math.max(0.15, (this.engine.best(top) * c.power - 0.013 * this.mass * G) / (top * top) / 1.06);
    this.spin.fill(0); this.omega.fill(0); this.axes();
  }

  place(x: number, z: number, heading: number) {
    const g = this.city.ground(x, z, 1e4, this.g), c = this.f.com, h = -heading / 2; this.vel.x = this.vel.y = this.vel.z = 0; this.wx = this.wy = this.wz = 0;
    this.rot[0] = 0; this.rot[1] = Math.sin(h); this.rot[2] = 0; this.rot[3] = Math.cos(h); this.axes(); this.stand(g.nx, g.ny, g.nz);
    this.px = x + this.Ux * c[1] - this.Fx * c[2]; this.py = g.y + this.Uy * c[1] - this.Fy * c[2]; this.pz = z + this.Uz * c[1] - this.Fz * c[2];
    this.comp.fill(this.rest); this.omega.fill(0); this.wheelSlip.fill(0); this.engine.reset(); this.stick = this.shove = this.drift = this.beta = this.slip = this.air = this.landing = this.wheelAngle = this.bendRate = this.angle = 0; this.sinceHit = 1; this.reversing = false;
    for (let i = 0; i < 120; i++) this.sub(SUB, 0, 0, 1, 0, NEUTRAL); this.vel.x = this.vel.y = this.vel.z = 0; this.wx = this.wy = this.wz = 0; this.publish(0);
  }

  impulse(jx: number, jz: number, rx: number, rz: number) {
    const m = this.mass, j = Math.hypot(jx, jz) / m; this.vel.x += jx / m; this.vel.z += jz / m; this.wy -= clamp((rx * jz - rz * jx) / this.Iy, -4.5, 4.5);
    // the body answers: rolls and nods away from the blow, hops a little
    const jr = jx * this.Rx + jz * this.Rz, jf = jx * this.Fx + jz * this.Fz, dr = clamp((jr * 0.16) / this.Iz, -1.5, 1.5), dp = clamp((jf * 0.2) / this.Ix, -0.9, 0.9);
    this.wx += this.Fx * dr - this.Rx * dp; this.wy += this.Fy * dr - this.Ry * dp; this.wz += this.Fz * dr - this.Rz * dp; this.vel.y += Math.min(0.7, j * 0.09);
    if (j > 1.2) this.sinceHit = 0; this.yawRate = -this.wy;
  }
  push(dx: number, dz: number) { this.px += dx; this.pz += dz; this.pos.x += dx; this.pos.z += dz; }

  step(dt: number, c: Controls, mods: VehicleMods) {
    if (!(dt > 0)) return; dt = Math.min(dt, 0.1); const vx = this.vel.x, vy = this.vel.y, vz = this.vel.z, vf = this.forwardSpeed;
    let thr = clamp(c.throttle, 0, 1), brk = clamp(c.brake, 0, 1), rev = 0; const hand = clamp(c.handbrake, 0, 1);
    if (this.wasOn && !mods.engineEnabled && thr > 0.3 && this.rpm > 1500) this.cuts++; this.wasOn = mods.engineEnabled;
    // the brake held at a standstill is reverse; the throttle out of it is a brake first
    if (this.reversing) { if (vf > -1 && (brk < 0.05 || thr > 0.05)) this.reversing = false; }
    else if (brk > 0.05 && thr < 0.1 && vf < 0.7 && hand < 0.5) { this.still += dt; if (this.still > 0.05) this.reversing = true; } else this.still = 0;
    if (this.reversing) { rev = thr > 0.05 ? 0 : mods.engineEnabled ? brk : 0; brk = thr; thr = 0; }
    this.throttle = this.reversing ? rev : thr; this.brake = brk; this.handbrake = hand; this.nitro = mods.nitroActive && mods.engineEnabled;
    // the stick: only the corners taken off, each device has shaped its own already
    const want = clamp(c.steer + mods.steerBias, -1, 1), rate = (Math.abs(want) < Math.abs(this.stick) || want * this.stick < 0 ? 24 : 16) / (1 + this.speed / 110);
    const n = Math.max(1, Math.ceil(dt / SUB - 1e-6)), h = dt / n, r = rate * h;
    for (let i = 0; i < n; i++) { this.stick += clamp(want - this.stick, -r, r); this.sub(h, thr, brk, hand, rev, mods); }
    if (!this.sane()) this.rescue();
    const k = 1 / dt; this.accel.x = (this.vel.x - vx) * k; this.accel.y = (this.vel.y - vy) * k; this.accel.z = (this.vel.z - vz) * k; this.publish(dt);
  }

  private sub(h: number, thr: number, brk: number, hand: number, rev: number, mods: VehicleMods) {
    const f = this.f, spec = this.spec, m = this.mass, v = this.vel, R = f.radius, city = this.city; this.axes();
    const Rx = this.Rx, Ry = this.Ry, Rz = this.Rz, Ux = this.Ux, Uy = this.Uy, Uz = this.Uz, Fx = this.Fx, Fy = this.Fy, Fz = this.Fz;
    this.fx = this.fz = 0; this.fy = -m * G * (this.air > 0.08 ? AIR_G : 1); this.tx = this.ty = this.tz = 0;
    const vf = v.x * Fx + v.y * Fy + v.z * Fz, vr = v.x * Rx + v.y * Ry + v.z * Rz, sp = Math.hypot(v.x, v.z), av = Math.abs(vf);
    const beta = sp > 1.5 ? Math.atan2(-vr, Math.max(av, 0.5)) * (vf < 0 ? -1 : 1) : 0; this.beta = beta; this.sinceHit += h;

    // ---- wheels on the ground: springs, dampers, bump stops, roll bars
    let downs = 0, gnx = 0, gny = 0, gnz = 0, grip = 0, loose = 0, soft = 0; const L = this.travel + R, cy = f.com[1], cz = f.com[2];
    for (let i = 0; i < 4; i++) {
      const x = this.ax[i], y = this.ay - cy, z = cz - this.az[i], wx = this.px + Rx * x + Ux * y + Fx * z, wy = this.py + Ry * x + Uy * y + Fy * z, wz = this.pz + Rz * x + Uz * y + Fz * z, prev = this.comp[i];
      this.comp[i] = 0; this.down[i] = 0; this.load[i] = 0; if (Uy < 0.2) continue;
      const reach = L - this.rest, g = city.ground(wx - Ux * reach, wz - Uz * reach, wy, this.g), d = (wy - g.y) / Uy; if (d > L || d < -0.8) continue;
      const c = Math.min(L - d, this.travel + 0.12), rate = clamp((c - prev) / h, -6, 6); this.comp[i] = c; this.down[i] = 1; downs++; const s = g.surface as number; this.surface[i] = s;
      // (after a jump the springs come back slowly, and the bump stops keep most of what they took: it lands once)
      let l = this.spring * c + this.damper * (rate > 0 ? 0.85 : 1.15 + 1.2 * this.landing) * rate; if (c > this.travel) l += this.spring * 9 * (c - this.travel) * (rate > 0 ? 1 : 0.4); this.load[i] = Math.max(0, l);
      const o = 3 * i; this.contact[o] = wx - Ux * d; this.contact[o + 1] = wy - Uy * d; this.contact[o + 2] = wz - Uz * d; this.normal[o] = g.nx; this.normal[o + 1] = g.ny; this.normal[o + 2] = g.nz; gnx += g.nx; gny += g.ny; gnz += g.nz;
      grip += LOOSE[s] ? SURFACE[s] + (1 - SURFACE[s]) * clamp((spec.loose - 0.6) / 0.4, 0, 1) * 0.8 : 1; loose += LOOSE[s]; soft += DRAG[s] * (1.4 - spec.loose);
    }
    for (let a = 0; a < 4; a += 2) { const d = ((this.comp[a] - this.comp[a + 1]) / this.travel) * (a ? this.rollR : this.rollF); if (this.down[a]) this.load[a] = Math.max(0, this.load[a] + d); if (this.down[a + 1]) this.load[a + 1] = Math.max(0, this.load[a + 1] - d); }
    if (downs) { grip /= downs; loose /= downs; soft /= downs; const l = Math.hypot(gnx, gny, gnz); gnx /= l; gny /= l; gnz /= l; if (this.air > 0.25) this.landing = clamp(-v.y / 9, 0.15, 1); this.air = 0; } else { this.air += h; grip = 1; gny = 1; }
    this.landing = Math.max(0, this.landing - h * 2.5); const mu = 1.2 * spec.grip * grip * mods.gripMult, on = downs / 4, lever = LEVER + MORE_LEVER * clamp(mu - 1.3, 0, 1);

    // ---- what the player asks for: grip or a slide
    const steer = this.stick, turning = Math.abs(steer), away = Math.abs(beta), into = beta * steer > 0;                                     // into: steering the way the nose already points
    // (keys know no half throttle: power alone never starts a slide on tarmac, it only keeps one going that the handbrake or loose ground began)
    const power = spec.tail * smooth(0.55, 1, thr) * smooth(5, 11, sp) * turning * (1 + 0.8 * loose) * Math.max(0.35 * loose, smooth(0.15, 0.4, this.drift));
    let ask = Math.max(hand * smooth(4, 8, sp) * (0.35 + 0.65 * turning), power * 0.8, (Math.abs(beta) > 11 * D2R && (into || turning < 0.25) && thr > 0.35 ? 0.75 : 0) * smooth(6, 10, sp)); if (vf < 0) ask = 0;
    if (away > 5 * D2R && turning < 0.3 && this.drift > 0.2 && vf > 0) ask = Math.max(ask, 0.7);      // still coming round: not over yet
    this.drift += clamp(ask - this.drift, -h * (turning < 0.2 || !into ? 3.4 : 1.6), h * 9); const D = this.drift;

    // ---- steering. In a slide: as much lock as the tyres can use here, and the wheels follow the road. In grip the stick asks for a share of the front
    // tyres' force: half of it is half the force at any speed, all of it is the top of the curve and not a degree more, whatever the nose does meanwhile.
    // (backwards the steered wheels follow the others: full lock stays inside the grip, or the nose swings round)
    const need = Math.atan((2.75 * mu * G) / Math.max(sp * sp, 1)), lock = Math.min(33 * D2R, vf > 0 ? need + (7.5 + 3 * loose) * D2R : Math.atan((2.2 * mu * G) / Math.max(sp * sp, 1))), counter = clamp(beta, -0.85, 0.85) * smooth(4 * D2R, 12 * D2R, away) * smooth(3, 7, sp) * (vf > 0 ? 1 : 0);
    let aim = steer * lock * (1 - 0.35 * D) - counter * (0.75 + 0.2 * D); const gripping = vf > 0 ? 1 - smooth(0.1, 0.45, D) : 0, yaw = -(this.wx * Ux + this.wy * Uy + this.wz * Uz);
    if (gripping > 0) {
      const bend = Math.min(36 * D2R, need) * steer, held = smooth(0, 0.3, turning), way = Math.atan2(vr + yaw * (cz - this.az[0]), Math.max(vf, 3.2));   // way: where the front axle is really going
      aim += (bend + Math.sign(steer) * slipFor(turning) * (FRONT_TOP + 5 * loose) * D2R + FOLLOW * smooth(6, 16, sp) * held * (way - bend) - 0.75 * counter * (1 - held) - aim) * gripping;
    }
    const target = clamp(aim, -38 * D2R, 38 * D2R), sr = 7.5 * h; this.wheelAngle += clamp(target - this.wheelAngle, -sr, sr);

    // ---- drive and brakes
    this.shove += clamp((this.nitro ? 1 : 0) - this.shove, -h * 3, h * 7); const nit = this.shove, stretch = Math.max(0.2, mods.maxSpeedMult) * (1 + 0.12 * nit), top = (spec.topKmh / 3.6) * stretch; let drive = 0;
    if (this.reversing) { this.engine.reverse(vf, rev, h); drive = -m * 4.6 * rev * smooth(-13, -9, vf); }
    else drive = this.engine.step(vf / stretch, thr, h, mods.engineEnabled) * spec.power * mods.torqueMult * clamp((top - vf) / 0.6, 0, 1) + nit * m * 4.3 * clamp((top - vf) / 6, 0, 1);   // nitro: a shove in the back, whatever the gear
    const coast = thr < 0.03 && !this.reversing ? m * (0.6 + 0.016 * av) : 0, Iw = 1.55, maxBrake = m * G * 1.8 * mods.brakeMult * R; let worst = 0;
    for (let i = 0; i < 4; i++) {
      const front = i < 2, o = 3 * i, share = (front ? spec.front : 1 - spec.front) / 2, motor = drive * share * R * (front ? 1 : 1 - hand); let brake = maxBrake * brk * (front ? 0.31 : 0.19) + coast * share * R; if (!front) brake += hand * m * 3.4 * R;
      if (!this.down[i]) { let w = this.omega[i] + (motor / Iw) * h; const b = (brake / Iw) * h; w = Math.abs(w) <= b ? 0 : w - Math.sign(w) * b; this.omega[i] = clamp(w, -90, (top * 1.25) / R); this.wheelSlip[i] *= 1 - 4 * h; continue; }
      const nx = this.normal[o], ny = this.normal[o + 1], nz = this.normal[o + 2], a = front ? this.wheelAngle : 0, ca = Math.cos(a), sa = Math.sin(a);
      let hx = Fx * ca + Rx * sa, hy = Fy * ca + Ry * sa, hz = Fz * ca + Rz * sa, d = hx * nx + hy * ny + hz * nz; hx -= d * nx; hy -= d * ny; hz -= d * nz; d = 1 / Math.hypot(hx, hy, hz); hx *= d; hy *= d; hz *= d;
      const sx = hy * nz - hz * ny, sy = hz * nx - hx * nz, sz = hx * ny - hy * nx;                                   // to the wheel's right
      const rx = this.contact[o] - this.px, ry = this.contact[o + 1] - this.py, rz = this.contact[o + 2] - this.pz, ux = v.x + this.wy * rz - this.wz * ry, uy = v.y + this.wz * rx - this.wx * rz, uz = v.z + this.wx * ry - this.wy * rx;
      const vl = ux * hx + uy * hy + uz * hz, vs = ux * sx + uy * sy + uz * sz, den = Math.max(Math.abs(vl), 3.2), load = this.load[i];
      const Y = mu * (front ? 1 : REAR_GRIP * (1 - hand * 0.42) * (1 - 0.2 * D)) * load, X = mu * 1.06 * (brk > 0 ? Math.min(1.25, 0.6 + 0.4 * mods.brakeMult) : 1) * load;
      // a key is all or nothing, so the car keeps the driven tyres at their best: tails that like to step out may spin off the line and in a slide, and
      // everybody a little on loose ground; what spins otherwise is caught. ABS holds the peak
      const spun = front ? 0 : spec.tail * thr * Math.max(D, 1 - smooth(5, 11, sp)), tcs = X * (0.97 + 0.46 * spun) * (0.9 + 0.35 * loose) * (1 - 0.6 * smooth(0.16, 0.4, (this.omega[i] * R - vl) / den) * (1 - spun) * (1 - loose)) * R, drv = clamp(motor, -tcs, tcs); if (hand < 0.1 || front) brake = Math.min(brake, X * 0.97 * R);
      const sl = Math.atan2(vs, den), peak = ((front ? FRONT_TOP : REAR_TOP) + 5 * loose) * D2R; let fy = -Math.sign(sl) * tyre(sl, peak, 30 * D2R, 0.88) * Y, fx = 0; const hh = h / 4; let w = this.omega[i];
      for (let q = 0; q < 4; q++) { const s = (w * R - vl) / den, e = Math.sign(s) * tyre(s, 0.13, 0.55, 0.8) * X; w += ((drv - e * R) / Iw) * hh; const b = (brake / Iw) * hh; w = Math.abs(w) <= b ? 0 : w - Math.sign(w) * b; fx += e / 4; }
      this.omega[i] = w = Math.min(w, (Math.max(vl, 0) + 9) / R); const e = Math.hypot(fx / (X || 1), fy / (Y || 1)); if (e > 1) { fx /= e; fy /= e; }
      // heard and seen: a tyre begins to sing just short of its best, and smokes past it; one that hardly touches the road does neither
      const gone = clamp(Math.max((0.45 * smooth(0.55, 1.05, Math.abs(sl) / peak) + Math.max(0, Math.abs(sl) - peak) / (20 * D2R)) * smooth(0.8, 2.5, Math.abs(vs)), (Math.abs(w * R - vl) - 2.2) / 8, brake > 0 && w === 0 && Math.abs(vl) > 2 ? 1 : 0) * smooth(0.05, 0.3, (4 * load) / (m * G)), 0, 1); this.wheelSlip[i] += (gone - this.wheelSlip[i]) * Math.min(1, h * 14); worst = Math.max(worst, this.wheelSlip[i]);
      // applied above the contact: the body leans, kerbs do not trip it
      const X3 = (nx * 0.35 + Ux * 0.65) * load + hx * fx + sx * fy, Y3 = (ny * 0.35 + Uy * 0.65) * load + hy * fx + sy * fy, Z3 = (nz * 0.35 + Uz * 0.65) * load + hz * fx + sz * fy, bx = rx + Ux * lever, by = ry + Uy * lever, bz = rz + Uz * lever;
      this.fx += X3; this.fy += Y3; this.fz += Z3; this.tx += by * Z3 - bz * Y3; this.ty += bz * X3 - bx * Z3; this.tz += bx * Y3 - by * X3;
    }
    this.slip += (worst - this.slip) * Math.min(1, h * 12);

    // ---- the helper (with wheels on the ground)
    if (on > 0.4 && sp > 2) {
      const w = yaw, turnMax = (mu * G) / Math.max(sp, 6); let to: number, k: number;   // yaw rates, + right
      if (D > 0.12) {
        // the slide the player wants: more lock, more angle; no lock: straighten up; the other lock: straighten up now, and past the middle a slide the other way.
        // The nose leads the path by it.
        // The handbrake says how far: the longer it is held, the wider; without it the angle that was reached is kept, and only the power of a driven tail
        // (or loose ground) opens it further.
        this.angle = hand > 0.25 ? Math.max(this.angle, away) : away < 0.05 && !into ? 0 : this.angle + h * 0.6 * thr * turning * Math.max(spec.tail, 0.6 * loose);
        const full = (spec.slide[0] + (spec.slide[1] - spec.slide[0]) * turning) * D2R, wish = steer * (hand > 0.25 ? full : Math.min(full, Math.max(this.angle, 12 * D2R) + 2 * D2R)) * (0.72 + 0.28 * Math.max(hand, thr)) * (into || away < 0.05 ? 1 : 0.15) * (1 - 0.45 * loose * (1 - hand));
        to = clamp(this.bendRate, -2.6, 2.6) + clamp((wish - beta) * (4.2 + 2.6 * hand), -3.1, 3.1); k = (7.5 + 3 * hand) * D;
        // hands off: the nose stays where it was thrown and the path comes round to it, not the other way
        if (turning < 0.3 && away > 0.05) { const back = 0.22 + 0.5 * smooth(0.45, 0.9, away); to = beta > 0 ? Math.max(to, -back) : Math.min(to, back); }
      } else {
        this.angle = 0;
        // weight on the nose (off the throttle, on the brakes) turns it in, weight on the tail lets it run wide; a driven tail helps round slow bends
        const all = this.load[0] + this.load[1] + this.load[2] + this.load[3], nose = all > 1 ? clamp((this.load[0] + this.load[1]) / all - this.share, -0.25, 0.25) : 0;
        to = clamp(steer * turnMax * (1.02 + nose + 0.1 * spec.tail * thr * (1 - smooth(14, 28, sp))) + (vf > 0 ? -beta * 1.4 : 0), -3, 3) * (vf > 0 ? 1 : -1); k = spec.turn * 0.55 * smooth(2, 9, sp) * (1 - 0.5 * loose); if (w * to < 0 || Math.abs(w) > Math.abs(to)) k *= 1 + 4 * smooth(9, 25, sp);   // never round faster than the path can follow
      }
      // past the angle that can still be caught: bring it back hard
      const over = Math.max(0, away - (D > 0.12 ? 62 : 34) * D2R); if (over > 0 && vf > 0) { to -= Math.sign(beta) * over * 7; k += 9 * smooth(0, 0.35, over); }
      const T = (to - w) * k * this.Iy * on * smooth(0.1, 0.7, this.sinceHit); this.tx -= Ux * T; this.ty -= Uy * T; this.tz -= Uz * T;
      // a slide carries its speed round the corner: the path bends towards the nose, and most of the tyres' scrub is given back
      const keep = D * smooth(6, 12, sp); if (keep > 0.02 && vf > 0) {
        const bend = clamp(beta / (26 * D2R), -1, 1) * keep * (1 - 0.5 * loose) * m * G * (0.35 + 0.85 * hand + 0.8 * (1 - hand) * (1 - smooth(0.1, 0.5, turning))) * Math.min(1.15, mu) * on, ix = v.x / sp, iz = v.z / sp; this.fx -= iz * bend; this.fz += ix * bend;
        const give = 0.85 * (1 - 0.7 * smooth(15, 32, sp)) * keep * m * G * mu * Math.min(0.7, Math.abs(Math.sin(beta))) * (0.35 + 0.65 * thr) * (1 - 0.75 * hand) * (1 - brk) * on; const scrub = give - hand * D * m * 7 * Math.min(1, away / 0.3) * Math.min(1, mu) * smooth(7, 14, sp) * on; this.fx += ix * scrub; this.fz += iz * scrub;
      }
    }

    // ---- air, rolling, wings, parking
    const s3 = Math.hypot(v.x, v.y, v.z), dr = (this.drag / (stretch * stretch)) * (vf > top + 0.5 ? 1.9 : 1) * s3; this.fx -= v.x * dr; this.fy -= v.y * dr; this.fz -= v.z * dr;
    if (downs) {
      if (s3 > 0.02) { const rr = (m * G * (0.013 + soft * 1.6 * smooth(4, 20, sp)) * Math.min(1, s3 / 1.2)) / s3; this.fx -= v.x * rr; this.fz -= v.z * rr; }
      const press = Math.min(m * G * 0.55, (this.model === 'a3rally' ? 1.9 : 0.85) * vf * vf) * on; this.fx -= Ux * press; this.fy -= Uy * press; this.fz -= Uz * press;
      if (thr < 0.03 && rev < 0.03 && s3 < 0.5) { const k = m * 14; this.fx -= v.x * k; this.fz -= v.z * k; this.ty -= this.wy * this.Iy * 10; }
    }
    // ---- the right way up: gently in the air (nose along the flight, then along the ground it meets), firmly when it leans past what springs explain
    {
      let ux = gnx, uy = gny, uz = gnz, a: number;
      if (!downs) {
        const g = city.ground(this.px, this.pz, this.py, this.g), near = clamp(1 - (this.py - g.y - 0.5) / 2.2, 0, 1), dive = sp > 3 ? (clamp(v.y / sp, -0.45, 0.45) * 0.75) / sp : 0; ux = -dive * v.x; uz = -dive * v.z; const l = Math.hypot(ux, 1, uz);
        ux = (ux / l) * (1 - near) + g.nx * near; uy = (1 / l) * (1 - near) + g.ny * near; uz = (uz / l) * (1 - near) + g.nz * near;
      }
      const cx = Uy * uz - Uz * uy, cy2 = Uz * ux - Ux * uz, cz2 = Ux * uy - Uy * ux, s = Math.hypot(cx, cy2, cz2), tilt = Math.atan2(s, Ux * ux + Uy * uy + Uz * uz); a = downs ? smooth(9 * D2R, 22 * D2R, tilt) * 34 + (downs < 3 ? 5 : 0) : 12;
      if (s > 1e-4) { const T = (a * tilt * this.Ix) / s; this.tx += cx * T * 0.8; this.ty += cy2 * T * 0.4; this.tz += cz2 * T * 0.8; }
      const wu = this.wx * Ux + this.wy * Uy + this.wz * Uz, dm = (downs ? 0.9 : 2.6) * this.Ix, du = downs ? 0 : 0.7 * this.Iy * wu; this.tx -= (this.wx - Ux * wu) * dm + Ux * du; this.ty -= (this.wy - Uy * wu) * dm + Uy * du; this.tz -= (this.wz - Uz * wu) * dm + Uz * du;
    }
    // ---- belly and roof corners against the ground
    if (downs < 4 || this.landing > 0) for (let i = 0; i < 8; i++) {
      const x = i & 1 ? this.hw : -this.hw, y = (i & 2 ? f.midY + this.hh * 0.95 : 0.17) - cy, z = i & 4 ? this.hl : -this.hl, rx = Rx * x + Ux * y + Fx * z, ry = Ry * x + Uy * y + Fy * z, rz = Rz * x + Uz * y + Fz * z, wy = this.py + ry, g = city.ground(this.px + rx, this.pz + rz, wy + 1, this.g), dep = g.y - wy; if (dep <= 0 || dep > 0.9) continue;   // more than that is the ground above a wall the corner has come to, not under it
      const ux = v.x + this.wy * rz - this.wz * ry, uy = v.y + this.wz * rx - this.wx * rz, uz = v.z + this.wx * ry - this.wy * rx, vn = ux * g.nx + uy * g.ny + uz * g.nz, fn = Math.max(0, 190000 * Math.min(dep, 0.35) - 11000 * vn), tx = ux - g.nx * vn, ty = uy - g.ny * vn, tz = uz - g.nz * vn, k = (-0.35 * fn) / Math.max(Math.hypot(tx, ty, tz), 0.6);
      const X = g.nx * fn + tx * k, Y = g.ny * fn + ty * k, Z = g.nz * fn + tz * k; this.fx += X; this.fy += Y; this.fz += Z; this.tx += ry * Z - rz * Y; this.ty += rz * X - rx * Z; this.tz += rx * Y - ry * X;
    }

    // ---- integrate
    const k = h / m; v.x += this.fx * k; v.y += this.fy * k; v.z += this.fz * k; this.px += v.x * h; this.py += v.y * h; this.pz += v.z * h;
    const Ix = this.Ix, Iy = this.Iy, Iz = this.Iz, Tx = this.tx * Rx + this.ty * Ry + this.tz * Rz, Ty = this.tx * Ux + this.ty * Uy + this.tz * Uz, Tz = -(this.tx * Fx + this.ty * Fy + this.tz * Fz);
    let a = this.wx * Rx + this.wy * Ry + this.wz * Rz, b = this.wx * Ux + this.wy * Uy + this.wz * Uz, c = -(this.wx * Fx + this.wy * Fy + this.wz * Fz); const da = (Tx - (Iz - Iy) * b * c) / Ix, db = (Ty - (Ix - Iz) * c * a) / Iy, dc = (Tz - (Iy - Ix) * a * b) / Iz;
    a += da * h; b = clamp(b + db * h, -5.5, 5.5); c += dc * h; this.wx = Rx * a + Ux * b - Fx * c; this.wy = Ry * a + Uy * b - Fy * c; this.wz = Rz * a + Uz * b - Fz * c; this.turn(this.wx * h * 0.5, this.wy * h * 0.5, this.wz * h * 0.5, 1);
    for (let i = 0; i < 4; i++) this.spin[i] += this.omega[i] * h;
    // how fast the path turns (rad/s, + right), smoothed: the slide is held against it
    if (sp > 2) { const pr = (this.fz * v.x - this.fx * v.z) / (m * sp * sp); this.bendRate += (pr - this.bendRate) * Math.min(1, h * 18); } else this.bendRate = 0;
  }

  /** rot = (x, y, z, w) * rot, normalised. */
  private turn(X: number, Y: number, Z: number, W: number) {
    const q = this.rot, x = q[0], y = q[1], z = q[2], w = q[3], a = W * x + X * w + Y * z - Z * y, b = W * y + Y * w + Z * x - X * z, c = W * z + Z * w + X * y - Y * x, d = W * w - X * x - Y * y - Z * z, l = 1 / Math.hypot(a, b, c, d); q[0] = a * l; q[1] = b * l; q[2] = c * l; q[3] = d * l;
  }
  private axes() {
    const q = this.rot, x = q[0], y = q[1], z = q[2], w = q[3];
    this.Rx = 1 - 2 * (y * y + z * z); this.Ry = 2 * (x * y + z * w); this.Rz = 2 * (x * z - y * w); this.Ux = 2 * (x * y - z * w); this.Uy = 1 - 2 * (x * x + z * z); this.Uz = 2 * (y * z + x * w); this.Fx = -2 * (x * z + y * w); this.Fy = -2 * (y * z - x * w); this.Fz = 2 * (x * x + y * y) - 1;
  }
  /** Turns the body's up onto n. */
  private stand(nx: number, ny: number, nz: number) {
    const x = this.Uy * nz - this.Uz * ny, y = this.Uz * nx - this.Ux * nz, z = this.Ux * ny - this.Uy * nx, s = Math.hypot(x, y, z); if (s < 1e-6) return; const a = Math.asin(Math.min(1, s)) / 2, k = Math.sin(a) / s; this.turn(x * k, y * k, z * k, Math.cos(a)); this.axes();
  }
  private publish(dt: number) {
    this.axes(); const c = this.f.com, v = this.vel, p = this.pos; p.x = this.px - this.Ux * c[1] + this.Fx * c[2]; p.y = this.py - this.Uy * c[1] + this.Fy * c[2]; p.z = this.pz - this.Uz * c[1] + this.Fz * c[2];
    this.heading = Math.atan2(this.Fx, -this.Fz); this.pitch = Math.asin(clamp(this.Fy, -1, 1)); this.roll = Math.atan2(-this.Ry, this.Uy); this.yawRate = -this.wy; this.speed = Math.hypot(v.x, v.y, v.z); this.forwardSpeed = v.x * this.Fx + v.y * this.Fy + v.z * this.Fz;
    this.steer = clamp(this.wheelAngle / (33 * D2R), -1, 1); this.rpm = this.engine.rpm; this.gear = this.reversing ? -1 : this.engine.gear; this.airborne = this.air > 0.08; this.wheelSpin = (this.spin[0] + this.spin[1]) / 2;
    const e = dt > 0 ? 1 - Math.exp(-dt * 60) : 1; for (let i = 0; i < 4; i++) this.lift[i] += ((this.down[i] ? this.comp[i] : 0) - this.rest - this.lift[i]) * e;
  }
  private sane() { const q = this.rot, v = this.vel, o = this.omega; return Number.isFinite(this.px + this.py + this.pz + q[0] + q[1] + q[2] + q[3] + v.x + v.y + v.z + this.wx + this.wy + this.wz + o[0] + o[1] + o[2] + o[3]) && v.x * v.x + v.y * v.y + v.z * v.z < 2.5e4; }
  private rescue() { const p = this.pos; for (let i = 0; i < 4; i++) if (!Number.isFinite(this.spin[i])) this.spin[i] = 0; this.place(Number.isFinite(p.x) ? p.x : 0, Number.isFinite(p.z) ? p.z : 0, Number.isFinite(this.heading) ? this.heading : 0); }
}
