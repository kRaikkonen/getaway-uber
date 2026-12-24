// Boss-race routes tried on the city's real road graph, with the game's own snapping, router and boss driver. Reads the game, changes nothing in it.
//   node --no-warnings --experimental-transform-types tools/region/routes.mjs
import { loadCity } from '../../src/game/tools/loadCity.ts';
import { RoadNet, Path, newLoc } from '../../src/game/ai/roadnet.ts';
import { Router, RACER } from '../../src/game/ai/astar.ts';
import { courseOf } from '../../src/game/ai/race.ts';
import { BOSSES } from '../../src/game/data.ts';
import { MemoryStore, controls } from '../../src/game/bot.ts';
import { FakePlayer } from '../../src/game/fakePlayer.ts';
import { Game } from '../../src/game/game.ts';

const city = await loadCity('real'), net = new RoadNet(city.graph), router = new Router(net), w = { city, net, router }, pt = { x: 0, z: 0, dx: 0, dz: 0 }, q = { ...pt };
const NEW = {
  'State Street drag (600 South to 2nd Avenue)': [[-1536, 877], [-1537, 395], [-1537, -92], [-1540, -816]],
  '700 East out and back (South Temple, 600 South)': [[-83, -573], [-82, -92], [-82, 393], [-82, 877], [394, 876], [394, 398], [394, -92], [394, -573], [-83, -573]],
  'Avenues stairs (letters between 1st and 2nd Avenue)': [[-1540, -816], [-1141, -834], [-1142, -706], [-764, -706], [-764, -833], [-384, -833], [-384, -706], [120, -706], [120, -833], [629, -832], [628, -706], [1132, -706], [1132, -832], [1488, -706], [1488, -572]],
  'Hospital hill (500 South, Foothill, Capecchi, Medical, Red Butte, Fort Douglas)': [[1449, 636], [2418, 631], [2863, 762], [2897, 206], [2795, -168], [2844, -387], [3156, -678], [3579, -283], [3360, -59], [3341, 255], [3489, 152]],
  'Research Park ring': [[3489, 152], [3662, 304], [3369, 697], [3823, 150], [3877, 759], [3662, 304], [3489, 152]],
  'Campus loop (University Street, North Campus, Capecchi, South Campus)': [[1489, 395], [1489, -321], [1915, -431], [2132, -753], [2795, -168], [2897, 206], [2363, 549], [1489, 395]],
  'Capitol foot to Foothill (long sprint)': [[-1540, -816], [-1537, -572], [-385, -573], [630, -573], [1488, -572], [1490, -90], [1489, 395], [2363, 549], [2897, 206], [2863, 762]],
};
const deg = (a, b) => Math.abs(Math.atan2(a.dx * b.dz - a.dz * b.dx, a.dx * b.dx + a.dz * b.dz)) * 180 / Math.PI;
function leg(a, b, strict, hx, hz) { const p = new Path(net), A = newLoc(), B = newLoc(); net.locate(net.nx[a], net.nz[a], A, 0, 0, 1); net.locate(net.nx[b], net.nz[b], B, 0, 0, 1); const ok = router.route(p, A, hx, hz, B, { ...RACER, wrongWay: !strict, limit: 5000, uturn: 0 }); return ok ? p : null; }
function check(name, at) {
  const c = courseOf(w, { at, n: 1 }), off = at.map(([x, z], i) => Math.hypot(net.nx[c[i]] - x, net.nz[c[i]] - z)); let L = 0, S = 0, T = 0, wrong = 0, legMax = 0, edges = 0, shut = 0, rise = 0, bad = '', hx = 0, hz = 0, y0 = 1e9, y1 = -1e9, straight = 0, run = 0;
  if (c.length !== at.length || Math.max(...off) > 60) bad += ' SNAP(' + Math.max(...off).toFixed(0) + ' m)';
  for (let i = 1; i < c.length; i++) {
    const p = leg(c[i - 1], c[i], false, hx, hz), s = leg(c[i - 1], c[i], true, hx, hz); if (!p) { bad += ' NO WAY ' + i; continue; } const l = p.left(); L += l; S += s ? s.left() : NaN; legMax = Math.max(legMax, l); edges = Math.max(edges, p.n);
    for (let k = p.i; k < p.n; k++) if (net.oneway[p.de[k] >> 1] && p.de[k] & 1) wrong += k === p.n - 1 ? p.endS : net.len[p.de[k] >> 1];
    for (let d = 0; d < l; d += 5) { p.ahead(d, 0, pt); if (city.blocked(pt.x, pt.z, 1.1)) shut++; const y = city.height(pt.x, pt.z); y0 = Math.min(y0, y); y1 = Math.max(y1, y); if (d + 30 < l) { p.ahead(d + 30, 0, q); if (deg(pt, q) > 50) { if (!T || d > check.last + 60 || check.leg !== i) { T++; check.last = d; check.leg = i; } run = 0; } else { run += 5; straight = Math.max(straight, run); } } }
    p.ahead(l - 1, 0, pt); if (hx || hz) { const h = { dx: hx, dz: hz }; p.ahead(12, 0, q); if (deg(h, q) > 50) T++; } hx = pt.dx; hz = pt.dz;
  }
  console.log(`${name}\n   ${(L / 1000).toFixed(2)} km, ${T} sharp turns, longest straight ${straight.toFixed(0)} m, longest leg ${legMax.toFixed(0)} m, height ${y0.toFixed(0)}..${y1.toFixed(0)} m; against one-way ${wrong.toFixed(0)} m, length keeping to one-ways ${(S / 1000).toFixed(2)} km; blocked points on the middle line ${shut}; most edges in a leg ${edges}/128${bad}`);
}
console.log('--- the four of today'); for (const b of BOSSES) check(`#${b.n} ${b.name}`, b.at);
console.log('--- proposed on the present map'); for (const [n, at] of Object.entries(NEW)) check(n, at);
console.log('--- driven by the boss alone (WRX of #1, player parked)');
const row = BOSSES[3], keep = row.at;
for (const [name, at] of Object.entries(NEW)) {
  row.at = at; const p = new FakePlayer(city), g = new Game(city, p, new MemoryStore(), 1), P = g.garage.profile, c = g.garage.add('wrx'); c.durability = c.fuel = c.reliability = 1e4; g.garage.clampCar(c); P.selected = c.uid; P.bosses = 3; const r = g.cmd({ t: 'race', boss: 1 }); if (!r.ok) { console.log(name, r.why); continue; }
  let t = 0, stuck = 0, top = 0; const idle = controls(); for (; t < 420 && g.view.phase === 'race'; t += 1 / 60) { p.step(1 / 60, idle, g.mods()); g.update(1 / 60, idle); g.police.bust = 0; if (g.race) { stuck = Math.max(stuck, g.race.drv.stuckFor); top = Math.max(top, g.race.boss.u); } }
  console.log(`   ${name}: ${g.view.result?.outcome ?? 'unfinished'}, ${t.toFixed(0)} s, boss top ${(top * 3.6).toFixed(0)} km/h, longest standstill ${stuck.toFixed(1)} s, checkpoints ${g.race?.bossNext ?? 'all'}/${at.length - 1}`);
}
row.at = keep;
