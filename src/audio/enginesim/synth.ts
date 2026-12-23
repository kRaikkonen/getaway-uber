// The synthesizer chain (EngineSim/Core/Voice/Synthesizer.cs) and the game-facing voice (EngineVoice.cs): physics ->
// pulses -> bang/fizz -> source -> block -> pipes -> header -> pops -> muffler -> induction -> exit -> listener -> master.

import { Biquad, BA, BangFizz, FilterCache, PortableRNG, smax, smin } from './foundation';
import { EnginePreset, Obj, VoicingSetup } from './data';
import { EngineBreathing, EnginePhysics, EngineTables, TurboSystem, TURBO } from './engine';
import { PulseTrain } from './pulseTrain';
import { BlockStage, HeaderStage, OverrunPops, PipeStage } from './excitation';
import { MasterStage, masterDefault, SourceStage } from './sourceMaster';
import { MufflerStage, PipeState, Resonance, ResonanceModel } from './exhaust';
import { ExitStage, ExitState, ListenerStage, ListenerState } from './exitListener';
import { driveDefault, DriveState, InductionStage, InductionState, TurboStage } from './turboAudio';

const P_ATM = 101325;
export const DEFAULT_PARAMS: Record<string, number> = {
  res1: 0.42, res2: 0.75, pops: 0.6, pop_muff: 0.4, pops_reverb: 0.22, master: 0.8, intake: 0.5, turbulence: 0.5, src_reverb: 0.4,
  dry: 1, crack: 0.5, body: 0, drive: 0, fire_weight: 0.5, fire_grit: 0.5, firing_pitch: 90, whine: 1, muffler: 1, valve_open: 1,
  wall_thickness: 0.5, tail_rad: 0.35, rad_near: 0.2, shear: 0.1, gear_grain: 1, mech: 0.3, eq_low: 0, eq_mid: 0, eq_high: 0, presence: 0,
  reverb: 0.2, spatial_y: 0.5, road_noise: 0.22, super_vol: 0.6, turbo_vol: 0.4, blade_vol: 1, gearbox_vol: 0.375, gear_mesh: 0.1,
  hybrid_vol: 0.5, spool_reverb: 0.3, gearbox_reverb: 0.12,
};

export class Synthesizer {
  readonly physics: EnginePhysics;
  private cache: FilterCache; private rng: PortableRNG;
  private resonance: ResonanceModel; private pulses: PulseTrain; private bangFizz: BangFizz; private source: SourceStage;
  private blockStage: BlockStage; private pipes: PipeStage; private header: HeaderStage; private muffler: MufflerStage;
  readonly induction: InductionStage; private exit: ExitStage; readonly listener: ListenerStage; readonly master: MasterStage;
  readonly pops: OverrunPops; readonly params: Record<string, number>;
  private tone = [Biquad.identity(), Biquad.identity(), Biquad.identity(), Biquad.identity()];
  private toneBA: (BA | null)[] = [null, null, null, null];
  readonly vx: Record<string, boolean> = { series_wg: true, sys_helm: true, rumble: true, asym: true, engine_series: true, rad_hp: true, noise: true, bipolar: true, vacuum: false };
  private _pov = 'chase';
  timeScale = 1; sustainOnLift = 0; private liftHold = false;
  readonly cylScale: Float64Array;
  private audioCrank = 0; private cold = 1; private lastLevelForBlowout = 0;
  turbo: TurboSystem | null = null; private breathing: EngineBreathing | null = null;
  externalBoost: number | null = null; private lastCombLoad = 1;
  realLoudness = false; rpmGlide = 0; private rpmTarget: number | null = null;
  drive: DriveState = driveDefault(); speed = 0;
  private bufFrames = -1;
  private chans: Float64Array[] = []; private bang: Float64Array[] = []; private fizz: Float64Array[] = [];
  private combIn = new Float64Array(0); private sealedBuf = new Float64Array(0); private bayBuf = new Float64Array(0);
  private bayiBuf = new Float64Array(0); private sigBuf = new Float64Array(0); private toneScratch = new Float64Array(0);
  private outBuf = new Float32Array(0);
  private res = new Resonance(); private ps = new PipeState(); private es = new ExitState(); private ls = new ListenerState();
  private ist: InductionState = { Rpm: 0, Throttle: 0, Boost: 0, DegPerSample: 0, HybridOn: true, Drive: this.drive };
  private ms = masterDefault();

  constructor(readonly engine: EnginePreset, tables: EngineTables, private setup: VoicingSetup, readonly sampleRate = 32000, readonly block = 256, seed = 1) {
    this.cache = new FilterCache(sampleRate);
    this.rng = new PortableRNG(seed);
    this.physics = new EnginePhysics(engine, tables);
    this.resonance = new ResonanceModel(engine, sampleRate, block);
    this.pulses = new PulseTrain(setup, sampleRate);
    this.bangFizz = new BangFizz(setup.Nchan, engine.NumCylinders, sampleRate, this.cache);
    this.source = new SourceStage(sampleRate, setup.Nchan, this.cache, block);
    this.blockStage = new BlockStage(setup, sampleRate, this.cache);
    this.pipes = new PipeStage(setup.Nchan);
    this.header = new HeaderStage(sampleRate, this.cache);
    this.muffler = new MufflerStage(engine, sampleRate, this.cache, this.rng, block);
    this.induction = new InductionStage(engine, sampleRate, this.cache, this.rng, block);
    this.exit = new ExitStage(engine, sampleRate, this.cache, this.rng, setup.Nchan, block);
    this.listener = new ListenerStage(engine, sampleRate, this.cache, this.rng, block);
    this.master = new MasterStage(engine, sampleRate, this.cache, this.rng);
    this.pops = new OverrunPops(sampleRate, this.cache, this.rng, block);
    this.cylScale = new Float64Array(engine.NumCylinders).fill(1);
    this.params = { ...(setup.Params ?? {}) };
    for (const [k, v] of Object.entries(DEFAULT_PARAMS)) if (!(k in this.params)) this.params[k] = v;
    if (engine.Induction === 'turbo' && engine.BoostBar > 0 && tables.turbo) {
      const spec = tables.turbo, b = new EngineBreathing(engine, tables, spec), ts = new TurboSystem(spec, b);
      this.breathing = b; this.turbo = ts;
      this.physics.fedByTurbo = true;
      this.muffler.turbo = ts;
      this.induction.turbo = new TurboStage(engine, tables.veTable, ts, sampleRate, this.cache, this.rng);
    }
  }
  get pov() { return this._pov; }
  set pov(v: string) { this._pov = v; this.listener.pov = v; }
  get liftLevelHold() { return this.liftHold; }
  set liftLevelHold(v: boolean) { this.liftHold = v; this.resonance.valveIgnoresThrottle = v; this.master.liftLevelHold = v; }
  get volume() { return this.master.volume; }
  set volume(v: number) { this.master.volume = v; }
  get lastLevel() { return this.master.lastLevel; }

  private stepTurbo(dt: number) {
    const ts = this.turbo, b = this.breathing, ph = this.physics;
    if (!ts || !b) return;
    b.coolantC = ph.coolantC;
    const thr = ph.effectiveThrottle, rpm = ph.rpm;
    if (this.externalBoost !== null) ts.follow(this.externalBoost, rpm, thr, dt);
    else {
      let mguh = 0;
      if (ts.ETurbo) {
        const pMax = 1000 * (ts.Spec.MguhKw > 0 ? ts.Spec.MguhKw : 0.4 * smax(this.engine.HybridKw, 50));
        const tgt = TURBO.PAtm + this.engine.BoostBar * 1e5 * thr, err = (tgt - ts.Air.PP) / 0.3e5;
        mguh = pMax * smin(smax(err, -0.5), 1);
      }
      ts.step(dt, rpm, thr, ph.fuelCut, mguh);
    }
    ph.boost = smax(ts.Boost, -0.9);
    b.updateHeatSoak(dt, ph.boost, this.engine.BoostBar);
  }
  static loudnessDB(rpm: number, redline: number, mapFraction: number) {
    const r = smax(rpm, 100) / smax(0.75 * redline, 500), m = smin(smax(mapFraction, 0.1), 2.5);
    return smin(smax(30 * Math.log10(r) + 20 * Math.log10(m), -24), 3);
  }
  set(rpm: number, throttle: number, boost: number | null = null) {
    if (this.rpmGlide > 0) this.rpmTarget = rpm; else { this.rpmTarget = null; this.physics.rpm = rpm; }
    this.physics.throttle = throttle;
    if (boost !== null && !this.turbo) this.physics.boost = boost;
  }
  private applyToneControls(o: Float32Array, n: number) {
    let trim = 0, any = false;
    const spec: [string, number, number][] = [['ueq_low', 120, 0.7], ['ueq_mid', 850, 0.8], ['ueq_high', 4500, 0.7], ['ueq_presence', 3000, 0.6]];
    for (let idx = 0; idx < 4; idx++) {
      const [key, f0, q] = spec[idx], g = this.params[key] ?? 0;
      if (!(Math.abs(g) > 0.05)) continue;
      any = true; trim += smax(g, 0);
      const ba = this.cache.peaking(f0, q, g);
      if (ba !== this.toneBA[idx]) { this.tone[idx].setCoefficients(ba.b, ba.a); this.toneBA[idx] = ba; }
      const d = this.toneScratch;
      for (let i = 0; i < n; i++) d[i] = o[i];
      this.tone[idx].process(d, n);
      for (let i = 0; i < n; i++) o[i] = d[i];
    }
    if (!(any && trim > 0.01)) return;
    const gT = Math.pow(10, -(trim / 3) / 20), knee = 0.85;
    for (let i = 0; i < n; i++) {
      const v = o[i] * gT, a = Math.abs(v);
      if (a <= knee) { o[i] = v; continue; }
      const over = Math.tanh((a - knee) / (1 - knee)) * (1 - knee);
      o[i] = v < 0 ? -(knee + over) : knee + over;
    }
  }
  private ensureBuffers(frames: number) {
    if (this.bufFrames === frames) return;
    this.bufFrames = frames;
    const nch = this.setup.Nchan, mk = () => Array.from({ length: nch }, () => new Float64Array(frames));
    this.chans = mk(); this.bang = mk(); this.fizz = mk();
    this.combIn = new Float64Array(frames); this.sealedBuf = new Float64Array(frames); this.bayBuf = new Float64Array(frames);
    this.bayiBuf = new Float64Array(frames); this.sigBuf = new Float64Array(frames); this.toneScratch = new Float64Array(frames);
    this.outBuf = new Float32Array(frames);
  }
  renderShared(frames: number): Float32Array {
    this.ensureBuffers(frames);
    const sr = this.sampleRate, ph = this.physics, eng = this.engine, P = this.params, rng = this.rng;
    if (this.rpmTarget !== null && this.rpmGlide > 0) ph.rpm += (this.rpmTarget - ph.rpm) * smin(frames / sr / this.rpmGlide, 1);
    this.stepTurbo((frames / sr) * this.timeScale);
    const rpm = ph.rpm, dps = ((ph.omega * (180 / Math.PI)) / sr) * this.timeScale;
    this.cold = smin(smax((70 - ph.coolantC) / 50, 0), 1);
    const cRaw = ph.exhaustSoundSpeed(), cRunner = smax(cRaw, 300);
    this.resonance.update(rpm, ph.throttle, cRaw, this.res);
    const r = this.res;
    const pOpen = ph.blowdownPressure() - 1.05 * P_ATM;
    const strength = ((pOpen < 0 ? -1 : 1) * Math.sqrt(Math.abs(pOpen))) / Math.sqrt(6 * P_ATM);
    const load = smin(smax(Math.abs(strength) * 1.25, 0.08), 1);
    const pCyl = pOpen + 1.05 * P_ATM, pr = (1.05 * P_ATM) / smax(pCyl, 1.05 * P_ATM);
    const choke = smin(smax((0.54 - pr) / 0.54, 0), 1);
    const combLoadTrue = dps > 1e-12 ? smin(smax(strength * 1.25, 0), 1) : 0;
    const kS = smin(smax(this.sustainOnLift, 0), 1), combLoad = combLoadTrue + (1 - combLoadTrue) * kS;
    {
      const lo = this.vx.vacuum ? 0.06 : 0.3, refP = smax(pCyl, 2 * P_ATM), lb = ph.lastBlowdown;
      for (let j = 0; j < this.cylScale.length; j++) {
        const k = Math.min(j, lb.length - 1);
        this.cylScale[j] = Math.pow(smin(smax(lb[k] / refP, lo), 1.5), 0.8);
      }
    }
    this.pulses.renderInto(this.chans, frames, rpm, dps, load, cRunner, r.Valve, this.cylScale, rng);
    this.bangFizz.processInto(this.chans, strength, rpm, dps, rng, this.bang, this.fizz);
    const src = this.source;
    src.processShared(this.bang, this.fizz, rpm, eng.NumCylinders, eng.ExhaustOpenness, choke, r.D2, P);
    const voiced = src.voicedOut, nch = this.setup.Nchan, inv = 1 / nch, turb = P.turbulence ?? 0.5, combIn = this.combIn;
    combIn.set(voiced);
    for (let ci = 0; ci < nch; ci++) { const fz = this.fizz[ci]; for (let i = 0; i < frames; i++) combIn[i] += turb * (fz[i] * inv); }
    this.blockStage.processInto(combIn, this.sealedBuf, this.bayBuf);
    const combustion = this.sealedBuf, bay = this.bayBuf, bayi = this.bayiBuf;
    bayi.fill(0);
    const res1 = P.res1 ?? 0.42, res2 = P.res2 ?? 0.75, sig0 = this.sigBuf;
    this.pipes.processInto(src.srcsOut, combustion, r.D1, r.D2, r.D3, r.G1, r.G2, r.G3, -1, r.LpA, r.LpAEnd, res1, res2, sig0);
    const er = src.erOut;
    for (let i = 0; i < frames; i++) sig0[i] += er[i];
    const direct = PipeStage.directShare(eng.ExhaustOpenness);
    for (let i = 0; i < frames; i++) sig0[i] += direct * combustion[i];
    let sig = this.header.processShared(sig0, ph.throttle, rpm, eng.IdleRpm, r.Flow, choke, this.cold, dps, rng)[1];
    const bangs = this.pops.renderShared(frames, rpm, ph.throttle, eng.IdleRpm, eng.RedlineRpm, !!eng.AntiLag, ph.ignitionOn, P);
    if (bangs.length !== 0) for (let i = 0; i < frames; i++) sig[i] += bangs[i];
    const ps = this.ps;
    ps.Rpm = rpm; ps.Throttle = ph.throttle; ps.Boost = ph.boost; ps.Choke = choke; ps.Cold = this.cold; ps.SoundSpeed = cRunner; ps.LastLevel = this.lastLevelForBlowout;
    sig = this.muffler.processShared(sig, r, ps, P, this.vx);
    const ist = this.ist;
    ist.Rpm = rpm; ist.Throttle = ph.throttle; ist.Boost = ph.boost; ist.DegPerSample = dps; ist.Drive = this.drive;
    if (this.induction.turbo) {
      const ti = this.induction.turboInput;
      ti.Gain = this.master.gain; ti.CombLoad = this.lastCombLoad; ti.MapPa = ph.manifoldPressure();
    }
    const [indBay, mouth, duck] = this.induction.process(frames, ist, P);
    for (let i = 0; i < frames; i++) bayi[i] += indBay[i];
    if (duck > 1e-6 && !this.liftHold) { const kd = 1 - duck; for (let i = 0; i < frames; i++) sig[i] *= kd; }
    const es = this.es;
    es.Rpm = rpm; es.Throttle = ph.throttle; es.SoundSpeed = cRunner; es.DegPerSample = dps; es.CombLoad = combLoad; es.Pov = this._pov;
    this.audioCrank = this.pulses.audioCrank;
    es.Crank = this.audioCrank;
    const [exOut, exBay] = this.exit.processShared(sig, r, es, P, this.vx);
    sig = exOut;
    for (let i = 0; i < frames; i++) bay[i] += exBay[i];
    const ls = this.ls;
    ls.Rpm = rpm; ls.Speed = this.speed; ls.DegPerSample = dps; ls.Crank = this.audioCrank; ls.CombLoad = combLoad; ls.InjAmt = r.InjAmt;
    sig = this.listener.processShared(sig, bay, bayi, mouth, ls, P);
    const ms = this.ms;
    ms.Rpm = rpm; ms.Speed = this.speed; ms.DegPerSample = dps; ms.CombLoad = combLoad; ms.CamLump = r.CamLump + r.BalanceRough;
    ms.WobW = r.WobW; ms.Pov = this._pov;
    ms.LoudnessDB = this.realLoudness ? Synthesizer.loudnessDB(rpm, eng.RedlineRpm, ph.manifoldPressure() / P_ATM) : 0;
    ms.Throttle = ph.throttle; ms.Live = ph.ignitionOn && dps > 1e-12;
    this.master.processInto(sig, ms, P, this.outBuf);
    this.applyToneControls(this.outBuf, frames);
    this.lastLevelForBlowout = this.master.lastLevel;
    this.lastCombLoad = combLoad;
    return this.outBuf;
  }
}

// ---------------------------------------------------------------- the torque table (only what the voice reads)
export class TorqueTable {
  readonly Rpm: number[]; readonly Throttle: number[]; readonly Gas: number[][]; readonly GearRatios: number[];
  readonly FinalDrive: number; readonly WheelRadius: number;
  constructor(o: Obj) {
    this.Rpm = o.rpm; this.Throttle = o.throttle; this.Gas = o.gas; this.GearRatios = o.gear_ratios ?? [];
    this.FinalDrive = o.final_drive; this.WheelRadius = o.wheel_radius;
  }
  private static span(axis: number[], v: number): [number, number, number] {
    if (v <= axis[0]) return [0, 0, 0];
    if (v >= axis[axis.length - 1]) return [axis.length - 1, axis.length - 1, 0];
    let i = 0;
    while (i + 1 < axis.length && axis[i + 1] < v) i++;
    return [i, i + 1, (v - axis[i]) / (axis[i + 1] - axis[i])];
  }
  gasTorque(rpm: number, thr: number) {
    const [r0, r1, fr] = TorqueTable.span(this.Rpm, rpm), [t0, t1, ft] = TorqueTable.span(this.Throttle, thr), g = this.Gas;
    const a = g[t0][r0] + (g[t0][r1] - g[t0][r0]) * fr, b = g[t1][r0] + (g[t1][r1] - g[t1][r0]) * fr;
    return a + (b - a) * ft;
  }
}

export interface VoiceInput { Rpm: number; Throttle: number; SpeedMs: number; Gear: number; Ignition: boolean; Shifting: boolean }

/** The game-facing voice: an ignition fade, the shift-pop throttle cut, the drive state; renders whole blocks. */
export class EngineVoice {
  static readonly FADE_SECONDS = 0.3;
  static readonly LIVE_GLIDE = 0.03;
  readonly synth: Synthesizer;
  pending: VoiceInput;
  volume = 1; shiftPop = true; liftLevelHold = true;
  private blockBuf: Float32Array; private blockPos: number; private gain = 0; private gainStep: number;
  renderedRpm: number; renderedThrottle = 0; renderedBoost = 0; lastPopAmp = 0; popsFired = 0;
  constructor(readonly engine: EnginePreset, tables: EngineTables, voicing: VoicingSetup, private torque: TorqueTable | null, sampleRate: number, readonly block = 256, seed = 1) {
    this.synth = new Synthesizer(engine, tables, voicing, sampleRate, block, seed);
    this.synth.rpmGlide = EngineVoice.LIVE_GLIDE;
    this.synth.pops.enabled = true;
    this.synth.liftLevelHold = this.liftLevelHold;
    this.synth.physics.rpm = engine.IdleRpm;
    if (torque && torque.GearRatios.length > 0) {
      this.synth.drive.NumGears = torque.GearRatios.length;
      this.synth.drive.FinalDrive = torque.FinalDrive;
      this.synth.drive.WheelRadius = torque.WheelRadius;
    }
    this.blockBuf = new Float32Array(block);
    this.blockPos = block;
    this.gainStep = 1 / Math.max(EngineVoice.FADE_SECONDS * sampleRate, 1);
    this.pending = { Rpm: engine.IdleRpm, Throttle: 0, SpeedMs: 0, Gear: 0, Ignition: false, Shifting: false };
    this.renderedRpm = engine.IdleRpm;
  }
  render(mono: Float32Array, offset: number, frames: number) {
    while (frames > 0) {
      if (this.blockPos >= this.block) this.renderBlock();
      const n = Math.min(this.block - this.blockPos, frames);
      mono.set(this.blockBuf.subarray(this.blockPos, this.blockPos + n), offset);
      this.blockPos += n; offset += n; frames -= n;
    }
  }
  private renderBlock() {
    const inp = this.pending, synth = this.synth, e = this.engine;
    let vol = this.volume;
    if (Number.isNaN(vol)) vol = 0;
    if (synth.volume !== vol) synth.volume = vol;
    const ign = inp.Ignition;
    let rpm = inp.Rpm;
    if (!Number.isFinite(rpm)) rpm = e.IdleRpm;
    rpm = Math.max(rpm, 0);
    let thr = Number.isNaN(inp.Throttle) ? 0 : Math.min(Math.max(inp.Throttle, 0), 1);
    if (!ign || (inp.Shifting && this.shiftPop)) thr = 0;
    const speed = Number.isFinite(inp.SpeedMs) ? inp.SpeedMs : 0;
    if (synth.liftLevelHold !== this.liftLevelHold) synth.liftLevelHold = this.liftLevelHold;
    synth.physics.ignitionOn = ign;
    synth.set(rpm, thr);
    synth.speed = speed;
    synth.drive.Gear = Math.max(inp.Gear, 0);
    synth.drive.Speed = speed;
    if (this.torque) synth.drive.GasTorque = this.torque.gasTorque(rpm, thr);
    const o = synth.renderShared(this.block);
    const target = ign ? 1 : 0, step = this.gainStep;
    let g = this.gain;
    for (let i = 0; i < this.block; i++) {
      if (g < target) { g += step; if (g > target) g = target; } else if (g > target) { g -= step; if (g < target) g = target; }
      this.blockBuf[i] = o[i] * g;
    }
    this.gain = g;
    this.blockPos = 0;
    const p = synth.physics;
    this.renderedRpm = p.rpm; this.renderedThrottle = p.throttle; this.renderedBoost = p.boost;
    this.lastPopAmp = synth.pops.lastAmp; this.popsFired = synth.pops.fired;
  }
}
