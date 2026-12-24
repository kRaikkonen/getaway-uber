# Trolley Square, the northern halls: Pottery Barn, the hall on 500 South (Williams Sonoma) and West Elm; the shop row on 600 East
import kit
from shops import *
mat('tsplas', (.40, .405, .395), .85, 'plaster', 3., grime=.25)
def mission(top, base, a, step, sh0, sh1, reach, flat):
    """Half of a Mission gable: a round crown over a small stepped block, a curved shoulder, another step down to the level piece."""
    return bow(a, base, top, 5) + [(a, base), (a, base + .12), (step, base + .12), (step, sh0)] + [(step + (reach - step) * math.sin(k / 3 * math.pi / 2), sh1 + (sh0 - sh1) * math.cos(k / 3 * math.pi / 2)) for k in (1, 2, 3)] + [(reach, flat)]
def oculus(w, u, v, r, m='tsstone', ov=1.):
    """A round window in a pale ring with four keystones."""
    if w.s.lod: return
    n = 12; I = [(u + r * math.cos(k / n * 2 * math.pi), v + r * ov * math.sin(k / n * 2 * math.pi)) for k in range(n)]; O = [(u + r * 1.55 * math.cos(k / n * 2 * math.pi), v + r * (ov + .55) * math.sin(k / n * 2 * math.pi)) for k in range(n)]
    w.band(I, O, .1, m, closed=True); w.edge(O, 0, .1, m); w.poly(I, .03, 'dark', pat=like(Pat(1, 1, 0, 1, 0, 1, .05, 0, 1, 1, .04, BLK, room=0, mirror=.2), 9., 9.)); [w.box(u + a * r * 1.75 - .19, u + a * r * 1.75 + .19, v + c * r * (ov + .75) - .19, v + c * r * (ov + .75) + .19, 0, .15, m) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))]
def halls(b):
    b.m = 'tsbrick'; b.small = .8; b.floodf = lambda x, y, z, n: .35 * max(0., 1 - max(0., y - 19.5) / 8.); B, S, K = 'tsbrick', 'tsstone', 'tsblack'; low = 18.6; AW = shop(2.65, 4.85, 4, 6, lit=.8, depth=.08, fw=.05)
    # ---- Pottery Barn: three halls, z 717 to 760.3
    x0, x1, z0, z1 = -278.8, -210.9, 716.8, 760.3; R, V = [724.4, 738.2, 752.2], [731.6, 745.4]; half = mission(29.85, 28.3, 3.0, 3.6, 27.95, 27.3, 6.0, 26.7)
    for d, x in (('e', x1), ('w', x0)):
        w = b.side(x0, z0, x1, z1, d); U = (lambda z: z1 - z) if d == 'e' else (lambda z: z - z0); mid = sorted(U(z) for z in R); gy = 19.45; hs = [Hole(m + k * 4.65, gy - .1, 2.65, 4.85, 1, .4, AW, B, seg=8) for m in mid for k in (-1, 0, 1)]
        front(b, w, skyline(mid, half, 0, w.L, 26.7), low, hs, B, 25.9)
        ends = [0.] + [v for h in hs for v in (h.x - h.w / 2, h.x + h.w / 2)] + [w.L]
        for a, e in zip(ends[::2], ends[1::2]):
            if e - a > .3: w.box(a, e, 22.45, 22.72, 0, .13, S)
        for h in hs: archivolt(w, h, .27, .07, 'tsring'); archivolt(w, h, .55, .035, 'tsring')
        for m in mid:
            oculus(w, m, 27.55, .46)
            for q in (-6.95 if m == mid[0] else -99, -2.32, 2.32, 6.95): 
                if 0 < m + q < w.L: w.box(m + q - .32, m + q + .32, 24.55, 25.2, 0, .05, S)
        if d == 'e': curved(w, 'POTTERYBARN', mid[0], 6.6, lambda u: 25.55 + .25 * (1 - ((u - mid[0]) / 3.3) ** 2), .62, .05, .16, K, 'DejaVu Serif')
        for u in (.55, w.L - .55, mid[0] + 7., mid[1] + 7.): globe(w, u, 23.9, .05)
    n = 14
    for d in 'ns':                                                           # the long sides: tall black windows between brick piers under a stone band
        w = b.side(x0, z0, x1, z1, d); q = w.L / n; ok = d == 's'; hs = [Hole((k + .5) * q, 19.75, 2.9, 4.6, 0, .3, shop(2.9, 4.6, 2, 3, lit=.7), K) for k in range(n)] if ok else []   # north side: nobody has seen it
        w.holes(0, w.L, low, 26.7, hs, B); w.box(0, w.L, 26.4, 26.75, 0, .14, S, always=False); w.quad([(0, 26.7, 0), (w.L, 26.7, 0), (w.L, 26.7, -.4), (0, 26.7, -.4)], (0, 1, 0), S); w.quad([(0, 25.9, -.4), (w.L, 25.9, -.4), (w.L, 26.7, -.4), (0, 26.7, -.4)], w.N(0, 0, -1), B)
        if not b.lod: [w.box((k + .5) * q - .5, (k + .5) * q + .5, 26.7, 26.95, -.4, .12, S) for k in range(0, n, 2)]
        for k in range(n + 1): u = k * q; w.box(max(0, u - .42), min(w.L, u + .42), low, 24.5, 0, .2, B)
        if ok:
            w.box(0, w.L, 24.75, 25.15, 0, .12, S); [w.box((k + .5) * q - 1.75, (k + .5) * q + 1.75, 24.38, 24.75, 0, .08, S) for k in range(n)]
            if not b.lod: w.text('POTTERYBARN', w.L - 6.4, 25.5, .55, .02, .14, K, 'DejaVu Serif')
            for k in (3, 6, 9, 12): globe(w, k * q, 23.3, .2)
    strip(b, x0 + .4, x1 - .4, [(z0 + .4, 26.)] + saw(z0 + .8, z1 - .8, R, V, 29.05, 26.05) + [(z1 - .4, 26.)])
    for x, z, a, d, h in ((-270.5, 732.6, 8., 3.2, 2.4), (-269.5, 746., 8.5, 3.4, 2.4), (-250., 727., 2., 1.6, 2.2), (-236.5, 728., 1.8, 1.6, 1.8), (-252., 750.4, 2.4, 1.6, 1.6), (-233., 734.6, 1.8, 1.4, 1.6)): b.box(x, 26.05, z, a, h, d, 'machine')
    # ---- the hall on 500 South: two gables
    x0, x1, z0, z1 = -282.8, -221.3, 657.3, 694.6; R, V = [667., 685.], [676.]; half = mission(31.15, 29.35, 2.9, 3.5, 28.75, 27.3, 7.2, 26.6)
    for d, x in (('e', x1), ('w', x0)):
        w = b.side(x0, z0, x1, z1, d); U = (lambda z: z1 - z) if d == 'e' else (lambda z: z - z0); mid = sorted(U(z) for z in R); hs = [Hole(m + k * 5.2, 19.7, 3.1, 4.4, 1, .4, AW, B, seg=8) for m in mid for k in (-1, 0, 1)] if d == 'e' else []
        if d == 'e': hs += [Hole(m + k * 1.9, 25.6, .62, 1.75, 0, .2, Pat(.62, 1.75, .04, .58, .04, 1.71, .05, 0, 1, 2, .05, BLK, mirror=.15), K) for m in mid for k in (-1, 0, 1)]
        front(b, w, skyline(mid, half, 0, w.L, 26.6), low, hs, B, 25.6)
        for m in mid:
            if d == 'e':
                oculus(w, m, 28.75, .42, ov=1.35)
                for q in (-2.6, 2.6, 7.6): w.box(m + q - .33, m + q + .33, 24.75, 25.35, 0, .05, S)
                [w.box(m + k * 1.9 - .5, m + k * 1.9 + .5, 25.42, 25.6, 0, .1, S) for k in (-1, 0, 1)]
        if d == 'e':
            for h in hs[:6]: archivolt(w, h, .45, .05, 'tsring'); awning(b, w, h.x, h.y + h.h - 1.55, 1.85)
            for u in (.6, w.L - .6): globe(w, u, 24., .05)
            [w.box(a, e, 22.3, 22.6, 0, .14, S) for a, e in ((0, mid[0] - 6.8), (mid[0] + 6.8, mid[1] - 6.8), (mid[1] + 6.8, w.L)) if e - a > .2]
    for d in 'ns':
        w = b.side(x0, z0, x1, z1, d); L = w.L; gy = 19.95 if d == 'n' else 19.45; hs = []
        if d == 'n': n = 10; q = L / n; hs = [Hole((k + .5) * q, gy + .1, 4.1, 4.5, 1, .4, shop(4.1, 4.5, 4, 3, lit=.7), B, seg=9) for k in range(n)]
        else: hs = [Hole(3.6 + k * 5.7, gy - .1, 4.0, 4.7, 1, .4, shop(4., 4.7, 6, 5, lit=.8, fw=.05), B, seg=9) for k in range(3)] + [Hole(20.4 + k * 4.9, gy - .1, 3.6, 4.55, 0, .3, shop(3.6, 4.55, 4, 4, lit=.75), K) for k in range(8)]
        w.holes(0, L, low, 26.55, hs, B); w.box(0, L, 26.25, 26.6, 0, .14, S); w.quad([(0, 26.55, 0), (L, 26.55, 0), (L, 26.55, -.4), (0, 26.55, -.4)], (0, 1, 0), S); w.quad([(0, 25.6, -.4), (L, 25.6, -.4), (L, 26.55, -.4), (0, 26.55, -.4)], w.N(0, 0, -1), B)
        if d == 'n':
            for h in hs: archivolt(w, h, .5, .06, 'tsring'); awning(b, w, h.x, h.y + h.h - 2.05, 2.25)
            for k in range(n + 1): u = k * q; w.box(max(0, u - q / 2 + 2.05), min(L, u + q / 2 - 2.05), 22.2, 22.5, 0, .14, S); w.box(max(0, u - .4), min(L, u + .4), 24.75, 25.15, 0, .05, S) if 0 < k < n else None
        else:
            for h in hs[:3]: archivolt(w, h, .3, .07, 'tsring'); archivolt(w, h, .6, .035, 'tsring')
            for u in (.85, 6.45, 12.15, 17.35): w.box(u - .85, u + .85, 22.0, 22.3, 0, .16, S); w.box(u - .85, u + .85, low, 20.6, 0, .2, S)
            for u in (6.45, 12.15): w.box(u - .42, u + .42, 24.3, 25.35, 0, .05, S)
            for h in hs[3:]: w.box(h.x - 2.1, h.x + 2.1, 23.95, 24.35, 0, .1, S); w.slope(h.x - 1.9, h.x + 1.9, 21.7, 22.35, .02, 1.05, 'tsnavy') if not b.lod else None
            for k in range(9): w.box(17.95 + k * 4.9 - .4, 17.95 + k * 4.9 + .4, low, 25.6, 0, .16, B)
            if not b.lod: w.text('WILLIAMS SONOMA', 11.4, 25.5, .55, .02, .14, K, 'DejaVu Serif')
            for k in (2, 5, 8): globe(w, 17.95 + k * 4.9, 23.2, .16)
    strip(b, x0 + .4, x1 - .4, [(z0 + .4, 25.9)] + saw(z0 + .8, z1 - .8, R, V, 30.15, 26.0) + [(z1 - .4, 25.9)]); strip(b, -267.7, -266.9, [(z, y + .48) for z, y in saw(z0 + .8, z1 - .8, R, V, 30.15, 26.0)], 0.)
    for x, n in ((-267.7, -1), (-266.9, 1)): q = saw(z0 + .8, z1 - .8, R, V, 30.15, 26.0); [b.quad([(x, a[1], a[0]), (x, c[1], c[0]), (x, c[1] + .48, c[0]), (x, a[1] + .48, a[0])], (n, 0, 0), 'tsroof') for a, c in zip(q, q[1:])]
    for x, z, a, d, h in ((-240., 672.5, 5., 3., 3.), (-229.5, 671.5, 4., 3., 3.3), (-255., 679.5, 1.6, 1.4, 2.), (-249., 679., 1.6, 1.4, 1.9)): b.box(x, 26., z, a, h, d, 'machine')
    # ---- the dark glazed link and West Elm: brick below, charcoal metal above, a two storey grid of glass over the door
    A = rect(-287.2, 658.6, x0, 693.6); C = 'tschar'
    for d in 'ns': w = b.side(-287.2, 658.6, x0, 693.6, d); w.holes(0, w.L, low, 24.9, [Hole(w.L / 2 - .1, 19.3, 3.7, 4.4, 0, .2, shop(3.7, 4.4, 3, 2, lit=1.), K)] if d == 's' else [], 'tsink')
    b.top(A, 24.6, 'roofdark'); x0, x1 = -310.6, -287.2; Q = rect(x0, z0, x1, z1); D = 'tsbrick2'; b.top(Q, 25.6, 'roofwhite'); b.parapet(Q, 25.6, .55, .3, C)
    for d in 'nsew':
        w = b.side(x0, z0, x1, z1, d); L = w.L; m = 16.2; hs = []; W5 = shop(9.6, 3.3, 9, 4, lit=.8, mirror=.3, fw=.06)
        if d == 's': hs = [Hole(m, 19.3, 9.6, 2.7, 0, .3, shop(9.6, 2.7, 6, 1, lit=1.), K), Hole(m, 22.35, 9.6, 3.3, 0, .3, W5, K), Hole(2.4, 20.0, 4.0, 4.0, 0, .2, shop(4., 4., 4, 3, lit=.8), K)]
        if d == 'w': hs = [Hole((k + .5) * L / 6, 19.6, 5.0, 4.6, 0, .25, shop(5., 4.6, 5, 3, lit=.8), K) for k in range(6)]
        if d == 'n': hs = [Hole((k + .5) * L / 4, 20.6, 1.9, 3.6, 0, .25, shop(1.9, 3.6, 2, 3, lit=.5), K) for k in range(4)]
        w.holes(0, L, low, 26.15, hs, D)
        for a, e in (((0, m - 4.8), (m + 4.8, L)) if d == 's' else ((0, L),)): w.box(a, e, 23.75 if d == 's' else 24.7, 26.16, 0, .05, C, always=True)
        if d == 's': w.box(m - 4.8, m + 4.8, 25.66, 26.16, 0, .05, C, always=True)
        if d == 'w': [w.box(max(0, k * L / 6 - .5), min(L, k * L / 6 + .5), low, 24.7, 0, .14, D) for k in range(7)]; w.box(0, L, low, 19.5, 0, .18, 'tsgrey'); rail(b, [(x0 - 1.7, 18.5, z0 + 1.), (x0 - 1.7, 18.5, z1)], 1.0, .7) if not b.lod else None; [globe(w, k * L / 6, 23.4, .14) for k in (1, 3, 5)]
        if d == 's':
            w.box(m - 5.1, m + 5.1, 22.05, 22.35, 0, 1.6, K, always=True)
            if not b.lod: w.text('west elm', m, 22.37, 1.0, 1.2, 1.32, 'tscream'); w.box(m - 9.6, m - 5.3, low, 20.2, .9, 1.7, K)
    b.box(-293., 25.6, 671., 2., .5, 2., 'machine')
def awning(b, w, u, y, r):
    """A black half-round awning over an arch."""
    if b.lod: return
    n = 5; P = [(r * math.cos(k / n * math.pi), r * math.sin(k / n * math.pi)) for k in range(n + 1)]
    for (a, c), (d, e) in zip(P, P[1:]): w.quad([(u + a, y, 1.05), (u + d, y, 1.05), (u + d, y + e * 1.0, .1), (u + a, y + c * 1.0, .1)], w.N((a + d) / 2 * .4, .8, 1.), 'tsawn')
    w.box(u - r, u + r, y - .28, y, .98, 1.06, 'tsawn')
def row(b):
    b.m = 'tspale'; b.small = .8; b.floodf = lambda x, y, z, n: .3 * max(0., 1 - max(0., y - 19.) / 7.); W, B, S, K = 'tspale', 'tsbrick2', 'tsgrey', 'tsblack'; low = 14.6; gw = lambda z: 17.4 - (z - 716) * .0147
    # the long shop row: pale piers and black glass towards the lane; its street side has not been seen
    x0, x1, z0, z1 = -310.4, -290.4, 716.6, 784.7; Q = rect(x0, z0, x1, z1); b.top(Q, 25.6, 'roofwhite'); b.parapet(Q, 25.6, .6, .3, W); G = shop(4.4, 5.3, 4, 2, lit=.85, mirror=.2, glass=(.44, .54, .56))
    for d, x in (('e', x1), ('w', x0), ('n', 0), ('s', 0)):
        w = b.side(x0, z0, x1, z1, d); L = w.L
        if d == 'w': w.face(0, L, low, 26.2, 0, W); w.box(0, L, low, 19.3, 0, .12, S); continue
        if d == 'e':                                                         # from the south: two bays of brick, two of grey piers under a brick attic
            w.holes(0, L, low, 26.2, [Hole(5.27 * (k + .5), 19.3, 3.9, 4.6 if k < 2 else 4.1, 0, .25, shop(3.9, 4.6, 5, 4, lit=.8) if k < 2 else G, K) for k in range(4)], B); w.box(10.5, 21.1, 23.4, 23.9, 0, .08, W, always=True)
            for u, m in ((0, B), (5.27, B), (10.54, W), (15.8, W), (21.1, W)): w.box(max(0, u - .66), u + .66, low, 23.4 if m == W else 25.7, 0, .1, m, always=m == W); w.box(max(0, u - .7), u + .7, low, 20., 0, .14, S)
            w.box(0, 21.1, 25.95, 26.22, 0, .1, S); globe(w, 5.27, 23.); continue
        H = 6; line = [(L * k / H, 26.45 + .95 * (1 - (2 * k / H - 1) ** 2)) for k in range(H + 1)]; q = L / 4; hs = [Hole((k + .5) * q, 19.3, 3.5, 4.6, 0, .25, shop(3.5, 4.6, 4, 4, lit=.7), K) for k in range(4)] if d == 's' else []   # the north end: nobody has seen it
        front(b, w, line, low, hs, W if d == 'n' else B, 25.6, .25, .08, .3, S)
        if d == 's': [w.box(max(0, k * q - .4), min(L, k * q + .4), low, 25.6, 0, .14, B) for k in range(5)]; [w.box(max(0, k * q - .45), min(L, k * q + .45), low, 20., 0, .2, S) for k in range(5)]; [globe(w, k * q, 23., .14) for k in (1, 3)]
    x2 = -287.0; w = b.side(x1, 719., x2, 763.6, 'e'); n = 8; q = w.L / n; w.holes(0, w.L, low, 25.0, [Hole((k + .5) * q, 19.3, q - 1.0, 5.1, 0, .25, G, K) for k in range(n)], W); b.top(rect(x1, 719., x2, 763.6), 24.95, S); w.box(0, w.L, 24.7, 25.05, 0, .12, 'tschar')
    for k in range(1, n): globe(w, k * q, 22.9)
    for d in 'ns': w = b.side(x1, 719., x2, 763.6, d); w.holes(0, x2 - x1, low, 25.0, [Hole(1.5, 19.2, 1.1, 2.3, 0, .08, None, K, back=K)] if d == 's' else [], W)
    for x, z, a, d in ((-303.5, 725.6, 1.8, 1.6), (-300., 725.4, 2., 1.8), (-302., 734., 3.6, 1.6), (-302., 741., 3.2, 3.), (-293.5, 752.5, 2., 2.), (-302., 758., 2.6, 1.6), (-302.5, 770., 4., 1.8), (-300., 775., 4., 2.6)): b.box(x, 25.6, z, a, 1.45, d, 'machine')
    # the glass pavilion
    P = rect(-297.6, 788., -291., 796.8); b.extrude(P, low, 19.5, S, None); b.extrude(P, 19.5, 23.5, K, None, shop(2.2, 4., 1, 2, lit=1.), 1); R = grow(P, .35); b.extrude(R, 23.5, 24.0, 'tschar', 'roofdark'); b.top(R, 23.5, 'tschar', down=True)
    # Alliance Theater: two brick blocks, between them the entrance under a plaster band, before the southern one a plastered front with the second entrance
    T = 'tsplas'; low2 = 19.25; blue = (.36, .47, .55)
    def plate(w, u, v, o):
        w.box(u - .95, u + .95, v, v + .85, o, o + .08, K)
        if not b.lod: w.text('ALLIANCE', u, v + .45, .28, o + .08, o + .11, 'tscream'); w.text('THEATER', u, v + .12, .24, o + .08, o + .11, 'tscream')
    A = rect(-308.2, 802., -290.9, 814.4); b.top(A, 26.75, 'roofwhite'); b.parapet(A, 26.75, .4, .3, S)
    for f in 'nesw':
        w = b.side(-308.2, 802., -290.9, 814.4, f); L = w.L; us = [5.9, 8.45, 11.] if f == 'e' else [2., 5.] if f == 'n' else []; w.holes(0, L, low, 27.15, [Hole(u, 20.05, 1.75, 3.5, 0, .3, shop(1.75, 3.5, 1, 2, lit=.6, glass=blue), K) for u in us], B); w.box(0, L, 26.8, 27.17, 0, .1, S); w.box(0, L, low, 20.0, 0, .12, S)
        for u in us: w.box(u - .95, u + .95, 23.6, 24.05, 0, .06, S)
        for u in [us[0] - 1.27] + [u + 1.27 for u in us] if us else []: w.box(u - .3, min(L, u + .3), low, 26.2, 0, .3, B); w.box(u - .36, min(L, u + .36), low, 20.15, 0, .36, S)
    x0, z0, x1, z1 = -310.4, 817.4, -290.4, 840.2; A = rect(x0, z0, x1, z1); b.top(A, 25.6, 'roofwhite'); b.parapet(A, 25.6, .5, .3, S)
    for f in 'nesw':
        w = b.side(x0, z0, x1, z1, f); L = w.L; w.holes(0, L, low, 26.1, [Hole(L - 3.1, low2, 2.1, 3.95, 0, .25, shop(2.1, 3.95, 2, 2, lit=.9), K)] if f == 'e' else [], B); w.box(0, L, 25.85, 26.12, 0, .1, S)
        if f == 'e': w.box(L - 4.2, L, 23.2, 24.1, 0, .14, T, always=True); w.box(L - 2.05, L, low, 19.7, 0, .12, S); globe(w, L - 1., 22.6)
        else: w.box(0, L, low, 20.0, 0, .12, S)
    X0, Z0, X1, Z1 = -290.4, 821.6, -286.9, 840.2; w = b.side(X0, Z0, X1, Z1, 'e'); L = w.L; q = L / 4; w.holes(0, L, low, 25.05, [Hole((k + .5) * q, low2, 3.4, 4.3, 0, .3, shop(3.4, 4.3, 3, 2, lit=.9, glass=blue), K) for k in range(4)], T); plate(w, 3.5 * q, 22.15, -.3); globe(w, 3 * q, 23.); globe(w, L - .35, 23.); b.top(rect(X0, Z0, X1, Z1), 24.9, S); w.box(0, L, 24.85, 25.08, 0, .1, S)
    w = b.side(X0, Z0, X1, Z1, 'n'); w.holes(0, 3.5, low, 25.05, [Hole(2.05, low2, 2.5, 4.3, 0, .3, shop(2.5, 4.3, 2, 2, lit=.9, glass=blue), K)], T); b.side(X0, Z0, X1, Z1, 's').face(0, 3.5, low, 25.05, 0, T)
    b.top(rect(-307.2, 814.4, -291.4, 817.4), 24.0, 'roofdark'); w = b.side(-307.2, 814.4, -291.4, 817.4, 'e'); w.holes(0, w.L, low, 24.15, [Hole(w.L / 2, low2, 2.9, 3.85, 0, .25, shop(2.9, 3.85, 3, 2, lit=1.), K)], T); plate(w, w.L / 2, 21.75, -.25); b.side(-307.2, 814.4, -291.4, 817.4, 'w').face(0, 3., low, 24.15, 0, T)
    A = rect(-297.8, 840.2, -288.6, 849.6); b.extrude(A, low, 21.5, T, 'tsgrey'); b.extrude(rect(-297.8, 849.6, -291.2, 855.4), low, 21.5, T, 'tsgrey')
    for x, z, a, d, h in ((-296.5, 809., 3.6, 2.4, 1.7), (-295.5, 826., 4.4, 2.4, 1.5), (-304., 833., 2.8, 2., 1.2)): b.box(x, 26.75 if z < 815 else 25.6, z, a, h, d, 'machine')
mat('mkbrick', (.185, .088, .070), .88, 'brick', 1.2, grime=.25, alt=(.14, .064, .051), var=.25); mat('mkgrey', (.31, .335, .325), .7, 'concrete', 3., grime=.2); mat('mkseam', (.30, .32, .325), .45, 'metal', 1.6, grime=.15); mat('mkgreen', (.03, .75, .11), .5, 'none', 9.); mat('mktrim', (.52, .48, .39), .85, 'concrete', 2.6, grime=.25); kit.GLOW |= {'mkgreen'}
mat('carcream', lin('#d9d2c0'), .6, 'none', 3., grime=.3); mat('carslat', lin('#2c3a50'), .4, 'none', 3.); mat('carroof', lin('#46515f'), .5, 'none', 3., grime=.3); mat('carblack', (.022, .022, .026), .5, 'none', 3.); mat('gravel', (.24, .232, .22), .95, 'asphalt', 1.6, grime=.2); mat('rust', (.055, .032, .026), .8, 'none', 3.); mat('carwood', (.045, .032, .028), .6, 'none', 3.)
def tram(b):
    """Tram car 801 of the Utah Light and Traction Company on its piece of rail between the barns and the market, front to the east.
    Place, length and heights from the lidar, looks from KdmJR_MbSto 800 to 840 s (south side, front; the north side is taken to be like the south one, the west end is seen in part)."""
    C, R, K = 'carcream', 'carroof', 'carblack'; x0, x1, z0, z1, zc = -197.0, -187.2, 758.05, 760.35, 759.2; L = x1 - x0; n = 11; q = L / n
    prof = [(1.36, 23.40), (1.12, 23.54), (.68, 23.64)]
    for d in 'ns':
        w = b.side(x0, z0, x1, z1, d); s = 1 if d == 's' else -1
        if b.lod: w.face(0, L, 21.05, 22.12, 0, C); w.face(0, L, 22.12, 23.40, 0, K)
        else:
            w.holes(0, L, 22.12, 23.42, [Hole((k + .5) * q, 22.2, q - .14, 1.02, 2, .05, shop(q - .14, 1.02, 1, 1, lit=.75, mirror=.22, fw=.05), K, seg=4) for k in range(n)], C)
            w.face(0, L, 21.55, 22.12, 0, C); w.box(0, L, 21.05, 21.57, 0, .035, C); w.box(0, L, 22.1, 22.17, 0, .05, R)
            X = (lambda u: u) if d == 's' else (lambda u: L - u)
            for t, u, h in (('TROLLEY SQUARE', 1.45, .13), ('801', 4.7, .2), ('U.L.&T.CO.', 7.9, .2)): w.text(t, X(u), 21.75, h, .0, .012, K, 'DejaVu Serif')
            for u in (1.9, 8.1):                                             # the trucks
                w.box(u - 1.15, u + 1.15, 20.78, 21.0, -.3, -.12, K); [w.disc(u + o, 20.86, .4, -.4, -.3, K, 8) for o in (-.75, .75)]
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]): l = math.hypot(r1 - r0, y1 - y0); b.quad([(x0, y0, zc + s * r0), (x1, y0, zc + s * r0), (x1, y1, zc + s * r1), (x0, y1, zc + s * r1)], (0, (r0 - r1) / l, s * (y1 - y0) / l), R)
        b.quad([(x0, 23.32, zc + s * 1.36), (x1, 23.32, zc + s * 1.36), (x1, 23.40, zc + s * 1.36), (x0, 23.40, zc + s * 1.36)], (0, 0, s), C)
    b.box((x0 + x1) / 2, 20.7, zc, L - .6, .36, 1.5, K)
    for x, a, e, k in ((x1, -math.pi / 2, math.pi / 2, 1.08), (x0, math.pi / 2, 1.5 * math.pi, .5)): b.lathe(x, zc, [(1.36, 23.32), (1.36, 23.40), (1.12, 23.54), (.68, 23.64), (0., 23.68)], R, 10, a, e, sx=k)
    A = rect(x0 + 1.2, zc - .66, x1 - .2, zc + .66); b.extrude(A, 23.6, 23.94, K, None); b.top(grow(A, .1), 24.02, 'roofdark')          # the raised middle of the roof with its small lights
    for w in b.walls(grow(A, .1)): w.face(0, w.L, 23.92, 24.02, 0, C)
    w = b.side(x0, z0, x1, z1, 'e'); w.face(0, w.L, 21.2, 23.42, 0, 'carwood', Pat(w.L / 3, 2.22, .1, w.L / 3 - .1, .95, 2.0, .05, 2, 1, 1, .04, BLK, room=3, lit=.9, mirror=.15), 3, 1); w = b.side(x0, z0, x1, z1, 'w'); w.face(0, w.L, 21.05, 23.42, 0, C, Pat(w.L / 3, 2.37, .1, w.L / 3 - .1, 1.15, 2.1, .05, 2, 1, 1, .04, BLK, room=3, lit=.6, mirror=.2), 3, 1)
    # the open front platform: floor, board, curved rails, the fender of slats
    b.box(-186.55, 21.05, zc, 1.3, .17, 2.2, K); w = b.wall((-185.88, zc - 1.2), (-185.88, zc + 1.2)); w.box(0, 2.4, 21.12, 21.95, -.05, .02, C, always=True)
    if not b.lod:
        w.text('TROLLEY SQUARE', 1.2, 21.70, .15, .02, .03, K, 'DejaVu Serif'); w.text('O', 1.2, 21.46, .15, .02, .03, K, 'DejaVu Serif'); w.text('801', 1.2, 21.21, .15, .02, .03, K, 'DejaVu Serif')
        for y, r in ((22.05, 1.15), (22.2, 1.2), (22.35, 1.25), (22.5, 1.3), (22.65, 1.35)): P = [(-187.1, y, zc - r), (-186.2, y, zc - r), (-185.9, y, zc - r + .28), (-185.9, y, zc + r - .28), (-186.2, y, zc + r), (-187.1, y, zc + r)]; [b.bar(p, e, .016, K, 3) for p, e in zip(P, P[1:])]
        for z in (-1.2, 1.2): b.bar((-185.98, 21.2, zc + z), (-185.98, 23.4, zc + z), .02, K, 4); b.bar((-187., 21.2, zc + z), (-187., 22.65, zc + z), .02, K, 4)
        for k in range(17):
            z = (k - 8) / 8; p, m, e = (-185.95, 21.02, zc + z * 1.0), (-185.72, 20.84, zc + z * 1.12), (-185.2 - .18 * z * z, 20.66, zc + z * 1.35)
            for a, c in ((p, m), (m, e)): b.quad([(a[0], a[1], a[2] - .035), (a[0], a[1], a[2] + .035), (c[0], c[1], c[2] + .035), (c[0], c[1], c[2] - .035)], (.5, .86, 0), 'carslat'); b.quad([(a[0], a[1] - .02, a[2] - .035), (a[0], a[1] - .02, a[2] + .035), (c[0], c[1] - .02, c[2] + .035), (c[0], c[1] - .02, c[2] - .035)], (-.5, -.86, 0), K)
        # black timber steps at both ends down to the south, the deck on the north side
        for xa, xb, m in ((-187.3, -186.2, 5), (-198.1, -197.05, 5)):
            for k in range(m): y = 21.2 - k * .17; z = 760.4 + k * .29; b.box((xa + xb) / 2, y - .14, z + .15, xb - xa, .14, .31, 'carwood', bottom=True)
            for x in (xa, xb): b.bar((x, 21.0, 760.35), (x, 20.35, 761.8), .06, K); b.bar((x, 22.15, 760.4), (x, 21.35, 761.85), .03, K); b.bar((x, 20.3, 761.8), (x, 21.38, 761.8), .035, K)
        b.box(-197.55, 21.05, 759.4, 1.1, .16, 1.9, 'carwood', bottom=True); rail(b, [(-197.05, 21.2, 758.45), (-198.1, 21.2, 758.45), (-198.1, 21.2, 760.4)], 1., .6)
        dx0, dx1, dz0 = -189.5, -185.9, 755.0; b.box((dx0 + dx1) / 2, 21.12, (dz0 + 757.85) / 2, dx1 - dx0, .26, 757.85 - dz0, K, 'carwood', bottom=True)
        for x in (dx0 + .1, dx1 - .1): [b.bar((x, 20.2, z), (x, 22.35, z), .08, K) for z in (dz0 + .1, 757.7)]
        P = [(dx0 + .1, 0, 757.7), (dx0 + .1, 0, dz0 + .1), (dx1 - .1, 0, dz0 + .1), (dx1 - .1, 0, 757.7)]
        for p, e in zip(P, P[1:]): b.bar((p[0], 22.35, p[2]), (e[0], 22.35, e[2]), .07, K); [b.bar((p[0], y, p[2]), (e[0], y, e[2]), .012, K, 3) for y in (21.6, 21.8, 22., 22.2)]
        G = rect(-199.4, 757.95, -184.3, 760.85); b.top(G, 20.32, 'gravel'); [w.face(0, w.L, 20.2, 20.32, 0, 'gravel') for w in b.walls(G)]; [b.box(-191.9, 20.32, zc + o, 14.8, .12, .07, 'rust') for o in (-.72, .72)]
class Seg(Arc):
    """An opening with a low arch."""
def market(b):
    b.m = 'mkbrick'; b.small = .8; b.floodf = lambda x, y, z, n: .3 * max(0., 1 - max(0., y - 21.) / 9.); B, G, K, S = 'mkbrick', 'mkgrey', 'tsblack', 'mktrim'; low = 19.; T = 33.4; R = 32.
    Q = [(-193.3, 658.3), (-137.3, 658.3), (-137.3, 750.6), (-192.8, 750.6), (-198.6, 741.), (-198.6, 676.5), (-193.3, 676.5)]; sq = lambda lit=.55: Pat(2.1, 2.3, .05, 2.05, .05, 2.25, .06, 0, 2, 2, .07, BLK, room=2, glass=(.45, .52, .5), mirror=.22, lit=lit, blinds=0.)
    tram(b)
    # car park on the roof: the deck, and the ramp that comes up on the west side
    rx0, rx1, rz0, rz1 = -197.4, -191.6, 709.5, 734.
    b.top([(rx0, rz1), (rx0, 741.6), (-192.9, 750.5), (-137.4, 750.5), (-137.4, rz1)], R, 'slab'); b.top([(-193.2, 658.4), (-193.2, 676.6), (-198.5, 676.6), (-198.5, rz0), (-137.4, rz0), (-137.4, 658.4)], R, 'slab'); b.top(rect(rx1, rz0, -137.4, rz1), R, 'slab'); b.top(rect(-198.5, rz0, rx0, rz1), R, 'slab')
    b.quad([(rx0, 28.8, rz0), (rx1, 28.8, rz0), (rx1, R, rz1), (rx0, R, rz1)], (0, .99, -.12), 'slab')
    b.quad([(rx0, 28.8, rz0), (rx1, 28.8, rz0), (rx1, R, rz0), (rx0, R, rz0)], (0, 0, 1), 'dark'); [b.tri([(x, 28.8, rz0), (x, R, rz0), (x, R, rz1)], (n, 0, 0), G) for x, n in ((rx0, 1), (rx1, -1))]
    if not b.lod: rail(b, [(rx1, R, rz1), (rx1, R, rz0), (rx0, R, rz0)], 1.05, 1.2)
    ring = b.walls(Q)
    def panels(w, us, hs, lo=low, rails=True, back=True):
        """A wall in panels: the parapet rises over each of them, railings stand in the gaps."""
        w.holes(0, w.L, lo, 32.45, hs, B, 0., G); w.box(0, w.L, 25.15, 25.5, 0, .08, G)
        for a, c in us:
            w.box(a, c, 32.45, T, -.35, .0, B, always=True); w.quad([(a, 32.0, -.35), (c, 32.0, -.35), (c, T, -.35), (a, T, -.35)], w.N(0, 0, -1), B); w.box(a - .05, c + .05, T - .28, T, .0, .1, G)
            for u in (a, c - .55): w.box(u, u + .55, lo, T - .28, 0, .16, B)
        w.quad([(0, 32.45, 0), (w.L, 32.45, 0), (w.L, 32.45, -.35), (0, 32.45, -.35)], (0, 1, 0), G); w.quad([(0, 32., -.35), (w.L, 32., -.35), (w.L, 32.45, -.35), (0, 32.45, -.35)], w.N(0, 0, -1), G)
        if rails and not b.lod:
            e = [0.] + [v for p in us for v in p] + [w.L]
            for a, c in zip(e[::2], e[1::2]):
                if c - a > .5: rail(b, [w.p(a, 32.45, -.15), w.p(c, 32.45, -.15)], .9, .3)
    up = lambda u, lit=.55: Hole(u, 28.4, 2.1, 2.3, 0, .18, sq(lit), K, trim=(.3, .06))
    for w in ring:
        n = (round(w.n[0]), round(w.n[1])); L = w.L; m = (w.p(L / 2, 0)[0], w.p(L / 2, 0)[2])
        if n == (0, -1) and L > 40:                                          # 500 South
            q = L / 6; hs = [up((k + .5) * q + s * 1.95) for k in range(6) for s in (-1, 1)] + [Hole(5.5 * q, 22.5, 5.7, 2.5, 0, .25, shop(5.7, 2.5, 5, 1, lit=.8), K, trim=(.25, .05))] + [Hole((k + .5) * q, 21.7, 6., 3.2, 0, .25, shop(6., 3.2, 5, 2, lit=.8, glass=(.34, .50, .44)), K) for k in (0, 1)]
            panels(w, [(k * q + .55, (k + 1) * q - .55) for k in range(6)], hs); [globe(w, k * q, 24.3) for k in range(1, 6)]; w.box(13., L, low, 21.4, 0, .1, G)
            w.box(3.5 * q - 1.75, 3.5 * q + 1.75, 24.35, 25.0, .1, .2, 'mktrim', always=True)       # the sign as the user's own photograph shows it: two green lines, MARKET on a white bar
            if not b.lod: w.text('WHOLE', 3.5 * q, 26.75, 1.15, .1, .26, 'mkgreen', 'DejaVu Sans', 'bold'); w.text('FOODS', 3.5 * q, 25.35, 1.15, .1, .26, 'mkgreen', 'DejaVu Sans', 'bold'); w.text('MARKET', 3.5 * q, 24.48, .4, .2, .23, 'mkgreen', 'DejaVu Sans', 'bold')
        elif n == (-1, 0) and L < 20:                                        # the north-west corner: two roller doors
            panels(w, [(.4, 8.6), (9.7, L - .3)], [Hole(u, 20.1, 5.2, 4.3, 0, .4, None, K, back='mkseam') for u in (L - 4.4, L - 10.6)] + [up(4.5), up(13.)])
        elif n == (-1, 0):                                                   # the lane beside the northern hall
            q = L / 7; panels(w, [(k * q + .55, (k + 1) * q - .55) for k in range(7)], [up((k + .5) * q + s * 1.95) for k in range(7) for s in (-1, 1)]); [globe(w, k * q, 24.) for k in (2, 4, 6)]
        elif n == (0, 1):
            q = L / 6; panels(w, [(k * q + .55, (k + 1) * q - .55) for k in range(6)], [up((k + .5) * q + s * 1.95) for k in range(6) for s in (-1, 1)])
        elif n == (1, 0):                                                    # east side: its lower part stands behind the entrance and the brick blocks
            z = lambda z: 750.6 - z; us = [(z(750.3), z(741.4)), (z(740.4), z(732.)), (z(680.5), z(670.)), (z(669.), z(658.8))]
            panels(w, us, [up(z(c)) for c in (747.9, 743.9, 738.3, 734.3)] + [Hole(z(745.9), 20.9, 7.4, 4.6, 0, .3, shop(7.4, 4.6, 5, 2, lit=.9), K), Hole(z(736.2), 20.9, 7., 4.6, 0, .3, shop(7., 4.6, 5, 2, lit=.9), K)] + [Hole(z(c), 21.9, 1.3, 9., 0, .25, shop(1.3, 9., 1, 6, lit=.6), K) for c in (662., 666., 672.5, 677.)])
            for c in (745.9, 736.2):                                         # the two big black awnings
                u = z(c); w.slope(u - 4.1, u + 4.1, 24.0, 27.6, .05, 1.3, 'tsawn'); w.box(u - 4.1, u + 4.1, 23.65, 24.0, 1.22, 1.3, 'tsawn', always=True)
            [globe(w, z(c), 23.6) for c in (750.1, 741., 731.7)]
        else: panels(w, [(.4, L - .4)], [up(L / 2)])
    # stair towers on the roof
    for x0, z0, x1, z1, y in ((-194., 677., -190.5, 683.5, 34.6), (-191.5, 746., -185., 749., 36.2), (-191.5, 749., -185., 752., 34.7)): A = rect(x0, z0, x1, z1); b.extrude(A, R - 2.5, y, B, 'roofwhite'); b.parapet(A, y, .05, .25, G)
    # the brick blocks north of the entrance
    def block(x0, z0, x1, z1, y, hs=(), band=True):
        for d in 'nes':
            w = b.side(x0, z0, x1, z1, d); w.holes(0, w.L, low, y, list(hs) if d == 'e' else [], B, 0., G); w.box(0, w.L, y - .3, y, 0, .1, G)
            if band: w.box(0, w.L, 27.7, 28., 0, .08, S)
        b.top(rect(x0, z0, x1, z1), y, 'roofwhite')
    block(-138.2, 681., -134.5, 687., 34.6, [up(3.)]); block(-138.2, 687., -134.8, 694.7, 33.4, [up(2.2), up(5.6)]); y0, y1 = 694.7, 714.3; w = b.side(-138.2, y0, -133.5, y1, 'e'); q = w.L / 2
    arch = [Seg((k + .5) * q, 21.2, 7.0, 5.2, 1.5, depth=.4, pane=shop(7., 5.2, 6, 4, lit=.9), mat=B, seg=9) for k in (0, 1)]; block(-138.2, y0, -133.5, y1, 34.8, arch + [up(3.7), up(9.8), up(15.9)])
    for h in arch: archivolt(w, h, .55, .14, S)
    [w.box(a, e, 24.7, 25.1, 0, .12, S) for a, e in ((0, .85), (8.95, 10.65), (18.75, w.L))]
    A = rect(-141.5, 703.5, -134.3, 714.); b.extrude(A, 32., 36.0, 'dark', 'roofwhite', shop(1.9, 3.8, 1, 2, lit=.7, room=2), 1); b.box(-137.9, 36.0, 708.75, 7.8, .3, 11.1, G, bottom=True)
    A = rect(-137.4, 659.5, -126., 667.5)                                    # the low roof that falls eastward at the corner of 500 South, over a retaining wall
    b.quad([(-137.4, 24.9, 659.5), (-126., 23.3, 659.5), (-126., 23.3, 667.5), (-137.4, 24.9, 667.5)], (.14, .99, 0), 'slab'); b.quad([(-126., low, 659.5), (-126., low, 667.5), (-126., 23.3, 667.5), (-126., 23.3, 659.5)], (1, 0, 0), G)
    for z, n in ((659.5, -1), (667.5, 1)): b.quad([(-137.4, low, z), (-126., low, z), (-126., 23.3, z), (-137.4, 24.9, z)], (0, 0, n), G)
    # the entrance: a black glass wall between grey piers under a barrel of standing-seam metal in two tiers
    c, x0, x1 = 722.6, -137.4, -130.9; n = 12 if not b.lod else 6; w = b.side(x0, 714.4, x1, 730.8, 'e'); L = w.L; u0 = L / 2; F = Pat(1.17, 1.3, .03, 1.14, .03, 1.27, .06, 0, 1, 1, .05, BLK, room=2, glass=(.42, .50, .48), mirror=.2, lit=1., cool=.1, blinds=0.)
    big = [(u0 + 8.2 * math.cos(k / n * math.pi), 25.5 + 5.2 * math.sin(k / n * math.pi)) for k in range(n + 1)]; top = [(u0 + 4.1 * math.cos(k / n * math.pi), 29.9 + 3.0 * math.sin(k / n * math.pi)) for k in range(n + 1)]
    w.poly([(0, low), (L, low)] + big, 0, K, pat=F, uv0=(0, 20.8)); w.poly([(u0 - 4.1, 29.9), (u0 + 4.1, 29.9)] + top[1:-1], .02, K, pat=F, uv0=(0, 20.8))
    def lid(line, a, e, m):
        for (p, y), (q, v) in zip(line, line[1:]):
            l = math.hypot(q - p, v - y); w.quad([(p, y, a), (q, v, a), (q, v, e), (p, y, e)], w.N((v - y) / l, -(q - p) / l, 0), m, None, [(0, p), (0, q), (e - a, q), (e - a, p)])
    for line, e, t in ((big, .55, .3), (top, .75, .3)):
        lid(line, -6.5, e, 'mkseam'); a = [(u0 + (u - u0) * (1 - t / (8.2 if line is big else 4.1)), v - t * (.9 if v > 26 else 0)) for u, v in line]; w.band(a, line, e, 'mkseam'); w.edge(a, 0, e, K, True, .7, closed=False) if not b.lod else None
        if not b.lod:                                                        # the standing seams
            for o in range(9): x = e - .1 - o * .8; [b.bar(w.p(p[0], p[1] + .03, x), w.p(q[0], q[1] + .03, x), .035, 'mkseam', 3) for p, q in zip(line, line[1:])]
    for x2, e in ((0, -1), (L, 1)): w.quad([(x2, low, .55), (x2, low, -6.5), (x2, 25.5, -6.5), (x2, 25.5, .55)], w.N(e, 0, 0), 'tsplas')
    for u in (.45, u0 - 4.1, u0 + 4.1, L - .45): w.box(max(0, u - .45), min(L, u + .45), low, 25.0, 0, .55, 'tsplas', always=True)
    w.box(0, L, 24.95, 25.3, 0, .9, K, always=True); w.box(u0 - 3.4, u0 + 3.4, 25.5, 26.15, .05, .35, 'tsplas', always=True)
    if not b.lod: w.text('WHOLE FOODS', u0, 26.45, .95, .15, .35, 'mkgreen', 'DejaVu Sans', 'bold'); w.text('MARKET', u0, 25.6, .45, .35, .42, K, 'DejaVu Sans', 'bold')
    # the steel and glass pavilion on the lane
    A = rect(-179., 750.6, -150.3, 755.6); w = b.side(-179., 750.6, -150.3, 755.6, 's'); F = shop(2.4, 5., 2, 3, lit=.95, glass=(.42, .55, .50))
    for d in 'esw': v = b.side(-179., 750.6, -150.3, 755.6, d); v.face(0, v.L, low, 20.4, 0, G); v.face(0, v.L, 20.4, 25.5, 0, K, F); v.box(0, v.L, 25.5, 26.1, 0, .15, G, always=True)
    b.top(A, 26., 'roofdark')
    if not b.lod:
        w.box(1., w.L - 1., 23.7, 23.85, 0, 1.9, K); [w.box(1. + k * 2.05, 1.12 + k * 2.05, 23.85, 24.05, 0, 2.3, K) for k in range(14)]
        for u in (6., 14.3, 22.6): p = w.p(u, 22.9, 1.7); b.bar((p[0], 23.2, p[2]), (p[0], 23.7, p[2]), .03, K); w.box(u - .42, u + .42, 22.35, 23.2, 1.66, 1.74, 'redglow')
    hut = [(-178.2, 711.6), (-175.3, 708.6), (-173.4, 712.4), (-176.2, 715.4)]; b.extrude(hut, 32., 36.6, B, 'roofwhite'); b.box(-141.3, 32., 702.4, 6.2, 2.8, 2.6, B, 'roofwhite'); b.box(-143., 32., 709., 2.9, 2.8, 10.8, B, 'roofwhite')
    if not b.lod:                                                            # lamp posts on the deck
        for x in (-184.5, -169.2, -150.9):
            for z in (677.2, 695.4, 713.7, 731.8): b.bar((x, 32., z), (x, 36.2, z), .07, K, 4); b.box(x, 36.2, z, 1.5, .14, .45, K, bottom=True)
    # the lattice arch over the drive from 500 South, with the name in it
    ax0, ax1, az = -218.3, -190.7, 655.8; n = 14 if not b.lod else 6; X = lambda t: ax0 + (ax1 - ax0) * t; yt = lambda t: 27.2 + 3.5 * (1 - (2 * t - 1) ** 2); yb = lambda t: yt(t) - 1.75; r = .07
    for z in (az - .3, az + .3):
        for k in range(n):
            t, e = k / n, (k + 1) / n; b.bar((X(t), yt(t), z), (X(e), yt(e), z), r, K, 4); b.bar((X(t), yb(t), z), (X(e), yb(e), z), r, K, 4)
            if not b.lod: b.bar((X(t), yb(t), z), (X(e), yt(e), z), r * .5, K, 3); b.bar((X(t), yt(t), z), (X(e), yb(e), z), r * .5, K, 3); b.bar((X(t), yb(t), z), (X(t), yt(t), z), r * .6, K, 3)
        for s, x in ((1, ax0), (-1, ax1)):
            for o in (0, .6): b.bar((x + s * o, low, z), (x + s * o, 28.8, z), .07, K, 4)
            if not b.lod:
                m = 12; ys = [20.4 + (28.7 - 20.4) * k / m for k in range(m + 1)]
                for k, (p, q) in enumerate(zip(ys, ys[1:])): b.bar((x + s * .6 * (k % 2), p, z), (x + s * .6 * (1 - k % 2), q, z), .04, K, 3)
                P = [(x + s * (.6 + 2.2 * (1 - math.cos(k / 6 * math.pi / 2))), 24.6 + 1.5 * math.sin(k / 6 * math.pi / 2)) for k in range(7)]; [b.bar((*p, z), (*q, z), .06, K, 4) for p, q in zip(P, P[1:])]
    if not b.lod:
        for x in (ax0, ax0 + .6, ax1 - .6, ax1): [b.bar((x, y, az - .3), (x, y + .69, az + .3), .035, K, 3) for y in [20.4 + .69 * k for k in range(12)]]
        for z, d in ((az - .3, 'n'), (az + .3, 's')): v = b.wall((ax1, z), (ax0, z)) if d == 's' else b.wall((ax0, z), (ax1, z)); curved(v, 'TROLLEY SQUARE', v.L / 2, 20.6, lambda u: yb(min(max(u / v.L, 0), 1)) + .12, 1.5, .08, .22, 'bulbs', 'DejaVu Serif')
mat('bulbs', (1., .86, .62), .5, 'none', 9.); kit.GLOW |= {'bulbs'}; mat('twgreen', (.05, .62, .22), .5, 'none', 9.); mat('twviolet', (.22, .16, .85), .5, 'none', 9.); kit.GLOW |= {'twgreen', 'twviolet'}; mat('twblue', (.0, .32, .60), .5, 'none', 9.); mat('twwhite', (.62, .62, .60), .5, 'none', 9.); mat('twcream', (.50, .475, .40), .55, 'none', 3., grime=.45); mat('twbronze', (.13, .062, .036), .6, 'none', 3.); mat('twroof', (.085, .09, .095), .7, 'slate', 2.); mat('twblack', (.028, .028, .030), .5, 'none', 3.); mat('tankglow', (.58, .50, .36), .5, 'none', 9.)
def tower(b):
    """The water tower of 1908, since 1972 the weather beacon."""
    b.m = 'twblack'; b.small = .3; K, C = 'twblack', 'twcream'; cx, cz = -128.7, 744.1; lod = b.lod; b.floodf = lambda x, y, z, n: .5 if y > 40 else .1
    at = lambda r, a, y: (cx + r * math.cos(a), y, cz + r * math.sin(a)); hw = lambda y: 4.1 + (2.45 - 4.1) * (y - 20.8) / (42.8 - 20.8); leg = lambda i, y: (cx + hw(y) * (1, -1, -1, 1)[i], y, cz + hw(y) * (1, 1, -1, -1)[i])
    for i in range(4):
        a = leg(i, 20.8); b.box(a[0], 19.2, a[2], 1.3, 1.9, 1.3, 'tsgrey'); b.bar(leg(i, 21.), leg(i, 42.8), .19 if not lod else .24, K, 4)
        lv = [21.4, 27.6, 33.2, 39.3] if not lod else [21.4, 30.5, 39.3]
        for y, v in zip(lv, lv[1:]): b.bar(leg(i, y), leg((i + 1) % 4, v), .035 if not lod else .06, K, 3); b.bar(leg((i + 1) % 4, y), leg(i, v), .035 if not lod else .06, K, 3)
        for y in lv[1:]: b.bar(leg(i, y), leg((i + 1) % 4, y), .1, K, 4)
        if not lod: b.bar(leg(i, 24.3), leg((i + 1) % 4, 24.3), .05, K, 3); b.bar(leg(i, 42.8), leg((i + 1) % 4, 42.8), .14, K, 4); p = leg(i, 40.6); b.bar(p, at(3.9, math.atan2(p[2] - cz, p[0] - cx), 42.9), .06, K, 3)
    n = 20 if not lod else 10; r = 3.02; bot = [(r * math.sin(k / 5 * math.pi / 2), 43.1 - 2.2 * math.cos(k / 5 * math.pi / 2)) for k in range(6)]
    b.lathe(cx, cz, bot + [(r, 50.6)], C, n); b.lathe(cx, cz, [(3.5, 50.45), (3.5, 50.62), (2.3, 52.1), (.95, 53.0), (.15, 53.5)], 'twroof', n)
    b.lathe(cx, cz, [(3.05, 42.9), (4.02, 42.9), (4.02, 43.08), (3.05, 43.08)], K, n)
    if not lod:
        for a in range(n): t = a / n * 2 * math.pi; e = t + 2 * math.pi / n; b.bar(at(4., t, 43.1), at(4., t, 44.5), .03, K, 3); b.bar(at(4.02, t, 43.1), at(4.02, e, 44.5), .022, 'twviolet', 3); b.bar(at(4.02, e, 43.1), at(4.02, t, 44.5), .022, 'twviolet', 3); [b.bar(at(4., t, y), at(4., t + 2 * math.pi / n, y), .025, K, 3) for y in (43.8, 44.5)]
        for y in (44.6, 46.3, 48.0, 49.6): b.lathe(cx, cz, [(r + .02, y), (r + .05, y + .05), (r + .02, y + .1)], 'twcream', n)      # iron hoops
        for a in range(22): t = a / 22 * 2 * math.pi; q = [at(3.62, t, 49.9)] + [at(.12 + 3.5 * math.cos(k / 6 * math.pi / 2), t, 50.4 + 3.9 * math.sin(k / 6 * math.pi / 2)) for k in range(7)]; [b.bar(p, e, .03, 'twgreen', 3) for p, e in zip(q, q[1:])]; g = [at((r + .04) * math.sin(k / 4 * math.pi / 2), t, 43.1 - 2.24 * math.cos(k / 4 * math.pi / 2)) for k in range(1, 5)]; [b.bar(p, e, .025, 'twgreen', 3) for p, e in zip(g, g[1:])]
        [b.bar(at(3.62, k / 22 * 2 * math.pi, 50.4), at(3.62, (k + 1) / 22 * 2 * math.pi, 50.4), .03, K, 3) for k in range(22)]
        curl = [(.08, 55.7), (.22, 56.8), (.62, 57.3), (1.05, 57.1), (1.22, 56.5), (1.0, 55.95), (.68, 55.95), (.6, 56.3), (.8, 56.45)]
        for t in (0, math.pi / 2, math.pi, 1.5 * math.pi): P = [at(d, t, y) for d, y in curl]; [b.bar(p, e, .04, 'twviolet', 3) for p, e in zip(P, P[1:])]
        for i in range(4):                                                   # smaller scrolls where the legs meet the gallery
            p = leg(i, 42.); t = math.atan2(p[2] - cz, p[0] - cx); P = [at(3.5 + .75 * (d - .08), t, 42.6 - .75 * (y - 55.7)) for d, y in curl]; [b.bar(p, e, .035, K, 3) for p, e in zip(P, P[1:])]
    b.bar((cx, 54., cz), (cx, 59.4, cz), .06 if not lod else .1, K, 4)
    if not lod: b.lathe(cx, cz, [(.05, 56.95), (.26, 57.2), (.05, 57.45)], K, 6)
    # the name round the tank, in letters of bulbs, on the faces to the east and west
    if not lod:
        for face in (0., math.pi):
            for txt, y, h, w in (('TROLLEY', 48.2, 1.15, 4.9), ('SQUARE', 46.9, 1.1, 4.5)): tank(b, cx, cz, r + .03, face, txt, y, h, w)
    # the spiral stair in the middle and the advertisement boards
    b.lathe(cx, cz, [(1.95, 19.2), (1.95, 21.4), (0., 21.5)], 'tsgrey', 12 if not lod else 8); b.bar((cx, 21.4, cz), (cx, 41., cz), .28, K, 6)
    if not lod:
        m = 16; N = int((40. - 21.6) / 3.4 * m)
        for k in range(N):
            y, a, e = 21.6 + k * 3.4 / m, k / m * 2 * math.pi, (k + 1) / m * 2 * math.pi; p, q, o = at(1.8, a, y), at(1.8, e, y), (cx, y, cz); b.tri([o, p, q], (0, 1, 0), K); b.tri([o, p, q], (0, -1, 0), K)
            b.bar(at(1.85, a, y + 1.05), at(1.85, e, y + 1.05 + 3.4 / m), .025, K, 3); b.bar(at(1.85, a, y), at(1.85, e, y + 3.4 / m), .05, K, 3)
            if k % 2 == 0: b.bar(at(1.85, a, y), at(1.85, a, y + 1.05), .02, K, 3)
    for z, d in ((739.3, 'n'), (749.0, 's')):
        b.box(cx, 29.2, z, 8., 3.7, .3, K, bottom=True); b.bar((cx - 2.8, 30., z), (cx - 2.8, 30., cz), .08, K, 4); b.bar((cx + 2.8, 30., z), (cx + 2.8, 30., cz), .08, K, 4)
    # the board on the south side as in the user's photograph of 24 December (its small logo and web address stay out)
    v = b.side(cx - 4., 748., cx + 4., 749.15, 's'); v.box(.08, v.L - .08, 29.28, 32.82, 0, .06, 'twblue', always=True)
    if not lod: v.text('Irresistible flavors.', 3.55, 31.35, .62, .06, .07, 'twwhite', 'Arial', 'bold', simp=.03); v.text('Fast delivery.', 2.62, 30.4, .62, .06, .07, 'twwhite', 'Arial', 'bold', simp=.03)
def tank(b, cx, cz, r, face, txt, y, h, w):
    """Letters bent round the tank; face: the middle direction."""
    k = len(b.P); v = b.wall((1000., 0.), (1000., 10.)) ; v.text(txt, 5., 0, h, 0., .14, 'twbronze', 'DejaVu Serif', 'bold')
    P = b.P[k:]; org = v.p(5., 0, 0); q = [((p[0] - org[0]) * v.t[0] + (p[2] - org[2]) * v.t[1], p[1], (p[0] - org[0]) * v.n[0] + (p[2] - org[2]) * v.n[1]) for p in P]; s = min(1., w / (max(c[0] for c in q) - min(c[0] for c in q)))
    for i, (u, e, o) in enumerate(q): a = face - u * s / r; b.P[k + i] = (cx + (r + o) * math.cos(a), y + e, cz + (r + o) * math.sin(a))
mat('smwall', (.43, .40, .345), .88, 'plaster', 3., grime=.3); mat('smtrim', (.33, .32, .30), .85, 'concrete', 3., grime=.3); mat('smpick', (.03, .16, .52), .5, 'none', 3.); mat('smgreen', (.012, .10, .06), .5, 'none', 3.); mat('smroof', (.28, .31, .285), .65, 'metal', 3., grime=.3); mat('smpale', (.50, .51, .49), .55, 'metal', 2.4, grime=.3); mat('smmesh', (.045, .048, .05), .8, 'none', 3.); mat('fuel', (.62, .585, .50), .6, 'none', 3., grime=.25); mat('smred', (.72, .02, .025), .5, 'none', 3.); mat('fuelblock', (.52, .51, .48), .9, 'concrete', 2., course=.2, block=.4, joint=.012, js=.3)
mat('pyl', lin('#cfcbbb'), .75, 'none', 3., grime=.3); mat('pylcap', lin('#b7bdac'), .7, 'none', 3., grime=.3); mat('pylred', lin('#8e2a2c'), .6, 'none', 3., grime=.2); mat('pylink', lin('#4a4a46'), .6, 'none', 3.)
def pylon(b):
    """The sign on 400 South. Place and height from the lidar (7.5 m over its ground), looks and lettering from 5Q2tDlBEVRY 516.5 to 517 s, east face; the west face is taken to be the same. The white lines on the red strip could not be read and stay out."""
    x0, x1, z0, z1 = -427.45, -425.95, 417.4, 421.; [b.box((x0 + x1) / 2, 19.4, z, 1.0, 23.95 - 19.4, 1.0, 'pyl') for z in (z0 + .62, z1 - .62)]
    b.extrude(rect(x0 + .02, z0 - .03, x1 - .02, z1 + .03), 23.95, 25.05, 'pylred', 'pylred'); b.extrude(rect(x0, z0, x1, z1), 25.05, 27.25, 'pyl', None); b.top(rect(x0 + .02, z0 - .03, x1 - .02, z1 + .03), 23.95, 'pylred', down=True)
    e = .12; c0, c1, d0, d1, m = x0 - e, x1 + e, z0 - e, z1 + e, (z0 + z1) / 2; b.top(rect(c0, d0, c1, d1), 27.25, 'pylcap', down=True)
    for d in 'ew': w = b.side(c0, d0, c1, d1, d); w.poly([(0, 27.25), (w.L, 27.25), (w.L, 27.88), (w.L / 2, 28.42), (0, 27.88)], 0, 'pylcap')
    for z, n in ((d0, -1), (d1, 1)): b.quad([(c0, 27.25, z), (c1, 27.25, z), (c1, 27.88, z), (c0, 27.88, z)], (0, 0, n), 'pylcap'); b.quad([(c0, 27.88, z), (c1, 27.88, z), (c1, 28.42, m), (c0, 28.42, m)], (0, .96, n * .28), 'pylcap')
    if b.lod: return
    for d in 'ew':
        w = b.side(x0, z0, x1, z1, d); u = w.L / 2; w.text("Smith's", u, 26.35, .50, 0, .03, 'pylink', 'DejaVu Serif'); w.text('Marketplace', u, 25.62, .33, 0, .03, 'pylink', 'DejaVu Serif'); w.text('The Family Center', u, 27.5, .24, e, e + .02, 'pylink', 'DejaVu Serif', 'normal'); w.box(u - 1.2, u + 1.2, 27.38, 27.41, e, e + .015, 'pylink')
mat('smbrick', lin('#7a5b4e'), .88, 'brick', 1.2, grime=.2); mat('smdark', lin('#5c4238'), .88, 'brick', 1.2, grime=.2); mat('smbase', lin('#8d8a83'), .92, 'concrete', 2.4, course=.2, block=.4, joint=.012, js=.3, grime=.35); mat('smpanel', (.43, .40, .345), .85, 'plaster', 3., course=3.3, block=6.1, joint=.035, js=.35, grime=.3)
mat('smhedge', (.040, .068, .022), .95, 'plaster', .6, var=.5); mat('smfloor', lin('#6f6d69'), .9, 'concrete', 4., grime=.6); mat('smarch', (.52, .56, .58), .35, 'none', 3.); mat('smcope', lin('#4e5256'), .5, 'none', 3.); mat('smlilac', lin('#b9b2c6'), .5, 'none', 3.); mat('smgrey', lin('#54505c'), .5, 'none', 3.); mat('smfood', (.30, .17, .07), .7, 'none', 3.); mat('smfood2', (.10, .15, .05), .7, 'none', 3.); mat('smdeck', lin('#918e87'), .88, 'concrete', 3., grime=.4); mat('smstone', lin('#77706a'), .92, 'concrete', 2., course=.25, block=.45, joint=.015, js=.4, grime=.4)
def west(b, H, low):
    """The west entrance as a news picture of June 2019 shows it (KSL.com 46572708, picture 7): a stepped brick front of three bays."""
    w = b.side(-485.4, 534., -479.2, 558.5, 'w'); z = lambda v: v - 534.; B = 'smbrick'; o = .16; c = 546.4
    ring = [(z(534.), low), (z(558.5), low), (z(558.5), H(8.6)), (z(556.7), H(8.6)), (z(556.7), H(9.85)), (z(c + 5.5), H(9.85)), (z(c + 5.5), H(10.95)), (z(c), H(12.85)), (z(c - 5.5), H(10.95)), (z(c - 5.5), H(9.85)), (z(536.1), H(9.85)), (z(536.1), H(8.6)), (z(534.), H(8.6))]
    G = dict(depth=.12, fw=.06, frame=(.62, .62, .60), glass=(.42, .50, .56), mirror=.22, room=0, lit=.25); hs = []
    for m, a, top in ((c - 7.55, 5.1, 6.55), (c, 6.5, 8.45), (c + 7.55, 5.1, 6.55)):
        y = 3.75; hs.append(Hole(z(m), H(y), a, top - y, 0, .14, Pat(a, top - y, px=3, py=2 if a < 6 else 3, **G)))
        hs.append(Hole(z(m), H(-3.15), a, 3.1, 0, .13, Pat(a, 3.1, px=4, py=1, **{**G, 'room': 1, 'lit': .6, 'mirror': .2, 'blinds': 0, 'glass': (.12, .15, .15)})))
    if b.lod:
        w.poly(ring, o, B); [w.quad([(h.x + k * h.w / 2, h.y + j * h.h, o + .05) for k, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))], w.N(), 'dark', h.pane, [(0, 0), (h.w, 0), (h.w, h.h), (0, h.h)]) for h in hs]
    else:
        w.poly(ring, o, B, [h.ring(4) for h in hs])
        for h in hs: q = h.ring(4); w.edge(q, o - h.depth, o, B, True, .72); w.poly(q, o - h.depth, 'dark', pat=h.pane, uv0=(h.x - h.w / 2, h.y))
    w.edge(ring[1:], -.35, o, B, closed=False)
    for (u, v), (p, q) in zip(ring[2:], ring[3:]):                                 # the thin metal coping
        l = math.hypot(p - u, q - v)
        if abs(p - u) > .01: n = ((q - v) / l * .12, -(p - u) / l * .12); w.poly([(u, v), (p, q), (p + n[0], q + abs(n[1])), (u + n[0], v + abs(n[1]))][::-1], o + .05, 'smcope'); w.quad([(u, v + .12, -.35), (p, q + .12, -.35), (p, q + .12, o + .05), (u, v + .12, o + .05)], (0, 1, 0), 'smcope')
    for d in 'ns': v = b.side(-485.4, 534., -479.2, 558.5, d); v.face(0, v.L, low, H(8.6), .02, B)
    if b.lod: return
    for y in (8.6, 9.85, 3.45, 2.35): w.box(0 if y < 9 else z(536.1), w.L if y < 9 else z(556.7), H(y) - .16, H(y), o, o + .05, 'smdark') if y != 9.85 else [w.box(z(p), z(q), H(y) - .16, H(y), o, o + .05, 'smdark') for p, q in ((536.1, c - 3.4), (c + 3.4, 556.7))]
    gaps = [0.] + [v for h in hs[1::2] for v in (h.x - h.w / 2, h.x + h.w / 2)] + [w.L]
    w.box(0, w.L, H(-.02), H(.5), o, o + .07, 'smbase'); [w.box(p, q, low, H(-2.4), o, o + .07, 'smbase') for p, q in zip(gaps[::2], gaps[1::2])]
    for i, (h, t) in enumerate(zip(hs[::2], ('baked FRESH', 'farm FRESH', ''))):   # the printed picture bands; the southern bay's first word is cut off in the picture
        a = h.w; u = h.x - a / 2; w.box(u, u + a, H(.72), H(1.95), o, o + .05, 'white'); [w.box(u + a * k / 3 + .06, u + a * (k + 1) / 3 - .06, H(.8), H(1.87), o + .05, o + .07, ('smfood', 'smfood2')[(k + i) % 2]) for k in range(3)]
        if t: w.text(t, h.x, H(1.12), .5, o + .07, o + .09, 'white', 'DejaVu Sans', 'bold')
        w.box(u, u + a, H(-.72), H(-.08), o - .3, o - .2, 'smfood'); w.box(u, u + a, H(-.82), H(-.72), o - .3, o - .12, 'white')
    for m in (535.3, c - 4.1, c + 4.1, 557.6): w.box(z(m) - .11, z(m) + .11, H(.75), H(1.25), o + .08, o + .3, 'smcope')
    w.text("Smith's", z(c), H(10.35), .95, o, o + .16, 'smred', 'DejaVu Serif', 'bold'); w.text('Marketplace', z(c), H(9.1), .92, o, o + .16, 'smlilac', 'DejaVu Serif', 'bold')
def south(b, H, low):
    """The south face and the south-east corner tower, from a drive along 500 South (youtu.be/neFMPqrmjnw, 69.0 to 70.6 s): cream wall over a brick base with three stepped gables."""
    w = b.side(-479.3, 492., -405.3, 592.5, 's'); X = lambda x: x + 479.3; B = 'smbrick'; o = .22; P = (-459.2, -442.75, -426.4); v0, v1, e, t = 18.15, 19.1, 19.55, 21.2
    top = [(X(-415.5), v0)]
    for p in P[::-1]: top += [(X(p) + 6.5, v0), (X(p) + 6.5, v1), (X(p) + 5.2, v1), (X(p) + 5.2, e), (X(p), t), (X(p) - 5.2, e), (X(p) - 5.2, v1), (X(p) - 6.5, v1), (X(p) - 6.5, v0)]
    top.append((X(-470.), v0)); w.poly([(X(-470.), low), (X(-415.5), low)] + top, o, B); w.edge(top, 0, o, B, closed=False)
    if not b.lod:
        w.box(X(-470.), X(-415.5), low, 16.2, o, o + .06, 'smbase'); [w.box(X(p) - .27, X(p) + .27, 19.35, 20.2, o, o + .06, 'smtrim') for p in P]
        w.text("Smith's", X(-451.2), 24.95, 1.15, 0, .2, 'smred', 'DejaVu Serif', 'bold'); w.text('Marketplace', X(-451.2), 23.35, 1.3, 0, .2, 'smgrey', 'DejaVu Serif', 'bold')
    for d in 'nsew':
        v = b.side(-415.5, 587., -405.3, 596.5, d); v.face(0, v.L, low, H(10.1), .04, B)
        if d == 's': v.box(3.3, 6.5, 19.9, 24.2, .04, .12, 'white', always=True); b.lod or v.box(0, v.L, low, 16.2, .04, .1, 'smbase')
    # the south-west tower and the southern third of the west wall: from the user's own photograph (24 December), taken on 500 South looking north-east
    for d in 'nsew':
        v = b.side(-479.9, 587., -470., 596.5, d); v.face(0, v.L, low, H(10.1), .04, B); b.lod or (v.box(0, v.L, low, 16.45, .04, .16, 'smbase'), v.box(0, v.L, 17.75, 18.1, .04, .1, 'smstone'))
        if d == 's': v.box(v.L - 4.6, v.L - 1.3, 20.9, 24.1, .04, .12, 'white', always=True); v.box(1.6, 5.6, 19.0, 20.5, .04, .14, 'smpick', always=True); b.lod or (v.text('This way to', 3.1, 20.12, .2, .14, .16, 'white', 'DejaVu Sans', 'bold'), v.text('PICK UP', 3.15, 19.53, .44, .14, .16, 'white', 'DejaVu Sans', 'bold'), v.text('your groceries', 3.1, 19.17, .2, .14, .16, 'white', 'DejaVu Sans', 'bold'), [v.poly([(q, 19.25), (q + .22, 19.25), (q + .58, 19.75), (q + .22, 20.25), (q, 20.25), (q + .36, 19.75)], .15, 'white') for q in (4.5, 4.95)])
        if d == 'w': v.box(v.L / 2 - 1.35, v.L / 2 + 1.35, 20.7, 24.1, .04, .12, 'white', always=True); b.lod or (v.poly([(v.L / 2 + 1.05 * math.cos(k * math.pi / 12), 22.6 + 1.05 * math.sin(k * math.pi / 12)) for k in range(24)], .15, 'smgreen'), v.poly([(v.L / 2 + .8 * math.cos(k * math.pi / 12), 22.6 + .8 * math.sin(k * math.pi / 12)) for k in range(24)], .17, 'white'), v.poly([(v.L / 2 + .62 * math.cos(k * math.pi / 12), 22.6 + .62 * math.sin(k * math.pi / 12)) for k in range(24)], .19, 'smgreen'))
    w = b.side(-479.3, 492., -405.3, 592.5, 'w'); Z = lambda z: z - 492.; P = (565.5, 580.2); v0, v1, e, t = 18.15, 19.1, 19.55, 21.2; o = .22
    top = [(Z(587.), v0)]
    for p in P[::-1]: top += [(Z(p) + 5., v0), (Z(p) + 5., v1), (Z(p) + 4., v1), (Z(p) + 4., e), (Z(p), t), (Z(p) - 4., e), (Z(p) - 4., v1), (Z(p) - 5., v1), (Z(p) - 5., v0)]
    top.append((Z(558.5), v0)); w.poly([(Z(558.5), low), (Z(587.), low)] + top, o, B); w.edge(top, 0, o, B, closed=False)
    if not b.lod: w.box(Z(558.5), Z(587.), low, 16.2, o, o + .06, 'smbase'); w.box(Z(558.5), Z(587.), 17.35, 17.7, o, o + .05, 'smstone'); [w.box(Z(p) - .27, Z(p) + .27, 19.35, 20.2, o, o + .06, 'smtrim') for p in P]; [w.box(Z(p) - 2.6, Z(p) + 2.6, low, 17.2, o + .06, o + .1, 'smpanel') for p in P]
def east(b, H, low):
    """The east entrance and the wall north of it, from the user's own photograph (24 December), taken from the car park looking south-west: a gabled brick block with the sign and sliding doors, a pair of doors in its north side,
    then low brick stepping up to gables under the cream panels. North of the first gable the pattern is repeated (estimate); the wall south of the block is not in the picture and stays plain."""
    B = 'smbrick'; g = 21.4; x0, z0, x1, z1 = -409., 528.3, -399.3, 543.5; G = dict(depth=.12, fw=.06, frame=(.62, .62, .60), glass=(.10, .13, .14), mirror=.25, room=1, lit=.6, blinds=0); dark = {**G, 'glass': (.05, .03, .03), 'lit': .15}
    def cut(w, ring, hs, o=0.):
        w.poly(ring, o, B, [h.ring(4) for h in hs])
        for h in hs: q = h.ring(4); w.edge(q, o - h.depth, o, B, True, .72); w.poly(q, o - h.depth, 'dark', pat=h.pane, uv0=(h.x - h.w / 2, h.y))
    def hole(u, y, w, h, px, py, k): return Hole(u, y, w, h, 0, .16, Pat(w, h, px=px, py=py, **k))
    w = b.side(x0, z0, x1, z1, 'e'); L = w.L; e, r = H(10.2), H(12.4); hs = [hole(L - 5.6, g + .02, 9.2, 3.05, 7, 2, G)]; cut(w, [(0, low), (L, low), (L, e), (L / 2, r), (0, e)], hs)
    n = b.side(x0, z0, x1, z1, 'n'); hn = [hole(3.35, g + .02, 2.95, 3.0, 3, 2, dark)]; cut(n, [(0, low), (n.L, low), (n.L, e), (0, e)], hn); s = b.side(x0, z0, x1, z1, 's'); s.face(0, s.L, low, e, 0, B)
    w.box(L / 2 - .55, L / 2 + .55, e - .2, e + 1.25, 0, .05, 'white', always=True)
    for v, us in ((w, ((0, L - 10.2), (L - 1., L))), (n, ((0, 1.87), (4.83, n.L))), (s, ((0, s.L),))):
        v.box(0, v.L, g + 3.1, g + 3.85, 0, .06, 'smstone', always=True)
        if not b.lod: [(v.box(p, q, low, g + .85, 0, .1, 'smbase'), v.box(p, q, g + .85, g + .97, 0, .16, 'smstone')) for p, q in us if q > p]; v.box(0, v.L, e - .12, e, 0, .08, 'smcope')
    if not b.lod:
        w.words([("Smith's", g + 4.9, .72, 'smred', 'DejaVu Serif', 'bold'), ('Marketplace', g + 4.75, 1.05, 'smlilac', 'DejaVu Serif', 'bold')], L / 2, .4, 0, .2, 12.)
        w.box(L - 5.4, L - 1.4, g + 2.25, g + 2.42, -.12, .05, 'smcope'); w.box(L - 1.35, L - 1.05, g, g + 3., -.1, .03, 'smcope')
        for v, us in ((w, (3.2, 6.4)), (n, (3.35,))):
            for u in us: v.box(u - .16, u + .16, g + 3.95, g + 4.3, .05, .42, 'dark'); v.box(u - .12, u + .12, g + 3.93, g + 3.95, .1, .38, 'lampglow')
        n.box(3.32, 3.38, g + .02, g + 2.1, -.14, -.08, 'smcope'); [n.box(3.35 + k * .16 - .02, 3.35 + k * .16 + .02, g + .85, g + 1.25, -.1, -.02, 'smcope') for k in (-1, 1)]
    # the wall north of it, from the block to the corner tower
    w = b.side(-479.3, 492., -405.3, 592.5, 'e'); Z = lambda z: 592.5 - z; o = .22; a, c = Z(528.3), Z(498.5); lo, st, ga, tp = g + 3.55, g + 4.55, g + 4.95, g + 6.1; top = [(c, lo)]; gb = [Z(518.9), Z(504.6)]
    for m in gb[::-1]: top += [(m + 6., lo), (m + 6., st), (m + 4.5, st), (m + 4.5, ga), (m, tp), (m - 4.5, ga), (m - 4.5, st), (m - 6., st), (m - 6., lo)]
    top.append((a, lo)); w.poly([(a, low), (c, low)] + top, o, B); w.edge(top, 0, o, B, closed=False)
    for (u, v), (p, q) in zip(top, top[1:]):
        if abs(p - u) > .05: w.quad([(u, v, o + .1), (p, q, o + .1), (p, q + .1, o + .1), (u, v + .1, o + .1)][::-1], w.N(), 'smcope'); w.quad([(u, v + .1, 0), (p, q + .1, 0), (p, q + .1, o + .1), (u, v + .1, o + .1)], (0, 1, 0), 'smcope')
    for m in gb: w.box(m - 3.6, m + 3.6, g - .6, g + 2.6, o - .02, o + .02, 'smpanel', always=True)
    if b.lod: return
    ed = [a] + [v for m in gb for v in (m - 3.6, m + 3.6)] + [c]
    for p, q in zip(ed[::2], ed[1::2]): w.box(p, q, low, g + .85, o, o + .1, 'smbase'); w.box(p, q, g + .85, g + .97, o, o + .16, 'smstone')
    for m in gb: w.box(m - 6., m + 6., g + 2.62, g + 3.4, o, o + .06, 'smstone'); w.box(m - .02, m + .02, g - .6, g + 2.6, o + .02, o + .03, 'smtrim'); w.box(m - 3.6, m + 3.6, g + 1.3, g + 1.34, o + .02, o + .03, 'smtrim'); w.box(m - .27, m + .27, ga - .1, ga + .5, o, o + .05, 'smtrim')
    w.box(a + 1.6, a + 2.2, H(9.4) - .95, H(9.4) - .55, 0, .06, 'smstone')
def inside(b, low, ceil):
    """The storey under the deck, open to the south (the ground there is levelled by tools/city/deck_floor.py): inner walls, two rows of columns, beams, lamps. How it looks inside is an estimate; nobody has shown it."""
    x0, x1, z0, z1 = -546.2, -491.2, 459.2, 527.; C = 'smdeck'; g = 15.77; b.top([(x0 - 5.2, 455.1), (x1 + 3., 455.1), (x1 + 3., z1), (x0 - 5.2, z1)], ceil, C, down=True)
    b.top([(x0 - .1, z0 - .1), (x1 + .1, z0 - .1), (x1 + .1, 522.4), (x0 - .1, 522.4)], g + .03, 'smfloor')
    for (p, q) in (((x0, z0), (x0, z1)), ((x1, z0), (x0, z0)), ((x1, z1), (x1, z0))):
        w = b.wall(q, p); n = w.N(); m = (-520. - (p[0] + q[0]) / 2, 495. - (p[1] + q[1]) / 2); w = w if n[0] * m[0] + n[2] * m[1] > 0 else b.wall(p, q); w.face(0, w.L, low, ceil, 0, C, ao=.8); b.lod or w.box(0, w.L, g, g + .9, 0, .03, 'smstone')
    for a, c in ((x0 - 5.1, x0 + .1), (x1 - .1, x1 + 3.)): b.box((a + c) / 2, low, z1 - .55, c - a, ceil - low, .4, C)
    for z in (509.5, 491.5, 473.5):
        for k in range(1, 9): x = -551.4 + 63.2 / 9 * k; b.box(x, low, z, .6, ceil - low, .6, C)
        if not b.lod: b.box((x0 + x1) / 2, ceil - .5, z, x1 - x0, .5, .45, C, bottom=True)
    if b.lod: return
    for z in (518., 500.5, 482.5, 465.):
        for k in range(1, 8): b.box(-551.4 + 63.2 / 9 * (k + .5), ceil - .16, z, 1.5, .1, .3, 'lampglow', bottom=True)
    for za, zc in ((521.6, 526.4), (504.6, 509.4), (509.6, 514.4), (486.6, 491.4), (491.6, 496.4), (468.6, 473.4), (473.6, 478.4)):
        for k in range(15 if za > 520 else 19): x = -545.4 + 2.65 * k; b.quad([(x - .05, g + .045, za), (x + .05, g + .045, za), (x + .05, g + .045, zc), (x - .05, g + .045, zc)], (0, 1, 0), 'white')
def deck(b, low):
    """The parking deck on 500 East: the west side from youtu.be/neFMPqrmjnw (61.5 to 63.4 s), levels from the lidar; the other sides, unseen, are plain concrete."""
    x0, x1, z0, z1 = -551.4, -488.2, 455.1, 527.; xs, zs = (x0, -515., x1), (z0, 490., z1); Y = {(0, 0): 20.5, (1, 0): 20.6, (2, 0): 20.5, (0, 1): 20.9, (1, 1): 21.15, (2, 1): 21.3, (0, 2): 20.5, (1, 2): 20.65, (2, 2): 20.75}; C, D = 'smdeck', 'smstone'
    for i in range(2):
        for j in range(2): q = [(xs[i], Y[i, j], zs[j]), (xs[i + 1], Y[i + 1, j], zs[j]), (xs[i + 1], Y[i + 1, j + 1], zs[j + 1]), (xs[i], Y[i, j + 1], zs[j + 1])]; b.quad(q, (0, 1, 0), C, None, [(p[0] - x0, p[2] - z0) for p in q])
    for d in 'ne':
        w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, low, 21. if d != 'e' else 20.7, 0, C)
        if d != 'e': w.box(0, w.L, 20.4, 21., -.25, 0, C)
    # the south side and what stands on top, from the user's own picture out of an aeroplane (24 December): tall openings between pale piers, a steel rail along the edge; the rows of bays lie as in the aerial photo
    w = b.side(x0, z0, x1, z1, 's'); L = w.L; n = 9; f = L / n; w.box(0, L, 19.5, 21., -.25, 0, C, always=True); w.box(0, 7 * f, low, 16.35, -.25, .04, C, always=True); inside(b, low, 19.5)
    [w.box(max(0, k * f - .75), min(L, k * f + .75), low, 21.02, -.5, .12, C, always=True) for k in range(n + 1)]; b.lod or rail(b, [w.p(.2, 21., -.12), w.p(L - .2, 21., -.12)], 1.02, .3, 'steel')
    def yd(x, z):
        i, j = int(x > xs[1]), int(z > zs[1]); u, v = (x - xs[i]) / (xs[i + 1] - xs[i]), (z - zs[j]) / (zs[j + 1] - zs[j]); return (Y[i, j] * (1 - u) + Y[i + 1, j] * u) * (1 - v) + (Y[i, j + 1] * (1 - u) + Y[i + 1, j + 1] * u) * v
    if not b.lod:
        def line(xa, za, xc, zc, h_=.05): b.quad([(p, yd(p, q) + .03, q) for p, q in ((xa - h_, za), (xc + h_, za), (xc + h_, zc), (xa - h_, zc))], (0, 1, 0), 'white')
        for za, zc in ((521.5, 526.6), (504.4, 509.5), (509.6, 514.7), (486.4, 491.5), (491.6, 496.7), (468.4, 473.5), (473.6, 478.7), (455.6, 460.7)): [line(-546.4 + 2.65 * k, za, -546.4 + 2.65 * k, zc) for k in range(20)]
        for za in (509.55, 491.55, 473.55):
            for k in range(6): b.quad([(p, yd(p, q) + .03, q) for p, q in ((-546.4 + 8.4 * k, za - .05), (-538. + 8.4 * k, za - .05), (-538. + 8.4 * k, za + .05), (-546.4 + 8.4 * k, za + .05))], (0, 1, 0), 'white')
        for x in (-537., -505.):
            for z in (473.55, 509.55): y = yd(x, z); b.box(x, y, z, .6, .75, .6, C); b.bar((x, y + .75, z), (x, y + 7., z), .08, 'dark', 6); b.box(x, y + 7., z, 1.7, .16, .45, 'dark', bottom=True)
    w = b.side(x0, z0, x1, z1, 'w'); L = w.L; n = 12; f = L / n
    top = lambda u: 20.95 + .4 * (1 - abs(u - 35.) / 37.)
    w.face(0, L, low, 20., -5., 'dark'); w.quad([(0, 19.6, -5.), (L, 19.6, -5.), (L, 19.6, 0), (0, 19.6, 0)], (0, -1, 0), C)
    for k in range(n):
        u, v = k * f, (k + 1) * f; a, c = top(u), top(v); w.poly([(u, 19.6), (v, 19.6), (v, c), (u, a)], 0, C); w.quad([(u, a, -.3), (v, c, -.3), (v, c, 0), (u, a, 0)], (0, 1, 0), C); w.poly([(v, 19.6), (u, 19.6), (u, a), (v, c)][::-1], -.3, C)
        y = 18.4 - .75 * k / n; w.box(u, v, low, y, -.3, .05, D, always=True)      # the stone base falls with the street
    for k in range(n + 1):
        u = min(max(k * f, .5), L - .5); tall = k % 2 == 0; r = .55 if tall else .35; w.box(u - r, u + r, low, 22. if tall else 20.9, -.5, .1, C, always=tall)
    from_ = [w.p(k * f, top(k * f), -.15) for k in range(0, n + 1, 2)]; rail(b, from_, 1.02, .3, 'steel')
def smiths(b):
    """Smith's Marketplace. Roofs from the lidar and the aerial picture, the northern lean-to seen across the car park; west(), south() and deck() say where theirs come from. The east side and the corners nobody has shown stay plain."""
    b.m = 'smwall'; b.small = .6; b.floodf = lambda x, y, z, n: .15; W, T, R = 'smwall', 'smtrim', 'smroof'; H = lambda h: 18.4 + h; low = 13.9; from trolley_south import pyl_smiths; pyl_smiths(b)
    def pad(x0, z0, x1, z1, y): b.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, 1, 0), 'roofwhite')
    # the main hall: the roof crowns along x -442
    x0, x1, z0, z1 = -479.3, -405.3, 492., 592.5; A = rect(x0, z0, x1, z1); prof = [(x0, 8.65), (-461., 9.05), (-442., 9.5), (-424., 9.05), (x1, 8.65)]
    for (a, ya), (c, yc) in zip(prof, prof[1:]): b.quad([(a, H(ya), z0), (c, H(yc), z0), (c, H(yc), z1), (a, H(ya), z1)], (-(yc - ya) / (c - a), 1, 0), 'roofwhite')
    def block(a, c, d, e, top, rim, sides='nsew', m=W, roof='roofwhite'):
        for f in sides: w = b.side(a, c, d, e, f); w.face(0, w.L, low, H(rim), 0, m); w.box(0, w.L, H(rim) - .28, H(rim), 0, .1, T)
        Q = rect(a, c, d, e); b.parapet(Q, H(top), rim - top, .3, T)
        if roof: b.top(Q, H(top), roof)
    for f in 'wse': w = b.side(x0, z0, x1, z1, f); w.face(0 if f != 'e' else 592.5 - 528.3, w.L, low, H(9.4), .01, 'smpanel')
    west(b, H, low); south(b, H, low); east(b, H, low); deck(b, low)
    block(x0, z0, x1, z1, 8.65, 9.65, roof=None); block(-476.8, 482., -424., 492.1, 7.55, 8.35)
    block(-485.4, 534., -479.2, 558.5, 8.8, 9.75); block(-421., 482., -408., 488.2, 5.4, 5.75); block(-424.5, 483., -419., 491., 5.5, 5.85); block(-405.4, 558.5, -399., 564.5, 5.7, 6.05)
    def shed(a, c, d, e, eave, ridge, ow=.5, walls=True):                                       # the gabled entrance blocks, ridge from west to east
        for f in 'ns' if walls else '': w = b.side(a, c, d, e, f); w.face(0, w.L, low, H(eave), 0, W); w.box(0, w.L, H(eave) - .5, H(eave), 0, .12, T)
        for f in 'ew' if walls else 'w':
            w = b.side(a, c, d, e, f); w.poly([(0, low), (w.L, low), (w.L, H(eave)), (w.L / 2, H(ridge)), (0, H(eave))], 0, W)
        m = (c + e) / 2; o = .5
        for z, n in ((c, -1), (e, 1)): l = math.hypot(z - m, ridge - eave); z2 = z + n * o; y2 = H(eave) - o * (ridge - eave) / abs(z - m); b.quad([(a - ow, H(ridge) + .1, m), (d + o, H(ridge) + .1, m), (d + o, y2 + .1, z2), (a - ow, y2 + .1, z2)], (0, abs(z - m) / l, n * (ridge - eave) / l), R); b.quad([(a - ow, y2 - .15, z2), (d + o, y2 - .15, z2), (d + o, y2 + .1, z2), (a - ow, y2 + .1, z2)], (0, 0, n), T); b.quad([(a - ow, H(ridge) - .15, m), (d + o, H(ridge) - .15, m), (d + o, y2 - .15, z2), (a - ow, y2 - .15, z2)], (0, -1, 0), T)
        for x, n in ((a - ow, -1), (d + o, 1)):
            for z, k in ((c, -1), (e, 1)): z2 = z + k * o; y2 = H(eave) - o * (ridge - eave) / abs(z - m); b.quad([(x, H(ridge) - .15, m), (x, H(ridge) + .1, m), (x, y2 + .1, z2), (x, y2 - .15, z2)], (n, 0, 0), T)
    # the way in from the deck: a brick gable with a grey oval over the doors, a low brick arch round a cream field south of it, the small brick lift tower at the corner (the user's picture)
    shed(-485.4, 493., -474., 504., 10.8, 12.6, walls=False); w = b.side(-485.4, 493., -474., 504., 'w'); L = w.L; B = 'smbrick'; w.poly([(0, low), (L, low), (L, H(10.8)), (L / 2, H(12.6)), (0, H(10.8))], 0, B); [v.face(0, v.L, low, H(10.8), 0, B) for v in (b.side(-485.4, 493., -474., 504., d) for d in 'ns')]
    w.face(1.6, L - 1.6, 21.25, 24.6, .05, 'dark', Pat(L - 3.2, 3.35, px=6, py=2, depth=.1, fw=.07, frame=(.62, .62, .60), glass=(.16, .20, .22), mirror=.25, room=1, lit=.5, blinds=0)); w.box(0, L, 24.7, 25.25, 0, .08, 'smstone', always=True); w.poly([(L / 2 + 2.5 * math.cos(math.pi * k / 10), 27.1 + .95 * math.sin(math.pi * k / 10)) for k in range(20)], .06, 'smlilac')
    if not b.lod: w.poly([(L / 2 + 2.3 * math.cos(math.pi * k / 10), 27.1 + .78 * math.sin(math.pi * k / 10)) for k in range(20)], .07, 'smgrey'); w.words([("Smith's", 27.0, .5, 'smred', 'DejaVu Serif', 'bold'), ('Marketplace', 26.98, .42, 'smlilac', 'DejaVu Serif', 'bold')], L / 2, .2, .07, .12, 4.)
    w = b.side(-479.3, 492., -405.3, 592.5, 'w'); Z = lambda z: z - 492.; a, c = Z(505.), Z(521.6); m = (a + c) / 2; g = 20.6; arc = [(m + 5.4 * math.cos(math.pi * k / 8), g + 3.7 + 1.35 * math.sin(math.pi * k / 8)) for k in range(9)]; ring = [(a, g), (c, g), (c, g + 3.3), (m + 5.4, g + 3.3)] + arc + [(m - 5.4, g + 3.3), (a, g + 3.3)]; w.poly(ring, .22, B); w.edge(ring[2:], 0, .22, B, closed=False); w.box(m - 4.1, m + 4.1, g + .5, g + 3.3, .2, .26, 'smpanel', always=True)
    shed(-485.4, 541., -474., 552., 10.8, 12.7, -.3); shed(-409., 528.3, -399.3, 543.5, 10.2, 12.4, walls=False)
    for a, c, d, e, eave, top in ((-417., 488., -406., 498.5, 10.4, 11.95), (-479.9, 587., -470., 596.5, 10.5, 11.5), (-415.5, 587., -405.3, 596.5, 10.6, 11.65), (-485.5, 522., -480., 528., 6.95, 7.75)):
        lift = a == -485.5; [(w.face(0, w.L, low, H(eave), 0, 'smbrick' if lift else W), w.box(0, w.L, H(eave) - .5, H(eave) + .02, 0, .3, 'smcope' if lift else T)) for w in (b.side(a, c, d, e, f) for f in 'nsew')]
        if lift: [(w.box(0, w.L, 20.75, 21.05, 0, .08, 'smstone', always=True), w.face(w.L / 2 - 1.3, w.L / 2 + 1.3, 21.9, 24.2, .04, 'dark', Pat(2.6, 2.3, px=2, py=2, depth=.1, fw=.06, frame=(.62, .62, .60), glass=(.3, .36, .4), mirror=.3))) for w in (b.side(a, c, d, e, f) for f in 'ws')]
        o = .3; q = [(a - o, H(eave), c - o), (d + o, H(eave), c - o), (d + o, H(eave), e + o), (a - o, H(eave), e + o)]; p = ((a + d) / 2, H(top), (c + e) / 2)
        for i in range(4):
            u, v = q[i], q[(i + 1) % 4]; n = [0, 0, 0]; n[0] = (u[0] + v[0]) / 2 - p[0]; n[2] = (u[2] + v[2]) / 2 - p[2]; l = math.hypot(n[0], n[2]); s = (top - eave) / l; b.tri([p, u, v], (n[0] / l * s, 1., n[2] / l * s), R)
    for x, z, a, d, h, y in UNITS: b.box(x, H(y - .2), z, a, h + .2, d, 'machine')
    # the shelter for the trolleys, long north-south, and the clipped hedge along the pavement of 500 East (the user's picture; both stand in the lidar)
    zx = -533.6; gy = 15.05; A_ = [(zx + 1.45 * math.cos(math.pi * k / 6), gy + 1.95 + .62 * math.sin(math.pi * k / 6)) for k in range(7)]
    for (xa, ya), (xc, yc) in zip(A_, A_[1:]): n_ = (-(yc - ya), xc - xa); n_ = n_ if n_[1] > 0 else (-n_[0], -n_[1]); q = [(xa, ya, 572.6), (xc, yc, 572.6), (xc, yc, 581.8), (xa, ya, 581.8)]; b.quad(q, (n_[0], n_[1], 0), 'smarch'); b.quad([(p, y_ - .03, z_) for p, y_, z_ in q[::-1]], (n_[0] * .5, n_[1], 0), 'smarch')
    for s_ in (-1, 1): b.box(zx + s_ * 1.45, gy, 577.2, .1, .7, 9.2, 'smred'); b.lod or [b.bar((zx + s_ * 1.45, gy - .1, z), (zx + s_ * 1.45, gy + 1.97, z), .045, 'steel', 5) for z in (572.7, 575.7, 578.7, 581.7)]
    hy = lambda z: 14.75 - (z - 585.) * .02
    for k in range(9): za, zc = 562.6 + k * 4.95, 562.6 + (k + 1) * 4.95; b.box(-551.1, hy((za + zc) / 2) - .3, (za + zc) / 2, 1.15, 1.25, zc - za, 'smhedge', 'smhedge')
    # the garden shop: a double pale metal roof on dark posts, dark mesh between them
    x0, x1, z0, z1 = -477., -440., 464.5, 482.; E = [(464.5, 6.9), (469., 8.8), (473.2, 6.95), (477.5, 8.8), (482., 7.2)]
    for (za, ya), (zb, yb) in zip(E, E[1:]): l = math.hypot(zb - za, yb - ya); b.quad([(x0 - .4, H(ya), za), (x1 + .4, H(ya), za), (x1 + .4, H(yb), zb), (x0 - .4, H(yb), zb)], (0, (zb - za) / l, -(yb - ya) / l), 'smpale', None, [(0, 0), (x1 - x0, 0), (x1 - x0, l), (0, l)])
    for f in 'new':
        w = b.side(x0, z0, x1, z1, f); L = w.L; n = 9 if f == 'n' else 4
        if f == 'n': w.face(0, L, low, H(6.6), -.15, 'smmesh')
        else: Z = (lambda z: z1 - z) if f == 'e' else (lambda z: z - z0); w.poly([(0, low), (L, low)] + sorted([(Z(z), H(y) - .05) for z, y in E], reverse=True), -.15, 'smmesh')
        for k in range(n + 1): u = k * L / n; w.box(max(0, u - .14), min(L, u + .14), low, H(6.7), -.15, .12, 'dark')
        w.box(0, L, H(6.55), H(6.9), -.15, .15, 'dark')
        if f == 'n': w.box(0, L, low, 21.3, -.15, .05, T); w.box(-.4, L + .4, H(6.75), H(6.95), 0, .45, 'smpale')
UNITS = [(-469.0, 500.25, 1.7, 2.2, 1.4, 9.0), (-468.5, 510.75, 1.7, 2.2, 1.4, 9.0), (-423.0, 511.0, 1.7, 2.7, 1.7, 9.0), (-432.25, 514.75, 3.2, 7.2, 2.5, 9.0), (-443.75, 515.25, 3.2, 5.2, 3.4, 9.0), (-416.25, 538.75, 3.2, 6.2, 3.4, 9.0), (-420.0, 539.0, 2.7, 3.7, 2.9, 9.0), (-423.0, 545.75, 3.7, 2.2, 1.8, 9.0), (-443.75, 561.25, 3.2, 5.2, 3.4, 9.0), (-434.75, 569.5, 3.2, 7.7, 2.5, 9.0), (-422.75, 574.5, 3.2, 2.7, 1.6, 9.0), (-439.5, 580.75, 2.7, 2.2, 2.3, 9.0), (-461.0, 581.5, 4.7, 1.7, 1.5, 9.0), (-443.75, 581.5, 2.2, 1.7, 1.9, 9.0), (-463.5, 586.0, 2.7, 1.7, 1.9, 9.0)]   # roof units as the lidar has them: x, z, size, size, height, foot
def fuel(b):
    """Smith's petrol station: two off-white canopies at two heights, a small painted block kiosk.
    ESTIMATES: the columns, pump islands and pumps stand under the canopies, where neither the lidar nor the aerial picture shows them; their number and places are guessed from the canopies' shape."""
    b.m = 'fuel'; b.small = .5; b.floodf = lambda x, y, z, n: .5; low = 18.; F = 'fuel'; X = 'white'
    for (x0, z0, x1, z1), y0, y1 in (((-296.3, 587.7, -283.6, 601.), 26.05, 27.5), ((-305.3, 593.7, -289.8, 609.), 24.45, 25.8)):
        A = rect(x0, z0, x1, z1)
        for d in 'nsew': w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, y0, y1, 0, F); w.box(0, w.L, y1 - .14, y1, 0, .06, 'steel')
        b.top(A, y0, X, down=True); b.top(A, y1 - .8, 'roofwhite'); b.parapet(A, y1 - .8, .8, .2, F)
        for x in (x0 + 3., x1 - 3.):
            for z in ((z0 + z1) / 2 - 3.4, (z0 + z1) / 2 + 3.4):
                b.box(x, low, z, .5, y0 - low, .5, F)
        if not b.lod:
            for x in (x0 + 3., x1 - 3.): zc = (z0 + z1) / 2; b.box(x, low, zc, 1.3, 20.2 - low, 9., 'smred'); [b.box(x, 20.2, zc + o, .75, 1.75, 1., 'machine') for o in (-1.5, 1.5)]
            [b.quad([(x - .35, y0 - .03, z - .35), (x + .35, y0 - .03, z - .35), (x + .35, y0 - .03, z + .35), (x - .35, y0 - .03, z + .35)], (0, -1, 0), 'lampglow') for x in np.linspace(x0 + 2, x1 - 2, 3) for z in np.linspace(z0 + 2, z1 - 2, 4)]
    if not b.lod:
        w = b.side(-305.3, 593.7, -289.8, 609., 's'); w.text("Smith's", 3.6, 24.78, .75, .02, .1, 'smred', 'DejaVu Sans', 'bold'); w.text('479', 11.2, 24.85, .5, .02, .06, 'dark', 'DejaVu Sans', 'bold')
        w.box(12.3, 15.2, 24.6, 25.65, 0, .1, 'dark'); w = b.side(-305.3, 593.7, -289.8, 609., 'w'); w.text("Smith's", w.L / 2, 24.78, .75, .02, .1, 'smred', 'DejaVu Sans', 'bold')
    K = [(-303.5, 606.8), (-301.5, 608.8), (-306.7, 614.2), (-308.8, 612.2)]; b.extrude(K, low, 22.8, 'fuelblock', 'roofdark')
LANDMARKS = [
    dict(id='trolley_halls', name='Trolley Square, Pottery Barn, Williams Sonoma and West Elm', at=(-258., 706.), ground=1291 + 19.2, fn=lifted(halls, 19.2), flood=(1., .80, .55), refs=[(-250, 705, 1310.2), (-300, 705, 1310.2), (-216, 680, 1310.6), (-250, 652, 1311.2)],
         skip=[41527684, 593162378], outline=[rect(-279, 716.6, -210.5, 760.5), rect(-310.6, 657.3, -221.3, 694.6)]),
    dict(id='trolley_row', name='Trolley Square, shops on 600 East', at=(-299., 780.), ground=1291 + 15.2, fn=lifted(row, 15.2), flood=(1., .84, .62), refs=[(-284, 740, 1310.2), (-284, 780, 1310.2), (-284, 830, 1310.2), (-302, 709, 1310.1)],
         skip=[593161684, 1363646119], outline=[rect(-310.4, 716.6, -287, 784.7), rect(-310.4, 787.5, -286.9, 855.4)]),
    dict(id='trolley_market', name='Trolley Square, Whole Foods Market and the arch', at=(-166., 704.), ground=1291 + 19.9, fn=lifted(market, 19.9), flood=(1., .84, .62), refs=[(-203, 700, 1310.9), (-165, 653, 1312.), (-126, 740, 1311.8), (-165, 759, 1311.5)],
         skip=[143647428], outline=[rect(-198.6, 658.3, -133.5, 755.6), rect(-197.5, 757.9, -185.7, 760.5)]),
    dict(id='trolley_tower', name='Trolley Square water tower', at=(-128.7, 744.1), ground=1291 + 20.7, fn=lifted(tower, 20.7), flood=(1., .30, .20), refs=[(-128.7, 737, 1311.7), (-124, 744, 1311.7)], outline=rect(-133.2, 739.6, -124.2, 748.6)),
    dict(id='smiths_marketplace', name="Smith's Marketplace", at=(-442., 540.), ground=1291 + 14.2, fn=lifted(smiths, 14.2), flood=(1., .84, .62), refs=[(-442, 599, 1306.1), (-396, 540, 1312.3), (-430, 480, 1312.2), (-488, 570, 1306.2), (-556, 500, 1307.3), (-458, 461, 1311.6)],
         skip=[595951295, 708595739], outline=[rect(-485.4, 482., -399., 596.5), rect(-551.4, 455.1, -488.2, 527.), rect(-427.5, 417.4, -425.9, 421.), rect(-477.4, 464.5, -439.6, 482.)]),
    dict(id='smiths_fuel', name="Smith's Fuel Center", at=(-295., 599.), ground=1291 + 19.6, fn=lifted(fuel, 19.6), flood=(1., .92, .8), refs=[(-295, 583, 1311.), (-281, 595, 1311.), (-296, 614, 1311.)],
         skip=[347014377, 347014375], outline=[rect(-296.3, 587.7, -283.6, 601.), rect(-305.3, 593.7, -289.8, 609.), [(-303.5, 606.8), (-301.5, 608.8), (-306.7, 614.2), (-308.8, 612.2)]])]
