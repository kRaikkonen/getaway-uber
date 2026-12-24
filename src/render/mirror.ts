// Desktops: what the cars reflect. A cube of the street itself, drawn at the player's car (walls with their windows, ground, trees, sky; no
// cars), a few sides a frame into a spare cube that then takes the other's place. Its things are the city's own meshes with their own colour,
// lit once more in a short way; what is drawn is picked round the car, not by the camera's view.
import * as THREE from 'three/webgpu';
import { Fn, cameraWorldMatrix, cubeTexture, dot, float, length, log2, max, mix, normalize, positionWorld, smoothstep, uniform, vec3, vec4 } from 'three/tsl';
import { U } from './kit';
import type { Sky } from './sky';

const f: any = float, v3: any = vec3, v4: any = vec4;
/** A thing for the mirror: geometry, the material it has in the city, and what of it to draw round a place. */
export interface Reflected { geometry: THREE.BufferGeometry; material: THREE.Material; pick(x: number, z: number, r: number): void }
const SIZE = 256, SIDES = 2, REACH = 230;

export class Mirror {
  private cubes = [0, 1].map(() => new THREE.CubeRenderTarget(SIZE, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter } as any));
  private scene = new THREE.Scene(); private cam: THREE.CubeCamera; private side = 0; private back = 0; private next = new THREE.Vector3(); private things: Reflected[] = [];
  private map: any = (cubeTexture as any)(this.cubes[1].texture); /** where the shown cube was drawn; w: 0 until there is one */ private at = uniform(new THREE.Vector4());
  constructor(private renderer: THREE.WebGPURenderer, sky: Sky, private light: (p: any, n: any) => any) {
    this.cam = new THREE.CubeCamera(0.4, 900, this.cubes[0]); this.cam.coordinateSystem = renderer.coordinateSystem; this.cam.updateCoordinateSystem();
    const m = new THREE.NodeMaterial(); m.side = THREE.BackSide; m.depthWrite = false; m.fog = false; m.fragmentNode = v4(v3(sky.colour(normalize((positionWorld as any).sub((this.eye as any))))).clamp(0, 24), 1);   // (the sun's own disc is more than a half float holds, and one such texel spoils every blurred level; its glint comes from the lamp anyway)
    const dome = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), m); dome.scale.setScalar(800); dome.frustumCulled = false; dome.renderOrder = -1; dome.onBeforeRender = () => {}; this.scene.add(dome); this.dome = dome;
  }
  private dome!: THREE.Mesh; private readonly eye = uniform(new THREE.Vector3());
  add(t: Reflected) {
    const s = t.material as any, m = new THREE.NodeMaterial(); m.positionNode = s.positionNode; m.side = s.side; m.fog = false; m.name = 'mirrored ' + (s.name || '');
    m.fragmentNode = Fn(() => {
      const c: any = v3((s.colorNode as any).xyz).toVar(), glow: any = s.emissiveNode ? v3(s.emissiveNode).toVar() : v3(0), n: any = normalize((cameraWorldMatrix as any).mul(v4(s.normalNode, 0)).xyz).toVar(), rough: any = s.roughnessNode ? f(s.roughnessNode).toVar() : f(1);
      return v4(c.mul(this.light(positionWorld, n)).add(glow).add(v3(0.02).mul(f(1).sub(rough)).mul(U.sunColor as any).mul(0.1)).clamp(0, 24), 1);
    })();
    const mesh = new THREE.Mesh(t.geometry, (t.geometry as any).isInstancedBufferGeometry ? m : [m]); mesh.frustumCulled = false; this.scene.add(mesh); this.things.push(t);
  }
  /** Before the picture: the next sides. */
  update(focus: THREE.Vector3) {
    if (!this.things.length) return; const r = this.renderer, first = (this.at.value as THREE.Vector4).w === 0;
    for (let k = 0; k < (first ? 6 : SIDES); k++) {
      if (this.side === 0) { this.next.copy(focus); this.next.y += 0.85; for (const t of this.things) t.pick(this.next.x, this.next.z, REACH); this.cam.position.copy(this.next); this.cam.updateMatrixWorld(true); (this.eye.value as THREE.Vector3).copy(this.next); this.dome.position.copy(this.next); this.dome.updateMatrixWorld(true); }
      const rt = this.cubes[this.back], prev = r.getRenderTarget(), sm = r.shadowMap.enabled; (rt.texture as any).mipmapsAutoUpdate = this.side === 5;   // (the levels must be asked for from the start, or the texture is made without them)
       r.shadowMap.enabled = false;
      r.setRenderTarget(rt, this.side); r.render(this.scene, this.cam.children[this.side] as THREE.Camera); r.setRenderTarget(prev); r.shadowMap.enabled = sm;
      if (++this.side === 6) { this.side = 0; this.map.value = rt.texture; (this.at.value as THREE.Vector4).set(this.next.x, this.next.y, this.next.z, 1); this.back ^= 1; }
    }
  }
  /** xyz: light from a direction seen from a place near the car; w: how far to trust it. Things stand about a street's half width away: that much the ray is bent for the distance from the cube's own middle. */
  seen(p: any, dir: any, rough: any): any {
    const at: any = this.at, o: any = p.sub(at.xyz), d: any = normalize(o.add(dir.mul(mix(f(9), f(3), smoothstep(0, -0.5, dir.y))))), r: any = f(rough).add(smoothstep(0.14, 0.3, rough).mul(0.1)), lod: any = max(log2(max(r.mul(r).mul(390), 1)), 0);   // as wide as the shine of that roughness is, in the cube's texels
    return v4(this.map.sample(d).level(lod).xyz, smoothstep(60, 25, length(o)).mul(at.w));
  }
}
void dot; void max;
