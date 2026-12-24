# The east side between 100 South and 600 South, 700 East to 800 East, and South Temple at 800 East: buildings a street observer named as worth a model.
# Heights and outlines from the 2023 lidar, looks from the driving videos named at each building; Y is written in metres above 1291 m, lifted() sets it on the landmark's ground.
# Faces that no video shows are left as plain walls on purpose.
import kit
from shops import *
def wall(w, u0, u1, v0, v1, hs, m, o=0., trimmat=None):
    """Wall.holes near; far away only the panes, laid on a plain wall."""
    if not w.s.lod: return w.holes(u0, u1, v0, v1, hs, m, o, trimmat)
    w.face(u0, u1, v0, v1, o, m)
    for h in hs:
        a, c = h.x - h.w / 2, h.x + h.w / 2; w.quad([(a, h.y, o + .04), (c, h.y, o + .04), (c, h.y + h.h, o + .04), (a, h.y + h.h, o + .04)], w.N(), h.back or 'dark', like(h.pane, h.w, h.h) if h.pane else None, [(0, 0), (h.w, 0), (h.w, h.h), (0, h.h)])
def win(w, h, px=1, py=1, fw=.05, lit=.35, frame=BLK, mirror=.2, glass=(.50, .56, .60), **k): return Pat(w, h, .03, w - .03, .03, h - .03, .05, k.pop('arch', 0), px, py, fw, frame, **{**dict(room=2, glass=glass, mirror=mirror, lit=lit, cool=.35, blinds=.35), **k})
def units(b, L, y, m='machine'): [b.box(x, y, z, a, t - y, d, m) for x, z, a, d, t in L]
# ---------------------------------------------------------------- Trolley Corners, 515 South 700 East (spAurbhXXg8 34.2 to 34.8 s, KdmJR_MbSto 748 s)
mat('tcbrick', lin('#a5695a'), .88, 'brick', 1.2, grime=.2); mat('tcdark', lin('#8a4336'), .88, 'brick', 1.2, grime=.25); mat('tccap', lin('#d2c6b2'), .8, 'none', 3., grime=.3); mat('tcskirt', lin('#77828c'), .5, 'metal', 2., grime=.2); mat('tcgreen', lin('#7fae9a'), .6, 'none', 3.); mat('tcboard', lin('#dfe3df'), .6, 'none', 3.); mat('tcblue', lin('#2f7fd0'), .5, 'none', 3.); mat('tcred', lin('#7c2520'), .8, 'none', 3.); mat('tctan', lin('#b98a70'), .9, 'brick', 1.2, grime=.2); mat('tcwhite', (.75, .77, .80), .5, 'none', 3.)
def corners(b):
    b.m = 'tcbrick'; b.small = .5; b.floodf = lambda x, y, z, n: .3 * max(0., 1 - max(0., y - 22.) / 9.); B, D, S, K = 'tcbrick', 'tcdark', 'tccap', 'tsblack'; x0, x1, z0, z1 = -63.8, -13.7, 660.1, 728.2; low, R, T = 20.6, 34.45, 35.1; Q = rect(x0, z0, x1, z1)
    W2 = win(1.3, 1.6, 2, 3); S2 = win(1.75, 1.5, 2, 2)
    for d in 'nesw':
        w = b.side(x0, z0, x1, z1, d); L = w.L; hs = []; flat = []
        if d == 'w':
            n = 14; q = L / n; c = lambda k: (k + .5) * q
            for k in range(n):
                hs += [Hole(c(k) + s * .93, 31.75, 1.3, 1.6, 0, .16, W2, B) for s in (-1, 1)]
                if k < 3: hs.append(Hole(c(k), 24.3, 3.9, 5.9, 0, .25, win(3.9, 5.9, 4, 5, lit=.7, room=3), K))
                else: hs += [Hole(c(k) + s * .93, 28.35, 1.3, 1.6, 0, .16, W2, B) for s in (-1, 1)] + [Hole(c(k), 23.3, 3.7, 3.3, 2, .5, shop(3.7, 3.3, 4, 2, lit=.9, mirror=.1), D, seg=6)]
            wall(w, 0, L, low, T, hs, B)
        elif d == 's':
            n = 10; q = L / n; c = lambda k: (k + .5) * q; hs = [Hole(c(k) + s * 1.08, y, 1.75, 1.5, 0, .16, S2, B) for k in range(n) for s in (-1, 1) for y in (24.95, 28.4, 31.8)]; wall(w, 0, L, low, T, hs, B)
        else: w.face(0, L, low, T, 0, B)                                     # north and east: not seen
        w.box(0, L, 34.05, 34.95, 0, .1, B, always=False); w.box(0, L, 33.9, 34.05, 0, .05, B); w.box(-.12, L + .12, 34.95, T + .02, -.3, .16, S, always=True)
        if d in 'ws' and not b.lod:
            for h in hs:
                if h.h < 2: w.box(h.x - h.w / 2 - .1, h.x + h.w / 2 + .1, h.y + h.h, h.y + h.h + .2, 0, .04, S); w.box(h.x - h.w / 2 - .06, h.x + h.w / 2 + .06, h.y - .13, h.y, 0, .07, S)
                elif h.y > 24: w.box(h.x - h.w / 2 - .15, h.x + h.w / 2 + .15, h.y + h.h, h.y + h.h + .28, 0, .05, S)
            for k in range(1, n): w.box(k * q - .2, k * q + .2, low, 33.9, 0, .09, B); w.box(k * q - .05, k * q + .05, 24.5, 33.9, .09, .16, 'tcdark' if d == 'w' else S)
        if d == 'w':
            if not b.lod:
                for k in range(3, n): w.box(c(k) - 1.95, c(k) + 1.95, 26.62, 26.9, 0, .05, S)
                for k in (6, 7, 8, 12): w.slope(c(k) - 1.9, c(k) + 1.9, 25.7, 26.8, .02, 1.4, 'tcred')
        if d == 's' and not b.lod: w.text('EOS', 2.0, 34.1, .62, .1, .2, 'tcblue'); w.text('FITNESS', 5.0, 34.1, .62, .1, .2, 'tcwhite')
    # roofs: the flat outer ring, a sloping metal skirt, the raised middle with its many small units
    I = rect(-49.3, 682.6, -16.5, 713.8); O = rect(-52., 680., -13.8, 716.3); b.top(Q, R, 'roofwhite'); b.parapet(Q, R, T - R, .3, S); b.frustum(O, 34.9, I, 36.75, 'tcskirt'); b.extrude(I, 36.7, 38.75, 'tcskirt', None); b.top(I, 38.25, 'roof'); b.parapet(I, 38.25, .5, .25, S)
    P = rect(-16.6, 690., -11.4, 706.); b.extrude(P, low, 38.75, B, 'roof'); b.parapet(P, 38.75, .01, .25, S)
    units(b, [(-29.2, 687.2, 1.5, 2.5, 39.5), (-33.2, 687.8, 2.2, 2.2, 39.7), (-25.8, 688.2, 2.3, 1.4, 39.3), (-19.8, 689.5, 2.2, 1.8, 39.5), (-43.5, 691.0, 3.9, 2.9, 40.0), (-19.0, 696.8, 1.8, 2.3, 40.0), (-34.5, 701.0, 1.9, 2.9, 39.8), (-40.8, 704.5, 2.2, 2.7, 39.7), (-19.8, 706.5, 2.4, 1.9, 39.4), (-25.8, 708.0, 2.2, 1.8, 39.3), (-33.2, 709.0, 2.3, 2.7, 39.6), (-29.8, 709.0, 2.3, 2.7, 39.7)], 38.25)
    units(b, [(-33.2, 664.2, 3.3, 2.4, 36.3), (-43.5, 670.8, 7.1, 3.1, 36.7), (-19.2, 676.0, 3.1, 3.5, 37.0), (-58.8, 685.0, 3.0, 3.4, 36.5), (-54., 708., 1.6, 4., 35.9), (-46.4, 718.3, 7.6, 2.2, 36.9), (-42.4, 720.8, 1.4, 5., 36.6), (-35.0, 724.5, 3.8, 2.8, 36.4), (-50.8, 725.2, 3.1, 1.3, 35.8)], R)
    b.bar((-58.8, 36., 667.6), (-53.6, 36., 680.0), .4, 'dark'); b.bar((-54.4, 36., 716.2), (-50.4, 36., 719.6), .4, 'dark')            # the dark duct that runs up to the skirt
    # the terrace on 700 East: pale brick wall, black railing, the black steel pergola with its roof falling to the street and the curved canopy at the south end
    xf = -68.2
    for a, c in ((686., 704.8), (709.2, 725.)):
        A = rect(xf, a, x0, c); b.extrude(A, low, 23.35, 'tctan', 'slab'); w = b.side(xf, a, x0, c, 'w'); w.box(0, w.L, 23.35, 23.95, -.3, 0, 'tctan', S, always=True)
        if not b.lod: rail(b, [w.p(0, 23.9, -.15), w.p(w.L, 23.9, -.15)], .75, .25)
        b.quad([(xf - .3, 27.35, a), (x0, 27.95, a), (x0, 27.95, c), (xf - .3, 27.35, c)], (-.15, .99, 0), K); b.quad([(xf - .3, 27.2, a), (x0, 27.8, a), (x0, 27.8, c), (xf - .3, 27.2, c)], (.15, -.99, 0), K)
        for f in 'nsw': w = b.side(xf - .3, a, x0, c, f); w.face(0, w.L, 27.1, 27.4, 0, K) if f == 'w' else w.quad([(0, 27.2, 0), (w.L, 27.2, 0), (w.L, 27.95, 0), (0, 27.4, 0)], w.N(), K)
        if not b.lod:
            n = max(1, round((c - a) / 4.9))
            for k in range(n + 1):
                z = a + .3 + (c - a - .6) * k / n; b.bar((xf + .15, 23.3, z), (xf + .15, 27.2, z), .08, K)
                for s in (-1, 1):
                    if a < z + s * 1.2 < c: b.bar((xf + .15, 26.2, z), (xf + .15, 27.15, z + s * 1.2), .04, K, 3)
    [b.box(xf + .45 + k * .45, low, 707., .45 if k < 5 else 4., 22.55 - low + k * .16, 4.4, 'slab') for k in range(3)]
    m = 5 if not b.lod else 2; zc, r = 727.2, 2.3; C = [(zc - r + 2 * r * k / (2 * m), 27.6 + 1.35 * math.sin(k / (2 * m) * math.pi)) for k in range(2 * m + 1)]
    for (za, ya), (zb, yb) in zip(C, C[1:]): l = math.hypot(zb - za, yb - ya); nn = (0, (zb - za) / l, -(yb - ya) / l); b.quad([(xf - 1.8, ya, za), (x0 - .2, ya, za), (x0 - .2, yb, zb), (xf - 1.8, yb, zb)], nn, K); b.quad([(xf - 1.8, ya - .12, za), (x0 - .2, ya - .12, za), (x0 - .2, yb - .12, zb), (xf - 1.8, yb - .12, zb)], tuple(-v for v in nn), K); b.quad([(xf - 1.8, ya - .3, za), (xf - 1.8, yb - .3, zb), (xf - 1.8, yb, zb), (xf - 1.8, ya, za)], (-1, 0, 0), K)
    if not b.lod: [b.bar((xf - 1.5, 21., z), (xf - 1.5, 27.7, z), .08, K) for z in (zc - 2., zc + 2.)]
    # the board over the north end of the pergola; the names of the tenants on its white half could not be read
    X, za, zb = -67.0, 683.2, 689.6; b.box(X, 28.0, (za + zb) / 2, .5, 3.3, zb - za, K, bottom=True); w = b.side(X - .25, za, X + .25, zb, 'w'); w.face(.1, w.L - .1, 28.1, 29.75, .02, 'tcboard'); w.face(.1, w.L - .1, 29.75, 31.2, .02, 'tcgreen')
    for z in (za + .8, zb - .8): b.bar((X, 21., z), (X, 28.1, z), .1, K)
    if not b.lod: w.text('TROLLEY CORNERS', w.L / 2, 30.3, .37, .02, .06, 'tscream', 'DejaVu Serif')

LANDMARKS = [
    dict(id='trolley_corners', name='Trolley Corners', at=(-38.7, 694.), ground=1291 + 21.6, fn=lifted(corners, 21.6), flood=(1., .84, .62), refs=[(-72, 670, 1313.8), (-72, 720, 1313.1), (-40, 733, 1314.1), (-40, 655, 1315.1)], skip=[230133811], outline=[rect(-63.8, 660.1, -13.7, 728.2)]),
]
