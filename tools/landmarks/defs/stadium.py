# Rice-Eccles Stadium. The rows of the bowl are the level lines of the lidar surface: every row is level, runs round the bowl, and is cut by the outlines
# (rim, notches, entrances) that OSM and the aerial photo show. Pitch from the aerial photo, south end from OSM + lidar + the 2021 photo (Commons), press tower from photos.
from kit import *
import kit, evidence as ev, numpy as np
from scipy import ndimage as ndi
from shapely.geometry import LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely.prepared import prep
G0 = 1414.
mat('retread', (.235, .225, .21), .9, 'concrete', 3., grime=.55); mat('rebench', (.29, .29, .287), .45, 'metal', 3., course=.8, block=1.1, joint=.02, js=.12, alt=(.36, .19, .18), var=.05, grime=.3); mat('rechair', (.29, .030, .036), .5, 'plaster', 3., course=.8, block=.52, joint=.07, js=.75, alt=(.30, .03, .035), var=.4, grime=.2)
mat('refar', (.33, .325, .315), .8, 'concrete', 3., course=.8, block=60., joint=.26, js=.45); mat('refarred', (.27, .055, .055), .8, 'concrete', 3., course=.8, block=60., joint=.26, js=.45)
mat('reunder', (.58, .60, .62), .6, 'metal', 3., course=.8, block=60., joint=.07, js=.4, grime=.3); mat('reconc', (.33, .315, .285), .9, 'concrete', 3., course=2.4, block=6., joint=.02, js=.3, grime=.7); mat('recmu', (.31, .27, .215), .9, 'concrete', 3., course=.2, block=.4, joint=.012, js=.35, var=.3, alt=(.27, .235, .185))
mat('rered', (.150, .045, .031), .85, 'concrete', 3., course=.8, block=1.5, joint=.01, js=.25, alt=(.136, .040, .027), var=.4, grime=.25); mat('rewhite', (.62, .62, .605), .5, 'metal', 3., grime=.3); mat('reU', (.42, .43, .44), .45, 'metal', 3.); mat('repanel', (.46, .46, .46), .5, 'metal', 3., course=1.0, block=6., joint=.02, js=.35); mat('regrey', (.27, .28, .29), .5, 'metal', 3., course=1.5, block=3., joint=.03, js=.3)
mat('regrass', (.020, .060, .027), .9, 'grass', 3.); mat('regrassl', (.029, .084, .036), .9, 'grass', 3.); mat('resurr', (.016, .050, .026), .9, 'grass', 3.); mat('reend', (.33, .018, .024), .85, 'grass', 3.); mat('reline', (.50, .52, .48), .85, 'grass', 3.); mat('rered2', (.36, .018, .03), .5, 'plaster', 3., grime=.2); mat('reletter', (.62, .61, .59), .5, 'none', 9.)
mat('screen', (.012, .012, .014), .3, 'metal', 3., course=3., block=4., joint=.02); mat('reglass', (.02, .03, .032), .12, 'metal', 3., course=2.6, block=1.6, joint=.05, js=.0, metal=.4); mat('resoffit', (.33, .17, .08), .6, 'wood', 1.6); mat('relamp', (.60, .62, .64), .25, 'metal', 3., course=.55, block=.55, joint=.1, js=.7); mat('rebanner', (.30, .02, .028), .7, 'plaster', 3., grime=.3)

# ---------------------------------------------------------------- outlines (x, z), read from OSM and the aerial photo
AX = 1784.25; mir = lambda P: [(2 * AX - x, z) for x, z in P]
OUT = [(1697.4, 529.5), (1697.4, 411.), (1695., 399.5), (1697.5, 391.), (1704.8, 378.), (1716.6, 385.4), (1731.2, 370.8), (1736.8, 378.6), (1746.5, 374.), (1752., 372.4), (1759., 371.5), (1810., 371.5), (1818., 372.8), (1822.5, 374.6), (1831.8, 379.6), (1837.4, 370.9), (1851.6, 387.), (1864.2, 378.), (1867.4, 383.5), (1872., 394.), (1874.6, 405.), (1875.9, 414.),
       (1876.3, 524.), (1874.6, 537.), (1870., 550.), (1863.4, 561.5), (1851.8, 575.), (1846., 569.6), (1831.6, 577.2), (1829., 570.6), (1813.6, 574.4), (1812.4, 569.3), (1756.1, 569.3), (1754.9, 574.4), (1740.6, 570.4), (1738., 577.), (1723.4, 569.2), (1717., 576.8), (1704.2, 562.), (1698.8, 551.), (1695., 537.), (1694., 530.)]
ARC = [(1733.4, 541.4), (1740.7, 549.), (1748., 553.2), (1756.1, 555.6)]; FRONT = [(1745.3, 533.6), (1750., 538.6), (1755., 540.9), (1760.3, 541.6)]
INN = [(1749.2, 523.2), (1749.2, 414.8), (1741.6, 414.8), (1742.5, 409.7), (1748.4, 412.4), (1750.3, 410.3), (1752.5, 407.), (1755., 404.6), (1760., 403.2), (1808.5, 403.2), (1813.5, 404.6), (1816., 407.), (1817.7, 410.), (1819.3, 413.5), (1819.3, 523.2), (1826., 523.2), (1825.4, 528.), (1823.2, 533.6)] + mir(ARC) + ARC[::-1] + [(1745.3, 533.6), (1743.1, 528.), (1742.5, 523.2)]
RED = [rect(1700, 428.4, 1727, 509.6), rect(1727, 432.3, 1750, 506.3), rect(1841.4, 428.4, 1868.6, 495.), rect(1818, 431.8, 1841.4, 491.2), [(1748.5, 550), (1820, 550), (1817.5, 567.5), (1813.2, 568), (1813, 572), (1755.5, 572), (1755.3, 568), (1751, 567.5)]]
VOM = [(1727., z, 3.) for z in (416.75, 431.75, 447., 462.75, 477.25, 492.75, 507.75, 523.2)] + [(1841.4, z, 3.) for z in (416.25, 431.25, 446.5, 462.25, 476.75, 492.25, 507.5, 522.75)] + [(1763.3, 381.2, 3.), (1784.5, 381.2, 4.4), (1805.3, 381.2, 3.)] + \
      [(x, z, 3.) for x, z in ((1747.2, 384.), (1736.7, 391.3), (1729.3, 402.3), (1821., 384.3), (1832., 391.3), (1839., 402.4), (1730.3, 535.8), (1724.7, 551.8), (1734.4, 561.8), (1745.5, 566.3), (1838.3, 535.3), (1845.3, 552.), (1835.2, 562.), (1823., 566.5))]

NR = 8; N1 = NR + 1      # sectors in a corner, rays of a corner
class Bowl:
    """Rays from the pitch outward; on each of them the distance of every row's edge, from the lidar."""
    def __init__(s):
        s.reg0 = Polygon(OUT, [INN]).buffer(0); C = dict(nw=(1764., 424.), ne=(1804.5, 424.), se=(1804.5, 516.), sw=(1764., 516.)); s.C = C; n = NR
        s.ray = []; add = lambda c, a: s.ray.append((C[c], (math.cos(a), math.sin(a)))); q = math.pi / 2
        for c, a0 in (('nw', math.pi), ('ne', 1.5 * math.pi), ('se', 2 * math.pi), ('sw', 2.5 * math.pi)): [add(c, a0 + q * i / n) for i in range(n + 1)]
        X0, Z0 = 1680., 360.; d = ev.grid('dsm', X0, Z0, 1890., 610.) - G0; x = X0 + .25 + .5 * np.arange(d.shape[1]); z = Z0 + .25 + .5 * np.arange(d.shape[0]); XX, ZZ = np.meshgrid(x, z)
        ok = shapely.contains_xy(s.reg0.buffer(-1.2), XX, ZZ); s.d = d.copy(); s.clean = ok.copy()
        for cx, cz, w in VOM: ok &= np.hypot(XX - cx, ZZ - cz) > 3.6
        for r in ((1690, 424, 1705.5, 515), (1864.5, 424, 1874.5, 439.5), (1864.5, 462, 1874.5, 477), (1864.5, 500, 1874.5, 515), (1836., 374, 1849, 386), (1720, 374, 1733, 387)): ok &= ~((XX > r[0]) & (XX < r[2]) & (ZZ > r[1]) & (ZZ < r[3]))
        s.ok = ok; d = np.where(ok, d, np.nan); at = lambda X, Z: d[np.clip(((np.asarray(Z) - Z0) * 2).astype(int), 0, d.shape[0] - 1), np.clip(((np.asarray(X) - X0) * 2).astype(int), 0, d.shape[1] - 1)]
        S = np.arange(10., 118., .5); s.prof = []
        for j, (o, u) in enumerate(s.ray):
            i = j % (n + 1); L = []
            if i in (0, n):                                                 # a straight stand: the middle value along its whole length
                other = {0: 'swnenwne', 1: 'nwnesesw'}; c = ('nw', 'ne', 'se', 'sw')[j // (n + 1)]; e = C[c]; m = [k for k in C if k != c and abs((C[k][0] - e[0]) * u[0] + (C[k][1] - e[1]) * u[1]) < 1][0]; f = C[m]
                for t in np.linspace(.04, .96, 60): L.append(at(e[0] + (f[0] - e[0]) * t + u[0] * S, e[1] + (f[1] - e[1]) * t + u[1] * S))
            else:
                a = math.atan2(u[1], u[0])
                for t in np.linspace(-.05, .05, 9): L.append(at(o[0] + math.cos(a + t) * S, o[1] + math.sin(a + t) * S))
            with np.errstate(all='ignore'):
                import warnings; warnings.simplefilter('ignore'); h = np.nanmedian(np.array(L), 0)
            g = ~np.isnan(h); sg, hg = S[g], np.maximum.accumulate(ndi.uniform_filter1d(h[g], 3)); hg = hg + np.arange(len(hg)) * 1e-5
            a0 = (hg[8] - hg[0]) / (sg[8] - sg[0]); a1 = min(.62, max(.45, (hg[-3] - hg[-19]) / (sg[-3] - sg[-19]))); s.prof.append((np.r_[sg[0] - 30, sg, sg[-1] + 40], np.r_[hg[0] - 30 * max(a0, .3), hg, hg[-1] + 40 * a1]))
        # the row heights: 0.8 m deep on the straight stands (mean of west and east)
        w, e = s.prof[0], s.prof[2 * n + 1]; dd = np.arange(66) * .8 + .4; h = (np.interp(1764. - 1749.2 + dd, *w) + np.interp(1819.3 - 1804.5 + dd, *e)) / 2; h = h[h < 23.75]; rise = np.gradient(h); s.Y = np.r_[h - .16, 24.5]; nose = np.r_[h - rise / 2, 24.05]
        s.K = len(s.Y); s.R = np.array([np.interp(nose, p[1], p[0]) for p in s.prof]); J = len(s.ray); s.J = J
        for c in range(4): k = c * (n + 1); q = s.R[k:k + n + 1]; s.R[k + 1:k + n] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        s.R = np.maximum.accumulate(s.R + np.arange(s.K) * 1e-4, 1); s.o = np.array([r[0] for r in s.ray]); s.u = np.array([r[1] for r in s.ray])
        s.vom = [s.rect(*v) for v in VOM]; s.reg = s.reg0.difference(unary_union([Polygon(v['p']) for v in s.vom]))
    def P(s, j, r): j %= s.J; return (s.o[j][0] + s.u[j][0] * r, s.o[j][1] + s.u[j][1] * r)
    def loc(s, x, z):
        """Sector and the row edges' distances in the direction of a point, and its own distance."""
        W, E, N, S = x < 1764., x > 1804.5, z < 424., z > 516.; q = 0 if W and N else 1 if E and N else 2 if E and S else 3 if W and S else None
        if q is None:
            if W: return s.R[0], 1764. - x, (-1., 0.)
            if E: return s.R[2 * N1], x - 1804.5, (1., 0.)
            if N: return s.R[NR], 424. - z, (0., -1.)
            return s.R[3 * N1 - 1], z - 516., (0., 1.)
        o = s.o[q * N1]; dx, dz = x - o[0], z - o[1]; r = math.hypot(dx, dz) or 1e-6; a = (math.atan2(dz, dx) - math.pi * (1 + q / 2)) % (2 * math.pi); D = math.pi / 2 / NR; i = min(NR - 1, int(a / D)) if a < math.pi else 0; f = a - i * D
        R0, R1 = s.R[q * N1 + i], s.R[q * N1 + i + 1]; return R0 * R1 * math.sin(D) / (R0 * math.sin(f) + R1 * math.sin(D - f)), r, (dx / r, dz / r)
    def H(s, x, z): R, r, _ = s.loc(x, z); return float(np.interp(r, R, s.Y)) if r > R[0] else float(s.Y[0] + (r - R[0]) * .42)
    def rect(s, x, z, w):
        _, _, u = s.loc(x, z); t = (-u[1], u[0]); h, l = w / 2 + .1, 2.1; p = [(x + u[0] * a + t[0] * b, z + u[1] * a + t[1] * b) for a, b in ((-l, -h), (-l, h), (l, h), (l, -h))]; return dict(p=p, u=u, t=t, w=w, c=(x, z))
_B = []
def bowl():
    if not _B: _B.append(Bowl())
    return _B[0]
def cg(x, z): return (kit.city_ground(x, z) or 0.) + (kit._G[3] - G0 if kit._G else 0.)
def cgb(x, z):
    """The city's ground between its 2 m points (they lie in the middle of their cells, CityQuery.base)."""
    x0, z0 = math.floor((x - 1) / 2) * 2 + 1, math.floor((z - 1) / 2) * 2 + 1; f, g = (x - x0) / 2, (z - z0) / 2; return (cg(x0, z0) * (1 - f) + cg(x0 + 2, z0) * f) * (1 - g) + (cg(x0, z0 + 2) * (1 - f) + cg(x0 + 2, z0 + 2) * f) * g
def drawn():
    """The city's ground as it is drawn (public/city/ground.bin, read as src/city/ground.ts does): its triangles are up to 14 m wide in here and
    stand up to 1.4 m above the measured ground at the foot of the east stand. Highest value over each square metre, above G0; x 1690.., z 368.."""
    B = bowl()
    if hasattr(B, 'D'): return B.D
    X, Z = np.arange(1690, 1880) + .5, np.arange(368, 580) + .5; D = np.full((len(Z), len(X)), -99.)
    try:
        import sys; sys.path.append(os.path.dirname(os.path.abspath(kit.__file__)) + '/../city'); import groundbin; q = groundbin.read(os.path.dirname(os.path.dirname(kit.OUT))); x, z, h, I = q['x'], q['z'], q['y'], q['tri']
        near = (x > 1660) & (x < 1910) & (z > 340) & (z < 610); y = {i: cgb(x[i], z[i]) + h[i] for i in np.unique(I[near[I].any(1)])}
        for t in I[near[I].any(1)]:
            (x0, x1, x2), (z0, z1, z2) = x[t], z[t]; q = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)
            if abs(q) < 1e-6: continue
            i0, i1, j0, j1 = [int(v) for v in (max(0, x[t].min() - 1691), min(len(X), x[t].max() - 1689), max(0, z[t].min() - 369), min(len(Z), z[t].max() - 367))]
            if i1 <= i0 or j1 <= j0: continue
            xx, zz = np.meshgrid(X[i0:i1], Z[j0:j1]); u = ((z1 - z2) * (xx - x2) + (x2 - x1) * (zz - z2)) / q; v = ((z2 - z0) * (xx - x2) + (x0 - x2) * (zz - z2)) / q; w = 1 - u - v; D[j0:j1, i0:i1] = np.maximum(D[j0:j1, i0:i1], np.where((u > -.02) & (v > -.02) & (w > -.02), u * y[t[0]] + v * y[t[1]] + w * y[t[2]], -99.))
    except (OSError, KeyError, ValueError) as e: print('  no drawn ground:', e)
    soft = np.array([[cgb(xx, zz) for xx in X] for zz in Z]); D = np.where(D < -90, soft, D)
    # and the coarse floor under the city (src/city/far.ts: every 60 m, so far below the ground), which cuts through the hollow of the bowl
    import re
    try: drop = float(re.search(r'city\.base\(x, z\) - ([\d.]+)', open(os.path.dirname(kit.__file__) + '/../../src/city/far.ts', encoding='utf8').read()).group(1))
    except (OSError, AttributeError): drop = 3.5
    try: hol = [(*h[:4], h[4] + kit._G[3] - G0) for h in json.load(open(os.path.dirname(os.path.dirname(kit.OUT)) + '/city.json', encoding='utf8')).get('hollows', [])]
    except (OSError, IndexError): hol = []
    far_y = lambda x, z: min([cgb(x, z)] + [h[4] for h in hol if h[0] - 60 < x < h[2] + 60 and h[1] - 60 < z < h[3] + 60])     # as in far.ts
    fx, fz = (kit._G[1], kit._G[2]) if kit._G else (-2120., -930.)
    for j, zz in enumerate(Z):
        for i, xx in enumerate(X):
            a, c = (xx - fx) / 60, (zz - fz) / 60; x0, z0 = fx + math.floor(a) * 60, fz + math.floor(c) * 60; a, c = a % 1, c % 1; h = lambda p, q: far_y(x0 + 60 * p, z0 + 60 * q)
            D[j, i] = max(D[j, i], (h(0, 0) + a * (h(1, 0) - h(0, 0)) + c * (h(0, 1) - h(0, 0)) if a + c <= 1 else h(1, 1) + (1 - a) * (h(0, 1) - h(1, 1)) + (1 - c) * (h(1, 0) - h(1, 1))) - drop)
    B.D = D; return B.D
def dg(x, z, wide=False):
    D = drawn()
    if wide:
        if not hasattr(bowl(), 'D3'): bowl().D3 = ndi.maximum_filter(D, 3)
        D = bowl().D3
    return float(ndi.map_coordinates(D, [[z - 368.5], [x - 1690.5]], order=1, mode='nearest')[0])
def lift():
    """The city's ground is a smoothed one and stands up to 1.1 m above the lowest rows in the north-east and east. There the rows go up with it, gently;
    where the ground lies low enough this is nothing (so it goes by itself once the ground is baked lower)."""
    B = bowl()
    if hasattr(B, 'L'): return B.L
    x = np.arange(1690, 1880.); z = np.arange(368, 580.); a = np.zeros((len(z), len(x)))
    for i, zz in enumerate(z):
        for j, xx in enumerate(x):
            if INP.contains(Point(xx, zz)): continue
            R, r, _ = B.loc(xx, zz); k = int(np.searchsorted(R, r)) - 1; a[i, j] = max(0., dg(xx, zz) + .22 - B.Y[max(0, min(k, B.K - 1))]) if OUTP.contains(Point(xx, zz)) else 0.
    B.L = ndi.gaussian_filter(ndi.maximum_filter(a, 5), 2.); return B.L
OUTP, INP = Polygon(OUT), Polygon(INN).buffer(-1.5)
def dy(x, z):
    L = lift(); i, j = z - 368, x - 1690; return float(ndi.map_coordinates(L, [[i], [j]], order=1, mode='nearest')[0]) if L.max() > .01 else 0.
def HL(x, z): return bowl().H(x, z) + dy(x, z)

# ---------------------------------------------------------------- aisles
def aisles():
    B = bowl()
    if hasattr(B, 'A'): return B.A
    up = [[(1697, z), (1727, z)] for z in (419., 428.6, 443.7, 459., 479.5, 494.7, 510., 521.)] + [[(1877, z), (1841.4, z)] for z in (418.8, 428.4, 443.7, 459., 479.5, 495.2, 510., 520.5)]
    lo = [[(1727, z), (1750, z)] for z in (415.3, 432.6, 447.6, 462.9, 476.2, 491.2, 506.4, 523.)] + [[(1841.4, z), (1818, z)] for z in (415.3, 431.9, 447., 462.5, 476., 491.4, 506.4, 523.)]
    lo += [[(x, 371), (x, 404)] for x in (1764.4, 1784.5, 1805.)]; so = [[(x, 555), (x, 570)] for x in (1767.3, 1778.6, 1789.9, 1801.2)]; e = [(1756.4, 555.), (1755.4, 575.)]; so += [e, mir(e)]
    for v in B.vom[19:]:
        (cx, cz), u, t = v['c'], v['u'], v['t']; s = 1. if (t[1] > 0) == (cz < 470) else -1.; f = lambda a, o: (cx + u[0] * a + t[0] * o * s, cz + u[1] * a + t[1] * o * s); up.append([f(40, 2.1), f(-2, 2.1)]); lo.append([f(-2, 0.), f(-34, 0.)])
    B.A = (up, lo, so); return B.A

def rows(b):
    B = bowl(); K, J = B.K, B.J; reg = B.reg if not b.lod else B.reg0; pr = prep(reg); up, lo, so = aisles(); Y = B.Y; red = [prep(Polygon(p)) for p in RED]; isred = lambda x, z: any(q.contains(Point(x, z)) for q in red); L = lift()
    bench = prep(reg.buffer(.3)); br = reg.buffer(-.3).difference(unary_union([LineString(a).buffer(.6, cap_style='flat') for a in up + lo + so]))
    parts = lambda g, t: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == t and not q.is_empty]
    ks = list(range(K)) if not b.lod else [0, 10, 22, 34, 46, 56, K - 1]
    for j in range(J):
        i = (j + 1) % J; straight = j % N1 == NR; u = B.u[j] if straight else B.u[j] + B.u[i]; u = u / np.hypot(*u); redu = unary_union([Polygon(p) for p in RED]) if b.lod else None
        for a_, k in enumerate(ks):
            k2 = ks[a_ + 1] if a_ + 1 < len(ks) else None; r = lambda q, k: B.R[q][k] if k is not None else B.R[q][K - 1] + 16.
            A, C, D, E = np.array(B.P(j, r(j, k))), np.array(B.P(i, r(i, k))), np.array(B.P(i, r(i, k2))), np.array(B.P(j, r(j, k2)))
            if not reg.intersects(Polygon([A, C, D, E])): continue
            ln = np.hypot(*(C - A)); m = max(dy(*(A + (C - A) * f)) for f in np.linspace(0, 1, 5)) if L.max() > .01 else 0.; n = max(1, round(ln / (13.4 if ln < 60 else 31.))) if m > .08 and straight else 1; u0 = (j % N1) * 9.
            for s in range(n):
                f0, f1 = s / n, (s + 1) / n; a, c, d, e = A + (C - A) * f0, A + (C - A) * f1, E + (D - E) * f0, E + (D - E) * f1; d, e = e, d; P = Polygon([a, c, d, e]); uu = lambda p: u0 + float(np.dot(np.asarray(p) - A, (C - A) / ln)); q0, q1 = u0 + ln * f0, u0 + ln * f1
                if b.lod:                                                   # far off: a plane of many rows with their shadow lines
                    y = lambda p, base=(a, k, k2): B.H(*p) + dy(*p) if k2 is not None else 24.5
                    for g, mt in ((P.intersection(reg).difference(redu), 'refar'), (P.intersection(reg).intersection(redu), 'refarred')):
                        for q in parts(g, 'Polygon') if g.geom_type != 'GeometryCollection' else [w for w in g.geoms if w.geom_type == 'Polygon']:
                            if q.area < .6: continue
                            tr, vs = triangulate(list(q.exterior.coords)[:-1]); hh = [y(p) for p in vs]; r0 = B.R[j][k]; b.fan([(p[0], h, p[1]) for p, h in zip(vs, hh)], tr, (-u[0] * .43, .9, -u[1] * .43), mt if k2 is not None else 'reconc', None, [(uu(p), float(np.interp(h, Y, np.arange(K))) * .8) for p, h in zip(vs, hh)])
                    continue
                t = lambda p: Y[k] + dy(*p)
                if pr.contains(P): b.quad([(a[0], t(a), a[1]), (c[0], t(c), c[1]), (d[0], t(d), d[1]), (e[0], t(e), e[1])], (0, 1, 0), 'retread', None, None, [1., 1., .72, .72])
                else:
                    for q in parts(P.intersection(reg), 'Polygon'):
                        if q.area > .02: tr, vs = triangulate(list(q.exterior.coords)[:-1]); b.fan([(p[0], t(p), p[1]) for p in vs], tr, (0, 1, 0), 'retread', None, None, .9)
                if k:
                    for q in parts(LineString([a, c]).intersection(reg), 'LineString'):
                        p, w = q.coords[0], q.coords[-1]
                        if q.length > .05: b.quad([(p[0], Y[k - 1] + dy(*p), p[1]), (w[0], Y[k - 1] + dy(*w), w[1]), (w[0], t(w), w[1]), (p[0], t(p), p[1])], (-u[0], 0, -u[1]), 'retread', None, [(uu(p), 0), (uu(w), 0), (uu(w), .4), (uu(p), .4)], [.62, .62, .9, .9])
                if k < K - 1:
                    o = u * .36
                    for q in parts(LineString([a + o, c + o]).intersection(br), 'LineString'):
                        if q.length < 1.: continue
                        p, w = np.array(q.coords[0]), np.array(q.coords[-1]); y0 = Y[k] + dy(*((p + w) / 2)); V = k * .8 + .06; U0, U1 = uu(p), uu(w); z = lambda s_, o_, y_: (s_[0] + u[0] * o_, y0 + y_, s_[1] + u[1] * o_); rd = isred(*((p + w) / 2)); mt = 'rechair' if rd else 'rebench'; dp = .40 if rd else .28; th = .10 if rd else .07
                        rd or b.quad([z(p, 0, .43 - th), z(w, 0, .43 - th), z(w, 0, .43), z(p, 0, .43)], (-u[0], 0, -u[1]), mt, None, [(U0, V), (U1, V), (U1, V + .1), (U0, V + .1)], .85); b.quad([z(p, 0, .43), z(w, 0, .43), z(w, dp, .43), z(p, dp, .43)], (0, 1, 0), mt, None, [(U0, V + .1), (U1, V + .1), (U1, V + .4), (U0, V + .4)])
                        if rd: [b.quad([z(p, .40, .43), z(w, .40, .43), z(w, .46, .84), z(p, .46, .84)], (-u[0] * g, 0., -u[1] * g), mt, None, [(U0, V + .2), (U1, V + .2), (U1, V + .6), (U0, V + .6)]) for g in (1, -1)]

# ---------------------------------------------------------------- floor and pitch
FL = -2.90; FX0, FX1, GN, GS = 1759.6, 1808.2, 423.6, 515.04; CX = 1783.9
def flat_text(b, txt, cx, cz, w, h, y, mt, turn=0, font='DejaVu Serif', stretch=True):
    """Letters lying on the ground: w x h metres, their tops to the north, turned by turn quarter turns to the right."""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    t = TextPath((0, 0), txt, size=10, prop=FontProperties(family=font, weight='bold')); P = [Polygon(q).buffer(0) for q in t.to_polygons(closed_only=True) if len(q) > 3]; P = [p.simplify(.12) for p in P if p.area > .01]; P.sort(key=lambda p: -p.area); out = []
    for p in P:
        for i, q in enumerate(out):
            if q.contains(p.representative_point()): out[i] = q.difference(p); break
        else: out.append(p)
    x0, y0, x1, y1 = MultiPolygon([g for q in out for g in getattr(q, 'geoms', [q])]).bounds; sx, sy = w / (x1 - x0), h / (y1 - y0); c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][turn % 4]
    f = lambda p: (lambda u, v: (cx + u * c - v * s, cz + u * s + v * c))((p[0] - (x0 + x1) / 2) * sx, -(p[1] - (y0 + y1) / 2) * sy)
    for q in out:
        for g in getattr(q, 'geoms', [q]): b.top([f(p) for p in g.exterior.coords[:-1]], y, mt, [[f(p) for p in h_.coords[:-1]] for h_ in g.interiors])
def pitch(b):
    B = bowl(); far = b.lod
    # the whole floor of the bowl; along the east wall and in the north-east the city's ground comes up, and the floor goes with it
    base = Polygon(INN).difference(Polygon(ARC + mir(ARC)[::-1])); need = lambda x, z: max(FL, dg(x, z, True) + .07); cells = []; low = []
    for x in range(1740, 1828, 4 if not far else 8):
        for z in range(400, 548, 4 if not far else 12):
            st = (4, 4) if not far else (8, 12); c = Polygon(rect(x, z, x + st[0], z + st[1])).intersection(base)
            if c.is_empty: continue
            hi = max(need(xx, zz) for xx in range(x, x + st[0] + 1, 2) for zz in range(z, z + st[1] + 1, 2)) > FL + .005 and not (FX0 - 3 < x and x + st[0] < FX1 + 3 and 412 < z < 526)
            (cells if hi else low).append(c)
    for g in getattr(unary_union(low), 'geoms', [unary_union(low)]): b.top(list(g.exterior.coords)[:-1], FL, 'resurr', [list(i.coords)[:-1] for i in g.interiors])
    fine = unary_union(cells).difference(Polygon(rect(1757.7, 412.6, 1810., 525.9)))      # nothing of it under the pitch, which has its own surface
    if not fine.is_empty:
        for x in range(1740, 1828, 2 if not far else 4):
            for z in range(400, 548, 2 if not far else 12):
                c = Polygon(rect(x, z, x + (2 if not far else 4), z + (2 if not far else 12))).intersection(fine)
                for q in getattr(c, 'geoms', [c]):
                    if q.geom_type == 'Polygon' and q.area > .02: tr, vs = triangulate(list(q.exterior.coords)[:-1]); b.fan([(p[0], need(*p), p[1]) for p in vs], tr, (0, 1, 0), 'resurr')
    n0 = len(b.P); y = FL + .02
    gx, gz = [1757.4 + 4.23 * i for i in range(1, 9)] + [1794., 1797.5, 1801., 1804., 1806.2, 1808.2], [414.8, 417.8, 420.8] + [GN + 4.572 * i for i in range(0, 20)]
    def R(x0, z0, x1, z1, m, d=0.):                                          # in the north-east, where the ground comes up, in pieces that can follow it
        if far: return b.top(rect(x0, z0, x1, z1), y + d, m)
        zs = [z0] + [v for v in gz if z0 + .4 < v < z1 - .4] + [z1]
        for a, c in zip(zs, zs[1:]):
            xs = [x0] + [v for v in gx if x0 + .4 < v < x1 - .4 and (a < 423 or v > 1793)] + [x1]; [b.top(rect(e, a, f, c), y + d, m) for e, f in zip(xs, xs[1:])]
    def drape():
        for i in range(n0, len(b.P)): p = b.P[i]; b.P[i] = (p[0], p[1] + need(p[0], p[2]) - FL, p[2])
    [R(*q, 'reend') for q in ((1757.4, 412.3, 1810.3, GN), (1757.4, GS, 1810.3, 526.2), (1757.4, GN, FX0, 441.6), (1757.4, 497., FX0, GS), (FX1, GN, 1810.3, 441.6), (FX1, 497., 1810.3, GS))]                                 # red all round; white along the coaching boxes
    for x0, x1 in ((1757.4, FX0), (FX1, 1810.3)): R(x0, 441.6, x1, 497., 'reline', .015)
    n = 20
    for i in range(n): R(FX0, GN + i * 4.572, FX1, GN + (i + 1) * 4.572, 'regrassl' if i % 2 == 0 else 'regrass', .02)
    flat_text(b, 'UTES', 1783.9, 419., 28.6, 5.6, y + .05, 'reletter'); flat_text(b, 'UTAH', 1783.9, 519.6, 28.6, 5.6, y + .05, 'reletter', 2)
    if far: return drape()
    l = .11; D = .05
    for z in (414.05, 524.6): R(FX0, z - .15, FX1, z + .15, 'reline', D)
    for x in (FX0, FX1):
        for z0, z1 in ((414., 441.6), (497., 524.6)): R(x - .15, z0, x + .15, z1, 'reline', D)
    for i in range(n + 1): z = GN + i * 4.572; R(FX0, z - l, FX1, z + l, 'reline', D)
    for hx in (CX - 6.2, CX + 6.2):                                         # hash marks, every yard
        for i in range(101):
            if i % 5: z = GN + i * .9144; R(hx - .32, z - .05, hx + .32, z + .05, 'reline', D)
    for i, s in enumerate(('10', '20', '30', '40', '50', '40', '30', '20', '10')):   # the numbers stand with their feet to the side line
        z = GN + (i + 1) * 9.144
        for x, t in ((1766.7, 1), (1800.9, 3)):
            for q, c in enumerate(s): flat_text(b, c, x, z + (.95 if (q == 1) == (t == 1) else -.95), 1.25, 1.9, y + D, 'reletter', t, 'DejaVu Sans')
    for x0, x1 in ((1755.6, 1757.2), (1810.5, 1812.1)):                       # coaching boxes: slanting dashes, and the outer line
        for k in range(28): z = 442.4 + k * 1.95; b.top([(x0, z + .9), (x0, z + 1.15), (x1, z + .25), (x1, z)], y + D, 'reline')
    for x in (1752.3,): b.top(rect(x - .06, 441.6, x + .06, 497), y, 'reline'); [b.top(rect(x, z - .06, 1757.4, z + .06), y, 'reline') for z in (441.6, 497.)]
    zs = np.linspace(441.6, 497., 21); [b.top(rect(1815.34, a, 1815.46, c), y + D, 'reline') for a, c in zip(zs, zs[1:])]; [b.top(rect(a, z - .06, a + 1.29, z + .06), y + D, 'reline') for z in (441.6, 497.) for a in (1810.3, 1811.59, 1812.88, 1814.17)]
    # the two Us locked into each other, lying on their side: white edge, red strokes
    U = lambda x0, x1, z0, z1: LineString([(x1, z0), (x0 + 1.3, z0), (x0, z0 + 1.3), (x0, z1 - 1.3), (x0 + 1.3, z1), (x1, z1)]); u1, u2 = U(1781.6, 1788.2, 465., 470.9), U(1779., 1785.4, 467.9, 473.9); S_ = lambda u, w, e: unary_union([u.buffer(w, cap_style='flat', join_style='mitre')] + [Polygon(rect(u.coords[k][0] - .55 - e, u.coords[k][1] - 1.15 - e, u.coords[k][0] + .55 + e, u.coords[k][1] + 1.15 + e)) for k in (0, -1)])
    def lay(g, h, m):
        for q in getattr(g, 'geoms', [g]): b.top(list(q.exterior.coords)[:-1], h, m, [list(i.coords)[:-1] for i in q.interiors])
    lay(unary_union([S_(u1, .95, .42), S_(u2, .95, .42)]), y + D + .01, 'reletter'); lay(unary_union([S_(u1, .52, 0.), S_(u2, .52, 0.)]), y + D + .02, 'reend')
    for x, z, s in ((1795.2, 446.2, 1), (1773., 492.2, -1)):                  # two small shields, plain: whose marks they are the sources do not show clearly
        sh = Polygon([(x - 3. * s, z), (x - 1.8 * s, z - 1.9), (x + 2.6 * s, z - 2.6), (x + 2.9 * s, z), (x + 2.6 * s, z + 2.6), (x - 1.8 * s, z + 1.9)]); lay(sh, y + D + .01, 'reletter'); lay(sh.buffer(-.42), y + D + .02, 'reend')
    drape()
    for z, s in ((413.2, 1), (525.4, -1)):                                    # goal posts
        g = z - s * .9; b.lathe(CX, g, [(.32, FL), (.32, FL + 2.)], 'rered2', 8); b.lathe(CX, g, [(.12, FL + 2.), (.12, FL + 2.6)], 'rewhite', 6); b.bar((CX, FL + 2.5, g), (CX, FL + 3.05, z), .09, 'rewhite'); b.bar((CX - 2.82, FL + 3.05, z), (CX + 2.82, FL + 3.05, z), .08, 'rewhite')
        for e in (-2.82, 2.82): b.bar((CX + e, FL + 3.05, z), (CX + e, FL + 12.2, z), .05, 'rewhite')

# ---------------------------------------------------------------- edges, rails, entrances
def rail(b, pts, h=1.07, step=3.6, mt='rewhite', bars=(1., .55), post=.035):
    """A railing along points (x, y, z): flat bars and posts, seen from both sides."""
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        if L < .1: continue
        m = ((z1 - z0) / L, 0., -(x1 - x0) / L)
        for f in bars:
            for s in (1, -1): b.quad([(x0, y0 + h * f - .035, z0), (x1, y1 + h * f - .035, z1), (x1, y1 + h * f + .035, z1), (x0, y0 + h * f + .035, z0)], (m[0] * s, 0, m[2] * s), mt)
        n = max(1, round(L / step))
        for i in range(n):
            f = i / n; x, y, z = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z0 + (z1 - z0) * f; b.quad([(x - post, y, z - post), (x + post, y, z + post), (x + post, y + h, z + post), (x - post, y + h, z - post)], (.7, 0, -.7), mt); b.quad([(x - post, y, z - post), (x + post, y, z + post), (x + post, y + h, z + post), (x - post, y + h, z - post)], (-.7, 0, .7), mt)
def dense(P, step, closed=False):
    out = []; Q = P + P[:1] if closed else P
    for a, c in zip(Q, Q[1:]): n = max(1, round(math.dist(a, c) / step)); out += [(a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n) for i in range(n)]
    return out + [Q[-1]]
def curb(b, pts, down, up, mt='reconc', t=.18, inner=True):
    """An upright rim along points (x, y, z): outer face, inner face, top; the outside is on the right hand going along."""
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        if L < .05: continue
        n = (-(z1 - z0) / L, 0., (x1 - x0) / L); i = lambda x, y, z: (x - n[0] * t, y, z - n[2] * t); lo = (lambda y: down) if isinstance(down, float) and down < -2.5 else (lambda y: y + down)
        b.quad([(x0, lo(y0), z0), (x1, lo(y1), z1), (x1, y1 + up, z1), (x0, y0 + up, z0)], n, mt, None, [(0, lo(y0)), (L, lo(y1)), (L, y1 + up), (0, y0 + up)])
        if inner and not b.lod: b.quad([i(x0, y0 - .3, z0), i(x1, y1 - .3, z1), i(x1, y1 + up, z1), i(x0, y0 + up, z0)], (-n[0], 0, -n[2]), mt); b.quad([(x0, y0 + up, z0), (x1, y1 + up, z1), i(x1, y1 + up, z1), i(x0, y0 + up, z0)], (0, 1, 0), mt)
WL = [(1751.8, 411.), (1753.9, 408.1), (1756.6, 406.2), (1760., 405.4), (1808.5, 405.4), (1812.8, 406.5), (1815.4, 409.), (1817.2, 412.4), (1819.3, 414.2)]; WI = INN[5:14]
def edges(b):
    B = bowl(); P3 = lambda P: [(x, HL(x, z), z) for x, z in P]; far = b.lod
    # the rim, going round so that the outside lies on the right hand
    o = OUT; 
    side = lambda a, c: Polygon(OUT).contains(Point((a[0] + c[0]) / 2 + (c[1] - a[1]) * .01, (a[1] + c[1]) / 2 - (c[0] - a[0]) * .01)); o = o if side(o[2], o[3]) else o[::-1]
    for a, c in zip(o, o[1:] + o[:1]):
        mid = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
        if mid[1] > 569 and 1755 < mid[0] < 1813.5: continue
        for q in ([dense([a, c], 9. if not far else 30.)]):
            pt = P3([(x + (AX - x) * .002, z + (470 - z) * .002) for x, z in q]); curb(b, pt, -1.15, .22, 'rewhite')
            if far: continue
            north = mid[1] < 379.5 and 1737 < mid[0] < 1832; tower = mid[0] < 1700 and 409 < mid[1] < 531
            if tower:
                a_, c_ = [p for p in pt if p[2] <= 426], [p for p in pt if p[2] >= 513]; [rail(b, w) for w in (a_, c_) if len(w) > 1]
            else: rail(b, pt, 3. if north else 1.15, 3.4, bars=(1., .5) if north else (1., .55))
    # the front: wall to the pitch, coping rail; a red board along the west side (photo of 2021), plain concrete elsewhere
    w = [(1749.2, 523.2), (1749.2, 414.8)]; e = [(1819.3, 414.2), (1819.3, 523.2), (1826., 523.2), (1825.4, 528.), (1823.2, 533.6)]; sw = [(1745.3, 533.6), (1743.1, 528.), (1742.5, 523.2), (1749.2, 523.2)]
    for q, m in ((w, 'reconc'), (e, 'reconc'), (sw, 'reconc'), ([(1749.2, 414.8), (1741.6, 414.8), (1742.5, 409.7), (1748.4, 412.4), (1751.8, 411.)], 'reconc')):
        pt = P3(dense(q, 9.)); pt = pt[::-1] if not side_ok(pt) else pt; curb(b, pt, -3.2, .12, m)
        if not far: rail(b, [(x, y + .12, z) for x, y, z in pt], .95, bars=(1.,))
    b.quad([(1749.23, -2.95, 414.9), (1749.23, -2.95, 523.1), (1749.23, -1.32, 523.1), (1749.23, -1.32, 414.9)], (1, 0, 0), 'rebanner')
    # the walk at the foot of the north stand
    wy = lambda x, z: max(-1.9, dg(x, z, True) + .10); g = Polygon(WL + WI[::-1]).buffer(0)
    for q in getattr(g, 'geoms', [g]):
        for x in range(1748, 1822, 4 if not far else 16):
            for r in getattr(q.intersection(Polygon(rect(x, 400, x + (4 if not far else 16), 416))), 'geoms', [q.intersection(Polygon(rect(x, 400, x + (4 if not far else 16), 416)))]):
                if r.geom_type == 'Polygon' and r.area > .05: tr, vs = triangulate(list(r.exterior.coords)[:-1]); b.fan([(p[0], wy(*p), p[1]) for p in vs], tr, (0, 1, 0), 'retread')
    pt = [(x, wy(x, z), z) for x, z in dense(WL, 8.)]; pt = pt if side_ok(pt) else pt[::-1]; curb(b, pt, -3.2, .15)
    if not far: rail(b, [(x, y + .15, z) for x, y, z in pt], .95, bars=(1.,)); rail(b, [(x, wy(x, z), z) for x, z in dense(WI, 8.)], .95, bars=(1.,))
    pt = P3(dense(WI, 6.)); pt = pt if side_ok(pt) else pt[::-1]; curb(b, pt, -1.3, 0., inner=False)
def side_ok(pt):
    """True if the pitch lies on the right hand (the outside of a front wall looks at the pitch)."""
    k = len(pt) // 2; a, c = pt[k - 1], pt[k]; m = (-(c[2] - a[2]), c[0] - a[0]); return m[0] * (AX - a[0]) + m[1] * (470 - a[2]) > 0
def entrances(b):
    B = bowl()
    if b.lod: return
    for v in B.vom:
        p = v['p']; u, t, w = v['u'], v['t'], v['w']; h = [HL(*q) for q in p]; y0 = min(h[0], h[1]) - .06; q = lambda i, y: (p[i][0], y, p[i][1]); up = .85; b.quad([q(0, y0), q(1, y0), q(2, y0), q(3, y0)], (0, 1, 0), 'retread', None, None, .8)
        for i, k, n in ((0, 3, t), (1, 2, (-t[0], -t[1])), (3, 2, (-u[0], -u[1]))):
            lo = min(h[i], h[k]) - .5; m = (n[0], 0, n[1]); b.quad([q(i, y0), q(k, y0), q(k, h[k] + up), q(i, h[i] + up)], m, 'reconc', None, None, [.6, .6, 1., 1.])
            o = lambda i, y: (p[i][0] - n[0] * .15, y, p[i][1] - n[1] * .15); b.quad([o(i, h[i] - .4), o(k, h[k] - .4), o(k, h[k] + up), o(i, h[i] + up)], (-n[0], 0, -n[1]), 'reconc'); b.quad([q(i, h[i] + up), q(k, h[k] + up), o(k, h[k] + up), o(i, h[i] + up)], (0, 1, 0), 'reconc')
        c = (np.array(p[2]) + np.array(p[3])) / 2 - np.array(u) * .03; W = Wall(b, (c[0] - t[0] * w / 2, c[1] - t[1] * w / 2), (c[0] + t[0] * w / 2, c[1] + t[1] * w / 2), y0)
        n = (-u[0], 0, -u[1]); z = lambda s, y, o=0.: (c[0] + t[0] * s - u[0] * o, y0 + y, c[1] + t[1] * s - u[1] * o); a = w / 2 - .25; b.quad([z(-a, 0), z(a, 0), z(a, 2.15), z(-a, 2.15)], n, 'dark'); b.quad([z(-a - .1, 2.2, .02), z(a + .1, 2.2, .02), z(a + .1, 2.85, .02), z(-a - .1, 2.85, .02)], n, 'rewhite')
    up, lo, so = aisles(); pr = prep(B.reg.buffer(-.4))                       # hand rails in the upper aisles and beside the south stand
    for a in up + so:
        d = LineString(a); pts = [d.interpolate(s) for s in np.arange(1., d.length, 3.9)]; pts = [(p.x, HL(p.x, p.y), p.y) for p in pts if pr.contains(p)]
        if len(pts) > 2: rail(b, pts[:1] + pts[1:-1:2] + pts[-1:], .92, 3.4, bars=(1.,))

# ---------------------------------------------------------------- the south end (2021)
def south(b):
    B = bowl(); far = b.lod; T = lambda poly, y, m='retread': b.top(poly, y, m); A, C = FRONT, ARC
    lp = lambda P, Q, f: [(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f) for p, q in zip(P, Q)]
    def strip(P, Q, y, m):
        for i in range(len(P) - 1): b.quad([(P[i][0], y, P[i][1]), (P[i + 1][0], y, P[i + 1][1]), (Q[i + 1][0], y, Q[i + 1][1]), (Q[i][0], y, Q[i][1])], (0, 1, 0), m)
    def wall(P, y0, y1, m, back=False, ao=None):                            # an upright face that looks to the pitch
        for a, c in zip(P, P[1:]):
            L = math.dist(a, c); n = ((a[1] - c[1]) / L, 0., (c[0] - a[0]) / L); n = n if n[0] * (AX - a[0]) + n[2] * (470 - a[1]) > 0 else (-n[0], 0., -n[2]); n = (-n[0], 0., -n[2]) if back else n
            b.quad([(a[0], y0, a[1]), (c[0], y0, c[1]), (c[0], y1, c[1]), (a[0], y1, a[1])], n, m, None, [(0, y0), (L, y0), (L, y1), (0, y1)], ao)
    for A, C in ((FRONT, ARC), (mir(FRONT), mir(ARC))):                      # both corners: red rows, a walk, a tier of loose seats and tables behind a low wall
        wall(A, -3.2, .35, 'reconc'); n = 7
        if not far: rail(b, [(x, .35, z) for x, z in A], .95)
        for k in range(n):
            f0, f1 = k * .063, (k + 1) * .063; y = .3 + k * .28; P, Q = lp(A, C, f0), lp(A, C, f1); strip(P, Q, y, 'retread'); k and wall(P, y - .28, y, 'retread', ao=.7)
            if not far:
                P, Q = lp(A, C, f0 + .026), lp(A, C, f0 + .054); wall(P, y + .33, y + .43, 'rechair'); strip(P, Q, y + .43, 'rechair'); wall(Q, y + .43, y + .84, 'rechair'); wall(Q, y + .43, y + .84, 'rechair', True)
        f = .441; strip(lp(A, C, f), lp(A, C, .60), 2.2, 'retread'); wall(lp(A, C, .60), 2.2, 4.75, 'reconc'); strip(lp(A, C, .60), lp(A, C, 1.0), 4.2, 'retread'); wall(lp(A, C, .61), 4.2, 4.75, 'reconc', True)
        if far: continue
        rail(b, [(x, 4.75, z) for x, z in lp(A, C, .605)], .5, bars=(1.,)); P, Q = lp(A, C, .70), lp(A, C, .735); wall(P, 4.53, 4.63, 'rechair'); strip(P, Q, 4.63, 'rechair'); wall(Q, 4.63, 5.04, 'rechair')
        for i in range(3):                                                  # partitions
            for g in (.25, .75): p, q = [(R[i][0] + (R[i + 1][0] - R[i][0]) * g, R[i][1] + (R[i + 1][1] - R[i][1]) * g) for R in (lp(A, C, .62), lp(A, C, .93))]; b.bar((p[0], 4.65, p[1]), (q[0], 4.65, q[1]), .07, 'reconc'); b.bar((p[0], 4.35, p[1]), (q[0], 4.35, q[1]), .07, 'reconc')
    # the middle: five terraces of silver seats between the corners, each behind a low wall, with cross walls and tables
    x0, x1 = 1760.3, 1808.2; Z = [541.6, 543.2, 545.9, 548.7, 551.2, 553.6, 555.6]; Y = [-.1, .9, 1.72, 2.6, 3.45, 4.25]
    wall([(x0, 541.6), (1777.3, 541.6)], -3.2, .5, 'reconc'); wall([(1791.2, 541.6), (x1, 541.6)], -3.2, .5, 'reconc')
    for k, y in enumerate(Y):
        T(rect(x0, Z[k], x1, Z[k + 1]), y); z = Z[k + 1]
        if k < 5: wall([(x0, z), (x1, z)], y, Y[k + 1] + .55, 'reconc'); wall([(x0, z + .2), (x1, z + .2)], Y[k + 1], Y[k + 1] + .55, 'reconc', True); b.quad([(x0, Y[k + 1] + .55, z), (x1, Y[k + 1] + .55, z), (x1, Y[k + 1] + .55, z + .2), (x0, Y[k + 1] + .55, z + .2)], (0, 1, 0), 'reconc')
        if far: continue
        for a, c in zip((1760.8, 1769.1, 1776.8, 1784.6, 1792.3, 1800.), (1767.6, 1775.4, 1783.2, 1790.9, 1798.7, 1807.7)):
            if k: b.box((a + c) / 2, y + .33, Z[k] + 1.1, c - a, .1, .38, 'rebench')
            if k: b.box(c + .65, y, Z[k] + .9, 1.1, .75, 1.1, 'rewhite')
    for x in (x0, x1):                                                       # the cheeks towards the corners
        s = 1 if x == x0 else -1
        for k, y in enumerate(Y): b.quad([(x, y - 1, Z[k]), (x, y - 1, Z[k + 1]), (x, y + .55, Z[k + 1]), (x, y + .55, Z[k])], (s, 0, 0), 'reconc'); b.quad([(x, y - 1, Z[k]), (x, y - 1, Z[k + 1]), (x, y + .55, Z[k + 1]), (x, y + .55, Z[k])], (-s, 0, 0), 'reconc')
    # field level: the gate in the middle with its red board, two stands of silver benches on the grass
    wall([(1777.3, 541.6), (1791.2, 541.6)], -3.2, -.4, 'reglass'); wall([(1776.6, 541.), (1791.9, 541.)], -.55, .75, 'rebanner'); b.quad([(1776.6, .75, 541.), (1791.9, .75, 541.), (1791.9, .75, 541.7), (1776.6, .75, 541.7)], (0, 1, 0), 'rebanner'); b.quad([(1776.6, -.55, 541.), (1791.9, -.55, 541.), (1791.9, -.55, 541.7), (1776.6, -.55, 541.7)], (0, -1, 0), 'rebanner')
    W = Wall(b, (1776.6, 541.), (1791.9, 541.)); W.text('UNIVERSITY OF UTAH', W.L / 2, -.2, .55, 0, .018, 'reletter', 'DejaVu Sans')
    for a, c in ((1760.6, 1777.1), (1791.4, 1808.)):
        n = 8 if not far else 2; d = 8.4 / n; h = 2.25 / n
        for k in range(n):
            z = 533. + k * d; y = -2.35 + k * h; b.quad([(a, y, z), (c, y, z), (c, y, z + d), (a, y, z + d)], (0, 1, 0), 'retread' if not far else 'refar'); b.quad([(a, y - (h if k else .5), z), (c, y - (h if k else .5), z), (c, y, z), (a, y, z)], (0, 0, -1), 'retread')
            if not far:
                for u, v in ((a + .1, (a + c) / 2 - .6), ((a + c) / 2 + .6, c - .1)): b.box((u + v) / 2, y + .33, z + .6, v - u, .1, .3, 'rebench')
        for x, s in ((a, -1), (c, 1)): b.tri([(x, -2.9, 533.), (x, -2.9, 541.4), (x, -.3, 541.4)], (s, 0, 0), 'steel')
        b.quad([(a, -2.75, 532.7), (c, -2.75, 532.7), (c, -1.85, 532.7), (a, -1.85, 532.7)], (0, 0, -1), 'rebanner'); W = Wall(b, (a, 532.7), (c, 532.7)); W.text('UTAH FOOTBALL', W.L / 2, -2.5, .42, 0, .018, 'reletter', 'DejaVu Sans')
    # under the edge of the upper stand: the clubs behind dark glass, a warm soffit, and the long red board
    arc = ARC + mir(ARC)[::-1]; back = [(x + (x - AX) * .012, z + 1.3) for x, z in arc]; wall(back, 4.2, 6., 'reglass'); 
    for i in range(len(arc) - 1): b.quad([(arc[i][0], 5.95, arc[i][1]), (arc[i + 1][0], 5.95, arc[i + 1][1]), (back[i + 1][0], 5.95, back[i + 1][1]), (back[i][0], 5.95, back[i][1])], (0, -1, 0), 'resoffit'); b.quad([(arc[i][0], 4.2, arc[i][1]), (arc[i + 1][0], 4.2, arc[i + 1][1]), (back[i + 1][0], 4.2, back[i + 1][1]), (back[i][0], 4.2, back[i][1])], (0, 1, 0), 'retread')
    board = [(x + (AX - x) * .004, z - .25) for x, z in arc]; wall(board, 5.85, 7.05, 'rered2'); wall(arc, 7., 7.35, 'reconc', True)
    for i in range(len(arc) - 1): b.quad([(board[i][0], 7.05, board[i][1]), (board[i + 1][0], 7.05, board[i + 1][1]), (arc[i + 1][0], 7.05, arc[i + 1][1]), (arc[i][0], 7.05, arc[i][1])], (0, 1, 0), 'rered2')
    W = Wall(b, board[3], board[4])
    for u in (W.L * .25, W.L * .77): W.text('RICE ECCLES STADIUM', u, 6.2, .55, 0, .018, 'reletter', 'DejaVu Sans')
    # the building: lounge glass over the last row, a pale curved block with two dark window bands, its roof the foot of the board
    fc = [(1756.3, 569.3), (1812.2, 569.3), (1813.9, 576.), (1817.3, 576.4), (1818.9, 586.5), (1806., 591.2), (1795., 593.3), (1783.5, 594.), (1772., 593.3), (1761., 591.), (1750.6, 586.8), (1752.3, 576.4), (1754.6, 576.)]; fc = cw(fc)
    for w in b.walls(fc, 6.3):
        if w.n[1] < -.9 and w.L > 40:                                        # to the pitch
            w.face(0, w.L, 6.1, 10.5, 0, 'repanel'); w.box(0, w.L, 9.3, 10.6, 0, .9, 'repanel', bottom=True)
            for a, c in ((6., 15.), (20.5, 35.5), (41., 50.)): w.face(a, c, 6.2, 8.9, .04, 'reconc', Pat(1.6, 2.7, .04, 1.56, .05, 2.6, .1, 0, 1, 1, glass=(.4, .5, .5), mirror=.3, lit=.6, room=3, frame=(.3, .3, .3)))
            continue
        g = Pat(1.7, 2.3, .03, 1.67, .0, 2.3, .12, 0, 1, 1, glass=(.3, .4, .42), mirror=.32, lit=.4, frame=(.16, .16, .17), fw=.04)
        for v0, v1, m, p in ((0., 1.3, 'repanel', None), (1.3, 3.6, 'repanel', g), (3.6, 5.6, 'repanel', None), (5.6, 7.9, 'repanel', g if w.n[1] > .5 else None), (7.9, 10.5, 'repanel', None)): w.face(0, w.L, v0, v1, 0, m, p)
        w.box(0, w.L, 9.3, 10.5, 0, .7, 'rewhite', always=True); w.box(0, w.L, 4.1, 4.7, 0, .5, 'rewhite')
    b.top(fc, 16.8, 'roofwhite'); b.parapet(fc, 16.8, .35, .3, 'rewhite')
    if not far: w = Wall(b, (1812.2, 569.3), (1756.3, 569.3)); rail(b, [(1757., 12.4, 566.4), (1779.5, 12.4, 566.4)], 1.05); rail(b, [(1789., 12.4, 566.4), (1811.5, 12.4, 566.4)], 1.05)
    T(rect(1756.6, 566.4, 1811.9, 569.4), 12.4); b.quad([(1756.6, 11.2, 566.4), (1811.9, 11.2, 566.4), (1811.9, 12.4, 566.4), (1756.6, 12.4, 566.4)], (0, 0, -1), 'reconc')
    for P in ([(1740.6, 570.4), (1754.9, 574.4), (1752.4, 579.), (1739.3, 575.4)],): [(b.extrude(Q, 6.3, 12.4, 'repanel', 'slab'), b.extrude(Q, 12.4, 13.3, 'repanel', None) if not far else 0) for Q in (P, mir(P))]
    # the board: dark screen to the pitch under a red head, grey back with the red block U and the red band (photo 148)
    bx0, bx1, bz0, bz1 = 1765.4, 1804., 573., 577.; b.extrude(rect(bx0, bz0, bx1, bz1), 16.8, 41.3, 'regrey', 'regrey')
    n = b.side(bx0, bz0, bx1, bz1, 'n'); s_ = b.side(bx0, bz0, bx1, bz1, 's'); n.box(0, n.L, 38.4, 41.45, 0, .35, 'rered2', always=True); n.box(.9, n.L - .9, 18.6, 38.2, 0, .3, 'screen', always=True); n.box(0, n.L, 16.8, 18.4, 0, .3, 'rered2', always=True); s_.box(0, s_.L, 37.6, 41.45, 0, .25, 'rered2', always=True)
    for d in 'ew': w = b.side(bx0, bz0, bx1, bz1, d); w.face(0, w.L, 37.6, 41.45, .1, 'rered2'); w.box(-.35, w.L + .3, 41.4, 41.5, -.1, .15, 'rered2')
    def blockU(w, c, h0, k, o0, o1, m):
        """The block U with its feet on top: k metres high."""
        a, s = k * .5, k * .26
        for e in (-1, 1): w.box(c + e * a * .62 - s / 2, c + e * a * .62 + s / 2, h0 + k * .2, h0 + k * .86, o0, o1, m, always=True); w.box(c + e * a * .66 - s * .8, c + e * a * .66 + s * .8, h0 + k * .83, h0 + k, o0, o1, m, always=True)
        r = [(-a * .62 - s / 2, .24), (-a * .62 - s / 2, .2), (-a * .42, .0), (a * .42, .0), (a * .62 + s / 2, .2), (a * .62 + s / 2, .24)]; w.poly([(c + u, h0 + v * k) for u, v in r], o1, m); w.edge([(c + u, h0 + v * k) for u, v in r], o0, o1, m)
    b.blockU = blockU
    blockU(s_, s_.L / 2, 21.3, 14.6, 0, .3, 'reletter'); blockU(s_, s_.L / 2, 21.95, 13.3, .3, .42, 'rered2'); s_.text('RICE-ECCLES STADIUM', s_.L / 2, 38.6, 1.75, .27, .288, 'reletter', 'DejaVu Serif')
    n.text('UNIVERSITY OF UTAH', n.L * .22, 39.5, .88, .36, .378, 'reletter', 'DejaVu Serif'); n.text('RICE-ECCLES STADIUM', n.L * .78, 39.5, .88, .36, .378, 'reletter', 'DejaVu Serif'); blockU(n, n.L / 2, 38.3, 4.6, .35, .5, 'reletter'); blockU(n, n.L / 2, 38.55, 4.1, .5, .58, 'rered2')
    # the wide curved deck round it
    arc = [(1702.7, 562.), (1705.9, 566.1), (1712.9, 573.7), (1723.2, 581.8), (1736.8, 589.7), (1751.9, 596.3), (1767.4, 600.5), (1783.5, 602.), (1802.6, 600.), (1820.9, 594.), (1829.4, 589.7), (1850.7, 575.3), (1857.9, 568.3), (1863.9, 560.5)]
    deck = cw(arc + [(1850., 560.), (1834., 565.), (1812., 567.), (1756., 567.), (1734., 565.), (1717., 558.)]); b.extrude(deck, -3., 6.3, 'reconc', 'slab')
    if not far: rail(b, [(x, 6.3, z) for x, z in arc[1:-1]], 1.1, 3.)

# ---------------------------------------------------------------- below the stands
def bar(b, a, c, r, m='rewhite'):
    """A square member without end faces."""
    a, c = np.array(a, float), np.array(c, float); d = c - a; d /= np.linalg.norm(d); e = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); e /= np.linalg.norm(e); f = np.cross(d, e)
    for u, v in ((e, f), (f, -e), (-e, -f), (-f, e)): p, q = u * r + v * r, u * r - v * r; b.quad([tuple(a + p), tuple(a + q), tuple(c + q), tuple(c + p)], tuple(u), m)
def under(b):
    B = bowl(); far = b.lod; J, K = B.J, B.K; pr = prep(B.reg0); Y = B.Y; seg = LineString(OUT + OUT[:1]); T = 1.25
    cache = {}
    def ray(o, u):
        """Where the block wall stands and where the rim is, from the pitch outward."""
        l = LineString([(o[0] + u[0] * 45, o[1] + u[1] * 45), (o[0] + u[0] * 125, o[1] + u[1] * 125)]); h = l.intersection(seg)
        r = 45 + min(l.project(p if p.geom_type == 'Point' else p.centroid) for p in getattr(h, 'geoms', [h])) if not h.is_empty else 90.
        q = lambda r: (o[0] + u[0] * r, o[1] + u[1] * r); top = HL(*q(r - .3)); g = cg(*q(r + 1)); yw = min(max(6.2, g + 5.2), top - 1.6); rr = np.arange(16., r, .4); hh = [HL(*q(v)) for v in rr]; return float(np.interp(yw, hh, rr)), r, q, g
    R = []                                                                  # stations round the bowl
    for j in range(J):
        if j % N1 == NR:
            i = (j + 1) % J; o0, o1 = B.o[j], B.o[i]; n = round(np.hypot(*(o1 - o0)) / 8.4)
            for k in range(n): R.append((tuple(o0 + (o1 - o0) * k / n), tuple(B.u[j]), j == 3 * N1 - 1))
        else: R.append((tuple(B.o[j]), tuple(B.u[j]), False))
    S = [(*ray(o, u), o, u, s) for o, u, s in R]; n = len(S)
    for i in range(n):
        a, c = S[i], S[(i + 1) % n]
        if a[6] or c[6]: continue                                          # the building stands there
        for f0, f1 in ((0, .5), (.5, 1.)) if not far else ((0, 1.),):
            P = [a[2](a[0] + (a[1] + 4 - a[0]) * f0), c[2](c[0] + (c[1] + 4 - c[0]) * f0), c[2](c[0] + (c[1] + 4 - c[0]) * f1), a[2](a[0] + (a[1] + 4 - a[0]) * f1)]; g = Polygon(P).buffer(0).intersection(B.reg0)
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type != 'Polygon' or q.area < .5: continue
                tr, vs = triangulate(list(q.exterior.coords)[:-1]); hh = [HL(*p) - T for p in vs]; b.fan([(p[0], h, p[1]) for p, h in zip(vs, hh)], tr, (0, -1, 0), 'reunder', None, [(float(np.dot((p[0] - 1784, p[1] - 470), (-a[5][1], a[5][0]))) + 100, float(np.dot((p[0] - 1784, p[1] - 470), a[5])) + 100) for p in vs], .8)
        p, q = a[2](a[0]), c[2](c[0]); L = math.dist(p, q); m = (-(q[1] - p[1]) / L, 0., (q[0] - p[0]) / L); m = m if m[0] * (p[0] - AX) + m[2] * (p[1] - 470) > 0 else (-m[0], 0., -m[2]); g0, g1 = min(cg(*p), a[3]) - 2, min(cg(*q), c[3]) - 2
        b.quad([(p[0], g0, p[1]), (q[0], g1, q[1]), (q[0], HL(*q) - T, q[1]), (p[0], HL(*p) - T, p[1])], m, 'recmu')
        if far and i % 3: continue
        rw, r, at, g, o, u, _ = a; r1 = r - 1.2
        if r1 - rw < 3: continue
        h = lambda v: HL(*at(v)) - T; p = lambda v, d=0.: (at(v)[0], h(v) - d, at(v)[1]); f = lambda v: (at(v)[0], cg(*at(v)) - .3, at(v)[1]); rm = rw + (r1 - rw) * .52
        bar(b, p(rw + .3, .3), p(rm, .3), .26, 'rewhite'); bar(b, p(rm, .3), p(r - .3, .3), .26, 'rewhite'); bar(b, f(r1), p(r1, .4), .2, 'rewhite')   # raking beam, columns
        if r1 - rw > 9: bar(b, f(rm), p(rm, .4), .18, 'rewhite')
        # purlins between the frames
        d = S[(i + 1) % n]
        if not far and r1 - rw > 9 and not d[6] and abs(d[1] - r) < 4:
            for e in (.52, .8): v0, v1 = rw + (r1 - rw) * e, d[0] + (d[1] - 1.2 - d[0]) * e; q = d[2](v1); bar(b, p(v0, .2), (q[0], HL(*q) - T - .2, q[1]), .13, 'rewhite')

# ---------------------------------------------------------------- press tower, stair tower, lights, boards
def lamps(b, x, y, z, w, h, to, legs):
    """A board of floodlights: middle x, z, foot y; to: the way it shines; legs: height of its frame."""
    l = math.hypot(*to); u = (to[0] / l, to[1] / l); W = b.radial(x, z, u[0], u[1], w / 2, y); q = lambda a, v, o: W.p(a, v, o)
    b.quad([q(0, 0, 0), q(w, 0, 0), q(w, h, .55), q(0, h, .55)], (u[0] * .97, -.22, u[1] * .97), 'relamp'); b.quad([q(0, 0, -.35), q(w, 0, -.35), q(w, h, .2), q(0, h, .2)], (-u[0] * .97, .22, -u[1] * .97), 'steel'); b.quad([q(0, h, .55), q(w, h, .55), q(w, h, .2), q(0, h, .2)], (0, 1, 0), 'steel')
    for a in (w * .22, w * .78): bar(b, q(a, -legs, .8), q(a, .3, -.1), .14, 'rewhite'); b.lod or bar(b, q(a, -legs, -2.4), q(a, h * .6, 0), .1, 'rewhite')
def tower(b):
    W, R = 'rewhite', 'rered'; far = b.lod
    arc = [(1697., 512.), (1683.8, 510.8), (1682.2, 502.3), (1681., 494.), (1680., 484.), (1679.5, 474.), (1679.5, 464.), (1680., 454.), (1681., 444.), (1682.2, 436.), (1684.1, 427.2), (1697., 426.5), (1703.6, 426.5), (1703.6, 512.)]; y0, y1 = 27.8, 43.3; Fh = (y1 - .7 - y0 - .9) / 4
    G = Pat(1.55, Fh, 0., 1.55, 0., Fh, .05, 0, 1, 2, fw=.03, frame=(.06, .11, .11), glass=(.20, .42, .40), mirror=.24, room=0, lit=.35, cool=.4, blinds=.05)
    for w in b.walls(arc):
        if w.n[0] > .9:                                                      # to the pitch (photo of 2021): white panels, dark bands, red letters, red seats in a long opening at the foot
            L = w.L; dk = Pat(1.55, 1.5, .05, 1.5, .05, 1.45, .1, 0, 1, 1, fw=.03, frame=(.1, .1, .1), glass=(.22, .25, .26), mirror=.2, lit=.4, blinds=.1)
            for v0, v1, m, p in ((y0 - 3.4, y0 - 2.6, W, None), (y0 + .9, y0 + 3.1, 'repanel', None), (y0 + 3.1, y0 + 4.6, 'repanel', dk), (y0 + 4.6, y0 + 7.8, 'repanel', None), (y0 + 7.8, y0 + 9.3, 'repanel', dk), (y0 + 9.3, y0 + 10.5, 'repanel', None), (y0 + 10.5, y0 + 12., 'repanel', dk), (y0 + 12., y1 + .3, 'repanel', None)): w.face(0, L, v0, v1, 0, m, p)
            w.face(0, L, y0 - 2.6, y0 + .9, -2.6, 'reglass')                   # the open tier with red seats
            w.quad([(0, y0 - 2.6, 0), (L, y0 - 2.6, 0), (L, y0 - 1.2, -2.6), (0, y0 - 1.2, -2.6)], w.N(0, 2.6, 1.4), 'refarred'); w.quad([(0, y0 + .9, 0), (L, y0 + .9, 0), (L, y0 + .9, -2.6), (0, y0 + .9, -2.6)], (0, -1, 0), W); w.quad([(0, y0 - 3.4, 0), (L, y0 - 3.4, 0), (L, y0 - 3.4, -3), (0, y0 - 3.4, -3)], (0, -1, 0), W)
            for a in (12, 36, 60, 74): w.box(a - .12, a + .12, y0 - 2.6, y0 + .9, -.3, -.05, W)
            w.text('THE UNIVERSITY OF UTAH', L * .24, y0 + 5.3, 1.35, .03, .048, 'rered2', 'DejaVu Serif'); w.text('RICE-ECCLES STADIUM', L * .72, y0 + 5.2, 1.75, .03, .048, 'rered2', 'DejaVu Serif'); continue
        w.face(0, w.L, y0, y0 + .9, 0, W); w.face(0, w.L, y1 - .7, y1 + .3, 0, W); w.face(0, w.L, y0 + .9, y1 - .7, 0, 'reglass', G, None, 4)
        if not far: [w.box(0, w.L, y0 + .9 + k * Fh - .06, y0 + .9 + k * Fh + .04, 0, .1, W, bottom=False) for k in range(1, 4)]; [w.quad([(0, y0 + .9 + (k + .5) * Fh - .03, .03), (w.L, y0 + .9 + (k + .5) * Fh - .03, .03), (w.L, y0 + .9 + (k + .5) * Fh + .03, .03), (0, y0 + .9 + (k + .5) * Fh + .03, .03)], None, W) for k in range(4)]; w.box(0, w.L, y0 + .7, y0 + .95, 0, .4, W, bottom=True)
    b.top(arc, y1, 'roofwhite'); b.top(arc, y0, 'reU', down=True)
    front = lambda z: 1681.4 + 4.6 * ((z - 469) / 42.) ** 2; Z = [429.6 + k * 7.17 for k in range(12)]; T = (1.6, 8.8, 20.2, 27.8)
    for r, dx in ((0, 0.), (1, 9.)) if not far else ((0, 0.),):             # two planes of truss, tied to one another
        q = [(front(z) + dx, z) for z in Z]
        for k, (x, z) in enumerate(q):
            bar(b, (x, T[0], z), (x, T[3], z), .3, W)
            if k < 11:
                x2, z2 = q[k + 1]; [bar(b, (x, y, z), (x2, y, z2), .2, W) for y in T[1:3]]
                if r == 0 or k % 2: [bar(b, (x, ya if (k % 2) ^ (j % 2) else yb, z), (x2, yb if (k % 2) ^ (j % 2) else ya, z2), .19, W) for j, (ya, yb) in enumerate(zip(T, T[1:]))]
            if r == 0 and not far: bar(b, (x, T[1], z), (x + 9, T[2], z), .18, W); bar(b, (x, T[2], z), (x + 9, T[2], z), .2, W); bar(b, (x, T[2], z), (x + 9, T[3], z), .18, W)
    b.extrude([(1680.8, 429), (1686, 427), (1688, 427), (1688, 511), (1686, 511), (1680.8, 509), (1678.8, 480), (1678.8, 458)], -1.2, 1.7, 'reconc', 'slab'); b.extrude(rect(1674.2, 460.2, 1679.5, 477.6), -1.2, 3.6, 'reconc', 'slab', Pat(4.35, 3.2, .4, 3.95, 0, 2.6, .6, 0, 1, 1, room=3, lit=.7, fw=.1))
    for tw, bl, h in (([(1688.2, 409.4), (1684.2, 424.4), (1692.2, 424.4), (1692.2, 410.3)], (411.4, 426.5), 1), ([(1684.4, 514.9), (1688.3, 529.8), (1692.2, 529.), (1692.2, 514.9)], (512., 527.6), 0)):
        b.extrude(tw, -1.2, 53.2, R, None); [w.quad([(0, 52, -.3), (w.L, 52, -.3), (w.L, 53.2, -.3), (0, 53.2, -.3)], w.N(0, 0, -1), R) for w in b.walls(tw)] if not far else 0; b.top(tw, 52.6 if not far else 53.2, 'roof')
        w = max(b.walls(tw), key=lambda w: -w.n[0]); b.blockU(w, w.L / 2, 43.4, 6.2, 0, .5, 'reU')
        # the white head of the stairs towards the pitch, on columns, three dark bands and the red U
        q = rect(1692.2, bl[0], 1697.4, bl[1]); b.extrude(q, 25.8, y1, 'repanel', 'roofwhite', None); b.top(q, 25.8, W, down=True); w = b.side(1692.2, bl[0], 1697.4, bl[1], 'e'); [w.face((0 if h else w.L - 5.), (5. if h else w.L), y0 + v, y0 + v + 1.35, .03, 'reglass') for v in (1.6, 6.2, 11.)]; b.blockU(w, w.L * (.62 if h else .38), 37.2, 3.2, .0, .15, 'rered2'); [w.face((w.L - 2.3 if h else .3), (w.L - .3 if h else 2.3), y0 + v, y0 + v + 2.6, .03, 'regrey') for v in (2., 6.6, 11.2)]
        for z in (bl[0] + .5, bl[1] - .5): bar(b, (1697., 18., z), (1697., 25.8, z), .22, W)
        z = 425.9 if h else 513.3; b.box(1683.6, 24.2, z, 3.4, .35, 3., W, None, bottom=True)
        if not far: rail(b, [(1685.2, 24.55, z - 1.45), (1681.95, 24.55, z - 1.45), (1681.95, 24.55, z + 1.45), (1685.2, 24.55, z + 1.45)], 1.05, 1.1)
    for P, h in (([(1679.8, 421.4), (1685., 422.8), (1683.6, 427.3), (1678.4, 427.)], 6.6), ([(1683.8, 510.8), (1678.5, 510.9), (1680.2, 517.5), (1684.8, 516.4)], 4.4)):
        for w in b.walls(P, -1.2):
            if w.n[0] < -.8 and w.L > 4: w.holes(0, w.L, 0, h + 1.2, [Hole(w.L * .3, h - 1.1, 1.3, 1.3, depth=.5, back='dark'), Hole(w.L * .7, h - 1.1, 1.3, 1.3, depth=.5, back='dark')], 'reconc')
            else: w.face(0, w.L, 0, h + 1.2, 0, 'reconc')
        b.top(P, h, 'slab')
    for z in (433., 469.5, 506.): lamps(b, 1702.4, 48., z, 9.6, 3.2, (1, 0), 4.8)
    for z in (431.8, 469.5, 507.5):                                          # the camera stands with their lights on the east rim
        b.box(1869.4, 24., z, 6.6, 3.2, 12.6, 'repanel', 'roofwhite', bottom=True); lamps(b, 1867.6, 29.8, z, 11.5, 3.3, (-1, 0), 2.6)
    for x, z, h in ((1697., 394.2, 40.2), (1697., 545., 40.3), (1876.2, 527.2, 39.2), (1851.7, 575., 41.5)):   # the masts the lidar shows; their heads from photo 147
        b.lathe(x, z, [(.30, 2.), (.14, h - .6)], W, 6); q = (AX - x, 470 - z); l = math.hypot(*q); b.box(x + q[0] / l * .5, h - 1.1, z + q[1] / l * .5, .35, 1.1, 1.7, W, a=math.atan2(q[1], q[0]))
    if not far: [b.lathe(x, z, [(.09, 10.5), (.05, 24.1)], W, 4) for x, z in ((1747.6, 374.2), (1758.8, 372.2), (1773., 371.9), (1795.8, 371.8), (1810., 372.), (1821.5, 374.3))]
    for (x, z), to in (((1725.9, 380.6), (.70, .71)), ((1842.9, 380.2), (-.70, .71))):                            # the two corner screens
        W2 = b.radial(x, z, to[0], to[1], 5.2, 0.); W2.box(0, 10.4, 21.2, 26.6, -.5, .4, 'regrey', always=True, bottom=True); W2.face(.35, 10.05, 21.6, 26.2, .43, 'screen'); W2.quad([(10.4, 21.2, -.5), (0, 21.2, -.5), (0, 26.6, -.5), (10.4, 26.6, -.5)], W2.N(0, 0, -1), 'regrey'); [bar(b, W2.p(u, 14.5, -.2), W2.p(u, 21.4, -.2), .18, W) for u in (2., 8.4)]
    t = cw([(1884.8, 402.9), (1880.2, 415.6), (1876.8, 414.4), (1881.4, 401.7)]); b.extrude(t, 5., 35.4, R, 'roof')                 # the stair tower in the north-east: brick red, a strip of dark glass on its north end
    for w in b.walls(t):
        if w.n[1] < -.5 and w.L < 5: [w.face(.95, w.L - .55, v, v + 5.3, .04, 'reglass') for v in (9., 15.4, 21.8, 28.2)] if not far else w.face(.9, w.L - .5, 9., 33.5, .04, 'reglass')
    b.extrude([(1874.8, 405.5), (1880.4, 404.6), (1878., 411.), (1875.6, 411.)], 23.2, 24.5, W, 'slab')
    b.extrude([(1690, 600), (1689, 590), (1697, 584), (1704, 586), (1709, 579), (1717, 586), (1719, 596), (1715, 606), (1707, 610), (1700, 605), (1698, 598)], -2.4, 6.6, W, 'roofwhite', Pat(2.4, 4.4, .05, 2.35, .1, 3.6, .2, 0, 1, 1, glass=(.5, .6, .6), mirror=.25, lit=.7, room=3, cool=.1), 2)

def rice(b):
    b.m = 'reconc'; b.small = 1.; b.floodf = lambda x, y, z, n: .55 if x < 1706 and y > 1 else .5 if 1746 < x < 1822 and 402 < z < 542 and y < -2 else .14
    import time; t = time.time(); c = 0; out = []
    for f in (pitch, rows, edges, entrances, south, under, tower):
        n = len(b.P); f(b)
        if f in (pitch, rows, edges, entrances): b.free.append((n, len(b.P)))      # these walls end below the floor of the bowl by themselves
        out.append(f'{f.__name__} {len(b.I) - c}'); c = len(b.I)
    print('  lod', b.lod, ', '.join(out), round(time.time() - t, 1), 's')
LANDMARKS = [dict(id='rice_eccles', name='Rice-Eccles Stadium', at=(1780., 480.), ground=G0, fn=rice, flood=(1., .95, .88), refs=[(1670, 465, 1414.)], outline=[rect(1698, 390, 1874, 560), rect(1684, 412, 1700, 528), rect(1752, 560, 1816, 592)])]
