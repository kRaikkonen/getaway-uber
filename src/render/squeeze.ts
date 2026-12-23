// Still pictures, four bytes a texel, turned into ASTC 4x4 (one byte a texel) by the phone's own GPU right after they arrive; the
// large original goes at once. The download stays as small as it was. Every block: one line through its 16 colours, both ends in
// 8 bits a channel, 8 steps between them (6 where the fourth channel counts). Decoded and measured by squeezeDev.ts.
// sim: no blocks but the picture a phone would see, for a GPU that cannot read ASTC (?squash=sim).
const WGSL = (alpha: boolean, sim: boolean) => /* wgsl */`
struct P { size: vec2u, stride: u32, srgb: u32 }   // srgb: 1; + 2: the source has another size and is resampled
@group(0) @binding(0) var src: texture_2d<f32>;
${sim ? '@group(0) @binding(1) var dst: texture_storage_2d<rgba8unorm, write>;' : '@group(0) @binding(1) var<storage, read_write> dst: array<vec4u>;'}
@group(0) @binding(2) var<uniform> p: P;
@group(0) @binding(3) var smooth_: sampler;
${alpha ? `const TRITS = array<u32, 243>(${trits().join(',')}); const CODE = array<u32, 6>(0, 2, 4, 5, 3, 1);` : ''}
const TOP = ${alpha ? 5 : 7}.0;
var<private> o: array<u32, 4>;
fn put(at: u32, v: u32, n: u32) { let w = at >> 5u; let s = at & 31u; o[w] |= v << s; if (s + n > 32u) { o[w + 1u] |= v >> (32u - s); } }
fn back(at: u32, v: u32, n: u32) { for (var i = 0u; i < n; i++) { let q = 127u - at - i; o[q >> 5u] |= ((v >> i) & 1u) << (q & 31u); } }   // weights are read from the far end
@compute @workgroup_size(8, 8) fn main(@builtin(global_invocation_id) id: vec3u) {
  if (any(id.xy >= (p.size + 3u) / 4u)) { return; }
  var c: array<vec4f, 16>; var mean = vec4f(0);
  for (var i = 0u; i < 16u; i++) {
    let q = min(id.xy * 4u + vec2u(i & 3u, i >> 2u), p.size - 1u); var t: vec4f;
    if (p.srgb < 2u) { t = textureLoad(src, q, 0); } else { t = textureSampleLevel(src, smooth_, (vec2f(q) + 0.5) / vec2f(p.size), 0.0); }
    if ((p.srgb & 1u) == 1u) { t = vec4f(select(1.055 * pow(max(t.rgb, vec3f(1e-6)), vec3f(1.0 / 2.4)) - 0.055, t.rgb * 12.92, t.rgb <= vec3f(0.0031308)), t.a); }
    ${alpha ? '' : 't.a = 0.0;'} c[i] = t * 255.0; mean += c[i] / 16.0;
  }
  var m = mat4x4f(); for (var i = 0u; i < 16u; i++) { let d = c[i] - mean; m += mat4x4f(d * d.x, d * d.y, d * d.z, d * d.w); }
  var a = m[0]; var most = m[0].x; for (var k = 1u; k < 4u; k++) { if (m[k][k] > most) { most = m[k][k]; a = m[k]; } }
  if (most > 1e-3) { a = normalize(a); for (var k = 0u; k < 6u; k++) { let q = m * a; let l = length(q); if (l > 1e-6) { a = q / l; } } } else { a = vec4f(0); }
  var lo = 1e9; var hi = -1e9; for (var i = 0u; i < 16u; i++) { let t = dot(c[i] - mean, a); lo = min(lo, t); hi = max(hi, t); }
  var e0 = mean + a * lo; var e1 = mean + a * hi;
  // twice: the steps as they fall, then the ends that suit them best (least squares)
  for (var pass_ = 0u; pass_ < 2u; pass_++) {
    let d = e1 - e0; let dd = dot(d, d); if (dd < 0.25) { break; }
    var A = 0.0; var B = 0.0; var C = 0.0; var X = vec4f(0); var Y = vec4f(0);
    for (var i = 0u; i < 16u; i++) { let w = round(clamp(dot(c[i] - e0, d) / dd, 0.0, 1.0) * TOP) / TOP; let v = 1.0 - w; A += v * v; B += v * w; C += w * w; X += c[i] * v; Y += c[i] * w; }
    let det = A * C - B * B; if (abs(det) < 1e-4) { break; }
    e0 = clamp((X * C - Y * B) / det, vec4f(0), vec4f(255)); e1 = clamp((Y * A - X * B) / det, vec4f(0), vec4f(255));
  }
  var q0 = vec4u(round(clamp(e0, vec4f(0), vec4f(255)))); var q1 = vec4u(round(clamp(e1, vec4f(0), vec4f(255))));
  if (q1.x + q1.y + q1.z < q0.x + q0.y + q0.z) { let s = q0; q0 = q1; q1 = s; }   // the other order means something else to the decoder
  let f0 = vec4f(q0); let d = vec4f(q1) - f0; let dd = dot(d, d);
  o = array<u32, 4>(0u, 0u, 0u, 0u);
  put(0u, ${alpha ? '0x43u | (12u << 13u)' : '0x53u | (8u << 13u)'}, 17u);
  for (var k = 0u; k < ${alpha ? 4 : 3}u; k++) { put(17u + 16u * k, q0[k] | (q1[k] << 8u), 16u); }
  var w: array<u32, 20>; for (var i = 0u; i < 16u; i++) { if (dd > 0.0) { w[i] = u32(round(clamp(dot(c[i] - f0, d) / dd, 0.0, 1.0) * TOP)); } }
  ${sim ? `
  var step_ = array<u32, 8>(${alpha ? '0, 12, 25, 39, 52, 64, 64, 64' : '0, 9, 18, 27, 37, 46, 55, 64'});
  for (var i = 0u; i < 16u; i++) { let k = step_[w[i]]; var r = vec4f((q0 * 257u * (64u - k) + q1 * 257u * k + 32u) >> vec4u(6u)) / 65535.0; ${alpha ? '' : 'r.a = 1.0;'} let q = id.xy * 4u + vec2u(i & 3u, i >> 2u); if (all(q < p.size)) { textureStore(dst, q, r); } }
}` : `${alpha ? `
  for (var i = 0u; i < 16u; i++) { w[i] = CODE[w[i]]; }
  var at = 0u;
  for (var g = 0u; g < 4u; g++) {
    let i = g * 5u; let T = TRITS[(w[i] >> 1u) + 3u * (w[i + 1u] >> 1u) + 9u * (w[i + 2u] >> 1u) + 27u * (w[i + 3u] >> 1u) + 81u * (w[i + 4u] >> 1u)];
    let v = (w[i] & 1u) | ((T & 3u) << 1u) | ((w[i + 1u] & 1u) << 3u) | (((T >> 2u) & 3u) << 4u) | ((w[i + 2u] & 1u) << 6u) | (((T >> 4u) & 1u) << 7u) | ((w[i + 3u] & 1u) << 8u) | (((T >> 5u) & 3u) << 9u) | ((w[i + 4u] & 1u) << 11u) | (((T >> 7u) & 1u) << 12u);
    let n = select(13u, 3u, g == 3u); back(at, v, n); at += n;
  }` : 'for (var i = 0u; i < 16u; i++) { back(3u * i, w[i], 3u); }'}
  dst[id.y * p.stride + id.x] = vec4u(o[0], o[1], o[2], o[3]);
}`}`;
/** Five trits into eight bits, as the standard packs them. */
function trits(): number[] {
  const o = new Array<number>(243).fill(-1), b = (v: number, i: number) => (v >> i) & 1;
  for (let T = 0; T < 256; T++) {
    let C: number, t0: number, t1: number, t2: number, t3: number, t4: number;
    if (((T >> 2) & 7) === 7) { C = (((T >> 5) & 7) << 2) | (T & 3); t4 = t3 = 2; } else { C = T & 31; if (((T >> 5) & 3) === 3) { t4 = 2; t3 = b(T, 7); } else { t4 = b(T, 7); t3 = (T >> 5) & 3; } }
    if ((C & 3) === 3) { t2 = 2; t1 = b(C, 4); t0 = (b(C, 3) << 1) | (b(C, 2) & ~b(C, 3) & 1); } else if (((C >> 2) & 3) === 3) { t2 = 2; t1 = 2; t0 = C & 3; } else { t2 = b(C, 4); t1 = (C >> 2) & 3; t0 = (b(C, 1) << 1) | (b(C, 0) & ~b(C, 1) & 1); }
    const k = t0 + 3 * t1 + 9 * t2 + 27 * t3 + 81 * t4; if (o[k] < 0) o[k] = T;
  }
  return o;
}

/** The same picture in ASTC, or null where it cannot be (size, format, no such feature). The original is destroyed. */
export type Squeeze = (src: GPUTexture, alpha: boolean) => GPUTexture | null;
function maker(device: GPUDevice, sim = false): Squeeze | null {
  if (!sim && !device.features.has('texture-compression-astc' as GPUFeatureName)) return null;
  const pipes = new Map<boolean, GPUComputePipeline>();
  const pipe = (alpha: boolean) => { let p = pipes.get(alpha); if (!p) pipes.set(alpha, (p = device.createComputePipeline({ layout: 'auto', compute: { module: device.createShaderModule({ code: WGSL(alpha, sim) }), entryPoint: 'main' } }))); return p; };
  const samp = device.createSampler({ minFilter: 'linear', magFilter: 'linear' });
  const params = (v: number[]) => { const u = device.createBuffer({ size: 16, usage: GPUBufferUsage.UNIFORM, mappedAtCreation: true }); new Uint32Array(u.getMappedRange()).set(v); u.unmap(); return u; };
  const simulate = (src: GPUTexture, alpha: boolean, srgb: boolean, make: (f: string, usage: number) => GPUTexture, other: number): GPUTexture => {
    const dst = make('rgba8unorm', GPUTextureUsage.STORAGE_BINDING | GPUTextureUsage.COPY_SRC), p = pipe(alpha), enc = device.createCommandEncoder(), one = (t: GPUTexture, m: number, l: number) => t.createView({ dimension: '2d', baseMipLevel: m, mipLevelCount: 1, baseArrayLayer: l, arrayLayerCount: 1 });
    const size = (m: number): [number, number] => [Math.max(1, dst.width >> m), Math.max(1, dst.height >> m)], junk: { destroy(): void }[] = [src]; let out = dst;
    for (let m = 0; m < dst.mipLevelCount; m++) for (let l = 0; l < dst.depthOrArrayLayers; l++) { const [w, h] = size(m), u = params([w, h, 0, +srgb + other]), c = enc.beginComputePass(); junk.push(u); c.setPipeline(p); c.setBindGroup(0, device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [{ binding: 0, resource: one(src, m, l) }, { binding: 1, resource: one(dst, m, l) }, { binding: 2, resource: { buffer: u } }, { binding: 3, resource: samp }] })); c.dispatchWorkgroups((w + 31) >> 5, (h + 31) >> 5); c.end(); }
    if (srgb) { out = make('rgba8unorm-srgb', GPUTextureUsage.COPY_DST); for (let m = 0; m < dst.mipLevelCount; m++) enc.copyTextureToTexture({ texture: dst, mipLevel: m }, { texture: out, mipLevel: m }, [...size(m), dst.depthOrArrayLayers]); junk.push(dst); }
    device.queue.submit([enc.finish()]); for (const j of junk) j.destroy(); return out;
  };
  return (src, alpha) => {
    const { depthOrArrayLayers: L, mipLevelCount: M, format } = src, W = (src.width + 3) & ~3, H = (src.height + 3) & ~3, other = W !== src.width || H !== src.height ? 2 : 0; if (!/^rgba8unorm(-srgb)?$/.test(format)) return null;
    const srgb = format.endsWith('srgb'), make = (f: string, usage: number) => device.createTexture({ label: 'astc', size: [W, H, L], mipLevelCount: M, format: f as GPUTextureFormat, usage: GPUTextureUsage.TEXTURE_BINDING | usage });
    if (sim) return simulate(src, alpha, srgb, make, other);
    const dst = make(srgb ? 'astc-4x4-unorm-srgb' : 'astc-4x4-unorm', GPUTextureUsage.COPY_DST);
    const p = pipe(alpha), junk: { destroy(): void }[] = [src], enc = device.createCommandEncoder();
    for (let m = 0; m < M; m++) {
      const w = Math.max(1, W >> m), h = Math.max(1, H >> m), bw = (w + 3) >> 2, bh = (h + 3) >> 2, stride = (bw + 15) & ~15;   // a row of blocks begins every 256 bytes
      const out = device.createBuffer({ size: stride * bh * 16, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC }), u = params([w, h, stride, +srgb + other]); junk.push(out, u);
      for (let l = 0; l < L; l++) {
        const c = enc.beginComputePass(); c.setPipeline(p); c.setBindGroup(0, device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [{ binding: 0, resource: src.createView({ dimension: '2d', baseMipLevel: m, mipLevelCount: 1, baseArrayLayer: l, arrayLayerCount: 1 }) }, { binding: 1, resource: { buffer: out } }, { binding: 2, resource: { buffer: u } }, { binding: 3, resource: samp }] }));
        c.dispatchWorkgroups((bw + 7) >> 3, (bh + 7) >> 3); c.end();
        enc.copyBufferToTexture({ buffer: out, bytesPerRow: stride * 16, rowsPerImage: bh }, { texture: dst, mipLevel: m, origin: [0, 0, l] }, [bw * 4, bh * 4, 1]);
      }
    }
    device.queue.submit([enc.finish()]); for (const j of junk) j.destroy(); return dst;
  };
}

/** What a phone would see, on any GPU. */
export const simulator = (device: GPUDevice) => maker(device, true)!;
/** A small picture goes through and is read back: the largest difference of 255. */
export async function trial(device: GPUDevice, make: Squeeze): Promise<number> {
    let worst = 0;
    for (const alpha of [false, true]) {
      const n = 16, px = new Uint8Array(n * n * 4); for (let i = 0; i < n * n; i++) { const x = i % n, y = i >> 4; px.set([40 + 10 * x, 30 + 6 * x, 200 - 9 * x, alpha ? 250 - 12 * x : 255], 4 * i); if (y > 7) px.set([12 * y, 12 * y, 12 * y, alpha ? 9 * y : 255], 4 * i); }
      const t = device.createTexture({ size: [n, n], format: 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST }); device.queue.writeTexture({ texture: t }, px, { bytesPerRow: n * 4 }, [n, n]);
      const q = make(t, alpha)!, b = device.createBuffer({ size: n * n * 16, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC }), r = device.createBuffer({ size: n * n * 16, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ });
      const p = device.createComputePipeline({ layout: 'auto', compute: { module: device.createShaderModule({ code: '@group(0) @binding(0) var t: texture_2d<f32>; @group(0) @binding(1) var<storage, read_write> o: array<vec4f>; @compute @workgroup_size(16, 16) fn main(@builtin(global_invocation_id) i: vec3u) { o[i.y * 16u + i.x] = textureLoad(t, i.xy, 0) * 255.0; }' }), entryPoint: 'main' } });
      const e = device.createCommandEncoder(), c = e.beginComputePass(); c.setPipeline(p); c.setBindGroup(0, device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [{ binding: 0, resource: q.createView() }, { binding: 1, resource: { buffer: b } }] })); c.dispatchWorkgroups(1); c.end(); e.copyBufferToBuffer(b, 0, r, 0, n * n * 16); device.queue.submit([e.finish()]);
      await r.mapAsync(GPUMapMode.READ); const o = new Float32Array(r.getMappedRange()); for (let i = 0; i < px.length; i++) worst = Math.max(worst, Math.abs(o[i] - px[i])); for (const x of [q, b, r]) x.destroy();
    }
    return worst;
}
/** The maker, once this GPU has shown that it reads what was written. force: no trial (the software adapter here cannot decode). */
export async function squeezer(device: GPUDevice, force = false): Promise<Squeeze | null> {
  const make = maker(device); if (!make || force) return make;
  try { const worst = await trial(device, make); if (worst < 12) return make; console.warn('[squeeze] this GPU reads something else:', worst); } catch (e) { console.warn('[squeeze]', e); }
  return null;
}
