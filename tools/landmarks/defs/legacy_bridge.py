# George S. Eccles 2002 Legacy Bridge, over Mario Capecchi Drive and the light rail (way 175300983). A cable-stayed footbridge of 2001 with one A-shaped mast.
# Measured: deck, platform, both stairs, lift tower and mast from the 2023 county lidar; plan from the aerial photo.
# Seen on Commons: "Salt Lake City, Utah (2021) - 121.jpg", "- 122.jpg", "- 131.jpg" (Another Believer, CC BY-SA 4.0), "Uofu legacybridge.jpg",
# "Legacy Bridge - University of Utah - 28 November 2012.JPG", "Legacy Bridge name - University of Utah - 28 November 2012.JPG" (south side only: the north side has no letters here).
# s runs along the bridge to the east, t across it to the south, from the west end of the span.
import math, numpy as np
from kit import *
mat('lbconc', (.43, .42, .395), .85, 'concrete', 3., grime=.35); mat('lbdeck', (.40, .395, .38), .85, 'concrete', 3., grime=.4); mat('lbwhite', (.66, .66, .64), .45, 'none', 9., grime=.12); mat('lbunder', (.13, .13, .13), .7, 'metal', 2.); mat('lbblack', (.02, .02, .022), .5, 'none', 9.); mat('lbyellow', (.62, .36, .03), .6, 'metal', 2.); mat('lbblue', (.03, .14, .42), .45, 'metal', 2.); mat('lbcable', (.40, .41, .41), .4, 'metal', 2., metal=.5)
A0 = (2768., -91.); D = (.88449618, -.46654744); N = (.46654744, .88449618)
R = lambda s, t: (A0[0] + D[0] * s + N[0] * t, A0[1] + D[1] * s + N[1] * t)
SY = [(-5., 188.7), (6., 188.8), (12., 188.9), (18., 189.1), (24., 189.35), (36., 189.9), (48., 190.5), (60., 191.1), (72., 191.67), (84., 192.2), (96., 192.8), (108., 193.35), (116., 193.6)]
Y = lambda s: float(np.interp(s, *zip(*SY)))
T0, T1, MID = -2.6, 4.25, .82; WEST = [16., 25.6, 35.2, 44.8, 54.4]; MAST = 64.3; EAST = [71.9, 79.5, 87.1, 94.7, 102.3]; END = 107.
P = lambda s, t, y: (R(s, t)[0], y, R(s, t)[1])
RP = lambda q: [R(*p) for p in q]
def slab(b, s0, s1, t0, t1, y0, y1, th, m, top=None, under=None, ends=False):
    """A plank from s0 to s1 whose upper side goes from y0 to y1."""
    up = lambda *n: (n[0] * D[0] + n[2] * N[0], n[1], n[0] * D[1] + n[2] * N[1]); L = math.hypot(s1 - s0, y1 - y0); k = (y1 - y0) / L; c = abs(s1 - s0) / L
    b.quad([P(s0, t0, y0), P(s1, t0, y1), P(s1, t1, y1), P(s0, t1, y0)], up(-k, c, 0), top or m, None, [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]); b.quad([P(s0, t0, y0 - th), P(s1, t0, y1 - th), P(s1, t1, y1 - th), P(s0, t1, y0 - th)], up(k, -c, 0), under or m, None, [(s0, t0), (s1, t0), (s1, t1), (s0, t1)])
    for t, g in ((t0, -1), (t1, 1)): b.quad([P(s0, t, y0 - th), P(s1, t, y1 - th), P(s1, t, y1), P(s0, t, y0)], up(0, 0, g), m, None, [(s0, y0 - th), (s1, y1 - th), (s1, y1), (s0, y0)])
    if ends:
        for s, y, g in ((s0, y0, -1), (s1, y1, 1)): b.quad([P(s, t0, y - th), P(s, t1, y - th), P(s, t1, y), P(s, t0, y)], up(g, 0, 0), m)
def rail(b, pts, lean=0., h=1.28, step=2.4, n=7):
    """White bars along pts (s, t, y of the floor) on posts that bend inwards."""
    for (s0, t0, y0), (s1, t1, y1) in zip(pts, pts[1:]):
        L = math.hypot(s1 - s0, t1 - t0)
        if L < .2: continue
        if b.lod: b.bar(P(s0, t0, y0 + h), P(s1, t1, y1 + h), .05, 'lbwhite'); b.bar(P(s0, t0, y0 + h * .5), P(s1, t1, y1 + h * .5), .05, 'lbwhite'); continue
        nx, nt = (t1 - t0) / L * lean, -(s1 - s0) / L * lean; q = lambda v: .22 * math.sin(v * 1.9) - .10 * v
        for k in range(n + 1): v = k / n; o = q(v); b.bar(P(s0 + nx * o, t0 + nt * o, y0 + .14 + (h - .14) * v), P(s1 + nx * o, t1 + nt * o, y1 + .14 + (h - .14) * v), .045 if k == n else .022, 'lbwhite', 4 if k == n else 3)
        m = max(1, round(L / step))
        for i in range(m + 1):
            f = i / m; s, t, y = s0 + (s1 - s0) * f, t0 + (t1 - t0) * f, y0 + (y1 - y0) * f
            for v0, v1 in ((0, .5), (.5, 1.)): b.bar(P(s + nx * (q(v0) - .03), t + nt * (q(v0) - .03), y + h * v0), P(s + nx * (q(v1) - .03), t + nt * (q(v1) - .03), y + h * v1), .045, 'lbwhite')
def flight(b, s0, t0, y0, s1, t1, y1, w):
    """Steps from the upper end (s0, t0, y0) down to (s1, t1, y1), w wide, with a sloping concrete string and rails either side."""
    L = math.hypot(s1 - s0, t1 - t0); a, c = (s1 - s0) / L, (t1 - t0) / L; n = max(2, round((y0 - y1) / .165)) if not b.lod else 4; h = w / 2; W = lambda u, v, y: P(s0 + a * u - c * v, t0 + c * u + a * v, y); dn = lambda u, v: (D[0] * (a * u - c * v) + N[0] * (c * u + a * v), 0, D[1] * (a * u - c * v) + N[1] * (c * u + a * v))
    for i in range(n):
        u, e, y = L * i / n, L * (i + 1) / n, y0 - (y0 - y1) * (i + 1) / n; b.quad([W(u, -h, y), W(e, -h, y), W(e, h, y), W(u, h, y)], (0, 1, 0), 'lbconc'); b.quad([W(u, -h, y), W(u, h, y), W(u, h, y + (y0 - y1) / n), W(u, -h, y + (y0 - y1) / n)], dn(1, 0), 'lbconc')
    for g in (-1, 1): b.quad([W(0, g * h, y0 - .55), W(L, g * h, y1 - .55), W(L, g * h, y1 + .12), W(0, g * h, y0 + .12)], dn(0, g), 'lbconc'); b.quad([W(0, g * (h - .14), y0 + .12), W(L, g * (h - .14), y1 + .12), W(L, g * h, y1 + .12), W(0, g * h, y0 + .12)], (0, 1, 0), 'lbconc')
    b.quad([W(0, -h, y0 - .55), W(L, -h, y1 - .55), W(L, h, y1 - .55), W(0, h, y0 - .55)], (0, -1, 0), 'lbconc')
    for g in (-1, 1): rail(b, [(s0 - c * g * (h - .07), t0 + a * g * (h - .07), y0 + .05), (s1 - c * g * (h - .07), t1 + a * g * (h - .07), y1 + .05)], 0., 1.05, 2.2, 5)
def round_(s, t, r, n=16): x, z = R(s, t); return circle(x, z, r, n)
def bridge(b):
    b.m = 'lbconc'; b.small = .5; G = lambda s, t: 179.
    # ---- the steel span: a concrete floor on white edge beams, dark beams between them; a kerb under the rails
    cut = [12.] + WEST + [MAST] + EAST + [END]
    for s0, s1 in zip(cut, cut[1:]):
        y0, y1 = Y(s0), Y(s1); slab(b, s0, s1, T0, T1, y0, y1, .34, 'lbconc', 'lbdeck', 'lbunder')
        for t, g in ((T0, 1), (T1, -1)):
            i, o = sorted((t + g * .12, t + g * .42)); slab(b, s0, s1, i, o, y0 - .34, y1 - .34, .62, 'lbwhite')
            i, o = sorted((t, t + g * .26)); slab(b, s0, s1, i, o, y0 + .14, y1 + .14, .16, 'lbconc')
            rail(b, [(s0, t + g * .13, y0 + .08), (s1, t + g * .13, y1 + .08)], g)
        if not b.lod:
            m = round((s1 - s0) / 2.4)
            for k in range(1, m): s = s0 + (s1 - s0) * k / m; slab(b, s - .07, s + .07, T0 + .4, T1 - .4, Y(s) - .34, Y(s) - .34, .38, 'lbunder')
    # ---- the mast: two tubes that lean together and stand upright side by side above; plates between them hold the cables
    knee, tip = 211.4, 216.3
    for g in (-1, 1):
        lo, up = (MAST, MID + g * 5.25), (MAST, MID + g * .74); sd = 12 if not b.lod else 6
        b.bar(P(*lo, 184.6), P(*up, knee), .5, 'lbwhite', sd); b.bar(P(*up, knee - .1), P(*up, tip - 1.), .5, 'lbwhite', sd)
        x, z = R(*up); c = circle(x, z, .5, sd); hx, hz = R(MAST, MID + g * 1.1); tp = [(hx + (px - x) * .35 * abs(N[0]) , hz + (pz - z) * .35) for px, pz in c]; b.frustum(c, tip - 1., tp, tip, 'lbwhite', 'lbwhite')
        x, z = R(*lo); b.lathe(x, z, [(.98, 183.), (.98, 185.6), (.62, 186.6), (.5, 186.62)], 'lbconc', sd)
    for k in range(6): y = 210.9 + k * .8; slab(b, MAST - .28, MAST + .28, MID - .5, MID + .5, y, y, .16, 'lbwhite', ends=True)
    slab(b, MAST - .45, MAST + .45, MID - 4.9, MID + 4.9, Y(MAST) - 1., Y(MAST) - 1., .75, 'lbwhite', ends=True)          # the beam under the floor
    # ---- the cables, five to each side and each end; at the edge beam a slanted white tube with a black sleeve
    for S in (WEST[::-1], EAST):
        for k, s in enumerate(S):
            slab(b, s - .22, s + .22, T0 - .35, T1 + .35, Y(s) - .42, Y(s) - .42, .5, 'lbwhite', ends=True)
            for g, t in ((-1, T0 - .22), (1, T1 + .22)):
                a, e = np.array(P(s, t, Y(s) - .75)), np.array(P(MAST, MID + g * .2, 211.2 + k * .8)); d = (e - a) / np.linalg.norm(e - a); b.bar(tuple(a), tuple(e), .03 if not b.lod else .045, 'lbcable', 3)
                if not b.lod: b.bar(tuple(a - d * .1), tuple(a + d * 1.), .12, 'lbwhite', 6); b.bar(tuple(a + d), tuple(a + d * 1.5), .15, 'lbblack', 6)
    # ---- the name, on the south edge beam
    if not b.lod:
        for s0, s1, w in ((16., 25.6, 'GEORGE S. ECCLES'), (25.6, 35.2, '2002 LEGACY BRIDGE')):
            ym = lambda s: Y(s) - .34; q = b.wall(R(s0, T1 - .12), R(s1, T1 - .12)); flip = q.n[0] * N[0] + q.n[1] * N[1] < 0
            if flip: q = b.wall(R(s1, T1 - .12), R(s0, T1 - .12))
            q.text(w, q.L / 2, ym((s0 + s1) / 2) - .47, .32, 0., .02, 'lbblack', 'DejaVu Sans', 'normal')
        for s in (14.3, 18.6):                                                      # the yellow guards over the wires of the trains
            slab(b, s - .12, s + .12, T0 + 1., T1 + .5, Y(s) - 1.12, Y(s) - 1.12, .16, 'lbyellow', ends=True)
    # ---- the concrete part to the west: floor, wall pier with a cap, round columns
    edge = [(-5., 5.6), (-1., 5.3), (3., 4.75), (7., 4.35), (12., T1)]; n0 = [(-5., -3.), (-1., -2.9), (3., -2.7), (7., T0), (12., T0)]
    for (s0, a), (s1, c), (_, e), (_, f) in zip(edge, edge[1:], n0, n0[1:]):
        y0, y1 = Y(s0), Y(s1); q = [(s0, e), (s1, f), (s1, c), (s0, a)]; yy = [y0, y1, y1, y0]
        b.quad([P(*p, y) for p, y in zip(q, yy)], (0, 1, 0), 'lbdeck', None, q); b.quad([P(*p, y - .75) for p, y in zip(q, yy)], (0, -1, 0), 'lbconc', None, q)
        for i, j in ((3, 2), (0, 1)): b.quad([P(*q[i], yy[i] - .75), P(*q[j], yy[j] - .75), P(*q[j], yy[j] + .14), P(*q[i], yy[i] + .14)], None if False else tuple(np.array((N[0], 0, N[1])) * (1 if i == 3 else -1)), 'lbconc')
        rail(b, [(s0, a - .13, y0 + .02), (s1, c - .13, y1 + .02)], -1)
        if s0 > 2: rail(b, [(s0, e + .13, y0 + .02), (s1, f + .13, y1 + .02)], 1)
    b.extrude(RP([(9.7, -1.4), (10., -1.75), (10.9, -1.75), (11.2, -1.4), (11.2, 3.1), (10.9, 3.45), (10., 3.45), (9.7, 3.1)]), 180.5, Y(10) - 1.6, 'lbconc', None); b.frustum(RP([(9.7, -1.75), (11.2, -1.75), (11.2, 3.45), (9.7, 3.45)]), Y(10) - 1.75, RP([(9.3, T0), (12., T0), (12., T1), (9.3, T1)]), Y(10) - 1.15, 'lbconc'); b.extrude(RP([(9.3, T0), (12., T0), (12., T1), (9.3, T1)]), Y(10) - 1.15, Y(10) - .75, 'lbconc', None)
    for s, t, y in ((2.5, -.9, 188.1), (2.5, 3., 188.1), (-13., -4.5, 185.9), (-13.4, 2.4, 185.9), (-12., 8.6, 185.9), (-3., -6.6, 183.6), (-3., 9.4, 183.6)): b.extrude(round_(s, t, .55, 14 if not b.lod else 7), 179.4, y, 'lbconc', None)
    # ---- the platform two metres lower, its rounded west side; steps up to the bridge between the two stairs
    west = [(-9.6, -7.9), (-12., -8.1), (-15.2, -7.4), (-16.4, -5.8), (-16.9, -2.), (-16.6, 1.6), (-15.8, 4.8), (-14.6, 8.4), (-13., 12.2), (-11.6, 13.2), (-9.6, 11.8)]; b.extrude(RP(west), 185.9, 186.5, 'lbconc', 'lbdeck'); b.top(RP(west), 185.9, 'lbconc', down=True); rail(b, [(s, t, 186.5) for s, t in west[1:-1]], 0., 1.2)
    n = 13 if not b.lod else 5
    for k in range(n):
        s0, s1, y = -11.6 + 6.6 * k / n, -11.6 + 6.6 * (k + 1) / n, 186.5 + 2.2 * (k + 1) / n; b.quad([P(s0, -3., y), P(s1, -3., y), P(s1, 5.6, y), P(s0, 5.6, y)], (0, 1, 0), 'lbconc'); b.quad([P(s0, -3., y - 2.2 / n), P(s0, 5.6, y - 2.2 / n), P(s0, 5.6, y), P(s0, -3., y)], (-D[0], 0, -D[1]), 'lbconc')
    for t, g in ((-3., -1), (5.6, 1)): b.quad([P(-11.6, t, 185.9), P(-5., t, 187.9), P(-5., t, 188.8), P(-11.6, t, 186.6)], (N[0] * g, 0, N[1] * g), 'lbconc'); rail(b, [(-11.6, t - g * .1, 186.55), (-5., t - g * .1, 188.75)], 0., 1.2)
    b.quad([P(-11.6, -3., 185.9), P(-5., -3., 187.95), P(-5., 5.6, 187.95), P(-11.6, 5.6, 185.9)], (0, -1, 0), 'lbconc')
    # ---- the stairs to the lawn: down to a landing under the bridge's end, then back to the west
    for t, w, l0, l1, foot_ in ((-5.6, 3.2, -11.3, -3.9, (-19.6, -10.4)), (8.4, 3.2, 6.7, 13.6, (-16.6, 14.7))):
        flight(b, -9.8, t, 186.5, -5., t, 184.2, w); q = RP([(-5., l0), (-.6, l0), (-.6, l1), (-5., l1)]); b.extrude(q, 183.6, 184.2, 'lbconc', 'lbdeck'); b.top(q, 183.6, 'lbconc', down=True); c = l0 + 1.7 if t < 0 else l1 - 1.7
        flight(b, -5., c, 184.2, foot_[0], foot_[1], 180.25, 3.2); far, near = (l0, l1) if t < 0 else (l1, l0); rail(b, [(-5., far, 184.2), (-.7, far, 184.2), (-.7, near, 184.2), (-5., near, 184.2)][0:4], 0., 1.1)
    # ---- the lift: a white tower with a glass front, and its gangway
    q = [(-4.7, -14.5), (-.6, -14.5), (-.6, -11.5), (-4.7, -11.5)]; pat = Pat(1.5, 3.3, .12, 1.38, .2, 3.1, .08, 0, 1, 1, .06, (.6, .6, .58), room=0, mirror=.35, lit=.4)
    for w in b.walls(RP(q), 179.6): w.face(0, w.L, 0, 13.2, 0, 'lbwhite', pat, max(1, round(w.L / 1.5))) if not b.lod else w.face(0, w.L, 0, 13.2, 0, 'lbwhite')
    b.extrude(RP([(-4.9, -14.7), (-.4, -14.7), (-.4, -11.3), (-4.9, -11.3)]), 192.8, 193.3, 'lbwhite', 'roofwhite'); b.top(RP([(-4.9, -14.7), (-.4, -14.7), (-.4, -11.3), (-4.9, -11.3)]), 192.8, 'lbwhite', down=True)
    q = RP([(-1.2, -11.5), (2., -11.5), (2., -2.8), (-1.2, -2.8)]); b.extrude(q, 188.1, 188.8, 'lbconc', 'lbdeck'); b.top(q, 188.1, 'lbconc', down=True); rail(b, [(2., -11.4, 188.8), (2., -2.9, 188.8)], 0., 1.2); rail(b, [(-1.2, -11.4, 188.8), (-1.2, -2.9, 188.8)], 0., 1.2); b.extrude(round_(.4, -8.2, .45, 12 if not b.lod else 6), 179.4, 188.1, 'lbconc', None)
    b.box(*[P(5.2, -2., Y(5))[i] for i in (0, 1, 2)], .36, 2.9, .36, 'lbblue', 'lbwhite', math.atan2(D[1], D[0]))          # the emergency telephone
    # ---- the east end, let into the slope
    b.extrude(RP([(103.6, T0 - .1), (END + 3, T0 - .1), (END + 3, T1 + .1), (103.6, T1 + .1)]), 188.8, Y(103.6) - .97, 'lbconc', None); slab(b, END, 114., T0, T1, Y(END), 193.62, .6, 'lbconc', 'lbdeck')
LANDMARKS = [dict(id='legacy_bridge', name='George S. Eccles 2002 Legacy Bridge', at=(2804., -110.), ground=1291., fn=bridge, flood=(.9, .9, 1.), refs=[(*R(10.4, .8), 1473.), (*R(MAST, MID - 5.25), 1476.4), (*R(MAST, MID + 5.25), 1477.2), (*R(-13, 0), 1471.2), (*R(-3, -13), 1471.3)],
    skip=[], clear=[RP([(-20., -15.5), (3., -15.5), (3., -3.5), (110., -3.5), (110., 5.5), (3., 5.5), (0., 15.), (-20., 18.)])], outline=[RP([(9.7, -1.75), (11.2, -1.75), (11.2, 3.45), (9.7, 3.45)]), RP([(-4.7, -14.5), (-.6, -14.5), (-.6, -11.5), (-4.7, -11.5)])])]
