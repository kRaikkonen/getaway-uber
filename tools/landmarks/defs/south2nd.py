# 200 South between 700 East and 910 East: flats at 750, 777, 212 S 800 E, 828 and 874 East, the old filling station at 807, O'Reilly at 812, the ski shop at 900 East, the houses 905 and 910 East.
# Plan: OSM set right by the lidar's edges; heights and roofs: lidar. Faces: docs/observed_shops.md section 4 and its film, watched in the player only, nothing kept
#   (xEuxbuI0ZPc 944-1212 s, a walk eastwards on the south pavement, April 2024, sun). A face the film does not show is a plain wall.
import kit
from kit import *
from defs.apartments import cheek, flat, bars
from defs.trolley_north import wn, units, lim, ell, G, osm, Home
from defs.south4th_east import S, E, Wd, N, coping, one, wallpq, LM, DK, PL, RM
from defs.south4th_south import *          # its small paints

WW = dict(frame=(.52, .53, .52), glass=(.30, .34, .36), mirror=.24, lit=.4, cool=.1, blinds=.4)
# ================================================================ Flats, 750 East: two long blocks side by side
mat('s2yb', (.355, .245, .125), .88, 'brick', 2., course=.07, block=.21, joint=.012, js=.09, grime=.15, alt=(.335, .23, .116), var=.3); mat('s2sh', (.165, .17, .17), .92, 'plaster', 2., course=.14, block=.33, joint=.012, js=.4, grime=.3, alt=(.13, .135, .135), var=.5)
def flats750(b):
    h = Home(b, 1332.0, 1332.0, 's2yb', 's5txt', .45); far = b.lod
    for x0, x1, c, P in ((35.5, 46.9, 41.0, ((-64.4, -46.2, 6.2, 8.0, .1, -.4), (-46.2, -28.4, 6.2, 8.3, -.9, .2), (-28.4, -11.6, 6.2, 8.2, -.3, -.2))), (61.4, 73.0, 67.4, ((-64.4, -46.8, 6.2, 8.4, .1, -.3), (-46.8, -28.6, 6.1, 8.7, -.4, .1), (-28.6, -10.8, 6.3, 8.1, .1, -.8)))):
        if far: h.G(x0, P[0][0], x1, P[-1][1], 'z', 6.2, 6.2, 8.25, c, 's2sh')
        else: [h.G(x0 + p, z0, x1 + r, z1, 'z', e, e, t, c, 's2sh') for z0, z1, e, t, p, r in P]
        x0, x1 = x0 + P[0][4], x1 + P[0][5]; n = N(b, x0 + .45, x1 - .45, P[0][0] + .45); L = n.L
        for y in (.75, 3.75): [wn(n, u, y, W, 1.45, k, 1, .02, 's5txt', **WW) for u, W, k in ((2.3, 1.5, 2), (L - 2.4, 2.3, 3))]
        if far: continue
        [n.box(u - W / 2 - .06, u + W / 2 + .06, y - .1, y, 0, .06, 's5txt') for y in (.75, 3.75) for u, W in ((2.3, 1.5), (L - 2.4, 2.3))]; n.box(L / 2 - .25, L / 2 + .25, 6.6, 6.95, 0, .03, 's5txt')
        w = Wd(b, P[0][0] + .45, P[0][1], x0 + .45)                                        # the west side as far as it opens to the pavement
        for y in (.75, 3.75): [wn(w, u, y, 1.5, 1.45, 2, 1, .02, 's5txt', **WW) for u in (2.6, 6.4, 11.6, 15.4)]

# ================================================================ Flats, 777 East, at the north-west corner of 800 East
mat('s2tb', (.205, .122, .070), .88, 'brick', 2., course=.07, block=.21, joint=.012, js=.1, grime=.2, alt=(.188, .111, .064), var=.3); mat('s2dk', (.060, .050, .042), .7, 'none', 2., grime=.25); mat('s2rf', (.115, .038, .028), .7, 'wood', 1.6); mat('s2st', (.14, .125, .105), .9, 'stone', 2., course=.3, block=.6, joint=.015, js=.4, grime=.35)
RW = dict(frame=(.10, .035, .026), glass=(.16, .17, .17), mirror=.22, lit=.45, cool=.05, blinds=.35)
def flats777(b):
    far = b.lod; X0, X1, Z0, Z1 = 117.4, 132.6, -134.2, -109.9; H = 8.9; P = rect(X0, Z0, X1, Z1)
    s, w = S(b, X0, X1, Z1), Wd(b, Z0, Z1, X0)
    for q in (s, w, E(b, Z0, Z1, X1), N(b, X0, X1, Z0)): q.face(0, q.L, 1.0, H - .4, 0, 's2tb'); q.face(0, q.L, -.6, 1.0, .03, 's2st')
    C = grow(P, .7); b.top(C, H - .4, 's2dk', down=True, ao=.6); b.top(C, H - .05, 's2dk', holes=[grow(P, -.3)]); [q.face(0, q.L, H - .4, H - .05, 0, 's2dk') for q in b.walls(C)]; b.top(P, H - .7, 'tnroof'); (b.parapet(P, H - .7, .65, .3, 's2dk') if not far else None)
    s.box(-.5, s.L + .5, 4.75, 5.1, 0, .55, 's2dk', always=True); w.box(w.L - 3.4, w.L + .5, 4.75, 5.1, 0, .55, 's2dk', always=True)
    def W2(q, u, y, W, h, k, seg=False):
        wn(q, u, y, W, h, k, 2, .05, 's2rf', **RW)
        if not far: q.box(u - W / 2 - .12, u + W / 2 + .12, y - .14, y, 0, .09, 's2st'); (q.poly([(u - W / 2 - .15, y + h), (u + W / 2 + .15, y + h), (u + W / 2 + .1, y + h + .22), (u, y + h + .36), (u - W / 2 - .1, y + h + .22)], .05, 's2dk') if seg else None)
    L = s.L
    for g in (0, 1):
        f = (lambda u: L - u) if g else (lambda u: u); W2(s, f(3.5), 2.45, 2.2, 1.6, 2); W2(s, f(3.5), .1, 2.0, .75, 2); W2(s, f(2.6), 5.75, .95, 1.75, 1); W2(s, f(4.4), 5.75, .95, 1.75, 1)
    for u in (w.L - 2.0, w.L - 6.2, w.L - 10.2): W2(w, u, 2.45, 1.1, 1.6, 1, True); W2(w, u, 5.6, 1.1, 1.75, 1)
    h = Home(b, 1335.3, 1335.3, 's2tb', 's5txt', .35); h.G(105.9, -134.4, X0 + .3, -120.4, 'x', 4.2, 4.2, 5.9, -127.6, 's2sh')

# ================================================================ Flats at the south-west corner of 800 East
mat('s2rb', (.105, .030, .025), .88, 'brick', 2., course=.07, block=.21, joint=.011, js=-.05, grime=.15, alt=(.097, .028, .023), var=.3)
def flats800(b):
    far = b.lod; X0, X1, Z0, Z1 = 114.4, 129.8, -60.4, -30.8; b.top(rect(X0, Z0, X1, Z1), 11.1, 'roofwhite'); n = N(b, X0, X1, Z0)
    for q in (n, S(b, X0, X1, Z1), E(b, Z0, Z1, X1), Wd(b, Z0, Z1, X0)): q.face(0, q.L, -1.0, 11.35, 0, 's2rb'); q.box(0, q.L, 11.2, 11.4, -.25, .06, 's5txt', always=True)
    A = rect(114.4, -68.6, 129.8, Z0); b.extrude(A, -.8, 7.9, 's2rb', 'roofwhite', skip=[i for i, q in enumerate(b.walls(A)) if q.n[1] > .9]); m = N(b, 114.4, 129.8, -68.6)
    for u in (2.2, 5.9, 9.5, 13.2):
        for k, y in enumerate((.9, 3.75, 5.95)):
            H = 1.55 if k < 2 else 1.45; wn(m, u, y, 1.05, H, 1, 2, .03, 's5txt', **WW)
            if not far: m.box(u - .72, u + .72, y + H, y + H + .28, 0, .06, 's5txt'); m.box(u - .66, u + .66, y - .13, y, 0, .08, 's5txt')

# ================================================================ The old filling station, 807 East
mat('s2or', (.46, .15, .035), .6, 'none', 2., grime=.2); mat('s2bl', (.030, .085, .235), .6, 'none', 2., grime=.2); mat('s2pw', (.42, .47, .50), .8, 'plaster', 2.8, grime=.35); mat('s2yf', (.40, .215, .05), .85, 'wood', 1.6, course=99., block=.15, joint=.012, js=.5, grime=.3)
def garage(b):
    far = b.lod; X0, X1, Z0, Z1 = 184.2, 199.8, -140.6, -130.6; H = 4.5; b.top(rect(X0, Z0, X1, Z1), H - .25, 'roofwhite'); s = S(b, X0, X1, Z1); w = Wd(b, Z0, Z1, X0); e = E(b, Z0, Z1, X1)
    def edge(q, a, c, y, o=.12):
        q.box(a, c, y - .62, y, -.1, o, 's2bl', always=True); q.face(a, c, y - .62, y - .38, o + .012, 's2or')
    for q in (s, w, e, N(b, X0, X1, Z0)): q.face(0, q.L, -.4, H - .55, 0, 's2pw'); edge(q, -.12, q.L + .12, H)
    # office windows and door in the west, three glazed roll doors of many panes
    one(s, .7, 2.6, .75, 2.75, .03, 's5txt', 2, 1, RM); one(s, 2.75, 3.7, .02, 2.75, .03, 's5txt', 1, 2, DK); one(s, 3.85, 5.8, .75, 2.75, .03, 's5txt', 2, 1, RM)
    for u in (7.9, 11.0, 14.05): one(s, u - 1.35, u + 1.35, .02, 3.15, .03, 's5txt', 5, 5, {**WW, 'glass': (.14, .16, .17), 'blinds': 0.}, .06)
    b.extrude(rect(X1, -135.4, 202.2, Z1), -.3, 3.3, 's2pw', 'roofwhite')
    # the free canopy before it
    x0, x1, z0, z1 = 183.3, 190.7, -123.3, -115.5; C = rect(x0, z0, x1, z1); y = 4.95; at = len(b.P); b.top(C, y - .1, 'roofwhite'); b.top(C, y - .62, 's5txt', down=True, ao=.6); [edge(q, 0, q.L, y, .02) for q in b.walls(C)]; b.free.append((at, len(b.P)))
    for x in (185.2, 188.8): b.box(x, -.3, -119.4, .22, y - .3, .22, 's5txt')
    if far: return
    f = S(b, 200.0, 212.0, -129.6); f.box(2.4, 12., -.3, 1.7, -.05, 0, 's2yf', always=True)

# ================================================================ O'Reilly Auto Parts, 812 East
mat('s2ot', (.405, .305, .180), .88, 'brick', 2., course=.2, block=.4, joint=.012, js=.1, grime=.2, alt=(.393, .295, .174), var=.3); mat('s2of', (.47, .43, .34), .88, 'brick', 2., course=.2, block=.4, joint=.012, js=.3, grime=.35); mat('s2ow', (.50, .49, .45), .7, 'none', 2., grime=.25); mat('s2rd', (.36, .022, .022), .6, 'none', 2., grime=.12); mat('s2gn', (.012, .095, .045), .6, 'none', 2.); mat('s2dg', (.015, .042, .030), .5, 'metal', 2.)
def oreilly_name(q, u, y, h, o, two=False):
    """Name in green on a white field over AUTO PARTS, in one line or in two."""
    if q.s.lod: return
    if two: q.poly([(u - h * 1.9, y + h * .95), (u + h * 1.9, y + h * .95), (u + h * 2.05, y + h * 1.5), (u + h * 1.8, y + h * 2.15), (u - h * 1.8, y + h * 2.15), (u - h * 2.05, y + h * 1.5)], o + .01, 's5txt'); q.text("O'Reilly", u, y + h * 1.2, h * .75, o + .01, o + .05, 's2gn', 'DejaVu Sans', 'bold'); q.text('AUTO PARTS', u, y, h * .62, o, o + .04, 's5txt', 'Arial', 'bold')
    else: q.poly([(u - h * 4.1, y - h * .1), (u - h * .55, y - h * .1), (u - h * .4, y + h * .5), (u - h * .6, y + h * 1.15), (u - h * 4.0, y + h * 1.15), (u - h * 4.2, y + h * .5)], o + .01, 's5txt'); q.text("O'Reilly", u - h * 2.3, y + h * .16, h * .62, o + .01, o + .05, 's2gn', 'DejaVu Sans', 'bold'); q.text('AUTO', u + h * 1.3, y + h * .6, h * .5, o, o + .04, 's5txt', 'Arial', 'bold'); q.text('PARTS', u + h * 1.3, y, h * .5, o, o + .04, 's5txt', 'Arial', 'bold')
def oreilly(b):
    far = b.lod; X0, X1, Z0, Z1 = 194.4, 220.6, -64.3, -37.4; H = 6.05; b.top(rect(X0, Z0, X1, Z1), 5.65, 'roofwhite'); n, w = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0)
    for q in (n, w, E(b, Z0, Z1, X1), S(b, X0, X1, Z1)): q.face(0, q.L, .9, H - .1, 0, 's2ot'); q.face(0, q.L, -1.0, .9, .03 if q in (n, w) else 0, 's2of'); q.box(0, q.L, H - .12, H + .03, -.25, .06, 's2ow', always=True)
    # the red entrance to the car park in the west: two piers and a high lintel round dark green glass
    a, c = 7.6, 18.8; w.box(a, c, 3.35, 6.95, -.4, 1.5, 's2rd', always=True); [w.box(p, r, -.6, 3.35, 0, 1.5, 's2rd', always=True, bottom=False) for p, r in ((a, a + 1.3), (c - 1.3, c))]; b.quad([w.p(a, H, -.4), w.p(c, H, -.4), w.p(c, 6.95, -.4), w.p(a, 6.95, -.4)], (1, 0, 0), 's2rd')
    w.face(a + 1.3, c - 1.3, -.3, 3.35, .06, 's2dg', Pat(8.6, 3.65, .05, 8.55, .3, 3.6, .1, 0, 6, 2, frame=(.02, .055, .04), glass=(.10, .13, .13), mirror=.24, lit=.9, cool=.6, blinds=0., room=5), 1, 1)
    # high red box on the blank side to 200 South
    m = n.L / 2 + .6; n.box(m - 1.6, m + 1.6, 3.9, 5.45, 0, .28, 's2rd', always=True)
    if far: w.face((a + c) / 2 - 4., (a + c) / 2 + 4., 4.6, 5.8, 1.53, 's5txt')
    else:
        u = (a + c) / 2; w.text("O'Reilly", u, 5.0, 1.15, 1.5, 1.62, 's5txt', 'DejaVu Serif', 'bold'); w.text('AUTO PARTS', u, 3.85, .72, 1.5, 1.62, 's5txt', 'Arial', 'bold'); oreilly_name(n, m, 4.15, .52, .28, True)
        n.box(1.2, 2.2, 0, 2.15, 0, .05, 's2ow'); [w.box(u - .2, u + .2, 4.0, 4.2, 0, .3, 's4blk') for u in (2.2, 5., 21.8, 25.)]; n.box(24., 24.4, 4., 4.2, 0, .3, 's4blk'); [b.box(X0 - 1.9, -.5, Z0 + 1.2 + i * 1.7, .16, 1.5, .16, 's2dg') for i in range(4)]
    # low sign at the corner of 800 East
    x, z = 178.3, -67.2; at = len(b.P); b.box(x, .15, z, 4.1, 1.85, 1.2, 's2rd', 's2dg', bottom=True); b.free.append((at, len(b.P))); [b.box(x + d, -.8, z, .18, 1., .18, 's2dg') for d in (-1.6, 1.6)]
    if not far:
        at = len(b.P)
        for q in (N(b, x - 2.05, x + 2.05, z - .6), S(b, x - 2.05, x + 2.05, z + .6)): oreilly_name(q, 2.4, .8, .48, .02); [q.box(p, r, y0, y1, 0, .03, 's4blk') for p, r, y0, y1 in ((0, 4.1, 1.93, 2.0), (0, 4.1, .15, .22))]
        for q in (Wd(b, z - .6, z + .6, x - 2.05), E(b, z - .6, z + .6, x + 2.05)): q.disc(.6, 1.08, .45, 0, .03, 's5txt', 12); q.disc(.6, 1.08, .40, 0, .045, 's2gn', 12); q.disc(.6, 1.08, .20, 0, .06, 's2rd', 10); q.disc(.6, 1.08, .15, 0, .07, 's5txt', 8); q.disc(.6, 1.08, .08, 0, .08, 's2gn', 6)
        b.free.append((at, len(b.P)))
    units(b, [(206.6, -51., 2.4, 2., 1.2)], 5.65)

# ================================================================ Flats, 828 East
mat('s2br', (.150, .064, .045), .88, 'brick', 2., course=.07, block=.21, joint=.011, js=.07, grime=.2, alt=(.138, .059, .041), var=.3)
def flats828(b):
    far = b.lod; X0, X1, Z0, Z1 = 223.6, 235.2, -65.4, -27.9; P = rect(X0, Z0, X1, Z1); n = N(b, X0, X1, Z0)
    for q in b.walls(P): q.face(0, q.L, -.8, 7.6, 0, 's2br')
    C = grow(P, .45); b.top(C, 7.8, 'roofwhite'); b.top(C, 7.55, 's5txt', down=True, ao=.6); [q.face(0, q.L, 7.55, 7.8, 0, 's5txt') for q in b.walls(C)]; [b.extrude(rect(X1, a, 236.8, c), -.6, 7.4, 's2br', 'roofwhite') for a, c in ((Z0, -61.4), (-34.6, Z1))]
    for u in (3.0, 8.2):
        for y in (3.5, 6.0): wn(n, u, y, .85, .95, 1, 2, .03, 's5txt', **WW)
    if not far: f = N(b, 220.8, 223.6, -65.); f.box(0, 2.8, -.3, 1.8, -.05, 0, 's5brown', always=True)

# ================================================================ Flats, 874 East, behind the ski shop
mat('s2ob', (.330, .148, .072), .88, 'brick', 2., course=.07, block=.21, joint=.011, js=.09, grime=.2, alt=(.305, .136, .066), var=.3)
def flats874(b):
    far = b.lod; X0, X1, Z0, Z1 = 348.7, 361.7, -65.0, -49.5; e, n = E(b, Z0, Z1, X1), N(b, X0, X1, Z0); y = lambda z: 8.75 - (z - Z0) * .055
    b.quad([(X0, 8.2, Z0), (X1, 8.2, Z0), (X1, 7.5, Z1), (X0, 7.5, Z1)], (0, 1, .04), 'roofwhite')
    for q in b.walls(rect(X0, Z0, X1, Z1)):
        a, c = y(q.p(0, 0)[2]), y(q.p(q.L, 0)[2]); q.quad([(0, -.9, 0), (q.L, -.9, 0), (q.L, c, 0), (0, a, 0)], q.N(), 's2ob'); q.quad([(0, a, .05), (q.L, c, .05), (q.L, c, -.25), (0, a, -.25)], (0, 1, 0), 's2dk')
        if q.n[1] > -.9: q.quad([(0, a - .22, .05), (q.L, c - .22, .05), (q.L, c, .05), (0, a, .05)], q.N(), 's2rf')
    for u in (2.2, 5.6, 6.95, 8.6, 10.8, 14.2): wn(e, u, 5.15 if u > 4 else 5.05, .95, 1.5, 1, 2, .03, 's5txt', **WW); (e.box(u - .6, u + .6, 5.02, 5.13, 0, .07, 's5txt') if not far else None)
    [b.box(X1 - .5, 7.2, z, .75, 2.1, .9, 's2ob') for z in (-53.4, -61.3)]
    # north front: a wide white cornice on brackets, the balcony over the porch with its arches
    n.box(-.9, n.L + .9, 8.3, 8.75, -.6, 1.15, 's5txt', always=True); [n.prism(u, .14, [(0, 7.55), (.1, 7.55), (1.0, 8.2), (1.0, 8.3), (0, 8.3)], 's5txt') for u in np.linspace(.2, n.L - .2, 8)]
    e.box(e.L - 1.6, e.L + .9, 8.3, 8.75, 0, .9, 's5txt', always=True); [e.prism(u, .14, [(0, 7.65), (.1, 7.65), (.8, 8.2), (.8, 8.3), (0, 8.3)], 's5txt') for u in (e.L - .2, e.L - 1.4)]
    D = rect(X0 + .8, -68.2, X1, Z0); at = len(b.P); b.extrude(D, 4.1, 4.5, 's5txt', 'tnslab'); b.top(D, 4.1, 's5txt', down=True, ao=.6); b.free.append((at, len(b.P))); b.extrude(D, -.5, .55, 's2ob', 'tnslab'); k = N(b, X0 + .8, X1, -68.2)
    for u in (3., 9.6): wn(n, u, 5.2, 1.0, 2.2, 1, 2, .03, 's5txt', **WW)
    n.face(5.6, 6.7, .55, 2.8, .03, 's2rf'); [wn(n, u, 1.4, 1.6, 1.6, 2, 2, .03, 's5txt', **WW) for u in (2.4, 9.8)]
    if far: return
    kk = [i * (k.L / 3) for i in range(4)]
    for i in range(3): k.holes(kk[i], kk[i + 1], .55, 4.1, [Hole((kk[i] + kk[i + 1]) / 2, .55, k.L / 3 - .7, 3.1, 1, .3, None, 's5txt', seg=8)], 's5txt', -.02)
    q = E(b, -68.2, Z0, X1); q.holes(0, 3.2, .55, 4.1, [Hole(1.6, .55, 2.4, 3.0, 1, .3, None, 's5txt', seg=8)], 's5txt', -.02); bars(k, [(.05, -.08), (k.L - .05, -.08)], 4.5, 1., 's5hk', .24); bars(q, [(.05, -.08), (3.15, -.08)], 4.5, 1., 's5hk', .24)

# ================================================================ The ski and board shop, 202 South 900 East
mat('s2ma', (.026, .040, .042), .75, 'none', 2., grime=.2); mat('s2mb', (.058, .047, .036), .85, 'plaster', 2.8, grime=.3); mat('s2ms', (.060, .30, .115), .6, 'none', 2.); mat('s2mg', (.105, .110, .112), .6, 'metal', 2., grime=.25)
def sun(w, u, v, r, o, m='s2ms', n=11):
    """The shop's sun: a broken ring of loose strokes with rays."""
    if w.s.lod: return w.poly(ell(u, v, r * .6, r * .6, 6), o, m)
    for k in range(9): a, c = 2 * math.pi * k / 9 + .1, 2 * math.pi * (k + .8) / 9 + .1; w.quad([(u + r * f * math.cos(t), v + r * f * math.sin(t), o) for f, t in ((.44, a), (.54, a), (.54 + .05 * (k % 2), c), (.42, c))], w.N(), m)
    for k in range(n): t = 2 * math.pi * k / n + .2; f = .92 if k % 2 else 1.08; w.poly([(u + r * p * math.cos(t + d), v + r * p * math.sin(t + d)) for p, d in ((.64, -.09), (f, -.045), (f, .045), (.64, .09))], o, m)
    w.quad([(u - r * .5, v - r * .16, o + .004), (u + r * .46, v + r * .06, o + .004), (u + r * .46, v + r * .16, o + .004), (u - r * .5, v - r * .06, o + .004)], w.N(), m)
def skishop(b):
    far = b.lod; A, B_, C, D, F = (362.6, -47.6), (371.0, -47.6), (371.0, -58.6), (364.6, -65.6), (362.6, -65.6); P = [A, B_, C, D, F]; H = 4.85; at = len(b.P); b.top(P, 4.35, 'roofwhite')
    e = E(b, C[1], B_[1], 371.0); g = wallpq(b, C, D, (364., -55.))
    for q in b.walls(P): seen = q.n[0] > .5; q.face(0, q.L, -.4, 3.45, 0, 's2mb') if seen else q.face(0, q.L, -.5, H, 0, 's2mb')
    for q in (e, g): q.box(0, q.L, 3.4, H, -.3, .28, 's2ma', always=True)
    if not far: b.parapet(P, 4.35, H - 4.35, .3, 's2ma')
    # 900 East, from the south: rolling door, pier with a sun, window behind a zigzag grille, door; round the bend: pier with a sun under the sign, shop windows
    e.face(.35, 4.3, 0, 2.9, .02, 's2ma'); one(e, 6.0, 8.9, .7, 2.85, .03, 's2ma', 4, 2, DK); one(e, 9.3, 10.4, 0, 2.7, .03, 's2ma', 1, 1, DK); [(e if k == 0 else g).face(a, c, .2, 3.2, .03, 's2ma') for k, a, c in ((0, 4.6, 5.7), (1, .45, 1.6))]
    sun(e, 5.15, 2.35, .52, .045); sun(g, 1.02, 2.2, .52, .045); one(g, 2.0, 4.0, .85, 2.7, .03, 's2ma', 2, 1, RM); one(g, 4.15, 5.0, 0, 2.7, .03, 's5txt', 1, 1, DK); one(g, 5.2, 9.1, .85, 2.7, .03, 's2ma', 3, 1, RM)
    if not far:
        [e.face(.35, 4.3, y, y + .03, .03, 's2mb') for y in np.arange(.3, 2.9, .32)]
        for y in (1.05, 1.95):
            for i in range(8): u = 6.1 + .34 * i; e.quad([(u, y + (.45 if i % 2 else 0), .06), (u + .05, y + (.45 if i % 2 else 0), .06), (u + .39, y + (0 if i % 2 else .45), .06), (u + .34, y + (0 if i % 2 else .45), .06)], e.N(), 's5txt')
        q = g; q.box(.1, 2.0, 3.35, 4.75, .28, .36, 's2ma'); [q.text(t, 1.05, y, .4, .36, .4, m, 'Arial', 'black') for t, y, m in (('hike-', 4.25, 's2ms'), ('board', 3.86, 's5txt'), ('skate', 3.44, 's2ms'))]
        for q, us in ((e, (1.2, 3.6, 6.4, 8.8)), (g, (3.4, 6.2, 8.2))): [q.box(u - .08, u + .08, 4.5, 4.62, .28, .5, 's5txt') for u in us]
    for i in range(at, len(b.P)): b.P[i] = (b.P[i][0], b.P[i][1] * (.887 if b.P[i][1] > 0 else 1.), b.P[i][2])        # by the lidar: roof 3.9 m, fascia 4.3 m
    # the sign at the corner of 200 South: a leg that widens to the foot, a tilted panel cut like a shield with the sun
    x, z = 369.6, -70.8; w = Wd(b, z - 1.3, z + 1.3, x - .25)
    for q in (w, E(b, z - 1.3, z + 1.3, x + .25)):
        f = (lambda u: u) if q is w else (lambda u: 2.6 - u); K = lambda R: R if q is w else R[::-1]
        q.poly(K([(f(1.0), -.4), (f(1.75), -.4), (f(1.95), 3.3), (f(.95), 3.3)]), -.05, 's2mg'); q.poly(K([(f(.35), 3.05), (f(2.05), 2.95), (f(2.55), 3.5), (f(2.45), 5.5), (f(.15), 5.2), (f(.05), 3.6)]), 0, 's2ma'); sun(q, 1.3, 4.25, .95, .02)
    R = [(.35, 3.05), (2.05, 2.95), (2.55, 3.5), (2.45, 5.5), (.15, 5.2), (.05, 3.6)]; w.edge(R, -.5, 0, 's2mg'); w.edge([(1.0, -.4), (1.75, -.4), (1.95, 3.0), (.95, 3.05)], -.45, -.05, 's2mg')

# ================================================================ 905 East: two flats, blue shingles over banded brick
mat('s2bs', (.052, .098, .150), .9, 'plaster', 2., course=.16, block=.2, joint=.012, js=.4, grime=.3, alt=(.042, .08, .125), var=.4); mat('s2bb', (.235, .125, .078), .88, 'brick', 2., course=.42, block=9., joint=.06, js=.45, grime=.3, alt=(.20, .10, .062), var=.35); mat('s2wt', (.52, .525, .505), .75, 'none', 2., grime=.25)
def house905(b):
    far = b.lod; X0, X1, Z0, Z1 = 419.0, 434.0, -139.6, -117.6; h = Home(b, 1345.1, 1345.1, 's2bs', 's2wt', .7); h.H(X0, Z0, X1, Z1, 6.7, 10.1, 7.4, 's2sh')
    I = (X0 + .7, Z0 + .7, X1 - .7, Z1 - .7); s, w = S(b, I[0], I[2], I[3]), Wd(b, I[1], I[3], I[0]); st = {**WW, 'blinds': .2}
    for q in (s, w, E(b, I[1], I[3], I[2]), N(b, I[0], I[2], I[1])): q.face(0, q.L, -.5, 2.95, .06, 's2bb'); q.box(-.06, q.L + .06, 2.9, 3.1, 0, .14, 's2wt', always=True)
    L = s.L; [wn(s, u, 4.15, W, 1.45, k, 2, .03, 's2wt', **st) for u, W, k in ((1.6, 1.3, 1), (4.3, .9, 1), (8.0, 1.8, 2), (10.7, .9, 1), (12.3, 1.0, 1))]; [wn(w, w.L - u, 4.15, 1.2, 1.45, 1, 2, .03, 's2wt', **st) for u in (2., 5.5, 9.5)]; [wn(w, w.L - u, .8, 1.4, 1.5, 2, 2, .08, 's2wt', **st) for u in (2.4, 7.4)]
    # the porch cut into the middle of the lower floor, between wide piers
    s.face(4.4, 9.4, .55, 2.85, .075, 's5hole'); wn(s, 2.3, .8, 2.2, 1.6, 2, 2, .08, 's2wt', **st); wn(s, 11.5, .8, 2.2, 1.6, 2, 2, .08, 's2wt', **st)
    # dormer to the street
    D = (424.6, -123.6, 428.4, -120.3); b.extrude(rect(*D), 7.2, 9.1, 's2sh', None); b.frustum(grow(rect(*D), .4), 9.1, [((D[0] + D[2]) / 2, (D[1] + D[3]) / 2)], 9.9, 's2sh'); q = S(b, D[0], D[2], D[3]); wn(q, 1.9, 8.0, 2.6, .85, 3, 1, .03, 's2wt', **st)
    if far: return
    for u in (4.4, 6.9, 9.4): s.box(u - .3, u + .3, -.5, 2.95, .06, .45, 's2bb', bottom=False)
    wn(s, 5.65, .55, 1., 2.05, 1, 1, .09, 's2wt', **DK); wn(s, 8.2, .55, 1., 2.05, 1, 1, .09, 's2wt', **DK); [s.box(5.2, 8.6, -.6, .5 - .17 * i, .06, .7 + .32 * i, 'tnslab') for i in range(3)]; b.top(grow(rect(*D), .4), 9.1, 's2wt', down=True, ao=.6)

# ================================================================ 910 East: the white house with corner stones
mat('s2wh', (.50, .495, .465), .85, 'plaster', 2.8, grime=.4); mat('s2ti', (.31, .125, .060), .85, 'plaster', 2., course=.3, block=.22, joint=.03, js=.45, grime=.3, alt=(.26, .10, .05), var=.45)
def house910(b):
    far = b.lod; h = Home(b, 1343.7, 1343.7, 's2wh', 's2wt', .75); h.H(418.2, -61.0, 429.4, -46.0, 6.85, 9.7, 5.0, 's2ti')
    F = rect(422.4, -49.5, 431.6, -42.8); b.extrude(F, -.4, 6.7, 's2wh', 'tnroof'); X0, X1, Z0, Z1 = 418.95, 428.65, -60.25, -46.75; w, n = Wd(b, Z0, Z1, X0), N(b, X0, X1, Z0); st = {**WW, 'blinds': .55}
    # tiled porch roof on the north side, by the lidar 3.1 to 3.6 m high
    n.quad([(-.1, 3.0, 2.6), (n.L + .1, 3.0, 2.6), (n.L + .1, 3.75, 0), (-.1, 3.75, 0)], n.N(0, .95, .3), 's2ti'); (n.box(0, n.L, 2.8, 3.0, 2.4, 2.6, 's2wt') if not far else None); D = rect(X0, Z0 - 2.4, X1, Z0); b.extrude(D, -.5, .4, 's2wh', 'tnslab')
    for u in (1.9, 7.4): wn(w, u, 4.35, 1.35, 1.35, 1, 2, .03, 's2wt', **st); wn(w, u, 1.2, 1.35, 1.45, 1, 2, .03, 's2wt', **st)
    for u in (2.0, 7.7): wn(n, u, 4.35, 1.35, 1.35, 1, 2, .03, 's2wt', **st)
    n.face(4.3, 5.4, .4, 2.6, .03, 's5hole'); wn(n, 7.6, .9, 1.8, 1.6, 2, 2, .03, 's2wt', **st)
    c = w.p(8.9, 0, .1); b.box(c[0], -.4, -52.2, .75, 11.3, 1.55, 's2wh'); b.box(c[0], 10.75, -52.2, .95, .2, 1.75, 's2wt')
    if far: return
    from defs.named_fix import quoins
    quoins(w, 0, .2, 6.4, 's2wt', 1); quoins(w, w.L, .2, 6.4, 's2wt', -1); quoins(n, n.L, .2, 6.4, 's2wt', -1); quoins(n, 0, .2, 6.4, 's2wt', 1)
    for u in (1.9, 7.4): w.quad([(u - .8, 4.95, .7), (u + .8, 4.95, .7), (u + .8, 5.75, .05), (u - .8, 5.75, .05)], w.N(0, .6, .8), 's2wt')        # slatted shades over the upper windows
    [b.box(x, .4, -62.5, .3, 2.45, .3, 's2wt') for x in (419.4, 423.8, 428.2)]

LANDMARKS = [
    LM('flats_750e_200s', '750 East 200 South', (54., -38.), 1332.0, flats750, 240, [(41., -67.), (67., -67.), (33., -40.), (49., -40.), (58., -40.), (75., -40.), (41., -9.), (67., -9.)], 509349848, 509349834),
    LM('flats_777e_200s', '777 East 200 South', (120., -122.), 1335.3, flats777, 250, [(125., -107.), (115., -112.), (134.5, -120.), (125., -136.), (104., -128.)], 573002186),
    LM('flats_212s_800e', 'Flats at 800 East 200 South, south-west corner', (121., -49.), 1334.1, flats800, 230, [(122., -71.), (112., -50.), (132., -50.), (121., -28.)], 509349849),
    LM('old_station_807e', 'The old filling station, 807 East 200 South', (192., -129.), 1337.4, garage, 240, [(192., -128.), (182., -135.), (203.5, -133.), (187., -113.), (181., -119.)], 573002162),
    LM('oreilly_812e', "O'Reilly Auto Parts", (207.5, -51.), 1336.2, oreilly, 240, [(207., -67.), (191., -51.), (222.5, -51.), (207., -35.), (178., -69.)], 508561198),
    LM('flats_828e_200s', '828 East 200 South', (230., -47.), 1337.1, flats828, 230, [(229., -68.), (221.8, -47.), (239., -47.), (229., -25.)], 508561166),
    LM('flats_874e_200s', '874 East 200 South', (355., -58.), 1341.6, flats874, 260, [(355., -70.), (346., -58.), (355., -47.)], 508561162),
    LM('ski_shop_900e_200s', 'The ski and board shop, 202 South 900 East', (367., -59.), 1341.8, skishop, 250, [(373., -53.), (370., -64.), (369.5, -73.), (366., -45.5)], 490396919),
    LM('house_905e_200s', '905 East 200 South', (426., -128.), 1345.1, house905, 240, [(426., -115.), (416.5, -128.), (426., -142.)], 573002313),
    LM('house_910e_200s', '910 East 200 South', (424., -52.), 1343.7, house910, 240, [(424., -65.), (416., -53.), (426., -40.)], 507435118),
]
