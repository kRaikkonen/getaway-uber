# The medical campus along Mario Capecchi Drive: Primary Children's Hospital, University of Utah Hospital with the Acute Care Complex, John A. Moran Eye Center, HELIX, the Eccles Health Sciences Library, E. E. Jones and the bridges between them.
# Heights and outlines: 2023 lidar with OpenStreetMap. Films watched in the player only, photographs on Wikimedia Commons looked at, nothing saved; docs/observed_medical.md names them building by building.
# All of them stand square to one grid: p runs to the south-east along the road, q to the north-east up the hill. sw, se, ne and nw are the sides of that grid. Y is metres above 1291 m.
# Faces nobody has seen are plain walls on purpose; each building names them.
from downtown_gaps import *
from trolley_north import lim
from shapely.geometry import Polygon, box as _rb
from shapely.ops import unary_union
del LANDMARKS
_A = (.6245, .7810); _O = (2600., -780.)
def R(p, q): return _O[0] + p * _A[0] + q * _A[1], _O[1] + p * _A[1] - q * _A[0]
def I(x, z): x -= _O[0]; z -= _O[1]; return x * _A[0] + z * _A[1], x * _A[1] - z * _A[0]
def RP(L): return [R(*c) for c in L]
def rq(p0, p1, q0, q1): return RP([(p0, q0), (p1, q0), (p1, q1), (p0, q1)])
# one wall of the grid; u runs from left to right seen from outside: with p on sw, with q on se, against them on ne and nw
def sw(b, p0, p1, q): return b.wall(R(p1, q), R(p0, q))
def se(b, q0, q1, p): return b.wall(R(p, q1), R(p, q0))
def ne(b, p0, p1, q): return b.wall(R(p0, q), R(p1, q))
def nw(b, q0, q1, p): return b.wall(R(p, q0), R(p, q1))
def mass(b, rects, y0, T, fn, roof, m, par=.5, extra=()):
    """Rectangles (p0, p1, q0, q1) and polygons of one height as one body: fn(w, side, lo, hi, c) draws every outer wall once, c is its place on the other axis."""
    U = unary_union([_rb(r[0], r[2], r[1], r[3]).buffer(.02, join_style=2) for r in rects] + [Polygon(e).buffer(.02, join_style=2) for e in extra]); out = []
    for g in (U.geoms if hasattr(U, 'geoms') else [U]):
        g = g.simplify(.05); ex = list(g.exterior.coords)[:-1]; ins = [list(h.coords)[:-1] for h in g.interiors]
        for ring, inner in [(ex, 0)] + [(h, 1) for h in ins]:
            P = cw(RP(ring)); P = P[::-1] if inner else P
            for i in range(len(P)):
                w = b.wall(P[i], P[(i + 1) % len(P)])
                if w.L < .1: continue
                (pa, qa), (pc, qc) = I(*P[i]), I(*P[(i + 1) % len(P)]); nq = w.n[0] * _A[1] - w.n[1] * _A[0]; np_ = w.n[0] * _A[0] + w.n[1] * _A[1]
                s = 'sw' if nq < -.99 else 'ne' if nq > .99 else 'se' if np_ > .99 else 'nw' if np_ < -.99 else 'xx'
                lo, hi, c = (*sorted((pa, pc)), qa) if s in ('sw', 'ne') else (*sorted((qa, qc)), pa); fn(w, s + ('i' if inner else ''), lo, hi, c); out.append((s, c, lo, hi, w))
        b.top(RP(ex), T - par, roof, [RP(h) for h in ins]); b.lod or b.parapet(RP(ex), T - par, par, .35, m)
    return out
def blk(b, q, y0, T, m, roof='roofwhite', sides=('sw', 'se', 'ne', 'nw'), par=.4):
    """A plain box over (p0, p1, q0, q1); returns its walls by side."""
    p0, p1, q0, q1 = q; W = dict(sw=sw(b, p0, p1, q0), se=se(b, q0, q1, p1), ne=ne(b, p0, p1, q1), nw=nw(b, q0, q1, p0)); [F(W[s], m, y0, T) for s in sides]; P = rq(*q)
    b.top(P, T - (par if not b.lod else 0), roof); par and not b.lod and b.parapet(P, T - par, par, .3, m); return W
def grid(w, u0, u1, y0, y1, n, f, W, H, sill, m, px=1, py=1, o=0., d=.16, **k):
    """A field of equal windows in the wall, n by f."""
    c, h = (u1 - u0) / n, (y1 - y0) / f; w.face(u0, u1, y0, y1, o, m, Pat(c, h, (c - W) / 2, (c + W) / 2, sill, sill + H, d, 0, px, py, **{**dict(room=2, fw=.06, lit=.3, cool=.5, blinds=.35, mirror=.25), **k}), n, f)
def bay(w, u0, u1, y0, y1, n, f, m, glass, d=.25, band=.32, fr=(.62, .62, .60), **k):
    """A glass bay in a real frame: jambs, a head, a foot and a beam at every storey."""
    glz(w, u0, u1, y0, y1, .03 if w.s.lod else d - .1, n, f, glass, fr, **{**dict(lit=.35, mirror=.3, fw=.08), **k})
    if w.s.lod: return
    for a, c in ((u0 - .25, u0), (u1, u1 + .25)): w.box(a, c, y0 - .2, y1 + .2, 0, d, m, top=0, bottom=False)
    q = (y1 - y0) / max(1, round((y1 - y0) / 4.4)); y = y0
    while y < y1 + .1: w.box(u0, u1, y - band / 2, y + band / 2, 0, d, m, sides=False); y += q
def run(b, L, wd, y0, y1, m, glass, roof='enm9w', fr=(.62, .62, .60), sill=.55, head=.55, step=2.4, **k):
    """A closed footbridge along the points L (p, q): floor and roof bands, a ribbon of glass, soffit and roof."""
    n = len(L); D = [((L[i + 1][0] - L[i][0]), (L[i + 1][1] - L[i][1])) for i in range(n - 1)]; D = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in D]; A_, C_ = [], []
    for i in range(n):
        d0, d1 = D[max(0, i - 1)], D[min(n - 2, i)]; t = (d0[0] + d1[0], d0[1] + d1[1]); l = math.hypot(*t); t = (t[0] / l, t[1] / l); s = wd / 2 / (t[0] * d0[0] + t[1] * d0[1]); A_.append((L[i][0] - t[1] * s, L[i][1] + t[0] * s)); C_.append((L[i][0] + t[1] * s, L[i][1] - t[0] * s))
    for i in range(n - 1):
        P = cw(RP([A_[i], A_[i + 1], C_[i + 1], C_[i]]))
        for j in range(4):
            a, c = P[j], P[(j + 1) % 4]; mid = I((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); w = b.wall(a, c)
            if abs((mid[0] - L[i][0]) * D[i][0] + (mid[1] - L[i][1]) * D[i][1]) < .3 or abs((mid[0] - L[i + 1][0]) * D[i][0] + (mid[1] - L[i + 1][1]) * D[i][1]) < .3: continue
            w.face(0, w.L, y0, y0 + sill, 0, m); w.face(0, w.L, y1 - head, y1, 0, m); glz(w, 0, w.L, y0 + sill, y1 - head, 0 if b.lod else -.12, max(1, round(w.L / step)), 1, glass, fr, **{**dict(lit=.3, mirror=.42, fw=.1), **k})
            if not b.lod: w.quad([(0, y0 + sill, -.12), (w.L, y0 + sill, -.12), (w.L, y0 + sill, 0), (0, y0 + sill, 0)], (0, 1, 0), m)
        b.top(P, y1, roof); b.lod or b.top(P, y0, m, down=True)
def trestle(b, p, q, wp, wq, y0, y1, m, n=3, r=.14):
    """A lattice post: four uprights, rings and crossed braces."""
    C = [(p + i * wp / 2, q + j * wq / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; X = lambda c, y: (R(*c)[0], y, R(*c)[1]); rr = r if not b.lod else r * 1.6
    for c in C: b.bar(X(c, y0), X(c, y1), rr, m)
    if b.lod: return
    h = (y1 - y0) / n
    for k in range(n):
        for i in range(4):
            a, c = C[i], C[(i + 1) % 4]; ya = y0 + k * h; b.bar(X(a, ya + h), X(c, ya + h), r * .7, m); b.bar(X(a, ya), X(c, ya + h), r * .5, m); b.bar(X(c, ya), X(a, ya + h), r * .5, m)
def gr2(*P): return [(*R(p, q), y) for p, q, y in P]
en('m9k', '#5d6266', .5, 'metal', 2., grime=.15); en('m9w', '#b4b4b0', .6); en('m9c', '#a3a19d', .75, 'plaster', 3., course=4.4, block=5.2, joint=.02, js=.25, grime=.25); en('m9s', '#7f7974', .8); en('m9r', '#99968f', .9, 'roof', 4., grime=.3)
WHF = (.60, .60, .585); GRN = (.44, .68, .62)
# ---------------------------------------------------------------- Primary Children's Hospital, 100 North Mario Capecchi Drive (way 33634352) and its bridge over the road (way 1242571123)
# Seen: the whole south-west front and the south-east end: photographs "Primary Children's Hospital 1.jpg" and "2.jpg" (Mx. Granger, CC0), "North at TRAX trains north of University Medical Center station, Nov 17.jpg" (An Errant Knight, CC BY-SA 4.0),
# films 5bDsQbpWOq4 66 to 72 s, KJM4uqcx3ow 137 to 141 s, pc1IXRCALDU 5 to 135 s, kKFJDqsn7V4 1081 to 1090 s. Not seen: the north-west end and the north-east side: plain with their bands.
# Estimates: the number of windows in the faces seen at a slant, the inner side of the turrets.
def primary(b):
    C, S, W, Rf = 'enm9c', 'enm9s', 'enm9w', 'enm9r'; b.m = C; b.small = .8; near = not b.lod; low = 201.; g, H, T = 203., 4.4, 220.6; gk = dict(glass=(.42, .72, .66), frame=(.20, .25, .24), mirror=.42, blinds=.7); GK = dict(lit=.4, mirror=.46, blinds=.6)
    def bands(w, u0, u1, ys): near and [w.face(u0, u1, y, y + .3, .015, S) for y in ys]
    def wall(w, s, lo, hi, c):
        L = w.L; F(w, C, low, g); ys = [g + H * k + e for k in range(4) for e in (.62, 3.25)]; bands(w, 0, L, ys)
        if s in ('sw', 'se') and L > 4 and (c < 38 and not (c < -30 and lo < 0) if s == 'sw' else hi < 45): n = max(1, round(L / 4.1)); grid(w, 0, L, g, T, n, 4, 1.6, 1.75, 1.2, C, **gk)
        else: F(w, C, g, T)
    main = [(-42, 31, -16, 57), (-42, -23.5, -34.5, -16), (13, 31, -34.5, -16), (-59.6, -42, -16, 2), (31, 48.6, -16, 2), (-59.6, -42, 39, 57), (-42, -24, 57, 80.5), (-68, -42, 67, 80.5), (13, 31, 57, 74.4), (31, 69, 39, 57), (45, 69, 57, 80.4), (69, 98, 39, 45.6), (67.5, 107.1, -.7, 39), (78.2, 96.2, -3.6, -.7)]
    mass(b, main, low, T, wall, Rf, C, .6)
    # the low parts round it: (p0, p1, q0, q1), top
    for q, t, sd in (((-64.1, -42, 2, 39), 211.3, ('sw', 'ne', 'nw')), ((-50, -42, -30.2, -16), 208., ('sw', 'nw')), ((-57, -50, -22.7, -16), 208., ('sw', 'nw')), ((-24, -1, 57, 71.3), 208.6, ('ne',)), ((-1, 13, 57, 71.3), 212.4, ('ne', 'nw')), ((31, 45, 57, 71.2), 212.4, ('ne',)), ((-57, -42, 57, 67), 208., ('nw',)),
                     ((69, 87.2, 45.6, 61.4), 212.6, ('se', 'ne')), ((31, 46, 2, 39), 212.4, ()), ((46, 67.5, 2, 39), 216.7, ('sw', 'nw')), ((31, 67.5, 18.4, 22.8), 219.2, ('sw', 'ne'))): blk(b, q, low if t < 214 else 207., t, C, Rf, sd, .3)
    w = blk(b, (31.6, 49.5, -43.6, -16), low, 208.4, C, Rf, ('sw', 'se', 'nw')); [bands(w[s], 0, w[s].L, (205.6, 205.9)) for s in ('sw', 'se')]; w = blk(b, (48.6, 69.9, -12.4, 2), low, 208.2, C, Rf, ('sw', 'se')); blk(b, (48.6, 69.9, -20.9, -12.4), low, 206.9, C, Rf, ('sw', 'se', 'nw')); bands(w['se'], 0, w['se'].L, (205.6, 205.9))
    w = sw(b, 48.6, 67.5, 2.); [glz(w, .8, 17.6, y, y + 1.6, .03, 9, 1, (.10, .13, .14), (.06, .06, .065), lit=.4) for y in (209.4, 213.6)]; bands(w, 0, w.L, (212.2, 212.5))
    # the front building with the rounded corner: two ribbons of windows, the name
    P = [(-23.5, -30), (-29.2, -34.5), (-29.2, -47.5), (8.6, -48)] + ([(11.2, -47.5), (13., -46.), (14.4, -44)] if near else [(12.6, -46.6)]) + [(20.6, -34.6), (13, -30)]; X = cw(RP(P)); b.top(X, 211.8, Rf); near and b.parapet(X, 211.8, .5, .4, C)
    for w in b.walls(X):
        m = I(*[(w.p(0, 0)[i] + w.p(w.L, 0)[i]) / 2 for i in (0, 2)])
        if m[1] > -33: continue
        F(w, C, low, 212.3); bands(w, 0, w.L, (210.5,)); L = w.L
        if m[1] < -44: [glz(w, .0 if L < 5 else .9, L - (.0 if m[0] > 0 else .3), y, y + h, .03, max(1, round(L / 1.7)), 1, (.36, .56, .52), WHF, lit=.45, mirror=.4, blinds=.4) for y, h in ((208.3, 1.5), (204.1, 1.7))]
        if m[0] < 0 and m[1] < -47: ftext(w, "Primary Children's", 9.4, 211.02, .78, .05, 'enm9n', 'DejaVu Sans', 'bold', .05); ftext(w, 'HOSPITAL', 9.4, 210.55, .34, .05, 'enm9n', 'DejaVu Sans', 'bold', .06)
    # front wings: glass over the right two thirds of the end and round the corner; the left wing's end is closed
    w = sw(b, 13, 31, -34.5); bay(w, 5.6, 7.4, 208., 219.6, 1, 5, W, GRN, **GK); bay(w, 8.4, 17.95, 208., 219.6, 5, 5, W, GRN, **GK); w = se(b, -34.5, -16, 31.); bay(w, .05, 3.6, 208.6, 219.6, 2, 5, W, GRN, **GK)
    w = sw(b, 67.5, 107.1, -3.6); bay(w, 11.2, 20.4, 203.4, 219.6, 5, 8, W, GRN, **GK); w.face(20.6, 28.7, 203., 219.9, .03, C); bands(w, 20.6, 28.7, [g + H * k + e for k in range(4) for e in (.65, 3.28)])
    # the turrets at the ends of the cross arms: glass from top to bottom, a glass roof that climbs to the hill side
    for s, p0, p1 in ((1, 45., 48.7), (-1, -59.7, -56.)):
        w = sw(b, p0, p1, -16.); bay(w, .1, w.L - .1, 208.6, 220.4, 2, 6, W, GRN, **GK); w = se(b, -16., -4., p1) if s > 0 else nw(b, -16., -4., p0); u = (.1, 11.6) if s > 0 else (.4, 11.9); bay(w, *u, 208.6, 220.4, 5, 6, W, GRN, **GK)
        strip(b, [R(p0, -15.8), R(p1, -15.8)], [R(p0, -4.), R(p1, -4.)], 220.6, 224.4, 'dark', G1(1.8, 1.8, 1, 1, WHF, glass=GRN, mirror=.35, lit=.3, fw=.1))
        for p in (p0, p1): skin(b, [(*R(p, -15.8), 0)[:1] + (220.6,) + R(p, -15.8)[1:], (R(p, -4.)[0], 224.4, R(p, -4.)[1]), (R(p, -4.)[0], 220.6, R(p, -4.)[1])], W, (_A[0] * (1 if p == p1 else -1), 0, _A[1] * (1 if p == p1 else -1)))
        F(ne(b, p0, p1, -4.), C, 220., 224.4)
    # the glass ridge along the roof, white lattice over its south-east half, the glass house over the south-east door
    gp = G1(1.6, 1.8, 1, 1, WHF, glass=GRN, mirror=.35, lit=.25, fw=.12)
    for p0, p1, m, pt in ((-42., 31., 'dark', gp), (67.5, 98., W, None), (98., 115., 'dark', gp)):
        for q in (17.3, 24.3): strip(b, [R(p0, q), R(p1, q)], [R(p0, 20.8), R(p1, 20.8)], 220.5, 224.5, m, pt)
        if pt is None and near: [b.bar((R(p, q)[0], 220.7, R(p, q)[1]), (R(p, 20.8)[0], 224.7, R(p, 20.8)[1]), .08, W) for p in np.arange(68., 98., 2.4) for q in (17.2, 24.4)]
    for p, s in ((-42., -1), (31., 1), (67.5, -1), (115., 1)): skin(b, [(R(p, 17.3)[0], 220.5, R(p, 17.3)[1]), (R(p, 24.3)[0], 220.5, R(p, 24.3)[1]), (R(p, 20.8)[0], 224.5, R(p, 20.8)[1])], W, (_A[0] * s, 0, _A[1] * s))
    for w, n in ((se(b, 16.4, 28.9, 114.9), 6), (sw(b, 107.1, 114.9, 16.4), 4), (ne(b, 107.1, 114.9, 28.9), 4)): F(w, W, low, 220.5); bay(w, .3, w.L - .3, 206.6, 220.2, n, 7, W, GRN, **GK); glz(w, .6, w.L - .6, 203., 206., .03, n, 1, (.14, .20, .20), WHF, lit=.6)
    b.top(rq(107.1, 114.9, 16.4, 28.9), 220.4, W); blk(b, (107.1, 122.9, 16., 23.), 206., 206.7, W, W, par=0); near and [b.bar((R(p, q)[0], low, R(p, q)[1]), (R(p, q)[0], 206., R(p, q)[1]), .14, W) for p, q in ((122., 17.), (122., 22.))]; near and b.top(rq(107.1, 122.9, 16., 23.), 206., W, down=True)
    # roofs: plant rooms and the two landing discs
    for q, t, sd in (((-12, 8, -4, 2), 224.6, ('sw', 'se', 'ne', 'nw')), ((1, 8, 2, 17), 224.6, ('se', 'ne', 'nw')), ((-24, -8, 38, 49), 224.4, ('sw', 'se', 'ne', 'nw')), ((74, 87, 11, 14.5), 222.4, ('sw', 'se', 'ne', 'nw'))): blk(b, q, 219.8, t, C, Rf, sd, 0)
    near and [b.extrude(circle(*R(p, q), 8.4, 18), 219.9, 221.2, W, W) for p, q in ((-33., -7.), (21.5, -7.5))]
    # the ambulance porch: a thick white roof whose edges lean out, on two broad tapering legs and two posts
    O = [(17.3, -51.8), (34., -51.8), (28.2, -36.6), (20.2, -36.6)]; J = [(18.5, -50.6), (32.2, -50.6), (27.4, -37.), (20.8, -37.)]; b.frustum(RP(J), 207.3, RP(O), 208.9, W, W); near and b.top(RP(J), 207.3, W, down=True)
    for p, q, a in ((19.6, -48.6, 1.), (30.2, -48.6, 1.), (22., -39.4, .6), (26.6, -39.4, .6)): b.frustum(rq(p - a * .55, p + a * .55, q - a * .9, q + a * .9), low, rq(p - a, p + a, q - a * 1.4, q + a * 1.4), 207.35, W)
    # the bridge to the outpatient building: teal glass between white bands on slim posts
    run(b, [(-61.6, -2.6), (-86.6, -94.6)], 5., 206.6, 211.1, W, (.34, .62, .58), step=2.2, sill=.7, head=.8)
    for t in (.12, .42, .72): p, q = -61.6 - 25. * t, -2.6 - 92. * t; [b.bar((R(p + d, q)[0], 197., R(p + d, q)[1]), (R(p + d, q)[0], 206.7, R(p + d, q)[1]), .3, W) for d in (-1.9, 1.9)]
en('m9n', '#2b3c5e', .6)
# ---------------------------------------------------------------- John A. Moran Eye Center, 65 Mario Capecchi Drive (way 33909283, porch 1242571120)
# Seen: north-west and south-west: photographs "John A. Moran Eye Center (43917510235).jpg" (Ben P L, CC BY-SA 2.0) and "University-of-utah-moran-eye-center.jpg" (Chipeta, CC BY-SA 3.0), films 5bDsQbpWOq4 66 to 72 s, qAxmSKU_ujM 31 s.
# Not seen: south-east and north-east, plain. Estimates: the storey heights, the depth of the glass stair.
rc('m9m', '#603c36', '#55342f', .25, .2); en('m9q', '#4f362f', .85); en('m9d', '#2a2220', .7)
def moran(b):
    B, Q, W, D = 'enm9m', 'enm9q', 'enm9w', 'enm9d'; b.m = B; b.small = .7; near = not b.lod; low = 199.5; T1, T2 = 226.5, 234.4; H = 4.3; f0 = 206.45; wk = dict(glass=(.34, .43, .40), frame=(.30, .30, .27), mirror=.4, lit=.2, fw=.05)
    E1 = (153.8, 182.1, 187.4, 193., 196.5); cv1 = [(178., -36.5), (182.1, -32.7), (187.4, -30.), (193., -29.4)]; cv2 = [(200.1, -31.2), (204.1, -32.8), (207.5, -35.7), (210.5, -40.7)]; Gd = (.34, .50, .43); gk = dict(lit=.4, mirror=.42, fw=.035, cool=.2)
    P1 = [(153.7, 3.9), (153.8, -36.3)] + cv1 + [(196., -29.6), (196., 3.9)]; P2 = [(203.4, 3.9), (200.1, -24.)] + cv2 + [(238.6, -40.8), (238.6, 3.9)]
    # north-west block: twelve windows in the top row, nine in the rows below, the name over the blank corner
    w = nw(b, -36.3, 3.9, 153.75); L = w.L; q = 36.6 / 12; F(w, B, low, f0); w.face(0, 1.8, f0, T1, 0, B); w.face(38.4, L, f0, T1, 0, B); w.face(1.8, 38.4, f0 + 4 * H, T1, 0, B); grid(w, 1.8, 38.4, f0 + 3 * H, f0 + 4 * H, 12, 1, 1.35, 1.6, 1.3, B, **wk); grid(w, 1.8, 1.8 + 9 * q, f0, f0 + 3 * H, 9, 3, 1.35, 1.6, 1.3, B, **wk); w.face(1.8 + 9 * q, 38.4, f0, f0 + 3 * H, 0, B)
    ftext(w, 'JOHN A. MORAN EYE CENTER', 31.4, 224.7, .85, .1, 'enm9w', 'DejaVu Sans', 'bold', .03)
    w = sw(b, 153.8, 178., -36.4); L = w.L; F(w, B, low, f0); grid(w, .6, L - .8, f0, f0 + 4 * H, 7, 4, 1.35, 1.6, 1.3, B, **wk); [w.face(a, c, f0, T1, 0, B) for a, c in ((0, .6), (L - .8, L))]; w.face(.6, L - .8, f0 + 4 * H, T1, 0, B)
    w.face(L - 8.4, L - 1., low, 205., .02, D); near and [w.box(u - .4, u + .4, low, 205., 0, .12, B, bottom=False, top=0) for u in (L - 8.4, L - 4.7, L - 1.)]
    F(ne(b, 153.7, 196., 3.9), B, low, T1); b.top(RP(P1), T1 - .5, 'roofwhite'); near and b.parapet(RP(P1), T1 - .5, .5, .4, B)
    # south-east block, eight metres higher
    w = sw(b, 210.5, 238.6, -40.8); L = w.L; F(w, B, low, f0); grid(w, .8, L - .4, f0, f0 + 5 * H, 6, 5, 1.35, 1.6, 1.3, B, **wk); [w.face(a, c, f0, f0 + 5 * H, 0, B) for a, c in ((0, .8), (L - .4, L))]; w.face(0, L, f0 + 5 * H, T2, 0, B); [glz(w, 1.4 + 4.45 * i, 4.4 + 4.45 * i, 229.6, 231.4, .03, 1, 1, (.05, .05, .05), (.05, .05, .05), lit=0, mirror=.05) for i in range(6)]
    F(se(b, -40.8, 3.9, 238.6), B, low, T2); F(ne(b, 203.4, 238.6, 3.9), B, low, T2); F(b.wall(R(203.4, 3.9), R(200.1, -24.)), B, T1 - 2, T2); F(b.wall(R(200.1, -24.), R(200.1, -31.2)), B, T1 - 4, T2); b.top(RP(P2), T2 - .5, 'roofwhite'); near and b.parapet(RP(P2), T2 - .5, .5, .4, B)
    if near:                                                                                 # courses that stand out a little, every storey
        for w, L0 in ((nw(b, -36.3, 3.9, 153.75), 4), (sw(b, 153.8, 178., -36.4), 4), (sw(b, 210.5, 238.6, -40.8), 5)): [w.box(0, w.L, f0 + H * k + .12, f0 + H * k + .32, 0, .06, Q, sides=False) for k in range(L0 + 1)]
    # the hollow of green glass between them, a brick band above it, the clear stair in the middle
    for C, top, T in ((cv1, 221.3, T1), (cv2, 226.3, T2)):
        for a, c in zip(C, C[1:]):
            w = b.wall(R(*c), R(*a)); glz(w, 0, w.L, low, top, 0, max(1, round(w.L / 1.5)), 15, Gd, (.24, .27, .26), **gk); w.face(0, w.L, top, T, 0, B); near and [w.box(0, w.L, y - .05, y + .05, 0, .12, W, sides=False) for y in np.arange(203.6, top + .1, 1.43 * 1.5)]
    w = b.wall(R(200.1, -31.2), R(193., -29.4)); glz(w, 0, w.L, low, 227.6, -.9 if near else 0, 4, 12, (.52, .60, .58), (.62, .63, .62), lit=.9, mirror=.2, fw=.08, cool=.15); near and [w.box(0, w.L, y - .12, y + .12, -.9, -.6, W, sides=False) for y in (205.4, 209.7, 214., 218.3, 222.6, 227.5)]
    b.top(RP([(193., -29.4), (200.1, -31.2), (200.1, -24.), (203.4, 3.9), (196., 3.9)]), 227.6, 'roofwhite'); F(ne(b, 196., 203.4, 3.9), B, low, 227.7)
    # the porch: a white wing on one mast
    O = lambda u, v: (lambda a, c: (a[0] + (c[0] - a[0]) * u, a[1] + (c[1] - a[1]) * u))((193.8 + (199.5 - 193.8) * v, -29.5 - 1.5 * v), (191.9 + 5.6 * v, -39.8 - 1.4 * v)); n = 4 if near else 1; Y = lambda u: 205. + 1.9 * u ** 1.7
    for i in range(n):
        u, v = i / n, (i + 1) / n
        for y, d in ((0., (0, 1, 0)), (-.35, (0, -1, 0))):
            if y or 1: skin(b, [(R(*O(u, 0))[0], Y(u) + y, R(*O(u, 0))[1]), (R(*O(u, 1))[0], Y(u) + y, R(*O(u, 1))[1]), (R(*O(v, 1))[0], Y(v) + y, R(*O(v, 1))[1]), (R(*O(v, 0))[0], Y(v) + y, R(*O(v, 0))[1])], W, d)
        for s in (0, 1): skin(b, [(R(*O(u, s))[0], Y(u) - .35, R(*O(u, s))[1]), (R(*O(v, s))[0], Y(v) - .35, R(*O(v, s))[1]), (R(*O(v, s))[0], Y(v), R(*O(v, s))[1]), (R(*O(u, s))[0], Y(u), R(*O(u, s))[1])], W, (_A[0] * (2 * s - 1), 0, _A[1] * (2 * s - 1)))
    skin(b, [(R(*O(1, 0))[0], Y(1) - .35, R(*O(1, 0))[1]), (R(*O(1, 1))[0], Y(1) - .35, R(*O(1, 1))[1]), (R(*O(1, 1))[0], Y(1), R(*O(1, 1))[1]), (R(*O(1, 0))[0], Y(1), R(*O(1, 0))[1])], W, (-_A[1], 0, _A[0]))
    m = R(196.2, -32.); b.bar((m[0], low, m[1]), (m[0], 211., m[1]), .22, W, 6 if near else 4); near and [b.bar((m[0], 210.6, m[1]), (R(*O(u, v))[0], Y(u), R(*O(u, v))[1]), .035, W) for u, v in ((.95, .1), (.95, .9), (.55, .5))]
    blk(b, (216., 232., -9., -1.), 233.8, 238., Q, 'roofwhite', par=0); near and [b.extrude(circle(*R(p, q), .7, 8), 233.8, 237., 'steel', 'steel') for p, q in ((209., -8.), (213., -8.), (234., -30.))]
# ---------------------------------------------------------------- the white bridges over the campus streets (ways 1242571118, 1242571119, 1308075403)
# Seen: films 5bDsQbpWOq4 69 to 76 s, qAxmSKU_ujM 38 to 48 s, kKFJDqsn7V4 1081 to 1090 s, r7fjlizj-xc 20 to 48 s and 112 to 123 s, 5NYPkBCoplA 68 to 80 s. Estimates: the places of the posts except the tower beside HELIX.
def bridges(b):
    W = 'enm9w'; b.m = W; b.small = .5; g = (.36, .60, .58)
    run(b, [(111.8, 29.), (111.8, 96.)], 3.6, 215.9, 220.1, W, g); run(b, [(113.7, 37.2), (147.6, 7.6), (156., 4.8)], 4., 215.9, 220., W, g); run(b, [(147.4, 6.), (147.4, -55.2), (108.4, -116.2), (105.2, -116.2)], 4.2, 215.8, 220.2, 'enm9k', (.30, .38, .42), roof='enm9r', fr=(.16, .18, .19), sill=.3, head=.45, step=2.1)
    for p, q, a, c, y in ((111.8, 50., 2.6, 2., 201.), (111.8, 78., 2.6, 2., 202.), (130., 23., 2.4, 2.4, 201.), (147.4, 0., 3., 2.4, 200.), (147.4, -52., 3., 3., 199.), (110., -114.8, 5., 3.6, 193.5)): trestle(b, p, q, a, c, y - 1.5, 216., W, 3 if a < 4 else 4, .14 if a < 4 else .28)
# ---------------------------------------------------------------- HELIX, 30 North Mario Capecchi Drive (way 1202325907): white panel boxes over dark glass
# Seen: films 5NYPkBCoplA 0 to 8 s and 68 to 80 s (south-west, south-east, track side), r7fjlizj-xc 112 to 123 s (from the west). Not seen: the north-west end, plain. Estimates: the rhythm of the long side beyond its first bays.
en('m9h', '#babab8', .7, 'none', 3., course=1.45, block=3.6, joint=.03, js=.4, grime=.2); en('m9g', '#74777a', .7, 'none', 3., course=1.45, block=1.6, joint=.02, js=.3, grime=.2); en('m9e', '#a81e2c', .5); en('m9p', '#9b9da0', .7, 'none', 1., course=.34, block=.34, joint=.05, js=.7, grime=.1); en('m9o', '#5b3b2b', .7, 'none', 1., course=30., block=.16, joint=.03, js=.7, grime=.15)
DG = (.17, .22, .29); DF = (.07, .08, .09)
def helix(b):
    H_, G_, E, P_, W, O = 'enm9h', 'enm9g', 'enm9e', 'enm9p', 'enm9w', 'enm9o'; b.m = H_; b.small = .6; near = not b.lod; T = 221.4; lowW, lowE = 191.5, 196.; dk = dict(lit=.35, mirror=.5, fw=.06)
    A = [(73.2, -169.8), (73.3, -147.), (6.6, -146.1), (7.2, -109.4), (105.3, -110.6), (102.8, -170.2)]; X = cw(RP(A)); b.top(X, T - .6, W); near and b.parapet(X, T - .6, .6, .5, H_)
    # the box to the south-west: a white shell, four rows of tall windows, above it a storey of dark glass set back
    y0, y1 = 200.4, 216.9; f = (y1 - y0) / 4; d = .9
    def shell(w, sign):
        L = w.L; F(w, H_, lowW, 197.2); glz(w, .3, L - .3, 197.2, y0, 0 if b.lod else -1.4, round(L / 2.4), 1, DG, DF, **dk); soffit(w, 0, L, y0, -1.4, H_)
        near and [w.box(u - .3, u + .3, 197.2, y0, -1.4, -.6, H_, bottom=False, top=0) for u in np.linspace(.5, L - .5, max(3, round(L / 7)))]
        w.face(0, L, y0, y1, 0, H_); n = round(L / 4.9); q = (L - 1.6) / n
        for i in range(n):
            u = .8 + q * i
            for a, c in ((.35, 1.55), (1.8, 3.), (3.55, 4.15)): grid(w, u + a, u + c, y0, y1, 1, 4, c - a - .02, 2.9, .65, H_, o=.012, d=.4, glass=(.30, .44, .42), frame=(.35, .37, .37), mirror=.42, lit=.3)
        w.box(0, L, y1, y1 + .35, -1., .12, H_, always=True, sides=False); glz(w, 0, L, y1 + .35, T - .7, 0 if b.lod else -.9, round(L / 1.6), 1, DG, DF, **dk); w.box(0, L, T - .7, T, -.9, .15, H_, always=True)
        if sign: sign_(w, 1.4 if sign < 0 else 3.2, 218.35, 1.7)
    def sign_(w, u, v, h):
        if b.lod: return
        ftext(w, 'U', u + h * .55, v - .1, h * 1.1, .1, E, 'DejaVu Serif', 'bold', .04); ftext(w, 'HEALTH', u + h * 3.6, v + .1, h * .8, .1, E, 'DejaVu Sans', 'bold', .04)
    shell(b.wall(R(102.8, -170.2), R(73.2, -169.8)), 1); se_ = b.wall(R(105.3, -110.6), R(102.8, -170.2)); cut = 23.4; k = .0419
    wse = b.wall(R(102.8 + 23.4 * k, -146.8), R(102.8, -170.2)); shell(wse, -1); F(b.wall(R(73.2, -169.8), R(73.3, -147.)), H_, lowW, T)
    # a strip of dark glass, then the long part: a white frame, inside it groups of grey panels, windows and pierced white screens
    def groups(w, L_, y0, y1, u0=0., u1=None):
        """Openings (from, to) through two storeys, twice over each other: windows and grey panels inside, pierced white screens with a dark wave in front."""
        u1 = w.L if u1 is None else u1; w.face(u0, u1, y0, y1, 0, H_); h = (y1 - y0 - 1.1) / 2
        for j in range(2):
            y = y0 + .35 + (h + .35) * j; t = y + h - .5
            for i, (a, c) in enumerate(L_):
                n = max(2, round((c - a) / 1.75)); q = (c - a) / n; grid(w, a, c, y, t, n, 2, q - .12, 2.35, h / 2 - .25 - 2.4, G_, o=.02, d=.25, glass=(.30, .36, .38), frame=DF, mirror=.45, lit=.35)
                if not near: continue
                [w.face(a + q * k_, a + q * (k_ + 1), y, t, .035, G_) for k_ in range(2, n, 4)]; w.box(a, c, y - .12, y, 0, .12, H_, sides=False)
                m = max(1, round((c - a) / 5.6))
                for k_ in range(m):
                    v = a + (c - a) * (k_ + .62) / m - .5; v = min(v, c - 1.05); w.box(v, v + 1., y, t, .16, .24, P_, bottom=False, top=0); g_ = 6; X_ = [(v + .5 + .22 * math.sin(e * 1.1 + i + j), y + (t - y) * e / g_) for e in range(g_ + 1)]
                    (k_ + i) % 2 or [w.quad([(p_[0] - .09, p_[1], .25), (p_[0] + .09, p_[1], .25), (q_[0] + .09, q_[1], .25), (q_[0] - .09, q_[1], .25)], None, 'dark') for p_, q_ in zip(X_, X_[1:])]
    w = b.wall(R(105.3, -110.6), R(102.8 + 23.4 * k, -146.8)); L = w.L; F(w, H_, lowW, 194.6); glz(w, 0, 5., 194.6, T, -.4 if near else 0, 3, 7, DG, DF, **dk); glz(w, 5., L, 194.6, 200.2, -.8 if near else 0, 14, 1, DG, DF, **dk); near and w.quad([(5., 194.6, 0), (5., 194.6, -.8), (5., 200.2, -.8), (5., 200.2, 0)], w.N(1, 0, 0), H_)
    soffit(w, 5., L, 200.2, -.8, H_); groups(w, [(6.2, 16.6), (18.2, 26.), (28.2, 34.)], 200.2, T, 5., L); w.box(5., L, 200., 200.25, 0, 1.5, H_, always=True); near and [w.box(u - .35, u + .35, 194.6, 200.2, -.8, 0, H_, bottom=False, top=0) for u in np.linspace(5.4, L - .4, 6)]
    # the side along the tracks: the same frame in two halves, between them the block with the red sign and a wall of dark glass, a white porch and a field of brown slats
    w = b.wall(R(7.2, -109.4), R(105.3, -110.6)); L = w.L; U = lambda p: (105.3 - p) * L / 98.1; a, c = U(82.5), U(75.2)
    F(w, H_, lowE, 198.4); groups(w, [(1., 7.3), (8.2, 13.6), (14.4, a - 1.2)], 203.4, T, 0, a); groups(w, [(U(60.4), U(49.6)), (U(48.4), U(42.4)), (U(41.2), U(30.4)), (U(29.2), U(23.2)), (U(22.), U(13.6)), (U(12.4), U(8.4))], 203.4, T, U(61.6), L)
    for u0, u1, n in ((0, a, 7), (U(61.6), L, 16)): glz(w, u0, u1, 198.4, 203.4, -.9 if near else 0, n, 1, DG, DF, **{**dk, 'lit': .6}); soffit(w, u0, u1, 203.4, -.9, H_)
    near and [w.box(u - .4, u + .4, 198.4, 203.4, -.9, .35, H_, bottom=False, top=0) for u in (*np.linspace(.4, a - .4, 4), *np.linspace(U(61.6) + .4, L - .4, 8))]; near and w.box(a - 7.6, a - .4, 198.4, 203.2, -.9, -.6, O, bottom=False)
    w.box(a, c, lowE, T + .5, 0, 1.6, H_, always=True, bottom=False); glz(w, c, U(61.6), 198.4, T, 0, 7, 7, DG, DF, **dk); near and [w.box(c, U(61.6), y - .06, y + .06, 0, .12, 'steel', sides=False) for y in np.arange(203.4, T, 3.3)]
    ftext(w, 'U', (a + c) / 2, 216.6, 2.6, 1.64, E, 'DejaVu Serif', 'bold', .04); ftext(w, 'HEALTH', (a + c) / 2, 215.2, 1., 1.64, E, 'DejaVu Sans', 'bold', .04)
    w.box(c - .2, U(62.4), 201.6, 202.5, 0, 3.8, W, always=True); near and [w.box(u - .3, u + .3, lowE, 201.6, .2, 3.7, W, bottom=False, top=0) for u in (U(62.8),)]
    # the long side to the south-west: five storeys in the same white frame; a low white porch before the door
    w = b.wall(R(73.3, -147.), R(6.6, -146.1)); L = w.L; F(w, H_, lowW, 197.4); glz(w, .4, L - .4, 197.4, 203.4, 0 if b.lod else -.5, 24, 1, DG, DF, **dk); soffit(w, 0, L, 203.4, -.5, H_); groups(w, [(1.2, 9.8), (11., 16.6), (17.4, 31.6), (32.8, 39.6), (40.6, 52.2)], 203.4, T, 0, L); glz(w, 53.4, L - .1, 203.8, 212., .03, 7, 2, DG, DF, **dk); glz(w, 53.4, L - .1, 212.7, 220.6, .03, 7, 2, DG, DF, **dk); w.box(46.6, 59.4, 202.2, 203.6, 0, 6., W, always=True); b.lod or w.box(46.6, 47.2, lowW, 202.2, 0, 6., W, top=0, bottom=False); ftext(w, 'HELIX TOWER', 51., 202.65, .5, 6.04, 'dark', 'DejaVu Sans', 'bold')
    near and [w.box(u - .35, u + .35, 197.4, 203.4, -.5, .1, H_, bottom=False, top=0) for u in np.linspace(.4, L - .4, 11)]
    F(b.wall(R(6.6, -146.1), R(7.2, -109.4)), H_, lowW, T)
    for q, t in (((20., 34., -134., -124.), 222.2), ((58., 84., -136., -124.), 222.2)): blk(b, q, T - .8, t, 'machine', 'roofwhite', par=0)
# ---------------------------------------------------------------- University of Utah Hospital, 50 North Medical Drive (way 256617556): the entrance court between two wings in a V, the white middle tower, the lower parts to the north-east
# Seen: the court: "University of Utah Hospital in 2009.JPG" (University of Utah Health Care, CC BY-SA 3.0), film kKFJDqsn7V4 1050 to 1071 s; the side above the car park: 5bDsQbpWOq4 74 to 84 s; the south-east side: 3FM_vOPNMjo 38 to 47 s, 5NYPkBCoplA 85 to 90 s.
# Not seen: the north-east side, plain. Estimates: the storey heights, the number of openings in the white walls, how deep the glass bays stand out. The link to the old School of Medicine (way 256617558) went with it in 2025.
rc('m9u', '#684c40', '#5d4438', .25, .2); en('m9t', '#a39787', .8); en('m9v', '#b1b0ab', .7, 'plaster', 3., grime=.25); en('m9b', '#8f8877', .7, 'metal', 2., course=.6, block=6., joint=.02, js=.3, grime=.2); en('m9f', '#a4a6a4', .6)
BLU = (.36, .52, .64)
def hospital(b):
    B, T_, V, Fa, W, Bg = 'enm9u', 'enm9t', 'enm9v', 'enm9f', 'enm9w', 'enm9b'; b.m = B; b.small = .8; near = not b.lod; low = 212.; g, T = 219.3, 242.3; y1, y2, y3, y4, y5 = 224.8, 229.1, 233.4, 237.7, 241.1; dk = dict(lit=.35, mirror=.5, fw=.06)
    V2 = [(29.5, 141.3), (29.5, 138.), (35.2, 138.), (38.2, 134.1), (106., 134.1), (106., 173.), (118., 173.), (118., 184.5), (90., 184.5), (90., 202.), (97., 204.5), (103., 198.5), (113., 198.5), (113., 203.), (104.5, 203.), (104.5, 240.), (42.4, 240.), (42.4, 237.7), (30.8, 237.6), (30.8, 233.7), (78.5, 189.6)]
    X = RP(V2); w_ = [b.wall(X[k], X[(k + 1) % len(X)]) for k in range(len(X))]; probe = b.wall(X[3], X[4]); flip = probe.n[0] * _A[1] - probe.n[1] * _A[0] > 0; WL = [b.wall(X[(k + 1) % len(X)], X[k]) if flip else b.wall(X[k], X[(k + 1) % len(X)]) for k in range(len(X))]
    b.top(X, T - .5, 'roofwhite'); near and b.parapet(X, T - .5, .5, .5, Fa); b.top(RP([(90., 184.5), (112.5, 184.5), (112.5, 198.5), (103., 198.5), (97., 204.5), (90., 202.)]), 225., 'roofwhite')
    for k, w in enumerate(WL):
        if k in (3, 19, 20): continue
        F(w, B, low if k not in (5, 6, 7, 8, 9, 10, 11, 12, 13) else 224., T)
    def ribbon(w, a, c, n):
        """The top storey: a band of blue glass set back under a pale eave."""
        o = -.7 if near else 0; w.face(a, c, y4, y4 + .5, o, B); glz(w, a, c, y4 + .5, y5, o, n, 2, BLU, (.12, .13, .14), **dk); w.box(a, c, y5, T, -.7, 1.3, Fa, always=True); near and w.quad([(a, y4, o), (c, y4, o), (c, y4, 0), (a, y4, 0)], (0, 1, 0), T_)
        near and [w.box(u - .2, u + .2, y4, y5, -.7, -.2, Fa, bottom=False, top=0) for u in np.linspace(a + .3, c - .3, max(3, round((c - a) / 5.6)))]
    def splay(w, u, wd, y, h, d=1.2):
        """A glass bay that opens towards one side under a pale head."""
        if not near: w.box(u - wd / 2, u + wd / 2, y, y + h, 0, d, V, always=True, front=False); return glz(w, u - wd / 2, u + wd / 2, y + .3, y + h - 1.1, d + .02, 2, 1, BLU, (.5, .5, .48), **dk)
        a, c = u - wd / 2, u + wd / 2; e = .45
        for (p_, o_), (q_, r_) in (((a, 0), (a + e, d)), ((c - e, d), (c, 0))): w.quad([(p_, y, o_), (q_, y, r_), (q_, y + h, r_), (p_, y + h, o_)], w.N(-d if p_ == a else d, 0, e), V)
        w.face(a + e, c - e, y + h - 1.2, y + h, d, V); w.face(a + e, c - e, y, y + .3, d, V); glz(w, a + e, c - e, y + .3, y + h - 1.2, d - .06, 2, 2, BLU, (.55, .55, .53), **dk); w.quad([(a, y + h, 0), (c, y + h, 0), (c - e, y + h, d), (a + e, y + h, d)], (0, 1, 0), V); w.quad([(a, y, 0), (c, y, 0), (c - e, y, d), (a + e, y, d)], (0, -1, 0), V)
    def corner(w, a, c, y0, top): glz(w, a, c, y0, top, .3 if near else .03, max(2, round((c - a) / 1.5)), 9, (.26, .36, .46), (.10, .11, .12), **dk); near and [w.box(a, c, y - .1, y + .1, .2, .5, Fa, sides=False) for y in np.linspace(y0 + .1, top - .1, 6)]
    # south wing, court side, from the hollow outward: dark glass, the brick tower with its strip of white and glass, eight bays, the glass corner
    w = WL[20] if abs(WL[20].L - 68.8) < 1 else WL[19]; e = WL[19] if w is WL[20] else WL[20]; L = w.L; F(w, B, low, y4); w.face(0, L, y4, T, 0, B) if b.lod else [w.face(a, c, y4, T, 0, B) for a, c in ((0, 16.5), (61.5, L))]
    glz(w, .1, 5.5, y1, y5, .03, 3, 8, (.26, .36, .44), (.10, .11, .12), **dk); w.box(5.8, 16.4, low, T + .7, 0, 1., B, always=True, bottom=False); glz(w, 8.6, 11.2, y1, y5, 1.03, 2, 4, BLU, WHF, **dk); near and [w.box(8.4, 11.4, y - .55, y + .55, 1., 1.2, V) for y in (y1, y2, y3, y4)]
    q = 45. / 8; f = dict(glass=(.12, .14, .16), frame=(.20, .19, .18), mirror=.35, lit=.3)
    for k in range(8):
        a = 16.5 + q * k; grid(w, a + 1.5, a + q - 1.5, y1, y3, 1, 2, q - 3.1, 2.3, 1.1, T_, 2, 1, o=.02, **f); near and [w.box(a + .05, a + .5, g, y4, 0, .22, B, bottom=False), w.box(a + .5, a + q, y1 + 4.3 * 1 - .12, y1 + 4.3 + .12, 0, .08, T_, sides=False), w.box(a + .5, a + q, y3 - .3, y3, 0, .12, T_, sides=False)]; splay(w, a + q / 2 + .2, 3.7, y3 + .1, 3.9)
        glz(w, a + .7, a + q - .2, g + .2, y1 - .7, .02, 3, 1, (.14, .17, .19), (.35, .35, .34), **{**dk, 'lit': .7})
    ribbon(w, 16.5, 61.5, 28); corner(w, 61.6, L, g, y5 + .6)
    w.box(14., 66., 224.3, 225.1, 4.5, 12., Fa, always=True); near and [w.box(u - .2, u + .2, 224.4, 225., 0, 4.5, Fa) for u in np.linspace(16., 64., 7)]; near and [w.box(u - .25, u + .25, low + 5, 224.3, 10., 10.5, Fa, bottom=False, top=0) for u in np.linspace(16., 64., 7)]
    # the middle and the north wing: glass corner, five bays, the brick tower with the name, two bays, the hollow
    L = e.L; F(e, B, low, y4); e.face(0, L, y4, T, 0, B) if b.lod else [e.face(a, c, y4, T, 0, B) for a, c in ((0, 8.), (41., 47.5))]; corner(e, .1, 5.6, g, 240.6); e.box(41., 47.5, low, T + .7, 0, 1., B, always=True, bottom=False); glz(e, 60.2, L - .1, y1, y4, .03, 3, 7, (.26, .36, .44), (.10, .11, .12), **dk)
    for a, n in ((8.2, 5), (47.8, 2)):
        for k in range(n):
            u = a + 6.4 * k + 3.2; [splay(e, u, 4.6, y, 4.1) for y in (y2 + .1, y3 + .1)]; grid(e, u - 2., u + 2., y1, y2, 1, 1, 3.6, 2.2, 1.1, T_, 2, 1, o=.02, **f); glz(e, u - 2.4, u + 2.4, g + .2, y1 - .7, .02, 3, 1, (.14, .17, .19), (.35, .35, .34), **{**dk, 'lit': .7})
    ribbon(e, 8.2, 41., 20); ribbon(e, 47.6, L, 10); e.box(20., 60., 224.2, 224.8, 0, 3., Fa, always=True)
    for t, v, h in (('GEORGE S. & DOLORES DORE ECCLES', 239.6, .32), ('CRITICAL CARE PAVILION', 238.9, .45)): ftext(e, t, 44.25, v, h, 1.03, W, 'DejaVu Sans', 'bold', .05)
    # above the car park: eight columns of paired dark windows, the ribbon, blue glass at both corners
    w = WL[3]; L = w.L; w.face(0, L, low, y4, 0, B); w.face(0, 4.2, y4, T, 0, B); w.face(L - 4.2, L, y4, T, 0, B); grid(w, 5., L - 5., 221.6, y4, 8, 4, 4.6, 1.9, 1.1, B, 2, 1, **{**f, 'fw': .5, 'frame': (.13, .075, .05)}); ribbon(w, 4.2, L - 4.2, 36)
    corner(w, .1, 4., 221., y5 + .4); corner(w, L - 4., L - .1, 221., y5 + .4); [corner(WL[k], .05, WL[k].L - .05, g, y5 + .6) for k in (0, 1, 2)]
    # the round glass hall with its terrace
    D = [(62.4, 173.7), (59.2, 176.6), (56.9, 179.2), (53.7, 184.4), (51.4, 190.), (50.2, 195.9), (52.8, 197.3), (57.4, 199.9), (62., 200.), (62., 204.8)] if near else [(62.4, 173.7), (56.9, 179.2), (51.4, 190.), (50.2, 195.9), (57.4, 199.9), (62., 204.8)]
    for a, c in zip(D, D[1:]):
        w = b.wall(R(*a), R(*c)); w.face(0, w.L, low, g + .1, 0, V); glz(w, 0, w.L, g + .1, 228.7, 0, max(1, round(w.L / 1.6)), 5, (.30, .42, .46), (.62, .62, .60), **{**dk, 'fw': .1}); w.box(0, w.L, 228.7, 229.3, -.3, .5, W, always=True, sides=False); near and w.box(0, w.L, 223.9, 224.5, 0, .5, W, sides=False)
    b.top(RP(D + [(78.5, 189.6)]), 228.9, 'roofwhite'); near and ftext(b.wall(R(56.9, 179.2), R(51.4, 190.)), 'UNIVERSITY HOSPITAL', 6., 223.98, .42, .53, 'enm9e', 'DejaVu Sans', 'bold', .04)
    # plant rooms in beige metal
    b.extrude(RP([(64., 232.), (64., 219.), (81., 204.), (90., 212.), (90., 232.)]), T - .6, 247.3, Bg, 'roofwhite'); blk(b, (96., 106., 217., 229.), T - .6, 247.2, Bg, par=0); near and blk(b, (87., 96., 158., 167.), T - .6, 246.2, Bg, par=0); near and [b.extrude(circle(*R(p, q), .8, 8), 241.8, 245.2, 'steel', 'steel') for p, q in ((66., 160.), (70., 160.), (74., 160.))]
    # the white tower and what surrounds it
    def white(w, s, lo, hi, c):
        y0 = low if s == 'se' else 224.; L = w.L; F(w, V, y0, w.t_)
        if s != 'se' or L < 5: return
        n = max(1, round(L / 5.6)); q = L / n
        for k in range(7):
            y = 217.4 + 4.35 * k
            if y + 2.5 > w.t_: break
            if near: [w.face(q * i + .7, q * i + q - .7, y, y + 2.1, .02, B) for i in range(n)]; [glz(w, q * i + a, q * i + a + .95, y + .1, y + 1.9, .04, 1, 1, (.14, .16, .18), (.10, .10, .10), **dk) for i in range(n) for a in (.8, q * .55)]
            else: w.face(.7, L - .7, y, y + 2.1, .02, B)
    def wh(t): return lambda w, *a: (setattr(w, 't_', t), white(w, *a))
    mass(b, [(116.8, 164.7, 141.4, 194.), (164.7, 171., 136., 194.), (171., 173.2, 183.2, 193.4)], low, 247.4, wh(247.4), 'roofwhite', V); mass(b, [(132.4, 180.4, 193.4, 241.5)], low, 238.7, wh(238.7), 'roofwhite', V); blk(b, (141., 180.4, 225., 241.4), 238., 242.6, V, par=0); blk(b, (130., 163., 152., 185.), 246.8, 251.5, V, par=0)
    X = blk(b, (114., 136., 184.6, 199.), 224., 252.6, V); blk(b, (121., 133., 185.4, 198.4), 252., 255.4, V, par=0); w = X['nw']; b.lod or (w.poly(ell(3.1, 249.6, .85, .85, 18), .02, 'enm9e'), w.poly(ell(3.1, 249.75, .42, .5, 12), .03, V)); ftext(w, 'University Health Care', 8.7, 249.6, .72, .03, 'dark', 'DejaVu Serif', 'bold', .04); ftext(w, 'University Hospital', 7.1, 248.5, .55, .03, 'enm9g', 'DejaVu Serif', 'normal', .05)
    for q, t, sd in (((116.9, 130., 126.1, 141.4), 247.6, ('se', 'nw')), ((106., 118., 135.6, 173.), 225.6, ('sw',)), ((130., 164.7, 126.1, 141.4), 225.4, ('sw',)), ((104.5, 132.4, 203., 214.5), 238.4, ('ne', 'sw')), ((104.5, 126., 231., 240.), 238.4, ('ne', 'sw', 'se')), ((104.5, 132.4, 214.5, 240.), 233.5, ('ne',)), ((134., 168., 241.5, 254.), 229.6, ('se', 'ne', 'nw')), ((168., 193., 241.5, 252.), 225.4, ('se', 'ne')), ((180.4, 193., 221., 241.5), 225.4, ('sw', 'se')), ((81.6, 96.6, 240., 251.6), 225.6, ('se', 'ne', 'nw')), ((104.5, 126.4, 240., 248.7), 225.6, ('se', 'ne', 'nw'))): blk(b, q, low, t, V if q[0] > 100 else B, 'roofwhite', sd, .3)
# ---------------------------------------------------------------- the Acute Care Complex of the hospital (way 882008362): a brick podium, a box of teal glass over it, a set-back ribbed storey with the red name
# Seen: south-west and south-east: films 5bDsQbpWOq4 69 to 84 s, KJM4uqcx3ow 137 to 142 s, 5NYPkBCoplA 85 to 90 s. Not seen: the north-east side, plain. Estimates: which panes are lighter and darker, the open decks behind the trees.
rc('m9a', '#6b5046', '#60483f', .22, .15); en('m9j', '#3f4346', .5, 'metal', 2., grime=.15); en('m9i', '#9a9ea1', .45, 'metal', 2., course=.42, block=30., joint=.05, js=.5, grime=.12); en('m9x', '#4a403a', .7)
def acute(b):
    A_, J_, I_, X_, E = 'enm9a', 'enm9j', 'enm9i', 'enm9x', 'enm9e'; b.m = A_; b.small = .7; near = not b.lod; low, T1, T2, T3 = 199., 234.2, 247.4, 253.; dk = dict(lit=.35, mirror=.5, fw=.06); p0, p1, q0, q1, pm = 113.7, 224.6, 87.2, 126.1, 190.5; TE = (.34, .58, .56)
    s, e, n, w = sw(b, p0, p1, q0), se(b, q0, q1, p1), ne(b, p0, p1, q1), nw(b, q0, q1, p0); [F(x, A_, low, T1) for x in (s, n, w)]; b.top(rq(p0, p1, q0, q1), T1 - .4, 'roofwhite')
    s.box(0, s.L, T1 - 1.5, T1, 0, .9, J_, always=True); e.box(0, e.L, T1 - 1.5, T1, 0, .9, J_, always=True)
    for p in (128., 146., 164., 182., 200.):
        a, c = p - p0 - 2.6, p - p0 + 2.6; glz(s, a, c, 220.4, 231.2, .02, 3, 6, (.18, .28, .29), (.09, .10, .11), **dk)
        if near: [s.box(u - .15, u + .15, 220.3, 231.3, 0, .5, J_) for u in (a, c)]; s.box(a, c, 231.1, 231.4, 0, .5, J_)
    for u in (92., 94.6, 97.2, 99.8): s.face(u, u + .55, 221.5, 230.5, .02, 'dark')
    glz(s, 103.9, s.L, 219.4, 231.6, .03, 4, 6, (.20, .32, .33), (.09, .10, .11), **dk)
    # south-east end: three storeys of glass on legs beside closed brick
    c = 29.5; e.face(c, e.L, low, T1, 0, A_); e.face(0, c, 231.6, T1, 0, A_); glz(e, 0, c, 219.4, 231.6, .0, 18, 6, (.20, .32, .33), (.09, .10, .11), **dk); d = 4. if near else 0.; e.face(0, c, low, 219.4, -d, X_); soffit(e, 0, c, 219.4, -d, J_); near and [e.box(u - .5, u + .5, low, 219.4, -1.2, -.1, 'slab', bottom=False, top=0) for u in np.linspace(.8, c - .8, 5)]
    near and [e.box(0, c, y - .18, y + .18, 0, .2, J_, sides=False) for y in (219.5, 223.5, 227.5)]; near and e.quad([(c, low, -d), (c, low, 0), (c, 219.4, 0), (c, 219.4, -d)], e.N(-1, 0, 0), A_)
    # the glass box: three storeys of teal panes, lighter and darker ones between, a dark metal frame round each face
    rnd = np.random.default_rng(7)
    for x, m in ((sw(b, p0, pm, q0), 38), (se(b, q0, q1, pm), 19), (nw(b, q0, q1, p0), 19)):
        L = x.L; x.face(0, L, T1 - .4, T2, 0, J_); a, c, v0, v1 = .8, L - .8, T1 + .5, T2 - .9; Q = (c - a) / m; H = (v1 - v0) / 9; glz(x, a, c, v0, v1, .02, m, 9, TE, (.12, .17, .17), **dk)
        if near:
            for g_, k in (((.17, .30, .31), m), ((.55, .80, .76), m)):
                for _ in range(k): i, j, r_ = int(rnd.integers(0, m - 3)), int(rnd.integers(0, 9)), int(rnd.integers(1, 4)); glz(x, a + Q * i, a + Q * (i + r_), v0 + H * j, v0 + H * (j + 1), .04 + .004 * (_ % 4), r_, 1, g_, (.12, .17, .17), **dk)
            x.box(0, L, T2 - .9, T2, 0, .7, J_); x.box(0, L, T1 - .1, T1 + .5, 0, .7, J_); [x.box(u, u + .8, T1 + .5, T2 - .9, 0, .7, J_, bottom=False, top=0) for u in (0, L - .8)]
    F(ne(b, p0, pm, q1), J_, T1 - .4, T2); b.top(rq(p0, pm, q0, q1), T2 - .3, 'roofwhite')
    X = blk(b, (118., 187.6, 94.6, 120.6), T2 - .4, T3, I_, 'roofwhite', par=0); x = X['sw']; b.frustum(rq(118., 187.6, 90., 94.7), T2 + 1.6, rq(118., 187.6, 93.8, 94.7), T3, I_, I_); near and [x.box(u - .12, u + .12, T2 - .3, T2 + 1.7, 0, 4.4, J_, sides=True) for u in np.linspace(.3, x.L - .3, 9)]
    v = sw(b, 118., 187.6, 90.); b.lod or (v.box(1., 12.6, T2 + 1.5, T3 - .1, -.6, .05, W_ := 'enm9w'), ftext(v, 'U', 2.6, T2 + 2.3, 2.2, .08, E, 'DejaVu Serif', 'bold', .04), ftext(v, 'HEALTH', 7.9, T2 + 3., 1.45, .08, E, 'DejaVu Sans', 'bold', .04), ftext(v, 'UNIVERSITY OF UTAH', 7.9, T2 + 2.2, .5, .08, E, 'DejaVu Sans', 'bold', .06))
    # two open decks at the foot, over the planted slope
    u1 = 55.5; [s.box(0, u1, y - .45, y, 0, 5.2, X_, always=True) for y in (219.2, 215.)]; near and [s.box(u - .16, u + .16, low, 218.8, 4.8, 5.1, X_, bottom=False, top=0) for u in np.linspace(.4, u1 - .4, 10)]; near and [s.box(0, u1, y, y + .07, 5., 5.08, X_, sides=False) for y in (215.5, 216.1)]
# ---------------------------------------------------------------- Spencer S. Eccles Health Sciences Library (way 238499472): a pale concrete storey over a dark recess
# Seen: the south-west side and the roof from 200 m, film 5NYPkBCoplA 85 to 90 s. Not seen: the other three sides, plain. Estimates: the depth of the recess, its glass. The terrace and the garage below it belong to the ground and are left out.
en('m9l', '#8c8b88', .8, 'concrete', 3., course=5.8, block=1.5, joint=.025, js=.35, grime=.3); rc('m9z', '#5c4039', '#523a34', .25, .15)
def hslib(b):
    C, Z, K = 'enm9l', 'enm9z', 'enx1k'; b.m = C; b.small = .5; near = not b.lod; low, y0, T = 209., 219.7, 225.5; P = [(332.4, 208.6), (332.4, 182.), (355.7, 182.1), (355.7, 180.1), (384.9, 180.1), (384.9, 222.5), (363.4, 222.5), (363.4, 208.7)]
    X = RP(P); b.top(X, T - .35, 'roofwhite'); near and b.parapet(X, T - .35, .35, .4, C); [F(w, C, low, T) for w in (nw(b, 182., 208.6, 332.4), ne(b, 332.4, 363.4, 208.65), nw(b, 208.7, 222.5, 363.4), ne(b, 363.4, 384.9, 222.5), se(b, 180.1, 222.5, 384.9))]
    def over(w, a, c, d):
        """The storey under the overhang: a low wall, dark glass, soffit and returns."""
        o = -d if near else 0; w.face(a, c, low, 216.3, o, C); glz(w, a, c, 216.3, y0, o, max(2, round((c - a) / 2.2)), 1, (.12, .15, .16), (.10, .10, .10), lit=.5, mirror=.4); soffit(w, a, c, y0, -d, C)
        near and [w.quad([(u, low, 0), (u, low, -d), (u, y0, -d), (u, y0, 0)], w.N(e, 0, 0), C) for u, e in ((a, 1), (c, -1))]
    w = sw(b, 332.4, 355.7, 182.); L = w.L; w.face(0, L, y0, T, 0, C); over(w, 0, L, 2.8); w = sw(b, 355.7, 384.9, 180.1); L = w.L; w.face(0, 14.2, y0, T, 0, C); over(w, 0, 6.6, 3.4); w.face(6.6, 13.4, low, y0, -.25 if near else 0, Z); w.face(13.4, 14.2, low, y0, -.25 if near else .02, K); w.face(14.2, L, low, T, 0, C)
    F(nw(b, 180.1, 182.05, 355.7), C, y0, T)
    if near:
        for k in range(4): b.frustum(rq(343.4 + 3.7 * k, 346.2 + 3.7 * k, 196.4, 198.9), 225.1, rq(343.4 + 3.7 * k, 346.2 + 3.7 * k, 198.3, 198.9), 226.3, 'steel', 'steel')
        for q in ((364.6, 372.6, 193.4, 194.4), (364.6, 372.6, 200.6, 201.6)): blk(b, q, 226.2, 227.3, C, C, par=0); blk(b, (*q[:2], q[2], q[3]), 226.2, 226.21, C, C, (), 0)
        for q in ((364.6, 365.6, 194.4, 200.6), (371.6, 372.6, 194.4, 200.6)): blk(b, q, 226.2, 227.3, C, C, ('se', 'nw'), 0)
        for p in (365.1, 372.1):
            for q in (193.9, 201.1): b.bar((R(p, q)[0], 225., R(p, q)[1]), (R(p, q)[0], 226.3, R(p, q)[1]), .4, C)
# ---------------------------------------------------------------- Emma Eccles Jones Medical Research Building (way 238499471): five storeys of brown brick, closed towards the south-east but for one glazed strip
# Seen: south-east end and south-west side: film kKFJDqsn7V4 1073 to 1080 s. Not seen: north-west end and north-east side, plain. Estimates: the length of the window ribbons.
rc('m9y', '#56463f', '#4c3e38', .25, .18); en('m9aa', '#a9aaa8', .6, 'none', 3., course=1.65, block=1.55, joint=.03, js=.35, grime=.15)
def jones(b):
    B, N_, W = 'enm9y', 'enm9aa', 'enm9w'; b.m = B; b.small = .7; near = not b.lod; low, T, H = 227., 258.8, 4.25; dk = dict(lit=.25, mirror=.42, fw=.05); DGs = (.12, .14, .15)
    P = [(438.6, 361.8), (438.6, 335.6), (518., 335.6), (518., 360.8), (485.2, 361.8)]; X = RP(P); b.top(X, 256., 'roofwhite'); near and b.parapet(X, 256., T - 256., .4, B); F(nw(b, 335.6, 361.8, 438.6), B, low, T); F(b.wall(R(438.6, 361.8), R(485.2, 361.8)), B, low, T); F(b.wall(R(485.2, 361.8), R(518., 360.8)), B, low, T)
    # south-west: five rows, ribbons that end in single upright windows
    w = sw(b, 438.6, 518., 335.6); L = w.L; F(w, B, low, T)
    for k, n in enumerate((6, 6, 6, 5, 4)):
        y = 232.3 + H * k; a = L - 6.; [glz(w, a - 3.1 * j - 1.15, a - 3.1 * j, y, y + 2.1, .02, 1, 1, DGs, (.30, .29, .27), **dk) for j in range(n)] if near else grid(w, a - 3.1 * n, a, y - .2, y + 2.3, n, 1, 1.15, 2.1, .2, B, o=.02, glass=DGs, mirror=.4); glz(w, 14.2, a - 3.1 * n - .8, y + .1, y + 2., .02, 22, 1, DGs, (.10, .10, .10), **dk)
        near and w.box(14.2, a - 3.1 * n - .8, y - .05, y + .1, 0, .1, N_)
    # its far corner: a white box glazed in strips, a little in front
    x = b.wall(R(452.1, 333.7), R(439.3, 332.7)); [F(q_, N_, low, 257.2) for q_ in (x, b.wall(R(452.1, 335.6), R(452.1, 333.7)), b.wall(R(439.3, 332.7), R(438.6, 335.6)))]; b.top(RP([(439.3, 332.7), (452.1, 333.7), (452.1, 335.6), (438.6, 335.6)]), 257.2, N_); [glz(x, .3, x.L - .3, 232. + H * k, 234.6 + H * k, .02, 8, 1, (.24, .30, .32), WHF, **dk) for k in range(6)]
    # south-east end: a strip of white panels over dark glass with thin white lines, the closed brick with the name
    e = se(b, 335.6, 360.8, 518.); L = e.L; F(e, B, low, T); o = .03; e.face(1.1, 10.2, 250.6, 257.4, o, N_); glz(e, 1.1, 10.2, low + 1.5, 250.6, o, 3, 9, (.10, .10, .10), (.07, .07, .07), **dk); near and [e.box(1.1, 10.2, y, y + .1, 0, .12, W, sides=False) for y in np.arange(231., 250.4, 1.18)]; e.face(10.2, 10.6, low, T, o, 'dark')
    e.box(10.6, L, low, T, 0, .25, B, bottom=False, always=True); [ftext(e, t, u, v, .66, .28, W, 'DejaVu Sans', 'bold', .035) for t, u, v in (('EMMA ECCLES JONES', 16.6, 256.1), ('MEDICAL RESEARCH BUILDING', 17.8, 254.95))]
    for q, t, m in (((460., 500., 342., 359.), 259.2, W), ((446.4, 455., 351.6, 360.4), 261.4, W), ((510., 517.2, 339., 345.4), 262.3, B)): blk(b, q, 255.9, t, m, par=0)
    for p, q, t in ((463., 347.4, 264.6), (463., 351.6, 264.6), (494.6, 349.6, 264.6), (494.6, 353.4, 264.6), (507., 355.4, 265.), (510.6, 356.6, 265.)): b.lathe(*R(p, q), [(.6, 256.), (.6, t - .3), (.72, t - .3), (.72, t)] if near else [(.6, 256.), (.6, t)], W, 10 if near else 4)
LANDMARKS = [
    L_('primary_childrens', "Primary Children's Hospital", R(18., 8.), 202.8, lim(primary, 430), gr2((-12, -60, 202.), (60, -45, 202.), (112, 5, 203.), (-70, 10, 203.), (90, 70, 203.)), [33634352, 1242571123], [RP([(107.1, -.7), (96.1, -3.7), (78.2, -3.5), (69.9, -.4), (69.6, -20.8), (49.5, -20.8), (49.5, -43.6), (31.6, -43.4), (34, -51.8), (17.3, -51.7), (9.4, -48), (-29.2, -47.4), (-28.8, -38.5), (-44.3, -32.9), (-49.7, -30.1), (-57, -22.7), (-59.8, .8), (-65.6, 1.4), (-66, 39.5), (-61.2, 46.1), (-56.8, 66.9), (-68.1, 66.8), (-68, 80.7), (69, 80.5), (69, 63), (87.3, 61.4), (88.8, 46.2), (107.1, 38.9), (107, 29.1), (122.9, 22.6), (122.9, 16.4), (107.1, 15.1)]), RP([(-64.5, 1.3), (-59.7, -6.9), (-84.8, -94.4), (-88.5, -94.3)])]),
    L_('moran_eye', 'John A. Moran Eye Center', R(196., -18.), 201.4, lim(moran, 330), gr2((150, -20, 201.), (165, -42, 201.), (225, -45, 202.), (196, -40, 201.)), [33909283, 1242571120], [RP([(238.7, -40.8), (210.5, -40.7), (207.5, -35.7), (204.1, -32.8), (199.5, -31), (197.5, -39.2), (191.9, -37.8), (193, -29.4), (187.4, -30), (182.1, -32.7), (178, -36.5), (153.8, -36.1), (153.6, 3.9), (238.5, 3.9)])]),
    L_('medical_bridges', 'Bridges of the medical campus', R(128., -10.), 200., lim(bridges, 330), gr2((130, 15, 202.), (147, -40, 201.), (112, 60, 203.)), [1242571118, 1242571119, 1308075403], [RP([(110, 23), (110, 96), (113.6, 96), (113.5, 39.6), (158.4, 5.6), (158.3, 3.8), (149.6, 4.1), (149, -55.9), (111.3, -118.4), (105.1, -118.1), (105.3, -114.1), (109.2, -114.2), (145.2, -54.9), (145.5, 5.6), (113.5, 34)])]),
    L_('helix_tower', 'HELIX', R(62., -132.), 196., lim(helix, 420), gr2((50, -106, 198.3), (112, -140, 194.), (88, -174, 193.5), (40, -150, 196.5)), [1202325907], [RP([(102.8, -170.2), (73.2, -169.8), (73.4, -147.2), (6.6, -146.1), (7.2, -108.9), (75.5, -108), (105.4, -111.3)])]),
    L_('university_hospital', 'University of Utah Hospital', R(108., 190.), 219., lim(hospital, 430), gr2((40, 175, 219.4), (190, 200, 217.), (70, 245, 220.5), (180, 150, 215.5)), [256617556, 256617558], [RP([(29.6, 137.9), (35.2, 138), (38.2, 134), (108, 134.1), (116.8, 141.4), (159.9, 141.4), (159.9, 136.2), (170.7, 135.9), (170.3, 183.2), (173.2, 193.4), (180.4, 193.4), (180.1, 221.1), (193, 221.1), (193, 252.2), (132.5, 254.3), (126.4, 248.7), (104.5, 248.8), (96.5, 251.7), (81.8, 251.8), (81.4, 240.3), (30.8, 237.6), (30.8, 233.7), (62, 204.8), (62, 200), (50.2, 195.9), (51.4, 190), (56.9, 179.2), (54, 182), (23, 151), (31, 142)])]),
    L_('acute_care_complex', 'University Hospital, Acute Care Complex', R(169., 106.), 214., lim(acute, 420), gr2((140, 78, 208.), (230, 105, 214.5), (200, 80, 214.)), [882008362], [RP([(224.6, 87.2), (113.7, 87.2), (113.9, 126.1), (224.6, 126.1)])]),
    L_('eccles_health_library', 'Eccles Health Sciences Library', R(360., 198.), 216., lim(hslib, 280), gr2((340, 178, 213.), (375, 176, 216.), (340, 214, 219.5), (390, 200, 218.)), [238499472], [RP([(384.9, 222.5), (363.4, 222.5), (363.4, 208.7), (332.4, 208.6), (332.4, 182), (355.7, 182.1), (355.6, 180.1), (384.8, 180.1)])]),
    L_('ee_jones_research', 'Emma Eccles Jones Medical Research Building', R(478., 348.), 230., lim(jones, 330), gr2((478, 330, 229.8), (522, 348, 231.), (478, 366, 235.), (434, 340, 231.)), [238499471], [RP([(438.8, 361.8), (438.6, 349.4), (436.9, 349.3), (437.1, 343.7), (438.2, 343.7), (439.3, 332.7), (452.1, 333.7), (451.9, 335.5), (517.8, 335.6), (518, 360.7), (485.2, 361.8), (472.7, 363.6), (472.7, 361.8)])]),
]
