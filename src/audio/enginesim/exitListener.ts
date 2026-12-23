// Exhaust, part 2: the tailpipe exit (wall ring, megaphone, thunder, rumble, reflection, radiation, jet noise,
// gear grain — ExitStage) and the listener (overrun LP, EQ, mechanical tick, injectors, POV geometry, flyby, room).

import { Biquad, BlockDelay, ExhaustWaveguide, FilterCache, FilterDesign, OnePole, PortableRNG, Reverb, smax, smin, srounded, wallAcoustics } from './foundation';
import { EnginePreset } from './data';
import { Resonance } from './exhaust';
import { Rbj } from './sourceMaster';

const Param = (P: Record<string, number> | undefined, k: string, d: number) => (P && k in P ? P[k] : d);
const On = (vx: Record<string, boolean> | undefined, k: string) => !vx || !(k in vx) || vx[k];

export class ExitState {
  Rpm = 0; Throttle = 0; SoundSpeed = 540; DegPerSample = 0; Crank = 0; CombLoad = 0; Pov = 'chase';
}

export class ExitStage {
  private wallF1: number; private wallF2: number; private wallRing: number; private wallQ: number;
  private megaF: number; private megaAmt: number; private hasThunder: boolean; private tailLen: number;
  private deHonk = Biquad.identity(); private wallLow = Biquad.identity(); private wallPk1 = Biquad.identity(); private wallPk2 = Biquad.identity();
  private mega = Biquad.identity(); private megaHi = Biquad.identity(); private wgHorn: ExhaustWaveguide | null = null;
  private thunder = Biquad.identity(); private rumbleBP = Biquad.identity(); private tailDL: BlockDelay; private tailLP: Biquad;
  private shearBP: Biquad; private shearHP: Biquad; private radHP = OnePole.identity(); private vortex = Biquad.identity();
  private edge = Biquad.identity(); private grainBP: Biquad;
  radPrev = 0; gearPhase = 0; exitVelocity = 0;
  private tmpA = new Float64Array(0); private tmpB = new Float64Array(0); private tmpC = new Float64Array(0); private tmpD = new Float64Array(0);
  private outBuf = new Float64Array(0); private bayBuf = new Float64Array(0);

  constructor(private eng: EnginePreset, private sampleRate: number, private cache: FilterCache, private rng: PortableRNG, private nchan: number, block = 256) {
    const sr = sampleRate, r = eng.ExhaustRadiusM, mat = wallAcoustics(eng.WallMaterial);
    this.wallRing = mat.gain; this.wallQ = mat.q;
    this.wallF1 = smin(smax(2300 * (0.024 / r) * mat.mf, 1300), 4200);
    this.wallF2 = smin(this.wallF1 * 1.85, sr * 0.42);
    const m = smin(smax(eng.Megaphone ?? 0, 0), 1);
    this.megaAmt = m;
    if (m > 0.02) { const aMouth = r * (1 + 1.5 * m); this.megaF = smin(smax(343 / (2 * Math.PI * aMouth), 500), 3200) * 1.3; } else this.megaF = 0;
    const cylL = (eng.TotalDisplacement * 1000) / Math.max(eng.NumCylinders, 1);
    const gThunder = smin(smax((cylL - 0.16) * 8.5, 0), 7.5);
    this.hasThunder = gThunder > 0.1;
    if (this.hasThunder) { const t = FilterDesign.peaking(78, 0.5, gThunder, sr); this.thunder = Biquad.of(t.b, t.a); }
    this.tailLen = 2 * smax(eng.ExhaustTotalM, 0.5);
    this.tailDL = new BlockDelay(Math.trunc((this.tailLen / 380) * sr) + block + 8);
    const tl = FilterDesign.butter(2, 720 / (sr / 2), 'low');
    this.tailLP = Biquad.of(tl.b, tl.a);
    const sb = Rbj.bandpass(2600, 0.6, sr); this.shearBP = Biquad.of(sb.b, sb.a);
    const sh = FilterDesign.butter(2, 900 / (sr / 2), 'high'); this.shearHP = Biquad.of(sh.b, sh.a);
    const gb = Rbj.bandpass(3200, 0.7, sr); this.grainBP = Biquad.of(gb.b, gb.a);
  }
  private ens(which: 'tmpA' | 'tmpB' | 'tmpC' | 'tmpD' | 'outBuf' | 'bayBuf', n: number) { if (this[which].length !== n) this[which] = new Float64Array(n); return this[which]; }

  /** Returns [out, bay], both owned by the stage. */
  processShared(input: Float64Array, r: Resonance, s: ExitState, P: Record<string, number> | undefined, vx?: Record<string, boolean>): [Float64Array, Float64Array] {
    const n = input.length, sr = this.sampleRate, c = s.SoundSpeed, eng = this.eng, cache = this.cache, rng = this.rng;
    const sig = this.ens('outBuf', n);
    sig.set(input);
    const live = s.DegPerSample > 1e-12;
    const wt = Param(P, 'wall_thickness', 0.5);
    if (wt > 1e-3) {
      const ba = cache.peaking(1850, 1.1, -16 * wt); this.deHonk.setCoefficients(ba.b, ba.a); this.deHonk.process(sig);
      const b2 = cache.peaking(150, 0.7, 4 * wt); this.wallLow.setCoefficients(b2.b, b2.a); this.wallLow.process(sig);
    }
    const f1 = this.wallF1 * (1 - 0.18 * wt), f2 = this.wallF2 * (1 - 0.22 * wt), sq2 = 0.6 + 0.7 * r.SysQ;
    const p1 = cache.peaking(f1, smin(3.4 * this.wallQ * sq2, 12), (4.3 - 1.4 * wt) * this.wallRing);
    this.wallPk1.setCoefficients(p1.b, p1.a); this.wallPk1.process(sig);
    const p2 = cache.peaking(f2, smin(4.2 * this.wallQ * sq2, 14), (3.2 - 1.6 * wt) * this.wallRing);
    this.wallPk2.setCoefficients(p2.b, p2.a); this.wallPk2.process(sig);
    if (this.megaF > 0) {
      const bm = cache.peaking(this.megaF, 0.8, 7.5 * this.megaAmt); this.mega.setCoefficients(bm.b, bm.a); this.mega.process(sig);
      const bh = cache.peaking(smin(this.megaF * 2.4, sr * 0.44), 0.7, -3.5 * this.megaAmt); this.megaHi.setCoefficients(bh.b, bh.a); this.megaHi.process(sig);
      if (!this.wgHorn) this.wgHorn = new ExhaustWaveguide(400);
      const dH = Math.max(srounded((2 * 0.6 * sr) / c), 8);
      const gH = smin(Math.pow(10, (-3 * dH) / (smax(r.Rt60, 0.05) * sr)), 0.9);
      const rung = this.ens('tmpA', n);
      this.wgHorn.process(sig, dH, gH, 1, r.RvLP, rung);
      for (let i = 0; i < n; i++) sig[i] += 0.22 * (rung[i] - sig[i]);
    }
    if (this.hasThunder) this.thunder.process(sig);
    if (live && On(vx, 'rumble')) {
      const cylL2 = (eng.TotalDisplacement * 1000) / Math.max(eng.NumCylinders, 1);
      let gRmb = smin(smax((cylL2 - 0.22) * 1.05, 0), 0.72);
      if (eng.RedlineRpm >= 11000) gRmb = smax(gRmb, 0.26);
      if (gRmb > 0.01) {
        const spac2 = 720 / Math.max(eng.NumCylinders, 1), noise = this.ens('tmpA', n);
        rng.standardNormal(noise, n);
        Rbj.setBandpass(this.rumbleBP, 130, 0.6, sr);
        this.rumbleBP.process(noise);
        const lvl = 0.3 + 0.7 * r.Flow;
        for (let i = 0; i < n; i++) {
          const ph = ((s.Crank + s.DegPerSample * i) % spac2) / spac2;
          sig[i] += gRmb * (0.35 + 0.65 * Math.exp(-ph * 3)) * lvl * noise[i];
        }
      }
    }
    const bay = this.ens('bayBuf', n);
    this.gearGrainInto(n, s, P, bay);
    if (live) {
      const refl = this.ens('tmpA', n);
      this.tailDL.process(sig, (this.tailLen / c) * sr, refl);
      this.tailLP.process(refl);
      for (let i = 0; i < n; i++) sig[i] += 0.16 * refl[i];
    }
    let rad = smin(smax(Param(P, 'tail_rad', 0.35), 0), 0.9);
    rad *= s.CombLoad;
    if (rad > 1e-3) {
      const aTip = smax(eng.ExhaustRadiusM, 0.012) * smax(eng.TipScale, 0.5), fA = smin(343 / (2 * Math.PI * aTip), sr * 0.4);
      const drvFar = this.ens('tmpA', n), scale = sr / (2 * Math.PI * 500);
      let prev = this.radPrev;
      for (let i = 0; i < n; i++) { drvFar[i] = (sig[i] - prev) * scale; prev = sig[i]; }
      if (n > 0) this.radPrev = sig[n - 1];
      let drv = drvFar;
      if (On(vx, 'rad_hp')) {
        const hpNear = this.ens('tmpB', n);
        hpNear.set(sig);
        const ba = cache.butter(1, fA, 'high');
        this.radHP.setCoefficients(ba.b, ba.a); this.radHP.process(hpNear);
        const bias = s.Pov === 'cockpit' ? 0.25 : s.Pov === 'trackside' ? -0.12 : 0;
        const wNear = smin(smax(Param(P, 'rad_near', 0.2) + bias, 0), 0.9);
        drv = this.ens('tmpC', n);
        for (let i = 0; i < n; i++) drv[i] = wNear * hpNear[i] + (1 - wNear) * drvFar[i];
      }
      for (let i = 0; i < n; i++) sig[i] = (1 - rad) * sig[i] + rad * drv[i];
    }
    if (live) {
      const rpmFrac = smin(s.Rpm / smax(eng.RedlineRpm, 1), 1), flow = rpmFrac * (0.35 + 0.65 * s.Throttle);
      const qEx = ((eng.TotalDisplacement * s.Rpm) / 120) * 3;
      const rTip = smax(eng.ExhaustRadiusM, 0.012) * smax(eng.TipScale, 0.5), aTips = this.nchan * Math.PI * rTip * rTip;
      const uAbs = smin((qEx / smax(aTips, 1e-4)) * (0.35 + 0.65 * smin(smax(s.Throttle, 0), 1)), 320);
      this.exitVelocity = uAbs;
      const jetAmp = smin(smax(Math.pow(uAbs / 150, 2), 0.5), 6);
      let shearGain = Param(P, 'shear', 0.1) * flow * jetAmp * (0.3 + 0.7 * s.CombLoad);
      if (!On(vx, 'noise')) shearGain *= 0.7;
      if (shearGain > 1e-4) {
        const ns = this.ens('tmpA', n);
        rng.standardNormal(ns, n);
        this.shearBP.process(ns); this.shearHP.process(ns);
        if (eng.HasCat) shearGain *= 0.7;
        for (let i = 0; i < n; i++) sig[i] += shearGain * ns[i];
      }
      const uEx = 90 * flow, dTip = 2 * rTip, aFl = flow * flow * flow;
      if (aFl > 0.003) {
        const fV = smin(smax((0.2 * uEx) / dTip, 60), 900), vex = this.ens('tmpA', n);
        rng.standardNormal(vex, n);
        Rbj.setBandpass(this.vortex, fV, 6, sr); this.vortex.process(vex);
        const fE = smin((0.2 * uEx) / 0.005, sr * 0.42), edg = this.ens('tmpB', n);
        rng.standardNormal(edg, n);
        Rbj.setBandpass(this.edge, fE, 8, sr); this.edge.process(edg);
        for (let i = 0; i < n; i++) sig[i] += aFl * (0.4 * vex[i] + 0.12 * edg[i]);
      }
    }
    return [sig, bay];
  }
  gearGrainInto(frames: number, s: ExitState, P: Record<string, number> | undefined, o: Float64Array) {
    o.fill(0, 0, frames);
    const gg = (this.eng.GearGrain ?? 0) * Param(P, 'gear_grain', 1);
    if (!(gg > 1e-3 && s.DegPerSample > 1e-12)) return;
    const sr = this.sampleRate, rf = smin(s.Rpm / smax(this.eng.RedlineRpm, 1), 1);
    const fMesh = smax((s.Rpm / 60) * 8.5, 50), inc = (2 * Math.PI * fMesh) / sr;
    const ngr = this.ens('tmpD', frames);
    this.rng.standardNormal(ngr, frames);
    this.grainBP.process(ngr);
    const amp = gg * (0.04 + 0.34 * rf);
    for (let i = 0; i < frames; i++) o[i] = amp * ngr[i] * (0.55 + 0.45 * Math.sin(this.gearPhase + inc * (i + 1)));
    if (frames > 0) this.gearPhase = (this.gearPhase + inc * frames) % (2 * Math.PI);
  }
}

// ---------------------------------------------------------------- listener
export class FlybyDelay {
  private buf: Float64Array; private wp = 0; private prev = 1;
  constructor(maxDelay: number) { this.buf = new Float64Array(maxDelay + 4); }
  process(x: Float64Array, dNew: number, dst: Float64Array) {
    const n = x.length, buf = this.buf, N = buf.length;
    for (let i = 0; i < n; i++) buf[(this.wp + i) % N] = x[i];
    const d1 = smin(smax(dNew, 1), N - 3), step = n > 1 ? (d1 - this.prev) / (n - 1) : 0;
    for (let i = 0; i < n; i++) {
      const d = i === n - 1 ? d1 : this.prev + step * i, idx = this.wp + i - d, i0 = Math.floor(idx), fr = idx - i0;
      const a = buf[((i0 % N) + N) % N], b = buf[(((i0 + 1) % N) + N) % N];
      dst[i] = a * (1 - fr) + b * fr;
    }
    this.prev = d1;
    this.wp = (this.wp + n) % N;
  }
}

export interface POVGeometry {
  GBay: number; GTail: number; DBay: number; DTail: number; BayAlpha: number; BayFc: number; TailAlpha: number | null; TailFc: number | null;
  Strct: number; StrctFc: number; Chassis: number; ChassisFc: number; BoomF: number; Ground: [number, number] | null; Flyby: boolean;
}
const povDefault = (): POVGeometry => ({ GBay: 1, GTail: 1, DBay: 0, DTail: 0, BayAlpha: 0.2, BayFc: 355, TailAlpha: null, TailFc: null, Strct: 0, StrctFc: 800, Chassis: 0, ChassisFc: 90, BoomF: 0, Ground: null, Flyby: false });
const fcMass = (m: number) => 2238.7 / m;

export class ListenerState { Rpm = 0; Speed = 0; DegPerSample = 0; Crank = 0; CombLoad = 0; InjAmt = 0; }

export class ListenerStage {
  pov = 'chase';
  private overLP0 = 0; private overLP1 = 0;
  private eqLo = Biquad.identity(); private eqMid = Biquad.identity(); private eqHi = Biquad.identity(); private eqPres = Biquad.identity();
  private injBP: Biquad; private injBP2: Biquad;
  private povBuf = new Map<string, Float64Array>(); private povLP = new Map<string, OnePole>();
  private stiff = OnePole.identity(); private boom = Biquad.identity();
  private flybyDL = new FlybyDelay(12000); private flybyDG = new FlybyDelay(12000);
  private tkGain = new Map<string, number>(); private flybyLP = OnePole.identity();
  trackX = -60; beamIntakeMouth = true;
  private cabVerb: Reverb; private roomVerb: Reverb;
  private geoKey = ''; private geoCached: POVGeometry = povDefault();
  private b: Record<string, Float64Array> = {};
  constructor(private eng: EnginePreset, private sampleRate: number, private cache: FilterCache, private rng: PortableRNG, block = 256) {
    const sr = sampleRate;
    this.roomVerb = new Reverb(sr, 0.16, 1, 0.78, block);
    this.cabVerb = new Reverb(sr, 0.16, 0.22, 0.42, block);
    const sec = FilterDesign.bandpassSections(2, 5000 / (sr / 2), smin(9000, sr * 0.45) / (sr / 2));
    this.injBP = Biquad.of(sec[0].b, sec[0].a); this.injBP2 = Biquad.of(sec[1].b, sec[1].a);
  }
  private ens(k: string, n: number) { let a = this.b[k]; if (!a || a.length !== n) { a = new Float64Array(n); this.b[k] = a; } return a; }
  private get race() { return !!this.eng.StraightCut || this.eng.ExhaustOpenness > 0.85; }
  geometry(): POVGeometry {
    const race = this.race, key = this.pov + '|' + race;
    if (this.geoKey === key) return this.geoCached;
    const c = 343, sr = this.sampleRate, g = povDefault();
    if (this.pov === 'cockpit') {
      const rBay = 1.5, rTail = 3.2, nr = this.eng.CabinNrDb ? this.eng.CabinNrDb : race ? 2 : 5;
      const aFw = smin(Math.pow(10, -nr / 20), 0.9), mFw = race ? 6.3 : 11, mRr = race ? 6.3 : 13, aRr = aFw * 0.95;
      g.GBay = 1; g.GTail = rBay / rTail; g.DBay = 0; g.DTail = Math.trunc(((rTail - rBay) / c) * sr);
      g.BayAlpha = aFw; g.BayFc = fcMass(mFw); g.TailAlpha = aRr; g.TailFc = fcMass(mRr);
      g.Strct = race ? 0.55 : 0.4; g.StrctFc = 2000; g.Chassis = race ? 0.6 : 0.45; g.ChassisFc = 90; g.BoomF = c / (2 * 2.4);
    } else if (this.pov === 'trackside') {
      g.GBay = race ? 0.7 : 0.45; g.GTail = 1; g.BayAlpha = race ? 0.35 : 0.08; g.BayFc = fcMass(6.3); g.StrctFc = 800; g.Flyby = true;
    } else {
      const d = 6, hs = 0.3, hr = 1.2, car = 4.5, rTail = d, rBay = d + car;
      const delta = Math.sqrt(d * d + (hs + hr) * (hs + hr)) - Math.sqrt(d * d + (hr - hs) * (hr - hs));
      g.GBay = rTail / rBay; g.GTail = 1; g.DBay = Math.trunc(((rBay - rTail) / c) * sr); g.DTail = 0;
      g.BayAlpha = race ? 0.35 : 0.22; g.BayFc = fcMass(6.3); g.StrctFc = 800; g.Chassis = 0.3; g.ChassisFc = 70;
      g.Ground = [Math.trunc((delta / c) * sr), 0.8];
    }
    this.geoKey = key; this.geoCached = g;
    return g;
  }
  processShared(input: Float64Array, bayIn: Float64Array, bayiIn: Float64Array, mouthIn: Float64Array | null, s: ListenerState, P: Record<string, number> | undefined) {
    const n = input.length, sr = this.sampleRate, eng = this.eng, cache = this.cache;
    const sig = this.ens('out', n);
    sig.set(input);
    const bay = this.ens('bay', n);
    bay.set(bayIn);
    const live = s.DegPerSample > 1e-12, over = 1 - s.CombLoad;
    if (over > 0.05 && live) {
      const aLP = Math.exp((-2 * Math.PI * (5200 - 3400 * over)) / sr), oma = 1 - aLP;
      let s0 = this.overLP0, s1 = this.overLP1;
      for (let i = 0; i < n; i++) {
        const x = sig[i], y0 = oma * x + s0; s0 = aLP * y0;
        const y1 = oma * y0 + s1; s1 = aLP * y1;
        sig[i] = (1 - over) * x + over * y1;
      }
      this.overLP0 = s0; this.overLP1 = s1;
    }
    this.eq(this.eqLo, Param(P, 'eq_low', 0), 120, 0.7, sig);
    this.eq(this.eqMid, Param(P, 'eq_mid', 0), 850, 0.8, sig);
    this.eq(this.eqHi, Param(P, 'eq_high', 0), 4500, 0.7, sig);
    this.eq(this.eqPres, Param(P, 'presence', 0), 3000, 0.6, sig);
    const mech = Param(P, 'mech', 0.3);
    if (mech > 1e-3 && live) {
      const spacing = 720 / Math.max(2 * eng.NumCylinders, 1), nzm = this.ens('nz', n);
      this.rng.standardNormal(nzm, n);
      const rpmFrac = smin(s.Rpm / smax(eng.RedlineRpm, 1), 1), nSc = Math.pow(4 / Math.max(eng.NumCylinders, 1), 0.5);
      const amp = mech * 0.05 * nSc * (1 - 0.85 * rpmFrac);
      let prev = n > 0 ? nzm[0] : 0;
      for (let i = 0; i < n; i++) {
        const cur = nzm[i], phT = ((s.Crank + s.DegPerSample * i) % spacing) / spacing;
        nzm[i] = (cur - prev) * Math.exp(-phT * 13); prev = cur;
        bay[i] += amp * nzm[i];
      }
    }
    if (s.InjAmt > 1e-3) {
      const nz = this.ens('nz', n);
      this.rng.standardNormal(nz, n);
      this.injBP.process(nz); this.injBP2.process(nz);
      for (let i = 0; i < n; i++) bay[i] += s.InjAmt * nz[i];
    }
    const geo = this.geometry();
    const tail = this.ens('tail', n);
    if (geo.DTail > 0) this.povDelay(sig, 'tail_d', geo.DTail, tail); else tail.set(sig);
    const tailPre = this.ens('tailPre', n);
    tailPre.set(tail);
    if (geo.TailFc !== null && geo.TailAlpha !== null) this.povPartition(tail, 'tail_p', geo.TailAlpha, geo.TailFc, tail);
    let bayP = bay;
    if (geo.DBay > 0) { bayP = this.ens('bayP', n); this.povDelay(bay, 'bay_d', geo.DBay, bayP); }
    const bayAir = this.ens('bayAir', n);
    this.povPartition(bayP, 'bay_p', geo.BayAlpha, geo.BayFc, bayAir);
    const bayi = this.ens('bayi', n);
    bayi.set(bayiIn);
    if (geo.Flyby) {
      let x = this.trackX + Math.abs(s.Speed) * (n / sr);
      if (x > 100) x -= 200;
      this.trackX = x;
      if (mouthIn && this.beamIntakeMouth) {
        const beamed = this.ens('beam', n);
        this.tkIntake(mouthIn, x, beamed);
        for (let i = 0; i < n; i++) bayi[i] += beamed[i] - mouthIn[i];
      }
    }
    let bayiP = bayi;
    if (geo.DBay > 0) { bayiP = this.ens('bayiP', n); this.povDelay(bayi, 'bayi_d', geo.DBay, bayiP); }
    const aHi = smin(geo.BayAlpha * 2.2 + 0.15, 0.8), bayiAir = this.ens('bayiAir', n);
    this.povPartition(bayiP, 'bayi_p', aHi, 2400, bayiAir);
    for (let i = 0; i < n; i++) bayAir[i] += bayiAir[i];
    if (geo.Strct > 0) {
      const st = this.ens('st', n);
      this.povLowPass(bayP, 'st1', geo.StrctFc, st);
      this.povLowPass(st, 'st2', geo.StrctFc, st);
      for (let i = 0; i < n; i++) bayAir[i] += geo.Strct * st[i];
    }
    if (geo.Flyby) this.tkDirectivity(tail, this.trackX, tail);
    for (let i = 0; i < n; i++) sig[i] = geo.GTail * tail[i] + geo.GBay * bayAir[i];
    if (geo.Ground && geo.Ground[0] > 0) {
      const gref = this.ens('gref', n);
      this.povDelay(sig, 'gnd', geo.Ground[0], gref);
      this.povLowPass(gref, 'gnd_lp', 1800, gref);
      for (let i = 0; i < n; i++) sig[i] += 0.45 * gref[i];
    }
    if (geo.BoomF > 0) {
      const ba = cache.butter(1, 90, 'high'); this.stiff.setCoefficients(ba.b, ba.a); this.stiff.process(sig);
      const bb = cache.peaking(geo.BoomF, 2.2, 5); this.boom.setCoefficients(bb.b, bb.a); this.boom.process(sig);
    }
    if (geo.Chassis > 0) {
      const chas = this.ens('st', n);
      this.povLowPass(tailPre, 'chassis', geo.ChassisFc, chas);
      for (let i = 0; i < n; i++) sig[i] += geo.Chassis * chas[i];
    }
    if (geo.Flyby) {
      const x = this.trackX, L = 12, hm = 1.2, hs = this.race ? 0.55 : 0.33;
      const r1 = Math.sqrt(x * x + L * L + (hm - hs) * (hm - hs)), r2 = Math.sqrt(x * x + L * L + (hm + hs) * (hm + hs));
      const src = this.ens('src', n);
      src.set(sig);
      this.flybyDL.process(src, (r1 / 343) * sr, sig);
      const g1 = L / r1;
      for (let i = 0; i < n; i++) sig[i] *= g1;
      const gnd = this.ens('gnd', n);
      this.flybyDG.process(src, (r2 / 343) * sr, gnd);
      const g2 = (0.9 * L) / r2;
      for (let i = 0; i < n; i++) gnd[i] *= g2;
      this.povLowPass(gnd, 'tk_gnd', smin(smax((9000 * L) / r2, 1500), sr * 0.45), gnd);
      for (let i = 0; i < n; i++) sig[i] += gnd[i];
      const ba = cache.butter(1, smin(800 + 16000 / (1 + r1 / 30), sr * 0.45));
      this.flybyLP.setCoefficients(ba.b, ba.a); this.flybyLP.process(sig);
    }
    if (this.pov === 'cockpit') { this.cabVerb.mix = 0.6 * Param(P, 'reverb', 0.2); this.cabVerb.process(sig, sig); }
    else { this.roomVerb.mix = Param(P, 'reverb', 0.2) + (eng.HasCat ? 0.05 : 0); this.roomVerb.process(sig, sig); }
    return sig;
  }
  private eq(f: Biquad, gain: number, f0: number, q: number, sig: Float64Array) {
    if (!(Math.abs(gain) > 0.1)) return;
    const ba = this.cache.peaking(f0, q, gain);
    f.setCoefficients(ba.b, ba.a); f.process(sig);
  }
  private povDelay(x: Float64Array, key: string, d: number, dst: Float64Array) {
    const n = x.length;
    let buf = this.povBuf.get(key);
    if (!buf || buf.length !== d) { buf = new Float64Array(d); this.povBuf.set(key, buf); }
    // dst may not alias x here (callers pass distinct buffers)
    for (let i = 0; i < n; i++) dst[i] = i < d ? buf[i] : x[i - d];
    for (let k = 0; k < d; k++) { const j = n + k; buf[k] = j < d ? buf[j] : x[j - d]; }
  }
  private tkBeam(sig: Float64Array, cosT: number, aMouth: number, key: string, lpKey: string, dst: Float64Array) {
    const sr = this.sampleRate, fc = smin(343 / (2 * Math.PI * smax(aMouth, 0.005)), sr * 0.45);
    const b = 0.85, A = 1 - 0.5 * b, B = 0.5 * b, norm = 1 / Math.sqrt(A * A + (B * B) / 3), dNew = norm * (A + B * cosT);
    const dOld = this.tkGain.get(key) ?? dNew;
    this.tkGain.set(key, dNew);
    const n = sig.length, low = this.ens('lp', n);
    this.povLowPass(sig, lpKey, fc, low);
    const step = n > 1 ? (dNew - dOld) / (n - 1) : 0;
    for (let i = 0; i < n; i++) { const g = n > 1 && i === n - 1 ? dNew : i * step + dOld; dst[i] = low[i] + g * (sig[i] - low[i]); }
  }
  private tkDirectivity(tail: Float64Array, x: number, dst: Float64Array) {
    const L = 12, hm = 1.2, hs = this.race ? 0.55 : 0.33, aTip = this.eng.ExhaustRadiusM * smax(this.eng.TipScale, 0.5);
    const r1 = Math.sqrt(x * x + L * L + (hm - hs) * (hm - hs));
    this.tkBeam(tail, x / r1, aTip, 'tail', 'tk_tail', dst);
  }
  private tkIntake(mouth: Float64Array, x: number, dst: Float64Array) {
    const e = this.eng, L = 12, hm = 1.2, hi = this.race ? 0.9 : 0.6;
    const q = ((e.TotalDisplacement * e.RedlineRpm) / 120) * (e.VeMax ?? 0.9) * (1 + smax(e.BoostBar ?? 0, 0));
    const aIn = Math.sqrt(q / (Math.PI * 35)), r = Math.sqrt(x * x + L * L + (hm - hi) * (hm - hi));
    this.tkBeam(mouth, -x / r, aIn, 'intake', 'tk_intake', dst);
  }
  private povLowPass(x: Float64Array, key: string, fc: number, dst: Float64Array) {
    const ba = this.cache.butter(1, fc);
    let f = this.povLP.get(key);
    if (!f) { f = OnePole.of(ba.b, ba.a); this.povLP.set(key, f); } else f.setCoefficients(ba.b, ba.a);
    if (dst !== x) dst.set(x);
    f.process(dst);
  }
  private povPartition(x: Float64Array, key: string, alpha: number, fc: number, dst: Float64Array) {
    const n = x.length, lp = this.ens('lp', n);
    this.povLowPass(x, key, fc, lp);
    for (let i = 0; i < n; i++) dst[i] = alpha * x[i] + (1 - alpha) * lp[i];
  }
}
