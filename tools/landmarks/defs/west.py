# The west side of downtown: Salt Palace, Abravanel Hall, Hyatt Regency, Hilton, 99 West
# Seen on Wikimedia Commons (looked at, nothing copied): Salt Palace Convention Center 'Salt Shaker' 21 April 2024 (CC0); Salt Palace 12 September 2012 (CC0);
#   Salt Palace (43837757942) and windmills (43837764022), Calvin L. Rampton Salt Palace (30016372918) (CC BY-SA 2.0); Conv Ctr (5-17-24) 4642, Salt Lake City, Utah (2021) - 115, 375-380 (CC BY-SA 4.0)
import kit
from kit import *
from kit import coarse, flatholes
mat('spbrick', (.335, .295, .245), .9, 'plaster', 2.4, course=.1, block=.4, joint=.010, js=.4, grime=.3, alt=(.30, .265, .22), var=.25); mat('spbrickd', (.20, .175, .15), .9, 'plaster', 2.4, course=.1, block=.4, joint=.010, js=.4, grime=.3)
mat('spwhite', (.60, .595, .565), .55, 'metal', 3., grime=.15); mat('spmetal', (.40, .37, .33), .5, 'metal', 3., course=40., block=1.25, joint=.03, js=.5, grime=.15); mat('sppanel', (.47, .455, .43), .5, 'metal', 3., course=1.9, block=1.9, joint=.03, js=.4, grime=.2)
mat('spsteel', (.60, .60, .58), .45, 'none', 9., grime=.1); mat('spred', (.36, .165, .105), .85, 'concrete', 3., course=3.4, block=5.7, joint=.025, js=.5, grime=.35, alt=(.32, .145, .095), var=.4); mat('spsign', (.12, .11, .10), .5, 'none', 9.)
SP = dict(glass=(.46, .56, .62), mirror=.36, frame=(.55, .55, .52), fw=.055, lit=.35, cool=.35, blinds=0.)

def ring(b, x, z, r, y0, y1, t, mat, n=24):
    """A flat hoop of thickness t, all four sides; from afar its outer face, a wide one also its underside."""
    if b.lod: return b.lathe(x, z, ([(r - t, y0)] if t > 1. else []) + [(r, y0), (r, y1)], mat, n)
    b.lathe(x, z, [(r - t, y0), (r, y0), (r, y1), (r - t, y1), (r - t, y0)], mat, n)
def roundtext(b, x, z, r, a, txt, y, h, mat, step=.95):
    """Letters round a drum, centred on the direction a (radians, 0 east, + south)."""
    if b.lod: return
    n = len(txt); d = h * step / r
    for i, ch in enumerate(txt):
        if ch == ' ': continue
        t = a - (i - (n - 1) / 2) * d; w = b.radial(x + math.cos(t) * r, z + math.sin(t) * r, math.cos(t), math.sin(t), 2.); w.text(ch, 2., y, h, 0, .015, mat, 'DejaVu Serif')

def strip(b, x, z, p, q, r, mat, both=True):
    """A thin bar from afar: a flat strip that looks away from the axis x, z (and one towards it)."""
    m = ((p[0] + q[0]) / 2 - x, (p[2] + q[2]) / 2 - z); l = math.hypot(*m); n = (m[0] / l, m[1] / l); t = (-n[1] * r, n[0] * r); c = [(p[0] - t[0], p[1], p[2] - t[1]), (p[0] + t[0], p[1], p[2] + t[1]), (q[0] + t[0], q[1], q[2] + t[1]), (q[0] - t[0], q[1], q[2] - t[1])]
    b.quad(c, (n[0], 0, n[1]), mat); both and b.quad(c, (-n[0], 0, -n[1]), mat)

def shaker(b, cx, cz):
    """The openwork tower on 100 South: a cylinder of white glazing bars round a tree of white struts, under a ribbed drum."""
    S, W = 'spsteel', 'spwhite'; far = b.lod; R = 8.; y0, y1 = 6.55, 29.1; P = lambda a, r, y: (cx + math.cos(a) * r, y, cz + math.sin(a) * r); A = [math.radians(-15 + 30 * k) for k in range(12)]
    n = 24 if far else 48; rows = 4 if far else 18; e = .10 if far else .035
    for k in range(n): a = 2 * math.pi * (k + .5) / n; strip(b, cx, cz, P(a, R, y0), P(a, R, y1), e, S) if far else b.bar(P(a, R, y0), P(a, R, y1), e, S)
    for j in range(1, rows): y = y0 + (y1 - y0) * j / rows; ring(b, cx, cz, R + .03, y - e, y + e, .08, S, 48)
    tiers = 3 if far else 6; H = (y1 - y0) / tiers                                                     # the struts within
    for a in A: strip(b, cx, cz, P(a, 7.1, y0), P(a, 7.1, y1), .16, S, False) if far else b.bar(P(a, 7.1, 0), P(a, 7.1, y1), .16, S, 6)
    for j in range(tiers):
        y = y0 + j * H
        if not far: ring(b, cx, cz, 7.2, y + H - .14, y + H + .02, .2, S, 24)
        for a in A:
            for s in (-1, 1):
                m = a + s * math.radians(15)
                if far: strip(b, cx, cz, P(a, 7., y), P(m, 7., y + H), .12, S, False)
                else: b.bar(P(a, 7., y + .2), P(a + s * math.radians(5.5), 6.9, y + H * .45), .079, S); b.bar(P(a + s * math.radians(5.5), 6.9, y + H * .45), P(m, 6.7, y + H), .079, S)
    ring(b, cx, cz, 8.5, 5.86, 6.55, 1.2, W, 48); ring(b, cx, cz, 8.45, 29.0, 29.9, 2.4, W, 48); b.top(circle(cx, cz, 7.9, 8 if b.lod else 24), 29.3, 'sppanel', down=True)         # lower and upper band
    for a in A: strip(b, cx, cz, P(a, 8., 0), P(a, 8., 5.9), .2, W) if far else b.lathe(P(a, 8., 0)[0], P(a, 8., 0)[2], [(.2, 0), (.2, 5.9)], W, 8); strip(b, cx, cz, P(a, 7.75, 29.9), P(a, 7.75, 33.9), .19, W, False) if far else b.lathe(P(a, 7.75, 0)[0], P(a, 7.75, 0)[2], [(.19, 29.9), (.19, 33.9)], W, 8)
    prof = []                                                                                          # the ribbed drum of the crown and the ribbed bowl over the door
    for j in range(8 if not far else 1): q = 29.9 + j * (4. / (8 if not far else 1)); prof += [(6.6, q), (6.75, q + .08), (6.75, q + .42), (6.6, q + .5)] if not far else [(6.7, q), (6.7, 33.9)]
    b.lathe(cx, cz, prof, W, 24); ring(b, cx, cz, 8.2, 33.75, 34.7, 2.2, W, 48); b.top(circle(cx, cz, 8.2, 8 if b.lod else 24), 34.15, 'roofwhite'); b.top(circle(cx, cz, 7.9, 8 if b.lod else 24), 33.75, W, down=True)
    prof = []
    for j in range(6): r = 5.6 + 2.4 * ((j + 1) / 6) ** 1.5; q = 3.1 + j * .46; prof += [(r - .12, q), (r, q + .1), (r, q + .4)]
    b.lathe(cx, cz, [(5.7, 3.)] + prof + [(8.1, 5.9)], W, 24)
    far or ring(b, cx, cz, 6.9, 2.15, 3.0, 1.9, W, 32); b.lathe(cx, cz, [(5.3, 0.), (5.3, 3.)], W, 20, pat=Pat(1.66, 3., .18, 1.48, .1, 2.15, .12, 0, 1, 2, room=3, **{**SP, 'lit': .9}))
    if not far: [ring(b, cx, cz, 7.55, y, y + .09, .09, W, 32) for y in (3.45, 4.75)]
    roundtext(b, cx, cz, 7.75, math.radians(-4), 'CALVIN L. RAMPTON', 4.92, .42, 'spsign', 1.); roundtext(b, cx, cz, 7.75, math.radians(-4), 'SALT PALACE', 3.62, 1.0, 'spsign', 1.05); roundtext(b, cx, cz, 7.05, math.radians(-4), 'CONVENTION CENTER', 2.35, .55, 'spsign', 1.1)

def saltpalace(b):
    M, D, W, Mt = 'spbrick', 'spbrickd', 'spwhite', 'spmetal'; b.m = M; b.small = .6; b.floodf = lambda x, y, z, n: .3 * math.exp(-max(y, 0) / 7.) + (.12 + .10 * n[0] if math.hypot(x + 2050.1, z + 330.7) < 9. else 0.)
    Y = lambda h: h - 13.2; far = b.lod; coarse(b, .25, 8, .15)
    grid = Pat(1.75, 2.4, .02, 1.73, .02, 2.38, .06, 0, 1, 4, **SP); cur = lambda f: Pat(1.9, .7 * f, .03, 1.87, .03, .7 * f - .03, .1, 0, 1, f, **SP)
    shaker(b, -2050.1, -330.7)
    # --- the masonry front on West Temple: deep twin windows, a round white column in each
    pane = Pat(3.3, 2.2, 0, None, 0, None, 0, 0, 2, 3, **{**SP, 'fw': .07, 'glass': (.30, .34, .36)}); door = Pat(3.3, 3.8, 0, None, 0, None, 0, 0, 2, 5, **{**SP, 'fw': .07, 'glass': (.30, .34, .36), 'room': 3})
    def front(w, zs, top, y0=0.):
        """zs: window middles as z; the wall looks east."""
        flip = lambda z: (z - w.p(0, 0)[2]) / (w.p(1, 0)[2] - w.p(0, 0)[2]); us = [flip(z) for z in zs]; hs = [h for u in us for h in (Hole(u, .15, 3.3, 3.75, 0, .95, door, back='dark'), Hole(u, 5.85, 3.3, 2.2, 0, .95, pane, back='dark'))]
        if far:
            p = 5.25; us.sort(); a, e = max(us[0] - p / 2, 0), min(us[-1] + p / 2, w.L); w.face(0, a, y0, top, 0, M); w.face(e, w.L, y0, top, 0, M); return flatholes(w, a, e, [Hole(us[0] + (e - a) / len(us) / 2 - (us[0] - a), h.y, h.w, h.h, 0, 0, h.pane) for h in hs[:2]], y0, top, M, len(us))
        w.holes(0, w.L, y0, top, hs, M); w.box(0, w.L, top - .3, top, 0, .06, W)
        for u in us:
            for v0, v1 in ((.15, 3.9), (5.85, 8.05)): x, _, z = w.p(u, 0, -.45); b.lathe(x, z, [(.2, v0), (.2, v1)], W, 8)
    aZ = [-294.5 + 5.25 * k for k in range(16)]; Ax, Az0, Az1 = -2049.4, -298.3, -214.4
    front(b.wall((Ax, Az0), (Ax, Az1)), aZ, 10.7); w = b.wall((Ax, Az1), (-2106., Az1)); w.face(0, w.L, 0, 10.7, 0, M); b.top(rect(-2106., Az0, Ax, Az1), 9.7, 'roofwhite'); b.parapet(rect(-2106., Az0 - 1, Ax, Az1), 9.7, 1., .35, M)
    for x, z, h in ((-2094.5, -282, 12.), (-2063.5, -282, 12.), (-2094.5, -266, 12.), (-2094.5, -249, 12.), (-2063.5, -249, 12.), (-2094.5, -230, 12.5), (-2063.5, -230, 12.5), (-2094.5, -221, 12.4), (-2063.5, -221, 12.4))[::2 if far else 1]: b.box(x, 9.7, z, 6.5, h - 9.7, 7 if z < -240 else 5, 'machine')
    # --- the hall behind the tower: glass under a flaring metal roof
    N, S, E0, Gx, Bx = -321.2, -298.3, -2043.45, -2049.3, -2048.9; Rf = 18.3
    w = b.wall((Bx, -314.9), (Bx, S)); front(w, [-310.9, -305.6, -300.4], 10.6); w = b.wall((Gx - .6, -314.9), (Bx, -314.9)); w.face(0, w.L, 0, 10.6, 0, M); w = b.wall((Bx, S), (Ax - .1, S)); w.face(0, w.L, 0, 10.7, 0, M); b.top(rect(Gx - .5, -314.9, Bx, S), 10.6, W)
    arc = [(-2106., -335.6), (-2060.6, -335.6), (-2061.3, -331.), (-2060.4, -326.), (-2057.6, -322.6), (-2054., N)]
    for a, c in zip(arc[:-1], arc[1:]):
        w = b.wall(a, c); w.face(0, w.L, 0, 13.6, 0, W, grid); w.face(0, w.L, 13.6, Rf + .1, 0, 'sppanel')
    w = b.wall((-2054., N), (Gx, N)); w.face(0, w.L, 0, 13.6, 0, W, grid); w = b.wall((Gx, N), (Gx, S)); w.face(0, w.L, 0, 13.6, 0, W, grid); w = b.wall((Gx, S), (-2106., S)); q = [(-2049.3, -2070.), (-2090., -2106.)]
    for a, c in q: u0, u1 = sorted(((w.p(0, 0)[0] - a) / (w.p(0, 0)[0] - w.p(1, 0)[0]), (w.p(0, 0)[0] - c) / (w.p(0, 0)[0] - w.p(1, 0)[0]))); w.face(u0, u1, 9.7, 13.6 if u0 < 1 else Rf + .1, 0, W if u0 < 1 else 'sppanel', grid if u0 < 1 else None); u0 < 1 and w.face(u0, u1, 13.6, Rf + .1, 0, 'sppanel')
    so = [(-2049.3, 13.55), (-2048.55, 14.0), (-2047.9, 14.45), (-2047.2, 15.2), (-2046.4, 15.95), (-2045.4, 16.55), (-2044.4, 17.0), (E0, 17.2)]; so = so[::2] + so[-1:] if far else so
    for (x0, v0), (x1, v1) in zip(so[:-1], so[1:]): l = math.hypot(x1 - x0, v1 - v0); b.quad([(x0, v0, N), (x0, v0, S), (x1, v1, S), (x1, v1, N)], ((v1 - v0) / l, -(x1 - x0) / l, 0), Mt, None, [(0, 0), (S - N, 0), (S - N, l), (0, l)], .85)
    b.wall((E0, N), (E0, S)).face(0, S - N, 17.2, Rf + .15, 0, W)
    for z, n in ((N, -1), (S, 1)): P = so + [(E0, Rf + .15), (-2054., Rf + .15), (-2054., 13.55)]; tri, vs = triangulate(P); b.fan([(x, y, z) for x, y in vs], tri, (0, 0, n), 'sppanel', None, [(x + 2110, y) for x, y in vs])
    dome = [(-2080. + 10. * math.cos(t * math.pi / 8), S - 9. * math.sin(t * math.pi / 8)) for t in range(9)]                                                  # the sunk half round skylight
    b.top([(-2106., S), (-2106., -335.6)] + arc[1:] + [(E0, N), (E0, S)] + dome, Rf, 'roofwhite')
    for (x0, z0), (x1, z1) in zip(dome[:-1], dome[1:]): b.quad([(x0, Rf, z0), (x1, Rf, z1), (-2080 + (x1 + 2080) * .35, 12.6, S - .2 + (z1 - S) * .2), (-2080 + (x0 + 2080) * .35, 12.6, S - .2 + (z0 - S) * .2)], None, 'sppanel')
    # --- the glazed gallery that swings north to the round shop
    lo = [(-2045.6, -379.), (-2045.2, -371.), (-2046.6, -362.), (-2048.4, -357.), (-2051.6, -350.4), (-2054.4, -346.), (-2056.6, -342.), (-2058.2, -335.6)]; up = [(-2048.4, -381.), (-2048., -371.), (-2049.5, -361.), (-2051.5, -356.), (-2054.6, -350.4), (-2057.6, -345.8), (-2059.6, -342.), (-2061.2, -335.6)]
    def smooth(p):
        if far: return p
        q = [p[0]]
        for k in range(len(p) - 1):
            a, c, d, f = p[max(k - 1, 0)], p[k], p[k + 1], p[min(k + 2, len(p) - 1)]
            for t in (.5, 1.): q.append(tuple(.5 * (2 * c[i] + (d[i] - a[i]) * t + (2 * a[i] - 5 * c[i] + 4 * d[i] - f[i]) * t * t + (3 * c[i] - a[i] - 3 * d[i] + f[i]) * t ** 3) for i in (0, 1)))
        return q
    lo, up = smooth(lo), smooth(up)
    for a, c in zip(lo[:-1], lo[1:]): w = b.wall(a, c); w.face(0, w.L, 0, 4.3, 0, W, cur(6), None, 1); w.face(0, w.L, 4.3, 5.75, 0, W); w.box(0, w.L, 5.5, 5.75, 0, .25, W)
    for a, c in zip(up[:-1], up[1:]): w = b.wall(a, c); w.face(0, w.L, 5.6, 8.9, 0, W, cur(4), None, 1); w.face(0, w.L, 8.9, 10.7, 0, W); w.box(0, w.L, 10.5, 10.72, 0, .8, W, bottom=False); (not far) and w.prism(w.L / 2, .08, [(0, 9.5), (.75, 10.5), (0, 10.5)], W)
    b.top([*lo, *up[::-1]], 5.6, W)
    n0, n1 = -417.6, -335.6; b.top([(-2106., n0), (-2050.5, n0), (-2050.5, -396.), *up, (-2106., n1)], 10.0, 'roofdark')
    # the shop: a glass drum on a ring of heavy brick piers
    cx, cz, R = -2050.4, -390.5, 10.1; n = 20; ring20 = [(cx + R * math.cos(math.radians(18 * k - 9)), cz + R * math.sin(math.radians(18 * k - 9))) for k in range(n)]; shop = Pat(3., 3.9, 0, None, 0, None, 0, 0, 3, 5, **{**SP, 'frame': (.05, .05, .05), 'room': 3, 'lit': .9, 'fw': .06})
    for w in b.walls(ring20):
        m = w.p(w.L / 2, 0); t = round(math.degrees(math.atan2(m[2] - cz, m[0] - cx)) / 18) % 20
        if m[0] < -2055 and -396 < m[2] < -385: continue
        if far and t % 2 == 0: w.face(0, w.L, 0, 5.75, 0, M); w.face(w.L / 2 - 1.37, w.L / 2 + 1.37, 0, 4., .04, 'dark')
        elif t % 2 == 0: w.holes(0, w.L, 0, 5.75, [Hole(w.L / 2, 0., 2.75, 4.0, 0, 1.6, shop, back='dark')], M)
        else: w.face(0, w.L, 0, 5.75, 0, M)
    b.moulding(ring20, 5.5, [(0, 0), (.08, 0), (.08, .3), (0, .3)], W); b.top(ring20, 5.7, W); b.lathe(cx, cz, [(7.25, 5.7), (7.25, 11.9)], W, 36, pat=Pat(1.27, 1.24, .02, 1.25, .02, 1.22, .04, 0, 1, 1, **{**SP, 'glass': (.45, .60, .64), 'mirror': .36, 'lit': .3}), flat=True); b.lathe(cx, cz, [(7.3, 11.9), (7.3, 13.35)], W, 36); b.top(circle(cx, cz, 7.3, 8 if b.lod else 24), 13.3, 'roofwhite')
    roundtext(b, cx, cz, R + .12, math.radians(32), 'VISITOR INFORMATION', 4.55, .75, 'spsign', 1.)
    w = b.wall((-2050.5, n0), (-2050.5, -399.5)); front(w, [-413.6, -408.4, -403.2], 10.8); w = b.wall((-2106., n0), (-2050.5, n0)); w.face(0, w.L, 0, 10.8, 0, M); b.extrude(rect(-2051.3, -446., -2050.4, n0), 0, 10.8, M, M)                     # and the wall that runs on to the museum
    b.top([(-2069.6, -428.3), (-2069.6, -341.), (-2080.4, -341.), (-2080.4, -418.2)], 14.6, 'roofdark')
    for a, c in (((-2069.6, -428.3), (-2069.6, -341.)), ((-2069.6, -341.), (-2080.4, -341.)), ((-2080.4, -341.), (-2080.4, -418.2)), ((-2080.4, -418.2), (-2069.6, -428.3))): w = b.wall(a, c); w.face(0, w.L, -.4, 14.95, 0, D)
    b.box(-2094., 10., -409.5, 22., 3.4, 13., 'machine')
    # --- the long hall roof behind, and the exhibition halls to the west
    sh = [(-2120., 10.8), (-2117., 13.9), (-2113., 17.3), (-2109., 19.2), (-2106., 20.3)]; z0, z1 = -430., -248.; b.quad([(-2106., 9, z0), (-2106., 9, z1), (-2106., 20.4, z1), (-2106., 20.4, z0)], (1, 0, 0), 'sppanel', Pat(1.9, 11.4, .03, 1.87, 6.2, 8.6, .1, 0, 1, 2, **SP), [(0, 0), (z1 - z0, 0), (z1 - z0, 11.4), (0, 11.4)])
    for (x0, v0), (x1, v1) in zip(sh[:-1], sh[1:]): b.quad([(x0, v0, z0), (x1, v1, z0), (x1, v1, z1), (x0, v0, z1)], None, 'roofwhite')
    for z, n in ((z0, -1), (z1, 1)): tri, vs = triangulate(sh + [(-2106., -3.), (-2120., -3.)]); b.fan([(x, y, z) for x, y in vs], tri, (0, 0, n), 'sppanel', None, [(x + 2130, y) for x, y in vs])
    b.extrude(rect(-2205.5, -400., -2120., -133.6), -4.2, 9.1, M, 'roofwhite'); b.extrude(rect(-2221.3, -390., -2205.5, -133.6), -6., 6.4, M, 'roofwhite'); b.extrude(rect(-2120., -248., -2106., -138.), -4.2, 7.1, M, 'roofwhite')
    b.extrude(rect(-2200., -396., -2155., -135.), 9.1, 9.5, 'sppanel', 'roofdark')
    dock = [(-2169.3, -481.), (-2169.3, -454.), (-2167.5, -444.), (-2163., -435.), (-2156., -428.), (-2147., -423.), (-2137., -420.4), (-2124., -419.5), (-2120., -419.5), (-2120., -400.), (-2176.5, -400.), (-2176.5, -481.)]; b.extrude(dock, -4.2, 9.7, M, 'roofwhite')
    b.extrude(rect(-2482.6, -490., -2471., -429.), -6.5, 4.8, M, 'roofwhite'); b.extrude(rect(-2350., -493.5, -2235., -487.), -6.5, 4.9, M, 'roofwhite')
    for p, k in (([(-2284.2, -487.), (-2176.5, -487.), (-2176.5, -400.), (-2230., -389.7), (-2284.2, -389.)], -2284.2), ([(-2284.2, -492.8), (-2284.2, -372.9), (-2427.8, -372.9), (-2427.8, -426.7), (-2471., -426.9), (-2471., -492.8)], -2284.2)):
        for w in b.walls(p):
            if abs(w.p(0, 0)[0] - k) + abs(w.p(w.L, 0)[0] - k) > .1 or w.n[0] > .5 and k == p[1][0]: w.face(0, w.L, -6.5, 7.2, 0, M)
        b.top(p, 7.2, 'roofwhite')
    # the ballrooms on South Temple: brick, a red stone face with the name, a glass corner
    nx0, nx1, nz = -2233.2, -2173.4, -549.6; H = 17.75; g0 = -4.3; w = b.wall((nx0, nz), (nx1, nz)); L = w.L; U = lambda x: L * (x - nx1) / (nx0 - nx1); gg = {**SP, 'glass': (.45, .60, .64), 'mirror': .36}; gl = Pat(1.75, 1.45, .03, 1.72, .03, 1.42, .06, 0, 1, 1, **gg); st = Pat(4.6, 6.4, .5, 4.1, .1, 4.6, .4, 0, 3, 4, **{**gg, 'room': 3, 'lit': .8}); xb, xr = -2208.5, -2177.6
    w.face(0, U(xr), g0, H + .15, 0, W, gl); w.face(U(xr), L, g0, 2.2, 0, 'spred', st); w.face(U(xr), U(xb), 2.2, H, .25, 'spred'); w.box(U(xr), U(xr) + .3, 2.2, H, 0, .25, W); w.face(U(xb), L, 2.2, H, 0, M)
    c0, c1 = U(-2210.5), U(-2226.5); n = (c1 - c0) / 3; w.face(c0, c1, 2.2, 6.0, .03, 'spred', Pat(n, 3.8, .7, n - .7, .2, 3.5, .4, 0, 2, 2, **gg), 3, 1); [w.box(c0 + n * k - .65, c0 + n * k + .65, g0, 6.2, 0, .55, 'spred') for k in range(4)]
    w.text('CALVIN L. RAMPTON', U(-2189.5), 13.2, 1.0, .25, .3, W, 'DejaVu Serif'); w.text('SALT PALACE CONVENTION CENTER', U(-2189.5), 11.4, 1.0, .25, .3, W, 'DejaVu Serif')
    w = b.wall((nx1, nz), (nx1, -501.)); q = w.p(0, 0)[2] < -540; w.face(0, w.L, g0, H, 0, M); w.face(0 if q else w.L - 5.2, 5.2 if q else w.L, g0, H + .15, .03, W, gl)
    w = b.wall((nx0, -501.), (nx0, nz)); w.face(0, w.L, g0 - 2, H, 0, M); b.top(rect(nx0, nz, nx1, -501.), 17.6, 'roofwhite'); [b.extrude(rect(x, -537., x + 8.5, -511.), 17.6, 21.1, 'sppanel', 'roofwhite') for x in (-2227., -2205.5, -2184.)]
    can = [(-2236.5, 2.35), (-2207., 2.35), (-2202., 5.0), (-2190., 5.9), (nx1, 7.6), (-2166.9, 8.25)]; zo = -553.6                      # the canopy that climbs to the corner and turns it
    for (x0, v0), (x1, v1) in zip(can[:-1], can[1:]): b.quad([(x0, v0, zo), (x1, v1, zo), (x1, v1, nz), (x0, v0, nz)], None, 'sppanel'); k = [(x0, v0 - 1.5, zo), (x1, v1 - 1.5, zo), (x1, v1, zo), (x0, v0, zo)]; b.quad(k, (0, 0, -1), 'sppanel'); b.quad([(x0, v0 - 1.5, nz), (x1, v1 - 1.5, nz), (x1, v1 - 1.5, zo), (x0, v0 - 1.5, zo)], (0, -1, 0), 'spmetal', ao=.7)
    v = 8.25; xo = -2166.9; b.quad([(nx1, 7.6, nz), (xo, v, nz), (xo, v, -524.), (nx1, 7.6, -524.)], None, 'sppanel'); b.wall((xo, zo), (xo, -524.)).face(0, 29.6, v - 1.5, v, 0, 'sppanel'); b.quad([(nx1, 6.1, nz), (xo, v - 1.5, nz), (xo, v - 1.5, -524.), (nx1, 6.1, -524.)], (0, -1, 0), 'spmetal', ao=.7); b.quad([(nx1, 6.1, -524.), (xo, v - 1.5, -524.), (xo, v, -524.), (nx1, 7.6, -524.)], (0, 0, 1), 'sppanel'); b.quad([(can[0][0], .85, zo), (can[0][0], .85, nz), (can[0][0], 2.35, nz), (can[0][0], 2.35, zo)], (-1, 0, 0), 'sppanel')
    b.extrude(rect(nx0, -501., -2171., -481.), g0 - 2, 14.4, M, 'roofwhite')
    # --- the smaller glazed tower on 200 South
    cx, cz = -2101.4, -130.7; g = -4.7; Wt = 6; f = 8.4 - 13.2; T = 14.65
    for y in ((f + 6.6), (f + 11.), (f + 15.4)): ring(b, cx, cz, 5.95, y - .35, y + .15, .9, W, 24)
    n = 12 if far else 24; e = .08 if far else .04
    for k in range(n): a = 2 * math.pi * (k + .5) / n; (strip if far else lambda b, x, z, p, q, r, m: b.bar(p, q, r, m))(b, cx, cz, (cx + 5.6 * math.cos(a), f + 6.6, cz + 5.6 * math.sin(a)), (cx + 5.6 * math.cos(a), f + 15.4, cz + 5.6 * math.sin(a)), e, 'spsteel')
    for y in ([f + 6.6 + 4.4 / 4 * k for k in (1, 2, 3, 5, 6, 7)] if not far else []): ring(b, cx, cz, 5.64, y - e, y + e, .08, 'spsteel', 24)
    for k in range(8):
        a = math.pi * (k + .5) / 4; P = lambda q, y, r=5.1: (cx + r * math.cos(q), y, cz + r * math.sin(q)); d = .28; far or b.bar(P(a, f), P(a, f + 18.6), .13, 'spsteel')
        for s in (0, 1): (not far) and b.bar(P(a + (d if s else 0), f + .2), P(a + (0 if s else d), f + 6.4), .06, 'spsteel'); (not far) and b.bar(P(a, f + 6.6 + 4.4 * s), P(a + 2 * d, f + 11. + 4.4 * s), .06, 'spsteel')
        strip(b, cx, cz, P(a + d / 2, f), P(a + d / 2, f + 18.6), .24, 'spsteel') if far else b.bar(P(a + d, f), P(a + d, f + 18.6), .1, 'spsteel')
    b.lathe(cx, cz, [(4.2, f - .5), (4.2, f + 6.4)], W, 16, pat=Pat(1.65, 3.4, .06, 1.59, .1, 3.3, .1, 0, 1, 2, room=3, **{**SP, 'lit': .8})); b.lathe(cx, cz, [(4.2, f + 15.4), (4.2, f + 18.6)], W, 16, pat=Pat(1.65, 1.6, .04, 1.61, .04, 1.56, .06, 0, 1, 1, **SP)); ring(b, cx, cz, 6.3, f + 18.5, f + 19.2, 5., W, 24); b.top(circle(cx, cz, 6.3, 8 if b.lod else 20), T - .3, 'roofwhite')
    roundtext(b, cx, cz, 5.98, math.radians(90), 'SALT PALACE', f + 6.75, .8, 'spsign', 1.05); roundtext(b, cx, cz, 5.98, math.radians(90), 'CALVIN L. RAMPTON CONVENTION CENTER', f + 6.2, .42, 'spsign', .95)

# Seen: Salt Lake City, Utah (2021) - 006, 116, 211, 256, 257, 372-374 (CC BY-SA 4.0)
mat('abbrick', (.33, .305, .255), .9, 'plaster', 2.4, course=.1, block=.32, joint=.010, js=.4, grime=.3, alt=(.31, .28, .225), var=.25); mat('abband', (.21, .195, .175), .5, 'metal', 3., course=40., block=2.35, joint=.02, js=.4, grime=.2); mat('abconc', (.36, .34, .30), .85, 'concrete', 3., course=2.4, block=3., joint=.015, js=.35, grime=.5); mat('abletter', (.17, .155, .125), .5, 'metal', 2.); mat('abbronze', (.30, .20, .09), .4, 'metal', 2., metal=.5)
def abravanel(b):
    """A windowless brick wedge with one great sheet of glass towards the plaza; the arts centre's low triangle south of it."""
    M, C = 'abbrick', 'abconc'; b.m = M; b.small = .6; b.floodf = lambda x, y, z, n: (.35 if x > -2109 and z < -500 else .15) * math.exp(-abs(y - 2.) / 12.); H, X = 20.6, -2107.2; far = b.lod
    main = [(X, -545.4), (X, -450.5), (-2144.5, -450.5), (-2144.5, -497.), (-2156.5, -496.9), (-2156.5, -515.3), (-2138., -515.3), (-2134.7, -518.6)]
    for w in b.walls(main):
        if w.n[0] < .9: w.face(0, w.L, -3.4, H, 0, M); continue
        L = w.L; U = lambda s: L - s if w.p(0, 0)[2] > w.p(L, 0)[2] else s                        # s: metres from the north corner
        u0, u1 = sorted((U(1.1), U(41.))); w.face(0, u0, -.6, H, 0, M); w.face(u1, L, -.6, H, 0, M); w.face(u0, u1, 16.2, H, 0, M); w.face(u0, u1, 13.8, 16.2, 0, 'abband')
        d = 1.3; g = Pat(2.35, 2.76, .012, 2.338, .012, 2.748, .02, 0, 1, 1, fw=.012, frame=(.30, .36, .35), glass=(.36, .46, .46), mirror=.22, room=2, lit=1., cool=.05, blinds=0.)
        w.face(u0, u1, 0, 13.8, -d, 'dark', g, 17, 5); w.quad([(u0, 0, -d), (u0, 0, 0), (u0, 13.8, 0), (u0, 13.8, -d)], w.N(1, 0, 0), M, ao=.7); w.quad([(u1, 0, -d), (u1, 0, 0), (u1, 13.8, 0), (u1, 13.8, -d)], w.N(-1, 0, 0), M, ao=.7); w.quad([(u0, 13.8, -d), (u1, 13.8, -d), (u1, 13.8, 0), (u0, 13.8, 0)], (0, -1, 0), 'abband', ao=.6); w.quad([(u0, 0, -d), (u1, 0, -d), (u1, 0, 0), (u0, 0, 0)], (0, 1, 0), C)
        if not far:
            for k in range(1, 17): u = u0 + (u1 - u0) * k / 17; [w.box(u - .09, u + .09, 2.76 * j - .09, 2.76 * j + .09, -d, -d + .06, 'steel') for j in range(1, 5)]
        a, c = sorted((U(20.), U(27.2))); w.box(a, c, 0, 4.4, -d, -d + 1.2, 'abbronze', top='abbronze', front=False, always=True); w.face(a, c, 0, 2.3, -d + 1.2, 'abbronze', Pat(2.4, 2.3, .08, 2.32, .1, 2.2, .06, 0, 2, 1, fw=.06, frame=(.28, .19, .09), glass=(.4, .46, .44), mirror=.2, room=3, lit=1.), 3, 1); w.face(a, c, 2.3, 4.4, -d + 1.2, 'abbronze', Pat(2.4, 2.1, .08, 2.32, .1, 1.9, .06, 0, 1, 1, fw=.05, frame=(.28, .19, .09), glass=(.4, .46, .44), mirror=.2, room=2, lit=1.), 3, 1)
        w.text('Maurice Abravanel Hall', U(9.8), 17.25, 1.0, 0, .08, 'abletter', weight='normal')
    b.top(main, H - .35, 'roofwhite'); b.parapet(main, H - .35, .35, .4, 'spwhite'); b.moulding(main, H - .1, [(0, 0), (.05, 0), (.05, .12), (0, .12)], 'spwhite')
    ann = [(-2158.3, -541.), (-2135.2, -518.4), (-2138., -515.3), (-2156.6, -515.3), (-2159.8, -518.4), (-2159.8, -535.2), (-2158.3, -535.2)]; b.extrude(ann, -3.4, 9.6, M, 'roofwhite')
    b.extrude([(-2156.6, -497.), (-2144.5, -497.), (-2144.5, -450.5), (-2108., -450.5), (-2108., -435.7), (-2156.6, -435.7)], -4.4, 4.6, M, 'roofwhite')
    # Utah Museum of Contemporary Art: brick over a concrete base that stands in the sunken plaza
    tri = [(-2102., -497.), (-2040.4, -435.7), (-2102., -435.7)]
    for w in b.walls(tri):
        if w.n[0] < .5: w.face(0, w.L, -3.8, 4.6, 0, M); continue
        L = w.L; U = lambda s: L - s if w.p(0, 0)[0] > w.p(L, 0)[0] else s; w.face(0, L, -3.8, 1.1, .12, C); w.quad([(0, 1.1, 0), (L, 1.1, 0), (L, 1.1, .12), (0, 1.1, .12)], (0, 1, 0), C); gal = Pat(2.4, 2., .03, 2.37, 0, 1.95, .05, 0, 1, 1, frame=(.05, .05, .05), fw=.04, glass=(.36, .42, .42), mirror=.2, lit=.5)
        w.holes(0, L, 1.1, 4.6, [Hole(U(31.5), 1.1, 31., 2., 0, 2.6, gal, back='dark'), Hole(U(58.), 1.1, 16., 2., 0, 2.6, gal, back='dark')], M)
    b.top(tri, 4.55, 'roofwhite'); b.moulding(tri, 4.45, [(0, 0), (.05, 0), (.05, .15), (0, .15)], 'spwhite')

LANDMARKS = [
    dict(id='salt_palace', name='Salt Palace Convention Center', at=(-2125., -330.), ground=1313.2, fn=saltpalace, flood=(.95, .95, 1.), skip=[33149360], refs=[(-2036, -330, 1311.6), (-2036, -290, 1311.2)], outline=[rect(-2105, -334, -2052, -216), rect(-2105, -416, -2052, -336), rect(-2483, -492, -2170, -390), rect(-2220, -480, -2106, -135), rect(-2235, -553, -2170, -480), circle(-2050.1, -330.7, 8, 12), circle(-2050.4, -390.5, 9.5, 12), circle(-2101.4, -130.7, 5.5, 8)]),
    dict(id='abravanel_hall', name='Abravanel Hall', at=(-2107., -490.), ground=1313.4, fn=abravanel, flood=(1., .9, .72), skip=[152356335], refs=[(-2090, -520, 1313.4)], outline=[rect(-2143, -514, -2108, -452), rect(-2155, -496, -2109, -437), [(-2108, -543), (-2108, -516), (-2133, -517)], [(-2101, -495), (-2042, -437), (-2101, -437)]]),
]
