// @ts-nocheck  (Node types are not installed)
// The real player's car (src/vehicle/playerCar.ts) with a wheel the bot can hold.
import { PlayerCar } from '../../vehicle/playerCar.ts';
const PASS = ['id', 'role', 'model', 'paint', 'livery', 'pos', 'heading', 'pitch', 'roll', 'vel', 'yawRate', 'hl', 'hw', 'hh', 'mass', 'wheelSpin', 'slip', 'headlights', 'siren', 'nitro', 'damage', 'punctured', 'speed', 'forwardSpeed', 'rpm', 'redline', 'gear', 'airborne'];
export class Pilot {
  steer = 0; throttle = 0; brake = 0; handbrake = 0; reverse = false; grip = 1; top = 60; surface = 1; constructor(city) { this.r = new PlayerCar(city); }
  get u() { return this.r.forwardSpeed; } get w() { return 0; } get fx() { return Math.sin(this.r.heading); } get fz() { return -Math.cos(this.r.heading); }
  maxSteer() { const v = Math.max(2, Math.abs(this.u)); return Math.min(0.55, Math.atan((2.75 * 11) / (v * v)) + 0.02); }
  setModel(a, b, c) { this.r.setModel(a, b, c); } place(x, z, h) { this.r.place(x, z, h); } impulse(a, b, c, d) { this.r.impulse(a, b, c, d); } push(a, b) { this.r.push(a, b); }
  step(dt, c, m) { this.r.step(dt, c, m); }
}
for (const k of PASS) Object.defineProperty(Pilot.prototype, k, { get() { return this.r[k]; }, set(v) { this.r[k] = v; } });
