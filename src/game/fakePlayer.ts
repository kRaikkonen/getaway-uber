// A stand-in for the real player's car: the same contract, none of its finesse. For tests and dev/game.html.
import type { CarModel, CityQuery, PlayerVehicle } from '../core/types.ts';
import { ArcadeCar } from './ai/arcadeCar.ts';
import { accelOf, gripOf, topOf } from './ai/race.ts';
import { DIMS } from './data.ts';

export class FakePlayer extends ArcadeCar implements PlayerVehicle {
  redline = 7000; airborne = false; private city: CityQuery;
  constructor(city: CityQuery) { super(); this.city = city; this.id = 1; this.setModel('altima', 0x888888, ''); }
  get forwardSpeed() { return this.u; }
  get rpm() { return 900 + (Math.abs(this.u) % 14) * 400; }
  get gear() { return this.u < -0.2 ? -1 : 1 + Math.min(5, Math.floor(Math.abs(this.u) / 14)); }
  setModel(m: CarModel, paint: number, livery: string) {
    const [hl, hw, hh, mass] = DIMS[m], { x, y, z } = this.vel; this.setup({ role: 'player', model: m, paint, livery, hl, hw, hh, mass, top: topOf(m), accel: accelOf(m), grip: gripOf(m), durability: 1e9 }); this.vel.x = x; this.vel.y = y; this.vel.z = z;
  }
  override place(x: number, z: number, h: number) { super.place(x, z, h, this.city); }
  /** PlayerVehicle's signature: (dt, controls, mods). */
  override step(dt: number, c: any, m: any): void {
    this.steer = c.steer + m.steerBias; this.throttle = m.engineEnabled ? c.throttle : 0; this.brake = c.brake; this.handbrake = c.handbrake; this.reverse = c.brake > 0.1 && this.u < 1 && m.engineEnabled;
    const g = this.grip; this.grip = g * m.gripMult; super.step(dt, this.city, 1, m.torqueMult * (m.nitroActive ? 1.45 : 1), m.maxSpeedMult * (m.nitroActive ? 1.15 : 1)); this.grip = g;
  }
}
