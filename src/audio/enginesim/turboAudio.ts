// Induction audio (EngineSim/Core/TurboAudio): intake roar, ITB howl, blower / turbo / hybrid whines, the lift-off
// valve, gearbox whine (InductionStage), and the live-turbo voice: blade tones, buzz-saw, tip noise, whoosh, surge,
// reverse-flow hiss, the BOV jet and the intake radiation (TurboStage).

import { BA, Biquad, ExhaustWaveguide, FilterCache, FilterDesign, PortableRNG, Reverb, smax, smin } from './foundation';
import { EnginePreset } from './data';
import { Table2D, TurboSystem, Twin, TURBO } from './engine';

type H = [number, number][];
const Pd = (d: Record<string, number> | undefined, k: string, def: number) => (d && k in d ? d[k] : def);
function rbjBandpass(f0: number, q: number, rate: number, b: number[], a: number[]) {
  const w0 = (2 * Math.PI * f0) / rate, alpha = Math.sin(w0) / (2 * q), cw = Math.cos(w0), a0 = 1 + alpha;
  b[0] = alpha / a0; b[1] = 0; b[2] = -alpha / a0; a[0] = 1; a[1] = (-2 * cw) / a0; a[2] = (1 - alpha) / a0;
}
const hypot = (x: number, y: number) => Math.sqrt(x * x + y * y);

export interface DriveState { Gear: number; NumGears: number; Clutch: number; Speed: number; WheelRadius: number; FinalDrive: number; GasTorque: number }
export const driveDefault = (): DriveState => ({ Gear: 0, NumGears: 6, Clutch: 1, Speed: 0, WheelRadius: 0.32, FinalDrive: 3.5, GasTorque: 0 });
export interface InductionState { Rpm: number; Throttle: number; Boost: number; DegPerSample: number; HybridOn: boolean; Drive: DriveState }
export interface TurboBlockInput { Rpm: number; SuperVol: number; TurboVol: number; BladeVol: number; Gain: number; CombLoad: number; AgcEnabled: boolean; MapPa: number }
export const turboInputDefault = (): TurboBlockInput => ({ Rpm: 0, SuperVol: 0.6, TurboVol: 0.4, BladeVol: 1, Gain: 1, CombLoad: 1, AgcEnabled: true, MapPa: 101325 });

const PERFECT_FIFTH: H = [[1, 1], [1.5, 0.6]];
const AUG_TRIAD: H = [[1, 1], [1.26, 0.5], [1.587, 0.45]];
export const TURBO_V7: H = [[0.5, 0.55], [1, 1], [1.25, 0.5], [1.5, 0.62], [1.78, 0.42]];
export const BDIM_HZ = [246.94, 293.66, 349.23];
const H_SCRM: H = [[1, 1], [2, 0.9], [3, 0.8], [4, 0.68], [5, 0.55], [6, 0.42], [8, 0.25], [10, 0.14]];
const H_ITB: H = [[1, 1], [2, 0.85], [3, 0.6], [4, 0.42], [5, 0.28], [6, 0.18], [8, 0.1]];
const H_CENTRIFUGAL: H = [[1, 1], [2, 0.25]];
export const H_ROOTS: H = [[1, 1], [2, 0.5], [3, 0.28]];
const H_MOTOR: H = [[1, 1], [2, 0.28]];
const H_GW_INPUT: H = [[1, 1], [2, 0.55], [3, 0.28]];
const H_GW_OTHER: H = [[1, 1], [2, 0.3]];
const H_FINAL: H = [[1, 1], [2, 0.4]];
const OTHER_GEARS: [number, string][] = [[-1, 'gwa'], [2, 'gwb']];

export class InductionStage {
  private nCylinders: number;
  private intakeBP: Biquad; private intakeLP: Biquad; private bovJet = Biquad.identity(); private bovLo = Biquad.identity();
  private wallOut = Biquad.identity(); private wallGw = Biquad.identity();
  private indReverb: Reverb; private gearReverb: Reverb;
  phases = new Map<string, number>();
  thrRef = 0; bovEnv = 0; bovPr0 = 0.7; bdimPhase = 0; seqPrev = 0; seqSurge = 0; flutterPhase = 0; bovPrev = 0;
  ssqv = false; flutter = false; oChord = false;
  turbo: TurboStage | null = null;
  turboInput: TurboBlockInput = turboInputDefault();
  private bay = new Float64Array(0); private mouth = new Float64Array(0); private indBuf = new Float64Array(0); private gwBuf = new Float64Array(0);
  private nzBuf = new Float64Array(0); private whBuf = new Float64Array(0); private jetBuf = new Float64Array(0); private thumpBuf = new Float64Array(0);
  private rbjB = [0, 0, 0]; private rbjA = [0, 0, 0];
  constructor(private eng: EnginePreset, private sampleRate: number, private cache: FilterCache, private rng: PortableRNG, block = 256) {
    this.nCylinders = eng.NumCylinders;
    const sr = sampleRate;
    const fIntake = smin(smax(343 / (4 * smax(eng.IntakeRunnerM ?? 0.3, 0.05)), 90), 900);
    const bp = FilterDesign.peaking(fIntake, 1.1, 7, sr);
    this.intakeBP = Biquad.of(bp.b, bp.a);
    const lp = FilterDesign.butter(2, smin(2.2 * fIntake + 900, sr * 0.45) / (sr / 2), 'low');
    this.intakeLP = Biquad.of(lp.b, lp.a);
    this.indReverb = new Reverb(sr, 0, 0.7, 0.7, block);
    this.gearReverb = new Reverb(sr, 0, 0.6, 0.66, block);
  }
  get bovEnvelope() { return this.turbo ? this.turbo.bovEnv : this.bovEnv; }
  private ensureBuffers(n: number) {
    if (this.bay.length === n) return;
    this.bay = new Float64Array(n); this.mouth = new Float64Array(n); this.indBuf = new Float64Array(n); this.gwBuf = new Float64Array(n);
    this.nzBuf = new Float64Array(n); this.whBuf = new Float64Array(n); this.jetBuf = new Float64Array(n); this.thumpBuf = new Float64Array(n);
  }
  private whine(freq: number, frames: number, harmonics: H, key: string) {
    const sr = this.sampleRate, ph0 = this.phases.get(key) ?? 0, inc = (2 * Math.PI * freq) / sr, o = this.whBuf, nyq = sr * 0.47;
    o.fill(0, 0, frames);
    for (const [h, a] of harmonics) {
      if (!(h * freq < nyq)) continue;
      for (let i = 0; i < frames; i++) o[i] += a * Math.sin(h * (ph0 + inc * i));
    }
    this.phases.set(key, (ph0 + inc * frames) % (2 * Math.PI));
    return o;
  }
  /** Returns [bay, mouth, duck]; buffers owned by the stage. */
  process(frames: number, s: InductionState, P: Record<string, number> | undefined): [Float64Array, Float64Array, number] {
    this.ensureBuffers(frames);
    const bay = this.bay, mouth = this.mouth, sr = this.sampleRate, eng = this.eng;
    bay.fill(0);
    if (!(s.DegPerSample > 1e-12)) { mouth.fill(0); return [bay, mouth, 0]; }
    const rpmFrac = smin(s.Rpm / smax(eng.RedlineRpm, 1), 1);
    let intakeGain = Pd(P, 'intake', 0.5) * s.Throttle * (0.25 + 0.75 * rpmFrac);
    if (eng.BoostBar > 0) intakeGain *= 1 + 1.1 * smin(smax(s.Boost, 0) / eng.BoostBar, 1);
    if (intakeGain > 1e-4) {
      const nz = this.nzBuf;
      this.rng.standardNormal(nz, frames);
      this.intakeBP.process(nz, frames); this.intakeLP.process(nz, frames);
      for (let i = 0; i < frames; i++) bay[i] += intakeGain * nz[i];
    }
    if (eng.IndividualThrottle) {
      const fireHz = (s.Rpm * this.nCylinders) / 120, thr = smin(smax(s.Throttle, 0), 1), scrm = eng.RedlineRpm >= 11000;
      const howlGain = (scrm ? 0.38 : 0.16) * (0.15 + 0.85 * thr) * Math.pow(rpmFrac, 1.5);
      if (howlGain > 1e-4 && fireHz > 20 && fireHz < sr * 0.4) {
        const howl = this.whine(fireHz, frames, scrm ? H_SCRM : H_ITB, 'itb');
        for (let i = 0; i < frames; i++) bay[i] += howlGain * howl[i];
      }
    }
    mouth.set(bay);
    const gw = this.gearboxAudio(frames, s, P), ind = this.inductionAudio(frames, s, P);
    this.wallFilter(ind, gw, P);
    if (Pd(P, 'spool_reverb', 0) > 1e-3) { this.indReverb.mix = Pd(P, 'spool_reverb', 0); this.indReverb.process(ind, ind); }
    if (Pd(P, 'gearbox_reverb', 0) > 1e-3) { this.gearReverb.mix = Pd(P, 'gearbox_reverb', 0); this.gearReverb.process(gw, gw); }
    for (let i = 0; i < frames; i++) bay[i] += ind[i] + gw[i];
    if (this.turbo) { for (let i = 0; i < frames; i++) mouth[i] += ind[i]; return [bay, mouth, 0]; }
    return [bay, mouth, smin(0.4 * this.bovEnv, 0.4)];
  }
  inductionAudio(frames: number, s: InductionState, P: Record<string, number> | undefined) {
    this.ensureBuffers(frames);
    const o = this.indBuf, sr = this.sampleRate, rpm = s.Rpm, eng = this.eng, rng = this.rng;
    o.fill(0);
    const sv = Pd(P, 'super_vol', 0.5), tv = Pd(P, 'turbo_vol', 0.5);
    const bfrac = eng.BoostBar !== 0 ? smin(s.Boost / smax(eng.BoostBar, 0.05), 1) : 0;
    if (sv > 1e-3 && (eng.Induction === 'roots' || eng.Induction === 'centrifugal') && bfrac > 0.01) {
      let ratio = eng.BlowerRatio > 0 ? eng.BlowerRatio : 9, harm = H_ROOTS;
      if (eng.Induction === 'centrifugal') { ratio *= 2.5; harm = H_CENTRIFUGAL; }
      const f = (rpm / 60) * ratio;
      if (f > 20 && f < sr * 0.45) { const w = this.whine(f, frames, harm, 'whine'); for (let i = 0; i < frames; i++) o[i] += sv * bfrac * 0.5 * w[i]; }
    }
    if (tv > 1e-3 && eng.Induction === 'turbo' && this.turbo) {
      const ti = this.turboInput;
      ti.Rpm = rpm; ti.TurboVol = tv; ti.SuperVol = sv; ti.BladeVol = Pd(P, 'blade_vol', 1);
      this.turbo.oChord = this.oChord;
      const t = this.turbo.process(frames, ti);
      for (let i = 0; i < frames; i++) o[i] += t[i];
    } else if (tv > 1e-3 && eng.Induction === 'turbo') {
      const voicing = this.oChord ? TURBO_V7 : PERFECT_FIFTH, sub = eng.InductionSubtype;
      if (bfrac > 0.02) {
        if (sub === 'sequential') {
          const prim = smin(bfrac / 0.5, 1), sec = smax(0, (bfrac - 0.45) / 0.55);
          const f1 = smin(1600 + prim * 4200, sr * 0.45), f2 = smin(780 + sec * 3500, sr * 0.45);
          const w1 = this.whine(f1, frames, voicing, 'seq');
          for (let i = 0; i < frames; i++) o[i] += tv * prim * 0.22 * w1[i];
          if (sec > 1e-3) { const w2 = this.whine(f2, frames, voicing, 'seq2'); for (let i = 0; i < frames; i++) o[i] += tv * sec * 0.3 * w2[i]; }
          if (sec - this.seqPrev > 0.004) this.seqSurge = smin(1, this.seqSurge + (sec - this.seqPrev) * 8);
          this.seqPrev = sec;
          const nz = this.nzBuf;
          if (this.seqSurge > 1e-3) {
            rng.standardNormal(nz, frames);
            for (let i = 0; i < frames; i++) o[i] += tv * 0.5 * nz[i] * Math.exp(-i / (sr * 0.18)) * this.seqSurge;
            this.seqSurge *= Math.exp(-frames / (sr * 0.25));
          }
          rng.standardNormal(nz, frames);
          for (let i = 0; i < frames; i++) o[i] += tv * (prim + sec) * 0.16 * nz[i];
        } else if (sub === 'twin_scroll') {
          const f = smin(1150 + bfrac * 5300, sr * 0.45), amp = tv * bfrac * 0.32, w = this.whine(f, frames, voicing, 'whine'), nz = this.nzBuf;
          rng.standardNormal(nz, frames);
          for (let i = 0; i < frames; i++) o[i] += amp * w[i] + amp * 0.18 * nz[i];
        } else {
          const f = 900 + bfrac * 5200, amp = tv * bfrac * 0.3, w = this.whine(smin(f, sr * 0.45), frames, voicing, 'whine'), nz = this.nzBuf;
          rng.standardNormal(nz, frames);
          for (let i = 0; i < frames; i++) o[i] += amp * w[i] + amp * 0.5 * nz[i];
        }
        if (sub === 'twincharge') {
          const ratio = eng.BlowerRatio > 0 ? eng.BlowerRatio : 9, fb = (rpm / 60) * ratio;
          const low = smax(0, 1 - smin(rpm / smax(eng.RedlineRpm, 1), 1) / 0.7);
          if (fb > 20 && fb < sr * 0.45 && low > 0.01) { const w = this.whine(fb, frames, H_ROOTS, 'whine'); for (let i = 0; i < frames; i++) o[i] += sv * (0.3 + 0.5 * low) * 0.5 * w[i]; }
        }
      }
      this.liftOff(o, frames, s, tv, bfrac);
    }
    const hv = Pd(P, 'hybrid_vol', 0.5), mgu = eng.MguWhine ?? 0;
    if (hv > 1e-3) {
      if (eng.HybridKw > 0 && s.HybridOn && s.Throttle > 0.02) {
        const fm = (rpm / 60) * 14;
        if (fm > 60 && fm < sr * 0.45) {
          const amp = hv * (0.18 + 0.3 * mgu) * smin(s.Throttle, 1), w = this.whine(fm, frames, H_MOTOR, 'motor');
          for (let i = 0; i < frames; i++) o[i] += amp * w[i];
        }
      }
      if (eng.ElectricTurbo) {
        let present = bfrac;
        if (mgu > 1e-3) present = smax(bfrac, 0.28 * smin(rpm / smax(eng.RedlineRpm, 1), 1));
        if (present > 0.02) {
          const fe = smin((1600 + 2400 * bfrac) * (1 + 0.3 * mgu), 5200), amp = hv * (0.2 + 0.38 * mgu) * present;
          const w = this.whine(smin(fe, sr * 0.45), frames, H_MOTOR, 'ecomp'), nz = this.nzBuf;
          rng.standardNormal(nz, frames);
          for (let i = 0; i < frames; i++) o[i] += amp * w[i] + amp * 0.1 * nz[i];
        }
      }
    }
    return o;
  }
  wallFilter(ind: Float64Array, gw: Float64Array, P: Record<string, number> | undefined) {
    const wt = Pd(P, 'wall_thickness', 0.5);
    if (!(wt > 1e-3)) return;
    const ba = this.cache.butter(2, smin(smax(7000 - 5600 * wt, 900), this.sampleRate * 0.45));
    this.wallOut.setCoefficients(ba.b, ba.a); this.wallGw.setCoefficients(ba.b, ba.a);
    this.wallOut.process(ind); this.wallGw.process(gw);
  }
  private liftOff(o: Float64Array, frames: number, s: InductionState, tv: number, bfrac: number) {
    const sr = this.sampleRate;
    this.thrRef = smax(s.Throttle, this.thrRef * 0.995);
    if (this.thrRef - s.Throttle > 0.3 && s.Boost > 0.1 && this.bovEnv < 0.5) { this.bovEnv = 1; this.bovPr0 = smax(s.Boost, 0.1); this.bdimPhase = 0; }
    if (!(this.bovEnv > 1e-3)) return;
    if (this.oChord) {
      const inc = (2 * Math.PI) / sr;
      for (let i = 0; i < frames; i++) {
        let chord = 0;
        for (const fz of BDIM_HZ) chord += Math.sin(this.bdimPhase * (fz / BDIM_HZ[0]) + inc * fz * i);
        o[i] += tv * 0.7 * chord * Math.exp(-i / (sr * 0.18)) * this.bovEnv;
      }
      this.bdimPhase += inc * BDIM_HZ[0] * frames;
      this.bovEnv *= Math.exp(-frames / (sr * 0.2));
      return;
    }
    const noise = this.nzBuf;
    this.rng.standardNormal(noise, frames);
    const bov = 0.42 + tv, V = 0.006, CD = 0.6, C0 = 343;
    let A = 4e-4, D = 0.025;
    if (this.flutter && !this.ssqv) { A = 0.8e-4; D = 0.05; } else if (this.ssqv) { A = 3e-4; D = 0.02; }
    const tau = V / (A * CD * C0), pr = 1 + this.bovPr0 * this.bovEnv;
    const u = smin(Math.sqrt(smax(5 * (1 - Math.pow(pr, -2 / 7)), 0)), 1);
    const fPk = smin(smax((0.2 * (u * C0)) / D, 120), sr * 0.42);
    const jet = this.jetBuf;
    jet.set(noise);
    rbjBandpass(fPk, 1.1, sr, this.rbjB, this.rbjA);
    this.bovJet.setCoefficients(this.rbjB, this.rbjA);
    this.bovJet.process(jet, frames);
    const amp = bov * Math.pow(u, 4) * 3.2;
    if (this.ssqv) for (let i = 0; i < frames; i++) o[i] += amp * 1.25 * jet[i];
    else if (this.flutter) {
      const fl = 13 + 11 * bfrac, thump = this.thumpBuf;
      thump.set(noise);
      const uMouth = (u * C0 * A) / (0.785 * D * D), fLo = smin(smax((0.2 * uMouth) / D, 45), 400);
      rbjBandpass(fLo, 0.8, sr, this.rbjB, this.rbjA);
      this.bovLo.setCoefficients(this.rbjB, this.rbjA);
      this.bovLo.process(thump, frames);
      const mono = bov * (u * u) * 3.9;
      let lastPh = this.flutterPhase;
      for (let i = 0; i < frames; i++) {
        const ph = this.flutterPhase + (2 * Math.PI * fl * i) / sr;
        lastPh = ph;
        const pulse = Math.pow(smin(smax(Math.sin(ph), 0), 1), 2);
        o[i] += (mono * (1.6 + 0.9 * bfrac) * thump[i] + amp * jet[i]) * pulse;
      }
      if (frames > 0) this.flutterPhase = lastPh % (2 * Math.PI);
    } else {
      let prev = this.bovPrev;
      for (let i = 0; i < frames; i++) { const cur = jet[i]; o[i] += amp * 0.8 * (0.5 * (cur + prev)); prev = cur; }
      if (frames > 0) this.bovPrev = jet[frames - 1];
    }
    this.bovEnv *= Math.exp(-frames / (sr * tau));
  }
  gearboxAudio(frames: number, s: InductionState, P: Record<string, number> | undefined) {
    this.ensureBuffers(frames);
    const gw = this.gwBuf, sr = this.sampleRate, rpm = s.Rpm, dt = s.Drive, eng = this.eng;
    gw.fill(0);
    const gm = Pd(P, 'gear_mesh', 0.1);
    if (gm > 1e-3 && dt.Gear > 0 && dt.Clutch > 0.6 && rpm > 400) {
      const fMesh = (rpm / 60) * 21;
      if (fMesh < sr * 0.42) {
        const loadT = smin(Math.abs(dt.GasTorque) / 600, 1), w = this.whine(fMesh, frames, H_MOTOR, 'mesh');
        for (let i = 0; i < frames; i++) gw[i] += gm * 0.22 * loadT * w[i];
      }
    }
    const gv = Pd(P, 'gearbox_vol', 0.5);
    if (!(eng.StraightCut && gv > 1e-3 && dt.Gear > 0 && rpm > 350)) return gw;
    const erps = rpm / 60, fIn = erps * 8.5;
    if (fIn > 30 && fIn < sr * 0.45) { const w = this.whine(fIn, frames, H_GW_INPUT, 'gwinput'); for (let i = 0; i < frames; i++) gw[i] += gv * 0.22 * w[i]; }
    const fSel = gearMeshHz(erps, dt.Gear);
    if (fSel > 30 && fSel < sr * 0.45) { const w = this.whine(fSel, frames, AUG_TRIAD, 'gearbox'); for (let i = 0; i < frames; i++) gw[i] += gv * 0.4 * w[i]; }
    for (const [off, ph] of OTHER_GEARS) {
      const g2 = dt.Gear + off;
      if (g2 >= 1 && g2 <= dt.NumGears) {
        const f2 = gearMeshHz(erps, g2);
        if (f2 > 30 && f2 < sr * 0.45) { const w = this.whine(f2, frames, H_GW_OTHER, ph); for (let i = 0; i < frames; i++) gw[i] += gv * 0.07 * w[i]; }
      }
    }
    if (dt.Speed > 0.4) {
      const wheelRps = dt.Speed / (2 * Math.PI * smax(dt.WheelRadius, 0.05)), ff = wheelRps * dt.FinalDrive * 9;
      if (ff > 30 && ff < sr * 0.45) { const w = this.whine(ff, frames, H_FINAL, 'finaldrive'); for (let i = 0; i < frames; i++) gw[i] += gv * 0.13 * w[i]; }
    }
    return gw;
  }
}
const gearMeshHz = (erps: number, g: number) => erps * (11 + 1.5 * (g - 1));

// ---------------------------------------------------------------- the live turbo's voice
const BUZZ_AMPS = [
  [0.35341580256177, 0.8459431545680802, 0.6068864620086254, 0.8064256244816588, 0.9845926583976219, 0.6769471092873036, 0.6507843245619565, 0.35043579335183306, 0.4879072860713098, 0.6499177505778919, 0.7754609972846582, 0.8626173252730627],
  [0.9363898624207119, 0.3932186120314751, 0.6663888064716361, 0.8252869013714244, 0.7683092686187396, 0.6274270018214865, 0.44339436320845654, 0.6435361223637492, 0.5606692825695412, 0.6341808083961118, 0.556123270046415, 0.8865425960164823],
  [0.42631613344187713, 0.818783211039285, 0.5956618305501982, 0.5985175008794597, 0.7440659080436871, 0.6660343407198417, 0.5904201849076103, 0.3009988163939307, 0.3645836420927264, 0.7965760756076489, 0.667041917735638, 0.7873123244618783],
  [0.5161135601084847, 0.624097475908092, 0.8192930404784267, 0.6400776600962277, 0.3958132831582156, 0.5404755707930509, 0.5270983187707101, 0.5102932330226277, 0.41585098032605117, 0.5904312408012764, 0.6136844602519063, 0.842430263069812],
];
const BUZZ_PHASES = [
  [2.3934531395722667, 0.4142780676098018, 1.8104188004521236, 5.714976134662333, 1.3407001765426092, 2.840694852100503, 5.850767421706124, 0.15644184669883657, 3.773248848427082, 5.969663651098936, 1.4469929888887219, 3.4461621625599794],
  [4.829412283462077, 1.9728285569271564, 3.5978049650019632, 1.7344161706617574, 2.8452121451890338, 2.2177630732286318, 4.1304408246452216, 2.3269158544138255, 2.8844811800918637, 4.5195134617243085, 2.594827662322223, 5.69505740015954],
  [6.003207473427384, 4.290747747040749, 0.33380756349819235, 1.9405214189992375, 3.7232724204527523, 1.4772615187986482, 6.062912790085486, 5.937737990090124, 5.330502734303199, 2.9676116686800316, 5.28699819970663, 0.8237681658719432],
  [5.003722773016753, 3.2821771742341275, 2.8941401507938687, 4.889516058500303, 5.574836484490733, 4.240514631073027, 5.029409864857347, 5.900436635499321, 0.2554404506906968, 5.5018454473587335, 1.7376457842104762, 2.9892283498825267],
];
const TONE = 0.36, TONE_POD = 1.43, BUZZ = 0.05, TCN = 0.316, FLUTTER_LIT = 5.5, TCN_Q = 20, WHOOSH = 0.03;
const SURGE_K = 60, WHP = 3, CF = 0.3, MONO = 0.25, ST = 0.2, HISS_Q = 0.7;
const SW_CF = 0.1, SW_ST = 0.1, SW_CHORD = 0.4, SW_LC = 0.1, SW_Q = 0.6;
const RS_F = 0.7, RS_Q = 5, RS = 0.25, BOV = 4, DUCT_DB = 10, DUCT_Q = 12;
const AIRBOX_VOL_X = 3, AIRBOX_DUCT_M = 0.4, AIRBOX_HF_TL_DB = 12, POD_DUCT_M = 0.25;

const BUFS = ['outBuf', 'surge', 'pArr', 'noise', 'wj', 'omA', 'phA', 'u2', 'mU', 'phi', 'fwd', 'sg', 'lit', 'gWh', 'mRel', 'over', 'bz', 'sub',
  'bandBuf', 'nwBuf', 'wlp', 'rev', 'rhoP', 'uRev', 'uT', 'ampW', 'swBuf', 'loBuf', 'inSt', 'trans', 'uB', 'jet', 'whBuf', 'radX', 'radHf', 'radOut'] as const;
type BufName = (typeof BUFS)[number];

export class TurboStage {
  tw: Twin | null = null;
  flutter: boolean; ssqv: boolean; podFilter: boolean; oChord = false;
  private om = new Float64Array(0); private w = new Float64Array(0); private ph = new Float64Array(0);
  private pLast = TURBO.PAtm; private env = 0;
  private u2r = new Float64Array(0); private wref = new Float64Array(0); private gate = new Float64Array(0);
  private tail = 0; private srg = new Float64Array(0);
  private u2s: (number | null)[] = []; private sub0: (number | null)[] = [];
  private filters = new Map<string, Biquad>();
  private whinePhase = 0; private bdimPhase = 0; private tlGref: number | null = null; private inlWG: ExhaustWaveguide | null = null;
  private k: Record<string, string[]> = {};
  bovEnv = 0;
  private bufFrames = -1;
  private B = {} as Record<BufName, Float64Array>;
  private xs = new Float64Array(0); private fpP = new Float64Array(0); private fpW = new Float64Array(0);
  private rbjB = [0, 0, 0]; private rbjA = [0, 0, 0]; private boxB = [0, 0, 0]; private boxA = [0, 0, 0];

  constructor(private eng: EnginePreset, private ve: Table2D, readonly ts: TurboSystem, private sr: number, private cache: FilterCache, private rng: PortableRNG) {
    this.flutter = ts.Air.BovMode === 'none';
    this.ssqv = ts.Air.BovMode === 'atmo';
    this.podFilter = !!eng.PodIntake;
  }
  get surging() { for (const v of this.srg) if (v > 0) return true; return false; }
  private start() {
    const ts = this.ts, n = ts.Units.length;
    this.tw = new Twin(ts);
    this.om = new Float64Array(n); this.w = new Float64Array(n);
    for (let j = 0; j < n; j++) { this.om[j] = ts.Units[j].Omega; this.w[j] = ts.Units[j].WC; }
    this.pLast = ts.Air.PP;
    this.ph = new Float64Array(n);
    const omR = ts.OmegaMax / 1.15;
    this.u2r = new Float64Array(n); this.wref = new Float64Array(n);
    for (let j = 0; j < n; j++) {
      const u = ts.Units[j];
      let uu2 = 400, wr = (0.46 * ts.WAirRated) / n;
      if (omR > 0) { uu2 = omR * 0.5 * u.Comp.D2; wr = u.Comp.line(uu2, ts.P01, TURBO.TAmb).WZ; }
      this.u2r[j] = smax(uu2, 1); this.wref[j] = smax(wr, 1e-3);
    }
    this.gate = new Float64Array(n); this.srg = new Float64Array(n);
    this.u2s = new Array(n).fill(null); this.sub0 = new Array(n).fill(null);
    for (const p of ['tcn', 'wh', 'wlp', 'hiss', 'sw', 'swlp', 'duct', 'tr', 'st']) this.k[p] = Array.from({ length: n }, (_, j) => p + j);
  }
  private ensureBuffers(frames: number) {
    if (this.bufFrames === frames) return;
    this.bufFrames = frames;
    for (const b of BUFS) this.B[b] = new Float64Array(frames);
  }
  private filt(key: string, b: number[], a: number[], src: Float64Array, dst: Float64Array, frames: number, initState: number | null = null) {
    let f = this.filters.get(key);
    if (f) f.setCoefficients(b, a);
    else { f = Biquad.of(b, a); if (initState !== null) f.setState(initState); this.filters.set(key, f); }
    if (src !== dst) dst.set(src.subarray(0, frames));
    f.process(dst, frames);
  }
  private band(nz: Float64Array, f0In: number, q: number, key: string, dst: Float64Array, frames: number) {
    const f0 = Math.pow(2, Math.round(24 * Math.log2(f0In)) / 24);
    rbjBandpass(f0, q, this.sr, this.rbjB, this.rbjA);
    this.filt(key, this.rbjB, this.rbjA, nz, dst, frames);
    const s = Math.sqrt((0.5 * this.sr) / smin((0.5 * Math.PI * f0) / q, 0.5 * this.sr));
    for (let i = 0; i < frames; i++) dst[i] *= s;
  }
  private static interp(xs: Float64Array, fp: Float64Array, n: number, frames: number, o: Float64Array) {
    let j = 0;
    const last = n - 1;
    for (let i = 0; i < frames; i++) {
      const x = i;
      while (j < last && xs[j + 1] <= x) j++;
      if (j >= last || xs[j] === x) o[i] = fp[j];
      else o[i] = ((fp[j + 1] - fp[j]) / (xs[j + 1] - xs[j])) * (x - xs[j]) + fp[j];
    }
  }
  private get mouthRadius() {
    const e = this.eng, q = ((this.ts.Spec.Vd * e.RedlineRpm) / 120) * (e.VeMax ?? 0.9) * (1 + smax(e.BoostBar ?? 0, 0));
    return Math.sqrt(q / (Math.PI * 35));
  }
  private whine(freq: number, frames: number, harmonics: H) {
    const ph0 = this.whinePhase, inc = (2 * Math.PI * freq) / this.sr, o = this.B.whBuf, nyq = this.sr * 0.47;
    o.fill(0, 0, frames);
    for (const [h, a] of harmonics) { if (!(h * freq < nyq)) continue; for (let i = 0; i < frames; i++) o[i] += a * Math.sin(h * (ph0 + inc * i)); }
    this.whinePhase = (ph0 + inc * frames) % (2 * Math.PI);
    return o;
  }
  private intakeRadiate(src: Float64Array, rpm: number, mapPa: number, frames: number) {
    const sr = this.sr, aM = smax(this.mouthRadius, 0.01), AM = Math.PI * aM * aM, vd = smax(this.ts.Spec.Vd, 1e-4);
    const mapF = mapPa / TURBO.PAtm, qAir = ((vd * smax(rpm, 1)) / 120) * this.ve.eval(rpm, mapF) * mapF, u = smax(qAir / AM, 0.5);
    const x = this.B.radX;
    if (this.podFilter) {
      if (!this.inlWG) this.inlWG = new ExhaustWaveguide(Math.trunc(0.02 * sr) + 8);
      const lPipe = this.eng.PodPipeM > 0 ? this.eng.PodPipeM : POD_DUCT_M, L = lPipe + 0.61 * aM;
      const lp = Math.exp((-2 * Math.PI * 0.765 * 343) / (2 * Math.PI * aM) / sr);
      const d = Math.max(Math.round(((2 * L) / 343) * sr - lp / (1 - lp)), 4);
      this.inlWG.process(src, d, 0.88, -1, lp, x);
    } else {
      const lEff = AIRBOX_DUCT_M + (0.61 + 0.85) * aM, wH = 343 * Math.sqrt(AM / (AIRBOX_VOL_X * vd * lEff));
      const qH = smin(smax((wH * lEff) / u, 0.5), 20), w0 = smin(wH / sr, 0.45 * Math.PI), cw = Math.cos(w0), al = Math.sin(w0) / (2 * qH), a0 = 1 + al;
      const bb = this.boxB, ba = this.boxA;
      bb[0] = (0.5 * (1 - cw)) / a0; bb[1] = (1 - cw) / a0; bb[2] = (0.5 * (1 - cw)) / a0;
      ba[0] = 1; ba[1] = (-2 * cw) / a0; ba[2] = (1 - al) / a0;
      this.filt('surge_box', bb, ba, src, x, frames);
      const fX = 343 / (2 * Math.pow(AIRBOX_VOL_X * vd, 1 / 3)), hp2 = this.cache.butter(2, fX, 'high');
      this.filt('surge_boxhf', hp2.b, hp2.a, src, this.B.radHf, frames);
      const k = Math.pow(10, -AIRBOX_HF_TL_DB / 20), hf = this.B.radHf;
      for (let i = 0; i < frames; i++) x[i] = x[i] + k * hf[i];
    }
    const hp1 = this.cache.butter(1, smin(343 / (2 * Math.PI * aM), sr * 0.45), 'high');
    this.filt('surge_rad', hp1.b, hp1.a, x, this.B.radOut, frames);
    return this.B.radOut;
  }
  private fade(f: number, nyq: number) { return smin(smax((nyq - f) / (0.05 * this.sr), 0), 1); }

  process(frames: number, I: TurboBlockInput): Float64Array {
    if (frames <= 0) return new Float64Array(0);
    this.ensureBuffers(frames);
    const B = this.B, o = B.outBuf, ts = this.ts, sr = this.sr, cache = this.cache, k = this.k;
    o.fill(0);
    const tv = I.TurboVol, rpm = I.Rpm;
    ts.Air.BovMode = this.flutter ? 'none' : this.ssqv ? 'atmo' : 'recirc';
    if (!this.tw) this.start();
    const tw = this.tw!;
    const nSub = Math.max(Math.trunc(frames / 8), 1);
    tw.run(frames / sr, nSub);
    const rec = tw.Record, nr = rec.count;
    if (this.xs.length < nr + 1) { this.xs = new Float64Array(nr + 1); this.fpP = new Float64Array(nr + 1); this.fpW = new Float64Array(nr + 1); }
    const xs = this.xs, fpP = this.fpP, fpW = this.fpW;
    xs[0] = -1;
    const step = frames / nSub;
    for (let q = 0; q < nr; q++) xs[q + 1] = (q + 1) * step - 1;
    fpP[0] = this.pLast;
    fpP.set(rec.PP.subarray(0, nr), 1);
    TurboStage.interp(xs, fpP, nr + 1, frames, B.pArr);
    const wbArr = rec.WBov;
    this.pLast = rec.PP[nr - 1];
    const a01 = Math.sqrt(1.4 * 287 * 298.15), nyq = 0.45 * sr;
    let haveNoise = false, envT = 0;
    const busy = tw.Busy > 0, surge = B.surge, fr = frames;
    surge.fill(0);
    const { wj, omA, phA, u2, mU, phi, fwd, sg, lit, gWh, mRel, over, bz, sub, noise } = B;
    for (let j = 0; j < ts.Units.length; j++) {
      const un = ts.Units[j], tab = un.Table;
      if (!tab) continue;
      const ln = tab.Ln;
      fpW[0] = this.w[j];
      fpW.set(rec.WC[j].subarray(0, nr), 1);
      TurboStage.interp(xs, fpW, nr + 1, frames, wj);
      this.w[j] = wj[frames - 1];
      const om0 = this.om[j], om1 = un.Omega;
      this.om[j] = om1;
      for (let i = 0; i < frames; i++) omA[i] = om0 + ((om1 - om0) * (i + 1)) / fr;
      let cum = 0;
      for (let i = 0; i < frames; i++) { cum += omA[i]; phA[i] = this.ph[j] + cum / sr; }
      this.ph[j] = phA[frames - 1] % (2 * Math.PI);
      const c = un.Comp, rho = ln.Rho;
      for (let i = 0; i < frames; i++) { u2[i] = omA[i] * (0.5 * c.D2); mU[i] = u2[i] / a01; phi[i] = wj[i] / smax(rho * u2[i] * c.D2 * c.D2, 1e-6); }
      const phiZ = TURBO.PhiZSL;
      for (let i = 0; i < frames; i++) { const x = smin(smax(phi[i] / phiZ, 0), 1); fwd[i] = x * x; }
      const fS = om1 / (2 * Math.PI), z = c.ZMain, s0 = this.srg[j];
      let wMin = wj[0];
      for (let i = 1; i < frames; i++) if (wj[i] < wMin) wMin = wj[i];
      const s1 = wMin < 0 ? 1 : smax(s0 - fr / (0.25 * sr), 0);
      this.srg[j] = s1;
      for (let i = 0; i < frames; i++) sg[i] = s0 + ((s1 - s0) * (i + 1)) / fr;
      if (s0 <= 0) this.u2s[j] = u2[0];
      const u2ref = smax(this.u2s[j] ?? u2[0], 1);
      for (let i = 0; i < frames; i++) {
        const r = u2[i] / u2ref;
        lit[i] = 1 + (FLUTTER_LIT - 1) * sg[i] * smin(r * r, 1);
        const g = smin(smax(1 + phi[i] / (0.5 * phiZ), 0), 1);
        gWh[i] = g * g;
      }
      const gBp = this.podFilter ? TONE_POD / TONE : 1, bv = I.BladeVol;
      const f1 = this.fade(z * fS, nyq), f2 = this.fade(2 * z * fS, nyq), f3 = this.fade(fS, nyq), f4 = this.fade(2 * fS, nyq), gb = gBp * bv;
      for (let i = 0; i < frames; i++) {
        const a = tv * TONE * Math.pow(mU[i], 2.5) * gWh[i], p = phA[i];
        let tone = gb * (f1 * Math.sin(z * p) + 0.35 * f2 * Math.sin(2 * z * p)) + 0.5 * f3 * Math.sin(p) + 0.2 * f4 * Math.sin(2 * p);
        if (this.oChord) for (const [hm, ha] of TURBO_V7) tone += 0.6 * ha * this.fade(hm * 4 * fS, nyq) * Math.sin(hm * 4 * p);
        o[i] += a * lit[i] * tone;
      }
      let overMax = 0;
      for (let i = 0; i < frames; i++) {
        const cAx = wj[i] / (rho * c.AAnn), t = omA[i] * 0.5 * c.D1s;
        mRel[i] = Math.sqrt(cAx * cAx + t * t) / a01;
        over[i] = smin(smax(mRel[i] - 1, 0), 0.5);
        overMax = smax(overMax, over[i]);
      }
      if (overMax > 1e-3) {
        const amps = BUZZ_AMPS[j % BUZZ_AMPS.length], phs = BUZZ_PHASES[j % BUZZ_PHASES.length];
        bz.fill(0);
        for (let q = 0; q < 12; q++) { if (!((q + 1) * fS < nyq)) continue; for (let i = 0; i < frames; i++) bz[i] += amps[q] * Math.sin((q + 1) * phA[i] + phs[q]); }
        for (let i = 0; i < frames; i++) o[i] += tv * BUZZ * over[i] * fwd[i] * bz[i];
      }
      if (!haveNoise) { this.rng.standardNormal(noise, frames); haveNoise = true; }
      const nz = noise;
      for (let i = 0; i < frames; i++) sub[i] = smin(smax((1.05 - mRel[i]) / 0.15, 0), 1);
      if (s1 <= 0 && s0 <= 0) this.sub0[j] = sub[frames - 1];
      const subHold = this.sub0[j] ?? sub[0];
      for (let i = 0; i < frames; i++) sub[i] = (1 - sg[i]) * sub[i] + sg[i] * subHold;
      const fT = smin(0.5 * z * fS, nyq);
      if (fT > 200) {
        const nb = B.bandBuf;
        this.band(nz, fT, TCN_Q, k.tcn[j], nb, frames);
        const anchor = this.podFilter ? TONE_POD : TONE;
        for (let i = 0; i < frames; i++) {
          const aBp = anchor * Math.pow(mU[i], 2.5) * Math.SQRT1_2;
          o[i] += tv * TCN * I.BladeVol * aBp * gWh[i] * sub[i] * lit[i] * nb[i];
        }
      }
      const fLo = (1.8412 * a01) / (Math.PI * 1.2 * c.D1s), fHi = smin(0.8 * z * fS, nyq);
      if (fHi > 1.2 * fLo) {
        const fc = Math.sqrt(fLo * fHi), q = fc / (fHi - fLo), fq = Math.pow(2, Math.round(12 * Math.log2(fc)) / 12);
        rbjBandpass(fq, smax(q, 0.5), sr, this.rbjB, this.rbjA);
        const nw = B.nwBuf;
        this.filt(k.wh[j], this.rbjB, this.rbjA, nz, nw, frames);
        for (let i = 0; i < frames; i++) {
          const d = (phi[i] - 0.06) / 0.025, g = Math.exp(-(d * d)) * (phi[i] > 0 ? 1 : 0);
          o[i] += tv * WHOOSH * Math.pow(mU[i], 3) * g * nw[i];
        }
      }
      const wR = this.wref[j], bwL = cache.butter(1, WHP), wlp = B.wlp;
      this.filt(k.wlp[j], bwL.b, bwL.a, wj, wlp, frames, (bwL.b[1] - bwL.a[1]) * wj[0]);
      const g0 = this.gate[j], g1 = smin(tw.Busy / 8, 1);
      this.gate[j] = g1;
      if (busy || g0 > 0) {
        for (let i = 0; i < frames; i++) { const gt = g0 + ((g1 - g0) * (i + 1)) / fr; surge[i] += (tv * SURGE_K * MONO * gt * (wj[i] - wlp[i])) / wR; }
        const rev = B.rev;
        let revMax = 0;
        for (let i = 0; i < frames; i++) { rev[i] = smax(-wj[i], 0); revMax = smax(revMax, rev[i]); }
        if (revMax > 1e-5) {
          const aRev = TURBO.CRev * c.AEye, tp = smax(ts.TP, 250), rhoP = B.rhoP, uRev = B.uRev, pArr = B.pArr;
          for (let i = 0; i < frames; i++) { rhoP[i] = pArr[i] / (TURBO.RAir * tp); uRev[i] = rev[i] / (rhoP[i] * aRev); }
          const dH = Math.sqrt((4 * aRev) / Math.PI), wA = 343 / smax(this.mouthRadius, 0.01), paUnit = (wR * wA) / (4 * Math.PI);
          const kk = (CF * ST * aRev) / (4 * 343 * dH) / paUnit;
          let num = 0, den = 0;
          for (let i = 0; i < frames; i++) { num += uRev[i] * rev[i]; den += rev[i]; }
          const uM = num / smax(den, 1e-12), fPk = smin(smax((ST * uM) / dH, 200), nyq), nh = B.bandBuf;
          this.band(nz, fPk, HISS_Q, k.hiss[j], nh, frames);
          for (let i = 0; i < frames; i++) surge[i] += tv * SURGE_K * kk * rhoP[i] * Math.pow(uRev[i], 3) * nh[i];
          const uT = B.uT, ampW = B.ampW;
          let uTsum = 0;
          for (let i = 0; i < frames; i++) { uT[i] = omA[i] * (0.5 * c.D1s); uTsum += uT[i]; }
          const span = 0.5 * (c.D1s - c.D1h), kw = (SW_CF * SW_ST * span * Math.sqrt(c.ZMain * SW_LC)) / (4 * 343) / paUnit, wz = smax(ln.WZ, 1e-4);
          for (let i = 0; i < frames; i++) ampW[i] = kw * rhoP[i] * Math.pow(uT[i], 3) * smin(rev[i] / wz, 1);
          const fSw = smin(smax((SW_ST * (uTsum / fr)) / (SW_CHORD * c.D1s), 200), nyq), nw = B.swBuf;
          this.band(nz, fSw, SW_Q, k.sw[j], nw, frames);
          const f10 = (1.8412 * a01) / (Math.PI * 1.2 * c.D1s), kPw = 1 - 1 / Math.sqrt(c.ZMain);
          const lp1 = cache.butter(1, smin(f10, nyq));
          this.filt(k.swlp[j], lp1.b, lp1.a, nw, B.loBuf, frames);
          for (let i = 0; i < frames; i++) nw[i] = nw[i] - kPw * B.loBuf[i];
          for (let i = 0; i < frames; i++) surge[i] += tv * SURGE_K * ampW[i] * nw[i];
          const dDuct = 1.2 * c.D1s;
          let gDuct = 1;
          if (this.podFilter) { const lPipe = this.eng.PodPipeM > 0 ? this.eng.PodPipeM : POD_DUCT_M; gDuct = smin(smax((lPipe - dDuct) / dDuct, 0), 1); }
          if (f10 < nyq && gDuct > 0) {
            const r = f10 / fSw - fSw / f10, h2 = 1 / (1 + SW_Q * SW_Q * r * r);
            const re = 1 - 0.5 * kPw, im = 0.5 * kPw, s2 = Math.pow(hypot(re, im), 2);
            const gR = Math.sqrt(Math.pow(10, DUCT_DB / 10) * h2 * s2 * (f10 / DUCT_Q) / (fSw / SW_Q)), nrb = B.bandBuf;
            this.band(nz, f10, DUCT_Q, k.duct[j], nrb, frames);
            for (let i = 0; i < frames; i++) surge[i] += tv * SURGE_K * gDuct * gR * ampW[i] * nrb[i];
          }
        }
        const inSt = B.inSt, trans = B.trans;
        for (let i = 0; i < frames; i++) inSt[i] = phi[i] > 0 && phi[i] < phiZ ? 1 : 0;
        const lp20 = cache.butter(1, 20);
        this.filt(k.tr[j], lp20.b, lp20.a, inSt, trans, frames);
        let tMax = 0;
        for (let i = 0; i < frames; i++) { trans[i] = smin(smax(trans[i], 0), 1); tMax = smax(tMax, trans[i]); }
        const fRs = RS_F * fS;
        if (tMax > 1e-3 && 100 < fRs && fRs < nyq) {
          const ns = B.bandBuf;
          this.band(nz, fRs, RS_Q, k.st[j], ns, frames);
          for (let i = 0; i < frames; i++) surge[i] += tv * SURGE_K * RS * Math.pow(u2[i] / this.u2r[j], 3) * trans[i] * ns[i];
        }
        if (busy) {
          let s = 0;
          for (let i = 0; i < frames; i++) s += smin(smax((phiZ - phi[i]) / phiZ, 0), 1.5);
          envT = smax(envT, s / fr);
        }
      }
    }
    let surgeMax = 0;
    for (let i = 0; i < frames; i++) surgeMax = smax(surgeMax, Math.abs(surge[i]));
    if (busy || surgeMax > 0) { this.tail = 8; const y = this.intakeRadiate(surge, rpm, I.MapPa, frames); for (let i = 0; i < frames; i++) o[i] += y[i]; }
    else if (this.tail > 0) { this.tail--; const y = this.intakeRadiate(surge, rpm, I.MapPa, frames); for (let i = 0; i < frames; i++) o[i] += y[i]; }
    let wbm = 0;
    if (nr > 0) { for (let q = 0; q < nr; q++) wbm += wbArr[q]; wbm /= nr; }
    if (wbm > 1e-4) {
      const uB = B.uB, pArr = B.pArr, jet = B.jet;
      let uSum = 0;
      for (let i = 0; i < frames; i++) { const pr = smax(pArr[i] / ts.P01, 1); uB[i] = smin(Math.sqrt(smax(5 * (1 - Math.pow(pr, -2 / 7)), 0)), 1); uSum += uB[i]; }
      const uMean = uSum / fr, wRef = smax(ts.WAirRated, 0.02) * 0.5, openf = Math.pow(smin(wbm / wRef, 1), 0.5);
      const dV = Math.sqrt(ts.Air.BovCda / 0.6 / (Math.PI / 4)), fPk = smin(smax((0.2 * uMean * 343) / dV, 120), nyq);
      if (!haveNoise) { this.rng.standardNormal(noise, frames); haveNoise = true; }
      const fq = Math.pow(2, Math.round(12 * Math.log2(fPk)) / 12);
      rbjBandpass(fq, 1.1, sr, this.rbjB, this.rbjA);
      this.filt('bov', this.rbjB, this.rbjA, noise, jet, frames);
      if (ts.Air.BovMode === 'atmo') for (let i = 0; i < frames; i++) o[i] += 1.25 * (tv * BOV * Math.pow(uB[i], 4) * openf) * jet[i];
      else {
        const lp15 = cache.butter(1, 1500);
        this.filt('bovr', lp15.b, lp15.a, jet, jet, frames);
        for (let i = 0; i < frames; i++) o[i] += 0.8 * (tv * BOV * Math.pow(uB[i], 4) * openf) * jet[i];
      }
      envT = smax(envT, openf * uMean);
      if (this.oChord) {
        const inc = (2 * Math.PI) / sr, bp0 = this.bdimPhase;
        for (let i = 0; i < frames; i++) { let ch = 0; for (const fz of BDIM_HZ) ch += Math.sin(bp0 * (fz / BDIM_HZ[0]) + inc * fz * i); o[i] += tv * 0.7 * openf * ch; }
        this.bdimPhase = bp0 + inc * BDIM_HZ[0] * fr;
      }
    }
    if (this.eng.InductionSubtype === 'twincharge') {
      const ratio = this.eng.BlowerRatio > 0 ? this.eng.BlowerRatio : 9, fb = (rpm / 60) * ratio;
      const low = smax(0, 1 - smin(rpm / smax(this.eng.RedlineRpm, 1), 1) / 0.7);
      if (20 < fb && fb < sr * 0.45 && low > 0.01) { const wh = this.whine(fb, frames, H_ROOTS), kq = I.SuperVol * (0.3 + 0.5 * low) * 0.5; for (let i = 0; i < frames; i++) o[i] += kq * wh[i]; }
    }
    this.env += (smin(envT * 1.6, 1) - this.env) * smin(fr / (sr * 0.05), 1);
    this.bovEnv = this.env;
    const gg = I.AgcEnabled ? I.Gain : 1;
    let gRef = this.tlGref ?? gg;
    if (I.CombLoad > 0.5 || gRef > gg) gRef = gg;
    else if (!this.surging) gRef += (gg - gRef) * smin(fr / (sr * 3), 1);
    this.tlGref = gRef;
    if (gg > 1e-9 && gRef < gg) { const kq = gRef / gg; for (let i = 0; i < frames; i++) o[i] *= kq; }
    return o;
  }
}
export type { BA };
