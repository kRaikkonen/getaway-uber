// The cars' files, fetched before they are asked for. What has come is kept packed as it is (a car: 1 to 10 MB), the longest unused goes first;
// on the website the browser keeps the files as well, and never has to ask for them again (core/net.ts).
import { LITE } from '../core/quality';
import { come } from '../core/net';
import { unpackMeshes, type Mesh, type Pack } from './carDecode';

const ROOM = LITE ? 16e6 : 160e6, LINES = LITE ? 1 : 2;
const here = new Map<string, ArrayBuffer>(), coming = new Map<string, Promise<ArrayBuffer>>(); let held = 0;
function get(url: string, low: boolean): Promise<ArrayBuffer> {
  const b = here.get(url); if (b) { here.delete(url); here.set(url, b); return Promise.resolve(b); }
  let p = coming.get(url); if (p) return p;
  p = (async () => {
    try {
      const r = await fetch(url, { priority: low ? 'low' : 'high' } as RequestInit); if (!r.ok) throw new Error(`${url}: ${r.status}`); const a = await r.arrayBuffer();
      if (a.byteLength < ROOM / 2) { here.set(url, a); held += a.byteLength; for (const [k, v] of here) { if (held <= ROOM) break; if (k !== url) { here.delete(k); held -= v.byteLength; } } } return a;
    } finally { coming.delete(url); }
  })();
  coming.set(url, p); return p;
}
let urgent = 0, open = 0, queue: string[] = [];
/** A file that is needed now. Nothing new is fetched ahead until it is there. */
export async function file(url: string): Promise<ArrayBuffer> { urgent++; try { return await get(url, false); } finally { urgent--; pump(); } }
/** Files that may be needed soon, the likeliest first; replaces what was asked before. */
export function ahead(urls: string[]): void { queue = urls.filter((u) => !coming.has(u)); for (const u of [...queue].reverse()) { const b = here.get(u); if (b) { here.delete(u); here.set(u, b); } } queue = queue.filter((u) => !here.has(u)); pump(); }
function pump() { while (!urgent && open < LINES && queue.length) { const u = queue.shift()!; if (here.has(u) || coming.has(u)) continue; open++; get(u, true).catch(() => {}).finally(() => { open--; pump(); }); } }
/** Not kept any longer. */
export function forget(url: string): void { const b = here.get(url); if (b) { here.delete(url); held -= b.byteLength; } }
/** For a bar: bytes that have come of a file. */
export const arrived = (url: string): number => here.get(url)?.byteLength ?? come.get(url) ?? 0;
export const stored = () => ({ files: here.size, mb: +(held / 1e6).toFixed(1), waiting: queue.length, open });

let worker: Worker | null | undefined, count = 0; const asked = new Map<number, { ok: (m: Record<string, Mesh>) => void; no: (e: Error) => void }>();
function helper(): Worker | null {
  if (worker !== undefined) return worker;
  try {
    const w = new Worker(new URL('./carWorker.ts', import.meta.url), { type: 'module' }), all = (why: string) => { worker = null; for (const a of asked.values()) a.no(new Error(why)); asked.clear(); };
    w.onmessage = (e) => { const a = asked.get(e.data.n); asked.delete(e.data.n); if (e.data.m) a?.ok(e.data.m); else a?.no(new Error(e.data.fail)); }; w.onerror = (e) => { e.preventDefault(); all('worker: ' + e.message); }; worker = w;
  } catch { worker = null; } return worker;
}
/** A file's meshes, unpacked beside the picture; where that cannot be, here. A file that came short is fetched once more. */
export async function meshesOf(url: string, pack: Pack, atlas: number[] | null): Promise<Record<string, Mesh>> {
  for (let k = 0; ; k++) {
    const f = await file(url), w = helper();
    try { if (w) return await new Promise((ok, no) => { asked.set(++count, { ok, no }); w.postMessage({ n: count, file: f, pack, atlas }); }); } catch (e) { console.warn('[cars]', url, e); }
    try { return await unpackMeshes(f, pack, atlas); } catch (e) { if (here.get(url) === f) { here.delete(url); held -= f.byteLength; } if (k) throw e; }
  }
}
