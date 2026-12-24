// Cars are unpacked here, so that the garage's picture does not stand still meanwhile.
import { unpackMeshes, type Pack } from './carDecode';
self.onmessage = async (e: MessageEvent<{ n: number; file: ArrayBuffer; pack: Pack; atlas: number[] | null }>) => {
  const { n, file, pack, atlas } = e.data, post = self.postMessage as unknown as (m: unknown, t?: Transferable[]) => void;
  try { const m = await unpackMeshes(file, pack, atlas), t = new Set<Transferable>(); for (const x of Object.values(m)) for (const a of Object.values(x)) t.add((a as Uint8Array).buffer as ArrayBuffer); post({ n, m }, [...t]); }
  catch (x) { post({ n, fail: String((x as Error)?.message ?? x) }); }
};
