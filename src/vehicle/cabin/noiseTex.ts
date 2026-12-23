// Value noise from a small texture of random numbers instead of four hashes a sample: one filtered read at the smoothed
// coordinate is the whole interpolation. Phones and tablets use it wherever the ground's shaders ask for value noise (the
// snow's ruts alone asked twenty times a pixel).
import * as THREE from 'three/webgpu';
import { floor, texture } from 'three/tsl';
const N = 256;
let tex: THREE.DataTexture | null = null;
function table() {
  if (tex) return tex;
  const d = new Uint8Array(N * N); let r = 0x2545f491;
  for (let i = 0; i < d.length; i++) { r ^= r << 13; r ^= r >>> 17; r ^= r << 5; d[i] = r & 255; }
  tex = new THREE.DataTexture(d, N, N, THREE.RedFormat, THREE.UnsignedByteType);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.unpackAlignment = 1; tex.needsUpdate = true;
  return tex;
}
/** 0..1, one cell a unit; salt picks another part of the table. Usable in either shader stage. */
export const texNoise = (p: any, salt = 0): any => {
  const i: any = floor(p), f: any = p.sub(i), u: any = f.mul(f).mul(f.mul(-2).add(3));
  return (texture as any)(table(), i.add(u).add(0.5).add(salt * 37.0).div(N)).level(0).x;
};
