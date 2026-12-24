// Steering and pedals from keys and buttons on glass, which know only all or nothing: how long it is held says how much is meant.
// Plain numbers, no DOM: tested in Node.
const approach = (v: number, to: number, step: number) => (Math.abs(to - v) <= step ? to : v + Math.sign(to - v) * step);
/** s from the middle to full lock: standing, and from 160 km/h on. The car takes the stick as a share of its grip (playerCar.ts), so a tap of 0.05 s is a small correction. */
const SLOW = 0.1, FAST = 0.17;
export class Keys {
  kb = 0;
  /** dir: -1 left, 0 none, 1 right; speed: m/s. A short press is a small correction, a long one all the grip there is. */
  step(dt: number, dir: number, speed: number): number {
    const k = this.kb, on = 1 / (SLOW + (FAST - SLOW) * Math.min(1, Math.max(0, speed) / 45)), rate = dir === 0 ? 15 : dir * k < 0 ? 20 : on;   // let go: straight at once; over to the other side: faster still
    // through the middle within one step, without stopping there
    if (dir * k < 0) { const t = Math.abs(k) / rate; this.kb = t < dt ? dir * Math.min(1, (dt - t) * on) : k + dir * rate * dt; } else this.kb = approach(k, dir, rate * dt);
    return this.kb;
  }
}
/** A pedal under a key: down in about a tenth of a second, up in less. The weight of the car moves instead of jumping, and a tap is a dab. */
export class Pedal {
  v = 0;
  step(dt: number, down: boolean): number { return (this.v = approach(this.v, down ? 1 : 0, (down ? 9 : 16) * dt)); }
}
