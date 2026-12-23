// node --experimental-transform-types tools/vehicle/camera.check.mjs
// The picture must not tremble: the car's place on the screen moves smoothly at steady and at ragged frame rates.
import test from 'node:test';
import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
// the browser modules import without file endings; Node wants them
registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { if (s.startsWith('.')) return n(s + '.ts', c); throw e; } } });
const THREE = await import('three/webgpu'), { ChaseCam } = await import('../../src/vehicle/chaseCam.ts'), { PlayerCar } = await import('../../src/vehicle/playerCar.ts');
const city = { ground: (_x, _z, _y, o) => { o.y = 0; o.nx = o.nz = 0; o.ny = 1; o.surface = 1; return o; }, blocked: () => false }, N = { maxSpeedMult: 1, torqueMult: 1, gripMult: 1, steerBias: 0, brakeMult: 1, engineEnabled: true, nitroActive: false };
function run(dts, mode = 0) {
  const p = new PlayerCar(city); p.setModel('s3', 0, ''); p.place(0, 0, 0); const cam = new THREE.PerspectiveCamera(60, 2, 0.1, 1000), cc = new ChaseCam(cam, city); cc.mode = mode; const C = { steer: 0, throttle: 1, brake: 0, handbrake: 0 }, v = new THREE.Vector3(); let t = 0, i = 0, worst = 0, far = 0; const h = [];
  while (t < 9) { const dt = dts[i++ % dts.length]; t += dt; C.steer = t > 4 && t < 5.5 ? 0.7 : 0; C.handbrake = t > 4 && t < 4.5 ? 1 : 0; p.step(dt, C, N); cc.update(dt, p, false); v.set(p.pos.x, p.pos.y + 0.6, p.pos.z).project(cam); h.push([t, v.x, v.y]); if (t > 1) far = Math.max(far, Math.abs(v.x), Math.abs(v.y)); }
  // speed of the car across the screen (screens per second): how much it changes from one frame to the next
  for (let k = 3; k < h.length; k++) { if (h[k][0] < 0.5) continue; const a = (h[k][1] - h[k - 1][1]) / (h[k][0] - h[k - 1][0]), b = (h[k - 1][1] - h[k - 2][1]) / (h[k - 1][0] - h[k - 2][0]); worst = Math.max(worst, Math.abs(a - b)); } return { worst, far, end: h.at(-1) };
}
test('chase view: smooth at 60 fps and with ragged frames, the car stays in the picture', () => {
  const even = run([1 / 60]), rag = run([1 / 60, 1 / 38, 1 / 110, 1 / 60, 1 / 25, 1 / 75]), slow = run([1 / 30]), fast = run([1 / 120]);
  assert.ok(even.worst < 0.25, `even ${even.worst}`); assert.ok(rag.worst < 0.45, `ragged ${rag.worst}`); for (const r of [even, rag, slow, fast]) assert.ok(r.far < 0.75, `off centre ${r.far}`); assert.ok(Math.abs(slow.end[1] - fast.end[1]) < 0.02 && Math.abs(slow.end[2] - fast.end[2]) < 0.02);
});
test('the other two views keep the car or the road ahead', () => { for (const m of [1, 2]) { const r = run([1 / 60], m); assert.ok(Number.isFinite(r.worst)); if (m === 2) assert.ok(r.far < 0.8, `${r.far}`); } });
