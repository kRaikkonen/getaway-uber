// Draw-call merging for rigid sets of meshes (the car's body, each wheel, each caliper set). three's WebGPU renderer
// pays ~15-25 us of CPU per draw (node and binding updates), and a car is ~200 parts sharing ~70 materials: the
// meshes under one rigid root that share a material (and render state) become one mesh, their geometry baked into
// the root's frame. The materials are the same objects (lamp, paint and dirt materials keep being driven as before);
// only the vertices move into a shared buffer. Transparent materials stay as they are (three sorts them per object),
// except the dirt overlay (mergeTag 'dirt'): it lies on the opaque surface under it, so its parts need no sorting, and
// left apart it was up to ~600 draws (the Impreza: 10 ms of CPU per frame).

import * as THREE from 'three/webgpu';

/** The attributes a mesh's material reads: the car's dirt bake (dirtP/N/L/T) only matters to the dirt overlays. */
function keys(m: THREE.Mesh): string[] {
  const all = Object.keys(m.geometry.attributes).sort();
  const cabin = (m.material as THREE.Material).userData.cabinP;
  return (m.userData.mergeTag === 'dirt' ? all : all.filter((k) => !k.startsWith('dirt'))).filter((k) => k !== 'cabinP' || cabin);
}

function signature(m: THREE.Mesh): string | null {
  const g = m.geometry;
  const parts: string[] = [];
  for (const k of keys(m)) {
    const a = g.attributes[k] as THREE.BufferAttribute;
    if ((a as any).isInterleavedBufferAttribute || (a as any).isInstancedBufferAttribute) return null;
    parts.push(`${k}:${a.itemSize}:${a.normalized ? 1 : 0}:${(a.array as any).constructor.name}`);
  }
  return parts.join('|');
}

/**
 * Merges the opaque meshes under root (not below the stop nodes, not depth proxies) that share material, render
 * order, shadow flags, layers, visibility and userData.mergeTag. Returns original mesh -> merged mesh (meshes left
 * alone are not in the map). The merged meshes are children of root; the originals are removed.
 */
export function mergeRigid(root: THREE.Object3D, stop: Set<THREE.Object3D> = new Set()): Map<THREE.Mesh, THREE.Mesh> {
  root.updateWorldMatrix(true, true);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const buckets = new Map<string, THREE.Mesh[]>();
  const walk = (o: THREE.Object3D) => {
    if (stop.has(o)) return;
    const m = o as THREE.Mesh;
    if (m.isMesh && !(m as any).isInstancedMesh && !(m as any).isSkinnedMesh && !Array.isArray(m.material)
      && (!m.material.transparent || m.userData.mergeTag === 'dirt') && !m.morphTargetInfluences) {
      const sig = signature(m);
      if (sig) {
        const mat = m.material as THREE.Material;
        const k = [mat.id, m.renderOrder, m.castShadow, m.receiveShadow, m.layers.mask, m.visible, m.userData.mergeTag ?? '', m.frustumCulled, sig].join('/');
        let b = buckets.get(k);
        if (!b) buckets.set(k, (b = []));
        b.push(m);
      }
    }
    for (const c of o.children) walk(c);
  };
  for (const c of root.children) walk(c);

  const map = new Map<THREE.Mesh, THREE.Mesh>();
  const v = new THREE.Vector3(), nm = new THREE.Matrix3(), m3 = new THREE.Matrix3();
  for (const list of buckets.values()) {
    if (list.length < 2) continue;
    // the vertices each part uses (sub-meshes share their mesh's vertex buffer)
    const used = list.map((m) => {
      const g = m.geometry, n = g.getAttribute('position').count;
      const remap = new Int32Array(n).fill(-1);
      let k = 0;
      if (g.index) {
        const ix = g.index, s = g.drawRange.start, e = Math.min(ix.count, s + g.drawRange.count);
        for (let i = s; i < e; i++) { const x = ix.getX(i); if (remap[x] < 0) remap[x] = k++; }
      } else for (let i = 0; i < n; i++) remap[i] = k++;
      return { remap, count: k };
    });
    let nv = 0, ni = 0;
    list.forEach((m, j) => { nv += used[j].count; const g = m.geometry; ni += g.index ? Math.min(g.index.count - g.drawRange.start, g.drawRange.count) : used[j].count; });
    const first = list[0].geometry;
    const out: Record<string, THREE.BufferAttribute> = {};
    for (const k of keys(list[0])) {
      const a = first.attributes[k] as THREE.BufferAttribute;
      const C = (a.array as any).constructor;
      out[k] = new THREE.BufferAttribute(new C(nv * a.itemSize), a.itemSize, a.normalized);
    }
    const idx = nv < 65536 ? new Uint16Array(ni) : new Uint32Array(ni);
    let vo = 0, io = 0;
    list.forEach((m, j) => {
      const g = m.geometry, { remap, count } = used[j];
      const rel = new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld);
      nm.getNormalMatrix(rel);
      m3.setFromMatrix4(rel);
      const flip = rel.determinant() < 0;   // three draws a mirrored mesh with the other winding: bake that in
      for (const k of Object.keys(out)) {
        const src = g.getAttribute(k) as THREE.BufferAttribute, dst = out[k], is = src.itemSize;
        const sa = src.array as any, da = dst.array as any;
        for (let i = 0; i < remap.length; i++) {
          const r = remap[i];
          if (r < 0) continue;
          const d = (vo + r) * is;
          if (k === 'position') { v.fromBufferAttribute(src, i).applyMatrix4(rel); da[d] = v.x; da[d + 1] = v.y; da[d + 2] = v.z; }
          else if (k === 'normal') { v.fromBufferAttribute(src, i).applyMatrix3(nm).normalize(); da[d] = v.x; da[d + 1] = v.y; da[d + 2] = v.z; }
          else if (k === 'tangent') {
            v.set(src.getX(i), src.getY(i), src.getZ(i)).applyMatrix3(m3).normalize();
            da[d] = v.x; da[d + 1] = v.y; da[d + 2] = v.z; da[d + 3] = src.getW(i);   // w as is: three's bitangent then matches the unmerged mesh
          } else for (let c = 0; c < is; c++) da[d + c] = sa[i * is + c];
        }
      }
      if (g.index) {
        const ix = g.index, s = g.drawRange.start, e = Math.min(ix.count, s + g.drawRange.count);
        for (let i = s; i + 2 < e; i += 3) {
          const a = remap[ix.getX(i)] + vo, b = remap[ix.getX(i + 1)] + vo, c = remap[ix.getX(i + 2)] + vo;
          idx[io++] = a; idx[io++] = flip ? c : b; idx[io++] = flip ? b : c;
        }
      } else {
        for (let i = 0; i + 2 < count; i += 3) { idx[io++] = vo + i; idx[io++] = vo + (flip ? i + 2 : i + 1); idx[io++] = vo + (flip ? i + 1 : i + 2); }
      }
      vo += count;
    });
    const geo = new THREE.BufferGeometry();
    for (const k of Object.keys(out)) geo.setAttribute(k, out[k]);
    geo.setIndex(new THREE.BufferAttribute(idx.subarray(0, io), 1));
    geo.computeBoundingSphere();
    geo.computeBoundingBox();
    const s = list[0];
    const merged = new THREE.Mesh(geo, s.material);
    merged.name = `${root.name || 'rigid'}#merged:${(s.material as THREE.Material).name}`;
    merged.renderOrder = s.renderOrder;
    merged.castShadow = s.castShadow; merged.receiveShadow = s.receiveShadow;
    merged.layers.mask = s.layers.mask;
    merged.visible = s.visible;
    merged.frustumCulled = s.frustumCulled;
    merged.userData = { ...s.userData, mergedFrom: list.length };
    root.add(merged);
    for (const m of list) { m.removeFromParent(); map.set(m, merged); }
  }
  return map;
}

