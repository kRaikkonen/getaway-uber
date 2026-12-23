// The Unity car prefabs (Resources/Cars/RallyCar_<name>) in three.js: every renderer of the prefab with its mesh and
// its URP materials, as tools/build_cars.py wrote them from the editor export.
//
// Unity -> three: positions, normals (x, y, -z), tangents (x, y, -z, -w), triangle winding reversed, matrices
// S M S with S = diag(1, 1, -1). UVs keep Unity's bottom-left origin (three's image textures are flipped on upload).
// Materials (URP Lit / Complex Lit): _BaseColor (sRGB) x _BaseMap, metallic / smoothness (or _MetallicGlossMap R and
// A x smoothness), _BumpMap x _BumpScale, _OcclusionMap G x strength, _EmissionColor x _EmissionMap, clear coat
// (_ClearCoatMask, _ClearCoatSmoothness), surface (opaque / transparent with _Blend alpha, premultiply, additive),
// alpha clip (_Cutoff), cull (_Cull), _BaseMap tiling / offset for all maps (URP's single transform).
// The dirt overlays (RallyGame/Vehicle/CarDirt) are left out here. On phones textures of 1024 and more come in at half size.

import * as THREE from 'three/webgpu';
import { dressCabin, isCabin, loadCabinDetail } from './cabinMaterials';
import { LITE } from '../../core/quality';
import { texture as tslTexture, uv as tslUv, vec2 } from 'three/tsl';

export interface MeshInfo { name: string; off: number; vc: number; n: number; t: number; uv: number; uv1: number; col: number; subs: [number, number][] }
export interface TexRef { f: string; src: string; st: [number, number, number, number] }
export interface MatInfo { name: string; shader: string; queue: number; kw: string; p: Record<string, number | number[] | TexRef> }
export interface RendererInfo { path: string; mesh: number; mats: number[]; m: number[]; en: number; shadow: number }
export interface CarJson { renderers: RendererInfo[]; meshes: MeshInfo[]; materials: MatInfo[] }
export interface CompsJson { ids: Record<string, string>; comps: Record<string, any>; tex: Record<string, string> }

export interface ModelPart {
  info: RendererInfo;
  /** One mesh per material slot (a slot past the sub-meshes draws the last sub-mesh again, as Unity does). */
  slots: (THREE.Mesh | null)[];
  group: THREE.Group;
}

export interface LoadedCar {
  name: string;
  json: CarJson;
  comps: CompsJson;
  /** the sub-mesh geometries of every mesh (json.meshes order) */
  geometries: THREE.BufferGeometry[][];
  parts: ModelPart[];
  byPath: Map<string, ModelPart>;
  /** Unity material id -> three material (shared). */
  materials: (THREE.Material | null)[];
  /** Slots drawn with the CarDirt shader: [part, slot, material id]. */
  dirtSlots: [ModelPart, number, number][];
  /** The steering wheel (tools/build_steer.py): centre, axis towards the driver, outer radius (Unity car frame), and its
   *  triangles as [first, count] runs per renderer and sub-mesh. */
  steer: SteerJson | null;
  /** The windscreen and its wipers (tools/build_wipers.py). */
  wipers: WipersJson | null;
}
/** [renderer, sub-mesh, [first triangle, count, ...]] */
export type PartRuns = [number, number, number[]];
/** One wiper: spindle (pivot), the hinge behind the arm's head, the pin that carries the blade (tools/build_wipers.py). */
export interface WiperJson {
  pivot: number[]; hinge: number[]; pin: number[]; mid: number[]; dir: number[]; lie: number;
  head: PartRuns[]; arm: PartRuns[]; blade: PartRuns[]; r0: number; r1: number; park: number; end: number;
  /** the blade to its real length */ stretch?: number;
  /** modelled without: a blade this long is made for it */ build?: number;
}
export interface WipersJson { frame: number[]; length: number; glass: PartRuns; wipers: WiperJson[] }
export interface SteerJson { centre: number[]; axis: number[]; radius: number; rim?: [number, number, number][]; parts: { r: number; s: number; runs: number[] }[] }

const S = new THREE.Matrix4().makeScale(1, 1, -1);
export const srgbToLinear = (c: number) => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));

async function gunzipOnce(url: string): Promise<ArrayBuffer> {
  const r = await fetch(url);
  if (!r.ok || !r.body) throw new Error(`${url}: ${r.status}`);
  return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
/** A gzipped file, at least need(bytes) long: a short one (a download or a decompression cut off, seen on iPhone
 *  Safari as "Range consisting of offset and length are out of bounds") is fetched once more, then named in the error. */
export async function gunzip(url: string, need?: (buf: ArrayBuffer) => number): Promise<ArrayBuffer> {
  for (let attempt = 0; ; attempt++) {
    let buf: ArrayBuffer | null = null, err: unknown = null;
    try { buf = await gunzipOnce(url); } catch (e) { err = e; }
    const want = buf && need ? need(buf) : 0;
    if (buf && buf.byteLength >= want) return buf;
    if (attempt >= 1) throw err ?? new RangeError(`${url}: ${buf!.byteLength} bytes after gunzip, needs ${want}`);
    await new Promise((r) => setTimeout(r, 500));
  }
}
/** The bytes the meshes of a car.json read from mesh.binz. */
function meshBytes(meshes: MeshInfo[]): number {
  let end = 0;
  for (const mi of meshes) {
    const f = 3 + (mi.n ? 3 : 0) + (mi.t ? 4 : 0) + (mi.uv ? 2 : 0) + (mi.uv1 ? 2 : 0) + (mi.col ? 4 : 0);
    end = Math.max(end, mi.off + mi.vc * f * 4);
    for (const [off, count] of mi.subs) end = Math.max(end, off + count * 4);
  }
  return end;
}

/** Unity column-major root-local matrix -> three. */
export function unityMatrix(m: number[]): THREE.Matrix4 {
  const u = new THREE.Matrix4().fromArray(m);
  return new THREE.Matrix4().multiplyMatrices(S, u).multiply(S);
}

function buildGeometry(buf: ArrayBuffer, mi: MeshInfo): THREE.BufferGeometry[] {
  const vc = mi.vc;
  let o = mi.off;
  const take = (n: number) => { const a = new Float32Array(buf, o, n); o += n * 4; return a; };
  const pos = take(vc * 3).slice();
  for (let i = 0; i < vc; i++) pos[3 * i + 2] = -pos[3 * i + 2];
  const nrm = mi.n ? take(vc * 3).slice() : null;
  if (nrm) for (let i = 0; i < vc; i++) nrm[3 * i + 2] = -nrm[3 * i + 2];
  const tan = mi.t ? take(vc * 4).slice() : null;
  if (tan) for (let i = 0; i < vc; i++) { tan[4 * i + 2] = -tan[4 * i + 2]; tan[4 * i + 3] = -tan[4 * i + 3]; }
  const uv = mi.uv ? take(vc * 2) : null;
  const uv1 = mi.uv1 ? take(vc * 2) : null;
  const col = mi.col ? take(vc * 4) : null;
  const shared: Record<string, THREE.BufferAttribute> = { position: new THREE.BufferAttribute(pos, 3) };
  if (nrm) shared.normal = new THREE.BufferAttribute(nrm, 3);
  if (tan) shared.tangent = new THREE.BufferAttribute(tan, 4);
  if (uv) shared.uv = new THREE.BufferAttribute(uv, 2);
  if (uv1) shared.uv1 = new THREE.BufferAttribute(uv1, 2);
  if (col) shared.color = new THREE.BufferAttribute(col, 4);
  return mi.subs.map(([off, count]) => {
    const src = new Int32Array(buf, off, count);
    const idx = vc > 65535 ? new Uint32Array(count) : new Uint16Array(count);
    for (let i = 0; i < count; i += 3) { idx[i] = src[i]; idx[i + 1] = src[i + 2]; idx[i + 2] = src[i + 1]; }
    const g = new THREE.BufferGeometry();
    for (const k in shared) g.setAttribute(k, shared[k]);
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeBoundingSphere();
    return g;
  });
}

const texCache = new Map<string, THREE.Texture>();
const loader = new THREE.ImageLoader();
/** Every texture asked for and not there yet: the cockpit is shown when all are. */
const coming = new Set<Promise<void>>();
export const texturesReady = async () => { while (coming.size) await Promise.all([...coming]); };
function load(url: string): THREE.Texture {
  const t = new THREE.Texture();
  const p: Promise<void> = loader.loadAsync(url).then(async (img: any) => {
    if (LITE && Math.max(img.width, img.height) >= 1024) img = await createImageBitmap(img, { resizeWidth: img.width >> 1, resizeHeight: img.height >> 1, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }).catch(() => img);
    t.image = img; t.needsUpdate = true;
  }).catch((e) => { console.warn('[cabin]', url, e); }).finally(() => { coming.delete(p); });
  coming.add(p); return t;
}
export function tex(url: string, srgb: boolean, st: [number, number, number, number] | null): THREE.Texture {
  const key = url + (srgb ? '|s' : '|l') + (st ? st.join(',') : '');
  let t = texCache.get(key);
  if (t) return t;
  t = load(url);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  if (st) { t.repeat.set(st[0], st[1]); t.offset.set(st[2], st[3]); }
  texCache.set(key, t);
  return t;
}

/** Frees the cached textures of car `name` (their GPU copies too); a later loadCar of it loads them again. */
export function dropCarTextures(name: string) {
  const base = `/cars/${name}/`;
  for (const [k, t] of texCache) if (k.startsWith(base)) { t.dispose(); texCache.delete(k); }
}

function num(p: MatInfo['p'], k: string, d: number): number { const v = p[k]; return typeof v === 'number' ? v : d; }
function vec(p: MatInfo['p'], k: string, d: number[]): number[] { const v = p[k]; return Array.isArray(v) ? v : d; }
function texRef(p: MatInfo['p'], k: string): TexRef | null { const v = p[k]; return v && typeof v === 'object' && !Array.isArray(v) && (v as TexRef).f ? (v as TexRef) : null; }

/** A URP Lit / Complex Lit material as a three node material. */
export function urpMaterial(mi: MatInfo, base: string): THREE.MeshStandardNodeMaterial {
  const p = mi.p, kw = new Set(mi.kw.split(' ').filter(Boolean));
  const clear = kw.has('_CLEARCOAT') || kw.has('_CLEARCOATMAP');
  const m = clear ? new THREE.MeshPhysicalNodeMaterial() : new THREE.MeshStandardNodeMaterial();
  m.name = mi.name;
  const bc = vec(p, '_BaseColor', [1, 1, 1, 1]);
  m.color.setRGB(srgbToLinear(bc[0]), srgbToLinear(bc[1]), srgbToLinear(bc[2]));
  const baseRef = texRef(p, '_BaseMap');
  const st = baseRef ? baseRef.st : null;
  if (baseRef) m.map = tex(base + baseRef.f, true, st);
  const metalMap = kw.has('_METALLICSPECGLOSSMAP') ? texRef(p, '_MetallicGlossMap') : null;
  if (metalMap) {
    // URP: metallic = map R, smoothness = map A x _Smoothness. three reads metalness from B and roughness from G:
    // the material's nodes below sample the map directly instead.
    m.metalness = 1; m.roughness = 1;
    const mt = tex(base + metalMap.f, false, st);
    const sm = num(p, '_Smoothness', 0.5);
    (m as any).metalnessNode = (texNode(mt).x);
    (m as any).roughnessNode = texNode(mt).w.mul(sm).oneMinus();
  } else {
    m.metalness = num(p, '_Metallic', 0);
    m.roughness = 1 - num(p, '_Smoothness', 0.5);
  }
  const bump = kw.has('_NORMALMAP') ? texRef(p, '_BumpMap') : null;
  if (bump) { m.normalMap = tex(base + bump.f, false, st); const s = num(p, '_BumpScale', 1); m.normalScale.set(s, s); }
  const occ = kw.has('_OCCLUSIONMAP') ? texRef(p, '_OcclusionMap') : null;
  if (occ) { m.aoMap = tex(base + occ.f, false, st); m.aoMapIntensity = num(p, '_OcclusionStrength', 1); (m as any).aoMapChannel = 0; }
  if (kw.has('_EMISSION')) {
    const e = vec(p, '_EmissionColor', [0, 0, 0, 1]);
    m.emissive.setRGB(srgbToLinear(e[0]), srgbToLinear(e[1]), srgbToLinear(e[2]));
    const em = texRef(p, '_EmissionMap');
    if (em) m.emissiveMap = tex(base + em.f, true, st);
  }
  if (clear) {
    const pm = m as THREE.MeshPhysicalNodeMaterial;
    pm.clearcoat = num(p, '_ClearCoatMask', 0);
    pm.clearcoatRoughness = 1 - num(p, '_ClearCoatSmoothness', 0);
  }
  const transparent = num(p, '_Surface', 0) === 1;
  if (transparent) {
    m.transparent = true;
    m.depthWrite = false;
    m.opacity = bc[3];
    const blend = num(p, '_Blend', 0);
    if (blend === 1) m.premultipliedAlpha = true;       // premultiply: the specular stays at full strength
    if (blend === 2) m.blending = THREE.AdditiveBlending;
  }
  if (num(p, '_AlphaClip', 0) === 1 || kw.has('_ALPHATEST_ON')) { m.alphaTest = num(p, '_Cutoff', 0.5); }
  const cull = num(p, '_Cull', 2);
  m.side = cull === 0 ? THREE.DoubleSide : cull === 1 ? THREE.BackSide : THREE.FrontSide;
  if (num(p, '_EnvironmentReflections', 1) === 0) m.envMapIntensity = 0;
  return m;
}

function texNode(t: THREE.Texture): any { return (tslTexture as any)(t, (tslUv as any)().mul(vec2(t.repeat.x, t.repeat.y)).add(vec2(t.offset.x, t.offset.y))); }

export async function loadCar(name: string, makeOther?: (mi: MatInfo, id: number) => THREE.Material | null): Promise<LoadedCar> {
  const base = `/cars/${name}/`;
  const [json, comps, steer, wipers] = await Promise.all([
    fetch(base + 'car.json').then((r) => r.json() as Promise<CarJson>),
    fetch(base + 'comps.json').then((r) => r.json() as Promise<CompsJson>),
    fetch(base + 'steer.json').then((r) => r.json() as Promise<SteerJson>).catch(() => null),   // a car without one
    fetch(base + 'wipers.json').then((r) => r.json() as Promise<WipersJson>).catch(() => null),
  ]);
  // wheels and brakes cannot be seen from the seats
  for (const r of json.renderers) if (/^(Wheel|Caliper)_/.test(r.path)) r.en = 0;
  const used = new Set(json.renderers.filter((r) => r.en).map((r) => r.mesh)), worn = new Set(json.renderers.filter((r) => r.en).flatMap((r) => r.mats));
  const buf = await gunzip(base + 'mesh.binz', () => meshBytes(json.meshes));
  const geos = json.meshes.map((mi, i) => (used.has(i) ? buildGeometry(buf, mi) : []));
  await loadCabinDetail(name);
  // cabin materials are laid on by the position in the car (car/cabinMaterials): x, y, z of the Unity car frame, metres
  for (const r of json.renderers) {
    if (!r.mats.some((id) => id >= 0 && isCabin(name, json.materials[id])) || !geos[r.mesh]?.length || geos[r.mesh][0].getAttribute('cabinP')) continue;
    const P = geos[r.mesh][0].getAttribute('position') as THREE.BufferAttribute, out = new Float32Array(P.count * 3), v = new THREE.Vector3(), m = unityMatrix(r.m);
    for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m); out[3 * i] = v.x; out[3 * i + 1] = v.y; out[3 * i + 2] = -v.z; }
    const at = new THREE.BufferAttribute(out, 3);
    for (const g of geos[r.mesh]) g.setAttribute('cabinP', at);
  }
  // materials whose shader, keywords and every property match are one three material (the prefabs repeat them under
  // other names): the same look, and their parts can share draws (render/meshMerge)
  const lit = new Map<string, THREE.Material>();
  const materials = json.materials.map((mi, id) => {
    if (!worn.has(id)) return null;
    if (mi.shader === 'Universal Render Pipeline/Lit' || mi.shader === 'Universal Render Pipeline/Complex Lit') {
      const cabin = isCabin(name, mi);
      const key = `${mi.shader}|${mi.kw}|${JSON.stringify(mi.p)}${cabin ? '|' + mi.name : ''}`;
      let m = lit.get(key);
      if (!m) lit.set(key, (m = cabin ? dressCabin(name, mi, urpMaterial(mi, base + 'tex/')) : urpMaterial(mi, base + 'tex/')));
      return m;
    }
    return makeOther ? makeOther(mi, id) : null;
  });
  const parts: ModelPart[] = [];
  const byPath = new Map<string, ModelPart>();
  const dirtSlots: [ModelPart, number, number][] = [];
  for (const r of json.renderers) {
    const group = new THREE.Group();
    group.name = r.path;
    group.matrixAutoUpdate = false;
    group.matrix.copy(unityMatrix(r.m));
    const subs = geos[r.mesh];
    const part: ModelPart = { info: r, slots: [], group };
    part.slots = r.mats.map((id, k) => {
      if (!r.en || id < 0 || subs.length === 0) return null;
      const g = subs[Math.min(k, subs.length - 1)];
      const mi = json.materials[id];
      if (mi.shader === 'RallyGame/Vehicle/CarDirt') { dirtSlots.push([part, k, id]); }
      const mat = materials[id];
      if (!mat) return null;
      const mesh = new THREE.Mesh(g, mat);
      mesh.castShadow = r.shadow !== 0 && !(mat as THREE.Material).transparent;
      mesh.receiveShadow = true;
      mesh.renderOrder = mi.queue - 2000;
      group.add(mesh);
      return mesh;
    });
    parts.push(part);
    byPath.set(r.path, part);
  }
  return { name, json, comps, geometries: geos, parts, byPath, materials, dirtSlots, steer, wipers };
}

/** Once everything is built from it (CarVisual.merge, lamps, dirt, wipers, camera anchors): the model's own meshes and
 *  vertex data go, the merged ones are what is drawn. */
export function releaseModel(m: LoadedCar) {
  m.geometries.length = 0;
  for (const p of m.parts) p.slots.length = 0;
}
