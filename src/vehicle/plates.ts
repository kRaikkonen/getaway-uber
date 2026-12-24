// Number plates: drawn here, no pictures. Most cars in Salt Lake City wear one of several Utah designs, the rest come from the states
// one meets on I-15 and I-80. One sheet of 64 for all the others' cars, a sharp one of its own for the player's. Utah asks for a rear
// plate only (since 2025), so that is what the cars have.
import { slipOf } from './slips';
import * as THREE from 'three/webgpu';
type G = CanvasRenderingContext2D;
interface Design { name: string; share: number; form: string; ink: string; top: string; topInk: string; foot?: string; footInk?: string; bg: (g: G, w: number, h: number) => void }
const fill = (c: string) => (g: G, w: number, h: number) => { g.fillStyle = c; g.fillRect(0, 0, w, h); };
const fade = (...c: string[]) => (g: G, w: number, h: number) => { const q = g.createLinearGradient(0, 0, 0, h); c.forEach((x, i) => q.addColorStop(i / (c.length - 1), x)); g.fillStyle = q; g.fillRect(0, 0, w, h); };
/** a ridge from left to right through these heights (parts of the plate's height) */
const ridge = (g: G, w: number, h: number, c: string, y: number[]) => { g.fillStyle = c; g.beginPath(); g.moveTo(0, h); y.forEach((v, i) => g.lineTo((i / (y.length - 1)) * w, v * h)); g.lineTo(w, h); g.fill(); };
const D: Design[] = [
  { name: 'UTAH', share: 9, form: 'L##_#LL', ink: '#16181c', top: 'UTAH', topInk: '#1d3f7a', foot: 'GREATEST SNOW ON EARTH', footInk: '#1d3f7a', bg: (g, w, h) => { fade('#8fc3e8', '#e9f3fa', '#ffffff')(g, w, h); ridge(g, w, h, '#c9dcec', [0.5, 0.34, 0.46, 0.26, 0.42, 0.3, 0.5]); ridge(g, w, h, '#f7fafc', [0.62, 0.5, 0.6, 0.44, 0.58, 0.5, 0.64]); } },
  { name: 'UTAH', share: 8, form: '#L#_LL#', ink: '#1b1512', top: 'UTAH', topInk: '#7c2410', foot: 'LIFE ELEVATED', footInk: '#7c2410', bg: (g, w, h) => { fade('#f8d9a6', '#fbeed3', '#f3c08a')(g, w, h); g.strokeStyle = '#cf6a35'; g.lineWidth = h * 0.13; g.beginPath(); g.ellipse(w * 0.5, h * 0.95, w * 0.2, h * 0.62, 0, Math.PI, 2 * Math.PI); g.stroke(); ridge(g, w, h, '#dc8a52', [0.86, 0.8, 0.88, 0.9, 0.82, 0.87]); } },
  { name: 'UTAH', share: 9, form: 'LL##LL', ink: '#f2f2ee', top: 'UTAH', topInk: '#f2f2ee', bg: fill('#101113') },
  { name: 'UTAH', share: 6, form: '#LL_L##', ink: '#14233f', top: 'UTAH', topInk: '#a3151c', foot: 'IN GOD WE TRUST', footInk: '#14233f', bg: (g, w, h) => { fill('#fbfbf8')(g, w, h); const x = w * 0.055, y = h * 0.3, a = w * 0.15, b = h * 0.32; for (let i = 0; i < 7; i++) { g.fillStyle = i % 2 ? '#fff' : '#b9242c'; g.fillRect(x, y + (i * b) / 7, a, b / 7); } g.fillStyle = '#1f3568'; g.fillRect(x, y, a * 0.45, b * 0.57); } },
  { name: 'CALIFORNIA', share: 4, form: '#LLL###', ink: '#1a2a66', top: 'California', topInk: '#b3212b', bg: fill('#f8f8f5') },
  { name: 'NEVADA', share: 3, form: '###_L##', ink: '#1b2430', top: 'NEVADA', topInk: '#1b2a55', bg: (g, w, h) => { fade('#a9c7de', '#f1ecdc', '#e8cf9d')(g, w, h); ridge(g, w, h, '#c3b6ae', [0.6, 0.48, 0.56, 0.4, 0.54, 0.46, 0.6]); } },
  { name: 'IDAHO', share: 4, form: '#L_L####', ink: '#1d2430', top: 'IDAHO', topInk: '#a51f2a', foot: 'FAMOUS POTATOES', footInk: '#23416b', bg: (g, w, h) => { fade('#e8a0a0', '#fbfaf7', '#a9c4e2')(g, w, h); ridge(g, w, h, '#8fb0a6', [0.84, 0.78, 0.86, 0.76, 0.84, 0.8, 0.86]); } },
  { name: 'WYOMING', share: 3, form: '##_#####', ink: '#2c2320', top: 'WYOMING', topInk: '#5a3a22', bg: (g, w, h) => { fade('#9fc4dd', '#efe6d2')(g, w, h); ridge(g, w, h, '#b9a78d', [0.7, 0.62, 0.5, 0.64, 0.58, 0.7]); } },
  { name: 'COLORADO', share: 4, form: 'LLL_L##', ink: '#f6f7f4', top: 'COLORADO', topInk: '#155237', bg: (g, w, h) => { fill('#f4f6f3')(g, w, h); ridge(g, w, h, '#1c5b40', [0.36, 0.26, 0.32, 0.2, 0.3, 0.24, 0.36]); } },
  { name: 'ARIZONA', share: 3, form: 'LLL_#LL', ink: '#20304c', top: 'ARIZONA', topInk: '#20566a', foot: 'GRAND CANYON STATE', footInk: '#5a2f63', bg: (g, w, h) => { fade('#7fc2c6', '#fbf2e2', '#e9a47d')(g, w, h); ridge(g, w, h, '#8a6a9b', [0.88, 0.8, 0.82, 0.9, 0.78, 0.86]); } },
  { name: 'NEW MEXICO', share: 1, form: '###_LLL', ink: '#a62123', top: 'NEW MEXICO', topInk: '#a62123', bg: fill('#f2c62f') },
  { name: 'TEXAS', share: 2, form: 'LLL_####', ink: '#111214', top: 'TEXAS', topInk: '#111214', foot: 'THE LONE STAR STATE', footInk: '#111214', bg: fill('#f7f7f4') },
  { name: 'MONTANA', share: 2, form: '#_#####L', ink: '#f4f6fa', top: 'MONTANA', topInk: '#f4f6fa', bg: fill('#23437d') },
  { name: 'OREGON', share: 1, form: '###_LLL', ink: '#1f2a4a', top: 'Oregon', topInk: '#3a2f63', bg: (g, w, h) => { fade('#c6cfe6', '#f3eee6')(g, w, h); g.fillStyle = '#2f6a4d'; g.beginPath(); g.moveTo(w * 0.5, h * 0.24); g.lineTo(w * 0.57, h * 0.82); g.lineTo(w * 0.43, h * 0.82); g.fill(); } },
  { name: 'WASHINGTON', share: 2, form: 'LLL####', ink: '#1f3160', top: 'WASHINGTON', topInk: '#b0242c', foot: 'EVERGREEN STATE', footInk: '#b0242c', bg: (g, w, h) => { fill('#f9fafb')(g, w, h); ridge(g, w, h, '#cfdcee', [0.8, 0.66, 0.34, 0.6, 0.78, 0.82]); } },
  { name: 'NEW YORK', share: 1, form: 'LLL_####', ink: '#1d3768', top: 'NEW YORK', topInk: '#1d3768', foot: 'EXCELSIOR', footInk: '#1d3768', bg: fill('#f6f7f5') },
  { name: 'FLORIDA', share: 1, form: 'LL#_#LL', ink: '#1f5a36', top: 'FLORIDA', topInk: '#1f5a36', foot: 'SUNSHINE STATE', footInk: '#1f5a36', bg: (g, w, h) => { fill('#f8f8f3')(g, w, h); g.fillStyle = '#ef9335'; for (const x of [0.47, 0.54]) { g.beginPath(); g.arc(w * x, h * 0.52, h * 0.12, 0, 7); g.fill(); } } },
  { name: 'ILLINOIS', share: 1, form: 'LL_#####', ink: '#a8222b', top: 'Illinois', topInk: '#1f3c78', foot: 'LAND OF LINCOLN', footInk: '#1f3c78', bg: fade('#cfe0f0', '#fbfbfa') },
];
const L = 'ABCDEFGHJKLMNPRSTUVWXYZ';
const rnd = (s: number) => { let a = (s * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
/** What bosses, legends and the police have on theirs. */
const OWN: Record<string, [number, string]> = { boss1: [2, 'SL1PS'], boss2: [2, 'ROTARY'], boss3: [2, 'NO L1FT'], boss4: [2, 'STAGE 4'], boss5: [2, 'BIG NRG'], boss6: [2, 'W1DE'], legend: [2, 'LEGEND'] };
export function drawPlate(g: G, x: number, y: number, w: number, h: number, seed: number, own?: string) {
  const r = rnd(seed + 1), all = D.reduce((s, d) => s + d.share, 0); let t = r() * all, d = D[0]; for (const q of D) { t -= q.share; if (t <= 0) { d = q; break; } }
  let no = d.form.replace(/[L#]/g, (c) => (c === 'L' ? L[Math.floor(r() * L.length)] : String(Math.floor(r() * 10)))).replace('_', ' '); const mine = own && slipOf(own), o: [number, string] | undefined = mine ? [2, mine.plate] : own ? OWN[own] : undefined; if (o) { d = D[o[0]]; no = o[1]; } if (own === 'police') no = `EX ${10000 + Math.floor(r() * 89999)}`;
  // a frame round it (dealers' ones are black, some chromed), the plate, two bolts
  g.save(); g.translate(x, y); const frame = r(); g.fillStyle = frame < 0.55 ? '#0c0c0d' : frame < 0.75 ? '#a9abad' : '#d8d8d4'; g.fillRect(0, 0, w, h); const m = h * 0.055; g.beginPath(); g.rect(m, m, w - 2 * m, h - 2 * m); g.clip(); g.translate(m, m); const W = w - 2 * m, H = h - 2 * m; d.bg(g, W, H);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = d.topInk; g.font = `700 ${H * 0.19}px "Arial Narrow", Arial, sans-serif`; g.fillText(d.top, W / 2, H * 0.13, W * 0.62); if (d.foot) { g.fillStyle = d.footInk!; g.font = `700 ${H * 0.1}px "Arial Narrow", Arial, sans-serif`; g.fillText(d.foot, W / 2, H * 0.92, W * 0.62); }
  const big = `700 ${H * 0.6}px "Arial Narrow", "Helvetica Neue", Arial, sans-serif`, cx = d.name === 'UTAH' && d.foot === 'IN GOD WE TRUST' ? W * 0.59 : W / 2, room = cx > W / 2 ? W * 0.74 : W * 0.9; g.font = big; const tw = Math.min(g.measureText(no).width, 1e4), sx = Math.min(1, room / tw); g.save(); g.translate(cx, H * 0.54); g.scale(sx, 1); g.fillStyle = 'rgba(0,0,0,.28)'; g.fillText(no, H * 0.012, H * 0.018); g.fillStyle = d.ink; g.fillText(no, 0, 0); g.restore();
  // the year's stickers
  if (own !== 'police') { g.fillStyle = ['#e9c62c', '#d8442e', '#3f8f4d', '#3a6fc0'][Math.floor(r() * 4)]; g.fillRect(W * 0.885, H * 0.05, W * 0.085, H * 0.15); g.fillStyle = '#f5f5f2'; g.fillRect(W * 0.03, H * 0.05, W * 0.085, H * 0.15); }
  g.fillStyle = '#55585b'; for (const bx of [0.2, 0.8]) { g.beginPath(); g.arc(W * bx, H * 0.09, H * 0.032, 0, 7); g.fill(); } g.restore();
}
export const COLS = 8, ROWS = 8;
/** The last cells are the bosses', the legends' and the police's, the rest anybody's. */
const NAMED = ['boss1', 'boss2', 'boss3', 'boss4', 'boss5', 'boss6', 'legend', 'police'], N0 = COLS * ROWS - NAMED.length;
export const plateOf = (id: number, livery: string) => { const k = NAMED.indexOf(livery); return k >= 0 ? N0 + k : ((Math.imul(id + 7, 2654435761) >>> 8) % N0); };
const done = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
export function plateSheet(cell: number): THREE.CanvasTexture { const c = document.createElement('canvas'); c.width = COLS * cell; c.height = (ROWS * cell) / 2; const g = c.getContext('2d')!; for (let i = 0; i < COLS * ROWS; i++) drawPlate(g, (i % COLS) * cell, (Math.floor(i / COLS) * cell) / 2, cell, cell / 2, i * 31 + 5, NAMED[i - N0]); return done(c); }
export function ownPlate(seed: number, livery: string): THREE.CanvasTexture { const c = document.createElement('canvas'); c.width = 512; c.height = 256; drawPlate(c.getContext('2d')!, 0, 0, 512, 256, seed, NAMED.includes(livery) || slipOf(livery) ? livery : undefined); return done(c); }
