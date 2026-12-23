// The engine library's JSON (StreamingAssets/EngineSim: presets, engine_tables, engine_voicing, engine_torque) as the
// C# port's objects: snake_case keys become the C# PascalCase field names (idle_rpm -> IdleRpm), so the ported code
// reads like the C#. Absent optional fields stay undefined (the C#'s null).

export type Obj = Record<string, any>;

const pascal = (k: string) => k.split('_').map((p) => (p ? p[0].toUpperCase() + p.slice(1) : '')).join('');

/** Recursively renames the keys of plain objects (arrays and numbers pass through); `keep` keys keep their children's names. */
export function pascalize(o: any, keep: string[] = []): any {
  if (Array.isArray(o)) return o.map((v) => pascalize(v, keep));
  if (o === null || typeof o !== 'object') return o;
  const r: Obj = {};
  for (const [k, v] of Object.entries(o)) r[pascal(k)] = keep.includes(k) ? v : pascalize(v, keep);
  return r;
}

export interface VoicingSetup extends Obj {
  Offsets: number[]; CylTau: number[]; CylAmp: number[]; HeaderOffset: number[]; RunnerLen: number[]; ChannelOf: number[];
  Nchan: number; BdSharp: number; StrokeRef: number; Params: Record<string, number>;
  VoiceAmp?: number[]; VoiceEdge?: number[]; DampB?: number[][]; DampA?: number[][];
  BlkSeal?: number; BlkFc?: number; BlkF1?: number; BlkF2?: number; BlkQ?: number;
}
export const voicingParam = (v: VoicingSetup, name: string, fallback: number) => (v.Params && name in v.Params ? v.Params[name] : fallback);

export interface Cylinder { Bore: number; Stroke: number; RodLength: number; CompressionRatio: number; CycleOffsetDeg: number; BankAngleDeg: number }
export const pistonArea = (c: Cylinder) => Math.PI * (c.Bore / 2) * (c.Bore / 2);
export const displacement = (c: Cylinder) => pistonArea(c) * c.Stroke;
export const clearanceVolume = (c: Cylinder) => displacement(c) / (c.CompressionRatio - 1);

/** An engine preset (EnginePreset.cs): the JSON fields under their C# names, plus the derived ones. */
export type EnginePreset = Obj & { Name: string; Cylinders: Cylinder[]; IdleRpm: number; RedlineRpm: number };
export function presetFrom(json: Obj): EnginePreset {
  const e = pascalize(json) as EnginePreset;
  e.PodIntake = e.IntakeFilter === 'pod';
  e.PodPipeM = e.PodPipeM ?? 0;
  e.BovFlutter = e.BovFlutter ?? false;
  e.NumCylinders = e.Cylinders.length;
  e.TotalDisplacement = e.Cylinders.reduce((s: number, c: Cylinder) => s + displacement(c), 0);
  const idx = e.Cylinders.map((_: Cylinder, i: number) => i);
  idx.sort((a: number, b: number) => e.Cylinders[a].CycleOffsetDeg - e.Cylinders[b].CycleOffsetDeg || a - b);
  e.FiringOrder = idx.map((i: number) => i + 1);
  return e;
}
export function voicingFrom(json: Obj): VoicingSetup {
  return pascalize(json, ['params']) as VoicingSetup;
}
