# The City and County Building, 1894: grey-brown Kyune sandstone, rock-faced, Richardsonian Romanesque
from kit import *
from kit import coarse
mat('kyune', (.196, .147, .098), .92, 'concrete', 2.6, course=.46, block=.95, joint=.045, js=.5, grime=.6, alt=(.238, .18, .118), var=.4); mat('kyune_smooth', (.220, .166, .110), .85, 'plaster', 2.4, course=.5, block=1.4, joint=.02, js=.3, grime=.5, alt=(.215, .157, .10), var=.3)
mat('kyune_carved', (.150, .112, .075), .9, 'concrete', 1.2, course=.6, block=.45, joint=.07, js=.4, grime=.5); mat('cslate', (.045, .048, .055), .75, 'slate', 2.4); mat('redgranite', (.21, .085, .065), .3, 'plaster', 1.); mat('lead', (.20, .21, .215), .5, 'metal', 2., metal=.3)
def city_county(b):
    R, S, C, SL = 'kyune', 'kyune_smooth', 'kyune_carved', 'cslate'; b.m = R; far = b.lod; b.small = .8 if far else .5; coarse(b, .28, 6, .2); b.floodf = lambda x, y, z, n: .42 * math.exp(-max(y, 0) / 13.) + (.5 if y > 35 else .1)
    K = dict(glass=(.48, .56, .62), mirror=.2, lit=.22, cool=.2, blinds=.22, frame=(.10, .085, .07))
    X = -1416.1; zc = 515.
    def body(w, n, n2=None, attic=True):
        """The four storeys of the long walls."""
        L = w.L; rows(w, [*([(0, 7.7, n, 1.45, 3.1, 3.4, 0, 1, 2)] if far else [(0, 2.6, n, 1.35, .9, 1.4, 0, 1, 1), (2.6, 7.7, n, 1.45, .5, 3.4, 0, 1, 2)]), (7.7, 14.2, n, 1.5, 1.4, 4.0, 1, 1, 2), (14.2, 20., n, 1.5, 1., 3.5, 0, 1, 2), (20., 23., n, 1.4, .75, 1.9, 0, 1, 1)], R, base=K)
        for y, h, o in ((2.6, .3, .18), (7.9, .45, .28), (14.4, .4, .25), (20.1, .35, .22)): w.box(0, L, y - h, y, 0, o, S, shade=False)
        w.box(0, L, 22.5, 23.1, 0, .45, S, shade=False); w.dentils(0, L, 22.2, 22.5, 0, .28, .6, .5, S)
        if not b.lod:
            for k in range(n + 1): u = min(max(k * L / n, .2), L - .2); w.column(u, 8.9, 13.4, .16, .12, S, 6) if 0 < k < n else None; w.box(u - .18, u + .18, 14.4, 19.75, 0, .12, S, bottom=False)
    def pyramid(x0, z0, x1, z1, y, top, e=.35, fin=3.):
        x, z = (x0 + x1) / 2, (z0 + z1) / 2; b.frustum(rect(x0 - e, z0 - e, x1 + e, z1 + e), y, [(x, z)], top, SL)
        b.lathe(x, z, [(.32, top - .5), (.4, top - .2), (.12, top + .1), (.07, top + fin * .5), (.2, top + fin * .55), (.05, top + fin * .65), (0, top + fin)], 'dark', 6) if fin else None
    # ---- the long walls and the ends
    x0, x1 = -1433.1, -1399.1; roof = 31.2
    for q, xw, d in ((-1, x0, 'w'), (1, x1, 'e')):
        for z0, z1 in ((486., 491.3), (496.7, 501.6), (528.4, 533.3), (538.7, 543.7)): body(b.side(x0, z0, x1, z1, d), 2)
        for zt in (494., 536.):                                              # the round stair turrets under their cones
            cx = xw + q * .1; r = 2.75; a0 = (-math.pi / 2 if q > 0 else math.pi / 2); arc = lambda pr, m, sd=12, pat=None: b.lathe(cx, zt, pr, m, sd, a0, a0 + math.pi * (1 if b.lod else 1), pat=pat)
            for y0, y1, wd, h, ar in ((0, 7.7, 1.0, 3.2, 0), (7.7, 14.2, 1.2, 4.2, 1), *(((14.2, 24.2, 1.2, 3.6, 0),) if far else ((14.2, 20., 1.2, 3.6, 0), (20.6, 23.8, 1.05, 1.7, 0)))):
                rr = r if y0 < 20 or far else r * .95; p = math.pi * rr / 4; arc([(rr, y0), (rr, y1)], R, 12, Pat(p, y1 - y0, (p - wd) / 2, (p + wd) / 2, (min(y1, 20.) - y0 - h) * .5, (min(y1, 20.) - y0 - h) * .5 + h, .3, ar, 1, 2, .07, K['frame'], 0, K['glass'], .12, lit=.3))
            for y, o in ((7.8, .3), (14.3, .3), (20.4, .35), (24., .4)) if not far else (): arc([(r * .97, y - .45), (r + o, y - .2), (r + o, y + .1), (r * .97, y + .25)], S)
            b.lathe(cx, zt, [(r + .45, 24.1), (r * .62, 27.2), (r * .28, 30.6), (.12, 32.6)], SL, 14); far or b.lathe(cx, zt, [(.3, 32.3), (.3, 32.7), (.07, 33.), (.2, 34.2), (.05, 34.5), (0, 35.6)], 'dark', 6)
            b.gableroof(min(cx, X), zt - 2.3, max(cx, X), zt + 2.3, 24.6, 3.6, 'x', SL, None, 0, False)
    for zf, d, e in ((473.6, 'n', -1), (556.4, 's', 1)):
        zw = zf - e * 1.7
        for a, c in ((-1428., -1421.6), (-1410.4, -1404.5)): body(b.wall((a, zw), (c, zw)) if d == 'n' else b.wall((c, zw), (a, zw)), 2)
        w = b.wall((-1421.6, zf), (-1410.4, zf)) if d == 'n' else b.wall((-1410.4, zf), (-1421.6, zf)); L = w.L; c = L / 2       # the middle bay: portal, great arch, gable
        w.holes(0, L, 0, 7.7, [Hole(c, .8, 3.6, 5.6, 1, 1. if far else 1.6, None, back='dark', trim=(.7, .25), mat=S, seg=12)], R); rows(w, [(7.7, 14.2, 3, 1.9, 1.2, 4.4, 1, 1, 2), (14.2, 20., 3, 1.9, .9, 3.8, 0, 1, 2)], R, base=K)
        w.poly([(0, 20.), (L, 20.), (L, 27.3), (c, 35.), (0, 27.3)], 0, R, [Hole(c, 21.4, 5., 5.6, 1).ring(6 if b.lod else 14)]); r = Hole(c, 21.4, 5., 5.6, 1).ring(6 if b.lod else 14); w.poly(r, 0 if far else -.4, R, pat=Pat(5., 5.6, 0, 5., 0, 5.6, .0, 1, 3, 2, .2, (.22, .16, .10), 0, K['glass'], .12, lit=.2), uv0=(c - 2.5, 21.4)); far or w.edge(r, -.4, 0, S, True, .7)
        for y, h, o in ((2.6, .3, .18), (7.9, .45, .28), (14.4, .4, .25), (20.1, .35, .22)): w.box(0, L, y - h, y, 0, o, S) if y != 2.6 else None
        for q in (-1, 1): u = c + q * (c - .4); w.box(u - .4, u + .4, 20, 29., 0, .3, S); b.lathe(*[w.p(u, 0, .0)[i] for i in (0, 2)], [(.42, 29.), (.5, 29.4), (.2, 30.), (0, 30.8)], S, 8); w.quad([(c + q * (c + .1), 27.2, .2), (c, 35.1, .2), (c, 35.1, -.6), (c + q * (c + .1), 27.2, -.6)], None, S); w.quad([(c + q * (c + .1), 26.6, .2), (c, 34.5, .2), (c, 35.1, .2), (c + q * (c + .1), 27.2, .2)], w.N(), S)
        b.gableroof(-1421.4, min(zf, 499), -1410.8, max(zf, 531) if d == 's' else 499, 27., 7.6, 'z', SL, None, 0, False) if False else b.gableroof(-1421.4, zf + (0.1 if d == 'n' else -14), -1410.8, zf + (14 if d == 'n' else -.1), 26.9, 7.4, 'z', SL, None, 0, False)
        for za in (zf,): [b.quad([(xa, 0, zf), (xa, 0, zw), (xa, 27., zw), (xa, 27., zf)], (q, 0, 0), R, None, [(0, 0), (1.7, 0), (1.7, 27), (0, 27)]) for xa, q in ((-1421.6, -1), (-1410.4, 1))]
    b.frustum(rect(x0 - .5, 475.0, x1 + .5, 555.0), 23.1, rect(X - .6, 491., X + .6, 539.), roof, SL, 'lead')
    if not b.lod: [b.bar((X - .6 + q, roof + 1, 491), (X - .6 + q, roof + 1, 509), .03, 'dark') or b.bar((X - .6 + q, roof + 1, 521), (X - .6 + q, roof + 1, 539), .03, 'dark') for q in (0, 1.2)]
    # ---- corner pavilions with steep hipped roofs and dormers
    for px0, px1, pz0, pz1 in ((-1436.6, -1428., 473.3, 486.1), (-1404.6, -1396.4, 473.3, 486.4), (-1436.1, -1428.9, 543.7, 556.7), (-1404.2, -1396., 543.7, 556.7)):
        for w in b.walls(rect(px0, pz0, px1, pz1)):
            if far and (w.n[0] * (px0 - X) < -.5 or w.n[1] * (pz0 - 515) < -.5): w.face(0, w.L, 0, 25.7, 0, R); continue            # towards the building
            n = 2 if w.L < 10 else 3; rows(w, [*([(0, 7.7, n, 1.7, 3.1, 3.4, 0, 1, 2)] if far else [(0, 2.6, n, 1.4, .9, 1.4, 0, 1, 1), (2.6, 7.7, n, 1.7, .5, 3.4, 0, 1, 2)]), (7.7, 14.2, n, 2.0, 1.2, 4.6, 1, 1, 2), (14.2, 20.8, n, 1.9, 1.2, 4.6, 1, 1, 2), (20.8, 25.4, n, 1.4, 1.2, 2.2, 0, 1, 1)], R, base=K); L = w.L
            for y, h, o in ((2.6, .3, .18), (7.9, .45, .28), (14.4, .4, .25), (21., .45, .28)): w.box(0, L, y - h, y, 0, o, S)
            w.dentils(0, L, 24.5, 24.9, 0, .3, .55, .5, S); w.box(0, L, 24.9, 25.7, 0, .5, S, always=True, sides=not far)
            if not b.lod: [w.box(u - .22, u + .22, 0, 24.4, 0, .16, S) for u in (.22, L - .22)]
            wd = 1.9; c = L / 2; w.box(c - wd, c + wd, 25.7, 28.2, -3, 0.05, R, top=None, pat=Pat(3.8, 2.5, 1.0, 2.8, .4, 2.5, .3, 1, 2, 1, .1, K['frame'], 0, K['glass'], .1, lit=.2), always=True); w.gable(c - wd - .2, c + wd + .2, 28.2, 2.9, .15, S)
            for q in (-1, 1): w.quad([(c + q * (wd + .3), 28., .2), (c, 31.2, .2), (c, 31.2, -3.), (c + q * (wd + .3), 28., -3.)], None, SL)
        b.frustum(rect(px0 - .4, pz0 - .4, px1 + .4, pz1 + .4), 25.7, rect(px0 + 3.1, pz0 + 3.6, px1 - 3.1, pz1 - 3.6), 34., SL, 'lead')
        if not b.lod: [b.lathe(x, z, [(.12, 34.), (.05, 35), (.16, 35.4), (0, 36.6)], 'dark', 5) for x in (px0 + 3.1, px1 - 3.1) for z in (pz0 + 3.6, pz1 - 3.6)]
        b.box(px1 - 1.2 if px0 < X else px0 + 1.2, 25, (pz0 + pz1) / 2, 1.3, 10., 2., S)
    # ---- the two great fronts: twin square towers, portal of three arches, tall loggia, gable with its statue
    for fx, d in ((-1437.4, 'w'), (-1394.8, 'e')):
        q = -1 if d == 'w' else 1; P0 = fx + q * .8; back = P0 - q * 7.; xa, xb = min(P0, back), max(P0, back)
        for z0, z1 in ((501.6, 508.2), (521.8, 528.4)):
            for w in b.walls(rect(xa, z0, xb, z1)):
                if far and w.n[0] * q < -.5: w.face(0, w.L, 20, 31.2, 0, R); continue
                L = w.L; rows(w, [(0, 7.9, 1, 1.5, 3.3, 3.9, 0, 1, 2), (7.9, 14.6, 1, 3.2, 1.6, 4.2, 0, 2, 2, dict(fw=.16, frame=(.22, .16, .10))), (14.6, 20.8, 1, 3.2, .9, 3.4, 0, 2, 2, dict(fw=.16, frame=(.22, .16, .10))), (20.8, 28.2, 3, 1.05, .6, 6.4, 1, 1, 3)], R, base=K)
                for y, h, o in ((8.1, .5, .3), (14.8, .4, .22), (21., .5, .3), (28.6, .45, .25)): w.box(0, L, y - h, y, 0, o, S)
                w.face(0, L, 28.2, 30., 0, C); w.dentils(0, L, 28.6, 29.3, 0, .25, .5, .5, S); w.box(0, L, 29.5, 31.2, 0, .45, S, always=True, sides=not far)
                if not b.lod: [w.column(L / 2 + u * L / 3, 21.2, 27.6, .15, .16, S, 6) for u in (-.5, .5)]; [w.box(u - .3, u + .3, 21., 28.2, 0, .2, S) for u in (.3, L - .3)]
            pyramid(xa, z0, xb, z1, 31.2, 37.3, .4, 3.4)
        w = b.wall((fx, 508.2), (fx, 521.8)) if q > 0 else b.wall((fx, 521.8), (fx, 508.2)); L = w.L; c = L / 2
        ph = [Hole(c, .6, 4.2, 5.4, 1, 3., None, back='dark', seg=12, mat=S), Hole(c - 4.9, .6, 2.9, 4.5, 1, 3., None, back='dark', seg=10, mat=S), Hole(c + 4.9, .6, 2.9, 4.5, 1, 3., None, back='dark', seg=10, mat=S)]; w.face(0, L, 0, 8., 0, R) if far else w.holes(0, L, 0, 8., ph, R); far and [w.poly(h.ring(4), .04, 'dark') for h in ph]
        for h in ph if not far else ():                                                         # voussoirs, clustered red granite shafts
            r = h.ring(12); g = h.ring(12, .75); w.band(r[2:], g[2:], .18, S); w.edge(g[2:], 0, .18, S, closed=False); w.edge(r[2:], 0, .18, S, True, .7, closed=False)
        for u in (c - 6.35, c - 3.0, c - 2.35, c + 2.35, c + 3.0, c + 6.35):
            if not b.lod: [w.column(u + k * .34, 1.3, 3.5, .15, .25, 'redgranite', 6, .14) for k in (-.5, .5)]; w.box(u - .45, u + .45, 3.5, 4.0, 0, .5, C); w.box(u - .45, u + .45, .3, 1.3, 0, .5, S)
        for k in range(5): w.box(c - 4.4 - k * .15, c + 4.4 + k * .15, 0, .75 - k * .15, 0, .5 + k * .35, S)
        w.box(0, L, 7.5, 8.2, 0, .6, S); w.box(0, L, 9.3, 9.55, .3, .6, S); w.dentils(0, L, 8.2, 9.3, .35, .55, .42, .45, S)
        N = 4; pt = 3.4; hs = [Hole(c + (k - 1.5) * pt, 8.2, 2.5, 10.4, 1, 2.6, None, seg=10, mat=S) for k in range(N)]; w.face(0, L, 8., 20.8, 0, R) if far else w.holes(0, L, 8., 20.8, hs, R)
        for h in hs:
            if far: w.poly(h.ring(4), .04, 'dark'); continue
            r = h.ring(10); w.poly(r, -2.6, R, pat=Pat(2.5, 10.4, .35, 2.15, 1.0, 9.6, .2, 1, 2, 3, .12, K['frame'], 0, K['glass'], .12, lit=.4), uv0=(h.x - 1.25, 8.2), ao=.6); g = h.ring(10, .42); w.band(r[2:], g[2:], .14, S); w.edge(g[2:], 0, .14, S, closed=False)
        for k in range(N + 1):
            u = c + (k - 2) * pt; [w.column(u + a, 9.6, 16.4, .24, .1, S, 8, .21) for a in ((-.22, .22) if 0 < k < N else (0,))]; w.box(u - .55, u + .55, 16.4, 17.3, -.3, .35, C); w.box(u - .5, u + .5, 8.2, 9.6, -.3, .4, S)
        w.box(0, L, 20.4, 21., 0, .4, S); rows(w, [(20.8, 24., 1, .1, 1, .1, 0, 1, 1)] if False else [], R); gw = 3.65
        w.face(0, c - gw, 20.8, 24.1, 0, R, Pat(3.15, 3.3, .5, 2.65, .6, 2.9, .3, 0, 2, 1, .16, (.22, .16, .10), 0, K['glass'], .12, lit=.2), 1, 1); w.face(c + gw, L, 20.8, 24.1, 0, R, Pat(3.15, 3.3, .5, 2.65, .6, 2.9, .3, 0, 2, 1, .16, (.22, .16, .10), 0, K['glass'], .12, lit=.2), 1, 1); w.face(c - gw, c + gw, 20.8, 24.1, 0, R, Pat(7.3, 3.3, 1.2, 6.1, .6, 2.9, .3, 0, 3, 1, .4, (.22, .16, .10), 0, K['glass'], .12, lit=.2), 1, 1)
        w.face(0, L, 24.1, 25.9, 0, C); w.dentils(0, L, 24.5, 25.4, 0, .25, .62, .55, S); w.box(0, L, 25.6, 26.1, 0, .4, S)
        a = Hole(c, 26.6, 4.6, 5.4, 1, .6); rg = a.ring(6 if b.lod else 14); w.poly([(c - gw, 26.), (c + gw, 26.), (c + gw, 30.7), (c, 36.4), (c - gw, 30.7)], .15, R, [rg]); far or w.edge(rg, -.45, .15, S, True, .7); w.poly(rg, .15 if far else -.45, C, pat=Pat(4.6, 5.4, .2, 4.4, 0, 2.7, .1, 0, 3, 1, .32, (.22, .16, .10), 0, K['glass'], .12, lit=.2), uv0=(c - 2.3, 26.6)); g = a.ring(14, .5); b.lod or (w.band(rg[2:], g[2:], .3, S), w.edge(g[2:], .15, .3, S, closed=False))
        if not b.lod: w.disc(c, 30.2, .95, -.45, -.25, S, 12); [w.box(c + u - .18, c + u + .18, 26.6, 29.3, -.45, -.1, S) for u in (-.75, .75)]
        for s in (-1, 1):
            w.quad([(c + s * (gw + .25), 30.4, .5), (c, 36.7, .5), (c, 36.7, -.8), (c + s * (gw + .25), 30.4, -.8)], None, S); w.quad([(c + s * (gw + .25), 29.8, .5), (c, 35.9, .5), (c, 36.7, .5), (c + s * (gw + .25), 30.4, .5)], w.N(), S)
            u = c + s * (gw + .15); x, _, z = w.p(u, 0, .2); b.lathe(x, z, [(.3, 21.), (.5, 21.8), (.5, 25.8), (.62, 26.1), (.45, 26.4), (.45, 32.2), (.65, 32.6), (.65, 33.), (.3, 33.6), (.42, 34.1), (0, 34.8)], S, 8)
            w.quad([(c + s * gw, 26., .15), (c + s * gw, 26., -9), (c + s * gw, 30.7, -9), (c + s * gw, 30.7, .15)], w.N(s, 0, 0), R)
        x, _, z = w.p(c, 0, -.1); b.lathe(x, z, [(.55, 36.), (.62, 36.9), (.35, 37.2), (.42, 37.9), (0, 38.0)], S, 8); b.statue(x, 37.9, z, 2.3, 'verdigris' if False else 'lead', False)
        gz0, gz1 = 515 - gw, 515 + gw; b.gableroof(min(fx, X), gz0, max(fx, X), gz1, 30.3, 5.8, 'x', SL, None, 0, False); b.gableroof(min(fx - q * .3, X), 508.2, max(fx - q * .3, X), 521.8, 26., 7.6, 'x', SL, None, 0, False)
    # ---- the clock tower
    T, tz = X - .1, 515.3; h = 5.3; r = 1.05; sq = rect(T - h, tz - h, T + h, tz + h); tur = lambda pr, m, sd=10: [b.lathe(T + a * (h - .25), tz + c * (h - .25), pr, m, sd) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    AR = dict(K, lit=0., glass=(.25, .25, .25), mirror=.05)
    for w in b.walls(sq):
        L = w.L; e = 1.35; rows(w, [(26, 36., 0), (36., 45., 3, 1.55, 1.3, 6.2, 1, 1, 3)], R, e, L - e, base=AR); w.face(0, e, 26, 45, 0, R); w.face(L - e, L, 26, 45, 0, R)
        w.box(0, L, 35.4, 36., 0, .3, S, shade=False); [w.column(L / 2 + u * (L - 2 * e) / 3, 37.4, 41.6, .2, .1, S, 6) for u in (-.5, .5)]
        w.box(0, L, 43.4, 43.9, 0, .4, S); w.dentils(0, L, 43.9, 44.9, .1, .75, .7, .5, S); w.box(0, L, 44.9, 45.3, 0, .95, S, always=True); w.dentils(0, L, 45.3, 46.2, .72, .88, .42, .45, S); w.box(0, L, 46.2, 46.4, .65, .95, S)
        u0, u1 = .3, L - .3; w.face(u0, u1, 45, 47., -.3, R, Pat((u1 - u0) / 4, 2., .7, 1.8, .5, 1.6, .3, 0, 1, 1, .06, K['frame'], 0, (.25, .25, .25), .05, lit=0), 4, 1); s2 = (L - .6 - 4.6) / 2; [w.face(a, a + s2, 47., 53., -.3, R, Pat(s2, 6., s2 / 2 - .45 + (.3 if a < 1 else -.3), s2 / 2 + .45 + (.3 if a < 1 else -.3), 1.2, 4.8, .35, 0, 1, 2, .06, K['frame'], 0, (.25, .25, .25), .05, lit=0), 1, 1) for a in (u0, u1 - s2)]
        c = L / 2; w.face(c - 2.3, c + 2.3, 47., 53., -.3, 'kyune_smooth'); far or w.disc(c, 50.1, 1.95, -.3, .0, S, 24); w.disc(c, 50.1, 1.68, 0, .06, 'clock', 12 if far else 24)
        if not b.lod:
            for k in range(12): a = k * math.pi / 6; b.bar(w.p(c + 1.25 * math.sin(a), 50.1 + 1.25 * math.cos(a), .08), w.p(c + 1.55 * math.sin(a), 50.1 + 1.55 * math.cos(a), .08), .055, 'dark')
            for a, l, t in ((2.35, .85, .07), (4.1, 1.3, .05)): b.bar(w.p(c, 50.1, .11), w.p(c + l * math.sin(a), 50.1 + l * math.cos(a), .11), t, 'dark')
            for u in (c - 2.45, c + 2.45): w.box(u - .22, u + .22, 47., 52.6, -.3, .1, S)
        else: w.face(c - .05, c + 1.2, 50.05, 50.15, .08, 'dark')
        w.box(0, L, 52.6, 53.1, -.3, .55, S, always=True); w.dentils(0, L, 53.1, 54., .3, .46, .42, .45, S); w.box(0, L, 54., 54.2, .25, .52, S)
        gw = 2.6; w.poly([(c - gw, 53.), (c + gw, 53.), (c + gw, 57.6), (c, 61.8), (c - gw, 57.6)], -.35, R, pat=Pat(5.2, 9, 1.1, 4.1, .8, 5.6, .4, 1, 3, 2, .22, (.22, .16, .10), 0, (.25, .25, .25), .05, lit=0), uv0=(c - gw, 53.)); w.face(u0, c - gw, 53, 57, -.9, R, Pat(2.4, 4., .9, 1.7, .8, 3.2, .3, 1, 1, 1, .06, K['frame'], 0, (.25, .25, .25), .05, lit=0), 1, 1); w.face(c + gw, u1, 53, 57, -.9, R, Pat(2.4, 4., .7, 1.5, .8, 3.2, .3, 1, 1, 1, .06, K['frame'], 0, (.25, .25, .25), .05, lit=0), 1, 1)
        for s in (-1, 1): w.quad([(c + s * (gw + .2), 57.4, -.1), (c, 62.1, -.1), (c, 62.1, -4), (c + s * (gw + .2), 57.4, -4)], None, S if False else SL); w.quad([(c + s * (gw + .2), 56.9, -.1), (c, 61.5, -.1), (c, 62.1, -.1), (c + s * (gw + .2), 57.4, -.1)], w.N(), S); w.quad([(c + s * gw, 53, -.35), (c + s * gw, 53, -3), (c + s * gw, 57.6, -3), (c + s * gw, 57.6, -.35)], w.N(s, 0, 0), R)
        b.lod or b.lathe(*[w.p(c, 0, -.2)[i] for i in (0, 2)], [(.15, 61.8), (.08, 62.6), (.2, 62.9), (0, 63.6)], S, 6)
    if far: tur([(r + .1, 33.6), (r + .1, 58.3), (0, 62.3)], R)
    else: tur([(.5, 33.6), (r + .15, 35.6), (r + .15, 43.6), (r + .45, 44.9), (r + .45, 46.4), (r + .2, 46.4), (r, 46.6), (r, 52.6), (r + .3, 53.), (r + .3, 54.), (r - .05, 54.1), (r - .05, 57.6), (r + .3, 57.9), (r + .3, 58.3)], R); tur([(r + .38, 58.2), (r * .75, 59.6), (r * .3, 61.1), (.12, 61.6), (.2, 61.8), (0, 62.3)], S)
    b.top(rect(T - h - .8, tz - h - .8, T + h + .8, tz + h + .8), 45.2, S); b.top(sq, 53.05, 'roof'); b.frustum(rect(T - h + .7, tz - h + .7, T + h - .7, tz + h - .7), 56.6, rect(T - 1.25, tz - 1.25, T + 1.25, tz + 1.25), 65.1, SL, 'lead')
    b.lathe(T, tz, [(1.75, 65.), (1.75, 65.4), (1.55, 65.5), (1.55, 66.3), (1.7, 66.4), (1.1, 66.5)], 'lead', 12); b.lathe(T, tz, [(.62, 66.3), (.62, 69.2)], 'dark', 8)
    if not b.lod: [b.bar((T + math.cos(a) * 1.05, 66.4, tz + math.sin(a) * 1.05), (T + math.cos(a) * 1.05, 69.2, tz + math.sin(a) * 1.05), .1, 'lead') for a in np.arange(8) * math.pi / 4]
    b.lathe(T, tz, [(1.3, 69.1), (1.35, 69.5), (1.0, 70.2), (.6, 71.1), (.45, 71.9), (.6, 72.1), (.3, 72.4)], 'lead', 10); b.statue(T, 72.3, tz, 3.3, 'lead', True, (0, -1))

LANDMARKS = [dict(id='city_county', name='City and County Building', at=(-1416.1, 515.), ground=1299.5, fn=city_county, flood=(1.0, .72, .42), refs=[(-1445, 515, 1299.5), (-1387, 515, 1299.5), (-1416, 462, 1299.5), (-1416, 565, 1299.3)], outline=rect(-1437, 474, -1395, 556))]
