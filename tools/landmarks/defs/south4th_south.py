# 400 South, south side, 800 to 1000 East, its bend at 1000 East and 500 South to 1150 East:
#   Jiffy Lube, Salt Lake Roasting, the building site at 410 S 900 E, the new town houses at the corner of 900 East, Anniversary Inn, 1064 E, Little Caesars, University Barber Shop.
# Plan: OSM set right by the lidar's edges; heights and roofs: lidar (the two new buildings stand in neither: they are measured in the film). Faces: docs/observed_shops.md section 5 and its films, watched in the player only,
#   nothing kept: IsA4qHy9Gss 3707-3716, 3773-3777, 3815-3829 s (Mr Lang, December 2026), ScRNUyNc0eA 284-298 s (WalkSLC, 2021), 5Q2tDlBEVRY 402-413 s (Utah Drives 4K, 2024).
# A face no film shows is a plain wall.
import kit
from kit import *
from defs.apartments import cheek, flat, bars
from defs.trolley_north import wn, units, lim, ell, arcs, clawn, G, osm, Home
from defs.south4th_east import S, E, Wd, N, coping, one, wallpq, LM, DK, PL, RM

mat('s5white', (.50, .505, .50), .8, 'plaster', 2.8, grime=.3); mat('s5foot', (.085, .09, .10), .85, 'plaster', 2.8, grime=.3); mat('s5edge', (.05, .035, .036), .6, 'none', 2.); mat('s5red', (.33, .022, .024), .6, 'none', 2., grime=.15); mat('s5brown', (.12, .05, .035), .7, 'wood', 1.6)
mat('s5grey', (.18, .185, .19), .8, 'none', 2., grime=.2); mat('s5pole', (.10, .105, .11), .5, 'metal', 2.); mat('s5hole', (.016, .016, .017), .9, 'none', 2.); mat('s5txt', (.55, .555, .55), .5, 'none', 2., grime=.05)

# ================================================================ Jiffy Lube, 804 East
def jiffy(b):
    far = b.lod; X0, X1, Z0, Z1 = 185.9, 205.9, 418.4, 427.9; H = 5.35; Y = 4.75; b.top(rect(X0, Z0, X1, Z1), Y, 'tnroof'); n, w, e, s = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0), E(b, Z0, Z1, X1), S(b, X0, X1, Z1); X = lambda x: X1 - x
    for q in (n, w, e, s): q.face(0, q.L, .75, 3.95, 0, 's5white'); q.face(0, q.L, -.5, .75, .02 if q is not s else 0, 's5foot')
    # the leaning band over the walls: white, red where the names stand
    O = rect(X0 - .45, Z0 - .45, X1 + .45, Z1 + .45); I = rect(X0, Z0, X1, Z1); b.frustum(O, 3.95, I, H, 's5white'); b.top(O, 3.95, 's5white', down=True, ao=.6)
    lean = lambda y, k=.02: .45 * (H - y) / (H - 3.95) + k
    for q, a, c in ((n, -.3, 10.2), (w, -.2, w.L + .2)):
        q.quad([(a, 4.22, lean(4.22)), (c, 4.22, lean(4.22)), (c, 5.1, lean(5.1)), (a, 5.1, lean(5.1))], q.N(0, .3, .95), 's5red')
        if not far: q.quad([(a, 5.1, lean(5.1)), (c, 5.1, lean(5.1)), (c, 5.2, lean(5.2)), (a, 5.2, lean(5.2))], q.N(0, .3, .95), 's5edge')
        if not far: q.text('jiffy lube', c - 2.2 if q is n else 2.0, 4.4, .5, lean(4.45), lean(4.45) + .05, 's5txt', 'Arial', 'bold')
    # 400 South: glazed corner room, small window, two bays with their doors up, door at the east end
    one(n, X(192.3), X(188.0), .05, 3.2, .03, 's4blk', 3, 1, RM); one(n, X(199.2), X(196.4), .95, 2.55, .03, 's4blk', 3, 1, PL)
    n.face(X(203.0), X(199.9), 0, 3.3, .03, 's5hole'); one(n, X(204.9), X(204.0), 0, 2.2, .03, 's4blk', 1, 1, DK)
    one(w, 1.15, 5.6, .95, 3.15, .03, 's4blk', 3, 1, RM)
    if far: return
    for x in (194.2, 200.): n.box(X(x) - .2, X(x) + .2, 3.0, 3.12, 0, .25, 's4blk')
    n.face(X(203.0), X(199.9), 2.75, 3.3, .04, 's5grey'); n.box(X(199.6), X(198.5), 0, 1.0, .5, 1.1, 'tnslab'); p = n.p(X(199.75), 0, .7); b.box(p[0], 0, p[2], .9, 1.25, .6, 's4navy')
    w.box(1.2, 3.3, .1, .28, .55, .95, 's5red'); [w.box(1.2, 3.3, y, y + .12, .5, .56, 's5red') for y in (.4, .62, .84)]; bars(w, [(.2, 1.6), (6.4, 1.6)], 0, 1., 's5pole', .9)
    units(b, [(189., 424., 1.2, 1.2, .7), (198., 423., 1.6, 1.2, .7)], Y)
def jiffy_all(b):
    jiffy(b); x, z = 180.9, 418.3; b.box(x, -1.2, z, .26, 4.8, .26, 's5pole')
    b.box(x, 3.5, z, .5, 2.3, 3.3, 's5txt', bottom=not b.lod)
    for q in (E(b, z - 1.65, z + 1.65, x + .25), Wd(b, z - 1.65, z + 1.65, x - .25)):
        q.face(.12, 3.18, 4.45, 5.68, .015, 's5red')
        if not b.lod: q.text('jiffy lube', 1.65, 4.85, .5, .015, .04, 's5txt', 'Arial', 'bold'); [q.face(.5, 2.8, y, y + .2, .015, 's5red') for y in (3.95, 3.65)]

# ================================================================ Salt Lake Roasting Company, 820 East
mat('s5turq', (.235, .455, .410), .85, 'plaster', 2.8, grime=.25); mat('s5dgr', (.022, .072, .055), .75, 'none', 2., grime=.2); mat('s5ora', (.46, .235, .055), .7, 'wood', 1.6, grime=.2); mat('s5rail', (.10, .045, .032), .75, 'wood', 1.6)
GL = dict(frame=(.30, .32, .31), glass=(.10, .13, .14), mirror=.24, lit=.8, cool=.05, blinds=0.); LT = dict(frame=(.46, .28, .10), glass=(.55, .58, .56), mirror=.2, lit=.6, cool=.05, blinds=.2)
def roasting(b):
    far = b.lod; X0, X1, Z0, Z1 = 221.2, 233.3, 416.2, 438.9; H = 5.9; b.top(rect(X0, Z0, X1, Z1), H, 'roofwhite'); n, w = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0)
    for q in (n, w, E(b, Z0, Z1, X1), S(b, X0, X1, Z1)): q.face(0, q.L, -.5, H, 0, 's5turq')
    for q, a, c in ((n, 0, n.L), (w, 0, w.L)): q.face(a, c, 4.72, H - .12, .02, 's5dgr'); q.box(-.03, c + .03, H - .12, H + .03, 0, .05, 's5turq', always=True)
    def name(q, t, u, y, h, slant=.16):
        """Leaning letters with their shadow."""
        for m, d, o0, o1 in (('s5hole', .07, .03, .032), ('s5txt', 0, .05, .13)):
            k = len(b.P); q.text(t, u + d, y - d, h, o0, o1, m, 'Arial', 'black')
            for i in range(k, len(b.P)): p = b.P[i]; v = slant * (p[1] - q.y0 - y); b.P[i] = (p[0] + q.t[0] * v, p[1], p[2] + q.t[1] * v)
    if far: w.face(.5, 6.8, 4.95, 5.6, .04, 's5txt'); n.face(n.L - 4.3, n.L - .4, 4.95, 5.6, .04, 's5txt')
    else:
        name(w, 'Roasting Co', 3.75, 4.93, .68); name(n, 'Salt Lake', n.L - 2.4, 4.93, .68); arcs(w, 7.75, 5.15, .32, .28, -2.6, 1.6, .1, .06, 's5txt', 7); arcs(w, 7.95, 5.55, .3, .25, 3.6, -1.2, .09, .06, 's5txt', 7)
    def glazed(q, a, c, y0, y1, top=2.62):
        """Small panes in a timber frame, a paler row above the bar."""
        q.box(a - .1, c + .1, y0 - .1, y1 + .1, 0, .04, 's5ora', always=True); one(q, a, c, y0, top - .06, .05, 's5ora', max(3, round((c - a) / .42)), 4, GL, .08); one(q, a, c, top + .08, y1, .05, 's5ora', max(3, round((c - a) / .42)), 1, LT, .05)
    # west, from the corner: window, door under its flat canopy, window, small window
    glazed(w, 1.3, 5.6, .7, 3.05); glazed(w, 13.9, 17.4, .7, 3.05); glazed(w, 20.7, 22.2, .7, 3.05)
    w.box(8.5, 13.2, 0, 3.0, 0, .04, 's5ora', always=True); one(w, 9.9, 11.8, .05, 2.2, .05, 's5txt', 4, 1, LT); one(w, 8.7, 9.7, .9, 2.4, .05, 's5ora', 2, 3, GL); one(w, 12.0, 13.0, .9, 2.4, .05, 's5ora', 2, 3, GL); w.box(8.0, 14.0, 3.2, 3.36, 0, 1.3, 's5edge', always=True)
    # 400 South: window of small panes, door with a red neon line, the terrace with its rail and strings of lamps
    U = lambda u: n.L - u; glazed(n, U(4.0), U(.55), .7, 3.05); n.box(U(6.15), U(4.75), 0, 2.75, 0, .04, 's5rail', always=True); one(n, U(5.95), U(4.95), .05, 2.6, .05, 's5rail', 2, 1, DK)
    T = rect(X0 + .2, Z0 - 3.0, X1, Z0); b.extrude(T, -.6, .35, 'tnslab', 'tnslab')
    if far: return
    w.poly(ell(.95, 3.8, .52, .3, 14), .06, 's5txt'); w.poly(ell(.95, 3.8, .44, .23, 14), .07, 's5red'); [w.box(u - .14, u + .14, 3.0, 3.3, 0, .2, 's4blk') for u in (.45, 6.3, 7.5, 14.0 + 4.2, 20.0)]; n.face(U(5.9), U(5.0), 2.3, 2.38, .07, 'redglow')
    q = N(b, X0 + .2, X1, Z0 - 3.0); bars(q, [(0, 0), (q.L, 0)], .35, 1., 's5rail', .24, .02, .06); bars(Wd(b, Z0 - 3., Z0, X0 + .2), [(0, 0), (3., 0)], .35, 1., 's5rail', .24, .02, .06)
    P = [(X0 + .3 + 3.9 * i, Z0 - 2.9) for i in range(4)]; [b.box(x, .35, z, .13, 2.9, .13, 's5rail') for x, z in P]
    for (x, z), (x1, z1) in zip(P, P[1:]):
        for i in range(7): t = (i + .5) / 7; y = 3.2 - .28 * 4 * t * (1 - t); c = (x + (x1 - x) * t, y, z + (z1 - z) * t); b.box(*c, .07, .09, .07, 'lampglow')
    units(b, [(228., 430.6, 1.6, 1.4, 1.1), (227., 424., .8, .8, .5)], H)

# ================================================================ The block of flats going up at 410 South 900 East, as it stood in December 2026
mat('s5tim', (.225, .088, .058), .85, 'wood', 1.6, grime=.25); mat('s5timy', (.42, .275, .125), .85, 'wood', 1.6, grime=.25); mat('s5con', (.33, .325, .31), .9, 'concrete', 3.); mat('s5stud', (.30, .32, .33), .5, 'metal', 2., metal=.5); mat('s5hoard', (.47, .48, .48), .8, 'plaster', 3., grime=.3); mat('s5scaf', (.16, .165, .17), .5, 'metal', 2.)
mat('s5logo', (.02, .05, .16), .7, 'none', 2.); mat('s5stripe', (.40, .06, .05), .6, 'none', 2.)
STUD = dict(frame=(.20, .078, .05), glass=(.030, .017, .013), mirror=0., lit=0., blinds=0.); STEEL = dict(frame=(.30, .32, .33), glass=(.05, .055, .06), mirror=.0, lit=0., blinds=0.)
def site410(b):
    far = b.lod; Z0, Z1 = 413., 455.; PD, T, F = 7.9, 17., 3; h = (T - PD) / F
    # what the street sees: two storeys of concrete and steel studs, three of timber; the timber stands back in two notches
    A = [(235., Z0), (277., Z0), (277., Z1), (235., Z1)]; b.extrude(A, PD - .45, PD, 's5con', 's5con'); b.top(A, PD - .45, 's5con', down=True, ao=.5)
    Q = [(235., Z0), (247., Z0), (247., 424.), (257., 424.), (257., Z0), (265., Z0), (265., 415.), (277., 415.), (277., Z1), (235., Z1)]; b.top(Q, T, 's5timy')
    stud = lambda H: Pat(.62, H, .09, .62, .16, H - .16, .11, 0, 1, 1, **STUD); steel = lambda H: Pat(.62, H, .05, .62, .1, H - .1, .11, 0, 1, 1, **STEEL)
    for q in b.walls(Q):
        n = max(1, round(q.L / .62)); sunny = q.n[0] < -.9 and q.a[1] < 425. or q.L == 10.
        q.face(0, q.L, PD, T, 0, 's5timy' if sunny else 's5tim', stud(h), n, F)
        if not far and q.n[1] < -.9:                                                       # window openings framed in double studs, plates between the floors
            for k in range(F):
                q.box(0, q.L, PD + h * (k + 1) - .3, PD + h * (k + 1) - .02, 0, .07, 's5tim', bottom=False, sides=False); m = max(1, int(q.L // 3.4))
                for i in range(m): u = q.L * (i + .5) / m; q.face(u - .8, u + .8, PD + h * k + .75, PD + h * (k + 1) - .5, .03, 's5hole'); [q.box(u + g * .85 - .07, u + g * .85 + .07, PD + h * k, PD + h * (k + 1) - .3, 0, .06, 's5timy', bottom=False) for g in (-1, 1)]
    for q in b.walls(A): q.face(0, q.L, -.5, PD - .45, -.35, 's5stud', steel((PD - .05) / 2), max(1, round(q.L / .62)), 2); (q.box(0, q.L, 3.75, 4.05, -.35, 0, 's5con', always=True) if q.n[1] < -.9 else None)
    n = N(b, 235., 277., Z0)
    if not far:
        for i in range(8): n.box(i * n.L / 7.001 - .2 * (i > 0), i * n.L / 7.001 + .25, 0, PD - .45, -.35, 0, 's5con', bottom=False)
        # scaffold before the two lower storeys
        o = 1.5
        for i in range(18): u = n.L * i / 17; [n.box(u - .03, u + .03, 0, PD + .9, d - .06, d, 's5scaf', 0, bottom=False) for d in (o, .5)]
        for y in (2.1, 4.1, 6.1): n.box(0, n.L, y - .07, y, .45, o, 's5scaf', 's5brown'); [n.box(0, n.L, y + g, y + g + .05, o - .03, o + .02, 's5scaf', 0, bottom=False, sides=False) for g in (.5, 1.)]
        for i in range(0, 17, 3): u = n.L / 17; b.bar(n.p(u * i, 0, o + .03), n.p(u * (i + 1), 4.1, o + .03), .025, 's5scaf')
    # the covered way over the pavement: white boards to the road and to the site, posts, a white edge to its roof
    X0, X1, ZR, ZB = 232., 328., 408.3, 410.6; r = N(b, X0, X1, ZR); r.face(0, r.L, -.4, .95, 0, 's5hoard'); r.box(0, r.L, 2.85, 3.3, -2.3, 0, 's5hoard', 's5brown', always=True); k = N(b, X0, X1, ZB); k.face(0, k.L, -.4, 2.85, 0, 's5hoard', ao=.6)
    q = Wd(b, ZR, ZB, X0); q.face(0, q.L, -.4, 3.3, 0, 's5hoard')
    if far: return
    b.top(rect(X0, ZR, X1, ZB), 2.85, 's5hoard', down=True, ao=.6); b.quad([(X1, -.4, ZR), (X0, -.4, ZR), (X0, .95, ZR), (X1, .95, ZR)], (0, 0, 1), 's5hoard'); b.top(rect(X0, ZR - .1, X1, ZR + .06), .95, 's5hoard')
    m = 32; [r.box(r.L * i / m - .06 + .06 * (i == 0), r.L * i / m + .06 - .06 * (i == m), .95, 2.85, -.12, .02, 's5hoard', 0, bottom=False) for i in range(m + 1)]
    q.box(1.05, 1.95, 0, 2.1, 0, .03, 's5grey'); q.face(1.3, 2.0, 2.15, 2.72, .03, 's5logo'); q.text('FDC', 1.65, 2.33, .24, .03, .04, 's5txt', 'Arial', 'bold'); [q.quad([(u, 2.9, .02), (u + .16, 2.9, .02), (u + .36, 3.24, .02), (u + .2, 3.24, .02)], q.N(), 's5stripe') for u in np.arange(.05, 1.9, .33)]
    for u in (8., 26., 50., 74.): x = k.L - u; [k.face(x + a, x + a + .2, y, y + .25, .02, 's5logo') for a, y in ((-.32, 1.75), (-.32, 1.4), (-.05, 1.55), (.2, 1.75), (.2, 1.4))]
    f = N(b, 233.4, 235., 412.6); f.face(0, f.L, -.2, 1.75, 0, 's5hole')

# ================================================================ The town houses at the corner of 900 East, new in 2026
mat('s5kb', (.300, .128, .066), .88, 'brick', 2., course=.07, block=.21, joint=.011, js=.12, grime=.2, alt=(.26, .108, .056), var=.35); mat('s5kd', (.105, .058, .042), .88, 'brick', 2., course=.07, block=.21, joint=.011, js=.12, grime=.2, alt=(.085, .047, .035), var=.35)
mat('s5kc', (.040, .036, .034), .6, 'metal', 2.); mat('s5ks', (.40, .39, .36), .9, 'concrete', 3.); mat('s5wrap', (.50, .515, .53), .6, 'none', 2., grime=.25); mat('s5sign', (.42, .43, .44), .7, 'none', 2.)
KW = dict(frame=(.030, .030, .032), glass=(.40, .45, .47), mirror=.22, lit=.12, cool=.2, blinds=.0)
def kensington(b):
    far = b.lod; X, X1, Z0, Z1 = 415., 425.2, 414., 444.; H = 9.9; F = (.95, 4.05, 7.1)
    n = N(b, X + 1.7, X1, Z0); c = wallpq(b, (X + 1.7, Z0), (X, Z0 + 1.9), (420., 420.)); w = Wd(b, Z0 + 1.9, Z1, X); L = w.L; P = [(X + 1.7, Z0), (X1, Z0), (X1, Z1), (X, Z1), (X, Z0 + 1.9)]
    b.top(P, H + .05, 'tnroof')
    for q, m in ((E(b, Z0, Z1, X1), 's5kd'), (S(b, X, X1, Z1), 's5kd'), (n, 's5kd'), (c, 's5kd')): q.face(0, q.L, -.5, H, 0, m)
    # the bays of the long front: the first wider, dark recesses between them
    B = [(0., 5.0)]; p = (L - 5.0 + .0) / 5; B += [(5.0 + p * i + .85, 5.0 + p * (i + 1)) for i in range(5)]; w.face(0, L, -.4, H, -.55, 's5kd')
    def win(q, u, k, W, px, h=1.9, o=.0):
        y = F[k]
        if far: return
        if k == 0: q.poly([(u - W / 2 - .04, y - .04), (u + W / 2 + .04, y - .04), (u + W / 2 + .04, y + h), (u, y + h + .14), (u - W / 2 - .04, y + h)], o + .012, 's5kc')
        else: q.box(u - W / 2 - .12, u + W / 2 + .12, y - .13, y - .02, o, o + .06, 's5ks')
        wn(q, u, y, W, h, px, 2, o + .02, 's5kc', **KW)
    for i, (a, e) in enumerate(B):
        w.face(a, e, .55, H, 0, 's5kb'); w.box(a - .0, e, -.5, .55, -.55, .05, 's5ks', always=True, bottom=False)
        if not far:
            [cheek(w, u, .55, H, -.55, 0, g, 's5kd', .8) for u, g in ((a, -1), (e, 1)) if .1 < u < L - .1]
        m0, m1 = (a + 1.65, e - .95) if i == 0 else (a + 1.35, e - .7)
        if far: [w.face(a + .3, e - .3, y - .1, y + 2., .02, 's5kb', Pat((e - a - .6) / 2, 2.1, .1, (e - a - .6) / 2 - .1, .1, 2., .1, 0, 2, 2, **KW), 2, 1) for y in F]; continue
        for k in range(3):
            win(w, m0, k, 1.9, 2)
            if k: win(w, m1, k, .85, 1)
            else: w.box(m1 - .5, m1 + .5, .55, 2.95, 0, .02, 's5kc'); one(w, m1 - .42, m1 + .42, .6, 2.6, .03, 's5kc' if i % 2 == 0 else 's5txt', 1, 1, {**DK, 'lit': 0.})
    if far: [q.face(.4, q.L - .4, y, y + 1.9, .02, 's5kd', Pat(1.6, 1.9, .3, 1.3, 0, 1.9, .1, 0, 1, 2, **KW)) for q in (n, c) for y in F]
    else:
        for k in range(3): win(c, c.L / 2, k, 1.05, 1); win(n, n.L - 1.5, k, 1.5, 2); win(n, 1.6, k, .8, 1); n.face(3.4, 5.6, F[k] - .1, F[k] + 2.1, .012, 's5hole')
    for q, m, a, e in ((n, 's5ks', 0, n.L), (c, 's5ks', 0, c.L)): q.face(a, e, -.5, .5, .04, m)
    # flat dark cornice; above it the top storey, still wrapped, a step behind the edge
    C = grow(P, .55); b.top(C, H - .42, 's5kc', down=True, ao=.6); b.top(C, H + .1, 's5kc'); [q.face(0, q.L, H - .42, H + .1, 0, 's5kc') for q in b.walls(C)]; I = grow(P, -.5); b.extrude(I, H + .1, H + 1.15, 's5wrap', 's5wrap')
    # scaffold on the north end, the builder's boards on the fence
    if not far:
        for i in range(5): u = .2 + (n.L - 3.4) * i / 4; [n.box(u - .03, u + .03, -.2, H + 1.6, d - .06, d, 's5scaf', 0, bottom=False) for d in (1.25, .35)]
        for y in (2., 4., 6., 8., 9.7): n.box(.1, n.L - 3.1, y - .07, y, .3, 1.3, 's5scaf', 's5brown'); n.box(.1, n.L - 3.1, y + .95, y + 1., 1.2, 1.25, 's5scaf', 0, bottom=False, sides=False)
        q = N(b, 412.6, 417.4, 411.6); q.box(0, 4.8, -.35, 1.05, 0, .04, 's5sign'); m = 10
        for i, t in enumerate('KENSINGTON'): a = (i - 4.5) / 4.5; q.text(t, 2.4 + a * 2.0, .55 - .16 * a * a, .3, .04, .05, 's5hole', 'DejaVu Serif', 'normal')
        q.text('HOME CO.', 2.4, .02, .26, .04, .05, 's5hole', 'DejaVu Serif', 'normal'); q = Wd(b, 418.6, 421.4, 411.5); q.box(0, 2.8, 0, 1.5, 0, .04, 's5sign'); q.poly(ell(1.4, .78, .52, .52, 8, math.pi / 8), .05, 's5red')
        for r, g in ((N(b, 411.5, 428., 411.7), 7), (Wd(b, 411.7, 446., 411.6), 13)):
            for i in range(g + 1): u = r.L * i / g; b.box(r.p(u, 0, 0)[0], -.5, r.p(u, 0, 0)[2], .05, 2.2, .05, 's5scaf')
            r.box(0, r.L, 1.62, 1.67, -.02, .02, 's5scaf', bottom=False)
    # the second block, in its white wrapping, only the front that shows
    R = rect(456.5, 431., 466., 443.); b.extrude(R, -.5, 9.6, 's5wrap', 'tnroof')
    if not far: v = Wd(b, 431., 443., 456.5); [wn(v, u, y, .9, 1.2, 1, 1, .02, 's5kc', **{**KW, 'glass': (.05, .055, .06)}) for u in (1.8, 4.6, 7.4, 10.2) for y in (1.2, 4.2, 7.2)]

# ================================================================ Anniversary Inn, 460 South 1000 East: the old Salt Lake City Brewing house, its front to 1000 East
mat('s5ay', (.375, .275, .165), .88, 'brick', 2., course=.07, block=.21, joint=.011, js=.2, grime=.35, alt=(.32, .23, .135), var=.4); mat('s5ar', (.235, .092, .058), .88, 'brick', 2., course=.07, block=.21, joint=.011, js=.2, grime=.35, alt=(.19, .075, .05), var=.5); mat('s5ad', (.062, .045, .040), .65, 'none', 2., grime=.25); mat('s5ap', (.095, .060, .060), .5, 'metal', 2., course=99., block=.5, joint=.025, js=.5, grime=.25)
mat('s5ag', (.42, .27, .07), .5, 'none', 2., grime=.15); mat('s5as', (.30, .135, .095), .9, 'stone', 2., course=.3, block=.6, joint=.015, js=.4, grime=.35); mat('s5aw', (.42, .415, .38), .9, 'stone', 2., course=.14, block=.5, joint=.015, js=.5, grime=.4, alt=(.35, .345, .31), var=.5); mat('s5ao', (.245, .105, .045), .7, 'wood', 1.6)
OW = dict(frame=(.25, .11, .05), glass=(.45, .42, .30), mirror=.2, lit=.5, cool=.05, blinds=.2); BK = dict(frame=(.05, .045, .042), glass=(.055, .06, .058), mirror=.12, lit=.15, cool=.05, blinds=0.)
def inn(b):
    far = b.lod; X, XW, Z0, Z1 = 616.1, 601.7, 556.4, 571.9; R = 9.7; H = 11.4
    # ---- the brewery house
    b.top(rect(XW, Z0, X, Z1), R, 'roofwhite'); e = E(b, Z0, Z1, X); L = e.L; U = lambda u: u               # u: 0 at the south corner
    e.face(0, L, -.4, H - .9, 0, 's5ay'); e.face(0, L, -.4, 1.0, .03, 's5as'); e.box(-.02, .9, 1.0, H - 1.3, 0, .06, 's5ar', always=True)
    n, s, w = N(b, XW, X, Z0), S(b, XW, X, Z1), Wd(b, Z0, Z1, XW); n.face(0, n.L, -4.4, H - .35, 0, 's5ay'); s.face(0, s.L, 3., H - .2, 0, 's5ar'); w.face(0, w.L, -4.4, 10.1, 0, 's5ay'); b.lod or b.parapet(rect(XW, Z0, X, Z1), R, .45, .3, 's5ad')
    b.quad([(X - .3, R, Z0), (X - .3, R, Z1), (X - .3, H, Z1), (X - .3, H, Z0)], (-1, 0, 0), 's5ar'); [q.face(a, c, R, H, -.0, 's5ar') for q, a, c in ((n, 0, .3), (s, s.L - .3, s.L))]
    # frieze with the old name, brackets, the wide cornice, a low broken parapet
    e.box(-.05, L + .05, H - 2.2, H - 1.35, 0, .1, 's5ad', always=True); e.box(-.1, L + .1, H - 1.35, H - 1.2, 0, .22, 's5ad'); e.dentils(.1, L - .1, H - 1.2, H - .92, 0, .55, .42, .5, 's5ad'); e.box(-.45, L + .45, H - .92, H - .55, -.3, .8, 's5ad', always=True); e.box(-.55, L + .55, H - .55, H - .42, -.3, .95, 's5ad', always=True)
    e.box(0, L, H - .42, H - .12, -.3, 0, 's5ay', always=True); [e.box(a, c, H - .12, H + .1, -.32, .05, 's5ad', always=True) for a, c in ((0, L * .24), (L * .24, L * .52), (L * .52, L * .8), (L * .8, L))]
    for q, a, c in ((n, 0, 1.6), (s, s.L - 1.6, s.L)): q.box(a, c, H - .92, H - .42, 0, .5, 's5ad', always=True)
    if far: e.face(L * .22, L * .92, H - 2.0, H - 1.5, .12, 's5ag'); e.face(L * .36, L * .8, 4.95, 5.3, .32, 's5ag')
    else: e.text('SALT LAKE CITY BREWING Co.', L * .53, H - 2.02, .52, .1, .17, 's5ag', 'DejaVu Sans', 'bold')
    # upper windows: one white, two in brown timber, pale blue panes above
    for u, W, st, m in ((3.9, 3.3, dict(frame=(.55, .56, .55), glass=(.55, .6, .6), mirror=.25, lit=.35, blinds=.6), 's5txt'), (9.1, 2.4, OW, 's5ao'), (13.3, 2.0, OW, 's5ao')):
        e.box(u - W / 2 - .12, u + W / 2 + .12, 6.05, 8.95, 0, .05, m, always=True); one(e, u - W / 2, u + W / 2, 6.12, 8.15, .06, m, 3 if m == 's5txt' else 6, 2 if m == 's5txt' else 4, st); one(e, u - W / 2, u + W / 2, 8.25, 8.88, .06, m, 1, 1, dict(frame=(.3, .33, .34), glass=(.42, .55, .6), mirror=.25, lit=.2, blinds=0.))
    # the band between the storeys with the present name; under it the dark shop front with its bowed ends
    e.box(1.1, L - .15, 5.45, 5.75, 0, .42, 's5ad', always=True); e.box(1.3, L - .4, 4.75, 5.45, 0, .3, 's5ad', always=True)
    if not far: e.text('ANNIVERSARY INN', L * .60, 4.98, .38, .3, .37, 's5ag', 'DejaVu Sans', 'bold'); [b.bar(e.p(u, 5.75, .3), e.p(u, 6.0, .85), .025, 's5kc') for u in np.linspace(L * .42, L * .74, 5)]
    for a, c, st, k in ((1.6, 7.0, BK, 3), (7.35, 11.6, BK, 3), (11.95, L - 1.0, {**BK, 'glass': (.30, .28, .24)}, 2)): e.box(a, c, 1.0, 4.75, 0, .14, 's5ad', always=True); one(e, a + .1, c - .1, 1.15, 4.6, .16, 's5kc', k, 1, st)
    if not far:
        for a, c in ((1.6, 7.0), (11.95, L - 1.0)):                                        # the small hipped lids over the bows
            m = (a + c) / 2; e.quad([(a, 4.75, .75), (c, 4.75, .75), (c - .8, 5.05, .3), (a + .8, 5.05, .3)], e.N(0, .7, .7), 's5ap'); [b.tri([e.p(g, 4.75, .3), e.p(g, 4.75, .75), e.p(g + (.8 if g == a else -.8), 5.05, .3)], e.N(-1 if g == a else 1, .5, 0), 's5ap') for g in (a, c)]; flat(e, a, c, 4.75, .14, .75, 's5ad', True, .6)
        [e.box(u - .14, u + .14, 1.0, 4.75, .1, .24, 's5ad', bottom=False) for u in (7.17, 11.77)]
    # the open iron gallery on the north side: deck and roof on lattice posts
    def lattice(x, z, y0, y1):
        for dx, dz in ((-.17, -.17), (.17, -.17), (.17, .17), (-.17, .17)): b.box(x + dx, y0, z + dz, .045, y1 - y0, .045, 's5kc', 0)
        k = max(1, round((y1 - y0) / .7))
        for i in range(k): a, c = y0 + (y1 - y0) * i / k, y0 + (y1 - y0) * (i + 1) / k; g = .17 * (-1 if i % 2 else 1); b.bar((x - g, a, z - .17), (x + g, c, z - .17), .013, 's5kc', 3); b.bar((x + .17, a, z - g), (x + .17, c, z + g), .013, 's5kc', 3)
    GZ = 554.3; at = len(b.P)
    for y in (4.75, 8.3): D = rect(602., GZ, X - .1, Z0); b.extrude(D, y, y + .28, 's5ad', 's5ap'); b.top(D, y, 's5ad', down=True, ao=.6)
    b.free.append((at, len(b.P)))
    if not far:
        for x in (X - .45, 608.9, 602.5): lattice(x, GZ + .3, -.1, 4.75); lattice(x, GZ + .3, 5.0, 8.3)
        q = N(b, 602., X - .1, GZ); bars(q, [(.1, -.08), (q.L - .1, -.08)], 5.03, 1., 's5kc', .3); b.box(X - .8, -.6, GZ + .55, 1.2, .95, 1.1, 's5kc')
    b.extrude(rect(597., 556., 601.7, 562.3), -5., 9.5, 's5ay', 'roofwhite')
    # ---- the wing along 1000 East: white stone, dark doors, a steep metal skirt with white lines
    ZE = 588.8; b.top(rect(602., Z1, X - .9, ZE), 4.75, 'tnroof'); q = E(b, Z1, 611., X); u0 = lambda z: 611. - z
    q.face(0, q.L, -1.2, 2.75, 0, 's5aw'); q.quad([(0, 2.75, .45), (u0(Z1), 2.75, .45), (u0(Z1), 5.0, -.9), (0, 5.0, -.9)], q.N(0, .5, .85), 's5ap'); q.box(0, u0(Z1), 2.6, 2.8, 0, .5, 's5kc', always=True)
    D = ((573.9, 575.2, 1), (575.5, 578.3, 0), (580.2, 583.0, 2))
    for z0, z1, k in D:
        q.box(u0(z1) - .1, u0(z0) + .1, 0, 2.5, 0, .03, 's5hoard', always=True); q.box(u0(z1), u0(z0), 0, 2.4, 0, .05, 's5kc', always=True)
        if k == 1 and not far: m = (u0(z0) + u0(z1)) / 2; q.face(m - .33, m + .33, 1.1, 2.1, .06, 's5txt'); q.face(m - .27, m + .27, 1.16, 2.04, .07, 's5kc')
    if not far: [q.quad([(u - .04, 2.8, .46), (u + .04, 2.8, .46), (u + .04, 5.0, -.86), (u - .04, 5.0, -.86)], q.N(0, .5, .85), 's5txt') for u in (u0(574.6), u0(577.6), u0(581.2))]
    # ---- the rest, seen by nobody: plain, by the lidar
    w = Wd(b, Z1, ZE, 602.); w.face(0, w.L, -4.4, 4.9, 0, 's5ay')
    A = rect(602., ZE, X - .9, 611.); b.top(A, 5.45, 'tnroof'); s = S(b, 602., X, 611.); s.face(0, s.L, -4.4, 5.3, 0, 's5ay'); N(b, 602., X - .9, ZE).face(0, X - .9 - 602., 4.7, 5.45, 0, 's5ay'); b.quad([(X - .9, 4.9, ZE), (X - .9, 4.9, 611.), (X - .9, 5.45, 611.), (X - .9, 5.45, ZE)], (1, 0, 0), 's5ap')
    b.extrude(rect(581.3, 588.6, 602., 611.3), -6.6, 3.95, 's5ay', 'roofwhite'); b.extrude(rect(586., 593.5, 595.5, 600.5), 3.95, 5.6, 's5ay', 'roofwhite')

# ================================================================ House, 1064 East 500 South
mat('s5hw', (.47, .475, .465), .85, 'plaster', 2.8, grime=.35); mat('s5hg', (.20, .195, .185), .9, 'concrete', 3.); mat('s5hs', (.165, .150, .135), .92, 'plaster', 2., course=.14, block=.33, joint=.012, js=.4, grime=.3, alt=(.13, .118, .105), var=.5); mat('s5hb', (.40, .315, .225), .8, 'wood', 1.6, course=.2, block=9., joint=.012, js=.3); mat('s5hk', (.028, .028, .03), .5, 'metal', 2.)
def house1064(b):
    far = b.lod; h = Home(b, 1365.8, 1365.8, 's5hw', 's5txt', .35); h.G(807.6, 662.4, 824.0, 674.9, 'x', 5.0, 5.0, 7.35, 668.6, 's5hs', gable='s5hb'); h.S(823.4, 669.8, 826.2, 672.5, 'x', 6.0, 5.6, 's5hs') if not far else None
    X0, X1, Z0, Z1 = 807.95, 823.65, 662.75, 674.55; n, w = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0); w.face(0, w.L, 2.3 + 2.65, 5.0, .02, 's5hw'); [q.face(0, q.L, -.5, .75, .03, 's5hg') for q in (n, w, E(b, Z0, Z1, X1))]
    X = lambda x: X1 - x; st = {**PL, 'blinds': .3}
    for x, y, W, H, k in ((810.6, 3.1, 1.2, 1.35, 1), (814.9, 2.75, 1.9, 1.7, 2), (821.3, 2.9, 1.2, 1.2, 1), (810.4, .95, 1.1, 1.05, 1), (814.6, .8, 1.7, 1.15, 2)): wn(n, X(x), y, W, H, k, 2, .03, 's5hk', **st)
    # entrance under its canopy with an iron rail on top
    n.box(X(819.9), X(817.5), 2.75, 2.95, 0, 1.5, 's5hk', always=True); n.face(X(819.4), X(818.2), .8, 2.7, .03, 's5brown')
    # west: a balcony on posts over the way in, door and window behind it
    at = len(b.P); w.box(2.2, 11.2, 2.45, 2.65, 0, 1.9, 's5hk', always=True); b.free.append((at, len(b.P))); w.face(5.7, 6.8, 2.7, 4.75, .03, 's5hk'); wn(w, 8.1, 3.4, 1.1, 1.35, 1, 2, .03, 's5hk', **st)
    if far: return
    wn(w, 8.6, 1.0, 1.4, 1.1, 1, 2, .03, 's5hk', **st); w.face(5.4, 7.0, -.2, 2.4, .035, 's5hole'); bars(w, [(2.25, .02), (2.25, 1.86), (11.15, 1.86), (11.15, .02)], 2.65, 1., 's5hk', .3); [b.box(*w.p(u, -.6, 1.75), .14, 3.05, .14, 's5hk') for u in (2.5, 6.8, 10.9)]
    bars(n, [(X(819.8), 1.45), (X(817.6), 1.45)], 2.95, .8, 's5hk', .3); [b.box(*n.p(X(x), .1, 1.4), .07, 2.65, .07, 's5hk') for x in (817.65, 819.75)]; n.box(X(820.), X(817.4), -.2, .75, 0, 1.6, 'tnslab'); g = w.L / 2; w.box(5.6, 6.15, 5.95, 6.35, 0, .03, 's5hk'); b.box(816., 6.2, 671., .7, 1.4, .7, 's5ar')

# ================================================================ Little Caesars, 1080 East 500 South
mat('s5lr', (.40, .058, .034), .75, 'plaster', 2.8, grime=.25); mat('s5lo', (.60, .125, .025), .55, 'none', 2., grime=.1); mat('s5lb', (.045, .046, .05), .55, 'metal', 2., course=99., block=.45, joint=.02, js=.5); mat('s5lp', (.40, .395, .37), .85, 'plaster', 2.8, grime=.3); mat('s5lc', (.46, .125, .018), .55, 'none', 2., grime=.1)
def caesars(b):
    far = b.lod; X0, X1, Z0, Z1 = 829.9, 845.6, 671.6, 680.7; H, Y = 4.95, 4.35; P = rect(X0, Z0, X1, Z1); b.top(P, Y, 'roofwhite'); n, w, e, s = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0), E(b, Z0, Z1, X1), S(b, X0, X1, Z1); L = n.L; X = lambda x: X1 - x
    for q in (n, w, e, s): q.face(0, q.L, -.6, 4.6, 0, 's5lp')
    [q.box(0, q.L, 4.4, 4.65, -.25, .04, 's5lb', always=True) for q in (w, s)]
    # the black leaning skirt, along the north and round the corner to the east; its west end is a flat black cheek
    A, B = [(X0 - .05, Z0 - 1.25), (X1 + .85, Z0 - 1.25), (X1 + .85, 678.2)], [(X0 - .05, Z0 - .1), (X1 - .1, Z0 - .1), (X1 - .1, 678.2)]
    for i in (0, 1):
        (a, c), (d, f), (g, k), (m, o) = A[i], A[i + 1], B[i + 1], B[i]; q = [(a, 3.15, c), (d, 3.15, f), (g, H, k), (m, H, o)]; v = (0, .5, -.85) if i == 0 else (.85, .5, 0); W = math.dist(A[i], A[i + 1]); b.quad(q, v, 's5lb', None, [(0, 0), (W, 0), (W, 2.1), (0, 2.1)]); b.quad([(a, 2.85, c), (d, 2.85, f), (d, 3.15, f), (a, 3.15, c)], (0, 0, -1) if i == 0 else (1, 0, 0), 's5lb')
    b.top([A[0], A[1], A[2], (X1, 678.2), (X1, Z0), (X0 - .05, Z0)], 2.85, 's5lp', down=True, ao=.6); b.fan([(X0 - .05, 2.85, Z0), (X0 - .05, 2.85, Z0 - 1.25), (X0 - .05, 3.15, Z0 - 1.25), (X0 - .05, H, Z0 - .1), (X0 - .05, H, Z0)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], (-1, 0, 0), 's5lb'); b.fan([(X1, 2.85, 678.2), (X1 + .85, 2.85, 678.2), (X1 + .85, 3.15, 678.2), (X1 - .1, H, 678.2), (X1 - .1, 3.15, 678.2)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], (0, 0, 1), 's5lb')
    b.quad([(X0, Y, Z0 - .1), (X1 - .1, Y, Z0 - .1), (X1 - .1, H, Z0 - .1), (X0, H, Z0 - .1)], (0, 0, 1), 's5lp'); b.quad([(X1 - .1, Y, Z0), (X1 - .1, Y, 678.2), (X1 - .1, H, 678.2), (X1 - .1, H, Z0)], (-1, 0, 0), 's5lp')
    k = lambda y: 1.25 - 1.15 * (y - 3.15) / 1.8
    def name(q, u, y, h, o):
        if far: q.face(u - h * 3.6, u + h * 3.6, y, y + h, o + .1, 's5lo')
        else: q.text('Little Caesars', u, y, h, o - .15, o + .12, 's5lo', 'DejaVu Sans', 'bold')
    name(n, X(837.4), 3.55, .72, k(3.8)); name(e, e.L - 4., 3.6, .5, k(3.8) - .4)
    # red panels between pale piers over a checkered strip and a grey foot; shop glass at the east corner
    n.face(X(840.2), L, -.3, .85, .03, 's5hg')
    for a, c in ((830.2, 834.9), (835.3, 840.0)): n.face(X(c), X(a), 1.15, 2.85, .03, 's5lr')
    one(n, X(844.9), X(841.0), .15, 2.7, .03, 's5txt', 4, 1, {**PL, 'blinds': .05, 'room': 4.}); one(e, 5.0, e.L - .5, .15, 2.7, .03, 's5txt', 4, 1, {**PL, 'blinds': .05, 'room': 4.})
    if not far: [n.face(X(840.) + .3 * i, X(840.) + .3 * i + .3, .85 + .15 * j, 1. + .15 * j, .03, 's5lr' if (i + j) % 2 else 's5txt') for i in range(32) for j in range(2)]; units(b, [(836.4, 676.2, 1.4, 1.6, .9), (840.2, 674.6, 1.3, 2.2, 1.1), (840.6, 678.2, .9, .9, .5)], Y); [b.box(X0 - 1.2, -.3, z, 1.2, 1.3, 1.6, 's4navy') for z in (672.6, 674.6)]
    # the upright sign at the corner of 1100 East
    x, z = 844.3, 660.9; b.box(x, -.3, z + .85, .22, 7.6, .22, 's5lp'); b.box(x, 4.1, z - .15, .4, 3.35, 1.75, 's5lp', bottom=not far)
    for q in (E(b, z - 1.0, z + .7, x + .2), Wd(b, z - 1.0, z + .7, x - .2)):
        q.face(.06, 1.64, 4.2, 7.35, .015, 's5lc'); m = .85
        if not far: q.text('Little', m, 5.25, .32, .015, .03, 's5txt', 'DejaVu Sans', 'bold'); q.text('Caesars', m, 4.82, .3, .015, .03, 's5txt', 'DejaVu Sans', 'bold'); q.face(.2, 1.5, 4.36, 4.52, .02, 's5txt'); q.poly(ell(m - .02, 6.35, .34, .5, 9), .02, 's5txt'); q.poly(ell(m + .02, 6.75, .22, .22, 8), .03, 's5txt'); q.poly([(m - .6, 5.75), (m + .55, 5.95), (m + .55, 6.0), (m - .6, 5.8)], .025, 's5txt')

# ================================================================ University Barber Shop, 1150 East 500 South
mat('s5bb', (.255, .315, .375), .85, 'plaster', 2.8, grime=.35); mat('s5bw', (.52, .53, .53), .7, 'plaster', 2.8, grime=.3); mat('s5br', (.205, .026, .026), .65, 'none', 2., grime=.25)
def barber(b):
    far = b.lod; X0, XA, X1, Z0, ZA, Z1 = 1012.4, 1018.2, 1022.3, 656.2, 661.6, 674.2; P = [(X0, Z0), (XA, Z0), (XA, ZA), (X1, ZA), (X1, Z1), (X0, Z1)]; b.top([(X0, Z0), (XA, Z0), (XA, ZA), (X0, ZA)], 7.1, 'roofwhite'); b.top(rect(X0, ZA, X1, Z1), 6.6, 'roofwhite')
    n, e, e2, n2 = N(b, X0, XA, Z0), E(b, Z0, ZA, XA), E(b, ZA, Z1, X1), N(b, XA, X1, ZA); tp = lambda z: 7.75 - (z - Z0) * .058
    for q in b.walls(P):
        a, c = q.p(0, 0), q.p(q.L, 0); q.quad([(0, -1.6, 0), (q.L, -1.6, 0), (q.L, tp(c[2]), 0), (0, tp(a[2]), 0)], q.N(), 's5bb')
        if q.n[1] < .9: y0, y1 = tp(a[2]), tp(c[2]); q.quad([(0, y0 - .22, .05), (q.L, y1 - .22, .05), (q.L, y1 + .02, .05), (0, y0 + .02, .05)], q.N(), 's5bw')
        q.quad([(0, tp(a[2]) + .02, .05), (q.L, tp(c[2]) + .02, .05), (q.L, tp(c[2]) + .02, -.25), (0, tp(a[2]) + .02, -.25)], (0, 1, 0), 's5bw')
    L = n.L; st = dict(frame=(.52, .53, .53), glass=(.34, .40, .43), mirror=.25, lit=.4, blinds=.35)
    wn(n, 1.35, 4.55, .85, 1.6, 1, 2, .03, 's5bw', **st); wn(n, L - 1.35, 4.55, .75, 1.5, 1, 2, .03, 's5bw', **st); [q.face(a, c, 6.65, 6.85, .02, 's5kd') for q, a, c in ((n, 1.0, 1.7), (n, L - 1.65, L - 1.1)) if not far]
    for q, u in ((e, 2.6), (e2, 3.0)): wn(q, u, 4.3, .85, 1.65, 1, 2, .03, 's5bw', **st); (q.box(u - .62, u + .62, 4.12, 4.28, 0, .1, 's5bw'), q.poly([(u - .6, 6.0), (u + .6, 6.0), (u + .6, 6.18), (u + .3, 6.32), (u - .3, 6.32), (u - .6, 6.18)], .05, 's5bw')) if not far else None
    # the leaning red board over the shop, round the east corner, with the white sign cut in curls
    lo, hi, d0, d1 = 2.55, 3.95, .95, .45; b.top(rect(X0 - .1, Z0 - d0, XA + d0, Z0 + .8), lo, 's5br', down=True, ao=.6)
    n.quad([(-d0, lo, d0), (L + .1, lo, d0), (L + .1, hi, d1), (-d1, hi, d1)], n.N(0, .3, .95), 's5br'); q = E(b, Z0, Z0 + .8, XA); q.quad([(0, lo, d0), (.8 + d0, lo, d0), (.8 + d1, hi, d1), (0, hi, d1)], q.N(0, .3, .95), 's5br'); b.top(rect(X0 - .1, Z0 - d1, XA + d1, Z0 + .8), hi, 's5br')
    W = Wd(b, Z0 - d0, Z0, X0 - .1); W.poly([(0, lo), (d0, lo), (d0, hi), (d0 - d1, hi)], 0, 's5br'); b.quad([(XA, lo, Z0 + .8), (XA + d0, lo, Z0 + .8), (XA + d1, hi, Z0 + .8), (XA, hi, Z0 + .8)], (0, 0, 1), 's5br')
    m = L / 2 + .1; sl = lambda y: d0 + (d1 - d0) * (y - lo) / (hi - lo)
    if far: n.quad([(m - 1.9, 2.75, sl(2.75) + .05), (m + 1.9, 2.75, sl(2.75) + .05), (m + 1.9, 3.75, sl(3.75) + .05), (m - 1.9, 3.75, sl(3.75) + .05)], n.N(0, .3, .95), 's5txt')
    else:
        def lay(fn, o):
            k = len(b.P); fn();
            for i in range(k, len(b.P)): p = b.P[i]; v = sl(p[1]) + o; b.P[i] = (p[0] + n.n[0] * v, p[1], p[2] + n.n[1] * v)
        C = [(-2.05, 2.72), (-1.2, 2.72), (-1.0, 2.68), (1.0, 2.68), (1.2, 2.72), (2.05, 2.72), (1.95, 2.95), (2.1, 3.15), (1.95, 3.35), (2.0, 3.55), (1.5, 3.58), (1.2, 3.75), (.4, 3.75), (0, 3.84), (-.4, 3.75), (-1.2, 3.75), (-1.5, 3.58), (-2.0, 3.55), (-1.95, 3.35), (-2.1, 3.15), (-1.95, 2.95)]
        lay(lambda: n.poly([(m + a * 1.05, c) for a, c in C], 0, 's5hole'), .02); lay(lambda: n.poly([(m + a, 3.26 + (c - 3.26) * .92) for a, c in C], 0, 's5txt'), .035); lay(lambda: n.text('UNIVERSITY', m, 3.32, .22, 0, .015, 's5kd', 'DejaVu Serif', 'bold'), .045); lay(lambda: n.text('BARBER SHOP', m, 2.86, .32, 0, .015, 's5kd', 'DejaVu Serif', 'bold'), .045)
        q.text('HAIRCUTS', .85, 3.05, .15, .72, .73, 's5txt', 'DejaVu Serif', 'bold')
    # shop: door at the west side, pale pier, window with papers; pole, bench
    one(n, .35, 3.55, .55, 2.45, .03, 's5bw', 2, 1, RM); n.face(3.75, 4.85, 0, 2.5, .03, 's5bw'); one(n, 3.9, 4.75, .02, 2.35, .04, 's5kc', 1, 1, DK)
    if not far: n.box(5.05, 5.2, 1.3, 1.95, .1, .25, 's5red'); n.box(1.0, 2.4, .38, .45, .55, .95, 's5brown'); n.box(1.0, 2.4, .6, .85, .5, .55, 's5brown'); [n.box(u, u + .06, 0, .6, .5, .95, 's5kc') for u in (1.0, 2.34)]

LANDMARKS = [
    LM('jiffylube_804e', 'Jiffy Lube, 804 East 400 South', (196., 423.), 1326.0, jiffy_all, 240, [(188., 415.), (204., 415.), (183., 423.), (209., 423.), (196., 431.)], 291856075),
    LM('sl_roasting', 'Salt Lake Roasting Company', (227.2, 427.5), 1326.5, roasting, 240, [(219., 418.), (219., 436.), (227., 411.), (227., 442.)], 292007606),
    dict(id='site_410s_900e', name='The building site at 410 South 900 East', at=(256., 434.), ground=1327.4, fn=lim(site410, 280), refs=[(x, z, G(x, z)) for x, z in ((236., 407.), (256., 407.), (276., 407.), (300., 407.), (326., 407.), (232., 445.), (280., 445.), (256., 459.))], outline=[[(235., 413.), (277., 413.), (277., 455.), (235., 455.)]], skip=[]),
    dict(id='townhouses_900e_400s', name='The new town houses at 900 East 400 South', at=(420., 429.), ground=1332.2, fn=lim(kensington, 290), refs=[(x, z, G(x, z)) for x, z in ((413., 412.), (413., 430.), (413., 446.), (428., 412.), (428., 440.), (455., 437.), (468., 437.))], outline=[[(415., 414.), (425.2, 414.), (425.2, 444.), (415., 444.)], [(456.5, 431.), (466., 431.), (466., 443.), (456.5, 443.)]], skip=[]),
    LM('anniversary_inn', 'Anniversary Inn, 460 South 1000 East', (606., 584.), 1349.7, inn, 270, [(618., 558.), (618., 575.), (618., 600.), (609., 552.), (600., 552.), (598., 570.), (590., 585.), (579., 600.), (590., 614.), (610., 614.)], 230129743),
    LM('house_1064e_500s', '1064 East 500 South', (816., 668.6), 1365.8, house1064, 230, [(812., 660.), (822., 660.), (806., 668.), (827., 668.), (815., 677.)], 504098953),
    LM('little_caesars_1080e', 'Little Caesars, 1080 East 500 South', (837.7, 676.), 1368.1, caesars, 240, [(832., 667.), (843., 667.), (848., 676.), (828., 676.), (837., 683.)], 504093477),
    LM('university_barber_shop', 'University Barber Shop, 1150 East 500 South', (1017., 665.), 1377.1, barber, 240, [(1015., 653.), (1020., 657.), (1010., 660.), (1010., 672.), (1024., 668.), (1016., 677.)], 455581797),
]
