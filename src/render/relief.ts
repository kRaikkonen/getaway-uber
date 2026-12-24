// What a wall's drawn depth does to the light. The walls are flat; facade.ts and landmarks/material.ts work out openings, sills, caps and joints per
// pixel and leave three numbers here, which lighting.ts reads for the same pixel. Every other material leaves them at 0 and is lit as before.
import { Vector4 } from 'three';
import { Fn, abs, clamp, dot, exp, float, floor, fract, fwidth, length, max, min, mix, property, select, sign, smoothstep, step, uniform, vec2, vec3 } from 'three/tsl';
import { LITE } from '../core/quality';
import { U } from './kit';
const f: any = float, v2: any = vec2, v3: any = vec3, sel: any = select;
/** Share of the sun kept away by the wall's own relief. */
export const SHADE: any = property('float', 'bShade');
/** Share of the sky and street light that does not reach into a recess. */
export const CAVE: any = property('float', 'bCave');
/** 1: a pane that mirrors the other side of the street. */
export const GLASS: any = property('float', 'bGlass');

/** Ways below the streets have no sky: the covered part of the nearest one (x0, z0, x1, z1); its ceiling's height, the place where daylight comes in (x, z), and how
 *  strong its lamps shine beside those of a street at night (a camera set for daylight sees them no brighter than that). lighting.ts sets both. */
export const DEN: any = uniform(new Vector4(1e6, 1e6, 1e6, 1e6)), DEN_AT: any = uniform(new Vector4(-1e4, 0, 0, 1));
/** 0 under the sky, more and more the further p lies inside such a way. */
export const indoors = (p: any): any => { const k: any = smoothstep(-0.25, 0.1, min(min(p.x.sub(DEN.x), DEN.z.sub(p.x)), min(p.z.sub(DEN.y), DEN.w.sub(p.z)))).mul(step(p.y, DEN_AT.x)); return k.mul(f(1).sub(exp(max(length(p.xz.sub(DEN_AT.yz)).sub(1), 0).div(-6)))); };
/** The sun as a wall sees it: metres along and up for every metre out of the wall. */
export const sunSlope = (Tn: any, N: any): any => { const z: any = max(dot(U.sunDir as any, N), 0.06); return clamp(v2(dot(U.sunDir as any, Tn), (U.sunDir as any).y).div(z), -5, 5); };
/** Tilt of the surface at the rounded edges of joints of width w every period. */
export const lean = (x: any, period: any, w: any, px: any): any => { const t: any = fract(f(x).div(period).add(0.5)).sub(0.5).mul(period), r: any = f(w).mul(1.1); return sign(t).negate().mul(smoothstep(r, r.mul(0.3), abs(t))).mul(clamp(r.div(max(px, 1e-4)).sub(0.4), 0, 1)); };

/** Colour and metalness that make three's metal model give a pane its diffuse d (the room behind) and its mirror r: two sheets of glass throw back a sixth and more, nearly untinted. */
export const pane = (d: any, tint: any, r: any): [any, any] => { const K: any = mix(v3(tint), v3(1, 1, 1), 0.6).mul(f(r).mul(0.8).add(0.055)).toVar(), c: any = d.add(K).toVar(); return [c, clamp(K.y.div(max(c.y, 1e-3)), 0, 0.97)]; };

const h1: any = Fn(([p]: any) => { const q: any = fract(v3(p.x, p.y, p.x).mul(v3(0.1031, 0.103, 0.0973))).toVar(); q.addAssign(dot(q, v3(q.y, q.z, q.x).add(33.33))); return fract(v2(q.x.add(q.y).mul(q.z), q.x.add(q.z).mul(q.y))); });
const vn: any = Fn(([p]: any) => { const i: any = floor(p).toVar(), w: any = fract(p).toVar(), u: any = w.mul(w).mul(f(3).sub(w.mul(2))).toVar(); return mix(mix(h1(i).x, h1(i.add(v2(1, 0))).x, u.x), mix(h1(i.add(v2(0, 1))).x, h1(i.add(v2(1, 1))).x, u.x), u.y); });
/** What a pane mirrors: houses, trees and sky across a street 26 m wide. It stands still in the world, so it slides over the glass as one drives by.
 *  p, n: the pane, dir: the mirrored ray, above: metres over the ground, V: open sky there, sky and street: the light from both, dome: the whole sky's light on something that lies open. */
export const across: any = (p: any, n: any, dir: any, above: any, V: any, sky: any, street: any, dome: any): any => {
  const ax: any = step(abs(n.z), abs(n.x)).toVar(), out: any = mix(abs(dir.z), abs(dir.x), ax).max(0.12), t: any = f(26).div(out).toVar(), hit: any = p.add(dir.mul(t)).toVar(), y: any = above.add(dir.y.mul(t)).toVar(), s: any = mix(hit.x, hit.z, ax).toVar();
  const face: any = mix(sign(dir.z), sign(dir.x), ax).toVar(), row: any = floor(mix(p.z, p.x, ax).div(60)).mul(2).add(face.mul(0.5)).add(ax.mul(17)).toVar(), px: any = clamp(max(fwidth(y), fwidth(s)), 0.12, 3).toVar();
  const c: any = floor(s.div(15)).toVar(), h: any = h1(v2(c, row)).toVar(), h2: any = h1(v2(c.add(41), row)).toVar(), x: any = fract(s.div(15)).mul(15).toVar(), gap: any = step(h.y, 0.2);
  const top: any = h.x.mul(h.x).mul(9).add(4.5).mul(f(1).sub(V).mul(3.2).add(1)).mul(f(1).sub(gap)).toVar(), wide: any = min(x, f(15).sub(x)).sub(h2.x.mul(1.4)).toVar();
  const house: any = clamp(top.sub(y).div(px).add(0.5), 0, 1).mul(clamp(wide.div(px).add(0.5), 0, 1)).toVar();
  // its light: the sun if it stands on that side, else what the street throws back
  const sun: any = max(mix((U.sunDir as any).z.mul(sign(dir.z)), (U.sunDir as any).x.mul(sign(dir.x)), ax).negate(), 0).toVar(), light: any = street.mul(1.4).add(dome.mul(V.mul(0.45).add(0.1))).add((U.sunColor as any).mul(sun).mul(0.26).mul(V.mul(0.8).add(0.2))).toVar();
  const stone: any = mix(mix(v3(0.46, 0.41, 0.34), v3(0.30, 0.14, 0.095), step(0.55, h2.y)), v3(0.30, 0.30, 0.31), step(0.82, h2.y));
  const bay: any = h2.x.mul(2.2).add(2.3), storey: any = h2.y.mul(1.1).add(3.2), cell: any = v2(x.div(bay), y.sub(0.4).div(storey)).toVar(), q: any = fract(cell).toVar(), sharp: any = smoothstep(1.3, 0.35, px), pq: any = v2(px.div(bay), px.div(storey)).toVar();
  const hole: any = clamp(f(0.2).add(h.x.mul(0.2)).sub(abs(q.x.sub(0.5))).div(pq.x).add(0.5), 0, 1).mul(clamp(f(0.26).sub(abs(q.y.sub(0.52))).div(pq.y).add(0.5), 0, 1)).mul(step(y, top.sub(0.9))).toVar(), room: any = h1(floor(cell).add(row.add(c.mul(3)))).toVar(), lit: any = step(room.x, 0.3).mul(U.night as any);
  const wall: any = mix(stone.mul(light).mul(LITE ? f(1) : vn(v2(s.mul(0.45), y.mul(0.3))).mul(0.3).add(0.85)), mix(dome.mul(0.22).add(street.mul(0.2)), stone.mul(light).mul(0.3), room.y.mul(0.6).add(0.3)), mix(f(0.22), hole, sharp)).add(v3(1, 0.68, 0.38).mul(hole).mul(lit).mul(0.3)).toVar();
  // trees along the kerb, nearer than the houses, and what shows low down between and behind everything
  const s3: any = s.add(face.mul(3)), k: any = floor(s3.div(9.5)), g: any = h1(v2(k.add(9), row.add(5))).toVar(), rad: any = g.y.mul(1.1).add(2.0), cx: any = fract(s3.div(9.5)).sub(0.5).mul(9.5).add(g.x.sub(0.5).mul(2.4)).toVar(), cy: any = y.sub(g.x.mul(1.4).add(4.4)).toVar(), leaf: any = (LITE ? vn(v2(s.mul(1.7), y.mul(1.8))) : vn(v2(s.mul(1.15), y.mul(1.25))).mul(0.62).add(vn(v2(s.mul(3.4), y.mul(3.7))).mul(0.38))).toVar();
  const here: any = step(0.45, fract(g.x.mul(7.7))), tree: any = max(clamp(rad.add(leaf.sub(0.5).mul(2.6)).sub(length(v2(cx, cy.mul(0.85)))).div(px.add(0.22)).add(0.5), 0, 1), clamp(f(0.16).sub(abs(cx)).div(px).add(0.5), 0, 1).mul(step(cy, 0))).mul(here).toVar();
  const green: any = mix(v3(0.075, 0.095, 0.03), v3(0.17, 0.115, 0.03), step(0.62, g.y)).mul(light).mul(leaf.mul(1.3).add(0.35)).mul(clamp(cy.mul(0.16).add(0.85), 0.45, 1.25)), low: any = clamp((LITE ? f(0.5) : vn(v2(s.mul(0.4), row))).mul(2.6).add(leaf).add(1.1).sub(y).div(px.add(0.15)).add(0.5), 0, 1);
  const far: any = smoothstep(0.35, -0.35, y), road: any = max(street, dome.mul(V).mul(0.22).add((U.sunColor as any).mul(max((U.sunDir as any).y, 0)).mul(0.035)));
  return mix(mix(mix(mix(sky, light.mul(v3(0.12, 0.125, 0.07)), low), wall, house), green, tree), road, sel(dir.y.greaterThan(0.25), f(0), far));
};
