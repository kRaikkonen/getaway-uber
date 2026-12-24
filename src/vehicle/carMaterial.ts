// How a car looks. One vertex layout for every level of detail; a car is three draws: paint, everything solid, glass.
//   paint   pigment under lacquer: the pigment coat has aluminium flakes (a wide lobe, lighter facing you and darker at the edge,
//           glittering up close), the lacquer over it mirrors sharply with a breath of orange peel; liveries are film under the lacquer
//   solid   metalness, roughness and colour per vertex times the car's atlas; tyres get their tread and ribs, discs their rings;
//           lamp housings light up only where a bulb, a light guide or an LED is drawn (lampArt)
//   glass   coloured absorption plus a mirror that takes over at a grazing angle, laid over what is behind it
import * as THREE from 'three/webgpu';
import {
  Fn, abs, atan, attribute, cameraPosition, cameraViewMatrix, clamp, cos, dFdx, dFdy, dot, exp, float, floor, fract, fwidth, length, max, min, mix, modelWorldMatrix, normalGeometry, normalLocal, normalView, normalWorld, normalize, output,
  positionGeometry, positionViewDirection, positionWorld, reflectVector, select, sin, smoothstep, step, texture, transformNormalToView, uniform, uniformArray, varying, vec2, vec3, vec4,
} from 'three/tsl';
import { U } from '../render/kit';
import { snowOn, type SnowOpts } from '../render/snow';
import { K } from './carData';
import { SHEET } from './liveries';
import { FOG_TOP, LAMPS, LampArt, PANEL, bounds, drawLamps } from './lampArt';

const f: any = float, v2: any = vec2, v3: any = vec3, v4: any = vec4, T: any = texture, at: any = attribute;
export type Slot = 'paint' | 'solid' | 'glass';
/** Everything about a car that changes while it drives, as shader values; the player's are uniforms, the others' instance attributes. */
export interface Live {
  part: (i: any) => { pivot: any; steer: any; spin: any; /** radians about the car's long axis, where a wheel leans */ camber?: any };       // per wheel / caliper
  paint: any; metal: any; livery: (uv: any, dx: any, dy: any) => any; liveryOn: any;
  /** lamp levels: low, daytime, high, fog | tail, brake, reverse, siren */
  front: any; rear: any; damage: any; phase: any; q: any;
  /** the picture on the number plate */
  plate?: (uv: any) => any;
}
export const LUM = [26, 6.5, 30, 1.9, 7.5, 5, 9];

// ------------------------------------------------------------------ lamps: the drawn light sources
const lampTex = new Map<string, THREE.CanvasTexture>();
export function lampMap(model: string, W: number): THREE.CanvasTexture | null {
  const a = LAMPS[model], key = `${model}|${W}`; if (!a) return null; let t = lampTex.get(key); if (t) return t;
  const c = document.createElement('canvas'), k = W / PANEL.x, h0 = Math.round(PANEL.front * k), h1 = Math.round(PANEL.rear * k); c.width = W; c.height = h0 + h1; const g = c.getContext('2d')!;
  drawLamps(g, a.front, PANEL.front, PANEL.frontY0, 0, 0, W); drawLamps(g, a.rear, PANEL.rear, PANEL.y0, 0, h0, W);
  t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; lampTex.set(key, t); return t;
}
/** A car has gone: its drawing with it (another of the same kind that still stands somewhere has the picture made again). */
export function dropLamps(t: THREE.Texture | null) { for (const [k, v] of lampTex) if (v === t) lampTex.delete(k); t?.dispose(); }
/** art: per lamp function its colour (linear, luminance 1) */
export const lampColours = (a: LampArt) => [a.low, a.drl, a.high, a.tail, a.brake, a.reverse, a.fog ?? a.low].map((c, i) => new THREE.Vector3(...c).multiplyScalar(LUM[i]));
/** Light leaving the drawn sources at car-frame point p, towards the eye (c: how straight it looks into the lamp). */
function emission(map: THREE.Texture, col: any[], L: Live, p: any, isFront: any, facing: any, row?: { cell: any; cells: number }): any {
  const H = PANEL.front + PANEL.rear, u0: any = abs(p.x).div(PANEL.x), u: any = row ? u0.min(0.995).add(floor(row.cell.add(0.5))).div(row.cells) : u0;
  const vf: any = f(PANEL.front).sub(p.y.sub(PANEL.frontY0)).div(H), vr: any = f(PANEL.front + PANEL.rear).sub(p.y.sub(PANEL.y0)).div(H);
  const s: any = T(map, v2(u, select(isFront, vf, vr))).xyz.toVar();
  // nothing shows from behind the lamp
  const c: any = facing.clamp(0, 1), seen: any = smoothstep(-0.3, -0.05, facing), beam: any = c.pow(26).mul(0.86).add(c.mul(0.14)), wide: any = c.mul(0.6).add(0.4);
  const front: any = select(p.y.lessThan(FOG_TOP), col[6].mul(s.x.mul(wide).mul(L.front.w)), col[0].mul(s.x.mul(beam).mul(L.front.x)).add(col[1].mul(s.y.mul(wide).mul(L.front.y))).add(col[2].mul(s.z.mul(beam).mul(L.front.z))));
  const rear: any = col[3].mul(s.x.mul(wide).mul(L.rear.x)).add(col[4].mul(s.y.mul(wide).mul(L.rear.y))).add(col[5].mul(s.z.mul(wide).mul(L.rear.z)));
  return select(isFront, front, rear).mul(seen);
}

// ------------------------------------------------------------------ police bar: which cell flashes when (the same sum on the CPU: strobe())
/** cell: 0 red, 1 blue, 2 white, 3 amber; side -1 left .. 1 right */
export function strobe(t: number, phase: number, cell: number, side: number): number {
  const u = ((t * 1.45 + phase) % 1 + 1) % 1, v = (u + (cell === 1 ? 0.5 : cell === 2 ? 0.25 : 0) + (side > 0 ? 0 : 0.0)) % 1;
  return v < 0.34 && (v * 1000) % 115 < 72 ? 1 : 0;
}
const strobeNode = (phase: any, cell: any): any => { const v: any = fract((U.time as any).mul(1.45).add(phase).add(select(cell.lessThan(0.5), f(0), select(cell.lessThan(1.5), f(0.5), f(0.25))))); return select(v.lessThan(0.34).and(v.mul(1000).mod(115).lessThan(72)), f(1), f(0)); };

const hash3: any = Fn(([p]: [any]) => { const q: any = fract(p.mul(v3(0.1031, 0.103, 0.0973))).toVar(); q.addAssign(dot(q, q.yxz.add(33.33))); return fract(q.xxy.add(q.yxx).mul(q.zyx)); });
const noise3: any = Fn(([p]: [any]) => {
  const i: any = floor(p), w: any = fract(p), s: any = w.mul(w).mul(w.mul(-2).add(3)), h = (x: number, y: number, z: number): any => hash3(i.add(v3(x, y, z))).x;
  return mix(mix(mix(h(0, 0, 0), h(1, 0, 0), s.x), mix(h(0, 1, 0), h(1, 1, 0), s.x), s.y), mix(mix(h(0, 0, 1), h(1, 0, 1), s.x), mix(h(0, 1, 1), h(1, 1, 1), s.x), s.y), s.z);
});

export interface CarMatOpts {
  live: Live; atlas: THREE.Texture | null; paintTex?: THREE.Texture | null; lamps: THREE.Texture | null; colours: any[]; near: boolean; radius: any;
  /** instanced cars: root position and turn (quaternion) */
  root?: { pos: any; quat: any; y: any };
  /** instanced cars: `lamps` is a row of cells, one per model */
  lampCell?: { cell: any; cells: number };
  /** the far cars: a vertex as four words of a storage buffer instead of attributes */
  pull?: any;
  /** brake discs glowing, 0..1 */
  heat?: any;
  /** cut-glass reflectors behind the tail lamps' red cover, for a model whose own are flat */
  crystal?: boolean;
}
const rotQ = (q: any, v: any): any => { const t: any = q.xyz.cross(v).mul(2); return v.add(t.mul(q.w)).add(q.xyz.cross(t)); };

/** A material for one slot; slot 'all': LOD1, everything opaque in one draw. */
export function carMaterial(slot: Slot | 'all', o: CarMatOpts): THREE.MeshPhysicalNodeMaterial | THREE.MeshStandardNodeMaterial {
  const L = o.live, coated = slot === 'paint' || slot === 'all', m: any = coated ? new THREE.MeshPhysicalNodeMaterial() : new THREE.MeshStandardNodeMaterial();
  m.name = 'car_' + slot; m.userData.mirrors = true; m.shadowSide = THREE.DoubleSide; 
  let par: any, col: any, posG: any, nrmG: any;
  if (o.pull) {
    const w: any = o.pull, s16 = (v: any): any => f(v.shiftLeft(16).toInt().shiftRight(16)).div(32767), s8 = (v: any): any => f(v.toInt().shiftRight(24)).div(127), u8 = (v: any, k: number): any => f(v.shiftRight(k).bitAnd(255)).div(255);
    posG = v3(s16(w.x), f(w.x.toInt().shiftRight(16)).div(32767), s16(w.y)); nrmG = normalize(v3(s8(w.y.shiftLeft(8)), s8(w.y), s8(w.w))); col = v4(u8(w.z, 0), u8(w.z, 8), u8(w.z, 16), u8(w.z, 24)); par = v4(u8(w.w, 0), u8(w.w, 8), f(w.w.shiftRight(16).bitAnd(15)).div(255), f(w.w.shiftRight(20).bitAnd(15)).div(255));
  } else { par = at('par', 'vec4'); col = at('col', 'vec4'); posG = positionGeometry; nrmG = normalGeometry; }
  // ---- vertex: wheels turn and steer about their axles
  const lp: any = posG.mul(L.q), id: any = par.w.mul(255).add(0.5).toInt();
  const pose: any = Fn(() => {
    const P = L.part(id), cs: any = P.spin, st: any = P.steer, n: any = nrmG;
    const cc: any = P.camber && cos(P.camber), sc: any = P.camber && sin(P.camber);
    const rot = (v: any): any => { let a: any = v3(v.x, v.y.mul(cs.x).sub(v.z.mul(cs.y)), v.y.mul(cs.y).add(v.z.mul(cs.x))); if (cc) a = v3(a.x.mul(cc).sub(a.y.mul(sc)), a.x.mul(sc).add(a.y.mul(cc)), a.z); return v3(a.x.mul(st.x).add(a.z.mul(st.y)), a.y, a.z.mul(st.x).sub(a.x.mul(st.y))); };
    const p: any = rot(lp).add(P.pivot), q: any = rot(n); normalLocal.assign(o.root ? rotQ(o.root.quat, q) : q); return o.root ? rotQ(o.root.quat, p).add(o.root.pos) : p;
  });
  m.positionNode = pose();
  // (at most 16 numbers of four go to the fragment, and three wants some of them: packed)
  const V0: any = varying(v4(lp, par.z.mul(255))), V2: any = varying(v4(par.xy, step(0.5, par.w.mul(255)).mul(step(par.w.mul(255), 8.5)), o.radius)), V3: any = varying(nrmG), vp: any = V0.xyz, kind: any = V0.w, wheel: any = V2.z, radius: any = V2.w, ahead: any = varying(o.root ? rotQ(o.root.quat, v3(0, 0, -1)) : (modelWorldMatrix as any).mul(v4(0, 0, -1, 0)).xyz);
  const is = (k: number): any => abs(kind.sub(k)).lessThan(0.5);
  const vcol: any = varying(col), base: any = vcol.xyz.pow(2.2), nv: any = clamp(dot(normalView, positionViewDirection), 0, 1), vpar: any = V2.xy;
  const uvA: any = o.pull ? v2(0) : at('uv', 'vec2').toVarying(), toEye: any = normalize((cameraPosition as any).sub(positionWorld));

  // ---- the sky a point sees: baked, plus the dark road under a reflection that goes down beside the car, plus the arch over a wheel
  const down: any = max(reflectVector.y.negate(), 0.02), reach: any = max(positionWorld.y.sub((modelWorldMatrix as any).mul(v4(0, 0, 0, 1)).y), 0.05);
  const run: any = (o.root ? max(vp.y, 0.05) : reach).div(down).mul(length(reflectVector.xz)), under: any = mix(f(0.25), f(1), smoothstep(0.05, 1.5, run)), look: any = mix(f(1), under, smoothstep(0, 0.25, reflectVector.y.negate()));
  const arch: any = Fn(() => { const y: any = positionWorld.y.sub(o.root ? o.root.y : (modelWorldMatrix as any).mul(v4(0, 0, 0, 1)).y).sub(radius); return smoothstep(0.05, 0.26, y).mul(0.72).oneMinus(); })();
  const ao: any = vcol.w.mul(select(wheel.greaterThan(0.5), arch, f(1)));

  // snow lies on bonnet, roof and boot, not on wheels or in the cabin (where little sky is seen)
  const white: SnowOpts = { four: true, at: vp.mul(1.6).add(37), hold: smoothstep(0.5, 0.8, vcol.w).mul(wheel.oneMinus()).mul(0.92) };
  // ---- liveries: film laid on from the sides and from above; nose and tail carry on what the side ends with, all the way round
  const film = (): any => {
    const n: any = V3, side: any = length(n.xz).greaterThan(abs(n.y).mul(0.8)).or(vp.y.lessThan(0.62)).or(vp.y.lessThan(1).and(abs(vp.x).greaterThan(0.66))), left: any = vp.x.lessThan(0), k = 1 / SHEET.len, sh = SHEET.sideH * k;
    const x: any = select(left, vp.z, vp.z.negate()).mul(k).add(0.5), y: any = f(SHEET.y0 + SHEET.sideH).sub(vp.y).mul(k);
    const u: any = select(side, v2(x, select(left, y, y.add(sh))), v2(vp.z.mul(k).add(0.5), vp.x.add(SHEET.topW / 2).mul(k).add(2 * sh)));
    const inside: any = select(side, step(0, y).mul(step(y, sh)), step(abs(vp.x), SHEET.topW / 2)).mul(L.liveryOn); const span = (d: any): any => select(side, d.zy, d.zx).mul(k), t: any = L.livery(u, span(dFdx(vp)), span(dFdy(vp))).toVar();   // (its own derivatives: the sheet jumps where two views meet)
    return v4(t.xyz, t.w.mul(inside).mul(select(side, f(1), step(0.4, n.y))));
  };
  // knocks: long scratches and rubbed-through patches where a car gets hit, more of them the worse it is
  const scuffs = (): any => { const patch: any = noise3(vp.mul(v3(2.3, 3.1, 2.3)).add(7)), low: any = smoothstep(1.05, 0.35, vp.y).mul(0.12).add(smoothstep(1.2, 2.3, abs(vp.z)).mul(0.2)), where: any = smoothstep(0.02, 0.22, patch.add(low).sub(f(1.02).sub(L.damage.mul(0.42)))), lines: any = noise3(vp.mul(v3(14, 95, 9)).add(v3(0, vp.z.mul(30), 0))), rub: any = noise3(vp.mul(v3(38, 60, 38))); return where.mul(smoothstep(0.5, 0.62, lines).max(smoothstep(0.62, 0.74, rub.add(where.mul(0.12))))).mul(smoothstep(0.05, 0.3, L.damage)); };

  const paintIn = (): any => {
    const a3: any = o.paintTex ? T(o.paintTex, uvA).xyz : slot === 'all' ? base : v3(1), fl: any = film().toVar(), sc: any = scuffs().toVar();
    const metal: any = L.metal.mul(fl.w.oneMinus()).toVar(), flop: any = mix(f(1), mix(f(0.3), f(1.3), nv.pow(1.5)), metal);
    let c: any = mix(L.paint.mul(a3), fl.xyz.mul(0.92), fl.w).mul(flop), nn: any = null;
    if (o.near) {
      // flakes: cells of half a millimetre each tilted its own way, blending into twice the size with distance, gone when smaller than a pixel
      const P: any = vp.div(0.0005), px: any = length(fwidth(P)).max(0.01), lod: any = px.mul(0.9).max(1).log2(), l0: any = floor(lod), cell = (q: any): any => hash3(floor(P.div(q.exp2())).add(17));
      const h: any = mix(cell(l0), cell(l0.add(1)), fract(lod)).toVar(), fade: any = smoothstep(3.4, 0.4, lod).mul(metal);
      nn = normalize(normalView.add((transformNormalToView as any)(h.sub(0.5)).mul(fade.mul(0.07)))); c = c.mul(f(1).add(h.x.sub(0.5).mul(fade).mul(0.13)));
    }
    const primer: any = mix(v3(0.16, 0.16, 0.165), v3(0.05, 0.045, 0.04), smoothstep(0.4, 0.7, noise3(vp.mul(40)))); c = mix(c, primer, sc.mul(0.85));
    return { c, metal: metal.mul(0.9).mul(sc.oneMinus()), rough: mix(mix(f(0.5), f(0.3), metal), f(0.7), sc), coat: sc.mul(0.85).oneMinus(), nn };
  };
  // orange peel: waves of a few millimetres in the lacquer
  const peel = (): any => { const p: any = vp.mul(420), w: any = v3(sin(p.x.add(sin(p.z.mul(0.7)).mul(1.7))).mul(sin(p.y.mul(0.83))), sin(p.y.mul(1.1).add(sin(p.x.mul(0.6)).mul(1.3))), sin(p.z.mul(0.93).add(sin(p.y.mul(0.8)).mul(1.9)))); return normalize(normalView.add((transformNormalToView as any)(w).mul(f(0.0045).mul(smoothstep(1.6, 0.4, length(fwidth(p))))))); };

  // ---- the solids
  const solidIn = (): any => {
    const tx: any = o.atlas ? T(o.atlas, uvA) : v4(1), tyre: any = is(K.tyre);
    let c: any = base.mul(tx.xyz).mul(select(tyre, f(2.4), f(1))), rough: any = vpar.y, metal: any = select(is(K.bar), f(0), vpar.x), e: any = v3(0), bump: any = f(1);
    if (slot !== 'all' || o.near) {
      const r: any = length(vp.yz), a: any = atan(vp.y, vp.z), onTread: any = smoothstep(radius.mul(0.955), radius.mul(0.985), r), x: any = vp.x.mul(1000);
      const groove: any = smoothstep(4.2, 2.6, abs(abs(x).sub(27))).max(smoothstep(4.2, 2.6, abs(abs(x).sub(62)).add(1))).max(smoothstep(4, 2.4, abs(x))), sipe: any = smoothstep(0.1, 0.045, abs(fract(a.mul(11.459).add(abs(x).mul(0.012))).sub(0.5))).mul(smoothstep(30, 38, abs(x)));
      const rib: any = sin(r.mul(1700)).mul(0.5).add(0.5).mul(smoothstep(radius.mul(0.8), radius.mul(0.84), r)).mul(smoothstep(radius.mul(0.96), radius.mul(0.93), r)), fade: any = smoothstep(9, 2.5, length(fwidth(vp)).mul(1000));
      bump = select(tyre, f(1).sub(groove.max(sipe).mul(onTread).mul(0.8).mul(fade)).sub(rib.mul(0.25).mul(fade)), f(1)); c = c.mul(bump);
      const ring: any = sin(r.mul(2600)).mul(sin(r.mul(913).add(1))).mul(0.5).add(0.5), dsc: any = is(K.disc); rough = select(dsc, rough.add(ring.mul(0.16).mul(fade)), rough);
      if (o.heat) e = e.add(v3(1, 0.13, 0.012).mul(select(dsc.and(r.greaterThan(radius.mul(0.3))), o.heat.mul(o.heat).mul(1.6), f(0))));
    }
    // wet tyres and plastics shine a little; interiors sit behind dark glass
    rough = mix(rough, rough.mul(0.6), (U.wet as any).mul(select(tyre, f(1), f(0.35)))); 
    if (o.lamps) { const lf: any = is(K.lampF), lr: any = slot === 'all' ? is(K.lampR).or(is(K.redlens)) : is(K.lampR), dir: any = dot(normalize(ahead), toEye).mul(select(lf, f(1), f(-1))); e = e.add(select(lf.or(lr), emission(o.lamps, o.colours, L, vp, lf, dir, o.lampCell), v3(0))); }
    if (L.plate && !o.pull) { const pl: any = is(K.plate); c = select(pl, L.plate(v2(vcol.x, vcol.y.oneMinus())).xyz.mul(0.92), c); rough = select(pl, f(0.34), rough); metal = select(pl, f(0), metal); e = e.add(select(pl, L.plate(v2(vcol.x, vcol.y.oneMinus())).xyz.mul(L.rear.x.mul(0.35)), v3(0))); }   // (two small lamps over it, with the tail lamps)
    if (o.crystal) { const lr: any = is(K.lampR).and(vp.z.greaterThan(1.75)); metal = select(lr, f(0.92), metal); rough = select(lr, f(0.16), rough); c = select(lr, v3(0.85, 0.035, 0.022).mul(base.x.mul(0.5).add(0.6)), c); }
    // the bar's LED modules: the cell in par.x
    e = e.add(select(is(K.bar), base.mul(46).mul(strobeNode(L.phase, vpar.x.mul(255))).mul(L.rear.w), v3(0)));
    return { c, rough, metal, e, alpha: tx.w };
  };

  if (slot === 'glass') {
    const window: any = is(K.window), red: any = is(K.redlens), fr: any = f(1).sub(nv).pow(5).mul(0.96).add(0.04), pass: any = select(window, f(0.52), select(red, f(o.crystal ? 0.74 : 0.38), f(0.92)));
    const lt: any = o.atlas ? T(o.atlas, uvA).xyz : v3(1);
    m.colorNode = v4(select(red, base.mul(lt).mul(o.crystal ? 0.45 : 1.4), v3(0.004, 0.005, 0.005)), 1); m.roughnessNode = f(0.03); m.metalnessNode = f(0); m.aoNode = vcol.w.max(0.35).mul(look);
    if (o.lamps) { const dir: any = dot(normalize(ahead), toEye).negate(); m.emissiveNode = select(red.and(vp.z.greaterThan(1.2)), emission(o.lamps, o.colours, L, vp, f(0).greaterThan(1), dir), v3(0)); }
    // dirt and wiped arcs would go here; the edge of the glass is thicker, so darker
    const thru: any = pass.pow(f(1).div(nv.max(0.3))).mul(fr.oneMinus());
    m.outputNode = v4((output as any).xyz, f(1).sub(thru)); m.transparent = true; m.depthWrite = false; m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor; return m;
  }
  if (slot === 'paint') {
    m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -2;   // some models lay an inner panel exactly on the painted one
    const p = paintIn(); m.colorNode = v4(p.c, 1); m.metalnessNode = p.metal; m.roughnessNode = p.rough; if (p.nn) m.normalNode = p.nn; m.clearcoatNode = p.coat; m.clearcoatRoughnessNode = f(0.035).add(p.coat.oneMinus().mul(0.4)); if (o.near) m.clearcoatNormalNode = peel();
    m.aoNode = ao.mul(mix(f(1), look, 0.85)); return snowOn(m, white);
  }
  const s = solidIn();
  if (slot === 'solid') {
    if (o.crystal) {
      // little pyramids, 11 mm wide, set 14 mm behind the cover: each throws a different piece of the surroundings back
      const eye: any = toEye.sub(normalWorld.mul(dot(toEye, normalWorld))), q: any = vp.sub(eye.mul(0.014)).div(0.011), cell: any = fract(q).sub(0.5), ax: any = step(abs(cell.x), abs(cell.y)), tilt: any = v3(ax.oneMinus().mul(cell.x.sign()), ax.mul(cell.y.sign()), 0).mul(0.42).mul(smoothstep(1.1, 0.35, length(fwidth(q))));
      m.normalNode = normalize(normalView.add(select(is(K.lampR).and(vp.z.greaterThan(1.75)), (transformNormalToView as any)(tilt), v3(0))));
    }
    m.colorNode = v4(s.c, s.alpha); m.alphaTest = 0.5; m.metalnessNode = s.metal; m.roughnessNode = s.rough; m.emissiveNode = s.e; m.aoNode = ao.mul(mix(f(1), look, 0.6)); return snowOn(m, white);
  }
  const p = paintIn(), pt: any = is(K.paint), win: any = is(K.window);
  m.colorNode = v4(select(pt, p.c, select(win, v3(0.006, 0.007, 0.008), s.c)), 1); m.metalnessNode = select(pt, p.metal, s.metal); m.roughnessNode = select(pt, p.rough, select(win, f(0.03), s.rough)); m.emissiveNode = select(pt, v3(0), s.e);
  m.clearcoatNode = select(pt, p.coat, f(0)); m.clearcoatRoughnessNode = f(0.05); m.aoNode = ao.mul(mix(f(1), look, 0.75)); return snowOn(m, white);
}
void atan; void cos; void exp; void min; void cameraViewMatrix; void normalWorld; void uniform; void uniformArray; void bounds;
