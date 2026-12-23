# 400 South, north side, from 800 East to 1000 East: Del Taco, Salon O, ROCC, Acoustic Music, 7-Eleven, the Intermountain clinic, Urbie, 951, 959 and 975 East.
# Plan: OSM set right by the lidar's edges; heights and roofs: lidar; faces: docs/observed_shops.md section 2 and its film, watched in the player only, nothing kept
#   (i9aaVb5cjjA 3159-3237 s, Planes and Trains, September 2026, full sun). Sizes of openings and signs are read from the film against the lidar's widths and heights.
# A face the film does not show is a plain wall.
import kit
from kit import *
from defs.apartments import cheek, flat, bars
from defs.trolley_north import wn, units, lim, clawn, ell, arcs, G, osm, Home, WO

mat('s4trim', (.52, .525, .51), .55, 'none', 2., grime=.15); mat('s4blk', (.022, .023, .026), .6, 'metal', 2.); mat('s4red', (.44, .035, .028), .55, 'none', 2.)
DK = dict(frame=(.045, .046, .05), glass=(.12, .15, .165), mirror=.24, lit=.75, cool=.4, blinds=.1); PL = dict(frame=(.56, .57, .56), glass=(.20, .24, .26), mirror=.2, lit=.35, cool=.2, blinds=.55); RM = {**DK, 'room': 5}
def S(b, x0, x1, z): return b.side(x0, z - 3, x1, z, 's')
def E(b, z0, z1, x): return b.side(x - 3, z0, x, z1, 'e')
def Wd(b, z0, z1, x): return b.side(x, z0, x + 3, z1, 'w')
def N(b, x0, x1, z): return b.side(x0, z, x1, z + 3, 'n')
def coping(w, h, t, d, m, back=-.25): w.box(0, w.L, h - t, h, back, d, m, always=True)
def one(w, u0, u1, y0, y1, o, m, px, py, st, depth=.1): w.face(u0, u1, y0, y1, o, m, Pat(u1 - u0, y1 - y0, .04, u1 - u0 - .04, .04, y1 - y0 - .04, depth, 0, px, py, **st), 1, 1)
def wallpq(b, p, q, inside):
    """The wall that runs from p to q, seen from outside left to right; inside: a point behind it."""
    t = (q[0] - p[0], q[1] - p[1]); n = (-t[1], t[0]); assert n[0] * (inside[0] - p[0]) + n[1] * (inside[1] - p[1]) < 0; return Wall(b, q, p)

# ================================================================ Del Taco, 809 East
mat('s4tan', (.33, .275, .205), .85, 'plaster', 2.8, grime=.3); mat('s4cream', (.55, .52, .45), .8, 'plaster', 2.8, grime=.25); mat('s4dred', (.150, .032, .028), .82, 'plaster', 2.8, grime=.25); mat('s4dredd', (.10, .021, .019), .82, 'plaster', 2.8, grime=.25)
mat('s4stone', (.36, .27, .20), .88, 'stone', 2., course=.13, block=.42, joint=.012, js=.45, grime=.3, alt=(.27, .19, .14), var=.6); mat('s4shin', (.062, .045, .036), .9, 'plaster', 2., course=.14, block=.33, joint=.012, js=.45, grime=.3); mat('s4sun', (.80, .42, .02), .5, 'none', 2.); mat('s4lime', (.36, .56, .05), .6, 'none', 2.)
def sunburst(w, u, v, r, o):
    """Half a sun with its rays."""
    w.poly([(u + r * .62 * math.cos(math.pi * k / 8), v + r * .62 * math.sin(math.pi * k / 8)) for k in range(9)], o, 's4sun')
    for k in range(9): a = math.pi * (k + .5) / 9; w.poly([(u + r * f * math.cos(a + t), v + r * f * math.sin(a + t)) for f, t in ((.7, -.1), (1., 0), (.7, .1))], o, 's4sun')
def deltaco(b):
    far = b.lod; X0, X1, Z0, Z1 = 178.1, 189.0, 343.5, 368.6
    b.top(rect(X0, Z0, X1, 361.), 4.15, 'tnroof'); b.top(rect(X0, 361., 183.8, Z1), 4.15, 'tnroof'); b.top(rect(183.8, 361., X1, Z1), 5.35, 'tnroof')
    if not far: b.parapet(rect(X0, Z0, X1, 361.), 4.15, 1.1, .3, 's4cream')
    s, e, w, n = S(b, X0, X1, Z1), E(b, Z0, Z1, X1), Wd(b, Z0, Z1, X0), N(b, X0, X1, Z0); L = s.L
    def cornice(q, a, c, y=5.6, d=.6):
        """The projecting coping: a shallow cove and a pale edge."""
        q.quad([(a, y - .5, .02), (c, y - .5, .02), (c, y - .2, d), (a, y - .2, d)], q.N(0, -.8, .4), 's4cream', ao=.8); q.face(a, c, y - .2, y, d, 's4cream'); flat(q, a, c, y, -.3, d, 's4cream')
        if far: return
        for u, g in ((a, -1), (c, 1)): b.tri([q.p(u, y - .5, 0), q.p(u, y - .2, d), q.p(u, y, 0)], q.N(g, 0, 0), 's4cream'); b.tri([q.p(u, y, 0), q.p(u, y - .2, d), q.p(u, y, d)], q.N(g, 0, 0), 's4cream')
    for q in (s, e, w, n): q.face(0, q.L, 0 if q is n else .55, 5.2, 0, 's4tan'); (q.face(0, q.L, 0, .55, .02, 's4stone') if q is not n else None)
    for q in (e, w, n): cornice(q, -.6, q.L + .6)
    cornice(s, -.6, .8); cornice(s, 5.9, L + .6)
    # ---- the two red towers: stone at the foot, wide pale eaves, a low hipped roof
    for q, a, c in ((s, .8, 5.9), (e, Z1 - 359.6, Z1 - 354.4)): q.box(a, c, 1.9, 6.2, 0, .35, 's4dred', 0, always=True, bottom=False); q.box(a - .08, c + .08, 0, 1.9, 0, .42, 's4stone', 's4cream', always=True)
    for x0, x1, z0, z1, x2, x3, z2, z3, ds in ((178.3, 184.6, 362.9, 369.5, 178.9, 184.0, 363.5, 368.6, 'new'), (183.2, 189.9, 353.9, 360.1, 183.8, 189.0, 354.4, 359.6, 'nsw')):
        P = rect(x0, z0, x1, z1); b.extrude(P, 6.2, 6.42, 's4cream', None); b.top(P, 6.2, 's4cream', down=True, ao=.7); b.frustum(P, 6.42, [((x0 + x1) / 2, (z0 + z1) / 2)], 7.45, 's4shin')
        for d in ds: v = b.side(x2, z2, x3, z3, d); v.face(0, v.L, 4.15 if d != 'e' else 5.35, 6.2, 0, 's4dred')
    # ---- 400 South: door in a red frame, name, the big window; pale bands on the piers
    s.face(2.05, 4.55, .05, 3.8, .43, 's4dredd'); one(s, 2.2, 4.4, .05, 2.6, .45, 's4blk', 3, 1, DK); one(s, 6.6, 10.4, .1, 3.6, .03, 's4blk', 4, 2, RM)
    if not far: [q.box(a, c, 3.1, 3.5, 0, .1, 's4cream') for q, a, c in ((s, -.05, .72), (s, 6., 6.55), (s, 10.45, L + .1), (e, 0, .85), (e, 4.6, Z1 - 359.8), (e, Z1 - 354.2, e.L), (w, w.L - 1.0, w.L))]; [s.box(k - .16, k + .16, 2.6, 3.25, .35, .5, 's4trim') for k in (1.5, 5.3)]
    # ---- east: windows of the dining room; name and green cloth over the drive window
    one(e, 1.0, 4.4, .75, 3.45, .03, 's4blk', 3, 1, RM); u = Z1 - 357.
    for q, m, h in ((s, 3.35, .62), (e, u, .5)):
        if far: q.face(m - 1.45, m + 1.45, 4.3, 5.0, .37, 's4trim'); continue
        k = h / .62; q.poly([(m - 1.6 * k, 4.28), (m + 1.65 * k, 4.28), (m + 1.55 * k, 5.02), (m - 1.45 * k, 5.02)], .37, 's4dredd'); q.text('DEL TACO', m, 4.38, h * .92, .37, .47, 's4trim', 'Arial', 'black'); sunburst(q, m - .45, 5.05, .75 * k, .39)
    clawn(E(b, Z0, Z1, X1 + .36), u - 1.1, u + 1.1, 2.35, 3.1, .85, 's4lime')
    if not far: one(e, u - .7, u + .7, 1.0, 2.2, .37, 's4blk', 2, 1, DK); units(b, [(181.6, 352.2, 2.2, 2., 1.1), (186.4, 349.4, .9, .9, .6)], 4.15); b.lathe(182.2, 361.6, [(.16, 4.15), (.16, 8.1)], 's4blk', 6)
    # ---- pole sign at the west end of the bed: a red cabinet over a letter board
    x, z = 177.25, 369.75; b.box(x, -.1, z, .28, 5., .28, 's4trim'); b.box(x, 4.85, z, .75, 2.55, 2.1, 's4trim', bottom=not far); b.box(x, 3.1, z, .4, 1.1, 2.3, 's4trim', bottom=not far)
    for q in (E(b, z - 1.05, z + 1.05, x + .375), Wd(b, z - 1.05, z + 1.05, x - .375)):
        q.face(.08, 2.02, 4.95, 7.3, .012, 's4dred')
        if not far: q.text('DEL', 1.05, 5.95, .42, .012, .03, 's4trim', 'Arial', 'black'); q.text('TACO', 1.05, 5.4, .42, .012, .03, 's4trim', 'Arial', 'black'); sunburst(q, .95, 6.5, .6, .03)
    if not far: [q.face(1.15 - k, 1.15 + k, y, y + .13, .01, 's4blk') for q in (E(b, z - 1.15, z + 1.15, x + .2), Wd(b, z - 1.15, z + 1.15, x - .2)) for k, y in ((.45, 3.85), (.95, 3.6), (.6, 3.35))]

# ================================================================ Salon O, 815 East
mat('s4sal', (.066, .075, .084), .8, 'plaster', 2.8, grime=.25); mat('s4block', (.47, .48, .475), .85, 'plaster', 2.4, course=.2, block=.4, joint=.012, js=.3, grime=.35)
def salon(b):
    far = b.lod; X0, X1, Z0, Z1 = 205.5, 215.1, 338.6, 367.9; b.top(rect(X0, Z0, X1, 366.9), 4.0, 'tnroof')
    for q in (E(b, Z0, Z1, X1), Wd(b, Z0, Z1, X0), N(b, X0, X1, Z0)): q.face(0, q.L, -.2, 4.05, 0, 's4block'); coping(q, 4.08, .22, .18, 's4trim', 0)
    # the fascia, a box that hangs over a deep dark recess
    F = rect(205.3, 366.9, 215.75, 369.4); b.top(F, 4.48, 'tnroof'); b.top(F, 2.65, 's4trim', down=True, ao=.6)
    for w in b.walls(F): w.face(0, w.L, 2.65, 4.3, 0, 's4sal'); w.face(-.04, w.L + .04, 4.3, 4.48, .04, 's4trim')
    s = S(b, 205.3, 215.75, 369.4)
    if far: s.face(.8, 6.5, 3.2, 3.8, .02, 's4trim')
    else: [s.text(c, u, 3.13, .72, .03, .09, 's4trim', 'Arial', 'normal') for c, u in zip('SALONO', (1.02, 1.82, 2.74, 3.63, 4.6, 6.2))]
    q = S(b, X0, X1, Z1); q.face(0, q.L, -.1, 2.65, 0, 's4blk', Pat(3.2, 2.75, .05, 3.15, .05, 2.7, .1, 0, 2, 1, **DK), 3, 1)
    for a, c in ((.7, 2.25), (9.0, 9.6)): q.box(a, c, -.2, 2.65, 0, 1.0, 's4block', 0, always=True, bottom=False)
    e = E(b, Z0, Z1, X1); [one(e, k - 1.05, k + 1.05, 2.45, 3.35, .02, 's4trim', 3, 1, PL) for k in (3., 7.6, 12.2, 16.8, 21.4, 26.)]        # six wide low windows under the eave
    if not far: [b.lathe(x, 370.6, [(.02, -.05), (.32, .1), (.42, .42), (.3, .72), (.0, .84)], 'tnslab', 8) for x in (207.9, 209.)]

# ================================================================ ROCC, 821 East
mat('s4rbr', (.076, .050, .047), .9, 'brick', 2., course=.075, block=.22, joint=.013, js=-1.1, grime=.25, alt=(.054, .037, .036), var=.6); mat('s4rpl', (.075, .096, .125), .85, 'plaster', 2.8, grime=.35); mat('s4rco', (.57, .56, .50), .75, 'plaster', 2.8, grime=.3)
mat('s4navy', (.012, .022, .075), .8, 'none', 2., grime=.15); mat('s4rsg', (.125, .15, .175), .6, 'none', 2., grime=.15)
def rocc(b):
    far = b.lod; X0, X1, Z0, Z1 = 221.1, 233.5, 342.1, 368.7; P = [(X0, 344.), (229.4, 344.), (229.4, Z0), (X1, Z0), (X1, Z1), (X0, Z1)]; b.top(P, 7.15, 'tnroof')
    s, e, w = S(b, X0, X1, Z1), E(b, Z0, Z1, X1), Wd(b, 344., Z1, X0); L = s.L
    s.face(0, L, -.1, 7.1, 0, 's4rbr'); w.face(0, w.L, -.2, 7.3, 0, 's4rpl'); e.face(0, e.L, -.1, 7.3, 0, 's4rbr'); [q.face(0, q.L, -.1, 7.3, 0, 's4rpl') for q in (N(b, X0, 229.4, 344.), N(b, 229.4, X1, Z0), Wd(b, Z0, 344., 229.4))]
    # the cornice in three steps, returned a little along the sides
    for y0, y1, d in ((7.05, 7.3, .1), (7.3, 7.75, .22), (7.75, 8.12, .42)): s.box(-d, L + d, y0, y1, 0, d, 's4rco', always=True)
    for q, a, c in ((e, 0, 3.), (w, w.L - 3., w.L)): q.box(a, c, 7.3, 8.12, -.3, .1, 's4rco', always=True)
    s.box(0, L, 7.15, 8.12, -.35, 0, 's4rco', front=False, bottom=False, always=True); b.quad([(X1, 7.15, Z1 - .35), (X0, 7.15, Z1 - .35), (X0, 8.12, Z1 - .35), (X1, 8.12, Z1 - .35)], (0, 0, -1), 's4rco')
    for k in range(5):
        u = 3.2 + 1.61 * k; wn(s, u, 4.5, .9, 1.25, 1, 2, .03, 's4trim', **{**PL, 'blinds': .2})
        if far: s.quad([(u - .72, 5.72, .85), (u + .72, 5.72, .85), (u + .72, 6.75, .05), (u - .72, 6.75, .05)], s.N(0, .6, .8), 's4navy'); continue
        s.box(u - .52, u + .52, 4.42, 4.5, 0, .08, 's4trim'); n = 5; A = [(.9, 5.7)] + [(.9 * math.cos(math.pi / 2 * i / n), 5.95 + .85 * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]      # quarter-round cloth
        for (o0, y0), (o1, y1) in zip(A, A[1:]): s.quad([(u - .72, y0, o0), (u + .72, y0, o0), (u + .72, y1, o1), (u - .72, y1, o1)], s.N(0, max(.0, (y0 + y1) / 2 - 5.95), (o0 + o1) / 2 + .01), 's4navy')
        for g in (-1, 1): R = [s.p(u + .72 * g, 5.7, 0)] + [s.p(u + .72 * g, y, o) for o, y in A]; b.fan(R, [(0, i, i + 1) for i in range(1, len(R) - 1)], s.N(g, 0, 0), 's4navy')
    # one wide window under a band that bows out
    s.face(2.7, 9.95, .1, 2.6, .02, 's4blk', Pat(3.6, 2.5, .04, 3.56, .04, 2.46, .12, 0, 2, 1, **RM), 2, 1); n = 2 if far else 8; A = [(2.45 + 7.75 * i / n, .15 + .75 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    for (a, o), (c, q) in zip(A, A[1:]):
        g = s.N(o - q, 0, c - a); s.quad([(a, 2.6, o), (c, 2.6, q), (c, 3.62, q), (a, 3.62, o)], g, 's4rsg'); s.quad([(a, 3.62, o + .06), (c, 3.62, q + .06), (c, 3.74, q + .06), (a, 3.74, o + .06)], g, 's4trim')
        s.quad([(a, 3.74, 0), (c, 3.74, 0), (c, 3.74, q + .06), (a, 3.74, o + .06)], (0, 1, 0), 's4trim'); s.quad([(a, 2.6, 0), (c, 2.6, 0), (c, 2.6, q), (a, 2.6, o)], (0, -1, 0), 's4rsg', ao=.6)
    if far: s.face(3.3, 5.8, 2.85, 3.4, .8, 's4trim'); return
    for c, u in zip('ROCC', (3.62, 4.3, 5.0, 5.68)): o = .15 + .75 * (1 - (2 * (u - 2.45) / 7.75 - 1) ** 2); s.text(c, u, 2.8, .6, o - .05, o + .14, 's4trim', 'Arial', 'black')
    [s.text(t, u, 3.08, .125, o, o + .02, 's4trim', 'Arial', 'bold') for t, u, o in (('RAPID', 6.38, .905), ('ORTHOPEDIC', 7.37, .875), ('CARE', 8.33, .77), ('CLINIC', 8.98, .69))]
    for u, y in ((22.6, 4.3), (19.4, 4.3), (16.2, 4.3), (22.6, 1.0), (19.8, 1.0), (17., 1.0)): wn(w, u, y, .6, 1.15, 1, 2, .02, 's4trim', **WO)
    [w.text(t, 22.6, y, .22, .01, .015, 's4trim', 'Arial', 'bold') for t, y in (('PHYSICAL THERAPY', 6.35), ('& REHABILITATION', 6.03))]; units(b, [(227.2, 350.4, 1.6, 1., .8), (228.3, 358.4, 1.7, 1., .8), (225.6, 362.4, 1.6, 1., .8)], 7.15)

# ================================================================ Acoustic Music, 857 East
mat('s4ac', (.135, .200, .172), .85, 'plaster', 2.8, grime=.3); mat('s4acd', (.045, .052, .052), .8, 'none', 2., grime=.2); mat('s4acr', (.28, .315, .31), .5, 'metal', 2., course=99., block=.42, joint=.03, js=.55, metal=.2, grime=.3); mat('s4act', (.18, .25, .22), .7, 'none', 2., grime=.2)
mat('s4acl', (.72, .36, .15), .6, 'none', 2.); mat('s4mub', (.014, .145, .225), .75, 'none', 2., grime=.15); mat('s4mun', (.018, .035, .11), .75, 'none', 2.); mat('s4muw', (.50, .53, .54), .75, 'none', 2.); mat('s4mug', (.13, .15, .165), .75, 'none', 2.); mat('s4muf', (.21, .065, .040), .75, 'none', 2.)
def mural(w):
    """The painted east wall as the street sees it: a face and a hand before a dark flag in the south, pale hair that runs north as waves with curls. u: 0 south."""
    H = 3.35; w.face(0, w.L, .3, H, .012, 's4mub'); w.face(0, 2.5, .3, H, .016, 's4mun')
    if w.s.lod: return w.face(2.5, 9.5, .5, 2.2, .02, 's4muw')
    for k in range(9): w.poly(ell(.35 + (k % 4) * .52, 2.95 - (k // 4) * .5, .1, .1, 4), .02, 's4muw')
    def ribbon(P, m, o): [w.quad([(u, v - t, o), (a, c - s, o), (a, c + s, o), (u, v + t, o)], w.N(), m) for (u, v, t), (a, c, s) in zip(P, P[1:])]
    def flow(u0, u1, v0, v1, t0, t1, amp, per, ph, m, o, n=14): ribbon([(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n + amp * math.sin(ph + 2 * math.pi * i / n * per), t0 + (t1 - t0) * i / n) for i in range(n + 1)], m, o)
    def curl(u, v, r, m, o, a0=-1.4, turns=1.15, n=12):
        A = [(a0 + turns * 2 * math.pi * i / n, r * (1 - .75 * i / n)) for i in range(n + 1)]
        for (p, q), (s, t) in zip(A, A[1:]): w.quad([(u + q * math.cos(p), v + q * math.sin(p), o), (u + 1.5 * q * math.cos(p), v + 1.5 * q * math.sin(p), o), (u + 1.5 * t * math.cos(s), v + 1.5 * t * math.sin(s), o), (u + t * math.cos(s), v + t * math.sin(s), o)], w.N(), m)
    flow(3.2, 10.6, 1.35, .75, .85, .12, .16, 1.2, .4, 's4mug', .02); flow(3.0, 9.8, 1.85, .95, .42, .1, .22, 1.15, .2, 's4muw', .026); flow(3.2, 11.4, .85, .62, .3, .05, .12, 1.4, 1., 's4muw', .026); flow(3.4, 8.6, 1.35, 1.1, .12, .05, .18, 1.1, .3, 's4mug', .032)
    curl(5.3, 2.62, .36, 's4muw', .024); curl(6.7, 2.42, .30, 's4mug', .024); curl(8.4, 2.3, .32, 's4muw', .024); curl(11.0, 1.2, .3, 's4muw', .024)
    w.poly(ell(2.75, 2.0, .72, 1.12, 14), .022, 's4muw'); w.poly(ell(2.85, 1.85, .52, .92, 14), .030, 's4muf'); [w.poly(ell(a, 2.05, .13, .045, 6), .036, 's4mun') for a in (2.66, 3.05)]; w.poly(ell(2.87, 1.35, .14, .05, 6), .036, 's4mun')
    w.poly([(.7, .3), (1.6, .3), (1.75, 1.05), (1.55, 1.6), (.75, 1.45)], .030, 's4muf'); [w.poly([(a, 1.35), (a + .17, 1.35), (a + .12, 2.0 - .1 * abs(i - 1.5)), (a - .02, 2.0 - .1 * abs(i - 1.5))], .031, 's4muf') for i, a in enumerate((.76, .97, 1.18, 1.39))]
    wn(w, 9.6, 1.6, .95, .85, 2, 1, .04, 's4mun', **WO)
def acoustic(b):
    far = b.lod; h = Home(b, 1331.0, 1331.0, 's4ac', 's4act', .3); D = .2
    # main roof in the north, the shop's gable to the street, a low cross roof over the two dormers
    h.G(316.1, 354.6, 327.0, 361.2, 'z', 3.75 + D, 3.6 + D, 7.75 + D, 321.2, 's4acr'); X0, X1, Z1 = 318.3, 326.7, 367.6; c = 322.4; T, e0, e1 = 6.6 + D, 3.55 + D, 3.5 + D
    for x, y, q in ((317.95, e0, -1), (327.05, e1, 1)):
        n = np.array((q * (T - y) / abs(c - x), 1, 0)); n = n / np.linalg.norm(n); b.quad([(x, y, 360.6), (x, y, 368.), (c, T, 368.), (c, T, 360.6)], tuple(n), 's4acr', None, [(0, 0), (7.4, 0), (7.4, 5.4), (0, 5.4)])
        if not far: b.quad([(x, y - .22, 368.), (c, T - .22, 368.), (c, T, 368.), (x, y, 368.)], (0, 0, 1), 's4act'); b.quad([(x, y - .22, 368.), (c, T - .22, 368.), (c, T - .22, 367.58), (x, y - .22, 367.58)], (0, -1, 0), 's4act', ao=.6); b.quad([(x, y - .22, 360.6), (x, y - .22, 368.), (x, y, 368.), (x, y, 360.6)], (q, 0, 0), 's4act'); b.top(rect(min(x, x - q * .4), 361., max(x, x - q * .4), 368.), y - .22, 's4act', down=True, ao=.6)
    s = S(b, X0, X1, Z1); L = s.L; m = c - X0; K = 1.35; ya, yb = e0 + (T - e0) * .35 / (m + .35) - .06, e1 + (T - e1) * .35 / (L - m + .35) - .06
    s.poly([(0, 2.55), (L, 2.55), (L, yb), (m, T - .06), (0, ya)], 0, 's4ac'); s.face(0, L, 2.55, 2.95, .02, 's4acd')      # the corner under the gable is cut off
    s.face(0, L - K, -.6, 2.55, 0, 's4ac'); v = wallpq(b, (X1 - K, Z1), (X1, Z1 - K), (X0, 360.)); v.face(0, v.L, -.7, 2.55, 0, 's4ac'); b.top([(X1 - K, Z1), (X1, Z1 - K), (X1, Z1)], 2.55, 's4act', down=True, ao=.6)
    e = E(b, 354.9, Z1 - K, X1); e.face(0, e.L, -.7, 3.6, 0, 's4ac'); E(b, Z1 - K, Z1, X1).face(0, K, 2.55, 3.6, 0, 's4ac'); mural(e); w = Wd(b, 361., Z1, X0); w.face(0, w.L, -.3, 3.7, 0, 's4ac')
    if far: s.face(1., L - 1., 3.15, 3.8, .03, 's4acl')
    else:
        s.box(1.5, 2.55, -.1, 2.15, 0, .02, 's4acd'); s.box(3.15, 4.35, .65, 2.45, 0, .03, 's4act'); wn(s, 3.75, .72, 1.05, 1.65, 1, 2, .04, 's4act', **DK); s.box(4.75, L - K + .02, .55, 2.55, 0, .12, 's4act'); wn(s, 5.9, .7, 1.75, 1.7, 1, 2, .13, 's4act', **RM); v.box(.0, v.L, .55, 2.55, 0, .06, 's4act'); wn(v, v.L / 2, .7, 1.3, 1.7, 1, 2, .07, 's4act', **RM)
        s.text('Acoustic Music', L / 2, 3.12, .66, .02, .14, 's4acl', 'DejaVu Serif', 'bold'); s.text('857', 2.0, 2.24, .16, .01, .03, 's4trim'); [b.bar(s.p(u, 2.72, .03), s.p(u + .1, 2.72, .5), .05, 's4trim') for u in (3.0, 3.7)]
    # the dormers' cross roof; its east end is a window over the painted wall
    y, t = 5.95 + D, 6.75 + D; z0, z1, zm = 358.9, 363.1, 361.; [b.quad([(316.2, y, z), (327.15, y, z), (327.15, t, zm), (316.2, t, zm)], (0, .93, q * .36), 's4acr') for z, q in ((z0, -1), (z1, 1))]
    for q, x in ((1, 326.75), (-1, 316.6)):
        d = E(b, z0 + .3, z1 - .3, x) if q > 0 else Wd(b, z0 + .3, z1 - .3, x); d.poly([(0, 3.8), (d.L, 3.8), (d.L, y - .02), (d.L / 2, t - .05), (0, y - .02)], 0, 's4ac')
        if q > 0 and not far: wn(d, d.L / 2, 4.3, 1.9, 1.35, 2, 1, .02, 's4acd', **DK); d.box(d.L / 2 + .3, d.L / 2 + 1., 4.2, 4.65, .02, .5, 's4trim')
        for zz, nz in ((z0 + .3, -1), (z1 - .3, 1)): b.tri([(x, 3.8, zz), (x, y, zz), (x - q * 3.4, y, zz)], (0, 0, nz), 's4ac')
    b.extrude(rect(316.4, 351.9, 321.9, 354.9), -.2, 3., 's4ac', 'tnroof')

# ================================================================ 7-Eleven, 887 East
mat('s4sbl', (.265, .212, .152), .9, 'stone', 2., course=.2, block=.4, joint=.012, js=.5, grime=.3, alt=(.215, .170, .12), var=.6); mat('s4sbr', (.130, .062, .054), .9, 'brick', 2., course=.075, block=.22, joint=.012, js=-.5, grime=.3, alt=(.102, .048, .042), var=.5); mat('s4sro', (.040, .043, .048), .5, 'metal', 2., course=99., block=.42, joint=.03, js=.5, grime=.25); mat('s4sst', (.21, .195, .165), .85, 'plaster', 2.6, grime=.3)
mat('s4sor', (.60, .10, .012), .5, 'none', 2.); mat('s4sgr', (.008, .16, .085), .5, 'none', 2.); mat('s4lock', (.52, .215, .02), .6, 'metal', 2.)
def seven(w, u, v, k, o):
    """The sign's 7 with its line of letters; k: the height of the 7."""
    R = lambda P: [(u + a * k, v + c * k) for a, c in P]
    w.poly(R([(-.5, .97), (-.5, .72), (.2, .72), (.5, .97)]), o, 's4sor'); w.poly(R([(.2, .72), (.5, .97), (.5, .74), (.24, .36), (.17, .0), (-.13, .0), (-.08, .3), (.12, .72)]), o, 's4red')
    if k > .5: w.text('ELEVEn', u, v + .2 * k, .19 * k, o + .004, o + .01, 's4sgr', 'Arial', 'black')
def stripes(w, a, c, y0, y1):
    """White band with the orange, green and red lines, the mark in its middle."""
    h = y1 - y0; w.box(a, c, y0, y1, 0, .16, 's4trim', always=True); m = (a + c) / 2; g = h * .75
    for k, col in ((.70, 's4sor'), (.44, 's4sgr'), (.12, 's4red')):
        for p, q in ((a, m - g), (m + g, c)): w.face(p, q, y0 + h * k, y0 + h * (k + .17), .17, col)
    if not w.s.lod: seven(w, m, y0 + h * .12, h * .76, .175)
def eleven(b):
    far = b.lod; X0, X1, Z0, Z1 = 349.0, 369.6, 355.1, 368.0; TX, TZ = 364.8, 362.2; Q = 351.7; X, Z = X1 + .15, Z1 + .15; P = [(X0, Z0), (X1, Z0), (X1, TZ), (TX, TZ), (TX, Z1), (X0, Z1)]; b.top(P, 4.45, 'tnroof')
    if not far: b.parapet(P, 4.45, .95, .3, 's4cream')
    s, w, n, e = S(b, X0, X1, Z1), Wd(b, Z0, Z1, X0), N(b, X0, X1, Z0), E(b, Z0, TZ, X1); u = lambda x: x - X0
    w.face(0, w.L, 0, 5.3, 0, 's4sbl'); n.face(0, n.L, 0, 5.1, 0, 's4sbl'); coping(w, 5.6, .38, .14, 's4cream'); coping(n, 5.4, .35, .12, 's4cream')
    # ---- 400 South: block end, red brick over the shop windows, a flat canopy hung on rods
    s.box(0, u(Q), 0, 5.25, 0, .12, 's4sbl', always=True, bottom=False); s.box(-.1, u(Q) + .12, 5.22, 5.6, -.3, .26, 's4cream', always=True); a, c = u(Q), u(TX); s.face(a, c, 0, 1.0, 0, 's4sbl'); s.face(a, c, 1.0, 5.05, 0, 's4sbr'); s.box(a, c, 5.0, 5.4, -.3, .14, 's4cream', always=True); s.box(a, c, .95, 1.05, 0, .06, 's4sst')
    [s.face(p, q, 1.05, 2.75, .02, 's4blk', Pat(1.75, 1.7, .04, 1.71, .04, 1.66, .1, 0, 1, 1, **RM), 2, 1) for p, q in ((u(355.), u(358.4)), (u(358.9), u(362.9)))]; s.box(a, c + .1, 2.78, 3.0, 0, 1.2, 's4sro', always=True)
    if not far:
        [b.bar(s.p(a + .6 + k * 1.24, 3.0, 1.1), s.p(a + .6 + k * 1.24, 3.75, .03), .018, 's4blk') for k in range(11)]; [s.face(p, p + .75, 1.35, 2.45, .03, m) for p, m in ((u(356.9), 's4trim'), (u(359.3), 's4red'), (u(361.9), 's4trim'))]
        s.box(u(363.5), u(364.1), 1.3, 2.0, 0, .04, 's4trim'); s.box(1.85, 2.15, 3.2, 3.9, .12, .35, 's4sst'); s.box(u(352.), u(354.1), .0, 2.05, 0, .75, 's4lock')
    # ---- the tower: an open porch behind two flat arches, stripes, a grey neck and a low dark hipped roof
    for k, m in (('s', 2.4), ('e', 2.9)): q = b.side(TX, TZ, X, Z, k); q.holes(0, q.L, -.1, 5.75, [Hole(m, -.1, 2.5, 3.15, 2, 1.0, None, 's4sbl', seg=6)], 's4sbl'); stripes(q, .12, q.L - .05, 4.0, 4.72)
    b.top(rect(TX, TZ, X, Z), 3.15, 's4sst', down=True, ao=.6); d = S(b, TX, X, 365.4); d.face(0, d.L, -.1, 3.15, 0, 's4sst'); one(d, .9, 3.5, -.05, 2.6, .02, 's4blk', 3, 1, RM); d = E(b, TZ, Z, TX + 1.6); d.face(0, d.L, -.1, 3.15, 0, 's4sst', ao=.7); flat(S(b, TX, X, Z), 0, 4.95, .03, -5.9, 0, 'tnslab')
    for k in 'nw': q = b.side(TX, TZ, X, Z, k); q.face(0, q.L, 4.45, 5.75, 0, 's4sbl')
    [q.face(0, q.L, 5.75, 6.4, .02, 's4sst') for q in b.walls(rect(TX, TZ, X, Z))]; R = grow(rect(TX, TZ, X, Z), .65); [q.face(0, q.L, 6.4, 6.56, 0, 's4sro') for q in b.walls(R)]; b.top(R, 6.4, 's4sst', down=True, ao=.6); b.frustum(R, 6.56, [((TX + X) / 2, (TZ + Z) / 2)], 7.95, 's4sro')
    # ---- 900 East: the stripes run on over black cloth and shop windows
    e.face(0, e.L, 0, 5.1, 0, 's4sbl'); coping(e, 5.4, .35, .12, 's4cream'); stripes(e, 0, e.L - .3, 4.0, 4.72); clawn(e, .1, e.L - .4, 2.75, 3.7, 1.0, 's4blk'); e.face(.3, e.L - .6, .95, 2.75, .02, 's4blk', Pat(1.5, 1.8, .04, 1.46, .04, 1.76, .1, 0, 1, 1, **RM), 4, 1)
    if not far: units(b, [(355.4, 363.2, 2.4, 1.8, 1.), (358., 357.9, 1.4, 1.2, .4), (366.8, 360.6, 1.8, 1.2, 1.)], 4.45); s.text('887', u(365.35), 2.35, .22, .16, .2, 's4blk')
    # ---- the low sign at the drive
    y = -.7; b.box(341.6, y - .3, 372.5, .75, .55, 1.7, 'tnslab'); b.box(341.6, y + .25, 372.5, .5, 1.75, 1.5, 's4blk')
    for q in (E(b, 371.75, 373.25, 341.85), Wd(b, 371.75, 373.25, 341.35)):
        q.face(.06, 1.44, y + .31, y + 1.94, .01, 's4sgr'); q.poly([(.33, y + .42), (1.17, y + .42), (1.3, y + 1.83), (.2, y + 1.83)], .02, 's4trim')
        if not far: seven(q, .75, y + .5, 1.2, .03)

# ================================================================ Intermountain Salt Lake Clinic, 389 South 900 East
mat('s4cbr', (.048, .034, .036), .88, 'brick', 2., course=.1, block=.4, joint=.012, js=-.35, grime=.25, alt=(.037, .027, .029), var=.6); mat('s4cj', (.17, .115, .105), .85, 'none', 2.); mat('s4ctq', (.13, .33, .31), .25, 'none', 2., grime=.1); mat('s4cmu', (.33, .43, .415), .5, 'none', 2., grime=.1); mat('s4csl', (.075, .068, .064), .6, 'metal', 2., grime=.2); mat('s4cfa', (.40, .415, .42), .5, 'metal', 2., grime=.15)
mat('s4cpa', (.40, .405, .40), .55, 'metal', 2.4, course=.42, block=99., joint=.02, js=.5, metal=.25, grime=.25); mat('s4cst', (.215, .225, .19), .9, 'stone', 2., course=.3, block=.75, joint=.014, js=.5, grime=.3, alt=(.14, .15, .13), var=.7); mat('s4cgl', (.30, .42, .40), .3, 'none', 2., grime=.1); mat('s4cbo', (.012, .012, .13), .5, 'none', 2.); mat('s4cor', (.72, .17, .13), .5, 'none', 2.)
CG = dict(frame=(.30, .40, .385), glass=(.10, .175, .20), mirror=.3, lit=.35, cool=.6, blinds=.25); CW = dict(frame=(.20, .19, .17), glass=(.72, 1.25, 1.08), mirror=.09, lit=.35, cool=.6, blinds=.95)
def clinic(b):
    far = b.lod; T = 18.5; B1 = 10.85; A, C = (429.4, 345.8), (436.6, 352.55)
    P = [(419.2, 301.2), (449.2, 301.2), (449.2, 327.), (446.9, 327.), (451.4, 331.), (449.9, 332.8), (500.2, 332.8), (500.2, 344.), (498.8, 344.), (498.8, 364.3), (488.7, 364.3), (488.7, 364.1), (436.6, 364.1), C, A, (419.2, 345.8)]; b.top(P, T, 'tnroof')
    def rows(w, a, c, n, x0=.5):
        """Two storeys of brick with a square window in every bay."""
        L = (c - a) / n; w.face(a, c, -.2, .6, 0, 's4cbr'); w.face(a, c, 9.4, B1, 0, 's4cbr')
        for y0, y1, v0, v1 in ((.6, 4.9, 1.5, 3.85), (4.9, 9.4, 5.95, 8.75)): w.face(a, c, y0, y1, 0, 's4cbr', Pat(L, y1 - y0, x0, L - x0, v0 - y0, v1 - y0, .22, 0, 2, 2, **CW), n, 1)
        if not far: w.box(a, c, B1 - .12, B1, 0, .06, 's4cj'); [w.box(a + L * i + x0 - .05, a + L * (i + 1) - x0 + .05, y - .1, y, 0, .06, 's4cj') for i in range(n) for y in (1.5, 5.95)]
    def curtain(w, a, c, n, top=18.1, fins=True, o=-.08):
        """Two storeys of dark glass between turquoise bands, pale mullions, thin sunshades."""
        L = (c - a) / n; w.face(a, c, B1, 12.65, o, 's4cmu', Pat(L, 1.8, .03, L - .03, .04, 1.78, .06, 0, 2, 1, **CG), n, 1); w.face(a, c, 12.65, 14.85, o, 's4ctq'); w.face(a, c, 14.85, 17.6, o, 's4cmu', Pat(L, 2.75, .03, L - .03, .04, 2.72, .06, 0, 2, 2, **CG), n, 1); w.face(a, c, 17.6, top, o, 's4ctq')
        if far: return
        k = 2 * n
        for i in range(k + 1): u = min(max(a + (c - a) * i / k, a + .035), c - .035); [w.face(u - .035, u + .035, y0, y1, o + .02, 's4cmu') for y0, y1 in ((12.65, 14.85), (17.6, top))]
        [w.face(a, c, y - .035, y + .035, o + .024, 's4cmu') for y in (13.75, 14.85, 12.65)]; [w.face(a + L * i - .25, a + L * i + .25, B1, top, o + .028, 's4ctq') for i in range(2, n, 2)]
        if fins: [w.box(a + .5, c - .1, y, y + .07, .0, .6, 's4trim') for y in (12.62, 17.55)]
    # ---- south wing
    s = S(b, 436.6, 498.8, 364.1); rows(s, 0, 52.1, 17); curtain(s, 0, 52.1, 17); w = Wd(b, C[1], 364.1, 436.6); curtain(w, 0, w.L, 4, fins=False); w.face(0, w.L, -.2, B1, 0, 's4cbr')
    [one(w, u - .85, u + .85, y0, y1, .02, 's4cbr', 2, 2, CW, .16) for u, y0, y1 in ((3.2, 5.95, 8.75), (6.3, 5.95, 8.75), (9.4, 5.95, 8.75), (6.3, 1.5, 3.85), (9.4, 1.5, 3.85))]
    # its east end: brick with the names, a pale band on top
    q = S(b, 488.7, 498.8, 364.3); q.face(0, q.L, -.2, 18.4, 0, 's4cbr'); q.face(0, q.L, 18.4, 19.3, .02, 's4ctq'); q.box(-.05, q.L + .05, 19.25, 19.38, -.3, .1, 's4trim', always=True); q.face(0, q.L, .0, 2.3, .01, 'tnslab'); q.box(.7, 6.4, 15.1, 17.2, 0, .18, 's4cbo', always=True); Wd(b, 364.1, 364.3, 488.7).face(0, .2, 0, 19.3, 0, 's4cbr'); b.quad([(488.7, T, 364.1), (488.7, T, 354.6), (488.7, 19.3, 354.6), (488.7, 19.3, 364.1)], (-1, 0, 0), 's4cbr')
    e = E(b, 354.6, 364.3, 498.8); e.face(0, e.L, -.2, 18.4, 0, 's4cbr'); e.face(0, e.L, 18.4, 19.3, .02, 's4ctq'); e.box(-.05, e.L, 19.25, 19.38, -.3, .1, 's4trim', always=True); e.face(.8, 2.6, B1, 18.2, .02, 's4cmu', Pat(1.8, 1.84, .04, 1.76, .04, 1.8, .06, 0, 1, 1, **CG), 1, 4); [one(e, u - .75, u + .75, y0, y0 + 2.7, .02, 's4cbr', 2, 2, CW, .16) for u in (4.9, 7.4) for y0 in (14.7, 10.3)]
    if far: q.face(2.6, 6.1, 15.6, 16.6, .19, 's4trim')
    else:
        q.text('Intermountain', 4.42, 16.22, .42, .18, .2, 's4trim', 'Arial', 'bold'); q.text('Health', 3.42, 15.55, .42, .18, .2, 's4trim', 'Arial', 'bold'); [q.box(a, a + .2, 15.6, y, .18, .22, 's4cor') for a, y in ((1.3, 16.35), (1.65, 17.), (2.19, 16.25))]; q.disc(1.4, 16.62, .13, .18, .22, 's4cor', 8); arcs(q, 2.02, 16.25, .37, .37, math.pi, 0, .2, .22, 's4cor')
        q.text('Salt Lake Clinic', 2.35, 11.65, .42, 0, .08, 's4trim', 'Arial', 'bold'); q.text('InstaCare', 1.75, 10.95, .42, 0, .08, 's4sor', 'Arial', 'bold'); q.text('389', 9.1, 7.4, .42, 0, .08, 's4trim', 'Arial', 'bold'); [q.face(0, q.L, y, y + .04, .008, 's4cj') for y in (5., 9.4, 12.65, 17.)]; [q.face(u, u + .04, 2.3, 18.4, .008, 's4cj') for u in (1., 8.8)]
    # ---- west wing: plain brick block in the north, the same glass, eaves
    w = Wd(b, 301.2, 345.8, 419.2); w.face(0, 17.4, -.4, T + .3, 0, 's4cbr'); rows(w, 17.4, w.L, 9); curtain(w, 17.4, w.L, 9); s = S(b, 419.2, A[0], 345.8); rows(s, 0, s.L, 3, .6); curtain(s, 0, s.L, 3)
    # ---- between them the slanting glass front with its stone slab and the glass roof over the door
    d = wallpq(b, A, C, (440., 340.)); L = d.L; d.face(0, L, -.2, 8.3, 0, 's4cmu', Pat(L / 6, 2.1, .03, L / 6 - .03, .03, 2.07, .06, 0, 1, 1, **CG), 6, 4); d.face(0, L, 8.3, 10.3, .03, 's4cbr'); d.face(0, L, 10.3, 19.3, 0, 's4cmu', Pat(L / 6, 1.5, .03, L / 6 - .03, .03, 1.47, .05, 0, 1, 1, **{**CG, 'glass': (.13, .28, .28)}), 6, 6)
    [d.face(0, L, y, y + 1.1, .02, 's4ctq') for y in (12.75, 17.0, 18.2)]; d.quad([(L, T, -.1), (0, T, -.1), (0, 19.3, -.1), (L, 19.3, -.1)], d.N(0, 0, -1), 's4cmu'); d.box(0, L, 19.3, 19.36, -.1, .04, 's4trim', always=True)
    if not far: [d.face(L * i / 6 - .035, L * i / 6 + .035, 10.3, 19.3, .03, 's4cmu') for i in range(1, 6)]
    m, k = np.array((432.4, 349.4)), np.array((427.7, 353.6)); t = (k - m) / np.linalg.norm(k - m); o = np.array((-t[1], t[0])) * .45; b.extrude([tuple(m + o), tuple(k + o), tuple(k - o), tuple(m - o)], -.3, 13.8, 's4cst', 's4cst')
    R = [(432.2, 349.7), (435.4, 352.9), (432.2, 357.0), (428.9, 353.8)]; b.extrude(R, 4.55, 4.75, 's4cmu', 's4cgl'); b.top(R, 4.55, 's4cgl', down=True, ao=.8)
    if not far: [b.box(x, -.2, z, .16, 4.75, .16, 's4cmu') for x, z in ((432.1, 356.7), (434.9, 353.2))]
    # ---- the eaves: dark underneath, a thin pale edge
    def eave(poly, edges):
        b.top(poly, T + .02, 'tnroof'); b.top(poly, 17.95, 's4csl', down=True, ao=.65)
        for p, r in edges: v = wallpq(b, p, r, tuple(np.mean(poly, 0))); v.face(0, v.L, 17.95, T - .12, 0, 's4csl'); v.face(0, v.L, T - .14, T + .04, .02, 's4cfa')
    eave([(417.4, 318.6), (419.2, 318.6), (419.2, 345.8), (429.4, 345.8), (431., 347.4), (417.4, 347.4)], [((417.4, 318.6), (417.4, 347.4)), ((417.4, 347.4), (431., 347.4)), ((419.2, 318.6), (417.4, 318.6))])
    eave([(434.9, 351.), (436.6, 352.55), (436.6, 364.1), (488.7, 364.1), (488.7, 365.9), (434.9, 365.9)], [((434.9, 351.), (434.9, 365.9)), ((434.9, 365.9), (488.7, 365.9)), ((488.7, 365.9), (488.7, 364.1))])
    # ---- faces nobody has seen: plain brick
    for i in (0, 1, 2, 3, 4, 5, 6): w = Wall(b, P[i], P[i + 1]); w.face(0, w.L, -.3, T, 0, 's4cbr')
    # ---- plant rooms in pale metal panels; at both ends they go down to the ground as stair towers
    for x0, z0, x1, z1, ks in ((455., 344.1, 501.6, 354.6, 'nesw'), (428.2, 297.2, 438.6, 328., 'nesw'), (438.6, 301.9, 448.9, 310.6, 'nes')): b.top(rect(x0, z0, x1, z1), 22.95, 'tnroof'); [q.face(0, q.L, T, 22.95, 0, 's4cpa') for q in (b.side(x0, z0, x1, z1, k) for k in ks)]
    for R, ks in (((498.8, 344.1, 501.6, 354.6), 'nes'), ((428.2, 297.2, 438.6, 301.2), 'new')): [q.face(0, q.L, .5, T, 0, 's4cpa') for q in (b.side(*R, k) for k in ks)]
    q = b.side(498.8, 344.1, 501.6, 354.6, 'e'); [one(q, u, u + 1., 17.4, 21.8, .02, 's4blk', 1, 3, DK) for u in (1.2, 4.6)]
    R = [(450.6, 325.2), (457.6, 318.4), (461.2, 322.), (453.6, 329.2)]; b.extrude(R, 9.0, 9.3, 's4cfa', 'tnroof'); b.top(R, 9.0, 's4cfa', down=True, ao=.7); units(b, [(437., 339.5, 2.6, 6.5, .65)], T)
    if not far: [b.box(x, 4.2, z, .3, 4.8, .3, 's4cfa') for x, z in ((457.5, 319.), (460.6, 322.))]

# ================================================================ Urbie, 947 East
mat('s4ubr', (.200, .098, .070), .88, 'brick', 2., course=.075, block=.24, joint=.010, js=-.35, grime=.3, alt=(.165, .078, .056), var=.5); mat('s4upa', (.285, .355, .315), .75, 'none', 2., course=.2, block=99., joint=.014, js=.55, grime=.2); mat('s4udk', (.032, .034, .038), .6, 'metal', 2.)
UW = dict(frame=(.05, .05, .054), glass=(.14, .17, .19), mirror=.22, lit=.4, cool=.1, blinds=.3)
def urbie(b):
    far = b.lod; H = 7.25; X0, X1, Z0, Z1 = 518.0, 538.8, 341.3, 367.4; NX0, NX1, NZ = 524.5, 532.0, 356.4
    Q = [(517.3, 340.6), (539.5, 340.6), (539.5, 368.1), (531.2, 368.1), (531.2, 357.2), (525.3, 357.2), (525.3, 368.1), (517.3, 368.1)]; b.top(Q, 7.7, 'tnroof'); b.top(Q, H, 's4trim', down=True, ao=.7); [w.face(0, w.L, H, 7.72, .0, 's4trim') for w in b.walls(Q)]
    def slot(w, a, c):
        """An upright strip: three windows, pale green boards between."""
        w.face(a, c, -.1, H, .02, 's4upa'); [one(w, a, c, y0, y1, .03, 's4udk', 2, 1, UW) for y0, y1 in ((.1, 1.1), (3.0, 4.1), (6.0, 7.1))]
    def pipe(w, u):
        if not far: w.box(u - .05, u + .05, 0, H, 0, .1, 's4trim', bottom=False)
    s = S(b, X0, NX0, Z1); s.face(0, s.L, -.5, H, 0, 's4ubr'); slot(s, .7, 1.8); pipe(s, 3.15); q = S(b, NX1, X1, Z1); q.face(0, q.L, -.3, H, 0, 's4ubr'); slot(q, 5.0, 6.05); pipe(q, 3.6)
    if far: q.face(.5, 2.4, 3.6, 4.3, .02, 's4udk')
    else: q.text('URBIE', 1.45, 3.78, .55, .04, .1, 's4udk', 'Arial', 'bold'); q.box(.55, 2.38, 3.5, 3.72, 0, .06, 's4udk'); [q.text(c, .62, y, .3, .03, .08, 's4udk', 'Arial', 'bold') for c, y in (('9', 2.85), ('4', 2.4), ('7', 1.95))]
    # the court: windows with a cooler under each in the wings, open floors and a steel stair in the middle
    for w in (E(b, NZ, Z1, NX0), Wd(b, NZ, Z1, NX1)):
        w.face(0, w.L, -.2, H, 0, 's4ubr'); f = (lambda u: u) if w.n[0] > 0 else (lambda u: w.L - u); pipe(w, f(4.5)); pipe(w, f(.3))
        for u in (f(2.6), f(6.4)):
            for y in (.35, 2.95, 5.5): w.face(u - .8, u + .8, y - .25, y + 1.6, .02, 's4cfa'); wn(w, u, y + .5, 1.5, 1.1, 2, 1, .03, 's4udk', **UW)
    m = S(b, NX0, NX1, NZ); L = m.L; m.face(0, L, 0, H, 0, 's4ubr', ao=.8); c = L / 2
    for k, y in enumerate((.1, 2.6, 5.05)):
        for u in (1.6, L - 1.6): wn(m, u, y + .75, 1.9, 1.25, 2, 1, .03, 's4udk', **UW); (m.box(u - .4, u + .4, y + .25, y + .65, .02, .3, 's4trim') if not far else None)
        m.face(c - .45, c + .45, y, y + 2.05, .02, 's4udk')
        if k and not far:
            m.box(.02, L - .02, y - .16, y, 0, 1.3, 's4udk', 'tnslab')
            for a, e in ((.1, c - .95), (c + .95, L - .1)): m.box(a, e, y + .1, y + 1., 1.24, 1.28, 's4trim') if k == 1 else bars(m, [(a, 1.26), (e, 1.26)], y, 1., 's4udk', .3)
    if not far:
        def steps(u, y0, y1, o0, o1, n=6):
            for i in range(n): o = o0 + (o1 - o0) * i / n; y = y0 + (y1 - y0) * (i + 1) / n; m.box(u - .48, u + .48, y - .05, y, o - .14, o + .14, 's4udk', 'tnslab', sides=False)
            for g in (-.5, .5): b.bar(m.p(u + g, y0 + .05, o0), m.p(u + g, y1 - .05, o1), .05, 's4udk'); b.bar(m.p(u + g, y0 + .95, o0), m.p(u + g, y1 + .9, o1), .025, 's4udk')
        steps(c + .5, .05, 1.35, 4.2, 2.85); steps(c - .5, 1.35, 2.6, 2.8, 1.35); steps(c + .5, 2.6, 3.85, 1.35, 2.8); steps(c - .5, 3.85, 5.05, 2.8, 1.35); [m.box(c - 1., c + 1., y - .1, y, 2.8, 3.7, 's4udk') for y in (1.35, 3.85)]
        for u, o, y in ((c - 1., 3.65, 4.9), (c + 1., 3.65, 4.9), (c - 1., 1.3, 6.1), (c + 1., 1.3, 6.1)): p = m.p(u, 0, o); b.box(p[0], 0., p[2], .1, y, .1, 's4udk')
    e = E(b, Z0, Z1, X1); [q.face(0, q.L, -.5, H, 0, 's4ubr') for q in (e, Wd(b, Z0, Z1, X0), N(b, X0, X1, Z0))]; slot(e, 5.2, 6.3)
    b.extrude(rect(524.2, 339.9, 532.4, Z0), -.4, 7.4, 's4ubr', 'tnroof'); units(b, [(528.6, 354.6, 1., .8, .3), (538.0, 363.4, .5, .5, .3)], 7.7)

# ================================================================ House, 951 East
mat('s4hcr', (.43, .405, .325), .85, 'brick', 2., course=.075, block=.22, joint=.012, js=.2, grime=.3); mat('s4hsh', (.115, .12, .12), .92, 'plaster', 2., course=.14, block=.33, joint=.012, js=.45, grime=.3, alt=(.08, .085, .087), var=.6); mat('s4hgr', (.12, .13, .145), .7, 'none', 2., grime=.15); mat('s4hfl', (.10, .055, .040), .6, 'metal', 2., grime=.4)
def house951(b):
    h = Home(b, 1338.2, 1338.2, 's4hcr', 's4trim', .35); h.G(541.0, 346.8, 549.0, 356.3, 'z', 4.95, 4.75, 6.75, 545., 's4hsh'); h.G(540.7, 356., 547.0, 365.0, 'z', 3.4, 3.2, 5.6, 543.9, 's4hsh'); h.S(542.2, 343.2, 548.2, 347.2, 'z', 2.7, 3.05, 's4hsh')
    s = S(b, 541.05, 546.65, 364.65); s.face(0, s.L, -.2, .2, .02, 's4hgr'); wn(s, 1.72, .85, .82, 1.55, 1, 2, .03, 's4trim', **PL); s.box(3.35, 4.2, 0, 2.1, 0, .05, 's4hgr', always=True)
    if b.lod: return
    [s.box(u - .19, u + .19, .85, 2.4, 0, .06, 's4hgr') for u in (1.07, 2.37)]; s.box(3.3, 4.25, 2.1, 2.3, 0, .06, 's4trim'); s.box(3.65, 3.9, 2.42, 2.6, 0, .15, 's4udk'); s.box(3.0, 4.6, -.3, -.02, 0, .9, 'tnslab'); wn(s, 3.77, 1.15, .5, .75, 1, 1, .06, 's4hgr', **DK)
    b.lathe(546.1, 350.2, [(.62, 5.6), (.55, 6.2), (.28, 6.75), (.26, 7.3), (.42, 7.36), (.0, 7.62)], 's4hfl', 8)

# ================================================================ 959 East
mat('s4nbr', (.190, .092, .068), .88, 'brick', 2., course=.06, block=.5, joint=.012, js=-.35, grime=.3, alt=(.155, .072, .054), var=.5); mat('s4ngr', (.215, .225, .235), .85, 'none', 2., course=.2, block=.4, joint=.012, js=.4, grime=.35); mat('s4nca', (.42, .435, .41), .7, 'none', 2., grime=.25)
def shop959(b):
    X0, X1, Z0, Z1 = 551.5, 561.3, 348.6, 365.9; H = 4.55; b.top(rect(X0, Z0, X1, Z1), H, 'tnroof'); [q.face(0, q.L, -.8, H, 0, 's4ngr') for q in (E(b, Z0, Z1, X1), Wd(b, Z0, Z1, X0), N(b, X0, X1, Z0))]; s = S(b, X0, X1, Z1); L = s.L; a, c = 2.75, 7.0
    for p, r in ((0, a), (c, L)): s.face(p, r, -.6, H, 0, 's4nbr'); s.box(p, r, H - .1, H + .03, -.2, .05, 's4trim', always=True)
    s.box(2.5, 7.1, 2.45, H + .12, -.6, 1.05, 's4nca', always=True); s.box(2.48, 7.12, H + .1, H + .16, -.6, 1.08, 's4trim'); q = S(b, X0, X1, Z1 - 1.1); q.face(a, c, 0, 2.5, 0, 's4blk', Pat(1.42, 2.5, .04, 1.38, .04, 2.46, .1, 0, 1, 1, **DK), 3, 1)
    if b.lod: return
    cheek(s, a, -.1, 2.5, -1.1, 0, 1, 's4nbr', .8); cheek(s, c, -.1, 2.5, -1.1, 0, -1, 's4nbr', .8); flat(s, a, c, .02, -1.1, .3, 'tnslab'); s.text('959', 7.55, 2.15, .26, .01, .05, 's4blk', 'Arial', 'bold'); s.disc(1.4, 3.1, .12, 0, .16, 's4trim', 8); wn(q, (a + c) / 2, .03, 1.15, 2.2, 1, 1, .03, 's4cfa', **DK)
    units(b, [(556.6, 355.3, 1.8, 1.6, .8), (552.7, 350., 2., 1., .7)], H); [b.box(x, -.5, 368.1, .16, 1.5, .16, 's4cream') for x in (553.3, 555.6, 557.6, 560.2)]

# ================================================================ Flats, 975 East
mat('s4fbr', (.30, .250, .182), .88, 'brick', 2., course=.1, block=.4, joint=.012, js=-.2, grime=.35, alt=(.255, .212, .152), var=.4); mat('s4fla', (.50, .505, .49), .75, 'none', 2., course=.16, block=99., joint=.014, js=.4, grime=.25); mat('s4fdk', (.028, .024, .026), .6, 'none', 2.); mat('s4fpo', (.12, .125, .13), .6, 'metal', 2.)
FW = dict(frame=(.45, .46, .46), glass=(.9, .95, 1.), mirror=.1, lit=.42, cool=.12, blinds=.6)
def flats975(b):
    far = b.lod; H = 7.1; X0, X1, Z0, Z1 = 564.3, 608.8, 354.9, 366.1; F = (1.55, 4.2); P = [(X0, Z0), (596.3, Z0), (596.3, 349.8), (X1, 349.8), (X1, Z1), (X0, Z1)]; Q = [(563.4, 354.5), (595.8, 354.5), (595.8, 349.3), (609.3, 349.3), (609.3, 367.7), (563.4, 367.7)]
    b.top(Q, H, 'tnroof'); b.top(Q, H - .32, 's4trim', down=True, ao=.7); [w.face(0, w.L, H - .32, H + .02, 0, 's4trim') for w in b.walls(Q)]; [w.face(0, w.L, -1.5, H - .3, 0, 's4fbr') for w in b.walls(P)]
    # the open front: doors, small and big windows of flats that mirror each other in pairs
    s = S(b, X0, X1, Z1); u0, u1 = 4.4, 40.1; K = 6.3; G2 = 4.6; D, W, B = [u0 + .8], [u0 + 2.75], []
    for i in range(3): a = u0 + 3.4 + i * (K + G2); D += [a + .5, a + K - .5]; B += [a + 2.05, a + K - 2.05]; W += [a + K + 1., a + K + G2 - 1.] if i < 2 else [a + K + .65]
    D += [u1 - .8]; dark = lambda k, i: (i * 5 + k * 3) % 7 not in (2, 5)
    if far: [s.face(u0, u1, y0, y1, .02, 's4fla', Pat(3., 2., .5, 2.3, .3, y1 - y0 - .1, .1, 0, 2, 1, **FW)) for y0, y1 in ((-.4, 1.2), (1.65, 3.7), (4.3, 6.4))]
    for k, y in enumerate(F):
        s.box(u0 - .1, u1 + .1, y - .16, y, 0, 1.3, 's4fpo', 'tnslab', always=True)
        if far: continue
        [s.face(u - .46, u + .46, y, y + 2.1, .02, 's4fdk' if dark(k, i) else 's4trim') for i, u in enumerate(D)]
        for u in W: s.face(u - .6, u + .6, y, y + .95, .02, 's4fla'); wn(s, u, y + .95, 1.1, 1.05, 2, 1, .03, 's4trim', **FW)
        for u in B: s.face(u - 1.05, u + 1.05, y, y + 2.2, .02, 's4fla'); wn(s, u, y + .62, 1.85, 1.45, 2, 1, .03, 's4trim', **FW); s.box(u - .03, u + .63, y + .12, y + .52, .02, .3, 's4trim')
        n = round((u1 - u0) / .32); [s.face(u0 + (u1 - u0) * i / n - .012, u0 + (u1 - u0) * i / n + .012, y + .06, y + 1., 1.31, 's4cream') for i in range(n + 1)]; [s.face(u0, u1, y + v, y + v + .05, 1.312, 's4cream') for v in (.05, .97)]
    if not far:
        [s.face(u - .46, u + .46, -1.2, .95, .02, 's4trim') for u in D[1:-2:2]]; [wn(s, u, -.35, 1.85, 1.25, 2, 1, .03, 's4trim', **FW) for u in B]; [wn(s, u, -.1, 1.1, 1.0, 2, 1, .03, 's4trim', **FW) for u in W]
        for u in np.linspace(u0, u1, 10): p = s.p(u, 0, 1.22); b.box(p[0], -1.4, p[2], .1, 5.5, .1, 's4fpo')
        # the stair bays at both ends: boards and windows beside a flight that hangs before the wall
        for g in (1, -1):
            f = (lambda t: t) if g > 0 else (lambda t: s.L - t); p, r = sorted((f(1.), f(2.9))); s.face(p, r, -1.3, H - .4, .02, 's4fla'); [wn(s, (p + r) / 2, y, 1.8, 1.05, 2, 1, .03, 's4trim', **FW) for y in (5.4, 2.7)]; p, r = sorted((f(3.6), f(4.1))); s.box(p, r, 6., 6.2, 0, .03, 's4fdk'); up = F[1] - F[0]
            for i in range(13): x = f(.9 + 3.45 * (i + .5) / 13); y = F[0] + up * (i + 1) / 13; s.box(x - .15, x + .15, y - .05, y, .15, 1.2, 's4fpo', 'tnslab', sides=False)
            [b.bar(s.p(f(.8), F[0] - .1, o), s.p(f(4.4), F[1] - .12, o), .09, 's4fpo') for o in (.12, 1.24)]; b.bar(s.p(f(.8), F[0] + .95, 1.24), s.p(f(4.4), F[1] + .95, 1.24), .025, 's4cream'); [b.bar(s.p(f(.8 + .4 * i), F[0] + up * i / 9 - .05, 1.24), s.p(f(.8 + .4 * i), F[0] + up * i / 9 + .95, 1.24), .012, 's4cream') for i in range(9)]
        s.box(-1.1, 1., F[0] - .16, F[0], .1, 1.35, 's4fpo', 'tnslab'); s.box(s.L - 1., s.L + .1, F[0] - .16, F[0], .1, 1.35, 's4fpo', 'tnslab')
        for i in range(12): s.box(-1.05, -.05, F[0] - .21 * (i + 1) - .05, F[0] - .21 * (i + 1), 1.35 + .27 * i, 1.65 + .27 * i, 's4fpo', 'tnslab', sides=False)
        for u in (-1.08, -.02): b.bar(s.p(u, F[0] - .1, 1.3), s.p(u, F[0] - 2.7, 4.6), .06, 's4fpo'); b.bar(s.p(u, F[0] + .9, 1.3), s.p(u, F[0] - 1.7, 4.6), .025, 's4fpo')
    b.extrude(rect(590.2, 350.2, 596.3, Z0), -.5, 2.75, 's4fbr', 'tnroof')

def LM(id, name, at, g, fn, most, refs, *ids): return dict(id=id, name=name, at=at, ground=g, fn=lim(fn, most), refs=[(x, z, G(x, z)) for x, z in refs], outline=osm(*ids), skip=list(ids))
LANDMARKS = [
    LM('deltaco_809e_400s', 'Del Taco', (183.5, 356.), 1326.0, deltaco, 250, [(176., 372.), (191., 371.), (192., 345.), (176., 345.)], 292146719),
    LM('salon_o_815e_400s', 'Salon O', (210.3, 353.), 1326.5, salon, 250, [(206., 372.), (217., 371.), (217., 340.), (203.5, 350.)], 292146720),
    LM('rocc_821e_400s', 'ROCC, 821 East 400 South', (227.3, 355.), 1327.0, rocc, 250, [(220., 370.5), (234., 370.5), (219., 345.)], 292146721),
    LM('acoustic_music', 'Acoustic Music', (321.5, 360.), 1331.0, acoustic, 250, [(320., 370.), (328.5, 369.), (329., 356.), (320., 350.)], 292146722),
    LM('seven_eleven_887e', '7-Eleven, 887 East 400 South', (359.3, 361.5), 1331.3, eleven, 250, [(347., 370.), (371., 370.), (372., 356.), (347., 354.)], 292146723),
    LM('salt_lake_clinic', 'Intermountain Salt Lake Clinic', (459., 332.), 1333.7, clinic, 260, [(415., 330.), (425., 350.), (450., 369.), (485., 369.), (504., 360.), (504., 340.), (470., 328.), (453., 312.), (432., 292.)], 230129138, 1507571234, 1507571235, 1507571236),
    LM('urbie_947e_400s', 'Urbie Apartments', (528.4, 354.), 1337.5, urbie, 250, [(516., 369.), (528., 370.), (541., 368.), (540.5, 345.), (528., 337.), (515.5, 345.)], 455584522),
    LM('house_951e_400s', '951 East 400 South', (545., 354.), 1338.2, house951, 230, [(544., 367.), (540., 358.), (549.5, 360.), (546., 341.)], 507435187),
    LM('shop_959e_400s', '959 East 400 South', (556.4, 357.), 1339.3, shop959, 230, [(552., 369.), (561., 368.), (562.5, 355.), (556., 347.)], 507435189),
    LM('flats_975e_400s', '975 East 400 South', (586., 358.), 1340.6, flats975, 250, [(562., 360.), (566., 370.), (585., 370.), (607., 370.), (611., 358.), (580., 352.)], 504325305),
]
