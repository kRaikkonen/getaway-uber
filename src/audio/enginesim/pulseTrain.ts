// PulseTrain: the source of the engine note, one blowdown pulse per exhaust valve opening at each cylinder's firing
// phase (a hard blowdown edge plus a soft displacement body), with per-cylinder scatter and cycle-to-cycle jitter.

import { OnePole, PortableRNG, smax, smin } from './foundation';
import { VoicingSetup, voicingParam } from './data';

class RunnerDelay {
  private buf: Float64Array; private wp = 0;
  constructor(maxDelay: number) { this.buf = new Float64Array(Math.max(maxDelay, 4) + 4); }
  process(x: Float64Array, n: number, delay: number, dst: Float64Array) {
    const buf = this.buf, N = buf.length, d = smin(smax(delay, 0), N - 3);
    for (let i = 0; i < n; i++) buf[(this.wp + i) % N] = x[i];
    for (let i = 0; i < n; i++) {
      const idx = this.wp + i - d, i0 = Math.floor(idx), fr = idx - i0;
      dst[i] = buf[((i0 % N) + N) % N] * (1 - fr) + buf[(((i0 + 1) % N) + N) % N] * fr;
    }
    this.wp = (this.wp + n) % N;
  }
}

export const VALVE_OPEN = 505, VALVE_CLOSE = 715;

export class PulseTrain {
  readonly jit: Float64Array; readonly tjit: Float64Array;
  private runners: RunnerDelay[]; private damp: OnePole[];
  audioCrank = 0; rub = 0;
  private pulse = new Float64Array(0);

  constructor(readonly setup: VoicingSetup, readonly sampleRate: number) {
    const n = setup.Offsets.length;
    this.jit = new Float64Array(n).fill(1);
    this.tjit = new Float64Array(n);
    let maxLen = 1;
    if (setup.RunnerLen.length > 0) maxLen = Math.max(...setup.RunnerLen);
    const maxDelay = Math.trunc((maxLen / 300) * sampleRate) + 512;
    this.runners = Array.from({ length: n }, () => new RunnerDelay(maxDelay));
    this.damp = setup.DampB && setup.DampA ? Array.from({ length: n }, (_, i) => OnePole.of(setup.DampB![i], setup.DampA![i])) : [];
  }

  renderInto(chans: Float64Array[], frames: number, rpm: number, degPerSample: number, load: number, soundSpeed: number,
             valve: number, cylScale: ArrayLike<number>, rng: PortableRNG) {
    const setup = this.setup, n = setup.Offsets.length;
    for (let c = 0; c < setup.Nchan; c++) chans[c].fill(0, 0, frames);
    if (!(degPerSample > 1e-12)) return;
    if (this.pulse.length !== frames) this.pulse = new Float64Array(frames);
    const pulse = this.pulse, jit = this.jit, tjit = this.tjit;
    const rt = rng.normal() * 1.5 * smax((smin(rpm, 18500) - 8500) / 9000, 0);
    const rp = this.rub;
    this.rub += (rt - this.rub) * 0.45;
    const wall = 1 + 1.2 * smin(smax((rpm - 8500) / 9000, 0), 1.1);
    for (let i = 0; i < n; i++) jit[i] += (1 + 0.12 * wall * (rng.uniform() - 0.5) - jit[i]) * smin(0.25 + 0.2 * (wall - 1), 0.42);
    for (let i = 0; i < n; i++) tjit[i] += ((rng.uniform() - 0.5) * (1.4 * wall) - tjit[i]) * 0.45;
    const spread = voicingParam(setup, 'cyl_spread', 0.5) * (1 + 1.4 * (1 - valve));
    const baseTau = voicingParam(setup, 'pulse_tau', 22) * (setup.StrokeRef / 0.083);
    const attackDeg = voicingParam(setup, 'attack_deg', 9);
    const cv = voicingParam(setup, 'cyl_voice', 1);
    const useVoice = !!setup.VoiceAmp && cv > 1e-3;
    const pk = setup.BdSharp, rubD = this.rub - rp, denom = Math.max(frames - 1, 1);
    for (let j = 0; j < n; j++) {
      const tauJ = baseTau * smax(1 + 0.95 * spread * setup.CylTau[j], 0.35);
      let ampJ = jit[j] * smax(1 + 0.55 * spread * setup.CylAmp[j], 0.1);
      let edgeJ = 1;
      if (useVoice) { ampJ *= 1 + (setup.VoiceAmp![j] - 1) * cv; edgeJ = 1 + (setup.VoiceEdge![j] - 1) * cv; }
      if (j < cylScale.length) ampJ *= cylScale[j];
      const riseDeg = smax((2 + 4 * (1 - load)) * degPerSample * edgeJ, 1e-4);
      const tauBlow = smax((0.3 * tauJ) / Math.pow(pk, 0.85), 2.5), tauDisp = tauJ * 1.5;
      const phase0 = this.audioCrank + setup.Offsets[j] + setup.HeaderOffset[j] + tjit[j];
      const kBlow = 0.78 + 0.22 * pk, kDisp = 0.7 * (1.22 - 0.22 * pk), lb = 0.7 + load;
      for (let i = 0; i < frames; i++) {
        pulse[i] = 0;
        let phi = (phase0 + degPerSample * i + (rp + (rubD * i) / denom)) % 720;
        if (phi < 0) phi += 720;
        if (!(phi >= VALVE_OPEN && phi <= VALVE_CLOSE)) continue;
        const d = phi - VALVE_OPEN, dd = smax(d, 0);
        const hard = smin(smax(d / riseDeg, 0), 1);
        const blow = lb * hard * Math.exp(-dd / tauBlow);
        let soft = smin(smax(d / attackDeg, 0), 1);
        soft = 0.5 - 0.5 * Math.cos(soft * Math.PI);
        const disp = soft * (1 - Math.exp(-dd / (0.5 * tauJ))) * Math.exp(-dd / tauDisp);
        const close = smin(smax((VALVE_CLOSE - phi) / 18, 0), 1);
        pulse[i] = (kBlow * blow + kDisp * disp) * close * ampJ;
      }
      if (useVoice && j < this.damp.length) this.damp[j].process(pulse, frames);
      const dSamp = Math.max(Math.trunc((setup.RunnerLen[j] / soundSpeed) * this.sampleRate), 1);
      this.runners[j].process(pulse, frames, dSamp, pulse);
      const ch = chans[setup.ChannelOf[j]];
      for (let i = 0; i < frames; i++) ch[i] += pulse[i];
    }
    this.audioCrank = (this.audioCrank + degPerSample * frames) % 720;
  }
}
