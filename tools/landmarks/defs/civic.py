# Matheson Courthouse, Kingsbury Hall, John R. Park Building
from kit import *
mat('court', (.44, .43, .405), .8, 'concrete', 3., course=1.35, block=2.0, joint=.045, js=.4, grime=.3, alt=(.42, .41, .385), var=.35); mat('courtband', (.30, .295, .285), .75, 'concrete', 3., grime=.3); mat('courtred', (.22, .135, .105), .8, 'concrete', 3., course=.15, block=2.); mat('domegrey', (.13, .135, .14), .55, 'metal', 2.4, metal=.3)
CG = dict(glass=(.42, .72, .68), mirror=.16, lit=.12, cool=.4, blinds=.3, frame=(.30, .31, .31), fw=.07)

def matheson(b):
    """White precast and green glass; a columned rotunda under a low dome looks across State Street."""
    C, D = 'court', 'courtband'; b.m = C; b.small = .5; b.floodf = lambda x, y, z, n: .4 * math.exp(-y / 12.) + .06
    glassy = lambda room=0, lit=.2, h=3.85: Pat(2.2, h, .05, 2.15, .05, h - .05, .04, 0, 1, 2, .07, (.33, .34, .34), room, (.42, .72, .68), .17, lit=lit, cool=.4)
    def bands(w, ys, a=0., e=None):
        e = w.L if e is None else e
        for y in ys: w.box(a, e, y - .8, y, 0, .28, D, shade=C); w.box(a, e, y, y + .22, 0, .45, C); w.dentils(a, e, y - 1.05, y - .8, 0, .2, 1.1, .3, 'dark')
    storeys = lambda n, H, ww=2.1: [(0, 1.2, 0), (1.2, 4.6, n, 1.9, .8, 1.8, 0, 2, 1), (4.6, 6.2, 0), (6.2, 10., n, ww, .3, 3.0, 0, 2, 2), (10., 13.8, n, ww, .3, 3.0, 0, 2, 2), (13.8, 18., n, ww, .3, 3.0, 0, 2, 2), (18., 18.6, 0), (18.6, H - 1.6, n, 1.9, .3, 2.2, 0, 2, 2), (H - 1.6, H, 0)]
    def wing(w, n, H, c0=0., c1=0., col=()):
        """Small lights in the foot, three storeys, a band, the top storey; glass at the corners."""
        L = w.L; a, e = c0, L - c1; rows(w, storeys(n, H), C, a, e, base=CG)
        for x0, x1 in ((0, c0), (L - c1, L)):
            if x1 - x0 > .5: w.face(x0, x1, 0, 5.6, 0, C); w.face(x0, x1, 5.6, 17.2, .15, 'dark', glassy()); w.face(x0, x1, 17.2, H, 0, C)
        bands(w, (5.4, 18.3, H - .2)); p = (e - a) / n
        for k in col: w.column(a + k * p, 6., 17.2, .55, .1, C, 12, .5)
    E, M = 24.4, 30.0
    for z0, z1, q in ((437.4, 479., 1), (550.4, 592., -1)):
        wing(b.side(-1608.8, z0, -1577.9, z1, 'e'), 11, E, 3.2, 3.2, (1, 2) if q < 0 else (9, 10)); wing(b.side(-1608.8, z0, -1577.9, z1, 'w'), 10, E, 0, 3.2); wing(b.side(-1608.8, z0, -1577.9, z1, 'n' if q > 0 else 's'), 7, E, 2.6, 2.6, (2, 3, 4, 5))
        r = rect(-1608.8, z0, -1577.9, z1); b.top(r, 23.4, 'roofwhite'); b.extrude(rect(-1597.5, z0 + 12 if q > 0 else z0, -1587, z1 if q > 0 else z1 - 12), 23.4, 25.2, C, 'roofwhite'); b.parapet(r, 23.4, E + .2 - 23.4, .4, C)
    for z0, z1 in ((479., 503.), (526.6, 550.4)):                             # the middle block either side of the rotunda
        w = b.side(-1616.6, z0, -1573.6, z1, 'e'); L = w.L; a, e = 4.4, L - 4.4; p = (e - a) / 3
        w.face(0, a, 0, M, 0, C); w.face(e, L, 0, M, 0, C); rows(w, storeys(3, 18.8, 3.4)[:6] + [(18., 18.8, 0), (18.8, 23.2, 3, 3.4, .6, 3.2, 0, 2, 2), (23.2, M, 0)], C, a, e, base=CG); bands(w, (5.4, 18.3, M - .2))
        for k in (1, 2): w.column(a + k * p, 6., 17.2, .55, .1, C, 12, .5); w.column(a + k * p, 18.9, 22.8, .45, .1, C, 10, .42)
        for k in range(3):
            u = a + (k + .5) * p; w.box(u - 1.0, u + 1.0, 24.8, 26.8, 0, .06, D)
            if not b.lod: [b.bar(w.p(u - .9, 24.9 + s * 1.8, .1), w.p(u + .9, 26.7 - s * 1.8, .1), .06, 'dark') for s in (0, 1)]
    g = b.wall((-1573.6, 503.), (-1573.6, 526.6)); g.face(0, g.L, 0, 27., -2.5, 'dark', glassy(3, .6)); g.face(0, g.L, 27., M, -2.5, C); g.quad([(0, M, 0), (g.L, M, 0), (g.L, M, -3), (0, M, -3)], (0, 1, 0), C)
    for d in 'nsw': w = b.side(-1616.6, 479, -1573.6, 550.4, d); rows(w, [(0, 24, 0), (24., 28.6, 9 if d != 'w' else 14, 2.0, 1.4, 2., 0, 2, 1), (28.6, M, 0)], C, base=CG); bands(w, (M - .2,))
    r = rect(-1616.6, 479, -1573.6, 550.4); b.top(r, M - .9, 'roofwhite'); b.parapet(r, M - .9, .95, .4, C)
    wr = [(-1616.6, 485.2), (-1616.6, 544.1), (-1654.9, 544.1), (-1653.3, 527.), (-1652.7, 515.), (-1653.3, 502.), (-1655., 485.2)]
    for w in b.walls(wr):
        if abs(w.n[0] - 1) < .01: continue
        rows(w, storeys(max(2, round(w.L / 3.9)), 19.6)[:6] + [(18., 19.6, 0)], C, base=CG); bands(w, (5.4, 19.4))
    b.top(wr, 18.9, 'roofwhite'); b.extrude(rect(-1645.5, 491.8, -1616.6, 537.4), 18.9, 24., C, 'roofwhite', Pat(3.9, 5.1, .9, 3., 1.2, 3.6, .35, 0, 2, 2, **CG), 1); b.extrude(rect(-1639, 511, -1628, 519), 23, 27.5, C, 'roofwhite')
    X, Z = -1577., 514.6; full = 2 * math.pi; ring = lambda pr, m, s=40, pat=None: b.lathe(X, Z, pr, m, s if not b.lod else 14, pat=pat); bw = 9.4 * full / 32
    ring([(9.4, 1.0), (9.4, 17.2)], 'dark', 32, Pat(bw, 4.05, .04, bw - .04, .05, 4.0, .04, 0, 1, 2, .06, (.33, .34, .34), 3, (.42, .72, .68), .16, lit=.9, cool=.2)); ring([(9.4, 18.8), (9.4, 27.4)], 'dark', 32, Pat(bw, 4.3, .04, bw - .04, .05, 4.25, .04, 0, 1, 2, .06, (.33, .34, .34), 3, (.42, .72, .68), .16, lit=.9, cool=.2))
    ring([(9.0, 17.1), (11.2, 17.1), (11.2, 17.5), (10.7, 17.7), (10.7, 18.9), (11.3, 19.1), (11.3, 19.4), (9.4, 19.4)], C); ring([(9.0, 27.2), (11.2, 27.2), (11.2, 27.6), (10.7, 27.8), (10.7, 28.8), (11.1, 29.), (11.1, 29.2), (10.5, 29.2)], D); bw = 10.5 * full / 24; ring([(10.5, 29.2), (10.5, 31.4)], C, 24, Pat(bw, 2.2, .75, 2.0, .45, 1.75, .5, 0, 1, 1, .0, room=2, glass=(.1, .1, .1), mirror=.04, lit=.3)); ring([(10.5, 31.2), (11., 31.4), (11., 32.4), (11.5, 32.7), (11.5, 33.2), (9.8, 33.3)], C); ring([(9.8, 33.2), (9.3, 34.6), (7.8, 35.8), (5.2, 36.7), (2.6, 37.1), (0, 37.2)], 'domegrey', 24)
    for k in range(14):
        a = (k + .5) * full / 14; x, z = X + math.cos(a) * 10.4, Z + math.sin(a) * 10.4
        for y0, y1, r in ((2.4, 17.1, .68), (19.4, 27.2, .55)): b.lathe(x, z, [(r, y0), (r * .92, y1)], C, 12)
        b.lathe(x, z, [(.95, 1.0), (.95, 2.0), (.68, 2.4)], 'dark', 12)
    b.lathe(X, Z, [(13.5, 0), (13.5, .33), (13., .33), (13., .66), (12.5, .66), (12.5, 1.0), (0.1, 1.0)], 'courtred', 32)
    if not b.lod:                                                            # the name round the ring
        for k, ch in enumerate('MATHESON  COURTHOUSE'):
            if ch != ' ': a = .62 - k * .066; x, z = X + math.cos(a) * 10.74, Z + math.sin(a) * 10.74; t = (math.sin(a), -math.cos(a)); w = b.wall((x + t[0], z + t[1]), (x - t[0], z - t[1])); w.text(ch, w.L / 2, 18.0, .62, 0, .03, 'courtband')

# ---------------------------------------------------------------- University of Utah
mat('eggshell', (.30, .243, .165), .8, 'plaster', 2.6, course=.62, block=1.5, joint=.022, js=.4, grime=.35, alt=(.27, .215, .145), var=.35); mat('oolite', (.42, .375, .285), .8, 'plaster', 2.6, course=.6, block=1.5, joint=.02, js=.35, grime=.35, alt=(.39, .345, .255), var=.35); mat('granitegrey', (.28, .28, .275), .8, 'concrete', 2., course=.6, block=1.4, joint=.02, js=.35, alt=(.25, .25, .245), var=.4); mat('redstep', (.20, .10, .075), .85, 'concrete', 2., course=.16, block=1.6, joint=.02, js=.4)
mat('fly', (.33, .30, .26), .85, 'concrete', 3., course=1.2, block=2.4, joint=.02, js=.25); mat('banner', (.02, .035, .055), .9, 'none', 4.); mat('banner2', (.045, .035, .025), .9, 'none', 4.); mat('shinglegrey', (.17, .152, .13), .9, 'slate', 2.6)
def kingsbury(b):
    E = 'eggshell'; b.m = E; b.small = .45; b.floodf = lambda x, y, z, n: .5 * math.exp(-max(y - 3, 0) / 9.) + .1; F = 2.9; K = dict(glass=(.62, .7, .7), mirror=.12, lit=.4, cool=.1, blinds=.2, frame=(.13, .15, .13))
    x0, x1, zs, cx, pz = 1590.4, 1621.3, -197., 1606., -191.6
    for d in 'ewn': w = b.side(x0, -228.3, x1, zs, d); rows(w, [(-1.5, F + .4, 0), (F + .4, F + 4.4, 6, 1.6, .6, 2.6, 0, 2, 2), (F + 4.4, 15.4, 6, 1.6, .9, 3.4, 0, 2, 3)], E, base=K); w.box(0, w.L, 13.1, 13.9, 0, .7, E); w.dentils(0, w.L, 12.8, 13.1, 0, .4, .6, .5, E)
    b.gableroof(x0, -228.3, x1, zs, 15.3, 1., 'z', 'roofwhite', None, 0, False); s = b.side(x0, -228.3, x1, zs, 's'); s.face(0, s.L, 0, 15.4, 0, E)
    for a, c, z, h in ((x0, x0 + 3.9, -193.4, 11.2), (x1 - 3.9, x1, -193.4, 11.2)):       # stepped wings
        for w in b.walls(rect(a, zs, c, z)): w.face(0, w.L, 0, h, 0, E, Pat(3.9, h, 1.2, 2.7, 4.6, 7.4, .3, 0, 2, 3, **K) if w.n[1] > .5 else None, 1, 1); w.box(0, w.L, h - .5, h, 0, .15, E)
        b.top(rect(a, zs, c, z), h, 'roof')
    a, c = x0 + 3.9, x1 - 3.9; r = rect(a, zs, c, pz)                         # the temple front: four columns in antis
    for w in b.walls(r):
        if w.n[1] < .5: w.face(0, w.L, 0, 15.6, 0, E); continue
        L = w.L; m = L / 2; H = Hole(m, F, 12.6, 9.2, 0, 2.6, None, mat=E); w.holes(0, L, 0, 12.6, [H], E); w.face(m - 6.3, m + 6.3, F, F + 9.2, -2.6, E, Pat(4.2, 9.2, 1.0, 3.2, 4.9, 7.2, .25, 0, 2, 2, **K), 3, 1, .8)
        for k in range(3): u = m + (k - 1) * 4.2; w.box(u - 1.2, u + 1.2, F, F + 3.4, -2.6, -2.35, 'bronze', pat=Pat(2.4, 3.4, .15, 2.25, 0, 2.9, .1, 0, 2, 2, .1, (.25, .17, .08), 3, (.6, .5, .4), .1, lit=.9, cool=0)); b.lod or w.gable(u - 1.4, u + 1.4, F + 3.4, .7, -2.3, E)
        for k in range(4): w.column(m + (k - 1.5) * 4.2, F, F + 9.2, .62, -.75, E, 14, .54)
        for q in (-1, 1): u = m + q * (m - 2.4); w.box(u - .9, u + .9, F + .3, F + 1.6, -.1, .03, 'dark'); w.box(u - 1.45, u + 1.45, F + 2.6, F + 8.6, .1, .16, 'banner' if q < 0 else 'banner2')
        w.text('KINGSBURY  HALL', m, 12.95, .62, 0, .05, 'dark'); w.box(0, L, 12.2, 12.35, 0, .12, E); w.face(0, L, 12.6, 15.6, 0, E); w.dentils(0, L, 13.75, 14.05, 0, .55, .75, .5, E)
    b.moulding(r, 14.05, [(0, 0), (.85, 0), (.85, .3), (.95, .45), (0, .55)], E); b.top(r, 14.6, 'roof'); up = rect(a + 1.1, zs, c - 1.1, pz - .9); b.extrude(up, 14.5, 17., E, 'roofwhite'); b.moulding(up, 16.6, [(0, 0), (.2, .1), (.2, .4), (0, .45)], E)
    if not b.lod: [b.lathe(a + 1.6 + k * (c - a - 3.2) / 5, pz - 1., [(.3, 17.), (.42, 17.2), (.15, 17.5), (0, 17.75)], E, 6) for k in range(6)]
    fly = [(1587.2, -244.6), (1592, -245), (1600, -246), (1606, -246.2), (1612, -246), (1620, -245), (1624.8, -244.6), (1624.8, -228.3), (1620, -227.6), (1612, -226.9), (1606, -226.7), (1600, -226.9), (1592, -227.6), (1587.2, -228.3)]; b.extrude(fly, 0, 28.6, 'fly', 'roofwhite'); b.moulding(fly, 27.6, [(0, 0), (.25, .2), (.25, 1.), (0, 1.1)], 'fly'); b.extrude([(1582.8, -257.5), (1590, -257.6), (1606.9, -249.9), (1611.3, -252.6), (1618.8, -255.8), (1626, -255.8), (1629.1, -255), (1629.2, -228.3), (1582.8, -228.3)], 0, 8.1, E, 'roof')
    if not b.lod: w = b.wall((1619.9, -226.8), (1592.1, -226.8)); [w.box(k * 4.65, k * 4.65 + 4., 23.4, 26.6, -.4, .25, 'fly') for k in range(6)]
    b.box(cx, -3, -189.6, 13.2, F + 3, 4.4, 'granitegrey', 'granitegrey'); [b.box(cx, -2, -187.2 + k * .38, 13.4, F + 2 - (k + 1) * F / 17, .42, 'redstep') for k in range(16)]
    for q in (-1, 1):
        b.box(cx + q * 13.4, -4, -188.6, 13.4, F + 4, 6.4, 'granitegrey', 'granitegrey'); b.box(cx + q * 7.1, -3, -184., 1., 5.4, 7., 'granitegrey')
        if not b.lod: [b.box(cx + q * 13.4, F + y, -185.6, 13.4, .08, .08, 'verdigris') for y in (.35, .7, 1.05)]

def park(b):
    O, GG = 'oolite', 'granitegrey'; b.m = O; b.small = .45; b.floodf = lambda x, y, z, n: .75 * math.exp(-max(y - 2, 0) / 11.) + .12; K = dict(glass=(.5, .62, .74), mirror=.15, lit=.4, cool=.15, blinds=.3, frame=(.06, .075, .06), fw=.09)
    x0, x1, z0, z1 = 1774.8, 1797.2, -124.6, -57.2; F, T, zc, XF = 3.1, 15.6, -90.9, 1769.2
    lay = lambda n: [(0, F, n, 1.0, 1.1, 1.2, 0, 1, 1, dict(mat=GG)), (F, 8.0, n, 1.5, 1.2, 2.5, 0, 1, 1), (8.0, 13.2, n, 2.0, .7, 3.9, 0, 3, 5), (13.2, T, 0)]
    for d in 'ewns':
        w = b.side(x0, z0, x1, z1, d); L = w.L; n = 22 if d in 'ew' else 7; rows(w, lay(n), O, base=K); w.box(0, L, F - .25, F, 0, .22, GG); w.box(0, L, 8.05, 8.35, 0, .15, O); w.box(0, L, 12.95, 13.15, 0, .15, O); w.dentils(0, L, 13.95, 14.25, 0, .4, .5, .5, O); w.box(0, L, 14.25, 14.75, 0, .75, O, shade=O, always=True)
        if not b.lod: [w.disc((k + .5) * 2.4, 13.55, .22, 0, .06, 'dark', 8) for k in range(int(L / 2.4))]
        for k in range(n + 1): u = min(max(k * L / n, .3), L - .3); w.box(u - .3, u + .3, 8.35, 12.95, 0, .14, O)
    r = rect(x0, z0, x1, z1); b.extrude(grow(r, -.5), T - 1, 18.0, O, None); b.moulding(grow(r, -.5), 17.6, [(0, 0), (.4, .15), (.4, .45), (0, .5)], O); b.gableroof(x0 + .4, z0 + .4, x1 - .4, z1 - .4, 18.05, 1.05, 'z', 'shinglegrey', O); b.top(r, 14.75, O)
    for z in (z0 + .9, z1 - 7.6):                                             # end bays with paired columns on the west
        w = b.wall((x0 - 1.6, z + 6.7), (x0 - 1.6, z)); L = w.L; w.face(0, L, 0, F, .0, GG, Pat(L, F, L / 2 - .5, L / 2 + .5, 1.1, 2.3, .3, **K), 1, 1); w.face(0, L, F, 13.2, -1.1, O, Pat(L, 10.1, L / 2 - .8, L / 2 + .8, 5.4, 9.2, .3, 0, 2, 4, **K), 1, 1, .8); w.quad([(0, F, 0), (L, F, 0), (L, F, -1.6), (0, F, -1.6)], (0, 1, 0), GG)
        [w.column(u, F, 13., .5, -.5, O, 12, .43) for u in (.65, 1.95, L - 1.95, L - .65)]; w.box(0, L, 13., 14.4, -1.6, 0, O, always=True); w.box(-.3, L + .3, 14.25, 14.8, -1.6, .75, O, always=True); w.dentils(0, L, 13.95, 14.25, 0, .4, .5, .5, O); b.box(x0 + 2.2, 14.7, z + 3.35, 7.6, 3.9, 7.4, O, 'roof'); b.box(x0 + 2.2, 18.2, z + 3.35, 8.2, .4, 8., O)
        for s in (0, 1): b.quad([(x0 - 1.6, 0, z + s * 6.7), (x0, 0, z + s * 6.7), (x0, F, z + s * 6.7), (x0 - 1.6, F, z + s * 6.7)], (0, 0, 1 if s else -1), GG)
    # portico: six Ionic columns (pairs at the ends), pediment; the stepped attic behind
    w = b.wall((XF, zc - 7.6), (XF, zc + 7.6)) if b.wall((XF, zc - 7.6), (XF, zc + 7.6)).n[0] < 0 else b.wall((XF, zc + 7.6), (XF, zc - 7.6)); L = w.L; y0 = 4.2; c = L / 2; w.box(0, 3., 0, y0, -5.6, 0, GG, always=True); w.box(L - 3., L, 0, y0, -5.6, 0, GG, always=True); w.face(3., L - 3., 0, y0, -1.4, GG); w.quad([(3, y0, 0), (L - 3, y0, 0), (L - 3, y0, -5.6), (3, y0, -5.6)], (0, 1, 0), GG)
    for u in (.75, 2.15, 5.5, L - 5.5, L - 2.15, L - .75): w.column(u, y0, 14.1, .56, -.75, O, 16, .48)
    w.box(0, L, 14.1, 15.2, -5.6, -.15, O, always=True); w.dentils(0, L, 15.2, 15.5, -.1, .3, .5, .5, O); w.box(-.4, L + .4, 15.5, 16., -5.6, .6, O, always=True); w.quad([(0, 14.09, -.2), (L, 14.09, -.2), (L, 14.09, -5.6), (0, 14.09, -5.6)], (0, -1, 0), O, ao=.6); w.gable(.6, L - .6, 16., 2.7, -.2, O)
    for s in (-1, 1): e = c + s * (c + .4); i = c + s * (c - 1.3); w.quad([(e, 16., .6), (c, 19.5, .6), (c, 19.5, -5.6), (e, 16., -5.6)], None, 'shinglegrey'); w.quad([(e, 16., .6), (c, 19.5, .6), (c, 18.8, .6), (i, 16., .6)], w.N(), O); w.quad([(c, 18.8, .6), (i, 16., .6), (i, 16., -.2), (c, 18.8, -.2)], None, O, ao=.7)
    bk = b.side(x0 - .05, zc - 5., x0 + 1, zc + 5., 'w'); bk.face(0, 10., y0, 13.9, .05, O, Pat(10 / 3, 9.7, .8, 2.55, 5.0, 8.9, .3, 0, 2, 4, **K), 3, 1, .85); b.box(x0 - .2, y0, zc, .3, 3.6, 2.2, 'bronze')
    for k in range(13): b.box(XF - .2 - k * .36, 0, zc, .4, y0 - (k + 1) * .31, 9. + k * .15, GG)
    for k, (h0, h1, g) in enumerate(((14., 19.4, 0), (19.4, 20.8, 1.), (20.8, 23.2, 2.))): r = rect(x0 + .6 + g, zc - 8.2 + g, x1 - 1.2 - g, zc + 8.2 - g); b.extrude(r, h0, h1, O, 'roof'); b.moulding(r, h1 - .35, [(0, 0), (.25, .1), (.25, .35), (0, .4)], O)
    if not b.lod: [b.lathe(x, z, [(.25, 23.2), (.4, 23.5), (.12, 23.9), (0, 24.1)], O, 6) for x in (x0 + 2.8, x1 - 3.4) for z in (zc - 6., zc - 3, zc, zc + 3, zc + 6.)]
    b.box(1786, 23.2, zc, 7, 2., 2., 'dark'); b.extrude(rect(x1 - .1, -98.6, 1807., -83.3), 0, 17.4, O, 'roof', Pat(3.4, 5., .7, 2.7, .8, 4.2, .3, 0, 2, 3, **K), 3)

LANDMARKS = [
    dict(id='matheson', name='Scott M. Matheson Courthouse', at=(-1602., 515.), ground=1299.4, fn=matheson, flood=(1.0, .86, .6), refs=[(-1555, 515, 1299.2), (-1660, 515, 1299.)], outline=[rect(-1608, 438, -1578, 591), rect(-1654, 486, -1568, 543)]),
    dict(id='kingsbury', name='Kingsbury Hall', at=(1606., -222.), ground=1417.5, fn=kingsbury, flood=(1.0, .8, .52), refs=[(1606, -175, 1417.), (1580, -200, 1417.)], outline=rect(1584, -256, 1628, -186)),
    dict(id='park_building', name='John R. Park Building', at=(1786., -90.9), ground=1426.4, fn=park, flood=(1.05, .84, .55), refs=[(1762, -91, 1426.), (1765, -60, 1426.), (1765, -120, 1426.5)], outline=rect(1770, -124, 1806, -57)),
]
