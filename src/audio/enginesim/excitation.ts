// Excitation stages (EngineSim/Core/Excitation, part 1): the engine block's sealing (BlockStage), the three exhaust
// waveguides per channel (PipeStage), the header's burble and steepening (HeaderStage), the overrun pops.

import { BA, Biquad, ExhaustWaveguide, FilterCache, FilterDesign, PortableRNG, Reverb, sclamp, smax, smin, srounded } from './foundation';
import { VoicingSetup } from './data';

export class BlockStage {
  private seal: number; private lid: Biquad; private ring1: Biquad; private ring2: Biquad;
  private bayPrev = 0; private st = new Float64Array(0);
  constructor(setup: VoicingSetup, sampleRate: number, cache: FilterCache) {
    this.seal = setup.BlkSeal ?? 0;
    const fc = setup.BlkFc ?? 800, f1 = setup.BlkF1 ?? 400, f2 = setup.BlkF2 ?? 900, q = setup.BlkQ ?? 1;
    const lp = FilterDesign.butter(2, fc / (sampleRate / 2), 'low');
    this.lid = Biquad.of(lp.b, lp.a);
    const r1 = cache.peaking(f1, q, 5), r2 = cache.peaking(f2, q * 0.8, 3);
    this.ring1 = Biquad.of(r1.b, r1.a); this.ring2 = Biquad.of(r2.b, r2.a);
  }
  processInto(combustion: Float64Array, sealedOut: Float64Array, bay: Float64Array) {
    const n = combustion.length;
    if (!(this.seal > 0)) {
      let prev = this.bayPrev;
      for (let i = 0; i < n; i++) { bay[i] = 0.5 * (0.5 * (combustion[i] + prev)); prev = combustion[i]; }
      this.bayPrev = n > 0 ? combustion[n - 1] : this.bayPrev;
      sealedOut.set(combustion);
      return;
    }
    if (this.st.length !== n) this.st = new Float64Array(n);
    const st = this.st, seal = this.seal;
    st.set(combustion);
    this.lid.process(st); this.ring1.process(st); this.ring2.process(st);
    for (let i = 0; i < n; i++) { sealedOut[i] = (1 - seal) * combustion[i] + seal * st[i]; bay[i] = seal * st[i]; }
  }
}

export class PipeStage {
  private primary: ExhaustWaveguide[]; private mid: ExhaustWaveguide[]; private total: ExhaustWaveguide[];
  private monoB: ExhaustWaveguide | null;
  useSeries = true;
  private exc = new Float64Array(0); private prim = new Float64Array(0); private midIn = new Float64Array(0); private midOut = new Float64Array(0);
  private tinBuf = new Float64Array(0); private tot = new Float64Array(0); private monoOut = new Float64Array(0);
  constructor(private nchan: number, maxDelay = 2600) {
    this.primary = Array.from({ length: nchan }, () => new ExhaustWaveguide(maxDelay));
    this.mid = Array.from({ length: nchan }, () => new ExhaustWaveguide(maxDelay));
    this.total = Array.from({ length: nchan }, () => new ExhaustWaveguide(maxDelay));
    this.monoB = nchan === 1 ? new ExhaustWaveguide(1200) : null;
  }
  private ensure(n: number) {
    if (this.exc.length === n) return;
    this.exc = new Float64Array(n); this.prim = new Float64Array(n); this.midIn = new Float64Array(n); this.midOut = new Float64Array(n);
    this.tinBuf = new Float64Array(n); this.tot = new Float64Array(n); this.monoOut = new Float64Array(n);
  }
  processInto(srcs: Float64Array[], combustion: Float64Array, d1: number, d2: number, d3: number, g1: number, g2: number, g3: number,
              s: number, lpA: number, lpEnd: number, res1: number, res2: number, wet: Float64Array) {
    const frames = combustion.length, nchan = this.nchan;
    this.ensure(frames);
    const exc = this.exc, prim = this.prim, midIn = this.midIn, midOut = this.midOut, tinBuf = this.tinBuf, tot = this.tot;
    const inv = 1 / nchan, resMid = 0.4 * smax(res1, res2);
    wet.fill(0, 0, frames);
    for (let ci = 0; ci < nchan; ci++) {
      const src = srcs[ci];
      for (let i = 0; i < frames; i++) exc[i] = src[i] + 0.7 * inv * combustion[i];
      const det = nchan > 1 ? 1 + (0.03 * (2 * ci - (nchan - 1))) / Math.max(nchan - 1, 1) : 0.98;
      const d2c = Math.max(srounded(d2 * det), 4);
      this.primary[ci].process(exc, d1, g1, s, lpA, prim);
      let tin: Float64Array;
      if (this.useSeries) {
        for (let i = 0; i < frames; i++) midIn[i] = 0.35 * exc[i] + 0.5 * prim[i];
        this.mid[ci].process(midIn, d3, g3, s, lpA, midOut);
        for (let i = 0; i < frames; i++) tinBuf[i] = 0.2 * exc[i] + 0.5 * midOut[i];
        tin = tinBuf;
        this.total[ci].process(tin, d2c, g2, s, lpEnd, tot);
      } else {
        this.mid[ci].process(exc, d3, g3, s, lpA, midOut);
        tin = exc;
        this.total[ci].process(exc, d2c, g2, s, lpEnd, tot);
      }
      if (nchan === 1 && this.monoB) {
        this.monoB.process(tin, Math.max(srounded(d2 * 1.02), 4), g2, s, lpEnd, this.monoOut);
        for (let i = 0; i < frames; i++) tot[i] = 0.5 * (tot[i] + this.monoOut[i]);
      }
      for (let i = 0; i < frames; i++) wet[i] += res1 * prim[i] + resMid * midOut[i] + res2 * tot[i];
    }
    for (let i = 0; i < frames; i++) wet[i] *= inv;
  }
  static directShare(exhaustOpenness: number) { return 0.2 + 0.62 * sclamp(exhaustOpenness, 0.2, 1); }
}

export class HeaderStage {
  private headLP: Biquad; private headBA: BA;
  private burblePrev = 0; private nz = new Float64Array(0);
  private hdrBuf = new Float64Array(0); private headBuf = new Float64Array(0);
  constructor(private sampleRate: number, private cache: FilterCache) {
    const ba = cache.butter(2, smin(11000, sampleRate * 0.45), 'low');
    this.headLP = Biquad.of(ba.b, ba.a); this.headBA = ba;
  }
  /** Returns [header, head]; both buffers are owned by the stage and reused. */
  processShared(sig: Float64Array, throttle: number, rpm: number, idleRpm: number, flow: number, choke: number, cold: number,
                degPerSample: number, rng: PortableRNG): [Float64Array, Float64Array] {
    const n = sig.length;
    if (this.hdrBuf.length !== n) { this.hdrBuf = new Float64Array(n); this.headBuf = new Float64Array(n); }
    const o = this.hdrBuf;
    o.set(sig);
    const ov = smax(0, 1 - sclamp(throttle, 0, 1) * 6) * smin(flow * 4, 1) * smin(rpm / smax(idleRpm * 1.5, 1), 1);
    if (ov > 0.03 && degPerSample > 1e-12) {
      if (this.nz.length !== n) this.nz = new Float64Array(n);
      const nz = this.nz;
      rng.standardNormal(nz, n);
      for (let pass = 0; pass < 3; pass++) {
        let prev = this.burblePrev;
        for (let i = 0; i < n; i++) { const cur = nz[i]; nz[i] = 0.5 * (cur + prev); prev = cur; }
      }
      this.burblePrev = n > 0 ? nz[n - 1] : this.burblePrev;
      for (let i = 0; i < n; i++) o[i] += 0.3 * ov * Math.abs(o[i]) * nz[i];
    }
    const header = o, h = this.headBuf;
    h.set(header);
    const kst = 0.26 * flow + 0.34 * choke;
    if (kst > 0.01) for (let i = 0; i < n; i++) h[i] += kst * h[i] * Math.abs(h[i]);
    const fc = cold > 0.02 ? smin(11000 * (1 - 0.3 * cold), this.sampleRate * 0.45) : smin(11000, this.sampleRate * 0.45);
    const ba = this.cache.butter(2, fc, 'low');
    if (ba !== this.headBA) { this.headLP.setCoefficients(ba.b, ba.a); this.headBA = ba; }
    this.headLP.process(h);
    return [header, h];
  }
}

const EMPTY = new Float64Array(0);
const getP = (d: Record<string, number> | undefined, k: string, def: number) => (d && k in d ? d[k] : def);

export class OverrunPops {
  private lp = Biquad.identity(); private lpBA: BA | null = null;
  private reverb: Reverb;
  enabled = false;
  private wasOnGas = 0; private budget = 0; private onGas = false;
  fired = 0;
  private age = 1 << 30; private length = 0; private f0 = 120; private amp = 0;
  private crack = new Float64Array(0); private outBuf = new Float64Array(0);
  constructor(private sampleRate: number, private cache: FilterCache, private rng: PortableRNG, block = 256) {
    this.reverb = new Reverb(sampleRate, 0, 1, 0.78, block);
  }
  get lastAmp() { return this.amp; }
  /** The pops of this block (an empty array when off). */
  renderShared(frames: number, rpm: number, throttle: number, idleRpm: number, redlineRpm: number, antiLag: boolean, ignitionOn: boolean,
               P: Record<string, number> | undefined): Float64Array {
    const lvl = getP(P, 'pops', 0.6);
    if (!(this.enabled && lvl > 1e-3)) return EMPTY;
    const sr = this.sampleRate, rng = this.rng;
    if (throttle > 0.5) this.wasOnGas = smin(1, this.wasOnGas + 0.05); else this.wasOnGas *= 0.996;
    const nowOnGas = throttle > 0.5;
    if (this.onGas && !nowOnGas) this.budget = 2 + srounded(this.wasOnGas * 2);
    this.onGas = nowOnGas;
    const overrun = ignitionOn && throttle < 0.06 && rpm > idleRpm * 1.5;
    if (overrun && this.budget > 0 && this.age > this.length * 0.45) {
      const rf = smin(rpm / smax(redlineRpm, 1), 1);
      const rate = lvl * (antiLag ? 2.4 : 1) * (0.06 + 0.55 * rf) * (0.3 + 0.7 * this.wasOnGas);
      if (rng.uniform() < rate) {
        const big = rng.uniform() < (antiLag ? 0.3 : 0.14);
        this.age = 0;
        this.length = Math.trunc(sr * (big ? 0.16 : 0.085));
        this.f0 = (big ? 95 : 150) * (0.85 + 0.4 * rng.uniform());
        this.amp = (big ? 1 : 0.6) * (0.6 + 0.7 * rng.uniform());
        this.budget--; this.fired++;
      }
    }
    if (this.outBuf.length !== frames) this.outBuf = new Float64Array(frames); else this.outBuf.fill(0);
    const o = this.outBuf;
    if (this.age < this.length) {
      const L = this.length, decay = sr * (L > sr * 0.1 ? 0.06 : 0.03);
      if (this.crack.length !== frames) this.crack = new Float64Array(frames);
      rng.standardNormal(this.crack, frames);
      const f0 = this.f0, amp = this.amp, crack = this.crack;
      for (let i = 0; i < frames; i++) {
        const t = this.age + i;
        if (!(t < L)) continue;
        const env = Math.exp(-t / decay);
        const ph = ((2 * Math.PI) / sr) * (f0 * t - (f0 * 0.5 * t * t) / (2 * L));
        const chord = Math.sin(ph) + 0.7 * Math.sin(1.5 * ph) + 0.45 * Math.sin(2 * ph) + 0.4 * Math.sin(0.5 * ph);
        const thump = Math.sin((2 * Math.PI * 72 * t) / sr) * Math.exp(-t / (sr * 0.035));
        o[i] = amp * (0.7 * chord * env + 0.6 * crack[i] * Math.exp(-t / (sr * 0.004)) + 0.5 * thump);
      }
    }
    this.age += frames;
    const cut = smin(smax(9000 - 7600 * getP(P, 'pop_muff', 0.4), 700), sr * 0.45);
    const ba = this.cache.butter(2, cut);
    if (ba !== this.lpBA) { this.lp.setCoefficients(ba.b, ba.a); this.lpBA = ba; }
    this.lp.process(o);
    const g = lvl * 1.4;
    for (let i = 0; i < frames; i++) o[i] *= g;
    const rev = getP(P, 'pops_reverb', 0.22);
    if (rev > 1e-3) { this.reverb.mix = rev; this.reverb.process(o, o); }
    return o;
  }
}
