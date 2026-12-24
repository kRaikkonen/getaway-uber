// The one material of all landmarks. Every vertex names a stone (or metal, slate...) and, on walls with windows, a window pattern:
// true bays and floors, openings with real depth, bars, and behind the glass a room. Tables come from tools/landmarks.
import * as THREE from 'three/webgpu';
import { Fn, If, abs, attribute, cameraPosition, clamp, cross, dFdx, dFdy, dot, exp, float, floor, fract, int, ivec2, length, max, min, mix, normalize, positionWorld, select, smoothstep, sqrt, step, texture, textureLoad, transformNormalToView, uint, varying, vec2, vec3 } from 'three/tsl';
import { LITE } from '../../core/quality';
import { U } from '../../render/kit';
import { CAVE, DEN_AT, GLASS, SHADE, indoors, lean, pane as glassOf, sunSlope } from '../../render/relief';
import type { Tiles } from '../textures';
import { flat, hash2, hash22, joint, px1 } from '../tsl';

const f: any = float, v2: any = vec2, v3: any = vec3, tx: any = texture, sel: any = select, night: any = U.night;
const REACH = LITE ? 90 : 400;   // how far away panes still mirror the street in full
export const MATS = 5, PATS = 8;   // texels a row

function table(rows: number[][], n: number) {
  const d = new Float32Array(Math.max(rows.length, 1) * n * 4); rows.forEach((r, i) => d.set(r, i * n * 4));
  const t = new THREE.DataTexture(d, n, Math.max(rows.length, 1), THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t;
}
/** at: per landmark [x, y, z, uv offset u] [floodlight r g b, uv offset v] */
export function landmarkMaterial(T: Tiles, mats: number[][], pats: number[][], at: THREE.DataTexture) {
  const mt = table(mats, MATS), pt = table(pats, PATS), m = new THREE.MeshStandardNodeMaterial();
  const lp: any = attribute('lp', 'vec4'), ln: any = attribute('ln', 'vec4'), lu: any = attribute('lu', 'vec2'), le: any = attribute('le', 'vec4');
  // (lp.w: 12 bits the window pattern, above them what of the landmark's number does not fit into le.w)
  const lw: any = int(lp.w.mul(65535).add(0.5)), li: any = int(le.w.mul(255).add(0.5)).add(lw.shiftRight(uint(12)).mul(int(256))), lq: any = f(lw.bitAnd(int(4095)));
  const A0: any = (textureLoad as any)(at, ivec2(0, li)), A1: any = (textureLoad as any)(at, ivec2(1, li));
  m.positionNode = lp.xyz.mul(655.35).add(A0.xyz);
  const ids: any = flat(v2(ln.w.mul(127).add(0.5).floor().add((textureLoad as any)(at, ivec2(2, li)).x), sel(lq.greaterThan(0.5), lq.add((textureLoad as any)(at, ivec2(2, li)).y), f(0))), 'lIds');
  const uv: any = varying(lu.mul(655.35).add(v2(A0.w, A1.w)), 'lUv'), gn: any = varying(ln.xyz, 'lN'), ex: any = varying(le.xy, 'lE'), sd: any = flat(le.z, 'lSeed'), fl: any = flat(A1.xyz, 'lFlood');
  const OUT: any = { rough: f(0.9).toVar('lRough'), metal: f(0).toVar('lMetal'), glow: v3(0).toVar('lGlow'), nor: v3(0).toVar('lNor') };

  m.colorNode = Fn(() => {
    const N: any = normalize(gn).toVar(), Vw: any = (positionWorld as any).sub(cameraPosition).toVar(), dist: any = length(Vw).toVar(), u: any = uv.x.toVar(), v: any = uv.y.toVar();
    const mi: any = int(ids.x.add(0.5)), pi: any = int(ids.y.add(0.5)).toVar(), M = (k: number): any => (textureLoad as any)(mt, ivec2(k, mi)), R = (k: number): any => (textureLoad as any)(pt, ivec2(k, pi.sub(1)));
    const M0: any = M(0).toVar(), M1: any = M(1).toVar(), M2: any = M(2).toVar(), M3: any = M(3).toVar(), M4: any = M(4).toVar();
    const Tn: any = normalize(cross(v3(0, 1, 0), N).add(v3(1e-5, 0, 0))).toVar(), pu: any = px1(uv.x).toVar(), pv: any = px1(uv.y).toVar(), DX: any = dFdx(uv).toVar(), DY: any = dFdy(uv).toVar();
    // ---- stone: grain, blocks, joints, weather
    const s1: any = f(1).div(M1.y).toVar(), fade: any = smoothstep(130, 40, dist).toVar(), rel: any = T.rel(uv.mul(s1), M1.x, DX.mul(s1), DY.mul(s1)).toVar(), sf: any = T.surf(uv.mul(s1), M1.x, DX.mul(s1), DY.mul(s1)).toVar();
    const g1: any = tx(T.street, uv.add(sd.mul(77)).div(19)).z.toVar(), g2: any = tx(T.street, v2(u.mul(1.7).add(sd.mul(31)), v.mul(0.13)).div(9)).z.toVar(), plain: any = step(1.9, M4.x).toVar();
    const col: any = M0.xyz.toVar(), rough: any = M0.w.add(sf.z.sub(0.5).mul(0.25)).toVar(), metal: any = M2.z.toVar(), glow: any = v3(0).toVar(), nt: any = v3(sf.x.mul(fade).mul(1.4), sf.y.negate().mul(fade).mul(1.4), 1).toVar(), sh: any = f(0).toVar(), cave: any = f(0).toVar(), gls: any = f(0).toVar(), S: any = sunSlope(Tn, N).toVar();   // sh, cave, gls: render/relief.ts
    If(M1.z.greaterThan(0.01), () => {
      const c: any = floor(v.div(M1.z)).toVar(), off: any = fract(c.mul(0.5)).mul(M1.w).add(hash2(v2(c, 7)).mul(0.35).mul(M1.w)).toVar(), b: any = floor(u.add(off).div(M1.w)).toVar(), h: any = hash22(v2(b, c.add(sd.mul(91).floor()))).toVar(), seen: any = smoothstep(0.7, 0.2, pv.div(M1.z)).toVar();
      col.assign(mix(col, M3.xyz, step(f(1).sub(M3.w), h.x).mul(seen))); col.mulAssign(h.y.sub(0.5).mul(0.09).mul(seen).add(1));
      const j: any = max(joint(v, M1.z, M2.x, pv), joint(u.add(off), M1.w, M2.x, pu)).toVar(); col.mulAssign(f(1).sub(j.mul(M2.y))); nt.addAssign(v3(lean(u.add(off), M1.w, M2.x.mul(1.6).add(0.004), pu), lean(v, M1.z, M2.x.mul(1.6).add(0.004), pv), 0).mul(0.7).mul(step(0.002, M2.x)).mul(fade));
    });
    col.mulAssign(mix(v3(1), rel, 0.85).mul(g1.sub(0.5).mul(0.55).mul(M2.w).add(1)).mul(f(1).sub(smoothstep(0.45, 0.8, g2).mul(0.35).mul(M2.w).mul(step(abs(N.y), 0.5)))));

    If(pi.greaterThan(0), () => {
      const P0: any = R(0).toVar(), P1: any = R(1).toVar(), P2: any = R(2).toVar(), P3: any = R(3).toVar(), P4: any = R(4).toVar(), P5: any = R(5).toVar(), P6: any = R(6).toVar(), P7: any = R(7).toVar();
      const cw: any = P0.x, ch: any = P0.y, ci: any = floor(u.div(cw).add(1e-4)).toVar(), fi: any = floor(v.div(ch).add(1e-4)).toVar(), x: any = u.sub(ci.mul(cw)).toVar(), y: any = v.sub(fi.mul(ch)).toVar(), dep: any = P1.z, ww: any = P0.w.sub(P0.z).toVar(), wh: any = P1.y.sub(P1.x).toVar();
      const cid: any = v2(ci.add(sd.mul(911).floor()), fi.add(sd.mul(577).floor())).toVar(), h1: any = hash22(cid).toVar(), h2: any = hash22(cid.add(v2(37.7, 11.3))).toVar();
      // how far inside the opening a point is (metres, negative outside)
      const inside = (q: any): any => {
        const e: any = min(min(q.x.sub(P0.z), P0.w.sub(q.x)), min(q.y.sub(P1.x), P1.y.sub(q.y))).toVar(), r: any = ww.mul(0.5), cx: any = P0.z.add(r), rise: any = q.y.sub(P1.y.sub(r));
        const round: any = sel(rise.greaterThan(0), min(e, r.sub(length(v2(q.x.sub(cx), rise)))), e), sr: any = ww.mul(0.86), seg: any = min(e, sr.sub(length(v2(q.x.sub(cx), max(q.y.sub(P1.y.sub(sr)), 0)))));
        const dx: any = abs(q.x.sub(cx)), R2: any = ww.mul(0.95), ph: any = sqrt(max(R2.mul(R2).sub(R2.sub(r).mul(R2.sub(r))), 0.001)), pr: any = q.y.sub(P1.y.sub(ph)), pt2: any = sel(pr.greaterThan(0), min(e, R2.sub(length(v2(dx.add(R2.sub(r)), pr)))), e);
        return sel(P1.w.lessThan(0.5), e, sel(P1.w.lessThan(1.5), round, sel(P1.w.lessThan(2.5), seg, pt2)));
      };
      const pm: any = max(pu, pv).toVar(), win: any = clamp(inside(v2(x, y)).div(pm).add(0.5), 0, 1).toVar();
      // between the openings: spandrels of metal, glass or another stone; the caps of a curtain wall
      const strip: any = sel(P2.w.greaterThan(1.5), f(1), sel(P2.w.greaterThan(0.5), clamp(min(x.sub(P0.z), P0.w.sub(x)).div(pu).add(0.5), 0, 1), f(0))).toVar();
      col.assign(mix(col, P5.xyz.mul(g1.mul(0.3).add(0.85)).mul(h2.x.mul(0.1).add(0.95)), strip)); rough.assign(mix(rough, mix(f(0.75), f(0.18), step(0.01, P5.w)), strip)); metal.assign(mix(metal, P5.w, strip)); nt.assign(mix(nt, v3(0, 0, 1), strip));
      // under the sills and at the heads: rain
      const foot: any = clamp(min(x.sub(P0.z).add(0.1), P0.w.add(0.1).sub(x)).div(0.1), 0, 1).mul(step(y, P1.x)).mul(exp(y.sub(P1.x).mul(1.5))).toVar(); col.mulAssign(f(1).sub(foot.mul(g2).mul(0.28).mul(M2.w).mul(f(1).sub(strip))));
      const D: any = normalize(v3(dot(Vw, Tn), Vw.y, dot(Vw, N).negate())).toVar(), dz: any = max(D.z, 0.08).toVar(), nearF: any = smoothstep(260, 130, dist).toVar();
      If(win.greaterThan(0.004), () => {
        const q: any = v2(x, y).add(D.xy.div(dz).mul(dep).mul(nearF)).toVar(), iq: any = inside(q).toVar(), pane: any = clamp(iq.div(pm).add(0.5), 0, 1).toVar();
        const side: any = max(step(q.x, P0.z), step(P0.w, q.x)).toVar(), low: any = step(q.y, P1.x).toVar();
        const wc: any = col.mul(mix(f(0.9), f(1.04), low)).toVar(), wr: any = f(0.85).toVar(), wm: any = f(0).toVar(), wg: any = v3(0).toVar(), wn: any = mix(v3(0, low.mul(2).sub(1), 0.2), v3(sel(q.x.lessThan(P0.z), f(1), f(-1)), 0, 0.2), side).toVar();
        // where the eye's ray ends, and whether the way from there to the sun leaves through the opening
        const E: any = D.xy.div(dz).mul(nearF).toVar(), away = (d: any, lo: any, hi: any, a: any): any => sel(d.greaterThan(0), hi.sub(a), a.sub(lo)).div(max(abs(d), 1e-3)), hd: any = clamp(min(away(E.x, P0.z, P0.w, x), away(E.y, P1.x, P1.y, y)), 0, dep).toVar(), hx: any = v2(x, y).add(E.mul(hd)).toVar(), sft: any = max(pm, hd.mul(0.09).add(0.012));
        const wsh: any = f(1).sub(clamp(inside(hx.add(S.mul(hd))).div(sft).add(0.5), 0, 1)).toVar(), wcave: any = mix(mix(mix(f(0.6), f(0.42), side), f(0.3), low).mul(hd.div(max(dep, 0.02)).mul(0.6).add(0.4)), exp(max(iq, 0).mul(-9)).mul(0.55).mul(smoothstep(0, 0.1, dep)).add(0.06), pane).toVar(), wgl: any = f(0).toVar();
        If(pane.greaterThan(0.01), () => {
          const px: any = q.x.sub(P0.z).toVar(), py: any = q.y.sub(P1.x).toVar(), fw: any = P2.z, bars: any = max(joint(px, ww.div(max(P2.x, 1)), fw, pu).mul(step(1.5, P2.x)), joint(py, wh.div(max(P2.y, 1)), fw, pv).mul(step(1.5, P2.y))).toVar(), lip: any = clamp(fw.sub(iq).div(pm).add(0.5), 0, 1).mul(step(0.005, fw)).toVar(), frame: any = max(lip, bars).toVar();
          const room: any = P3.w.add(0.5).floor().toVar(), isR = (k: number): any => sel(abs(room.sub(k)).lessThan(0.5), f(1), f(0)), home: any = isR(1).toVar(), hall: any = isR(2).toVar(), front: any = isR(3).toVar();
          // the room: a box one or more bays wide
          const nb: any = max(floor(f(3.2).div(cw).add(0.5)), 1).toVar(), rc0: any = floor(cid.x.div(nb)).toVar(), rid: any = v2(rc0, cid.y).toVar(), rh: any = hash22(rid.add(v2(5.1, 71.7))).toVar(), rh2: any = hash22(rid.add(v2(91.3, 3.9))).toVar(), rw: any = nb.mul(cw).toVar();
          const rd: any = mix(mix(f(3.6), f(6.5), rh.x), f(9), max(hall, front)).toVar(), hh: any = ch.sub(0.3).toVar(), o: any = v3(clamp(cid.x.sub(rc0.mul(nb)).mul(cw).add(q.x), 0.01, rw.sub(0.01)), clamp(q.y, 0.02, hh.sub(0.01)), 0).toVar();
          const tX: any = sel(D.x.greaterThan(0), rw.sub(o.x), o.x).div(max(abs(D.x), 1e-3)).toVar(), tY: any = sel(D.y.greaterThan(0), hh.sub(o.y), o.y).div(max(abs(D.y), 1e-3)).toVar(), tZ: any = rd.div(dz).toVar(), t: any = min(tX, min(tY, tZ)).toVar(), hp: any = o.add(D.mul(t)).toVar();
          const onY: any = step(tY, min(tX, tZ)).toVar(), onZ: any = step(tZ, min(tX, tY)).toVar(), ceil: any = onY.mul(step(0, D.y)).toVar(), flo: any = onY.sub(ceil).toVar();
          const wall: any = mix(v3(0.52, 0.49, 0.43), v3(0.42, 0.45, 0.46), rh2.x).toVar(), rcol: any = mix(mix(wall, v3(0.62, 0.61, 0.58), ceil), v3(0.17, 0.15, 0.13), flo).toVar(), th: any = hash22(v2(floor(hp.x.mul(1.7).add(rh.y.mul(50))), rid.x.add(rid.y.mul(13)))).toVar(); rcol.assign(mix(rcol, v3(0.12, 0.10, 0.09).add(th.y.mul(0.12)), onZ.mul(step(hp.y, th.x.mul(1.5).add(0.3))).mul(0.85)));
          const lamp: any = ceil.mul(step(abs(fract(hp.x.div(1.6)).sub(0.5)), 0.18)).mul(step(abs(fract(hp.z.div(2.2)).sub(0.5)), 0.27)).toVar();
          const floorLate: any = hash2(v2(cid.y, sd.mul(311).add(3))).toVar(), lit: any = step(rh.y, P6.x.mul(mix(floorLate.mul(1.6).add(0.2), f(1), max(home, max(hall, front))))).toVar();
          const warm: any = mix(mix(v3(1, 0.58, 0.27), v3(1, 0.76, 0.5), rh2.x), v3(0.84, 0.94, 1), smoothstep(0.35, 0.65, P6.y.add(rh2.y.sub(0.5).mul(0.6)))).toVar(), cave: any = exp(hp.z.div(rd).mul(-1.5)).toVar();
          const roomDay: any = rcol.mul(cave.mul(0.26).add(0.03)).toVar(), roomNight: any = rcol.mul(warm).mul(max(f(1.2).sub(length(hp.sub(v3(rw.mul(0.5), hh, rd.mul(0.45))).div(v3(rw, hh, rd))).mul(0.75)), 0.12)).add(warm.mul(lamp).mul(2)).toVar();
          const bl: any = step(h1.x, P6.z).mul(h1.y).mul(f(1).sub(max(hall, front))).toVar(), slat: any = joint(py, 0.055, 0.02, pv).mul(0.3), curt: any = home.mul(step(0.45, h2.y)).mul(max(step(px, ww.mul(0.2)), step(ww.mul(0.8), px))), cover: any = max(step(f(1).sub(bl).mul(wh), py).mul(step(0.05, bl)), curt).toVar(), cc: any = mix(v3(0.5, 0.47, 0.42), v3(0.36, 0.35, 0.33), step(0.5, h2.x)).mul(f(1).sub(slat)).toVar();
          // a hall behind leaded or frosted glass: seen as one soft surface
          const lead: any = hash22(floor(v2(px.div(0.32), py.div(0.42)))).toVar(), dayC: any = mix(mix(roomDay, cc.mul(0.5), cover), v3(0.045, 0.05, 0.055).mul(lead.x.mul(0.5).add(0.75)), hall).toVar(), nightC: any = mix(mix(roomNight, cc.mul(warm).mul(0.5), cover), warm.mul(lead.y.mul(0.25).add(0.35)), hall).toVar();
          wg.assign(nightC.mul(lit).mul(rh.x.mul(0.8).add(0.4)).mul(night).mul(1.1).mul(mix(f(1), f(1.7), front)));
          const [gc, gm] = glassOf(dayC.mul(P4.xyz), P4.xyz, P4.w); wc.assign(gc); wm.assign(gm); wr.assign(0.06);
          const pn: any = floor(v2(px.div(ww.div(max(P2.x, 1))), py.div(wh.div(max(P2.y, 1))))), tilt: any = hash22(cid.mul(1.31).add(pn.mul(3.7))).sub(0.5).mul(0.014); wn.assign(v3(tilt.add(v2(px.mul(2.1).add(h1.x.mul(6)).sin(), py.mul(1.7).add(h1.y.mul(6)).sin()).mul(0.003)), 1)); wr.assign(g1.mul(0.07).add(0.03)); wgl.assign(f(1).sub(frame));
          wc.assign(mix(wc, P3.xyz, frame)); wr.assign(mix(wr, f(0.5), frame)); wm.mulAssign(f(1).sub(frame)); wg.mulAssign(f(1).sub(frame)); wn.assign(mix(wn, v3(0, 0, 1), frame));
        });
        const far: any = smoothstep(0.3, 0.8, max(pu.div(cw), pv.div(ch))).toVar();        // smaller than a pixel: the mean of lit and dark rooms
        wg.assign(mix(wg, v3(1, 0.8, 0.6).mul(hash2(v2(cid.y, sd.mul(133).floor())).mul(0.5).add(0.25)).mul(P6.x).mul(0.5).mul(night), far));
        col.assign(mix(col, wc, win)); rough.assign(mix(rough, wr, win)); metal.assign(mix(metal, wm, win)); glow.assign(wg.mul(win)); nt.assign(mix(nt, wn, win)); sh.assign(mix(sh, wsh.mul(nearF), win)); cave.assign(mix(cave, wcave, win)); gls.assign(mix(gls, wgl, win));
      });
      const capAt = (a: any, b: any): any => max(joint(a, cw, P6.w, pu).mul(step(0.004, P6.w)), joint(b, ch, P7.w, pv).mul(step(0.004, P7.w))), cap: any = capAt(u, v).toVar(); sh.assign(max(sh, capAt(u.add(S.x.mul(0.08)), v.add(S.y.mul(0.08))).mul(smoothstep(150, 90, dist)))); sh.mulAssign(f(1).sub(cap)); cave.mulAssign(f(1).sub(cap)); gls.mulAssign(f(1).sub(cap));
      col.assign(mix(col, P7.xyz, cap)); rough.assign(mix(rough, f(0.4), cap)); metal.assign(mix(metal, f(0.3), cap)); glow.mulAssign(f(1).sub(cap)); nt.assign(mix(nt, v3(0, 0, 1), cap));
    });
    col.mulAssign(ex.x);
    const on: any = max(night, indoors(positionWorld).mul(DEN_AT.w)).toVar();   // below the streets lamps burn all day
    // letters and lamps that shine at night are dull glass and paint by day
    col.assign(mix(col, mix(v3(dot(col, v3(0.3, 0.6, 0.1))), col, 0.6).mul(0.42), step(1.5, M4.x).mul(f(1).sub(min(on, 1)))));
    // floodlights on the stone, worked out per vertex by the workshop; lamps and clock faces themselves glow
    glow.addAssign(col.mul(fl).mul(ex.y).mul(on)); glow.addAssign(sel(M4.x.greaterThan(0.5), M0.xyz.mul(on).mul(mix(f(0.9), f(5), plain)), v3(0)));
    const n3: any = Tn.mul(nt.x).add(v3(0, 1, 0).mul(nt.y)).add(N.mul(nt.z)); OUT.nor.assign(normalize(sel(abs(N.y).greaterThan(0.75), N.add(v3(nt.x, 0, nt.y.negate()).mul(0.5)), n3)));
    const lie: any = (U.wet as any).mul(step(0.6, N.y)).mul(f(1).sub(indoors(positionWorld))); col.mulAssign(mix(f(1), f(0.6), lie)); rough.assign(mix(rough, f(0.35), lie));
    OUT.rough.assign(clamp(rough, 0.04, 1)); OUT.metal.assign(clamp(metal, 0, 1)); OUT.glow.assign(glow); SHADE.assign(clamp(sh, 0, 1).mul(step(abs(N.y), 0.5))); CAVE.assign(clamp(cave, 0, 0.9)); GLASS.assign(gls.mul(step(abs(N.y), 0.5)).mul(smoothstep(REACH, REACH * 0.65, dist))); return max(col, v3(0));
  })();
  m.userData.panes = true; m.roughnessNode = OUT.rough; m.metalnessNode = OUT.metal; m.emissiveNode = OUT.glow; m.normalNode = transformNormalToView(OUT.nor); return m;
}
