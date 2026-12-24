// Loading over a bad line. A file that stops half way (a phone changing masts, a site that has just been put up) would leave the bar
// standing for ever: when nothing at all has come for some seconds, what is still open is asked for again.
type Fetch = typeof fetch;
/** Bytes that have come of the files asked for, for a bar. */
export const come = new Map<string, number>();
let last = 0;   // when the last byte of any file came: many files share one line, so one that waits its turn is not a dead one

/** On the website every larger file has a mark of what is in it (vehicle.. city.., tools/site.mjs): asked for under that mark the browser keeps it for good and
 *  never has to ask whether it has changed. */
let marks: Record<string, string> = {};
const marked: Promise<unknown> = typeof document === 'undefined' || (import.meta as any).env?.DEV ? Promise.resolve() : fetch('/tags.json').then((r) => r.json()).then((j) => { marks = j; }).catch(() => {});
/** fetch for the game's own files: reads the body to its end, asks again after silence, broken lines and errors of the server (5xx). */
export function patient(raw: Fetch, quiet = 8000, tries = 5): Fetch {
  return async (input, init) => {
    if ((init?.method ?? 'GET') !== 'GET' || (typeof input !== 'string' && !(input instanceof URL))) return raw(input, init);
    await marked; const at = marks[String(input)] ? `${input}?v=${marks[String(input)]}` : input;
    for (let n = 1; ; n++) {
      const stop = new AbortController(); last = Math.max(last, performance.now()); let dead: ReturnType<typeof setInterval> | undefined;
      const silence = new Promise<never>((_, no) => { dead = setInterval(() => { if (performance.now() - last > quiet) { no(new Error('silence')); stop.abort(); } }, quiet / 8); });
      try {
        const work = (async () => {
          const r = await raw(at, { ...init, signal: stop.signal }); last = performance.now(); if (r.status >= 500) throw new Error(`HTTP ${r.status}`); if (!r.body || !r.ok) return r;
          const parts: Uint8Array[] = [], from = r.body.getReader(), name = String(input); let sum = 0; for (;;) { const { done, value } = await from.read(); last = performance.now(); if (done) break; parts.push(value); come.set(name, (sum += value.length)); }
          return new Response(new Blob(parts as BlobPart[], { type: r.headers.get('Content-Type') ?? '' }), { status: r.status, headers: r.headers });
        })(); work.catch(() => {});
        return await Promise.race([work, silence]);
      } catch (e) { if (n >= tries) throw new Error(`${String(input)}: ${(e as Error).message}`); console.warn('[net] again', String(input), String(e)); } finally { clearInterval(dead); }
      await new Promise((r) => setTimeout(r, Math.min(quiet, 300 * 2 ** n)));
    }
  };
}
/** All later fetches of the page go this way. */
export function install(): void { globalThis.fetch = patient(globalThis.fetch.bind(globalThis)); }
