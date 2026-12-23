// Small shader helpers shared by the city's materials.
import { Fn, abs, varying, clamp, dot, float, floor, fract, fwidth, max, min, mix, smoothstep, vec2, vec3 } from 'three/tsl';
const f: any = float;
/** The same for the whole triangle, without rounding noise. */
export const flat = (n: any, name: string): any => (varying as any)(n, name).setInterpolation('flat', 'either');
/** 0..1 from a cell. */
export const hash2: any = Fn(([p]: any) => { const q: any = fract(vec3(p.x, p.y, p.x).mul(0.1031)).toVar(); q.addAssign(dot(q, vec3(q.y, q.z, q.x).add(33.33))); return fract(q.x.add(q.y).mul(q.z)); });
export const hash22: any = Fn(([p]: any) => { const q: any = fract(vec3(p.x, p.y, p.x).mul(vec3(0.1031, 0.103, 0.0973))).toVar(); q.addAssign(dot(q, vec3(q.y, q.z, q.x).add(33.33))); return fract(vec2(q.x.add(q.y).mul(q.z), q.x.add(q.z).mul(q.y))); });
export const noise2: any = Fn(([p]: any) => { const i: any = floor(p).toVar(), w: any = fract(p).toVar(), u: any = w.mul(w).mul(f(3).sub(w.mul(2))).toVar(); return mix(mix(hash2(i), hash2(i.add(vec2(1, 0))), u.x), mix(hash2(i.add(vec2(0, 1))), hash2(i.add(vec2(1, 1))), u.x), u.y); });
/** A painted line of half width w round 0, as much of the pixel as it covers; px: the coordinate's change per pixel. */
export const line = (d: any, w: any, px: any): any => clamp(f(w).sub(abs(d)).div(px).add(0.5), 0, 1).mul(min(f(w).mul(2).div(px), 1));
/** 1 inside [a, b]. */
export const band = (x: any, a: any, b: any, px: any): any => clamp(min(f(x).sub(a), f(b).sub(x)).div(px).add(0.5), 0, 1).mul(min(f(b).sub(a).div(px), 1));
/** A repeating stripe: 1 for on metres of every period, blending to its mean when small. */
export const dash = (x: any, period: any, on: any, px: any): any => { const t: any = fract(f(x).div(period)).mul(period), c: any = clamp(min(t, f(on).sub(t)).div(px).add(0.5), 0, 1); return mix(c, f(on).div(period), smoothstep(0.25, 0.8, f(px).div(period))); };
/** Joints of width w every period; they fade as they get thinner than a pixel. */
export const joint = (x: any, period: any, w: any, px: any): any => { const t: any = abs(fract(f(x).div(period).add(0.5)).sub(0.5)).mul(period); return clamp(f(w).mul(0.5).sub(t).div(max(px, 0.002)).add(0.5), 0, 1).mul(min(f(w).div(px), 1)); };
export const px1 = (x: any): any => max(fwidth(x), 1e-4);
export const sat = (x: any): any => clamp(x, 0, 1);
