// The score, played by a small synth: one eight-bar loop in D minor at 104 beats a minute whose layers come and go. Calm driving is a pad, a deep
// bass and half a drum kit; a pursuit brings the sequencer and four on the floor; close to an arrest everything narrows to a heartbeat.
import { DspRandom, Svf, clamp01, fastSin01 } from './dsp.ts';

export type Mood = 'off' | 'garage' | 'calm' | 'chase' | 'bust' | 'race';
type Layer = 'pad' | 'sub' | 'arp' | 'kick' | 'hat' | 'snare' | 'bell' | 'stab' | 'drone';
const LAYERS: Layer[] = ['pad', 'sub', 'arp', 'kick', 'hat', 'snare', 'bell', 'stab', 'drone'];
const MIX: Record<Mood, number[]> = {
  //        pad  sub  arp  kick hat  snr  bell stab drone
  off:     [0, 0, 0, 0, 0, 0, 0, 0, 0],
  garage:  [0.9, 0.5, 0, 0, 0.16, 0, 0.9, 0, 0],
  calm:    [0.6, 0.8, 0.22, 0.6, 0.34, 0.3, 0.42, 0, 0],
  chase:   [0.3, 0.85, 1, 1, 0.75, 0.85, 0, 0.7, 0.12],
  race:    [0.2, 0.9, 1, 1, 0.9, 1, 0.2, 0.9, 0],
  bust:    [0, 0.4, 0.3, 0.8, 0.2, 0, 0, 0, 1],
};
const hz = (m: number) => 440 * Math.pow(2, (m - 69) / 12);
/** Per bar: bass note and the four voices of the pad (MIDI). Dm9, B flat maj7, Gm9, Asus4 to A. */
const BARS: [number, number[]][] = [[38, [53, 57, 60, 64]], [38, [53, 57, 60, 64]], [34, [53, 57, 58, 62]], [34, [50, 57, 58, 65]], [31, [53, 57, 58, 62]], [31, [50, 55, 58, 65]], [33, [52, 57, 62, 64]], [33, [52, 57, 61, 64]]];
const ARP = [0, 0, 12, 0, 0, 7, 12, 0, 0, 15, 0, 12, 0, 0, 10, 12], ACC = [1, 0.4, 0.75, 0.35, 0.9, 0.5, 0.7, 0.4, 1, 0.75, 0.4, 0.7, 0.85, 0.4, 0.75, 0.55];
const BELLS = [69, 72, 74, 76, 77, 81, 84], STABS = [0, 3, 6, 11];
const BPM = 104;

/** A saw without the worst of its aliases. */
const saw = (p: number, d: number) => { let y = 2 * p - 1; if (p < d) { const t = p / d; y -= t + t - t * t - 1; } else if (p > 1 - d) { const t = (p - 1) / d; y -= t * t + t + t + 1; } return y; };

export class MusicSynth {
  mood: Mood = 'off'; /** 0..1: stars, speed */ heat = 0;
  private lv = new Float32Array(LAYERS.length); private rng = new DspRandom(1234); private step = -1; private left = 0; private stepLen: number; private bar = 0; private pump = 0;
  private padP = new Float32Array(8); private padF = new Float32Array(8); private padL = new Svf(); private padR = new Svf(); private lfo = 0;
  private subP = 0; private subF = 73; private subE = 0;
  private arpP = 0; private arpP2 = 0; private arpF = 73; private arpE = 0; private arpA = 0; private a1 = new Svf(); private a2 = new Svf();
  private kE = 0; private kP = 0; private kT = 1; private sE = 0; private sP = 0; private sF = new Svf(); private hE = 0; private hD = 0.999; private hF = new Svf();
  private bE = 0; private bP = 0; private bM = 0; private bF = 440; private bPan = 0;
  private stE = 0; private stP = new Float32Array(4); private stF = new Float32Array(4); private stL = new Svf(); private dP = [0, 0, 0]; private dF = new Svf(); private dG = 0;
  // ping-pong delay and a four-line reverb
  private dl: Float32Array; private dr: Float32Array; private dw = 0; private rv: Float32Array[]; private rw = [0, 0, 0, 0]; private rs = new Float32Array(4);
  constructor(readonly sr: number) {
    this.stepLen = Math.round(sr * 60 / BPM / 4); const d = this.stepLen * 3; this.dl = new Float32Array(d); this.dr = new Float32Array(d); this.rv = [1553, 1907, 2311, 2741].map((n) => new Float32Array(Math.round(n * sr / 44100)));
    this.sF.set(1750, 0.8, sr); this.hF.set(8200, 0.8, sr); for (let i = 0; i < 8; i++) this.padP[i] = this.rng.unit(); this.chord();
  }
  private chord() { const [b, v] = BARS[this.bar]; for (let i = 0; i < 4; i++) { this.padF[i * 2] = hz(v[i]) * 1.0032 / this.sr; this.padF[i * 2 + 1] = hz(v[i]) * 0.9971 / this.sr; this.stF[i] = hz(v[i] + 12) / this.sr; } this.subF = hz(b) / this.sr; this.arpF = hz(b + 12) / this.sr; }
  private tick() {
    const s = (this.step = (this.step + 1) % 16), hot = this.mood === 'chase' || this.mood === 'race', r = this.rng;
    if (s === 0) { this.bar = (this.bar + 1) % 8; this.chord(); }
    const kick = hot ? s % 4 === 0 || (this.bar % 4 === 3 && s === 14) : this.mood === 'bust' ? s === 0 || s === 3 || s === 8 || s === 11 : s === 0 || s === 10;
    if (kick) { this.kE = this.mood === 'bust' && (s === 3 || s === 11) ? 0.6 : 1; this.kP = 0; this.kT = 0; this.pump = 1; }
    if (hot ? s === 4 || s === 12 : s === 8) this.sE = 1; else if (hot && this.bar % 2 && s === 15) this.sE = 0.35;
    if (hot ? s % 2 === 0 || r.unit() < 0.35 : s % 4 === 2 || (s === 7 && r.unit() < 0.5)) { const open = hot && s % 8 === 6; this.hE = (s % 4 === 2 ? 1 : 0.55) * (0.8 + 0.2 * r.unit()); this.hD = Math.exp(-1 / ((open ? 0.09 : 0.022) * this.sr)); }
    if (this.mood === 'bust' ? s % 2 === 0 : true) { const b = hz(BARS[this.bar][0] + 12 + (this.mood === 'bust' ? 0 : ARP[(s + (this.bar % 2 ? 3 : 0)) % 16])); this.arpF = b / this.sr; this.arpE = 1; this.arpA = ACC[s]; }
    if (hot ? s % 4 === 2 : s === 0 || s === 10) this.subE = 1;
    if (r.unit() < (s % 4 === 0 ? 0.3 : 0.1) && s !== 0) { const c = BARS[this.bar][1]; let m = BELLS[(r.unit() * BELLS.length) | 0]; if (r.unit() < 0.6) m = c[(r.unit() * 4) | 0] + 12; this.bF = hz(m) / this.sr; this.bE = 0.6 + 0.4 * r.unit(); this.bP = this.bM = 0; this.bPan = r.bipolar() * 0.7; }
    if (hot && this.bar % 2 === 0 && STABS.includes(s)) this.stE = s === 0 ? 1 : 0.7;
  }
  render(L: Float32Array, R: Float32Array, n: number) {
    const sr = this.sr, to = MIX[this.mood], lv = this.lv, k = 1 - Math.exp(-n / sr / (this.mood === 'bust' ? 0.25 : 0.7)); let any = 0;
    for (let i = 0; i < lv.length; i++) { lv[i] += (to[i] - lv[i]) * k; any += lv[i]; }
    if (any < 0.004 && this.mood === 'off') { lv.fill(0); L.fill(0, 0, n); R.fill(0, 0, n); this.step = -1; this.left = 0; this.bar = 7; return; }
    const heat = clamp01(this.heat), [pad, sub, arp, kick, hat, snare, bell, stab, drone] = lv;
    this.lfo += n / sr * 0.07; this.lfo -= Math.floor(this.lfo); const w = fastSin01(this.lfo), pc = 520 + 300 * w; this.padL.set(pc, 0.8, sr); this.padR.set(pc * 1.12, 0.8, sr);
    const cut = 170 + 420 * heat; this.stL.set(700 + 1900 * this.stE + 900 * heat, 1.2, sr); this.dF.set(260 + 240 * heat, 1.4, sr);
    const kArp = Math.exp(-n / sr / 0.11), f1 = Math.min(6000, cut + (900 + 2400 * heat) * this.arpE * this.arpE * this.arpA); this.a1.set(f1, 1, sr); this.a2.set(f1, 2.4, sr); this.arpE *= kArp;
    const kd = Math.exp(-1 / (0.17 * sr)), sd = Math.exp(-1 / (0.095 * sr)), pd = Math.exp(-1 / (0.16 * sr)), bd = Math.exp(-1 / (0.5 * sr)), std = Math.exp(-1 / (0.13 * sr)), subd = Math.exp(-1 / ((this.mood === 'calm' || this.mood === 'garage' ? 0.9 : 0.2) * sr)), gate = this.step % 2 === 0 ? 1 : 0.3;
    for (let i = 0; i < n; i++) {
      if (this.left <= 0) { this.tick(); this.left = this.stepLen; } this.left--;
      this.pump *= pd; const duck = 1 - 0.62 * this.pump * Math.min(1, kick * 1.2); let l = 0, r = 0, send = 0, x = 0;
      if (pad > 0.004) { let a = 0, b = 0; for (let j = 0; j < 8; j++) { const f = this.padF[j]; let p = this.padP[j] + f; if (p >= 1) p -= 1; this.padP[j] = p; const y = saw(p, f); if (j & 1) b += y; else a += y; } a = this.padL.low(a) * pad * 0.05 * duck; b = this.padR.low(b) * pad * 0.05 * duck; l += a * 0.8 + b * 0.3; r += b * 0.8 + a * 0.3; send += (a + b) * 0.5; }
      if (sub > 0.004) { this.subE *= subd; this.subP += this.subF; if (this.subP >= 1) this.subP -= 1; x = fastSin01(this.subP) + 0.35 * fastSin01((this.subP * 2) % 1); x = Math.tanh(x * 1.6) * this.subE * sub * 0.2 * duck; l += x; r += x; }
      if (arp > 0.004) { const f = this.arpF; this.arpP += f; if (this.arpP >= 1) this.arpP -= 1; this.arpP2 += f * 1.006; if (this.arpP2 >= 1) this.arpP2 -= 1; x = Math.tanh(this.a2.low(this.a1.low(saw(this.arpP, f) + saw(this.arpP2, f))) * 1.3) * (0.35 + 0.65 * this.arpA) * arp * 0.17 * duck; l += x; r += x; send += x * 0.1; }
      if (this.kE > 1e-3) { this.kT += 1 / sr; this.kE *= kd; this.kP += (44 + 130 * Math.exp(-this.kT * 34)) / sr; if (this.kP >= 1) this.kP -= 1; x = Math.tanh(fastSin01(this.kP) * 1.8 * this.kE + (this.kT < 0.003 ? 0.3 : 0)) * kick * 0.34; l += x; r += x; }
      const nz = this.rng.bipolar();
      if (this.sE > 1e-3) { this.sE *= sd; this.sP += 186 / sr; if (this.sP >= 1) this.sP -= 1; x = (this.sF.bandNorm(nz) * 0.75 + fastSin01(this.sP) * this.sE * 0.5) * this.sE * snare * 0.2; l += x; r += x; send += x * 0.7; }
      if (this.hE > 1e-3) { this.hE *= this.hD; x = this.hF.high(nz) * this.hE * hat * 0.05; l += x * 0.75; r += x * 1.1; }
      let e = 0; if (this.bE > 1e-3) { this.bE *= bd; this.bP += this.bF; if (this.bP >= 1) this.bP -= 1; this.bM += this.bF * 3.007; if (this.bM >= 1) this.bM -= 1; let q = this.bP + fastSin01(this.bM) * 0.16 * this.bE; q -= Math.floor(q); e = fastSin01(q) * this.bE * bell * 0.06; l += e * (1 - this.bPan) * 0.6; r += e * (1 + this.bPan) * 0.6; send += e * 0.8; }
      if (this.stE > 1e-3) { this.stE *= std; x = 0; for (let j = 0; j < 4; j++) { const f = this.stF[j]; let p = this.stP[j] + f; if (p >= 1) p -= 1; this.stP[j] = p; x += saw(p, f); } x = this.stL.low(x) * this.stE * stab * 0.07; l += x; r += x; send += x * 0.9; e += x * 0.5; }
      if (drone > 0.004) { this.dG += (gate - this.dG) * 0.002; x = 0; for (let j = 0; j < 3; j++) { const f = (j === 0 ? 73.42 : j === 1 ? 77.78 : 110.3) / sr; let p = this.dP[j] + f; if (p >= 1) p -= 1; this.dP[j] = p; x += saw(p, f); } x = this.dF.low(x) * drone * 0.085 * (0.45 + 0.55 * this.dG); l += x; r += x * 0.9; send += x * 0.3; }
      // delay: dotted eighths, left then right
      const D = this.dw, a = this.dl[D], b = this.dr[D]; this.dl[D] = e + b * 0.42; this.dr[D] = a * 0.8; this.dw = (D + 1) % this.dl.length; l += a * 0.5; r += b * 0.5; send += (a + b) * 0.2;
      // reverb: four lines through a Hadamard matrix, the highs dying first
      const o = this.rs; for (let j = 0; j < 4; j++) { const v = this.rv[j][this.rw[j]]; o[j] += (v - o[j]) * 0.42; }
      const s0 = o[0] + o[1], s1 = o[0] - o[1], s2 = o[2] + o[3], s3 = o[2] - o[3], g = 0.43, u = send * 0.5;
      this.rv[0][this.rw[0]] = (s0 + s2) * g + u; this.rv[1][this.rw[1]] = (s1 + s3) * g + u; this.rv[2][this.rw[2]] = (s0 - s2) * g - u; this.rv[3][this.rw[3]] = (s1 - s3) * g + u;
      for (let j = 0; j < 4; j++) this.rw[j] = (this.rw[j] + 1) % this.rv[j].length;
      L[i] = l + (o[0] + o[2]) * 0.5; R[i] = r + (o[1] - o[3]) * 0.5;
    }
  }
}
