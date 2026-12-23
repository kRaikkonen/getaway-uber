// Everybody else's car: a bicycle model with a friction limit, slides when it is exceeded, sits on the ground of the city.
import type { CarBody, CarModel, CarRole, CityQuery, Ground, Surface, V3 } from '../../core/types.ts';
import { clamp, wrap } from '../../core/math.ts';

const G = 9.81;
/** Grip by Surface: none, asphalt, gravel, dirt, grass, pavement. */
export const SURFACE_GRIP = [0.6, 1, 0.74, 0.68, 0.56, 0.97];
const SURFACE_DRAG = [0, 0, 0.5, 0.7, 1.3, 0];
const gr: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 as Surface };

export interface CarSetup { role: CarRole; model: CarModel; paint: number; livery: string; hl: number; hw: number; hh: number; mass: number; top: number; accel: number; grip: number; durability: number }
export class ArcadeCar implements CarBody {
  id = 0; role: CarRole = 'civ'; model: CarModel = 'altima'; paint = 0; livery = '';
  pos: V3 = { x: 0, y: 0, z: 0 }; heading = 0; pitch = 0; roll = 0; vel: V3 = { x: 0, y: 0, z: 0 }; yawRate = 0;
  hl = 2.3; hw = 0.9; hh = 0.72; mass = 1500; steer = 0; throttle = 0; brake = 0; handbrake = 0; wheelSpin = 0; slip = 0;
  headlights = false; siren = false; nitro = false; damage = 0; punctured = false;
  top = 45; accel = 7; grip = 1; durability = 100; health = 100;
  /** brake means backwards when standing */ reverse = false;
  /** seconds without control: spun, blinded */ stun = 0;
  /** seconds of tyres still sliding after a hit */ loose = 0;
  /** seconds until a flat tyre is gone (AI cars get new ones) */ flat = 0;
  /** civilians lean on it */ honk = 0;
  wrecked = false; frozen = false;
  /** forward and sideways speed */ u = 0; w = 0;
  surface: Surface = 1 as Surface; private ax = 0; private ay = 0;

  setup(s: CarSetup) {
    Object.assign(this, s); this.health = s.durability; this.damage = 0; this.stun = this.loose = this.flat = this.honk = 0; this.wrecked = this.frozen = this.punctured = false; this.siren = this.nitro = this.reverse = false;
    this.steer = this.throttle = this.brake = this.handbrake = this.slip = 0;
  }
  place(x: number, z: number, heading: number, city?: CityQuery) {
    this.pos.x = x; this.pos.z = z; this.heading = wrap(heading); this.vel.x = this.vel.y = this.vel.z = 0; this.yawRate = this.u = this.w = 0;
    if (city) { city.ground(x, z, this.pos.y, gr); this.pos.y = gr.y; this.lean(gr, 1); }
  }
  get speed() { return Math.hypot(this.vel.x, this.vel.z); }
  get fx() { return Math.sin(this.heading); } get fz() { return -Math.cos(this.heading); }
  /** The largest front wheel angle that still helps at this speed. */
  maxSteer() { const v = Math.max(2, Math.abs(this.u)), L = this.hl * 1.22; return Math.min(0.62, Math.atan((L * 1.35 * this.grip * G) / (v * v)) + 0.03); }
  impulse(jx: number, jz: number, rx: number, rz: number) {
    this.vel.x += jx / this.mass; this.vel.z += jz / this.mass;
    const w = ((rx * jz - rz * jx) * 3) / (this.mass * (this.hl * this.hl + this.hw * this.hw)); this.yawRate = clamp(this.yawRate + w, -6, 6);
    this.loose = Math.max(this.loose, Math.min(1.3, Math.abs(w) * 0.55));
  }
  push(dx: number, dz: number) { this.pos.x += dx; this.pos.z += dz; }
  hurt(n: number) { if (this.wrecked) return; this.health -= n; this.damage = clamp(1 - this.health / this.durability, 0, 1); if (this.health <= 0) { this.wrecked = true; this.siren = false; this.nitro = false; } }
  puncture(t: number) { this.flat = Math.max(this.flat, t); this.punctured = true; }

  /** power, topMult: extra factors (nitro, the player's upgrades). wet: grip of wet asphalt. */
  step(dt: number, city: CityQuery, wet = 1, power = 1, topMult = 1) {
    if (this.stun > 0) this.stun -= dt; if (this.loose > 0) this.loose -= dt; if (this.honk > 0) this.honk -= dt;
    if (this.flat > 0) { this.flat -= dt; if (this.flat <= 0) this.punctured = false; }
    const out = this.stun > 0 || this.wrecked;
    let throttle = out ? 0 : this.throttle, brake = this.wrecked ? 0.6 : out ? 0.15 : this.brake; const hand = out ? 0 : this.handbrake, steer = out ? 0 : clamp(this.steer, -1, 1);
    city.ground(this.pos.x, this.pos.z, this.pos.y, gr); this.surface = gr.surface;
    const hard = gr.surface === 1 || gr.surface === 5, mu = this.grip * (SURFACE_GRIP[gr.surface] ?? 1) * (hard ? wet : 1) * (this.punctured ? 0.62 : 1), lat = mu * G * 1.12;
    let fx = Math.sin(this.heading), fz = -Math.cos(this.heading), u = this.vel.x * fx + this.vel.z * fz, w = this.vel.x * -fz + this.vel.z * fx;
    // turning: what the wheels ask for, no more than the tyres hold
    const L = this.hl * 1.22, v = Math.abs(u), cap = (lat * (hand ? 1.5 : 1.04)) / Math.max(3, v); let r = (u * Math.tan(steer * this.maxSteer())) / L; r = clamp(r, -cap, cap);
    const sliding = this.loose > 0 || out; this.yawRate += (r - this.yawRate) * (1 - Math.exp(-dt * (sliding ? 1.6 : hand ? 6 : 10)));
    this.heading = wrap(this.heading + this.yawRate * dt);
    fx = Math.sin(this.heading); fz = -Math.cos(this.heading); u = this.vel.x * fx + this.vel.z * fz; w = this.vel.x * -fz + this.vel.z * fx;
    // forwards
    const top = this.top * topMult * (this.punctured ? 0.6 : 1); let a = 0;
    if (throttle > 0) a += this.accel * power * throttle * Math.min(1, 1.35 * (1 - (u / top) * Math.abs(u / top))) * Math.min(1, mu * 1.25);
    if (brake > 0) { if (this.reverse && u < 1) a -= u > -9 ? this.accel * 0.62 * brake : 0; else a -= Math.sign(u) * Math.min(Math.abs(u) / dt, brake * mu * G * 0.98); }
    if (hand) a -= Math.sign(u) * Math.min(Math.abs(u) / dt, mu * G * 0.38);
    a -= u * (0.012 + 0.0009 * v) + Math.sign(u) * Math.min(Math.abs(u) / dt, 0.18 + SURFACE_DRAG[gr.surface] + (throttle ? 0 : 0.45));
    const grade = -(gr.nx * fx + gr.nz * fz) / Math.max(0.3, gr.ny); if (v > 0.4 || throttle > 0) a -= G * grade * 0.85;
    u += a * dt;
    // sideways: friction eats the slide
    const use = Math.min(1, Math.abs(a) / (mu * G)), hold = lat * Math.sqrt(1 - 0.55 * use * use) * (hand ? 0.42 : sliding ? 0.5 : Math.abs(w) > 4 ? 0.82 : 1), was = w; w -= clamp(w, -hold * dt, hold * dt);
    if (Math.abs(u) < 0.25 && !throttle && !(this.reverse && brake > 0)) { u = 0; if (Math.abs(w) < 0.4) w = 0; }
    this.u = u; this.w = w; this.vel.x = fx * u - fz * w; this.vel.z = fz * u + fx * w;
    this.pos.x += this.vel.x * dt; this.pos.z += this.vel.z * dt;
    const y0 = this.pos.y; city.ground(this.pos.x, this.pos.z, y0, gr); this.pos.y = gr.y; this.vel.y = clamp((gr.y - y0) / dt, -20, 20);
    this.slip = clamp((Math.abs(was) - 0.8) / 5 + (hand && v > 4 ? 0.35 : 0), 0, 1); this.wheelSpin = (this.wheelSpin + (u / 0.33) * dt) % (Math.PI * 2);
    this.ax += (a - this.ax) * Math.min(1, dt * 7); this.ay += (u * this.yawRate - this.ay) * Math.min(1, dt * 7);
    this.lean(gr, Math.min(1, dt * 11));
  }
  /** pitch + nose up, roll + right side down. */
  private lean(g: Ground, k: number) {
    const fx = this.fx, fz = this.fz, ny = Math.max(0.3, g.ny), up = -(g.nx * fx + g.nz * fz) / ny, right = -(g.nx * -fz + g.nz * fx) / ny;
    this.pitch += (Math.atan(up) + clamp(this.ax, -10, 10) * 0.0042 - this.pitch) * k; this.roll += (-Math.atan(right) - clamp(this.ay, -11, 11) * 0.0062 - this.roll) * k;
  }
}
