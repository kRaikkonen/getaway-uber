# The Church Office Building and the Joseph Smith Memorial Building (Hotel Utah)
from kit import *
mat('precast', (.52, .51, .485), .75, 'concrete', 3.0, course=3.7, block=1.53, joint=.03, js=.22, grime=.25, alt=(.50, .49, .465), var=.2); mat('precast_plain', (.52, .51, .485), .75, 'concrete', 3.0, course=2.6, block=3.6, joint=.03, js=.25, grime=.3)
mat('letters', (.035, .03, .025), .5, 'metal', 2., metal=.5); mat('relief', (.36, .35, .33), .8, 'concrete', 3., grime=.2); mat('graphite', (.05, .048, .046), .35, 'metal', 3., metal=.3)
GL = Pat(1.53, 3.7, fw=.04, y0=0, y1=2.6, depth=.05, px=1, py=1, span=2, spanc=(.022, .021, .02), spanm=.3, glass=(.42, .42, .42), mirror=.09, room=0, lit=.10, cool=.45, blinds=.6)
LOB = Pat(2.2, 4.0, fw=.07, frame=(.035, .03, .027), y0=.0, y1=2.9, depth=.05, px=1, py=1, span=2, spanc=(.05, .042, .036), spanm=.25, glass=(.5, .45, .38), mirror=.10, room=3, lit=.35, cool=.1)
AMER = [[(-168, 66), (-156, 71), (-125, 70), (-95, 72), (-82, 68), (-95, 60), (-80, 52), (-78, 62), (-65, 59), (-56, 52), (-66, 45), (-76, 36), (-81, 30), (-81, 25), (-84, 30), (-97, 27), (-97, 20), (-90, 21), (-88, 16), (-83, 10), (-79, 9), (-92, 14), (-106, 21), (-115, 31), (-124, 40), (-125, 49), (-140, 60), (-155, 58)],
        [(-78, 8), (-62, 10), (-50, 0), (-35, -6), (-39, -17), (-48, -27), (-58, -37), (-65, -43), (-69, -53), (-74, -50), (-72, -30), (-71, -18), (-80, -5)], [(-50, 62), (-25, 70), (-22, 80), (-55, 81), (-65, 76)]]
AFRO = [[(-16, 15), (-6, 35), (10, 37), (32, 31), (43, 11), (51, 11), (40, -5), (39, -18), (32, -28), (19, -35), (12, -17), (9, 4), (-8, 5)], [(-9, 38), (-1, 48), (8, 56), (12, 65), (28, 71), (60, 69), (100, 77), (140, 73), (175, 68), (160, 58), (140, 53), (127, 40), (120, 30), (108, 20), (103, 5), (97, 17), (88, 21), (80, 8), (72, 20), (58, 25), (52, 17), (43, 13), (35, 29), (36, 37), (26, 38), (15, 40), (3, 43)], [(114, -22), (130, -12), (142, -11), (153, -27), (146, -38), (132, -32), (116, -34)]]

def office(b):
    m = 'precast'; pl = 'precast_plain'; b.small = .5; b.floodf = lambda x, y, z, n: .10 + .5 * math.exp(-max(y - 18, 0) / 14.) if y > 18 else .12
    X0, X1, Z0, Z1, ZC, xw, xe = -1704.6, -1560.7, -784., -718.4, -727.8, -1672.2, -1593.8
    ty0, ty1 = 20.4, 24.2
    def ribs(w, n, y1, marg=.75, blind=None):
        """n slots between full-height fins; the glass lies .55 m back."""
        L = w.L; p = (L - 2 * marg) / n; sw = .62; g0, g1 = ty1 - w.y0, y1 - 3.2 - w.y0
        if b.lod: return w.face(0, L, ty0 - w.y0, y1 - w.y0, 0, m, Pat(p, 3.7, (p - sw) / 2, (p + sw) / 2, 0, None, .4, fw=.0, glass=(.42, .42, .42), mirror=.09, lit=.1, cool=.45), n) if False else (w.face(0, L, ty0 - w.y0, g0, 0, m), w.face(0, L, g1, y1 - w.y0, 0, m), w.face(0, marg, g0, g1, 0, m), w.face(L - marg, L, g0, g1, 0, m), w.face(marg, L - marg, g0, g1, 0, m, Pat(p, 3.7, (p - sw) / 2, (p + sw) / 2, 0, 3.7, .55, fw=0., glass=(.36, .36, .36), mirror=.07, lit=.10, cool=.45), n))
        w.face(0, L, g1, y1 - w.y0, 0, m); w.face(0, L, ty0 - w.y0, g0, 0, m); w.face(marg, L - marg, g0, g1, -.55, m, Pat(p, 3.7, 0, None, 0, 2.5, .04, fw=0., span=2, spanc=(.03, .029, .028), spanm=.2, glass=(.36, .36, .36), mirror=.08, lit=.10, cool=.45, blinds=.5), n)
        u = 0.
        for k in range(n + 1):
            u1 = marg + k * p + (p - sw) / 2 if k < n else L
            w.face(u, u1, g0, g1, 0, m)
            for uu, e in ((u, -1), (u1, 1)):
                if 0 < uu < L: w.quad([(uu, g0, -.55), (uu, g0, 0), (uu, g1, 0), (uu, g1, -.55)], w.N(e, 0, 0), m, None, [(0, g0), (.55, g0), (.55, g1), (0, g1)], .62)
            if k < n: w.quad([(u1 + sw * .15, g1 + .0, 0), (u1 + sw * .85, g1, 0), (u1 + sw * .85, y1 - w.y0 - .4, .02), (u1 + sw * .15, y1 - w.y0 - .4, .02)], w.N(), m, ao=.86); w.quad([(u1, g0, -.55), (u1 + sw, g0, -.55), (u1 + sw, g0 - .0, 0), (u1, g0, 0)], (0, 1, 0), m)
            u = u1 + sw
    cx0, cx1, cz0, cz1 = -1644.4, -1622., -778., -734.; sz0, sz1, sx0, sx1 = -776.6, -735.4, -1659.6, -1606.8
    H, HC = 111.6, 123.6
    for d in 'nesw':
        w = b.side(cx0, cz0, cx1, cz1, d)
        if d == 's': ribs(w, 14, HC)
        elif d == 'n':                                                       # the blank north front: a column of lying lights at each edge
            w.face(0, w.L, ty0, ty1, 0, m); w.face(5.2, w.L - 5.2, ty1, HC, 0, m); w.face(0, 5.2, HC - 3.4, HC, 0, m); w.face(w.L - 5.2, w.L, HC - 3.4, HC, 0, m)
            for a in (0, w.L - 5.2): w.face(a, a + 5.2, ty1, HC - 3.4, 0, m, Pat(5.2, 3.55, 1.0, 4.2, 1.4, 2.35, .6, fw=.0, glass=(.36, .36, .36), mirror=.07, lit=.15, cool=.5), 1, 27)
        else: w.face(0, w.L, H - 1, HC, 0, m, Pat(1.53, 12.5, .455, 1.075, 0, 9.0, .5, fw=0, glass=(.36, .36, .36), mirror=.07, lit=.1) if d else None, 28, 1); w.face(0, 1.5, ty0, H, 0, m); w.face(w.L - 1.5, w.L, ty0, H, 0, m)
    for x0, x1, d in ((sx0, cx0, 'w'), (cx1, sx1, 'e')):
        for q in 'ns': ribs(b.side(x0, sz0, x1, sz1, q), 10, H, .35)
        ribs(b.side(x0, sz0, x1, sz1, d), 26, H, .8)
        b.top(rect(x0, sz0, x1, sz1), 108.3, 'roof'); wx = x0 if d == 'w' else x1; q = 1 if d == 'w' else -1
        for w in b.walls(rect(x0 + .3, sz0 + .3, x1 - .3, sz1 - .3), 108.3): w.quad([(0, 0, 0), (w.L, 0, 0), (w.L, H - 108.3, 0), (0, H - 108.3, 0)], w.N(0, 0, -1), m)
        for w in b.walls(rect(x0, sz0, x1, sz1), H): w.quad([(0, 0, 0), (w.L, 0, 0), (w.L, 0, -.3), (0, 0, -.3)], (0, 1, 0), m)
        a, c = (x0 + 5.2, x1) if d == 'w' else (x0, x1 - 5.2)                       # the observation rooms and their railings
        b.extrude(rect(a, sz1 - 14, c, sz1 - .4), 108.3, H + 2.4, 'graphite', 'graphite', Pat(2.2, 5.7, .06, 2.14, 3.4, 5.5, .05, fw=.05, glass=(.4, .4, .42), mirror=.12, room=3, lit=.8, span=2, spanc=(.05, .05, .05))); b.box((a + c) / 2, H + 2.4, sz1 - 7, c - a + 1.4, .35, 15., 'graphite', bottom=True)
        b.box((cx0 - 3 if d == 'w' else cx1 + 3), 108.3, -764, 5.6, 3.9, 24, pl, 'roof')
        if not b.lod:
            for w in b.walls(rect(x0 + .2, sz0 + .2, x1 - .2, sz1 - .2), H): w.box(0, w.L, .95, 1.05, -.05, .05, 'dark'); [w.box(k * 1.9, k * 1.9 + .07, 0, 1., -.04, .04, 'dark', bottom=False) for k in range(int(w.L / 1.9) + 1)]
    b.top(rect(cx0, cz0, cx1, cz1), HC - 1.4, 'roof'); [w.quad([(0, 0, 0), (w.L, 0, 0), (w.L, 1.4, 0), (0, 1.4, 0)], w.N(0, 0, -1), m) for w in b.walls(rect(cx0 + .3, cz0 + .3, cx1 - .3, cz1 - .3), HC - 1.4)]; [w.quad([(0, 0, 0), (w.L, 0, 0), (w.L, 0, -.3), (0, 0, -.3)], (0, 1, 0), m) for w in b.walls(rect(cx0, cz0, cx1, cz1), HC)]
    b.box(-1631.5, HC - 1.4, -763.5, 11, 6.3, 13, 'machine'); b.box(-1640, HC - 1.4, -745, 5, 1.6, 5, 'machine'); b.bar((-1628, HC, -768), (-1628, 135.2, -768), .12, 'machine'); b.bar((-1634, HC, -758), (-1634, 132, -758), .09, 'machine')
    # foot of the tower: a dark recessed storey, a splayed soffit
    foot = [(sx0, sz0), (cx0, sz0), (cx0, cz0), (cx1, cz0), (cx1, sz0), (sx1, sz0), (sx1, sz1), (cx1, sz1), (cx1, cz1), (cx0, cz1), (cx0, sz1), (sx0, sz1)]
    b.extrude(rect(sx0 + 2.6, sz0 + 2.6, sx1 - 2.6, sz1 - 2.6), 17.9, 20.4, 'graphite', None, Pat(2.6, 2.5, .08, 2.52, .1, 2.4, .05, fw=.04, glass=(.4, .4, .4), mirror=.1, room=3, lit=.4)); b.top(foot, 20.4, pl, down=True, ao=.6)
    # podium: one roof slab on piers, blank wings with the two hemispheres
    base = [(X0, Z0), (X1, Z0), (X1, Z1), (xe, Z1), (xe, ZC), (xw, ZC), (xw, Z1), (X0, Z1)]; b.extrude(base, 15.4, 17.9, pl, 'roofwhite'); b.top(base, 15.4, pl, down=True, ao=.62)
    for x0, x1 in ((X0, xw), (xe, X1)):
        r = rect(x0, Z0, x1, Z1)
        for i, w in enumerate(b.walls(r)):
            w.face(0, w.L, 5.0, 15.4, 0, pl)
            for u in ([.0, w.L / 3, w.L * 2 / 3, w.L - 1.3]): w.box(u, u + 1.3, 0, 5., -1.3, 0, pl, top=pl)
        b.top(r, 5.0, pl, down=True, ao=.6); b.extrude(rect(x0 + 5, Z0 + 5, x1 - 5, Z1 - 5), 0, 5.0, 'graphite', None, Pat(2.4, 5., .05, 2.35, .3, 4.8, .05, fw=.05, glass=(.45, .43, .4), mirror=.1, room=3, lit=.3))
        w = b.side(x0, Z0, x1, Z1, 'n'); c = w.L / 2; q = AFRO if x0 > -1600 else AMER; lon = 65 if x0 > -1600 else -95; a, h = 13.2, 4.55; vc = 10.5
        ell = [(c + a * math.cos(t), vc + h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 41 if not b.lod else 13)[:-1]]
        if not b.lod:
            i2 = [(c + a * .985 * math.cos(t), vc + h * .965 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 41)[:-1]]; w.band(i2, ell, .10, 'relief', closed=True); w.edge(ell, 0, .10, 'relief')
            for g in q:                                                      # the continents, in low relief
                r2 = [(c + a * .97 * math.cos(math.radians(v)) ** .6 * (u - lon) / 95, vc + h * .97 * math.sin(math.radians(v)) ** 1. ) for u, v in g]; r2 = [(u, v) for u, v in r2 if ((u - c) / a) ** 2 + ((v - vc) / h) ** 2 < .96]
                if len(r2) > 3 and not Polygon(r2).is_valid: g_ = Polygon(r2).buffer(0); g_ = max(g_.geoms, key=lambda t: t.area) if hasattr(g_, 'geoms') else g_; r2 = list(g_.simplify(.02).exterior.coords)[:-1]
                if len(r2) > 3: r2 = ccw(r2); w.poly(r2, .12, 'relief'); w.edge(r2, 0, .12, 'relief')
            for k in range(-3, 4): pts = [(c + a * .98 * k / 4 * math.cos(t), vc + h * .96 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 13)]; [w.quad([(p[0] - .03, p[1], .03), (p[0] + .03, p[1], .03), (r[0] + .03, r[1], .03), (r[0] - .03, r[1], .03)], w.N(), 'relief', ao=.75) for p, r in zip(pts[:-1], pts[1:])]
            for v in (-.66, -.33, 0, .33, .66): l = a * .98 * math.sqrt(1 - v * v); w.face(c - l, c + l, vc + v * h - .03, vc + v * h + .03, .03, 'relief', ao=.75)
    b.extrude(rect(xw, Z0 + 7.5, xe, ZC - 7.), 0, 15.4, 'graphite', None, LOB)
    for z, n, q in ((Z0 + .9, 8, 1), (ZC - .9, 6, -1)):
        for k in range(1, n + 1): x = xw + (xe - xw) * k / (n + 1); b.box(x, 0, z, 1.25, 15.4, 1.8, pl)
    w = b.wall((xe, ZC), (xw, ZC)); w.text('THE  CHURCH  OF  JESUS  CHRIST  OF  LATTER-DAY  SAINTS      OFFICE  BUILDING', w.L / 2, 16.2, .92, 0, .10, 'letters', 'DejaVu Serif')
    b.box(-1633.2, 0, Z0 + 7.2, 12, 15.4, 1., pl); b.lod or b.side(-1639.2, Z0 + 6.7, -1627.2, Z0 + 8, 'n').text('JESUS CHRIST', 6., 7., .7, 0, .06, 'letters', 'DejaVu Serif')

# ---------------------------------------------------------------- Hotel Utah: white glazed brick and terracotta
mat('glazed', (.50, .505, .49), .32, 'none', 2.1, course=.36, block=.9, joint=.008, js=.05, grime=.14); mat('terra', (.53, .535, .515), .4, 'none', 2.5, grime=.12); mat('carved', (.41, .41, .385), .55, 'none', 1.2, grime=.45); mat('shade', (.20, .20, .19), .7, 'none', 1.2, grime=.3)
mat('rustic', (.52, .525, .505), .4, 'none', 2.5, grime=.2); mat('groove', (.15, .15, .145), .7, 'none', 2.5); mat('quoin', (.52, .525, .505), .4, 'none', 2.5, course=.42, block=900., joint=.06, js=.55, grime=.15); mat('plinthgranite', (.27, .27, .265), .7, 'concrete', 2.5, course=.6, block=1.2, joint=.015, js=.25); mat('eavedark', (.05, .042, .036), .6, 'none', 2.)
mat('courtbrick', (.40, .375, .315), .8, 'plaster', 2.6, grime=.3); mat('tileroof', (.105, .09, .078), .9, 'slate', 2.8)
def hotel(b):
    """Hotel Utah. Measured: cornice 41.0, eaves 45.1 set back a metre from the cornice's edge, ridges 48.7, dome 63.8."""
    G, T, RU, CV = 'glazed', 'terra', 'rustic', 'carved'; b.small = .55; b.floodf = lambda x, y, z, n: .42 * math.exp(-max(y, 0) / 20.) + (.26 if 36 < y < 45 else .09); lod = b.lod
    X0, X1, Z0, Z1 = -1759.6, -1699.0, -670.9, -592.1; wx, ex, mz0, mz1 = -1742.1, -1716.5, -638., -613.; B, fy = 10.6, 3.42; F0 = B + 7 * fy; C, EV = 40.75, 45.1
    fr = (.50, .51, .50); GL = dict(fw=.075, frame=fr, room=1, glass=(.30, .66, .70), mirror=.30, lit=.34, cool=.15, blinds=.62)
    W1 = Pat(1, fy, 0, 1, .6, 2.78, .26, 0, 1, 2, span=1, spanc=(.50, .50, .475), spanm=0., **GL)
    def pyr(w, u, v, ru, rv, o0, o1, mat=CV, n=4, a0=0.):                       # a cut boss: the unit of all carving here
        P = [(u + ru * math.cos(a0 + k * 2 * math.pi / n), v + rv * math.sin(a0 + k * 2 * math.pi / n)) for k in range(n)]
        for k in range(n): (a, c), (d, e) = P[k], P[(k + 1) % n]; m = ((a + d) / 2 - u, (c + e) / 2 - v); l = math.hypot(*m); b.tri([w.p(a, c, o0), w.p(d, e, o0), w.p(u, v, o1)], w.N(m[0] / l, m[1] / l, max(l / (o1 - o0), .3)), mat)
    def dent(w, u0, u1, v0, v1, o0, o1, step, share, mat):
        if lod: return
        n = max(1, round((u1 - u0) / step)); d = (u1 - u0) / n; w.face(u0, u1, v0, v1, o0 + .01, 'shade')
        for k in range(n): a = u0 + (k + .5 - share / 2) * d; c = a + share * d; w.quad([(a, v0, o1), (c, v0, o1), (c, v1, o1), (a, v1, o1)], w.N(), mat); w.quad([(a, v0, o0), (c, v0, o0), (c, v0, o1), (a, v0, o1)], (0, -1, 0), mat, None, None, .6)
    def prism(w, u, wd, prof, mat):                                            # a bracket: its side outline (out, up) carried across
        L = [(u - wd / 2, -1), (u + wd / 2, 1)]; tri, vs = triangulate(prof, ())
        for uu, e in L: b.fan([w.p(uu, v, o) for o, v in vs], tri, w.N(e, 0, 0), mat, None, [(o, v) for o, v in vs], None)
        n = len(prof); A = sum(prof[k][0] * prof[(k + 1) % n][1] - prof[(k + 1) % n][0] * prof[k][1] for k in range(n))
        for k in range(n):
            (o0, v0), (o1, v1) = prof[k], prof[(k + 1) % n]; l = math.hypot(o1 - o0, v1 - v0)
            if o0 + o1 < .02 or (v0 == v1 and v0 > 39.3): continue
            nv, no = (-(o1 - o0) / l, (v1 - v0) / l) if A > 0 else ((o1 - o0) / l, -(v1 - v0) / l); w.quad([(u - wd / 2, v0, o0), (u + wd / 2, v0, o0), (u + wd / 2, v1, o1), (u - wd / 2, v1, o1)], w.N(0, nv, no), mat, ao=.62 if nv < -.5 else None)
    def panel(w, u, v0, v1, ww, fine=True):
        w.box(u - ww / 2 + .06, u + ww / 2 - .06, v0, v1, 0, .07, T, 0); 
        if lod: return
        c = (v0 + v1) / 2; h = (v1 - v0) / 2; w.face(u - ww / 2 + .2, u + ww / 2 - .2, v0 + .13, v1 - .13, .075, 'shade'); pyr(w, u, c, .27, h * .66, .075, .20, CV, 6 if fine else 4); fine and [pyr(w, u + s_ * ww * .28, c + h * .1, ww * .12, h * .55, .075, .15, CV, 4, s_ * .5) for s_ in (-1, 1)]
    def win(w, u, ww, v0, arch=0, h=2.18): w.quad([(u - ww / 2, v0, .025), (u + ww / 2, v0, .025), (u + ww / 2, v0 + h, .025), (u - ww / 2, v0 + h, .025)], w.N(), T, Pat(ww, h, 0, ww, 0, h, .26, arch, 1, 2, **GL), [(0, 0), (ww, 0), (ww, h), (0, h)])
    def rail(w, u0, u1, v, o, h=.95):
        w.box(u0, u1, v + h - .06, v + h, o - .06, o, 'dark'); w.box(u0, u1, v + .08, v + .13, o - .05, o, 'dark'); n = max(2, int((u1 - u0) / .30)); [(w.face(a - .022, a + .022, v + .1, v + h, o - .01, 'dark'), w.quad([(a, v + .1, o - .05), (a, v + .1, o), (a, v + h, o), (a, v + h, o - .05)], w.N(1, 0, 0), 'dark')) for a in (u0 + (k + .5) * (u1 - u0) / n for k in range(n))]; [pyr(w, u0 + (k + .5) * (u1 - u0) / 3, v + h / 2, .2, .28, o - .01, o + .03, 'dark') for k in range(3)]
    def front(w, n, end, slit=False, balcony=False, base=True, arched=True, panels=False, low=True, lead=0, fine=True):
        """Rusticated foot with arched lights, quoined corners, seven rows, the garland, the frieze row. lead: bays of blank foot at the left; fine: with the small carving."""
        L = w.L; p = (L - 2 * end) / n; U = [end + (k + .5) * p for k in range(n)]
        if base:
            hs = []; block = []; w.box(0, L, -2., .95, 0, .16, 'plinthgranite')
            for k, u in enumerate(U):
                if k < lead: continue
                big = balcony and k == n // 2; gw, aw = (3.4, 2.7) if big else (min(2.7, p * .55), min(1.95, p * .42)); hs += [Hole(u, .95, gw, 3.2, 0, .45, Pat(1, 1, fw=.08, frame=(.30, .30, .28), px=3, py=1, room=3, lit=.5, cool=.1, mirror=.2, glass=(.5, .6, .6)), T), Hole(u, 5.55, aw, 3.15, 2, .5, Pat(1, 1, fw=.09, frame=fr, px=3, py=2, room=2, lit=.6, cool=.1, mirror=.16, glass=(.42, .55, .55)), T, trim=(.42, .26), sill=(.55, .28, .55))]; block += [(u - gw / 2, u + gw / 2, .9, 4.15), (u - gw / 2 - .75, u + gw / 2 + .75, 4.15, 5.25), (u - aw / 2 - .5, u + aw / 2 + .5, 5.25, 9.15)]
                if not lod and fine:
                    w.box(u - gw / 2, u + gw / 2, 3.05, 3.25, -.42, -.2, T)
                    for q in range(5):                                         # the flat arch: five long wedges, the middle one a keystone
                        a0, a1 = (q - 2.5) / 5, (q - 1.5) / 5; R = [(u + a0 * gw + .03, 4.13), (u + a1 * gw - .03, 4.13), (u + a1 * (gw + 1.35) - .04, 5.22), (u + a0 * (gw + 1.35) + .04, 5.22)]; o = .26 if q == 2 else .16; w.poly(R, o, RU); w.edge(R, 0, o, RU)
                    v = 5.55 + 3.15; prism(w, u, .52, [(0, v - .35), (.34, v - .3), (.40, v + .1), (.62, v + .45), (.62, v + .72), (0, v + .72)], T); pyr(w, u, v + .1, .2, .3, .36, .55)
                    for s_ in (-1, 1): prism(w, u + s_ * (aw / 2 + .22), .34, [(0, 5.0), (.18, 5.0), (.46, 5.27), (0, 5.27)], T); pyr(w, u + s_ * (aw / 2 + .24), 5.95, .22, .38, .26, .42)
                    rail(w, u - aw / 2 - .1, u + aw / 2 + .1, 5.5, .5, .62)
            w.holes(0, L, .95, 4.7, hs[0::2], 'groove', trimmat=T); w.holes(0, L, 4.7, 9.3, hs[1::2], 'groove', trimmat=T)
            cs = 13 if fine else 9; ch = (9.3 - .95) / cs
            if lod: w.face(0, L, .95, 9.3, .01, RU) if not hs else None
            else:
                for c in range(cs):                                            # thirteen deep-jointed courses
                    v0, v1 = .95 + c * ch + .05, .95 + (c + 1) * ch - .05; cut = sorted((a, d) for a, d, e, f in block if e < v1 - .1 and f > v0 + .1); u0 = -.14
                    for a, d in cut + [(L + .14, 0)]:
                        if a - u0 > .1: w.box(u0, a, v0, v1, 0, .14, RU, 0)
                        u0 = max(u0, d)
        else: w.face(0, L, 0, 9.3, 0, RU)
        w.face(0, L, 9.3, B, .02, CV if lod else 'shade'); w.box(0, L, 9.25, 9.42, 0, .2, T)
        if not lod: [pyr(w, (k + .5) * L / int(L / .80), 9.72, .31, .25, .02, .16) for k in range(int(L / .80))]; dent(w, 0, L, 10.0, 10.17, .0, .22, .58, .55, T)
        w.box(0, L, 10.17, 10.38, 0, .34, T, always=True); w.box(0, L, 10.38, B, 0, .5, T, always=True, shade=T)
        q = 1.3; [w.box(a, c, B, F0 - .2, 0, .09, 'quoin') for a, c in ((-.09, q), (L - q, L + .09))]
        y0, y1 = B, F0; u0 = 0.
        for k, u in enumerate(U):
            bal = balcony and k == n // 2; ww = 1.5 if not bal else 3.0; v_ = u - ww / 2
            w.face(u0, v_, y0, y1, 0, G, Pat(v_ - u0, fy, (v_ - u0) / 2 - .19, (v_ - u0) / 2 + .19, 1., 2.2, .25, 0, 1, 1, **{**GL, 'fw': .05, 'lit': .2}), 1, 7) if slit and 0 < k and not lod else w.face(u0, v_, y0, y1, 0, G); u0 = u + ww / 2
            if bal:
                w.face(v_, u0, y0, y1, 0, G); us = (u - .82, u + .82)
                for f in range(7):
                    [win(w, a, .95, y0 + f * fy + (.62 if f == 0 else .30), 2 if f == 6 and arched else 0, 2.2 if f == 0 else 2.5) for a in us]
                    if lod: continue
                    if f: v = y0 + f * fy; prism(w, u, 3.9, [(0, v - .22), (.75, v - .02), (1.0, v), (1.0, v + .26), (0, v + .26)], T); dent(w, u - 1.9, u + 1.9, v - .2, v, .1, .6, .55, .5, T); rail(w, u - 1.85, u + 1.85, v + .26, .96); [w.box(u + s_ * 1.85 - .03, u + s_ * 1.85 + .03, v + .3 + e, v + .35 + e, 0, .92, 'dark') for s_ in (-1, 1) for e in (.0, .8)]
                    if f == 0: w.box(u - 1.7, u + 1.7, y0 + 2.9, y0 + 3.12, 0, .3, T); [w.box(a - .1, a + .1, y0 + .5, y0 + 2.9, 0, .12, T) for a in (u - 1.45, u, u + 1.45)]
                continue
            z1 = y1 - fy                                                       # the strip of five, then the window with a label at the top
            r = like(W1, ww, fy); r.r[3] = ww
            if low or k == 0: w.quad([(v_, y0, 0), (u0, y0, 0), (u0, z1, 0), (v_, z1, 0)], w.N(), G, r, [(0, 0), (ww, 0), (ww, z1 - y0), (0, z1 - y0)])
            else: w.face(v_, u0, y0, y0 + fy, 0, G); w.quad([(v_, y0 + fy, 0), (u0, y0 + fy, 0), (u0, z1, 0), (v_, z1, 0)], w.N(), G, r, [(0, fy), (ww, fy), (ww, z1 - y0), (0, z1 - y0)])
            w.quad([(v_, z1, 0), (u0, z1, 0), (u0, y1, 0), (v_, y1, 0)], w.N(), T, Pat(ww, fy, 0, ww, .62, 2.8, .26, 2 if arched else 0, 1, 2, **GL), [(0, 0), (ww, 0), (ww, fy), (0, fy)])
            if lod: continue
            for s_ in (-1, 1):                                                 # quoined jambs with long and short stones
                a = u + s_ * (ww / 2 + .13); w.box(a - .13, a + .13, y0 + fy + .3, y1 - .45, 0, .07, 'quoin', 0, False)
                for t in range(int((y1 - y0 - fy - .8) / .84) if fine else 0): c0, c1 = sorted((u + s_ * (ww / 2 + .26), u + s_ * (ww / 2 + .44))); v = y0 + fy + .42 + t * .84; w.face(c0, c1, v - .0, v + .35, .07, 'quoin')
            if low or k == 0:
                w.box(v_ - .32, v_ - .02, y0 + .5, y0 + 2.95, 0, .12, T); w.box(u0 + .02, u0 + .32, y0 + .5, y0 + 2.95, 0, .12, T); R = [(v_ - .5, y0 + 2.95), (u0 + .5, y0 + 2.95), (u0 + .5, y0 + 3.1), (u, y0 + 3.62), (v_ - .5, y0 + 3.1)]; w.poly(R, .34, T); w.edge(R, 0, .34, T); w.poly([(v_ - .2, y0 + 3.12), (u0 + .2, y0 + 3.12), (u, y0 + 3.45)], .345, 'shade')
            for f in range(1, 6): v = y0 + f * fy; panel(w, u, v - .50, v + .42, ww, fine) if f > 1 else None; w.box(v_ - .06, u0 + .06, v + .46, v + .6, 0, .16, T)
            v = z1; w.box(v_ - .5, u0 + .5, v + .40, v + .60, 0, .32, T, shade=G); panel(w, u, v - .55, v + .32, ww); [prism(w, u + s_ * (ww / 2 + .25), .26, [(0, v - .05), (.1, v - .05), (.24, v + .40), (0, v + .40)], T) for s_ in (-1, 1)]
            prism(w, u, .36, [(0, y1 - .66), (.13, y1 - .66), (.24, y1 - .12), (0, y1 - .12)], T)
        w.face(u0, L, y0, y1, 0, G)
        # garland, frieze windows and carved panels
        w.face(0, L, F0, 38.2, 0, G); w.box(0, L, F0 - .12, F0 + .04, 0, .16, T); w.box(0, L, F0 + .66, F0 + .84, 0, .24, T, shade=G)
        if not lod: w.face(0, L, F0 + .04, F0 + .66, .05, 'shade'); m = int(L / .78); [pyr(w, (k + .5) * L / m, F0 + .35, .40, .29, .05, .22, T, 4, .35) for k in range(m)]
        for k, u in enumerate(U):
            if balcony and k == n // 2:
                [win(w, a, .8, F0 + 1.2, 0, 1.95) for a in (u - .75, u + .75)]
                if not lod: [panel(w, u + s_ * 2.35, F0 + 1.35, F0 + 3.0, 1.5) for s_ in (-1, 1)]
                continue
            w.quad([(u - .75, F0 + 1.2, .025), (u + .75, F0 + 1.2, .025), (u + .75, F0 + 3.2, .025), (u - .75, F0 + 3.2, .025)], w.N(), T, Pat(1.5, 2., 0, 1.5, 0, 2., .25, 0, 1, 2, **GL), [(0, 0), (1.5, 0), (1.5, 2.), (0, 2.)])
            if not lod: w.box(u - .85, u + .85, F0 + 1.06, F0 + 1.2, 0, .12, T)
            if panels and k < n - 1 and not lod: panel(w, u + p / 2, F0 + 1.35, F0 + 3.0, min(1.9, p - 2.2))
    def cornice(poly, crest):
        b.moulding(poly, 0, [(0, 37.9), (.10, 37.95), (.10, 38.15), (.22, 38.2), (.22, 39.36), (1.08, 39.38), (1.08, 39.42), (1.12, 39.5), (1.16, 39.95), (1.28, 40.08), (1.34, 40.3), (1.36, 40.55), (1.2, 40.7), (.0, C)], T)
        for i, w in enumerate(b.walls(poly)):
            if lod: continue
            L = w.L; dent(w, 0, L, 38.2, 38.42, .22, .38, .60, .55, T); m = max(2, round((L + .8) / 1.36)); st = (L + .8) / m
            for k in range(m + 1): u = -.4 + k * st; prism(w, u, .62, [(.22, 38.48), (.70, 38.56), (1.02, 38.86), (1.02, 39.38), (.22, 39.38)], T)       # the great modillions
            w.face(-.2, L + .2, 38.6, 39.36, .23, 'shade')                   # night between them
            if i in crest:                                                     # the wave cresting
                m = round((L + 2.5) / 1.02); st = (L + 2.5) / m
                for k in range(m): u = -1.25 + (k + .5) * st; R = [(u - st / 2, 40.62), (u + st / 2, 40.62), (u + st * .22, 40.88), (u + .13, 41.2), (u - .13, 41.2), (u - st * .22, 40.88)]; w.poly(R, 1.22, T); b.quad([w.p(u - st / 2, 40.65, 1.1), w.p(u + st / 2, 40.65, 1.1), w.p(u + .12, 41.2, 1.1), w.p(u - .12, 41.2, 1.1)], w.N(0, 0, -1), T)
    def corner(x, z, sx, sz):
        """The carved cluster: two scrolled consoles on each face and one on the angle, an oval cartouche on each face, foliage below."""
        S = [(0, 35.5), (.22, 35.45), (.42, 35.75), (.38, 36.25), (.50, 36.9), (.78, 37.5), (1.08, 37.9), (1.24, 38.35), (1.20, 38.85), (.98, 39.2), (0, 39.3)]
        def console(w, u, wd, o=0.):
            P = [(q[0] + o if q[0] else 0, q[1]) for q in S]; prism(w, u, wd, P, T)
            for sg in (-1, 1):
                for co, cv, r in ((.84 + o, 38.45, .36), (.34 + o, 35.95, .22)):  # volutes on the cheeks
                    n = 6; e = u + sg * (wd / 2 + .07); R = [(co + r * math.cos(q * 2 * math.pi / n), cv + r * math.sin(q * 2 * math.pi / n)) for q in range(n)]; f = u + sg * wd / 2
                    for q in range(n): (a, c), (d, e_) = R[q], R[(q + 1) % n]; b.tri([w.p(e, c, a), w.p(e, e_, d), w.p(e - sg * .05, cv, co)], w.N(sg, 0, 0), T); w.quad([(f, c, a), (f, e_, d), (e, e_, d), (e, c, a)], w.N(0, (c + e_) / 2 - cv, (a + d) / 2 - co), T)
            for v, o_, h in () if z < -640 else ((37.45, .74, .42), (36.75, .48, .36)): pyr(w, u, v, wd * .42, h, o_ + o - .1, o_ + o + .24, CV, 5, 1.57)       # leaves lying on the scroll
        def oval(w, u, v, ru, rv, o):
            n = 8; ring = lambda k, o_: [(u + ru * k * math.cos(q * 2 * math.pi / n), v + rv * k * math.sin(q * 2 * math.pi / n), o_) for q in range(n)]; Q = [ring(1.12, 0), ring(1.12, o * .7), ring(.96, o), ring(.80, o), ring(.72, o * .72), ring(.35, o * 1.02)]
            for a, c in zip(Q, Q[1:]):
                for q in range(n):
                    k = (q + 1) % n; e = [a[q], a[k], c[k], c[q]]; m = [sum(t[i] for t in e) / 4 for i in range(3)]; r0 = math.hypot((a[q][0] - u) / ru, (a[q][1] - v) / rv); r1 = math.hypot((c[q][0] - u) / ru, (c[q][1] - v) / rv); do = c[q][2] - a[q][2]; dr = (r1 - r0) * ru; l = math.hypot(do, dr) or 1; rad = math.hypot(m[0] - u, m[1] - v) or 1; w.quad(e, w.N((m[0] - u) / rad * do / l, (m[1] - v) / rad * do / l, -dr / l), T if a is not Q[3] else CV)
            w.poly([t[:2] for t in Q[-1]], o * 1.02, T)
        for d in (('w' if sx < 0 else 'e'), ('n' if sz < 0 else 's')):
            w = b.side(x - 4, z - 4, x + 4, z + 4, d); cx, _, cz = w.p(0, 0, 0); k = (x + (4 if sx < 0 else -4), z + (4 if sz < 0 else -4)); w = b.side(min(x, k[0]) if d in 'ns' else min(x, k[0]), min(z, k[1]), max(x, k[0]), max(z, k[1]), d)
            near = 0 if math.hypot(w.p(0, 0, 0)[0] - x, w.p(0, 0, 0)[2] - z) < 1 else w.L; f = lambda a: near + (a if near == 0 else -a)
            if lod: w.box(min(f(-.2), f(2.4)), max(f(-.2), f(2.4)), 35.4, 39.3, 0, .8, T, always=True); continue
            console(w, f(.72), .72); console(w, f(1.92), .72); w.box(min(f(-.16), f(2.6)), max(f(-.16), f(2.6)), 39.2, 39.5, 0, 1.2, T); w.box(min(f(-.12), f(2.6)), max(f(-.12), f(2.6)), 34.35, 35.5, 0, .22, T)
            oval(w, f(1.32), 34.95, .52, .82, .52)
            for a, v, ru, rv in ((.62, 34.7, .3, .42), (2.05, 34.7, .3, .42), (1.32, 33.85, .34, .42), (.75, 34.1, .26, .3), (1.9, 34.1, .26, .3), (1.32, 33.35, .18, .25), (2.5, 35., .3, .3)): pyr(w, f(a), v, ru, rv, 0. if v < 34.35 else .22, .42 if v < 34.35 else .55, CV, 5, .3)
        if not lod: r = math.sqrt(.5); t = (sz * r, -sx * r); w = b.wall((x + t[0] * .5, z + t[1] * .5), (x - t[0] * .5, z - t[1] * .5)); console(w, .5, .66, .22); pyr(w, .5, 34.7, .34, .8, .0, .5, CV, 6)
    west, east = rect(X0, Z0, wx, Z1), rect(ex, Z0, X1, Z1)
    front(b.side(X0, Z0, wx, Z1, 'w'), 14, 1.9, True, panels=True); front(b.side(ex, Z0, X1, Z1, 'e'), 14, 1.9, arched=False, low=False, lead=1)
    for x0, x1 in ((X0, wx), (ex, X1)): front(b.side(x0, Z0, x1, Z1, 's'), 3, 1.0, balcony=True); front(b.side(x0, Z0, x1, Z1, 'n'), 2, .6, fine=False)
    for x, d in ((wx, 'e'), (ex, 'w')):                                      # the court sides
        w = b.side(X0 if d == 'e' else x, mz1, x if d == 'e' else X1, Z1, d); front(w, 5, 1.5, True, base=False, panels=True, fine=False)
        w = b.side(X0 if d == 'e' else x, Z0, x if d == 'e' else X1, mz0, d); w.face(0, w.L, 0, B, 0, RU); w.face(0, w.L, B, C, 0, 'courtbrick', Pat(5, fy, 1.8, 3.2, .7, 2.6, .25, 0, 1, 2, **GL), 6, 9)
    w = b.wall((mz0 and wx, mz0), (ex, mz0)); L = w.L; w.face(0, L, 0, B, 0, RU); w.face(0, L, B, 41.2, 0, 'courtbrick', Pat(5.12, fy, 1.9, 3.2, .7, 2.6, .25, 0, 1, 2, **GL), 5, 9); w.box(0, L, 40.6, 41.0, 0, .3, T); w.face(0, L, 41.2, EV, 0, 'courtbrick')
    for u in (3.6, 6.3, 19.3, 22.): w.face(u - .75, u + .75, 42., 44.2, .02, T, Pat(1.5, 2.2, .1, 1.4, .1, 2.1, .1, 0, 1, 2, **GL))
    w = b.wall((ex, mz1), (wx, mz1)); w.face(0, w.L, 0, C, 0, G, Pat(4.8, 3.7, 1.7, 3.1, .7, 2.6, .25, 0, 1, 2, **GL), 5, 11)
    cornice(west, (0, 1, 2, 3)); cornice(east, (0, 1, 2, 3)); b.top(rect(wx, mz1 - 4, ex, mz1), C, 'roof')
    # the glazed storey under thin wide eaves: a pier, then four lights, bay after bay
    at = Pat(5.4, 4.2, .36, 5.04, .2, 4.0, .14, 0, 4, 1, .085, (.52, .53, .52), 3, (.26, .60, .66), .36, lit=.75, cool=.05, blinds=.1); hh = EV - .22
    for r, court in ((west, 'e'), (east, 'w')):
        q = grow(r, -.45); xs = [t[0] for t in q]; zs = [t[1] for t in q]; x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
        for d in 'nsew':
            w = b.side(x0, z0, x1, z1, d); L = w.L
            if d == court: w.face(0, L, C, hh, 0, 'glazed'); a = (0, 5.4) if d == 'w' else (L - 5.4, L); a = a if w.p(a[0], 0)[2] > -610 or w.p(a[1], 0)[2] > -610 else (L - a[1], L - a[0]); w.face(a[0], a[1], C, hh, .02, T, at, 1, 1)
            else:
                n = 14 if d in 'ew' else 3; w.face(0, L, C, hh, 0, T, at, n, 1)
                if not lod: [w.box(k * L / n - .26, k * L / n + .26, C, hh, 0, .14, T) for k in range(1, n)]; w.box(-.1, .42, C, hh, 0, .12, T); w.box(L - .42, L + .1, C, hh, 0, .12, T)
        e = grow(r, .42); b.quad([(p[0], hh, p[1]) for p in grow(r, .42)], (0, -1, 0), T); b.moulding(grow(q, 0), 0, [(0, hh - .28), (.18, hh - .2), (.18, hh)], T); b.moulding(e, 0, [(0, hh), (.03, hh + .02), (.05, EV - .02), (0, EV)], 'eavedark')
        ex0, ex1, ez0, ez1 = min(p[0] for p in e), max(p[0] for p in e), min(p[1] for p in e), max(p[1] for p in e); h = (ex1 - ex0) / 2; xm = (ex0 + ex1) / 2; b.frustum(rect(ex0, ez0, ex1, ez1), EV, rect(xm - .02, ez0 + h, xm + .02, ez1 - h), 48.75, 'tileroof')
    b.quad([(wx - 7, 48., mz0 + 7.), (ex + 7, 48., mz0 + 7.), (ex + 7, EV, mz0 - .3), (wx - 7, EV, mz0 - .3)], (0, 1, -.4), 'tileroof'); b.box(-1729.3, 44., (mz0 + 7. - 616.) / 2, ex - wx + 9, 4., -616. - mz0 - 7., G, 'roof'); w = b.wall((ex, -616.), (wx, -616.)); w.face(0, w.L, C, 48., 0, G)
    if not lod: w = b.wall((mz0 and wx, mz0), (ex, mz0)); w.box(0, w.L, EV - .2, EV, 0, .3, 'eavedark')
    for x, sx in ((X0, -1), (wx, 1), (ex, -1), (X1, 1)): [corner(x, z, sx, sz) for z, sz in ((Z0, -1), (Z1, 1))]
    # courts: the north one roofed over the ballroom, the south loggia with its columns, balconets and balustrade
    m = (Z0 + mz0) / 2; b.quad([(wx, 12.2, Z0), (ex, 12.2, Z0), (ex, 14., m), (wx, 14., m)], (0, 1, -.1), 'roofdark'); b.quad([(wx, 12.2, mz0), (ex, 12.2, mz0), (ex, 14., m), (wx, 14., m)], (0, 1, .1), 'roofdark'); w = b.wall((wx, Z0), (ex, Z0)); w.face(0, w.L, 0, 12.3, 0, RU, Pat(4.8, 6.5, 1.2, 3.6, 1.2, 5., .4, 1, 2, 2, .09, fr, 2, lit=.5), 5, 2)
    b.top(rect(wx, mz1, ex, Z1), 12.1, 'roof'); b.hip(rect(wx + 5, mz1 + 3, ex - 5, Z1 - 5), 12.1, 2.8, 5.8, 'machine'); w = b.wall((ex, Z1), (wx, Z1)); L = w.L; w.face(0, L, 0, 4.4, -1.9, RU, Pat(4.8, 4.4, .5, 4.3, 0, 3.7, .1, 0, 3, 1, .08, (.07, .06, .05), 3, lit=.7, cool=0, mirror=.15), 5, 1); w.face(0, L, 4.4, 9.4, -1.5, T, Pat(4.8, 5.0, 1.5, 3.3, 1.2, 4.3, .25, 0, 2, 3, .08, fr, 2, lit=.6, cool=0, glass=(.42, .55, .55), mirror=.16), 5, 1)
    w.quad([(0, 4.4, -1.9), (L, 4.4, -1.9), (L, 4.4, .1), (0, 4.4, .1)], (0, -1, 0), T); w.quad([(0, 9.4, -1.5), (L, 9.4, -1.5), (L, 9.4, .1), (0, 9.4, .1)], (0, -1, 0), CV); pw = L / 5
    for k in range(6):
        a = min(max(k * pw, .55), L - .55); w.box(a - .45, a + .45, 0, 8.9, -1.9, .06, T, always=True); w.box(a - .6, a + .6, 8.9, 9.4, -1.0, .24, T); w.box(a - .65, a + .65, B + .1, 12.7, -.3, .42, T, always=True)
        if not lod: [pyr(w, a + s_ * .4, 9.1, .2, .26, .24, .42) for s_ in (-1, 1)]
        if k < 5:
            c0, c1 = k * pw + .75, (k + 1) * pw - .75; w.box(c0 - .3, c1 + .3, 4.2, 4.5, -1.5, .35, T); w.box(c0, c1, 5.35, 5.5, -.15, .3, T); w.box(c0, c1, 12.25, 12.5, -.12, .3, T, always=True)
            for v0, v1, o in ((4.5, 5.35, .08), (B + .3, 12.25, .1)): [w.box(c0 + (t + .5) * .36 - .09, c0 + (t + .5) * .36 + .09, v0, v1, o - .09, o + .09, T, bottom=False) for t in range(int((c1 - c0) / .36))] if not lod else w.box(c0, c1, v0, v1, -.1, .1, T, always=True)
    w.box(0, L, 9.4, 10.0, -1.5, .1, CV); dent(w, 0, L, 10.0, 10.17, .0, .32, .58, .55, T); w.box(0, L, 10.0, B + .3, -.6, .5, T, always=True, shade=CV); w.box(L / 2 - 6.4, L / 2 + 6.4, 3.5, 4.2, -1.5, 3.6, 'eavedark', always=True); w.box(L / 2 - 6.5, L / 2 + 6.5, 4.05, 4.2, -1.5, 3.7, 'bronze')
    # the cupola: four round towers about arched lights, the hive on its drum with a shield on each side
    x, z = -1729., -624.; b.extrude(rect(x - 5.6, z - 6.3, x + 5.6, z + 6.3), 44.5, 55.9, T, 'roof'); K = 10 if lod else 20
    for a in (-1, 1):
        for c in (-1, 1): b.lathe(x + a * 5.2, z + c * 5.7, [(3.1, 45.), (3.1, 47.6), (2.75, 47.9), (2.75, 54.2), (2.85, 54.3), (2.85, 54.9), (3.15, 55.1), (3.2, 55.5), (2.9, 55.7), (2.9, 56.9), (2.6, 57.), (2.5, 56.4), (.01, 56.4)], T, K)
    for d in 'nsew':
        w = b.side(x - 5.75, z - 6.45, x + 5.75, z + 6.45, d); c = w.L / 2; R = [(c - 2.4, 46.5), (c + 2.4, 46.5), (c + 2.4, 55.5), (c, 56.7), (c - 2.4, 55.5)]; w.holes(c - 2.4, c + 2.4, 46.5, 55.5, [Hole(c, 48.3, 2.7, 6.2, 1, .7, Pat(1, 1, .1, .9, .02, .98, .1, 1, 2, 4, room=2, lit=1., cool=0, fw=.12, frame=fr, glass=(.4, .55, .55), mirror=.15), trim=(.35, .22), sill=(.4, .3, .3))], T, .6); w.poly([(c - 2.6, 55.5), (c + 2.6, 55.5), (c, 57.)], .75, T); w.edge([(c - 2.6, 55.5), (c + 2.6, 55.5), (c, 57.)], 0, .75, T); [w.quad([(u, 46.5, 0), (u, 46.5, .6), (u, 55.5, .6), (u, 55.5, 0)], w.N(s_, 0, 0), T) for u, s_ in ((c - 2.4, -1), (c + 2.4, 1))]
    b.lathe(x, z, [(4.6, 55.5), (4.6, 57.6), (4.25, 57.8), (4.1, 58.), (4.1, 59.2), (4.35, 59.4), (4.3, 59.6), (3.65, 59.7)], T, K); prof = [(3.6, 59.6)]
    for k in range(9): r0, r1 = (3.55 * math.cos(t / 9 * 1.42) for t in (k, k + 1)); y0, y1 = (59.7 + 4.15 * math.sin(t / 9 * 1.42) for t in (k, k + 1)); prof += [(r0 + .06, y0 + .06), ((r0 + r1) / 2 + .12, (y0 + y1) / 2), (r1 + .06, y1 - .04), (r1 - .02, y1)]
    b.lathe(x, z, (prof[::4] if lod else prof) + [(.2, 63.85), (.0, 64.)], T, K); b.bar((x, 63.8, z), (x, 73.5, z), .07, T)
    if not lod:
        for d in 'nsew':
            w = b.side(x - 3.75, z - 3.75, x + 3.75, z + 3.75, d); c = 3.75; n = 12
            for ru, rv, o0, o1, M in ((1.35, 1.65, -.6, .25, T), (.95, 1.2, .25, .10, 'shade')): P = [(c + ru * math.cos(q * 2 * math.pi / n), 60.2 + rv * math.sin(q * 2 * math.pi / n)) for q in range(n)]; w.poly(P, max(o0, o1) + (.02 if M == 'shade' else 0), M); (w.edge(P, o0, o1, M) if M == T else None)
            pyr(w, c, 60.2, .7, .9, .27, .6, T, 8); [pyr(w, c + s_ * 1.3, 58.6, .45, .5, .0, .45, T, 5) for s_ in (-1, 0, 1)]

LANDMARKS = [
    dict(id='church_office', name='Church Office Building', at=(-1632.6, -751.), ground=1325.4, fn=office, flood=(.55, .52, .46), refs=[(-1633, -790, 1325.), (-1633, -715, 1325.4), (-1708, -750, 1324.8), (-1556, -750, 1327.)], outline=rect(-1704, -783, -1562, -720)),
    dict(id='joseph_smith_memorial', name='Joseph Smith Memorial Building', at=(-1729.2, -631.5), ground=1320.6, fn=hotel, flood=(.85, .75, .58), refs=[(-1764, -585, 1320.1), (-1695, -585, 1321.5), (-1764, -630, 1320.4), (-1729, -580, 1320.8)], outline=rect(-1760, -671, -1699, -592)),
]
