# The west side of downtown, part 2: Hyatt Regency (2022).
# Heights and outlines: lidar 2023. Seen on Wikimedia Commons: Hyatt Regency Salt Lake City - 21 April 2024 (CC0; camera solved, every floor line and the bay rhythm measured on it), Hyatt Regency Salt Lake City, SLC, UT, south view 2024-09-01 (CC BY-SA 4.0)
import kit
from kit import *

mat('hygrey', (.40, .405, .405), .6, 'metal', 4., course=.95, block=3.6, joint=.02, js=.35, grime=.12); mat('hywhite', (.56, .57, .58), .45, 'metal', 3., course=.36, block=1.25, joint=.015, js=.3, grime=.08); mat('hysign', (.78, .74, .95), .5, 'none', 9.); kit.GLOW |= {'hysign'}
HY = dict(glass=(.20, .36, .68), mirror=.58, frame=(.03, .04, .055), fw=.03, lit=.30, cool=.25, blinds=.15, capc=(.56, .57, .58))
TEAL = dict(glass=(.1, .1, .1), mirror=0., span=2, spanc=(.105, .27, .325), spanm=.38, lit=0., capc=(.56, .57, .58))

def hyatt(b):
    """A thin slab of blue glass with round ends; the south end stands higher and its crown leans; a grey strip, a bulge with a terrace, a low block of meeting rooms."""
    W, G = 'hywhite', 'hygrey'; b.m = W; b.small = .8; b.floodf = lambda x, y, z, n: .10 * math.exp(-max(y, 0) / 7.); far = b.lod; Y = lambda h: h - 7.5
    xe, xw, cx, R = -2041.65, -2061.75, -2051.7, 10.05; zs, zn = -120.2, -195.8; F0, F1, N = 43.05, 95.5, 18; FH = (F1 - F0) / N; TOPN = 98.25
    topat = lambda z: 106.6 if z > -112.5 else 106.6 - .121 * (-112.5 - z)                                              # the leaning edge of the crown, lidar
    up = Pat(1.2, FH, .0, 1.2, .1, FH - .1, .05, 0, 1, 1, room=1, top=.36, **HY); upt = Pat(1., FH, 0., .01, 0., .01, .05, top=.36, **TEAL); mix_ = Pat(3.3, FH, 0, 2.4, .1, FH - .1, .05, 0, 2, 1, span=2, spanc=(.105, .27, .325), spanm=.38, room=1, top=.36, **HY)
    rows_ = ((14.6, 20.0, 2), (20.7, 25.0, 1), (25.8, 32.7, 2), (33.4, 37.8, 1), (38.4, 42.7, 1)); bands = ((13.9, 14.6), (20.0, 20.7), (25.0, 25.8), (32.7, 33.4), (37.8, 38.4), (42.7, 43.4))
    gl = lambda py, room=0, **k: Pat(1.25, 5., 0., 1.25, 0., 5., .05, 0, 1, py, room=room, **{**HY, 'lit': .45, 'blinds': 0., **k})
    def panes(w, u0, u1, y0, y1, teal, py=1, n=None):
        if y1 - y0 > .05: w.face(u0, u1, Y(y0), Y(y1), 0, W, Pat(1., 5., 0., .01, 0., .01, .05, **TEAL) if teal else gl(py), n or max(1, round((u1 - u0) / 1.25)), 1)
    def band(w, u0, u1, y0, y1): w.box(u0, u1, Y(y0), Y(y1), 0, .12, W, bottom=not far, sides=False, always=True)
    def podium(w, u0, u1, teal, lo=13.9, hi=43.4):
        for y0, y1, py in rows_:
            if lo - .8 < y0 and y1 < hi + .1: panes(w, u0, u1, y0, y1, teal, py)
        for y0, y1 in bands:
            if lo <= y0 + .01 and y1 <= hi + .01: band(w, u0, u1, y0, y1)
    def high(w, u0, u1, teal, lo=F0):
        """The hotel floors of a strip of wall and what stands over them."""
        z = lambda u: w.p(u, 0)[2]; south = z((u0 + u1) / 2) > -142.05; k = 1 if u1 - u0 < 1.8 else 2
        f = round((F1 - lo) / FH); f = N - math.floor((lo - F0) / FH + 1e-6); y0 = F1 - f * FH; w.face(u0, u1, Y(y0), Y(F1), 0, W, upt if teal else up, 1 if teal else k, f)
        q = (lambda h: Pat(1., h, 0., .01, 0., .01, .05, top=.36, **TEAL)) if teal else (lambda h: Pat(1.2, h, 0., 1.2, .1, h - .1, .05, 0, 1, 1, room=1, top=.36, **HY))
        if not south: w.face(u0, u1, Y(F1), Y(TOPN), 0, W, q(TOPN - F1), 1 if teal else k, 1); return
        w.face(u0, u1, Y(F1), Y(99.1), 0, W, q(3.6), 1 if teal else k, 1); a, c = topat(z(u0)) - 99.1, topat(z(u1)) - 99.1; L = u1 - u0; n = max(1, round(L / 1.25))
        w.quad([(u0, Y(99.1), 0), (u1, Y(99.1), 0), (u1, Y(99.1) + c, 0), (u0, Y(99.1) + a, 0)], w.N(), W, Pat(L / n, 2.55, 0., .01, 0., .01, .05, top=.36, cap=.05, **TEAL), [(0, 0), (L, 0), (L, c), (0, a)])
        w.quad([(u0, Y(99.1), -.15), (u1, Y(99.1), -.15), (u1, Y(99.1) + c, -.15), (u0, Y(99.1) + a, -.15)], w.N(0, 0, -1), G); w.quad([(u0, Y(99.1) + a, -.15), (u1, Y(99.1) + c, -.15), (u1, Y(99.1) + c, 0), (u0, Y(99.1) + a, 0)], (0, 1, 0), W)
    n = 8 if far else 26; arc = lambda zc, a0, a1: [(cx + R * math.sin(t), zc + R * math.cos(t)) for t in [a0 + (a1 - a0) * k / n for k in range(n + 1)]]
    S = arc(zs, -math.pi / 2, math.pi / 2); T = arc(zn, math.pi / 2, 3 * math.pi / 2)                                   # south end from the west to the east, north end from the east to the west
    glob = Pat(1.25, 6.4, 0., 1.25, 0., 6.4, .06, 0, 1, 2, room=3, **{**HY, 'glass': (.42, .52, .54), 'mirror': .26, 'lit': .9, 'fw': .05})
    for P, teu, tep, lo in ((S, (2, 12, 22, 25), (0, 5, 10, 15, 19, 22, 25), None), (T, (1, 4, 7, 10, 13, 16, 19, 22, 25), (1, 4, 7, 10, 13, 16, 19, 22, 25), None)):
        for i in range(n):
            w = b.wall(P[i + 1], P[i]); hid = w.p(w.L / 2, 0)[0] < -2061.2 and P is S or P is T and w.p(w.L / 2, 0)[0] < -2060.                   # where the low block stands against it
            w = b.wall(P[i], P[i + 1]) if (w.n[0] * (w.p(w.L / 2, 0)[0] - cx) < 0 if abs(w.n[0]) > .3 else w.n[1] * (w.p(w.L / 2, 0)[2] - (zs if P is S else zn)) < 0) else w; high(w, 0, w.L, i in teu and not far)
            podium(w, 0, w.L, i in tep and not far); w.face(0, w.L, Y(7.4), Y(13.9), -.0, W, glob, 1, 1)
    # the east side, from the south to the north: u runs backwards, so a strip is given by its two z
    e = b.wall((xe, zn), (xe, zs)); uz = (lambda z: z - zn) if abs(e.p(0, 0)[2] - zn) < .1 else (lambda z: zs - z)
    def strip(z0, z1, f, *a, **k): u0, u1 = sorted((uz(z0), uz(z1))); f(e, u0, u1, *a, **k)
    def rhythm(z0, z1, start=0.):
        """2.4 m of blue, 0.95 m of green, going north."""
        out, z = [], z0 + start
        while z > z1 + .02:
            for l, t in ((2.35, False), (.95, True)):
                q = max(z1, z - l)
                if z0 > q and z - q > .02: out.append((min(z, z0), q, t))
                z = q
        return out
    if far: strip(zs, -125., high, False); strip(-140., -142.05, high, False); u0, u1 = sorted((uz(-142.05), uz(zn))); e.face(u0, u1, Y(F0), Y(F1), 0, W, mix_, None, N); e.face(u0, u1, Y(F1), Y(TOPN), 0, W, mix_, None, 1)
    else: [strip(a, c, high, t) for s in ((zs, -125.), (-140., -142.05), (-142.05, zn)) for a, c, t in rhythm(*s)]
    s0, s1 = -133.3, -136.4; top = Y(topat(-132.))
    def grey(z0, z1, y0, y1=None):
        u0, u1 = sorted((uz(z0), uz(z1))); a, c = [(y1 if y1 is not None else topat(e.p(u, 0)[2])) for u in (u0, u1)]; e.quad([(u0, Y(y0), .06), (u1, Y(y0), .06), (u1, Y(c), .06), (u0, Y(a), .06)], e.N(), G)
    grey(-125., s0, 43.05); grey(s1, -140., 43.05); grey(s0, s1, F1 - FH); grey(zs, s0, 6.5, 43.05); grey(s1, -146.4, 6.5, 43.05)
    u0, u1 = sorted((uz(s0), uz(s1))); e.face(u0, u1, Y(43.4), Y(F1 - FH), -.06, W, Pat(1.55, FH, 0., 1.55, .1, FH - .1, .05, 0, 1, 1, room=0, top=.5, **HY), 2, N - 1); podium(e, u0, u1, False); e.face(u0, u1, Y(6.5), Y(13.9), 0, W, glob, 2, 1)
    m = (uz(-126.8) + uz(-136.4)) / 2; e.text('HYATT', m, Y(topat(-131.)) - 2.6, 1.55, .1, .3, 'hysign'); e.text('REGENCY', m, Y(topat(-131.)) - 4.9, 1.45, .1, .3, 'hysign')
    # the bulge, its terrace above and the drive under it
    B0, B1 = -146.4, -176.; bz = [(xe, B0), (-2041.1, -149.), (-2040.2, -152.), (-2039.5, -155.5), (-2039.25, -160.), (-2039.25, -167.5), (-2039.6, -171.5), (-2040.4, -174.3), (xe, B1)]; xr = -2045.5
    for p, q in zip(bz[1:], bz[:-1]):
        w = b.wall(p, q); w = w if w.n[0] > 0 else b.wall(q, p); podium(w, 0, w.L, False, 20.0, 38.4)
        if not far: w.box(0, w.L, Y(39.42), Y(39.5), -.1, -.04, 'steel', sides=False); [w.box(u - .02, u + .02, Y(38.4), Y(39.5), -.1, -.06, 'steel') for u in ([w.L / 2])]
    poly = [(xr, B0)] + bz + [(xr, B1)]; b.top(poly, Y(20.0), G, down=True); b.top(poly, Y(38.35), 'slab'); b.quad([(xr, Y(42.7), B0), (xe, Y(42.7), B0), (xe, Y(42.7), B1), (xr, Y(42.7), B1)], (0, -1, 0), 'dark')
    w = b.side(xr - 1, B1, xr, B0, 'e'); w.face(0, w.L, Y(38.35), Y(42.7), 0, W, gl(1, mirror=.2)); w.face(0, w.L, Y(7.4), Y(20.), 0, W, Pat(1.5, 6.3, 0, 1.5, 0., 6.3, .05, 0, 1, 1, room=3, **{**HY, 'glass': (.36, .46, .48), 'mirror': .24, 'lit': .9, 'fw': .06}))
    for y0, y1 in ((38.35, 42.7), (6.5, 20.)): [b.quad([(xr, Y(y0), z), (xe, Y(y0), z), (xe, Y(y1), z), (xr, Y(y1), z)], (0, 0, s), G) for z, s in ((B0, -1), (B1, 1))]; e.box(*sorted((uz(B0), uz(B1))), Y(42.7), Y(43.4), -.05, .12, W, always=True) if y0 > 30 else None
    for z in (-152., -160., -168.): b.lathe(-2042.9, z, [(.62, Y(7.)), (.62, Y(20.))], 'slab', 12); b.lathe(-2042.9, z, [(.45, Y(38.3)), (.45, Y(42.7))], 'slab', 10); b.bar((-2042.4, Y(18.3), z - 1.), (-2035.6, Y(14.7), z - 1.), .06, W) if not far else None
    b.box(-2039.6, Y(13.65), -160.7, 9.7, 1.05, 22.8, W, bottom=True); w = b.side(-2044.4, -172.1, -2034.75, -149.3, 'e'); w.text('HYATT REGENCY', w.L * .70, Y(13.75), .85, .03, .2, 'hysign')
    for a, c, t in ([(B1, zn, False)] if far else rhythm(B1, zn)): strip(a, c, podium, t)
    u0, u1 = sorted((uz(B1), uz(zn))); e.face(u0, u1, Y(6.5), Y(13.9), 0, W, glob, None, 1)
    # the west side over the roof of the low block (nobody has seen it: the same skin)
    wd = b.wall((xw, zs), (xw, zn)); wd = wd if wd.n[0] < 0 else b.wall((xw, zn), (xw, zs)); zw = lambda u: wd.p(u, 0)[2]; q = (lambda z: z - zn) if abs(zw(0) - zn) < .1 else (lambda z: zs - z); a0, a1 = sorted((q(zs), q(-142.05))); c0, c1 = sorted((q(-142.05), q(zn)))
    high(wd, a0, a1, False) if far else [high(wd, *sorted((q(s), q(t))), g) for s, t, g in rhythm(zs, -142.05)]
    wd.face(c0, c1, Y(F0), Y(F1), 0, W, mix_, None, N); wd.face(c0, c1, Y(F1), Y(TOPN), 0, W, mix_, None, 1); wd.face(0, wd.L, Y(35.), Y(43.05), 0, W, gl(2)); v0, v1 = sorted((q(zs), q(-127.6))); podium(wd, v0, v1, False); wd.face(v0, v1, Y(6.5), Y(13.9), 0, W, glob, None, 1)
    # roofs
    cut = -142.05; st = b.wall((xw, cut), (xe, cut)); st = st if st.n[1] < 0 else b.wall((xe, cut), (xw, cut)); st.face(0, st.L, Y(98.), Y(topat(cut)), 0, G); b.top(T + [(xw, cut), (xe, cut)], Y(98.05), 'roofwhite'); b.top(S + [(xe, cut), (xw, cut)], Y(102.8), 'roofwhite')
    sec = [p for p in S if p[1] > -121.5]; b.extrude(sec + [(xe + -.2, -130.), (xw + .2, -130.)], Y(102.8), Y(104.05), G, 'roofwhite'); b.extrude(grow(sec, -.3), Y(104.), Y(104.75), G, 'roofwhite')
    for r, h in ((rect(-2060.3, -191., -2051.3, -178.3), 101.05), (rect(-2057.5, -176.6, -2043.6, -173.5), 101.6), (rect(-2060.5, -148.5, -2045.3, -144.2), 101.4)): b.extrude(r, Y(98.), Y(h), G, 'roofwhite')
    # the low block
    M = 'hygrey'; x0, x1, z1 = -2093.5, xw + .5, -126.8; low = [(x1, z1), (x0, z1), (x0, -138.), (-2105.8, -138.), (-2105.8, -205.9), (x1 + 2., -205.9)]; H = Y(36.1); p1 = Pat(1.57, 4., 0., 1.57, 0., 4., .05, 0, 1, 1, room=0, **HY)
    for w in b.walls(low):
        if w.n[1] > .9 and w.p(w.L / 2, 0)[2] > -130.:
            L = w.L; n1 = 20
            for y0, y1 in ((31.4, 35.3), (24.0, 30.8), (13.7, 23.3)): w.face(0, L, Y(y0), Y(y1), 0, W, p1, n1, 1)
            for y0, y1 in ((35.3, 36.1), (30.8, 31.4), (23.3, 24.0), (12.8, 13.7)): w.box(0, L, Y(y0), Y(y1), 0, .15, W, always=True)
            if not far: [w.box(0, L, Y(t + .62 * k) - .05, Y(t + .62 * k) + .05, .15, .5, 'dark') for t in (27.75, 16.1) for k in range(5)]; w.box(0, L, Y(37.05), Y(37.12), -.4, -.34, 'steel'); [w.box(L * k / 20 - .02, L * k / 20 + .02, H, Y(37.1), -.4, -.36, 'steel') for k in range(21)]
        else: w.face(0, w.L, Y(6.5) if w.n[1] < .9 else Y(6.5), H, 0, M)
    b.top(low, H - .1, 'roofwhite'); d = 9.; b.quad([(x1, Y(12.8), z1), (x0, Y(12.8), z1), (x0, Y(12.8), z1 - d), (x1, Y(12.8), z1 - d)], (0, -1, 0), G, ao=.7)     # the covered drive
    w = b.side(x0, z1 - d - 1, x1, z1 - d, 's'); w.face(0, w.L, Y(6.), Y(12.8), 0, W, Pat(1.6, 5.3, 0, 1.6, 0., 5.3, .05, 0, 1, 2, room=3, **{**HY, 'glass': (.36, .46, .48), 'mirror': .2, 'lit': 1., 'fw': .06})); b.quad([(x0, Y(6.), z1), (x0, Y(6.), z1 - d), (x0, Y(12.8), z1 - d), (x0, Y(12.8), z1)], (1, 0, 0), M)
    [b.lathe(x, -128.2, [(.5, Y(6.)), (.5, Y(12.8))], M, 12) for x in (-2088., -2079., -2070.)]; b.box(-2072.5, Y(11.4), -120.4, 8.4, 1.2, 9.8, W, bottom=True); [b.lathe(x, -117., [(.35, Y(6.)), (.35, Y(11.4))], M, 10) for x in (-2075.5, -2069.5)]
    for r, h in ((rect(-2106.5, -205.7, -2098.8, -147.2), 40.8), (rect(-2106.3, -191.4, -2098.9, -179.), 43.6), (rect(-2092.4, -152., -2064.2, -142.3), 39.25), (rect(-2098., -204.5, -2073., -198.6), 41.3)): b.extrude(r, H - .2, Y(h), M, 'roofwhite')
    [b.box(-2091. + 5.9 * k, H - .1, -185.2, 3.6, 3.4, 10.5, 'machine') for k in range(5)]
    # the thin glass canopy round the south end
    if not far:
        r2 = R + 2.4
        for i in range(n - 1):
            t0, t1 = [-math.pi / 2 + math.pi * j / n for j in (i + 1, i + 2)]; P = lambda t, r: (cx + r * math.sin(t), zs + r * math.cos(t)); a, c, d_, f = P(t0, R), P(t1, R), P(t1, r2), P(t0, r2)
            b.quad([(a[0], Y(11.42), a[1]), (c[0], Y(11.42), c[1]), (d_[0], Y(11.42), d_[1]), (f[0], Y(11.42), f[1])], (0, 1, 0), 'steel'); b.quad([(a[0], Y(11.34), a[1]), (c[0], Y(11.34), c[1]), (d_[0], Y(11.34), d_[1]), (f[0], Y(11.34), f[1])], (0, -1, 0), 'steel', ao=.8)
            w = b.wall(f, d_); w = w if w.n[0] * math.sin(t0) + w.n[1] * math.cos(t0) > 0 else b.wall(d_, f); w.face(0, w.L, Y(11.2), Y(11.5), .01, W)
            if i % 3 == 0: b.bar((a[0], Y(13.6), a[1]), (P(t0, R + 2.)[0], Y(11.45), P(t0, R + 2.)[1]), .03, 'steel')

# Hilton Salt Lake City Center (1975). Seen: Hilton slc.jpg (CC BY-SA 4.0; camera solved, floors and bays measured on it), Hilton Salt Lake City Center, SW corner 2024-09-01.jpg (CC BY-SA 4.0)
mat('hicream', (.60, .56, .465), .85, 'concrete', 3.4, grime=.22); mat('hirose', (.33, .185, .145), .9, 'plaster', 3., grime=.3); mat('hiblue', (.035, .03, .20), .4, 'metal', 2.); mat('histone', (.05, .042, .04), .35, 'metal', 2.); mat('hired', (.50, .02, .03), .5, 'metal', 2.); mat('hiorange', (.75, .30, .03), .5, 'metal', 2.)

def hilton(b):
    """A T of two cream slabs, ribbon windows, the upper three floors pushed out on fins; blind ends with stair piers; a white porch over the drive."""
    M = 'hicream'; b.m = M; b.small = .6; b.floodf = lambda x, y, z, n: .16 * math.exp(-abs(y - 10.) / 14.); far = b.lod; Y = lambda h: h - 6.; O = 1.9
    g = dict(glass=(.30, .33, .36), mirror=.16, frame=(.035, .03, .028), fw=.05, room=1, lit=.32, cool=.15, blinds=.35)
    rib = Pat(1.037, 2.53, 0., 1.037, .45, 2.13, .22, 0, 1, 1, **g); bay = Pat(4.15, 2.4, .32, 3.85, .4, 2., .28, 0, 4, 1, **g); rec = Pat(4.15, 1.94, .3, 3.85, .75, 1.72, .15, 0, 4, 1, **g); pan = Pat(2.35, 2.53, 0., .01, 0., .01, .05, cap=.03, capc=(.36, .335, .28), top=.03)
    def front(w, u0, u1, n):
        """One long side, n bays."""
        e = .42; k = round((u1 - u0 - 2 * e) / 1.037); w.face(u0, u0 + e, Y(17.6), Y(45.43), 0, M); w.face(u1 - e, u1, Y(17.6), Y(45.43), 0, M); w.face(u0 + e, u1 - e, Y(17.6), Y(45.43), 0, M, rib, k, 11); w.face(u0, u1, Y(4.), Y(17.6), 0, M)
        w.face(u0, u1, Y(45.43), Y(47.4), 0, M, rec, n, 1); w.quad([(u0, Y(47.4), 0), (u1, Y(47.4), 0), (u1, Y(47.4), O), (u0, Y(47.4), O)], (0, -1, 0), M, ao=.72)
        w.face(u0, u1, Y(47.4), Y(48.1), O, M); w.face(u0, u1, Y(48.1), Y(55.3), O, M, bay, n, 3); w.face(u0, u1, Y(55.3), Y(56.75), O, M)
        [w.prism(u0 + (u1 - u0) * j / n, .26, [(0, Y(45.2)), (O, Y(47.4)), (0, Y(47.4))], M, always=True) for j in range(1, n)]
    X0, X1, Z0, Z1 = -1987.42, -1968.25, 5.13, 54.83; E0, E1, N0, N1 = -1964.75, -1931.4, 23.22, 42.46
    def end(w, U, a, c, oa, oc):
        """A blind end from coordinate a to c with the push-out on either side."""
        r = [(a, Y(4.)), (c, Y(4.)), (c, Y(45.2))] + ([(c + oc, Y(47.4)), (c + oc, Y(56.75))] if oc else [(c, Y(56.75))]) + ([(a - oa, Y(56.75)), (a - oa, Y(47.4))] if oa else [(a, Y(56.75))]) + [(a, Y(45.2))]
        r = [(U(p), v) for p, v in r]; w.poly(ccw(r), 0, M, pat=pan if not far else None)
    w = b.side(X0, Z0, X1, Z1, 'w'); front(w, 0, w.L, 12)
    for d in 'sn':
        w = b.side(X0, Z0, X1, Z1, d); s = 1 if w.p(1, 0)[0] > w.p(0, 0)[0] else -1; U = (lambda x: x - X0) if s > 0 else (lambda x: X1 - x); end(w, U, X0, X1, O, 0)
        z = Z1 if d == 's' else Z0; q = 1 if d == 's' else -1; b.extrude(rect(-1978.95, min(z, z + q * 2.58), -1974.05, max(z, z + q * 2.58)), Y(4.), Y(59.), M, M, pan if not far else None)
        w = b.side(E0, N0, E1, N1, d); front(w, 0, w.L, 8); t = -1 if d == 's' else 1; zz = N1 if d == 's' else N0; b.fan([(E0, Y(45.2), zz), (E0, Y(47.4), zz + q * O), (E0, Y(56.75), zz + q * O), (E0, Y(56.75), zz)], [(0, 1, 2), (0, 2, 3)], (-1, 0, 0), M)
        b.side(X1, N0, E0, N1, d).face(0, E0 - X1, Y(4.), Y(56.75), 0, M, pan)
    w = b.side(E0, N0, E1, N1, 'e'); s = w.p(1, 0)[2] > w.p(0, 0)[2]; end(w, (lambda z: z - N0) if s else (lambda z: N1 - z), N0, N1, O, O); b.extrude(rect(E1, 28.65, -1928.75, 33.87), Y(4.), Y(58.9), M, M, pan if not far else None)
    for z0, z1 in ((Z0, N0), (N1, Z1)): w = b.side(X0, z0, X1, z1, 'e'); w.face(0, w.L, Y(4.), Y(56.75), 0, M, pan)
    for r in (rect(X0 - O, Z0, X1, Z1), rect(X1, N0, E1, N1), rect(E0, N0 - O, E1, N0), rect(E0, N1, E1, N1 + O)): b.top(r, Y(55.7), 'roofwhite')
    out = cw([(X0 - O, Z0), (X1, Z0), (X1, N0), (E0, N0), (E0, N0 - O), (E1, N0 - O), (E1, N1 + O), (E0, N1 + O), (E0, N1), (X1, N1), (X1, Z1), (X0 - O, Z1)]); b.parapet(out, Y(55.7), 1.05, .3, M)
    b.extrude(rect(-1979.6, 19.4, -1969.6, 44.2), Y(55.7), Y(60.9), M, 'roofwhite'); b.extrude(rect(-1981., 25.3, -1967.6, 40.), Y(55.7), Y(61.8), M, 'roofwhite'); b.extrude(rect(-1977.9, 45., -1972.1, 52.5), Y(55.7), Y(58.), 'machine', 'machine')
    if not far: [b.bar((x, Y(59.6), z), (x2, Y(59.6), z2), .04, 'steel') for x, z, x2, z2 in ((-1978., 45., -1978., 52.5), (-1978., 52.5, -1972., 52.5), (-1972., 52.5, -1972., 45.))]
    # the podium: white over rose plaster
    pod = [(X0, 42.46), (X0, 62.08), (-1964.15, 62.08), (-1964.15, 55.), (E1, 47.6), (E1, 42.46)]
    for w in b.walls(pod): w.face(0, w.L, Y(10.6), Y(16.25), 0, M, Pat(2.6, 5.65, 0., .01, 0., .01, .05, cap=.03, capc=(.40, .375, .32)) if not far else None); w.face(0, w.L, Y(4.), Y(10.6), 0, 'hirose')
    b.top(pod, Y(15.95), 'roofwhite'); b.parapet(pod, Y(15.95), .3, .3, M); b.extrude([(-1964.16, 47.5), (-1964.16, 60.16), (E1, 52.58), (E1, 47.5)], Y(4.), Y(11.8), 'hirose', 'roofwhite')
    # the porch over the drive
    A, C, D, F = -2001.96, X0, 15.51, 44.17; p = rect(A, D, C, F)
    for w in b.walls(p):
        if w.n[0] > .5: continue
        w.face(0, w.L, Y(10.6), Y(16.6), 0, M, Pat(2.4, 6., 0., .01, 0., .01, .05, cap=.025, capc=(.42, .39, .33)) if not far else None); w.quad([(0, Y(9.7), -.35), (w.L, Y(9.7), -.35), (w.L, Y(10.6), -.35), (0, Y(10.6), -.35)], w.N(), 'histone')
    b.quad([(A, Y(10.6), D), (C, Y(10.6), D), (C, Y(10.6), F), (A, Y(10.6), F)], (0, -1, 0), 'slab', ao=.75); b.top(p, Y(16.4), 'roofwhite')
    [b.box(-2000.6, Y(4.), z, 1.1, 6.6, 1.5, 'histone') for z in (17.2, 30., 42.4)]
    w = b.side(X0 - 1, D, X0 + .06 - 1 + .94 - .1, F, 'w') if 0 else b.wall((X0 - .08, F), (X0 - .08, D)); w = w if w.n[0] < 0 else b.wall((X0 - .08, D), (X0 - .08, F)); w.face(0, w.L, Y(4.), Y(10.6), 0, 'histone', Pat(2.2, 6.6, .06, 2.14, .1, 5.4, .1, 0, 1, 2, room=3, glass=(.34, .38, .38), mirror=.14, frame=(.03, .028, .026), fw=.06, lit=1., cool=.05), None, 1)
    def logo(w, u, v, k):
        """The hotel's sign: a ringed H over the name; v is the foot of the letters."""
        B_ = 'hiblue'; w.text('Hilton', u, v, 1.42 * k, .12, .28, B_, 'DejaVu Serif')
        if far: return
        c = v + 2.95 * k; R = lambda a, d: [(u + a * math.cos(t), c + d * math.sin(t)) for t in [2 * math.pi * j / 28 for j in range(28)]]; w.band(R(1.66 * k, 1.1 * k), R(1.86 * k, 1.28 * k), .28, B_, closed=True); w.band(R(.62 * k, .42 * k), R(.80 * k, .56 * k), .28, B_, closed=True)
        [w.face(u + e - .2 * k, u + e + .2 * k, c - .55 * k, c + .85 * k, .27, B_) for e in (-.34 * k, .34 * k)]
    w = b.side(X0, Z0, X1, Z1, 's'); logo(w, abs(w.p(0, 0)[0] - -1983.7), Y(51.8), 1.05); w = b.side(A, D, C, F, 's'); logo(w, abs(w.p(0, 0)[0] - -1992.8), Y(12.25), 1.)
    if not far:
        w = b.wall((X0, 44.2), (X0, 62.08)); w = w if w.n[0] < 0 else b.wall((X0, 62.08), (X0, 44.2)); u = lambda z: abs(w.p(0, 0)[2] - z); w.box(u(51.) - 1., u(51.) + 1., Y(9.2), Y(10.3), 0, .12, 'hired'); w.text('AVIS', u(51.), Y(9.45), .6, .12, .15, 'white'); n = [(u(58.) + 2. * math.cos(t), Y(9.2) + .95 * math.sin(t)) for t in [2 * math.pi * j / 24 for j in range(24)]]; w.poly(n, .14, 'hiorange'); w.edge(n, 0, .14, 'dark'); w.text('Trofi', u(58.), Y(8.95), .75, .14, .17, 'hired', 'DejaVu Serif')
    b.P = [(x + .8, y, z + .4) for x, y, z in b.P]                                       # OSM's outline against the lidar edges

# 99 West on South Temple (2011). Seen: Slc promontory city creek.jpg and SLC PromontoryTower 04Oct2017.jpg (Commons category "99 West on South Temple"; the first one's camera solved: floors, bays, balconies measured), Salt Lake City, Utah (2021) - 007, 212, 217, 221 (CC BY-SA 4.0)
mat('wwbrick', (.50, .415, .285), .9, 'plaster', 2.4, course=.10, block=.32, joint=.010, js=.4, grime=.18, alt=(.45, .37, .25), var=.25); mat('wwstone', (.47, .41, .335), .85, 'plaster', 3., course=1.3, block=.9, joint=.012, js=.35, grime=.3); mat('wwband', (.60, .57, .49), .7, 'plaster', 3., grime=.15); mat('wwbalc', (.17, .215, .225), .16, 'none', 9., metal=.35, grime=.05); mat('wwdark', (.07, .065, .06), .45, 'metal', 2.)

def west99(b):
    """Tan brick with glass at its rounded corners, stacked balconies, and five setbacks up to a louvred crown."""
    M, S, W = 'wwbrick', 'wwstone', 'wwband'; b.m = M; b.small = .7; b.floodf = lambda x, y, z, n: .22 * math.exp(-max(y, 0) / 9.) + (.25 * max(0., 1. - abs(y - 106.) / 6.) if y > 100 else 0.); far = b.lod; Y = lambda h: h - 14.4; F = 3.254; B0 = 26.3; L = lambda k: Y(B0 + F * k)
    g = dict(glass=(.30, .42, .50), mirror=.30, frame=(.10, .10, .10), fw=.05, room=1, lit=.33, cool=.1, blinds=.25)
    P = dict(bay=lambda w: Pat(w, F, 0., w, .5, F, .08, 0, max(1, round(w / 1.5)), 1, **g), win=lambda w: Pat(w / 2, F, .2, w / 2 - .2, .55, 2.75, .22, 0, 1, 1, **g), one=lambda w: Pat(w, F, .15, w - .15, .55, 2.75, .22, 0, 1, 1, **g), wide=lambda w: Pat(w, F, .12, w - .12, .55, 2.8, .22, 0, 3, 2, **g), bal=lambda w: Pat(w, F, .15, w - .15, .06, 2.7, .7, 0, 3, 1, **g))
    N_ = dict(bay=1, win=2, one=1, wide=1, bal=1)
    def balcony(w, u0, u1, y, out=1.45):
        w.box(u0, u1, y - .28, y, 0, out, W, always=True, bottom=True)
        if far: return
        for o, m in ((out - .03, 0),): w.face(u0 + .03, u1 - .03, y + .08, y + 1.08, o, 'wwbalc'); w.quad([(u0 + .03, y + .08, o - .03), (u1 - .03, y + .08, o - .03), (u1 - .03, y + 1.08, o - .03), (u0 + .03, y + 1.08, o - .03)], w.N(0, 0, -1), 'wwbalc')
        for u, e in ((u0 + .03, -1), (u1 - .03, 1)): w.quad([(u, y + .08, 0), (u, y + .08, out), (u, y + 1.08, out), (u, y + 1.08, 0)], w.N(e, 0, 0), 'wwbalc'); w.quad([(u - e * .03, y + .08, 0), (u - e * .03, y + .08, out), (u - e * .03, y + 1.08, out), (u - e * .03, y + 1.08, 0)], w.N(-e, 0, 0), 'wwbalc')
        w.box(u0, u1, y + 1.06, y + 1.13, out - .06, out + .02, 'wwdark', bottom=False)
    def skin(p, q, items, k0, k1, top):
        """The wall from p to q (its outside to the left of nothing: chosen by the caller's order); items (kind, s0, s1) in metres from p."""
        w = b.wall(p, q); f = lambda s: w.L - s; at = 0.
        for t in sorted(items, key=lambda t: t[1]) + [('', w.L, w.L)]:
            if t[1] > at + .01: w.face(f(t[1]), f(at), L(k0), L(k1), 0, M)
            at = max(at, t[2]); kind = t[0].rstrip('*')
            if not kind: continue
            u0, u1 = f(t[2]), f(t[1]); w.face(u0, u1, L(k0), L(k1), 0, W if kind == 'bay' else M, P[kind]((u1 - u0)), N_[kind], k1 - k0)
            if kind == 'bal': [balcony(w, u0 - .1, u1 + .1, L(k) + .02) for k in range(k0 + (1 if k0 == 0 else 0), k1)]
            if kind in ('bal', 'win', 'wide') and not far: [w.box(u - .3, u + .3, L(k0), min(Y(top), L(k1) + .4), 0, .12, M, bottom=False, always=True) for u in (u0 - .45, u1 + .45) if .3 < u < w.L - .3]
        w.face(0, w.L, L(k1), Y(top), 0, M); return w
    def turn(cx, cz, r, a0, a1, k0, k1, top, n=5):
        """A round corner of glass, from the angle a0 to a1 (degrees, 0 east, 90 south)."""
        n = 2 if far else n; q = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
        for i in range(n): w = b.wall(q[i], q[i + 1]); w.face(0, w.L, L(k0), L(k1), 0, W, P['bay'](w.L), 1, k1 - k0); w.face(0, w.L, L(k1), Y(top), 0, M)
        return q
    # order of every wall: clockwise on the map seen from above (north wall from the west to the east, and so on)
    # north-west block
    r = 1.9; x0, x1, z0 = -1998.48, -1985.75, -551.03; T = 109.6
    turn(x0 + r, z0 + r, r, 180, 270, 0, 25, T); skin((x0 + r, z0), (x1 - 1.3, z0), [('bay', 0, .55), ('wide', 1.55, 4.05), ('bay', 5.1, 9.53)], 0, 25, T); turn(x1 - 1.3, z0 + 1.3, 1.3, 270, 360, 0, 25, T, 4); skin((x1, z0 + 1.3), (x1, -547.42), [('bay', 0, 2.31)], 0, 25, T)
    zs = -536.74; skin((x0, zs), (x0, z0 + r), [('bay', zs - z0 - r - 1.7, zs - z0 - r), ('bal', 4.6, 8.7), ('win', .75, 3.65)], 0, 25, T)
    up = [('win', .4, 3.3), ('win', 5.0, 7.9), ('bal*', 9.6, 13.2), ('win', 14.8, 17.7), ('win', 19.0, 21.9)]                                     # its west side over the lower block
    zz = -513.45; skin((x0, zz - 1.3), (x0, zs), [('bay', 0, 2.2), ('win', 3.4, 6.3), ('bal', 7.8, 11.4), ('win', 13., 15.9), ('win', 17.6, 20.5)], 22, 25, T); turn(x0 + 1.3, zz - 1.3, 1.3, 90, 180, 22, 25, T, 4); skin((x1 - .3, zz), (x0 + 1.3, zz), [('wide', 1.2, 3.8), ('win', 5., 7.8), ('bay', 9.0, 11.13)], 22, 25, T)
    # north-east block
    x2, x3, z1 = -1983.18, -1970.61, -549.73; T = 105.7
    turn(x2 + 1.3, z1 + 1.3, 1.3, 180, 270, 0, 24, T, 4); skin((x2 + 1.3, z1), (x3 - r, z1), [('bay', 0, 4.1), ('wide', 5.2, 7.7), ('bay', 8.82, 9.37)], 0, 24, T); turn(x3 - r, z1 + r, r, 270, 360, 0, 24, T); skin((x2, -547.42), (x2, z1 + 1.3), [('bay', 0, 1.)], 0, 24, T)
    ze = -534.95; skin((x3, z1 + r), (x3, ze), [('bay', 0, 1.7), ('bal', 3.2, 7.2), ('win', 8.6, 11.5)], 0, 24, T); zz = -513.6
    skin((x3, ze), (x3, zz - 1.3), [('win', 1., 3.9), ('win', 5.2, 8.1), ('bal', 9.6, 13.2), ('win', 14.4, 17.3), ('bay', 18., 20.05)], 22, 24, T); turn(x3 - 1.3, zz - 1.3, 1.3, 0, 90, 22, 24, T, 4); skin((x3 - 1.3, zz), (x2 + .3, zz), [('bay', 0, 2.2), ('win', 3.4, 6.3), ('wide', 7.4, 10.)], 22, 24, T)
    # the recess between them, and the lower block on the south with its own round bays
    skin((x1, -547.42), (x2, -547.42), [('win', .1, 2.45)], 0, 25, 109.6); T = 98.8; R = 1.8; xw, xe, zs1 = -1999.93, -1968.93, -511.74
    turn(xw + 1.3, zs + 1.3, 1.3, 180, 270, 0, 22, T, 4); turn(xw + R, zs1 - R, R, 90, 180, 0, 22, T); turn(xe - R, zs1 - R, R, 0, 90, 0, 22, T); turn(xe - 1.3, ze + 1.3, 1.3, 270, 360, 0, 22, T, 4)
    a = [('bay', 0, .4), ('bal', 1.7, 5.4), ('win', 6.2, 9.1), ('bal', 10., 14.), ('win', 14.9, 17.8)]; LW = (zs1 - R) - (zs + 1.3); LE = (zs1 - R) - (ze + 1.3)
    skin((xw, zs1 - R), (xw, zs + 1.3), a + [('bay', 18.0, LW)], 0, 22, T); skin((xe, ze + 1.3), (xe, zs1 - R), [(k, LE - q * LE / LW, LE - p_ * LE / LW) for k, p_, q in a + [('bay', 18.0, LW)]], 0, 22, T)
    skin((xe - R, zs1), (xw + R, zs1), [('bay', 0, .6), ('one', 1.6, 3.1), ('wide', 4.2, 6.8), ('win', 8.2, 11.1), ('bal', 12.2, 16.2), ('one', 17.2, 18.7), ('wide', 19.8, 22.4), ('one', 23.8, 25.3), ('bay', 26.8, xe - xw - 2 * R)], 0, 22, T)
    b.top([(xw, zs1), (xe, zs1), (xe, ze), (xw, zs)], Y(98.3), 'roofwhite'); b.top(rect(x0, z0, x1, -513.45), Y(109.), 'roofwhite'); b.top(rect(x2, z1, x3, -513.6), Y(105.1), 'roofwhite')
    # the two curved storeys, each set back
    curve = lambda zc, h, m, e, n: [(m, zc - h + 2 * h * i / n) for i in range(n + 1)]
    def ring(hx, hz, bow, xm, zm, n=8):
        n = 4 if far else n; E = [(xm + hx - bow + bow * (1 - (2 * i / n - 1) ** 2), zm - hz + 2 * hz * i / n) for i in range(n + 1)]; return E, [(2 * xm - x, z) for x, z in E[::-1]]
    E, Wd = ring(12.75, 15.97, 2.05, -1984.55, -531.46); Q = E + Wd; pw = Pat(4., F, .7, 3.3, .75, 2.75, .25, 0, 3, 1, **g)
    y0, y1 = Y(98.8), Y(117.8)
    for i in range(len(Q)):
        w = b.wall(Q[i], Q[(i + 1) % len(Q)]); m = 1 if w.L < 10 and not far else max(1, round(w.L / 4.1)); w.face(0, w.L, y0, L(25) - .3, 0, M); w.face(0, w.L, L(25) - .3, L(28) - .3, 0, M, pw, m, 3); w.face(0, w.L, L(28) - .3, y1, 0, M)
        if not far and w.L < 10: w.box(-.35, .35, y0, y1 - .5, 0, .14, M, bottom=False)
        side = i // 9; j = i % 9
        if not far and w.L < 10 and (side == 0 and j in (2, 5) or side == 1 and j in (2, 6)): [balcony(w, .5, w.L - .5, L(k) - .28, 1.3) for k in (26, 27)]
    b.moulding(Q, y1 - .5, [(0, 0), (.18, .1), (.18, .5), (0, .5)], W); b.top(Q, y1 - .05, 'roofwhite')
    E, Wd = ring(11.3, 14.23, 1.9, -1984.53, -531.54); Q = E + Wd; lv = Pat(3.6, 5.2, .65, 2.95, .1, 4.9, .18, 0, 2, 7, glass=(.22, .40, .38), mirror=.22, frame=(.33, .38, .34), fw=.13, lit=0., blinds=0.)
    for i in range(len(Q)):
        w = b.wall(Q[i], Q[(i + 1) % len(Q)]); m = 1 if w.L < 10 and not far else max(1, round(w.L / 3.7)); w.face(0, w.L, y1 - .1, Y(118.2), 0, W); w.face(0, w.L, Y(118.2), Y(123.4), 0, W, lv, m, 1); w.face(0, w.L, Y(123.4), Y(125.), 0, W)
    b.moulding(Q, Y(124.3), [(0, 0), (.25, .15), (.25, .7), (0, .7)], W); core = [(-1977.1, -543.85), (-1992.12, -543.63), (-1993.18, -536.89), (-1993.25, -532.02), (-1992.5, -523.62), (-1991.6, -519.5), (-1977.02, -519.58), (-1974.92, -529.1), (-1974.92, -533.52), (-1975.67, -538.38)]
    b.top(Q, Y(124.95), 'roofwhite', [core])
    for w in b.walls(core): w.face(0, w.L, Y(124.9), Y(129.), 0, W); w.quad([(0, Y(122.6), -.35), (w.L, Y(122.6), -.35), (w.L, Y(129.), -.35), (0, Y(129.), -.35)], w.N(0, 0, -1), W)
    b.top(core, Y(122.6), 'roofwhite'); b.parapet(core, Y(125.02), 3.98, .35, W); b.extrude(rect(-1984.6, -536.5, -1976.8, -531.), Y(122.5), Y(128.), 'machine', 'machine'); b.extrude(rect(-1986.2, -531., -1983.2, -521.), Y(122.5), Y(130.), 'machine', 'machine')
    # the stone foot, a hand wider than the tower
    e = .35; ft = lambda *q: [(x, z) for x, z in q]; H0, H1 = Y(12.6), Y(B0)
    arc = lambda cx, cz, r, a0, n=4: [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]; ra = r + e; na = 2 if far else 4
    base = arc(x0 + r, z0 + r, ra, 180, na) + arc(x1 - 1.3, z0 + 1.3, 1.3 + e, 270, na) + [(x1 + e, -547.42 - e), (x2 - e, -547.42 - e)] + arc(x2 + 1.3, z1 + 1.3, 1.3 + e, 180, na) + arc(x3 - r, z1 + r, ra, 270, na) + [(x3 + e, ze - e)] + arc(xe - 1.3, ze + 1.3, 1.3 + e, 270, na) + arc(xe - R, zs1 - R, R + e, 0, na) + arc(xw + R, zs1 - R, R + e, 90, na) + arc(xw + 1.3, zs + 1.3, 1.3 + e, 180, na) + [(x0 - e, zs - e)]
    gg = {**g, 'room': 3, 'lit': .85, 'mirror': .2, 'cool': .1, 'blinds': 0.}; hh = lambda a, c, w, u, v: None
    for i in range(len(base)):
        w = b.wall(base[i], base[(i + 1) % len(base)])
        if w.L < .02: continue
        big = w.L > 5; n = round(w.L / 4.2) if big else 1; m = w.L / n; o = .75 if big else 0.; small = w.L < 1.3 or (w.L < 5 and w.L > 1.3 and False)
        if w.L > 1.3 and not big and w.L < 2.9 and abs(w.n[1]) + abs(w.n[0]) < 1.01: w.face(0, w.L, H0, H1, 0, S); continue
        px = 2 if big else 1; w.face(0, w.L, H0, Y(14.4), 0, S); w.face(0, w.L, Y(14.4), Y(19.3), 0, S, Pat(m, 4.9, o, m - o, .12, 4.3, .4, 0, px, 1, **gg), n, 1); w.face(0, w.L, Y(19.3), Y(23.1), 0, S, Pat(m, 3.8, o, m - o, .1, 1.45, .35, 0, px, 1, **{**gg, 'lit': .4}), n, 1); w.face(0, w.L, Y(23.1), H1, 0, S, Pat(m, 3.2, o, m - o, .1, 2.25, .3, 0, px, 1, **g), n, 1)
        if big and not far:
            for k in range(n + 1):
                u = min(max(m * k, .35), w.L - .35); w.box(u - .35, u + .35, H0, H1 - .3, 0, .2, S, bottom=False); w.box(u - .05, u + .05, Y(16.2), Y(25.4), .24, .32, 'wwdark')
            for k in range(n): w.box(m * k + .6, m * (k + 1) - .6, Y(18.72), Y(19.32), -.1, .06, 'wwdark'); w.box(m * k + .5, m * (k + 1) - .5, Y(17.35), Y(17.45), 0, 1.1, 'wwdark') if k % 2 == 0 else None
    b.top(base, H1, S); b.moulding(base, H1 - .25, [(0, 0), (.1, .05), (.1, .25), (0, .25)], S)
    if not far: w = b.wall((-1981., z1 - e), (-1975.6, z1 - e)); w.box(1.2, 4.6, H0, Y(20.6), 0, 1., S, bottom=False); w.box(.9, 4.9, Y(20.6), Y(21.1), 0, 1.3, S); w.box(1.9, 3.9, Y(14.4), Y(18.), 1., 1.03, 'wwdark'); w.text('99', 2.9, Y(19.2), .7, 1., 1.05, 'wwdark', 'DejaVu Serif')
    b.P = [(x + 1.05, y, z + .5) for x, y, z in b.P]                                    # OSM's outline against the lidar edges

# World Trade Center at City Creek (Eagle Gate Tower, 1986). Seen: World Trade Center at City Creek - Salt Lake City, Utah - 14 July 2024.jpg (CC0: crown and bays), Slc world trade center.jpg (CC BY-SA 3.0) and Eagle Gate Tower - panoramio.jpg (north and west side, porch), Key Bank Tower and Eagle Gate Plaza.jpg (CC BY 2.0: terraces, night)
mat('wtstone', (.41, .27, .205), .82, 'plaster', 3., course=3.87, block=3., joint=.02, js=.45, grime=.15); mat('wtbase', (.225, .160, .134), .82, 'plaster', 3., grime=.25); mat('wtsign', (.70, .70, .68), .5, 'none', 9.); kit.GLOW.add('wtsign'); mat('wtdeep', (.17, .11, .085), .85, 'plaster', 3.); mat('wtroof', (.46, .265, .18), .8, 'roof', 4., grime=.2)

def wtc(b):
    """A gabled spine between two flat-topped slabs, all close stone fins and dark glass, on a porch to the north and terraces to the east."""
    M, S, D = 'wtstone', 'wtbase', 'wtdeep'; b.m = M; b.small = .75; b.floodf = lambda x, y, z, n: .16 * math.exp(-max(y, 0) / 7.); far = b.lod; Y = lambda h: h - 22.7; F = 3.873; T0, T1 = 33.1, 98.95
    g = dict(glass=(.115, .11, .13), mirror=.26, frame=(.075, .06, .055), fw=.045, room=0, lit=.42, cool=.25, blinds=.3); dk = dict(g, mirror=.12, lit=.8, room=3, cool=.1)
    pane = lambda wd, px, d=.05: Pat(wd, F, 0, wd, 0, F, d, 0, px, 2, **g); flute = Pat(.26, 1.3, 0., .01, 0., .01, .05, cap=.10, capc=(.13, .085, .065))
    def disc(w, u, v, r, o=0.):
        if far: return
        w.face(u - r * 1.15, u + r * 1.15, v - r * 1.15, v + r * 1.15, o + .012, D); w.disc(u, v, r, o + .012, o + .14, M, 14)
    def frieze(w, a, c, seq, v0, v1, o=0., cw_=1.35):
        """Discs and fluted panels along a band; seq like 'cFcFc', '-' a gap."""
        if far: return
        k = {'c': cw_, '-': .5}; rest = (c - a - sum(k.get(q, 0) for q in seq)) / max(1, seq.count('F')); u = a; m = (v0 + v1) / 2
        for q in seq:
            d = k.get(q, rest)
            if q == 'c': disc(w, u + d / 2, m, cw_ * .40, o)
            if q == 'F': w.face(u + .2, u + d - .2, m - cw_ * .46, m + cw_ * .46, o + .012, M, flute)
            u += d
    def strips(w, n, seq):
        """One side of a slab: n bays of glass between fins."""
        e = (w.L - 1.5 * n) / 2; q = [(0, e + .21)] + [(e + 1.5 * k - .21, e + 1.5 * k + .21) for k in range(1, n)] + [(w.L - e - .21, w.L)]; w.face(0, w.L, Y(102.7), Y(105.05), 0, M); frieze(w, .3, w.L - .3, seq, Y(102.75), Y(104.85))
        if far:
            p = Pat(1.5, F, .21, 1.29, 0, F, .45, 0, 1, 2, **g); w.face(0, e, Y(T0), Y(102.7), 0, M); w.face(w.L - e, w.L, Y(T0), Y(102.7), 0, M); w.face(e, w.L - e, Y(T0), Y(T1), 0, M, p, n, 17); w.face(e, w.L - e, Y(T1), Y(102.7), 0, M, Pat(1.5, 3.75, .21, 1.29, 2.1, 3.75, .3, **g), n, 1); return
        w.face(e, w.L - e, Y(T0), Y(T1), -.5, M, pane(1.5, 1), n, 17); w.face(e, w.L - e, Y(T1), Y(101.05), -.16, M); w.face(e, w.L - e, Y(101.05), Y(102.7), -.5, M, Pat(1.5, 1.65, 0, 1.5, 0, 1.65, .05, **g), n, 1)
        w.quad([(e, Y(T1), -.5), (w.L - e, Y(T1), -.5), (w.L - e, Y(T1), -.16), (e, Y(T1), -.16)], (0, -1, 0), M, ao=.6); w.quad([(e, Y(101.05), -.5), (w.L - e, Y(101.05), -.5), (w.L - e, Y(101.05), -.16), (e, Y(101.05), -.16)], (0, 1, 0), M); w.quad([(e, Y(102.7), -.5), (w.L - e, Y(102.7), -.5), (w.L - e, Y(102.7), 0), (e, Y(102.7), 0)], (0, -1, 0), M, ao=.6)
        for i, (a, c) in enumerate(q):
            w.face(a, c, Y(T0), Y(102.7), 0, M)
            for u, x, on in ((a, -1, i > 0), (c, 1, i < n)):
                if on: w.quad([(u, Y(T0), -.5), (u, Y(T0), 0), (u, Y(102.7), 0), (u, Y(102.7), -.5)], w.N(x, 0, 0), M, None, None, [.6, 1., 1., .6])
    x0, x1, x2, x3 = -1634.32, -1621.45, -1608.94, -1596.34; zn, zs, cn, cs = -547.8, -508.36, -551.66, -501.24
    step = lambda x, z, sx, sz: [(x, z + sz * 1.14), (x + sx * .49, z + sz * 1.14), (x + sx * .49, z + sz * .57), (x + sx * 1.0, z + sz * .57), (x + sx * 1.0, z)]
    W = step(x0, zn, 1, 1) + [(x1, zn), (x1, zs)] + step(x0, zs, 1, -1)[::-1]; E = [(x2, zn)] + step(x3, zn, -1, 1)[::-1] + step(x3, zs, -1, -1) + [(x2, zs)]
    if far: W, E = rect(x0, zn, x1, zs), rect(x2, zn, x3, zs)
    for P in (W, E):
        for w in b.walls(P):
            if abs(w.p(0, 0)[0] - x1) < .1 and abs(w.p(w.L, 0)[0] - x1) < .1 or abs(w.p(0, 0)[0] - x2) < .1 and abs(w.p(w.L, 0)[0] - x2) < .1: continue
            if w.L > 20: strips(w, 24, 'cFcFc-cFc-cFcFc')
            elif w.L > 5: strips(w, 7, 'cFcFc')
            else: w.face(0, w.L, Y(T0), Y(105.05), 0, M)
        b.top(P, Y(104.45), 'roofwhite'); b.parapet(P, Y(104.45), .6, .4, M)
    # the spine
    H = x2 - x1; RZ = lambda u: 114.6 + 2.95 * (1 - abs(u - H / 2) / (H / 2)); st = [(1.3, 3.9, 2), (4.3, 8.21, 3), (8.61, 11.21, 2)]
    for q in 'ns':
        w = b.side(x1, cn, x2, cs, q); L = w.L; dep = 0 if far else -.35; tp = lambda u, i: RZ(u) - (4.5 if i != 1 else 3.6); at = 0; lo = Y(T0 if q == 'n' else 21.5); f1 = Y(T0 + .1)
        if q == 's': w.face(0, L, lo, f1, 0, S)
        for i, (a, c, px) in enumerate(st):
            m = (a + c) / 2; tops_ = [(c, Y(tp(c, i)))] + ([(m, Y(tp(m, i)))] if i == 1 else []) + [(a, Y(tp(a, i)))]; w.poly([(at, f1), (a, f1), (a, Y(tp(a, i))), (a, Y(RZ(a))), (at, Y(RZ(at)))], 0, M); w.poly([(a, f1), (c, f1)] + tops_, dep, M, pat=pane(c - a, px), uv0=(a, f1)); w.poly(ccw(tops_[::-1] + [(c, Y(RZ(c)))] + ([(m, Y(RZ(m)))] if i == 1 else []) + [(a, Y(RZ(a)))]), 0, M); at = c
            if not far: w.edge([(a, f1), (c, f1)] + tops_, dep, 0, M, True, .7)
        w.poly([(at, f1), (L, f1), (L, Y(RZ(L))), (at, Y(RZ(at)))], 0, M)
        if not far: [w.box(u - .12, u + .12, f1, Y(RZ(u) - 4.2), 0, .22, M, bottom=False) for u in (.8, 4.1, 8.41, L - .8)]
        w.quad([(0, Y(RZ(0)), 0), (H / 2, Y(RZ(H / 2)), 0), (H / 2, Y(RZ(H / 2)), -1.1), (0, Y(RZ(0)), -1.1)], None, 'wtroof'); w.quad([(H / 2, Y(RZ(H / 2)), 0), (H, Y(RZ(H)), 0), (H, Y(RZ(H)), -1.1), (H / 2, Y(RZ(H / 2)), -1.1)], None, 'wtroof'); w.poly([(0, Y(113.8)), (H, Y(113.8)), (H, Y(RZ(H))), (H / 2, Y(RZ(H / 2))), (0, Y(RZ(0)))], -1.1, M) if 0 else None
        i_ = b.side(x1, cn + 1.1, x2, cs - 1.1, 's' if q == 'n' else 'n'); i_.poly([(0, Y(113.8)), (H, Y(113.8)), (H, Y(RZ(H))), (H / 2, Y(RZ(H / 2))), (0, Y(RZ(0)))], 0, M)
    b.gableroof(x1, cn + 1.1, x2, cs - 1.1, Y(113.95), 2.95, 'z', 'wtroof', None, ends=False)
    for q, x in (('w', x1), ('e', x2)):
        w = b.side(x1, cn, x2, cs, q); south = lambda z: abs(w.p(0, 0)[2] - z); a, c = sorted((south(zn), south(zs))); w.face(a, c, Y(104.), Y(113.95), 0, M)
        for (z0, z1), out in (((cn, zn), cn), ((zs, cs), cs)):
            u0, u1 = sorted((south(z0), south(z1))); near = south(out) < (u0 + u1) / 2; X = (lambda t: u0 + t) if near else (lambda t: u1 - t); d = u1 - u0; lo = Y(T0 if out == cn else 21.5)
            for t0, t1, h in ((0, 1.05, 0), (2.2, 2.5, 0), (3.6, d, 0)): w.face(min(X(t0), X(t1)), max(X(t0), X(t1)), lo, Y(110.7), 0, M)
            for t0, t1 in ((1.05, 2.2), (2.5, 3.6)):
                k0, k1 = sorted((X(t0), X(t1))); w.face(k0, k1, Y(T0), Y(110.7), 0 if far else -.3, M, pane(t1 - t0, 1), 1, 20); w.face(k0, k1, lo, Y(T0), 0, S)
                if not far: [w.quad([(k, Y(T0), -.3), (k, Y(T0), 0), (k, Y(110.7), 0), (k, Y(110.7), -.3)], w.N(e, 0, 0), M, ao=.7) for k, e in ((k0, 1), (k1, -1))]; w.quad([(k0, Y(110.7), -.3), (k1, Y(110.7), -.3), (k1, Y(110.7), 0), (k0, Y(110.7), 0)], (0, -1, 0), M, ao=.6)
            w.face(u0, u1, Y(110.7), Y(113.95), 0, M); w.face(u0 + .5, u1 - .3, Y(110.95), Y(113.6), .012, M, flute) if not far else None
            k0, k1 = sorted((X(0), X(1.1))); w.quad([(k0, Y(113.95), 0), (k1, Y(113.95), 0), (k1, Y(114.6), 0), (k0, Y(114.6), 0)], w.N(), M)
        if not far:
            u = south(zn) + (3.2 if south(zs) > south(zn) else -3.2); w.face(u - 1.2, u + 1.2, Y(105.1), Y(107.4), .012, M, Pat(2.4, 2.3, .2, 2.2, .1, 2.2, .3, **g), 1, 1)
    # the foot. North: a porch of fluted piers under a band; the band runs on round the west side
    px, pz = x0 - .5, cn - .4; ex, ez = x3, zn + .4; B0, B1 = 31.5, 34.2; band = [(px + .8, pz), (ex, pz), (ex, ez)]
    foot_ = [(px + .8, pz), (ex, pz), (ex, cs + 3), (px, zs), (px, pz + .8), (px + .8, pz + .8)]
    w = b.wall((px + .8, pz), (ex, pz)); w = w if w.n[1] < 0 else b.wall((ex, pz), (px + .8, pz)); L = w.L; w.face(0, L, Y(B0), Y(B1), 0, S); a_, b_ = COL; seq = [0, a_, 2 * a_, 2 * a_ + b_, 3 * a_ + b_, 3 * a_ + 2 * b_, 4 * a_ + 2 * b_, 5 * a_ + 2 * b_]; k = (L - 2.4) / seq[-1]; C = [1.2 + v * k for v in seq]; w.quad([(0, Y(B0), -4.6), (L, Y(B0), -4.6), (L, Y(B0), 0), (0, Y(B0), 0)], (0, -1, 0), S, ao=.55)
    w.face(0, L, Y(21.5), Y(24.6), -4.6, D); w.face(0, L, Y(24.6), Y(B0), -4.6, D, Pat(L / 16, 6.9, .1, L / 16 - .1, .1, 6.8, .1, 0, 2, 4, **dk), 16, 1)
    for i, u in enumerate(C):
        w.box(u - .95, u + .95, Y(21.5), Y(B0), -1.9, 0, S, top=0, bottom=False, always=True); w.quad([(u - .95, Y(21.5), -1.9), (u + .95, Y(21.5), -1.9), (u + .95, Y(B0), -1.9), (u - .95, Y(B0), -1.9)], w.N(0, 0, -1), S)
        if far: continue
        w.face(u - .55, u + .55, Y(25.2), Y(B0 - .5), .012, S, Pat(.22, 6., 0., .01, 0., .01, .05, cap=.09, capc=(.13, .085, .065))); disc(w, u, Y(32.8), .68)
        w.box(u - .6, u + .6, Y(21.5), Y(B0), -4.6, -3.7, S, top=0, bottom=False)
        if i < 7 and C[i + 1] - u > 4.: w.face(u + 1.25, C[i + 1] - 1.25, Y(32.1), Y(33.5), .012, S, flute)
    w = b.wall((ex, pz), (ex, zn)); w = w if w.n[0] > 0 else b.wall((ex, zn), (ex, pz)); w.face(0, w.L, Y(B0), Y(B1), 0, S)
    w = b.wall((px + .8, pz), (px + .8, pz + .8)); w = w if w.n[0] < 0 else b.wall((px + .8, pz + .8), (px + .8, pz)); w.face(0, w.L, Y(B0), Y(B1), 0, S); w = b.wall((px + .8, pz + .8), (px, pz + .8)); w = w if w.n[1] < 0 else b.wall((px, pz + .8), (px + .8, pz + .8)); w.face(0, w.L, Y(21.5), Y(B1), 0, S)
    def storey(w, n, lo, windows=1.3, top=B1, pil=True, u0=0., deep=.35):
        """A closed side: band, a strip of windows between pilasters, plain wall below."""
        t = top - 2.7; w.face(0, w.L, Y(t), Y(top), 0, S)
        if w.L < 2.2: w.face(0, w.L, Y(lo), Y(t), 0, S); return
        if t - windows > lo + .05: w.face(0, w.L, Y(lo), Y(t - windows), 0, S)
        m = w.L / n; q = Pat(m / 4, windows, .05, m / 4 - .05, 0, windows, .1, **g) if pil else Pat(m / 4, windows, .16, m / 4 - .16, 0, windows, .3, **g); w.face(0, w.L, Y(max(lo, t - windows)), Y(t), 0 if far else -deep, D if pil else S, q, 4 * n, 1)
        if far: return
        w.quad([(0, Y(t), -deep), (w.L, Y(t), -deep), (w.L, Y(t), 0), (0, Y(t), 0)], (0, -1, 0), S, ao=.55); w.quad([(0, Y(t - windows), -deep), (w.L, Y(t - windows), -deep), (w.L, Y(t - windows), 0), (0, Y(t - windows), 0)], (0, 1, 0), S)
        for j in range(n + 1) if pil else (0, n): u = min(max(m * j, .55), w.L - .55); w.box(u - .55, u + .55, Y(max(lo, t - windows)), Y(t), -deep, .0, S, top=0, bottom=False)
        if pil:
            for j in range(n + 1): u = min(max(m * j, .55), w.L - .55); w.face(u - .4, u + .4, Y(25.), Y(t - .3), .012, S, Pat(.2, 6., 0., .01, 0., .01, .05, cap=.08, capc=(.13, .085, .065))); w.disc(u, Y(top - 1.3), .42, 0, .1, D, 12)
    w = b.wall((px, pz + .8), (px, zs)); w = w if w.n[0] < 0 else b.wall((px, zs), (px, pz + .8)); storey(w, 6, 21.5, 2.5)
    w = b.wall((px, zs), (x1, zs)); w = w if w.n[1] > 0 else b.wall((x1, zs), (px, zs)); w.face(0, w.L, Y(21.5), Y(B1), 0, S)
    for r in (rect(px, pz + .8, x1, zn), rect(px + .8, pz, ex, pz + .8), rect(x2, pz + .8, ex, zn), rect(px, zn, x0 + .1, zs)): b.top(r, Y(33.9), 'roofwhite')
    # east: three terraces, stepping back to the south-west corner
    t1 = [(-1596.3, zn), (-1586.64, zn), (-1586.64, -542.5), (-1577., -542.5), (-1577., -537.66), (-1567.15, -537.66), (-1567.15, -532.84), (-1557.78, -532.84), (-1557.78, -509.2), (-1596.3, -509.2)]
    t2 = [(-1596.3, -542.48), (-1586.72, -542.48), (-1586.72, -537.66), (-1576.96, -537.66), (-1576.96, -532.84), (-1567.2, -532.84), (-1567.2, -509.2), (-1596.3, -509.2)]
    t3 = [(-1596.3, -537.6), (-1586.74, -537.6), (-1586.74, -532.84), (-1577., -532.84), (-1577., -509.2), (-1596.3, -509.2)]
    for i, (P, lo, top) in enumerate(((t1, 21.3, 34.2), (t2, 33.1, 38.2), (t3, 37.05, 42.2))):
        for w in b.walls(P):
            if abs(w.p(0, 0)[0] + 1596.3) < .1 and abs(w.p(w.L, 0)[0] + 1596.3) < .1: continue
            if w.n[1] > .5: w.face(0, w.L, Y(lo), Y(top), 0, S); continue        # to the south smooth and closed
            if i == 0 and w.n[0] > .5 and w.L > 20:                              # State Street: one long window high up, an open ground floor in the south half
                L = w.L; y_, wy0, wy1, oy = Y(top), 5.7, 7.75, 4.4; w.face(0, 3.2, Y(lo), y_, 0, S); w.face(L - .5, L, Y(lo), y_, 0, S); w.face(3.2, L - .5, wy1, y_, 0, S); w.face(3.2, L - .5, oy, wy0, 0, S); w.face(12., L - .5, Y(lo), oy, 0, S); d = 0 if far else -.5
                w.face(3.2, L - .5, wy0, wy1, d, D, Pat((L - 3.7) / 13, wy1 - wy0, .03, None, .03, None, .04, 0, 1, 1, **{**g, 'glass': (.30, .36, .40), 'mirror': .42}), 13, 1); w.face(3.2, 12., Y(lo), oy, 0 if far else -3., D, Pat(2.2, oy - Y(lo), .06, 2.14, 1.4, oy - Y(lo) - .1, .05, 0, 1, 1, **dk), 4, 1)
                if not far:
                    for a, c, v0, v1, dd in ((3.2, L - .5, wy0, wy1, -.5), (3.2, 12., Y(lo), oy, -3.)):
                        w.quad([(a, v1, dd), (c, v1, dd), (c, v1, 0), (a, v1, 0)], (0, -1, 0), S, ao=.55); w.quad([(a, v0, dd), (c, v0, dd), (c, v0, 0), (a, v0, 0)], (0, 1, 0), S) if v0 > 1 else None
                        for u, k in ((a, 1), (c, -1)): w.quad([(u, v0, dd), (u, v1, dd), (u, v1, 0), (u, v0, 0)], w.N(k, 0, 0), S, ao=.7)
                    w.box(7.3, 7.9, Y(lo), oy, -.7, -.1, S, bottom=False, top=False); w.text('HCA', 2.9, 9.35, .8, .02, .1, 'wtsign', 'Arial', 'black', simp=.03); w.text('Healthcare', 2.9, 8.85, .36, .02, .06, 'wtsign', 'Arial', 'bold', simp=.05)
                continue
            storey(w, max(1, round(w.L / 4.8)), lo, 1.3, top, pil=False)
        b.top(P, Y(top - 1.1), 'roofwhite', [t2] if 0 else ()); b.parapet(P, Y(top - 1.1), 1.1, .35, S)
    b.extrude(rect(-1592., -531., -1588., -521.), Y(41.), Y(42.6), 'machine', 'machine')
    b.P = [(x + .85, y, z + .45) for x, y, z in b.P]
COL = (5.9, 2.54)

# The Worthington (2024). Seen: The Worthington, SLC, UT, west side 2024-09-01.jpg (CC BY-SA 4.0; its west front rectified: every window, floor and balcony measured), driving videos ypB8tCnoslk 1477-1486 s (south front, louvred base), iUR8QeqjAe0 2592-2618 s
mat('wocop', (.37, .185, .09), .48, 'metal', 2.6, metal=.25, grime=.1); mat('wocopflute', (.33, .13, .06), .7, 'plaster', 3., grime=.15); mat('wogreen', (.045, .062, .062), .6, 'metal', 2.6, grime=.1); mat('woslate', (.075, .085, .09), .55, 'metal', 2.6, grime=.1); mat('worail', (.15, .155, .16), .4, 'metal', 2., metal=.3, grime=.05); mat('woglass', (.22, .30, .33), .12, 'none', 9., metal=.35, grime=.05)

def worthington(b):
    """A slab of 31 floors: copper grid with scattered windows to the west, plain blue glass to the south, open terrace under its south end; eleven floors beside it, a louvred base."""
    C, S, G = 'wocop', 'woslate', 'wogreen'; b.m = C; b.small = .7; b.floodf = lambda x, y, z, n: .12 * math.exp(-max(y, 0) / 6.); far = b.lod; F = 3.086
    g = dict(glass=(.22, .36, .55), mirror=.42, frame=(.05, .055, .06), fw=.05, room=1, lit=.35, cool=.15, blinds=.25); Zp = lambda px: 85 + (px - 85) / 21.69
    x0, x1, zn, zs, x2, zm = -1277.3, -1255.15, 82.13, 132.1, -1229.17, 111.41; ZN, ZS = 84.3, 129.25; IN = 2.; LOW = [14.9 + 2.943 * k for k in range(8)]; lay = {}
    lay['T'] = [(94, 144, 2), (172, 197, 1), (225, 302, 3), (330, 355, 1), (383, 450, 3), (478, 543, 0), (568, 633, 0), (661, 728, 3), (757, 780, 1), (808, 886, 3), (914, 939, 1), (966, 1018, 2)]
    lay['C'] = [(94, 144, 2), (172, 197, 1), (225, 302, 3), (330, 355, 1), (385, 452, 0), (478, 555, 3), (583, 634, 2), (662, 730, 0), (757, 780, 1), (808, 886, 3), (914, 939, 1), (966, 1018, 2)]
    lay['D'] = [(94, 146, 2), (172, 224, 2), (252, 304, 2), (331, 357, 1), (385, 452, 0), (478, 530, 2), (557, 636, 3), (662, 730, 0), (757, 780, 1), (808, 861, 2), (888, 939, 2), (966, 1018, 2)]
    lay['E'] = [(94, 120, 1), (147, 200, 2), (227, 304, 3), (331, 357, 1), (385, 452, 0), (478, 556, 3), (584, 636, 2), (662, 730, 0), (757, 780, 1), (808, 887, 3), (914, 966, 2), (993, 1018, 1)]
    lay['H'] = [(95, 226, 5), (253, 357, 4), (385, 452, 3), (478, 530, 2), (557, 636, 3)]
    def slab(w, u0, u1, y, out, back=0.):
        """A balcony: slab and rail."""
        if far: return
        w.box(u0, u1, y - .22, y, -back, out, S, always=True); w.face(u0, u1, y + .1, y + 1.05, out - .03, 'worail', rail); w.quad([(u0, y + .1, out - .06), (u1, y + .1, out - .06), (u1, y + 1.05, out - .06), (u0, y + 1.05, out - .06)], w.N(0, 0, -1), 'worail')
        for u, e in ((u0 + .02, -1), (u1 - .02, 1)): w.quad([(u, y + .1, -back), (u, y + .1, out), (u, y + 1.05, out), (u, y + 1.05, -back)], w.N(e, 0, 0), 'worail', rail)
    rail = Pat(.14, .95, 0., .01, 0., .01, .05, cap=.03, capc=(.05, .05, .055), top=.05)
    w = b.wall((x0, zn), (x0, zs)); w = w if w.n[0] < 0 else b.wall((x0, zs), (x0, zn)); U = lambda z: abs(w.p(0, 0)[2] - z); fl = lambda a, c: sorted((U(a), U(c)))
    def grid(name, v0, v1, f, z0=ZN, z1=ZS, sill=.30, head=.20, pat=None):
        """Rows of one arrangement, f floors from v0 to v1, on the west front between z0 and z1."""
        H = (v1 - v0) / f; at = z0
        for a, c, n in lay[name] + [(None, None, None)]:
            a, c = (Zp(a), Zp(c)) if a is not None else (z1, z1)
            if a >= z1 - .01: a = c = z1
            if a > at + .01: w.face(*fl(at, a), v0, v1, 0, C)
            if c <= a: at = max(at, c); break
            u0, u1 = fl(a, c); L = u1 - u0
            if n: w.face(u0, u1, v0, v1, 0, C, Pat(L, H, 0, L, sill, H - head, .14, 0, n, 1, **g), 1, f)
            else:
                w.face(u0, u1, v0, v1, 0, S, Pat(L, H, .03, L - .03, .22, H - .16, 1.5, 0, 2, 1, **{**g, 'mirror': .1, 'glass': (.14, .16, .18)}), 1, f)
                if not far: [w.face(u0 + .05, u1 - .05, v0 + H * k + .22, v0 + H * k + 1.25, .015, 'worail', rail) for k in range(f)]
            at = c
        if at < z1 - .01: w.face(*fl(at, z1), v0, v1, 0, C)
    L_ = lambda k: 96.3 - F * k                                                         # floor lines, from the top
    grid('T', L_(0), 100.65, 1, head=.75); grid('T', L_(1), L_(0), 1); grid('C', L_(2), L_(1), 1); grid('D', L_(5), L_(2), 3); grid('E', L_(8), L_(5), 3); grid('D', L_(11), L_(8), 3); grid('E', L_(14), L_(11), 3); grid('D', L_(16), L_(14), 2); grid('E', L_(17), L_(16), 1)
    zt, zo = Zp(735), Zp(905); V0, V1, V2 = 35.9, L_(18), L_(17); grid('E', V1, V2, 1, z1=zt); w.face(*fl(zt, zo), V1, V2, 0, S, Pat(1.12, V2 - V1, .04, 1.08, .3, V2 - V1 - .15, .1, 0, 1, 1, **g), 7, 1)
    zg, zh = Zp(661), Zp(762); grid('H', V0, V1, 1, z1=zg, sill=.35, head=.5); w.face(*fl(zg, zh), V0, V1, 0, S, Pat(1.16, V1 - V0, .04, 1.12, .3, V1 - V0 - .5, .1, 0, 1, 1, **g), 4, 1)
    for k in range(7): grid('E' if k % 2 == 0 else 'D', LOW[k], LOW[k + 1], 1, z1=zt - .02, sill=.3, head=.25)
    grid('H', LOW[7], V0, 1, z1=zt - .02) if 0 else w.face(*fl(ZN, zt - .02), LOW[7], V0, 0, C); w.face(*fl(ZN, zt), 13.85, LOW[0], 0, C)
    zq = Zp(1040); w.face(*fl(zt - .02, zt + .12), LOW[0], LOW[7], 0, C); w.face(*fl(zt + .12, zq), LOW[0], LOW[7], 0, S, Pat((zq - zt - .12) / 12, 2.943, .02, (zq - zt - .12) / 12 - .02, .32, 2.92, .08, 0, 1, 1, **g), 12, 7); w.face(*fl(zq, ZS), LOW[0], LOW[7], 0, C); w.face(*fl(zt, ZS), LOW[7], V0, 0, C); w.face(*fl(zt, ZS), 13.85, LOW[0], 0, C)
    # the corners with balconies: the walls step back there
    bay = Pat(IN, F, .1, IN - .1, .25, F - .2, .1, 0, 1, 1, **g); cb = lambda d: Pat(d, F, .1, d - .1, .1, F - .3, .15, 0, 2, 1, **g); yt = 100.3
    def notch(za, zc, side, v0, v1, f, post=0.):
        """The recess between za (wall's end) and zc (corner); side: -1 north, 1 south."""
        q = b.wall((x0 + IN, za), (x0 + IN, zc)); q = q if q.n[0] < 0 else b.wall((x0 + IN, zc), (x0 + IN, za)); q.face(0, q.L, v0, v1, 0, S, cb(q.L), 1, f)
        q = b.wall((x0, za), (x0 + IN, za)); q = q if q.n[1] * side > 0 else b.wall((x0 + IN, za), (x0, za)); q.face(0, q.L, v0, v1, 0, C)
        a, c = fl(za, zc - side * (.05 + post)); H = (v1 - v0) / f
        for k in range(f): slab(w, a, c, v0 + H * k + .12, .15, IN)
    notch(ZN, zn, -1, 14.9, 96.3, 26); notch(ZN, zn, -1, 96.3, yt, 1); notch(ZS, zs, 1, V2 + .4, 96.3, 17); notch(ZS, zs, 1, 96.3, yt, 1); notch(ZS, zs, 1, LOW[0], LOW[7], 7, .38)
    # south: glass above, terrace, copper grid below
    def south(xa, xc, z=zs): q = b.wall((xa, z), (xc, z)); return q if q.n[1] > 0 else b.wall((xc, z), (xa, z))
    q = south(x0 + IN, x1); sg = Pat(q.L / 16, F, .015, q.L / 16 - .015, .22, F - .02, .06, 0, 1, 1, **{**g, 'glass': (.26, .38, .52), 'blinds': .3}); q.face(0, q.L, V2 + .4, 96.3, 0, S, sg, 16, 17); q.face(0, q.L, 96.3, 100.65, 0, S, sg, 16, 1)
    q = south(x0, x2); m = q.L / 37; X = lambda n: q.L - m * n if q.t[0] < 0 else m * n; A, B_ = 'C2C2C4C4C2C3C4C3C3C', 'C2C1C2C2C3C3C2C3C2C2C3C'
    for k in range(7):
        n = 0
        for ch in (A if (7 - k) % 2 else B_):
            d = 1 if ch == 'C' else int(ch); u0, u1 = sorted((X(n), X(n + d))); q.face(u0, u1, LOW[k], LOW[k + 1], 0, C, None if ch == 'C' else Pat(u1 - u0, 2.943, 0, u1 - u0, .28, 2.72, .14, 0, d, 1, **g), 1, 1); n += d
    q.face(0, q.L, LOW[7], V0, 0, C); q.face(0, q.L, 13.85, LOW[0], 0, C)
    if not far:                                                                         # the copper post at the south-west corner
        p = rect(x0, zs - .38, x0 + .4, zs - .01); [e.face(0, e.L, LOW[0], LOW[7], 0, C) for e in b.walls(p)]
    # what nobody has seen of the east and north sides stays plain glass with its floor lines
    pl = lambda L, f: Pat(1.2, F, .02, 1.18, .25, F - .02, .06, 0, 1, 1, **g)
    east = lambda x, za, zc: (lambda q: q if q.n[0] > 0 else b.wall((x, zc), (x, za)))(b.wall((x, za), (x, zc))); north = lambda xa, xc, z: (lambda q: q if q.n[1] < 0 else b.wall((xc, z), (xa, z)))(b.wall((xa, z), (xc, z)))
    q = east(x1, zn, zs); a, c = sorted((abs(q.p(0, 0)[2] - zn), abs(q.p(0, 0)[2] - zo))); q.face(a, c, 14., 96.3, 0, S, pl(0, 0), None, 27); q.face(0, q.L, 96.3, 100.65, 0, S, pl(0, 0), None, 1); a, c = sorted((abs(q.p(0, 0)[2] - zs), abs(q.p(0, 0)[2] - zo))); q.face(a, c, V2 + .4, 96.3, 0, S, pl(0, 0), None, 17)
    u0, u1 = sorted((abs(q.p(0, 0)[2] - ZS), abs(q.p(0, 0)[2] - zs + .05))); [slab(q, u0, u1, V2 + .52 + 3.066 * k, 1.6) for k in range(18)]
    q = north(x0 + IN, x1, zn); q.face(0, q.L, 14., 96.3, 0, S, pl(0, 0), None, 27); q.face(0, q.L, 96.3, 100.65, 0, S, pl(0, 0), None, 1)
    q = east(x2, zm, zs); q.face(0, q.L, 14., LOW[7], 0, S, pl(0, 0), None, 7); q.face(0, q.L, LOW[7], V0, 0, C); u0, u1 = sorted((abs(q.p(0, 0)[2] - ZS), abs(q.p(0, 0)[2] - zs + .05))); [slab(q, u0, u1, LOW[k] + .12, 1.6) for k in range(7)]
    q = north(x1, x2, zm); q.face(0, q.L, 14., LOW[7], 0, S, pl(0, 0), None, 7); q.face(0, q.L, LOW[7], V0, 0, C)
    # the terrace under the tower
    b.top(rect(x0 + .02, zh, x1, zs), 35.45, 'slab'); b.top(rect(x1, zm, x2, zs), 35.4, 'roofwhite'); b.quad([(x0, V2, zo), (x1, V2, zo), (x1, V2, zs), (x0, V2, zs)], (0, -1, 0), 'slab', ao=.6); b.quad([(x0, V1, zh), (x1, V1, zh), (x1, V1, zo), (x0, V1, zo)], (0, -1, 0), 'slab', ao=.6)
    tw = [(x0, ZN), (x0, ZS), (x0 + IN, ZS), (x0 + IN, zs), (x1, zs), (x1, zn), (x0 + IN, zn), (x0 + IN, ZN)]
    for r in b.walls(rect(x0, zo, x1, zs)):
        if r.n[1] > -.5: r.face(0, r.L, V2, V2 + .42, .06, S)
    r = south(x0, x1, zo); r.face(0, r.L, V1, V2, 0, G, Pat(1.4, V2 - V1, .04, 1.36, .1, 2.7, .1, 0, 1, 1, **g)); r = south(x0, x1, zh); r.face(0, r.L, 35.4, V1, 0, G, Pat(1.4, V1 - 35.4, .04, 1.36, .1, 4.2, .1, 0, 1, 1, **{**g, 'lit': .9})); r = east(x1, zh, zo); r.face(0, r.L, 35.4, V1, 0, G)
    for x, z in ((x0 + .75, 122.3), (x0 + .75, 131.3), ((x0 + x1) / 2, 131.3), (x1 - .75, 131.3), (x1 - .75, 122.8)): b.lathe(x, z, [(.45, 35.4), (.45, V2 if z > 122.5 else V1)], S, 10)
    for q, a, c, o in ((w, *fl(zh, zs), -.12), (south(x0, x1), 0, x1 - x0, -.12)):
        q.face(a, c, V0, 37.15, o, 'woglass', Pat(1.5, 1.25, 0., .01, 0., .01, .05, cap=.05, capc=(.35, .36, .36), top=.03)); q.quad([(a, V0, o - .03), (c, V0, o - .03), (c, 37.15, o - .03), (a, 37.15, o - .03)], q.N(0, 0, -1), 'woglass')
    if not far:
        q = south(x1, x2)
        q.face(0, q.L, V0, 37.4, -.1, 'woglass'); q.quad([(0, V0, -.13), (q.L, V0, -.13), (q.L, 37.4, -.13), (0, 37.4, -.13)], q.N(0, 0, -1), 'woglass'); [q.box(q.L / 20 * k - .05, q.L / 20 * k + .05, V0, 38., -.1, .06, S, bottom=False) for k in range(21)]
    # the tower's roof
    b.top(tw, 100.25, 'roofwhite'); b.parapet(tw, 100.25, .4, .3, C); b.extrude(rect(-1270.6, 88., -1264.8, 98.5), 100.2, 103., 'machine', 'machine')
    for r in b.walls(rect(-1270.8, 103.6, -1258.6, 110.4)): r.face(0, r.L, 100.2, 103.4, 0, S); r.quad([(0, 100.2, -.2), (r.L, 100.2, -.2), (r.L, 103.4, -.2), (0, 103.4, -.2)], r.N(0, 0, -1), S)
    if not far: [b.bar((x0 + .5, 100.3, z), (x0 + .5, 104.2, z), .06, 'white') for z in (85.6, 94.1)]; b.extrude(rect(-1247.8, 113.6, -1240.4, 122.4), 35.4, 38.4, 'machine', 'machine'); b.extrude(rect(-1237.6, 91.4, -1236.8, 107.4), 14.1, 16.1, S, S); b.extrude(rect(-1232.6, 91.4, -1231.8, 107.4), 14.1, 16.1, S, S)
    # the base: shops, two storeys of car park behind fluted panels, a dark band
    base = [(x0, 77.47), (x0, zs), (x2, zs), (x2, 125.24), (-1226.3, 125.24), (-1226.25, 60.25), (-1275.07, 60.25), (-1275.09, 77.47)]; fc = Pat(.32, 2.8, 0., .01, 0., .01, .05, cap=.11, capc=(.13, .045, .02)); fg = Pat(.32, 2.8, 0., .01, 0., .01, .05, cap=.11, capc=(.016, .024, .024)); shop = Pat(2.6, 5., .08, 2.52, .25, 4.3, .2, 0, 2, 1, room=3, glass=(.34, .38, .38), mirror=.16, frame=(.03, .03, .032), fw=.06, lit=.9, cool=.1)
    row1, row2 = 'TDTTDTTTDTDTTDTTDTTTDTTDTDTTTDTTDTTDT', 'DTTDTTDTTDTTTDTTDTTDTDTTTDTTDTDTTTDTT'
    for e in b.walls(base):
        seen = e.n[0] < -.5 or e.n[1] > .5 and e.L > 20
        if seen:
            e.face(0, e.L, -1.4, .1, 0, S); e.face(0, e.L, .1, 5.1, 0, S, shop if e.L > 3 else None); e.face(0, e.L, 5.1, 5.85, 0, S); e.box(0, e.L, 5.85, 6.2, 0, .12, C, always=True); e.face(0, e.L, 6.2, 11.6, 0, 'wocopflute', fc if not far else None, None, 2); e.box(0, e.L, 11.6, 11.95, 0, .12, C, always=True); e.face(0, e.L, 11.95, 13.85 if e.L > 20 else 14.9, 0, G, fg if not far else None)
            if not far and e.L > 3:
                n = round(e.L / 1.3); d = e.L / n
                for v0, v1, R in ((6.2, 8.9, row1), (8.9, 11.6, row2)): [e.face(d * k, d * (k + 1), v0, v1, .015, G, fg) for k in range(n) if R[(k * (1 if e.L < 49 else 1) + (0 if e.n[0] > -.5 else 11)) % 37] == 'D']
        else: e.face(0, e.L, -1.4, 6., 0, S); e.face(0, e.L, 6., 14.9, 0, G, fg if not far else None)
        if e.L < 20 or not seen: e.quad([(0, 14.2, -.25), (e.L, 14.2, -.25), (e.L, 14.9, -.25), (0, 14.9, -.25)], e.N(0, 0, -1), S); e.quad([(0, 14.9, -.25), (e.L, 14.9, -.25), (e.L, 14.9, 0), (0, 14.9, 0)], (0, 1, 0), S)
    b.top([(x0, 77.47), (x0, zn + 2.2), (x1, zn + 2.2), (x1, zm), (x2, zm), (x2, 125.24), (-1226.3, 125.24), (-1226.25, 60.25), (-1275.07, 60.25), (-1275.09, 77.47)], 14.2, 'roofwhite'); q = east(x2, zm, 125.24); q = north(x0, x0 + IN, ZN)
    b.quad([(x0, 13.85, zn), (x0 + IN, 13.85, zn), (x0 + IN, 13.85, ZN), (x0, 13.85, ZN)], (0, 1, 0), S); b.quad([(x0, LOW[0], ZS), (x0 + IN, LOW[0], ZS), (x0 + IN, LOW[0], zs), (x0, LOW[0], zs)], (0, 1, 0), S)
    e = b.wall((x0, zn), (x0, ZN)); e = e if e.n[0] < 0 else b.wall((x0, ZN), (x0, zn)); e.face(0, e.L, 13.85, 14.9, 0, C); e = b.wall((x0, ZS), (x0, zs)); e = e if e.n[0] < 0 else b.wall((x0, zs), (x0, ZS)); e.face(0, e.L, 13.85, 14.9, 0, C)
    b.P = [(x + .9, y, z + .35) for x, y, z in b.P]

LANDMARKS = [
    dict(id='hyatt_regency', name='Hyatt Regency Salt Lake City', at=(-2060., -160.), ground=1307.5, fn=hyatt, flood=(.9, .95, 1.), skip=[1150797303, 1442067127], clear=[rect(-2077.5, -126., -2067., -114.5)], refs=[(-2036, -108, 1307.5)], outline=[rect(-2061, -196, -2042.5, -121), rect(-2092, -205, -2062, -128)]),
    dict(id='hilton_center', name='Hilton Salt Lake City Center', at=(-1965., 30.), ground=1306., fn=hilton, flood=(1., .9, .75), skip=[33192533], refs=[(-2006, 40, 1304.9), (-1924, 0, 1307.6)], outline=[rect(-1986, 6, -1970, 54), rect(-1968, 24, -1932, 42), rect(-1986, 43, -1966, 61)]),
    dict(id='west_99', name='99 West on South Temple', at=(-1984., -531.), ground=1314.4, fn=west99, flood=(1., .85, .62), skip=[537029448], refs=[(-2006, -544, 1314.1), (-1986, -558, 1314.5)], outline=[rect(-1997, -549, -1972, -513), rect(-1999, -534, -1970, -513)]),
    dict(id='world_trade_center', name='World Trade Center at City Creek', at=(-1610., -528.), ground=1322.7, fn=wtc, flood=(1., .84, .62), skip=[1281061870], clear=[rect(-1636, -553.2, -1594.6, -546), rect(-1597, -549.2, -1585, -540), rect(-1588, -544, -1575.4, -536), rect(-1578, -539.4, -1565.4, -531), rect(-1569, -534.4, -1556, -508)], refs=[(-1640, -540, 1322.8), (-1610, -557, 1323.2), (-1552, -523, 1323.2)], outline=[rect(-1633, -547, -1558, -510)]),
    dict(id='worthington', name='The Worthington', at=(-1253., 96.), ground=1303.2, fn=worthington, flood=(1., .84, .64), skip=[1275295291], clear=[rect(-1291, 59, -1223.5, 145)], refs=[(-1281, 88, 1303.1), (-1250, 136, 1302.4), (-1250, 56, 1303.7)], outline=[rect(-1276, 83, -1255, 131), rect(-1274, 62, -1228, 131)]),
]
