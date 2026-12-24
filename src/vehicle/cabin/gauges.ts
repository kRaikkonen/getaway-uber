// Instruments that move, seen only by the driver.
//   S4: the model's own needles, taken out of the body and turned about their dials.
//   BMW, Mazda 3, WRX: the models have an empty binnacle; Altima: needles printed into its atlas. They get dials of our own,
//   built as the real ones are: a face set back in a metal ring, lit by the cabin's light like the rest of the dash, its
//   figures lit from behind, a needle with a ridge that throws a shadow on the face, a cap over its spindle. Layouts and
//   colours after photographs (Wikimedia Commons: BMW E90 Interior; WRX S4 VBH, Mazda3 BP and 2007 Altima interiors).
//   A3 rally car: a motorsport display (the rev bar along its top and the speed, gear and engine speed along its foot: the wheel's rim hides the middle) and the ten shift lamps
//   above it, which come on in pairs from the outside in and flash at the limiter.
// The faces are drawn once into one texture; a frame only turns the needles (and redraws the small display when it changes).
import * as THREE from 'three/webgpu';
import { float, floor, length, max, select, smoothstep, step, texture, uniform, uv, vec2, vec3, vec4 } from 'three/tsl';
import type { LoadedCar } from './carModel';
import type { CarVisual } from './carVisual';
import { MORE } from '../more';
import { LITE } from '../../core/quality';

type Kind = 'speed' | 'rpm' | 'fuel' | 'temp';
interface Dial { k: Kind; x: number; y: number; r: number; a0?: number; a1?: number; sub?: 'fuel' | 'temp' }
interface Style { rim: string; face: string; ink: string; needle: string; red: string; ring: number; ringRough: number; hub: number; tick: number; glow: number }
/** at: the middle in the Unity car frame; slope: how far it leans back per metre up; lcd: the display between the dials. */
interface Panel { at: [number, number, number]; size: [number, number]; slope: number; dials?: Dial[]; style?: Style; lcd?: { x: number; y: number; w: number; h: number; ink: string; unit: boolean } }
const PANELS: Record<string, Panel> = {
  // E90: charcoal faces, thin bright rings, white figures and needles, wide black caps; fuel and oil in the feet
  BMW325i: { at: [-0.375, 0.937, 0.5585], size: [0.256, 0.104], slope: 0.285,
    style: { rim: '#17181a', face: '#26282b', ink: '#eceae4', needle: '#f4f3ee', red: '#d8321f', ring: 0xb9bcc0, ringRough: 0.22, hub: 0.2, tick: 1, glow: 0.28 },
    dials: [{ k: 'speed', x: -0.062, y: 0, r: 0.042, sub: 'fuel' }, { k: 'rpm', x: 0.062, y: 0, r: 0.042, sub: 'temp' }],
    lcd: { x: 0, y: -0.028, w: 0.03, h: 0.013, ink: '#ff8a2a', unit: false } },
  // BP: one large dial in the middle with the speed in figures inside it, two smaller ones tucked behind
  Mazda3: { at: [-0.345, 0.999, 0.4615], size: [0.262, 0.094], slope: 0.1,
    style: { rim: '#08090a', face: '#101214', ink: '#e9edf1', needle: '#f2f5f8', red: '#d8321f', ring: 0x9aa0a8, ringRough: 0.3, hub: 0.12, tick: 0.8, glow: 0.4 },
    dials: [{ k: 'rpm', x: -0.079, y: -0.004, r: 0.034 }, { k: 'speed', x: 0, y: 0, r: 0.0435 }, { k: 'fuel', x: 0.079, y: -0.004, r: 0.034, a0: 210, a1: -30 }] },
  // VB: two deep black dials with red needles, the colour display between them
  Impreza: { at: [-0.37, 0.951, 0.645], size: [0.27, 0.108], slope: 0.27,
    style: { rim: '#0a0a0b', face: '#121314', ink: '#f0f0ee', needle: '#e3281c', red: '#e3281c', ring: 0x6d7176, ringRough: 0.35, hub: 0.17, tick: 1.1, glow: 0.4 },
    dials: [{ k: 'rpm', x: -0.073, y: 0, r: 0.0425 }, { k: 'speed', x: 0.073, y: 0, r: 0.0425 }],
    lcd: { x: 0, y: 0.006, w: 0.05, h: 0.042, ink: '#eef2f6', unit: true } },
  Altima: { at: [-0.37, 0.934, 0.62], size: [0.226, 0.074], slope: 0.3,
    style: { rim: '#101112', face: '#1a1b1c', ink: '#f1ece2', needle: '#f0562a', red: '#e23a20', ring: 0x8d9094, ringRough: 0.35, hub: 0.17, tick: 1, glow: 0.35 },
    dials: [{ k: 'rpm', x: -0.074, y: -0.002, r: 0.031 }, { k: 'speed', x: 0, y: 0, r: 0.0365 }, { k: 'fuel', x: 0.074, y: -0.002, r: 0.031, a0: 210, a1: -30 }] },
  // C8: the screen that fills the hood: two flat dials, thin rings, the display between them
  A7L: { at: [-0.37, 0.908, 0.6434], size: [0.28, 0.104], slope: 0.348,
    style: { rim: '#050506', face: '#07080a', ink: '#f2f5f8', needle: '#e5322a', red: '#e5322a', ring: 0x5c6167, ringRough: 0.3, hub: 0.14, tick: 0.8, glow: 0.62 },
    dials: [{ k: 'rpm', x: -0.079, y: 0.002, r: 0.0425, sub: 'temp' }, { k: 'speed', x: 0.079, y: 0.002, r: 0.0425, sub: 'fuel' }],
    lcd: { x: 0, y: 0.004, w: 0.056, h: 0.05, ink: '#eef4fa', unit: true } },
  A3SP3: { at: [-0.341, 0.8901, 0.5448], size: [0.15, 0.0888], slope: 0.121 },
};
/** Instruments of the imported cars, written down short: the place, how many dials and one of these looks. */
const LOOKS: Record<string, Style> = {
  classic: { rim: '#121314', face: '#17181a', ink: '#f0ede4', needle: '#f0562a', red: '#e23a20', ring: 0x777b80, ringRough: 0.35, hub: 0.17, tick: 1, glow: 0.32 },
  modern: { rim: '#0a0a0b', face: '#101214', ink: '#f0f2f4', needle: '#e8301f', red: '#e3281c', ring: 0xa4a9af, ringRough: 0.28, hub: 0.15, tick: 0.9, glow: 0.4 },
  screen: { rim: '#050506', face: '#07080a', ink: '#f2f5f8', needle: '#e5322a', red: '#e5322a', ring: 0x4c5157, ringRough: 0.3, hub: 0.12, tick: 0.8, glow: 0.62 },
};
function panelOf(j: any): Panel | undefined {
  if (!j) return undefined; const [w, h] = j.size as [number, number], r = Math.min(h * 0.47, w * (j.dials === 3 ? 0.155 : 0.21)), x = j.dials === 3 ? w * 0.33 : w * 0.28;
  const dials: Dial[] = j.dials === 3 ? [{ k: 'rpm', x: -x, y: 0, r }, { k: 'speed', x: 0, y: 0, r: r * 1.12 }, { k: 'fuel', x, y: 0, r, a0: 210, a1: -30 }] : [{ k: 'rpm', x: -x, y: 0, r, sub: 'temp' }, { k: 'speed', x, y: 0, r, sub: 'fuel' }];
  return { at: j.at, size: [w, h], slope: j.slope ?? 0.3, style: LOOKS[j.look ?? 'modern'], dials, ...(j.dials !== 3 && w * 0.5 - r * 2 > 0.02 ? { lcd: { x: 0, y: 0, w: Math.min(0.056, 2 * (x - r) - 0.006), h: r * 1.1, ink: '#eef4fa', unit: true } } : {}) };
}
/** The instruments' brightness: by day they keep up with the sun, at night the dimmer is turned down. */
export const dimmer = uniform(1);
const FONT = '"DIN Alternate", Bahnschrift, "Roboto Condensed", "Arial Narrow", "Helvetica Neue", Arial, sans-serif';
/** S4: renderer, dial middle (Unity car frame), which value; the needles rest at zero as modelled. */
const S4_NEEDLES: [string, [number, number, number], Kind][] = [['tach_min_gauge_needle', [-0.434, 0.942, 0.624], 'rpm'], ['speed_min_gauge_needle', [-0.2675, 0.9436, 0.624], 'speed'], ['fuel_min_gauge_needle', [-0.2, 0.8965, 0.601], 'fuel']];
const MPH = 1.609344;

/** Geometries with the same attributes as one. */
function join(list: THREE.BufferGeometry[]): THREE.BufferGeometry {
  const parts = list.map((g) => (g.index ? g.toNonIndexed() : g)), out = new THREE.BufferGeometry();
  for (const k of ['position', 'normal', 'uv']) {
    const a = new Float32Array(parts.reduce((n, g) => n + g.getAttribute(k).array.length, 0)); let o = 0;
    for (const g of parts) { a.set(g.getAttribute(k).array as Float32Array, o); o += g.getAttribute(k).array.length; }
    out.setAttribute(k, new THREE.BufferAttribute(a, k === 'uv' ? 2 : 3));
  }
  return out;
}

export class Gauges {
  readonly root = new THREE.Group();
  private hands: { o: THREE.Object3D; k: Kind; from: number; sweep: number }[] = [];
  private rpmMax: number; private kmhMax: number; private mph: boolean;
  private shown = { speed: 0, rpm: 0, fuel: 0, temp: 0 };

  constructor(loaded: LoadedCar, visual: CarVisual, redline: number, mph: boolean) {
    this.root.name = 'Gauges'; this.root.visible = false;
    this.mph = mph;
    this.rpmMax = Math.max(7, Math.ceil(redline / 1000) + 1) * 1000;
    this.kmhMax = loaded.name === 'Impreza' || loaded.name === 'S4' ? 280 : 260;
    if (loaded.name === 'S4') {
      const n = new THREE.Vector3(0, 0.47, 1).normalize();   // the dials' faces lean back
      for (const [name, c, k] of S4_NEEDLES) {
        const part = loaded.parts.find((p) => p.info.path.includes(name));
        if (!part) continue;
        const g = new THREE.Group(), pivot = new THREE.Vector3(c[0], c[1], -c[2]);
        g.position.copy(pivot); g.userData.axis = n;
        part.group.removeFromParent(); part.group.matrix.premultiply(new THREE.Matrix4().makeTranslation(-pivot.x, -pivot.y, -pivot.z));
        g.add(part.group);
        visual.root.add(g);   // seen from outside too: the model's own
        this.hands.push({ o: g, k, from: 0, sweep: k === 'fuel' ? 95 : 252 });
      }
      this.kmhMax = 280;
      this.buildS4Displays();
      return;
    }
    const p = PANELS[loaded.name] ?? panelOf(MORE[loaded.name]?.panel);
    if (!p) return;
    const up = new THREE.Vector3(0, 1, -p.slope).normalize(), out = new THREE.Vector3(1, 0, 0).cross(up);
    this.root.matrixAutoUpdate = false;
    this.root.matrix.makeBasis(new THREE.Vector3(1, 0, 0), up, out).setPosition(new THREE.Vector3(p.at[0], p.at[1], -p.at[2]).addScaledVector(out, 0.004));
    if (!p.dials) {
      this.redline = redline;
      this.buildRace(p.size);
      return;
    }
    const st = p.style!, n = p.dials.length, sheet = this.drawFaces(p);
    // the faces: one mesh, one texture. What is bright on them is lit from behind as well
    const face = new THREE.MeshStandardNodeMaterial({ roughness: 0.62, metalness: 0, map: sheet }); face.name = 'GaugeFace';
    const t: any = (texture as any)(sheet, uv()), lum: any = max(t.x, max(t.y, t.z));
    face.emissiveNode = t.xyz.mul(smoothstep(0.12, 0.45, lum)).mul(float(st.glow)).mul(dimmer);
    const fg = p.dials.map((d, i) => {
      const g = new THREE.CircleGeometry(d.r * 0.985, 48).translate(d.x, d.y, 0), u = g.getAttribute('uv');
      for (let k = 0; k < u.count; k++) u.setX(k, (i + 0.5 + (u.getX(k) - 0.5) * 0.985) / n);
      return g;
    });
    this.root.add(new THREE.Mesh(join(fg), face));
    // rings: a bright lip and a dark wall down to the face
    const ring = new THREE.MeshStandardNodeMaterial({ color: st.ring, metalness: 1, roughness: st.ringRough }), dark = new THREE.MeshStandardNodeMaterial({ color: 0x0b0c0d, roughness: 0.42, metalness: 0, side: THREE.DoubleSide });
    ring.name = 'GaugeRing'; dark.name = 'GaugeDark';
    const turn = (pts: [number, number][], d: Dial) => new THREE.LatheGeometry(pts.map(([x, z]) => new THREE.Vector2(x, z)), 56).rotateX(Math.PI / 2).translate(d.x, d.y, 0);
    this.root.add(new THREE.Mesh(join(p.dials.map((d) => turn([[d.r * 1.045, 0.0035], [d.r * 1.03, 0.0052], [d.r * 1.005, 0.0056], [d.r * 0.985, 0.0048]], d))), ring));
    this.root.add(new THREE.Mesh(join([
      ...p.dials.map((d) => turn([[d.r * 0.985, 0.0048], [d.r * 0.965, 0.0002]], d)), ...p.dials.map((d) => turn([[d.r * 1.045, 0.0035], [d.r * 1.09, -0.003]], d)),
      ...p.dials.map((d) => turn([[d.r * st.hub, 0.0012], [d.r * st.hub, 0.0036], [d.r * st.hub * 0.82, 0.0046], [0, 0.005]], d)),
    ]), dark));
    const needle = new THREE.MeshStandardNodeMaterial({ color: st.needle, roughness: 0.5, side: THREE.DoubleSide }); needle.name = 'GaugeNeedle';
    needle.emissiveNode = vec3(...new THREE.Color(st.needle).multiplyScalar(0.35).toArray()).mul(dimmer);
    const shade = new THREE.MeshBasicNodeMaterial({ color: 0x000000, transparent: true, opacity: 0.38, depthWrite: false }); shade.name = 'GaugeShade';
    for (const d of p.dials) {
      // from the cap to the figures, narrowing, with a ridge down its middle
      const x0 = d.r * st.hub * 0.7, x1 = d.r * 0.87, w0 = d.r * 0.034, w1 = d.r * 0.012, h = d.r * 0.02;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute([x0, -w0, 0, x0, 0, h, x0, w0, 0, x1, -w1, 0, x1, 0, h * 0.4, x1, w1, 0], 3));
      g.setIndex([0, 3, 4, 0, 4, 1, 1, 4, 5, 1, 5, 2]);
      const gn = g.toNonIndexed(); gn.computeVertexNormals();
      const a0 = d.a0 ?? 225, a1 = d.a1 ?? -45;
      for (const [m, dx, dy, z] of [[shade, 0.0011, -0.0016, 0.0005], [needle, 0, 0, 0.0026]] as [THREE.Material, number, number, number][]) {
        const o = new THREE.Group(); o.position.set(d.x + dx, d.y + dy, z);
        o.add(new THREE.Mesh(gn, m)); o.userData.axis = new THREE.Vector3(0, 0, 1);
        this.root.add(o); this.hands.push({ o, k: d.k, from: a0, sweep: a0 - a1 });
      }
    }
    if (p.lcd) {
      const c = document.createElement('canvas'), q = p.lcd; c.width = 256; c.height = Math.round((256 * q.h) / q.w);
      const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.generateMipmaps = false; tx.minFilter = THREE.LinearFilter;
      const m = new THREE.MeshBasicNodeMaterial(); m.name = 'GaugeLcd'; m.colorNode = (texture as any)(tx, uv()).xyz.mul(0.5).mul(dimmer);
      const o = new THREE.Mesh(new THREE.PlaneGeometry(q.w, q.h), m); o.position.set(q.x, q.y, 0.001); this.root.add(o);
      this.lcd = { c, t: tx, ink: q.ink, unit: q.unit, last: '', wait: 0 };
    }
  }
  /** The S4's displays, dark panes in the model: red dot-matrix, as the B6's driver information system. x0, x1, y0, y1, and
   *  the depth at the lower and upper edge (Unity car frame); then the place in the texture (512 x 320). */
  private static S4: [number, number, number, number, number, number, number, number, number, number][] = [
    [-0.3721, -0.3272, 0.9154, 0.9776, 0.6143, 0.637, 0, 0, 220, 304], [-0.4497, -0.4142, 0.9037, 0.9177, 0.6129, 0.6182, 224, 0, 288, 113],
    [-0.2862, -0.2507, 0.9054, 0.9194, 0.6136, 0.6188, 224, 116, 288, 113], [-0.0596, 0.06, 0.7778, 0.7978, 0.5077, 0.5149, 224, 232, 288, 48]];
  private s4: { c: HTMLCanvasElement; t: THREE.CanvasTexture; last: string; wait: number; km: number } | null = null;
  private buildS4Displays() {
    const c = document.createElement('canvas'); c.width = 512; c.height = 320;
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    const P: number[] = [], U: number[] = [], e = 0.0012;
    for (const [x0, x1, y0, y1, z0, z1, u, v, w, h] of Gauges.S4) {
      const q = [[x0, y0, z0, u, v + h], [x1, y0, z0, u + w, v + h], [x1, y1, z1, u + w, v], [x0, y1, z1, u, v]];
      for (const k of [0, 1, 2, 0, 2, 3]) { P.push(q[k][0], q[k][1] + e * 0.4, -q[k][2] + e); U.push(q[k][3] / 512, 1 - q[k][4] / 320); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
    const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }); m.name = 'GaugeLcd'; m.colorNode = (texture as any)(t, uv()).xyz.mul(0.7).mul(dimmer);
    this.root.add(new THREE.Mesh(g, m));
    this.s4 = { c, t, last: '', wait: 0, km: 84213 };
  }
  private drawS4(dt: number, kmh: number, gear: string) {
    const s = this.s4!;
    s.km += (Math.abs(kmh) * dt) / 3600;
    if ((s.wait -= dt) > 0) return;
    s.wait = 0.2;
    const d = new Date(), clock = `${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`, sp = Math.round(Math.abs(kmh) / (this.mph ? MPH : 1)), key = `${sp}|${gear}|${clock}|${Math.floor(s.km * 10)}`;
    if (key === s.last) return;
    s.last = key;
    const g = s.c.getContext('2d')!, on = '#ff3a22', dim = '#b3240f';
    g.fillStyle = '#0a0302'; g.fillRect(0, 0, 512, 320); g.textBaseline = 'middle'; g.textAlign = 'center';
    const put = (x: number, y: number, px: number, text: string, col = on, w = 600) => { g.fillStyle = col; g.font = `${w} ${px}px ${FONT}`; g.fillText(text, x, y); };
    put(110, 30, 30, 'FM1  97.1', dim); g.fillStyle = dim; g.fillRect(14, 54, 192, 2);
    put(110, 124, 104, String(sp)); put(110, 190, 24, this.mph ? 'mph' : 'km/h', dim); g.fillRect(14, 216, 192, 2);
    put(62, 262, 58, gear); put(154, 262, 34, '9.5 °C');
    put(368, 56, 74, clock);
    put(368, 148, 40, String(Math.floor(s.km))); put(368, 196, 40, (s.km % 1000).toFixed(1));
    put(290, 256, 32, '21.0'); put(368, 256, 26, 'AUTO', dim); put(446, 256, 32, '21.0');
    s.t.needsUpdate = true;
  }
  private redline = 8000;
  private race: { c: HTMLCanvasElement; t: THREE.CanvasTexture; last: string; wait: number; rpm: number; peak: number } | null = null;
  private lamps = uniform(0); private flash = uniform(0); private clock = 0;
  /** The A3's display and its shift lamps (their places from the model's own ten discs). */
  private buildRace(size: [number, number]) {
    const c = document.createElement('canvas'); c.width = LITE ? 640 : 1024; c.height = Math.round((c.width * size[1]) / size[0]);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
    const m = new THREE.MeshBasicNodeMaterial(); m.name = 'GaugeScreen'; m.colorNode = (texture as any)(t, uv()).xyz.mul(0.62).mul(dimmer);
    this.root.add(new THREE.Mesh(new THREE.PlaneGeometry(size[0], size[1]), m));
    this.race = { c, t, last: '', wait: 0, rpm: 0, peak: 0 };
    // the lamps: a square each, uv.x = 4 x pair + across, so one mesh and one uniform do for all ten
    const P: number[] = [], U: number[] = [], h = 0.0062, inv = this.root.matrix.clone().invert(), v = new THREE.Vector3();
    [[-0.3789, 0.9464], [-0.3705, 0.9471], [-0.3621, 0.9477], [-0.3537, 0.948], [-0.3452, 0.9482], [-0.3368, 0.9482], [-0.3284, 0.948], [-0.3199, 0.9477], [-0.3115, 0.9471], [-0.303, 0.9464]].forEach(([x, y], i) => {
      const pair = i < 5 ? i : 9 - i, z = 0.5472, q = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
      for (const k of [0, 1, 2, 0, 2, 3]) {
        v.set(x + q[k][0] * h, y + q[k][1] * h, -(z + q[k][1] * h * 0.24)).applyMatrix4(inv);
        P.push(v.x, v.y, v.z); U.push(pair * 4 + 0.5 + q[k][0] * 0.5, 0.5 + q[k][1] * 0.5);
      }
    });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
    const lm = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide }); lm.name = 'ShiftLamps';
    const u: any = uv(), pair: any = floor(u.x.div(4).add(0.001)), r: any = length((vec2 as any)(u.x.sub(pair.mul(4)), u.y).sub(0.5)).mul(2);
    const col: any = select(pair.lessThan(1.5), vec3(0.05, 1, 0.12), select(pair.lessThan(2.5), vec3(1, 0.62, 0.03), select(pair.lessThan(3.5), vec3(1, 0.05, 0.03), vec3(0.1, 0.3, 1)))) as any;
    const on: any = max(step(pair.add(0.5), this.lamps), 0).mul(this.flash.oneMinus()).toVar();
    const lens: any = smoothstep(0.52, 0.44, r), core: any = smoothstep(0.4, 0.05, r), halo: any = smoothstep(1, 0.4, r).pow(2).mul(0.55).mul(on);
    lm.colorNode = (vec4 as any)(col.mul(on.mul(core.mul(0.9).add(1.1)).add(0.035)).add(vec3(1, 1, 1).mul(core.mul(on).mul(0.55))), max(lens, halo));
    const o = new THREE.Mesh(g, lm); o.renderOrder = 3;
    this.root.add(o);
  }
  private drawRace(dt: number, kmh: number, rpm: number, gear: string) {
    const s = this.race!, red = this.redline;
    s.rpm += (rpm - s.rpm) * (1 - Math.exp(-dt / 0.04));
    s.peak = Math.max(s.rpm, s.peak - dt * red * 0.25);
    this.clock += dt;
    const f = s.rpm / red;
    this.lamps.value = [0.72, 0.79, 0.86, 0.91, 0.95].filter((x) => f >= x).length;
    this.flash.value = f >= 0.955 && (this.clock * 9) % 1 < 0.45 ? 1 : 0;
    if ((s.wait -= dt) > 0) return;
    s.wait = 1 / 20;
    const sp = Math.round(Math.abs(kmh) / (this.mph ? MPH : 1)), top = red * 1.06, N = 44, lit = Math.round((s.rpm / top) * N), pk = Math.round((s.peak / top) * N), num = Math.round(s.rpm / 50) * 50, sec = Math.floor(this.clock);
    const key = `${sp}|${lit}|${pk}|${num}|${gear}|${sec}|${this.flash.value}`;
    if (key === s.last) return;
    s.last = key;
    const g = s.c.getContext('2d')!, W = s.c.width, H = s.c.height, hot = f >= 0.95;
    g.fillStyle = '#05070a'; g.fillRect(0, 0, W, H);
    // the rev bar along the top edge
    for (let i = 0; i < N; i++) {
      const x = W * (0.02 + (0.96 * i) / N), q = ((i + 0.5) / N) * 1.06, c = q > 0.95 ? '#ff2d22' : q > 0.84 ? '#ffb515' : '#25e05a';
      g.globalAlpha = i < lit || i === pk ? 1 : 0.13; g.fillStyle = c; g.fillRect(x, H * 0.02, ((W * 0.96) / N) * 0.74, H * 0.1);
    }
    g.globalAlpha = 1; g.textBaseline = 'middle';
    const put = (x: number, y: number, px: number, text: string, col: string, al: CanvasTextAlign = 'center', w = 700) => { g.textAlign = al; g.fillStyle = col; g.font = `${w} ${Math.round(H * px)}px ${FONT}`; g.fillText(text, W * x, H * y); };
    for (let k = 1; k <= 8; k++) put(0.02 + (0.96 * (k * 1000)) / top, 0.165, 0.055, String(k), '#8d99a6', 'center', 600);
    // the middle, behind the rim: what the crew reads
    [['OIL', `${96 + ((sec >> 4) % 3)} °C`], ['WATER', `${88 + ((sec >> 5) % 2)} °C`], ['BATT', `${(13.9 + ((sec >> 2) % 3) * 0.1).toFixed(1)} V`], ['FUEL', '62 %']].forEach(([a, b], i) => {
      const x = 0.14 + i * 0.24; put(x, 0.32, 0.065, a, '#8d99a6', 'center', 600); put(x, 0.44, 0.12, b, '#25e05a');
    });
    // the foot, seen through the wheel: speed, gear, engine speed
    put(0.3, 0.885, 0.215, String(sp), '#ffffff', 'right'); put(0.312, 0.92, 0.09, this.mph ? 'mph' : 'km/h', '#a9b4c0', 'left', 600);
    g.fillStyle = hot ? '#ff2d22' : '#ffd21f'; g.fillRect(W * 0.45, H * 0.785, W * 0.11, H * 0.2); put(0.505, 0.89, 0.2, gear.replace(/^[DM]/, ''), '#05070a');
    put(0.86, 0.885, 0.19, String(num), hot ? '#ff5a4d' : '#e8edf2', 'right'); put(0.872, 0.915, 0.085, 'rpm', '#a9b4c0', 'left', 600);
    s.t.needsUpdate = true;
  }
  private lcd: { c: HTMLCanvasElement; t: THREE.CanvasTexture; ink: string; unit: boolean; last: string; wait: number } | null = null;

  private drawFaces(p: Panel): THREE.CanvasTexture {
    const N = LITE ? 384 : 640, n = p.dials!.length, c = document.createElement('canvas'), st = p.style!;
    c.width = N * n; c.height = N;
    const g = c.getContext('2d')!;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    p.dials!.forEach((d, i) => {
      const x = (i + 0.5) * N, y = N / 2, R = N / 2, a0 = d.a0 ?? 225, a1 = d.a1 ?? -45;
      g.save(); g.beginPath(); g.rect(i * N, 0, N, N); g.clip();
      const v = g.createRadialGradient(x, y - R * 0.25, R * 0.1, x, y, R); v.addColorStop(0, st.face); v.addColorStop(0.7, st.face); v.addColorStop(1, st.rim);
      g.fillStyle = v; g.fillRect(i * N, 0, N, N);
      // the middle is turned a little deeper, with the fine circles a lathe leaves
      g.globalAlpha = 0.5; g.fillStyle = st.rim; g.beginPath(); g.arc(x, y, R * 0.5, 0, 7); g.fill(); g.globalAlpha = 0.05; g.strokeStyle = '#ffffff'; g.lineWidth = 1;
      for (let q = 0.06; q < 0.5; q += 0.012) { g.beginPath(); g.arc(x, y, R * q, 0, 7); g.stroke(); }
      g.globalAlpha = 0.16; g.lineWidth = R * 0.006; g.beginPath(); g.arc(x, y, R * 0.5, 0, 7); g.stroke(); g.globalAlpha = 1;
      const at = (f: number, r: number): [number, number] => { const a = ((a0 + (a1 - a0) * f) * Math.PI) / 180; return [x + Math.cos(a) * r, y - Math.sin(a) * r]; };
      const max = d.k === 'rpm' ? this.rpmMax / 1000 : d.k === 'speed' ? (this.mph ? 160 : this.kmhMax) : 1;
      const step = d.k === 'rpm' ? 1 : d.k === 'speed' ? 20 : 0.5, minor = d.k === 'rpm' ? 10 : d.k === 'speed' ? 4 : 4, m = Math.round(max / step) * minor;
      const red = d.k === 'rpm' ? (this.rpmMax - 1000) / this.rpmMax : d.k === 'fuel' ? -1 : 2;
      for (let k = 0; k <= m; k++) {
        const f = k / m, big = k % minor === 0, half = k % (minor / 2) === 0, hot = f >= red && red > 0 || (red < 0 && f <= 0.125);
        g.strokeStyle = hot ? st.red : st.ink; g.globalAlpha = big ? 1 : half ? 0.9 : 0.6; g.lineWidth = R * (big ? 0.021 : half ? 0.012 : 0.007) * st.tick; g.lineCap = 'butt';
        g.beginPath(); g.moveTo(...at(f, R * 0.935)); g.lineTo(...at(f, R * (big ? 0.835 : half ? 0.87 : 0.895))); g.stroke(); g.globalAlpha = 1;
        if (!big) continue;
        const val = (k / minor) * step, three = d.k === 'speed' && val >= 100;
        if (d.k === 'speed' && R < 1e9 && this.dense(d, max) && (k / minor) % 2) continue;
        const label = d.k === 'fuel' ? ['E', '1/2', 'F'][k / minor] : String(Math.round(val));
        g.fillStyle = hot ? st.red : st.ink; g.font = `600 ${Math.round(R * (d.k === 'rpm' ? 0.2 : three ? 0.135 : 0.15))}px ${FONT}`; g.fillText(label, ...at(f, R * (d.k === 'rpm' ? 0.69 : 0.7)));
      }
      g.fillStyle = st.ink; g.globalAlpha = 0.75; g.font = `500 ${Math.round(R * 0.095)}px ${FONT}`;
      g.fillText(d.k === 'rpm' ? '1/min x1000' : d.k === 'speed' ? (this.mph ? 'mph' : 'km/h') : 'FUEL', x, y - R * 0.34);
      // the little gauge in a dial's foot
      if (d.sub) {
        const cx = x, cy = y + R * 0.36, q = R * 0.27; g.strokeStyle = st.ink; g.lineWidth = R * 0.01; g.globalAlpha = 0.85;
        for (let k = 0; k <= 8; k++) { const a = Math.PI * (1.16 - (1.32 * k) / 8), l = k % 4 ? 0.9 : 0.8; g.strokeStyle = (d.sub === 'fuel' ? k < 1 : k > 7) ? st.red : st.ink; g.beginPath(); g.moveTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q); g.lineTo(cx + Math.cos(a) * q * l, cy + Math.sin(a) * q * l); g.stroke(); }
        g.globalAlpha = 0.8; g.fillStyle = st.ink; g.font = `500 ${Math.round(R * 0.08)}px ${FONT}`;
        g.fillText(d.sub === 'fuel' ? 'F' : 'C', cx - q * 1.2, cy + q * 0.1); g.fillText(d.sub === 'fuel' ? 'E' : 'H', cx + q * 1.2, cy + q * 0.1);
      }
      g.globalAlpha = 1; g.restore();
    });
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
    return t;
  }
  /** Every other figure only, where they would crowd. */
  private dense(d: Dial, max: number) { return max / 20 > 11 || d.r < 0.036; }

  update(dt: number, inCar: boolean, kmh: number, rpm: number, gear = '', fuel = 0.62) {
    this.root.visible = inCar;
    if (!inCar) return;
    if (this.s4) this.drawS4(dt, kmh, gear);
    if (this.race) this.drawRace(dt, kmh, rpm, gear);
    const L = this.lcd;
    if (L && (L.wait -= dt) <= 0) {
      L.wait = 0.15;
      const v = String(Math.round(Math.abs(kmh) / (this.mph ? MPH : 1))), key = `${gear}|${L.unit ? v : ''}`;
      if (key !== L.last) {
        L.last = key;
        const g = L.c.getContext('2d')!, W = L.c.width, H = L.c.height;
        g.fillStyle = '#050607'; g.fillRect(0, 0, W, H); g.fillStyle = L.ink; g.textAlign = 'center'; g.textBaseline = 'middle';
        if (L.unit) { g.font = `600 ${Math.round(H * 0.46)}px ${FONT}`; g.fillText(v, W / 2, H * 0.36); g.globalAlpha = 0.6; g.font = `500 ${Math.round(H * 0.12)}px ${FONT}`; g.fillText(this.mph ? 'mph' : 'km/h', W / 2, H * 0.63); g.globalAlpha = 1; g.font = `600 ${Math.round(H * 0.2)}px ${FONT}`; g.fillText(gear, W / 2, H * 0.84); }
        else { g.font = `600 ${Math.round(H * 0.72)}px ${FONT}`; g.fillText(gear, W / 2, H * 0.54); }
        L.t.needsUpdate = true;
      }
    }
    const s = this.shown, k = 1 - Math.exp(-dt / 0.07);   // a needle's own inertia
    s.speed += (Math.abs(kmh) / (this.mph && this.hands[0]?.from ? 160 * MPH : this.kmhMax) - s.speed) * k; s.rpm += (rpm / this.rpmMax - s.rpm) * k; s.fuel += (fuel - s.fuel) * k; s.temp += (0.5 - s.temp) * k;
    for (const h of this.hands) {
      const a = h.from - h.sweep * Math.min(1.02, Math.max(0, s[h.k]));
      h.o.quaternion.setFromAxisAngle(h.o.userData.axis as THREE.Vector3, (a * Math.PI) / 180);
    }
  }
}
