# South Temple from 200 to 1000 East: docs/observed_shops.md, section 9.
# Heights and outlines: 2023 lidar with OpenStreetMap; roofs also NAIP. Looks: films watched in the player only (T728u9DOa6I 542 to 742 s, March 2025; zPZnENYPovc and dNZqVPCdmxI as described in the notes).
# Looked at on Wikimedia Commons: Keith-Brown House, HABS UTAH,18-SALCI,26: photographs 2 to 4 and 26A-1, measured drawings 3 to 8 (public domain); "Keith Brown Mansion and Carriage House Salt Lake City UT.jpg" (Sean McPhillips, CC BY-SA 4.0);
# "Keith Mansion Salt Lake City.jpeg", "Kearns Mansion Salt Lake City.jpeg", "Kahn House Salt Lake City.jpeg", "Ladies Clubhouse Salt Lake City.jpeg" (Tricia Simpson, CC BY-SA 3.0); "Governor's Mansion Salt Lake City Utah.jpg" (Alede2010, CC BY-SA 4.0);
# "Steiner American Building SLC.jpg" (Johnewan, CC BY-SA 4.0); "Cathedral of the Madeleine rectory - Salt Lake City.jpg" (Farragutful, CC BY-SA 4.0).
# Colours are set darker and greyer than the films show them, the sun of the game brightens them. Faces nobody has seen are plain walls on purpose; the report lists them. Y is metres above 1291 m.
from broadway_mid import *
from broadway_mid import _en
del LANDMARKS
en = _en
SG2 = (.17, .19, .20); DK = (.05, .05, .05)
def wins(w, us, ys, a, h, px=1, py=2, fr=WH, o=.02, wc='#8a8478', head=None, sill=None, lit=.4, gl=SG2, lh=.2, d=.05):
    """Rows of flat windows; far away one painted field per wall, its piers in the colour of the wall."""
    us, ys = list(us), list(ys); n = len(us); c = lin(wc) if isinstance(wc, str) else wc
    if w.s.lod and n * len(ys) > 3:
        s = (us[-1] - us[0]) / (n - 1) if n > 1 else a * 1.5; p = ys[1] - ys[0] if len(ys) > 1 else h / .55
        for y in ys: w.face(us[0] - s / 2, us[-1] + s / 2, y, y + h, o, 'dark', G1(s, h, 1, 1, c, fw=max(.05, (s - a) / 2), lit=lit), n, 1)
        return
    for y in ys:
        for u in us:
            w.face(u - a / 2, u + a / 2, y, y + h, o, 'dark', G1(a, h, px, py, fr, lit=lit, blinds=.35, glass=gl), 1, 1)
            if w.s.lod: continue
            if head: w.box(u - a / 2 - .08, u + a / 2 + .08, y + h, y + h + lh, 0, o + d, head, bottom=False)
            if sill: w.box(u - a / 2 - .08, u + a / 2 + .08, y - .12, y, 0, o + d + .03, sill, bottom=False)
def bal(b, P, y, h, m, r=.055, step=.32, piers=0):
    """A stone balustrade along the points: rail, foot, turned balusters as square bars."""
    if b.lod: return
    for a, c in zip(P, P[1:]):
        d = math.dist(a, c); n = max(1, round(d / step)); f = lambda t: (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t)
        for v, t in ((y + .05, .07), (y + h - .07, .09)): b.bar((a[0], v, a[1]), (c[0], v, c[1]), t, m, 4)
        [b.bar((*f((k + .5) / n)[:1], y + .1, f((k + .5) / n)[1]), (f((k + .5) / n)[0], y + h - .12, f((k + .5) / n)[1]), r, m, 4) for k in range(n)]
    if piers: [b.box(x, y, z, piers, h + .06, piers, m) for x, z in P]
def body(b, q, low, T, m, dirs='nesw'): [F(b.side(*q, d), m, low, T) for d in dirs]
def slabq(b, q, y0, y1, m, top=None, down=True):
    """A level slab over the rectangle q."""
    body(b, q, y0, y1, m); b.top(rect(*q), y1, top or m); down and not b.lod and b.top(rect(*q), y0, m, down=True)
# ---------------------------------------------------------------- Keith-Brown mansion, 529 East (ways 566876956, 566878278) and its carriage house (566877390): after the measured drawings of 1977. North side: not modelled in detail, only its photograph was seen; plain.
en('naw', '#a9a493', .8, 'none', 3., course=.46, block=.95, joint=.012, js=.3, grime=.3); en('nat', '#a8a392', .75, 'plaster', 3., grime=.25); en('nau', '#6a453a', .9, 'concrete', 3., grime=.3); en('nar', '#5f4238', .95, 'stone', 1.6, course=.42, block=.8, joint=.02, js=.5, grime=.35); en('nas', '#35332f', .8, 'slate', 1.8, grime=.3); en('nag', '#55585a', .5); en('nac', '#a29d8f', .85, 'plaster', 3., grime=.3); en('nah', '#5d5a52', .85, 'slate', 1.8, grime=.3)
def keith(b):
    b.m = W = 'ennaw'; T_, R_, S_ = 'ennat', 'ennar', 'ennas'; b.small = .35; g = 49.; low = 47.; Y = lambda v: g + v; x0, x1, z0, z1 = -493.2, -477.1, -629.2, -609.9; q = (x0, z0, x1, z1); fr = 'enbzfr'
    s, w, e, n = (b.side(*q, d) for d in 'swen'); L, D = s.L, w.L
    body(b, q, low, Y(1.23), R_); body(b, q, Y(8.6), Y(11.35), W); n.face(0, L, Y(1.23), Y(8.6), 0, W)
    k = dict(lit=.35, blinds=.4); O = lambda u, y, a, h, px=1, ys=(.68,), arch=0, dd=.22: op(u, Y(y), a, h, W, px, ys, fr, dd, .07, None, arch, **k)
    wall3(s, 0, L, Y(1.23), Y(8.6), [O(2.35, 1.85, 1.85, 2.25), O(L - 2.35, 1.85, 1.85, 2.25), O(2.35, 5.7, 1.85, 2.1, 1, ()), O(L - 2.35, 5.7, 1.85, 2.1, 1, ()), O(L / 2, 1.27, 2.8, 3.15, 2, (.62,), 1, .7), O(L / 2, 5.25, 1.9, 2.7, 2, (.75,), 0, .5)], W)
    wall3(w, 0, D, Y(1.23), Y(8.6), [O(4.6, 1.85, 1.9, 2.3, 1, (), 1), O(13.6, 1.85, 1.3, 2.25), O(17.3, 1.85, 1.3, 2.25), O(9.6, 1.27, 1.9, 2.9, 2, (), 1), O(2.3, 5.7, 1.3, 2.1, 1, (.5,)), O(5.3, 5.7, 1.3, 2.1, 1, (.5,)), O(13.6, 5.7, 1.3, 2.1, 1, (.5,)), O(17.3, 5.7, 1.3, 2.1, 1, (.5,)), O(9.6, 5.25, 1.1, 2.2)], W)
    wall3(e, 0, D, Y(1.23), Y(8.6), [O(5.4, 1.85, 1.3, 2.25), O(8.6, 1.9, 1.7, 1.4, 2, ()), O(12., 1.27, 1., 2.6), O(13.7, 2.1, 1., 1.9, 1, (.5,)), O(17.5, 2.1, .8, 1.1, 1, ()), O(5.4, 5.7, 1.3, 2.1, 1, (.5,)), O(8.5, 5.2, 1.6, 2.6, 2, (), 1), O(11.9, 6.8, .7, .9, 1, ()), O(13.7, 5.7, 1., 2.1, 1, (.5,)), O(17., 5.7, 1.3, 2.1, 1, (.5,))], W)
    b.cornice(rect(*q), Y(9.95), .75, .62, T_, dent=0 if b.lod else 1.)
    if not b.lod:
        for X, U in ((s, (2.35, L - 2.35)), (w, (13.6, 17.3)), (e, (5.4,))):
            a = 1.85 if X is s else 1.3
            for u in U: X.box(u - a / 2 - .16, u + a / 2 + .16, Y(4.15), Y(4.42), 0, .14, T_); X.poly([(u - a / 2 - .3, Y(4.42)), (u + a / 2 + .3, Y(4.42)), (u, Y(4.8))], .16, T_); X.box(u - a / 2 - .12, u + a / 2 + .12, Y(1.68), Y(1.85), 0, .12, T_)
        for X, U, a in ((s, (2.35, L - 2.35), 1.85), (w, (2.3, 5.3, 13.6, 17.3), 1.3), (e, (5.4, 17.), 1.3)):
            for u in U: X.box(u - a / 2 - .16, u + a / 2 + .16, Y(7.85), Y(8.15), 0, .14, T_); X.box(u - a / 2 - .12, u + a / 2 + .12, Y(5.53), Y(5.7), 0, .12, T_)
        s.box(L / 2 - 1.2, L / 2 + 1.2, Y(7.98), Y(8.2), 0, .16, T_); s.poly([(L / 2 - 1.3, Y(8.2)), (L / 2 + 1.3, Y(8.2)), (L / 2, Y(8.55))], .17, T_); [s.box(L / 2 + t - .06, L / 2 + t + .06, Y(1.3), Y(4.0), -.6, -.52, 'enjpk', bottom=False) for t in (-1., -.6, -.2, .2, .6, 1.)]
    for X in (s, w, e, n):
        for u in (0., X.L - .9) if not b.lod else (): X.box(u, u + .9, Y(1.23), Y(8.6), 0, .14, W); b.lod or X.box(u - .08, u + .98, Y(8.3), Y(8.6), 0, .24, T_)
    # attic dormers with a round window under a stone gable
    for X, U in ((s, (2.05, L - 2.05)), (w, (5.2, 13.9)), (e, (5.4, 11.9, 16.9))):
        for u in U:
            if b.lod: X.poly([(u - 1.1, Y(9.95)), (u + 1.1, Y(9.95)), (u + 1.1, Y(11.3)), (u, Y(12.3)), (u - 1.1, Y(11.3))], .05, T_); continue
            r = [(u - 1.15, Y(9.95)), (u + 1.15, Y(9.95)), (u + 1.15, Y(11.35)), (u, Y(12.35)), (u - 1.15, Y(11.35))]; slab_(X, r, 0, .16, W); X.quad([(u - 1.3, Y(11.2), .3), (u, Y(12.42), .3), (u, Y(12.42), -1.8), (u - 1.3, Y(11.2), -.1)], X.N(-.7, 1, 0), S_); X.quad([(u + 1.3, Y(11.2), .3), (u, Y(12.42), .3), (u, Y(12.42), -1.8), (u + 1.3, Y(11.2), -.1)], X.N(.7, 1, 0), S_)
            [X.poly(ccw3([(u + t * 1.3, Y(11.02)), (u + t * 1.3, Y(11.22)), (u, Y(12.44)), (u, Y(12.2))]), .3, T_) for t in (-1, 1)]; X.poly([(u - .42, Y(10.25)), (u + .42, Y(10.25))] + [(u + .42 * math.cos(math.pi * j / 8), Y(10.9) + .42 * math.sin(math.pi * j / 8)) for j in range(9)], .18, 'dark', pat=None); X.box(u - .55, u + .55, Y(10.12), Y(10.25), .1, .24, T_)
    hipr(b, (x0 - .3, z0 - .3, x1 + .3, z1 + .3), Y(11.35), (x0 + 2.9, z0 + 2.9, x1 - 2.9, z1 - 2.9), Y(13.7), S_, T_, .18)
    b.frustum(rect(-487.2, -621.6, -483.2, -617.6), Y(13.7), [(-485.2, -619.6)], Y(15.), 'ennag')
    for x, z, a, d, t in ((-492.3, -615., .95, 1.5, 13.95), (-478., -614.6, .95, 1.5, 13.95), (-486.4, -624.4, 1.7, .9, 15.4), (-484., -628.6, .9, .9, 14.))[:3 if b.lod else 4]: chim(b, x, z, a, d, Y(11), Y(t), W, T_)
    # portico: four giant columns, entablature, pediment
    a, c, zf = x0 + 3.5, x0 + 12.6, -606.7; p = (a, z1, c, zf); v = b.side(*p, 's'); m = v.L / 2
    for t in (.72, 2.25, v.L - 2.25, v.L - .72): X = v.p(t, 0, -.75); cols(b, X[0], X[2], Y(1.23), Y(8.6), .43, T_, 14); b.lod or [b.box(X[0], Y(y), X[2], 1.15, .22, 1.15, T_) for y in (1.23, 8.38)]
    body(b, p, Y(8.6), Y(9.5), W, 'esw'); b.lod or b.top(rect(*p), Y(8.6), T_, down=True); b.lod or v.box(m - 1.8, m + 1.8, Y(8.85), Y(9.2), 0, .05, T_)
    G = grow(rect(*p), .5); x_, z_ = [t[0] for t in G], [t[1] for t in G]; Q = (min(x_), z1, max(x_), max(z_)); slabq(b, Q, Y(9.5), Y(9.95), T_); vv = b.side(*Q, 's'); h = vv.L / 2; vv.poly([(.5, Y(9.95)), (vv.L - .5, Y(9.95)), (h, Y(11.15))], -.45, W); gable_(b, vv, h, h, Y(9.95), Y(9.95), Y(11.45), T_, None) if b.lod else [vv.poly(ccw3([(h + t * h, Y(9.95)), (h + t * (h - .9), Y(9.95)), (h, Y(11.2)), (h, Y(11.5))]), 0, T_) for t in (-1, 1)]
    roof_(b, Q[0], z1, Q[2], Q[3], Y(9.97), Y(11.52), 'z', (Q[0] + Q[2]) / 2, S_, .05)
    # terrace, steps, balcony, west and east porches
    P = [(-495.3, -616.4), (-495.3, -611.6), (-494.9, -609.4), (-493.7, -607.6), (-491.9, -606.6), (-480.4, -606.5), (-480.3, -609.9), (-493.2, -609.9), (-493.2, -616.4)]; flat(b, cw(P), Y(1.2), Y(1.2), R_, R_, .1); [F(X, R_, low, Y(1.2)) for X in b.walls(cw(P)) if X.L > (3. if b.lod else .3)]
    bal(b, [(-495.2, -616.4), (-495.2, -611.6), (-494.8, -609.5), (-493.6, -607.7), (-491.8, -606.75), (-489.8, -606.7)], Y(1.2), .78, T_, piers=.26)
    for t in (0, 1) if not b.lod else (): b.box(x0 + 5. + t * 6.1, low, -605.9, .7, Y(1.25) - low, 1.5, R_, R_)
    t = b.side(x0 + 5.35, -610., x0 + 10.75, -606.5, 's'); stairs(t, 0, t.L, g - .05, Y(1.2), 0, 1.9, 'ennau')
    s.box(L / 2 - 1.8, L / 2 + 1.8, Y(4.85), Y(5.15), 0, 1.15, T_); X = [s.p(L / 2 + u, 0, o) for u, o in ((-1.75, 0), (-1.75, 1.1), (1.75, 1.1), (1.75, 0))]; bal(b, [(p_[0], p_[2]) for p_ in X], Y(5.15), .95, 'enjpk', .02, .16)
    r = (-495.4, -623., x0, -616.4); slabq(b, r, low, Y(1.2), R_, R_, False); xw = -495.05
    for y0, y1 in ((1.2, 4.6), (5.0, 8.6)):
        for z in (-622.7, -621.3, -618.1, -616.7) if not b.lod else (): cols(b, xw, z, Y(y0), Y(y1), .17, T_, 8)
    slabq(b, r, Y(4.6), Y(5.), T_); bal(b, [(xw, -622.7), (xw, -616.7)], Y(5.), .85, T_, .05, .3); slabq(b, (r[0], r[1] - .3, x0, r[3] + .3), Y(8.6), Y(9.95), W); u = b.side(r[0] - .3, r[1] - .5, x0, r[3] + .5, 'w'); gable_(b, u, u.L / 2, u.L / 2, Y(9.9), Y(9.95), Y(11.4), W, T_, 0., .25); roof_(b, r[0] - .3, r[1] - .5, x0 + .5, r[3] + .5, Y(9.95), Y(11.42), 'x', (r[1] + r[3]) / 2, S_, .1)
    r = (x1, -623., -474.6, -616.9); slabq(b, r, low, Y(1.2), R_, R_, False); b.lod or [cols(b, -474.95, z, Y(1.2), Y(4.5), .19, T_, 8) for z in (-622.7, -617.2)]; slabq(b, (x1, r[1] - .2, r[2] + .25, r[3] + .2), Y(4.5), Y(4.95), T_); bal(b, [(x1 + .2, -623.), (-474.7, -623.), (-474.7, -616.9), (x1 + .2, -616.9)], Y(4.95), .8, T_, .05, .3, .24)
    e.poly([(6.1, Y(9.95)), (11., Y(9.95)), (8.55, Y(11.35))], .3, W); b.lod or [e.poly(ccw3([(8.55 + t * 2.6, Y(9.95)), (8.55 + t * 2.1, Y(9.95)), (8.55, Y(11.15)), (8.55, Y(11.45))]), .34, T_) for t in (-1, 1)]
    # the carriage house behind: two storeys, white plaster, brown hipped roof, flat porch in the middle, a tall glazed bay on the right
    C = 'ennac'; q2 = (-474., -653.8, -453.8, -632.); lo, E = 47.8, 55.6; [F(b.side(*q2, d), C, lo, E) for d in 'nesw']; hip_(b, q2, E, 58.6, 'ennah', None, .5, T_, .2); s2 = b.side(*q2, 's')
    wins(s2, (1.6, 3.6), (50.4, 53.2), 1.1, 1.7, 1, 1, wc='#a29d8f'); wins(s2, (11., 13., 14.6), (50.4, 53.2), 1.1, 1.7, 1, 1, wc='#a29d8f'); wins(s2, (7.,), (53.2,), 1.3, 1.6, 1, 1, wc='#a29d8f'); X = b.side(-457.8, -632., -453.8, -629.8, 's'); body(b, (-457.8, -632., -453.8, -629.8), lo, E + .3, C, 'esw'); X.face(.7, 3.3, 49.9, 54.9, .02, 'dark', G1(2.6, 5., 2, 3, WH, lit=.3), 1, 1); gable_(b, X, 2., 2.2, E + .3, E + .35, E + 1.5, C, T_); roof_(b, -458., -634., -453.6, -629.7, E + .35, E + 1.52, 'z', -455.8, 'ennah', .1)
    b.lod or slabq(b, (-469.6, -632., -464.4, -629.4), 53.0, 53.45, T_); b.lod or [cols(b, x, -629.7, 49.8, 53., .16, T_, 7) for x in (-469.3, -467., -464.7)]; b.lod or door(s2, 7., 49.9, 2, .85, 2.4, .02, 'enwhfr')
# ---------------------------------------------------------------- Utah Governor's Mansion (Kearns), 603 East (way 143796145): south front, the round towers (south-west, south-east, north-west) and the west porch from the photographs. East and north walls: hardly seen, plain windows only where the west side shows the rhythm. Carriage house 566877607.
en('nbw', '#8f897a', .8, 'none', 3., course=.5, block=1.1, joint=.012, js=.3, grime=.3); en('nbt', '#9d9787', .75, 'plaster', 3., grime=.3); en('nbr', '#3f3029', .8, 'slate', 1.6, grime=.25); en('nbc', '#4b4642', .6, 'metal', 2.); en('nbh', '#4d443a', .85, 'slate', 1.6, grime=.25); en('nbo', '#8f5524', .7)
def kearns(b):
    b.m = W = 'ennbw'; T_, R_, C_ = 'ennbt', 'ennbr', 'ennbc'; b.small = .4; g = 50.4; low = 48.4; Y = lambda v: g + v; E = Y(12.3); q = (-354., -634.6, -334., -608.6); x0, z0, x1, z1 = q; s, w, n, e = (b.side(*q, d) for d in 'swne'); L = s.L; m = L / 2; fr = 'enwhfr'
    body(b, q, low, Y(1.9), W); n.face(0, L, Y(1.9), E, 0, W); e.face(0, e.L, Y(1.9), E, 0, W); k = dict(lit=.35, blinds=.5); O = lambda u, y, a, h, px=1, ys=(.55,), arch=0, dd=.25, f=fr: op(u, Y(y), a, h, W, px, ys, f, dd, .08, None, arch, **k)
    wall3(s, 0, L, Y(1.9), E, [O(m - 5.4, 2.4, 1.35, 2.8), O(m + 5.4, 2.4, 1.35, 2.8), O(m, 1.95, 2.3, 3.6, 2, (.75,), 0, .4, 'enbzfr')] + [O(m + t * 1.45, 8.15, 1.15, 2.0, 1, (), 1, .7, 'enbzfr') for t in (-1, 0, 1)] + [O(m + t * 5.4, 8.1, .75, 1.35, 1, (), 4, .25, 'enbzfr') for t in (-1, 1)], W)
    wall3(w, 0, w.L, Y(1.9), E, [O(u, y, 1.25, h) for u in (6.8, 9.6, 12.4, 15.2, 18., 20.4) for y, h in ((2.4, 2.7), (8., 2.4))], W)
    b.cornice(rect(*q), E, .9, .75, T_, dent=0 if b.lod else 1.2)
    if not b.lod:
        for y, h, o in ((7.25, .22, .1), (11.0, .12, .06)): [X.box(0, X.L, Y(y), Y(y + h), 0, o, T_, sides=False) for X in (s, w)]
        for t in (-1, 1):
            u = m + t * 5.4; s.poly([(u - .95, Y(5.45)), (u + .95, Y(5.45)), (u + .5, Y(5.85)), (u - .5, Y(5.85))], .16, T_); s.box(u - .95, u + .95, Y(5.25), Y(5.45), 0, .2, T_); R = [(u + 1.05 * math.cos(a), Y(8.8) + 1.35 * math.sin(a)) for a in [2 * math.pi * j / 12 for j in range(12)]]; I_ = [(u + .5 * math.cos(a), Y(8.77) + .8 * math.sin(a)) for a in [2 * math.pi * j / 12 for j in range(12)]]; s.band(I_, R, .1, T_, closed=True); s.box(u - .7, u + .7, Y(10.05), Y(10.3), 0, .16, T_); s.box(m + t * 2.35 - .2, m + t * 2.35 + .2, Y(8.), Y(11.), 0, .16, T_)
        s.box(m - 2.4, m + 2.4, Y(10.35), Y(11.), .0, .08, T_)
    # centre gable of stone on the roof
    r = [(m - 2.3, E), (m + 2.3, E), (m + 2.3, E + 1.5), (m + 1.5, E + 1.75), (m + 1.3, E + 2.7), (m + .55, E + 3.), (m, E + 3.7), (m - .55, E + 3.), (m - 1.3, E + 2.7), (m - 1.5, E + 1.75), (m - 2.3, E + 1.5)]; slab_(s, r, -.5, .1 + .4, W) if not b.lod else s.poly(r, 0, W); b.top([(x0 + m - 2.2, z1 - 4.), (x0 + m + 2.2, z1 - 4.), (x0 + m + 2.2, z1), (x0 + m - 2.2, z1)], E + 1.5, R_); b.lod or [s.face(m + t - .45, m + t + .45, E + .35, E + 1.9, .02, 'dark', G1(.9, 1.55, 1, 2, WH, lit=.3), 1, 1) for t in (0,)]; b.lod or [s.box(m + t * 2.05 - .18, m + t * 2.05 + .18, E, E + 2.1, .0, .3, T_) for t in (-1, 1)]
    hipr(b, (x0 - .2, z0 - .2, x1 + .2, z1 + .2), E, (-344.6, -626.5, -343.4, -615.5), 70.1, R_, T_, 0)
    # round towers
    def tower(x, z, r, a0, a1, base=False):
        N = 14
        if b.lod:
            b.lathe(x, z, [(r, low), (r, E + 2.8)], W, 7, flat=False); b.lathe(x, z, [(r + .6, E + 2.8), (.05, E + 7.2)], C_, 7)
            for A in (a0 + (a1 - a0) * .2, a0 + (a1 - a0) * .8):
                dx, dz = math.cos(A), math.sin(A); X = b.radial(x + dx * (r + .03), z + dz * (r + .03), dx, dz, 1.4); [X.face(0, 2.8, Y(y), Y(y + h), 0, 'dark', G1(2.8, h, 2, 2, WH, lit=.35, blinds=.5), 1, 1) for y, h in ((2.4, 2.8), (8., 2.5), (12.75, 1.45))]
            return
        b.lathe(x, z, [(r + .12, low), (r + .12, Y(1.9)), (r, Y(1.95)), (r, E - .3)], W, N, flat=False); b.lathe(x, z, [(r, E - .9), (r + .35, E - .45), (r + .4, E), (r - .1, E + .1)], T_, N); b.lathe(x, z, [(r - .15, E), (r - .15, E + 2.7)], W, N); b.lathe(x, z, [(r - .15, E + 2.35), (r + .55, E + 2.75), (r + .6, E + 2.95)], T_, N); b.lathe(x, z, [(r + .65, E + 2.95), (r * .55, E + 4.9), (.05, E + 7.2)], C_, N)
        b.lod or (b.lathe(x, z, [(.05, E + 7.1), (.2, E + 7.4), (.06, E + 7.6), (.02, E + 8.4)], C_, 6), b.lathe(x, z, [(r + .02, Y(7.25)), (r + .12, Y(7.3)), (r + .12, Y(7.5)), (r + .02, Y(7.55))], T_, N))
        for j in range(5):
            A = a0 + (a1 - a0) * j / 4; dx, dz = math.cos(A), math.sin(A)
            for y, h, a in ((2.4, 2.8, 1.15), (8., 2.5, 1.15), (12.75, 1.45, .95)):
                if (b.lod and j % 2) : continue
                X = b.radial(x + dx * (r + .03), z + dz * (r + .03), dx, dz, a / 2); X.face(0, a, Y(y), Y(y + h), .0, 'dark', G1(a, h, 1, 2, WH, lit=.35, blinds=.5), 1, 1)
                if not b.lod: X.box(-.12, a + .12, Y(y + h), Y(y + h + .25), -.12, .12, T_); y < 12 and X.box(-.12, a + .12, Y(y - .16), Y(y), -.12, .12, T_, bottom=False); y > 12 and [X.box(t, t + .16, Y(y), Y(y + h), -.1, .1, T_, bottom=False) for t in (-.18, a + .02)]
    pi = math.pi; tower(-352.6, -610.2, 2.95, pi * .42, pi * 1.08); tower(-335.4, -610.2, 2.95, -pi * .08, pi * .58); tower(-353.2, -629., 2.6, pi * .85, pi * 1.45)
    y = (-334., -621.3, -332.4, -614.); b.lod or body(b, y, low, E + .2, W, 'nes'); b.top(rect(*y), E + .2, C_)
    for x, z in ((-353., -624.9), (-353., -618.4), (-335., -630.2), (-335., -618.))[:2 if b.lod else 4]: chim(b, x, z, 1.1, 1.5, E - .5, 69.7, T_, T_)
    # dormers with round gables on the west slope
    for z in (-621.6, -615.6): b.lod or dorm(b, 'w', -353.3, z, 1.7, E + .2, 1.9, 2.4, W, T_, R_, 'gable', .7, .15)
    # front porch: four columns, balcony, steps; west porch with the drive
    p = (x0 + m - 3.9, z1, x0 + m + 3.9, z1 + 3.); v = b.side(*p, 's'); body(b, p, low, Y(1.9), W, 'esw'); b.top(rect(*p), Y(1.9), T_); [cols(b, x0 + m + t, z1 + 2.5, Y(1.95), Y(5.9), .27, T_, 10) for t in ((-3.5, -2.1, 2.1, 3.5) if not b.lod else (-3.5, 3.5))]; slabq(b, (p[0] - .15, z1, p[2] + .15, p[3] + .15), Y(5.9), Y(7.), T_); bal(b, [(p[0] + .1, z1), (p[0] + .1, p[3] - .1), (p[2] - .1, p[3] - .1), (p[2] - .1, z1)], Y(7.), 1., T_, .07, .34, .34)
    stairs(v, v.L / 2 - 2.2, v.L / 2 + 2.2, g - .1, Y(1.9), 0, 3.2, T_); b.lod or [b.box(x0 + m + t * 2.55, low, z1 + 4.4, .7, Y(1.2) - low, 2.8, T_) for t in (-1, 1)]
    p = (-359.4, -626.6, x0, -619.8); [b.box(x, low, z, 1.2, Y(1.) - low, 1.2, W) for x in (-358.7,) for z in (-625.9, -620.5) if not b.lod]; [cols(b, -358.7 + d, z, Y(1.), Y(5.6), .2, T_, 8) for d in ((-.3, .3) if not b.lod else (0,)) for z in (-625.9, -620.5)]; slabq(b, p, Y(5.6), Y(6.5), T_); bal(b, [(x0 + .1, p[1] + .1), (p[0] + .1, p[1] + .1), (p[0] + .1, p[3] - .1), (x0 + .1, p[3] - .1)], Y(6.5), .9, T_, .06, .36, .3)
    # carriage house: cream stone, brown hipped roof with a small lantern, orange door under a round dormer on the west side
    q = (-332.3, -660., -311.9, -643.8); body(b, q, 50.2, 58.2, W); hip_(b, q, 58.2, 61.9, 'ennbh', None, .7, T_, .22); X = b.side(*q, 'w'); wins(X, (2.4, 5.4, 11., 14.), (53., 56.), 1., 1.5, 1, 1, wc='#8f897a'); r = [(6.6, 52.), (9.8, 52.), (9.8, 59.2)] + [(8.2 + 1.6 * math.cos(math.pi * j / 6), 59.2 + 1. * math.sin(math.pi * j / 6)) for j in range(1, 6)] + [(6.6, 59.2)]; slab_(X, r, 0, .18, W); X.face(7.3, 9.1, 52.3, 57.6, .2, 'ennbo'); b.lod or X.poly(ell(8.2, 59., .55, .55, 10), .2, 'dark')
    b.lod or b.lathe(-322.1, -651.9, [(.7, 61.5), (.7, 62.6), (.95, 62.7), (.02, 63.5)], C_, 8)
# ---------------------------------------------------------------- Kahn house (Anniversary Inn), 678 East (way 595951863): the street front of the photograph. East and west sides only from the film, few windows; south: not seen.
rc('ncb', '#5b3529', '#4d2b22', .3, .3); en('ncg', '#6b675f', .85, 'wood', 1.6, grime=.3); en('ncs', '#736a5f', .95, 'stone', 1.6, course=.4, block=.8, joint=.015, js=.4, grime=.35); en('ncr', '#464039', .9, 'slate', 1.5, grime=.25); en('nce', '#5e6b72', .5)
def kahn(b):
    b.m = B = 'enncb'; G, S, R_, M = 'enncg', 'enncs', 'enncr', 'ennce'; b.small = .35; g = 51.9; low = 49.8; Y = lambda v: g + v; q = (-127.2, -541.6, -117.4, -523.); x0, z0, x1, z1 = q; E = Y(8.5); n = b.side(*q, 'n'); L = n.L; f = 'enncg'
    body(b, q, low, Y(.7), S); body(b, q, Y(.7), E, B, 'esw'); k = dict(lit=.4, blinds=.5)
    O = lambda u, y, a, h: op(u, Y(y), a, h, B, 1, (), f, .14, .09, None, **k)
    wall3(n, 0, L, Y(.7), E, [O(3.55, .95, 1.05, 2.75), O(5.15, .95, 1.05, 2.75), O(3.55, 5.0, 1.05, 2.5), O(5.15, 5.0, 1.05, 2.5), O(8., 5.1, 1.0, 2.2), O(9.0, 5.1, .8, 2.2), O(8.5, .8, 1.1, 2.6)], B)
    for X in (n, b.side(*q, 'e'), b.side(*q, 'w')): b.lod or [X.box(0, X.L, Y(y), Y(y + h), 0, o, m_) for y, h, o, m_ in ((4.35, .35, .1, S), (3.75, .3, .04, S), (7.55, .3, .04, S), (8.05, .45, .16, G))]
    wins(b.side(*q, 'e'), (6.5, 10., 14.), (Y(1.2), Y(5.)), 1., 2.3, 1, 2, wc='#5b3529', head=S); wins(b.side(*q, 'w'), (4.5, 8.5, 12.5), (Y(1.2), Y(5.)), 1., 2.3, 1, 2, wc='#5b3529', head=S)
    # corner turret at the left end of the front (north-east): stone foot storey, open-work wooden storey, pointed eight-sided roof with three small dormers
    cx, cz, r = -118.6, -541.4, 2.45; P = circle(cx, cz, r, 8, math.pi / 8); W8 = b.walls(P)
    for X in W8:
        N = X.N(); a = X.L / 2; seen = N[2] < .5
        X.face(0, X.L, low, Y(4.6), 0, S); X.face(0, X.L, Y(4.6), E, 0, G)
        if not seen: continue
        X.face(a - .62, a + .62, Y(.95), Y(3.85), .02, 'dark', G1(1.24, 2.9, 1, 1, (.14, .13, .12), lit=.4, blinds=.5), 1, 1); r_ = [(a - .6, Y(5.5)), (a + .6, Y(5.5))] + [(a + .6 * math.cos(math.pi * j / 8), Y(6.95) + .5 * math.sin(math.pi * j / 8)) for j in range(9)]; X.poly(r_, .02, 'dark')
        if b.lod: continue
        X.box(-.02, X.L + .02, Y(4.3), Y(4.55), 0, .16, S); X.box(0, X.L, Y(5.35), Y(5.5), 0, .1, G); [X.box(.15 + (X.L - .3) * j / 7 - .035, .15 + (X.L - .3) * j / 7 + .035, Y(4.75), Y(5.35), .0, .07, S, bottom=False) for j in range(8)]; [X.box(u - .09, u + .09, Y(4.6), Y(7.5), 0, .14, G, bottom=False) for u in (.06, X.L - .06)]; X.box(.2, X.L - .2, Y(7.75), Y(8.1), 0, .06, B); X.box(-.02, X.L + .02, Y(7.5), Y(7.65), 0, .12, S)
    b.frustum(circle(cx, cz, r + .55, 8, math.pi / 8), E, circle(cx, cz, r - .1, 8, math.pi / 8), E + 1., R_); b.frustum(circle(cx, cz, r - .1, 8, math.pi / 8), E + 1., [(cx, cz)], E + 7.1, R_); [F(X, G, E - .35, E) for X in b.walls(circle(cx, cz, r + .55, 8, math.pi / 8))]; b.lod or b.top(circle(cx, cz, r + .55, 8, math.pi / 8), E - .35, G, down=True)
    if not b.lod:
        for j in range(8): A = math.pi / 8 + j * math.pi / 4; b.bar((cx + (r - .08) * math.cos(A), E + 1.02, cz + (r - .08) * math.sin(A)), (cx, E + 7.12, cz), .05, M, 3)
        for A in (-math.pi / 2, -math.pi / 4, 0): dx, dz = math.cos(A), math.sin(A); X = b.radial(cx + dx * 2.35, cz + dz * 2.35, dx, dz, .5); X.box(0, 1., E + .7, E + 2., -1., 0, S, bottom=False); X.poly([(.22, E + .85), (.78, E + .85)] + [(.5 + .28 * math.cos(math.pi * i / 6), E + 1.75 + .28 * math.sin(math.pi * i / 6)) for i in range(7)], .02, 'dark'); X.poly([(-.15, E + 2.), (1.15, E + 2.), (.5, E + 2.75)], .05, S); [X.quad([(.5 + t * .7, E + 1.95, .1), (.5, E + 2.8, .1), (.5, E + 2.8, -1.3), (.5 + t * .7, E + 1.95, -1.)], X.N(t, 1, 0), R_) for t in (-1, 1)]
        b.lathe(cx, cz, [(.1, E + 7.), (.14, E + 7.3), (.04, E + 7.5), (.09, E + 7.9), (.01, E + 8.7)], M, 6)
    hipr(b, (x0 - .5, z0 - .5, x1 + .5, z1 + .5), E, (-122.9, -533.4, -121.9, -529.4), 65.4, R_, G, .3)
    chim(b, -120.3, -536.2, 1.2, .9, E, 66.2, B); chim(b, -125.6, -534.5, 1.2, .7, E, 64.8, B)
    b.lod or dorm(b, 'n', -125., -540.6, 2.4, E + .3, 1.7, 3., G, S, R_, 'gable', 1.1, .3, (1.7, 1.1), 2, 1)
    # wooden porch on the right of the front, with a small gable over the steps
    p = (-129.6, -544.2, -122.6, z0); v = b.side(*p, 'n'); T = Y(3.55); slabq(b, p, low, Y(.65), S, G, False); us = (.25, 2.2, 3.5, 5.2, v.L - .2); [v.box(u - .09, u + .09, Y(.65), T, -.34, -.14, G, bottom=False, always=True) for u in us]; v.box(0, v.L, T, T + .4, -.36, -.02, G, always=True); body(b, p, T, T + .4, G, 'ew')
    b.quad([(p[0] - .3, T + .35, p[1] - .4), (p[2] + .3, T + .35, p[1] - .4), (p[2] + .3, T + 1.35, z0), (p[0] - .3, T + 1.35, z0)], (0, 1, -.4), R_)
    if not b.lod:
        X = b.side(p[0], p[1] - .4, p[2], z0, 'n'); X.poly([(.4, T + .35), (3.9, T + .35), (2.15, T + 1.45)], .02, B); [X.poly(ccw3([(2.15 + t * 2., T + .3), (2.15 + t * 1.6, T + .3), (2.15, T + 1.25), (2.15, T + 1.55)]), .08, G) for t in (-1, 1)]; [X.quad([(2.15 + t * 2., T + .3, .1), (2.15, T + 1.55, .1), (2.15, T + 1.55, -1.6), (2.15 + t * 2., T + .3, -.1)], X.N(t, 1.2, 0), R_) for t in (-1, 1)]; [X.poly(ell(2.15, T + .42, r1, r1 * .8, 9, 0, math.pi), .03 + .01 * i, m_) for i, (r1, m_) in enumerate(((.8, G), (.62, B), (.42, G)))]
        for a, c in zip(us, us[1:]):
            if a == 2.2: continue
            [v.box(a + .15 + (c - a - .3) * j / 6 - .03, a + .15 + (c - a - .3) * j / 6 + .03, Y(.7), Y(1.35), -.28, -.2, G, bottom=False) for j in range(7)]; v.box(a, c, Y(1.35), Y(1.45), -.3, -.18, G)
        [v.box(.3 + .28 * j, .36 + .28 * j, T - .42, T, -.28, -.2, G, bottom=False) for j in range(23)]; v.box(0, v.L, T - .5, T - .42, -.3, -.18, G, sides=False); door(n, 8.5, Y(.75), 2, .6, 2.6, .0, G); v.box(2.35, 3.35, T - 1.05, T - .5, -.2, -.14, 'enjpk'); stairs(v, 2.25, 3.45, g - .1, Y(.6), 0, 1.1, S)
# ---------------------------------------------------------------- Ladies' Literary Club, 850 East (way 573002268): north front and west side from the photograph and T728u9DOa6I 680 to 684 s; east and south sides not seen.
rc('ndb', '#4f2f29', '#40241f', .3, .3); en('ndf', '#54262a', .6); en('ndr', '#7f8079', .7, 'metal', 2.2, grime=.3); en('ndc', '#a39a86', .85, 'plaster', 3., grime=.3); en('ndp', '#7b6660', .9, 'concrete', 3., grime=.35)
def ladies(b):
    b.m = B = 'enndb'; F_, R_, C_, P_ = 'enndf', 'enndr', 'enndc', 'enndp'; b.small = .3; low, g, E = 58.9, 61.3, 66.45; q = (297.8, -547.2, 316.5, -516.2); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L
    body(b, q, low, g + .55, P_); body(b, q, g + .55, 64.95, B); body(b, q, 64.95, E, C_, 'nw'); body(b, q, 64.95, E, B, 'es'); hip_(b, q, E, 71.1, R_, None, 1.35, F_, .26)
    q2 = (297.9, -516.2, 307.4, -511.1); body(b, q2, low, 64.8, B, 'esw'); b.top(rect(*q2), 64.8, 'roofwhite')
    # west side: tall brick piers with narrow lights between them, red frames on the plaster band
    for c in (4.6, 14.8, 25.): wins(w, (c - 1.1, c, c + 1.1), (62.55,), .62, 3.3, 1, 3, (.16, .06, .06), wc='#4f2f29', o=.03); b.lod or [w.box(c + t - .16, c + t + .16, 62.3, E, 0, .12, B, bottom=False) for t in (-1.65, -.55, .55, 1.65)]
    b.lod or [w.box(0, w.L, y, y + .16, 0, .07, m_, sides=False) for y, m_ in ((62.1, P_), (64.82, F_))]; wins(w, (9.8, 20.), (g + .1,), .9, .8, 1, 1, (.16, .06, .06), wc='#7b6660')
    if not b.lod:
        for X, a, c in ((n, .6, 6.8), (n, 7.8, 11.2), (n, 12.2, L - .6), (w, .6, 2.6), (w, 6.9, 12.5), (w, 17., 22.8)):
            for u0, u1, y0, y1 in ((a, c, 65.12, 65.2), (a, c, 66.0, 66.08), (a, a + .08, 65.12, 66.08), (c - .08, c, 65.12, 66.08), (a + .5, c - .5, 65.52, 65.6)): X.box(u0, u1, y0, y1, 0, .04, F_, bottom=False, sides=False)
    # deep porch across the front: flat red-edged roof on broad brick piers, steps between low walls
    x0, x1, zf = 298.6, 311.6, -550.3; p = (x0, zf, x1, -547.2); v = b.side(*p, 'n'); slabq(b, p, low, g + .5, P_, P_, False); slabq(b, (x0 - 1.5, zf - .9, x1 + .9, -547.2), 64.55, 64.95, F_, R_)
    for x in (299.3, 303.3, 306.9, 310.9): b.box(x, g + .5, zf + .55, 1.05, 64.55 - g - .5, 1.05, B)
    for a, c in ((299.8, 302.8), (307.4, 310.4)): b.box((a + c) / 2, g + .5, zf + .4, c - a, .85, .4, B); b.lod or b.box((a + c) / 2, g + 1.35, zf + .4, c - a + .1, .12, .55, P_)
    stairs(v, v.L - 7.7, v.L - 5.3, g - .1, g + .5, 0, 1.4, P_); wins(n, (6.6, 9., 15., 17.), (62.4,), 1.3, 2.0, 1, 1, (.16, .06, .06), wc='#4f2f29'); b.lod or door(n, 11.9, g + .55, 2, .95, 2.35, .0, F_)
    chim(b, 314.9, -546.2, 1.5, .95, low, 72.6, B)
# ---------------------------------------------------------------- Steiner American building (Alsco), 505 East (way 566879932): seen from the court (photograph) and from the street (613 to 619 s). North and west sides: not seen, same wall without posts.
en('neb', '#4b3a31', .95, 'concrete', 2.4, grime=.35); en('neg', '#352822', .95); en('nes', '#8f8a7d', .85, 'concrete', 3., grime=.35); en('net', '#6f6156', .95, 'concrete', 2.4, grime=.4)
def steiner(b):
    b.m = B = 'enneb'; S = 'ennes'; b.small = .4; g = 48.9; low = 46.8; T = 55.75; yf = 52.0; A = (-570., -645.8, -548.8, -604.6); N_ = (-548.8, -645.8, -528.6, -625.2); P = (-543.6, -619.9, -535.4, -611.7)
    def ribs(w, a, c, y0, y1): b.lod or [w.face(u, u + .07, y0, y1, .012, 'enneg') for u in np.arange(a + .3, c - .1, .62)]
    def post(w, u, T=T, d=.95):
        [w.box(u + t - .24, u + t + .24, low, T, d - .55, d, S, bottom=False, always=True) for t in ((-.42, .42) if not b.lod else (0,))]; b.lod or w.box(u - 1.25, u + 1.25, T - .05, T + .5, 0, d + .55, S, always=True)
        if not b.lod: w.face(u - 1.1, u + 1.1, yf + .25, T - .3, .02, 'dark', G1(2.2, T - yf - .55, 2, 1, DK, lit=.35, glass=SG2), 1, 1)
    def wing(q, dirs, T=T, core=None):
        for d in dirs:
            w = b.side(*q, d); w.face(0, w.L, low, yf - .35, -.0, 'ennet'); w.box(-.1, w.L + .1, yf - .35, yf + .12, 0, .35, S, always=True); w.face(0, w.L, yf + .1, T, 0, B); w.box(-.05, w.L + .05, T - .32, T + .12, -.3, .12, S, always=True); d in 'esw' and ribs(w, 0, w.L, yf + .12, T - .32)
        b.top(rect(*q), T, 'roofwhite')
    wing(A, 'wsn'); wing(N_, 'nes'); w = b.side(*A, 'e'); L = w.L; cut = 645.8 - 625.2
    e = b.wall((-548.8, -625.2), (-548.8, -604.6)); e = e if e.N()[0] > 0 else b.wall((-548.8, -604.6), (-548.8, -625.2)); e.face(0, e.L, low, yf - .35, 0, 'ennet'); e.box(0, e.L, yf - .35, yf + .12, 0, .35, S, always=True); e.face(0, e.L, yf + .1, T, 0, B); e.box(0, e.L, T - .32, T + .12, -.3, .12, S, always=True); ribs(e, 0, e.L, yf + .12, T - .32)
    s = b.side(*A, 's'); [post(s, u) for u in (1.3, 10.6, s.L - 1.3)]; [post(e, u) for u in (1.4, 9.4)]; x = b.side(*N_, 's'); [post(x, u) for u in (10.5, x.L - 1.3)]; x = b.side(*N_, 'e'); [post(x, u) for u in (1.5, 10., x.L - 1.4)]
    b.extrude(rect(-566., -639.5, -555.6, -609.5), T, 57.25, S, 'roofwhite'); b.extrude(rect(-555.6, -639.5, -535., -630.), T, 57.25, S, 'roofwhite')
    # the tall pavilion in the court and the glass bridge that ties it to the west wing
    body(b, P, low, 57.9, B); [ribs(b.side(*P, d), 0, 8.2, g, 57.6) for d in 'nesw']; b.top(rect(*P), 57.9, 'roofwhite'); [b.side(*P, d).box(-.1, 8.3, 57.62, 58.02, -.3, .15, S, always=True) for d in 'nesw']; b.extrude(rect(-541.6, -617.9, -537.4, -613.7), 57.9, 58.5, S, 'roofwhite')
    for d in 'esw': w = b.side(*P, d); [post(w, u, 57.3, 1.) for u in ((4.1,) if d != 'e' else (4.1,))]
    q = (-548.8, -619.6, -543.6, -613.); [b.side(*q, d).box(0, 5.2, yf - .35, yf + .12, -.2, .2, S, always=True) for d in 'ns']; b.top(rect(*q), 55.6, 'roofwhite'); b.lod or b.top(rect(*q), yf - .35, S, down=True)
    for d in 'ns': w = b.side(*q, d); w.box(0, w.L, 55.2, 55.65, -.2, .1, S, always=True); glassy(w, 0, w.L, yf + .12, 55.2, 4, (), KF, 0)
    # brown terrace walls with a pale edge along the street
    for a, c, z, t in ((-569.5, -552.5, -600.4, 50.3), (-541., -529., -604., 50.1)): b.box((a + c) / 2, 47., z, c - a, t - 47., .35, 'ennet'); b.lod or b.box((a + c) / 2, t, z, c - a + .1, .14, .5, S)
# ---------------------------------------------------------------- Rectory of the Cathedral of the Madeleine, 331 East (way 237417870): south front from the photograph; the other sides only plain rough stone.
en('nfs', '#857f70', .95, 'stone', 1.5, course=.34, block=.7, joint=.02, js=.6, grime=.35); en('nft', '#a59c85', .8, 'plaster', 3., grime=.3); en('nfr', '#3b3d3f', .85, 'slate', 1.5, grime=.25); en('nfd', '#6f3b2c', .9, 'brick', 1.6, grime=.35)
def rectory(b):
    b.m = S = 'ennfs'; T_, R_ = 'ennft', 'ennfr'; b.small = .35; low, g = 43.3, 45.3; fl = 47.2; x0, xm, x1, z0, zg, zf = -970.6, -964.7, -955.9, -628.5, -602.6, -601.; E = 55.4
    q = (x0, z0, x1, -604.6); body(b, q, low, E, S); hipr(b, (x0 - .4, -619.6, x1 + .5, -604.2), E, (x0 + 3.6, -615.6, x1 - 3.4, -608.2), 59.8, R_, T_, .3); hipr(b, (x0 - .4, z0 - .4, x1 + .4, -619.6), E - .3, (x0 + 2.4, z0 + 2.2, x1 - 2.4, -619.7), 57.6, R_, T_, .3)
    # the gabled part at the left, three storeys, cross on top
    p = (x0, -606., xm, zg); v = b.side(*p, 's'); m = v.L / 2; k = dict(lit=.35, blinds=.4); O = lambda u, y, a, h, px=1: op(u, y, a, h, S, px, (.5,), 'enwhfr', .2, .08, (.12, .18, .1), **k)
    gend(v, low, E, 60.2, S, [O(m, fl + 1., 2.7, 1.9, 3), O(m - 1.05, 51.6, .95, 1.75), O(m + 1.05, 51.6, .95, 1.75), O(m - .65, 55.5, .75, 1.15), O(m + .65, 55.5, .75, 1.15)]); [b.side(*p, d).face(0, 3.4, low, E, 0, S) for d in 'ew']
    roof_(b, x0, -612., xm, zg + .1, E, 60.25, 'z', (x0 + xm) / 2, R_, .0); b.lod or [v.poly(ccw3([(m + t * (m + .1), E - .1), (m + t * (m + .1), E + .2), (m, 60.5), (m, 60.15)]), .12, T_) for t in (-1, 1)]; X = v.p(m, 0, -.1); b.bar((X[0], 60.3, X[2]), (X[0], 61.9, X[2]), .07, T_); b.bar((X[0] - .42, 61.45, X[2]), (X[0] + .42, 61.45, X[2]), .07, T_)
    # one-storey front at the right with the deep porch, flat roof with a railing
    p = (xm, -604.6, x1, zf); s = b.side(*p, 's'); L = s.L; a = 3.1; T = 51.1; s.face(a, L, low, T - .55, 0, S); lays(s, [(4.35, fl + 1.05, 1.05, 1.75, 1, 2), (5.55, fl + 1.05, 1.05, 1.75, 1, 2), (7.1, fl + 1.05, 1.05, 1.75, 1, 2), (8.1, fl + 1.05, .8, 1.75, 1, 2)], .02, T_, T_); s.face(0, a, low, fl, 0, S); b.side(*p, 'e').face(0, 3.6, low, T - .55, 0, S)
    b.top(rect(xm, -604.6, xm + a, zf), fl, T_); X = b.side(xm, -608., xm + a, -604.55, 's'); X.face(0, a, fl, T - .55, 0, 'dark'); door(X, 1.55, fl, 1, 1.15, 2.3, .02, 'enbzfr'); X = b.side(xm + a, -604.6, x1, zf, 'w'); X.face(0, X.L, fl, T - .55, 0, S)
    b.box(xm + .3, fl, zf - .3, .45, T - .55 - fl, .45, T_); slabq(b, (xm - .25, -604.6, x1 + .3, zf + .35), T - .55, T, T_); b.lod or b.top(rect(xm - .25, -604.5, x1 + .3, zf + .35), T + .01, 'roofwhite'); bal(b, [(xm - .1, zf + .2), (x1 + .15, zf + .2), (x1 + .15, -604.6)], T, .75, 'enjpk', .02, .2)
    # wide dormer with four lights
    v = b.side(-963.4, -607.8, -958., -605.2, 's'); v.face(0, v.L, E, 57.9, 0, T_); [b.side(-963.4, -607.8, -958., -605.2, d).face(0, 2.6, E, 57.9, 0, R_) for d in 'ew']; hipr(b, (-963.7, -609., -957.7, -604.9), 57.9, (-962.2, -608., -959.2, -606.6), 58.7, R_, T_, .2); wins(v, (.75, 2.05, 3.35, 4.65), (56.1,), .95, 1.45, 1, 2, wc='#a59c85')
    chim(b, -969.6, -611.6, .9, 1.2, E, 61.2, 'ennfd'); chim(b, -957.2, -611.6, .9, 1.2, E, 61., 'ennfd')
    # the brown flight of steps between grey cheek walls
    v = b.side(xm, zf, xm + a, zf + .1, 's'); stairs(v, .35, a - .2, g - .2, fl, .3, 4.6, 'ennfd'); [b.box(xm + t, low, zf + 2.6, .4, g + .7 - low, 4.6, S) for t in (.1, a)]
# ---------------------------------------------------------------- 808 to 818 East on the corner of 800 East (ways 573000945, 573002130): sandstone and dark shingles, west and north sides from 670 to 673 s. East and south: not seen, plain.
en('ngs', '#7a5341', .95, 'stone', 1.6, course=.36, block=.75, joint=.015, js=.45, grime=.35); en('ngw', '#33291f', .95, 'slate', 1.1, grime=.25); en('ngr', '#2f2c29', .9, 'slate', 1.5, grime=.25); en('ngt', '#5a4437', .8); en('ngl', '#77797a', .5, 'metal', 2.)
def corner808(b):
    b.m = S = 'enngs'; W, R_, T_, M = 'enngw', 'enngr', 'enngt', 'enngl'; b.small = .35; low, g = 54.8, 57.2; y2, E = 61.4, 64.6; q = (177.6, -540.4, 193.8, -526.4); x0, z0, x1, z1 = q; w, n = b.side(*q, 'w'), b.side(*q, 'n')
    body(b, q, low, y2, S); body(b, q, y2, E, W); K = 70.4
    # roofs: one ridge to the west, one to the north
    roof_(b, x0 - .35, -534.8, 189., z1, E, K, 'x', -530.6, R_, .3); w.poly([(5.6, E), (w.L, E), (w.L / 2 + 2.8, K)], 0, W); roof_(b, 184., z0 - .35, x1, z1 + .3, E, K, 'z', 188.9, R_, .3); n.poly([(0, E), (x1 - 184., E), ((x1 - 184.) / 2, K)], 0, W); s = b.side(*q, 's'); s.poly([(184. - x0, E), (s.L, E), (188.9 - x0, K)], 0, W); hipr(b, (x0 - .3, z0 - .3, 187., -533.), E, (181.5, -536.2, 187., -533.1), 68.2, R_, T_, .2)
    if not b.lod:
        [X.box(0, X.L, y2 - .12, y2 + .12, 0, .1, T_, sides=False) for X in (w, n)]; [w.poly(ccw3([(9.8 + t * 4.25, E - .1), (9.8 + t * 4.25, E + .2), (9.8, K + .1), (9.8, K - .35)]), .32, T_) for t in (-1, 1)]; [n.poly(ccw3([(4.9 + t * 4.95, E - .1), (4.9 + t * 4.95, E + .2), (4.9, K + .1), (4.9, K - .35)]), .32, T_) for t in (-1, 1)]
    wins(w, (7.8, 9.8, 11.8), (62.,), 1.1, 1.8, 1, 2, wc='#33291f', head=T_, sill=T_); wins(w, (8.6, 11.4), (58.5,), 1.5, 2.1, 1, 2, wc='#7a5341', head=S, sill=S); wins(w, (9.8,), (65.6,), 1.6, 1.5, 3, 1, wc='#33291f', head=T_, sill=T_)
    wins(n, (3.2, 6.6), (62.,), 1.1, 1.8, 1, 2, wc='#33291f', head=T_, sill=T_); wins(n, (4.9,), (65.6,), 1.4, 1.4, 2, 1, wc='#33291f', head=T_, sill=T_); wins(n, (3.2, 6.8), (58.5,), 1.3, 2., 1, 2, wc='#7a5341', head=S, sill=S)
    # round corner tower, bell roof with pale metal foot, finial, small dormers
    cx, cz, r = 178.3, -539.7, 2.35; N = 8 if b.lod else 16; b.lathe(cx, cz, [(r + .1, low), (r + .1, y2 - .3), (r, y2)], S, N); b.lathe(cx, cz, [(r, y2), (r, 66.2)], W, N); b.lathe(cx, cz, [(r, 65.9), (r + .5, 66.25), (r + .5, 66.45)], T_, N); b.lathe(cx, cz, [(r + .55, 66.45), (r - .1, 67.4), (r * .62, 68.9), (r * .25, 70.2), (.05, 70.9)], R_, N); b.lathe(cx, cz, [(.05, 70.8), (.28, 71.2), (.1, 71.5), (.2, 71.9), (.02, 72.7)], M, 7)
    for A in ([math.radians(a) for a in (-190, -140, -100, -60)]):
        dx, dz = math.cos(A), math.sin(A)
        for y, h, m_ in ((58.6, 2.1, S), (62.1, 2., T_)): X = b.radial(cx + dx * (r + .09), cz + dz * (r + .09), dx, dz, .5); X.face(0, 1., y, y + h, .02, 'dark', G1(1., h, 1, 2, WH, lit=.35, blinds=.4), 1, 1); b.lod or (X.box(-.1, 1.1, y + h, y + h + .22, -.05, .1, m_), X.box(-.1, 1.1, y - .14, y, -.05, .1, m_))
    for A in (-math.pi * .75, -math.pi * .3): dx, dz = math.cos(A), math.sin(A); X = b.radial(cx + dx * (r + .1), cz + dz * (r + .1), dx, dz, .5); b.lod or (X.box(0, 1., 66.5, 67.7, -1., 0, W, bottom=False), X.face(.2, .8, 66.65, 67.5, .02, 'dark'), X.poly([(-.15, 67.7), (1.15, 67.7), (.5, 68.6)], .04, T_), [X.quad([(.5 + t * .65, 67.68, .08), (.5, 68.62, .08), (.5, 68.62, -1.2), (.5 + t * .65, 67.68, -.8)], X.N(t, 1, 0), R_) for t in (-1, 1)])
    # the big stepped chimney on the west side
    z = -536.; b.box(x0 - .25, low, z, .9, 64.5 - low, 1.7, S); b.box(x0 - .15, 64.5, z, .8, 5.3, 1.35, S); b.lod or ([b.box(x0 - .58, 65., z + t, .12, 4.4, .26, S) for t in (-.45, 0, .45)], b.box(x0 - .15, 69.6, z, 1., .25, 1.6, S), b.box(x0 - .15, 69.85, z, 1.15, .2, 1.8, S)); chim(b, 188.6, -528.6, .9, .7, E, 71.6, S)
# ---------------------------------------------------------------- Mrs. Backer's Pastry Shop, 434 East (way 595951874), ST20 152 to 166, T728u9DOa6I 597 to 603 s, 600 to 602 s for the pole sign. South: not seen.
en('nhp', '#a9767f', .88, 'plaster', 3., grime=.25); en('nht', '#b98a92', .8, 'plaster', 3., grime=.2); en('nhb', '#1f6f9a', .5); en('nhr', '#4a4c45', .9, 'slate', 1.5, grime=.3); en('nhg', '#8f8a86', .8); en('nho', '#b38a2e', .4, 'metal', 2., metal=.4); en('nhd', '#6e2a2a', .85); en('nhs', '#3c67ae', .5); en('nhk', '#2a2024', .8)
def backers(b):
    b.m = P = 'ennhp'; T_, B_, G_, W = 'ennht', 'ennhb', 'ennho', 'enwhfr'; b.small = .3; low, g = 41., 44.5; q = (-711., -548.3, -696.2, -542.); n = b.side(*q, 'n'); L = n.L; T = 50.9
    U = lambda x: -696.2 - x
    # front: parapet with a stepped, curved middle, moulded cornice, grey shield; shop glass under the canopy
    r = [(0, low), (L, low), (L, T), (10.3, T), (10.1, T + .35)] + [(7.4 + 2.7 * math.cos(t), T + .35 + .75 * math.sin(t)) for t in [math.pi * k / 8 for k in range(1, 8)]] + [(4.7, T + .35), (4.5, T), (0, T)]
    n.poly([(0, low), (L, low), (L, g + .5), (0, g + .5)], 0, P); n.poly([(0, 47.5), (L, 47.5)] + r[2:], 0, P); glassy(n, .5, 3.4, g + .5, 47.5, 2, (), WF_, -.0, lit=.7); glassy(n, 6.2, L - .5, g + .5, 47.5, 4, (), WF_, 0, lit=.7); n.face(0, .5, g + .5, 47.5, 0, P); n.face(L - .5, L, g + .5, 47.5, 0, P); n.face(3.4, 6.2, g + .5, 47.5, 0, 'dark')
    if not b.lod:
        up = r[2:]; [n.box(a, c, T - .14, T + .06, -.25, .14, T_, bottom=True) for a, c in ((0, 4.6), (10.2, L))]; J = [(7.4 + 2.72 * math.cos(t), T + .35 + .78 * math.sin(t)) for t in [math.pi * k / 10 for k in range(11)]]; I_ = [(7.4 + 2.55 * math.cos(t), T + .33 + .6 * math.sin(t)) for t in [math.pi * k / 10 for k in range(11)]]; n.band(I_, J, .12, T_); n.box(0, L, 50.05, 50.17, 0, .08, T_, sides=False)
        n.poly(ccw3([(2.55, 50.75), (3.45, 50.75), (3.5, 50.3), (3., 49.8), (2.5, 50.3)]), .08, 'ennhg'); n.edge(ccw3([(2.55, 50.75), (3.45, 50.75), (3.5, 50.3), (3., 49.8), (2.5, 50.3)]), 0, .08, 'ennhg')
        door(n, 4.8, g + .5, 2, .95, 2.3, .03, W); n.box(.4, L - .4, 47.05, 47.45, .06, .1, 'ennhk'); ftext(n, 'Danish - Pastries', 2., 47.15, .2, .11, W, 'Georgia', 'normal', .06); ftext(n, 'Cookies - Cupcakes - Pies', 9.6, 47.15, .2, .11, W, 'Georgia', 'normal', .06)
    [b.side(*q, d).face(0, 6.3, low, T, 0, P) for d in 'ew']; b.top(rect(*q), 49.4, 'roofwhite')
    # flat canopy on lattice posts, white board, the big blue letters on its edge, the coat of arms above
    p = (-704.9, -552., -696.6, -548.3); s = b.side(*p, 'n'); C = s.L; slabq(b, p, 47.55, 48.0, W); s.box(0, C, 47.5, 48.02, 0, .05, W, always=True)
    for u, o in ((.25, -.25), (C - .25, -.25)):
        for t in (-.16, .16): X = s.p(u + t, 0, o); b.bar((X[0], g, X[2]), (X[0], 47.55, X[2]), .025, W)
        b.lod or [b.bar(s.p(u - .16 * (-1) ** k, g + .3 * k, o), s.p(u + .16 * (-1) ** k, g + .3 * (k + 1), o), .014, W, 3) for k in range(10)]
    ltr(s, "Mrs.", 1.05, 48.12, .62, -.1, .1, B_, None, 'Georgia', 'bold', fit=1.3); ltr(s, "Backer's", 3.05, 48.1, .8, -.1, .1, B_, None, 'Old English Text MT', 'normal', fit=2.2); ltr(s, 'Pastry Shop', 6.1, 48.12, .62, -.1, .1, B_, None, 'Georgia', 'bold', fit=3.); b.lod and s.box(.6, C - .3, 48.1, 48.75, -.1, 0, B_, always=True)
    if not b.lod:
        ftext(s, 'CELEBRATING 80 YEARS', C / 2, 47.68, .19, .06, 'ensblk', 'Arial', 'bold', .06); u, y, o = 4.2, 49.1, -.35; [b.bar(s.p(u + t, 48., o - .05), s.p(u + t, 49.3, o - .05), .025, W, 3) for t in (-.4, .4)]
        slab_(s, ccw3([(u - .5, y + 1.05), (u + .5, y + 1.05), (u + .5, y + .45), (u, y - .15), (u - .5, y + .45)]), o, .06, G_); s.poly(ccw3([(u - .38, y + .95), (u, y + .95), (u, y + .05), (u - .38, y + .45)]), o + .07, 'ennhd'); s.poly(ccw3([(u, y + .95), (u + .38, y + .95), (u + .38, y + .45), (u, y + .05)]), o + .07, G_)
        for t in (-1, 1): slab_(s, ccw3([(u + t * .55, y + .1), (u + t * .95, y + .2), (u + t * 1.05, y + .75), (u + t * .85, y + 1.2), (u + t * .6, y + .8)]), o, .05, G_)
        slab_(s, [(u - .36, y + 1.12), (u + .36, y + 1.12), (u + .46, y + 1.5), (u + .2, y + 1.32), (u, y + 1.6), (u - .2, y + 1.32), (u - .46, y + 1.5)], o, .06, G_); s.poly(ell(u, y - .2, 1.0, .16, 12), o + .02, 'ennhs')
        for t in (-1, 1): X = s.p(C / 2 + t * 1.7, 0, .9); balu(b, (X[0], X[2]), (X[0], X[2] + 1.6), g + .1, 1., W, .16)
    X = s.p(C / 2, 0, -.6); [b.top([(X[0] + (2.1 - .35 * k) * math.cos(t), X[2] - (1.9 - .35 * k) * math.sin(t)) for t in [math.pi * j / 10 for j in range(11)]], g + .17 * (k + 1), 'ennhd') for k in range(3)]; b.lod or [F(v, 'ennhd', g - .5, g + .17 * (k + 1)) for k in range(3) for v in b.walls([(X[0] + (2.1 - .35 * k) * math.cos(t), X[2] - (1.9 - .35 * k) * math.sin(t)) for t in [math.pi * j / 10 for j in range(11)]])]
    # the pink two-storey house behind, hipped roof, outer stair on the east side
    h = (-709.4, -542., -696.4, -527.4); body(b, h, low, 51.7, P); hip_(b, h, 51.7, 54.3, 'ennhr', None, .35, T_, .2); e = b.side(*h, 'e'); wins(e, (4., 9.6), (48.9,), .8, 1.7, 1, 2, wc='#a9767f', head=T_); e.box(1.2, 2.2, 47.9, 50., 0, .03, W); wins(e, (3.4, 8., 12.), (45.2,), .8, 1.4, 1, 2, wc='#a9767f'); chim(b, -697.2, -536.6, .7, .9, 51.5, 54.7, P); chim(b, -697.4, -530.4, .7, .9, 51.5, 54.6, P)
    if not b.lod: e.quad([(1.1, 47.9, .05), (1.1, 47.9, 1.), (7.4, 43.6, 1.), (7.4, 43.6, .05)], e.N(.5, 1, 0), W); e.quad([(1.1, 47.7, 1.), (7.4, 43.4, 1.), (7.4, 43.7, 1.), (1.1, 48., 1.)], None, W); b.bar(e.p(1.1, 48.9, 1.), e.p(7.4, 44.6, 1.), .03, W, 4); e.box(-.2, 2.2, 47.8, 47.92, 0, 1.05, W)
    # pole sign on the car park to the east
    x, z = -690.4, -549.4; b.bar((x + .75, 43., z), (x + .75, 49.4, z), .08, 'ennhg')
    def f(w, o):
        m = w.L / 2; w.poly(ccw3([(m - .85, 49.05), (m + .85, 49.05), (m + .9, 48.1), (m + .55, 47.3), (m, 46.95), (m - .55, 47.3), (m - .9, 48.1)]), o - .02, 'ennhs'); w.poly(ccw3([(m - .74, 48.95), (m + .74, 48.95), (m + .78, 48.1), (m + .47, 47.4), (m, 47.1), (m - .47, 47.4), (m - .78, 48.1)]), o, W); ftext(w, "Mrs. Backer's", m, 48.55, .17, o + .01, 'ennhs', 'Georgia', 'bold', .06); [w.poly(ell(m + dx, 47.9 + dy, r_, r_, 8), o + .01, m_) for dx, dy, r_, m_ in ((0, 0, .26, 'ennhd'), (-.25, .1, .15, G_), (.25, .12, .15, T_), (0, -.35, .2, G_))]
        w.poly([(m - .6, 49.12), (m + .6, 49.12), (m + .8, 49.75), (m + .35, 49.4), (m, 49.9), (m - .35, 49.4), (m - .8, 49.75)], o, G_)
    if b.lod: b.box(x, 47., z, 1.6, 2.6, .12, W)
    else: [f(w, .06) for w in (b.wall((x - 1., z), (x + 1., z)), b.wall((x + 1., z), (x - 1., z)))]
# ---------------------------------------------------------------- Covey apartments west of the cathedral, T728u9DOa6I 566 to 572 s: 239 East (way 566876993) and the court building at A Street (ways 566877330, 566877874, 566877498, 566880136, 566878438, 566878679). Tan-yellow brick on a red-brown foot, dark cornice. North sides, east side of 239 and the court: not seen, plain.
rc('nia', '#83704f', '#786546', .3, .3); rc('nib', '#4e352d', '#432c26', .3, .3); en('nic', '#2c241e', .7); en('niy', '#94804e', .8); en('nir', '#741f22', .8)
def covey239(b):
    b.m = A = 'ennia'; B, C, Y_ = 'ennib', 'ennic', 'enniy'; b.small = .4; low = 36.8; q = (-1229.9, -635.2, -1210.9, -592.9); T = 62.4; f0 = 40.9; p = 3.13; s, w = b.side(*q, 's'), b.side(*q, 'w'); L = s.L; m = L / 2
    ys = [f0 + p * k + .85 for k in range(7)]; body(b, q, low, f0 + 2 * p, B); body(b, q, f0 + 2 * p, T, A, 'nwe'); v0 = m - 1.6
    s.face(0, v0, f0 + 2 * p, T, 0, A); s.face(v0 + 3.2, L, f0 + 2 * p, T, 0, A); b.lod and s.face(v0, v0 + 3.2, f0 + 2 * p, T, .0, 'dark')
    if not b.lod: s.quad([(v0, f0 + 2 * p, -1.4), (v0 + 3.2, f0 + 2 * p, -1.4), (v0 + 3.2, T, -1.4), (v0, T, -1.4)], None, A); [s.quad([(u, f0 + 2 * p, 0), (u, f0 + 2 * p, -1.4), (u, T, -1.4), (u, T, 0)], s.N(t, 0, 0), A) for u, t in ((v0, 1), (v0 + 3.2, -1))]
    for y in ys[2:]:
        if b.lod: continue
        s.box(v0, v0 + 3.2, y - 1.0, y - .82, -1.4, .35, C, always=True); s.face(v0 + .3, v0 + 2.9, y - .8, y + 1.45, -1.38, 'dark', G1(2.6, 2.25, 3, 1, WH, lit=.5), 1, 1); s.box(v0, v0 + 3.2, y + .15, y + .22, .28, .34, C); [s.box(v0 + .08 + .19 * k, v0 + .11 + .19 * k, y - .82, y + .15, .3, .33, C, bottom=False) for k in range(17)]
    wins(s, (2.7, L - 2.7), ys, 2.6, 1.65, 3, 1, wc='#83704f', sill='enniy'); wins(s, (6.35, L - 6.35), ys, .9, 1.65, 1, 2, wc='#83704f', sill='enniy'); wins(w, [2.8 + (w.L - 5.6) * k / 8 for k in range(9)], ys, 1.5, 1.65, 2, 1, wc='#83704f', sill='enniy')
    [w_.box(0, w_.L, y, y + .3, 0, .08, B if y > 50 else Y_, sides=False) for w_ in (s, w) for y in (f0 + 2 * p, f0 + 6 * p - .1)]
    door(s, m, 40.1, 2, 1., 2.4, .02, 'enbzfr'); s.box(m - 2.2, m + 2.2, 42.9, 43.3, 0, 1.5, 'ennir', always=True); s.quad([(m - 2.2, 43.3, 1.5), (m + 2.2, 43.3, 1.5), (m + 2.2, 44., 0), (m - 2.2, 44., 0)], None, 'ennir')
    slabq(b, (q[0] - 1., q[1] - 1., q[2] + 1., q[3] + 1.), T, T + .55, C, 'roofwhite'); b.extrude(rect(-1225., -626., -1216., -603.), T + .55, 66.3, A, 'roofwhite')
def covey_a(b):
    b.m = A = 'ennia'; B, C, Y_ = 'ennib', 'ennic', 'enniy'; b.small = .4; low = 37.; T = 57.4; f0 = 42.2; p = 3.2; x0, x1, z0, z1 = -1193.4, -1154.4, -640., -593.8
    P = [(x0, z0), (-1181., z0), (-1181., -607.), (-1164., -607.), (-1164., z0), (x1, z0), (x1, z1), (x0, z1)]; W = b.walls(P); [(F(w, B, low, f0 + 2.9), F(w, A, f0 + 2.9, T)) for w in W]; b.top(P, T, 'roofwhite')
    for a, c in ((x0, -1181.), (-1164., x1)): slabq(b, (a - .8, z0 - .8, c + .8, -607.), T, T + .5, C, 'roofwhite')
    slabq(b, (x0 - .8, -607., x1 + .8, z1 + .8), T, T + .5, C, 'roofwhite'); s = b.side(x0, z0, x1, z1, 's'); ys = [f0 + .85 + p * k for k in range(5)]
    wins(s, (7.9, 10.2, 28.8, 31.1), ys, 1.35, 1.6, 2, 1, wc='#83704f', sill=Y_)
    # three stacks of deep yellow balconies between square brown posts
    for a, c in ((1.2, 6.4), (12.4, 26.4), (32.6, 37.8)):
        s.face(a, c, f0 + 2.9, T, .01, 'dark', G1(c - a, T - f0 - 2.9, round((c - a) / 1.75), 5, tuple(lin('#83704f')), fw=.3, lit=.45), 1, 1); n = max(1, round((c - a) / 4.8)); us = [a + (c - a) * k / n for k in range(n + 1)]
        for u in us: s.box(u - .22, u + .22, low, T, 1.25, 1.65, C, bottom=False, top=False, always=True)
        for k in range(1, 5): y = f0 + p * k; s.box(a - .2, c + .2, y - .28, y, 0, 1.6, Y_, always=True); s.box(a, c, y, y + .95, 1.35, 1.45, Y_, bottom=False, sides=False, always=True); b.lod or [s.box(u, u + .06, y + .1, y + .85, 1.45, 1.47, C, bottom=False) for u in np.arange(a + .4, c - .3, .5)]
    w = b.side(x0, z0, x1, z1, 'w'); wins(w, [2.5 + 3.75 * k for k in range(12)], ys, 1.4, 1.6, 2, 1, wc='#83704f', sill=Y_); [door(s, u, 42.1, 2, .95, 2.4, .02, 'enbzfr') for u in (19.4,) if not b.lod]
# ---------------------------------------------------------------- 275 East, red brick offices with shingle slopes (way 566876610), 283 East (566877097), white "303" at 25 North B Street (566878731), 573 to 582 s. North and east sides: not seen, plain.
rc('nja', '#57372d', '#4a2d25', .3, .3); en('njs', '#4a4038', .95, 'slate', 1.2, grime=.3); rc('njb', '#472d29', '#3c2622', .3, .3); en('njw', '#a09f9a', .8, 'plaster', 3., grime=.25)
def offices275(b):
    b.m = B = 'ennja'; S = 'ennjs'; b.small = .4; low = 40.; g = 43.2; q = (-1123.4, -621.6, -1084.7, -598.3); x0, z0, x1, z1 = q; E = 50.4; T = 55.; s, w = b.side(*q, 's'), b.side(*q, 'w'); L = s.L; e = 6.2
    body(b, q, low, E, B, 'nw'); b.side(*q, 'e').face(0, z1 - z0, low, E, 0, B); s.face(0, e, low, E, 0, B); s.face(L - e, L, low, E, 0, B); s.face(e, L - e, low, E, -.9, B); b.lod or [s.quad([(u, low, -.9), (u, low, 0), (u, E, 0), (u, E, -.9)], s.N(t, 0, 0), B) for u, t in ((e, 1), (L - e, -1))]
    n = 5; a = (L - 2 * e) / n
    for k in range(n): u = e + a * k; glassy(s, u + .55, u + a - .55, g + .4, E - .5, 3, (.5,), KF, -.86); s.box(u - .3, u + .3, low, E, -.9, -.35, B, bottom=False, always=True)
    # shingle slope behind the eaves and a long strip of dormer lights
    b.quad([(x0 + e, E, z1 - .5), (x1 - e, E, z1 - .5), (x1 - e, T, z1 - 4.4), (x0 + e, T, z1 - 4.4)], None, S); b.quad([(x0, E, z0), (x0, E, z1 - .1), (x0 + 3.4, T, z1 - .1), (x0 + 3.4, T, z0)], (-1, .6, 0), S); b.top(rect(x0 + 3.4, z0, x1, z1 - 4.4), T, 'roofwhite'); b.side(*q, 'e').face(0, z1 - z0 - 4.4 + 4.4, E, T, 0, B); N_ = b.side(*q, 'n'); N_.face(0, L - 3.4, E, T, 0, B)
    s.box(e, L - e, E - .3, E, -.9, -.3, 'enbzfr', always=True); s.box(e + 1., L - e - 1., 51.9, 53.5, -2.9, -1.7, 'enbzfr', always=True, bottom=False); s.face(e + 1.1, L - e - 1.1, 52.05, 53.35, -1.68, 'dark', G1(L - 2 * e - 2.2, 1.3, 16, 1, DK, lit=.4), 1, 1)
    for t, a in ((0, 0), (1, L - e)):
        v = b.side(x0 + a, z1 - 6, x0 + a + e, z1, 's'); v.poly([(0, E), (e, E), (e, E + 1.1), (e - 1.75, T + .1), (1.75, T + .1), (0, E + 1.1)], 0, B); b.lod or (v.poly(ell(e / 2, 53., .5, .5, 14), .03, 'dark'), v.band([(e / 2 + .5 * math.cos(j * math.pi / 7), 53. + .5 * math.sin(j * math.pi / 7)) for j in range(14)], [(e / 2 + .68 * math.cos(j * math.pi / 7), 53. + .68 * math.sin(j * math.pi / 7)) for j in range(14)], .05, 'enbzfr', closed=True))
        for P in ([(0, E + 1.1), (1.75, T + .1)], [(1.75, T + .1), (e - 1.75, T + .1)], [(e - 1.75, T + .1), (e, E + 1.1)]): (u0, y0), (u1, y1) = P; v.quad([(u0, y0, .15), (u1, y1, .15), (u1, y1, -5.5), (u0, y0, -5.5)], v.N(y0 - y1, 2., 0), S)
        wins(v, (e / 2,), (44.3, 47.4), 2.6, 1.7, 2, 1, BK, wc='#57372d')
    if not b.lod:
        for z in (-617., -610., -603.5): X = b.wall((x0 + .9, z - 1.5), (x0 + .9, z + 1.5)); X = X if X.N()[0] < 0 else b.wall((x0 + .9, z + 1.5), (x0 + .9, z - 1.5)); X.poly([(0, 51.7)] + [(3., 51.7)] + [(1.5 + 1.5 * math.cos(math.pi * j / 8), 51.7 + 1.2 * math.sin(math.pi * j / 8)) for j in range(1, 8)], 0, 'dark')
    wins(w, (3., 8., 13., 18.), (44.6, 47.7), 2.2, 1.6, 2, 1, BK, wc='#57372d')
def house283(b):
    b.m = B = 'ennjb'; b.small = .4; low = 38.8; q = (-1076.2, -630.3, -1059.4, -594.9); T = 54.; body(b, q, low, T, B); b.top(rect(*q), T - .5, 'roofwhite'); s, w = b.side(*q, 's'), b.side(*q, 'w'); ys = (42.6, 45.6, 48.6, 51.4)
    wins(s, (2.3, 6.4, 10.4, 14.5), ys, 1.5, 1.7, 2, 1, wc='#4d2a25', sill='enwhfr'); wins(w, [3. + 4.2 * k for k in range(8)], ys, 1.3, 1.6, 2, 1, wc='#4d2a25', sill='enwhfr'); cope(b, rect(*q), T, 'ennjw')
def white303(b):
    b.m = W = 'ennjw'; b.small = .4; low = 41.; q = (-1057.4, -629.7, -1031.4, -599.1); T = 51.6; g = 43.4; body(b, q, low, T, W); b.top(rect(*q), T - .4, 'roofwhite'); cope(b, rect(*q), T, W)
    for d in 'sw' : w = b.side(*q, d); n = round((w.L - 2.) / 3.); a = (w.L - 2.) / n; [glassy(w, 1. + a * k + .22, 1. + a * (k + 1) - .22, g + .5, T - 1.5, 2, (.45,), KF, .02) for k in range(n)]; b.lod or [w.box(1. + a * k - .14, 1. + a * k + .14, g, T - 1.4, 0, .3, W, bottom=False) for k in range(n + 1)]
    w = b.side(*q, 's'); ftext(w, '303', w.L - 1.6, T - 1.05, .75, .03, 'enjpk', 'Arial', 'bold', .04)
# ---------------------------------------------------------------- South side from 200 to 430 East, film 560 to 600 s; it shows the north and west walls. East and south sides: plain unless said otherwise.
en('nka', '#24282b', .3); en('nkw', '#a3a19b', .8, 'plaster', 3., grime=.25); en('nkg', '#5b3f35', .55, 'stone', 2., block=1.2, course=.8, joint=.01); en('nkd', '#2a2b2c', .7); en('nkr', '#6a4439', .9, 'plaster', 3., grime=.3); en('nkm', '#86888a', .5, 'metal', 2.); en('nkz', '#54382d', .95, 'brick', 1.4, grime=.3); en('nkc', '#a49a80', .85)
def black200(b):
    b.m = D_ = 'ennka'; W, G_ = 'ennkw', 'ennkg'; b.small = .4; low = 30.; g = 35.9; q = (-1277.6, -552.7, -1257.9, -502.); r = (-1257.9, -552.7, -1216.2, -538.6); T, U = 44.7, 43.8
    body(b, q, low, T, D_); body(b, r, low, U, D_); b.top(rect(*q), T, 'roofwhite'); b.top(rect(*r), U, 'roofwhite'); n, w, m = b.side(*q, 'n'), b.side(*q, 'w'), b.side(*r, 'n')
    for X, a, c, t in ((n, 0, n.L, T), (w, 0, w.L, T), (m, 0, m.L, U)): X.face(a, c, 40.2, t - .35, .02, 'dark', G1(c - a, t - 40.55, max(1, round((c - a) / 1.25)), 2, DK, lit=.35), 1, 1)
    m.face(0, m.L, g + .3, 40., .02, 'dark', G1(m.L, 39.7 - g, round(m.L / 2.5), 1, DK, lit=.4), 1, 1); b.lod or [m.box(u - .09, u + .09, g, U, 0, .2, D_, bottom=False) for u in np.arange(0, m.L + .1, m.L / 14)]
    # white stone frame round the corner's foot storey, red-brown granite beside it
    for X, a, c, us, wd in ((n, 5.8, n.L, (8.4, 12.5, 16.7), 3.1), (w, 0, 12.6, (3.4, 9.2), 4.6)):
        X.box(a, c + (.25 if X is n else 0), low, 40.2, 0, .25, W, bottom=False, always=True); [X.face(u - wd / 2, u + wd / 2, g + .7, 39.5, .27, 'dark', G1(wd, 38.8 - g, 2, 2, DK, lit=.45), 1, 1) for u in us]
    n.box(0, 5.8, low, 40.2, 0, .12, G_, bottom=False, always=True); wins(n, (2.9,), (g + .9,), 2.2, 2.4, 2, 1, BK, o=.14)
def utahfirst(b):
    b.m = R_ = 'ennkr'; K, M = 'ennkd', 'ennkm'; b.small = .4; low = 30.; g = 35.3; q = (-1215.8, -552.8, -1190.6, -520.); T = 41.1; body(b, q, low, T - 1.5, R_); body(b, q, T - 1.5, T, K); b.top(rect(*q), T, 'roofwhite'); n, w = b.side(*q, 'n'), b.side(*q, 'w')
    n.box(-.3, n.L + .3, T - 1.5, T, 0, 1.6, K, always=True); ltr(n, 'UTAH FIRST', n.L * .5, T - 1.15, .75, 1.6, .08, 'enwhfr', None, 'Arial', 'bold'); [glassy(n, a, c, g + .3, T - 1.6, 4, (), KF, .02, lit=.5) for a, c in ((2., 9.5), (11.5, 23.))]; glassy(w, 1.5, 9., g + .3, T - 1.6, 3, (), KF, .02)
    # grey metal wall curving over at the back
    P = [(-1214., -535.), (-1214., -526.), (-1193., -526.), (-1193., -535.)]; X = b.side(-1214., -540., -1193., -526., 'w'); r = [(0, T)] + [(14. , T)] + [(14. * math.cos(t), T + 3. * math.sin(t)) for t in [math.pi / 2 * j / 7 for j in range(1, 8)]]
    if not b.lod: J = [(14. * math.cos(math.pi / 2 * j / 7), T + 3. * math.sin(math.pi / 2 * j / 7)) for j in range(8)]; X.poly([(0, T)] + J, 0, M); Y_ = b.side(-1214., -540., -1193., -526., 'e'); Y_.poly([(14. - u, v) for u, v in reversed(J)] + [(14., T)], 0, M); [X.quad([(a[0], a[1], 0), (c[0], c[1], 0), (c[0], c[1], -21.), (a[0], a[1], -21.)], X.N(1, 2, 0), M) for a, c in zip(J, J[1:])]; b.side(-1214., -540., -1193., -526., 'n').face(0, 21., T, T + 3., 0, M)
def slots242(b):
    b.m = K = 'ennkd'; Z = 'ennkz'; C = 'ennkc'; b.small = .3; low = 31.; g = 35.3; q = (-1174.5, -545., -1164.5, -532.); r = (-1174.5, -551.8, -1164.5, -545.); body(b, q, low, 43.2, K); b.top(rect(*q), 43.2, 'roofwhite'); body(b, r, low, 39.1, K); b.top(rect(*r), 39.1, 'roofwhite')
    t = (-1174.7, -551.9, -1170.6, -547.6); body(b, t, low, 42.9, Z); b.top(rect(*t), 42.9, 'roofwhite')
    if not b.lod:
        for d in 'nw':
            v = b.side(*t, d)
            for y in np.arange(37.2, 42.6, .75): n = 5; [v.poly(ccw3([(v.L * k / n, y + .3 * (k % 2)), (v.L * (k + 1) / n, y + .3 * ((k + 1) % 2)), (v.L * (k + 1) / n, y + .3 * ((k + 1) % 2) + .07), (v.L * k / n, y + .3 * (k % 2) + .07)]), .015, C) for k in range(n)]
    w = b.side(*q, 'w'); wins(w, [1.2 + 1.8 * k for k in range(7)], (36.2, 40.2), .45, 2.1, 1, 1, BK, wc='#2a2b2c'); n = b.side(*r, 'n'); glassy(n, .4, 5.7, g + .2, 38.2, 3, (), KF, .02, lit=.5); n.box(-.2, 6., 38.3, 38.7, 0, 1.3, K, always=True)
# Larkin Mortuary, 260 East (way 595951322): 571 to 577 s
rc('nla', '#6b5140', '#5f4636', .3, .3); en('nlb', '#96875f', .9, 'plaster', 3., grime=.3); en('nlr', '#443a30', .9, 'slate', 1.6, grime=.3); rc('nlc', '#5e382e', '#512f27', .3, .3); en('nld', '#1c1a19', .6); en('nlt', '#4a382b', .8)
def larkin(b):
    b.m = B = 'ennla'; P_, R_, C_, K, T_ = 'ennlb', 'ennlr', 'ennlc', 'ennld', 'ennlt'; b.small = .35; low = 32.5; g = 36.3; q = (-1132., -546.6, -1113.4, -525.2); E = 44.5; y1 = 40.2; n, w = b.side(*q, 'n'), b.side(*q, 'w')
    body(b, q, low, y1, B); body(b, q, y1, E, P_); hip_(b, q, E, 48.1, R_, None, 1.3, T_, .25); [X.box(0, X.L, y1 - .1, y1 + .15, 0, .08, T_, sides=False) for X in (n, w)]; wins(n, (3., 9.3, 15.6), (41.4,), 2.6, 1.9, 3, 1, BK, wc='#96875f'); wins(w, (3.4, 9., 17.5), (41.4,), 2., 1.9, 2, 1, BK, wc='#96875f'); wins(w, (3.4, 9., 17.5), (37.3,), 2., 1.9, 2, 1, BK, wc='#6b5140'); wins(n, (4.,), (37.3,), 3., 1.9, 3, 1, BK, wc='#6b5140')
    v = b.side(-1126., -546., -1119.5, -542., 'n'); v.face(0, v.L, E + .2, 46.5, .0, T_); v.face(.3, v.L - .3, E + .75, 46.2, .02, 'dark', G1(5.9, 1.45, 4, 1, BK, lit=.3), 1, 1); hipr(b, (-1126.8, -547., -1118.7, -540.), 46.5, (-1124., -543.4, -1121.5, -542.), 47.7, R_, T_, .2)
    for z in (-541.5, -533.): b.box(-1132.4, low, z, 1.2, 47. - low, 2.1, C_); b.box(-1132.3, 47., z, .95, 2.6, 1.6, C_); b.lod or b.box(-1132.3, 49.6, z, 1.15, .22, 1.8, T_)
    # porch on brick piers with the name on its dark edge
    p = (-1135.6, -550.6, -1121., -546.6); [b.box(x, low, -550., 1.1, 39.2 - low, 1.1, B) for x in (-1134.9, -1130.2, -1126.2, -1121.6)]; slabq(b, p, 39.2, 40.1, K, R_); v = b.side(*p, 'n'); ftext(v, 'LARKIN MORTUARY', v.L / 2, 39.45, .42, .03, 'ennlb', 'Times New Roman', 'bold', .05); v = b.side(*p, 'w'); ftext(v, 'LARKIN MORTUARY', v.L / 2, 39.5, .26, .03, 'ennlb', 'Times New Roman', 'bold', .05); door(n, 9.8, g + .1, 2, 1., 2.3, .02, 'enbzfr')
    c = (-1113.4, -549.6, -1086.3, -517.); body(b, c, low, 40.9, B); b.top(rect(*c), 40.6, 'roofwhite'); cope(b, rect(*c), 40.9, T_); s = (-1132., -525.2, -1113.4, -517.); body(b, s, low, 40.5, B, 'wsn'); b.top(rect(*s), 40.5, 'roofwhite')
# ---------------------------------------------------------------- 312 East (595951784), Lotus 338 East (595951390), The Source 348 East (595951734), 370 East (595951164), 420 East (595951847), 430 East (595951301): film 580 to 600 s
en('nma', '#8d9092', .55, 'metal', 2.); rc('nmb', '#6d5341', '#604838', .3, .3); en('nmw', '#a9a9a6', .8, 'plaster', 3., grime=.2); en('nmr', '#4a2f28', .85, 'plaster', 3., grime=.2); en('nmt', '#1d8f95', .6); en('nmp', '#7b7269', .9, 'concrete', 3., grime=.3); en('nmc', '#7d786d', .9, 'concrete', 3., grime=.35); rc('nmd', '#4c2d27', '#412621', .3, .3); en('nmg', '#8ea394', .8)
def strips(w, a, c, ys, h, o=.02, px=None, lit=.4): [w.face(a, c, y, y + h, o, 'dark', G1(c - a, h, px or max(1, round((c - a) / 1.5)), 1, DK, lit=lit), 1, 1) for y in ys]
def bands312(b):
    b.m = M = 'ennma'; B = 'ennmb'; W = 'enwhfr'; b.small = .4; low = 35.; g = 38.6; q = (-1008.7, -547., -984.6, -530.6); T = 46.5; body(b, q, low, T, M); b.top(rect(*q), T - .3, 'roofwhite'); n, w = b.side(*q, 'n'), b.side(*q, 'w'); strips(n, .4, n.L - 5., (39.7, 43.4), 1.7); w.box(6.2, w.L, low, T, 0, .05, B, always=True); strips(w, 4.4, 10.5, (39.7, 43.4), 1.7, .07)
    # glass corner with white bars, full height
    for X, a, c in ((n, n.L - 4.6, n.L), (w, 0, 4.)): X.face(a, c, g + .2, T - .5, .03, 'dark', G1(c - a, T - .7 - g, 3, 5, WH, fw=.09, lit=.5), 1, 1)
    [X.box(0, X.L, y, y + .18, 0, .1, W, sides=False) for X in (n, w) for y in (42.2, T - .25)]
def lotus(b):
    b.m = W = 'ennmw'; R_, K, T_ = 'ennmr', 'enjpk', 'ennmt'; b.small = .4; low = 35.5; g = 39.4; q = (-956.1, -545.6, -934.7, -460.2); T = 55.4; body(b, q, low, T, W); slabq(b, (q[0] - .7, q[1] - 1.2, q[2] + .7, q[3] + .3), T, T + .35, 'enwhfr', 'roofwhite'); n, w = b.side(*q, 'n'), b.side(*q, 'w'); ys = [g + 3.2 * k + .8 for k in range(5)]
    for a in (0., 21.4, 42.8, 64.): w.box(a + 6., a + 13., g, T, 0, .12, R_, bottom=False, always=True)
    wins(w, [3. + 6.15 * k for k in range(14)], ys, 2., 1.8, 2, 1, BK, wc='#a9a9a6', o=.14); n.box(7.5, 13.6, low, T, 0, .1, R_, bottom=False, always=True); wins(n, (3.6, 10.5, 17.7), ys, 3., 2.2, 2, 1, BK, wc='#a9a9a6', o=.12)
    if not b.lod:
        for y in ys[1:]:
            for a, c in ((.6, 6.6), (14.6, 20.6)):
                n.box(a, c, y - .95, y - .78, 0, 1.5, K); [n.box(u, u + .03, y - .78, y + .25, 1.42, 1.45, K, bottom=False) for u in np.arange(a, c, .28)]; n.box(a, c, y + .25, y + .31, 1.4, 1.47, K)
        [n.box(u, u + .14, g - .5, T, 1.36, 1.5, K, bottom=False) for u in (.6, 6.46, 14.6, 20.46)]
    n.box(6.9, 7.4, 41.5, 48.5, 0, 1.3, T_, always=True)
def source(b):
    b.m = P_ = 'ennmp'; W = 'ennmw'; b.small = .35; low = 35.8; g = 39.4; q = (-924.6, -543., -891.7, -519.8); T = 51.9; body(b, q, low, T, P_); b.top(rect(*q), T, 'roofwhite'); b.extrude(rect(-918., -537., -898., -524.), T, 54.4, P_, 'roofwhite'); n = b.side(*q, 'n'); L = n.L; m = 8; a = L / m; p = (T - .6 - g) / 3
    n.face(0, L, g + .1, T - .3, .02, 'dark', G1(L, T - .4 - g, 16, 3, DK, lit=.5), 1, 1)
    for k in range(m + 1): n.box(max(0, a * k - .13), min(L, a * k + .13), low, T, 0, 1.35, W, bottom=False, always=True)
    n.box(0, L, T - .25, T + .1, 0, 1.45, W, always=True)
    for f in range(3):
        y = g + p * f
        f and n.box(0, L, y - .15, y + .1, 0, 1.2, W, always=True)
        for k in range(m):
            u0, u1 = a * k + .13, a * (k + 1) - .13; c = (u0 + u1) / 2; h = (u1 - u0) / 2; t = y + p - .15
            if b.lod: n.face(u0, u1, t - .5, t, 1.3, W); continue
            J = [(c + h * math.cos(x), t - .95 + .8 * math.sin(x)) for x in [math.pi * j / 8 for j in range(9)]]; n.poly([(u1, t)] + [(u0, t)] + list(reversed(J)), 1.3, W); f and (n.box(u0, u1, y + 1.05, y + 1.1, 1.1, 1.15, 'enjpk'), [n.box(u, u + .025, y + .1, y + 1.05, 1.11, 1.14, 'enjpk', bottom=False) for u in np.arange(u0 + .2, u1, .3)])
    for d in 'ew': X = b.side(*q, d); [X.box(u, u + .3, low, T, 0, .06, W, bottom=False) for u in (0, X.L - .3)]
def block370(b):
    b.m = B = 'ennmb'; W = 'enwhfr'; b.small = .35; low = 36.; g = 41.; q = (-875.9, -545.7, -861.8, -518.8); r = (-861.8, -533.5, -839.7, -518.8); T = 61.7; body(b, q, low, T, B); body(b, r, low, T, B); [b.top(rect(*x), T - .3, 'roofwhite') for x in (q, r)]; w, n = b.side(*q, 'w'), b.side(*q, 'n')
    for u in (4., 12.5, 21.): w.box(u - 1.9, u + 1.9, 57.6, 60.6, 0, .9, 'ennkd', always=True); w.face(u - 1.75, u + 1.75, 57.75, 60.45, .92, 'dark', G1(3.5, 2.7, 2, 1, DK, lit=.4), 1, 1)
    [strips(w, u - 1.4, u + 1.4, [43. + 3.2 * k for k in range(5)], .55, .02, 2) for u in (4., 9.5, 15., 21.)]; wins(n, (3., 7.1, 11.2), [42.4 + 3.2 * k for k in range(5)], 1.7, 1.7, 2, 1, BK, wc='#6d5341')
    # white bird of bent plates high on the street wall
    if not b.lod: c = 7.4; y = 58.9; [slab_(n, ccw3(P), .1, .1, W) for P in ([(c - .25, y - .3), (c + .3, y - .2), (c + 2.5, y + 1.6), (c + 1., y + .7)], [(c + .25, y - .3), (c - .3, y - .2), (c - 2.3, y + 1.3), (c - 1., y + .5)], [(c - .3, y - .3), (c + .3, y - .3), (c + .1, y - 1.3), (c - .5, y - 1.2)])]
def terraces420(b):
    b.m = C = 'ennmc'; b.small = .4; low = 34.5; g = 43.4; x0, z0, x1, z1 = -787.6, -547., -731.8, -475.; T = 61.3; q = (x0, z0, x1, z1); core = (x0 + 5.2, z0 + 5.2, x1, z1); e = b.side(*q, 'e'); s = b.side(*q, 's'); e.face(0, e.L - 5.2, low, T, 0, C); s.face(5.2, s.L, low, T, 0, C); s.face(0, 5.2, low, T, -.0, C); b.top(rect(*q), T, 'roofwhite'); b.extrude(rect(-775., -530., -748., -500.), T, 64.9, C, 'roofwhite')
    fl = [g + .2 + 4.4 * k for k in range(5)]
    for d in 'nw':
        v = b.side(*core, d); v.face(0, v.L, low, T, 0, C); [v.face(.3, v.L - .3, y + .8, y + 3.2, .02, 'dark', G1(v.L - .6, 2.4, round(v.L / 1.6), 1, DK, lit=.4), 1, 1) for y in fl[:4]]
        o = b.side(*q, d)
        for y in fl[1:4]: o.box(0, o.L, y - .5, y + .55, -.35, 0, C, always=True); d == 'n' and b.top(rect(*q), y, C); (b.lod or d == 'w') or b.top([(x0, z0), (x1, z0), (x1, z0 + 5.2), (x0 + 5.2, z0 + 5.2), (x0 + 5.2, z1), (x0, z1)], y - .5, C, down=True)
        o.box(-.6, o.L + .6, T - .7, T, -.4, .6, C, always=True); o.box(0, o.L, T - 3.6, T - 2.6, -.35, 0, C, always=True); o.face(0, o.L, T - 2.6, T - .7, -.2, 'dark', G1(o.L, 1.9, round(o.L / 1.8), 1, DK, lit=.4), 1, 1)
        n = round(o.L / 9.); [o.box(u - .35, u + .35, low, T - 3.5, -.75, -.05, C, bottom=False, always=True) for u in [max(.4, min(o.L - .4, o.L * k / n)) for k in range(n + 1)]]
    o = b.side(*q, 'n'); o.box(8., 13.5, low, T + 1., -5.4, .5, C, bottom=False, always=True); w = b.side(*q, 'w'); w.face(0, w.L, low, g + .1, 0, C); o.face(0, o.L, low, g + .1, 0, C); stairs(o, 30., 44., g - 1., g + .1, 0, 2.4, C)
def brick430(b):
    b.m = B = 'ennmd'; W, G_ = 'ennmw', 'ennmg'; b.small = .3; low = 40.; g = 43.9; q = (-728.4, -552., -714.6, -502.4); T = 49.6; body(b, q, low, T, B, 'wse'); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L; b.top(rect(*q), 48.6, 'roofwhite')
    n.poly([(0, low), (L, low), (L, T + .3), (L - 2.4, T + .3), (L - 2.4, T + .8), (2.4, T + .8), (2.4, T + .3), (0, T + .3)], 0, B)
    wins(n, (3.4,), (46.6,), 4., 1.7, 4, 2, sill=W); wins(n, (7.6, 9.7, 11.8), (46.6,), 1.1, 1.7, 1, 2, sill=W, head=W); glassy(n, .8, 6., g + .4, 45.5, 3, (), WF_, .02, lit=.6); glassy(n, 7.8, 13., g + .4, 45.5, 3, (), WF_, .02, lit=.6); n.box(0, L, 45.65, 46.1, 0, .35, G_, always=True)
    if not b.lod: door(n, 6.9, g + .05, 1, .95, 2.2, .02, 'enwhfr'); [n.box(u, u + .5, g, 45.65, 0, .12, G_, bottom=False) for u in (.1, L - .6)]
    [b.box(x, low, z, .8, 51. - low, .8, B) for x, z in ((-728., -551.6), (-715., -551.6))]; b.lod or [b.box(x, 51., z, 1., .18, 1., W) for x, z in ((-728., -551.6), (-715., -551.6))]
    wins(w, (12., 24., 38.), (46.6,), 1., 1.6, 1, 2, wc='#4c2d27', sill=W)
# ---------------------------------------------------------------- 435 East (566879527), Einstein Bros. and Domino's 481 East (238367919), Hardison 466 East (679622814), 550 East (595951258), 576 East (595951837), 610 East (595951892): film 594 to 640 s. Rear faces: not seen, plain.
en('npa', '#7f6852', .9, 'concrete', 3., grime=.3); en('npg', '#33513f', .5, 'metal', 2.); en('npw', '#a5a29b', .85, 'plaster', 3., grime=.25); en('npt', '#7d6b5a', .9, 'plaster', 3., grime=.3); en('npk', '#1d1c1c', .6); en('npr', '#a02431', .5); en('npb', '#1f4f86', .5); en('npc', '#aaa28c', .85, 'plaster', 3., grime=.2); rc('npd', '#4b2f28', '#402721', .3, .3); en('npx', '#26262a', .8, 'plaster', 3.); en('nps', '#6d6964', .9, 'stone', 1.6, course=.5, block=1.); en('npe', '#85796a', .9, 'concrete', 3., grime=.35); en('npz', '#5c4c43', .95, 'brick', 1.4, grime=.3); rc('npo', '#6e4030', '#5f3628', .3, .3)
def green435(b):
    b.m = A = 'ennpa'; G_ = 'ennpg'; b.small = .4; low = 44.; g = 46.4; q = (-724.2, -634., -712.2, -597.8); T = 58.6; f1 = 49.7; s, w = b.side(*q, 's'), b.side(*q, 'w'); body(b, (q[0] + 1.6, q[1], q[2], q[3] - 1.8), low, f1, A); body(b, q, f1, T, A); b.lod or b.top(rect(*q), f1, A, down=True)
    n = 6
    for k in range(n + 1): b.box(q[0] + .45, low, q[1] + .45 + (q[3] - q[1] - .9) * k / n, .8, f1 - low, .8, A)
    for x in (-720., -716.2, -712.7): b.box(x, low, q[3] - .45, .8, f1 - low, .8, A)
    [(X.box(0, X.L, y - .3, y + .5, 0, .35, A, always=True)) for X in (s, w) for y in (f1, 53.)]
    for X, c in ((s, (3.2, 8.8)), (w, [3.6 + 5.8 * k for k in range(6)])): [X.face(u - 1.7, u + 1.7, y, y + h, .02, 'dark', G1(3.4, h, 4, 1, DK, lit=.4), 1, 1) for u in c for y, h in ((51.1, 1.4), (54.9, 1.7))]
    # sloping standing-seam edge round the roof, glass dark in the open ground floor
    P = rect(*q); b.frustum(grow(P, .55), T - .9, grow(P, -1.), T + .8, G_, 'roofwhite'); b.lod or b.top(grow(P, .55), T - .9, A, down=True); X = b.side(q[0] + 1.6, q[1], q[2], q[3] - 1.8, 's'); glassy(X, .5, 9.6, g + .2, f1 - .5, 4, (), KF, .02, lit=.5)
    b.lod or [b.quad([(q[0] + 1.4, T + 1.05, z), (q[2] - 1.4, T + 1.05, z), (q[2] - 1.4, T + 1.55, z + 1.6), (q[0] + 1.4, T + 1.55, z + 1.6)], (0, 1, -.3), 'ennpx') for z in np.arange(q[1] + 1.5, q[3] - 2.5, 2.4)]
    r = (-731., -621., q[0], -610.8); body(b, r, low, 51.2, A, 'nws'); P = rect(*r); b.frustum(grow(P, .4), 51., grow(P, -1.8), 53., G_, G_)
def einstein(b):
    b.m = W = 'ennpw'; T_, K = 'ennpt', 'ennpk'; b.small = .3; low = 45.; g = 47.2; x0, z0, x1, z1 = q = (-619.9, -620.5, -593.2, -595.1); T, U = 52.7, 53.9; b.top(rect(*q), 52.4, 'roofwhite'); s = b.side(*q, 's'); L = s.L; a, c = 10.6, 16.4
    body(b, q, low, T, T_, 'ne'); b.side(*q, 'w').face(0, 25.4, low, T, 0, W); s.face(0, a, low, T, 0, W); s.face(a, c, low, T, 0, W); body(b, (x0 + c, -603., x1, z1), low, U, T_); b.top(rect(x0 + c, -603., x1, z1), U, 'roofwhite')
    s.box(0, a, 51., 52., 0, .12, K, always=True); ftext(s, 'EINSTEIN BROS. BAGELS', a / 2, 51.28, .46, .14, 'enwhfr', 'Arial', 'bold', .05); glassy(s, .8, a - .8, g + .5, 50.3, 5, (), KF, .02, lit=.6); s.quad([(.6, 50.95, .1), (a - .6, 50.95, .1), (a - .6, 50.3, 1.2), (.6, 50.3, 1.2)], None, K); w = b.side(*q, 'w'); w.box(16., w.L, 51., 52., 0, .12, K, always=True); glassy(w, 17., w.L - .8, g + .5, 50.3, 4, (), KF, .02, lit=.6)
    glassy(s, a + .3, c - .3, g + .1, 51.7, 3, (.7,), WF_, .02, lit=.6); n = 3; e = L - c; [glassy(s, c + e * k / n + .55, c + e * (k + 1) / n - .55, g + .6, 51.2, 2, (.75,), WF_, .02, lit=.6) for k in range(n)]; ltr(s, "Domino's", c + e / 2 + .5, 52.1, .85, 0, .1, 'ennpb', None, 'Arial', 'bold', fit=3.6); slab_(s, ccw3([(c + e / 2 - 2.6, 52.1), (c + e / 2 - 1.75, 52.1), (c + e / 2 - 1.75, 52.95), (c + e / 2 - 2.6, 52.95)]), 0, .1, 'ennpr')
def hardison(b):
    b.m = C = 'ennpc'; B, K, S, Z = 'ennpd', 'ennpx', 'ennps', 'ennpz'; b.small = .4; low = 41.; g = 44.3; T = 66.4; f1 = 48.; p = 3.55; A, M, E = (-655., -551.6, -632., -503.8), (-632., -543.6, -611.8, -504.), (-611.8, -551.6, -593.2, -503.8); ys = [f1 + .9 + p * k for k in range(5)]
    for q, d in ((A, 'nesw'), (M, 'ns'), (E, 'nesw')): body(b, q, low, f1, S, d); body(b, q, f1, T, C, d); slabq(b, (q[0] - (.7 if q is A else 0), q[1] - .8, q[2] + (.7 if q is E else 0), q[3] + .5), T, T + .35, C, 'roofwhite')
    def field(w, a, c, m): w.face(a, c, f1, T, .1, m) if b.lod else w.box(a, c, f1, T, 0, .1, m, bottom=False, always=True)
    def balc(w, a, c, d=1.5):
        for y in ys: w.face(a, c, y - .95, y - .6, d, C) if b.lod else w.box(a, c, y - .95, y - .7, 0, d, C, always=True); b.lod or (w.box(a, c, y + .22, y + .3, d - .1, d - .04, 'enjpk'), [w.box(u, u + .025, y - .7, y + .22, d - .08, d - .055, 'enjpk', bottom=False) for u in np.arange(a + .05, c, .3)])
    n, w = b.side(*A, 'n'), b.side(*A, 'w'); L = n.L
    field(n, L - 4.6, L, Z); field(n, 5., 12.6, K); field(n, 0, 2.6, C); field(w, 0, 6., Z); field(w, 16., 24., B); field(w, 34., 42., Z); balc(n, L - 4.4, L + 1.); balc(n, 13.4, 17.6); balc(n, 5.4, 8.2)
    wins(n, (L - 2.2, 15.5, 6.8), ys, 2.4, 2.1, 2, 1, BK, wc='#aaa28c', o=.13); wins(n, (10.8,), ys, 1.8, 1.7, 2, 1, BK, wc='#26262a', o=.13); wins(w, (3., 9., 13., 20., 27., 31., 38., 45.), ys, 2., 1.8, 2, 1, BK, wc='#aaa28c', o=.13); glassy(n, 1., L - 1., g + .6, f1 - .5, 9, (), KF, .02, lit=.5)
    n = b.side(*M, 'n'); field(n, 6., 14., B); wins(n, (3., 8., 12., 17.), ys, 2., 1.8, 2, 1, BK, wc='#aaa28c', o=.13); glassy(n, 1., n.L - 1., g + .6, f1 - .5, 8, (), KF, .02, lit=.5)
    n, e = b.side(*E, 'n'), b.side(*E, 'e'); L = n.L; field(n, L - 6., L, B); field(n, 0, 3., B); strips(n, L - 4.6, L - 3.2, ys, 1.9, .13, 1); wins(n, (5., 7.4, 9.8), ys, .95, .95, 1, 1, BK, wc='#aaa28c'); glassy(n, 1., L - 1., g + .8, f1 - .5, 7, (), KF, .02, lit=.5)
    n.box(11.5, 12.9, 50., 65., .0, .2, 'ennpb', always=True)
    if not b.lod:
        for i, ch in enumerate('HARDISON'): ftext(n, ch, 12.2, 63.6 - 1.05 * i, .75, .22, 'enwhfr', 'Arial', 'bold', .06)
        ftext(n, 'NOW', 12.2, 53.6, .45, .22, 'enwhfr', 'Arial', 'bold', .06); ftext(n, 'LEASING', 12.2, 52.9, .27, .22, 'enwhfr', 'Arial', 'bold', .05)
def terraces550(b):
    b.m = C = 'ennpe'; b.small = .5; low = 42.
    R = [(-499.5, -533., -491., -512.5, 66.2, 'nsw'), (-491., -532.5, -473., -508., 66.6, 'nsew'), (-473., -528., -462., -508., 63.6, 'nse'), (-462., -519., -456., -508., 60.1, 'ns'), (-456., -527., -408., -508., 59.8, 'nsew'), (-408., -541., -400., -508., 56.5, 'nsew'), (-400., -542., -392., -510., 53.4, 'nse'), (-392., -542.2, -384.6, -512., 50.3, 'nse'), (-476., -508., -408., -498.4, 53.4, 'esw'), (-500., -542.2, -491., -533., 55., 'nsew')]
    for x0, z0, x1, z1, T, D in R:
        b.top(rect(x0, z0, x1, z1), T - .7, 'roofwhite')
        for d in D:
            w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, low, T, 0, C); y = T - 2.6
            while y > 47.6: w.face(.25, w.L - .25, y, y + 1.55, .02, 'dark', G1(w.L - .5, 1.55, max(1, round(w.L / 1.7)), 1, DK, lit=.4), 1, 1); b.lod or w.box(0, w.L, y + 1.55, y + 1.8, 0, .3, C); y -= 3.35
    b.extrude(rect(-479., -518., -468., -511.), 66.6, 70.3, C, 'roofwhite'); b.extrude(rect(-447., -518.5, -438., -511.), 59.8, 63.8, C, 'roofwhite')
def villa576(b):
    b.m = B = 'ennpo'; R_, T_, H = 'ennlr', 'ennpc', 'ennpd'; b.small = .3; low = 44.; g = 46.6; q = (-374.4, -541., -361.5, -531.3); E = 54.6; body(b, q, low, E, B); hip_(b, q, E, 58.9, R_, None, .7, T_, .22); n, w = b.side(*q, 'n'), b.side(*q, 'w'); ys = (g + 1.5, 51.6)
    wins(n, (2.2, 5.4), ys, 1.1, 2., 1, 2, wc='#6e4030', head=H, sill=H); wins(w, (2.4, 6.4), ys, 1.1, 2., 1, 2, wc='#6e4030', head=H, sill=H); c = (-371.2, -541.); r = 2.1; b.lathe(*c, [(r, low), (r, E)], B, 14)
    for A in (-155, -115, -65, -25): dx, dz = math.cos(math.radians(A)), math.sin(math.radians(A)); X = b.radial(c[0] + dx * (r + .06), c[1] + dz * (r + .06), dx, dz, .45); [(X.face(0, .9, y, y + 2., .02, 'dark', G1(.9, 2., 1, 2, WH, lit=.4, blinds=.4), 1, 1), b.lod or X.box(-.06, .96, y + 2., y + 2.2, -.06, .08, H)) for y in ys]
    dorm(b, 'n', -365.6, -540.8, 2.2, E + .2, 1.4, 2.4, T_, T_, R_, 'gable', .8, .2) ; chim(b, -373., -535., .8, .8, E, 59.8, B); chim(b, -362.9, -535.6, .8, .8, E, 59.8, B)
    if not b.lod: slabq(b, (-367.6, -543.2, -362.2, -541.), 49.9, 50.25, T_); [b.box(x, low, -542.9, .28, 49.9 - low, .28, T_) for x in (-367.3, -365., -362.5)]; door(n, 4., g + .4, 1, 1., 2.2, .02, 'enwhfr')
en('nqa', '#a08f68', .9, 'plaster', 3., grime=.3); en('nqr', '#4b362c', .85, 'slate', 1.1, grime=.3); en('nqt', '#aea384', .8, 'plaster', 3., grime=.3)
def villa610(b):
    b.m = A = 'ennqa'; R_, T_ = 'ennqr', 'ennqt'; b.small = .35; low = 46.5; g = 49.5; q = (-293.4, -537., -272., -517.); E = 58.4; body(b, q, low, E, A); hip_(b, q, E, 62.1, R_, None, 1.4, T_, .3); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L; us = (2.6, 6.6, 10.7, 14.8, 18.8)
    wins(n, us, (54.4,), 1.2, 2., 1, 2, wc='#a08f68', sill=T_); wins(w, (3.4, 7.8, 12.2, 16.6), (54.4,), 1.2, 2., 1, 2, wc='#a08f68', sill=T_)
    for u in us:
        if b.lod: n.face(u - .8, u + .8, g + .9, g + 3.6, .02, 'dark'); continue
        a, y = .85, g + 2.75; n.poly([(u - a, g + .8), (u + a, g + .8)] + [(u + a * math.cos(math.pi * j / 8), y + a * math.sin(math.pi * j / 8)) for j in range(9)], .02, 'dark'); n.band([(u + a * math.cos(math.pi * j / 8), y + a * math.sin(math.pi * j / 8)) for j in range(9)], [(u + (a + .22) * math.cos(math.pi * j / 8), y + (a + .22) * math.sin(math.pi * j / 8)) for j in range(9)], .06, T_); n.box(u - .03, u + .03, g + .8, y + a, .02, .06, 'enwhfr', bottom=False)
    [X.box(0, X.L, y, y + h, 0, o, T_, sides=False) for X in (n, w) for y, h, o in ((53.6, .3, .12), (57.4, .9, .06))]
    p = (-304.8, -527., -293.4, -509.); slabq(b, p, 54., 54.7, T_, 'roofwhite'); [b.box(x, low, z, .7, 54. - low, .7, A) for x, z in ((-304.4, -526.6), (-304.4, -520.8), (-304.4, -515.), (-304.4, -509.4), (-299., -526.6))]; r = (-293.4, -517., -270., -509.); body(b, r, low, 54.7, A, 'esw'); b.top(rect(*r), 54.7, 'roofwhite')
# ---------------------------------------------------------------- 551 to 559 East (566877537, 566876681, 566878318), 617 East (566876503), 633 and 645 East (566879943, 129141050), 699 East (565197081), 701 East (565194624), 709 East (565194653), 731 East (565195439): film 622 to 657 s. Rear faces: not seen, plain.
en('nra', '#a8a8a4', .85, 'wood', 1.3, grime=.25); en('nrb', '#84868a', .85, 'wood', 1.3, grime=.25); en('nrr', '#46443f', .9, 'slate', 1.5, grime=.3); rc('nrd', '#5f352b', '#512c23', .3, .3); en('nrs', '#a7a499', .8, 'plaster', 3., grime=.3); rc('nre', '#694536', '#5c3a2c', .3, .3); en('nrt', '#7a4632', .85, 'slate', 1.1, grime=.25); en('nrh', '#a2957c', .85, 'plaster', 3.); en('nrk', '#1f1f20', .6); en('nrw', '#8a6330', .7, 'wood', 1.6)
def houses551(b):
    b.m = W = 'ennra'; P_, R_, D_, S = 'ennrb', 'ennrr', 'ennrd', 'ennrs'; b.small = .3; low = 46.6; g = 49.1; t = 'enwhfr'
    q = (-449.4, -623., -439.5, -607.8); E = 55.; body(b, q, low, g + 1., D_); body(b, q, g + 1., E, W); hip_(b, q, E, 58.4, R_, None, .5, t, .2); s = b.side(*q, 's'); wins(s, (7.6,), (52.8,), 1.6, 1.6, 2, 1, wc='#a8a8a4'); wins(s, (5.4, 8.4), (g + 1.4,), 1.2, 1.7, 1, 2, wc='#a8a8a4'); wins(b.side(*q, 'w'), (4., 9.), (g + 1.4, 52.8), 1., 1.6, 1, 2, wc='#a8a8a4')
    cx, cz, r = -447.2, -608., 1.9; P = circle(cx, cz, r, 8, math.pi / 8)
    for X in b.walls(P): X.face(0, X.L, low, g + 1., 0, D_); X.face(0, X.L, g + 1., E + .6, 0, W); X.N()[2] > -.3 and [X.face(.25, X.L - .25, y, y + 1.6, .02, 'dark', G1(X.L - .5, 1.6, 1, 2, WH, lit=.4), 1, 1) for y in (g + 1.4, 52.9)]
    b.frustum(circle(cx, cz, r + .4, 8, math.pi / 8), E + .6, [(cx, cz)], E + 4.4, R_); b.lod or b.top(circle(cx, cz, r + .4, 8, math.pi / 8), E + .6, t, down=True)
    p = (-445.2, -607.8, -439.5, -605.4); body(b, p, low, g + .8, D_, 'esw'); b.top(rect(*p), g + .8, S); [b.box(x, g + .8, -605.65, .2, 2.4, .2, t) for x in (-444.9, -442.4, -439.8)]; slabq(b, (-445.4, -607.8, -439.2, -605.2), g + 3.2, g + 3.5, t, R_)
    q = (-433.4, -616.7, -423.6, -605.8); E = 55.; body(b, q, low, E, P_, 'nwe'); s = b.side(*q, 's'); gend(s, low, E, 59.1, P_, []); roof_(b, q[0], q[1], q[2], q[3] + .3, E, 59.15, 'z', (q[0] + q[2]) / 2, R_, .3); wins(s, (2.8, 7.), (52.6,), 1.2, 1.7, 1, 2, wc='#84868a'); wins(s, (4.9,), (56.1,), .9, 1.1, 1, 1, wc='#84868a'); wins(s, (7.2,), (g + 1.3,), 1.8, 1.6, 2, 1, wc='#84868a'); wins(b.side(*q, 'w'), (3., 7.4), (g + 1.3, 52.6), 1., 1.6, 1, 2, wc='#84868a')
    slabq(b, (-433.6, -605.8, -423.4, -603.7), g + 2.9, g + 3.2, t, R_); [b.box(x, low, -603.95, .2, g + 2.9 - low, .2, t) for x in (-433.3, -430., -426.8, -423.7)]; b.lod or door(s, 3., g + .3, 1, .95, 2.1, .02, 'enbzfr')
    q = (-420.5, -622.2, -409.3, -604.6); T = 56.6; body(b, q, low, T, S); b.top(rect(*q), T - .3, 'roofwhite'); s = b.side(*q, 's'); s.box(-.15, s.L + .15, T - .4, T, 0, .25, S, always=True); wins(s, (2.4, 5.6, 8.8), (53.3,), 1.2, 1.7, 1, 2, wc='#a7a499', sill=S)
    for u in (6.2, 9.4): s.box(u - 1.25, u + 1.25, g + .1, 52.4, 0, .2, S, bottom=False) if b.lod else [s.box(v - .22, v + .22, low, 52.3, 0, .45, S, bottom=False) for v in (u - 1.2, u + 1.2)]; s.face(u - .95, u + .95, g + .1, 52., .22 if b.lod else .02, 'dark')
    s.box(4.6, 11., 52.3, 52.7, 0, .55, S); a, u, y = 1.2, 2.4, g + 1.7; s.poly([(u - a, g + .8), (u + a, g + .8)] + [(u + a * math.cos(math.pi * j / 8), y + a * math.sin(math.pi * j / 8)) for j in range(9)], .02, 'dark')
def house617(b):
    b.m = B = 'ennre'; H, R_, T_ = 'ennrh', 'ennrt', 'ennlt'; b.small = .3; low = 48.6; g = 51.2; q = (-299.8, -617.6, -285., -604.8); x0, z0, x1, z1 = q; E = 56.; body(b, q, low, E, B); s, w = b.side(*q, 's'), b.side(*q, 'w'); ax = -292.4; K = 60.9
    roof_(b, -297.6, z0, -287.2, z1, E, K, 'z', ax, R_, .35); s.poly([(-297.6 - x0, E), (-287.2 - x0, E), (ax - x0, K)], .01, H); b.side(*q, 'n').poly([(x1 + 287.2, E), (x1 + 297.6, E), (x1 - ax, K)], .01, H); roof_(b, x0, -617.6, x1, -608.6, E, K - .1, 'x', -613.1, R_, .35); w.poly([(0, E), (9., E), (4.5, K - .1)], .01, H); b.side(*q, 'e').poly([(q[3] + 608.6, E), (q[3] + 617.6, E), (q[3] + 613.1, K - .1)], .01, H); hipr(b, (x0 - .3, -608.8, x1 + .3, z1 + .3), E, (-296., -608.8, -289., -608.7), 58.6, R_, T_, .2)
    if not b.lod:
        for X, c, h in ((s, ax - x0, 5.2), (w, 4.5, 4.5)):
            f = lambda u: E + (K - E) * (1 - abs(u - c) / h); [X.box(u - .07, u + .07, E, f(u) - .1, 0, .05, T_, bottom=False) for u in np.arange(c - h + .7, c + h - .5, .75)]; X.box(c - h, c + h, E - .1, E + .12, 0, .08, T_); X.box(c - h * .55, c + h * .55, E + 2., E + 2.13, 0, .06, T_)
    wins(s, (7.4,), (56.7,), 1.6, 1.4, 2, 1, wc='#a2957c', o=.07); wins(s, (3., 7.4, 11.8), (52.3,), 1.8, 1.8, 3, 1, wc='#694536'); wins(w, (4.5,), (56.7,), 1.4, 1.3, 2, 1, wc='#a2957c', o=.07); wins(w, (3., 6.6, 10.4), (52.3,), 1.3, 1.8, 2, 1, wc='#694536'); chim(b, -288.6, -611., .9, .9, E, 61.8, B)
def low633(b):
    b.m = K = 'ennrk'; H, W_ = 'ennrh', 'ennrw'; b.small = .35; low = 50.; g = 52.8
    q = (-240.6, -623.4, -221.2, -601.2); T = 56.4; body(b, q, low, T, H, 'nwe'); b.top(rect(*q), T - .3, 'roofwhite'); s, w = b.side(*q, 's'), b.side(*q, 'w'); s.face(0, s.L, low, T, 0, K); strips(s, .8, s.L - .8, (g + .9,), 1.6); w.box(w.L - 7., w.L, low, T, 0, .05, K, always=True)
    q = (-216.8, -623., -196., -600.6); T = 57.1; body(b, q, low, T, H, 'nwe'); b.top(rect(*q), T - .3, 'roofwhite'); s = b.side(*q, 's'); s.face(0, s.L, low, T, 0, K); s.box(-.3, s.L + .1, T - 1.3, T, 0, .7, K, always=True); glassy(s, .3, s.L - 5., g + .1, T - 1.35, 8, (), KF, .02, lit=.5); a, c = s.L - 4.6, s.L
    s.box(a, a + .45, low, T + .3, 0, 1., W_, bottom=False, always=True); s.box(c - .45, c, low, T + .3, 0, 1., W_, bottom=False, always=True); s.box(a, c, T - .15, T + .3, 0, 1., W_, always=True); s.face(a + .45, c - .45, g, T - .15, .1, 'dark', G1(3.7, T - g - .15, 3, 3, (.05, .09, .07), lit=.4), 1, 1)
en('nta', '#7a6350', .95, 'stone', 1.6, course=.5, block=1., joint=.015, js=.4, grime=.3); en('ntm', '#6d7173', .5, 'metal', 2., grime=.2); en('ntd', '#4a3a2e', .9, 'plaster', 3., grime=.3); en('ntb', '#2c241e', .85, 'wood', 1.6); en('ntr', '#36342e', .9, 'slate', 1.5, grime=.25); rc('nto', '#7a4a2f', '#6b3f28', .3, .3); en('nts', '#3a2c22', .7); en('ntt', '#7a4f3b', .95, 'stone', 1.6, grime=.3); rc('nty', '#8a7648', '#7c6a40', .3, .3); en('ntg', '#54585a', .85, 'slate', 1.5, grime=.25)
def mansard699(b):
    b.m = S = 'ennta'; M, W = 'enntm', 'enwhfr'; b.small = .35; low = 52.; g = 54.8; q = (-114.6, -645.4, -99.5, -601.7); x0, z0, x1, z1 = q; E = 61.2; T = 66.5; P = rect(*q); body(b, q, low, E, S); b.frustum(grow(P, .25), E, grow(P, -1.9), T, M, 'roofwhite'); s, w, e = (b.side(*q, d) for d in 'swe'); [X.box(-.2, X.L + .2, E - .3, E + .05, 0, .3, W, always=True) for X in (s, w, e)]
    k = 8; us = [2.8 + (w.L - 5.6) * j / (k - 1) for j in range(k)]; [wins(X, us, (g + .9, 58.4), 1.5, 1.7, 2, 1, BK, wc='#7a6350') for X in (w,)]; wins(s, (3., 7.5, 12.), (g + .9, 58.4), 1.7, 1.7, 2, 1, BK, wc='#7a6350')
    for d, x, z in [('w', x0 + .3, z0 + u) for u in us] + [('s', x0 + u, z1 - .3) for u in (3., 7.2)]: dorm(b, d, x, z, 1.7, E + .7, 2., 2., M, W, M, 'flat', .25, .15) if not b.lod else None
    # large round-headed dormer near the south-east corner
    v = b.side(x1 - 5.2, z1 - 3., x1 - .8, z1 + .05, 's'); c = v.L / 2; J = [(c + 2.2 * math.cos(math.pi * j / 10), E + 2.3 + 2.2 * math.sin(math.pi * j / 10)) for j in range(11)]; r = [(c - 2.2, E), (c + 2.2, E)] + J; v.poly(r, 0, W); v.poly([(c - 1.7, E + .5), (c + 1.7, E + .5)] + [(c + 1.7 * math.cos(math.pi * j / 10), E + 2.3 + 1.7 * math.sin(math.pi * j / 10)) for j in range(11)], .03, 'dark'); [v.quad([(a[0], a[1], 0), (d[0], d[1], 0), (d[0], d[1], -3.), (a[0], a[1], -3.)], v.N(a[0] + d[0] - 2 * c, a[1] + d[1] - 2 * E - 3., 0), M) for a, d in zip([(c + 2.2, E)] + J, J + [(c - 2.2, E)])]
def tudor701(b):
    b.m = D_ = 'ennta'; H, B_, R_ = 'enntd', 'enntb', 'enntr'; b.small = .3; low = 52.; g = 54.6; q = (-84.4, -622., -72., -603.); x0, z0, x1, z1 = q; ax = -78.4; K = 65.2; E = 58.6; body(b, q, low, E, D_); s, w = b.side(*q, 's'), b.side(*q, 'w'); s.poly([(0, E), (s.L, E), (ax - x0, K)], 0, H); b.side(*q, 'n').poly([(0, E), (s.L, E), (x1 - ax, K)], 0, H); roof_(b, x0, z0, x1, z1, E, K, 'z', ax, R_, .5)
    gable_(b, w, 8.2, 3.6, E, E, K - .4, H, B_); roof_(b, x0 - .1, -617.4, ax, -610.2, E, K - .3, 'x', -613.8, R_, .3); body(b, (x0 + 1., -628., x1 - 1.5, -622.), low, 61., D_, 'nwe'); b.top(rect(x0 + 1., -628., x1 - 1.5, -622.), 61., R_)
    if not b.lod:
        c = ax - x0; h = lambda u: E + (K - E) * (1 - abs(u - c) / (c if u < c else s.L - c)); [s.box(u - .09, u + .09, E, h(u) - .15, 0, .06, B_, bottom=False) for u in np.arange(1.2, s.L - .8, .95)]; [s.box(max(.2, c - v), min(s.L - .2, c + v), y, y + .2, 0, .08, B_) for y, v in ((E - .1, 6.4), (E + 2.6, 3.6))]; [s.poly(ccw3([(c + t * 6.3, E - .3), (c + t * 6.3, E + .1), (c, K + .1), (c, K - .3)]), .45, B_) for t in (-1, 1)]
    wins(s, (6.,), (E + .7,), 2.4, 1.5, 4, 1, (.1, .08, .06), wc='#4a3a2e', o=.08); wins(s, (3.2, 9.), (55.6,), 2.4, 1.7, 4, 1, (.1, .08, .06), wc='#7a6350'); wins(w, (3., 8.2, 14.5), (55.6,), 1.8, 1.6, 3, 1, (.1, .08, .06), wc='#7a6350'); wins(w, (8.2,), (E + .8,), 1.6, 1.4, 3, 1, (.1, .08, .06), wc='#4a3a2e', o=.03); chim(b, -73.4, -619., 1.1, 1.1, E, 66.4, D_)
def orange709(b):
    b.m = B = 'ennto'; K, T_ = 'ennts', 'enntt'; b.small = .4; low = 52.; g = 55.; q = (-66., -642.4, -24.6, -602.2); T = 64.5; body(b, q, low, T - 1.7, B); body(b, q, T - 1.7, T, K); b.top(rect(*q), T, 'roofwhite'); [b.side(*q, d).box(-.3, b.side(*q, d).L + .3, T - 1.7, T, 0, .6, K, always=True) for d in 'swe']
    for d in 'sw':
        w = b.side(*q, d); n = round(w.L / 4.6); a = w.L / n
        for k in range(n): u = a * (k + .5); [w.face(u - 1.25, u + 1.25, y, y + 2.3, .02, 'dark', G1(2.5, 2.3, 2, 1, DK, lit=.4), 1, 1) for y in ((g + 1.1, 59.7) if not b.lod else (59.7,))]; b.lod or [w.box(u + t - .2, u + t + .2, low, T - 1.7, 0, .5, K, bottom=False) for t in (-1.5, 1.5)]
    for i, (z, y) in enumerate(((-599.8, 55.9), (-598.2, 55.4))): b.box(-45., 53., z, 38., y - 53., 2.4 if not i else 1., T_)
def yellow731(b):
    b.m = B = 'ennty'; W, R_ = 'enwhfr', 'enntg'; b.small = .3; low = 53.; g = 55.7; q = (11., -622., 25.4, -602.8); x0, z0, x1, z1 = q; E = 63.; body(b, q, low, E, B); hipr(b, (x0 - .7, z0 - .7, x1 + .7, z1 + .7), E, (14.8, -616., 22., -607.), 66.6, R_, W, .35); s, w, e = (b.side(*q, d) for d in 'swe'); wins(s, (2.6, 7.8, 11.8), (60.1,), 1.4, 1.9, 1, 2, wc='#8a7648', sill=W); wins(s, (7.8, 11.8), (g + 1.7,), 1.5, 2., 1, 2, wc='#8a7648', sill=W); wins(w, (4., 9.5, 15.), (g + 1.7, 60.1), 1.2, 1.9, 1, 2, wc='#8a7648', sill=W)
    # bay at the west part of the front, rounded two-storey porch at the east part
    c = 13.4; P = [(c - 1.9, z1), (c - 1.2, z1 + 1.2), (c + 1.2, z1 + 1.2), (c + 1.9, z1)]
    for a, d in zip(P, P[1:]): X = b.wall(a, d); X.face(0, X.L, low, 59.4, 0, B); X.face(.25, X.L - .25, g + 1.6, g + 3.4, .02, 'dark', G1(X.L - .5, 1.8, 1, 2, WH, lit=.4), 1, 1)
    b.top(P, 59.4, W)
    cx, r = 20.8, 4.2; A = [math.pi * j / 10 for j in range(11)]; ring = [(cx + r * math.cos(t), z1 + .7 * r * math.sin(t)) for t in A]
    for y0, y1, m_ in ((low, g + .7, B), (59., 59.5, W), (62.6, 63.1, W)):
        for a, d in zip(ring, ring[1:]): X = b.wall(d, a); X = X if X.N()[2] > -.01 else b.wall(a, d); X.face(0, X.L, y0, y1, 0, m_)
        b.top(ring, y1, W); b.lod or y0 < 56 or b.top(ring, y0, W, down=True)
    for t in (0.06, .22, .42, .58, .78, .94): a = math.pi * t; X, Z = cx + (r - .3) * math.cos(a), z1 + .7 * (r - .3) * math.sin(a); cols(b, X, Z, g + .7, 59., .17, W, 8); cols(b, X, Z, 59.5, 62.6, .14, W, 8)
    I = [(cx + (r - .15) * math.cos(t), z1 + .7 * (r - .15) * math.sin(t)) for t in A]; bal(b, I, 59.5, .85, W, .04, .3); bal(b, [i for i in I if not 19.6 < i[0] < 22.], g + .7, .85, W, .04, .3); b.lod or door(s, 9.8, g + .7, 1, 1.1, 2.2, .02, W)
# ---------------------------------------------------------------- 702 East (573000858), 747 to 769 East (565196797, 565196640, 565195809), Bonneville Towers 777 East (565196374), 754 to 780 East (573002081, 415818208, 415818207), 807 East (565194604): film 653 to 672 s. Rear faces: not seen, plain.
en('nua', '#a9a69b', .85, 'plaster', 3., grime=.25); en('nub', '#7d7466', .95, 'concrete', 2.6, grime=.35); en('nuk', '#2b2826', .8); en('nut', '#3d3936', .9, 'concrete', 3., grime=.3); en('nuw', '#a5a5a2', .8, 'plaster', 3., grime=.2); rc('nur', '#5e2c26', '#50251f', .25, .3); rc('nuo', '#6e5340', '#624836', .3, .3); en('nug', '#989a99', .85, 'concrete', 3., grime=.25)
def white702(b):
    b.m = W = 'ennua'; b.small = .4; low = 50.; g = 52.6; q = (-46.7, -547., -28.9, -524.5); T = 60.; body(b, q, low, T, W); b.top(rect(*q), T - .3, 'roofwhite'); n, w = b.side(*q, 'n'), b.side(*q, 'w')
    for y in (g + .5, 56.6): w.face(5., 17.5, y, y + 2.6, -.0 + .02, 'dark', G1(12.5, 2.6, 7, 1, DK, lit=.4), 1, 1)
    [w.box(u - .16, u + .16, low, T - .6, 0, .75, W, bottom=False, always=True) for u in (4.8, 9., 13.4, 17.7)]; w.box(4.6, 17.9, T - .6, T, 0, .8, W, always=True); w.box(4.6, 17.9, 55.7, 56.3, 0, .75, W, always=True); n.box(0, n.L, 55.9, 56.1, 0, .06, 'ennug', sides=False)
def tan747(b):
    b.m = C = 'ennub'; K = 'ennuk'; W = 'ennuw'; b.small = .4; low = 53.; g = 55.6; q = (28.3, -620., 75.8, -599.8); T = 60.9; body(b, q, low, T, C); b.top(rect(*q), T - .3, 'roofwhite')
    for d in 'sw':
        w = b.side(*q, d); a, c = 3.2, w.L - 3.2; n = round((c - a) / 1.7)
        for y0, y1 in ((g + .5, 57.7), (58.9, 60.1)):
            w.face(a, c, y0, y1, .02, 'dark', G1(c - a, y1 - y0, n, 1, DK, lit=.35), 1, 1); w.box(a, c, y1, y1 + (.7 if y1 > 58 else 1.05), 0, .75, C, always=True); b.lod or [w.box(a + (c - a) * k / n - .09, a + (c - a) * k / n + .09, y0, y1, 0, .7, C, bottom=False, top=False) for k in range(n + 1)]; b.lod or w.quad([(a, y0, .02), (c, y0, .02), (c, y0 - .4, .55), (a, y0 - .4, .55)], None, C)
    q = (85.2, -619.6, 101.1, -599.3); T = 61.6; body(b, (q[0], q[1], q[2], -602.8), low, T, W); b.top(rect(q[0], q[1], q[2], -602.8), T, 'roofwhite'); s = b.side(q[0], q[1], q[2], -602.8, 's'); glassy(s, .6, 15.3, 56.4, 59.4, 7, (), KF, .02, lit=.5); slabq(b, (q[0], -602.8, q[2], q[3]), 59.8, T, W); [b.box(x, low, -599.9, .7, 59.8 - low, .7, W) for x in (85.7, 100.6)]
def bonneville(b):
    b.m = R_ = 'ennut'; W, K = 'ennuw', 'ennuk'; b.small = .5; low = 54.5; q = (146.6, -674., 168.6, -617.6); p = (139.6, -686., 174.9, -610.); T = 105.8; body(b, p, low, 66.2, W); b.top(rect(*p), 66.2, 'roofwhite'); e = (148., -610., 166.4, -604.5); body(b, e, low, 62.5, W, 'esw'); b.top(rect(*e), 62.5, 'roofwhite'); X = b.side(*e, 's'); glassy(X, 1.5, X.L - 1.5, 58.6, 61.6, 8, (), KF, .02, lit=.5); v = b.side(*p, 's'); glassy(v, 1., 8., 58.8, 61.8, 4, (), KF, .02)
    body(b, q, 66., T - 1.1, R_); b.top(rect(*q), T, 'roofwhite'); r = (q[0], q[3], q[2], q[3] + 3.4); body(b, r, 66., 87.4, R_, 'esw'); b.top(rect(*r), 87.4, 'roofwhite'); b.extrude(rect(152., -629.5, 161., -621.), T, 111.3, R_, 'roofwhite'); fl = [66.9 + 3.17 * k for k in range(12)]
    for d in 'nesw':
        w = b.side(*q, d); [w.box(-.35, w.L + .35, y, y + h, -.2, .35, W, always=True) for y, h in ((T - 1.2, 1.4), (91.9, .55))]; n = round(w.L / 3.7); a = w.L / n; o = 3.4 if d == 's' else 0
        for k in range(n):
            u = a * (k + .5); B_ = d in 'ew' and k % 4 == 1 or d in 'ns' and k == n // 2; w.face(u - .85, u + .85, 66.6, T - 1.3, .02, 'dark', G1(1.7, T - 67.9, 1, 12, tuple(lin('#3d3936')), fw=.22, lit=.45), 1, 1)
            if B_:
                for y in fl[1:]:
                    if d == 's' and y < 88: continue
                    w.box(u - 1.6, u + 1.6, y - .25, y + .85, 0, 1.4, W, always=True) if not b.lod else w.face(u - 1.6, u + 1.6, y - .2, y + .8, 1.3, W)
        b.lod or [w.box(a * k - .42, a * k + .42, 66.2, T - 1.2, 0, .55, R_, bottom=False, top=False) for k in range(n + 1)]
    s = b.side(*r, 's'); n = 6; a = s.L / n; [s.face(a * (k + .5) - .85, a * (k + .5) + .85, 66.6, 86.6, .02, 'dark', G1(1.7, 20., 1, 6, tuple(lin('#3d3936')), fw=.22, lit=.45), 1, 1) for k in range(n)]
def red754(b):
    b.m = R_ = 'ennur'; G_, K, W = 'ennug', 'ennuk', 'enwhfr'; b.small = .3; low = 51.; g = 54.6; q = (55.4, -548.6, 69.4, -536.2); body(b, q, low, 61.2, R_); b.top(rect(*q), 60.9, 'roofwhite'); r = (55.4, -536.2, 69.4, -509.4); body(b, r, low, 58.2, R_, 'esw'); b.top(rect(*r), 58., 'roofwhite'); n, w = b.side(*q, 'n'), b.side(*q, 'w'); strips(n, 1.5, 12.5, (58.7,), 1.3, .02, 6); strips(w, 1.5, 10.5, (58.7,), 1.3, .02, 5); glassy(n, 3., 11.4, g + .3, 56.9, 5, (), KF, .02, lit=.5); slabq(b, (57.3, -551.2, 67.2, -548.6), 57.2, 57.6, G_); [b.box(x, low, -550.9, .2, 57.2 - low, .2, K) for x in (57.7, 66.8)]; strips(b.side(*r, 'w'), 4., 20., (55.8,), 1.1, .02, 8)
def pair770(b):
    b.m = B = 'ennuo'; G_, K, W = 'ennug', 'ennuk', 'ennuw'; b.small = .4; low = 51.8; g = 55.4; q = (95.2, -548.4, 106.6, -534.); body(b, q, low, 63.1, B); slabq(b, (95., -548.6, 106.6, -533.8), 63.0, 63.3, 'enwhfr', 'roofwhite'); r = (95.2, -534., 106.6, -524.4); body(b, r, low, 59.1, B, 'esw'); b.top(rect(*r), 59., 'roofwhite'); w = b.side(*q, 'w'); wins(w, (2.,), (60.,), 1., 1.2, 1, 1, BK); b.lod or door(w, 2., g + .1, 1, .95, 2.2, .02, 'enjpk'); glassy(w, 12.2, 13.6, g + .3, 62.4, 1, (.33, .66), KF, .02); n = b.side(*q, 'n'); n.box(0, 3.2, low, 62.9, 0, .02, 'dark', always=True, bottom=False)
    b.lod or [b.box(93.6, 55.6, z, .1, 1.9, .1, K) for z in (-551., -549.)] + [b.box(93.6, 56., -550., .12, 1.2, 1.9, 'enwhfr')]
    q = (106.9, -547.8, 129.8, -524.6); c = (107.6, -546.8, 129.2, -525.4); T = 64.; body(b, c, low, T, G_); b.extrude(rect(111., -546.6, 124., -524.8), T, 65.8, W, 'roofwhite'); slabq(b, q, T, T + .55, W, 'roofwhite')
    for d in 'nw':
        w = b.side(*c, d); w.face(.3, w.L - .3, g + .3, T - .5, .02, 'dark', G1(w.L - .6, T - g - .8, round(w.L / 1.8), 2, DK, lit=.4), 1, 1); n = round(w.L / 3.6); a = w.L / n
        for k in range(n + 1): w.box(max(0, a * k - .16), min(w.L, a * k + .16), low, T, 0, .8, W, bottom=False, top=False, always=True)
        if not b.lod: [w.poly([(a * (k + 1) - .16, T)] + [(a * k + .16, T)] + [(a * (k + .5) - (a / 2 - .16) * math.cos(math.pi * j / 6), T - .8 + .72 * math.sin(math.pi * j / 6)) for j in range(7)], .74, W) for k in range(n)]
def fins807(b):
    b.m = W = 'ennuw'; K = 'ennuk'; b.small = .4; low = 55.5; g = 58.6; q = (188.4, -629.2, 211.2, -602.4); T = 67.4; body(b, q, low, T, W); b.top(rect(*q), T - .3, 'roofwhite'); s, w = b.side(*q, 's'), b.side(*q, 'w'); L = s.L; a = 6.6
    s.box(0, a, low, T, 0, 1.3, W, bottom=False, always=True); b.lod or [s.box(.35 + .62 * k, .6 + .62 * k, g, T - 1.6, 1.3, 1.42, W, bottom=False) for k in range(10)]; s.box(a, L, T - 1.7, T, 0, 1.3, W, always=True); s.face(a, L, g + .2, T - 1.7, .02, 'dark', G1(L - a, T - 1.9 - g, 12, 3, DK, lit=.4), 1, 1); n = 6
    [s.box(a + (L - a) * k / n - .2, a + (L - a) * k / n + .2, low, T - 1.7, 0, 1.25, W, bottom=False, top=False, always=True) for k in range(1, n + 1)]; wins(s, [a + (L - a) * (k + .5) / 12 for k in range(12)], (T - 1.15,), .7, .65, 1, 1, BK, o=1.32, wc='#a5a5a2'); wins(w, (6., 13., 20.), (g + 1.2, 63.), .5, 2., 1, 1, BK, wc='#a5a5a2')
# ---------------------------------------------------------------- 838 East (573002111), Maryland 839 East (565196498), Smith's Express 873 East (565197453), corner block at 900 East (not in OpenStreetMap), 874 East (573002265), 908 East (573002263), 935 East (565195724): film 675 to 712 s. Rear faces: not seen, plain.
en('nva', '#9a9b98', .85, 'plaster', 3., grime=.25); rc('nvb', '#58463b', '#4c3c32', .3, .3); rc('nvy', '#8a7440', '#7c6838', .3, .3); en('nvc', '#aaa188', .85, 'plaster', 3., grime=.25); rc('nvr', '#523129', '#472a23', .3, .3); en('nvw', '#a9a9a7', .8, 'plaster', 3.); en('nve', '#8c2026', .5); en('nvt', '#1f6f7a', .5); en('nvp', '#231f1f', .5); rc('nvo', '#84644a', '#775941', .3, .3); en('nvs', '#a09682', .85, 'stone', 2., course=.6, block=1.2, joint=.01, grime=.3); en('nvm', '#7c3d29', .85, 'slate', 1., grime=.3); en('nvg', '#8a7f6b', .95, 'concrete', 3., grime=.3); en('nvh', '#4a3b30', .9, 'slate', 1.4, grime=.25)
def panels838(b):
    b.m = W = 'ennva'; B = 'ennvb'; b.small = .4; low = 54.; g = 59.2; q = (238.6, -541.8, 266.4, -482.4); T = 71.7; y2 = 65.; body(b, q, low, y2, B); body(b, q, y2, T, W); b.top(rect(*q), T, 'roofwhite'); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L; ys = [g + 1. + 3.1 * k for k in range(4)]
    for X, us in ((n, (3.4, L - 3.4)), (w, (4., 18., 31., 44., 56.))): [X.box(u - 2., u + 2., g + .3, T + .3, 0, .9, W, bottom=False, always=True) for u in us]; wins(X, us, ys, 2.6, 1.7, 2, 1, BK, o=.92, wc='#9a9b98')
    wins(n, (9., 13.9, 18.8), ys, 1.8, 1.7, 2, 1, BK, wc='#9a9b98'); wins(w, (9., 13., 24.5, 37.5, 50.), ys, 1.8, 1.7, 2, 1, BK, wc='#9a9b98'); c = L / 2; n.poly([(c - 6., T), (c + 6., T), (c, T + 3.2)], .2, W); [n.quad([(c + t * 6.2, T, .4), (c, T + 3.3, .4), (c, T + 3.3, -3.), (c + t * 6.2, T, -3.)], n.N(t, 2, 0), 'ennvh') for t in (-1, 1)]
    b.lod or [ftext(n, ch, 6.4, 64.2 - 1. * i, .8, .03, 'enwhfr', 'Arial', 'bold', .05) for i, ch in enumerate('838')]
def maryland(b):
    b.m = Y_ = 'ennvy'; C, R_, W = 'ennvc', 'ennvr', 'enwhfr'; b.small = .4; low = 58.; g = 61.6; q = (258.7, -638.8, 284.2, -595.4); T = 74.6; f0 = 62.4; p = 3.05; body(b, q, low, f0 + .9, R_); body(b, q, f0 + .9, T, Y_); s, w = b.side(*q, 's'), b.side(*q, 'w'); L = s.L; b.cornice(rect(*q), T, .75, .7, C); body(b, q, T, T + .7, Y_); b.top(rect(*q), T, 'roofwhite'); ys = [f0 + .95 + p * k for k in range(4)]
    wins(w, [2.6 + 3.85 * k for k in range(11)], ys, 1.15, 1.75, 1, 2, wc='#8a7440', sill=C); wins(s, (L / 2 - 1.7, L / 2 + 1.7), ys[1:], 1.1, 1.75, 1, 2, wc='#8a7440', sill=C); wins(s, (1.4, L - 1.4), ys, .9, 1.75, 1, 2, wc='#8a7440', sill=C); b.lod or door(s, L / 2, f0 - .3, 2, 1., 2.4, .02, W); s.box(L / 2 - 1.9, L / 2 + 1.9, f0 + 2.6, f0 + 3., 0, 1., C, always=True)
    # two stacks of cream balconies carried by pairs of columns
    for a, c in ((2.8, 9.4), (L - 9.4, L - 2.8)):
        wins(s, (a + 1.6, c - 1.6), ys, 1.5, 2., 2, 1, wc='#8a7440')
        for k in range(5):
            y = f0 + p * k; s.box(a, c, y - .32, y, 0, 2., C, always=True)
            if k == 4: continue
            s.box(a, c, y, y + .9, 1.88, 1.98, C, bottom=False, always=True)
            for u in (a + .2, c - .2) if not b.lod else (): X = s.p(u, 0, 1.8); cols(b, X[0], X[2], y + 0, y + p - .32, .19, C, 8)
        b.lod or [s.box(u - .2, u + .2, low, f0 - .3, 1.5, 1.95, R_, bottom=False) for u in (a + .2, c - .2)]
def smiths(b):
    b.m = W = 'ennvw'; R_, T_, K = 'ennve', 'ennvt', 'ennvp'; b.small = .3; low = 60.; g = 63.; q = (318.9, -615.6, 338., -607.2); T = 67.4; body(b, q, low, T, W); b.top(rect(*q), T - .3, 'roofwhite'); s, e, w = (b.side(*q, d) for d in 'sew'); [X.box(0, X.L, T - .5, T - .1, 0, .06, R_, always=True, bottom=False, sides=False) for X in (s, e, w)]; glassy(s, 1., 13., g + .5, 65.7, 7, (), WF_, .02, lit=.75); ftext(s, "Smith's", 4.4, 66.2, .55, .03, R_, 'Arial', 'bold', .05); ftext(s, 'EXPRESS', 8.2, 66.2, .5, .03, T_, 'Arial', 'bold', .05)
    c = (332.8, -606.8, 338.8, -598.); slabq(b, c, 66.1, 67.1, W, 'roofwhite'); [b.side(*c, d).box(0, b.side(*c, d).L, 66.75, 67.12, 0, .04, R_, always=True, bottom=False, sides=False) for d in 'nesw']; [b.box(335.8, low, z, .35, 66.1 - low, .35, W) for z in (-604.6, -600.2)]
    for z in (-603.3, -601.5): b.box(335.8, g - .1, z, .7, 1.75, .95, R_); b.lod or (b.box(335.8, g + 1.0, z, .74, .4, .7, K), b.box(335.8, g + 1.65, z, .75, .12, 1., W))
    b.box(335.8, 62., -602.4, 1.2, 1.13, 4.6, W)
    x, z = 343.6, -597.6; [b.box(x + t, 61., z, .16, 8., .16, W) for t in (-.8, .8)]; b.box(x, 67.6, z, 1.9, 1.6, .3, R_); b.box(x, 65.6, z, 1.9, 1.9, .3, K)
    if not b.lod:
        for d in 'ns': v = b.side(x - .95, z - .15, x + .95, z + .15, d); ftext(v, "Smith's", .95, 68.35, .42, .01, 'enwhfr', 'Arial', 'bold', .05); ftext(v, 'EXPRESS', .95, 67.85, .27, .01, 'enwhfr', 'Arial', 'bold', .05); v.box(.1, 1.8, 66.5, 66.55, 0, .01, W)
def corner900(b):
    b.m = B = 'ennvo'; S, R_ = 'ennvs', 'ennvm'; b.small = .4; low = 62.5; g = 65.6; x0, z0, x1, z1 = q = (384.6, -620.4, 428.4, -600.6); T = 79.6; y1 = 69.4; r = (428.4, -618.6, 433.6, -608.); body(b, q, low, y1, S); body(b, q, y1, T, B); body(b, r, low, y1, S, 'nes'); body(b, r, y1, T, B, 'nes'); [(b.top(rect(*k), T, 'roofwhite')) for k in (q, r)]; b.cornice(rect(*q), T + .5, .55, .5, S); ys = (g + .9, 70.3, 73.6, 76.5); s, w = b.side(*q, 's'), b.side(*q, 'w'); L = s.L
    [X.box(0, X.L, y, y + h, 0, .1, S, sides=False) for X in (s, w) for y, h in ((y1, .3), (75.6, .35))]; us = [15.5 + 3.9 * k for k in range(7)]; k = dict(wc='#84644a')
    wins(s, us, ys[:3], 1.9, 1.8, 2, 1, sill=S, **k); wins(w, (2.6, 6.4, 10.2), ys[:3], 1.7, 1.8, 2, 1, sill=S, **k)
    def arc(X, u, y, a, h, o=.02):
        if b.lod: X.face(u - a / 2, u + a / 2, y, y + h, o, 'dark'); return
        J = [(u + a / 2 * math.cos(math.pi * j / 8), y + h - a / 2 + a / 2 * math.sin(math.pi * j / 8)) for j in range(9)]; X.poly([(u - a / 2, y), (u + a / 2, y)] + J, o, 'dark'); X.band(J, [(u + (a / 2 + .2) * math.cos(math.pi * j / 8), y + h - a / 2 + (a / 2 + .2) * math.sin(math.pi * j / 8)) for j in range(9)], o + .05, S); X.box(u - .04, u + .04, y, y + h, o, o + .04, 'enwhfr', bottom=False); X.box(u - a / 2, u + a / 2, y + h - a / 2 - .04, y + h - a / 2 + .04, o, o + .04, 'enwhfr'); X.box(u - a / 2 - .15, u + a / 2 + .15, y - .14, y, 0, o + .1, S)
    [arc(s, u, ys[3], 1.5, 2.3) for u in us]; [arc(w, u, ys[3], 1.4, 2.3) for u in (2.6, 6.4, 10.2)]
    # corner tower: groups of three round-headed lights under a red tile roof
    t = (384.2, -607., 397., -600.2); body(b, t, low, y1, S, 'nesw'); body(b, t, y1, 81., B); hipr(b, (t[0] - .9, t[1] - .9, t[2] + .9, t[3] + .9), 81., (387.4, -603.8, 393.8, -603.4), 83.3, R_, S, .3); ts, tw = b.side(*t, 's'), b.side(*t, 'w')
    for X, cs in ((ts, (3.2, 9.6)), (tw, (3.4,))): [arc(X, c + d, 77.3, .95, 2.3) for c in cs for d in (-1.25, 0, 1.25)]; wins(X, cs, (70.3, 73.6), 2.2, 1.8, 3, 1, sill=S, **k); X.box(0, X.L, 80.4, 80.75, 0, .12, S, sides=False)
    # stone entrance porch: tall columns, heavy beam (its lettering could not be read, so it stays blank)
    p = (391., -600.2, 399., -595.); slabq(b, p, 71.6, 73.1, S); b.lod or b.side(*p, 's').box(-.12, 8.12, 72.85, 73.1, 0, .2, S); [cols(b, x, -595.6, g + .2, 71.6, .34, S, 10) for x in (391.6, 393.8, 396.2, 398.4)]; b.top(rect(*p), g + .2, S); body(b, p, low, g + .2, S, 'esw'); b.lod or ts.face(8.2, 12.2, g + .2, 70., .02, 'dark', G1(4., 4.1, 4, 2, WH, lit=.6), 1, 1)
def tan874(b):
    b.m = B = 'ennvg'; R_, T_ = 'ennvh', 'ennvc'; rcB = 'ennvo'; b.small = .3; low = 60.; g = 63.2; q = (350.4, -549.4, 370.2, -528.4); E = 70.9; body(b, q, low, E, B); hipr(b, (q[0] - .8, q[1] - .8, q[2] + .8, q[3] + .8), E, (355.4, -543., 363.6, -537.4), 74.6, R_, T_, .3); n, w = b.side(*q, 'n'), b.side(*q, 'w'); k = dict(wc='#8a7f6b', sill=T_, head=T_); wins(n, (3., 8., 12.4), (g + 1.6, 67.6), 1.6, 1.9, 2, 1, **k); wins(n, (16.8,), (67.6,), 1.6, 1.9, 2, 1, **k); wins(w, (6.5, 11.5, 16.5), (g + 1.6, 67.6), 1.4, 1.9, 1, 2, **k); wins(w, (2.,), (67.6,), 1.3, 1.9, 1, 2, **k); dorm(b, 'n', 360.3, -547.6, 2.6, E + .3, 1.2, 3., T_, T_, R_, 'gable', .7, .3, (1.9, .75), 3, 1)
    slabq(b, (349.6, -552., 355.4, -549.4), 66.4, 66.8, T_, R_); [b.box(x, low, -551.6, .4, 66.4 - low, .4, B) for x in (350.1, 354.9)]; b.lod or door(n, 17.4, g + .3, 1, 1.05, 2.3, .02, 'enwhfr'); n.box(0, n.L, 67.1, 67.3, 0, .08, T_, sides=False)
def tower908(b):
    b.m = B = 'ennvg'; K = 'ennuk'; b.small = .5; low = 62.5; q = (421., -544.8, 446.2, -520.4); T = 86.1; body(b, q, low, T, B); b.top(rect(*q), T - .6, 'roofwhite'); b.extrude(rect(431.2, -539.4, 437.6, -529.8), T - .6, 91.1, B, 'roofwhite')
    for d in 'nesw':
        w = b.side(*q, d); n = 6; a = w.L / n; [w.face(a * (k + .5) - 1., a * (k + .5) + 1., 66.6, T - 1.4, .02, 'dark', G1(2., T - 68., 2, 7, (.12, .08, .06), fw=.12, lit=.4), 1, 1) for k in range(n)]; [w.box(max(0, a * k - 1.), min(w.L, a * k + 1.), low, T, 0, .5, B, bottom=False, always=True) for k in range(n + 1) if not b.lod]; w.box(0, w.L, T - 1.4, T, 0, .45, B, always=True)
def long935(b):
    b.m = B = 'ennvy'; R_, W, K = 'ennvh', 'ennvc', 'ennuk'; b.small = .4; low = 64.8; g = 68.6; q = (440.8, -621., 478.4, -602.); E = 75.5; r = (456.6, -606.4, 465.2, -602.); s, w = b.side(*q, 's'), b.side(*q, 'w'); L = s.L; body(b, q, low, E, B, 'nwe'); a, c = r[0] - q[0], r[2] - q[0]; s.face(0, a, low, E, 0, B); s.face(c, L, low, E, 0, B); b.side(q[0], q[1], q[2], r[1], 's').face(a, c, low, E, 0, B); [b.side(*z, d).face(0, 4.4, low, E, 0, B) for z, d in (((q[0], r[1], r[0], q[3]), 'e'), ((r[2], r[1], q[2], q[3]), 'w'))]
    hipr(b, (q[0] - .7, q[1] - .7, q[2] + .7, r[1] + .6), E, (446.5, -612.6, 472.6, -612.2), 79.7, R_, W, .3); [hipr(b, (x0 - .7, -613., x1 + .7, q[3] + .7), E, (x0 + 5., -612.8, x1 - 5., -607.4), 78.9, R_, W, .3) for x0, x1 in ((q[0], r[0]), (r[2], q[2]))]
    ys = (g + .8, 72.6); k = dict(wc='#8a7440', sill=W); wins(s, (2.6, 6.2, 9.6, 13.2), ys, 1.5, 1.8, 2, 1, **k); wins(s, (c + 2.4, c + 6.6, c + 10.8), ys, 1.5, 1.8, 2, 1, **k); wins(w, (3., 7.5, 12., 16.), ys, 1.4, 1.8, 2, 1, **k); slabq(b, (r[0], r[1], r[2], -601.), 72., 72.4, K, R_); b.side(q[0], q[1], q[2], r[1], 's').face(a + .3, c - .3, g + .2, 71.9, .02, 'dark'); [b.box(x, low, -601.4, .3, 72. - low, .3, K) for x in (457., 460.9, 464.8)]
    b.box(451., 79., -611.6, 1.5, 2., 1.5, 'enwhfr'); b.frustum(rect(449.9, -612.7, 452.1, -610.5), 81., [(451., -611.6)], 82.2, R_)
LANDMARKS = [
    LL('keith_mansion', 'Keith-Brown Mansion', (-495.4, -654., -453.8, -606.6), 49., keith, [566876956, 566878278, 566877390], out=[[(-495.4, -629.6), (-474.4, -629.6), (-474.4, -606.4), (-495.4, -606.4)], [(-474.2, -654.), (-453.6, -654.), (-453.6, -629.6), (-474.2, -629.6)]]),
    LL('governors_mansion', "Utah Governor's Mansion (Kearns Mansion)", (-359.4, -635., -332.4, -605.6), 50.4, kearns, [143796145, 566877607], out=[[(-359.4, -635.), (-332.4, -635.), (-332.4, -605.6), (-340., -605.6), (-340., -601.4), (-348., -601.4), (-348., -605.6), (-359.4, -605.6)], [(-332.4, -660.2), (-311.8, -660.2), (-311.8, -643.6), (-332.4, -643.6)]]),
    LL('kahn_house', 'Anniversary Inn (Kahn House)', (-129.6, -544.2, -116.2, -523.), 51.7, kahn, [595951863]),
    LL('ladies_literary_club', "Ladies' Literary Club", (297.8, -550.3, 316.6, -511.1), 61.2, ladies, [573002268], out=[[(297.8, -550.3), (311.6, -550.3), (311.6, -547.2), (316.6, -547.2), (316.6, -516.2), (307.4, -516.2), (307.4, -511.1), (297.8, -511.1)]]),
    LL('steiner_american', 'Steiner American Building (Alsco)', (-570., -645.8, -528.6, -604.6), 49., steiner, [566879932], out=[[(-570., -645.8), (-528.6, -645.8), (-528.6, -625.2), (-543., -625.2), (-543., -620.), (-535.2, -620.), (-535.2, -611.6), (-548.8, -611.6), (-548.8, -604.6), (-570., -604.6)]]),
    LL('madeleine_rectory', 'Cathedral Rectory, 331 East South Temple', (-970.6, -628.5, -955.9, -601.), 45.3, rectory, [237417870]),
    LL('mansion_808e', '808 East South Temple', (175.9, -542.2, 193.9, -526.4), 57.2, corner808, [573000945, 573002130]),
    LL('mrs_backers', "Mrs. Backer's Pastry Shop", (-711., -552., -696.2, -527.3), 44.4, backers, [595951874, 1527907761], out=[[(-711.4, -551.8), (-696.1, -551.8), (-696.1, -527.2), (-709.6, -527.2), (-709.6, -542.), (-711.4, -542.)]]),
    LL('covey_239e', 'Covey Apartments, 239 East South Temple', (-1229.9, -635.2, -1210.9, -592.9), 40.4, covey239, [566876993]),
    LL('covey_a_street', 'Covey Apartments at A Street', (-1193.4, -640., -1154.4, -592.2), 41.4, covey_a, [566877330, 566877874, 566877498, 566880136, 566878438, 566878679]),
    LL('offices_275e', '275 East South Temple', (-1123.4, -621.6, -1084.7, -598.3), 42.6, offices275, [566876610]),
    LL('house_283e', '283 East South Temple', (-1076.2, -630.3, -1059.4, -594.9), 41.7, house283, [566877097]),
    LL('white_303e', '303 East, 25 North B Street', (-1057.4, -629.7, -1031.4, -599.1), 42.9, white303, [566878731]),
    LL('black_200e', '200 and 222 East South Temple', (-1277.6, -552.9, -1216.2, -502.), 35., black200, [595951813, 595951084], out=[[(-1277.9, -553.), (-1216.2, -553.), (-1216.2, -538.6), (-1257.9, -538.6), (-1257.9, -502.), (-1277.9, -502.)]]),
    LL('utah_first', 'Utah First', (-1215.8, -552.8, -1190.6, -520.), 34.7, utahfirst, [595951407]),
    LL('slots_242e', '242 East South Temple', (-1174.7, -551.9, -1164.5, -532.), 35.3, slots242, [595951121]),
    LL('larkin_mortuary', 'Larkin Mortuary', (-1133.8, -550.6, -1086.3, -517.), 36.2, larkin, [595951322]),
    LL('bands_312e', '312 East South Temple', (-1008.7, -547., -984.6, -530.6), 38.6, bands312, [595951784]),
    LL('lotus_338e', 'Lotus Apartments, 338 East South Temple', (-956.1, -545.6, -934.7, -460.2), 38.6, lotus, [595951390]),
    LL('source_348e', 'The Source, 348 East South Temple', (-924.6, -544.4, -891.7, -519.8), 39.4, source, [595951734]),
    LL('block_370e', '370 East South Temple', (-875.9, -545.7, -839.7, -518.8), 41., block370, [595951164], out=[[(-875.9, -545.7), (-861.8, -545.7), (-861.8, -533.5), (-839.7, -533.5), (-839.7, -518.8), (-875.9, -518.8)]]),
    LL('terraces_420e', '420 East South Temple', (-787.6, -547., -731.8, -475.), 43., terraces420, [595951847]),
    LL('brick_430e', '430 East South Temple', (-728.4, -552., -714.6, -502.4), 43.4, brick430, [595951301]),
    LL('green_435e', '435 East South Temple', (-731., -634., -712.2, -597.8), 46., green435, [566879527], out=[[(-732., -640.6), (-712., -640.6), (-712., -597.6), (-724.2, -597.6), (-724.2, -610.8), (-732., -610.8)]]),
    LL('einstein_481e', "Einstein Bros. Bagels and Domino's", (-619.9, -620.5, -593.2, -595.1), 47., einstein, [238367919]),
    LL('hardison', 'Hardison Apartments, 466 East South Temple', (-655., -551.6, -593.2, -503.8), 43.9, hardison, [679622814, 1527880022, 1527880023, 1527880024, 1527880025, 1527880026]),
    LL('terraces_550e', '550 East South Temple', (-500., -542.2, -384.6, -498.4), 45.5, terraces550, [595951258] + list(range(1528420486, 1528420509))),
    LL('villa_576e', '576 East South Temple', (-374.6, -543.2, -361.3, -531.1), 46.4, villa576, [595951837]),
    LL('villa_610e', '610 East South Temple', (-304.8, -537., -270., -509.), 49.4, villa610, [595951892]),
    LL('houses_551e', '551, 555 and 559 East South Temple', (-449.6, -623., -409.1, -603.7), 49., houses551, [566877537, 566876681, 566878318]),
    LL('house_617e', '617 East South Temple', (-299.8, -617.6, -285., -604.8), 51., house617, [566876503]),
    LL('low_633e', '633 and 645 East South Temple', (-240.6, -623.4, -196., -600.6), 52.6, low633, [566879943, 129141050]),
    LL('mansard_699e', '699 East South Temple', (-114.8, -645.7, -99.3, -601.4), 54.6, mansard699, [565197081]),
    LL('tudor_701e', '701 East South Temple', (-84.4, -628., -72., -602.8), 54.5, tudor701, [565194624]),
    LL('orange_709e', '709 East South Temple', (-66., -642.4, -24.6, -602.2), 54.8, orange709, [565194653]),
    LL('yellow_731e', '731 East South Temple', (11., -622., 25.4, -599.9), 55.5, yellow731, [565195439]),
    LL('white_702e', '702 East South Temple', (-46.7, -547., -28.9, -524.5), 52., white702, [573000858]),
    LL('tan_747e', '747 to 769 East South Temple', (28.3, -620., 101.1, -599.3), 55., tan747, [565196797, 565196640, 565195809], out=[[(28.3, -620.), (75.8, -620.), (75.8, -599.8), (28.3, -599.8)], [(85.2, -619.6), (101.1, -619.6), (101.1, -599.3), (85.2, -599.3)]]),
    LL('bonneville_towers', 'Bonneville Towers', (139.6, -686., 174.9, -604.5), 57.6, bonneville, [565196374]),
    LL('red_754e', '754 East South Temple', (55.4, -551.2, 69.4, -509.4), 54., red754, [573002081]),
    LL('pair_770e', '770 and 780 East South Temple', (95.2, -548.4, 129.8, -524.4), 55., pair770, [415818208, 415818207]),
    LL('fins_807e', '807 East South Temple', (188.4, -629.2, 211.2, -601.1), 58.2, fins807, [565194604]),
    LL('panels_838e', '838 East South Temple', (238.6, -542.7, 266.4, -482.4), 58.6, panels838, [573002111]),
    LL('maryland', 'Maryland Apartments, 839 East South Temple', (258.7, -638.8, 284.2, -593.4), 61.2, maryland, [565196498]),
    LL('smiths_express', "Smith's Express, 873 East South Temple", (318.9, -615.6, 338.8, -598.), 62.8, smiths, [565197453], out=[[(318.9, -615.6), (338.8, -615.6), (338.8, -598.), (332.8, -598.), (332.8, -607.), (318.9, -607.)]]),
    LL('corner_900e', 'Corner block, 900 East South Temple', (384.2, -620.4, 433.6, -595.), 65.2, corner900, [], clear=[rect(383., -623.4, 434.4, -599.)], out=[[(384.2, -622.6), (433.6, -622.6), (433.6, -608.), (428.4, -608.), (428.4, -600.2), (399., -600.2), (399., -595.), (391., -595.), (391., -600.2), (384.2, -600.2)]]),
    LL('tan_874e', '874 East South Temple', (349.6, -552., 370.2, -528.4), 62.8, tan874, [573002265]),
    LL('tower_908e', '908 East South Temple', (421., -544.8, 446.2, -520.4), 65.4, tower908, [573002263]),
    LL('long_935e', '935 East South Temple', (440.8, -621., 478.4, -601.), 68.2, long935, [565195724]),
]
