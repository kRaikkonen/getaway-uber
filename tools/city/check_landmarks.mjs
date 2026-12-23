// Is every landmark drawn at its own place? Each one is drawn alone, with the material of the game, straight from above into a small picture;
// what the picture shows is compared with x, z and size in the landmark's own file.
// Right means: nothing outside its own box, and at least 30 % of the box's length and width filled (posts of signs are thinner than a pixel).
//   node tools/city/check_landmarks.mjs [index file: the ids that must be there] [data directory of the city] [--wrong: draws each one's neighbour instead, all must fail]
import { spawnSync } from 'node:child_process'; import fs from 'node:fs';
const wrong = process.argv.includes('--wrong'), [index = 'public/city/landmarks/index.json', data = ''] = process.argv.slice(2).filter((q) => q !== '--wrong'), want = JSON.parse(fs.readFileSync(index, 'utf8'));
const js = `
const want = ${JSON.stringify(want)}, S = 64, M = city.marks, src = M.nearGeo, g = new THREE.BufferGeometry(), out = [], fine = [];
renderer.setAnimationLoop(null); for (let i = 0; i < 200 && M.busy; i++) await new Promise((r) => setTimeout(r, 50));
for (const k in src.attributes) g.setAttribute(k, src.attributes[k]); g.setIndex(src.index); g.boundingSphere = src.boundingSphere;
const mat = M.root.children.find((o) => o.name === 'landmarks near').material[0], mesh = new THREE.Mesh(g, mat), scene = new THREE.Scene(), rt = new THREE.RenderTarget(S, S), cam = new THREE.OrthographicCamera(); mesh.frustumCulled = false; scene.add(mesh); renderer.setClearColor(0, 0);
const byId = new Map(M.parts.map((p) => [p.head.id, p]));
for (const id of want) {
  const p = byId.get(id); if (!p) { out.push(id + ': not loaded'); continue; }
  const b = new Uint8Array(await (await fetch('/city/landmarks/' + id + '.bin.gz')).arrayBuffer()), raw = b[0] === 31 && b[1] === 139 ? new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()) : b, h = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + new DataView(raw.buffer).getUint32(0, true))));
  const [w, , d] = h.size, R = Math.max(w, d) * 0.5 * 1.4 + 4, cx = h.x + w / 2, cz = h.z + d / 2, px = (2 * R) / S;
  cam.left = -R; cam.right = R; cam.top = R; cam.bottom = -R; cam.near = 1; cam.far = 1500; cam.up.set(0, 0, -1); cam.position.set(cx, p.box[4] + 300, cz); cam.lookAt(cx, 0, cz); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const v = ${wrong} ? M.parts[(M.parts.indexOf(p) + 1) % M.parts.length] : p; for (const q of M.parts) { q.slot = null; q.on = false; } v.vain = false; M.wanted = [v]; await M.bring(); if (!v.slot) { out.push(id + ': no room for it'); continue; }      // streamed: this one alone is laid into the room
  g.setDrawRange(v.slot.i, v.slot.in); renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, cam); renderer.setRenderTarget(null);
  const a = await renderer.readRenderTargetPixelsAsync(rt, 0, 0, S, S); let x0 = 99, x1 = -1, z0 = 99, z1 = -1, n = 0;
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) if (a[(j * S + i) * 4 + 3] > 0) { n++; x0 = Math.min(x0, i); x1 = Math.max(x1, i); z0 = Math.min(z0, j); z1 = Math.max(z1, j); }
  if (!n) { out.push(id + ': nothing drawn at its place (' + Math.round(cx) + ', ' + Math.round(cz) + ')'); continue; }
  const e = [cx - R + x0 * px, cx - R + (x1 + 1) * px, cz - R + z0 * px, cz - R + (z1 + 1) * px], out_ = Math.max(h.x - e[0], e[1] - h.x - w, h.z - e[2], e[3] - h.z - d) / px, full = Math.min((e[1] - e[0]) / Math.max(w, px), (e[3] - e[2]) / Math.max(d, px)); fine.push(out_);
  if (out_ > 1.2 || full < 0.3) out.push(id + ': drawn at x ' + e[0].toFixed(0) + '..' + e[1].toFixed(0) + ' z ' + e[2].toFixed(0) + '..' + e[3].toFixed(0) + ', its file says x ' + h.x.toFixed(0) + '..' + (h.x + w).toFixed(0) + ' z ' + h.z.toFixed(0) + '..' + (h.z + d).toFixed(0));
}
return { asked: want.length, loaded: M.parts.length, right: want.length - out.length, worstInPixels: +Math.max(...fine).toFixed(2), wrong: out, more: M.parts.map((p) => p.head.id).filter((i) => !want.includes(i)) };`;
const r = spawnSync('node', ['tools/shot.mjs', 'http://127.0.0.1:5180/dev/city.html' + (data ? '?data=' + data : ''), '--size', '640x400', '--timeout', '90', '--do', js], { encoding: 'utf8', timeout: 400e3 }), l = (r.stdout + r.stderr).split('\n').find((q) => q.startsWith('[do')) ?? r.stdout + r.stderr;
let q; try { q = JSON.parse(l.slice(l.indexOf('{'))); } catch { console.log('the check did not run:', l.slice(0, 900)); process.exit(2); }
console.log('landmarks asked', q.asked, 'loaded', q.loaded, 'drawn at their own x, z', q.right, '| farthest over the edge of its box', q.worstInPixels, 'pixels'); for (const t of q.wrong) console.log('  WRONG', t); if (q.more.length) console.log('  loaded but not asked for', q.more.join(' ')); process.exit(q.wrong.length ? 1 : 0);
