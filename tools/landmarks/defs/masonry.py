# The stone and terracotta office blocks of 1907-1924: Boston, Newhouse, Kearns, Judge, Continental Bank (Hotel Monaco), Clift
from kit import *
mat('boslime', (.225, .214, .192), .85, 'plaster', 2.6, course=1.2, block=2.4, joint=.012, js=.25, grime=.55); mat('boslimeR', (.22, .209, .187), .85, 'plaster', 2.6, course=.52, block=40., joint=.07, js=.65, grime=.55); mat('bosgreen', (.024, .045, .038), .7, 'metal', 2.4, grime=.4)
mat('bosdark', (.075, .07, .062), .9, 'none', 2.6); mat('bosbrick', (.265, .19, .15), .9, 'brick', 2.2, grime=.5, alt=(.33, .235, .175), var=.3)
W0 = dict(glass=(.36, .42, .50), mirror=.13, lit=.28, cool=.25, blinds=.22, frame=(.045, .042, .038), fw=.08)
def exchange(b, x0, z0, x1, z1, S, court, letters=None, arches=False):
    """The twins: rusticated base, plain shaft, two colonnaded storeys, copper cresting; the corner to Exchange Place is round. S: +1 when that corner is the south one."""
    M, R = 'boslime', 'boslimeR'; b.m = M; b.small = .5; b.floodf = lambda x, y, z, n: .3 * math.exp(-y / 12.) + (.3 if y > 36 else 0); r = 5.8; H = 48.2; F = 3.65; Y = 13.3; fr = 35.2
    cz = z1 - r if S > 0 else z0 + r; cx = x0 + r; long = z1 if S > 0 else z0
    def tier(face, y0, y1, n, ww, sill, h, m, arch=0, py=2, o=0., px=1, **k): face(y0, y1, n, ww, sill, h, m, arch, py, o, px, {**W0, **k})
    def flat(w, groups):
        def f(y0, y1, k, ww, sill, h, m, arch, py, o, px, q):
            for u0, u1, n, rust in groups:
                n = max(1, round(n * k))
                if k: c = (u1 - u0) / n; w.face(u0, u1, y0, y1, o, R if rust and m == M else m, Pat(c, y1 - y0, (c - ww) / 2, (c + ww) / 2, sill, sill + h, .35, arch, px, py, **q), n, 1)
                else: w.face(u0, u1, y0, y1, o, m)
        return f
    a0 = math.pi / 2 if S > 0 else math.pi; c3 = r * math.pi / 6
    def curve(y0, y1, k, ww, sill, h, m, arch, py, o, px, q): b.lathe(cx, cz, [(r + o, y0), (r + o, y1)], m, 9, a0, a0 + math.pi / 2, pat=Pat(c3, y1 - y0, (c3 - ww) / 2, (c3 + ww) / 2, sill, sill + h, .35, arch, px, py, **q) if k else None)
    wl = b.wall((x0, cz if S > 0 else z1), (x0, z0 if S > 0 else cz)); st = b.wall((x1, z1), (cx, z1)) if S > 0 else b.wall((cx, z0), (x1, z0)); L, K = wl.L, st.L; e = 3.5; i = (K - 2 * e) / 4
    fl = flat(wl, [(0, e, 1, 1), (e, L - e, 4, 0), (L - e, L, 1, 1)]); fs = flat(st, [(0, e, 1, 1), *[(e + j * i, e + (j + 1) * i, 3, 0) for j in range(4)], (K - e, K, 1, 1)])
    for f, w in ((fl, wl), (fs, st), (curve, None)):
        if arches: f(0, 9.4, .4, 2.3, .4, 5.6, R, 1, 3, 0., 2, {**W0, 'room': 3, 'lit': .5})
        else: f(0, 5., 1, 2.1, .3, 4.0, R, 0, 2, 0., 2, {**W0, 'room': 3, 'lit': .5}); f(5., 9.4, 1, 1.6, .7, 2.9, R, 0, 2, 0., 1, W0)
        f(9.4, Y, 1, 1.45, .85, 2.35, R, 0, 2, 0., 1, W0)
        for j in range(6): f(Y + j * F, Y + (j + 1) * F, 1, 1.4, .85, 2.15, M, 0, 2, 0., 1, W0)
        f(fr, 36.3, 0, 1, 1, 1, M, 0, 1, .06, 1, W0)
        for j in range(2): f(36.3 + j * 4.05, 36.3 + (j + 1) * 4.05, 1, 1.45, .8, 2.45, M, 0, 2, 0., 1, W0)
        f(44.4, H - .2, 0, 1, 1, 1, M, 0, 1, 0., 1, W0)
        if w and not b.lod:
            io = lambda u, y0, y1, o: (w.box(u - .62, u + .62, y0, y0 + .3, 0, o + .6, M), w.column(u, y0 + .3, y1 - .55, .43, o, M, 12, .36), w.box(u - .55, u + .55, y1 - .22, y1, 0, o + .55, M), [w.oval(u + s_ * .44, y1 - .42, .23, .23, o + .1, o + .46, M, 7) for s_ in (-1, 1)])
            if w is wl: pil = [0, e, L - e, L]; q = (L - 2 * e) / 4; col = [e + q, L - e - q]
            else: pil = [0, e, e + i, K - e, K]; q = i / 3; col = [e + i + 2 * q * (j + 1) for j in range(int((K - 2 * e - i) / (2 * q) - .1))]
            for u in pil:
                a, c = max(u - .55, 0), min(u + .55, w.L); m = (a + c) / 2; w.box(a, c, 36.4, 44.4, 0, .42, M); w.box(a - .06, c + .06, 44.1, 44.4, 0, .52, M); [w.boss(m, y, .30, h, .42, .72, M, 6) for y, h in ((43.55, .42), (42.9, .38), (42.3, .30), (41.8, .24))]; w.oval(m, 45.3, .44, .62, .3, .72, M); [w.boss(m + s_ * .5, 45.0, .24, .34, .3, .55, M, 5) for s_ in (-1, 1)]
            for u in col: io(u, 36.4, 44.4, .28); w.oval(u, 45.3, .42, .58, .3, .68, M); [w.boss(u + s_ * .48, 45.0, .24, .34, .3, .55, M, 5) for s_ in (-1, 1)]
            for u in pil + col: u = min(max(u, .5), w.L - .5); w.prism(u, .8, [(0, fr - 1.35), (.12, fr - 1.35), (.34, fr - .9), (.42, 36.3), (0, 36.3)], M); [w.box(u - .3, u + .3, fr - 1.0 + .33 * k, fr - .86 + .33 * k, .3, .46, 'bosdark') for k in range(3)]
            W_ = [e * .5, L - e * .5, *[e + (k + .5) * (L - 2 * e) / 4 for k in range(4)]] if w is wl else [e * .5, K - e * .5, *[e + (k + .5) * i / 3 for k in range(12)]]
            for u in W_: w.box(u - .74, u + .74, 39.72, 40.95, 0, .10, M); w.face(u - .62, u + .62, 39.86, 40.8, .105, 'bosdark'); [w.boss(u + d, 40.36 - .1 * (d == 0), .27, .30, .1, .24, M, 5) for d in (-.4, 0, .4)]
            [w.box(k * .62 + .1, k * .62 + .46, fr + .32, fr + .74, .05, .12, 'bosdark') for k in range(int(w.L / .62))]
    if not b.lod:                                                              # the round corner: columns, shields, plates
        for a in (a0 + .06, a0 + math.pi / 2 - .06, a0 + math.pi / 6, a0 + math.pi / 3):
            n_ = (math.cos(a), math.sin(a)); w = b.radial(cx + n_[0] * r, cz + n_[1] * r, *n_, 1.); w.column(1., 36.7, 43.85, .43, .25, M, 12, .36); w.box(.4, 1.6, 36.4, 36.7, 0, .8, M); w.box(.45, 1.55, 44.18, 44.4, 0, .8, M); [w.oval(1. + s_ * .44, 43.98, .23, .23, .35, .71, M, 7) for s_ in (-1, 1)]; w.oval(1., 45.3, .42, .58, .3, .68, M); w.prism(1., .8, [(0, fr - 1.35), (.12, fr - 1.35), (.34, fr - .9), (.42, 36.3), (0, 36.3)], M)
    path = [(x0, z0), (x1, z0), (x1, z1)] if S > 0 else None; arc = [(cx + r * math.cos(a0 + math.pi / 2 * k / 6), cz + r * math.sin(a0 + math.pi / 2 * k / 6)) for k in range(7)]
    line = [(x1, z1), *arc, (x0, z0)] if S > 0 else [(x0, z1), *arc, (x1, z0)]          # the show front, clockwise
    back = cw([(x0, z0), (x1, z0), (x1, z1), *arc[0:1], *arc[1:]] if S > 0 else [(x0, z1), *arc, (x1, z0), (x1, z1)])
    for y, h, o in ((9.4, .9, .7), (13.4, .45, .3), (fr + .1, .4, .3), (36.4, .35, .35)): b.moulding(line, y - h, [(0, 0), (o * .5, h * .3), (o, h * .5), (o, h * .85), (0, h)], M, closed=False)
    b.moulding(line, 45.6, [(0, 0), (.35, .2), (.45, 1.12), (1.42, 1.16), (1.42, 1.5), (1.65, 1.95), (1.65, 2.2), (0, 2.6)], M, closed=False); b.moulding(line, 48.1, [(1.66, -.4), (1.66, .1), (1.2, .35)], 'bosgreen', closed=False)
    if not b.lod:
        for p, q in zip(line[:-1], line[1:]):
            w = b.wall(p, q); l = w.L; n = max(1, round(l / 1.02)); w.dentils(0, l, 45.66, 45.9, .3, .46, .34, .55, M); w.face(0, l, 46.05, 46.72, .455, 'bosdark')
            for k in range(n): w.prism((k + .5) * l / n, .46, [(.44, 46.28), (1.05, 46.34), (1.28, 46.5), (1.28, 46.74), (.44, 46.74)], M)
            n = max(1, round(l / 2.05))
            for k in range(n):                                                 # copper antefixes
                u = (k + .5) * l / n; R = [(u - .42, 48.1), (u + .42, 48.1), (u + .46, 48.6), (u + .26, 49.05), (u, 49.3), (u - .26, 49.05), (u - .46, 48.6)]; w.poly(R, 1.72, 'bosgreen'); w.edge(R, 1.25, 1.72, 'bosgreen'); w.poly(R, 1.25, 'bosgreen'); w.boss(u, 48.6, .3, .42, 1.72, 1.9, 'bosgreen', 6)
    # plain brick behind
    c0x, c0z, c1x, c1z = court; ell = cw([(x0, z0), (c0x, z0), (c0x, c1z), (x1, c1z), (x1, z1), *arc] if S > 0 else [(x0, z1), *arc, (x1, z0), (x1, c0z), (c0x, c0z), (c0x, z1)])
    for w in b.walls(ell):
        o = w.p(w.L / 2, 0); out = (abs(o[0] - x0) < .1 or abs(o[2] - long) < .1 or math.hypot(o[0] - cx, o[2] - cz) < r + .1 and (o[0] < cx and (o[2] > cz if S > 0 else o[2] < cz)))
        if out: continue
        w.face(0, w.L, 0, 9.4, 0, 'bosbrick'); w.face(0, w.L, 9.4, 47.6, 0, 'bosbrick', Pat(3.4, 3.82, 1.0, 2.4, .9, 3.0, .3, 0, 1, 2, **W0), None, 10)
        if letters and abs(o[2] - z0) < .1 and not b.lod: w.box(1.2, w.L - 2.2, 43.4, 45.6, 0, .12, 'dark'); w.text(letters, (w.L - 1.) / 2, 43.85, 1.25, .12, .2, 'white')
    b.top(ell, 47.2, 'roofwhite'); b.top(line if len(line) > 2 else ell, H + .05, M) if False else None; b.parapet(ell, 47.2, 1.0, .5, M); b.extrude(rect(c0x, c0z, c1x, c1z) if S > 0 else rect(c0x, c0z, c1x, c1z), 0, 7.6, 'bosbrick', 'roof'); return M
def boston(b): exchange(b, -1758.8, 274.8, -1712.6, 299.3, 1, (-1743.6, 274.8, -1712.6, 281.6), 'BOSTON BUILDING'); b.box(-1732, 47.2, 288, 15.6, 3.2, 11.6, 'bosbrick', 'roof'); b.box(-1732, 50.4, 286.8, 8, 3.2, 8.6, 'machine', 'roofwhite')
def newhouse(b): exchange(b, -1760.0, 318.1, -1711.5, 344.4, -1, (-1744., 337.2, -1711.5, 344.4), None, True); b.extrude(rect(-1743, 325.5, -1721, 336.6), 47.2, 49.7, 'bosbrick', 'roofwhite'); b.box(-1727, 49.7, 330, 6, 1.6, 9, 'machine')

mat('kearns', (.50, .495, .465), .4, 'none', 2.4, course=.62, block=1.5, joint=.014, js=.3, grime=.22); mat('kearnsorn', (.40, .395, .365), .5, 'none', 1.2, grime=.4); mat('kearnsbrick', (.255, .200, .137), .9, 'brick', 2.2, grime=.45, alt=(.31, .24, .155), var=.3); mat('kearnsgrey', (.20, .20, .195), .7, 'concrete', 2., course=.9, block=1.8, joint=.03, js=.5); mat('kred', (.20, .06, .035), .6, 'plaster', 2.)
def kearns(b):
    """1911, Sullivanesque: white terracotta to Main Street with tall arched bays, yellow brick at the sides."""
    T, K = 'kearns', 'kearnsbrick'; b.m = T; b.small = .5; b.floodf = lambda x, y, z, n: .5 * math.exp(-max(y - 6, 0) / 16.) + .08; x0, x1, z0, z1 = -1847., -1798.5, -236.8, -204.1; H = 45.3; Y = 6.8; F = 4.02
    W = {**W0, 'frame': (.46, .46, .44), 'fw': .08, 'glass': (.42, .58, .60), 'mirror': .2, 'blinds': .5}
    w = b.side(x0, z0, x1, z1, 'e'); L = w.L; e = 1.5; p = (L - 2 * e) / 7
    hs = [Hole(e + (i + .5) * p, 0, p - 1.3, 5.0 if i != 3 else 5.4, 1 if i == 3 else 0, .6, Pat(1, 1, px=3, py=2, **{**W0, 'room': 3, 'lit': .7, 'frame': (.2, .13, .05) if i == 3 else (.05, .05, .05)}), trim=(.35, .15) if i == 3 else None, mat='kearnsgrey') for i in range(7)]; w.holes(0, L, 0, 5.7, hs, 'kearnsgrey'); w.face(0, L, 5.7, Y, 0, T)
    w.dentils(0, L, 6.1, 6.4, 0, .25, .5, .5, T); w.box(0, L, 6.4, 6.8, 0, .45, T); w.box(L / 2 - 4.6, L / 2 + 4.6, 4.9, 6.05, 0, .2, T, always=False); w.box(L / 2 - 4.2, L / 2 + 4.2, 5.05, 5.9, .2, .24, 'kred'); w.text('KEARNS - BUILDING', L / 2, 5.2, .55, .24, .28, 'white')
    top = Y + 9 * F                                                                      # 43.0
    w.face(0, e, Y, top, 0, T); w.face(L - e, L, Y, top, 0, T)
    for i in range(7):
        a = e + i * p; pr = .62; u0, u1 = a + pr, a + p - pr; c = (u0 + u1) / 2; o = -.35 if not b.lod else 0.; hw = (u1 - u0) / 2; sp = top - .55 - hw * .8
        n = 6 if not b.lod else 3; arc = [(c + hw * math.cos(math.pi * k / n), sp + hw * .8 * math.sin(math.pi * k / n)) for k in range(n + 1)]; w.poly([(a, Y), (a + p, Y), (a + p, top), (a, top)], 0, T, [[(u0, Y + .01), (u1, Y + .01)] + arc])
        if not b.lod: w.edge([(u1, Y)] + arc + [(u0, Y)], o, 0, T, True, .75, closed=False)
        for j in range(9):
            v = Y + j * F; q = 1 if j in (6, 8) else 0; w.face(u0, u1, v, v + F, o, T if j not in (0, 5, 7) else T, Pat((u1 - u0) / 2, F, .18, (u1 - u0) / 2 - .1, 1.15, 3.75 if not q else 3.5, .3, q, 1, 2, **W), 2, 1)
            if not b.lod and j in (1, 6, 7, 8): w.box(u0, u1, v - .15, v + .95, o, o + .10, T, bottom=False); [w.boss(u0 + (u1 - u0) * (t + .5) / 5, v + .4, .36, .44, o + .10, o + .30, 'kearnsorn', 6 if t % 2 else 5, t) for t in range(5)]
            if not b.lod: w.box(u0, u1, v + 1.0, v + 1.15, o, o + .2, T, bottom=False)
        if not b.lod:
            w.box(a - .16, a + .16, Y, top, 0, .16, T, bottom=False)
            if i: w.column(a, 8.6, 12.4, .3, .3, 'kearnsorn', 8, .22, base=False); b.lathe(*w.p(a, 0, .3)[::2], [(.3, 12.4), (.34, 13.), (0, 13.3)], T, 8)
    w.face(0, L, top, H, 0, T); w.box(0, L, top + .1, top + .9, 0, .15, 'kearnsorn'); [w.prism((k + .5) * L / 46, .5, [(0, H - 1.55), (.5, H - 1.5), (.95, H - 1.2), (1.35, H - 1.05), (1.35, H - .72), (0, H - .72)], T) for k in range(46)]; [w.boss((k + .5) * L / 40, top + .5, .5, .36, .15, .34, 'kearnsorn', 6) for k in range(40)]
    for v0, v1, o0, o1 in ((H - 1.6, H - .75, 0, .45), (H - .75, H - .35, 0, 1.75), (H - .35, H, 0, 1.95)): w.box(-.7, L + .7, v0, v1, -1.6, o1, T, always=True)
    def side(w, cols, H=44.2):
        """Brick with tall blind arches: cols [(u, windows)]"""
        w.face(0, w.L, 0, Y, 0, K); hs = []; W2 = {**W, 'lit': .3}
        w.poly([(0, Y), (w.L, Y), (w.L, H), (0, H)], 0, K, [Hole(u, Y + 4, wd, H - 2.6 - Y - 4, 1).ring(8 if not b.lod else 3) for u, wd, k in cols])
        for u, wd, k in cols:
            r = Hole(u, Y + 4, wd, H - 2.6 - Y - 4, 1).ring(8 if not b.lod else 3); d = .15 if not b.lod else 0
            if d: w.edge(r, -d, 0, K, True, .75)
            w.poly(r, -d, K); q = (H - 2.6 - Y - 4 - .3) / 8.; c = wd / k
            for j in range(8): v = Y + 4 + j * q; w.face(u - wd / 2 + .25, u + wd / 2 - .25, v, v + q, -d + .015, K, Pat((wd - .5) / k, q, .3, (wd - .5) / k - .3, .8, q - .55, .22, 1 if j == 7 else 0, 1, 2, **W2), k, 1) if j < 7 or True else None
    N = b.side(x0, z0, x1, z1, 'n'); side(N, [(2.6, 2.6, 1), (6.0, 2.6, 1), (10.7, 4.4, 2), (15.8, 4.4, 2), (20.9, 4.4, 2), (26., 4.4, 2), (31.1, 4.4, 2), (36.2, 4.4, 2), (41.3, 4.4, 2), (45.6, 2.6, 1)])
    cx0, cx1, cz = -1830.1, -1816.5, -221.
    for a, c in ((x0, cx0), (cx1, x1)): w = b.wall((c, z1), (a, z1)); l = w.L; side(w, [(l * .18, 2.6, 1), (l * .5, 2.6, 1), (l * .82, 2.6, 1)])
    for a, c in (((x0, z1), (x0, z0)), ((cx1, z1), (cx1, cz)), ((cx1, cz), (cx0, cz)), ((cx0, cz), (cx0, z1))): w = b.wall(a, c); w.face(0, w.L, 0, Y, 0, K); w.face(0, w.L, Y, 43., 0, K, Pat(4.2, F, .5, 3.7, 1.0, 3.2, .25, 0, 2, 2, **W), None, 9); w.face(0, w.L, 43., 44.2, 0, K)
    U = [(x0, z0), (x1, z0), (x1, z1), (cx1, z1), (cx1, cz), (cx0, cz), (cx0, z1), (x0, z1)]; b.top(U, 43.4, 'roof'); b.parapet(U, 43.4, .8, .35, K); b.extrude(rect(cx0, cz, cx1, z1), 0, 8., K, 'roof'); b.extrude(rect(-1828.5, -236, -1815, -221.5), 43.4, 50.6, K, 'roofwhite', Pat(3.6, 7, 1.2, 2.4, 3, 5, .2, **W0)); b.box(-1838, 43.4, -227, 8, 1.8, 12, 'machine')

mat('judgebrick', (.215, .115, .08), .9, 'brick', 2.2, grime=.45, alt=(.24, .135, .095), var=.35); mat('judgestone', (.33, .235, .185), .8, 'plaster', 2.4, course=.6, block=1.6, joint=.03, js=.5, grime=.45)
def judge(b):
    """1907: eight storeys of red-brown brick over a stone base, a deep pink cornice (no free photograph; from lidar, the aerial photo and memory)."""
    K, S = 'judgebrick', 'judgestone'; b.m = K; b.small = .5; b.floodf = lambda x, y, z, n: .3 * math.exp(-y / 9.); x0, x1, z0, z1 = -1758.8, -1716.8, 172.8, 203.2; Y = 8.4; F = 3.25; top = Y + 5 * F
    for d, n in (('n', 12), ('w', 9)):
        w = b.side(x0, z0, x1, z1, d); L = w.L; g = n // 3; rows(w, [(0, 4.8, g, 7.6, .4, 3.7, 0, 4, 2, dict(room=3, lit=.6, mat=S)), (4.8, Y, n, 1.7, .8, 2.2, 0, 1, 2, dict(mat=S))], S, base=W0)
        rows(w, [(Y + j * F, Y + (j + 1) * F, n, 1.45, .75, 2.05, 0, 1, 2) for j in range(4)] + [(Y + 4 * F, Y + 5 * F, n, 1.45, .75, 2.2, 1, 1, 2)], K, base=W0); w.face(0, L, top, 28.9, 0, S)
        for y, h, o in ((4.9, .35, .25), (Y, .5, .4), (Y + 4 * F, .3, .2)): w.box(0, L, y - h, y, 0, o, S)
        for i in range(g + 1): u = min(max(i * L / g, .5), L - .5); w.box(u - .5, u + .5, 0, 4.6, 0, .3, S); w.box(u - .45, u + .45, Y, top, 0, .22, K, bottom=False)
        w.dentils(0, L, 27.1, 27.9, 0, 1.0, 1.3, .35, S)
    b.moulding([(x0, z1), (x0, z0), (x1, z0)], 27.4, [(0, 0), (.3, .1), (.4, .5), (1.5, .6), (1.7, 1.2), (1.7, 1.5), (0, 1.55)], S, closed=False)
    U = [(x0, z0), (x1, z0), (x1, z1), (-1730.8, z1), (-1730.8, 189.), (-1741.8, 189.), (-1741.8, z1), (x0, z1)]
    for w in b.walls(U):
        o = w.p(w.L / 2, 0)
        if abs(o[0] - x0) > .1 and abs(o[2] - z0) > .1: w.face(0, w.L, 0, Y - F, 0, K); w.face(0, w.L, Y - F, 27.9, 0, K, Pat(3.4, F, 1., 2.4, .8, 2.8, .25, 0, 1, 2, **W0), None, 7)
    b.top(U, 27.4, 'roofwhite'); b.parapet(U, 27.4, .5, .4, S); b.extrude(rect(-1732, 180, -1718.4, 197), 27.4, 30.5, K, 'roofwhite'); b.box(-1726, 27.4, 180, 6, 5, 4, 'machine'); b.extrude(rect(-1741.8, 189, -1730.8, z1), 0, 6.2, K, 'roof')

mat('contbrick', (.142, .146, .143), .92, 'none', 2.6, course=.105, block=.34, joint=.018, js=.5, grime=.4, alt=(.212, .216, .21), var=.8); mat('contstone', (.190, .191, .185), .85, 'concrete', 2.6, course=.85, block=1.7, joint=.04, js=.55, grime=.5); mat('awning', (.13, .010, .013), .8, 'none', 4.)
def monaco(b):
    """Continental Bank, 1924: a grey thirteen-storey slab on a tall arcaded banking hall."""
    K, S = 'contbrick', 'contstone'; b.m = K; b.small = .5; b.floodf = lambda x, y, z, n: .6 * math.exp(-max(y - 8, 0) / 5.) + .04; x0, x1, z0, z1 = -1849.3, -1798.7, -68.8, -54.4; Y = 13.8; F = 3.72; t = Y + 9 * F
    def face(w, n):
        L = w.L; c = L / n; w.holes(0, L, 0, 9., [Hole((i + .5) * c, .5, 2.5, 6.9, 1, .6, Pat(1, 1, px=2, py=4, **{**W0, 'room': 3, 'lit': .85, 'cool': 0.}), trim=(.45, .1), mat=S, seg=8) for i in range(n)], S)
        rows(w, [(9., 13.0, n, 1.75, .9, 2.3, 0, 2, 2, dict(mat=S)), (13.0, Y, 0, S)], S, base=W0); rows(w, [(Y + j * F, Y + (j + 1) * F, n, 1.75, .8, 2.15, 0, 2, 2) for j in range(9)], K, base=W0); rows(w, [(t, t + .8, 0, S), (t + .8, t + 4.3, n, 1.6, .7, 2.6, 0, 2, 2), (t + 4.3, t + 8., n, 1.6, .3, 2.7, 0, 2, 2), (t + 8., 59.2, 0, S)], K, base=W0)
        for y, h, o in ((9., .5, .3), (12.9, .4, .3), (13.9, .35, .45), (t + .8, .7, .3)): w.box(0, L, y - h, y, 0, o, S)
        if not b.lod:
            for i in range(n):
                u = (i + .5) * c; w.box(u - 1.05, u + 1.05, 12.9, 13.6, 0, .02, 'bosdark'); [w.box(u - .88 + .44 * t - .1, u - .88 + .44 * t + .1, 12.9, 13.55, 0, .16, S) for t in range(5)]; [w.boss(u + c / 2 + d, 13.22, .34, .3, 0, .18, S, 5, d) for d in (-.42, 0, .42)] if i < n - 1 else None; [w.box(u + g_ * 1.05 - .17, u + g_ * 1.05 + .17, Y + .1, Y + 3.0, 0, .08, S) for g_ in (-1, 1)]; w.box(u - 1.3, u + 1.3, Y + 2.95, Y + 3.4, 0, .1, S); w.box(u - .16, u + .16, Y + 2.9, Y + 3.55, 0, .16, S); w.box(u - .95, u + .95, t + 4.1, t + 4.9, 0, .06, 'dark')
                for k in range(5): a, e = math.pi * k / 5, math.pi * (k + 1) / 5; w.quad([(u + 1.35 * math.cos(a), 6.15 + 1.35 * math.sin(a), .12), (u + 1.35 * math.cos(e), 6.15 + 1.35 * math.sin(e), .12), (u + 1.25 * math.cos(e), 5.75 + .35 * math.sin(e), 1.0), (u + 1.25 * math.cos(a), 5.75 + .35 * math.sin(a), 1.0)], None, 'awning')
        w.dentils(0, L, 57.75, 58.1, 0, .45, .42, .5, S); m = int(L / 1.55); [w.boss((k + .5) * L / m, 56.9, .55, .3, 0, .12, S, 6) for k in range(m)]; [w.boss((k + .5) * L / m, t + .45, .5, .25, .3, .4, S, 4) for k in range(m)]
    face(b.side(x0, z0, x1, z1, 'e'), 3); face(b.side(x0, z0, x1, z1, 'n'), 12); P = [(x0, z0), (x1, z0), (x1, z1), (-1834.3, z1), (-1834.4, -47.), (x0, -47.1)]
    for w in b.walls(P):
        o = w.p(w.L / 2, 0)
        if abs(o[0] - x1) > .1 and abs(o[2] - z0) > .1: w.face(0, w.L, 0, 9., 0, K); w.face(0, w.L, 9., 57.4, 0, K, Pat(4.2, 3.72, 1.25, 2.95, .8, 2.9, .3, 0, 2, 2, **W0), None, 13); w.face(0, w.L, 57.4, 59.2, 0, K)
    e = [i for i, w in enumerate(b.walls(P)) if abs(w.p(1, 0)[0] - x1) < .1 or abs(w.p(1, 0)[2] - z0) < .1]; b.moulding(P, 57.9, [(0, 0), (.3, .1), (.4, .4), (.95, .5), (1.05, 1.1), (0, 1.3)], S, edges=e); b.top(P, 58.6, 'roof'); b.parapet(P, 58.6, .7, .4, S)
    if not b.lod:
        for d in 'en': w = b.side(x0, z0, x1, z1, d); m = round(w.L / 1.45); [(w.poly([(u - .3, 59.1), (u + .3, 59.1), (u + .3, 59.5), (u, 59.9), (u - .3, 59.5)], .98, S), w.edge([(u - .3, 59.1), (u + .3, 59.1), (u + .3, 59.5), (u, 59.9), (u - .3, 59.5)], .7, .98, S)) for u in ((k + .5) * w.L / m for k in range(m))]
    b.extrude(rect(-1832.5, -63, -1813.5, -56), 58.6, 64.7, K, 'roof', Pat(3.2, 6.1, 1, 2.2, 1.5, 3.8, .2, 0, 1, 2, **W0), 1); b.extrude(rect(-1845, -61, -1838, -55), 58.6, 63., K, 'roof')
    w2 = [(-1866.2, -69.), (x0, -68.9), (x0, -38.6), (-1866.3, -38.6)]; b.extrude(w2, 0, 14., S, 'roof', Pat(4.2, 14., .9, 3.3, .5, 8., .4, 1, 2, 4, **{**W0, 'lit': .4}), 1); b.moulding(w2, 13.6, [(0, 0), (.4, .2), (.45, .8), (0, .9)], S)

mat('clift', (.285, .272, .25), .5, 'none', 2.4, course=.52, block=7., joint=.045, js=.75, grime=.4); mat('cliftplain', (.30, .287, .264), .5, 'none', 2.4, course=.7, block=1.2, joint=.012, js=.3, grime=.35); mat('cliftbrick', (.19, .115, .08), .9, 'brick', 2.2, grime=.5); mat('cliftshop', (.275, .262, .24), .6, 'plaster', 2.4, course=.5, block=9., joint=.055, js=.06, grime=.35); mat('cliftsepia', (.33, .245, .15), .6, 'plaster', 5., grime=.35); mat('cliftsepia2', (.12, .078, .045), .6, 'plaster', 3., grime=.4); mat('cliftred', (.30, .018, .022), .55, 'none', 2.)
def clift(b):
    """1920: grooved grey terracotta, pedimented corner bays with balconies, a round corner shaft."""
    C, K = 'clift', 'cliftbrick'; b.m = C; b.small = .5; b.floodf = lambda x, y, z, n: .3 * math.exp(-y / 10.); x0, x1, z0, z1 = -1849.3, -1798., 108.6, 132.9; Y = 5.; F = 3.76; H = 32.9; g = dict(frame=(.27, .255, .23), fw=.1, glass=(.34, .55, .55), mirror=.2)
    def face(w, n, pav=(5.4, 5.4)):
        L = w.L; a, e = pav[0], L - pav[1]; m = round(L / 6.2); rows(w, [(0, Y, m, 5., .5, 3.6, 0, 3, 1, dict(room=3, lit=.45, mat='cliftshop'))], C, base=W0); w.box(0, L, Y - .75, Y, 0, .15, 'bronze')
        for u0, u1, k, pv in ((0, a, 1, 1), (a, e, n, 0), (e, L, 1, 1)):
            if u1 - u0 < 1: continue
            rows(w, [(Y, Y + F, k, 2.6, .7, 2.2, 0, 2, 1), *[(Y + j * F, Y + (j + 1) * F, k * (2 if pv else 1), 1.25 if pv else 2.6, .75, 2.2, 0, 1 if pv else 2, 2) for j in range(1, 6)], (Y + 6 * F, Y + 7 * F, k, 1.3 if pv else 2.6, .7, 2.3, 0, 1 if pv else 2, 2)], C, u0, u1, base={**W0, **g}); w.face(u0, u1, Y + 7 * F, H, 0, C)
            if not b.lod and not pv:
                for i in range(n + 1): u = u0 + i * (u1 - u0) / n; w.box(u - .3, u + .3, Y + 2 * F, Y + 7 * F, 0, .14, C, bottom=False)
            if pv and u1 - u0 > 4:
                c = (u0 + u1) / 2; w.box(c - 2., c + 2., Y + 6 * F - .15, Y + 6 * F + .15, 0, 1.15, C, always=True); w.box(c - 1.95, c + 1.95, Y + 6 * F + .15, Y + 6 * F + .95, .85, 1.1, 'cliftplain', always=True); [w.box(c + g_ * 1.9 - .06, c + g_ * 1.9 + .06, Y + 6 * F + .15, Y + 6 * F + .95, 0, .95, 'cliftplain') for g_ in (-1, 1)]; [w.disc(c - 1.5 + .6 * t, Y + 6 * F + .55, .11, 1.1, 1.105, 'bosdark', 6) for t in range(6)]
                for s in (-1, 1): w.box(c + s * 1.5 - .2, c + s * 1.5 + .2, Y + 6 * F - 1.0, Y + 6 * F - .15, 0, .9, C); w.box(c + s * 1.6 - .3, c + s * 1.6 + .3, Y + 6 * F + .2, Y + 7 * F, 0, .5, C)
                w.gable(c - 2.3, c + 2.3, H, 1.25, 1.4, C); [w.quad([(c + s * 2.3, H, 1.4), (c, H + 1.25, 1.4), (c, H + 1.25, -.6), (c + s * 2.3, H, -.6)], None, C) for s in (-1, 1)]; w.box(c - 2.4, c + 2.4, H, H + .9, -1.2, .2, C, always=True)
        for y, h, o in ((Y + F, .35, .25), (Y + 2 * F, .35, .3)): w.box(0, L, y - h, y, 0, o, C)
        n2 = int(L / .95)
        if not b.lod: m = round(L / .92); [w.prism((k + .5) * L / m, .42, [(0, H - 1.55), (.4, H - 1.5), (.72, H - 1.2), (1.2, H - 1.08), (1.2, H - .72), (0, H - .72)], 'cliftplain') for k in range(m)]; w.dentils(0, L, H - 1.75, H - 1.55, 0, .3, .3, .55, 'cliftplain'); w.face(0, L, H - 1.5, H - .75, .015, 'bosdark')
    face(b.side(x0, z0, x1, z1, 'e'), 3); s = b.side(x0, z0, x1, z1, 's'); face(s, 10)
    # ground floor: plain sepia fields behind the glass, the bank's red canopy edge at the corner, the round black canopy at the north entrance
    e = b.side(x0, z0, x1, z1, 'e')
    for w, us in ((e, [e.L / 4 * (k + .5) for k in range(3)]), (s, [s.L - s.L / 8 * (k + .5) for k in range(1, 4)])):
        for i, u in enumerate(us):
            w.face(u - 2.3, u + 2.3, .7, 3.5, .03, 'cliftsepia')
            if not b.lod: q = [1.5, 2.2, 1.8, 2.6, 1.9, 2.3, 1.6]; q = q[i:] + q[:i]; w.poly([(u - 2.3, .7), (u + 2.3, .7)] + [p for k in range(6, -1, -1) for p in ((u - 2.3 + 4.6 * (k + 1) / 7, q[k]), (u - 2.3 + 4.6 * k / 7, q[k]))], .04, 'cliftsepia2'); [w.box(u + d - .04, u + d + .04, .5, 3.6, .03, .1, 'bosdark') for d in (-.8, .8)]
    e.box(-1.1, 5.4, 3.75, 4.2, 0, 1.1, 'cliftred', always=True); s.box(s.L - 5.4, s.L, 3.75, 4.2, 0, 1.1, 'cliftred', always=True); e.prism(e.L - 3., 2.8, [(0, 3.2), (1.5, 3.2), (1.45, 3.6), (1.1, 4.05), (.6, 4.3), (0, 4.4)], 'bosdark', always=True)
    if not b.lod: e.text('BANK OF AMERICA', 2.6, 3.86, .2, 1.1, 1.12, 'white', 'Arial', 'bold', simp=.06)
    b.moulding([(x1, z0), (x1, z1), (x0, z1)], H - 1.5, [(0, 0), (.35, .2), (.4, .6), (1.35, .75), (1.5, 1.35), (0, 1.5)], C, closed=False); b.lathe(x1 - .55, z1 - .55, [(.85, Y), (.85, H - 1.4)], C, 12); q = 1.6; A = cw([(x1 - 6.4, z1 - 6.4), (x1 - .1, z1 - 6.4), *[(x1 - .1 - q + q * math.cos(t * math.pi / 12), z1 - .1 - q + q * math.sin(t * math.pi / 12)) for t in range(7)], (x1 - 6.4, z1 - .1)]); b.extrude(A, H - .1, H + 2.1, 'cliftplain', 'roof'); b.moulding(A, H + 1.9, [(0, 0), (.14, .06), (.14, .25), (0, .3)], 'cliftplain'); [b.extrude(P_, H - .1, H + 1.5, 'cliftplain', 'roof') for P_ in (rect(x1 - 3, z0 + .1, x1 - .1, z0 + 5.8), rect(x0 + .1, z1 - 3, x0 + 5.8, z1 - .1))]
    U = [(x0, z0), (-1836.2, z0), (-1836.2, 118.), (-1813.1, 118.), (-1813.1, z0), (x1, z0), (x1, z1), (x0, z1)]
    for w in b.walls(U):
        o = w.p(w.L / 2, 0)
        if abs(o[0] - x1) > .1 and abs(o[2] - z1) > .1: w.face(0, w.L, 0, Y, 0, K); w.face(0, w.L, Y, Y + 7 * F, 0, K, Pat(3.6, F, 1.1, 2.5, .8, 2.9, .3, 0, 1, 2, **W0), None, 7); w.face(0, w.L, Y + 7 * F, H, 0, K)
    b.top(U, 32., 'roofwhite'); b.parapet(U, 32., .9, .4, C); b.extrude(rect(-1836.2, z0, -1813.1, 118), 0, 13.3, K, 'roof'); b.extrude(rect(-1845.5, 118.5, -1804, 126.3), 32., 35.5, C, 'roofwhite'); b.extrude(rect(-1834, 118.6, -1816.5, 126), 35.5, 42.8, C, 'roofwhite'); b.box(-1824, 42.8, 121.5, 4.5, 4, 4.5, C)

LANDMARKS = [
    dict(id='boston', name='Boston Building', at=(-1735., 287.), ground=1301.4, fn=boston, flood=(1., .8, .55), refs=[(-1762, 287, 1301.4)], outline=rect(-1757, 276, -1714, 298)),
    dict(id='newhouse', name='Newhouse Building', at=(-1735., 331.), ground=1300.9, fn=newhouse, flood=(1., .8, .55), refs=[(-1763, 331, 1300.9)], outline=rect(-1758, 320, -1713, 343)),
    dict(id='kearns', name='Kearns Building', at=(-1822., -220.), ground=1312.0, fn=kearns, flood=(1., .85, .62), refs=[(-1795, -220, 1312.)], outline=rect(-1845, -235, -1800, -206)),
    dict(id='judge', name='Judge Building', at=(-1738., 190.), ground=1304.1, fn=judge, flood=(1., .8, .55), refs=[(-1762, 190, 1304.1)], outline=rect(-1757, 174, -1719, 202)),
    dict(id='clift', name='Clift Building', at=(-1824., 121.), ground=1304.9, fn=clift, flood=(1., .85, .65), refs=[(-1795, 121, 1304.9)], outline=rect(-1848, 110, -1800, 131)),
]
