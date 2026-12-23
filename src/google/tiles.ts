// Google's Photorealistic 3D Tiles, streamed live and only shown: nothing is stored, measured or modelled from them (Map Tiles API
// policies). The logo and the copyright line of the tiles on screen are part of it. The key stays in .env.local (VITE_GOOGLE_MAPS_KEY).
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';

const HOST = 'https://tile.googleapis.com', LAT = 40.7642, LON = -111.87;
interface Tile { box: number[]; error: number; refine: string; m: THREE.Matrix4; uri: string | null; kids: Tile[]; state: 0 | 1 | 2 | 3; group: THREE.Group | null; used: number; centre: THREE.Vector3; r: number; copy: string; json: boolean }

/** Earth-centred to the game's frame (x east, y up, z south) at the city's origin; up: metres of y at ellipsoid height 0. */
function frame(up: number) {
  const a = 6378137, e2 = 6.69437999014e-3, p = (LAT * Math.PI) / 180, l = (LON * Math.PI) / 180, n = a / Math.sqrt(1 - e2 * Math.sin(p) ** 2), sp = Math.sin(p), cp = Math.cos(p), sl = Math.sin(l), cl = Math.cos(l);
  const E = [-sl, cl, 0], U = [cp * cl, cp * sl, sp], S = [sp * cl, sp * sl, -cp], o = [n * cp * cl, n * cp * sl, n * (1 - e2) * sp], d = (v: number[]) => -(v[0] * o[0] + v[1] * o[1] + v[2] * o[2]);
  return new THREE.Matrix4().set(E[0], E[1], E[2], d(E), U[0], U[1], U[2], d(U) + up, S[0], S[1], S[2], d(S), 0, 0, 0, 1);
}
const YUP = new THREE.Matrix4().makeRotationX(Math.PI / 2);

export class GoogleTiles {
  readonly root = new THREE.Group(); status = ''; loaded = 0; errorTarget = 18; maxTiles = 420;
  private top: Tile | null = null; private world: THREE.Matrix4; private session = ''; private busy = 0; private frameNo = 0; private live = new Set<Tile>(); private want: { t: Tile; e: number }[] = []; private loader = new GLTFLoader();
  private frustum = new THREE.Frustum(); private vp = new THREE.Matrix4(); private eye = new THREE.Vector3(); private sphere = new THREE.Sphere(); private box: HTMLDivElement;
  /** up: y of the game at ellipsoid height 0 (the city's base elevation and the geoid); dress: turns a tile's picture into a material. */
  constructor(private key: string, up: number, private dress: (map: THREE.Texture) => THREE.Material) {
    this.world = frame(up); const d = new DRACOLoader(); d.setDecoderPath('/draco/'); this.loader.setDRACOLoader(d);
    this.box = document.createElement('div'); this.box.style.cssText = 'position:fixed;left:50%;bottom:4px;transform:translateX(-50%);z-index:20;font:11px/1.3 Roboto,Arial,sans-serif;color:#fff;text-shadow:0 0 3px #000,0 0 3px #000;pointer-events:none;white-space:nowrap;display:flex;gap:8px;align-items:baseline'; this.box.innerHTML = '<span style="font:500 15px Roboto,Arial,sans-serif">Google Maps</span><span></span>'; document.body.append(this.box);
  }
  private url(u: string) { const x = new URL(u, HOST); const s = x.searchParams.get('session'); if (s) this.session = s; else if (this.session) x.searchParams.set('session', this.session); x.searchParams.set('key', this.key); return x.href; }
  async start() {
    const r = await fetch(this.url('/v1/3dtiles/root.json')); if (!r.ok) { const j = await r.json().catch(() => null); throw new Error(`谷歌返回 ${r.status}：${j?.error?.message ?? ''}`); }
    const j = await r.json(); this.top = this.make(j.root, new THREE.Matrix4(), HOST + '/v1/3dtiles/root.json');
  }
  private make(j: any, parent: THREE.Matrix4, base: string): Tile {
    const m = parent.clone(); if (j.transform) m.multiply(new THREE.Matrix4().fromArray(j.transform)); const b = j.boundingVolume.box as number[], w = this.world.clone().multiply(m), c = new THREE.Vector3(b[0], b[1], b[2]).applyMatrix4(w), r = Math.hypot(...b.slice(3)), uri = j.content?.uri ?? j.content?.url ?? null, full = uri ? new URL(uri, base).href : null;
    return { box: b, error: j.geometricError, refine: j.refine ?? 'REPLACE', m, uri: full, kids: (j.children ?? []).map((k: any) => this.make(k, m, base)), state: full ? 0 : 2, group: null, used: 0, centre: c, r, copy: '', json: !!full && /\.json/.test(new URL(full).pathname) };
  }
  private async load(t: Tile) {
    t.state = 1; this.busy++;
    try {
      const r = await fetch(this.url(t.uri!)); if (!r.ok) throw new Error(String(r.status));
      if (t.json) { const j = await r.json(); t.kids = [this.make(j.root, t.m, t.uri!)]; t.state = 2; return; }
      const g = await this.loader.parseAsync(await r.arrayBuffer(), ''), out = new THREE.Group(), w = this.world.clone().multiply(t.m).multiply(YUP); t.copy = (g as any).asset?.copyright ?? '';
      g.scene.updateMatrixWorld(true);
      g.scene.traverse((o) => { const k = o as THREE.Mesh; if (!k.isMesh) return; const map = (k.material as THREE.MeshBasicMaterial).map!; const q = new THREE.Mesh(k.geometry, this.dress(map)); q.matrixAutoUpdate = false; q.matrix.multiplyMatrices(w, k.matrixWorld); q.frustumCulled = false; q.castShadow = false; q.receiveShadow = true; if (!k.geometry.getAttribute('normal')) k.geometry.computeVertexNormals(); out.add(q); });
      out.visible = false; this.root.add(out); t.group = out; this.live.add(t); this.loaded++; t.state = 2;
    } catch (e) { t.state = 3; this.status = `瓦片失败 ${(e as Error).message}`; } finally { this.busy--; }
  }
  private free(t: Tile) { if (t.group) { this.root.remove(t.group); t.group.traverse((o) => { const k = o as THREE.Mesh; if (k.isMesh) { k.geometry.dispose(); (k.material as any).userData.map?.dispose(); (k.material as THREE.Material).dispose(); } }); t.group = null; } t.state = 0; this.live.delete(t); }
  /** Marks what to draw; true when this tile (or all its children) covers its place. */
  private visit(t: Tile, k: number): boolean {
    this.sphere.center.copy(t.centre); this.sphere.radius = t.r; if (!this.frustum.intersectsSphere(this.sphere)) return true;
    t.used = this.frameNo; const d = Math.max(1, this.eye.distanceTo(t.centre) - t.r), e = (t.error * k) / d;
    if (t.state === 0) { this.want.push({ t, e }); }
    if (t.json || !t.uri) { if (t.state !== 2) return false; let ok = true; for (const c of t.kids) ok = this.visit(c, k) && ok; return ok; }
    if (e > this.errorTarget && t.kids.length) { let ok = true; for (const c of t.kids) ok = this.visit(c, k) && ok; if (ok) return true; this.hide(t); }
    if (t.group) { t.group.visible = true; return true; } return t.state === 3;
  }
  private hide(t: Tile) { for (const c of t.kids) { if (c.group) c.group.visible = false; this.hide(c); } }
  update(cam: THREE.PerspectiveCamera, h: number) {
    if (!this.top) return; this.frameNo++; this.want.length = 0; for (const t of this.live) t.group!.visible = false;
    cam.updateMatrixWorld(); this.vp.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.frustum.setFromProjectionMatrix(this.vp, THREE.WebGPUCoordinateSystem); this.eye.setFromMatrixPosition(cam.matrixWorld);
    this.visit(this.top, h / (2 * Math.tan((cam.fov * Math.PI) / 360)));
    this.want.sort((a, b) => b.e - a.e); for (const w of this.want) { if (this.busy >= 10) break; void this.load(w.t); }
    if (this.live.size > this.maxTiles) { const old = [...this.live].filter((t) => t.used < this.frameNo - 60).sort((a, b) => a.used - b.used); for (const t of old.slice(0, this.live.size - this.maxTiles)) this.free(t); }
    if (this.frameNo % 30 === 0) { const n = new Map<string, number>(); for (const t of this.live) if (t.group!.visible) for (const c of t.copy.split(';')) if (c.trim()) n.set(c.trim(), (n.get(c.trim()) ?? 0) + 1); this.box.lastElementChild!.textContent = [...n].sort((a, b) => b[1] - a[1]).map((x) => x[0]).join(' · '); }
  }
  get drawn() { let n = 0; for (const t of this.live) if (t.group!.visible) n += t.group!.children.length; return n; }
  get pending() { return this.busy + this.want.length; }
}
