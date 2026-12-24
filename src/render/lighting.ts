// Lighting for every lit material of a scene, with one three.js light: the sun (its colour carries the city's baked shadow, its
// 1024 map only cars, trees and props round the player). Everything else enters as irradiance and radiance:
//   sky light by the direction of the surface, dimmed by how much sky the street sees there, plus what the sunlit street throws back;
//   lamps, shop fronts, headlights and strobes from the fields;
//   reflections of the sky where the reflected ray clears the roofs, of the lit street where it does not.
import * as THREE from 'three/webgpu';
import {
  Fn, If, clamp, cameraPosition, dot, exp, float, fog, length, max, mix, normalWorld, normalize, pmremTexture, positionWorld, reflectVector, roughness, smoothstep, uniform, vec3, vec4,
} from 'three/tsl';
import { LITE } from '../core/quality';
import { U } from './kit';
import { Fields } from './fields';
import { CAVE, DEN, DEN_AT, GLASS, SHADE, across, indoors } from './relief';
import { SKY, Sky } from './sky';
import { SunMap } from './sunMap';
import { Mirror } from './mirror';
import { cubeTexture, positionWorldDirection } from 'three/tsl';

const f: any = float, v3: any = vec3;
const SHADOW = LITE ? 84 : 150;   // metres

/** three asks an environment node twice: for the mirror (a direction and a roughness) and for the diffuse light (the normal). */
class StreetEnvironment extends (THREE as any).Node {
  static get type() { return 'StreetEnvironment'; }
  constructor(private radiance: (dir: any, rough: any, panes: boolean, car: boolean) => any, private irradiance: (baked: boolean) => any) { super('vec3'); }
  setup(builder: any) {
    const c = builder.context, dir = c.getUV ? c.getUV(this, builder) : reflectVector, rough = c.getTextureLevel ? c.getTextureLevel(this) : roughness;
    return dir === normalWorld ? this.irradiance(!!builder.material?.userData?.panes) : this.radiance(dir, rough, !!builder.material?.userData?.panes, !!builder.material?.userData?.mirrors);
  }
}

export class Lighting {
  readonly sun = new THREE.DirectionalLight(0xffffff, 1);
  /** desktops: shadows from the houses themselves */
  readonly houses: SunMap | null; /** desktops: the street as the cars reflect it */ mirror: Mirror | null = null;
  readonly pmrem: any = (pmremTexture as any)(new THREE.CubeTexture());
  /** the closed sky's share in reflections and sky light, and how much brighter than its map it is now */
  private over = uniform(0); private overGain = uniform(1);
  /** light thrown back by sunlit walls and streets, and its colour */
  readonly bounce = uniform(new THREE.Color(0, 0, 0));
  /** how much of the sky's light falls on things: a camera shows a clear sky brighter beside the street than it lights it (measured on photographs of the city) */
  readonly fill = uniform(new THREE.Color(1, 1, 1)); readonly own = uniform(1); readonly fogTint = uniform(new THREE.Color(1, 1, 1));
  readonly fogDensity = uniform(0.00025); readonly fogLow = uniform(0.0);
  private gen: THREE.PMREMGenerator; private envRT: any[] = [null, null, null]; private mixer: THREE.NodeMaterial | null = null; private maps: any[] = []; private turn = 0; private envScene = new THREE.Scene();

  constructor(private renderer: THREE.WebGPURenderer, readonly fields: Fields, private sky: Sky) {
    this.gen = new THREE.PMREMGenerator(renderer as any); const houses = LITE || new URLSearchParams(location.search).get('sunmap') === '0' ? null : new SunMap(renderer); this.houses = houses?.able ? houses : null;
    const m = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false, fog: false }); m.colorNode = sky.colour(normalize(positionWorld as any));
    this.envScene.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 24), m));
    const s = this.sun; s.castShadow = true; s.shadow.mapSize.set(LITE ? 1024 : 4096, LITE ? 1024 : 4096); s.shadow.bias = -0.0006; s.shadow.normalBias = 0.03; s.shadow.radius = 1.6;
    const c = s.shadow.camera; c.left = c.bottom = -SHADOW / 2; c.right = c.top = SHADOW / 2; c.near = 1; c.far = 240;
    this.bake(true); this.bake(false); this.envRT[2] = this.make(2);
  }
  /** The covered ways below the streets (city/below.ts); the nearest one to the player is the one the light knows (render/relief.ts). */
  cover(l: { box: number[]; y: number; door: [number, number] }[]) { this.covers = l; }
  private covers: { box: number[]; y: number; door: [number, number] }[] = []; private readonly denLamps = uniform(new THREE.Color(0.105, 0.098, 0.082));
  private nearCover(x: number, z: number) { let best = 1e9; for (const c of this.covers) { const d = Math.hypot(c.door[0] - x, c.door[1] - z); if (d < best) { best = d; (DEN.value as THREE.Vector4).fromArray(c.box); (DEN_AT.value as THREE.Vector4).set(c.y + 0.35, c.door[0], c.door[1], 1 + 1.3 * (1 - (U.night.value as number))); } } }
  /** 1 under the sky, less and less the further one stands in such a way. */
  private day(p: any): any { return f(1).sub(indoors(p)); }
  /** Lights a scene of the city. */
  attach(scene: THREE.Scene) {
    scene.add(this.sun, this.sun.target);
    const F = this.fields, p: any = positionWorld, above: any = max(p.y.sub(F.groundAt(p.xz)), 0);
    (this.sun as any).colorNode = (U.sunColor as any).mul(this.houses ? this.houses.lit(p, normalWorld, F.sunlit(p, normalWorld)) : F.sunlit(p, normalWorld)).mul(f(1).sub(SHADE)).mul(smoothstep(0.8, 1, this.day(p)));
    const vis = (n: any): any => F.skyVis(p.xz.add(n.xz.mul(2.5)), above);
    (scene as any).environmentNode = new StreetEnvironment((dir: any, rough: any, panes: boolean, car: boolean) => Fn(() => {
      const V: any = vis(normalWorld).toVar(), edge: any = f(1).sub(V).mul(0.95).toVar(), soft: any = rough.mul(0.5).add(0.12);
      const open: any = smoothstep(edge.sub(soft), edge.add(soft), dir.y);
      const street: any = (this.bounce as any).mul(V.mul(0.8).add(0.2)).add(F.flux(p, above).mul(0.022)).mul(f(1).sub(max(dir.y, 0).mul(0.5)));
      const s: any = this.pmremAt(dir, rough).toVar(), out: any = mix(street, s, open).toVar();
      if (car && this.mirror) { const m: any = this.mirror.seen(p, dir, rough).toVar(); out.assign(mix(out, m.xyz.mul(smoothstep(-1.1, -0.1, dir.y).mul(0.6).add(0.4)), m.w)); }   // (under the car lies its own shade)
      const D: any = this.day(p).toVar();                                       // below the streets: the lit floor under, dim walls, lamps in rows overhead
      { const lamps: any = smoothstep(0.86, 0.95, max(dir.x.div(max(dir.y, 0.05)).mul(1.1).add(p.x.mul(0.35)).cos(), 0)).mul(smoothstep(0.5, 0.7, dir.z.div(max(dir.y, 0.05)).mul(0.8).add(p.z.mul(0.5)).cos())).mul(smoothstep(0.2, 0.4, dir.y)).mul(f(1).sub(rough));
        out.assign(out.mul(D).add((this.denLamps as any).mul(DEN_AT.w).mul(f(1).sub(D)).mul(smoothstep(0.1, -0.5, dir.y).mul(1.6).add(0.7).add(lamps.mul(26))))); }
      if (!panes) return out;
      If((GLASS as any).greaterThan(0.02), () => { out.assign(mix(out, across(p, normalWorld, dir, above, V, s, street, this.pmremAt(v3(0, 1, 0), f(1))), GLASS)); });
      return out.mul(f(1).sub(CAVE.mul(0.8)));
    })(), (baked: boolean) => this.ambient(p, normalWorld, above, baked ? 1 : 3.2).mul(f(1).sub(CAVE)));
    (scene as any).fogNode = this.fog();
  }
  /** The light of the sky, of the sunlit street and of the lamps on a surface at p facing n (radiance of a white one). */
  private ambient(p: any, n: any, above: any, lamps = 3.2): any {   // lamps: those below the streets are baked into the walls there, not into what drives in
    const F = this.fields;
    return Fn(() => {
      const D: any = this.day(p).toVar();
      const V: any = F.skyVis(p.xz.add(n.xz.mul(2.5)), above).toVar(), up: any = n.y.mul(0.5).add(0.5);
      const s: any = this.skyLight(mix(n, v3(0, 1, 0), 0.25).mul(this.own).add(n.mul(f(1).sub(this.own))));
      // a wall sees half the opening an upward surface does and the lit street with the other half
      const open: any = mix(V.mul(0.85), V, up);
      return s.mul(open).add((this.bounce as any).mul(this.sunnyFront(p, n)).mul(f(1.15).sub(up)).mul(V.mul(0.75).add(0.25))).add(this.flash(n).mul(V)).add(F.irradiance(p, n, above).div(Math.PI)).mul(D).add((this.denLamps as any).mul(DEN_AT.w).mul(lamps).mul(f(1).sub(D)).mul(up.mul(0.6).add(0.4)));
    })();
  }
  /** All light on a surface without its shine: for things drawn a second time, in the cars' mirror. */
  whole = (p: any, n: any): any => {
    const F = this.fields, above: any = max(p.y.sub(F.groundAt(p.xz)), 0), lit: any = this.houses ? this.houses.lit(p, n, F.sunlit(p, n)) : F.sunlit(p, n);
    return this.ambient(p, n, above).add((U.sunColor as any).mul(lit).mul(max(dot(n, U.sunDir as any), 0)).div(Math.PI));
  };
  /** Share of the street before a wall that lies in the sun and so lights it; level surfaces ask where they are. By a closed sky or at night always 1. */
  private sunnyFront(p: any, n: any): any {
    const F = this.fields, g: any = F.groundAt(p.xz).toVar(), side: any = length(n.xz), at = (d: number): any => { const q: any = p.xz.add(n.xz.mul(d)); return F.sunlit(v3(q.x, g.add(0.6), q.y), v3(0, 1, 0)); };
    const lit: any = LITE ? at(9) : at(4).add(at(10).mul(1.5)).add(at(19)).div(3.5);
    return mix(f(1), mix(f(1), lit.mul(0.88).add(0.12), side), f(1).sub(this.own));
  }
  private skyLight(n: any): any { const s: any = this.pmremAt(n, f(1)).toVar(); return mix(this.clear(n), s, this.own); }
  /** The clear sky's light by the direction of the surface: all of it on level ground, a third on a wall that looks away from the sun, more on one that looks its way (the air round the sun is the brightest part). */
  private clear(n: any): any { const up: any = n.y.mul(0.5).add(0.5), d: any = U.sunDir, flat: any = v3((d as any).x, 0, (d as any).z), s: any = max(dot(n, flat.div(max(length(flat), 1e-3))), 0); return (this.fill as any).mul(up.mul(up).mul(0.85).add(0.15).add(s.mul(0.3))); }
  private pmremAt(dir: any, rough: any): any { return this.pmrem.context({ getUV: () => dir, getTextureLevel: () => rough }); }
  /** Lightning on a surface facing n. */
  private flash = (n: any): any => v3(0.62, 0.72, 1).mul((U.flash as any).w).mul(max(dot(n, (U.flash as any).xyz), 0).mul(0.75).add(0.3)).mul(0.3);

  /** Air: thicker in the street than above it, the colour of the sky behind it, lifted towards the sun and by the city's lamps. */
  private fog(): any {
    const p: any = positionWorld, view: any = p.sub(cameraPosition);
    const col: any = Fn(() => {
      const d: any = normalize(view), s: any = max(dot(d, U.sunDir as any), 0);
      return (SKY.haze as any).mul(this.fogTint).add((U.sunColor as any).mul(s.pow(8).mul(0.10).add(s.pow(64).mul(0.12))).mul(SKY.sunGlow)).add((SKY.glow as any).mul(0.8));
    })();
    const amount: any = Fn(() => {
      const dist: any = length(view), y: any = max(p.y.add((cameraPosition as any).y).mul(0.5), 0);
      return f(1).sub(exp(dist.negate().mul((this.fogDensity as any).mul(exp(y.div(-260))).add(this.fogLow.mul(exp(y.div(-30)))))));
    })();
    return (fog as any)(col, amount);
  }

  private make(k: number) { return (this.gen as any).fromScene(this.envScene, 0, 0.1, 100, { renderTarget: this.envRT[k] }); }   // one target each, drawn anew
  /** The environment for reflections, from the sky as it is set now; over: the one of the closed sky. */
  bake(over: boolean) { this.envRT[over ? 1 : 0] = this.make(over ? 1 : 0); if (!over) this.show(0, 1); }
  /** The sky the weather makes: over 0 the baked clear one itself, else a third map mixed of the two, all its levels at once when it first shows and
   *  one level a frame while the weather turns. The materials know nothing of it. */
  show(over: number, gain: number) {
    const was = this.over.value, same = Math.abs(was - over) < 1e-4 && Math.abs(this.overGain.value - gain) < 1e-3, set = (t: any) => { if (this.pmrem.value !== t) this.pmrem.value = t; };
    if (over < 1e-4) { this.over.value = 0; this.overGain.value = gain; this.turn = 0; set(this.envRT[0].texture); return; }
    const C = this.envRT[2], levels = C.texture.mipmaps.length, first = this.pmrem.value !== C.texture; if (!same) this.turn = levels; if (!first && this.turn <= 0) return;
    this.over.value = over; this.overGain.value = gain;
    if (!this.mixer) { const [a, b] = (this.maps = [cubeTexture(this.envRT[0].texture), cubeTexture(this.envRT[1].texture)]) as any[], m = (this.mixer = new THREE.NodeMaterial()), lod: any = (this.maps[2] = uniform(0)), at = (t: any): any => t.sample(positionWorldDirection).level(lod).xyz; m.fragmentNode = (vec4 as any)(mix(at(a), at(b).mul(this.overGain), this.over), 1); m.side = THREE.BackSide; m.blending = THREE.NoBlending; m.depthTest = m.depthWrite = false; m.fog = false; }
    const draw = (l: number) => { this.maps[2].value = l; (this.gen as any)._renderCube(C, l, this.mixer); }, r = this.renderer, prev = r.getRenderTarget();
    if (first) { for (let l = 0; l < levels; l++) draw(l); this.turn = 0; } else draw(levels - this.turn--); r.setRenderTarget(prev); set(C.texture);
  }
  private at = new THREE.Vector3(); private inv = new THREE.Matrix4();
  /** The near shadow map follows the car, moving by whole texels. */
  update(focus: THREE.Vector3, ahead: THREE.Vector3) {
    const s = this.sun, dir = U.sunDir.value as THREE.Vector3, t = SHADOW / s.shadow.mapSize.x;
    if (this.covers.length) this.nearCover(focus.x, focus.z); this.at.copy(focus).addScaledVector(ahead, SHADOW * 0.26);
    s.target.position.set(0, 0, 0); s.position.copy(dir); s.shadow.camera.up.set(0, 1, 0);
    this.inv.lookAt(dir, s.target.position, s.shadow.camera.up).invert(); this.at.applyMatrix4(this.inv); this.at.x = Math.round(this.at.x / t) * t; this.at.y = Math.round(this.at.y / t) * t; this.at.applyMatrix4(this.inv.invert());
    this.houses?.update(focus, ahead, dir); s.target.position.copy(this.at); s.position.copy(this.at).addScaledVector(dir, 120); s.updateMatrixWorld(); s.target.updateMatrixWorld();
  }
  /** A quick look-up for effects drawn without lights: light on a small floating thing. */
  floating = (p: any): any => {
    const above: any = max(p.y.sub(this.fields.groundAt(p.xz)), 0);
    return this.skyLight(v3(0, 1, 0)).add(this.flash(v3(0, 1, 0))).mul(this.fields.skyVis(p.xz, above)).add(this.fields.flux(p, above).mul(0.05)).add((U.sunColor as any).mul(this.fields.sunlit(p, v3(0, 1, 0))).mul(0.12));
  };
}
void clamp;
