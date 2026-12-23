// The Altima's cabin parts that need real shape: the model has a 268-triangle steering wheel and a picture of a radio on a
// bent plane. Built here after a photograph of a 2007 Altima's cabin (Wikimedia Commons: 2007 Nissan Altima interior):
// the leather wheel with its silver switch panels and split lower spoke, the three round vents on top of the stack, the
// radio with its big knob, the two climate dials, the outer vents and the selector in its silver gate.
// Everything stands on the model's own surfaces (tools/smooth_altima.py keeps them, finer).
import * as THREE from 'three/webgpu';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { cabinMaterial, CABIN } from './cabinMaterials';
import type { CarVisual } from './carVisual';

type G = THREE.BufferGeometry;
/** A cushion: an outline (a superellipse of half sizes a, b and power n) that rises h with a rounded shoulder. */
function pillow(a: number, b: number, h: number, n = 4, shoulder = 6, out?: (t: number) => number): G {
  const R = 12, S = 48, P: number[] = [], U: number[] = [], I: number[] = [];
  for (let i = 0; i <= R; i++) for (let k = 0; k <= S; k++) {
    const q = 1 - (1 - i / R) ** 1.6, t = (k / S) * 2 * Math.PI, c = Math.cos(t), s = Math.sin(t);
    const e = (Math.abs(c) ** n + Math.abs(s) ** n) ** (-1 / n) * (out ? out(t) : 1);
    P.push(a * e * c * q, b * e * s * q, h * Math.max(0, 1 - q ** shoulder) ** 0.5); U.push(i / R, k / S);
  }
  for (let i = 0; i < R; i++) for (let k = 0; k < S; k++) { const o = i * (S + 1) + k; I.push(o, o + S + 1, o + 1, o + 1, o + S + 1, o + S + 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  g.computeVertexNormals();
  return g;
}
const lathe = (p: [number, number][], seg = 48): G => new THREE.LatheGeometry(p.map(([r, z]) => new THREE.Vector2(Math.max(r, 1e-5), z)), seg).rotateX(Math.PI / 2);
const box = (w: number, h: number, d: number): G => new THREE.BoxGeometry(w, h, d);
const move = (g: G, x: number, y: number, z = 0, rz = 0): G => { if (rz) g.rotateZ(rz); return g.translate(x, y, z); };

export function buildAltimaCabin(visual: CarVisual) {
  const parts = new Map<THREE.Material, { root: G[]; wheel: G[] }>();
  const mats = {
    leather: cabinMaterial({ c: CABIN.grey(0.024), r: 0.5, d: CABIN.NAPPA, bump: 0.8 }), soft: cabinMaterial({ c: CABIN.grey(0.028), r: 0.68, d: CABIN.SOFT, bump: 0.7 }),
    black: cabinMaterial({ c: CABIN.grey(0.01), r: 0.35 }), silver: cabinMaterial({ c: CABIN.grey(0.42), r: 0.36, m: 0.9 }), chrome: cabinMaterial({ c: CABIN.grey(0.7), r: 0.14, m: 1 }),
  };
  const add = (m: THREE.Material, g: G, wheel = false) => { let e = parts.get(m); if (!e) parts.set(m, (e = { root: [], wheel: [] })); e[wheel ? 'wheel' : 'root'].push(g.index ? g.toNonIndexed() : g); };

  // ---- the steering wheel (x right, y up the wheel, z towards the driver)
  const RIM = 0.177, w = true;
  add(mats.leather, new THREE.TorusGeometry(RIM, 0.0145, 18, 96), w);
  for (const a of [28, 152, 208, 332]) add(mats.black, move(new THREE.TorusGeometry(0.0147, 0.0006, 6, 28).rotateX(Math.PI / 2).translate(RIM, 0, 0), 0, 0, 0, (a * Math.PI) / 180), w);   // the seams of its leather sections
  // the airbag: broad at the top, drawn in at the foot
  const pad = (t: number) => 1 - 0.13 * Math.max(0, -Math.sin(t)) * Math.abs(Math.cos(t)) ** 0.5;
  add(mats.soft, move(pillow(0.071, 0.062, 0.03, 3.2, 5, pad), 0, 0.004, -0.018), w);
  add(mats.black, move(pillow(0.0745, 0.0655, 0.012, 3.2, 8, pad), 0, 0.004, -0.02), w);
  add(mats.soft, lathe([[0.062, -0.075], [0.066, -0.045], [0.058, -0.02], [0, -0.018]]), w);
  for (const s of [-1, 1]) {
    // the spoke behind, the silver panel on it, the switches in the panel
    add(mats.black, move(pillow(0.058, 0.029, 0.013, 5, 7), s * 0.121, 0.008, -0.016), w);
    add(mats.silver, move(pillow(0.0375, 0.0245, 0.013, 4.5, 8), s * 0.1115, 0.008, -0.0125), w);
    for (const [y, h] of [[0.0215, 0.0052], [0.0075, 0.0052], [-0.0065, 0.0052]]) add(mats.black, move(pillow(0.0125, h, 0.0035, 5, 6), s * 0.112, y, -0.0015), w);
    // the lower spoke: two silver arms that part towards the rim
    const a = -Math.PI / 2 + s * 0.42, r = 0.121;
    add(mats.black, move(pillow(0.06, 0.0165, 0.01, 6, 7), Math.cos(a) * r, Math.sin(a) * r, -0.017, a), w);
    add(mats.silver, move(pillow(0.05, 0.0125, 0.012, 5, 7), Math.cos(a) * r, Math.sin(a) * r, -0.0135, a), w);
    // stalks
    add(mats.black, new THREE.CapsuleGeometry(0.0062, 0.075, 6, 16).rotateZ(Math.PI / 2 - s * 0.16).translate(s * 0.115, 0.03, -0.062));
  }
  add(mats.chrome, move(new THREE.TorusGeometry(0.0165, 0.0021, 10, 48), 0, 0.006, 0.0118), w);
  add(mats.chrome, move(pillow(0.0215, 0.0046, 0.0032, 6, 6), 0, 0.006, 0.0115), w);
  // the stalks do not turn with the wheel: set by the hub's rest pose
  visual.steering.updateMatrix();
  for (const g of parts.get(mats.black)!.root) g.applyMatrix4(visual.steering.matrix);

  // ---- the centre stack: a face a few millimetres over the model's (Unity z of the dash at height y)
  const Z: [number, number][] = [[0.44, 0.384], [0.6, 0.4785], [0.64, 0.4995], [0.7, 0.5165], [0.76, 0.5315], [0.8, 0.5455], [0.84, 0.566], [0.87, 0.583], [0.93, 0.6255], [1, 0.68]];
  const zAt = (y: number) => { let k = 0; while (k < Z.length - 2 && y > Z[k + 1][0]) k++; const [a, b] = [Z[k], Z[k + 1]]; return a[1] + ((b[1] - a[1]) * (y - a[0])) / (b[0] - a[0]); };
  const zs = (y: number) => (zAt(y - 0.02) + zAt(y - 0.01) + zAt(y) + zAt(y + 0.01) + zAt(y + 0.02)) / 5;
  /** Sets a geometry (x right, y up the surface, z out of it) on the dash at (x, y). */
  const on = (g: G, x: number, y: number, lift = 0, lean?: number): G => {
    const sl = lean ?? (zs(y + 0.012) - zs(y - 0.012)) / 0.024, up = new THREE.Vector3(0, 1, -sl).normalize(), ex = new THREE.Vector3(1, 0, 0), n = new THREE.Vector3().crossVectors(ex, up);
    return g.applyMatrix4(new THREE.Matrix4().makeBasis(ex, up, n).setPosition(x, y + n.y * lift, -zs(y) + n.z * lift));
  };
  const X = 0.108, Y0 = 0.638, Y1 = 0.866, face = new THREE.PlaneGeometry(1, 1, 24, 32), fp = face.getAttribute('position');
  for (let i = 0; i < fp.count; i++) {
    const u = fp.getX(i) * 2, v = fp.getY(i) + 0.5, y = Y0 + (Y1 - Y0) * v, half = X * (0.9 + 0.1 * v), edge = Math.max(Math.abs(u), Math.abs(v * 2 - 1));
    fp.setXYZ(i, u * half, y, -zs(y) + 0.0085 - 0.007 * edge ** 14);
  }
  face.computeVertexNormals();
  const plate = drawStack();
  const pm = cabinMaterial({ c: null, r: 0.42 }); pm.map = plate.map; pm.name = 'AltimaStack';
  pm.emissiveMap = plate.glow; pm.emissive.setRGB(0.55, 0.55, 0.55);
  const stack = new THREE.Mesh(face, pm); visual.body.add(stack);
  const L = 0.0085, yv = (v: number) => Y0 + (Y1 - Y0) * v;
  const knob = (x: number, y: number, r: number, h: number) => {
    add(mats.silver, on(lathe([[r * 1.22, 0], [r * 1.22, 0.0016], [r * 1.1, 0.0026], [r * 1.06, 0.0012]]), x, y, L));
    add(mats.black, on(lathe([[r * 1.04, 0], [r, h * 0.82], [r * 0.93, h], [r * 0.6, h * 0.97], [0, h * 0.96]]), x, y, L));
    const ribs: G[] = []; for (let k = 0; k < 28; k++) ribs.push(move(box(0.0012, r * 0.075, h * 0.7).translate(r * 1.02, 0, h * 0.42), 0, 0, 0, (k / 28) * 2 * Math.PI));
    add(mats.black, on(mergeGeometries(ribs), x, y, L)); add(mats.silver, on(box(0.0014, r * 0.62, 0.0006).translate(0, r * 0.58, h), x, y, L));
  };
  knob(0, yv(0.45), 0.0145, 0.014); knob(-0.066, yv(0.16), 0.0185, 0.015); knob(0.066, yv(0.16), 0.0185, 0.015);
  const key = (x: number, v: number, a: number, b: number) => add(mats.black, on(pillow(a, b, 0.0028, 6, 8), x, yv(v), L));
  for (const s of [-1, 1]) for (let k = 0; k < 3; k++) key(s * 0.0885, 0.915 - k * 0.075, 0.0105, 0.0062);
  for (let k = 0; k < 3; k++) { key(-0.083 + k * 0.0225, 0.455, 0.0095, 0.0058); key(0.083 - k * 0.0225, 0.455, 0.0095, 0.0058); }
  for (const [x, v] of [[-0.018, 0.235], [0.018, 0.235], [-0.018, 0.155], [0.018, 0.155], [-0.018, 0.075], [0.018, 0.075]]) key(x, v, 0.0135, 0.0065);
  add(mats.black, on(pillow(0.0095, 0.005, 0.003, 5, 6), -0.03, 0.8785, 0.001)); add(mats.black, on(pillow(0.0095, 0.005, 0.003, 5, 6), 0.03, 0.8785, 0.001));

  // ---- vents: a silver ring, a dark bowl, five slats and their tab
  const vent = (r: number): [THREE.Material, G][] => {
    const o: [THREE.Material, G][] = [[mats.silver, lathe([[r * 1.12, 0], [r * 1.1, 0.006], [r * 1.03, 0.0078], [r * 0.97, 0.0062], [r * 0.95, 0.002]])], [mats.black, lathe([[r * 0.955, 0.004], [r * 0.93, -0.012], [r * 0.6, -0.02], [0, -0.022]])]];
    for (let k = -2; k <= 2; k++) { const y = k * r * 0.36, hw = Math.sqrt(Math.max(0, (r * 0.93) ** 2 - y * y)); o.push([mats.soft, box(hw * 2, 0.0014, 0.012).rotateX(0.5).translate(0, y, -0.001)]); }
    o.push([mats.black, box(0.0016, r * 1.7, 0.004).translate(0, 0, -0.009)], [mats.silver, move(pillow(0.0065, 0.0035, 0.004, 5, 6), 0, 0, 0.0045)]);
    return o;
  };
  for (const x of [-0.0855, 0, 0.0865]) for (const [m, g] of vent(0.0325)) add(m, on(g, x, 0.924, 0.009, 0.5));
  // ---- the selector: silver gate, leather boot, chrome stem and knob
  add(mats.silver, on(pillow(0.05, 0.062, 0.005, 5, 10), 0, 0.535, 0.001)); add(mats.black, on(pillow(0.036, 0.05, 0.0056, 5, 12), 0, 0.535, 0.0015));
  const stem = (g: G) => on(g, 0.004, 0.53, 0.004, 0.18);
  add(mats.leather, stem(lathe([[0.027, 0], [0.024, 0.008], [0.014, 0.022], [0.0085, 0.03]])));
  add(mats.chrome, stem(lathe([[0.0062, 0.026], [0.0056, 0.07], [0.0062, 0.074]])));
  add(mats.leather, stem(lathe([[0.0062, 0.07], [0.0125, 0.076], [0.0165, 0.092], [0.0185, 0.108], [0.0172, 0.12], [0.011, 0.1265], [0, 0.128]]))); add(mats.silver, stem(lathe([[0.0148, 0.0835], [0.0162, 0.086], [0.0156, 0.0885]])));

  // ---- one mesh per material, for the car and for the wheel
  for (const [m, e] of parts) for (const [list, to, at] of [[e.root, visual.body, null], [e.wheel, visual.steering, visual.steering.matrix]] as [G[], THREE.Object3D, THREE.Matrix4 | null][]) {
    if (!list.length) continue;
    const g = mergeGeometries(list), P = g.getAttribute('position'), C = new Float32Array(P.count * 3), v = new THREE.Vector3();
    // where the grain lies: the place in the car, Unity's frame (cabinMaterials)
    for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); if (at) v.applyMatrix4(at); C.set([v.x, v.y, -v.z], i * 3); }
    g.setAttribute('cabinP', new THREE.BufferAttribute(C, 3)); g.deleteAttribute('uv');
    const mesh = new THREE.Mesh(g, m); mesh.castShadow = false; mesh.receiveShadow = true; to.add(mesh);
  }
}

/** The stack's print: legends, the display, scales; and what of it glows. */
function drawStack() {
  const W = 1024, H = 1088, F = '"DIN Alternate", Bahnschrift, "Helvetica Neue", Arial, sans-serif';
  const mk = (bg: string) => { const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d')!; g.fillStyle = bg; g.fillRect(0, 0, W, H); g.textAlign = 'center'; g.textBaseline = 'middle'; return [c, g] as const; };
  const [cm, m] = mk('#26272a'), [cg, e] = mk('#000');
  const both = (f: (g: CanvasRenderingContext2D, lit: boolean) => void) => { f(m, false); f(e, true); }, px = (x: number) => W / 2 + (x / 0.108) * (W / 2), py = (v: number) => (1 - v) * H;
  m.strokeStyle = '#0c0c0d'; m.lineWidth = 5; m.beginPath(); m.moveTo(0, py(0.345)); m.lineTo(W, py(0.345)); m.stroke();
  // the radio's display and slot
  m.fillStyle = '#060505'; m.beginPath(); m.roundRect(px(-0.071), py(0.965), px(0.071) - px(-0.071), 205, 14); m.fill(); m.fillStyle = '#030303'; m.beginPath(); m.roundRect(px(-0.062), py(0.655), px(0.062) - px(-0.062), 26, 12); m.fill();
  both((g, lit) => {
    g.fillStyle = lit ? '#ff7a1e' : '#c25a14'; g.font = `600 84px ${F}`; g.fillText('FM1   97.1', W / 2, py(0.965) + 78); g.font = `600 44px ${F}`; g.fillText('PRESET 2         10:32', W / 2, py(0.965) + 156);
    g.fillStyle = lit ? '#8d8f92' : '#d9dadc'; g.font = `600 26px ${F}`;
    for (let k = 0; k < 6; k++) g.fillText(String(k + 1), px(k < 3 ? -0.083 + k * 0.0225 : 0.083 - (5 - k) * 0.0225), py(0.455) + 52);
    ['AM·FM', 'CD', 'AUX'].forEach((t, k) => g.fillText(t, px(-0.0885), py(0.915 - k * 0.075) + 40)); ['TUNE', 'SEEK', 'MENU'].forEach((t, k) => g.fillText(t, px(0.0885), py(0.915 - k * 0.075) + 40));
    g.fillText('VOL · PUSH', W / 2, py(0.45) + 108);
    // the dials' scales: temperature blue to red, fan in steps
    for (const s of [-1, 1]) for (let k = 0; k <= 12; k++) {
      const a = Math.PI * (0.78 + (1.44 * k) / 12), r0 = 118, r1 = 118 + (k % 3 ? 10 : 18), x = px(s * 0.066), y = py(0.16);
      g.strokeStyle = s < 0 ? `rgb(${60 + k * 16},${90 - k * 3},${230 - k * 16})` : lit ? '#8d8f92' : '#d9dadc'; g.lineWidth = 5; g.beginPath(); g.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0 * 0.95); g.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1 * 0.95); g.stroke();
    }
    g.fillStyle = lit ? '#8d8f92' : '#d9dadc'; g.fillText('TEMP', px(-0.066), py(0.16) + 150); g.fillText('FAN', px(0.066), py(0.16) + 150);
  });
  const tex = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
  return { map: tex(cm), glow: tex(cg) };
}
