// Everything that sounds without a beginning: tyres, wind, rain on the car, the city, the traffic passing, the sirens, scraping metal, a flapping
// tyre, nitro. One stereo processor, driven by one small parameter array; layers that are silent cost nothing.
import { AeroWind, DcBlocker, DspRandom, PinkFilter, RainBed, SoftLimiter, Svf, TyreNoise, ValueNoise, clamp01, fastSin01 } from './dsp.ts';

/** Indices into the parameter array. Sirens: 4 voices of SIREN_N numbers from P.siren on. */
export const P = { speed: 0, asphalt: 1, gravel: 2, dirt: 3, grass: 4, slip: 5, wet: 6, rain: 7, roof: 8, air: 9, city: 10, night: 11, scrape: 12, flap: 13, nitro: 14, passGain: 15, passPan: 16, passRate: 17, lock: 18, gain: 19, siren: 20 } as const;
export const SIREN_N = 5, SIRENS = 4, P_SIZE = P.siren + SIRENS * SIREN_N;   // gain, pan, doppler, yelp 0/1, tone (0 far .. 1 near)

/** Rubber sticking and slipping: a rough pulse train through the three resonances of a tread block. */
class Squeal {
  private ph = 0; private inc = 0; private amp = 1; private a = new Svf(); private b = new Svf(); private c = new Svf(); private drift = new ValueNoise(); private lv = 0; private n = 0;
  constructor(private sr: number, private f0: number, private rng: DspRandom) {}
  add(out: Float32Array, n: number, level: number, speed: number, wet: number) {
    if (level < 0.004 && this.lv < 0.002) { this.lv = 0; return; }
    const f = this.f0 * (0.86 + 0.2 * level + 0.0035 * Math.min(speed, 45)) * (1 + 0.05 * this.drift.advance(this.rng, 3, n / this.sr));
    this.a.set(f * 1.02, 9, this.sr); this.b.set(f * 2.05 + 150, 7, this.sr); this.c.set(3300, 2.5, this.sr);
    const k = 1 - Math.exp(-n / (0.05 * this.sr)), to = level * (1 - 0.72 * wet), from = this.lv; this.lv += (to - this.lv) * k; const d = (this.lv - from) / n;
    for (let i = 0; i < n; i++) {
      this.ph += this.inc; if (this.ph >= 1 || this.n === 0) { this.n = 1; this.ph -= Math.floor(this.ph); this.inc = f / this.sr * (1 + 0.05 * this.rng.bipolar()); this.amp = 0.75 + 0.5 * this.rng.unit(); }
      const x = (this.ph < 0.3 ? 1 - this.ph / 0.15 : 0) * this.amp + this.rng.bipolar() * 0.22;
      out[i] += (this.a.bandNorm(x) * 0.62 + this.b.bandNorm(x) * 0.34 + this.c.bandNorm(x) * 0.13) * (from + d * i);
    }
  }
}
/** An American electronic siren: the wail climbs and falls in 4.6 s, the yelp in 0.33 s; a horn loudspeaker makes it hard and narrow. */
class Siren {
  private ph = 0; private t: number; private g = 0; private pan = 0; private lp = new Svf(); private bp = new Svf(); private yelp = 0; private dop = 1;
  constructor(private sr: number, private k: number) { this.t = k * 0.31; }
  add(l: Float32Array, r: Float32Array, send: Float32Array, n: number, gain: number, pan: number, dop: number, yelp: number, tone: number) {
    if (gain < 1e-4 && this.g < 1e-4) { this.g = 0; return; }
    const dt = n / this.sr, s = 1 - Math.exp(-dt / 0.09); const g0 = this.g; this.g += (gain - this.g) * s; this.pan += (pan - this.pan) * s; this.dop += (dop - this.dop) * s; this.yelp += (yelp - this.yelp) * s;
    this.t += dt / (this.yelp > 0.5 ? 0.33 : 4.6 + this.k * 0.22); this.t -= Math.floor(this.t);
    const u = this.t < 0.36 ? this.t / 0.36 : 1 - (this.t - 0.36) / 0.64, f = (610 + 40 * this.k) * Math.pow(2.35, Math.pow(u, 0.72)) * this.dop, inc = f / this.sr;
    this.lp.set(900 + 5200 * tone, 0.7, this.sr); this.bp.set(1500, 0.55, this.sr);
    const a = (this.pan * 0.8 + 1) * 0.7854, gl = Math.cos(a), gr = Math.sin(a), dg = (this.g - g0) / n; let g = g0;
    for (let i = 0; i < n; i++) {
      this.ph += inc; if (this.ph >= 1) this.ph -= 1; g += dg;
      const x = fastSin01(this.ph), y = this.lp.low(this.bp.bandNorm(Math.tanh(x * 3.2 + 0.35))) * g;
      l[i] += y * gl; r[i] += y * gr; send[i] += y;
    }
  }
}

export class BedMix {
  readonly p = new Float32Array(P_SIZE);
  private rng = new DspRandom(77); private rain: RainBed; private aero: AeroWind; private tyres: TyreNoise; private squeal: Squeal[]; private sirens: Siren[];
  private lim: SoftLimiter; private dc = [new DcBlocker(), new DcBlocker()];
  private m = new Float32Array(128); private m2 = new Float32Array(128); private rl = new Float32Array(128); private rr = new Float32Array(128); private send = new Float32Array(128);
  // the slap of a siren between the houses
  private echo: Float32Array; private ew = 0; private eL = 0; private eR = 0;
  private cityL = new PinkFilter(); private cityR = new PinkFilter(); private cl = new Svf(); private cr = new Svf(); private wash = new Svf(); private swell = new ValueNoise(); private swell2 = new ValueNoise(); private hum = 0; private cg = 0;
  private scr = new Svf(); private scr2 = new Svf(); private scrA = new ValueNoise(); private sg = 0;
  private fl = new Svf(); private flPh = 0; private fg = 0;
  private n1 = new Svf(); private n2 = new Svf(); private nPink = new PinkFilter(); private ng = 0; private nPh = 0;
  private pv = new Svf(); private pg = 0; private pp = 0; private gain = 0;
  constructor(readonly sr: number) {
    this.rain = new RainBed(sr, 5); this.aero = new AeroWind(sr, 9); this.tyres = new TyreNoise(sr, 13); this.lim = new SoftLimiter(sr, 0.6);
    this.squeal = [new Squeal(sr, 905, new DspRandom(3)), new Squeal(sr, 1085, new DspRandom(4))]; this.sirens = Array.from({ length: SIRENS }, (_, i) => new Siren(sr, i));
    this.dc.forEach((d) => d.init(sr)); this.echo = new Float32Array(Math.ceil(sr * 0.5)); this.fl.set(120, 1.2, sr); this.cl.set(210, 0.6, sr); this.cr.set(230, 0.6, sr);
  }
  /** n at most 128. */
  render(L: Float32Array, R: Float32Array, n: number) {
    const p = this.p, sr = this.sr, dt = n / sr, rng = this.rng, m = this.m, m2 = this.m2, k = 1 - Math.exp(-dt / 0.07);
    const g0 = this.gain; this.gain += (p[P.gain] - this.gain) * k; if (this.gain < 1e-4 && p[P.gain] === 0) { this.gain = 0; L.fill(0, 0, n); R.fill(0, 0, n); return; }
    // the car: road, wind, squeal, mono in the middle
    this.tyres.setParams(p[P.speed], p[P.asphalt], p[P.gravel], p[P.dirt], p[P.grass], 0, p[P.slip], 0); this.tyres.gain = 0.9; this.aero.setParams(p[P.air], 0.65); this.aero.gain = 0.75;
    this.tyres.render(m, n); this.aero.render(m2, n); for (let i = 0; i < n; i++) m[i] += m2[i];
    const sq = clamp01((p[P.slip] - 0.24) / 0.62) * p[P.asphalt] * Math.min(1, p[P.speed] / 4), lock = p[P.lock];
    this.squeal[0].add(m, n, Math.pow(sq, 1.3) * 0.85, p[P.speed], p[P.wet]); this.squeal[1].add(m, n, Math.pow(clamp01(sq * 1.3 - 0.3 + lock * 0.4), 1.4) * 0.65, p[P.speed], p[P.wet]);
    // bare metal on the road
    const s0 = this.sg; this.sg += (p[P.scrape] - this.sg) * k * 1.4;
    if (this.sg > 1e-3) { const a = 0.6 + 0.4 * this.scrA.advance(rng, 23, dt), hz = 1500 + 26 * p[P.speed]; this.scr.set(hz, 3, sr); this.scr2.set(hz * 2.63, 5, sr); for (let i = 0; i < n; i++) { const w = rng.bipolar(), h = w * w * w * 2.4; m[i] += (this.scr.bandNorm(h) + this.scr2.bandNorm(h) * 0.7) * a * (s0 + (this.sg - s0) * i / n) * 0.42; } }
    // the carcass of a flat tyre, once a turn
    const f0 = this.fg; this.fg += (p[P.flap] - this.fg) * k;
    if (this.fg > 1e-3) { const inc = Math.max(1.5, p[P.speed] / 2.05) / sr; for (let i = 0; i < n; i++) { this.flPh += inc; if (this.flPh >= 1) this.flPh -= 1; const e = Math.exp(-this.flPh * 7) + 0.45 * Math.exp(-((this.flPh + 0.47) % 1) * 9); m[i] += Math.tanh(this.fl.low(rng.bipolar() * 3.4 + 0.7) * e * 3) * 0.3 * (f0 + (this.fg - f0) * i / n); } } else void f0;
    // nitro: pressure, a rasp and a low push
    const q0 = this.ng; this.ng += (p[P.nitro] - this.ng) * k * (p[P.nitro] > this.ng ? 1.2 : 0.6);
    if (this.ng > 1e-3) { this.n1.set(420 + 500 * this.ng, 1.1, sr); this.n2.set(4600, 0.8, sr); for (let i = 0; i < n; i++) { const w = rng.bipolar(); this.nPh += 58 / sr; if (this.nPh >= 1) this.nPh -= 1; m[i] += (this.n1.bandNorm(this.nPink.next(w)) * 1.5 + this.n2.bandNorm(w) * 0.1 + fastSin01(this.nPh) * 0.16) * (q0 + (this.ng - q0) * i / n) * 0.42; } }
    // rain, the city, a car going by, the sirens
    this.rain.setParams(p[P.rain], p[P.roof], p[P.roof]); this.rain.gain = 1.7; this.rain.render(this.rl, this.rr, n);
    this.cg += (p[P.city] - this.cg) * k * 0.3; const nt = p[P.night], sw = 1 + 0.35 * this.swell.advance(rng, 0.13, dt), wa = Math.max(0, 0.5 + 0.8 * this.swell2.advance(rng, 0.21, dt)) * (1 - 0.6 * nt); this.wash.set(680, 0.6, sr);
    const h1 = this.cg * nt * 0.004, cLow = this.cg * sw * (0.036 - 0.014 * nt), cWash = this.cg * wa * 0.014, pg0 = this.pg; this.pg += (p[P.passGain] - this.pg) * k; this.pp += (p[P.passPan] - this.pp) * k; this.pv.set(420 + 640 * p[P.passRate], 0.8, sr);
    const pa = (this.pp * 0.9 + 1) * 0.7854, pl = Math.cos(pa), pr = Math.sin(pa), pass = this.pg > 1e-3;
    for (let i = 0; i < n; i++) {
      const wl = this.cityL.next(rng.bipolar()), wr = this.cityR.next(rng.bipolar()), ws = this.wash.bandNorm(wl + wr) * cWash; let h = 0;
      if (h1 > 0) { this.hum += 60 / sr; if (this.hum >= 1) this.hum -= 1; h = (fastSin01(this.hum) + 0.6 * fastSin01((this.hum * 2) % 1) + 0.25 * fastSin01((this.hum * 5) % 1)) * h1; }
      const v = pass ? this.pv.bandNorm(wl - wr) * 0.5 * (pg0 + (this.pg - pg0) * i / n) : 0;
      L[i] = m[i] + this.rl[i] + this.cl.low(wl) * cLow + ws + h + v * pl; R[i] = m[i] + this.rr[i] + this.cr.low(wr) * cLow + ws * 0.8 + h + v * pr;
    }
    const send = this.send; send.fill(0, 0, n);
    for (let i = 0; i < SIRENS; i++) { const o = P.siren + i * SIREN_N; this.sirens[i].add(L, R, send, n, p[o] * 0.4, p[o + 1], p[o + 2], p[o + 3], p[o + 4]); }
    const E = this.echo, N = E.length, d1 = (sr * 0.173) | 0, d2 = (sr * 0.291) | 0;
    for (let i = 0; i < n; i++) {
      const w = this.ew, a = E[(w - d1 + N) % N], b = E[(w - d2 + N) % N]; this.eL += (a - this.eL) * 0.22; this.eR += (b - this.eR) * 0.19; E[w] = send[i] + (this.eL + this.eR) * 0.2; this.ew = (w + 1) % N;
      const g = g0 + (this.gain - g0) * i / n; this.lim.l = this.dc[0].next(L[i] + this.eL * 0.34) * g; this.lim.r = this.dc[1].next(R[i] + this.eR * 0.34) * g; this.lim.processStereo(); L[i] = this.lim.l; R[i] = this.lim.r;
    }
  }
}
