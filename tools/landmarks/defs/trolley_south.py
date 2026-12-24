# South of the Trolley TRAX station, 400 to 500 South between 500 and 700 East, building by building.
# Heights: 2023 lidar; outlines: lidar with OpenStreetMap; roofs also NAIP. Looks: films watched in the player (5Q2tDlBEVRY 470 to 532 s, October 2024; KdmJR_MbSto 1126 to 1476 s, September 2025; spAurbhXXg8 34.9 to 35.9 s,
# summer 2024) and docs/observed_trolley.md. Y is metres above 1291 m. Faces nobody has seen are plain walls on purpose; the report lists them.
import random
from east_houses import *
import east_houses as _eh
del LANDMARKS
AL, BK, WH, TN = (.55, .56, .55), (.03, .03, .033), (.80, .80, .77), (.60, .52, .38)          # window frames: aluminium, black, white, cream
en('swhite', '#dcd9ce', .7, 'plaster', 3.); en('sconc2', '#a9a497', .9, 'concrete', 3., grime=.4); en('stan', '#b39a75', .8, 'plaster', 3., grime=.2); en('sred', '#c0202a', .55); en('sblk', '#26262a', .55, 'metal', 2.); en('salu', '#a7aaaa', .45, 'metal', 2.)
en('spipe', '#8d9091', .5, 'metal', 2.); en('sgold', '#c9a24a', .45); en('sbdk', '#4a3b36', .8); en('syel', '#e9c52c', .5); en('sbluegrey', '#6f7d88', .7, 'metal', 2.); en('smar', '#6b2a30', .6); en('snavy', '#2c3440', .6); en('sgrs', '#5f6b45', .95, 'grass', 3.)
SW, SC, ST, SR, SK, SA, GD = 'enswhite', 'ensconc2', 'enstan', 'ensred', 'ensblk', 'ensalu', 'ensgold'
def G1(w, h, px, py=1, frame=AL, **k): return win(w, h, px, py, k.pop('fw', .07), frame, k.pop('lit', .7), k.pop('mirror', .18), k.pop('glass', (.34, .40, .42)), blinds=k.pop('blinds', 0.), **k)
def gh(u, y, w, h, m, px=2, py=1, frame=AL, d=.12, **k): return Hole(u, y, w, h, 0, d, G1(w, h, px, py, frame, **k), m, None, None, None, 6)
def lay(w, L, o=.03):
    """Windows laid on a wall: (centre, foot, width, height, panes across, up, frame)."""
    for u, y, a, h, px, py, fr in L: w.face(u - a / 2, u + a / 2, y, y + h, o, 'dark', G1(a, h, px, py, fr, lit=.35, blinds=.4), 1, 1)
# ---------------------------------------------------------------- small things with depth for the shops: frames, doors, letters, roof machines, lamps (near only; far away the painted panes stay)
en('alfr', '#a9acac', .4); en('bkfr', '#1f2022', .45); en('whfr', '#cfcfc8', .5); en('bzfr', '#2a2723', .45); en('hndl', '#c0c2c2', .3); en('rtub', '#b4b5b1', .6, 'metal', 2.); en('rtud', '#4a4c4d', .7, 'metal', 2.); en('concp', '#b7b2a6', .9, 'concrete', 3., grime=.35)
AF, KF, WF_, ZF, HN, RU, RD_, CP_ = 'enalfr', 'enbkfr', 'enwhfr', 'enbzfr', 'enhndl', 'enrtub', 'enrtud', 'enconcp'; FC = {AF: AL, KF: BK, WF_: WH, ZF: (.07, .06, .05)}
def op(u, y, w, h, m, px=2, ys=(), fr=AF, d=.16, t=.06, sill=None, arch=0, **k):
    """An opening whose frame is built: px panes across, bars at the shares ys of its height."""
    H = Hole(u, y, w, h, arch, d, G1(w, h, px, len(ys) + 1, FC.get(fr, WH), **k), m, None, sill, None, 10); H.fr = (px, ys, fr, t); return H
def frames(w, hs, o=0.):
    for H in hs:
        if not hasattr(H, 'fr'): continue
        px, ys, fr, t = H.fr; a, c, y0, y1 = H.x - H.w / 2, H.x + H.w / 2, H.y, H.y + H.h; o0, o1 = o - H.depth, o - H.depth + .09; V = [a + t / 2] + [a + H.w * k / px for k in range(1, px)] + [c - t / 2]
        for u in V:
            top = y1 if not H.arch else y1 - H.w / 2 + math.sqrt(max(0, (H.w / 2) ** 2 - (u - H.x) ** 2)); w.box(u - t / 2, u + t / 2, y0, top, o0, o1, fr, 0, bottom=False)
        for y in [y0] + [y0 + H.h * q for q in ys] + ([y1 - t] if not H.arch else []):
            k = 0 if not H.arch or y < y1 - H.w / 2 else H.w / 2 - math.sqrt(max(0, (H.w / 2) ** 2 - (y - y1 + H.w / 2) ** 2)); w.box(a + k, c - k, y, y + t, o0, o1 - .01, fr, bottom=False, sides=False)
def wall3(w, u0, u1, v0, v1, hs, m, o=0.):
    if not w.s.lod:
        for H in hs:
            if hasattr(H, 'fr'): H.pane = like(G1(H.w, H.h, 1, 1, FC.get(H.fr[2], WH), fw=.012), H.w, H.h)
    wall(w, u0, u1, v0, v1, hs, m, o); w.s.lod or frames(w, hs, o)
def pane3(w, u0, u1, y0, y1, o, px, ys, fr, t=.07, d=.1, m='dark', **k):
    """Shop glass laid at o with its posts and rails standing before it."""
    n = len(ys) + 1; w.face(u0, u1, y0, y1, o, m, G1(u1 - u0, y1 - y0, px if w.s.lod else 1, n if w.s.lod else 1, FC.get(fr, WH), fw=.07 if w.s.lod else .012, **k), 1, 1)
    if w.s.lod: return
    for j in range(px + 1): u = u0 + (u1 - u0 - t) * j / px; w.box(u, u + t, y0, y1, o, o + d, fr, bottom=False)
    for y in [y0] + [y0 + (y1 - y0) * q for q in ys] + [y1 - t]: w.box(u0, u1, y, y + t, o, o + d - .012, fr, bottom=False, sides=False)
def door(w, u, y, n, a, h, o, fr, hd=HN, panel=None, lit=.6):
    """n leaves of width a with glass, stiles, kick plate and pull bars, on a wall face at o."""
    if w.s.lod: w.face(u - n * a / 2, u + n * a / 2, y, y + h, o + .02, 'dark', G1(a, h, 1, 1, FC.get(fr, (.3, .05, .05)), fw=.12), n, 1); return
    for k in range(n):
        x0 = u - n * a / 2 + k * a; x1 = x0 + a; w.face(x0 + .02, x1 - .02, y, y + h, o + .012, 'dark', G1(a, h, 1, 1, BK, fw=.01, lit=lit), 1, 1)
        for p, q, r, s in ((x0 + .01, x0 + .11, y, y + h), (x1 - .11, x1 - .01, y, y + h)): w.box(p, q, r, s, o, o + .06, fr, bottom=False)
        for r, s in ((y, y + .24), (y + h - .12, y + h)): w.box(x0 + .1, x1 - .1, r, s, o, o + .055, fr, bottom=False, sides=False)
        s = 1 if (n > 1 and k == 0) or n == 1 else -1; g = x1 - .06 if s > 0 else x0 + .06; w.box(g - .015, g + .015, y + .85, y + 1.35, o + .1, o + .13, hd); [w.box(g - .012, g + .012, v, v + .03, o + .05, o + .11, hd, bottom=False) for v in (y + .87, y + 1.3)]
_LT = {}
def shapes_(txt, font, weight, tol):
    if (txt, font, weight, tol) not in _LT:
        from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
        from shapely.geometry import Polygon
        t = TextPath((0, 0), txt, size=1.37, prop=FontProperties(family=font, weight=weight)); e = t.get_extents(); P = sorted((Polygon(q).buffer(0) for q in t.to_polygons(closed_only=True) if len(q) > 3), key=lambda p: -p.area); out = []
        for p in P:
            for i, q in enumerate(out):
                if q.contains(p.representative_point()): out[i] = q.difference(p); break
            else: out.append(p)
        R = []
        for p in out:
            p = p.simplify(tol)
            for g in getattr(p, 'geoms', [p]):
                if g.geom_type == 'Polygon' and g.area > .002: R.append([[(x - (e.x0 + e.x1) / 2, y) for x, y in list(c.coords)[:-1]] for c in [g.exterior] + list(g.interiors)])
        _LT[(txt, font, weight, tol)] = R
    return _LT[(txt, font, weight, tol)]
def ltr(w, txt, u, v, h, o, d, m, side=None, font='DejaVu Sans', weight='bold', sx=1., tol=.03, rise=0., lean=0., fit=0.):
    """Letters cut out of a slab of thickness d, centred on u, foot at v; rise: how much the line climbs per metre; fit: the line may not be wider than this."""
    if w.s.lod: return
    if fit: X_ = [x for S in shapes_(txt, font, weight, tol) for x, _ in S[0]]; sx = min(sx, fit / h / (max(X_) - min(X_)))
    ccw = lambda r: r if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(r, r[1:] + r[:1])) > 0 else r[::-1]
    for S in shapes_(txt, font, weight, tol):
        q = [ccw([(u + (x + lean * y) * h * sx, v + y * h + rise * x * h * sx) for x, y in r]) for r in S]; w.poly(q[0], o + d, m, q[1:])
        if d > .015: w.edge(q[0], o, o + d, side or m); [w.edge(r, o, o + d, side or m, True) for r in q[1:]]
def slab_(w, ring, o, d, m, side=None):
    """A flat shape with thickness."""
    w.poly(ring, o + d, m); w.s.lod or w.edge(ring, o, o + d, side or m)
def ell(u, v, ru, rv, n=16, a0=0., a1=2 * math.pi): return [(u + ru * math.cos(a0 + (a1 - a0) * k / (n if a1 - a0 > 6.2 else n - 1)), v + rv * math.sin(a0 + (a1 - a0) * k / (n if a1 - a0 > 6.2 else n - 1))) for k in range(n)]
def rnd(u0, u1, v0, v1, r, n=4): return [(cx + r * math.cos(a + k * math.pi / 2 / n), cy + r * math.sin(a + k * math.pi / 2 / n)) for cx, cy, a in ((u1 - r, v1 - r, 0), (u0 + r, v1 - r, math.pi / 2), (u0 + r, v0 + r, math.pi), (u1 - r, v0 + r, 1.5 * math.pi)) for k in range(n + 1)]
def rtu(b, L, R):
    """Roof machines (x, z, width, depth, top): kerb, casing with a louvred side, a hood, fan rings on the bigger ones."""
    if b.lod: units(b, L, R); return
    for x, z, a, d, t in L:
        b.box(x, R - .05, z, a * .9, .3, d * .9, RD_); b.box(x, R + .25, z, a, t - R - .25, d, RU); y0 = R + .25; h = t - y0
        for q in 'nw' if (x + z) % 2 < 1 else 'se': w = b.side(x - a / 2, z - d / 2, x + a / 2, z + d / 2, q); w.box(w.L * .12, w.L * .88, y0 + h * .3, y0 + h * .82, 0, .025, RD_, bottom=False); [w.box(w.L * .12, w.L * .88, y0 + h * v, y0 + h * v + .03, .02, .05, RU, bottom=False, sides=False) for v in (.42, .54, .66)]
        if min(a, d) > 1.3 and h > .5: r = min(a, d) * .3; b.lathe(x, z, [(r, t), (r, t + .14), (r * .86, t + .14)], RU, 10); b.top(circle(x, z, r * .86, 10), t + .1, RD_)
def vent(b, x, z, y, h, r=.09, m=RU, cap=True):
    if b.lod: return
    b.lathe(x, z, [(r, y), (r, y + h)] + ([(r * 2., y + h), (r * 1.6, y + h + .12), (.01, y + h + .16)] if cap else [(.01, y + h)]), m, 7)
def cope(b, P, y, m, o=.07, h=.12, t=.34, hem=0.):
    """The metal coping of a parapet: its edge stands out and its top is one board."""
    for w in b.walls(grow(cw(P), o)): w.box(0, w.L, y, y + h, -t - o, 0, m, sides=False, always=True); hem and not b.lod and w.box(0, w.L, y - hem, y, -o, -o * .4, m, bottom=False, sides=False)
def swan(w, u, y, m, out=1., up=.9, bell=SW, r=.27):
    """A swan-neck lamp: plate, bent arm, bell shade with its bulb."""
    if w.s.lod: return
    b = w.s; w.box(u - .07, u + .07, y - .1, y + .1, 0, .04, m); q = [(.04, 0.), (.12, up * .75), (out * .35, up), (out * .75, up), (out, up * .72)]
    for (o0, d0), (o1, d1) in zip(q, q[1:]): b.bar(w.p(u, y + d0, o0), w.p(u, y + d1, o1), .022, m, 3)
    p = w.p(u, 0, out); t = y + up * .72; b.lathe(p[0], p[2], [(r, t - .24), (r * .8, t - .16), (r * .3, t - .08), (r * .24, t + .04), (.01, t + .06)], bell, 9); b.top(circle(p[0], p[2], .07, 6), t - .2, 'lampglow', down=True); b.top(circle(p[0], p[2], r * .97, 9), t - .19, bell, down=True)
def lap(w, u0, u1, y0, y1, step, m, o=.02, d=.03):
    """Horizontal boards: a thin shadow lip at every course."""
    if w.s.lod: return
    for k in range(1, int((y1 - y0) / step)): w.box(u0, u1, y0 + k * step, y0 + k * step + .035, o - .02, o + d, m, bottom=True, sides=False)
def pole(b, x, z, y0, y1, r, m, base=.5):
    b.bar((x, y0, z), (x, y1, z), r, m, 4); b.lod or b.box(x, y0, z, r * 5, base, r * 5, CP_)
def bollard(b, x, z, y, h=1.05, m='ensyel'):
    if not b.lod: b.lathe(x, z, [(.09, y - .6), (.09, y + h - .05), (.05, y + h)], m, 7)
def cab(b, p, q, y0, y1, t, face, edge, fn=None, rim=.1):
    """A sign box between p and q with a raised rim round its face; fn(wall, o) letters each side."""
    for a, c in ((p, q), (q, p)):
        w = b.wall(a, c); L = w.L; w.box(0, L, y0, y1, 0, t / 2, edge, always=True); w.face(rim, L - rim, y0 + rim, y1 - rim, t / 2 + .008, face)
        if not b.lod: [w.box(*r, t / 2, t / 2 + .045, edge) for r in ((0, L, y0, y0 + rim), (0, L, y1 - rim, y1), (0, rim, y0 + rim, y1 - rim), (L - rim, L, y0 + rim, y1 - rim))]; fn and fn(w, t / 2 + .03)
def pylon(b, x, z0, z1, g, top, plates, legs, legm):
    """The two signs of the shopping centre at 400 South: a pale box with a low gable on two square piers. plates: (y0, y1, face, fn)."""
    PG = 'enpylg'; th = 1.5; h = top - g; yb = g + 3.2; W_ = z1 - z0; zc = (z0 + z1) / 2
    for z in (z0 + legs / 2 + .1, z1 - legs / 2 - .1): b.box(x, g - 2., z, legs, yb - .4 - g + 2., legs, legm); b.box(x, yb - .4, z, legs + .3, .4, legs + .3, 'enpylc', 'enpylc')
    ye = top - .55; [b.side(x - th / 2, z0, x + th / 2, z1, d).face(0, th, yb, ye, 0, PG) for d in 'ns']; b.top(rect(x - th / 2, z0, x + th / 2, z1), yb, PG, down=True)
    for s in (-1, 1): b.quad([(x - th / 2, ye, zc + s * W_ / 2), (x + th / 2, ye, zc + s * W_ / 2), (x + th / 2, top, zc), (x - th / 2, top, zc)], (0, 1, s * .2), PG)
    for d in 'ew':
        w = b.side(x - th / 2, z0, x + th / 2, z1, d); m = w.L / 2; w.poly([(0, yb), (w.L, yb), (w.L, ye), (m, top), (0, ye)], 0, PG)
        for y0, y1, f, fn in plates:
            if b.lod: f and w.face(.12, w.L - .12, y0 + .08, y1 - .08, .02, f); continue
            [w.box(*r, 0, .09, PG) for r in ((0, w.L, y0, y0 + .09), (0, w.L, y1 - .09, y1), (0, .11, y0, y1), (w.L - .11, w.L, y0, y1))]; f and w.face(.11, w.L - .11, y0 + .09, y1 - .09, .03, f); fn and fn(w, m, y0, .035)
        if not b.lod:                                                                              # the head: the centre's name and its small house mark
            yk = plates[0][1]; ltr(w, 'the Family Center', m, yk + .34, .4, .0, .03, 'enpylt', font='Segoe UI', weight='normal', sx=.86, tol=.035); ftext(w, 'AT EAST DOWNTOWN', m, yk + .1, .12, .02, 'enwedk', tol=.1); [w.box(m - .16 + a, m - .16 + a + .13, top - .5 + c, top - .37 + c, 0, .03, 'enpylt') for a, c in ((0, 0), (.18, 0), (0, .15), (.18, .15))]
en('pylg', '#b9bdb9', .6); en('pylc', '#d2d0c8', .85, 'concrete', 3.); en('pylt', '#a8404e', .5); en('pylbr', '#8a5a40', .88, course=.2, block=.62, joint=.018, js=.9, alt=lin('#7c4d36'), var=.5, grime=.2); en('pyltan', '#c3b394', .85, 'plaster', 3., grime=.2); en('acer', '#cf2030', .5); en('smgr', '#5a5d63', .5)
def pyl_family(b):
    pylon(b, -271., 413., 417.5, 24.1, 31.75, [(29.45, 30.35, SW, lambda w, m, y, o: (ltr(w, 'ACE', m - 1.3, y + .2, .56, o, .02, 'enacer', font='Franklin Gothic Heavy', weight='normal', sx=1.1, lean=.12, fit=1.25), ltr(w, 'Hardware', m + .75, y + .22, .4, o, .015, 'enwedk', None, 'Arial', 'bold', tol=.05, fit=2.2))), (28.45, 29.38, SW, None),
        (27.42, 28.38, 'enpylr', lambda w, m, y, o: ltr(w, "TRADER JOE'S", m, y + .22, .56, o, .02, SW, font='Bernard MT Condensed', weight='normal', sx=1.12, tol=.03, fit=3.75))], 1.15, 'enpylbr')
    b.lod or b.box(-271.62, 25.6, 413.7, .03, .95, .5, 'ensblk')
en('pylr', '#a3222d', .5)
def pyl_smiths(b):                                                            # called by smiths() in shops2.py
    F_ = 'Franklin Gothic Demi Cond'
    pylon(b, -426.7, 417.2, 421.2, 20.8, 28.45, [(24.95, 27., SW, lambda w, m, y, o: (ltr(w, "Smith's", m, y + 1.05, .72, o, .02, 'enacer', font='Georgia', weight='bold', tol=.04), ftext(w, 'Marketplace', m, y + .4, .48, o + .01, 'ensmgr', 'Lucida Calligraphy', 'normal', .06))),
        (24.02, 24.9, 'enpylr', lambda w, m, y, o: [ftext(w, t, m, y + .64 - .175 * k, .135, o + .01, SW, F_, 'normal', .11) for k, t in enumerate(('FOOD · DELI · BAKERY', 'APPAREL · JEWELRY', 'HOME & GARDEN', 'ELECTRONICS · PHARMACY'))])], .95, 'enpyltan')
# ---------------------------------------------------------------- shops at 600 East: hardware store, small shops, Trader Joe's (way/595951877; KdmJR_MbSto 1251 to 1430 s; "TJ wall loop bicycle parking.jpg", Will Patrol Tonight, CC0, 2024, for the brick)
en('fbr', '#6b473d', .88, course=.1, block=.4, joint=.014, js=.8, alt=lin('#5e3d35'), var=.35, grime=.2); en('fpier', '#553830', .88, course=.1, block=.4, joint=.012, js=.6, grime=.2); en('fbase', '#c4b795', .9, 'concrete', 3., grime=.45); en('fstone', '#c2b392', .9, 'concrete', 2.); en('tjcr', '#ddd6c4', .8, 'plaster', 3.)
en('tjgrey', '#97928a', .9, course=.2, block=.4, joint=.012, js=.35, grime=.3); en('tjfr', '#7d6655', .85, 'plaster', 3., grime=.2); en('tjcor', '#b8a98c', .8, 'plaster', 3.); en('tjrf', '#73665c', .6, 'metal', 2., course=99., block=.45, joint=.03, js=.6); en('tjred', '#a3222a', .5); en('tjblue', '#20407e', .7); en('tjrd2', '#5e1418', .6)
def shops6(b):
    b.m = B = 'enfbr'; b.small = .5; x0, x1, zn, zs, R, low = -308.9, -210.8, 473., 511.2, 30.0, 22.; T = 30.35; X = lambda x: x1 - x
    P = cw([(-305., zn), (x1, zn), (x1, 521.2), (-216.8, 527.9), (-228.9, 527.9), (-228.9, 537.), (-259.8, 537.), (-259.8, zs), (x0, zs), (x0, 488.6), (-305., 488.6)]); b.top(P, R, 'roofwhite'); b.parapet(P, R, T - R, .3, ST)
    for w in b.walls(P):
        if w.n[1] < -.9 and w.L > 60: N = w; continue
        if w.n[0] < -.9 and abs(w.a[0] - x0) < .2:                                             # to 600 East: brown brick with darker bands over a high cream base
            w.face(0, w.L, low - .6, 25.1, .08, 'enfbase'); w.quad([(0, 25.1, 0), (w.L, 25.1, 0), (w.L, 25.1, .08), (0, 25.1, .08)], (0, 1, 0), 'enfbase'); w.face(0, w.L, 25.1, T, 0, B)
            if not b.lod: [w.box(0, w.L, y, y + .4, 0, .03, 'enfpier') for y in (26.3, 27.7, 29.1)]; w.box(0, w.L, 24.95, 25.12, .06, .16, 'enfbase')
            w.box(0, 1.5, 24.8, T + .1, 0, .35, 'enfpier', always=True); w.box(0, 1.5, low - .6, 24.8, 0, .4, 'enfbase', always=True); continue
        F(w, B, low, T)
        if w.n[0] > .9 and w.L > 40 and not b.lod: w.box(0, w.L, 23., 23.5, 0, .1, SC, bottom=False); w.box(30.2, 30.9, 25.6, 26.9, 0, .03, SW); [(w.box(u, u + .25, 27.2, 27.5, 0, .3, SK), w.box(u + .03, u + .22, 27.16, 27.2, .05, .26, 'lampglow')) for u in (12., 26., 38.)]
        if not b.lod and w.L > 8: w.box(0, w.L, T - .35, T, 0, .06, 'enfpier', bottom=False)
    for w in b.walls(P): w is N or w.L < 2 or b.lod or w.box(-.08, w.L + .08, T, T + .1, -.34, .08, ST)
    # the lower corner block by 600 East, on the same base
    K = (x0, 474.6, -305., 488.6); b.top(rect(*K), 27.7, 'roofwhite')
    for d in 'nw': w = b.side(*K, d); w.face(0, w.L, low, 25.1, .08, 'enfbase'); w.face(0, w.L, 25.1, 27.75, 0, B); b.lod or (w.box(0, w.L, 26.3, 26.7, 0, .03, 'enfpier'), w.box(-.08, w.L + .08, 27.7, 27.82, -.3, .08, ST), w.box(0, w.L, 24.95, 25.12, .06, .16, 'enfbase'))
    b.lod or b.box(-309.7, low, 512.6, 1.6, 3.6, 2.6, 'ensbluegrey')
    # north front: brick with projecting piers, a smooth tan band above, seen from x -269 eastwards
    w = N; L = w.L; bd = 27.75; hs = [op(X(-265.9), 23.55, 4.6, 3.1, B, 3, (.75,), KF, .2, .09), op(X(-261.3), 23.3, 2.2, 3.35, B, 2, (.7,), ZF, .2, .09), op(X(-257.7), 23.6, 2.2, 3.4, B, 2, (.7,), AF, .2, .08), op(X(-249.4), 23.5, 5.4, 3.6, B, 4, (.7,), AF, .2, .08), op(X(-240.5), 23.6, 3.8, 3.5, B, 3, (.7,), AF, .2, .08), op(X(-231.6), 23.7, 1.6, 3.3, B, 2, (.7,), ZF, .2, .08)]
    wall3(w, 0, L, low, bd, hs, B)
    w.box(-.12, L + .12, bd, T, -.2, .12, ST, 0, always=True); w.box(-.2, L + .2, T, T + .25, -.3, .3, ST, always=True); b.lod or (w.box(-.16, L + .16, bd - .06, bd + .12, 0, .2, 'entjcor'), w.box(-.16, L + .16, T - .14, T, .1, .22, 'entjcor', 0))
    for x in (-304.4, -295.6, -286.8, -278., -269.2, -259.3, -253.1, -238.1, -234.): w.box(X(x) - .55, X(x) + .55, low, bd + .3, 0, .45, B, 0 if b.lod else ST, always=not b.lod or x > -270); b.lod or (w.box(X(x) - .62, X(x) + .62, bd + .3, bd + .46, 0, .53, ST), w.box(X(x) - .6, X(x) + .6, low, 24.6, .4, .5, 'enfpier', bottom=False))
    w.box(-.14, X(-245.), bd + .12, T - .14, .1, .135, 'entjgrey', 0, always=True)   # grey block above Trader Joe's (the user's photograph)
    # raised pieces of the parapet, gables and one low arch: lidar, and their shadows in the air picture
    for a, c, y, m in ((-291.4, -281.2, 31.35, 0), (-281.8, -273.4, 31., 0), (-272.2, -260.4, 30.95, 1), (-254.8, -245.2, 31.3, 0)):
        u0, u1 = X(c), X(a); q = [((u0 + u1) / 2 + (u1 - u0) / 2 * math.cos(k * math.pi / 6), 30.1 + (y - 30.1) * math.sin(k * math.pi / 6)) for k in range(0, 7, 2 if b.lod else 1)] if m else [(u1, 30.1), ((u0 + u1) / 2, y), (u0, 30.1)]
        w.poly([(u0, 28.6), (u1, 28.6)] + q, .34, ST)
        for (ua, ya), (ub, yb) in zip(q, q[1:]): w.quad([(ua, ya, -.3), (ub, yb, -.3), (ub, yb, .5), (ua, ya, .5)], (0, 1, 0), ST); b.lod or w.quad([(ua, ya - .24, .5), (ub, yb - .24, .5), (ub, yb, .5), (ua, ya, .5)], w.N(), 'entjcor')
    if not b.lod:
        w.box(X(-255.3) - .55, X(-255.3) + .55, 23.4, 27., 0, .05, 'ensmar'); w.box(X(-237.4), X(-238.6), 23.4, 27., 0, .06, 'ensbdk')
        for u0, u1, y0, y1 in ((X(-263.6) - .12, X(-263.6), 23.5, 26.7), (X(-268.2), X(-268.2) + .12, 23.5, 26.7), (X(-263.6), X(-268.2), 26.62, 26.72)): w.box(u0, u1, y0, y1, 0, .05, 'blueglow')
        u0, u1 = X(-245.9), X(-243.1); [w.box(a, a + .3, 23.3, 27.2, 0, .5, SR) for a in (u1, u0 - .3)]; w.box(u1 - .0, u0, 26.8, 27.2, 0, .5, SR); pane3(w, u1 + .3, u0 - .3, 23.3, 26.8, .02, 2, (.68,), 'enlzrd', .08, .08); door(w, (u0 + u1) / 2, 23.4, 2, .98, 2.25, .1, 'enlzrd')
        w.box(X(-253.1) - .3, X(-253.1) + .3, 25., 26., .45, .49, 'dark'); w.box(X(-259.4), X(-269.), 26.9, 27.02, 0, 1.7, SA); [w.box(X(-269.) - k * .6 - .3, X(-269.) - k * .6, 26.78, 26.9, .1, 1.65, SK, bottom=True) for k in range(0, 16, 2)]; [b.bar(w.p(X(x), 27., 1.6), w.p(X(x), 28.2, .05), .02, SK, 3) for x in (-260., -264.2, -268.4)]
        for a, c in ((-271.2, -266.6), (-265.8, -261.4)):                                          # blue and white awnings under the arch, its name on it, the hardware shop's letters on the last gable
            u0, u1 = X(c), X(a); k = 9
            for i in range(k): p, q = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k; w.quad([(p, 26.35, 1.35), (q, 26.35, 1.35), (q, 27.3, .5), (p, 27.3, .5)], w.N(0, .8, .6), 'entjblue' if i % 2 == 0 else SW); w.quad([(p, 26.1, 1.35), (q, 26.1, 1.35), (q, 26.35, 1.35), (p, 26.35, 1.35)], w.N(), 'entjblue' if i % 2 == 0 else SW)
        ltr(w, 'TAKUMI', X(-266.3), 28.75, .8, .34, .1, SW, font='Arial', weight='black', sx=.9); ltr(w, 'ACE', X(-286.3), 28.9, 1.1, .34, .12, 'entjred', font='Franklin Gothic Heavy', weight='normal', sx=1.1)
        [(w.box(X(x) - .14, X(x) + .14, 26., 26.5, .45, .6, SK), w.box(X(x) - .1, X(x) + .1, 26.04, 26.4, .6, .605, 'lampglow')) for x in (-259.3, -238.1)]
    # Trader Joe's entrance (April 2025 from the north-west; place and shape: lidar): a block with a tiled saddle roof standing forward of the shops, low hipped wings on tan posts beside it
    m = (-225.6, 466., -216.4, zn); xr = -221.; ye, yr = 30.35, 31.45; TF, TC = 'entjfr', 'entjcor'
    for q, d, h in (((-230.4, 466.2, -225.6, zn), 'nw', 1), ((-216.4, 466.2, -212.4, zn), 'ne', -1)):
        b.top(rect(*q), 27.1, 'ensbdk', down=True); a, c = (q[0], q[2]) if h > 0 else (q[2], q[0]); b.quad([(q[0], 27.42, q[1]), (q[2], 27.42, q[1]), (q[2], 28.5, zn), (q[0], 28.5, zn)], (0, .99, -.15), 'entjrf')
        for k in d: v = b.side(*q, k); v.box(0, v.L, 27.1, 27.45, -.2, .06, TF, always=True); b.lod or v.box(-.05, v.L + .05, 27.36, 27.5, .0, .16, TC)
        v = b.side(*q, d[1]); r = [(0, 27.45), (v.L, 27.45), (v.L, 28.5)] if d[1] == 'w' else [(0, 27.45), (v.L, 27.45), (0, 28.5)]; v.poly(r if d[1] == 'w' else [(0, 27.45), (v.L, 27.45), (0, 28.5)], .0, TF)
    n = b.side(*m, 'n'); W_ = n.L; g = [(0, 27.2), (W_, 27.2), (W_, ye), (W_ / 2, yr), (0, ye)]; n.poly(g, 0, TF); f = [(1.05, 27.75), (W_ - 1.05, 27.75), (W_ - 1.05, 29.55), (W_ - 2.5, 30.3), (2.5, 30.3), (1.05, 29.55)]
    for d in 'ew': v = b.side(*m, d); v.face(0, v.L, 27.2, ye, 0, TF); b.lod or (v.box(.7, v.L - .7, 28.75, 29.85, -.08, .02, 'entjcr'), [v.box(*r_, 0, .07, TC) for r_ in ((.6, v.L - .6, 28.65, 28.76), (.6, v.L - .6, 29.84, 29.95), (.6, .71, 28.65, 29.95), (v.L - .71, v.L - .6, 28.65, 29.95))])
    b.top(rect(*m), 27.2, 'ensbdk', down=True)
    if b.lod: n.poly(f, .05, 'entjcr')
    else:
        slab_(n, f, 0, .03, 'entjcr'); n.band(f, [(W_ / 2 + (u - W_ / 2) * 1.035, 29.02 + (y - 29.02) * 1.07) for u, y in f], .1, TC, closed=True); n.edge([(W_ / 2 + (u - W_ / 2) * 1.035, 29.02 + (y - 29.02) * 1.07) for u, y in f], 0, .1, TC); n.edge(f, .03, .1, TC, True)
        for s_, y, h in (('TRADER', 29.1, .8), ("JOE'S", 27.98, .8)): ltr(n, s_, W_ / 2, y, h, .06, .12, 'entjred', 'entjrd2', 'Bernard MT Condensed', 'normal', sx=1.45, tol=.025)
        n.box(0, W_, 27.1, 27.3, 0, .08, TC)
    # roof over the block: tiles, a broad moulded edge, its ridge runs back over the shops
    e = .5; sl = (yr - ye) / (W_ / 2)
    for s in (-1, 1):
        xe = xr + s * (W_ / 2 + e); ya = ye - sl * e + .18; yb_ = yr + .18; b.quad([(xe, ya, 465.4), (xr, yb_, 465.4), (xr, yb_, 475.6), (xe, ya, 475.6)][::s], None, 'entjrf'); b.quad([(xe, ya - .3, 465.4), (xe, ya - .3, 475.6), (xe, ya, 475.6), (xe, ya, 465.4)], (s, 0, 0), TC)
        for z, k in ((465.4, -1), (475.6, 1))[:1 if b.lod else 2]: b.quad([(xe, ya - .3, z), (xr, yb_ - .3, z), (xr, yb_, z), (xe, ya, z)], (0, 0, k), TC)
        if not b.lod: b.quad([(xe, ya - .3, 465.4), (xr, yb_ - .3, 465.4), (xr, yb_ - .3, 475.6), (xe, ya - .3, 475.6)], (0, -1, 0), TC); xi = xr + s * (W_ / 2 + .22); b.quad([(xi, ye - .5, 465.8), (xi, ye - .5, zn), (xi, ye - .1, zn), (xi, ye - .1, 465.8)], (s, 0, 0), TC); [b.bar((xe - s * .02, ya + .02, 465.5 + k * .45), (xr, yb_ + .02, 465.5 + k * .45), .035, 'entjrf', 3) for k in range(0, 23, 2)]
    b.quad([(m[0], 30., zn), (m[0], ye, zn), (m[0], ye, 475.4), (m[0], 30., 475.4)], (-1, 0, 0), TF); b.quad([(m[2], 30., zn), (m[2], ye, zn), (m[2], ye, 475.4), (m[2], 30., 475.4)], (1, 0, 0), TF); b.lod or b.bar((xr, yr + .2, 465.4), (xr, yr + .2, 475.6), .09, 'entjrf', 4)
    for x in (-230., -225.2, -216.8, -212.8): b.box(x, low + 1.2, 466.5, .62, 27.15 - low - 1.2, .62, TF); b.box(x, low + 1.2, 466.5, .9, 1.9, .9, 'enfstone'); b.lod or (b.box(x, low + 3.1, 466.5, 1., .1, 1., 'enfstone'), b.box(x, 26.85, 466.5, .8, .3, .8, TF))
    b.lod or b.box(-227.6, low + 1.2, 466.5, 4., 1.75, .3, B, 'enfstone'); b.lod or b.box(-214.8, low + 1.2, 466.5, 3.4, 1.75, .3, B, 'enfstone'); pane3(w, X(-215.5), X(-226.5), 23.8, 26.9, .05, 6, (.72,), ZF, .09, .1); door(w, X(-221.), 23.8, 2, 1.1, 2.15, .14, ZF)
    b.lod or [b.top(circle(x, 469.5, .14, 8), 27.16, 'lampglow', down=True) for x in (-224., -221., -218.)]
    rtu(b, [(-252, 484, 3.2, 2.2, 31.7), (-235, 482, 3.2, 2.2, 31.7), (-217, 511.5, 5.4, 3.6, 31.4), (-242, 521, 1.8, 1.8, 31.3), (-225.6, 525, 1.8, 1.8, 31.3), (-299.8, 511.2 - 1.2, 5., 1.6, 30.8), (-306, 498.2, 1.6, 2., 31.3), (-282, 492, 3.2, 2.2, 31.5)], R); pyl_family(b)
# ---------------------------------------------------------------- C.O.R.E., 443 South 600 East (way/595951152; KdmJR_MbSto 1225 to 1252 s: south and west sides; north and east not seen)
en('core', '#8f8878', .88, course=.1, block=.4, joint=.012, js=.45, grime=.2); en('corecap', '#5b5953', .8, 'metal', 2.)
def core(b):
    b.m = B = 'encore'; b.small = .4; low, R, T = 20.6, 26.2, 26.55; P = cw([(-310.2, 515.9), (-277.7, 515.9), (-277.7, 526.1), (-280.1, 526.1), (-280.1, 532.9), (-310.2, 532.9)]); flat(b, P, R, T, 'encorecap', 'roof', .25)
    for w in b.walls(P):
        if w.n[0] < -.9 and w.L > 15:                                                           # left is north
            hs = [ho(u, y, a, h, B, p, 1, BK) for u, a, p in ((1.9, 1.1, 1), (4.3, 1.1, 1), (11.3, 1.2, 1), (14.6, 1.7, 2)) for y, h in ((22.05, 1.35), (24.25, 1.4))]; wall(w, 0, w.L, low, T, hs, B)
            w.box(6.2, 9.9, low, T + .12, 0, .16, 'encorecap', always=True); w.face(6.9, 9.2, 21.5, 26., .18, 'dark', G1(2.3, 4.5, 2, 2, BK)); w.box(6.4, 9.7, low, 21.45, 0, 1.6, SC, bottom=False); w.box(6.2, 9.9, low, 21.25, 1.6, 2.1, SC, bottom=False)
            if not b.lod: ftext(w, 'C.O.R.E.', 8.6, 23.2, .22, .2, SW, 'DejaVu Sans', 'bold')
        elif w.n[1] > .9 and w.L > 25: hs = [ho(u, 24.25, 3.3, 1.4, B, 2, 1, BK) for u in (3.7, 9.6, 15.5)] + [ho(u, 22.05, 2.6, 1.15, B, 2, 1, BK) for u in (3.4, 9.3, 15.2)]; wall(w, 0, w.L, low, T, hs, B)
        else: F(w, B, low, T)
        if not b.lod: w.box(0, w.L, T - .3, T + .02, 0, .07, 'encorecap')
    units(b, [(-296., 525.5, 1.8, 2.6, 27.3), (-288., 522., 1.4, 1.4, 27.)], R)
# ---------------------------------------------------------------- Liberty Square, terrace houses of three storeys (ways 1020292577 to 87 by 500 South; KdmJR_MbSto 1143 to 1190 s from the south-west, 1420 to 1476 s along the lane). The sides to the garage drives are unseen: plain
en('lsw', '#e2dccb', .75, 'plaster', 3., course=3.05, block=1.25, joint=.02, js=.7, grime=.15); en('lsb', '#d3c9b3', .88, course=.1, block=.42, joint=.012, js=.7, alt=lin('#c8bda5'), var=.4, grime=.2); en('lsd', '#4b474a', .88, course=.1, block=.42, joint=.012, js=.6, grime=.15); en('lsbr', '#5f4a40', .88, course=.1, block=.42, joint=.012, js=.6, grime=.15)
en('lsgr', '#9b9a96', .6, 'plaster', 3.); en('lsrail', '#cfc9ba', .55, 'metal', 2.); en('lsscr', '#a59b88', .55, 'metal', 2.); en('lsorange', '#c65228', .7, 'plaster', 3.)
def terrace(b, x0, z0, x1, z1, front, G, R, rec, blank=(), dark='enlsd', up=1.2, white='enlsw'):
    """rec: recesses of the front as intervals along its wall (u), blank: the ends without windows."""
    H1, H2 = G + 3.15, G + 3.15 + (R - G - 3.15) / 2; low = G - 1.; T = R + .25; dp = 1.7
    w = b.side(x0, z0, x1, z1, front); L = w.L; cut = sorted([0.] + [v for r in rec for v in r] + [L]); seg = [(cut[i], cut[i + 1]) for i in range(0, len(cut), 2) if cut[i + 1] - cut[i] > .1]
    pt = lambda u, o: (w.p(u, 0, o)[0], w.p(u, 0, o)[2]); D = L * 0 + ((x1 - x0) if front in 'ew' else (z1 - z0))
    out = [pt(u, o) for s in seg for u, o in ((s[0], 0), (s[1], 0))]; pts = []
    for s in seg: pts += [pt(s[0], -dp if s[0] > .1 else 0)] + ([pt(s[0], 0)] if s[0] > .1 else []) + [pt(s[1], 0)] + ([pt(s[1], -dp)] if s[1] < L - .1 else [])
    if seg[0][0] > .1: pts = [pt(0, -dp)] + pts
    if seg[-1][1] < L - .1: pts += [pt(L, -dp)]
    ring = cw(pts + [pt(L, -D), pt(0, -D)]); b.top(grow(ring, .0), T, 'roofwhite')
    for a, c in seg:
        n = max(1, round((c - a) / 4.7)); s = (c - a) / n; cs = [a + s * (k + .5) for k in range(n)]
        hs = [ho(u + (.45 if k % 2 else -.45) * 1.2, G + .25, 1.9, 2.45, 'enlsb', 2, 3, TN) for k, u in enumerate(cs)]; wall(w, a, c, low, H1, hs, 'enlsb')
        up_ = [ho(u + (.3 if k % 2 else -.3), y + .1, 1.7, 2.3, white, 2, 1, WH) for k, u in enumerate(cs) for y in (H1, H2)]
        if b.lod: w.face(a, c, H1, T, 0, white, Pat(s, H2 - H1, s / 2 - .85, s / 2 + .85, .1, 2.4, .1, 0, 2, 1, .07, WH, room=2, glass=(.27, .31, .34), mirror=.15, lit=.35), n, 2)
        else: w.holes(a, c, H1, T, up_, white, 0.)
        b.lod or w.box(a, c, H1 - .22, H1, .0, 1.45, 'enlsgr', always=True); w.box(a - .25 if a > .1 else a - .5, c + .25 if c < L - .1 else c + .5, R - .05, T, 0, .95, SW, always=True)
        for k, u in enumerate(cs):
            for y in (H1, H2):
                if b.lod: k or w.box(a, c, y - .2, y, 0, 1.45, SW, bottom=False, sides=False, always=True); continue
                e0, e1 = max(a + .15, u - s / 2 + (.5 if k % 2 else .1)), min(c - .15, u + s / 2 - (.1 if k % 2 else .5)); balk(w, e0, e1, y, 1.45, 'enlsrail', 1.05, .3, SW if y > H1 else None, 1.35, .2)
                if not b.lod: [w.quad([(e, y, .1), (e, y, 1.42), (e, y + 1.05, 1.42), (e, y + 1.05, .1)][::q], w.N(q, 0, 0), 'enlsrail') for e in (e0, e1) for q in (1, -1)]
            if k % 2 == 0 and k + 1 < n and not b.lod: v = u + s / 2; w.box(v - .45, v + .45, H1, T - .3, 1.36, 1.44, 'enlsscr'); w.quad([(v + .45, H1, 1.36), (v - .45, H1, 1.36), (v - .45, T - .3, 1.36), (v + .45, T - .3, 1.36)], w.N(0, 0, -1), 'enlsscr')
        if not b.lod: [w.box(u - .12, u + .12, low, H1 - .2, 1.15, 1.4, 'enlsgr', 0) for u in (a + .2, c - .2)]
    for a, c in rec:                                                                              # dark brick recess that rises above the roofs
        q = [pt(a, -dp), pt(c, -dp), pt(c, -dp - 3.2), pt(a, -dp - 3.2)]; v = b.wall(pt(c, -dp), pt(a, -dp)); W = c - a; hs = [ho(W / 2, G + .1, 1.5, 2.4, dark, 1, 1, BK)] + [ho(W / 2, y + .1, 2., 2.3, dark, 2, 1, BK) for y in (H1, H2)]; wall(v, 0, W, low, R + up, hs, dark)
        b.top(q, R + up, 'roof'); [b.wall(f, g).face(0, 3.2, R, R + up, 0, dark) for f, g in ((pt(a, -dp), pt(a, -dp - 3.2)), (pt(c, -dp - 3.2), pt(c, -dp)))]; b.wall(pt(a, -dp - 3.2), pt(c, -dp - 3.2)).face(0, W, R, R + up, 0, dark)
        if a > .1: b.wall(pt(a, 0), pt(a, -dp)).face(0, dp, low, T, 0, dark)
        if c < L - .1: b.wall(pt(c, -dp), pt(c, 0)).face(0, dp, low, T, 0, dark)
        b.lod or [balk(w, a + .03, c - .03, y, -.05, 'dark', 1.05, .3, 'dark', 1.6, .2) for y in (H1, H2)]
        w.box(a, c, R + up - .2, R + up, -dp, -.3, dark, always=True)
    for d in 'nesw':
        if d == front: continue
        v = b.side(x0, z0, x1, z1, d); v.face(0, v.L, low, H1, 0, 'enlsb'); v.face(0, v.L, H1, T, 0, white); b.lod or v.box(0, v.L, H1 - .15, H1, 0, .14, 'enlsgr')
        if (d in 'ns') == (front in 'ew') and d not in blank and v.L > 8: lay(v, [(v.L / 2 + 1.4, G + .9, 1.1, 1.5, 1, 2, TN), (v.L / 2 - 2.8, G + .9, 1.1, 1.5, 1, 2, TN)], .03); lay(v, [(v.L / 2 + .6, H1 + 1.15, 3.6, .95, 3, 1, WH)], .13)
        b.lod or v.box(-.35, v.L + .35, R - .05, T, 0, .45, SW, always=True)
def lsq_n(b):
    b.m = SW; b.small = .5
    terrace(b, -275.3, 538.1, -263., 562.1, 'w', 21.7, 31.35, [(14.5, 19.)], dark='enlsbr'); terrace(b, -256.4, 538.1, -244.2, 562.5, 'e', 22.2, 31.5, [(9.9, 14.6)], dark='enlsbr')
    terrace(b, -241.8, 538.1, -229.7, 562.5, 'w', 22.4, 31.6, [(14.6, 19.3)], dark='enlsbr'); terrace(b, -223.8, 538.1, -211.5, 562.2, 'e', 22.8, 32.7, [(.0, 4.8)])
def lsq_m(b):
    b.m = SW; b.small = .5
    terrace(b, -273.6, 563.2, -262., 577., 'w', 21.3, 31., [], ('s',), dark='enlsbr'); terrace(b, -269.5, 577., -257.4, 597.4, 'w', 20.9, 30.55, [(9.8, 14.)], ('n',), dark='enlsbr')
    terrace(b, -241.7, 575.5, -229.8, 597.2, 'w', 21.6, 31.2, [(6.3, 10.7)], dark='enlsbr'); terrace(b, -223.6, 570.6, -211.4, 597.5, 'e', 22.2, 32., [(6.4, 11.)])
    # the low building behind the fuel station: only its mass is known
    for q, y in (((-295.2, 563.2, -277., 571.5), 26.), ((-287.7, 571.5, -276.2, 580.1), 26.)): b.extrude(rect(*q), 20., y, 'enlsb', 'roofwhite'); b.lod or b.extrude(grow(rect(*q), .15), y - .3, y + .12, SW, 'roofwhite')
def lsq_s(b):
    b.m = SW; b.small = .5; x0, x1, z0, z1, G, R = -270.8, -210.9, 601.9, 614.2, 20.8, 30.65
    terrace(b, x0, z0, -231.4, z1, 's', G, R, [(11., 15.8), (34.6, 39.4)], ('w', 'e')); terrace(b, -231.4, 601., x1, z1, 's', 21.3, 31.2, [], ('e', 'w'))
    # west end, to 600 East: the projecting box with a band of glass, the leasing banner, gold letters
    w = b.side(x0, z0, x1, z1, 'w'); H1 = G + 3.15; w.box(4.4, 11.6, H1 + .5, H1 + 3.0, .1, .75, 'enlsw', always=True); w.face(5.6, 9., H1 + 1.4, H1 + 2.35, .77, 'dark', G1(3.4, .95, 3, 1, WH)); lay(w, [(2.7, H1 + 4.2, .55, 1.5, 1, 1, WH)], .13); lay(w, [(3., G + .8, 1.1, 1.8, 1, 2, TN), (7.6, G + .8, 1.1, 1.8, 1, 2, TN)])
    w.box(4.6, 8.9, H1 + 3.4, H1 + 6.0, .1, .16, 'enlsbr', always=True); ftext(w, 'LIBERTY', 6.75, H1 + 5., .42, .18, GD, 'DejaVu Sans', 'normal'); ftext(w, 'NOW LEASING', 6.75, H1 + 4.2, .42, .18, SW, 'DejaVu Sans', 'normal'); ftext(w, 'L', 9.8, H1 + 4.6, 1.3, .14, GD); ftext(w, 'SQ', 11., H1 + 4.6, .42, .14, GD)
    # east end, to the lane: a large window between pale brick, a dark door, the orange corner that stands above the roof
    w = b.side(-231.4, 601., x1, z1, 'e'); L = w.L; lay(w, [(L - 2.4, 21.7, 3.2, 2.6, 2, 1, BK), (4.8, 21.4, 1.3, 2.8, 1, 1, BK)], .03); lay(w, [(L - 3.6, H + .8, 1.7, 1.5, 2, 1, WH) for H in (24.45, 27.8)], .13); w.box(-.3, 3.8, 21., 32.3, -3.2, .5, 'enlsorange', 'roofwhite', always=True); w.box(-.6, 4.1, 32.3, 32.55, -3.5, .8, SW, always=True)
LANDMARKS = [
    L_('shops_600e', 'Shops at 600 East: hardware store, Trader Joe\'s', (-259., 501.), 23.2, shops6, [(-259, 463, 23.6), (-206, 490, 23.9), (-313, 495, 22.2), (-245, 540, 22.5)], [595951877], [cw([(-309.2, 474.4), (-305., 472.6), (-230.6, 472.6), (-230.6, 465.6), (-212.2, 465.6), (-210.6, 472.6), (-210.6, 521.4), (-216.8, 528.1), (-228.7, 528.1), (-228.7, 537.2), (-260., 537.2), (-260., 511.4), (-309.2, 511.4)])]),
    L_('core_443s600e', 'C.O.R.E., 443 South 600 East', (-294., 524.4), 21.4, core, [(-313, 524, 21.2), (-295, 536, 21.3), (-275, 520, 22.1)], [595951152], [cw([(-310.4, 515.7), (-277.5, 515.7), (-277.5, 526.3), (-279.9, 526.3), (-279.9, 533.1), (-310.4, 533.1)])]),
    L_('liberty_square_north', 'Liberty Square, north rows', (-243.5, 550.3), 22.2, lsq_n, [(-279, 550, 21.6), (-243, 536, 22.5), (-207, 550, 22.8), (-243, 564.5, 22.2)], [1020292579, 1020292580, 1020292581, 1020292582], [rect(-276.8, 537.8, -262.7, 562.4), rect(-256.7, 537.8, -242.8, 562.8), rect(-243.2, 537.8, -229.4, 562.8), rect(-224.1, 537.8, -210., 562.5)]),
    L_('liberty_square_middle', 'Liberty Square, middle rows', (-252., 580.), 21.4, lsq_m, [(-276, 590, 20.5), (-250, 585, 21.4), (-207, 585, 22.2), (-245, 567, 21.9)], [1020292583, 1020292584, 1020292585, 1020292586], [rect(-275., 562.9, -261.7, 577.), rect(-271., 577., -257.1, 597.7), rect(-243.2, 575.2, -229.5, 597.5), rect(-223.9, 570.3, -209.9, 597.8), rect(-295.4, 563., -276., 580.3)]),
    L_('liberty_square_south', 'Liberty Square, 500 South', (-240.8, 607.9), 20.9, lsq_s, [(-273, 608, 20.2), (-240, 617, 20.7), (-207, 608, 21.6)], [1020292587], [rect(-271.6, 600.8, -210.4, 615.7)]),
]
# ---------------------------------------------------------------- Liberty BLVD, 455 South 700 East (relation/17883943; 5Q2tDlBEVRY 470 to 482 s: north side; spAurbhXXg8 35.2 to 35.85 s: west sides). East side, courts and south side are unseen: plain fields
en('libw', '#d2cfc6', .75, 'plaster', 3., grime=.15); en('libr', '#5f3a30', .7, 'metal', 2.6, grime=.15); en('libge', '#a5a19a', .85, 'plaster', 3., grime=.2); en('libcm', '#e2d9c0', .5); en('shade', '#17181b', .9); en('libg', '#8e908e', .7, 'plaster', 3.); en('libc', '#8f8d86', .92, 'concrete', 3.2, grime=.45); en('libcr', '#c3b69c', .8, 'plaster', 3.); en('libeave', '#8a5b3c', .7, 'wood', 2.); en('libst', '#3d3f42', .5, 'metal', 2.)
LW, LR, LG = 'enlibw', 'enlibr', 'enlibg'
def louv(b, x0, z0, x1, z1, y, n, m='enlibst', along='x', up=.0):
    """An open frame of slats lying over a corner."""
    if b.lod: b.top(rect(x0, z0, x1, z1), y, m); return
    e = .16
    for q in ((x0, z0, x1, z0 + e), (x0, z1 - e, x1, z1), (x0, z0, x0 + e, z1), (x1 - e, z0, x1, z1)): b.extrude(rect(*q), y - .25, y, m, m); b.top(rect(*q), y - .25, m, down=True)
    for k in range(1, n):
        if along == 'x': c = z0 + (z1 - z0) * k / n; q = (x0, c - .05, x1, c + .05)
        else: c = x0 + (x1 - x0) * k / n; q = (c - .05, z0, c + .05, z1)
        b.top(rect(*q), y - .05, m); b.top(rect(*q), y - .22, m, down=True)
def fields(w, u0, spec, fl, top, o=0., hh=1.75, rail='salu'):
    """Vertical fields of a facade from u0 on: (kind, width, columns, top). w white, r red, g grey, c cream: windows in pairs with a grey panel beside them; b: a stack of balconies."""
    b = w.s; u = u0
    for kind, a, n, t in spec:
        t = t or top; c = u + a / 2; m = dict(w=LW, r=LR, g=LG, c='enlibcr', b=LG)[kind]; y0 = fl[0]
        if b.lod and (kind == 'b' or n): w.face(u, u + a, y0, t, o + (.8 if kind == 'r' else 0.), m, Pat(a / max(n, 1), fl[1] - fl[0], .25 if kind == 'b' else a / n / 2 - .8, a - .25 if kind == 'b' else a / n / 2 + .8, .1 if kind == 'b' else .75, 2.6 if kind == 'b' else .75 + hh, .1, 0, 2, 1, .07, WH, room=2, glass=(.27, .31, .34), mirror=.15, lit=.35), max(n, 1), 3 if t - y0 < 11 else 3)
        elif kind == 'b':
            hs = [Hole(c, y + .05, a - .3, fl[1] - fl[0] - .35, 0, 1.5, G1(1.6, 2.6, 2, 1, WH, lit=.35, blinds=.4), LG) for y in fl]; wall(w, u, u + a, y0, t, hs, LG, o)
            for y in fl: balk(w, u + .1, u + a - .1, y, o + .5, 'en' + rail, 1.05, .22, LG, .5, .22)
        else:
            oo = o + (.8 if kind == 'r' else 0.); hs = [ho(u + a * (k + .5) / n, y + .75, 1.6, hh, m, 2, 1, WH) for k in range(n) for y in fl]
            if n: wall(w, u, u + a, y0, t, hs, m, oo)
            else: w.face(u, u + a, y0, t, oo, m)
            if kind == 'r': [w.quad([(e, y0, o), (e, y0, oo), (e, t, oo), (e, t, o)][::s], w.N(-s, 0, 0), m) for e, s in ((u, 1), (u + a, -1))]; w.quad([(u, t, oo - 1.6), (u + a, t, oo - 1.6), (u + a, t, oo), (u, t, oo)], (0, 1, 0), m)
            if not b.lod and kind == 'w': [w.box(h.x + .85, h.x + 1.3, h.y, h.y + h.h, oo, oo + .02, LG, 0, bottom=False) for h in hs]
        u += a
    return u
def liberty(b):
    b.m = LW; b.small = .6; low = 28.; R = 46.45; T = 46.85; x0, x1, z0, z1 = -18.4, 31.5, 417.4, 438.
    # north block along 400 South: tall glazed ground floor, a strip of windows above it, a dark red belt, three storeys of flats
    w = b.side(x0, z0, x1, z1, 'n'); L = w.L; FL = [37.35, 40.4, 43.45]
    fields(w, 3.2, [('r', 1.6, 0, None), ('w', 6.6, 2, None), ('b', 3.3, 0, None), ('r', 5.4, 2, 47.7), ('w', 3.3, 1, None), ('b', 3.2, 0, None), ('w', 6., 2, None), ('b', 3.2, 0, None), ('w', 6., 2, None), ('b', 3.2, 0, None), ('r', 4.9, 0, 47.6)], FL, T)
    w.face(3.2, L, 28., 30.6, 0, LR); w.face(3.2, L, 30.4, 34.3, -.35, 'dark', G1(1.55, 3.9, 1, 2, BK), 30, 1); w.box(3.2, L, 34.3, 34.75, -.35, .25, LR, always=True); w.face(3.2, L, 34.75, 36.55, 0, LR, Pat(3.1, 1.8, .35, 2.75, .25, 1.45, .06, 0, 2, 1, .06, WH, room=2, glass=(.34, .40, .42), mirror=.2, lit=.35, blinds=.4)); w.box(3.2, L, 36.55, 37.35, 0, .3, LR, always=True)
    if not b.lod:
        [w.box(u - .3, u + .3, low, 34.3, -.35, .05, LR, 0) for u in (3.5, 10., 16.4, 23., 29.4, 36., 42.4, 45.4)]; w.box(3.2, L - 4.9, 40.2, 40.38, 0, .06, LG); w.box(3.2, L, 46.15, 46.5, 0, .6, 'enlibeave')
        w.box(L - 4.6, L - .4, 30.4, 34.1, -.3, .3, WH and LW, 0); w.face(L - 4.3, L - .7, 30.5, 33.9, .32, 'dark', G1(1.8, 3.4, 2, 2, WH))
        for k in range(7): u = 6. + k * 6.; b.bar(w.p(u, R, -1.2), w.p(u, R + 3., -1.2), .05, 'enlibst', 4)
        rl(b, (30.5, z0 + .5), (-12., z0 + .5), R, 1.3, 'enlibst', .8, .04)
    v = b.side(x0, z0, x1, z1, 'e'); F(v, 'enlibge', low, R); b.top(rect(x0, z0, x1, z1), R, 'roofwhite'); b.extrude(rect(28.4, z0, x1, 426.4), low, 49.55, 'enlibge', 'roof'); b.side(28.4, z0, x1, 426.4, 'e').box(2.4, 6.8, 46.6, 48.9, 0, .08, 'enlibst', always=True)
    if not b.lod: q = b.side(28.4, z0, x1, 426.4, 'e'); ftext(q, 'LIBERTY BLVD', 4.6, 47.95, .52, .1, SW, 'DejaVu Sans', 'normal'); ftext(q, 'NOW LEASING', 4.6, 47., .5, .1, GD, 'DejaVu Sans', 'normal')
    F(b.side(x0, z0, x1, z1, 's'), LW, low, T); b.parapet(rect(x0, z0, 28.4, z1), R, T - R, .3, LW)
    # west end: red corner pier under the letters, a taller red pier, a white strip, a cream field
    w = b.side(x0, z0, x1, z1, 'w'); w.face(0, w.L, low, 36.55, 0, LR); w.face(1.2, 8.6, 30.4, 34.3, .03, 'dark', G1(1.85, 3.9, 1, 2, BK), 4, 1); hs = [ho(2.2, y + 1., .9, 1.3, LR, 1, 1, WH) for y in FL]; wall(w, 0, 4.4, 36.55, 47.6, hs, LR); w.box(4.4, 10.4, 36.55, 50.0, -6., .5, LR, LR, always=True)
    w.face(10.4, 13.2, 36.55, T, 0, LW); hs = [ho(17.4, y + .75, 1.6, 1.75, 'enlibcr', 2, 1, WH) for y in FL[2:]]; wall(w, 13.2, w.L, 36.55, T, hs, 'enlibcr'); w.box(13.2, w.L, 46.5, T, 0, .5, SW, always=True)
    b.extrude(rect(x0, z0 - .8, -12.6, 421.8), 46.4, 47.6, LR, LR); b.quad([(-12.6, 47.6, 421.8), (-12.6, 50., 421.8), (-12.6, 50., 427.8), (-12.6, 47.6, 427.8)], (1, 0, 0), LR)
    b.lod or [b.bar((x, 47.5, z), (x, 50.35, z), .11, 'enlibst', 4) for x, z in ((-18.1, 416.9), (-15.5, 416.9), (-12.8, 416.9), (-5.6, 416.9), (-5.6, 421.6), (-9.2, 416.9))]; louv(b, -18.6, 416.6, -5.4, 422., 50.4, 9)
    n = b.wall((-18.4, 416.8), (-5.6, 416.8)); [ftext(n, t, u, y, h, .05, GD, 'DejaVu Sans') for t, u, y, h in (('LIBERTY', 9.6, 49.35, .62), ('BLVD', 9.6, 47.75, 1.35))]; b.lod or n.box(6.2, 12.6, 49.2, 49.3, -.05, .05, 'enlibst')
    # penthouse pieces and lifts on the roof
    for x, z, a, d, t, m in ((3.8, 434.2, 5.4, 4.6, 52.05, LW), (-9.6, 432., 3.4, 7.6, 49.5, LW), (12., 432.5, 7., 5., 47.8, 'machine'), (25.5, 425.2, 4., 5., 47.4, 'machine'), (11.6, 427.2, 5., 2.6, 47.6, 'machine'))[:2 if b.lod else 9]: b.box(x, R, z, a, t - R, d, m, 'roof')
    # middle: the wings on the parking deck, three storeys above it, only the masses are known
    M = cw([(-4.6, 438.), (14.6, 438.), (14.6, 446.), (29., 446.), (29., 468.), (14.6, 468.), (14.6, 480.), (29., 480.), (29., 508.), (-18., 508.), (-18., 480.), (-4.6, 480.), (-4.6, 468.), (-18., 468.), (-18., 446.), (-4.6, 446.)]); b.top(M, 43.4, 'roofwhite')
    for w in b.walls(M):
        if abs(w.a[1] - 438.) < .1 and abs(w.n[1] + 1) < .1: continue
        w.face(0, w.L, low - 1., 31.6, 0, LR); w.face(0, w.L, 31.6, 43.75, 0, LW); b.lod or w.box(0, w.L, 43.45, 43.8, 0, .3, SW)
        if w.n[0] < -.9 and w.L > 20 and w.a[0] < -17: hs = [ho(u, y + .75, 1.6, 1.75, LW, 2, 1, WH) for u in (4., 9.8) for y in (34.4, 37.4, 40.4)]; w.face(1.5, w.L - 1.5, 34.4, 43.4, .02, LW, Pat(5.6, 3., 2., 3.6, .75, 2.5, .08, 0, 2, 1, .07, WH, room=2, glass=(.3, .36, .38), mirror=.2, lit=.35, blinds=.4))
    b.lod or b.parapet(M, 43.4, .35, .3, LW)
    # parking deck in the middle with cars on its open roof
    D = rect(-17.6, 508., 19.6, 552.); b.top(D, 42.2, 'enlibc'); b.lod or b.parapet(D, 42.2, 1.3, .25, 'enlibc'); [F(w, 'enlibc', low - 3., 43.5) for w in b.walls(D)]
    for q, y in (((-15.6, 504.6, -12., 513.2), 46.6), ((2., 486., 7.6, 491.2), 47.), ((-17., 519.6, -11.6, 533.4), 44.7)): b.extrude(rect(*q), 42., y, LW, 'roofwhite')
    # south part, four storeys, to 700 East and the lane
    S1 = cw([(-61., 527.8), (-30.4, 527.8), (-30.4, 513.), (-18.2, 513.), (-18.2, 552.), (20., 552.), (20., 607.), (-14., 607.), (-14., 563.4), (-30.6, 563.4), (-30.6, 547.), (-40.4, 547.), (-40.4, 563.4), (-61., 563.4)]); R2, T2 = 38.75, 39.1; b.top(S1, R2, 'roofwhite', [cw([(4., 565.), (9., 565.), (9., 587.), (4., 587.)])]); FS = [29.4, 32.5, 35.6]
    for w in b.walls(S1):
        if w.n[0] < -.9 and w.L > 30 and w.a[0] < -60:                                             # to 700 East; left is north
            w.face(0, w.L, 23.5, 29.4, 0, LR); w.face(16.6, w.L - 1.2, 26., 28.9, .03, 'dark', G1(1.7, 2.9, 1, 1, BK), 11, 1)
            fields(w, 0, [('w', 6.4, 2, None), ('r', 6.6, 2, 41.4), ('b', 3.6, 0, None), ('w', 2., 0, None), ('b', 3.6, 0, None), ('w', 13.4, 4, None)], FS, T2); w.box(-.6, 6.4, 38.8, T2, 0, 1.2, SW, always=True); w.box(13., w.L + 1., 38.8, T2, 0, 1.2, SW, always=True); b.lod or [w.box(a, c, 38.72, 38.8, 0, 1.15, 'enlibeave', 0) for a, c in ((-.5, 6.4), (13., w.L + .9))]
            for a, s in ((6.4, 1), (13., -1)): w.quad([(a, T2, -5.), (a, T2, .8), (a, 41.4, .8), (a, 41.4, -5.)], w.N(-s, 0, 0), LR)
            w.quad([(6.4, 41.4, -5.), (13., 41.4, -5.), (13., 41.4, .8), (6.4, 41.4, .8)], (0, 1, 0), LR); w.quad([(6.4, T2, -5.), (13., T2, -5.), (13., 41.4, -5.), (6.4, 41.4, -5.)], w.N(0, 0, -1), LR); louv(b, -64.6, 534., -57., 541.2, 42.1, 8, 'enlibst', 'z'); b.lod or [b.bar((x, 41.3, z), (x, 42., z), .1, 'enlibst', 4) for x, z in ((-61.4, 534.6), (-61.4, 540.6), (-57.4, 534.6), (-57.4, 540.6))]
        elif w.n[1] > .9 and w.L > 15 and w.a[0] < -50: w.face(0, w.L, 23.5, 29.4, 0, LR); fields(w, 0, [('w', w.L - 6.4, 2, None), ('w', 6.4, 2, None)], FS, T2); w.box(-1., w.L + .3, 38.8, T2, 0, 1.2, SW, always=True)
        else: w.face(0, w.L, 23.5, 29.4, 0, LR); w.face(0, w.L, 29.4, T2, 0, LW)
    # the low red building on the pavement of 700 East with its opening behind steel slats
    K = (-68.6, 531.4, -61., 543.2); b.extrude(rect(*K), 23.5, 33.0, LR, 'roof'); w = b.side(*K, 'w'); w.face(3.4, 9., 29.2, 32.2, .03, 'enshade'); w.box(1., 10.8, 23.9, 28.5, 0, .12, 'enshade'); w.box(.6, 11.2, 28.92, 29.08, 0, 1.3, 'enlibst', always=True)
    if not b.lod: [w.box(3.2, 9.2, 29.3 + k * .48, 29.42 + k * .48, .05, .2, 'enlibst') for k in range(7)]; [w.box(u, u + .1, 29.2, 32.3, .05, .22, 'enlibst') for u in (3.2, 6.2, 9.1)]; [w.box(u, u + .16, 23.9, 28.92, 1., 1.16, 'enswhite', 0) for u in (1., 4.2, 7.5, 10.6)]; ftext(w, 'LIBERTY', 6.2, 31.35, .5, .26, 'enlibcm', 'DejaVu Sans', 'normal'); ftext(w, 'BLVD', 6.2, 29.7, 1.35, .28, GD, 'DejaVu Sans', 'bold'); ftext(w, '455', 10.2, 29.25, .5, .06, SW, 'DejaVu Sans', 'bold')
# ---------------------------------------------------------------- office block at 675 East 500 South (no OpenStreetMap outline; spAurbhXXg8 34.9 to 35.1 s from the south-east, KdmJR_MbSto 1404 to 1442 s from the north-west). Shown as in 2024; in autumn 2025 its parking deck was being pulled down
en('ofbr', '#6d5147', layer='brick', tile=1.2, alt=lin('#63483f'), var=.25, grime=.25); en('ofbr2', '#8a5742', layer='brick', tile=1.2, grime=.25); en('ofst', '#c3c2bb', .85, 'concrete', 3.)
def office(b):
    b.m = B = 'enofbr'; b.small = .6; x0, x1, z0, z1, low, R, T = -156.5, -114.2, 585.6, 608.6, 21.5, 43.15, 43.5; H = (T - 24.) / 6
    RB_ = lambda w, u0, u1, n: [(w.face(u0, u1, 24. + k * H, 24. + k * H + 1.55, 0, B if k else 'enofst'), w.face(u0, u1, 24. + k * H + 1.55, 24. + (k + 1) * H, -.02, 'dark', G1((u1 - u0) / n, H - 1.55, 2, 1, BK, mirror=.45, blinds=.1, glass=(.46, .38, .20)), n, 1)) for k in range(5)] and (w.face(u0, u1, 24. + 5 * H, 24. + 5 * H + .35, 0, 'enofst'), w.face(u0, u1, 24. + 5 * H + .35, T, -.02, 'dark', G1((u1 - u0) / n, H - .35, 4, 3, BK, mirror=.45, blinds=0., glass=(.40, .39, .22)), n, 1))
    P = rect(x0, z0, x1, z1); b.top(P, R, 'roofwhite')
    for d in 'nesw':
        w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, low, 24., 0, 'enofst'); n = max(1, round(w.L / 6.))
        if d == 's': RB_(w, 0, 19.6, 3); RB_(w, 32.6, w.L, 2); w.box(19.6, 32.6, 24., 44.4, 0, 2.6, B, B, always=True); [w.box(19.5, 32.7, 24. + k * H - .35, 24. + k * H, 0, 2.7, 'enofst', always=True) for k in range(1, 6)]
        else: n = {'n': 4, 'e': 2, 'w': 2}[d]; RB_(w, 0, w.L, n * 3)
        if d in 'ns' and not b.lod: [w.box(u - .35, u + .35, 24., T, 0, .5, 'enofst') for u in ([w.L * k / n for k in range(1, n)] if d == 'n' else [6.5, 13.1])]
        if not b.lod: [w.box(a, c, 24. + k * H - .5, 24. + k * H, 0, .22, 'enofst', always=True) for k in range(1, 6) for a, c in (((0, 19.6), (32.6, w.L)) if d == 's' else ((0, w.L),))]
        if d == 'e' and not b.lod: [w.box(u - .3, u + .3, 24., T, 0, .5, 'enofst') for u in (w.L / 2,)]
    # white corner columns and the lattice rail round the top
    b.extrude(rect(x1 - .4, z1 - .4, x1 + 1.1, z1 + 1.1), low, T + .4, SW, SW); b.extrude(rect(x1 - .4, z0 - 1., x1 + 1., z0 + .4), low, T, 'enofst', 'enofst')
    for w in b.walls(P):
        if b.lod: continue
        n = round(w.L / 2.2); [w.box(0, w.L, y, y + .12, .3, .42, SW) for y in (T + .1, T + 1.)]
        for k in range(n): a, c = w.L * k / n, w.L * (k + 1) / n; b.bar(w.p(a, T + .1, .36), w.p((a + c) / 2, T + 1.05, .36), .04, SW, 3); b.bar(w.p((a + c) / 2, T + 1.05, .36), w.p(c, T + .1, .36), .04, SW, 3)
    # west end: stair and lift tower, brick with a column of small dark slots; the bare concrete shaft at its north-west corner
    K = (-165.4, 590.4, x0, 606.2); b.extrude(rect(*K), low, 47.3, 'enofbr2', 'roofwhite'); w = b.side(*K, 'w'); [w.box(5., 6.1, 24.8 + k * 3.25, 26.6 + k * 3.25, 0, .03, 'dark', always=True) for k in range(7)]
    b.extrude(rect(-165.4, 587.2, x0, 590.6), low, 43.4, 'enofst', 'roof'); b.extrude(rect(-164.8, 592.6, -160.9, 597.2), 47.3, 50.4, 'enofst', 'roof'); w = b.side(-165.4, 587.2, x0, 590.6, 'w'); [w.box(1., 2.4, 24.8 + k * 3.25, 26.8 + k * 3.25, 0, .03, 'dark', always=True) for k in range(6)]
    units(b, [(-153.4, 594.6, 5., 6., 45.6), (-147.6, 599., 4.6, 4., 45.9), (-139.2, 593.2, 3.6, 9., 45.3), (-127., 591.4, 4., 4., 46.2), (-144.8, 603.6, 4.4, 2., 46.4), (-126., 596., 2.6, 3., 45.6)], R)
    # the parking deck to the west and north: a mass only
    b.extrude(cw([(-186., 596.6), (-175., 596.6), (-175., 574.6), (-162., 574.6), (-162., 545.), (-154.2, 545.), (-154.2, 585.6), (-165.4, 585.6), (-165.4, 613.6), (-186., 613.6)]), low - 1., 27.3, 'ensconc2', 'slab')
# ---------------------------------------------------------------- Ruby River Steakhouse, 435 South 700 East (way/230134077; spAurbhXXg8 35.55 to 35.75 s: west end and south wall; north and east unseen)
en('rrbd', '#c9994f', .8, 'wood', 1.5, grime=.15); en('rrbr', '#a5794f', layer='brick', tile=1.2, alt=lin('#946a45'), var=.3); en('rrtr', '#8a3a2c', .7); en('rrrv', '#8c2444', .5); en('rrlow', '#7c4a36', layer='brick', tile=1.2)
def ruby(b):
    b.m = B = 'enrrbr'; b.small = .4; x0, x1, z0, z1, low = -69.4, -39.6, 498.4, 513.2, 25.; ya, yb = 30.35, 33.75
    skin(b, [(x0 - .2, ya, z0 - .4), (x1 + .2, ya, z0 - .4), (x1 + .2, yb, z1), (x0 - .2, yb, z1)], 'roof', (0, 1, -.3)); F(b.side(x0, z0, x1, z1, 'n'), 'enrrbd', low, ya + .1)
    for d, s in (('w', 1), ('e', 0)):
        w = b.side(x0, z0, x1, z1, d); L = w.L; r = [(0, low), (L, low), (L, yb), (0, ya)] if s else [(0, low), (L, low), (L, ya), (0, yb)]; w.poly(r, 0, 'enrrbd')
        q = [(0, ya - .3, .1), (L, yb - .3, .1), (L, yb + .05, .1), (0, ya + .05, .1)] if s else [(0, yb - .3, .1), (L, ya - .3, .1), (L, ya + .05, .1), (0, yb + .05, .1)]; w.quad(q, w.N(), 'enrrtr')
        if s and not b.lod:
            [w.box(u - .04, u + .04, low, ya - .3 + (yb - ya) * u / L, 0, .03, 'enrrtr', 0, bottom=False) for u in (3.7, 7.4, 11.1)]; lay(w, [(2.8, 26.6, 2.2, 1.6, 2, 1, (.2, .12, .08)), (6.2, 26.6, 2.2, 1.6, 2, 1, (.2, .12, .08))]); w.box(8., 14., 24.5, 28.6, 0, .12, 'enshade'); [w.box(u - .2, u + .2, low, 28.8, 0, .5, 'enrrbd', 0) for u in (7.9, 10., 12.1, 14.2)]; w.box(7.6, 14.5, 28.6, 28.9, 0, .6, 'enrrtr')
    w = b.side(x0, z0, x1, z1, 's'); L = w.L; F(w, 'enrrbd', low, yb + .15); b.lod or ([w.box(u - .04, u + .04, low, yb - .1, 0, .03, 'enrrtr', 0, bottom=False) for u in (3.7, 7.4, 11.1, 14.8, 18.5, 22.2, 25.9)], w.face(1., 14., 27.6, 28.7, .04, 'dark', G1(1.85, 1.1, 1, 1, (.2, .12, .08)), 7, 1)); w.box(-.1, L + .1, yb - .1, yb + .25, -.3, .12, 'enrrtr', always=True); w.box(2.2, 10.4, 30.5, 31.35, 0, .12, SR, always=True)
    ftext(w, 'Ruby River', 6.3, 31.6, 1.35, .15, 'enrrrv', 'DejaVu Serif', 'bold'); ftext(w, 'steakhouse', 6.3, 30.66, .55, .15, SW, 'DejaVu Serif', 'bold')
    if not b.lod: v = b.side(x0, z0, x1, z1, 'w'); ftext(v, 'Ruby River', 10.6, 30.7, .72, .05, 'enrrrv', 'DejaVu Serif', 'bold'); v.box(8.2, 13., 30.1, 30.5, 0, .06, SR); v.box(-1., 4., low, 26.9, 1.6, 2., 'enrrlow')
    b.box(-38.2, low, 510.5, 2.6, 6.2, 3., B, 'roof')
    # dark red board on the lawn beside the drive (lidar for its place)
    def rb(w, o): ltr(w, 'Ruby River', w.L / 2, 28.38, .42, o, .03, SW, font='Bookman Old Style', weight='bold', sx=.72, tol=.035); ftext(w, 'steakhouse', w.L / 2, 27.98, .24, o + .01, SW, 'Bookman Old Style', 'bold', .05)
    cab(b, (-70.5, 496.9), (-68.1, 495.7), 27.6, 29.15, .3, 'encrsgn', 'encrbrz', rb, .07); [b.bar((x, 25.5, z), (x, 27.65, z), .1, 'encrbrz', 4) for x, z in ((-70.1, 496.7), (-68.5, 495.9))]
# ---------------------------------------------------------------- X-Wife's Place, 465 South 700 East (way/471240147; spAurbhXXg8 35.1 to 35.35 s: west and south sides)
en('xwbd', '#7f443d', .8, 'wood', 1.3, grime=.2); en('xwst', '#574b40', layer='stone', tile=1.6, grime=.3); en('xwbr', '#9a7c62', layer='brick', tile=1.2, alt=lin('#7f6350'), var=.35); en('xwaw', '#93222f', .75); en('xwrf', '#5b4f42', .92, 'slate', 2.); en('xwcr', '#cfc3a8', .8, 'wood', 1.2); en('xwhb', '#5e3a33', layer='brick', tile=1.2, alt=lin('#53332d'), var=.3, grime=.2); en('xwsh', '#4f4138', .92, 'slate', 2.); en('xwpn', '#b9bcb6', .3)
en('xwca', '#a9aba9', .55, 'metal', 2.); en('xwlb', '#64342f', .8, 'none', 3., course=.19, block=9., joint=.02, js=.9, grime=.3, alt=lin('#5c302b'), var=.25); en('xwdk', '#33261f', .8, 'wood', 1.4)
def xwife(b):
    b.m = 'enxwlb'; b.small = .35; low = 24.; K = (-70., 571.3, -64., 581.); T = 31.5; LB = 'enxwlb'
    for d in 'nesw':
        w = b.side(*K, d); w.face(0, w.L, low, 27.6, 0, 'enxwst'); w.face(0, w.L, 27.6, T, 0, LB)
        w.box(-.06, w.L + .06, T - .28, T + .08, -.14, .1, 'enxwca', always=True)
        if not b.lod: w.box(-.09, w.L + .09, T + .04, T + .1, -.16, .14, 'enxwca'); [w.box(k + .3, k + .36, T - .28, T + .04, .1, .13, 'enxwca', bottom=False) for k in range(int(w.L))]; w.box(0, .12, 27.6, T - .28, 0, .035, LB, 0); w.box(w.L - .12, w.L, 27.6, T - .28, 0, .035, LB, 0)
    b.top(rect(*K), T - .1, 'roof'); rtu(b, [(-67.6, 577.4, 1.1, .9, 32.35)], T - .1)
    # the round red awning on its frame, seams across it, the name in white capitals
    for d, a, c in (('w', .8, 9.7), ('s', 0., 5.)):
        w = b.side(*K, d); p = [(0., 28.78), (.32, 28.74), (.62, 28.62), (.86, 28.42), (1.02, 28.14), (1.08, 27.6)] if not b.lod else [(0., 28.75), (.95, 28.25), (1.1, 27.65)]
        for (o0, y0), (o1, y1) in zip(p, p[1:]): w.quad([(a, y1, o1), (c, y1, o1), (c, y0, o0), (a, y0, o0)], w.N(0, o1 - o0, y0 - y1), 'enxwaw')
        for e, s in ((a, -1), (c, 1)): w.s.fan([w.p(e, y, o) for o, y in [(0, 27.62)] + p], [(0, i, i + 1) for i in range(1, len(p))], w.N(s, 0, 0), 'enxwaw')
        if b.lod: continue
        n = round((c - a) / 1.1)
        for k in range(1, n): u = a + (c - a) * k / n; [w.s.bar(w.p(u, y0, o0 + .005), w.p(u, y1, o1 + .005), .014, 'enxwaw', 3) for (o0, y0), (o1, y1) in zip(p, p[1:])]
        w.box(a, c, 27.56, 27.63, .0, 1.09, 'enxwdk'); q = b.wall(*[(w.p(u, 0, 1.09)[0], w.p(u, 0, 1.09)[2]) for u in (w.L, 0)])
        [ltr(q, s_, u, y, h, .0, .012, SW, None, 'Franklin Gothic Demi', 'normal', sx=1.02, tol=.03, lean=.12) for s_, u, y, h in ((("X WIFE'S PLACE", 5.2, 27.7, .46),) if d == 'w' else (("X WIFE'S PLACE", 2.5, 27.72, .34),))]
    # rubble ground floor: small deep windows, a white board under the awning's south end
    w = b.side(*K, 's'); sash(w, [(2., 29.2, .8, 1.5)], SW, .08, 1, 2); w2 = b.side(*K, 'w')
    for v, us in ((w, (2.9,)), (w2, (2.6, 7.4))):
        for u in us: pane3(v, u - .5, u + .5, 25.9, 26.8, .03, 2, (), ZF, .06, .08); b.lod or (v.box(u - .65, u + .65, 26.8, 27.0, 0, .12, 'enxwst'), v.box(u - .62, u + .62, 25.78, 25.9, 0, .14, 'enxwst'))
    b.lod or (w2.box(5.9, 7.1, 27., 27.5, .0, .05, SW), w2.box(7.9, 8.8, 27.05, 27.45, .0, .05, SW))
    # the house behind, its cream gable to the street, boards at the rake, window machines on the north side
    H = (-64., 571.6, -52.6, 580.6); [F(b.side(*H, d), 'enxwhb', low, 32.) for d in 'nes']; w = b.side(*H, 'w'); w.face(0, w.L, T - .2, 32., 0, 'enxwhb'); w.gable(0, w.L, 32., 2.95, 0, 'enxwcr'); b.side(*H, 'e').gable(0, w.L, 32., 2.95, 0, 'enxwcr'); gabr(b, (-64.4, 571.1, -52.2, 581.1), 31.9, 35.05, 'x', 'enxwsh', 'enrrtr', .2)
    if not b.lod:
        w.box(3.95, 5.05, 32.25, 33.75, 0, .06, SW); w.face(4.05, 4.95, 32.35, 33.65, .065, 'dark', G1(.9, 1.3, 1, 2, WH)); w.box(4.05, 4.95, 32.97, 33.03, .065, .09, SW); lap(w, .9, w.L - .9, 32.05, 32.9, .2, 'enxwcr', .0, .015)
        v = b.side(*H, 'n'); sash(v, [(u, 29.9, .95, 1.5) for u in (5.4, 7.6, 9.8)], SW, .08, 1, 2); [v.box(u - .36, u + .36, 29.95, 30.4, .05, .5, 'enrtub') for u in (7.6, 9.8)]; [chim(b, x, z, .75, .7, 33., 35.7, 'enxwhb') for x, z in ((-61.6, 573.4), (-56.4, 573.6))]
    # brick shoulder between the porch roof and the box
    b.extrude(rect(-68.8, 569.7, -66.6, 571.4), low, 30.55, LB, 'enxwca'); b.lod or b.extrude(rect(-68.9, 569.6, -66.5, 571.4), 30.55, 30.67, 'enxwdk', 'enxwdk')
    b.box(-70.9, low, 570.4, .16, 3.4, .16, 'ensyel'); b.lod or b.box(-70.9, 27.4, 570.4, .3, .12, .3, 'ensyel')
    # low northern part of rubble and brick with its steep shake roof to the street
    N_ = (-69.4, 565.2, -51.4, 571.6); [F(b.side(*N_, d), 'enxwst', low, 28.6) for d in 'new']; skin(b, [(-70., 27.35, 564.7), (-70., 27.35, 571.4), (-67., 29.6, 571.4), (-67., 29.6, 564.7)], 'enxwrf', (-1, 1, 0)); b.quad([(-67., 29.6, 564.9), (-51.2, 28.7, 564.9), (-51.2, 28.7, 571.6), (-67., 29.6, 571.6)], (.05, .99, 0), 'roof'); b.quad([(-69.9, 27.4, 564.9), (-67., 29.6, 564.9), (-51.2, 28.7, 564.9), (-51.2, 27.4, 564.9)], (0, 0, -1), 'enxwst')
    if not b.lod:
        for k in range(1, 9):                                                                      # butts of the shakes, row by row
            t = k / 9; x, y = -70. + 3. * t, 27.35 + 2.25 * t; b.quad([(x - .05, y - .005, 564.7), (x - .05, y - .005, 571.4), (x - .05, y + .055, 571.4), (x - .05, y + .055, 564.7)], (-1, 0, 0), 'enxwdk')
            [b.quad([(x - .055, y - .0, z), (x - .055, y - .0, z + .5), (x + .28, y + .27, z + .5), (x + .28, y + .27, z)], (-.6, .8, 0), 'enxwrf') for z in (564.8 + (k * .37) % .9 + j * 1.1 for j in range(6)) if z + .5 < 571.4]
        v = b.side(*N_, 'w'); v.box(-.5, v.L, 27.2, 27.37, .4, .62, 'enxwdk'); [pane3(v, u - .75, u + .75, 25.6, 27.05, .03, 1, (), ZF, .08, .08, m='dark') for u in (1.1, 3.1, 5.1)]
# ---------------------------------------------------------------- ivy-covered stone hall with a tower at the corner of 500 South (no OpenStreetMap outline; spAurbhXXg8 34.9 to 35.15 s: south and west)
en('ivst', '#6b4034', layer='brick', tile=1.2, alt=lin('#5d372d'), var=.35, grime=.25); en('ivy', '#40382a', .95, 'grass', 1.4, grime=.3); en('ivrf', '#4e4d50', .92, 'slate', 2.)
def ivyhall(b):
    b.m = B = 'enivst'; b.small = .4; low = 23.2; I_ = 'enivy'
    H = (-63.2, 590.6, -43.8, 601.6); w = b.side(*H, 'w'); L = w.L; hs = [Hole(5.5, 25.8, 2.6, 3.6, 1, .3, P1(2.6, 3.6, 3, 4, DF, lit=.5), B, (.3, .06), None, None, 8)]
    if b.lod: gend(w, low, 30.3, 33.2, B, hs)
    else: pierced(w, [(0, low), (L, low), (L, 30.3), (L / 2, 33.5), (0, 30.3)], hs, B, 0.)
    b.side(*H, 'e').poly([(0, low), (L, low), (L, 30.3), (L / 2, 33.2), (0, 30.3)], 0, B); [F(b.side(*H, d), B, low, 30.4) for d in 'ns']; gabr(b, (-62.8, 590.2, -43.5, 602.), 30.2, 33.1, 'x', 'enivrf', HD, .2, '1')
    K = (-63.4, 601.6, -56., 608.8); [F(b.side(*K, d), B, low, 33.2) for d in 'nesw']; hipr(b, (-64.4, 600.4, -54.9, 609.9), 32.9, (-59.7, 605.2, -59.6, 605.3), 37.2, 'enivrf', HD, .25)
    M = (-56., 601.6, -43.8, 608.6); b.extrude(rect(*M), low, 29.8, B, 'roof'); b.extrude(rect(-42.4, 584., -26.6, 608.), low, 29.15, 'enivst', 'roof'); b.extrude(rect(-46.2, 584.2, -44.4, 591.2), low, 32.85, 'ensconc2', 'ensconc2')
    # ivy: green sheets that cover the lower walls, thicker at the foot, ragged above
    def iv(w, a, c, y, h=.7, s=.5):
        n = max(2, round((c - a) / (3. if b.lod else s))); top = [(u, y + h * (.55 * math.sin(u * 1.1 + y) + .3 * math.sin(u * 3.1 + a) + .25 * math.sin(u * 7.3))) for u in (a + (c - a) * k / n for k in range(n + 1))]; w.poly([(a, low), (c, low)] + top[::-1], .22, I_)
        for e, q in ((a, -1), (c, 1)): w.quad([(e, low, 0), (e, low, .22), (e, y, .22), (e, y, 0)], w.N(q, 0, 0), I_)
        for (u0, y0), (u1, y1) in zip(top, top[1:]): w.quad([(u0, y0, 0), (u1, y1, 0), (u1, y1, .22), (u0, y0, .22)], (0, 1, 0), I_)
    w = b.side(*K, 's'); iv(w, 0, w.L, 30.); lay(w, [(3.6, 31., 1.7, 1.1, 2, 1, (.25, .1, .07))]); w = b.side(*K, 'w'); iv(w, 0, w.L, 30.2); lay(w, [(3.9, 31., 1.7, 1.1, 2, 1, (.25, .1, .07))]); w = b.side(*M, 's'); iv(w, 0, w.L, 29.2, .4); w = b.side(*H, 'w'); iv(w, 0, 3.6, 28.2); iv(w, 8., w.L, 28.6)
    w = b.side(-42.4, 584., -26.6, 608., 's'); iv(w, 0, w.L, 28.4, .4)
# ---------------------------------------------------------------- old house at 444 South 700 East (way/595951881; spAurbhXXg8 35.25 to 35.35 s from the south-east)
en('h4w', '#c9c3b4', layer='brick', tile=1.2, alt=lin('#bfb8a8'), var=.25, grime=.3); en('h4r', '#33453c', .92, 'slate', 2.); en('h4c', '#a2583a', layer='brick', tile=1.2)
def arch_(u, y, w, h, n=8): return [(u - w / 2, y), (u + w / 2, y)] + [(u + w / 2 * math.cos(k * math.pi / n), y + h - w / 2 + w / 2 * math.sin(k * math.pi / n)) for k in range(n + 1)]
en('h4gut', '#c4bfb0', .6)
en('ivy2', '#6b5a35', .95, 'grass', .9, grime=.15); en('ivg', '#4f6630', .95, 'grass', .9, grime=.15); en('ivg2', '#66743a', .95, 'grass', .9, grime=.15); en('ivr', '#7a4a2c', .95, 'grass', .9, grime=.15)
def house444(b):
    b.m = W = 'enh4w'; b.small = .35; low = 23.6; A = (-133.2, 529.6, -118., 535.6); C = (-131.8, 535.6, -118., 544.4); E = 32.4
    [F(b.side(*A, d), W, low, E) for d in 'new']; hs = [(u, y, .95, 1.75) for u in (2.2, 5.2, 8.6, 11.6) for y in (25.3, 29.2)]
    for q, d, ls in ((C, 's', hs), (C, 'e', [(2.2, 29.2, .95, 1.75), (6.2, 29.2, .95, 1.75), (2.2, 25.3, .95, 1.75), (6.2, 25.3, .95, 1.75)]), (C, 'w', [])):
        w = b.side(*q, d)
        if b.lod or not ls: F(w, W, low, E); ls and sash(w, ls, SW, .07); continue
        w.holes(0, w.L, low, E, [Hole(u, y, a, h, 0, .14, G1(a, h, 1, 1, WH, fw=.01, lit=.4, blinds=.4), W, None, None, None, 6) for u, y, a, h in ls], W)
        for u, y, a, h in ls:                                                                      # double-hung sashes in the reveal, sill, lintel, open shutters with slats
            for y0, y1, o in ((y, y + h * .52, -.13), (y + h * .48, y + h, -.1)): [w.box(*r, o, o + .05, WF_, bottom=False) for r in ((u - a / 2, u - a / 2 + .06, y0, y1), (u + a / 2 - .06, u + a / 2, y0, y1), (u - a / 2, u + a / 2, y0, y0 + .07), (u - a / 2, u + a / 2, y1 - .05, y1))]
            w.box(u - a / 2 - .1, u + a / 2 + .1, y - .12, y, 0, .1, SW); w.box(u - a / 2 - .08, u + a / 2 + .08, y + h, y + h + .16, 0, .04, SW)
            for s in (-1, 1): c = u + s * (a / 2 + .27); w.box(c - .2, c + .2, y - .04, y + h + .04, 0, .045, 'ensblk'); [w.box(c - .15, c + .15, y + .1 + k * .28, y + .24 + k * .28, .045, .06, 'enshade', bottom=False) for k in range(6)]
    hipr(b, (-133.8, 529., -117.4, 536.), E, (-131., 532., -122., 533.), 36.3, 'enh4r', SW, .25); hipr(b, (-132.4, 534.2, -117.4, 545.), E - .05, (-128.6, 538., -121., 540.4), 34.5, 'enh4r', SW, .25); chim(b, -124.6, 533.4, .9, .7, 35., 37.4, 'enh4c'); chim(b, -132., 534.2, .8, .7, 33., 36.9, 'enh4c'); chim(b, -119.6, 543., .7, .7, 32., 34.)
    if not b.lod:
        [b.box(x, y, z, a + .16, .12, d + .16, 'enh4c') for x, z, a, d, y in ((-124.6, 533.4, .9, .7, 37.1), (-132., 534.2, .8, .7, 36.6))]; [v.box(-.6, v.L + .6, E - .02, E + .1, .5, .64, 'enh4gut') for v in (b.side(*A, 'e'), b.side(*C, 'e'), b.side(*C, 's'), b.side(*A, 'n'))]
        for v, h in ((b.side(*C, 's'), 0), (b.side(*C, 'e'), 0)): v.box(0, v.L, E - .5, E - .25, 0, .06, SW)
    # the round-headed window over the entrance, set in a white surround
    w = b.side(*A, 'e'); q = arch_(3., 28.2, 2.4, 3.1); w.poly(arch_(3., 28., 2.9, 3.55), .03, SW); w.poly(q, .05, 'dark')
    if not b.lod: w.edge(arch_(3., 28., 2.9, 3.55), 0, .03, SW); w.band(q, arch_(3., 28.12, 2.6, 3.28), .1, SW, closed=True) if len(q) == len(arch_(3., 28.12, 2.6, 3.28)) else None; [w.box(u - .035, u + .035, 28.2, 31.25 if u == 3. else 30.95, .05, .1, SW, bottom=False) for u in (2.4, 3., 3.6)]; [w.box(1.85, 4.15, y - .035, y + .035, .05, .1, SW, bottom=False) for y in (29.15, 30.1)]; w.box(1.45, 4.55, 27.85, 28., 0, .16, SW)
    # the creeper on the south-east part of the east face is left out: it does not read as leaves at this triangle count
LANDMARKS += [
    L_('liberty_blvd', 'Liberty BLVD apartments, 455 South 700 East', (-10., 512.), 28.2, liberty, [(5, 413, 30.6), (-22, 470, 28.5), (-72, 545, 25.1), (33, 480, 30.4), (22, 590, 25.9)], [17883943], [rect(-19.2, 416., 32., 438.2), rect(-18.4, 438., 29.4, 508.2), rect(-31., 508., 20.4, 563.6), rect(-68.8, 527.6, -30., 563.8), rect(-14.4, 563., 20.4, 607.4)]),
    L_('office_675e500s', 'Office block, 675 East 500 South', (-148., 588.), 23., office, [(-137, 582, 23.2), (-137, 613, 22.5), (-108, 595, 23.8), (-190, 600, 23.)], [], [rect(-165.8, 585.4, -113., 609.8), cw([(-186.2, 596.4), (-175.2, 596.4), (-175.2, 574.4), (-162.2, 574.4), (-162.2, 544.8), (-154., 544.8), (-154., 585.8), (-165.2, 585.8), (-165.2, 613.8), (-186.2, 613.8)])], clear=[rect(-187., 573., -112.5, 614.5)]),
    L_('ruby_river', 'Ruby River Steakhouse', (-54.5, 505.8), 26.4, ruby, [(-73, 505, 26.), (-55, 496, 26.9), (-55, 516, 26.1)], [230134077], [rect(-71.4, 498., -36.8, 513.6)]),
    L_('x_wifes_place', "X-Wife's Place", (-61., 573.), 24.8, xwife, [(-73, 575, 24.5), (-60, 583, 24.6), (-50, 570, 25.5)], [471240147], [rect(-71.2, 564.8, -51.2, 581.4)]),
    L_('ivy_stone_hall', 'Ivy-covered stone hall, 500 South 700 East', (-45., 598.), 24.4, ivyhall, [(-66, 600, 24.), (-45, 611, 24.2), (-25, 590, 25.3)], [], [rect(-64.4, 590., -43.6, 609.9), rect(-46.4, 584., -26.4, 608.2)], clear=[rect(-67., 582.6, -25., 611.5)]),
    L_('house_444s700e', 'House, 444 South 700 East', (-124., 535.), 24.7, house444, [(-112, 538, 25.), (-126, 549, 24.2), (-138, 537, 24.4)], [595951881], [rect(-134.2, 528.8, -117.2, 545.1)], clear=[rect(-158., 440.5, -107.5, 531.4)]),
]
# ================================================================ the south side of 400 South, from Chuck-A-Rama west to 500 East
# Looks: docs/observed_trolley.md section 4 (April 2025, January 2026) and 5Q2tDlBEVRY 471 to 531 s (October 2024)
def ring(b, R, y0, y1, o, m, t=.4, under=None, top=None):
    """A band (fascia) round a rectangle that stands out by o."""
    q = (R[0] - o, R[1] - o, R[2] + o, R[3] + o); [b.side(*q, d).face(0, (q[2] - q[0]) if d in 'ns' else (q[3] - q[1]), y0, y1, 0, m) for d in 'nesw']
    if not b.lod: b.top(rect(*q), y1, top or m, [rect(q[0] + t, q[1] + t, q[2] - t, q[3] - t)]); b.top(rect(*q), y0, under or m, down=True)
def sign(b, p, q, y0, y1, t, face, edge, fn=None):
    """A board standing free between the points p and q (x, z), the same on both sides; fn(wall) letters it."""
    for a, c in ((p, q), (q, p)):
        w = b.wall(a, c); w.box(0, w.L, y0, y1, 0, t / 2, edge, always=True)
        if not b.lod: w.face(.08, w.L - .08, y0 + .08, y1 - .08, t / 2 + .01, face); fn and fn(w)
def oval(w, u, v, ru, rv, o, m, n=14): w.poly([(u + ru * math.cos(k * 2 * math.pi / n), v + rv * math.sin(k * 2 * math.pi / n)) for k in range(n)], o, m)
def logo(w, u, v, s, o):
    """The chili's sign: white name over the red pepper with its green stem."""
    if w.s.lod: return
    ftext(w, "chili's", u - .1 * s, v + .32 * s, .42 * s, o, SW, 'DejaVu Sans', 'bold'); P = [(-1.05, .0), (-.75, -.28), (-.2, -.42), (.35, -.34), (.7, -.1), (.75, .12), (.5, .2), (.1, -.02), (-.4, -.1), (-.8, .0)]
    w.poly([(u + a * s, v + c * s) for a, c in P], o, SR); w.poly([(u + a * s, v + c * s) for a, c in ((.62, .02), (1.05, .1), (1., .32), (.78, .42), (.55, .26))], o + .01, 'enpepper')
en('pepper', '#4f7a3a', .6); en('chbr', '#7b4236', layer='brick', tile=1.2, alt=lin('#6d3a30'), var=.3, grime=.2); en('chaw', '#a23a45', .85); en('chcr', '#cfc9a8', .85); en('chwd', '#a39a76', .75); en('chcap', '#3b3532', .7); en('chdoor', '#7d2424', .6)
en('chred', '#8e2c33', .6, 'plaster', 3., grime=.12); en('chblk', '#1f2021', .5); en('chcre', '#d8d2b4', .6); en('chred2', '#b3242c', .45); en('chgrn', '#5f8a3c', .55)
PEP = [(-1.08, .12), (-1.02, -.02), (-.9, -.17), (-.7, -.31), (-.45, -.41), (-.15, -.46), (.18, -.44), (.46, -.35), (.66, -.2), (.76, -.02), (.76, .14), (.68, .25), (.54, .29), (.4, .24), (.26, .12), (.06, .03), (-.18, 0.), (-.45, .01), (-.7, .06), (-.92, .15)]
def logo3(w, u, v, s, o, d=.12):
    """The chili's sign as it stands on the wall: rounded slab letters over the pepper, green stem and leaves with pale edges."""
    if w.s.lod: return
    slab_(w, [(u + a * s, v + c * s) for a, c in PEP], o, d, SR); w.poly([(u + (-.55 + .42 * a) * s, v + (-.2 + .13 * c) * s) for a, c in ell(0, 0, 1, .55, 8)], o + d + .006, 'enchred2')
    for g, m, e in ((1.16, SW, 0.), (1., 'enchgrn', .012)):
        for P in ([(.62, .24), (.74, .1), (.86, .12), (.98, .3), (1.14, .42), (1.06, .52), (.9, .44), (.78, .34)], [(.6, .28), (.72, .3), (.8, .5), (.72, .7), (.58, .56)], [(.52, .28), (.5, .46), (.34, .6), (.22, .52), (.36, .36)]):
            cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); slab_(w, [(u + (cx + (a - cx) * g) * s, v + (cy + (c - cy) * g) * s) for a, c in P], o, d + e, m)
    ltr(w, "chili's", u - .5 * s, v + .24 * s, .42 * s, o, d, SW, 'ensalu', 'Cooper Black', 'normal', tol=.03)
def chilis(b):
    b.m = B = 'enchbr'; b.small = .4; low = 24.; M = (-196., 418., -178.8, 439.6); R, T = 29.95, 30.3; b.top(rect(*M), R, 'roofwhite'); b.parapet(rect(*M), R, T - R, .3, 'enchcap'); cope(b, rect(*M), T - .04, 'enchcap', .08, .14, .36); CW_ = (.45, .41, .26); KB = 'enchblk'
    def cage(w, u, y, a):                                                                         # January 2026: only the white slatted frames of the awnings are left
        if b.lod: return
        for s in (-1, 1): e = u + s * a / 2; b.bar(w.p(e, y, .06), w.p(e, y - 1.35, .95), .03, WF_, 4); b.bar(w.p(e, y - 1.35, .02), w.p(e, y - 1.35, .95), .025, WF_, 4)
        for k in range(6): t = k / 5; b.bar(w.p(u - a / 2, y - 1.35 * t, .06 + .89 * t), w.p(u + a / 2, y - 1.35 * t, .06 + .89 * t), .028, WF_, 4)
        w.box(u - a / 2, u + a / 2, y - .05, y + .05, 0, .07, WF_)
    # east side: brick with two red fields and their green pictures (a pepper, a star), dark wooden fence of the patio
    w = b.side(*M, 'e'); F(w, B, low, T); F(b.side(*M, 's'), B, low, T); F(b.side(*M, 'n'), B, low, T)
    for z, k in ((424.6, 0), (430.4, 1)):
        u = 439.6 - z; w.box(u - 1.35, u + 1.35, 27.2, 29.1, 0, .06, 'enchred', always=True)
        if not b.lod: s = .62; w.poly([(u + s * x, 28.1 + s * y) for x, y in ([(-a * 1., c * 1.4) for a, c in PEP][::-1] if k else [((1. if i % 2 == 0 else .45) * math.cos(math.pi / 2 + i * math.pi / 5), (1. if i % 2 == 0 else .45) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)])], .075, 'enchgrn')
    # entrance block towards 400 South, the middle standing forward and higher: frames in cream, a slot with a tall pane beside the door, steel bands and uprights in black
    K = (-193., 414.4, -182.4, 418.); b.top(rect(*K), R, 'roofwhite'); cope(b, rect(*K), T + .06, 'enchcap', .08, .14, .36); [F(b.side(*K, d), B, low, T + .1) for d in 'ew']; w = b.side(*K, 'n'); hs = [op(1.9, 26.3, 2., 2.1, B, 2, (.68,), WF_, .16, .09, (.1, .1, .1), lit=.6), op(8.95, 26.3, 1.9, 2.1, B, 2, (.68,), WF_, .16, .09, (.1, .1, .1), lit=.6)]; wall3(w, 0, w.L, low, T + .1, hs, B); [cage(w, u, 29.9, 2.3) for u in (1.85, 8.95)]
    C = (-189.6, 413.4, -185.3, 414.8); b.extrude(rect(*C), low, 31.1, B, 'enchcap'); cope(b, rect(*C), 31.05, 'enchcap', .16, .32, .5); w = b.side(*C, 'n'); L = w.L; m = L / 2
    door(w, m, 25.75, 2, 1.02, 2.25, .03, 'enchdoor', lit=.5); pane3(w, m - 1.35, m + 1.35, 28.12, 28.72, .03, 5, (), WF_, .06, .06)
    if not b.lod:
        w.box(m - 1.42, m + 1.42, 28.0, 28.12, 0, .1, KB); [w.box(u - .07, u + .07, 25.6, 28.9, 0, .12, KB, 0) for u in (m - 1.45, m + 1.45)]; w.box(0, L, 28.82, 28.98, 0, .1, KB); [b.side(*C, d).box(0, 1.4, 28.82, 28.98, 0, .1, KB) for d in 'ew']; ftext(w, '644', m, 29.03, .26, .03, SW)
        w = b.side(*K, 'n'); w.box(0, 3.2, 28.82, 28.96, 0, .07, KB); w.box(7.8, w.L, 28.82, 28.96, 0, .07, KB); v = b.side(*C, 'n'); logo3(v, m, 30.02, .92, .02); [(b.bar(v.p(u, 30.95, .02), v.p(u, 30.98, .95), .022, KB, 3), b.lathe(v.p(u, 0, .95)[0], v.p(u, 0, .95)[2], [(.13, 30.84), (.05, 31.0), (.01, 31.02)], KB, 7), b.top(circle(v.p(u, 0, .95)[0], v.p(u, 0, .95)[2], .06, 6), 30.86, 'lampglow', down=True)) for u in (.7, L - .7)]
        w = b.side(*K, 'n'); w.box(7.05, 7.6, 25.7, 28.7, -.0, .02, 'enshade'); pane3(w, 7.1, 7.55, 25.8, 28.6, .02, 1, (), KF, .05, .06); b.box(-187.45, 25.55, 412.7, 5.2, .18, 1.4, SC, SC)
    # west side: the red field, the black sloping sheet on its gutter, the slanted window wall of nine bays with rafter heads that pass through it
    w = b.wall((-196., 440.), (-196., 416.)); L = w.L; w.face(2., 23.6, 29.2, T, .0, B); w.box(2.2, 23.4, 29.42, 29.98, 0, .05, 'enchred', always=True); q = [(0, 28.75, 3.6), (L, 28.75, 3.6), (L, 29.45, .02), (0, 29.45, .02)]; w.quad(q, w.N(0, 3.6, .7), KB); w.box(0, L, 28.45, 28.78, 3.5, 3.66, KB, always=True); b.lod or w.quad([(L, 28.5, 3.6), (0, 28.5, 3.6), (0, 28.5, 0), (L, 28.5, 0)], (0, -1, 0), KB)
    s = L / 9; w.face(0, L, low, 26.1, 3.3, B); w.quad([(0, 26.1, 3.3), (L, 26.1, 3.3), (L, 28.5, 2.7), (0, 28.5, 2.7)], w.N(0, .25, 1), 'dark', G1(s, 2.48, 2 if b.lod else 1, 1, CW_, fw=.14 if b.lod else .02, lit=.5), [(0, 0), (L, 0), (L, 2.48), (0, 2.48)])
    if not b.lod:
        rib = lambda u, r, h, o, m: [w.quad([(u - r, 26.1, 3.3 + o), (u + r, 26.1, 3.3 + o), (u + r, 26.1 + h, 3.3 + o - .25 * h), (u - r, 26.1 + h, 3.3 + o - .25 * h)], w.N(0, .25, 1), m)] + [w.quad([(u + e * r, 26.1, 3.3), (u + e * r, 26.1, 3.3 + o), (u + e * r, 26.1 + h, 3.3 + o - .25 * h), (u + e * r, 26.1 + h, 3.3 - .25 * h)], w.N(e, 0, 0), m) for e in (-1, 1)]
        for k in range(10):
            u = min(max(s * k, .1), L - .1); rib(u, .1, 2.42, .12, 'enchwd'); k < 9 and rib(u + s / 2, .045, 2.42, .07, 'enchwd')
            w.box(u - .07, u + .07, 28.5, 28.72, 3., 4.02, 'enchwd'); w.quad([(u - .07, 28.72, 4.02), (u + .07, 28.72, 4.02), (u + .07, 29.02, 3.3), (u - .07, 29.02, 3.3)], w.N(0, .7, .3), 'enchwd')
        w.box(0, L, 25.98, 26.14, 3.3, 3.48, 'enchwd'); w.quad([(0, 28.2, 2.9), (L, 28.2, 2.9), (L, 28.42, 2.84), (0, 28.42, 2.84)], w.N(0, .25, 1), 'enchwd'); None
    for e, d in ((0, -1), (L, 1)): w.quad([(e, low, 0), (e, low, 3.3), (e, 28.5, 3.3), (e, 28.5, 0)], w.N(d, 0, 0), B, None, [(0, low), (3.3, low), (3.3, 28.5), (0, 28.5)]); w.s.tri([w.p(e, 28.5, 0), w.p(e, 28.5, 3.55), w.p(e, 29.45, 0)], w.N(d, 0, 0), KB)
    Y_ = (-191., 439.6, -181., 446.); [F(b.side(*Y_, d), B, low, 27.7) for d in 'esw']; w = b.wall((-190.7, 445.7), (-181.3, 445.7)); w.face(0, w.L, low, 27.7, 0, B); b.lod or b.top(rect(*Y_), 27.7, 'enchcap', [rect(-190.7, 439.7, -181.3, 445.7)])
    rtu(b, [(-189, 419.6, 2., 2., 31.7), (-185., 420.4, 1.8, 1.8, 31.1), (-188.6, 427.4, 1.6, 1.6, 31.6), (-182.6, 426.2, 1.8, 2.2, 31.7), (-192.2, 432.6, 1.6, 1.6, 31.2)], R); [vent(b, x, z, R, .7) for x, z in ((-186.4, 432.), (-183.4, 435.4), (-190.6, 424.))]
    # pole sign: a black board with round corners
    for a, c in (((-199., 410.4), (-199., 414.)), ((-199., 414.), (-199., 410.4))): w = b.wall(a, c); L = w.L; (w.box(0, L, 28.85, 31.25, 0, .2, KB, always=True) if b.lod else slab_(w, rnd(0, L, 28.8, 31.3, .5), 0, .2, KB, KB)); b.lod or (slab_(w, rnd(.09, L - .09, 28.89, 31.21, .43), .2, .012, 'enchcap'), logo3(w, L / 2 + .05, 29.85, 1.5, .2, .04))
    pole(b, -199., 412.2, low, 28.9, .13, KB)
en('spfa', '#d3d4d1', .5, 'metal', 1.4); en('sptan', '#b5a78f', .85, 'plaster', 3., grime=.25); en('sppier', '#7f5a48', layer='brick', tile=1.2); en('spcol', '#c6c7c3', .7, 'plaster', 3.); en('spso', '#a6a7a5', .7, 'metal', 2.); en('sppump', '#dfe0dd', .5)
en('spnav', '#2b3354', .5, 'metal', 2.); en('spblu', '#7fa6bf', .4); en('sprib', '#d3d4d1', .5, 'metal', 1.4, course=.19, block=60., joint=.022, js=.9); en('spyel', '#d9b52a', .6)
def speedway(b):
    b.m = TA = 'ensptan'; b.small = .4; low = 25.8; S = (-139.4, 424., -128.8, 440.); W = (-145., 421., -139.4, 431.4); RD = 'ensred'; FA = 'ensprib'
    b.top(rect(*S), 31.2, 'roofwhite')
    for d in 'nesw':
        w = b.side(*S, d)
        if d == 'e': hs = [op(3.2, 27.35, 3.4, 2.5, TA, 3, (.75,), AF, .18, .08, lit=.7), op(11.4, 27.35, 3.4, 2.5, TA, 3, (.75,), AF, .18, .08, lit=.7)]; wall3(w, 0, w.L, low, 30.3, hs, TA); pane3(w, 6.2, 8.8, 27.1, 29.85, .02, 1, (.8,), AF, .09, .08, lit=.8); door(w, 7.5, 27.1, 2, 1.15, 2.15, .04, AF); [w.box(u - .3, u + .3, low, 30., 0, .16, 'ensppier', always=True) for u in (.4, 5.6, 9.2, 13.8)]
        else: F(w, TA, low, 30.3)
    ring(b, S, 30.05, 31.7, .5, FA, .6, 'enspso'); ring(b, S, 31.52, 31.82, .56, RD, .3)
    w = b.side(-139.9, 423.5, -128.3, 440.5, 'e'); ltr(w, 'Speedway', 8., 30.4, .78, .0, .1, SR, font='Franklin Gothic Demi Cond', weight='normal', sx=1.25)
    if not b.lod: [b.top(rect(x - .3, z - .3, x + .3, z + .3), 30.03, 'lampglow', down=True) for x, z in ((-128.6, 428.), (-128.6, 432.4), (-128.6, 436.8), (-133.6, 423.8))]
    # the car wash at the west end: a tunnel with its mouth to the street, a taller board on it, black blowers with bright funnels hung before the mouth
    b.top(rect(*W), 31.1, 'roofwhite'); [F(b.side(*W, d), TA, low, 31.) for d in 'esw']; w = b.side(*W, 'n'); L = w.L; w.face(0, .9, low, 30.3, 0, TA); w.face(L - .9, L, low, 30.3, 0, TA); w.face(.9, L - .9, low, 30.3, 0 if b.lod else -3., 'enshade')
    if not b.lod: w.quad([(.9, low, 0), (.9, low, -3), (.9, 30.3, -3), (.9, 30.3, 0)], w.N(1, 0, 0), TA); w.quad([(L - .9, low, -3), (L - .9, low, 0), (L - .9, 30.3, 0), (L - .9, 30.3, -3)], w.N(-1, 0, 0), TA)
    ring(b, W, 30.2, 31.7, .3, FA, .5, 'enspso'); ring(b, W, 31.55, 31.85, .36, RD, .3); w = b.side(-145.3, 420.7, -139.1, 431.7, 'n'); L = w.L; ltr(w, 'Speedy Wash', L / 2, 30.55, .74, .0, .12, SR, font='Franklin Gothic Demi Cond', weight='normal', sx=1.15); w.box(L - .35, L + .06, 30.2, 31.85, -.3, .06, 'enspnav', always=True)
    if not b.lod:
        w.box(1.2, L - 1.2, 29.05, 30.2, -.3, .02, SA); w.box(1., L - 1., 28.95, 29.1, -.3, .5, 'enspso')
        for u, y in ((1.7, 29.55), (3.2, 29.55), (4.6, 28.3)):
            w.disc(u, y, .42, -.2, .5, KF, 14); R_ = ell(u, y, .42, .42, 14); w.band(ell(u, y, .3, .3, 14), R_, .56, SA, closed=True); w.edge(R_, .46, .56, SA); w.edge(ell(u, y, .3, .3, 14), .3, .56, SA, True); w.poly(ell(u, y, .3, .3, 14), .51, 'enshade'); w.disc(u, y, .1, .5, .6, SA, 8)
        [b.bar((-138.6 + k * .32, 26.6, 422.6), (-138.6 + k * .32, 31.9 - .1 * k, 422.5), .035, 'ensblk', 4) for k in range(3)]; [b.box(-138.6 + k * .32, 31.85 - .1 * k, 422.5, .12, .2, .12, 'enspnav') for k in range(3)]
        v = b.side(*S, 'n'); v.box(8.6, 9.7, 28.6, 29., 0, .08, SR); ftext(v, 'EXIT ONLY', 9.15, 28.72, .16, .09, SW, tol=.06)
    # ice boxes with doors and little roofs, the blue machine at the wall
    for x, z, a, d, h in ((-132., 423., 1.7, .9, 1.9), (-128., 431.2, .9, 1.8, 1.9)): b.box(x, 27.2, z, a, h, d, SW); w = b.side(x - a / 2, z - d / 2, x + a / 2, z + d / 2, 'n' if a > d else 'e'); b.lod or [(w.box(u, u + .74, 27.45, 28.95, 0, .04, SW), w.box(u + .6, u + .64, 28., 28.4, .04, .09, 'ensblk')) for u in (.07, w.L - .81)]
    b.box(-135.4, 27., 421.9, 2.6, 1.9, 1.9, SW); gabr(b, (-136.9, 420.8, -133.9, 423.), 28.9, 29.5, 'x', 'ensbdk', SW, .08); b.lod or (lambda w: [w.box(u, u + 1.1, 27.2, 28.75, 0, .04, SW) for u in (.15, 1.35)])(b.side(-136.7, 420.95, -134.1, 422.85, 'n')); b.box(-129.9, 27.1, 423.5, .95, 1.85, .8, 'enspblu', SK); b.lod or b.side(-130.38, 423.1, -129.42, 423.9, 'n').box(.12, .7, 27.5, 28.75, 0, .03, 'ensblk')
    rtu(b, [(-133.5, 433., 1.8, 1.8, 32.8), (-131.6, 428.6, 1.2, 1.2, 31.9), (-142.4, 425.6, 1.2, 1.2, 31.7)], 31.2); [vent(b, x, z, 31.2, .7) for x, z in ((-136.4, 436.8), (-135.2, 427.4))]
def slg(w, u, y, h, o):
    """The red square with the white striped S."""
    w.box(u - h / 2, u + h / 2, y, y + h, 0, o, SR, always=True); ltr(w, 'S', u, y + h * .14, h * .72, o, .012, SW, font='Franklin Gothic Demi Cond', weight='normal', sx=1.5); b_ = h * .07; w.s.lod or [w.box(u - h * .4, u - h * .26, y + h * k, y + h * k + b_, o, o + .012, SW) for k in (.3, .46, .62)]
def canopy(b):
    b.m = FA = 'ensprib'; b.small = .4; C = (-126.2, 426.7, -110.9, 439.6); low = 25.6; b.top(rect(*C), 32.65, 'roofwhite'); b.top(rect(*C), 32., 'enspso', down=True)
    for d in 'nesw': w = b.side(*C, d); w.face(0, w.L, 32., 32.95, 0, FA); w.box(-.04, w.L + .04, 32.95, 33.2, -.25, .05, SR, always=True); b.lod or (lap(w, 0, w.L, 32., 32.96, .19, 'enspfa', .0, .02), w.box(-.02, w.L + .02, 31.95, 32.04, -.06, .03, 'enspfa'))
    w = b.side(*C, 'e'); slg(w, w.L - 1.15, 32.03, .92, .08); w = b.side(*C, 'n'); slg(w, 1.15, 32.03, .92, .08); b.lod or [w.box(u - .75, u + .75, 31.72, 31.98, 0, .04, SW) for u in (4.8, 11.4)]
    if not b.lod: [b.top(rect(x - .28, z - .28, x + .28, z + .28), 31.97, 'lampglow', down=True) for x in (-124.6, -120.6, -116.8, -112.6) for z in (428.4, 433., 437.8)]
    for x in (-122.6, -115.3):
        for z in (429.7, 436.4):
            b.box(x, low, z, .75, 30.5 - low, .75, 'enspcol'); sq = lambda r: rect(x - .37, z - r, x + .37, z + r)
            for (r0, y0), (r1, y1) in (((.375, 30.2), (.5, 30.8)), ((.5, 30.8), (.8, 31.3)), ((.8, 31.3), (1.4, 31.7)), ((1.4, 31.7), (2.6, 32.02))): b.lod or b.frustum(sq(r0), y0, sq(r1), y1, 'enspcol')
            if b.lod: b.box(x, 30.5, z, .7, 1.55, .7, 'enspcol')
            b.box(x, low, z, 1.3, 27.75 - low, 5., 'enconcp', 'enconcp')
            for s in (-1, 1):
                q = z + s * 1.5; b.box(x, 27.75, q, .7, 1.75, 1., 'ensppump')
                if b.lod: continue
                b.box(x, 29.5, q, .78, .35, 1.08, SR); b.box(x, 27.75, z + s * 2.3, .45, .95, .45, SR, 'ensblk'); bollard(b, x, z + s * 2.75, 27.75, .8)
                for d in 'ew':
                    w = b.side(x - .35, q - .5, x + .35, q + .5, d); w.box(.12, .88, 28.75, 29.35, 0, .03, 'ensblk'); w.face(.2, .55, 28.85, 29.25, .035, 'enspblu')
                    for u in (.2, .5, .8): w.box(u - .07, u + .07, 28.15, 28.5, 0, .09, 'ensblk'); b.bar(w.p(u, 28.2, .07), w.p(u + .05, 27.95, .16), .02, 'ensblk', 3); b.bar(w.p(u + .05, 27.95, .16), w.p(u, 28.7, .04), .02, 'ensblk', 3)
    # the price sign at the corner: red post, flag-like red box with the prices of April 2025, the cream crown cap at its side
    def f(w, o):
        slg(w, w.L / 2 - .55, 34.2, .62, o); ftext(w, 'Speedway', w.L / 2, 33.8, .3, o, SW, 'Franklin Gothic Demi Cond', 'normal')
        for y, t, m in ((32.75, '3.29', 'redglow'), (31.85, '3.49', 'enledg')): w.box(.25, w.L - .25, y, y + .78, 0, o + .02, 'ensblk'); ftext(w, t, w.L / 2 + .2, y + .13, .52, o + .035, m, tol=.05); w.box(.32, .72, y + .24, y + .54, 0, o + .03, SR if y > 32.5 else 'enchgrn')
        w.box(.15, w.L - .15, 31.1, 31.6, 0, o + .01, SW); ftext(w, 'Speedy Wash', w.L / 2, 31.22, .27, o + .02, SR, 'Franklin Gothic Demi Cond', 'normal', .05)
    b.bar((-108.7, low, 416.), (-108.4, 36.9, 415.9), .3, SR, 4); cab(b, (-111.5, 417.25), (-108.6, 416.), 30.95, 35., .45, SR, SR, f, .06)
    w = b.wall((-111.5, 417.25), (-108.6, 416.)); b.lod or [v.disc(u, 33.2, .62, .1, .3, 'enchcre', 18) for v, u in ((w, w.L + .35), (b.wall((-108.6, 416.), (-111.5, 417.25)), -.35))]
en('ledg', '#35d060', .4)
en('wedk', '#2c2c2f', .55); en('wered', '#921f25', .5); en('wetan', '#6f6257', layer='brick', tile=1.2); en('wegr', '#9d9e9c', .8, 'plaster', 3.); en('wewood', '#6d4b35', .75, 'wood', 1.4); en('weslab', '#444548', .6)
en('webd', '#39393c', .6, 'none', 3., course=.2, block=60., joint=.02, js=.9, grime=.15); en('weblue', '#a9c9d8', .5); en('wehair', '#b3301f', .6); en('weskin', '#e8c3a4', .6); en('webase', '#6a6864', .9, 'concrete', 3., grime=.35)
def wgirl(w, u, v, r, o):
    """The badge with the girl's head: blue ring, white field, red plaits."""
    if w.s.lod: return
    w.disc(u, v, r, o - .06, o, 'enweblue', 16); w.poly(ell(u, v, r * .86, r * .86, 14), o + .004, SW); w.poly(ell(u, v + r * .12, r * .52, r * .46, 12), o + .008, 'enwehair')
    for s in (-1, 1): w.poly(ell(u + s * r * .62, v - r * .02, r * .16, r * .26, 7), o + .008, 'enwehair'); w.poly(ell(u + s * r * .5, v + r * .2, r * .1, r * .08, 5), o + .014, 'enweblue')
    w.poly(ell(u, v - r * .06, r * .34, r * .38, 10), o + .012, 'enweskin'); w.poly([(u - r * .34, v - r * .56), (u + r * .34, v - r * .56), (u + r * .2, v - r * .36), (u - r * .2, v - r * .36)], o + .012, 'enweblue')
def wendys(b):
    b.m = D = 'enwebd'; b.small = .4; low = 20.; BZ = (.07, .06, .05); M = (-401.9, 424.6, -391.4, 449.6); R, T = 25.75, 27.05; b.top(rect(*M), R, 'roofwhite'); b.parapet(rect(*M), R, T - R, .3, D); cope(b, rect(*M), T, 'enwedk', .06, .14, .4); WF_S = "Segoe Print"
    for d in 'nesw': w = b.side(*M, d); F(w, D, low, T); w.box(0, w.L, low, 22., 0, .05, 'enwebase', bottom=False, always=True)
    # north end: two rows of tall panes in dark bronze that turn the corner to the west; the light pier with its slot and the strip of brown boards at the east corner
    G_ = (-401.4, 422.2, -391.7, 424.6); n = b.side(*G_, 'n'); L = n.L; n.face(0, L, low, 21.75, 0, 'enwebase'); pane3(n, 2.45, L, 21.75, 26.72, 0, 6, (.62,), ZF, .08, .1, lit=.7); v = b.side(*G_, 'w'); v.face(0, v.L, low, 21.75, 0, 'enwebase'); pane3(v, 0, v.L, 21.75, 26.72, 0, 3, (.62,), ZF, .08, .1, lit=.7); F(b.side(*G_, 'e'), 'enwegr', low, 26.72)
    n.box(.5, 2.45, low, 26.7, -.5, .35, 'enwegr', always=True); n.box(-.1, .5, low, 26.7, -.5, .15, 'enwewood', always=True); b.lod or (pane3(n, 1., 1.95, 22.2, 24.3, .35, 1, (), ZF, .06, .06), pane3(n, 1., 1.95, 24.9, 25.9, .35, 1, (), ZF, .06, .06))
    if not b.lod: door(n, 2.45 + 7.25 / 6 * 2.5, 21.75, 1, 1.12, 2.35, .1, ZF)
    b.quad([(-402.2, 27.3, 420.8), (-390.7, 27.3, 420.8), (-390.7, 27.05, 425.4), (-402.2, 27.05, 425.4)], (0, 1, .04), 'roofwhite'); b.quad([(-402.2, 26.75, 420.8), (-390.7, 26.75, 420.8), (-390.7, 26.7, 425.4), (-402.2, 26.7, 425.4)], (0, -1, 0), 'enweslab'); [b.side(-402.2, 420.8, -390.7, 425.4, d).face(0, 11.5 if d in 'ns' else 4.6, 26.72, 27.28, 0, 'enweslab') for d in 'nesw']
    if not b.lod: [b.side(-402.25, 420.75, -390.65, 425.4, d).box(0, 11.6 if d == 'n' else 4.65, 27.16, 27.3, 0, .03, 'enwedk') for d in 'new']; [b.top(circle(x, 421.6, .1, 7), 26.735, 'lampglow', down=True) for x in (-400., -397.6, -395.2, -392.8)]
    # the red wall: from the ground at the west side through the roof, the name on its street side
    K = (-402.5, 424.8, -397.2, 426.); b.extrude(rect(*K), low, 29.15, 'enwered', 'enwered'); w = b.side(*K, 'n'); ltr(w, "Wendy's", 2.15, 27.75, .72, .02, .09, SW, font=WF_S, tol=.035); wgirl(w, 4.35, 28.2, .52, .12); b.lod or [w.box(u, u + .02, 27.3, 29.15, 0, .008, 'enweslab', 0, bottom=False) for u in (1.77, 3.54)]
    # west side behind it: boards over five low dark panes, a smooth brown pier, then the projecting box with the second name
    w = b.side(*M, 'w'); pane3(w, 1.5, 4.55, 22., 24.7, .03, 5, (), ZF, .07, .1); w.box(1.45, 4.6, 24.7, 24.9, 0, .3, 'enwedk'); w.box(4.6, 5.25, low, T, 0, .12, 'enwetan', always=True); lap(w, 1.4, 4.6, 24.9, T, .4, 'enwedk')
    B_ = (-404., 429.8, -401.9, 435.6); b.extrude(rect(*B_), low, 24.9, 'enwetan', None); b.extrude(rect(-404.12, 429.7, -401.9, 435.7), 24.9, 27.2, D, 'roofwhite'); cope(b, rect(-404.12, 429.7, -401.95, 435.7), 27.2, 'enwedk', .1, .26, .5); w = b.side(*B_, 'w'); L = w.L; w.box(-.05, L + .05, low, 22., 0, .07, 'enwebase', always=True)
    if not b.lod: [(pane3(w, u - .48, u + .48, 22.35, 24.55, .02, 1, (), ZF, .07, .08), w.box(u - .58, u + .58, 22.22, 22.35, 0, .14, 'enwebase')) for u in (1.1, 2.9, 4.7)]; v = b.side(-404.12, 429.7, -401.9, 435.7, 'w'); ltr(v, "Wendy's", 2.55, 25.85, .72, .0, .09, SW, font=WF_S, tol=.035); wgirl(v, 4.85, 26.35, .5, .1); ftext(v, 'QUALITY IS OUR RECIPE', 2.9, 25.3, .22, .02, SW, 'Franklin Gothic Medium', 'normal', .09); w.box(-.1, L + .1, 24.82, 24.94, 0, .2, 'enwedk'); lap(v, 0, 6., 24.95, 27.2, .4, 'enwedk')
    else: lay(w, [(u, 22.35, .96, 2.2, 1, 1, BZ) for u in (1.1, 2.9, 4.7)])
    # the bump on the east side and the low rear part: lidar only, plain
    b.extrude(rect(-391.6, 435.8, -390.9, 442.), low, 27.4, D, 'enwedk'); b.extrude(rect(-400.4, 449.6, -394.6, 453.4), low, 24.4, D, 'roof'); rtu(b, [(-396., 428.2, 3., 2.8, 27.5), (-396.4, 444.4, 3.4, 3.2, 27.4)], R); [vent(b, x, z, R, .8) for x, z in ((-399.6, 437.), (-393.4, 438.4), (-399., 441.))]
    # pole sign: two dark posts, the red box, under it the white letter board with a red head
    def big(w, o): ltr(w, "Wendy's", w.L / 2 - .5, 26.85, .92, o, .05, SW, font=WF_S, tol=.035); wgirl(w, w.L / 2 + 1.55, 27.25, .52, o + .05)
    def brd(w, o): w.box(.1, w.L - .1, 25.05, 25.62, 0, o + .012, 'enwered', bottom=False); ftext(w, 'QUALITY', w.L / 2, 25.34, .23, o + .02, SW, 'Franklin Gothic Medium', 'normal', .08); ftext(w, 'IS OUR RECIPE', w.L / 2, 25.1, .17, o + .02, SW, 'Franklin Gothic Medium', 'normal', .1); [w.face(.14, w.L - .14, y, y + .02, o + .01, 'enwedk') for y in (24.28, 24.52, 24.76, 25.)]
    cab(b, (-410.2, 416.2), (-410.2, 420.8), 26.1, 28.5, .55, 'enwered', 'enwedk', big, .12); cab(b, (-410.2, 417.), (-410.2, 420.), 23.95, 25.75, .4, SW, 'enwedk', brd, .1); [pole(b, -410.2, z, low, 26.15, .1, 'enwedk') for z in (417.3, 419.7)]; bollard(b, -409.3, 416.4, 21.4)
en('atw', '#cfcdc6', .85, 'concrete', 2.4, grime=.2); en('atf', '#2f3337', .6, 'metal', 2.4); en('atb', '#2f9fd6', .4); en('atp', '#9a5a3c', .7, 'wood', 2.)
def att(b):
    b.m = W = 'enatw'; b.small = .4; low = 21.; P = cw([(-377.6, 420.6), (-365.6, 420.6), (-362.6, 424.), (-362.6, 429.6), (-377.6, 429.6)]); R, y0, T = 26.3, 26.0, 27.2; DK = (.05, .05, .055)
    for w in b.walls(P):
        L = w.L
        if w.n[1] < -.9: hs = [gh(u, 22.75, a, 2.6, W, 2, 1, DK) for u, a in ((3.1, 2.7), (7.1, 2.2))]; wall(w, 0, L, low, y0 + .1, hs, W); w.box(9., 11.4, low, 26., 0, .1, 'enatp', always=True); ftext(w, 'AT&T', 3.7, 26.42, .62, .42, SW); w.disc(1.75, 26.72, .5, .36, .43, 'enatb', 12); w.box(4.7, 5.6, low, 26., 0, .14, W); w.box(.0, 1.3, low, 26., 0, .14, W)
        elif w.n[0] > .3:
            ch = w.n[1] < -.3; hs = [gh(L / 2 + s, 22.75, a, 2.6, W, 2, 1, DK) for s, a in (((-.9, 1.9), (1.3, 1.4)) if ch else ((.9, 2.6),))]; wall(w, 0, L, low, y0 + .1, hs, W)
            if not ch: ftext(w, 'AT&T', L / 2 - .1, 26.42, .62, .42, SW); w.disc(L / 2 - 2., 26.72, .5, .36, .43, 'enatb', 12)
        else: F(w, W, low, y0 + .1)
    Q = grow(P, .38); I_ = grow(P, -.1); [w.face(0, w.L, y0, T, 0, 'enatf') for w in b.walls(Q)]; b.top(Q, y0, 'enatf', down=True)
    if b.lod: b.top(Q, T, 'roofwhite')
    else: b.top(P, R, 'roofwhite'); b.top(Q, T, 'enatf', [I_]); [w.face(0, w.L, R, T, 0, 'enatf') for w in [b.wall(*[(v.p(u, 0)[0], v.p(u, 0)[2]) for u in (0, v.L)]) for v in b.walls(I_)]]
    for d in 'nes': w = b.side(-362.4, 430., -354.6, 437., d); w.box(0, w.L, low, 24.8, -.2, 0, W, always=True)
    b.lod or [b.wall((-362.4, 436.8), (-354.8, 436.8)).face(0, 7.6, low, 24.8, 0, W), b.wall((-354.8, 436.8), (-354.8, 430.2)).face(0, 6.6, low, 24.8, 0, W)]
    units(b, [(-369.4, 424.8, 2.4, 1.8, 27.8)], R)
    sign(b, (-383.8, 415.2), (-383.8, 418.3), 26.4, 27.6, .4, 'enatf', 'enatf', lambda w: ftext(w, 'AT&T', w.L / 2, 26.72, .62, .22, SW)); sign(b, (-383.8, 415.5), (-383.8, 418.), 25.1, 26.1, .25, SW, SK)
    for a, c in (((-383.8, 415.8), (-383.8, 417.6)), ((-383.8, 417.6), (-383.8, 415.8))): w = b.wall(a, c); oval(w, .9, 27.95, .95, .62, .2, 'enatf'); b.lod or [w.face(.9 - r, .9 + r, 27.95 + k * .17 - .05, 27.95 + k * .17 + .05, .22, 'enatb') for k, r in ((-2, .28), (-1, .42), (0, .48), (1, .42), (2, .28))]
    b.bar((-383.8, low, 416.8), (-383.8, 26.5, 416.8), .14, SK, 4)
en('crbr', '#74493c', layer='brick', tile=1.2, alt=lin('#683f34'), var=.3, grime=.2); en('crtan', '#a8937c', .85, 'concrete', 3., course=1.15, block=1.15, joint=.02, js=.7, grime=.15); en('crmar', '#7a3a40', .7); en('craw', '#a22c34', .85); en('crter', '#a99c88', .85, 'plaster', 3.)
en('crbrz', '#2a2724', .5, 'metal', 2.); en('crsgn', '#8a1f28', .55)
def caferio(b):
    b.m = B = 'encrbr'; b.small = .4; TA = 'encrtan'; low = 18.6; M = (-485.5, 418.2, -460.9, 443.8); R, yb, T = 25.95, 23.65, 26.2; b.top(rect(*M), R, 'roofwhite'); b.parapet(rect(*M), R, T - R, .25, SA); DS = 'encrbrz'; GC = 'Arial Rounded MT Bold'
    # north: shop windows with a transom at the west corner, brick, two tall dark grids towards the east
    w = b.side(*M, 'n'); L = w.L; hs = [op(3., 20.75, 2.7, 2.8, B, 4, (.34, .67), KF, .16, .06), op(6.6, 20.75, 2.7, 2.8, B, 4, (.34, .67), KF, .16, .06), op(20.6, 21.1, 2.1, 2.3, B, 3, (.62,), WF_, .16, .07), op(23.5, 20.6, 1.7, 2.85, B, 2, (.72,), WF_, .16, .07)]; wall3(w, 0, L, low, yb, hs, B)
    v = b.side(*M, 'w'); hs = [op(3.6, 20.4, 6., 2.7, B, 6, (.45,), WF_, .12, .08)]; wall3(v, 0, v.L, low, yb, hs, B)
    e = b.side(*M, 'e'); hs = [op(u, 20.9, a, 2.4, B, p, (.7,), WF_, .16, .07) for u, a, p in ((6., 4.6, 4), (20.4, 4.6, 4), (15.6, 1.2, 1))] + [op(12.9, 20.3, 2.1, 3., B, 1, (.78,), WF_, .16, .07)]; wall3(e, 0, e.L, low, yb, hs, B); F(b.side(*M, 's'), B, low, yb); door(e, 12.9, 20.3, 2, .98, 2.25, -.12, WF_)
    # the broad band of smooth panels, a dark strip under it, thin metal edge on top; base course
    for d in 'nesw': w = b.side(*M, d); w.box(-.12, w.L + .12, yb, T, -.1, .12, TA, SA, always=True); b.lod or (w.box(-.04, w.L + .04, yb - .34, yb, 0, .05, DS, bottom=False), w.box(-.15, w.L + .15, T - .08, T + .05, -.2, .16, SA))
    e.box(8.4, 17.2, T, 27.0, -.6, .14, TA, SA, always=True); e.box(9.6, 16., 27., 27.85, -.6, .14, TA, SA, always=True); b.lod or [e.box(a - .05, c + .05, y - .1, y + .04, -.62, .19, SA) for a, c, y in ((8.4, 17.2, 27.), (9.6, 16., 27.85))]
    def rio(w, u, v, h, o, d=.05, fit=0.): ltr(w, 'Cafe Rio', u, v, h, o, d, SW, 'ensblk', 'Tempus Sans ITC', 'normal', sx=1.1, tol=.03, fit=fit)
    if b.lod: e.box(10.2, 15.4, 24.9, 27.3, .14, .18, 'encrsgn', always=True)
    else: e.box(10.2, 15.4, 24.9, 27.3, .14, .26, DS); e.box(10.3, 15.3, 25., 27.2, .26, .29, 'encrsgn'); rio(e, 12.8, 25.85, .95, .29, .06); ftext(e, 'MEXICAN GRILL', 12.8, 25.25, .24, .3, SW)
    w = b.side(*M, 'n')
    if not b.lod:
        # names: white letters on a dark shadow plate; the small red board at the east end
        for q, u, h in ((w, 20.1, .82), (v, 3.7, 1.02)): ltr(q, 'Great Clips', u + .05, 24.38 - .05, h, .12, .05, SK, SK, GC, 'normal', tol=.035); ltr(q, 'Great Clips', u, 24.38, h, .17, .07, SW, 'ensalu', GC, 'normal', tol=.03)
        w.box(1.0, 4.2, 23.95, 25.7, .12, .22, 'ensblk'); w.box(1.08, 4.12, 24.03, 25.62, .22, .24, 'encrsgn'); rio(w, 2.6, 24.65, .72, .24, .04, 2.7); ftext(w, 'MEXICAN GRILL', 2.6, 24.25, .15, .25, SW, tol=.11)
        [swan(w, u, 24.0, SK, 1.15, 1.0) for u in (7.6, 10.8, 14., 17.2)]; w.box(15.2, 15.8, 22., 22.5, 0, .02, SW); w.box(15.24, 15.76, 22.32, 22.46, .02, .025, SR)
        for u in (18., 9.2): b.bar(w.p(u, 24.3, .02), w.p(u, 23.7, .9), .025, SK, 3); w.box(u - .18, u + .18, 23.5, 23.72, .82, .9, SK)
        # red strip awning over the west glass, with its valance and brackets
        q = [(.1, 22.95, 1.3), (7., 22.95, 1.3), (7., 23.4, .03), (.1, 23.4, .03)]; v.quad(q, v.N(0, 1, .3), 'encraw'); v.quad([(7., 22.9, 1.3), (.1, 22.9, 1.3), (.1, 23.34, .03), (7., 23.34, .03)], v.N(0, -1, -.3), 'encraw'); v.box(.1, 7., 22.7, 22.96, 1.26, 1.3, 'encraw')
        for u, s in ((.1, -1), (7., 1)): v.s.tri([v.p(u, 22.95, .03), v.p(u, 22.95, 1.3), v.p(u, 23.4, .03)], v.N(s, 0, 0), 'encraw')
        # terrace: plastered wall, pipe rail with posts, step at the west end
        b.extrude(rect(-485.4, 414.6, -470.6, 414.86), low, 21.3, 'encrter', 'encrter'); b.extrude(rect(-485.46, 414.54, -470.54, 414.92), 21.3, 21.38, 'enconcp', 'enconcp'); b.top(rect(-485.4, 414.86, -470.6, 418.2), 20.42, 'enconcp'); b.extrude(rect(-485.4, 414.86, -485.14, 418.2), low, 21.3, 'encrter', 'encrter')
        for y in (21.75, 22.2): b.bar((-485.3, y, 414.73), (-470.7, y, 414.73), .025, SK, 4); b.bar((-485.27, y, 414.73), (-485.27, y, 418.1), .025, SK, 4)
        [b.bar((-485.3 + 1.825 * k, 21.38, 414.73), (-485.3 + 1.825 * k, 22.2, 414.73), .025, SK, 4) for k in range(9)]
    else: v.box(.2, 6.9, 22.7, 23.3, 0, 1.2, 'encraw', always=True)
    rtu(b, [(-481.2, 424.8, 3., 1.8, 27.2), (-475.6, 426.8, 3., 1.8, 27.3), (-471.2, 425., 2., 1.6, 27.), (-470.2, 430.8, 2., 1.6, 26.7), (-471.6, 437.2, 2., 1.8, 27.2)], R); [vent(b, x, z, R, .7) for x, z in ((-466.4, 428.), (-478., 433.), (-464., 438.))]
    # free signs: the low red board on the lawn at the north-east corner, the hanging PARKING board at the west drive
    def low_(w, o): rio(w, w.L / 2, 21.95, .74, o, .03, w.L - .5); ftext(w, 'MEXICAN GRILL', w.L / 2 + .3, 21.55, .17, o + .012, SW, tol=.11)
    Z0, Z1 = 413.5, 416.4
    for p, q in (((-456.3, Z0), (-456.3, Z1)), ((-456.3, Z1), (-456.3, Z0))):
        w = b.wall(p, q); L = w.L; r = [(.1, 20.9), (L - .1, 20.9), (L, 22.75), (L * .75, 22.95), (L * .5, 23.02), (L * .25, 22.95), (0, 22.75)]; slab_(w, r, 0, .16, 'ensblk'); b.lod or (slab_(w, [(L / 2 + (u - L / 2) * .955, 21.96 + (y - 21.96) * .92) for u, y in r], .16, .02, 'encrsgn'), low_(w, .18))
    b.box(-456.3, low, (Z0 + Z1) / 2, .5, 20.95 - low, 2.5, 'enconcp', 'enconcp')
    X0, X1, zz = -485.4, -482.6, 414.2; [b.box(x, low, zz, .16, 22.95 - low, .16, 'encrpst') for x in (X0, X1)]; b.box((X0 + X1) / 2, 22.6, zz, X1 - X0 + .7, .2, .18, 'encrpst')
    for p, q in (((X0 + .3, zz), (X1 - .3, zz)), ((X1 - .3, zz), (X0 + .3, zz))):
        w = b.wall(p, q); L = w.L; w.box(0, L, 21.55, 22.35, 0, .03, 'ensyel', always=True); w.box(0, L, 21.55, 21.76, .03, .036, SR)
        b.lod or (ftext(w, "Smith's", .42, 22.12, .13, .035, SR, 'Georgia', 'bold', .1), ftext(w, 'Marketplace', .46, 21.96, .11, .035, SR, 'Georgia', 'normal', .12), ftext(w, 'PARKING', 1.42, 21.93, .27, .035, SK, 'Franklin Gothic Demi Cond', 'normal', .04), ftext(w, 'NO SEMI TRUCKS ALLOWED', L / 2, 21.6, .11, .04, SW, 'Franklin Gothic Demi Cond', 'normal', .12), [b.bar(w.p(u, 22.35, 0), w.p(u, 22.62, 0), .012, 'ensblk', 3) for u in (.2, L - .2)])
en('crpst', '#4a3a2e', .8, 'wood', 1.4)
en('mfband', '#8f8371', .85, 'plaster', 3., grime=.2); en('mfpier', '#b0a48f', .85, 'plaster', 3., grime=.2); en('mfcor', '#cbc4b2', .8); en('jmblue', '#2a4a8c', .5)
en('mfcor2', '#a99e88', .85, 'plaster', 3., grime=.2); en('mfsgn', '#8f3a2c', .6)
def mattress(b):
    b.m = P = 'enmfpier'; BD = 'enmfband'; b.small = .4; low = 16.8; M = (-524.3, 418.2, -505.3, 452.); R, yb, T = 22.55, 20.95, 22.95; b.top(rect(*M), R, 'roofwhite'); b.parapet(rect(*M), R, T - R, .3, BD); w = b.side(*M, 'w'); n = b.side(*M, 'n'); GF = 'Franklin Gothic Heavy'
    hs = [op(5.4, 18.25, 9., 2.7, P, 6, (), KF, .16, .08), op(26.4, 18.25, 10.2, 2.7, P, 7, (), KF, .16, .08)]; wall3(w, 0, w.L, low, yb, hs, P)
    hs = [op(13.9, 18.4, 9., 2.55, P, 6, (), KF, .16, .08)]; wall3(n, 0, n.L, low, yb, hs, P); F(b.side(*M, 'e'), P, low, yb); F(b.side(*M, 's'), P, low, yb)
    door(w, 5.4 + 1.5, 18.25, 1, 1.15, 2.3, -.1, KF); door(w, 26.4, 18.25, 1, 1.15, 2.3, -.1, KF)
    for d in 'nesw':                                                                              # band, line at its foot, cornice in three steps
        v = b.side(*M, d); v.box(-.1, v.L + .1, yb, T - .42, -.1, .1, BD, 0, always=True); v.box(-.28, v.L + .28, T - .16, T + .02, -.35, .28, 'enmfcor', always=True)
        if not b.lod: v.box(-.21, v.L + .21, T - .3, T - .16, -.1, .21, 'enmfcor', 0); v.box(-.15, v.L + .15, T - .42, T - .3, -.1, .15, 'enmfcor2', 0); v.box(-.14, v.L + .14, yb - .1, yb + .07, 0, .16, 'enmfcor')
    if not b.lod: [(v.box(a, c, 18.95, 19.05, -.05, -.03, SR), v.box(a, c, 19.05, 19.2, -.05, -.03, SW), v.box(a, c, 19.2, 19.28, -.05, -.03, SR)) for v, a, c in ((w, .95, 9.85), (n, 9.45, 18.35))]
    # the entrance piece over the dark porch
    K = (-527.6, 429.4, -524.3, 436.4); b.extrude(rect(*K), yb - .1, 23.45, BD, 'roofwhite'); b.top(rect(*K), yb - .1, 'enmfcor', down=True); [b.box(-527.15, low, z, .9, yb - .1 - low, .9, P) for z in (429.85, 435.95)]; w.face(11.4, 18., low, yb, .02, 'enshade'); cope(b, rect(*K), 23.35, 'enmfcor', .16, .18, .4)
    if not b.lod: v = b.side(*K, 'w'); v.box(-.12, v.L + .12, 23.2, 23.35, -.1, .12, 'enmfcor2', 0); v.box(-.1, v.L + .1, yb - .12, yb + .05, 0, .1, 'enmfcor'); pane3(w, 12.6, 16.6, 18.15, 20.7, .04, 4, (.78,), KF, .08, .08); door(w, 14.6, 18.15, 2, .98, 2., .06, KF); [b.box(-527.15, low, z, 1.05, 18.5 - low, 1.05, 'enconcp', 'enconcp') for z in (429.85, 435.95)]
    # names in one line: MATTRESS light, FIRM heavy with a yellow stroke under it
    for v, u in ((w, 5.4), (n, 14.6)):
        ltr(v, 'MATTRESS', u - 1.15, 21.55, .55, .1, .1, SW, 'ensblk', 'Arial', 'bold', sx=1.0, tol=.025); ltr(v, 'FIRM', u + 2.05, 21.55, .68, .1, .1, SW, 'ensblk', GF, 'normal', sx=1.05, tol=.025)
        b.lod or slab_(v, [(u + 1.0, 21.4), (u + 2.2, 21.33), (u + 3.2, 21.36), (u + 3.2, 21.44), (u + 2.2, 21.42), (u + 1.0, 21.46)], .1, .06, 'ensyel')
    # the round-ended blue badge of the sandwich shop
    if b.lod: oval(w, 27., 21.75, 1.75, .72, .13, 'enjmblue')
    else: slab_(w, ell(27., 21.75, 1.7, .74, 22), .1, .1, 'encraw'); w.poly(ell(27., 21.75, 1.58, .63, 20), .206, SW); w.poly(ell(27., 21.75, 1.53, .59, 20), .212, 'enjmblue'); ltr(w, "Jersey Mike's", 27., 21.74, .3, .212, .03, SW, None, 'Brush Script MT', 'normal', sx=1.15, tol=.03); ftext(w, 'SUBS', 27., 21.36, .24, .22, SW, tol=.05)
    rtu(b, [(-519., 429., 2., 1.6, 24.2), (-512.8, 429.2, 2.4, 1.6, 23.4), (-518.5, 440.6, 1.8, 1.8, 24.4), (-516., 446., 1.6, 3., 23.7)], R); [vent(b, x, z, R, .6) for x, z in ((-510., 436.), (-513., 442.))]
    # low sign at the corner of the drive: cream block on a tan foot
    X = -526.6; b.box(X, low, 413.2, .5, 18.75 - low, 2.8, 'enmfband', 'enmfband')
    def lowsg(w, o): w.box(.15, w.L - .15, 19.65, 20.2, 0, o + .02, 'enmfsgn'); ftext(w, 'MATTRESS', .98, 19.8, .2, o + .03, SW, 'Arial', 'bold', .06); ftext(w, 'FIRM', 1.96, 19.8, .25, o + .03, SW, GF, 'normal', .06); w.box(.15, w.L - .15, 18.9, 19.55, 0, o + .012, SW); ftext(w, "Jersey Mike's", w.L / 2, 19.2, .27, o + .02, 'enjmblue', 'Brush Script MT', 'normal', .04); ftext(w, 'SUBS', w.L / 2, 18.95, .17, o + .02, SR, tol=.06)
    cab(b, (X, 411.9), (X, 414.5), 18.7, 20.35, .42, 'enmfcor', 'enmfcor', lowsg, .06)
en('cywall', '#83796d', .85, 'plaster', 3., grime=.15); en('cyred', '#80293a', .55); en('cywh', '#d9d8d2', .75, 'concrete', 2.4, course=.45, block=5., joint=.02, js=.6); en('cyrf', '#6d7073', .92, 'slate', 2.4)
def cyprus(b):
    b.m = W = 'encywall'; b.small = .4; WQ, RD = 'encywh', 'encyred'; low = 15.8; x0, z0, x1, z1 = -618.2, 417.8, -596.4, 440.8; E, y1, y2 = 24.6, 21.05, 21.95; zv = 433.6
    f = lambda u, y, a, h, p, q: gh(u, y, a, h, W, p, q, WH, fw=.09)
    def corner(w, u0, u1, lo=low): w.box(u0, u1, lo, E, -.1, .1, WQ, 0)                           # rusticated white corner piers
    n = b.side(x0, z0, x1, z1, 'n'); L = n.L; US = ((4.2, 1.5), (7., 1.5), (13., 1.5), (15.8, 1.5), (19.6, 1.3)); hs = [f(u, y, a, 2.15, 2, 4) for u, a in US for y in (18.55, 22.15)] + [f(1.1, y, .9, 2.15, 1, 4) for y in (18.55, 22.15)]
    wall(n, 0, L, low, E, hs, W); [corner(n, a, c) for a, c in ((-.1, .45), (1.75, 2.15), (L - .5, L + .1))]
    e = b.side(x0, z0, x1, z1, 'e'); L = e.L; g = z1 - zv; up_ = [f(z1 - z, 22.15, 2., 2.15, 3, 4) for z in (428.4, 431.6)] + [f(z1 - 418.9, 22.15, .9, 2.15, 1, 4)]; lo_ = [f(z1 - 429., 18.55, 2., 2.15, 3, 4), gh(z1 - 424., 17.75, 2.4, 3., W, 3, 2, WH), f(z1 - 418.9, 18.55, .9, 2.15, 1, 4)]
    wall(e, 0, L, 21.05, E, up_, W); wall(e, g, L, low, 21.05, lo_, W); [corner(e, a, c, y) for a, c, y in ((L - .45, L + .1, low), (L - 2.15, L - 1.75, low), (-.1, .5, 21.05), (2.2, 2.7, 21.95))]; lay(e, [(1.35, 22.1, 1.6, 2.2, 2, 4, WH)])
    w = b.side(x0, z0, x1, z1, 'w'); w.face(0, zv - z0, low, E, 0, W); w.face(zv - z0, w.L, 21.05, E, 0, W); corner(w, -.1, .5); s = b.side(x0, z0, x1, z1, 's'); s.face(0, s.L, 21.05, E, 0, W)
    # the drive-through under the south part of the upper floor
    b.wall((x1, zv), (x0, zv)).face(0, x1 - x0, low, 21.05, 0, W); b.top(rect(x0, zv, x1, z1), 21.05, WQ, down=True); [b.box(x, low, z1 - .5, .8, 21.1 - low, .8, WQ) for x in (x0 + .5, -607.3, x1 - .5)]
    for v, a, c in ((n, -.12, n.L + .12), (e, 7.6, e.L + .12), (w, -.12, z1 - z0 + .12)): v.box(a, c, y1, y2, 0, .14, RD, always=True); b.lod or v.box(a, c, y1 - .16, y1, 0, .12, 'enhgs')
    e.box(-.12, 7.6, y1 - .1, y2, 0, .14, 'enhgs', always=True); s.box(-.12, s.L + .12, y1 - .1, y2, 0, .14, 'enhgs', always=True); ftext(e, 'EXIT ONLY', 5.6, 21.25, .42, .16, SW)
    for v, u in ((e, z1 - 420.8), (n, 4.4)): ftext(v, 'CYPRUS', u, 21.25, .55, .16, SW); b.lod or v.poly([(u - 2.45, 21.5), (u - 2.05, 21.1), (u - 1.65, 21.5), (u - 2.05, 21.9)], .16, SW)
    ftext(n, 'INVESTMENT SERVICES', 14.4, 21.4, .2, .16, SW); ftext(n, 'INSURANCE SERVICES', 9.6, 21.4, .2, .16, SW)
    stairs(e, z1 - 425.8, z1 - 422.2, 17.2, 17.75, .1, 1.6, SC)
    # broad eave, hipped roof with a flat well on the west side and one with machines on the south slope
    ring(b, (x0, z0, x1, z1), E, 25.1, 1., SW, 1., SW); hipr(b, (-619.2, 416.8, -595.4, 441.8), 25.12, (-606.2, 428.4, -605.2, 429.4), 28.3, 'encyrf', SW, 0)
    b.extrude(rect(-619.3, 422.8, -609.2, 431.), 25.1, 27.15, 'encyrf', 'roofwhite'); b.extrude(rect(-608.8, 434.4, -602., 438.6), 25.3, 26.6, 'encyrf', 'roofwhite'); units(b, [(-606.6, 436.6, 2.4, 1.6, 27.3), (-603.6, 436.4, 1.8, 1.4, 27.1)], 26.6)
    # pole sign at the west drive: white square post, dark red box with the mark, a green running-light strip, a black letter board
    def cyp(w, o): ltr(w, 'CYPRUS', w.L / 2 + .45, 22.3, .46, o, .03, SW, font='Copperplate Gothic Bold', weight='normal', sx=.95); w.poly([(.3, 22.52), (.62, 22.2), (.94, 22.52), (.62, 22.84)], o + .01, SW); w.poly([(.48, 22.52), (.62, 22.38), (.76, 22.52), (.62, 22.66)], o + .014, 'encyred')
    cab(b, (-635.3, 416.6), (-635.3, 420.2), 21.85, 23.2, .5, 'encyred', 'encyred', cyp, .06); cab(b, (-635.3, 416.7), (-635.3, 420.1), 21.3, 21.8, .4, 'ensblk', SW, lambda w, o: w.box(.2, w.L - .2, 21.42, 21.68, 0, o, 'enledg'), .06); cab(b, (-635.3, 416.7), (-635.3, 420.1), 20.1, 21.22, .4, 'ensblk', SW, None, .07); b.box(-635.3, 15., 418.4, .42, 5.2, .42, SW)
en('gyst', '#b8a98f', layer='stone', tile=2.4, grime=.2); en('gyf', '#3b4653', .6, 'metal', 2.); en('gyblue', '#2b50a0', .5)
def goodyear(b):
    b.m = S = 'engyst'; b.small = .4; low = 15.; A = (-606.4, 457.4, -599.6, 470.); M = (-638.6, 457.4, -606.4, 470.); b.top(rect(*M), 21.7, 'roof'); b.parapet(rect(*M), 21.7, .25, .25, 'engyf'); [F(b.side(*M, d), S, low, 21.9) for d in 'nesw']; b.top(rect(*A), 21.1, 'roof')
    [F(b.side(*A, d), S, low, 20.4) for d in 'ns']; w = b.side(*A, 'e'); hs = [gh(u, 17.4, 2.6, 2.4, S, 2, 1, TN) for u in (2.2, 5.6, 9.4)]; wall(w, 0, w.L, low, 20.4, hs, S)
    for d in 'nes': v = b.side(*A, d); v.box(-.35 if d != 's' else 0, v.L + (.35 if d != 'n' else 0), 20.3, 21.5, -.1, .35, 'engyf', always=True)
    ftext(w, 'GOODYEAR', 9.4, 20.6, .62, .37, 'ensyel', 'DejaVu Sans', 'bold'); b.extrude(rect(-640.2, 458., -638.6, 469.6), low, 18.8, S, 'roof')
    sign(b, (-599.5, 446.7), (-594.2, 446.7), 21.1, 22.75, .4, 'engyblue', 'engyblue', lambda w: ftext(w, 'GOODYEAR', w.L / 2, 21.65, .57, .22, 'ensyel', 'DejaVu Sans', 'bold')); b.bar((-596., low, 446.7), (-596., 21.2, 446.7), .2, 'ensyel', 4)
en('lzbr', '#7a4839', layer='brick', tile=1.2, alt=lin('#6b3d31'), var=.3, grime=.25); en('lzcr', '#ddd3b8', .7); en('lzbl', '#4a5262', .6); en('lzrd', '#6d2428', .6)
en('lzbox', '#5f6063', .7, 'metal', 2.); en('lzov', '#d8cba6', .7); en('lzyl', '#d6a62a', .5)
def litzas(b):
    b.m = B = 'enlzbr'; b.small = .35; low = 27.6; K = (-25.6, 412.4, -18.7, 441.8); flat(b, rect(*K), 32.95, 33.2, 'enlzcr', 'roofwhite', .3); cope(b, rect(*K), 33.16, 'enlzcr', .07, .1, .36); w = b.side(*K, 'w'); CG = 'Copperplate Gothic Bold'
    US = (3., 5.6, 8.2, 10.8, 13.4); hs = [op(u, 29.7, 1.75, 2.4, B, 3, (.3, .6), WF_ if k != 2 else KF, .18, .06, None, 1, lit=.5) for k, u in enumerate(US) if k != 2] + [op(8.2, 28.95, 1.75, 3.15, B, 1, (.7,), KF, .18, .08, None, 1, lit=.4)]; wall3(w, 0, w.L, low, 33.2, hs, B); [F(b.side(*K, d), B, low, 33.2) for d in 'nes']
    if not b.lod:
        door(w, 8.2, 28.95, 1, 1.55, 2.15, -.14, 'enlzrd')
        for k, u in enumerate(US): o = ell(u, 29.7 + 2.4 - .875 if k != 2 else 28.95 + 3.15 - .875, 1.1, 1.1, 11, 0., math.pi); i = ell(u, o[0][1], .875, .875, 11, 0., math.pi); w.band(i, o, .04, 'enlzbr2'); w.edge(o, 0, .04, 'enlzbr2', closed=False); k != 2 and w.box(u - 1., u + 1., 29.55, 29.7, 0, .1, 'enconcp')
    for v, u in ((b.side(*K, 'n'), 4.9), (w, 24.6)):
        r = [(u + s * (1.45 + .3 * math.cos(t)), 32.45 + .3 * math.sin(t)) for s, ts in ((1, (-1.57, -.8, 0, .8, 1.57)), (-1, (1.57, .8, 0, -.8, -1.57))) for t in ts]
        if b.lod: v.poly(r, .06, SW); continue
        slab_(v, r, 0, .09, SW); v.poly([(u + (a - u) * .965, 32.45 + (c - 32.45) * .86) for a, c in r], .094, 'enlzbl'); v.poly([(u + (a - u) * .95, 32.45 + (c - 32.45) * .78) for a, c in r], .098, SW); [ftext(v, s_, u + e, 32.31, h, .104, 'enlzbl', CG, 'normal', .03) for s_, e, h in (("L", -1.38, .31), ("ITZA'S", -.62, .24), ('P', .36, .31), ('IZZA', .96, .24))]
    # roof: the grey drum, white boxes and pipes
    b.lathe(-22.6, 418., [(.75, 33.), (.75, 34.), (.62, 34.05), (.62, 34.2), (.2, 34.4)], SA, 12); rtu(b, [(-20.6, 415.2, 1.2, 1.2, 33.6), (-22., 435.6, 1.3, 2.4, 33.75), (-23.6, 426., 1.2, 1.6, 33.7)], 32.95); [vent(b, x, z, 32.95, .8, .07, SW) for x, z in ((-21., 421.), (-23.9, 430.6), (-20.4, 432.))]; b.lod or b.bar((-24.6, 33.1, 420.), (-24.6, 33.1, 432.), .07, SW, 6)
    # the pole sign: three posts; an empty frame with the torn red rest, the cream oval with the name, under it Hires' oval with the yellow arrow through it
    X = -30.8; [b.bar((X, low, z), (X, 38.2, z), .085, 'enlzrd', 4) for z in (412.6, 414.5, 416.4)]; [b.bar((X, y, 411.7), (X, y, 417.3), .13, 'enlzrd', 4) for y in (36.15, 38.1)]; [b.bar((X, 36.15, z), (X, 38.1, z), .13, 'enlzrd', 4) for z in (411.7, 417.3)]
    for s, (a, c) in enumerate((((X, 411.7), (X, 417.3)), ((X, 417.3), (X, 411.7)))):
        w = b.wall(a, c); m = 2.8; fl = 1 if w.n[0] > 0 else -1; hm = m - fl * .75                 # Hires' oval sits towards the south
        slab_(w, ell(m, 34.35, 2.65, .88, 24), 0, .16, 'enlzov', 'enlzbox') if not b.lod else oval(w, m, 34.35, 2.65, .88, .16, 'enlzov', 14)
        slab_(w, ell(hm, 32.35, 2.55, .8, 24), 0, .14, 'enlzov', 'enlzbox') if not b.lod else oval(w, hm, 32.35, 2.55, .8, .14, 'enlzov', 14)
        if b.lod: continue
        w.poly([(.3, 36.95), (.9, 37.02), (1.5, 36.9), (2.3, 36.98), (3.1, 36.86), (4., 36.98), (4.6, 36.9), (5.3, 37.), (5.3, 37.5), (4.7, 37.72), (4.2, 37.55), (3.5, 37.78), (2.9, 37.6), (2.1, 37.8), (1.4, 37.62), (.8, 37.76), (.3, 37.55)], .02, SR)
        w.band(ell(m, 34.35, 2.5, .76, 24), ell(m, 34.35, 2.58, .82, 24), .165, 'enlzbox', closed=True); [ftext(w, s_, m + e, 34.03, h, .17, 'enlzbox', CG, 'normal', .03) for s_, e, h in (('L', -1.5, .85), ("ITZA'S", .35, .64))]
        slab_(w, [(m - .5, 35.18), (m - .3, 35.42), (m, 35.3), (m + .3, 35.42), (m + .5, 35.18), (m, 35.24)], 0, .06, 'enlzbox'); w.band(ell(hm, 32.35, 2.4, .68, 24), ell(hm, 32.35, 2.48, .74, 24), .145, 'enlzbox', closed=True)
        ftext(w, 'Hires', hm, 32.5, .5, .15, 'enhibl', 'Bookman Old Style', 'bold', .035); ftext(w, 'Big H', hm + .3, 31.8, .46, .15, 'enhibl', 'Bookman Old Style', 'bold', .035)
        e = -fl; [w.box(min(p, q), max(p, q), 32.3, 32.42, 0, .19, 'enlzyl') for p, q in ((hm + e * 2.5, hm + e * 3.3), (hm - e * 2.5, hm - e * 3.1))]; t = hm + e * 3.3; slab_(w, [(t, 32.85), (t, 31.9), (t + e * .85, 32.36)][::1 if e < 0 else -1], 0, .16, 'enlzyl')
en('lzbr2', '#4f2d24', .88, course=.4, block=.1, joint=.01, js=.6, grime=.2)
en('higr', '#55575a', .85, 'concrete', 2.4, course=.2, block=.4, joint=.012, js=.6, grime=.15); en('hired', '#8d1f26', .55); en('hist', '#c9bda2', layer='stone', tile=2.2); en('hibl', '#2b3f7a', .5); en('hibun', '#b9793a', .6)
en('hiblk', '#d9cfae', .85, 'concrete', 2., grime=.3); en('hiwht', '#e6e4dc', .5); en('hired2', '#5e171c', .55)
def burger(w, u, v, s, o, d=.1):
    """The painted hamburger: buns, meat, a green leaf, on its blue-edged wedge."""
    if w.s.lod: return
    slab_(w, [(u - 1.15 * s, v - .62 * s), (u + 1.05 * s, v - .42 * s), (u + 1.05 * s, v - .3 * s), (u - 1.15 * s, v - .46 * s)], o, d * .5, 'enhibl'); slab_(w, ell(u, v - .28 * s, .8 * s, .2 * s, 14), o, d, 'enhibun'); slab_(w, [(u - .86 * s, v - .2 * s), (u + .86 * s, v - .2 * s), (u + .84 * s, v - .02 * s), (u - .84 * s, v - .02 * s)], o, d + .02, 'enhimt')
    slab_(w, [(u - .95 * s, v + .0 * s), (u - .6 * s, v - .08 * s), (u - .3 * s, v + .0 * s), (u, v - .09 * s), (u + .35 * s, v + .0 * s), (u + .65 * s, v - .08 * s), (u + .95 * s, v + .02 * s), (u + .85 * s, v + .1 * s), (u - .85 * s, v + .1 * s)], o, d + .035, 'enchgrn'); slab_(w, [(u - .85 * s, v + .08 * s)] + ell(u, v + .08 * s, .85 * s, .52 * s, 12, 0., math.pi), o, d + .01, 'enhibun')
en('himt', '#5b3524', .7)
def hires(b):
    b.m = W = 'enhigr'; RD = 'enhired'; b.small = .35; low = 25.8; Y, y0 = 30.6, 30.05; O = cw([(-70.4, 448.), (-60.8, 448.), (-60.8, 451.8), (-51.2, 451.8), (-51.2, 461.2), (-52.6, 461.2), (-52.6, 465.2), (-70.4, 465.2)]); b.top(O, Y - .05, 'roofwhite'); b.top(O, y0, 'enhgs', down=True); BF = 'Cooper Black'
    # the red edge: three thin strips stepping out one over the other; on the west it runs in one long shallow wave
    for w in b.walls(O):
        if w.n[0] < -.9 and w.L > 15: continue
        w.box(-.12, w.L + .12, y0, Y + .15, -.2, .02, RD, always=True)
        if not b.lod: [w.box(-.12 - o, w.L + .12 + o, y0 + k * .23 + .02, y0 + k * .23 + .19, .0, .06 + o, RD) for k, o in ((0, 0.), (1, .06), (2, .12))]
    q = b.wall((-70.4, 465.2), (-70.4, 448.)); PR = [(-.15, 0.), (4.3, .1), (8.8, .34), (12.6, .5), (15.2, .3), (17.35, .06)]
    for (a, ha), (c, hc) in zip(PR, PR[1:]):
        for k in range(1 if b.lod else 3):
            o = .06 + .06 * k; lo, hi = (y0, Y + .15) if b.lod else (y0 + k * .23 + .02, y0 + k * .23 + .19); q.quad([(a, lo + ha, o), (c, lo + hc, o), (c, hi + hc, o), (a, hi + ha, o)], q.N(), RD)
            if not b.lod: b.quad([q.p(a, hi + ha, -.2), q.p(c, hi + hc, -.2), q.p(c, hi + hc, o), q.p(a, hi + ha, o)], (0, 1, 0), RD); b.quad([q.p(a, lo + ha, -.2), q.p(c, lo + hc, -.2), q.p(c, lo + hc, o), q.p(a, lo + ha, o)], (0, -1, 0), RD)
        q.quad([(a, y0, -.02), (c, y0, -.02), (c, Y + .1 + hc, -.02), (a, Y + .1 + ha, -.02)], q.N(), 'enhired2'); q.quad([(c, y0, -.2), (a, y0, -.2), (a, Y + .1 + ha, -.2), (c, Y + .1 + hc, -.2)], q.N(0, 0, -1), 'enhired2')
    # grey parapet of the block behind the edge
    P = (-69.4, 452.2, -52.8, 464.8); b.extrude(rect(*P), Y - .1, 31.25, W, 'roofwhite'); cope(b, rect(*P), 31.2, 'enhgs', .04, .08, .25)
    # the block: four tall black panes at the north end of the west wall, painted block, a ragged field of split stone, the name in thick letters
    K = (-69.4, 452.6, -53.4, 464.4); w = b.side(*K, 'w'); L = w.L; hs = [op(2.85, 27.35, 4.3, 2.65, W, 4, (.8,), WF_, .3, .07, lit=.6)]; wall3(w, 0, L, low, y0 + .05, hs, W); [F(b.side(*K, d), W, low, y0) for d in 'nes']; door(w, 2.85, 27.35, 2, 1.02, 2.1, -.22, WF_)
    if not b.lod:
        rows = [(.2, 1.7), (0, 1.9), (0, 2.1), (.2, 2.1), (.2, 1.9), (0, 1.9), (.4, 2.1), (.4, 1.5)]
        for k, (a, c) in enumerate(rows): y = 28.22 + .21 * k; n = max(1, round((c - a) / .42)); [w.box(5.5 + a + (c - a) * j / n + .012, 5.5 + a + (c - a) * (j + 1) / n - .012, y + .012, y + .198, 0, .05 + .02 * ((j * 7 + k * 3) % 3), 'enhiblk', bottom=False) for j in range(n)]
        w.box(5.15, 5.45, 28.1, 28.4, 0, .02, 'enhibl')
        for s_, u, h in (('Hires', 8.28, .6), ('Big H', 10.98, .6)): ltr(w, s_, u + .04, 28.86, h, .05, .06, 'ensblk', 'ensblk', BF, 'normal', tol=.035, fit=1.55); ltr(w, s_, u, 28.9, h, .11, .06, 'enlzcr', 'ensblk', BF, 'normal', tol=.03, fit=1.55)
        burger(w, 9.63, 29.1, .46, .05, .14)
    for x, z in ((-69.8, 448.6), (-65.6, 448.6), (-61.4, 448.6), (-56.4, 452.2), (-51.8, 452.4), (-51.8, 456.6), (-51.8, 460.6)): pst(b, x, z, low, y0, .07, SW, 4, False); b.lod or b.box(x, low, z, .5, 28.2 - low, .5, 'enconcp', 'ensyel')
    if not b.lod:                                                                                 # price board at the north-west post, lamps under the drive-in roof
        [w_.box(.0, 1., 28.55, 30.0, 0, .05, 'enhibl') or w_.box(.06, .94, 28.61, 29.94, .05, .06, 'enhiwht') or [w_.box(.16, .84, 29.72 - .16 * k, 29.76 - .16 * k, .06, .064, 'enhigr', bottom=False, sides=False) for k in range(6)] for w_ in (b.wall((-70.9, 448.35), (-70.4, 447.48)), b.wall((-70.4, 447.48), (-70.9, 448.35)))]; b.bar((-70.65, 27.2, 447.92), (-70.65, 28.6, 447.92), .05, SW, 4)
        [b.top(rect(x - .55, 449.7, x + .55, 449.95), y0 - .02, 'lampglow', down=True) for x in (-68., -65.4, -62.8)]
    rtu(b, [(-62.4, 457., 2.4, 2.4, 32.05), (-56., 455., 1.8, 1.2, 31.8), (-54., 456.8, 1.2, 1.2, 31.8), (-57., 458.2, 1.4, 1.4, 31.7), (-59.2, 462., 1.2, 1.2, 31.9), (-65.8, 456.2, .7, 2.2, 31.4)], 30.95); [vent(b, x, z, 30.9, .6) for x, z in ((-64.6, 453.), (-60.4, 460.6))]; b.lod or b.box(-64.6, 31., 456.8, .5, .5, 7.6, RU)
    # pole sign: white board in a dark blue frame
    def f(w, o): [ltr(w, t, w.L / 2 + e, 34.3, .5, o, .015, 'enhibl', None, 'Bookman Old Style', 'bold', sx=1., tol=.03, fit=1.42) for t, e in (('Hires', -.8), ('Big H', .8))]; burger(w, w.L / 2, 33.55, .72, o - .02, .05)
    cab(b, (-71.2, 466.4), (-67.5, 466.4), 32.6, 35.2, .5, SW, 'enhibl', f, .12); pole(b, -69.3, 466.4, low, 32.7, .14, RD)
en('cksh', '#6a6963', .92, 'slate', 2.4, grime=.2); en('ckst', '#8a7d70', layer='stone', tile=2.2, grime=.2); en('cktr', '#2c3a33', .7); en('ckre', '#8e2b33', .6); en('ckgab', '#4c463f', .85, 'plaster', 3.)
en('ckpl', '#5d1f22', .6); en('cklt', '#d9654f', .5); en('ckye', '#f0d52e', .4); en('ckgp', '#75695b', .85, 'plaster', 3., grime=.25); en('ckrl', '#2f4438', .5); en('ckpur', '#4a2c44', .6); en('ckpk', '#d98a92', .5); en('ckfb', '#1f1d1c', .7)
def ckarch(b, w, u, y, a, h, out=.45):
    """The white portal: legs with capitals, a broad round arch standing before a deep glazed opening with white bars, a low green rail at its foot."""
    r = a / 2; ys = y + h - r; R_ = r + .42; i = ell(u, ys, r, r, 13, 0., math.pi); o = ell(u, ys, R_, R_, 13, 0., math.pi)
    if b.lod: w.band(i, o, out, SW); [w.box(c - .21, c + .21, y - .6, ys, 0, out, SW, always=True) for c in (u - r - .21, u + r + .21)]; return
    w.band(i, o, out, SW); w.edge(o, 0, out, SW, closed=False); w.edge(i, 0, out, SW, True, closed=False)
    for c in (u - r - .21, u + r + .21): w.box(c - .21, c + .21, y - .8, ys, 0, out, SW); w.box(c - .27, c + .27, ys - .14, ys + .02, 0, out + .06, SW); w.box(c - .25, c + .25, y - .8, y - .5, 0, out + .05, SW)
    w.box(u - r, u + r, y + .55, y + .6, .2, .26, 'enckrl'); w.box(u - r, u + r, y - .28, y - .24, .2, .26, 'enckrl'); [w.box(u - r + a * k / 12 - .012, u - r + a * k / 12 + .012, y - .28, y + .56, .22, .245, 'enckrl', 0, bottom=False) for k in range(1, 12)]
def chuck(b):
    b.m = S = 'enckst'; H_, TR, GB = 'encksh', 'encktr', 'enckgab'; b.small = .4; low = 29.6; WT = SW; sl = 1.62; GP = 'enckgp'; FB = 'enckfb'
    M = cw([(35.2, 411.6), (50., 411.6), (50., 428.), (61., 428.), (61., 440.4), (60.2, 440.4), (60.2, 447.4), (55.4, 447.4), (55.4, 454.4), (35.2, 454.4)])
    b.quad([(36., 36.5, 412.), (44., 37.7, 412.), (44., 37.7, 448.4), (36., 36.3, 448.4)], (-.15, 1, 0), 'roofwhite'); b.top(rect(44., 412., 49.4, 448.4), 37.7, 'roofwhite'); b.quad([(49.4, 37.7, 427.), (56.2, 36.3, 427.), (56.2, 36.3, 448.4), (49.4, 37.7, 448.4)], (.15, 1, 0), 'roofwhite'); b.top(rect(35.3, 448.4, 55.4, 454.2), 35.35, 'roofwhite'); b.top(rect(55.4, 440.4, 60.6, 448.6), 35.5, 'roofwhite')
    for w in b.walls(M):
        if w.n[1] < -.9 and w.a[1] < 412.: continue
        top = 34.4 if w.n[0] > .9 and w.L > 11 else 35.6 if w.n[0] > .9 and w.a[0] > 60 else 36.95; w.face(0, w.L, low, top, 0, S)
        if w.n[0] < -.9 or w.n[1] > .9 and w.L > 15: w.box(0, w.L, 36.6, 37., -.3, .05, TR, sides=False, always=True)
    b.quad([(35.3, 35.3, 448.4), (55.4, 35.3, 448.4), (55.4, 36.4, 448.4), (36., 36.4, 448.4)], (0, 0, 1), GB); b.lod or b.box(50.8, 35.3, 452.2, 5., 1.7, 4., GB, 'roof')
    b.lathe(46.4, 432.8, [(5.2, 37.6), (3.4, 38.4), (1.2, 39.1), (0.01, 39.15)] if not b.lod else [(5.2, 37.6), (.01, 39.1)], 'roofwhite', 12)
    # north wall: stone with barred windows and the second white arch at its west end, under a steep shingled apron with a dark eave board
    w = b.side(35.2, 411.6, 48.8, 420., 'n'); L = w.L; hs = [op(u, 32.3, 1.75, 1.8, S, 6, (.33, .67), WF_, .16, .055) for u in (2.3, 5.9)] + [op(10.6, 31.5, 1.7, 2.75, S, 5, (.25, .5, .75), WF_, .22, .055, None, 1, lit=.6)]; wall3(w, 0, L, low, 34.5, hs, S); ckarch(b, w, 10.6, 31.5, 1.7, 2.75, .55)
    b.quad([(34.9, 34.35, 411.2), (49.6, 34.35, 411.2), (49.6, 38.6, 412.7), (36.1, 38.6, 412.7)], (0, .4, -1), H_); b.quad([(34.9, 34.35, 411.2), (36.1, 38.6, 412.7), (36.1, 38.6, 423.6), (34.9, 34.35, 423.6)], (-1, .3, 0), H_); b.quad([(36.1, 36.4, 412.7), (49.6, 36.4, 412.7), (49.6, 38.6, 412.7), (36.1, 38.6, 412.7)], (0, 0, 1), H_); b.quad([(36.1, 36.4, 412.7), (36.1, 38.6, 412.7), (36.1, 38.6, 423.6), (36.1, 36.4, 423.6)], (1, 0, 0), H_); b.tri([(34.9, 34.35, 423.6), (36.1, 34.35, 423.6), (36.1, 38.6, 423.6)], (0, 0, 1), H_)
    if not b.lod:
        v = b.side(34.9, 411.2, 48.9, 423.6, 'n'); v.box(0, v.L, 34.16, 34.4, -.35, .05, TR); v = b.side(34.9, 411.2, 48.9, 423.6, 'w'); v.box(0, v.L, 34.16, 34.4, -.3, .05, TR); b.bar((36.1, 38.62, 412.7), (49.2, 38.62, 412.7), .06, H_, 4)
        def rows(P0, P1, Q0, Q1, n, nn):                                                            # the butt line of every second shingle course
            for k in range(1, n): t = k / n; p, q = [tuple(a + (c - a) * t for a, c in zip(A, C)) for A, C in ((P0, Q0), (P1, Q1))]; d = [x * .035 for x in nn]; p, q = tuple(a + e for a, e in zip(p, d)), tuple(a + e for a, e in zip(q, d)); b.quad([p, q, (q[0], q[1] + .05, q[2]), (p[0], p[1] + .05, p[2])], nn, 'enchwd3')
        rows((34.9, 34.35, 411.2), (49.6, 34.35, 411.2), (36.1, 38.6, 412.7), (49.6, 38.6, 412.7), 14, (0, .3, -.95)); rows((61.3, 34.2, 428.4), (61.3, 34.2, 440.4), (57.6, 38.75, 428.4), (57.6, 38.75, 440.4), 16, (.8, .6, 0))
    # the great front gable, ridge north to south at x 52.2: stone up to the spring of the arch, plaster above
    xr, yr, gx0, gx1, zf = 52.2, 41.4, 48.7, 55.7, 411.3; ye = yr - sl * (gx1 - xr); w = b.side(gx0, zf, gx1, 428., 'n'); L = w.L; big = op(3.5, 31.5, 2.3, 4.2, S, 5, (.16, .33, .5, .67, .84), WF_, .3, .06, None, 1, lit=.6); ym = 34.75
    r = [(0, low), (L, low), (L, ye), (L / 2, yr - .2), (0, ye)]
    if b.lod: w.poly(r, 0, S); panes(w, [big])
    else: big.pane = like(G1(2.3, 4.2, 1, 1, WH, fw=.012), 2.3, 4.2); pierced(w, r, [big], GP, 0.); frames(w, [big]); [w.box(a, c, low, ym, 0, .1, S, ST) for a, c in ((0, 1.95), (5.05, L))]
    ckarch(b, w, 3.5, 31.5, 2.3, 4.2, .5)
    b.quad([(gx1, low, zf), (gx1, ye, zf), (gx1, ye, 421.4), (gx1, low, 421.4)], (1, 0, 0), GP); b.quad([(gx0, low, zf), (gx0, ye, zf), (gx0, ye, 412.7), (gx0, low, 412.7)], (-1, 0, 0), S); gabr(b, (gx0 - .45, 410.7, gx1 + .45, 425.), ye - .45 * sl, yr, 'z', H_, TR, .35, '0')
    def bulbs(P, Q, n, off):                                                                       # the string of small lamps along the rake
        for k in range(n): t = (k + .5) / n; p = [a + (c - a) * t + e for a, c, e in zip(P, Q, off)]; b.box(p[0], p[1] - .04, p[2], .06, .08, .06, 'ckbulb')
    if not b.lod:
        for s in (-1, 1):
            xe = xr + s * (gx1 - xr + .45); b.quad([(xe, ye - .45 * sl - .5, 410.68), (xr, yr - .5, 410.68), (xr, yr + .02, 410.68), (xe, ye - .45 * sl + .02, 410.68)], (0, 0, -1), FB); bulbs((xe, ye - .45 * sl - .46, 410.62), (xr, yr - .46, 410.62), 26, (0, 0, 0))
        # the board: maroon with a yellow tube round it, a curl under it, the name in two lines
        U, V = 3.5, 36.72; q = [(U - 1.45, V + .25), (U - 1.25, V), (U + 1.25, V), (U + 1.45, V + .25), (U + 1.28, V + 1.75), (U + 1., V + 2.15), (U - 1., V + 2.15), (U - 1.28, V + 1.75)]; qi = [(U + (a - U) * .93, V + 1.07 + (c - V - 1.07) * .92) for a, c in q]
        slab_(w, q, .02, .12, 'enckpl'); w.band(qi, q, .19, 'enckye', closed=True); w.edge(q, .14, .19, 'enckye'); w.edge(qi, .14, .19, 'enckye', True)
        for a, c, e in ((.2, -.12, .16), (.42, -.2, .12), (.6, -.12, .1)): w.disc(U + a, V + c, e, .06, .14, 'enckye', 8)
        for s_, y, h in (('CHUCK', V + 1.16, .72), ('A·RAMA', V + .3, .68)): ltr(w, s_, U, y, h, .14, .06, 'encklt', 'enckpl', 'Cooper Black', 'normal', sx=.88 if s_ == 'CHUCK' else .74, tol=.03)
    # second gable, ridge west to east, its end looking east with an arched window
    zr, y2 = 424.9, 40.5; hz = 3.6; e2 = y2 - sl * hz; w = b.side(52., zr - hz, 60.4, zr + hz, 'e'); L = w.L; r = [(0, low), (L, low), (L, e2), (L / 2, y2 - .2), (0, e2)]; h2 = op(L / 2, 31.9, 2.3, 3., S, 5, (.25, .5, .75), WF_, .25, .055, None, 1, lit=.6)
    if b.lod: w.poly(r, 0, S); panes(w, [h2])
    else: h2.pane = like(G1(2.3, 3., 1, 1, WH, fw=.012), 2.3, 3.); pierced(w, r, [h2], GP, 0.); frames(w, [h2]); [w.box(a, c, low, 34., 0, .1, S, ST) for a, c in ((0, L / 2 - 1.55), (L / 2 + 1.55, L))]
    ckarch(b, w, L / 2, 31.9, 2.3, 3., .4)
    b.quad([(55.7, low, zr - hz), (60.4, low, zr - hz), (60.4, e2, zr - hz), (55.7, e2, zr - hz)], (0, 0, -1), S); gabr(b, (52., zr - hz - .45, 61., zr + hz + .45), e2 - .45 * sl, y2, 'x', H_, TR, .35, '1')
    if not b.lod: [b.quad([(61.02, e2 - .45 * sl - .5, zr + s * (hz + .45)), (61.02, y2 - .5, zr), (61.02, y2 + .02, zr), (61.02, e2 - .45 * sl + .02, zr + s * (hz + .45))], (1, 0, 0), FB) for s in (-1, 1)]
    # east apron over the dining room
    z0, z1 = 428.4, 440.4; b.quad([(61.3, 34.2, z0), (61.3, 34.2, z1), (57.6, 38.75, z1), (57.6, 38.75, z0)], (1, .8, 0), H_); b.quad([(57.6, 38.75, z0), (57.6, 38.75, z1), (56.4, 38.7, z1), (56.4, 38.7, z0)], (0, 1, 0), TR); b.quad([(56.4, 36.3, z0), (56.4, 36.3, z1), (56.4, 38.7, z1), (56.4, 38.7, z0)], (-1, 0, 0), H_); b.fan([(61.3, 34.2, z1), (57.6, 38.75, z1), (56.4, 38.7, z1), (56.4, 34.2, z1)], [(0, 1, 2), (0, 2, 3)], (0, 0, 1), H_)
    # dormer with a red board on the east slope
    x = 55.5; zc = 416.; w = b.side(52., zc - 1.25, x, zc + 1.25, 'e'); w.poly([(0, 36.), (2.5, 36.), (2.5, 37.5), (1.25, 39.3), (0, 37.5)], 0, GP); w.box(.35, 2.15, 36.6, 37.6, 0, .08, 'enckre', always=True); b.lod or [w.box(*r_, .08, .12, 'enckpl') for r_ in ((.35, 2.15, 36.6, 36.68), (.35, 2.15, 37.52, 37.6), (.35, .43, 36.6, 37.6), (2.07, 2.15, 36.6, 37.6))]
    gabr(b, (52.6, zc - 1.6, 56.1, zc + 1.6), 37.0, 39.5, 'x', H_, TR, .2, '1'); [b.quad([(53., 36., z), (x, 36., z), (x, 37.5, z), (53., 37.5, z)], (0, 0, s), GP) for z, s in ((zc - 1.25, -1), (zc + 1.25, 1))]
    # porch along the east side: white beams on white posts with capitals, stone piers under them
    P = (55.7, 412.4, 61.4, 421.2); b.top(rect(*P), 34.85, 'roof'); b.top(rect(*P), 34.5, WT, down=True); [b.side(*P, d).box(-.1 if d == 'e' else 0, (P[3] - P[1] + .1) if d == 'e' else P[2] - P[0], 34.3, 34.95, -.2, .1, WT, always=True) for d in 'nes']; b.lod or [b.side(*P, d).box(-.16, (P[3] - P[1] + .16) if d == 'e' else P[2] - P[0], 34.88, 35., -.2, .17, WT) for d in 'nes']
    for z in (412.8, 415.6, 418.3, 420.9):
        b.box(61.1, low, z, .7, 32.4 - low, .7, S); b.box(61.1, 32.4, z, .3, 1.95, .3, WT)
        if not b.lod: b.box(61.1, 32.4, z, .82, .1, .82, ST); b.box(61.1, 32.5, z, .42, .14, .42, WT); b.box(61.1, 33.9, z, .42, .12, .42, WT); b.box(61.1, 34.02, z, .54, .3, .54, WT)
    w = b.side(gx0, zf, gx1, 421.2, 'e'); w.box(3.9, 5.7, 31.4, 33.95, 0, .04, 'enckfb'); door(w, 4.8, 31.6, 1, 1.05, 2.15, .05, 'encktr')
    [pane3(w, u - .85, u + .85, 32.3, 34., .03, 5, (.5,), WF_, .06, .07) for u in (1.8, 7.9)]; b.lod or [w.box(u - .95, u + .95, 32.18, 32.3, 0, .14, ST) for u in (1.8, 7.9)]
    rtu(b, [(43.6, 417.2, 2.2, 1.8, 39.2), (47., 419.4, 1.8, 1.8, 39.), (46.8, 425.6, 1.8, 1.2, 38.7), (40.2, 438.2, 2., 2., 38.8), (40., 445.2, 2.2, 1.4, 38.6)], 37.)
    # low sign on the lawn at the east drive: arched purple board with the name in pale red letters on a stone foot
    X = 71.2; b.box(X, low, 413.5, .6, 32.55 - low, 2.7, S, ST)
    for p, q in (((X, 412.1), (X, 414.9)), ((X, 414.9), (X, 412.1))):
        w = b.wall(p, q); m = w.L / 2; r = [(0, 32.65), (2 * m, 32.65), (2 * m, 33.35)] + [(m + 1.1 * math.cos(t), 33.35 + .8 * math.sin(t)) for t in [k * math.pi / 8 for k in range(9)]] + [(0, 33.35)]; slab_(w, r, 0, .14, 'enckpur')
        b.lod or (w.band([(m + (a - m) * .94, 33.3 + (c - 33.3) * .9) for a, c in r], r, .16, 'enckpk', closed=True), ltr(w, 'CHUCK A RAMA', m, 32.86, .34, .14, .03, 'enckpk', font='Cooper Black', weight='normal', sx=.72, tol=.04))
en('chwd3', '#4a4943', .9)
mat('ckbulb', (1., .62, .4), .4)
en('swbr', '#6e4639', layer='brick', tile=1.2, alt=lin('#613c31'), var=.3, grime=.2); en('swcap', '#54392f', layer='brick', tile=1.2); en('swpl', '#cbc6bb', .8, 'plaster', 3., grime=.15); en('swteal', '#5f8f93', .45, 'metal', 1.6); en('swpk', '#e6c9cf', .5)
def saltwax(b):
    b.m = B = 'enswbr'; b.small = .4; PL, CP, TE = 'enswpl', 'enswcap', 'enswteal'; low = 13.8; K = (-385., 565.2, -366.4, 593.3); R, yb, T = 25.3, 22.5, 25.65; b.top(rect(*K), R, 'roofwhite'); BL = (.07, .07, .075)
    e = b.side(*K, 'e'); L = e.L; hs = [gh(u, 20.05, a, 1.85, B, p, 1, f) for u, a, p, f in ((2.6, 2.4, 3, WH), (6.2, 2.4, 3, WH), (13.4, 1.8, 2, BL), (17.4, 2.4, 3, WH), (21.2, 2.4, 3, WH), (25.4, 2.4, 3, WH))] + [gh(10.6, 19.25, 1.6, 2.6, B, 1, 1, BL)]
    wall(e, 0, L, low, yb, hs, B); s = b.side(*K, 's'); hs = [gh(u, 19.3, 2.4, 2.1, B, 3, 1, WH) for u in (4., 8., 12.4)]; wall(s, 0, s.L, low, yb, hs, B); [F(b.side(*K, d), B, low, yb) for d in 'nw']
    for d in 'nesw':
        w = b.side(*K, d); w.box(-.06, w.L + .06, yb - .5, yb, 0, .06, CP, always=True); w.face(0, w.L, yb, T, 0, PL); b.lod or w.box(-.03, w.L + .03, 24.5, 24.58, 0, .03, CP, bottom=False)
        if d == 'w': w.box(0, w.L, T - .1, T + .05, -.3, .08, CP, always=True)
    def gab(w, a, c, y, h, deep):                                                                 # plaster gable with a sheet roof behind
        m = (a + c) / 2; N = w.N; w.poly([(a, T - .3), (c, T - .3), (c, y), (m, y + h), (a, y)], .02, PL)
        for u, s_ in ((a, -1), (c, 1)):
            b.quad([w.p(u, y, .12), w.p(m, y + h, .12), w.p(m, y + h, -deep), w.p(u, y, -deep)], N(s_ * h, (c - a) / 2, 0), TE); b.quad([w.p(u, R, 0), w.p(u, y, 0), w.p(u, y, -deep), w.p(u, R, -deep)], N(s_, 0, 0), PL)
            w.quad([(u, y - .22, .1), (m, y + h - .22, .1), (m, y + h, .1), (u, y, .1)] if s_ < 0 else [(m, y + h - .22, .1), (u, y - .22, .1), (u, y, .1), (m, y + h, .1)], N(), CP)
        b.fan([w.p(q, v, -deep) for q, v in ((a, R), (c, R), (c, y), (m, y + h), (a, y))], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], N(0, 0, -1), PL)
    [gab(e, a, c, 26., 3.15, 2.9) for a, c in ((0.1, 9.2), (9.3, 18.3), (18.4, 27.6))]; gab(s, 2.4, 15.6, 26.6, 2.75, 2.5); gab(b.side(*K, 'n'), 2.9, 16.1, 26.6, 2.75, 2.4)
    ftext(s, 'SALT WAX', 7.4, 23.35, .75, .05, 'enswpk'); ftext(s, 'society', 11.6, 23.35, .55, .05, 'enswpk', 'DejaVu Sans', 'normal'); e.box(22.8, 27.4, 22.9, 23.9, 0, .1, SK, always=True); ftext(e, 'KUNG FU TEA', 25.5, 23.25, .33, .12, SR); b.lod or (e.disc(23.3, 23.4, .4, .1, .13, SW, 10), e.disc(13.4, 23.6, .62, .04, .12, 'engyblue', 12))
    b.lod or [w.box(u - .1, u + .1, 21.2, 21.55, .0, .16, SK) for w, us in ((e, (4.4, 8.4, 15.4, 19.3, 23.3)), (s, (6., 10.2))) for u in us]
    units(b, [(-375.6, 580.3, 2.4, 1.6, 26.6), (-375.2, 569.6, 2.4, 1.4, 26.6), (-375.2, 588.6, 2.8, 2., 26.8)], R)
LANDMARKS += [
    L_('chilis_400s', "Chili's, 644 East 400 South", (-187.6, 428.), 25.7, chilis, [(-187, 409, 26.), (-203, 428, 25.5), (-175, 428, 26.2)], [595951844], [rect(-199.9, 413.2, -178.6, 446.2)]),
    L_('speedway_shop', 'Speedway shop and car wash', (-136., 430.5), 27.2, speedway, [(-125, 422, 27.5), (-142, 418, 26.9), (-136, 443, 27.2)], [595951357], [rect(-139.9, 423.4, -128.2, 440.6), rect(-145.3, 420.7, -139.2, 431.7)]),
    L_('speedway_canopy', 'Speedway pump canopy', (-119., 432.6), 27.5, canopy, [(-128, 432, 27.4), (-109, 432, 27.6), (-119, 442, 27.5)], [595951410], [rect(-126.4, 426.5, -110.7, 439.8)]),
    L_('wendys_400s', "Wendy's, 562 East 400 South", (-397., 436.), 21.6, wendys, [(-396, 416, 21.5), (-387, 436, 21.7), (-407, 440, 21.6)], [595951819], [rect(-404.1, 420.8, -390.4, 453.6)]),
    L_('att_600e', 'AT&T, 576 East 400 South', (-370.6, 426.), 22.4, att, [(-370, 416, 22.4), (-358, 424, 22.7), (-382, 426, 22.)], [595951336], [cw([(-378.7, 419.9), (-365.6, 419.9), (-362.3, 423.8), (-362.3, 429.8), (-354.4, 429.8), (-354.4, 437.2), (-362.6, 437.2), (-362.6, 430.2), (-378.2, 430.2)])]),
    L_('cafe_rio_532e', 'Cafe Rio and Great Clips, 532 East 400 South', (-473., 431.), 20.2, caferio, [(-473, 412, 20.2), (-456, 431, 20.2), (-490, 431, 19.8), (-473, 448, 20.3)], [595951865], [rect(-487., 418., -460.6, 444.)]),
    L_('mattress_510e', "Mattress Firm and Jersey Mike's, 510 East 400 South", (-515., 435.), 18.1, mattress, [(-514, 416, 18.4), (-501, 435, 18.6), (-531, 435, 17.9)], [595951194], [rect(-527.8, 417.9, -505., 452.2)]),
    L_('cyprus_cu', 'Cyprus Credit Union, 480 East 400 South', (-607.3, 429.3), 17.3, cyprus, [(-607, 413, 17.3), (-592, 429, 17.6), (-622, 429, 17.)], [595951179, 1442508318, 1442508310], [rect(-619.3, 416.6, -595.2, 442.)]),
    L_('goodyear_500e', 'Utah Valley Tire (Goodyear), 500 East', (-619., 463.7), 16.6, goodyear, [(-596, 463, 17.), (-620, 454, 16.5), (-620, 472, 16.4)], [462897977], [rect(-640.4, 457.2, -599.2, 470.2)]),
    L_('litzas_pizza', "Litza's Pizza, 716 East 400 South", (-22., 427.), 29.5, litzas, [(-22, 409, 29.6), (-30, 427, 29.3), (-22, 445, 28.8)], [291856512], [rect(-25.8, 412.2, -18.5, 442.)]),
    L_('hires_big_h', 'Hires Big H, 425 South 700 East', (-61., 457.), 27.5, hires, [(-74, 456, 27.2), (-61, 445, 27.8), (-48, 463, 27.9), (-61, 468, 27.6)], [33194866], [rect(-70.6, 447.8, -51., 465.4)]),
    L_('chuck_a_rama', 'Chuck-A-Rama, 744 East 400 South', (47.6, 433.), 31.2, chuck, [(47, 408, 31.3), (64, 432, 31.7), (32, 432, 31.), (47, 458, 30.9)], [291856074], [rect(34.8, 410.6, 61.6, 454.6)]),
    L_('salt_wax_464s600e', 'Shops at 464 South 600 East', (-375.7, 579.), 18.4, saltwax, [(-363, 580, 19.3), (-376, 597, 17.9), (-389, 580, 14.6), (-370, 562, 20.3)], [595951134], [rect(-385.2, 565., -366.2, 593.5)]),
]
# ================================================================ buildings of which only the mass is known: lidar and NAIP. Nobody has seen their walls, so these are plain; the report lists them
en('mwall', '#b1a89b', .85, 'plaster', 3., grime=.25); en('ugrey', '#97958f', .88, 'concrete', 3., grime=.3); en('mroof', '#77685b', .92, 'slate', 2.4); en('udark', '#4d5054', .92, 'slate', 2.4); en('utan', '#a18a70', .92, 'slate', 2.4); en('msolar', '#28324a', .3)
MW, MG, MB, MD = 'enmwall', 'enugrey', 'enmroof', 'enudark'
def box_(b, q, low, R, T=None, m=MG, roof='roofwhite'): P = cw(q if isinstance(q, list) else rect(*q)); flat(b, P, R, T or R + .2, m, roof, .25); [F(w, m, low, T or R + .2) for w in b.walls(P)]
def hip(b, q, low, y, T, top, roof=MB, m=MW, o=.4): [F(b.side(*q, d), m, low, y) for d in 'nesw']; hipr(b, (q[0] - o, q[1] - o, q[2] + o, q[3] + o), y, T, top, roof, SW, .2)
def gr(*P): return [(x, z, round(city_ground(x, z), 1)) for x, z in P]
def b510(b): b.m = MG; q = (-386.4, 661.6, -355.8, 687.); box_(b, q, 15.4, 26.3); units(b, [(-374.8, 677., 1.6, 1.4, 27.1), (-360.4, 680., 1.6, 1.4, 27.1), (-376., 670.4, 1.2, 1.2, 26.9)], 26.3)
def b560(b): b.m = MG; box_(b, (-421.8, 660.2, -391.6, 678.4), 14.4, 24.5)
def dental(b): b.m = MG; box_(b, [(-474.5, 697.), (-499.4, 697.), (-499.4, 675.8), (-493., 675.8), (-493., 671.4), (-480.4, 671.4), (-480.4, 675.8), (-474.5, 675.8)], 13., 22.3); units(b, [(-485.6, 684., 5.2, 5.4, 24.1), (-481., 677., 2., 3., 23.5), (-479.4, 686.4, 3., 1.6, 23.6), (-478.2, 690., 1.6, 1.6, 23.5), (-493.4, 694., 2.4, 1.4, 23.2), (-487.8, 694., 1.4, 1.4, 23.4), (-494., 688., 1.4, 1.4, 23.4)], 22.3)
def fstep(b):
    b.m = MG; box_(b, (-638.4, 515., -597.4, 533.2), 12.6, 19.85); box_(b, (-597.4, 515., -591.4, 533.2), 12.6, 23.6); b.extrude(rect(-597.4, 515., -592.6, 519.2), 23.5, 26.1, MG, 'roofwhite'); b.extrude(rect(-637., 519.3, -609.4, 521.3), 19.8, 20.6, MG, 'roofwhite')
    units(b, [(-632., 525., 1.6, 2.4, 21.), (-616.8, 528.4, 6., 1.4, 21.4), (-613.8, 528., 1.6, 1.6, 22.4), (-609.6, 522.4, 1.6, 1.4, 20.8), (-601.6, 528., 2.2, 1.6, 21.2), (-628., 530., 1.4, 1.2, 21.1)], 19.85)
en('apdk', '#55565b', .8, 'plaster', 3., grime=.1); en('aplt', '#a9aaa8', .8, 'plaster', 3., grime=.15); en('aprd', '#6b2b2b', .7, 'metal', 2.4)
def apts(b):
    """Two blocks of flats, dark and pale grey with a dark red stair block (5Q2tDlBEVRY 522 to 529 s, from afar over the roofs before them): windows on the north and east faces only, the others unseen."""
    b.m = D = 'enapdk'; LT = 'enaplt'; b.small = .5; low = 13.6; pat = lambda n: Pat(4.2, 3.05, .9, 3.3, .85, 2.35, .08, 0, 2, 1, .08, WH, room=2, glass=(.27, .31, .34), mirror=.2, lit=.35, blinds=.4)
    def block(q, R, N, E):
        P = rect(*q); b.top(P, R, 'roofwhite'); b.parapet(P, R, .3, .3, SW)
        for d in 'nesw':
            w = b.side(*q, d); L = w.L; parts = (N if d == 'n' else E if d == 'e' else [(1., LT, 0)]); u = 0
            for k, m, win_ in parts:
                a, c = u, u + k * L; u = c; o = .25 if m == LT else 0; w.face(a, c, low, 16.6, o, m)
                if win_: w.face(a, c, 16.6, R + .3, o, m, pat(0), max(1, round((c - a) / 4.2)), 6)
                else: w.face(a, c, 16.6, R + .3, o, m)
                if o: [w.quad([(e, low, 0), (e, low, o), (e, R + .3, o), (e, R + .3, 0)], w.N(s, 0, 0), m) for e, s in ((a, -1), (c, 1))]
            w.box(-.4, L + .4, R + .05, R + .35, 0, .5, SW, always=True)
    block((-640., 473.6, -593., 487.6), 34.7, [(.3, LT, 1), (.3, D, 1), (.4, LT, 1)], [(.55, D, 1), (.45, LT, 1)]); block((-684., 491.8, -593.6, 512.), 33.3, [(1., LT, 0)], [(.5, LT, 1), (.5, D, 1)])
    for q, y in (((-607.4, 473.2, -596.8, 477.6), 37.9), ((-602.6, 491.4, -595.4, 495.8), 36.7)): b.extrude(rect(*q), low, y, 'enaprd', 'roofwhite'); b.extrude(grow(rect(*q), .5), y - .05, y + .25, SW, 'roofwhite')
    units(b, [(-632., 507., 6., 3., 35.3), (-616., 509., 8., 2., 34.5)], 33.4)
def h500e(b):
    """The old houses at 442 to 476 South 500 East."""
    b.m = MW; b.small = .4; low = 12.4
    hip(b, (-619.6, 537., -605., 545.6), low, 23.2, (-614.6, 541.4, -607.6, 542.2), 25.8, MD); box_(b, (-605., 537.2, -591.4, 545.4), low, 22.15, None, MW); b.extrude(rect(-615.6, 535., -611., 537.), low, 23.2, MW, MD); box_(b, (-638.6, 537.2, -627.4, 548.6), low, 22.7, None, MW)
    for x0, x1, a, c in ((-635.4, -616.8, 22.6, 23.35), (-615., -595., 23.5, 22.75)):
        q = (x0, 552., x1, 562.8); b.quad([(x0, a, 552.), (x1, c, 552.), (x1, c, 562.8), (x0, a, 562.8)], (0, 1, 0), 'roofwhite')
        for d in 'ns': w = b.side(*q, d); w.poly([(0, low), (w.L, low), (w.L, c if d == 's' else a), (0, a if d == 's' else c)], 0, MW)
        F(b.side(*q, 'w'), MW, low, a); F(b.side(*q, 'e'), MW, low, c)
    b.extrude(rect(-616.8, 554.2, -615., 560.4), low, 23.35, MW, 'roofwhite')
    hip(b, (-612.8, 577.8, -600.2, 586.6), low, 22.4, (-606.6, 581.8, -602.4, 582.4), 26.1, MD); hip(b, (-600.2, 581.4, -594.8, 587.), low, 22., (-600.2, 584., -597.4, 584.4), 24.4, MD); box_(b, (-629., 577.2, -613., 582.8), low, 17.1, None, MW, 'roof')
    q = (-622.6, 593.2, -596.4, 602.6); [F(b.side(*q, d), MW, low, 21.2) for d in 'nesw']; hipr(b, (-623., 592.8, -596., 603.), 21.2, (-618.4, 597.8, -600.6, 598.2), 23.85, 'enutan', SW, .2)
def h500s(b):
    """The old houses at 511 South 500 East to 526 East 500 South; the first is a restaurant."""
    b.m = MW; b.small = .4; low = 12.
    q = (-548.8, 661.6, -540.2, 678.); [F(b.side(*q, d), MW, low, 19.2) for d in 'nesw']; [b.side(*q, d).gable(0, 8.6, 19.2, 3.1, 0, MW) for d in 'ns']; gabr(b, (-549.2, 661.2, -539.8, 678.4), 19., 22.5, 'z', MB, SW, .2); box_(b, (-552.6, 662., -548.8, 677.6), low, 16.9, 17.05, MW); box_(b, (-551.6, 678.2, -540.6, 687.4), low, 16.95, 17.1, MW); units(b, [(-544.6, 683.4, 1.6, 1.4, 18.3), (-548., 682., 1.2, 1.2, 18.2)], 16.9)
    hip(b, (-539.2, 662.4, -527.8, 678.), low, 18.9, (-533.6, 667., -532.8, 673.), 22.9, o=.3); hip(b, (-523.6, 661.6, -515.2, 677.8), low, 19.2, (-519.8, 666., -518.8, 673.6), 22.6, o=.3); hip(b, (-513.2, 662.6, -502., 677.2), low, 22.4, (-508.4, 667.2, -507.4, 672.), 25.6, o=.3); chim(b, -508., 671.6, .7, .7, 24.5, 26.3)
def cu490(b):
    b.m = MG; low = 11.; q = (-617., 661.6, -599.4, 672.8); [F(b.side(*q, d), MG, low, 22.4) for d in 'nesw']; hipr(b, (-617.6, 661., -598.8, 673.4), 22.4, (-616., 662.6, -600.4, 671.8), 23.2, MB, SW, .3); b.top(rect(-616., 662.6, -600.4, 671.8), 23.22, 'roofwhite'); units(b, [(-608., 663.8, 13., 1.2, 24.6), (-608., 666.8, 13., 1.2, 24.5), (-608., 669.8, 13., 1.2, 23.8)], 23.2)
    hipr(b, (-624.4, 661.4, -617., 671.6), 19.2, (-621.6, 664.6, -617.1, 668.4), 20.6, MB, SW, .35); [b.box(x, low, z, .7, 8.1, .7, MG) for x in (-623.6, -618.4) for z in (662.4, 670.8)]
def b466(b):
    b.m = MG; box_(b, (-638.6, 660.6, -627.4, 680.4), 11., 19.65); units(b, [(-631.4, 666., 1.4, 3., 21.2), (-636.4, 663., 1.4, 1.4, 20.6)], 19.65)
    b.lod or [b.quad([(x, 20.05, z), (x + 3., 20.05, z), (x + 3., 20.4, z + 5.), (x, 20.4, z + 5.)], (0, 1, 0), 'enmsolar') for x, z in ((-638., 666.6), (-631.6, 673.), (-638., 673.6))]
def h747(b): b.m = MW; hip(b, (34.8, 590.4, 47.2, 604.2), 23.4, 31.2, (40.8, 596., 41.6, 598.8), 34.9, MD)
def h500s7(b):
    b.m = MW; low = 22.6; box_(b, (47.2, 660.2, 56.9, 686.4), low, 31.35, None, MW); units(b, [(52.4, 666., 1.4, 1.2, 32.4), (51.8, 671., 1.4, 1.2, 32.6)], 31.35); q = (35., 660.8, 46.2, 669.4); [F(b.side(*q, d), MW, low, 29.9) for d in 'nesw']; [b.side(*q, d).gable(0, 8.6, 29.9, 1.75, 0, MW) for d in 'ew']; gabr(b, (34.7, 660.4, 46.5, 669.8), 29.8, 31.75, 'x', MD, SW, .2)
    r = (35.2, 669.4, 41., 677.8); b.quad([(35., 29.8, 669.4), (41.2, 29.8, 669.4), (41.2, 27.8, 678.), (35., 27.8, 678.)], (0, 1, .2), MD); F(b.side(*r, 's'), MW, low, 27.85); [b.side(*r, d).poly([(0, low), (8.4, low), (8.4, y1), (0, y0)], 0, MW) for d, y0, y1 in (('e', 27.85, 29.8), ('w', 29.8, 27.85))]
def yard(b):
    """Small brick yard house with tan panels under a flat overhanging roof, east of the shops (KdmJR_MbSto 1376 to 1390 s)."""
    P = cw([(-198.2, 507.9), (-195.4, 507.9), (-195.4, 510.2), (-189.8, 510.2), (-189.8, 512.8), (-198.2, 512.8)]); b.m = 'enfbr'; [(w.face(0, w.L, 22., 25.6, 0, 'enfbr'), w.face(0, w.L, 25.6, 27.3, 0, ST)) for w in b.walls(P)]; b.extrude(grow(P, .4), 27.3, 27.65, 'enfpier', 'roofwhite'); b.lod or b.top(grow(P, .4), 27.3, 'enfpier', down=True)
LANDMARKS += [
    L_('yard_house_600e', 'Yard house behind the shops, 600 East', (-194., 510.4), 23.8, yard, gr((-186, 510), (-194, 516), (-202, 510)), [1263888330], [grow(cw([(-198.2, 507.9), (-195.4, 507.9), (-195.4, 510.2), (-189.8, 510.2), (-189.8, 512.8), (-198.2, 512.8)]), .5)]),
    L_('first_step_flats', 'Flats at 434 South 500 East', (-638.8, 492.8), 16., apts, gr((-590, 480), (-590, 502), (-620, 470), (-687, 502)), [1020292576, 1020292577], [rect(-640.6, 472.6, -592.4, 488.2), rect(-684.6, 491.2, -593., 512.6)]),
]
# not in the city: masses only, nobody has seen their walls, so the generic houses with windows stay there. To use one, add it to LANDMARKS once its facade is known
MASSES = [
    L_('shops_510s600e', '510 South 600 East', (-371., 674.3), 17.4, b510, gr((-371, 658), (-390, 674), (-371, 690)), [593160647], [rect(-386.6, 661.4, -355.6, 687.2)]),
    L_('building_560e500s', '560 East 500 South', (-406.7, 669.3), 16.8, b560, gr((-406, 657), (-425, 669), (-406, 682)), [593160761], [rect(-422., 660., -391.4, 678.6)]),
    L_('city_center_dental', 'City Center Dental, 530 East 500 South', (-487., 685.), 15.6, dental, gr((-487, 668), (-470, 686), (-503, 686)), [593161797], [cw([(-474.3, 697.2), (-499.6, 697.2), (-499.6, 675.6), (-493.2, 675.6), (-493.2, 671.2), (-480.2, 671.2), (-480.2, 675.6), (-474.3, 675.6)])]),
    L_('first_step_440s500e', 'First Step House, 440 South 500 East', (-615., 524.), 15.2, fstep, gr((-588, 524), (-615, 535), (-640, 524)), [595951405], [rect(-638.6, 514.8, -591.2, 533.4)]),
    L_('houses_442s500e', 'Old houses, 442 to 476 South 500 East', (-615., 569.), 14.8, h500e, gr((-588, 541), (-588, 582), (-625, 570), (-610, 606)), [595951835, 595951232, 595951708, 595952118, 595951315, 595951749], [rect(-620., 534.8, -591., 546.), rect(-638.8, 537., -627.2, 548.8), rect(-635.6, 551.8, -594.8, 563.), rect(-629.2, 577., -594.4, 587.4), rect(-623.2, 592.6, -595.8, 603.2)]),
    L_('houses_500e500s', 'Old houses at 500 South 500 East', (-527., 674.4), 14.4, h500s, gr((-556, 670), (-526, 658), (-526, 682), (-499, 670)), [593161898, 593161052, 593160680, 593162253, 593161081, 593161238], [rect(-552.8, 661., -539.6, 687.6), rect(-539.6, 662., -527.4, 678.4), rect(-524., 661.2, -514.8, 678.2), rect(-513.6, 662.2, -501.6, 677.6)]),
    L_('canyon_view_490e500s', 'Canyon View Credit Union, 490 East 500 South', (-611.6, 667.2), 13.6, cu490, gr((-596, 667), (-610, 658), (-627, 667)), [593160815, 1422968689], [rect(-624.6, 660.8, -598.6, 673.6)]),
    L_('building_466e500s', '466 East 500 South', (-633., 670.5), 13.2, b466, gr((-625, 670), (-633, 657), (-641, 670)), [593160609], [rect(-638.8, 660.4, -627.2, 680.6)]),
    L_('house_747e500s', 'House, 747 East 500 South', (41., 597.3), 26.6, h747, gr((41, 586), (51, 597), (41, 608)), [484295095], [rect(34.4, 590., 47.6, 604.6)]),
    L_('houses_748e500s', 'Buildings at 748 East 500 South', (46., 673.3), 25.3, h500s7, gr((46, 657), (60, 673), (32, 673)), [509347801, 509347798], [rect(34.6, 660., 57.1, 686.6)]),
]
