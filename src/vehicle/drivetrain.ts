// Engine torque through an automatic gearbox (from the rally game). The caller divides the road speed by the tuning's top-speed
// factor before asking, so a faster car simply has longer gears and the same feel.
import type { Figures } from './carFigures.ts';
const RPM = 60 / (2 * Math.PI), EFF = 0.86;
const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x), lerp = (a: number, b: number, t: number) => a + (b - a) * clamp01(t);

export class Drivetrain {
  gear = 1; rpm = 800;
  private f: Figures; private hold = 0; private since = 1;
  /** final drive: the top gear ends a little past the car's top speed */
  private final = 1;
  constructor(f: Figures, top: number) { this.f = f; this.set(f, top); }
  set(f: Figures, top: number) { this.f = f; this.final = (0.93 * f.redline * f.radius) / (top * RPM * f.gears[f.gears.length - 1]); this.reset(); }
  reset() { this.gear = 1; this.rpm = this.f.idle; this.hold = 0; this.since = 1; }
  private curve(rpm: number) { const c = this.f.torque, x = Math.min(c.length - 1.001, Math.max(0, (rpm / this.f.torqueMax) * (c.length - 1))), i = Math.floor(x); return c[i] + (c[i + 1] - c[i]) * (x - i); }
  private road(g: number, v: number) { return (v / this.f.radius) * this.f.gears[g - 1] * this.final * RPM; }
  /** The strongest pull of any gear at this speed (wheel force, N). */
  best(v: number) {
    let b = 0;
    for (let g = 1; g <= this.f.gears.length; g++) { const r = Math.max(this.road(g, v), g === 1 ? this.f.launch : 0); if (r < this.f.idle || r > this.f.redline) continue; b = Math.max(b, (this.curve(r) * this.f.gears[g - 1] * this.final * EFF) / this.f.radius); }
    return b;
  }
  /** Wheel force, N, at speed v. */
  step(v: number, throttle: number, dt: number, on: boolean): number {
    const f = this.f, n = f.gears.length; v = Math.max(0, v); this.since += dt; if (this.hold > 0) this.hold -= dt; if (this.gear < 1) this.gear = 1;
    if (!on) { this.rpm += (0 - this.rpm) * Math.min(1, dt * 3); return 0; }
    // up near the red line on full throttle, early when cruising; down when a lower gear pulls
    if (v < 1.5) this.gear = 1;
    else if (this.since > 0.35 && this.hold <= 0) {
      const r = this.road(this.gear, v); let g = this.gear;
      if (g < n && r > lerp(0.42, 0.965, throttle * 1.05) * f.redline) g++; else while (g > 1 && this.road(g - 1, v) < lerp(0.36, 0.8, throttle) * f.redline) g--;
      if (g !== this.gear) { this.gear = g; this.since = 0; this.hold = f.dct ? 0.045 : Math.min(0.14, f.shift * 0.55); }
    }
    const road = this.road(this.gear, v), floor = this.gear === 1 ? lerp(f.idle, f.launch, throttle) : f.idle, slip = road < floor;
    const want = Math.min(slip ? floor : road, f.redline * 1.01), rate = (slip ? 14000 : 42000) * dt, d = want - this.rpm; this.rpm += Math.abs(d) < rate ? d : Math.sign(d) * rate;
    const cut = this.hold > 0 ? 0.25 : 1;
    return (this.curve(this.rpm) * throttle * cut * clamp01((f.redline * 1.02 - this.rpm) / 120) * f.gears[this.gear - 1] * this.final * EFF) / f.radius;
  }
  reverse(v: number, throttle: number, dt: number) {
    this.gear = -1; const f = this.f, want = Math.max(f.idle, Math.min(f.redline * 0.7, (Math.abs(v) / f.radius) * f.reverse * this.final * RPM * 1.6 + throttle * 900)); this.rpm += (want - this.rpm) * Math.min(1, dt * 8);
  }
}
