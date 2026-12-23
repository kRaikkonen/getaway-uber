# Gaps in and near downtown: American Towers, 205 East 200 South, Liberty Citywalk, 102 Tower, Karve on Broadway (the block with the NOW LEASING board) and Wasatch Touring.
# Heights and outlines: 2023 lidar with OpenStreetMap. Looks: films watched in the player only, named at each building.
# American Towers after Wikimedia Commons, looked at, nothing saved: "American Tower South, SLC, UT, NW view 2024-09-01.jpg" and "American Tower North, SLC, UT, west view 2024-09-01.jpg" (Xnatedawgx, CC BY-SA 4.0),
# "Clift Building (2).jpg" (Tamanoeconomico, CC BY-SA 4.0), "Slc american towers.jpg" (Ricardo630, CC BY-SA 3.0), "50w broadway slc.jpg" (Ricardo630, CC BY-SA 4.0),
# "Rio Grande, Salt Lake City, UT, USA - panoramio (2).jpg" (halfuur, CC BY 3.0) and "Downtown Salt Lake City.jpg" (Staplegunther, CC BY-SA 3.0).
# Faces nobody has seen are plain walls on purpose; each building names them. Wall paintings are calm fields in the seen tones, never the picture. Y is metres above 1291 m.
from downtown_cross import *
del LANDMARKS
def strip(b, O, I, y0, y1, m, pat=None, px=1.6):
    """Slanting glass between the outer foot line O and the inner top line I."""
    for (a, c), (d, e) in zip(zip(O, O[1:]), zip(I, I[1:])):
        L = math.dist(a, c); l = L or 1; nx, nz = (c[1] - a[1]) / l, -(c[0] - a[0]) / l; mx, mz = (d[0] + e[0] - a[0] - c[0]) / 2, (d[1] + e[1] - a[1] - c[1]) / 2; s = -1 if nx * mx + nz * mz > 0 else 1; nx *= s; nz *= s; run = abs(nx * mx + nz * mz); h = math.hypot(run, y1 - y0); N = (nx * (y1 - y0) / h, run / h, nz * (y1 - y0) / h)
        n = max(1, round(L / px)); b.quad([(a[0], y0, a[1]), (c[0], y0, c[1]), (e[0], y1, e[1]), (d[0], y1, d[1])], N, m, like(pat, L / n, h / 2) if pat else None, [(0, 0), (L, 0), (L, h), (0, h)])
def vtext(w, txt, u, v, h, o, d, m, side, fit, font='Arial', weight='bold'):
    """Letters that run up the wall."""
    if w.s.lod: return
    S = shapes_(txt, font, weight, .04); X = [x for s in S for x, _ in s[0]]; sx = fit / h / (max(X) - min(X)); g = lambda r: [(u - y * h, v + (x - min(X)) * h * sx) for x, y in r]; ccw = lambda r: r if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(r, r[1:] + r[:1])) > 0 else r[::-1]
    for s in S: q = [ccw(g(r)) for r in s]; w.poly(q[0], o + d, m, q[1:]); w.edge(q[0], o, o + d, side)
# ---------------------------------------------------------------- American Towers, 44 and 48 West 300 South (ways 537033364, 35967007, 35966971, 1586858746): two cream concrete towers that mirror each other, 23 bands of dark glass, a dark metal crown over the east half; between them the podium with slanting glass to the plaza.
# Seen: all sides of both towers in the photographs, 300 South in film IsA4qHy9Gss 2949 to 2956 s. Not seen: the podium's east side, the foot of the north tower on the north and east: plain. Estimates: the rhythm of the lowest openings on the east side.
en('y1c', '#8f897b', .8, 'concrete', 3., course=2.88, block=4.6, joint=.03, js=.35, grime=.3); en('y1k', '#1a1b1d', .7); en('y1b', '#20262b', .5, 'metal', 2., course=30., block=.6, joint=.03, js=.4, grime=.1); en('y1w', '#a09b8e', .8, 'concrete', 3., grime=.25); en('y1r', '#65281e', .7); en('y1o', '#43271d', .8); en('y1f', '#3a231c', .7)
def american(b):
    C, K, D, W = 'eny1c', 'eny1k', 'eny1b', 'eny1w'; b.m = C; b.small = .6; b.floodf = lambda x, y, z, n: .25 * math.exp(-(y - 15.) / 8.); p, y0 = 2.88, 24.35; N = 23; T = 91.4; low = 11.6; near = not b.lod
    k = dict(glass=(.20, .20, .205), mirror=.22, frame=(.05, .048, .045), fw=.055, lit=.25, cool=.2, blinds=.5, room=1); band = Pat(1.55, p, .0, 1.55, .72, 2.36, .16, 0, 1, 1, **k); G_ = like(G1(1.6, 1.8, 1, 1, (.05, .05, .055), lit=.12, glass=(.12, .13, .14), mirror=.34), 1.6, 1.8)
    ST = [(-1905.5, 131.9), (-1905.5, 109.8), (-1871.6, 99.2), (-1858.8, 99.1), (-1858.8, 132.)]; NT = [(-1909.2, 67.9), (-1909.2, 45.5), (-1862.3, 45.5), (-1862.5, 78.1), (-1874.9, 78.1)]
    # u of the bands on every wall, seen from outside from the left
    US = [(2.9, 19.4), (.5, 34.3), (8.4, 12.3), (.9, 31.8), (1.1, 39.7)]; UN = [(3., 19.4), (7.2, 45.8), (.9, 31.6), (.5, 4.2), (1.2, 35.2)]
    for P, U, cr, op, lift, wedge in ((ST, US, (-1874.4, 100.9, -1859.3, 131.3), (122., 131.3), (-1874.2, 110.5, -1864.6, 126.5), 113.), (NT, UN, (-1877.2, 46., -1862.8, 77.3), (69., 77.3), (-1876., 52., -1867.6, 68.5), 61.)):
        for w, (a, c) in zip(ringw(b, P), U):
            L = w.L; F(w, C, y0, T); w.face(a, c, y0, y0 + N * p, .015, C, band, max(1, round((c - a) / 1.55)), N)
        b.top(P, 90.4, 'roofwhite'); near and b.parapet(P, 90.4, 1., .35, C); x0, z0, x1, z1 = cr; zo0, zo1 = op
        # the crown: a set-back storey of dark glass, a metal eave and hipped roof; its south third is an open frame over slanting glass
        body(b, (x0 + .6, z0 + .6, x1 - .6, zo0), 90.4, 94.4, K)
        for d in 'nesw': X = b.side(x0 + .6, z0 + .6, x1 - .6, zo0, d); glz(X, .1, X.L - .1, 91.2, 94.2, .02, round(X.L / 1.6), 1, (.13, .14, .15), (.05, .05, .055), lit=.35, mirror=.3)
        slabq(b, cr, 94.4, 95.5, D); b.frustum(rect(x0, z0, x1, zo0 + .4), 95.5, rect(x0 + 3., z0 + 3., x1 - 3., zo0 - 2.6), 97.6, D, D); body(b, lift, 95.5, 100.9, W); b.top(rect(*lift), 100.9, 'roofwhite')
        if near:
            for x in (x0 + .3, (x0 + x1) / 2, x1 - .3): b.box(x, 90.4, zo1 - .35, .5, 4., .5, D)
            strip(b, [(x1 - .9, zo0), (x1 - .9, zo1 - .6)], [(x1 - 5.2, zo0), (x1 - 5.2, zo1 - .6)], 91.4, 94.4, 'dark', G_); X = b.wall((x1 - 1.6, wedge + 4.4), (x1 - 1.6, wedge)); b.frustum(rect(x1 - 6.5, wedge, x1 - .8, wedge + 4.4), 95.5, rect(x1 - 4., wedge + 2., x1 - .8, wedge + 2.4), 99.4, D, D)
    # the foot of the south tower: two rows of deep openings over the shops; on the east large openings of the car deck
    w = ringw(b, ST); s, e, we = w[4], w[3], w[0]; q = 36.8 / 12; pn = lambda a, h: like(G1(a, h, 2, 1, (.06, .06, .065), lit=.4, glass=(.12, .13, .14)), a, h)
    s.holes(0, s.L, low, y0, [Hole(1.4 + q * (i + .5), y, q - .85, h, 0, d, pn(q - .85, h), C) for i in range(12) for y, h, d in ((17.7, 2.3, 1.1), (21.1, 2.3, 1.1), (13.6, 3., .7))], C) if near else (F(s, C, low, y0), [s.face(1.4, 38.2, y, y + h, .02, 'dark', G1(q, h, 1, 1, lin('#8f897b'), fw=.4, lit=.3, glass=(.12, .13, .14)), 12, 1) for y, h in ((17.7, 2.3), (21.1, 2.3), (13.6, 3.))])
    e.holes(0, e.L, low, y0, [Hole(5.1 + 8.2 * i, y, 6.8, h, 0, 1.6, None, C, None, None, K) for i in range(3) for y, h in ((17.1, 2.4), (20.9, 2.4), (13.9, 2.3))], C) if near else (F(e, C, low, y0), [e.face(1.7 + 8.2 * i, 8.5 + 8.2 * i, y, y + 2.4, .02, K) for i in range(3) for y in (17.1, 20.9, 13.9)])
    s.box(25.6, 32.6, 16., 17., 0, 1.5, K, always=True); s.box(33.4, 37.6, 16.1, 17.2, .02, .2, 'eny1f'); vtext(s, 'AMERICAN TOWERS', 43.1, 23.2, 1.05, .12, .22, 'eny1r', K, 14.6); s.box(0, s.L, y0 - .75, y0 - .1, 0, .12, C)
    F(we, C, low, y0); near and [we.face(a, c, y, y + 2.2, .02, K) for a, c in ((3.6, 8.2), (9.6, 14.2), (15.4, 19.)) for y in (17.6, 21.)]
    w = ringw(b, NT); [F(x, C, low, y0) for x in w]; X = w[0]; b.lod or (glz(X, .4, 8.4, 17., 20.2, .02, 5, 1, SH6, DK, lit=.5), X.face(10.2, 17., 20.2, 22.7, .02, K), X.face(18.2, 20.2, 20.6, 21.9, .02, K)); b.lod or wing(X, -.6, 9.2, 20.3, 23., 2.8, 'eny1o'); b.lod or X.poly(ell(5.4, 20.9, 1., .42, 14), 2.84, W)
    # the podium: black shop glass, a cream fascia, slanting glass and a white cap; the curved cheek with the round window at the south, a plain disc at the north
    O = [(-1909.1, 72.2), (-1893.6, 77.2), (-1893.7, 101.1), (-1905.5, 104.9)]; I = [(-1909.2, 67.95), (-1890.1, 73.6), (-1890.1, 105.), (-1905.5, 109.8)]
    for a, c in zip(O[1:], O): x = b.wall(a, c); L = x.L; x.face(0, L, low, 20.6, 0, C); glz(x, .5, L - .5, 16.7, 19.1, .02, max(3, round(L / 1.7)), 1, SH6, DK, lit=.5); x.box(0, L, 19.2, 20.65, 0, .3, W, always=True); b.lod or [x.box(u - .25, u + .25, low, 19.2, 0, .3, W, bottom=False) for u in (.25, L / 3, 2 * L / 3, L - .25)]; L > 20 and ftext(x, 'AMERICAN TOWERS COMMERCIAL OFFICES', L * .36, 19.7, .42, .33, K, 'Arial', 'bold', .04) if not b.lod else None
    strip(b, O, I, 20.65, 24.4, 'dark', G_); b.top([(-1890.1, 73.6), (-1874.9, 78.1), (-1858.9, 78.1), (-1858.8, 99.1), (-1871.6, 99.2), (-1890.1, 105.)], 24.8, 'roofwhite'); x = b.wall((-1890.1, 105.), (-1890.1, 73.6)); x.box(0, x.L, 24.3, 25.1, -.4, .3, 'enx1w', always=True)
    n = 7 if near else 3; x = b.wall((-1905.52, 109.8), (-1905.52, 104.9)); cv = lambda flip: [(u if not flip else x.L - u, y) for u, y in [(0, low), (4.9, low), (4.9, 26.6)] + [(4.9 * (1 - t), 26.6 - 6. * (1 - (1 - t) ** 2.4)) for t in [(i + 1) / n for i in range(n)]]]
    R = cv(False); x.poly(R, 0, W) if b.lod else (x.poly(R, 0, W, [ell(3., 18., .95, 1.3, 12)]), x.edge(ell(3., 18., .95, 1.3, 12), -.4, 0, W, True), x.poly(ell(3., 18., .95, 1.3, 12), -.4, 'dark', pat=G1(1., 1.3, 1, 1, DK, glass=(.2, .24, .28)), uv0=(2.05, 16.7)))
    x = b.wall((-1909.22, 72.2), (-1909.22, 67.9)); R = [(x.L - u * x.L / 4.9, y) for u, y in cv(False)][::-1]; x.poly(R, 0, W); b.lod or x.poly(ell(1.7, 18.9, 1.1, 1.1, 14), .05, C)
    F(b.wall((-1858.85, 78.1), (-1858.85, 99.1)), C, low, 25.2); q = (-1869.3, 37.6, -1858.9, 45.5); clad(b, q, low, 22.9, C, 22.6, 'new'); F(b.wall((-1858.9, 45.5), (-1858.9, 78.1)), C, low, 22.9); b.top(rect(-1862.5, 45.5, -1858.9, 78.1), 22.9, 'roofwhite')
SH6 = (.10, .11, .12)
# ---------------------------------------------------------------- 205 East 200 South (way 595951707): a closed white panel wall over a ground floor set back between piers, above it three white bands with dark strips, a closed tower at the north-west corner.
# Seen: south and west in films xEuxbuI0ZPc 560 to 611 s, IsA4qHy9Gss 2786 to 2799 s and wuWGuacOEuI 154 to 160 s. Not seen: north and east, plain. Estimates: where the window strips stop inside the gaps.
en('y2w', '#a8a59c', .75, 'plaster', 3., grime=.2); en('y2s', '#8f8c85', .8, 'plaster', 3., grime=.3); en('y2j', '#4c4b48', .8); en('y2g', '#7d7a73', .85, 'concrete', 3., grime=.35)
def white205(b):
    b.m = W = 'eny2w'; S = 'eny2s'; J = 'eny2j'; K = 'enx1k'; b.small = .5; low, g = 14.1, 16.1; x0, x1, z0, z1 = -1276.5, -1175.65, -156.8, -109.5; near = not b.lod; f0, T1, T = 21.2, 32.6, 48.; NG = (.11, .12, .125)
    # the lower box: panels hang 2.3 m over the footway
    s, w = b.wall((x1, z1), (x0, z1)), b.wall((x0, z1), (x0, -148.4)); n_, e = b.wall((x0, z0), (x1, z0)), b.wall((x1, z0), (x1, z1)); F(n_, W, low, T); F(e, W, low, T1); e.face(e.L - 8.1, e.L, T1, T, 0, W); b.top(rect(x0, -148.4, -1269.2, z1), 32.2, 'roofwhite'); b.top(rect(-1183.5, -148.8, x1, z1), 32.2, 'roofwhite')
    for X in (s, w):
        L = X.L; X.face(0, L, f0, T1, 0, W); near and X.box(0, L, T1 - .12, T1 + .02, 0, .07, J); near and X.box(0, L, T1 - .62, T1 - .56, 0, .03, J); X.box(0, L, f0 - .75, f0, 0, .28, W, always=True); X.face(0, L, low, f0 - .7, 0 if b.lod else -2.3, S); soffit(X, 0, L, f0 - .75, -2.3, W); m = round(L / 6.72); q = L / m
        for j in range(1, m) if near else (): [X.face(q * j + d, q * j + d + .05, f0, T1 - .62, .012, J) for d in (-.17, .12)]
        for j in range(m) if near else (): X.face(q * (j + .5) - .02, q * (j + .5) + .02, f0, T1 - .62, .012, S)
        for j in range(0, m, 2): a = q * j + 1.; o = .02 if b.lod else -2.28; X.face(a, a + q * 1.15, g + .2, f0 - 1.6, o, 'eny2g'); glz(X, a + .5, a + 4.7, g + 2., g + 3.3, o + .02, 5, 1, NG, (.35, .35, .34), lit=.4)
        near and [X.box(q * j - .45, q * j + .45, low, f0 - .75, -2.3, -.5, W, bottom=False, top=0) for j in range(0, m, 2) if j]
    # the bands: gap and band in turn, the gaps set back
    P = [(-1269.2, z1), (-1269.2, -143.3), (x0, -148.4), (x0, z0), (x1, z0), (x1, -148.8), (-1183., -142.9), (-1183.5, z1)]; b.top(P, 47.7, 'roofwhite'); near and b.parapet(P, 47.7, .3, .4, W)
    F(b.wall((x0, -148.4), (x0, z0)), W, low, T + .3); F(b.wall((-1269.2, -143.3), (x0, -148.4)), W, T1 - .5, T + .3); F(b.wall((x1, -148.8), (-1183., -142.9)), W, T1 - .5, T); bands = ((34.4, 37.3), (39.5, 42.4), (44.7, T))
    near and [b.wall((x0, -148.4), (x0, z0)).face(3.4, 4.4, y, y + .7, .02, J) for y in (24.4, 28.2, 32., 35.8, 39.6, 43.4)]
    for X, st in ((b.wall((-1183.5, z1), (-1269.2, z1)), (((6., 11.), (30., 34.5), (52., 70.), (72.6, 81.)), ((14., 46.), (50., 57.), (62., 83.)), ((3., 52.), (56., 83.)))), (b.wall((-1269.2, z1), (-1269.2, -143.3)), (((13., 18.),), ((6., 31.),), ((8., 31.),))), (b.wall((-1183., -142.9), (-1183.5, z1)), ((), (), ()))):
        L = X.L; prev = T1 - .4
        for (a, c), gs in zip(bands, st):
            X.face(0, L, a, c, 0, W); d = 1.7 if near else 0; X.face(0, L, prev, a, -d, S); soffit(X, 0, L, a, -d, W); near and X.quad([(0, prev, -d), (L, prev, -d), (L, prev, 0), (0, prev, 0)], (0, 1, 0), 'roofwhite')
            for u0, u1 in gs: glz(X, max(.2, u0), min(L - .2, u1), prev + .25, a - .05, -d + .02, round((u1 - u0) / 1.5), 1, NG, (.06, .06, .06), lit=.35)
            prev = c
    near and [b.box(x, 47.7, z, w_, h, d_, m) for x, z, w_, d_, h, m in ((-1226.5, -139., 5., 9., 9.2, S), (-1226., -127., 12., 12., 2.3, S))]
# ---------------------------------------------------------------- Liberty Citywalk Apartments, 280 East 200 South (way 227681183): four storeys, brick below, white boards above, olive bays, hipped corner towers with a frieze and wide eaves.
# Seen: north and east in film wuWGuacOEuI 94 to 116 s (4K), north-west corner and the north end of the west side in xEuxbuI0ZPc 614 to 634 s. Not seen: south and the court, plain. Estimates: the west side beyond its first 25 m repeats what was seen.
en('y3w', '#a3a39f', .8, 'none', 3., course=.2, block=40., joint=.014, js=.35, grime=.2); en('y3f', '#a9a9a4', .8, 'plaster', 3., grime=.2); en('y3o', '#6f6f5f', .85, 'none', 3., course=.2, block=40., joint=.014, js=.4, grime=.25); rc('y3b', '#5f4031', '#54382b', .35, .3); en('y3r', '#35353a', .9, 'none', 3., course=.25, block=.35, joint=.015, js=.4, grime=.3); en('y3k', '#1b1c1f', .7); en('y3s', '#54534f', .85, 'plaster', 3., grime=.3)
def citywalk(b):
    W, V, O, B, R, K, S = 'eny3w', 'eny3f', 'eny3o', 'eny3b', 'eny3r', 'eny3k', 'eny3s'; b.m = W; b.small = .5; near = not b.lod; low, g = 13., 15.4; f = (19.1, 22.55, 26.); E = 30.6; WF = (.62, .62, .60); GL = (.30, .34, .34)
    def win(X, u, y, w, h, n=1, m=2, o=.03, gl=GL): near and X.face(u - w / 2, u + w / 2, y, y + h, o, 'dark', G1(w / n, h / m, 1, 1, WF, lit=.4, blinds=.4, glass=gl, fw=.09), n, m)
    def rail(X, a, c, y, o0, o1):
        if b.lod: return
        X.box(a, c, y - .16, y, o0, o1, V); [X.box(a, c, y + v, y + v + .05, o1 - .06, o1 - .01, K, sides=False) for v in (.12, .98)]; n = max(3, round((c - a) / .22)); [X.face(a + (c - a) * i / n, a + (c - a) * i / n + .03, y + .12, y + 1., o1 - .02, K) for i in range(n + 1)]
    def front(X, secs, top=E, brick=None):
        """Sections from the left: tower, bay, stack (of balconies), doors (with small balconies), wall."""
        L = X.L; hs = [Hole((a + c) / 2, f[k] + .02, c - a - .3, 2.75, 0, 1.3, None, V, None, None, S) for t, a, c in secs if t == 'stack' for k in range(3)] + [Hole((a + c) / 2, g + .1, c - a - .3, 2.7, 0, 1.3, None, B, None, None, S) for t, a, c in secs if t == 'stack']
        if near: X.holes(0, L, f[0], top, [h for h in hs if h.mat == V], W); X.holes(0, L, low, f[0], [h for h in hs if h.mat == B], B)
        else: X.face(0, L, f[0], top, 0, W); X.face(0, L, low, f[0], 0, B); [X.face(a + .15, c - .15, f[0], f[2] + 2.75, .02, S) for t, a, c in secs if t == 'stack']
        for t, a, c in secs:
            u, w = (a + c) / 2, c - a
            if b.lod:
                if t != 'stack': n_ = max(1, round(w / 2.4)); q_ = w / n_; o_ = .5 if t == 'tower' else .03; t == 'bay' and X.box(a, c, f[0] - .3, f[2] + .3, 0, .75, O, always=True, bottom=False); t == 'tower' and (X.box(a, c, f[1], 30., 0, .45, W, always=True, top=0), X.box(a, c, 30., 31.7, 0, .5, O, always=True, top=0, sides=False)); X.face(a, c, f[0], f[2] + 3.45, .78 if t == 'bay' else o_, O if t == 'bay' else W, Pat(q_, 3.45, q_ / 2 - .6, q_ / 2 + .6, .8, 2.5, .1, 0, 1, 1, frame=WF, glass=GL, lit=.4, blinds=.4, fw=.09), n_, 3)
                continue
            if t == 'stack':
                for k in range(3): near and (win(X, u + .25, f[k] + .1, 1.7, 2.2, 2, 1, -1.27, (.12, .13, .14)), rail(X, a + .15, c - .15, f[k] + .02, -.12, .02))
                near and X.box(c - .1, c + .75, f[0] + 1., f[0] + 1.9, 0, .03, S)
            elif t == 'bay':
                X.box(a, c, f[0] - .3, f[2] + .05, 0, .75, O, always=True); X.slope(a - .25, c + .25, f[2] + .05, f[2] + .6, 0, 1., R); [win(X, u, f[k] + .75, w - 1., 1.75, 3, 1, .78) for k in (0, 1)]; [win(X, u + q, f[2] + 1.05, 1.15, 1.7, 1, 2) for q in (-.95, .95)]
                X.box(a - .1, c + .1, E - .3, E + .75, -.3, .1, V); X.box(a - .3, c + .3, E + .75, E + 1., -.3, .32, V); [win(X, u + q, g + .9, 1.15, 1.6, 1, 2) for q in (-.95, .95)]
            elif t == 'tower':
                X.box(a, c, low, f[1], 0, .45, B, bottom=False, always=True); X.box(a, c, f[1], 30., 0, .45, W, always=True, top=0); X.box(a, c, 30., 31.5, 0, .5, O, always=True); near and X.box(a, c, 29.85, 30., 0, .6, V); near and X.poly(ell(u, 30.75, .42, .42, 12), .54, V)
                for k in range(3): [win(X, u + q, f[k] + .8, 1.15, 1.75, 1, 2, .48) for q in (-.8, .8)]
                win(X, u, g + .7, 2.2, 1.9, 2, 1, .48, (.14, .16, .16))
            elif t == 'doors':
                X.face(a, c, low, f[1], .03, B); [(win(X, u, f[k] + .1, 1.9, 2.3, 2, 1, .03, (.14, .15, .16)), rail(X, u - 1.35, u + 1.35, f[k] + .05, 0, .8)) for k in (1, 2)]; win(X, u, f[0] + .8, 1.9, 1.6, 2, 2, .05)
            elif t == 'wall': [win(X, a + w * (i + .5) / max(1, round(w / 2.6)), f[k] + .8, 1.15, 1.75) for i in range(max(1, round(w / 2.6))) for k in range(3)]
    n = b.wall((-1115.2, -70.3), (-1074.5, -70.3)); e = b.wall((-1074.5, -70.3), (-1074.55, -52.8)); w = b.wall((-1115.3, -21.4), (-1115.2, -70.3)); e2 = b.wall((-1074.7, -44.5), (-1074.8, -30.9))
    front(n, [('tower', 0, 6.4), ('doors', 6.9, 13.), ('bay', 13.5, 18.3), ('stack', 18.7, 21.6), ('bay', 22., 26.), ('stack', 26.4, 29.2), ('bay', 29.6, 33.4), ('stack', 33.7, 36.2), ('tower', 36.6, n.L)]); front(e, [('wall', .5, 4.4), ('bay', 5., 10.2), ('tower', 10.9, e.L)]); front(e2, [('wall', .4, 2.4), ('bay', 2.8, 7.), ('tower', 7.6, e2.L)])
    front(w, [('tower', 0, 5.2), ('bay', 5.8, 10.6), ('stack', 11., 13.8), ('bay', 14.2, 18.4), ('stack', 18.8, 21.6), ('doors', 22., 27.4), ('stack', 27.8, 30.6), ('bay', 31., 35.2), ('stack', 35.6, 38.4), ('doors', 38.8, 43.6), ('wall', 44.2, w.L)])
    for q, d in (((-1115.3, -57.4, -1100.7, -21.3), 's'), ((-1100.7, -44.5, -1074.8, -30.9), 's'), ((-1100.7, -44.5, -1092.2, -31.), 'n')): F(b.side(*q, d), W, low, E)
    F(b.wall((-1100.75, -30.9), (-1100.75, -21.3)), W, low, E); F(b.wall((-1093.9, -57.4), (-1093.9, -44.5)), W, low, E); F(b.wall((-1074.6, -52.8), (-1084.2, -52.8)), W, 20., E); F(b.wall((-1084.2, -57.35), (-1093.9, -57.35)), W, 20., E); F(b.wall((-1092.2, -44.5), (-1074.7, -44.5)), W, 20., E); clad(b, (-1084.2, -52.8, -1074.55, -44.5), low, 20.3, B, 20., 'e')
    for q, i, y in (((-1115.8, -70.9, -1074., -57.), 5.2, 33.2), ((-1115.8, -60., -1100.2, -20.8), 5.6, 33.4), ((-1104., -45., -1074.2, -30.4), 5., 32.7)): b.frustum(rect(*q), E, rect(q[0] + i, q[1] + i, q[2] - i, q[3] - i), y, R, R)
    for q in ((-1081.7, -71.5, -1073.3, -63.), (-1116.4, -71.5, -1110.4, -64.4), (-1080.9, -45.6, -1073.6, -38.)): near and slabq(b, q, 31.5, 31.75, V); b.frustum(rect(*q), 31.75, rect(q[0] + 2.6, q[1] + 2.6, q[2] - 2.6, q[3] - 2.6), 33.4, R, R)
    # the black canopy with the name round the corner, shop glass behind it
    for X, a, c in ((n, 0, 18.6), (e, 4.6, e.L)):
        X.box(a, c, 18., 18.95, .4, 1.7, K, always=True, sides=near); glz(X, a + .8, min(c - .6, a + 5.8), g + .3, 17.9, .5 if X is n else .1, 4, 1, (.14, .20, .20), DK, lit=.45); X is n and glz(X, 13.9, 17.9, g + .3, 17.9, .1, 4, 2, (.30, .48, .46), WF, lit=.4)
    b.lod or (ltr(n, 'LIBERTY CITYWALK', 9.6, 18.12, .72, 1.7, .06, V, None, 'DejaVu Serif', 'bold', 1., .03, fit=7.4), ltr(e, 'LIBERTY CITYWALK', 11.4, 18.12, .72, 1.7, .06, V, None, 'DejaVu Serif', 'bold', 1., .03, fit=7.4))
# ---------------------------------------------------------------- 102 Tower, 102 South 200 East (way 595951268): eight storeys, a pale concrete frame with blue mirrored glass, large two-storey fields, flat black canopies over the shops, open concrete frames on the roof.
# Seen: north and west in film IsA4qHy9Gss 1812 to 1826 s. Not seen: east and south, plain. Estimates: the count of bays in the east half of the north side.
en('y4c', '#8d8f8f', .8, 'concrete', 3., course=4.05, block=2.2, joint=.015, js=.25, grime=.25); en('y4d', '#55585b', .7, 'metal', 2., grime=.15); en('y4k', '#1c1e20', .6)
def tower102(b):
    b.m = C = 'eny4c'; D = 'eny4d'; K = 'eny4k'; b.small = .5; low, g = 16.8, 21.; T = 53.6; near = not b.lod; P = [(-1381.9, -309.6), (-1320., -310.4), (-1317.3, -307.9), (-1315.5, -305.7), (-1315.5, -266.7), (-1381.4, -266.7)]
    b.top(P, 53.1, 'roofwhite'); near and b.parapet(P, 53.1, .5, .4, C); W = ringw(b, P); [F(W[i], C, low, T) for i in (3, 4)]; rows = ((g + .1, 25.2, 1), (25.9, 28.7, 1), (30., 36.2, 3), (37.5, 43.9, 3), (45.2, 48., 1), (48.9, 52.4, 1)); beams = ((25.2, 25.9), (28.7, 30.), (36.2, 37.5), (43.9, 45.2), (48., 48.9), (52.4, T))
    n = W[0].L; q = (n - 20.6) / 5; cols_ = {0: [(0, .7)] + [(q * k - .7, q * k + .7) for k in range(1, 5)] + [(n - 20.6, n - 14.6), (n - 14.6, n - 13.2), (n - 5.3, n - 3.9), (n - .9, n)], 1: [(0, .5), (W[1].L - .3, W[1].L)], 2: [(0, .3), (W[2].L - .5, W[2].L)], 5: [(0, .9), (3.9, 5.3), (13.2, 14.6), (22.5, 23.9), (31.8, 33.2), (41.6, W[5].L)]}
    for i, cs in cols_.items():
        X = W[i]; L = X.L; X.face(0, L, low, T, 0, C); blue = BG if i != 5 else (.13, .16, .21)
        for a, c, m in rows: glz(X, .1, L - .1, a, c, .02, max(1, round(L / 1.5)), m, blue if a > g + 1 else (.12, .13, .14), (.10, .11, .12), mirror=.42 if i != 5 else .25, lit=.12 if a > g + 1 else .5, fw=.05)
        for a, c in cs: X.box(a, c, low, T, 0, .35, C, bottom=False, top=0, always=c - a > 1.) if near else X.face(a, c, low, T, .04, C)
        for a, c in beams: X.box(0, L, a, c, 0, .3, C, sides=False) if near else X.face(0, L, a, c, .05, C)
        gaps = [(cs[k][1], cs[k + 1][0]) for k in range(len(cs) - 1)]
        for a, c in gaps:
            if c - a < 5: continue
            [X.box((a + c) / 2 - .55, (a + c) / 2 + .55, y0, y1, 0, .12, D, bottom=False, top=0) for y0, y1, m in rows[2:4]]; i == 0 and X.box(a + .3, c - .3, 24.75, 25.25, .3, 1.7, K, always=True)
    if near:
        ltr(W[0], 'STRONG & HANNI', q * 1.5, 29.25, .72, .31, .06, K, None, 'Arial', 'bold', 1., .03, fit=6.6); ftext(W[0], 'LAW FIRM', q * 1.5, 28.8, .34, .32, K, 'Arial', 'bold', .04)
        for y in (44.2, 48.4): slabq(b, (-1323., -311.8, -1314.6, -304.), y, y + .7, K)
    # roof: the penthouse and the open frames
    clad(b, (-1364., -305.5, -1322.5, -272.5), 53., 58.2, C, 57.9)
    for a, c in (((-1378., -308.), (-1378., -268.4)), ((-1378., -308.), (-1323., -308.6)), ((-1378., -271.6), (-1320.6, -271.6)), ((-1321., -297.), (-1321., -271.6))):
        L = math.dist(a, c); k = max(2, round(L / 8.2)); f = lambda t: (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t); hz = abs(c[0] - a[0]) > 1
        for y in (57., 60.4) if near else (60.4,): x, z = f(.5); b.box(x, y, z, L + .8 if hz else .8, .8, .8 if hz else L + .8, C)
        near and [b.box(f(j / k)[0], 53., f(j / k)[1], .8, 8.2, .8, C) for j in range(k + 1)]
    clad(b, (-1342.3, -266.7, -1336.4, -257.7), low, 25.5, C, 25.2, 'esw')
# ---------------------------------------------------------------- Karve on Broadway, 325 East 300 South to 340 East 200 South (way 1041732141), the block with the board NOW LEASING: a long flat block of grey bays and tan recesses with balconies, a dark brick head at each street.
# Seen: 300 South and the west side in films iUR8QeqjAe0 2636 to 2643 s and MLk2w4l98jU 1988 to 2000 s (4K), 200 South in xEuxbuI0ZPc 684 to 696 s. Not seen: the whole east side, plain; the foot of the west side behind the shops, plain.
# Estimates: nine bays on the long side, the order of windows and balconies on 200 South. The first line of the sign on 300 South could not be read and is left out.
en('y5b', '#34363a', .85, 'brick', 1.2, course=.075, block=.6, joint=.01, js=.35, grime=.25); en('y5g', '#54585e', .75, 'plaster', 3., grime=.15); en('y5l', '#6b7073', .7, 'metal', 2., course=40., block=.3, joint=.012, js=.35, grime=.1); en('y5t', '#6b4d31', .8, 'none', 3., course=.18, block=20., joint=.012, js=.35, grime=.2); en('y5c', '#85837d', .85, 'concrete', 3., grime=.4); en('y5k', '#17181a', .6); en('y5p', '#6e7276', .75, 'plaster', 3., course=3.3, block=3.2, joint=.02, js=.3, grime=.15)
def karve(b):
    B, M, G, L_, A, C, K, P_ = 'eny5b', 'eny5g', 'eny5g', 'eny5l', 'eny5t', 'eny5c', 'eny5k', 'eny5p'; b.m = M; b.small = .5; near = not b.lod; KT = (.05, .05, .055); WH = (.62, .63, .63); BL = (.24, .42, .60); NG = (.13, .15, .17)
    def rail(X, a, c, y, o=0., glass=False):
        if not near: return
        X.box(a, c, y - .22, y, o - .1, o + .04, K, sides=False)
        if glass: X.face(a, c, y, y + 1.02, o + .02, 'dark', G1((c - a) / 2, 1.02, 1, 1, (.3, .32, .34), glass=(.42, .50, .54), mirror=.3), 2, 1)
        else: X.box(a, c, y + 1., y + 1.06, o - .02, o + .03, K, sides=False); n = max(3, round((c - a) / .28)); [X.face(a + (c - a) * i / n, a + (c - a) * i / n + .03, y, y + 1., o, K) for i in range(n + 1)]
    # the middle: five storeys of flats over the terrace
    x = b.wall((-978., 117.), (-978., 32.)); y0, p, T = 21.3, 3.32, 38.; n = 9; q = x.L / n; F(b.wall((-983., 117.), (-983., 32.)), C, 13.5, 21.4); b.top(rect(-983., 32., -978., 117.), 21.2, 'roofwhite'); b.top(rect(-978., 32., -957.3, 117.), T, 'roofwhite')
    if near: x.holes(0, x.L, y0 - .2, T + .5, [Hole(q * i + 1.75, y0 + p * k + .05, 2.9, 2.85, 0, 1.5, None, A, None, None, A) for i in range(n) for k in range(5)], A)
    else: x.face(0, x.L, y0 - .2, T + .5, 0, A); [x.face(q * i + .3, q * i + 3.2, y0, T - .3, .02, K) for i in range(n)]
    for i in range(n):
        u = q * i + 4.2; e = min(x.L, u + 4.5); x.box(u, e, y0 - .2, T + .9, 0, .35, G, bottom=False, always=True)
        x.face(u + .35, u + 2.65, y0 + .75, y0 + .75 + p * 5, .37, G, Pat(2.3, p, 0, 2.3, 0, 1.85, .1, 0, 3, 1, frame=WH, glass=(.28, .31, .34), lit=.35, blinds=.45, mirror=.15, fw=.08), 1, 5)
        if near: x.face(u + 3.1, u + 4.1, y0 + .75, y0 + .75 + p * 5, .37, G, Pat(1., p, 0, 1., 0, 1.85, .1, 0, 1, 1, frame=WH, glass=(.28, .31, .34), lit=.35, blinds=.45, mirror=.15, fw=.08), 1, 5); [(glz(x, q * i + .7, q * i + 2.8, y0 + p * k + .1, y0 + p * k + 2.4, -1.47, 2, 1, NG, WH, lit=.45), rail(x, q * i + .3, q * i + 3.2, y0 + p * k + .05)) for k in range(5)]
    # the head on 300 South: dark brick, a grey ribbed joint, stacks of balconies, tall glass, a wood storey, concrete foot
    S0, W0, E0, Z1, Z0 = 38.8, -982.45, -956.85, 131., 117.; low = 12.8; foot = 19.4; w, s, e = b.wall((W0, Z1), (W0, Z0)), b.wall((E0, Z1), (W0, Z1)), b.wall((E0, Z0), (E0, Z1)); b.top(rect(W0, Z0, E0, Z1), S0 - .5, 'roofwhite'); F(e, B, low, S0); F(b.wall((W0, Z0), (E0, Z0)), B, 37.5, S0)
    w.face(0, 3.4, low, S0 - .4, 0, L_); w.face(3.4, w.L, foot, S0, 0, B); w.face(3.4, w.L, low, foot, -.02 if b.lod else -1.2, C); near and (soffit(w, 3.4, w.L, foot, -1.2, B))
    for y, h in ((21.9, 2.5), (25.2, 2.5), (28.6, 2.5), (31.9, 2.5), (35.2, 2.4)): glz(w, 1.1, 2.3, y, y + h, .03, 1, 1, BL, KT, mirror=.4)
    w.face(3.4, 11.7, 27.3, 30.4, .03, A); [glz(w, 8.1, 9.8, y, t, .05, 2 if t - y > 3.5 else 1, 1, BL, KT, mirror=.4) for y, t in ((22.4, 26.6), (27.5, 30.2), (31., 33.4), (34.1, 37.2))]
    bal_ = [(.5, 6.9), (17.4, 21.9)]; hs = [Hole((a + c) / 2, y, c - a, h, 0, 1.7, None, B, None, None, K) for a, c in bal_ for y, h in ((27.4, 2.9), (31., 2.9), (34.6, 2.9))]
    if near: s.holes(0, s.L, foot, S0, hs, B); [(rail(s, a, c, y, 0, True), glz(s, a + .5, c - .5, y + .1, y + 2.4, -1.66, 3, 1, NG, KT, lit=.45)) for a, c in bal_ for y in (27.4, 31., 34.6)]
    else: s.face(0, s.L, foot, S0, 0, B); [s.face(a, c, 27.4, 37.5, .02, K) for a, c in bal_]
    s.face(6.9, 17.4, 27.4, 30.3, .03, A); glz(s, .5, 6.9, 21., 26.8, .03, 5, 3, (.18, .28, .32), KT, mirror=.35); glz(s, 17.2, 22.3, 21., 26.8, .03, 4, 3, (.18, .28, .32), KT, mirror=.35); s.box(22.6, s.L, foot, 41.6, -.6, .25, L_, always=True); b.box(-959.1, S0 - .5, 124.4, 4.5, 3.3, 12.6, L_)
    s.face(0, s.L, low, foot, 0 if b.lod else -1.6, C); soffit(s, 0, s.L, foot, -1.6, B); glz(s, 1., 8., 15.5, 18.9, .02 if b.lod else -1.57, 5, 1, NG, KT, lit=.45); glz(s, 17.6, 24.6, 15.5, 18.9, .02 if b.lod else -1.57, 5, 1, NG, KT, lit=.45); near and (rail(s, .2, 7.4, 17.6, -.1), s.box(8.4, 17., low, foot, -1.6, -.02, C, bottom=False, top=0))
    if near: ltr(s, 'BROADWAY', 12.2, 34.3, .85, .02, .08, 'enx1w', None, 'Arial', 'bold', 1., .03, fit=5.6); ftext(s, 'APARTMENTS', 12.2, 33.5, .45, .06, 'enx1w', 'Arial', 'bold', .04)
    # the joint between the two halves, and the north half
    q = (-983., 19.5, -964.4, 32.); clad(b, q, 14., 38.9, M, 38.6, 'nsw'); b.box(-971., 38.6, 26., 8., 3.4, 7., L_); X = b.side(*q, 'w'); [glz(X, u, u + 2.2, y, y + 1.8, .03, 2, 1, (.28, .31, .34), WH, lit=.35) for u in (5., 8.6) for y in ((21.9, 25.2, 28.5) if near else ())]; [glz(X, a, c, 33.2, 37.8, .03, m, 1, BL, KT, mirror=.4) for a, c, m in ((.3, 2.7, 1), (6., 9.4, 2))]; glz(b.side(*q, 'n'), 14.6, 18.3, 33.2, 37.8, .03, 2, 1, BL, KT, mirror=.4)
    lo, T = 14., 38.9; nx0, nx1, nz0, nz1 = -964.6, -935., -69.6, 28.; b.top(rect(nx0, nz0, nx1, nz1), 38.6, 'roofwhite'); W, N = b.wall((nx0, nz1), (nx0, nz0)), b.wall((nx0, nz0), (nx1, nz0)); F(b.wall((nx1, nz0), (nx1, nz1)), M, lo, T); F(b.wall((nx1, nz1), (-957.3, nz1)), M, lo, T); F(b.wall((-957.3, 28.), (-957.3, 117.)), M, 13., 38.)
    W.face(0, W.L, 21., T, 0, P_); W.face(0, W.L, lo, 21., 0, C); near and glz(W, 3.2, 4.4, 18.3, 19.1, .03, 1, 1, NG, KT); [(W.face(13., 15.4, y - .5, y + 2.5, .02, A), glz(W, 13.1, 15.3, y, y + 2., .04, 2, 1, (.28, .31, .34), WH, lit=.35)) for y in ((22.4, 25.7, 29., 32.3, 35.6) if near else ())]
    near and [ltr(W, t, 5.3, y, 1.5, .02, .1, 'enx1w', None, 'Arial', 'bold', 1., .04, fit=f_) for t, y, f_ in (('NOW', 36.2, 4.4), ('LEASING', 34.1, 7.4))]
    f0 = 21.; st = [(5.6, 9.2), (20.4, 24.)]
    if near: N.holes(0, N.L, f0, T, [Hole((a + c) / 2, f0 + .1 + 3.5 * k, c - a, 2.95, 0, 1.6, None, B, None, None, K) for a, c in st for k in range(5)], B); [(rail(N, a, c, f0 + .1 + 3.5 * k), glz(N, a + .5, c - .5, f0 + .2 + 3.5 * k, f0 + 2.6 + 3.5 * k, -1.57, 2, 1, NG, WH, lit=.45)) for a, c in st for k in range(5)]
    else: N.face(0, N.L, f0, T, 0, B); [N.face(a, c, f0 + .2, T - .8, .02, K) for a, c in st]
    for u in (1.6, 3.7, 11.2, 13.6, 16.2, 18.4, 25.8, 28.): N.face(u - .6, u + .6, f0 + .5, f0 + .5 + 17.5, .03, B, Pat(1.2, 3.5, 0, 1.2, 0, 2.3, .1, 0, 1, 1, frame=WH, glass=(.28, .31, .34), lit=.35, blinds=.45, mirror=.15, fw=.09), 1, 5)
    o = 0 if b.lod else -2.; N.face(0, N.L, lo, f0, o, A); near and N.quad([(0, f0, o), (N.L, f0, o), (N.L, f0, 0), (0, f0, 0)], (0, -1, 0), A); glz(N, 2., 14., 17.7, 20.4, o + .03, 7, 1, NG, KT, lit=.5); near and [N.box(u, u + .8, lo, f0, -.9, -.05, C, bottom=False, top=0) for u in (.1, 7., 14.4, 21.6, 28.6)]; near and N.box(3., 11., 17.2, 18.2, 1.2, 2.2, C, bottom=False)
# ---------------------------------------------------------------- Wasatch Touring, 702 East 100 South (way 227678200): a low shop whose street walls are painted; here the paintings are calm fields.
# Seen: west and south in film spAurbhXXg8 41.3 to 41.5 s. Not seen: north and east, plain. The picture board at the north end of the west wall stays a plain field.
en('y6o', '#86642a', .8, 'plaster', 3., grime=.25); en('y6b', '#48707f', .8, 'plaster', 3., grime=.2); en('y6s', '#33658a', .8, 'plaster', 3., grime=.15); en('y6r', '#6a4434', .8, 'plaster', 3., grime=.25); en('y6n', '#4a2d20', .8, 'plaster', 3., grime=.2); en('y6c', '#a89c84', .85, 'plaster', 3., grime=.3); en('y6y', '#b8942c', .8); en('y6d', '#22304a', .7); en('y6g', '#4c211d', .7)
def wtouring(b):
    O, BL, S, R, N, C = 'eny6o', 'eny6b', 'eny6s', 'eny6r', 'eny6n', 'eny6c'; b.m = C; b.small = .3; low = 42.4; T = 51.9; NG = (.13, .15, .17); P = [(-67.8, -312.), (-41.6, -310.9), (-41.4, -289.8), (-69.9, -289.9), (-69.7, -309.3)]; near = not b.lod
    W = ringw(b, P); [F(W[i], C, low, T) for i in (0, 1, 2)]; F(W[4], O, low, T); b.top(P, 51., 'roofwhite'); near and b.parapet(P, 51., .9, .3, C); near and b.box(-58., 51., -299., 2.2, 1.3, 1.8, 'enx1w')
    w, s = W[3], W[2]; L = w.L; w.face(0, L, 50.1, T, 0, O); w.face(0, L, 46.4, 50.1, 0, BL); w.face(0, L, low, 46.4, 0, R); w.box(0, L, T - .12, T + .04, 0, .08, O)
    if near:
        ltr(w, 'WASATCH', 5.1, 50.5, .95, .02, .05, N, None, 'Arial', 'bold', 1., .03, fit=6.4); ltr(w, 'TOURING', 14., 50.5, .95, .02, .05, N, None, 'Arial', 'bold', 1., .03, fit=6.2); w.poly([(8.9, 50.5), (10.4, 50.5), (9.65, 51.5)], .06, N)
        [w.holes(u - .8, u + .8, 46.8, 48.8, [Hole(u, 47., 1.2, 1.5, 0, .15, G1(1.2, 1.5, 2, 1, DK, glass=NG))], BL, .02) for u in (7.2, 12.2)]; w.box(.5, 2.7, 45.6, 49.4, 0, .1, 'eny6d'); w.face(.5, 2.7, 49.1, 49.4, .11, 'enx1w'); w.box(15.6, 16.9, 44.9, 48.4, 0, .06, 'eny6g', bottom=False)
    s.face(0, .9, low, T, .02, N); a, c, r = .9, 9.9, 1.6; s.poly([(a, low), (c, low), (c, 49.7)] + [((a + c) / 2 + (c - a) / 2 * math.cos(k * math.pi / 10), 49.7 + r * math.sin(k * math.pi / 10)) for k in range(1, 10)] + [(a, 49.7)], .02, S); s.face(c, c + .45, low, T, .02, 'eny6y'); s.face(c + .45, 16.4, low, T, .02, R)
    if near:
        s.holes(2.9, 7.9, 46.6, 49.4, [Hole(5.4, 46.8, 4.4, 2.3, 0, .18, G1(.74, .77, 1, 1, (.6, .6, .58), glass=NG, lit=.4))], S, .03); glz(s, 3.4, 5.4, 45.1, 46.2, .03, 2, 1, NG); glz(s, 12.1, 14.3, 46.8, 48.6, .03, 2, 1, NG); [glz(s, u, u + 2.6, 45.2, 47.6, .02, 2, 1, NG) for u in (18.6, 23.4)]
        # white letters on an arch over the window
        S_ = shapes_('WASATCH TOURING', 'Arial', 'bold', .04); X = [x for g in S_ for x, _ in g[0]]; X0, X1 = min(X), max(X); rr, cu = 11., 5.4; k = 5.4 / (X1 - X0); ccw = lambda q: q if sum(m[0] * n[1] - n[0] * m[1] for m, n in zip(q, q[1:] + q[:1])) > 0 else q[::-1]
        g = lambda q: ccw([(cu + (rr + y * .7) * math.sin((x - (X0 + X1) / 2) * k / rr), 50.2 - rr + (rr + y * .7) * math.cos((x - (X0 + X1) / 2) * k / rr)) for x, y in q]); [s.poly(g(t[0]), .05, 'enx1w', [g(h) for h in t[1:]]) for t in S_]
# ---------------------------------------------------------------- 257 East 200 South (ways 595951359, 1526302277, 1526302278): sand-grey concrete tower with cut corners, ten storeys of long windows over a storey of small ones and two of large blue glass; replaces the first model in broadway_mid.py.
# Seen: south and the south end of the west side in films xEuxbuI0ZPc 600 to 613 s and IsA4qHy9Gss 2803 s, east and south-east in wuWGuacOEuI 104 to 150 s. Not seen: north, plain; the north half of the west side repeats the south half.
en('y7c', '#8b857b', .85, 'concrete', 4., grime=.2); en('y7b', '#24527e', .45, 'metal', 2.); en('y7k', '#1a1c1f', .6)
def tower257(b):
    b.m = C = 'eny7c'; BL = 'eny7b'; K = 'eny7k'; b.small = .5; near = not b.lod; low, R, T = 14., 68.8, 72.; GL = (.17, .20, .25); BG_ = (.16, .27, .38); FR = (.09, .10, .12); O = [(-1169.2, -179.8), (-1153.9, -179.8), (-1136.5, -162.3), (-1136.3, -126.8), (-1153.5, -109.3), (-1169.2, -109.3)]
    b.top(O, R, 'roof'); near and b.parapet(O, R, T - R, .4, C); W = ringw(b, O); p, y0 = 4.2, 29.6; F(W[0], C, low, T)
    for i, n, m, u0 in ((1, 1, 6, .8), (2, 4, 8, .8), (3, 1, 6, .8), (4, 1, 4, 1.1), (5, 8, 16, .9)):
        w = W[i]; L = w.L; q = L / n; F(w, C, low if i in (1, 5) else 24.8, T); pat = Pat(q, p, u0 if n == 1 else .5, q - (u0 if n == 1 else .5), 0, 2.05, .2, 0, max(4, round(q / 1.6)), 1, frame=FR, glass=GL, mirror=.38, lit=.3, fw=.05)
        w.face(0, L, y0, y0 + p * 10, .02, C, pat, n, 10)
        if i == 2: glz(w, .8, L - .8, y0 + p * 9, y0 + p * 9 + 2.05, .04, 22, 1, GL, FR, lit=.3, mirror=.38)
        s = L / m; w.face(0, L, 25.6, 27.9, .02, C, Pat(s, 2.3, s * .14, s * .86, .15, 2.1, .2, 0, 2, 1, frame=FR, glass=GL, mirror=.3, lit=.35, fw=.06), m, 1)
        if i in (3, 4, 1): a, c = (.9, L - .9) if i != 3 else (.9, L * .5); F(w, C, low, 24.8); glz(w, a, c, 21.7, 24.7, .03, round((c - a) / 1.5), 1, BG_, FR, lit=.4, mirror=.32); glz(w, a, c, 17.4, 20.5, .03, round((c - a) / 1.5), 1, BG_, FR, lit=.45, mirror=.3)
        if i == 5: [glz(w, q * j + .5, q * (j + 1) - .5, y, t, .03, 5, 1, GL, FR, lit=.4) for j in range(n) for y, t in ((21.7, 24.7),)]
    # the deep dark hall under the east side
    e = W[2]; F(e, K if b.lod else C, low, 24.8) if b.lod else e.holes(0, e.L, low, 24.8, [Hole(e.L * (j + .5) / 4, 16.6, e.L / 4 - 1.3, 7.7, 0, 3., None, C, None, None, K) for j in range(4)], C); d = W[3]
    near and d.box(d.L * .55, d.L - 1., 16.6, 24.4, 0, .02, K, sides=False)
    if near: ftext(W[5], 'credit.com', W[5].L - 8.5, 70., 1.35, .03, K, 'Arial', 'bold', .03); ftext(W[4], 'United Way of Salt Lake', 10.2, 24.93, .5, .03, K, 'Arial', 'bold', .04)
    # the low wing to the west, the blue steel arbour, the two boards and the planter wall at the cut corner
    q = (-1175.2, -179.8, -1169.2, -118.8); clad(b, q, low, 26.5, C, 26.2, 'nsw')
    [b.box(-1150. + 4.4 * j, low, -110.2, .35, 5.7, .35, BL) for j in range(4)]; b.box(-1143.4, 19.7, -110.2, 14.2, .3, .35, BL, BL, bottom=True); near and [b.box(-1149.9 + 1.17 * j, 20., -110.2, .12, .16, 1.7, BL, BL, bottom=True) for j in range(12)]
    for x, z in ((-1152.4, -107.4), (-1137.2, -108.6)): b.box(x, 15., z, 2.6, 4., .25, BL, BL); s = b.side(x - 1.3, z - .12, x + 1.3, z + .12, 's'); near and ftext(s, '257', 1.3, 17.6, .85, .02, 'enwhfr', 'Arial', 'bold', .05)
    ftext(s, 'PARKING', 1.3, 16.7, .36, .02, 'enwhfr', 'Arial', 'bold', .05); b.box(-1144.4, low, -107.9, 9.8, 3.1, .5, 'enconcp', 'enconcp')
LANDMARKS = [
    LL('american_towers', 'American Towers', (-1909.2, 37.6, -1858.8, 132.), 13.3, american, [], out=[rect(-1904, 111, -1860, 131), rect(-1908, 47, -1864, 66), rect(-1892, 66, -1860, 111)]),
    LL('e200s_205', '205 East 200 South', (-1276.5, -156.8, -1175.65, -109.5), 16., white205, [595951707, 1526302279, 1526302280, 1526302281]),
    LL('tower_257e_200s', '257 East 200 South', (-1175.2, -179.8, -1136.3, -109.3), 16., tower257, [595951359, 1526302277, 1526302278], out=[[(-1175.2, -179.8), (-1153.9, -179.8), (-1136.5, -162.3), (-1136.3, -126.8), (-1153.5, -109.3), (-1169.2, -109.3), (-1169.2, -118.8), (-1175.2, -118.8)]]),
    LL('liberty_citywalk', 'Liberty Citywalk Apartments', (-1115.3, -70.4, -1074.5, -21.3), 14.8, citywalk, [227681183], out=[[(-1115, -70.4), (-1115.3, -21.4), (-1100.7, -21.3), (-1100.7, -31.1), (-1074.8, -30.9), (-1074.7, -44.5), (-1092.2, -44.6), (-1093.9, -46.5), (-1093.8, -57.4), (-1084.2, -57.3), (-1084.2, -52.8), (-1074.6, -52.7), (-1074.5, -70.2)]]),
    LL('tower_102', '102 Tower', (-1381.9, -310.4, -1315.5, -257.6), 18.6, tower102, [595951268], out=[[(-1381.9, -309.6), (-1381.4, -266.7), (-1342.4, -266.7), (-1342.2, -257.7), (-1336.5, -257.7), (-1336.3, -266.4), (-1315.5, -266.9), (-1315.5, -305.7), (-1317.3, -307.9), (-1320, -310.4)]]),
    LL('karve_broadway', 'Karve on Broadway', (-983., -69.7, -935., 131.1), 15.2, karve, [1041732141], out=[[(-982.9, 32.4), (-980.5, 32.4), (-980.1, 116.6), (-982.5, 116.6), (-982.4, 131.1), (-956.8, 131), (-957.3, 27.9), (-935, 27.8), (-935.5, -69.7), (-964.7, -69.5), (-964.3, 19.4), (-983, 19.5)]]),
    LL('wasatch_touring', 'Wasatch Touring', (-69.9, -312., -41.4, -289.8), 44.8, wtouring, [227678200]),
]
