// The city as a picture: everything visible that is not a car. One group; the lead's lighting reaches every material by itself.
import { T } from '../core/lang.ts';
import * as THREE from 'three/webgpu';
import type { BreakerState, Roadblock, V3 } from '../core/types';
import { CityData, fetchBin, loadCityData } from './cityQuery';
import { Sight } from './chunks';
import { Tiles } from './textures';
import { groundMesh } from './ground';
import { buildingsGeometry } from './buildings';
import { facadeMaterial } from './facade';
import { Flock, lampProp, propMaterial, signalProp, smallProp } from './props';
import { Blocks, Breakers, columns, fixedThings } from './places';
import { farLand } from './far';
import { Trees } from './trees';
import { grey, image } from './textures';
import { Dressing } from './dressing';
import { Landmarks } from './landmarks/landmarks';
import { by } from '../core/quality';

export class City {
  readonly root = new THREE.Group(); private sight = new Sight(); private parts: { update(s: Sight): void }[] = [];
  private breakers!: Breakers; private blocks!: Blocks; private trees!: Trees; dressing!: Dressing;
  /** The buildings modelled one by one; the generic mesh leaves their places empty. render/loadFields may give their roofs to the light with marks.patchRoofs(). */
  marks: Landmarks | null = null;
  private constructor(readonly query: CityData) { this.root.name = 'city'; }
  static async load(onProgress: (p: number, text: string) => void = () => {}): Promise<City> {
    onProgress(0, T('载入城市')); let done = 0; const step = <T>(p: Promise<T>) => p.then((v) => { onProgress(++done / 17, T('载入城市')); return v; });
    const [data, scene, gbin, bbin, at, tiles, tj, tb, leaf, cards, out, fbin, photo, slopes, yard, names] = await Promise.all([step(loadCityData('/city/')), step(fetch('/city/scene.json').then((r) => r.json())), step(fetchBin('/city/ground.bin')), step(fetchBin('/city/buildings.bin.gz')), step(fetchBin('/city/treesat.bin.gz')), step(Tiles.load()), step(fetch('/city/trees.json').then((r) => r.json())), step(fetchBin('/city/trees.bin')), step(image('/city/tex/leaf.png', false, false)), step(image('/city/tex/treecards.png', false, false)), step(fetch('/city/outskirts.json').then((r) => r.json())), step(fetchBin('/city/far.bin')), step(image(by('/city/tex/far_half.jpg', '/city/tex/far.jpg'), true, true)), step(image('/city/tex/far_n.jpg', false)), step(image(by('/city/tex/yard_half.jpg', '/city/tex/yard.jpg'), true, false)), step(grey(by('/city/tex/names_half.png', '/city/tex/names.png'), 0))]);
    const rc: (number[] | null)[] = scene.names.rects, rt = new THREE.DataTexture(Float32Array.from(rc.flatMap((r) => r ?? [0, 0, 0, 0])), rc.length, 1, THREE.RGBAFormat, THREE.FloatType); rt.needsUpdate = true; tiles.names = names; tiles.rects = rt; tiles.shape = scene.names.size[0] / scene.names.size[1];
    const c = new City(data), g = groundMesh(scene.ground, gbin, data, tiles, yard); c.root.add(...g.meshes); c.parts.push(...g.sets); const b = buildingsGeometry(bbin, data), bm = b.set.mesh(facadeMaterial(tiles, names, b.table), 'buildings'); c.root.add(bm); c.parts.push(b.set);
    const F = scene.furn, rows = (l: number[][], q: (r: number[]) => number[]) => Float32Array.from(l.flatMap(q)), kind = propMaterial(tiles, { inst: 'kind' }), put = (o: { mesh: THREE.Object3D; update(s: Sight): void }, name: string) => { o.mesh.name = name; c.root.add(o.mesh); c.parts.push(o); };
    put(new Flock(lampProp(), kind, rows(F.lamps, (r) => [r[0], r[1], r[2], r[3], r[4], r[4] === 1 ? 0 : 1, 0, 0]), by(230, 420), 6, by(160, 420)), 'lamps');
    put(new Flock(signalProp(), propMaterial(tiles, { inst: 'arm' }), rows(F.signals, (r) => [r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]]), by(260, 480), 10, by(60, 130)), 'signals');
    put(new Flock(smallProp(), kind, rows(F.small, (r) => [r[0], r[1], r[2], r[3], r[4], 1, r[5] ?? 0, r[6] ?? 0]), by(85, 150), 4, by(90, 240)), 'small');
    const fx = fixedThings(tiles, data, F); c.root.add(fx.mesh); c.parts.push(fx.set);
    const br = (c.breakers = new Breakers(tiles, data)); c.root.add(br.mesh); c.parts.push(br); c.blocks = new Blocks(tiles, data); put(c.blocks, 'roadblocks');
    const tr = new Trees(tj, tb, leaf, cards, at, out.trees, data, out.treeScale); const fl = farLand(fbin, out.far.m, out.far.rows, photo, slopes, data); c.root.add(fl.mesh); c.parts.push(fl.set); c.root.add(tr.root, columns(data)); c.trees = tr; const dr = (c.dressing = await Dressing.load(tiles, data)); c.root.add(dr.root); c.parts.push(dr);
    c.marks = await Landmarks.load(() => {}, (x, z) => data.height(x, z), tiles).catch((e) => { console.warn('landmarks', e); return null; }); if (c.marks) c.root.add(c.marks.root); onProgress(1, T('城市就绪'));
    return c;
  }
  private at = 1e9; private ex = 1e9; private ez = 1e9; private dx = 0; private dz = 0;
  /** What is in view is chosen anew after every few metres or degrees, one kind of thing a frame (all at once after a jump). */
  update(_dt: number, camera: THREE.PerspectiveCamera, _focus: V3): void {
    this.marks?.update(camera, _focus);
    const n = this.parts.length;
    this.trees.eye.value.setFromMatrixPosition(camera.matrixWorld); this.dressing.follow(this.trees.eye.value);
    if (this.sight.update(camera)) {
      this.trees.update(this.sight);   // at once: their coming and going is timed by the distance (trees.ts)
      const e = camera.matrixWorld.elements, jump = Math.abs(e[12] - this.ex) + Math.abs(e[14] - this.ez) > 25 || e[8] * this.dx + e[10] * this.dz < 0.8; this.ex = e[12]; this.ez = e[14]; this.dx = e[8]; this.dz = e[10];
      if (jump) { for (let i = 0; i < n; i++) this.parts[i].update(this.sight); this.at = 1e9; return; }
      if (this.at >= n) this.at = 0; else this.again = true;
    }
    if (this.at < n) { this.parts[this.at++].update(this.sight); if (this.at === n && this.again) { this.at = 0; this.again = false; } }
  }
  private again = false;
  setBreakers(b: BreakerState[]): void { this.breakers.set(b); }
  setRoadblocks(b: Roadblock[]): void { this.blocks.set(b, this.sight); }
}
