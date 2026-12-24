// dev/edit.html: the map editor. The city itself under the game's renderer, seen from above; what one puts down, moves or takes away is written to
// public/city/edits.json (city/edits.ts), which the game lays over the baked city. How to use it: docs/MAP_EDITOR.md.
import * as THREE from 'three/webgpu';
import './editor.css';
import './devData';
import { LANG } from '../core/lang';
import { View, makeRenderer } from '../render/view';
import { Sky } from '../render/sky';
import { loadFieldData } from '../render/loadFields';
import { City } from './city';
import type { Row } from './dressing';
import { loadEdits, sameThing, writeEdits, type Edits, type LampEdit, type TreeEdit } from './edits';

type P2 = [number, number];
const t = (zh: string, en: string) => (LANG === 'zh' ? zh : en), W = window as any, $ = <T extends HTMLElement>(s: string) => document.querySelector(s) as T;
document.body.insertAdjacentHTML('beforeend', `<div id="view"></div><canvas id="over"></canvas>
<div id="top" class="panel"><h1>${t('地图编辑器', 'Map editor')}</h1><select id="go"></select><button id="tilt">${t('斜着看', 'Tilt view')}</button><button id="marks" class="on">${t('显示标记', 'Markers')}</button><span class="gap"></span><button id="undo">${t('撤销', 'Undo')}</button><button id="redo">${t('重做', 'Redo')}</button><button id="play">${t('进游戏看', 'Open in game')}</button><button id="save">${t('保存', 'Save')}</button></div>
<div id="tools" class="panel"></div><div id="props" class="panel"></div><div id="map" class="panel"><canvas width="472" height="400"></canvas></div><div id="tip" class="panel"></div><div id="say"></div>`);

// ------------------------------------------------------------------ what can be put down
interface Tool { id: string; name: string; way: 'point' | 'line' | 'area' | 'tree' | 'lamp'; row?: Partial<Row>; tree?: Partial<TreeEdit>; k?: number }
const TOOLS: [string, Tool[]][] = [
  [t('花坛和地面', 'Beds and ground'), [
    { id: 'bed', name: t('花坛', 'Flower bed'), way: 'area', row: { kind: 'bed', edge: 'stone', edge_h: 0.4, plants: 'mixed', flower: '#c8323c' } }, { id: 'planter', name: t('花盆', 'Planter'), way: 'point', row: { kind: 'planter', size: [1.2, 1.2, 0.9], plants: 'shrubs', flower: '#c8323c' } },
    { id: 'lawn', name: t('草坪', 'Lawn'), way: 'area', row: { kind: 'cover', col: 'lawn' } }, { id: 'stones', name: t('碎石地', 'River stones'), way: 'area', row: { kind: 'cover', col: 'stones' } }]],
  [t('树', 'Trees'), [
    { id: 'tree0', name: t('阔叶树', 'Broadleaf'), way: 'tree', tree: { s: 0, h: 9, r: 3.4, hue: 0.45 } }, { id: 'tree1', name: t('高瘦树', 'Tall tree'), way: 'tree', tree: { s: 1, h: 13, r: 2.4, hue: 0.4 } }, { id: 'tree2', name: t('松树', 'Spruce'), way: 'tree', tree: { s: 2, h: 11, r: 2.6, hue: 0 } }]],
  [t('路灯', 'Lamps'), [
    { id: 'lamp0', name: t('长臂路灯', 'Street lamp'), way: 'lamp', k: 0 }, { id: 'lamp1', name: t('人行道灯', 'Pavement lamp'), way: 'lamp', k: 1 }, { id: 'lamp2', name: t('木杆路灯', 'Wooden pole'), way: 'lamp', k: 2 }, { id: 'lamp3', name: t('五球灯', 'Five globes'), way: 'lamp', k: 3 }, { id: 'string', name: t('灯串', 'String lights'), way: 'line', row: { kind: 'string_lights', size: [0, 0, 5] } }]],
  [t('人行道', 'Pavement'), [
    { id: 'bench', name: t('长椅', 'Bench'), way: 'point', row: { kind: 'bench', h: 0 } }, { id: 'bike_rack', name: t('停车架', 'Bike rack'), way: 'point', row: { kind: 'bike_rack', h: 0 } }, { id: 'hydrant', name: t('消防栓', 'Hydrant'), way: 'point', row: { kind: 'hydrant', h: 0 } }, { id: 'tables', name: t('咖啡桌', 'Café table'), way: 'point', row: { kind: 'tables' } },
    { id: 'awning_tables', name: t('一排餐桌', 'Row of tables'), way: 'line', row: { kind: 'awning_tables' } }, { id: 'newspaper_box', name: t('报箱', 'News box'), way: 'point', row: { kind: 'newspaper_box', h: 0 } }, { id: 'map_board', name: t('地图牌', 'Map board'), way: 'point', row: { kind: 'map_board', h: 0 } }, { id: 'kiosk', name: t('灯箱', 'Lit board'), way: 'point', row: { kind: 'kiosk', h: 0 } },
    { id: 'cabinet', name: t('电箱', 'Cabinet'), way: 'point', row: { kind: 'cabinet', h: 0 } }, { id: 'flag', name: t('旗杆', 'Flagpole'), way: 'point', row: { kind: 'flag', h: 0, flag: 'us' } }, { id: 'statue', name: t('雕像', 'Statue'), way: 'point', row: { kind: 'statue', h: 0, size: [0, 0, 6] } }, { id: 'fountain', name: t('喷泉', 'Fountain'), way: 'point', row: { kind: 'fountain', size: [6, 6, 2] } }]],
  [t('围栏和路障', 'Fences and barriers'), [
    { id: 'railing', name: t('栏杆', 'Railing'), way: 'line', row: { kind: 'fence', form: 'railing', size: [0, 0.2, 1.1], col: '#1c1a1a', mesh: 'none' } }, { id: 'fence', name: t('工地围网', 'Site fence'), way: 'line', row: { kind: 'fence', size: [0, 0.2, 2], mesh: 'none' } }, { id: 'low_wall', name: t('矮墙', 'Low wall'), way: 'line', row: { kind: 'low_wall', size: [0.3, 0.9], col: '#8d8576' } }, { id: 'bollards', name: t('矮柱', 'Bollards'), way: 'line', row: { kind: 'bollards', chain: false } },
    { id: 'jersey', name: t('水泥护栏', 'Jersey barrier'), way: 'line', row: { kind: 'jersey' } }, { id: 'barricade', name: t('拒马', 'Barricades'), way: 'line', row: { kind: 'barricade' } }, { id: 'cones', name: t('路锥', 'Cones'), way: 'line', row: { kind: 'cones' } }, { id: 'drums', name: t('路障桶', 'Drums'), way: 'line', row: { kind: 'drums' } }, { id: 'works_sign', name: t('施工牌', 'Works sign'), way: 'point', row: { kind: 'works_sign', h: 0 } }]],
];
const ALL = TOOLS.flatMap((g) => g[1]), AREA = ['bed', 'cover'], LINE = ['fence', 'low_wall', 'bollards', 'jersey', 'water_barrier', 'barricade', 'cones', 'drums', 'panel', 'awning_tables', 'string_lights', 'scaffold', 'steps'], TURN = ['bench', 'bike_rack', 'cycle_stands', 'hydrant', 'newspaper_box', 'map_board', 'kiosk', 'cabinet', 'flag', 'statue', 'sculpture', 'works_sign', 'crane', 'planter', 'banner'];
const OTHER: Record<string, string> = { cycle_stands: t('自行车架', 'Cycle stands'), steps: t('台阶', 'Steps'), sculpture: t('雕塑', 'Sculpture'), panel: t('告示板', 'Panel'), greens: t('植物', 'Plants'), banner: t('灯杆旗', 'Banner'), scaffold: t('脚手架', 'Scaffold'), crane: t('塔吊', 'Crane'), water_barrier: t('水马', 'Water barrier'), cover: t('地面', 'Ground cover'), fence: t('围栏', 'Fence') };
const nameOf = (kind: string) => OTHER[kind] ?? ALL.find((x) => x.row?.kind === kind)?.name ?? kind;
const LAMP = [0, 1, 2, 3].map((k) => ALL.find((x) => x.way === 'lamp' && x.k === k)!.name), TREE = [0, 1, 2].map((s) => ALL.find((x) => x.tree?.s === s)!.name);

// ------------------------------------------------------------------ the city
const say = (text: string, bad = false) => { const e = $('#say'); e.textContent = text; e.className = 'on' + (bad ? ' bad' : ''); clearTimeout(W.__say); if (!/…$/.test(text)) W.__say = setTimeout(() => (e.className = ''), bad ? 5000 : 1800); };
say(t('正在载入城市…', 'Loading the city…'));
const renderer = await makeRenderer($('#view')), [data, sky, city, first] = await Promise.all([loadFieldData(), Sky.load(), City.load(), loadEdits()]), q = city.query, baked = city.baked!, TREES = city.treeList();
city.marks?.patchRoofs(data as any, await fetch('/city/landmarks/outlines.json').then((r) => r.json()));
const view = new View(renderer, data, sky), cam = view.camera; view.scene.add(city.root); view.setTier('day'); const STOPS = (q.json.pois as any[]).filter((p) => p.kind === 'stop'), PLACES = (q.json.pois as any[]).filter((p) => p.kind !== 'stop');

let E: Edits = structuredClone(first), saved = writeEdits(E); const past: string[] = [], next: string[] = [];
const id = () => Math.random().toString(36).slice(2, 10), r2 = (v: number) => Math.round(v * 100) / 100, near = (a: number, b: number, c: number, d: number) => Math.abs(a - c) < 0.06 && Math.abs(b - d) < 0.06;

/** Anything one can take hold of. own: put there (or changed) by people; else it is the bake's and is hidden and copied when it changes. */
interface Item { type: 'thing' | 'tree' | 'lamp' | 'stop'; own: boolean; i: number; p: P2[]; name: string; kind: string }
const pts = (r: Row): P2[] => r.p;
let items: Item[] = [];
function list() {
  items = [];
  baked.things.forEach((r, i) => { if (!E.hide.things.some((h) => sameThing(r, h))) items.push({ type: 'thing', own: false, i, p: pts(r), name: nameOf(r.kind), kind: r.kind }); });
  E.things.forEach((r, i) => items.push({ type: 'thing', own: true, i, p: pts(r), name: nameOf(r.kind), kind: r.kind }));
  const T = new Set(E.hide.trees.map((h) => `${Math.round(h[0] * 10)}|${Math.round(h[1] * 10)}`)); TREES.forEach((r, i) => { if (!T.size || ![-1, 0, 1].some((a) => [-1, 0, 1].some((b) => T.has(`${Math.round(r[0] * 10) + a}|${Math.round(r[1] * 10) + b}`))) || !E.hide.trees.some((h) => near(r[0], r[1], h[0], h[1]))) items.push({ type: 'tree', own: false, i, p: [[r[0], r[1]]], name: TREE[r[2]], kind: 'tree' }); });
  E.trees.forEach((r, i) => items.push({ type: 'tree', own: true, i, p: [[r.x, r.z]], name: TREE[r.s], kind: 'tree' }));
  const L = baked.lamps; for (let i = 0; i < L.length; i += 8) if (!E.hide.lamps.some((h) => near(L[i], L[i + 2], h[0], h[1]))) items.push({ type: 'lamp', own: false, i, p: [[L[i], L[i + 2]]], name: LAMP[L[i + 4]], kind: 'lamp' });
  E.lamps.forEach((r, i) => items.push({ type: 'lamp', own: true, i, p: [[r.x, r.z]], name: LAMP[r.k], kind: 'lamp' }));
  STOPS.forEach((s, i) => { const m = E.stops.find((x) => near(x.from[0], x.from[1], s.x, s.z)); items.push({ type: 'stop', own: !!m, i, p: [m ? m.to : [s.x, s.z]], name: t('乘客上车点', 'Pick-up place'), kind: 'stop' }); });
}
list();
let tool: Tool | null = null, draft: P2[] = [], turnNew = 0, picked: Item | null = null, over: Item | null = null, marks = true;

/** The same thing as people's own: what is the bake's is hidden and copied. */
function own(o: Item): Item {
  if (o.own) return o; let i = 0;
  if (o.type === 'thing') { const r = baked.things[o.i]; E.hide.things.push({ kind: r.kind, p: r.p.map((p): P2 => [...p]) }); i = E.things.push({ ...structuredClone(r), id: id() }) - 1; }
  else if (o.type === 'tree') { const r = TREES[o.i]; E.hide.trees.push([r2(r[0]), r2(r[1])]); i = E.trees.push({ id: id(), x: r2(r[0]), z: r2(r[1]), s: r[2], h: r2(r[3]), r: r2(r[4]), hue: r2(r[5]), turn: r2(r[6]) }) - 1; }
  else if (o.type === 'lamp') { const L = baked.lamps, k = o.i; E.hide.lamps.push([r2(L[k]), r2(L[k + 2]), L[k + 4], r2(L[k + 3])]); i = E.lamps.push({ id: id(), x: r2(L[k]), z: r2(L[k + 2]), k: L[k + 4], turn: r2(L[k + 3]) }) - 1; }
  else { const s = STOPS[o.i]; E.stops.push({ from: [s.x, s.z], to: [s.x, s.z] }); return { ...o, own: true }; }
  return { ...o, own: true, i };
}
/** The row people's thing is kept as. */
const body = (o: Item): any => (o.type === 'thing' ? (o.own ? E.things[o.i] : baked.things[o.i]) : o.type === 'tree' ? (o.own ? E.trees[o.i] : { x: TREES[o.i][0], z: TREES[o.i][1], s: TREES[o.i][2], h: TREES[o.i][3], r: TREES[o.i][4], hue: TREES[o.i][5], turn: TREES[o.i][6] }) : o.type === 'lamp' ? (o.own ? E.lamps[o.i] : { x: baked.lamps[o.i], z: baked.lamps[o.i + 2], k: baked.lamps[o.i + 4], turn: baked.lamps[o.i + 3] }) : null);
function place(o: Item, p: P2[]) {
  const P = p.map(([x, z]): P2 => [r2(x), r2(z)]);
  if (o.type === 'thing') { const r = E.things[o.i], dx = P[0][0] - r.p[0][0], dz = P[0][1] - r.p[0][1]; r.p = P; if (r.s) r.s = r.s.map((v, i) => (i % 4 === 0 ? Math.round(v + dx * 10) : i % 4 === 1 ? Math.round(v + dz * 10) : v)); }
  else if (o.type === 'stop') { const s = STOPS[o.i], m = E.stops.find((x) => near(x.from[0], x.from[1], s.x, s.z))!; m.to = P[0]; } else { const r = body(o); r.x = P[0][0]; r.z = P[0][1]; }
}
const PART = { thing: 'things', tree: 'trees', lamp: 'lamps' } as const;
/** One change, that can be taken back. */
function change(type: Item['type'], work: () => void) { const was = writeEdits(E); work(); if (writeEdits(E) === was) return; past.push(was); if (past.length > 200) past.shift(); next.length = 0; show(type); }
function show(type: Item['type'] | 'all') { for (const k of ['thing', 'tree', 'lamp'] as const) if (type === k || type === 'all') city.relay(E, PART[k]); list(); touch(); head(); }
function back(from: string[], to: string[]) { const s = from.pop(); if (!s) return; to.push(writeEdits(E)); E = JSON.parse(s); picked = null; show('all'); props(); }
const reselect = (o: Item) => { picked = items.find((x) => x.own && x.type === o.type && x.i === o.i) ?? null; props(); };
function remove(o: Item) {
  if (o.type === 'stop') { say(t('上车点只能移动，不能删除', 'A pick-up place can be moved, not removed'), true); return; }
  change(o.type, () => { if (!o.own) { own(o); (o.type === 'thing' ? E.things : o.type === 'tree' ? E.trees : E.lamps).pop(); } else (o.type === 'thing' ? E.things : o.type === 'tree' ? E.trees : E.lamps).splice(o.i, 1); }); picked = null; props();
}
function copy(o: Item) {
  if (o.type === 'stop') return; const d = 3; let n = 0; change(o.type, () => { const r = structuredClone(body(o)); r.id = id(); if (o.type === 'thing') { delete r.s; r.p = r.p.map(([x, z]: P2): P2 => [r2(x + d), r2(z + d)]); n = E.things.push(r) - 1; } else { r.x = r2(r.x + d); r.z = r2(r.z + d); n = (o.type === 'tree' ? E.trees : E.lamps).push(r as never) - 1; } }); reselect({ ...o, own: true, i: n });
}

// ------------------------------------------------------------------ the camera: a point on the ground, how far, how steep
const at = { x: -1500, z: 160, d: 170, pitch: 1.5, yaw: 0 }; let awake = 0; const touch = () => { awake = performance.now(); };
{ const h = location.hash.slice(1).split(',').map(Number); if (h.length >= 2 && h.every(Number.isFinite)) { at.x = h[0]; at.z = h[1]; at.d = h[2] || 170; } }
const canvas = $<HTMLCanvasElement>('#over'), g = canvas.getContext('2d')!, v3 = new THREE.Vector3(), focus = { x: 0, y: 0, z: 0 }; let w = 0, h = 0, dpr = 1;
function resize() { w = innerWidth; h = innerHeight; dpr = devicePixelRatio || 1; view.resize(Math.round(w * dpr), Math.round(h * dpr)); canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); touch(); } addEventListener('resize', resize);
function aim() {
  const b = q.bounds; at.x = Math.min(b.x1, Math.max(b.x0, at.x)); at.z = Math.min(b.z1, Math.max(b.z0, at.z)); at.d = Math.min(700, Math.max(12, at.d)); at.pitch = Math.min(1.55, Math.max(0.2, at.pitch)); const y = q.height(at.x, at.z), c = Math.cos(at.pitch), s = Math.sin(at.pitch);
  cam.position.set(at.x - Math.sin(at.yaw) * c * at.d, y + s * at.d, at.z + Math.cos(at.yaw) * c * at.d); cam.position.y = Math.max(cam.position.y, q.height(cam.position.x, cam.position.z) + 2); cam.up.set(Math.sin(at.yaw), 0, -Math.cos(at.yaw)).multiplyScalar(s > 0.95 ? 1 : 0).add(v3.set(0, s > 0.95 ? 0 : 1, 0)); cam.lookAt(at.x, y, at.z);
  const n = at.pitch < 1.2 ? Math.max(0.3, at.d * Math.min(0.72, (0.94 * s) / Math.sin(Math.min(1.57, at.pitch + (cam.fov * Math.PI) / 360)))) : 0.3; if (Math.abs(cam.near - n) > 0.01) { cam.near = n; cam.updateProjectionMatrix(); } cam.updateMatrixWorld();   // (seen aslant: houses before the place are cut away)
}
const toScreen = (x: number, z: number, up = 0): [number, number] | null => { v3.set(x, q.height(x, z) + up, z).project(cam); return v3.z > 1 || v3.z < -1 ? null : [(v3.x * 0.5 + 0.5) * w, (0.5 - v3.y * 0.5) * h]; };
/** The place on the ground under a point of the screen. */
function ground(px: number, py: number): P2 { v3.set((px / w) * 2 - 1, 1 - (py / h) * 2, 0.5).unproject(cam).sub(cam.position).normalize(); const e = cam.position; let x = at.x, z = at.z; for (let k = 0; k < 8; k++) { const s = Math.min(1500, Math.max(0, (q.height(x, z) - e.y) / Math.min(-0.02, v3.y))); x = e.x + v3.x * s; z = e.z + v3.z * s; } return [x, z]; }
const reach = () => at.d * (at.pitch > 1.2 ? 1.1 : 2) + 20, areaOf = (o: Item) => AREA.includes(o.kind) && o.p.length > 2;
function hit(px: number, py: number): Item | null {
  let best: Item | null = null, bd = 13; const R = reach(), [gx, gz] = ground(px, py);
  for (const o of items) {
    if (!o.p.some((p) => Math.abs(p[0] - at.x) < R && Math.abs(p[1] - at.z) < R)) continue; let d = 1e9;
    if (areaOf(o)) { let c = false; for (let i = 0, j = o.p.length - 1; i < o.p.length; j = i++) if (o.p[i][1] > gz !== o.p[j][1] > gz && gx < ((o.p[j][0] - o.p[i][0]) * (gz - o.p[i][1])) / (o.p[j][1] - o.p[i][1]) + o.p[i][0]) c = !c; if (c) d = 9; }
    const S = o.p.map((p) => toScreen(p[0], p[1])); if (LINE.includes(o.kind)) for (let i = 1; i < S.length; i++) { const a = S[i - 1], b = S[i]; if (!a || !b) continue; const dx = b[0] - a[0], dy = b[1] - a[1], u = Math.max(0, Math.min(1, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy || 1))); d = Math.min(d, Math.hypot(a[0] + dx * u - px, a[1] + dy * u - py)); }
    for (const s of S) if (s) d = Math.min(d, Math.hypot(s[0] - px, s[1] - py)); if (d < bd) { bd = d; best = o; }
  } return best;
}

// ------------------------------------------------------------------ the drawing over the picture
const COL = { thing: '#ffd166', tree: '#7be495', lamp: '#fff3c4', stop: '#29ccff' };
function path(p: P2[], close: boolean) { g.beginPath(); let on = false; for (const [x, z] of p) { const s = toScreen(x, z, 0.3); if (!s) continue; if (on) g.lineTo(s[0], s[1]); else g.moveTo(s[0], s[1]); on = true; } if (close) g.closePath(); }
function draw() {
  g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h); const R = reach();
  if (marks) for (const o of items) {
    const [x, z] = o.p[0]; if (Math.abs(x - at.x) > R || Math.abs(z - at.z) > R || o === picked) continue; if (o.type !== 'stop' && at.d > 330) continue; g.strokeStyle = g.fillStyle = COL[o.type]; g.globalAlpha = o.own ? 1 : 0.55; g.lineWidth = o.own ? 2 : 1.2;
    if (o.type === 'thing' && o.p.length > 1 && (areaOf(o) || LINE.includes(o.kind))) { path(o.p, areaOf(o)); g.stroke(); } else for (const p of o.p) { const s = toScreen(p[0], p[1], 0.3); if (!s) continue; g.beginPath(); g.arc(s[0], s[1], o.type === 'stop' ? 6 : 3.2, 0, 7); if (o.own || o.type === 'stop') g.fill(); else g.stroke(); }
  } g.globalAlpha = 1;
  for (const o of [over, picked]) if (o) {
    const P = drag?.o === o && drag.p ? drag.p : o.p; g.strokeStyle = o === picked ? '#fff' : COL[o.type]; g.lineWidth = 2.5; if (P.length > 1 && (areaOf(o) || LINE.includes(o.kind))) { path(P, areaOf(o)); g.stroke(); }
    for (const p of P) { const s = toScreen(p[0], p[1], 0.3); if (!s) continue; g.beginPath(); if (o === picked && P.length > 1) { g.fillStyle = '#29ccff'; g.rect(s[0] - 5, s[1] - 5, 10, 10); g.fill(); } else g.arc(s[0], s[1], 10, 0, 7); g.stroke(); }
    if (o === picked && turnable(o)) { const s = toScreen(P[0][0], P[0][1], 0.3), e = tip(P[0], turnOf(o)); if (s && e) { g.beginPath(); g.moveTo(s[0], s[1]); g.lineTo(e[0], e[1]); g.stroke(); g.beginPath(); g.fillStyle = '#ff8a3d'; g.arc(e[0], e[1], 7, 0, 7); g.fill(); g.stroke(); } }
  }
  if (tool) { g.strokeStyle = g.fillStyle = '#29ccff'; g.lineWidth = 2; if (draft.length) { const p = [...draft, mouse]; path(p, tool.way === 'area' && p.length > 2); g.stroke(); for (const d of draft) { const s = toScreen(d[0], d[1], 0.3); if (s) { g.beginPath(); g.arc(s[0], s[1], 4, 0, 7); g.fill(); } } } const s = toScreen(mouse[0], mouse[1], 0.3); if (s) { g.beginPath(); g.arc(s[0], s[1], 7, 0, 7); g.stroke(); if (tool.way === 'point' || tool.way === 'lamp') { const e = tip(mouse, turnNew); if (e) { g.beginPath(); g.moveTo(s[0], s[1]); g.lineTo(e[0], e[1]); g.stroke(); } } } }
}
/** Which way a thing looks, as an angle clockwise from north; a lamp's arm, else a thing's front. */
const turnable = (o: Item) => (o.type === 'lamp' && [0, 2].includes(body(o).k)) || (o.type === 'thing' && TURN.includes(o.kind)), turnOf = (o: Item): number => (drag?.o === o && drag.turn !== undefined ? drag.turn : o.type === 'lamp' ? body(o).turn : Math.PI + (((body(o).h ?? 0) * Math.PI) / 180));
const tip = (p: P2, a: number) => { const l = at.d * 0.055 + 1; return toScreen(p[0] + Math.sin(a) * l, p[1] - Math.cos(a) * l, 0.3); };
const deg = (a: number) => { const v = Math.round((((a - Math.PI) * 180) / Math.PI) % 360); return v < 0 ? v + 360 : v; };
function setTurn(o: Item, a: number) { const r = body(o); if (o.type === 'lamp') r.turn = r2(a); else r.h = deg(a); }

// ------------------------------------------------------------------ the mouse
let mouse: P2 = [at.x, at.z], drag: { how: 'pan' | 'look' | 'move' | 'corner' | 'turn'; o?: Item; k?: number; from: P2; px: number; py: number; far: boolean; p?: P2[]; turn?: number } | null = null;
const grab = (e: PointerEvent): typeof drag => {
  const b = { from: ground(e.clientX, e.clientY), px: e.clientX, py: e.clientY, far: false }; if (e.button === 2) return { ...b, how: 'look' }; if (e.button === 1) return { ...b, how: 'pan' };
  if (picked) { if (turnable(picked)) { const s = tip(picked.p[0], turnOf(picked)); if (s && Math.hypot(s[0] - e.clientX, s[1] - e.clientY) < 13) return { ...b, how: 'turn', o: picked }; } if (picked.p.length > 1) { const k = picked.p.findIndex((p) => { const s = toScreen(p[0], p[1], 0.3); return s && Math.hypot(s[0] - e.clientX, s[1] - e.clientY) < 11; }); if (k >= 0) return { ...b, how: 'corner', o: picked, k }; } }
  const o = hit(e.clientX, e.clientY); return o && !tool ? { ...b, how: 'move', o } : { ...b, how: 'pan' };
};
canvas.addEventListener('contextmenu', (e) => e.preventDefault());
canvas.addEventListener('pointerdown', (e) => { (document.activeElement as HTMLElement)?.blur?.(); try { canvas.setPointerCapture(e.pointerId); } catch { /* not a real pointer */ } drag = grab(e); if (drag?.o && drag.o !== picked) { picked = drag.o; props(); } touch(); });
canvas.addEventListener('pointermove', (e) => {
  mouse = ground(e.clientX, e.clientY); touch(); if (!drag) { over = tool ? null : hit(e.clientX, e.clientY); canvas.style.cursor = tool ? 'crosshair' : over ? 'pointer' : 'grab'; return; }
  if (!drag.far && Math.hypot(e.clientX - drag.px, e.clientY - drag.py) < 4) return; drag.far = true; const dx = mouse[0] - drag.from[0], dz = mouse[1] - drag.from[1];
  if (drag.how === 'pan') { at.x -= dx; at.z -= dz; aim(); drag.from = ground(e.clientX, e.clientY); } else if (drag.how === 'look') { at.yaw += (e.clientX - drag.px) * 0.006; at.pitch += (e.clientY - drag.py) * 0.005; drag.px = e.clientX; drag.py = e.clientY; aim(); }
  else if (drag.how === 'move') drag.p = drag.o!.p.map(([x, z]): P2 => [x + dx, z + dz]); else if (drag.how === 'corner') drag.p = drag.o!.p.map((p, k): P2 => (k === drag!.k ? mouse : p)); else { const c = drag.o!.p[0]; let a = Math.atan2(mouse[0] - c[0], c[1] - mouse[1]); if (e.shiftKey) a = Math.round(a / (Math.PI / 12)) * (Math.PI / 12); drag.turn = a; }
});
canvas.addEventListener('pointerup', (e) => {
  const d = drag; drag = null; touch(); if (!d) return;
  if (d.far) { if (d.o && (d.p || d.turn !== undefined)) { let n = d.o; change(d.o.type, () => { n = own(d.o!); if (d.p) place(n, d.p); else setTurn(n, d.turn!); }); reselect(n); } location.replace('#' + [at.x, at.z, at.d].map((v) => v.toFixed(0)).join()); return; }
  if (e.button === 2) { if (tool) { if (draft.length) finish(); else use(null); } return; } if (e.button) return;
  if (!tool) { picked = d.o ?? null; props(); return; } const p: P2 = [r2(d.from[0]), r2(d.from[1])];
  if (tool.way === 'line' || tool.way === 'area') { const s = draft[0] && toScreen(draft[0][0], draft[0][1], 0.3); if (tool.way === 'area' && draft.length > 2 && s && Math.hypot(s[0] - e.clientX, s[1] - e.clientY) < 12) finish(); else { draft.push(p); hint(); } return; } put([p]);
});
canvas.addEventListener('dblclick', () => { if (tool && draft.length) { draft.pop(); finish(); } });
canvas.addEventListener('wheel', (e) => { e.preventDefault(); const a = ground(e.clientX, e.clientY); at.d *= Math.exp(e.deltaY * 0.0012); aim(); const b = ground(e.clientX, e.clientY); at.x += a[0] - b[0]; at.z += a[1] - b[1]; aim(); touch(); }, { passive: false });
function finish() { const n = tool!.way === 'area' ? 3 : 2; if (draft.length < n) { say(t(`至少要点 ${n} 个点`, `At least ${n} points`), true); return; } const p = draft; draft = []; put(p); }
function put(p: P2[]) {
  const T = tool!, type = T.way === 'tree' || T.way === 'lamp' ? T.way : 'thing'; let i = 0;
  change(type, () => {
    if (T.way === 'tree') { const k = 0.85 + Math.random() * 0.3; i = E.trees.push({ id: id(), x: p[0][0], z: p[0][1], s: T.tree!.s!, h: r2(T.tree!.h! * k), r: r2(T.tree!.r! * k), hue: r2(T.tree!.s === 2 ? 0 : Math.min(1, Math.max(0, T.tree!.hue! + (Math.random() - 0.5) * 0.5))), turn: r2(Math.random() * 6.28) }) - 1; }
    else if (T.way === 'lamp') i = E.lamps.push({ id: id(), x: p[0][0], z: p[0][1], k: T.k!, turn: r2(turnNew) } as LampEdit) - 1; else { const r: any = { id: id(), ...structuredClone(T.row), p }; if ('h' in r) r.h = deg(turnNew); i = E.things.push(r) - 1; }
  }); reselect({ type, own: true, i, p, name: '', kind: '' }); hint();
}
addEventListener('keydown', (e) => {
  if ((e.target as Partial<HTMLElement>).matches?.('input:not([type=range]):not([type=color])')) return; const c = e.ctrlKey || e.metaKey, k = e.key.toLowerCase();
  if (c && k === 'z') { e.preventDefault(); if (e.shiftKey) back(next, past); else back(past, next); } else if (c && k === 'y') { e.preventDefault(); back(next, past); } else if (c && k === 's') { e.preventDefault(); void save(); } else if (c && k === 'd' && picked) { e.preventDefault(); copy(picked); } else if (c) return;
  else if (k === 'escape') { if (draft.length) { draft = []; hint(); } else if (tool) use(null); else { picked = null; props(); } } else if (k === 'enter' && draft.length) finish(); else if ((k === 'delete' || k === 'backspace') && picked) remove(picked);
  else if (k === 'q' || k === 'e') { const s = (k === 'q' ? -1 : 1) * (Math.PI / 12); if (tool) turnNew += s; else if (picked && turnable(picked)) { let n = picked; const a = turnOf(n) + s; change(n.type, () => { n = own(n); setTurn(n, a); }); reselect(n); } }
  else { const s = at.d * 0.08, m: Record<string, P2> = { w: [0, -s], s: [0, s], a: [-s, 0], d: [s, 0], arrowup: [0, -s], arrowdown: [0, s], arrowleft: [-s, 0], arrowright: [s, 0] }, v = m[k]; if (!v) return; const co = Math.cos(at.yaw), si = Math.sin(at.yaw); at.x += v[0] * co - v[1] * si; at.z += v[0] * si + v[1] * co; aim(); } touch();
});

// ------------------------------------------------------------------ the panels
$('#tools').innerHTML = `<button id="hand" class="on" style="width:100%">${t('选择和移动', 'Select and move')}</button>` + TOOLS.map(([n, L]) => `<h2>${n}</h2><div class="grid">${L.map((x) => `<button data-tool="${x.id}">${x.name}</button>`).join('')}</div>`).join('');
$('#tools').addEventListener('click', (e) => { const b = (e.target as HTMLElement).closest('button'); if (b) use(ALL.find((x) => x.id === b.dataset.tool) ?? null); });
function use(x: Tool | null) { tool = x; draft = []; over = null; if (x) { picked = null; props(); } document.querySelectorAll<HTMLElement>('#tools button').forEach((b) => b.classList.toggle('on', x ? b.dataset.tool === x.id : b.id === 'hand')); canvas.style.cursor = x ? 'crosshair' : 'grab'; hint(); touch(); }
function hint() {
  $('#tip').textContent = !tool ? t('左键点选或拖动物件，拖空地移动地图；滚轮缩放，右键拖动转视角。Q/E 旋转，Delete 删除，Ctrl+D 复制。', 'Click or drag things; drag the ground to move the map. Wheel: zoom, right drag: turn the view. Q/E turn, Delete removes, Ctrl+D copies.')
    : tool.way === 'line' || tool.way === 'area' ? (draft.length ? t(`已点 ${draft.length} 个点。双击、回车或右键完成，Esc 取消。`, `${draft.length} points. Double click, Enter or right click to finish, Esc to drop.`) : tool.way === 'area' ? t(`${tool.name}：沿着边缘一个个点出形状。`, `${tool.name}: click round its edge, corner by corner.`) : t(`${tool.name}：沿着走向一个个点。`, `${tool.name}: click along its line.`))
    : t(`${tool.name}：点一下放一个。Q/E 先转好方向，Esc 结束。`, `${tool.name}: click to put one down. Q/E turn it first, Esc ends.`);
}
interface Field { k: string; name: string; lo?: number; hi?: number; step?: number; of?: [string, string][]; colour?: string; get?: (r: any) => any; set?: (r: any, v: any) => void }
const sz = (i: number, d: number) => ({ get: (r: any) => r.size?.[i] ?? d, set: (r: any, v: number) => { const s = [...(r.size ?? [])]; while (s.length <= i) s.push(0); s[i] = v; r.size = s; } });
function fields(o: Item): Field[] {
  if (o.type === 'tree') return [{ k: 's', name: t('种类', 'Kind'), of: TREE.map((n, i) => [String(i), n]), get: (r) => String(r.s), set: (r, v) => (r.s = +v) }, { k: 'h', name: t('高度 米', 'Height m'), lo: 2, hi: 28, step: 0.5 }, { k: 'r', name: t('树冠 米', 'Crown m'), lo: 0.8, hi: 9, step: 0.1 }, { k: 'hue', name: t('秋色', 'Autumn'), lo: 0, hi: 1, step: 0.05 }];
  if (o.type === 'lamp') return [{ k: 'k', name: t('种类', 'Kind'), of: LAMP.map((n, i) => [String(i), n]), get: (r) => String(r.k), set: (r, v) => (r.k = +v) }];
  if (o.type === 'stop') return []; const r = body(o), K = o.kind, F: Field[] = [];
  if (TURN.includes(K)) F.push({ k: 'h', name: t('朝向 度', 'Turn °'), lo: 0, hi: 359, step: 1, get: (x) => (((x.h ?? 0) % 360) + 360) % 360 });
  if (K === 'bed') F.push({ k: 'plants', name: t('植物', 'Plants'), of: [['mixed', t('混种', 'Mixed')], ['flowers', t('花', 'Flowers')], ['shrubs', t('灌木', 'Shrubs')], ['grass', t('观赏草', 'Grasses')], ['none', t('只有土', 'Bare soil')]] }, { k: 'edge', name: t('边沿', 'Edge'), of: [['stone', t('石', 'Stone')], ['concrete', t('水泥', 'Concrete')], ['brick', t('砖', 'Brick')], ['none', t('无', 'None')]] }, { k: 'edge_h', name: t('边高 米', 'Edge m'), lo: 0.1, hi: 1.2, step: 0.05, get: (x) => x.edge_h ?? 0.4 });
  if (K === 'bed' || K === 'planter') F.push({ k: 'flower', name: t('花色', 'Flowers'), colour: '#c8323c' }); if (K === 'planter') F.push({ k: 'big', name: t('大小', 'Size'), of: [['0', t('圆盆', 'Pot')], ['1', t('长箱', 'Box')]], get: (x) => ((x.size?.[0] ?? 1) > 1.6 ? '1' : '0'), set: (x, v) => (x.size = v === '1' ? [2.4, 1.2, 0.9] : [1.2, 1.2, 0.9]) });
  if (K === 'cover') F.push({ k: 'col', name: t('地面', 'Ground'), of: [['lawn', t('草坪', 'Lawn')], ['dry', t('干草', 'Dry grass')], ['stones', t('卵石', 'River stones')], ['gravel', t('灰碎石', 'Gravel')], ['bark', t('树皮', 'Bark')]] });
  if (K === 'fence') { if (r.form === 'railing') F.push({ k: 'high', name: t('高度 米', 'Height m'), lo: 0.6, hi: 1.3, step: 0.05, ...sz(2, 1.1) }, { k: 'col', name: t('颜色', 'Colour'), colour: '#1c1a1a' }); else F.push({ k: 'high', name: t('高度 米', 'Height m'), lo: 1.6, hi: 4, step: 0.1, ...sz(2, 2) }); }
  if (K === 'low_wall') F.push({ k: 'high', name: t('高度 米', 'Height m'), lo: 0.3, hi: 2.5, step: 0.05, ...sz(1, 0.9) }, { k: 'wide', name: t('厚度 米', 'Thick m'), lo: 0.15, hi: 1, step: 0.05, ...sz(0, 0.3) }, { k: 'col', name: t('颜色', 'Colour'), colour: '#8d8576' });
  if (K === 'statue' || K === 'sculpture') F.push({ k: 'high', name: t('高度 米', 'Height m'), lo: 2, hi: 14, step: 0.5, ...sz(2, 6) }); if (K === 'string_lights') F.push({ k: 'high', name: t('高度 米', 'Height m'), lo: 2.5, hi: 9, step: 0.25, ...sz(2, 5) });
  if (K === 'bollards') F.push({ k: 'chain', name: t('铁链', 'Chain'), of: [['0', t('没有', 'No')], ['1', t('有', 'Yes')]], get: (x) => (x.chain ? '1' : '0'), set: (x, v) => (x.chain = v === '1') }); if (K === 'flag') F.push({ k: 'flag', name: t('旗', 'Flag'), of: [['us', t('美国', 'USA')], ['utah', t('犹他州', 'Utah')]], get: (x) => x.flag ?? 'us' }); return F;
}
function props() {
  const e = $('#props'), o = picked; if (!o) { const n = E.things.length + E.trees.length + E.lamps.length, d = Math.max(0, E.hide.things.length + E.hide.trees.length + E.hide.lamps.length); e.innerHTML = `<h2>${t('改动', 'Changes')}</h2><p>${t(`新放或改过 ${n} 件，原地图拿掉 ${d} 件，移动上车点 ${E.stops.length} 个。`, `${n} put down or changed, ${d} of the map's own taken away, ${E.stops.length} pick-up places moved.`)}</p><p>${t('实心标记是改过的，空心的是原地图的。', 'Filled marks are changes, hollow ones the map as it was.')}</p>`; return; }
  const r = body(o), F = fields(o), v = (f: Field) => (f.get ? f.get(r) : r[f.k]);
  e.innerHTML = `<h2>${o.name}</h2>${o.type === 'stop' ? `<p>${t('乘客在这里等车。拖到人行道旁边的路上。', 'Fares wait here. Keep it in the street, beside the pavement.')}</p>` : ''}` + F.map((f, i) => `<label><span>${f.name}</span>${f.of ? `<select data-f="${i}">${f.of.map(([a, b]) => `<option value="${a}" ${String(v(f)) === a ? 'selected' : ''}>${b}</option>`).join('')}</select>` : f.colour ? `<input type="color" data-f="${i}" value="${/^#[0-9a-f]{6}$/i.test(v(f) ?? '') ? v(f) : f.colour}">` : `<input type="range" data-f="${i}" min="${f.lo}" max="${f.hi}" step="${f.step}" value="${v(f)}"><input type="number" data-f="${i}" step="${f.step}" value="${+(+v(f)).toFixed(2)}">`}</label>`).join('')
    + `<div class="row">${o.type === 'stop' ? '' : `<button data-do="copy">${t('复制', 'Copy')}</button><button data-do="del">${t('删除', 'Remove')}</button>`}</div>`;
}
$('#props').addEventListener('input', (e) => { const i = e.target as HTMLInputElement; if (i.type === 'range') (i.nextElementSibling as HTMLInputElement).value = i.value; });
$('#props').addEventListener('change', (e) => { const i = e.target as HTMLInputElement, f = picked && fields(picked)[+i.dataset.f!]; if (!f || !picked) return; let v: any = i.value; if (f.lo !== undefined) { v = +v; if (!Number.isFinite(v)) return; v = Math.min(f.hi!, Math.max(f.lo, v)); } let n = picked; change(n.type, () => { n = own(n); const r = body(n); if (f.set) f.set(r, v); else r[f.k] = v; }); reselect(n); });
$('#props').addEventListener('click', (e) => { const d = (e.target as HTMLElement).dataset.do; if (!picked || !d) return; if (d === 'copy') copy(picked); else remove(picked); });

const go = $<HTMLSelectElement>('#go'); go.innerHTML = `<option value="">${t('去某个地点…', 'Go to a place…')}</option>` + PLACES.map((p, i) => `<option value="${i}">${q.pois.find((x) => x.x === p.x && x.z === p.z)?.name ?? p.name}</option>`).join(''); go.addEventListener('change', () => { const p = PLACES[+go.value]; if (go.value && p) { at.x = p.x; at.z = p.z; at.d = 110; aim(); touch(); } go.value = ''; go.blur(); });
$('#tilt').addEventListener('click', () => { const on = at.pitch > 1.2; at.pitch = on ? 0.8 : 1.5; if (!on) at.yaw = 0; $('#tilt').classList.toggle('on', on); aim(); touch(); }); $('#marks').addEventListener('click', () => { marks = !marks; $('#marks').classList.toggle('on', marks); touch(); });
$('#undo').addEventListener('click', () => back(past, next)); $('#redo').addEventListener('click', () => back(next, past)); $('#save').addEventListener('click', () => void save());
$('#play').addEventListener('click', async () => { const w2 = open('about:blank'); if (await save()) { if (w2) w2.location.href = `/?at=${at.x.toFixed(1)},${at.z.toFixed(1)}`; } else w2?.close(); });
function head() { const d = writeEdits(E) !== saved; $('#save').classList.toggle('dirty', d); $('#save').textContent = d ? t('保存 *', 'Save *') : t('已保存', 'Saved'); $<HTMLButtonElement>('#undo').disabled = !past.length; $<HTMLButtonElement>('#redo').disabled = !next.length; }
let base = saved;   // the file as this page last saw it
async function save(): Promise<boolean> {
  const text = writeEdits(E); if (text === saved) return true;
  try { const r = await fetch('/__edits', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text, base }) }); if (r.status === 409) { say(t('文件在别处被改过（比如刚拉了代码）。先刷新页面再改，免得盖掉别人的改动。', 'The file was changed elsewhere (a git pull?). Reload before saving, or their work is lost.'), true); return false; } if (!r.ok) throw new Error(String(r.status)); saved = base = text; head(); say(t('已保存到 public/city/edits.json', 'Saved to public/city/edits.json')); return true; }
  catch (e) { say(t('没存上，编辑器要用 npm run dev 打开：', 'Not saved; the editor needs npm run dev: ') + String((e as Error).message), true); return false; }
}
addEventListener('beforeunload', (e) => { if (writeEdits(E) !== saved) e.preventDefault(); });

// the whole map in the corner
const mini = $<HTMLCanvasElement>('#map canvas'), mg = mini.getContext('2d')!, B = q.bounds, ms = Math.min(mini.width / (B.x1 - B.x0), mini.height / (B.z1 - B.z0)), ox = (mini.width - (B.x1 - B.x0) * ms) / 2, oz = (mini.height - (B.z1 - B.z0) * ms) / 2, onMini = (x: number, z: number): P2 => [ox + (x - B.x0) * ms, oz + (z - B.z0) * ms];
const roads = document.createElement('canvas'); roads.width = mini.width; roads.height = mini.height; { const c = roads.getContext('2d')!; c.strokeStyle = '#7f8b96'; for (const e of q.graph.edges) { c.lineWidth = e.width > 14 ? 1.8 : 0.9; c.beginPath(); for (let i = 0; i < e.pts.length; i += 2) { const [a, b] = onMini(e.pts[i], e.pts[i + 1]); if (i) c.lineTo(a, b); else c.moveTo(a, b); } c.stroke(); } }
function drawMini() { mg.clearRect(0, 0, mini.width, mini.height); mg.drawImage(roads, 0, 0); mg.fillStyle = '#ffd166'; for (const p of [...E.things.map((r) => r.p[0]), ...E.trees.map((r): P2 => [r.x, r.z]), ...E.lamps.map((r): P2 => [r.x, r.z])]) { const [a, b] = onMini(p[0], p[1]); mg.fillRect(a - 2, b - 2, 4, 4); } const [a, b] = onMini(at.x, at.z), s = Math.max(5, at.d * 0.5 * ms); mg.strokeStyle = '#29ccff'; mg.lineWidth = 3; mg.strokeRect(a - s, b - s * 0.6, s * 2, s * 1.2); }
const jump = (e: PointerEvent) => { if (!e.buttons) return; const r = mini.getBoundingClientRect(); at.x = B.x0 + (((e.clientX - r.left) / r.width) * mini.width - ox) / ms; at.z = B.z0 + (((e.clientY - r.top) / r.height) * mini.height - oz) / ms; aim(); touch(); }; mini.addEventListener('pointerdown', jump); mini.addEventListener('pointermove', jump);

resize(); aim(); props(); hint(); head(); say(t('可以开始编辑了', 'Ready')); let drawn = 0;
// drawn while something happens, and now and then for the light; a quiet page costs nothing
renderer.setAnimationLoop(() => { const now = performance.now(); if (now - awake > 1500 && now - drawn < 1000) return; const dt = Math.min(0.05, (now - drawn) / 1000); drawn = now; aim(); focus.x = at.x; focus.z = at.z; focus.y = q.height(at.x, at.z); city.update(dt, cam, focus); view.render(dt, focus, at.yaw, null); draw(); drawMini(); });
Object.assign(W, { __ready: true, __edit: { at, aim, toScreen, get E() { return E; }, get items() { return items; }, get picked() { return picked; }, city, view, save, touch } });
