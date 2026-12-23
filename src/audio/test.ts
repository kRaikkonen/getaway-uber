// Renders everything without a sound card and measures it: level, peak, silence, and how much of the time it takes. For dev/ui.html.
import { BedMix, P, SIREN_N } from './bed.ts';
import { ENGINE_KEYS, engineLib } from './audio.ts';
import { presetFrom, voicingFrom } from './enginesim/data';
import { EngineTables } from './enginesim/engine';
import { EngineVoice, TorqueTable } from './enginesim/synth';
import { MusicSynth, type Mood } from './music.ts';
import { SOUNDS, SR, paintSound, type SoundName } from './oneshots.ts';

const db = (x: number) => Math.round(200 * Math.log10(Math.max(x, 1e-6))) / 10;
export interface Row { name: string; rms: number; peak: number; sec: number; load: number; bad: string }
const row = (name: string, l: Float32Array, r: Float32Array, ms: number, rate: number): Row => { let s = 0, m = 0, nan = false; for (const c of [l, r]) for (const v of c) { if (!Number.isFinite(v)) nan = true; s += v * v; m = Math.max(m, Math.abs(v)); } const rms = Math.sqrt(s / (l.length * 2)); return { name, rms: db(rms), peak: db(m), sec: +(l.length / rate).toFixed(2), load: +(ms / (l.length / rate) / 10).toFixed(2), bad: nan ? 'NaN' : m < 0.003 ? 'silent' : m > 1 ? 'clips' : '' }; };
export const kept = new Map<string, { l: Float32Array; r: Float32Array; rate: number }>();
const RATE = 48000, SEC = 10;
function run(name: string, sec: number, f: (l: Float32Array, r: Float32Array, t: number) => void): Row { const n = Math.floor(sec * RATE / 128) * 128, L = new Float32Array(n), R = new Float32Array(n), t0 = performance.now(); for (let i = 0; i < n; i += 128) f(L.subarray(i, i + 128), R.subarray(i, i + 128), i / RATE); const ms = performance.now() - t0; kept.set(name, { l: L, r: R, rate: RATE }); return row(name, L, R, ms, RATE); }

/** load: per cent of one core of this machine. */
export async function audioTest(): Promise<Row[]> {
  const out: Row[] = [];
  for (const n of Object.keys(SOUNDS) as SoundName[]) { const t = performance.now(), s = paintSound(n); const ms = performance.now() - t; kept.set(n, { ...s, rate: SR }); out.push(row(n, s.l, s.r, ms, SR)); }
  const bed = (name: string, set: (p: Float32Array, t: number) => void) => { const b = new BedMix(RATE); out.push(run('bed ' + name, SEC, (l, r, t) => { b.p[P.gain] = 1; set(b.p, t); b.render(l, r, 128); })); };
  const drive = (p: Float32Array, v: number) => { p[P.speed] = p[P.air] = v; p[P.asphalt] = 1; p[P.city] = 1; };
  bed('city day', (p) => { p[P.city] = 1; }); bed('city night', (p) => { p[P.city] = p[P.night] = 1; }); bed('drive 120', (p) => drive(p, 33)); bed('drive 220', (p) => drive(p, 61));
  bed('squeal', (p, t) => { drive(p, 18); p[P.slip] = 0.5 + 0.5 * Math.sin(t * 1.3); }); bed('gravel slide', (p) => { drive(p, 20); p[P.asphalt] = 0; p[P.gravel] = 1; p[P.slip] = 0.7; }); bed('rain', (p) => { p[P.city] = p[P.night] = 1; p[P.rain] = 0.8; p[P.roof] = 0.22; });
  bed('siren far', (p) => { p.set([0.12, 0.5, 1, 0, 0.3], P.siren); }); bed('sirens near', (p, t) => { p[P.city] = 1; for (let i = 0; i < 4; i++) p.set([0.24, i / 2 - 0.75, 1 + 0.04 * Math.sin(t + i), i < 2 ? 1 : 0, 0.7], P.siren + i * SIREN_N); });
  bed('scrape', (p) => { drive(p, 25); p[P.scrape] = 0.8; }); bed('flat tyre', (p) => { drive(p, 20); p[P.flap] = 1; p[P.scrape] = 0.3; }); bed('nitro', (p, t) => { drive(p, 50); p[P.nitro] = t % 4 < 2.5 ? 1 : 0; });
  for (const m of ['garage', 'calm', 'chase', 'race', 'bust'] as Mood[]) { const s = new MusicSynth(RATE); s.mood = m; s.heat = 0.6; out.push(run('music ' + m, SEC * 2, (l, r) => s.render(l, r, 128))); }
  const lib = await engineLib();
  for (const [car, k] of Object.entries(ENGINE_KEYS)) {
    const d = lib[k] as any, e = new EngineVoice(presetFrom(d.preset), new EngineTables(d.tables), voicingFrom(d.voicing), d.torque ? new TorqueTable(d.torque) : null, RATE, 256, 1), red = d.preset.redline_rpm ?? 6500;
    out.push(run('engine ' + car, SEC, (l, r, t) => { const u = (t % 3.3) / 3.3; e.pending = { Rpm: 1500 + (red - 1700) * u, Throttle: u > 0.94 ? 0 : 1, SpeedMs: 10 + 9 * t, Gear: 1 + Math.floor(t / 3.3), Ignition: true, Shifting: u > 0.96 }; e.render(l, 0, 128); r.set(l); }));
  }
  return out;
}
/** 16-bit WAV of a rendered sound, base64, for looking at it outside. */
export function wav(name: string): string { const s = kept.get(name)!, n = s.l.length, b = new DataView(new ArrayBuffer(44 + n * 4)), w = (o: number, t: string) => [...t].forEach((c, i) => b.setUint8(o + i, c.charCodeAt(0))); w(0, 'RIFF'); b.setUint32(4, 36 + n * 4, true); w(8, 'WAVEfmt '); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, 2, true); b.setUint32(24, s.rate, true); b.setUint32(28, s.rate * 4, true); b.setUint16(32, 4, true); b.setUint16(34, 16, true); w(36, 'data'); b.setUint32(40, n * 4, true); for (let i = 0; i < n; i++) { b.setInt16(44 + i * 4, Math.max(-1, Math.min(1, s.l[i])) * 32767, true); b.setInt16(46 + i * 4, Math.max(-1, Math.min(1, s.r[i])) * 32767, true); } const u = new Uint8Array(b.buffer); let t = ''; for (let i = 0; i < u.length; i += 8192) t += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(t); }
