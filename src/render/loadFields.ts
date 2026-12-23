import type { FieldData, Lamp } from './fields';
import { fetchBin } from '../city/cityQuery';
/** The baked fields of public/city (docs/ARCHITECTURE.md). */
export async function loadFieldData(): Promise<FieldData> {
  const get = (f: string) => fetch('/city/' + f).then((r) => { if (!r.ok) throw new Error(`${f}: ${r.status}`); return r; });
  const [json, ground, roofs, lamps, vis] = await Promise.all([get('city.json').then((r) => r.json()), fetchBin('/city/ground.r16.gz'), fetchBin('/city/roofs.r16.gz'), get('lamps.json').then((r) => r.json() as Promise<Lamp[]>),
    get('skyvis.png').then((r) => r.blob()).then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))]);
  for (const l of lamps) if (l.k === 'street') { const old = l.g < 0.8; l.r = 1; l.g = old ? 0.86 : 0.94; l.b = old ? 0.68 : 0.88; }   // Salt Lake City's street lamps are white LED, the globes on the pavement a little warmer (night drive footage)
  const F = json.fields;
  return { x0: F.x0, z0: F.z0, w1: F.w1, h1: F.h1, w2: F.w2, h2: F.h2, ground: new Uint16Array(ground), roofs: new Uint16Array(roofs), vis, lamps };
}
