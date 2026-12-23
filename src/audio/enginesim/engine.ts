// The engine side of the synth (EngineSim/Core/Engine): the MAP balance, the baked VE / burn tables, the blowdown
// closed form, exhaust gas temperature and speed of sound, the engine breathing the turbo sees, and the live turbo
// machine (compressor speed lines, Greitzer duct + plenum, turbine nozzle with a wastegate, BOV, shaft).

import { Obj, EnginePreset, Cylinder, pistonArea, clearanceVolume } from './data';

const min = (x: number, y: number) => (y < x ? y : x);
const max = (x: number, y: number) => (y >= x ? y : x);

// ---------------------------------------------------------------- MapModel
export const P_ATM = 101325;
const GAMMA_AIR = 1.4;
const CRIT = Math.pow(2 / (GAMMA_AIR + 1), GAMMA_AIR / (GAMMA_AIR - 1));
const PSI_CHOKE = Math.sqrt(GAMMA_AIR) * Math.pow(2 / (GAMMA_AIR + 1), (GAMMA_AIR + 1) / (2 * (GAMMA_AIR - 1)));
export const K_BALANCE = 0.55, VE_NOM = 0.85;
export const MapModel = {
  psi(pr: number) {
    if (pr <= CRIT) return PSI_CHOKE;
    if (pr >= 1) return 0;
    const a = Math.pow(pr, 2 / GAMMA_AIR), b = Math.pow(pr, (GAMMA_AIR + 1) / GAMMA_AIR);
    return Math.sqrt(max(((2 * GAMMA_AIR) / (GAMMA_AIR - 1)) * (a - b), 0));
  },
  throttleArea(throttle: number, idleArea: number, wotArea = 1) {
    const t = min(max(throttle, 0), 1);
    return idleArea + (wotArea - idleArea) * (1 - Math.cos(0.5 * Math.PI * t));
  },
  solveMapFraction(throttle: number, rpm: number, redline: number, ve: number, idleArea: number, wotArea = 1) {
    const aEff = MapModel.throttleArea(throttle, idleArea, wotArea);
    const pump = ((K_BALANCE * max(rpm, 1)) / max(redline, 1)) * max(ve, 0.05);
    let lo = 0.02, hi = 1;
    if (aEff * MapModel.psi(hi) - pump * hi >= 0) return 1;
    for (let k = 0; k < 14; k++) {
      const mid = 0.5 * (lo + hi);
      if (aEff * MapModel.psi(mid) - pump * mid > 0) lo = mid; else hi = mid;
    }
    return 0.5 * (lo + hi);
  },
};

// ---------------------------------------------------------------- tables
export function locate(grid: number[], x: number): [number, number] {
  if (grid.length < 2) return [0, 0];
  if (x <= grid[0]) return [0, 0];
  if (x >= grid[grid.length - 1]) return [grid.length - 2, 1];
  let lo = 0, hi = grid.length - 1;
  while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (grid[mid] <= x) lo = mid; else hi = mid; }
  const span = grid[lo + 1] - grid[lo];
  return [lo, span > 0 ? (x - grid[lo]) / span : 0];
}
export class Table2D {
  constructor(readonly rows: number[], readonly cols: number[], readonly values: number[][]) {}
  eval(r: number, c: number) {
    const [i, fi] = locate(this.rows, r), [j, fj] = locate(this.cols, c), v = this.values;
    return (1 - fi) * ((1 - fj) * v[i][j] + fj * v[i][j + 1]) + fi * ((1 - fj) * v[i + 1][j] + fj * v[i + 1][j + 1]);
  }
}
export class EngineTables {
  readonly rpmAxis: number[]; readonly mapAxis: number[]; readonly mapIdleArea: number; readonly chargeTempAxis: number[];
  readonly turbo: TurboSpec | null; readonly veTable: Table2D; readonly burnTable: Table2D;
  constructor(o: Obj) {
    this.rpmAxis = o.rpm_axis; this.mapAxis = o.map_axis; this.mapIdleArea = o.map_idle_area; this.chargeTempAxis = o.charge_temp;
    this.turbo = o.turbo ? new TurboSpec(o.turbo) : null;
    this.veTable = new Table2D(o.ve_rpm_axis, o.ve_map_axis, o.ve);
    this.burnTable = new Table2D(o.rpm_axis, o.map_axis, o.k_burn);
  }
  chargeTemp(mapFraction: number) {
    const [j, f] = locate(this.mapAxis, mapFraction);
    return this.chargeTempAxis[j] * (1 - f) + this.chargeTempAxis[j + 1] * f;
  }
}

// ---------------------------------------------------------------- physics
export const PHYS_GAMMA = 1.3, COMB_DT = 1700;
function pistonDisplacement(c: Cylinder, theta: number) {
  const r = c.Stroke / 2, l = c.RodLength, s = r * Math.sin(theta);
  return r * (1 - Math.cos(theta)) + l - Math.sqrt(l * l - s * s);
}
const cylinderVolume = (c: Cylinder, theta: number) => clearanceVolume(c) + pistonArea(c) * pistonDisplacement(c, theta);

export class EnginePhysics {
  rpm = 800; throttle = 0; boost = 0; ignitionOn = true; idleTrim = 0; blip = 0; fuelCut = false; coolantC = 88; fedByTurbo = false;
  lastBlowdown: Float64Array;
  constructor(readonly engine: EnginePreset, readonly tables: EngineTables) {
    this.lastBlowdown = new Float64Array(Math.max(engine.NumCylinders, 1)).fill(101325);
    this.idleTrim = engine.IdleAirBase * 1.6;
  }
  get omega() { return (this.rpm * 2 * Math.PI) / 60; }
  get effectiveThrottle() { return min(max(max(this.throttle, this.idleTrim), this.blip), 1); }
  manifoldPressure() {
    const t = this.effectiveThrottle, boostPa = this.boost * 1e5, idleArea = this.tables.mapIdleArea, e = this.engine;
    const m0 = MapModel.solveMapFraction(t, this.rpm, e.RedlineRpm, VE_NOM, idleArea);
    const veAct = this.tables.veTable.eval(this.rpm, m0);
    const w = min(max((this.rpm - e.IdleRpm * 1.5) / 2500, 0), 1);
    const ve = VE_NOM + (veAct - VE_NOM) * w;
    const frac = MapModel.solveMapFraction(t, this.rpm, e.RedlineRpm, ve, idleArea);
    if (this.fedByTurbo || boostPa > 0) {
      const fracWot = MapModel.solveMapFraction(1, this.rpm, e.RedlineRpm, ve, idleArea);
      return (frac / max(fracWot, 0.25)) * (P_ATM + boostPa);
    }
    return frac * P_ATM;
  }
  blowdownPressure() {
    const cyl = this.engine.Cylinders[0], pMan = this.manifoldPressure();
    const combusting = this.ignitionOn && !this.fuelCut;
    const vTdc = clearanceVolume(cyl), vBdc = vTdc + pistonArea(cyl) * cyl.Stroke;
    const pComp = pMan * Math.pow(vBdc / vTdc, PHYS_GAMMA);
    const kBurn = this.tables.burnTable.eval(this.rpm, pMan / P_ATM);
    const pPeak = pComp * (combusting ? kBurn : 1);
    const vOpen = cylinderVolume(cyl, ((510 % 360) * Math.PI) / 180);
    return pPeak * Math.pow(vTdc / vOpen, PHYS_GAMMA);
  }
  exhaustGasTemp() {
    const e = this.engine, cr = min(max(e.Cylinders[0].CompressionRatio, 6), 24), load = this.effectiveThrottle;
    const rpmFrac = min(this.rpm / max(e.RedlineRpm, 1), 1);
    const tCharge = this.tables.chargeTemp(1 + max(this.boost, 0));
    const tComp = tCharge * Math.pow(cr, PHYS_GAMMA - 1);
    const tPeak = tComp + COMB_DT * (0.42 + 0.58 * load);
    const tEvo = tPeak / Math.pow(0.85 * cr, PHYS_GAMMA - 1);
    const tc = this.coolantC + 273.15;
    return min(max(tc + (tEvo - tc) * (0.6 + 0.4 * rpmFrac), 300), 1500);
  }
  exhaustSoundSpeed() { return Math.sqrt(PHYS_GAMMA * 287 * this.exhaustGasTemp()); }
}

// ---------------------------------------------------------------- turbo
const T = {
  Gamma: 1.4, Cp: 1005, RAir: 287, KAir: 0.4 / 1.4, GammaE: 1.33, CpE: 1150, KEx: 0.33 / 1.33, PAtm: P_ATM, TAmb: 298.15,
  ZMain: 6, ZSplit: 6, Backsweep: 40 * (Math.PI / 180), B2Frac: 0.065, TrimD1: 0.78, HubD1: 0.28, Rho2Ratio: 1.3,
  PhiZSL: 0.045, PhiOpt: 0.085, PhiMax: 0.12, MChoke: 0.45, EtaPeak: 0.78, EtaSurgeRel: 0.9, GammaSurge: 0.5,
  CRev: 0.07, COpen: 0.9, CDF: 4e-4, CRC: 0.026, DtOverD2: 0.88, EtaTMax: 0.7, BsrOpt: 0.7, SeqBleed: 0.3, SeqRelief: 0.3,
  SeqEcvT: 0.3, TwinScrollGain: 0.15, RhoAl: 2700, RhoNi: 8000, KJC: 0.0041, KJT: 0.0069, CFricK: 1.2e-6, LcPerD2: 5,
  DpBovOpen: 0.25e5, DpBovSpan: 0.3e5, TauBovOpen: 0.01, TauBovClose: 0.04, WgKP: 2.5, WgKI: 4, WgKD: 0.25, TauWG: 0.06,
  WgOverspeed: 20, DtFast: 0.0005, AfrWOT: 12.5,
};
export const TURBO = T;
const smoothMin = (a: number, b: number, p = 4) => Math.pow(Math.pow(a, -p) + Math.pow(b, -p), -1 / p);
export function orifice(cda: number, pUp: number, tUp: number, pDn: number): number {
  if (pUp < pDn) return -orifice(cda, pDn, tUp, pUp);
  const r = pDn / max(pUp, 1);
  const psi = r < 0.5283 ? 0.6847 : Math.sqrt(max(((2 * T.Gamma) / (T.Gamma - 1)) * (Math.pow(r, 2 / T.Gamma) - Math.pow(r, (T.Gamma + 1) / T.Gamma)), 0));
  return ((cda * pUp) / Math.sqrt(T.RAir * tUp)) * psi;
}
export const truncInt = (x: number) => (Number.isFinite(x) ? Math.trunc(min(max(x, -1e9), 1e9)) : 0);

export interface CompressorLine { Rho: number; U2: number; Scale: number; WZ: number; WCh: number; PhiCh: number; PsiZ: number; C1: number; Hs: number; PiZ: number; Pi0: number; P01: number; T01: number }

export class Compressor {
  readonly D1s: number; readonly D1h: number; readonly AEye: number; readonly AAnn: number; readonly Sigma: number; readonly Kappa: number;
  constructor(readonly D2: number, readonly ZMain = T.ZMain, zSplit = T.ZSplit) {
    this.D1s = T.TrimD1 * D2; this.D1h = T.HubD1 * this.D1s;
    this.AEye = (Math.PI / 4) * (this.D1s * this.D1s);
    this.AAnn = (Math.PI / 4) * (this.D1s * this.D1s - this.D1h * this.D1h);
    this.Sigma = 1 - Math.sqrt(Math.cos(T.Backsweep)) / Math.pow(ZMain + zSplit, 0.7);
    this.Kappa = Math.tan(T.Backsweep) / (Math.PI * T.B2Frac) / T.Rho2Ratio;
  }
  psiE(phi: number) { return this.Sigma - this.Kappa * phi; }
  line(u2In: number, p01: number, t01: number): CompressorLine {
    const rho = p01 / (T.RAir * t01), a01 = Math.sqrt(T.Gamma * T.RAir * t01), u2 = max(u2In, 1);
    const scale = rho * u2 * (this.D2 * this.D2);
    const wCh = smoothMin(T.PhiMax * scale, T.MChoke * rho * a01 * this.AAnn);
    const phiCh = max(wCh / scale, T.PhiZSL * 1.3);
    const mU = u2 / a01;
    const etaPk = max(T.EtaPeak - 0.1 * Math.pow(max(mU - 1, 0), 2), 0.45);
    const psiZ = T.EtaSurgeRel * etaPk * this.psiE(T.PhiZSL);
    const phiO = min(T.PhiOpt, T.PhiZSL + 0.8 * (phiCh - T.PhiZSL));
    const psiO = etaPk * this.psiE(phiO);
    const xO = (phiO - T.PhiZSL) / (phiCh - T.PhiZSL);
    const ratio = min(max(psiO / psiZ, 0.05), 0.98);
    const c1 = min(max(Math.log(1 - ratio) / Math.log(max(xO, 1e-3)), 1.5), 10);
    const hs = (u2 * u2) / (T.Cp * t01);
    const piZ = Math.pow(1 + psiZ * hs, 1 / T.KAir);
    const pi0 = piZ - T.GammaSurge * (piZ - 1);
    return { Rho: rho, U2: u2, Scale: scale, WZ: T.PhiZSL * scale, WCh: phiCh * scale, PhiCh: phiCh, PsiZ: psiZ, C1: c1, Hs: hs, PiZ: piZ, Pi0: pi0, P01: p01, T01: t01 };
  }
  pressureRatio(w: number, ln: CompressorLine) {
    const wZ = ln.WZ, wCh = ln.WCh;
    if (w >= wZ) {
      if (w <= wCh) {
        const x = (w - wZ) / (wCh - wZ);
        return Math.pow(1 + ln.PsiZ * (1 - Math.pow(x, ln.C1)) * ln.Hs, 1 / T.KAir);
      }
      const dw = w - wCh, a = T.COpen * this.AAnn;
      return 1 - (dw * dw) / (2 * ln.Rho * (a * a) * ln.P01);
    }
    if (w >= 0) { const s = w / wZ; return ln.Pi0 + (ln.PiZ - ln.Pi0) * s * s * (3 - 2 * s); }
    const ar = T.CRev * this.AEye;
    return ln.Pi0 + (w * w) / (2 * ln.Rho * (ar * ar) * ln.P01);
  }
  power(w: number, ln: CompressorLine) {
    const u2 = ln.U2, u3 = Math.pow(u2, 3), d2 = this.D2 * this.D2;
    const pdf = T.CDF * ln.Rho * u3 * d2, prc = T.CRC * ln.Rho * u3 * d2;
    if (w > 0) {
      const s = max(1 - w / max(ln.WZ, 1e-9), 0);
      return w * u2 * u2 * max(this.psiE(w / ln.Scale), 0.05) + pdf + prc * s * s;
    }
    return -w * u2 * u2 * 0.5 * this.Sigma + pdf + prc;
  }
  table(u2: number, p01: number, t01: number, n = 97) {
    const ln = this.line(u2, p01, t01);
    const wLo = -2.5 * ln.WZ, wHi = 1.6 * ln.WCh, step = (wHi - wLo) / (n - 1);
    const p = new Float64Array(n), pw = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const x = i === n - 1 ? wHi : i * step + wLo;
      p[i] = p01 * this.pressureRatio(x, ln);
      pw[i] = this.power(x, ln);
    }
    return new CompressorTable(wLo, (wHi - wLo) / (n - 1), p, pw, ln);
  }
}
export class CompressorTable {
  readonly N: number;
  pHat = 0; slope = 0; pw = 0;   // the last eval
  constructor(readonly W0: number, readonly Dw: number, readonly P: Float64Array, readonly Pw: Float64Array, readonly Ln: CompressorLine) { this.N = P.length; }
  eval(w: number) {
    const f = (w - this.W0) / this.Dw;
    let i = truncInt(f);
    if (i < 0) i = 0; else if (i > this.N - 2) i = this.N - 2;
    const t = f - i, p0 = this.P[i], p1 = this.P[i + 1];
    this.slope = (p1 - p0) / this.Dw;
    this.pHat = p0 + this.slope * (w - this.W0 - i * this.Dw);
    this.pw = this.Pw[i] + (this.Pw[i + 1] - this.Pw[i]) * min(max(t, 0), 1);
  }
  evalPower(w: number) { this.eval(w); return this.pw; }
}
export class Turbine {
  constructor(public DT: number, public AEff: number) {}
  static inletPressure(wEx: number, t03: number, p04: number, aTot: number) {
    const q = (wEx * Math.sqrt(T.RAir * t03)) / max(aTot, 1e-9);
    return Math.sqrt(p04 * p04 + q * q);
  }
  power(wT: number, t03: number, p03: number, p04: number, omega: number, pulse = 1) {
    const ex = 1 - Math.pow(p04 / p03, T.KEx);
    if (ex <= 1e-6 || wT <= 0) return 0;
    const cS = Math.sqrt(2 * T.CpE * t03 * ex), uT = omega * this.DT * 0.5, r = uT / cS / T.BsrOpt;
    return T.EtaTMax * max(2 * r - r * r, 0) * pulse * wT * T.CpE * t03 * ex;
  }
}
export interface DuctUnit { Comp: Compressor; LC: number; Table: CompressorTable | null; Active: boolean; WC: number }

export class TurboUnit implements DuctUnit {
  readonly Comp: Compressor; Turb: Turbine; readonly J: number; readonly CFric: number; readonly LC: number;
  Omega = 2000; WC = 0; XWG = 0; WgInt = 0; PT = 0; PC = 0; WT = 0; WWGF = 0; P03 = T.PAtm;
  Table: CompressorTable | null = null; TableOmega = 0; Active = true; Ecv = 1;
  constructor(d2: number, aT: number, public AWG: number, ballBearing: boolean) {
    this.Comp = new Compressor(d2);
    this.Turb = new Turbine(T.DtOverD2 * d2, aT);
    this.J = T.KJC * T.RhoAl * Math.pow(d2, 5) + T.KJT * T.RhoNi * Math.pow(T.DtOverD2 * d2, 5);
    this.CFric = T.CFricK * Math.pow(d2 / 0.06, 3) * (ballBearing ? 0.5 : 1);
    this.LC = T.LcPerD2 * d2;
  }
  get Rpm() { return (this.Omega * 60) / (2 * Math.PI); }
  get U2() { return this.Omega * this.Comp.D2 * 0.5; }
}

export class ChargeAirRecord {
  count = 0; WC: Float64Array[]; PP: Float64Array; WBov: Float64Array;
  constructor(units: number, capacity: number) {
    this.WC = Array.from({ length: units }, () => new Float64Array(capacity));
    this.PP = new Float64Array(capacity); this.WBov = new Float64Array(capacity);
  }
  reset(units: number, capacity: number) {
    if (this.WC.length !== units || this.PP.length < capacity) {
      const cap = Math.max(capacity, this.PP.length);
      this.WC = Array.from({ length: units }, () => new Float64Array(cap));
      this.PP = new Float64Array(cap); this.WBov = new Float64Array(cap);
    }
    this.count = 0;
  }
  append(units: DuctUnit[], pp: number, wb: number) {
    if (!(this.count < this.PP.length)) return;
    for (let j = 0; j < units.length; j++) this.WC[j][this.count] = units[j].WC;
    this.PP[this.count] = pp; this.WBov[this.count] = wb; this.count++;
  }
  fill(units: DuctUnit[], pp: number, wb: number, n: number) { for (let k = 0; k < n; k++) this.append(units, pp, wb); }
}

export class ChargeAir {
  PP = T.PAtm; XBov = 0; WBov = 0;
  private runAcc = new Float64Array(0);
  constructor(public VP: number, public BovCda: number, public BovMode = 'recirc') {}
  substep(units: DuctUnit[], dt: number, kThr: number, mapPa: number, tP: number, p01: number, wBypass = 0) {
    const c = (T.Gamma * T.RAir * tP) / this.VP;
    let wIn = 0;
    for (const u of units) {
      const tab = u.Table;
      if (!u.Active || !tab) continue;
      tab.eval(u.WC);
      const k = u.Comp.AEye / u.LC, den = 1 - dt * k * tab.slope;
      if (den < 0.25) u.WC = u.WC + dt * k * (tab.pHat - this.PP);
      else u.WC = u.WC + (dt * k * (tab.pHat - this.PP)) / den;
      wIn += u.WC;
    }
    if (this.BovMode !== 'none') {
      const tgt = min(max((this.PP - mapPa - T.DpBovOpen) / T.DpBovSpan, 0), 1);
      const tau = tgt > this.XBov ? T.TauBovOpen : T.TauBovClose;
      this.XBov += (tgt - this.XBov) * min(dt / tau, 1);
      this.WBov = this.XBov > 1e-4 ? orifice(this.BovCda * this.XBov, this.PP, tP, p01) : 0;
    } else { this.XBov = 0; this.WBov = 0; }
    this.PP = (this.PP + dt * c * (wIn - this.WBov - wBypass)) / (1 + dt * c * kThr);
    this.PP = max(this.PP, 0.3 * T.PAtm);
  }
  run(units: DuctUnit[], dt: number, kThr: number, mapPa: number, tP: number, p01: number, wBypass = 0, h = T.DtFast, record: ChargeAirRecord | null = null) {
    const n = Math.max(truncInt(Math.ceil(dt / h)), 1), hs = dt / n;
    if (this.runAcc.length !== units.length) this.runAcc = new Float64Array(units.length);
    const acc = this.runAcc;
    acc.fill(0);
    for (let k = 0; k < n; k++) {
      this.substep(units, hs, kThr, mapPa, tP, p01, wBypass);
      for (let j = 0; j < units.length; j++) { const u = units[j]; if (u.Active && u.Table) acc[j] += u.Table.evalPower(u.WC); }
      record?.append(units, this.PP, this.WBov);
    }
    for (let j = 0; j < acc.length; j++) acc[j] /= n;
    return acc;
  }
}

export interface TurboHooks {
  engineFlow(rpm: number, thr: number, pP: number): [number, number, number];
  exhaustTemp(rpm: number, load: number, pr: number): number;
  afr(load: number, rpm: number): number;
}

export class TurboSpec {
  readonly Units: { D2: number; AT: number; AWg: number; Ball: boolean; J: number; CFric: number }[];
  readonly Layout: string; readonly VP: number; readonly BovCda: number; readonly BovMode: string; readonly BoostBar: number;
  readonly TwinScroll: boolean; readonly SeqRpm: number[]; readonly Diesel: boolean; readonly ExternalWg: boolean;
  readonly AntiLag: boolean; readonly ETurbo: boolean; readonly ScPr: number; readonly ScRpm: number; readonly RpmRed: number;
  readonly OmegaMax: number; readonly DpDownK: number; readonly RpmFull: number; readonly PitRated: number;
  readonly WAirRated: number; readonly Size: number; readonly MguhKw: number; readonly IntercoolerEff: number;
  readonly Vd: number; readonly MapWotArea: number;
  constructor(o: Obj) {
    this.Units = o.units.map((u: Obj) => ({ D2: u.d2, AT: u.a_t, AWg: u.a_wg, Ball: !!u.ball, J: u.j, CFric: u.c_fric }));
    this.Layout = o.layout; this.VP = o.v_p; this.BovCda = o.bov_cda; this.BovMode = o.bov_mode; this.BoostBar = o.boost_bar;
    this.TwinScroll = !!o.twin_scroll; this.SeqRpm = o.seq_rpm ?? []; this.Diesel = !!o.diesel; this.ExternalWg = !!o.external_wg;
    this.AntiLag = !!o.anti_lag; this.ETurbo = !!o.e_turbo; this.ScPr = o.sc_pr; this.ScRpm = o.sc_rpm; this.RpmRed = o.rpm_red;
    this.OmegaMax = o.omega_max; this.DpDownK = o.dp_down_k; this.RpmFull = o.rpm_full; this.PitRated = o.pit_rated;
    this.WAirRated = o.w_air_rated; this.Size = o.size; this.MguhKw = o.mguh_kw; this.IntercoolerEff = o.intercooler_eff;
    this.Vd = o.vd; this.MapWotArea = o.map_wot_area;
  }
}

export class TurboSystem {
  Units: TurboUnit[]; readonly Air: ChargeAir;
  KThr = 0; MapPa = T.PAtm; TP = T.TAmb; P01 = T.PAtm; T03 = 600; P04 = T.PAtm; WAir = 0; WEx = 0; WBypass = 0; Stepped = 0;
  private pPrev: number | null = null;
  private sharesBuf: Float64Array;
  readonly SeqRpm1: number; readonly SeqRpm2: number;
  constructor(readonly Spec: TurboSpec, readonly Hooks: TurboHooks) {
    this.Units = Spec.Units.map((s) => new TurboUnit(s.D2, s.AT, s.AWg, s.Ball));
    this.sharesBuf = new Float64Array(this.Units.length);
    this.Air = new ChargeAir(Spec.VP, Spec.BovCda, Spec.BovMode);
    this.SeqRpm1 = Spec.SeqRpm.length > 0 ? Spec.SeqRpm[0] : 0;
    this.SeqRpm2 = Spec.SeqRpm.length > 1 ? Spec.SeqRpm[1] : 0;
  }
  get Layout() { return this.Spec.Layout; }
  get BoostBar() { return this.Spec.BoostBar; }
  get AntiLag() { return this.Spec.AntiLag; }
  get ETurbo() { return this.Spec.ETurbo; }
  get Diesel() { return this.Spec.Diesel; }
  get ExternalWG() { return this.Spec.ExternalWg; }
  get TwinScroll() { return this.Spec.TwinScroll; }
  get RpmRed() { return this.Spec.RpmRed; }
  get RpmFull() { return this.Spec.RpmFull; }
  get OmegaMax() { return this.Spec.OmegaMax; }
  get PitRated() { return this.Spec.PitRated; }
  get WAirRated() { return this.Spec.WAirRated; }
  get Size() { return this.Spec.Size; }
  get Boost() { return (this.Air.PP - T.PAtm) / 1e5; }
  inletPressure(rpm: number) {
    const s = this.Spec;
    if (s.ScPr > 0 && s.ScRpm > 0) return T.PAtm * (1 + s.ScPr * min(max(1 - rpm / s.ScRpm, 0), 1));
    return T.PAtm;
  }
  shares(rpm: number, thr: number, dt = 0) {
    const n = this.Units.length, sb = this.sharesBuf;
    if (this.Layout === 'sequential' && n === 2) {
      const r1 = this.SeqRpm1, r2 = this.SeqRpm2, u2 = this.Units[1];
      if (thr < 0.5 || rpm < r1) u2.Ecv = 0;
      else if (rpm < r2 && u2.Ecv < T.SeqBleed) u2.Ecv = (T.SeqBleed * (rpm - r1)) / max(r2 - r1, 1);
      else if (rpm >= r2) {
        const u1 = this.Units[0];
        const ready = min(max((u2.Omega / max(u1.Omega, 1) - 0.5) / 0.4, 0), 1);
        const tgt = T.SeqBleed + (1 - T.SeqBleed) * ready, step = dt / T.SeqEcvT;
        u2.Ecv = min(max(u2.Ecv + min(max(tgt - u2.Ecv, -step), step), 0), 1);
        if (tgt >= 0.999 && u2.Ecv > 0.995) u2.Ecv = 1;
      }
      if (u2.Active) u2.Active = rpm > r2 * 0.95 && thr >= 0.5;
      else if (rpm >= r2 && thr >= 0.5) {
        const ln = u2.Comp.line(u2.U2, this.P01, T.TAmb);
        if (this.P01 * u2.Comp.pressureRatio(T.SeqRelief * ln.WZ, ln) >= this.Air.PP) { u2.Active = true; u2.WC = T.SeqRelief * ln.WZ; }
      }
      this.Units[0].Ecv = 1; this.Units[0].Active = true;
      sb[0] = 1; sb[1] = u2.Ecv;
      return sb;
    }
    for (let i = 0; i < n; i++) { this.Units[i].Ecv = 1; this.Units[i].Active = true; sb[i] = 1; }
    return sb;
  }
  exhaust(rpm: number, thr: number, dt: number, fuelCut: boolean) {
    const n = this.Units.length, sh = this.shares(rpm, thr, dt);
    const afr = this.Hooks.afr(min(this.MapPa / T.PAtm, 1), rpm);
    let wEx = this.WAir * (1 + (fuelCut ? 0 : 1 / afr)), t03 = this.T03;
    if (this.AntiLag && thr < 0.2 && !fuelCut) { wEx = max(wEx, this.WBypass * (1 + 1 / T.AfrWOT)); t03 = max(t03, 1250); }
    this.WEx = wEx;
    this.P04 = T.PAtm + this.Spec.DpDownK * wEx * wEx;
    let pulse = 1;
    if (this.Spec.TwinScroll) pulse = 1 + T.TwinScrollGain * max(1 - rpm / max(this.RpmRed, 1), 0);
    if (this.Layout === 'sequential' && n === 2) {
      let aTot = 0;
      for (let i = 0; i < n; i++) { const u = this.Units[i], s = sh[i]; aTot += s * u.Turb.AEff + u.XWG * u.AWG * (s > 0.5 ? 1 : 0); }
      const p03 = Turbine.inletPressure(wEx, t03, this.P04, aTot);
      for (let i = 0; i < n; i++) {
        const u = this.Units[i], s = sh[i];
        u.WT = (wEx * s * u.Turb.AEff) / aTot;
        u.WWGF = (wEx * (u.XWG * u.AWG * (s > 0.5 ? 1 : 0))) / aTot;
        u.P03 = p03;
        u.PT = u.Turb.power(u.WT, t03, p03, this.P04, u.Omega, pulse);
      }
      return;
    }
    const per = wEx / n;
    for (const u of this.Units) {
      const aTot = u.Turb.AEff + u.XWG * u.AWG;
      u.P03 = Turbine.inletPressure(per, t03, this.P04, aTot);
      u.WT = (per * u.Turb.AEff) / aTot;
      u.WWGF = per - u.WT;
      u.PT = u.Turb.power(u.WT, t03, u.P03, this.P04, u.Omega, pulse);
    }
  }
  wastegate(thr: number, dt: number) {
    const target = T.PAtm + this.BoostBar * 1e5 * min(max(thr, 0), 1);
    const e = (this.Air.PP - target) / 1e5;
    const rate = (this.Air.PP - (this.pPrev ?? this.Air.PP)) / 1e5 / max(dt, 1e-4);
    this.pPrev = this.Air.PP;
    for (const u of this.Units) {
      if (e > -0.15) u.WgInt = min(max(u.WgInt + T.WgKI * e * dt, 0), 1);
      let cmd = T.WgKP * e + u.WgInt + T.WgKD * max(rate, 0);
      const over = u.Omega / max(this.OmegaMax, 1) - 1;
      if (over > 0) cmd = max(cmd, T.WgOverspeed * over);
      cmd = min(max(cmd, 0), 1);
      u.XWG += (cmd - u.XWG) * min(dt / T.TauWG, 1);
    }
  }
  step(dt: number, rpm: number, thr: number, fuelCut = false, mguhW = 0) {
    this.Stepped++;
    const n = Math.max(truncInt(Math.ceil(dt / 0.02)), 1), h = dt / n;
    for (let k = 0; k < n; k++) this.frame(h, rpm, thr, fuelCut, mguhW);
  }
  frame(dt: number, rpm: number, thr: number, fuelCut: boolean, mguhW: number) {
    const pP = this.Air.PP;
    const [wAir, mapPa, tMan] = this.Hooks.engineFlow(rpm, thr, pP);
    this.WAir = wAir; this.MapPa = mapPa; this.TP = tMan;
    this.KThr = wAir / max(pP, 1);
    this.P01 = this.inletPressure(rpm);
    this.T03 = fuelCut ? max(tMan, T.TAmb) + 150 : this.Hooks.exhaustTemp(rpm, min(mapPa / T.PAtm, 1), pP / T.PAtm);
    if (this.AntiLag) {
      const [wWot] = this.Hooks.engineFlow(rpm, 1, T.PAtm + this.BoostBar * 1e5);
      this.WBypass = thr < 0.2 && rpm > 0.35 * this.RpmRed && !fuelCut ? 0.35 * wWot : 0;
    } else this.WBypass = 0;
    this.exhaust(rpm, thr, dt, fuelCut);
    this.wastegate(thr, dt);
    for (const u of this.Units) {
      if (!u.Active) u.Table = null;
      else if (!u.Table || Math.abs(u.Omega - u.TableOmega) > 0.005 * u.TableOmega || u.Table.Ln.P01 !== this.P01) {
        u.Table = u.Comp.table(u.U2, this.P01, T.TAmb);
        u.TableOmega = u.Omega;
      }
    }
    const pcs = this.Air.run(this.Units, dt, this.KThr, mapPa, tMan, this.P01, this.WBypass);
    for (let j = 0; j < this.Units.length; j++) {
      const u = this.Units[j];
      if (u.Active) u.PC = pcs[j];
      else {
        const ln = u.Comp.line(u.U2, this.P01, T.TAmb);
        u.WC = T.SeqRelief * ln.WZ;
        u.PC = u.Comp.power(u.WC, ln);
      }
      const pFr = u.CFric * u.Omega * u.Omega;
      const pNet = u.PT - u.PC - pFr + (j === 0 ? mguhW : 0);
      u.Omega = max(u.Omega + (dt * pNet) / (u.J * max(u.Omega, 500)), 50);
    }
  }
  follow(boostBarGauge: number, rpm: number, thr: number, dt: number) {
    this.Stepped++;
    const pP = T.PAtm + max(boostBarGauge, -0.7) * 1e5;
    this.Air.PP = pP;
    const [wAir, mapPa, tMan] = this.Hooks.engineFlow(rpm, thr, pP);
    this.WAir = wAir; this.MapPa = mapPa; this.TP = tMan; this.KThr = wAir / max(pP, 1);
    let nAct = 0;
    for (const u of this.Units) nAct += u.Active ? 1 : 0;
    if (nAct === 0) nAct = 1;
    for (const u of this.Units) {
      if (!u.Active) continue;
      const w = wAir / nAct;
      u.WC = w;
      let lo = 300, hi = 1.5 * this.OmegaMax;
      for (let k = 0; k < 30; k++) {
        const mid = 0.5 * (lo + hi), ln = u.Comp.line(mid * u.Comp.D2 * 0.5, T.PAtm, T.TAmb);
        if (T.PAtm * u.Comp.pressureRatio(max(w, ln.WZ), ln) < pP) lo = mid; else hi = mid;
      }
      u.Omega += (0.5 * (lo + hi) - u.Omega) * min(dt / 0.15, 1);
      u.Table = u.Comp.table(u.U2, T.PAtm, T.TAmb);
      u.TableOmega = u.Omega;
    }
  }
}

class TwinUnit implements DuctUnit {
  Comp: Compressor; LC: number; Table: CompressorTable | null; Active: boolean; WC: number;
  constructor(u: TurboUnit) { this.Comp = u.Comp; this.LC = u.LC; this.Table = u.Table; this.Active = u.Active; this.WC = u.WC; }
}
/** A second charge-air integration at the audio rate (the BOV and surge flutter), synced to the system when quiet. */
export class Twin {
  readonly Air: ChargeAir; Units: TwinUnit[]; Busy = 0; readonly Record: ChargeAirRecord;
  constructor(readonly Ts: TurboSystem) {
    this.Air = new ChargeAir(Ts.Air.VP, Ts.Air.BovCda, Ts.Air.BovMode);
    this.Units = Ts.Units.map((u) => new TwinUnit(u));
    this.Record = new ChargeAirRecord(Ts.Units.length, 66);
    this.sync();
  }
  sync() {
    this.Air.PP = this.Ts.Air.PP; this.Air.XBov = this.Ts.Air.XBov; this.Air.WBov = this.Ts.Air.WBov;
    const n = Math.min(this.Units.length, this.Ts.Units.length);
    for (let i = 0; i < n; i++) { const p = this.Units[i], u = this.Ts.Units[i]; p.Table = u.Table; p.Active = u.Active; p.WC = u.WC; }
  }
  quiet() {
    if (this.Ts.Air.XBov > 0.005 || this.Air.XBov > 0.005) return false;
    if (Math.abs(this.Air.PP - this.Ts.Air.PP) > 0.03e5) return false;
    const n = Math.min(this.Units.length, this.Ts.Units.length);
    for (let i = 0; i < n; i++) {
      const p = this.Units[i], u = this.Ts.Units[i], tab = u.Table;
      if (!u.Active || !tab) continue;
      if (u.WC < 1.6 * tab.Ln.WZ || p.WC < 1.6 * tab.Ln.WZ) return false;
    }
    return true;
  }
  run(dt: number, nSub: number) {
    if (this.Units.length !== this.Ts.Units.length) this.Units = this.Ts.Units.map((u) => new TwinUnit(u));
    this.Air.BovMode = this.Ts.Air.BovMode; this.Air.BovCda = this.Ts.Air.BovCda;
    this.Record.reset(this.Units.length, Math.max(nSub, 1) + 2);
    if (this.quiet()) {
      this.sync();
      this.Busy = Math.max(this.Busy - 1, 0);
      this.Record.fill(this.Units, this.Air.PP, this.Air.WBov, nSub);
      return;
    }
    this.Busy = 8;
    const n = Math.min(this.Units.length, this.Ts.Units.length);
    for (let i = 0; i < n; i++) { const p = this.Units[i], u = this.Ts.Units[i]; p.Table = u.Table; p.Active = u.Active; if (!u.Active) p.WC = u.WC; }
    const ts = this.Ts;
    this.Air.run(this.Units, dt, ts.KThr, ts.MapPa, ts.TP, ts.P01, ts.WBypass, dt / Math.max(nSub, 1), this.Record);
  }
}

// ---------------------------------------------------------------- the engine's breathing (TurboHooks)
const T_AMB_CHARGE = 300, ETA_COMP = 0.7;
export class EngineBreathing implements TurboHooks {
  coolantC = 88; icSoak = 0;
  private ve: Table2D; private idleArea: number; private vd: number; private diesel: boolean; private intercoolerEff: number;
  private wotArea: number; private turbo: boolean;
  constructor(private engine: EnginePreset, tables: EngineTables, spec: TurboSpec) {
    this.ve = tables.veTable; this.idleArea = tables.mapIdleArea; this.vd = spec.Vd; this.diesel = spec.Diesel;
    this.intercoolerEff = spec.IntercoolerEff; this.wotArea = spec.MapWotArea; this.turbo = engine.Induction === 'turbo';
  }
  private solve(t: number, rpm: number, v: number, wot = 1) { return MapModel.solveMapFraction(t, rpm, this.engine.RedlineRpm, v, this.idleArea, wot); }
  mapAt(rpm: number, t: number, boostPa: number, fed: boolean | null) {
    const m0 = this.solve(t, rpm, VE_NOM), veAct = this.ve.eval(rpm, m0);
    const w = min(max((rpm - this.engine.IdleRpm * 1.5) / 2500, 0), 1);
    const v = VE_NOM + (veAct - VE_NOM) * w, frac = this.solve(t, rpm, v);
    if (fed === true || (fed === null && boostPa > 0)) return (frac / max(this.solve(1, rpm, v), 0.25)) * (P_ATM + boostPa);
    return frac * this.itbWotGain(rpm, v) * P_ATM;
  }
  itbWotGain(rpm: number, v: number) {
    if (this.wotArea <= 1) return 1;
    return this.solve(1, rpm, v, this.wotArea) / max(this.solve(1, rpm, v), 1e-3);
  }
  chargeTemp(mapf: number) {
    const pr = max(mapf, 1);
    const t2 = T_AMB_CHARGE * (1 + (Math.pow(pr, (GAMMA_AIR - 1) / GAMMA_AIR) - 1) / ETA_COMP);
    let eps = min(max(this.intercoolerEff, 0), 0.95);
    eps *= 1 - 0.22 * min(max(mapf - 1, 0), 1.6);
    eps *= 1 - 0.12 * min(max(this.icSoak, 0), 1);
    return t2 - eps * (t2 - T_AMB_CHARGE);
  }
  airFromMap(rpm: number, mapPa: number, pUp: number): [number, number, number, number] {
    const mapf = mapPa / P_ATM, v = this.ve.eval(rpm, mapf);
    const pr = this.turbo ? max(max(pUp / P_ATM, mapf), 1) : max(mapf, 1);
    const tMan = this.chargeTemp(pr);
    const w = (mapPa / (287 * tMan)) * this.vd * (max(rpm, 0) / 120) * max(v, 0);
    return [w, mapPa, tMan, v];
  }
  wotMapf(rpm: number) {
    const b = Math.trunc(truncInt(max(rpm, 1)) / 25);
    return max(this.mapAt(b * 25 + 12.5, 1, 0, null) / P_ATM, 0.05);
  }
  chargeRel(mapf: number, rpm: number) { return min(max(mapf / this.wotMapf(rpm), 0), 1); }
  engineFlow(rpm: number, thr: number, pP: number): [number, number, number] {
    const fr = this.mapAt(max(rpm, 1), thr, 0, true) / P_ATM;
    const [w, mapPa, tMan] = this.airFromMap(rpm, fr * pP, pP);
    return [w, mapPa, tMan];
  }
  afr(load: number, rpm: number) {
    if (this.diesel) return 25;
    return 14.7 - 2.2 * min(max((this.chargeRel(load, rpm) - 0.5) / 0.5, 0), 1);
  }
  exhaustTemp(rpm: number, load: number, pr: number) {
    const e = this.engine, cr = min(max(e.Cylinders[0].CompressionRatio, 6), 24);
    const l = min(max(this.chargeRel(load, rpm), 0), 1), rpmFrac = min(rpm / max(e.RedlineRpm, 1), 1);
    const g1 = PHYS_GAMMA - 1, tCharge = this.chargeTemp(max(pr, 1));
    const tPeak = tCharge * Math.pow(cr, g1) + COMB_DT * (0.333 + 0.667 * l);
    const tEvo = tPeak / Math.pow(0.85 * cr, g1), tc = this.coolantC + 273.15;
    return min(max(tc + (tEvo - tc) * (0.6 + 0.4 * rpmFrac), 300), 1500);
  }
  updateHeatSoak(dt: number, boost: number, boostBar: number) {
    if (this.intercoolerEff <= 0.05) { this.icSoak = 0; return; }
    const bf = min(max(boost, 0) / max(boostBar, 0.1), 1);
    const [target, tau] = bf > 0.15 ? [bf, 22] : [0, 12];
    this.icSoak = min(max(this.icSoak + (target - this.icSoak) * min(dt / tau, 1), 0), 1);
  }
}
