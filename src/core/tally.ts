// What the page holds on the GPU, counted as it is made and destroyed: for the note of a lost GPU. A few additions per object, nothing per frame.
const T = { tex: 0, buf: 0, peak: 0, pipes: 0, thin: false, error: '' }, size = new WeakMap<object, number>();
const bytes = (f: string) => { if (/^(astc|bc)/.test(f)) return 1; if (/^depth16/.test(f)) return 2; if (/^(depth|rg11|rgb9|rgb10)/.test(f)) return 4; const n = /^(rgba|bgra)/.test(f) ? 4 : /^rg/.test(f) ? 2 : 1; return n * (/32/.test(f) ? 4 : /16/.test(f) ? 2 : 1); };
export function tally(device: any): void {
  const add = (o: any, n: number, k: 'tex' | 'buf') => { size.set(o, n); T[k] += n; T.peak = Math.max(T.peak, T.tex + T.buf); const end = o.destroy; o.destroy = () => { T[k] -= size.get(o) ?? 0; size.delete(o); end.call(o); }; return o; };
  const tex = device.createTexture.bind(device), buf = device.createBuffer.bind(device);
  T.thin = (globalThis as any).GPUTextureUsage?.TRANSIENT_ATTACHMENT !== undefined;
  device.createTexture = (d: any) => {
    const s = d.size, [w, h = 1, l = 1] = Array.isArray(s) ? s : [s.width, s.height, s.depthOrArrayLayers]; let n = 0; for (let i = 0; i < (d.mipLevelCount ?? 1); i++) n += Math.max(1, w >> i) * Math.max(1, h >> i) * l;
    return add(tex(d), T.thin && d.usage & (globalThis as any).GPUTextureUsage.TRANSIENT_ATTACHMENT ? 0 : n * bytes(d.format) * (d.sampleCount ?? 1), 'tex');
  };
  device.createBuffer = (d: any) => add(buf(d), d.size, 'buf');
  for (const k of ['createRenderPipeline', 'createRenderPipelineAsync', 'createComputePipeline', 'createComputePipelineAsync']) { const f = device[k]?.bind(device); if (f) device[k] = (d: any) => { T.pipes++; return f(d); }; }
  device.addEventListener('uncapturederror', (e: any) => { T.error ||= `${e.error?.constructor?.name ?? ''} ${e.error?.message ?? ''}`.slice(0, 120); });
}
/** MB in textures + buffers (the most there was), shaders, seconds since the start; a: compressed pictures, t: attachments without memory. */
export const held = () => { const m = (x: number) => Math.round(x / 2 ** 20); return `${m(T.tex)}+${m(T.buf)} MB (${m(T.peak)}) · ${T.pipes} · ${Math.round(performance.now() / 1000)} s${T.thin ? ' t' : ''}${T.error ? ` · ${T.error}` : ''}`; };
export const heldMB = () => Math.round((T.tex + T.buf) / 2 ** 20);
