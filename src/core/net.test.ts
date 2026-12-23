// @ts-nocheck (Node types are not installed)
import test from 'node:test'; import assert from 'node:assert/strict';
import { patient } from './net.ts';
const slow = (ms: number) => new Promise((r) => setTimeout(r, ms));
const hang = (s?: AbortSignal | null) => new ReadableStream({ start(c) { c.enqueue(new Uint8Array([1, 2])); s?.addEventListener('abort', () => c.error(new Error('aborted'))); } });

test('a file that stops half way is asked for again and comes whole', async () => {
  let n = 0; const f = patient((async (_: any, i: any) => (++n === 1 ? new Response(hang(i.signal)) : new Response(new Uint8Array([1, 2, 3, 4])))) as any, 80);
  assert.deepEqual([...new Uint8Array(await (await f('/a')).arrayBuffer())], [1, 2, 3, 4]); assert.equal(n, 2);
});
test('no answer at all, then an error of the server, then the file', async () => {
  let n = 0; const f = patient((async () => { n++; if (n === 1) return new Promise(() => {}); return n === 2 ? new Response('x', { status: 503 }) : new Response('good'); }) as any, 80);
  assert.equal(await (await f('/b')).text(), 'good'); assert.equal(n, 3);
});
test('a file that waits while others still come is left alone; 404 is an answer', async () => {
  let n = 0; const f = patient((async (u: any) => { if (u === '/wait') { n++; await slow(300); return new Response('late'); } return new Response(null, { status: 404 }); }) as any, 100);
  const w = f('/wait'); for (let i = 0; i < 8; i++) { await slow(35); assert.equal((await f('/gone')).status, 404); }
  assert.equal(await (await w).text(), 'late'); assert.equal(n, 1);
});
test('a dead line ends with an error that names the file', async () => { await assert.rejects(patient((async () => { throw new Error('offline'); }) as any, 40, 2)('/c'), /\/c: offline/); });
