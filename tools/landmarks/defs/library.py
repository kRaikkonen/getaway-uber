# Main Library (Moshe Safdie, 2003): the leaning crescent wall one can walk up, the triangle of glass and concrete, the slab, the drum
from kit import *
mat('sandcast', (.335, .285, .22), .82, 'concrete', 3.2, course=2.3, block=3.45, joint=.03, js=.35, grime=.45, alt=(.32, .255, .185), var=.3); mat('rawconc', (.33, .325, .31), .85, 'concrete', 3., grime=.5); mat('titan', (.40, .41, .42), .42, 'metal', 2.5, course=1.0, block=3.4, joint=.025, js=.45, metal=.35, grime=.2, alt=(.38, .39, .40), var=.4)
mat('louvre', (.055, .053, .052), .55, 'metal', 2., course=.28, block=99., joint=.06, js=.5)
OUTER = [(-1245.1, 422.9), (-1233.6, 424.4), (-1222.7, 427.3), (-1212.0, 431.0), (-1201.7, 435.8), (-1192.6, 441.7), (-1185.5, 447.6), (-1179.6, 453.7), (-1174.6, 459.0), (-1170.4, 465.0), (-1166.7, 472.7), (-1161.6, 485.1), (-1158.8, 496.6), (-1156.8, 508.4), (-1156.5, 517.6), (-1157.7, 529.2), (-1160.1, 539.5), (-1162.3, 545.4), (-1164.5, 551.2), (-1170.5, 562.3)]
INNER = [(-1245.5, 428.4), (-1240.5, 428.6), (-1231.3, 430.4), (-1224.7, 432.1), (-1217.6, 434.9), (-1207.9, 439.5), (-1200.1, 444.7), (-1191.8, 451.3), (-1186.0, 457.4), (-1181.9, 462.9), (-1177.2, 468.9), (-1173.4, 475.7), (-1168.4, 486.7), (-1166.2, 493.0), (-1164.5, 499.6), (-1163.4, 506.2), (-1162.9, 512.6), (-1162.8, 522.4), (-1163.8, 532.3), (-1165.8, 541.7), (-1169.0, 550.5), (-1174.1, 560.0)]
from shapely.geometry import LineString
def smooth(line, n):
    L = LineString(line); p = np.array([L.interpolate(k / (n * 4), True).coords[0] for k in range(n * 4 + 1)]); q = p.copy()
    for _ in range(14): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q
def library(b):
    S = 'sandcast'; b.small = .6; b.floodf = lambda x, y, z, n: .35 * math.exp(-y / 9.) + .05; F = 4.62; n = 33; m = b.lod
    o, i = smooth(OUTER, n)[::4], smooth(INNER, n)[::4]; H = lambda t: 26.9 + (5.1 - 26.9) * (t / n); inside = lambda t: t < 18.9
    def P(t, y, side):
        k = min(int(t), n - 1); f = t - k; a, c = o[k] * (1 - f) + o[k + 1] * f, i[k] * (1 - f) + i[k + 1] * f; d = (c - a) / np.linalg.norm(c - a); a = a + d * 3.4 * y / 26.; return (tuple(a + d * side)[0], y, tuple(a + d * side)[1]) if side < 1.5 else (tuple(c + d * (side - 5.) * 1.)[0], y, tuple(c + d * (side - 5.))[1])
    def cell(t0, t1, y0, y1f, op, sides, glass):
        """One field of the lattice: op = opening (t, t, y, y) or None; y1f: its (sloping) head."""
        for s0, s1, q in sides:
            f = lambda t, y, s=s0: P(t, y, s); nn = np.cross(np.subtract(f(t1, y0), f(t0, y0)), np.subtract(f(t0, y0 + 1), f(t0, y0))); ref = np.array(P(t0, y0, 0.)) - np.array(P(t0, y0, 5.)); nn = nn / np.linalg.norm(nn); nn = nn if np.dot(nn, ref) * q > 0 else -nn; N = tuple(nn); L = math.dist(f(t0, y0), f(t1, y0)); U = lambda t: t * 4.7
            def qd(a, c, ya, yb, yc, yd): b.quad([f(a, ya), f(c, yb), f(c, yc), f(a, yd)], N, S, None, [(U(a), ya), (U(c), yb), (U(c), yc), (U(a), yd)])
            if op is None: qd(t0, t1, y0, y0, y1f(t1), y1f(t0)); continue
            a, c, ya, yb = op; qd(t0, a, y0, y0, y1f(a), y1f(t0)); qd(c, t1, y0, y0, y1f(t1), y1f(c)); qd(a, c, y0, y0, ya, ya); qd(a, c, yb(a), yb(c), y1f(c), y1f(a))
            if m and not glass: continue
            g = lambda t, y: P(t, y, s1)
            if not m:
                for r, nv in (([f(a, ya), g(a, ya), g(a, yb(a)), f(a, yb(a))], np.subtract(f(c, ya), f(a, ya))), ([f(c, ya), g(c, ya), g(c, yb(c)), f(c, yb(c))], np.subtract(f(a, ya), f(c, ya))), ([f(a, ya), f(c, ya), g(c, ya), g(a, ya)], (0, 1, 0)), ([f(a, yb(a)), f(c, yb(c)), g(c, yb(c)), g(a, yb(a))], (0, -1, 0))): nv = np.array(nv, float); b.quad(r, tuple(nv / np.linalg.norm(nv)), S, None, None, .72)
            if glass:
                h = f if m else g; W, hh = math.dist(f(a, ya), f(c, ya)), yb(a) - ya; pt = 'louvre' if y0 < 1 or glass == 'l' else None
                b.quad([h(a, ya), h(c, ya), h(c, yb(c)), h(a, yb(a))], N, 'louvre' if pt else 'dark', None if pt else Pat(W, hh, 0, W, 0, hh, .03, 0, 4, 4, .07, (.05, .05, .052), 0, (.55, .64, .68), .26, lit=.8, cool=.35, blinds=0), [(0, 0), (W, 0), (W, hh), (0, hh)])
    for k in range(n):
        for r in range(6):
            y0 = r * F; top = lambda t: min(H(t), y0 + F); hi = max(top(k), top(k + 1))
            if hi < y0 + .15: break
            g = inside(k); sides = [(0., .9, 1)] + ([] if g else [(5., 4.1, -1)]); e = .105; low = min(H(k + 1), y0 + F)
            whole = H(k + 1) >= y0 + F; head = (lambda t: y0 + F - .12) if whole else (lambda t: H(t) - 1.15); ya = y0 + (.95 if r else .75)
            gate = 21 <= k < 24 and r < 2
            if gate and k < 23 or gate and r == 1 and False: continue
            if gate: cell(k + 1 - e, k + 1, y0, top, None, sides, False); [b.quad([P(k + 1 - e, y0, .0), P(k + 1 - e, y0, 5.), P(k + 1 - e, y0 + F, 5.), P(k + 1 - e, y0 + F, .0)], tuple(np.subtract(P(k, 0, 0), P(k + 1, 0, 0)) / 4.7), S)]; continue
            op = (k + e, k + 1 - e, ya, head) if head(k + 1) - ya > .45 else None; cell(k, k + 1, y0, top, op, sides, ('l' if k == 18 else g) or (18 < k < 21 and r < 1))
            if not g and r and not m: b.quad([P(k, y0 + .4, .5), P(k + 1, y0 + .4, .5), P(k + 1, y0 + .4, 4.6), P(k, y0 + .4, 4.6)], (0, 1, 0), 'rawconc'); b.quad([P(k, y0, .5), P(k + 1, y0, .5), P(k + 1, y0, 4.6), P(k, y0, 4.6)], (0, -1, 0), 'rawconc', ao=.6)
        q = [P(k, H(k), 0.), P(k + 1, H(k + 1), 0.), P(k + 1, H(k + 1), 5.), P(k, H(k), 5.)]; b.quad(q, None if True else 0, S) if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1] > 0 else b.quad(q[::-1], None, S)
    # the stair behind the open bays beside the gate, and the gate's near cheek
    if not m:
        b.quad([P(21, 0, .0), P(21, 0, 5.), P(21, 2 * F, 5.), P(21, 2 * F, .0)], tuple(np.subtract(P(22, 0, 0), P(21, 0, 0)) / 4.7), S)
        for r in range(4):
            y = r * F; q = [P(19.1, y, 1.4), P(20.9, y + F, 1.4), P(20.9, y + F, 3.6), P(19.1, y, 3.6)] if r % 2 else [P(20.9, y, 1.4), P(19.1, y + F, 1.4), P(19.1, y + F, 3.6), P(20.9, y, 3.6)]
            if q[1][1] < H(21) - 1: b.quad(q, (0, 1, 0), 'louvre'); b.quad(q, (0, -1, 0), 'louvre')
    # its north-west end: two posts and the braced stair between
    for a, c in ((0., .9), (4.1, 5.)): f = [P(0, 0, a), P(0, 0, c), P(0, 26.9, c), P(0, 26.9, a)]; b.quad(f, (-1, 0, 0), S, None, [(0, 0), (.9, 0), (.9, 27), (0, 27)])
    b.quad([P(.02, 24.6, .9), P(.02, 24.6, 4.1), P(.02, 26.9, 4.1), P(.02, 26.9, .9)], (-1, 0, 0), 'louvre'); b.quad([P(.4, 0, .9), P(.4, 0, 4.1), P(.4, 26, 4.1), P(.4, 26, .9)], (-1, 0, 0), 'dark')
    if not m:
        for r in range(6): y = r * F; mid = np.add(P(0, y + 1.8, .9), P(0, y + 1.8, 4.1)) / 2; b.bar(mid, P(0, y + 4.2, 1.), .13, 'white'); b.bar(mid, P(0, y + 4.2, 4.), .13, 'white'); b.bar(P(0, y + .2, .9 if r % 2 else 4.1), mid, .13, 'white'); r and b.bar(P(0, y, .9), P(0, y, 4.1), .2, 'louvre')
        f = P(n, 0, 0), P(n, 0, 5), P(n, 5.1, 5), P(n, 5.1, 0)
    f = [P(n, 0, 0), P(n, 0, 5), P(n, 5.1, 5), P(n, 5.1, 0)]; b.quad(f, None, S); b.quad(f[::-1], None, S)
    # ---- the slab along 200 East: a grid of deep windows, its top row open to the sky
    x0, x1, z0, z1 = -1263.7, -1252.8, 443.4, 505.8; T = 28.1; RF = 23.7
    W = lambda **k: Pat(3.45, F, .55, 2.9, .85, 4.05, .55, 0, 1, 4, .05, (.05, .05, .052), 0, (.58, .68, .72), .24, lit=.55, cool=.4, blinds=.2, **k)
    w = b.side(x0, z0, x1, z1, 'w'); L = w.L; N = 18; w.face(0, L, 0, .6, 0, S); w.face(0, L, .6, RF, 0, S, W(), N, 5); p = L / N
    def openrow(w, L, N, u0=0.):
        p = L / N; w.face(u0, u0 + L, RF, RF + .8, 0, S); w.face(u0, u0 + L, T - .75, T, 0, S)
        for k in range(N): w.face(u0 + k * p, u0 + k * p + .55, RF + .8, T - .75, 0, S); w.face(u0 + (k + 1) * p - .55, u0 + (k + 1) * p, RF + .8, T - .75, 0, S)
        if m: return
        for k in range(N):
            a, c = u0 + k * p + .55, u0 + (k + 1) * p - .55; w.edge([(a, RF + .8), (c, RF + .8), (c, T - .75), (a, T - .75)], -.8, 0, S, True, .75)
        for (a, c, ya, yb) in [(u0 + k * p - .55, u0 + k * p + .55, RF + .8, T - .75) for k in range(N + 1)] + [(u0, u0 + L, RF, RF + .8), (u0, u0 + L, T - .75, T)]: a, c = max(a, u0), min(c, u0 + L); w.quad([(a, ya, -.8), (c, ya, -.8), (c, yb, -.8), (a, yb, -.8)], w.N(0, 0, -1), S)
    openrow(w, L, N); w.quad([(0, T, 0), (L, T, 0), (L, T, -.8), (0, T, -.8)], (0, 1, 0), S)
    e = b.side(x0, z0, x1, z1, 'e'); e.face(0, L, 0, RF, 0, S, W(), N, 5); openrow(e, L, N); e.quad([(0, T, 0), (L, T, 0), (L, T, -.8), (0, T, -.8)], (0, 1, 0), S)
    b.top(rect(x0, z0, x1, z1), RF, 'roofwhite'); b.extrude(rect(x0 + 1.5, 462., x1 - 1., 477.5), RF, 28.0, 'rawconc', 'roofwhite'); b.extrude(rect(x0 + 1.5, 493, x1 - 1., 500), RF, 27.7, 'rawconc', 'roofwhite')
    for d in 'ns':
        w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, 0, T, 0, S); w.quad([(0, RF, -.4), (w.L, RF, -.4), (w.L, T, -.4), (0, T, -.4)], w.N(0, 0, -1), S); w.quad([(0, T, 0), (w.L, T, 0), (w.L, T, -.4), (0, T, -.4)], (0, 1, 0), S)
        if d == 'n':
            w.box(3.4, 5.9, 21., 23.9, 0, 1.1, 'dark', always=True); w.face(3.55, 5.75, 21.15, 23.75, 1.12, 'dark', Pat(2.2, 2.6, 0, 2.2, 0, 2.6, .02, 0, 1, 3, .07, lit=1., glass=(.6, .68, .72), mirror=.13), 1, 1)
            w.text('The City Library', 4.6, 6.6, .75, 0, .06, 'dark'); [w.box(3.1 + k * .75, 3.7 + k * .75, 7.8 + (k % 2) * .5, 10.6 - (k % 2) * .4, 0, .08, 'dark') for k in range(4)]
    # ---- the triangle: glass between concrete floors, planted terraces on top
    G = Pat(3.1, F, .03, 3.07, .95, F - .02, .04, 0, 1, 1, .05, (.30, .31, .31), 0, (.62, .72, .74), .13, lit=.85, cool=.3, blinds=0)
    tri = [(-1249.3, 448.4), (-1248.3, 505.5), (-1241.2, 503.6), (-1234.3, 501.4), (-1228.0, 498.6), (-1222.7, 496.0), (-1218.0, 493.4), (-1212.8, 490.3), (-1207.3, 486.7), (-1202.0, 482.6), (-1197.0, 478.0), (-1192.0, 473.1), (-1187.8, 468.5), (-1186.6, 467.5), (-1236.1, 440.1)]; tri2 = tri[:-1] + [(-1241.1, 437.3), (-1250.7, 432.3), (-1250.3, 446.8)]
    b.extrude(tri2, 0, 19.4, 'rawconc', None, G, 4)
    for f in range(1, 5): b.moulding(cw(tri2), f * F + (.0 if f < 4 else .6), [(0, 0), (.55, 0), (.55, .85), (0, .85)], 'rawconc') if not m else None
    top = Polygon(tri2).buffer(0); d = np.array([-.447, -.894]); base = np.dot((-1248, 478), d)
    b.top(list(top.exterior.coords), 20.1, 'roof')
    for off, y in ((0., 22.0), (9., 23.6), (20., 24.7)):
        c = np.array([-1220., 480.]) ; k = base + off; half = [tuple(d * (k + s * 200) + np.array([-d[1], d[0]]) * q * 300 + np.array([-d[1], d[0]]) * np.dot(c, (-d[1], d[0]))) for s, q in ((0, -1), (0, 1), (1, 1), (1, -1))]; g = top.intersection(Polygon(half)).buffer(-.6)
        if g.is_empty: continue
        for h in getattr(g, 'geoms', [g]): b.extrude(list(h.exterior.coords), 19.8, y, 'rawconc', 'terrace' if off else 'roof')
    b.extrude([(-1223.2, 447.2), (-1220.9, 443.1), (-1210.9, 448.7), (-1213.2, 452.8)], 19, 27.7, 'rawconc', 'roofwhite')
    # the glass over the urban room between triangle and crescent, the glazed ends
    lens = [(-1181.9, 462.9), (-1186.0, 457.4), (-1191.8, 451.3), (-1200.1, 444.7), (-1207.9, 439.5), (-1217.6, 434.9), (-1224.7, 432.1), (-1231.3, 430.4), (-1240.5, 428.6), (-1241.1, 437.3), (-1236.1, 440.1), (-1186.6, 467.5)]; hy = lambda x, z: 19.6 + 5.4 * min(1, max(0, (-1183 - x) / 57.))
    tr, vs = triangulate(cw(lens)); pts = [(x, hy(x, z), z) for x, z in vs]; b.fan(pts, tr, (-.09, .99, 0), 'dark', Pat(1.7, 1.7, 0, 1.7, 0, 1.7, .02, 0, 1, 1, .09, (.25, .26, .27), 2, (.42, .56, .58), .30, lit=1., cool=.1, blinds=0), [(x - pts[0][0] + 80, z - pts[0][2] + 80) for x, _, z in pts])
    for a, c in (((-1241.1, 437.3), (-1240.5, 428.6)), ((-1181.9, 462.9), (-1186.6, 467.5))):
        w = b.wall(a, c); h = hy(*a); w.face(0, w.L, 0, h, 0, 'dark', Pat(1.75, 2.3, 0, 1.75, 0, 2.3, .03, 0, 1, 1, .05, (.2, .21, .22), 2, (.5, .6, .6), .15, lit=1., cool=.1), None, None)
    # ---- the drum with its saddle roof
    cx, cz, r = -1173.6, 442.1, 11.3; k = 32 if not m else 12; hh = lambda a: 5.0 + 1.1 * math.cos(2 * (a - .3)) + 1.8 * max(0, math.cos(a - math.pi + .35)) ** 2; R = [(cx + r * math.cos(t * 2 * math.pi / k), cz + r * math.sin(t * 2 * math.pi / k), hh(t * 2 * math.pi / k)) for t in range(k + 1)]
    for t in range(k): a, c = R[t], R[t + 1]; an = (t + .5) * 2 * math.pi / k; f = lambda q: (math.cos(q), 0, math.sin(q)); a0, a1 = t * 2 * math.pi / k, (t + 1) * 2 * math.pi / k; b.quad([(c[0], 0, c[1]), (a[0], 0, a[1]), (a[0], a[2], a[1]), (c[0], c[2], c[1])], None, 'titan', None, [(-r * a1, 0), (-r * a0, 0), (-r * a0, a[2]), (-r * a1, c[2])], normals=[f(a1), f(a0), f(a0), f(a1)]); q = [(a[0], a[2], a[1]), (c[0], c[2], c[1]), (cx, 5.1, cz)]; b.tri(q, (0, 1, 0), 'titan')
mat('terrace', (.13, .115, .06), .95, 'grass' if 'grass' in LAYER else 'roof', 4.)

LANDMARKS = [dict(id='main_library', name='Salt Lake City Public Library', at=(-1210., 492.), ground=1299.4, fn=library, flood=(1.0, .8, .55), refs=[(-1275, 470, 1299.), (-1230, 515, 1299.3), (-1205, 505, 1299.3)], outline=[rect(-1262, 444, -1253, 505), rect(-1249, 435, -1190, 500), rect(-1240, 426, -1180, 460), rect(-1183, 432, -1160, 455), rect(-1172, 465, -1157, 555)])]
