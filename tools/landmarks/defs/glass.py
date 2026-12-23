# 222 South Main (2009), 111 South Main (2016) and the Eccles Theater (2016): the new glass of Main Street
import kit
from kit import *
mat('t2panel', (.17, .175, .18), .5, 'concrete', 3., course=1.5, block=3.2, joint=.03, js=.4, grime=.2); mat('t2white', (.44, .47, .48), .4, 'metal', 3.); mat('blade', (.55, .56, .50), .5, 'none', 9.); kit.GLOW |= {'blade'}
mat('t1slat', (.36, .235, .13), .55, 'wood', 1.6, course=60., block=.16, joint=.05, js=.9); mat('t1port', (.26, .125, .05), .5, 'wood', 2., course=30., block=.3, joint=.02, js=.4); mat('t1inner', (.115, .095, .078), .6, 'plaster', 3., course=2.4, block=1.2, joint=.015, js=.3); mat('t1floor', (.30, .28, .25), .35, 'stone', 3.); mat('t1box', (.44, .45, .44), .5, 'none', 3.); mat('t1sky', (.20, .23, .29), .6, 'none', 9.); mat('t1sun', (.42, .20, .07), .6, 'none', 9.); mat('t1ink', (.02, .02, .022), .5, 'none', 9.)
mat('ecink', (.13, .13, .125), .6, 'none', 9.); mat('ecp1', (.10, .035, .06), .5, 'none', 9.); mat('ecp2', (.035, .045, .07), .5, 'none', 9.); mat('ecp3', (.22, .075, .03), .5, 'none', 9.); mat('ecp4', (.045, .10, .11), .5, 'none', 9.); mat('ecp5', (.40, .33, .22), .5, 'none', 9.)
mat('t1white', (.50, .505, .50), .45, 'metal', 3.); mat('t1louvre', (.36, .335, .29), .45, 'metal', 2., course=.3, block=3., joint=.05, js=.6); mat('t1gold', (.42, .24, .09), .4, 'wood', 2., course=30., block=.2, joint=.02, js=.4); mat('t1steel', (.58, .58, .57), .5, 'metal', 3.)
mat('ecwhite', (.50, .495, .475), .7, 'concrete', 3., course=3., block=4.2, joint=.02, js=.25, grime=.2); mat('ecwood', (.25, .115, .045), .55, 'wood', 1.8, course=.16, block=5., joint=.02, js=.6); mat('ecgrey', (.33, .325, .31), .75, 'concrete', 3., course=1.5, block=3., joint=.02, js=.3)
G2 = dict(glass=(.44, .66, .76), mirror=.50, frame=(.40, .43, .44), fw=.04, lit=.28, cool=.55, blinds=.3)

def t222(b):
    P, W = 't2panel', 't2white'; b.m = P; b.small = .8; b.floodf = lambda x, y, z, n: .15 * math.exp(-y / 8.); Y = 15.6; N = 18; F = (88.0 - Y) / N
    pat = Pat(1.5, F, .02, 1.48, .12, F - .95, .06, 0, 1, 1, span=1, spanc=(.30, .36, .39), spanm=.3, **G2); lan = Pat(1.5, 3.6, .03, 1.47, .05, 3.55, .05, 0, 1, 1, **{**G2, 'lit': 1., 'room': 2, 'blinds': 0., 'mirror': .38, 'cool': .25})
    prism = [(-1820., -46.9), (-1806.2, -46.9), (-1800.4, -28.2), (-1800.4, -26.3), (-1806.8, 9.3), (-1820., 9.4)]; slab = rect(-1842.9, -41.8, -1828.6, 8.8); mid = rect(-1828.6, -40., -1820., 7.6)
    def lines(w, y1, n):
        if b.lod: return
        for j in range(n + 1):                                               # two pale lines to every floor
            for e in (0., .95): w.box(0, w.L, Y + j * F - e - .06, Y + j * F - e + .06, 0, .14, W, bottom=True)
    for Q, top in ((slab, 88.9), (mid, 93.8)):
        n = N if top < 90 else N + 1
        for w in b.walls(Q): w.face(0, w.L, 0, Y, 0, P); w.face(0, w.L, Y, top, 0, W, pat, None, (top - Y) / F); lines(w, top, n) if w.L > 5 else None
        b.top(Q, 87.8 if top < 90 else 92.6, 'roof'); b.parapet(Q, 87.8 if top < 90 else 92.6, top - (87.8 if top < 90 else 92.6), .3, W)
    for w in b.walls(prism):
        if w.L < 3: w.face(0, w.L, 0, 96.2, 0, 'dark'); w.box(w.L / 2 - .35, w.L / 2 + .35, 15.6, 97.2, .1, 1.3, 'blade', always=True); continue
        w.face(0, w.L, 0, 88., 0, W, None) if w.n[0] < -.9 else (w.face(0, w.L, 0, Y, 0, P), w.face(0, w.L, Y, 88., 0, W, pat, None, N)); w.face(0, w.L, 88., 95.2, 0, W, lan, None, 2); lines(w, 88., N) if w.n[0] > -.9 else None
        w.box(0, w.L, 95.1, 95.3, -.12, .12, W, always=True)
        if not b.lod: k = round(w.L / 6); [w.quad([(q * w.L / k - .1, 88, -.3), (q * w.L / k + .1, 88, -.3), (q * w.L / k + .1, 95.2, -.3), (q * w.L / k - .1, 95.2, -.3)], w.N(0, 0, -1), W) for q in range(k + 1)]
        w.quad([(w.L, 91., -.06), (0, 91., -.06), (0, 95.2, -.06), (w.L, 95.2, -.06)], w.N(0, 0, -1), 'lampglow' if 0 else W)
    b.top(prism, 92.3, 'roof'); b.box(-1814., 92.3, -29, 8, 1.2, 8, 'white'); b.box(-1812., 92.3, -8, 9, .8, 16, 'white')
    pod = [(-1828.5, -48.3), (-1799.8, -48.3), (-1799.8, 7.6), (-1828.5, 7.6)]; big = Pat(9.0, Y, 1.1, 8.6, 5.4, 13.6, .5, 0, 4, 2, room=0, **{**G2, 'lit': .6, 'frame': (.05, .05, .055), 'mirror': .28, 'glass': (.55, .68, .72)}); shop = Pat(4.5, 5., .3, 4.4, .1, 4.2, .4, 0, 2, 1, room=3, lit=.85, cool=.3, glass=(.5, .56, .56), mirror=.15, frame=(.05, .05, .055))
    for w in b.walls(pod): w.face(0, w.L, 5., Y, 0, P, Pat(9., Y - 5., .9, 8.6, .7, 8.8, .5, 0, 4, 2, room=0, **{**G2, 'lit': .6, 'frame': (.05, .05, .055), 'mirror': .28, 'glass': (.55, .68, .72)})); w.face(0, w.L, 0, 5., 0, P, shop)
    b.top(pod, Y - .5, 'roofwhite'); b.parapet(pod, Y - .5, .6, .4, P)

def t111(b):
    W = 't1white'; b.m = W; b.small = .8; b.floodf = lambda x, y, z, n: (.8 if y < 9.85 and x > -1758.9 and z > -308.9 else 0.) + .15 * math.exp(-y / 8.); x0, x1, z0, z1 = -1760.6, -1712.5, -310.6, -269.0; Y = 13.4; N = 24; F = (117.9 - Y) / N; Q = rect(x0, z0, x1, z1)
    pat = Pat(1.5, F, .02, 1.48, .55, F - .55, .08, 0, 1, 1, span=1, spanc=(.42, .43, .42), glass=(.36, .52, .64), mirror=.46, frame=(.10, .12, .13), fw=.035, lit=.3, cool=.5, blinds=.2)
    for w in b.walls(Q):
        w.face(0, w.L, Y, 117.9, 0, W, pat, None, N); w.box(0, w.L, Y - .1, Y + .45, 0, .3, W, bottom=True)
        if b.lod: continue
        for j in range(1, N + 1): y = Y + j * F; w.box(0, w.L, y - .60, y - .48, 0, .30, W, bottom=True); w.box(0, w.L, min(y + .46, 117.85), min(y + .56, 117.9), 0, .16, W, bottom=True)
        n = round(w.L / 1.5)
        for k in range(1, n):
            u = k * w.L / n; [w.quad([(u + s * .025, Y, 0), (u + s * .025, Y, .24), (u + s * .025, 117.9, .24), (u + s * .025, 117.9, 0)], w.N(s, 0, 0), W) for s in (-1, 1)]; w.face(u - .025, u + .025, Y, 117.9, .24, W)
    In = rect(x0 + 1.2, z0 + 1.2, x1 - 1.2, z1 - 1.2); Lob = rect(x0 + 4.6, z0 + 4.6, x1 - 2, z1 - 4.5)
    b.quad([(x0, Y, z0), (x1, Y, z0), (x1, Y, z1), (x0, Y, z1)], (0, -1, 0), 't1gold')
    b.extrude(In, 9.8, Y, 't1louvre', None); b.quad([(x0 + 1.2, 9.8, z0 + 1.2), (x1 - 1.2, 9.8, z0 + 1.2), (x1 - 1.2, 9.8, z1 - 1.2), (x0 + 1.2, 9.8, z1 - 1.2)], (0, -1, 0), 't1gold')
    # the hall: glass too clear to see, so only its fins stand in front of what is inside: curved timber strips to 100 South, a dark wall with a wide picture to Main Street
    H = 9.8; gx, gz, gs = x0 + 1.3, z0 + 1.3, z1 - 1.3; xi, zi = x0 + 9., z0 + 7.5; k_ = 5 if b.lod else 11; cur = [(-1714. - 30.6 * t, z0 + 3.6 + 3.9 * (1 - math.cos(math.pi * t)) / 2 + .9 * math.sin(2 * math.pi * t)) for t in [i / k_ for i in range(k_ + 1)]]
    def inside(p, q, y0, y1, m):
        w = b.wall(p, q); w = w if (w.n[0] + w.n[1]) < 0 else b.wall(q, p); w.face(0, w.L, y0, y1, 0, m); return w
    for p, q in zip(cur, cur[1:]): inside(p, q, 0, H, 't1slat')
    inside(cur[-1], (xi, zi), 0, H, 't1inner'); w = inside((xi, zi), (xi, gs), 0, H, 't1inner'); inside((x1 - 1.3, gz), (x1 - 1.3, cur[0][1]), 0, H, 't1louvre') if 0 else None
    b.top([(gx, gz), (x1 - 1.3, gz), *cur, (xi, zi), (xi, gs), (gx, gs)], .05, 't1floor')
    w.face(4., 13.5, 2.0, 6.6, .06, 't1inner'); w.face(4.2, 13.3, 4.2, 6.4, .08, 't1sky'); w.face(4.2, 13.3, 3.5, 4.2, .08, 't1sun'); w.face(4.2, 13.3, 2.2, 3.5, .08, 't1port'); w.box(1., 17., 7.4, 7.7, 0, .3, 't1sun', always=True)
    b.quad([(gx, 0, gs), (xi, 0, gs), (xi, H, gs), (gx, H, gs)], (0, 0, -1), 't1louvre'); b.quad([(x1 - 1.3, 0, gz), (x1 - 1.3, 0, cur[0][1]), (x1 - 1.3, H, cur[0][1]), (x1 - 1.3, H, gz)], (-1, 0, 0), 't1louvre'); e_ = b.side(gx, gz, x1 - 1.3, z1 - 1.3, 'e'); e_.face(0, e_.L, 0, H, 0, 't1louvre'); e_ = b.side(gx, gz, x1 - 1.3, z1 - 1.3, 's'); e_.face(0, e_.L, 0, H, 0, 't1louvre')
    for u, v in ((x0 + 3.8, z0 + 3.8), (x0 + 3.8, -290), (x0 + 3.8, z1 - 4), (-1737, z0 + 2.9), (x1 - 4, z0 + 2.9)): b.lathe(u, v, [(.45, 0), (.45, H)], W, 10)
    for d in 'nw':
        w = b.side(gx, gz, x1 - 1.3, gs, d); n = round(w.L / 3.1); w.box(0, w.L, 0, .12, -.2, .05, 't1steel', always=True)
        if not b.lod: [w.box(min(max(w.L * i / n, .03), w.L - .03) - .03, min(max(w.L * i / n, .03), w.L - .03) + .03, 0, H, -.3, 0, 't1steel', bottom=False, top=False) for i in range(n + 1)]; w.box(0, w.L, 6.45, 6.5, -.05, .02, 't1steel')
    # the brown porch on 100 South, the tan one by the theatre, the white box over the cafe
    for (a0, a1, c0, c1), h, d, m in (((-1752.6, -1744.7, z0 - .1, z0 + 3.6), 6.4, 'n', 't1port'), ((x0 - .1, x0 + 3.4, -276.6, -270.6), 5.5, 'w', 't1gold')):
        b.box((a0 + a1) / 2, 0, (c0 + c1) / 2, a1 - a0, h, c1 - c0, m); w = b.side(a0, c0, a1, c1, d); w.face(.9, w.L - .9, 0, h - 1.5, .02, m, Pat((w.L - 1.8) / 2, h - 1.5, .05, None, 0, h - 1.6, .5, 0, 2, 1, room=0, lit=1., cool=.05, blinds=0., glass=(.5, .46, .38), mirror=.12, frame=(.07, .05, .04), fw=.05), 2, 1)
    w = b.side(-1736.4, z0 + .2, x1 - .6, z0 + 3.4, 'n'); L = w.L; w.face(0, L, 2.85, 3.7, 0, 't1box'); w.face(L - 4.3, L, 0, 2.85, 0, 't1box'); w.face(0, .5, 0, 2.85, 0, 't1box'); b.top(rect(-1736.4, z0 + .2, x1 - .6, z0 + 3.4), 3.7, 't1box'); q = b.side(-1736.4, z0 + .2, x1 - .6, z0 + 3.4, 'w'); q.face(0, q.L, 0, 3.7, 0, 't1box')
    w.face(.5, L - 4.3, 0, 2.85, -.6, 't1ink', Pat((L - 4.8) / 6, 2.85, .03, None, .05, 2.8, .05, 0, 1, 1, room=0, lit=1., cool=.05, blinds=0., glass=(.3, .28, .25), mirror=.15, frame=(.05, .05, .05), fw=.03), 6, 1); w.quad([(.5, 2.85, -.6), (L - 4.3, 2.85, -.6), (L - 4.3, 2.85, 0), (.5, 2.85, 0)], (0, -1, 0), 't1box', ao=.6)
    if not b.lod: w.disc(L - 2.2, 2.1, .55, .02, .08, 't1ink', 16)
    b.top(Q, 116.7, 'roof'); [w.quad([(0, 116.7, -.05), (w.L, 116.7, -.05), (w.L, 117.9, -.05), (0, 117.9, -.05)], w.N(0, 0, -1), W) for w in b.walls(Q)]
    b.extrude(rect(-1755., -299., -1726., -274.), 116.7, 118.4, W, 'roof')
    S = 't1steel'                                                            # the hat truss from which the outer columns hang
    if not b.lod:
        X = [x0 + 1.4 + k * (x1 - x0 - 2.8) / 6 for k in range(7)]; Z = [z0 + 1.4 + k * (z1 - z0 - 2.8) / 5 for k in range(6)]; hh = 118.5
        for z in (z0 + 1.4, z0 + 6.4, z1 - 6.4, z1 - 1.4): b.bar((x0 + 1.4, hh, z), (x1 - 1.4, hh, z), .28, S)
        for x in (x0 + 1.4, x0 + 6.4, x1 - 6.4, x1 - 1.4): b.bar((x, hh, z0 + 1.4), (x, hh, z1 - 1.4), .28, S)
        for k in range(6):
            for za, zb in ((z0 + 1.4, z0 + 6.4), (z1 - 1.4, z1 - 6.4)): b.bar((X[k], hh, za if k % 2 else zb), (X[k + 1], hh, zb if k % 2 else za), .2, S)
        for k in range(5):
            for xa, xb in ((x0 + 1.4, x0 + 6.4), (x1 - 1.4, x1 - 6.4)): b.bar((xa if k % 2 else xb, hh, Z[k]), (xb if k % 2 else xa, hh, Z[k + 1]), .2, S)

def eccles(b):
    W, O, G = 'ecwhite', 'ecwood', 'ecgrey'; b.m = W; b.small = .6; b.floodf = lambda x, y, z, n: .5 * max(0., min(1., 1.1 - abs(y - 12.) / 14.)) if x < -1750 else .1
    xf, zn, zs = -1759., -268.6, -222.2; L = zs - zn; gl = dict(glass=(.55, .74, .80), mirror=.32, frame=(.30, .31, .31), room=2, lit=1., cool=.08, blinds=0.)
    b.extrude(rect(xf + 2.2, zn, -1745, zs - 1.), 0, 5.7, G, None, Pat(2.6, 5.7, .08, 2.52, .1, 5.6, .15, 0, 1, 2, fw=.07, **{**gl, 'room': 3}))
    b.extrude(rect(xf + 2., zn, -1674.4, zs + 1.), -1.4, .02, G, G); b.extrude(rect(-1708.4, -221.3, -1674.6, -195.8), -1.6, .02, G, G)
    ZP = lambda p: (.001812 - 1 / (p + 300)) / .0001325 * 5.92                  # metres from the north end, read off the photograph eccles_theater/0.jpg
    # the slab with the name: a wedge that comes forward towards the south
    zq = zn + 8.8; slab = [(xf - .4, zq), (xf - 2.2, zs + .8), (-1745, zs + .8), (-1745, zq)]; b.extrude(slab, 5.7, 7.5, W, W); b.quad([(x, 5.69, z) for x, z in slab], (0, -1, 0), O)
    w = b.wall(slab[0], slab[1], 0) if 0 else None
    for w in b.walls(slab):
        if w.L > 30 and w.n[0] < -.9:
            for t, p, q in (('GEORGE S.', 323.5, 389.), ('AND', 399., 426.5), ('DOLORES', 438.5, 523.5), ('DOR\u00c9', 542., 599.), ('ECCLES', 620., 725.), ('THEATER', 747.5, 915.)):
                a, c = ZP(p) - 8.8, ZP(q) - 8.8; [w.text(ch, a + (i + .5) * (c - a) / len(t), 6.1, 1.0, .012, .012, 'ecink', 'Arial', 'normal', simp=.05) for i, ch in enumerate(t) if ch != ' ']
    b.extrude(rect(xf + 1.1, zq, -1745, zs - .3), 7.5, 17.4, W, None, Pat(3.1, 9.9, .04, 3.06, .1, 9.7, .15, 0, 1, 4, fw=.06, **gl))
    w = b.side(xf + 1.1, zq, -1745, zs - .3, 'w'); LL = w.L; flip = lambda t: t if w.p(0, 0)[2] < w.p(1, 0)[2] else LL - t
    fins = [ZP(p) - 8.8 for p in (356, 368, 379, 415, 429, 443.5, 488.5, 507.5, 530, 585, 609, 635, 705, 736.5, 770, 860, 900, 943.5)]                      # six groups of three
    for t in fins:
        u = flip(t); w.box(u - .17, u + .17, 7.5, 16.6, 0, .75, W, always=t in fins[::3])
    w.box(-.4, LL + .4, 16.5, 17.7, 0, 1.0, W, bottom=True, always=True); u0 = flip(1.6); w.box(min(flip(0), flip(3.4)), max(flip(0), flip(3.4)), 7.5, 18.9, 0, .95, W, always=True)          # rim; blank white panel at the north end
    # terrace: rail, piers, the timber-lined roof with its six openings
    if not b.lod:
        for k in range(int(LL / .28)): w.face(k * .28, k * .28 + .05, 17.7, 18.75, .85, G)
        w.box(0, LL, 18.72, 18.8, .8, .9, G)
    b.top(rect(xf + .2, zq, -1752.6, zs), 17.5, 'slab'); R0, R1 = 21.4, 22.6; ra, rb = xf - .3, -1752.6; n = 7; zz = lambda k: zn + 1.5 + k * (zs - 1. - zn - 1.5) / n
    b.extrude(rect(ra, zn + .5, rb, zs + .6), R0, R1, W, None, always=True) if 0 else None
    for d, (a0, a1) in dict(w=(ra, ra + 1.3), e=(rb - 1.6, rb)).items(): b.extrude(rect(a0, zn, a1, zs + .6), R0, R1, W, W); b.quad([(a0, R0 - .01, zn), (a1, R0 - .01, zn), (a1, R0 - .01, zs + .6), (a0, R0 - .01, zs + .6)], (0, -1, 0), O)
    for k in range(n + 1):
        z = zz(k); za, zb = (zn + .5 if k == 0 else z - 1.7), (zs + .6 if k == n else z + 1.7); b.extrude(rect(ra + 1.3, za, rb - 1.6, zb), R0, R1, W, W); b.quad([(ra + 1.3, R0 - .01, za), (rb - 1.6, R0 - .01, za), (rb - 1.6, R0 - .01, zb), (ra + 1.3, R0 - .01, zb)], (0, -1, 0), O)
        b.box(xf + 1.7, 17.5, z, .9, R0 - 17.5, .7, W, None) if z > zq + .5 else None
    w = b.side(-1752.6, zn, -1745, zs + .4, 'w'); w.face(0, w.L, 17.5, R1, 0, O, Pat(2.2, R1 - 17.5, .06, 2.14, .1, 3., .1, 0, 1, 1, **gl))
    # the open north end: a tall white pier, two deep terraces with white fronts and grey rails, dark poster fields under them
    b.extrude(rect(xf - .5, zn, xf + 3.6, zn + 1.9), 0, R0, W, None); T0, T1, XB = zn + 1.9, zq, xf + 4.4
    w = b.side(XB, zn, -1745, zq + .1, 'w'); w.face(0, w.L, 5.7, R1, 0, G, Pat(w.L / 3, (R1 - 5.7) / 3, .15, None, .2, 4.4, .15, 0, 3, 1, **{**gl, 'room': 0, 'lit': .8, 'glass': (.16, .18, .19), 'mirror': .14, 'frame': (.07, .07, .07)}), 3, 3); q = b.side(xf + 1.1, zq, -1745, zs, 'n'); q.face(0, q.L, 5.7, R0, 0, W)
    for y0_, y1_ in ((9.4, 11.9), (15.6, 18.)):
        P = rect(xf - .4, T0, XB, T1); w = b.side(xf - .4, T0, XB, T1, 'w'); w.face(0, w.L, y0_, y1_, 0, W); b.top(P, y0_, W, down=True); w.quad([(0, y1_, 0), (w.L, y1_, 0), (w.L, y1_, -.3), (0, y1_, -.3)], (0, 1, 0), W); b.top(P, y1_ - 1.2, 'slab')
        if not b.lod: w.box(0, w.L, y1_ + .84, y1_ + .9, -.2, -.1, G); [w.face(.1 + .28 * k, .15 + .28 * k, y1_, y1_ + .84, -.15, G) for k in range(int(w.L / .28))]
    w = b.side(xf + 1.9, T0, XB, T1, 'w'); w.face(0, w.L, 5.7, 9.4, 0, 't1ink'); p = (w.L - .3) / 4
    for k, (m, m2) in enumerate((('ecp1', 'ecp5'), ('ecp2', 'ecp1'), ('ecp3', 'ecp5'), ('ecp4', 'ecp3'))):      # own shapes only, no real poster
        a = .15 + p * k + .08; c = a + p - .16; w.face(a, c, 5.95, 9.2, .03, m)
        if not b.lod: w.disc((a + c) / 2, 7.9, p * .24, .035, .036, m2, 10); w.face(a + .2, c - .2, 6.2, 6.7, .036, m2)
    b.extrude(rect(-1752.6, zs - 9., -1736, zs + .4), 0, 26.6, G, 'roofwhite'); b.extrude(rect(-1751, -266, -1734, zs - 9.), 17., 26.6, W, 'roofwhite')
    b.extrude(rect(-1752.6, zn, -1737, zs), 0, 22.4, G, 'roofwhite'); b.extrude(rect(-1742., -271., -1708., -220.8), 0, 22.7, G, 'roofwhite'); b.extrude(rect(-1709., -266., -1687.2, -228.2), 0, 25.6, G, 'roofwhite'); b.parapet(rect(-1709., -266., -1687.2, -228.2), 25.6, 1.0, .4, G)
    b.extrude(rect(-1709., -228.2, -1703., -220.8), 0, 22.5, G, 'roofwhite'); b.extrude(rect(-1687.2, -267., -1676.4, -240.), 0, 6.8, G, 'roofwhite', Pat(3.6, 6.8, .3, 3.3, .2, 4.8, .3, 0, 2, 1, **{**gl, 'room': 3}), 1)
    wn = Pat(3.4, 4.3, .5, 2.9, 1., 3.4, .2, 0, 2, 1, **{**gl, 'lit': .3, 'room': 0})
    b.extrude(rect(-1687.2, -240., -1674.2, -229.), 0, 14.7, W, 'roofwhite', wn); b.extrude(rect(-1703., -229., -1675.6, -220.), 0, 12.9, G, 'roofwhite', wn); b.extrude(rect(-1708.4, -221., -1674.6, -197.2), 0, 13.0, G, 'roofwhite', wn); b.extrude(rect(-1700.8, -219., -1687.4, -195.8), 0, 18.0, W, 'roofwhite')
LANDMARKS = [
    dict(id='tower_111', name='111 South Main', at=(-1736.5, -290.), ground=1313.0, fn=t111, flood=(1., .85, .6), refs=[(-1765, -290, 1313.)], outline=rect(-1759, -309, -1714, -274)),
    dict(id='eccles_theater', name='Eccles Theater', at=(-1717., -238.), ground=1313.0, fn=eccles, flood=(1., .9, .72), refs=[(-1764, -245, 1312.65)], outline=[rect(-1757, -269, -1690, -223), rect(-1690, -265, -1678, -197), rect(-1706, -223, -1677, -198)])]
