# The places the user asked for "exactly as they are": docs/observed_named.md. Heights from the 2023 lidar, looks from films watched in the player.
from east_named import *
from trolley_south import ltr
# ---------------------------------------------------------------- The Other Place, 469 East 300 South (DvCjMCfwuxw 1640 to 1641.5 s, June 2022). East, north and rear walls are seen by nobody and stay plain; the western bays stand behind trees and carry on the rhythm of the three seen.
en('optan', '#b1a18e', .9, 'plaster', 3.); en('optau', '#8f8070', .9, 'plaster', 3.); en('opbl', '#77756e', .8, 'none', 3., course=.075, block=60., joint=.012, js=.7); en('opaw', '#6b2433', .85, grime=.25); en('opawl', '#8a4552', .88, grime=.25); en('opawd', '#3c2227', .9); en('oplet', '#e6dccf', .7, grime=.1); en('opgold', '#cdb98f', .7, grime=.1)
en('opbz', '#4a4238', .45); en('opwh', '#dedbd3', .6, grime=.15); en('opblk', '#1d1c1b', .5); en('opros', '#cfc3ab', .85, grime=.15); en('opcur', '#3f3d3a', .8); en('opmet', '#a9a69f', .5)
AW = [(1., 3.), (.98, 3.56), (.9, 3.74), (.72, 3.87), (.42, 3.95), (0., 3.98)]
def awning_op(b, w, a, c, g):
    """A long hood of burgundy cloth: upright front, rounded top, its east end rounded in plan, the west end against the neighbour."""
    P = AW if not b.lod else [AW[0], AW[1], AW[5]]; R = .34; E = [(c - R, 1., 0.), (c - R * .4, .93, .35), (c - .06, .66, .75), (c, .3, 1.), (c, 0., 1.)] if not b.lod else [(c - .3, 1., 0.), (c, 0., 1.)]   # u, how far out, how much the cloth looks east
    line = [(a, 1., 0.)] + E
    for (u0, f0, e0), (u1, f1, e1) in zip(line, line[1:]):
        for k, ((o0, y0), (o1, y1)) in enumerate(zip(P, P[1:])):
            t = k / max(1, len(P) - 2); up = t ** 1.5; m = 'enopaw' if k < 2 or b.lod else 'enopawl'; n = w.N((e0 + e1) / 2 * (1 - up), up, (1 - (e0 + e1) / 2) * (1 - up) + .02)
            w.quad([(u0, g + y0, o0 * f0), (u1, g + y0, o0 * f1), (u1, g + y1, o1 * f1), (u0, g + y1, o1 * f0)], n, m)
    w.quad([(a, g + 3., .02), (c - .2, g + 3., .02), (c - .2, g + 3., .95), (a, g + 3., .95)], (0, -1, 0), 'enopawd')
    w.quad([(a, g + 3., 0), (a, g + 3., 1.), (a, g + 3.7, .92), (a, g + 3.98, 0)], w.N(-1, 0, 0), 'enopaw')
    if b.lod: return
    q = b.wall(*[(w.p(u, 0, 1.)[0], w.p(u, 0, 1.)[2]) for u in (w.L, 0)]); L, d = w.L, .008
    f = 'Monotype Corsiva'; ltr(q, 'The Other Place Restaurant', 9.6, g + 3.15, .5, .0, d, 'enoplet', None, f, 'normal', fit=7.2, tol=.012); ltr(q, 'Breakfast Lunch Dinner', 2.85, g + 3.18, .4, .0, d, 'enoplet', None, f, 'normal', fit=4.3, tol=.014); ltr(q, 'Greek and American Food', 16.1, g + 3.2, .34, .0, d, 'enoplet', None, f, 'normal', fit=3.7, tol=.014)
    for k in (5.56, 13.65): [q.poly([(k - r, g + y0), (k + r, g + y0), (k + s, g + y1), (k - s, g + y1)], d, 'enopgold') for r, s, y0, y1 in ((.15, .15, 3.05, 3.1), (.11, .09, 3.1, 3.15), (.075, .06, 3.15, 3.54), (.09, .11, 3.54, 3.59), (.14, .14, 3.59, 3.63))]
    for k, e in ((.32, -1), (L - .32, 1)): q.poly(ccw_([(k + e * a_, g + y_) for a_, y_ in ((-.05, 3.07), (.06, 3.07), (.03, 3.2), (.05, 3.34), (.02, 3.42), (.1, 3.5), (.08, 3.52), (-.01, 3.45), (-.06, 3.4), (-.05, 3.3), (-.02, 3.2))]), d, 'enoplet'); q.disc(k - e * .015, g + 3.485, .035, 0, d, 'enoplet', 7)
def ccw_(r): return r if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(r, r[1:] + r[:1])) > 0 else r[::-1]
def rack_op(b, x, z, y):
    """The white bicycle rack of joined hexagons on the pavement."""
    i0 = len(b.P); r = .34; S = set(); C = [(k * r * 1.5, .36 + (k % 2) * r * .866) for k in range(5)]
    for cx, cy in C:
        p = [(round(cx + r * math.cos(math.pi / 3 * i), 3), round(cy + r * .866 / .866 * math.sin(math.pi / 3 * i), 3)) for i in range(6)]
        for i in range(6): S.add(tuple(sorted((p[i], p[(i + 1) % 6]))))
    for (a, c), (e, f) in S: b.bar((x + a, y + c, z), (x + e, y + f, z), .022, 'enopbz', 3)
    for k in (0, 2, 4): b.bar((x + C[k][0], y - .1, z), (x + C[k][0], y + .07, z), 0.03, 'enopbz', 3)
    b.free.append((i0, len(b.P)))
def other_place(b):
    b.m = 'enoptan'; b.small = .3; g, low, W, T = 20.4, 18.6, 'enoptan', 'enoptau'; q = (-630., 119.9, -611.6, 132.5); top = 27.35; w = b.side(*q, 's'); L = w.L; e = lambda v: L - v; n = 5; bay = 3.33; UX = [2.76 + bay * k for k in range(n)]; PX = [L * (k + .5) / 4 for k in range(4)]
    gl = dict(frame=(.03, .03, .033), glass=(.30, .34, .36), mirror=.2); HB = lambda a, h, px, bl=.75, room=2: win(a, h, px, 1, .045, lit=.55, **{**gl, 'blinds': bl, 'room': room})
    # ground floor from the east corner: shop window, recessed door, the long band of glass
    y0, y1 = g + .75, g + 3.05; band = (1.05, 10.27); H = [Hole(16.4, y0, 1.85, y1 - y0, 0, .14, HB(1.85, y1 - y0, 1), T), Hole(12.8, low + .4, 3.1, y1 - low - .4, 0, .75, None, T), Hole((band[0] + band[1]) / 2, y0, band[1] - band[0], y1 - y0, 0, .12, HB(band[1] - band[0], y1 - y0, 6, .33, 3), T)]
    # above: one window to a bay, in a taupe recess
    up = [Hole(x_, g + 4.25, 2.5, 1.4, 0, .1, None, T, back=T) for x_ in UX]
    if b.lod: w.face(0, L, low, top, 0, W); panes(w, [H[0], H[2]]); [w.face(h.x - .7, h.x + .7, h.y + .1, h.y + h.h - .05, .04, 'dark', win(1.4, 1.1, 4, 5, .04, WH_)) for h in up]; [w.face(x_ - 2.1, x_ + 2.1, g + 5.88, g + 6.6, .04, T) for x_ in PX]
    else:
        w.holes(0, L, low, top, H + up, W)
        d = b.side(q[0], q[1], q[2], q[3] - .75, 's'); a, c = 11.25, 14.35; d.face(a, c, low + .4, y1, .0, 'enopblk'); d.box(a, c, low + .4, g + .06, 0, .75, T); m = (a + c) / 2   # two dark doors in a black frame, a light of glass on either side
        for u0, u1, bl in ((a + .1, a + .62, .3), (c - .62, c - .1, .85)): d.box(u0 - .06, u1 + .06, g + .06, y1, 0, .05, 'enopblk'); d.face(u0, u1, g + .7, y1 - .1, .055, 'dark', HB(u1 - u0, y1 - g - .8, 1, bl))
        for u0, u1 in ((m - .86, m - .03), (m + .03, m + .86)): d.box(u0, u1, g + .06, g + 2.3, 0, .06, 'enopblk'); d.face(u0 + .1, u1 - .1, g + .25, g + 2.18, .065, 'dark', HB(u1 - u0 - .2, 1.93, 1, 0.)); k = u1 - .13 if u1 < m else u0 + .09; d.box(k, k + .04, g + 1., g + 1.3, .07, .12, 'enopmet')
        d.face(m - .82, m + .82, g + 2.36, y1 - .08, .03, 'dark', HB(1.64, y1 - g - 2.44, 2, 0.))
        for k in (1, 2): x = band[0] + (band[1] - band[0]) * k / 3; w.box(x - .13, x + .13, y0, y1, -.12, -.02, 'enopblk')
        for k, h in enumerate(up):
            x = h.x; y = h.y + .1; hh = h.h - .16; o = -.06; w.box(x - 1.15, x + 1.15, y - .03, y + hh + .03, -.1, o, 'enopwh')                                # drawn curtains behind the outer panes, the barred pane between them
            for e_ in (-1, 1): w.face(x + e_ * .86 - .25, x + e_ * .86 + .25, y + .03, y + hh - .03, o + .012, 'enopcur')
            w.face(x - .55, x + .55, y + .03, y + hh - .03, o + .012, 'dark', win(1.1, hh - .06, 4, 4, .022, WH_, glass=(.40, .45, .48), mirror=.3))
            w.box(x - 1.35, x + 1.35, h.y - .12, h.y, 0, .06, T)
        pw = (band[1] - band[0]) / 6; [w.face(band[0] + pw * k + .09, band[0] + pw * (k + 1) - .09, y1 - .8, y1 - .04, -.09, 'enopbl') for k in range(6)]; w.face(16.4 - .86, 16.4 + .86, y1 - .8, y1 - .04, -.11, 'enopbl')
    # brow over the windows, plaques with a rosette, the metal edge
    w.box(0, L, g + 5.62, g + 5.72, 0, .09, T, always=True)
    if not b.lod:
        w.box(.04, L - .04, g + 5.72, g + 5.8, 0, .05, T)
        for x in PX:
            r, s = 2.12, .09; v0, v1 = g + 5.9, g + 6.62; p = [(x - r + 2 * s, v0), (x + r - 2 * s, v0), (x + r - 2 * s, v0 + s), (x + r - s, v0 + s), (x + r - s, v0 + 2 * s), (x + r, v0 + 2 * s), (x + r, v1 - 2 * s), (x + r - s, v1 - 2 * s), (x + r - s, v1 - s), (x + r - 2 * s, v1 - s), (x + r - 2 * s, v1), (x - r + 2 * s, v1), (x - r + 2 * s, v1 - s), (x - r + s, v1 - s), (x - r + s, v1 - 2 * s), (x - r, v1 - 2 * s), (x - r, v0 + 2 * s), (x - r + s, v0 + 2 * s), (x - r + s, v0 + s), (x - r + 2 * s, v0 + s)]
            w.poly(p, .025, T); w.edge(p, 0, .025, T); m = (v0 + v1) / 2
            star = [(x + (.17 if i % 2 else .1) * math.cos(math.pi * i / 8), m + (.17 if i % 2 else .1) * math.sin(math.pi * i / 8)) for i in range(16)]; w.poly(star, .05, 'enopros'); w.edge(star, .025, .05, 'enopros'); w.disc(x, m, .05, .05, .075, 'enopros', 6)
        w.box(-.02, L + .02, top - .05, top + .02, -.06, .03, 'enopmet')
    awning_op(b, w, .02, L + .1, g)
    # the walls nobody has seen, the flat roofs, the machines on them as the lidar has them
    [F(b.side(*q, d), W, low, top if d == 'w' else 27.15) for d in 'ew']; F(b.side(*q, 'n'), W, 23.4, 27.05); b.top(rect(*q), 27., 'roofwhite'); b.lod or w.quad([(L, 27., -.25), (0, 27., -.25), (0, top, -.25), (L, top, -.25)], w.N(0, 0, -1), W); w.quad([(0, top, 0), (L, top, 0), (L, top, -.25), (0, top, -.25)], (0, 1, 0), W)
    r = (-630., 109.4, -611.7, 119.9); [F(b.side(*r, d), W, low + .3, 23.85) for d in 'new']; b.top(rect(*r), 23.7, 'roofwhite')
    if not b.lod:                                                                                               # the back, from the user's picture of the car park: a three-light window under the roof, a burgundy awning over the kitchen door, the steel store beside it
        w = b.side(-630., 119.9, -611.6, 132.5, 'n'); w.box(1.5, 4.1, 24.75, 26.25, 0, .06, 'enopwh'); [w.face(1.58 + .83 * k, 2.36 + .83 * k, 24.83, 26.17, .07, 'dark', win(.78, 1.34, 1, 2, .03, WH_)) for k in range(3)]
        w = b.side(-630., 109.4, -611.7, 119.9, 'n'); w.box(12., 13., low + .8, 23.1, 0, .05, 'enopblk'); w.box(3.4, 4.4, low + .8, 23.2, 0, .05, 'enopmet'); P0 = [w.p(u, y, o) for u, y, o in ((11.2, 23.7, 0), (13.8, 23.7, 0), (13.8, 23.1, .95), (11.2, 23.1, .95))]; skin(b, P0[::-1], 'enopaw', (0, 1, -1.)); skin(b, P0, 'enopaw', (0, -1, 1.)); w.box(11.2, 13.8, 22.95, 23.1, .92, .95, 'enopaw')
    units(b, [(-622., 121.4, 1.4, 1.1, 28.4), (-628., 127.5, 1.5, 1.3, 28.4), (-628.2, 123.6, 1., .9, 28.)], 27.); units(b, [(-626.8, 118., .8, .8, 25.), (-621.8, 117.7, 1.7, .9, 24.95), (-618., 118., 1.4, 1.2, 25.05), (-618.2, 109.9, 1., .8, 24.4)], 23.7)
    b.lod or rack_op(b, -629.9, 135.2, 20.12)
WH_ = (.62, .61, .58)
LANDMARKS = [L_('other_place', 'The Other Place', (-621., 121.), 20.6, other_place, [(-608.8, 118, 20.8), (-608.8, 131, 20.6), (-621, 134.5, 20.35), (-621, 107, 20.95)], [595951900, 595951106], [rect(-630., 119.9, -611.6, 132.5), rect(-630., 109.4, -611.7, 119.9)])]
# ================================================================ The corner of 500 East and 300 South (docs/observed_named.md sections 1 and 2)
# Heights and places: 2023 lidar, roofs also NAIP, outlines OpenStreetMap. Looks: films watched in the player, named at each building. Openly licensed photographs (Commons) are named where they were used.
# Y is metres above 1291 m. A face nobody has seen is a plain wall on purpose.
import trolley_south as _TS
globals().update({k: v for k, v in vars(_TS).items() if k[0] != '_' and k not in globals()})     # the helpers for frames, doors, letters, lamps, roof machines; nothing used above is replaced
def hw(u, y, a, h, m, px=1, py=2, fr=WH, arch=0, sill=(.08, .12, .08), d=.13, seg=5, **k): return Hole(u, y, a, h, arch, d, G1(a, h, px, py, fr, **k), m, None, sill, None, seg)
def bars(w, u0, u1, y0, y1, o, us, vs, m, t=.05, d=.05):
    """A frame that stands on a wall face at o: uprights at the shares us, rails at the shares vs of the field."""
    if w.s.lod: return
    for q in (0., *us, 1.): u = u0 + (u1 - u0 - t) * q; w.box(u, u + t, y0, y1, o, o + d, m, bottom=False)
    for q in (0., *vs, 1.): y = y0 + (y1 - y0 - t) * q; w.box(u0, u1, y, y + t, o, o + d - .01, m, bottom=False, sides=False)
def barrel(b, x0, x1, zc, half, y, rise, m, n=8, under=None, ends=('0', '1'), endm=None):
    """A half-round roof whose axis runs along x."""
    n = n if not b.lod else 4; A = [math.pi * k / n for k in range(n + 1)]; P = [(zc + half * math.cos(a), y + rise * math.sin(a)) for a in A]; N = [(0, math.sin(a) * half, math.cos(a) * rise) for a in A]; N = [tuple(c / math.hypot(*v) for c in v) for v in N]
    for k in range(n):
        q = [(x0, P[k][1], P[k][0]), (x1, P[k][1], P[k][0]), (x1, P[k + 1][1], P[k + 1][0]), (x0, P[k + 1][1], P[k + 1][0])]; b.quad(q, None, m, normals=[N[k], N[k], N[k + 1], N[k + 1]])
        if under and not b.lod: b.quad([(p[0], p[1] - .02, p[2]) for p in q], None, under, normals=[tuple(-c for c in v) for v in (N[k], N[k], N[k + 1], N[k + 1])])
    for e, x, s in (('0', x0, -1), ('1', x1, 1)):
        if e in ends: tri, vs = triangulate(P); b.fan([(x, v, z) for z, v in vs], tri, (s, 0, 0), endm or m)
def fence(b, p, q, y0, y1, m, step=.16, r=.012, posts=2.4):
    """An iron fence of thin upright bars, seen from both sides."""
    if b.lod: return
    w = b.wall(p, q); back = b.wall(q, p); L = w.L; n = max(2, round(L / step))
    for v in (w, back): [v.box(0, L, y, y + .035, -.015, .015, m, sides=False, bottom=False) for y in (y0 + .12, y1 - .14)]; [v.face(L * (k + .5) / n - r, L * (k + .5) / n + r, y0, y1, 0, m) for k in range(n)]
    k = max(1, round(L / posts)); [b.box(w.p(L * i / k, 0)[0], y0 - .2, w.p(L * i / k, 0)[2], .06, y1 - y0 + .28, .06, m) for i in range(k + 1)]
# ---------------------------------------------------------------- 250 South 500 East (way/595951175), the brick apartment block north of Moda Bonneville. Film MODA23 of docs/observed_named.md, 1.6 to 5.4 s, zoomed in from the south-east.
# Seen: the whole street front, the first metres of the south side with one stack of windows, the porch and its awning from the south. The rest of the south side stands behind Moda, north and west sides nobody has seen: plain. No number is written on it.
en('q18b', '#70463d', .9, 'brick', 1.2, alt=lin('#5d3a34'), var=.4, grime=.35); en('q18n', '#54342e', .92, 'brick', 1.2, alt=lin('#47302b'), var=.4, grime=.35); en('q18s', '#b9b2a4', .85, 'concrete', 2., grime=.35); en('q18f', '#a19d94', .9, 'concrete', 3., grime=.45); en('q18w', '#d3d1ca', .55, grime=.15); en('q18t', '#3f7f80', .6); en('q18a', '#4a2226', .88, grime=.35); en('q18d', '#241f1e', .7); en('q18e', '#b4b0a6', .5); en('q18i', '#1d1d1f', .5); en('q18ac', '#c9c7bf', .5, 'metal', 2.)
def apts250(b):
    b.m = B = 'enq18b'; b.small = .3; S, FN, WW = 'enq18s', 'enq18f', 'enq18w'; low, T, R = 20.2, 34., 33.4; q = (-625.3, 32., -593.3, 43.3); x1, z1 = q[2], q[3]
    glass = dict(glass=(.20, .23, .25), lit=.4, blinds=.45); H = lambda u, y, a, h, px: op(u, y, a, h, B, px, (.5,), WF_, .1, .055, **glass)
    # street front, u from the south corner: three sunk strips that end in round arches, pale stone over every window; the middle one lights the stairs, half a floor lower
    w = b.side(*q, 'e'); L = w.L; foot = 22.9; strips = [(2.2, 1.9, foot, 32.57), (5.6, 1.32, 25.6, 31.56), (9.05, 1.9, foot, 32.57)]
    W = {0: [H(2.2, y, 1.86, h, 2) for y, h in ((24.62, 1.46), (27.5, 1.45), (30.25, 1.45))], 1: [H(5.6, y, 1.28, h, 1) for y, h in ((26.42, 1.48), (29.2, 1.55))], 2: [H(9.05, y, 1.86, h, 2) for y, h in ((24.62, 1.46), (27.5, 1.45), (30.25, 1.45))]}
    base = [H(u, 22.42, 1.86, 1.16, 2) for u in (2.2, 9.05)]
    if b.lod: F(w, B, low, T); [panes(w, hs) for hs in W.values()]; panes(w, base); w.face(0, L, low, 22.4, .02, FN); [w.face(h.x - h.w / 2, h.x + h.w / 2, h.y + h.h, h.y + h.h + .37, .04, S) for hs in W.values() for h in hs]
    else:
        rings = [Hole(u, y0, a, y1 - y0, 1, .12, None, B, seg=10).ring(10) for u, a, y0, y1 in strips]; w.face(0, L, low, 22.4, .0, FN); wall3(w, 0, L, 22.4, foot, [], B); w.poly([(0, foot), (L, foot), (L, T), (0, T)], 0, B, rings); [w.edge(r, -.12, 0, B, True) for r in rings]; [w.band(Hole(u, y0, a, y1 - y0, 1, seg=10).ring(10)[2:], Hole(u, y0, a, y1 - y0, 1, seg=10).ring(10, .24)[2:], .012, 'enq18n', closed=False) for u, a, y0, y1 in strips]
        for k, r in enumerate(rings):
            for h in W[k]: h.pane = like(G1(h.w, h.h, 1, 1, WH, fw=.012, **glass), h.w, h.h)
            pierced(w, r, W[k], 'enq18n', -.12); frames(w, W[k], -.12)
            for h in W[k]: w.face(h.x - h.w / 2, h.x + h.w / 2, h.y + h.h, h.y + h.h + .37, -.1, S); w.box(h.x - h.w / 2 - .06, h.x + h.w / 2 + .06, h.y - .13, h.y, -.12, .05, S, bottom=False)
        for h in base: w.box(h.x - 1., h.x + 1., h.y - .02, h.y + h.h + .4, -.02, .035, S); w.face(h.x - .9, h.x + .9, h.y + .05, h.y + h.h, .045, 'dark', G1(1.8, 1.1, 2, 2, WH, **glass))
        for u, y in ((1.72, 24.68), (2.68, 27.56), (1.72, 30.31)): w.box(u - .33, u + .33, y, y + .42, -.1, .3, 'enq18ac', 'enq18ac'); w.face(u - .27, u + .27, y + .06, y + .36, .31, 'enrtud')
    w.box(0, L, 22.3, 22.42, 0, .05, FN) if not b.lod else None
    # long south side: plain up to the downpipe, a sunk strip with one dark window to a floor; behind it only wall
    w = b.side(*q, 's'); L = w.L; u = L - 5.2; hs = [op(u, y, 1.15, h, B, 1, (.5,), KF, .12, .05, glass=(.12, .14, .15), lit=.35) for y, h in ((22.5, 1.1), (24.62, 1.46), (27.5, 1.45), (30.25, 1.45))]; F(w, B, low, 22.4) if b.lod else w.face(0, L, low, 22.4, 0, FN); wall3(w, 0, L, 22.4, T, hs, B)
    if not b.lod: [w.face(h.x - .75, h.x + .75, h.y + h.h, h.y + h.h + .33, .02, S) for h in hs]; [w.box(h.x - .68, h.x + .68, h.y - .11, h.y, 0, .06, S, bottom=False) for h in hs]; w.box(L - 3.95, L - 3.83, 22.3, T - .1, .02, .13, 'enq18d', bottom=False); w.box(L - 4.05, L - 3.73, T - .3, T - .05, 0, .2, 'enq18d')
    [F(b.side(*q, d), B, low, T) for d in 'nw']; b.top(rect(*q), R, 'enroofgrey' if 'enroofgrey' in kit.MAT else 'roof'); b.parapet(rect(*q), R, T - R, .3, B)
    for d, m in (('e', 'enq18e'), ('s', 'enq18d'), ('n', 'enq18d'), ('w', 'enq18d')): v = b.side(*q, d); v.box(-.05, v.L + .05, T, T + .07, -.35, .06, m, always=True)
    b.box(-624.5, R, 40., .8, 35.6 - R, .8, B); b.extrude(rect(-626.6, 35.5, -625.3, 39.2), low, 25., B, 'roof')
    # the porch: dark side walls on a grey plinth, a white half-round roof with a teal band; from it the long red awning to the pavement
    zc, g, xp = 37.7, 22.1, -590.6; b.extrude(rect(x1, zc - 1.75, xp, zc + 1.75), low, 22.35, FN, FN)
    for s in (-1, 1):
        z = zc + s * 1.6; b.box((x1 + xp) / 2, 22.3, z, xp - x1, 1., .3, FN, FN); b.box((x1 + xp) / 2, 23.3, z, xp - x1 - .06, 1.7, .22, 'enq18d', 'enq18d')
        b.box((x1 + xp) / 2 + .06, 24.92, z + s * .14, xp - x1 + .1, .3, .06, 'enq18t', bottom=True)
    b.box(xp + .06, 24.92, zc, .06, .3, 3.54, 'enq18t', bottom=True); barrel(b, x1, xp + .1, zc, 1.77, 25.2, .72, WW, under=WW)
    w = b.side(*q, 'e'); u = z1 - zc; w.face(u - 1.4, u + 1.4, 22.35, 25.2, .03, 'enq18d'); b.lod or door(w, u, 22.4, 1, 1.0, 2.15, .05, KF, lit=.6)
    xa = -584.6; barrel(b, xp + .12, xa, zc, 1.2, 25.02, .68, 'enq18a', under='enq18d', ends=('1',))
    for s in (-1, 1):
        v = b.side(xp + .12, zc - 1.2, xa, zc + 1.2, 's' if s > 0 else 'n'); L = v.L; n = 24 if not b.lod else 1
        if b.lod: v.face(0, L, 24.72, 25.02, 0, 'enq18a')
        else:
            v.face(0, L, 24.8, 25.02, 0, 'enq18a'); v.quad([(L, 24.8, -.01), (0, 24.8, -.01), (0, 25.02, -.01), (L, 25.02, -.01)], v.N(0, 0, -1), 'enq18d')
            for k in range(n): a = L * k / n; c = L / n; v.poly([(a + c * .12, 24.72), (a + c * .88, 24.72), (a + c, 24.8), (a, 24.8)], 0, 'enq18a')
        for x in (xp + 2.3, xp + 4.2, xa - .12) if not b.lod else (xa - .12,): b.bar((x, 21.5, zc + s * 1.12), (x, 25., zc + s * 1.12), .035, 'enq18i', 4)
    if not b.lod:
        v = b.side(xp, zc - 1.2, xa, zc + 1.2, 'e'); [v.poly([(.2 * k + .03, 24.72), (.2 * k + .17, 24.72), (.2 * k + .2, 24.8), (.2 * k, 24.8)], 0, 'enq18a') for k in range(12)]; v.face(0, v.L, 24.8, 25.02, 0, 'enq18a')
        b.top(rect(xp, zc - 1., xa + .4, zc + 1.), 22.16, 'enconcp'); fence(b, (-588.2, zc + 1.3), (-588.2, 47.6), 22.1, 23.3, 'enq18i')
# ---------------------------------------------------------------- Roux, 515 East 300 South (way/595951894), the white adobe cottage of 1882 (cYQC9DKvuII 55.4 to 58 s, 2024; DvCjMCfwuxw 1649.6 to 1650.2 s). West, north and east walls: not seen.
en('qrw', '#d6d2c6', .85, 'plaster', 2.4, grime=.25); en('qrk', '#1c1c1e', .6); en('qrf', '#3b3a3b', .92, 'slate', 1.6, grime=.25); en('qrs', '#85675c', .92, 'stone', 1.6, grime=.35); en('qrp', '#dddad2', .6); en('qrd', '#a5a7a4', .6); en('qrc', '#aba79c', .9, 'concrete', 2.6, grime=.35); en('qrb', '#8d8579', .95, 'stone', 1.4, grime=.4)
def roux_(b):
    b.m = W = 'enqrw'; b.small = .3; K, RF, ST_, P = 'enqrk', 'enqrf', 'enqrs', 'enqrp'; low, g = 21.6, 23.25; dk = dict(glass=(.16, .19, .21), lit=.55, blinds=.1)
    # the gable to the street: ROUX in black on the wall under the eaves boards, one wide black window, red sandstone at the foot
    x0, x1, zf, xr, ye, yt = -510., -504., 124.3, -507., 27., 29.1; w = b.side(x0, 113., x1, zf, 's'); L = w.L; r = [(0, low), (L, low), (L, ye), (L / 2, yt), (0, ye)]
    h = Hole(L / 2 + .05, 24.05, 3.5, 2.35, 0, .12, G1(3.5, 2.35, 3 if b.lod else 1, 1, BK, fw=.05 if b.lod else .012, **dk), W, None, (.1, .12, .1))
    if b.lod: w.poly(r, 0, W); panes(w, [h])
    else:
        pierced(w, r, [h], W); a, c, y0, y1 = h.x - 1.75, h.x + 1.75, h.y, h.y + h.h; [w.box(p, q, y0, y1, -.12, .03, K, bottom=False) for p, q in ((a, a + .09), (c - .09, c), (a + .72, a + .84), (c - .84, c - .72))]; [w.box(a, c, y, y + t, -.12, .02, K, bottom=False, sides=False) for y, t in ((y0, .1), (y1 - .1, .1), (y1 - .72, .09))]
        for p, q in ((a + .09, a + .72), (c - .72, c - .09)): [w.box(p, q, y0 + v, y0 + v + .03, -.12, -.06, K, bottom=False, sides=False) for v in (.55, 1.05)]; w.box((p + q) / 2 - .015, (p + q) / 2 + .015, y0 + .1, y1 - .72, -.12, -.06, K, bottom=False)
        [w.box(a + .84 + 1.82 * k / 3 - .015, a + .84 + 1.82 * k / 3 + .015, y1 - .63, y1 - .1, -.12, -.06, K, bottom=False) for k in (1, 2)]
        ltr(w, 'ROUX', L / 2, 27.32, .5, 0, .012, K, None, 'Britannic Bold', 'normal', sx=1.12, tol=.02); swan(w, L / 2, 27.97, K, .55, .32, K, .17)
    w.box(-.03, L + .03, low, 23.72, 0, .06, ST_, always=True)
    for s, a in ((-1, 0), (1, L)):                                                                                # boards in two layers, short returns on small brackets
        e = a + s * .42; ys = ye - .42 * .7 - .02
        for o0, o1, t, dy in ((.0, .34, .2, .03), (.0, .26, .4, .0)) if not b.lod else ((0, .3, .4, .02),): q = [(e, ys - t + dy), (L / 2, yt - t + dy), (L / 2, yt + dy), (e, ys + dy)]; q = q if s < 0 else [q[1], q[0], q[3], q[2]]; w.poly(ccw_(q), o1, K); b.lod or w.edge(ccw_(q), o0, o1, K)
        p, q = sorted((e, a - s * .55)); w.box(p, q, ys - .42, ys - .16, 0, .32, K, always=True); w.box(p - .04, q + .04, ys - .18, ys - .1, 0, .37, K)
        if not b.lod: w.prism(a - s * .2, .1, [(0, ys - .78), (.05, ys - .78), (.24, ys - .42), (0, ys - .42)], K)
    ov = .42; [skin(b, [(xe, ye - ov * .7, zf + .33), (xr, yt, zf + .33), (xr, yt, 113.), (xe, ye - ov * .7, 113.)], RF) for xe in (x0 - ov, x1 + ov)]; v = b.side(x0, 113., x1, zf, 'e'); F(v, W, low, ye - .05); v.box(0, v.L, ye - .4, ye - .28, 0, ov + .02, K, always=True); v = b.side(x0, 113., x1, zf, 'n'); v.poly([(0, 27.2), (6., 27.2), (3., yt)], 0, W)
    v = b.side(x0, 113., x1, zf, 'w'); v.face(v.L - (zf - 122.), v.L, low, ye, 0, W)
    # the west part under its cross ridge; the porch goes across it, the floor three steps up
    xw, zp, zw, zr, yr = -516., 122.15, 120.35, 119., 29.05; dy = 23.85; skin(b, [(xw - .25, 26.72, zp + .4), (x0, 26.72, zp + .4), (xr, yr, zr), (xw - .25, yr, zr)], RF); skin(b, [(xw - .25, 27.35, 115.3), (x0, 27.35, 115.3), (xr, yr, zr), (xw - .25, yr, zr)], RF, (0, 1, -1)); skin(b, [(x0, 26.72, zp + .4), (xr, yr, zr), (x0, 27.2, zr)], RF, (-.2, 1, .2))
    v = b.side(xw, 115.3, x0, zp, 'w'); v.poly(ccw_([(0, low), (zw - 115.3, low), (zw - 115.3, 28.1), (zr - 115.3, yr - .08), (0, 27.3)]), 0, W); v.face(0, zw - 115.3, low, 23.72, .03, ST_); v.quad([(zw - 115.3, 27.0, 0), (zp + .4 - 115.3, 26.6, 0), (zp + .4 - 115.3, 26.75, 0), (zw - 115.3, 28.1, 0)], v.N(), W)
    w = b.side(xw, 115.3, x0, zw, 's'); L = w.L; hs = [op(u, 24.65, .85, 1.55, W, 1, (.5,), KF, .1, .05, **dk) for u in (1.15, 2.95)]; wall3(w, 0, L, dy, 27.1, hs, W); b.top(rect(xw, zw, x0, zp), dy, 'enqrc'); b.extrude(rect(xw, zw, x0, zp), low, dy, ST_, None)
    b.top(rect(xw, zw, x0, zp), 26.6, P, down=True); f = b.side(xw, zw, x0, zp + .4, 's'); f.box(-.25, f.L - .42, 26.52, 26.72, -.2, .1, K, always=True); f.box(-.0, f.L - .42, 26.25, 26.52, -.45, -.25, P)
    for x in (-515.75, -513.95, -512.15): pst(b, x, zp - .12, dy, 26.35, .1, P)
    if b.lod: w.face(4.55, 5.45, dy, 25.95, .02, 'enqrd'); return
    rl(b, (-515.65, zp - .12), (-514.05, zp - .12), dy, .85, P, .15, .045); rl(b, (-513.85, zp - .12), (-512.25, zp - .12), dy, .85, P, .15, .045)
    w.box(4.5, 5.5, dy, 26.5, 0, .06, P); w.box(4.57, 5.43, dy, 25.9, .06, .1, 'enqrd'); w.face(4.7, 5.3, 24.55, 25.75, .105, 'dark', G1(.6, 1.2, 1, 1, BK, fw=.012, lit=.7)); w.face(4.6, 5.4, 26., 26.42, .07, 'dark', G1(.8, .42, 1, 1, BK, fw=.012, lit=.7)); w.box(5.32, 5.36, 24.7, 24.95, .1, .16, HN); w.box(4.05, 4.3, 24.75, 25.2, 0, .07, K)
    p = b.side(xw, zw, x0, zp, 's'); stairs(p, 3.95, 5.55, 23.3, dy, 0, .95, 'enqrc', 3); X = lambda u: xw + u
    for u in (4.0, 5.5): b.bar((X(u), dy + .85, zp - .05), (X(u), 24.2, zp + 1.), .02, K, 4); b.bar((X(u), 23.1, zp + 1.), (X(u), 24.2, zp + 1.), .02, K, 4); b.bar((X(u), dy, zp - .05), (X(u), dy + .85, zp - .05), .02, K, 4)
    s = b.wall((-512.07, zp + .0), (-512.23, zp + .0)); [ftext(s, n, .08, 25.45 - .17 * k, .13, .02, K, 'Arial', 'bold', .06) for k, n in enumerate('515')]
    b.bar((-515.98, 21.9, zp + .3), (-515.98, 26.6, zp + .3), .035, K, 4)                                          # downpipe
    for x in (-506.6, -505.5): [b.bar(p, q, .022, K, 4) for p, q in (((x - .3, 22.8, 126.6), (x - .3, 24.16, 126.6)), ((x + .3, 22.8, 126.6), (x + .3, 24.16, 126.6)), ((x - .3, 24.16, 126.6), (x + .3, 24.16, 126.6)))]
def roux_rear(b):
    """Behind the two gables the lidar has a flat roof; nobody has seen its walls."""
    q = (-516., 108.6, -504., 115.3); [F(b.side(*q, d), 'enqrw', 21.6, 27.6) for d in 'nesw']; flat(b, rect(*q), 27.3, 27.6, 'enqrw', 'roof'); rtu(b, [(-511., 111., 1.6, 1.4, 28.6)], 27.3)
def roux(b): roux_(b); roux_rear(b)
LANDMARKS += [
    L_('apts_250s_500e', '250 South 500 East', (-609., 38.), 22.1, apts250, [(-628, 38, 21.8), (-609, 46.5, 22.0), (-590, 34, 22.2), (-586, 42, 22.2)], [595951175], [rect(-626.6, 32., -590.6, 43.3)]),
    L_('roux', 'Roux', (-510., 116.), 23.4, roux, [(-517.5, 109, 23.3), (-505, 126.5, 23.2)], [595951894], [rect(-516., 108.6, -504., 124.6)]),
]
# ---------------------------------------------------------------- Fire Station 1, 211 South 500 East (way/595951838): the hall and the west wing as before, the street side new after xEuxbuI0ZPc 814 to 823 s (April 2024): a gable of pale tan masonry, not a stepped parapet.
en('q1f', '#a99b80', .88, 'concrete', 3., course=.62, block=1.25, joint=.016, js=.85, grime=.3); en('q1p', '#8a7c6a', .88, 'concrete', 3., course=.42, block=.9, joint=.018, js=.9, grime=.3); en('q1c', '#b9b0a0', .6); en('q1r', '#a3231f', .55, grime=.2); en('q1m', '#c9c7bf', .5)
def fire(b):
    b.m = 'enfbrick'; b.small = .4; B, G, P = 'enfbrick', 'enfroof', 'enfpale'; low = 22.6; x0, x1, z0, z1 = -526.6, -501.2, -61.6, -43.; xr = -514.; U = (0, 1, 0)
    red = Pat(3.7, .72, .06, 3.64, .05, .67, .03, 0, 5, 1, .05, lin('#b3261e'), room=2, glass=(.3, .33, .34), mirror=.2, lit=.6, blinds=0.)
    def gate(w, u, y, W, H):
        """A red sectional door with one glazed row."""
        w.face(u - W / 2, u + W / 2, y - 1.5, y + H, .02, 'enfred'); w.face(u - W / 2 + .1, u + W / 2 - .1, y + H * .52, y + H * .52 + .72, .04, 'enfred', red, 1, 1)
        if not b.lod: [w.box(u - W / 2, u + W / 2, y + H * j / 5 - .03, y + H * j / 5, .02, .05, 'enfred') for j in range(1, 5)]
    # engine hall, side to 200 South: gable with a thin cap, a border along the slope round the sunk field, a tall round-headed window high up; red folding doors with a double row of small panes between taupe piers
    N1, PR = 'enq1f', 'enq1p'; w = b.side(x0, z0, x1, z1, 'n'); L = w.L; c = x1 - xr; yl, yr_, yt = 30.75, 31.0, 35.25; sl, sr = (yt - yl) / c, (yt - yr_) / (L - c); h = Hole(c, 31.35, 2.3, 2.75, 1, .2, G1(2.3, 2.75, 2, 3, WH, glass=(.36, .40, .43), lit=.3, mirror=.3), N1, None, None, None, 8)
    R = [(0, low), (L, low), (L, yr_), (c, yt), (0, yl)]
    if b.lod: w.poly(R, 0, N1); panes(w, [h])
    else:
        pierced(w, R, [h], N1); I = [(1.2, 30.55), (L - 1.2, 30.55), (L - 1.2, yr_ + 1.2 * sr - .75), (c, yt - .85), (1.2, yl + 1.2 * sl - .75)]
        for p, q in ((R[4], R[3]), (R[3], R[2])): w.poly([(p[0], p[1] - .62), (q[0], q[1] - .62), (q[0], q[1]), (p[0], p[1])], .07, N1); w.quad([(p[0], p[1] - .62, 0), (q[0], q[1] - .62, 0), (q[0], q[1] - .62, .07), (p[0], p[1] - .62, .07)], w.N(0, -1, 0), N1)
        w.box(0, L, 30.4, 30.62, 0, .1, PR, sides=False); w.box(c - 1.0, c + 1.0, 32.55, 32.64, -.2, -.1, 'enq1m')
    for p, q in ((R[4], R[3]), (R[3], R[2])): w.quad([(p[0], p[1] - .02, .16), (q[0], q[1] - .02, .16), (q[0], q[1] + .1, .16), (p[0], p[1] + .1, .16)], w.N(), 'enq1c'); w.quad([(p[0], p[1] + .1, .16), (q[0], q[1] + .1, .16), (q[0], q[1] + .1, -.4), (p[0], p[1] + .1, -.4)], w.N(-(q[1] - p[1]), abs(q[0] - p[0]), 0), 'enq1c')
    k = len(b.P); tri, vs = triangulate(R[2:]); b.fan([w.p(u, v, -.35) for u, v in vs], tri, w.N(0, 0, -1), N1, None, vs)
    n = 4; bay = (L - .9) / n
    for k in range(n + 1): u = .45 + bay * k; w.box(u - .5, u + .5, low, 30.4, 0, .32, PR, always=True); b.lod or [w.face(u - .17, u + .17, 28.05, 28.5, .33, SW), w.face(u - .13, u + .13, 28.1, 28.45, .335, 'enq1r')]
    for k in range(n):
        a, e, y0, y1 = .95 + bay * k + .0, .45 + bay * (k + 1) - .5, 25.85, 30.4; w.face(a, e, low, y1, .03, 'enq1r'); m = (e - a) / 4
        for i in range(4):
            u = a + m * i
            if b.lod: w.face(u + .12, u + m - .12, 27.6, 28.7, .05, 'dark') if i % 2 else None; continue
            w.box(u + .02, u + .1, y0, y1, .03, .075, 'enq1r', bottom=False); w.box(u + m - .1, u + m - .02, y0, y1, .03, .075, 'enq1r', bottom=False); w.face(u + .16, u + m - .16, 27.55, 28.75, .045, 'dark', G1(m - .32, 1.2, 2, 2, (.42, .05, .04), fw=.07, lit=.45))
        if not b.lod:
            for s in (a - .15, e + .15): p = w.p(s, 0, 1.3); bollard(b, p[0], p[2], 25.8, 1.05, 'enq1r')
    w = b.side(x0, z0, x1, z1, 's'); c = xr - x0; F(w, P, low, 31.0); w.poly([(0, 31.), (L, 31.), (c, 35.15)], 0, P); [gate(w, 3.0 + 6.45 * k, 25.0, 4.2, 4.4) for k in range(4)]
    if not b.lod: [w.box(u - .04, u + .04, 29.8, 31. + 4.1 * (1 - abs(u - c) / c) - .15, 0, .03, B) for u in (c - 9, c - 6, c - 3, c, c + 3, c + 6, c + 9)]
    [F(b.side(x0, z0, x1, z1, d), B, low, 31.) for d in 'ew']
    for xe in (x0 - .3, x1 + .5): skin(b, [(xe, 30.95, z0 + .3), (xr, 35.2, z0 + .3), (xr, 35.2, z1 + .6), (xe, 30.95, z1 + .6)], G); b.quad([(xe, 30.65, z1 + .6), (xr, 34.9, z1 + .6), (xr, 35.2, z1 + .6), (xe, 30.95, z1 + .6)], (0, 0, 1), 'encgrey'); skin(b, [(xe, 30.65, z1 + .6), (xr, 34.9, z1 + .6), (xr, 34.9, z1), (xe, 30.65, z1)], P, (0, -1, 0))
    # the lower west wing under its wide shallow roof with overhanging eaves
    a0, a1, c0, c1 = -545.6, -527.4, -62.8, -22.6
    for d in 'nesw':
        w = b.side(a0, c0, a1, c1, d); F(w, B, low, 28.4)
        if d in 'es' and not b.lod: [w.face(u - .55, u + .55, 26.4, 27.5, .03, P, win(1.1, 1.1, 1, 1, .08, lit=.5)) for u in [1.8 + 3.2 * k for k in range(5)]]
    E0, E1, N0, N1, xm, y0, yr, zn = -547., -526., -64.4, -21.8, -536.4, 28.0, 31.75, -53.; x2 = x0 + 1.5
    skin(b, [(E0, y0, N0), (xm, yr, zn), (xm, yr, N1), (E0, y0, N1)], G); skin(b, [(E1, y0, -42.4), (xm, yr, -42.4), (xm, yr, N1), (E1, y0, N1)], G); skin(b, [(xm, yr, zn), (E1, yr - .05, zn), (E1, y0, -42.4), (xm, yr, -42.4)], G); skin(b, [(E0, y0, N0), (xm, yr, zn), (xm, y0, N0)], G); skin(b, [(xm, y0, N0), (E1, y0, N0), (E1, yr - .05, zn), (xm, yr, zn)], G)
    b.tri([(E0 + .6, y0, N1 - .8), (E1 - .6, y0, N1 - .8), (xm, yr - .15, N1 - .8)], (0, 0, 1), B); b.top(rect(E0, N0, E1, N1), y0 - .25, P, down=True)
    for q, d in (((E0, N0, E1, N1), 'n'), ((E0, N0, E1, N1), 'w'), ((E0, N0, E1, N1), 's'), ((E0, -42.6, E1, N1), 'e')): w = b.side(*q, d); w.face(0, w.L, y0 - .25, y0 + .02, 0, 'encgrey')
    for xe in (E0, E1): b.quad([(xe, y0 - .25, N1), (xm, yr - .25, N1), (xm, yr, N1), (xe, y0, N1)], (0, 0, 1), 'encgrey')
# ---------------------------------------------------------------- Phillips Gallery, 444 East 200 South (way/595952130; xEuxbuI0ZPc 775 to 780 s, April 2024). South and east sides: not seen.
en('q4b', '#b3804f', .9, 'brick', 1.2, alt=lin('#9b6c3c'), var=.45, grime=.3); en('q4o', '#a98d64', .92, 'brick', 1.2, alt=lin('#93754c'), var=.5, grime=.45); en('q4p', '#96876f', .95, 'plaster', 2.4, grime=.55); en('q4a', '#1c4a43', .85, grime=.3); en('q4al', '#275a50', .85, grime=.3); en('q4g', '#22342f', .6); en('q4s', '#b3ab9c', .9, 'concrete', 2., grime=.4); en('q4k', '#27221f', .8, course=.1, block=.2, joint=.01, js=.7)
def phillips(b):
    b.m = B = 'enq4b'; b.small = .3; x0, x1, z0, z1, low, T = -688.3, -670.9, -68.2, -55.3, 19.6, 29.65; GF, S = 'enq4g', 'enq4s'; g = 22.05; gl = dict(glass=(.17, .20, .21), lit=.45, blinds=.2)
    w = b.side(x0, z0, x1, z1, 'n'); L = w.L; pr = .72; bay = (L - pr) / 3; FC.setdefault(GF, (.05, .10, .085)); lo, up = [], []
    for k in range(3): u = pr / 2 + bay * (k + .5); a = bay - pr; lo.append(op(u, g + .72, a, 2.2, B, 3 if k == 2 else 2, (.8,) if k == 2 else (), GF, .22, .08, None, **{**gl, 'lit': .75 if k == 2 else .4, 'room': 3})); up += [op(u + e * 1.18, 26.95, 1.08, 1.6, B, 1, (.5,), GF, .14, .06, **gl) for e in (-1, 0, 1)]
    wall3(w, 0, L, low, T, lo + up, B)
    for k in range(4): u = pr / 2 + bay * k; w.box(u - pr / 2, u + pr / 2, low, 28.75, 0, .12, B, always=True); b.lod or w.box(u - pr / 2 - .02, u + pr / 2 + .02, low, g + .62, 0, .16, S)
    for k in range(3):
        a, e = pr + bay * k, bay * (k + 1); y0, y1, o = 24.95, 25.95, .95; w.quad([(a, y0, o), (e, y0, o), (e, y1, .06), (a, y1, .06)], w.N(0, .67, .74), 'enq4a'); w.box(a, e, 26.0, 26.3, 0, .1, S); w.face(a, e, y0 - (.24 if b.lod else .14), y0, o, 'enq4al')
        for s, u in ((-1, a), (1, e)): b.tri([w.p(u, y0, .0), w.p(u, y0, o), w.p(u, y1, .06)], w.N(s, 0, 0), 'enq4a')
        w.face(a, e, g - .1, g + .7, .02, 'enq4k')
        if b.lod: continue
        w.quad([(a, y0, o - .01), (e, y0, o - .01), (e, y1 - .02, .05), (a, y1 - .02, .05)], w.N(0, -.67, -.74), 'enq4g')
        n = 16; [w.poly([(a + (e - a) * i / n, y0 - .14), (a + (e - a) * i / n + .06, y0 - .19 - .07 * ((i * 7) % 3) / 2), (a + (e - a) * (i + 1) / n - .03, y0 - .17 - .06 * ((i * 5) % 4) / 3), (a + (e - a) * (i + 1) / n, y0 - .14)], o, 'enq4al') for i in range(n)]
        if k < 2: m = 15; [w.box(a + .1 + (e - a - .2) * i / m - .018, a + .1 + (e - a - .2) * i / m + .018, g + .72, g + 2.92, -.06, -.02, KF, bottom=False) for i in range(m + 1)]
        else: w.box(a + .2, e - .2, g + .12, g + .55, .02, .05, S); w.box(a + .32, e - .32, g + .2, g + .47, .04, .06, 'enq4k'); [w.face(u, u + .55, g + .95, g + .95 + h, -.19, m_) for u, h, m_ in ((a + .5, .5, SW), (a + 1.5, .7, 'enq4s'), (a + 2.6, .45, SW))]; w.face(a + 3.0, a + 3.5, g + 1.9, g + 2.6, -.18, 'enq6o')
        w.box(a, e, 26.82, 26.94, 0, .09, GF); [w.box(a, e, y, y + .05, 0, .045, B, sides=False) for y in (28.62,)]
    if not b.lod: u = 2 * bay + pr * .5 - .75; w.box(u - .42, u - .36, g + .05, g + 2.9, -.2, -.12, 'enq1r')
    w.box(-.1, L + .1, 28.95, 29.1, 0, .22, GF, always=True); w.box(-.15, L + .15, 29.1, 29.32, 0, .36, GF, always=True)
    if not b.lod: [w.prism(pr / 2 + bay * k + e, .12, [(0, 28.4), (.06, 28.4), (.26, 28.75), (.28, 28.95), (0, 28.95)], GF) for k in range(4) for e in ((0,) if k in (0, 3) else (-.2, .2))]
    p = w.p(L - .12, 0, .2); b.bar((p[0], g - .6, p[2]), (p[0], 29., p[2]), .05, GF, 5 if not b.lod else 3)
    # west side: old brick with the remains of plaster, a big steel window, small dark ones above
    w = b.side(x0, z0, x1, z1, 'w'); L = w.L; hs = [op(4.5, 23.15, 2.9, 2.15, 'enq4o', 5, (.25, .5, .75), KF, .18, .045, None, glass=(.14, .16, .16), lit=.5), op(6.3, 26.7, .75, 1.25, 'enq4o', 1, (.5,), KF, .16, .05, None, **gl), op(8.9, 26.65, 1.15, 1.45, 'enq4o', 1, (.5,), KF, .16, .05, None, **gl)]
    wall3(w, 0, L, low, T, hs, 'enq4p'); w.box(-.02, L, T - .06, T + .04, -.2, .03, 'enq4s')
    if b.lod: w.face(0, 1., low, T, .02, B)
    else:
        w.poly([(0, low), (.95, low), (.95, 22.6), (1.2, 22.6), (1.2, 23.6), (.85, 23.6), (.85, 24.9), (1.25, 24.9), (1.25, 25.7), (.95, 25.7), (.95, 27.2), (1.15, 27.2), (1.15, 28.3), (.9, 28.3), (.9, T - .06), (0, T - .06)], .02, B)
        for q in ([(1.7, 25.6), (3.1, 25.45), (4.6, 25.9), (5.2, 26.9), (3.9, 27.6), (2.5, 27.1), (1.8, 26.4)], [(6.4, 22.2), (8.6, 22.2), (9.6, 23.4), (8.9, 25.2), (7.4, 25.5), (6.6, 24.3)], [(9.9, 24.), (12.2, 23.4), (12.8, 25.4), (12.1, 28.2), (10.3, 27.8), (10.4, 25.9)], [(1.6, 21.), (2.7, 21.), (2.8, 22.9), (2.1, 23.5), (1.6, 22.8)], [(6.9, 28.4), (9.1, 28.3), (9.9, 29.2), (7.6, 29.5)], [(2.2, 28.2), (3.9, 28.1), (4.4, 29.1), (3., 29.4)]): w.poly(ccw_(q), .012, 'enq4o')
        [w.box(h.x - h.w / 2 - .08, h.x + h.w / 2 + .08, h.y - .12, h.y, 0, .07, S, bottom=False) for h in hs]
    [F(b.side(x0, z0, x1, z1, d), 'enq4o', low, T) for d in 'es']; flat(b, rect(x0, z0, x1, z1), 29.35, T, B); b.extrude(rect(x0 + .6, z1, -677.6, -44.), low, 26.75, 'enq4o', 'roof'); b.extrude(rect(-677.6, z1, x1, -46.5), low, 29.4, 'enq4o', 'roofwhite')
en('q6o', '#c2673a', .8)
# ---------------------------------------------------------------- Yoko Ramen, 473 East, and the corner house 477 to 479 (ways 595952064, 595951790, 595951843; DvCjMCfwuxw 1640.2 to 1642.6 s, June 2022). North, east and rear walls: not seen.
en('q7o', '#8f4633', .85, 'brick', 1.2, alt=lin('#843d2c'), var=.25, grime=.25); en('q7w', '#6f3a35', .85, 'brick', 1.2, alt=lin('#63322e'), var=.25, grime=.3); en('q7t', '#94573c', .85, 'brick', 1.2, var=.2); en('q7g', '#565a5f', .7, 'plaster', 3., grime=.25); en('q7d', '#38211e', .9, 'brick', 1.2, grime=.3); en('q7s', '#8d8b86', .85, 'concrete', 2.); en('q7k', '#1d1d20', .8); en('q7l', '#dcdad3', .6)
en('q7wd', '#6a3c25', .8, 'none', 3., grime=.2); en('q7la', '#b5b2a8', .8); en('q7sl', '#d9cfae', .9); en('q7st', '#24211f', .7); en('q7cn', '#9aa0a3', .6, 'none', 3., grime=.25)
def patio7(b):
    """The terrace by the kerb (the user's picture; its ring stands 1.2 m high in the lidar at x -608.2..-602.6, z 135.4..140.8): stained boards, white lattice between them, a pale sail on four posts."""
    X0, X1, Z0, Z1 = -608.15, -602.65, 135.45, 140.75; y = lambda x, z: 20.5 + (x + 608) * .022 - (z - 136) * .043; C = [(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)]
    for k, (p, q) in enumerate(zip(C, C[1:] + C[:1])):
        if k == 0: q = (p[0] + 3.4, p[1])                                                                      # open towards the house
        n = max(2, round(math.dist(p, q) / 1.8)); P = [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n + 1)]
        for a, c in zip(P, P[1:]):
            ya, yc = y(*a), y(*c)
            for v0, v1, m in (((.05, 1.15, 'enq7wd'),) if b.lod else ((.08, .95, 'enq7la'), (.1, .22, 'enq7wd'), (.4, .52, 'enq7wd'), (.7, .82, 'enq7wd'), (1., 1.13, 'enq7wd'))):
                t = .012 if m == 'enq7la' else .035; w = b.wall(a, c)
                for e in (1, -1): skin(b, [w.p(0, ya + v0, e * t), w.p(w.L, yc + v0, e * t), w.p(w.L, yc + v1, e * t), w.p(0, ya + v1, e * t)], m, w.N(0, 0, e))
                if t > .02: skin(b, [w.p(0, ya + v1, -t), w.p(w.L, yc + v1, -t), w.p(w.L, yc + v1, t), w.p(0, ya + v1, t)], m, (0, 1, 0))
        if not b.lod: [b.box(a[0], y(*a) - .1, a[1], .1, 1.32, .1, 'enq7wd') for a in P[:-1]]
    T = [(X0, Z0, 2.5), (X1, Z0, 2.95), (X1, Z1, 2.45), (X0, Z1, 2.9)]; [b.box(x, y(x, z) - .1, z, .13, h_ + .15, .13, 'enq7wd') for x, z, h_ in T]; m = ((X0 + X1) / 2, 23.02, (Z0 + Z1) / 2); S = [(x, y(x, z) + h_, z) for x, z, h_ in T]
    for a, c in zip(S, S[1:] + S[:1]):                                                                          # each edge hangs in towards the middle
        e = tuple((a[i] + c[i]) / 2 * (.86 if i != 1 else 1) + m[i] * (.14 if i != 1 else 0) for i in range(3))
        for u, v in ((a, e), (e, c)): skin(b, [u, v, m, m], 'enq7sl', (0, 1, 0)) if b.lod else (skin(b, [u, v, m, m], 'enq7sl', (0, 1, 0)), b.quad([(q_[0], q_[1] - .02, q_[2]) for q_ in ((m, m, v, u) if np.cross(np.subtract(v, u), np.subtract(m, u))[1] > 0 else (u, v, m, m))], (0, .9, .4), 'enq7sl'))   # sunlight comes through the cloth: lit from below too
def porch7(b, x0, x1, low, fl):
    """Behind the house: a landing with a black rail under a lean-to roof, the stair down to the yard."""
    z0, z1 = 110.0, 111.8; a, c = x0 + 3.2, x1 - .1; b.box((a + c) / 2, fl - .18, (z0 + z1) / 2, c - a, .18, z1 - z0, 'enq7st', bottom=True); skin(b, [(a - .2, 27.0, z0 - .25), (c + .2, 27.0, z0 - .25), (c + .2, 27.6, z1), (a - .2, 27.6, z1)], 'enq7s', (0, 1, -.3)); skin(b, [(a - .2, 27.0, z0 - .25), (c + .2, 27.0, z0 - .25), (c + .2, 27.6, z1), (a - .2, 27.6, z1)][::-1], 'enq7s', (0, -1, .3))
    [b.box(x, low + 1., z0 + .06, .12, 27.05 - low - 1., .12, 'enq7l') for x in (a + .06, c - .06)]
    if b.lod: return
    rl(b, (a, z0 + .05), (c, z0 + .05), fl, .95, 'enq7st', .16, .04); rl(b, (c, z0 + .05), (c, z1), fl, .95, 'enq7st', .16, .04); w = b.side(x0, 111.8, x1, 128.3, 'n'); w.box(1.2, 2.2, fl, fl + 2.1, 0, .05, 'enq7l'); w.box(5.4, 6.4, 21.2, 23.3, 0, .05, 'enq7l'); [w.box(u - .55, u + .55, 25.3, 26.9, 0, .05, 'enq7l') for u in (3.6,)]; w.face(3.12, 4.08, 25.38, 26.82, .055, 'dark', win(.96, 1.44, 1, 2, .03, WH_))
    n = 12; [b.box(a - .3 - .27 * k, fl - .2 - .265 * (k + 1), (z0 + z1) / 2 - .3, .3, .05, .95, 'enq7st', bottom=True) for k in range(n)]; [b.bar((a, fl - .1 + h_, z), (a - .27 * n - .3, 21.2 + h_, z), .035, 'enq7st', 4) for z in (z0 + .1, z0 + 1.1) for h_ in (0, .95)]
    b.box(-606.1, 20.9, 108.2, 4.4, 2.4, 2.3, 'enq7cn', 'enq7cn')
def lot500(b):
    """The street side of the car park behind it, 500 East: four utility poles where the lidar has them, their cross-arms and wires, two transformers, the parking signs (the user's picture)."""
    x = -581.75; P = [(81.2, 11.1, 0), (87.1, 12.1, 1), (115.7, 10.2, 0), (132.4, 9.8, 0)]; G0 = lambda z: 21.45 - (z - 84) * .012 if z < 110 else 21.1 - (z - 110) * .01
    for z, h_, st in P: b.bar((x, G0(z) - .4, z), (x, G0(z) + h_, z), .24 if st else .16, 'enq7rs' if st else 'enq7pw', 5 if b.lod else 8); b.lod or st or (b.box(x, G0(z) + h_ - .75, z, 2.4, .12, .1, 'enq7pw', bottom=True), b.box(x, G0(z) + h_ - 1.9, z, 1.7, .1, .1, 'enq7pw', bottom=True), b.bar((x + .22, G0(z), z), (x + .22, G0(z) + 3.2, z), .045, 'enq7cn', 6))
    if b.lod: return
    y = G0(115.7) + 7.4; [b.bar((x + d_, y, 115.7), (x + d_, y + .95, 115.7), .24, 'enq7cn', 8) for d_ in (-.45, .45)]
    for d_, t_ in ((-1.1, .66), (0, .66), (1.1, .66), (-.7, 1.8), (.7, 1.8)):
        for (za, ha, _), (zc, hc, _) in zip(P, P[1:]):
            N = 6; Q = [(x + d_, (G0(za) + ha) * (1 - k / N) + (G0(zc) + hc) * k / N - t_ - 4 * .022 * abs(zc - za) * (k / N) * (1 - k / N), za + (zc - za) * k / N) for k in range(N + 1)]; [b.bar(p, q, .012, 'enq7st', 3) for p, q in zip(Q, Q[1:])]
    w = b.wall((x + .19, 81.2 + .24), (x + .19, 81.2 - .24)); y = G0(81.2); w.box(0, .48, y + 2.35, y + 2.95, 0, .012, 'enq7la'); w.poly(ell(.24, y + 2.7, .17, .17, 14), .014, 'enq7no'); w.poly(ell(.24, y + 2.7, .125, .125, 14), .016, 'enq7la'); ltr(w, 'P', .24, y + 2.63, .15, .016, .004, 'enq7st', None, 'Arial', 'bold', tol=.02)
    w.box(0, .48, y + 1.65, y + 2.27, 0, .012, 'enq7gs'); w.box(.02, .46, y + 1.67, y + 2.25, 0, .015, 'enq7la'); ltr(w, '2 HOUR', .24, y + 2.1, .09, .015, .004, 'enq7gs', None, 'Arial', 'bold', tol=.01, fit=.38); ltr(w, 'PARKING', .24, y + 1.97, .07, .015, .004, 'enq7gs', None, 'Arial', 'bold', tol=.01, fit=.38); ltr(w, '9 AM TO 6 PM', .24, y + 1.83, .06, .015, .004, 'enq7gs', None, 'Arial', 'bold', tol=.01, fit=.38)
en('q7pw', '#6d5137', .95, 'none', 3., grime=.35); en('q7rs', '#5b3324', .8, 'none', 3., grime=.3); en('q7no', '#b3202a', .6); en('q7gs', '#1f6b45', .6)
def yoko(b):
    b.m = 'enq7w'; b.small = .3; O, V, G_, DB, S, K, WT = 'enq7o', 'enq7w', 'enq7g', 'enq7d', 'enq7s', 'enq7k', 'enq7l'; low, g, fl = 18.9, 20.9, 24.45; gl = dict(glass=(.36, .42, .40), lit=.45, blinds=.55)
    Q = cw([(-600.3, 122.6), (-598.4, 122.6), (-598.4, 111.6), (-591.3, 111.6), (-591.3, 130.5), (-593.4, 132.6), (-598.1, 132.6), (-600.3, 130.4)])
    for w in b.walls(Q):
        L = w.L; nx, nz = w.n; sw, so, se = nz > .5 and nx < -.1, nz > .9, nz > .5 and nx > .1; m = O if sw else V
        hs = [op(L / 2, 25.35, 1.12, 1.95, m, 1, (.5,), WF_, .12, .06, **gl)] if sw else [op(L / 2 + e * 1.12, 25.3, .95, 2.05, m, 1, (.5,), WF_, .12, .06, **gl) for e in (-1, 1)] if so else []
        wall3(w, 0, L, fl, 29.3, hs, m); F(w, G_ if nz > .5 else V, low, fl)
        if so and not b.lod: [(w.box(h.x - .68, h.x + .68, h.y + h.h, h.y + h.h + .26, 0, .04, S), w.box(h.x - .62, h.x + .62, h.y - .14, h.y, 0, .1, S, bottom=False)) for h in hs]
        if sw and not b.lod: w.box(L / 2 - .66, L / 2 + .66, 25.21, 25.35, 0, .09, WT, bottom=False)
        if nz > .5 or nx > .9:                                                                                  # corbelled brick cornice with small teeth, its top course more orange; five holes in a cross below it
            w.box(-.05, L + .05, 29.02, 29.18, 0, .16, 'enq7t', always=True); w.box(-.08, L + .08, 29.18, 29.36, -.3, .22, 'enq7t', always=True)
            if not b.lod: w.dentils(0, L, 28.72, 29.02, 0, .13, .26, .5, m); w.box(0, L, 28.6, 28.72, 0, .06, m, sides=False); (sw or so) and [w.box(c_ + p - .06, c_ + p + .06, 28.12 + q, 28.24 + q, 0, .012, 'dark') for p, q in ((-.2, 0), (0, 0), (.2, 0), (0, .16), (0, -.16)) for c_ in ((L / 2,) if sw else (L / 2 - 1.15, L / 2 + 1.15))]
    b.top(Q, 29.1, 'roofwhite'); b.lod or [w.quad([(w.L, 29.1, -.3), (0, 29.1, -.3), (0, 29.36, -.3), (w.L, 29.36, -.3)], w.N(0, 0, -1), 'enq7t') for w in b.walls(Q)]
    w = b.wall((-593.4, 132.6), (-598.1, 132.6)); L = w.L; w.box(L / 2 - .34, L / 2 + .34, 26.7, 29.75, 0, .16, V, always=True); b.lod or w.prism(L / 2, .5, [(0, 26.2), (.03, 26.2), (.16, 26.7), (0, 26.7)], V); X = w.p(L / 2, 0, -.05); b.box(X[0], 29.3, X[2], .7, .55, .45, V); b.lod or b.box(X[0], 29.82, X[2], .82, .12, .56, 'enq7t', bottom=True)
    # the corner shop: dark glass, over it the black awning that goes round the corner, a white line at its edge
    P_ = [(-598.1, 132.6), (-593.4, 132.6), (-591.3, 130.5)]; d = 1.15; O1 = [(-598.1, 133.75), (-592.92, 133.75), (-590.49, 131.31)]
    for (p, q, r, s) in ((P_[0], P_[1], O1[1], O1[0]), (P_[1], P_[2], O1[2], O1[1])):
        n = (s[0] + r[0] - p[0] - q[0], 1.6, s[1] + r[1] - p[1] - q[1]); skin(b, [(s[0], 24.05, s[1]), (r[0], 24.05, r[1]), (q[0], 24.95, q[1]), (p[0], 24.95, p[1])], K, n); skin(b, [(s[0], 23.68, s[1]), (r[0], 23.68, r[1]), (r[0], 24.05, r[1]), (s[0], 24.05, s[1])], K, (n[0], 0, n[2]))
        if not b.lod: v = b.wall(r, s); v.face(0, v.L, 23.99, 24.03, .012, WT); skin(b, [(s[0], 24.04, s[1]), (r[0], 24.04, r[1]), (q[0], 24.93, q[1]), (p[0], 24.93, p[1])], K, (-n[0], -n[1], -n[2]))
    for p, o in ((P_[0], O1[0]), (P_[2], O1[2])): skin(b, [(p[0], 23.68, p[1]), (o[0], 23.68, o[1]), (o[0], 24.05, o[1]), (p[0], 24.95, p[1])], K, (p[0] + 595., 0, p[1] - 128.))
    for w, a, c, px in ((w, .15, L - .15, 4), (b.wall((-591.3, 130.5), (-593.4, 132.6)), .2, 2.75, 1)):
        if px == 1: w.face(a, c, g + .05, 23.9, .02, K); b.lod or door(w, (a + c) / 2, g + .08, 1, .95, 2.2, .03, KF); continue
        pane3(w, a, c, g + .45, 23.9, .02, px, (.78,), KF, .07, .09, lit=.7); w.face(a, c, low, g + .45, .02, K)
    # 473: an open porch above, dark wall behind it; the glazed slate-grey front below comes forward to the pavement
    x0, x1 = -608.3, -600.3; q = (x0, 111.8, x1, 128.3); b.extrude(rect(*q), low, 28.9, V, 'roofwhite'); w = b.side(*q, 's'); hs = [(2.1, 25.35, .95, 1.85), (4.1, fl + .05, .95, 2.3), (6.6, fl + .05, .95, 2.3)]
    if not b.lod:
        sash(w, hs[:1], WT, .08, 1, 2, WH); [w.box(u - a / 2 - .08, u + a / 2 + .08, y, y + h + .08, 0, .04, WT, bottom=False) for u, y, a, h in hs[1:]]; [w.box(u - a / 2 + .12, u + a / 2 - .12, y + v, y + v + .85, .04, .055, 'enwhfr') for u, y, a, h in hs[1:] for v in (.2, 1.25)]
    else: [w.face(u - a / 2, u + a / 2, y, y + h, .04, WT) for u, y, a, h in hs[1:]]
    zf = 132.5; q = (x0, 128.3, x1 + .1, zf); b.extrude(rect(*q), low, fl - .02, G_, 'roofgrey' if 'roofgrey' in kit.MAT else 'roof'); w = b.side(*q, 's'); w.box(-.05, w.L + .05, fl - .3, fl, 0, .16, WT, always=True)
    L = w.L; [w.box(u - .09, u + .09, low, fl - .3, 0, .06, WT) for u in (.1, L - .1)]; [w.box(u - .07, u + .07, g + 1.42, fl - .3, 0, .05, WT) for u in (L / 3, L * 2 / 3)]; w.box(0, L, g + 1.36, g + 1.46, 0, .09, WT)
    [pane3(w, L * k / 3 + .17, L * (k + 1) / 3 - .17, g + 1.5, 23.85, .02, 1, (), KF, .06, .07, lit=.7) for k in range(3)]; v = b.side(*q, 'w'); [pane3(v, u, u + 1.35, g + 1.5, 23.85, .02, 1, (), KF, .06, .07, lit=.6) for u in (.5, 2.3)]
    if not b.lod:                                                                                               # painted large on the grey wall below: YO, the bear in its oval, KO
        c = L / 2; [ltr(w, t_, c + e_ * 1.15, g + .42, .62, .0, .014, SW, None, 'Arial Black', 'normal', tol=.03, fit=1.15) for t_, e_ in (('YO', -1), ('KO', 1))]; w.poly(ell(c, g + .74, .4, .52, 16), .008, SW)
        w.poly(ccw_([(c + a_ * 1.25, g + .74 + (y_ - 25.23) * 1.25) for a_, y_ in ((-.16, 24.92), (-.04, 24.92), (-.01, 25.08), (.04, 24.92), (.17, 24.92), (.14, 25.12), (.16, 25.32), (.06, 25.44), (.04, 25.54), (-.07, 25.54), (-.1, 25.42), (-.17, 25.3), (-.15, 25.1))]), .016, 'enq7k'); ftext(w, 'OPEN', L * 5 / 6, 22.75, .17, .06, 'greenglow' if 'greenglow' in kit.MAT else 'enq4al')
    patio7(b); porch7(b, x0, x1, low, fl)
    q = (x0 - .12, 128.3, x1 + .1, 131.35); skin(b, [(q[0], 28.8, q[1]), (q[2], 28.8, q[1]), (q[2], 28.42, q[3]), (q[0], 28.42, q[3])], 'enq7s'); F(b.side(*q, 's'), WT, 28.08, 28.44); w = b.side(*q, 'w'); w.poly([(0, 28.08), (w.L, 28.08), (w.L, 28.44), (0, 28.82)], 0, WT); b.top(rect(*q), 28.08, WT, down=True)
    for x in (x0 + .1, -604.3, x1 - .1): b.box(x, fl, 131.2, .15, 3.64, .15, WT)
    if b.lod: b.side(x0, 128.3, x1, 131.3, 's').face(0, 8., fl + .1, fl + .95, 0, WT)
    else: rl(b, (x0 + .15, 131.22), (-604.4, 131.22), fl, .95, WT, .16, .05); rl(b, (-604.2, 131.22), (x1 - .15, 131.22), fl, .95, WT, .16, .05); rl(b, (x0 + .1, 128.4), (x0 + .1, 131.15), fl, .95, WT, .16, .05); [b.bar(*p, .06, WT, 5) for p in (((x0 - .05, 28.2, 131.4), (x0 - .05, 27.7, 131.)), ((x0 - .05, 27.7, 131.), (x0 - .05, 24.4, 131.)), ((x0 - .05, 24.4, 131.), (x0 - .05, 24., zf + .1)), ((x0 - .05, 24., zf + .1), (x0 - .05, 20.7, zf + .1)))]
    # the box sign that stands out at the first floor: YO, a bear in an oval, KO, the small word under the KO
    def yo(w, o):
        c = w.L / 2; ltr(w, 'YO', c - .74, 25.0, .42, o - .02, .014, SW, None, 'Arial Black', 'normal', tol=.03, fit=.72); ltr(w, 'KO', c + .74, 25.0, .42, o - .02, .014, SW, None, 'Arial Black', 'normal', tol=.03, fit=.72); ftext(w, 'RAMEN', c + .78, 24.8, .1, o - .005, SW, 'Arial', 'bold', .08)
        w.poly(ell(c, 25.2, .33, .4, 14), o - .006, SW); w.poly(ccw_([(c - .16, 24.92), (c - .04, 24.92), (c - .01, 25.08), (c + .04, 24.92), (c + .17, 24.92), (c + .14, 25.12), (c + .16, 25.32), (c + .06, 25.44), (c + .04, 25.54), (c - .07, 25.54), (c - .1, 25.42), (c - .17, 25.3), (c - .15, 25.1)]), o + .004, 'enq7k')
    cab(b, (-600.45, 132.65), (-600.45, 135.05), 24.68, 25.72, .22, 'enq7k', SW, yo, .04); b.lod or [b.bar((-600.45, y, 132.4), (-600.45, y, 132.7), .03, KF, 3) for y in (24.85, 25.55)]
# ---------------------------------------------------------------- Steel Encounters, 525 East 300 South (way/595951276; DvCjMCfwuxw 1650.8 to 1652.5 s, June 2022, from the south-west). The long face in the film is the WEST wall, the foreshortened one the street front:
# the ribbon of glass runs round the south-west corner. Seen: the southern 11 m of the west wall, the street front as far as the trees let it. North wall, east wall and the rest of the west wall: not seen, plain.
en('q5b', '#5b483e', .92, 'none', 3., course=.07, block=.6, joint=.012, js=.6, var=.2, alt=lin('#523f36'), grime=.3); en('q5w', '#bdb5a5', .7, 'concrete', 4., grime=.2); en('q5l', '#4a4641', .6); en('q5p', '#b0a99a', .7); en('q5c', '#b0a898', .9, 'concrete', 3., grime=.35)
def steel(b):
    b.m = B = 'enq5b'; b.small = .3; O = (-496.9, 89.6, -479.1, 130.9); q = (O[0] + .4, O[1] + .4, O[2] - .4, O[3] - .4); low, h0, h1, T = 21.2, 28.25, 29.15, 30.75; P, dkp = 'enq5p', dict(glass=(.13, .15, .16), lit=.4, blinds=.2); FC.setdefault(P, (.50, .47, .41))
    def ribbon(w, a, c, posts, ends=(1, 1)):
        w.quad([(a, h0, -.18), (c, h0, -.18), (c, h0, 0), (a, h0, 0)], (0, 1, 0), B); w.face(a, c, h0, h1, -.18, 'dark', G1(c - a, .9, 1, 1, BK, fw=.012, **dkp), 1, 1); [w.quad([(u, h0, -.18), (u, h0, 0), (u, h1, 0), (u, h1, -.18)], w.N(e, 0, 0), B) for u, e, on in ((a, 1, ends[0]), (c, -1, ends[1])) if on]; b.lod or [w.box(u - .06, u + .06, h0, h1, -.18, -.02, P, bottom=False) for u in posts]
    # west wall, d counted from the street corner
    w = b.side(*q, 'w'); L = w.L; F(w, B, low, h0); ribbon(w, L - 4.1, L, (L - 4.04, L - 2.95, L - .06), (1, 0)); ribbon(w, L - 11., L - 6.8, (L - 9.4,)); [w.face(a, c, h0, h1, 0, B) for a, c in ((0, L - 11.), (L - 6.8, L - 4.1))]; w.box(L - 4.34, L - 4.24, low, h1, 0, .015, 'dark')
    for d0, d1, y0, y1, px, ys in ((4.2, 2.8, 23.05, 25.3, 2, (.72,)), (8.2, 7., 23.05, 25.3, 1, (.3,)), (10.7, 9.6, 23.9, 25.3, 1, ())): pane3(w, L - d0, L - d1, y0, y1, .02, px, ys, P if px == 2 else KF, .07, .05, **{**dkp, 'glass': (.30, .33, .34) if px == 2 else (.13, .15, .16)})
    # street front: brick at the corner, a slot with a concrete foot, then the upper floor stands over a ground floor set back
    w = b.side(*q, 's'); L = w.L; dp = 1.6; yb = 26.2; ribbon(w, 0, 2.05, (.06,), (0, 1)); w.face(0, 2.05, low, h0, 0, B); w.face(2.05, 3.4, low, h1, 0, B); w.quad([(3.4, low, -dp), (3.4, low, 0), (3.4, h1, 0), (3.4, h1, -dp)], w.N(1, 0, 0), B)
    w.face(3.4, 4.2, 27.2, h1, -.35, 'dark', G1(.8, 1.95, 1, 1, BK, fw=.03, **dkp), 1, 1); w.box(3.4, 4.2, yb, 27.2, -.35, -.05, 'enq5c'); w.quad([(4.2, yb, -.35), (4.2, yb, 0), (4.2, h1, 0), (4.2, h1, -.35)], w.N(-1, 0, 0), B); w.face(4.2, L, yb, h0, 0, B); ribbon(w, 4.2, L, (5.4, 8.6, 11.4, 14.2, L - .06), (1, 0))
    w.face(3.4, L, low, yb, -dp, B); w.quad([(3.4, yb, -dp), (L, yb, -dp), (L, yb, 0), (3.4, yb, 0)], (0, -1, 0), 'enq5c', ao=.7); pane3(w, 5., 8.4, 23.3, 25.9, -dp + .02, 3, (), KF, .07, .06, **dkp)
    v = b.side(*q, 'e'); v.face(0, dp, yb, h1, 0, B); v.face(dp, v.L, low, h1, 0, B); F(b.side(*q, 'n'), B, low, h1)
    Q = rect(*O); b.extrude(Q, h1, T, 'enq5w', None); b.top(Q, h1, 'enq5w', down=True); b.lod or [v.box(-.02, v.L + .02, T - .1, T + .02, -.05, .03, 'enq5l') for v in b.walls(Q)]; b.top(Q, 30.6, 'roofwhite'); b.parapet(Q, 30.6, .15, .3, 'enq5w'); rtu(b, [(-487.5, 95.5, 3., 2., 32.), (-489., 107.5, 2., 2., 31.9), (-487.5, 110.5, 2.2, 3.5, 31.9), (-487.4, 122.3, 2.4, 2.4, 31.6)], 30.6)
# ---------------------------------------------------------------- Midtown Plaza (way/595951397; xEuxbuI0ZPc 780 to 786 s): the model stands; its corner pier gets the small square tiles, the lower bays to 200 South their pale parapets, the lawn its board. The Art Museum's drum is cream (Commons photographs named at temple()).
en('q9t', '#ab997c', .7, 'none', 3., course=.075, block=.075, joint=.012, js=.8, grime=.2); en('q9p', '#b3a68f', .9, 'concrete', 3., grime=.35); en('q9c', '#bfb39a', .85, 'plaster', 3., grime=.3)
_midtown, _temple = midtown, temple
def midtown(b):
    _midtown(b); x0, z0 = -659.55, -67.2; low = 19.6
    for d in 'nw': w = b.side(x0, z0, -640.75, -21.9, d); a, c = (w.L - 1.35, w.L + .06) if d == 'n' else (-.06, 1.35); w.box(a, c, low, 41.85, 0, .56, 'enq9t', always=True)
    w = b.side(x0, z0, -640.75, -21.9, 'n'); [w.box(.8, w.L - 1.35, y, y + 1.1, 0, .5, 'enq9p', always=True) for y in (25.6,)]
    if b.lod: return
    def sg(v, o): ltr(v, 'Midtown', v.L / 2, 23.2, .36, o - .02, .013, 'enq4g', None, 'Arial', 'bold', fit=1.2); ltr(v, 'Plaza', v.L / 2, 22.84, .36, o - .02, .013, 'enq4g', None, 'Arial', 'bold', fit=1.2)
    cab(b, (-656.6, -71.4), (-656.6, -69.9), 22.7, 23.65, .1, SW, SW, sg, .03); [b.box(-656.6, 20.9, z, .09, 2.85, .09, SW) for z in (-71.45, -69.85)]
def temple(b):
    _temple(b); b.lathe(-759.7, 44., [(5.19, 31.1), (5.19, 35.62)], 'enq9c', 8, a0=math.pi / 8, a1=math.pi / 8 + 2 * math.pi, flat=True)
LANDMARKS += [
    L_('fire_station_1', 'Salt Lake City Fire Station 1', (-524., -43.), 25.3, fire, [(-514, -66, 25.8), (-514, -40, 25.6), (-550, -22, 24.3)], [595951838], [rect(-546., -63., -527., -22.4), rect(-527., -62., -501., -42.8)]),
    L_('phillips_gallery', 'Phillips Gallery', (-679.6, -58.), 22.0, phillips, [(-690, -71, 21.8), (-669, -71, 22.2)], [595952130], [rect(-688.6, -68.5, -670.6, -44.)]),
    L_('yoko_ramen', 'Yoko Ramen and corner house', (-600., 122.), 20.9, yoko, [(-600, 136, 20.7), (-589, 112, 21.1)], [595952064, 595951790, 595951843], [rect(-608.6, 111.4, -591., 132.8)]),
    L_('lot_500e', 'Car park on 500 East', (-581.8, 106.), 21.2, lot500, [(-583.5, 81, 21.45), (-583.5, 116, 21.0)], [], [rect(-582.1, 80.8, -581.4, 81.6)]),
    L_('steel_encounters', 'Steel Encounters', (-488., 110.3), 23.4, steel, [(-488, 134, 23.1), (-476, 90, 24.2)], [595951276], [rect(-497., 89.2, -478.9, 131.4)]),
    L_('midtown_plaza', 'Midtown Plaza', (-627., -36.), 22.6, midtown, [(-663, -70, 22.2), (-588, -1, 22.5)], [595951397], [rect(-659.6, -67.3, -632., -21.8), rect(-632., -44., -591.5, -1.)]),
    L_('bnai_israel', "Salt Lake Art Museum (former B'nai Israel Temple)", (-760., 44.), 19.4, temple, [(-783, 35, 19.0), (-783, 53, 18.9), (-745, 56, 19.4)], [595951282], [rect(-782., 35.6, -716.5, 53.3)]),
]
# ---------------------------------------------------------------- 457 East 300 South (way/595951379), the arcade beside The Other Place (DvCjMCfwuxw 1634.6 to 1637.8 s, June 2022). Behind the trees at its east end the rhythm goes on as seen; side and rear walls: not seen.
en('qas', '#9e917b', .9, 'plaster', 3., grime=.3); en('qat', '#8f8374', .85, 'plaster', 3.); en('qac', '#b0673a', .5, 'metal', .8, course=60., block=.42, joint=.03, js=.55, grime=.2); en('qae', '#a55c30', .5); en('qad', '#7d776c', .8); en('qag', '#a9bfa6', .6); en('qap', '#aea48f', .85, 'plaster', 3., grime=.25)
def arcade457(b):
    b.m = W = 'enqas'; b.small = .3; CU, TP, CM = 'enqac', 'enqat', 'enqap'; x0, x1, z0, zf, zc = -659.5, -630.15, 113.4, 129.4, 131.55; low, g, R = 18.4, 20.05, 26.2; q = (x0, z0, x1, zf); L = x1 - x0; ca, cc, ct, cp, dp = 10.3, 20.7, 28.45, 27.05, 1.5
    # the front parapet: low wings, a raised middle with rounded copper shoulders
    w = b.side(*q, 's'); F(w, W, 25.2, cp); w.face(ca, cc, cp, ct, 0, W) if b.lod else None; n = 5; r = 1.0; ar = [(ca + r - r * math.cos(math.pi / 2 * k / n), ct - r + r * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]; al = [(L - u + (ca + cc - L), v) for u, v in ar]
    if not b.lod: w.poly(ccw_([(ca, cp), (cc, cp)] + [(ca + cc - u, v) for u, v in ar] + ar[::-1]), 0, W); w.quad([(ca, cp, -dp), (cc, cp, -dp), (cc, ct - r, -dp), (ca, ct - r, -dp)], w.N(0, 0, -1), W)
    for m in ((lambda u: u, -1), (lambda u: ca + cc - u, 1)):
        f, s = m; w.quad([(f(ca), cp, -dp), (f(ca), cp, 0), (f(ca), ct - r, 0), (f(ca), ct - r, -dp)], w.N(s, 0, 0), W)
        for (u, v), (u2, v2) in (zip(ar, ar[1:]) if not b.lod else [(ar[0], ar[-1])]): w.quad([(f(u), v, .06), (f(u2), v2, .06), (f(u2), v2, -dp), (f(u), v, -dp)], w.N(s * (v2 - v), u2 - u, 0), CU); b.lod or w.quad([(f(u), v - .12, .06), (f(u2), v2 - .12, .06), (f(u2), v2, .06), (f(u), v, .06)], w.N(), 'enqae')
    w.quad([(ca + r, ct, .06), (cc - r, ct, .06), (cc - r, ct, -dp), (ca + r, ct, -dp)], (0, 1, 0), TP)
    for a, c, y in ((0, ca, cp), (cc, L, cp), (ca + r, cc - r, ct)): w.box(a, c, y - .1, y + .04, -.35, .07, TP, always=True)
    if not b.lod:
        for u in (14.1, 17.1): d = .26; w.poly([(u, 27.4 - d * 1.35), (u + d, 27.4), (u, 27.4 + d * 1.35), (u - d, 27.4)], .015, 'enqad')
        w.box(6.9, 9.3, 26.05, 26.8, 0, .05, 'enqag'); w.box(6.85, 9.35, 26.0, 26.05, 0, .07, SA)
    # under it the copper roof over the arcade, higher and hipped at the west end; cream beam with rounded brackets on round columns
    e, ye, yw = zc + .5, 25.0, 25.85; px = x0 + 7.2; ph = 26.5; skin(b, [(px, ye, e), (x1, ye, e), (x1, yw, zf), (px, yw, zf)], CU)
    skin(b, [(x0 - .35, ye, e + .15), (px, ye, e + .15), (px - 2.2, ph, zf), (x0 + 2.2, ph, zf)], CU); skin(b, [(x0 - .35, ye, e + .15), (x0 - .35, ye, zf), (x0 + 2.2, ph, zf)], CU, (-1, 1, 0)); skin(b, [(px, ye, e + .15), (px, ye, zf), (px - 2.2, ph, zf)], CU, (1, 1, 0))
    f = b.side(x0 - .35, zf, x1, e, 's'); f.box(0, f.L, ye - .16, ye + .02, -.05, .05, 'enqae', always=True); w.quad([(2.2, cp, -.02), (5., cp, -.02), (5., ph, -.02), (2.2, ph, -.02)], w.N(), W) if False else None
    b.top(rect(x0 - .3, zf, x1, e), ye - .16, CM, down=True); f = b.side(x0, zf, x1, zc + .2, 's'); N = 6; bay = L / N; yb = 24.2
    for k in range(N):
        a, c = bay * k, bay * (k + 1); h = .26; rr = .75
        if b.lod: f.face(a, c, yb, ye - .1, 0, CM); continue
        A = [(a + h + rr - rr * math.cos(t), yb - rr + rr * math.sin(t)) for t in [math.pi / 2 * i / 4 for i in range(5)]]; ring = [(a, yb - rr), (a + h, yb - rr)] + A[1:] + [(a + c - u, v) for u, v in A[::-1]] + [(c, yb - rr), (c, ye - .1), (a, ye - .1)]; f.poly(ccw_(ring), 0, CM); f.edge(ccw_([(a + h, yb - rr)] + A[1:] + [(a + c - u, v) for u, v in A[::-1]] + [(a + c - A[0][0], ye - .2), (a + h, ye - .2)]), -.4, 0, CM, True)
    for k in range(N + 1):
        x = min(max(x0 + bay * k, x0 + .27), x1 - .27)
        if b.lod: b.bar((x, low, zc), (x, yb, zc), .24, CM, 4); continue
        b.lathe(x, zc, [(.3, low + .1), (.3, g + .2), (.23, g + .26), (.23, 23.1), (.3, 23.3), (.36, 23.62)], CM, 9); b.box(x, 23.6, zc, .62, .12, .5, CM, bottom=True)
    v = b.side(x0, zf, x1, zc, 'w'); v.face(0, v.L, yb, ye - .1, 0, CM); b.extrude(rect(x0, zf, x1, zc + .5), low, g + .05, 'enconcp', 'enconcp')
    # shop glass behind the columns, piers between
    w = b.side(*q, 's'); w.face(0, L, low, 25.2, 0, CM)
    for k in range(N): a, c = bay * k + .45, bay * (k + 1) - .45; pane3(w, a, c, g + (.1 if k % 2 else .55), 23.6, .02, 3, (.78,), KF, .07, .08, lit=.55, glass=(.18, .20, .21))
    if not b.lod: [fence(b, (x0 + bay * (k + 1) - .3, zc + .1), (x0 + bay * k + .3, zc + .1), g + .05, g + .95, KF, .22, .012, 9.) for k in range(N) if k != 3]
    [F(b.side(*q, d), W, low, 26.6) for d in 'new']; flat(b, rect(*q), R, 26.6, W); w.quad([(L, R, -.3), (0, R, -.3), (0, cp, -.3), (L, cp, -.3)], w.N(0, 0, -1), W); units(b, [(x, 120.5, 1.6, 1.6, 26.7) for x in (-654.5, -648.5, -640.5, -633.)], R, 'enqat')
# ---------------------------------------------------------------- 451 East 300 South (way/595951695), the brick box with the three white awnings (DvCjMCfwuxw 1634.6 to 1635.8 s, June 2022). Only the letters that could be read are written; east, north and the rear part: not seen.
en('qbb', '#61403a', .9, 'none', 3., course=.075, block=.22, joint=.01, js=.55, var=.2, alt=lin('#5a3a34'), grime=.3); en('qbm', '#c9c7c0', .5, 'metal', 2., grime=.2); en('qbr', '#7a2325', .55); en('qby', '#d3ab2c', .55); en('qbg', '#8d9c9c', .3, 'none', 3., course=.2, block=.2, joint=.02, js=.6); en('qbd', '#2a2422', .7); en('qbl', '#d8d5c9', .6)
def brick451(b):
    b.m = B = 'enqbb'; b.small = .3; WT, M = 'enqbl', 'enqbm'; q = (-677.8, 119.5, -668.3, 131.6); low, g, T = 18.0, 19.75, 26.4; gl = dict(glass=(.17, .19, .20), lit=.5, blinds=.2)
    w = b.side(*q, 's'); L = w.L; hs = [op(u, 23.3, 2.15, 1.7, B, 2, (), WF_, .12, .07, **gl) for u in (1.75, 4.75, 7.75)]; H = [op(2.85, g + .75, 1.75, 1.75, B, 1, (), KF, .14, .06, **{**gl, 'lit': .7}), op(8.0, g + .75, 2.0, 1.75, B, 1, (), KF, .14, .06, **{**gl, 'lit': .7})]; wall3(w, 0, L, low, T, hs + H, B)
    for h in hs:
        a, c = h.x - 1.2, h.x + 1.2; y0, y1, o = 24.75, 25.5, .85; w.quad([(a, y0, o), (c, y0, o), (c, y1, .04), (a, y1, .04)], w.N(0, .85, .75), M); w.box(a, c, y0 - .13, y0, o - .03, o, M, bottom=False, always=True)
        if not b.lod: w.quad([(a, y0, o - .01), (c, y0, o - .01), (c, y1 - .01, .03), (a, y1 - .01, .03)], w.N(0, -.85, -.75), M); [w.quad([(a, y1 - .75 * k / 6 - .035, .04 + .81 * k / 6 + .03), (c, y1 - .75 * k / 6 - .035, .04 + .81 * k / 6 + .03), (c, y1 - .75 * k / 6, .04 + .81 * k / 6 + .01), (a, y1 - .75 * k / 6, .04 + .81 * k / 6 + .01)], w.N(0, .2, 1), 'enrtub') for k in range(1, 6)]; w.box(h.x - 1.12, h.x + 1.12, h.y - .12, h.y, 0, .09, WT, bottom=False)
        for s, u in ((-1, a), (1, c)): b.tri([w.p(u, y0, .04), w.p(u, y0, o), w.p(u, y1, .04)], w.N(s, 0, 0), M)
    b.lod or ltr(w, 'BLUE', 1.75, 23.62, .95, -.1, .012, WT, None, 'Rockwell Condensed', 'bold', sx=1., tol=.03, fit=1.35)
    # long flat canopy, its ribs along the edge, hung on rods; the number above it
    w.box(-.35, L + .45, 22.42, 22.72, 0, 1.45, M, always=True); w.box(-.4, L + .5, 22.72, 22.8, 0, 1.5, 'enrtub', always=True)
    if not b.lod:
        [b.bar(w.p(u, 22.8, 1.35), w.p(u, 23.95 if False else 23.6, .03), .012, KF, 3) for u in (.25, 3.25, 6.25, 9.25)]; ftext(w, '451', 5.2, 22.86, .22, .012, WT, 'Arial', 'bold', .06)
        w.box(.25, 1.55, g, 22.3, 0, .05, 'enqbr'); door(w, .9, g + .08, 1, .95, 2.15, .05, 'enqbr', lit=.6); door(w, 4.95, g + .08, 1, 1.05, 2.2, .02, KF, lit=.7)
        w.box(5.7, 7.0, 21.95, 22.25, 0, .05, 'enqbd'); ftext(w, 'PANTHER HOUSE', 6.35, 22.03, .14, .06, WT, 'Georgia', 'bold', .06); w.box(5.95, 6.7, 20.75, 21.75, 0, .05, 'enqbd'); w.box(5.92, 6.73, 21.72, 21.77, 0, .06, 'enqby')
        ftext(w, "UTAH'S", 2.85, 21.35, .3, -.12, 'enqby', 'Arial Narrow', 'bold', .06); ftext(w, 'FINEST', 2.85, 20.97, .3, -.12, 'enqby', 'Arial Narrow', 'bold', .06)
        p = w.p(-.25, 21.75, .55); [b.radial(p[0], p[2], s * -.6, s * .8, .5).disc(.5, 21.75, .36, -.03, .03, 'enqby', 14) for s in (1, -1)]; b.bar(w.p(-.02, 22.05, .02), w.p(-.25, 22.1, .55), .02, KF, 3)
        [b.box(*w.p(u, g + .02, .75)[:3], .08, .42, .4, KF) for u in (7.3, 8.9)]; p = w.p(8.1, g + .45, .75); b.box(*p, 2.0, .06, .45, 'enhdk', bottom=True)
    # west side: brick, one small white window, a wide one near the street with a neon line, glass blocks and dark openings at the foot
    w = b.side(*q, 'w'); L = w.L; hs = [op(3.6, 23.75, .95, 1.1, B, 2, (), WF_, .1, .06, **gl), op(9.9, 23.7, 2.3, 1.25, B, 2, (), WF_, .1, .06, **gl), Hole(5.6, 20.25, 1.0, 1.4, 0, .06, None, B, back='enqbg'), Hole(2.9, g - .4, 1.3, 2.1, 0, .25, None, B, back='enqbd')]; wall3(w, 0, L, low, T, hs, B)
    b.lod or ftext(w, 'VINTAGE', 10.5, 24.5, .2, -.07, 'redglow', 'Arial Narrow', 'bold', .06)
    F(b.side(*q, 'e'), B, low, T); F(b.side(*q, 'n'), B, 25., T); b.top(rect(*q), 25.9, 'roof'); b.parapet(rect(*q), 25.9, .5, .25, B); b.lod or cope(b, rect(*q), T, 'enqbd', .03, .06, .28)
    q = (-679.1, 109.5, -668.3, 119.5); [F(b.side(*q, d), B, low, 26.4) for d in 'nesw']; hipr(b, (-679.3, 109.3, -668.1, 119.7), 26.5, (-674.2, 114.2, -673.2, 114.8), 27.9, 'roof', 'enqbd', .16); b.extrude(rect(-678., 107., -672.5, 109.5), low, 22.9, B, 'roof')
# ---------------------------------------------------------------- Classic Cleaners, 501 East 300 South (ways 462897280, 463198106, 462897281; DvCjMCfwuxw 1643 to 1647.8 s, June 2022). North and east walls: not seen.
en('qcr', '#6f352f', .85, 'plaster', 3., grime=.25); en('qcd', '#5b2b28', .88, 'plaster', 3., grime=.3); en('qcw', '#d5d2c8', .6, grime=.15); en('qcs', '#6f665c', .95, 'slate', 1.6, grime=.3); en('qcl', '#a62a2c', .5)
def cleaners(b):
    b.m = Rr = 'enqcr'; b.small = .3; W, D, SH, K = 'enqcw', 'enqcd', 'enqcs', KF; low, g, R, T = 19.9, 21.65, 26.2, 26.5; gl = dict(glass=(.26, .31, .32), lit=.65, blinds=.1, room=3)
    Q = [(-552.3, 117.2), (-543.1, 117.2), (-543.1, 125.8), (-539.1, 125.8), (-539.1, 132.), (-550.6, 132.), (-552.3, 130.3)]; b.top(Q, R, 'roof')
    def rows(w, bays, windows=True):
        """Red piers; between them two rows of white panels and under them the shop windows."""
        for k, (a, c) in enumerate(bays):
            for y0, y1 in ((25.42, 26.02), (24.55, 25.18)): w.box(a, c, y0, y1, 0, .035, W, sides=False)
    w = b.wall((-552.3, 130.3), (-552.3, 117.2)); L = w.L; B3 = [(.45, 4.2), (4.6, 8.65), (9.05, 12.85)]; hs = [op((a + c) / 2, 22.35, c - a - .1, 2.1, Rr, n, (), WF_, .14, .08, **gl) for (a, c), n in zip(B3, (3, 2, 2))]
    wall3(w, 0, L, low, T, hs, Rr); s = b.wall((-539.1, 132.), (-550.6, 132.)); hs = [op(2.3, 22.35, 3.5, 2.1, Rr, 2, (), WF_, .14, .08, **gl)]; wall3(s, 0, s.L, low, T, hs, Rr); ch = b.wall((-550.6, 132.), (-552.3, 130.3)); F(ch, Rr, low, T); c0 = ch.L / 2
    rows(w, B3); rows(s, [(.35, 4.25)])
    for v, u in ((w, (B3[2][0] + B3[2][1]) / 2), (s, 2.3)): ltr(v, 'CLASSIC CLEANERS', u, 25.56, .32, .035, .012, 'enqcl', None, 'Arial', 'bold', tol=.035, fit=3.3)
    for v in (w, s, ch): v.box(-.05, v.L + .05, T - .2, T + .03, -.3, .1, W, always=True); b.lod or v.face(0, v.L, low, g + .35, .012, 'enqbd') if v is not ch else None
    # black and white cloth over the two northern windows, scalloped at the foot
    for a, c in B3[:2]:
        o, y0, y1 = .8, 24.12, 24.55; n = 14
        if b.lod: w.quad([(a, y0, o), (c, y0, o), (c, y1, .04), (a, y1, .04)], w.N(0, .85, .5), 'enqbd'); continue
        for k in range(n):
            u, v = a + (c - a) * k / n, a + (c - a) * (k + 1) / n; m = K if k % 2 else W; w.quad([(u, y0, o), (v, y0, o), (v, y1, .04), (u, y1, .04)], w.N(0, .85, .5), m); w.poly([(u, y0 - .2), (u + (v - u) * .25, y0 - .27), (u + (v - u) * .75, y0 - .27), (v, y0 - .2), (v, y0), (u, y0)], o, m)
        w.quad([(a, y0, o - .01), (c, y0, o - .01), (c, y1 - .01, .04), (a, y1 - .01, .04)], w.N(0, -.85, -.5), W); [b.tri([w.p(u, y0, .04), w.p(u, y0, o), w.p(u, y1, .04)], w.N(e, 0, 0), K) for u, e in ((a, -1), (c, 1))]
    # the cut corner: door under a flat white canopy, above it the hanging label
    x, _, z = ch.p(c0, 0, 0); b.extrude([(-552.9, 129.6), (-552.3, 129.6), (-552.3, 130.3), (-550.6, 132.), (-549.9, 132.), (-549.9, 132.6), (-551.2, 132.75), (-553.05, 130.9)], 24.35, 24.58, W, W); b.top([(-552.9, 129.6), (-552.3, 129.6), (-550.6, 132.), (-549.9, 132.6), (-551.2, 132.75), (-553.05, 130.9)], 24.35, W, down=True)
    if b.lod: ch.face(c0 - .6, c0 + .6, g, 24.2, .03, 'dark')
    else: ch.box(c0 - .85, c0 + .85, g + .1, 24.3, 0, .05, W); door(ch, c0, g + .1, 1, 1.0, 2.15, .05, WF_, lit=.75); [w.box(0, 0, 0, 0, 0, 0, W)] if False else None
    def lab(v, o): ltr(v, 'Classic', v.L / 2, 25.72, .4, o - .02, .014, 'enqcl', None, 'Brush Script MT', 'normal', tol=.025, fit=1.0); ftext(v, 'CLEANERS', v.L / 2, 25.42, .19, o - .004, 'enqcl', 'Arial', 'bold', .07)
    nx, nz = -.7071, .7071; p0 = (x + nx * .95 + nz * .63, z + nz * .95 - nx * .63); p1 = (x + nx * .95 - nz * .63, z + nz * .95 + nx * .63)
    for a, c in ((p0, p1), (p1, p0)):
        v = b.wall(a, c); M = v.L; S = [(0, 25.2), (M * .25, 25.13), (M * .5, 25.2), (M * .75, 25.13), (M, 25.2), (M, 26.3), (M * .75, 26.42), (M * .5, 26.34), (M * .25, 26.42), (0, 26.3)]
        if b.lod: v.poly(S, .06, W); continue
        v.poly(S, .06, 'enqcd'); v.edge(S, 0, .06, 'enqcd'); v.poly([(M / 2 + (u - M / 2) * .93, 25.78 + (y - 25.78) * .92) for u, y in S], .068, W); lab(v, .09)
    [b.bar((x + nx * .02, y, z + nz * .02), (x + nx * .93, y, z + nz * .93), .03, K, 3) for y in (25.4, 26.15)]
    if not b.lod: [swan(v, u, 26.42, SW, .5, .3, SW, .13) for v, us in ((w, (2.3, 6.6, 10., 12.)), (s, (1.4, 3.2))) for u in us]
    # behind the shop the high part: gable to 500 East in red boards with white battens, flared white edge boards; the ridge sags eastwards
    xw, z0, z1 = -543.1, 116.8, 125.8; w = b.side(xw, z0, -535.4, z1, 'w'); L = w.L; m = L / 2; ye, yt = 28.45, 31.55; hs = [op(m, 29.35, 1.0, 1.05, Rr, 2, (.5,), WF_, .08, .09, **gl), op(3.0, 27.15, .8, .85, Rr, 1, (), WF_, .08, .08, **gl), op(6.4, 27.15, .8, .85, Rr, 1, (), WF_, .08, .08, **gl)]; ring = [(0, low), (L, low), (L, ye), (m, yt), (0, ye)]
    if b.lod: w.poly(ring, 0, Rr); panes(w, hs)
    else:
        for h in hs: h.pane = like(G1(h.w, h.h, 1, 1, WH, fw=.012, **gl), h.w, h.h)
        pierced(w, ring, hs, Rr); frames(w, hs)
        for k in range(1, 16):
            u = L * k / 16; y1 = yt - abs(u - m) / m * (yt - ye) - .1; cut = [(h.y - .04, h.y + h.h + .04) for h in hs if abs(u - h.x) < h.w / 2 + .05]; y = 26.25
            for c0_, c1_ in cut: w.face(u - .055, u + .055, y, c0_, .014, W); y = c1_
            w.face(u - .055, u + .055, y, y1, .014, W)
    f0 = [(-.75, 27.95), (.15, 28.62), (m, yt + .16)]; f0 = f0 + [(L - u, v) for u, v in f0[-2::-1]]
    for (u, v), (u2, v2) in zip(f0, f0[1:]): w.quad([(u, v - .3, .3), (u2, v2 - .3, .3), (u2, v2, .3), (u, v, .3)], w.N(), W); skin(b, [w.p(u, v, .3), w.p(u2, v2, .3), w.p(u2, v2 - (.9 if abs(u2 - m) < .1 else -.0), -7.7), w.p(u, v - (.9 if abs(u - m) < .1 else -.0), -7.7)], SH, (0, 1, 0)); b.lod or skin(b, [w.p(u, v - .3, .3), w.p(u2, v2 - .3, .3), w.p(u2, v2 - .3, -.02), w.p(u, v - .3, -.02)], W, (0, -1, 0))
    s2 = b.side(xw, z0, -535.4, z1, 's'); F(s2, Rr, low, ye + .1); b.lod or sash(s2, [(.95, 27.0, .75, .95), (2.7, 27.0, .75, .95)], W, .07, 1, 2, WH); [F(b.side(xw, z0, -535.4, z1, d), Rr, low, ye + .1) for d in 'ne']
    v = b.side(xw, z0, -535.4, z1, 'e'); v.poly([(0, ye), (L, ye), (m, 30.7)], 0, Rr)
    # the Wax Loft: the wing whose gable looks to 300 South, darker red
    q = (-539.1, 119.8, -532.9, 132.); [F(b.side(*q, d), D, low, 28.7) for d in 'ew']; gabr(b, (-539.45, 121.3, -532.55, 132.35), 28.55, 30.35, 'z', SH, W, .2, '1'); w = b.side(*q, 's'); L = w.L; hs = [op(u, 25.55, .95, 1.15, D, 1, (.5,), WF_, .1, .07, **gl) for u in (1.5, L - 1.5)]; ring = [(0, low), (L, low), (L, 28.6), (L / 2, 30.2), (0, 28.6)]
    if b.lod: w.poly(ring, 0, D); return
    for h in hs: h.pane = like(G1(h.w, h.h, 1, 1, WH, fw=.012, **gl), h.w, h.h)
    pierced(w, ring, hs, D); frames(w, hs); [awning(w, h.x, 1.25, 27.05, K, .5, .55) for h in hs]; ltr(w, 'THE WAX LOFT', L / 2, 24.35, .42, 0, .012, W, None, 'Arial Narrow', 'bold', tol=.03, fit=4.2)
    fence(b, (-533.1, 133.3), (-539., 133.3), 21.95, 22.95, W, .17, .013, 2.9)
# ---------------------------------------------------------------- 511 East 300 South (way/595951566) and the terrace west of it (DvCjMCfwuxw 1649 to 1651 s, June 2022; cYQC9DKvuII 55.4 to 58 s, 2024, for the brown brick side and the tan sails). East and north walls: not seen.
en('qdc', '#bfb39f', .85, 'plaster', 3., grime=.25); en('qdb', '#4f3a32', .9, 'none', 3., course=.075, block=.22, joint=.012, js=.6, grime=.3); en('qdf', '#3d2e27', .88, 'wood', 2., grime=.35); en('qds', '#b59a76', .9); en('qdg', '#a5a6a2', .6)
def east511(b):
    b.m = C = 'enqdc'; b.small = .3; Bk, K = 'enqdb', KF; q = (-527., 117.7, -516.35, 129.7); low, g, T = 21., 22.85, 28.65; w = b.side(*q, 's'); L = w.L; m = 5.7; yo = 25.45; gl = dict(glass=(.15, .17, .18), lit=.5, blinds=.1)
    # east half: a smooth cream block over a deep dark opening; the white board with grey bars, 511 under it
    a, c, d = m + .35, L - .35, 2.4; w.face(m, L, yo, T, 0, C); w.face(m, a, low, yo, 0, C); w.face(c, L, low, yo, 0, C); w.quad([(a, yo, -d), (c, yo, -d), (c, yo, 0), (a, yo, 0)], (0, -1, 0), C, ao=.6); [w.quad([(u, low, -d), (u, low, 0), (u, yo, 0), (u, yo, -d)], w.N(e, 0, 0), C, ao=.7) for u, e in ((a, 1), (c, -1))]; w.face(a, c, low, yo, -d, 'enqbd'); w.box(a, c, low, g, -d, -.0, 'enconcp')
    u = (m + L) / 2 - .1; w.box(u - .85, u + .85, 26.75, 28.0, 0, .1, 'enqbd', always=True); w.face(u - .76, u + .76, 26.84, 27.91, .11, SW); b.lod or [w.box(u - .62, u + .62 - (.35 if k == 2 else 0), y, y + .1, .1, .12, 'enqdg', bottom=False) for k, y in enumerate((27.6, 27.33, 27.06))]; ltr(w, '511', u, 26.15, .36, 0, .03, 'enqbd', None, 'Arial', 'bold', tol=.05)
    # west half: set back between the brown brick side wall and the block, dark glass behind close dark posts, a cream band above
    yb = 27.6; e = 1.1; w.face(.3, m, yb, T, 0, C); w.box(0, .3, low, T, -e, 0, Bk, always=True); w.quad([(.3, yb, -e), (m, yb, -e), (m, yb, 0), (.3, yb, 0)], (0, -1, 0), 'enqbd', ao=.7); w.quad([(m, low, -e), (m, low, 0), (m, yb, 0), (m, yb, -e)], w.N(-1, 0, 0), C, ao=.8); pane3(w, .3, m, g, yb, -e, 6, (.38, .66), K, .08, .1, **gl); w.face(.3, m, low, g, -e, 'enqbd')
    if not b.lod: [w.box(v - .06, v + .06, g - .6, yb, -.22, -.1, K, bottom=False) for v in (.9, 1.7, 2.5, 3.3, 4.1, 4.9)]; w.box(m - .1, m + .1, yo, T + .5, -7., -.02, C); w.box(-.02, L + .02, T - .03, T + .05, -.2, .05, C)
    F(b.side(*q, 'w'), Bk, low, T); [F(b.side(*q, d_), C, low, T) for d_ in 'ne']; flat(b, rect(*q), 28.4, T, C); units(b, [(-517.8, 120.5, 1., 1.2, 29.2)], 28.4)
    # the terrace: dark board fence on the pavement, tan sails on posts between the trees
    f = b.wall((-527., 131.6), (-532.85, 131.6)); f.box(0, f.L, 20.6, 23.55, -.08, 0, 'enqdf', always=True); r = b.wall((-532.85, 131.52), (-527., 131.52)); r.face(0, r.L, 20.6, 23.55, 0, 'enqdf'); b.lod or [f.box(k * .195 - .008, k * .195 + .008, 22., 23.55, 0, .012, 'enqbd', bottom=False, sides=False) for k in range(1, 30)]
    for S in ([(-532.6, 25.3, 130.9), (-527.4, 26.1, 130.6), (-527.6, 25.0, 126.2), (-532.4, 25.9, 126.6)], [(-532.4, 26.2, 126.), (-527.5, 25.4, 126.4), (-530., 25.9, 121.4)]):
        n = (0, 1, 0); skin(b, S[:3], 'enqds'); len(S) > 3 and skin(b, [S[0], S[2], S[3]], 'enqds'); T_ = [(x, y - .02, z) for x, y, z in S]; skin(b, T_[:3], 'enqds', (0, -1, 0)); len(S) > 3 and skin(b, [T_[0], T_[2], T_[3]], 'enqds', (0, -1, 0))
        b.lod or [b.bar((x, 21.2, z), (x, y + .1, z), .045, K, 5) for x, y, z in S]
LANDMARKS += [
    L_('arcade_457e', '457 East 300 South', (-645., 121.), 20.1, arcade457, [(-661.5, 122, 19.9), (-645, 134, 20.0), (-632, 134, 20.2), (-645, 111, 20.6)], [595951379], [rect(-659.6, 113.4, -630.15, 131.9)]),
    L_('brick_451e', '451 East 300 South', (-673., 119.), 19.8, brick451, [(-680.5, 125, 19.5), (-673, 133.5, 19.7), (-666.5, 125, 19.9), (-673, 105, 20.1)], [595951695], [rect(-677.9, 119.5, -668.2, 131.7), rect(-679.2, 107., -668.2, 119.5)]),
    L_('classic_cleaners', 'Classic Cleaners', (-543., 124.5), 21.7, cleaners, [(-554.5, 124, 21.3), (-551, 134, 21.4), (-541, 134.3, 21.8), (-545, 115, 21.9)], [462897280, 463198106, 462897281], [cw([(-552.4, 117.1), (-543.1, 116.7), (-535.3, 116.7), (-532.8, 119.8), (-532.8, 132.1), (-550.6, 132.1), (-552.4, 130.3)])]),
    L_('east_511', '511 East 300 South', (-522., 124.), 22.8, east511, [(-530, 129, 22.3), (-522, 131.5, 22.6), (-522, 115.5, 23.0)], [595951566], [rect(-527., 117.7, -516.35, 129.7)]),
]
# ================================================================ The other houses round the corner of which a face has really been seen
def shell_(b, q, low, T, m, seen='', roof='roofwhite', R=None, t=.25):
    """The unseen walls of a box and its flat roof."""
    [F(b.side(*q, d), m, low, T) for d in 'nesw' if d not in seen]; flat(b, rect(*q), T - .35 if R is None else R, T, m, roof, t)
# ---------------------------------------------------------------- Peter Pan Apartments, 445 East 300 South (way/595951279). Street front after Commons "Peter Pan Apartments.JPG" (Stephaniet, 2013, CC BY-SA 3.0). The other sides: not seen.
en('rpb', '#4f3a37', .92, 'none', 3., course=.075, block=.22, joint=.012, js=.75, var=.75, alt=lin('#3e3336'), grime=.3); en('rpo', '#7d7152', .9, 'plaster', 3., grime=.3); en('rpc', '#a89c74', .6); en('rpt', '#7b4637', .88, grime=.35); en('rpw', '#cfcabd', .85); en('rpg', '#23694a', .55); en('rpd', '#4a3226', .7, 'wood', 2.); en('rpr', '#7d4638', .85, 'none', 3., course=.16, block=.3, joint=.01, js=.6); en('rpk', '#4a3633', .92, 'none', 3., course=.075, block=.11, joint=.012, js=.75, grime=.3)
def tiles_(b, w, a, c, y, out, h):
    """A short roof of red clay tiles against the wall, its round tiles ending over the edge."""
    w.quad([(a, y, out), (c, y, out), (c, y + h, .02), (a, y + h, .02)], w.N(0, out, h), 'enrpt'); w.face(a, c, y - .1, y, out, 'enrpt')
    if b.lod: return
    w.quad([(a, y - .1, 0), (c, y - .1, 0), (c, y - .1, out), (a, y - .1, out)], (0, -1, 0), 'enrpk', ao=.6); n = max(2, round((c - a) / .24)); s = (c - a) / n
    for k in range(n): u = a + s * (k + .5); v = s * .33; w.quad([(u - v, y + .01, out + .02), (u, y + .09, out + .02), (u, y + h + .09, .02), (u - v, y + h + .01, .02)], w.N(-.7, out, h), 'enrpt'); w.quad([(u, y + .09, out + .02), (u + v, y + .01, out + .02), (u + v, y + h + .01, .02), (u, y + h + .09, .02)], w.N(.7, out, h), 'enrpt'); w.tri_ if False else None; w.poly([(u - v, y), (u + v, y), (u, y + .1)], out + .02, 'enrpt')
def peterpan(b):
    b.m = B = 'enrpb'; b.small = .3; P, C, WC, RK = 'enrpo', 'enrpc', 'enrpw', 'enrpk'; q = (-696.1, 95.6, -683., 126.3); low, g, yb, T = 18., 19.65, 21.2, 30.95; FC.setdefault(C, (.40, .34, .20)); gl = dict(glass=(.36, .40, .38), lit=.4, blinds=.6)
    w = b.side(*q, 's'); L = w.L; k_ = L / 13.; U = [u * k_ for u in (1.3, 2.9, 4.5, 8.5, 10.1, 11.7)]; m = L / 2; S = lambda u, y, a, h, px, ys: op(u, y, a, h, B, px, ys, C, .1, .05, None, **gl)
    if b.lod: win_ = [S(u, y, .82, 1.4, 1, (.5,)) for u in U for y in (22.1, 25.05, 28.0)]
    else: win_ = [hw(u, y, .82, 1.4, B, 3, 4, (.40, .34, .20), 0, None, .1, **gl) for u in U for y in (22.1, 25.05, 28.0)]
    mid = [op(m, 26.5, 1.42, 2.75, B, 3, (.58,), C, .14, .06, None, 1, **gl), op(m, 23.95, 1.42, 1.5, B, 3, (.55,), C, .14, .06, None, **gl)]; dr = Hole(m, 20.35, 1.62, 2.95, 1, .3, None, B, None, None, 'enrpd', 10)
    base = [hw(u, 20.1, .95, .85, P, 3, 2, (.40, .34, .20), 0, None, .22, **gl) for u in U]
    if b.lod: F(w, B, low, T); w.face(0, L, low, yb, .02, P); panes(w, win_ + mid); w.face(m - .8, m + .8, 20.35, 23., .04, 'enrpd')
    else: wall3(w, 0, L, yb, T, win_ + mid + [Hole(m, yb, 1.62, 2.1, 1, .3, None, B, None, None, 'enrpd', 10)], B); wall(w, 0, L, low, yb, base + [Hole(m, low, 1.62, yb - low, 0, .3, None, P, None, None, 'enrpd')], P); w.box(-.03, L + .03, yb - .05, yb + .02, 0, .04, P, sides=False)
    # flat piers; the outer ones and the pair beside the middle go up past the roof edge and carry white caps
    for a, c in ((0, .78), (m - 1.62, m - 1.12), (m + 1.12, m + 1.62), (L - .78, L)): w.box(a, c, yb, 31.35, -.3, .12, B, always=True); w.box(a - .05, c + .05, 31.35, 31.45, -.35, .17, WC, always=True)
    if not b.lod:
        [w.box(u - .27, u + .27, yb, 29.45, 0, .1, B, sides=True) for u in (2.1 * k_, 3.7 * k_, 9.3 * k_, 10.9 * k_)]
        for u in U:
            [w.box(u - .47, u + .47, y - .1, y, 0, .07, RK, bottom=False) for y in (22.1, 25.05, 28.0)]; [w.face(u - .47, u + .47, y + 1.4, y + 1.56, .014, RK) for y in (22.1, 25.05)]
            A = [(math.cos(math.pi * i / 6), math.sin(math.pi * i / 6)) for i in range(7)]; w.band([(u + .42 * p, 29.44 + .36 * s) for p, s in A], [(u + .64 * p, 29.44 + .55 * s) for p, s in A], .045, RK, closed=False); w.face(u - .05, u + .05, 29.72, 30.08, .06, WC); [w.box(u + e * .66 - .15, u + e * .66 + .15, 29.36, 29.46, 0, .12, WC, bottom=False) for e in (-1, 1)]
        A = [(math.cos(math.pi * i / 8), math.sin(math.pi * i / 8)) for i in range(9)]; w.band([(m + .71 * p, 28.54 + .71 * s) for p, s in A], [(m + 1.02 * p, 28.54 + 1.02 * s) for p, s in A], .045, RK, closed=False); w.face(m - .06, m + .06, 29.3, 29.68, .06, WC); [w.box(m + e * .98 - .14, m + e * .98 + .14, 28.42, 28.52, 0, .1, WC, bottom=False) for e in (-1, 1)]
        A = [(m + .81 * p, 22.49 + .81 * s) for p, s in A]; w.band(A, [(m + (p - m) * 1.3, 22.49 + (v - 22.49) * 1.3) for p, v in A], .03, RK, closed=False)
        door(w, m, 20.38, 2, .78, 2.1, -.28, 'enrpd', lit=.6); w.poly(ccw_([(m + .76 * math.cos(math.pi * i / 8), 22.52 + .72 * math.sin(math.pi * i / 8)) for i in range(9)]), -.26, 'dark'); ftext(w, 'Peter Pan', m, 22.78, .16, -.25, C, 'Old English Text MT', 'normal', .05); ftext(w, '445', m, 22.58, .15, -.25, C, 'Old English Text MT', 'normal', .05)
        [b.box(*w.p(m + e * 1.2, 22., .14), .14, .42, .14, KF) for e in (-1, 1)]; [w.prism(m + e * 1.33, .12, [(0, 22.95), (.1, 22.95), (.6, 23.5), (0, 23.5)], 'enrpd') for e in (-1, 1)]
    for a, c in ((.8, m - 1.64), (m - 1.1, m + 1.1), (m + 1.64, L - .8)): tiles_(b, w, a, c, 30.55, .42, .4)
    tiles_(b, w, m - 1.5, m + 1.5, 23.55, .85, .42)
    # the green board with its small sunburst
    w.poly(rnd(m - 1.05, m + 1.05, 25.1, 25.46, .1, 2), .16, 'enrpg'); w.edge(rnd(m - 1.05, m + 1.05, 25.1, 25.46, .1, 2), 0, .16, 'enrpg'); ltr(w, 'PETER PAN', m, 25.18, .2, .16, .012, 'enrpw', None, 'Broadway', 'normal', tol=.04, fit=1.75)
    if not b.lod: [w.poly(ccw_([(m + .1 * math.cos(t - .12), 25.46 + .08 * math.sin(t)), (m + .1 * math.cos(t + .12), 25.46 + .08 * math.sin(t)), (m + .32 * math.cos(t + .07), 25.46 + .2 * math.sin(t)), (m + .32 * math.cos(t - .07), 25.46 + .2 * math.sin(t))]), .1, C) for t in [math.pi * (i + .5) / 7 for i in range(7)]]
    stairs(w, m - 1.35, m + 1.35, g, 20.36, 0, 1.7, 'enrpr', 4)
    if not b.lod:
        for e in (-1, 1): p0, p1, p2 = w.p(m + e * 1.28, 0, .2), w.p(m + e * 1.28, 0, .9), w.p(m + e * .95, 0, 3.2); [b.bar((p[0], y - .05, p[2]), (r[0], z, r[2]), .02, KF, 4) for p, y, r, z in ((p0, 21.35, p1, 21.3), (p1, 21.35, p2, 20.75))]; [b.bar((p0[0] + (p1[0] - p0[0]) * t, 20.4, p0[2] + (p1[2] - p0[2]) * t), (p0[0] + (p1[0] - p0[0]) * t, 21.3, p0[2] + (p1[2] - p0[2]) * t), .012, KF, 3) for t in (0, .33, .66, 1)]; [b.bar((p1[0] + (p2[0] - p1[0]) * t, 20.42 - .5 * t, p1[2] + (p2[2] - p1[2]) * t), (p1[0] + (p2[0] - p1[0]) * t, 21.3 - .58 * t, p1[2] + (p2[2] - p1[2]) * t), .012, KF, 3) for t in (.12, .25, .38, .5, .62, .75, .88, 1)]
    for d in 'new': v = b.side(*q, d); v.face(0, v.L, low, yb, 0, P); v.face(0, v.L, yb, T, 0, B)
    flat(b, rect(*q), 30.35, T, B, 'roof')
# ---------------------------------------------------------------- Ivanhoe Apartments, 417 East 300 South (ways 595951871, 595952103 and the wing behind the court). Commons "Ivanhoe Apartments.JPG" (Stephaniet, 2013, CC BY-SA 3.0): both street ends, the court walls, the end of the court. Outer sides and rear: not seen.
en('ryb', '#9a8963', .9, 'none', 3., course=.075, block=.22, joint=.012, js=.6, var=.25, alt=lin('#8f7e59'), grime=.3); en('ryr', '#93825d', .9, 'none', 3., course=.32, block=30., joint=.035, js=.85, grime=.3); en('ryw', '#c6c0ae', .75, grime=.3); en('rys', '#735247', .93, 'stone', 1.6, course=.5, block=.95, joint=.025, js=.7, grime=.35); en('ryt', '#7d574c', .88, 'concrete', 3., grime=.3)
def ivanhoe(b):
    b.m = B = 'enryb'; b.small = .35; RU_, W, S = 'enryr', 'enryw', 'enrys'; low, g, yb, T = 16.8, 18.5, 19.95, 30.6; cy = 28.75; gl = dict(glass=(.34, .37, .37), lit=.4, blinds=.5); X0, X1, zr, zf = -766.7, -739.4, 97., 128.6; c0, c1, zc = -757.3, -749.5, 106.4; YS = ((20.55, 1.7), (23.65, 1.65), (26.75, 1.6))
    def dress(w, us, a=.95, rust=True):
        """One wall in its courses: red sandstone foot, grooved ground floor, white bands at the sills and heads, frieze, modillions, parapet."""
        L = w.L; hs = [hw(u, y, a, h, RU_ if k == 0 else B, 1, 2, WH, 0, None, .12, **gl) for u in us for k, (y, h) in enumerate(YS)]
        w.face(0, L, low, yb, .06 if not b.lod else .0, S); w.box(0, L, yb - .02, yb + .16, 0, .1, 'enryt', sides=False)
        if b.lod: w.face(0, L, yb, T, 0, B); panes(w, hs)
        else: wall(w, 0, L, yb, 23.1, [h for h in hs if h.y < 23], RU_); wall(w, 0, L, 23.1, T, [h for h in hs if h.y > 23], B)
        for y, t, o in ((20.4, .15, .06), (22.25, .45, .02), (23.5, .15, .06), (25.3, .42, .02)) if not b.lod else ((22.25, .45, .03),): w.box(0, L, y, y + t, 0, o, W, sides=False) if o > .02 and not b.lod else w.face(0, L, y, y + t, o, W)
        w.box(0, L, cy + .16, cy + .38, 0, .55, W, sides=False, always=True)
        if not b.lod: w.face(0, L, 28.45, cy, .03, W); w.box(0, L, cy, cy + .16, 0, .3, W, sides=False); w.box(0, L, T - .1, T + .04, -.25, .07, W, sides=False); n = max(1, round(L / .78)); [w.box(L * (k + .5) / n - .08, L * (k + .5) / n + .08, cy + .02, cy + .16, .3, .5, W) for k in range(n)]
    # the street ends: wall, a bay with three bent faces, wall; mirrored about the court
    for s, xo, xi in ((1, X1, c1), (-1, X0, c0)):
        P = [(0, 0), (.95, 0), (2.5, .85), (4.8, .85), (6.4, 0), (abs(xo - xi), 0)]; pts = [(xi + s * u, zf + o) for u, o in P]
        for (p, r), us in zip(zip(pts, pts[1:]), ((), (.5,), (.5,), (.5,), (.52,))): w = b.wall(r, p) if s > 0 else b.wall(p, r); dress(w, [w.L * u for u in us], .95 if w.L < 3 else 1.05)
        w = b.wall((xi, zf), (xi, zc)) if s > 0 else b.wall((xi, zc), (xi, zf)); L = w.L; pos = [2.2, 5.2, 8.2, 11.0]; dress(w, [u if s < 0 else u for u in ([L - x for x in pos] + [2.2] if s < 0 else pos + [L - 2.2])], .85)
        # a porch with columns towards the back of the court, balconies with black rails above it
        u0 = (L - 15.2 if s < 0 else 15.2); a, c = u0 - 1.5, u0 + 1.5; w.box(a, c, low, yb, 0, 1.3, S, always=True); w.box(a - .1, c + .1, 22.95, 23.45, 0, 1.45, W, always=True); w.box(a, c, 26.45, 26.6, 0, 1.1, W, always=True); w.face(u0 - .55, u0 + .55, yb, 22.4, .05, KF)
        for y in (23.45, 26.6): w.face(u0 - .45, u0 + .45, y, y + 2.15, .04, KF)
        if not b.lod:
            for u in (a + .2, a + .62, c - .62, c - .2): p = w.p(u, 0, 1.1); b.lathe(p[0], p[2], [(.19, yb), (.19, yb + .12), (.14, yb + .18), (.115, 22.75), (.19, 22.95)], W, 8)
            for y, o in ((23.45, 1.4), (26.6, 1.05)): p, r = w.p(a, 0, o), w.p(c, 0, o); fence(b, (p[0], p[2]), (r[0], r[2]), y + .03, y + .95, KF, .2, .012, 9.); [fence(b, (w.p(u, 0, .03)[0], w.p(u, 0, .03)[2]), (w.p(u, 0, o)[0], w.p(u, 0, o)[2]), y + .03, y + .95, KF, .2, .012, 9.) for u in (a, c)]
    w = b.side(c0, zr, c1, zc, 's'); L = w.L; dress(w, (1.35, L - 1.35), .95); m = L / 2; w.box(m - 1.9, m + 1.9, low, yb, 0, 1.4, 'enryt', always=True); w.box(m - 2., m + 2., 22.75, 23.3, 0, 1.55, W, always=True); w.box(m - 2., m + 2., 26.4, 26.55, 0, 1.2, W, always=True)
    for y in (yb, 23.3, 26.55): w.face(m - .45, m + .45, y, y + 2.1, .05, KF)
    if not b.lod:
        for u in (m - 1.7, m - 1.25, m + 1.25, m + 1.7): p = w.p(u, 0, 1.2); b.lathe(p[0], p[2], [(.18, yb), (.18, yb + .12), (.13, yb + .18), (.11, 22.55), (.18, 22.75)], W, 8)
        for y, o in ((23.3, 1.5), (26.55, 1.15)): p, r = w.p(m - 1.95, 0, o), w.p(m + 1.95, 0, o); fence(b, (p[0], p[2]), (r[0], r[2]), y + .03, y + .95, KF, .2, .012, 9.)
        fence(b, (c1, zf - .3), (-752.2, zf - .3), g + .05, g + 1.5, KF, .15, .013, 2.); fence(b, (-754.6, zf - .3), (c0, zf - .3), g + .05, g + 1.5, KF, .15, .013, 2.)
        v = b.side(-754.4, zf - 2., -752.4, zf + 1.2, 's'); stairs(v, 0, 2., 17.75, 18.55, 0, 1.6, 'enryt', 5); [v.box(u - .12, u + .12, 16.8, 18.65, 0, 1.75, 'enryt') for u in (-.12, 2.12)]
    O = cw([(X0, zr), (X1, zr), (X1, zf), (X1 - 3.5 + .02, zf), (X1 - 5.1, zf + .85), (c1 + 2.5, zf + .85), (c1 + .95, zf), (c1, zf), (c1, zc), (c0, zc), (c0, zf), (c0 - .95, zf), (c0 - 2.5, zf + .85), (c0 - 4.8, zf + .85), (c0 - 6.4, zf), (X0, zf)]); b.top(O, 30., 'roofwhite')
    [(w.face(0, w.L, low, yb, 0, S), w.face(0, w.L, yb, T, 0, B)) for w in (b.side(X0, zr, X1, zf, d) for d in 'new')]
    b.lod or [w.quad([(w.L, 30., -.25), (0, 30., -.25), (0, T, -.25), (w.L, T, -.25)], w.N(0, 0, -1), B) for w in b.walls(O)]
# ---------------------------------------------------------------- 454 East 300 South, Stanza (way/595951209; DvCjMCfwuxw 1635 to 1638 s, June 2022, from the north-west). East and south sides: not seen; the flags of June are left out.
en('rza', '#8b8479', .85, 'none', 3., course=.62, block=60., joint=.31, js=.45, grime=.25); en('rzb', '#6c645b', .88, 'none', 3., course=.2, block=.4, joint=.012, js=.6, grime=.3); en('rzc', '#33272a', .5, 'metal', 2.)
def stanza(b):
    b.m = B = 'enrza'; b.small = .3; C, K = 'enrzc', KF; q = (-667.2, 172., -654.6, 211.5); low, g, TE, TW = 17.6, 19.6, 27.3, 26.3; w = b.side(*q, 'n'); L = w.L; a, c = 2.3, 7.9; d = 1.9; gl = dict(glass=(.24, .28, .30), lit=.55, blinds=.05)
    w.face(0, a, low, TE, 0, B); w.face(c, L, low, TW, 0, B); [w.quad([(u, low, -d), (u, low, 0), (u, 25.9, 0), (u, 25.9, -d)], w.N(e, 0, 0), B) for u, e in ((a, 1), (c, -1))]
    pane3(w, a, c, g, 22.7, -d, 5, (.75,), K, .07, .08, **gl); pane3(w, a, c, 23.3, 25.95, -d, 6, (.35,), K, .07, .08, **gl); w.face(a, c, low, g, -d, C); w.face(a, c, 22.7, 23.3, -d, C)
    # two dark bands that swing out in a curve: the roof edge and the balcony with the name
    n = 8 if not b.lod else 2; A = [(a + (c - a) * k / n, .25 + .75 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for y0, y1, h in ((25.85, 26.95, 0.), (22.55, 23.35, .0)):
        P = [w.p(u, 0, o) for u, o in A]
        for (u0, o0), (u1, o1) in zip(A, A[1:]): nn = w.N(-(o1 - o0), 0, u1 - u0); w.quad([(u0, y0, o0), (u1, y0, o1), (u1, y1, o1), (u0, y1, o0)], nn, C)
        R = [(p[0], p[2]) for p in P] + [(w.p(c, 0, -d)[0], w.p(c, 0, -d)[2]), (w.p(a, 0, -d)[0], w.p(a, 0, -d)[2])]; b.top(R, y1, C); b.top(R, y0, C, down=True)
    if not b.lod:
        ltr(w, 'STANZA', (a + c) / 2 + .1, 22.72, .46, .98, .05, SW, None, 'Bodoni MT', 'bold', tol=.03, fit=2.6); w.box(.35, 1.75, 21.0, 21.65, 0, .06, 'enqbd'); ltr(w, 'STANZA', 1.05, 21.18, .28, .06, .012, SW, None, 'Bodoni MT', 'bold', tol=.03, fit=1.15); door(w, 5.1, g + .05, 2, .95, 2.3, -d + .06, K)
        for (u0, o0), (u1, o1) in zip(A, A[1:]): b.bar(w.p(u0, 24.25, o0 - .08), w.p(u1, 24.25, o1 - .08), .025, K, 3); b.bar(w.p(u0, 23.35, o0 - .08), w.p(u0, 24.25, o0 - .08), .018, K, 3)
    w.box(c - .02, L + .04, TW, TW + .12, -.4, .08, C, always=True); w.box(-.04, a + .02, TE, TE + .12, -.4, .08, C, always=True)
    v = b.side(*q, 'w'); v.face(0, 2.6, low, TW, 0, B); v.face(2.6, v.L, low, 25.6, .0, 'enrzb'); [F(b.side(*q, d_), 'enrzb', low, y) for d_, y in (('e', 27.2), ('s', 25.6))]; b.quad([(q[0], 25.2, q[1]), (q[2], 27.2, q[1]), (q[2], 27.2, q[3]), (q[0], 25.2, q[3])], (-.1, 1, 0), 'roofwhite'); v.box(0, v.L, 25.5, 25.72, -.3, .04, C, sides=False)
    s = b.side(*q, 's'); s.poly([(0, 25.6), (s.L, 25.6), (s.L, 27.2)], 0, 'enrzb')
# ---------------------------------------------------------------- 259 South 500 East, IHC Child Development Center (way/595951939; EOt4CAUXcg0 94 to 96 s, July 2020; DvCjMCfwuxw 1642.8 to 1643.6 s, June 2022): the long west front. The name on the blue board could not be read. Other sides: not seen.
en('ria', '#5e433b', .9, 'none', 3., course=.075, block=.22, joint=.01, js=.5, var=.15, alt=lin('#573d35'), grime=.3); en('rit', '#97896d', .8); en('rib', '#2c5a94', .5); en('ric', '#8a837a', .6)
def ihc(b):
    b.m = B = 'enria'; b.small = .3; q = (-530.4, 72.2, -514.8, 105.); low, g, T = 20.6, 22.7, 30.6; gl = dict(glass=(.20, .23, .24), lit=.35, blinds=.3); E = 'enric'
    w = b.side(q[0], q[1], q[2], 117.6, 'w'); L = w.L; up = [op(u, 27.55, 2.2, 1.25, B, 2, (), KF, .12, .06, None, back=None, **gl) if False else Hole(u, 27.55, 2.2, 1.25, 0, .1, None, B, back='enrit') for u in (10.6, 16.4, 25.4, 31., 35.5, 39.8)] + [op(2.5, 27.55, 1.6, 1.25, B, 2, (), KF, .1, .06, **gl)]
    lo = [op(6.2, 23.6, 2.0, 1.3, B, 2, (), KF, .1, .06, **gl), op(14.2, 23.6, 2.0, 1.3, B, 2, (), KF, .1, .06, **gl)]; rec = (44., 45.4)
    if b.lod: F(w, B, low, T); [w.face(h.x - h.w / 2, h.x + h.w / 2, h.y, h.y + h.h, .03, 'enrit') for h in up[:-1]]; panes(w, up[-1:] + lo)
    else: wall3(w, 0, L, low, T, up + lo, B); [w.box(h.x - .04, h.x + .04, h.y, h.y + h.h, -.1, -.04, E, bottom=False) for h in up[:-1]]; [w.box(h.x - 1.15, h.x + 1.15, h.y - .1, h.y, 0, .05, B, bottom=False) for h in up]
    w.box(-.05, L + .05, T - .02, T + .1, -.3, .06, E, always=True)
    for u, a, m in ((2.5, 1.0, SA), (11.4, 1.0, SW)): w.box(u - a / 2 - .06, u + a / 2 + .06, g - .2, g + 2.2, 0, .04, m, always=True); b.lod or w.face(u - a / 2, u + a / 2, g, g + 2.12, .05, m)
    w.face(24.2, 26.6, g - .2, 25.3, .03, KF); b.lod or door(w, 25.4, g + .02, 2, .95, 2.15, .04, KF); x = q[0]; zc = q[1] + 25.4
    barrel_z(b, w, 25.4, 1.45, 25.2, .85, 1.5, 'enqbd'); w.box(30., 31.5, 25.1, 26.2, 0, .1, 'enrib', always=True); b.lod or [w.box(30.2, 31.3 - .25 * k, 25.75 - .22 * k, 25.83 - .22 * k, .1, .11, SW, bottom=False) for k in range(3)]
    F(b.side(q[0], q[1], q[2], 117.6, 'n'), B, low, T); F(b.side(*q, 'e'), B, low, T); v = b.side(*q, 's'); v.face(4.9, v.L, low, T, 0, B); r = (q[0], 105., -525.5, 117.6); [F(b.side(*r, d), B, low, T) for d in 'es']
    O = cw([(q[0], q[1]), (q[2], q[1]), (q[2], 105.), (-525.5, 105.), (-525.5, 117.6), (q[0], 117.6)]); flat(b, O, 30.3, T, B); rtu(b, [(-523.5, 84.5, 2.2, 3.2, 31.3), (-524.5, 94.5, 2.6, 4.6, 32.4), (-521., 100., 2.6, 3., 31.4)], 30.3)
def barrel_z(b, w, u, half, y, rise, out, m, n=7):
    """A half-round awning in front of a wall."""
    n = n if not b.lod else 3; A = [(u - half * math.cos(math.pi * k / n), y + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for (u0, v0), (u1, v1) in zip(A, A[1:]):
        nn = w.N(-(v1 - v0), u1 - u0, 0); w.quad([(u0, v0, 0), (u0, v0, out), (u1, v1, out), (u1, v1, 0)], nn, m); b.lod or w.quad([(u0, v0 - .01, 0), (u0, v0 - .01, out), (u1, v1 - .01, out), (u1, v1 - .01, 0)], tuple(-c for c in nn), m)
    w.poly(ccw_(A), out, m); w.box(u - half, u + half, y - .22, y, 0, out, m, top=0, bottom=False)
# ---------------------------------------------------------------- The low block of the Urban Lounge, 235 to 249 South 500 East (ways 595951484, 595951291, 595951827; EOt4CAUXcg0 94 to 95.5 s, July 2020, from a balcony in the south-west). North, east and south walls: not seen.
en('ruw', '#cfcdc6', .8, 'plaster', 3., grime=.3); en('ruk', '#262322', .8, 'plaster', 3., grime=.2); en('ruo', '#8a5a30', .75, 'wood', 2.); en('rug', '#b08a42', .55); en('rur', '#c8c7c2', .6)
def urban(b):
    b.m = W = 'enruw'; b.small = .3; K, O, G_ = 'enruk', 'enruo', 'enrug'; q = (-552.6, 35.5, -520.4, 67.7); low, g, T = 20.4, 22.55, 26.75; gl = dict(glass=(.36, .40, .40), lit=.6, blinds=.05)
    w = b.side(*q, 'w'); L = w.L; a0, a1, a2 = 3.1, 8.7, 10.; w.face(0, a0, low, T, 0, W); w.face(a1, a2, low, T, 0, W); w.face(a2, L, low, T, -.05, K); b.lod or w.disc(1.6, 24.5, .33, 0, .05, K, 14)
    if not b.lod: w.disc(1.6, 24.5, .22, .05, .06, SW, 12)
    # the wood-brown shop front between white piers
    w.face(a0, a1, 25.3, T, -.12, O); w.face(a0, a1, low, 23.2, -.12, O); pane3(w, a0 + 1.25, a1, 23.2, 25.3, -.12, 2, (), 'enruo', .1, .1, **gl); w.face(a0, a0 + 1.25, 23.2, 25.3, -.12, O); b.lod or door(w, a0 + .65, g + .05, 1, .95, 2.2, -.1, 'enruo'); [w.quad([(u, low, -.12), (u, low, 0), (u, T, 0), (u, T, -.12)], w.N(e, 0, 0), W) for u, e in ((a0, 1), (a1, -1))]
    # the black front with the gold letters, a double door without glass, a small shuttered window; at the south end glass in a white frame
    if not b.lod:
        w.box(10.9, 12.0, 23.7, 24.4, -.05, .02, 'enrtud'); [w.box(u, u + .03, g + .05, 24.95, -.05, -.03, 'enqbl', bottom=False) for u in (13.0, 14.0, 15.0)]; [w.box(u - .02, u + .02, 23.6, 23.8, -.05, .03, HN) for u in (13.88, 14.12)]
        ftext(w, 'the', 17.45, 25.72, .3, -.04, G_, 'Arial', 'bold', .05)
    ltr(w, 'URBAN', 18.4, 24.98, .66, -.05, .02, G_, None, 'Impact', 'normal', sx=1.12, tol=.04); ltr(w, 'LOUNGE', 18.65, 24.18, .66, -.05, .02, G_, None, 'Impact', 'normal', sx=1.12, tol=.04)
    pane3(w, 28.9, 31.3, g + .15, 25.5, -.03, 2, (.75,), WF_, .1, .1, **gl); b.lod or [w.face(27.4, 28.1, 23.3, 24.2, -.03, 'enqby'), w.box(29.3, 30.9, 25.62, 25.92, -.05, .0, SW)]
    n = b.side(*q, 'n'); F(n, W, low, T); [F(b.side(*q, d), m, low, T) for d, m in (('e', W), ('s', K))]; O_ = grow(rect(*q), .25); b.top(rect(*q), T - .0, 'roofwhite'); [v.box(0, v.L, T - .12, T + .1, -.4, 0, 'enrur', always=True) for v in b.walls(O_)]; b.top(O_, T - .12, 'enrur', down=True)
    e = (q[2], 35.5, -515.2, 49.); [F(b.side(*e, d), W, low, 26.3) for d in 'nes']; b.top(rect(*e), 26.3, 'roofwhite'); rtu(b, [(-537.3, 39.5, 3., 2., 28.2), (-526.2, 39.8, 2.2, 2.6, 27.9), (-545., 48., 1.8, 2.2, 28.), (-530., 48.5, 1.8, 2., 27.9), (-544.5, 58.3, 1.6, 2., 27.8)], T); b.extrude(rect(-541.5, 41.5, -538.6, 44.2), T, T + .5, 'enqac', None); b.frustum(rect(-541.5, 41.5, -538.6, 44.2), T + .5, rect(-540.2, 41.8, -539.9, 43.9), T + 1.3, 'enqac', 'enqac')
LANDMARKS += [
    L_('peter_pan', 'Peter Pan Apartments', (-689.5, 111.), 19.6, peterpan, [(-689.5, 129, 19.4), (-698, 111, 19.3), (-681, 111, 19.8), (-689.5, 93, 19.6)], [595951279], [rect(-696.1, 95.6, -683., 126.3)]),
    L_('ivanhoe', 'Ivanhoe Apartments', (-753., 113.), 18.6, ivanhoe, [(-769, 118, 18.2), (-753.4, 120, 18.6), (-762, 132, 18.4), (-744, 132, 18.5), (-753, 95, 19.7)], [595951871, 595952103], [rect(-766.7, 97., -757.3, 129.5), rect(-749.5, 97., -739.4, 129.5), rect(-757.3, 97., -749.5, 106.4)]),
    L_('stanza_454e', 'Stanza, 454 East 300 South', (-661., 191.), 19.6, stanza, [(-661, 169, 19.6), (-669.5, 190, 19.2), (-652.5, 190, 19.6), (-661, 213, 18.9)], [595951209], [rect(-667.2, 171., -654.6, 211.5)]),
    L_('ihc_259s', 'IHC Child Development Center', (-522.5, 94.), 22.7, ihc, [(-533, 80, 22.6), (-533, 110, 22.5), (-512, 90, 23.2), (-522, 70, 22.9)], [595951939], [rect(-530.4, 72.2, -514.8, 105.), rect(-530.4, 105., -525.5, 117.6)]),
    L_('urban_lounge', 'The Urban Lounge', (-535., 51.5), 22.7, urban, [(-555, 40, 22.4), (-555, 64, 22.4), (-536, 70, 22.6), (-512.5, 42, 23.6)], [595951484, 595951291, 595951827], [rect(-552.8, 35.3, -515.2, 67.9)]),
]
# ================================================================ 200 South between 400 and 600 East, as the walk of April 2024 shows it (xEuxbuI0ZPc)
# ---------------------------------------------------------------- 7-Eleven, 414 East 200 South (ways 595951124, 595951562; 764 to 769 s): west front to the car park and north end; the posters are left out. East and south sides: not seen.
en('s7c', '#a0947b', .88, 'plaster', 3., grime=.25); en('s7w', '#cbc9c1', .75, 'plaster', 3., grime=.2); en('s7o', '#c9641f', .5); en('s7g', '#1d6b43', .5); en('s7r', '#a8232c', .5); en('s7b', '#5a4032', .7); en('s7t', '#86a89c', .5)
def strip7(w, a, c, y0, y1, o, sq=True):
    """The sign strip: orange, green and red lines on white, the square with the 7 in it."""
    w.box(a, c, y0, y1, 0, o, 'ens7w', always=True); h = y1 - y0; m = a + (c - a) * .72; s = h * .62
    L_7 = ((a + .06, m - s), (m + s, c - .06)) if sq else ((a + .06, c - .06),)
    for p, q in L_7:
        if q - p > .05: [w.face(p, q, y0 + h * v0, y0 + h * v1, o + .01, k) for v0, v1, k in ((.7, .88, 'ens7o'), (.37, .62, 'ens7g'), (.1, .28, 'ens7r'))]
    if sq and not w.s.lod: seven(w, m, y0 + h * .08, h * .84, o + .012)
def seven(w, u, y, h, o):
    k = h; w.poly([(u - .36 * k, y + .74 * k), (u + .36 * k, y + .74 * k), (u + .36 * k, y + k), (u - .36 * k, y + k)], o, 'ens7o'); w.poly(ccw_([(u + .08 * k, y + .74 * k), (u + .36 * k, y + .74 * k), (u + .1 * k, y + .3 * k), (u + .02 * k, y), (u - .24 * k, y), (u - .12 * k, y + .4 * k)]), o, 'ens7r'); ftext(w, 'ELEVEN', u, y + .36 * k, .2 * k, o + .012, 'ens7g', 'Arial', 'bold', .06)
en('s7hbr', '#5b4234', .6); en('s7hdk', '#2a2522', .5)
def seven11(b):
    b.m = C = 'ens7c'; b.small = .3; W = 'ens7w'; low, g, T = 18.6, 20.75, 26.3; q = (-758.4, -69.6, -743.9, -34.6); gl = dict(glass=(.22, .27, .28), lit=.75, blinds=.0, room=3); FC.setdefault(W, WH)
    w = b.side(*q, 'w'); L = w.L; bays = [(1.45, 5.35), (6.15, 10.05), (10.85, 14.75)]
    def glass(v, a, c, dr=False):
        pane3(v, a, c, g + .95, 24.2, -.02, 3, (.5,), WF_, .08, .08, **gl); v.face(a, c, low, g + .95, -.02, 'ens7t')
        if dr and not b.lod: m = (a + c) / 2; v.box(m - 1.05, m + 1.05, g, 23.3, -.02, .06, WF_); door(v, m, g + .03, 2, .95, 2.2, .06, WF_, lit=.8)
    pl = [(0, 1.2), (5.5, 6.0), (10.2, 10.7), (14.9, 15.4)]
    w.face(0, 15.4, 24.2, T, 0, C); w.face(15.4, L, low, T, 0, C); [w.face(a, c, low, 24.2, 0, C) for a, c in ((0, 1.45), (5.35, 6.15), (10.05, 10.85), (14.75, 15.4))]; [glass(w, a, c, k == 1) for k, (a, c) in enumerate(bays)]
    for k, (a, c) in enumerate(pl): w.box(a if k else -.12, c, low, 24.9 if k else T + .3, -.4 if not k else 0, .16, W, always=True)
    n = b.side(*q, 'n'); M = n.L; n.box(M - 1.0, M + .16, low, T + .3, -.4, .13, W, always=True); a, c = M - 5.4, M - 1.9; n.face(0, a, low, T, 0, C); n.face(c, M, low, T, 0, C); n.face(a, c, 24.2, T, 0, C); n.face(a, c, low, g + .25, 0, C); pane3(n, a, c, g + .25, 24.2, -.02, 2, (.5,), WF_, .08, .08, **gl)
    strip7(w, 1.9, 8.6, 24.75, 25.75, .16); strip7(n, a + .2, c, 24.85, 25.6, .14)
    if not b.lod:
        [v.box(u - .1, u + .1, 23.6, 25.9, .16 if v is w else .13, .2 if v is w else .17, 'ens7b') for v, u in ((w, .55), (n, M - .42))]; [v.box(p, r, 25.55, 25.95, .16 if v is w else .13, .21 if v is w else .18, 'ens7b') for v, p, r in ((w, .3, .8), (n, M - .67, M - .17))]; [w.box(u - .04, u + .04, low, T + .1, .16, .19, W, bottom=False) for u in (.12, .98)]
    for v in (w, n): v.box(0, v.L, T - .1, T + .05, -.3, .07, W, sides=False, always=True); b.lod or v.box(0, v.L, T - .62, T - .55, 0, .04, C, sides=False)
    [F(b.side(*q, d), C, low, T) for d in 'es']; flat(b, rect(*q), 25.95, T, C); rtu(b, [(-751.2, -58., 1.6, 2.2, 27.5), (-751.4, -50.2, 1.6, 2.4, 28.2), (-751., -44., 1.4, 2., 27.8)], 25.95)
    # the sign on its pole at the corner of 400 East
    b.bar((-784.25, 18., -73.5), (-784.25, 25.2, -73.5), .12, W, 6 if not b.lod else 3)
    def big(v, o): seven(v, v.L / 2, 25.35, 1.7, o - .02)
    cab(b, (-784.25, -72.4), (-784.25, -74.6), 25.1, 27.2, .4, W, W, big, .06)
    # the brown box joined to it on the south side, with its dark display (the writing could not be read), xEuxbuI0ZPc 744 to 760 s
    cab(b, (-784.25, -70.1), (-784.25, -72.38), 25.1, 27.2, .4, 'ens7hbr', 'ens7hbr', lambda v, o: v.face(.22, v.L - .22, 25.45, 26.85, o - .02, 'ens7hdk'), .06)
# ---------------------------------------------------------------- HSL, 418 East 200 South (way/595951122; 769 to 771 s): the north face. The rest: not seen.
en('hsg', '#3a423e', .9, 'plaster', 3., grime=.3)
def hsl(b):
    b.m = G_ = 'enhsg'; b.small = .3; low, g, T = 18.8, 20.9, 25.25; q = (-743.7, -69.4, -731.4, -45.); w = b.side(*q, 'n'); L = w.L; a, c = 3.4, 11.4; gl = dict(glass=(.20, .24, .24), lit=.5, blinds=.1)
    if b.lod: F(w, G_, low, T); w.face(a, c, 21.3, 23.7, .03, 'dark', G1(1., 2.4, 1, 2, BK, **gl)); w.face(1.3, 2.4, g, 23.5, .03, KF)
    else:
        wall3(w, 0, L, low, T, [Hole((a + c) / 2, 21.35, c - a, 2.35, 0, .3, None, G_, back=G_), Hole(1.85, g, 1.2, 2.45, 0, .3, None, G_, back=KF)], G_); pane3(w, a, c, 21.35, 23.7, -.28, 9, (.74,), KF, .1, .2, **gl); door(w, 1.85, g + .02, 1, 1.05, 2.35, -.28, KF)
    [F(b.side(*q, d), G_, low, T) for d in 'esw']; flat(b, rect(*q), 24.95, T, G_); rtu(b, [(-740.5, -56.5, 1.4, 1.6, 25.8), (-737., -52.5, 1.4, 1.6, 26.)], 24.95)
# ---------------------------------------------------------------- Ibarra Business Centre, 438 East 200 South (way/595951189; 770 to 774 s): north side with its deep windows, the upright slots at the east end, the grey entrance box. The rest: not seen.
en('ibt', '#93836d', .9, 'plaster', 3., grime=.3); en('ibg', '#5e5a55', .85, 'plaster', 3., grime=.3); en('ibw', '#c9c6bd', .6); en('ibl', '#cfcabd', .5)
def ibarra(b):
    b.m = B = 'enibt'; b.small = .3; G_ = 'enibg'; low, g, T = 19.1, 21.3, 32.6; q = (-724.3, -64., -696.2, -38.4); w = b.side(*q, 'n'); L = w.L; gl = dict(glass=(.13, .15, .16), lit=.35, blinds=.2); sq = [(u, y) for u in (19.3, 22.2, 25.1) for y in (25.35, 28.75)]
    sl = [Hole(u, 25.2, .55, 5.3, 0, .55, win(.55, 5.3, 1, 2, .05, **{**DK, **gl}), B) for u in (3.2, 4.5, 5.8, 7.1)]; rec = [Hole(12.4, 25.2, 2.6, 5.3, 0, .5, None, B, back=B)]; W = [Hole(u, y, 2.05, 2.1, 0, .6, win(2.05, 2.1, 1, 1, .06, **{**DK, **gl}), B) for u, y in sq]; gr = [Hole(22.3, 21.9, 7.4, 1.7, 0, .7, win(7.4, 1.7, 5, 1, .06, **{**DK, **gl}), B)]
    wall(w, 0, L, low, T, sl + rec + W + gr, B); b.lod or w.face(14.0 - .75, 14.0 - .35, 25.3, 30.4, -.49, 'dark')
    w.box(-.02, L + .02, T - .02, T + .06, -.3, .04, 'enibw', always=True); [F(b.side(*q, d), B, low, T) for d in 'esw']; flat(b, rect(*q), 32.2, T, B); rtu(b, [(-719., -58.5, 1.8, 1.8, 33.6), (-715., -53.5, 1.8, 1.8, 33.3), (-707., -53.8, 1.8, 1.8, 33.2), (-715., -47.5, 1.8, 1.8, 33.3), (-706., -47., 1.6, 1.8, 33.)], 32.2)
    # entrance box with its thin white edge, small-paned black windows, the name in white letters
    e = (-715.4, -69.2, -705.6, -64.); y1 = 25.05; v = b.side(*e, 'n'); M = v.L; hs = [op(u, 21.9, 1.0, 1.95, G_, 2, (.25, .5, .75), KF, .1, .05, **gl) for u in (2.2, 4.4)] + [op(7.9, 21.55, 1.6, 2.3, G_, 3, (.25, .5, .75), KF, .1, .05, **gl)]; wall3(v, 0, M, low, y1, hs, G_)
    ltr(v, 'Ibarra Business Centre', 5., 24.2, .4, 0, .03, 'enibl', None, 'Times New Roman', 'bold', tol=.05, fit=5.2)
    v = b.side(*e, 'w'); wall3(v, 0, v.L, low, y1, [op(2.6, 22.1, 2.9, 1.35, G_, 3, (.33, .66), KF, .1, .05, **gl)], G_); b.lod or v.box(3.9, 4.6, 24.1, 24.5, 0, .35, 'enibg'); F(b.side(*e, 'e'), G_, low, y1); b.top(rect(*e), y1 - .02, 'roof'); [z.box(-.03, z.L + .03, y1 - .1, y1 + .03, -.2, .04, 'enibw', always=True) for z in (b.side(*e, d) for d in 'new')]
    p = (-712.4, -38.4, -706.4, -33.8); [F(b.side(*p, d), B, low, 26.6) for d in 'esw']; b.top(rect(*p), 26.6, 'roofwhite')
    # the yellow ball of bent rings on its post before the house
    X, Y, Z, r = -699.5, 23.15, -73.2, .6; b.bar((X, 20.6, Z), (X, Y - r, Z), .06, KF, 4)
    if b.lod: b.lathe(X, Z, [(0, Y - r), (r * .87, Y - .3), (r * .87, Y + .3), (0, Y + r)], 'enqby', 6)
    else:
        for k in range(7):
            A, T_ = k * .9, .35 + (k * .41) % 1.2; ux, uz = math.cos(A), math.sin(A); vx, vy, vz = -uz * math.cos(T_), math.sin(T_), ux * math.cos(T_); P = [(X + r * (ux * math.cos(t) + vx * math.sin(t)), Y + r * vy * math.sin(t), Z + r * (uz * math.cos(t) + vz * math.sin(t))) for t in [2 * math.pi * i / 12 for i in range(13)]]; [b.bar(p0, p1, .03, 'enqby', 3) for p0, p1 in zip(P, P[1:])]
# ---------------------------------------------------------------- 540 East 200 South (way/595951384; 814 to 838 s, from the west): brick bands and grey ribbon windows over an open ground floor. South and east sides: not seen.
en('f5b', '#6e5447', .9, 'none', 3., course=.2, block=.4, joint=.012, js=.5, var=.15, alt=lin('#664d41'), grime=.25); en('f5c', '#a29b8d', .9, 'concrete', 3., grime=.35); en('f5m', '#8e9394', .5, 'metal', 2.)
def east540(b):
    b.m = B = 'enf5b'; b.small = .3; C, M = 'enf5c', 'enf5m'; low, g, T = 24.6, 27.4, 41.05; O = cw([(-473.3, -58.9), (-430., -58.9), (-430., -39.6), (-436.2, -39.6), (-436.2, -34.6), (-441.8, -30.5), (-446.4, -35.8), (-455.4, -27.5), (-455.4, -16.), (-473.3, -16.)]); gl = dict(glass=(.30, .34, .36), lit=.35, blinds=.3)
    def band(w, a, c, ys, ribs, step=1.55):
        for y0, y1 in ys: w.face(a, c, y0, y1, 0, B)
        for y0, y1 in ribs:
            w.face(a, c, y0, y1, -.14, 'dark', G1((c - a) / max(1, round((c - a) / step)), y1 - y0, 1, 1, AL, fw=.05, **gl), max(1, round((c - a) / step)), 1)
            if not b.lod: w.quad([(a, y0, -.14), (c, y0, -.14), (c, y0, 0), (a, y0, 0)], (0, 1, 0), B); w.quad([(a, y1, -.14), (c, y1, -.14), (c, y1, 0), (a, y1, 0)], (0, -1, 0), B, ao=.7)
    # street side and west side: two brick bands, two ribbons; under them the open corner on round columns, dark glass set back
    dp = 3.2; yu = 34.6; x0, z0, x1 = -473.3, -58.9, -430.; n = b.wall((x0, z0), (x1, z0)); L = n.L; band(n, 0, L, ((38.95, T), (yu, 37.35)), ((37.35, 38.95),)); cut = 17.
    w = b.wall((x0, -16.), (x0, z0)); wl = 16.; w.face(wl, w.L, low, T, 0, B); v = b.wall((x0, z0 + wl), (x0, z0)); band(v, 0, wl, ((38.95, T), (yu, 37.35)), ((37.35, 38.95),))
    i = (x0 + dp, z0 + dp, x1, z0 + wl); m = b.wall((i[0], i[1]), (x1, i[1])); pane3(m, 0, m.L, 31.7, yu, 0, 14, (), KF, .08, .1, **{**gl, 'glass': (.14, .16, .17)}); pane3(m, 0, m.L, g, 30.4, 0, 14, (.75,), KF, .08, .1, **{**gl, 'glass': (.14, .16, .17), 'lit': .5}); m.face(0, m.L, low, g, 0, C); m.box(0, m.L, 30.4, 31.7, 0, 1.6, B, always=True)
    m = b.wall((i[0], z0 + wl), (i[0], i[1])); pane3(m, 0, m.L, 31.7, yu, 0, 5, (), KF, .08, .1, **{**gl, 'glass': (.14, .16, .17)}); pane3(m, 0, m.L, g, 30.4, 0, 5, (.75,), KF, .08, .1, **{**gl, 'glass': (.14, .16, .17)}); m.box(0, m.L, 30.4, 31.7, 0, 1.6, B, always=True); m.face(0, m.L, low, g, 0, C)
    b.top(rect(x0, z0, x1, z0 + dp + .1), yu, C, down=True); b.top(rect(x0, z0 + dp, x0 + dp + .1, z0 + wl), yu, C, down=True); e = b.wall((x0 + dp, z0 + wl), (x0, z0 + wl)); e.quad([(0, low, 0), (dp, low, 0), (dp, yu, 0), (0, yu, 0)], (0, 0, -1), B)
    [b.lathe(x, z, [(.36, low + 1.), (.36, yu)], C, 12) for x, z in ((x0 + .8, z0 + .8), (x0 + .8, z0 + 9.), (x0 + 9., z0 + .8), (-431., z0 + .8))]
    # the lower blocks that step out to the street
    A = (-456., -65.4, -448.8, z0); D = (-448.8, -63.6, -436.4, z0); yt, y2 = 36.75, 33.5
    for q, t, seen in ((A, yt, 'nwe'), (D, y2, 'ne')):
        for d in seen:
            v = b.side(*q, d); l = v.L
            if q is A: band(v, 0, l, ((35.2, t), (31.6, 33.7)), ((33.7, 35.2),)); v.face(0, l, 27.4, 31.6, -.9 if d == 'n' else 0, 'enqbd' if d == 'n' else B); v.face(0, l, low, 27.4, -.9 if d == 'n' else 0, C)
            else: band(v, 0, l, ((31.95, t), (low, 30.4)), ((30.4, 31.95),))
            if q is A and d == 'n': v.quad([(0, 31.6, -.9), (l, 31.6, -.9), (l, 31.6, 0), (0, 31.6, 0)], (0, -1, 0), C); [v.box(u, u + .5, low, 31.6, -.9, 0, B, always=True) for u in (0, l - .5)]
        b.top(rect(*q), t - .25, 'roof'); b.lod or b.parapet(rect(*q), t - .25, .25, .2, B)
    W = b.walls(O)
    for v in W:
        if v.n[1] < -.9 and v.L > 40 or v.n[0] < -.9 and v.L > 40: continue
        F(v, B, low, T)
    flat(b, O, 40.7, T, B); b.extrude([(-462.2, -31.), (-462.2, -42.), (-458.2, -46.6), (-449.2, -46.6), (-449.2, -34.4), (-452.4, -31.)], 40.7, 44.6, B, 'roofwhite'); b.extrude(rect(-437.4, -51., -431., -47.4), 40.7, 43.6, B, 'roof'); b.extrude(rect(-465.6, -22.5, -462.4, -16.4), 40.7, 43.7, B, 'roof'); [w_.box(-.03, w_.L + .03, T, T + .06, -.3, .04, 'enqbd', always=False) for w_ in W]
    # flagpole without a flag, low brick walls round the bed
    b.bar((-466., 26.4, -66.5), (-466., 39.2, -66.5), .07, 'enqbd', 5 if not b.lod else 3); b.lod or b.lathe(-466., -66.5, [(0, 39.2), (.12, 39.32), (0, 39.45)], 'enqbd', 5)
    [b.extrude(rect(*q), 25.6, 28.1, B, C) for q in ((-475.5, -66.6, -468.5, -66.1), (-475.5, -66.6, -475., -60.), (-468.9, -66.6, -468.4, -62.))]
# ---------------------------------------------------------------- 505 East 200 South (way/595951489; 777 s and 792 s, from the south-west): five storeys of red-brown frame with deep bays. North and east sides and the taller part at the back (heights from the lidar): not seen, plain.
en('g5b', '#6a4f45', .9, 'none', 3., course=.2, block=.4, joint=.01, js=.4, grime=.25); en('g5d', '#4c3830', .9)
def east505(b):
    b.m = B = 'eng5b'; b.small = .4; q = (-546.4, -143.6, -507.4, -114.2); low, g, T = 25.4, 27.8, 46.9; f0 = 31.6; H = (T - 1.1 - f0) / 4; gl = dict(glass=(.17, .23, .24), lit=.35, blinds=.2); d = 1.5
    def face(w, bays, blank):
        """bays: (from, to, slot): deep openings, five high; in the wide ones glass at the back, the slots dark."""
        L = w.L; F(w, B, low, 27.95); Hs = []
        for k in range(5):
            y0, y1 = (g + .2, f0 - 1.0) if k == 0 else (f0 + H * (k - 1) + .35, f0 + H * k - .75)
            for a, c, slot in bays:
                if b.lod: w.face(a, c, y0, y1, .03, 'dark', G1((c - a) / 3, y1 - y0, 1, 1, BK, **gl), 1 if slot else 3, 1); continue
                Hs.append(Hole((a + c) / 2, y0, c - a, y1 - y0, 0, d, win(c - a, y1 - y0, 1 if slot else 5, 1, .06, **{**DK, **gl}), B, None, None, None))
        if b.lod: F(w, B, 27.95, T)
        else: wall(w, 0, L, 27.95, T, Hs, B)
        if not b.lod: [w.box(a, c, y - .1, y, -d, .0, 'eng5d', sides=False) for a, c, s in bays for y in [f0 + H * k + .35 for k in range(4)]]; w.box(-.02, L + .02, T - .03, T + .1, -.4, .06, 'eng5d', always=True)
    w = b.side(*q, 'w'); face(w, ((1.2, 7.6, 0), (8.8, 14.6, 0), (16., 17.3, 1), (18.6, 19.9, 1), (21.2, 23.4, 1)), None)
    s = b.side(*q, 's'); face(s, ((3.4, 4.7, 1), (6.2, 13.4, 0), (14.8, 22., 0), (23.4, 24.7, 1)), None); L = s.L; m = 27.2; b.lod or [s.box(u - .12, u + .12, 28., T - 1.2, 0, .12, 'eng5d') for u in (m, m + 3.3, m + 6.6, m + 9.9)]; [s.face(u + .15, u + 3.15, 28.2, T - 1.3, .03, 'dark', G1(1., 3.6, 1, 2, BK, **gl), 3, 5) for u in (m, m + 3.3, m + 6.6)]
    [F(b.side(*q, d_), B, low, T) for d_ in 'ne']; flat(b, rect(*q), 46.3, T, B, t=.4); rtu(b, [(-529., -130., 6., 5., 49.8)], 46.3); p = (-549., -143.4, -546.4, -130.); b.extrude(rect(*p), low, 30.75, B, 'roof'); p = (-517.6, -143.7, -502.7, -128.4); [F(b.side(*p, d_), B, low if d_ in 'ne' else 46.2, 52.6) for d_ in 'nw']; F(b.side(*p, 'e'), B, low, 52.6); v = b.side(*p, 's'); v.face(0, 10.2, 46.2, 52.6, 0, B); v.face(10.2, v.L, low, 52.6, 0, B); flat(b, rect(*p), 52.1, 52.6, B, t=.4)
LANDMARKS += [
    L_('seven_eleven_400e', '7-Eleven, 414 East 200 South', (-752., -52.), 20.7, seven11, [(-760.5, -52, 20.6), (-752, -72, 20.7), (-752, -32, 20.6), (-784.2, -73.5, 20.2)], [595951124, 595951562], [rect(-758.6, -69.8, -743.8, -34.5)]),
    L_('hsl_418e', 'HSL, 418 East 200 South', (-737.5, -57.), 20.9, hsl, [(-737, -71.5, 21.1), (-737, -43, 20.7)], [595951122], [rect(-743.7, -69.4, -731.4, -45.)]),
    L_('ibarra_438e', 'Ibarra Business Centre, 438 East 200 South', (-710.3, -51.5), 21.2, ibarra, [(-718, -67, 21.3), (-701, -67, 21.8), (-710, -31.5, 20.7), (-726.5, -51, 20.9)], [595951189], [rect(-724.3, -64., -696.2, -38.4), rect(-715.4, -69.2, -705.6, -64.), rect(-712.4, -38.4, -706.4, -33.8)]),
    L_('east_540_200s', '540 East 200 South', (-452., -40.), 27.3, east540, [(-476, -62, 27.0), (-452, -68, 27.8), (-428, -50, 28.2), (-464, -13.5, 25.0), (-440, -26, 28.0)], [595951384], [rect(-473.3, -58.9, -430., -39.6), rect(-473.3, -39.6, -455.4, -16.), rect(-456., -65.4, -436.4, -58.9)]),
    L_('east_505_200s', '505 East 200 South', (-527., -129.), 27.7, east505, [(-549, -115, 27.6), (-527, -111.5, 27.6), (-551, -140, 27.8)], [595951489], [rect(-549., -143.6, -507.4, -114.2), rect(-517.6, -143.7, -502.7, -128.4)]),
]
