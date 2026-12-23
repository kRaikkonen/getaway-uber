# Fort Douglas: the ten officers' double houses round Officers Circle, the Post Chapel, the Officers' Club.
# Plans: OSM; heights: lidar.
from kit import *
from campus6 import Loc

mat('fdstone', (.205, .118, .078), .95, 'stone', 2.0, grime=.35, var=.3, alt=(.170, .100, .068)); mat('fdred', (.225, .108, .070), .95, 'stone', 2.0, grime=.3, var=.3, alt=(.190, .090, .058)); mat('fdwhite', (.600, .590, .560), .6, 'plaster', 3., grime=.2); mat('fdroof', (.115, .112, .108), .9, 'slate', 2.2, var=.3); mat('fdshingle', (.200, .165, .130), .92, 'slate', 2.2, var=.35)
mat('ocshut', (.36, .33, .27), .6, 'metal', 2.4, course=.1, block=60., joint=.02, js=.5, grime=.15); mat('ocglass', (.52, .54, .55), .35, 'none', 9., grime=.1); mat('fdmetal', (.135, .135, .135), .45, 'metal', 2.4, course=60., block=.45, joint=.03, js=.6, grime=.2); mat('fdchim', (.235, .095, .065), .9, 'brick', 1.7, grime=.4); mat('fddoor', (.330, .300, .250), .6, 'wood', 2., grime=.2); mat('fdlintel', (.310, .190, .125), .9, 'plaster', 2., grime=.3)
FD = dict(frame=(.56, .55, .52), glass=(.40, .48, .52), mirror=.15, fw=.06, room=1, lit=.4, cool=.05, blinds=.5)
def win(u, y, w, h, px=2, py=3, arch=0): return Hole(u, y, w, h, arch, .18, Pat(w, h, 0, None, 0, None, .04, 0, px, py, **FD), 'fdlintel', None, (.12, .16, .07), seg=5)
def barge(b, w, u0, u1, v0, h, o, king=True, m='fdwhite', d=.32):
    """White barge boards on a gable, a king post with its finial."""
    if b.lod: return
    mid = (u0 + u1) / 2; k = h / (mid - u0)
    for s, a in ((1, u0 - .35), (-1, u1 + .35)):
        y0 = v0 - .35 * k; w.quad([(a, y0 - d, o), (mid, v0 + h - d, o), (mid, v0 + h, o), (a, y0, o)], w.N(), m); w.quad([(a, y0 - d, o - .12), (mid, v0 + h - d, o - .12), (mid, v0 + h - d, o), (a, y0 - d, o)], w.N(s * k, -1, 0), m, None, None, .8)
    if king: w.box(mid - .1, mid + .1, v0 + h - 1.5, v0 + h + .25, o - .05, o + .1, m); p = w.p(mid, v0 + h, o - .1); b.lathe(p[0], p[2], [(.1, v0 + h), (.16, v0 + h + .2), (.09, v0 + h + .45), (0, v0 + h + 1.35)], m, 6)
def roof2(b, G, u0, v0, u1, v1, y, h, along, mat, eave=.4, hang=.35, gaps=()):
    """A saddle roof over a rectangle of a turned building; along: 'u' or 'v' is the ridge; gaps: (side, from, to) where a wall dormer stands and the eave stops."""
    a = G.p; e = eave; g = hang
    if along == 'u': m = (v0 + v1) / 2; k = h / (m - v0); S = [([(u0 - g, v0 - e), (u1 + g, v0 - e), (u1 + g, m), (u0 - g, m)], (0, -1)), ([(u0 - g, v1 + e), (u1 + g, v1 + e), (u1 + g, m), (u0 - g, m)], (0, 1))]
    else: m = (u0 + u1) / 2; k = h / (m - u0); S = [([(u0 - e, v0 - g), (u0 - e, v1 + g), (m, v1 + g), (m, v0 - g)], (-1, 0)), ([(u1 + e, v0 - g), (u1 + e, v1 + g), (m, v1 + g), (m, v0 - g)], (1, 0))]
    l = math.hypot(1, k)
    for q, (nu, nv) in S:
        P = [a(*c) for c in q]; Y = [y - e * k] * 2 + [y + h] * 2; n = (G.u[0] * nu + G.v[0] * nv, G.u[1] * nu + G.v[1] * nv); L = math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]); s = (((v1 - v0) if along == 'u' else (u1 - u0)) / 2 + e) * l
        b.quad([(p[0], yy, p[1]) for p, yy in zip(P, Y)], (n[0] * k / l, 1 / l, n[1] * k / l), mat, None, [(0, 0), (L, 0), (L, s), (0, s)])
        if any(t[0] == nu + nv for t in gaps) and not b.lod:
            # the eave in pieces between the wall dormers
            x0, x1 = (u0 - g, u1 + g) if along == 'u' else (v0 - g, v1 + g); base = {('u', -1): v0, ('u', 1): v1, ('v', -1): u0, ('v', 1): u1}[along, nu + nv]; cut = sorted(t[1:] for t in gaps if t[0] == nu + nv); X = [x0] + [c for t in cut for c in t] + [x1]; nn = (n[0] * k / l, 1 / l, n[1] * k / l); at = lambda a0, dd: a(a0, base + (nu + nv) * dd) if along == 'u' else a(base + (nu + nv) * dd, a0)
            del b.I[-2:]                                                         # the whole plane goes, pieces come
            b.quad([(at(x0, -.05)[0], y + .05 * k, at(x0, -.05)[1]), (at(x1, -.05)[0], y + .05 * k, at(x1, -.05)[1]), (P[2][0], Y[2], P[2][1]), (P[3][0], Y[3], P[3][1])], nn, mat, None, [(0, e * l), (L, e * l), (L, s), (0, s)])
            for a0, a1 in zip(X[::2], X[1::2]):
                c = [at(a0, e), at(a1, e), at(a1, -.05), at(a0, -.05)]; yy = [y - e * k] * 2 + [y + .05 * k] * 2; b.quad([(p[0], h0, p[1]) for p, h0 in zip(c, yy)], nn, mat, None, [(a0, 0), (a1, 0), (a1, e * l), (a0, e * l)]); b.quad([(p[0], h0 - .14, p[1]) for p, h0 in zip(c, yy)], (-nn[0], -nn[1], -nn[2]), 'fdwhite', None, None, .6); b.quad([(c[0][0], yy[0] - .14, c[0][1]), (c[1][0], yy[0] - .14, c[1][1]), (c[1][0], yy[0] + .02, c[1][1]), (c[0][0], yy[0] + .02, c[0][1])], (n[0], 0, n[1]), 'fdwhite')
        elif not b.lod: b.quad([(p[0], yy - .14, p[1]) for p, yy in zip(P, Y)], (-n[0] * k / l, -1 / l, -n[1] * k / l), 'fdwhite', None, None, .6); b.quad([(P[0][0], Y[0] - .14, P[0][1]), (P[1][0], Y[0] - .14, P[1][1]), (P[1][0], Y[0] + .02, P[1][1]), (P[0][0], Y[0] + .02, P[0][1])], (n[0], 0, n[1]), 'fdwhite')
def gwall(w, hs, y, h, mat, lo=-1.):
    """An end wall that rises into the gable, with its windows."""
    L = w.L
    if w.s.lod: return w.poly([(0, lo), (L, lo), (L, y), (L / 2, y + h), (0, y)], 0, mat)
    w.holes(0, L, lo, y, [q for q in hs if q.y + q.h < y], mat); up = [q for q in hs if q.y + q.h >= y]; w.poly([(0, y), (L, y), (L / 2, y + h)], 0, mat)
    for q in up: w.face(q.x - q.w / 2, q.x + q.w / 2, q.y, q.y + q.h, .03, 'fdwhite', q.pane, 1, 1)

# ---- Officers' double houses, 1875-76 (606 to 615). Measured drawings of number 12: HABS UTAH,18-SALCI,16A- (sheets 1 to 5, 1968, public domain): every measure of front, side and plan is read off them; colours: "Officers Circle (Fort Douglas, Utah) - 23 August 2012.JPG" (Mangoman88, CC0).
#      The ten houses are near alike; the backs, not drawn in detail here, are plain, and later additions behind single houses are left out.
def duplex(b, O, A, y0, W):
    """O: the middle of the front wall, A: a point behind it; W: how wide."""
    n0 = len(b.P); G = Loc(O, A); h = W / 2; D, E, R = 12.07, 6.1, 3.5; Q = 'fdstone'
    # front block: ridge along the front, a middle gable, two small ones
    w = G.w(b, 0, -h, D, h, '-u'); m = h; cg = [(m, 2.15, 2.9), (m - 4.5, 1.15, 2.2), (m + 4.5, 1.15, 2.2)]
    if b.lod: w.face(0, W, -1., E, 0, Q, Pat(W / 5, E + 1., W / 10 - .55, W / 10 + .55, 2.3, 4.5, .15, 0, 2, 3, **FD), 5, 1)
    else: w.holes(0, W, -1., E - 1.3, [win(m + u, 1.36, 2.1, 2.2, 4, 3) for u in (-4.45, 4.45)] + [Hole(m + u, .45, 1.25, 2.95, 0, .2, Pat(1.25, 2.95, 0, None, 0, None, .04, 0, 1, 3, **{**FD, 'fw': .16, 'room': 3}), 'fdwhite') for u in (-1.03, 1.03)], Q); w.face(0, W, E - 1.3, E, 0, Q); [(w.face(m + u - .5, m + u + .5, .45, 2.62, -.14, 'fddoor'), w.box(m + u - .625, m + u + .625, 2.6, 2.74, -.2, -.1, 'fdwhite', sides=False)) for u in (-1.03, 1.03)]
    for u, a, g in cg if not b.lod else cg[:1]:
        v = u - m; w.poly([(u - a, E - .3), (u + a, E - .3), (u, E - .3 + g)], .03, Q); roof2(b, G, .0, v - a, 2.6 + a * .6, v + a, E - .3, g, 'u', 'fdroof', .3, .4)
        ww = 2.1 if a > 2 else 1.07; w.face(u - ww / 2, u + ww / 2, 5.05, 6.85, .06, 'fdwhite', Pat(ww, 1.8, 0, None, 0, None, .04, 0, 4 if ww > 2 else 2, 3, **FD), 1, 1)
        if not b.lod: w.box(u - ww / 2 - .1, u + ww / 2 + .1, 4.9, 5.05, 0, .14, 'fdlintel'); w.box(u - ww / 2 - .12, u + ww / 2 + .12, 6.85, 7.05, 0, .1, 'fdlintel'); barge(b, w, u - a, u + a, E - .3, g, .42)
    for d in ('-v', '+v'):
        w = G.w(b, 0, -h, D, h, d); mm = w.L / 2; gwall(w, [win(mm - 1.15, 1.36, 1., 2.2), win(mm + 1.15, 1.36, 1., 2.2), Hole(mm, 4.36, 2.3, 1.75, 0, .1, Pat(2.3, 1.75, 0, None, 0, None, .04, 0, 4, 3, **FD))], E, R, Q); barge(b, w, 0, w.L, E, R, .36, d=.38)
        if not b.lod: w.box(mm - 1.25, mm + 1.25, 4.2, 4.36, 0, .14, 'fdlintel'); w.box(mm - 3.7, mm + 3.7, E + 1.25, E + 1.5, .22, .36, 'fdwhite')
    w = G.w(b, 0, -h, D, h, '+u'); w.face(0, W, -1., E, 0, Q); roof2(b, G, 0, -h, D, h, E, R, 'v', 'fdroof', .45, .35, [(-1, u - m - a - .1, u - m + a + .1) for u, a, g in cg])
    # the wing behind, the low annex
    k = h - 2.4; D2 = D + 7.95
    for d in ('-v', '+v'):
        w = G.w(b, D, -k, D2, k, d); s = 1 if d == '+v' else -1; ax = [1.75 + 0., 5.6]; ax = ax if s > 0 else [w.L - a for a in ax]; H = [win(a, 1.36, 1., 2.2) for a in ax] + [win(a, 4.25, 1., 1.75) for a in ax]
        w.holes(0, w.L, -1., E, [q for q in H if q.y + q.h < E], Q) if not b.lod else w.face(0, w.L, -1., E, 0, Q)
        for a in ax if not b.lod else (): w.poly([(a - 1.15, E - .1), (a + 1.15, E - .1), (a, E + 2.3)], .03, Q); v = s * k; u = D + (a if s > 0 else w.L - a); roof2(b, G, u - 1.15, min(v, v - s * 3.), u + 1.15, max(v, v - s * 3.), E - .1, 2.4, 'v', 'fdroof', .25, .35); barge(b, w, a - 1.15, a + 1.15, E - .1, 2.4, .4)
    w = G.w(b, D, -k, D2, k, '+u'); w.poly([(0, -1.), (w.L, -1.), (w.L, E), (w.L / 2, E + R), (0, E)], 0, Q); roof2(b, G, D - .1, -k, D2, k, E, R, 'u', 'fdroof', .4, .3, [(t, D + a - 1.25, D + a + 1.25) for t in (-1, 1) for a in (1.75, 5.6)])
    q = (D2, 1. - h, D2 + 5.4, h - 1.); 
    for d in ('-v', '+u', '+v'): w = G.w(b, *q, d); w.face(0, w.L, -1., 3.1, 0, 'fdchim', Pat(2.7, 4.1, .9, 1.8, 2.1, 3.7, .12, 0, 2, 3, **FD) if d != '+u' else None, 2 if d != '+u' else None, 1)
    c = [(q[0], q[1] - .3), (q[2] + .3, q[1] - .3), (q[2] + .3, q[3] + .3), (q[0], q[3] + .3)]; r = [(q[0], q[1] + 2.6), (q[2] - 2.6, q[1] + 2.6), (q[2] - 2.6, q[3] - 2.6), (q[0], q[3] - 2.6)]; P3 = lambda t, y: (*G.p(*t)[:1], y, G.p(*t)[1])
    for i in range(3): b.quad([P3(c[i], 3.1), P3(c[i + 1], 3.1), P3(r[i + 1], 4.5), P3(r[i], 4.5)], ((G.v[0] * -.42, .9, G.v[1] * -.42), (G.u[0] * .42, .9, G.u[1] * .42), (G.v[0] * .42, .9, G.v[1] * .42))[i], 'fdroof')
    b.quad([P3(t, 4.5) for t in r], (0, 1, 0), 'fdroof')
    # chimneys
    for u, v, s, t in ((6., -h + .75, .65, 10.1), (6., h - .75, .65, 10.1), (D + 1., 0., 1.25, 10.8)): x, z = G.p(u, v); b.box(x, 7., z, s, t - 7., s, 'fdchim', a=G.a); b.box(x, t - .35, z, s + .14, .2, s + .14, 'fdchim', a=G.a) if not b.lod else None
    # the porch: stone floor, paired posts with brackets, a hipped roof of seamed metal, a carved gable in the middle
    p = 3.1; pw = 7.05; c = [(-p - .3, -pw - .3), (-p - .3, pw + .3), (0, pw + .3), (0, -pw - .3)]; b.extrude(G.r(-p, -pw, 0, pw), -1., .42, 'fdlintel', 'slab')
    b.quad([P3((-p - .3, -pw - .3), 3.78), P3((-p - .3, pw + .3), 3.78), P3((0, pw - 1.7), 4.85), P3((0, 1.7 - pw), 4.85)], (G.u[0] * -.3, .95, G.u[1] * -.3), 'fdmetal')
    for s in (-1, 1): b.tri([P3((-p - .3, s * (pw + .3)), 3.78), P3((0, s * (pw + .3)), 3.78), P3((0, s * (pw - 1.7)), 4.85)], (G.v[0] * s * .5, .87, G.v[1] * s * .5), 'fdmetal')
    w = G.w(b, -p - .3, -pw - .3, 0, pw + .3, '-u'); L = w.L; m = L / 2; w.box(0, L, 3.5, 3.8, -.25, 0, 'fdwhite', always=True)
    for d in ('-v', '+v'): e = G.w(b, -p - .3, -pw - .3, 0, pw + .3, d); e.box(0, e.L, 3.5, 3.8, -.25, 0, 'fdwhite')
    w.poly([(m - 2.8, 3.78), (m + 2.8, 3.78), (m, 4.95)], .06, 'fdwhite'); roof2(b, G, -p - .35, -2.8, -.9, 2.8, 3.8, 1.17, 'u', 'fdmetal', .1, .1)
    if not b.lod:
        for u in (-6.9, -6.45, -2.75, -2.35, 2.35, 2.75, 6.45, 6.9):
            x, z = G.p(-p + .12, u); b.box(x, .42, z, .13, 3.1, .13, 'fdwhite', a=G.a); b.box(x, .42, z, .22, .55, .22, 'fdwhite', a=G.a)
        for u, s in ((-6.45, 1), (-2.75, -1), (-2.35, 1), (2.35, -1), (2.75, 1), (6.45, -1)): U = m - u; w.quad([(U, 2.55, -.18), (U, 2.75, -.18), (U - s * .75, 3.5, -.18), (U - s * .95, 3.5, -.18)], w.N(), 'fdwhite')
        for s in (-1, 1): x, z = G.p(-.15, s * 6.85); b.box(x, .42, z, .14, 3.1, .14, 'fdwhite', a=G.a)
        for j in range(2): b.extrude(G.r(-p - .35 * (j + 1), -1.6, -p - .35 * j, 1.6), -1., .42 - .16 * (j + 1), 'slab', 'slab')
    b.P[n0:] = [(x, y + y0, z) for x, y, z in b.P[n0:]]
HOUSES = [  # the short front side towards the circle (its two corners), the lidar's ground
    ((3062.92, -199.17), (3076.41, -199.98), 1495.9), ((3087.48, -201.47), (3100.98, -201.32), 1497.0), ((3108.54, -199.04), (3121.31, -189.78), 1497.6), ((3126.4, -182.8), (3136.6, -172.5), 1497.7), ((3142.46, -166.29), (3151.03, -154.64), 1497.7),
    ((3157.68, -145.26), (3165.13, -133.15), 1497.8), ((3167.89, -125.5), (3173.5, -111.55), 1497.6), ((3177.66, -103.92), (3181.54, -88.43), 1497.5), ((3181.88, -82.33), (3176.55, -68.01), 1496.8), ((3174.43, -60.31), (3168.2, -47.6), 1495.8)]
BACK = [(3068., -228.8), (3094.5, -228.8), (3130., -215.), (3149., -195.), (3167., -175.), (3184., -153.), (3197.6, -129.3), (3208.4, -103.), (3206.7, -64.8), (3196.6, -41.3)]
FIT = [(0, -.5, 1.5, -.1), (-1, -2.5, 1., .3), (-1, -3., 1., .15), (-1, -.5, 1.5, .15), (0, -1., 1.5, .1), (-1, -1., 1., .05), (-1, 1., 1., .15), (1, -.5, .5, .2), (0, .5, .5, .3), (0, -1., .5, -.3)]   # turn in degrees, shift along and across, height: each roof laid on the lidar
def circle_part(k0, k1, G0):
    def f(b):
        b.m = 'fdstone'; b.small = .6; b.floodf = None
        for (p, q, y), t, (da, du, dv, dy) in list(zip(HOUSES, BACK, FIT))[k0:k1]:
            c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); d = (q[0] - p[0], q[1] - p[1]); l = math.hypot(*d); n = (-d[1] / l, d[0] / l); n = n if n[0] * (t[0] - c[0]) + n[1] * (t[1] - c[1]) > 0 else (-n[0], -n[1])
            O = (c[0] + n[0] * 3.4, c[1] + n[1] * 3.4); r = math.radians(da); n = (n[0] * math.cos(r) - n[1] * math.sin(r), n[0] * math.sin(r) + n[1] * math.cos(r)); O = (O[0] + n[0] * du - n[1] * dv, O[1] + n[1] * du + n[0] * dv); duplex(b, O, (O[0] + n[0] * 10, O[1] + n[1] * 10), y + dy - G0, 14.4)
    return f

# ---- Fort Douglas Post Chapel, 1884. "Fort Douglas Post Chapel (southeast corner / east end) - Salt Lake City, Utah - 8 August 2026.jpg" (Beneathtimp, CC0), "Fort Douglas Post Chapel.jpg" (Barbara Ann Spengler, CC BY 2.0: west gable, south side). The north side is unseen: the south side's windows.
mat('fcboard', (.560, .525, .400), .75, 'plaster', 3., course=.17, block=60., joint=.018, js=.7, grime=.25); mat('fctrim', (.090, .022, .028), .65, 'plaster', 3., grime=.15); mat('fcslate', (.085, .088, .095), .85, 'slate', 2.0, var=.3); mat('fclouvre', (.028, .028, .030), .7, 'metal', 2., course=.1, block=60., joint=.025, js=.8, grime=.1); mat('fcfoot', (.235, .130, .095), .95, 'stone', 2.); mat('fcdoor', (.560, .500, .360), .6, 'plaster', 2., grime=.2)
FC = dict(frame=(.45, .42, .36), glass=(.42, .34, .20), mirror=.12, fw=.05, room=2, lit=.5, cool=0., blinds=0.)
CL = Loc((2964.55, -266.55), (2947.25, -254.14))                                         # u from the east gable westwards along the ridge, v to the north
def lancet(u, y, w, h): return Hole(u, y, w, h, 3, .1, Pat(w, h, 0, None, 0, None, .03, 3, 1, 2, **FC), 'fctrim', (.17, .07), (.2, .14, .12), seg=6)
def chapel(b):
    b.m = 'fcboard'; b.small = .4; b.floodf = lambda x, y, z, n: .05 if y < 4 else 0.; G = CL; L, hw, E, H = 21.3, 5.35, 4.9, 5.3
    Y = lambda v: E + H * (1 - abs(v) / hw)
    # u 0 = east gable; the ridge at v 0; the tower at the south-east corner
    e = G.w(b, 0, -hw, L, hw, '-u'); m = e.L / 2
    e.box(-.05, e.L + .05, -1., .35, 0, .08, 'fcfoot', always=True, bottom=False); hs = [lancet(m - .62, 1.05, .72, 2.75), lancet(m + .62, 1.05, .72, 2.75)]
    if b.lod: e.poly([(0, -1.), (e.L, -1.), (e.L, E), (m, E + H), (0, E)], 0)
    else:
        e.holes(0, e.L, -1., E - .2, hs); e.poly([(0, E - .2), (e.L, E - .2), (e.L, E), (m, E + H), (0, E)], 0); e.disc(m, 4.35, .42, .0, .06, 'fctrim', 12, Pat(.84, .84, .0, None, .0, None, .03, 1, 2, 2, **FC))
        O = [(m + 1.35 * math.cos(a), 2.6 + 2.55 * math.sin(a)) for a in [math.radians(k * 15) for k in range(13)]]; I = [(m + 1.2 * math.cos(a), 2.6 + 2.35 * math.sin(a)) for a in [math.radians(k * 15) for k in range(13)]]; e.band(I, O, .1, 'fctrim'); e.edge(O, 0, .1, 'fctrim'); [e.box(m + s * 1.275 - .08, m + s * 1.275 + .08, .9, 2.6, 0, .1, 'fctrim') for s in (-1, 1)]; e.box(m - 1.5, m + 1.5, .78, .95, 0, .14, 'fctrim')
        t = E + H * .58; r = hw * .42; e.box(m - r, m + r, t - .1, t + .1, 0, .16, 'fctrim'); e.box(m - r, m + r, t + .1, t + .32, 0, .1, 'fcboard'); e.dentils(m - r, m + r, t - .32, t - .1, 0, .14, .24, .5, 'fcboard'); e.box(m - .08, m + .08, t + .1, E + H - .3, 0, .08, 'fctrim')
        for s in (-1, 1): e.quad([(m + s * .05, t + .15, .09), (m + s * .22, t + .1, .09), (m + s * 1.35, t + 1.1, .09), (m + s * 1.2, t + 1.22, .09)], e.N(), 'fctrim')
        for s in (0, 1): c = s * e.L; e.box(c - .1, c + .1, .35, E, 0, .06, 'fctrim')
    barge(b, e, 0, e.L, E, H, .42, False, 'fctrim', .3); g = G.w(b, 0, -hw, L, hw, '+u')
    if b.lod: g.poly([(0, -1.), (g.L, -1.), (g.L, E), (g.L / 2, E + H), (0, E)], 0)
    else: g.holes(0, g.L, -1., E, [lancet(g.L / 2, 1.05, 1., 3.3)]); g.poly([(0, E), (g.L, E), (g.L / 2, E + H)], 0)
    g.box(-.05, g.L + .05, -1., .35, 0, .08, 'fcfoot', always=True, bottom=False); barge(b, g, 0, g.L, E, H, .42, False, 'fctrim', .25)
    for d in ('-v', '+v'):
        w = G.w(b, 0, -hw, L, hw, d); w.holes(0, w.L, -1., E, [lancet(u, 1.1, .8, 2.9) for u in ((2., 5.6, 9.2, 12.8, 16.) if d == '-v' else (3., 6.6, 10.2, 13.8, 17.4))]) if not b.lod else w.face(0, w.L, -1., E); w.box(-.05, w.L + .05, -1., .35, 0, .08, 'fcfoot', always=True, bottom=False); w.box(0, w.L, .35, .5, 0, .05, 'fctrim')
    roof2(b, G, 0, -hw, L, hw, E, H, 'u', 'fcslate', .5, .4); x, z = G.p(9., 0.); b.box(x, E + H - .5, z, .5, 1.2, .5, 'fctrim', a=G.a)
    # the tower
    s = 1.95; c = G.p(1.9, TS * (hw + 1.2)); q = lambda r: [(c[0] + G.u[0] * a * r + G.v[0] * d * r, c[1] + G.u[1] * a * r + G.v[1] * d * r) for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; B2 = q(s)
    for w in b.walls(B2):
        du, dv = w.n[0] * G.u[0] + w.n[1] * G.u[1], w.n[0] * G.v[0] + w.n[1] * G.v[1]; front = du < -.5; m = w.L / 2; sd = dv * TS > .5; hs = [lancet(m - .5, 5.35, .62, 1.9), lancet(m + .5, 5.35, .62, 1.9)] if front or sd else []; hs += [lancet(m, 1.1, .75, 2.7)] if sd else []
        w.holes(0, w.L, -1., 7.75, hs) if hs and not b.lod else w.face(0, w.L, -1., 7.75); w.box(-.05, w.L + .05, -1., .3, 0, .08, 'fcfoot', always=True, bottom=False); w.box(-.07, w.L + .07, 7.7, 7.92, 0, .14, 'fctrim', always=True)
        if not b.lod:
            for u in (0, w.L): w.box(u - .1, u + .1, .3, 7.75, 0, .05, 'fctrim')
            w.box(0, w.L, 4.75, 4.95, 0, .06, 'fctrim')
            if front:
                w.box(m - .95, m + .95, .3, 3.05, 0, .05, 'fctrim', bottom=False); w.face(m - .8, m + .8, .3, 2.35, .07, 'fcdoor', Pat(.8, 2.05, .12, .68, .15, 1.9, .03, 0, 1, 3, **{**FC, 'frame': (.5, .45, .33), 'glass': (.9, .8, .6), 'room': 2, 'lit': 0.})); w.face(m - .8, m + .8, 2.45, 2.95, .07, 'fctrim', Pat(1.6, .5, .06, None, .05, None, .04, 0, 1, 1, **FC), 1, 1)
                w.quad([(m - 1.35, 3.05, 1.25), (m + 1.35, 3.05, 1.25), (m + 1.35, 3.8, 0), (m - 1.35, 3.8, 0)], w.N(0, .86, .5), 'fcslate'); w.quad([(m - 1.35, 3.0, 1.25), (m + 1.35, 3.0, 1.25), (m + 1.35, 3.7, 0), (m - 1.35, 3.7, 0)], w.N(0, -.86, -.5), 'fctrim', None, None, .6); w.box(m - 1.35, m + 1.35, 2.92, 3.06, 1.15, 1.27, 'fctrim')
                for u in (-1.1, 1.1): w.box(m + u - .06, m + u + .06, 2.9, 3.02, 0, 1.2, 'fctrim'); a = w.p(m + u, 1.75, .05); e2 = w.p(m + u, 2.92, 1.); b.bar(a, e2, .055, 'fctrim'); w.box(m + u * 1.25 - .11, m + u * 1.25 + .11, 1.95, 2.35, .08, .3, 'fctrim'); w.box(m + u * 1.25 - .08, m + u * 1.25 + .08, 2., 2.25, .06, .31, 'lampglow')
                b.extrude([w.p(m - 1., 0, 0)[::2], w.p(m + 1., 0, 0)[::2], w.p(m + 1., 0, .9)[::2], w.p(m - 1., 0, .9)[::2]], -1., .28, 'slab', 'slab')
    for w in b.walls(q(s - .06)):
        w.face(0, w.L, 7.85, 9.35, -.08, 'fclouvre')
        if not b.lod: [w.box(u - .09, u + .09, 7.85, 9.35, -.1, .02, 'fctrim', top=0, bottom=False) for u in (.09, w.L / 2, w.L - .09)]
    b.top(q(s + .85), 9.0, 'fctrim', down=True, ao=.6)
    for w in b.walls(q(s + .85)): w.face(0, w.L, 9.0, 9.22, 0, 'fctrim')
    b.frustum(q(s + .87), 9.2, q(s - .35), 10.25, 'fcslate'); b.frustum(q(s - .35), 10.25, q(.2), 17.0, 'fcslate', 'fcslate'); b.top(q(.2), 17., 'fcslate')
TS = -1

# ---- Officers' Club, 1876. "Fort Douglas Officer's Club - Salt Lake City, Utah - 8 August 2026.jpg" (Beneathtimp, CC0), "Officer's Club at Fort Douglas, Utah - east side, full view / southeast corner / south side / steeple - 3 September 2012.JPG" (Mangoman88, CC0).
#      The street front, the corner with the bell turret and the south end follow the pictures; the windows along the drive between them are partly behind trees (their number is an estimate); the two back sides are unseen: plain.
OC = Loc((3011.97, -224.52), (3026.29, -203.61))
def club(b):
    b.m = 'fdred'; b.small = .5; b.floodf = lambda x, y, z, n: .05 if y < 5 else 0.; G = OC; Q = 'fdred'; g0 = 1.2; P3 = lambda u, v, y: (G.p(u, v)[0], y, G.p(u, v)[1]); A = 25.4
    sw = lambda u, y, w=1., h=2.1: win(u, y, w, h, 2, 4); LO = -1.6
    def slope(u0, v0, y0, u1, v1, y1, d, m='fdshingle', fascia=True):
        """A roof plane from its low edge to its high edge; d: the side it looks to."""
        k = {'-v': [(u0, v0, y0), (u1, v0, y0), (u1, v1, y1), (u0, v1, y1)], '+v': [(u0, v1, y0), (u1, v1, y0), (u1, v0, y1), (u0, v0, y1)], '-u': [(u0, v0, y0), (u0, v1, y0), (u1, v1, y1), (u1, v0, y1)], '+u': [(u1, v0, y0), (u1, v1, y0), (u0, v1, y1), (u0, v0, y1)]}[d]; run = (v1 - v0) if d[1] == 'v' else (u1 - u0); r = (y1 - y0) / run; l = math.hypot(1, r); e = (G.v if d[1] == 'v' else G.u); q = 1 if d[0] == '+' else -1; L = (u1 - u0) if d[1] == 'v' else (v1 - v0)
        b.quad([P3(*c) for c in k], (e[0] * q * r / l, 1 / l, e[1] * q * r / l), m, None, [(0, 0), (L, 0), (L, run * l), (0, run * l)])
        if fascia: b.quad([(p[0], p[1] + o, p[2]) for p, o in zip([P3(*k[0]), P3(*k[1]), P3(*k[1]), P3(*k[0])], (-.2, -.2, .02, .02))], (e[0] * q, 0, e[1] * q), 'fdwhite')
    # the two-storey house at the north corner
    w = G.w(b, 0, 0, 8.3, 9.5, '-v'); E, R = 6.9, 2.3
    if b.lod: w.poly([(0, LO), (8.3, LO), (8.3, E), (4.15, E + R), (0, E)], 0, Q)
    else:
        w.holes(0, 8.3, LO, 5.4, [sw(2.5, 2.1), sw(5.8, 2.1), win(4.15, 2.6, .55, 1.0, 1, 2)], Q); w.poly([(0, 5.4), (8.3, 5.4), (8.3, E), (4.15, E + R), (0, E)], 0, Q)
        for u in (3.35, 4.95): w.face(u - .5, u + .5, 5.7, 7.5, .05, 'fdwhite', Pat(1., 1.8, 0, None, 0, None, .03, 0, 2, 4, **FD), 1, 1); w.box(u - .65, u + .65, 5.52, 5.7, 0, .14, 'fdlintel')
        w.box(1.9, 6.4, E + .65, E + .85, .3, .42, 'fdwhite')
    barge(b, w, 0, 8.3, E, R, .45, d=.36)
    for d in ('-u', '+u'): w = G.w(b, 0, 0, 8.3, 9.5, d); w.face(0, 9.5, LO, E, 0, Q)
    w = G.w(b, 0, 0, 8.3, 9.5, '+v'); w.poly([(0, 3.), (8.3, 3.), (8.3, E), (4.15, E + R), (0, E)], 0, Q); roof2(b, G, 0, 0, 8.3, 9.5, E, R, 'v', 'fdshingle', .4, .45)
    w = G.w(b, 0, 0, 8.3, 9.5, '-u')
    for v in (2.1, 6.2): w.poly([(v - 1.1, E - .1), (v + 1.1, E - .1), (v, E + 1.75)], .03, Q); roof2(b, G, 0, v - 1.1, 2.6, v + 1.1, E - .1, 1.75, 'u', 'fdshingle', .2, .35)
    # the one-storey gable at the street corner
    V, H, K = 6.2, 5.2, 2.9; w = G.w(b, 20., 0, A, V, '-v'); m = w.L / 2
    if b.lod: w.poly([(0, LO), (w.L, LO), (w.L, H), (m, H + K), (0, H)], 0, Q)
    else: w.holes(0, w.L, LO, H, [sw(1.35, 2.05, 1., 2.2), sw(w.L - 1.35, 2.05, 1., 2.2)], Q); w.poly([(0, H), (w.L, H), (m, H + K)], 0, Q); w.poly([(m + .48 * math.cos(math.radians(a)), 6. + .42 * math.sin(math.radians(a))) for a in range(0, 181, 30)], .05, 'fdwhite'); w.box(m - .6, m + .6, 5.86, 6., 0, .12, 'fdlintel'); w.box(1.2, w.L - 1.2, H + 1.15, H + 1.33, .3, .42, 'fdwhite')
    barge(b, w, 0, w.L, H, K, .45, d=.36); roof2(b, G, 20., 0, A, V, H, K, 'v', 'fdshingle', .4, .45); w = G.w(b, 20., 0, A, V, '-u'); w.face(0, V, 0, H, 0, Q)
    # the bell turret
    c = G.p(22.7, 1.3); sq = lambda r: [G.p(22.7 + a * r, 1.3 + d * r) for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b.extrude(sq(.75), 7.2, 8.5, 'fdwhite', 'fdwhite'); b.extrude(sq(.85), 10.1, 10.3, 'fdwhite', 'fdwhite'); b.top(sq(.8), 10.1, 'fdwhite', down=True, ao=.7); b.frustum(sq(.72), 10.3, sq(.09), 12.7, 'fdwhite', 'fdwhite')
    if b.lod: b.extrude(sq(.6), 8.5, 10.1, 'fdwhite', 'fdwhite')
    else:
        for w in b.walls(sq(.75)):
            for u in (.1, .75, 1.4): w.box(u - .1, u + .1, 8.5, 9.75, -.2, 0, 'fdwhite', top=0, bottom=False)
            w.box(0, 1.5, 9.75, 10.1, -.2, 0, 'fdwhite', top=0)
        for p in sq(.72): b.lathe(p[0], p[1], [(.09, 10.3), (.09, 10.6), (.13, 10.68), (.06, 10.85), (0, 11.2)], 'fdwhite', 6)
        b.lathe(c[0], c[1], [(.09, 12.7), (.15, 12.85), (.05, 13.), (.03, 13.5)], 'fdwhite', 6); b.bar((c[0] - .45, 13.45, c[1] + .2), (c[0] + .45, 13.45, c[1] - .2), .03, 'machine')
    # the front between them behind its porch of white posts
    w = G.w(b, 8.3, 2., 20., 24., '-v'); L = w.L; dr = lambda u: Hole(u, g0 + .05, 1.05, 2.3, 0, .14, Pat(1.05, 2.3, .1, .95, 1.05, 2.2, .04, 0, 2, 3, **FD), 'fdwhite', None, None, None, 'fdwhite')
    w.holes(0, L, 0, 5.4, [dr(1.1), sw(3.5, 2.), sw(5.6, 2.), dr(7.7), sw(10.4, 2.)], Q) if not b.lod else w.face(0, L, 0, 5.4, 0, Q); b.extrude(G.r(8.3, -.2, 20., 2.), LO, g0 + .03, 'csconc' if 'csconc' in MAT else 'slab', 'slab')
    slope(8.3, -.35, 4.0, 20., 2., 5.05, '-v'); b.quad([P3(8.3, -.35, 3.82), P3(20., -.35, 3.82), P3(20., 2., 3.9), P3(8.3, 2., 3.9)], (0, -1, 0), 'fdwhite', None, None, .7); w = G.w(b, 8.3, -.15, 20., 2., '-v'); w.box(0, L, 3.55, 3.85, -.16, 0, 'fdwhite', always=True)
    for u in (.12, 2.95, 5.75, 8.55, 11.5):
        w.box(u - .09, u + .09, g0, 3.6, -.17, .01, 'fdwhite', top=0, bottom=False)
        if not b.lod: w.box(u - .14, u + .14, g0, g0 + .5, -.2, .04, 'fdwhite', bottom=False); [w.quad([(u + t * .09, 3.0, -.08), (u + t * .09, 3.2, -.08), (u + t * .55, 3.56, -.08), (u + t * .75, 3.56, -.08)], w.N(), 'fdwhite') for t in (-1, 1) if 0 < u + t * .7 < L]
    slope(8.3, 1.7, 5.45, 22.7, 5.4, 7.7, '-v')
    # flat roof with its raised light, the slopes to the drive and the back
    b.top(G.q([(4., 9.5), (8.3, 9.5), (8.3, 5.4), (22.4, 5.4), (22.4, 25.4), (8., 25.4), (8., 12.)]), 7.68, 'roof'); slope(22.3, 6., 5.1, A + .4, 23., 7.7, '+u'); slope(-.3, 9.5, 3.45, 8., 23., 7.7, '-u')
    for d in ('-v', '+v'): b.quad([P3(12., 9.6 if d == '-v' else 19.8, 7.68), P3(15., 9.6 if d == '-v' else 19.8, 7.68), P3(15., 9.6 if d == '-v' else 19.8, 8.15), P3(12., 9.6 if d == '-v' else 19.8, 8.15)], (G.v[0] * (-1 if d == '-v' else 1), 0, G.v[1] * (-1 if d == '-v' else 1)), 'fdwhite')
    for d in ('-u', '+u'): w = G.w(b, 12., 9.6, 15., 19.8, d); w.face(0, w.L, 7.68, 8.15, 0, 'fdwhite')
    roof2(b, G, 12., 9.6, 15., 19.8, 8.15, .45, 'v', 'ocglass', .05, .05)
    w = G.w(b, 0, 9.5, A, 28.8, '-u'); w.face(0, 13., LO, 3.6, 0, Q)
    # the south-west wing across the whole depth: gables at both ends
    v0, v1, H2, K2 = 22.4, 28.8, 4.7, 2.75
    w = G.w(b, 0, v0, A, v1, '-u'); w.poly([(0, LO), (w.L, LO), (w.L, H2), (w.L / 2, H2 + K2), (0, H2)], 0, Q); barge(b, w, 0, w.L, H2, K2, .4, d=.34)
    w = G.w(b, 20., 0, A, v1, '+u'); L = w.L; M = (v1 - v0) / 2
    if b.lod: w.face(0, L, LO, H2, 0, Q)
    else: w.holes(0, L, LO, H2, [sw(2.0, 1.3), Hole(4.5, .55, 1.05, 2.9, 0, .14, Pat(1.05, 2.9, .1, .95, .9, 2.8, .04, 0, 2, 5, **FD), 'fdwhite', None, None, None, 'fdwhite'), sw(8., 1.4), sw(10.6, 1.4), Hole(13.2, .75, 1.9, 2.7, 0, .14, Pat(.95, 2.7, .1, .85, .8, 2.6, .04, 0, 2, 5, **FD), 'fdwhite', None, None, None, 'fdwhite'), sw(16.2, 1.6), sw(19.4, 1.6), sw(25.6, 2.)], Q)
    w.face(2 * M, L, H2, 5.15, 0, Q); w.poly([(0, H2), (2 * M, H2), (M, H2 + K2)], 0, Q); barge(b, w, 0, 2 * M, H2, K2, .45, d=.36)
    if not b.lod: w.poly([(M + .48 * math.cos(math.radians(a)), 5.6 + .42 * math.sin(math.radians(a))) for a in range(0, 181, 30)], .05, 'fdwhite'); w.box(3.6, 14.6, LO, .5, 0, 1.6, 'csconc' if 'csconc' in MAT else 'slab', bottom=False); [w.box(3.6 + .3 * k, 5.2, LO, .5 - .17 * (k + 1), 1.6, 1.6 + .32 * (k + 1), 'slab', bottom=False) for k in range(2)]
    roof2(b, G, 0, v0, A, v1, H2, K2, 'u', 'fdshingle', .4, .4); w = G.w(b, 0, v0, A, v1, '+v'); w.holes(0, A, LO, H2, [Hole(22.6, .9, 2.9, 1.75, 0, .15, None, None, None, None, 'ocshut')], Q) if not b.lod else w.face(0, A, LO, H2, 0, Q)
    # the short wing behind, white doors under a wide transom on its south-east side, the stone wall of the terrace
    q = (11.4, 28., 20., 35.3); w = G.w(b, *q, '+v'); w.poly([(0, LO), (w.L, LO), (w.L, 4.3), (w.L / 2, 7.2), (0, 4.3)], 0, Q); barge(b, w, 0, w.L, 4.3, 2.9, .4, d=.34); w = G.w(b, *q, '-u'); w.face(0, w.L, LO, 4.3, 0, Q); w = G.w(b, *q, '+u')
    w.holes(0, w.L, LO, 4.3, [Hole(4.6, -.35, 2.0, 2.3, 0, .15, Pat(1., 2.3, .12, .88, .95, 2.15, .04, 0, 2, 3, **FD), 'fdwhite', None, None, None, 'fdwhite'), Hole(4.6, 2.2, 2.6, 1.1, 0, .12, Pat(2.6, 1.1, 0, None, 0, None, .04, 0, 6, 3, **FD), 'fdwhite')], Q) if not b.lod else w.face(0, w.L, LO, 4.3, 0, Q)
    roof2(b, G, *q, 4.3, 2.9, 'v', 'fdshingle', .4, .4); b.extrude(G.r(20.8, 28.8, 26.6, 31.4), LO, .95, 'fdred', 'fdlintel')

LANDMARKS = [
    dict(id='officers_circle_west', name="Officers Circle, houses 606 to 610", at=(3110., -190.), ground=1497., fn=circle_part(0, 5, 1497.), flood=(1., .82, .58), refs=[(3080, -190, 1496.6), (3125, -172, 1497.6)], skip=list(range(238500583, 238500588)), outline=[cw([(3061.1, -228.4), (3062.9, -199.2), (3076.4, -200), (3074.6, -229.2)]), rect(3087.5, -228.8, 3101.2, -201.3), [(3124.1, -220.3), (3108.5, -199.), (3121.3, -189.8), (3135.7, -212.2)], [(3145.7, -202.8), (3126.4, -182.8), (3136.6, -172.5), (3156.5, -192.9)], [(3162.3, -180.9), (3142.5, -166.3), (3151., -154.6), (3170.9, -169.2)]]),
    dict(id='officers_circle_east', name="Officers Circle, houses 611 to 615", at=(3185., -97.), ground=1497., fn=circle_part(5, 10, 1497.), flood=(1., .82, .58), refs=[(3160, -120, 1497.5), (3165, -75, 1496.5)], skip=list(range(238500588, 238500593)), outline=[[(3180.5, -159.2), (3157.7, -145.3), (3165.1, -133.2), (3187.9, -147.1)], [(3194.8, -136.3), (3167.9, -125.5), (3173.5, -111.6), (3200.4, -122.3)], [(3206.4, -111.), (3177.7, -103.9), (3181.5, -88.4), (3210.3, -95.5)], [(3181.9, -82.3), (3176.6, -68.), (3204.1, -58.1), (3209.4, -71.6)], [(3174.4, -60.3), (3168.4, -47.), (3193.5, -34.7), (3199.7, -47.9)]]),
    dict(id='post_chapel', name='Fort Douglas Post Chapel', at=(2957., -260.), ground=1491.6, fn=chapel, flood=(1., .82, .58), refs=[(2972, -262, 1491.9), (2950, -247, 1490.8)], skip=[345700536], outline=[[(2944.1, -258.5), (2961.4, -270.9), (2969.6, -259.6), (2950.4, -249.8)]]),
    dict(id='officers_club', name="Fort Douglas Officers' Club", at=(3007., -205.), ground=1491.6, fn=club, flood=(1., .82, .58), refs=[(3022, -218, 1492.9), (3018, -192, 1491.2), (2990, -205, 1491.5)], skip=[238500896], outline=[OC.r(0, 0, 25.4, 28.8), OC.r(11.4, 28., 20., 35.3)]),
]
