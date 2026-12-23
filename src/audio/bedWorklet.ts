import { BedMix } from './bed.ts';
declare const sampleRate: number; declare function registerProcessor(name: string, ctor: unknown): void; declare class AudioWorkletProcessor { readonly port: MessagePort; constructor(); }
class Bed extends AudioWorkletProcessor {
  private mix = new BedMix(sampleRate);
  constructor() { super(); this.port.onmessage = (e: MessageEvent<Float32Array>) => this.mix.p.set(e.data); }
  process(_i: Float32Array[][], o: Float32Array[][]) { const c = o[0]; this.mix.render(c[0], c[1] ?? c[0], c[0].length); return true; }
}
registerProcessor('bed', Bed);
