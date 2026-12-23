# American Towers, 1982: two cream concrete slabs with bands of smoked glass and dark sloping penthouses
from kit import *
mat('amcream', (.325, .30, .25), .8, 'concrete', 3., course=2.86, block=4.5, joint=.025, js=.25, grime=.4); mat('ambronze', (.045, .04, .038), .4, 'metal', 3., course=30., block=1.5, joint=.04, js=.3)
def american(b):
    C, D = 'amcream', 'ambronze'; b.m = C; b.small = .7; b.floodf = lambda x, y, z, n: .25 * math.exp(-y / 8.); N = 24; Y = 7.0; F = (74.0 - Y) / N; K = dict(glass=(.30, .29, .29), mirror=.20, frame=(.05, .045, .04), fw=.06, lit=.30, cool=.15, blinds=.55, room=1)
    band = Pat(1.55, F, .03, 1.52, .8, F - .12, .12, 0, 1, 1, **K); wide = Pat(1.55, F, .03, 1.52, .75, F - .08, .12, 0, 1, 1, **K)
    foot = Pat(4.4, Y, .5, 3.9, .3, 5.4, .6, 0, 2, 2, room=3, lit=.5, cool=.1, glass=(.4, .38, .36), mirror=.15, frame=(.06, .05, .045))
    S = [(-1905.4, 131.9), (-1905.5, 109.8), (-1871.6, 99.2), (-1858.8, 99.1), (-1858.8, 132.)]; T = [(-1909.2, 67.9), (-1909.2, 45.6), (-1862.3, 45.4), (-1862.5, 78.1), (-1874.9, 78.1)]
    for P, pent in ((S, (-1880., 100., -1859.2, 131.4)), (T, (-1883., 46., -1863., 77.4))):
        for w in b.walls(P):
            L = w.L; e = 2.6 if L > 20 else 1.6; ew = abs(w.n[0]) > .9
            w.face(0, L, 0, Y, 0, C, foot); w.face(0, e, Y, 74., 0, C); w.face(L - e, L, Y, 74., 0, C); w.face(e, L - e, Y, 74., 0, C, wide if w.n[0] > .9 else band, None, N); w.face(0, L, 74., 75.4, 0, C)
            w.box(0, L, Y - .9, Y, 0, .35, C)
            if ew and not b.lod: w.box(L / 2 - .5, L / 2 + .5, Y, 75.4, 0, .25, C)
        b.top(P, 74.9, 'roofwhite'); b.parapet(P, 74.9, .5, .3, C)
        x0, z0, x1, z1 = pent                                                # the dark hipped crown over the eastern half, the lift house through it
        b.frustum(rect(x0, z0, x1, z1), 75.0, rect(x0 + 1.6, z0 + 1.6, x1 - 1.6, z1 - 1.6), 80.2, D, D); b.extrude(rect(x0 + 2.4, z0 + 6, x0 + 11, z1 - 6), 80.2, 85.2, C, 'roof')
    b.box(-1895, 74.9, 119, 12, 2.7, 9, C, 'roof'); b.box(-1898, 74.9, 57, 9, 3., 9, C, 'roof')
    base = [(-1905.5, 109.8), (-1871.6, 99.2), (-1858.8, 99.1), (-1858.9, 37.6), (-1867.3, 37.6), (-1869.3, 39.9), (-1869.3, 45.4), (-1862.3, 45.4), (-1862.5, 78.1), (-1874.9, 78.1), (-1909.2, 67.9), (-1909.1, 72.2), (-1893.6, 77.2), (-1893.7, 101.1), (-1905.5, 104.9)]
    b.extrude(base, 0, 9.3, C, 'roof', Pat(4.4, 9.3, .5, 3.9, .3, 6.2, .5, 0, 2, 2, room=3, lit=.5, cool=.1, glass=(.4, .38, .36), mirror=.15, frame=(.06, .05, .045)), 1)
    b.extrude(rect(-1870, 85, -1859.2, 96), 9.3, 12.7, C, 'roof')
LANDMARKS = []        # the id american_towers is built in downtown_gaps.py now
