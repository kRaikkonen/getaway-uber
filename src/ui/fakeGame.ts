// A pretend game for dev/ui.html: a grid city and a view that can be put into any state. Not used by the real game.
import { Bus } from '../core/events.ts';
import { Rng } from '../core/math.ts';
import { Surface, type CarBody, type CarRole, type CityQuery, type Command, type CommandResult, type GameEvents, type GameView, type Job, type LootItem, type OwnedCar, type PlayerVehicle, type Poi, type Profile, type RoadEdge, type RoadNode, type RunResult } from '../core/types.ts';
import { BOSSES, LEGENDS, PARTS, RELICS, SPECS, TURF, effective, noUpgrades, refuelCost, repairCost, scrapValue, sellPrice, serviceCost, spec, upgradeCost } from '../game/data.ts';

export function fakeCity(): CityQuery {
  const nodes: RoadNode[] = [], edges: RoadEdge[] = [], N = 15, M = 11, S = 165, x0 = -(N - 1) * S / 2, z0 = -(M - 1) * S / 2, r = new Rng(7);
  const id = (i: number, j: number) => j * N + i, link = (a: number, b: number, kind: string, width: number) => {
    const A = nodes[a], B = nodes[b], e: RoadEdge = { id: edges.length, a, b, len: Math.hypot(A.x - B.x, A.z - B.z), width, lanes: 4, oneway: false, kind, name: '', surface: kind === 'alley' ? Surface.Gravel : Surface.Asphalt, pts: [A.x, A.z, B.x, B.z] };
    edges.push(e); A.edges.push(e.id); B.edges.push(e.id);
  };
  for (let j = 0; j < M; j++) for (let i = 0; i < N; i++) nodes.push({ id: id(i, j), x: x0 + i * S + (i > 10 ? (i - 10) * j * 5 : 0), y: 0, z: z0 + j * S, edges: [] });
  for (let j = 0; j < M; j++) for (let i = 0; i < N; i++) { if (i < N - 1 && r.next() > 0.06) link(id(i, j), id(i + 1, j), 'primary', j % 3 ? 16 : 24); if (j < M - 1 && r.next() > 0.06) link(id(i, j), id(i, j + 1), 'primary', i % 3 ? 16 : 24); }
  for (let k = 0; k < 40; k++) { const e = edges[r.int(200)], A = nodes[e.a], n = nodes.length; nodes.push({ id: n, x: A.x + S / 2, y: 0, z: A.z + 12, edges: [] }, { id: n + 1, x: A.x + S / 2, y: 0, z: A.z + S - 12, edges: [] }); link(n, n + 1, 'alley', 5); }
  const pois: Poi[] = [], poi = (kind: Poi['kind'], name: string, i: number, j: number) => { const n = nodes[id(i, j)]; pois.push({ id: pois.length, kind, name, x: n.x + 20, y: 0, z: n.z + 20, heading: 0, r: 9 }); };
  poi('garage', '城溪', 4, 3); poi('garage', '图书馆广场', 7, 8); poi('garage', '700 E', 10, 4); poi('garage', '犹他大学', 13, 6);
  poi('fuel', '加油站', 6, 4); poi('fuel', '加油站', 9, 7); poi('fuel', '加油站', 2, 6); poi('hide', '地下车库', 8, 4); poi('hide', '高架下', 6, 7); poi('paint', '粉色喷漆店', 8, 6); poi('paint', '粉色喷漆店', 3, 2); poi('breaker', '水塔', 7, 5); poi('breaker', '脚手架', 6, 6); poi('impound', '600 E 扣押院', 9, 5);
  for (let i = 2; i < 12; i++) poi('stop', '路边', i, (i * 3) % 9 + 1);
  return {
    bounds: { x0: x0 - 80, z0: z0 - 80, x1: -x0 + 330, z1: -z0 + 80 }, graph: { nodes, edges }, pois, height: () => 0,
    ground: (_x, _z, _y, o) => Object.assign(o, { y: 0, nx: 0, ny: 1, nz: 0, surface: Surface.Asphalt }), nearestRoad: () => null, blocked: () => false, collide: () => 0, sightBlocked: () => false,
  };
}
const body = (id: number, role: CarRole, x: number, z: number, heading: number): CarBody => ({
  id, role, model: 'altima', paint: 0x222222, livery: '', pos: { x, y: 0, z }, heading, pitch: 0, roll: 0, vel: { x: 0, y: 0, z: 0 }, yawRate: 0, hl: 2.3, hw: 0.9, hh: 0.7, mass: 1500, steer: 0, throttle: 0, brake: 0, handbrake: 0, wheelSpin: 0, slip: 0,
  headlights: true, siren: role === 'cop' || role === 'interceptor' || role === 'suv', nitro: false, damage: 0, punctured: false, impulse() {}, push() {},
});
const owned = (uid: string, model: OwnedCar['model'], o: Partial<OwnedCar> = {}): OwnedCar => { const c: OwnedCar = { uid, model, loaner: false, legendary: false, name: spec(model).name, paint: 0x1f3f77, livery: '', upgrades: noUpgrades(), parts: [], durability: 1, fuel: 1, reliability: 1, raids: 3, ...o }, e = effective(c); c.durability *= e.durability; c.fuel *= e.tank; c.reliability *= e.reliability; return c; };
export const freshProfile = (): Profile => ({
  version: 1, cash: 600, cars: [owned('loan', 'altima', { loaner: true, paint: 0x8f979c, raids: 0 })], selected: 'loan', stashParts: {}, turf: { bodyshop: 0, tank: 0, scanner: 0, stash: 0, museum: 0 }, museum: {}, beaten: [], market: [{ part: 'ecu', price: 3150, sold: false }, { part: 'smokeKit', price: 2390, sold: false }],
  stats: { raids: 0, extracted: 0, busted: 0, wrecked: 0, earned: 0, bestStreak: 0 }, settings: { muted: false, camera: 0, kmh: true, gforce: false, weather: 'random', hour: 0 },
});
const richProfile = (): Profile => ({
  ...freshProfile(), cash: 18460, selected: 'a',
  cars: [owned('loan', 'altima', { loaner: true, paint: 0x8f979c, raids: 0 }), owned('a', 'mazda3', { paint: 0x8c1320, upgrades: { engine: 2, tires: 3, armor: 1, reliability: 4, fuel: 0, gadgets: 1 }, parts: ['turbo'], durability: 0.72, fuel: 0.41, reliability: 0.93, raids: 12 }), owned('b', 'bmw', { durability: 0.34, fuel: 0.9, reliability: 0.6, raids: 19 }), owned('c', 's4', { legendary: true, name: LEGENDS[1].name, paint: 0x17181b, livery: 'legend', upgrades: { ...LEGENDS[1].upgrades } }), owned('d', 's3', { paint: 0x2c5b9e })],
  stashParts: { carbon: 2, titanium: 1, smokeKit: 1 }, turf: { bodyshop: 2, tank: 1, scanner: 1, stash: 1, museum: 1 }, museum: { watch: 4, gold: 1 }, beaten: ['boss5'], stats: { raids: 31, extracted: 22, busted: 5, wrecked: 4, earned: 96400, bestStreak: 6 },
});
export const loot = (k: string, uid = 1): LootItem => { const r = RELICS.find((x) => x.id === k); if (r) return { uid, kind: 'relic', id: r.id, name: r.name, value: r.value }; const p = PARTS.find((x) => x.id === k)!; return { uid, kind: 'part', id: p.id, name: p.name, value: p.value }; };

export class FakeGame {
  readonly events = new Bus<GameEvents>(); readonly specs = SPECS; readonly view: GameView; readonly city = fakeCity();
  constructor() {
    const p = body(1, 'player', 40, 160, 0.35) as any; Object.assign(p, { speed: 36, forwardSpeed: 36, rpm: 5200, redline: 6500, gear: 4, airborne: false, throttle: 1, setModel() {}, place() {}, step() {} });
    this.view = { phase: 'garage', profile: richProfile(), raid: null, race: null, survival: null, result: null, cars: [], player: p as PlayerVehicle, paused: false, evening: false, weather: { kind: 'clear', rain: 0, wet: 0, snow: 0, water: 0, flakes: 0, cloud: 0 } };
  }
  job(id: number, legal: boolean, poi: number, title: string, pay: number): Job { const P = this.city.pois; return { id, legal, tier: legal ? 0 : 2, title, pay, tip: legal ? 120 : 0, heat: legal ? 0 : 2.1, pickup: P[poi], dropoff: P[(poi + 5) % P.length], state: 'waiting', hold: 0, timeLeft: 48, timeMax: 60, stars: 5, by: 0 }; }
  /** A run in the middle of things; the scenes change what they need. */
  raid(heat = 0) {
    const v = this.view, P = this.city.pois, im = P.find((p) => p.kind === 'impound')!, J = (k: Poi['kind']) => P.filter((p) => p.kind === k), stops = P.findIndex((p) => p.kind === 'stop');
    v.phase = 'raid'; v.race = null; v.result = null; v.paused = false;
    v.survival = { fuel: 58, tank: 92, durability: 171, durabilityMax: 224, reliability: 93, stalled: false, cranks: 0, cranksNeeded: 4, misfire: 0, puncture: 0, nitro: 74, nitroMax: 125, smokes: 3, refuel: 0, canRescue: false, canTow: false };
    v.raid = { people: [], doors: [0, 0], tier: 'day', time: 95, heat, pursuit: heat ? 'CHASE' : 'CLEAR', cooldown: 0, bust: 0, hidden: false, earned: 2480, streak: 3, mult: 1.75, jobs: [this.job(1, true, stops + 5, '市中心通勤白领', 240), this.job(2, true, stops + 7, '城溪商务专车', 390), this.job(3, false, stops + 6, '珠宝行洗劫', 1720), this.job(4, false, stops + 3, '便利店抢劫', 800)], active: null, trunk: [], safe: [], safeSlots: 1, canExtract: false, atGarage: 0,
      impound: { poi: im, model: 'a3rally', name: LEGENDS[0].name, paint: 0xe9ebec, livery: 'legend', cost: 1000, taken: false, near: false }, breakers: J('breaker').map((poi) => ({ poi, fallen: 0 })), roadblocks: [], smokes: [], repair: null, objective: '接单：白点乘客，橙点劫案' };
    v.cars = [body(9, 'rival', -40, 40, 1.2), body(10, 'rival', 210, -40, 3), ...Array.from({ length: 14 }, (_, i) => body(20 + i, 'civ', -200 + i * 40, 165 * (i % 3), i))];
  }
  chase(n: number) { const p = this.view.player.pos; for (let i = 0; i < n; i++) { const a = i * 1.9 + 2.6, d = 34 + i * 26; this.view.cars.push(body(50 + i, i === 3 ? 'suv' : i === 2 ? 'interceptor' : 'cop', p.x + Math.sin(a) * d, p.z - Math.cos(a) * d, a + Math.PI)); } }
  race() {
    this.raid(0); const v = this.view, b = BOSSES[1], P = this.city.pois; v.phase = 'race'; v.raid = null;
    v.race = { guide: { pts: new Float32Array(600), n: 0, step: 10, at: 0, turn: 1.5, leg: 400, then: -1.5, rev: 1 }, boss: 1, bossName: b.name, countdown: 0, time: 47.2, checkpoints: [4, 0, 7, 12, 1, 2, 3].map((i) => ({ x: P[i].x, y: 0, z: P[i].z })), next: 3, bossNext: 3, position: 2, pot: '' }; { const G = v.race.guide, c = v.race.checkpoints, p = v.player.pos, leg = (a: { x: number; z: number }, b: { x: number; z: number }) => { const l = Math.hypot(b.x - a.x, b.z - a.z); for (let s = 0; s < l && G.n < 290; s += 10) { G.pts[G.n * 2] = a.x + ((b.x - a.x) * s) / l; G.pts[G.n++ * 2 + 1] = a.z + ((b.z - a.z) * s) / l; } }; leg(p, c[3]); G.at = G.n - 1; leg(c[3], c[4]); } v.cars = [body(9, 'boss', 60, 110, 0.35)];
  }
  finish(r: RunResult) { this.view.result = r; this.view.phase = 'result'; this.events.emit('end', { outcome: r.outcome }); }
  cmd(c: Command): CommandResult {
    const v = this.view, p = v.profile, car = 'uid' in c && typeof c.uid === 'string' ? p.cars.find((o) => o.uid === c.uid) : undefined, no = (why: string): CommandResult => { this.events.emit('ui', { kind: 'deny' }); return { ok: false, why }; };
    const pay = (n: number, f: () => void): CommandResult => { if (p.cash < n) return no(`还差 $${(n - p.cash).toLocaleString('en-US')}`); p.cash -= n; f(); this.events.emit('ui', { kind: 'buy' }); return { ok: true }; };
    switch (c.t) {
      case 'select': p.selected = c.uid; break;
      case 'buy': return pay(spec(c.model).price, () => p.cars.push(owned('n' + p.cars.length, c.model, { raids: 0 })));
      case 'upgrade': return pay(upgradeCost(c.key, car!.upgrades[c.key]), () => { car!.upgrades[c.key]++; });
      case 'paint': return pay(120, () => { car!.paint = c.color; });
      case 'wheels': return pay(c.rim ? 600 : 0, () => { car!.rim = c.rim; });
      case 'repair': return pay(repairCost(p, car!), () => { car!.durability = effective(car!).durability; });
      case 'refuel': return pay(refuelCost(p, car!), () => { car!.fuel = effective(car!).tank; });
      case 'service': return pay(serviceCost(p, car!), () => { car!.reliability = effective(car!).reliability; });
      case 'scrap': p.cash += scrapValue(car!); p.cars = p.cars.filter((o) => o !== car); p.selected = p.cars[0].uid; break;
      case 'fit': car!.parts.push(c.part); p.stashParts[c.part]!--; break;
      case 'unfit': car!.parts = car!.parts.filter((x) => x !== c.part); p.stashParts[c.part] = (p.stashParts[c.part] ?? 0) + 1; break;
      case 'turf': return pay(TURF.find((t) => t.key === c.key)!.costs[p.turf[c.key]], () => { p.turf[c.key]++; });
      case 'sellPart': p.stashParts[c.part]!--; p.cash += sellPrice(c.part); break;
      case 'buyOffer': return pay(p.market[c.i].price, () => { p.market[c.i].sold = true; p.stashParts[p.market[c.i].part] = (p.stashParts[p.market[c.i].part] ?? 0) + 1; });
      case 'start': this.raid(0); break;
      case 'race': this.race(); break;
      case 'continue': v.phase = 'garage'; v.result = null; break;
      case 'pause': v.paused = c.on; break;
      case 'abandon': v.paused = false; this.finish({ outcome: 'busted', title: '中途放弃', lines: [{ label: '车被没收', value: '—', tone: 'bad' }], cash: 0, loot: [], lostCar: '2021 Mazda3 2.5 Turbo', newCar: null }); break;
      case 'setting': (p.settings as any)[c.key] = c.value; break;
      case 'reset': v.profile = freshProfile(); break;
      case 'stash': break;
    }
    return { ok: true };
  }
}
