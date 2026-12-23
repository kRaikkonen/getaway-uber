// One material for every building. A wall knows only how far along and how high a point is; the rest is worked out per pixel:
// bays and floors that fit the wall, openings cut to a real depth (their cheeks shift as one passes), blinds, and behind the
// glass a room with walls, ceiling, lamps and things in it.
import * as THREE from 'three/webgpu';
import {
  Fn, If, abs, attribute, cameraPosition, clamp, cross, dFdx, dFdy, dot, exp, float, floor, fract, int, ivec2, length, max, min, mix, normalize, positionWorld, select, smoothstep, step, texture, textureLoad, transformNormalToView, varying, vec2, vec3, vec4,
} from 'three/tsl';
import { LITE } from '../core/quality';
import { U } from '../render/kit';
import { CAVE, GLASS, SHADE, lean, pane as glassOf, sunSlope } from '../render/relief';
import { L, Tiles } from './textures';
import { PART } from './buildings';
import { house } from './pack';
import { band, flat, hash2, hash22, joint, px1 } from './tsl';

const f: any = float, v2: any = vec2, v3: any = vec3, tx: any = texture, sel: any = select, night: any = U.night, wetness: any = U.wet;
/** The table (houses.py, pack): bay m, floor m, window width and height (shares) | sill (share), depth m, panes across, transom | wall layer, tile m, mirror of the glass, share lit | glass colour, frame (0 dark .. 1 white)
 *  | style, seed, height, ground floor m | wall colour, seed | second colour, where it is | ground level, kind of front, crown, -.   Boards: letters r g b, board r | board g b, given */
/** How far away panes still mirror the street in full. */
const REACH = LITE ? 90 : 400;
export function facadeMaterial(T: Tiles, names: THREE.Texture, table: THREE.DataTexture) {
  const W = 128, m = new THREE.MeshStandardNodeMaterial();
  const fa: any = attribute('fa', 'vec4'), H0 = house(), id: any = flat(v3(H0.row, H0.part, fa.z), 'fId'), uw: any = varying(fa.xy, 'fUw'), ends: any = flat(v3(fa.y, fa.z, fa.w), 'fEnds'), flatC: any = flat(fa.xyz, 'fFlat'); m.positionNode = H0.at;
  const gn: any = varying(H0.normal, 'fN'), topV: any = varying(fa.z, 'fTop');
  const OUT: any = { rough: f(0.9).toVar('fRough'), metal: f(0).toVar('fMetal'), glow: v3(0).toVar('fGlow'), nor: v3(0).toVar('fNor') };

  m.colorNode = Fn(() => {
    const row: any = int(id.x).mul(8).toVar(), get = (k: number): any => { const i: any = row.add(k); return (textureLoad as any)(table, ivec2(i.mod(W), i.div(W))); }, part: any = id.y;
    const N: any = normalize(gn).toVar(), P: any = positionWorld, col: any = v3(0).toVar(), rough: any = f(0.85).toVar(), metal: any = f(0).toVar(), glow: any = v3(0).toVar(), nt: any = v3(0, 0, 1).toVar(), sh: any = f(0).toVar(), cave: any = f(0).toVar(), gls: any = f(0).toVar();   // sh, cave, gls: render/relief.ts; nt: normal in the wall's frame (along, up, out)
    const k: any = part.add(0.5).floor().toVar(), is = (a: number): any => abs(k.sub(a)).lessThan(0.5), on = (c: any): any => sel(c, f(1), f(0));
    const S0: any = get(0).toVar(), S1: any = get(1).toVar(), S2: any = get(2).toVar(), S3: any = get(3).toVar(), A: any = get(4).toVar(), B: any = get(5).toVar(), C2: any = get(6).toVar(), G: any = get(7).toVar(), yb: any = G.x.toVar();
    const u: any = uw.x.mul(655.35).sub(5).toVar(), v: any = P.y.sub(yb).toVar(), Lw: any = ends.x.mul(655.35).toVar(), topR: any = topV.mul(655.35).sub(60).sub(yb).toVar(), lowR: any = ends.z.mul(655.35).sub(60).sub(yb).toVar(), style: any = A.x.add(0.5).floor().toVar(), seed: any = A.y.toVar(), H: any = A.z.toVar(), gf: any = A.w.toVar(), base: any = B.xyz.toVar();
    const Tn: any = normalize(cross(v3(0, 1, 0), N).add(v3(1e-5, 0, 0))).toVar(), Vw: any = P.sub(cameraPosition).toVar(), dist: any = length(Vw).toVar();
    const wallish: any = k.lessThan(2.5).toVar();
    const down: any = normalize(N.xz.add(1e-5)).toVar(), uvw: any = sel(abs(N.y).lessThan(0.05), v2(u, v), sel(is(PART.slate), v2(P.x.mul(down.y).sub(P.z.mul(down.x)), dot(P.xz, down).div(max(N.y, 0.2)).negate()), P.xz)).toVar();
    const pu: any = px1(u).toVar(), pv: any = px1(v).toVar(), DX: any = dFdx(uvw).toVar(), DY: any = dFdy(uvw).toVar();
    // ---- the surface itself
    const layer: any = sel(wallish, S2.x, sel(is(PART.roof), f(L.roof), sel(is(PART.slate), f(L.slate), sel(is(PART.machine), f(L.metal), sel(is(PART.slab), f(L.concrete), sel(is(PART.brick), f(L.brick), f(L.plaster))))))).toVar(), size: any = sel(wallish, S2.y, sel(is(PART.slate), f(3.4), sel(is(PART.roof), f(4), f(2.4)))).toVar(), s1: any = f(1).div(size).toVar();
    const rel: any = T.rel(uvw.mul(s1), layer, DX.mul(s1), DY.mul(s1)).toVar(), sf: any = T.surf(uvw.mul(s1), layer, DX.mul(s1), DY.mul(s1)).toVar(), grime: any = tx(T.street, v2(u.add(seed.mul(77)), v).div(19)).z.toVar(), grime2: any = tx(T.street, v2(u.mul(1.7).add(seed.mul(31)), v.mul(0.13)).div(9)).z.toVar();
    const fade: any = smoothstep(110, 40, dist).toVar(); nt.assign(v3(sf.x, sf.y.negate(), 1).mul(v3(fade, fade, 1)).mul(v3(1.5, 1.5, 1)));
    col.assign(base.mul(rel).mul(grime.sub(0.5).mul(0.45).add(1))); rough.assign(clamp(sf.z.mul(0.45).add(0.5), 0, 1));

    If(wallish, () => {
      const S: any = sunSlope(Tn, N).toVar();
      const shop: any = on(is(PART.shop)).mul(step(1, gf)).toVar(), open: any = step(9.5, style).toVar(), house: any = step(2.5, style).mul(step(style, 5.5)).toVar();   // open: parking decks and the stadium, no glass
      const nf: any = max(floor(H.sub(gf).div(S0.y).add(0.45)), 1).toVar(), fh: any = mix(H.sub(gf).div(nf), S0.y, house).toVar(), ground: any = step(v, gf).toVar(), front: any = ground.mul(shop).toVar();
      { const w2: any = C2.w.add(0.5).floor(), c2: any = max(on(abs(w2.sub(1)).lessThan(0.5)).mul(step(v, max(gf, S0.y))), max(on(abs(w2.sub(3)).lessThan(0.5)).mul(step(H.sub(fh.mul(2)), v)), on(abs(w2.sub(4)).lessThan(0.5)).mul(step(min(u, Lw.sub(u)), 5)))).toVar(); c2.assign(max(c2, on(abs(w2.sub(6)).lessThan(0.5)).mul(step(max(H.sub(gf).mul(0.52), S0.y), v)))); base.assign(mix(base, C2.xyz, c2)); col.assign(mix(col, C2.xyz.mul(rel).mul(grime.sub(0.5).mul(0.45).add(1)), c2)); }
      const marg: any = min(f(0.45), Lw.mul(0.08)).toVar(), bw0: any = mix(S0.x, f(4.6), front).toVar(), nb: any = max(floor(Lw.sub(marg.mul(2)).div(bw0).add(0.5)), 1).toVar(), bay: any = Lw.sub(marg.mul(2)).div(nb).toVar();
      const cu: any = u.sub(marg).div(bay).toVar(), ci: any = floor(cu).toVar(), x: any = cu.sub(ci).mul(bay).toVar();
      const vf: any = v.sub(gf).div(fh).toVar(), fi: any = mix(floor(vf), f(-1), ground).toVar(), y: any = mix(v.sub(gf).sub(fi.mul(fh)), v, ground).toVar(), cellH: any = mix(fh, max(gf, 0.5), ground).toVar();
      const cid: any = v2(ci.add(seed.mul(911).floor()), fi.add(seed.mul(577).floor())).toVar(), h1: any = hash22(cid).toVar(), h2: any = hash22(cid.add(v2(37.7, 11.3))).toVar();
      // the opening
      const hd: any = house.mul(on(is(PART.shop))).mul(on(abs(ci.sub(floor(nb.mul(0.5)))).lessThan(0.5))).mul(on(abs(fi).lessThan(0.5))).mul(on(Lw.greaterThan(4))).toVar(), ww: any = mix(mix(bay.mul(S0.z), bay.mul(0.88), front), f(1.02), hd).toVar(), wx: any = bay.sub(ww).mul(0.5).toVar(), y0: any = mix(mix(cellH.mul(S1.x), f(0.28), front), f(0.5), hd).toVar(), y1: any = mix(mix(y0.add(cellH.mul(S0.w)), min(gf.sub(1.25), 3.0), front), f(2.6), hd).toVar(), dep: any = mix(S1.y, f(0.28), front).toVar();
      const door: any = front.mul(step(0.55, h1.x)).mul(on(ww.greaterThan(2.6))).toVar();
      { const gu: any = v2(dFdx(u), dFdy(u)), gt: any = v2(dFdx(topR), dFdy(topR)), sl: any = clamp(dot(gu, gt).div(max(dot(gu, gu), 1e-12)), -3, 3).toVar(), at = (e: any): any => topR.add(sl.mul(marg.add(ci.mul(bay)).add(e).sub(u))); topR.assign(sel(abs(sl).greaterThan(0.02), min(at(wx), at(wx.add(ww))), topR)); }   // under a gable: how high the wall is over this very window
      const inRow: any = step(-0.5, ci).mul(step(ci, nb.sub(0.5))).mul(step(0, y)).mul(step(v, H.sub(0.05))).mul(step(-0.5, fi.add(ground))).mul(on(k.lessThan(1.5))).mul(f(1).sub(ground.mul(f(1).sub(shop)).mul(step(1, gf)).mul(step(0.5, h1.y)))).mul(f(1).sub(house.mul(step(0.80, h2.x)).mul(f(1).sub(hd)))).mul(on(Lw.greaterThan(1.7))).mul(step(0.02, S0.z)).mul(step(lowR.add(0.12), v.sub(y).add(y0))).mul(step(v.sub(y).add(y1), topR.sub(0.12))).toVar();
      const win: any = band(x, wx, wx.add(ww), pu).mul(band(y, y0, y1, pv)).mul(inRow).toVar();
      // eye ray in the wall's frame, going in
      const D: any = normalize(v3(dot(Vw, Tn), Vw.y, dot(Vw, N).negate())).toVar(), dz: any = max(D.z, 0.08).toVar(), nearF: any = smoothstep(170, 90, dist).toVar();
      const q: any = v2(x, y).add(D.xy.div(dz).mul(dep).mul(nearF)).toVar();                                 // where the ray meets the glass
      const pane: any = band(q.x, wx, wx.add(ww), pu).mul(band(q.y, y0, y1, pv)).toVar();
      // ---- wall: piers, bands, stains
      const isGlassW: any = step(style, 0.5).toVar(); col.assign(mix(col, C2.xyz.mul(rel), max(on(abs(C2.w.sub(2)).lessThan(0.5)).mul(band(x, wx, wx.add(ww), pu)), max(on(abs(C2.w.sub(5)).lessThan(0.5)).mul(f(1).sub(band(x, wx, wx.add(ww), pu))), on(abs(C2.w.sub(7)).lessThan(0.5)).mul(step(ci.add(3).mod(3), 0.5)))).mul(f(1).sub(front))));
      col.mulAssign(mix(f(1), f(0.80).add(smoothstep(0.0, 1.5, v).mul(0.20)), f(1)).mul(f(1).sub(smoothstep(0.48, 0.70, grime2).mul(smoothstep(H.sub(4.5), H, v)).mul(0.30))));           // damp foot, streaks from the top
      const under: any = band(x, wx.sub(0.1), wx.add(ww).add(0.1), f(0.12)).mul(inRow).mul(smoothstep(0, 0.02, y0.sub(y))).mul(exp(y.sub(y0).mul(1.6))).mul(f(1).sub(front)).toVar(); col.mulAssign(f(1).sub(under.mul(grime2.mul(0.75)).mul(0.65)));
      const stoneJ: any = on(abs(style.sub(7)).lessThan(0.5)).add(on(abs(style.sub(1)).lessThan(0.5)).mul(step(0.5, fract(seed.mul(7))))).toVar();   // ashlar joints
      col.mulAssign(f(1).sub(max(joint(v, 0.62, 0.016, pv), joint(u.add(step(0.5, fract(v.div(1.24))).mul(0.65)), 1.3, 0.016, pu)).mul(0.42).mul(stoneJ)));
      nt.addAssign(v3(lean(u.add(step(0.5, fract(v.div(1.24))).mul(0.65)), 1.3, 0.03, pu), lean(v, 0.62, 0.03, pv), 0).mul(0.8).mul(stoneJ));
      const proud = (a: any, b: any): any => band(a, wx.sub(0.14), wx.add(ww).add(0.14), pu).mul(max(band(b, y1, y1.add(0.26), pv), band(b, y0.sub(0.15), y0, pv))), proudOn: any = inRow.mul(f(1).sub(front)).mul(f(1).sub(isGlassW)).mul(f(1).sub(open)).mul(on(abs(style.sub(8)).greaterThan(0.5))).toVar();
      const lintel: any = proud(x, y).mul(inRow).mul(f(1).sub(front)).mul(f(1).sub(isGlassW)).mul(f(1).sub(open)).mul(on(abs(style.sub(8)).greaterThan(0.5))).toVar();
      const trimC: any = mix(base.mul(0.55).add(v3(0.16, 0.15, 0.13)), v3(0.55, 0.54, 0.5), house).toVar(); col.assign(mix(col, trimC.mul(grime.mul(0.4).add(0.8)), lintel.mul(0.9)));
      const casing: any = band(x, wx.sub(0.11), wx.add(ww).add(0.11), pu).mul(band(y, y0.sub(0.13), y1.add(0.13), pv)).mul(house).mul(inRow).toVar(); col.assign(mix(col, v3(0.56, 0.55, 0.52).mul(mix(f(1), f(0.35), step(0.7, B.w))), casing));
      // heads and sills stand 5 cm proud and throw a shadow, roof edges more; a sliver of shade lies under every one of them, sun or not
      sh.assign(max(proud(x.add(S.x.mul(0.05)), y.add(S.y.mul(0.05))).mul(proudOn).mul(f(1).sub(lintel)), sh)); cave.assign(proud(x, y.add(0.07)).mul(proudOn).mul(f(1).sub(lintel)).mul(0.3));
      const tt: any = topR.sub(v).toVar(), eave: any = mix(f(0.07), f(0.32), house).toVar(); sh.assign(max(sh, smoothstep(0.03, -0.03, tt.sub(eave.mul(S.y))).mul(step(0.02, S.y)))); cave.assign(max(cave, exp(max(tt, 0).div(eave.mul(1.5)).negate()).mul(0.5)));
      // flat roofs: a metal coping along the top, soot under it; plaster and concrete: control joints at every second pier and every floor
      const flatR: any = f(1).sub(house).mul(step(3, H)).toVar(), coping: any = flatR.mul(clamp(f(0.2).sub(tt).div(pv).add(0.5), 0, 1)).toVar(); sh.assign(max(sh, flatR.mul(f(1).sub(coping)).mul(smoothstep(0.03, -0.03, tt.sub(0.2).sub(S.y.mul(0.06)))).mul(step(0.02, S.y))));
      col.mulAssign(f(1).sub(flatR.mul(exp(max(tt.sub(0.2), 0).mul(-1.1))).mul(grime2.mul(0.8)).mul(0.4))); col.assign(mix(col, base.mul(0.35).add(v3(0.10, 0.10, 0.098)), coping.mul(0.9))); rough.assign(mix(rough, f(0.42), coping)); metal.assign(mix(metal, f(0.35), coping)); nt.assign(mix(nt, v3(0, 0.12, 1), coping));
      const cast: any = max(on(abs(S2.x.sub(L.concrete)).lessThan(0.5)), on(abs(S2.x.sub(L.plaster)).lessThan(0.5))).mul(f(1).sub(house)).mul(f(1).sub(isGlassW)).mul(f(1).sub(front)).mul(f(1).sub(coping)).toVar(), jw: any = bay.mul(sel(bay.lessThan(3.6), f(2), f(1)));
      col.mulAssign(f(1).sub(max(joint(u.sub(marg), jw, 0.02, pu), joint(v.sub(gf), fh, 0.02, pv)).mul(0.38).mul(cast))); nt.addAssign(v3(lean(u.sub(marg), jw, 0.035, pu), lean(v.sub(gf), fh, 0.035, pv), 0).mul(0.7).mul(cast));
      { const tone: any = hash22(v2(floor(u.sub(marg).div(jw)), floor(v.sub(gf).div(fh)).add(seed.mul(300)))).x; col.mulAssign(tone.sub(0.5).mul(0.1).mul(cast).add(1)); }   // every panel cured a little differently
      const splash: any = exp(max(v, 0).mul(-2.6)).mul(grime.mul(0.9).add(0.25)).mul(f(1).sub(front)).toVar(); col.assign(mix(col, col.mul(v3(0.62, 0.56, 0.48)), splash.min(0.8))); rough.assign(mix(rough, f(0.95), splash.min(1)));
      const slabB: any = on(abs(style.sub(8)).lessThan(0.5)).mul(joint(v.sub(gf), fh, 0.05, pv)).toVar(); col.mulAssign(f(1).sub(slabB.mul(0.5)));
      col.assign(mix(col, v3(0.27, 0.26, 0.235).mul(grime.mul(0.7).add(0.6)), house.mul(smoothstep(0.52, 0.5, v))));   // foundation
      // curtain walls: dark glass between the floors, thin metal
      const span: any = isGlassW.mul(f(1).sub(win)).mul(step(gf.mul(shop), v)).mul(on(k.lessThan(1.5))).toVar(), glassC: any = S3.xyz.mul(mix(v3(1), mix(v3(0.78, 0.95, 0.92), v3(1.05, 0.9, 0.72), step(0.72, B.w)), step(0.4, B.w))).toVar();
      const finAt = (a: any, b: any): any => max(joint(a.sub(marg), bay, 0.07, pu), joint(b.sub(gf), fh, 0.09, pv)).mul(isGlassW), fin: any = finAt(u, v).toVar(), finS: any = finAt(u.add(S.x.mul(0.09)), v.add(S.y.mul(0.09))).mul(f(1).sub(fin)).mul(smoothstep(150, 90, dist)).toVar();
      col.assign(mix(col, mix(glassC.mul(0.16), base.mul(1.2), fin), span)); rough.assign(mix(rough, mix(f(0.16), f(0.45), fin), span)); metal.assign(mix(metal, mix(f(0.55), f(0.6), fin), span)); nt.assign(mix(nt, v3(0, 0, 1), max(span, win))); gls.assign(span.mul(f(1).sub(fin))); sh.assign(mix(sh, finS, span)); cave.mulAssign(f(1).sub(span));
      // name band over the shops
      const sb: any = front.mul(band(y, gf.sub(1.1), gf.sub(0.12), pv)).mul(on(k.lessThan(1.5))).toVar(), sbC: any = base.mul(0.8).toVar(); col.assign(mix(col, sbC.mul(grime.mul(0.5).add(0.75)), sb)); rough.assign(mix(rough, f(0.6), sb));

      If(win.greaterThan(0.004), () => {
        // the cheeks of the opening
        const side: any = max(on(q.x.lessThan(wx)), on(q.x.greaterThan(wx.add(ww)))).toVar(), low: any = on(q.y.lessThan(y0)).toVar(), cheek: any = mix(col, trimC, 0.35).mul(mix(f(0.88), f(1.05), low)).toVar();
        // where the eye's ray ends, and whether the way from there to the sun leaves through the opening
        const E: any = D.xy.div(dz).mul(nearF).toVar(), away = (d: any, lo: any, hi: any, a: any): any => sel(d.greaterThan(0), hi.sub(a), a.sub(lo)).div(max(abs(d), 1e-3)), hd2: any = clamp(min(away(E.x, wx, wx.add(ww), x), away(E.y, y0, y1, y)), 0, dep).toVar(), hx: any = v2(x, y).add(E.mul(hd2)).toVar(), sx: any = hx.add(S.mul(hd2)).toVar(), sft: any = hd2.mul(0.09).add(0.012).toVar();
        const wsh: any = f(1).sub(band(sx.x, wx, wx.add(ww), max(pu, sft)).mul(band(sx.y, y0, y1, max(pv, sft)))).toVar(), rim: any = min(min(hx.x.sub(wx), wx.add(ww).sub(hx.x)), min(hx.y.sub(y0), y1.sub(hx.y))).toVar(), wcave: any = mix(mix(mix(f(0.6), f(0.42), side), f(0.3), low).mul(hd2.div(max(dep, 0.02)).mul(0.6).add(0.4)), exp(rim.mul(-9)).mul(0.55).add(0.08), pane).toVar(), wgl: any = f(0).toVar();
        const wc: any = cheek.toVar(), wr: any = f(0.85).toVar(), wm: any = f(0).toVar(), wg: any = v3(0).toVar(), wn: any = mix(v3(0, on(q.y.greaterThan(y1)).negate(), 0.2), v3(sel(q.x.lessThan(wx), f(1), f(-1)), 0, 0.2), side).add(v3(0, low, 0)).toVar();
        If(pane.greaterThan(0.01), () => {
          const px2: any = q.x.sub(wx).toVar(), py: any = q.y.sub(y0).toVar(), wh: any = y1.sub(y0).toVar(), panes: any = mix(max(S1.z, 1), f(2), front).toVar();
          // frame and bars
          const fw: any = mix(f(0.055), f(0.06), front).toVar(), dx: any = min(px2, ww.sub(px2)).toVar(), dy: any = min(py, wh.sub(py)).toVar(), pw: any = ww.div(panes), bar: any = joint(px2, pw, 0.055, pu).toVar(), tr: any = line2(py, wh.mul(mix(f(0.52), f(0.80), front)), pv).mul(max(S1.w, front)).toVar();
          const lip: any = clamp(max(fw.sub(dx).div(pu).add(0.5), fw.sub(dy).div(pv).add(0.5)), 0, 1).toVar(), frame: any = max(lip, max(bar, tr)).mul(f(1).sub(open)).toVar();
          // ---- the room
          const rw: any = mix(bay.mul(mix(f(1), f(2), step(bay, 2.4))), bay, front).toVar(), rx: any = mix(x.add(sel(bay.lessThan(2.4), ci.mod(2).mul(bay), f(0))), x, front).add(D.x.div(dz).mul(dep).mul(nearF)).toVar(), rid: any = sel(bay.lessThan(2.4).and(front.lessThan(0.5)), v2(floor(cid.x.div(2)).mul(2), cid.y), cid).toVar(), rh: any = hash22(rid.add(v2(5.1, 71.7))).toVar(), rh2: any = hash22(rid.add(v2(91.3, 3.9))).toVar();
          const rd: any = mix(mix(f(3.4), f(6.5), rh.x), f(8), max(front, open)).toVar(), ch: any = cellH.sub(0.28).toVar(), o: any = v3(clamp(rx, 0.01, rw.sub(0.01)), clamp(q.y, 0.02, ch.sub(0.01)), 0).toVar();
          const tX: any = sel(D.x.greaterThan(0), rw.sub(o.x), o.x).div(max(abs(D.x), 1e-3)).toVar(), tY: any = sel(D.y.greaterThan(0), ch.sub(o.y), o.y).div(max(abs(D.y), 1e-3)).toVar(), tZ: any = rd.div(dz).toVar(), t: any = min(tX, min(tY, tZ)).toVar(), hp: any = o.add(D.mul(t)).toVar();
          const onBack: any = on(tZ.lessThanEqual(min(tX, tY))).toVar(), onY: any = on(tY.lessThan(min(tX, tZ))).toVar(), ceil: any = onY.mul(on(D.y.greaterThan(0))).toVar(), flo: any = onY.sub(ceil).toVar();
          const wallC: any = mix(mix(v3(0.55, 0.50, 0.42), v3(0.42, 0.46, 0.46), rh2.x), v3(0.5, 0.3, 0.2), step(0.86, rh2.y)).toVar(), rc: any = mix(mix(wallC, v3(0.60, 0.59, 0.56), ceil), mix(v3(0.16, 0.11, 0.075), v3(0.2, 0.2, 0.21), step(0.5, rh2.y)), flo).toVar();
          // things: a skyline of shelves, desks, people-high shapes against the back wall, pictures on it
          const cellX: any = floor(hp.x.mul(1.9).add(rh.y.mul(50))).toVar(), th: any = hash22(v2(cellX, rid.x.add(rid.y.mul(13)))).toVar(), shelf: any = hp.y.div(0.42).toVar(), ware: any = v2(floor(hp.x.mul(7.7)), floor(shelf).add(rid.x.mul(7))).toVar(), wares: any = hash22(ware).toVar(), kindC: any = hash22(v2(floor(hp.x.mul(1.3).add(hash2(v2(ware.y, 3)))), ware.y)).toVar(), thing: any = onBack.mul(mix(step(hp.y, th.x.mul(1.5).add(0.25)), step(hp.y, 2.1).mul(step(0.3, hash2(v2(floor(hp.x.div(1.4)), rid.x)))), front)).toVar();   // shops: shelves with small wares, gaps between the shelves
          rc.assign(mix(rc, mix(mix(v3(0.10, 0.08, 0.065), v3(th.y, fract(th.y.mul(7.3)), fract(th.y.mul(3.1))).mul(0.30).add(0.05), 0.2), mix(v3(0.075, 0.066, 0.056), mix(v3(0.16, 0.145, 0.125), v3(kindC.x, fract(kindC.x.mul(7.3)), fract(kindC.x.mul(3.1))).mul(0.26), 0.4).mul(wares.y.mul(0.55).add(0.45)), step(fract(shelf), wares.x.mul(0.35).add(0.5)).mul(step(0.12, fract(shelf))).mul(step(0.1, fract(hp.x.mul(7.7))))), front), thing.mul(0.9)));
          const goods: any = onBack.mul(front).mul(joint(hp.y, 0.42, 0.05, f(0.02))); rc.mulAssign(f(1).sub(goods.mul(0.5)));
          const lampP: any = ceil.mul(step(abs(fract(hp.x.div(1.6)).sub(0.5)), 0.17)).mul(step(abs(fract(hp.z.div(2.2)).sub(0.5)), 0.27)).toVar();
          // lit or not, and by what
          const office: any = step(style, 1.5).mul(step(0.5, f(1).sub(house))).toVar(), grp: any = floor(cid.x.add(hash2(v2(rid.y, 17.3)).mul(9)).div(floor(hash2(v2(rid.y, seed.mul(57))).mul(5)).add(3))).toVar(), wing: any = hash2(v2(grp.mul(1.7).add(3.1), rid.y.add(seed.mul(213)))).toVar();   // offices: a wing of a storey is lit, mostly in one piece
          const shopLit: any = step(rh.y, 0.93), offLate: any = hash2(v2(rid.y, seed.mul(311))).toVar(), lit: any = mix(mix(step(rh.y, S2.w), max(step(wing, 0.13).mul(step(rh.y, 0.85)), step(rh.y, 0.035)), office), shopLit, front).toVar(); void offLate;
          const kel: any = rh2.x.toVar(), warm: any = mix(mix(v3(1.0, 0.56, 0.25), v3(1.0, 0.72, 0.44), smoothstep(0.0, 0.5, kel)), v3(0.80, 0.92, 1.0), smoothstep(0.62, 0.80, kel)).toVar(); warm.assign(mix(mix(warm, v3(1, 0.92, 0.82), office), v3(1, 0.84, 0.63), front));
          const cave: any = exp(hp.z.div(rd).mul(-1.5)).toVar(), roomDay: any = rc.mul(cave.mul(0.30).add(0.03)), roomNight: any = rc.mul(warm).mul(f(1.25).sub(length(hp.sub(v3(rw.mul(0.5), ch, rd.mul(0.45))).div(v3(rw, ch, rd))).mul(0.75)).max(0.12)).add(warm.mul(lampP).mul(2.2)).toVar();
          // blinds and curtains right behind the glass
          const bl: any = mix(h1.y.mul(1.5).sub(0.45), f(-0.2), front).toVar(), blind: any = step(f(1).sub(bl).mul(wh), py).mul(step(0.05, bl)).mul(f(1).sub(open)).toVar(), slat: any = joint(py, 0.055, 0.02, pv).mul(0.35).toVar(), curt: any = house.mul(step(0.5, h2.y)).mul(max(step(px2, ww.mul(0.24)), step(ww.mul(0.76), px2))).toVar();
          const cover: any = max(blind, curt).toVar(), coverC: any = mix(mix(v3(0.50, 0.47, 0.41), v3(0.33, 0.33, 0.32), step(0.6, h2.x)).mul(f(1).sub(slat)), mix(v3(0.45, 0.4, 0.32), v3(0.28, 0.11, 0.09), step(0.6, h1.x)).mul(px2.mul(38).sin().mul(0.18).add(0.8)), curt.mul(f(1).sub(blind))).toVar();
          const dayC: any = mix(roomDay, coverC.mul(0.55), cover).toVar(), power: any = lit.mul(mix(rh.x.mul(0.9).add(0.35), f(2.1), front)).toVar();
          const litC: any = mix(roomNight, coverC.mul(warm).mul(0.55), cover).toVar();
          wg.assign(litC.mul(power).mul(night).mul(1.15).add(roomDay.mul(front).mul(f(1).sub(night)).mul(0.6)));
          // glass: a dark mirror. Diffuse d and reflectance r from three's metal model
          const [gc, gm] = glassOf(dayC.mul(glassC), glassC, S2.z.add(front.mul(0.02))); wc.assign(gc); wm.assign(gm); wr.assign(0.06);
          const tilt: any = hash22(cid.mul(1.31).add(floor(px2.div(pw)).mul(5.3))).sub(0.5).mul(mix(f(0.012), f(0.03), house)); wn.assign(v3(tilt.add(v2(px2.mul(2.1).add(h1.x.mul(6)).sin(), py.mul(1.7).add(h1.y.mul(6)).sin()).mul(0.0035)), 1)); wr.assign(grime.mul(0.07).add(0.03)); wgl.assign(1);
          // a deck or a concourse: no glass, only depth
          If(open.greaterThan(0.5), () => { wc.assign(mix(v3(0.27, 0.25, 0.22), v3(0.12, 0.115, 0.105), flo).mul(cave.mul(0.6).add(0.06))); wm.assign(0); wr.assign(0.9); wg.assign(v3(1.0, 0.86, 0.62).mul(rc.mul(0.25).add(lampP.mul(1.6))).mul(night).mul(0.8)); wn.assign(v3(0, 0, 1)); wgl.assign(0); });
          const fc: any = mix(mix(v3(0.03), v3(0.52, 0.51, 0.48), step(0.6, S3.w)), v3(0.05, 0.045, 0.04), front).toVar(); wc.assign(mix(wc, fc, frame)); wr.assign(mix(wr, f(0.5), frame)); wm.mulAssign(f(1).sub(frame)); wg.mulAssign(f(1).sub(frame)); wgl.mulAssign(f(1).sub(frame));
          If(hd.greaterThan(0.5), () => { const pn: any = max(band(abs(px2.sub(0.51)), 0.1, 0.36, pu).mul(max(band(py, 0.25, 0.85, pv), band(py, 1.0, 1.8, pv))), 0), dc: any = mix(mix(v3(0.16, 0.03, 0.025), v3(0.03, 0.06, 0.09), step(0.35, seed)), mix(v3(0.10, 0.055, 0.03), v3(0.4, 0.39, 0.36), step(0.8, seed)), step(0.6, seed)); wc.assign(dc.mul(f(1).sub(pn.mul(0.3)))); wr.assign(0.45); wm.assign(0); wg.assign(v3(0)); wn.assign(v3(0, 0, 1)); wgl.assign(0); });
          // a door in the shop front
          const dd2: any = abs(q.x.sub(wx.add(ww.mul(0.5)))).toVar(), doorF: any = door.mul(clamp(f(0.06).sub(abs(dd2.sub(0.55))).div(pu).add(0.5), 0, 1)).toVar(); wc.assign(mix(wc, v3(0.04), doorF)); wm.mulAssign(f(1).sub(doorF)); wg.mulAssign(f(1).sub(doorF));
        });
        const far: any = smoothstep(0.35, 0.9, max(pu.div(bay), pv.div(cellH))).toVar();                       // smaller than a pixel: their mean
        wg.assign(mix(wg, mix(v3(1, 0.74, 0.5).mul(hash2(v2(cid.y, seed.mul(133).floor())).mul(0.13).add(0.015)), v3(1, 0.92, 0.82).mul(step(hash2(v2(floor(u.div(17)), fi.add(seed.mul(213)))), 0.14).mul(0.32).add(0.008)), step(style, 1.5)).mul(night), far));
        col.assign(mix(col, wc, win)); rough.assign(mix(rough, wr, win)); metal.assign(mix(metal, wm, win)); glow.assign(wg.mul(win)); nt.assign(mix(nt, wn, win)); sh.assign(mix(sh, max(wsh.mul(nearF), finS), win)); cave.assign(mix(cave, wcave, win)); gls.assign(mix(gls, wgl, win));
      });
      glow.addAssign(col.mul(v3(1, 0.84, 0.62)).mul(front).mul(f(1).sub(win)).mul(step(24, H)).mul(exp(v.mul(-0.55))).mul(smoothstep(1.1, 0, min(x, bay.sub(x)))).mul(night).mul(2.2));   // lamps in the ground light the piers of the big houses
      col.mulAssign(mix(f(1), f(0.78), wetness.mul(f(1).sub(win)).mul(smoothstep(6, 0, v))));
    }).Else(() => {
      const photo: any = flatC.mul(flatC).toVar(), top: any = on(is(PART.roof)).toVar(), slate: any = on(is(PART.slate)).toVar();
      If(is(PART.roof), () => { const w: any = tx(T.street, uvw.div(41)).z; col.assign(photo.mul(rel).mul(w.mul(0.7).add(0.65))); rough.assign(0.92); })
        .ElseIf(is(PART.slate), () => { col.assign(photo.mul(rel).mul(grime.mul(0.4).add(0.8))); rough.assign(0.88); })
        .ElseIf(is(PART.trim), () => { const hs: any = step(2.5, style).mul(step(style, 5.5)); col.assign(mix(base.mul(0.75).add(v3(0.10, 0.094, 0.08)), v3(0.54, 0.53, 0.5), hs).mul(rel).mul(grime2.mul(0.5).add(0.72))); })
        .ElseIf(is(PART.machine), () => { col.assign(v3(0.36, 0.36, 0.35).mul(rel).mul(grime.mul(0.7).add(0.6))); metal.assign(0.35); rough.assign(0.5); const g: any = step(0.35, fract(v.mul(7))).mul(step(0.25, v)).mul(step(v, 1.0)).mul(step(0.5, abs(N.x).add(abs(N.z)))); col.mulAssign(f(1).sub(g.mul(0.45))); })
        .ElseIf(is(PART.awning), () => {
          col.assign(sel(abs(N.y).lessThan(0.05), base.mul(0.5), photo).mul(grime.mul(0.5).add(0.72))); rough.assign(0.92);
          glow.assign(col.mul(step(N.y, -0.1)).mul(night).mul(0.8));
        })
        .ElseIf(is(PART.sign), () => { const a: any = tx(names, uw).x.toVar(), fg: any = S0.xyz, bg: any = v3(S0.w, S1.x, S1.y); col.assign(mix(bg, fg, a).mul(0.9)); rough.assign(0.45); glow.assign(fg.mul(a).mul(night).mul(id.z).mul(1.7)); })
        .ElseIf(is(PART.stands), () => { const row2: any = fract(v.div(0.82)), seat: any = step(0.35, row2), g: any = hash2(floor(v2(u.div(0.5), v.div(0.82)))), aisle: any = step(0.94, fract(u.div(13))); col.assign(mix(v3(0.26, 0.25, 0.23), v3(0.32, 0.018, 0.022).mul(g.mul(0.5).add(0.7)), seat.mul(f(1).sub(aisle)))); rough.assign(0.6); })
        .ElseIf(is(PART.gold), () => { col.assign(v3(0.75, 0.5, 0.16)); metal.assign(0.9); rough.assign(0.3); glow.assign(v3(1, 0.95, 0.85).mul(night).mul(step(10.5, style)).mul(6)); })
        .ElseIf(is(PART.brick), () => { col.assign(v3(0.16, 0.085, 0.062).mul(rel).mul(grime2.mul(0.6).add(0.6))); })
        .ElseIf(is(PART.slab), () => { col.assign(v3(0.32, 0.305, 0.275).mul(rel).mul(grime2.mul(0.7).add(0.6))); })
        .Else(() => { col.assign(v3(0.055, 0.055, 0.058)); rough.assign(0.45); metal.assign(0.3); const rail: any = max(step(0.62, fract(u.div(0.13))), step(0.93, v)); col.mulAssign(mix(f(1), rail.mul(0.9).add(0.25), step(0.5, Lw))); });
      const lie: any = wetness.mul(max(top, slate)); col.mulAssign(mix(f(1), f(0.55), lie)); rough.assign(mix(rough, f(0.35), lie));
    });
    const n3: any = Tn.mul(nt.x).add(v3(0, 1, 0).mul(nt.y)).add(N.mul(nt.z)); OUT.nor.assign(normalize(sel(abs(N.y).greaterThan(0.75), N.add(v3(nt.x, 0, nt.y.negate()).mul(0.5)), n3)));
    OUT.rough.assign(clamp(rough, 0.04, 1)); OUT.metal.assign(clamp(metal, 0, 1)); OUT.glow.assign(glow); SHADE.assign(clamp(sh, 0, 1)); CAVE.assign(clamp(cave, 0, 0.9)); GLASS.assign(gls.mul(smoothstep(REACH, REACH * 0.65, dist)));
    return max(col, v3(0));
  })();
  m.userData.panes = true; m.roughnessNode = OUT.rough; m.metalnessNode = OUT.metal; m.emissiveNode = OUT.glow; m.normalNode = transformNormalToView(OUT.nor); return m;
}
const line2 = (y: any, at: any, px: any): any => clamp(f(0.03).sub(abs(y.sub(at))).div(px).add(0.5), 0, 1);
void vec4; void min; void vec2;
