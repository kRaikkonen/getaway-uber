// Port of LensDropSim, LensFilm and LensWeatherMath (Camera/Runtime), the rain parts: the CPU simulation of water on
// the camera lens - drops landing (more and smaller near the focus while driving), running drops that shed beads and
// leave residual trails and take in what they touch, the hanging mist beads, evaporation, the radial streaming out of
// the focus at speed, the water's inertia (G-force), and the water film under them. Domain: [0, width] x [0, 1], y up
// (1 = the screen height, width = the aspect). Snow flakes, frost and the windscreen wipers are not ported (winter /
// driver view).

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth01 = (x: number) => { x = clamp01(x); return x * x * (3 - 2 * x); };
const moveTowards = (a: number, b: number, d: number) => (Math.abs(b - a) <= d ? b : a + Math.sign(b - a) * d);
const invLerp = (a: number, b: number, v: number) => (a === b ? 0 : clamp01((v - a) / (b - a)));

// ---- LensWeatherMath
export const LWM = {
  rainRateFactor(rain: number) {
    rain = clamp01(rain);
    if (rain <= 0) return 0;
    return clamp01(rain / 0.15) * (1 + clamp01((rain - 0.35) / 0.65));
  },
  dropSizeVariation(pick: number, u: number) {
    if (pick < 0.25) return lerp(0.45, 0.7, u);
    if (pick > 0.88) return lerp(1.5, 2.2, u);
    return lerp(0.85, 1.15, u);
  },
  mergeRadius(a: number, b: number) { a = Math.max(a, 0); b = Math.max(b, 0); return Math.cbrt(a * a * a + b * b * b); },
  shedRadius(r: number, bead: number) { const v = r * r * r - bead * bead * bead; return v > 0 ? Math.cbrt(v) : 0; },
  runRadius(base: number, drive: number) { return drive > 1e-4 ? base / Math.sqrt(drive) : Infinity; },
  runSpeed(r: number, runR: number, drive: number, ref: number, max: number) {
    if (!(r > runR) || runR <= 0) return 0;
    return Math.min(max, ref * drive * Math.sqrt(r / runR - 1));
  },
  airflow(kmh: number, start: number, full: number) { const t = invLerp(start, Math.max(full, start + 1), kmh); return t * t * (3 - 2 * t); },
  clearRadius(air: number, scale: number) { return air > 0.15 ? scale * (0.003 + 0.009 * air) : 0; },
  lensAir(px: number, py: number, width: number): [number, number] {
    const cx = px - 0.5 * width, cy = py - 0.5;
    const m = Math.hypot(cx, cy);
    const rx = m > 1e-4 ? cx / m : 0, ry = m > 1e-4 ? cy / m : 0;
    return [rx * 0.55, ry * 0.55 + 0.9];
  },
  radialFlow(px: number, py: number, fx: number, fy: number, amount: number, gain: number): [number, number] {
    const dx = px - fx, dy = py - fy;
    const m = Math.hypot(dx, dy);
    if (!(amount > 0) || gain <= 0 || m < 1e-6) return [0, 0];
    const k = gain * clamp01(amount) * (0.08 + m) / (0.5 * m);
    return [dx * k, dy * k];
  },
  radialAmount(kmh: number, fwd: number, start: number, full: number) { return fwd < -1 ? 0 : LWM.airflow(kmh, start, full); },
  radialGravityShare(a: number) { return 1 - 0.85 * clamp01(a); },
  /** vCam: velocity in camera axes (x right, y up, z forward). */
  velocityFocus(vx: number, vy: number, vz: number, tanHalfY: number, maxOffset: number): [number, number] {
    if (vz <= 1 || tanHalfY <= 1e-4) return [0, 0];
    let ox = vx * (0.5 / (vz * tanHalfY)), oy = vy * (0.5 / (vz * tanHalfY));
    const m = Math.hypot(ox, oy), mx = Math.max(0, maxOffset);
    if (m > mx) { ox *= mx / m; oy *= mx / m; }
    const s = smooth01((vz - 1) / 3);
    return [ox * s, oy * s];
  },
  centreSizeScale(d: number, amount: number) { return lerp(1, 0.5 + 0.5 * smooth01(d / 0.45), clamp01(amount)); },
};

function events(rate: number, dt: number, carry: { v: number }) {
  carry.v += Math.max(0, rate) * Math.max(0, dt);
  const n = Math.floor(carry.v);
  carry.v -= n;
  return n;
}

// ---- LensFilm
export class LensFilm {
  static readonly Rows = 48;
  static readonly MaxThickness = 1.5;
  cols = 0;
  cur!: Float32Array;
  private tmp!: Float32Array;
  total = 0;
  private width = 1;
  private rng: number;
  private splat = { v: 0 };
  /** water that lands together: more of it a splash, spread wider (the windscreen, so that it meets into sheets) */
  pool = 1;
  /** a multiplier on how long the water stays */
  life = 1;
  constructor(seed: number) { this.rng = seed >>> 0 || 1; this.resize(1.78); }
  resize(w: number) {
    this.width = Math.max(0.2, w);
    const cols = Math.min(256, Math.max(8, Math.round(LensFilm.Rows * this.width)));
    if (cols === this.cols && this.cur) return;
    this.cols = cols;
    this.cur = new Float32Array(cols * LensFilm.Rows);
    this.tmp = new Float32Array(cols * LensFilm.Rows);
    this.total = 0;
  }
  clear() { this.cur.fill(0); this.total = 0; }
  private rand() {
    let r = this.rng;
    r ^= r << 13; r >>>= 0; r ^= r >>> 17; r ^= r << 5; r >>>= 0;
    this.rng = r;
    return (r & 0xffffff) / 16777216;
  }
  deposit(x: number, y: number, amount: number) {
    if (!(amount > 0)) return;
    const gx = x / this.width * this.cols - 0.5, gy = y * LensFilm.Rows - 0.5;
    const x0 = Math.floor(gx), y0 = Math.floor(gy);
    const fx = gx - x0, fy = gy - y0;
    this.add(x0, y0, amount * (1 - fx) * (1 - fy));
    this.add(x0 + 1, y0, amount * fx * (1 - fy));
    this.add(x0, y0 + 1, amount * (1 - fx) * fy);
    this.add(x0 + 1, y0 + 1, amount * fx * fy);
  }
  private add(x: number, y: number, a: number) {
    if (x < 0 || y < 0 || x >= this.cols || y >= LensFilm.Rows) return;
    const i = y * this.cols + x;
    this.cur[i] = Math.min(LensFilm.MaxThickness, this.cur[i] + a);
  }
  /** How it changes across and up at (x, y), and how much there is. */
  slope(x: number, y: number): [number, number, number] {
    const gx = x / this.width * this.cols - 0.5, gy = y * LensFilm.Rows - 0.5;
    return [this.sample(gx + 0.8, gy) - this.sample(gx - 0.8, gy), this.sample(gx, gy + 0.8) - this.sample(gx, gy - 0.8), this.sample(gx, gy)];
  }
  private sample(gx: number, gy: number) {
    const C = this.cols, R = LensFilm.Rows, c = this.cur;
    gx = Math.min(Math.max(gx, 0), C - 1.001);
    gy = Math.min(Math.max(gy, 0), R - 1.001);
    const x0 = gx | 0, y0 = gy | 0, fx = gx - x0, fy = gy - y0;
    const i = y0 * C + x0;
    const a = lerp(c[i], c[i + 1], fx), b = lerp(c[i + C], c[i + C + 1], fx);
    return lerp(a, b, fy);
  }
  step(flow: (x: number, y: number) => [number, number], filmSpeed: number, rain: number, air: number, dt: number) {
    if (dt <= 0) return;
    const C = this.cols, R = LensFilm.Rows;
    const cw = this.width / C, ch = 1 / R;
    // the cells sample from upstream (gx = x - v dt / cw: cell index units, as the original)
    for (let y = 0; y < R; y++)
      for (let x = 0; x < C; x++) {
        const [vx, vy] = flow((x + 0.5) * cw, (y + 0.5) * ch);
        this.tmp[y * C + x] = this.sample(x - vx * filmSpeed * dt / cw, y - vy * filmSpeed * dt / ch);
      }
    const halfLife = this.life * (rain > 0.02 ? 9 : 3.5) / (1 + 1.5 * air);
    const keep = Math.pow(0.5, dt / halfLife);
    const k = clamp01(dt * 1.5);
    let total = 0;
    const t = this.tmp;
    for (let y = 0; y < R; y++)
      for (let x = 0; x < C; x++) {
        const i = y * C + x;
        const c = t[i];
        const l = x > 0 ? t[i - 1] : c, r = x < C - 1 ? t[i + 1] : c;
        const d = y > 0 ? t[i - C] : c, u = y < R - 1 ? t[i + C] : c;
        let v = (c + k * (0.25 * (l + r + d + u) - c)) * keep;
        if (v < 1e-3) v = 0;
        this.cur[i] = v;
        total += v;
      }
    this.total = total;
    const n = events(rain * rain * 26 * this.width, dt, this.splat);
    for (let s = 0; s < n; s++) {
      const cx = this.rand() * this.width, cy = this.rand();
      const a = 0.08 + 0.22 * this.rand();
      const blobs = Math.round((2 + Math.floor(this.rand() * 4)) * this.pool), wide = 3.5 * Math.sqrt(this.pool);
      for (let b = 0; b < blobs; b++) {
        const ox = (this.rand() - 0.5) * wide * ch, oy = (this.rand() - 0.5) * wide * ch;
        this.deposit(cx + ox, cy + oy, a * (0.5 + this.rand()));
      }
    }
  }
}

/** How hard a drop holds on, by its seed (a multiple of the size at which it lets go): mostly little, now and then much. */
const holdOf = (seed: number, glass: boolean) => (glass ? 0.55 + 1.75 * seed ** 2.5 : 0.6 + 1.0 * seed ** 2);

// ---- LensDropSim
export interface LensSettings {
  /** a small drop's size as against the S4's windscreen (lengths are shares of the pane's) */ scale?: number;
  sizeScale: number; rainRate: number; speedForRateDouble: number;
  dropRadius: [number, number]; runRadius: number; runSpeed: number; maxRunSpeed: number;
  gravity: [number, number]; airGain: number; airKmh: [number, number]; evaporation: number;
  radialGain: number; radialKmh: [number, number]; centreBias: number; centreClear: number;
  inertiaGain: number; filmSpeed: number; filmTrail: number; filmRain: number;
  mistRate: number; mistRadius: [number, number]; mistCap: number; noTrails: boolean;
  /** a windscreen: the airflow runs up the glass and spreads to its sides */
  airIsGlass?: boolean;
  /** no drop grows past this (by its seed) */
  largest?: [number, number];
  /** drops are drawn into the course of the water before them, and stick and slip */
  follows?: boolean;
  /** side windows: which way the airflow drives the water (across, up); there are two of them in the domain, side by side */
  airDir?: [number, number];
}

/** Rain lands on a standing car as on one at 5 km/h (the user's wish: at rest there was next to none). */
export const STANDS_AS = 5 / 3.6;

/** The windscreen (Unity: Settings.GlassDefaults); lengths in units of the glass's length up the slope. The air spreads the
 *  water further to the sides and it answers the g-forces more than there (the drops hardly moved). Only the drops on the
 *  move: the standing beads are the windscreen shader's (car/wipers). */
export const GlassSettings: LensSettings = {
  sizeScale: 1, rainRate: 3.2, speedForRateDouble: 6,   // only what is large enough to run: the small rain is car/glassWater's
 
  dropRadius: [0.0034, 0.0078], runRadius: 0.0042, largest: [0.0042, 0.0105], runSpeed: 1.15, maxRunSpeed: 0.7,
  gravity: [0, -0.55], airGain: 1.15, airKmh: [22, 140], evaporation: 0.0002,
  radialGain: 0, radialKmh: [0, 0], centreBias: 0, centreClear: 0, airIsGlass: true, follows: true,
  inertiaGain: 1.5, filmSpeed: 0, filmTrail: 1.1, filmRain: 0,   // the film: where water has run, for the drops to follow
  mistRate: 0, mistRadius: [0, 0], mistCap: 0, noTrails: true,   // what they leave behind is in the surface (car/glassWater)
};
/** The front side windows: the same water; the airflow takes it backwards (and holds most of its weight at speed). */
export const SideSettings: LensSettings = { ...GlassSettings, rainRate: 2.6, speedForRateDouble: 9, airDir: [1.25, 0.72], airKmh: [12, 125], filmTrail: 0 };

/** A wiper in domain units: pivot, the blade's inner and outer radius. Angles in degrees from +x, counter-clockwise. */
export interface GlassBlade {
  x: number; y: number; r0: number; r1: number;
  /** how far the blade's inner and outer end lie off the arm's angle (degrees): it is carried at a slant */
  d0: number; d1: number;
}

export interface LensInputs {
  rain: number; speedKmh: number; forwardSpeed: number;
  focusX: number; focusY: number; inertiaX: number; inertiaY: number;
}

const KIND_DROP = 0, KIND_BEAD = 1, KIND_TRAIL = 3;
/** the car's g (in g) that the small drops on the glass still withstand */
export const G_HOLDS = 0.14;
const MAX_PARTICLES = 1024, MAX_TRAILS = 1600;
export const MAX_PRIMITIVES = MAX_PARTICLES + MAX_TRAILS;

interface Particle {
  x: number; y: number; dx: number; dy: number; r: number; speed: number; seed: number; phase: number;
  travelled: number; tfx: number; tfy: number; kind: number; running: boolean; moved: boolean; windOnly: boolean;
  /** a small drop that the car's g has pulled off its place: it goes slowly, a little way, and dries */ slip: boolean;
}
interface Trail { ax: number; ay: number; bx: number; by: number; w: number; wet: number; seed: number; age: number }

const CELL = 0.1, GW = 60, GH = 11;

export class LensDropSim {
  sizeScaleDbg = 1; stretchScale = 1; trailLifeScale = 1; speedStretchScale = 1;
  noGravityAboveKmh = 0;
  beadDisc = 0;
  width = 16 / 9;
  radialAmount = 0;
  readonly film: LensFilm;
  private p: Particle[] = [];
  private count = 0;
  private trails: Trail[] = [];
  private trailHead = 0; private trailCount = 0;
  private rng: number;
  private rainCarry = { v: 0 }; private mistCarry = { v: 0 }; private slipCarry = { v: 0 };
  private stepKmh = 0;
  private head = new Int32Array(GW * GH);
  private next = new Int32Array(MAX_PARTICLES);
  // this step's surface flow (for the film)
  private fg: [number, number] = [0, 0]; private ff: [number, number] = [0, 0]; private fi: [number, number] = [0, 0];
  private fr = 0; private fa = 0; private fs = false;
  private readonly flowFn = (x: number, y: number) => this.surfaceFlow(x, y);

  constructor(public settings: LensSettings, seed: number) {
    this.rng = seed >>> 0 || 1;
    this.film = new LensFilm((Math.imul(seed, 2654435761 | 0) + 1) >>> 0);
    for (let i = 0; i < MAX_PARTICLES; i++)
      this.p.push({ x: 0, y: 0, dx: 0, dy: -1, r: 0, speed: 0, seed: 0, phase: 0, travelled: 0, tfx: 0, tfy: 0, kind: 0, running: false, moved: false, windOnly: false, slip: false });
    for (let i = 0; i < MAX_TRAILS; i++) this.trails.push({ ax: 0, ay: 0, bx: 0, by: 0, w: 0, wet: 0, seed: 0, age: 0 });
  }

  get hasContent() { return this.count > 0 || this.trailCount > 0 || this.film.total > 0.05; }

  private surfaceFlow(x: number, y: number): [number, number] {
    const s = this.settings;
    let ax: number, ay: number;
    if (this.fs) [ax, ay] = LWM.radialFlow(x, y, this.ff[0], this.ff[1], this.fr, s.radialGain);
    else { [ax, ay] = this.air(x, y); ax *= this.fa * s.airGain; ay *= this.fa * s.airGain; }
    return [this.fg[0] + ax + this.fi[0], this.fg[1] + ay + this.fi[1]];
  }

  private air(x: number, y: number): [number, number] {
    if (!this.settings.airIsGlass) return LWM.lensAir(x, y, this.width);
    if (this.settings.airDir) return this.settings.airDir;
    const side = Math.min(1, Math.max(-1, (x - 0.5 * this.width) / Math.max(0.5 * this.width, 1e-3)));
    return [0.62 * side, 0.18];   // to the pillars more than up: the water keeps running down until well over 70 km/h
  }

  /** fill: the stretch is the way gone in the last step instead of the look of speed */
  sweep = false; private lastDt = 0;
  /** A blade moved from angle a0 to a1: it takes the drops, trails and film it passes along (what it pushes before it is
   *  car/glassWater's). */
  wipe(b: GlassBlade, a0: number, a1: number) {
    const lo = Math.min(a0, a1) - 1, hi = Math.max(a0, a1) + 1, r0 = b.r0 * b.r0, r1 = b.r1 * b.r1 * 1.02;
    const swept = (x: number, y: number) => {
      const dx = x - b.x, dy = y - b.y, d = dx * dx + dy * dy;
      if (d < r0 || d > r1) return false;
      const a = Math.atan2(dy, dx) * 180 / Math.PI - lerp(b.d0, b.d1, clamp01((Math.sqrt(d) - b.r0) / (b.r1 - b.r0)));
      return a >= lo && a <= hi;
    };
    for (let i = 0; i < this.count; i++) { const q = this.p[i]; if (q.r > 0 && swept(q.x, q.y)) q.r = 0; }
    this.compact();
    for (let i = 0; i < this.trailCount; i++) { const t = this.trails[i]; if (swept(0.5 * (t.ax + t.bx), 0.5 * (t.ay + t.by))) t.wet = 0; }
    const f = this.film, cw = this.width / f.cols, ch = 1 / LensFilm.Rows;
    for (let y = 0; y < LensFilm.Rows; y++) for (let x = 0; x < f.cols; x++) if (f.cur[y * f.cols + x] > 0 && swept((x + 0.5) * cw, (y + 0.5) * ch)) f.cur[y * f.cols + x] *= 0.1;
  }

  setWidth(w: number) {
    w = Math.min(5.9, Math.max(0.25, w));
    if (Math.abs(w - this.width) < 1e-4) return;
    const k = w / this.width;
    for (let i = 0; i < this.count; i++) this.p[i].x *= k;
    this.width = w;
    this.film.resize(w);
  }

  clear() {
    this.trailCount = this.trailHead = 0;
    this.film.clear();
    this.count = 0;
    this.rainCarry.v = this.mistCarry.v = this.slipCarry.v = 0;
    this.radialAmount = 0;
  }

  private rand() {
    let x = this.rng;
    x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0;
    this.rng = x;
    return (x >>> 8) * (1 / 16777216);
  }

  private addTrail(ax: number, ay: number, bx: number, by: number, w: number) {
    const t = this.trails[this.trailHead];
    t.ax = ax; t.ay = ay; t.bx = bx; t.by = by; t.w = w; t.wet = 1; t.seed = this.rand(); t.age = 0;
    this.trailHead = (this.trailHead + 1) % MAX_TRAILS;
    if (this.trailCount < MAX_TRAILS) this.trailCount++;
  }

  private inCentreClear(x: number, y: number, fx: number, fy: number, streaming: boolean) {
    const c = this.settings.centreClear;
    if (c <= 0) return false;
    const cx = streaming ? fx : 0.5 * this.width, cy = streaming ? fy : 0.5;
    return (x - cx) ** 2 + (y - cy) ** 2 < c * c;
  }

  private stepTrails(rain: number, air: number, dt: number) {
    const life = (rain > 0.02 ? 8 : 3.5) / (1 + 0.5 * air) * Math.max(this.trailLifeScale, 0.05);
    const k = dt / life;
    let w = 0;
    for (let i = 0; i < this.trailCount; i++) {
      const t = this.trails[i];
      t.wet -= k; t.age += dt;
      if (t.wet <= 0) continue;
      if (w !== i) { const o = this.trails[w]; this.trails[w] = t; this.trails[i] = o; }
      w++;
    }
    this.trailCount = w;
    this.trailHead = w % MAX_TRAILS;
  }

  private add(x: number, y: number, r: number, kind: number): number {
    if (this.count >= MAX_PARTICLES || r <= 0) return -1;
    const i = this.count++;
    const q = this.p[i];
    q.x = x; q.y = y; q.r = r; q.kind = kind; q.dx = 0; q.dy = -1; q.speed = 0;
    q.seed = this.rand(); q.phase = this.rand() * 6.2831853; q.travelled = 0; q.tfx = 0; q.tfy = 0;
    q.running = false; q.moved = true; q.slip = false;
    q.windOnly = kind === KIND_DROP && this.noGravityAboveKmh > 0 && this.stepKmh > this.noGravityAboveKmh;
    return i;
  }

  /** Debug / screenshots: n drops of mixed sizes at once (the state after a minute of rain). */
  prefill(n: number) {
    const s = this.settings;
    for (let i = 0; i < n && this.count < MAX_PARTICLES; i++) {
      const u = this.rand();
      const r = s.sizeScale * lerp(s.dropRadius[0], s.dropRadius[1] * 1.3, u * u * u);
      this.add(this.rand() * this.width, this.rand(), r, KIND_DROP);
    }
  }

  /** Drops flung over the glass from (x, y), up to reach away: they fly outwards, turn into the flow and stick. */
  burst(x: number, y: number, reach: number, much: number) {
    for (let k = 0, n = Math.round(14 + 46 * much); k < n; k++) {
      const a = this.rand() * 2 * Math.PI, o = reach * (0.1 + 0.2 * this.rand()), i = this.add(x + Math.cos(a) * o, y + Math.sin(a) * o * 0.8, (this.settings.scale ?? 1) * lerp(0.0026, 0.0088, this.rand() ** 2.2), KIND_DROP);
      if (i < 0) return;
      const q = this.p[i]; q.running = true; q.dx = Math.cos(a); q.dy = Math.sin(a); q.speed = (2 + 4 * this.rand() ** 1.5) * reach;
    }
  }

  step(inp: LensInputs, dt: number) {
    if (dt <= 0) return;
    dt = Math.min(dt, 0.1); this.lastDt = dt;
    const s = this.settings, sc = s.sizeScale;
    const air = LWM.airflow(inp.speedKmh, s.airKmh[0], s.airKmh[1]);
    const rain = clamp01(inp.rain);
    const raining = rain > 0.02;

    const radial = s.radialGain > 0 ? LWM.radialAmount(inp.speedKmh, inp.forwardSpeed, s.radialKmh[0], s.radialKmh[1]) : 0;
    const streaming = radial > 0;
    this.radialAmount = radial;
    const fx = 0.5 * this.width + inp.focusX, fy = 0.5 + inp.focusY;
    const gs = streaming ? LWM.radialGravityShare(radial) : 1;
    const gx = s.gravity[0] * gs, gy = s.gravity[1] * gs;
    this.stepKmh = inp.speedKmh;
    const windKeeps = this.noGravityAboveKmh > 0 && streaming && inp.speedKmh > this.noGravityAboveKmh - 10;
    const ix = inp.inertiaX * s.inertiaGain, iy = inp.inertiaY * s.inertiaGain;
    this.fg = [gx, gy]; this.ff = [fx, fy]; this.fi = [ix, iy]; this.fr = radial; this.fa = air; this.fs = streaming;
    const W = this.width;

    // ---- landing
    const rateBoost = 1 + (Math.max(0, inp.forwardSpeed) + STANDS_AS) / Math.max(s.speedForRateDouble, 0.1);
    // (a windscreen at speed: the airflow keeps the water in a film, hardly a drop runs on its own)
    const alone = s.airIsGlass && !s.airDir ? 1 - 0.9 * smooth01((inp.speedKmh - 45) / 50) : 1;
    const drops = events(LWM.rainRateFactor(rain) * s.rainRate * W * rateBoost * alone, dt, this.rainCarry);
    const reach = 0.5 * Math.sqrt(W * W + 1);
    for (let i = 0; i < drops; i++) {
      if (this.count >= MAX_PARTICLES) {
        // full: the smallest of a few gives way (its water stays in the height texture), so that rain keeps landing everywhere
        let k = -1;
        for (let t = 0; t < 6; t++) { const j = Math.floor(this.rand() * this.count); if (!this.p[j].running && (k < 0 || this.p[j].r < this.p[k].r)) k = j; }
        if (k < 0) break;
        const o = this.p[k]; this.p[k] = this.p[--this.count]; this.p[this.count] = o;
      }
      const u = this.rand();
      let r = sc * this.sizeScaleDbg * lerp(s.dropRadius[0], s.dropRadius[1] * (0.6 + 0.4 * rain), u * u * u)
        * LWM.dropSizeVariation(this.rand(), this.rand());
      let px = this.rand() * W, py = this.rand();
      if (this.inCentreClear(px, py, fx, fy, streaming)) { px = this.rand() * W; py = this.rand(); }
      if (streaming) {
        if (this.rand() < s.centreBias * radial)
          for (let t = 0; t < 3; t++) {
            const a = this.rand() * 2 * Math.PI;
            const d = reach * Math.pow(clamp01(this.rand()), 1.4);
            const cx = fx + Math.cos(a) * d, cy = fy + Math.sin(a) * d;
            if (cx < 0 || cx > W || cy < 0 || cy > 1) continue;
            px = cx; py = cy;
            break;
          }
        r *= LWM.centreSizeScale(Math.hypot(px - fx, py - fy), radial);
      }
      if (this.inCentreClear(px, py, fx, fy, streaming)) continue;
      this.add(px, py, r, KIND_DROP);
    }
    // the car's g: of the small drops standing everywhere some let go, the more the harder it pulls, and draw a short streak
    const jerk = Math.hypot(inp.inertiaX, inp.inertiaY);
    if (s.airIsGlass && jerk > G_HOLDS) {
      const l = Math.hypot(ix, iy) || 1, n = events(rain * W * 62 * Math.min(1.2, jerk - G_HOLDS) * (0.4 + 0.6 * Math.min(1, inp.speedKmh / 80)), dt, this.slipCarry);
      for (let i = 0; i < n; i++) {
        const k = this.add(this.rand() * W, this.rand(), sc * (s.scale ?? 1) * lerp(0.0028, 0.0056, this.rand() ** 1.7), KIND_DROP);
        if (k < 0) break;
        const q = this.p[k]; q.slip = q.running = true; q.speed = 0.03; q.dx = ix / l; q.dy = iy / l;
      }
    }
    const mist = events(LWM.rainRateFactor(rain) * s.mistRate * W, dt, this.mistCarry);
    for (let i = 0; i < mist && this.count < Math.min(s.mistCap, MAX_PARTICLES); i++) {
      const u = this.rand();
      const mr = sc * this.sizeScaleDbg * lerp(s.mistRadius[0], s.mistRadius[1], u * u * u) * LWM.dropSizeVariation(this.rand(), this.rand());
      const mx = this.rand() * W, my = this.rand();
      if (this.inCentreClear(mx, my, fx, fy, streaming)) continue;
      this.add(mx, my, mr, KIND_BEAD);
    }

    // ---- motion, evaporation
    const evap = s.evaporation * sc * (raining ? 0.25 : 1) * (1 + 2 * air);
    // on the lens the wind takes what is small straight along; on the windscreen everything keeps its weight
    const clearR = s.airIsGlass ? 0 : LWM.clearRadius(streaming ? Math.max(air, radial) : air, sc);
    // the windscreen: standing or slow, nothing holds the water up, and drops no larger than a fingertip's run down it; the
    // wind first balances them (about 45 km/h, where they stay and grow), then drives them up
    const runBase = s.runRadius * sc * (s.airIsGlass ? lerp(0.72, 1, clamp01(air * 4)) : 1);
    for (let i = 0; i < this.count; i++) {
      const q = this.p[i];
      q.r -= evap * (q.kind === KIND_BEAD ? (raining ? 0.5 : 2.5) : 1) * dt;
      if (q.slip && !q.running) q.r -= 0.0016 * sc * dt;   // where it stopped it is a small drop among the others, soon one of them
      if (q.r < 0.0012 * sc) { q.r = 0; continue; }
      if (q.kind === KIND_BEAD) continue;

      let ax: number, ay: number;
      if (streaming) [ax, ay] = LWM.radialFlow(q.x, q.y, fx, fy, radial, s.radialGain);
      else { [ax, ay] = this.air(q.x, q.y); ax *= air * s.airGain; ay *= air * s.airGain; }
      const fX = gx + ax + ix, fY = gy + ay + iy;
      const drive = Math.hypot(fX, fY);
      const fdx = drive > 1e-4 ? fX / drive : 0, fdy = drive > 1e-4 ? fY / drive : 0;

      if (q.r < clearR || (q.windOnly && windKeeps)) {
        q.running = true;
        const am = Math.hypot(ax, ay);
        const bdx = am > 1e-5 ? ax / am : fdx, bdy = am > 1e-5 ? ay / am : fdy;
        q.dx = bdx; q.dy = bdy;
        if (streaming) q.speed = moveTowards(q.speed, 0.15 + 0.5 * am, dt * 6);
        else q.speed = 1.2 * air * 1.3;
      } else {
        // every drop holds on to the glass differently: some let go while small and leave a hair of water, some gather until they
        // are thick; and once on its way a drop runs on until it is well below the size that set it off
        const hold = q.slip ? (jerk > G_HOLDS ? 0.4 + 0.25 * q.seed : 1.7) : s.follows || s.noTrails ? holdOf(q.seed, !!s.airIsGlass) * (q.running ? 0.72 : 1) : 1;
        const runR = LWM.runRadius(runBase, drive) * hold;
        let v = LWM.runSpeed(q.r, runR, drive, s.runSpeed, s.maxRunSpeed * (1 + 1.5 * radial)), pull = 0;
        if (q.slip) v *= 0.32 + 0.4 * q.seed;
        if (s.follows && v > 0) {
          // water is drawn to water: a drop turns into the course of the ones before it and runs quicker there; on dry glass
          // it sticks and slips
          const [sx, sy, wet] = this.film.slope(q.x, q.y);
          const own = 1 - radial;   // streaming outwards nothing turns it aside
          pull = Math.min(0.9, Math.max(-0.9, (-fdy * sx + fdx * sy) * 3.2)) * own;
          v *= radial + own * (0.55 + 0.75 * Math.min(1, wet * 2.2)) * (0.35 + 0.65 * smooth01(0.5 + 0.9 * Math.sin(q.phase * 1.7 + q.seed * 40)));
        }
        if (v > 0) {
          q.running = true;
          q.phase += dt * (2 + 3 * q.seed);
          const wob = (0.35 * Math.sin(q.phase) + (this.rand() < dt * 2 ? (this.rand() - 0.5) * 0.8 : 0)) * (s.airIsGlass ? 1.3 : 1 - 0.75 * radial) - pull;
          const cs = Math.cos(wob), sn = Math.sin(wob);
          const ddx = fdx * cs - fdy * sn, ddy = fdx * sn + fdy * cs;
          const t = 1 - Math.exp(-dt * 8);
          let nx = q.dx + (ddx - q.dx) * t, ny = q.dy + (ddy - q.dy) * t;
          const nl = Math.hypot(nx, ny);
          if (nl > 1e-5) { nx /= nl; ny /= nl; } else { nx = 0; ny = 0; }
          q.dx = nx; q.dy = ny;
          q.speed = moveTowards(q.speed, v, dt * (3 + 6 * radial));
        } else {
          q.speed = moveTowards(q.speed, 0, dt * 1.5);
          if (q.speed <= 0) q.running = false;
        }
      }
      if (!q.running || q.speed <= 0) { q.tfx = 0; q.tfy = 0; continue; }

      const step = q.speed * dt;
      if (q.tfx === 0 && q.tfy === 0) { q.tfx = q.x; q.tfy = q.y; }
      q.x += q.dx * step; q.y += q.dy * step;
      q.moved = true;
      const tx = q.x - q.dx * q.r, ty = q.y - q.dy * q.r;
      const sx = tx - q.tfx, sy = ty - q.tfy;
      const cut = Math.max(3 * q.r, 0.03 * clamp01(q.speed / 0.6));
      if (!s.noTrails && sx * sx + sy * sy > cut * cut) {
        this.addTrail(q.tfx, q.tfy, tx, ty, q.r * (s.airIsGlass ? 0.85 : q.r < clearR ? 0.6 : 0.75));   // on the windscreen a little narrower than the drop
        q.tfx = tx; q.tfy = ty;
      }
      // what stays on the glass behind it is its own water
      if (s.noTrails) q.r = Math.cbrt(Math.max(0, q.r ** 3 - step * q.r * q.r * (s.airIsGlass ? 0.013 : 0.036)));
      this.film.deposit(q.x - q.dx * q.r, q.y - q.dy * q.r, s.filmTrail * step * (q.r / (0.01 * sc)));
      if (q.x < -q.r || q.x > W + q.r || q.y < -q.r || q.y > 1 + q.r) { q.r = 0; continue; }
      if (s.airDir && (q.x > 0.5 * W) !== (q.x - q.dx * step > 0.5 * W)) { q.r = 0; continue; }   // off the back of one window, not on to the other

      if (q.r >= clearR) {
        q.travelled += step;
        if (q.travelled > (s.noTrails ? 14 + 30 * ((q.seed * 7.3 + q.phase) % 1) : 2) * q.r * (1 + 1.5 * radial) && this.count < MAX_PARTICLES - 8) {
          q.travelled = 0;
          const rb = q.r * lerp(0.22, 0.38, this.rand());
          q.r = LWM.shedRadius(q.r, rb);
          const bi = this.add(q.x - q.dx * (q.r * 1.1 + rb), q.y - q.dy * (q.r * 1.1 + rb), rb, KIND_BEAD);
          if (bi >= 0) this.p[bi].moved = false;
        }
      }
    }

    this.merge();
    this.compact();
    if (s.filmRain > 0 || s.filmTrail > 0 || this.film.total > 0)
      this.film.step(this.flowFn, s.filmSpeed, rain * s.filmRain * (s.airIsGlass ? Math.min(1.7, 0.9 + inp.speedKmh / 110) : 1), Math.max(air, radial), dt);
    this.stepTrails(rain, Math.max(air, radial), dt);
  }

  private cellOf(x: number, y: number) {
    const cx = Math.min(GW - 1, Math.max(0, Math.floor(x / CELL))), cy = Math.min(GH - 1, Math.max(0, Math.floor(y / CELL)));
    return cy * GW + cx;
  }

  private merge() {
    const p = this.p, head = this.head, next = this.next;
    head.fill(-1);
    for (let i = 0; i < this.count; i++) {
      if (p[i].r <= 0) { next[i] = -1; continue; }
      const c = this.cellOf(p[i].x, p[i].y);
      next[i] = head[c]; head[c] = i;
    }
    for (let i = 0; i < this.count; i++) {
      const a = p[i];
      if (!a.moved || a.r <= 0 || a.kind !== KIND_DROP) { a.moved = false; continue; }
      a.moved = false;
      const cx = Math.min(GW - 1, Math.max(0, Math.floor(a.x / CELL))), cy = Math.min(GH - 1, Math.max(0, Math.floor(a.y / CELL)));
      for (let gy = cy - 1; gy <= cy + 1; gy++) {
        if (gy < 0 || gy >= GH) continue;
        for (let gx = cx - 1; gx <= cx + 1; gx++) {
          if (gx < 0 || gx >= GW) continue;
          for (let j = head[gy * GW + gx]; j >= 0; j = next[j]) {
            if (j === i) continue;
            const b = p[j];
            if (b.r <= 0 || a.r <= 0) continue;
            const reach = b.kind === KIND_BEAD ? a.r + b.r : 0.85 * (a.r + b.r);
            if ((b.x - a.x) ** 2 + (b.y - a.y) ** 2 >= reach * reach) continue;
            const va = a.r ** 3, vb = b.r ** 3;
            if (b.kind === KIND_DROP) { a.x = (a.x * va + b.x * vb) / (va + vb); a.y = (a.y * va + b.y * vb) / (va + vb); }
            a.r = LWM.mergeRadius(a.r, b.r); { const m = this.settings.largest; if (m) a.r = Math.min(a.r, m[0] + (m[1] - m[0]) * a.seed ** 2.5); }
            a.running = a.running || (b.running && b.kind === KIND_DROP);
            if (b.kind === KIND_DROP && b.speed > a.speed) { a.speed = b.speed; a.dx = b.dx; a.dy = b.dy; }
            b.r = 0;
          }
        }
      }
    }
  }

  private compact() {
    let w = 0;
    for (let i = 0; i < this.count; i++) {
      if (this.p[i].r <= 0) continue;
      if (w !== i) { const o = this.p[w]; this.p[w] = this.p[i]; this.p[i] = o; }
      w++;
    }
    this.count = w;
  }

  /**
   * Writes the primitives from `start` on into a (x, y, radius, kind + kindOffset) and b (dir / stretch or bead disc /
   * seed; trails: dir, half length over half width, wet + 2 floor(seed 64)); returns the number written.
   */
  fill(a: Float32Array, b: Float32Array, start: number, kindOffset: number): number {
    const cap = a.length / 4 - start;
    const pc = Math.min(this.count, cap);
    for (let k = 0; k < pc; k++) {
      const q = this.p[k];
      const o = 4 * (start + k);
      // on its way the water swells and thins
      const swell = this.settings.noTrails && q.running ? 0.82 + 0.3 * Math.sin(q.phase * 2.3 + q.seed * 50) * Math.sin(q.phase * 0.9 + q.seed * 17) : 1;
      a[o] = q.x; a[o + 1] = q.y; a[o + 2] = q.r * swell; a[o + 3] = q.kind + kindOffset;
      const stretch = !q.running ? 0 : this.sweep ? Math.min(14, (q.speed * this.lastDt) / q.r)   // the way gone in this step, in radii
        : Math.min(Math.max(q.speed * 1.6 * this.speedStretchScale, 0), (1.4 + 2.2 * this.radialAmount) * Math.max(this.speedStretchScale, 1)) * this.stretchScale;
      b[o] = q.running ? q.dx : 0; b[o + 1] = q.running ? q.dy : -1;
      b[o + 2] = q.kind === KIND_BEAD ? this.beadDisc : stretch; b[o + 3] = q.seed;
    }
    let n = pc;
    for (let i = 0; i < this.trailCount && n < cap; i++) {
      const t = this.trails[i];
      if (t.wet <= 0) continue;
      const dx = t.bx - t.ax, dy = t.by - t.ay;
      const len = Math.hypot(dx, dy);
      if (len < 1e-5) continue;
      const hw = 0.5 * t.w * (0.15 + 0.85 * Math.exp(-t.age / 1.4));
      const o = 4 * (start + n);
      a[o] = 0.5 * (t.ax + t.bx); a[o + 1] = 0.5 * (t.ay + t.by); a[o + 2] = hw; a[o + 3] = KIND_TRAIL + kindOffset;
      b[o] = dx / len; b[o + 1] = dy / len; b[o + 2] = (0.5 * len + hw) / hw; b[o + 3] = t.wet + Math.floor(t.seed * 64) * 2;
      n++;
    }
    return n;
  }
}
