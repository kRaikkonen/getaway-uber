# University of Utah, sixth part: HPER East, the Huntsman Basketball Facility, the two biology buildings.
# Plans: OSM; heights: lidar; faces: the walking tour "University of Utah Walking Tour" (3U1SIz1-w5c), looked at in the browser only, and Commons photographs.
from kit import *

class Loc:
    """A turned building's own frame: u along O->A, v to its right hand; r: a rectangle in the city's frame, w: its wall that looks to +u -u +v -v."""
    def __init__(s, O, A): l = math.hypot(A[0] - O[0], A[1] - O[1]); s.O = O; s.u = ((A[0] - O[0]) / l, (A[1] - O[1]) / l); s.v = (-s.u[1], s.u[0]); s.a = math.atan2(s.u[1], s.u[0])
    def p(s, a, c): return (s.O[0] + s.u[0] * a + s.v[0] * c, s.O[1] + s.u[1] * a + s.v[1] * c)
    def r(s, u0, v0, u1, v1): return cw([s.p(u0, v0), s.p(u1, v0), s.p(u1, v1), s.p(u0, v1)])
    def q(s, pts): return cw([s.p(*k) for k in pts])
    def w(s, b, u0, v0, u1, v1, d):
        c = dict(zip(('+u', '-u', '+v', '-v'), (((u1, v0), (u1, v1)), ((u0, v1), (u0, v0)), ((u1, v1), (u0, v1)), ((u0, v0), (u1, v0)))))[d]; return Wall(b, s.p(*c[0]), s.p(*c[1]))

# ---- HPER East: two gymnasium blocks and the low rooms behind. Tour 153:00 to 154:00 (the north-east side along the path, both ends of the yard): orange-red brick, a tan concrete band, a strip of upright concrete fins under it, plain corners.
#      The south-west side is unseen: brick and band, no openings.
mat('hpbrick', (.245, .105, .060), .9, 'brick', 1.7, grime=.3); mat('hpconc', (.330, .275, .195), .85, 'concrete', 3., grime=.35); mat('hpdark', (.060, .050, .040), .9, 'none', 9.); mat('hppv', (.018, .030, .046), .18, 'none', 9., course=1., block=1.7, joint=.035, js=-1.2, grime=0.)
H1 = Loc((2591.18, -3.88), (2612.73, 28.1))
def hper(b):
    b.m = 'hpbrick'; b.small = .5; b.floodf = None; G = H1; T = 6.55
    for a, c in ((0., 39.2), (67.2, 106.5)):
        for d in ('-v', '+u', '-u', '+v'):
            w = G.w(b, a, -.4, c, 35.8, d); L = w.L; lo = -.8 if d == '-v' or (d == '+u' and a < 1) or (d == '-u') else 3.; lo = 4.1 if d == '+v' else lo; e = 2.7
            if b.lod: w.face(0, L, lo, 4.3); w.face(0, L, 4.3, T, .06, 'hpconc'); continue
            w.face(0, L, lo, 4.25); w.box(0, e, 4.25, T, 0, .12, 'hpconc', top=0); w.box(L - e, L, 4.25, T, 0, .12, 'hpconc', top=0); w.box(e, L - e, 5.25, T, 0, .12, 'hpconc', top=0, sides=False); w.face(e, L - e, 4.25, 5.25, -.25, 'hpdark'); w.quad([(e, 4.25, -.25), (L - e, 4.25, -.25), (L - e, 4.25, 0), (e, 4.25, 0)], (0, 1, 0), 'hpconc')
            n = round((L - 2 * e) / .62)
            for k in range(n): u = e + (k + .5) * (L - 2 * e) / n; w.face(u - .09, u + .09, 4.25, 5.25, .1, 'hpconc'); [w.quad([(u + s * .09, 4.25, -.25), (u + s * .09, 4.25, .1), (u + s * .09, 5.25, .1), (u + s * .09, 5.25, -.25)], w.N(s, 0, 0), 'hpconc', None, None, .7) for s in (-1, 1)]
        q = G.r(a, -.4, c, 35.8); b.top(grow(q, .1), T, 'roofwhite')
        for v in (4., 13.5, 23.): r = [G.p(a + 4, v), G.p(c - 4, v), G.p(c - 4, v + 7.5), G.p(a + 4, v + 7.5)]; b.quad([(x, T + .7 + (.3 if i > 1 else 0), z) for i, (x, z) in enumerate(r)], (0, 1, 0), 'hppv')
    low = G.q([(39.2, 16.4), (67.2, 16.4), (67.2, 35.8), (106.2, 35.8), (106.2, 52.7), (60.4, 52.7), (60.4, 43.1), (46.3, 43.1), (46.3, 52.5), (1.3, 52.5), (1.3, 35.8), (39.2, 35.8)])
    for w in b.walls(low): w.face(0, w.L, -.8, 3.15); w.face(0, w.L, 3.15, 4.3, .08, 'hpconc')
    b.top(low, 4.28, 'roofwhite')
    for r in ((41.5, 19., 50., 24.), (4., 40., 38., 43.), (4., 46., 38., 49.), (70., 40., 100., 43.), (70., 46., 100., 49.)): b.quad([(x, 5., z) for x, z in G.r(*r)], (0, 1, 0), 'hppv')
    w = G.w(b, 39.2, -.4, 67.2, 16.4, '+v'); b.extrude(G.r(41.6, 2., 65., 2.35), -.8, 2.7, 'hpbrick', 'hpconc')           # the yard's wall

# ---- Jon M. and Karen Huntsman Basketball Facility. Tour 151:25 to 152:50: the south-east side with its name and the basketball, the glass corner, the offices with three bands of teal glass to the south, the glass end by HPER East.
#      The north-west and south-west sides are unseen and stay plain.
mat('hbbrick', (.165, .082, .062), .9, 'brick', 1.7, course=.4, block=.8, joint=.012, js=.3, grime=.25); mat('hbsteel', (.50, .50, .49), .4, 'metal', 2.4, grime=.1); mat('hbdark', (.030, .032, .034), .4, 'metal', 2.4, grime=.1); mat('hbletter', (.62, .62, .60), .4, 'none', 9.)
HB = dict(frame=(.10, .12, .12), glass=(.34, .60, .60), mirror=.28, fw=.06, room=0, lit=.6, cool=.6, blinds=.1); H2 = Loc((2649.42, 85.2), (2655.66, 94.51))
def basketball(b):
    b.m = 'hbbrick'; b.small = .6; b.floodf = lambda x, y, z, n: .05 if y < 6 else .02; G = H2; g = lambda w, h, **k: Pat(w, h, .02, None, .02, None, .06, 0, 1, 1, **{**HB, **k})
    # the long strip with the glass end
    S = (-.1, -.4, 12.7, 69.4)
    w = G.w(b, *S, '-u'); w.face(0, w.L, -1., 15.5); w = G.w(b, *S, '+v'); w.face(0, w.L, -1., 15.5); w = G.w(b, *S, '+u'); w.face(0, w.L - 6.9, 9., 15.5); w.face(0, 8., -1., 15.5)
    u0, u1 = w.L - 6.9, w.L; w.face(u0, u1, .9, 15.0, .02, 'hbdark', g(1.72, 2.35), 4, 6); w.face(u0, u1, 15., 15.5, .02, 'hbsteel'); e = G.w(b, *S, '-v'); e.face(0, e.L, .9, 15., .02, 'hbdark', g(1.83, 2.35), 7, 6); e.face(0, e.L, 15., 15.5, .02, 'hbsteel')
    for q, c, d in ((w, u0, u1), (e, 0, e.L)):
        q.face(c, d, -1., .9, .02, 'hbsteel')
        if not b.lod:
            for y in (5.6, 8.0, 10.3, 12.7, 15.1): q.box(c - .02, d + (.45 if q is w else .0), y, y + .12, .02, .5, 'hbdark')
            for y in (3.25, ): q.box(c, d, y, y + .5, .02, .16, 'hbsteel')
    if not b.lod: w.face(u0 + 1.6, u0 + 5.2, 1.0, 3.2, .05, 'hbdark', g(1.8, 2.2, fw=.14, frame=(.5, .5, .49), room=3), 2, 1)
    b.top(G.r(*S), 15.3, 'roofwhite')
    # the court: name, ball, glass corner; two tall slots
    C = (12.7, 6.6, 45., 38.); w = G.w(b, *C, '+u'); L = w.L; gl = L - 5.2; T = 9.35
    H = [Hole(4.2, .9, .95, 5.3, 0, .2, g(.95, 2.65)), Hole(12.4, .9, 1.35, 5.6, 0, .2, g(1.35, 2.8))]
    w.holes(0, gl, -1., T, H) if not b.lod else w.face(0, gl, -1., T); w.box(-.02, gl, T - .12, T, -.3, .06, 'hbsteel', always=True)
    n = G.w(b, *C, '-v'); n.face(5.2, n.L, 1., T); n.face(5.2, n.L, -1., 1.); n.box(5.2, n.L, T - .12, T, -.3, .06, 'hbsteel')
    for q, c, d in ((w, gl, L), (n, 0, 5.2)):
        q.face(c, d, .1, T, .02, 'hbsteel', g(2.6, 1.85, fw=.05), 2, 5); q.face(c, d, -1., .1, .02, 'hbsteel')
        if not b.lod: [q.box(c, d, y - .05, y + .05, .02, .14, 'hbletter') for y in (1.95, 3.8, 5.65, 7.5, 9.3)]; q.box(c - .06 if q is w else d - .06, c + .06 if q is w else d + .06, .1, T, .02, .14, 'hbletter')
    b.top(G.r(*C), T - .15, 'roofwhite')
    if not b.lod:
        c0 = gl - .15; w.text('JON M. AND KAREN HUNTSMAN', c0 - 6.55, 7.6, .42, .03, .1, 'hbletter', 'DejaVu Sans', 'bold'); w.text('BASKETBALL FACILITY', c0 - 6.45, 6.75, .66, .03, .1, 'hbletter', 'DejaVu Sans', 'bold')
        def arc(cu, cv, r, a0, a1, n=14, t=.09):
            P = lambda q: [(cu + q * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cv + q * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]; P = P if a1 > a0 else P; w.band(P(r - t), P(r + t), .1, 'hbletter')
        cu, cv, R = c0 - .1, 5.55, 2.4; arc(cu, cv, R, 92, 268, 22); arc(cu + .2, cv + R * 1.05, R * .85, 205, 262, 10); arc(cu + .2, cv - R * 1.05, R * .85, 98, 155, 10)
        w.quad([(cu - R, cv + .09, .1), (cu, cv + .09, .1), (cu, cv - .09, .1), (cu - R, cv - .09, .1)], w.N(), 'hbletter')
    # the middle, the stair tower
    b.extrude(G.q([(12.7, 26.), (25.7, 26.), (25.7, 46.), (25.7, 61.9), (12.7, 61.9)]), 0, 14.7, 'hbbrick', 'roofwhite'); b.extrude(G.r(7.4, 46., 20.3, 59.), 14.6, 19.3, 'hbbrick', 'roofwhite')
    # the offices: bands of glass that stand out round the south-east side, dark galleries between them
    W = (25.7, 44.6, 50.6, 61.9); w = G.w(b, *W, '+v'); w.face(0, w.L, -1., 15.1); w = G.w(b, *W, '-v'); w.face(0, w.L - 0., 8.8, 15.1); b.extrude(G.r(44.9, 38., 50.6, 44.6), -1, 15.1, 'hbbrick', None); b.top(G.q([(25.7, 44.6), (44.9, 44.6), (44.9, 38.), (50.6, 38.), (50.6, 61.9), (25.7, 61.9)]), 14.1, 'roofwhite')
    B2 = (45.2, 38.2, 52.6, 62.2); w = G.w(b, 25.7, 38., 50.6, 61.9, '+u'); w.face(0, w.L, -1., 3.4); w.face(0, w.L, 3.4, 15.1, 0, 'hbdark', g(1.6, 3.9, fw=.1, y0=0) if False else Pat(1.6, 3.9, .05, None, .3, 3.2, .06, 0, 1, 1, **HB), 15, 3)
    for y0, y1 in ((3.4, 5.5), (7.2, 9.6), (11.6, 15.1)):
        for d in ('+u', '-v', '+v'):
            q = G.w(b, *B2, d); L = q.L; a, c = (0, L) if d == '+u' else ((0, 5.6) if d == '-v' else (L - 5.6, L)); q.face(a, c, y0, y1, 0, 'hbdark', g(1.6, (y1 - y0) / 2, fw=.05), None, 1 if y1 - y0 < 3 else 2); q.box(a, c, y0 - .02, y0 + .12, -.05, .08, 'hbdark')
        P = G.r(47., 38.2, 52.6, 62.2); b.top(P, y1, 'hbdark'); b.top(P, y0, 'hbsteel', down=True)

# ---- Aline Wilmont Skaggs Biology Building with its round pavilion and the bridge to South Biology. Tour 11:04 to 12:35; "2000x1333-Campus-Biology-Spring-A.jpg" (Max Acee, CC BY-SA 4.0: bridge, and the south-west tower with brick panels in a frame of cream concrete).
#      The north and east sides are unseen: the frame and the windows of the south side repeated.
mat('skframe', (.400, .345, .265), .85, 'concrete', 3., grime=.3); mat('skbrick', (.265, .125, .085), .9, 'brick', 1.7, grime=.3); mat('skwhite', (.560, .570, .570), .45, 'metal', 3., course=60., block=2.3, joint=.015, js=.4, grime=.15); mat('sksill', (.420, .390, .270), .85, 'concrete', 3., grime=.3); mat('sksilver', (.330, .350, .370), .4, 'metal', 2.4, course=1.4, block=1.5, joint=.02, js=.5, grime=.15); mat('skcol', (.330, .300, .245), .85, 'concrete', 3., grime=.3)
SK = dict(frame=(.45, .46, .46), glass=(.28, .42, .58), mirror=.22, fw=.08, room=0, lit=.5, cool=.6, blinds=.3); SD = dict(frame=(.40, .39, .34), glass=(.30, .34, .34), mirror=.16, fw=.08, room=3, lit=1., cool=.4, blinds=0.); ST = dict(frame=(.42, .42, .40), glass=(.10, .62, .62), mirror=.12, fw=.07, room=2, lit=.9, cool=.6, blinds=0.)
SKP = [(1776.8, 85.3), (1770.2, 85.3), (1770.2, 80.45), (1772.3, 80.45), (1772.3, 61.7), (1769.4, 61.7), (1770.07, 55.4), (1767.44, 54.9), (1769.27, 48.9), (1766.87, 47.9), (1769.79, 42.3), (1767.56, 40.9), (1770.3, 37.15), (1773.6, 33.85), (1776.9, 31.3), (1780.5, 29.2), (1784.3, 27.6), (1786.6, 27.9), (1797.6, 30.2), (1797.6, 76.), (1776.8, 76.)]
def skaggsbio(b):
    b.m = 'skbrick'; b.small = .6; b.floodf = None; T = 18.9; f0 = 4.7; h = (T - .5 - f0) / 4
    def lab(w, piers, lo=-1., skip0=0.):
        L = w.L; e = sorted(piers)
        w.face(0, L, lo, .5, 0, 'skframe'); w.face(0, L, .5, 3.9, -.0, 'skframe', Pat(2.5, 3.4, .1, 2.4, .1, None, .3, 0, 2, 1, **SD)); w.face(0, L, 3.9, f0, 0, 'skframe'); w.face(0, L, f0, T - .5, 0, 'skbrick', Pat(5., h, .6, 4.4, .75, h - .45, .22, 0, 3, 2, **SK), max(1, round(L / 5.)), 4); w.face(0, L, T - .5, T, 0, 'skframe')
        if b.lod: return
        n = max(1, round(L / 5.))
        for k in range(5): w.box(0, L, f0 + h * k - .18, f0 + h * k + .22, 0, .1, 'skframe', sides=False)
        for k in range(n + 1): u = min(max(L * k / n, .3), L - .3); w.box(u - .3, u + .3, f0, T - .1, 0, .16, 'skframe', bottom=False)
    X0, X1, Z0, Z1 = 1797.4, 1822., 15.7, 89.6
    for d in 'nesw':
        w = b.side(X0, Z0, X1, Z1, d); lab(w, [])
    b.top(rect(X0, Z0, X1, Z1), T, 'roofwhite'); w = b.side(X0, Z0, X1, Z1, 'e')
    for q in ((1795.9, 14.3, 1800.7, 16.), (1818.3, 14.3, 1823.3, 17.4), (1820.5, 25.7, 1823.3, 30.9), (1820.5, 48.4, 1823.3, 56.5), (1820.5, 74.3, 1823.3, 79.2), (1818.3, 87.8, 1823.3, 90.9), (1795.8, 88.5, 1800.7, 90.9)):
        for w in b.walls(rect(*q)): w.face(0, w.L, -1., T, 0, 'skframe', Pat(w.L, T + 1., w.L / 2 - .9, w.L / 2 + .9, f0 + 1.6, T - .2, .2, 0, 2, 8, **SK) if w.L > 4 else None, 1, 1)
        b.top(rect(*q), T, 'skframe')
    b.extrude(rect(1791.8, 26.6, 1800.7, 29.9), 0, 21., 'skframe', 'roofwhite'); b.extrude(rect(1800.8, 36.1, 1815.9, 68.6), T, 23.4, 'sksilver', 'roofwhite')
    for z in () if b.lod else (42.6, 62.2): b.lathe(1810.6, z, [(.75, 23.), (.75, 27.4)], 'steel', 10)
    # the south-west tower
    for w in b.walls(rect(1776.8, 76.2, 1797.4, 90.6)): lab(w, [])
    b.top(rect(1776.8, 76.2, 1797.4, 90.6), T, 'roofwhite')
    # the round pavilion: cream sill, tall dark glass, a white metal band
    for w in b.walls(SKP if not b.lod else SKP[::2]):
        if w.L < .4: continue
        w.face(0, w.L, -1., .75, 0, 'sksill') if not b.lod or w.L > 3 else None; w.face(0, w.L, .75, 3.15, -.05, 'skwhite', Pat(1.45, 2.4, .02, None, .02, None, .06, 0, 1, 1, **SD)); w.face(0, w.L, 3.15, 5.05, .1, 'skwhite')
        if not b.lod: w.quad([(0, 3.15, -.05), (w.L, 3.15, -.05), (w.L, 3.15, .1), (0, 3.15, .1)], (0, -1, 0), 'skwhite')
    b.top(SKP, 5., 'roofwhite'); D = [(1797.7, 50.6), (1794.8, 50.6), (1787.7, 62.9), (1784., 61.), (1780.7, 58.5), (1778.1, 55.2), (1776.3, 51.5), (1775.4, 47.4), (1775.4, 43.), (1776.4, 38.8), (1778.3, 34.9), (1781.2, 31.5), (1784.7, 28.9), (1788.8, 27.2), (1791.8, 26.6), (1797.7, 29.9)]
    for w in b.walls(D): w.face(0, w.L, 4.9, 7.6, 0, 'skbrick'); w.face(0, w.L, 7.6, 8.1, .06, 'skwhite')
    b.top(D, 8., 'roofwhite')
    # the bridge
    x0, x1, z0, z1 = 1746.4, 1776.8, 80.5, 85.3
    for d in 'ns':
        w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, 4.35, 5.35, .06, 'sksilver' if d == 's' else 'skwhite'); w.face(0, w.L, 5.35, 7.65, 0, 'skwhite', Pat(1.15, 2.3, .02, None, .02, None, .05, 0, 1, 1, **ST)); w.face(0, w.L, 7.65, 8.75, .06, 'sksilver' if d == 's' else 'skwhite')
        for x in () if b.lod else (1751.5, 1761.9, 1772.2): X, _, Z = w.p(x - x0 if d == 's' else x1 - x, 0, .1); b.lathe(X, Z, [(.45, -1.), (.45, 7.7)], 'skcol', 12)
    b.top(rect(x0, z0, x1, z1), 8.7, 'roofwhite'); b.top(rect(x0, z0, x1, z1), 4.35, 'skcol', down=True, ao=.7)

# ---- South Biology. Tour 9:45 to 11:52 (north-west corner from afar, the south-east side close by): brick fields between cream concrete fins, slits of dark glass beside them, an attic of upright white ribs, a walkway with a black railing over the dark basement.
mat('sbbrick', (.215, .098, .070), .9, 'brick', 1.7, grime=.3); mat('sbfin', (.440, .405, .335), .85, 'concrete', 3., grime=.35); mat('sbattic', (.560, .555, .530), .7, 'plaster', 3., grime=.3); mat('sbbase', (.090, .078, .066), .9, 'concrete', 3., grime=.4)
def southbio(b):
    b.m = 'sbbrick'; b.small = .6; b.floodf = None; q = rect(1701.2, 42.1, 1745.9, 108.7); o = rect(1699.3, 40.2, 1747.7, 110.6); f, T0, T = 1.7, 9.2, 12.45; g = dict(frame=(.05, .045, .04), glass=(.42, .48, .50), mirror=.13, fw=.06, room=0, lit=.4, blinds=.5)
    for w in b.walls(q):
        L = w.L; n = round(L / 3.72); c = L / n; w.face(0, L, -2., f, -.4, 'sbbase', Pat(c, f + 2., .5, c - .5, 2.2, 3.3, .1, 0, 2, 1, **g), n, 1); w.face(0, L, f, T0, 0, 'sbbrick', Pat(c, T0 - f, .28, .95, .05, None, .15, 0, 1, 2, **g), n, 1)
        if b.lod: continue
        for k in range(n + 1): w.box(c * k - .17, c * k + .17, f, T0, 0, .75, 'sbfin', top=0, bottom=False)
    for w in b.walls(o):
        L = w.L; w.face(0, L, T0, T, 0, 'sbattic'); w.quad([(0, T0, -1.9), (L, T0, -1.9), (L, T0, 0), (0, T0, 0)], (0, -1, 0), 'sbfin', None, None, .6); w.box(0, L, f - .35, f, -1.95, -.05, 'sbfin', always=True)
        if b.lod: continue
        n = round(L / 1.24)
        for k in range(n): u = L * (k + .5) / n; w.box(u - .42, u + .42, T0 - .12, T + .05, 0, .16, 'sbattic', bottom=True, top=0)
        w.box(0, L, f + 1.02, f + 1.07, -.2, -.15, 'txblack' if 'txblack' in MAT else 'dark', bottom=False); w.box(0, L, f + .1, f + .14, -.2, -.15, 'dark', bottom=False); m = round(L / 1.1)
        for k in range(m + 1): u = L * k / m; w.quad([(u - .02, f, -.17), (u + .02, f, -.17), (u + .02, f + 1.02, -.17), (u - .02, f + 1.02, -.17)], w.N(), 'dark')
    i = rect(1701.4, 42.3, 1745.7, 108.5)
    for w in b.walls(i): w.quad([(0, 9.85, 0), (w.L, 9.85, 0), (w.L, T, 0), (0, T, 0)], w.N(0, 0, -1), 'sbattic')
    for w in b.walls(o): w.quad([(0, T, -2.05), (w.L, T, -2.05), (w.L, T, .0), (0, T, .0)], (0, 1, 0), 'sbattic')
    b.top(i, 9.85, 'roof'); b.extrude(rect(1707., 47., 1712.4, 88.), 9.8, 12.4, 'machine', 'roofwhite'); b.extrude(rect(1720.4, 88.2, 1730.3, 96.7), 9.8, 14.5, 'machine', 'roofwhite')
    for z0, z1 in ((44., 50.7), (53., 59.7), (66.5, 72.9), (75.4, 81.8)): b.gableroof(1712.6, z0, 1743.5, z1, 12.1, .9, 'x', 'roofwhite', 'machine'); [b.side(1712.6, z0, 1743.5, z1, d).face(0, 30.9, 9.8, 12.1, 0, 'machine') for d in 'ns']; b.side(1712.6, z0, 1743.5, z1, 'e').face(0, z1 - z0, 9.8, 12.1, 0, 'machine')

LANDMARKS = [
    dict(id='hper_east', name='HPER East', at=(2598., 52.), ground=1463.4, fn=hper, flood=(1., .84, .62), refs=[(2602, 6, 1463.3)], skip=[33633402], outline=[H1.r(0, -.4, 106.4, 52.7)]),
    dict(id='huntsman_basketball', name='Jon M. and Karen Huntsman Basketball Facility', at=(2630., 124.), ground=1463.4, fn=basketball, flood=(1., .86, .66), refs=[(2664, 140, 1463.4)], skip=[751629858], outline=[H2.r(-.1, -.4, 12.7, 69.4), H2.r(12.7, 6.6, 45., 62.), H2.r(45., 38., 52.6, 62.2)]),
    dict(id='skaggs_biology', name='Aline Wilmont Skaggs Biology Building', at=(1790., 55.), ground=1423.5, fn=skaggsbio, flood=(1., .86, .66), refs=[(1765, 70, 1423.4)], skip=[33633176, 1549999570, 1549999571, 1549999578, 1549999580, 1549999581, 1549999582, 1549999590, 1549999591, 1549999592], clear=[rect(1747.9, 80., 1777., 85.8)], outline=[rect(1770., 27., 1823.4, 91.)]),
    dict(id='south_biology', name='South Biology Building', at=(1723.5, 75.4), ground=1422.6, fn=southbio, flood=(1., .84, .62), refs=[(1751, 60, 1423.)], skip=[33632683], outline=[rect(1699.3, 40.2, 1747.7, 110.6)]),
]
