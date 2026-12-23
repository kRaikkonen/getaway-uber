// From the rally game's procedural ambience: the filters, the rain bed, the wind round the car, tyres on the road. Control-rate blocks of 64 samples.

export class DspRandom {
  private s: number;
  constructor(seed: number) {
    let s = (Math.imul(seed >>> 0, 2654435761) + 0x6D2B79F5) >>> 0;
    if (s === 0) s = 0x9E3779B9;
    this.s = s;
    for (let i = 0; i < 8; i++) this.nextUInt();
  }
  nextUInt() {
    let x = this.s;
    x ^= x << 13; x >>>= 0;
    x ^= x >>> 17;
    x ^= x << 5; x >>>= 0;
    this.s = x;
    return x;
  }
  bipolar() { return (this.nextUInt() | 0) * (1 / 2147483648); }
  unit() { return (this.nextUInt() >>> 8) * (1 / 16777216); }
  unitOpen() { return ((this.nextUInt() >>> 8) + 1) * (1 / 16777216); }
  logRange(lo: number, hi: number) { return lo * Math.exp(this.unit() * Math.log(hi / lo)); }
}

export const NOISE_SIZE = 8192, NOISE_MASK = NOISE_SIZE - 1;
export const NOISE = (() => { const r = new DspRandom(0xC0FFEE), t = new Float32Array(NOISE_SIZE); for (let i = 0; i < NOISE_SIZE; i++) t[i] = r.bipolar(); return t; })();

export class VoicePool {
  private active: Int32Array; private free: Int32Array;
  activeCount = 0; private freeCount: number;
  constructor(size: number) {
    this.active = new Int32Array(size); this.free = new Int32Array(size);
    for (let i = 0; i < size; i++) this.free[i] = size - 1 - i;
    this.freeCount = size;
  }
  at(a: number) { return this.active[a]; }
  allocate() { if (this.freeCount === 0) return -1; const k = this.free[--this.freeCount]; this.active[this.activeCount++] = k; return k; }
  releaseAt(a: number) { const k = this.active[a]; this.active[a] = this.active[--this.activeCount]; this.free[this.freeCount++] = k; }
}

export const CONTROL_BLOCK = 64, TWO_PI = 6.28318530718, UNIFORM_RMS = 0.57735;
export const clamp01 = (x: number) => x < 0 ? 0 : (x > 1 ? 1 : x);
export const clamp = (x: number, lo: number, hi: number) => x < lo ? lo : (x > hi ? hi : x);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smoothStep = (e0: number, e1: number, x: number) => { const t = clamp01((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t); };
export function fastSin01(phase: number) {
  const t = 1 - 2 * phase;
  const y = 4 * t - 4 * t * (t < 0 ? -t : t);
  return 0.225 * (y * (y < 0 ? -y : y) - y) + y;
}
export const smoothingCoefficient = (tc: number, rate: number) => (tc <= 0 || rate <= 0) ? 1 : 1 - Math.exp(-1 / (tc * rate));
export function softClip(x: number) {
  const T = 0.8, R = 0.2;
  const a = x < 0 ? -x : x;
  if (a <= T) return x;
  const e = a - T, y = T + R * e / (R + e);
  return x < 0 ? -y : y;
}
export const finite = (x: number) => Number.isFinite(x) ? x : 0;
export function bandNoiseNorm(centreHz: number, q: number, sr: number) {
  const enbw = 1.5708 * centreHz / Math.max(q, 0.05);
  return 1 / Math.sqrt(clamp(enbw / (0.5 * sr), 1e-5, 1));
}

export class Svf {
  private a1 = 0; private a2 = 0; private a3 = 0; private k = 1; private ic1 = 0; private ic2 = 0;
  set(cutoffHz: number, q: number, sr: number) {
    const fc = clamp(cutoffHz, 5, 0.45 * sr), g = Math.tan(Math.PI * fc / sr);
    this.k = 1 / Math.max(q, 0.05);
    this.a1 = 1 / (1 + g * (g + this.k)); this.a2 = g * this.a1; this.a3 = g * this.a2;
  }
  reset() { this.ic1 = this.ic2 = 0; }
  low(x: number) {
    const v3 = x - this.ic2, v1 = this.a1 * this.ic1 + this.a2 * v3, v2 = this.ic2 + this.a2 * this.ic1 + this.a3 * v3;
    this.ic1 = 2 * v1 - this.ic1; this.ic2 = 2 * v2 - this.ic2; return v2;
  }
  bandNorm(x: number) {
    const v3 = x - this.ic2, v1 = this.a1 * this.ic1 + this.a2 * v3, v2 = this.ic2 + this.a2 * this.ic1 + this.a3 * v3;
    this.ic1 = 2 * v1 - this.ic1; this.ic2 = 2 * v2 - this.ic2; return this.k * v1;
  }
  high(x: number) {
    const v3 = x - this.ic2, v1 = this.a1 * this.ic1 + this.a2 * v3, v2 = this.ic2 + this.a2 * this.ic1 + this.a3 * v3;
    this.ic1 = 2 * v1 - this.ic1; this.ic2 = 2 * v2 - this.ic2; return x - this.k * v1 - v2;
  }
}
export class PinkFilter {
  private b0 = 0; private b1 = 0; private b2 = 0;
  next(w: number) {
    this.b0 = 0.99765 * this.b0 + w * 0.0990460;
    this.b1 = 0.96300 * this.b1 + w * 0.2965164;
    this.b2 = 0.57000 * this.b2 + w * 1.0526913;
    return (this.b0 + this.b1 + this.b2 + w * 0.1848) * 0.55;
  }
}
export class ValueNoise {
  private prev = 0; private nxt = 0; private t = 0; private step = 0;
  advance(rng: DspRandom, rateHz: number, dt: number) {
    if (this.step <= 0) this.step = 1;
    this.t += rateHz * dt * this.step;
    if (this.t >= 1) {
      this.t -= Math.floor(this.t);
      this.prev = this.nxt; this.nxt = rng.bipolar();
      this.step = 0.7 + 0.6 * rng.unit();
    }
    const s = this.t * this.t * (3 - 2 * this.t);
    return this.prev + (this.nxt - this.prev) * s;
  }
}
export class GainRamp {
  value = 0; private delta = 0;
  target(target: number, maxPerBlock: number, n: number) {
    let d = target - this.value;
    if (d > maxPerBlock) d = maxPerBlock; else if (d < -maxPerBlock) d = -maxPerBlock;
    this.delta = d / n;
  }
  next() { this.value += this.delta; return this.value; }
  jump(v: number) { this.value = v; this.delta = 0; }
}
export class DcBlocker {
  private x1 = 0; private y1 = 0; private r = 0;
  init(sr: number) { this.r = 1 - TWO_PI * 5 / sr; }
  next(x: number) { const y = x - this.x1 + this.r * this.y1; this.x1 = x; this.y1 = y; return y; }
}
export class SoftLimiter {
  private attack: number; private release: number; private env = 0;
  l = 0; r = 0;
  constructor(sr: number, private threshold: number) {
    this.attack = smoothingCoefficient(0.001, sr); this.release = smoothingCoefficient(0.2, sr);
  }
  /** stereo: reads and writes this.l / this.r */
  processStereo() {
    const a = Math.abs(this.l), b = Math.abs(this.r), p = a > b ? a : b;
    this.env += (p - this.env) * (p > this.env ? this.attack : this.release);
    const g = this.env > this.threshold ? this.threshold / this.env : 1;
    this.l = softClip(this.l * g); this.r = softClip(this.r * g);
  }
  process(x: number) {
    const a = Math.abs(x);
    this.env += (a - this.env) * (a > this.env ? this.attack : this.release);
    const g = this.env > this.threshold ? this.threshold / this.env : 1;
    return softClip(x * g);
  }
}

// ------------------------------------------------------------------ RainBed
export class RainBed {
  static readonly MaxDrops = 32;
  intensity = 0; roof = 0; muffle = 0; private _gain = 1;
  private controlDt: number; private kSmooth: number; private rng: DspRandom;
  private sIntensity = 0; private sRoof = 0; private sMuffle = 0; private sGain = 0;
  private pinkL = new PinkFilter(); private pinkR = new PinkFilter(); private pinkLow = new PinkFilter();
  private hpL = new Svf(); private hpR = new Svf(); private lpL = new Svf(); private lpR = new Svf(); private rumble = new Svf();
  private muffL = new Svf(); private muffR = new Svf(); private roofLow = new Svf(); private roofMid = new Svf(); private roofTick = new Svf();
  private gWash = new GainRamp(); private gRumble = new GainRamp(); private gOut = new GainRamp(); private gusts = new ValueNoise();
  private dropRate = 0; private dropCountdown = 1; private dropGain = 0; private roofRate = 0; private roofCountdown = 1; private roofGain = 0; private ctrl = 0;
  private pool = new VoicePool(RainBed.MaxDrops);
  private start = new Int32Array(32); private life = new Int32Array(32);
  private phase = new Float32Array(32); private inc = new Float32Array(32); private env = new Float32Array(32); private decay = new Float32Array(32);
  private panL = new Float32Array(32); private panR = new Float32Array(32);
  private bufL = new Float32Array(CONTROL_BLOCK); private bufR = new Float32Array(CONTROL_BLOCK); private bufRoof = new Float32Array(CONTROL_BLOCK);
  constructor(private sr: number, seed: number) {
    this.controlDt = CONTROL_BLOCK / sr;
    this.kSmooth = smoothingCoefficient(0.4, sr / CONTROL_BLOCK);
    this.rng = new DspRandom(seed);
    this.hpL.set(500, 0.7, sr); this.hpR.set(540, 0.7, sr); this.lpL.set(9000, 0.7, sr); this.lpR.set(8600, 0.7, sr);
    this.rumble.set(180, 0.7, sr); this.roofLow.set(330, 4, sr); this.roofMid.set(1100, 6, sr); this.roofTick.set(3500, 0.8, sr);
    this.muffL.set(16000, 0.7, sr); this.muffR.set(16000, 0.7, sr);
  }
  setParams(intensity01: number, roof01: number, muffle01: number) {
    this.intensity = clamp01(finite(intensity01)); this.roof = clamp01(finite(roof01)); this.muffle = clamp01(finite(muffle01));
  }
  get gain() { return this._gain; }
  set gain(v: number) { this._gain = clamp(finite(v), 0, 4); }
  private control() {
    const sr = this.sr;
    this.sIntensity += (this.intensity - this.sIntensity) * this.kSmooth;
    this.sRoof += (this.roof - this.sRoof) * this.kSmooth;
    this.sMuffle += (this.muffle - this.sMuffle) * this.kSmooth;
    this.sGain += (this._gain - this.sGain) * this.kSmooth;
    const it = this.sIntensity, g = this.gusts.advance(this.rng, 0.3, this.controlDt);
    const level = Math.pow(it, 0.7) * (1 + 0.15 * g);
    const maxStep = 0.02, n = CONTROL_BLOCK;
    this.gWash.target(0.05 * level, maxStep, n);
    this.gRumble.target(0.03 * it * it, maxStep, n);
    this.gOut.target(this.sGain * (1 - 0.55 * this.sMuffle), maxStep, n);
    const cut = 16000 * Math.pow(1500 / 16000, this.sMuffle);
    this.muffL.set(cut, 0.7, sr); this.muffR.set(cut * 1.05, 0.7, sr);
    this.dropRate = it > 0.001 ? (150 + 2400 * Math.pow(it, 1.2)) * (1 + 0.3 * g) : 0;
    this.dropGain = 0.09;
    this.roofRate = this.sRoof > 0.01 && it > 0.001 ? (90 + 900 * it) * (1 + 0.3 * g) * this.sRoof : 0;
    this.roofGain = 3 * this.sGain;
  }
  private spawnDrop(off: number) {
    const k = this.pool.allocate();
    if (k < 0) return;
    const rng = this.rng, f0 = rng.logRange(1400, 6000), d = 0.13 * f0 + 0.0072 * Math.pow(f0, 1.5);
    const u = rng.unit(), p = rng.unit();
    this.phase[k] = 0; this.inc[k] = f0 / this.sr;
    this.env[k] = (0.15 + 0.85 * u * u * u) * this.dropGain;
    this.decay[k] = Math.exp(-d / this.sr);
    this.life[k] = Math.trunc(4.6 / d * this.sr) + 1;
    this.panL[k] = Math.sqrt(1 - p); this.panR[k] = Math.sqrt(p);
    this.start[k] = off;
  }
  render(left: Float32Array, right: Float32Array, count: number) {
    let i = 0;
    const pool = this.pool, rng = this.rng;
    while (i < count) {
      if (this.ctrl <= 0) { this.control(); this.ctrl = CONTROL_BLOCK; }
      const n = Math.min(this.ctrl, count - i);
      if (this.sGain <= 1e-5 || (this.sIntensity <= 1e-4 && pool.activeCount === 0)) {
        left.fill(0, i, i + n); right.fill(0, i, i + n);
        this.gWash.jump(0); this.gRumble.jump(0); this.gOut.jump(0);
        this.ctrl -= n; i += n; continue;
      }
      const bl = this.bufL, br = this.bufR, bro = this.bufRoof;
      bl.fill(0, 0, n); br.fill(0, 0, n); bro.fill(0, 0, n);
      if (this.dropRate > 0.5) {
        const per = this.dropRate / this.sr;
        let pos = this.dropCountdown / per;
        while (pos < n) { this.spawnDrop(Math.max(0, Math.trunc(pos))); pos += -Math.log(rng.unitOpen()) / per; }
        this.dropCountdown = (pos - n) * per;
      }
      for (let a = 0; a < pool.activeCount;) {
        const k = pool.at(a), s0 = this.start[k];
        this.start[k] = 0;
        const len = Math.min(n - s0, this.life[k]);
        let ph = this.phase[k], e = this.env[k];
        const dph = this.inc[k], dk = this.decay[k], pl = this.panL[k], pr = this.panR[k];
        for (let j = s0; j < s0 + len; j++) {
          ph += dph; if (ph >= 1) ph -= 1;
          const x = fastSin01(ph) * e; e *= dk;
          bl[j] += x * pl; br[j] += x * pr;
        }
        this.phase[k] = ph; this.env[k] = e; this.life[k] -= len;
        if (this.life[k] <= 0) pool.releaseAt(a); else a++;
      }
      if (this.roofRate > 0.5) {
        const per = this.roofRate / this.sr;
        let pos = this.roofCountdown / per;
        while (pos < n) {
          const j = Math.max(0, Math.trunc(pos)), u = rng.unit();
          bro[j] += (0.2 + 0.8 * u * u) * this.roofGain * (rng.bipolar() < 0 ? -1 : 1);
          pos += -Math.log(rng.unitOpen()) / per;
        }
        this.roofCountdown = (pos - n) * per;
      }
      for (let j = 0; j < n; j++) {
        const gw = this.gWash.next(), gr = this.gRumble.next(), go = this.gOut.next();
        const wl = this.pinkL.next(rng.bipolar()), wr = this.pinkR.next(rng.bipolar());
        const low = this.rumble.low(this.pinkLow.next(rng.bipolar())) * gr;
        let l = this.lpL.low(this.hpL.high(wl)) * gw + bl[j] + low;
        let r = this.lpR.low(this.hpR.high(wr)) * gw + br[j] + low;
        l = this.muffL.low(l) * go; r = this.muffR.low(r) * go;
        const imp = bro[j];
        const drum = this.roofLow.bandNorm(imp) * 2.5 + this.roofMid.bandNorm(imp) * 0.7 + this.roofTick.bandNorm(imp) * 0.02;
        left[i + j] = finite(l + drum); right[i + j] = finite(r + drum);
      }
      this.ctrl -= n; i += n;
    }
  }
}


// ------------------------------------------------------------------ AeroWind
export class AeroWind {
  airSpeed = 0; proximity = 0.5; private _gain = 1;
  private controlDt: number; private kSmooth: number; private rng: DspRandom;
  private sSpeed = 0; private sProx = 0; private sGain = 0;
  private buffetA = new ValueNoise(); private buffetB = new ValueNoise(); private drift = new ValueNoise();
  private roar = new Svf(); private rush = new Svf(); private hiss = new Svf(); private pressure = new Svf(); private pink = new PinkFilter();
  private gRoar = new GainRamp(); private gRush = new GainRamp(); private gHiss = new GainRamp(); private gPressure = new GainRamp(); private ctrl = 0;
  constructor(private sr: number, seed: number) {
    this.controlDt = CONTROL_BLOCK / sr;
    this.kSmooth = smoothingCoefficient(0.08, sr / CONTROL_BLOCK);
    this.rng = new DspRandom(seed);
    this.pressure.set(45, 0.7, sr);
  }
  setParams(airSpeedMs: number, proximity01: number) { this.airSpeed = clamp(finite(airSpeedMs), 0, 120); this.proximity = clamp01(finite(proximity01)); }
  get gain() { return this._gain; }
  set gain(v: number) { this._gain = clamp(finite(v), 0, 4); }
  static level(v: number) { const x = v / 45, x2 = x * x; return 0.16 * x2 / (1 + 0.8 * x2); }
  private control() {
    const sr = this.sr, rng = this.rng, dt = this.controlDt;
    this.sSpeed += (this.airSpeed - this.sSpeed) * this.kSmooth;
    this.sProx += (this.proximity - this.sProx) * this.kSmooth;
    this.sGain += (this._gain - this.sGain) * this.kSmooth;
    const v = this.sSpeed, x = v / 45;
    const amp = AeroWind.level(v) * this.sGain * lerp(0.75, 1.3, this.sProx);
    const roarHz = 150 + 22 * v, rushHz = (400 + 35 * v) * (1 + 0.05 * this.drift.advance(rng, 0.3, dt)), hissHz = 4000 + 60 * v;
    this.roar.set(roarHz, 0.6, sr); this.rush.set(rushHz, 0.9, sr); this.hiss.set(hissHz, 0.7, sr);
    const depth = (0.1 + 0.22 * Math.min(x, 1.2)) * lerp(0.6, 1.2, this.sProx);
    const buffet = 1 + depth * (this.buffetA.advance(rng, 5.5, dt) + 0.5 * this.buffetB.advance(rng, 11, dt));
    const wRoar = 1, wRush = 0.7, wHiss = 0.35 * Math.min(x * x * x * 3, 1.5) * lerp(0.6, 1.2, this.sProx);
    const norm = amp / Math.sqrt(wRoar * wRoar + wRush * wRush + wHiss * wHiss);
    const nRoar = 1.25, nRush = bandNoiseNorm(rushHz, 0.9, sr) / UNIFORM_RMS, nHiss = bandNoiseNorm(hissHz, 0.7, sr) / UNIFORM_RMS;
    const ms = 0.05, N = CONTROL_BLOCK;
    this.gRoar.target(norm * wRoar * nRoar * buffet, ms, N);
    this.gRush.target(norm * wRush * nRush * buffet, ms, N);
    this.gHiss.target(norm * wHiss * nHiss * (0.5 + 0.5 * buffet), ms, N);
    this.gPressure.target(amp * 0.5 * this.sProx * this.sProx * Math.min(x * 1.5, 1) * buffet, ms, N);
  }
  render(mono: Float32Array, count: number) {
    const rng = this.rng;
    for (let i = 0; i < count; i++) {
      if (this.ctrl <= 0) { this.control(); this.ctrl = CONTROL_BLOCK; }
      this.ctrl--;
      const w = rng.bipolar(), p = this.pink.next(w);
      let y = this.gRoar.next() * this.roar.low(p) + this.gRush.next() * this.rush.bandNorm(w) + this.gHiss.next() * this.hiss.bandNorm(w);
      y += this.gPressure.next() * this.pressure.low(p);
      mono[i] = y;
    }
  }
}

// ------------------------------------------------------------------ TyreNoise
export class TyreNoise {
  static readonly MaxGrains = 32; static readonly TyreRadius = 0.33; static readonly MaxGrainRate = 1500;
  speed = 0; wAsphalt = 0; wGravel = 0; wDirt = 0; wTerrain = 0; squeal = 0; loose = 0; winter = 0; private _gain = 1;
  private landingSerial = 0; private landingStrength = 0; private landingSeen = 0;
  private controlDt: number; private kSmooth: number; private kSqueal: number; private rng: DspRandom;
  private sSpeed = 0; private sA = 0; private sG = 0; private sD = 0; private sT = 0; private sSqueal = 0; private sLoose = 0; private sWinter = 0; private sGain = 0;
  private pink = new PinkFilter();
  private roar = new Svf(); private tread = new Svf(); private rumble = new Svf(); private spray = new Svf(); private squealBand = new Svf(); private thumpNoise = new Svf();
  private gRoar = new GainRamp(); private gTread = new GainRamp(); private gRumble = new GainRamp(); private gSpray = new GainRamp(); private gSquealTone = new GainRamp(); private gSquealNoise = new GainRamp();
  private sprayAm = new ValueNoise(); private squealDrift = new ValueNoise(); private squealVib = new ValueNoise(); private squealChatter = new ValueNoise();
  private treadPhase = 0; private treadInc = 0; private treadDepth = 0; private squealPhase = 0; private squealInc = 0;
  private pool = new VoicePool(TyreNoise.MaxGrains);
  private gc = new Float32Array(32); private gs = new Float32Array(32); private gcr = new Float32Array(32); private gsr = new Float32Array(32);
  private gNoise = new Float32Array(32); private gNoiseDecay = new Float32Array(32);
  private gLife = new Int32Array(32); private gStart = new Int32Array(32); private gNoisePos = new Int32Array(32);
  private grainCountdown = 1; private rateGravel = 0; private rateDirt = 0; private rateTerrain = 0; private rateAsphalt = 0;
  private thumpPhase = 0; private thumpFreq = 0; private thumpEnv = 0; private thumpDecay = 0; private thumpAmp = 0; private thumpNoiseEnv = 0; private thumpNoiseDecay = 0;
  private thumpAttack = 0; private thumpNoisePos = 0; private ctrl = 0;
  constructor(private sr: number, seed: number) {
    this.controlDt = CONTROL_BLOCK / sr;
    const cr = sr / CONTROL_BLOCK;
    this.kSmooth = smoothingCoefficient(0.05, cr); this.kSqueal = smoothingCoefficient(0.04, cr);
    this.rng = new DspRandom(seed);
    this.thumpNoise.set(180, 0.7, sr);
  }
  get activeGrains() { return this.pool.activeCount; }
  setParams(speedMs: number, asphalt: number, gravel: number, dirt: number, terrain: number, squeal01: number, loose01: number, winter01: number) {
    this.speed = clamp(Math.abs(finite(speedMs)), 0, 100);
    this.wAsphalt = clamp01(finite(asphalt)); this.wGravel = clamp01(finite(gravel)); this.wDirt = clamp01(finite(dirt)); this.wTerrain = clamp01(finite(terrain));
    this.squeal = clamp01(finite(squeal01)); this.loose = clamp01(finite(loose01)); this.winter = clamp01(finite(winter01));
  }
  get gain() { return this._gain; }
  set gain(v: number) { this._gain = clamp(finite(v), 0, 4); }
  triggerLanding(strength01: number) {
    const s = clamp01(finite(strength01));
    if (s <= 0) return;
    if (s > this.landingStrength) this.landingStrength = s;
    this.landingSerial++;
  }
  private control() {
    const sr = this.sr, rng = this.rng, dt = this.controlDt, ks = this.kSmooth;
    this.sSpeed += (this.speed - this.sSpeed) * ks;
    this.sA += (this.wAsphalt - this.sA) * ks; this.sG += (this.wGravel - this.sG) * ks; this.sD += (this.wDirt - this.sD) * ks; this.sT += (this.wTerrain - this.sT) * ks;
    this.sSqueal += (this.squeal - this.sSqueal) * this.kSqueal; this.sLoose += (this.loose - this.sLoose) * this.kSqueal;
    this.sWinter += (this.winter - this.sWinter) * ks; this.sGain += (this._gain - this.sGain) * ks;
    if (this.landingSerial !== this.landingSeen) { this.landingSeen = this.landingSerial; this.startThump(this.landingStrength); this.landingStrength = 0; }
    const v = this.sSpeed, roll = clamp01(v / 1.5), vn = v / 30, ms = 0.05, n = CONTROL_BLOCK;
    const vp = Math.exp(1.4 * Math.log(Math.max(vn, 1e-4)));
    this.roar.set(250 + 14 * v, 0.7, sr);
    const treadHz = 1200 + 20 * v;
    this.tread.set(treadHz, 1, sr);
    const asphaltAmp = 0.055 * vp / (1 + 0.3 * vp) * this.sA * this.sGain;
    this.gRoar.target(asphaltAmp * 1.9, ms, n);
    this.gTread.target(asphaltAmp * 0.3 * bandNoiseNorm(treadHz, 1, sr) / UNIFORM_RMS, ms, n);
    this.treadInc = v / (TWO_PI * TyreNoise.TyreRadius) / sr;
    this.treadDepth = 0.05;
    const looseWeight = this.sG + 0.8 * this.sD + 0.5 * this.sT, snowSoft = 1 - 0.4 * this.sWinter;
    const rumbleHz = (300 + 10 * v) * (1 - 0.3 * this.sWinter);
    this.rumble.set(rumbleHz, 0.7, sr);
    const rv = Math.min(vn * 1.2, 1.3);
    const rumbleAmp = 0.03 * rv * Math.sqrt(Math.sqrt(rv)) * looseWeight * snowSoft * this.sGain;
    this.gRumble.target(rumbleAmp * bandNoiseNorm(rumbleHz, 0.7, sr) * 0.55, ms, n);
    const looseSlip = this.sLoose * Math.min(1, looseWeight * 1.5), sprayHz = 3500 * (1 - 0.3 * this.sWinter);
    this.spray.set(sprayHz, 0.6, sr);
    const am = 0.6 + 0.4 * this.sprayAm.advance(rng, 20, dt);
    this.gSpray.target(0.035 * looseSlip * Math.min(1, v / 8 + 0.3) * am * snowSoft * this.sGain * bandNoiseNorm(sprayHz, 0.6, sr) / UNIFORM_RMS, ms, n);
    this.rateGravel = this.sG * (90 * v + 1800 * this.sLoose) * roll;
    this.rateDirt = this.sD * (40 * v + 900 * this.sLoose) * roll;
    this.rateTerrain = this.sT * (30 * v + 600 * this.sLoose) * roll;
    this.rateAsphalt = this.sA * 1.5 * v * roll;
    const drift = this.squealDrift.advance(rng, 0.35, dt), vib = this.squealVib.advance(rng, 8, dt), chatter = this.squealChatter.advance(rng, 18, dt);
    const f0 = (780 + 260 * this.sSqueal + 4 * Math.min(v, 40)) * (1 + 0.06 * drift + 0.022 * vib);
    this.squealInc = f0 / sr;
    this.squealBand.set(f0, 8, sr);
    const sq = this.sSqueal * this.sA * clamp01(v / 2) * this.sGain * (1 + 0.35 * chatter);
    this.gSquealTone.target(0.05 * sq, ms, n);
    this.gSquealNoise.target(0.04 * sq * bandNoiseNorm(f0, 8, sr) / UNIFORM_RMS, ms, n);
  }
  private startThump(strength: number) {
    const amp = 0.35 * strength * (0.7 + 0.3 * strength) * this.sGain;
    if (this.thumpEnv * this.thumpAmp > amp) return;
    const sr = this.sr;
    this.thumpAmp = amp; this.thumpEnv = 1; this.thumpAttack = Math.trunc(0.003 * sr);
    this.thumpFreq = 90 + 10 * this.rng.bipolar();
    this.thumpDecay = Math.exp(-1 / (0.11 * sr));
    this.thumpNoiseEnv = 1; this.thumpNoiseDecay = Math.exp(-1 / (0.035 * sr));
    this.thumpNoisePos = this.rng.nextUInt() & NOISE_MASK;
  }
  private spawnGrain(off: number) {
    const total = this.rateGravel + this.rateDirt + this.rateTerrain + this.rateAsphalt;
    if (total <= 0) return;
    const slot = this.pool.allocate();
    if (slot < 0) return;
    const rng = this.rng, sr = this.sr, pick = rng.unit() * total, u = rng.unit(), heavy = 0.12 + 0.88 * u * u * u;
    let freq: number, tau: number, amp: number, noiseMix: number, noiseTau: number, loosePick = true;
    if (pick < this.rateGravel) { freq = rng.logRange(900, 5500); tau = 0.0006 + 0.0019 * rng.unit(); amp = 0.09; noiseMix = 0.6; noiseTau = 0.0004; }
    else if (pick < this.rateGravel + this.rateDirt) { freq = rng.logRange(350, 1800); tau = 0.001 + 0.003 * rng.unit(); amp = 0.07; noiseMix = 0.4; noiseTau = 0.0006; }
    else if (pick < this.rateGravel + this.rateDirt + this.rateTerrain) { freq = rng.logRange(250, 1200); tau = 0.002 + 0.003 * rng.unit(); amp = 0.035; noiseMix = 0.9; noiseTau = 0.0015; }
    else { freq = rng.logRange(1500, 6000); tau = 0.0005 + 0.001 * rng.unit(); amp = 0.05; noiseMix = 0.5; noiseTau = 0.0003; loosePick = false; }
    const snow = loosePick ? this.sWinter : 0;
    freq *= 1 - 0.3 * snow; tau *= 1 + 0.3 * snow; amp *= (1 - 0.3 * snow) * heavy * this.sGain;
    if (total > TyreNoise.MaxGrainRate) amp *= Math.sqrt(total / TyreNoise.MaxGrainRate);
    const w = TWO_PI * Math.min(freq, 0.45 * sr) / sr, r = Math.exp(-1 / (tau * sr)), phase = rng.unit() * TWO_PI;
    this.gc[slot] = amp * Math.cos(phase); this.gs[slot] = amp * Math.sin(phase);
    this.gcr[slot] = r * Math.cos(w); this.gsr[slot] = r * Math.sin(w);
    this.gNoise[slot] = amp * noiseMix * 1.7; this.gNoiseDecay[slot] = Math.exp(-1 / (noiseTau * sr));
    this.gNoisePos[slot] = rng.nextUInt() & NOISE_MASK;
    this.gLife[slot] = Math.trunc(4.6 * tau * sr) + 1; this.gStart[slot] = off;
  }
  render(mono: Float32Array, count: number) {
    let i = 0;
    while (i < count) {
      if (this.ctrl <= 0) { this.control(); this.ctrl = CONTROL_BLOCK; }
      const n = Math.min(this.ctrl, count - i);
      this.renderContinuous(mono, i, n);
      this.renderGrains(mono, i, n);
      if (this.thumpEnv > 1e-4) this.renderThump(mono, i, n);
      this.ctrl -= n; i += n;
    }
  }
  private renderContinuous(mono: Float32Array, start: number, n: number) {
    const squealOn = this.gSquealTone.value > 1e-6 || this.gSquealNoise.value > 1e-6 || this.squeal > 0 || this.sSqueal > 1e-4;
    const rng = this.rng;
    for (let j = 0; j < n; j++) {
      const w = rng.bipolar(), p = this.pink.next(w);
      this.treadPhase += this.treadInc; if (this.treadPhase >= 1) this.treadPhase -= 1;
      const treadMod = 1 + this.treadDepth * fastSin01(this.treadPhase);
      let y = this.gRoar.next() * this.roar.bandNorm(p) * treadMod + this.gTread.next() * this.tread.bandNorm(w);
      y += this.gRumble.next() * this.rumble.bandNorm(p) + this.gSpray.next() * this.spray.bandNorm(w);
      const tone = this.gSquealTone.next(), sqn = this.gSquealNoise.next();
      if (squealOn) {
        this.squealPhase += this.squealInc; if (this.squealPhase >= 1) this.squealPhase -= 1;
        let p2 = this.squealPhase * 2; p2 -= Math.trunc(p2);
        let p3 = this.squealPhase * 3; p3 -= Math.trunc(p3);
        y += tone * (fastSin01(this.squealPhase) + 0.45 * fastSin01(p2) + 0.2 * fastSin01(p3));
        y += sqn * this.squealBand.bandNorm(w);
      }
      mono[start + j] = y;
    }
  }
  private renderGrains(mono: Float32Array, start: number, n: number) {
    let totalRate = this.rateGravel + this.rateDirt + this.rateTerrain + this.rateAsphalt;
    if (totalRate > TyreNoise.MaxGrainRate) totalRate = TyreNoise.MaxGrainRate;
    if (totalRate > 0.01) {
      const per = totalRate / this.sr;
      let pos = this.grainCountdown / per;
      while (pos < n) { this.spawnGrain(Math.max(0, Math.trunc(pos))); pos += -Math.log(this.rng.unitOpen()) / per; }
      this.grainCountdown = (pos - n) * per;
    }
    const pool = this.pool;
    for (let a = 0; a < pool.activeCount;) {
      const k = pool.at(a), s0 = this.gStart[k];
      this.gStart[k] = 0;
      const len = Math.min(n - s0, this.gLife[k]);
      let c = this.gc[k], s = this.gs[k], ne = this.gNoise[k], np = this.gNoisePos[k];
      const cr = this.gcr[k], sr = this.gsr[k], nd = this.gNoiseDecay[k], o = start + s0;
      for (let j = 0; j < len; j++) {
        const c2 = c * cr - s * sr; s = c * sr + s * cr; c = c2;
        mono[o + j] += s + ne * NOISE[np & NOISE_MASK]; np++; ne *= nd;
      }
      this.gc[k] = c; this.gs[k] = s; this.gNoise[k] = ne; this.gNoisePos[k] = np & NOISE_MASK; this.gLife[k] -= len;
      if (this.gLife[k] <= 0) pool.releaseAt(a); else a++;
    }
  }
  private renderThump(mono: Float32Array, start: number, n: number) {
    const attackLen = 0.003 * this.sr;
    for (let j = 0; j < n; j++) {
      let att = 1;
      if (this.thumpAttack > 0) { this.thumpAttack--; att = 1 - this.thumpAttack / attackLen; }
      this.thumpFreq += (42 - this.thumpFreq) * 0.0006;
      this.thumpPhase += this.thumpFreq / this.sr; if (this.thumpPhase >= 1) this.thumpPhase -= 1;
      const body = fastSin01(this.thumpPhase) * this.thumpEnv;
      const knock = this.thumpNoise.low(NOISE[this.thumpNoisePos & NOISE_MASK]) * this.thumpNoiseEnv * 4;
      this.thumpNoisePos++;
      mono[start + j] += this.thumpAmp * att * (body + knock);
      this.thumpEnv *= this.thumpDecay; this.thumpNoiseEnv *= this.thumpNoiseDecay;
    }
    this.thumpNoisePos &= NOISE_MASK;
  }
}
