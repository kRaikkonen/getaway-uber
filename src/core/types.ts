// The contract between the modules. Changing it needs the lead's word: everyone compiles against it.
// World: three.js metres, +x east, +y up, -z north. Heading h: forward = (sin h, 0, -cos h); 0 north, + clockwise.
// Speeds m/s (x 3.6 = km/h). Plain numbers and arrays only: src/game runs in Node without three.

export interface V3 { x: number; y: number; z: number }
export enum Surface { None = 0, Asphalt = 1, Gravel = 2, Dirt = 3, Grass = 4, Pavement = 5 }
export interface Ground { y: number; nx: number; ny: number; nz: number; surface: Surface }

// ------------------------------------------------------------------ city (src/city/cityQuery.ts implements CityQuery)
export interface RoadNode { id: number; x: number; y: number; z: number; edges: number[] }
/** pts: x,z pairs from a to b, the centre line. kind: the OSM class, or 'alley' for the gravel lanes. */
export interface RoadEdge { id: number; a: number; b: number; len: number; width: number; lanes: number; oneway: boolean; kind: string; name: string; surface: Surface; pts: Float32Array | number[] }
export interface RoadGraph { nodes: RoadNode[]; edges: RoadEdge[] }
export interface NearRoad { edge: number; t: number; x: number; z: number; dist: number; heading: number; width: number }
export type PoiKind = 'garage' | 'fuel' | 'hide' | 'paint' | 'breaker' | 'impound' | 'stop';
/** r: the radius within which it works. 'stop': kerbside places where passengers and crews wait / are dropped (many). */
export interface Poi { id: number; kind: PoiKind; name: string; x: number; y: number; z: number; heading: number; r: number }
export interface Contact { nx: number; nz: number; depth: number; x: number; z: number }
export interface CityQuery {
  bounds: { x0: number; z0: number; x1: number; z1: number };
  graph: RoadGraph; pois: Poi[];
  height(x: number, z: number): number;
  /** refY: the caller's height: below a street it chooses the floor down there. */
  ground(x: number, z: number, refY: number, out: Ground): Ground;
  nearestRoad(x: number, z: number, maxDist?: number): NearRoad | null;
  /** A circle touches a building or a solid prop. */
  blocked(x: number, z: number, r: number): boolean;
  /** An upright box (centre, heading, half length, half width) against buildings / walls / solid props: deepest contacts first,
   *  normal pointing out of the obstacle; returns how many were written to out (at most out.length). */
  collide(x: number, z: number, h: number, hl: number, hw: number, out: Contact[]): number;
  /** Line of sight at ground level: true if a building is in between. */
  sightBlocked(x0: number, z0: number, x1: number, z1: number): boolean;
}

// ------------------------------------------------------------------ cars
/** The game's own nine by name; the imported ones (src/vehicle/more.ts) by their key. */
export type CarModel = string;
export type OwnModel = 'altima' | 'bmw' | 's4' | 'mazda3' | 's3' | 'wrx' | 'm5' | 'a7l' | 'a3rally';
/** The folder of each in public/cars. */
const DIRS: Record<OwnModel, string> = { altima: 'Altima', bmw: 'BMW325i', s4: 'S4', mazda3: 'Mazda3', s3: 'S3', wrx: 'Impreza', m5: 'M5', a7l: 'A7L', a3rally: 'A3SP3' };
export const CAR_DIR: Record<CarModel, string> = new Proxy(DIRS as Record<string, string>, { get: (t, k: string) => t[k] ?? k });
export type CarRole = 'player' | 'cop' | 'interceptor' | 'suv' | 'rival' | 'boss' | 'civ';
/** Every car in the world, whoever simulates it. pos: on the ground under its middle. */
export interface CarBody {
  id: number; role: CarRole; model: CarModel;
  /** sRGB hex; livery: '' or a named one ('police', 'boss1'..'boss6', 'legend'). */
  paint: number; livery: string;
  pos: V3; heading: number; pitch: number; roll: number;
  vel: V3; yawRate: number;
  hl: number; hw: number; hh: number; mass: number;
  steer: number; throttle: number; brake: number; handbrake: number;
  wheelSpin: number; slip: number;         // slip 0..1: tyre squeal and smoke
  headlights: boolean; siren: boolean; nitro: boolean;
  /** 0 whole .. 1 wrecked: smoke, fire */
  damage: number; punctured: boolean;
  /** Impulse (kg m/s) at an offset from the middle, world axes; push moves it out of an overlap. */
  impulse(jx: number, jz: number, rx: number, rz: number): void;
  push(dx: number, dz: number): void;
}
/** What the game does to the player's physics, every step. */
export interface VehicleMods {
  maxSpeedMult: number; torqueMult: number; gripMult: number; steerBias: number; brakeMult: number;
  engineEnabled: boolean; nitroActive: boolean;
}
export const NEUTRAL_MODS: VehicleMods = { maxSpeedMult: 1, torqueMult: 1, gripMult: 1, steerBias: 0, brakeMult: 1, engineEnabled: true, nitroActive: false };
/** The player's car: src/vehicle/playerCar.ts (rally physics) implements it; the game only sees this. */
export interface PlayerVehicle extends CarBody {
  readonly speed: number; readonly forwardSpeed: number; readonly rpm: number; readonly redline: number; readonly gear: number; readonly airborne: boolean;
  setModel(m: CarModel, paint: number, livery: string, rim?: string): void; /** other wheels: "design.finish" */ rim?: string;
  place(x: number, z: number, heading: number): void;
  step(dt: number, c: Controls, mods: VehicleMods): void;
}

// ------------------------------------------------------------------ input
export interface Controls {
  steer: number; throttle: number; brake: number; handbrake: number;   // -1..1 (right +), 0..1
  nitro: boolean;
  /** Presses since the last frame (cleared by the main loop). */
  press: { smoke: boolean; engine: boolean; camera: boolean; impound: boolean; refuel: boolean; tow: boolean; stash: boolean; horn: boolean; pause: boolean; crank: boolean };
}

// ------------------------------------------------------------------ economy
export type UpgradeKey = 'engine' | 'tires' | 'armor' | 'reliability' | 'fuel' | 'gadgets';
export type PartId = 'turbo' | 'titanium' | 'ecu' | 'carbon' | 'smokeKit';
export type RelicId = 'diamond' | 'gold' | 'watch';
export type TurfKey = 'bodyshop' | 'tank' | 'scanner' | 'stash' | 'museum';
export type TierId = 'day' | 'midnight' | 'redalert';
export interface OwnedCar {
  uid: string; model: CarModel; loaner: boolean; legendary: boolean; name: string; /** a free trial car: whole before every run, never lost */ trial?: boolean;
  paint: number; livery: string; /** other wheels, "design.finish" */ rim?: string; upgrades: Record<UpgradeKey, number>; parts: PartId[];
  durability: number; fuel: number; reliability: number; raids: number;
}
export interface Profile {
  version: number; cash: number; cars: OwnedCar[]; selected: string; chose?: boolean;   // chose: has picked a car by hand
  stashParts: Partial<Record<PartId, number>>; turf: Record<TurfKey, number>; museum: Partial<Record<RelicId, number>>;
  beaten: string[];                     // the liveries of the bosses beaten
  market: { part: PartId; price: number; sold: boolean }[];
  stats: { raids: number; extracted: number; busted: number; wrecked: number; earned: number; bestStreak: number };
  settings: { muted: boolean; camera: number; kmh: boolean; gforce: boolean; weather: WeatherSetting; /** day runs: 0 noon and evening in turn, 1 noon, 2 evening */ hour: number };
}
export interface CarSpecRow {
  model: CarModel; name: string; tag: string; blurb: string; drive: 'FWD' | 'RWD' | 'AWD'; price: number; buyable: boolean; make?: string;
  topKmh: number; accel: number; handling: number; durability: number; tank: number; burn: number; reliability: number; nitro: number; smoke: number;
}
export type LootItem = { uid: number; kind: 'relic'; id: RelicId; name: string; value: number } | { uid: number; kind: 'part'; id: PartId; name: string; value: number };

// ------------------------------------------------------------------ a raid / a race as the UI and the renderer see it
import type { Person } from '../game/boarding.ts';
export type JobState = 'waiting' | 'carrying' | 'done' | 'taken';
export interface Job {
  id: number; legal: boolean; tier: number; title: string; pay: number; tip: number; heat: number;
  pickup: Poi; dropoff: Poi; state: JobState; hold: number; timeLeft: number; timeMax: number; stars: number; by: number;   // by: the CarBody id of a rival that has it, or 0
}
export interface Roadblock { id: number; x: number; y: number; z: number; heading: number; half: number; spikes: boolean; age: number }
export interface SmokeCloud { x: number; y: number; z: number; r: number; age: number; life: number }
/** A gas station at work on the player's car (src/game/workshop.ts). offer: he rolls past the pump; work; wait: begun, but the car moves; broke: the money is gone. */
export type RepairPart = 'tyre' | 'body' | 'engine';
/** progress 0..1 of this stop's work; cost: all of it, $; paid: so far; left: what the rest costs. */
export interface RepairView { state: 'offer' | 'work' | 'wait' | 'broke'; part: RepairPart; progress: number; cost: number; paid: number; left: number }
export interface BreakerState { poi: Poi; fallen: number }              // 0 standing .. 1 down
export type Pursuit = 'CLEAR' | 'CHASE' | 'COOLDOWN';
export interface RaidState {
  /** those who wait, get in, get out (src/game/boarding.ts), and the player's rear doors, 0 shut .. 1 open */
  people: Person[]; doors: [number, number];
  tier: TierId; time: number; heat: number; pursuit: Pursuit; cooldown: number; bust: number;
  hidden: boolean; earned: number; streak: number; mult: number;
  jobs: Job[]; active: Job | null; trunk: LootItem[]; safe: LootItem[]; safeSlots: number;
  canExtract: boolean; atGarage: number;                                // atGarage 0..1: the hold in a green garage
  impound: { poi: Poi; model: CarModel; name: string; paint: number; livery: string; cost: number; taken: boolean; near: boolean } | null;
  breakers: BreakerState[]; roadblocks: Roadblock[]; smokes: SmokeCloud[]; /** at a gas station with something to mend */ repair: RepairView | null;
  objective: string;
}
/** The way over the streets from the player through the next checkpoint to the one after it: a point every `step` metres (x, z).
 *  at: index of the next checkpoint on it; turn: the turn there in radians, right positive; leg: metres from there to the one after, 0 at the finish; then: the turn at that one; rev counts the changes. */
export interface RaceWay { pts: Float32Array; n: number; step: number; at: number; turn: number; leg: number; then: number; rev: number }
export interface RaceState { guide: RaceWay; boss: number; bossName: string; countdown: number; time: number; checkpoints: V3[]; next: number; bossNext: number; position: 1 | 2; pot: string }
export interface Survival {
  fuel: number; tank: number; durability: number; durabilityMax: number; reliability: number;
  stalled: boolean; cranks: number; cranksNeeded: number; misfire: number; puncture: number; nitro: number; nitroMax: number; smokes: number;
  refuel: number; canRescue: boolean; canTow: boolean;                  // refuel 0..1: the emergency delivery under way
}
export interface RunResult { outcome: 'extracted' | 'busted' | 'wrecked' | 'towed' | 'race-won' | 'race-lost'; title: string; lines: { label: string; value: string; tone?: 'good' | 'bad' | 'gold' }[]; cash: number; loot: LootItem[]; lostCar: string | null; newCar: string | null }
/** The weather of a run (src/render/weather.ts). rain 0.35 light, 1 heavy; wet 0 dry .. 1 soaked; snow: the cover 0..1; water: how full the puddles stand;
 *  flakes: how hard it snows; cloud 0 the hour's clear sky .. 1 closed. */
export type WeatherKind = 'clear' | 'light' | 'heavy' | 'snow';
export type WeatherSetting = 'random' | WeatherKind;
export interface WeatherView { readonly kind: WeatherKind; readonly rain: number; readonly wet: number; readonly snow: number; readonly water: number; readonly flakes: number; readonly cloud: number }
export type Phase = 'garage' | 'raid' | 'race' | 'result';
export interface GameView {
  phase: Phase; profile: Profile; raid: RaidState | null; race: RaceState | null; survival: Survival | null; result: RunResult | null;
  /** Every car but the player's. */
  cars: CarBody[]; player: PlayerVehicle; paused: boolean; weather: WeatherView; /** this day run is driven after sunset */ evening: boolean;
}
export type Command =
  | { t: 'select'; uid: string } | { t: 'buy'; model: CarModel } | { t: 'upgrade'; uid: string; key: UpgradeKey } | { t: 'paint'; uid: string; color: number } | { t: 'body'; uid: string; wide: boolean } | { t: 'wheels'; uid: string; rim: string }
  | { t: 'repair' | 'refuel' | 'service' | 'scrap'; uid: string } | { t: 'fit' | 'unfit'; uid: string; part: PartId }
  | { t: 'turf'; key: TurfKey } | { t: 'sellPart'; part: PartId } | { t: 'buyOffer'; i: number }
  | { t: 'start'; tier: TierId } | { t: 'race'; boss: number } | { t: 'continue' } | { t: 'stash'; uid: number } | { t: 'pause'; on: boolean } | { t: 'abandon' } | { t: 'setting'; key: 'muted' | 'camera' | 'kmh' | 'gforce' | 'hour'; value: boolean | number } | { t: 'setting'; key: 'weather'; value: WeatherSetting } | { t: 'reset' };
/** ok: done; else why not (shown to the player, Chinese). */
export type CommandResult = { ok: true } | { ok: false; why: string };

// ------------------------------------------------------------------ events: game -> sound, screen, effects
export type Tone = 'info' | 'good' | 'bad' | 'gold' | 'police';
export interface GameEvents {
  alert: { text: string; tone: Tone }; banner: { title: string; sub: string; tone: Tone; big: boolean };
  crash: { x: number; y: number; z: number; force: number; player: boolean };   // force: m/s of closing speed
  nearMiss: { side: number; speed: number }; pickup: { legal: boolean }; dropoff: { pay: number; legal: boolean; mult: number }; jackpot: { item: LootItem };
  heat: { from: number; to: number }; pursuit: { state: Pursuit }; misfire: {}; stall: {}; crank: { ok: boolean }; puncture: {}; smoke: {}; painted: { color: number }; refuelled: {};
  breaker: { poi: Poi }; roadblock: { block: Roadblock }; steal: { rivalId: number }; diverted: {}; unlock: { model: CarModel };
  countdown: { n: number }; checkpoint: { n: number }; end: { outcome: RunResult['outcome'] }; ui: { kind: 'tap' | 'buy' | 'deny' | 'equip' };
}
