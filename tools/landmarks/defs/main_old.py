# Main Street and South Temple, the old and the middle-aged: Alta Club, First Presbyterian Church, Eagle Emporium, 143 South Main (Tribune), 170 South Main, 36 South State (Beneficial), 215 South State, Zions Bank on 400 South
from kit import *
SILL = 1.5
def vouss(w, u, ys, r0, r1, n, o, mat, jamb=0., skew=.05):
    """Rough arch stones, every other one standing out a little more; jamb: how far they go on down the sides."""
    if w.s.lod: return
    for k in range(n):
        a, e = math.pi * k / n, math.pi * (k + 1) / n; q = o + (skew if k % 2 else 0); R = r1 + (.06 if k % 2 else 0); P = [(u + r0 * math.cos(a), ys + r0 * math.sin(a)), (u + R * math.cos(a), ys + R * math.sin(a)), (u + R * math.cos(e), ys + R * math.sin(e)), (u + r0 * math.cos(e), ys + r0 * math.sin(e))]; w.poly(P, q, mat); w.edge(P[1:3], 0, q, mat, closed=False); w.edge(P[:2], 0, q, mat, closed=False); w.edge(P[2:], 0, q, mat, closed=False); w.edge(P[3:] + P[:1], 0, q, mat, closed=False)
    m = int(round(jamb / .42)); [w.box(u + s * (r0 + r1) / 2 - (r1 - r0) / 2 - (.1 if k % 2 else 0) * (s > 0) * 0, u + s * (r0 + r1) / 2 + (r1 - r0) / 2, ys - (k + 1) * jamb / m, ys - k * jamb / m, 0, o + (skew if k % 2 else 0), mat, bottom=False) for k in range(m) for s in (-1, 1)]
def rail(w, u0, u1, y, h, o, mat, step=.16, r=.018, ends=0.):
    """An iron railing standing at o; ends: returns to the wall."""
    if w.s.lod: return w.face(u0, u1, y + h * .8, y + h, o, mat)
    n = int((u1 - u0) / step); [w.box(u0 + k * (u1 - u0) / n - r, u0 + k * (u1 - u0) / n + r, y, y + h, o - r, o + r, mat, top=0, bottom=False) for k in range(n + 1)]
    for v in (y + .05, y + h): w.box(u0, u1, v - .025, v + .025, o - .03, o + .03, mat)
    if ends:
        for u in (u0, u1): [w.box(u - .025, u + .025, v - .025, v + .025, o - ends, o, mat) for v in (y + .05, y + h)]; [w.box(u - r, u + r, y, y + h, o - ends * k / 6 - r, o - ends * k / 6 + r, mat, top=0, bottom=False) for k in range(1, 6)]
def dormer(w, u, he, hw, yb, ye, yp, of, oe, op, ob, wall, roof, pat, n=3):
    """A low hipped dormer: eave half width, wall half width; foot, eave, ridge; front wall, eave, ridge end and back in o."""
    w.box(u - hw, u + hw, yb, ye, ob, of, wall, top=0, bottom=False, always=True, front=False); w.face(u - hw, u + hw, yb, ye, of, wall, pat, n=n, f=1)
    w.s.tri([w.p(u - he, ye, oe), w.p(u + he, ye, oe), w.p(u, yp, op)], w.N(0, oe - op, yp - ye), roof, uv=[(0, 0), (2 * he, 0), (he, math.hypot(oe - op, yp - ye))])
    for s in (-1, 1): w.quad([(u + s * he, ye, oe), (u + s * he, ye, ob), (u, yp, ob), (u, yp, op)], w.N(s * (yp - ye), he, 0), roof, uv=[(0, 0), (oe - ob, 0), (oe - ob, math.hypot(he, yp - ye)), (oe - op, math.hypot(he, yp - ye))]); w.quad([(u + s * he, ye - .16, oe), (u + s * he, ye - .16, ob), (u + s * he, ye, ob), (u + s * he, ye, oe)], w.N(s, 0, 0), wall)
    w.face(u - he, u + he, ye - .16, ye, oe, wall); w.quad([(u - he, ye - .16, oe), (u + he, ye - .16, oe), (u + he, ye - .16, ob), (u - he, ye - .16, ob)], (0, -1, 0), wall, ao=.6)

mat('alta', (.290, .254, .207), .88, 'concrete', 2.6, course=.62, block=1.35, joint=.02, js=.45, grime=.55, alt=(.215, .190, .158), var=.55); mat('altabase', (.225, .200, .168), .92, 'stone', 1.6, course=.5, block=1.0, joint=.035, js=.6, grime=.6, alt=(.165, .150, .128), var=.6); mat('altatrim', (.235, .205, .165), .85, 'concrete', 2., grime=.6); mat('altaroof', (.070, .072, .075), .92, 'slate', 3., course=.18, block=.3, joint=.012, js=.5, alt=(.10, .10, .10), var=.6); mat('altaarch', (.262, .230, .188), .9, 'stone', 1.7, grime=.55); mat('void', (.022, .021, .020), .9, 'none', 9.); mat('altadoor', (.085, .036, .016), .55, 'wood', 1.6); mat('altawood', (.105, .090, .072), .7, 'plaster', 2., grime=.4); mat('altairon', (.018, .019, .021), .5, 'metal', 2.); mat('altabrick', (.27, .22, .15), .9, 'brick', 2.2, grime=.5, alt=(.23, .18, .12), var=.3); mat('copper', (.36, .17, .11), .5, 'metal', 2., metal=.4)
AS = dict(glass=(.45, .56, .60), mirror=.14, frame=(.085, .075, .062), fw=.075, lit=.35, cool=.05, blinds=.55, room=1)
# photos: Commons "So Temple St (5-17-24) 5222 (5-17-24).jpg", "So Temple St (5-17-24) 5224.jpg", "So Temple St (5-17-24) 5229 (5-17-24).jpg" (CC BY-SA 4.0, Chris Light)
def alta(b):
    """1898: a stone Italian villa under a wide low roof; the loggia looks to State Street, the porch to South Temple."""
    S, B, T, W, R, I = 'alta', 'altabase', 'altatrim', 'altawood', 'altaroof', 'altairon'; b.m = S; b.small = .45; b.floodf = lambda x, y, z, n: .22 * math.exp(-y / 7.)
    x0, x1, z0, z1 = -1516.4, -1467.4, -551.6, -529.1; zr = -549.7; xa, xc, xd, xe = -1504.3, -1499.0, -1486.9, -1474.; E = 12.5; Y = 5.95
    seg = lambda u, w=1.7: Hole(u, 6.15, w, 2.25, 2, .28, Pat(1, 1, px=2, py=2, **AS), mat=S)
    top = lambda u, w=1.8: Hole(u, 10.5, w, 1.85, 0, .28, Pat(1, 1, px=3, py=2, **AS), mat=S)
    low = lambda u, f=1.9, t=4.25, w=1.6, **k: Hole(u, f, w, t - f, 1, .4, Pat(1, 1, px=1, py=2, **{**AS, **k}), mat=B)
    def front(w, u0, u1, lo, mid, up, wood=True, rough=()):
        w.holes(u0, u1, -1.2, 5.4, lo, B); w.face(u0, u1, 5.4, Y, 0, S); w.holes(u0, u1, Y, 9.6, mid, S); w.holes(u0, u1, 9.6, E, up, S)
        w.box(u0, u1, 4.95, 5.07, 0, .06, T); w.box(u0, u1, 5.52, 5.72, 0, .16, T); w.box(u0, u1, 5.72, 5.95, 0, .32, T, shade=S)
        for h in lo:
            if h.arch == 1: vouss(w, h.x, h.y + h.h - h.w / 2, h.w / 2 + .02, h.w / 2 + .62, 13, .10, 'altaarch', min(h.h - h.w / 2, 1.5) if h.x not in rough else 0)
        for h in up:
            if h.arch: continue
            w.box(h.x - h.w / 2 - .18, h.x + h.w / 2 + .18, 10.32, 10.5, 0, .22, T); [w.box(h.x + s * h.w * .32 - .08, h.x + s * h.w * .32 + .08, 10.14, 10.32, 0, .16, T) for s in (-1, 1)]
        w.box(u0, u1, E - .13, E, 0, .16, T); w.dentils(u0, u1, E - .25, E - .13, 0, .12, .42, .5, T)
    # ---- State Street
    w = b.side(x0, z0, x1, z1, 'w'); L = w.L
    door = Hole(11.35, .35, 1.65, 2.65, 1, .55, None, 'altabase', back='altadoor'); lg = [Hole(11.45 + (k - 2) * 1.42, 10.12, 1.04, 2.0, 1, 1.5, Pat(1, 1, px=2, py=2, **{**AS, 'lit': .5}), mat=S) for k in range(5)]
    front(w, 0, L, [low(2.6), low(8.6, 1.4, 2.95, 1.7), door, Hole(14.6, 2.05, 2.1, 1.6, 0, .35, Pat(1, 1, px=3, py=2, **AS), mat=B), low(19.95), Hole(19.95, .05, 1.6, .95, 0, .3, Pat(1, 1, px=2, py=1, **AS), mat=B)], [seg(u) for u in (2.6, 5.45, 9.0, 11.5, 14.05, 17.3, 19.95)], [top(2.6), top(5.45), *lg, top(17.3), top(19.95)], rough=(8.6, 11.35))
    for h in lg: vouss(w, h.x, 11.60, .52, .84, 9, .05, S, 0, .02)
    for k in range(6): u = 11.45 + (k - 2.5) * 1.42; w.box(u - .22, u + .22, 11.38, 11.6, 0, .1, T); w.column(u, 10.12, 11.38, .13, .02, S, 8) if 0 < k < 5 else None
    w.box(7.65, 15.25, 9.86, 10.12, 0, .95, T, always=True, shade=S); [w.prism(7.95 + k * 7.0 / 9, .2, [(0, 9.4), (.18, 9.42), (.75, 9.72), (.8, 9.86), (0, 9.86)], T) for k in range(10)]; rail(w, 7.72, 15.18, 10.12, .95, .88, I, .15, .015, .88)
    for u in (10.25, 12.78): w.box(u - .36, u + .36, 6.1, 7.95, 0, .1, S); w.box(u - .44, u + .44, 7.95, 8.15, 0, .2, T)
    q = Pat(1.65, 2.65, .0, 1.65, .0, 2.65, .1, 1, 2, 1, frame=(.10, .045, .02), fw=.3, glass=(.4, .38, .34), room=0, lit=.6); w.face(10.6, 12.1, .35, 2.2, -.5, 'altadoor', Pat(1.5, 1.85, .95, 1.35, 1.1, 1.6, .05, 1, 1, 1, frame=(.1, .05, .02), glass=(.4, .4, .38), lit=.8)) if not b.lod else None
    [w.box(11.35 - 1.6, 11.35 + 1.6, -1.2, .35 - k * .17, 0, 1. + k * .32, T, always=not k) for k in range(3)]
    cu0, cu1 = 6.6, 17.5; w.quad([(cu0, 4.55, 1.05), (cu1, 4.55, 1.05), (cu1 - .5, 5.2, 0), (cu0 + .5, 5.2, 0)], None, R); [w.s.tri([w.p(u, 4.55, 1.05), w.p(u, 4.55, 0), w.p(u - s * .5, 5.2, 0)], w.N(s, .6, 0), R) for u, s in ((cu0, -1), (cu1, 1))]; w.face(cu0, cu1, 4.4, 4.55, 1.05, I); w.quad([(cu0, 4.4, 1.05), (cu1, 4.4, 1.05), (cu1, 3.95, 0), (cu0, 3.95, 0)], w.N(0, -1, .4), I, ao=.7)
    if not b.lod:
        for k in range(24): w.boss(cu0 + (k + .5) * (cu1 - cu0) / 24, 4.17, .2, .16, .54, .72, I, 5)
        for u in (10.1, 12.75): w.box(u - .13, u + .13, 3.1, 3.55, .22, .48, 'lampglow'); w.box(u - .17, u + .17, 3.55, 3.75, .18, .52, I); w.box(u - .04, u + .04, 2.85, 3.1, 0, .4, I)
        b.bar(w.p(7.0, 8.75, 1.15), w.p(7.0, 24.4, 1.15), .05, 'steel', 6); b.bar(w.p(7.0, 8.85, 0), w.p(7.0, 8.85, 1.2), .06, I); b.bar(w.p(7.0, 12.1, 0), w.p(7.0, 12.1, 1.2), .05, I); b.lathe(w.p(7, 0, 1.15)[0], w.p(7, 0, 1.15)[2], [(.02, 24.35), (.1, 24.5), (0, 24.65)], 'gold', 6)
        for u in (.55, 21.2): b.bar(w.p(u, -.4, .1), w.p(u, 12.2, .1), .06, I)
    # ---- South Temple: pavilion, porch, middle, long wall, pavilion
    n = b.wall((x0, z0), (xa, z0)); U = lambda x: xa - x; f3 = [U(x) for x in (x0 + 2.6, x0 + 5.95, x0 + 9.3)]; front(n, 0, n.L, [low(u) for u in f3], [seg(u) for u in f3], [top(u) for u in f3])
    n = b.wall((xc, z0), (xd, z0)); f3 = [xd - (xc + d) for d in (2.2, 5.7, 9.3)]; front(n, 0, n.L, [low(u) for u in f3], [seg(u, 1.6) for u in f3], [top(u, 1.6) for u in f3])
    n = b.wall((xd, zr), (xe, zr)); f4 = [(k + .5) * n.L / 4 for k in range(4)]; front(n, 0, n.L, [low(u, w=1.35) for u in f4], [seg(u, 1.45) for u in f4], [top(u, 1.45) for u in f4])
    n = b.wall((xe, z0), (x1, z0)); f2 = (1.85, 4.35); front(n, 0, n.L, [low(u, w=1.35) for u in f2], [seg(u, 1.4) for u in f2], [top(u, 1.4) for u in f2])
    for x, s in ((xa, 1), (xc, -1), (xd, 1), (xe, -1)):                       # the returns
        r = b.wall(*(((x, z0), (x, zr)) if s > 0 else ((x, zr), (x, z0)))); r.face(0, r.L, -1.2, 5.4, 0, B); r.face(0, r.L, 5.4, E, 0, S)
    n = b.wall((xa, zr), (xc, zr)); l = n.L; n.face(0, l, -1.2, Y, 0, B); n.holes(0, l, Y, 9.3, [Hole(l / 2, 6.1, 1.6, 2.6, 0, .2, Pat(1, 1, px=2, py=2, **AS), mat=S)], S); n.holes(0, l, 9.3, E, [Hole(3.2, 9.9, 1.6, 2.4, 0, .25, Pat(1, 1, px=1, py=2, **AS), mat=S), Hole(1.1, 9.9, .7, 2.4, 0, .25, Pat(1, 1, px=1, py=2, **AS), mat=S)], S); n.box(0, l, E - .13, E, 0, .16, T)
    n = b.wall((xa, z0 + .1), (xc, z0 + .1)); n.holes(0, l, -1.2, 5.4, [Hole(l / 2 + s * 1.22, .95, 1.9, 3.2, 1, .5, None, B, back='void') for s in (-1, 1)], B); n.face(0, l, 5.4, Y, .06, T); n.box(-.0, l, 5.72, 5.95, 0, .3, T)
    for u in (.3, l - .3): n.box(u - .3, u + .3, 5.95, 9.0, -.5, .02, W, always=True)
    for u in (l / 2 - .85, l / 2 + .85): n.box(u - .15, u + .15, 5.95, 9.0, -.3, 0, W)
    n.quad([(0, 5.95, .1), (l, 5.95, .1), (l, 5.95, -1.8), (0, 5.95, -1.8)], (0, 1, 0), T); n.box(-.25, l + .25, 9.0, 9.42, -1.8, .55, W, always=True); rail(n, -.1, l + .1, 9.42, 1.0, .42, 'altairon', .13, .014)
    n.column(l / 2, .95, 3.2, .2, .02, T, 8); [n.box(l / 2 - 2.6 - k * .0, l / 2 + 2.6, -1.2, .95 - k * .17, 0, .5 + k * .34, T, always=k in (0, 4)) for k in range(6)]; [(n.box(l / 2 + s * 2.85 - .2, l / 2 + s * 2.85 + .2, -1.2, 1.15, 0, 2.6, T, always=True), n.column(l / 2 + s * 2.85, 1.15, 3.0, .09, 2.3, I, 6), n.box(l / 2 + s * 2.85 - .16, l / 2 + s * 2.85 + .16, 3.0, 3.5, 2.14, 2.46, 'lampglow')) for s in (-1, 1)]
    # ---- the yard side: a stone end, then brick; the east wall stands against its neighbour
    s_ = b.side(x0, z0, x1, z1, 's'); e = 5.2; front(s_, 0, e, [], [seg(1.4, 1.2), seg(3.6, 1.2)], [top(1.4, 1.2), top(3.6, 1.2)])
    K = 'altabrick'; nk = x1 - xa; P = Pat(3.3, 3.6, 1.05, 2.25, .9, 2.8, .2, 2, 1, 2, **AS); zz = -530.6
    for a, c, z in ((x0 + e, -1504.6, z1), (-1500., x1 - 3.6, z1), (-1504.6, -1500., zz)):
        w = b.wall((c, z), (a, z)); w.face(0, w.L, -1.2, 1.6, 0, K); w.face(0, w.L, 1.6, E, 0, K, P, None, 3)
    [b.wall(*q).face(0, 1.5, -1.2, E, 0, K) for q in (((-1504.6, z1), (-1504.6, zz)), ((-1500., zz), (-1500., z1)))]; w = b.wall((x1, z1 - 3.4), (x1 - 3.6, z1)); w.face(0, w.L, -1.2, E, 0, K); w = b.wall((x1, z0), (x1, z1 - 3.4)); w.face(0, w.L, -1.2, E, 0, K)
    b.extrude(rect(-1506.2, z1, -1498.2, -525.4), -1.2, 3.7, K, 'roof')
    if not b.lod:
        w = b.side(x0, z0, x1, z1, 's')                                        # fire escape
        for v in (5.3, 8.8): w.box(23.5, 27.5, v, v + .08, 0, 1.1, I); rail(w, 23.5, 27.5, v + .08, .95, 1.08, I, .3, .015, 1.08); b.bar(w.p(23.6, v, .1), w.p(23.6, v - 1.1, 0), .03, I); b.bar(w.p(27.4, v, 1.), w.p(27.4, v - 1.1, 0), .03, I)
        b.bar(w.p(26.8, 5.4, .8), w.p(24.2, 8.8, .8), .05, I)
    # ---- the roof: planes from the lidar, eave 12.75, flat at 16.0
    H = 16.; ye = 12.72; X0, X1, Zn, Zr, Zs = -1517.6, -1466.4, -552.65, -550.65, -528.; a0, a1, c0, c1 = -1510.3, -1472.7, -544.5, -535.
    def eave(p, q, wl):
        """gutter and soffit; wl: how far the wall stands back"""
        w = b.wall(p, q); w.box(0, w.L, ye - .2, ye, -.12, .06, I, always=True, bottom=False); w.quad([(0, ye - .2, 0), (w.L, ye - .2, 0), (w.L, ye - .2, -wl), (0, ye - .2, -wl)], (0, -1, 0), W, ao=.55)
        if not b.lod: [w.box(k * .8, k * .8 + .1, ye - .3, ye - .2, -wl, -.1, W, top=0) for k in range(1, int(w.L / .8) + 1)]
    n3 = lambda q: b.quad(q, None, R)
    N = [(X0, xa + .3, Zn), (xa + .3, xc - .3, Zr), (xc - .3, xd + .3, Zn), (xd + .3, xe - .3, Zr), (xe - .3, X1, Zn)]
    for a, c, z in N:
        ta, tc = (a0 if a == X0 else a), (a1 if c == X1 else c); b.quad([(c, ye, z), (a, ye, z), (ta, H, c0), (tc, H, c0)], (0, (c0 - z), -(H - ye)) and None, R); eave((a, z), (c, z), 1.05 if z == Zn else .95)
        for x, s, on in ((a, -1, a != X0), (c, 1, c != X1)):
            if on and z == Zn: b.tri([(x, ye, Zn), (x, ye, Zr), (x, H, c0)], (s, 0, 0), R); b.quad([(x, ye - .2, Zn), (x, ye - .2, Zr), (x, ye, Zr), (x, ye, Zn)], (s, 0, 0), W)
    b.quad([(X0, ye, Zn), (X0, ye, Zs), (a0, H, c1), (a0, H, c0)], None, R); eave((X0, Zs), (X0, Zn), 1.2)
    xs = -1470.2; b.quad([(X1, ye, Zs - 4.2), (X1, ye, Zn), (a1, H, c0), (a1, H, c1)], None, R); b.quad([(xs, ye, Zs), (X1, ye, Zs - 4.2), (a1, H, c1), (a1 - .01, H, c1)], None, R); eave((X1, Zn), (X1, Zs - 4.2), 1.); eave((X1, Zs - 4.2), (xs, Zs), 1.)
    for a, c, z in ((X0, -1504.3, Zs), (-1504.3, -1500., -529.8), (-1500., xs, Zs)):
        ta, tc = (a0 if a == X0 else a), (a1 if c == xs else c); b.quad([(a, ye, z), (c, ye, z), (tc, H, c1), (ta, H, c1)], None, R); eave((c, z), (a, z), 1.1 if z == Zs else .8)
        if z != Zs: [b.tri([(x, ye, Zs), (x, ye, z), (x, H, c1)], (s, 0, 0), R) for x, s in ((a, 1), (c, -1))]
    b.top(rect(a0, c0, -1495., c1), H, 'roofwhite'); b.top(rect(-1495., c0, a1, c1), H, 'roof'); b.top(rect(x0, z0, x1, z1 - 3.4), 11.9, W, down=True) if 0 else None
    DP = Pat(1, 1, .08, .92, .12, .9, .15, 0, 1, 1, **{**AS, 'room': 0, 'lit': .15}); d3 = lambda hw, h: like(DP, 2 * hw / 3, h)
    w = b.side(x0, z0, x1, z1, 'w')
    for u in (11.3, 16.5): dormer(w, u, 2.35, 1.6, 12.9, 14.2, 15.2, -.3, .15, -1.9, -4.6, W, R, d3(1.6, 1.3))
    def nd(x, z, he, hw, yp=15.1): dormer(b.wall((x - 5, z), (x + 5, z)), 5., he, hw, 13., 14.0, yp, -.45, 0., -2.2, -5., W, R, d3(hw, 1.))
    nd(-1510.5, z0 - .2, 2.4, 1.6); nd(-1492.7, z0 - .2, 2.4, 1.6); nd(-1483.6, zr - .5, 2.0, 1.4); nd(-1477.9, zr - .5, 2.0, 1.4)
    for x in (-1489.2, -1476.9): dormer(b.wall((x + 5, z1 + .2), (x - 5, z1 + .2)), 5., 2.1, 1.5, 13., 14.1, 15.2, -.45, 0., -2.0, -5., W, R, d3(1.5, 1.))
    b.extrude(rect(-1484.2, -533.6, -1480.8, -529.4), 12.8, 16.9, W, 'roof'); b.extrude(rect(-1489.2, -543.2, -1480.8, -539.2), H, 17.4, 'machine', 'roof'); b.extrude(rect(-1499., -537.2, -1495.3, -533.4), 14., 17.1, W, 'roof')
    for x, z, h, wx, wz in ((-1507.2, -538.8, 1.3, 1.7, 2.6), (-1501.5, -541.3, .7, 3.2, 1.6), (-1475.1, -541.5, 1., 1.8, 3.), (-1475., -535.4, 1.3, 3., 1.6)): b.box(x, H, z, wx, h, wz, 'machine')
    b.box(-1469., 13., -534.4, 1.3, 3.4, 2.6, K, 'dark')
    x, z = -1515.2, -544.4; b.box(x, 12.6, z, 1.75, 3.75, 1.95, S); c = rect(x - .87, z - .97, x + .87, z + .97)                                    # the great chimney
    for w in b.walls(c, 0.): w.holes(0, w.L, 15.6, 16.75, [Hole(w.L / 2 + (k - 1) * .5, 15.95, .3, .5, 1, .3, None, S, back='void', seg=6) for k in range(3)], S); w.box(-.05, w.L + .05, 15.45, 15.6, 0, .08, T)
    b.extrude(grow(c, .38), 16.75, 16.95, W, None); b.quad([(p[0], 16.75, p[1]) for p in grow(c, .38)], (0, -1, 0), W, ao=.6); b.frustum(grow(c, .38), 16.95, grow(c, -.55), 17.35, 'copper', 'copper')

mat('fpstone', (.315, .138, .080), .92, 'stone', 1.5, course=.36, block=.85, joint=.022, js=.5, grime=.45, alt=(.245, .112, .070), var=.55); mat('fptrim', (.355, .165, .095), .85, 'concrete', 2.2, course=.5, block=1.1, joint=.010, js=.3, grime=.35, alt=(.41, .20, .115), var=.35); mat('fproof', (.150, .134, .122), .92, 'slate', 3., course=.18, block=.28, joint=.012, js=.5, alt=(.115, .103, .096), var=.5); mat('fplead', (.050, .052, .050), .7, 'none', 9.); mat('fpcap', (.110, .125, .112), .6, 'metal', 2.)
FG = dict(room=2, glass=(.34, .50, .47), mirror=.09, lit=.8, cool=.1, blinds=0, frame=(.045, .046, .044), fw=.05); FL = dict(room=2, glass=(.10, .09, .08), mirror=.03, lit=0., blinds=0, frame=(.07, .06, .05), fw=.09)
def tracery(w, h, n, o, m, r=.045, rings=True):
    """Mullions that run on as crossing arcs under a pointed arch (Hole arch 3), a ring in the head."""
    if w.s.lod: return
    c = h.w / 2; R = 2 * c * .95; hh = math.sqrt(R * R - (R - c) ** 2); ys = h.y + h.h - hh
    for k in range(1, n):
        u = h.x - c + k * h.w / n; w.box(u - r, u + r, h.y, ys, o - r, o + r, m, top=0, bottom=False)
        for s in (-1, 1):
            cu = u - s * R; pts = [(u, ys)]                                   # the arc that leans to -s
            for j in range(1, 7):
                q = math.radians(11) * j; p = (cu + s * R * math.cos(q), ys + R * math.sin(q)); e = h.x + (c - R) * -s * -1 if 0 else h.x - s * c + s * R
                if math.hypot(p[0] - e, p[1] - ys) > R: break
                pts.append(p)
            [b_ for b_ in (w.s.bar(w.p(*p, o), w.p(*q, o), r * .8, m) for p, q in zip(pts, pts[1:]))]
    if rings: q = c / n * 1.9; y = h.y + h.h - c * .62; P = [(h.x + q * math.cos(k * math.pi / 5), y + q * math.sin(k * math.pi / 5)) for k in range(10)]; [w.s.bar(w.p(*P[k], o + .03), w.p(*P[(k + 1) % 10], o + .03), r, m) for k in range(10)]
def pinnacle(b, x, z, y, h, r, m):
    """A square shaft with four gablets and a crocketed spirelet; y: foot, h: whole height."""
    q = rect(x - r, z - r, x + r, z + r); y1 = y + h * .26; b.extrude(q, y, y1, m, None)
    if not b.lod:
        b.moulding(q, y + h * .04, [(0, 0), (.09, .05), (.09, .12), (0, .2)], m)
        for w in b.walls(q, 0.): w.gable(-.06, w.L + .06, y1 - .12, r * 1.9, .09, m); [w.quad([(w.L / 2 + s * (r + .06), y1 - .12, .09), (w.L / 2, y1 - .12 + r * 1.9, .09), (w.L / 2, y1 - .12 + r * 1.9, -r), (w.L / 2 + s * (r + .06), y1 - .12, -r)], None, m) for s in (-1, 1)]
    top = y + h * .90; b.frustum(grow(q, -.10), y1, [(x, z)], top, m); 
    if b.lod: return
    for k in range(5):
        f = (k + .8) / 6; e = (r - .10) * (1 - f) + .05; yy = y1 + f * (top - y1); [b.box(x + a * e, yy, z + c * e, .15 - .012 * k, .15, .15 - .012 * k, m) for a in (-1, 1) for c in (-1, 1)]
    b.box(x, top - .32, z, .1, h * .1 + .3, .1, m); b.box(x, top + .0, z, .36, .13, .13, m); b.box(x, top + .0, z, .13, .13, .36, m)
def cren(w, u0, u1, y, h, mat, cap, t=.35, step=1.3, gap=.34, o=.04):
    """A battlement with broad teeth and coped tops, standing from y to y + h."""
    n = max(1, round((u1 - u0 + gap) / step)); d = (u1 - u0 + gap) / n; w.box(u0, u1, y, y + h * .45, -t, o, mat, top=cap, always=True, bottom=False); w.quad([(u0, y, -t), (u1, y, -t), (u1, y + h * .45, -t), (u0, y + h * .45, -t)], w.N(0, 0, -1), mat)
    if w.s.lod and d < 1.6: return w.box(u0, u1, y + h * .45, y + h * .85, -t, o, mat, top=cap, always=True, bottom=False)
    for k in range(n): a = u0 + k * d; w.box(a, a + d - gap, y + h * .45, y + h, -t, o, mat, top=0, bottom=False, always=True); w.quad([(a, y + h * .45, -t), (a + d - gap, y + h * .45, -t), (a + d - gap, y + h, -t), (a, y + h, -t)], w.N(0, 0, -1), mat); w.box(a - .05, a + d - gap + .05, y + h, y + h + .09, -t - .05, o + .07, cap, always=True)
def coping(w, c, h, v0, v1, o0, o1, m, t=.3):
    """The two raking copings of a gable."""
    for s in (-1, 1): w.quad([(c + s * h, v0, o1), (c, v1, o1), (c, v1, o0), (c + s * h, v0, o0)], w.N(s * (v1 - v0), h, 0), m); w.quad([(c + s * h, v0 - t, o1), (c, v1 - t, o1), (c, v1, o1), (c + s * h, v0, o1)], w.N(), m); b_ = None if w.s.lod else w.quad([(c + s * h, v0 - t, o1), (c, v1 - t, o1), (c, v1 - t, o1 - .12), (c + s * h, v0 - t, o1 - .12)], w.N(-s * (v1 - v0), -h, 0), m, ao=.6)
def cross(b, x, y, z, m, a=0): b.lod or (b.box(x, y, z, .16, .85, .16, m), b.box(x, y + .42, z, .16 if a else .6, .16, .6 if a else .16, m), b.box(x, y + .1, z, .34, .14, .34, m))
# photos: Commons "First Presbyterian Church - Salt Lake City 01..05.jpg" (CC BY-SA 4.0, Farragutful), "First Presbyterian Church of Salt Lake City 20170306.jpg" (CC BY-SA 4.0, Suicasmo), "First Presbyterian Church, Salt Lake City, Utah, USA.jpg", "1st Presbyterian Church, Salt Lake City.jpg" (CC BY-SA 4.0, David Jay Fullmer), "First Presbyterian Church - Salt Lake City, Utah - 27 April 2025.jpg" (CC0, Beneathtimp)
def presbyterian(b):
    """1903-06, Walter Ware: red Utah sandstone, a cross under steep roofs, four gable fronts with pinnacles, the battlemented corner tower."""
    S, T, RF, C, D = 'fpstone', 'fptrim', 'fproof', 'fpcap', 'fplead'; b.m = S; b.small = .5; b.floodf = lambda x, y, z, n: .4 * math.exp(-max(y, 0) / 9.) + .06; B0 = -1.6
    cx, cz, RI, sl = -859.7, -616.65, 19.35, 1.28; ptd = lambda u, y, w, h, d=.32, tr=.26, seg=8: Hole(u, y, w, h, 3, d, Pat(1, 1, 0, 1, 0, 1, 0, 0, 1, 1, **{**FG, 'fw': .03}), trim=(tr, .07), mat=T, seg=seg)
    def lights(w, h, n=2): tracery(w, h, n, -h.depth + .07, D, .035, False); w.s.lod or n < 2 or [w.s.bar(w.p(h.x + .3 * h.w * math.cos(k * math.pi / 4), h.y + h.h * .74 + .3 * h.w * math.sin(k * math.pi / 4), -h.depth + .09), w.p(h.x + .3 * h.w * math.cos((k + 1) * math.pi / 4), h.y + h.h * .74 + .3 * h.w * math.sin((k + 1) * math.pi / 4), -h.depth + .09), .04, D) for k in range(8)]
    def band(w, u0, u1, y, h=.24, o=.13): w.box(u0, u1, y - h, y, 0, o, T, shade=S)
    # ---- the four gable fronts
    def gfront(a, c, big=True, foot=B0, low=0.):
        w = b.wall(a, c); L = w.L; m = L / 2; g = 3.85; hs = [Hole(m, 5.6, 6.1, 7.4, 3, .5, Pat(1, 1, 0, 1, 0, 1, 0, 0, 1, 1, **{**FG, 'fw': .03}), trim=(.42, .14), mat=T, seg=16)] if big else []; tri = Hole(m, 14.55, 1.9, 1.8, 3, .3, Pat(1, 1, 0, 1, 0, 1, 0, 0, 1, 1, **{**(FG if big else FL), 'fw': .03}), trim=(.34, .1), mat=T, seg=10)
        w.holes(0, L, foot, 13.9, hs, S); r = tri.ring(tri.seg if not b.lod else 3); w.poly([(0, 13.9), (L, 13.9), (L, 14.35), (m + g, 14.9), (m, RI + .45), (m - g, 14.9), (0, 14.35)], 0, S, [r]); d = tri.depth if not b.lod else 0
        d and w.edge(r, -d, 0, T, True, .7); w.poly(r, -d, 'dark', pat=like(tri.pane, tri.w, tri.h), uv0=(m - tri.w / 2, tri.y))
        if not b.lod: q = tri.ring(tri.seg, .34); A, Q = r[1:] + r[:1], q[1:] + q[:1]; w.band(A, Q, .1, T); w.edge(Q, 0, .1, T, closed=False); w.box(m - 1.3, m + 1.3, 14.25, 14.55, 0, .1, T); [w.s.bar(w.p(m, 15.2, -.22), w.p(m + math.sin(t) * 1.1, 15.2 + math.cos(t) * 1.0, -.22), .05, D) for t in (math.pi / 3, -math.pi / 3, math.pi)]
        for h in hs: tracery(w, h, 8, -.40, D, .055)
        if big: w.box(m - 3.4, m + 3.4, 5.35, 5.6, 0, .25, T)
        coping(w, m, g + .12, 14.95, RI + .75, -.55, .16, T); w.quad([(m - g, 14.9, -.5), (m, RI + .45, -.5), (m + g, 14.9, -.5), (m, 14.9, -.5)], w.N(0, 0, -1), S)
        for s in (-1, 1):
            u = m + s * 4.4; w.box(u - .6, u + .6, foot, 11.3, 0, .62, S, top=0, always=True); w.slope(u - .6, u + .6, 11.3, 11.75, .4, .62, T); w.box(u - .6, u + .6, 11.3, 13.7, 0, .4, S, top=0); w.gable(u - .68, u + .68, 13.7, 1.25, .48, T); [w.quad([(u + e * .68, 13.7, .48), (u, 14.95, .48), (u, 14.95, -.3), (u + e * .68, 13.7, -.3)], None, T) for e in (-1, 1)] if not b.lod else None
            u2 = m + s * (L / 2 - .3); w.box(u2 - .3, u2 + .3, foot, 14.35, -.9, .02, S, top=T, always=True, bottom=False); band(w, u2 - .34, u2 + .34, 14.5, .2, .1); x, _, z = w.p(m + s * 4.3, 0, -.55); pinnacle(b, x, z, 14.2, 5.35, .5, T)
        x, _, z = w.p(m, 0, -.2); cross(b, x, RI + .6, z, T, abs(w.n[0]) > .5)
        return w
    h = 5.55; xE, xW, zS, zN = -848.0, -871.8, -600.95, -627.9
    ws = gfront((cx + h, zS), (cx - h, zS)); gfront((xE, cz - h), (xE, cz + h)); gfront((xW, cz + h), (xW, cz - h)); gfront((cx - h, zN), (cx + h, zN), False, 8.)
    ev = 4.62; yv = RI - sl * ev; b.gableroof(cx - ev, zN + .56, cx + ev, zS - .56, yv, sl * ev, 'z', RF, None, .12, False); b.gableroof(xW + .56, cz - ev, xE - .56, cz + ev, yv, sl * ev, 'x', RF, None, .12, False)
    b.extrude(rect(cx - ev + .1, zN + .6, cx + ev - .1, zS - .6), 10.5, yv, 'fproof', None); b.extrude(rect(xW + .6, cz - ev + .1, xE - .6, cz + ev - .1), 10.5, yv, 'fproof', None)
    # ---- the four corners between the arms, 11 m high, battlemented
    zc = -602.3; body = rect(xW + .3, zN, xE - .3, zc); b.top(body, 10.85, 'roofwhite')
    def low(a, c, y0=B0, top=11.35, hs=(), crw=True, st=9.55): w = b.wall(a, c); w.holes(0, w.L, y0, top - .95, list(hs), S); band(w, 0, w.L, st); w.face(0, w.L, top - .95, top - .9, 0, S); cren(w, 0, w.L, top - .95, .95, S, C); return w
    low((xE - .3, zN), (xE - .3, cz - h)); low((xW + .3, cz - h), (xW + .3, zN)); low((xW + .3, zc), (xW + .3, cz + h)); low((xW, zN), (cx - h, zN), 8.); low((cx + h, zN), (xE - .3, zN), 8.); low((cx - h, zc), (-866.7, zc)); low((-852.9, zc), (cx + h, zc))
    X0, X1, Z0, Z1 = -853.1, -846.3, -611.4, -600.; up = lambda u: ptd(u, 6.95, 1.45, 2.35); dn = lambda u: ptd(u, 2.1, 1.5, 2.8)
    for w, u in ((low((X1, Z1), (X0, Z1), hs=[up(3.4), dn(3.4)]), 3.4), (low((X1, -606.7), (X1, Z1), hs=[up(4.2), dn(4.2)]), 4.2)): lights(w, up(u)); lights(w, dn(u)); band(w, 0, w.L, 6.6); w.box(0, w.L, B0, .9, 0, .18, S, top=T, bottom=False); w.box(u - 1.1, u + 1.1, 1.75, 2.0, 0, .22, T)
    w = low((xE, -606.7), (X1, -606.7)); w = low((xE - .3, cz + h), (xE - .3, -606.7)); w = b.wall((X0, Z1), (X0, zc)); w.face(0, w.L, B0, 11.35, 0, S); b.top(rect(X0, -606.7, X1, Z1), 10.6, 'roofwhite')
    for w, u in ((b.wall((X1, Z1), (X0, Z1)), 6.35), (b.wall((X1, -606.7), (X1, Z1)), .45)): w.box(u - .45, u + .45, B0, 4.9, 0, .75, S, top=0, always=True); w.slope(u - .45, u + .45, 4.9, 6.3, 0, .75, T)
    for x, z in ((-867.6, -608.2), (-851.8, -608.4), (-867.2, -623.6), (-852.6, -623.6)): b.frustum(rect(x - 1.7, z - 1.2, x + 1.7, z + 1.2), 10.85, rect(x - .7, z - .4, x + .7, z + .4), 12.4, 'machine', 'machine')
    # ---- the porch: three gables before a low battlemented block
    zp = -599.05; pw = b.wall((-852.9, zp), (-866.5, zp)); m = cx * -1 - 852.9; L = pw.L; ar = [Hole(m, -.05, 4.3, 5.75, 3, .95, None, trim=(.42, .16), mat=T, back=T, seg=14)] + [Hole(m + s * 3.98, -.05, 2.5, 4.3, 3, .95, None, trim=(.32, .14), mat=T, back=T, seg=12) for s in (-1, 1)]; hr = [q.ring(q.seg if not b.lod else 3) for q in ar]
    pw.poly([(0, B0), (L, B0), (L, 2.6), (m + 4.0, 7.05), (m + 2.55, 4.55), (m, 9.35), (m - 2.55, 4.55), (m - 4.0, 7.05), (0, 2.6)], 0, S, hr)
    for q, r in zip(ar, hr):
        d = q.depth if not b.lod else 0; d and pw.edge(r, -d, 0, T, True, .75); pw.poly(r, -d, T); dw = 1.72 if q.w > 4 else .74; pw.face(q.x - dw, q.x + dw, -.05, 2.05, -d + .02, 'void', Pat(dw * 2, 2.1, .06, dw * 2 - .06, .02, 2.04, .1, 0, 6 if q.w > 4 else 3, 2, .03, (.03, .03, .03), 2, (.12, .1, .09), .03, lit=.3))
        if not b.lod: k, g = q.ring(q.seg, .02), q.ring(q.seg, q.trim[0]); k, g = k[1:] + k[:1], g[1:] + g[:1]; pw.band(k, g, q.trim[1], T); pw.edge(g, 0, q.trim[1], T, closed=False); pw.box(q.x - dw - .15, q.x + dw + .15, 2.05, 2.25, -.93, -.80, T); q2 = Hole(q.x, 0, q.w - .9, q.h - .55, 3).ring(10); q3 = Hole(q.x, 0, q.w - .5, q.h - .3, 3).ring(10); pw.band(q2[1:] + q2[:1], q3[1:] + q3[:1], -.55, T); pw.edge(q2[1:] + q2[:1], -.95, -.55, T, True, .7, closed=False)
    coping(pw, m, 2.75, 4.35, 9.65, -.5, .22, T)
    for s in (-1, 1):
        for a, v0, e in ((1.4, 4.45, -s), (2.85, 2.35, s)): c = m + s * 4.0; pw.quad([(c + e * a, v0, .22), (c, 7.35, .22), (c, 7.35, -.5), (c + e * a, v0, -.5)], pw.N(e * 4.9, a, 0), T); pw.quad([(c + e * a, v0 - .3, .22), (c, 7.05, .22), (c, 7.35, .22), (c + e * a, v0, .22)], pw.N(), T)
    x, _, z = pw.p(m, 0, -.15); cross(b, x, 9.5, z, T)
    pk = [(0, 0), (L, 0)]; blk = rect(-866.6, zS, -851.5, zp - .35); b.extrude(blk, B0, 4.3, S, 'roof', skip=(0, 2)); [pw.face(u0, u1, B0, 4.3, -.36, S) for u0, u1 in ((-1.4, m - 5.3), (m + 5.3, L + .1))]
    w = b.wall((-851.5, zp - .3), (-866.6, zp - .3)); [(cren(w, p, q_, 4.2, .95, S, C), band(w, p, q_, 3.75)) for p, q_ in ((0, 2.6), (13.7, w.L))]; w = b.wall((-851.5, zS), (-851.5, zp - .3)); cren(w, 0, w.L, 4.2, .95, S, C); band(w, 0, w.L, 3.75); w = b.wall((-851.5, zp), (-852.9, zp)); w.box(0, .9, B0, 2.9, -.3, .45, S, top=0, always=True); w.slope(0, .9, 2.9, 3.7, -.3, .45, T)
    # ---- the tower
    tx0, tx1, tz0, tz1 = -874., -866.6, -606.5, -598.9; q = rect(tx0, tz0, tx1, tz1)
    for w, d in zip([b.side(tx0, tz0, tx1, tz1, d) for d in 'nesw'], 'nesw'):
        L = w.L; c = L / 2; lv = Hole(c, 15.45, 1.75, 2.45, 0, .35, Pat(1, 1, 0, 1, 0, 1, .1, 0, 3, 12, **FL), trim=(.24, .1), mat=T); la = [ptd(c, 7.7, .72, 2.5, .4, .24)] if d in 'sw' else []; vis = d in 'sw'
        gr = [Hole(c + 1.2, .1, 1.7, 3.6, 3, .55, None, trim=(.5, .12), mat=T, back='altadoor', seg=12)] if d == 's' else [ptd(c, 1.4, 1.1, 2.3, .4, .3)] if d == 'w' else []
        w.holes(0, L, B0, 6.4, gr, S, o=.0); w.holes(0, L, 6.4, 15.2, la, S); w.holes(0, L, 15.2, 20.2, [lv], S); w.box(c - 1.12, c + 1.12, 17.9, 18.12, 0, .16, T); w.box(c - 1.05, c + 1.05, 15.2, 15.45, 0, .16, T)
        band(w, -.13, L + .13, 6.4, .3, .22); band(w, -.1, L + .1, 15.2, .26, .14); band(w, -.1, L + .1, 20.2, .3, .18); cren(w, 0, L, 20.2, 1.4, S, C, .4, 1.25, .25)
        if la: w.box(c - .6, c + .6, 7.4, 7.65, 0, .16, T)
        if vis:
            for u in ((.55,) if d == 's' else (L - .55, .55)): w.box(u - .62, u + .62, B0, 6.2, 0, .55, S, top=0, always=True); w.slope(u - .62, u + .62, 6.2, 6.9, .3, .55, T); w.box(u - .55, u + .55, 6.2, 13.3, 0, .3, S, top=0, always=True); w.slope(u - .55, u + .55, 13.3, 14.7, 0, .3, T)
        if gr and d == 's' and not b.lod: g = gr[0]; w.disc(g.x, 2.55, .52, -.5, -.42, D, 14, None); w.box(g.x - .85, g.x + .85, 1.75, 1.9, -.5, -.4, D); w.box(g.x - .05, g.x + .05, .1, 1.8, -.5, -.4, D)
    b.top(q, 20.65, 'roof'); t = rect(-869.7, -601.9, -866.25, -598.75)
    for i, w in enumerate(b.walls(t)): w.face(0, w.L, 18.9, 22.2, 0, S); band(w, -.1, w.L + .1, 21.75, .22, .12); cren(w, 0, w.L, 22.2, .95, S, C, .35, 1.7, .3); [w.box((k + .5) * w.L / 4 - .14, (k + .5) * w.L / 4 + .14, 18.6, 18.9, -.25, 0, T) for k in range(4)]; band(w, -.05, w.L + .05, 19.15, .25, .08)
    b.top(t, 22.3, 'roof'); b.top(t, 18.9, S, down=True)
    # ---- the low passage along C Street, the vestry blocks, the chancel
    w = b.wall((-874.1, -606.3), (-874.1, -624.)); L = w.L; sm = [ptd(L - 3.6 - k * 1.85, 1.75, .62, 1.35, .25, .16, 5) for k in range(7)]; w.holes(0, L, B0, 4.6, [*sm, ptd(L - 1.4, .1, 1.05, 2.5, .3, .2, 6)], S); w.face(L - 1.92, L - .88, .1, 1.9, -.26, 'altadoor') if not b.lod else None; band(w, 0, L, 3.9, .2, .1); cren(w, 0, L, 4.6, .85, S, C); b.top(rect(-874.1, -624., xW + .3, -606.3), 5.05, 'roof')
    nb = rect(-876.9, -632.2, xW, -624.)
    for w, d in zip([b.side(-876.9, -632.2, xW, -624., d) for d in 'nsw'], 'nsw'): hs = [ptd(w.L / 2, 4.6, 1.3, 2.4)] if d in 'sw' else []; w.holes(0, w.L, B0, 8.7, hs, S); [lights(w, h_) for h_ in hs]; band(w, 0, w.L, 7.9); band(w, 0, w.L, 4.1, .22); cren(w, 0, w.L, 8.7, .95, S, C)
    b.top(nb, 8.85, 'roofwhite'); b.extrude(rect(-848.3, -628.9, -845.8, -623.9), B0, 6.7, S, 'roof'); b.extrude(rect(xW, -632., -847.3, zN), B0, 9.2, S, 'roof'); b.gableroof(-863.1, -634., -856.3, zN + .4, 11.0, 4.1, 'z', RF, None, .1, False); b.extrude(rect(-863., -633., -856.4, zN), 9., 11., S, None)
    # ---- the hall behind: one steep roof from street to alley, stone gables
    hx0, hx1, hz0, hz1 = -872.6, -846.8, -645.1, -631.2; hm = -637.95; he = 8.8; hr_ = 15.35
    for d in 'nsew': w = b.side(hx0, hz0, hx1, hz1, d); d in 'ns' and w.face(0, w.L, B0, he, 0, S)
    for x, s, d in ((hx0, -1, 'w'), (hx1, 1, 'e')):
        w = b.side(hx0, hz0, hx1, hz1, d); L = w.L; c = (hm - hz0) if d == 'w' else hz1 - hm; hh = Hole(c, 4.3, 2.7, 4.4, 3, .35, Pat(1, 1, 0, 1, 0, 1, 0, 0, 1, 1, **{**FG, 'fw': .03}), trim=(.35, .1), mat=T, seg=10); r = hh.ring(10 if not b.lod else 3); w.poly([(0, B0), (L, B0), (L, he + .3), (c, hr_ + .4), (0, he + .3)], 0, S, [r]); k = .35 if not b.lod else 0; k and w.edge(r, -k, 0, T, True, .7); w.poly(r, -k, 'dark', pat=like(hh.pane, hh.w, hh.h), uv0=(c - hh.w / 2, hh.y)); tracery(w, hh, 3, -.27, D)
        if not b.lod: g = hh.ring(10, .35); w.band(r[1:] + r[:1], g[1:] + g[:1], .1, T); w.edge(g[1:] + g[:1], 0, .1, T, closed=False)
        for u0, v0 in ((-.15, he + .15), (L + .15, he + .15)): e = -1 if u0 < 0 else 1; w.quad([(u0, v0, .15), (c, hr_ + .6, .15), (c, hr_ + .6, -.45), (u0, v0, -.45)], w.N(e * (hr_ - he), abs(c - u0), 0), T); w.quad([(u0, v0 - .3, .15), (c, hr_ + .3, .15), (c, hr_ + .6, .15), (u0, v0, .15)], w.N(), T)
        w.quad([(0, he, -.4), (c, hr_ + .4, -.4), (L, he, -.4), (c, he, -.4)], w.N(0, 0, -1), S)
    b.quad([(hx0 + .3, he, hz1 + .15), (hx1 - .3, he, hz1 + .15), (hx1 - .3, hr_, hm), (hx0 + .3, hr_, hm)], None, RF); b.quad([(hx1 - .3, he, hz0 - .15), (hx0 + .3, he, hz0 - .15), (hx0 + .3, hr_, hm), (hx1 - .3, hr_, hm)], None, RF)
    b.extrude([(-872.4, hz0), (-872.4, -650.6), (-869.4, -650.6), (-869.4, hz0)], B0, 5.2, S, 'roof'); b.extrude([(-869.4, hz0), (-869.4, -652.4), (-851., -652.3), (-850.7, -650.), (-847.3, -646.4), (-847.3, hz0)], B0, 8.7, S, 'roof')
    b.extrude(rect(-868.4, -652.4, -864.5, -648.6), 8., 16., S, 'roof')
    # ---- the terrace on South Temple
    ty = -.15; b.extrude(rect(-875., -598.9, -851.9, -594.9), -3., ty, S, 'slab')
    for a, c in ((-875., -863.), (-857.2, -851.9)): b.extrude(rect(a, -595.3, c, -594.9), -3., .38, S, T)
    b.extrude(rect(-875., -598.9, -874.6, -595.3), -3., .38, S, T); [b.box(-860.1, -3., -594.7 + k * .36, 5.8, 3. + ty - (k + 1) * .16 + .05, .36, 'slab') for k in range(7)]; [b.box(cx + s * 1.9, .0 + ty, zp + .55, .05, .8, 1., D) for s in (-1, 1)]

mat('eagle', (.475, .460, .420), .38, 'none', 2.4, course=.56, block=.95, joint=.012, js=.32, grime=.25, alt=(.445, .430, .395), var=.3); mat('eagleorn', (.460, .445, .405), .45, 'none', 1.2, grime=.4); mat('eaglecut', (.300, .290, .265), .6, 'none', 1.2); mat('eagleroof', (.20, .235, .225), .9, 'roof', 4., grime=.3); mat('eaglegrille', (.012, .012, .013), .5, 'none', 2., course=.11, block=.11, joint=.03, js=.6); mat('clockgreen', (.020, .034, .028), .45, 'metal', 2., metal=.3)
def corinthian(b, w, u, v0, v1, r, o, m, orn):
    """A fluted column with a leafed capital, standing at o."""
    x, y, z = w.p(u, 0, o); y = w.y0; w.box(u - r * 1.35, u + r * 1.35, v0, v0 + .12, o - r * 1.35, o + r * 1.35, m, bottom=False); c = v1 - r * 2.3
    b.lathe(x, z, [(r * 1.32, y + v0 + .12), (r * 1.32, y + v0 + .24), (r * 1.06, y + v0 + .30), (r * 1.18, y + v0 + .38), (r, y + v0 + .46)], m, 12); b.lathe(x, z, [(r, y + v0 + .46), (r * .87, y + c)], m, 18, flat=True)
    b.lathe(x, z, [(r * 1.0, y + c), (r * 1.0, y + c + .06), (r * .86, y + c + .08), (r * .95, y + v1 - r * .7), (r * 1.3, y + v1 - .10)], orn, 8); w.box(u - r * 1.32, u + r * 1.32, v1 - .1, v1, o - r * 1.32, o + r * 1.32, m)
    if b.lod: return
    for t, vv, q in ((0, .30, .30), (1, .85, .32)):
        for k in range(5): a = math.pi * (k + .5 * t) / 4.5 + .1; px, pz = u + math.cos(a) * r * 1.05, o + math.sin(a) * r * 1.05; w.box(px - .075, px + .075, c + r * vv, c + r * vv + q, pz - .05, pz + .07, orn, bottom=False)
    for s in (-1, 1): w.disc(u + s * r * 1.12, v1 - .26, .13, o + r * .7, o + r * 1.3, orn, 8)
# photos: Commons "Eagle Emporium Building (1..3).jpg", "Zions First National Bank (1),(2).jpg" (CC BY-SA 4.0, Tamanoeconomico), "Eagle Emporium Building, Oct 16.jpg" (CC BY-SA 4.0, An Errant Knight), "Old Clock Salt Lake City Utah.jpg" (CC BY-SA 2.0, Ken Lund)
def emporium(b):
    """1864, faced in white terracotta 1916 for Zions Bank: one tall storey of half columns between square corners. With the clock before it."""
    M, O = 'eagle', 'eagleorn'; b.m = M; b.small = .4; b.floodf = lambda x, y, z, n: .45 if 1.4 < y < 7.6 else .10; x0, x1, z0, z1 = -1824.15, -1798.2, -310.95, -298.35; H = 11.05; A = 7.5; D = .8; P = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    G = dict(glass=(.40, .42, .42), mirror=.13, frame=(.43, .42, .385), fw=.075, lit=.8, cool=.1, blinds=.12, room=2)
    def order(d, pr, cuts, door=None):
        w = b.side(x0, z0, x1, z1, d); L = w.L; r = .385; w.face(0, pr, 0, A, 0, M); w.face(L - pr, L, 0, A, 0, M); w.face(pr, L - pr, 0, 1.3, -.05, M); w.quad([(pr, 1.3, -.05), (L - pr, 1.3, -.05), (L - pr, 1.3, -D), (pr, 1.3, -D)], (0, 1, 0), M); w.quad([(pr, A, 0), (L - pr, A, 0), (L - pr, A, -D), (pr, A, -D)], (0, -1, 0), M, ao=.75)
        for u, s in ((pr, 1), (L - pr, -1)): w.quad([(u, 1.3, 0), (u, 1.3, -D), (u, A, -D), (u, A, 0)], w.N(s, 0, 0), M, None, [(0, 1.3), (D, 1.3), (D, A), (0, A)])
        hs = []; mid = []
        for i, (a, c) in enumerate(zip([pr] + cuts, cuts + [L - pr])):
            a2, c2 = a + (.30 if a == pr else r + .24), c - (.30 if c == L - pr else r + .24); u = (a2 + c2) / 2; ww = c2 - a2
            if door == i: hs.append(Hole(u, 4.55, 3.1, 2.65, 0, .16, Pat(1, 1, px=6, py=1, **G), mat=O)); mid.append((u, 3.1, 1)); continue
            hs += [Hole(u, 1.5, ww - .12, 2.35, 0, .16, Pat(1, 1, px=3, py=1, **G), mat=O), Hole(u, 4.92, ww - .12, 2.28, 0, .16, Pat(1, 1, px=3, py=1, **G), mat=O)]; mid.append((u, ww, 0))
        w.holes(pr, L - pr, 1.3, A, hs, M, -D)
        for u, ww, dr in mid:
            w.box(u - ww / 2 + .06, u + ww / 2 - .06, 6.50, 6.62, -D - .15, -D + .02, O)
            if dr: continue
            w.box(u - ww / 2 - .1, u + ww / 2 + .1, 4.72, 4.90, -D, -D + .14, M)
            if not b.lod:
                w.box(u - ww / 2 + .02, u + ww / 2 - .02, 3.98, 4.60, -D, -D + .04, 'eaglecut'); w.boss(u, 4.26, .24, .24, -D + .04, -D + .2, O, 8)      # scrolls and a shell
                for s in (-1, 1): [w.oval(u + s * e * (ww - .1), 4.29, q, .25 - .03 * k, -D + .04, -D + .13, O, 8) for k, (e, q) in enumerate(((.22, .15), (.38, .15)))]; w.boss(u + s * .30 * (ww - .1), 4.45, .10, .09, -D + .04, -D + .12, O, 4)
        for u in cuts: corinthian(b, w, u, 1.3, A, r, -.40, M, O)
        for u in (pr / 2, L - pr / 2):                                       # the cartouches on the corners, with their tails
            c0 = pr / 2; w.oval(u, 8.42, .40, .46, 0, .16, O, 12); b.lod or ([w.disc(u + s * .36, 8.80, .14, 0, .17, O, 8) for s in (-1, 1)], [w.disc(u + s * .25, 7.95, .11, 0, .14, O, 8) for s in (-1, 1)], w.prism(u, .2, [(0, 6.6), (.05, 6.62), (.16, 7.9), (0, 7.9)], O), w.boss(u, 6.55, .15, .13, 0, .10, O, 6), w.boss(u, 7.3, .14, .6, .06, .18, O, 4))
        w.text('ZIONS FIRST NATIONAL BANK', L / 2, 7.92, .40, .0, .012, 'eaglecut', 'DejaVu Serif', 'normal')
        w.box(0, L, 1.18, 1.3, -.05, .06, M) if 0 else None
        return w, mid
    e, me = order('e', 1.5, [3.98, 8.62], 1); L = x1 - x0; pr = 1.62; c = (L - 2 * pr) / 8; order('n', pr, [pr + c * k for k in range(1, 8)])
    for d in 'sw': w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, 0, A, 0, M)
    b.extrude(P, A, H, M, None); b.moulding(P, 0, [(0, A), (.05, A), (.05, A + .16), (.09, A + .18), (.09, A + .34), (.14, A + .40), (0, A + .46)], M)
    b.moulding(P, 0, [(0, 8.62), (.06, 8.66), (.10, 8.86), (.16, 8.90), (.38, 8.94), (.45, 9.14), (.50, 9.18), (.50, 9.30), (0, 9.42)], M)
    if not b.lod:
        for d in 'en': w = b.side(x0, z0, x1, z1, d); p_ = 1.5 if d == 'e' else pr; w.dentils(p_ + .1, w.L - p_ - .1, 8.60, 8.74, 0, .12, .17, .55, O)
        for w in b.walls(P):                                                   # the parapet: sunk panels
            n = 8 if w.L > 20 else 4; c_ = (w.L - 1.6) / n; w.box(0, w.L, 10.62, 10.92, 0, .05, M); w.box(0, w.L, 9.42, 9.62, 0, .05, M); [w.box(u - .25, u + .25, 9.62, 10.62, 0, .05, M) for u in (.8 + c_ * k for k in range(1, n))]; [w.box(*q, 9.62, 10.62, 0, .05, M) for q in ((0, .8), (w.L - .8, w.L))]; w.box(-.05, w.L + .05, H - .13, H, 0, .09, M)
    b.top(P, 10.45, 'eagleroof'); b.parapet(P, 10.45, H - 10.45, .55, M); b.box(-1816.8, 10.45, -304.4, 3.2, 2.05, 3.2, 'machine', 'dark')
    if not b.lod: [b.lathe(-1816.8 + s * .8, -304.4, [(.6, 12.5), (.6, 12.75), (.5, 12.75)], 'dark', 10) for s in (-1, 1)]
    # ---- the door with the eagle
    u = me[1][0]; o = -D; e.box(u - 1.42, u + 1.42, 0, 3.92, o, o + .42, M, top=0, always=True, front=False); e.poly([(u - 1.42, 0), (u - 1.42 + 2.84, 0), (u + 1.42, 3.92), (u - 1.42, 3.92)], o + .42, M, [[(u - .98, .03), (u + .98, .03), (u + .98, 3.48), (u - .98, 3.48)]] if not b.lod else [])
    if b.lod: e.face(u - .98, u + .98, .03, 3.48, o + .44, 'void')
    else:
        R = [(u - .98, .03), (u + .98, .03), (u + .98, 3.48), (u - .98, 3.48)]; e.edge(R, o - .1, o + .42, O, True, .7); e.face(u - .98, u + .98, 2.5, 3.48, o + .02, 'eaglegrille'); e.box(u - .98, u + .98, 2.28, 2.5, o, o + .3, O); e.face(u - .98, u + .98, .03, 2.28, o + .02, 'void', Pat(.98, 2.25, .08, .90, .12, 2.17, .06, 0, 1, 1, .05, (.03, .025, .02), 2, (.3, .29, .27), .12, lit=.8))
        for a, c_ in ((u - 1.30, u - 1.06), (u + 1.06, u + 1.30)): e.box(a, c_, .3, 3.80, o + .42, o + .46, O)
        e.box(u - 1.3, u + 1.3, 3.56, 3.80, o + .42, o + .46, O); [e.box(a - .05, a + .05, .4 + .24 * k, .52 + .24 * k, o + .46, o + .49, M) for k in range(14) for a in (u - 1.18, u + 1.18)]
        e.dentils(u - 1.4, u + 1.4, 3.92, 4.02, o + .42, o + .56, .16, .55, O)
    for v0, v1, k in ((3.92, 4.02, .10), (4.02, 4.18, .28), (4.18, 4.30, .36)): e.box(u - 1.42 - k * .6, u + 1.42 + k * .6, v0, v1, o, o + .42 + k, M, always=v0 > 4.1)
    e.box(u - 1.15, u + 1.15, 4.30, 4.52, o + .05, o + .55, M); e.box(u - .8, u + .8, 4.52, 4.68, o + .1, o + .5, M)
    if not b.lod:
        e.poly([(u - .3, 4.5), (u + .3, 4.5), (u + .33, 5.0), (u + .22, 5.12), (u - .22, 5.12), (u - .33, 5.0)], o + .58, O); e.edge([(u - .3, 4.5), (u + .3, 4.5), (u + .33, 5.0), (u + .22, 5.12), (u - .22, 5.12), (u - .33, 5.0)], o + .3, o + .58, O)
        for s in (-1, 1): Q = [(u + s * .10, 5.05), (u + s * .36, 4.45), (u + s * .60, 4.42), (u + s * .52, 5.0), (u + s * .30, 5.32), (u + s * .10, 5.34)]; Q = Q if s > 0 else Q[::-1]; e.poly(Q, o + .46, O); e.edge(Q, o + .2, o + .46, O)
        x, y, z = e.p(u, 5.05, o + .42); b.lathe(x, z, [(.16, 5.05), (.17, 5.25), (.09, 5.42), (.11, 5.52), (0, 5.62)], O, 7); e.box(u - .85, u + .85, 4.36, 4.50, o + .55, o + .62, O); e.box(e.L - 1.18, e.L - .42, 1.72, 2.55, 0, .04, 'dark')
    # ---- the street clock of 1873: iron post, four faces
    cx, cz, C = -1792.1, -302.45, 'clockgreen'; b.lathe(cx, cz, [(.42, -.4), (.42, .25), (.30, .35), (.28, .9), (.17, 1.05), (.12, 1.4), (.10, 3.0), (.20, 3.1), (.13, 3.25), (.34, 3.5), (.30, 3.62)], C, 10); b.extrude(rect(cx - .40, cz - .40, cx + .40, cz + .40), 3.6, 4.7, C, C); b.lathe(cx, cz, [(.38, 4.65), (.2, 4.95), (.22, 5.12), (.1, 5.2), (.15, 5.35), (.03, 5.6), (0, 5.72)], C, 8)
    for nx, nz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        w = b.radial(cx, cz, nx, nz, 1.); w.disc(1, 4.15, .56, .30, .47, C, 18); w.disc(1, 4.15, .49, .47, .49, 'clock', 18)
        if not b.lod:
            for k in range(12): a = k * math.pi / 6; b.bar(w.p(1 + .34 * math.sin(a), 4.15 + .34 * math.cos(a), .495), w.p(1 + .45 * math.sin(a), 4.15 + .45 * math.cos(a), .495), .014, 'dark')
            for a, l in ((5.3, .22), (3.6, .36)): b.bar(w.p(1, 4.15, .50), w.p(1 + l * math.sin(a), 4.15 + l * math.cos(a), .50), .014, 'dark')

LANDMARKS = [
    dict(id='alta_club', name='Alta Club', at=(-1492., -540.), ground=1323.9, fn=alta, flood=(1., .82, .6), refs=[(-1519., -540., 1323.89), (-1480., -556., 1324.69), (-1470., -526., 1324.09)], skip=[595951146], clear=[rect(-1517., -554., -1465.6, -528.)], outline=rect(-1515.5, -550.8, -1468.4, -530.)),
    dict(id='first_presbyterian', name='First Presbyterian Church', at=(-860., -618.), ground=1336.4, fn=presbyterian, flood=(1., .78, .5), refs=[(-880., -600., 1335.29), (-880., -630., 1337.62), (-860., -596., 1335.94), (-843., -610., 1335.85)], skip=[466197095, 466198777], outline=[rect(-873., -627., -847., -600.), rect(-871., -651., -848., -628.)]),
    dict(id='eagle_emporium', name='Eagle Emporium (Zions Bank)', at=(-1811., -304.5), ground=1314.0, fn=emporium, flood=(1., .80, .62), refs=[(-1795., -304., 1314.03), (-1812., -314., 1313.99), (-1826., -304., 1314.01), (-1812., -295., 1313.91)], skip=[172543256], clear=[rect(-1826., -311.5, -1797.8, -297.3)], outline=rect(-1823., -310., -1799.3, -299.4)),
]
