# The shops on 1300 East by the university, 200 to 300 South, both sides of the street.
# Heights and places: 2023 lidar, roofs also NAIP, outlines OpenStreetMap. Looks: docs/observed_shops.md section 1 and the same films, watched in the player: 36YPDxrLuyg 203 to 220 s (winter, northward),
# LGZ7YIHfVA0 2590 to 2604 s (300 South), PaJEfsMMPRY 3749 to 3756 s (200 South). No openly licensed photograph of these shops was found on Commons. Y is metres above 1291 m. Faces nobody has seen stay plain on purpose.
import kit
from trolley_south import *
del LANDMARKS
en('bwht', '#cfcec8', .8, 'plaster', 3., grime=.3); en('bfoot', '#8d9aa6', .8, 'plaster', 3., grime=.3); en('bred', '#a8272f', .7); en('bblk', '#1b1b1d', .55); en('bpier', '#cfcabb', .85, 'plaster', 2., grime=.25); en('bhole', '#4d4a43', .9); en('brail', '#d9d8d2', .5)
mat('openred', (1., .16, .08), .4)
def hw(u, y, a, h, m, px=1, py=2, fr=WH, arch=0, sill=(.08, .12, .08), d=.13, seg=5, **k): return Hole(u, y, a, h, arch, d, G1(a, h, px, py, fr, **k), m, None, sill, None, seg)
def rows_(us, ys, a, h, m, **k): return [hw(u, y, a, h, m, **k) for y in ys for u in us]
def plate(b, p, q, y0, y1, t, face, edge, fn=None, rim=.06): cab(b, p, q, y0, y1, t, face, edge, fn, rim)
# ================================================================ B&D Burgers, 222 South (way/133337046)
def bd(b):
    b.m = W = 'enbwht'; b.small = .3; low, g = 103.6, 107.6; K = (1310.6, -13.6, 1334., -5.3); T = 111.2; R = 110.9
    b.top(rect(*K), R, 'roofwhite'); b.parapet(rect(*K), R, T - R, .25, W); rear = cw([(1296., -13.4), (1300.7, -13.4), (1305.2, -19.3), (1310.6, -19.4), (1310.6, -5.2), (1296., -5.2)]); b.top(rear, 109.8, 'roofwhite')
    for w in b.walls(rear):
        if abs(w.n[0]) > .9 and w.n[0] > 0 and w.L > 10: w.face(5.8 + 2.3, w.L, low, 110.15, 0, W); continue
        F(w, W, low, 110.)
    b.lod or cope(b, rect(*K), T, 'enbrail', .05, .07, .3)
    F(b.side(*K, 's'), W, low, T); w = b.side(*K, 'w'); F(w, W, 109.8, T)
    # north side to the car park: white, a small window with a flat arched head, the foot painted blue-grey, the red band under the roof
    n = b.side(*K, 'n'); L = n.L; h = [hw(2.7, 109.05, .95, 1.15, W, 1, 2, WH, 2)]; wall(n, 0, L, 108.35, T, h, W, trimmat='enbrail'); n.face(0, L, low, 108.35, .0, 'enbfoot'); n.box(-.02, L, 110.45, 111., 0, .14, 'enbred', always=True)
    if not b.lod: frames_(n, h, 1, 2, WF_)
    # street front. u runs from the south corner: door and glass in white frames, then the white wall
    w = b.side(*K, 'e'); L = w.L; F(w, W, 109.95, T); w.face(5.35, L, 108.3, 109.95, 0, W); w.face(5.35, L, low, 108.3, 0, 'enbfoot'); w.face(0, 5.35, low, 107.95, 0, W); w.box(1.62, 5.35, 107.9, 108.02, -.1, .08, 'enbrail') if not b.lod else None
    pane3(w, 1.62, 5.35, 107.95, 109.95, -.05, 3, (.3,), WF_, .08, .12, lit=.7); w.face(0, 1.62, 107.6, 109.95, -.05, 'dark') if b.lod else door(w, .85, 107.68, 1, 1.1, 2.12, -.04, WF_)
    if not b.lod:
        [w.box(u, u + .1, 107.6, 109.95, -.05, .06, WF_, bottom=False) for u in (.12, 1.44)]; w.box(.12, 1.54, 109.8, 109.95, -.05, .05, WF_); w.face(.0, .14, low, 109.95, 0, W); w.face(1.5, 1.64, low, 109.95, 0, W)
        w.box(2.2, 3.1, 109.2, 109.52, .02, .06, 'enbblk'); ftext(w, 'OPEN', 2.65, 109.26, .2, .075, 'openred', 'Arial Rounded MT Bold', 'normal', .07)
    # red cloth over the whole front; before it the long black board in its white frame
    a, c, y0, y1, o = -.05, L + .15, 109.95, 111.1, 1.15; w.quad([(a, y0, o), (c, y0, o), (c, y1, .03), (a, y1, .03)], w.N(0, .8, .7), 'enbred'); w.box(a, c, y0 - .22, y0, o - .02, o, 'enbred', top=0, bottom=False, always=True)
    for e, s in ((a, -1), (c, 1)): w.s.tri([w.p(e, y0, .0), w.p(e, y0, o), w.p(e, y1, .03)], w.N(s, 0, 0), 'enbred')
    if not b.lod: w.quad([(a, y0 - .01, o), (c, y0 - .01, o), (c, y1 - .02, .03), (a, y1 - .02, .03)], w.N(0, -.8, -.7), 'enbred')
    p = b.wall((w.p(L - .35, 0, 1.17)[0], w.p(L - .35, 0, 1.17)[2]), (w.p(2.25, 0, 1.17)[0], w.p(2.25, 0, 1.17)[2]))
    def names(v, m, y, h, o, wd):
        ltr(v, 'B&D BURGERS', m, y, h, o, .045, SW, None, 'Franklin Gothic Heavy', 'normal', sx=1.12, tol=.03, lean=.2, fit=wd)
        for s in (-1, 1): v.disc(m + s * (wd / 2 + .22), y + h * .42, .085, o, o + .04, SW, 8)
    p.box(0, p.L, 110.28, 111.5, 0, .14, 'enbrail', always=True); p.face(.07, p.L - .07, 110.35, 111.43, .15, 'enbblk'); b.lod or names(p, p.L / 2, 110.58, .6, .15, 4.6)
    # screen of pierced concrete blocks beside the entrance, towards the neighbour
    S = (1335.2, -7.1, 1337.9, -4.3); s = b.side(*S, 'e'); st = 109.95; q = b.side(*S, 's'); F(q, 'enbpier', low, st); s.face(0, s.L, low, st, 0, 'enbpier'); s.box(0, s.L, low, st, -.2, 0, 'enbpier', st and 'enbpier', sides=False); b.quad([(1337.7, low, -7.1), (1337.7, low, -4.3), (1337.7, st, -4.3), (1337.7, st, -7.1)], (-1, 0, 0), 'enbpier'); b.quad([(1337.9, low, -7.1), (1335.2, low, -7.1), (1335.2, st, -7.1), (1337.9, st, -7.1)], (0, 0, -1), 'enbpier'); b.quad([(1337.9, low, -4.5), (1335.2, low, -4.5), (1335.2, st, -4.5), (1337.9, st, -4.5)], (0, 0, -1), 'enbpier'); b.top(rect(1335.2, -4.5, 1337.9, -4.3), st, 'enbpier')
    if not b.lod:
        for j in range(9):
            for i in range(9): u = .36 + i * .26; y = 107.95 + j * .21; s.quad([(u - .085, y - .035, .006), (u + .045, y - .035, .006), (u + .085, y + .035, .006), (u - .045, y + .035, .006)], s.N(), 'enbhole')
        s.box(-.03, s.L + .03, st - .02, st + .06, -.24, .04, 'enbrail')
    # pole sign on the north side of the front: the second name board, under it the changeable letters
    X0, X1, Z = 1332.1, 1335.4, -16.4
    plate(b, (X0, Z), (X1, Z), 112.75, 113.95, .3, 'enbblk', 'enbblk', lambda v, o: (names(v, v.L / 2, 113.08, .52, o - .02, 2.5), [v.box(*q, o - .02, o + .01, 'enbrail', bottom=False) for q in ((.05, v.L - .05, 112.8, 112.85), (.05, v.L - .05, 113.85, 113.9), (.05, .1, 112.8, 113.9), (v.L - .1, v.L - .05, 112.8, 113.9))]), .05)
    def menu(v, o): [ftext(v, t, v.L / 2, 112.22 - .32 * k, .2, o, 'enbblk', 'Arial Narrow', 'bold', .07) for k, t in enumerate(('CHICKEN', 'BACON', 'RANCH'))]; [v.box(.06, v.L - .06, 112.17 - .32 * k, 112.185 - .32 * k, o - .03, o - .01, 'enbblk', bottom=False, sides=False) for k in range(3)]
    plate(b, (X0 + 1.1, Z), (X1 - .1, Z), 111.35, 112.62, .24, SW, 'enbblk', menu, .05); [pole(b, x, Z, low, 112.8, .07, SK) for x in (X0 + .7, X1 - .7)]
    rtu(b, [(1322.7, -8.4, 1.5, 1.5, 112.2), (1311.9, -6.9, 1.2, 1.4, 112.), (1313.4, -11., 1.2, .8, 111.6), (1317.6, -7.4, .8, 1.2, 111.6)], R); rtu(b, [(1304.6, -8.6, 1.2, 1.2, 111.1)], 109.8); vent(b, 1326.4, -10.2, R, .7); vent(b, 1329., -7.4, R, .6)
def frames_(w, hs, px, py, fr, t=.055):
    """Frames standing in the reveals of plain or flat-arched windows."""
    for H in hs:
        a, c, y0, y1 = H.x - H.w / 2, H.x + H.w / 2, H.y, H.y + H.h - (H.w * .16 if H.arch == 2 else 0); o = -H.depth
        for u in [a + t / 2] + [a + H.w * k / px for k in range(1, px)] + [c - t / 2]: w.box(u - t / 2, u + t / 2, y0, y1, o, o + .06, fr, 0, bottom=False)
        for k in range(py + 1): y = y0 + (y1 - y0 - t) * k / py; w.box(a, c, y, y + t, o, o + .05, fr, bottom=False, sides=False)
# ================================================================ Osteria Amore, 224 South (way/133337042)
en('owal', '#c2beb2', .85, 'plaster', 3., grime=.25); en('orf', '#3a3a3d', .92, 'slate', 1.8, grime=.2); en('otim', '#4e2c24', .8, 'wood', 2.2, course=.19, block=40., joint=.014, js=.9, grime=.25, alt=lin('#43251e'), var=.4); en('oeav', '#c9c6bb', .7); en('ochm', '#a58f74', .88, 'brick', 1.2, grime=.2); en('ocrm', '#c6b793', .8, 'none', 3., course=.14, block=30., joint=.012, js=.8)
def osteria(b):
    b.m = W = 'enowal'; b.small = .35; low = 103.8; H = (1320., -3.6, 1330., 6.8); E = 113.75
    [F(b.side(*H, d), W, 109. if d in 'ew' else low, E) for d in 'nw']; s = b.side(*H, 's'); e = b.side(*H, 'e')
    hs = [hw(u, y, a, h, W, px, 1, WH) for u, y, a, h, px in ((2.1, 112.15, .85, 1.0, 1), (4.6, 112.15, .6, 1.0, 1), (7.4, 112.35, 1.5, .8, 2))]; wall(s, 0, s.L, 109., E, hs, W, trimmat='enoeav'); b.lod or [frames_(s, [h], q, 1, WF_) for h, q in zip(hs, (1, 1, 2))]
    he = [hw(.75, 112.2, .7, 1.2, W, 1, 2, WH)]; wall(e, 0, e.L, 111., E, he, W, trimmat='enoeav'); b.lod or frames_(e, he, 1, 2, WF_)
    hipr(b, (1319.2, -4.4, 1330.8, 7.6), E, (1322.6, 1.4, 1327.4, 1.7), 116.25, 'enorf', 'enoeav', .24); dorm(b, 'e', 1329.6, 1.5, 2.5, 114.6, 1.25, 2.6, 'enocrm', 'enoeav', 'enorf', 'hip', .55, .35, (1.05, .85), 2, 1)
    b.box(1325.2, 113.8, 6.2, 1.15, 3.3, .8, 'enochm', 'enochm'); b.lod or ([v.box(-.08, v.L + .08, 116.8, 117.05, 0, .08, 'enochm') for v in (b.side(1324.62, 5.8, 1325.78, 6.6, d) for d in 'nesw')], vent(b, 1325.2, 6.2, 117.1, .45, .12, 'enochm', False))
    # rear: flat additions, lidar only
    for q, y in (((1304.8, 3., 1316.4, 9.6), 109.05), ((1316.4, -3.3, 1320., 9.6), 110.5), ((1313.8, -.3, 1316.4, 3.), 112.9)):
        b.top(rect(*q), y, 'roofwhite'); [F(b.side(*q, d), W, low, y) for d in ('nsw' if q[0] < 1315 else 'ns')]
    F(b.side(1313.8, -.3, 1316.4, 3., 's'), W, 109., 112.9)
    # street addition: dark red-brown boards over a dark open front, a black pergola before it
    A = (1330., -3.9, 1334.7, 9.7); T = 112.65; b.top(rect(*A), 111.3, 'roof'); b.parapet(rect(*A), 111.3, T - 111.3, .2, 'enotim'); [F(b.side(*A, d), 'enotim', low, T) for d in 'ns']; b.quad([(1330., low, -3.9), (1330., low, 9.7), (1330., 111.3, 9.7), (1330., 111.3, -3.9)], (-1, 0, 0), W)
    w = b.side(*A, 'e'); L = w.L; w.face(0, L, 110.1, T, 0, 'enotim'); w.face(0, 1.1, low, 110.1, 0, 'enotim'); w.face(L - 1.1, L, low, 110.1, 0, 'enotim'); w.face(1.1, L - 1.1, low, 108.1, -.3, 'enotim'); pane3(w, 1.1, L - 1.1, 108.1, 110.1, -.3, 6, (), KF, .09, .1, lit=.5); b.lod or (w.quad([(1.1, 110.1, -.3), (L - 1.1, 110.1, -.3), (L - 1.1, 110.1, 0), (1.1, 110.1, 0)], w.N(0, -1, 0), 'enotim'), w.box(-.04, L + .04, T, T + .07, -.24, .05, KF))
    m = L - 2.3; q = [(m - 1.35, 111.75), (m - 1.2, 111.6), (m + 1.2, 111.6), (m + 1.35, 111.75), (m + 1.35, 112.2), (m + 1.2, 112.35), (m - 1.2, 112.35), (m - 1.35, 112.2)]
    if b.lod: w.poly(q, .05, 'enbblk')
    else:
        slab_(w, q, 0, .08, 'enbblk'); w.band([(m + (u - m) * .96, 111.975 + (y - 111.975) * .88) for u, y in q], q, .09, 'enbrail', closed=True); ltr(w, 'OSTERIA AMORE', m, 111.9, .27, .08, .02, SW, None, 'Franklin Gothic Demi Cond', 'normal', tol=.045, fit=2.1); w.box(m - .55, m + .55, 111.76, 111.8, .08, .1, 'enbrail', bottom=False)
        for u in (1.2, 4.3, 7.4, 10.5, L - .4): x, _, z = w.p(u, 0, 2.3); b.box(x, 106.8, z, .13, 3.1, .13, 'enbblk'); b.bar(w.p(u, 109.95, 0), w.p(u, 109.95, 2.7), .055, 'enbblk', 4)
        w.box(.6, L, 109.75, 109.9, 2.24, 2.36, 'enbblk'); [w.box(.6, L, 110., 110.05, o, o + .05, 'enbblk', bottom=False, sides=False) for o in (.6, 1.2, 1.8)]
# ================================================================ Indochine, 230 South (way/133337043)
en('ilime', '#8aa468', .75, 'plaster', 2.2, course=.2, block=.4, joint=.016, js=.75, grime=.2); en('igrn', '#33502f', .8, 'plaster', 2.); en('icor', '#8a8f8d', .55, 'metal', 1.); en('iwht', '#d5d4ce', .6)
def indochine(b):
    b.m = W = 'enbwht'; b.small = .3; low = 103.8; K = (1315.6, 11.1, 1333.9, 23.7); N_ = (1307.7, 11.1, 1315.6, 16.5); T = 111.45
    b.top(rect(*K), 111., 'roof'); b.parapet(rect(*K), 111., T - 111., .25, 'enbblk'); F(b.side(*K, 'n'), W, low, T); w = b.side(*K, 'w'); F(w, W, low, T); b.top(rect(*N_), 110.3, 'roof'); [F(b.side(*N_, d), W, low, 110.4) for d in 'nsw']
    for d in 'es':
        w = b.side(*K, d); L = w.L; w.box(0, L, 110.2, T, 0, .3 if d == 'e' else .25, 'enbblk', always=True); w.box(-.05, L + .3, 109.98, 110.2, 0, .75, 'eniwht', always=True); w.face(0, L, low, 108.2, 0, 'enbblk')
        if d == 'e': pane3(w, 0, L, 108.2, 109.98, 0, 8, (), KF, .08, .1, lit=.6)
        else: w.face(0, L, 108.2, 109.98, 0, W); pane3(w, L - 6.4, L - .3, 108.2, 109.98, .01, 4, (), KF, .08, .1, lit=.6)
    if not b.lod:
        w = b.side(*K, 'e'); ltr(w, 'InDoCHiNE', 6.1, 110.5, .72, .3, .03, SW, None, 'Segoe Print', 'bold', sx=1.05, tol=.035, fit=4.3); ltr(w, 'Vietnamese Bistro', 10.6, 110.62, .26, .3, .015, 'enbred', None, 'Georgia', 'normal', tol=.05, fit=2.3)
        w.poly([(3.2, 110.62), (3.55, 110.55), (3.5, 110.8), (3.8, 110.95), (3.45, 111.), (3.3, 111.2), (3.22, 110.95), (2.95, 110.85)], .32, 'enbred')
    # patio towards the footway: lime green block posts and low walls with a dark green foot, black beams across
    X = 1339.4; Z = [11.6, 13.7, 15.8, 17.9, 20., 22.1, 23.6]
    for k, z in enumerate(Z):
        b.box(X, 106.4, z, .62, 3.15, .42, 'enilime', 'enilime'); b.lod or b.box(X, 106.4, z, .68, 1.62, .48, 'enigrn')
        if k < 6 and k != 3: zm = (z + Z[k + 1]) / 2; b.box(X, 106.4, zm, .3, 2.1, Z[k + 1] - z - .42, 'enilime', 'enilime')
        if not b.lod: b.bar((1334.2, 109.85, z), (X + .5, 109.75, z), .07, 'enbblk', 4)
    for x in (1337.2, 1335.): b.box(x, 106.4, 23.6, .62, 3.15, .42, 'enilime', 'enilime')
    b.box(1337.2, 106.4, 23.6, 3.9, 2.1, .3, 'enilime', 'enilime'); b.lod or (b.box(X, 109.62, 17.6, .16, .16, 12.6, 'enbblk'), b.box(1337., 109.62, 17.6, .14, .16, 12.6, 'enbblk'), b.box(X, 107.4, 18.95, .06, 2., 1.5, 'enicor'), b.lathe(1338.4, 14.7, [(.02, 109.2), (.16, 109.28), (.2, 109.42), (.16, 109.56), (.02, 109.64)], 'enbred', 8))
    rtu(b, [(1323., 18.4, 1.5, 1.5, 112.4), (1326.8, 21.6, 1.8, 2.2, 112.7), (1324.4, 13., 1., 2., 111.9), (1319.2, 14.4, 1.2, 1., 112.)], 111.); vent(b, 1330., 16., 111., .7)
# ================================================================ 240 South (way/133337040), cream front with an arched parapet
en('ctan', '#a89a7f', .85, 'plaster', 3., grime=.3); en('cpal', '#c7b99b', .85, 'plaster', 3., grime=.3); en('cbrk', '#84715a', .88, course=.075, block=.28, joint=.012, js=.8, grime=.25, alt=lin('#75634c'), var=.4); en('cbrd', '#94836c', .85, 'wood', 1.4); en('ccop', '#cdcac0', .7)
def shop240(b):
    b.m = B = 'encbrk'; b.small = .35; low = 103.8; K = (1306., 25.3, 1334., 38.8); zc = 32.05; hz = 6.75
    yr = lambda z: 112.1 + 1.55 * (1 - ((z - zc) / hz) ** 2); n = 4 if b.lod else 8; Z = [K[1] + (K[3] - K[1]) * k / n for k in range(n + 1)]
    for a, c in zip(Z, Z[1:]): b.quad([(1311., yr(a), a), (1333.8, yr(a), a), (1333.8, yr(c), c), (1311., yr(c), c)], (0, 1, (c + a - 2 * zc) * .03), 'roofwhite')
    b.quad([(1306., 111.6, 25.3), (1306., 111.6, 38.8), (1311., 112.1, 38.8), (1311., 112.1, 25.3)], (-.1, 1, 0), 'roofwhite'); b.side(*K, 'w').poly([(0, low), (13.5, low), (13.5, 111.7), (0, 111.7)], 0, B)
    b.fan([(1311., 112.1, 25.3)] + [(1311., yr(z), z) for z in Z[1:-1]] + [(1311., 112.1, 38.8)], [(0, k, k + 1) for k in range(1, n)], (-1, 0, 0), B)
    for d in 'ns':                                                                             # side walls: the white coping steps down to the west
        w = b.side(*K, d); L = w.L; X = (lambda x: x - K[0]) if d == 's' else (lambda x: K[2] - x)
        for a, c, y in ((1306., 1311., 111.75), (1311., 1320., 112.35), (1320., 1334., 112.75)):
            u0, u1 = sorted((X(a), X(c))); 
            if d == 's' and a < 1310 and not b.lod: H = hw(3., 108.9, 1.05, 1.05, B, 1, 1, sill=None, d=.1); H.pane = None; H.back = 'encbrd'; w.holes(u0, u1, low, y, [H], B)
            else: w.face(u0, u1, low, y, 0, B)
            w.box(u0 - .02, u1 + .02, y, y + .13, -.35, .07, 'enccop', always=True)
    # the street front
    w = b.side(*K, 'e'); L = w.L; TN_, PL = 'enctan', 'encpal'; A = [(L / 2 + 6.05 * math.cos(math.pi * k / (6 if b.lod else 18)), 112.3 + 1.95 * math.sin(math.pi * k / (6 if b.lod else 18)) ** .9) for k in range((6 if b.lod else 18) + 1)]
    US = [(2.35, 1), (5.35, 0), (7.55, 0), (11.05, 1)]; hs = []
    for u, bd_ in US: H = hw(u, 108.2, 1.75, 2.35, TN_, 1, 1, sill=None, d=.18) if bd_ else op(u, 108.2, 1.75, 2.35, TN_, 2, (.72,), KF, .2, .07, lit=.5); hs.append(H); setattr(H, 'bd', bd_)
    for H in hs:
        if H.bd: H.pane = None; H.back = 'encbrd'
    if b.lod: w.poly([(.7, low), (L - .7, low)] + A, 0, TN_); [w.face(H.x - H.w / 2, H.x + H.w / 2, H.y, H.y + H.h, .03, 'encbrd' if H.bd else 'dark') for H in hs]
    else:
        for H in hs:
            if not H.bd: H.pane = G1(H.w, H.h, 1, 1, BK, fw=.012, lit=.5)
        w.holes(.7, L - .7, low, 110.75, hs, TN_); w.poly([(.7, 110.75), (L - .7, 110.75)] + A, 0, TN_); frames(w, [H for H in hs if not H.bd]); w.box(.7, L - .7, 110.72, 110.86, 0, .07, TN_); w.box(.7, L - .7, 107.95, 108.2, 0, .06, PL)
    for (a, ya), (c, yc) in zip(A, A[1:]): w.quad([(a, ya, -.3), (c, yc, -.3), (c, yc, .06), (a, ya, .06)], w.N(0, 1, 0), 'enccop'); b.lod or w.quad([(a, ya - .12, .06), (c, yc - .12, .06), (c, yc, .06), (a, ya, .06)], w.N(), 'enccop')
    r = [(u, y) for u, y in A]; w.quad([(0, 112., -.3), (L, 112., -.3), (L, 112.3, -.3), (0, 112.3, -.3)], w.N(0, 0, -1), TN_); w.s.fan([w.p(u, y, -.3) for u, y in r], [(0, k, k + 1) for k in range(1, len(r) - 1)], w.N(0, 0, -1), TN_)
    for a, c in ((-.05, .95), (L - .95, L + .05)): w.box(a, c, low, 112.95, -.75, .16, PL, PL, always=True); b.lod or w.box(a - .07, c + .07, 112.95, 113.1, -.82, .23, 'enccop')
    m = L / 2; w.box(m - 1.75, m + 1.75, 111.75, 113.1, 0, .07, 'enbblk', always=True)
    if not b.lod:
        [w.box(*r_, .07, .085, 'enbrail', bottom=False) for r_ in ((m - 1.67, m + 1.67, 111.82, 111.85), (m - 1.67, m + 1.67, 113., 113.03), (m - 1.67, m - 1.64, 111.82, 113.03), (m + 1.64, m + 1.67, 111.82, 113.03))]
        ftext(w, 'COMING SOON', m, 112.68, .17, .085, SW, 'Georgia', 'normal', .09); ltr(w, 'COFFEE & TONIC', m, 112.08, .44, .07, .02, SW, None, 'Copperplate Gothic Bold', 'normal', tol=.045, lean=.14, fit=2.95); [swan(w, u, 111.05, 'enbblk', .6, .42, 'enbblk', .19) for u in (2.35, 5.35, 7.55, 11.05)]
    rtu(b, [(1325.4, 28.8, 3., 1.8, 114.5), (1325.6, 31.4, 2.4, 1.4, 115.), (1321.4, 34.6, 2.4, 3.6, 115.1), (1313.6, 31., 2.4, 1.2, 114.4)], 113.)
# ================================================================ Yellow Rose, 250 South (way/133337039)
en('ygrn', '#3a3d40', .8, 'none', 3., course=.15, block=30., joint=.012, js=.8, grime=.2); en('ybrk', '#6e4a3d', .88, course=.075, block=.24, joint=.012, js=.8, alt=lin('#5d3d32'), var=.45, grime=.25); en('yrf', '#3d3c3d', .92, 'slate', 1.8, grime=.2); en('ytim', '#a08d66', .8, 'wood', 1.4); en('ysto', '#a99c7c', .9, 'stone', 1.4); en('ywht', '#d2d0c8', .7); mat('ybulb', (1., .5, .16), .4)
def yellow(b):
    b.m = G_ = 'enygrn'; b.small = .35; low = 103.8; H = (1312.2, 54.8, 1330.2, 64.9); zc = 59.8; E, T = 111.75, 114.7; s_ = (T - E) / 5.5
    for d in 'ns': F(b.side(*H, d), 'enybrk', low, 110.4); F(b.side(*H, d), G_, 110.4, E + .25)
    for d in 'ew': w = b.side(*H, d); r = [(0, 110.4), (w.L, 110.4), (w.L, E + .2), (w.L / 2, T - .1), (0, E + .2)]; w.poly(r, 0, G_); w.face(0, w.L, low, 110.4, 0, 'enybrk')
    gabr(b, (1311.7, zc - 5.5, 1330.9, zc + 5.5), E, T, 'x', 'enyrf', 'enywht', .24); w = b.side(*H, 'e'); pane3(w, w.L / 2 - 1.05, w.L / 2 + 1.05, 112.0, 113.25, .02, 3, (.5,), WF_, .08, .08, lit=.35); b.lod or [w.box(*r_, 0, .1, 'enywht') for r_ in ((w.L / 2 - 1.2, w.L / 2 + 1.2, 111.86, 112.), (w.L / 2 - 1.2, w.L / 2 + 1.2, 113.25, 113.38))]
    C = (1320.2, 54.6, 1326.2, 65.1)                                                          # cross gable, lidar and air picture; its ends unseen
    for d in 'ns': w = b.side(*C, d); w.poly([(0, 111.6), (6., 111.6), (6., 112.75), (3., 114.55), (0, 112.75)], 0, G_)
    gabr(b, (1319.6, 54.1, 1326.8, 65.6), 112.45, 114.65, 'z', 'enyrf', 'enywht', .2)
    R_ = (1307., 58., 1312.2, 64.); b.top(rect(*R_), 108.55, 'roof'); [F(b.side(*R_, d), 'enybrk', low, 108.55) for d in 'nsw']
    # shop addition to the street: a black leaning fascia with slanted ends, timber posts and pale pieces between dark glass
    A = (1330.2, 54., 1333.9, 65.3); b.top(rect(*A), 111.35, 'roof'); [F(b.side(*A, d), 'enybrk' if d == 's' else G_, low, 111.3) for d in 'ns']; b.quad([(1330.2, 110.4, 54.), (1330.2, 110.4, 54.8), (1330.2, 111.35, 54.8), (1330.2, 111.35, 54.)], (-1, 0, 0), G_)
    w = b.side(*A, 'e'); L = w.L; o = 1.; y0, y1 = 110.2, 111.45; w.quad([(-.25, y0, o), (L + .75, y0, o), (L + .2, y1, .1), (0, y1, .1)], w.N(0, .6, .8), 'enbblk'); w.quad([(-.25, y0, 0), (L + .75, y0, 0), (L + .75, y0, o), (-.25, y0, o)], w.N(0, -1, 0), 'enbblk'); w.quad([(0, y1, -.1), (L + .2, y1, -.1), (L + .2, y1, .1), (0, y1, .1)], w.N(0, 1, 0), 'enbblk')
    for a, t, s in ((-.25, 0, -1), (L + .75, L + .2, 1)): w.s.tri([w.p(a, y0, 0), w.p(a, y0, o), w.p(t, y1, .1)], w.N(s, .3, 0), 'enbblk'); w.s.tri([w.p(a, y0, 0), w.p(t, y1, .1), w.p(t, y1, 0)], w.N(s, .3, 0), 'enbblk')
    w.face(0, L, 109.95, y0, 0, 'enybrk'); w.face(0, L, low, 107.95, 0, 'enysto'); pane3(w, .3, L - .3, 107.95, 109.95, -.0, 6, (), KF, .06, .06, lit=.6); [w.box(max(0, u - .13), min(L, u + .13), 106.8, 109.95, 0, .16, 'enytim', always=u > 7) for u in (.13, 3.5, 6.9, 8.9, L - .13)]; b.lod or [w.box(a, c, low, 109.95, 0, .1, 'enysto') for a, c in ((6.96, 7.75), (L - 1.6, L - .7))]
    if not b.lod:
        t = (y1 - y0, o - .1); ln = math.hypot(*t); up = lambda k: (y0 + t[0] * k / ln, o - t[1] * k / ln)
        for S in shapes_('YELLOW ROSE', 'Rockwell Extra Bold', 'normal', .035):                       # letters standing on the leaning board
            f = lambda p, e=.02: (L - 3.3 + (p[0] + .1 * p[1]) * .56 * .82, up(.42 + p[1] * .56)[0] + e * .6, up(.42 + p[1] * .56)[1] + e); n_ = w.N(0, .6, .8); poly3(w, [f(p) for p in S[0]], [[f(p) for p in h] for h in S[1:]], n_, SW)
        x, _, z = w.p(L + .35, 0, .5); b.top(circle(x, z, .12, 8), 110.18, 'lampglow', down=True)
        # patio rail to the footway with rows of orange bulbs
        X = 1339.6; [b.bar((X, y, 54.2), (X, y, 64.8), .018, 'enbblk', 3) for y in (107.75, 108.45)]; [b.bar((X, 107.4, z), (X, 108.5, z), .022, 'enbblk', 3) for z in (54.2, 56.85, 59.5, 62.15, 64.8)]; [b.box(X, 108.36 - .05 * math.sin(k * 1.3) ** 2, 54.4 + k * .4, .06, .07, .06, 'ybulb') for k in range(26)]
def poly3(w, ring, holes, n, m):
    """A flat shape on a leaning plane: triangulated in (u, y), the depth follows the height."""
    q = [(p[1], p[2]) for p in ring]; (y0, o0), (y1, o1) = min(q), max(q); tri, vs = kit.triangulate([p[:2] for p in ring], [[p[:2] for p in h] for h in holes]); w.s.fan([w.p(u, y, o0 + (o1 - o0) * (y - y0) / (y1 - y0)) for u, y in vs], tri, n, m)
# ================================================================ KeyBank, 290 South (ways/133337045, 508311873)
en('ktan', '#957d5c', .85, 'plaster', 3., grime=.25); en('kcrm', '#c4b799', .85, 'plaster', 3., grime=.2); en('kcor', '#cfc6b0', .75); en('kred', '#b3202a', .6)
def keybank(b):
    b.m = T_ = 'enktan'; C = 'enkcrm'; b.small = .35; low = 103.2; ys = 110.9; Q = cw([(1314.4, 102.3), (1325.7, 102.3), (1325.7, 117.), (1319.2, 117.), (1319.2, 131.1), (1314.4, 131.1)]); M = (1319.2, 117., 1332.7, 131.1); b.top(Q, 111.7, 'roofwhite'); b.top(rect(*M), 113.95, 'roofwhite')
    def cor(w, y, a=0., c=0.): w.box(a - .1, w.L + c + .1, y - .28, y - .12, 0, .14, 'enkcor', always=False); w.box(a - .22, w.L + c + .22, y - .12, y, -.25, .26, 'enkcor', always=True)
    for w in b.walls(Q):
        if w.n[0] > .9 and w.L < 14.2: continue
        if w.n[1] > .9 and w.L > 6: continue
        lowf = w.n[1] > .9
        w.face(0, w.L, low, ys, 0, T_); w.face(0, w.L, ys, 112., 0, C); cor(w, 112.05); b.lod or w.box(0, w.L, ys - .05, ys + .05, 0, .05, 'enkcor')
        if lowf:                                                                               # the small window under its red shed awning, the meter boxes
            pane3(w, 1.5, 2.6, 108., 109.6, .02, 1, (.5,), ZF, .06, .07); awning(w, 2.05, 1.6, 110.2, 'enkred', .75, .7); b.lod or [w.box(u, u + .4, 107.2, 107.9, 0, .2, SA) for u in (3.4, 3.95)]
    for d in 'nesw':
        w = b.side(*M, d); L = w.L
        if d == 's':                                                                           # deep recess with a dark door, then slit windows one above the other, the upper ones under red cloth
            u0, u1, yt = .5, 4.2, 109.9; w.face(0, u0, low, ys, 0, T_); w.face(u0, u1, yt, ys, 0, T_); sl = [6.1, 8.5, 10.9]; H = [hw(u, 107.5, .42, 2.1, T_, 1, 3, (.07, .06, .05), 0, (.05, .08, .06)) for u in sl]; wall(w, u1, L, low, ys, H, T_, trimmat='enkcor')
            H2 = [hw(u, 111.35, .42, 1.55, C, 1, 2, (.07, .06, .05), 0, (.05, .08, .06)) for u in sl]; wall(w, 0, L, ys, 114.4, H2, C, trimmat='enkcor'); [awning(w, u, .8, 112.98, 'enkred', .55, .55) for u in sl]
            if not b.lod: [w.s.tri([w.p(u + e * .4, 112.43, 0), w.p(u + e * .4, 112.43, .55), w.p(u + e * .4, 112.98, .03)], w.N(e, 0, 0), 'enkred') for u in sl for e in (-1, 1)]
            D = -2.2
            if b.lod: w.face(u0, u1, low, yt, .0, 'dark')
            else: w.face(u0, u1, low, yt, D, T_); w.quad([(u0, low, D), (u0, low, 0), (u0, yt, 0), (u0, yt, D)], w.N(1, 0, 0), T_); w.quad([(u1, low, D), (u1, low, 0), (u1, yt, 0), (u1, yt, D)], w.N(-1, 0, 0), T_); w.quad([(u0, yt, D), (u1, yt, D), (u1, yt, 0), (u0, yt, 0)], w.N(0, -1, 0), T_); door(w, 2.3, 106.75, 1, 1.05, 2.15, D, ZF)
            ltr(w, 'KeyBank', L - 2.75, 113.15, .62, 0, .08, 'enbblk', None, 'Arial', 'bold', tol=.035, fit=2.5)
            if not b.lod: k = L - 1.05; slab_(w, [(k - .28, 113.2), (k - .02, 113.2), (k + .3, 113.52), (k + .02, 113.82), (k - .28, 113.82), (k - .02, 113.52)], 0, .08, 'enkred'); w.box(k + .24, k + .62, 113.44, 113.58, 0, .08, 'enkred')
        else:
            if d == 'e': w.face(0, L, low, ys, 0, T_)
            elif d == 'n': w.face(0, 7., low, ys, 0, T_)
            w.face(0, L, ys if d in 'en' else 111.7, 114.4, 0, C)
        cor(w, 114.5); b.lod or d == 'w' or w.box(0, w.L if d != 'n' else 7., ys - .05, ys + .05, 0, .05, 'enkcor')
    rtu(b, [(1325.4, 121.8, 1.4, 1.8, 115.), (1323.4, 128., 3., 1.6, 115.1)], 113.95); rtu(b, [(1317.2, 121.4, 1., 1.6, 112.5)], 111.7)
# ================================================================ The Pie, take-out, 275 South (way/507682624)
en('pred', '#7a1f26', .6); en('pole', '#7f8172', .7); en('pcrm', '#c4b592', .8, 'plaster', 3.); en('pbrk', '#5c4239', .88, course=.075, block=.24, joint=.012, js=.8, alt=lin('#5a372c'), var=.4, grime=.25); en('pgry', '#a59a86', .85, 'plaster', 3., grime=.3); mat('neonred', (1., .22, .12), .4); en('pscr', '#9c1f24', .55); en('kor', '#c98a3c', .7)
def pie(b):
    b.m = B = 'enpbrk'; b.small = .3; low = 105.6; yb, yt = 113.15, 114.45; Q = cw([(1390.1, 93.8), (1405.4, 93.8), (1405.4, 115.), (1394., 115.), (1394., 105.), (1390.1, 99.4)]); I_ = cw([(1391., 94.7), (1405.4, 94.7), (1405.4, 114.3), (1395.1, 114.3), (1395.1, 104.7), (1391., 98.9)])
    b.top(Q, 114.15, 'roofwhite'); b.lod or b.top(Q, yb, 'enpgry', down=True)
    for w in b.walls(Q):                                                                       # the leaning fascia: dark red over the south part, grey-olive with pale ribs over the rest, a red neon line on its upper edge
        L = w.L
        if w.n[0] > .9: w.face(0, L, low, yt, 0, 'enpgry'); continue
        red = w.n[1] > .9 or (w.n[0] < -.9 and w.p(L / 2, 0, 0)[2] > 105); m = 'enpred' if red else 'enpole'
        w.quad([(0, yb, .12), (L, yb, .12), (L, yt - .3, -.06), (0, yt - .3, -.06)], w.N(0, .12, 1), m); w.box(-.04, L + .04, yt - .3, yt, -.3, .04, 'enpcrm', always=True)
        if b.lod: continue
        w.box(-.1, L + .1, yb - .1, yb, -.1, .14, m, bottom=False); w.box(0, L, yt - .2, yt - .13, .04, .09, 'neonred', bottom=False)
        if not red: n = max(1, round(L / 4)); [w.quad([(u - .07, yb, .16), (u + .07, yb, .16), (u + .07, yt - .3, .0), (u - .07, yt - .3, .0)], w.N(0, .1, 1), 'enpcrm') for u in [.08] + [L * k / n for k in range(1, n)] + [L - .08]]
        else: ltr(w, 'THE PIE TO GO - PIZZA AND PASTA', L / 2, 113.36, .52, .125, .01, SW, None, 'Franklin Gothic Demi Cond', 'normal', sx=1.1, tol=.05, fit=min(9., L - .9))
        if w.n[0] < -.9 and not red: u = 1.3; w.disc(u, 113.72, .46, 0, .12, 'enpscr', 16); w.disc(u, 113.72, .36, .1, .135, SW, 16); w.disc(u, 113.72, .14, .12, .15, 'enpscr', 8)                 # the tenant's round badge, its mark not readable
    for w in b.walls(I_):
        L = w.L
        if w.n[0] > .9: continue
        if w.n[1] > .9: F(w, 'enpgry', low, yb); door(w, 4.6, 110.1, 2, .95, 2.1, .0, SA); continue                      # south end, grey-beige with a double door
        if w.n[1] < -.9: F(w, B, low, yb); continue
        if w.n[0] < -.9 and L > 6:                                                              # The Pie: brick piers, cream lintels, a window, the cream board with the big sign, a window and the door
            w.face(0, L, 112.35, yb, 0, 'enpcrm'); w.face(0, L, low, 110., 0, B); [w.box(a, c, low, 112.6, -.2, .12, B, always=True) for a, c in ((0, .5), (2.7, 3.25), (5.35, 5.9), (9.1, L))]
            pane3(w, .5, 2.7, 110., 112.35, -.12, 3, (.3,), ZF, .07, .08, lit=.7); w.face(3.25, 5.35, 110., 112.35, -.12, 'enpcrm'); pane3(w, 5.9, 7.8, 110., 112.35, -.12, 2, (.3,), ZF, .07, .08, lit=.7); w.face(7.8, 9.1, 110., 112.35, -.12, 'dark')
            b.lod or (w.box(3.5, 5.1, 110.35, 112.1, -.12, -.04, SW), ltr(w, 'π', 4.3, 110.7, 1.15, -.04, .04, 'enbblk', None, 'Georgia', 'bold', sx=1.2, tol=.03), door(w, 8.45, 109.75, 1, 1.05, 2.25, -.1, ZF)); continue
        F(w, B, low, 110.2); w.face(0, L, 110.2, yb, 0, B); pane3(w, .4, L - .4, 110.2, 112.4, .02, max(2, round(L / 1.6)), (), KF, .08, .1, lit=.35)
    if not b.lod:
        b.bar((1391.2, 109., 101.), (1391.2, yb, 101.), .07, 'enpscr', 6); x, z = 1393.6, 104.4; b.bar((x, 109., z), (x, yb, z), .1, SW, 8)                                 # the red post and the one with a red spiral
        for k in range(26): t = k * .8; (xa, za), (xb, zb) = [(x + .108 * math.cos(s), z + .108 * math.sin(s)) for s in (t, t + .8)]; y = 109.4 + k * .138; b.quad([(xa, y, za), (xb, y + .138, zb), (xb, y + .27, zb), (xa, y + .132, za)], (math.cos(t + .4), 0, math.sin(t + .4)), 'enpscr')
    rtu(b, [(1400.6, 101.6, 1.2, 1.6, 115.4), (1400.4, 105.8, 1.4, 1.2, 115.5), (1404.2, 99.2, 1.2, 1.2, 115.5), (1401.6, 110.2, 3., .8, 115.2)], 114.2)
    # pole sign by the crossing (place and height: lidar): black-sided box with the red face, an empty cream letter board under it
    X0, X1, Z = 1385.2, 1388.2, 125.2; BF = 'Bernard MT Condensed'
    def face_(v, o):
        m = v.L / 2; ltr(v, 'the', m - 1.02, 116.38, .24, o, .01, SW, None, 'Bookman Old Style', 'normal', tol=.08); ltr(v, 'PIE', m - .12, 115.72, .78, o, .01, SW, None, BF, 'normal', sx=1.35, tol=.03, fit=1.6); v.disc(m + 1.02, 116.2, .24, o - .02, o + .02, SW, 12); v.disc(m + 1.02, 116.2, .18, o, o + .03, 'enkor', 10)
        ltr(v, 'PIZZERIA', m, 115.2, .38, o, .01, SW, None, BF, 'normal', sx=1.3, tol=.045, fit=2.3); ftext(v, 'TAKE-OUT & DELIVERY', m, 114.9, .17, o, SW, BF, 'normal', .11); ftext(v, '582-5700', m, 114.55, .24, o, SW, BF, 'normal', .08)
    cab(b, (X0, Z), (X1, Z), 114.4, 116.9, .5, 'enpscr', 'enbblk', face_, .06); cab(b, (X0 + .1, Z), (X1 - .1, Z), 113.45, 114.2, .4, 'enpcrm', 'enbblk', None, .05); [pole(b, x, Z, low, 114.45, .09, SK) for x in (X0 + .8, X1 - .8)]
# ================================================================ Wells Fargo, 235 South (ways/133330227, 507682587)
en('wbrk', '#857055', .88, course=.075, block=.3, joint=.012, js=.7, grime=.2, alt=lin('#79644a'), var=.35); en('wcrm', '#b9ab8d', .8, 'plaster', 3., grime=.2); en('wrf', '#4a4540', .92, 'slate', 1.8, grime=.2); en('wbrn', '#54402f', .75, 'plaster', 3.); en('wgld', '#d9a326', .45); en('wchm', '#6d4436', .88, 'brick', 1.2)
def wells(b):
    b.m = B = 'enwbrk'; C = 'enwcrm'; V = 'enwbrn'; b.small = .35; low = 105.6; K = (1382.2, 30.2, 1406., 47.6); R_ = (1381.2, 29.2, 1407., 48.6); E = 114.35; EB = 113.7
    hipr(b, R_, E, (1389.6, 38.7, 1398.4, 39.1), 117.75, 'enwrf', C, E - EB); b.box(1396.4, 116., 34.4, 1., 2.4, .8, 'enwchm', 'enwchm'); [F(b.side(*K, d), B, low, EB) for d in 'ne']
    # south side: brick, a band of dark glass right under the eave, the deep recess at the west end with its steps
    w = b.side(*K, 's'); w.face(0, .5, low, EB, 0, B); w.face(3.9, w.L, low, 112.95, 0, B); w.face(3.9, w.L, 113.55, EB, 0, B); w.face(3.9, 14.2, 112.95, 113.55, -.1, 'dark'); w.face(14.2, w.L, 112.95, 113.55, 0, B)
    if b.lod: w.face(.5, 3.9, low, EB, 0, V)
    else:
        w.face(.5, 3.9, low, EB, -2.4, V); [w.quad([(u, low, -2.4), (u, low, 0), (u, EB, 0), (u, EB, -2.4)], w.N(s, 0, 0), B) for u, s in ((.5, 1), (3.9, -1))]; b.top(rect(1382.7, 45.2, 1386.1, 47.6), 109.95, 'enconcp'); [w.box(.5, 3.9, 108.6, 109.8 - .17 * k, .3 * k, .3 * (k + 1), 'enconcp', 'enconcp') for k in range(3)]
        [w.box(u, u + .06, 112.95, 113.55, -.1, 0, ZF, bottom=False) for u in (5.6, 7.3, 9., 10.7, 12.4)]; [(w.box(u - .09, u + .09, 112.2, 112.5, 0, .16, ZF), w.box(u - .07, u + .07, 112.16, 112.2, .02, .14, 'lampglow')) for u in (4.4, 9.2, 13.9)]
    # west front: broad gable with an arched brown field, the bank's name across it; under it brown doors and glass
    w = b.side(*K, 'w'); L = w.L; m = 40.4 - K[1]; h_ = 6.1; yp = 117.15; gx = 1.2; XG = K[0] - gx; [w.face(a, c, low, EB, 0, B) for a, c in ((0, m - 3.1), (m + 3.1, L))]
    P = b.wall((XG, 40.4 - h_), (XG, 40.4 + h_)); P = P if P.n[0] < 0 else b.wall((XG, 40.4 + h_), (XG, 40.4 - h_)); sg = 5 if b.lod else 14; ar = [(h_ + 4.1 * math.cos(math.pi * k / sg), 113.72 + 1.75 * math.sin(math.pi * k / sg)) for k in range(sg + 1)]
    P.poly([(0, 113.3), (2 * h_, 113.3), (2 * h_, 114.), (h_, yp - .22), (0, 114.)], 0, C, () if b.lod else [ar]); P.poly(ar, .02 if b.lod else -.12, V)
    if not b.lod: P.edge(ar, -.12, 0, C, True); P.band(ar, [(h_ + (u - h_) * 1.045, 113.72 + (y - 113.72) * 1.07) for u, y in ar], .05, 'enkcor')
    xw = XG - .35
    for s in (-1, 1):                                                                           # roof of the gable running back into the hipped roof, its pale edge, the soffit
        ze = 40.4 + s * (h_ + .45); ye = 113.95; skin(b, [(xw, ye, ze), (1388.5, ye, ze), (1390.5, yp, 40.4), (xw, yp, 40.4)], 'enwrf', (0, 1, s)); skin(b, [(xw, ye - .32, ze), (xw, yp - .32, 40.4), (xw, yp, 40.4), (xw, ye, ze)], C, (-1, 0, 0)); skin(b, [(xw, ye - .32, ze), (K[0], ye - .32, ze), (K[0], ye, ze), (xw, ye, ze)], C, (0, 0, s))
        b.lod or skin(b, [(xw, ye - .32, ze), (XG, ye - .32, ze), (XG, yp - .32, 40.4), (xw, yp - .32, 40.4)], C, (0, -1, 0))
    b.top(rect(XG, 40.4 - h_, K[0], 40.4 + h_), 113.3, C, down=True); w.face(m - 3.1, m + 3.1, 112.4, 113.7, 0, V); d_ = -.9; [P.box(a, c, low, 113.3, -gx, 0, B, always=True) for a, c in ((.3, 1.7), (2 * h_ - 1.7, 2 * h_ - .3))]
    if b.lod: w.face(m - 3.1, m + 3.1, low, 112.4, 0, 'dark')
    else:
        [w.quad([(u, low, d_), (u, low, 0), (u, 112.4, 0), (u, 112.4, d_)], w.N(s, 0, 0), B) for u, s in ((m - 3.1, 1), (m + 3.1, -1))]; w.quad([(m - 3.1, 112.4, d_), (m + 3.1, 112.4, d_), (m + 3.1, 112.4, 0), (m - 3.1, 112.4, 0)], w.N(0, -1, 0), V); b.top(rect(K[0], 37.3, K[0] + .9, 43.5), 109.9, 'enconcp'); w.face(m - 3.1, m + 3.1, low, 109.9, 0, 'enconcp')
        pane3(w, m - 3.1, m + 3.1, 109.9, 112.4, d_, 6, (.8,), ZF, .09, .1, lit=.75); door(w, m + .2, 109.92, 2, .98, 1.95, d_ + .1, ZF); w.box(m - 4.2, m - 3.35, 110.7, 111.9, 0, .12, 'enbblk'); w.box(m - 4.2, m - 3.35, 111.45, 111.86, .12, .14, 'enpscr'); ftext(w, 'ATM', m - 3.78, 111., .28, .13, SW, 'Arial', 'bold', .07)
        ltr(P, 'WELLS FARGO', h_, 113.88, .78, -.1, .16, 'enwgld', 'enkor', 'Rockwell', 'bold', sx=1., tol=.03, fit=6.2)
        X = 1379.6; [b.bar((X, y, 37.), (X, y, 46.4), .025, 'enbrail', 4) for y in (110.23, 110.62)]; [b.bar((X, 108.8, 37. + k * 1.88), (X, 110.62, 37. + k * 1.88), .025, 'enbrail', 4) for k in range(6)]                                    # white rail at the ramp
    # drive-in canopy: gabled roof on four round posts
    D = (1395.4, 48.4, 1405.2, 58.6); zc = (D[0] + D[2]) / 2; b.top(rect(*D), 113.4, C, down=True); [b.side(*D, d).box(0, 9.8 if d == 's' else 10.2, 113.4, 113.95, -.2, 0, C, always=True) for d in 'esw']
    for s in (-1, 1): xe = zc + s * 5.4; skin(b, [(xe, 114.05, 43.5), (xe, 114.05, 59.1), (zc, 115.85, 59.1), (zc, 115.85, 43.5)], 'enwrf', (s, 1, 0)); skin(b, [(xe, 113.8, 48.2), (xe, 113.8, 59.1), (xe, 114.05, 59.1), (xe, 114.05, 48.2)], C, (s, 0, 0)); skin(b, [(xe, 113.8, 59.1), (zc, 115.6, 59.1), (zc, 115.85, 59.1), (xe, 114.05, 59.1)], C, (0, 0, 1))
    w = b.side(*D, 's'); w.poly([(0, 113.95), (w.L, 113.95), (w.L / 2, 115.6)], .0, C)
    for x in (1396.3, 1404.3):
        for z in (52.8, 57.6): b.lathe(x, z, [(.24, 105.8), (.24, 113.4)], C, 6 if b.lod else 9); b.lod or (b.box(x, 113.15, z, .7, .25, .7, C), bollard(b, x, z + .9, 109.6))
    # low red sign on the ground by the drive
    cab(b, (1376.7, 61.4), (1378.5, 61.4), 109.55, 110.8, .35, 'enpscr', 'enpscr', lambda v, o: [ltr(v, t, v.L / 2, y, .36, o - .02, .025, 'enwgld', None, 'Rockwell', 'bold', tol=.05, fit=1.4) for t, y in (('WELLS', 110.27), ('FARGO', 109.78))], .05); b.box(1377.6, 107.5, 61.4, 1.6, 2.06, .3, 'enconcp')
# ================================================================ The brick block (way/133337017) and the grey pavilion before it (way/133337016)
en('hbrk', '#523a34', .88, course=.075, block=.24, joint=.012, js=.8, alt=lin('#46302b'), var=.4, grime=.25); en('hpal', '#7f6056', .88, course=.075, block=.24, joint=.012, js=.8, grime=.25); en('hsto', '#a7a090', .9, 'stone', 1.6, grime=.35); en('hwht', '#cac8bf', .75); en('hgry', '#5d534a', .85, 'plaster', 3., grime=.2); en('hdrk', '#2f2c2b', .7)
def brickblock(b):
    b.m = B = 'enhbrk'; S_ = 'enhsto'; H_ = 'enhwht'; b.small = .4; low = 105.4; K = (1381.6, -6., 1412.2, 7.4); T = 121.75; b.top(rect(*K), 121.2, 'roof'); b.parapet(rect(*K), 121.2, T - 121.2, .3, B); F3 = (111.55, 114.85, 118.15); b.box(1411.6, 121., 2.2, 1., 3., 1.2, B, B); [F(b.side(*K, d), B, low, T) for d in 'ne']
    # south: single sashes in one row per floor, the shallow five-sided bay in paler brick
    w = b.side(*K, 's'); L = w.L; hs = [hw(u, y, 1.05, 1.65, B, 1, 2, WH, 0, (.08, .12, .08), .12) for y in F3 for u in [2.] + [10.6 + 2.72 * k for k in range(7)]]; wall(w, 0, L, 110.9, T, hs, B, trimmat=S_); w.box(0, L, low, 110.9, 0, .06, S_, S_, always=True); by = [(4.1, 0), (5., .95), (7.4, .95), (8.3, 0)]
    for k, v in enumerate(segs(w, by)): wall(v, 0, v.L, low, 121.4, [hw(v.L / 2, y, 1.05 if k == 1 else .75, 1.65, 'enhpal', 1, 2, WH, 0, (.05, .1, .06), .1) for y in F3], 'enhpal', trimmat=S_)
    b.top([(p[0], p[2]) for p in [w.p(u, 121.4, o) for u, o in by]], 121.4, S_)
    # west end: white cornice with dentils, brick corner piers with white caps, two windows seen at its north half, steps to the entrance behind the conifer
    w = b.side(*K, 'w'); L = w.L; c_ = L / 2; hs = [hw(u, y, 1.15, 1.7, B, 1, 2, WH, 0, (.1, .14, .1), .14) for y in F3 for u in (2., 4.9)]; wall(w, 0, L, 110.9, T, hs, B, trimmat=S_); w.box(0, L, low, 110.9, 0, .08, S_, S_, always=True)
    if not b.lod:
        door(w, c_ + 1.4, 111., 1, 1.15, 2.2, .01, WF_); [w.box(c_ + .2, c_ + 2.6, 108.6, 110.95 - .28 * k, .0 if k == 0 else .8 + .32 * (k - 1), .8 + .32 * k, 'enconcp', 'enconcp') for k in range(6)]; [b.bar(w.p(u, 111.85, .1), w.p(u, 110.5, 2.4), .025, 'enbblk', 3) for u in (c_ + .25, c_ + 2.55)]
        [(w.box(u - .28, u + .28, 111., 120.35, 0, .1, B, bottom=False), w.box(u - .36, u + .36, 120.35, 120.62, 0, .16, H_)) for u in (.35, 6.7, L - .35)]
    for v, a, c in ((w, -.25, L), (b.side(*K, 's'), 0, 3.)): v.box(a, c, 121.35, 121.75, -.1, .55, H_, 'roof', always=True); b.lod or (v.box(a, c, 120.95, 121.35, 0, .16, H_), v.dentils(a + .1, c, 121.15, 121.35, .16, .38, .34, .5, H_))
def pavilion(b):
    b.m = G_ = 'enhgry'; D = 'enhdrk'; b.small = .4; low = 105.6; K = (1382.6, 11.6, 1399.2, 20.2); O = (1382., 11., 1399.8, 20.8); b.top(rect(*O), 114.1, 'roof'); b.lod or b.top(rect(*O), 113.35, D, down=True)
    for d in 'nesw': w = b.side(*O, d); w.quad([(0, 113.35, 0), (w.L, 113.35, 0), (w.L - .3, 114.45, -.3), (.3, 114.45, -.3)], w.N(0, .28, 1), D); b.lod or w.box(-.02, w.L + .02, 113.27, 113.42, -.05, .04, D)
    [F(b.side(*K, d), G_, low, 113.4) for d in 'ne']; w = b.side(*K, 'w'); L = w.L; w.face(0, L, low, 110.7, 0, G_); w.face(0, L, 113.1, 113.4, 0, D); w.face(0, L, 110.7, 113.1, -.1, 'dark'); n = 12           # upright slots between dark fins
    [w.box(L * k / n - .11, L * k / n + .11, 110.7, 113.1, -.1, .16, D, bottom=False) for k in range(1, n)]; [w.box(a, c, low, 113.4, -.1, .16, G_, always=True) for a, c in ((0, .3), (L - .3, L))]
    w = b.side(*K, 's'); L = w.L; wall3(w, 0, L, low, 113.4, [op(L - 3., 110.9, 1.1, 2.1, G_, 1, (.5,), WF_, .1, .07, lit=.4)], G_); b.lod or [w.box(u - .1, u + .1, 109.6, 113.35, 0, .08, D, bottom=False) for u in (.1, 3.4, 6.8, 10.2, L - 4.2, L - 1.8, L - .1)]
# ================================================================ Subway, 221 South (way/507682622)
en('sbwl', '#4c443d', .85, 'plaster', 3., grime=.2); en('sbbd', '#262423', .7); en('sbye', '#e8b71c', .45)
def subway(b):
    b.m = W = 'ensbwl'; b.small = .3; low = 105.8; K = (1381.7, -18.1, 1403.7, -10.6); T = 113.75; b.top(rect(*K), 113.55, 'roofwhite')
    for d in 'nesw': w = b.side(*K, d); F(w, W, low, 112.75); e = 0 if d in 'ns' else .1; w.box(-e, w.L + e, 112.75, T, -.2, .1, 'ensbbd', always=True)
    pane3(b.side(*K, 'w'), 3.2, 4., 110.7, 112.1, .02, 1, (), WF_, .07, .07, lit=.9); n = b.side(*K, 'n'); u = n.L - 2.4; n.box(u - 1.75, u + 1.75, 113.75, 114.75, -.2, 0, 'enbblk', 'enbblk', always=True)
    [ltr(n, t, u + e, 113.92, .66, 0, .07, m, None, 'Franklin Gothic Heavy', 'normal', sx=1.15, tol=.03, lean=.14, fit=f) for t, e, m, f in (('SUB', -.82, SW, 1.5), ('WAY', .78, 'ensbye', 1.6))]
# ================================================================ 7-Eleven, 209 South (way/133337014): the shop only as a dark front, the pole sign clear
en('7grn', '#1d6b45', .5); en('7red', '#cf3a26', .5); en('7wal', '#9c958a', .85, 'plaster', 3., grime=.25); en('7brn', '#63423a', .8, 'plaster', 3.); en('7hgr', '#b0262c', .5)
def seven(b):
    b.m = W = 'en7wal'; b.small = .3; low = 106.6; K = cw([(1406.6, -52.2), (1423.6, -52.2), (1423.6, -36.), (1421.8, -36.), (1421.8, -26.2), (1406.6, -26.2)]); b.top(K, 115.2, 'roofwhite')
    for w in b.walls(K):
        L = w.L
        if w.n[0] < -.9: F(w, W, low, 111.4); w.face(0, L, 113.9, 115.3, 0, W); w.box(-.1, L + .1, 114.95, 116.2, -.4, .5, 'en7brn', always=True); [w.face(a, c, 111.4, 113.9, 0, W) for a, c in ((0, 1.2), (L - 1.2, L))]; pane3(w, 1.2, L - 1.2, 111.4, 113.9, .0, 9, (), ZF, .09, .1, lit=.6)
        else: F(w, W, low, 115.3)
    rtu(b, [(1410.6, -34., 1.4, 1.8, 117.), (1416.8, -36., 1.8, 1.4, 117.), (1408.4, -47.6, .8, 1., 117.), (1419., -47.8, 1.2, .8, 116.3), (1409.4, -28.6, .8, 2.6, 118.3)], 115.2)
    X0, X1, Z = 1383.2, 1386.2, -34.7                                                          # place and height: lidar
    def mark(v, o):
        m = v.L / 2; a = o + .02; v.poly([(m - 1.05, 115.18), (m + 1.05, 115.18), (m + 1.18, 116.85), (m - 1.18, 116.85)], o, SW)
        v.poly([(m - .78, 116.1), (m - .45, 116.1), (m - .45, 116.26), (m + .3, 116.26), (m - .05, 115.8), (m - .22, 115.28), (m + .28, 115.28), (m + .42, 115.85), (m + .8, 116.2), (m + .8, 116.68), (m - .78, 116.68)], a, 'en7red'); v.box(m - 1., m + 1., 115.62, 116.02, o, a + .015, SW, bottom=False); ltr(v, 'ELEVEN', m, 115.67, .3, a + .02, .01, 'en7grn', None, 'Franklin Gothic Demi', 'normal', sx=1.1, tol=.05, fit=1.9)
    def hang(v, o):
        m = v.L / 2; v.poly([(m - .62, 114.08), (m + .62, 114.08), (m + .62, 114.16), (m + .05, 114.54), (m - .05, 114.54), (m - .62, 114.16)], o, 'en7hgr', [[(m - .36, 114.17), (m + .36, 114.17), (m, 114.42)]]); v.box(m - .03, m + .03, 114.5, 114.66, o - .02, o, 'en7hgr'); v.box(m - .03, m + .12, 114.63, 114.69, o - .02, o, 'en7hgr')
        ltr(v, 'Red Hanger', m, 113.76, .28, o - .02, .015, 'en7hgr', None, 'Georgia', 'bold', tol=.06, fit=1.9); ftext(v, 'CLEANERS', m, 113.52, .16, o, 'enbblk', 'Arial', 'normal', .1)
    cab(b, (X0 + .05, Z), (X1 - .05, Z), 114.95, 117.1, .5, 'en7grn', 'en7grn', mark, .08); cab(b, (X0, Z), (X1, Z), 113.4, 114.78, .4, SW, SW, hang, .04); b.box((X0 + X1) / 2, low, Z, .28, 115. - low, .28, 'enpbrk')
# ================================================================ Meldrum House, 1310 East 200 South, with the empty corner shop (way/507682602)
en('mbrk', '#948262', .88, course=.075, block=.24, joint=.012, js=.7, alt=lin('#867556'), var=.4, grime=.25); en('msan', '#6b4a41', .92, course=.32, block=.7, joint=.02, js=.6, grime=.4, alt=lin('#78574c'), var=.5); en('mcor', '#b7b09a', .8, 'none', 3., grime=.25); en('msil', '#8d7a55', .85); en('mtan', '#a99a7d', .85, 'plaster', 3., grime=.2); en('mltr', '#3a2c20', .6)
def meldrum(b):
    b.m = B = 'enmbrk'; SN = 'enmsan'; CR = 'enmcor'; b.small = .45; low = 105.6; T = 123.3; Q = cw([(1382.9, -71.4), (1416.9, -71.4), (1416.9, -61.1), (1393.2, -61.1), (1393.2, -52.4), (1382.9, -52.4)]); b.top(Q, 122.75, 'roofwhite'); FY = (113.95, 117.05, 120.15); yb = 113.2
    for w in b.walls(Q):
        L = w.L; nx, nz = w.n; W_ = nx < -.9; N_ = nz < -.9; m = L / 2
        if W_ or N_:
            # west, read from the film: pair, single, pair, pair, single, pair. North: four single windows each side of the balcony bay
            C = [(L - u * L / 19., a, p) for u, a, p in ((1.7, 2., 2), (4.6, .95, 1), (7.4, 1.75, 2), (11., 1.75, 2), (14.2, .95, 1), (17.1, 1.75, 2))] if W_ else [(m + s * u, 1.05, 1) for s in (-1, 1) for u in (4.3, 7.6, 10.9, 14.2)]
            up = [hw(u, y, a, 1.75, B, p, 2, WH, 0, (.1, .14, .1), .14) for y in FY for u, a, p in C]; dn = [] if W_ or b.lod else [hw(u, 111.75, a, 1.1, SN, p, 1, WH, 0, None, .12) for u, a, p in C if u < L - 5]
            if N_: up += [Hole(m, y - .15, 2.6, 2.5, 0, .5, G1(2.6, 2.5, 3, 1, BK, lit=.3), B, None, None, None, 4) for y in FY]
            wall(w, 0, L, yb, T, up, B, trimmat='enmsil'); wall(w, 0, L, low, yb, dn, SN); a, c = (0, L) if W_ else (0, L + 1.05); w.box(a, c, 123., 123.3, -.2, 1.05, CR, always=True); w.box(0, L, 122.8, 123., 0, .6, CR); b.lod or [w.box(u - .28, u + .28, 122.35, 122.5, 0, .02, 'enbblk', bottom=False) for u, a, p in C]
            if W_: w.box(L * .3, L * .78, 123.3, 124.4, -.6, -.3, B, always=True)
            if b.lod: continue
            if W_: ltr(w, 'MELDRUM HOUSE', L * .5, 119.3, .42, 0, .05, 'enmltr', None, 'Copperplate Gothic Bold', 'normal', tol=.06, fit=5.2); continue
            [balk(w, m - 1.25, m + 1.25, y - .15, .06, 'enbblk', .95, .22) for y in FY]; w.quad([(m - 1.8, 113., 1.3), (m + 1.8, 113., 1.3), (m + 1.8, 113.75, .05), (m - 1.8, 113.75, .05)], w.N(0, .8, .5), 'enbblk'); w.box(m - 1.8, m + 1.8, 112.8, 113., 1.27, 1.3, 'enbblk', bottom=False)
            door(w, m, 111.6, 2, .9, 1.9, .01, ZF); [w.box(m - 1.3, m + 1.3, 109., 111.55 - .2 * k, .3 * k, .3 * (k + 1), 'enconcp', 'enconcp') for k in range(4)]
        else:                                                                                  # south and east: flat-arched heads, plain parapet; the inner faces were not seen well enough
            inner = nx > .9 and w.p(m, 0, 0)[0] < 1400; n = 3 if L < 11 else 6; C = [L * (k + .5) / n for k in range(n)]; end = nz > .9 and L < 11
            up = [] if inner else [hw(u, y, 1.05, 1.8, B, 1, 2, WH, 2, (.08, .13, .09), .14, 4) for y in FY for u in C]; dn = [hw(u, 111.35, 1., 1.35, SN, 1, 2, WH, 2, None, .12, 4) for u in C] if end and not b.lod else []; wall(w, 0, L, yb, T, up, B, trimmat='enmsil'); wall(w, 0, L, low, yb, dn, SN)
            if b.lod: continue
            if end: [w.box(0, .55 if k % 2 else .4, 113.3 + k * .42, 113.62 + k * .42, 0, .05, B) for k in range(23)]                        # corner quoins in brick
            elif not inner:                                                                     # black iron balconies over the car park
                for u in (L * 2 / 6, L * 5 / 6):
                    for y in FY: w.box(u - 1.5, u + 1.5, y - .3, y - .22, 0, 1.2, 'enbblk'); balk(w, u - 1.5, u + 1.5, y - .22, 1.2, 'enbblk', .95, .3)
    b.lod or b.box(1416.2, 122.7, -62., 1., 2.2, 1., B, B)
    # the corner shop: one storey round the north-west corner, far-reaching flat canopy with a stepped cream edge, dark glass between dark posts; empty in every film
    S = (1379.7, -70.6, 1382.9, -53.4); O = (1378.3, -71.9, 1382.9, -52.2); TN_ = 'enmtan'; b.top(rect(*O), 113.45, 'roof'); b.lod or b.top(rect(*O), 112.55, CR, down=True)
    for d in 'nws': w = b.side(*O, d); b.lod or w.box(0, w.L, 112.55, 113., -.2, 0, CR); a, c = {'n': (0, .12), 'w': (0, 0), 's': (-.12, 0)}[d]; w.box(a, w.L + c, 112.55 if b.lod else 113., 113.5, -.2, .12, CR, always=True); b.lod or w.box(a, w.L + c, 113.38, 113.5, .1, .2, CR)
    for d in 'wn': w = b.side(*S, d); L = w.L; c = L - 2.6 if d == 'w' else L; w.face(0, L, low, 110.35, 0, TN_); w.face(0, L, 112.3, 112.6, 0, TN_); w.face(c, L, 110.35, 112.3, 0, TN_) if c < L else None; pane3(w, 0, c, 110.35, 112.3, .0, 8 if d == 'w' else 2, (), ZF, .09, .12, lit=.2)
    F(b.side(*S, 's'), TN_, low, 112.6); [b.box(1378.7, low, z, .22, 112.55 - low, .22, 'enbblk') for z in ((-71.5, -61.7) if b.lod else (-71.5, -66.6, -61.7, -56.8, -52.6))]
# ================================================================ Soho Express teriyaki (way/507682600)
en('sohw', '#bdbbb4', .8, 'plaster', 3., grime=.3); en('sohm', '#c9cac6', .5, 'metal', 1.6); en('sohg', '#56705a', .6)
def soho(b):
    b.m = W = 'ensohw'; M = 'ensohm'; b.small = .3; low = 108.8; K = (1417.2, -69.4, 1428.4, -58.4); b.top(rect(*K), 116.3, 'roof'); [F(b.side(*K, d), W, low, 116.5) for d in 'es']
    n = b.side(*K, 'n'); L = n.L; n.box(0, 2.3, low, 116.9, 0, .7, W, always=True); a, c = 2.7, L; F(n, W, low, 116.5); pane3(n, 5.2, L - .5, 113.95, 115.25, .02, 5, (), WF_, .08, .09, lit=.6); door(n, 3.7, 113.1, 1, .95, 2.05, .02, SA)
    n.quad([(a, 115.35, 1.25), (c, 115.35, 1.25), (c, 116.75, .1), (a, 116.75, .1)], n.N(0, .7, .7), M); [n.s.tri([n.p(u, 115.35, 0), n.p(u, 115.35, 1.25), n.p(u, 116.75, .1)], n.N(s, 0, 0), M) for u, s in ((a, -1), (c, 1))]; n.box(a, c, 115.25, 115.36, 1.2, 1.28, M); m = 6.7
    if b.lod: n.face(m - 2.5, m + 2.5, 115.6, 116.6, 1.31, 'enbblk'); return
    n.quad([(a, 115.34, 1.25), (c, 115.34, 1.25), (c, 116.73, .08), (a, 116.73, .08)], n.N(0, -.7, -.7), M); [n.quad([(u, 115.36, 1.27), (u + .04, 115.36, 1.27), (u + .04, 116.76, .12), (u, 116.76, .12)], n.N(0, .7, .7), W) for u in [a + .6 * k for k in range(1, 15)]]
    q = [(m - 2.5, 115.6), (m + 2.5, 115.6), (m + 2.5, 116.2)] + [(m + 1.35 * math.cos(math.pi * k / 10), 116.2 + .85 * math.sin(math.pi * k / 10)) for k in range(11)] + [(m - 2.5, 116.2)]; slab_(n, q, 1.2, .1, 'enbblk'); n.band([(m + (u - m) * .975, 116.2 + (y - 116.2) * .94) for u, y in q], q, 1.31, M, closed=True)
    ltr(n, 'Teriyaki', m, 116.42, .36, 1.3, .015, SW, None, 'Georgia', 'normal', tol=.06, fit=1.7); ltr(n, 'SOHO', m - 1.65, 115.76, .3, 1.3, .015, SW, None, 'Arial', 'bold', tol=.06, fit=1.25); ltr(n, 'EXPRESS', m + 1.6, 115.76, .3, 1.3, .015, SW, None, 'Arial', 'bold', tol=.06, fit=1.45); n.disc(m, 115.95, .36, 1.3, 1.33, 'ensohg', 12); ftext(n, '582-2800', L - 2.6, 113.4, .34, .015, 'enbblk', 'Arial', 'bold', .07)
# ================================================================ University Pharmacy, 1320 East 200 South (way/507682586)
en('uwal', '#77787a', .85, 'plaster', 3., grime=.2); en('ured', '#a02a2c', .55); en('ucan', '#c3c2bd', .7, 'none', 3., grime=.3); en('ucrm', '#dcd7c6', .5)
def pharmacy(b):
    b.m = W = 'enuwal'; R_ = 'enured'; CG_ = 'Copperplate Gothic Bold'; b.small = .3; low = 109.6; K = (1428.6, -67.6, 1440.7, -45.4); b.top(rect(*K), 117.75, 'roofwhite'); Yc = 117.15; [F(b.side(*K, d), W, low, 117.95) for d in 'esw']
    n = b.side(*K, 'n'); L = n.L; wall3(n, 0, L, low, 117.95, [op(u, 114.95, a, 1.75, W, px, (), AF, .14, .06, lit=.8) for u, a, px in ((2.4, 3., 3), (5.6, 1.6, 2))], W); door(n, 8.1, 113.9, 2, .92, 2.3, .01, AF); b.lod or (n.box(9.6, 10.9, 115.7, 116.2, 0, .06, R_), n.box(L - .75, L - .1, 113.9, 116.7, .0, .08, SW))
    C = (1428.4, -70.7, 1440.8, -67.4); b.top(rect(*C), 117.8, 'roofwhite'); b.top(rect(*C), Yc, 'enucan', down=True)
    for d in 'new': v = b.side(*C, d); v.face(0, v.L, Yc, 117.8, 0, 'enucan'); b.lod or v.box(-.04, v.L + .04, 117.68, 117.86, 0, .05, SW)
    [b.box(x, low, -70.3, .16, Yc - low, .16, SA) for x in (1428.9, 1436.4)]
    # the red sign on the roof edge: two faces meeting at a corner, a big white U standing over each
    for p, q, big in (((1431.4, -70.1), (1439.6, -68.2), 1), ((1429.4, -66.6), (1431.4, -70.1), 0)):
        w = b.wall(p, q); w = b.wall(q, p) if w.n[1] > 0 else w; L = w.L; w.box(0, L, 118.3, 120.0, -.18, 0, R_, R_, always=True); w.quad([(0, 118.3, -.18), (L, 118.3, -.18), (L, 120.0, -.18), (0, 120.0, -.18)], w.N(0, 0, -1), R_)
        if b.lod: continue
        [w.box(0, L, y, y + .11, -.2, .04, SW) for y in (119.93, 118.25)]; U = L - (1.3 if big else .8); r = .5 if big else .38; y0, yt = 118.87, 120.6; wd = U - r - .45
        [ltr(w, t, .15 + wd / 2, y, h, 0, .03, 'enucrm', None, CG_, 'normal', tol=.06, fit=wd) for t, y, h in (('UNIVERSITY', 119.3, .5 if big else .3), ('PHARMACY', 118.68, .48 if big else .3))]
        arc = lambda rr, a0, a1: [(U + rr * math.cos(a0 + (a1 - a0) * i / 8), y0 + r + rr * math.sin(a0 + (a1 - a0) * i / 8)) for i in range(9)]; t_ = r * .42
        slab_(w, [(U - r, yt)] + arc(r, math.pi, 2 * math.pi) + [(U + r, yt), (U + r - t_, yt)] + arc(r - t_, 2 * math.pi, math.pi) + [(U - r + t_, yt)], .02, .14, SW, R_); [w.box(U + s * (r - t_ / 2) - t_ / 2 - .08, U + s * (r - t_ / 2) + t_ / 2 + .08, yt - .02, yt + .14, .02, .16, SW) for s in (-1, 1)]; ftext(w, 'DRUGS', U, 118.47, .24 if big else .18, .02, 'enucrm', 'Arial Narrow', 'bold', .08)
    b.lod or [swan(b.side(*C, 'n'), u, 117.75, SW, .5, .3, SW, .14) for u in (2., 4.8, 7.6, 10.4)]; rtu(b, [(1433., -52.2, 1.4, 1., 119.), (1436.8, -56.8, 1.6, 1.8, 119.2), (1432.8, -62.4, .8, .8, 118.4), (1435., -48.4, 1., 2., 119.2)], 117.75)
# ================================================================ The shop row on 200 South up to University Street (way/133336997)
en('rcor', '#a4a5a3', .75, 'none', 3., grime=.2); en('rgry', '#68665f', .88, course=.075, block=.24, joint=.012, js=.5, grime=.25); en('rmin', '#4a4b4e', .8, 'plaster', 3., grime=.2); en('rfed', '#7f7d75', .85, 'plaster', 3., grime=.2); en('rbrk', '#6b3b30', .88, course=.075, block=.24, joint=.012, js=.8, grime=.2); en('rslv', '#b9b9b6', .4)
def shoprow(b):
    b.m = G_ = 'enrgry'; CR = 'enrcor'; FD = 'enrfed'; b.small = .3; low = 110.; Z0, Z1 = -69.7, -53.8; X = [1441., 1452.2, 1460.1, 1467.3, 1475.5]; top = [119.35, 119.95, 120.5, 121.1]; roof = [118.7, 119.7, 120.1, 120.7]; zs = [Z1, Z1, Z1, -45.2]
    for i in range(4): b.top(rect(X[i], Z0, X[i + 1], zs[i]), roof[i], 'roofwhite')
    S2 = (1464.4, -45.2, 1475.5, -37.); b.top(rect(1461.2, Z1, 1467.3, -45.2), 121.1, 'roofwhite'); b.top(rect(*S2), 119.9, 'roofwhite'); [F(b.side(1461.2, Z1, 1475.5, -45.2, d), G_, low, 121.4) for d in 'sw']; [F(b.side(*S2, d), G_, low, 120.2) for d in 'sw']; F(b.side(X[0], Z0, 1461.2, Z1, 's'), G_, low, 119.4); F(b.side(X[0], Z0, X[1], Z1, 'w'), 'enuwal', low, 119.35)
    for i in range(1, 4): v = b.side(X[i], Z0, X[i + 1], zs[i], 'w'); v.face(0, v.L, top[i - 1] - .6, top[i], 0, (G_, 'enrmin', FD)[i - 1])
    n = b.side(X[0], Z0, X[4], Z1, 'n'); U = lambda x: X[4] - x
    # the restaurant: heavy cornice, four tall windows between white posts, a brick strip at its east end
    a, c = U(X[1]), U(X[0]); bs = a + 1.7; n.face(a, bs, low, 119., 0, 'enrbrk'); n.face(bs, c, 117.75, 119.35, 0, CR); n.face(bs, c, low, 115.3, 0, CR); wn = (c - bs - .3) / 4; pane3(n, bs + .15, c - .15, 115.3, 117.75, -.1, 4, (.78,), WF_, .1, .12, lit=.9); [n.box(bs + .15 + wn * k - .12, bs + .15 + wn * k + .12, 114.4, 117.75, -.1, .1, SW, always=True) for k in range(5)]; n.box(bs - .1, c + .1, 118.95, 119.4, -.3, .55, CR, CR, always=True)
    b.lod or [n.box(bs, c, y0, y1, 0, o, m) for y0, y1, o, m in ((118.7, 118.95, .35, CR), (118.5, 118.7, .18, CR), (117.75, 117.95, .12, CR), (115.2, 115.32, .12, SW))]
    def shop(i, m, hs, dr, y):
        a, c = U(X[i + 1]), U(X[i]); wall3(n, a, c, low, top[i], [op(a + u, y + .75, w_, h, m, px, (), AF, .14, .06, lit=.8) for u, w_, h, px in hs], m); dr and door(n, a + dr, y, 1, 1., 2.3, .01, AF); n.box(a, c, top[i] - .02, top[i] + .1, -.3, .06, m, always=True); return a, c
    # Boba Bee: black flat awning strip, the black hexagon with the yellow cup
    a, c = shop(1, G_, [(1.7, 2.2, 1.6, 2), (6., 2.4, 1.6, 2)], 3.6, 115.); n.box(a + .5, c - .5, 117.55, 117.7, 0, .5, 'enbblk', always=True)
    if not b.lod:
        h = (a + c) / 2 - 1.; slab_(n, [(h + .62 * math.cos(math.pi * k / 3), 118.75 + .62 * math.sin(math.pi * k / 3)) for k in range(6)], 0, .12, 'enbblk'); n.poly([(h - .24, 118.4), (h + .24, 118.4), (h + .34, 119.), (h - .34, 119.)], .13, 'ensbye'); n.box(h - .38, h + .38, 118.98, 119.08, .12, .14, 'ensbye'); [n.box(h - .3, h + .3, y, y + .05, .13, .14, 'enbblk', bottom=False) for y in (118.55, 118.78)]
        [ltr(n, t, h + 1.75, y, .46, 0, .06, 'enbblk', None, 'Franklin Gothic Heavy', 'normal', tol=.05, fit=1.6) for t, y in (('BOBA', 118.82), ('BEE', 118.24))]
        [(n.box(u - .09, u + .09, 118.5, 118.75, 0, .16, SK), n.box(u - .07, u + .07, 118.46, 118.5, .02, .14, 'lampglow')) for u in (a + .5, c - .5)]
    a, c = shop(2, 'enrmin', [(1.4, 1.7, 1.7, 1), (5.6, 2.2, 1.7, 1)], 3.4, 115.5); n.box(a + .3, c - .3, 118.15, 118.3, 0, .45, 'enbblk', always=True); b.lod or [ltr(n, t, (a + c) / 2, y, h, 0, .05, 'enrslv', None, 'Constantia', g, tol=.05, fit=3.1) for t, y, h, g in (('THE MINT', 119.4, .46, 'bold'), ('FACIAL BAR', 118.93, .3, 'normal'))]
    a, c = shop(3, FD, [(4.6, 4.6, 1.8, 3)], 0, 116.2)
    def fed(v, u, k): v.box(u - 2.55 * k, u + 2.55 * k, 119.25, 120.35, 0, .12, SW, always=True); [ltr(v, t, u + e * k, 119.48, .68 * k, .12, .04, 'enuwal', None, 'Arial', g, tol=.045, fit=f * k) for t, e, f, g in (('Fed', -1.66, 1.35, 'bold'), ('Ex', -.52, .85, 'bold'), ('Office', 1.1, 2.1, 'normal'))]
    fed(n, a + 4.5, 1.)
    # University Street: long grey wall with two windows, the entrance under a small flat canopy at the corner
    e = b.side(X[3], Z0, X[4], -37., 'e'); L = e.L; z_ = 8.2; wall3(e, z_, L, low, 121.1, [op(L - u, 118.1, 1.7, 1.5, FD, 2, (), AF, .14, .06, lit=.7) for u in (8.2, 13.4)], FD); e.face(0, z_, low, 120.2, 0, FD); e.box(z_, L, 121.08, 121.2, -.3, .06, FD, always=True); fed(e, L - 5., .9)
    door(e, L - 1.5, 116.45, 2, .92, 2.2, .01, AF); e.box(L - 2.9, L + .5, 118.85, 119.05, 0, 1.2, 'enrslv', always=True); n.box(0, 1.4, 118.85, 119.05, 0, 1.2, 'enrslv')
    for q, y in (([(1445.6, -64., 1.6, 1.6, 119.7), (1446.4, -58.2, 2., 1.6, 119.7), (1441.9, -55.6, 1., 1., 120.)], 118.7), ([(1464.8, -61.8, 2., 1.2, 121.5), (1463.6, -55., 1.2, 1.6, 121.5), (1457.8, -55.2, 1.6, .8, 121.)], 119.7), ([(1470.6, -55., 1.6, 1.4, 122.1)], 120.7), ([(1471.4, -41.4, 1.4, 1.2, 121.2)], 119.9)): rtu(b, q, y)
# ================================================================ Two houses north of B&D Burgers: 216 South (way/133337041) and 208 South (way/133337038)
en('2gry', '#9d978b', .85, 'plaster', 3., grime=.3); en('2wht', '#b9b5aa', .85, 'plaster', 3., grime=.3); en('2drk', '#2c2a2b', .75); en('2rf', '#3c3b3d', .92, 'slate', 1.8, grime=.2)
def house216(b):
    b.m = W = 'en2gry'; T_ = 'en2wht'; RF = 'en2rf'; b.small = .35; low = 103.6; K = (1318.4, -33.6, 1329.3, -22.9); E = 114.05; [F(b.side(*K, d), W, low, E) for d in 'nsw']; w = b.side(*K, 'e')
    H = [hw(u, y, a, h, W, p, 2 if p > 1 else 1, WH, 2, (.1, .14, .1), .1, 4) for u, y, a, h, p in ((2.3, 111.6, 1.5, 1.75, 2), (5.3, 112.35, .85, .8, 1), (8.4, 111.6, 1.5, 1.75, 2))]; wall(w, 0, w.L, 110.9, E, H, W, trimmat=T_); wall3(w, 0, w.L, low, 110.9, [op(u, 108.35, 1.7, 1.8, W, 1, (), WF_, .1, .08) for u in (2.4, 8.3)], W)
    b.lod or [w.box(u + s * 1.05 - .26, u + s * 1.05 + .26, 111.55, 113.2, 0, .05, 'en2drk') for u in (2.3, 8.4) for s in (-1, 1)]; door(w, 5.3, 108., 1, 1., 2.15, .01, 'en2drk')
    hipr(b, (1317.6, -34.4, 1330.1, -22.1), E, (1321.6, -29., 1326.2, -27.5), 116.85, RF, T_, .22); dorm(b, 'e', 1328.5, -28.2, 2., 115.1, .75, 2.2, W, T_, RF, 'hip', .4, .3, (.95, .5), 2, 1)
    P = (1329.3, -33.2, 1332.2, -23.3); b.top(rect(*P), 107.95, 'enconcp')
    for d in 'nes': v = b.side(*P, d); v.face(0, v.L, low, 107.95, 0, 'enconcp')
    hipr(b, (1328.2, -33.7, 1332.7, -22.8), 110.55, (1329.2, -32.2, 1329.4, -24.3), 111.35, RF, T_, .25); [b.box(1331.9, 107.95, z, .16, 2.4, .16, T_) for z in (-32.9, -29.9, -26.6, -23.6)]
    A = (1316.4, -32.6, 1318.4, -23.2); b.top(rect(*A), 110.7, 'roof'); [F(b.side(*A, d), W, low, 110.7) for d in 'nsw']
def house208(b):
    b.m = W = 'en2wht'; D = 'en2drk'; RF = 'en2rf'; b.small = .35; low = 103.6; K = (1313., -49.2, 1329.8, -39.7); E = 113.85; [F(b.side(*K, d), W, low, E) for d in 'nesw']; w = b.side(*K, 'e'); L = w.L
    pane3(w, 1.6, 3.7, 111.7, 113.2, .02, 2, (), D, .09, .08); pane3(w, L - 3.1, L - 2.2, 111.2, 113.2, .02, 1, (), D, .09, .08); w.box(0, L, 110.85, 111.05, 0, .07, D)                                              # upper floor white over a dark band
    [pane3(w, u - .85, u + .85, 108.6, 110.3, .02, 2, (), D, .08, .08) for u in (2.4, L - 2.4)]; door(w, L / 2, 108.2, 1, 1., 2.15, .01, D)
    hipr(b, (1312.2, -50., 1330.7, -38.9), E, (1317.6, -44.7, 1326.4, -44.2), 116.35, RF, D, .22); dorm(b, 'e', 1329., -44.4, 2.6, 114.75, .75, 2.2, W, D, RF, 'hip', .45, .3, (1.5, .5), 3, 1)
    P = (1329.8, -48.9, 1332.4, -40.); b.top(rect(*P), 108.15, 'enconcp')
    for d in 'nes': v = b.side(*P, d); v.face(0, v.L, low, 108.15, 0, D)
    hipr(b, (1328.8, -49.4, 1332.9, -39.5), 110.7, (1329.7, -48., 1329.9, -41.), 111.4, RF, D, .25); [b.box(1332.1, 108.15, z, .16, 2.35, .16, 'enbrail') for z in (-48.6, -45.8, -43.1, -40.3)]
# ----------------------------------------------------------------
LANDMARKS = [
    L_('bd_burgers', 'B&D Burgers, 222 South 1300 East', (1316., -10.), 106.6, bd, [(1315, -15, 106.6), (1337, -12, 107.7), (1300, -8, 105.5)], [133337046], [rect(1296., -13.6, 1335.4, -5.2), cw([(1300.7, -13.4), (1305.2, -19.4), (1310.6, -19.4), (1310.6, -13.4)])]),
    L_('osteria_amore', 'Osteria Amore, 224 South 1300 East', (1322., 2.), 106.4, osteria, [(1310, 0, 106.0), (1337, 4, 107.6)], [133337042], [rect(1304.8, 3., 1334.7, 9.6), rect(1313.8, -3.9, 1334.7, 3.)]),
    L_('indochine_1300e', 'Indochine, 230 South 1300 East', (1324., 17.5), 106.8, indochine, [(1310, 19, 106.4), (1337, 17, 107.6)], [133337043], [rect(1315.6, 11.1, 1333.9, 23.7), rect(1307.7, 11.1, 1315.6, 16.5)]),
    L_('coffee_tonic_240s', '240 South 1300 East', (1320., 32.), 106.6, shop240, [(1320, 42, 106.7), (1337, 32, 107.8), (1303, 34, 105.6)], [133337040], [rect(1306., 25.3, 1334., 38.8)]),
    L_('yellow_rose', 'Yellow Rose, 250 South 1300 East', (1322., 59.5), 106.8, yellow, [(1316, 67, 106.6), (1337, 60, 107.6)], [133337039], [rect(1307., 54., 1334.9, 65.3)]),
    L_('keybank_290s', 'KeyBank, 290 South 1300 East', (1323., 117.), 106.6, keybank, [(1311, 117, 106.2), (1335, 124, 107.4), (1329, 108, 107.)], [133337045, 508311873], [rect(1314.4, 102.3, 1325.7, 117.), rect(1314.4, 117., 1332.7, 131.1)]),
    L_('the_pie_275s', 'The Pie Pizzeria take-out, 275 South 1300 East', (1398., 104.), 109.6, pie, [(1387, 104, 109.3), (1392, 112, 109.4), (1409, 105, 111.2)], [507682624], [rect(1390.1, 93.8, 1405.4, 105.), rect(1394., 105., 1405.4, 115.)]),
    L_('wells_fargo_235s', 'Wells Fargo, 235 South 1300 East', (1394., 40.), 109.5, wells, [(1378, 40, 109.2), (1390, 52, 109.6), (1410, 40, 110.1)], [133330227, 507682587], [rect(1381.2, 29.2, 1407., 48.6), rect(1395.4, 48.4, 1405.2, 58.6)]),
    L_('brick_block_227s', 'Brick block on 1300 East between Subway and the grey pavilion', (1396., 1.), 110.2, brickblock, [(1378, 0, 109.3), (1405, 10, 111.2), (1415, 0, 112.2)], [133337017], [rect(1381.6, -6., 1412.2, 7.4)]),
    L_('grey_pavilion_1300e', 'Grey pavilion, 1300 East', (1390.5, 16.), 109.9, pavilion, [(1379, 13, 109.6), (1402, 18, 111.2)], [133337016], [rect(1382., 11., 1399.8, 20.8)]),
    L_('subway_221s', 'Subway, 221 South 1300 East', (1392.5, -14.4), 110., subway, [(1378, -14, 109.6), (1392, -21, 110.3), (1407, -15, 110.8)], [507682622], [rect(1381.7, -18.1, 1403.7, -10.6)]),
    L_('seven_eleven_209s', '7-Eleven, 209 South 1300 East', (1414., -39.), 110.9, seven, [(1403, -40, 111.0), (1385, -36, 110.3), (1412, -23, 111.2)], [133337014], [rect(1406.6, -52.2, 1423.6, -26.2)]),
    L_('meldrum_house', 'Meldrum House, 1310 East 200 South', (1396., -63.), 110.2, meldrum, [(1376, -62, 109.6), (1388, -49, 110.3), (1405, -58, 111.7), (1400, -75, 111.1)], [507682602], [rect(1382.9, -71.4, 1416.9, -61.1), rect(1378.3, -71.9, 1393.2, -52.2)]),
    L_('soho_express_200s', 'Soho Express teriyaki, 200 South', (1423., -64.), 113., soho, [(1423, -73, 113.), (1420, -56, 113.)], [507682600], [rect(1417.2, -69.4, 1428.4, -58.4)]),
    L_('university_pharmacy', 'University Pharmacy, 1320 East 200 South', (1434.6, -57.), 113.8, pharmacy, [(1434, -73, 113.6), (1434, -42, 113.9)], [507682586], [rect(1428.6, -70.7, 1440.8, -45.4)]),
    L_('shop_row_200s_univ', 'Boba Bee, The Mint, FedEx Office, 200 South at University Street', (1460., -57.), 114.4, shoprow, [(1447, -73, 114.6), (1470, -73, 116.), (1478, -55, 116.9), (1450, -50, 114.4)], [133336997], [rect(1441., -69.7, 1475.5, -53.8), rect(1461.2, -53.8, 1475.5, -37.)]),
    L_('house_216s_1300e', '216 South 1300 East', (1324., -28.3), 106.3, house216, [(1313, -28, 106.2), (1335, -28, 107.7)], [133337041], [rect(1316.4, -33.6, 1332.2, -22.9)]),
    L_('house_208s_1300e', '208 South 1300 East', (1322., -44.4), 106.6, house208, [(1322, -37, 106.9), (1335, -44, 108.1)], [133337038], [rect(1313., -49.2, 1332.4, -39.7)]),
]
