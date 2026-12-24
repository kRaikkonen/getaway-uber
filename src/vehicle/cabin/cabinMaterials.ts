// Cabin materials for cars whose interior came without textures (the S3: some forty parts in flat greys) or with coarse
// ones (the Altima: grain over its atlas). The details are tiling layers of real size (tools/build_cabin.py), laid on by
// position in the car (three projections), not by the models' UVs, whose scales run from 4 mm to 50 m per repeat.
// Look of the S3: Audi's description of the 8Y S3 / RS 3 cabin - anthracite soft-touch, carbon and brushed aluminium
// inlays, nappa with honeycomb quilting, contrast stitching - and a live instrument screen of our own design.

import * as THREE from 'three/webgpu';
import { abs, attribute, cameraViewMatrix, clamp, cross, dFdx, dFdy, float, max, mix, normalView, normalize, smoothstep, texture, uniform, vec2, vec3, vec4 } from 'three/tsl';
import type { MatInfo } from './carModel';
import { dimmer } from './gauges';

// layers of public/cabin/detail.png and the size (m) of a tile
const SOFT = 0, NAPPA = 1, SUEDE = 2, CARPET = 3, CARBON = 4, BRUSHED = 5, QUILT = 6, KNIT = 7;
const SIZE = [0.045, 0.05, 0.035, 0.05, 0.026, 0.09, 0.16, 0.03];

interface Look { c: [number, number, number] | null; r: number; m?: number; d?: number; bump?: number; ao?: number; screen?: 'dash' | 'nav'; glow?: number;
  /** multiplies the model's own texture */
  tint?: [number, number, number];
  /** parts of the material by place (Unity car frame: x0, x1, y0, y1, z0, z1): detail layer, grey, roughness */
  zones?: number[][];
  /** where the model's own texture is plain black, these colours in these places (x0, x1, y0, y1, z0, z1, colour), the later
   *  over the earlier; what is printed on it (symbols, switches) and all other places stay as they are */
  bare?: number;
  paint?: [number, number, number, number, number, number, [number, number, number] | null][] }
const grey = (v: number): [number, number, number] => [v, v * 1.01, v * 1.04];

/** Linear albedo, roughness, metalness, detail layer, bump, ambient share. Keys: the material's name after M_<car>_. */
// The B6's light cabin (after a photograph of one, Wikimedia Commons): the dash black above its trim strip, beige below;
// beige seats, doors under their black top edge, tunnel sides, pillars and roof; the wheel, column and centre stack black
const ECRU: [number, number, number] = [0.5, 0.39, 0.255], BEIGE: [number, number, number] = [0.44, 0.35, 0.235], SKY: [number, number, number] = [0.56, 0.485, 0.375], PILE: [number, number, number] = [0.33, 0.255, 0.165];
const B6: Look['paint'] = [
  [-9, 9, 0.98, 9, -9, 0.6, SKY],                                     // pillars, roof edges, belt guides
  [-9, 9, -9, 0.855, -9, 0.75, BEIGE],                                // doors, lower dash, glove box, sills
  [-9, 9, -9, 1.0, -9, -0.55, BEIGE],                                 // behind the front seats, up to the shelf
  [-0.56, -0.14, 0.66, 9, 0.33, 0.72, null],                          // the column and its shroud
  [-0.165, 0.165, 0.42, 9, 0.1, 0.8, null], [-0.1, 0.1, 0.5, 9, -0.35, 0.8, null],   // the centre stack, the top of the tunnel
  [-9, 9, -9, 0.335, -9, 9, PILE],
];
const LOOKS: Record<string, Record<string, Look>> = {
  S4: {
    plastic: { c: null, r: 0.62, d: SOFT, bump: 0.7, ao: 0.5, paint: B6 }, bump_plastic: { c: null, r: 0.62, d: SOFT, bump: 0.7, ao: 0.5, paint: B6 },
    leather: { c: ECRU, r: 0.52, d: NAPPA, bump: 0.9, ao: 0.5 }, cloth: { c: SKY, r: 0.95, d: KNIT, bump: 0.6, ao: 0.5 },
    headliner: { c: SKY, r: 0.97, d: KNIT, bump: 0.5, ao: 0.5 }, mottled: { c: null, bare: 0.2, r: 0.93, d: SUEDE, bump: 0.8, ao: 0.5, paint: [[-9, 9, -9, 9, -9, 9, PILE], [-0.62, 0.62, 0.36, 9, -0.5, 0.4, ECRU]] },
    bump_leather: { c: grey(0.022), r: 0.5, d: NAPPA, bump: 0.8 },
  },
  S3: {
    interieur: { c: grey(0.035), r: 0.95, d: KNIT, bump: 0.5 },
    'material__44': { c: grey(0.04), r: 0.95, d: KNIT, bump: 0.5 },
    rs322_black12_002: { c: grey(0.022), r: 0.72, d: SOFT, bump: 0.8 },
    rs322_black12_001: { c: grey(0.026), r: 0.7, d: SOFT, bump: 0.8 },
    rs322_interior: { c: grey(0.03), r: 0.62, d: NAPPA, bump: 0.7 },
    rs322_leather: { c: grey(0.032), r: 0.52, d: NAPPA, bump: 0.9 },
    interior_seat: { c: grey(0.03), r: 0.55, d: QUILT, bump: 1 },
    rs322_black8_001: { c: grey(0.03), r: 0.22, d: CARBON, bump: 0.35 },
    rs322_black8_006: { c: grey(0.018), r: 0.42, d: SOFT, bump: 0.25 },
    rs322_black8_003: { c: grey(0.03), r: 0.7, d: SOFT, bump: 0.6 },
    rs322_black8_005: { c: grey(0.45), r: 0.38, m: 1, d: BRUSHED, bump: 0.6 },
    rs322_mesh_shader_001: { c: grey(0.5), r: 0.34, m: 1, d: BRUSHED, bump: 0.7 },
    vehicle_generic_smallspecmap__interior_trim_: { c: [0.16, 0.158, 0.155], r: 0.45 },
    rs322_carpet_002: { c: grey(0.02), r: 1 }, rs322_carpet_001: { c: grey(0.024), r: 1, d: CARPET, bump: 1 }, rs322_carpet_004: { c: grey(0.024), r: 1, d: CARPET, bump: 1 },
    rs322_seatbelt: { c: grey(0.03), r: 0.85, d: KNIT, bump: 0.8 },
    intalcantaraao: { c: grey(0.028), r: 0.95, d: SUEDE, bump: 0.8 },
    intleather1: { c: grey(0.026), r: 0.55, d: NAPPA, bump: 0.8 },
    intplasticao: { c: grey(0.014), r: 0.3 },
    intalutrim: { c: grey(0.5), r: 0.3, m: 1 },
    logo_voant: { c: grey(0.55), r: 0.25, m: 1 }, logo_white: { c: grey(0.4), r: 0.4 },
    ledsymbol: { c: grey(0.13), r: 0.5 }, light2: { c: grey(0.03), r: 0.25 },
    rs2: { c: grey(0.01), r: 0.25 }, grille: { c: grey(0.03), r: 0.6 },
    navglass: { c: grey(0.004), r: 0.12, screen: 'dash' }, huds2: { c: grey(0.004), r: 0.12, screen: 'nav' },
  },
  // E90: black soft-touch dash, beige Dakota leather, burr walnut under lacquer
  BMW325i: {
    leather: { c: grey(0.024), r: 0.72, d: SOFT, bump: 0.9 },
    _color_c11_: { c: [0.36, 0.27, 0.185], r: 0.55, d: NAPPA, bump: 0.9, zones: [[-9, 9, -9, 0.3, -9, 9, CARPET, 0.018, 1]] },
    _0136_charcoal_: { c: grey(0.02), r: 0.56, d: NAPPA, bump: 0.8 },
    _0131_silver_: { c: grey(0.4), r: 0.36, m: 1, d: BRUSHED, bump: 0.5 },
    _7: { c: null, r: 0.16, tint: [0.066, 0.108, 0.15] },
    _0137_black_3: { c: grey(0.012), r: 0.4 }, _color_008_: { c: grey(0.03), r: 0.5 }, _black_: { c: grey(0.006), r: 0.4 },
  },
  // VB WRX: black soft-touch, carbon-look inlay, red stitching and pedals, suede seats
  Impreza: {
    plastic_int: { c: grey(0.024), r: 0.74, d: SOFT, bump: 0.9 }, interiora: { c: grey(0.024), r: 0.74, d: SOFT, bump: 0.9 },
    leathera: { c: grey(0.026), r: 0.55, d: NAPPA, bump: 0.9 }, steer_leather: { c: grey(0.022), r: 0.5, d: NAPPA, bump: 0.8 },
    alcantara: { c: grey(0.05), r: 0.95, d: SUEDE, bump: 0.9 }, alcantaradark: { c: grey(0.024), r: 0.95, d: SUEDE, bump: 0.9 },
    chrome_int: { c: grey(0.5), r: 0.28, m: 1 }, silver: { c: grey(0.36), r: 0.4, m: 1, d: BRUSHED, bump: 0.5 },
    red: { c: [0.32, 0.012, 0.012], r: 0.6, d: NAPPA, bump: 0.6 }, int_glossy: { c: grey(0.028), r: 0.2, d: CARBON, bump: 0.35 }, int1: { c: grey(0.03), r: 0.6, d: SOFT, bump: 0.7 },
    seatbelt: { c: grey(0.03), r: 0.85, d: KNIT, bump: 0.8 }, plastic_white: { c: grey(0.35), r: 0.5 }, default_material: { c: grey(0.03), r: 0.7, d: SOFT, bump: 0.6 },
    logo: { c: grey(0.5), r: 0.3, m: 1 }, grey: { c: grey(0.08), r: 0.6 },
  },
  // BP: one material for the whole cabin, so what is what goes by its place: carpet below, quilted seats, dash on top
  Mazda3: {
    interior: { c: grey(0.024), r: 0.7, d: SOFT, bump: 0.9, zones: [
      [-9, 9, -9, 0.4, -9, 9, CARPET, 0.018, 1], [-0.72, -0.08, 0.4, 1.3, -1.4, 0.16, QUILT, 0.03, 0.55], [0.08, 0.72, 0.4, 1.3, -1.4, 0.16, QUILT, 0.03, 0.55],
      [-0.75, 0.75, 0.80, 0.90, 0.4, 0.9, NAPPA, 0.034, 0.52]] },
  },
  Altima: { material_035_trim: { c: grey(0.028), r: 0.7, d: SOFT, bump: 0.8, zones: [
    [-9, 9, -9, 0.36, -9, 9, CARPET, 0.02, 1], [-0.655, -0.075, 0.36, 1.2, -1.4, 0.27, KNIT, 0.034, 0.92], [0.075, 0.655, 0.36, 1.2, -1.4, 0.27, KNIT, 0.034, 0.92], [-9, 9, 1.1, 9, -9, 9, KNIT, 0.06, 0.95]] } },
};
/** The screens' faces in the car frame (Unity x, y): left, bottom, width, height. */
const SCREENS = { dash: [-0.542, 0.852, 0.372, 0.136], nav: [-0.086, 0.812, 0.236, 0.1] } as const;

const lookOf = (car: string, mi: MatInfo): Look | null => LOOKS[car]?.[mi.name.replace(`M_${car}_`, '').replace(/^Interior_/, '').toLowerCase()] ?? null;
export const isCabin = (car: string, mi: MatInfo) => !!lookOf(car, mi);

let detail: THREE.DataArrayTexture | null = null;
/** The detail layers, loaded once (before the first car with such materials is built). */
export async function loadCabinDetail(car: string) {
  if (!LOOKS[car] || detail) return;
  const bmp = await createImageBitmap(await (await fetch('/cabin/detail.png')).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  const n = bmp.width, layers = bmp.height / n, c = new OffscreenCanvas(n, bmp.height), g = c.getContext('2d', { willReadFrequently: true })!;
  g.drawImage(bmp, 0, 0);
  const t = new THREE.DataArrayTexture(new Uint8Array(g.getImageData(0, 0, n, bmp.height).data.buffer), n, n, layers);
  t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  t.anisotropy = 4; t.generateMipmaps = true; t.needsUpdate = true;
  detail = t;
}

/** The car's rotation in the world (setCabinRotation, per frame): the details' slopes are in the car's frame. */
const carRot = uniform(new THREE.Matrix4());
export function setCabinRotation(root: THREE.Matrix4) { (carRot.value as THREE.Matrix4).extractRotation(root); }

/** Turns a car material into the cabin's (base: the URP material as built, kept where the look sets nothing). */
export function dressCabin(car: string, mi: MatInfo, m: THREE.MeshStandardNodeMaterial) {
  const k = lookOf(car, mi);
  return k && detail ? dress(k, m) : m;
}
/** A cabin material of its own, for parts built here (their geometry carries cabinP). */
export const cabinMaterial = (k: Look) => dress(k, new THREE.MeshStandardNodeMaterial());
export const CABIN = { grey, SOFT, NAPPA };
function dress(k: Look, m: THREE.MeshStandardNodeMaterial) {
  m.userData.cabinP = true;
  const mm = m as any, P: any = attribute('cabinP', 'vec3');
  if (k.c) { m.color.setRGB(k.c[0], k.c[1], k.c[2]); m.map = null; }
  m.roughness = k.r; m.metalness = k.m ?? 0;
  mm.aoNode = float(k.ao ?? (k.m ? 0.55 : 0.4));   // a cabin sees little of the sky the environment light stands for
  if (k.screen) {
    const s = SCREENS[k.screen], uv: any = vec2(P.x.sub(s[0]).div(s[2]), P.y.sub(s[1]).div(s[3]));
    const inside: any = uv.x.greaterThan(0).and(uv.x.lessThan(1)).and(uv.y.greaterThan(0)).and(uv.y.lessThan(1));
    mm.emissiveNode = inside.select((texture as any)(screenTexture(k.screen), uv).xyz.mul(0.55).mul(dimmer), vec3(0));
    return m;
  }
  if (k.tint) mm.colorNode = vec4((m.map ? (texture as any)(m.map).xyz : vec3(uniform(m.color) as any)).mul(vec3(...k.tint)), 1);
  if (k.d === undefined) return m;
  const zone = (pick: (z: number[]) => number, base: number): any => { let v: any = float(base); for (const z of k.zones ?? []) v = P.x.greaterThan(z[0]).and(P.x.lessThan(z[1])).and(P.y.greaterThan(z[2])).and(P.y.lessThan(z[3])).and(P.z.greaterThan(z[4])).and(P.z.lessThan(z[5])).select(float(pick(z)), v); return v; };
  const layer: any = k.zones ? zone((z) => z[6], k.d).add(0.5).toInt() : k.d, size: any = k.zones ? zone((z) => SIZE[z[6]], SIZE[k.d]) : SIZE[k.d], q: any = P.div(size);
  const face: any = (abs as any)((normalize as any)((cross as any)(dFdx(P), dFdy(P)))).pow(vec3(6, 6, 6) as any).toVar(), w: any = face.div(face.x.add(face.y).add(face.z)).toVar();
  const at = (uv: any): any => (texture as any)(detail, uv).depth(layer);
  const tx: any = at(q.zy).toVar(), ty: any = at(q.xz).toVar(), tz: any = at(q.xy).toVar();
  const s: any = tx.mul(w.x).add(ty.mul(w.y)).add(tz.mul(w.z)).toVar();
  // slopes back into the car's axes, then the view's
  const sl = (t: any): any => t.xy.mul(2).sub(1);
  const X: any = sl(tx), Y: any = sl(ty), Z: any = sl(tz);
  const g: any = vec3(float(0), X.y, X.x).mul(w.x).add(vec3(Y.x, float(0), Y.y).mul(w.y)).add(vec3(Z.x, Z.y, float(0)).mul(w.z)).mul(k.bump ?? 1);
  const gv: any = (cameraViewMatrix as any).mul((carRot as any).mul(vec4(g, 0))).xyz;
  mm.normalNode = normalize((normalView as any).add(gv));
  if (k.paint) {
    // the atlas under it: near black is bare plastic, anything else is printed there
    const own: any = m.map ? (texture as any)(m.map).xyz.toVar() : vec3(uniform(m.color) as any), top: any = max(own.x, max(own.y, own.z));
    let c: any = vec4(0, 0, 0, 0);
    for (const [x0, x1, y0, y1, z0, z1, col] of k.paint) c = P.x.greaterThan(x0).and(P.x.lessThan(x1)).and(P.y.greaterThan(y0)).and(P.y.lessThan(y1)).and(P.z.greaterThan(z0)).and(P.z.lessThan(z1)).select(col ? vec4(...col, 1) : vec4(0, 0, 0, 0), c);
    c = c.toVar();
    const bare: any = smoothstep(k.bare ?? 0.022, (k.bare ?? 0.022) * 2, top).oneMinus().mul(c.w), dip: any = clamp(top.div(0.008), 0, 1).mul(0.3).add(0.7);   // its darkest lines are grooves
    mm.colorNode = vec4((mix as any)(own, c.xyz.mul(dip).mul(s.z.mul(2)), bare), 1);
    mm.roughnessNode = clamp(float(k.r).add(s.w.sub(0.5)), 0.05, 1);
    return m;
  }
  const base: any = m.map && !k.c ? (texture as any)(m.map).xyz : vec3(uniform(m.color) as any);
  const plain: any = k.zones ? (vec3 as any)(base.mul(zone((z) => z[7] / Math.max(k.c![0], 1e-3), 1))) : base;
  mm.colorNode = vec4(plain.mul(s.z.mul(2)), 1);
  mm.roughnessNode = clamp((k.zones ? zone((z) => z[8], k.r) : float(k.r)).add(s.w.sub(0.5)), 0.05, 1);
  return m;
}

// ------------------------------------------------------------------ screens

const canvases: Partial<Record<'dash' | 'nav', { c: HTMLCanvasElement; t: THREE.CanvasTexture }>> = {};
function screenTexture(which: 'dash' | 'nav') {
  let s = canvases[which];
  if (!s) {
    const c = document.createElement('canvas');
    c.width = which === 'dash' ? 768 : 512; c.height = which === 'dash' ? 281 : 217;
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
    s = canvases[which] = { c, t };
    if (which === 'dash') drawDash({ kmh: 0, rpm: 0, redline: 6800, gear: 'D1', mph: false }); else drawNav();
  }
  return s.t;
}

/** The live instrument screen, for a display that is not the S3's. */
export const dashTexture = () => screenTexture('dash');
export interface DashState { kmh: number; rpm: number; redline: number; gear: string; mph: boolean }
let last = '', timer = 0;
/** The instrument screen: at most ten times a second, and only when something on it changed. */
export function updateScreens(dt: number, show: boolean, s: DashState) {
  timer -= dt;
  if (!show || !canvases.dash || timer > 0) return;
  timer = 0.1;
  const key = `${Math.round(s.kmh)}|${Math.round(s.rpm / 60)}|${s.gear}|${s.mph}`;
  if (key === last) return;
  last = key; drawDash(s);
}

function drawDash(s: DashState) {
  const { c, t } = canvases.dash!, g = c.getContext('2d')!, W = c.width, H = c.height;
  g.fillStyle = '#04060a'; g.fillRect(0, 0, W, H);
  const v = g.createRadialGradient(W / 2, H * 0.62, 10, W / 2, H * 0.62, W * 0.42);
  v.addColorStop(0, '#1a2230'); v.addColorStop(1, 'rgba(4,6,10,0)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
  const font = (px: number, w = 600) => { g.font = `${w} ${px}px "Helvetica Neue", Arial, sans-serif`; };
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const arc = (cx: number, frac: number, labels: string[], redFrom: number, flip: boolean) => {
    const cy = H * 0.56, R = 104, a0 = flip ? Math.PI * 0.25 : Math.PI * 0.75, a1 = flip ? -Math.PI * 0.75 : Math.PI * 1.75, at = (f: number) => a0 + (a1 - a0) * f;
    g.lineCap = 'butt'; g.lineWidth = 12; g.strokeStyle = '#1d2430'; g.beginPath(); g.arc(cx, cy, R, a0, a1, flip); g.stroke();
    if (redFrom < 1) { g.strokeStyle = '#7a1414'; g.beginPath(); g.arc(cx, cy, R, at(redFrom), a1, flip); g.stroke(); }
    const f = Math.min(1, Math.max(0, frac));
    g.strokeStyle = f > redFrom ? '#ff3b30' : '#e9eef5'; g.beginPath(); g.arc(cx, cy, R, a0, at(f), flip); g.stroke();
    font(17); labels.forEach((l, i) => { const a = at(i / (labels.length - 1)); g.fillStyle = i / (labels.length - 1) >= redFrom ? '#ff5a4d' : '#8f9aab'; g.fillText(l, cx + Math.cos(a) * (R - 24), cy + Math.sin(a) * (R - 24)); });
    return cy;
  };
  const top = Math.max(7, Math.ceil(s.redline / 1000) + 1);
  const cy = arc(132, s.rpm / (top * 1000), Array.from({ length: top + 1 }, (_, i) => String(i)), s.redline / (top * 1000), false);
  g.fillStyle = '#ffffff'; font(56, 700); g.fillText(s.gear, 132, cy - 4); g.fillStyle = '#8f9aab'; font(14); g.fillText('1/min x 1000', 132, cy + 44);
  const sp = s.mph ? s.kmh / 1.609344 : s.kmh, max = s.mph ? 180 : 280, st = max / 7;
  arc(W - 132, sp / max, Array.from({ length: 8 }, (_, i) => String(Math.round(i * st))), 2, true);
  g.fillStyle = '#ffffff'; font(46, 700); g.fillText(String(Math.round(sp)), W - 132, cy - 4); g.fillStyle = '#8f9aab'; font(14); g.fillText(s.mph ? 'mph' : 'km/h', W - 132, cy + 34);
  // the middle: the road ahead
  g.fillStyle = '#ffffff'; font(82, 700); g.fillText(String(Math.round(sp)), W / 2, H * 0.36); g.fillStyle = '#8f9aab'; font(18); g.fillText(s.mph ? 'mph' : 'km/h', W / 2, H * 0.58);
  g.strokeStyle = '#3a4658'; g.lineWidth = 3; g.beginPath(); g.moveTo(W / 2 - 74, H * 0.93); g.lineTo(W / 2 - 24, H * 0.68); g.moveTo(W / 2 + 74, H * 0.93); g.lineTo(W / 2 + 24, H * 0.68); g.stroke();
  g.strokeStyle = '#d0202e'; g.beginPath(); g.moveTo(W / 2 - 60, H * 0.955); g.lineTo(W / 2 + 60, H * 0.955); g.stroke();
  t.needsUpdate = true;
}

function drawNav() {
  const { c, t } = canvases.nav!, g = c.getContext('2d')!, W = c.width, H = c.height;
  g.fillStyle = '#070a10'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#0d131d'; g.fillRect(0, 0, 54, H);
  for (let i = 0; i < 4; i++) { g.fillStyle = i === 1 ? '#d0202e' : '#39465a'; g.beginPath(); g.roundRect(15, 18 + i * 50, 24, 24, 6); g.fill(); }
  // a map: canyon contours, the road through it, the car
  g.save(); g.beginPath(); g.rect(54, 0, 290, H); g.clip();
  for (let k = 0; k < 11; k++) { g.strokeStyle = k % 3 ? '#141d2a' : '#1c2838'; g.lineWidth = 2; g.beginPath(); for (let x = 40; x <= 350; x += 8) { const y = k * 26 - 20 + 22 * Math.sin(x * 0.021 + k * 0.5) + 9 * Math.sin(x * 0.05 + k); if (x === 40) g.moveTo(x, y); else g.lineTo(x, y); } g.stroke(); }
  const road = new Path2D('M70 230 C 120 170, 90 140, 160 122 S 230 130, 236 84 S 300 40, 330 -10');
  g.strokeStyle = '#2b5f9e'; g.lineWidth = 11; g.stroke(road); g.strokeStyle = '#67aef5'; g.lineWidth = 6; g.stroke(road);
  g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(160, 106); g.lineTo(171, 135); g.lineTo(160, 128); g.lineTo(149, 135); g.fill(); g.restore();
  g.textAlign = 'left'; g.textBaseline = 'middle';
  const card = (y: number, h: number, a: string, b: string) => { g.fillStyle = '#101824'; g.beginPath(); g.roundRect(354, y, 148, h, 8); g.fill(); g.fillStyle = '#7f8b9c'; g.font = '600 13px Arial'; g.fillText(a, 366, y + 18); g.fillStyle = '#f2f5f9'; g.font = '700 19px Arial'; g.fillText(b, 366, y + 42); };
  card(10, 60, 'EAST CANYON', '45.0 km'); card(78, 60, 'DRIVE SELECT', 'Dynamic'); card(146, 60, 'OUTSIDE', '9.5 °C');
  t.needsUpdate = true;
}
