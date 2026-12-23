// Dev page only: a street to look at cars in (sky, facades, asphalt, a few lights of its own), and stand-ins for what the lead's
// renderer does with kit's glow() and light().
import * as THREE from 'three/webgpu';
import { attribute, cameraProjectionMatrix, dot, exp, float, instanceIndex, modelViewMatrix, positionGeometry, texture, uv, vec2, vec3, vec4, positionWorld, mix, smoothstep, uniform, fract, floor, normalView, positionViewDirection, normalize, max, mx_fractal_noise_float } from 'three/tsl';
import { U, frameLights, glowCount, glows, lightCount } from '../render/kit';

const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export class Stage {
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(30, innerWidth / innerHeight, 0.05, 1500);
  sun = new THREE.DirectionalLight(0xffffff, 3); hemi = new THREE.HemisphereLight(0xbfd4ff, 0x3a352c, 0.4);
  private spots: THREE.SpotLight[] = []; private pools: THREE.PointLight[] = [];
  private glowMesh: THREE.InstancedMesh; private gp = new THREE.InstancedBufferAttribute(new Float32Array(256 * 4), 4); private gc = new THREE.InstancedBufferAttribute(new Float32Array(256 * 3), 3);
  private env: Record<string, THREE.Texture> = {}; private dome!: THREE.Mesh; private city = new THREE.Group();
  private wet = uniform(0);
  static async create(renderer: THREE.WebGPURenderer) { const s = new Stage(renderer); s.build(); s.set('day'); return s; }
  private constructor(readonly renderer: THREE.WebGPURenderer) {
    const g = new THREE.PlaneGeometry(2, 2), m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
    const ig = new THREE.InstancedBufferGeometry(); ig.index = g.index; ig.setAttribute('position', g.getAttribute('position')); ig.setAttribute('gp', this.gp); ig.setAttribute('gc', this.gc);
    const gp: any = attribute('gp', 'vec4'), c: any = modelViewMatrix.mul(vec4(gp.xyz, 1)).xyz, q: any = positionGeometry.xy;
    m.vertexNode = cameraProjectionMatrix.mul(vec4(c.add(vec3(q.x, q.y, 0).mul(gp.w)).mul(float(1).sub(float(0.15).div(c.z.negate().max(0.3)))), 1));
    const r2: any = dot(q, q).toVarying(); m.colorNode = vec4((attribute('gc', 'vec3') as any).toVarying().mul(exp(r2.mul(-7)).add(exp(r2.mul(-60)).mul(1.5)).mul(r2.oneMinus().max(0))), 1);
    void instanceIndex; this.glowMesh = new THREE.Mesh(ig, m) as any; this.glowMesh.frustumCulled = false; this.glowMesh.renderOrder = 2000; this.scene.add(this.glowMesh);
    for (let i = 0; i < 6; i++) { const s = new THREE.SpotLight(0xffffff, 0, 60, 0.5, 0.8, 1.4); this.spots.push(s); this.scene.add(s, s.target); }
    for (let i = 0; i < 6; i++) { const p = new THREE.PointLight(0xffffff, 0, 12, 1.2); this.pools.push(p); this.scene.add(p); }
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); const c2 = this.sun.shadow.camera; c2.left = c2.bottom = -7; c2.right = c2.top = 7; c2.near = 1; c2.far = 80; this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.015;
    this.scene.add(this.sun, this.sun.target, this.hemi);
  }
  private build() {
    const sky = new THREE.MeshBasicNodeMaterial({ side: THREE.BackSide, depthWrite: false }), d: any = normalize(positionGeometry), night0 = U.night as any;
    const sd: any = max(dot(d, normalize(vec3(0.75, 0.62, -0.42))), 0), cl: any = smoothstep(0.52, 0.78, mx_fractal_noise_float(vec3(d.x.div(d.y.max(0.04).add(0.15)).mul(1.1), d.z.div(d.y.max(0.04).add(0.15)).mul(1.9), 3.7), 5).mul(0.5).add(0.5)).mul(smoothstep(0.02, 0.25, d.y));
    const day: any = mix(mix(vec3(1.25, 0.95, 0.68), vec3(0.16, 0.33, 0.68), smoothstep(-0.05, 0.55, d.y)), vec3(1.7, 1.45, 1.2), cl.mul(0.8)).add(vec3(1.4, 0.9, 0.45).mul(sd.pow(6)).mul(0.9)).add(vec3(1, 0.82, 0.55).mul(sd.pow(900)).mul(60));
    sky.colorNode = vec4(mix(day, vec3(0.03, 0.026, 0.024).mul(smoothstep(0.6, -0.1, d.y)).add(vec3(0.004, 0.006, 0.012)), night0), 1);
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(900, 40, 20), sky); this.dome.renderOrder = -10; this.scene.add(this.dome);
    this.scene.add(this.city);
    const t = (f: string, srgb = false) => { const x = new THREE.TextureLoader().load('/tex/' + f); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.anisotropy = 8; x.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; return x; };
    const road = new THREE.MeshStandardNodeMaterial(), a = t('road_asphalt_albedo.jpg', true), n = t('road_asphalt_normal.jpg'), w: any = positionWorld.xz.mul(1 / 3);
    const alb: any = (texture as any)(a, w).xyz, lane: any = smoothstep(0.075, 0.06, positionWorld.x.sub(3.4).abs()).mul(smoothstep(0.5, 0.49, fract(positionWorld.z.div(9)).sub(0.5).abs().mul(1.6)));
    road.colorNode = vec4(mix(alb.mul(0.55), vec3(0.45), lane.mul(0.7)).mul(mix(float(1), float(0.45), this.wet)), 1); road.roughnessNode = mix(float(0.86), float(0.12), this.wet.mul(smoothstep(0.3, 0.62, (texture as any)(a, w.mul(0.07)).y.mul(2.4))).max(this.wet.mul(0.7)));
    road.normalMap = n; const g = new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(Array.from({ length: 4 }, (_, i) => [g.attributes.position.getX(i) / 3, -g.attributes.position.getZ(i) / 3]).flat()), 2));
    const ground = new THREE.Mesh(g, road); ground.receiveShadow = true; ground.name = 'ground'; this.scene.add(ground);
    // facades both sides: grids of windows, for reflections and a backdrop
    const night = U.night as any, wall = (tone: THREE.Color, seed: number) => {
      const m = new THREE.MeshStandardNodeMaterial({ roughness: 0.85 }), p: any = positionWorld, u: any = vec2(p.x.add(p.z), p.y).div(vec2(3.1, 3.7)), f: any = fract(u), id: any = floor(u);
      const win: any = smoothstep(0.2, 0.22, f.x).mul(smoothstep(0.8, 0.78, f.x)).mul(smoothstep(0.25, 0.27, f.y)).mul(smoothstep(0.85, 0.83, f.y)), rnd: any = fract(dot(id, vec2(12.9898, 78.233)).add(seed).sin().mul(43758.5));
      m.colorNode = vec4(mix(vec3(tone.r, tone.g, tone.b), vec3(0.03), win), 1); m.roughnessNode = mix(float(0.9), float(0.12), win);
      m.emissiveNode = vec3(1, 0.72, 0.42).mul(win).mul(rnd.greaterThan(0.62).select(rnd, float(0))).mul(night).mul(0.9); return m;
    };
    for (let i = 0; i < 26; i++) {
      const s = i % 2 ? 1 : -1, h = 12 + ((i * 37) % 40), z = -160 + Math.floor(i / 2) * 25, k = ((i * 53) % 10) / 10, c = new THREE.Color(0.2 + 0.18 * k, 0.17 + 0.15 * k, 0.13 + 0.15 * k);
      const b = new THREE.Mesh(new THREE.BoxGeometry(18, h, 23), wall(c, i)); b.position.set(s * 24, h / 2, z); this.city.add(b);
    }
    for (let i = 0; i < 14; i++) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.12, 0.35), new THREE.MeshBasicNodeMaterial()); (l.material as any).colorNode = vec4(vec3(1, 0.62, 0.28).mul(night).mul(40).add(0.02), 1); l.position.set(i % 2 ? 11 : -11, 8.5, -90 + Math.floor(i / 2) * 28); this.city.add(l); }
  }
  mode = '';
  set(mode: 'day' | 'night' | 'rain') {
    this.mode = mode; const night = mode !== 'day'; U.night.value = night ? 1 : 0; this.wet.value = U.wet.value = mode === 'rain' ? 1 : 0;
    this.sun.color.setRGB(...(night ? [1, 0.68, 0.36] : [1, 0.86, 0.66]) as [number, number, number]); this.sun.intensity = night ? 1.1 : 4.6; this.hemi.intensity = night ? 0.05 : 0.9;
    if (!this.env[mode]) {
      const g = this.glowMesh.visible, pm = new THREE.PMREMGenerator(this.renderer); this.glowMesh.visible = false; const hidden: THREE.Object3D[] = []; this.scene.traverse((o) => { if (o.userData.car && o.visible) { o.visible = false; hidden.push(o); } });
      const sh = this.sun.castShadow; this.sun.castShadow = false; this.scene.environment = null; const hi = this.hemi.intensity; if (!night) this.hemi.intensity = 2.6; this.env[mode] = pm.fromScene(this.scene, 0, 0.1, 1200, { position: v3(0, 1.2, 0) } as any).texture; this.hemi.intensity = hi; this.glowMesh.visible = g; this.sun.castShadow = sh; hidden.forEach((o) => (o.visible = true));
    }
    this.scene.environment = this.env[mode]; this.scene.environmentIntensity = 1;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping; this.renderer.toneMappingExposure = night ? 1.5 : 0.85;
  }
  focus(x: number, y: number, z: number) { this.dome.position.set(x, 0, z); const d = this.mode === 'day' ? v3(0.75, 0.62, -0.42) : v3(0.5, 1, -0.35); this.sun.target.position.set(x, y, z); this.sun.position.copy(d.normalize().multiplyScalar(35)).add(this.sun.target.position); }
  render() {
    const n = Math.min(256, glowCount()); for (let i = 0; i < n; i++) { const g = glows[i]; this.gp.setXYZW(i, g.x, g.y, g.z, g.size); this.gc.setXYZ(i, g.r, g.g, g.b); } this.gp.needsUpdate = this.gc.needsUpdate = true; (this.glowMesh.geometry as any).instanceCount = Math.max(1, n); this.glowMesh.visible = n > 0;
    let s = 0, p = 0; for (let i = 0; i < lightCount(); i++) { const l = frameLights[i]; if (l.cone) { const o = this.spots[s++]; if (!o) continue; o.position.set(l.x, l.y, l.z); o.target.position.set(l.x + l.dirX! * 10, l.y - 0.45, l.z + l.dirZ! * 10); o.color.setRGB(l.r, l.g, l.b); o.intensity = 40; o.distance = l.reach; o.angle = Math.acos(l.cone); } else { const o = this.pools[p++]; if (!o) continue; o.position.set(l.x, l.y + 0.3, l.z); o.color.setRGB(l.r, l.g, l.b); o.intensity = 9; o.distance = l.reach; } }
    for (; s < this.spots.length; s++) this.spots[s].intensity = 0; for (; p < this.pools.length; p++) this.pools[p].intensity = 0;
    this.renderer.render(this.scene, this.camera);
  }
}
void normalView; void positionViewDirection;
