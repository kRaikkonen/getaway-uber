/* =====================================================================
   kernel.js - wheel geometry. Pure maths: no DOM, no three.js, runs in Node.
   Units are millimetres. The axle is z, +z points outboard (at the viewer),
   z = 0 is the rim centreline. Angles are radians, planform is polar (r, a).

   A spoke layer is a 2D signed distance field (the planform) stretched
   between two height profiles (front, back). The field is contoured on a
   polar grid, the contour points are solved exactly, and the outline is
   swept with a rounded edge and a drafted wall, so every layer comes out as
   its own closed solid.
   ===================================================================== */
const TAU = Math.PI * 2;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const mod = (a, m) => a - m * Math.floor(a / m);
const gcd = (a, b) => { while (b) { [a, b] = [b, a % b]; } return a; };

/* round union: a true circular fillet where the two shapes meet */
function runion(a, b, r) {
  if (r <= 0.01 || a > r || b > r) return Math.min(a, b);
  const u = r - a, v = r - b;
  return Math.max(r, Math.min(a, b)) - Math.sqrt(u * u + v * v);
}
const lat = a => (a < 1.5 ? Math.sin(a) : 0.9975);            /* perpendicular offset from a radial centreline */
const smin = (a, b, k) => { const h = clamp(0.5 + 0.5 * (b - a) / k, 0, 1); return lerp(b, a, h) - k * h * (1 - h); };
const rinter = (a, b, r) => -runion(-a, -b, r);

/* ---------- polylines with filleted corners: [x, y, radius] ---------- */
function fillet(pts, closed) {
  const n = pts.length, out = [];
  for (let i = 0; i < n; i++) {
    const p = pts[i], rad = p[2] || 0;
    if (!rad || (!closed && (i === 0 || i === n - 1))) { out.push([p[0], p[1]]); continue; }
    const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
    let ux = a[0] - p[0], uy = a[1] - p[1], vx = b[0] - p[0], vy = b[1] - p[1];
    const lu = Math.hypot(ux, uy), lv = Math.hypot(vx, vy);
    ux /= lu; uy /= lu; vx /= lv; vy /= lv;
    const half = Math.acos(clamp(ux * vx + uy * vy, -1, 1)) / 2;
    if (half > 1.55 || half < 0.02) { out.push([p[0], p[1]]); continue; }
    const len = Math.min(rad / Math.tan(half), lu * 0.48, lv * 0.48), r = len * Math.tan(half);
    let mx = ux + vx, my = uy + vy; const lm = Math.hypot(mx, my); mx /= lm; my /= lm;
    const cx = p[0] + mx * r / Math.sin(half), cy = p[1] + my * r / Math.sin(half);
    const s = [p[0] + ux * len, p[1] + uy * len], e = [p[0] + vx * len, p[1] + vy * len];
    const a0 = Math.atan2(s[1] - cy, s[0] - cx);
    let da = Math.atan2(e[1] - cy, e[0] - cx) - a0;
    if (da > Math.PI) da -= TAU; if (da < -Math.PI) da += TAU;
    const k = Math.max(2, Math.ceil(Math.abs(da) / 0.2));
    for (let j = 0; j <= k; j++) out.push([cx + r * Math.cos(a0 + da * j / k), cy + r * Math.sin(a0 + da * j / k)]);
  }
  return out;
}

/* =====================================================================
   Defaults
   ===================================================================== */
const SPEC0 = { dia: 19, J: 8.5, ET: 35, lugs: 5, pcd: 112, cb: 66.5, padT: 36, padX: 0, tw: 245, ar: 35, disc: 340, proc: 'flow', step: 0, cap: 'flat', coverD: 165, hubMill: false, mirror: false };
/* what a process leaves behind: barrel wall, draft, the smallest radii it can hold, and the least metal it needs */
const PROC = {
  cast: { name: '铸造', th: 7.6, draft: 0.125, edge: 3, fil: 9, T: 20, w: 14, rho: 2.68 },
  flow: { name: '旋压', th: 4.6, draft: 0.105, edge: 2.4, fil: 8, T: 18, w: 12, rho: 2.68 },
  forged: { name: '锻造', th: 5.4, draft: 0.02, edge: 0.4, fil: 2, T: 9, w: 6, rho: 2.7 }
};
const LAYER0 = {
  on: true, op: 'add', kind: 'spoke',
  n: 5, br: 1, fork: 0.35, forkU: 0, spread: 1, gap: 0,
  wR: 52, waist: 1, wT: 34, twist: 0, bias: 1.4, bend: 0, bendAt: 0.7, phase: 0,
  hc: 0.55, hl: 80, hi: 70, ho: 80, hr: 1, hs: 0,
  from: 'hub', r0: 0.3, ring0: 0, to: 'rim', r1: 0.85, ring1: 0,
  web: 7, fil: 14, sec: 'flat', relief: 4, flat: 0, edge: 2.5, eh: 0, es: 'round', under: 0,
  T: 26, lift: 0, dj: 0, cone: 1.6, cut: 0
};
const mkLayer = o => Object.assign({}, LAYER0, o);

/* =====================================================================
   Frame: everything the spec fixes before any spoke exists
   ===================================================================== */
const landZ = (S, L) => (S.J + L.dj) * 12.7 + 4;      /* front face of a spoke where it meets the rim */

function rimSection(S, layers) {
  const R = S.dia * 12.7, hw = S.J * 12.7, th = (PROC[S.proc] || PROC.flow).th;
  let deep = hw - 30;
  for (const L of layers) if (L.on && L.op === 'add' && L.to === 'rim') deep = Math.min(deep, landZ(S, L) - L.T);
  const w1 = clamp(Math.min(hw - 40, deep - 8), -hw + 82, hw - 40);     /* drop centre starts here */
  const w2 = Math.max(w1 - 42, -hw + 46), w3 = clamp(w1 - 72, -hw + 30, w2 - 12), st = S.step > 0 ? clamp(S.step, 4, hw - w1 - 12) : 0;
  const a = R - 4 - Math.max(th, 5.6), ri = st ? a - 9 : a;              /* the outer lip is never spun as thin as the barrel */
  const front = [[R + 17.5, hw + 5, 0], [R + 17.5, hw + 11, 3.2], [R + 5, hw + 11, 7], [a, hw - Math.min(5, st || 5), st && st < 8 ? 2 : 12]];
  if (st) front.push([a, hw - st - 1, 2], [ri, hw - st - 2.5, 2.5]);     /* step lip */
  front.push([ri, w1, 16], [R - 20.5 - th, w1 - 16, 14], [R - 20.5 - th, w2, 14], [R - 6.5 - th, w3, 22], [R - 4 - th, -hw + 6, 9], [R + 13, -hw - 11, 3]);
  const back = [                                    /* tyre side, inboard -> outboard */
    [R + 17.5, -hw - 11, 3], [R + 17.5, -hw - 1, 4], [R + 1, -hw, 6.5], [R - 1.6, -hw + 21, 3],
    [R - 0.2, -hw + 24.5, 2], [R - 4, -hw + 30, 3], [R - 6.5, Math.max(w3 + 1, -hw + 38), 20], [R - 20.5, w2 + 2, 10], [R - 20.5, w1 - 15, 9],
    [R - 3.8, w1 + 3, 7], [R - 3.2, hw - 31, 4], [R - 0.2, hw - 24.5, 2], [R - 1.6, hw - 21, 3],
    [R + 1, hw, 6.5]];
  const loop = fillet(front.concat(back), true);
  const wall = fillet(front, false).slice(1);         /* the visible inner wall as r(z), for trimming spokes to it */
  return { R, hw, loop, wall, wellZ: w1, th };
}
function wallR(rim, z) {
  const w = rim.wall;
  if (z >= rim.hw + 11) return rim.R + 5;
  for (let i = 1; i < w.length; i++) {
    const a = w[i - 1], b = w[i];
    if (a[0] > rim.R + 8) continue;
    if ((a[1] >= z && b[1] <= z)) { const k = (a[1] - z) / ((a[1] - b[1]) || 1); return lerp(a[0], b[0], k); }
  }
  return z > 0 ? rim.R + 4 : rim.R - 10;
}

function makeFrame(S, layers) {
  S = Object.assign({}, SPEC0, S); if (!PROC[S.proc]) S.proc = 'flow';
  const rim = rimSection(S, layers), lugR = S.pcd / 2, lock = S.cap === 'lock';
  return {
    S, rim, P: PROC[S.proc], R: rim.R, hw: rim.hw, lugR, lugHole: 14.5, lugs: lock ? 0 : S.lugs, lock, sg: S.mirror ? -1 : 1,
    rPad: (lock ? 68 : lugR + 24) + S.padX, bore: Math.min(S.cb / 2 + 1, lugR - 20.5),
    rCore: Math.max(Math.min(S.cb / 2 + 1, lugR - 20.5) + 11, lugR - 5),
    zM: S.ET, zH: S.ET + S.padT, od: rim.R + S.tw * S.ar / 100, side: S.tw * S.ar / 100
  };
}

/* distance to the hull of two circle pairs mirrored in y: circle, slot, teardrop, trapezoid - one shape */
function windowSDF(x, y, x1, x2, wi, wo, k) {
  const len = x2 - x1, r1 = Math.min(k * wi / 2, len / 2), r2 = Math.min(k * wo / 2, len / 2);
  const ax = x1 + r1, ay = wi / 2 - r1, bx = x2 - r2, by = wo / 2 - r2, dx = bx - ax, dy = by - ay, l = Math.hypot(dx, dy); y = Math.abs(y);
  const px = x - ax, py = y - ay; let d;
  if (l < 1e-3 || Math.abs(r1 - r2) >= l) d = Math.min(Math.hypot(px, py) - r1, Math.hypot(x - bx, y - by) - r2);
  else {
    const al = (px * dx + py * dy) / l, la = Math.abs(px * dy - py * dx) / l, b = (r1 - r2) / l, a = Math.sqrt(1 - b * b), q = -b * la + a * al;
    d = q < 0 ? Math.hypot(la, al) - r1 : q > a * l ? Math.hypot(la, al - l) - r2 : a * la + b * al - r1;
  }
  const yl = l < 1e-3 ? ay : lerp(ay, by, clamp(px / (dx || 1), 0, 1));
  return y < yl ? Math.min(d, Math.max(x1 - x, x - x2)) : d;
}

/* =====================================================================
   One layer: planform distance field + front / back profiles
   ===================================================================== */
class Layer {
  constructor(F, L, base, under) {                       /* under = the solid layer this one sits on */
    this.F = F; this.L = L; this.base = base || this; this.under = under || this.base;
    this.N = Math.max(2, Math.round(L.n)); this.pitch = TAU / this.N; this.hole = L.kind === 'hole'; this.nr = this.hole ? 1 : L.br;
    const cut = L.op === 'cut'; this.fil = cut ? L.fil : Math.max(L.fil, F.P.fil);
    this.zL = landZ(F.S, L);
    const wr = wallR(F.rim, this.zL);
    this.rI = wr - L.web;                             /* edge of the windows at the rim */
    this.hub = L.from === 'hub'; this.rimEnd = L.to === 'rim';
    const span = this.span = this.rI - F.rPad;
    this.rs = this.hub ? F.bore : F.rPad + span * L.r0;
    this.re = this.rimEnd ? wr + 4 : F.rPad + span * L.r1;
    if (cut) { this.rs = F.rPad + 3 + span * (this.hub ? 0 : L.r0); this.re = this.rimEnd ? this.rI - 5 : this.re; }
    this.xc = F.rPad + span * L.hc;
    if (cut && this.hole) { this.rs = Math.max(F.lugR + 18, this.xc - L.hl / 2 - 2); this.re = Math.min(this.rI + 30, this.xc + L.hl / 2 + 2); }
    if (this.re < this.rs + 12) this.re = this.rs + 12;
    const land = 2 * this.xc * Math.sin(this.pitch / 2) - (L.hi + L.ho) / 2;   /* metal left between two windows */
    this.wMin = this.hole ? (cut ? Math.min(L.hi, L.ho, L.hl) : Math.max(land, 3)) : Math.min(L.wT, L.br > 1 ? L.wT : L.wR, L.br > 1 ? 1e9 : (L.wR + L.wT) / 2 * L.waist);
    this.c = clamp(Math.max(L.edge, cut ? 0 : F.P.edge), 0.3, Math.max(0.3, Math.min(this.wMin * (L.es === 'flat' ? 0.42 : 0.3), L.es === 'flat' ? 30 : L.T * 0.4)));
    this.er = L.eh > 0 ? clamp(L.eh, 0.2, L.T * 0.7) / this.c : 1;             /* edge depth / edge width */
    this.D1 = L.spread * TAU * this.rI / this.N / Math.max(1, L.br);
    this.th = new Float64Array(3); this.cs = new Float64Array(3); this.wd = new Float64Array(3);
    this._r = -1; this.s = 0; this.b = 0; this.u = 0;
    if (!cut) {
      this.z0 = this.hub ? F.zH + L.lift : (this.under === this ? F.zH : this.under.prof(this.rs)) + L.lift;
      this.t0 = this.hub ? F.rPad : this.rs;
    }
    this.G = gcd(this.N, F.lugs);                     /* rotational symmetry shared with the lug holes */
    /* when metal runs over every lug the pad can be lobed and the windows reach in between the
       lugs; otherwise it is a full disc, and the hub and the spokes are meshed as separate rings */
    const ph = mod(L.phase, 1), w0 = this.hole ? 40 : Math.max(L.wR, L.br > 1 ? L.gap * (L.br - 1) + L.wT : 0) / 2;
    this.lobed = this.hub && F.lugs > 0 && F.S.padX < 1 && this.N % F.lugs === 0 && (ph < 0.12 || ph > 0.88) && w0 >= 22.5;
    this.lobe = Math.min(F.lugHole + 8.5, w0 - 3);
    this.split = this.hub && F.lugs > 0 && !this.lobed ? F.lugR + F.lugHole + 4.5 : 0;
    this.arc = 0; if (this.hub && !this.hole) this.solveArc();
  }
  /* inner end of a window: the circle that touches the pad and both neighbouring spokes, found against
     the real walls, so it holds for forked, bent and tapered spokes alike. Works in untwisted coordinates */
  solveArc() {
    const F = this.F, L = this.L, R0 = this.lobed ? F.rCore : F.rPad, W = [[], []], h = this.pitch / 2, n = L.br, M = 70;
    for (let i = 0; i <= M; i++) {
      const r = lerp(R0 * 0.72, this.rI, i / M); this.row(r); let hi = -9, lo = 9;
      for (let k = 0; k < n; k++) { const e = Math.asin(clamp(this.wd[k] / (this.cs[k] * r), 0, 1)), c = this.th[k] - this.thc; hi = Math.max(hi, c + e); lo = Math.min(lo, c - e); }
      const a = hi - h, b = lo + h;                      /* the two walls, seen from the middle of the window */
      if (b - a > 0.004) { W[0].push([r * Math.cos(a), r * Math.sin(a)]); W[1].push([r * Math.cos(b), r * Math.sin(b)]); }
    }
    this._r = -1; if (W[0].length < 5) return;
    const near = (w, x, y) => { let d = 1e9, q = null; for (const p of w) { const e = Math.hypot(p[0] - x, p[1] - y); if (e < d) { d = e; q = p; } } return [d, q]; };
    const fit = A => { let a = -h * A * 0.8, b = -a, l, m, y = 0; for (let k = 0; k < 14; k++) { y = (a + b) / 2; l = near(W[0], A, y); m = near(W[1], A, y); if (l[0] < m[0]) a = y; else b = y; } return { y, q: Math.min(l[0], m[0]), l: l[1], m: m[1] }; };
    let A0 = W[0][0][0], A1 = this.rI - 4, best = null;
    const top = fit(A1); if (A1 - top.q < R0) { const A = Math.min(A1, R0 + 74), f = fit(A); if (A - f.q > R0 - 2) best = [A, f]; }
    else { for (let k = 0; k < 18; k++) { const A = (A0 + A1) / 2; if (A - fit(A).q < R0) A0 = A; else A1 = A; } best = [A1, fit(A1)]; }
    if (!best) return;
    let [A, f] = best;
    if (f.q < Math.min(this.fil, 60)) for (let k = 0; k < 40 && f.q < this.fil && A < this.rI - f.q - 8; k++) { A += 2; const g = fit(A); if (g.q < f.q) break; f = g; }   /* never tighter than the asked-for fillet while there is room */
    if (f.q < 2.5 || f.q > 95) return;
    this.arc = f.q; this.arcA = A; this.arcY = f.y; this.t1 = f.l; this.t2 = f.m; this.arcR = Math.max(Math.hypot(...f.l), Math.hypot(...f.m)) + 1;
  }
  pad(r, a) {
    const F = this.F; if (!this.lobed) return r - F.rPad;
    const p = TAU / F.lugs, q = mod(a + p / 2, p) - p / 2;
    return Math.min(r - F.rCore, Math.hypot(r * Math.cos(q) - F.lugR, r * Math.sin(q)) - this.lobe);
  }
  spacing(t) {
    const L = this.L, k = clamp((t - L.fork) / Math.max(1 - L.fork, 0.05), 0, 1.15), e = L.fork > 0.02 ? 0.24 : 0.14;
    let E = (Math.sqrt(k * k + e * e) - e) / (Math.sqrt(1 + e * e) - e);
    if (L.forkU > 0) E = 1 - Math.pow(Math.max(0, 1 - E), 1 + 2.6 * L.forkU);   /* V -> U: opens at once, then runs parallel */
    return L.gap + (this.D1 - L.gap) * E;
  }
  kink(t) {                                            /* dog-leg: out to a corner, back at the rim */
    const L = this.L; if (!L.bend || t <= 0) return 0; const k = clamp(L.bendAt, 0.08, 0.94);
    return this.F.sg * L.bend * Math.max(0, smin(t / k, (1 - t) / (1 - k), 0.14 + Math.min(0.2, (L.wR + L.wT) / 900)));
  }
  row(r) {
    if (r === this._r) return; this._r = r;
    const L = this.L, F = this.F, span = this.span, n = L.br;
    const t = (r - F.rPad) / span, tt = clamp(t, 0.015, 1.1);
    const p = Math.pow(tt, L.bias), tw = L.twist * F.sg, thc = this.thc = (L.phase * this.pitch * F.sg) + tw * p;
    const dth = t > 0.015 && t < 1.1 ? tw * L.bias * p / tt / span : 0;
    const wh = clamp((L.wR + L.wT) / 5 / span, 0.02, 0.16), B = this.kink(t), dB = L.bend ? (this.kink(t + wh) - this.kink(t - wh)) / (2 * wh * span) : 0, tc = clamp(t, 0, 1), wa = 1 + (L.waist - 1) * 4 * tc * (1 - tc);
    if (n === 1) {
      const sl = r * dth + dB - B / r;
      this.th[0] = thc + B / r; this.cs[0] = 1 / Math.sqrt(1 + sl * sl);
      this.wd[0] = lerp(L.wR, L.wT, tc) / 2 * wa;
      return;
    }
    const D = this.spacing(t), dD = (this.spacing(t + 0.004) - D) / (0.004 * span);
    const a = L.wT / 2, b = L.wR / 2 - (n - 1) / 2 * D, q = Math.max(6, (L.wR - L.wT) * 0.7), h = clamp(0.5 + (b - a) / (2 * q), 0, 1);
    const w = lerp(a, b, h) + q * h * (1 - h);
    for (let i = 0; i < n; i++) {
      const k = i - (n - 1) / 2, off = k * D + B, sl = r * dth + k * dD + dB - off / r;
      this.th[i] = thc + off / r; this.cs[i] = 1 / Math.sqrt(1 + sl * sl); this.wd[i] = Math.min(w, Math.max(a, L.wR / 2)) * wa;
    }
  }
  /* distance to the bare spokes; also records the nearest rib (b), its
     signed lateral offset (s) and normalised offset (u) for the cross-section */
  spokes(r, a) {
    this.row(r);
    let A = 1e9, B = 1e9, best = 1e9;
    for (let i = 0; i < this.L.br; i++) {
      const D = mod(a - this.th[i], this.pitch), k = r * this.cs[i], w = this.wd[i];
      const x = k * lat(D), y = k * lat(this.pitch - D);
      if (x - w < A) A = x - w; if (y - w < B) B = y - w;
      const s = x < y ? x : -y, m = Math.abs(s) / w;
      if (m < best - 1e-9 || (m < best + 1e-9 && s > 0)) { best = m; this.b = i; this.s = s; this.u = m; }
    }
    let d = runion(A, B, this.fil);
    if (this.arc && r < this.arcR) {
      const p = mod(a - this.thc, this.pitch) - this.pitch / 2, x = r * Math.cos(p), y = r * Math.sin(p), u = this.t1, v = this.t2;
      if ((x - u[0]) * (v[1] - u[1]) - (y - u[1]) * (v[0] - u[0]) < 0) d = Math.min(d, this.arc - Math.hypot(x - this.arcA, y - this.arcY));   /* hub side of the two touch points */
    }
    return d;
  }
  window(r, a) {                                       /* one hole of a pierced disc, < 0 inside the hole */
    const L = this.L, p = this.pitch, sg = this.F.sg, q = mod(a - (L.phase + 0.5) * p * sg + p / 2, p) - p / 2, x = r * Math.cos(q);
    return windowSDF(x, r * Math.sin(q) - sg * L.hs * (x - this.xc) / Math.max(L.hl, 1), this.xc - L.hl / 2, this.xc + L.hl / 2, L.hi, L.ho, clamp(L.hr, 0.02, 1));
  }
  /* planform: spokes (or a pierced disc) plus whatever they are anchored to */
  d(r, a) {
    const L = this.L, f = this.fil, cut = L.op === 'cut';
    let d = this.hole ? (cut ? this.window(r, a) : -this.window(r, a)) : this.spokes(r, a);
    if (cut) return this.hole ? d : rinter(rinter(d, this.rs - r, Math.min(f, 6)), r - this.re, Math.min(f, 6));
    if (this.hub) d = this.hole ? runion(d, this.pad(r, a), Math.min(f, 8)) : smin(d, this.pad(r, a), 3);
    else {
      d = rinter(d, this.rs - r, 3);
      if (L.ring0 > 0) d = runion(d, Math.abs(r - this.rs - L.ring0 / 2) - L.ring0 / 2, f);
      d = Math.max(d, this.rs - r);
    }
    if (this.rimEnd) d = runion(d, this.rI - r, f);
    else {
      d = rinter(d, r - this.re, 3);
      if (L.ring1 > 0) d = runion(d, Math.abs(r - this.re + L.ring1 / 2) - L.ring1 / 2, f);
      d = Math.max(d, r - this.re);
    }
    return d;
  }
  lugsAnd(d, r, a) {
    const F = this.F;
    if (this.rimEnd && r - this.re > d) d = r - this.re;
    if (F.bore - r > d) d = F.bore - r;
    if (F.lugs && Math.abs(r - F.lugR) < F.lugHole + 12) {
      const p = TAU / F.lugs, q = mod(a + p / 2, p) - p / 2;
      const e = F.lugHole - Math.hypot(r * Math.cos(q) - F.lugR, r * Math.sin(q));
      if (e > d) d = e;
    }
    return d;
  }
  prof(r) {                                            /* front face along the radius, no cross-section */
    const t = clamp((r - this.t0) / Math.max(this.rI - this.t0, 1), 0, 1), e = 0.07;
    const k = (Math.sqrt(t * t + e * e) - e) / (Math.sqrt(1 + e * e) - e);
    return this.z0 + (this.zL - this.z0) * Math.pow(k, this.L.cone);
  }
  /* cross-section drop at normalised offset x; reg 0 = the flat land of a bevelled spoke */
  drop(r, x, reg, w) {
    const L = this.L; if (this.hole || L.sec === 'flat' || L.relief <= 0) return 0;
    const h = this.hub ? smooth(this.F.rPad - 4, this.F.rPad + 24, r) : 1;
    const o = this.rimEnd ? 1 - smooth(this.rI - 24, this.rI - 1, r) : 1;
    const y = Math.min(Math.abs(x), 1); let q;
    if (L.sec === 'ridge') q = reg === 0 ? 0 : (clamp(x, -1, 1.15) - L.flat) / (1 - L.flat);
    else q = L.sec === 'arch' ? y * y : 0.5 + 0.5 * Math.cos(Math.PI * Math.min(y / 0.74, 1));
    /* no steeper than a cutter (or the mesh) can follow: thin ribs get a shallower section */
    const most = w * (L.sec === 'ridge' ? 1.25 * (1 - L.flat) : L.sec === 'arch' ? 0.7 : 0.42);
    return Math.min(L.relief, L.T * 0.55, most) * Math.min(q, 1.1) * h * o;
  }
  /* code = rib*4 + region*2 + side: lets a folded face be evaluated from one side of its crease */
  codeAt(r, a) { this.spokes(r, a); return this.b * 4 + (this.L.sec === 'ridge' && this.u < this.L.flat ? 0 : 2) + (this.s >= 0 ? 1 : 0); }
  front(r, a, code) {
    if (this.hole || this.L.sec === 'flat') return this.prof(r);
    if (code === undefined || code < 0) { this.spokes(r, a); return this.prof(r) - this.drop(r, this.u, this.u < this.L.flat ? 0 : 1, this.wd[this.b]); }
    this.row(r); const i = code >> 2;
    const w = this.pitch * (code & 1 ? 0.25 : 0.75), D = mod(a - this.th[i] + w, this.pitch) - w;   /* stay on this side of the rib */
    const s = r * this.cs[i] * (D < 0 ? -lat(-D) : lat(D)) / this.wd[i];
    return this.prof(r) - this.drop(r, code & 1 ? s : -s, code >> 1 & 1, this.wd[i]);
  }
  back(r) {
    const z = this.prof(r) - this.L.T, F = this.F;
    if (!this.hub || this.L.lift > 0.5) return z;
    return lerp(F.zM, z, smooth(F.rPad - 4, F.rPad + 24, r));    /* thickens into the mounting pad */
  }
}

/* =====================================================================
   Contouring: polar grid clipped at field = -c, edge points solved exactly
   ===================================================================== */
function contour(f, lvl, dom, cell, codeFn) {
  const { r0, r1, a0, a1 } = dom, NR = Math.max(4, Math.ceil((r1 - r0) / cell));
  const NA = Math.max(6, Math.ceil((a1 - a0) * r1 * 0.86 / cell)), W = NA + 1;
  const dr = (r1 - r0) / NR, da = (a1 - a0) / NA, val = new Float64Array((NR + 1) * W);
  const g = typeof lvl === 'function' ? (r, a) => f(r, a) + lvl(r, a) : (r, a) => f(r, a) + lvl;
  for (let i = 0; i <= NR; i++) for (let j = 0; j <= NA; j++) val[i * W + j] = g(r0 + dr * i, a0 + da * j);
  const vr = [], va = [], node = new Int32Array((NR + 1) * W).fill(-1);
  const cutR = new Int32Array((NR + 1) * W).fill(-1), cutA = new Int32Array((NR + 1) * W).fill(-1);
  const add = (r, a) => (vr.push(r), va.push(a), vr.length - 1);
  const nodeV = (i, j) => { const k = i * W + j; return node[k] >= 0 ? node[k] : (node[k] = add(r0 + dr * i, a0 + da * j)); };
  const solve = (ra, aa, fa, rb, ab, fb) => {               /* Illinois: contour point on a grid edge */
    let lo = 0, hi = 1, fl = fa, fh = fb, t = fl / (fl - fh), side = 0;
    for (let k = 0; k < 6; k++) {
      const v = g(ra + (rb - ra) * t, aa + (ab - aa) * t);
      if (Math.abs(v) < 0.002) break;
      if (v * fl > 0) { lo = t; fl = v; if (side === 1) fh /= 2; side = 1; } else { hi = t; fh = v; if (side === -1) fl /= 2; side = -1; }
      t = (lo * fh - hi * fl) / (fh - fl);
    }
    return clamp(t, 0.002, 0.998);
  };
  const cutV = (i, j, along) => {                           /* along r: (i,j)-(i+1,j); along a: (i,j)-(i,j+1) */
    const k = i * W + j, M = along ? cutR : cutA; if (M[k] >= 0) return M[k];
    const ra = r0 + dr * i, aa = a0 + da * j, rb = along ? ra + dr : ra, ab = along ? aa : aa + da;
    const t = solve(ra, aa, val[k], rb, ab, val[along ? k + W : k + 1]);
    return (M[k] = add(ra + (rb - ra) * t, aa + (ab - aa) * t));
  };
  const polys = [], segs = [], q = [], isCut = [];
  for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) {
    const k = i * W + j, v0 = val[k] < 0, v1 = val[k + W] < 0, v2 = val[k + W + 1] < 0, v3 = val[k + 1] < 0;
    if (!v0 && !v1 && !v2 && !v3) continue;
    q.length = 0; isCut.length = 0;
    if (v0) { q.push(nodeV(i, j)); isCut.push(0); }
    if (v0 !== v1) { q.push(cutV(i, j, 1)); isCut.push(v0 ? 1 : 2); }       /* 1 = leaving the solid, 2 = entering */
    if (v1) { q.push(nodeV(i + 1, j)); isCut.push(0); }
    if (v1 !== v2) { q.push(cutV(i + 1, j, 0)); isCut.push(v1 ? 1 : 2); }
    if (v2) { q.push(nodeV(i + 1, j + 1)); isCut.push(0); }
    if (v2 !== v3) { q.push(cutV(i, j + 1, 1)); isCut.push(v2 ? 1 : 2); }
    if (v3) { q.push(nodeV(i, j + 1)); isCut.push(0); }
    if (v3 !== v0) { q.push(cutV(i, j, 0)); isCut.push(v3 ? 1 : 2); }
    polys.push(q.slice());
    for (let m = 0; m < q.length; m++) if (isCut[m] === 1) { const n = (m + 1) % q.length; if (isCut[n] === 2) segs.push([q[m], q[n]]); }
  }
  const code = codeFn ? splitCreases(polys, segs, vr, va, codeFn) : null;
  return { vr, va, polys, segs, code, NR, NA };
}

/* A folded face has a hard crease that ignores the grid: split polygons on it. */
function splitCreases(polys, segs, vr, va, codeFn) {
  const cc = vr.map((r, i) => codeFn(r, va[i])), made = new Map(), out = [], codes = [];
  const mid = (a, b) => {
    const key = a < b ? a * 1e7 + b : b * 1e7 + a; let v = made.get(key); if (v !== undefined) return v;
    let lo = Math.min(a, b), hi = Math.max(a, b); const A = lo, B = hi, ca = cc[A]; let t0 = 0, t1 = 1;
    for (let k = 0; k < 16; k++) { const t = (t0 + t1) / 2; if (codeFn(lerp(vr[A], vr[B], t), lerp(va[A], va[B], t)) === ca) t0 = t; else t1 = t; }
    const t = (t0 + t1) / 2; vr.push(lerp(vr[A], vr[B], t)); va.push(lerp(va[A], va[B], t)); cc.push(-1);
    v = vr.length - 1; made.set(key, v); return v;
  };
  for (const p of polys) {
    const n = p.length, x = []; let same = true;
    for (let i = 1; i < n; i++) if (cc[p[i]] !== cc[p[0]]) { same = false; break; }
    if (same) { out.push(p); codes.push(cc[p[0]]); continue; }
    const ring = [];
    for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n]; ring.push(a); if (cc[a] !== cc[b]) { ring.push(mid(a, b)); x.push(ring.length - 1); } }
    if (x.length !== 2) { out.push(ring); codes.push(-1); continue; }
    const A = ring.slice(x[0], x[1] + 1), B = ring.slice(x[1]).concat(ring.slice(0, x[0] + 1));
    for (const g of [A, B]) if (g.length > 2) { out.push(g); const c = g.find(v => cc[v] >= 0); codes.push(c === undefined ? -1 : cc[c]); }
  }
  polys.length = 0; for (const p of out) polys.push(p);
  for (let i = segs.length - 1; i >= 0; i--) {
    const [a, b] = segs[i], v = made.get(a < b ? a * 1e7 + b : b * 1e7 + a);
    if (v !== undefined) { segs[i] = [a, v]; segs.push([v, b]); }
  }
  return codes;
}

/* =====================================================================
   Plate: contour -> closed solid
   opt: {f, front(r,a,code), back(r,a), c, draft, dom, cell, codeFn,
         wallTo(r,a) -> z to stop the wall early (milled pocket) | undefined,
         open: skip the back, faceOnly: just the front polygons, G}
   Groups: 0 = front face, 1 = everything else.
   ===================================================================== */
function plate(o) {
  const m = contour(o.f, o.faceOnly ? 0 : o.c, o.dom, o.cell, o.codeFn), { vr, va, polys, segs, code } = m;
  const P = [], N = [], T = [], I0 = [], I1 = [], h = 0.25;
  const fz = o.front, push = (x, y, z, nx, ny, nz, t) => { P.push(x, y, z); N.push(nx, ny, nz); T.push(t || 0); return P.length / 3 - 1; };
  const nrm = (r, a, cd) => {                            /* exact normal of the front surface, one-sided at creases */
    const z = fz(r, a, cd), zr = (fz(r + h, a, cd) - fz(r - h, a, cd)) / (2 * h), zt = (fz(r, a + h / r, cd) - fz(r, a - h / r, cd)) / (2 * h);
    const l = 1 / Math.sqrt(1 + zr * zr + zt * zt), c = Math.cos(a), s = Math.sin(a);
    return [(-zr * c + zt * s) * l, (-zr * s - zt * c) * l, l, z];
  };
  const fmap = new Map();
  const fv = (v, cd) => {                                /* T = distance in from the outline: tool paths follow it */
    const key = v * 16 + (cd + 1); let i = fmap.get(key); if (i !== undefined) return i;
    const r = vr[v], a = va[v], n = nrm(r, a, cd); i = push(r * Math.cos(a), r * Math.sin(a), n[3], n[0], n[1], n[2], Math.min(60, -o.f(r, a))); fmap.set(key, i); return i;
  };
  polys.forEach((p, k) => { const cd = code ? code[k] : -1; for (let i = 1; i < p.length - 1; i++) I0.push(fv(p[0], cd), fv(p[i], cd), fv(p[i + 1], cd)); });
  if (o.faceOnly) return finish();
  /* edge, drafted (or undercut) wall, back rim - one column of points per outline vertex */
  const bevel = o.es === 'flat', K = bevel ? 3 : o.K || 4, un = o.under || 0, WR = un > 0.2 ? 7 : 2, cols = new Map(), bmap = new Map(), er = o.er || 1, FB = [0, 0.1, 0.9, 1];
  const bv = v => { let i = bmap.get(v); if (i === undefined) { const r = vr[v], a = va[v]; i = push(r * Math.cos(a), r * Math.sin(a), o.back(r, a), 0, 0, -1); bmap.set(v, i); } return i; };
  const col = v => {
    let c0 = cols.get(v); if (c0 !== undefined) return c0;
    const r = vr[v], a = va[v], ca = Math.cos(a), sa = Math.sin(a), e = 0.3;
    let gr = o.f(r + e, a) - o.f(r - e, a), gt = o.f(r, a + e / r) - o.f(r, a - e / r);
    const gl = Math.hypot(gr, gt) || 1; gr /= gl; gt /= gl;
    const gx = gr * ca - gt * sa, gy = gr * sa + gt * ca, x = r * ca, y = r * sa;
    const n = nrm(r, a, o.codeFn ? o.codeFn(r, a) : -1), sl = clamp(-(n[0] * gx + n[1] * gy) / n[2], -0.8, 0.8);
    const c = typeof o.c === 'function' ? o.c(r, a) : o.c, cz = c * er, dt = Math.tan(o.draft || 0), full = o.back(r, a), stop = o.wallTo ? o.wallTo(r, a) : undefined;
    const lim = stop === undefined ? full : Math.max(stop, full); let z1 = 0; c0 = P.length / 3;
    const ch = Math.max(0.2, Math.min(cz, n[3] - lim - 0.8));
    for (let i = 0; i <= K; i++) {
      let f1, f2, w, q;
      if (bevel) { f1 = c * FB[i]; f2 = ch * FB[i]; }
      else { const t = i / K * Math.PI / 2; f1 = c * Math.sin(t); f2 = ch * (1 - Math.cos(t)); }
      z1 = n[3] + sl * f1 * (1 - f1 / c) - f2;
      let nx, ny, nz;
      if (bevel && (i === 1 || i === 2)) { nx = gx * ch; ny = gy * ch; nz = c; }
      else { q = Math.sin(i / K * Math.PI / 2); w = Math.cos(i / K * Math.PI / 2); nx = n[0] * w * c + gx * q * ch; ny = n[1] * w * c + gy * q * ch; nz = n[2] * w * c + dt * q * ch; }
      const l = Math.hypot(nx, ny, nz); push(x + gx * f1, y + gy * f1, z1, nx / l, ny / l, nz / l);
    }
    const zb = Math.min(lim, z1 - 0.4), H = z1 - zb, md = o.maxDraft === undefined ? 9 : o.maxDraft, u = un > 0.2 && stop === undefined ? Math.min(un, H * 0.6) * smooth(10, 16, H) : 0; let oz = 0;
    for (let i = 0; i <= WR; i++) {
      const t = i / WR, z = lerp(z1, zb, t), s = u ? smooth(0.12, 0.34, t) * smooth(0.98, 0.72, t) : 0, ds = u ? (smooth(0.12, 0.34, t + 0.01) * smooth(0.98, 0.72, t + 0.01) - s) / 0.01 / H : 0;
      const off = c + Math.min((z1 - z) * dt, md) - u * s, k = dt - u * ds, l = Math.hypot(1, k); oz = off;
      push(x + gx * off, y + gy * off, z, gx / l, gy / l, k / l);
    }
    push(x + gx * oz, y + gy * oz, zb, 0, 0, -1);
    cols.set(v, c0); return c0;
  };
  const quad = (a, b, c, d) => I1.push(a, b, c, a, c, d);
  for (const [v, w] of segs) {
    const a = col(v), b = col(w);
    for (let i = 0; i < K; i++) quad(a + i, a + i + 1, b + i + 1, b + i);
    for (let i = K + 1; i < K + 1 + WR; i++) quad(a + i, a + i + 1, b + i + 1, b + i);
    if (!o.open) quad(a + K + WR + 2, bv(v), bv(w), b + K + WR + 2);
  }
  if (!o.open) for (const p of polys) for (let i = 1; i < p.length - 1; i++) I1.push(bv(p[0]), bv(p[i + 1]), bv(p[i]));
  return finish();
  function finish() {
    return { pos: Float32Array.from(P), nor: Float32Array.from(N), dst: Float32Array.from(T), idx: Uint32Array.from(I0.concat(I1)), n0: I0.length, G: o.G || 1, outline: segs.length, grid: m.NR * m.NA };
  }
}

/* =====================================================================
   Surface of revolution from a (r, z) polyline. Closed loops give solids.
   split(i) -> group per segment. Normals face away from the section.
   ===================================================================== */
function lathe(pts, seg, o = {}) {
  const n = pts.length, closed = !!o.closed, P = [], N = [], U = [], groups = [[], []];
  let area = 0; for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; area += a[0] * b[1] - b[0] * a[1]; }
  const sg = (o.flip ? -1 : 1) * (area > 0 ? 1 : -1), nn = [], len = [0];
  for (let i = 1; i < n; i++) len.push(len[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  for (let i = 0; i < n; i++) {
    const a = closed ? pts[(i + n - 1) % n] : pts[Math.max(i - 1, 0)], b = closed ? pts[(i + 1) % n] : pts[Math.min(i + 1, n - 1)], p = pts[i];
    let l1 = Math.hypot(p[0] - a[0], p[1] - a[1]) || 1e9, l2 = Math.hypot(b[0] - p[0], b[1] - p[1]) || 1e9;
    /* weight towards the longer neighbour: flats stay flat, only the fillets curve */
    let x = 0, y = 0;
    if (l1 < 1e8) { const w = Math.min(l1, 40); x += (p[1] - a[1]) / l1 * w; y -= (p[0] - a[0]) / l1 * w; }
    if (l2 < 1e8) { const w = Math.min(l2, 40); x += (b[1] - p[1]) / l2 * w; y -= (b[0] - p[0]) / l2 * w; }
    const l = Math.hypot(x, y) || 1; nn.push([x / l * sg, y / l * sg]);
  }
  for (let j = 0; j <= seg; j++) {
    const a = TAU * j / seg, c = Math.cos(a), s = Math.sin(a);
    for (let i = 0; i < n; i++) { P.push(pts[i][0] * c, pts[i][0] * s, pts[i][1]); N.push(nn[i][0] * c, nn[i][0] * s, nn[i][1]); U.push(j / seg, len[i] / len[n - 1]); }
  }
  for (let j = 0; j < seg; j++) for (let i = 0; i < (closed ? n : n - 1); i++) {
    const i2 = (i + 1) % n, a = j * n + i, b = j * n + i2, c = (j + 1) * n + i2, d = (j + 1) * n + i;
    const g = groups[o.split ? o.split(i) : 0];
    if (sg > 0) g.push(a, d, c, a, c, b); else g.push(a, c, d, a, b, c);
  }
  return { pos: Float32Array.from(P), nor: Float32Array.from(N), uv: Float32Array.from(U), idx: Uint32Array.from(groups[0].concat(groups[1])), n0: groups[0].length, G: 1 };
}

/* =====================================================================
   Tyre section, brake, hub hardware
   ===================================================================== */
function tyreSection(F) {
  const { R, hw, S } = F, H = F.side, B = S.tw / 2, tr = S.tw * 0.425, O = R + H, cr = 3.2;
  const half = s => [                                    /* bead -> tread edge, on one side (s = +1 outboard) */
    [R - 1.2, s * (hw - 13), 0], [R - 0.6, s * (hw - 3), 5], [R + 10, s * (hw + 0.5), 6], [R + 19.5, s * (Math.max(hw + 6, B - 9)), 6],
    [R + Math.max(24, H * 0.3), s * (B + 0.5), 5], [R + H * 0.52, s * (B + 1), 26], [R + H * 0.8, s * (B - 3.5), 24], [O - cr - 2, s * (tr + 2), 11]];
  const out = half(1), inn = half(-1).reverse(), g = [0.62, 0.21, -0.21, -0.62], tread = [];
  for (const k of g) {                                   /* four circumferential grooves */
    const z = k * tr, w = S.tw * 0.021, y = O - cr * (k * k) * 0.9;
    tread.push([y, z + w, 0], [y - 6.5, z + w * 0.7, 1], [y - 6.5, z - w * 0.7, 1], [y, z - w, 0]);
  }
  const outer = fillet(out, false).concat(fillet([out[out.length - 1]].concat([[O - cr, tr - 6, 6]], tread, [[O - cr, -tr + 6, 6]], [inn[0]]), false).slice(1), fillet(inn, false).slice(1));
  const t = 9, inside = fillet([[R + 3, -(hw - 13), 0], [R + 12, -(hw - 9), 6], [R + H * 0.5, -(B - t), 22], [O - 19, -(tr - 4), 20], [O - 17, 0, 60], [O - 19, tr - 4, 20], [R + H * 0.5, B - t, 22], [R + 12, hw - 9, 6], [R + 3, hw - 13, 0]], false);
  /* the outboard sidewall stops at the shoulder: it carries the lettering map */
  return { loop: outer.concat(inside), nSide: fillet(out, false).length, nOuter: outer.length };
}
const calIn = F => Math.max(F.S.disc / 2 - 70, F.rPad + 7);     /* inner reach of the caliper */
const CAL_Z = 7;                                          /* outboard face of the caliper, from the mounting face */
function brake(F, cell) {
  const { S, zM } = F, ro = S.disc / 2, ri = Math.max(F.rPad + 6, ro - 62), zf = zM - 13, th = 30;
  const G = 12, pit = TAU / G, holes = [];
  for (let i = 0; i < 4; i++) holes.push([lerp(ri + 9, ro - 8, i / 3), pit * (0.18 + i * 0.2), 3.1]);
  const f = (r, a) => {
    let d = Math.max(ri - r, r - ro);
    for (const [hr, ha, w] of holes) { const q = mod(a - ha + pit / 2, pit) - pit / 2; d = Math.max(d, w - Math.hypot(r * Math.cos(q) - hr, r * Math.sin(q))); }
    return d;
  };
  const ring = plate({ f, front: () => zf, back: () => zf - th, c: 0.7, K: 2, draft: 0, cell: 1.5, G, dom: { r0: ri - 3, r1: ro + 3, a0: 0, a1: pit } });
  const hat = lathe(fillet([[ri + 4, zf - 6, 0], [ri - 3, zf - 6, 2], [ri - 6, zM - 1, 5], [F.bore + 2, zM - 1, 2], [F.bore + 2, zM - 9, 1], [ri - 13, zM - 9, 4], [ri - 11, zf - 20, 3], [ri + 4, zf - 20, 0]], true), 96, { closed: true });
  /* caliper: two halves and a bridge over the disc, clocked to the rear upper quarter */
  const cr = ro - 30, span = 0.54, x0 = 2.62;
  const blk = (r, a, r0, r1, h, rad) => rinter(rinter(r0 - r, r - r1, rad), (Math.abs(a - x0) - h) * r, rad);
  const body = (r, a) => {
    let d = blk(r, a, calIn(F), ro + 21, span, Math.min(16, (ro + 21 - calIn(F)) * 0.3));
    d = Math.max(d, -blk(r, a, ro + 4, ro + 12, 0.17, 3));                /* pad window */
    return d;
  };
  const zc = zM + CAL_Z;                                                      /* outboard face of the caliper */
  const face = (r, a) => {                                                 /* two raised piston bosses and a recessed panel */
    const e = (x, w) => Math.exp(-(((a - x0 - x) * r / w) ** 2) - (((r - cr + 4) / 21) ** 2));
    return zc - 7 * smooth(ro - 8, ro + 20, r) + 3.2 * (Math.min(1, e(0.24, 26) * 1.35) + Math.min(1, e(-0.24, 26) * 1.35)) - 3.2;
  };
  const dom = { r0: cr - 46, r1: ro + 27, a0: x0 - span - 0.08, a1: x0 + span + 0.08 };
  const calO = plate({ f: body, front: face, back: () => zf + 3, c: 4, K: 4, draft: 0.05, cell, dom });
  const calI = plate({ f: body, front: () => zf - th - 2, back: () => zf - th - 34, c: 4, K: 3, draft: 0, cell: cell * 1.6, dom });
  const br = (r, a) => Math.max(blk(r, a, ro + 3, ro + 20, span - 0.02, 3), 0.15 - Math.abs(a - x0) > 0 ? 0.6 : -1e3);
  const bridge = plate({ f: br, front: () => zc - 12, back: () => zf - th - 8, c: 1.2, K: 2, draft: 0, cell: 2.6, dom });
  return { ring, hat, cal: [calO, calI, bridge], zc, zf, calR: [calIn(F), ro + 21], discR: ro };
}
function hardware(F, zTop) {
  const zs = F.zM + 13, r = F.lugHole, S = F.S, b = F.bore, z = zTop === undefined ? F.zH : zTop, out = { zs };
  const hexD = (x, y, ap) => { const p = TAU / 6, t = Math.atan2(y, x), q = mod(t + p / 2, p) - p / 2; return Math.hypot(x, y) * Math.cos(q) - ap; };
  if (!F.lock) {
    out.seat = lathe([[r + 2.2, zs + 6], [r - 0.6, zs + 5], [r - 1.2, zs + 0.5], [8.2, zs - 5], [7, zs - 12]], 40, { flip: true });
    out.nut = plate({ f: (q, a) => rinter(hexD(q * Math.cos(a), q * Math.sin(a), 8.5), q - 9.5, 0.4), front: q => zs + 13.5 - 0.012 * q * q - 1.6 * smooth(5.6, 4.6, q), back: () => zs, c: 1, K: 3, draft: 0, cell: 1.1, G: 6, dom: { r0: 0.02, r1: 11, a0: 0, a1: TAU / 6 } });
    out.washer = lathe(fillet([[0.01, zs + 1.5, 0], [12.6, zs + 1.5, 2], [12.8, zs - 1.5, 1], [8, zs - 5.5, 0]], false), 32, {});
  }
  const cap = (w, h) => lathe(fillet([[0.01, z + h, 0], [w * 0.55, z + h - 0.2, 30], [w * 0.66, z + h - 2, 1.2], [w * 0.74, z + h - 2, 1.2], [w * 0.8, z + h + 0.6, 2], [w - 0.6, z + h + 0.4, 1.6], [w - 0.6, z + h - 17, 0]], false), 96, {});
  if (S.cap === 'dome') out.cap = lathe(fillet([[0.01, z + 13, 0], [b * 0.6, z + 12, 22], [b * 0.94, z + 5, 9], [b - 0.6, z - 2, 4], [b - 0.6, z - 20, 0]], false), 96, {});
  else if (S.cap === 'hex') {                            /* spinner-style hexagon on a flange */
    const ap = Math.min(b + 3, 36);
    out.nutBig = plate({ f: (q, a) => rinter(hexD(q * Math.cos(a), q * Math.sin(a), ap), q - ap * 1.12, 1), front: q => z + 15 - 5.5 * smooth(ap * 0.72, ap * 0.62, q) - 0.0022 * q * q, back: () => z - 4, c: 2.4, es: 'flat', draft: 0.03, cell: 1.7, G: 6, dom: { r0: 0.02, r1: ap * 1.12 + 4, a0: 0, a1: TAU / 6 } });
    out.cap = lathe(fillet([[ap * 0.5, z + 4, 0], [ap + 5.5, z + 4, 2], [ap + 6.5, z - 1, 0]], false), 80, {});
  } else if (S.cap === 'cover') {                        /* large cover, hides the bolts */
    const w = clamp(S.coverD / 2, F.lugR + 17, F.rPad + 40), t = z + 3;
    out.cap = lathe(fillet([[0.01, t + 9, 0], [b * 0.8, t + 8.6, 20], [b * 0.92, t + 6.8, 1.2], [b, t + 6.8, 1.2], [b * 1.08, t + 8.4, 2], [w * 0.7, t + 7.4, 60], [w - 3, t + 3.6, 3.5], [w, t - 1, 1.5], [w, t - 7, 0]], false), 128, {});
  } else if (S.cap === 'lock') {                         /* centre lock: castellated ring nut */
    const ro = Math.min(52, F.rPad - 6), n = 8, p = TAU / n;
    out.nutBig = plate({ f: (q, a) => { const t = mod(a + p / 2, p) - p / 2; return Math.max(rinter(q - ro, -(Math.hypot(q * Math.cos(t) - ro - 3, q * Math.sin(t)) - 9), 1.5), b * 0.74 - q); }, front: q => z + 14 - 3 * smooth(ro - 12, ro, q), back: () => z - 8, c: 1.4, draft: 0.02, cell: 2, G: n, dom: { r0: b * 0.74 - 3, r1: ro + 3, a0: 0, a1: p } });
    out.cap = cap(b * 0.76, 9);
  } else out.cap = cap(b, -5.2);
  out.valve = lathe(fillet([[0.01, 34, 0], [4.6, 34, 1.4], [5, 24, 0.6], [4.3, 23, 0.4], [4.1, 6, 0.6], [7.5, 4, 1.6], [8, -6, 0]], false), 24, {});
  return out;
}

/* =====================================================================
   Build one layer, with every cutter / mask stacked above it folded in
   ===================================================================== */
function layerMesh(F, layers, objs, i, cell) {
  const L = layers[i], o = objs[i], tools = [], masks = [], S = F.S; let G = o.G, topHub = o.hub;
  for (let j = i + 1; j < layers.length; j++) {
    const T = layers[j]; if (!T.on) continue;
    if (T.op === 'cut') { tools.push({ N: objs[j].N, w: objs[j].wMin, cut: T.cut, d: (r, a) => objs[j].d(r, a) }); G = gcd(G, objs[j].N); }
    else if (T.op === 'and') { masks.push(objs[j]); G = gcd(G, objs[j].N); }
    else if (T.from === 'hub') topHub = false;
  }
  const thru = tools.filter(t => t.cut <= 0 || t.cut >= L.T - 2), mill = tools.filter(t => !thru.includes(t)), hubMill = [];
  if (S.hubMill && topHub && F.lugs && !o.lobed && S.cap !== 'cover') {     /* weight-saving pockets between the bolts */
    const hr = Math.min(9.5, F.lugR * Math.sin(Math.PI / F.lugs) - F.lugHole - 4), p = TAU / F.lugs;
    if (hr > 3.5) hubMill.push({ N: F.lugs, w: hr * 2, cut: Math.min(16, S.padT * 0.45), d: (r, a) => { const q = mod(a, p) - p / 2, x = r * Math.cos(q) - F.lugR, y = r * Math.sin(q); return Math.hypot(x - clamp(x, 0, 7 + S.padX * 0.6), y) - hr; } });
  }
  const solid = (r, a) => {
    let d = o.d(r, a);
    for (const m of masks) d = rinter(d, m.d(r, a), 3);
    for (const t of thru) d = rinter(d, -t.d(r, a), 3);
    return o.lugsAnd(d, r, a);
  };
  const r0 = Math.max(4, (o.hub ? F.bore : o.rs) - 5), r1 = o.re + 5;
  const narrow = Math.min(o.wMin, ...tools.map(t => t.w * 1.2));
  let cs = clamp(narrow / 5, cell * 0.55, cell);
  /* cap the grid so no combination of settings can stall the page */
  const cells = c => TAU / (o.split ? tools.concat(masks).reduce((q, t) => gcd(q, t.N), o.N) : G) * r1 * 0.86 * (r1 - r0) / (c * c), cap = cell > 3.2 ? 9000 : 64000;
  if (cells(cs) > cap) cs *= Math.sqrt(cells(cs) / cap);
  const cHub = Math.min(o.c, 1.3), re = F.lugR + F.lugHole, cRim = Math.min(o.c, o.rimEnd ? (o.re - o.rI) * 0.3 : L.ring1 > 0 ? L.ring1 * 0.36 : o.c), cIn = Math.min(o.c, !o.hub && L.ring0 > 0 ? L.ring0 * 0.36 : o.c);
  const ro = o.rimEnd ? o.rI : o.re - L.ring1, wide = Math.max(9, o.c * 1.1);
  const ce = r => { const c = o.hub && F.lugs ? lerp(cHub, o.c, smooth(re + 1, re + wide + 2, r)) : lerp(cIn, o.c, smooth(o.rs + L.ring0, o.rs + L.ring0 + 10, r)); return lerp(c, Math.min(c, cRim), smooth(ro - 2 - o.c, ro - 1, r)); };
  const base = {
    f: solid, c: ce, er: o.er, es: L.es, under: Math.min(L.under, o.wMin * 0.3), draft: F.P.draft, maxDraft: Math.max(1, o.fil * 0.4), cell: cs,
    front: (r, a, c) => o.front(r, a, c), back: r => o.back(r),
    codeFn: !o.hole && L.sec !== 'flat' && L.relief > 0 && (L.sec === 'ridge' || L.br > 1) ? (r, a) => o.codeAt(r, a) : null
  };
  const parts = [], make = (g, a, b, mills, extra) => {
    const dom = { r0: a, r1: b, a0: 0, a1: TAU / g }, B = Object.assign({}, base, { G: g, dom }, extra);
    if (!mills.length) { parts.push(plate(B)); return; }
    let deep = 0; const tool = (r, a) => { let d = 1e9; for (const t of mills) { const x = t.d(r, a); if (x < d) { d = x; deep = t.cut; } } return d; };
    const floor = (r, a) => { tool(r, a); return o.prof(r) - deep; };
    parts.push(plate(Object.assign({}, B, {                  /* the face with pockets removed */
      f: (r, a) => rinter(solid(r, a), -tool(r, a), 1.5), open: true, c: r => Math.min(ce(r), 2.5), er: 1, es: 'flat',
      wallTo: (r, a) => (-tool(r, a) > solid(r, a) + 0.4 ? floor(r, a) - 0.5 : undefined)
    })));
    parts.push(Object.assign(plate(Object.assign({}, B, { f: (r, a) => Math.max(solid(r, a) + o.c * 0.2, tool(r, a) - 1.5), front: floor, faceOnly: true, codeFn: null })), { pocket: true }));
    parts.push(plate(Object.assign({}, B, {                  /* back shell, and the wall where a pocket breaks out */
      codeFn: null, front: (r, a) => (tool(r, a) < 0 ? floor(r, a) : o.prof(r) - Math.max(...mills.map(t => t.cut))) - 0.6, c: 0.6, er: 1, es: 'round', under: 0
    })));
  };
  if (o.split && masks.every(m => m.hub)) {              /* bolt-circle ring, on its own symmetry */
    let q = o.N; for (const t of tools.concat(masks)) q = gcd(q, t.N);
    /* the ring runs 1.4 mm on underneath the spokes, so the joint between the two grids cannot show */
    const sp = o.split; make(F.lugs, r0, sp + 1.4, hubMill, { codeFn: null, under: 0, cell: Math.min(cs, 2.6), front: (r, a) => o.front(r, a, -1) - 0.05 * smooth(sp - 0.3, sp + 0.2, r), back: r => o.back(r) + 0.05 * smooth(sp - 0.3, sp + 0.2, r) }); make(q, sp, r1, mill);
  } else make(G, r0, r1, mill.concat(hubMill));
  const all = mill.concat(hubMill);
  return { parts, G, solid, depth: all.length ? all[0].cut : 0, tool: all.length ? (r, a) => { let d = 1e9; for (const t of all) d = Math.min(d, t.d(r, a)); return d; } : null };
}

/* =====================================================================
   Checks: what a wheel engineer would ask first
   ===================================================================== */
function inspect(F, layers, objs, solids) {
  const res = { hubToRim: false, floating: [], stub: [], minT: 1e9, vol: 0, minSpoke: 1e9, calGap: 1e9, windows: 0 };
  const act = layers.map((L, i) => i).filter(i => layers[i].on && layers[i].op === 'add');
  if (!act.length) return res;
  let G = F.lugs; for (const i of act) G = gcd(G, solids[i].G); G = G || 1;
  const NR = 74, NA = clamp(Math.round(360 / G), 60, 360), sec = TAU / G, rm = Math.max(...act.map(i => objs[i].re));
  const r0 = F.bore, M = act.length, sz = (NR + 1) * NA, par = new Int32Array(M * sz + 2), HUB = M * sz, RIM = HUB + 1;
  for (let i = 0; i < par.length; i++) par[i] = i;
  const find = x => { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; };
  const join = (a, b) => { a = find(a); b = find(b); if (a !== b) par[a] = b; };
  const inn = new Uint8Array(M * sz), rest = act.map(() => [0, 0]); let open = 0, tot = 0;
  const cal = { r0: calIn(F), r1: F.S.disc / 2 + 21, z: F.zM + CAL_Z };
  for (let k = 0; k <= NR; k++) {
    const r = lerp(r0, rm, k / NR);
    for (let j = 0; j < NA; j++) {
      const a = sec * j / NA, c = k * NA + j, iv = []; let any = false;
      for (let m = 0; m < M; m++) {
        const i = act[m]; if (r > objs[i].re || r < objs[i].rs - 0.5) continue;
        if (solids[i].solid(r, a) >= -1) continue;
        any = true; const id = m * sz + c; inn[id] = 1;
        if (k > 0 && inn[id - NA]) join(id, id - NA);
        if (j > 0 && inn[id - 1]) join(id, id - 1);
        if (j === NA - 1 && inn[id - NA + 1]) join(id, id - NA + 1);
        const zf = objs[i].prof(r), zb = objs[i].back(r); let sup = 0; iv.push([zb, zf - (solids[i].tool && solids[i].tool(r, a) < 0 ? solids[i].depth : 0)]);
        for (let q = 0; q < m; q++) if (inn[q * sz + c]) { const o = objs[act[q]]; if (o.prof(r) > zb - 0.5 && o.back(r) < zf + 0.5) { join(id, q * sz + c); sup = 1; } }
        if (!objs[i].hub && r < objs[i].rs + 9) { rest[m][0]++; rest[m][1] += sup; }
        if (objs[i].hub && r < F.rPad - 6) join(id, HUB);
        if (objs[i].rimEnd && k > NR - 2 && r > objs[i].rI) join(id, RIM);
        else if (objs[i].rimEnd && r > objs[i].rI + 2) join(id, RIM);
        if (r > cal.r0 && r < cal.r1) res.calGap = Math.min(res.calGap, zb - cal.z);
      }
      if (iv.length) { iv.sort((p, q) => p[0] - q[0]); let top = -1e9, h = 0; for (const [b, t] of iv) { if (t > top) { h += t - Math.max(b, top); top = t; } } res.vol += h * r * sec / NA * (rm - r0) / NR * G; }   /* overlapping layers count once */
      if (r > F.rPad && r < Math.min(...act.map(i => objs[i].rI))) { tot += r; if (!any) open += r; }
    }
  }
  res.hubToRim = find(HUB) === find(RIM); res.windows = tot ? open / tot : 0;
  for (let m = 0; m < M; m++) {
    let bad = 0, all = 0; for (let c = 0; c < sz; c++) if (inn[m * sz + c]) { all++; if (find(m * sz + c) !== find(HUB) && find(m * sz + c) !== find(RIM)) bad++; }
    if (all && bad / all > 0.02) res.floating.push(act[m]);
  }
  rest.forEach(([n, s], m) => { if (n && s / n < 0.12) res.stub.push(act[m]); });     /* inner ends that rest on nothing */
  for (const i of act) { res.minSpoke = Math.min(res.minSpoke, objs[i].wMin); res.minT = Math.min(res.minT, layers[i].T); }
  if (res.calGap > 1e8) res.calGap = null;
  return res;
}

/* Section width range a rim takes, as a share of tyre width - interpolated from common ETRTO sizes */
function tyreFit(S) {
  const T = [[25, 0.88, 1.0], [30, 0.86, 0.98], [35, 0.83, 0.985], [40, 0.81, 0.97], [45, 0.79, 0.96], [55, 0.68, 0.93], [70, 0.64, 0.86]];
  let lo = T[0], hi = T[T.length - 1];
  for (let i = 1; i < T.length; i++) if (S.ar <= T[i][0]) { lo = T[i - 1]; hi = T[i]; break; }
  const k = clamp((S.ar - lo[0]) / ((hi[0] - lo[0]) || 1), 0, 1), w = S.tw / 25.4;
  return [Math.round(w * lerp(lo[1], hi[1], k) * 2) / 2, Math.round(w * lerp(lo[2], hi[2], k) * 2) / 2];
}

/* =====================================================================
   Whole wheel
   ===================================================================== */
function prepare(S, layers) {
  const F = makeFrame(S, layers), objs = []; let base = null, under = null;
  layers.forEach(L => { const o = new Layer(F, L, base, under); objs.push(o); if (L.on && L.op === 'add') { if (!base) base = o; under = o; } });
  return { F, objs, base };
}

const Kernel = { TAU, clamp, lerp, smooth, mod, gcd, runion, rinter, fillet, SPEC0, LAYER0, PROC, windowSDF, mkLayer, landZ, rimSection, wallR, makeFrame, Layer, contour, plate, lathe, CAL_Z, calIn, tyreSection, brake, hardware, layerMesh, inspect, tyreFit, prepare };
if (typeof module !== 'undefined') module.exports = Kernel;
