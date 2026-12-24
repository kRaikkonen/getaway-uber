// What more.ts holds of an imported car; the tables of the game (SPECS, FIGURES, LAMPS, ...) take it from there.
import type { Character } from './carSpecs.ts';
import type { Figures } from './carFigures.ts';
export interface MoreCar {
  /** c coupe s saloon w estate h hatch u SUV */ body: string;
  make: string; nick: string; name: string; /** Chinese, English */ tag: string[]; blurb: string[];
  drive: string; price: number; topKmh: number; accel: number; handling: number; durability: number; tank: number; burn: number; reliability: number; nitro: number; smoke: number;
  /** the real car's 0-100 km/h, for the tests */ t100: number;
  paint: number; dims: number[]; ch: Omit<Character, 'slide'> & { slide: number[] }; fig: Omit<Figures, 'front' | 'rear' | 'size'> & { front: number[]; rear: number[]; size: number[] };
  engine: string; /** Unity frame */ eye: number[]; bonnet: number[]; lamps?: unknown; panel?: unknown; /** wears a picture for paint: cannot be sprayed */ fixedPaint?: boolean;
}
