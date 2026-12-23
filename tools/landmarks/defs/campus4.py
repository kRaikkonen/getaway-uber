# University of Utah, fourth part: the block between the law school and Pioneer Theatre, the chemistry buildings, the halls of Presidents Circle.
# Plans: OSM; heights: lidar; faces: Commons photographs and driving / walking videos, looked at in the browser only.
from kit import *
from campus3 import BLOCKU                                                      # brings csconc, csred, cswhite along

# ---- John & Marcia Price Theatre Arts Building, 332 S 1400 East, once the law school. "S.J. Quinney College of Law 1.jpg" and "... 2.jpg" (Mx. Granger, CC0: the west front, still with the old name)
#      and the drive "Driving Around Salt Lake City and The University of Utah", 51:30 to 51:44 (west front, name, a little of the north side). OSM's parts give the recesses of the glass.
#      Unseen: the east side (OSM: glass below, brick above), the south end but for its corner (the west side's panels repeated).
mat('prbrick', (.185, .098, .066), .9, 'brick', 1.7, grime=.3); mat('prpale', (.43, .41, .355), .8, 'plaster', 3., grime=.3); mat('prfascia', (.052, .056, .062), .5, 'metal', 3., grime=.2); mat('prcol', (.41, .39, .335), .75, 'none', 9., grime=.3)
mat('prcream', (.56, .51, .40), .85, 'brick', 1.7, grime=.3); mat('prletter', (.045, .030, .024), .5, 'none', 9.)
PR = dict(frame=(.045, .043, .040), glass=(.46, .56, .56), mirror=.17, fw=.07, room=3, lit=1., cool=.4, blinds=0.)
mat('prmetal', (.40, .395, .37), .5, 'metal', 2.4, course=60., block=.32, joint=.04, js=.5, grime=.2)
def price(b):
    b.m = 'prbrick'; b.small = .5; b.floodf = lambda x, y, z, n: .05 if y < 3.6 else .01; F, S = .3, 3.55; x0, x1 = 1512.62, 1547.92; xg, xe = 1514.85, 1544.38; za, zb, zc, zd = 195.52, 210.87, 242.26, 284.83
    glass = Pat(1.24, 2.5, .03, None, .03, None, .06, 0, 1, 1, **PR); trans = Pat(1.24, .7, .03, None, .03, None, .06, 0, 1, 1, **PR)
    def glaze(w, u0, u1, o=0.): n = max(1, round((u1 - u0) / 1.24)); w.face(u0, u1, F, F + 2.5, o, 'prfascia', glass, n, 1); w.face(u0, u1, F + 2.5, S, o, 'prfascia', trans, n, 1)
    def rim(w, y, u0=None, u1=None): u0, u1 = -.02 if u0 is None else u0, w.L + .02 if u1 is None else u1; w.box(u0, u1, y - .6, y - .4, -.2, .03, 'prpale', bottom=False, always=True); w.box(u0, u1, y - .4, y, -.3, .12, 'prfascia', always=True)
    # the solid north part
    for d in 'wns':
        w = b.side(x0, za, x1 if d != 's' else xg, zb, d); L = w.L; w.face(0, L, -1.2, .05, -.08, 'csconc'); hs = []
        if d == 'n': hs = [Hole(L - u, 1.35, 1.35, 1.7, 0, .14, Pat(1.35, 1.7, .05, 1.3, .05, 1.65, .05, 0, 1, 1, **{**PR, 'frame': (.55, .55, .53), 'fw': .08, 'room': 0, 'lit': .4, 'blinds': .4}), 'prpale') for u in (2.4, 14.5, 21.5, 28.5)]
        w.holes(0, L, .05, 3.55, hs, 'prbrick'); w.quad([(0, .05, -.08), (L, .05, -.08), (L, .05, 0), (0, .05, 0)], (0, -1, 0), 'prbrick', None, None, .6)
        if d != 's': rim(w, 4.15)
        if d == 'w': w.text('JOHN & MARCIA PRICE', 12.1, 2.35, .3, .02, .07, 'prletter', 'DejaVu Serif', 'normal'); w.text('THEATRE ARTS BUILDING', 11.85, 1.8, .3, .02, .07, 'prletter', 'DejaVu Serif', 'normal')
    w = b.side(x0, za, x1, 214.03, 'e'); w.face(0, w.L, -.2, 3.55, 0, 'prbrick'); rim(w, 4.15)
    # the glazed hall behind the round columns, the lower roof
    b.top([(x0, za), (x1, za), (x1, zc), (x0, zc)], 4.12, 'roofwhite')
    w = b.side(xg, zb, x1, zd, 'w'); L = w.L; e0, e1 = 236. - zb, 240.9 - zb; glaze(w, 0, e0); glaze(w, e1, L); D = {**PR, 'frame': (.30, .30, .29)}
    w.face(e0, e1, F, F + 2.4, .02, 'prfascia', Pat((e1 - e0) / 4, 2.4, .05, None, .12, 2.36, .06, 0, 1, 1, **{**D, 'fw': .1}), 4, 1); w.face(e0, e1, F + 2.4, S, .02, 'prfascia', Pat((e1 - e0) / 4, .85, .05, None, .03, None, .06, 0, 1, 1, **D), 4, 1)
    b.quad([(x0, S, zb), (xg, S, zb), (xg, S, zd), (x0, S, zd)], (0, -1, 0), 'prpale', None, None, .75); b.quad([(x0, F, zb), (xg, F, zb), (xg, F, zd), (x0, F, zd)], (0, 1, 0), 'csconc')
    w = b.side(x0, zb, x1, zd, 'w'); w.face(0, w.L, -1.2, F, 0, 'csconc'); rim(w, 4.15, 0, zc - zb)
    cols = [zb + 1.2 + k * 6.05 for k in range(5)] + [zc + .35 + k * (zd - zc - .7) / 7 for k in range(8)]
    for z in cols: b.lathe(x0 + .3, z, [(.21, F), (.21, S)], 'prcol', 14 if not b.lod else 5)
    n0 = len(b.P)
    for k in range(5): b.box(x0 - .17 - .34 * k, -1.2, 238.4, .35, 1.2 + F - .22 * (k + 1), 7.4, 'csconc')
    for z in (234.6, 238.4, 242.2):
        if not b.lod: b.bar((x0 + .1, F + .9, z), (x0 - 1.75, F - .25, z), .025, 'machine'); b.bar((x0 + .1, F, z), (x0 + .1, F + .9, z), .025, 'machine'); b.bar((x0 - 1.7, -1., z), (x0 - 1.7, F - .23, z), .025, 'machine')
    b.free.append((n0, len(b.P)))
    w = b.side(x0, 214.03, x1, zc, 'e'); glaze(w, 0, w.L); rim(w, 4.15); w.face(0, w.L, -.3, F, 0, 'csconc')
    w = b.side(xg, zc, xe, zd, 'e'); glaze(w, 0, w.L); w.face(0, w.L, -.3, F, 0, 'csconc'); b.quad([(xe, S, zc), (x1, S, zc), (x1, S, zd), (xe, S, zd)], (0, -1, 0), 'prpale', None, None, .7); w = b.side(x0, zc - .02, x1, zd, 'n'); w.face(0, x1 - xe, -.3, S, 0, 'prpale')
    for k in range(8): b.lathe(x1 - .3, zc + .35 + k * (zd - zc - .7) / 7, [(.21, -.3), (.21, S)], 'prcol', 14 if not b.lod else 5)
    w = b.side(xg, zc, xe, zd, 's'); glaze(w, 0, w.L, -.05); w.face(0, w.L, -1., F, 0, 'csconc')
    # the storey above: brick panels, tall slots of glass between them
    for d in 'wnse':
        w = b.side(x0, zc, x1, zd, d); L = w.L; n = 14 if d in 'we' else 12; s = .72; p = (L - (n - 1) * s) / n; y0, y1 = 3.95, 7.4
        if d != 'n': w.box(-.02, L + .02, S, y0, -.3, .02, 'prpale', always=True)
        else: y0 = 4.12
        if b.lod: w.face(0, L, y0, y1, 0, 'prbrick', Pat(p + s, y1 - y0, p / 2 + s / 2 - .35, p / 2 + s / 2 + .35, .02, None, .2, 0, 1, 1, **{**PR, 'room': 0}), n, 1)
        else:
            w.face(0, L, y0, y1, -.28, 'prfascia', Pat(s, y1 - y0, .0, None, .0, None, .02, 0, 1, 1, **{**PR, 'room': 0, 'lit': .5, 'blinds': .5, 'frame': (.36, .35, .32), 'fw': .05}), round(L / (s + p)) and max(1, round(L / .78)), 1)
            for k in range(n): u = k * (p + s); w.box(u, u + p, y0, y1, -.28, .05, 'prbrick', 0, bottom=d != 'n')
        rim(w, 8.15); w.box(-.02, L + .02, 7.38, 7.56, -.28, .03, 'prpale', bottom=True, always=True)
    b.top(rect(x0, zc, x1, zd), 8.1, 'roofwhite')
    for w in b.walls(rect(1523.35, 210.9, 1539.4, 234.)): w.face(0, w.L, 4.1, 5.15, 0, 'prbrick', Pat(2.9, 1.05, 1.0, 1.9, .35, .85, .1, 0, 1, 1, **{**PR, 'room': 0})); w.box(0, w.L, 5.15, 5.6, -.2, .08, 'prpale', always=True)
    b.top(rect(1523.35, 210.9, 1539.4, 234.), 5.55, 'roofwhite'); b.extrude(rect(1520.8, 254.9, 1533.3, 263.3), 8.1, 11.1, 'prmetal', 'roofwhite')
    q = rect(1533.3, 255.2, 1541.6, 263.3)
    for w in b.walls(q): w.box(0, w.L, 8.1, 10.9, -.2, 0, 'prcream', always=True); w.quad([(w.L, 8.1, -.2), (0, 8.1, -.2), (0, 10.9, -.2), (w.L, 10.9, -.2)], w.N(0, 0, -1), 'prcream')
    if not b.lod:
        for x, z, a, h, c in ((1537.6, 259.3, 4.6, 1.6, 3.), (1538.8, 266., 1.2, .8, 1.4), (1538.8, 270.4, 1.4, .9, 1.6), (1538.8, 275.2, 1.2, .8, 1.4), (1532., 239., 7., .35, 3.6)): b.box(x, 8.1 if z > 243 else 4.1, z, a, h, c, 'machine')

# ---- The solar carport in the car park behind. Walking tour, 5:30 to 5:54: the south end and the underside. Rise, slope and edges from the lidar; the posts' rows are read off the video (about 1 m).
mat('cppv', (.018, .030, .046), .18, 'none', 9., course=1.02, block=1.7, joint=.035, js=-1.2, grime=0.); mat('cpsteel', (.50, .50, .49), .45, 'metal', 2.4, grime=.15); mat('cpunder', (.26, .265, .27), .6, 'metal', 1.6, course=60., block=.34, joint=.05, js=.4, grime=.2)
def carport(b):
    b.m = 'cpsteel'; b.small = .3; b.floodf = None; xa, xb, z0, z1 = 1598.1, 1610.35, 227.25, 281.85
    h = lambda x, z: 3.78 + (x - xa) * .159 - (z - z0) * .0065
    A, C, D, E = (xa, z0), (xb, z0), (xb, z1), (xa, z1); up = lambda q, o: (q[0], h(*q) + o, q[1])
    b.quad([up(A, .2), up(C, .2), up(D, .2), up(E, .2)], (-.157, .987, .006), 'cppv', None, [(0, 0), (12.3, 0), (12.3, 54.6), (0, 54.6)]); b.quad([up(E, .0), up(D, .0), up(C, .0), up(A, .0)], (.157, -.987, -.006), 'cpunder', None, [(0, 0), (12.3, 0), (12.3, 54.6), (0, 54.6)], .7)
    for p, q in ((A, C), (C, D), (D, E), (E, A)): nx, nz = q[1] - p[1], -(q[0] - p[0]); l = math.hypot(nx, nz); b.quad([up(q, -.03), up(p, -.03), up(p, .24), up(q, .24)], (nx / l, 0, nz / l), 'cpsteel')
    for k in range(10):                                                          # about ten posts a row are seen; their even spacing of 5.5 m is an estimate
        z = z0 + 2.55 + k * 5.5
        for x in (1600.9, 1606.4): b.box(x, -.9, z, .28, h(x, z) + .9 - .42, .28, 'cpsteel')
        p, q = (xa + .3, h(xa + .3, z) - .3, z), (xb - .3, h(xb - .3, z) - .3, z)
        for o in (-.09, .09): b.quad([(p[0], p[1] - .14, z + o), (q[0], q[1] - .14, z + o), (q[0], q[1] + .16, z + o), (p[0], p[1] + .16, z + o)], (0, 0, 1 if o > 0 else -1), 'cpsteel')
        b.quad([(p[0], p[1] - .14, z - .09), (q[0], q[1] - .14, z - .09), (q[0], q[1] - .14, z + .09), (p[0], p[1] - .14, z + .09)], (0, -1, 0), 'cpsteel', None, None, .8)
    if not b.lod:
        for k in range(6): x = xa + .9 + k * 2.1; b.bar((x, h(x, z0) - .08, z0 + .1), (x, h(x, z1) - .08, z1 - .1), .06, 'cpsteel')

LANDMARKS = [
    dict(id='price_theatre_arts', name='Price Theatre Arts Building', at=(1530., 240.), ground=1408.5, fn=price, flood=(1., .84, .62), refs=[(1509.5, 240, 1407.7), (1530, 288, 1408.6), (1551, 250, 1408.7)], skip=[33633000, *range(1322608640, 1322608647)], clear=[rect(1511.6, 194.6, 1547.95, 285.8)], outline=[rect(1512.6, 195.5, 1547.9, 284.8)]),
    dict(id='solar_carport', name='Solar carport', at=(1604., 254.), ground=1412.5, fn=carport, flood=(1., .86, .66), refs=[(1596, 254, 1412.1), (1612, 254, 1413.0)], skip=[1276173094], clear=[rect(1597., 226.4, 1611., 282.6)], outline=[rect(1597.4, 226.8, 1609.6, 281.8)]),
]
