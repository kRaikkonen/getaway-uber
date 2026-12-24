// Liveries, drawn: a sheet seen from the left, the right and above. 5.0 m of car across the sheet; the sides 1.25 m tall from 0.25 m
// above the ground, the plan view 2.5 m wide. Alpha is how much it covers the paint. No sponsor names: numbers, stripes, the game's own words.
import { MORE } from './more';
import { Slip, isCop, slipOf } from './slips';
export const SHEET = { len: 5, y0: 0.25, sideH: 1.25, topW: 2.5 };
export const LIVERIES = ['', 'police', 'boss1', 'boss2', 'boss3', 'boss4', 'boss5', 'boss6', 'legend'] as const;
/** Is there anything to draw? ('wide' is a body kit in plain paint.) */
export const drawn = (l: string) => !!l && l !== 'wide';
export const liveryIndex = (l: string) => Math.max(0, (LIVERIES as readonly string[]).indexOf(l));
/** the paint a livery is meant for (sRGB), or null: any */
export const LIVERY_PAINT: Record<string, number | null> = { police: 0x07080a, boss1: null, boss2: null, boss3: null, boss4: null, boss5: null, boss6: null, legend: null };
type G = CanvasRenderingContext2D;
/** What a livery needs to know of the car: door span and heights along the side (z: + is the rear), roof span. */
export interface Fit { doors: [number, number]; sill: number; belt: number; roof: [number, number]; roofW: number; hood: number }
export const FIT: Record<string, Fit> = {
  altima: { doors: [-0.86, 1.02], sill: 0.3, belt: 0.93, roof: [-0.25, 1.2], roofW: 0.56, hood: -1.2 }, bmw: { doors: [-0.84, 0.98], sill: 0.3, belt: 0.92, roof: [-0.3, 1.0], roofW: 0.55, hood: -1.2 },
  s4: { doors: [-0.86, 0.98], sill: 0.3, belt: 0.92, roof: [-0.3, 1.05], roofW: 0.54, hood: -1.2 }, mazda3: { doors: [-0.8, 1.02], sill: 0.3, belt: 0.95, roof: [-0.35, 1.3], roofW: 0.56, hood: -1.2 },
  s3: { doors: [-0.8, 0.98], sill: 0.3, belt: 0.93, roof: [-0.35, 1.35], roofW: 0.55, hood: -1.2 }, wrx: { doors: [-0.84, 0.98], sill: 0.3, belt: 0.95, roof: [-0.35, 1.0], roofW: 0.55, hood: -1.2 },
  a7l: { doors: [-0.93, 1.2], sill: 0.3, belt: 0.95, roof: [-0.3, 1.2], roofW: 0.56, hood: -1.3 },
  m5: { doors: [-0.93, 1.13], sill: 0.36, belt: 1.03, roof: [-0.25, 1.2], roofW: 0.58, hood: -1.3 },
  a3rally: { doors: [-0.8, 0.98], sill: 0.3, belt: 0.93, roof: [-0.35, 1.35], roofW: 0.55, hood: -1.2 },
};
/** Draws livery l into a square canvas area of S pixels (rows: left side, right side, plan). */
export function drawLivery(g: G, l: string, fit: Fit, ox: number, oy: number, S: number) {
  const k = S / SHEET.len, H = SHEET.sideH * k; if (isCop(l)) l = 'police';
  g.save(); g.beginPath(); g.rect(ox, oy, S, S); g.clip(); g.translate(ox, oy); g.clearRect(0, 0, S, S);
  for (const left of [true, false]) {
    // metres: x along the car as this side shows it (the nose to the left on the left side), y up
    g.save(); g.beginPath(); g.rect(0, left ? 0 : H, S, H); g.clip(); g.translate(S / 2, (left ? 0 : H) + H + SHEET.y0 * k); g.scale(k, -k); (SIDE[l] ?? slipSide(l))?.(g, fit, left ? 1 : -1); g.restore();
  }
  g.save(); g.beginPath(); g.rect(0, 2 * H, S, S - 2 * H); g.clip(); g.translate(S / 2, 2 * H + (SHEET.topW * k) / 2); g.scale(k, k); (TOP[l] ?? slipTop(l))?.(g, fit); g.restore();   // x: + is the rear, y: + is the car's right
  g.restore();
}
const poly = (g: G, p: number[], c: string) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.closePath(); g.fill(); };
const text = (g: G, s: string, x: number, y: number, h: number, c: string, font = '900 100px "Arial Black", Impact, sans-serif', stretch = 1, up = -1, slant = 0) => { g.save(); g.translate(x, y); g.transform(1, 0, slant, 1, 0, 0); g.scale((h / 100) * stretch, (h / 100) * up); g.font = font; g.fillStyle = c; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, 0); g.restore(); };
function shield(g: G, x: number, y: number, r: number) {
  g.save(); g.translate(x, y); g.scale(r, r); const path = (q: number) => { g.beginPath(); g.moveTo(0, 1.08 * q); g.lineTo(0.42 * q, 0.86 * q); g.quadraticCurveTo(0.72 * q, 0.86 * q, 0.86 * q, 0.7 * q); g.quadraticCurveTo(0.98 * q, -0.4 * q, 0, -1.12 * q); g.quadraticCurveTo(-0.98 * q, -0.4 * q, -0.86 * q, 0.7 * q); g.quadraticCurveTo(-0.72 * q, 0.86 * q, -0.42 * q, 0.86 * q); g.closePath(); };
  g.fillStyle = '#8c6a1e'; path(1.04); g.fill(); g.fillStyle = '#d9b04a'; path(0.98); g.fill(); g.fillStyle = '#101c3a'; path(0.86); g.fill();
  g.fillStyle = '#d9b04a'; for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2; g.save(); g.rotate(a); g.fillRect(-0.012, 0.4, 0.024, 0.14); g.restore(); }
  g.beginPath(); g.arc(0, 0, 0.36, 0, 7); g.fillStyle = '#e8e4d6'; g.fill(); g.fillStyle = '#1c3a6e'; g.beginPath(); g.moveTo(-0.3, -0.12); g.lineTo(-0.1, 0.16); g.lineTo(0.02, 0.0); g.lineTo(0.14, 0.2); g.lineTo(0.31, -0.12); g.closePath(); g.fill(); g.fillStyle = '#c7772c'; g.fillRect(-0.31, -0.2, 0.62, 0.08);
  text(g, 'POLICE', 0, 0.64, 0.2, '#f2ecd8', '900 100px Arial, sans-serif'); text(g, 'METRO', 0, -0.6, 0.15, '#f2ecd8', '900 100px Arial, sans-serif'); g.restore();
}
const SIDE: Record<string, (g: G, f: Fit, s: number) => void> = {
  police(g, f, s) {
    const [a, b] = f.doors, W = '#e9ebea';
    // white doors, the pillars and the roof edge above them
    g.fillStyle = W; g.beginPath(); g.moveTo(s * a, f.sill - 0.2); g.lineTo(s * a, f.belt + 0.02); g.lineTo(s * (a + 0.55), f.belt + 0.6); g.lineTo(s * (b + 0.15), f.belt + 0.6); g.lineTo(s * (b + 0.12), f.belt); g.lineTo(s * (b - 0.02), f.sill + 0.28); g.lineTo(s * (b - 0.22), f.sill - 0.2); g.closePath(); g.fill();
    const m = (a + b) / 2, y = (f.sill + f.belt) / 2 + 0.02; const tight = b - a < 1.65, size = tight ? Math.max(0.14, (b - a) * 0.108) : 0.2; shield(g, s * (a + (tight ? 0.26 : 0.47)), y + 0.05, tight ? 0.13 : 0.15); const at = tight ? b - size * 2.4 - 0.05 : Math.min(m + 0.5, b - 0.5); text(g, 'POLICE', s * at, y + 0.09, size, '#0b1630', '900 100px "Arial Black", Arial, sans-serif', 1);
    poly(g, [s * a, y - 0.13, s * b, y - 0.13, s * b, y - 0.155, s * a, y - 0.155], '#1a3f8f'); poly(g, [s * a, y - 0.17, s * b, y - 0.17, s * b, y - 0.18, s * a, y - 0.18], '#b8892b');
    text(g, 'TO PROTECT AND SERVE', s * (at - 0.03), y - 0.055, 0.042, '#0b1630', 'italic 700 100px Georgia, serif'); text(g, '417', s * (b + 0.62), f.belt - 0.13, 0.13, '#e9ebea', '900 100px Arial, sans-serif'); text(g, 'EMERGENCY 911', s * (b + 0.62), f.belt - 0.24, 0.045, '#e9ebea', '700 100px Arial, sans-serif');
  },
  boss1(g, f, s) {   // the drifter: black, cyan and white torn over the tail of a pink car
    const slash = (z: number, w: number, c: string) => poly(g, [s * z, 0.1, s * (z + w), 0.1, s * (z + w + 0.62), 1.6, s * (z + 0.62), 1.6], c);
    slash(0.35, 0.9, '#15161b'); slash(1.33, 0.12, '#12c3d6'); slash(0.13, 0.1, '#12c3d6'); slash(1.52, 1.6, '#f1f1ee');
    for (let i = 0; i < 26; i++) { const t = (i * 0.377) % 1, z = 0.05 - t * 1.1, y = 0.3 + ((i * 0.618) % 1) * 0.65; poly(g, [s * z, y, s * (z + 0.05 + 0.2 * t), y + 0.012, s * (z + 0.06 + 0.22 * t), y + 0.03], i % 3 ? '#15161b' : '#12c3d6'); }
    text(g, 'KEVIN', s * -0.18, 0.62, 0.17, '#f4f4f2', 'italic 900 100px "Arial Black", Arial, sans-serif', 1.05); text(g, '横滑', s * 0.74, 0.66, 0.22, '#f4f4f2', '900 100px "Microsoft YaHei", "PingFang SC", sans-serif'); text(g, '5', s * (f.doors[0] - 0.42), 0.72, 0.18, '#f4f4f2', 'italic 900 100px "Arial Black", Arial, sans-serif');
  },
  boss2(g, f, s) {   // the ghost: barely there, a fading grey dazzle on white and one thin violet line
    for (let i = 0; i < 9; i++) { const z = -0.3 + i * 0.24; g.globalAlpha = 0.16 + 0.07 * i; poly(g, [s * z, 0.2, s * (z + 0.1 + 0.012 * i), 0.2, s * (z + 0.75), 1.6, s * (z + 0.67), 1.6], '#7d828e'); } g.globalAlpha = 1;
    poly(g, [s * -1.9, 0.455, s * 2.2, 0.62, s * 2.2, 0.632, s * -1.9, 0.462], '#8a5cff'); text(g, 'REN', s * (f.doors[0] + 0.3), 0.36, 0.075, '#25272e', '900 100px Arial, sans-serif', 1.8); text(g, '幽灵', s * 1.72, 0.79, 0.12, '#25272e', '700 100px "Microsoft YaHei", "PingFang SC", sans-serif', 1);
  },
  boss3(g, f, s) {   // the race car: roundel, yellow flash low on the flank
    poly(g, [s * -2.3, 0.2, s * 2.4, 0.2, s * 2.4, 0.86, s * 0.95, 0.5, s * -0.6, 0.42, s * -2.3, 0.38], '#f2b705'); poly(g, [s * 2.4, 0.9, s * 0.95, 0.54, s * -0.6, 0.45, s * -2.3, 0.405, s * -2.3, 0.425, s * -0.6, 0.475, s * 0.95, 0.575, s * 2.4, 0.95], '#17181a');
    g.fillStyle = '#f3f3f0'; g.beginPath(); g.arc(s * 0.02, 0.7, 0.215, 0, 7); g.fill(); g.lineWidth = 0.018; g.strokeStyle = '#17181a'; g.stroke(); text(g, '3', s * 0.02, 0.69, 0.33, '#17181a', '900 100px "Arial Black", Arial, sans-serif'); text(g, 'VIKTOR', s * 0.62, 0.72, 0.1, '#17181a', 'italic 900 100px "Arial Black", Arial, sans-serif', 1.2);
  },
  boss4(g, f, s) {   // rally: yellow bolts, a number panel on the front door
    poly(g, [s * -2.3, 0.34, s * 0.7, 0.44, s * 0.52, 0.56, s * 2.4, 0.98, s * 2.4, 0.72, s * 0.95, 0.42, s * 1.1, 0.33, s * -2.3, 0.24], '#f5c400'); for (const [z, y, r] of [[1.3, 0.98, 0.1], [1.55, 0.9, 0.055], [1.74, 0.99, 0.07]]) star(g, s * z, y, r, '#f5c400');
    g.fillStyle = '#f3f3f0'; g.fillRect(s * -0.38 - 0.27, 0.6, 0.54, 0.3); text(g, '1', s * -0.38, 0.75, 0.27, '#101114', '900 100px "Arial Black", Arial, sans-serif'); text(g, 'SALT LAKE RALLY', s * -0.38, 0.565, 0.042, '#f3f3f0', '900 100px Arial, sans-serif'); text(g, 'RAZOR', s * 0.86, 0.77, 0.13, '#f3f3f0', 'italic 900 100px "Arial Black", Arial, sans-serif', 1.1);
  },
  boss5(g, f, s) {   // big Altima energy: white flames off the front wheel, everything a size too large
    for (let i = 0; i < 6; i++) { const y = 0.34 + i * 0.1, L = 1.5 + ((i * 0.618) % 1) * 1.5; g.fillStyle = i % 2 ? '#e9e6f2' : '#c7f000'; g.beginPath(); g.moveTo(s * -2.4, y - 0.035); g.quadraticCurveTo(s * (-1.9 + L * 0.4), y - 0.06, s * (-1.9 + L), y + 0.05); g.quadraticCurveTo(s * (-1.9 + L * 0.35), y + 0.02, s * -2.4, y + 0.035); g.fill(); }
    text(g, 'BIG', s * 0.62, 0.8, 0.13, '#c7f000', 'italic 900 100px "Arial Black", Arial, sans-serif', 1.1); text(g, 'ENERGY', s * 0.62, 0.62, 0.2, '#f1eff6', 'italic 900 100px "Arial Black", Arial, sans-serif', 1); text(g, '6', s * (f.doors[1] + 0.62), 0.83, 0.17, '#f1eff6', 'italic 900 100px "Arial Black", Arial, sans-serif');
  },
  boss6(g, f, s) {   // the wide one: the green left alone, a gold pin line and big letters low on the doors
    poly(g, [s * -2.4, 0.735, s * 2.4, 0.79, s * 2.4, 0.798, s * -2.4, 0.743], '#c9a45c'); text(g, 'WIDE OR NOTHING', s * ((f.doors[0] + f.doors[1]) / 2), 0.47, 0.15, '#e8e2d2', '900 100px "Arial Black", Arial, sans-serif', 1.05);
    text(g, 'LUKAS', s * (f.doors[0] + 0.32), 0.67, 0.055, '#c9a45c', 'italic 700 100px Georgia, serif', 1.3); text(g, '2', s * (f.doors[1] + 0.95), 0.86, 0.12, '#c9a45c', 'italic 900 100px "Arial Black", Arial, sans-serif');
  },
  legend(g, f, s) {   // black market: a dark gold edge and a seized-vehicle stencil
    poly(g, [s * -2.3, 0.45, s * 2.4, 0.5, s * 2.4, 0.53, s * -2.3, 0.47], '#b98a2f'); poly(g, [s * -2.3, 0.435, s * 2.4, 0.48, s * 2.4, 0.488, s * -2.3, 0.443], '#b98a2f'); text(g, 'V8', s * (f.doors[1] + 0.68), 0.72, 0.13, '#b98a2f', 'italic 900 100px "Arial Black", Arial, sans-serif');
    g.globalAlpha = 0.85; text(g, '扣押', s * (f.doors[0] + 0.5), 0.69, 0.17, '#c23a22', '900 100px "Microsoft YaHei", "PingFang SC", sans-serif', 1, -1, 0.12); g.globalAlpha = 1;
  },
};
// ---- the other rivals: six designs in each one's own two colours, name and number (slips.ts)
const HEAVY = 'italic 900 100px "Arial Black", Arial, sans-serif', PLAIN = '900 100px "Arial Black", Arial, sans-serif';
const ART: ((g: G, f: Fit, s: number, q: Slip) => void)[] = [
  (g, f, s, q) => {   // pin lines and a quiet name
    poly(g, [s * -2.4, 0.705, s * 2.4, 0.78, s * 2.4, 0.792, s * -2.4, 0.717], q.a); poly(g, [s * -2.4, 0.685, s * 2.4, 0.755, s * 2.4, 0.76, s * -2.4, 0.69], q.b);
    text(g, q.name, s * ((f.doors[0] + f.doors[1]) / 2), 0.44, 0.13, q.a, PLAIN, 1.5); text(g, q.no, s * (f.doors[1] + 0.6), f.belt - 0.03, 0.12, q.a, HEAVY);
  },
  (g, f, s, q) => {   // torn slashes over the tail
    const slash = (z: number, w: number, c: string) => poly(g, [s * z, 0.1, s * (z + w), 0.1, s * (z + w + 0.7), 1.6, s * (z + 0.7), 1.6], c); slash(0.3, 1.9, q.a); slash(0.12, 0.1, q.b); slash(-0.06, 0.05, q.a);
    for (let i = 0; i < 18; i++) { const t = (i * 0.377) % 1, z = -0.1 - t * 1.1, y = 0.3 + ((i * 0.618) % 1) * 0.6; poly(g, [s * z, y, s * (z + 0.06 + 0.2 * t), y + 0.012, s * (z + 0.07 + 0.22 * t), y + 0.032], i % 3 ? q.a : q.b); }
    text(g, q.name, s * 0.92, 0.62, 0.17, q.b, HEAVY); text(g, q.no, s * -0.4, 0.68, 0.24, q.a, HEAVY);
  },
  (g, f, s, q) => {   // the racer: roundel and a rising wedge
    poly(g, [s * -2.4, 0.2, s * 2.4, 0.2, s * 2.4, 0.84, s * 0.9, 0.5, s * -2.4, 0.36], q.a); poly(g, [s * 2.4, 0.87, s * 0.9, 0.53, s * -2.4, 0.385, s * -2.4, 0.41, s * 0.9, 0.565, s * 2.4, 0.93], q.b);
    g.fillStyle = '#f3f3f0'; g.beginPath(); g.arc(s * -0.12, 0.69, 0.2, 0, 7); g.fill(); g.lineWidth = 0.016; g.strokeStyle = '#17181a'; g.stroke(); text(g, q.no, s * -0.12, 0.685, q.no.length > 2 ? 0.16 : 0.22, '#17181a', PLAIN); text(g, q.name, s * 0.7, 0.71, 0.1, q.b, HEAVY, 1.15);
  },
  (g, f, s, q) => {   // rally bolts and a door panel
    poly(g, [s * -2.3, 0.34, s * 0.7, 0.44, s * 0.52, 0.56, s * 2.4, 0.98, s * 2.4, 0.7, s * 0.95, 0.42, s * 1.1, 0.33, s * -2.3, 0.23], q.a); for (const [z, y, r] of [[1.35, 0.97, 0.09], [1.6, 0.9, 0.05], [1.78, 0.98, 0.065]]) star(g, s * z, y, r, q.b);
    g.fillStyle = '#f3f3f0'; g.fillRect(s * -0.32 - 0.25, 0.58, 0.5, 0.28); text(g, q.no, s * -0.32, 0.725, 0.22, '#101114', PLAIN); text(g, q.name, s * 0.78, 0.76, 0.12, q.b, HEAVY, 1.1);
  },
  (g, f, s, q) => {   // flames off the front wheel, everything a size too large
    for (let i = 0; i < 6; i++) { const y = 0.33 + i * 0.1, L = 1.5 + ((i * 0.618) % 1) * 1.5; g.fillStyle = i % 2 ? q.b : q.a; g.beginPath(); g.moveTo(s * -2.4, y - 0.035); g.quadraticCurveTo(s * (-1.9 + L * 0.4), y - 0.06, s * (-1.9 + L), y + 0.05); g.quadraticCurveTo(s * (-1.9 + L * 0.35), y + 0.02, s * -2.4, y + 0.035); g.fill(); }
    text(g, q.name, s * 0.6, 0.64, Math.min(0.24, 1.1 / q.name.length), q.a, HEAVY); text(g, q.no, s * (f.doors[1] + 0.62), f.belt - 0.1, 0.17, q.b, HEAVY);
  },
  (g, f, s, q) => {   // big and square: a block of colour low down, stencil letters over the doors
    g.fillStyle = q.a; g.fillRect(-2.5, 0.2, 5, 0.3); g.fillStyle = q.b; g.fillRect(-2.5, 0.5, 5, 0.028); for (let i = 0; i < 9; i++) poly(g, [s * (1.0 + i * 0.16), 0.2, s * (1.08 + i * 0.16), 0.2, s * (1.24 + i * 0.16), 0.5, s * (1.16 + i * 0.16), 0.5], q.b);
    text(g, q.name, s * ((f.doors[0] + f.doors[1]) / 2), 0.76, 0.24, q.a, PLAIN, 1); text(g, q.no, s * (f.doors[1] + 0.68), 0.84, 0.17, q.b, PLAIN);
  },
];
const ROOF: ((g: G, f: Fit, q: Slip) => void)[] = [
  (g, _f, q) => { g.fillStyle = q.a; for (const y of [-0.36, 0.35]) g.fillRect(-2.5, y, 5, 0.012); }, (g, _f, q) => { poly(g, [0.6, -0.95, 2.5, -0.95, 2.5, 0.95, 0.1, 0.95], q.a); poly(g, [0.42, -0.95, 0.52, -0.95, 0.02, 0.95, -0.08, 0.95], q.b); },
  (g, _f, q) => { g.fillStyle = q.a; g.fillRect(-2.5, -0.26, 5, 0.52); g.fillStyle = q.b; g.fillRect(-2.5, -0.32, 5, 0.034); g.fillRect(-2.5, 0.286, 5, 0.034); }, (g, _f, q) => { poly(g, [-2.5, -0.95, -0.95, -0.25, -0.95, 0.12, -2.5, -0.5], q.a); star(g, 0.8, -0.35, 0.13, q.b); star(g, 0.55, 0.4, 0.09, q.b); },
  (g, _f, q) => { for (const s of [-1, 1]) poly(g, [-2.5, s * 0.5, -0.9, s * 0.34, -0.9, s * 0.42, -2.5, s * 0.75], s > 0 ? q.a : q.b); }, (g, _f, q) => { g.fillStyle = q.a; g.fillRect(-2.5, 0.18, 5, 0.3); g.fillStyle = q.b; g.fillRect(-2.5, 0.14, 5, 0.025); },
];
const slipSide = (l: string) => { const q = slipOf(l); return q && ((g: G, f: Fit, s: number) => ART[q.art](g, f, s, q)); }, slipTop = (l: string) => { const q = slipOf(l); return q && ((g: G, f: Fit) => ROOF[q.art](g, f, q)); };
/** Where the doors, the belt and the roof of an imported car are, from its measures: near enough for paint. */
for (const [m, c] of Object.entries(MORE)) { const a = c.fig.front[1], b = c.fig.rear[1], h = c.dims[2] * 2 + 0.25, u = c.body === 'u'; FIT[m] = { doors: [a + 0.52, b - (c.body === 'c' ? 0.55 : 0.36)], sill: u ? 0.38 : 0.3, belt: +(h * (u ? 0.64 : 0.655)).toFixed(2), roof: [a + 1.08, b - (c.body === 'c' ? 0.45 : c.body === 's' ? 0.3 : -0.2)], roofW: u ? 0.62 : 0.54, hood: a + 0.1 }; }
if (FIT.r8) FIT.r8.doors[1] -= 0.38;   // its blade begins there
function star(g: G, x: number, y: number, r: number, c: string) { const p: number[] = []; for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, q = i % 2 ? r * 0.34 : r; p.push(x + Math.sin(a) * q, y + Math.cos(a) * q); } poly(g, p, c); }
const TOP: Record<string, (g: G, f: Fit) => void> = {
  police(g, f) { g.fillStyle = '#e9ebea'; g.fillRect(f.roof[0] - 0.5, -0.8, f.roof[1] - f.roof[0] + 0.62, 1.6); g.save(); g.translate((f.roof[0] + f.roof[1]) / 2 + 0.25, 0); g.rotate(Math.PI / 2); text(g, '417', 0, 0, 0.42, '#0b1630', '900 100px Arial, sans-serif', 1, 1); g.restore(); },
  boss1(g) { for (const s of [-1, 1]) { poly(g, [-2.5, s * 0.1, -0.9, s * 0.22, -0.9, s * 0.42, -2.5, s * 0.22], '#15161b'); poly(g, [-2.5, s * 0.25, -0.9, s * 0.46, -0.9, s * 0.5, -2.5, s * 0.27], '#12c3d6'); } g.fillStyle = '#111216'; g.fillRect(-0.5, -0.9, 3.2, 1.8); poly(g, [0.9, -0.9, 1.15, -0.9, 0.7, 0.9, 0.45, 0.9], '#12c3d6'); },
  boss2(g) { for (let i = 0; i < 6; i++) { g.globalAlpha = 0.12 + i * 0.05; poly(g, [-1.0 + i * 0.5, -1, -0.86 + i * 0.52, -1, -0.5 + i * 0.52, 1, -0.6 + i * 0.5, 1], '#7d828e'); } g.globalAlpha = 1; g.fillStyle = '#8a5cff'; g.fillRect(-2.5, 0.31, 5, 0.012); },
  boss3(g, f) { g.fillStyle = '#17181a'; g.fillRect(-2.5, -0.27, 5, 0.54); g.fillStyle = '#f2b705'; g.fillRect(-2.5, -0.33, 5, 0.035); g.fillRect(-2.5, 0.295, 5, 0.035); g.save(); g.translate((f.roof[0] + f.roof[1]) / 2, 0); g.rotate(Math.PI / 2); g.fillStyle = '#f3f3f0'; g.beginPath(); g.arc(0, 0, 0.3, 0, 7); g.fill(); text(g, '3', 0, 0.01, 0.44, '#17181a', undefined, 1, 1); g.restore(); },
  boss4(g, f) { poly(g, [-2.5, -0.95, -0.95, -0.25, -0.95, 0.12, -2.5, -0.5], '#f5c400'); g.save(); g.translate((f.roof[0] + f.roof[1]) / 2, 0); g.rotate(Math.PI / 2); text(g, '1', 0, 0, 0.6, '#f5c400', undefined, 1.2, 1); g.restore(); star(g, 0.9, -0.4, 0.13, '#f5c400'); star(g, 0.65, 0.42, 0.09, '#f5c400'); },
  boss5(g) { for (const s of [-1, 1]) poly(g, [-2.5, s * 0.5, -0.9, s * 0.34, -0.9, s * 0.42, -2.5, s * 0.75], s > 0 ? '#c7f000' : '#e9e6f2'); g.fillStyle = '#e9e6f2'; g.fillRect(-0.4, -0.05, 3, 0.1); },
  boss6(g) { g.fillStyle = '#c9a45c'; for (const y of [-0.36, 0.352]) g.fillRect(-2.5, y, 5, 0.01); },
  legend(g) { g.fillStyle = '#b98a2f'; g.fillRect(-2.5, -0.17, 5, 0.012); g.fillRect(-2.5, 0.16, 5, 0.012); },
};
