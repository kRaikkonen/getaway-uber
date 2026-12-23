# University of Utah, fifth part: the four sandstone and brick halls of Presidents Circle, the Crocker Science Center.
# Plans: OSM, moved onto the lidar; heights: lidar; faces: Commons photographs and a drone film, looked at in the browser only.
from kit import *

# ---- The common type (1899-1914): a lowest storey under a rough string course, a middle storey with square heads, a top storey under round arches, a frieze of lattice brick, wide eaves on brackets, a hipped roof.
#      Levels are read off "Alfred C. Emery Building (36017241323).jpg" (Ben P L, CC BY-SA 2.0) and hang from the eaves (E), because the ground slopes.
mat('hlbrick', (.315, .245, .150), .9, 'brick', 1.7, var=.25); mat('hllattice', (.265, .190, .115), .9, 'brick', 1.1, var=.6); mat('hlrough', (.245, .160, .108), .95, 'stone', 2.2, grime=.4)
mat('hlred', (.235, .105, .062), .85, 'plaster', 2.6, grime=.35); mat('hleave', (.315, .265, .155), .7, 'plaster', 3., grime=.3); mat('hltower', (.075, .042, .036), .6, 'metal', .8, grime=.2)
mat('hlgrey', (.135, .128, .120), .9, 'slate', 2.2, var=.3); mat('hlbrown', (.185, .120, .088), .9, 'slate', 2.2, var=.3); mat('hlhip', (.33, .32, .29), .7, 'none', 9.); mat('hlwood', (.36, .185, .055), .6, 'wood', 1.6); mat('hlgold', (.24, .20, .12), .6, 'none', 9.)
HL = dict(frame=(.050, .040, .034), glass=(.50, .60, .68), mirror=.16, fw=.09, room=0, lit=.35, cool=.35, blinds=.55)
def hpane(w, h, px=1, py=2, **k): return Pat(w, h, 0, None, 0, None, .05, 0, px, py, **{**HL, **k})
def side_of(b, poly, nx, nz): return max(b.walls(poly), key=lambda w: w.n[0] * nx + w.n[1] * nz)
def hall(b, F, E, wall, faces, roofy, roof='hlgrey', towers=(), over=1.2):
    """wall: outline of the walls; F: the way the front looks; faces: {'f','b','l','r'} (seen from the front) -> dict(top, mid, low: axes from the middle; arch: which of the top ones are round; pipes, shields, extra holes and a function for the porch)."""
    b.m = 'hlbrick'; b.small = .8; b.floodf = lambda x, y, z, n: .16 * max(0, 1 - y / 12); fw = side_of(b, wall, *F); t = fw.t; W = dict(f=fw, b=side_of(b, wall, -F[0], -F[1]), r=side_of(b, wall, *t), l=side_of(b, wall, -t[0], -t[1]))
    for k, w in W.items():
        q = faces.get(k, {}); L = w.L; m = L / 2; top, mid, low = q.get('top', []), q.get('mid', q.get('top', [])), q.get('low', q.get('mid', q.get('top', []))); flat = q.get('flat', ()); ex = q.get('holes', [])
        if b.lod or q.get('plain'):                                                  # the far level, and faces no picture shows: the type's rhythm as a pattern
            w.face(0, L, 0, E - 10.2, 0, None, Pat(L / max(len(low), 1), E - 10.2, L / max(len(low), 1) / 2 - .7, L / max(len(low), 1) / 2 + .7, max(.4, E - 12.4), E - 10.5, .2, 0, 1, 2, **HL) if low else None, len(low) or None, 1)
            if top: c = L / len(top); w.face(0, L, E - 10.2, E - 5.3, 0, None, Pat(c, 4.9, c / 2 - .72, c / 2 + .72, 1.45, 4.1, .2, 0, 1, 2, **HL), len(top), 1); w.face(0, L, E - 5.3, E, 0, None, Pat(c, 5.3, c / 2 - .72, c / 2 + .72, .8, 3.2, .2, 1, 1, 2, **HL), len(top), 1)
            else: w.face(0, L, E - 10.2, E, 0)
            if not b.lod: w.box(-.1, L + .1, E - 10.35, E - 9.95, 0, .14, 'hlrough'); w.box(-.1, L + .1, 0, max(.35, E - 13.), 0, .12, 'hlrough', bottom=False)
        else:
            H = []
            for u in low: H.append(Hole(m + u, E - 12.35, 1.5, 1.95, 0, .28, hpane(1.5, 1.95, 1 if q.get('one') else 2), 'hlbrick'))
            for u in mid: H.append(Hole(m + u, E - 8.75, 1.48, 2.65, 0, .28, hpane(1.48, 2.65), 'hlbrick', None, (.14, .2, .08)))
            for u in top: H.append(Hole(m + u, E - 4.45, 1.48, 2.42, 0 if u in flat else 1, .28, hpane(1.48, 2.42, 1, 2), 'hlbrick', None, (.1, .16, .07), seg=6))
            H += [Hole(m + h[0], *h[1:]) for h in ex] if ex and isinstance(ex[0], tuple) else ex
            w.holes(0, L, 0, E - 1.95 if top else E, H, None) if top else w.holes(0, L, 0, E, H, None)
            if top: w.face(0, L, E - 1.95, E, .03, 'hllattice'); w.quad([(0, E - 1.95, 0), (L, E - 1.95, 0), (L, E - 1.95, .03), (0, E - 1.95, .03)], (0, -1, 0), 'hllattice', None, None, .7)
            # archivolts on one impost line
            for u in top:
                if u in flat: w.box(m + u - .85, m + u + .85, E - 6.05 + 4.02, E - 1.75, 0, .06, 'hlrough'); continue
                r, y = .74, E - 4.45 + 2.42 - .74; P = lambda g: [(m + u + (r + g) * math.cos(a * math.pi / 6), y + (r + g) * math.sin(a * math.pi / 6)) for a in range(7)]; i, o = P(.02), P(.36); w.band(i, o, .09); w.edge(o, 0, .09)
            if top:
                e = sorted([(m + u - 1.0, m + u + 1.0) for u in top]); c = -.02
                for a, d in e + [(L + .02, L + 1)]:
                    if a > c + .15: w.box(c, a, E - 2.88, E - 2.72, 0, .07, 'hlbrick')
                    c = max(c, d)
                for u in mid: w.box(m + u - .8, m + u + .8, E - 6.1, E - 5.72, 0, .02, 'hlrough', bottom=False)
            sk = q.get('gap', []); c = -.1
            for a, d in [(m + x0, m + x1) for x0, x1 in sk] + [(L + .1, L + 1)]: w.box(c, a, E - 10.35, E - 9.95, 0, .14, 'hlrough'); c = d
            c = -.1
            for a, d in [(m + x0, m + x1) for x0, x1 in sk] + [(L + .1, L + 1)]: w.box(c, a, 0, max(.35, E - 13.), 0, .12, 'hlrough', bottom=False); c = d
            for u in (.55, L - .55): w.box(u - .6, u + .6, max(.35, E - 13.), E - 10.35, 0, .09, 'hlrough')
            for u in (.9, L - .9): w.oval(u, E - 1.15, .52, .52, .03, .1, 'hlbrick', 12)
            n = round((L + 1.6) / 1.05)
            for j in range(n + 1): u = -.8 + (L + 1.6) * j / n; w.box(u - .07, u + .07, E - .52, E - .26, 0, over - .12, 'hleave', top=0)
            w.box(-.05, L + .05, E - .75, E - .5, 0, .1, 'hleave')
            for u in q.get('pipes', ()):
                x, y, z = w.p(m + u, 0, .16); b.bar((x, .2, z), (x, E - 2.1, z), .06, 'hleave'); x1, _, z1 = w.p(m + u, 0, over - .1); b.bar((x, E - 2.1, z), (x1, E - .5, z1), .06, 'hleave')
            for u in q.get('shields', ()): w.box(m + u - .72, m + u + .72, E - 3.35, E - 3.05, 0, .2, 'hlred'); w.box(m + u - .55, m + u + .55, E - 4.2, E - 3.35, 0, .13, 'hlred'); w.boss(m + u, E - 3.75, .36, .36, .13, .27, 'hlred', 8); w.box(m + u - .2, m + u + .2, E - 4.6, E - 4.2, 0, .12, 'hlred')
        if 'porch' in q: q['porch'](b, w, m, E)
    G = grow(wall, over); b.top(G, E - .26, 'hleave', down=True, ao=.55); d = min(W['f'].L, W['l'].L) / 2 + over - .05
    for w in b.walls(G): w.face(0, w.L, E - .26, E + .02, 0, 'hleave')
    b.hip(G, E + .02, roofy - E, d, roof)
    if not b.lod:                                                                     # pale caps on the hips and the ridge
        g, r = cw(G), grow(G, -d)
        for p, q in zip(g, r): b.bar((p[0], E + .06, p[1]), (q[0], roofy + .02, q[1]), .09, 'hlhip')
        a = sorted({(round(x, 1), round(z, 1)) for x, z in r}); b.bar((*a[0][:1], roofy + .04, a[0][1]), (a[-1][0], roofy + .04, a[-1][1]), .09, 'hlhip')
    slope = lambda x, z: E + min(min(-(x - w.a[0]) * w.n[0] - (z - w.a[1]) * w.n[1] for w in b.walls(G)) / d, 1.) * (roofy - E)
    ang = math.atan2(t[1], t[0])
    for x, z, s, y in towers:
        lo = slope(x, z) - 1.4; b.box(x, lo, z, s, y - .9 - lo, s, 'hltower', a=ang); c = lambda k: [(x + math.cos(ang) * u * k - math.sin(ang) * v * k, z + math.sin(ang) * u * k + math.cos(ang) * v * k) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b.top(c(s / 2 + .4), y - .9, 'hltower', down=True); b.extrude(c(s / 2 + .4), y - .9, y - .72, 'hltower', None); b.frustum(c(s / 2 + .4), y - .72, c(.25), y, 'hltower', 'hltower')
    return W, slope
def eyebrow(b, x, z, nx, nz, E, slope):
    """A low triangular vent on the slope that falls to (nx, nz)."""
    if b.lod: return
    y = slope(x, z); t = (nz, -nx); A, B_, C = (x - t[0] * 1.1, y - .02, z - t[1] * 1.1), (x + t[0] * 1.1, y - .02, z + t[1] * 1.1), (x, y + .75, z); back = 1.5; D = (x - nx * back, y + .75, z - nz * back)
    b.tri([A, B_, C], (nx, 0, nz), 'hltower'); b.tri([A, C, D], None, 'hltower'); b.tri([C, B_, D], None, 'hltower')
def fan_door(b, w, m, y0, half, crown, E, wood='hlgold', red=True, leaves=4, name=None, sh=.95):
    """What stands in the big round arch: doors, a transom with the name, the fan light; the arch ring of red stone."""
    r = half; ys = crown - r; P = lambda g: [(m + (r + g) * math.cos(a * math.pi / 12), ys + (r + g) * math.sin(a * math.pi / 12)) for a in range(13)]
    if not b.lod and red:
        i, o = P(.0), P(sh); w.band(i, o, .16, 'hlred'); w.edge(o, 0, .16, 'hlred'); w.edge(i, -.3, .16, 'hlred', True, .8); w.box(m - .28, m + .28, crown - .1, crown + sh + .45, .16, .36, 'hlred')
        for e in (-1, 1): a, c = sorted((m + e * (r - .02), m + e * (r + 1.35))); w.box(a, c, ys - .75, ys, 0, .24, 'hlred'); a, c = sorted((m + e * r, m + e * (r + .75))); w.box(a, c, y0, ys - .75, 0, .12, 'hlrough', bottom=False)
    if not b.lod:
        w.box(m - r, m + r, ys - .55, ys, -.42, -.25, wood); w.box(m - r, m - r + .18, y0, ys - .55, -.42, -.25, wood); w.box(m + r - .18, m + r, y0, ys - .55, -.42, -.25, wood)
        if name: w.text(name, m, ys - .38, .155, -.25, -.23, 'hltower', 'DejaVu Sans', 'normal')
def stairs(b, w, m, half, y0, o0, n, run=.32, mat='hlred', cheek=None, yb=0.):
    k0 = 0 if not b.lod else 0; N = n if not b.lod else 2; rr = run * n / N
    for k in range(N): w.box(m - half, m + half, yb - .6, y0 - (k + 1) * (y0 - yb) / (N + 1), o0 + k * rr, o0 + (k + 1) * rr, mat, bottom=False, sides=not cheek, always=True)
    if cheek:
        for e in (-1, 1): a, c = sorted((m + e * half, m + e * (half + .8))); w.box(a, c, yb - .6, y0 + cheek, 0, o0 + .9, mat, bottom=False, always=True); w.box(a, c, yb - .6, max(yb + .5, y0 * .45), o0 + .9, o0 + n * run, mat, bottom=False)

T3 = lambda c, s=2.2: [c - s, c, c + s]; T2 = lambda c, s=1.05: [c - s, c + s]
def door_hole(half, y0, crown, dark=(.10, .085, .055), leaves=4):
    return (y0, half * 2, crown - y0, 1, .42, Pat(half * 2, crown - y0, 0, None, 0, None, .04, 0, leaves, 3, **{**HL, 'frame': dark, 'fw': .22, 'room': 3, 'lit': 1.}), 'hlred', None, None, None, 12)

# Alfred Emery Building. West front: the photograph; north end: drone film "University of Utah campus" at 7:48 (3 windows, a wide arch, 3). South end and east side unseen: the type's windows, the annex plain.
def emery(b):
    E = 14.35; x0, z0, x1, z1 = 1663.9, -18.8, 1685.5, 25.2; f = T3(-17.2, 2.35) + T3(-7.75) + T2(0) + T3(7.75) + T3(17.2, 2.35); nd = [u for u in f if abs(u) > 2]; y0, half, cr = 2.0, 1.9, 7.0
    def porch(b, w, m, E):
        fan_door(b, w, m, y0, half, cr, E, name='ALFRED C. EMERY BUILDING'); stairs(b, w, m, 2.4, y0, 1.6, 9, cheek=1.15); w.box(m - 2.4, m + 2.4, -.6, y0, 0, 1.6, 'hlred', bottom=False, always=True); w.box(m - 2.4, m + 2.4, E - 6.05, E - 4.62, 0, .14, 'hlred')
        if not b.lod: w.box(m - 2.6, m + 2.6, E - 4.8, E - 4.62, .14, .24, 'hlred')
    e = T3(-6.9) + T3(6.9)
    F = dict(f=dict(top=f, mid=nd, low=nd, holes=[(0., *door_hole(half, y0, cr))], pipes=(-12.4, 12.4), shields=(-3.5, 3.5), gap=[(-3.4, 3.4)], porch=porch), l=dict(top=e, mid=e, low=e, holes=[(0., E - 8.75, 3.2, 3.3, 2, .28, hpane(3.2, 3.3, 3, 2), 'hlbrick')], pipes=(-9.9, 9.9)), r=dict(top=e, plain=1), b=dict(top=T3(-17.2, 2.35) + T3(-7.75) + T3(7.75) + T3(17.2, 2.35), plain=1))
    W, S = hall(b, (-1, 0), E, rect(x0, z0, x1, z1), F, 20.35, 'hlbrown', [(1678.1, -5.7, 3.1, 24.5), (1678.1, 13.2, 3.1, 24.5)])
    for z in (-13.5, 2.9, 19.): eyebrow(b, 1667.4, z, -1, 0, E, S)
    b.hips = 0; b.gableroof(1678.6, 1.0, 1686.7, 5.2, 16.4, 1.7, 'x', 'hlbrown', 'hlbrick'); b.side(1678.6, 1., 1686.0, 5.2, 'n').face(0, 7.4, 14.4, 16.4, 0); b.side(1678.6, 1., 1686.0, 5.2, 's').face(0, 7.4, 14.4, 16.4, 0); b.side(1678.6, 1., 1686.7, 5.2, 'e').face(0, 4.2, 14.4, 16.4, 0)
    b.extrude(rect(1685.5, 1.4, 1695.6, 9.5), 0, 13.2, 'hlbrick', 'roofwhite'); b.extrude(rect(1695.6, -1.3, 1700.4, 9.5), 0, 13.4, 'hlbrick', 'roofwhite')

# James Talmage Building: "James Talmage Building.jpg" (MrSchmidt, CC BY-SA 4.0: north-east end), "... (36686743681).jpg" (Ben P L, CC BY-SA 2.0: the front), the same film. The south-west end is unseen.
def quad_at(O, A, u0, u1, v0, v1, left=True):
    l = math.hypot(A[0] - O[0], A[1] - O[1]); u = ((A[0] - O[0]) / l, (A[1] - O[1]) / l); v = (u[1], -u[0]) if left else (-u[1], u[0]); return cw([(O[0] + u[0] * a + v[0] * c, O[1] + u[1] * a + v[1] * c) for a, c in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]), u, v
def col_porch(b, w, m, E, y0, W2, dep, cols, mat='hlred'):
    """Columns, architrave, a balcony with balusters."""
    yd = E - 6.0; w.box(m - W2 - .1, m + W2 + .1, yd - 1.15, yd - .25, 0, dep, mat, always=True); w.box(m - W2 - .3, m + W2 + .3, yd - .25, yd, 0, dep + .22, mat, always=True); w.box(m - W2 - .2, m + W2 + .2, -.6, y0, 0, dep + .25, mat, bottom=False, always=True)
    if b.lod: return w.box(m - W2, m + W2, yd, yd + 1., dep - .25, dep, mat, always=True)
    for u in cols:
        x, _, z = w.p(m + u, 0, dep - .42); b.lathe(x, z, [(.44, y0), (.44, y0 + .16), (.33, y0 + .32), (.29, yd - 1.75), (.30, yd - 1.7), (.47, yd - 1.2), (.47, yd - 1.15)], mat, 12)
    for e in (-1, 1): a, c = sorted((m + e * W2, m + e * (W2 - .5))); w.box(a, c, y0, yd - 1.15, 0, .2, mat, bottom=False); w.box(a, c, yd, yd + 1.05, dep - .5, dep, mat, bottom=False); a, c = sorted((m + e * W2, m + e * (W2 - .25))); w.box(a, c, yd + .85, yd + 1.0, 0, dep - .5, mat); w.box(a, c, yd, yd + .15, 0, dep - .5, mat, bottom=False)
    w.box(m - W2 + .5, m + W2 - .5, yd + .85, yd + 1.0, dep - .3, dep - .05, mat); n = round((2 * W2 - 1) / .36)
    for k in range(n): x, _, z = w.p(m - W2 + .5 + (k + .5) * (2 * W2 - 1) / n, 0, dep - .18); b.lathe(x, z, [(.06, yd), (.11, yd + .32), (.05, yd + .85)], mat, 5)
def talmage(b):
    E = 13.75; q, u, v = quad_at((1715.23, -3.38), (1750.99, -31.08), 1.2, 44.4, -.7, 20.1); pp = 9.3; f = T3(-17.2, 2.35) + T2(-9.4, 1.1) + T3(0) + T2(pp, 1.05) + T3(17.2, 2.35); nd = [k for k in f if abs(k - pp) > 2]; y0, half, cr = 1.45, 1.75, 5.7
    def porch(b, w, m, E): m = m + pp; col_porch(b, w, m, E, y0, 3.3, 2.7, (-2.85, -2.05, 2.05, 2.85)); fan_door(b, w, m, y0, half, cr, E, red=False, name='JAMES E. TALMAGE BUILDING'); stairs(b, w, m, 3.4, y0, 2.95, 8)
    ne = [-8., -5.75, -3.5, .2, 2.1, 5.7, 8.3]; se = T3(-17.2, 2.35) + [-9.6, -7.3, -5., -2.7] + T2(2.6) + T2(9.2) + T3(17.2, 2.35)
    F = dict(f=dict(top=f, mid=nd, low=nd, holes=[(pp, *door_hole(half, y0, cr))], pipes=(-12.4, 12.4), gap=[(pp - 3.6, pp + 3.6)], porch=porch), l=dict(top=ne, mid=[-8., -5.75, -3.5, 5.7, 8.3], low=[-8., -5.75, 5.7, 8.3], holes=[(1.15, E - 8.75, 3.1, 3.2, 2, .28, hpane(3.1, 3.2, 3, 2), 'hlbrick'), (1.15, .35, 2.7, 2.75, 0, .4, hpane(2.7, 2.75, 3, 1, room=3, fw=.14), 'hlrough')], pipes=(-9.9, 9.9)), b=dict(top=se, plain=1), r=dict(top=T3(-6.6) + T3(6.6), plain=1))
    at = lambda a, c: (1715.23 + u[0] * a + v[0] * c, -3.38 + u[1] * a + v[1] * c)
    hall(b, v, E, q, F, 19.7, 'hlgrey', [(*at(a, c), 2.7, 18.7) for a in (12.9, 33.5) for c in (3.9, 15.4)])

# LeRoy Cowles Building: "LCB .jpg" (south-east end and front), "LeRoy Cowles Building.jpg" (the porch) (MrSchmidt, CC BY-SA 4.0). North-east side and north-west end unseen but for the drone's roof view.
def cowles(b):
    E = 13.75; O = (1702.9, -159.35); q, u, v = quad_at(O, (1737.02, -133.01), 1.2, 43.8, 1.0, 21.3); pp = -9.2; f = T3(-17., 2.3) + T2(pp, .95) + T3(-3.4, 1.95) + T3(3.3, 1.95) + T2(9.6, 1.05) + T3(17., 2.3); nd = [k for k in f if abs(k - pp) > 1.6]; y0, half, cr = 1.3, 1.75, 5.55
    def porch(b, w, m, E): m = m + pp; col_porch(b, w, m, E, y0, 3.0, 2.3, (-2.4, 2.4)); fan_door(b, w, m, y0, half, cr, E, 'hlwood', True, name='LEROY E. COWLES BUILDING', sh=.6); stairs(b, w, m, 3.0, y0, 2.55, 7)
    se = T2(-7.6, 1.25) + T3(0) + T2(7.6, 1.25); ds = [a for a in se if abs(a) > 3]
    def side(b, w, m, E): stairs(b, w, m, 1.5, 1.1, 1.1, 6, cheek=.6); w.box(m - 1.5, m + 1.5, -.6, 1.1, 0, 1.1, 'hlred', bottom=False, always=True)
    F = dict(f=dict(top=f, mid=nd, low=nd, holes=[(pp, *door_hole(half, y0, cr, (.36, .185, .055)))], pipes=(-12.6, 12.6), shields=(-.05,), gap=[(pp - 3.3, pp + 3.3)], porch=porch), r=dict(top=se, low=ds, holes=[(0., 1.1, 2.3, 3.2, 1, .4, Pat(2.3, 3.2, 0, None, 0, None, .04, 0, 2, 2, **{**HL, 'frame': (.36, .185, .055), 'fw': .3, 'room': 3}), 'hlrough', (.3, .1))], pipes=(-9.7, 9.7), porch=side, gap=[(-2.3, 2.3)]), l=dict(top=se, plain=1), b=dict(top=T3(-17., 2.3) + T3(-9.6, 1.95) + T3(9.6, 1.95) + T3(17., 2.3), plain=1))
    at = lambda a, c: (O[0] + u[0] * a + v[0] * c, O[1] + u[1] * a + v[1] * c); W, S = hall(b, (-v[0], -v[1]), E, q, F, 19.4, 'hlgrey', [(*at(a, 13.6), 3.4, 22.2) for a in (14., 31.5)])
    for a in (9.5, 35.5): eyebrow(b, *at(a, 3.6), -v[0], -v[1], E, S)
    eyebrow(b, *at(3.8, 11.), -u[0], -u[1], E, S); eyebrow(b, *at(41.2, 11.), u[0], u[1], E, S)
    b.extrude([(1700.4, -171.2), (1705.7, -166.9), (1708.8, -170.2), (1713.9, -176.8), (1707., -182.2), (1701.7, -175.6), (1698.7, -178), (1695.7, -174.1)][::-1], 0, 12.45, 'hlbrick', 'roofwhite')
    c = at(8., 19.); b.box(c[0], 14., c[1], 1.6, 5.3, 1.6, 'hlbrick', a=math.atan2(u[1], u[0])); g = at(22., 19.5); r = quad_at(O, (1737.02, -133.01), 19.6, 24.4, 17.5, 21.4)[0]; b.extrude(r, 14., 17.2, 'hlbrick', None); b.frustum(grow(r, .4), 17.2, [at(22., 19.4)], 19., 'hlgrey')

# John A. Widtsoe Building: "Jon Widtsoe Building .jpg" (MrSchmidt, CC BY-SA 4.0): the east side and the north end. The west and south sides are unseen: the type's rhythm.
def widtsoe(b):
    E = 13.7; k = lambda *u: [27.9 - a for a in u]; ro = k(26., 28.2, 30.1, 33., 35.2, 37.1); f = k(3.4, 5.9, 8.4, 10.9, 17., 19.2, 21.4) + ro + k(45.3, 47.6, 49.9); se = T3(-17.5, 2.3) + T3(-6., 2.) + T3(6., 2.) + T3(17.5, 2.3)
    F = dict(f=dict(top=f, flat=ro, pipes=k(14., 24., 41.)), r=dict(top=[8.], plain=0), l=dict(top=T3(-6.3) + T3(6.3), plain=1), b=dict(top=T3(-23., 2.3) + T3(-13.) + T3(-4.2) + T3(4.2) + T3(13.) + T3(23., 2.3), plain=1))
    W, S = hall(b, (1, 0), E, rect(1663.9, -217.6, 1684., -161.2), F, 19.3, 'hlbrown', over=.95)
    b.gableroof(1677.5, -185.2, 1684.6, -179.3, 16.0, 1.5, 'x', 'hlbrown', 'hlbrick', eave=.3)
    for d in 'nse':
        w = b.side(1677.5, -185., 1683.9, -179.5, d); w.face(0, w.L, 13.9, 16.0, 0, 'hlbrick')
        if d == 'e' and not b.lod: [w.box(w.L / 2 + u - .75, w.L / 2 + u + .75, 14.35, 15.7, 0, .06, 'hltower') for u in (-1.2, 1.2)]
    b.box(1675.2, 18., -187., 1.3, 2.9, 1.3, 'hlbrick'); b.box(1676.2, 17.4, -196.3, 2.6, 2.7, 2.2, 'machine'); b.extrude(rect(1665.5, -221., 1680.5, -217.6), 0, 12.3, 'hlbrick', 'roofwhite')

# ---- Crocker Science Center: the George Thomas Building of 1935 ("Utah Museum of Natural History.jpeg", Tricia Simpson, CC BY-SA 3.0: the front to the Circle) and the wing of 2018 to the south
#      ("2000x1333-Crocker-Ext-F.jpg", Max Acee, CC BY-SA 4.0: its south side, one end, and the old side face). Both ends of the wing carry the same glass bay in OSM's plan. The board over the portal showed the former museum: left blank.
mat('cktan', (.355, .300, .215), .8, 'concrete', 3., course=.62, block=1.25, joint=.012, js=.3, grime=.35); mat('cktrim', (.375, .320, .232), .75, 'plaster', 3., grime=.35); mat('ckseam', (.36, .36, .35), .5, 'metal', 3., course=60., block=.6, joint=.04, js=.5, grime=.2)
mat('cknew', (.265, .235, .200), .9, 'brick', 1.7, course=.2, block=.8, joint=.01, js=.4, alt=(.165, .150, .135), var=.45); mat('ckpent', (.400, .390, .370), .55, 'metal', 2.4, grime=.15); mat('ckconc', (.330, .325, .300), .85, 'concrete', 3., grime=.3); mat('ckmetal', (.080, .085, .095), .45, 'metal', 2.4, course=1.4, block=1.5, joint=.02, js=.5, grime=.15); mat('ckfin', (.045, .043, .042), .5, 'metal', 2., grime=.1)
CK = dict(frame=(.30, .30, .275), glass=(.50, .58, .60), mirror=.13, fw=.07, room=0, lit=.4, blinds=.65); CN = dict(frame=(.05, .052, .056), glass=(.46, .58, .64), mirror=.2, fw=.06, room=0, lit=.6, cool=.4, blinds=.25)
def crocker(b):
    b.m = 'cktan'; b.small = .7; b.floodf = lambda x, y, z, n: .10 * max(0, 1 - y / 14); x0, x1, z0, z1 = 1562., 1621.7, -10.6, 28.8; T = 14.9; q = rect(x0, z0, x1, z1); pn = lambda w, h, px, py, **k: Pat(w, h, 0, None, 0, None, .05, 0, px, py, **{**CK, **k})
    # the front to the Circle
    w = b.side(x0, z0, x1, z1, 'n'); L, m = w.L, w.L / 2; ax = [s * (6.25 + 4.32 * k) for k in range(6) for s in (-1, 1)]
    if b.lod: w.face(0, L, .8, 7.2, 0, None, Pat(4.32, 6.4, 1.15, 3.2, 1.8, 4.6, .3, 0, 2, 2, **CK), 14, 1); w.face(0, L, 7.2, T, 0, None, Pat(4.32, T - 7.2, 1.15, 3.2, .8, 4.9, .3, 0, 2, 3, **CK), 14, 1); w.face(0, L, 0, .8)
    else:
        H = [Hole(m + u, 2.7, 2.05, 2.6, 0, .3, pn(2.05, 2.6, 2, 2), None, None, (.1, .2, .1)) for u in ax if abs(u) > 7] + [Hole(m + u, 2.7, 1.0, 2.6, 0, .3, pn(1., 2.6, 1, 2), None, None, (.1, .2, .1)) for u in (-5.7, 5.7)]
        for u, ww in [(a, 2.05) for a in ax] + [(0, 2.05), (-2.5, .85), (2.5, .85)]: H += [Hole(m + u, 8.0, ww, 3.0, 0, .3, pn(ww, 3., 1, 2) if ww < 1 else Pat(ww, 3., 0, None, 0, None, .05, 0, 3, 2, **CK), None, None, (.12, .22, .12)), Hole(m + u, 11.2, ww, .85, 0, .3, None, None, None, None, 'ckfin')]
        w.holes(0, L, 0, T, H)
        # the portal: three arches between small columns
        P = [Hole(4.25 + u, 1.45, 1.55, 3.3, 1, 1.2, Pat(1.55, 3.3, 0, None, 0, None, .05, 0, 2, 2, **{**CK, 'frame': (.05, .04, .03), 'fw': .16, 'room': 3}), 'cktrim', (.14, .06)) for u in (-2.15, 0, 2.15)]
        w2 = Wall(b, w.p(m + 4.25, 0, 1.4)[::2], w.p(m - 4.25, 0, 1.4)[::2]); w2.holes(0, 8.5, 0, 6.6, P, 'cktrim'); w.box(m - 4.25, m + 4.25, 0, 6.6, 0, 1.4, 'cktrim', front=False, bottom=False); w.box(m - 4.5, m + 4.5, 6.6, 7.0, 0, 1.75, 'cktrim'); w.box(m - 4.3, m + 4.3, 7., 7.35, 0, 1.5, 'cktrim', bottom=False)
        for u in (-3.2, -1.08, 1.08, 3.2): x, _, z = w2.p(4.25 + u, 0, .12); b.lathe(x, z, [(.2, 1.45), (.15, 1.7), (.14, 3.6), (.24, 3.95)], 'cktrim', 8)
    w.box(-.05, L + .05, 0, 1.9, 0, .12, 'cktrim', bottom=False); w.box(m - 5., m + 5., 0, 1.45, 0, 3., 'ckconc', bottom=False, always=True)
    for k in range(3): w.box(m - 5. - .3 * k, m + 5. + .3 * k, 0, 1.45 - .16 * (k + 1), 3. + .32 * k, 3.32 + .32 * k, 'ckconc', bottom=False)
    # the sides: four rows of windows, the lowest in the foot
    for d in 'we':
        w = b.side(x0, z0, x1, z1, d); L = w.L; n = 9; c = L / n
        w.face(0, L, -1.4, 1.4, 0, None, Pat(c, 2.8, c / 2 - .65, c / 2 + .65, .75, 2.0, .3, 0, 1, 1, **CK) if d == 'w' else None, n if d == 'w' else None, 1); w.face(0, L, 1.4, 5.8, 0, None, Pat(c, 4.4, c / 2 - .65, c / 2 + .65, .8, 3.4, .3, 0, 1, 2, **CK), n, 1); w.face(0, L, 5.8, 10., 0, None, Pat(c, 4.2, c / 2 - .65, c / 2 + .65, .9, 3.4, .3, 0, 1, 2, **CK), n, 1); w.face(0, L, 10., T, 0, None, Pat(c, T - 10., c / 2 - .65, c / 2 + .65, .9, 2.7, .3, 0, 1, 1, **CK), n, 1); w.box(-.05, L + .05, -1.4, 1.3, 0, .1, 'cktrim', bottom=False)
        w = b.side(x0, z0, x1, z1, 's'); w.face(0, 6., -1.4, T) if d == 'w' else w.face(w.L - 6.5, w.L, -1.4, T)
    b.moulding(q, 12.9, [(0, -.1), (.12, 0), (.12, .3), (.34, .42), (.34, .62), (0, .75)], 'cktrim'); b.moulding(q, T - .25, [(0, -.05), (.1, 0), (.1, .25), (0, .25)], 'cktrim')
    for d in 'nwe':
        w = b.side(x0, z0, x1, z1, d); w.dentils(0, w.L, 12.72, 12.9, 0, .14, .5, .5, 'cktrim')
        for k in range(1, 14 if d == 'n' else 9): w.boss(w.L * k / (14 if d == 'n' else 9), 14.25, .3, .22, 0, .12, 'cktrim', 6)
    i = rect(1566.4, -6.2, 1617.3, 24.4); b.frustum(q, T - .02, i, 17.1, 'ckseam'); c = rect(1573., 1.5, 1608.5, 28.4); b.top(rect(1566.4, -6.2, 1617.3, 28.4), 17.1, 'roofwhite', holes=[c]); b.top(c, 15., 'roofwhite'); b.extrude(rect(1579.5, 11., 1605.5, 21.8), 14.9, 16.5, 'ckmetal', 'roofwhite'); b.extrude(rect(1589.8, 4.6, 1601., 9.2), 14.9, 17.1, 'ckmetal', 'roofwhite')
    # the new wing
    X0, X1, Z0, Z1 = 1561.6, 1621.8, 31.1, 43.0; w = b.side(X0, Z0, X1, Z1, 's'); L = w.L; n = 15; c = (L - 1.6) / n; w.face(0, L, -1.7, 1.4, 0, 'ckconc'); gl = Pat(c, 4., .12, c - .12, .1, 3.75, .15, 0, 3, 1, **{**CN, 'fw': .12})
    if b.lod: w.face(0, L, 1.4, 6., 0, 'cknew', Pat(c, 4.6, c / 2 - .55, c / 2 + .55, .02, 3.4, .2, 0, 1, 1, **CN), n, 1); w.face(0, L, 6., 11.6, 0, 'cknew', Pat(c, 5.6, c / 2 - .9, c / 2 + .9, .0, 3.7, .2, 0, 2, 1, **{**CN, 'fw': .4}), n, 1)
    else:
        H = []
        for k in range(n): u = .8 + c * (k + .5); H += [Hole(u + .3, 1.44, 1.15, 3.4, 0, .3, Pat(1.15, 3.4, 0, None, 0, None, .05, 0, 1, 1, **CN)), Hole(u - .75, 1.44, .35, 3.4, 0, .3, None, None, None, None, 'ckfin'), Hole(u - .72, 5.9, .72, 3.75, 0, .3, Pat(.72, 3.75, 0, None, 0, None, .05, 0, 1, 1, **CN)), Hole(u + .52, 5.9, .72, 3.75, 0, .3, Pat(.72, 3.75, 0, None, 0, None, .05, 0, 1, 1, **CN))]
        w.holes(0, L, 1.4, 11.6, H, 'cknew')
    w.face(0, L, 11.6, 15.7, -.25, 'ckfin', gl, n, 1); w.quad([(0, 11.6, -.25), (L, 11.6, -.25), (L, 11.6, 0), (0, 11.6, 0)], (0, 1, 0), 'ckfin'); w.box(0, L, 15.55, 15.95, -.3, .1, 'ckfin', always=True)
    if b.lod: w.quad([(0, 15.9, .1), (L, 15.9, .1), (L, 16.45, 2.3), (0, 16.45, 2.3)], (0, 1, .1), 'ckfin'); w.quad([(0, 16.4, 2.3), (L, 16.4, 2.3), (L, 15.85, .1), (0, 15.85, .1)], (0, -1, 0), 'ckfin')
    else:
        for k in range(n + 1): u = .8 + c * k; w.quad([(u - .05, 15.6, .0), (u + .05, 15.6, .0), (u + .05, 16.4, 2.3), (u - .05, 16.4, 2.3)], (0, -1, 0), 'ckfin'); [w.quad([(u + e * .05, 15.75, 0), (u + e * .05, 15.95, 0), (u + e * .05, 16.5, 2.3), (u + e * .05, 16.3, 2.3)], w.N(e, 0, 0), 'ckfin') for e in (-1, 1)]
        for k in range(8): o = .3 + k * .28; w.box(-.6, L + .6, 16.0 + .24 * o, 16.05 + .24 * o, o, o + .1, 'ckfin')
    for d in 'we':
        w = b.side(X0, Z0, X1, Z1, d); L = w.L; f = (lambda a, c_: (a, c_)) if d == 'w' else (lambda a, c_: (L - c_, L - a)); bz = (2.5, 5.6); lo = -1.7
        w.face(*f(bz[1], L), lo, 1.4, 0, 'ckconc'); w.face(*f(0, bz[0]), lo, 1.4, 0, 'ckconc'); w.face(*f(*bz), lo, .2, 0, 'ckconc'); w.face(*f(bz[1], L), 1.4, 11.6, 0, 'cknew'); w.face(*f(0, bz[0] - .9), 1.4, 15.7, 0, 'cknew'); w.face(*f(bz[0] - .9, bz[0]), 1.4, 15.7, 0, 'cknew'); w.face(*f(bz[1], L), 11.6, 15.9, 0, 'ckmetal')
        u0, u1 = f(*bz); g = Pat(1.03, 2., 0, None, 0, None, .05, 0, 1, 1, **{**CN, 'room': 3}); w.box(u0, u1, .2, 8.6, 0, .95, 'ckfin', always=True, front=False); w.face(u0, u1, .2, 8.6, .95, 'ckfin', g, 3, 4); w.face(u0, u1, 8.6, 15.9, .02, 'ckfin', g, 3, 3)
        if not b.lod: [w.face(a, a + .01, 0, .01) for a in ()]; w.box(u0 - .02, u1 + .02, 4.3, 4.65, .95, 1.0, 'ckmetal'); w.box(u0 - .02, u1 + .02, .2, .5, .95, 1.0, 'ckmetal')
    b.side(X0, Z0, X1, Z1, 'n').face(0, X1 - X0, -1.7, 15.7, 0, 'cknew'); b.top(rect(X0, Z0, X1, Z1), 15.65, 'roofwhite'); b.extrude(rect(1567.4, 28.4, 1615.4, 31.1), -1.5, 17.1, 'ckfin', None, Pat(2.4, 4.6, .05, None, .3, None, .05, 0, 2, 1, **CN))
    b.extrude([(1567.7, 28.4), (1578., 28.4), (1578., 22.5), (1605.6, 22.5), (1605.6, 28.4), (1615.4, 28.4), (1615.4, 42.1), (1597.2, 42.1), (1597.2, 37.6), (1584.4, 37.6), (1584.4, 42.1), (1567.7, 42.1)], 15.6, 20.15, 'ckpent', 'roofwhite')
    for x in (1586.5, 1589.7, 1592.8): b.lathe(x, 39.3, [(.55, 15.6), (.55, 22.9)], 'steel', 10)

LANDMARKS = [
    dict(id='emery_building', name='Alfred C. Emery Building', at=(1675., 3.), ground=1419.9, fn=emery, flood=(1., .82, .58), refs=[(1658, 3, 1419.9)], skip=[33633033], outline=[rect(1662.8, -20, 1686.6, 26.4), rect(1686.6, -1.3, 1700.4, 9.5)]),
    dict(id='talmage_building', name='James E. Talmage Building', at=(1725., -23.), ground=1423.3, fn=talmage, flood=(1., .82, .58), refs=[(1712, -28, 1423.3)], skip=[33633031], outline=[quad_at((1715.23, -3.38), (1750.99, -31.08), 0, 45.6, -1.9, 21.3)[0]]),
    dict(id='cowles_building', name='LeRoy E. Cowles Building', at=(1712., -155.), ground=1424.7, fn=cowles, flood=(1., .82, .58), refs=[(1712, -138, 1424.7)], skip=[33632525], outline=[quad_at((1702.9, -159.35), (1737.02, -133.01), 0, 45., -.2, 22.5)[0]]),
    dict(id='widtsoe_building', name='John A. Widtsoe Building', at=(1674., -190.), ground=1422.4, fn=widtsoe, flood=(1., .82, .58), refs=[(1660, -190, 1422.2)], skip=[33632476], outline=[rect(1663, -218.6, 1684.8, -160.3)]),
    dict(id='crocker_science', name='Crocker Science Center', at=(1591., 17.), ground=1415.1, fn=crocker, flood=(1., .84, .62), refs=[(1590, -16, 1416.6), (1590, 47, 1415.7)], skip=[33632671], outline=[rect(1561.2, -11.2, 1622, 45.4)]),
]
