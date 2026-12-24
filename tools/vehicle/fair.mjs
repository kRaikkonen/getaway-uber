// Even panels from the original ones. The painted panels of most of the source models (as their makers published them) are long, uneven
// triangles; the light runs straight across each of them and breaks at its edges: a reflection gets teeth. The corners themselves, and the
// directions their makers gave them, are good. So: every panel is cut into even triangles of some 4 cm, its outlines and creases follow curves
// through their own corners, and in between both the sheet and its normals are the smoothest that keep to the corners of the original (they bend
// least, as a thin plate does). Across a fold the light breaks as it did; at the border of a small radius nothing swings over into the wide panel.
const sub = (P, a, b) => [P[3 * a] - P[3 * b], P[3 * a + 1] - P[3 * b + 1], P[3 * a + 2] - P[3 * b + 2]], cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2], len = (u) => Math.hypot(u[0], u[1], u[2]);
const unit = (u) => { const l = len(u) || 1; return [u[0] / l, u[1] / l, u[2] / l]; }, DEG = Math.PI / 180;

export function fair(g, { edge = 0.04, hard = 24, hold = 3, reach = 22, widest = 0.15, ease = 1, most = 0.0025, log = () => {} } = {}) {
  // ---- corners in one place (and on one side of a sheet) are one point
  const nv = g.pos.length / 3, P = [], N0 = [], cell = new Map(), pid = new Int32Array(nv), q = 1 / 3e-4;
  for (let i = 0; i < nv; i++) {
    const x = g.pos[3 * i], y = g.pos[3 * i + 1], z = g.pos[3 * i + 2], n = [g.nrm[3 * i], g.nrm[3 * i + 1], g.nrm[3 * i + 2]], c = [x * q, y * q, z * q].map(Math.floor); let hit = -1;
    for (let k = 0; k < 27 && hit < 0; k++) { const l = cell.get(`${c[0] + (k % 3) - 1},${c[1] + (((k / 3) | 0) % 3) - 1},${c[2] + ((k / 9) | 0) - 1}`); if (l) for (const j of l) if (Math.hypot(P[3 * j] - x, P[3 * j + 1] - y, P[3 * j + 2] - z) < 2e-4 && dot(N0[j], n) > 0.35) { hit = j; break; } }
    if (hit < 0) { hit = P.length / 3; P.push(x, y, z); N0.push(n); const k = c.join(); (cell.get(k) ?? cell.set(k, []).get(k)).push(hit); } pid[i] = hit;
  }
  const n0 = P.length / 3; let F = [];   // a face: its points, the uv of its corners, its material, whether it is the narrow side of a radius
  for (let t = 0; t < g.idx.length; t += 3) { const v = [g.idx[t], g.idx[t + 1], g.idx[t + 2]], p = v.map((i) => pid[i]); if (p[0] === p[1] || p[1] === p[2] || p[0] === p[2] || len(cross(sub(P, p[1], p[0]), sub(P, p[2], p[0]))) < 1e-10) continue; F.push({ p, uv: v.map((i) => [g.uv[2 * i], g.uv[2 * i + 1]]), n: v.map((i) => [g.nrm[3 * i], g.nrm[3 * i + 1], g.nrm[3 * i + 2]]), m: g.mat[v[0]], strip: false, h: 0 }); const f = F[F.length - 1], d = [0, 1, 2].map((k) => len(sub(P, p[k], p[(k + 1) % 3]))); f.h = len(cross(sub(P, p[1], p[0]), sub(P, p[2], p[0]))) / Math.max(...d); }
  const M = 4194304, ek = (a, b) => (a < b ? a * M + b : b * M + a), normal = (f) => unit(cross(sub(P, f.p[1], f.p[0]), sub(P, f.p[2], f.p[0])));
  const edges = () => { const E = new Map(); F.forEach((f, i) => { for (let k = 0; k < 3; k++) { const e = ek(f.p[k], f.p[(k + 1) % 3]); const l = E.get(e); l ? l.push(i, k) : E.set(e, [i, k]); } }); return E; };
  // ---- which edges stay as they are: 2 outlines and sharp folds (the light breaks there), 1 the borders of a radius
  const kindOf = new Map(), curveOf = new Map(), A0 = new Float64Array(n0), E0 = edges(), FN = F.map(normal); let sharp = 0, soft = 0;
  F.forEach((f) => { const a = len(cross(sub(P, f.p[1], f.p[0]), sub(P, f.p[2], f.p[0]))) / 6; for (const p of f.p) A0[p] += a; });
  for (const [e, l] of E0) {
    const a = Math.floor(e / M), b = e % M; let k = 0;
    if (l.length !== 4) k = 2; else {
      const f = F[l[0]], h = F[l[2]], c = Math.acos(Math.max(-1, Math.min(1, dot(FN[l[0]], FN[l[2]])))) / DEG, at = (x, p) => x.n[x.p.indexOf(p)], split = Math.min(dot(at(f, a), at(h, a)), dot(at(f, b), at(h, b))) < Math.cos(9 * DEG), L = len(sub(P, a, b)), hi = (i) => { const x = F[i], u = cross(sub(P, x.p[1], x.p[0]), sub(P, x.p[2], x.p[0])); return len(u) / L; }, ha = hi(l[0]), hb = hi(l[2]);
      if (split || f.m !== h.m) k = 2; else if (c > hard) k = 1; else if (c > 4.5 && Math.min(ha, hb) < 0.02 && Math.min(ha, hb) < 0.38 * Math.max(ha, hb)) { k = 1; (ha < hb ? f : h).strip = true; }
    }
    if (k) { kindOf.set(e, k); k > 1 ? sharp++ : soft++; }
  }
  // ---- outlines and creases as curves through their points
  const chain = new Map(); for (const [e, k] of kindOf) { const a = Math.floor(e / M), b = e % M; for (const [x, y] of [[a, b], [b, a]]) (chain.get(x) ?? chain.set(x, [[], [], []]).get(x))[k].push(y); }
  const tangent = (a, b, k) => { const c = chain.get(a)[k]; if (c.length !== 2) return null; const o = c[0] === b ? c[1] : c[0], u = sub(P, b, a), v = sub(P, a, o), lu = len(u), lv = len(v); if (dot(u, v) < 0.8 * lu * lv) return null; return [0, 1, 2].map((i) => ((u[i] / lu) * lv + (v[i] / lv) * lu) / (lu + lv)); };   // its direction at a, going towards b
  for (const [e, k] of kindOf) { const a = Math.floor(e / M), b = e % M, L = len(sub(P, a, b)), d = unit(sub(P, b, a)), ta = tangent(a, b, k), tb = tangent(b, a, k); curveOf.set(e, { a: P.slice(3 * a, 3 * a + 3), b: P.slice(3 * b, 3 * b + 3), ta: (ta ?? (tb ? d : d)).map((x) => x * L), tb: (tb ? tb.map((x) => -x) : d).map((x) => x * L), from: a, t0: 0, t1: 1 }); }
  const on = (c, t) => [0, 1, 2].map((i) => c.a[i] * (2 * t ** 3 - 3 * t * t + 1) + c.ta[i] * (t ** 3 - 2 * t * t + t) + c.b[i] * (3 * t * t - 2 * t ** 3) + c.tb[i] * (t ** 3 - t * t));
  // ---- even triangles: the longest edges are halved first, at the end every pair of triangles takes its better diagonal
  const flips = () => {
    let n = 0; const E = edges(), used = new Uint8Array(F.length);
    for (const [e, l] of E) {
      if (l.length !== 4 || kindOf.has(e) || used[l[0]] || used[l[2]]) continue; const f = F[l[0]], h = F[l[2]], a = f.p[l[1]], b = f.p[(l[1] + 1) % 3], c = f.p[(l[1] + 2) % 3], d = h.p[(l[3] + 2) % 3]; if (c === d || h.p[l[3]] !== b || E.has(ek(c, d)) || f.strip !== h.strip) continue;
      const fa = f.uv[l[1]], fb = f.uv[(l[1] + 1) % 3], fc = f.uv[(l[1] + 2) % 3], hb = h.uv[l[3]], ha = h.uv[(l[3] + 1) % 3], hd = h.uv[(l[3] + 2) % 3], na = f.n[l[1]], nb = f.n[(l[1] + 1) % 3], nc = f.n[(l[1] + 2) % 3], nd = h.n[(l[3] + 2) % 3]; if (Math.abs(fa[0] - ha[0]) + Math.abs(fa[1] - ha[1]) + Math.abs(fb[0] - hb[0]) + Math.abs(fb[1] - hb[1]) > 1e-4) continue;
      const ang = (x, y, z) => { const u = sub(P, y, x), v = sub(P, z, x); return Math.acos(Math.max(-1, Math.min(1, dot(u, v) / (len(u) * len(v) || 1)))); }; if (ang(c, a, b) + ang(d, a, b) < Math.PI + 0.02) continue;
      const nf = normal(f), nh = normal(h); if (dot(nf, nh) < 0.97) continue; const f2 = { p: [c, a, d], uv: [fc, fa, hd], n: [nc, na, nd] }, h2 = { p: [d, b, c], uv: [hd, fb, fc], n: [nd, nb, nc] }, x = normal(f2), y = normal(h2); if (dot(x, nf) < 0.95 || dot(y, nh) < 0.95 || dot(x, y) < 0.95) continue;
      const side = (F_) => len(cross(sub(P, F_.p[1], F_.p[0]), sub(P, F_.p[2], F_.p[0]))); if (Math.min(side(f2), side(h2)) < 1e-9) continue;
      Object.assign(f, f2); Object.assign(h, h2); used[l[0]] = used[l[2]] = 1; n++;
    }
    return n;
  };
  for (let pass = 0; pass < 60; pass++) {
    const E = edges(), long = []; for (const [e, l] of E) { const L = len(sub(P, Math.floor(e / M), e % M)); if (L > edge) long.push([L, e, l]); } if (!long.length) break; long.sort((a, b) => b[0] - a[0]); const used = new Uint8Array(F.length), add = []; let cutN = 0;
    for (const [L, e, l] of long) {
      if (L < long[0][0] * 0.45) break; let busy = false; for (let i = 0; i < l.length; i += 2) busy ||= used[l[i]]; if (busy) continue; const a = Math.floor(e / M), b = e % M, m = P.length / 3, k = kindOf.get(e), c = curveOf.get(e);
      if (c) { const t = (c.t0 + c.t1) / 2; P.push(...on(c, t)); const head = c.from === a; kindOf.delete(e); curveOf.delete(e); kindOf.set(ek(a, m), k); kindOf.set(ek(m, b), k); curveOf.set(ek(a, m), head ? { ...c, from: a, t1: t } : { ...c, from: m, t0: t }); curveOf.set(ek(m, b), head ? { ...c, from: m, t0: t } : { ...c, from: b, t1: t }); }
      else P.push((P[3 * a] + P[3 * b]) / 2, (P[3 * a + 1] + P[3 * b + 1]) / 2, (P[3 * a + 2] + P[3 * b + 2]) / 2);
      for (let i = 0; i < l.length; i += 2) { const f = F[l[i]], s = l[i + 1], x = f.p[s], y = f.p[(s + 1) % 3], z = f.p[(s + 2) % 3], ux = f.uv[s], uy = f.uv[(s + 1) % 3], uz = f.uv[(s + 2) % 3], um = [(ux[0] + uy[0]) / 2, (ux[1] + uy[1]) / 2], nx = f.n[s], ny = f.n[(s + 1) % 3], nz = f.n[(s + 2) % 3], nm = unit([nx[0] + ny[0], nx[1] + ny[1], nx[2] + ny[2]]); used[l[i]] = 1; f.p = [x, m, z]; f.uv = [ux, um, uz]; f.n = [nx, nm, nz]; add.push({ ...f, p: [m, y, z], uv: [um, uy, uz], n: [nm, ny, nz] }); }
      cutN++;
    }
    F.push(...add); if (!cutN) break;
  }
  for (let i = 0; i < 12 && flips(); i++);   // (only now: until here every point lies on an original triangle and carries exactly what that had there)
  // ---- the smoothest field over a set of triangles: it bends least (rows: where that is asked), and holds to what is given with its weight
  const solve = (n, tri, rows, fixed, keep, tau, x0) => {
    const W = Array.from({ length: n }, () => new Map()), A = new Float64Array(n);
    for (let t = 0; t < F.length; t++) { const f = F[t], T = len(cross(sub(P, f.p[1], f.p[0]), sub(P, f.p[2], f.p[0]))) / 2; for (let k = 0; k < 3; k++) { const a = tri[3 * t + k], b = tri[3 * t + ((k + 1) % 3)], c = f.p[(k + 2) % 3], w = Math.max(0.03, Math.min(4, dot(sub(P, f.p[k], c), sub(P, f.p[(k + 1) % 3], c)) / (2 * T || 1e-9))) / 2; A[a] += T / 3; W[a].set(b, (W[a].get(b) ?? 0) + w); W[b].set(a, (W[b].get(a) ?? 0) + w); } }
    const off = new Uint32Array(n + 1); for (let i = 0; i < n; i++) off[i + 1] = off[i] + W[i].size; const to = new Uint32Array(off[n]), we = new Float64Array(off[n]), sum = new Float64Array(n); for (let i = 0; i < n; i++) { let o = off[i]; for (const [j, w] of W[i]) { to[o] = j; we[o++] = w; sum[i] += w; } }
    const r1 = new Float64Array(n), K = (x, r) => {
      for (let i = 0; i < n; i++) { let s = -sum[i] * x[i]; for (let o = off[i]; o < off[i + 1]; o++) s += we[o] * x[to[o]]; r[i] = -tau * s; r1[i] = rows[i] && A[i] ? s / A[i] : 0; }
      for (let i = 0; i < n; i++) { const s = r1[i]; if (!s) continue; r[i] -= sum[i] * s; for (let o = off[i]; o < off[i + 1]; o++) r[to[o]] += we[o] * s; } for (let i = 0; i < n; i++) r[i] = fixed[i] ? 0 : r[i] + keep[i] * x[i]; };
    const D = new Float64Array(n); for (let i = 0; i < n; i++) { if (rows[i] && A[i]) { D[i] += (sum[i] * sum[i]) / A[i]; for (let o = off[i]; o < off[i + 1]; o++) D[to[o]] += (we[o] * we[o]) / A[i]; } D[i] += keep[i] + tau * sum[i]; } for (let i = 0; i < n; i++) if (!D[i]) D[i] = 1;
    return [0, 1, 2].map((c) => {   // conjugate gradients for the change of each component
      const s0 = Float64Array.from({ length: n }, (_, i) => x0[3 * i + c]), x = new Float64Array(n), r = new Float64Array(n), z = new Float64Array(n), d = new Float64Array(n), h = new Float64Array(n); K(s0, h); let rz = 0; for (let i = 0; i < n; i++) { r[i] = fixed[i] ? 0 : keep[i] * s0[i] - h[i]; z[i] = r[i] / D[i]; d[i] = z[i]; rz += r[i] * z[i]; }
      const r0 = rz; for (let k = 0; k < 4000 && rz > r0 * 1e-11 && rz > 0; k++) { K(d, h); let dh = 0; for (let i = 0; i < n; i++) dh += d[i] * h[i]; if (!(dh > 0)) break; const a = rz / dh; let nz = 0; for (let i = 0; i < n; i++) { x[i] += a * d[i]; r[i] -= a * h[i]; z[i] = r[i] / D[i]; nz += r[i] * z[i]; } const q2 = nz / rz; rz = nz; for (let i = 0; i < n; i++) d[i] = z[i] + q2 * d[i]; } return x;
    });
  };
  // ---- the normals first, on the panels cut apart at every fold: the corners' own ones hold, borders of a radius go straight from corner to corner
  const n = P.length / 3, E = edges(), at = Array.from({ length: n }, () => []), tri = new Uint32Array(F.length * 3), own = [], nn = [], soft1 = new Uint8Array(n), hard2 = new Uint8Array(n); F.forEach((f, i) => { for (const p of f.p) at[p].push(i); }); for (const [e, k] of kindOf) for (const p of [Math.floor(e / M), e % M]) (k === 1 ? soft1 : hard2)[p] = 1;
  for (let p = 0; p < n; p++) {
    const l = at[p]; if (!l.length) continue; const group = new Map(l.map((i) => [i, i])), root = (i) => { while (group.get(i) !== i) i = group.get(i); return i; };
    for (const i of l) for (const k of [0, 1, 2]) { const a = F[i].p[k], b = F[i].p[(k + 1) % 3]; if (a !== p && b !== p) continue; const e = ek(a, b); if (kindOf.get(e) === 2) continue; const o = E.get(e); if (o?.length === 4) { const x = root(o[0]), y = root(o[2]); if (x !== y) group.set(x, y); } }
    const made = new Map(); for (const i of l) { const k = root(i), c = F[i].p.indexOf(p); let j = made.get(k); if (j === undefined) { j = own.length; made.set(k, j); own.push(p); nn.push(0, 0, 0); } tri[3 * i + c] = j; for (let q2 = 0; q2 < 3; q2++) nn[3 * j + q2] += F[i].n[c][q2]; }
  }
  const m = own.length; for (let j = 0; j < m; j++) { const u = unit(nn.slice(3 * j, 3 * j + 3)); for (let k = 0; k < 3; k++) nn[3 * j + k] = u[k]; }
  const none = (k) => new Uint8Array(k), nk = new Float64Array(own.length), nf = Uint8Array.from(own, (p) => (soft1[p] ? 1 : 0)), nr = Uint8Array.from(own, (p) => (soft1[p] || hard2[p] ? 0 : 1)), aw = new Float64Array(m), hw = new Float64Array(m);
  F.forEach((f, t) => { const T = len(cross(sub(P, f.p[1], f.p[0]), sub(P, f.p[2], f.p[0]))) / 6; for (let k = 0; k < 3; k++) { aw[tri[3 * t + k]] += T; hw[tri[3 * t + k]] += T * f.h; } }); const wide = Float64Array.from({ length: m }, (_, j) => (aw[j] ? Math.max(0.002, Math.min(widest, (hw[j] / aw[j]) ** 2 * reach)) : 0));
  for (let i = 0; i < 12; i++) F.forEach((f, t) => { for (let k = 0; k < 3; k++) { const a = tri[3 * t + k], b = tri[3 * t + ((k + 1) % 3)], d = len(sub(P, f.p[k], f.p[(k + 1) % 3])) * ease; if (wide[b] < wide[a] - d) wide[b] = wide[a] - d; else if (wide[a] < wide[b] - d) wide[a] = wide[b] - d; } });   // (it narrows slowly towards the small ones: a corner on their border would be a dent in the wide panel)
  for (let j = 0; j < m; j++) if (aw[j]) nk[j] = aw[j] / wide[j] ** 4;   // the wider the triangles that were there, the less their corners are to be trusted: 2 cm wide ones are smoothed over 1 cm, 8 cm wide ones over 14
  // along a crease or an outline the corners' directions swing from one to the next: they are evened out there first (never round a corner of it, nor at its ends)
  const next = Array.from({ length: m }, () => []); F.forEach((f, t) => { for (let k = 0; k < 3; k++) { const a = f.p[k], b = f.p[(k + 1) % 3]; if (!kindOf.has(ek(a, b))) continue; const i = tri[3 * t + k], j = tri[3 * t + ((k + 1) % 3)], d = len(sub(P, a, b)); if (!next[i].some((x) => x.p === b)) next[i].push({ j, p: b, d }); if (!next[j].some((x) => x.p === a)) next[j].push({ j: i, p: a, d }); } });
  const run = next.map((l, i) => l.length === 2 && dot(unit(sub(P, l[0].p, own[i])), unit(sub(P, l[1].p, own[i]))) < -0.85), n0s = nn.slice();
  for (let it = 0; it < 80; it++) for (let i = 0; i < m; i++) { if (!run[i]) continue; const [a, b] = next[i], w = Math.min(0.06, wide[i]) ** 2 / ((a.d + b.d) / 2), ca = w / a.d, cb = w / b.d; for (let k = 0; k < 3; k++) nn[3 * i + k] = (n0s[3 * i + k] + ca * nn[3 * a.j + k] + cb * nn[3 * b.j + k]) / (1 + ca + cb); }
  const dn = solve(m, tri, nr, nf, nk, 0, nn);
  let turned = 0; for (let j = 0; j < m; j++) { const a = nn.slice(3 * j, 3 * j + 3), b = unit([0, 1, 2].map((k) => a[k] + dn[k][j])); turned = Math.max(turned, Math.acos(Math.min(1, dot(a, b))) / DEG); for (let k = 0; k < 3; k++) nn[3 * j + k] = b[k]; }
  // ---- then the sheet itself, a few millimetres at most
  const flat = Uint32Array.from(F.flatMap((f) => f.p)), pf = none(n), pr = none(n), pk = new Float64Array(n); for (let i = 0; i < n; i++) { pf[i] = soft1[i] | hard2[i]; pr[i] = pf[i] ? 0 : 1; if (i < n0 && !pf[i] && A0[i] > 0) pk[i] = hold / A0[i]; }
  const dp = solve(n, flat, pr, pf, pk, 0, P); let moved = 0; for (let i = 0; i < n; i++) { const d = Math.hypot(dp[0][i], dp[1][i], dp[2][i]), k = d > 1e-7 ? (most * Math.tanh(d / most)) / d : 1; moved = Math.max(moved, d * k); for (let c = 0; c < 3; c++) P[3 * i + c] += dp[c][i] * k; }
  // ---- out: one vertex for each point, side and place in the picture
  const pos = [], nrm = [], uv = [], mat = [], idx = new Uint32Array(F.length * 3), made = new Map();
  F.forEach((f, i) => { for (let c = 0; c < 3; c++) { const j0 = tri[3 * i + c], t = f.uv[c], key = `${j0}|${f.m}|${Math.round(t[0] * 8192)}|${Math.round(t[1] * 8192)}`; let j = made.get(key); if (j === undefined) { j = pos.length / 3; made.set(key, j); const p = own[j0]; pos.push(P[3 * p], P[3 * p + 1], P[3 * p + 2]); nrm.push(nn[3 * j0], nn[3 * j0 + 1], nn[3 * j0 + 2]); uv.push(t[0], t[1]); mat.push(f.m); } idx[3 * i + c] = j; } });
  log('new panels', g.idx.length / 3, '->', F.length, 'folds', sharp, 'radii', soft, 'furthest move mm', (moved * 1e3).toFixed(1), 'normals turned by up to', turned.toFixed(1));
  return { pos: Float32Array.from(pos), nrm: Float32Array.from(nrm), uv: Float32Array.from(uv), mat: Uint16Array.from(mat), idx };
}
