# Orrin G. Hatch US Courthouse, 2014: a cube of glass behind aluminium fins, dark slots let into its upper edge
from kit import *
mat('mossfin', (.46, .465, .455), .38, 'none', 4., metal=.35, grime=.1); mat('mosspanel', (.42, .425, .415), .4, 'metal', 3., course=2.1, block=2.4, joint=.03, js=.4, metal=.3, grime=.1); mat('mossback', (.22, .23, .235), .4, 'none', 4., metal=.2); mat('mossdark', (.035, .034, .034), .35, 'metal', 2.)
def moss(b):
    P, D = 'mosspanel', 'mossdark'; b.m = P; b.small = .7; b.floodf = lambda x, y, z, n: .3 * math.exp(-y / 14.); x0, x1, z0, z1 = -1971.2, -1914.8, 297.8, 352.8; H = 64.3; N = 15; F = H / N
    G = Pat(1.24, F, .02, 1.22, .25, F - .12, .05, 0, 1, 1, fw=.03, frame=(.3, .31, .31), room=0, glass=(.46, .50, .52), mirror=.34, lit=.22, cool=.45, blinds=.25)
    slots = (3.9, 20.7, 45.4); sh = 3.4 * F
    for d in 'wsen':
        w = b.side(x0, z0, x1, z1, d); L = w.L; w.face(0, L, 0, H, 0, 'mossback', G, None, N)
        n = round(L / .62); p = L / n; hide = [(u - .9, u + .9) for u in slots]
        if b.lod: [w.face(k * L / 28, k * L / 28 + .5, 0, H, .3, 'mossfin') for k in range(28)]
        else:
            for k in range(n + 1):
                u = min(max(k * p, .03), L - .03); top = H - sh if any(a < u < c for a, c in hide) else H
                for s in (-1, 1): w.quad([(u + s * .03, 0, 0), (u + s * .03, 0, .38), (u + s * .03, top, .38), (u + s * .03, top, 0)], w.N(s, 0, 0), 'mossfin', None, None, [.55, 1., 1., .55])
                w.face(u - .03, u + .03, 0, top, .38, 'mossfin')
            for j in range(1, N + 1): w.box(0, L, j * F - .06, j * F + .06, .02, .30, 'mossback')
        for u in slots:                                                      # the hooded slots
            w.box(u - 1.1, u + 1.1, H - sh, H + .25, 0, 1.0, D, always=True, pat=Pat(2.2, sh + .25, .15, 2.05, .3, sh - .1, .25, 0, 1, 4, room=0, glass=(.5, .55, .58), mirror=.3, lit=.5, frame=(.03, .03, .03)))
        w.quad([(0, H, .38), (L, H, .38), (L, H, -.8), (0, H, -.8)], (0, 1, 0), 'mossfin')
        if d == 's': w.box(29.6, 33.4, 7.4, 12.6, 0, .9, D, always=True, pat=Pat(3.8, 5.2, .35, 3.45, .35, 4.85, .2, 0, 2, 2, room=3, glass=(.6, .6, .55), mirror=.2, lit=1.))
    r = rect(x0 + .8, z0 + .8, x1 - .8, z1 - .8); b.top(r, 58.4, 'roofwhite'); [w.quad([(0, 58.4, 0), (w.L, 58.4, 0), (w.L, H, 0), (0, H, 0)], w.N(0, 0, -1), P) for w in b.walls(r)]
    b.extrude(rect(-1965, 314, -1921, 340), 58.4, 63.9, P, 'roofwhite'); b.extrude(rect(-1951, 299.5, -1937, 313), 58.4, 65.7, P, 'machine')
    b.extrude(rect(-1977.4, 341.4, x0, 350.6), 0, 12.2, P, P)                 # the entrance hall on West Temple's side
    w = b.side(-1977.4, 341.4, x0, 350.6, 'w'); w.face(0, 2.6, 0, 12.0, .03, D, Pat(2.6, 3., .05, 2.55, .05, 2.95, .05, 0, 1, 1, room=3, glass=(.4, .4, .4), mirror=.2, lit=.8), 1, 4); w = b.side(-1977.4, 341.4, x0, 350.6, 'n'); w.face(.2, w.L - .1, 0, 11.6, .03, D, Pat(2., 3., .05, 1.95, .05, 2.95, .05, 0, 1, 1, room=3, glass=(.4, .4, .4), mirror=.2, lit=.8))
LANDMARKS = [dict(id='moss_courthouse', name='Orrin G. Hatch United States Courthouse', at=(-1943., 325.), ground=1299.6, fn=moss, flood=(.9, .95, 1.), refs=[(-1985, 325, 1299.6)], outline=rect(-1970, 299, -1916, 352))]
