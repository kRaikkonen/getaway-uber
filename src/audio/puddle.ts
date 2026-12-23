// A wheel into a puddle, from the rally game (audio/ambience/dsp.ts): painted once into short sounds here (oneshots.ts).
import { CONTROL_BLOCK, NOISE, NOISE_MASK, SoftLimiter, Svf, TWO_PI, ValueNoise, VoicePool, clamp, clamp01, fastSin01, finite, smoothStep, type DspRandom } from './dsp.ts';

// ------------------------------------------------------------------ PuddleSplash
interface SplashVoice {
  age: number; s: number; gl: number; gr: number; inside: number; glass: number; len: number;
  whump: number; pos: number; pos2: number; body: Svf; sheet: Svf; wash: Svf; muffle: Svf; muffleR: Svf; smack: Svf; am: ValueNoise; next: number;
}
/** A wheel runs into a puddle (not in the Unity game): the dull slap of the tread on the water, the sheet it throws up - a hiss
 *  that falls to a wash as the sheet comes apart - and the drops that come down after it. Inside the car it comes through the
 *  floor and the doors, dull; what lands on the windscreen does so with a smack of its own and a patter. */
export class PuddleSplash {
  static readonly Voices = 5; static readonly Grains = 48;
  private v: SplashVoice[] = []; 
  private gc = new Float32Array(48); private gs = new Float32Array(48); private gcr = new Float32Array(48); private gsr = new Float32Array(48);
  private gl = new Float32Array(48); private gr = new Float32Array(48); private life = new Int32Array(48); private start = new Int32Array(48);
  private pool = new VoicePool(PuddleSplash.Grains); private limiter: SoftLimiter;
  constructor(private sr: number, private rng: DspRandom) { this.limiter = new SoftLimiter(sr, 0.6); }
  get active() { return this.v.length > 0 || this.pool.activeCount > 0; }
  /** strength 0 .. 1; pan -1 .. 1; inside: heard from in the car (0 .. 1); glass: how much of it hits the windscreen (0 .. 1). */
  trigger(strength: number, pan: number, inside: number, glass: number) {
    const s = clamp01(finite(strength));
    if (s <= 0.02) return;
    if (this.v.length >= PuddleSplash.Voices) { let k = 0; for (let i = 1; i < this.v.length; i++) if (this.v[i].age > this.v[k].age) k = i; this.v.splice(k, 1); }
    const a = (clamp(finite(pan), -1, 1) + 1) * 0.25 * Math.PI, seed = this.rng.nextUInt();
    this.v.push({ age: 0, s, gl: Math.cos(a) * 1.41, gr: Math.sin(a) * 1.41, inside: clamp01(inside), glass: clamp01(glass), len: 0.5 + 0.7 * s, whump: 0, pos: seed & NOISE_MASK, pos2: (seed >>> 13) & NOISE_MASK,
      body: new Svf(), sheet: new Svf(), wash: new Svf(), muffle: new Svf(), muffleR: new Svf(), smack: new Svf(), am: new ValueNoise(), next: 0.05 });
  }
  private drop(v: SplashVoice, off: number, onGlass: boolean) {
    const k = this.pool.allocate();
    if (k < 0) return;
    const rng = this.rng, sr = this.sr, f = onGlass ? rng.logRange(420, 2100) : rng.logRange(900, 5200), tau = onGlass ? 0.0016 + 0.0024 * rng.unit() : 0.0009 + 0.0028 * rng.unit(), u = rng.unit();
    const amp = (onGlass ? 0.13 * v.glass : 0.07 * v.s * (1 - 0.8 * v.inside)) * (0.15 + 0.85 * u * u), w = TWO_PI * Math.min(f, 0.45 * sr) / sr, r = Math.exp(-1 / (tau * sr)), side = clamp01(0.5 + 0.35 * rng.bipolar());
    this.gc[k] = amp; this.gs[k] = 0; this.gcr[k] = r * Math.cos(w); this.gsr[k] = r * Math.sin(w);
    this.gl[k] = v.gl * (1.4 - 0.8 * side); this.gr[k] = v.gr * (0.6 + 0.8 * side); this.life[k] = Math.trunc(5 * tau * sr) + 1; this.start[k] = off;
  }
  /** Adds to both channels. */
  render(L: Float32Array, R: Float32Array, count: number) {
    if (!this.active) return;
    const sr = this.sr, dt = 1 / sr, rng = this.rng;
    for (let i0 = 0; i0 < count; i0 += CONTROL_BLOCK) {
      const n = Math.min(CONTROL_BLOCK, count - i0);
      for (let q = this.v.length - 1; q >= 0; q--) {
        const v = this.v[q], t = v.age, S = v.s;
        if (t > v.len + 0.35) { this.v.splice(q, 1); continue; }
        // the sheet's hiss falls as it breaks up; a big one is duller and longer
        const fall = Math.exp(-t / (0.07 + 0.06 * S));
        v.body.set(190 + 90 * fall, 0.8, sr); v.sheet.set(700 + (6800 - 1800 * S) * fall, 0.6, sr); v.wash.set(1250 - 350 * S, 0.5, sr); v.smack.set(620 + 500 * fall, 0.8, sr);
        const dull = 16000 * Math.exp(-3.1 * v.inside); v.muffle.set(dull, 0.7, sr); v.muffleR.set(dull, 0.7, sr);
        const am = 0.72 + 0.28 * v.am.advance(rng, 42, n * dt), out = 1 - 0.35 * v.inside;
        const tauSheet = 0.055 + 0.1 * S, tauWash = 0.1 + 0.2 * S;
        for (let j = 0; j < n; j++) {
          const a = t + j * dt, w = NOISE[v.pos & NOISE_MASK], w2 = NOISE[v.pos2 & NOISE_MASK]; v.pos++; v.pos2++;
          v.whump += (44 + 38 * Math.exp(-a / 0.03)) * dt; if (v.whump >= 1) v.whump -= 1;
          const on = a < 0.004 ? a / 0.004 : 1, up = a < 0.014 ? a / 0.014 : 1, later = a < 0.07 ? a / 0.07 : 1;
          const slap = S * on * (0.3 * fastSin01(v.whump) * Math.exp(-a / 0.06) + 0.42 * v.body.bandNorm(w) * Math.exp(-a / 0.04));
          const sheet = Math.pow(S, 0.8) * up * am * 0.4 * v.sheet.low(w2) * Math.exp(-a / tauSheet), wash = S * later * am * 0.2 * v.wash.bandNorm(w) * Math.exp(-Math.max(0, a - 0.07) / tauWash);
          const y = v.muffle.low((slap + sheet + wash) * out);
          const hit = v.glass > 0 ? v.glass * on * 0.5 * v.smack.bandNorm(w2) * Math.exp(-a / 0.022) : 0;
          L[i0 + j] += y * v.gl + hit * (0.5 + 0.5 * v.gl); R[i0 + j] += y * v.gr + hit * (0.5 + 0.5 * v.gr);
        }
        // the drops that come down: most after a tenth of a second, then fewer and fewer
        const env = smoothStep(0.03, 0.13, t) * Math.exp(-Math.max(0, t - 0.13) / (0.12 + 0.16 * S)), rate = 420 * S * env, patter = v.glass > 0 ? 260 * v.glass * Math.exp(-t / 0.11) : 0;
        for (let k = 0; k < 3; k++) { if (rng.unit() < rate * n * dt / 3) this.drop(v, i0 + Math.trunc(rng.unit() * n), false); if (rng.unit() < patter * n * dt / 3) this.drop(v, i0 + Math.trunc(rng.unit() * n), true); }
        v.pos &= NOISE_MASK; v.pos2 &= NOISE_MASK; v.age += n * dt;
      }
    }
    const pool = this.pool;
    for (let a = 0; a < pool.activeCount;) {
      const k = pool.at(a), s0 = this.start[k], len = Math.min(count - s0, this.life[k]); this.start[k] = 0;
      let c = this.gc[k], s = this.gs[k];
      const cr = this.gcr[k], si = this.gsr[k], gl = this.gl[k], gr = this.gr[k];
      for (let j = 0; j < len; j++) { const c2 = c * cr - s * si; s = c * si + s * cr; c = c2; L[s0 + j] += s * gl; R[s0 + j] += s * gr; }
      this.gc[k] = c; this.gs[k] = s; this.life[k] -= len;
      if (this.life[k] <= 0) pool.releaseAt(a); else a++;
    }
  }
}

// ------------------------------------------------------------------ mixes
