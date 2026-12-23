# 300 South (Broadway) from 400 to 1000 East: the shops of docs/observed_shops.md, section 3, and the houses between them that a film really shows.
# Heights and outlines: 2023 lidar with OpenStreetMap; roofs also NAIP. Looks: films watched in the player only (OjzSDbX0YUs 390 to 410 s, December 2025; DvCjMCfwuxw 1652 to 1775 s, June 2022; 36YPDxrLuyg 0 to 80 s, winter).
# Colours are set darker and greyer than the films show them, the sun of the game brightens them. Faces nobody has seen are plain walls on purpose; the report lists them. Y is metres above 1291 m.
from trolley_south import *
from trolley_south import en as _en
del LANDMARKS
en = _en
def rc(m, c, alt=None, g=.3, v=.22): en(m, c, .9, 'none', 3., course=.075, block=.22, joint=.01, js=.5, var=v, alt=lin(alt or c), grime=g)
def lays(w, L, o, lin_=None, sill=None, lh=.22, glass=(.20, .22, .23)):
    """Flat windows on a wall with a pale head and sill: (centre, foot, width, height, panes across, up)."""
    for u, y, a, h, px, py in L:
        w.face(u - a / 2, u + a / 2, y, y + h, o, 'dark', G1(a, h, px, py, WH, lit=.45, blinds=.35, glass=glass), 1, 1)
        if w.s.lod: continue
        if lin_: w.box(u - a / 2 - .1, u + a / 2 + .1, y + h, y + h + lh, 0, o + .05, lin_, bottom=False)
        if sill: w.box(u - a / 2 - .08, u + a / 2 + .08, y - .1, y, 0, o + .07, sill, bottom=False)
def rect_(q): return rect(*q)
# ---------------------------------------------------------------- Greek Souvlaki, 402 East (way/595952097). The film looks from the north-west: the glass front with the big letters is the WEST side to 400 East, the drive-through window is on the NORTH side. South and east: not seen.
en('ysw', '#8b7d68', .92, 'none', 3., course=.2, block=.4, joint=.012, js=.7, grime=.25); en('ysb', '#24487a', .5, 'metal', 2., grime=.15); en('ysd', '#1d3d6b', .55); en('ysr', '#9c2a30', .55); en('ysg', '#15191b', .16); en('ysc', '#e2dac2', .6); en('yso', '#c98a35', .6)
def greek(b):
    b.m = W = 'enysw'; BL, WT = 'enysb', 'enwhfr'; b.small = .3; low, g, R, T = 15.0, 17.0, 20.2, 20.75; gl = dict(glass=(.16, .18, .19), lit=.6)
    P = [(-792.5, 173.0), (-790.25, 171.1), (-781.7, 171.2), (-778.1, 175.5), (-777.9, 182.1), (-782.2, 185.75), (-786.1, 186.5), (-792.3, 179.6)]; P = P if not None else P
    n = len(P); b.top(P, R, 'roofwhite'); C = (sum(p[0] for p in P) / n, sum(p[1] for p in P) / n); X = lambda p, k: (C[0] + (p[0] - C[0]) * k, C[1] + (p[1] - C[1]) * k)
    ws = []
    for i in range(n):
        a, c = P[i], P[(i + 1) % n]; w = b.wall(a, c); m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); nx = w.N(); out = (m[0] - C[0]) * nx[0] + (m[1] - C[1]) * nx[2] > 0
        w = w if out else b.wall(c, a); a, c = (a, c) if out else (c, a); ws.append(w); N_ = w.N()
        o0, o1 = 1.045, .985; lo = [X(c, 1.07), X(a, 1.07)]; hi = [X(a, .975), X(c, .975)]
        b.quad([(lo[0][0], 19.62, lo[0][1]), (lo[1][0], 19.62, lo[1][1]), (hi[0][0], T, hi[0][1]), (hi[1][0], T, hi[1][1])], (N_[0], .7, N_[2]), BL)
        b.quad([(lo[0][0], 19.62, lo[0][1]), (lo[1][0], 19.62, lo[1][1]), (a[0], 19.62, a[1]), (c[0], 19.62, c[1])], (0, -1, 0), 'enysd') if not b.lod else None
        b.quad([(hi[0][0], T, hi[0][1]), (hi[1][0], T, hi[1][1]), (X(c, .95)[0], R, X(c, .95)[1]), (X(a, .95)[0], R, X(a, .95)[1])], (-N_[0], .2, -N_[2]), 'enysd') if not b.lod else None
    wW, wN = b.wall(P[7], P[0]), b.wall(P[1], P[2]); wW = wW if wW.N()[0] < 0 else b.wall(P[0], P[7]); wN = wN if wN.N()[2] < 0 else b.wall(P[2], P[1])
    for w in ws:
        if abs(w.N()[0] + 1) < .05 or abs(w.N()[2] + 1) < .05: continue
        F(w, W, low, 19.7)
    L = wN.L; wall3(wN, 0, L, low, 19.7, [op(3.0, 18.05, 1.5, 1.15, W, 2, (), WF_, .1, .06, **gl), op(6.7, 17.1, .95, 2.05, W, 1, (), ZF, .1, .06, **gl)], W)
    if not b.lod: w = wN; w.box(.9, 3.5, 19.72, 20.42, .2, .52, 'enwhfr'); ftext(w, 'DRIVE THRU', 2.2, 20.06, .24, .53, 'enysr', 'Arial', 'bold', .06); ftext(w, 'ENTER AT 400 EAST', 2.2, 19.83, .13, .53, 'enysd', 'Arial', 'bold', .06)
    # the bowed glass front: tan foot, upright panes, then the glass bends back to the wall
    w = wW; L = w.L; F(w, W, low, 19.7); a, c = .15, L - .05; O = 1.05; w.box(a - .05, c + .05, low, 18.0, 0, O + .06, W, always=True); w.box(a - .08, c + .08, 18.0, 18.07, 0, O + .1, WT)
    k = 3 if b.lod else 6; A = [(O, 18.07), (O, 18.95)] + [(O * math.cos(math.pi / 2 * i / k), 18.95 + .78 * math.sin(math.pi / 2 * i / k)) for i in range(1, k + 1)]
    for (o0, y0), (o1, y1) in zip(A, A[1:]): w.quad([(a, y0, o0), (c, y0, o0), (c, y1, o1), (a, y1, o1)], w.N(0, o0 - o1, y1 - y0 + .001), 'enysg')
    for u, s in ((a, -1), (c, 1)): b.fan([w.p(u, 18.07, 0)] + [w.p(u, y, o) for o, y in A], [(0, i, i + 1) for i in range(1, len(A))], w.N(s, 0, 0), 'enysg')
    if not b.lod:
        for i in range(8): u = a + (c - a) * i / 7; [w.quad([(u - .03, y0, o0 + .02), (u + .03, y0, o0 + .02), (u + .03, y1, o1 + .02), (u - .03, y1, o1 + .02)], w.N(0, o0 - o1, y1 - y0 + .001), WT) for (o0, y0), (o1, y1) in zip(A, A[1:])]
        w.box(a, c, 18.92, 18.97, O - .02, O + .04, WT); w.box(1.0, L - .5, 19.02, 19.52, .9, 1.0, 'enysc'); ftext(w, 'GREEK FRIES', L * .55, 19.24, .24, 1.01, BL, 'Arial', 'bold', .05, ); ftext(w, 'FULLY LOADED', L * .55, 19.08, .11, 1.01, BL, 'Arial', 'bold', .06)
        [w.poly(ell(u, 19.27, .42, .17, 9), 1.012, 'enyso') for u in (1.6, L - 1.05)]
        ltr(w, 'GREEK SOUVLAKI', L / 2, 20.0, .5, .36, .05, WT, None, 'Bodoni MT Black', 'normal', tol=.03, fit=5.2)
    rtu(b, [(-785.5, 177.0, 1.6, 1.3, 21.1), (-784., 181., 1.0, 1.0, 21.0)], R)
    b.box(-780.6, low, 187.2, 3.0, 19.35 - low, 2.2, 'enwhfr', 'roofwhite')   # the white store box on the south side
    # pole sign at the north-east corner
    b.box(-779.0, g - 1., 172.6, .22, 5.2, .22, 'enwhfr'); b.box(-777.2, g - 1., 172.6, .22, 5.2, .22, 'enwhfr') ; b.lod or b.box(-778.1, 20.0, 172.6, 1.5, .85, .1, 'enysr')
    def f(w, o): ftext(w, 'GREEK', w.L / 2, 22.55, .42, o, 'enblk' if False else 'ensblk', 'Bodoni MT Black', 'normal', .05); ftext(w, 'SOUVLAKI', w.L / 2, 22.02, .42, o, 'ensblk', 'Bodoni MT Black', 'normal', .05); ftext(w, 'No1', w.L / 2, 21.7, .22, o, 'ensblk', 'Georgia', 'bold', .06); ftext(w, 'EST. 1972', w.L / 2, 21.38, .2, o, 'ensblk', 'Arial', 'bold', .06)
    cab(b, (-779.4, 172.6), (-776.8, 172.6), 21.1, 23.25, .3, 'enwhfr', 'enrtub', f, .08)
# ---------------------------------------------------------------- iconoCLAD and Smoke Break, 414 East (way/595951419). South, east and the end wall to 400 East: not seen.
en('yip', '#9c968a', .92, 'plaster', 3., grime=.25); en('yid', '#6e675d', .9, 'plaster', 3., grime=.25); en('yic', '#c1bdb2', .6, 'metal', 2.); en('yik', '#b3365e', .55); en('yig', '#77706c', .6); en('yib', '#4a63a8', .7); en('yiv', '#7a4a9a', .7); en('yis', '#8fb4cf', .7)
en('yir', '#9c2a3a', .7); en('yiz', '#8d8d86', .6)
def icono_(w, u, y, h, o, line=True):
    """The shop's sign: white board, five pink blocks of different height with the white word, thin grey CLAD."""
    s = h / 1.9; a = 3.75 * s; w.box(u - a / 2, u + a / 2, y, y + h, 0, o, 'enwhfr'); x = u - a / 2 + .12 * s; bw = .37 * s; o1 = o + .012
    for k, (d, e) in enumerate(((.75, 1.45), (.62, 1.62), (.72, 1.75), (.6, 1.5), (.7, 1.68))): w.face(x + k * bw, x + (k + 1) * bw - .015, y + d * s, y + e * s, o1, 'enyik'); ftext(w, 'icono'[k], x + (k + .5) * bw, y + .92 * s, .38 * s, o1 + .012, 'enwhfr', 'Arial', 'bold', .06)
    ftext(w, 'CLAD', u + .92 * s, y + .88 * s, .5 * s, o1, 'enyig', 'Bodoni MT', 'normal', .04)
    if line: ftext(w, '"new and previously rocked clothing"', u, y + .22 * s, .2 * s, o1, 'ensblk', 'Arial', 'bold', .07)
def shops414(b):
    b.m = W = 'enyip'; D, C = 'enyid', 'enyic'; b.small = .4; low, R, T = 14.8, 21.95, 22.55; y1 = 20.35
    N1 = (-759.6, 171.2, -744.35, 202.3); S1 = (-793.4, 202.3, -759.6, 218.2); S2 = (-767.3, 218.2, -744.4, 238.); b.top([(-759.6, 171.2), (-744.35, 171.2), (-744.35, 238.), (-767.3, 238.), (-767.3, 232.4), (-756.5, 232.4), (-756.5, 218.2), (-793.4, 218.2), (-793.4, 202.3), (-759.6, 202.3)], R, 'roofwhite')
    def row(w, g, bays, first=None):
        """Plaster band over dark shop glass; bays: (from, to, panes, frame)."""
        w.face(0, w.L, y1, T, 0, W); u = 0.; w.box(0, w.L, y1 - .1, y1, -.25, .02, D)
        for a, c, n, fr in bays: w.face(u, a, low, y1, 0, D if a - u < 1.4 else W); w.quad([(a, y1, -.25), (c, y1, -.25), (c, y1, 0), (a, y1, 0)], w.N(0, -1, 0), D) if not b.lod else None; w.face(a, c, low, g + .12, -.2 if not b.lod else 0, D); pane3(w, a, c, g + .12, y1 - .08, -.25 if not b.lod else .01, n, (.76,), fr, .06, .07, lit=.45, glass=(.12, .14, .15)); u = c
        w.face(u, w.L, low, y1, 0, D if w.L - u < 1.4 else W)
        if not b.lod: [w.quad([(e, low, -.25), (e, low, 0), (e, y1, 0), (e, y1, -.25)], w.N(s, 0, 0), D) for a, c, n, fr in bays for e, s in ((a, 1), (c, -1))]
    w = b.side(*N1, 'w'); L = w.L; row(w, 17.45, [(.75, 7.6, 4, KF), (8.3, 15.2, 4, KF), (15.9, 22.8, 4, KF), (23.5, 30.6, 4, KF)])
    v = b.side(*N1, 'n'); row(v, 17.5, [(1.0, 6.7, 4, KF), (7.6, 14.6, 4, KF)])
    if not b.lod:
        icono_(w, 3.05, 20.42, 1.95, .06); icono_(v, v.L - 4.3, 20.7, 1.35, .06, False)
        ltr(v, 'SMOKE BREAK', 3.5, 21.45, .5, .03, .06, 'enyir', None, 'Arial Black', 'normal', tol=.03, fit=4.6); v.face(1.3, 5.7, 21.42, 21.98, .02, 'enyid') if False else None
        v.box(1.25, 5.1, 20.95, 21.27, 0, .06, 'enwhfr'); ftext(v, 'HUKA OUTLET - CIGARS - GIFTS & MORE', 3.17, 21.04, .17, .07, 'ensblk', 'Arial Narrow', 'bold', .07); v.poly(ell(5.75, 21.12, .5, .27, 14), .07, 'enwhfr'); ftext(v, 'VAPOR', 5.75, 21.03, .19, .08, 'enyir', 'Arial', 'bold', .06)
        v.box(.18, .62, 20.5, 21.35, 0, .3, 'enwhfr'); v.box(1.15, 1.95, 19.75, 20.05, -.18, -.15, 'enwhfr'); v.face(1.18, 1.92, 19.78, 20.02, -.145, 'ensblk'); ftext(v, 'OPEN', 1.55, 19.83, .15, -.14, 'redglow', 'Arial', 'bold', .06); ftext(w, 'CLOTHING   VINTAGE', 5.6, 19.75, .2, -.16, 'enwhfr', 'Arial', 'bold', .07)
        # three flags on slanting poles by the corner pier of the north side
        for u, cs in ((7.05, ('enyiv', 'enyib')), (8.6, ('enyis', 'enwhfr')), (10.4, ('enyir', 'enwhfr', 'enyir', 'enwhfr', 'enyir'))):
            b.bar(v.p(u, 20.45, .02), v.p(u - .3, 21.35, 1.5), .02, 'enrtub', 3); n = len(cs); [v.quad([(u - .25 + .0 * k, 21.15 - .95 * (k + 1) / n, .35 + .0 * k), (u - .3, 21.35 - 1.05 * (k + 1) / n, 1.4), (u - .3, 21.35 - 1.05 * k / n, 1.4), (u - .25, 21.15 - .95 * k / n, .35)], v.N(s, 0, 0), m) for k, m in enumerate(cs) for s in (1, -1)]
    s = b.side(*S1, 'n'); row(s, 17.1, [(.6, 8.4, 6, WF_), (9.3, 17.1, 6, WF_), (18., 25.4, 6, WF_), (26.2, 33.2, 5, WF_)])
    F(b.side(*S1, 'w'), W, low, T); F(b.side(*S1, 's'), W, low, T); F(b.side(-759.6, 171.2, -744.35, 238., 'e'), W, low, T); F(b.side(-756.5, 218.2, -744.35, 232.4, 'w'), W, low, T); F(b.side(-767.3, 232.4, -756.5, 238., 'n'), W, low, T); F(b.side(-767.3, 232.4, -744.35, 238., 's'), W, low, T); F(b.side(-767.3, 232.4, -744.35, 238., 'w'), W, low, T)
    for q, d in ((N1, 'w'), (N1, 'n'), (S1, 'n'), (S1, 'w')): u = b.side(*q, d); u.box(-.05, u.L + .05, T - .06, T + .06, -.35, .1, C, always=True); b.lod or u.quad([(u.L, R, -.35), (0, R, -.35), (0, T, -.35), (u.L, T, -.35)], u.N(0, 0, -1), W)
    rtu(b, [(-752.5, 179., 1.8, 2.4, 23.2), (-751.2, 190.5, 2., 1.6, 23.), (-754.5, 195.5, 1.4, 1.4, 23.), (-751., 195.5, 1.6, 1.4, 23.), (-757., 199., 1.4, 1.6, 23.), (-784.6, 208.4, 2.6, 1.8, 23.6)], R)
# ---------------------------------------------------------------- Broadway Apartments, 440 East (way/595951577). South and east walls: not seen.
rc('ybb', '#4a3f3a', '#423833', .3); en('ybw', '#cbc8bd', .7, grime=.25); en('ybp', '#bdae7c', .6); en('ybk', '#433733', .9)
def broadway(b):
    b.m = B = 'enybb'; W = 'enybw'; b.small = .4; low, R, T, g = 16., 27.75, 28.4, 18.5; Y = (19.35, 22.3, 25.25); yb = 27.05
    xw, xa, xc, xe, zn, zm, zs = -739.5, -729.3, -704.1, -694.7, 174.4, 239.6, 250.3; O = [(xw, zn), (xa, zn), (xa, zm), (xc, zm), (xc, zn), (xe, zn), (xe, zs), (xw, zs)]; b.top(O, R, 'roofwhite'); BX = [184.6, 190.9, 201.8, 208.6, 218.8, 225.5, 236.2]
    def band(w, a, c, o=.06): w.box(a, c, yb, yb + .28, 0, o, W, always=True)
    # north ends of the two wings: two sashes to the outside, two wide casements to the court
    for x0, x1, s in ((xw, xa, 1), (xc, xe, -1)):
        w = b.side(x0, zn, x1, zs, 'n'); L = w.L; U = (lambda u: u) if s > 0 else (lambda u: L - u); hs = []       # u from the east; the court is east of the west wing
        for y in Y: hs += [op(U(u), y, a, 1.62, B, n, (.68,) if n > 1 else (.5,), WF_, .1, .06, None, 0, glass=(.22, .24, .25), lit=.5, blinds=.3) for u, a, n in ((1.35, 1.75, 3), (3.85, 1.55, 3), (6.35, .85, 1), (8.3, .85, 1))]
        wall3(w, 0, L, low, T, hs, B); band(w, 0, L)
        if not b.lod: [(w.box(h.x - h.w / 2 - .12, h.x + h.w / 2 + .12, h.y + h.h, h.y + h.h + .24, 0, .06, W, bottom=False), w.box(h.x - h.w / 2 - .08, h.x + h.w / 2 + .08, h.y - .11, h.y, 0, .08, W, bottom=False)) for h in hs]; u = U(1.35 if s > 0 else 3.85); w.box(u - .75, u + .75, 21.42, 21.98, 0, .06, 'enybp'); ftext(w, '440', u, 21.72, .2, .07, 'ensblk', 'Arial', 'bold', .06); ftext(w, 'BROADWAY', u, 21.48, .18, .07, 'ensblk', 'Arial', 'bold', .06)
    # the court walls with their bent bays
    for w, Z in ((b.wall((xa, zn), (xa, zm)), 1), (b.wall((xc, zm), (xc, zn)), -1)):
        U = (lambda z: zm - z) if abs(w.p(0, 0, 0)[2] - zm) < .1 else (lambda z: z - zn); F(w, B, low, T); band(w, 0, w.L, .05); L_w = []
        for y in Y: L_w += [(U(z), y, .85, 1.6, 1, 2) for z in (177.2, 180.4, 187.75, 194.6, 198.0, 205.2, 212.2, 215.4, 222.2, 229., 232.2)]
        b.lod or lays(w, L_w, .02, W, None)
        for z in BX:
            u = U(z); h1, h0, d = 1.05, 1.85, .85; f = [(u - h0, 0.), (u - h1, d), (u + h1, d), (u + h0, 0.)]
            for (a, oa), (c, oc) in zip(f, f[1:]):
                p, q = w.p(a, 0, oa), w.p(c, 0, oc); v = b.wall((q[0], q[2]), (p[0], p[2])); N = v.N(); n0 = w.N()
                if N[0] * n0[0] + N[2] * n0[2] < 0: v = b.wall((p[0], p[2]), (q[0], q[2]))
                F(v, B, low, T); wd = v.L > 1.5; b.lod or v.face(0, v.L, yb, yb + .28, .04, W); b.lod and wd and v.face(.25, v.L - .25, 19.35, 26.9, .02, 'dark', G1(1.65, 2.5, 3, 2, WH, fw=.12, lit=.45), 1, 3)
                if not b.lod: lays(v, [(v.L / 2, y, 1.65 if wd else .7, 1.6, 3 if wd else 1, 2) for y in Y], .02, None); b.lod or [v.face(.12, v.L - .12, y + 1.6, y + 1.84, .02, W) for y in Y]
            b.top([(w.p(a, 0, o)[0], w.p(a, 0, o)[2]) for a, o in f], T - .02, B)
    w = b.wall((xa, zm), (xc, zm)); w = w if w.N()[2] < 0 else b.wall((xc, zm), (xa, zm)); F(w, B, low, T); band(w, 0, w.L, .05); lays(w, [(u, y, 1.2, 1.6, 2, 2) for y in Y for u in (3.2, 7.6, 17.6, 22.)], .02, None if b.lod else W)
    # west wall over the shops: plain sashes with pale sills; the others plain
    w = b.side(xw, zn, xe, zs, 'w'); F(w, B, low, T); lays(w, [(u, y, .95, 1.45, 1, 2) for y in Y for u in (2.6, 6.4, 9., 14.4, 17., 22.6, 25.2, 30.6, 33.2, 38.8, 41.4, 46.8, 49.4, 55., 57.6, 63., 65.6, 71.4)], .02, None, None if b.lod else W)
    for d in 'es': F(b.side(xw, zn, xe, zs, d), B, low, T)
    for w in b.walls(O): w.box(0, w.L, T, T + .07, -.3, .03, 'enybk', always=True); b.lod or w.quad([(w.L, R, -.3), (0, R, -.3), (0, T, -.3), (w.L, T, -.3)], w.N(0, 0, -1), B)
# ---------------------------------------------------------------- The Clairmont, 446 East (way/595952082). East and south walls: not seen.
rc('ycb', '#4b3b36', '#443530', .3); en('ycw', '#cfccc3', .65, grime=.15); en('ycs', '#66706c', .6); en('yct', '#4b3a35', .9)
def clairmont(b):
    b.m = B = 'enycb'; W = 'enycw'; b.small = .3; q = (-683., 173.6, -669.6, 198.4); low, g, R, T = 16.6, 18.95, 30.0, 30.95; w = b.side(*q, 'n'); L = w.L; Y = (20.35, 23.55, 26.75); m = L / 2; gl = dict(glass=(.22, .25, .26), lit=.55, blinds=.35); hs = []
    US = [m + s * (1.75 + .93 * k) for s in (-1, 1) for k in range(5)]
    for y in Y: hs += [op(u, y, .5, 1.8, B, 1, (.5,), WF_, .1, .05, **gl) for u in US]
    hs += [op(m, y + .25, .62, 1.9, B, 1, (.5,), WF_, .1, .05, **gl) for y in Y[1:]]; hs.append(Hole(m, g + .55, 1.15, 2.6, 1, .3, None, B, back='dark')); wall3(w, 0, L, low, T, hs, B)
    if not b.lod:
        for y in Y: [w.box(a - .38, a + 4 * .93 + .38, y - .12, y, 0, .06, 'enyct', bottom=False) for a in (m - 1.75 - 4 * .93, m + 1.75)]
        for u in US: w.box(u - .36, u + .36, Y[2] + 1.8, Y[2] + 2.02, 0, .09, 'enyct'); w.box(u - .06, u + .06, Y[2] + 1.62 + .18, Y[2] + 2.2, 0, .13, 'enyct')
        # white round arch of the door on small brackets, the number, the script sign
        A = ell(m, g + .55 + 2.05, .95, .95, 13, 0, math.pi); I = ell(m, g + .55 + 2.05, .6, .6, 13, 0, math.pi); [w.quad([(*A[k], .22), (*A[k + 1], .22), (*I[k + 1], .22), (*I[k], .22)], w.N(), W) for k in range(12)]; w.edge(A, 0, .22, W); [w.box(m + s * .775 - .19, m + s * .775 + .19, g + 1.9, g + 2.62, 0, .26, W) for s in (-1, 1)]; [w.box(m + s * .7 - .12, m + s * .7 + .12, g + .5, g + 1.9, 0, .1, W) for s in (-1, 1)]; door(w, m, g + .55, 1, .95, 2.0, -.27, WF_)
        ftext(w, '446', m + 1.35 if False else m - 1.35, g + 2.05, .36, .02, W, 'Georgia', 'bold', .05); w.box(m - .7, m + .7, g - .5, g + .5, 0, 1.2, CP_); w.box(m - .45, m + .45, 23.35, 23.6, 0, .16, 'enyct')
    y0 = 25.62; w.box(m - 1.5, m + 1.5, y0, y0 + 1.0, .25, .45, 'enycs', always=True)
    if not b.lod: ltr(w, 'Clairmont', m, y0 + .38, .62, .45, .03, W, None, 'Brush Script MT', 'normal', tol=.025, fit=2.6); ftext(w, 'APARTMENTS', m, y0 + .1, .15, .46, W, 'Arial', 'normal', .06) if False else w.face(m - 1.35, m + 1.35, y0 + .1, y0 + .22, .46, 'enyct')
    w = b.side(*q, 'w'); F(w, B, low, T); lays(w, [(u, y, .8, 1.5, 1, 2) for u, ys in ((5.2, Y[1:]), (9.6, Y), (13.0, Y[:1]), (17.2, Y), (21.4, Y)) for y in ys], .02, None, None if b.lod else 'enyct')
    for d in 'es': F(b.side(*q, d), B, low, T)
    P = rect(*q); b.top(P, R, 'roof'); b.parapet(P, R, T - R, .3, B); cope(b, P, T, 'enyct', .04, .1); b.lod or w.s.side(*q, 'n').box(0, L, T - .75, T - .6, 0, .07, 'enyct'); units(b, [(-676., 181., 1.2, 1.2, 31.2), (-673.6, 187., 2.6, .7, 31.0), (-679.5, 194., 1., 1., 31.)], R, 'enrtub')
# ---------------------------------------------------------------- 777 and 779 East (ways 346669568, 346669569), one low brick building: The Royal Tier and the restaurant (sign "cafeniche" in June 2022; the map calls the place The Brick now). DvCjMCfwuxw 1730.5 to 1734.4 s. North and east walls: not seen. The white plate over the south opening of the porch could not be read and stays blank.
rc('yrb', '#48302c', '#402a27', .2, .16); en('yrg', '#4c5054', .7, 'metal', 2.); en('yrd', '#3c3f42', .7); en('yre', '#c9c6bd', .7); en('yrl', '#74787a', .6)
def brick777(b):
    b.m = B = 'enyrb'; G_, D = 'enyrg', 'enyrd'; b.small = .3; q = (109.25, 101.7, 126.65, 124.4); low, g, R, T = 36.3, 38.35, 42.15, 42.5; w = b.side(*q, 's'); L = w.L; gl = dict(glass=(.10, .12, .14), lit=.45)
    hs = [Hole(1.95, g + .05, 1.9, 2.5, 0, 1.1, None, B, back='dark')]; units_ = (4.0, 9.7); hs += [op(a + .95 + 1.35 * k, 39.15, .62, 1.75, G_, 1, (), KF, .16, .05, **gl) for a in units_ for k in range(3)]; hs.append(op(15.85, g + .12, 1.55, 2.45, B, 1, (), WF_, .08, .08, lit=.5)); wall3(w, 0, L, low, T, hs, B)
    if b.lod: [w.face(a, a + 4.6, 38.7, 41.4, .01, G_) for a in units_]
    else:
        for a in units_:       # slate-grey upright boards between the narrow windows, a wide board over them, flower boxes at the foot
            for x0, x1 in ((0, .58), (1.32, 1.93), (2.67, 3.28), (4.02, 4.6)): w.box(a + x0, a + x1, 38.75, 41.05, 0, .09, G_)
            w.box(a, a + 4.6, 40.95, 41.42, 0, .11, G_); w.box(a, a + 4.6, 38.72, 39.13, 0, .08, D)
        door(w, 15.85, g + .15, 1, .95, 2.35, -.03, WF_); w.box(14.85, 17.05, 41.12, 41.58, 0, .07, 'enwhfr'); ftext(w, 'cafeniche', 15.95, 41.25, .22, .08, 'enyrl', 'Century Gothic', 'normal', .05)
        [swan(w, u, 41.7, 'enwhfr', .5, .32, 'enwhfr', .17) for u in (15.25, 15.95, 16.65)]; w.box(1.25, 1.95, 41.18, 41.42, 0, .05, 'enwhfr'); w.box(2.02, 2.6, 41.18, 41.42, 0, .05, 'enwhfr')
    v = b.side(*q, 'w'); L = v.L; hs = [Hole(L - 2.55, g + .05, 2.6, 2.6, 0, 1.1, None, B, back='dark'), op(L - 8.6, 39.75, 1.4, 1.0, B, 3, (.5,), KF, .14, .04, **gl)]; wall3(v, 0, L, low, T, hs, B)
    if not b.lod: p = v.p(L - 2.55, 41.63, .02); v.poly(ell(L - 2.55, 41.62, .52, .52, 16), .07, 'enyre'); v.edge(ell(L - 2.55, 41.62, .52, .52, 16), 0, .07, 'enyre'); v.poly(ell(L - 2.55, 41.62, .3, .3, 12), .08, 'enrtub'); swan(v, L - 6.9, 41.0, 'enwhfr', .45, .15, 'enwhfr', .15); v.box(L - 5.3, L - 4.8, 39.65, 39.95, 0, .08, 'enrtub')
    for d in 'en': F(b.side(*q, d), B, low, T)
    P = rect(*q); b.top(P, R, 'roofwhite'); b.parapet(P, R, T - R, .28, B); cope(b, P, T, 'enyre', .03, .06); rtu(b, [(118.3, 108.2, 2.2, 2.6, 43.4), (119.2, 111.2, 2.2, 2.4, 43.6), (121.2, 116.4, .9, 1.4, 43.2), (122., 118.2, .8, .8, 42.9)], R)
# ---------------------------------------------------------------- Rose Laundry, 900 East 300 South (way/227263289), 36YPDxrLuyg 40 to 68 s and DvCjMCfwuxw 1766 s. South and east walls: not seen.
en('ylw', '#a8967a', .92, 'plaster', 3., grime=.25); en('ylr', '#7e2427', .6); en('ylg', '#5d8068', .6, 'metal', 1.6, grime=.2); en('ylp', '#701b21', .7); en('ylq', '#3f0e13', .75); en('ylo', '#8e2a30', .7); en('ylt', '#2b5a5e', .75); en('ylu', '#3a1c26', .8); en('ylf', '#4d5052', .92, 'slate', 1.6)
def rose_(w, u, v, s, o):
    """The painted rose: three leaves, a lobed flower and its curled petals."""
    leaf = lambda a, r0, r1, wd, m: w.poly(ccw3([(u + s * (r0 * math.cos(a) + k * math.sin(a)), v + s * (r0 * math.sin(a) - k * math.cos(a))) for r0, k in ((r0, 0), ((r0 * 2 + r1) / 3, wd), ((r0 + r1 * 2) / 3, wd * .9), (r1, 0), ((r0 + r1 * 2) / 3, -wd * .9), ((r0 * 2 + r1) / 3, -wd))]), o, m)
    leaf(2.55, .5, 1.5, .34, 'enylt'); leaf(3.75, .5, 1.45, .36, 'enylt'); leaf(.1, .6, 1.45, .3, 'enylu'); n = 27; P = [(u + s * (1.0 + .09 * math.cos(t * 5 + .6)) * 1.02 * math.cos(t), v + s * (.98 + .08 * math.cos(t * 5 + .6)) * math.sin(t)) for t in [2 * math.pi * k / n for k in range(n)]]; w.poly(P, o + .008, 'enylp')
    for k, (r, a0, a1, d, m) in enumerate(((.86, .3, 1.5, .13, 'enylo'), (.86, 1.9, 3.1, .13, 'enylo'), (.84, 3.6, 4.7, .13, 'enylo'), (.85, 5.1, 6.1, .12, 'enylo'), (.66, 1.0, 2.6, .12, 'enylq'), (.66, 3.0, 4.6, .12, 'enylq'), (.64, 5.0, 6.8, .12, 'enylq'), (.46, .2, 1.9, .1, 'enylo'), (.45, 2.3, 4.2, .1, 'enylq'), (.44, 4.6, 6.0, .1, 'enylo'), (.24, 0., 4.4, .12, 'enylq'))):
        n = 6; A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; w.poly(ccw3([(u + s * r * math.cos(t), v + s * r * math.sin(t)) for t in A] + [(u + s * (r - d * math.sin(math.pi * i / n) - .01) * math.cos(t), v + s * (r - d * math.sin(math.pi * i / n) - .01) * math.sin(t)) for i, t in list(enumerate(A))[::-1]]), o + .016, m)
def ccw3(r): return r if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(r, r[1:] + r[:1])) > 0 else r[::-1]
def rose_laundry(b):
    b.m = W = 'enylw'; E, gl = 'enylr', dict(glass=(.20, .22, .22), lit=.6, blinds=.15); b.small = .3; x0, xj, x1, zn, zs, ze = 413.55, 430.1, 436.85, 171.4, 178.3, 182.5; low, g, T, T2, yk, ye = 45.4, 47.4, 52.7, 51.9, 54.4, 51.2; xk = 433.35
    w = b.side(x0, zn, xj, zs, 'w'); L = w.L; H = [Hole(3.35, 48.35, 5.75, 2.05, 0, .14, None, W)]; hs = [op(1.13, 48.35, 1.35, 2.05, W, 1, (), WF_, .14, .08, **gl), op(2.55, 48.35, 1.35, 2.05, W, 1, (), WF_, .14, .08, **gl), op(4.0, 48.35, 1.5, 2.05, W, 1, (.5,), WF_, .14, .08, **gl), op(5.5, 48.35, 1.45, 2.05, W, 1, (), WF_, .14, .08, **gl)]; wall3(w, 0, L, low, T, hs, W)
    if b.lod: w.face(.3, 2.6, 50.85, 52.3, .02, 'enylp')
    else: rose_(w, 1.62, 51.5, 1.0, .01); w.box(4.0 - .03, 4.03, 49.4, 50.35, -.14, -.05, WF_); w.box(.3, 6.4, 48.22, 48.35, 0, .1, W); ftext(w, 'OPEN', .95, 50.05, .17, -.12, 'redglow', 'Arial', 'bold', .06)
    # north wall: the flat part falls a little to the east, then the gable of the higher back part in the same face; u counts from the east
    n = b.side(x0, zn, x1, zs, 'n'); L = n.L; X = lambda d: L - d; y_ = lambda d: T - (T - T2) * d / (xj - x0); hs = [op(X(.95 + 1.02 * k), 48.35, .94, 2.05, W, 1, (), WF_, .14, .07, **gl) for k in range(6)] + [op(X(7.35), g + .3, .95, 2.15, W, 1, (.55,), 'enylg' if False else ZF, .16, .08, lit=.4), op(X(11.6), 48.5, 1.1, 1.75, W, 1, (), WF_, .14, .07, **gl), op(X(13.0), 48.5, 1.4, 1.75, W, 2, (.5,), WF_, .14, .07, **gl)]
    ring = [(0, low), (L, low), (L, T), (X(xj - x0), T2), (x1 - xk, yk), (0, ye)]; ring = ring
    if b.lod: n.poly(ccw3(ring), 0, W); [n.face(h.x - h.w / 2, h.x + h.w / 2, h.y, h.y + h.h, .02, 'dark', h.pane, 1, 1) for h in hs[6:]]; n.face(X(6.6), X(.45), 48.35, 50.4, .02, 'dark', G1(6.1, 2.05, 6, 1, WH), 1, 1)
    else: wall3(n, 0, L, low, 50.9, hs, W); n.poly(ccw3([(0, 50.9), (L, 50.9), (L, T), (X(xj - x0), T2), (x1 - xk, yk), (0, ye)]), 0, W); n.box(X(6.6), X(.4), 48.22, 48.35, 0, .1, W); door(n, X(7.35), g + .32, 1, .85, 2.05, -.15, ZF)
    def strip(a, c, h=.17, o=.05): (u0, v0), (u1, v1) = (a, c) if a[0] < c[0] else (c, a); n.quad([(u0, v0 - h, o), (u1, v1 - h, o), (u1, v1, o), (u0, v0, o)], n.N(), E); n.quad([(u0, v0, o), (u1, v1, o), (u1, v1, -.28), (u0, v0, -.28)], (0, 1, 0), E)
    strip((L, T), (X(xj - x0), T2)); strip((X(xj - x0), T2 + .02), (x1 - xk, yk + .05)); strip((x1 - xk, yk + .05), (0, ye + .02)); w.box(0, w.L, T - .17, T, -.28, .05, E, always=True)
    # green metal shed roof over the side door and the second window
    a, c = X(14.6), X(6.3); y0, y1, o = 50.35, 50.95, 1.25; n.quad([(a, y0, o), (c, y0, o), (c, y1, .02), (a, y1, .02)], n.N(0, 1, .5), 'enylg'); n.box(a, c, y0 - .1, y0, o - .04, o, 'enylg', bottom=False, always=True)
    if not b.lod: n.quad([(a, y0 - .02, o), (c, y0 - .02, o), (c, y1 - .02, .02), (a, y1 - .02, .02)], n.N(0, -1, -.5), 'enylg'); [b.tri([n.p(u, y0, .02), n.p(u, y0, o), n.p(u, y1, .02)], n.N(s, 0, 0), 'enylg') for u, s in ((a, -1), (c, 1))]; n.box(.7, 1.75, 49.45, 49.95, 0, .04, 'enwhfr'); [ftext(n, t, 1.22, 49.73 - .2 * k, .15, .05, E, 'Arial', 'bold', .06) for k, t in enumerate(('EXTRA', 'PARKING'))]; pane3(n, x1 - xk - .3, x1 - xk + .25, 52.75, 53.3, .02, 1, (), ZF, .05, .04)
    F(b.side(x0, zn, xj, zs, 's'), W, low, T); F(b.side(xj, zn, x1, ze, 'e'), W, low, ye); F(b.side(xj, zs, x1, ze, 'w'), W, low, T2); s = b.side(xj, zn, x1, ze, 's'); s.poly(ccw3([(0, low), (s.L, low), (s.L, ye), (xk - xj, yk), (0, T2 - .3)]), 0, W)
    b.top(rect(x0, zn, xj, zs), 51.75, 'roof'); [b.lod or b.quad([(p[0], 51.75, p[1]), (q[0], 51.75, q[1]), (q[0], q[2], q[1]), (p[0], p[2], p[1])], h, W) for p, q, h in (((x0 + .28, zn, T), (x0 + .28, zs, T), (1, 0, 0)), ((x0, zn + .28, T), (xj, zn + .28, T2), (0, 0, 1)), ((x0, zs - .2, T), (xj, zs - .2, T), (0, 0, -1)))]
    skin(b, [(xk, yk, zn), (x1 + .15, ye - .05, zn), (x1 + .15, ye - .05, ze + .1), (xk, yk, ze + .1)], 'enylf', (1, 1, 0)); skin(b, [(xk, yk, zn), (xj - .6, T2 - .75, zn), (xj - .6, T2 - .75, ze + .1), (xk, yk, ze + .1)], 'enylf', (-1, 1, 0))
    rtu(b, [(420.2, 175.2, 1.2, 1.2, 53.5)], 51.75); b.lod or [(b.lathe(x, 173.3, [(.16, 52.0), (.16, 52.8)], 'enrtub', 8), b.lathe(x, 173.3, [(.02, 52.75), (.3, 52.85), (.33, 53.1), (.2, 53.3), (.01, 53.35)], 'enrtub', 9)) for x in (429.0, 430.0)]
# ---------------------------------------------------------------- St Paul's Episcopal Church, 261 South 900 East (way/455581284), 36YPDxrLuyg 40 to 67 s. Seen from the south-west: the west gable, the south side of the nave. The parish house and cloister to the north and all north and east walls: not seen, plain.
en('yps', '#6c645a', .95, 'stone', 2.2, var=.6, alt=lin('#7d7467'), grime=.3); en('ypr', '#45484a', .92, 'slate', 1.8, var=.3, grime=.3); en('ypt', '#2c2522', .85, 'wood', 2.); en('ypb', '#b3a88f', .9, 'plaster', 3., grime=.25); en('ypo', '#a69a84', .9, 'stone', 3., grime=.25); en('ypw', '#4b3a2d', .85, 'wood', 2.); en('ypd', '#641d1f', .6); en('ypl', '#20262a', .3); en('ypg', '#857d70', .95, 'plaster', 3., grime=.3)
def gable_(b, w, uc, half, y0, ye, yt, m, trim='enypt', o=0., wd=.22):
    """Gable wall centred on uc: foot y0, eaves ye, ridge yt, with dark barge boards."""
    w.poly([(uc - half, y0), (uc + half, y0), (uc + half, ye), (uc, yt), (uc - half, ye)], o, m)
    if not b.lod and trim: [w.poly(ccw3([(uc + s * half, ye - wd * 1.6), (uc + s * half, ye + .04), (uc, yt + .06), (uc, yt - wd * 1.9)]), o + .1, trim) for s in (-1, 1)]
def roof_(b, x0, z0, x1, z1, ye, yt, axis, at, m='enypr', o=.25):
    """Two roof slopes over the box; the ridge runs along the axis at the given place."""
    k = (yt - ye) / (((at - x0) if axis == 'z' else (at - z0)))
    if axis == 'z': k2 = (yt - ye) / (x1 - at); b.quad([(x0 - o, ye - o * k, z0), (x0 - o, ye - o * k, z1), (at, yt, z1), (at, yt, z0)], (-k, 1, 0), m); b.quad([(x1 + o, ye - o * k2, z0), (x1 + o, ye - o * k2, z1), (at, yt, z1), (at, yt, z0)], (k2, 1, 0), m)
    else: k2 = (yt - ye) / (z1 - at); b.quad([(x0, ye - o * k, z0 - o), (x1, ye - o * k, z0 - o), (x1, yt, at), (x0, yt, at)], (0, 1, -k), m); b.quad([(x0, ye - o * k2, z1 + o), (x1, ye - o * k2, z1 + o), (x1, yt, at), (x0, yt, at)], (0, 1, k2), m)
def timber_(w, uc, half, y0, ye, yt, o, n, base=True):
    """Buff plaster with dark upright timbers, cut to the slope of the gable."""
    if w.s.lod: return
    top = lambda u: ye + (yt - ye) * (1 - abs(u - uc) / half)
    for k in range(n + 1): u = uc - half + 2 * half * k / n; u = min(max(u, uc - half + .06), uc + half - .06); t = top(u) - .1; t > y0 + .1 and w.box(u - .07, u + .07, y0, t, o, o + .05, 'enypt', bottom=False)
    base and w.box(uc - half, uc + half, y0 - .12, y0 + .1, o, o + .07, 'enypt')
def lancet(w, u, y, a, h, o, n=1, arch=True, m='enypo'):
    """A leaded window with a pale stone frame laid on the rubble; n lights."""
    k = 6; A = [(u - a / 2, y), (u + a / 2, y)] + ([(u + a / 2 * math.cos(t), y + h - a * .62 + a * .62 * math.sin(t)) for t in [math.pi * i / k for i in range(k + 1)]] if arch else [(u + a / 2, y + h), (u - a / 2, y + h)])
    if w.s.lod: w.poly(A, o + .02, 'enypl'); return
    q = .17; B_ = [(u - a / 2 - q, y - .12), (u + a / 2 + q, y - .12)] + ([(u + (a / 2 + q) * math.cos(t), y + h - a * .62 + (a * .62 + q) * math.sin(t)) for t in [math.pi * i / k for i in range(k + 1)]] if arch else [(u + a / 2 + q, y + h + q), (u - a / 2 - q, y + h + q)])
    w.poly(B_, o + .05, m); w.edge(B_, o, o + .05, m); w.poly(A, o + .06, 'enypl')
    for j in range(1, n): x = u - a / 2 + a * j / n; w.box(x - .05, x + .05, y, y + h - (.12 if j * 2 == n else a * .22) * arch, o + .06, o + .1, m, bottom=False)
    [w.box(u - a / 2, u + a / 2, v, v + .03, o + .06, o + .075, 'enrtud', bottom=False, sides=False) for v in [y + .55 * i for i in range(1, int((h - a * .5) / .55))]]
def st_pauls(b):
    b.m = S = 'enyps'; RF, TB, BF, PO = 'enypr', 'enypt', 'enypb', 'enypo'; b.small = .4; low, g = 46.9, 49.2; x0, x1, zn, zs, zk, ye, yk = 414.9, 448.8, 113.7, 123.25, 118.45, 53.6, 62.3; xw = 439.8
    # nave
    F(b.side(x0, zn, x1, zs, 's'), S, low, ye); F(b.side(x0, zn, x1, zs, 'n'), 'enypg', low, ye); roof_(b, x0 - .25, zn, x1 + .2, zs, ye, yk, 'x', zk); e = b.side(x0, zn, x1, zs, 'e'); gable_(b, e, e.L / 2, e.L / 2, low, ye, yk, 'enypg', None)
    w = b.side(x0, zn, x1, zs, 'w'); L = w.L; uc = zk - zn; gable_(b, w, uc, L / 2, low, ye, yk, S, TB, 0., .3); yt = 57.75; h = (L / 2) * (yk - yt) / (yk - ye) - .25; w.poly([(uc - h, yt), (uc + h, yt), (uc, yk - .45)], .03, BF); timber_(w, uc, h, yt, yt, yk - .45, .03, 9)
    if not b.lod:      # three tall windows between smooth buff piers with sloping sills
        for u in (uc - 1.85, uc - .63, uc + .63, uc + 1.85): w.box(u - .22, u + .22, low, 57.6, 0, .32, PO); w.quad([(u - .22, 56.6, .55), (u + .22, 56.6, .55), (u + .22, 57.6, .32), (u - .22, 57.6, .32)], w.N(0, .3, 1), PO) if False else None
        for u in (uc - 1.24, uc, uc + 1.24): w.face(u - .4, u + .4, 51.5, 57.4, .04, 'enypl'); w.box(u - .4, u + .4, 51.15, 51.5, 0, .24, PO); w.box(u - .02, u + .02, 51.5, 57.4, .04, .1, PO, bottom=False); [w.box(u - .4, u + .4, v, v + .04, .04, .07, 'enrtud', bottom=False, sides=False) for v in (52.5, 53.5, 54.5, 55.5, 56.5)]; w.box(u - .4, u + .4, 54.1, 54.35, .04, .12, PO)
        w.box(uc - 2.1, uc + 2.1, 57.45, 57.7, 0, .36, TB)
    else: [w.face(u - .4, u + .4, 51.5, 57.4, .02, 'enypl') for u in (uc - 1.24, uc, uc + 1.24)]
    # stone foot of the belfry at the south-west corner, the timber belfry with its slate spire
    q = (x0 - .02, 121.6, 418.9, 124.25); [F(b.side(*q, d), S, low, 57.2) for d in 'wse']; b.top(rect(*q), 57.2, RF); v = b.side(x0 - .02, 122.2, 416.5, 124.1, 'w'); gable_(b, v, .95, .95, 57.2, 57.7, 59.2, BF); timber_(v, .95, .9, 57.2, 57.6, 59.1, .0, 4); roof_(b, x0 - .2, 122.2, 416.6, 124.1, 57.7, 59.25, 'x', 123.15, RF, .12)
    q = (415.95, 122.15, 418.35, 124.15); y1 = 59.85
    for d in 'nesw':
        v = b.side(*q, d); v.face(0, v.L, 57.2, y1, 0, 'enypw')
        if not b.lod: v.face(.35, v.L - .35, 57.75, 59.5, .01, 'dark'); [v.box(a, a + .16, 57.2, y1, 0, .07, 'enypw', bottom=False) for a in (0, v.L - .16)]; [v.box(.3, v.L - .3, y, y + .06, .01, .06, TB) for y in (57.95, 58.3, 58.65, 59.0)] if d in 'ns' else None
    cx, cz = 417.15, 123.15; b.frustum(rect(q[0] - .25, q[1] - .25, q[2] + .25, q[3] + .25), y1 - .15, rect(cx - .5, cz - .5, cx + .5, cz + .5), 61.55, RF); b.frustum(rect(cx - .5, cz - .5, cx + .5, cz + .5), 61.55, rect(cx - .03, cz - .03, cx + .03, cz + .03), 65.8, RF); b.lod or b.bar((cx, 65.7, cz), (cx, 66.4, cz), .03, TB, 4)
    # south porch: dark timber frame with buff plaster, round-headed pale doorway, red door
    q = (415.2, 124.2, 418.9, 126.4); xm = 417.05; v = b.side(*q, 's'); gable_(b, v, xm - q[0], 1.85, low, 52.35, 56.0, BF); timber_(v, xm - q[0], 1.85, 50.0, 52.35, 56.0, 0, 8); v.box(0, v.L, low, 50.0, 0, .06, PO); roof_(b, q[0], 122.5, q[2], 126.65, 52.35, 56.0, 'z', xm)
    if not b.lod: k = 8; o_ = [(1.85 + 1.0 * math.cos(math.pi * i / k), 51.55 + .55 * math.sin(math.pi * i / k)) for i in range(k + 1)]; i_ = [(1.85 + .66 * math.cos(math.pi * i / k), 51.4 + .4 * math.sin(math.pi * i / k)) for i in range(k + 1)]; v.poly([(.85, g - .1), (2.85, g - .1)] + o_, .08, PO); v.edge([(.85, g - .1), (2.85, g - .1)] + o_, 0, .08, PO); v.poly([(1.19, g + .1), (2.51, g + .1)] + i_, .09, 'enypd'); v.box(1.84, 1.86, g + .1, 51.8, .09, .1, TB); v.box(0, v.L, 52.25, 52.5, 0, .08, TB); v.box(1.75, 1.95, 52.75, 53.1, 0, .16, 'lampglow')
    for d in 'we':
        v = b.side(*q, d); F(v, BF, low, 52.35)
        if not b.lod: v.box(0, v.L, low, 50.0, 0, .06, PO); [v.box(u - .07, u + .07, 50.0, 52.35, 0, .05, TB, bottom=False) for u in (.07, .5, .95, 1.4, 1.8, v.L - .07)]
    # low gables over the windows of the nave: three of rubble, the one east of the transept with timbers
    for x, m in ((422.4, S), (427.3, S), (432.1, S), (442.2, BF)):
        q = (x - 1.3, 122., x + 1.3, 123.75); v = b.side(*q, 's'); gable_(b, v, 1.3, 1.3, low, 53.7, 56.0, m, TB, 0., .16); roof_(b, q[0], 121.4, q[2], 124.0, 53.7, 56.0, 'z', x, RF, .15)
        if m == S: lancet(v, 1.3, 51.0, 1.35, 3.1, 0, 3)
        else: timber_(v, 1.3, 1.3, 50.3, 53.7, 56.0, 0, 7)
        b.lod or [F(b.side(*q, d), m, low, 53.7) for d in 'we']
    # transept with its tall window and a small cross; its north arm is plain
    q = (434.45, 112.5, 439.75, 125.25); xm = 437.1; v = b.side(*q, 's'); gable_(b, v, v.L / 2, v.L / 2, low, 53.4, 58.75, S, TB, 0., .2); roof_(b, q[0], q[1] - .2, q[2], q[3] + .2, 53.4, 58.75, 'z', xm); lancet(v, v.L / 2, 51.0, 1.5, 4.3, 0, 2); [F(b.side(434.45, zs, 439.75, 125.25, d), S, low, 53.4) for d in 'we']; v = b.side(*q, 'n'); gable_(b, v, v.L / 2, v.L / 2, low, 53.4, 58.75, 'enypg', None); [F(b.side(434.45, 112.5, 439.75, zn, d), 'enypg', low, 53.4) for d in 'we']
    b.lod or (b.box(xm, 58.6, 125.3, .08, .8, .08, TB), b.box(xm, 59.05, 125.3, .42, .08, .08, TB))
    # parish house and cloister to the north: masses and roofs from the lidar, plain
    M = 'enypg'
    for q, y0, y1, ax, at in (((440., 71.5, 448.8, zn + .5), 55.6, 57.7, 'z', 442.6), ((431.6, 55.3, 448.8, 71.5), 56.0, 59.1, 'z', 440.), ((419.4, 76.6, 431.2, 86.3), 53.6, 58.1, 'x', 81.5)):
        [F(b.side(*q, d), M, low, y0) for d in 'nesw']; roof_(b, *q, y0, y1, ax, at)
        for d in ('ns' if ax == 'z' else 'we'): v = b.side(*q, d); u = (at - q[0] if d == 's' else q[2] - at) if ax == 'z' else (at - q[1] if d == 'w' else q[3] - at); v.poly(ccw3([(0, y0), (v.L, y0), (u, y1)]), 0, M)
    q = (431.2, 71.5, 440., 97.5); [F(b.side(*q, d), M, low, 55.3) for d in 'nesw']; b.top(rect(*q), 55.3, 'roof'); q = (436.8, 97.5, 440., 112.5); [F(b.side(*q, d), M, low, 53.2) for d in 'nesw']; b.top(rect(*q), 53.2, 'roof')
# ================================================================ what stands between the shops
def win_(w, L, o=.02, lit=.45):
    """Flat windows, nothing round them: (centre, foot, width, height, panes across, up, frame)."""
    for u, y, a, h, px, py in L: w.face(u - a / 2, u + a / 2, y, y + h, o, 'dark', G1(a, h, px, py, WH, lit=lit, blinds=.35, glass=(.20, .22, .23)), 1, 1)
def far_(w, u0, u1, y0, y1, nx, ny, fr=WH):
    """All windows of a wall as one painted field for the far model: only their glass row by row."""
    for k in range(ny): h = (y1 - y0) / ny; w.face(u0, u1, y0 + k * h, y0 + k * h + h * .55, .02, 'dark', G1((u1 - u0) / nx, h * .55, 1, 1, fr, fw=.35, lit=.4), nx, 1)
# ---------------------------------------------------------------- 930 East (way/455589587), 36YPDxrLuyg 69 to 74 s. South and east walls: not seen.
rc('yab', '#46423e', '#3b3835', .3, .35); en('yaf', '#a5a196', .92, 'plaster', 3., grime=.35); en('yaw', '#cfccc4', .65, grime=.15); en('yap', '#352e2a', .9); en('yad', '#5a3622', .6, 'wood', 2.); en('yar', '#5f6668', .6, 'metal', 2.)
def flats930(b):
    b.m = B = 'enyab'; W, FT, P_ = 'enyaw', 'enyaf', 'enyap'; b.small = .35; q = (481.8, 175.4, 497., 215.2); low, g, yf, R, T = 47.6, 50.05, 52.05, 60.7, 61.25; Y = (53.1, 55.95, 58.8); w = b.side(*q, 'n'); L = w.L; m = L / 2; US = [m + s * u for s in (-1, 1) for u in (2.55, 4.45, 6.35)]
    F(w, FT, low, yf); hs = [op(u, y, .72, 1.6, B, 1, (.5,), WF_, .1, .05, lit=.45, blinds=.4) for y in Y for u in US] + [op(m, Y[1], 1.3, 1.6, B, 2, (.5,), WF_, .1, .05, lit=.4), op(m, Y[2] - .1, 1.75, 2.35, B, 3, (.33, .64), WF_, .1, .06, None, 1, lit=.4)]; wall3(w, 0, L, yf, T, hs, B)
    if not b.lod: yc = Y[2] - .1 + 2.35 - .875; e = lambda r, k: (m + r * math.cos(math.pi * k / 10), yc + r * math.sin(math.pi * k / 10), .03); [w.quad([e(.82, k), e(1.0, k), e(1.0, k + 1), e(.82, k + 1)], w.N(0, 0, 1), W) for k in range(10)]
    K = [(m - 2.0, T), (m + 2.0, T)] + [(m + 1.55 * math.cos(t), T + .35 + .75 * math.sin(t)) for t in [math.pi * k / 6 for k in range(7)]]; K = [(m - 2.0, T), (m + 2.0, T), (m + 1.75, T + .4)] + [(m + 1.3 * math.cos(t), T + .4 + .6 * math.sin(t)) for t in [math.pi * k / 6 for k in range(7)]] + [(m - 1.75, T + .4)]; w.poly(ccw3(K), 0, B); w.quad([(m + 2., T, -.4), (m - 2., T, -.4), (m - 1.3, T + 1., -.4), (m + 1.3, T + 1., -.4)], w.N(0, 0, -1), B)
    for a, c in ((1.05, m - 2.), (m + 2., L - 1.05)): w.box(a, c, T - .12, T + .1, -.2, .22, W, always=True)
    for a, c in ((0, 1.05), (L - 1.05, L)): w.box(a, c, T, T + .85, -.9, .04, B, 'roof', always=True)
    if not b.lod:
        for u in [m + s * u for s in (-1, 1) for u in (1.6, 3.5, 5.4, 7.3)]: w.box(u - .1, u + .1, yf, T - .15, 0, .1, P_, bottom=False)
        win_(w, [(u, 50.75, .8, .85, 1, 1) for u in US]); w.box(0, L, yf - .12, yf + .02, 0, .07, FT)
        # white hood on columns before a round-headed timber door in a low dark porch
        z = 1.5; w.box(m - 1.7, m + 1.7, low, 53.0, 0, .5, B); [w.box(m + s * 1.25 - .13, m + s * 1.25 + .13, g, 52.7, .5, z, W, bottom=False) for s in (-1, 1)]; w.box(m - 1.55, m + 1.55, 52.7, 53.0, 0, z + .1, W, bottom=True); [w.quad([(m + s * 1.65, 53.0, z + .15), (m, 53.75, z + .15), (m, 53.75, .5), (m + s * 1.65, 53.0, .5)], w.N(s, 1.6, 0), 'enyar') for s in (-1, 1)]; w.poly([(m - 1.6, 53.0), (m + 1.6, 53.0), (m, 53.7)], z + .1, W)
        D = [(m - .62, g + .35), (m + .62, g + .35)] + [(m + .62 * math.cos(t), 52.0 + .55 * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]]; w.poly(D, .52, 'enyad'); w.box(m - .01, m + .01, g + .35, 52.5, .52, .54, P_); w.box(m - 1.3, m + 1.3, low, g + .33, .5, 1.8, FT)
    v = b.side(*q, 'w'); L = v.L; F(v, FT, low, yf); v.face(0, L, yf, T, 0, B); C = [3.4 + 4.15 * k for k in range(9)]
    if b.lod: far_(v, 1.3, L - 1.3, 53.1, 61.6, 9, 3); far_(w, .3, 6., 53.1, 61.6, 3, 3) if False else None
    else: lays(v, [(u, y, 1.55, 1.45, 2, 2) for u in C for y in Y], .02, None, FT); win_(v, [(u, 50.7, 1.4, .8, 2, 1) for u in C]); [v.box(u - .06, u + .06, yf, T, 0, .1, W, bottom=False) for u in (6.6, 23.2)]; v.box(0, L, yf - .12, yf + .02, 0, .07, FT)
    v.box(1., L, T - .12, T + .1, -.2, .2, W, always=True); [v.box(u, u + 1.1, T, T + .85, -.9, .04, B, 'roof', always=True) for u in (.0, 20.0)]
    for d in 'es': F(b.side(*q, d), B, low, T)
    b.top(rect(*q), R, 'roof'); b.lod or b.parapet(rect(*q), R, T - R, .3, B); units(b, [(488.5, 188.5, 1.6, 1.6, 61.5), (490., 201., 2.2, 1.6, 62.2)], R, 'enyap')
# ---------------------------------------------------------------- 933 East (way/455581281), 36YPDxrLuyg 71 to 73 s. The half of the street front behind the trees, north and east walls: not seen.
rc('ygb', '#56403a', '#4b3833', .25, .2); en('ygw', '#c9c6bd', .6); en('ygd', '#211c1a', .9); en('ygr', '#2e2a28', .6)
def flats933(b):
    b.m = B = 'enygb'; W, D = 'enygw', 'enygd'; b.small = .35; q = (488.2, 80.6, 500.6, 126.4); low, R = 47.9, 58.05; g = 50.35; w = b.side(*q, 's'); L = w.L; F(w, B, low, R - .1); Y = (51.0, 53.55, 56.1); lays(w, [(3.2, y, 1.9, 1.3, 2, 1) for y in Y], .02, None, None if b.lod else W, glass=(.26, .29, .30))
    v = b.side(*q, 'w'); L = v.L                     # u from the north: galleries sunk into the wall, brick between
    if b.lod: F(v, B, low, R - .1); [v.face(a, a + 8.2, y - .3, y + 1.75, .02, D) for a in (3., 17.5, 32.) for y in Y]
    else:
        hs = [Hole(a + 4.1, y - .55, 8.2, 2.3, 0, 1.4, None, D, back='enygd') for a in (3., 17.5, 32.) for y in Y]; wall3(v, 0, L, low, R - .1, hs, B)
        for a in (3., 17.5, 32.):
            for y in Y:
                [v.box(a, a + 8.2, yy, yy + .05, -.08, -.03, 'enygr', bottom=False, sides=False) for yy in (y - .1, y + .2, y + .5)]; [v.box(u - .025, u + .025, y - .55, y + .5, -.09, -.03, 'enygr', bottom=False) for u in (a + 2.05, a + 4.1, a + 6.15)]; v.face(a + .5, a + 1.5, y - .5, y + 1.5, -1.36, 'enygw'); v.face(a + 2.2, a + 4.2, y + .2, y + 1.4, -1.36, 'dark', G1(2., 1.2, 2, 1, WH, lit=.6), 1, 1); v.box(a + 1.7, a + 1.85, y + 1.2, y + 1.4, -1.36, -1.25, 'lampglow')
    for d in 'ne': F(b.side(*q, d), B, low, R - .1)
    o = .7; P = rect(q[0] - o, q[1] - o, q[2] + o, q[3] + o); b.top(P, R + .2, 'roofwhite'); b.lod or b.top(P, R - .1, W, down=True); [s.face(0, s.L, R - .1, R + .22, 0, W) for s in b.walls(P)]
# ---------------------------------------------------------------- 938 East (way/507435184), 36YPDxrLuyg 72 to 75 s: beige wall, pierced block screens between fins, dark open galleries to the west. South and east walls: not seen.
en('yjp', '#8b8474', .92, 'plaster', 3., grime=.3); en('yjs', '#7a7365', .92, grime=.3); en('yjd', '#26231f', .9); en('yjw', '#b9b5aa', .7)
def flats938(b):
    b.m = B = 'enyjp'; b.small = .35; q = (501.6, 175.2, 515.2, 236.6); low, R = 47.7, 57.3; w = b.side(*q, 'n'); L = w.L; F(w, B, low, R)      # u from the east
    for a in (7.1, 10.1):
        w.face(a + .15, a + 2.85, 50.6, 57.0, .02, 'enyjd')
        if not b.lod: [w.box(a + .15, a + 2.85, 50.6 + .4 * k, 50.68 + .4 * k, .02, .1, 'enyjs', sides=False) for k in range(17)]; [w.box(a + .15 + .45 * k - .05, a + .15 + .45 * k + .05, 50.6, 57.0, .02, .11, 'enyjs', bottom=False) for k in range(7)]
    [w.box(a, a + .22, low, R, 0, .5, B) for a in (6.95, 9.98, 13.1)] if not b.lod else None
    v = b.side(*q, 'w'); L = v.L; N = 8; bw = L / N; Y = (50.55, 53.95)
    if b.lod: F(v, B, low, R); [v.face(k * bw + .5, (k + 1) * bw - .5, y, y + 2.6, .02, 'enyjd') for k in range(N) for y in Y]
    else:
        wall3(v, 0, L, low, R, [Hole((k + .5) * bw, y, bw - .8, 2.7, 0, 1.3, None, 'enyjd', back='enyjd') for k in range(N) for y in Y], B)
        for k in range(N): [v.box(k * bw + .4, (k + 1) * bw - .4, Y[1] + e, Y[1] + e + .05, -.08, -.03, 'enygr', bottom=False, sides=False) for e in (.35, .65, .95)]
    for d in 'es': F(b.side(*q, d), B, low, R)
    o = .55; P = rect(q[0] - o, q[1] - o, q[2] + o, q[3] + o); b.top(P, R + .25, 'roofwhite'); b.lod or b.top(P, R, B, down=True); [s.face(0, s.L, R, R + .27, 0, 'enyjw') for s in b.walls(P)]; units(b, [(508., z, 2.6, 1.2, 58.4) for z in (185.5, 194., 208.5, 218., 231.)], R + .25, 'enrtub')
# ---------------------------------------------------------------- 860 East (way/508561138), 36YPDxrLuyg 17 to 20 s, DvCjMCfwuxw 1752 to 1754 s. South and east walls: not seen.
en('ymp', '#a39e94', .92, 'plaster', 3., grime=.25); en('yms', '#33434c', .75, 'wood', 1.6, grime=.2); en('ymr', '#47443f', .92, 'slate', 1.8, grime=.3); en('ymt', '#3a3733', .8); en('ymd', '#1f2325', .8)
def flats860(b):
    b.m = W = 'enymp'; S, D = 'enyms', 'enymd'; b.small = .35; low, g, E, ri = 41.7, 44.3, 51.0, 52.5; A, C = (303.4, 180.6, 335.0, 203.6), (305.9, 191.4, 320.2, 230.0); Y = (44.75, 46.95, 49.2)
    def strip(w, u, wd=1.75):
        w.face(u - wd / 2, u + wd / 2, low, E, .03 if b.lod else .05, S)
        if b.lod: w.face(u - .55, u + .55, 46.7, 50.6, .05, 'dark', G1(1.1, 1.9, 1, 2, WH, lit=.5), 1, 2); return
        w.edge([(u - wd / 2, low), (u + wd / 2, low), (u + wd / 2, E), (u - wd / 2, E)], 0, .05, S); win_(w, [(u, y, 1.25, 1.25, 2, 1) for y in Y], .06, .55); [w.box(u - .68, u + .68, y - .08, y, .05, .1, 'enwhfr', bottom=False) for y in Y]
    w = b.side(*A, 'w'); w.face(0, w.L, low, E, 0, W); [strip(w, u) for u in (4.7, 8.0)]; b.lod or w.box(1.35, 1.5, low, E, 0, .08, D, bottom=False)
    s = b.side(*C, 'w'); F(s, W, low, E); [strip(s, u) for u in (13.3, 17.6, 22., 26.4, 30.8, 35.2)]
    # street side: white piers, slate boards with windows, sunk balconies with dark rails; u from the east
    n = b.side(*A, 'n'); L = n.L; k5 = [L - 1.3 - 6.1 * k for k in range(5)]; bal = [(u - 4.95, u - 2.05) for u in k5]
    if b.lod: F(n, W, low, E); [n.face(a, c, 46.4, 50.9, .02, D) for a, c in bal]
    else:
        wall3(n, 0, L, low, E, [Hole((a + c) / 2, y - .35, c - a, 2.0, 0, 1.2, None, D, back='enymd') for a, c in bal for y in Y], W)
        for a, c in bal:
            for y in Y: [n.box(a, c, y - .35 + e, y - .3 + e, -.02, .04, 'enyjw', bottom=False, sides=False) for e in (0, .9)]; [n.box(a + (c - a) * j / 8 - .015, a + (c - a) * j / 8 + .015, y - .35, y + .55, 0, .03, 'enyjw', bottom=False, sides=False) for j in range(9)]; n.face(a + .5, a + 1.9, y - .2, y + 1.4, -1.17, 'dark', G1(1.4, 1.6, 2, 1, WH, lit=.55), 1, 1)
    [strip(n, u - 1.05, 1.7) for u in k5]
    F(b.side(*A, 'e'), W, low, E); F(b.side(*A, 's'), W, low, E); [F(b.side(*C, d), W, low, E) for d in 'es']
    # low hipped rim, flat in the middle
    for q in (A, C): o = .75; R0 = rect(q[0] - o, q[1] - o, q[2] + o, q[3] + o); R1 = rect(q[0] + 2.4, q[1] + 2.4, q[2] - 2.4, q[3] - 2.4); b.frustum(R0, E + .12, R1, ri, 'enymr'); b.top(R1, ri, 'roof'); b.lod or b.top(R0, E - .02, 'enymt', down=True); [x.face(0, x.L, E - .02, E + .14, 0, 'enymt') for x in b.walls(R0)]
# ---------------------------------------------------------------- Medical Ventures, 850 East (way/508561111, the front part), 36YPDxrLuyg 17 to 17.6 s. All but the street side: not seen.
rc('ynb', '#4c3833', '#43312c', .2, .2); en('ynf', '#a9a59b', .7); en('ynl', '#c2beb4', .6); en('yng', '#8d8880', .9, 'plaster', 3., grime=.25)
def medical(b):
    b.m = B = 'enynb'; b.small = .3; q = (261.8, 178.2, 277.2, 198.6); q2 = (261.8, 198.6, 273.6, 212.6); low, g, E = 40.3, 42.7, 45.75; w = b.side(*q, 'n'); L = w.L; F(w, B, low, 44.78); w.face(0, L, 44.78, E, 0, 'enyng')     # u from the east
    win_(w, [(1.75 + 1.45 * k, 44.9, 1.3, .6, 1, 1) for k in range(4)], .02, .5)
    if not b.lod: w.box(0, L, 44.74, 44.82, 0, .04, 'enyng'); ftext(w, 'Medical Ventures', 2.25, 44.2, .42, .02, 'enynl', 'Palatino Linotype', 'bold', .05); ftext(w, '850 East 300 South', 2.3, 43.78, .29, .02, 'enynl', 'Palatino Linotype', 'bold', .05)
    [F(b.side(*q, d), B, low, E) for d in 'esw']; [F(b.side(*q2, d), B, low, E - .1) for d in 'esw']
    for p, o, y in ((q, .9, E), (q2, .3, E - .3)): P = rect(p[0] - o, p[1] - (o if p is q else 0), p[2] + o, p[3] + o * .3); b.top(P, y + .35, 'roofwhite'); b.lod or b.top(P, y, 'enynf', down=True); [x.face(0, x.L, y, y + .36, 0, 'enynf') for x in b.walls(P)]
    rtu(b, [(265.2, 191.8, 1.1, 1.1, 46.9), (268., 193., 1., 1.4, 46.8), (267., 183., 1.2, 1., 46.7)], E + .35)
# ---------------------------------------------------------------- brick flats at 770 East (way/509349910), DvCjMCfwuxw 1731 to 1735 s: north and west sides seen well, the court and the south side not.
rc('yqb', '#694c40', '#604438', .2, .18); en('yqr', '#4d423b', .92, 'slate', 1.8, grime=.3); en('yqf', '#8f8a7e', .92, 'concrete', 3., grime=.35); en('yqw', '#c4c1b8', .6)
def flats770(b):
    b.m = B = 'enyqb'; W, FT, RF = 'enyqw', 'enyqf', 'enyqr'; b.small = .35; low, yf, E, K = 35.2, 38.65, 44.0, 46.0; x0, z0, x1, z1, xi, za, zb = 110.9, 177.5, 128.3, 215.0, 119.9, 187.6, 204.8; Y = (39.45, 42.05)
    def side(w, U, bal, A):
        """U: (u, kind) with kind 1 sash, 2 pair, 3 wide, 0 door axis; bal: fire balconies; A: basement windows."""
        F(w, FT, low, yf); w.face(0, w.L, yf, E, 0, B); kd = {1: (.85, 1.5, 1, 2), 2: (1.25, 1.3, 2, 2), 3: (1.95, 1.5, 3, 2), 4: (.62, 1.2, 1, 2)}; Lw = [(u, y + (.2 if k in (2, 4) else 0), *kd[k]) for u, k in U if k for y in Y]
        lays(w, Lw, .02, None, None if b.lod else FT); b.lod or win_(w, [(u, 37.75, 1.15, .7, 2, 1) for u in A])
        for u, k in U:
            if not k and not b.lod: w.box(u - .85, u + .85, 38.4, 38.55, 0, 1.2, FT); door(w, u, 38.6, 1, .95, 2.1, .02, WF_); w.face(u - .6, u + .6, 41.6, 43.0, .02, 'dark', G1(1.2, 1.4, 2, 3, WH, lit=.6), 1, 1); w.box(u - .95, u + .95, 41.0, 41.12, 0, 1.1, W, always=True)
        if b.lod: return
        for u in bal:           # white iron balcony at the upper window with its ladder
            w.box(u - .75, u + .75, 41.9, 41.96, 0, .85, W); [w.box(u - .75, u + .75, y, y + .04, .82, .86, W, sides=False) for y in (42.35, 42.8)]; [b.bar(w.p(u + e, 41.95, .84), w.p(u + e, 42.82, .84), .015, W, 3) for e in (-.73, -.37, 0, .37, .73)]; [w.box(u + s * .74 - .02, u + s * .74 + .02, 42.78, 42.82, 0, .85, W) for s in (-1, 1)]
            [b.bar(w.p(u + 1.0 + e, 39.6, .45), w.p(u + 1.0 + e, 43.0, .45), .02, W, 3) for e in (0, .4)]; [b.bar(w.p(u + 1.0, 39.8 + .4 * j, .45), w.p(u + 1.4, 39.8 + .4 * j, .45), .015, W, 3) for j in range(8)]
        for u in (.12, w.L - .12): w.box(u - .05, u + .05, low, E, 0, .1, W, bottom=False)
    side(b.side(x0, z0, x1, z1, 'n'), [(1.9, 1), (4.1, 2), (6.7, 3), (9.5, 4), (11.2, 1), (13., 4), (15.2, 3)], (1.9,), (3., 6.7, 11.4, 15.0))
    side(b.side(x0, z0, x1, z1, 'w'), [(2.6, 1), (6.3, 2), (9.2, 3), (12.9, 0), (16.4, 3), (19.3, 2), (22.2, 2), (25., 3), (28.6, 0), (32., 3), (34.8, 1)], (2.6, 34.8), (3., 9., 16.5, 25., 32.))
    for w in (b.side(x0, z0, x1, z1, 's'), b.side(x0, z0, x1, za, 'e'), b.side(x0, z0, x1, za, 's'), b.side(xi - 1., za, xi, zb, 'e'), b.side(x0, zb, x1, z1, 'n'), b.side(x0, zb, x1, z1, 'e')): F(w, B, low, E)
    o = .5; cx = (x0 + xi) / 2
    # three hipped roofs that meet: the long one and the two arms
    a = lambda q, h, ax: roof_(b, *q, E + .05, K, ax, h, RF, 0.)
    R = rect(x0 - o, z0 - o, xi + o, z1 + o); h = (xi - x0) / 2 + o; c0, c1 = (cx, z0 - o + h), (cx, z1 + o - h); P = [(x0 - o, z0 - o), (xi + o, z0 - o), (xi + o, z1 + o), (x0 - o, z1 + o)]; p = lambda q, y: (q[0], y, q[1])
    skin(b, [p(P[0], E), p(P[3], E), p(c1, K), p(c0, K)], RF, (-1, 1, 0)); skin(b, [p(P[1], E), p(P[2], E), p(c1, K), p(c0, K)], RF, (1, 1, 0)); b.tri([p(P[0], E), p(P[1], E), p(c0, K)], (0, 1, -1), RF); b.tri([p(P[3], E), p(P[2], E), p(c1, K)], (0, 1, 1), RF)
    for a0, a1 in ((z0 - o, za + o), (zb - o, z1 + o)): zc = (a0 + a1) / 2; hh = (a1 - a0) / 2; e = x1 + o; skin(b, [(cx, E, a0), (e, E, a0), (e - hh, K, zc), (cx, K, zc)], RF, (0, 1, -1)); skin(b, [(cx, E, a1), (e, E, a1), (e - hh, K, zc), (cx, K, zc)], RF, (0, 1, 1)); b.tri([(e, E, a0), (e, E, a1), (e - hh, K, zc)], (1, 1, 0), RF)
    for q, ds in (((x0 - o, z0 - o, x1 + o, z1 + o), 'nw'), ((x0 - o, z0 - o, x1 + o, za + o), 'e'), ((x0 - o, zb - o, x1 + o, z1 + o), 'es')):
        for d in ds: w = b.side(*q, d); w.box(0, w.L, E - .14, E + .03, -o, 0, W, bottom=True, always=not b.lod)
# ---------------------------------------------------------------- 740 East (way/509349928), DvCjMCfwuxw 1724 to 1727 s, half behind trees. South and east walls: not seen.
rc('ytb', '#634538', '#593d31', .25, .2); rc('ytd', '#4c322d', '#432b27', .25, .2); en('ytf', '#99907d', .92, 'concrete', 3., grime=.35)
def flats740(b):
    b.m = B = 'enytb'; D, FT, W = 'enytd', 'enytf', 'enyqw'; b.small = .35; q = (17.8, 175.4, 31.2, 213.0); low, g, R, T = 32.6, 35.1, 46.6, 47.5; Y = (38.0, 41.0, 44.0); v = b.side(*q, 'w'); L = v.L; F(v, B, low, T); v.box(0, L, 35.2, 35.45, 0, .06, FT, always=True); C = [2.6, 5.9, 9.0, 12.9, 16.3, 19.8, 23.2, 26.8, 30.1, 34.2]
    if b.lod: far_(v, 1., L - 1., 38.0, 47.0, 10, 3)
    else: lays(v, [(u, y, 1.5 if k % 2 == 0 else .8, 1.45, 2 if k % 2 == 0 else 1, 2) for k, u in enumerate(C) for y in Y], .02, None, W); win_(v, [(u, 35.75, 1.7 if k % 2 == 0 else .8, .95, 2 if k % 2 == 0 else 1, 1) for k, u in enumerate(C)])
    n = b.side(*q, 'n'); L = n.L; m = L / 2; hs = [op(m + s * u, y, 1.25, 1.55, D, 2, (.5,), WF_, .12, .06, lit=.5, blinds=.35) for s in (-1, 1) for u in (2.7, 5.0) for y in Y] + [op(m, y + .3, 1.2, 1.6, D, 2, (.5,), WF_, .12, .06, lit=.5) for y in Y[1:]] + [op(m, 36.0, 1.7, 2.6, D, 3, (.78,), WF_, .2, .07, lit=.6)]; wall3(n, 0, L, low, T, hs, D); n.box(0, L, 37.5, 37.75, 0, .08, FT, always=True); b.lod or n.box(m - 1.3, m + 1.3, low, 35.95, 0, 1.3, FT)
    for d in 'es': F(b.side(*q, d), B, low, T)
    b.top(rect(*q), R, 'roofwhite'); b.parapet(rect(*q), R, T - R, .3, B); cope(b, rect(*q), T, FT, .04, .08)
# ---------------------------------------------------------------- 537 and 545 East (ways 595952048, 595952090), DvCjMCfwuxw 1654 to 1656 s: a low brown box and behind it two storeys under a cream metal eave. North and east walls: not seen.
rc('yub', '#54443c', '#4b3c35', .25, .2); en('yue', '#b3aa93', .6, 'metal', 3., grime=.2); en('yup', '#8c8172', .85); en('yud', '#2b2522', .8)
def offices545(b):
    b.m = B = 'enyub'; E_ = 'enyue'; b.small = .35; q = (-465.1, 106.7, -450.8, 127.8); low, g, T = 21.8, 24.15, 27.75; w = b.side(*q, 's'); wall3(w, 0, w.L, low, T, [Hole(2.6, g, 3.4, 2.35, 0, .5, None, B, back='enyud'), op(6.6, g + .05, 1.1, 2.3, B, 1, (), ZF, .2, .06, lit=.4), op(9.6, g + 1.0, 2.0, 1.3, B, 2, (), ZF, .12, .06, lit=.45)], B); [F(b.side(*q, d), B, low, T) for d in 'nwe']; b.top(rect(*q), 27.45, 'roof'); cope(b, rect(*q), T, 'enyud', .04, .1); units(b, [(-460.5, 114.5, 1.6, 1.4, 28.5)], 27.45)
    P = [(-447.4, 97.6), (-438., 97.6), (-438., 100.4), (-432.4, 100.4), (-432.4, 127.4), (-447.4, 127.4)]; T, ye = 32.6, 31.45; [F(w, B, low, ye) for w in b.walls(P)]; w = b.side(-447.4, 97.6, -432.4, 127.4, 'w'); N = 9
    w.face(1.2, 28.6, 28.6, ye, .02, 'enyup'); [w.face(1.2 + 3.04 * k + .18, 1.2 + 3.04 * k + 1.02, 28.9, 31.2, .04, 'dark', G1(.84, 2.3, 1, 1, BK, lit=.35), 1, 1) for k in range(N)]
    if not b.lod: [w.box(1.2 + 3.04 * k - .06, 1.2 + 3.04 * k + .06, 28.6, ye, .02, .12, 'enyud') for k in range(N + 1)]
    s = b.side(-447.4, 97.6, -432.4, 127.4, 's'); s.face(1.0, s.L - 1., 30.3, ye - .05, .02, 'dark', G1(1.6, 1.1, 1, 1, BK, lit=.4), 8, 1)
    P2 = grow(cw(P), .7); [x.face(0, x.L, ye, T, 0, E_) for x in b.walls(P2)]; b.top(P2, T, 'roofwhite'); b.lod or b.top(P2, ye, E_, down=True); units(b, [(-441.5, 101.5, 2., 2., 33.7)], T)
# ---------------------------------------------------------------- 555 East (way/595951100), DvCjMCfwuxw 1658 to 1660.5 s: the street side. The other sides: not seen, plain with the same piers.
en('yvf', '#674d3e', .92, 'concrete', 3., grime=.25); en('yvp', '#7d6a55', .92, 'plaster', 3., grime=.2); en('yvs', '#887968', .92, 'concrete', 3., grime=.25); en('yvd', '#1d1a18', .9)
def office555(b):
    b.m = FR = 'enyvf'; P_, S = 'enyvp', 'enyvs'; b.small = .4; q = (-422.1, 98.1, -390., 128.0); low, g, y1, T, R = 22.6, 25.1, 28.3, 36.35, 35.8; n = 6
    for d in 'swne':
        w = b.side(*q, d); L = w.L; bw = L / n; w.face(0, L, y1, T, 0, P_); w.box(0, L, T - 1.05, T, 0, .28, FR, always=True); w.box(0, L, 31.7, 32.5, 0, .1, S); w.box(0, L, y1 - .1, y1 + .55, 0, .28, FR if d != 's' else S, always=True)
        for k in range(n + 1 if d == 's' or not b.lod else 0): u = min(max(k * bw, .3), L - .3); w.box(u - .3, u + .3, low, T - 1., -.3, .27, FR, bottom=False, always=d == 's')
        if d == 's' and b.lod: [w.face(.3, L - .3, y, y + 2.65, .03, 'dark', G1(2.4, 2.65, 1, 1, 'enyvp' if 0 else BK, fw=.3, lit=.35), 2 * n, 1) for y in (29.0, 32.6)]
        elif d == 's':
            for k in range(n):
                for y in (29.0, 32.6): [w.face(k * bw + a, k * bw + a + .95, y, y + 2.65, .03, 'dark', G1(.95, 2.65, 1, 1, BK, lit=.35), 1, 1) for a in (.4, bw - 1.35)]
    b.top(rect(q[0] + .3, q[1] + .3, q[2] - .3, q[3] - .3), y1 - .1, S, down=True)
    c = (q[0] + 7., q[1] + .4, q[2] - 7., q[3] - 5.); [F(b.side(*c, d), 'enyvd', low, y1) for d in 'nesw']; b.top(rect(*q), R, 'roofwhite'); b.lod or b.parapet(rect(*q), R, T - R, .3, P_); units(b, [(-400., 111.5, 5., 1.2, 36.6), (-402., 116.5, 1.4, 1.4, 37.)], R)
# ---------------------------------------------------------------- 569 East (way/595951233), DvCjMCfwuxw 1661 to 1662.5 s: the porches at the south-west corner; the eastern half is behind trees and carries the same porch on. North and east walls: not seen.
rc('yxb', '#5f463b', '#563e34', .25, .2); en('yxw', '#b9b5ab', .7, grime=.2); en('yxs', '#5d4038', .9, 'stone', 2., course=.3, block=.5, joint=.02, js=.7); en('yxr', '#4e4640', .92, 'slate', 1.8)
def flats569(b):
    b.m = B = 'enyxb'; W = 'enyxw'; b.small = .35; q = (-382.4, 111.2, -371.4, 127.2); low, g, T, R = 24.2, 26.5, 38.9, 38.3; [F(b.side(*q, d), B, low, T) for d in 'nesw']; w = b.side(*q, 'w'); v = b.side(*q, 's'); Y = (27.6, 30.6, 33.6, 36.0)
    if b.lod: far_(w, .8, 15.2, 30.6, 39.6, 4, 3)
    else: lays(w, [(u, y, .9, 1.5, 1, 2) for u in (2.4, 6.2, 10., 13.8) for y in Y], .02, None, W)
    z1 = 130.4; F3 = (27.1, 30.05, 33.0, 35.95)
    for k, y in enumerate(F3):
        b.box(-376.9, y - .3, (127.2 + z1) / 2, 11.0, .3, z1 - 127.2, W, W, bottom=True) if k else b.box(-376.9, low, (127.2 + z1) / 2, 11., y - low, z1 - 127.2, 'enyxs', W)
        if k == 3: continue
        yt = F3[k + 1] - .3 if k < 3 else 0
        for x in (-382.05, -376.9, -371.75):
            if b.lod: b.bar((x, y, z1 - .35), (x, yt, z1 - .35), .22, W, 4); continue
            b.box(x, y, z1 - .35, .5, .9, .5, W if k else 'enyxs', W); b.box(x, y + .9, z1 - .35, .36, yt - y - .9, .36, W); b.box(x, yt - .16, z1 - .35, .5, .16, .5, W, bottom=True)
        if not b.lod: s = b.side(-382.4, 127.2, -371.4, z1, 's'); [s.box(.6, s.L - .6, y + e, y + e + .06, -.38, -.32, W if k == 0 else 'enygr', bottom=False, sides=False) for e in (.25, .8)]; [s.box(.6 + .33 * j, .63 + .33 * j, y + .25, y + .8, -.37, -.33, W if k == 0 else 'enygr', bottom=False, sides=False) for j in range(30)]
        win_(v, [(u, y + .9 if k2 else y + .1, 1.0, 1.35 if k2 else 2.05, 1, 2) for u, k2 in ((1.6, 1), (3.9, 0), (7.1, 0), (9.4, 1))])
    # the last porch has its own low gabled roof under the cornice
    ye = 35.95; s = b.side(-382.7, 127.2, -371.1, z1 + .3, 's'); s.box(0, s.L, ye - .02, ye + .3, -.4, 0, W, always=True); roof_(b, -382.7, 127.2, -371.1, z1 + .3, ye + .3, ye + 1.5, 'z', -376.9, 'enyxr', .1); s.poly([(0, ye + .3), (s.L, ye + .3), (s.L / 2, ye + 1.4)], -.05, W)
    P = rect(*q); b.top(P, R, 'roof'); b.lod or b.parapet(P, R, T - R, .3, B); [x.box(-.2, x.L + .2, T - .3, T, 0, .25, W, always=True) for x in b.walls(P)]
# ---------------------------------------------------------------- 805 East (way/508561194), 36YPDxrLuyg 4 to 10.6 s. North and east walls: not seen. And 807 East (way/508561215), 10.6 to 11.5 s.
en('yzy', '#7a6b48', .9, 'none', 3., course=.075, block=.22, joint=.01, js=.4, var=.15, alt=lin('#716240'), grime=.25); en('yzw', '#c4c0b5', .65, grime=.15); en('yzr', '#3b3531', .92, 'slate', 1.8, grime=.25); en('yzo', '#745447', .9, 'stone', 2., course=.38, block=.6, joint=.03, js=.8, var=.4, alt=lin('#644a3f')); rc('yzb', '#4a322d', '#422c28', .2, .15); en('yzd', '#3a302b', .8); en('yzg', '#7c8184', .6, 'metal', 1.)
def hip_(b, q, y, k, m, ridge=None, o=.6, trim='enyzw', f=.16):
    """Hipped roof over a rectangle with its eaves out by o; its ridge along the longer side."""
    x0, z0, x1, z1 = q[0] - o, q[1] - o, q[2] + o, q[3] + o; h = min(x1 - x0, z1 - z0) / 2 - .02
    T_ = ridge or ((x0 + h, z0 + h, x1 - h, z1 - h)); b.frustum(rect(x0, z0, x1, z1), y, rect(*T_), k, m, m); b.lod or b.top(rect(x0, z0, x1, z1), y - f, trim, down=True); [w.face(0, w.L, y - f, y + .01, 0, trim) for w in b.walls(rect(x0, z0, x1, z1))]
def cols(b, x, z, y0, y1, r, m, n=9):
    if b.lod: b.bar((x, y0, z), (x, y1, z), r * 1.1, m, 4); return
    b.lathe(x, z, [(r * 1.35, y0), (r * 1.35, y0 + .1), (r, y0 + .16), (r * .86, y1 - .2), (r * 1.3, y1 - .1), (r * 1.3, y1)], m, n)
def balu(b, a, c, y, h, m, step=.2):
    """White wooden balustrade between two points."""
    if b.lod: return
    d = math.dist(a, c); n = max(1, int(d / step)); b.bar((a[0], y + h, a[1]), (c[0], y + h, c[1]), .05, m, 4); b.bar((a[0], y + .12, a[1]), (c[0], y + .12, c[1]), .04, m, 4); [b.bar((a[0] + (c[0] - a[0]) * k / n, y + .12, a[1] + (c[1] - a[1]) * k / n), (a[0] + (c[0] - a[0]) * k / n, y + h, a[1] + (c[1] - a[1]) * k / n), .025, m, 3) for k in range(1, n)]
def house805(b):
    b.m = Y_ = 'enyzy'; W, RF, O_ = 'enyzw', 'enyzr', 'enyzo'; b.small = .35; low, g, E, K = 37.6, 40.2, 47.6, 51.0; q = (175.0, 109.8, 185.4, 123.9); [F(b.side(*q, d), Y_, low, E) for d in 'nesw']; hip_(b, q, E, K, RF, None, 1.0, W, .2)
    s, w = b.side(*q, 's'), b.side(*q, 'w'); fl = 41.5
    lays(s, [(2.1, 45.0, .85, 1.65, 1, 2), (3.1, 45.0, .85, 1.65, 1, 2), (7.3, 45.0, .85, 1.65, 1, 2), (8.3, 45.0, .85, 1.65, 1, 2), (2.6, 42.1, 1.9, 1.8, 1, 1), (8.9, 42.1, 1.0, 1.8, 1, 2)], .02, None, None if b.lod else W); s.face(5.8, 7.0, fl, 43.8, .03, 'dark', G1(1.2, 2.3, 1, 1, WH, lit=.4), 1, 1); b.lod or door(s, 6.4, fl, 1, 1.0, 2.1, .04, 'enyzd')
    lays(w, [(2.4, 45.0, .8, 1.5, 1, 2), (6.4, 45.0, .8, 1.5, 1, 2), (11.4, 45.0, .8, 1.5, 1, 2), (2.8, 42.1, .8, 1.6, 1, 2), (11.6, 42.1, .8, 1.6, 1, 2)], .02, None, None if b.lod else W)
    bx = (173.9, 114.6, 175.0, 119.4); [F(b.side(*bx, d), Y_, low, 44.2) for d in 'nsw']; b.top(rect(*bx), 44.2, RF); lays(b.side(*bx, 'w'), [(u, 42.1, .8, 1.6, 1, 2) for u in (1., 2.4, 3.8)], .02, None, None if b.lod else W)
    # porch over the whole front: orange stone, three columns on each pier, white rail
    z1 = 126.6; p = (174.2, 123.9, 185.9, z1); [F(b.side(*p, d), O_, low, fl) for d in 'ews']; b.top(rect(*p), fl, 'enwedk'); [F(b.side(p[0] - .3, 123.9, p[2] + .3, z1 + .35, d), W, 44.1, 44.65) for d in 'ews']; P = rect(p[0] - .7, 123.9, p[2] + .7, z1 + .75); b.top(P, 44.85, RF); b.top(P, 44.63, W, down=True); [x.face(0, x.L, 44.63, 44.87, 0, W) for x in b.walls(P)]; b.lod or b.top(rect(p[0] - .3, 123.9, p[2] + .3, z1 + .35), 44.1, W, down=True)
    X = (174.75, 178.9, 181.2, 185.35)
    for x in X:
        b.box(x, low, z1 - .5, 1.05, 42.35 - low, 1.0, O_, W)
        for dx, dz in (((-.27, .2), (.27, .2), (-.27 if x < 180 else .27, -.24)) if not b.lod else ((0, 0),)): cols(b, x + dx, z1 - .5 + dz, 42.35, 44.1, .14, W, 8)
    [balu(b, (a + .55, z1 - .45), (c - .55, z1 - .45), fl, .85, W) for a, c in ((X[0], X[1]), (X[2], X[3]))]; b.lod or [b.box(180.05, low, z1 + .3 + .35 * k, 1.3, fl - .2 - .2 * k - low, .35, 'enyqf', 'enyqf') for k in range(1, 5)]
    # dormer on the south slope, tall yellow chimney on the west side
    d = (178.6, 121.2, 182.0, 122.9); v = b.side(*d, 's'); [F(b.side(*d, e), RF, 48.2, 49.6) for e in 'ews']; lays(v, [(u, 48.75, .8, .65, 1, 1) for u in (.75, 1.7, 2.65)], .02); hip_(b, d, 49.6, 50.6, RF, (180.0, 120.5, 180.6, 121.2), .35, W, .1); b.box(175.6, 44., 117., .75, 9.0, .95, Y_, 'enyzd'); b.lod or b.box(175.6, 52.8, 117., .95, .25, 1.15, 'enyzd', 'enyzd')
def house807(b):
    b.m = B = 'enyzb'; W, RF = 'enyzw', 'enyzr'; b.small = .3; low, g, E, K = 38.0, 40.45, 43.75, 45.6; q = (189.0, 115.0, 197.4, 126.9); [F(b.side(*q, d), B, low, E) for d in 'nesw']; hip_(b, q, E, K, RF, None, .6, 'enyzd', .16); s, w = b.side(*q, 's'), b.side(*q, 'w')
    s.box(5.0, 8.1, low, E, 0, .9, B, always=True); lays(s, [(2.0, 41.7, 1.5, 1.45, 2, 1)], .02, None, None if b.lod else W); lays(s, [(6.5, 41.6, 2.4, 1.6, 1, 1)], .92, None, None if b.lod else W); lays(w, [(8.6, 41.7, 1.3, 1.3, 2, 1), (3., 41.7, .9, 1.2, 1, 2)], .02, None, None if b.lod else W); s.face(3.6, 4.5, 41.1, 43.2, .03, 'enyzd')
    # door steps with white iron rails under a white metal awning
    b.quad([s.p(3.0, 43.15, 1.7), s.p(5.2, 43.15, 1.7), s.p(5.2, 43.6, .02), s.p(3.0, 43.6, .02)], (0, 1, .3), W)
    if not b.lod: s.quad([(3.0, 43.13, 1.7), (5.2, 43.13, 1.7), (5.2, 43.58, .02), (3.0, 43.58, .02)], (0, -1, 0), W); s.box(3.0, 5.2, 42.98, 43.15, 1.66, 1.7, W); s.box(3.2, 5.0, low, 41.05, 0, 1.5, 'enyqf', 'enyqf'); [s.box(3.2, 5.0, low, 41.05 - .2 * k, 1.5 + .3 * (k - 1), 1.5 + .3 * k, 'enyqf', 'enyqf') for k in (1, 2)]; [b.bar(s.p(u, 41.0, 1.45), s.p(u, 43.1, 1.6), .03, W, 3) for u in (3.25, 4.95)]; [(b.bar(s.p(u, 41.9, .1), s.p(u, 41.9, 1.45), .025, W, 3), b.bar(s.p(u, 41.9, 1.45), s.p(u, 41.3, 2.2), .025, W, 3)) for u in (3.25, 4.95)]
    b.box(190.1, 43.3, 118.8, .9, 2.9, 1.2, B, 'enyzd'); q = (187.3, 114.8, 189.0, 121.6); [F(b.side(*q, d), 'enyzg', low, 43.1) for d in 'nsw']; b.top(rect(*q), 43.1, 'roofwhite')
# ---------------------------------------------------------------- the brick shop with the green mansard, 827 East (way/508561224), 36YPDxrLuyg 13.5 to 15.5 s. North and east walls: not seen. No sign could be read, the boarded window is as seen.
rc('ymb', '#674a3d', '#5c4135', .25, .22); en('ymg', '#39493f', .92, 'slate', 1.4, grime=.3); en('ymk', '#2b2826', .8); en('ymo', '#5d5540', .85); en('ymn', '#a58d80', .75); en('ymw', '#b9b3a8', .7)
def mansard827(b):
    b.m = B = 'enymb'; G_, K_, W = 'enymg', 'enymk', 'enymw'; b.small = .3; q = (241.4, 115.0, 252.2, 130.0); low, g, yb, T = 39.4, 41.85, 46.7, 48.7; [F(b.side(*q, d), B, low, yb) for d in 'new']; s = b.side(*q, 's'); L = s.L; i = .75
    hs = [op(2.75, 42.5, 3.3, 2.2, 'enymk', 1, (), KF, .15, .08, lit=.35), op(6.05, 42.0, 1.35, 2.5, 'enymn', 2, (.33, .66), WF_, .1, .06, lit=.5), op(10.0, 42.0, 1.1, 2.5, 'enymn', 2, (.33, .66), WF_, .1, .06, lit=.5)]; wall3(s, 0, L, low, 45.1, hs, W); s.face(0, L, 45.1, yb, 0, B); s.face(6.95, 9.3, 42.0, 44.6, .02, 'enymo')
    s.box(-.1, L + .1, 45.1, 45.5, 0, 1.0, K_, 'roof', always=True); b.lod or (s.box(.2, L - .2, 44.75, 45.1, 0, .3, K_), [s.box(.75 + 1.1 * k, .81 + 1.1 * k, 42.5, 44.7, -.12, .02, K_) for k in (1, 2)], s.box(.9, 4.6, low, 42.45, 0, .06, W))
    A, C = rect(q[0] - .15, q[1] - .15, q[2] + .15, q[3] + .15), rect(q[0] + i, q[1] + i, q[2] - i, q[3] - i); b.frustum(A, yb, C, T, G_); b.top(C, T, 'roof'); [w.box(0, w.L, yb - .18, yb + .04, -.1, .06, W, always=True) for w in b.walls(A)]
    for u in (2.0, 5.5, 8.9):       # tall windows that cut through the eaves
        s.box(u - .72, u + .72, 45.75, 48.45, -.6, .22, W, G_, always=True); lays(s, [(u, 45.95, 1.0, 2.2, 2, 2)], .24)
    w = b.side(q[0], 104.0, q[2], 115.0, 'w'); [F(b.side(241., 103.4, 251.6, 115., d), B, low, 45.7) for d in 'new']; b.top(rect(241., 103.4, 251.6, 115.), 45.7, 'roofwhite'); b.lod or b.lathe(246., 124., [(.12, T), (.12, T + .9)], 'enrtub', 7)
# ---------------------------------------------------------------- 826 East (way/508561104), 36YPDxrLuyg 11.5 to 14.5 s. South and east walls: not seen.
rc('yhb', '#4b3632', '#43302c', .25, .3); en('yht', '#8b8676', .8, 'wood', 2., grime=.2); en('yhr', '#4c423b', .92, 'slate', 1.8, grime=.25); en('yhc', '#a39d8f', .7); en('yhd', '#1f1b1a', .8)
def house826(b):
    b.m = B = 'enyhb'; T_, RF, W = 'enyht', 'enyhr', 'enyhc'; b.small = .35; low, g, E, K = 38.6, 41.15, 47.7, 50.6; q = (237.4, 180.9, 246.1, 194.4); [F(b.side(*q, d), B, low, E) for d in 'nesw']; hip_(b, q, E, K, RF, (241.6, 185.4, 241.9, 190.4), .6, W, .18); xm = 241.75; p = (237.4, 177.4, 246.1, 180.9)
    # two-storey brick porch under a low boarded gable
    n = b.side(*p, 'n'); L = n.L; [n.box(a, a + .95, low, E - .55, -.95, 0, B, always=True) for a in (0, L - .95)]; roof_(b, p[0], p[1] - .5, p[2], 184.0, E, 49.65, 'z', xm, RF, .6); f = b.side(p[0], p[1] - .05, p[2], p[3], 'n'); f.box(-.1, L + .1, E - .6, E, -.9, .08, W, always=True); f.poly([(-.1, E), (L + .1, E), (L / 2, 49.55)], .0, T_)
    if not b.lod: [f.box(.5 + .62 * k, .55 + .62 * k, E, E + 1.8 * (1 - abs(.52 + .62 * k - L / 2) / (L / 2)), 0, .04, W, bottom=False) for k in range(13)]; [f.poly(ccw3([(L / 2 + s * (L / 2 + .65), E - .38), (L / 2 + s * (L / 2 + .65), E - .1), (L / 2, 49.72), (L / 2, 49.4)]), .48, W) for s in (-1, 1)]
    for d in 'we': v = b.side(*p, d); v.box(0, v.L, E - .6, E, -.3, .02, W, always=True)
    F(n, B, low, 41.9); [F(b.side(*p, d), B, low, 41.9) for d in 'we']; b.top(rect(*p), 41.9, 'enyqf'); b.box(xm, 44.3, 179.15, 8.6, .4, 3.4, W, 'enwedk', bottom=True)
    if not b.lod:
        for y in (42.0, 44.75):
            [n.box(.95, L - .95, y + e, y + e + .06, -.5, -.44, 'enyhd', sides=False) for e in (.3, .9)]; [n.box(.95 + .2 * j, .98 + .2 * j, y + .3, y + .9, -.49, -.45, 'enyhd', bottom=False, sides=False) for j in range(1, 34)]
            for d in 'we': v = b.side(*p, d); [v.box(.9, v.L, y + e, y + e + .06, -.5, -.44, 'enyhd', sides=False) for e in (.3, .9)]
    m = b.side(*q, 'n'); lays(m, [(2.2, 42.8, 1.9, 1.5, 2, 1), (2.2, 45.2, 1.6, 1.4, 2, 1), (6.6, 45.0, 1.0, 1.9, 1, 1), (6.4, 42.0, 1.0, 2.1, 1, 1)], .02, None, None if b.lod else W); w = b.side(*q, 'w'); lays(w, [(3., 42.8, 1., 1.5, 1, 2), (3., 45.4, 1., 1.4, 1, 2), (9.5, 42.8, 1., 1.5, 1, 2), (9.5, 45.4, 1., 1.4, 1, 2)], .02, None, None if b.lod else W); b.box(239.2, 47.6, 187.0, 1.0, 3.6, .8, B, 'enyzd'); b.lod or n.box(.12, .22, low, E - .6, 0, .08, W)
    q = (237.7, 194.4, 246.0, 199.2); [F(b.side(*q, d), B, low, 44.9) for d in 'esw']; b.top(rect(*q), 44.9, 'roof')
# ---------------------------------------------------------------- 867, 873 and 877 East (ways 508561155, 508561210, 508561185), 36YPDxrLuyg 20.5 to 24.5 s. North walls and the walls to the narrow yards behind: not seen.
rc('ykb', '#633f36', '#5a3830', .2, .18); en('ykw', '#bdb8ac', .7, grime=.2); en('ykr', '#31373a', .92, 'slate', 1.6, grime=.2); en('ykm', '#587a6e', .85, 'plaster', 3., grime=.2); en('ykg', '#a9a9a6', .85, 'wood', 1.8, grime=.2); en('yko', '#655639', .9, 'slate', 1.1, grime=.2); en('ykc', '#979083', .9, 'plaster', 3., grime=.25); en('ykq', '#39302b', .92, 'slate', 1.6, grime=.2); rc('ykh', '#543a31', '#4b332b', .2, .2)
def cottages867(b):
    W, RF = 'enykw', 'enykr'; b.small = .35; low, g = 43.4, 45.95
    # 867: two storeys of red brick, white bands, hipped roof with two tall chimneys
    b.m = B = 'enykb'; q = (338.4, 115.6, 346.2, 127.6); E = 52.5; [F(b.side(*q, d), B, low, E) for d in 'nesw']; hip_(b, q, E, 55.2, RF, (342.2, 119.6, 342.5, 123.6), .55, 'enyhd', .2); s, w = b.side(*q, 's'), b.side(*q, 'w'); p = (341.9, 127.6, 346.2, 129.6); [F(b.side(*p, d), B, low, E) for d in 'esw']; hip_(b, p, E, 54.2, RF, (344., 126.4, 344.1, 126.5), .5, 'enyhd', .2)
    v = b.side(*p, 's'); Lw = [(1.15, y, 1.0, 1.75, 1, 2) for y in (47.3, 50.3)] + [(3.15, y, 1.0, 1.75, 1, 2) for y in (47.3, 50.3)]; lays(v, Lw, .02, None if b.lod else W, None if b.lod else W, .35); lays(s, [(1.7, 50.3, 1.0, 1.75, 1, 2)], .02, None if b.lod else W, None if b.lod else W, .35); s.face(1.1, 2.3, 47.0, 49.6, .02, 'enyzd'); lays(w, [(u, y, .85, 1.6, 1, 2) for u in (3., 8.) for y in (47.4, 50.4)], .02, None if b.lod else W, None if b.lod else W, .3); lays(b.side(*p, 'e'), [(1., y, .9, 1.75, 1, 2) for y in (47.3, 50.3)], .02, None if b.lod else W)
    for r in (q, p): [b.side(*r, d).box(0, b.side(*r, d).L, y, y + .22, 0, .04, W, always=True) for d in ('esw' if r is p else 'ew') for y in (46.85, 49.85)]
    for x, z in ((339.7, 121.5), (344.6, 119.2)): b.box(x, 52.4, z, .9, 3.6, .7, 'enykh', 'enyzd'); b.lod or b.box(x, 55.6, z, 1.1, .2, .9, 'enykh')
    # two cottages of one plan: gable to the street, a lower gabled porch at each side
    for x0, m1, m2, rf, py, gn in ((349.7, 'enykm', 'enykg', RF, 45.95, 46.2), (360.6, 'enykc', 'enyko', 'enykq', 45.95, 46.3)):
        b.m = m1; q = (x0, 117.1, x0 + 9.2, 127.0); xm = x0 + 4.6; E, K = 50.4, 54.7; [F(b.side(*q, d), m1, low, E) for d in 'nesw']; s = b.side(*q, 's'); L = 9.2; roof_(b, q[0], q[1] - .3, q[2], q[3] + .4, E, K, 'z', xm, rf, .35); [y.poly([(0, E - .55), (L, E - .55), (L, E), (L / 2, K), (0, E)], .03, m2) for y in (s, b.side(*q, 'n'))]
        for sg in (-1, 1): b.lod or s.poly(ccw3([(L / 2 + sg * (L / 2 + .38), E - .55), (L / 2 + sg * (L / 2 + .38), E - .28), (L / 2, K + .06), (L / 2, K - .26)]), .42, W)
        lays(s, [(4.0, 51.6, .8, 1.35, 1, 2), (4.95, 51.6, .8, 1.35, 1, 2)], .05, None, None if b.lod else W); lays(s, [(4.5, 47.1, 1.35, 1.85, 1, 1)], .02, None, None if b.lod else W); s.face(1.1, 2.05, 46.6, 48.7, .02, 'enyzd'); s.face(7.1, 8.05, 46.6, 48.7, .02, 'enyzd'); lays(b.side(*q, 'w'), [(3., 47.4, .85, 1.5, 1, 2), (7.2, 47.4, .85, 1.5, 1, 2)], .02, None, None if b.lod else W)
        for u in (1.5, 7.7):
            a, c = u - 1.6, u + 1.6; s.box(a + .1, c - .1, low, 46.5, 0, 1.7, 'enyqf', 'enwedk'); s.box(a + .05, c - .05, 48.75, 49.1, 0, 1.7, W, bottom=True, always=True); s.poly([(a, 49.1), (c, 49.1), (u, 50.15)], 1.7, m2 if m2 == 'enyko' else W); [s.quad([(u + t * 1.8, 48.98, 1.95), (u, 50.25, 1.95), (u, 50.25, 0), (u + t * 1.8, 48.98, 0)], s.N(t * .6, 1, 0), rf) for t in (-1, 1)]
            if not b.lod: [s.box(e - .08, e + .08, 46.5, 48.75, 1.5, 1.66, W, bottom=False) for e in (a + .2, c - .2)]; [s.box(u - .7, u + .7, low, 46.5 - .18 * k, 1.7 + .3 * (k - 1), 1.7 + .3 * k, 'enyqf', 'enyqf') for k in (1, 2)]
        b.box(xm - .8, 53.0, 119.5, .6, 2.6, .6, 'enykh', 'enyzd'); q2 = (x0 + .6, 116.0, x0 + 8.4, 117.1)
# ---------------------------------------------------------------- 915 and 919 East (ways 455581283, 455581282), 36YPDxrLuyg 66.5 to 70.6 s. North walls and the walls between: not seen.
rc('yeb', '#50352f', '#472f2a', .2, .18); en('yew', '#bcb8ae', .7, grime=.2); en('yer', '#53514d', .92, 'slate', 1.8, grime=.3); en('yes', '#3f3934', .92, 'slate', 1.6, grime=.3); en('yeg', '#2f4a44', .85, 'slate', 1.1, grime=.2); en('yed', '#47382f', .9, 'slate', 1.1, grime=.2)
def houses915(b):
    b.m = B = 'enyeb'; W, RF = 'enyew', 'enyer'; b.small = .35; low, g = 47.3, 50.0
    # 915: red brick under a wide low hip with white eaves; porch with low brick walls and white posts, a white dormer
    E = 53.55; q = (451.7, 104.4, 461.0, 122.2); [F(b.side(*q, d), B, low, E) for d in 'nesw']; r = (451.7, 104.4, 461.0, 125.6); hip_(b, r, E, 56.1, RF, None, .75, W, .22); s = b.side(*q, 's'); f = b.side(*r, 's'); L = s.L
    lays(s, [(2.3, 51.5, 2.2, 1.6, 3, 1), (7.2, 51.5, 1.5, 1.6, 2, 1)], .02, None, None if b.lod else W); s.face(4.3, 5.3, 50.9, 53.0, .02, 'enyzd'); lays(b.side(*q, 'w'), [(u, 51.6, 1., 1.4, 1, 2) for u in (4., 9., 14.)], .02, None, None if b.lod else W)
    [F(b.side(*r, d), B, low, 51.6) for d in 's']; [b.side(451.7, 122.2, 461., 125.6, d).face(0, 3.4, low, 51.6, 0, B) for d in 'we']; b.top(rect(451.7, 122.2, 461., 125.6), 50.8, 'enwedk'); b.lod or f.box(-.05, L + .05, 51.6, 51.72, -.35, .06, W); [f.box(u - .16, u + .16, 51.6, E - .2, -.4, -.08, W, bottom=False, always=True) for u in (.3, 3.2, 6.1, L - .3)]
    if not b.lod: f.face(3.6, 5.7, low, 51.65, .01, 'enyzd'); [f.box(3.7, 5.6, low, 50.75 - .2 * k, .3 * k, .3 * k + .3, 'enyqf', 'enyqf') for k in range(4)]; p = f.p(-1.6, 0, 1.2); b.bar((p[0], g - .5, p[2]), (p[0], g + 1.9, p[2]), .05, 'enygr', 5); b.lathe(p[0], p[2], [(.05, g + 1.9), (.2, g + 2.1), (.17, g + 2.35), (.01, g + 2.45)], 'lampglow', 8)
    d = (454.6, 121.5, 458.1, 124.7); [F(b.side(*d, e), W, 54.0, 55.35) for e in 'ews']; lays(b.side(*d, 's'), [(u, 54.5, .75, .7, 1, 1) for u in (.75, 1.75, 2.75)], .02); hip_(b, d, 55.35, 56.2, RF, (456.2, 121., 456.5, 122.8), .4, W, .12)
    # 919: long gabled roof along the street, green shingles in the west gable, white dormer, white porch posts
    b.m = D = 'enyed'; RF = 'enyes'; E, K = 54.6, 58.9; q = (465.0, 104.6, 475.6, 121.8); [F(b.side(*q, d), D, low, E) for d in 'nesw']; roof_(b, q[0], q[1], q[2], q[3], E, K, 'z', 470.9, RF, .55); n = b.side(*q, 'n'); n.poly(ccw3([(0, E), (n.L, E), (q[2] - 470.9, K)]), 0, D)
    s = b.side(*q, 's'); u0 = 5.9; s.poly([(0, E), (s.L, E), (u0, K)], 0, 'enyeg'); lays(s, [(5.1, 55.5, .95, 1.35, 1, 2), (6.2, 55.5, .95, 1.35, 1, 2)], .02, None, None if b.lod else W); b.lod or [s.poly(ccw3([(u0 + t[0], E - .32 - .25), (u0 + t[0], E - .32), (u0, K + .06), (u0, K - .28)]), .1, W) for t in ((-u0 - .5,), (s.L - u0 + .5,))]
    wg = (464.7, 112.6, 468.5, 118.2); v = b.side(*wg, 'w'); v.poly([(0, 54.4), (5.6, 54.4), (5.6, 55.2), (2.8, 57.4), (0, 55.2)], 0, 'enyeg'); roof_(b, wg[0] - .4, wg[1], 470.5, wg[3], 55.2, 57.4, 'x', 115.4, RF, .3); lays(v, [(2.1, 55.0, .9, 1.3, 1, 2), (3.3, 55.0, .9, 1.3, 1, 2)], .02, None, None if b.lod else W)
    r = (465.0, 121.8, 475.6, 125.4); f = b.side(*r, 's'); L = f.L; [F(b.side(*r, d), D, low, 51.3) for d in 'ews']; b.top(rect(*r), 50.9, 'enwedk'); P = rect(464.4, 121.8, 476.2, 126.0); skin(b, [(464.4, 54.75, 126.0), (476.2, 54.75, 126.0), (476.2, 55.7, 121.8), (464.4, 55.7, 121.8)], RF); f.box(-.6, L + .6, 54.45, 54.75, -.3, .6, W, bottom=True, always=True)
    [cols(b, 465.0 + u, 125.1, 51.3, 54.45, .17, W, 9) for u in (.4, 3.6, 7.0, L - .4)]; lays(b.side(*q, 's'), [(2.4, 51.7, 2., 1.7, 2, 1), (8., 51.7, 1.8, 1.7, 2, 1)], .02, None, None if b.lod else W); b.side(*q, 's').face(4.7, 5.7, 51.0, 53.2, .02, 'enyzd'); lays(b.side(*q, 'w'), [(u, 51.7, 1., 1.6, 1, 2) for u in (4., 9., 14.)], .02, None, None if b.lod else W); b.lod or [f.box(4.4, 6.2, low, 50.8 - .2 * k, .3 * k, .3 * k + .3, 'enyqf', 'enyqf') for k in range(4)]
# ---------------------------------------------------------------- the list
LANDMARKS = [
    L_('greek_souvlaki', 'Greek Souvlaki', (-785., 178.), 17.0, greek, [(-795., 173., 16.8), (-784., 169.5, 17.0), (-776., 176., 17.2), (-786., 189., 17.0)], [595952097], [[(-793.6, 171.), (-776.7, 171.), (-776.7, 188.4), (-793.6, 188.4)]]),
    L_('shops_414e_300s', 'iconoCLAD and Smoke Break', (-757., 200.), 17.4, shops414, [(-762., 180., 17.4), (-752., 169., 17.5), (-780., 200., 17.1), (-742., 200., 17.9), (-775., 220., 16.8)], [595951419], [[(-759.6, 171.2), (-744.35, 171.2), (-744.35, 238.), (-767.3, 238.), (-767.3, 232.4), (-756.5, 232.4), (-756.5, 218.2), (-793.4, 218.2), (-793.4, 202.3), (-759.6, 202.3)]]),
    L_('broadway_apts_440e', 'Broadway Apartments', (-717., 212.), 18.3, broadway, [(-735., 172., 18.2), (-717., 200., 18.5), (-700., 172., 18.5), (-742., 220., 17.8), (-717., 252., 18.0)], [595951577], [[(-739.5, 174.4), (-728.4, 174.4), (-728.4, 239.6), (-705., 239.6), (-705., 174.4), (-694.7, 174.4), (-694.7, 250.3), (-739.5, 250.3)]]),
    L_('clairmont_446e', 'The Clairmont', (-676.3, 186.), 18.9, clairmont, [(-676., 171.5, 18.9), (-685., 186., 18.7), (-676., 200., 18.8)], [595952082], [rect(-683., 173.6, -669.6, 198.4)]),
    L_('royal_tier_777e', 'The Royal Tier and 779 East', (118., 113.), 38.3, brick777, [(106., 122., 38.3), (118., 127., 38.4), (129., 112., 38.8), (118., 99., 38.6)], [346669568, 346669569], [rect(109.25, 101.7, 126.65, 124.4)]),
    L_('rose_laundry', 'Rose Laundry', (425., 176.), 47.4, rose_laundry, [(411., 175., 47.3), (420., 169., 47.4), (435., 169., 48.1), (439., 177., 48.4)], [227263289], [[(413.55, 171.4), (436.85, 171.4), (436.85, 182.5), (430.1, 182.5), (430.1, 178.3), (413.55, 178.3)]]),
    L_('st_pauls_church', "Saint Paul's Episcopal Church", (431., 100.), 49.2, st_pauls, [(412., 118., 48.4), (425., 128., 49.2), (437., 128., 49.4), (451., 100., 49.5), (425., 103., 49.5), (440., 52., 51.5)], [455581284], [[(414.9, 113.7), (434.4, 113.7), (434.4, 112.5), (436.8, 112.5), (436.8, 97.5), (431.2, 97.5), (431.2, 86.3), (419.4, 86.3), (419.4, 76.6), (431.2, 76.6), (431.6, 55.3), (448.8, 55.3), (448.8, 123.7), (439.75, 123.7), (439.75, 125.25), (434.45, 125.25), (434.45, 123.7), (418.9, 123.7), (418.9, 126.4), (414.9, 126.4)]]),
    L_('flats_930e_300s', '930 East 300 South', (489.4, 195.), 50.0, flats930, [(489., 172.5, 50.1), (479., 190., 49.8), (489., 218., 50.0), (499.5, 195., 50.2)], [455589587], [rect(481.8, 175.4, 497., 215.2)]),
    L_('flats_933e_300s', '933 East 300 South', (494.4, 103.5), 50.5, flats933, [(486., 100., 51.2), (494., 129.5, 50.1), (486., 124., 50.4)], [455581281], [rect(488.2, 80.6, 500.6, 126.4)]),
    L_('flats_938e_300s', '938 East 300 South', (508.4, 206.), 50.3, flats938, [(508., 172., 50.4), (499.5, 200., 50.3), (508., 239., 50.3)], [507435184], [rect(501.6, 175.2, 515.2, 236.6)]),
    L_('flats_860e_300s', '860 East 300 South', (318., 204.), 44.4, flats860, [(318., 178., 44.3), (301., 186., 43.9), (322.5, 215., 45.2), (337.5, 192., 45.4), (303.5, 215., 44.1)], [508561138], [[(303.4, 180.6), (335., 180.6), (335., 203.6), (320.2, 203.6), (320.2, 230.), (305.9, 230.), (305.9, 203.6), (303.4, 203.6)]]),
    L_('medical_850e_300s', 'Medical Ventures', (269., 195.), 42.6, medical, [(269., 175.5, 42.6), (279.5, 190., 42.7), (276., 205., 42.7)], [508561111], [[(261.8, 178.2), (277.2, 178.2), (277.2, 198.6), (273.6, 198.6), (273.6, 212.6), (261.8, 212.6)]]),
    L_('flats_770e_300s', '770 East 300 South', (118., 196.), 37.5, flats770, [(108.5, 190., 37.3), (119., 175., 37.6), (130., 182., 38.2), (108.5, 212., 37.2), (124., 196., 37.9)], [509349910], [[(110.9, 177.5), (128.3, 177.5), (128.3, 187.6), (119.9, 187.6), (119.9, 204.8), (128.3, 204.8), (128.3, 215.), (110.9, 215.)]]),
    L_('flats_740e_300s', '740 East 300 South', (24.5, 194.), 35.1, flats740, [(15., 190., 35.0), (24., 172.5, 35.2), (24., 216., 35.4), (33.5, 200., 36.0)], [509349928], [rect(17.8, 175.4, 31.2, 213.)]),
    L_('offices_545e_300s', '537 and 545 East 300 South', (-448., 113.), 24.3, offices545, [(-458., 130.5, 24.1), (-468., 118., 23.9), (-440., 130.5, 24.6), (-430., 115., 25.0), (-440., 95., 24.8)], [595952048, 595952090], [[(-465.1, 106.7), (-450.8, 106.7), (-450.8, 127.8), (-465.1, 127.8)], [(-448.1, 96.9), (-437.3, 96.9), (-437.3, 99.7), (-431.7, 99.7), (-431.7, 128.1), (-448.1, 128.1)]]),
    L_('office_555e_300s', '555 East 300 South', (-406., 113.), 25.1, office555, [(-406., 131., 25.2), (-424.5, 113., 25.1), (-388., 113., 26.0), (-406., 95.5, 25.2)], [595951100], [rect(-422.1, 98.1, -390., 128.)]),
    L_('flats_569e_300s', '569 East 300 South', (-376.9, 121.), 26.5, flats569, [(-377., 133., 26.4), (-385., 120., 26.6), (-377., 108.5, 26.8)], [595951233], [rect(-382.4, 111.2, -371.4, 130.7)]),
    L_('house_805e_300s', '805 East 300 South', (180., 118.), 40.2, house805, [(172., 115., 40.0), (180., 129.5, 40.2), (188., 124., 40.4), (180., 107., 40.5)], [508561194], [[(173.9, 109.8), (185.9, 109.8), (185.9, 127.2), (173.9, 127.2)]]),
    L_('house_807e_300s', '807 East 300 South', (193., 121.), 40.5, house807, [(193., 130., 40.5), (199.5, 121., 40.8), (193., 113., 40.9)], [508561215], [rect(187.3, 114.8, 197.4, 128.)]),
    L_('shop_827e_300s', '827 East 300 South', (246.8, 117.), 41.9, mansard827, [(247., 133., 41.9), (254., 122., 42.8), (247., 101., 42.9), (239.9, 122., 42.4)], [508561224], [[(241., 103.4), (252.2, 103.4), (252.2, 130.9), (241.4, 130.9), (241., 115.)]]),
    L_('house_826e_300s', '826 East 300 South', (241.8, 188.), 41.2, house826, [(241., 175., 41.1), (236., 200., 40.6), (248., 188., 41.4), (242., 202., 41.4)], [508561104], [rect(237.4, 177.4, 246.1, 199.2)]),
    L_('houses_867e_300s', '867, 873 and 877 East 300 South', (354., 122.), 46.2, cottages867, [(342., 131.5, 45.8), (354., 131.5, 46.3), (365., 131.5, 46.7), (336., 121., 45.9), (372., 122., 47.3), (354., 114., 47.0)], [508561155, 508561210, 508561185], [[(338.4, 115.6), (346.2, 115.6), (346.2, 129.6), (338.4, 129.6)], rect(349.4, 117.1, 359.2, 128.9), rect(360.3, 117.1, 370.1, 128.9)]),
    L_('houses_915e_300s', '915 and 919 East 300 South', (463., 115.), 50.0, houses915, [(456., 128.5, 49.9), (470., 128.5, 50.0), (463., 115., 50.3), (450., 115., 49.5), (478., 115., 50.9), (456., 102., 50.5)], [455581283, 455581282], [rect(451., 103.7, 461.7, 126.3), rect(464.4, 104.6, 476.2, 126.)]),
]
