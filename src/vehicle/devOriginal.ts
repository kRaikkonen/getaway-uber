// Dev only: the source model as exported (public/cars), for side-by-side checks of the baked cars.
import * as THREE from 'three/webgpu';
import { texture, uv } from 'three/tsl';

export async function originalCar(dir: string): Promise<THREE.Group> {
  const base = `/public/cars/${dir}/`, j: any = await (await fetch(base + 'car.json')).json();
  const buf = await new Response((await fetch(base + 'mesh.binz')).body!.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const loader = new THREE.TextureLoader(), S = new THREE.Matrix4().makeScale(1, 1, -1);
  const tex = (f: string, srgb: boolean) => { const t = loader.load(base + 'tex/' + f); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
  const mats = j.materials.map((mi: any) => {
    if (mi.shader.includes('Dirt') || mi.name.includes('LampGlow')) return null;
    const p = mi.p, m = mi.kw.includes('CLEARCOAT') ? new THREE.MeshPhysicalNodeMaterial({ clearcoat: 1, clearcoatRoughness: 0.03 }) : new THREE.MeshStandardNodeMaterial();
    const c = p._BaseColor ?? [1, 1, 1, 1]; m.color.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace); m.metalness = p._Metallic ?? 0; m.roughness = 1 - (p._Smoothness ?? 0.5);
    if (p._BaseMap?.f) m.map = tex(p._BaseMap.f, true);
    if (p._MetallicGlossMap?.f && mi.kw.includes('METALLIC')) { const t: any = (texture as any)(tex(p._MetallicGlossMap.f, false), (uv as any)()); (m as any).metalnessNode = t.x; (m as any).roughnessNode = t.w.mul(p._Smoothness ?? 1).oneMinus(); }
    if (p._BumpMap?.f && mi.kw.includes('NORMALMAP')) m.normalMap = tex(p._BumpMap.f, false);
    if (p._Surface === 1) { m.transparent = true; m.opacity = c[3]; m.depthWrite = false; }
    if (mi.kw.includes('ALPHATEST')) m.alphaTest = p._Cutoff ?? 0.5;
    m.side = p._Cull === 0 ? THREE.DoubleSide : THREE.FrontSide;
    return m;
  });
  const geos = j.meshes.map((mi: any) => {
    let o = mi.off; const vc = mi.vc, take = (n: number) => { const a = new Float32Array(buf, o, n); o += n * 4; return a; };
    const flip = (a: Float32Array, s: number) => { a = a.slice(); for (let i = 2; i < a.length; i += s) { a[i] = -a[i]; if (s === 4) a[i + 1] = -a[i + 1]; } return a; };
    const at: any = { position: [flip(take(vc * 3), 3), 3] };
    if (mi.n) at.normal = [flip(take(vc * 3), 3), 3]; if (mi.t) at.tangent = [flip(take(vc * 4), 4), 4]; if (mi.uv) at.uv = [take(vc * 2), 2];
    return mi.subs.map(([off, n]: number[]) => {
      const src = new Int32Array(buf, off, n), idx = new Uint32Array(n); for (let i = 0; i < n; i += 3) { idx[i] = src[i]; idx[i + 1] = src[i + 2]; idx[i + 2] = src[i + 1]; }
      const g = new THREE.BufferGeometry(); for (const k in at) g.setAttribute(k, new THREE.BufferAttribute(at[k][0], at[k][1])); g.setIndex(new THREE.BufferAttribute(idx, 1)); return g;
    });
  });
  const root = new THREE.Group();
  for (const r of j.renderers) {
    if (!r.en) continue;
    r.mats.forEach((id: number, k: number) => {
      const m = mats[id]; if (!m || !geos[r.mesh].length) return;
      const mesh = new THREE.Mesh(geos[r.mesh][Math.min(k, geos[r.mesh].length - 1)], m); mesh.matrixAutoUpdate = false;
      mesh.matrix.multiplyMatrices(S, new THREE.Matrix4().fromArray(r.m)).multiply(S); mesh.castShadow = mesh.receiveShadow = !m.transparent; root.add(mesh);
    });
  }
  return root;
}
