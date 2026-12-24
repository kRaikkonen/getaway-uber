// The camera on the player's car, after the rally game (render/chaseCamera.ts there, itself from Need for Speed Unbound's near / far): near
// chase, far chase, driver, bonnet, and a helicopter of this game's own. Low and close behind, a lens that widens with speed, dropping back
// under power and closing in under braking, a lagging heading, a slight bank, a light shake. The city adds walls, kerbs, blows and nitro.
// Everything that lags does so relative to the car's place this very frame and by exact exponentials of time, the target taken as moving
// evenly through the frame: the picture is the same at 30, 60 and 120 frames a second.
// Lens figures are horizontal degrees at 16:9; chase lengths are for a 4 m car.
import { MORE } from './more';
import * as THREE from 'three/webgpu';
import type { CityQuery, Ground, PlayerVehicle } from '../core/types';
import { clamp, damp, lerp, smooth, wrap } from '../core/math';

export enum CamMode { Near = 0, Far = 1, Driver = 2, Bonnet = 3, Above = 4 }
export const CAM_MODES = 5;
/** Bonnet views: height and distance ahead of the car's origin. */
const BONNET: Record<string, [number, number]> = { altima: [1.0576, 1.2405], bmw: [1.0248, 1.2334], s4: [1.0264, 1.176], mazda3: [1.0935, 1.2209], s3: [1.0765, 1.1661], wrx: [1.0739, 1.1815], m5: [1.135, 1.35], a7l: [1.06, 1.3], a3rally: [1.0173, 1.1604] };
const KMH = 1 / 3.6, D2R = Math.PI / 180, V = THREE.Vector3;

/** What CityData knows of the ways below the streets (city/below.ts); the made-up city of the tests has none of it. */
type Below = { floor(x: number, z: number): number; ceiling(x: number, z: number): number };
type Deep = CityQuery & { below?: Below | null; isBelow?: (x: number, y: number, z: number) => boolean; covered?: (x: number, y: number, z: number) => boolean };
/** m the camera keeps from a roof and from the walls below a street */
const ROOF = 0.35, SIDE = 0.45;

interface SpeedFov { base: number; max: number }                 // from 40 to 220 km/h
interface ChaseView { distance: number; height: number; lookHeight: number; lookAhead: number; heading: number; pullBack: number; fov: SpeedFov }
const NEAR: ChaseView = { distance: 5.0, height: 1.7, lookHeight: 0.9, lookAhead: 4, heading: 0.28, pullBack: 0.35, fov: { base: 78, max: 104 } };
const FAR: ChaseView = { distance: 7.0, height: 2.1, lookHeight: 1.0, lookAhead: 4, heading: 0.32, pullBack: 0.45, fov: { base: 75, max: 100 } };
const DRIVER_FOV: SpeedFov = { base: 68, max: 80 }, BONNET_FOV: SpeedFov = { base: 75, max: 92 };
const P = {
  offset: 0.05, height: 0.08, towardsPath: 5, accel: 0.12, accelDistance: 0.06, maxBack: 0.45, maxIn: 0.55, spring: 4, bank: 0.12, maxBank: 2,
  shakeFrom: 110, shakeFull: 230, shakeMove: 0.012, shakeTurn: 0.18, shakeRate: 7,
  pitch: 3, head: 0.004, headMax: 0.045, headSpring: 9, nod: 0.12, maxNod: 2, /** share of the body's lean the picture does not take: in the car, over the bonnet */ level: 0.42, levelBonnet: 0.25, inside: 0.6, fov: 0.3, dead: 0.3, lookOut: 10, lookBack: 7,
};
const progress = (kmh: number) => smooth(40, 220, kmh);
const vertical = (h: number) => (2 * Math.atan(Math.tan(0.5 * clamp(h, 1, 170) * D2R) * 9 / 16)) / D2R;
const fovAt = (f: SpeedFov, kmh: number, push: number) => vertical(lerp(f.base, f.max, progress(kmh)) + 9 * push);
/** Smooth noise -0.5 .. 0.5 along t. */
const noise = (t: number, seed: number) => { const h = (i: number) => { const s = Math.sin(i * 127.1 + seed * 311.7) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; }, i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return 0.5 * lerp(h(i) * f, h(i + 1) * (f - 1), u); };

/** A value following its target with a time constant; exact for a target moving evenly over the frame. */
class Lag {
  x = 0; private was = 0;
  to(b: number, dt: number, tau: number, snap: boolean) {
    if (snap || !Number.isFinite(this.x)) { this.x = this.was = b; return b; }
    if (dt > 0) { const e = Math.exp(-dt / tau), r = ((b - this.was) / dt) * tau; this.x = b - r + (this.x - this.was + r) * e; } this.was = b; return this.x;
  }
  /** the same for an angle */
  turn(b: number, dt: number, tau: number, snap: boolean) { return this.to(snap ? b : this.was + wrap(b - this.was), dt, tau, snap); }
}
/** Critically damped, exact. */
class Spring { x = 0; v = 0; to(b: number, w: number, dt: number, snap: boolean) { if (snap) { this.x = b; this.v = 0; return b; } const e = Math.exp(-w * dt), d = this.x - b, t = (this.v + w * d) * dt; this.v = (this.v - w * t) * e; this.x = b + (d + t) * e; return this.x; } }

export class ChaseCam {
  /** what the player chose; the driver view shows once the cabin is there (`eye`), the one before it until then */
  mode: CamMode = CamMode.Near;
  /** the driver's eye in the car frame, set by the cabin when it can be drawn */
  eye: THREE.Vector3 | null = null;
  /** what is on the screen */
  shown: CamMode = CamMode.Near;
  private outside: CamMode = CamMode.Near; private fresh = true; private t = 0; private look = 0;
  private prev = new V(); private acc = new V(); private last = new V(); private heading = new Lag(); private y = new Lag(); private off = [new Lag(), new Lag(), new Lag()]; private extra = new Spring(); private head = [new Spring(), new Spring(), new Spring()];
  private bank = 0; private fov = 60; private clear = 1; private push = 0; private blow = 0; private dip = 0; private back = 0;
  /** m the camera is held down by a roof, the highest it may be, s since the car had one */ private low = 0; private top = 1e9; private roofed = 9;
  private g: Ground = { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 as any };
  private q = new THREE.Quaternion(); private qi = new THREE.Quaternion(); private e = new THREE.Euler(); private local = new V(); private fwd = new V(); private up = new V(); private at = new V(); private v = new V(); private w = new V(); private UP = new V(0, 1, 0);
  // from the helicopter
  private yaw = 0; private dist = 40; private leadX = 0; private leadZ = 0; private ay = 0;
  constructor(private cam: THREE.PerspectiveCamera, private city: CityQuery) {}

  next() { this.mode = (this.mode + 1) % CAM_MODES; }
  snap() { this.fresh = true; }
  /** A blow: 0 .. 1. */
  kick(a: number) { this.blow = Math.min(1.2, this.blow + a); }
  get inside() { return this.shown === CamMode.Driver; }

  update(dt: number, p: PlayerVehicle, nitro: boolean): void {
    const c = this.cam, pick = this.mode === CamMode.Driver && !this.eye ? this.outside : this.mode; if (pick !== CamMode.Driver) this.outside = pick;
    // a helicopter sees nothing of a car under a street: from behind until it has been out for a moment
    this.roofed = (this.city as Deep).covered?.(p.pos.x, p.pos.y, p.pos.z) ? 0 : this.roofed + dt; const want = pick === CamMode.Above && this.roofed < 0.6 ? CamMode.Far : pick;
    if (want !== this.shown) { this.shown = want; this.fresh = true; }
    if (!Number.isFinite(p.pos.x + p.pos.y + p.pos.z + p.vel.x + p.vel.y + p.vel.z)) { this.fresh = true; return; }
    this.at.set(p.pos.x, p.pos.y, p.pos.z); if (this.at.distanceToSquared(this.last) > 2500) this.fresh = true; this.last.copy(this.at);
    const snap = this.fresh; if (dt <= 0 && !snap) return; this.t += dt;
    const rot = (p as any).rot as ArrayLike<number> | undefined; if (rot) this.q.set(rot[0], rot[1], rot[2], rot[3]); else this.q.setFromEuler(this.e.set(p.pitch, -p.heading, -p.roll, 'YXZ'));
    this.fwd.set(0, 0, -1).applyQuaternion(this.q); this.up.set(0, 1, 0).applyQuaternion(this.q);
    // the g forces in the car's axes: + right, up, ahead
    this.v.set(p.vel.x, p.vel.y, p.vel.z); if (snap) this.acc.set(0, 0, 0); else this.acc.lerp(this.w.copy(this.v).sub(this.prev).divideScalar(dt).clampLength(0, 60), 1 - Math.exp(-dt / P.accel)); this.prev.copy(this.v);
    const a = this.local.copy(this.acc).applyQuaternion(this.qi.copy(this.q).invert()); a.z = -a.z;
    const speed = this.v.length(), kmh = speed * 3.6, ease = (x: number, b: number, k: number) => (snap ? b : damp(x, b, k, dt));
    this.push = ease(this.push, nitro ? 1 : 0, nitro ? 7 : 2.6); this.blow = snap ? 0 : this.blow * Math.exp(-5.5 * dt); this.dip = ease(this.dip, ((p as any).landing ?? 0) as number, 12); this.back = ease(this.back, p.forwardSpeed < -1.5 ? 1 : 0, 2.5);
    const m = this.shown, near = m === CamMode.Driver ? 0.1 : m === CamMode.Bonnet ? 0.15 : 0.25; if (c.near !== near) { c.near = near; this.fov = -1; }
    this.lookRound(dt, snap);
    const f = m === CamMode.Above ? 42 : fovAt(m === CamMode.Near ? NEAR.fov : m === CamMode.Far ? FAR.fov : m === CamMode.Driver ? DRIVER_FOV : BONNET_FOV, kmh, this.push * (m === CamMode.Driver ? 0.6 : 1)), fov = snap || this.fov < 0 ? f : lerp(this.fov, f, 1 - Math.exp(-dt / P.fov));
    if (m === CamMode.Above) this.above(dt, p, speed, ease); else if (m === CamMode.Driver) this.driver(dt, p, a, kmh, snap); else if (m === CamMode.Bonnet) this.bonnet(p, kmh); else this.chase(dt, p, a, kmh, m === CamMode.Far ? FAR : NEAR, snap);
    if (fov !== this.fov) { this.fov = c.fov = fov; c.updateProjectionMatrix(); } c.updateMatrixWorld(); this.fresh = false;
  }

  /** The right stick looks round, a full circle; let go, it swings back ahead. */
  private lookRound(dt: number, snap: boolean) {
    let want = 0, held = false; for (const pad of navigator.getGamepads?.() ?? []) { if (!pad?.connected) continue; const x = pad.axes[2] ?? 0, y = -(pad.axes[3] ?? 0); if (Math.hypot(x, y) > P.dead) { want = Math.atan2(x, y); held = true; } break; }
    if (snap && !held) { this.look = 0; return; } this.look = wrap(this.look + wrap(want - this.look) * (1 - Math.exp(-(held ? P.lookOut : P.lookBack) * dt))); if (!held && Math.abs(this.look) < 1e-3) this.look = 0;
  }
  private place(at: THREE.Vector3, dir: THREE.Vector3, up: THREE.Vector3, down: number, roll: number) { const c = this.cam; c.position.copy(at); c.up.copy(up); c.lookAt(this.w.copy(at).add(dir)); if (down) c.rotateX(-down * D2R); if (roll) c.rotateZ(roll * D2R); }
  /** Speed (as the rally game), nitro and blows. */
  private shake(kmh: number, k: number) {
    const c = this.cam, w = k * clamp((kmh - P.shakeFrom) / (P.shakeFull - P.shakeFrom), 0, 1), s = this.t * P.shakeRate;
    if (w > 0) { c.translateX(noise(s, 0.13) * 2 * P.shakeMove * w); c.translateY(noise(s, 3.71) * 2 * P.shakeMove * w); c.rotateX(-noise(s, 7.29) * 2 * P.shakeTurn * w * D2R); c.rotateZ(noise(s, 11.83) * 2 * P.shakeTurn * w * D2R); }
    const b = k * (0.012 * this.push + 0.16 * this.blow * this.blow + 0.03 * this.blow), T = this.t * 15; if (b > 1e-5) { c.rotateX(noise(T, 1) * b); c.rotateY(noise(T, 2) * b); c.rotateZ(noise(T, 3) * b * 1.4); c.translateY(noise(T, 4) * b * 2); c.translateX(noise(T, 5) * b * 2); }
  }

  private bonnet(p: PlayerVehicle, kmh: number) {
    const b = BONNET[p.model] ?? MORE[p.model]?.bonnet ?? [1.06, 1.2]; this.at.set(0, b[0], -b[1]).applyQuaternion(this.q).add(this.last); if (this.look) this.fwd.applyAxisAngle(this.up, -this.look);
    this.place(this.at, this.fwd, this.up.lerp(this.UP, P.levelBonnet).normalize(), 0, 0); this.shake(kmh, P.inside);
  }
  /** At the driver's eye; the head gives way to the g forces and keeps itself a little level. */
  private driver(dt: number, p: PlayerVehicle, a: THREE.Vector3, kmh: number, snap: boolean) {
    const h = this.head, m = P.headMax; h[0].to(clamp(-a.x * P.head, -m, m), P.headSpring, dt, snap); h[1].to(clamp(-a.y * P.head, -m, m), P.headSpring, dt, snap); h[2].to(clamp(-a.z * P.head, -m, m), P.headSpring, dt, snap);
    this.at.copy(this.eye!); this.at.x += h[0].x; this.at.y += h[1].x; this.at.z -= h[2].x; this.at.applyQuaternion(this.q).add(this.last); if (this.look) this.fwd.applyAxisAngle(this.up, -this.look);
    this.place(this.at, this.fwd, this.up.lerp(this.UP, P.level).normalize(), P.pitch + clamp(-a.z * P.nod, -P.maxNod, P.maxNod), 0); this.shake(kmh, P.inside); void p;
  }

  /** No room for the camera at a place, y high: down there the walls stand where the floor ends; over the rim of the ramp it is the street's walls again. */
  private shut(B: Below, x: number, y: number, z: number, nx: number, nz: number) { const a = B.floor(x + nx, z + nz), b = B.floor(x - nx, z - nz); return (a !== a || b !== b) && (y < this.city.height(x, z) + 0.5 || this.city.blocked(x, z, 0.12)); }

  private chase(dt: number, p: PlayerVehicle, a: THREE.Vector3, kmh: number, v: ChaseView, snap: boolean) {
    const s = clamp(p.hl / 2, 0.5, 3), px = p.pos.x, pz = p.pos.z;
    // the nose's heading, swinging towards the path when moving ahead
    const hv = Math.hypot(p.vel.x, p.vel.z); let want = p.heading; if (hv > P.towardsPath && p.forwardSpeed > 0) want += 0.5 * clamp((hv - P.towardsPath) / P.towardsPath, 0, 1) * wrap(Math.atan2(p.vel.x, -p.vel.z) - p.heading);
    const yaw = this.heading.turn(want, dt, (this.city as Deep).isBelow?.(px, p.pos.y - 0.4, pz) ? 0.2 : v.heading, snap), y = clamp(this.y.to(p.pos.y, dt, P.height, snap), p.pos.y - 1.1, p.pos.y + 1.1);
    const extra = this.extra.to(clamp(a.z * P.accelDistance, -P.maxIn, P.maxBack) + v.pullBack * progress(kmh) + 0.5 * this.push + 1.1 * this.back, P.spring, dt, snap);
    this.bank = snap ? clamp(-a.x * P.bank, -P.maxBank, P.maxBank) : lerp(this.bank, clamp(-a.x * P.bank, -P.maxBank, P.maxBank), 1 - Math.exp(-dt / P.accel));
    const hx = Math.sin(yaw), hz = -Math.cos(yaw), D = v.distance * s + extra, o = this.off, ox = o[0].to(-hx * D, dt, P.offset, snap), oy = o[1].to((v.height + 0.6 * this.back) * s, dt, P.offset, snap) - 0.2 * this.dip, oz = o[2].to(-hz * D, dt, P.offset, snap);
    // the stick turns the camera and what it looks at round the car
    const cl = Math.cos(this.look), sl = Math.sin(this.look), dx = ox * cl - oz * sl, dz = ox * sl + oz * cl, lx = hx * cl - hz * sl, lz = hx * sl + hz * cl;
    // walls: the longest free stretch from over the roof back to where the camera wants to be (blocked twice in a row: a wall, not a lamp post)
    const deep = this.city as Deep, B = deep.isBelow?.(px, p.pos.y - 0.4, pz) ? deep.below : null, py = y + v.lookHeight * s; let free = 1;
    if (B) {
      const L = Math.max(0.5, Math.hypot(dx, dz)), nx = (-dz / L) * SIDE, nz = (dx / L) * SIDE, end = 1 + SIDE / L, no = (t: number) => this.shut(B, px + dx * t, y + oy, pz + dz * t, nx, nz);
      for (let i = 2; i <= 10; i++) { let t = (i / 10) * end; if (!no(t)) continue; let a = t - 0.1 * end; for (let j = 0; j < 5; j++) { const h = (a + t) / 2; if (no(h)) t = h; else a = h; } free = Math.max(0.24, a - SIDE / L); break; }
    } else for (let i = 3; i <= 10; i++) { const t = i / 10, u = Math.min(1.04, t + 0.07); if (this.city.blocked(px + dx * t, pz + dz * t, 0.12) && this.city.blocked(px + dx * u, pz + dz * u, 0.12)) { free = Math.max(0.24, t - 0.13); break; } }
    this.clear = snap ? free : damp(this.clear, free, free < this.clear ? (B ? 60 : 22) : 2.2, dt); const k = this.clear;
    this.at.set(px + dx * k, y + oy + (1 - k) * 0.75, pz + dz * k);
    // the ground, at the camera and on the way to it
    let floor = this.city.ground(this.at.x, this.at.z, p.pos.y, this.g).y + 0.42; const mid = this.city.ground(px + dx * k * 0.6, pz + dz * k * 0.6, p.pos.y, this.g).y + 0.35; floor = Math.max(floor, py + (mid - py) / 0.6); if (this.at.y < floor) this.at.y = floor;
    // a roof: under it at the camera, and nowhere between the car and the eye; it comes down on the way in, before the edge is there, and rises slowly after it
    let most = 1e9; this.top = 1e9; if (B) { for (let i = 3; i <= 10; i++) { const t = i / 10, r = B.ceiling(px + dx * k * t, pz + dz * k * t) - ROOF; if (r < 1e8) most = Math.min(most, py + (r - py) / t); if (i === 10 && r < 1e8) this.top = r; } }
    const held = Math.max(0, this.at.y - most); this.low = snap ? held : Math.max(damp(this.low, held, held > this.low ? 14 : 3, dt), this.at.y - this.top); this.at.y -= this.low;
    this.w.set(px + lx * v.lookAhead * s, py - 0.1 * this.dip, pz + lz * v.lookAhead * s).sub(this.at).normalize(); this.place(this.at, this.v.copy(this.w), this.UP, 0, this.bank); this.shake(kmh, 1); if (this.cam.position.y > this.top) this.cam.position.y = this.top;
  }

  /** From a helicopter: 70 degrees down, north turning slowly with the car, seeing further the way it goes. */
  private above(dt: number, p: PlayerVehicle, sp: number, ease: (a: number, b: number, k: number) => number) {
    const c = this.cam; this.yaw = this.fresh ? p.heading : this.yaw + wrap(p.heading - this.yaw) * (1 - Math.exp(-1.5 * smooth(1, 6, sp) * dt)); const H = (this.dist = ease(this.dist, 40 + clamp(sp, 0, 60) * 0.42, 1.8)), lead = 0.32; this.leadX = ease(this.leadX, p.vel.x * lead, 2.4); this.leadZ = ease(this.leadZ, p.vel.z * lead, 2.4); this.ay = ease(this.ay, p.pos.y, 3);
    const hx = Math.sin(this.yaw), hz = -Math.cos(this.yaw), tx = p.pos.x + this.leadX, tz = p.pos.z + this.leadZ, off = H / Math.tan(70 * D2R); c.position.set(tx - hx * off, this.ay + H, tz - hz * off); c.up.set(0, 1, 0); c.lookAt(this.at.set(tx, this.ay, tz));
  }
}
