// Excitation stages, part 2: the source cavity + early reflections + crack and fire-chord body (SourceStage), and the
// master: auto-level, lift level hold, spatial distance, road noise, the F1 compressor, cam lump, anti-alias,
// volume and the limiter (MasterStage).

import { BA, Biquad, FilterCache, FilterDesign, OnePole, PortableRNG, Reverb, sclamp, smax, smin } from './foundation';
import { EnginePreset } from './data';

export const Rbj = {
  bandpass(f0: number, q: number, rate: number): BA {
    const w0 = (2 * Math.PI * f0) / rate, alpha = Math.sin(w0) / (2 * q), cw = Math.cos(w0), a0 = 1 + alpha;
    return { b: [alpha / a0, 0, -alpha / a0], a: [1, (-2 * cw) / a0, (1 - alpha) / a0] };
  },
  setBandpass(bq: Biquad, f0: number, q: number, rate: number) {
    const w0 = (2 * Math.PI * f0) / rate, alpha = Math.sin(w0) / (2 * q), cw = Math.cos(w0), a0 = 1 + alpha;
    bq.b0 = alpha / a0; bq.b1 = 0; bq.b2 = -alpha / a0; bq.a1 = (-2 * cw) / a0; bq.a2 = (1 - alpha) / a0;
  },
};

class TapDelay {
  private buf: Float64Array; private wp = 0;
  constructor(size: number) { this.buf = new Float64Array(Math.max(size, 8)); }
  process(x: Float64Array, n: number, taps: number[], outs: Float64Array[]) {
    const buf = this.buf, N = buf.length;
    for (let i = 0; i < n; i++) buf[(this.wp + i) % N] = x[i];
    for (let k = 0; k < taps.length; k++) {
      const d = Math.min(Math.max(taps[k], 1), N - n - 2), o = outs[k];
      for (let i = 0; i < n; i++) o[i] = buf[(((this.wp + i - d) % N) + N) % N];
    }
    this.wp = (this.wp + n) % N;
  }
}

const P = (d: Record<string, number> | undefined, k: string, def: number) => (d && k in d ? d[k] : def);

export const FIRE_CHORDS: [number, number][][] = [
  [[1, 1], [2, 0.62], [3, 0.45], [4, 0.34], [5, 0.27], [6, 0.22]],
  [[0.5, 0.6], [1, 1], [1.26, 0.7], [1.5, 0.7], [2, 0.4]],
  [[0.5, 0.5], [1, 1], [1.0595, 0.8], [2, 0.45]],
  [[1, 1], [1.189, 0.65], [1.414, 0.62], [1.782, 0.5], [0.5, 0.5]],
  [[0.5, 0.55], [1, 1], [1.189, 0.7], [1.414, 0.6]],
  [[0.5, 0.5], [1, 1], [1.26, 0.6], [1.5, 0.62], [1.888, 0.45]],
];

export class SourceStage {
  private srcVerb: Reverb[]; private erDelay: TapDelay; private crackLP: Biquad; private crackHP: Biquad;
  private chord: Biquad[] = []; private fireLow = Biquad.identity(); private fireLowBA: BA | null = null;
  useAsym = true; useEngineSeries = true; fireChordIndex = 0;
  private input = new Float64Array(0); private snap = new Float64Array(0); private crack = new Float64Array(0);
  private body = new Float64Array(0); private tone = new Float64Array(0);
  private tapOut = [new Float64Array(0), new Float64Array(0), new Float64Array(0)];
  private taps = [0, 0, 0];
  dryOut = new Float64Array(0); erOut = new Float64Array(0); voicedOut = new Float64Array(0); srcsOut: Float64Array[] = [];
  constructor(private sampleRate: number, private nchan: number, private cache: FilterCache, block = 256) {
    this.srcVerb = Array.from({ length: nchan }, () => new Reverb(sampleRate, 0.16, 0.4, 0.55, block));
    this.erDelay = new TapDelay(Math.trunc(sampleRate * 0.45) + 8);
    const lp = FilterDesign.butter(2, smin(7000, sampleRate * 0.46) / (sampleRate / 2), 'low');
    const hp = FilterDesign.butter(2, 700 / (sampleRate / 2), 'high');
    this.crackLP = Biquad.of(lp.b, lp.a); this.crackHP = Biquad.of(hp.b, hp.a);
  }
  private ensure(n: number) {
    if (this.input.length === n) return;
    this.input = new Float64Array(n); this.snap = new Float64Array(n); this.crack = new Float64Array(n);
    this.body = new Float64Array(n); this.tone = new Float64Array(n);
    this.tapOut = [new Float64Array(n), new Float64Array(n), new Float64Array(n)];
  }
  /** Fills dryOut, voicedOut, erOut and srcsOut (owned by the stage). */
  processShared(bang: Float64Array[], fizz: Float64Array[], rpm: number, nCylinders: number, exhaustOpenness: number, choke: number,
                d2: number, params: Record<string, number> | undefined) {
    const frames = bang.length > 0 ? bang[0].length : 0, nchan = this.nchan;
    this.ensure(frames);
    if (this.dryOut.length !== frames || this.srcsOut.length !== nchan) {
      this.dryOut = new Float64Array(frames); this.erOut = new Float64Array(frames); this.voicedOut = new Float64Array(frames);
      this.srcsOut = Array.from({ length: nchan }, () => new Float64Array(frames));
    }
    const srcs = this.srcsOut, dry = this.dryOut, input = this.input;
    dry.fill(0);
    const srcReverb = P(params, 'src_reverb', 0.4), turb = P(params, 'turbulence', 0.5);
    for (let ci = 0; ci < nchan; ci++) {
      this.srcVerb[ci].mix = srcReverb;
      const b = bang[ci], f = fizz[ci];
      for (let i = 0; i < frames; i++) input[i] = b[i] + 0.25 * turb * f[i];
      const s = srcs[ci];
      this.srcVerb[ci].process(input, s);
      for (let i = 0; i < frames; i++) dry[i] += s[i];
    }
    const inv = 1 / nchan;
    for (let i = 0; i < frames; i++) dry[i] *= inv;
    if (this.useAsym) for (let i = 0; i < frames; i++) dry[i] += 0.3 * smax(dry[i], 0) * Math.tanh(Math.abs(dry[i]));
    this.taps[0] = d2; this.taps[1] = 2 * d2; this.taps[2] = 3 * d2;
    this.erDelay.process(dry, frames, this.taps, this.tapOut);
    const [t1, d2s, d3s] = this.tapOut;
    smooth(d2s); smooth(d3s); smooth(d3s);
    const erSc = 1 - 0.6 * sclamp(exhaustOpenness, 0.2, 1), er = this.erOut;
    for (let i = 0; i < frames; i++) er[i] = erSc * (0.34 * t1[i] + 0.2 * d2s[i] + 0.11 * d3s[i]);
    const snap = this.snap, crack = this.crack, body = this.body, tone = this.tone;
    let prev = frames > 0 ? dry[0] : 0;
    for (let i = 0; i < frames; i++) { snap[i] = dry[i] - prev; prev = dry[i]; }
    crack.set(snap);
    this.crackLP.process(crack, frames); this.crackHP.process(crack, frames);
    body.fill(0);
    const pBody = P(params, 'body', 0);
    if (pBody > 1e-3) {
      const fireLive = (smax(rpm, 1) / 120) * nCylinders;
      const root = sclamp(fireLive * (P(params, 'firing_pitch', 90) / 90), 28, 600), nyq = this.sampleRate * 0.45;
      const voices = FIRE_CHORDS[this.fireChordIndex % FIRE_CHORDS.length];
      if (this.chord.length !== voices.length) this.chord = voices.map(() => Biquad.identity());
      for (let k = 0; k < voices.length; k++) Rbj.setBandpass(this.chord[k], smin(root * voices[k][0], nyq), 11, this.sampleRate);
      for (let k = 0; k < voices.length; k++) {
        tone.set(snap);
        this.chord[k].process(tone, frames);
        const lv = voices[k][1];
        for (let i = 0; i < frames; i++) body[i] += lv * tone[i];
      }
      for (let i = 0; i < frames; i++) body[i] *= 1.7;
    }
    const fw = P(params, 'fire_weight', 0.5), fg = P(params, 'fire_grit', 0.5), pDry = P(params, 'dry', 1), pCrack = P(params, 'crack', 0.5);
    const voiced = this.voicedOut;
    for (let i = 0; i < frames; i++) voiced[i] = pDry * dry[i] + pCrack * (1 + 1.3 * fg) * crack[i] + 1.6 * pBody * (1 + 1.4 * fw) * body[i];
    const drive = P(params, 'drive', 0) + 1.6 * fg + 0.5 * choke;
    if (drive > 1e-3) for (let i = 0; i < frames; i++) voiced[i] = Math.tanh(voiced[i] * (1 + 7 * drive));
    if (fw > 0.02) {
      const ba = this.cache.peaking(110, 0.6, 10 * fw);
      if (ba !== this.fireLowBA) { this.fireLow.setCoefficients(ba.b, ba.a); this.fireLowBA = ba; }
      this.fireLow.process(voiced);
    }
  }
}
function smooth(x: Float64Array) { for (let i = x.length - 1; i >= 1; i--) x[i] = 0.5 * (x[i] + x[i - 1]); }

export interface MasterState {
  Rpm: number; Speed: number; DegPerSample: number; CombLoad: number; CamLump: number; WobW: number; Pov: string;
  LoudnessDB: number; Throttle: number; Live: boolean;
}
export const masterDefault = (): MasterState => ({ Rpm: 0, Speed: 0, DegPerSample: 0, CombLoad: 1, CamLump: 0, WobW: 0, Pov: 'chase', LoudnessDB: 0, Throttle: 0, Live: false });

const HOLD_BINS = 24;
export class MasterStage {
  agcEnabled = true; volume = 1;
  private agcHP = OnePole.identity(); private agcHPBA: BA | null = null;
  level = 0.05; gain = 1;
  private spatial = Biquad.identity(); private spatialBA: BA | null = null;
  private roadBP: Biquad; private roadLP: Biquad;
  f1Env = 0; f1Gain = 1; wobPh = 0; aaCut: number | null = null;
  private aa = Biquad.identity();
  lim = 0; limStarted = false; lastLevel = 0;
  liftLevelHold = false; liftMaxBoostDb = 24; holdLoadedThrottle = 0.35;
  holdRelease = 0.1; holdReleaseLoaded = 0.03; holdTrimSeconds = 0.06;
  private holdRefOut = new Float64Array(HOLD_BINS); private holdRefPre = new Float64Array(HOLD_BINS);
  private holdRecentOut = 0; private holdRecentPre = 0; private holdOutPow = 0; private holdPrePow = 0; private holdTrim = 0;
  private makeup = 1; private makeupPrev = 1; private holdActive = false;
  private holdHP = OnePole.identity(); private holdPreHP = OnePole.identity(); private holdHPBA: BA | null = null;
  holdReference = 0;
  private sig = new Float64Array(0); private est = new Float64Array(0); private nz = new Float64Array(0); private nz2 = new Float64Array(0);

  constructor(private eng: EnginePreset, private sampleRate: number, private cache: FilterCache, private rng: PortableRNG) {
    const bp = Rbj.bandpass(130, 0.5, sampleRate);
    this.roadBP = Biquad.of(bp.b, bp.a);
    const lp = FilterDesign.butter(2, 520 / (sampleRate / 2), 'low');
    this.roadLP = Biquad.of(lp.b, lp.a);
  }
  get Makeup() { return this.makeup; }
  resetHold() {
    this.holdRefOut.fill(0); this.holdRefPre.fill(0);
    this.holdRecentOut = this.holdRecentPre = this.holdOutPow = this.holdPrePow = this.holdTrim = 0;
    this.makeup = this.makeupPrev = 1; this.holdActive = false; this.holdReference = 0;
  }
  private holdBinPos(rpm: number) { return smin(smax(rpm / smax(1.1 * this.eng.RedlineRpm, 1), 0), 1) * (HOLD_BINS - 1); }
  private holdLookup(bins: Float64Array, recent: number, rpm: number) {
    const pos = this.holdBinPos(rpm), b0 = Math.floor(pos), b1 = Math.min(b0 + 1, HOLD_BINS - 1), fr = pos - b0;
    const r0 = bins[b0], r1 = bins[b1];
    return r0 > 0 && r1 > 0 ? r0 + (r1 - r0) * fr : r0 > 0 ? r0 : r1 > 0 ? r1 : recent;
  }
  private holdLearn(bins: Float64Array, recent: number, rpm: number, v: number, a: number) {
    const pos = this.holdBinPos(rpm), b0 = Math.floor(pos), b1 = Math.min(b0 + 1, HOLD_BINS - 1), fr = pos - b0;
    bins[b0] = bins[b0] <= 0 ? v : bins[b0] + (v - bins[b0]) * a * (1 - fr);
    if (b1 !== b0) bins[b1] = bins[b1] <= 0 ? v : bins[b1] + (v - bins[b1]) * a * fr;
    return recent <= 0 ? v : recent + (v - recent) * a;
  }
  private holdIdleFade(rpm: number) { const idle = this.eng.IdleRpm; return smin(smax((rpm - 1.15 * idle) / smax(0.5 * idle, 1), 0), 1); }
  private holdEngaged(s: MasterState) { return this.liftLevelHold && s.Live && s.Throttle < this.holdLoadedThrottle && this.holdIdleFade(s.Rpm) > 0; }
  private setHoldHP() {
    const ba = this.cache.butter(1, 100, 'high');
    if (ba === this.holdHPBA) return;
    this.holdHP.setCoefficients(ba.b, ba.a); this.holdPreHP.setCoefficients(ba.b, ba.a); this.holdHPBA = ba;
  }
  private applyLiftHold(s: MasterState, n: number) {
    const dt = n / this.sampleRate, sig = this.sig, est = this.est;
    this.setHoldHP();
    est.set(sig);
    this.holdPreHP.process(est);
    let acc = 0;
    for (let i = 0; i < n; i++) acc += est[i] * est[i];
    const pw = acc / n;
    this.holdPrePow = this.holdPrePow <= 0 ? pw : this.holdPrePow + (pw - this.holdPrePow) * (1 - Math.exp(-dt / 0.01));
    this.holdActive = this.holdEngaged(s);
    let want = 1;
    this.holdReference = 0;
    if (this.holdActive) {
      const refPre = this.holdLookup(this.holdRefPre, this.holdRecentPre, s.Rpm);
      const refOut = this.holdLookup(this.holdRefOut, this.holdRecentOut, s.Rpm);
      if (refPre > 0 && this.holdPrePow > 1e-18) {
        this.holdReference = refOut;
        const maxG = Math.pow(10, this.liftMaxBoostDb / 20), ff = refPre / Math.sqrt(this.holdPrePow);
        want = smin(smax(ff * Math.exp(this.holdTrim), 1), maxG);
        want = 1 + (want - 1) * this.holdIdleFade(s.Rpm);
      }
    }
    const g0 = this.makeup;
    const g1 = want >= g0 ? want : g0 + (want - g0) * (1 - Math.exp(-dt / smax(this.holdActive ? this.holdRelease : this.holdReleaseLoaded, 1e-4)));
    this.makeupPrev = g0; this.makeup = g1;
    if (g0 === 1 && g1 === 1) return;
    const step = (g1 - g0) / n;
    for (let i = 0; i < n; i++) sig[i] *= g0 + step * (i + 1);
  }
  private liftHoldMeasure(o: Float32Array, s: MasterState, n: number) {
    const dt = n / this.sampleRate, est = this.est;
    for (let i = 0; i < n; i++) est[i] = o[i];
    this.holdHP.process(est);
    let acc = 0;
    for (let i = 0; i < n; i++) acc += est[i] * est[i];
    const pw = acc / n;
    this.holdOutPow = this.holdOutPow <= 0 ? pw : this.holdOutPow + (pw - this.holdOutPow) * (1 - Math.exp(-dt / 0.025));
    const loaded = s.Throttle >= this.holdLoadedThrottle;
    if (s.Live && loaded && this.makeup < 1.02) {
      const a = 1 - Math.exp(-dt / 0.25);
      this.holdRecentOut = this.holdLearn(this.holdRefOut, this.holdRecentOut, s.Rpm, Math.sqrt(this.holdOutPow), a);
      this.holdRecentPre = this.holdLearn(this.holdRefPre, this.holdRecentPre, s.Rpm, Math.sqrt(this.holdPrePow), a);
    } else if (this.holdActive && this.holdReference > 0 && this.holdOutPow > 1e-18 && this.makeup > 1.12 && this.makeup < Math.pow(10, this.liftMaxBoostDb / 20) * 0.999) {
      const err = Math.log(this.holdReference / Math.sqrt(this.holdOutPow));
      const tau = err > 0 ? this.holdTrimSeconds : 3 * this.holdTrimSeconds;
      this.holdTrim += err * (1 - Math.exp(-dt / smax(tau, 1e-3)));
      this.holdTrim = smin(smax(this.holdTrim, -0.35), 1.38);
    }
  }
  processInto(input: Float64Array, s: MasterState, Pm: Record<string, number> | undefined, o: Float32Array) {
    const n = input.length, sr = this.sampleRate;
    if (n <= 0) return;
    if (this.sig.length !== n) { this.sig = new Float64Array(n); this.est = new Float64Array(n); this.nz = new Float64Array(n); this.nz2 = new Float64Array(n); }
    const sig = this.sig, est = this.est;
    sig.set(input);
    if (this.agcEnabled) {
      est.set(sig);
      const ba = this.cache.butter(1, 300, 'high');
      if (ba !== this.agcHPBA) { this.agcHP.setCoefficients(ba.b, ba.a); this.agcHPBA = ba; }
      this.agcHP.process(est);
      let acc0 = 0;
      for (let i = 0; i < n; i++) acc0 += est[i] * est[i];
      const rms = Math.sqrt(acc0 / n) + 1e-9;
      this.level += (rms - this.level) * 0.04;
      const gmax = 2.2 + 3.8 * s.CombLoad, tgt = 0.22 * Math.pow(10, s.LoudnessDB / 20);
      const want = smin(tgt / (this.level + 1e-6), gmax);
      let rate = want > this.gain ? 0.05 : 0.2;
      if (s.Pov === 'trackside') rate *= 0.06;
      if (!this.holdEngaged(s)) this.gain += (want - this.gain) * rate;
      for (let i = 0; i < n; i++) sig[i] *= this.gain;
    } else for (let i = 0; i < n; i++) sig[i] *= 3.5;
    if (this.liftLevelHold) this.applyLiftHold(s, n);
    const d = 1 - P(Pm, 'spatial_y', 0.5);
    if (d > 0.02) {
      const ba = this.cache.butter(2, smin(smax(14000 - 11500 * d, 600), sr * 0.45));
      if (ba !== this.spatialBA) { this.spatial.setCoefficients(ba.b, ba.a); this.spatialBA = ba; }
      this.spatial.process(sig);
    }
    const dg = 1 / (1 + 1.7 * d);
    for (let i = 0; i < n; i++) sig[i] *= dg;
    let rn = P(Pm, 'road_noise', 0.22);
    if (s.Pov === 'cockpit') rn = 0;
    if (rn > 1e-3) {
      const spd = smin(s.Speed / 32, 1);
      if (spd > 0.015) {
        this.rng.standardNormal(this.nz, n); this.roadBP.process(this.nz);
        this.rng.standardNormal(this.nz2, n); this.roadLP.process(this.nz2);
        for (let i = 0; i < n; i++) sig[i] += rn * spd * (0.8 * this.nz[i] + 0.25 * this.nz2[i]);
      }
    }
    if (s.DegPerSample > 1e-12 && this.eng.RedlineRpm >= 11000 && s.Pov !== 'trackside') {
      let acc1 = 0;
      for (let i = 0; i < n; i++) acc1 += sig[i] * sig[i];
      const r = Math.sqrt(acc1 / n);
      this.f1Env += (r - this.f1Env) * (r > this.f1Env ? 0.45 : 0.1);
      const th = 0.22, ratio = 2, gt = this.f1Env <= th ? 1 : Math.pow(th / this.f1Env, 1 - 1 / ratio), gp = this.f1Gain;
      this.f1Gain += (gt - gp) * 0.5;
      for (let i = 0; i < n; i++) { const t = n > 1 ? i / (n - 1) : 0; sig[i] *= (gp + (this.f1Gain - gp) * t) * 1.15; }
    }
    const lump = s.CamLump;
    if (lump > 1e-3 && s.WobW > 0) {
      let ph = this.wobPh;
      for (let i = 0; i < n; i++) { ph = this.wobPh + s.WobW * i; sig[i] *= 1 - lump * (0.5 + 0.5 * Math.sin(ph)); }
      this.wobPh = (ph + s.WobW) % (2 * Math.PI);
    }
    const rf = smin(s.Rpm / 13000, 1);
    let target = smin(16500 - 7200 * rf, sr * 0.46);
    if (this.eng.RedlineRpm >= 11000) target = smax(target, smin(15500, sr * 0.46));
    if (this.aaCut === null) this.aaCut = target;
    this.aaCut = this.aaCut + (target - this.aaCut) * 0.08;
    setButter2Low(this.aa, this.aaCut / (sr / 2));
    this.aa.process(sig);
    const g = this.volume * P(Pm, 'master', 0.8) * 1.5;
    let pk = 1e-9;
    for (let i = 0; i < n; i++) { sig[i] *= g; pk = smax(pk, Math.abs(sig[i])); }
    const limDecay = this.liftLevelHold && this.makeup > 1.01 ? Math.exp(-n / sr / 0.06) : 0.992;
    this.lim = this.limStarted ? smax(pk, this.lim * limDecay) : pk;
    this.limStarted = true;
    if (this.lim > 1) { const inv = 1 / this.lim; for (let i = 0; i < n; i++) sig[i] *= inv; }
    let acc = 0;
    for (let i = 0; i < n; i++) { const v = Math.fround(Math.tanh(sig[i])); o[i] = v; acc += v * v; }
    this.lastLevel = Math.sqrt(acc / n);
    if (this.liftLevelHold) this.liftHoldMeasure(o, s, n);
  }
}
function setButter2Low(bq: Biquad, wn: number) {
  const w = smin(smax(wn, 1e-6), 0.999999), k = Math.tan((Math.PI * w) / 2), k2 = k * k, r2 = Math.SQRT2, d = 1 + r2 * k + k2;
  bq.b0 = k2 / d; bq.b1 = (2 * k2) / d; bq.b2 = k2 / d; bq.a1 = (2 * (k2 - 1)) / d; bq.a2 = (1 - r2 * k + k2) / d;
}
