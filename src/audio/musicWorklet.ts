import { MusicSynth, type Mood } from './music.ts';
declare const sampleRate: number; declare function registerProcessor(name: string, ctor: unknown): void; declare class AudioWorkletProcessor { readonly port: MessagePort; constructor(); }
class Music extends AudioWorkletProcessor {
  private synth = new MusicSynth(sampleRate);
  constructor() { super(); this.port.onmessage = (e: MessageEvent<{ mood: Mood; heat: number }>) => { this.synth.mood = e.data.mood; this.synth.heat = e.data.heat; }; }
  process(_i: Float32Array[][], o: Float32Array[][]) { const c = o[0]; this.synth.render(c[0], c[1] ?? c[0], c[0].length); return true; }
}
registerProcessor('music', Music);
