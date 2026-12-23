# City Creek Center, 2012: brick shops with cream stone trim, two glazed barrel roofs and the glass bridge over Main Street
from kit import *
mat('ccbrick', (.30, .165, .10), .85, 'brick', 1.2, grime=.2); mat('cccream', (.44, .40, .325), .75, 'concrete', 3., course=.9, block=1.8, joint=.012, js=.3, grime=.25); mat('ccbronze', (.055, .046, .038), .45, 'metal', 2.); mat('ccgreen', (.16, .30, .285), .3, 'metal', 3., course=1.5, block=1.5, joint=.04, js=.4); mat('ccbeam', (.31, .285, .245), .55, 'metal', 3., course=9., block=3.1, joint=.02); mat('ccrib', (.33, .34, .34), .45, 'metal', 2.)
GR = dict(glass=(.36, .60, .58), mirror=.30, frame=(.07, .085, .085), cool=.2, blinds=0.)
SHOP = Pat(6.0, 6.2, .55, 5.45, .25, 5.6, .5, 0, 3, 2, room=3, lit=.95, cool=.15, blinds=0., glass=(.60, .60, .56), mirror=.16, frame=(.06, .05, .045), fw=.09)
def front(b, w, u0, u1, H, blank=False):
    """One brick front: shops, two storeys of triple windows between cream bands, a cornice."""
    C, K = 'cccream', 'ccbrick'; L = u1 - u0
    if L < 1.5: w.face(u0, u1, 0, H, 0, K); return
    w.face(u0, u1, 0, 6.6, 0, C, None if blank or L < 5 else SHOP, max(1, round(L / 6.)) if not blank and L >= 5 else None); w.box(u0, u1, 6.4, 7.3, 0, .22, C)
    n = max(1, round(L / 6.)); m = L / n; top = H - 1.7; F = (top - 7.3) / 2
    if blank or L < 5: w.face(u0, u1, 7.3, top, 0, K)
    else:
        w.face(u0, u1, 7.3, top, 0, K, Pat(m, F, .9, m - .9, .75, F - 1.05, .35, 0, 3, 2, room=0, lit=.35, cool=.3, blinds=.4, glass=(.42, .62, .60), mirror=.22, frame=(.20, .215, .20), fw=.10, cap=.3, capc=(.44, .40, .325)), n, 2)
        w.box(u0, u1, 7.3 + F - .5, 7.3 + F + .1, 0, .18, C)
        if not b.lod:
            for k in range(n):
                for v in (7.3, 7.3 + F): c = u0 + (k + .5) * m; [w.box(c + s * (m / 2 - .72) - .16, c + s * (m / 2 - .72) + .16, v + .6, v + F - .9, 0, .10, C) for s in (-1, 1)]; w.box(c - m / 2 + .56, c + m / 2 - .56, v + .5, v + .76, 0, .16, C)
    w.box(u0, u1, top, top + .5, 0, .25, C); w.box(u0, u1, top + .5, H + .0, 0, .55, C, always=True)
def block(b, P, H=20.4, skip=()):
    P = cw(P)
    for w in b.walls(P):
        mx, mz = w.p(w.L / 2, 0)[0], w.p(w.L / 2, 0)[2]; front(b, w, 0, w.L, H + .9, any(x0 < mx < x1 and z0 < mz < z1 for x0, z0, x1, z1 in skip))
    b.top(P, H, 'roofwhite'); b.parapet(P, H, .9, .35, 'cccream')
def arch(t, a=9.4, y0=12., h=14.7, n=2.6):
    x = -math.cos(t * math.pi); x = math.copysign(abs(x) ** .8, x); return x * a, y0 + h * max(0., 1 - abs(x) ** n) ** (1 / n)
def vault(b, N, S, ends):
    m = 6 if b.lod else 10; lerp = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); R = 12.4; yc = 26.6 - R
    G = Pat(1.75, 1.75, .04, 1.71, .04, 1.71, .03, 0, 1, 1, room=2, lit=1., **{**GR, 'mirror': .42, 'glass': (.30, .48, .56), 'cool': .1}, fw=.05)
    row = lambda k: [(lambda p, x: (p[0], yc + math.sqrt(max(0, R * R - x * x)), p[1]))(lerp(N[k], S[k], j / m), (j / m - .5) * 18.8) for j in range(m + 1)]; u = 0.
    for k in range(len(N) - 1):
        A, B_ = row(k), row(k + 1); l = math.dist(A[m // 2], B_[m // 2])
        for j in range(m): b.quad([A[j], A[j + 1], B_[j + 1], B_[j]], (0, 1, 0), 'ccbronze', G, [(u, j * 19.5 / m), (u, (j + 1) * 19.5 / m), (u + l, (j + 1) * 19.5 / m), (u + l, j * 19.5 / m)])
        u += l
        for t in ([0] if b.lod else [0, .5]):
            Q = [tuple(p + (q - p) * t for p, q in zip(a, c)) for a, c in zip(A, B_)]; [b.bar((Q[j][0], Q[j][1] + .12, Q[j][2]), (Q[j + 1][0], Q[j + 1][1] + .12, Q[j + 1][2]), .16, 'ccrib') for j in range(m)]
    for (n, s, out), deep in ends:                                          # the great arched windows at the ends
        c = lerp(n, s, .5); d = (s[0] - n[0], s[1] - n[1]); l = math.hypot(*d); d = (d[0] / l, d[1] / l); q = 9 if b.lod else 18; pt = lambda x, y, o: (c[0] + d[0] * x + out[0] * o, y, c[1] + d[1] * x + out[1] * o); a = l / 2 + .1
        I = [arch(j / q, a - 1.0, 12., 13.6) for j in range(q + 1)]; O = [arch(j / q, a, 12., 14.9) for j in range(q + 1)]; I = [(I[0][0], 0.)] + I + [(I[-1][0], 0.)]; O = [(O[0][0], 0.)] + O + [(O[-1][0], 0.)]
        w = b.wall((n[0], n[1]), (s[0], s[1]), 0); f = w if w.n[0] * out[0] + w.n[1] * out[1] > 0 else b.wall((s[0], s[1]), (n[0], n[1]), 0); g = 1 if f is w else -1
        ring = [((l / 2 + x if (f.p(1, 0)[0] - f.p(0, 0)[0]) * d[0] + (f.p(1, 0)[2] - f.p(0, 0)[2]) * d[1] > 0 else l / 2 - x), y) for x, y in I]
        f.poly(ring if sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(ring, ring[1:] + ring[:1])) > 0 else ring[::-1], .0, 'ccbronze', (), Pat(2.0, 2.3, .03, 1.97, .03, 2.27, .05, 0, 1, 1, room=2, lit=1., fw=.05, **{**GR, 'mirror': .4, 'glass': (.42, .58, .62), 'cool': .1}))
        for j in range(len(I) - 1):
            i0, i1, o0, o1 = I[j], I[j + 1], O[j], O[j + 1]; b.quad([pt(*i0, deep), pt(*i1, deep), pt(*o1, deep), pt(*o0, deep)], (out[0], 0, out[1]), 'ccbronze'); mid = ((o0[0] + o1[0]) / 2, (o0[1] + o1[1]) / 2)
            nx, ny = o0[1] - o1[1], o1[0] - o0[0]; ny, nx = (ny, nx) if ny * (mid[1] - 10) + nx * mid[0] >= 0 else (-ny, -nx); k = lambda s_: (d[0] * nx * s_, ny * s_, d[1] * nx * s_)
            b.quad([pt(*o0, -.6), pt(*o1, -.6), pt(*o1, deep), pt(*o0, deep)], k(1), 'ccbronze'); b.quad([pt(*i0, 0), pt(*i1, 0), pt(*i1, deep), pt(*i0, deep)], k(-1), 'ccbronze')
            if not b.lod and 0 < j < len(I) - 2: b.quad([pt(i0[0] * .5 + o0[0] * .5, i0[1] * .5 + o0[1] * .5, deep + .18), pt(i1[0] * .5 + o1[0] * .5, i1[1] * .5 + o1[1] * .5, deep + .18), pt(*o1, deep + .18), pt(*o0, deep + .18)], (out[0], 0, out[1]), 'ccbronze')
def creek(b):
    b.m = 'cccream'; b.small = .7; b.floodf = lambda x, y, z, n: .22 * max(0., 1 - y / 26.)
    NW = [(-1798.6, -444.2), (-1804.4, -444.8), (-1829.8, -446.7), (-1851.2, -450.1), (-1871.9, -454.), (-1880., -455.3), (-1881.1, -464.4), (-1884.6, -471.8), (-1892.4, -479.1), (-1892.6, -497.6), (-1884.4, -497.7), (-1884.4, -502.), (-1870.2, -501.9), (-1870.6, -484.6), (-1868.5, -484.6), (-1868.6, -471.6), (-1843.2, -470.9), (-1843.2, -467.), (-1819.1, -465.8), (-1819.1, -461.7), (-1799.2, -462.)]
    SW = [(-1866., -413.5), (-1858.2, -413.5), (-1858.1, -411.4), (-1844.3, -409.), (-1829.9, -410.2), (-1798.6, -410.6), (-1798.5, -425.6), (-1805.1, -426.2), (-1835.3, -429.4), (-1857.8, -433.), (-1875.4, -436.6), (-1884.1, -439.), (-1890.3, -433.6), (-1885.3, -423.6), (-1885.7, -396.4), (-1863.9, -395.5), (-1863.9, -400.1), (-1865.5, -400.1)]
    SE = [(-1658.7, -408.7), (-1669.7, -390.4), (-1688.2, -390.4), (-1688.1, -400.), (-1732.2, -400.2), (-1732.1, -387.6), (-1759.7, -387.6), (-1758.6, -426.2), (-1733.1, -425.2), (-1719.7, -424.2), (-1694.9, -421.9), (-1679.7, -419.9), (-1665., -418.2)]
    NE = [(-1758.2, -460.9), (-1759.3, -460.7), (-1759.2, -443.3), (-1723.4, -443.4), (-1721.8, -466.3), (-1702., -464.7), (-1703.9, -442.1), (-1681.7, -438.), (-1674.8, -437.1), (-1669.8, -439.7), (-1670., -471.2), (-1758.4, -471.2)]
    inside = [(-1798, -458, -1886, -424)]; for_ = [(-1871., -456., -1805., -443.), (-1874., -437., -1805.2, -425.), (-1752., -446., -1684., -436.), (-1752., -426.5, -1684., -418.), (-1724., -467., -1701., -444.)]
    for P in (NW, SW, SE, NE): block(b, P, 20.5, for_)
    # the department store north of the shops: lower, long, cream stone with brick panels
    M = [(-1760.4, -525.4), (-1760.3, -498.2), (-1760.2, -475.9), (-1758.4, -475.9), (-1758.4, -471.2), (-1670., -471.2), (-1670., -524.9)]; Mp = Pat(8., 8.4, 1.1, 6.9, 1.4, 7.2, .5, 0, 2, 3, room=0, lit=.4, **{**GR, 'cool': .3})
    for w in b.walls(M): w.face(0, w.L, 0, 6.6, 0, 'cccream', SHOP if w.L > 12 else None); w.box(0, w.L, 6.4, 7.2, 0, .25, 'cccream'); w.face(0, w.L, 7.2, 16.6, 0, 'cccream', like(Mp, 8., 9.4) if w.L > 12 else None); w.box(0, w.L, 16.6, 17.9, 0, .5, 'cccream', always=True)
    b.top(M, 17.1, 'roofwhite'); b.parapet(M, 17.1, .8, .35, 'cccream'); b.extrude(rect(-1740, -494, -1705, -471.2), 17.1, 22.7, 'cccream', 'roofwhite'); b.extrude(rect(-1705, -494, -1683, -471.2), 17.1, 24.7, 'cccream', 'roofwhite'); b.extrude(rect(-1683, -500, -1670, -471.2), 17.1, 20.4, 'cccream', 'roofwhite')
    # roofs of glass
    WN = [(-1804.4, -444.8), (-1829.8, -446.7), (-1851.2, -450.1), (-1871.9, -454.)]; WS = [(-1805.1, -426.2), (-1829.8, -428.8), (-1853.6, -432.3), (-1875.4, -436.6)]; e = lambda p, q: (lambda l: ((p[0] - q[0]) / l, (p[1] - q[1]) / l))(math.dist(p, q))
    vault(b, [(-1799.6, -444.3)] + WN + [(-1876.6, -454.9)], [(-1799.6, -425.7)] + WS + [(-1879.6, -437.5)], [(((-1799.6, -444.3), (-1799.6, -425.7), (1, 0)), 1.3), (((-1876.6, -454.9), (-1879.8, -437.5), e((-1876, -446), (-1866, -444.4))), 1.3)])
    EN = [(-1752.5, -443.4), (-1723.4, -443.2), (-1703.9, -442.1), (-1681.7, -438.)]; ES = [(-1752.7, -426.1), (-1721., -424.4), (-1701., -422.6), (-1684.1, -420.5)]
    vault(b, [(-1758.2, -443.4)] + EN + [(-1677.6, -437.4)], [(-1758.2, -426.1)] + ES + [(-1680., -419.9)], [(((-1758.2, -443.4), (-1758.2, -426.1), (-1, 0)), 1.3), (((-1677.6, -437.4), (-1680., -419.9), e((-1678.8, -428.6), (-1689., -430))), 1.3)])
    b.quad([(-1723.4, 20.4, -443.4), (-1721.8, 20.4, -466.3), (-1702., 20.4, -464.7), (-1703.9, 20.4, -442.1)], (0, 1, 0), 'ccbronze', Pat(1.75, 1.75, .04, 1.71, .04, 1.71, .03, 0, 1, 1, room=2, lit=1., **{**GR, 'mirror': .42}), [(0, 0), (0, 23), (20, 23), (20, 0)])
    # the bridge
    xa, xb, za, zb = -1798.2, -1758.6, -439.7, -430.3; c = -1779.; bw = Pat(1.6, 1.75, .02, 1.58, .02, 1.73, .03, 0, 1, 1, fw=.03, room=2, lit=1., **{**GR, 'glass': (.52, .74, .70), 'mirror': .40, 'cool': .6}); n = 14
    y = lambda x: 5.3 + .55 * (1 - ((x - c) / 20.) ** 2)
    for z, m, o in ((za, -1, -1), (zb, 1, 1)):
        for k in range(n):
            x0, x1 = xa + (xb - xa) * k / n, xa + (xb - xa) * (k + 1) / n; b.quad([(x0, y(x0) - .55, z - m * .6), (x1, y(x1) - .55, z - m * .6), (x1, y(x1), z), (x0, y(x0), z)], (0, -.4, m), 'ccbeam'); b.quad([(x0, y(x0), z), (x1, y(x1), z), (x1, y(x1) + 1.35, z), (x0, y(x0) + 1.35, z)], (0, 0, m), 'ccbeam')
        w = b.side(xa, za, xb, zb, 'n' if m < 0 else 's'); mid = w.L / 2; w.face(0, w.L, 6.6, 11.35, -.05, 'ccbronze', bw); w.box(0, w.L, 11.25, 11.5, -.1, .12, 'ccbronze', always=True); w.face(mid - 4.6, mid + 4.6, 6.9, 12.0, .9, 'ccbronze', bw); w.box(mid - 4.7, mid + 4.7, 11.9, 12.2, -.2, 1.05, 'ccbronze', always=True, bottom=True); w.box(mid - 4.6, mid + 4.6, 6.7, 6.95, 0, .95, 'ccbronze', bottom=True)
        for s in (-1, 1): w.quad([(mid + s * 4.6, 6.9, 0), (mid + s * 4.6, 6.9, .9), (mid + s * 4.6, 12., .9), (mid + s * 4.6, 12., 0)], w.N(s, 0, 0), 'ccbronze')
        if not b.lod: w.y0 += 5.95; w.text('CITY  CREEK', mid, .1, .72, .02, .10, 'ccbronze'); w.y0 -= 5.95
    for k in range(n): x0, x1 = xa + (xb - xa) * k / n, xa + (xb - xa) * (k + 1) / n; b.quad([(x0, y(x0) - .55, za + .6), (x1, y(x1) - .55, za + .6), (x1, y(x1) - .55, zb - .6), (x0, y(x0) - .55, zb - .6)], (0, -1, 0), 'ccbeam')
    rf = Pat(1.6, 1.6, .03, 1.57, .03, 1.57, .03, 0, 1, 1, fw=.03, room=2, lit=1., **{**GR, 'mirror': .4}); [b.quad([(x0, h, za - g), (x1, h, za - g), (x1, h, zb + g), (x0, h, zb + g)], (0, 1, 0), 'ccbronze', rf, [(0, 0), (x1 - x0, 0), (x1 - x0, zb - za), (0, zb - za)]) for x0, x1, h, g in ((xa, xb, 11.5, 0), (c - 4.6 + .5, c + 4.6 + .5, 12.2, .9))]
    # the green glass canopy round the western court
    k = 6 if b.lod else 14; pt = lambda t, r: (-1897.5 + r * math.cos(t), -457.5 + r * math.sin(t))
    for i in range(k):
        t0, t1 = -1.05 + 2.15 * i / k, -1.05 + 2.15 * (i + 1) / k; p0, p1, q0, q1 = pt(t0, 16.2), pt(t1, 16.2), pt(t0, 20.5), pt(t1, 20.5); [b.quad([(p0[0], h + .3, p0[1]), (p1[0], h + .3, p1[1]), (q1[0], h, q1[1]), (q0[0], h, q0[1])], (0, s, 0), 'ccgreen') for h, s in ((10.6, 1), (10.4, -1))]; b.quad([(p0[0], 10.6, p0[1]), (p1[0], 10.6, p1[1]), (p1[0], 11.0, p1[1]), (p0[0], 11.0, p0[1])], (-math.cos(t0), 0, -math.sin(t0)), 'ccbronze')
        if i % 3 == 1 and not b.lod: r = pt(t0, 17.4); b.lathe(r[0], r[1], [(.22, 0), (.22, 10.5)], 'ccbronze', 8)
LANDMARKS = []
