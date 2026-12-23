// The short sounds, painted once into buffers by a few lines of physics each: struck metal is a bank of decaying modes, glass a scatter of small
// ones, air is filtered noise, brass a stack of saws behind an opening filter. At run time they cost one buffer source.
import { PuddleSplash } from './puddle.ts';
import { DspRandom, Svf } from './dsp.ts';

export const SR = 44100;
type Filter = 'low' | 'band' | 'high';
export interface Stereo { l: Float32Array; r: Float32Array }

class Paint implements Stereo {
  l: Float32Array; r: Float32Array;
  constructor(sec: number, private rng: DspRandom) { this.l = new Float32Array(Math.ceil(sec * SR)); this.r = new Float32Array(this.l.length); }
  private put(i: number, x: number, gl: number, gr: number) { if (i < this.l.length) { this.l[i] += x * gl; this.r[i] += x * gr; } }
  private pan(p: number): [number, number] { const a = (p + 1) * 0.7854; return [Math.cos(a) * 1.2, Math.sin(a) * 1.2]; }
  /** Filtered noise, the corner gliding from f0 to f1; decay is the time constant after the attack. */
  air(t: number, dur: number, type: Filter, f0: number, f1: number, q: number, gain: number, attack: number, decay: number, pan = 0) {
    const s = new Svf(), n = Math.floor(dur * SR), o = Math.floor(t * SR), [gl, gr] = this.pan(pan);
    for (let i = 0; i < n; i++) {
      if (i % 32 === 0) s.set(f0 * Math.pow(f1 / f0, i / n), q, SR);
      const w = this.rng.bipolar(), u = i / SR, e = (u < attack ? u / attack : Math.exp(-(u - attack) / decay)) * Math.min(1, (n - i) / 400);
      this.put(o + i, (type === 'low' ? s.low(w) * 2 : type === 'band' ? s.bandNorm(w) * 1.6 : s.high(w)) * e * gain, gl, gr);
    } return this;
  }
  /** A wheel into a puddle: how hard, heard from inside the car, how much lands on its windscreen (each 0 .. 1). */
  puddle(s: number, inside: number, glass: number) { const p = new PuddleSplash(SR, this.rng); p.trigger(s, 0, inside, glass); p.render(this.l, this.r, this.l.length); return this; }
  /** Damped modes: [Hz, level, seconds]. */
  strike(t: number, modes: [number, number, number][], gain: number, pan = 0, bend = 0) {
    const o = Math.floor(t * SR), [gl, gr] = this.pan(pan);
    for (const [f, a, d] of modes) { if (f > 17000) continue; let ph = this.rng.unit() * 0.4; const n = Math.min(this.l.length - o, Math.floor(d * 6 * SR)); for (let i = 0; i < n; i++) { const u = i / SR; ph += (f * (1 + bend * Math.exp(-u * 30))) / SR; this.put(o + i, Math.sin(ph * 6.2832) * a * gain * Math.exp(-u / d) * Math.min(1, i / 24), gl, gr); } } return this;
  }
  /** A body of metal: n inharmonic modes between lo and hi. */
  metal(t: number, lo: number, hi: number, n: number, decay: number, gain: number, pan = 0) { const m: [number, number, number][] = []; for (let i = 0; i < n; i++) { const f = this.rng.logRange(lo, hi); m.push([f, (0.3 + 0.7 * this.rng.unit()) / Math.sqrt(n) * Math.pow(lo / f, 0.25), decay * (0.4 + this.rng.unit()) * Math.pow(lo / f, 0.35)]); } return this.strike(t, m, gain, pan); }
  /** Broken glass falling. */
  glass(t: number, spread: number, n: number, gain: number) { for (let i = 0; i < n; i++) { const u = this.rng.unit(); this.metal(t + spread * u * u, 2600, 11500, 3, 0.035 + 0.05 * this.rng.unit(), gain * (0.25 + 0.75 * this.rng.unit()) * (1 - 0.6 * u), this.rng.bipolar() * 0.8); } return this; }
  /** A low blow: the pitch drops from f0 to f1. */
  thump(t: number, f0: number, f1: number, fall: number, decay: number, gain: number, drive = 1.5) { const o = Math.floor(t * SR), n = Math.min(this.l.length - o, Math.floor(decay * 6 * SR)); let ph = 0; for (let i = 0; i < n; i++) { const u = i / SR; ph += (f1 + (f0 - f1) * Math.exp(-u / fall)) / SR; this.put(o + i, Math.tanh(Math.sin(ph * 6.2832) * drive) * Math.exp(-u / decay) * gain * Math.min(1, i / 60), 0.85, 0.85); } return this; }
  /** Detuned saws behind a filter that opens and closes: brass, strings, a horn. */
  saws(t: number, dur: number, f: number, gain: number, o: { attack: number; release: number; cut: number; peak: number; open: number; spread?: number; vib?: number; pan?: number; voices?: number; slide?: number }) {
    const V = o.voices ?? 4, s = Math.floor(t * SR), n = Math.floor((dur + o.release) * SR), fl = new Svf(), fr = new Svf(), ph = Array.from({ length: V }, () => this.rng.unit()), sp = o.spread ?? 0.004, [gl, gr] = this.pan(o.pan ?? 0);
    for (let i = 0; i < n; i++) {
      const u = i / SR, e = Math.min(1, u / o.attack) * (u > dur ? Math.exp(-(u - dur) / (o.release * 0.3)) : 1) * Math.min(1, (n - i) / 300);
      if (i % 32 === 0) { const c = Math.min(15000, o.cut + (o.peak - o.cut) * (u < o.open ? u / o.open : Math.exp(-(u - o.open) / 0.7))); fl.set(c, 0.8, SR); fr.set(c * 1.04, 0.8, SR); }
      const v = 1 + (o.vib ?? 0) * Math.sin(u * 33) * Math.min(1, u * 2) + (o.slide ?? 0) * Math.exp(-u * 14); let a = 0, b = 0;
      for (let k = 0; k < V; k++) { const d = (f * v * (1 + sp * (k - (V - 1) / 2))) / SR; let p = ph[k] + d; if (p >= 1) p -= 1; ph[k] = p; let y = 2 * p - 1; if (p < d) { const q = p / d; y -= q + q - q * q - 1; } else if (p > 1 - d) { const q = (p - 1) / d; y -= q * q + q + q + 1; } if (k % 2) a += y; else b += y; }
      if (s + i < this.l.length) { const x = fl.low(a * 0.8 + b * 0.35) * e * gain, z = fr.low(b * 0.8 + a * 0.35) * e * gain; this.l[s + i] += x * gl; this.r[s + i] += z * gr; }
    } return this;
  }
  /** A soft bell: a sine shaken by another. */
  bell(t: number, f: number, gain: number, decay: number, pan = 0, index = 1.6) { const o = Math.floor(t * SR), n = Math.min(this.l.length - o, Math.floor(decay * 6 * SR)), [gl, gr] = this.pan(pan); for (let i = 0; i < n; i++) { const u = i / SR; this.put(o + i, Math.sin(6.2832 * f * u + index * Math.exp(-u / (decay * 0.35)) * Math.sin(6.2832 * f * 3.0 * u)) * Math.exp(-u / decay) * gain * Math.min(1, i / 40), gl, gr); } return this; }
  /** A room of the given length laid over everything so far. */
  room(wet: number, sec: number, damp = 0.4) {
    const N = [1327, 1693, 2039, 2399, 2789, 3163], line = N.map((n) => new Float32Array(n)), w = N.map(() => 0), z = N.map(() => 0), g = N.map((n) => Math.pow(0.001, n / SR / sec));
    for (let i = 0; i < this.l.length; i++) { const L = this.l[i], R = this.r[i]; let sum = 0, a = 0, b = 0; for (let k = 0; k < 6; k++) { const v = line[k][w[k]]; z[k] += (v - z[k]) * (1 - damp); sum += z[k]; if (k % 2) a += z[k]; else b += z[k]; } sum /= 3; for (let k = 0; k < 6; k++) { line[k][w[k]] = (k % 2 ? L : R) * 0.5 + (z[k] - sum) * g[k]; w[k] = (w[k] + 1) % N[k]; } this.l[i] = L + a * wet; this.r[i] = R + b * wet; } return this;
  }
  drive(k: number) { for (const c of [this.l, this.r]) for (let i = 0; i < c.length; i++) c[i] = Math.tanh(c[i] * k); return this; }
  /** Sets the loudest sample, takes off the offset and fades the end. */
  done(peak: number): Stereo { let m = 1e-9; for (const c of [this.l, this.r]) { let x = 0, y = 0; for (let i = 0; i < c.length; i++) { const v = c[i]; y = v - x + 0.9985 * y; x = v; c[i] = y; m = Math.max(m, Math.abs(y)); } } const n = this.l.length, f = Math.min(n, 1200); for (const c of [this.l, this.r]) for (let i = 0; i < n; i++) c[i] *= (peak / m) * (i > n - f ? (n - i) / f : 1); return this; }
}
const D = 146.83, hz = (m: number) => 440 * Math.pow(2, (m - 69) / 12);

/** name -> the painter; r is seeded so that a sound is the same every time. */
export const SOUNDS = {
  crash1: (r) => new Paint(0.5, r).thump(0, 150, 85, 0.02, 0.06, 0.9).metal(0, 320, 2600, 9, 0.05, 0.9).air(0, 0.3, 'band', 2600, 900, 0.7, 0.5, 0.001, 0.05).air(0.02, 0.4, 'high', 5200, 4000, 0.7, 0.1, 0.01, 0.09).done(0.8),
  crash2: (r) => new Paint(1.1, r).thump(0, 170, 58, 0.03, 0.12, 1.3, 2.4).metal(0, 180, 3200, 16, 0.09, 1.3).metal(0.045, 260, 4200, 10, 0.06, 0.8, 0.3).metal(0.11, 300, 2600, 8, 0.07, 0.5, -0.4).air(0, 0.7, 'band', 1900, 420, 0.6, 1.1, 0.001, 0.1).air(0.03, 0.5, 'high', 4200, 6500, 0.7, 0.2, 0.004, 0.09).glass(0.05, 0.6, 7, 0.3).room(0.2, 0.7).drive(1.3).done(0.9),
  crash3: (r) => new Paint(2.4, r).thump(0, 210, 38, 0.05, 0.26, 1.9, 3.4).thump(0.07, 120, 46, 0.04, 0.16, 1).metal(0, 110, 2400, 22, 0.17, 1.7).metal(0.06, 190, 3800, 16, 0.1, 1.2, -0.3).metal(0.15, 240, 3200, 12, 0.12, 0.8, 0.4).metal(0.34, 380, 5200, 8, 0.07, 0.4, 0.5).air(0, 1.2, 'band', 1500, 240, 0.5, 1.9, 0.001, 0.16).air(0.05, 0.9, 'high', 3600, 6800, 0.7, 0.35, 0.01, 0.16).glass(0.08, 1.5, 34, 0.42).room(0.35, 1.3).drive(1.5).done(0.95),
  boom: (r) => new Paint(1.6, r).thump(0, 90, 34, 0.08, 0.34, 1.4, 2).air(0, 1.4, 'low', 900, 90, 0.7, 0.9, 0.004, 0.26).room(0.25, 1.1).done(0.8),
  whoosh: (r) => new Paint(0.7, r).air(0, 0.62, 'band', 900, 380, 1.1, 1, 0.2, 0.1).air(0.05, 0.5, 'band', 2600, 900, 0.8, 0.5, 0.16, 0.08).air(0, 0.6, 'low', 160, 90, 0.8, 0.5, 0.2, 0.12).done(0.7),
  crank: (r) => { const p = new Paint(0.46, r); for (let i = 0; i < 3; i++) { const t = 0.02 + i * 0.13; p.saws(t, 0.075, 96 - i * 5, 0.13, { attack: 0.02, release: 0.05, cut: 500, peak: 1500, open: 0.03, spread: 0.02, slide: -0.2 }).air(t, 0.1, 'band', 480, 300, 1.5, 0.5, 0.02, 0.03).thump(t + 0.05, 90, 62, 0.02, 0.035, 0.5); } return p.metal(0, 900, 3600, 5, 0.012, 0.6).done(0.62); },
  catch: (r) => { const p = new Paint(0.8, r); let t = 0; for (let i = 0; i < 9; i++) { p.thump(t, 150, 68, 0.012, 0.03, 0.8 + 0.3 * r.unit(), 3).air(t, 0.08, 'band', 700, 260, 0.8, 0.8, 0.002, 0.022); t += 0.085 - i * 0.0062; } return p.air(0.1, 0.65, 'band', 260, 900, 1, 0.5, 0.35, 0.12).drive(1.6).done(0.7); },
  stall: (r) => { const p = new Paint(1.1, r); let t = 0; for (let i = 0; i < 6; i++) { p.thump(t, 105 - i * 9, 48, 0.02, 0.04, 1 - i * 0.12, 2.4).metal(t, 220, 1200, 5, 0.03, 0.4 * (1 - i * 0.12)); t += 0.075 + i * 0.034; } return p.air(0.55, 0.5, 'band', 1300, 500, 0.8, 0.16, 0.05, 0.14).room(0.12, 0.4).done(0.75); },
  misfire: (r) => { const p = new Paint(0.8, r).thump(0, 260, 62, 0.018, 0.075, 1.5, 4).air(0, 0.3, 'band', 1100, 260, 0.6, 1.7, 0.0008, 0.035); for (let i = 0; i < 5; i++) p.air(0.07 + r.unit() * 0.26, 0.08, 'band', 1600, 500, 0.8, 0.6 * r.unit(), 0.001, 0.012); return p.room(0.4, 0.8).drive(1.8).done(0.9); },
  puncture: (r) => new Paint(1.3, r).thump(0, 320, 70, 0.012, 0.06, 1.5, 3).air(0, 0.14, 'high', 1400, 900, 0.7, 1.2, 0.0006, 0.022).air(0.015, 1.2, 'band', 5200, 2100, 1.1, 0.55, 0.01, 0.34).metal(0.01, 1900, 6400, 6, 0.03, 0.4).room(0.15, 0.6).done(0.9),
  smoke: (r) => new Paint(2, r).metal(0, 420, 2200, 7, 0.035, 0.9).thump(0, 180, 95, 0.02, 0.05, 0.8).air(0.06, 1.9, 'band', 3400, 1700, 0.6, 0.7, 0.03, 0.55).air(0.06, 1.7, 'low', 420, 200, 0.7, 0.5, 0.08, 0.5).done(0.6),
  breaker: (r) => { const p = new Paint(3.4, r).saws(0, 0.75, 92, 0.2, { attack: 0.3, release: 0.2, cut: 260, peak: 1100, open: 0.6, spread: 0.05, vib: 0.05, slide: 0.35 }).metal(0.1, 240, 1300, 6, 0.3, 0.5); for (let i = 0; i < 12; i++) { const t = 0.75 + 1.3 * Math.pow(r.unit(), 1.5); p.metal(t, 120, 2600, 9, 0.18, 1.1 * r.unit() + 0.2, r.bipolar() * 0.7).thump(t, 130, 44, 0.03, 0.12, 0.9 * r.unit(), 2); } return p.thump(0.85, 150, 32, 0.07, 0.4, 1.9, 3).air(0.8, 2.3, 'low', 1300, 170, 0.6, 1.5, 0.04, 0.55).glass(0.95, 1.4, 14, 0.22).room(0.4, 1.7).drive(1.3).done(0.95); },
  horn: (r) => new Paint(0.62, r).saws(0, 0.46, 415, 0.2, { attack: 0.012, release: 0.06, cut: 1500, peak: 2900, open: 0.02, voices: 2, spread: 0.003 }).saws(0, 0.46, 523, 0.18, { attack: 0.012, release: 0.06, cut: 1500, peak: 2900, open: 0.02, voices: 2, spread: 0.003 }).room(0.12, 0.5).done(0.6),
  farHorn: (r) => new Paint(1.7, r).saws(0.05, 0.4, 392, 0.2, { attack: 0.03, release: 0.12, cut: 700, peak: 900, open: 0.05, voices: 2 }).saws(0.05, 0.4, 494, 0.16, { attack: 0.03, release: 0.12, cut: 700, peak: 900, open: 0.05, voices: 2 }).room(0.9, 1.7, 0.6).done(0.35),
  train: (r) => { const p = new Paint(5.4, r); for (const [t, d] of [[0, 1.5], [1.9, 0.8]]) for (const f of [311, 370, 415, 494, 622]) p.saws(t, d, f, 0.08, { attack: 0.12, release: 0.3, cut: 500, peak: 760, open: 0.2, voices: 2, spread: 0.006 }); return p.room(1.1, 2.8, 0.7).done(0.35); },
  nitro: (r) => new Paint(0.55, r).thump(0, 140, 52, 0.04, 0.1, 1.2, 2).air(0, 0.5, 'band', 500, 2600, 0.8, 0.9, 0.02, 0.13).metal(0, 1400, 4200, 4, 0.02, 0.35).done(0.7),
  door: (r) => new Paint(0.55, r).metal(0, 1100, 3400, 4, 0.014, 0.5).thump(0.012, 125, 72, 0.02, 0.055, 1.3, 1.6).metal(0.014, 190, 900, 7, 0.045, 0.6).air(0.01, 0.2, 'low', 700, 240, 0.7, 0.7, 0.002, 0.04).done(0.65),
  bagIn: (r) => new Paint(1, r).thump(0, 110, 60, 0.02, 0.06, 1, 1.6).air(0, 0.22, 'band', 900, 400, 0.6, 0.7, 0.008, 0.05).metal(0.33, 1100, 3400, 4, 0.014, 0.5).thump(0.34, 130, 70, 0.02, 0.06, 1.4, 1.8).metal(0.34, 190, 900, 7, 0.05, 0.7).done(0.75),
  fuel: (r) => { const p = new Paint(1.3, r).metal(0, 700, 2800, 6, 0.025, 0.8).thump(0, 150, 90, 0.02, 0.04, 0.6); for (let i = 0; i < 16; i++) { const f = 240 + 180 * r.unit() + i * 12; p.strike(0.12 + i * 0.062 + r.unit() * 0.02, [[f, 0.5, 0.03], [f * 1.7, 0.2, 0.02]], 0.5, 0, 0.35); } return p.air(0.1, 1, 'band', 700, 1200, 0.8, 0.25, 0.1, 0.4).metal(1.08, 900, 3600, 5, 0.02, 0.7).done(0.55); },
  spray: (r) => { const p = new Paint(1.7, r); for (let i = 0; i < 5; i++) p.metal(i * 0.075, 2300, 6200, 4, 0.012, 0.5, r.bipolar() * 0.3); return p.air(0.46, 0.5, 'high', 3200, 3600, 0.7, 0.5, 0.02, 0.4, -0.4).air(1.0, 0.62, 'high', 3000, 3700, 0.7, 0.5, 0.02, 0.4, 0.4).room(0.15, 0.5).done(0.45); },
  // money: a riffle of notes, then three small coins, no bell
  cash: (r) => { const p = new Paint(0.95, r); for (let i = 0; i < 9; i++) p.air(i * 0.027, 0.03, 'band', 3200 + 900 * r.unit(), 2100, 1.1, 0.7, 0.003, 0.007, -0.3 + i * 0.07); for (const [t, f] of [[0.27, 3300], [0.34, 4150], [0.43, 4950]]) p.strike(t, [[f, 0.4, 0.09], [f * 1.51, 0.22, 0.06], [f * 2.27, 0.12, 0.03]], 0.4, 0.2); return p.room(0.12, 0.5).done(0.5); },
  tap: (r) => new Paint(0.08, r).strike(0, [[1850, 0.5, 0.006], [820, 0.6, 0.009]], 0.8).air(0, 0.02, 'high', 4000, 4000, 0.7, 0.25, 0.0005, 0.003).done(0.28),
  deny: (r) => new Paint(0.34, r).thump(0, 170, 118, 0.02, 0.035, 0.9).thump(0.11, 150, 98, 0.02, 0.05, 1).done(0.45),
  equip: (r) => { const p = new Paint(0.75, r); for (let i = 0; i < 9; i++) p.metal(i * 0.03, 1500, 5200, 4, 0.01, 0.7).thump(i * 0.03, 210, 130, 0.01, 0.012, 0.5); return p.metal(0.36, 380, 2600, 10, 0.06, 1.3).thump(0.36, 160, 80, 0.02, 0.05, 1.1).room(0.18, 0.5).done(0.6); },
  radio: (r) => { const p = new Paint(0.75, r).air(0, 0.07, 'band', 1900, 1900, 1, 0.8, 0.002, 0.03); for (let i = 0; i < 7; i++) p.saws(0.09 + i * 0.062, 0.035 + 0.02 * r.unit(), 130 + 50 * r.unit(), 0.16, { attack: 0.008, release: 0.02, cut: 600 + 1500 * r.unit(), peak: 1800, open: 0.02, voices: 1 }); return p.air(0.56, 0.12, 'band', 2300, 1500, 1, 0.9, 0.002, 0.035).drive(2.2).done(0.32); },
  // tension and release
  braam: (r) => { const p = new Paint(3.6, r).thump(0, 80, 36, 0.05, 0.7, 1.2, 2); for (const m of [26, 38, 45, 50]) p.saws(0, 1.7, hz(m), m < 30 ? 0.3 : 0.15, { attack: 0.03, release: 1.2, cut: 160, peak: m < 40 ? 1300 : 2100, open: 0.1, spread: 0.009, voices: 5, slide: 0.03 }); return p.room(0.55, 2.4, 0.5).drive(1.25).done(0.85); },
  heat: (r) => new Paint(1.3, r).thump(0, 95, 55, 0.03, 0.2, 1, 2).saws(0, 0.35, D / 2, 0.2, { attack: 0.008, release: 0.5, cut: 200, peak: 1500, open: 0.03, voices: 4, spread: 0.008 }).saws(0, 0.3, D * 1.0595, 0.07, { attack: 0.008, release: 0.4, cut: 300, peak: 1700, open: 0.03, voices: 3 }).room(0.35, 1.1).done(0.6),
  clear: (r) => { const p = new Paint(2.6, r); [62, 69, 74, 76].forEach((m, i) => p.saws(i * 0.05, 0.9, hz(m), 0.09, { attack: 0.3, release: 1.1, cut: 400, peak: 1700, open: 0.45, voices: 4, pan: (i - 1.5) * 0.4 })); return p.bell(0.35, hz(81), 0.09, 0.5, 0.3).room(0.6, 2).done(0.42); },
  drop: (r) => { const p = new Paint(1.7, r).thump(0, 120, 70, 0.02, 0.06, 0.8); p.bell(0.05, hz(74), 0.3, 0.32, -0.2).bell(0.15, hz(81), 0.28, 0.45, 0.2).bell(0.15, hz(69), 0.14, 0.4); return p.room(0.35, 1.4).done(0.5); },
  gate: (r) => new Paint(1.2, r).bell(0, hz(76), 0.3, 0.2, -0.3).bell(0.09, hz(83), 0.3, 0.35, 0.3).air(0, 0.5, 'band', 700, 2600, 1, 0.3, 0.09, 0.12).room(0.35, 1.1).done(0.45),
  count: (r) => new Paint(0.9, r).thump(0, 190, D / 2, 0.02, 0.17, 1.2, 1.6).strike(0, [[D * 2, 0.4, 0.12], [D * 4.02, 0.16, 0.06]], 0.8).air(0, 0.1, 'band', 1800, 900, 0.8, 0.4, 0.001, 0.02).room(0.25, 0.8).done(0.65),
  go: (r) => { const p = new Paint(1.9, r).thump(0, 240, D / 4, 0.03, 0.3, 1.4, 2); for (const m of [50, 57, 62, 69]) p.saws(0, 0.4, hz(m), 0.14, { attack: 0.006, release: 0.7, cut: 500, peak: 4200, open: 0.03, voices: 5, spread: 0.007 }); return p.air(0, 0.7, 'high', 2600, 6500, 0.7, 0.3, 0.002, 0.16).room(0.35, 1.4).done(0.8); },
  // the jackpot: the air is sucked in, the floor drops, brass opens over D minor to a broad D major, glints fall through the hall
  jackpot: (r) => {
    const p = new Paint(5.6, r).air(0, 0.62, 'band', 300, 3800, 0.8, 0.8, 0.6, 0.02).saws(0, 0.55, hz(38), 0.13, { attack: 0.5, release: 0.05, cut: 200, peak: 1700, open: 0.55, voices: 5, slide: 0.12 });
    p.thump(0.62, 110, 36.7, 0.06, 0.75, 1.4, 1.8).air(0.62, 1.4, 'high', 2600, 6400, 0.7, 0.34, 0.002, 0.3);
    const chord = (t: number, d: number, ms: number[], g: number, peak: number) => ms.forEach((m, i) => p.saws(t, d, hz(m), g * (m < 50 ? 1.5 : 1), { attack: 0.03, release: 1.3, cut: 380, peak, open: 0.16, voices: 5, spread: 0.006, vib: 0.0025, pan: ((i % 3) - 1) * 0.55 }));
    chord(0.62, 0.68, [38, 50, 57, 62, 65, 69], 0.085, 2300); chord(1.4, 1.9, [38, 45, 50, 57, 62, 66, 69, 74, 76], 0.085, 3400); p.thump(1.4, 95, 36.7, 0.05, 0.8, 1.1, 1.8);
    [74, 78, 81, 86, 88, 93, 90, 86, 93, 98].forEach((m, i) => p.bell(1.5 + i * 0.115, hz(m), 0.075 * (1 - i * 0.05), 0.55, i % 2 ? 0.6 : -0.6, 1.1)); return p.room(0.55, 2.8, 0.35).drive(1.1).done(0.9);
  },
  win: (r) => { const p = new Paint(4.2, r).thump(0, 110, 36.7, 0.05, 0.6, 1.3, 1.8); [[0, 0.32, [50, 57, 62, 66]], [0.42, 0.32, [48, 55, 64, 67]], [0.84, 1.5, [50, 57, 62, 66, 69, 74]]].forEach(([t, d, ms]) => (ms as number[]).forEach((m, i) => p.saws(t as number, d as number, hz(m), 0.1, { attack: 0.02, release: 0.9, cut: 420, peak: 3000, open: 0.1, voices: 5, spread: 0.006, pan: ((i % 3) - 1) * 0.5 }))); return p.thump(0.84, 95, 36.7, 0.05, 0.7, 1.1, 1.8).room(0.45, 2.3).drive(1.1).done(0.85); },
  safe: (r) => { const p = new Paint(4.4, r).thump(0, 90, 40, 0.05, 0.5, 1, 1.6); [38, 50, 57, 62, 66, 69, 76].forEach((m, i) => p.saws(i * 0.06, 1.5, hz(m), 0.08, { attack: 0.35, release: 1.6, cut: 320, peak: 1900, open: 0.7, voices: 5, pan: ((i % 3) - 1) * 0.55 })); return p.bell(0.9, hz(81), 0.07, 0.8, 0.4).bell(1.05, hz(86), 0.06, 0.9, -0.4).room(0.6, 2.8).done(0.7); },
  lost: (r) => { const p = new Paint(4, r).thump(0, 120, 29, 0.09, 0.8, 1.6, 2.2).air(0, 1.4, 'low', 600, 80, 0.7, 0.9, 0.003, 0.35); for (const m of [26, 38, 41, 44]) p.saws(0.03, 1.2, hz(m), 0.14, { attack: 0.02, release: 1.6, cut: 140, peak: 900, open: 0.08, voices: 5, spread: 0.01, slide: 0.06 }); for (const t of [1.25, 1.42]) for (let i = 0; i < 5; i++) p.metal(t + i * 0.017, 2300, 6800, 4, 0.02, 0.22, 0.2); return p.room(0.55, 2.4, 0.5).done(0.85); },
  // weather: the torn crack of a close strike and the roll after it; the far one is only the roll; a wheel into a puddle
  thunder: (r) => { const p = new Paint(7, r).air(0, 0.5, 'high', 2600, 900, 0.7, 1, 0.001, 0.05); for (let i = 0; i < 9; i++) p.air(0.03 + r.unit() * 0.4, 0.35, 'band', 2400 * (0.5 + r.unit()), 300, 0.7, 0.9 * r.unit() + 0.2, 0.001, 0.05, r.bipolar() * 0.5); p.thump(0.05, 95, 30, 0.12, 0.5, 1.5, 2.4); for (let i = 0; i < 12; i++) { const t = 0.25 + 4.6 * Math.pow(r.unit(), 1.3); p.air(t, 2, 'low', 260 - t * 28, 45, 0.6, (1.9 - t * 0.28) * (0.4 + 0.6 * r.unit()), 0.08 + 0.1 * r.unit(), 0.42, r.bipolar() * 0.7); } return p.room(0.5, 2.6, 0.7).drive(1.4).done(0.95); },
  thunderFar: (r) => { const p = new Paint(9, r); for (let i = 0; i < 17; i++) { const t = 6.4 * Math.pow(r.unit(), 1.15); p.air(t, 2.4, 'low', 150 - t * 11, 36, 0.6, (1.5 - t * 0.16) * (0.35 + 0.65 * r.unit()), 0.16 + 0.2 * r.unit(), 0.55, r.bipolar() * 0.7); } return p.room(0.6, 3, 0.8).done(0.8); },
  // heard from outside, a deep one and a shallow one; from the driver's seat; with a lump of it on the windscreen
  splash: (r) => new Paint(1.9, r).puddle(0.95, 0, 0).done(0.6), splashLow: (r) => new Paint(1.3, r).puddle(0.35, 0, 0).done(0.5),
  splashIn: (r) => new Paint(1.8, r).puddle(0.85, 1, 0).done(0.6), splashGlass: (r) => new Paint(1.9, r).puddle(0.95, 1, 0.9).done(0.7),
} satisfies Record<string, (r: DspRandom) => Stereo>;
export type SoundName = keyof typeof SOUNDS;
export const paintSound = (n: SoundName, seed = 1): Stereo => SOUNDS[n](new DspRandom(seed * 101 + n.length * 7 + n.charCodeAt(0)));
