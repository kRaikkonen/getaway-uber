// Paints the short sounds away from the main thread, the ones needed first first.
import { SOUNDS, paintSound, type SoundName } from './oneshots.ts';
const FIRST: SoundName[] = ['tap', 'deny', 'cash', 'equip', 'crash1', 'crash2', 'whoosh', 'door', 'radio', 'heat', 'count', 'go'], TWICE: SoundName[] = ['crash1', 'crash2', 'crash3', 'misfire', 'whoosh'];
const names = [...new Set([...FIRST, ...(Object.keys(SOUNDS) as SoundName[])])];
const send = (name: string, s: { l: Float32Array; r: Float32Array }) => (postMessage as (m: unknown, t: Transferable[]) => void)({ name, l: s.l, r: s.r }, [s.l.buffer, s.r.buffer]);
for (const n of names) send(n, paintSound(n));
for (const n of TWICE) send(n + '_', paintSound(n, 2));
