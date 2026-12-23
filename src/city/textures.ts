// The city's material tiles as two texture arrays (tools/city/textures.py): 16 layers, their mean albedo 0.35.
import * as THREE from 'three/webgpu';
import { texture, vec3 } from 'three/tsl';
import { by } from '../core/quality';
import { once, squash } from '../render/upload';

const tx: any = texture;
/** Layers. */
export const L = { asphalt: 0, asphalt2: 1, concrete: 2, grass: 3, grassDry: 4, gravel: 5, dirt: 6, brick: 7, plaster: 8, stone: 9, board: 10, metal: 11, roof: 12, slate: 13, wood: 14, litter: 15 };
export const MEAN = 0.35;

/** width: 0 as it is, above 0 that many pixels, below 0 that many times smaller. */
async function pixels(url: string, width = 0): Promise<ImageBitmap> {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  const plain = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' } as const, file = await r.blob(); if (width < 0) { const b = await createImageBitmap(file, plain); width = Math.round(b.width / -width); b.close(); }
  return createImageBitmap(file, { ...plain, ...(width ? { resizeWidth: width, resizeQuality: 'high' as const } : {}) });
}
async function grid(url: string, srgb: boolean): Promise<THREE.DataArrayTexture> {
  const b = await pixels(url), n = b.width / 4, out = new Uint8Array(n * n * 4 * 16), c = new OffscreenCanvas(n, n), g = c.getContext('2d', { willReadFrequently: true })!;
  for (let k = 0; k < 16; k++) { g.drawImage(b, (k % 4) * n, (k >> 2) * n, n, n, 0, 0, n, n); out.set(g.getImageData(0, 0, n, n).data, k * n * n * 4); }
  b.close(); const t = new THREE.DataArrayTexture(out, n, n, 16); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = by(4, 12); t.needsUpdate = true; return squash(once(t), false);
}
export async function image(url: string, srgb: boolean, repeat = true, width = 0): Promise<THREE.Texture> {
  const t = new THREE.Texture(await pixels(url, width) as any); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = by(4, 12); t.needsUpdate = true; return squash(once(t), false);   // none of these has a fourth channel
}
/** One channel, as letters need it. */
export async function grey(url: string, width: number): Promise<THREE.Texture> {
  const b = await pixels(url, width), c = new OffscreenCanvas(b.width, b.height), g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(b, 0, 0); const d = g.getImageData(0, 0, b.width, b.height).data, o = new Uint8Array(b.width * b.height); for (let i = 0; i < o.length; i++) o[i] = d[i * 4];
  const t = new THREE.DataTexture(o, b.width, b.height, THREE.RedFormat, THREE.UnsignedByteType); b.close(); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = by(4, 12); t.needsUpdate = true; return once(t);
}
export class Tiles {
  /** The city's real names in plain letters (names.png), where each lies (u0 v0 u1 v1, one texel a name) and the shape of the picture. */
  names!: THREE.Texture; rects!: THREE.DataTexture; shape = 1;
  constructor(readonly albedo: THREE.DataArrayTexture, readonly surface: THREE.DataArrayTexture, readonly street: THREE.Texture, readonly signs: THREE.Texture) {}
  static async load(): Promise<Tiles> {
    const n = by(512, 1024), d = '/city/tex/';
    return new Tiles(...(await Promise.all([grid(`${d}albedo_${n}.jpg`, true), grid(`${d}surface_512.jpg`, false), image(d + 'street.png', false), image(d + 'signs.png', true, false)])));
  }
  /** Relative albedo (mean 1): multiply by the real one. */
  rel(uv: any, layer: any, dx: any, dy: any): any { return tx(this.albedo, uv).depth(layer).grad(dx, dy).xyz.div(MEAN); }
  /** xy: normal slopes, z: roughness */
  surf(uv: any, layer: any, dx: any, dy: any): any { const t: any = tx(this.surface, uv).depth(layer).grad(dx, dy).xyz; return vec3(t.x.mul(2).sub(1), t.y.mul(2).sub(1), t.z); }
}
