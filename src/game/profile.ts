// The garage: save file, cars, workshop, market. Raids and races only touch it through the methods here.
import { MORE } from '../vehicle/more.ts';
import { T } from '../core/lang.ts';
import type { CarModel, Command, CommandResult, OwnedCar, PartId, Profile, RelicId, TurfKey, UpgradeKey } from '../core/types.ts';
import type { Rng } from '../core/math.ts';
import { WEATHER_KINDS } from '../render/weather.ts';
import { BOSSES, DIMS, FACTORY_PAINT, LEGENDS, MAX_PARTS, PAINT_COST, RIM_COST, isRim, PARTS, RELICS, SPECS, TURF, UPGRADES, effective, garageSlots, noUpgrades, part, refuelCost, repairCost, scrapValue, sellPrice, serviceCost, spec, turfRow, upgradeCost, upgradeRow } from './data.ts';

export const SAVE_KEY = 'getaway_uber_save';
export const SAVE_VERSION = 2;
export type Store = Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>;
const OK: CommandResult = { ok: true };
const no = (why: string): CommandResult => ({ ok: false, why });
const num = (v: unknown, d: number, lo = 0, hi = 1e9) => (typeof v === 'number' && Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : d);

export function loaner(): OwnedCar {
  const s = spec('altima');
  return { uid: 'loaner', model: 'altima', loaner: true, legendary: false, name: T('借来的 Altima 3.5'), paint: FACTORY_PAINT.altima, livery: '', upgrades: noUpgrades(), parts: [], durability: s.durability, fuel: s.tank, reliability: s.reliability, raids: 0 };
}
/** Every car there is, to drive as one likes: no money, no loss, and nothing of it stays in a career. */
export function trialCars(): OwnedCar[] {
  const make = (uid: string, model: CarModel, name: string, paint: number, livery: string, upgrades = noUpgrades()): OwnedCar => { const c: OwnedCar = { uid, model, loaner: false, trial: true, legendary: false, name, paint, livery, upgrades: { ...upgrades }, parts: [], durability: 0, fuel: 0, reliability: 0, raids: 0 }, e = effective(c); c.durability = e.durability; c.fuel = e.tank; c.reliability = e.reliability; return c; };
  return [...SPECS.filter((s) => s.buyable && s.model !== 'altima').map((s) => make('try-' + s.model, s.model, s.name, FACTORY_PAINT[s.model], '')), ...LEGENDS.map((l) => make('try-legend-' + l.key, l.model, l.name, l.paint, l.livery, l.upgrades))];
}
export function freshProfile(): Profile {
  return {
    version: SAVE_VERSION, cash: 950, cars: [loaner()], selected: 'loaner', stashParts: {}, turf: { bodyshop: 0, tank: 0, scanner: 0, stash: 0, museum: 0 }, museum: {},
    beaten: [], market: [], stats: { raids: 0, extracted: 0, busted: 0, wrecked: 0, earned: 0, bestStreak: 0 }, settings: { muted: false, camera: 0, kmh: true, gforce: false, weather: 'random', hour: 0 },
  };
}
/** Any earlier or damaged save becomes a valid profile of today; what cannot be read falls back to a new game's value. */
export function migrate(raw: any): Profile {
  const p = freshProfile();
  if (!raw || typeof raw !== 'object') return p;
  // v1 kept the money as `money` and the cars as `fleet`
  p.cash = Math.round(num(raw.cash ?? raw.money, p.cash));
  const seen = new Set<string>(['loaner']);
  for (const c of Array.isArray(raw.cars) ? raw.cars : Array.isArray(raw.fleet) ? raw.fleet : []) {
    const model = c?.model as CarModel;
    if (!c || c.loaner || c.trial || !Object.hasOwn(DIMS, model)) continue;
    let uid = typeof c.uid === 'string' && c.uid ? c.uid : 'car';
    while (seen.has(uid)) uid += 'x';
    seen.add(uid);
    const upgrades = noUpgrades();
    for (const u of UPGRADES) upgrades[u.key] = Math.floor(num(c.upgrades?.[u.key], 0, 0, u.max));
    const parts = (Array.isArray(c.parts) ? c.parts : []).filter((x: PartId, i: number, a: PartId[]) => PARTS.some((q) => q.id === x) && a.indexOf(x) === i).slice(0, MAX_PARTS);
    const car: OwnedCar = { uid, model, loaner: false, legendary: !!c.legendary, name: typeof c.name === 'string' ? T(c.name) : spec(model).name, paint: num(c.paint, FACTORY_PAINT[model], 0, 0xffffff), livery: typeof c.livery === 'string' ? c.livery : '', ...(isRim(c.rim) ? { rim: c.rim } : {}), upgrades, parts, durability: 0, fuel: 0, reliability: 0, raids: Math.floor(num(c.raids, 0)) };
    const e = effective(car);
    car.durability = num(c.durability, e.durability, 1, e.durability); car.fuel = num(c.fuel, e.tank, 0, e.tank); car.reliability = num(c.reliability, e.reliability, 15, e.reliability);
    p.cars.push(car);
  }
  if (raw.chose === true) p.chose = true;
  if ((raw.cars ?? []).some?.((c: any) => c?.loaner && c.livery === 'wide')) { const l = p.cars.find((c) => c.loaner); if (l) l.livery = 'wide'; }
  p.selected = seen.has(raw.selected) ? raw.selected : p.cars[p.cars.length - 1].uid;
  for (const q of PARTS) { const n = Math.floor(num(raw.stashParts?.[q.id], 0, 0, 99)); if (n) p.stashParts[q.id] = n; }
  for (const t of TURF) p.turf[t.key] = Math.floor(num(raw.turf?.[t.key], 0, 0, t.costs.length));
  for (const r of RELICS) { const n = Math.floor(num(raw.museum?.[r.id], 0, 0, 9999)); if (n) p.museum[r.id] = n; }
  // before the two new ones came there was only a count of the four
  p.beaten = Array.isArray(raw.beaten) ? BOSSES.map((b) => b.livery).filter((l) => raw.beaten.includes(l)) : ['boss1', 'boss2', 'boss3', 'boss4'].slice(0, Math.floor(num(raw.bosses, 0, 0, 4)));
  if (Array.isArray(raw.market)) p.market = raw.market.filter((m: any) => m && PARTS.some((q) => q.id === m.part)).slice(0, 2).map((m: any) => ({ part: m.part, price: Math.round(num(m.price, part(m.part).value)), sold: !!m.sold }));
  for (const k of Object.keys(p.stats) as (keyof Profile['stats'])[]) p.stats[k] = num(raw.stats?.[k], 0);
  p.settings = { muted: !!raw.settings?.muted, camera: Math.floor(num(raw.settings?.camera, 0, 0, 4)), kmh: raw.settings?.kmh !== false, gforce: raw.settings?.gforce === true, weather: WEATHER_KINDS.includes(raw.settings?.weather) ? raw.settings.weather : 'random', hour: Math.floor(num(raw.settings?.hour, 0, 0, 2)) };
  return p;
}

export class Garage {
  profile: Profile; /** all cars free to choose */ trial = false; private was: any = null;
  private store: Store | undefined; private rng: Rng; private uid = 0;
  constructor(rng: Rng, store?: Store) {
    this.rng = rng; this.store = store;
    let raw: any = null;
    try { const s = store?.getItem(SAVE_KEY); raw = s ? JSON.parse(s) : null; } catch { /* a broken save starts anew */ }
    this.profile = migrate(raw); this.was = raw;
    if (this.profile.market.length < 2) this.refreshMarket();
  }
  save() { try { this.store?.setItem(SAVE_KEY, JSON.stringify(this.profile)); } catch { /* private mode: play on without a save */ } }
  /** Keeps the object identity: the UI holds on to it. */
  reset() { Object.assign(this.profile, freshProfile()); this.refreshMarket(); this.was = null; this.setTrial(this.trial); this.save(); }
  /** The free cars come and go; what was painted, and which one stood there, is remembered. */
  setTrial(on: boolean) {
    const p = this.profile, w = this.was, old = [...p.cars.filter((c) => c.trial), ...(Array.isArray(w?.cars) ? w.cars : [])]; this.trial = on; p.cars = p.cars.filter((c) => !c.trial);
    if (on) { for (const c of trialCars()) { const o = old.find((x) => x?.uid === c.uid); if (o) { c.paint = num(o.paint, c.paint, 0, 0xffffff); if (o.livery === '') c.livery = ''; if (isRim(o.rim)) c.rim = o.rim; } p.cars.push(c); } if (typeof w?.selected === 'string' && this.car(w.selected)) p.selected = w.selected; }
    this.was = null; if (!this.car(p.selected)) p.selected = p.cars[p.cars.length - 1].uid;
    if (on && !p.chose && this.selected.loaner) p.selected = 'try-wrx';   // who has never picked a car starts in the WRX
  }
  /** Cars of one's own. */
  get own() { return this.profile.cars.filter((c) => !c.loaner && !c.trial).length; }

  car(uid: string) { return this.profile.cars.find((c) => c.uid === uid); }
  get selected(): OwnedCar { return this.car(this.profile.selected) ?? this.profile.cars[0]; }
  add(model: CarModel, over: Partial<OwnedCar> = {}): OwnedCar {
    let uid: string;
    do uid = `c${(++this.uid).toString(36)}${this.rng.int(1e6).toString(36)}`; while (this.car(uid));
    const c: OwnedCar = { uid, model, loaner: false, legendary: false, name: spec(model).name, paint: FACTORY_PAINT[model], livery: '', upgrades: noUpgrades(), parts: [], durability: 0, fuel: 0, reliability: 0, raids: 0, ...over };
    const e = effective(c);
    c.durability ||= e.durability; c.fuel ||= e.tank; c.reliability ||= e.reliability;
    this.profile.cars.push(c);
    return c;
  }
  /** The loaner never leaves; it comes back whole. */
  lose(uid: string) {
    const p = this.profile, i = p.cars.findIndex((c) => c.uid === uid);
    if (i < 0) return;
    if (p.cars[i].loaner) this.freshenLoaner(); else if (p.cars[i].trial) this.freshenTrial(); else p.cars.splice(i, 1);
    if (!this.car(p.selected)) p.selected = p.cars[p.cars.length - 1].uid;
  }
  freshenLoaner() { const i = this.profile.cars.findIndex((c) => c.loaner); if (i < 0) this.profile.cars.unshift(loaner()); else { const wide = this.profile.cars[i].livery === 'wide'; Object.assign(this.profile.cars[i], loaner(), wide ? { livery: 'wide' } : {}); } }
  freshenTrial() { for (const c of this.profile.cars) if (c.trial) { const e = effective(c); c.durability = e.durability; c.fuel = e.tank; c.reliability = e.reliability; c.raids = 0; } }
  addPart(id: PartId, n = 1) { const s = this.profile.stashParts; const v = (s[id] ?? 0) + n; if (v > 0) s[id] = v; else delete s[id]; }
  addRelic(id: RelicId) { this.profile.museum[id] = (this.profile.museum[id] ?? 0) + 1; }
  /** Two offers, new after every extraction. */
  refreshMarket() {
    const a = this.rng.int(PARTS.length), b = (a + 1 + this.rng.int(PARTS.length - 1)) % PARTS.length;
    this.profile.market = [a, b].map((i) => ({ part: PARTS[i].id, price: Math.round((PARTS[i].value * this.rng.range(0.8, 1.35)) / 10) * 10, sold: false }));
  }
  private pay(n: number): boolean { if (this.profile.cash < n) return false; this.profile.cash -= n; return true; }

  /** Everything the garage screen can do; false when the command is not the garage's. */
  cmd(c: Command): CommandResult | null {
    const p = this.profile;
    const owned = (uid: string) => { const x = this.car(uid); return !x ? T('没有这辆车') : x.loaner ? T('借来的车不能改') : x.trial && c.t !== 'paint' && c.t !== 'wheels' ? T('试驾车不能改，想改装去车行买一台') : x; };
    switch (c.t) {
      case 'select': if (!this.car(c.uid)) return no(T('没有这辆车')); p.selected = c.uid; p.chose = true; return this.done();
      case 'buy': {
        const s = spec(c.model);
        if (!s || !s.buyable) return no(T('车行不卖，去扣押场偷'));
        if (this.own >= garageSlots(p)) return no(T('车位满了，拆一辆或扩建展厅'));
        if (!this.pay(s.price)) return no(T('钱不够'));
        p.selected = this.add(c.model).uid; return this.done();
      }
      case 'upgrade': {
        const x = owned(c.uid); if (typeof x === 'string') return no(x);
        const u = upgradeRow(c.key); if (!u) return no(T('没有这项改装'));
        const lv = x.upgrades[c.key as UpgradeKey];
        if (lv >= u.max) return no(T('已经满级'));
        if (!this.pay(upgradeCost(c.key, lv))) return no(T('钱不够'));
        const before = effective(x); x.upgrades[c.key]++; this.grow(x, before);
        return this.done();
      }
      case 'paint': {
        const x = owned(c.uid); if (typeof x === 'string') return no(x);
        if (x.livery && x.livery !== 'wide' && !x.trial) return no(T('专属涂装，不能重喷')); if (MORE[x.model]?.fixedPaint) return no(T('这身涂装不能喷漆'));
        if (!(c.color >= 0 && c.color <= 0xffffff)) return no(T('没有这种颜色'));
        if (x.paint === c.color) return no(T('已经是这个颜色'));
        if (!x.trial && !this.pay(PAINT_COST)) return no(T('钱不够'));
        x.paint = c.color; if (x.livery !== 'wide') x.livery = ''; return this.done();
      }
      case 'wheels': {   // '' puts the car's own back, for nothing
        const x = owned(c.uid); if (typeof x === 'string') return no(x);
        if (c.rim && !isRim(c.rim)) return no(T('没有这种轮毂')); if ((x.rim ?? '') === c.rim) return no(T('已经装着这套'));
        if (c.rim && !x.trial && !this.pay(RIM_COST)) return no(T('钱不够'));
        if (c.rim) x.rim = c.rim; else delete x.rim; return this.done();
      }
      case 'body': {   // the Altima's wide body: free, on every one of them, the loaner too
        const x = this.car(c.uid); if (!x) return no(T('没有这辆车')); if (x.model !== 'altima' || (x.livery && x.livery !== 'wide')) return no(T('这辆车没有宽体套件'));
        x.livery = c.wide ? 'wide' : ''; return this.done();
      }
      case 'repair': case 'refuel': case 'service': {
        const x = owned(c.uid); if (typeof x === 'string') return no(x === T('借来的车不能改') ? T('借来的车会自动修好') : x);
        const cost = (c.t === 'repair' ? repairCost : c.t === 'refuel' ? refuelCost : serviceCost)(p, x), e = effective(x);
        if (!cost) return no(c.t === 'repair' ? T('车身完好') : c.t === 'refuel' ? T('油是满的') : T('不用保养'));
        // short of money: do what the money buys
        const share = Math.min(1, p.cash / cost);
        if (share < 0.05) return no(T('钱不够'));
        p.cash -= Math.round(cost * share);
        if (c.t === 'repair') x.durability += (e.durability - x.durability) * share; else if (c.t === 'refuel') x.fuel += (e.tank - x.fuel) * share; else x.reliability += (e.reliability - x.reliability) * share;
        return this.done();
      }
      case 'scrap': {
        const x = owned(c.uid); if (typeof x === 'string') return no(x);
        p.cash += scrapValue(x); for (const q of x.parts) this.addPart(q);
        this.lose(x.uid); return this.done();
      }
      case 'fit': {
        const x = owned(c.uid); if (typeof x === 'string') return no(x);
        if (!p.stashParts[c.part]) return no(T('仓库里没有'));
        if (x.parts.includes(c.part)) return no(T('这件装过了'));
        if (x.parts.length >= MAX_PARTS) return no(T('每车最多 2 件'));
        const before = effective(x); this.addPart(c.part, -1); x.parts.push(c.part); this.grow(x, before);
        return this.done();
      }
      case 'unfit': {
        const x = owned(c.uid); if (typeof x === 'string') return no(x);
        const i = x.parts.indexOf(c.part); if (i < 0) return no(T('没装这件'));
        x.parts.splice(i, 1); this.addPart(c.part); this.clampCar(x); return this.done();
      }
      case 'turf': {
        const t = turfRow(c.key as TurfKey); if (!t) return no(T('没有这项扩建'));
        const lv = p.turf[c.key]; if (lv >= t.costs.length) return no(T('已经满级'));
        if (!this.pay(t.costs[lv])) return no(T('钱不够'));
        p.turf[c.key]++; return this.done();
      }
      case 'sellPart': if (!p.stashParts[c.part]) return no(T('仓库里没有')); this.addPart(c.part, -1); p.cash += sellPrice(c.part); return this.done();
      case 'buyOffer': {
        const o = p.market[c.i]; if (!o || o.sold) return no(T('这件已经买了'));
        if (!this.pay(o.price)) return no(T('钱不够'));
        o.sold = true; this.addPart(o.part); return this.done();
      }
      case 'setting': if (c.key === 'weather') { if (!WEATHER_KINDS.includes(c.value)) return no(T('没有这种天气')); p.settings.weather = c.value; return this.done(); } (p.settings as any)[c.key] = c.key === 'camera' ? Math.max(0, Math.min(4, Math.floor(+c.value || 0))) : c.key === 'hour' ? Math.max(0, Math.min(2, Math.floor(+c.value || 0))) : !!c.value; return this.done();
      case 'reset': this.reset(); return OK;
    }
    return null;
  }
  private done(): CommandResult { this.save(); return OK; }
  /** A bigger tank or stronger body arrives full: the new part is new. */
  private grow(x: OwnedCar, a: ReturnType<typeof effective>) {
    const b = effective(x);
    x.durability += Math.max(0, b.durability - a.durability); x.fuel += Math.max(0, b.tank - a.tank); x.reliability += Math.max(0, b.reliability - a.reliability);
    this.clampCar(x);
  }
  clampCar(x: OwnedCar) {
    const e = effective(x);
    x.durability = Math.max(1, Math.min(e.durability, x.durability)); x.fuel = Math.max(0, Math.min(e.tank, x.fuel)); x.reliability = Math.max(15, Math.min(e.reliability, x.reliability));
  }
}
