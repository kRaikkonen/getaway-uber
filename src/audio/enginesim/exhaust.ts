// Exhaust (EngineSim/Core/Exhaust, part 1): the pipe resonance model and the muffler / cat / whine / valve chain.

import { Biquad, BlockDelay, ExhaustWaveguide, FilterCache, FilterDesign, OnePole, PortableRNG, smax, smin, srounded, wallAcoustics } from './foundation';
import { EnginePreset } from './data';
import { TurboSystem } from './engine';

export class Resonance {
  D1 = 0; D2 = 0; D3 = 0; G1 = 0; G2 = 0; G3 = 0; LpA = 0; LpAEnd = 0; FHelm = 0; Valve = 0; Flow = 0; PostFc = 0;
  SysQ = 0.6; Rt60 = 0.1; RvD = [0, 0, 0]; RvG = [0, 0, 0]; RvLP = 0; Vtec = 0; InjAmt = 0; BalanceRough = 0; WobW = 0; CamLump = 0;
  reset() {
    this.D1 = this.D2 = this.D3 = 0; this.G1 = this.G2 = this.G3 = 0; this.LpA = this.LpAEnd = 0;
    this.FHelm = this.Valve = this.Flow = this.PostFc = 0; this.SysQ = 0.6; this.Rt60 = 0.1;
    this.RvD.fill(0); this.RvG.fill(0);
    this.RvLP = this.Vtec = this.InjAmt = this.BalanceRough = this.WobW = this.CamLump = 0;
  }
  clone() { const c = new Resonance(); Object.assign(c, this); c.RvD = this.RvD.slice(); c.RvG = this.RvG.slice(); return c; }
}

function injectionPressure(inj: string) {
  switch (inj) { case 'port': return 4; case 'dual': return 130; case 'direct': return 200; case 'piezo': return 350; case 'diesel': return 2000; default: return 0; }
}
const rend = (fq: number, aTip: number, c: number) => {
  const kaM = (2 * Math.PI * fq * aTip) / c;
  return smin(smax(1 - 0.45 * kaM * kaM - 0.12 * kaM, 0.45), 1);
};

export class ResonanceModel {
  cSmooth: number | null = null; wallQ: number; valveIgnoresThrottle = false;
  constructor(private engine: EnginePreset, private sampleRate: number, private block = 256) { this.wallQ = wallAcoustics(engine.WallMaterial).q; }
  update(rpm: number, throttle: number, soundSpeed: number, r: Resonance) {
    const eng = this.engine, sr = this.sampleRate;
    if (this.cSmooth === null) this.cSmooth = soundSpeed;
    let cs = this.cSmooth;
    cs += (soundSpeed - cs) * smin(this.block / sr / 3, 1);
    this.cSmooth = cs;
    const c = cs;
    r.reset();
    const rad = eng.ExhaustRadiusM, lPrimary = eng.ExhaustPrimaryM + 0.61 * rad, lTotal = eng.ExhaustTotalM + 0.61 * rad;
    r.D1 = srounded((2 * lPrimary * sr) / c);
    r.D2 = srounded((2 * lTotal * sr) / c);
    const qf = this.wallQ;
    let g = smin(0.8 + 0.2 * eng.ExhaustOpenness + 0.035 * (qf - 1), 0.994);
    const rpmFrac = smin(rpm / smax(eng.RedlineRpm, 1), 1);
    const valveThr = this.valveIgnoresThrottle ? 1 : smin(smax(throttle, 0), 1);
    const drive = smin(rpmFrac + 0.15 * valveThr, 1);
    let valve = smin(smax((drive - 0.28) / 0.45, 0), 1);
    valve = Math.pow(valve, 1.4);
    r.Valve = valve;
    r.PostFc = 1600 + 9600 * valve;
    const flow = rpmFrac * (0.3 + 0.7 * smin(smax(throttle, 0), 1));
    r.Flow = flow;
    let fc = (1200 + 8600 * eng.ExhaustOpenness) * (0.4 + 0.6 * valve);
    fc *= 1 - 0.22 * flow * flow;
    g *= 1 - 0.09 * flow * flow;
    if (eng.IsRotary) { r.PostFc *= 1.35; fc *= 1.4; }
    if (eng.ValveLift !== 'fixed') {
      const step = eng.ValveLift === 'two-stage' ? 1 : 0.22;
      let xf = eng.VtecRpm / smax(eng.RedlineRpm, 1);
      if (xf === 0) xf = 0.62;
      r.Vtec = smin(smax((rpmFrac - xf) / 0.06, 0), 1);
      r.PostFc *= 1 + 0.3 * step * r.Vtec;
      fc *= 1 + 0.26 * step * r.Vtec;
    }
    r.PostFc *= 0.7 + 0.3 * smin(smax(eng.TipScale, 0.3), 2);
    const cam = eng.CamProfile;
    r.PostFc *= 1 + (cam === 'mild' ? -0.06 : cam === 'hot' ? 0.12 : cam === 'race' ? 0.22 : 0);
    const camLump = cam === 'hot' ? 0.16 : cam === 'race' ? 0.28 : 0;
    r.CamLump = camLump * smax(1 - rpmFrac * 2.2, 0);
    if (eng.IntegratedManifold) { r.PostFc *= 0.93; fc *= 0.92; }
    if (eng.ValveLift === 'continuous') r.PostFc *= 0.97;
    const pRail = injectionPressure(eng.Injection);
    const amt = pRail > 0 ? 0.075 * Math.pow(pRail / 200, 0.3) : 0;
    r.InjAmt = amt * smax(1 - rpmFrac * 1.25, 0.22);
    if ((eng.NumCylinders === 3 || eng.NumCylinders === 4) && !eng.IsRotary && !eng.BalanceShaft) r.BalanceRough = 0.06 * smax(1 - rpmFrac * 1.6, 0.15);
    const fireHz = (smax(rpm, 1) / 120) * eng.NumCylinders;
    r.WobW = (2 * Math.PI * fireHz) / sr;
    if (eng.ValvesPerCyl <= 2) r.PostFc *= 0.82;
    if (eng.HasCat) r.PostFc *= 0.85;
    if (eng.HasGpf) { r.PostFc *= 0.6; fc *= 0.75; }
    r.LpA = Math.exp((-2 * Math.PI * fc) / sr);
    const absorptive = eng.MufflerType === 'absorptive';
    let sysq = 0.35 + 0.45 * eng.ExhaustOpenness + 0.1 * smin(smax(qf - 1, -1), 2) - (absorptive ? 0.18 : 0) - 0.1 * smin(lTotal / 4, 1) + 0.06 * smin(rad / 0.035, 1.5);
    sysq = smin(smax(sysq + 0.2 * valve, 0.15), 1);
    r.SysQ = sysq;
    const aTip = rad * smax(eng.TipScale, 0.5), lMid = lPrimary + 0.45 * (lTotal - lPrimary);
    r.D3 = srounded((2 * lMid * sr) / c);
    const ka = (2 * Math.PI * fireHz * aTip) / c;
    g *= smax(1 - 0.5 * ka * ka, 0.55);
    const nPer = eng.NumCylinders / Math.max(eng.ExhaustChannels, 1);
    const arColl = 1.2 * Math.sqrt(smax(nPer, 1)), rColl = (arColl - 1) / (arColl + 1);
    const vBoxJ = smax(eng.MufflerVolumeM3, 1e-5), lBoxJ = smax(eng.MufflerNeckLenM * 4, 0.15), sPipe = Math.PI * rad * rad;
    let arBox = smax(vBoxJ / lBoxJ / sPipe, 1);
    if (absorptive) arBox = 1 + 0.25 * (arBox - 1);
    const rBox = (arBox - 1) / (arBox + 1);
    r.G1 = smin(g * rColl, 0.995);
    r.G3 = smin(g * rBox, 0.995);
    const thru = (1 - rColl * rColl) * (1 - rBox * rBox);
    r.G2 = smin(g * rend(c / (4 * lTotal), aTip, c) * thru, 0.995);
    const vBox = smax(eng.MufflerVolumeM3, 1e-5);
    let rt60 = 0.06 + 0.24 * (1 - eng.ExhaustOpenness) + 0.05 * smin(vBox / 0.004, 1);
    if (absorptive) rt60 *= 0.75;
    r.Rt60 = smin(smax(rt60, 0.05), 0.35);
    const lCat = lPrimary + 0.35 * (lTotal - lPrimary), lBox = smax(eng.MufflerNeckLenM * 4, 0.15);
    r.RvD[0] = srounded((2 * lCat * sr) / c);
    r.RvD[1] = srounded((2 * lBox * 0.42 * sr) / c);
    r.RvD[2] = srounded((2 * lBox * 0.58 * sr) / c);
    for (let i = 0; i < 3; i++) r.RvG[i] = smin(Math.pow(10, (-3 * r.RvD[i]) / (r.Rt60 * sr)), 0.985);
    r.RvLP = Math.exp((-2 * Math.PI * (1400 + 3400 * eng.ExhaustOpenness)) / sr);
    const fcEnd = (0.7 * c) / (2 * Math.PI * aTip);
    r.LpAEnd = Math.exp((-2 * Math.PI * smin(fcEnd, fc)) / sr);
    const A = eng.MufflerNeckAreaM2, V = eng.MufflerVolumeM3, rNeck = Math.sqrt(A / Math.PI), lH = eng.MufflerNeckLenM + 1.7 * rNeck;
    r.FHelm = smin(smax((c / (2 * Math.PI)) * Math.sqrt(A / (V * lH)), 40), 400);
  }
}

export class PipeState {
  Rpm = 0; Throttle = 0; Boost = 0; Choke = 0; Cold = 0; SoundSpeed = 540; LastLevel = 0;
  clone() { const c = new PipeState(); Object.assign(c, this); return c; }
}

const MUFF_LEN0 = 0.17, MUFF_LEN1 = 0.31, CHAMBER_FRAC = [0.42, 0.58], CHAMBER_GAIN = [2.6, 2.0];
const Param = (P: Record<string, number> | undefined, k: string, d: number) => (P && k in P ? P[k] : d);
const On = (vx: Record<string, boolean> | undefined, k: string) => !vx || !(k in vx) || vx[k];

export class MufflerStage {
  private roadLP = Biquad.identity(); private roadShelf = Biquad.identity(); private hasRoadFilters = false;
  private dcBlock: Biquad; private turbine = Biquad.identity(); private gpfLP = OnePole.identity();
  private wgateFormant = Biquad.identity(); private wgGate: ExhaustWaveguide | null = null;
  private whine: Biquad[]; private helm = Biquad.identity(); private postLP = Biquad.identity(); private lowBoost = Biquad.identity();
  private sysRes = Biquad.identity(); private chamber = [Biquad.identity(), Biquad.identity()];
  private absorb1 = OnePole.identity(); private absorb2 = OnePole.identity(); private absorbBuilt = false;
  private air = OnePole.identity(); private flex = Biquad.identity(); private flexBuilt = false;
  private muffDL1: BlockDelay; private muffDL2: BlockDelay; private xc: ExhaustWaveguide[];
  turbo: TurboSystem | null = null;
  private whineAmt: number; private whineLD: number; private whineOrders: number[]; private roadPipe: boolean; private gpf: boolean;
  private tmpA = new Float64Array(0); private tmpB = new Float64Array(0); private tmpC = new Float64Array(0); private outBuf = new Float64Array(0);

  constructor(private eng: EnginePreset, private sampleRate: number, private cache: FilterCache, private rng: PortableRNG, block = 256) {
    const sr = sampleRate;
    this.roadPipe = !!eng.HasCat; this.gpf = !!eng.HasGpf;
    const hp = FilterDesign.butter(2, 55 / (sr / 2), 'high');
    this.dcBlock = Biquad.of(hp.b, hp.a);
    if (this.roadPipe) {
      const cells = smax(eng.CatCellsCpsi, 50), catFc = smin(smax(5200 * Math.sqrt(400 / cells), 2800), 9000);
      const rl = FilterDesign.butter(2, smin(catFc, sr * 0.45) / (sr / 2), 'low');
      this.roadLP.setCoefficients(rl.b, rl.a);
      const rs = FilterDesign.peaking(3400, 0.7, -5.5, sr);
      this.roadShelf.setCoefficients(rs.b, rs.a);
      this.hasRoadFilters = true;
    }
    const lTot = smax(eng.ExhaustTotalM, 0.5), r = eng.ExhaustRadiusM;
    this.whineLD = lTot / (2 * r);
    const rev = smin(smax((eng.RedlineRpm - 5000) / 5000, 0), 1.25), bore = smin(smax((0.028 - r) / 0.011, 0), 1);
    let amt = smin(rev * (0.55 + 0.3 * bore + 0.25 * eng.ExhaustOpenness), 0.72);
    if (eng.HotV) amt *= 0.42;
    this.whineAmt = amt;
    const fqw0 = 540 / (4 * lTot);
    this.whineOrders = [3500, 5000, 6500].map((t) => { let n = Math.max(1, srounded(t / fqw0)); if (n % 2 === 0) n += 1; return n; });
    this.whine = this.whineOrders.map(() => Biquad.identity());
    const md = Math.trunc((0.5 / 380) * sr) + block + 8;
    this.muffDL1 = new BlockDelay(md); this.muffDL2 = new BlockDelay(md);
    this.xc = [new ExhaustWaveguide(2600), new ExhaustWaveguide(2600), new ExhaustWaveguide(2600)];
  }
  private ens(which: 'tmpA' | 'tmpB' | 'tmpC' | 'outBuf', n: number) { if (this[which].length !== n) this[which] = new Float64Array(n); return this[which]; }

  processShared(input: Float64Array, r: Resonance, s: PipeState, P: Record<string, number> | undefined, vx?: Record<string, boolean>) {
    const n = input.length, sr = this.sampleRate, c = s.SoundSpeed, eng = this.eng, cache = this.cache;
    const sig = this.ens('outBuf', n);
    sig.set(input);
    if (eng.Induction === 'turbo') {
      let bf = eng.BoostBar !== 0 ? smin(s.Boost / smax(eng.BoostBar, 0.05), 1) : 0;
      const rpmFrac = smin(s.Rpm / smax(eng.RedlineRpm, 1), 1), tsm = this.turbo;
      if (tsm) {
        const pit = tsm.Units[0].P03 / smax(tsm.P04, 1);
        bf = smin(smax((pit - 1) / smax(tsm.PitRated - 1, 0.05), 0), 1);
      }
      const tcut = smin(smax(9000 - 4800 * bf + 2200 * rpmFrac, 3400), 11500);
      const ba = cache.butter(2, tcut);
      this.turbine.setCoefficients(ba.b, ba.a);
      const pre = this.ens('tmpA', n);
      pre.set(sig);
      this.turbine.process(sig);
      let wg = smin(smax((bf - 0.78) / 0.22, 0), 1), m = 0.28 * wg;
      if (tsm) {
        let wgf = 0;
        for (const u of tsm.Units) wgf += u.WWGF;
        wg = smin(smax(wgf / smax(tsm.WEx, 1e-6) / 0.35, 0), 1);
        m = 0.28 * wg;
      }
      if (m > 1e-3) for (let i = 0; i < n; i++) sig[i] = (1 - m) * sig[i] + m * pre[i];
      if (eng.Wastegate === 'external' && wg > 0.02) {
        const wn = this.ens('tmpB', n);
        this.rng.standardNormal(wn, n);
        const ba2 = cache.peaking(3200, 1.4, 9);
        this.wgateFormant.setCoefficients(ba2.b, ba2.a);
        this.wgateFormant.process(wn);
        if (!this.wgGate) this.wgGate = new ExhaustWaveguide(240);
        const dG = Math.max(srounded((2 * 0.4 * sr) / c), 6), rung = this.ens('tmpC', n);
        this.wgGate.process(wn, dG, 0.82, -1, r.RvLP, rung);
        for (let i = 0; i < n; i++) wn[i] += 0.55 * (rung[i] - wn[i]);
        for (let i = 0; i < n; i++) sig[i] += 0.16 * wg * Math.tanh(wn[i] * 3);
      }
    }
    if (this.roadPipe && this.hasRoadFilters) { this.roadLP.process(sig); this.roadShelf.process(sig); }
    if (this.gpf) { const ba = cache.butter(1, smin(4500, sr * 0.45)); this.gpfLP.setCoefficients(ba.b, ba.a); this.gpfLP.process(sig); }
    {
      const cat = this.ens('tmpA', n);
      this.xc[0].process(sig, r.RvD[0], r.RvG[0], 1, r.RvLP, cat);
      for (let i = 0; i < n; i++) sig[i] += 0.3 * (cat[i] - sig[i]);
    }
    if (this.whineAmt > 0.02) {
      const fQw = c / (4 * smax(eng.ExhaustTotalM, 0.5));
      let wamt = this.whineAmt * (0.25 + 0.75 * r.Valve);
      let qBase = smin((2 + 0.16 * this.whineLD) * (0.55 + 0.9 * r.SysQ), 11);
      if (eng.HeaderUnequalDeg > 0) { qBase *= 0.65; wamt *= 0.85; } else qBase *= 1.15;
      for (let k = 0; k < this.whineOrders.length; k++) {
        const order = this.whineOrders[k], fc = fQw * order;
        if (fc > 2400 && fc < smin(8000, sr * 0.45)) {
          const q = smin(qBase * Math.sqrt(1 + 0.1 * order), 14), gain = (4.2 - 1.1 * k) * wamt * Param(P, 'whine', 1);
          const ba = cache.peaking(fc, q, gain);
          this.whine[k].setCoefficients(ba.b, ba.a);
          this.whine[k].process(sig);
        }
      }
    }
    this.dcBlock.process(sig);
    const bypass = this.ens('tmpB', n);
    bypass.set(sig);
    const op = smin(smax(eng.ExhaustOpenness, 0.2), 1);
    const bh = cache.peaking(r.FHelm, 6, -(2 + 7 * (1 - op)));
    this.helm.setCoefficients(bh.b, bh.a); this.helm.process(sig);
    const bl = cache.butter(2, smin(r.PostFc, sr * 0.45));
    this.postLP.setCoefficients(bl.b, bl.a); this.postLP.process(sig);
    if (r.Valve < 0.75) { const ba = cache.peaking(110, 0.6, (1 - r.Valve) * 7); this.lowBoost.setCoefficients(ba.b, ba.a); this.lowBoost.process(sig); }
    if (On(vx, 'sys_helm')) {
      const vMf = smax(eng.MufflerVolumeM3, 1e-5), rTip = smax(eng.ExhaustRadiusM, 0.012) * smax(eng.TipScale, 0.5);
      const aTp = Math.PI * rTip * rTip, lNk = 0.45 + 0.61 * Math.sqrt(aTp / Math.PI);
      const fSys = smin(smax((c / (2 * Math.PI)) * Math.sqrt(aTp / (vMf * lNk)), 45), 240);
      let gSys = smin(2.8 + 0.9 * Math.log10(1 + vMf / 0.002), 3);
      if (eng.MufflerType === 'absorptive') gSys *= 0.6;
      const fireNow = (s.Rpm * eng.NumCylinders) / 120, z = (fireNow - fSys) / (0.6 * smax(fSys, 1)), ovl = Math.exp(-z * z);
      gSys *= (0.45 + 0.55 * r.Flow) * (0.7 + 0.9 * ovl);
      const ba = cache.peaking(fSys, 1, gSys);
      this.sysRes.setCoefficients(ba.b, ba.a); this.sysRes.process(sig);
    }
    const absorptive = eng.MufflerType === 'absorptive';
    const mcomb = (1 - eng.ExhaustOpenness) * (absorptive ? 0.3 : 1);
    if (mcomb > 0.05) {
      const d1 = (MUFF_LEN0 / c) * sr, d2 = (MUFF_LEN1 / c) * sr, mg = mcomb * Param(P, 'muffler', 1);
      const t1 = this.ens('tmpA', n), t2 = this.ens('tmpC', n);
      this.muffDL1.process(sig, d1, t1); this.muffDL2.process(sig, d2, t2);
      for (let i = 0; i < n; i++) sig[i] += 0.32 * mg * t1[i] + 0.22 * mg * t2[i];
    }
    const lBox = smax(eng.MufflerNeckLenM * 4, 0.15);
    for (let kk = 0; kk < 2; kk++) {
      const fCh = c / (4 * smax(lBox * CHAMBER_FRAC[kk], 0.05));
      if (fCh > 60 && fCh < 4500) {
        const ba = cache.peaking(fCh, 0.8 + 2.4 * r.SysQ, CHAMBER_GAIN[kk] * (0.5 + 0.8 * r.SysQ));
        this.chamber[kk].setCoefficients(ba.b, ba.a); this.chamber[kk].process(sig);
      }
    }
    if (absorptive) {
      if (!this.absorbBuilt) {
        const a1 = cache.butter(1, smin(8200, sr * 0.45)); this.absorb1.setCoefficients(a1.b, a1.a);
        const a2 = cache.butter(1, smin(12500, sr * 0.45)); this.absorb2.setCoefficients(a2.b, a2.a);
        this.absorbBuilt = true;
      }
      this.absorb1.process(sig); this.absorb2.process(sig);
    }
    {
      const lRun = smax(eng.ExhaustTotalM, 0.3), ba = cache.butter(1, smin(16000 / (1 + 0.13 * lRun), sr * 0.45));
      this.air.setCoefficients(ba.b, ba.a); this.air.process(sig);
    }
    if (eng.FlexPipe) {
      if (!this.flexBuilt) { const f = cache.peaking(1650, 2.2, 4); this.flex.setCoefficients(f.b, f.a); this.flexBuilt = true; }
      this.flex.process(sig);
    }
    const vo = smin(smin(smax((r.Valve - 0.4) / 0.5, 0), 1) * 0.5 * Param(P, 'valve_open', 1), 0.85);
    if (vo > 1e-3) for (let i = 0; i < n; i++) sig[i] = (1 - vo) * sig[i] + vo * bypass[i];
    const spl = smin(s.LastLevel * 3, 1), blm = 0.16 * spl * (1 - vo);
    if (blm > 1e-3) for (let i = 0; i < n; i++) sig[i] = (1 - blm) * sig[i] + blm * bypass[i];
    {
      const c1 = this.ens('tmpA', n), c2 = this.ens('tmpC', n);
      this.xc[1].process(sig, r.RvD[1], r.RvG[1], 1, r.RvLP, c1);
      this.xc[2].process(sig, r.RvD[2], r.RvG[2], 1, r.RvLP, c2);
      for (let i = 0; i < n; i++) sig[i] += 0.24 * (c1[i] - sig[i]) + 0.18 * (c2[i] - sig[i]);
    }
    return sig;
  }
}
