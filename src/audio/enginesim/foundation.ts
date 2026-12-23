// Engine-sim DSP foundation (Unity EngineSim/Core/Foundation, the C# port of the Swift EngineSimCore): Swift numeric
// semantics, the filters, the filter-design cache, the RNG, the Schroeder reverb, the waveguide, the bang/fizz split.
// Runs inside the AudioWorklet: no DOM, no allocation in steady state where the C# avoids it.

export const smin = (x: number, y: number) => (y < x ? y : x);
export const smax = (x: number, y: number) => (y >= x ? y : x);
export const sclamp = (x: number, lo: number, hi: number) => smin(smax(x, lo), hi);
/** Swift rounded(): half away from zero. */
export const srounded = (x: number) => (x < 0 ? -Math.round(-x) : Math.round(x));
export type BA = { b: number[]; a: number[] };

export class Biquad {
  b0 = 1; b1 = 0; b2 = 0; a1 = 0; a2 = 0;
  private s1 = 0; private s2 = 0;
  static identity() { return new Biquad(); }
  static of(b: number[], a: number[]) { const q = new Biquad(); q.setCoefficients(b, a); return q; }
  reset() { this.s1 = 0; this.s2 = 0; }
  setState(z1: number, z2 = 0) { this.s1 = z1; this.s2 = z2; }
  setCoefficients(b: number[], a: number[]) {
    const a0 = a.length > 0 ? a[0] : 1;
    this.b0 = (b.length > 0 ? b[0] : 0) / a0; this.b1 = (b.length > 1 ? b[1] : 0) / a0; this.b2 = (b.length > 2 ? b[2] : 0) / a0;
    this.a1 = (a.length > 1 ? a[1] : 0) / a0; this.a2 = (a.length > 2 ? a[2] : 0) / a0;
  }
  process1(x: number) {
    const y = this.b0 * x + this.s1;
    this.s1 = this.b1 * x - this.a1 * y + this.s2;
    this.s2 = this.b2 * x - this.a2 * y;
    return y;
  }
  process(buf: Float64Array, count = buf.length) {
    const b0 = this.b0, b1 = this.b1, b2 = this.b2, a1 = this.a1, a2 = this.a2;
    let s1 = this.s1, s2 = this.s2;
    for (let i = 0; i < count; i++) {
      const x = buf[i], y = b0 * x + s1;
      s1 = b1 * x - a1 * y + s2;
      s2 = b2 * x - a2 * y;
      buf[i] = y;
    }
    this.s1 = s1; this.s2 = s2;
  }
  clone() { const q = new Biquad(); Object.assign(q, this); return q; }
}

export class OnePole {
  b0 = 1; b1 = 0; a1 = 0;
  private s1 = 0;
  static identity() { return new OnePole(); }
  static of(b: number[], a: number[]) { const q = new OnePole(); q.setCoefficients(b, a); return q; }
  reset() { this.s1 = 0; }
  setCoefficients(b: number[], a: number[]) {
    const a0 = a.length > 0 ? a[0] : 1;
    this.b0 = (b.length > 0 ? b[0] : 0) / a0; this.b1 = (b.length > 1 ? b[1] : 0) / a0; this.a1 = (a.length > 1 ? a[1] : 0) / a0;
  }
  setNormalized(nb0: number, nb1: number, na1: number) { this.b0 = nb0; this.b1 = nb1; this.a1 = na1; }
  process1(x: number) {
    const y = this.b0 * x + this.s1;
    this.s1 = this.b1 * x - this.a1 * y;
    return y;
  }
  process(buf: Float64Array, count = buf.length) {
    const b0 = this.b0, b1 = this.b1, a1 = this.a1;
    let s1 = this.s1;
    for (let i = 0; i < count; i++) { const x = buf[i], y = b0 * x + s1; s1 = b1 * x - a1 * y; buf[i] = y; }
    this.s1 = s1;
  }
  clone() { const q = new OnePole(); Object.assign(q, this); return q; }
}

// ---------------------------------------------------------------- filter design
class Cx {
  constructor(readonly re: number, readonly im: number) {}
  get mag() { return Math.sqrt(this.re * this.re + this.im * this.im); }
  add(b: Cx) { return new Cx(this.re + b.re, this.im + b.im); }
  sub(b: Cx) { return new Cx(this.re - b.re, this.im - b.im); }
  mul(b: Cx) { return new Cx(this.re * b.re - this.im * b.im, this.re * b.im + this.im * b.re); }
  scale(s: number) { return new Cx(this.re * s, this.im * s); }
  div(b: Cx) { const d = b.re * b.re + b.im * b.im; return new Cx((this.re * b.re + this.im * b.im) / d, (this.im * b.re - this.re * b.im) / d); }
  sqrt() { const m = Math.sqrt(this.mag), th = Math.atan2(this.im, this.re) / 2; return new Cx(m * Math.cos(th), m * Math.sin(th)); }
}

export const FilterDesign = {
  butter(order: number, wn: number, btype = 'low'): BA {
    const w = smin(smax(wn, 1e-6), 0.999999), k = Math.tan((Math.PI * w) / 2);
    if (order <= 1) {
      const a = [1, (k - 1) / (k + 1)];
      const b = btype === 'high' ? [1 / (k + 1), -1 / (k + 1)] : [k / (k + 1), k / (k + 1)];
      return { b, a };
    }
    const k2 = k * k, r2 = Math.SQRT2, d = 1 + r2 * k + k2;
    const a = [1, (2 * (k2 - 1)) / d, (1 - r2 * k + k2) / d];
    const b = btype === 'high' ? [1 / d, -2 / d, 1 / d] : [k2 / d, (2 * k2) / d, k2 / d];
    return { b, a };
  },
  bandpassSections(order: number, low: number, high: number): BA[] {
    const o1 = Math.tan((Math.PI * low) / 2), o2 = Math.tan((Math.PI * high) / 2);
    const bw = o2 - o1, o0sq = o1 * o2;
    const sections: BA[] = [];
    for (let k = 0; k < order; k++) {
      const theta = (Math.PI * (2 * k + order + 1)) / (2 * order);
      const p = new Cx(Math.cos(theta), Math.sin(theta));
      const half = p.scale(bw / 2);
      const root = half.mul(half).sub(new Cx(o0sq, 0)).sqrt();
      for (const s of [half.add(root), half.sub(root)]) {
        if (!(s.im >= 0)) continue;
        const z = new Cx(1 + s.re, s.im).div(new Cx(1 - s.re, -s.im));
        sections.push({ b: [1, 0, -1], a: [1, -2 * z.re, z.re * z.re + z.im * z.im] });
      }
    }
    const w0 = (2 * Math.atan(Math.sqrt(o0sq))) / Math.PI;
    const z0 = new Cx(Math.cos(Math.PI * w0), Math.sin(Math.PI * w0));
    let h = new Cx(1, 0);
    for (const s of sections) h = h.mul(evaluate(s.b, z0).div(evaluate(s.a, z0)));
    const g = 1 / h.mag;
    if (sections.length > 0) sections[0] = { b: sections[0].b.map((v) => v * g), a: sections[0].a };
    return sections;
  },
  bandpass(order: number, low: number, high: number): BA {
    let b = [1], a = [1];
    for (const s of FilterDesign.bandpassSections(order, low, high)) { b = convolve(b, s.b); a = convolve(a, s.a); }
    return { b, a };
  },
  peaking(f0: number, q: number, gainDB: number, rate: number): BA {
    const A = Math.pow(10, gainDB / 40), w0 = (2 * Math.PI * f0) / rate, alpha = Math.sin(w0) / (2 * q), cw = Math.cos(w0);
    const a0 = 1 + alpha / A;
    return { b: [(1 + alpha * A) / a0, (-2 * cw) / a0, (1 - alpha * A) / a0], a: [1, (-2 * cw) / a0, (1 - alpha / A) / a0] };
  },
};
function evaluate(c: number[], z: Cx) {
  let acc = new Cx(0, 0), zi = new Cx(1, 0);
  const zinv = new Cx(1, 0).div(z);
  for (const coeff of c) { acc = acc.add(zi.scale(coeff)); zi = zi.mul(zinv); }
  return acc;
}
export function convolve(x: number[], y: number[]) {
  const o = new Array(x.length + y.length - 1).fill(0);
  for (let i = 0; i < x.length; i++) for (let j = 0; j < y.length; j++) o[i + j] += x[i] * y[j];
  return o;
}

/** Filter designs keyed by 8 Hz buckets (the first call's exact frequency is what the bucket keeps). */
export class FilterCache {
  private store = new Map<string, BA>();
  constructor(readonly sampleRate: number) {}
  butter(order: number, fc: number, btype = 'low'): BA {
    const f = smin(smax(fc, 20), this.sampleRate * 0.49);
    const key = `bw|${order}|${Math.trunc(f / 8)}|${btype}`;
    const hit = this.store.get(key);
    if (hit) return hit;
    if (this.store.size > 800) this.store.clear();
    const ba = FilterDesign.butter(order, f / (this.sampleRate / 2), btype);
    this.store.set(key, ba);
    return ba;
  }
  peaking(f0: number, q: number, gainDB: number): BA {
    const key = `pk|${Math.trunc(f0 / 8)}|${Math.trunc(q * 10)}|${srounded(gainDB * 4)}`;
    const hit = this.store.get(key);
    if (hit) return hit;
    if (this.store.size > 800) this.store.clear();
    const ba = FilterDesign.peaking(smax(f0, 20), smax(q, 0.05), gainDB, this.sampleRate);
    this.store.set(key, ba);
    return ba;
  }
}

/** xoshiro128** (32-bit) + Box-Muller. Not the C#'s 64-bit xoshiro256**: same statistics, no BigInt on the audio thread. */
export class PortableRNG {
  private s = new Uint32Array(4);
  private spare = 0; private hasSpare = false;
  constructor(seed: number) {
    let x = (seed >>> 0) ^ 0x9e3779b9;
    for (let i = 0; i < 4; i++) {
      x = (x + 0x9e3779b9) >>> 0;
      let z = x;
      z = Math.imul(z ^ (z >>> 16), 0x85ebca6b) >>> 0;
      z = Math.imul(z ^ (z >>> 13), 0xc2b2ae35) >>> 0;
      this.s[i] = (z ^ (z >>> 16)) >>> 0;
    }
    if (!(this.s[0] | this.s[1] | this.s[2] | this.s[3])) this.s[0] = 1;
  }
  private next() {
    const s = this.s;
    const r = Math.imul(rotl(Math.imul(s[1], 5), 7), 9) >>> 0;
    const t = s[1] << 9;
    s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3];
    s[2] ^= t;
    s[3] = rotl(s[3], 11);
    return r;
  }
  uniform() { return this.next() * 2.3283064365386963e-10; }
  normal() {
    if (this.hasSpare) { this.hasSpare = false; return this.spare; }
    let u1: number;
    do { u1 = this.uniform(); } while (u1 <= 0);
    const u2 = this.uniform(), r = Math.sqrt(-2 * Math.log(u1));
    this.spare = r * Math.sin(2 * Math.PI * u2); this.hasSpare = true;
    return r * Math.cos(2 * Math.PI * u2);
  }
  standardNormal(dst: Float64Array, n = dst.length) { for (let i = 0; i < n; i++) dst[i] = this.normal(); }
  random(dst: Float64Array, n = dst.length) { for (let i = 0; i < n; i++) dst[i] = this.uniform(); }
}
const rotl = (x: number, k: number) => ((x << k) | (x >>> (32 - k))) >>> 0;

/** An integer delay line, floored and never under one sample, re-set every block (MufflerStage's BlockDelay). */
export class BlockDelay {
  private buf: Float64Array;
  private wp = 0;
  constructor(maxDelay: number) { this.buf = new Float64Array(Math.max(maxDelay, 1) + 4); }
  process(x: Float64Array, delay: number, dst: Float64Array) {
    const n = x.length, N = this.buf.length, buf = this.buf;
    const d = Math.trunc(smin(smax(delay, 1), N - 2));
    for (let i = 0; i < n; i++) buf[(this.wp + i) % N] = x[i];
    for (let i = 0; i < n; i++) dst[i] = buf[(((this.wp + i - d) % N) + N) % N];
    this.wp = (this.wp + n) % N;
  }
}

const MATERIALS: Record<string, [number, number, number]> = {
  steel: [200, 7850, 0.0016], mild_steel: [200, 7850, 0.0016], stainless: [193, 8000, 0.0009], '304': [193, 8000, 0.0009],
  '321': [193, 8000, 0.0009], '321ss': [193, 8000, 0.0009], '321ti': [150, 6200, 0.0006], ss: [193, 8000, 0.0009],
  titanium: [116, 4500, 0.0004], ti: [116, 4500, 0.0004], inconel: [205, 8440, 0.002], aluminium: [69, 2700, 0.0002],
  aluminum: [69, 2700, 0.0002], iron: [110, 7200, 0.012], cast_iron: [110, 7200, 0.012], ceramic: [300, 3800, 0.004],
  ceramic_coated: [300, 3800, 0.004], cgi: [145, 7100, 0.006], compacted_graphite: [145, 7100, 0.006],
  magnesium: [45, 1800, 0.001], mag: [45, 1800, 0.001],
};
/** (frequency factor, ring gain, Q factor) of a wall material (ExitStage's WallMaterial). */
export function wallAcoustics(name: string | null | undefined) {
  const m = (name && MATERIALS[name]) || MATERIALS.steel;
  return { mf: Math.sqrt((m[0] * 1e9) / m[1]) / (5.048 * 1000), gain: Math.pow(7850 / m[1], 0.3), q: Math.pow(0.0016 / m[2], 0.3) };
}

// ---------------------------------------------------------------- reverb
class Comb {
  private y: Float64Array; private r = 0;
  constructor(D: number, private g: number) { this.y = new Float64Array(Math.max(D, 1)); }
  processAdd(x: Float64Array, acc: Float64Array, n: number) {
    const y = this.y, N = y.length, g = this.g;
    let k = this.r;
    for (let i = 0; i < n; i++) { const o = x[i] + g * y[k]; y[k] = o; acc[i] += o; if (++k === N) k = 0; }
    this.r = k;
  }
}
class Allpass {
  private xs: Float64Array; private ys: Float64Array; private r = 0;
  constructor(D: number, private g: number) { this.xs = new Float64Array(Math.max(D, 1)); this.ys = new Float64Array(Math.max(D, 1)); }
  process(buf: Float64Array, n: number) {
    const xs = this.xs, ys = this.ys, N = xs.length, g = this.g;
    let k = this.r;
    for (let i = 0; i < n; i++) { const xi = buf[i], o = -g * xi + xs[k] + g * ys[k]; xs[k] = xi; ys[k] = o; buf[i] = o; if (++k === N) k = 0; }
    this.r = k;
  }
}
/** Schroeder reverb: four parallel combs into two series all-passes (each cavity in the chain rings with one). */
export class Reverb {
  private combs: Comb[]; private aps: Allpass[];
  private acc = new Float64Array(0);
  constructor(sampleRate: number, public mix = 0.16, room = 1, feedback = 0.78, block = 256) {
    const sc = (sampleRate / 44100) * room;
    this.combs = [1557, 1617, 1491, 1422].map((p) => new Comb(Math.max(Math.trunc(p * sc), block + 1), feedback));
    this.aps = [556, 441].map((p) => new Allpass(Math.max(Math.trunc(p * sc), block + 1), 0.5));
  }
  process(x: Float64Array, dst: Float64Array) {
    const n = x.length;
    if (this.acc.length !== n) this.acc = new Float64Array(n); else this.acc.fill(0);
    const acc = this.acc;
    for (const c of this.combs) c.processAdd(x, acc, n);
    const inv = 1 / this.combs.length;
    for (let k = 0; k < n; k++) acc[k] *= inv;
    for (const a of this.aps) a.process(acc, n);
    const m = this.mix;
    for (let k = 0; k < n; k++) dst[k] = (1 - m) * x[k] + m * acc[k];
  }
}

/** One exhaust pipe as a lossy feedback comb, y[n] = x[n] + s*g*LP(y[n-D]). */
export class ExhaustWaveguide {
  private maxD: number; private hist: Float64Array;
  private lp = OnePole.identity(); private lpA = -1;
  private ext = new Float64Array(0); private delayed = new Float64Array(0);
  constructor(maxDelay = 2600) { this.maxD = Math.max(maxDelay, 8); this.hist = new Float64Array(this.maxD); }
  process(x: Float64Array, D: number, g: number, s: number, a: number, dst: Float64Array) {
    const n = x.length, maxD = this.maxD, d = Math.min(Math.max(D, 4), maxD);
    if (this.ext.length !== maxD + n) this.ext = new Float64Array(maxD + n);
    if (this.delayed.length < d) this.delayed = new Float64Array(maxD);
    const ext = this.ext, delayed = this.delayed;
    ext.set(this.hist, 0);
    const sg = s * g, useLP = a > 0;
    if (useLP && a !== this.lpA) { this.lp.setNormalized(1 - a, 0, -a); this.lpA = a; }
    let p = 0;
    while (p < n) {
      const seg = Math.min(d, n - p), d0 = maxD + p - d;
      for (let i = 0; i < seg; i++) delayed[i] = ext[d0 + i];
      if (useLP) this.lp.process(delayed, seg);
      for (let i = 0; i < seg; i++) ext[maxD + p + i] = x[p + i] + sg * delayed[i];
      p += seg;
    }
    this.hist.set(ext.subarray(ext.length - maxD));
    dst.set(ext.subarray(maxD, maxD + n));
  }
}

const sameDesign = (x: number[] | null, y: number[]) => !!x && x.length === y.length && x.every((v, i) => v === y[i]);

/** Splits the raw pulse train into the tonal BANG and the pulse-gated turbulent FIZZ. */
export class BangFizz {
  private bipolar: Biquad[]; private bipolarB: (number[] | null)[]; private bipolarA: (number[] | null)[];
  useBipolar = true; useNoise = true;
  private e = new Float64Array(0); private noise = new Float64Array(0); private acp = new Float64Array(0);
  constructor(private nchan: number, private nCylinders: number, readonly sampleRate: number, private cache: FilterCache) {
    this.bipolar = Array.from({ length: nchan }, () => Biquad.identity());
    this.bipolarB = new Array(nchan).fill(null); this.bipolarA = new Array(nchan).fill(null);
  }
  processInto(chans: Float64Array[], strength: number, rpm: number, degPerSample: number, rng: PortableRNG, bang: Float64Array[], fizz: Float64Array[]) {
    const frames = chans.length > 0 ? chans[0].length : 0;
    if (this.e.length !== frames) { this.e = new Float64Array(frames); this.noise = new Float64Array(frames); this.acp = new Float64Array(frames); }
    const e = this.e, noise = this.noise, acp = this.acp;
    for (let ci = 0; ci < this.nchan; ci++) {
      const src = chans[ci];
      for (let i = 0; i < frames; i++) e[i] = src[i] * strength;
      rng.standardNormal(noise, frames);
      const bangC = bang[ci];
      for (let i = 0; i < frames; i++) bangC[i] = 0.55 * e[i];
      if (this.useBipolar && degPerSample > 1e-12) {
        const fireN = (rpm * this.nCylinders) / 120;
        const mAC = smin(smax((900 - fireN) / 600, 0), 1);
        if (mAC > 1e-3) {
          const ba = this.cache.butter(1, smin(smax(0.25 * fireN, 18), 70), 'high');
          if (!(sameDesign(this.bipolarB[ci], ba.b) && sameDesign(this.bipolarA[ci], ba.a))) {
            this.bipolar[ci].setCoefficients(ba.b, ba.a); this.bipolarB[ci] = ba.b; this.bipolarA[ci] = ba.a;
          }
          acp.set(bangC.subarray(0, frames));
          this.bipolar[ci].process(acp, frames);
          for (let i = 0; i < frames; i++) bangC[i] = mAC * acp[i] + (1 - mAC) * bangC[i];
        }
      }
      const nfl = this.useNoise ? 0.006 : 0.005, f = fizz[ci];
      for (let i = 0; i < frames; i++) f[i] = e[i] * noise[i] + nfl * noise[i];
    }
  }
}
