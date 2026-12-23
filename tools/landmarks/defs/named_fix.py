# Parts seen later (docs/observed_named.md, sections 3 to 5) that belong to models of east_named.py, and two small models of their own: the tall marketplace sign
# on 200 South and the bungalow 475 South 1300 East. Films are named at each part; they were watched in the player, nothing was kept. Y: metres above 1291 m.
import kit
from east_named import *
def quoins(w, u, y0, y1, m, side=1, a=.46, c=.28, h=.36, o=.025):
    """Corner stones, long and short in turn; side: 1 they reach to the right of u, -1 to the left."""
    if w.s.lod: return
    n = round((y1 - y0) / h); h = (y1 - y0) / n
    for k in range(n): d = side * (a if k % 2 == 0 else c); w.face(min(u, u + d), max(u, u + d), y0 + h * k + .01, y0 + h * (k + 1) - .01, o, m)
def fwall(w, u0, u1, v0, v1, hs, m, o=0., trimmat=None):
    """As wall; far away the windows that stand one above the other at even distances are one strip with a pattern instead of a pane each."""
    if not w.s.lod: return w.holes(u0, u1, v0, v1, hs, m, o, trimmat)
    w.face(u0, u1, v0, v1, o, m); C, rest = {}, []
    for h in hs: C.setdefault((round(h.x, 2), h.w, h.h, h.pane.key()), []).append(h)
    for k in C.values():
        k.sort(key=lambda h: h.y); s = (k[-1].y - k[0].y) / max(1, len(k) - 1); h = k[0]
        if len(k) < 3 or max(abs(q.y - h.y - s * i) for i, q in enumerate(k)) > .02 or s < h.h: rest += k; continue
        g = (s - h.h) / 2; q = like(h.pane, h.w, h.h); q.r[1] = s; q.r[4] += g; q.r[5] += g; w.face(h.x - h.w / 2, h.x + h.w / 2, h.y - g, k[-1].y + h.h + g, o + .04, m, q, 1, len(k))
    panes(w, rest, o)
# ---------------------------------------------------------------- the two signs of the 2nd and 7th Marketplace (xEuxbuI0ZPc 890 to 905 s; spAurbhXXg8 39.36 to 39.5 s). Places and heights: lidar, both stand 6.1 to 6.3 m high
en('mkcream', '#a39c88', .8, 'plaster', 3., grime=.35); en('mkpier', '#6b4f42', layer='brick', tile=1.2, alt=lin('#5c4237'), var=.4); en('mkgrey', '#55565a', .6); en('mkblue', '#1c2a55', .5); en('mkgreen', '#1d5a43', .5); en('mkorange', '#c9751f', .5); en('mkblack', '#141416', .5); en('mktext', '#d9d9d2', .5); en('mklamp', '#1f1c1a', .5, 'metal', 2.)
def market_sign(b, cx, cz, along, ground, top, W=3.5):
    """A cream box with five name boards on both faces, on a brown brick pier; along: the axis its faces run along."""
    D = .85; H = 3.05; y0 = top - H; X, Z = (W, D) if along == 'x' else (D, W); C = 'enmkcream'; q = lambda g=0.: (cx - X / 2 - g, cz - Z / 2 - g, cx + X / 2 + g, cz + Z / 2 + g)
    b.box(cx, ground - .6, cz, *((1.55, y0 - ground + .6, .7) if along == 'x' else (.7, y0 - ground + .6, 1.55)), 'enmkpier', 0)
    b.extrude(rect(*q()), y0, top - .1, C, None); b.top(rect(*q(.08)), y0, C, down=True)
    if not b.lod: b.extrude(rect(*q(.08)), y0, y0 + .14, C, C); b.top(rect(*q(.14)), top - .2, C, down=True)
    b.extrude(rect(*q(.14)), top - .2, top, C, C)
    R = [(2.42, 2.74, 'enmkgrey', '2ND & 7TH MARKETPLACE', .15, 'DejaVu Sans'), (1.72, 2.42, 'enmkblue', 'ROSS', .46, 'DejaVu Sans'), (1.0, 1.72, 'enmkgreen', 'SPROUTS', .36, 'DejaVu Serif'), (.6, 1.0, 'enmkorange', 'KATHMANDU', .24, 'DejaVu Sans'), (.2, .6, 'enmkblack', None, 0, '')]
    for d in ('ns' if along == 'x' else 'ew'):
        w = b.side(*q(), d); m = W / 2
        for a, c, k, t, h, f in R:
            w.face(.24, W - .24, y0 + a, y0 + c - .02, .03, k)
            if t and not b.lod: w.text(t, m + (.12 if t[0] == 'K' else 0), y0 + (a + c) / 2 - h / 2 + (.05 if t[0] == 'S' else 0), h, .03, .04, 'enmktext', f)
        if not b.lod:
            w.text('TAN', m - .75, y0 + .27, .2, .03, .04, 'enmktext', 'DejaVu Serif'); w.text('BARBER SHOP', m + .76, y0 + .32, .13, .03, .04, 'enmktext'); w.face(m - .02, m + .02, y0 + .2, y0 + .6, .04, C)
            for u in (.75, m, W - .75): b.bar(w.p(u, top, -.02), w.p(u, top + .22, .2), .018, 'enmklamp', 3); b.bar(w.p(u, top + .22, .2), w.p(u, top + .1, .38), .035, 'enmklamp', 3)
def tall_sign(b): b.m = 'enmkcream'; b.small = .3; market_sign(b, -198.5, -64.35, 'z', 34.9, 41.2)
# ---------------------------------------------------------------- the pole sign of McDonald's (spAurbhXXg8 39.15 to 39.37 s): lidar 7.7 m high, turned a little from the street grid; its shadow shows both arches in the aerial picture
en('ared', '#7c1420', .5); en('ayel', '#d9a514', .5)
def arch_sign(b, g=34.75):
    p, q = (-113.5, 21.05), (-117.7, 22.45); Y = 'enayel'; y0, y1, top = g + 3.55, g + 5.1, g + 7.75
    for s, (e, f) in enumerate(((q, p), (p, q))):
        w = b.wall(e, f); L = w.L; m = L / 2; w.box(0, L, y0, y1, -.4 if s else 0, .2, 'enared', always=True) if s == 0 else w.face(0, L, y0, y1, .2, 'enared')
        if not b.lod: w.text("McDonald's", m, y0 + .52, .5, .2, .215, 'enletter')
        w.face(m - 1.2, m + 1.2, g + 2.45, g + 3.35, .12, 'enletter'); n = 9 if not b.lod else 4
        for c in (m - .86, m + .86):                                                                                # each arch: two flanks that meet in a high round crown
            a = lambda r, h: [(c + r * math.cos(math.pi * k / n) * (1. if k else 1.), y1 - .05 + h * math.sin(math.pi * k / n) ** .8) for k in range(n + 1)]
            A, C = a(.95, top - y1 + .05), a(.62, top - y1 - .3); w.band(C, A, .15, Y)
            if s == 0 and not b.lod: w.edge(A, -.15, .15, Y, closed=False); w.edge(C, -.15, .15, Y, True, closed=False)
    w = b.wall(q, p); L = w.L; w.s.quad([w.p(0, y0, -.2), w.p(L, y0, -.2), w.p(L, y0, .2), w.p(0, y0, .2)], (0, -1, 0), 'enared')
    for u in (L / 2 - 1.05, L / 2 + 1.05): x, _, z = w.p(u, 0, 0); b.box(x, g - .6, z, .2, y0 - g + .6, .2, 'enletter', 0)
    if not b.lod: w.box(L / 2 - 1.2, L / 2 + 1.2, g + 2.45, g + 3.35, -.12, .12, 'enletter', front=False)
# ---------------------------------------------------------------- Friendship Manor: entrance, banner, fence and lawn sign (YPsNXgLZTTs 25 to 33 s)
en('nwine', '#5e1828', .6); en('nneon', '#e2452f', .4); en('nblock', '#7f8080', .95, 'concrete', 2.); en('nplate', '#a39a86', .6); en('nink', '#26282b', .6); en('nblue', '#1c4fae', .5); en('nfence', '#d6d6d2', .7)
def manor_front(b, w):
    """w: the north front, u from its east corner; the ground lies at 105.0."""
    g = 105.; D = 'enndark'; G = win(1.8, 2.3, 2, 2, .05, lit=.75, mirror=.2, **{**DK, 'blinds': 0.}); door = win(1.7, 2.2, 2, 1, .09, lit=.9, mirror=.15, **{**DK, 'blinds': 0., 'frame': (.6, .6, .58)})
    for a, c, k in ((.6, 2.5, G), (3.3, 5.2, G), (5.7, 7.5, door), (8.5, 10.4, G)): w.face(a, c, g, 107.2, .04, 'dark', k)
    w.box(3.9, 9.5, 107.25, 107.5, 0, 2.6, 'ennpale', always=True)
    if not b.lod: w.face(5.4, 9.4, 107.5, 107.72, 2.55, 'ennneon'); w.quad([(5.4, 107.5, 2.54), (5.4, 107.72, 2.54), (9.4, 107.72, 2.54), (9.4, 107.5, 2.54)], w.N(0, 0, -1), 'ennneon'); [w.box(u - .1, u + .1, g - .4, 107.25, 2.2, 2.4, D, 0, bottom=False) for u in (4.1, 9.3)]
    w.box(3.2, 7.75, 108.55, 110.4, .1, .18, 'ennpale', always=True); w.face(3.26, 7.69, 108.61, 110.34, .19, 'ennwine')
    if not b.lod: w.text('FRIENDSHIP MANOR', 5.475, 109.6, .27, .19, .2, 'enletter', 'DejaVu Serif'); w.face(3.9, 7.05, 109.12, 109.2, .2, 'enmkcream'); w.face(4.4, 6.55, 108.8, 108.86, .2, 'enmkcream')
    # white board fence along the west part, down the slope of the ground
    P = [(1419.4, 106.35), (1408., 106.2), (1397.6, 105.7)]
    for (xa, ya), (xc, yc) in zip(P, P[1:]):
        for n in (-1, 1): b.quad([(xa, 102.4, 672.7), (xc, 102.4, 672.7), (xc, yc, 672.7), (xa, ya, 672.7)], (0, 0, n), 'ennfence')
def manor_sign(b):
    """Two-sided block sign on the lawn; its faces look east and west. The place is read from a low body in the lidar beside the flag pole."""
    if b.lod: return
    Q = (1427.15, 659.4, 1427.65, 662.2); g = 105.15; S = 'ennblock'; b.extrude(rect(*Q), g - .5, g + 1.25, S, None); b.extrude(grow(rect(*Q), .07), g + 1.25, g + 1.42, S, S)
    for d in 'ew':
        w = b.side(*Q, d); m = w.L / 2; [w.box(u - .06, u + .06, g, g + 1.25, 0, .05, S, 0, bottom=False) for u in np.arange(.1, 2.8, .2)]; w.box(.3, 2.5, g + .22, g + 1.13, 0, .09, 'ennplate', bottom=False); k = 'ennink'; o = .1
        w.text('Friendship Manor', m, g + .62, .19, o, o + .005, k, 'DejaVu Sans', 'normal'); w.face(.42, 2.38, g + .56, g + .575, o, k); w.face(m - .62, m + .62, g + .45, g + .51, o, k); w.text('FM', m, g + .9, .12, o, o + .005, k, 'DejaVu Serif', 'normal'); [w.face(u - .08, u + .08, g + .25, g + .4, o, 'ennblue') for u in (m - .2, m + .2)]
# ---------------------------------------------------------------- First Unitarian: the south court (dCDsGP7i3p0 98 to 207 s) and the portico (the same, and kpmaQc9cIeY 0.4 and 3.4 s)
en('ustone', '#958979', .9, 'concrete', 2.4, grime=.4); en('ubase', '#8d877b', .92, 'concrete', 3., grime=.5); en('udoor', '#c9c6ba', .6); en('ulawnstep', '#93918b', .92, 'concrete', 3.)
SASH = dict(frame=(.82, .81, .77), glass=(.30, .34, .37), lit=.6, mirror=.15, blinds=0.)
def steps(b, x0, z0, x1, z1, y, n, out, side, m='enulawnstep', r=.17, t=.3):
    """n steps down from a platform, on the sides named; the platform top is y."""
    if b.lod: n = 0; r *= 3
    for k in range(n + 1): d = t * k; q = (x0 - d * ('w' in side), z0 - d * ('n' in side), x1 + d * ('e' in side), z1 + d * ('s' in side)); b.extrude(rect(*q), y - r * (k + 1) if k < n else y - r * n - .9, y - r * k, m, m)
def court(b, B, W, x0, z1, ev, a0, a1, c1):
    """South side of the nave, the west and south sides of the wing with its gable."""
    S, base = 'enustone', 100.95; s = b.side(x0, z1 - 1, a0, z1, 's'); L = s.L; low = 98.3
    pane = win(1.05, 2., 4, 6, .035, **SASH); tall = win(1.45, 3.7, 4, 8, .035, arch=1, **SASH); up = win(1., 1.2, 4, 4, .03, **SASH); french = win(1.05, 2.55, 3, 6, .045, **{**SASH, 'glass': (.2, .23, .25)})
    hs = [Hole(1.93, 103., 1.05, 2.05, 0, .14, pane, B, (.07, .03))] + [Hole(u, 102.05, 1.45, 3.7, 1, .2, tall, B, (.08, .04)) for u in (5., 8.6, 12.2)]; wall(s, 0, L, low, ev, hs, B, 0., W); s.box(0, L, low, base, 0, .12, 'enubase', always=True); s.box(0, L, ev - .3, ev, 0, .3, W, always=True)
    if not b.lod:
        quoins(s, .02, base, ev - .3, S); quoins(s, 3.8, base, ev - .3, S, -1); s.face(1.35, 2.5, 106.05, 106.3, .03, S); b.bar(s.p(4.1, 100.2, .12), s.p(4.1, ev - .3, .12), .05, W, 5)
        for h in hs: s.box(h.x - h.w / 2 - .15, h.x + h.w / 2 + .15, h.y - .14, h.y, 0, .1, S); s.face(h.x - .1, h.x + .1, h.y + h.h + .08, h.y + h.h + .32, .04, S)
    # wing, west side: four bays, French doors below, sash windows above; terrace with steps
    zc = 841.9; w = b.side(a0, z1, a1, zc, 'w'); U = [1.15, 3.55, 5.95, 8.35]; hs = [Hole(u, base, 1.05, 2.55, 0, .12, french, B, (.08, .03)) for u in U] + [Hole(u, 105.05, 1., 1.2, 0, .12, up, B, (.07, .03)) for u in U]
    wall(w, 0, w.L, low, ev, hs, B, 0., W); w.box(0, w.L, ev - .3, ev, 0, .3, W, always=True)
    if not b.lod: [w.box(u - .65, u + .65, 104.93, 105.05, 0, .1, S) for u in U]; [w.face(u - .09, u + .09, y, y + .24, .04, S) for u in U for y in (103.6, 106.33)]; b.bar(w.p(9.35, base, .12), w.p(9.35, ev - .3, .12), .05, W, 5)
    steps(b, a0 - 2.1, z1 + .2, a0, zc, base - .02, 3, 0, 'w')
    # the gabled end standing out to the west
    g0 = 1396.9; n = b.side(g0, zc, a0, c1, 'n'); F(n, B, low, ev); n.box(0, n.L, ev - .3, ev, 0, .3, W, always=True); quoins(n, n.L - .02, base, ev - .3, S, -1)
    v = b.side(g0, zc, a0, c1, 'w'); L = v.L; m = L / 2; h = Hole(m, 104.95, 1.2, 1.95, 0, .14, win(1.2, 1.95, 5, 6, .03, **SASH), B, (.09, .04)); pierced(v, [(0, low), (L, low), (L, ev), (m, ev + 1.4), (0, ev)], [h], B, 0., W) if not b.lod else (v.poly([(0, low), (L, low), (L, ev), (m, ev + 1.4), (0, ev)], 0, B), panes(v, [h]))
    for q in (((-.3, ev - .35), (m, ev + 1.2), (m, ev + 1.55), (-.3, ev)), ((L + .3, ev - .35), (L + .3, ev), (m, ev + 1.55), (m, ev + 1.2))):          # white raking boards
        v.quad([(*p, .28) for p in q], v.N(), W); b.lod or skin(b, [v.p(*q[0], .28), v.p(*q[1 if q[0][0] < 0 else 3], .28), v.p(*q[1 if q[0][0] < 0 else 3], 0), v.p(*q[0], 0)], W, (0, -1, 0))
    if not b.lod:
        quoins(v, .02, base, ev - .4, S); quoins(v, L - .02, base, ev - .4, S, -1); v.box(m - .8, m + .8, 104.82, 104.95, 0, .1, S); v.box(m - .13, m + .13, 107.0, 107.35, 0, .06, S)
    v.box(m - 1.25, m + 1.25, base, 103.75, 0, .1, W, always=True); v.face(m - .8, m + .8, base, 103.3, .12, 'enudoor'); v.poly([(m - 1.4, 103.75), (m + 1.4, 103.75), (m, 104.6)], .2, W)
    if not b.lod:
        v.edge([(m - 1.4, 103.75), (m + 1.4, 103.75), (m, 104.6)], 0, .2, W); [v.box(c - .17, c + .17, base, 103.35, .1, .17, W) for c in (m - 1.02, m + 1.02)]; v.box(m - 1.3, m + 1.3, 103.35, 103.6, .1, .2, W); v.face(m - .012, m + .012, base, 103., .13, 'enuletter')
        [v.box(c - .27, c + .27, y, y + t, .12, .14, W) for c in (m - .4, m + .4) for y, t in ((101.1, .7), (101.95, .95))]
    steps(b, g0 - 1.2, 843., g0, 846.2, base - .02, 3, 0, 'wns')
    e = b.side(g0, zc, 1404.2, c1, 's'); h = Hole(1.85, 103.6, 1.05, 2., 0, .14, pane, B, (.08, .04)); wall(e, 0, e.L, low, ev, [h], B, 0., W); e.box(0, e.L, ev - .3, ev, 0, .3, W, always=True)
    if not b.lod: quoins(e, .02, base, ev - .3, S); e.box(1.2, 2.5, 103.46, 103.6, 0, .1, S); e.face(1.75, 1.95, 105.7, 105.95, .04, S)
    R = 'enuroof'; zr = (zc + c1) / 2; xm = 1401.15; [skin(b, [(g0 - .3, ev, z), (a0 - .3 + (.5 if z > zr else 0), ev, z), (xm, ev + 1.4, zr), (g0 - .3, ev + 1.4, zr)], R) for z in (zc - .3, c1 + .3)]
def portico(b, W, p0, p1, a, c):
    """Four round columns the full height, white doorway and windows on the nave front behind them, steps to the street."""
    S, base, L = 'enustone', 100.95, c - a; w = b.side(p0, a, p1, c, 'w'); f = b.side(p1, 821.2, p1 + 1, 832.3, 'w'); m = f.L / 2; ground = 'enulawnstep'
    steps(b, p0 - .1, a - .1, p1, c + .1, base, 4, 0, 'w', r=.18)
    for k in range(4): u = .42 + (L - .84) * k / 3; w.column(u, base, 106.2, .3, -.42, W, 10) if not b.lod else w.box(u - .28, u + .28, base, 106.2, -.7, -.14, W, 0, always=True)
    G = win(.95, 1.7, 3, 4, .04, **SASH); f.face(m - .8, m + .8, base, 103.4, .06, 'enudoor'); k = 'dark'
    for u in (m - 2.7, m + 2.7): f.face(u - .48, u + .48, 101.9, 103.6, .04, k, G); f.face(u - .48, u + .48, 104.7, 105.9, .04, k, win(.95, 1.2, 3, 3, .04, **SASH))
    if b.lod: return
    [f.box(m + s * 1.0 - .2, m + s * 1.0 + .2, base, 103.5, 0, .14, W) for s in (-1, 1)]; f.box(m - 1.3, m + 1.3, 103.5, 103.95, 0, .2, W); f.face(m - .012, m + .012, base, 103.2, .07, 'enuletter'); [f.box(u - .62, u + .62, 101.76, 101.9, 0, .1, S) for u in (m - 2.7, m + 2.7)]
    quoins(f, .02, base, 106.9, S); quoins(f, f.L - .02, base, 106.9, S, -1); f.box(0, f.L, 98.3, base, 0, .1, 'enubase')
    for z in (a + 1.2, c - 1.2): b.bar((p0 - 1.4, 101.05, z), (p0 - .1, 101.8, z), .025, 'dark', 4); b.bar((p0 - 1.4, 100.1, z), (p0 - 1.4, 101.05, z), .025, 'dark', 4); b.bar((p0 - .1, 100.9, z), (p0 - .1, 101.8, z), .025, 'dark', 4)
# ---------------------------------------------------------------- 475 South 1300 East (5Q2tDlBEVRY 356 to 361 s: south and east sides; the porch at the south-west corner; the north side and the rest of the west side are not seen)
en('jplast', '#a5a08a', .92, 'plaster', 3., grime=.35); en('jbase', '#775a58', layer='stone', tile=2., course=.34, block=.62, alt=lin('#866a66'), var=.4); en('jshing', '#74535a', .85, 'wood', 1.6, course=.2, block=1.3, joint=.02, js=.6, alt=lin('#6a4c51'), var=.3); en('jroof', '#6f6154', .92, 'roof', 3., course=.16, block=.4, joint=.02, js=.4, alt=lin('#5f5247'), var=.4)
en('jwhite', '#c9c8c0', .7, 'plaster', 3.); en('jtrim', '#74504c', .8); en('jdoor', '#83542c', .6, 'wood', 1.6); en('jdeck', '#8a7355', .9, 'wood', 1.6); en('jchim', '#a89a8e', layer='brick', tile=1.2, alt=lin('#9c8478'), var=.4)
def bungalow(b):
    b.m = 'enjplast'; b.small = .4; M, W, T, R = 'enjplast', 'enjwhite', 'enjtrim', 'enjroof'; X0, X1, Z0, Z1 = 1385.25, 1404.95, 602.45, 612.05; low, base, ev, rd = 103.2, 105.5, 108.62, 112.1; fr = dict(frame=(.62, .61, .57), glass=(.30, .33, .33), lit=.45, mirror=.15, blinds=.5)
    H2 = lambda u, y, w, h, n=2: Hole(u, y, w, h, 0, .1, win(w, h, n, 2, .06, **fr), M, (.12, .04)); top = ev - .1; X = lambda x: x - X0
    # south: the corner porch, a small window, the shingled bay, window, brown door, two pairs of windows
    s = b.side(X0, Z0, X1, Z1, 's'); porch = Hole(X(1386.5), 106.05, 1.75, 1.95, 0, .3, None, M); hs = [porch, H2(X(1389.), 107., .62, .85, 1), H2(X(1396.4), 106.95, .7, 1.05, 1), H2(X(1400.15), 106.35, 1.5, 1.7), H2(X(1402.4), 106.35, 1.5, 1.7)]
    wall(s, 0, s.L, low, top, hs, M, 0., T); s.box(0, X(1395.2), low, base, 0, .07, 'enjbase', always=True); s.box(X(1397.55), X(1398.65), 105.7, 107.95, 0, .04, W); s.face(X(1397.65), X(1398.55), 105.7, 107.85, .06, 'enjdoor')
    # west: only the opening of the porch
    w = b.side(X0, Z0, X1, Z1, 'w'); wall(w, 0, w.L, low, top, [Hole(w.L - 1.35, 106.05, 1.9, 1.95, 0, .3, None, M)], M); w.box(w.L - 3.1, w.L, low, base, 0, .07, 'enjbase')
    xr, zr = 1388.1, 609.; b.quad([(xr, 105.6, zr), (xr, 105.6, Z1), (xr, top, Z1), (xr, top, zr)], (-1, 0, 0), M); b.quad([(X0, 105.6, zr), (xr, 105.6, zr), (xr, top, zr), (X0, top, zr)], (0, 0, 1), M)
    if not b.lod: b.top(rect(X0, zr, xr, Z1), 105.6, 'enjdeck'); b.top(rect(X0, zr, xr, Z1), 108.3, W, down=True)
    # east: three windows side by side, a pair, a single one; white downpipe at the corner
    e = b.side(X0, Z0, X1, Z1, 'e'); wall(e, 0, e.L, low, top, [H2(2.05, 106.2, 2.9, 1.65, 3), H2(5.6, 106.5, 1., 1.4, 1), H2(8.1, 106.4, 1.15, 1.5, 1)], M, 0., T); F(b.side(X0, Z0, X1, Z1, 'n'), M, low, top)
    if not b.lod: b.bar(e.p(.15, 104.9, .1), e.p(.15, 108.1, .1), .045, W, 5); b.bar(e.p(.15, 108.1, .1), e.p(.6, 108.5, .55), .045, W, 5)
    # flat bay clad in shingles with a pair of windows in its west half
    a, c, o = X(1391.2), X(1394.9), .5; s.box(a, c, 105.75, top, 0, o, 'enjshing', 0, always=True); k = win(1.55, 1.75, 2, 2, .07, **fr); s.face(a + .62, a + 2.17, 106.25, 108., o + .05, 'dark', k)
    if not b.lod: s.box(a + .5, a + 2.29, 106.12, 106.25, o, o + .1, T); s.box(a + .5, a + .62, 106.25, 108.12, o, o + .05, T); s.box(a + 2.17, a + 2.29, 106.25, 108.12, o, o + .05, T); s.box(a + .62, a + 2.17, 108., 108.12, o, o + .05, T)
    # timber deck along the wall, steps to the east
    dk = 'enjdeck'; d0, d1, z1 = 1395.3, 1403.3, 613.5; at = len(b.P); b.box((d0 + d1) / 2, 105.45, (Z1 + z1) / 2, d1 - d0, .17, z1 - Z1, dk)
    if not b.lod:
        b.top(rect(d0, Z1, d1, z1), 105.45, dk, down=True); P = [d0 + .05, d0 + 2.05, d0 + 4., d0 + 6., d1 - .05]
        for x in P: b.box(x, 104.2, z1 - .06, .1, 2.35, .1, dk)
        for y in (105.85, 106.5): b.bar((d0, y, z1 - .06), (d1, y, z1 - .06), .035, dk, 4)
        for i in range(24): x = d0 + .3 + (d1 - d0 - .5) * i / 23; w2 = b.side(d0, Z1, x + .02, z1 - .05, 's'); w2.face(w2.L - .04, w2.L, 105.85, 106.5, 0, dk)
        b.bar((d0, 106.5, Z1 + .05), (d0, 106.5, z1), .035, dk, 4)
        for i in range(4): b.box(d1 + .15 + .3 * i, 105.42 - .16 * (i + 1), (Z1 + z1) / 2, .32, .05, z1 - Z1 - .1, dk)
        b.free.append((at, len(b.P)))                                                                               # boards on posts: open underneath
    # hipped roof with wide white eaves
    E = (1384.5, 601.7, 1405.7, 612.8); r = (E[3] - E[1]) / 2; zm = E[1] + r; A, C = (E[0] + r, rd, zm), (E[2] - r, rd, zm); q = [(E[0], ev, E[1]), (E[2], ev, E[1]), (E[2], ev, E[3]), (E[0], ev, E[3])]
    skin(b, [q[0], q[1], C, A], R); skin(b, [q[3], q[2], C, A], R); skin(b, [q[1], q[2], C], R); skin(b, [q[0], q[3], A], R); b.extrude(rect(*E), ev - .2, ev, W, None); b.top(rect(*E), ev - .2, W, down=True)
    # low dormer over the bay with four small windows
    d0, d1, zf, yf = 1391., 1394., 611.3, 110.42; f = b.side(d0, 609., d1, zf, 's'); f.face(0, f.L, 109.4, yf, 0, 'enjshing'); f.face(.3, 2.7, 109.68, 110.25, .03, 'dark', win(.6, .57, 1, 2, .05, **fr), 4, 1)
    for d in 'ew': v = b.side(d0, 609., d1, zf, d); u0, u1 = (0, 2.3) if d == 'e' else (v.L, v.L - 2.3); v.quad([(u0, 109.4, 0), (u1, 110.8, 0), (u1, 110.95, 0), (u0, yf, 0)], v.N(), 'enjshing')
    k = [(d0 - .5, yf + .02, zf + .6), (d1 + .5, yf + .02, zf + .6), (d1 + .5, 111.02, 608.9), (d0 - .5, 111.02, 608.9)]; up = [(x, y + .14, z) for x, y, z in k]; skin(b, up, R); skin(b, k, W, (0, -1, 0)); b.quad([k[0], k[1], up[1], up[0]], (0, 0, 1), W); b.quad([k[1], k[2], up[2], up[1]], (1, 0, 0), W); b.quad([k[0], k[3], up[3], up[0]], (-1, 0, 0), W)
    b.box(1396.3, 110.2, 609., .95, 2.75, .65, 'enjchim'); b.box(1389.8, 109.2, 603., .8, 3.1, .6, 'enjchim')
    if not b.lod: b.box(1396.3, 112.95, 609., 1.05, .12, .75, 'enjchim'); b.box(1396.15, 113.07, 609., .3, .25, .3, 'enjtrim')
LANDMARKS = [
    L_('marketplace_sign_200s', '2nd and 7th Marketplace, sign on 200 South', (-198.5, -64.35), 34.9, tall_sign, [(-200.5, -64.3, 34.9), (-196.5, -64.3, 34.95)], [], [rect(-199.2, -66.2, -197.8, -62.5)]),
    L_('house_475s_1300e', '475 South 1300 East', (1395., 607.2), 105., bungalow, [(1388., 614.5, 104.45), (1400., 614.5, 104.85), (1407.2, 607., 105.1), (1395., 600.5, 105.0)], [346693422], [rect(1385., 602.2, 1405.2, 612.3)]),
]
