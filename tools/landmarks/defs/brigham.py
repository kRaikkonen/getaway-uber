# Brigham Apartments, 201 E South Temple and 150 E 1st Avenue. Plan: OSM; heights: lidar; faces: two driving videos (South Temple, both ways).
# Not seen by anyone yet, so only plain: the north sides, the backs of the courts beyond their ends, all of 1st Avenue's block but its brick and windows.
from kit import *
mat('brigbrick', (.128, .074, .062), .92, 'brick', 2.2, grime=.45, alt=(.105, .062, .053), var=.3); mat('brigbase', (.088, .060, .051), .92, 'brick', 2.2, grime=.5)
mat('brigstone', (.40, .385, .345), .8, 'none', 2.4, grime=.35); mat('brigconc', (.36, .345, .31), .85, 'concrete', 3., course=1.2, block=2.6, joint=.012, js=.25, grime=.5)
mat('brigwhite', (.56, .56, .54), .5, 'none', 2.4, grime=.15); mat('brigsign', (.16, .155, .145), .5, 'none', 1.); mat('brigroof', (.150, .160, .162), .6, 'none', 1.5, course=.30, block=.62, joint=.03, js=.5, grime=.3)
F = 2.72; N = 8; TOP = F * N; K = dict(frame=(.62, .62, .60), fw=.06, glass=(.40, .46, .48), mirror=.16, lit=.34, cool=.15, blinds=.55)

def window(w, u0, u1, f0, f1, o, W, H, sill, px=2, py=2, stone=True):
    """One column of windows between u0 and u1, floors f0..f1, each under a cut stone lintel."""
    c, L = (u0 + u1) / 2, u1 - u0; b = w.s
    for a, z, m in ((f0, min(f1, 2), 'brigbase'), (max(f0, 2), f1, 'brigbrick')):
        if z > a: w.face(u0, u1, a * F, z * F, o, m, Pat(L, F, (L - W) / 2, (L + W) / 2, sill, sill + H, .16, 2 if H > .5 else 0, px, py, **K), 1, z - a)
    if stone and not b.lod:
        for k in range(f0, f1):
            y = k * F + sill; r = W / 2 + .22; t = y + H; g = W * .08
            w.quad([(c - r, t - g, o + .05), (c + r, t - g, o + .05), (c + r, t + .30, o + .05), (c - r, t + .30, o + .05)], w.N(), 'brigstone') if False else w.band([(c - W / 2, t - g), (c, t), (c + W / 2, t - g)], [(c - r, t + .20), (c, t + .34), (c + r, t + .20)], o + .05, 'brigstone')
            w.quad([(c - r, t + .20, o), (c, t + .34, o), (c, t + .34, o + .05), (c - r, t + .20, o + .05)], w.N(-.2, 1, 0), 'brigstone'); w.quad([(c, t + .34, o), (c + r, t + .20, o), (c + r, t + .20, o + .05), (c, t + .34, o + .05)], w.N(.2, 1, 0), 'brigstone')
            w.box(c - r + .08, c + r - .08, y - .13, y, o, o + .09, 'brigstone')
def plain(w, u0, u1, o=0., f0=0, f1=N):
    if f0 < 2: w.face(u0, u1, f0 * F, min(f1, 2) * F, o, 'brigbase')
    if f1 > 2: w.face(u0, u1, max(f0, 2) * F, f1 * F, o, 'brigbrick')
def recess(w, u0, u1, o, d, f0=0, f1=N):
    """The brick shaft in which a stack of balconies hangs: its cheeks and its back with the glass doors."""
    y0, y1 = f0 * F, f1 * F; L = u1 - u0
    w.face(u0, u1, y0, y1, o - d, 'brigbrick', Pat(L, F, L * .10, L * .90, .10, 2.25, .10, 0, max(2, round(L / 1.1)), 1, **K), 1, f1 - f0, ao=.72)
    if w.s.lod: return
    for u, e in ((u0, 1), (u1, -1)): w.quad([(u, y0, o - d), (u, y0, o), (u, y1, o), (u, y1, o - d)], w.N(e, 0, 0), 'brigbrick', None, [(0, y0), (d, y0), (d, y1), (0, y1)], [.55, .95, .95, .55])
    w.quad([(u0, y1, o - d), (u1, y1, o - d), (u1, y1, o), (u0, y1, o)], (0, -1, 0), 'brigwhite', None, None, .5)
def strips(w, spec, u=0., o=0.):
    """A wall from left to right: (kind, width): '.' brick, 'w' window, 's' low window, 'b' balconies, 'n' narrow balconies."""
    for k, l in spec:
        if k == '.': plain(w, u, u + l, o)
        elif k == 'w': window(w, u, u + l, 0, N, o, 1.2, 1.5, .78)
        elif k == 's': window(w, u, u + l, 0, N, o, 1.7, .86, 1.3, 2, 1)
        else: recess(w, u, u + l, o, 1.5 if k == 'b' else 1.2); balcony(w, u, u + l, o, k)
        u += l
    return u
def balcony(w, u0, u1, o, kind):
    """White railings on concrete slabs; the wide ones bow out."""
    b = w.s; L = u1 - u0; bow = .75 if kind == 'b' else .12; n = 5 if kind == 'b' else 1; back = o - (1.5 if kind == 'b' else 1.2)
    if b.lod:
        for k in range(N): w.face(u0, u1, k * F - .22, k * F + 1.0, o + bow * .5, 'brigwhite')
        return
    out = lambda t: o + .08 + bow * (1 - (2 * t - 1) ** 2); P = [(u0 + L * k / n, out(k / n)) for k in range(n + 1)]; m = round(L / .17)
    for k in range(N):
        y = k * F
        if k: b.top([w.p(u, 0, q)[::2] for u, q in P] + [w.p(u1, 0, back)[::2], w.p(u0, 0, back)[::2]], w.y0 + y - .2, 'brigwhite', down=True, ao=.55)
        b.top([w.p(u, 0, q)[::2] for u, q in P] + [w.p(u1, 0, back)[::2], w.p(u0, 0, back)[::2]], w.y0 + y, 'brigconc', ao=.7)
        for (a, p), (c, q) in zip(P[:-1], P[1:]):
            nn = w.N(-(q - p), 0, c - a)
            for v0, v1, d in ((y - .2, y, 0), (y + .12, y + .20, 0), (y + .98, y + 1.07, .02)): w.quad([(a, v0, p + d), (c, v0, q + d), (c, v1, q + d), (a, v1, p + d)], nn, 'brigwhite')
            w.quad([(a, y + 1.07, p - .05), (c, y + 1.07, q - .05), (c, y + 1.07, q + .02), (a, y + 1.07, p + .02)], (0, 1, 0), 'brigwhite')
        for j in range(1, m): t = j / m; u = u0 + L * t; q = out(t) - .01; w.quad([(u - .028, y + .2, q), (u + .028, y + .2, q), (u + .028, y + .98, q), (u - .028, y + .98, q)], w.N(), 'brigwhite')
def flip(s): return s[::-1]
X = dict(W=(-1350., -1326.7, -1350., -1330.6), M=(-1309., -1284.1, -1303.9, -1289.7), E=(-1263.5, -1239., -1258.2, -1239.)); ZS, ZN, ZC, Z1 = -598.1, -608.7, -614., -636.5
SIDE = [('.', 1.9), ('b', 4.2), ('.', .3), ('s', 2.2), ('.', 2.0)]             # a block's flank, from the street corner back
LONG = [('n', 1.6), ('w', 3.4), ('b', 3.5), ('.', .7), ('b', 3.5), ('w', 3.4), ('n', 1.6), ('.', 10.1)]
def front(b, x0, x1):
    """The end of a block on South Temple: corners a step back, the middle forward with two stacks of balconies."""
    w = b.side(x0, ZN, x1, ZS, 's'); L = w.L; c = 3.5; j = 1.2; m = L - 2 * c; e = (m - 9.1) / 2
    strips(w, [('.', .5), ('w', 2.2), ('.', .8)]); strips(w, [('.', .8), ('w', 2.2), ('.', .5)], L - c)
    strips(w, [('w', e), ('b', 4.2), ('.', .7), ('b', 4.2), ('w', e)], c, j)
    for u, s in ((c, -1), (L - c, 1)):
        for y0, y1, t in ((0, 2 * F, 'brigbase'), (2 * F, TOP, 'brigbrick')): w.quad([(u, y0, 0), (u, y0, j), (u, y1, j), (u, y1, 0)], w.N(s, 0, 0), t, None, [(0, y0), (j, y0), (j, y1), (0, y1)])
    return w, c, j
def court(b, x0, x1):
    w = b.side(x0, Z1, x1, ZC, 's'); g = (w.L - 2 * 1.6 - 2 * 3.4 - 7.7) / 2
    strips(w, [('n', 1.6), ('w', 3.4), ('.', g), ('b', 3.5), ('.', .7), ('b', 3.5), ('.', g), ('w', 3.4), ('n', 1.6)]); return w
def curved(w, u, r, o, back=.45):
    """The curved brick gable above two stacks of balconies, a stone coping on its edge."""
    n = 14 if not w.s.lod else 4; h = lambda t: TOP + .55 + 1.75 * (.5 + .5 * math.cos(math.pi * t)) ** .8          # t -1..1
    R = [(u + r * t, h(t)) for t in np.linspace(-1, 1, n + 1)]; ring = [(u - r, TOP), (u + r, TOP)] + R[::-1]
    w.poly(ring, o, 'brigbrick'); w.poly(ring, o - back, 'brigbrick'); w.poly([(a, v) for a, v in ring], o - back, 'brigbrick')
    w.s.fan([w.p(a, v, o - back) for a, v in ring], [(0, k, k + 1) for k in range(1, len(ring) - 1)], w.N(0, 0, -1), 'brigbrick')
    for (a, c), (d, e) in zip(R[:-1], R[1:]):
        l = math.hypot(d - a, e - c); nn = w.N(-(e - c) / l, (d - a) / l, 0); w.quad([(a, c + .1, o - back - .05), (d, e + .1, o - back - .05), (d, e + .1, o + .1), (a, c + .1, o + .1)], nn, 'brigstone')
        w.quad([(a, c - .12, o + .1), (d, e - .12, o + .1), (d, e + .1, o + .1), (a, c + .1, o + .1)], w.N(), 'brigstone')
def crown(b, x0, x1):
    """The end of a block: white cornice, a curved metal roof round three sides, flat behind it, the curved gable in the middle."""
    c, j = 3.5, 1.2; z0 = ZN - .3; e = (x1 - x0 - 2 * c - 9.1) / 2
    out = [(x0, z0), (x0, ZS), (x0 + c, ZS), (x0 + c, ZS + j), (x0 + c + e, ZS + j), (x0 + c + e, ZS - .5), (x1 - c - e, ZS - .5), (x1 - c - e, ZS + j), (x1 - c, ZS + j), (x1 - c, ZS), (x1, ZS), (x1, z0)]
    prof = [(0, -1.0), (.10, -.95), (.10, -.55), (.32, -.38), (.55, -.30), (.55, 0.), (0, 0.)]; b.moulding(out[:6], TOP + .45, prof, 'brigwhite', closed=False); b.moulding(out[6:], TOP + .45, prof, 'brigwhite', closed=False)
    b.moulding(out, 7 * F, [(0, -.16), (.08, -.16), (.08, .16), (0, .16)], 'brigwhite', closed=False) if not b.lod else None
    # the roof leans in along a curve: 4.4 m deep, 3 m high
    y0 = TOP + .45; ring = lambda d, o=.5: [(x0 - o + d, z0), (x0 - o + d, ZS + o - d + (j if False else 0)), (x1 + o - d, ZS + o - d), (x1 + o - d, z0)]; C = [(0., 0.), (.9, 1.25), (2.2, 2.15), (4.2, 2.75)] if not b.lod else [(0., 0.), (4.2, 2.75)]
    for (d0, h0), (d1, h1) in zip(C[:-1], C[1:]):
        A, Q = ring(d0), ring(d1)
        for k in range(3):
            q = [(A[k][0], y0 + h0, A[k][1]), (A[k + 1][0], y0 + h0, A[k + 1][1]), (Q[k + 1][0], y0 + h1, Q[k + 1][1]), (Q[k][0], y0 + h1, Q[k][1])]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); n = n if n[1] > 0 else -n; n = n / np.linalg.norm(n)
            L = math.dist(q[0], q[1]); a = math.dist(q[0], q[3]); b.quad(q, tuple(n), 'brigroof', None, [(0, d0 * 1.3), (L, d0 * 1.3), (L, d0 * 1.3 + a), (0, d0 * 1.3 + a)])
    Q = ring(C[-1][0]); y1 = y0 + C[-1][1]
    for k in range(3): q = [(Q[k][0], 22.2, Q[k][1]), (Q[k + 1][0], 22.2, Q[k + 1][1]), (Q[k + 1][0], y1, Q[k + 1][1]), (Q[k][0], y1, Q[k][1])]; b.quad(q, [(1, 0, 0), (0, 0, -1), (-1, 0, 0)][k], 'dark')
    for xa, xb in ((Q[0][0], x0 - .5), (x1 + .5, Q[3][0])):                                  # its north ends
        s = 1 if xa > xb else -1; D = [(xb + s * d, y0 + h) for d, h in C]; V = [(xb, 22.0)] + D + [(xa if s > 0 else xb - 4.2, 22.0)]; X2 = xb if s > 0 else xa; b.fan([(p, y, z0) for p, y in V], [(0, k, k + 1) for k in range(1, len(V) - 1)], (0, 0, -1), 'brigbrick')
    for u0, u1 in ((x0 + c, x0 + c + e), (x1 - c - e, x1 - c)):                                # a small roof of its own over the forward bays
        p = [(u0 - .5, y0, ZS + j + .5), (u1 + .5, y0, ZS + j + .5), (u1 - .4, y0 + 1.9, ZS - .9), (u0 + .4, y0 + 1.9, ZS - .9)]; b.quad(p, None if False else (0, .6, .8), 'brigroof'); b.tri([(u0 - .5, y0, ZS + j + .5), (u0 + .4, y0 + 1.9, ZS - .9), (u0 - .5, y0, ZS - .9)], (-.9, .43, 0), 'brigroof'); b.tri([(u1 + .5, y0, ZS + j + .5), (u1 - .4, y0 + 1.9, ZS - .9), (u1 + .5, y0, ZS - .9)], (.9, .43, 0), 'brigroof')
    w = b.side(x0, ZN, x1, ZS, 's'); curved(w, w.L / 2, 4.55, j)
def railing(w, u0, u1, y, o, piers=0.):
    """White metal railing; piers: brick posts this far apart."""
    b = w.s
    if b.lod: return
    n = max(1, round((u1 - u0) / (piers or 1e9))); m = round((u1 - u0) / .2)
    w.box(u0, u1, y + .95, y + 1.03, o - .06, o, 'brigwhite'); w.box(u0, u1, y + .10, y + .17, o - .05, o - .01, 'brigwhite')
    for k in range(m + 1): u = u0 + (u1 - u0) * k / m; w.quad([(u - .02, y + .17, o - .03), (u + .02, y + .17, o - .03), (u + .02, y + .95, o - .03), (u - .02, y + .95, o - .03)], w.N(), 'brigwhite')
    if piers:
        for k in range(n + 1): u = u0 + (u1 - u0) * k / n; w.box(u - .3, u + .3, y - .3, y + 1.15, o - .55, o + .05, 'brigbase'); w.quad([(u - .3, y - .3, o - .55), (u + .3, y - .3, o - .55), (u + .3, y + 1.15, o - .55), (u - .3, y + 1.15, o - .55)], w.N(0, 0, -1), 'brigbase'); w.box(u - .36, u + .36, y + 1.15, y + 1.27, o - .61, o + .11, 'brigstone')
def terrace(b):
    """The wall along the pavement, the bay before the entrance with the name, the porch."""
    zt = -593.6; w = b.side(-1350., -596., -1239., zt, 's')
    for u0, u1 in ((0, 38.), (69., 111.)): w.face(u0, u1, -.4, .15, 0, 'brigconc'); w.quad([(u0, .15, -.35), (u1, .15, -.35), (u1, .15, 0), (u0, .15, 0)], (0, 1, 0), 'brigconc'); w.quad([(u0, -.4, -.35), (u1, -.4, -.35), (u1, .15, -.35), (u0, .15, -.35)], w.N(0, 0, -1), 'brigconc'); railing(w, u0 + .3, u1 - .3, .15, 0, 6.2)
    # the brick bay that carries the name bows out over the pavement
    cx, half, z0, dep = -1296.5, 11., -589.6, 5.4; n = 12 if not b.lod else 4; y = -1.35; P = [(cx + half * t, z0 + dep * math.sqrt(max(0., 1 - t * t * .96))) for t in np.linspace(-1, 1, n + 1)]
    for k, (p, q) in enumerate(zip(P[:-1], P[1:])):
        w = b.wall(q, p); w.face(0, w.L, y - .5, y + .55, 0, 'brigbase'); w.quad([(0, y - .5, -.35), (w.L, y - .5, -.35), (w.L, y + .55, -.35), (0, y + .55, -.35)], w.N(0, 0, -1), 'brigbase'); w.box(-.03, w.L + .03, y + .55, y + .67, -.4, .06, 'brigstone', bottom=False, sides=False, always=True); railing(w, 0, w.L, y + .67, -.1)
        if k % 3 == 0 and not b.lod: b.box(p[0], y - .5, p[1], .62, 2.35, .62, 'brigbase', 'brigstone')
    if not b.lod:                                                            # the letters follow the bow, a word to each side
        for txt, t in (('BRIGHAM', -.25), ('APARTMENTS', .25)):
            x, z = cx + half * t, z0 + dep * math.sqrt(1 - t * t * .96); nx = t * .96 * dep / half; w = b.radial(x, z + .06, nx, 1., 3., 0.); w.text(txt, 3., y - .28, .42, .02, .10, 'brigsign')
    # the porch
    w = b.side(-1309., ZN, -1284.1, ZS, 's'); u = w.L / 2; o0, o1 = 1.2, 3.6; h = Hole(u, 0, 3.0, 4.5, 1, .9, Pat(3., 4.5, 0, 3., 0, 4.5, .05, 0, 4, 4, .07, (.6, .6, .58), 0, (.4, .46, .48), .16, lit=1., cool=.1, blinds=0), 'brigstone', (.32, .08), None, None, 12)
    w.holes(u - 4.4, u + 4.4, 0, 5.3, [h], 'brigbase', o1, 'brigstone'); w.box(u - 4.4, u + 4.4, 0, 5.3, o0, o1, 'brigbase', front=False, bottom=False, always=True); w.box(u - 4.65, u + 4.65, 5.3, 5.75, o0, o1 + .25, 'brigstone', always=True)
    for k in (-1.95, 1.95): w.column(u + k, 0, 3.0, .24, o1 + .35, 'brigstone', 10)
    if not b.lod: w.box(u - 2.4, u - 1.5, 3.0, 3.3, o1, o1 + .7, 'brigstone'); w.box(u + 1.5, u + 2.4, 3.0, 3.3, o1, o1 + .7, 'brigstone')
def brigham(b):
    terrace(b)
    b.m = 'brigbrick'; b.small = .8; b.floodf = lambda x, y, z, n: .10 * math.exp(-max(y, 0) / 6.)
    for k, (x0, x1, a0, a1) in X.items():
        front(b, x0, x1); rest = ZS - ZN - sum(l for _, l in SIDE)
        strips(b.side(x0, ZN, x1, ZS, 'w'), [('.', rest)] + flip(SIDE)); strips(b.side(x0, ZN, x1, ZS, 'e'), SIDE + [('.', rest)])
        for u0, u1 in ((x0, a0), (a1, x1)):                                  # behind the wide front the courts widen
            if u1 - u0 > .1: w = b.side(u0, ZN, u1, ZS, 'n'); plain(w, 0, w.L)
        if k != 'W': strips(b.side(a0, ZC, a1, ZN, 'w'), [('n', 1.6), ('w', 3.0), ('.', .7)])
        if k != 'E': strips(b.side(a0, ZC, a1, ZN, 'e'), [('.', .7), ('w', 3.0), ('n', 1.6)])
    court(b, X['W'][3], X['M'][2]); court(b, X['M'][3], X['E'][2])
    strips(b.side(-1350., Z1, -1239., ZN, 'w'), flip(LONG)); strips(b.side(-1350., Z1, -1239., ZN, 'e'), LONG)
    w = b.side(-1350., Z1, -1239., ZS, 'n'); n = 26; strips(w, [('w', w.L / n)] * n)
    P = [(-1350, Z1), (-1239, Z1), (-1239, ZS), (-1263.5, ZS), (-1263.5, ZN), (-1258.2, ZN), (-1258.2, ZC), (-1289.7, ZC), (-1289.7, ZN), (-1284.1, ZN), (-1284.1, ZS), (-1309, ZS), (-1309, ZN), (-1303.9, ZN), (-1303.9, ZC), (-1330.6, ZC), (-1330.6, ZN), (-1326.7, ZN), (-1326.7, ZS), (-1350, ZS)]
    b.top(P, 22.2, 'roofwhite')
    for x0, x1, *_ in X.values(): crown(b, x0, x1)
    w = b.side(-1350., Z1, -1239., ZN, 'w'); curved(w, 11.1 + 3.9 + 3.85, 4.6, 0.); w = b.side(-1350., Z1, -1239., ZN, 'e'); curved(w, 5.0 + 3.85, 4.6, 0.)
    for k0, k1 in (('W', 'M'), ('M', 'E')): w = b.side(X[k0][3], Z1, X[k1][2], ZC, 's'); curved(w, w.L / 2, 4.6, 0.)
    b.extrude(rect(-1300.5, -624.5, -1292., -614.5), 22.2, 27.2, 'brigbrick', 'roofdark')
    for p in b.walls(P): p.face(0, p.L, TOP, 22.2, 0, 'brigstone')
def rear(b):
    """150 E 1st Avenue, the block behind on higher ground. Massing from the lidar, brick and windows as in front (its south-west flank shows at the
    edge of one film); doors, balconies and the podium's face were never seen and are left plain."""
    b.m = 'brigbrick'; b.small = .8; b.floodf = lambda x, y, z, n: .05; Y = 31.1 - 22.2; x0, x1, xm, z0, zm, z1 = -1294., -1247.6, -1269.4, -684., -663.4, -646.
    L = rect(x0, z0, x1, zm); PL = [(x0, z0), (x1, z0), (x1, z1), (xm, z1), (xm, zm), (x0, zm)]
    for w in b.walls(PL, Y):
        w.face(0, w.L, -Y, 0, 0, 'brigbase'); n = max(2, round(w.L / 3.9)); strips(w, [('w', w.L / n)] * n); w.face(0, w.L, TOP, 22.2, 0, 'brigstone')
    b.top(PL, 31.1, 'roofwhite'); b.moulding(PL, Y + 7 * F, [(0, -.16), (.08, -.16), (.08, .16), (0, .16)], 'brigwhite')
    b.extrude(rect(-1267.5, -674.8, -1260.2, -668.2), 31.1, 36.2, 'brigbrick', 'roofdark')
    e = Y + TOP + .45; ed = [(x1, z0), (x0, z0), (x0, -675.)]; b.moulding(ed[::-1], e, [(0, -1.), (.1, -.95), (.1, -.55), (.32, -.38), (.55, -.3), (.55, 0), (0, 0)], 'brigwhite', closed=False)
    C = [(0., 0.), (.9, 1.25), (2.2, 2.15), (3.9, 2.75)] if not b.lod else [(0., 0.), (3.9, 2.75)]; ring = lambda d: [(x1, z0 - .5 + d), (x0 - .5 + d, z0 - .5 + d), (x0 - .5 + d, -675.)]
    for (d0, h0), (d1, h1) in zip(C[:-1], C[1:]):
        A, Q = ring(d0), ring(d1)
        for k in range(2):
            q = [(A[k][0], e + h0, A[k][1]), (A[k + 1][0], e + h0, A[k + 1][1]), (Q[k + 1][0], e + h1, Q[k + 1][1]), (Q[k][0], e + h1, Q[k][1])]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); n = n if n[1] > 0 else -n; n = n / np.linalg.norm(n); l = math.dist(q[0], q[1]); a = math.dist(q[0], q[3]); b.quad(q, tuple(n), 'brigroof', None, [(0, d0 * 1.3), (l, d0 * 1.3), (l, d0 * 1.3 + a), (0, d0 * 1.3 + a)])
    Q = ring(3.9); y1 = e + 2.75
    for k, n in ((0, (0, 0, 1)), (1, (1, 0, 0))): b.quad([(Q[k][0], 31.1, Q[k][1]), (Q[k + 1][0], 31.1, Q[k + 1][1]), (Q[k + 1][0], y1, Q[k + 1][1]), (Q[k][0], y1, Q[k][1])], n, 'dark')
    for x, z, n in (((x1, None, (1, 0, 0))), (None, -675., (0, 0, 1))): V = [((x, z0 - .5 + d) if x else (x0 - .5 + d, z), e + h) for d, h in C]; V = [(V[0][0], 31.)] + V + [(V[-1][0], 31.)]; b.fan([(p[0], y, p[1]) for p, y in V], [(0, k, k + 1) for k in range(1, len(V) - 1)], n, 'brigbrick')
    w = b.side(-1260.2, -650., -1252., -643.4, 's', Y); w.face(0, w.L, -Y, TOP, 0, 'brigbrick'); w.box(0, w.L, -Y, TOP, -3., 0, 'brigbrick', front=False, bottom=False, always=True); curved(w, w.L / 2, w.L / 2, 0., 2.6)
    b.extrude(rect(x0, zm, xm, -649.6), 0, 14.4, 'brigconc', 'brigconc')          # the parking deck in the corner of the L
LANDMARKS = [dict(id='brigham_first_avenue', name='Brigham Apartments, 1st Avenue', at=(-1268., -665.), ground=1330.8, fn=rear, flood=(1., .86, .66), refs=[(-1318, -604, 1330.8), (-1275, -604, 1330.8)], skip=[35967550],
    outline=[rect(-1294, -684, -1248, -663), rect(-1269, -664, -1248, -646), rect(-1294, -664, -1269, -650)]),
    dict(id='brigham_apartments', name='Brigham Apartments', at=(-1294.5, -616.), ground=1330.8, fn=brigham, flood=(1., .86, .66), refs=[(-1318, -604, 1330.8), (-1275, -604, 1330.8)], skip=[35967531],
    outline=[rect(-1350, -636, -1239, -614), rect(-1350, -615, -1331, -598), rect(-1304, -615, -1290, -598), rect(-1258, -615, -1239, -598)])]
