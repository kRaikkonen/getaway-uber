// Every number of the design: cars, upgrades, parts, relics, jobs, tiers, bosses, workshops. Pure data and pure functions:
// the UI may import these for prices and effects.
import { T } from '../core/lang.ts';
import type { CarModel, CarSpecRow, OwnedCar, PartId, Profile, RelicId, TierId, TurfKey, UpgradeKey } from '../core/types.ts';

// ------------------------------------------------------------------ cars
// accel, handling: 0..10 bars. burn: litres per second at full throttle (a tank lasts 9-16 minutes).
/** May the engine die on the road and have to be cranked again? Off for now (the user's wish, 12-23); the misfires stay. */
export const STALLS: boolean = false;
export const SPECS: CarSpecRow[] = [
  { model: 'altima', name: '2009 Nissan Altima 3.5', tag: T('免费借用'), blurb: T`大 Altima 能量！街头战损王，便宜耐造，就是${STALLS ? T('爱熄火') : T('发动机爱闹脾气')}。`, drive: 'FWD', price: 1200, buyable: true, topKmh: 168, accel: 4.6, handling: 4.2, durability: 150, tank: 75, burn: 0.125, reliability: 58, nitro: 50, smoke: 2 },
  { model: 'bmw', name: '2011 BMW 328i', tag: T('Tier 1 · 后驱漂移'), blurb: T('手刹一拉就起飘。省油好控，刷五星首选。'), drive: 'RWD', price: 2800, buyable: true, topKmh: 192, accel: 5.6, handling: 6.4, durability: 175, tank: 85, burn: 0.1, reliability: 76, nitro: 75, smoke: 2 },
  { model: 's4', name: '2004 Audi S4 V8', tag: T('Tier 2 · 重装肌肉'), blurb: T('4.2 升 V8 四驱重甲，专治路障和对手。油老虎，勤保养。'), drive: 'AWD', price: 5200, buyable: true, topKmh: 216, accel: 6.6, handling: 5.6, durability: 255, tank: 100, burn: 0.18, reliability: 72, nitro: 90, smoke: 2 },
  { model: 'mazda3', name: '2021 Mazda3 2.5 Turbo', tag: T('Tier 3 · 隐匿全能'), blurb: T('不起眼，却从不掉链子。低扭爆发，窄巷脱身。'), drive: 'AWD', price: 7600, buyable: true, topKmh: 228, accel: 7.2, handling: 7.2, durability: 195, tank: 92, burn: 0.1, reliability: 91, nitro: 100, smoke: 3 },
  { model: 's3', name: '2021 Audi S3', tag: T('Tier 4 · 城市钢炮'), blurb: T('起步狂暴，弯里像吸在地上。雨夜照样稳。'), drive: 'AWD', price: 10500, buyable: true, topKmh: 244, accel: 8.2, handling: 8.1, durability: 210, tank: 95, burn: 0.13, reliability: 87, nitro: 115, smoke: 3 },
  { model: 'wrx', name: '2024 Subaru WRX', tag: T('Tier 5 · 拉力王牌'), blurb: T('水平对置，全时四驱。碎石、草坪、坡道，全是主场。'), drive: 'AWD', price: 14800, buyable: true, topKmh: 256, accel: 8.6, handling: 8.9, durability: 230, tank: 110, burn: 0.14, reliability: 90, nitro: 125, smoke: 3 },
  { model: 'a3rally', name: '2025 Audi A3 Rally Car', tag: T('传奇 · 非卖'), blurb: T('警方扣押的 WRC 神兽。买不到，只能偷。'), drive: 'AWD', price: 0, buyable: false, topKmh: 288, accel: 9.6, handling: 9.7, durability: 265, tank: 125, burn: 0.15, reliability: 95, nitro: 150, smoke: 4 },
];
const byModel = Object.fromEntries(SPECS.map((s) => [s.model, s])) as Record<CarModel, CarSpecRow>;
export const spec = (m: CarModel): CarSpecRow => byModel[m];
export const FACTORY_PAINT: Record<CarModel, number> = { altima: 0x8f979c, bmw: 0x1f3f77, s4: 0xb9bdc0, mazda3: 0x8c1320, s3: 0x2c5b9e, wrx: 0x123a8f, a3rally: 0xe9ebec };
/** hl, hw, hh, kg: the bodies of src/vehicle */
export const DIMS: Record<CarModel, [number, number, number, number]> = {
  altima: [2.34, 0.87, 0.58, 1480], bmw: [2.19, 0.88, 0.57, 1505], s4: [2.22, 0.88, 0.6, 1720], mazda3: [2.15, 0.87, 0.59, 1545],
  s3: [2.11, 0.88, 0.59, 1575], wrx: [2.27, 0.89, 0.6, 1530], a3rally: [2.12, 0.88, 0.63, 1390],
};

// ------------------------------------------------------------------ upgrades
export interface UpgradeRow { key: UpgradeKey; name: string; desc: string; max: number; base: number; scale: number }
export const UPGRADES: UpgradeRow[] = [
  { key: 'engine', name: T('涡轮引擎'), desc: T('每级极速 +5%，加速 +9%'), max: 4, base: 550, scale: 1.75 },
  { key: 'tires', name: T('半热熔胎'), desc: T('每级抓地 +4%，Lv3 起防爆胎'), max: 4, base: 450, scale: 1.7 },
  { key: 'armor', name: T('防撞防滚架'), desc: T('每级耐久 +15%，减伤 +9%'), max: 4, base: 500, scale: 1.75 },
  { key: 'reliability', name: T('竞技 ECU 与冷却'), desc: T('每级可靠性上限 +8%'), max: 4, base: 480, scale: 1.7 },
  { key: 'fuel', name: T('扩容防爆油箱'), desc: T('每级油箱 +12%，油耗 -5%'), max: 4, base: 400, scale: 1.65 },
  { key: 'gadgets', name: T('战术烟雾与氮气'), desc: T('每级烟雾弹 +1，氮气 +25%'), max: 3, base: 600, scale: 1.85 },
];
export const upgradeRow = (k: UpgradeKey) => UPGRADES.find((u) => u.key === k)!;
export const upgradeCost = (k: UpgradeKey, level: number) => { const u = upgradeRow(k); return Math.round((u.base * u.scale ** level) / 10) * 10; };
export const noUpgrades = (): Record<UpgradeKey, number> => ({ engine: 0, tires: 0, armor: 0, reliability: 0, fuel: 0, gadgets: 0 });

// ------------------------------------------------------------------ loot
export interface PartRow { id: PartId; name: string; desc: string; value: number; weight: number }
export const PARTS: PartRow[] = [
  { id: 'turbo', name: T('双涡轮火箭增压'), desc: T('极速 +18%，加速 +22%'), value: 3800, weight: 22 },
  { id: 'titanium', name: T('钛合金防撞装甲'), desc: T('耐久 +45%，减伤 +25%'), value: 3600, weight: 22 },
  { id: 'ecu', name: T('军用零故障 ECU'), desc: T`可靠性 99% 永不${STALLS ? T('熄火') : T('缺缸')}，油耗 -25%`, value: 3400, weight: 20 },
  { id: 'carbon', name: T('WRC 碳纤防爆胎'), desc: T('转向 +20%，免疫钉刺带'), value: 4000, weight: 18 },
  { id: 'smokeKit', name: T('战术烟雾氮气组'), desc: T('烟雾弹 +3，氮气 +50%'), value: 2800, weight: 18 },
];
export const part = (id: PartId) => PARTS.find((p) => p.id === id)!;
export const MAX_PARTS = 2;
export interface RelicRow { id: RelicId; name: string; value: number; weight: number }
export const RELICS: RelicRow[] = [
  { id: 'diamond', name: T('非洲之心 · 传世血钻'), value: 12000, weight: 8 },
  { id: 'gold', name: T('联邦金砖密码箱'), value: 4500, weight: 27 },
  { id: 'watch', name: T('百达翡丽古董怀表'), value: 2200, weight: 65 },
];
export const relic = (id: RelicId) => RELICS.find((r) => r.id === id)!;

// ------------------------------------------------------------------ jobs
export interface FareRow { title: string; min: number; max: number; tip: number; board: number }
export const FARES: FareRow[] = [
  { title: T('市中心通勤白领'), min: 180, max: 260, tip: 90, board: 0.9 },
  { title: T('犹他大学赶课学生'), min: 240, max: 340, tip: 120, board: 0.9 },
  { title: T('城溪商务专车'), min: 300, max: 420, tip: 150, board: 1 },
];
export interface HeistRow { title: string; danger: string; min: number; max: number; heat: number; board: number; time: number; drop: number }
export const HEISTS: HeistRow[] = [
  { title: T('便利店抢劫'), danger: T('低危'), min: 2000, max: 2900, heat: 1.2, board: 1.1, time: 55, drop: 0.2 },
  { title: T('珠宝行洗劫'), danger: T('中危'), min: 4600, max: 6400, heat: 2.1, board: 1.5, time: 60, drop: 0.3 },
  { title: T('运钞车截击'), danger: T('高危'), min: 9500, max: 13000, heat: 3, board: 1.9, time: 65, drop: 0.45 },
  { title: T('联邦大劫案'), danger: T('极危'), min: 18000, max: 25000, heat: 4.2, board: 2.3, time: 72, drop: 0.65 },
];
export const FARE_DROP = 0.08;
export const STREAK_STEP = 0.25, STREAK_MAX = 3;
export const streakMult = (n: number) => Math.min(STREAK_MAX, 1 + n * STREAK_STEP);
export const LEGAL_HEAT = 0.8;
export const HIJACK_BONUS = 1500;
export const IMPOUND_COST = 1000, IMPOUND_HEAT = 4.5;

// ------------------------------------------------------------------ tiers
export interface TierRow {
  id: TierId; name: string; desc: string; minValue: number; fee: number; heat: number; loot: number;
  /** which heists turn up */ weights: number[];
  /** at least one of these tiers is always on offer */ always: number;
  traffic: number; cops: number; copSkill: number; rivalSkill: number; roadblock: number; bust: number;
  /** how far a policeman sees, metres */ sight: number; /** speed of cooling */ cool: number; /** stars per second of chase, and how far that goes */ grow: number; growTo: number;
}
export const TIERS: Record<TierId, TierRow> = {
  day: { id: 'day', name: T('白日街区'), desc: T('白天，0 星起步，免费进场'), minValue: 0, fee: 0, heat: 0, loot: 1, weights: [50, 34, 12, 4], always: 0, traffic: 22, cops: 0.7, copSkill: 0.78, rivalSkill: 0.8, roadblock: 18, bust: 4.1, sight: 106, cool: 1.4, grow: 0.014, growTo: 3 },
  midnight: { id: 'midnight', name: T('午夜黑档'), desc: T('深夜，1.5 星起步，掉率 ×2'), minValue: 10000, fee: 800, heat: 1.5, loot: 2, weights: [24, 34, 30, 12], always: 2, traffic: 18, cops: 0.9, copSkill: 0.86, rivalSkill: 0.92, roadblock: 14, bust: 3.4, sight: 116, cool: 1.25, grow: 0.018, growTo: 4 },
  redalert: { id: 'redalert', name: T('全城戒严'), desc: T('3 星起步，路障犀牛车遍地，掉率 ×3'), minValue: 30000, fee: 3000, heat: 3, loot: 3, weights: [6, 22, 40, 32], always: 3, traffic: 16, cops: 1, copSkill: 0.9, rivalSkill: 1.02, roadblock: 12, bust: 2.7, sight: 125, cool: 1.1, grow: 0.03, growTo: 5 },
};

// ------------------------------------------------------------------ the impound pool and the blacklist
export interface LegendRow { key: string; model: CarModel; name: string; paint: number; livery: string; value: number; upgrades: Record<UpgradeKey, number> }
export const LEGENDS: LegendRow[] = [
  { key: 'a3', model: 'a3rally', name: '★ 2025 Audi A3 Rally Car', paint: 0xe9ebec, livery: 'legend', value: 26000, upgrades: { engine: 2, tires: 3, armor: 2, reliability: 1, fuel: 2, gadgets: 2 } },
  { key: 's4', model: 's4', name: T('★ 2004 Audi S4 黑市重装 V8'), paint: 0x17181b, livery: 'legend', value: 14000, upgrades: { engine: 3, tires: 3, armor: 3, reliability: 2, fuel: 2, gadgets: 1 } },
];
export interface BossRow { n: number; name: string; title: string; car: string; model: CarModel; paint: number; livery: string; prize: number; skill: number; heat: number; route: string; upgrades: Record<UpgradeKey, number>; at: [number, number][] }
/** Index 0 is #4, the first to beat. at: x, z of the checkpoints in Salt Lake City, start first (snapped to the nearest junction). */
export const BOSSES: BossRow[] = [
  { n: 4, name: 'KEVIN', title: T('街头飘移手'), car: T('2011 BMW 328i 飘移特调版'), model: 'bmw', paint: 0xd63a86, livery: 'boss1', prize: 4000, skill: 0.7, heat: 0, route: T('双广场绕圈'), upgrades: { engine: 2, tires: 2, armor: 1, reliability: 2, fuel: 1, gadgets: 1 },
    at: [[-1537, -92], [-1537, -331], [-1296, -331], [-1296, 395], [-331, 393], [-426, -90], [-1296, -92], [-1537, -92]] },
  { n: 3, name: 'REN', title: T('暗夜潜行者'), car: T('2021 Mazda3 2.5 Turbo 幽灵涡轮版'), model: 'mazda3', paint: 0xdfe3e6, livery: 'boss2', prize: 7000, skill: 0.82, heat: 0, route: T('400 South 东西大走廊'), upgrades: { engine: 2, tires: 3, armor: 2, reliability: 2, fuel: 2, gadgets: 2 },
    at: [[-1779, -330], [-1778, 395], [-1296, 395], [-331, 393], [592, 402], [1359, 402], [1359, -91], [592, -91]] },
  { n: 2, name: 'VIKTOR', title: T('街头钢炮'), car: T('2021 Audi S3 赛化版'), model: 's3', paint: 0xd1540f, livery: 'boss3', prize: 12000, skill: 0.9, heat: 1.2, route: T('大学城冲刺'), upgrades: { engine: 3, tires: 3, armor: 3, reliability: 3, fuel: 2, gadgets: 2 },
    at: [[-331, 393], [592, 402], [1359, 402], [1359, -91], [630, -573], [-385, -573]] },
  { n: 1, name: 'RAZOR', title: T('盐湖城之王'), car: T('2024 Subaru WRX 拉力满改版'), model: 'wrx', paint: 0x0b0d10, livery: 'boss4', prize: 22000, skill: 0.98, heat: 2.1, route: T('全城大环线'), upgrades: { engine: 4, tires: 4, armor: 3, reliability: 4, fuel: 3, gadgets: 3 },
    at: [[-1537, -92], [-1545, -572], [-385, -573], [630, -573], [1359, -91], [1359, 402], [592, 402], [-331, 393], [-1296, 395], [-1537, -92]] },
];

// ------------------------------------------------------------------ the underground workshop
export interface TurfRow { key: TurfKey; name: string; desc: string; costs: number[] }
export const TURF: TurfRow[] = [
  { key: 'bodyshop', name: T('黑市钣喷车间'), desc: T('修车与喷漆每级 -12%'), costs: [1500, 3200, 6000, 11000] },
  { key: 'tank', name: T('地下储油罐'), desc: T('出车前每级免费补油 15%，送油每级 -15%'), costs: [1200, 2600, 5000, 9000] },
  { key: 'scanner', name: T('警用频段拦截塔'), desc: T('劫案时限每级 +3 秒，预警路障与大单'), costs: [1800, 3600, 6800, 12000] },
  { key: 'stash', name: T('车底暗格'), desc: T('安全格 1→2，被捕车毁不丢'), costs: [5000, 16000] },
  { key: 'museum', name: T('私人大红展厅'), desc: T('每级车位 +2，陈列带出的绝密大红'), costs: [2500, 6000, 12000] },
];
export const turfRow = (k: TurfKey) => TURF.find((t) => t.key === k)!;
export const garageSlots = (p: Profile) => 4 + 2 * p.turf.museum;
export const PAINTS = [0xb3141d, 0x1d4fbf, 0x0f7a4d, 0xe08a12, 0xe9ebec, 0x5a2ea6, 0x0c8ea3, 0x14161a, 0x8f979c, 0xc9b458];
export const PAINT_COST = 120;
export const TOW_COST = 150, RESCUE_COST = 250, SPRAY_COST = 300;
export const rescueCost = (p: Profile) => Math.round(RESCUE_COST * (1 - 0.15 * p.turf.tank));
export const sprayCost = (p: Profile) => Math.round(SPRAY_COST * (1 - 0.12 * p.turf.bodyshop));

// ------------------------------------------------------------------ what a car is with everything on it
export const FATIGUE_FROM = 15;
export const fatigue = (car: OwnedCar) => (car.loaner ? 0 : Math.max(0, car.raids - FATIGUE_FROM));
export interface Effective {
  topKmh: number; speed: number; torque: number; grip: number; brake: number; durability: number; resist: number; reliability: number;
  tank: number; burn: number; nitro: number; smokes: number; runFlat: boolean; spikeProof: boolean; neverStall: boolean;
}
export function effective(car: Pick<OwnedCar, 'model' | 'upgrades' | 'parts'> & { raids?: number; loaner?: boolean }): Effective {
  const b = spec(car.model), u = car.upgrades, has = (p: PartId) => car.parts.includes(p);
  const tired = car.loaner ? 0 : Math.max(0, (car.raids ?? 0) - FATIGUE_FROM);
  const speed = (1 + 0.05 * u.engine) * (has('turbo') ? 1.18 : 1);
  return {
    speed, topKmh: Math.round(b.topKmh * speed),
    torque: (1 + 0.09 * u.engine) * (has('turbo') ? 1.22 : 1),
    grip: (1 + 0.04 * u.tires) * (has('carbon') ? 1.2 : 1), brake: 1 + 0.05 * u.tires,
    durability: Math.round(b.durability * (1 + 0.15 * u.armor) * (has('titanium') ? 1.45 : 1)),
    resist: (1 - 0.09 * u.armor) * (has('titanium') ? 0.75 : 1),
    reliability: has('ecu') ? 99 : Math.max(35, Math.min(99, b.reliability + 8 * u.reliability) - Math.min(20, 0.8 * tired)),
    tank: Math.round(b.tank * (1 + 0.12 * u.fuel)), burn: b.burn * (1 - 0.05 * u.fuel) * (has('ecu') ? 0.75 : 1),
    nitro: Math.round(b.nitro * (1 + 0.25 * u.gadgets) * (has('smokeKit') ? 1.5 : 1)), smokes: b.smoke + u.gadgets + (has('smokeKit') ? 3 : 0),
    runFlat: u.tires >= 3 || has('carbon'), spikeProof: has('carbon'), neverStall: has('ecu'),
  };
}
export function carValue(car: OwnedCar): number {
  if (car.loaner) return 0;
  let v = car.legendary ? LEGENDS.find((l) => l.model === car.model)?.value ?? 14000 : spec(car.model).price;
  for (const u of UPGRADES) for (let i = 0; i < car.upgrades[u.key]; i++) v += upgradeCost(u.key, i);
  for (const p of car.parts) v += part(p).value;
  return Math.round(v);
}
export const repairCost = (p: Profile, car: OwnedCar) => {
  const miss = effective(car).durability - car.durability;
  return miss < 1 ? 0 : Math.ceil(miss * (1.2 + carBase(car) / 9000) * Math.min(2.5, 1 + 0.06 * fatigue(car)) * (1 - 0.12 * p.turf.bodyshop));
};
const carBase = (car: OwnedCar) => (car.legendary ? 16000 : spec(car.model).price);
export const refuelCost = (p: Profile, car: OwnedCar) => { const m = effective(car).tank - car.fuel; return m < 0.5 ? 0 : Math.ceil(m * 1.4); };
export const serviceCost = (p: Profile, car: OwnedCar) => { const m = effective(car).reliability - car.reliability; return m < 0.5 ? 0 : Math.ceil(m * (5 + carBase(car) / 6000)); };
/** Breaking a car up returns 40% of its worth, less for wear. */
export const scrapValue = (car: OwnedCar) => (car.loaner ? 0 : Math.round(carValue(car) * 0.4 * (0.5 + 0.5 * Math.min(1, car.durability / effective(car).durability))));
/** The exchange keeps 10%. */
export const sellPrice = (id: PartId) => Math.round(part(id).value * 0.9);
