# Main Street's towers: Wells Fargo Center, One Utah Center, Walker Center
import kit
from kit import *
mat('wfgranite', (.36, .335, .31), .45, 'plaster', 3., course=1.35, block=1.5, joint=.025, js=.3, grime=.15); mat('wfdark', (.085, .078, .078), .35, 'plaster', 3., course=1.5, block=1.5, joint=.03, js=.5, grime=.15, alt=(.07, .066, .066), var=.4); mat('wfdot', (.05, .05, .055), .4, 'none', 4.)
mat('wfcrown', (.075, .135, .13), .45, 'metal', 3., course=3., block=3., joint=.03, js=.3, grime=.2); mat('signgold', (1., .68, .16), .5, 'none', 9.); mat('signwhite', (.15, .28, .70), .5, 'none', 9.); mat('signblue', (.04, .17, .75), .5, 'none', 9.); kit.GLOW |= {'signgold', 'signwhite', 'signblue'}
mat('wfsteel', (.50, .52, .53), .45, 'metal', 2., metal=.1, grime=.1); mat('wflet', (.82, .82, .80), .5, 'none', 9.); mat('wkalta', (.02, .20, .72), .4, 'none', 9.); mat('wkink', (.03, .035, .05), .5, 'none', 9.); kit.GLOW |= {'wflet', 'wkalta'}
WG = dict(glass=(.30, .60, .74), mirror=.55, fw=.07, frame=(.14, .24, .27), lit=.22, cool=.6, blinds=.15)

def wells(b):
    """A triangle on Main Street: mirror glass behind a granite grid of two-storey squares, a green steel crown."""
    G, D = 'wfgranite', 'wfdark'; b.m = G; b.small = .8; b.floodf = lambda x, y, z, n: .25 * math.exp(-y / 9.) + (.5 if y > 111 else 0)
    T, M, F0 = 110.5, 8.09, 5.33; W = 6.19
    grid = Pat(W, M, .56, W - .56, .70, M - .62, .10, 0, 4, 4, **WG); flush = Pat(W / 4, M / 4, .03, W / 4 - .03, .03, M / 4 - .03, .02, 0, 1, 1, **{**WG, 'fw': .02, 'frame': (.10, .19, .22)}); dgrid = Pat(W, 9., 1.05, W - 1.05, 1.5, 7.4, .2, 0, 3, 3, **WG); lob = Pat(3.1, F0, .1, 3., 0, F0 - .7, .3, 0, 2, 2, room=3, lit=.9, cool=.1, glass=(.4, .5, .5), mirror=.15, frame=(.05, .05, .05))
    def panel(w, u0, u1, n, y0=F0, end=0):
        """n granite bays; end: which end has the terrace cut out of the top storey."""
        f = round((T - y0) / M); p = (u1 - u0) / n; a, e = (u0 + p, u1) if end < 0 else (u0, u1 - p) if end > 0 else (u0, u1)
        w.face(u0, u1, y0, T - M, 0, G, grid, n, f - 1); w.face(a, e, T - M, T, 0, G, grid, n - abs(end), 1)
        if end: q = u0 if end < 0 else e; w.holes(q, q + p, T - M, T, [Hole(q + p / 2, T - M + .4, p - 1.5, M - 1.1, 0, 3.2, None, mat=G, back='wfcrown')], G)
        if not b.lod:
            for i in range(n + 1):
                for j in range(1, f): u = u0 + i * p; u = min(max(u, u0 + .36), u1 - .36); v = y0 + j * M; w.quad([(u - .36, v - .32, .015), (u + .36, v - .32, .015), (u + .36, v + .4, .015), (u - .36, v + .4, .015)], w.N(), 'wfdot')
    def base(w): w.face(0, w.L, 0, F0, 0, D, lob)
    A, Bp = (-1756., 38.7), (-1721., 73.7); C, E = (-1721.1, 97.2), (-1756.1, 132.2)
    for a, c, end in ((A, Bp, 1), (C, E, -1)): w = b.wall(a, c); base(w); panel(w, 0, w.L, 8, end=end)
    ch = [Bp, (-1725.2, 78.2), (-1721., 82.5), (-1724.1, 85.7), (-1721.1, 88.7), (-1725.4, 93.), C]
    for i, (a, c) in enumerate(zip(ch[:-1], ch[1:])): w = b.wall(a, c); w.face(0, w.L, 0, T, 0, 'dark', flush)
    for r in ([(-1721., 82.5), Bp, (-1725.2, 78.2)], [C, (-1721.1, 88.7), (-1725.4, 93.)]):
        for w in b.walls(r):
            if abs(w.n[0]) > .95: w.face(0, w.L, 0, F0, 0, D, lob); w.face(0, w.L, F0, F0 + 7 * M, 0, G, grid, 1, 7)
        b.top(r, F0 + 7 * M, 'roof')
    for a, c in ((( -1756., 38.7), (-1759.2, 38.7)), ((-1759.2, 132.2), (-1756.1, 132.2))): w = b.wall(a, c) if b.wall(a, c).n[1] * (1 if a[1] > 100 else -1) > 0 else b.wall(c, a); w.face(0, w.L, 0, 29.6, 0, D); w.face(0, w.L, 29.6, T, 0, G); [w.face(0, w.L, F0 + j * M - .35, F0 + j * M + .4, .015, 'wfdot') for j in range(4, 13)] if not b.lod else None
    n1, n2 = (-1759.2, 88.5), (-1759.2, 82.8)                              # the west face: granite bays at the ends, plain mirror to the notch
    for s in (0, 1):
        w = b.wall((-1759.2, 132.2), n1) if s else b.wall(n2, (-1759.2, 38.7)); L = w.L; g = 5 * W; q0, q1 = (L - g, L) if s else (0, g); q0, q1 = (q0, q1) if (abs(w.p(q0 if not s else q1, 0)[2] - (132.2 if s else 38.7)) < 1) else ((0, g) if s else (L - g, L)); left = q0 < 1
        o0, o1 = (q0, q1 - W) if left else (q0 + W, q1); i0 = o1 if left else o0 - W; w.face(o0, o1, 0, F0, 0, D, lob, 8, 1); panel(w, o0, o1, 4, end=-1 if left else 1); a, e = (q1, L) if left else (0, q0); FT = F0 + 2 * M
        w.face(i0, i0 + W, FT, T - M, 0, G, grid, 1, 10); w.face(i0, i0 + W, T - M, T, 0, G, grid, 1, 1); w.face(a, e, FT, T, 0, 'dark', flush)
        # between the dark corners: a pale steel frame of round columns, pipes and crosses; the glass stands three metres behind it
        r0, r1 = (i0, L) if left else (0, i0 + W); R = 3.; q_ = dict(frame=(.10, .11, .12), fw=.05, lit=.7, cool=.15, blinds=0., room=0); w.face(r0, r1, 0, 5.5, -R, D, Pat((r1 - r0) / 9, 5.5, .04, None, .05, None, .05, 0, 1, 2, glass=(.10, .11, .12), mirror=.14, **q_), 9, 1); w.face(r0, r1, 5.5, FT, -R, 'dark', Pat((r1 - r0) / 9, (FT - 5.5) / 4, .04, None, .3, None, .05, 0, 1, 1, glass=(.14, .19, .23), mirror=.26, **q_), 9, 4)
        w.quad([(r0, FT, -R), (r1, FT, -R), (r1, FT, 0), (r0, FT, 0)], (0, -1, 0), D, ao=.5)
        for u, s_ in ((r0, 1), (r1, -1)): w.quad([(u, 0, -R), (u, FT, -R), (u, FT, 0), (u, 0, 0)], w.N(s_, 0, 0), D, ao=.7)
        us = [r0 + .7 + (r1 - r0 - 1.4) * k / 3 for k in range(4)]
        for u in us: x, _, z = w.p(u, 0, -.35); b.lathe(x, z, [(.5, 0), (.5, FT)], 'wfsteel', 10)
        pipe = lambda u0, v0, u1, v1, r=.13, o=-.3: b.bar(w.p(u0, v0, o), w.p(u1, v1, o), r, 'wfsteel', 5)
        w.box(r0, r1, FT - .5, FT, -.6, .05, 'wfsteel', always=True); w.box(r0, r1, 5.55, 5.95, -.5, -.05, 'wfsteel', always=True)
        if not b.lod:
            for v in (5.1, 10.2, 12., 12.7, 14.7, 17.3, 18.): pipe(r0, v, r1, v)
            for k in range(3):
                if k == (0 if left else 2): continue                              # no crosses in the bay beside the granite
                for j in (0, 1): h_ = (us[k + 1] - us[k] - 1.) / 2; x0_ = us[k] + .5 + j * h_; pipe(x0_, 6., x0_ + h_, 10.2, .09); pipe(x0_, 10.2, x0_ + h_, 6., .09); pipe(x0_ + h_, 5.8, x0_ + h_, 10.2, .09) if j == 0 else None
        for k, h in ((0, 29.6), (1, 29.6), (2, 20.6), (3, 20.6)):            # dark granite climbing the corner
            u = q0 + k * W if left else q1 - (k + 1) * W; w.face(u, u + W, F0, h, .12, D, Pat(W, 8.1 if h > 25 else 7.6, 1.05, W - 1.05, 1.2, 6.7, .2, 0, 3, 3, **WG)); w.box(u, u + W, h - .3, h, 0, .3, D, always=False)
    for a, c in ((n1, (-1756.5, 85.6)), ((-1756.5, 85.6), n2)): w = b.wall(a, c); w = w if w.n[0] < 0 else b.wall(c, a); w.face(0, w.L, 0, T, 0, 'dark', flush)
    out = [(-1759.2, 38.7), A, Bp, *ch[1:-1], C, E, (-1759.2, 132.2), n1, (-1756.5, 85.6), n2]; b.top(out, T, 'roofwhite')
    # the podium steps down to the street corners in dark granite
    steps = [([(-1753.3, 38.7), A, (-1746.7, 48.), (-1746.8, 38.8)], 29.6), ([(-1746.8, 38.8), (-1746.7, 48.), (-1738.1, 56.6), (-1738., 38.8)], 20.6), ([(-1738.1, 47.3), (-1738.1, 56.6), Bp, (-1721., 55.8), (-1729.6, 55.8), (-1729.6, 47.3)], 11.7), ([E, (-1746.9, 132.2), (-1747., 123.1)], 29.6), ([(-1747., 123.1), (-1746.9, 132.2), (-1738.3, 132.3), (-1738.2, 114.3)], 20.6), ([(-1738.2, 114.3), (-1738.2, 124.), (-1729.8, 124.1), (-1729.7, 115.4), (-1721.2, 115.4), C], 11.7), ([(-1738.3, 132.3), (-1738.2, 124.), (-1729.8, 124.1), (-1729.7, 115.4), (-1721.2, 115.4), (-1721.4, 132.3)], 6.)]
    for p, h in steps:
        for w in b.walls(p):
            if abs(abs(w.n[0]) - abs(w.n[1])) > .3 and w.L > 1: w.face(0, w.L, 0, F0, 0, D, lob); h > 6.1 and w.face(0, w.L, F0, h, 0, D, Pat(4.3, 8., .8, 3.5, 1.3, 6.5, .2, 0, 3, 3, **WG)); w.face(0, w.L, F0, h, 0, D) if h < 6.1 else None
        b.top(p, h, 'roof')
    rot = [(-1753.3, 38.7), (-1750.7, 36.), (-1746.2, 33.4), (-1739.8, 32.9), (-1735.7, 33.6), (-1730.3, 35.8), (-1726.6, 38.9), (-1721., 38.9), (-1721., 44.1), (-1719.2, 46.7), (-1716.5, 50.5), (-1715.9, 52.3), (-1714.8, 56.1), (-1715.1, 62.4), (-1716.3, 67.), (-1718.1, 70.5), Bp, (-1746.7, 48.)]; b.extrude(rot, 0, 6., D, 'roof', Pat(2.2, 6., .1, 2.1, .2, 5., .15, 0, 1, 2, **{**WG, 'lit': .7, 'room': 3}), 1)
    if not b.lod:                                                              # the corner of 300 South: tenant and bank, on both streets
        for w, u in ((b.side(-1759.2, 88.5, -1738., 132.2, 'w'), 43.7 - 6.2), (b.side(-1759.2, 88.5, -1738., 132.2, 's'), 6.6)): w.text('ENERGYSOLUTIONS', u + (-.3 if w.n[0] < -.5 else .3), 12.6, .84, .2, .2, 'wflet', 'Georgia', 'bold', simp=.05); w.text('WELLS FARGO', u + (2.6 if w.n[0] < -.5 else -2.6), 5.15, .62, .08, .08, 'signgold', 'DejaVu Serif', simp=.04)
    # the crown
    K = 'wfcrown'; ring = [(-1759.2, 38.0), (-1755.6, 38.), (-1720.6, 73.), (-1720.6, 80.5), (-1723.6, 85.5), (-1720.6, 90.5), (-1720.6, 98.), (-1755.6, 133.), (-1759.2, 133.), (-1759.2, 89.5), (-1756.4, 85.5), (-1759.2, 81.5)]; o, i = grow(ring, 1.5), grow(ring, -1.6)
    y0, y1 = 113.7, 116.4
    for w in b.walls(o, 0): w.face(0, w.L, y0, y1, 0, K)
    for k in range(len(o)):
        j = (k + 1) % len(o); b.quad([(o[k][0], y1, o[k][1]), (o[j][0], y1, o[j][1]), (i[j][0], y1, i[j][1]), (i[k][0], y1, i[k][1])], (0, 1, 0), K); b.quad([(o[k][0], y0, o[k][1]), (o[j][0], y0, o[j][1]), (i[j][0], y0 - .9, i[j][1]), (i[k][0], y0 - .9, i[k][1])], None if False else (0, -1, 0), K, ao=.7)
        L = math.hypot(i[j][0] - i[k][0], i[j][1] - i[k][1])
        if L > .3: nx, nz = -(i[j][1] - i[k][1]) / L, (i[j][0] - i[k][0]) / L; b.quad([(i[k][0], y0 - .9, i[k][1]), (i[j][0], y0 - .9, i[j][1]), (i[j][0], y1, i[j][1]), (i[k][0], y1, i[k][1])], (nx, 0, nz), K)
    pent = [(-1754.5, 57.), (-1743., 57.), (-1727., 73.), (-1727., 97.5), (-1743., 113.5), (-1754.5, 113.5)]; b.extrude(pent, T, 116.4, K, 'roofwhite'); b.lathe(-1733.9, 85.5, [(4.4, 116.4), (4.4, 121.9), (0, 122.)], 'machine', 16)
    for a in (A, Bp, C, E, (-1744.3, 50.3), (-1732.7, 62.), (-1732.8, 109.), (-1744.4, 120.6), (-1758.6, 40.), (-1758.6, 57.), (-1758.6, 72.), (-1758.6, 98.), (-1758.6, 114.), (-1758.6, 131.)): cx, cz = -1743., 85.4; d = math.hypot(cx - a[0], cz - a[1]); q = (a[0] + (cx - a[0]) / d * 1.4, a[1] + (cz - a[1]) / d * 1.4); b.bar((q[0], T - .3, q[1]), (q[0], y0, q[1]), .28, K)
    if not b.lod:
        for a, c in (((-1757.5, 56.), (-1746., 50.)), ((-1757.5, 57.), (-1748., 47.)), ((-1757.5, 115.), (-1746., 121.)), ((-1757.5, 114.), (-1748., 124.))): b.bar((a[0], 115.6, a[1]), (c[0], 115.6, c[1]), .3, K)
    b.bar((-1741, 116, 80), (-1741, 131.5, 80), .16, 'redglow' if False else 'machine'); b.bar((-1739, 116, 90), (-1739, 126, 90), .1, 'machine')
    q = grow(ring, 1.5); w = b.wall(q[6], q[7]); w.text('WELLS FARGO', w.L * .56, 113.7, 2.2, 0, .35, 'signgold', 'DejaVu Serif'); w = b.wall(q[8], q[9]); w.text('WELLS FARGO', w.L * .5, 113.7, 2.2, 0, .35, 'signgold', 'DejaVu Serif')

mat('ougranite', (.285, .215, .185), .5, 'plaster', 3., course=1.88, block=1.35, joint=.02, js=.25, grime=.15, alt=(.265, .20, .172), var=.3); mat('oulight', (.44, .385, .345), .5, 'plaster', 3., course=.94, block=1.35, joint=.02, js=.25, grime=.1); mat('oucopper', (.22, .15, .13), .5, 'metal', 3., course=40, block=.6, joint=.04, js=.3)
def oneutah(b):
    """Four gabled granite slabs in a chequer of two pinks round a core of black glass; a copper pyramid."""
    G, Li = 'ougranite', 'oulight'; b.m = G; b.small = .7; b.floodf = lambda x, y, z, n: .4 * math.exp(-y / 8.) + (.45 if y > 86 else 0); F = 3.77; Y0 = 13.; N = 20; EV = Y0 + N * F
    bg = dict(glass=(.20, .20, .24), mirror=.22, frame=(.24, .15, .06), lit=.10, cool=.2, blinds=0); black = Pat(1.35, F / 2, .03, 1.32, .03, F / 2 - .03, .02, 0, 1, 1, **bg, fw=.02)
    win = lambda p: Pat(p, F, .75, p - .75, .95, 2.85, .12, 0, 2, 1, glass=(.42, .5, .58), mirror=.24, frame=(.10, .08, .07), fw=.06, lit=.3, cool=.4, blinds=.3); low = Pat(3.9, 6.5, .5, 3.4, 0, 5.2, .5, 0, 2, 2, room=3, lit=.8, cool=.1, glass=(.4, .4, .4), mirror=.15, frame=(.08, .06, .05))
    def granite(w, n, y0=Y0, y1=EV, floors=N, ground=True):
        L = w.L; p = L / n
        if ground: w.face(0, L, 0, 6.5, 0, G, low); w.face(0, L, 6.5, Y0, 0, G, Pat(p, 6.5, .75, p - .75, 2.2, 4.9, .15, 0, 2, 2, glass=(.42, .5, .58), mirror=.24, frame=(.10, .08, .07), lit=.3), n, 1)
        w.face(0, L, y0, y1, 0, G, win(p), n, floors)
        if b.lod: return
        for j in range(floors):
            v = y0 + j * F
            for i in range(n):
                a = i * p; w.quad([(a + .75, v + .05, .012), (a + p - .75, v + .05, .012), (a + p - .75, v + .93, .012), (a + .75, v + .93, .012)], w.N(), Li)
                for u0, u1 in ((a - .75, a + .75),) if i else ((0, .75),): w.quad([(u0, v + 1.9, .012), (u1, v + 1.9, .012), (u1, v + 2.85, .012), (u0, v + 2.85, .012)], w.N(), Li)
            w.quad([(L - .75, v + 1.9, .012), (L, v + 1.9, .012), (L, v + 2.85, .012), (L - .75, v + 2.85, .012)], w.N(), Li)
    for (x0, z0, x1, z1), d in (((-1758.7, -47.1, -1744.2, -30.9), 'w'), ((-1737.3, -69., -1721.1, -54.1), 'n'), ((-1721.1, -54., -1713.7, -38.1), 'e'), ((-1744.2, -30.9, -1728.7, -23.6), 's')):
        for q in {'w': 'wns', 'n': 'new', 'e': 'ens', 's': 'sew'}[d]:
            w = b.side(x0, z0, x1, z1, q); granite(w, 4 if q == d else max(1, round((14.5 if q != d and d in 'wn' else 7.4) / 3.65)))
            if q == d:                                                       # the gable with its round window
                L = w.L; c = L / 2; r = [(c + 1.55 * math.cos(k * math.pi / 10), EV + 2.6 + 1.55 * math.sin(k * math.pi / 10)) for k in range(20)]; pk = 6.4; w.poly([(0, EV), (L, EV), (L, EV + .5), (c, EV + pk), (0, EV + .5)], 0, G, [r] if not b.lod else [])
                if not b.lod: w.edge(r, -.5, 0, Li, True, .7); w.poly(r, -.5, 'dark', pat=Pat(3.1, 3.1, 0, None, 0, None, 0, 0, 2, 2, **bg, fw=.08), uv0=(c - 1.55, EV + 1.05)); g = [(c + 1.95 * math.cos(k * math.pi / 10), EV + 2.6 + 1.95 * math.sin(k * math.pi / 10)) for k in range(20)]; w.band(r, g, .12, Li, closed=True); w.edge(g, 0, .12, Li)
                for s in (-1, 1): w.quad([(c + s * (c + .25), EV + .25, .3), (c, EV + pk + .15, .3), (c, EV + pk + .15, -.5), (c + s * (c + .25), EV + .25, -.5)], None, Li); w.quad([(c + s * c, EV + .1, .3), (c, EV + pk + .15, .3), (c, EV + pk - .5, .3), (c + s * c, EV - .5, .3)], w.N(), Li)
        b.gableroof(x0, z0, x1, z1, EV + .4, 5.9, 'x' if d in 'we' else 'z', 'oucopper', None, 0, False)
    def glassy(p, y1, edges=None):
        for i, w in enumerate(b.walls(p)):
            if edges is not None and i not in edges: continue
            w.face(0, w.L, 0, 6.5, 0, G, low); w.face(0, w.L, Y0, y1, 0, 'dark', black)
            r = Hole(w.L / 2, 8.2, 2.7, 2.7, 4, .4, Pat(1, 1, px=2, py=2, fw=.1, **bg), trim=(.3, .1), mat=Li, seg=8); w.holes(0, w.L, 6.5, Y0, [r], G)
        b.top(p, y1, 'roof')
    glassy(rect(-1751.6, -54.1, -1744.2, -47.1), 92.3); glassy(rect(-1744.2, -61.4, -1737.3, -54.1), 92.3); glassy(rect(-1721.1, -61.3, -1717.4, -54.), 92.3); glassy(rect(-1728.7, -30.9, -1717.6, -27.3), 92.3)
    for p in (rect(-1755.3, -30.9, -1744.2, -23.6), rect(-1728.7, -27.3, -1717.6, -23.5), rect(-1717.6, -38.1, -1713.8, -27.3), rect(-1721.1, -65.1, -1713.7, -54.)):
        for w in b.walls(p): granite(w, max(1, round(w.L / 3.7)), Y0, Y0 + 19 * F, 19)
        b.top(p, Y0 + 19 * F, 'roof')
    core = rect(-1744.2, -54.1, -1721.1, -30.9); b.extrude(core, 84, 96.0, 'dark', None, black); b.moulding(core, 95.6, [(0, 0), (.25, .1), (.25, .5), (0, .5)], 'oucopper'); b.frustum(grow(core, .2), 96.0, [(-1732.65, -42.5)], 108.9, 'oucopper')
    pod = [(-1758.8, -5.4), (-1744.2, -5.4), (-1737.1, .9), (-1713.8, 1.), (-1713.8, -27.3), (-1717.6, -27.3), (-1717.6, -23.5), (-1755.3, -23.6), (-1755.3, -30.9), (-1758.8, -31.)]
    for p in (pod, rect(-1713.8, -55.3, -1706.8, -36.5)): b.extrude(p, 0, 9.2, G, 'roof', Pat(4.2, 9.2, .5, 3.7, .3, 5.6, .4, 0, 2, 2, room=3, lit=.6, cool=.1, glass=(.4, .4, .4), mirror=.15, frame=(.08, .06, .05)), 1); b.moulding(p, 8.6, [(0, 0), (.2, .1), (.2, .6), (0, .6)], Li)
    w = b.side(-1744.2, -61.4, -1737.3, -54.1, 'n'); w.text('ONE UTAH CENTER', w.L / 2, 6.8, .55, 0, .08, 'gold', 'DejaVu Serif')

mat('walkbrick', (.118, .089, .071), .9, 'brick', 2.2, grime=.5); mat('walkterra', (.180, .148, .122), .75, 'plaster', 2.2, course=1.3, block=1.1, joint=.02, js=.35, grime=.5); mat('walkstone', (.275, .255, .22), .8, 'plaster', 2.6, course=.75, block=1.5, joint=.02, js=.4, grime=.4); mat('walkback', (.30, .28, .25), .9, 'brick', 2.2, grime=.6)
def walker(b):
    """1912, sixteen storeys of tan brick and terracotta, under the letters of its weather tower."""
    K, T, S = 'walkbrick', 'walkterra', 'walkstone'; b.m = K; b.small = .5; b.floodf = lambda x, y, z, n: .35 * math.exp(-y / 14.) + (.35 if y > 45 else .05)
    x0, x1, z0, z1 = -1759., -1733.4, -134.2, -108.1; H = 55.8; F = 3.85; k = dict(glass=(.40, .44, .46), mirror=.12, lit=.3, cool=.25, blinds=.35, frame=(.045, .04, .035), fw=.08)
    def front(w, L0=0., L1=None, n=12, top=H, m=K):
        L1 = w.L if L1 is None else L1; g = round((L1 - L0) / 4.27); full = top == H; p = (L1 - L0) / n; ys = [9., 12.9]
        rows(w, [(0, 5., g, 3.3, .8, 3.7, 0, 1, 1, dict(room=3, lit=.35, mat=S, depth=.5)), (5., 9., g, 3.3, .3, 2.7, 0, 3, 1, dict(mat=S, depth=.5)), (9., 12.9, n, 1.35, .9, 2.2, 0, 1, 2, dict(mat=S))], S, L0, L1, base=k)
        nf = 8 if full else 2; y1 = 12.9 + nf * F; w.face(L0, L1, 12.9, y1, 0, m, Pat(p, F, p / 2 - .68, p / 2 + .68, .85, 3.05, .4, 0, 1, 2, **k), n, nf)
        for y, h, o in ((9., .4, .35), (12.9, .5, .4)): w.box(L0, L1, y - h, y, 0, o, S)
        w.box(L0, L1, 4.9, 5.25, 0, .2, S)
        for i in range(g + 1): u = min(max(L0 + i * (L1 - L0) / g, L0 + .45), L1 - .45); w.box(u - .45, u + .45, 0, 8.6, 0, .28, S)
        if full:
            rows(w, [(y1, y1 + F, n, 1.35, .95, 2.15, 0, 1, 2, dict(mat=K)), (y1 + F, y1 + 2 * F, n, 1.35, .8, 2.3, 0, 1, 2, dict(mat=T)), (y1 + 2 * F, H - .0, n, 1.35, .5, 2.2, 0, 1, 2, dict(mat=T))], T, L0, L1, base=k); w.box(L0, L1, y1 - .1, y1 + .45, 0, .35, T); w.box(L0, L1, y1 + F - .2, y1 + F + .4, 0, .35, T)
            for i in range(3, n - 1): u = L0 + i * p; w.box(u - .32, u + .32, 13., y1 - .4, 0, .28, K, bottom=False)          # the long brick piers
            for i in range(1, n): u = L0 + i * p; w.box(u - .28, u + .28, y1 + F + .4, H - 1.5, 0, .16, T, bottom=False)
            if not b.lod:
                for i in (0, 1, n - 2, n - 1):                                # framed windows at the corners
                    for j in range(8): v = 12.9 + j * F + .85; c = L0 + (i + .5) * p; [w.box(a, e, q0, q1, 0, .14, T, bottom=False) for a, e, q0, q1 in ((c - .95, c - .68, v - .1, v + 2.45), (c + .68, c + .95, v - .1, v + 2.45), (c - .95, c + .95, v + 2.2, v + 2.5), (c - 1., c + 1., v - .28, v))]
        else: w.box(L0, L1, y1 - .4, y1 + .2, 0, .5, T)
    s = b.wall((-1713.4, z1), (x0, z1)); sL = s.L; tw = x1 - x0; s0 = s.p(0, 0)[0] < -1750
    front(b.side(x0, z0, x1, z1, 's')); front(b.side(x0, z0, x1, z1, 'w'))
    front(b.side(x1, -121.9, -1713.4, z1, 's'), n=10, top=21.7); e = b.side(x1, -121.9, -1713.4, z1, 'e'); front(e, n=6, top=21.7); b.top(rect(x1, -113.4, -1713.4, z1), 21.6, 'roof'); b.top(rect(x1, -121.9, -1713.4, -113.4), 17.7, 'roof'); b.extrude(rect(-1727., -120.8, -1716., -114.6), 17.7, 19.7, 'machine', 'roof'); q = b.side(x1, -121.9, -1713.4, -113.4, 'n'); q.face(0, q.L, 0, 17.8, 0, 'walkback'); q = b.side(x1, -113.4, -1713.4, z1, 'n'); q.face(0, q.L, 17.7, 21.6, 0, 'walkback')
    ell = [(x0, z0), (-1746., z0), (-1746., -121.9), (x1, -121.9), (x1, z1), (x0, z1)]                     # the plain light court behind
    pb = Pat(3.1, F, .85, 2.25, .95, 2.95, .3, 0, 1, 2, **k)
    for w in b.walls(ell):
        if w.n[0] > .5 or w.n[1] < -.5: w.face(0, w.L, 0, 12.9, 0, 'walkback'); w.face(0, w.L, 12.9, H, 0, 'walkback', pb, None, 11)
    b.top(ell, 55.1, 'roof'); b.parapet(ell, 55.1, H - 55.1, .35, T)
    for d in 'sw':
        w = b.side(x0, z0, x1, z1, d); L = w.L; w.box(0, L, H - 1.5, H - .9, 0, .45, T); n = 22
        for i in range(n if not b.lod else 0): u = (i + .5) * L / n; w.box(u - .18, u + .18, H - 1.2, H - .35, 0, 1.1, T)
    b.moulding(ell, H - .4, [(0, 0), (1.35, 0), (1.35, .35), (1.55, .55), (1.55, .8), (0, .85)], T, edges=[i for i, w in enumerate(b.walls(ell)) if w.n[1] > .5 and w.L > 15 or w.n[0] < -.5])
    for w, u0, u1 in ((b.wall((-1746., z0), (-1746., -121.9)), 0, 1.6), (b.wall((x1, -121.9), (x1, z1)), 0, 1.6)): pass
    # the penthouse and its letters
    p = rect(-1756.3, -127.6, -1745.2, -116.); n = 4
    for w in b.walls(p): L = w.L; rows(w, [(55.1, 57.5, 0), (57.5, 61.2, 4, 1.2, .8, 2.1, 0, 1, 2), (61.2, 64.6, 4, 1.2, .6, 2.1, 0, 1, 2)], T, base=k); w.face(0, L, 64.6, 66.2, 0, T); w.box(0, L, 57.1, 57.6, 0, .25, T); w.dentils(0, L, 64.9, 65.6, 0, .75, 1.1, .4, T); [w.box(u, u + .7, 57.6, 64.6, 0, .18, T) for u in (0, L - .7)]
    b.moulding(p, 65.6, [(0, 0), (.95, 0), (1.1, .5), (0, .6)], T); b.top(p, 66.2, 'roof')
    for i, w in enumerate(b.walls(grow(p, .7))): L = w.L; w.box(0, L, 66.2, 66.6, -.5, 0, 'dark'); w.text('CENTER', L / 2, 66.7, 2.35, -.1, .35, 'signwhite'); w.box(.3, L - .3, 66.6, 69., -.35, -.2, 'dark', always=True)
    if not b.lod:
        for x, z in [(-1756.3 + 11.1 * i, -127.6 + 11.6 * j) for i in (0, 1) for j in (0, 1)] + [(-1756.3 + 11.1 * .3, -127.6), (-1756.3 + 11.1 * .7, -116.)]: b.lathe(x, z, [(.3, 69.), (.5, 69.4), (.35, 70.2), (.2, 70.6), (.24, 70.9), (0, 71.1)], T, 6)
    cx, cz = -1750.75, -121.7; q = 4; y0, y1, r0, r1 = 67., 87.1, 3.55, 1.05; lev = 9                      # the lattice, corners to the four winds
    cor = lambda t, a: (cx + math.cos(a) * (r0 + (r1 - r0) * t) * 1.0, y0 + (y1 - y0) * t, cz + math.sin(a) * (r0 + (r1 - r0) * t))
    for a in range(4):
        A, C = a * math.pi / 2, (a + 1) * math.pi / 2; b.bar(cor(0, A), cor(1, A), .13, 'dark')
        for j in range(lev if not b.lod else 0): t, u = j / lev, (j + 1) / lev; b.bar(cor(t, A), cor(t, C), .07, 'dark'); b.bar(cor(t, A), cor(u, C), .05, 'dark'); b.bar(cor(u, A), cor(t, C), .05, 'dark')
        m = (A + C) / 2
        for j, ch in enumerate('WALKER'):
            t = 1 - (j + .55) / 6.25; R = (r0 + (r1 - r0) * t) * .7071 + .25; o = (cx + math.cos(m) * R, cz + math.sin(m) * R); tx, tz = -math.sin(m), math.cos(m); w = b.wall((o[0] - tx, o[1] - tz), (o[0] + tx, o[1] + tz)); w = w if w.n[0] * math.cos(m) + w.n[1] * math.sin(m) > 0 else b.wall((o[0] + tx, o[1] + tz), (o[0] - tx, o[1] - tz)); w.text(ch, w.L / 2, y0 + (y1 - y0) * t - 1.15, 2.4, 0, .3, 'signblue')
    b.extrude([cor(0, a * math.pi / 2)[::2] for a in range(4)], 66.6, 67.1, 'dark', 'dark'); inner = lambda t, s: [(cx + (x - cx) * s, cz + (z - cz) * s) for x, _, z in [cor(t, a * math.pi / 2) for a in range(4)]]; b.frustum(inner(0, .6), 67., inner(1, .6), 86.5, 'dark', 'dark')
    b.bar((-1757.6, 55, -109.6), (-1757.6, 66, -109.6), .07, 'white')
    for d, u in (('w', z1 - z0 - 7.7), ('s', 1.9)):                            # the bank at the corner: a blue triangle and dark letters over the shop windows
        w = b.side(x0, z0, x1, z1, d); t = [(u - .85, 4.55), (u + .85, 4.55), (u, 6.05)]; i = [(u - .4, 4.83), (u + .4, 4.83), (u, 5.55)]
        if b.lod: w.poly(t, .45, 'wkalta'); continue
        w.poly(t, .52, 'wkalta', [i]); w.edge(t, .3, .52, 'wkalta'); w.edge(i, .3, .52, 'wkalta', True); w.text('Altabank', u + 3.05, 4.68, .6, .4, .4, 'wkink', 'Arial', 'bold', simp=.04)

LANDMARKS = [
    dict(id='wells_fargo', name='Wells Fargo Center', at=(-1738., 85.), ground=1305.8, fn=wells, flood=(.75, .9, .85), refs=[(-1762, 85, 1305.8)], outline=[rect(-1758, 40, -1722, 131)]),
    dict(id='walker_center', name='Walker Center', at=(-1740., -121.), ground=1310.0, fn=walker, flood=(1., .78, .5), refs=[(-1762, -121, 1310.)], outline=rect(-1758, -133, -1715, -109)),
]
