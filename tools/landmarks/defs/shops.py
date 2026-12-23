# Trolley Square: the tram barns of 1908 to 1910 with their curved gables, the shops beside them, the lattice arch and the water tower.
# Everything here is written in metres above 1291 m (Y), as read off the lidar; lifted() sets it on the landmark's own ground.
from kit import *
def lin(h): return tuple(round(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4), 4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
mat('tsring', (.17, .062, .046), .9, 'brick', 1.2, grime=.2); mat('tsnavy', (.016, .024, .055), .85, 'none', 3.); mat('tsink', (.030, .032, .036), .6, 'plaster', 3.); mat('tsbrick', (.245, .100, .072), .88, 'brick', 1.2, grime=.35, alt=(.185, .070, .050), var=.25); mat('tsbrick2', (.190, .085, .070), .88, 'brick', 1.2, grime=.25); mat('tsstone', (.50, .455, .37), .85, 'concrete', 2.6, grime=.4)
mat('tsgrey', (.33, .325, .30), .85, 'concrete', 3., grime=.3); mat('tsblack', (.022, .022, .024), .45, 'metal', 2.); mat('tsroof', (.50, .50, .49), .6, 'metal', 3., course=0., grime=.3); mat('tsawn', (.018, .018, .02), .9, 'none', 3.)
mat('tspale', (.47, .425, .395), .8, 'plaster', 3., grime=.25); mat('tschar', (.070, .076, .082), .6, 'plaster', 3.); mat('tshood', (.46, .42, .34), .5, 'metal', 2.); mat('tscream', (.70, .64, .50), .7, 'none', 3.); mat('tsdoor', (.21, .085, .035), .6, 'wood', 1.4)
mat('tsglass', (.30, .34, .35), .4, 'metal', 2.)
BLK = (.02, .02, .022)
def lifted(fn, G):
    def f(b): fn(b); b.P = [(x, y - G, z) for x, y, z in b.P]
    return f
def shop(w, h, px, py=1, **k): return Pat(w, h, .05, w - .05, .05, h - .05, k.pop('depth', .06), k.pop('arch', 0), px, py, k.pop('fw', .07), BLK, **{**dict(room=3, glass=(.50, .55, .55), mirror=.16, lit=.8, cool=.15, blinds=0.), **k})
class Arc(Hole):
    """An opening with a half ellipse of its own rise on upright jambs."""
    def __init__(s, x, y, w, h, rise, **k): super().__init__(x, y, w, h, 1, **k); s.rise = rise
    def ring(s, seg, g=0.):
        a, b, r = s.x - s.w / 2 - g, s.x + s.w / 2 + g, s.rise + g; sp = s.y + s.h - s.rise; n = max(seg, 5) if s.w > 4 else seg
        return [(a, s.y), (b, s.y)] + [(s.x + (s.w / 2 + g) * math.cos(k / n * math.pi), sp + r * math.sin(k / n * math.pi)) for k in range(n + 1)]
def pierced(w, ring, hs, m, o=0., trimmat=None):
    """Wall.holes for a face of any outline."""
    poly = w.poly
    def first(r, *a, **k): del w.poly; poly(ring, *a, **k)
    w.poly = first; w.holes(0, 1, 0, 1, hs, m, o, trimmat)
def archivolt(w, h, g, out, m, o=0., seg=None):
    """A raised arch ring that starts at the springing, over a round, flat or elliptical opening."""
    if w.s.lod: return
    n = seg or h.seg; a, q = h.ring(n)[2:], h.ring(n, g)[2:]; w.band(a, q, o + out, m); w.edge(q, o, o + out, m, closed=False); w.edge(a, o, o + out, m, True, .8, closed=False)
    for i in (0, -1): (u0, v), (u1, _) = sorted((a[i], q[i])); w.quad([(u0, v, o), (u1, v, o), (u1, v, o + out), (u0, v, o + out)], (0, -1, 0), m, ao=.7)
def skyline(mid, half, u0, u1, flat):
    """The upper edge of a row of curved gables: half = [(distance from the middle, y)...] outward; flat: the level between them."""
    out = [(u0, flat)]
    for c in mid:
        for d, y in [(-d, y) for d, y in half[::-1]] + half[1:]:
            u = min(max(c + d, u0), u1)
            if u > out[-1][0] + .02 or abs(y - out[-1][1]) > .02 and u >= out[-1][0]: out.append((u, y))
    out.append((u1, flat)); q = [p for i, p in enumerate(out) if i == 0 or math.dist(p, out[i - 1]) > .02]; return q
def bow(a, y0, y1, n): return [(a * math.sin(k / n * math.pi / 2), y0 + (y1 - y0) * math.cos(k / n * math.pi / 2)) for k in range(n + 1)]
def thinned(line, eps=.12):
    l = shapely.LineString(line).simplify(eps); return list(l.coords)
def front(b, w, line, y0, hs, m, roofy, cope=.34, out=.14, back=.4, stone='tsstone'):
    """A gable front: brick with openings, pale coping along its curved edge, its back above the roofs."""
    if b.lod: line = thinned(line, .22)
    pierced(w, [(line[0][0], y0), (line[-1][0], y0)] + line[::-1], hs, m, 0., stone)
    k = len(b.P); tri, vs = triangulate([(line[0][0], roofy), (line[-1][0], roofy)] + line[::-1]); w.s.fan([w.p(u, v, -back) for u, v in vs], tri, w.N(0, 0, -1), m, None, [(u, v) for u, v in vs])
    for (u0, v0), (u1, v1) in zip(line, line[1:]):
        l = math.hypot(u1 - u0, v1 - v0); n = w.N(-(v1 - v0) / l, (u1 - u0) / l, 0)
        w.quad([(u0, v0, out if not b.lod else 0), (u1, v1, out if not b.lod else 0), (u1, v1, -back), (u0, v0, -back)], n, stone)
        if not b.lod and u1 - u0 > .02: w.quad([(u0, v0 - cope, out), (u1, v1 - cope, out), (u1, v1, out), (u0, v0, out)], w.N(), stone); w.quad([(u0, v0 - cope, 0), (u1, v1 - cope, 0), (u1, v1 - cope, out), (u0, v0 - cope, out)], w.N(0, -1, 0), stone, ao=.7)
def strip(b, x0, x1, prof, rise=0., m='tsroof'):
    """A roof carried along x: prof [(z, y)...] at x0; rise: how much higher it lies at x1."""
    for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
        l = math.hypot(z1 - z0, y1 - y0)
        if l > .02: b.quad([(x0, y0, z0), (x1, y0 + rise, z0), (x1, y1 + rise, z1), (x0, y1, z1)], (0, (z1 - z0) / l, -(y1 - y0) / l), m, None, [(0, 0), (x1 - x0, 0), (x1 - x0, l), (0, l)])
def saw(z0, z1, ridges, valleys, yr, yv): P = [(z0, yv)]; [P.extend([(r, yr), (v, yv)]) for r, v in zip(ridges, valleys + [z1])]; return P
def globe(w, u, v, o=.0, s=1.):
    """A black wall lamp with a white globe."""
    if w.s.lod: return
    w.box(u - .07, u + .07, v - .95, v - .15, o, o + .1, 'tsblack'); a = w.p(u, v - .75, o + .05); c = w.p(u, v - .3, o + .55); w.s.bar(a, c, .035, 'tsblack'); w.s.lathe(c[0], c[2], [(.05, c[1]), (.20, c[1] + .18), (.22, c[1] + .38), (.05, c[1] + .62)], 'lampglow', 6)
def rail(b, pts, h=1.05, step=.35, m='tsblack', r=.03):
    """A railing along points (x, y, z)."""
    for p, q in zip(pts, pts[1:]):
        L = math.dist(p, q); up = lambda t, d: tuple(p[i] + (q[i] - p[i]) * t + (d if i == 1 else 0) for i in range(3)); b.bar(up(0, h), up(1, h), r, m)
        if b.lod: continue
        b.bar(up(0, .12), up(1, .12), r * .8, m); n = max(1, round(L / step)); [b.bar(up(k / n, 0), up(k / n, h), r * (1.2 if k % 5 == 0 else .55), m) for k in range(n + 1)]

# ---------------------------------------------------------------- the five long halls
E5, V5 = [775., 792.3, 809.9, 827., 845.3], [783.8, 801.2, 818.6, 835.8]
def barn(b):
    b.m = 'tsbrick'; b.small = .8; b.floodf = lambda x, y, z, n: .35 * max(0., 1 - max(0., y - 20.) / 9.); B, S, K = 'tsbrick', 'tsstone', 'tsblack'; x0, x1, z0, z1 = -269.2, -137.6, 765.5, 856.6; low = 15.; g = lambda x: 19.3 + max(0, x + 250) * .0135; gs = lambda x: 16.7 + (x + 270) * .0185
    half = bow(2.5, 30.45, 31.95, 5) + [(3.2, 30.42), (4., 30.2), (5., 29.8), (6., 29.55), (7.4, 29.35), (7.4, 28.75)]; porch = shop(7.3, 6., 6, 4, lit=.9, mirror=.10, glass=(.42, .44, .42), depth=.1)
    for d, x, dy, foot_, spring in (('e', x1, 0., 20.2, 24.5), ('w', x0, -1.45, 19.0, 23.35)):
        w = b.side(x0, z0, x1, z1, d); U = (lambda z: z1 - z) if d == 'e' else (lambda z: z - z0); mid = sorted(U(z) for z in E5); line = skyline(mid, [(a, y + dy) for a, y in half], 0, w.L, 28.72 + dy); hs = []; ed = [z0 + .4] + V5 + [z1 - .4]; piers = []
        for i, r in enumerate(E5):
            for a, c in ((ed[i], r), (r, ed[i + 1])):
                if d == 'w' and a > 835: continue
                wd = min(7.4, c - a - 1.15); hs.append(Arc(U((a + c) / 2), foot_ - .4, wd, spring + 2.35 - foot_ + .4, 2.35, depth=2.4, pane=porch, mat=B, seg=9));
            piers += [(r, True)] + ([(ed[i + 1], False)] if i < 4 else [])
        front(b, w, line, low, hs, B, 26.4 + dy * .4)
        for z, black in piers + [(z0 + .5, False), (z1 - .5, False)]:       # brick piers in the valleys, black iron posts under the ridges, cream capitals
            if d == 'w' and z > 834.9: continue
            u = U(z); q = .55; u0, u1 = max(0, u - q), min(w.L, u + q); w.box(u0, u1, low, spring - .65, 0, .12, K if black else B, always=False); w.box(u0 - .12, u1 + .12, spring - .65, spring - .3, 0, .24, S); w.box(u0 - .25, u1 + .25, spring - .3, spring, 0, .36, S); w.box(u0 - .06, u1 + .06, low, foot_ + .55, 0, .2, 'tsgrey' if black else S)
            if not black and 1 < u < w.L - 1 and not b.lod: [b.bar(w.p(u + s * .28, foot_, .28), w.p(u + s * .28, 27.6 + dy, .28), .07, K) for s in (-1, 1)]
            if not black: globe(w, u, spring - .9, .12)
        for r in E5:                                                         # the tablets, the bulbs round the arches
            if not (d == 'w' and r > 836): w.box(U(r) - .55, U(r) + .55, 27.55 + dy, 28.95 + dy, 0, .06, S)
        if not b.lod:
            for h in hs: archivolt(w, h, .5, .16, S)
            for h in hs:
                for k in range(1, 20): t = k / 20 * math.pi; p = w.p(h.x + (h.w / 2 - .12) * math.cos(t), spring + 2.23 * math.sin(t), -.12); b.lathe(p[0], p[2], [(.055, p[1] - .055), (.055, p[1] + .055)], 'lampglow', 3)
    # the glazed gable porch in the middle of the east arcade, the vestibule and the balcony of the spaghetti factory in the west arcade
    w = b.side(x0, z0, x1, z1, 'w'); u = 822.7 - z0; w.box(u - 3.7, u + 3.7, 22.15, 23.05, -.6, -.1, K, always=True)
    if not b.lod: w.text('the old spaghetti factory', u, 22.42, .46, -.1, -.04, 'tscream', weight='bold'); rail(b, [w.p(u - 3.6, 23.05, -.2), w.p(u + 3.6, 23.05, -.2)])
    u = 814.4 - z0; w.box(u - 3.4, u + 3.4, 19.0, 22.1, -2.4, -.5, K, pat=shop(6.8, 3.1, 5, 2), top=0); w.slope(u - 3.4, u + 3.4, 22.1, 23.0, -2.4, -.5, 'tsglass')
    if not b.lod: w.text('BIG MOUNTAIN', u, 23.55, .34, -2.35, -2.25, 'tscream', 'DejaVu Serif'); w.text('ALCHEMY', u, 23.08, .34, -2.35, -2.25, 'tscream', 'DejaVu Serif')
    # long sides
    for d in 'ns':
        w = b.side(x0, z0, x1, z1, d); X = (lambda u: x1 - u) if d == 'n' else (lambda u: x0 + u); L = w.L; xs = lambda x: x1 - x if d == 'n' else x - x0; G = g if d == 'n' else gs
        top = [(x0, 27.3), (x0 + 1.5, 26.8), (x0 + 5., 26.1), (-240, 26.3), (-215., 26.8), (-209.3, 28.0), (-208., 28.0), (-204., 27.0), (-175., 27.2), (-150., 27.45), (-144., 27.7), (-141., 28.2), (x1 + .7, 28.72), (x1, 28.72)]
        line = sorted((xs(x), y) for x, y in top); hs = []; nb = 24; bay = L / nb; c = lambda i: (i + .5) * bay; tall = lambda i, wd=2.5, h=4.9, px=2, py=3: Hole(c(i), G(X(c(i))) + .55, wd, h, 0, .3, shop(wd, h, px, py, lit=.6), 'tsblack')
        if d == 'n':
            hs = [Hole(3.0, 21.0, 2.8, 5.2, 0, .3, shop(2.8, 5.2, 2, 3, lit=.7), K), Hole(c(1), 20.6, 3.6, 5.0, 0, 2.5, shop(3.6, 5., 3, 2, lit=.9), K), tall(3), tall(7), tall(9, 2.3, 3.6), tall(14)]
            doors = Hole(c(20), g(X(c(20))) - .1, 3.6, 3.0, 0, .35, Pat(3.6, 3.0, .1, 3.5, .1, 2.9, .1, 0, 4, 3, .16, (.13, .05, .02), room=3, lit=.8, mirror=.1, blinds=0.), 'tsdoor'); hs.append(doors)
        else: hs = []
        front(b, w, line, low, hs, B, 25.6, .3, .1)
        for i in range(nb + 1):                                              # piers, the panels between them under a stepped brick band, the pale plinth
            u = i * bay
            if d == 's' and xs(-217.8) < u < xs(-199.6): continue
            u0, u1 = max(0, u - .42), min(L, u + .42); y = min(np.interp(u, [p[0] for p in line], [p[1] for p in line]) - .3, 27.3); w.box(u0, u1, low, y, 0, .2, B)
            if i == nb: break
            a, e = u + .42, u + bay - .42; y0 = float(min(np.interp(a, *zip(*line)), np.interp(e, *zip(*line)))) - .3; w.box(a, e, y0 - .75, y0, 0, .16, B, top=0)
            if not b.lod: w.dentils(a + .1, e - .1, y0 - 1.05, y0 - .75, 0, .1, .5, .5, B)
            for s0, s1 in ([(a - .84, e)] if not any(a < h.x < e for h in hs) else [(a - .84, next(h.x - h.w / 2 for h in hs if a < h.x < e)), (next(h.x + h.w / 2 for h in hs if a < h.x < e), e)]):
                if s1 - s0 > .2: w.box(s0, s1, low, G(X((s0 + s1) / 2)) + .85, 0, .27, S)
        if d == 'n':
            for i in (8, 10, 11, 12, 16):                                    # glass show boxes with curved hoods
                u, y = c(i), G(X(c(i))) + .75; w.box(u - 1.35, u + 1.35, y, y + 3.3, 0, .95, K, pat=shop(2.7, 3.3, 3, 1, lit=1.), always=False, bottom=True); q = 1 if b.lod else 4; A = [(.95 * math.cos(k / q * math.pi / 2), y + 3.3 + .8 * math.sin(k / q * math.pi / 2)) for k in range(q + 1)]
                if not b.lod:
                    for (o0, v0), (o1, v1) in zip(A, A[1:]): w.quad([(u - 1.4, v0, o0), (u + 1.4, v0, o0), (u + 1.4, v1, o1), (u - 1.4, v1, o1)], w.N(0, .5 * (o0 + o1), v0 + v1 - 2 * (y + 3.3)), 'tshood')
                    for u2, e in ((u - 1.4, -1), (u + 1.4, 1)): w.s.fan([w.p(u2, v, o) for o, v in [(0, y + 3.3)] + A], [(0, k + 1, k + 2) for k in range(q)], w.N(e, 0, 0), 'tshood', None, [(o, v) for o, v in [(0, y + 3.3)] + A])
            u, y = c(9), G(X(c(9))) + 3.1; w.slope(u - 1.5, u + 1.5, y, y + 1.4, 0, 1.3, 'tshood')
            for i in (1, 4, 6, 13, 15, 18, 22): globe(w, i * bay, 23.2, .2)
    # the entrance on 600 South: four bays under a flat arch, the name along it
    w = b.side(x0, z0, x1, z1, 's'); a, e = -217.6 - x0, -199.8 - x0; m = (a + e) / 2; H = 8 if not b.lod else 4; arc = [(a + (e - a) * k / H, 26.95 + 1.05 * (1 - (2 * k / H - 1) ** 2)) for k in range(H + 1)]; o = .5; bay = (e - a) / 4; pw = shop(3.3, 4.9, 3, 3, mirror=.34, glass=(.45, .56, .62), lit=.8)
    w.uo = 0; v = b.wall((w.p(e, 0, o)[0], w.p(e, 0, o)[2]), (w.p(a, 0, o)[0], w.p(a, 0, o)[2])); A = [(u - a, y) for u, y in arc]; pierced(v, [(0, low), (v.L, low)] + A[::-1], [Hole((k + .5) * bay, 19.0 if k < 3 else 17.8, 3.3, 5.0 if k < 3 else 6.2, 0, .35, pw, K) for k in range(4)], B)
    for u, s in ((0, -1), (v.L, 1)): v.quad([(u, low, 0), (u, low, -o), (u, 26.95, -o), (u, 26.95, 0)], v.N(s, 0, 0), B)
    for (u0, y0), (u1, y1) in zip(A, A[1:]): v.quad([(u0, y0, .12), (u1, y1, .12), (u1, y1, -.9), (u0, y0, -.9)], v.N(-(y1 - y0), u1 - u0, 0), S); v.quad([(u0, y0 - .3, .12), (u1, y1 - .3, .12), (u1, y1, .12), (u0, y0, .12)], v.N(), S)
    if not b.lod:
        for k in range(5): v.box(max(0, k * bay - .4), min(v.L, k * bay + .4), low, 26.5, 0, .14, B)
        curved(v, 'TROLLEY SQUARE', v.L / 2, 11.6, lambda u: 25.05 + 1.05 * (1 - ((u - v.L / 2) / (v.L / 2)) ** 2), 1.05, .16, .34, 'tscream', 'DejaVu Serif')
        u = 3.5 * bay; v.box(u - 1.9, u + 1.9, 20.6, 20.85, 0, 1.6, K); v.prism(u, 0.01, [(0, 20.8), (1.6, 20.8), (1.6, 20.85), (0, 21.0)], K); [v.quad([(u + s * 1.9, 20.85, 0), (u + s * 1.9, 20.85, 1.6), (u, 21.9, 1.6), (u, 21.9, 0)], v.N(s * 1.05, 1.9, 0), 'tsglass') for s in (-1, 1)]; v.s.tri([v.p(u - 1.9, 20.85, 1.6), v.p(u + 1.9, 20.85, 1.6), v.p(u, 21.9, 1.6)], v.N(), 'tsglass'); [b.bar(v.p(u + s * 1.8, 17., 1.5), v.p(u + s * 1.8, 20.7, 1.5), .06, K) for s in (-1, 1)]
    # roofs: two lengths, the eastern one a little higher, a brick wall between them
    P = lambda y, v: [(z0 + .3, v), (z0 + 1.6, v + .1)] + saw(z0 + 1.6, z1 - 1.2, E5, V5, y, v + .1)[1:] + [(z1 - .3, v)]
    strip(b, x0 + .3, -208.9, P(29.55, 25.95), .55); strip(b, -208.4, x1 - .3, P(30.35, 26.7), .6)
    for x, n, y in ((-208.9, -1, 29.55 + .55), (-208.4, 1, 30.35)):
        prof = [(z, h + .75) for z, h in P(30.35, 26.7)]; tri, vs = triangulate([(z0 + .3, 26.)] + [(z1 - .3, 26.)] + prof[::-1]); b.fan([(x, h, z) for z, h in vs], tri, (n, 0, 0), B)
    strip(b, -208.9, -208.4, [(z, h + .75) for z, h in P(30.35, 26.7)], 0., S)
    for x, z, a, d, h in ((-251.3, 787.2, 3., 2.4, 1.), (-222., 783.5, 9., 5., 3.6), (-249., 819.6, 3.4, 4., 2.), (-256.5, 837.8, 5.4, 4.6, 4.9), (-246.5, 837.8, 5.6, 4.6, 5.), (-236., 837.8, 4.4, 4.6, 3.8), (-225.8, 838., 10.5, 6.5, 3.4), (-222.5, 819., 7., 2.4, 1.8)): b.box(x, 26.4, z, a, h, d, 'machine')
    for (x, z, a, d, h), (xm, zm, am), (xl, zl, dl) in (((-165., 783.6, 8.4, 5.4, 31.2), (-173., 783.5, 8.), (-176., 786.6, 5.6)), ((-194.4, 784.2, 8., 5.4, 31.), (-186., 784.4, 9.), (-181., 782., 6.4)), ((-165., 801., 8.4, 5.6, 31.2), (-173., 801., 8.), (-176.2, 803.4, 5.4)), ((-165., 818.2, 8.4, 5.2, 31.2), (-173., 818.2, 8.), (-176.2, 821.2, 6.)), ((-187.4, 836.2, 8., 5.4, 30.6), (-179.2, 836.4, 8.5), (-175.4, 838.6, 5.))):
        b.box(x, 27., z, a, h - 27., d, 'machine'); b.box(xm, 27., zm, am, 3.2, 1.9, 'machine'); b.box(xl, 27., zl, 2., 3.3, dl, 'machine')      # the big air units with their bent ducts
    if not b.lod:                                                            # the dark skylights the aerial picture shows on the northern slopes, east part
        for i, r in enumerate(E5):
            for k in range(8): x = -203. + k * 8.; y = lambda z: 30.35 + .6 * (x + 208.4) / 70.8 - (r - z) * (30.35 - 26.8) / (r - ([z0 + 1.6] + V5)[i]); a, c = r - 5.2, r - 2.2; b.quad([(x - 2.1, y(a) + .12, a), (x + 2.1, y(a) + .12, a), (x + 2.1, y(c) + .12, c), (x - 2.1, y(c) + .12, c)], (0, .9, -.42), 'tsglass')
    # the plain block at the south-west corner with its concrete band, and the low part north of it
    A = rect(-280.4, 835.4, x0, 856.4)
    for w in b.walls(A): w.face(0, w.L, low, 21.6, 0, B); w.face(0, w.L, 21.6, 23.0, .0, 'tsgrey'); w.face(0, w.L, 23.0, 26.85, 0, B); w.box(0, w.L, 26.55, 26.9, 0, .1, S)
    b.top(A, 26.6, 'tsgrey'); b.parapet(A, 26.6, .3, .3, S); b.extrude(rect(-280.4, 832.2, x0, 835.4), low, 22.45, B, 'tsgrey')
    # Desert Edge Brewery: a black steel deck across the lane, on the side of the Pottery Barn hall
    xa, xb, za, zb = -253.2, -237.6, 760.9, 765.4; b.extrude(rect(xa, za, xb, zb), 22.15, 22.95, K, K); b.top(rect(xa, za, xb, zb), 22.15, K, down=True)
    if not b.lod:
        rail(b, [(xa + .1, 22.95, zb), (xa + .1, 22.95, za + .1), (xb - .1, 22.95, za + .1), (xb - .1, 22.95, zb)]); [b.bar((x, 22.95, z), (x, 25.35, z), .06, K) for x in (xa + .3, xb - .3) for z in (za + 2., zb - .3)]; b.box((xa + xb) / 2, 25.3, zb - 1.3, xb - xa - .4, .12, 2.6, K, bottom=True)
        for d in 'ew': w = b.side(xa, za, xb, zb, d); w.text('DESERT EDGE BREWERY', w.L / 2, 22.4, .26, 0, .04, 'tscream')
        for k in range(6): x = xa + 1. + k * 2.7; b.bar((x, 22.0, za), (x, 22.0, zb), .11, K)
    # the footbridge over 600 South and its glass stair
    xa, xb, za, zb = -233.0, -229.0, 856.7, 905.8; F = Pat(2.05, 2.0, .06, 1.99, .08, 1.92, .05, 0, 1, 1, .06, BLK, room=2, glass=(.62, .68, .68), mirror=.22, lit=1., cool=.3, blinds=0.)
    for d in 'ews': w = b.side(xa, za, xb, zb, d); w.face(0, w.L, 21.65, 22.1, 0, K); w.face(0, w.L, 22.1, 25.65, 0, K, F, None, 2); w.box(0, w.L, 25.6, 25.95, 0, .12, K, always=True)
    b.top(rect(xa, za, xb, zb), 25.95, 'roofdark'); b.top(rect(xa, za, xb, zb), 21.65, K, down=True)
    if not b.lod:
        for d in 'ew':
            w = b.side(xa, za, xb, zb, d); n = 12; q = w.L / n
            for k in range(n): u = k * q; b.bar(w.p(u, 22.1, .06), w.p(u + q, 25.6, .06) if k % 2 == 0 else w.p(u + q, 22.1, .06), .05, K) if k % 2 == 0 else b.bar(w.p(u, 25.6, .06), w.p(u + q, 22.1, .06), .05, K); b.bar(w.p(u, 22.1, .06), w.p(u, 25.6, .06), .06, K)
    for z in (858.2, 881., 903.5): [b.box(x, low, z, .45, 6.7, .45, K) for x in (xa + .4, xb - .4)]
    b.extrude(rect(-229.0, 856.6, -224.3, 859.3), 21.65, 25.75, K, 'roofdark', F, 2); b.top(rect(-229.0, 856.6, -224.3, 859.3), 21.65, K, down=True); b.box(-224.8, low, 858.9, .4, 6.7, .4, K)
    R = rect(-229.0, 901., -222.0, 905.)                                     # the stair goes down eastward under a sloping glass roof
    for z, m in ((901., -1), (905., 1)): b.quad([(-229., 15.8, z), (-222., 15.8, z), (-222., 22.0, z), (-229., 25.4, z)], (0, 0, m), K, F, [(0, 0), (7, 0), (7, 6.2), (0, 9.6)])
    b.quad([(-222., 15.8, 901.), (-222., 15.8, 905.), (-222., 22., 905.), (-222., 22., 901.)], (1, 0, 0), K, F, [(0, 0), (4, 0), (4, 6.2), (0, 6.2)]); b.quad([(-229., 25.4, 901.), (-222., 22., 901.), (-222., 22., 905.), (-229., 25.4, 905.)], (.44, .9, 0), 'tsglass')
def curved(w, txt, u, width, y, h, o0, o1, m, font='DejaVu Serif'):
    """Letters set one by one along a curved line y(u)."""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    f = FontProperties(family=font, weight='bold'); adv = [TextPath((0, 0), c + '|', size=100, prop=f).get_extents().x1 if c != ' ' else 62. for c in txt]; s = width / sum(adv); x = u - width / 2
    for c, a in zip(txt, adv):
        q = x + a * s / 2; t = math.atan2(y(q + .05) - y(q - .05), .1); x += a * s
        if c == ' ': continue
        k = len(w.s.P); w.text(c, 0, 0, h, o0, o1, m, font); C, Q = math.cos(t), math.sin(t); org = w.p(0, 0, 0)
        for i in range(k, len(w.s.P)):                                       # turn and carry the finished letter to its place
            p = w.s.P[i]; du = (p[0] - org[0]) * w.t[0] + (p[2] - org[2]) * w.t[1]; dv = p[1] - org[1]; o = (p[0] - org[0]) * w.n[0] + (p[2] - org[2]) * w.n[1]; w.s.P[i] = w.p(q + du * C - dv * Q, y(q) + du * Q + dv * C, o)

LANDMARKS = [
    dict(id='trolley_barns', name='Trolley Square, tram barns', at=(-204., 811.), ground=1291 + 15.6, fn=lifted(barn, 15.6), flood=(1., .80, .55), refs=[(-150, 760, 1311.7), (-205, 762, 1311.1), (-262, 762.5, 1310.3), (-275, 800, 1310.1), (-134, 800, 1311.5), (-180, 860, 1309.5)],
         skip=[41527646], clear=[rect(-280, 766, -138, 856)], outline=[rect(-269, 765.5, -137.6, 856.5), rect(-280, 832, -269, 856)])]
