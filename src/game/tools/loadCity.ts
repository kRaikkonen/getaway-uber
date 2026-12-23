// @ts-nocheck  (Node types are not installed)
// The city for Node: the mock, or the real one from public/city once it is there.
import fs from 'node:fs'; import zlib from 'node:zlib';
import type { CityQuery } from '../../core/types.ts';
import { MockCity } from '../mockCity.ts';

const root = new URL('../../../', import.meta.url);
export const realCityReady = () => fs.existsSync(new URL('docs/city_ready.txt', root));
export async function loadCity(kind: string): Promise<CityQuery> {
  if (kind !== 'real') return new MockCity(); const m: any = await import(new URL('src/city/cityQuery.ts', root).href), raw = zlib.gunzipSync(fs.readFileSync(new URL('public/city/city.bin', root)));
  return new m.CityData(JSON.parse(fs.readFileSync(new URL('public/city/city.json', root), 'utf8')), raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength));
}
