// Test page (squeeze.html, dev server only): every still picture through squeeze.ts; original and blocks go to tools/astc/put.mjs,
// tools/astc/decode.py decodes them with Mesa's own decoder and measures the loss. (Edge's software adapter names ASTC but cannot decode it.)
import { squeezer } from './squeeze';
const LIST: [string, boolean, boolean, number?][] = [   // file, sRGB, the fourth channel counts, width
  ['/city/tex/albedo_512.jpg', true, false], ['/city/tex/surface_512.jpg', false, false], ['/city/tex/street.png', false, true], ['/city/tex/signs.png', true, true], ['/city/tex/leaf.png', false, true], ['/city/tex/treecards.png', false, true],
  ['/city/tex/ridge.jpg', true, false], ['/city/tex/ridge_n.jpg', false, false], ['/city/tex/yard_half.jpg', true, false, 3212], ['/city/skyvis.png', false, true, 3212], ['/render/sky_clouds.jpg', false, false], ['/render/sky_cloud_half.jpg', false, false], ['/fx/TyreSmoke_Pos.webp', false, true, 1024], ['/fx/TyreSmoke_Neg.webp', false, true, 1024],
  ...['altima', 'a3rally', 'bmw', 'mazda3', 'wrx', 'm5', 'a7l'].map((c): [string, boolean, boolean] => [`/vehicle/${c}.webp`, true, true]), ...['s3', 's4', 'a3rally.paint'].map((c): [string, boolean, boolean] => [`/vehicle/${c}.webp`, true, false]),
];
(async () => {
  const a = (await navigator.gpu.requestAdapter({ forceFallbackAdapter: true }))!, device = await a.requestDevice({ requiredFeatures: ['texture-compression-astc' as GPUFeatureName] }), out: string[] = [], made: GPUBuffer[] = [], B = device.createBuffer.bind(device);
  device.createBuffer = (d) => { const b = B(d); if (d.usage & GPUBufferUsage.STORAGE) { b.destroy = () => undefined; made.push(b); } return b; };
  const Q = (await squeezer(device, true))!, put = (n: string, d: Uint8Array) => fetch('http://127.0.0.1:5191/' + n, { method: 'PUT', body: d as any });
  for (const [url, srgb, alpha, W] of LIST) {
    const name = url.split('/').pop()!.replace(/\.\w+$/, '').replace(/[_.]/g, '-'), file = await (await fetch(url)).blob(), o = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' } as const; let b = await createImageBitmap(file, o); if (W) b = await createImageBitmap(file, { ...o, resizeWidth: W, resizeHeight: W === 1024 ? W : b.height, resizeQuality: 'high' });
    const w = b.width, h = b.height, t = device.createTexture({ size: [w, h], format: srgb ? 'rgba8unorm-srgb' : 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.COPY_SRC | GPUTextureUsage.RENDER_ATTACHMENT }); device.queue.copyExternalImageToTexture({ source: b }, { texture: t, premultipliedAlpha: false }, [w, h]);
    const row = (w * 4 + 255) & ~255, r = B({ size: row * h, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ }); let e = device.createCommandEncoder(); e.copyTextureToBuffer({ texture: t }, { buffer: r, bytesPerRow: row }, [w, h]); device.queue.submit([e.finish()]); await r.mapAsync(GPUMapMode.READ);
    const A = new Uint8Array(r.getMappedRange()), P = new Uint8Array(w * h * 4); for (let y = 0; y < h; y++) P.set(A.subarray(y * row, y * row + w * 4), y * w * 4); r.destroy(); if (!alpha) for (let i = 3; i < P.length; i += 4) P[i] = 255;
    made.length = 0; const t0 = performance.now(); if (!Q(t, alpha)) { out.push(name + ' refused ' + w + 'x' + h); continue; } const s = made[0], k = B({ size: s.size, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ }); e = device.createCommandEncoder(); e.copyBufferToBuffer(s, 0, k, 0, s.size); device.queue.submit([e.finish()]); await k.mapAsync(GPUMapMode.READ);
    const bw = w / 4, bh = h / 4, st = s.size / bh, K = new Uint8Array(k.getMappedRange()), D = new Uint8Array(bw * bh * 16); for (let y = 0; y < bh; y++) D.set(K.subarray(y * st, y * st + bw * 16), y * bw * 16); k.destroy();
    await put(`${name}_${w}_${h}.astc`, D); await put(`${name}_${w}_${h}.rgba`, P); out.push(`${name} ${w}x${h} ${(performance.now() - t0).toFixed(0)} ms`);
  }
  (window as any).__out = out.join('\n');
})().catch((e) => { (window as any).__out = 'FAILED ' + e.message; });
