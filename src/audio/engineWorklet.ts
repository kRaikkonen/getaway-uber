// The player's engine: the rally game's physical simulation (enginesim/), rendered on the audio thread. The main thread posts the engine's data once,
// then rpm, throttle and speed. on = false (the garage, a menu) renders nothing.
import { presetFrom, voicingFrom, type Obj } from './enginesim/data';
import { EngineTables } from './enginesim/engine';
import { EngineVoice, TorqueTable, type VoiceInput } from './enginesim/synth';
declare const sampleRate: number; declare function registerProcessor(name: string, ctor: unknown): void; declare class AudioWorkletProcessor { readonly port: MessagePort; constructor(); }
type Msg = { type: 'init'; preset: Obj; tables: Obj; voicing: Obj; torque: Obj | null } | { type: 'input'; input: VoiceInput; on: boolean; pov: string };

class EngineSim extends AudioWorkletProcessor {
  private voice: EngineVoice | null = null; private buf = new Float32Array(128); private on = false; private tail = 0;
  constructor() {
    super();
    this.port.onmessage = (e: MessageEvent<Msg>) => {
      const m = e.data;
      if (m.type === 'init') { try { this.voice = new EngineVoice(presetFrom(m.preset), new EngineTables(m.tables), voicingFrom(m.voicing), m.torque ? new TorqueTable(m.torque) : null, sampleRate, 256, 1); this.port.postMessage('ready'); } catch (x) { this.port.postMessage(String(x)); } }
      else if (this.voice) { this.voice.pending = m.input; this.on = m.on; if (m.on) this.tail = 1; if (this.voice.synth.pov !== m.pov) this.voice.synth.pov = m.pov; }
    };
  }
  process(_i: Float32Array[][], o: Float32Array[][]) {
    const c = o[0], v = this.voice, n = c[0].length;
    if (!v || (!this.on && (this.tail -= n / sampleRate) <= 0)) { for (const x of c) x.fill(0); return true; }
    v.render(this.buf, 0, n); for (const x of c) x.set(this.buf); return true;
  }
}
registerProcessor('engine-sim', EngineSim);
