// ?google: the game's streets, police and cars inside Google's live photorealistic model of the real city (which is only shown: see tiles.ts).
import * as THREE from 'three/webgpu';
import { Fn, float, materialReference, max, mix, normalWorld, output, positionWorld, smoothstep, vec3, vec4 } from 'three/tsl';
import type { View } from '../render/view';
import type { City } from '../city/city';
import { U } from '../render/kit';
import { GoogleTiles } from './tiles';

export const googleKey = (): string => (import.meta.env.VITE_GOOGLE_MAPS_KEY ?? '').trim();
/** NAVD88 1291 m is y = 0 in the city; the geoid lies ~17 m under the ellipsoid there. */
const UP = -1291 + 17.0;
export async function startGoogle(view: View, city: City): Promise<GoogleTiles> {
  const F = view.fields, up = Number(new URLSearchParams(location.search).get('up') ?? 0);
  // the photographs carry their own daylight: shown as they are by day; at night they stand in for the surface's colour under our lamps.
  // One node graph for all tiles (the picture is read through the material): one shader, not one per tile
  const colour: any = Fn(() => {
    const c: any = (materialReference as any)('map', 'texture').xyz, p: any = positionWorld, n: any = normalWorld, above: any = max(p.y.sub(F.groundAt(p.xz)), 0);
    const lamps: any = F.irradiance(p, n, above).div(Math.PI).add(vec3(0.010, 0.012, 0.018));
    return c.mul(mix(vec3(1.75, 1.7, 1.62), lamps.mul(1.5), U.night));
  })(), mirror: any = Fn(() => { const p: any = positionWorld, above: any = max(p.y.sub(F.groundAt(p.xz)), 0); return smoothstep(0.86, 0.97, (normalWorld as any).y).mul(smoothstep(2.5, 0.8, above)).mul(U.wet).mul(float(0.45)); })();
  const out: any = vec4((output as any).rgb, float(1).sub(mirror));
  const dress = (map: THREE.Texture) => { const m = new THREE.MeshBasicNodeMaterial(); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; m.map = map; m.userData.map = map; m.colorNode = colour; (m as any).outputNode = out; return m; };
  const g = new GoogleTiles(googleKey(), UP + up, dress); await g.start(); view.scene.add(g.root);
  const hide = () => city.root.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.layers.disableAll(); }); hide(); setInterval(hide, 1500);
  const s = document.createElement('style'); s.textContent = '.radar{display:none!important}'; document.head.append(s);   // Google's content may not stand beside another map
  return g;
}
