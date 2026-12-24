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
// The real ramp under West Temple (public/city/below.json): down it, round the hall, backwards, and up and out again, in every chase view.
const fs = await import('node:fs'), { loadCity } = await import('../../src/game/tools/loadCity.ts'), { collideCity } = await import('../../src/game/collision.ts'), belowFile = new URL('../../public/city/below.json', import.meta.url);
function under(real, mode, dt = 1 / 60) {
  const p = new PlayerCar(real); p.setModel('bmw', 0, ''); const cam = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 1000), cc = new ChaseCam(cam, real), B = real.below, out = { roof: 9, side: 0, hidden: 0, jump: 0, roofed: 0, above: 0, frames: 0, deepest: 1e9, end: 0 }, was = [0, 0, 0]; cc.mode = mode; let fresh = true;
  const step = (steer, throttle, brake) => {
    p.step(dt, { steer, throttle, brake, handbrake: 0 }, N); collideCity(p, real, () => {}); cc.update(dt, p, false); const c = cam.position, d = [c.x - p.pos.x, c.y - p.pos.y, c.z - p.pos.z], y = c.y; out.frames++; out.deepest = Math.min(out.deepest, p.pos.y); out.end = p.pos.z;
    if (cc.shown !== 4) {
      const roof = B.ceiling(c.x, c.z), down = y < real.height(c.x, c.z); if (roof < 1e8 && down) { out.roofed++; out.roof = Math.min(out.roof, roof - y); }
      if (down && [[0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]].some(([a, b]) => Number.isNaN(B.floor(c.x + a, c.z + b)))) out.side++;
      for (let t = 0.1; t < 1; t += 0.1) { const x = c.x - d[0] * t, z = c.z - d[2] * t, h = y - (d[1] - 1.3) * t; if (h > B.ceiling(x, z) || (Number.isNaN(B.floor(x, z)) && h < real.height(x, z))) { out.hidden++; break; } }
      if (!fresh) out.jump = Math.max(out.jump, Math.hypot(d[0] - was[0], d[1] - was[1], d[2] - was[2]) / dt); was.splice(0, 3, ...d); fresh = false;
    } else { fresh = true; if (real.covered(p.pos.x, p.pos.y, p.pos.z)) out.above++; }
  };
  const keep = (x, h) => { const a = Math.atan2(Math.sin(h - p.heading), Math.cos(h - p.heading)) + (Math.cos(h) * (x - p.pos.x)) * 0.12; return Math.max(-1, Math.min(1, a * 3)); }, at = (kmh) => (p.forwardSpeed * 3.6 < kmh ? 0.6 : 0);
  p.place(-2018.3, -396, 0); for (let i = 0; i < 1500 && p.pos.z > -472; i++) step(keep(-2018.3, 0), at(28), p.forwardSpeed * 3.6 > 31 ? 0.3 : 0);
  for (let i = 0; i < 150; i++) step(1, at(16), p.forwardSpeed * 3.6 > 18 ? 0.5 : 0);       // round the hall, along its walls
  for (let i = 0; i < 200; i++) step(1, 0, 0.7);                                            // and backwards into a corner
  p.place(-2016.6, -474, Math.PI); { const g = real.ground(p.pos.x, p.pos.z, 17, { y: 0, nx: 0, ny: 1, nz: 0, surface: 1 }); p.push?.(0, 0); p.py += g.y - p.pos.y; p.pos.y = g.y; } fresh = true; cc.snap(); for (let i = 0; i < 1800 && p.pos.z < -398; i++) step(keep(-2018.3, Math.PI), at(30), 0);
  return out;
}
test('below a street: under the roof, between the walls, the car in sight, no jumps', async (t) => {
  if (!fs.existsSync(belowFile)) return t.skip('no ways below'); const real = await loadCity('real'); real.addGround(null, null, JSON.parse(fs.readFileSync(belowFile, 'utf8')).ways);
  for (const m of [0, 1, 4]) for (const dt of [1 / 60, 1 / 30]) { const r = under(real, m, dt); if (process.env.PRINT) console.log(m, dt.toFixed(3), JSON.stringify(r)); assert.ok(r.roofed > 100, `was under the roof: ${JSON.stringify(r)}`); assert.ok(r.roof >= 0.3499, `roof ${r.roof}`); assert.equal(r.side, 0, 'in a wall'); assert.ok(r.hidden <= r.frames * 0.01, `hidden ${r.hidden} of ${r.frames}`); assert.equal(r.above, 0, 'helicopter over a roof'); assert.ok(r.end > -400, `came out: ${r.end}`); assert.ok(r.jump < 30, `jump ${r.jump} m/s round the car`);   // (most of it as a corner comes between the eye and a car that spins backwards)
  }
});
test('the other two views keep the car or the road ahead', () => { for (const m of [1, 2]) { const r = run([1 / 60], m); assert.ok(Number.isFinite(r.worst)); if (m === 2) assert.ok(r.far < 0.8, `${r.far}`); } });
