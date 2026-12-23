// dev/dressing.html: every kind of street dressing in a row on a real street, or (?real) the recorded ones where they stand.
import './dev';
import { Tiles } from './textures';
import { Dressing, type Row } from './dressing';
import { Sight } from './chunks';

const W = window as any, q = W.city.query, T = await Tiles.load(), O = new URLSearchParams(location.search), X = +(O.get('x') ?? -1545), Z = +(O.get('z') ?? 150);
const at = (x: number, z: number): [number, number] => [X + x, Z + z], l = (x0: number, z0: number, x1: number, z1: number) => [at(x0, z0), at(x1, z1)];
const demo: Row[] = [
  { kind: 'jersey', p: l(-9, 0, -9, 12) }, { kind: 'water_barrier', p: l(-6.5, 0, -6.5, 12) }, { kind: 'barricade', p: [at(-3, 2), at(0, 2)], h: 180 }, { kind: 'panel', p: [at(3.5, 2)], h: 180 }, { kind: 'cones', p: l(-3, 5, 5, 5) }, { kind: 'drums', p: l(-3, 7.5, 6, 7.5) }, { kind: 'works_sign', p: [at(-3, 10)], h: 180 }, { kind: 'cabinet', p: [at(-0.5, 10)], h: 180 }, { kind: 'newspaper_box', p: [at(1.2, 10)], h: 180 }, { kind: 'hydrant', p: [at(2.4, 10)], h: 180 }, { kind: 'bench', p: [at(4.4, 10)], h: 180 }, { kind: 'bike_rack', p: [at(7, 10)], h: 180 },
  { kind: 'bed', p: [at(-8, -12), at(-1, -12), at(-1, -8), at(-8, -8)], edge: 'stone', edge_h: 0.45, plants: 'mixed', flower: '#d8302a' }, { kind: 'bed', p: [at(1, -12), at(7, -12), at(7, -9), at(1, -9)], edge: 'brick', plants: 'flowers', flower: '#f0c020' }, { kind: 'planter', p: [at(-6, -5.5), at(-3.5, -5.5)], flower: '#c03078' }, { kind: 'planter', p: [at(0, -5.5)], size: [2.4, 1, 0.6], h: 90, flower: '#ffffff' }, { kind: 'bollards', p: l(2, -5.5, 9, -5.5), chain: true },
  { kind: 'scaffold', p: l(-12, -32, 12, -32), size: [0, 0, 16], mesh: 'none' }, { kind: 'scaffold', p: l(12, -32, 12, -20), size: [0, 0, 16], mesh: '#2d6a46' }, { kind: 'fence', p: l(-12, -22, -3, -22) }, { kind: 'fence', p: l(-3, -22, 6, -22), mesh: '#1d5a36' }, { kind: 'flag', p: [at(-10, -16)], flag: 'us' }, { kind: 'flag', p: [at(-6, -16)], flag: 'utah' }, { kind: 'statue', p: [at(0, -17)], size: [0, 0, 7], h: 180 }, { kind: 'awning_tables', p: l(3, -16, 10, -16) }, { kind: 'string_lights', p: l(-12, -14, 12, -14), size: [0, 0, 5] }, { kind: 'crane', p: [at(20, -60)], size: [45, 0, 55], h: 230 }, { kind: 'kiosk', p: [at(9, 10)], h: 180 },
];
const d = O.has('real') ? await Dressing.load(T, q) : new Dressing(T, demo, q); W.view3.scene.add(d.root); const s = new Sight(); W.dressing = d; W.spot = [X, Z];
W.look = (x: number, y: number, z: number, a: number, b: number, c: number) => { const g = q.height(X, Z); W.view(X + x, g + y, Z + z, X + a, g + b, Z + c); };
const loop = () => { requestAnimationFrame(loop); s.update(W.view3.camera); d.update(s); }; loop(); W.__dress = true;
