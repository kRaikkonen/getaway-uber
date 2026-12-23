# 300 South (Broadway) from 200 to 400 East and 200 South from 200 to 500 East: docs/observed_shops.md, sections 7 and 8.
# Heights and outlines: 2023 lidar with OpenStreetMap; roofs also NAIP. Looks: films watched in the player only (OyG77ZHLktA 1 to 52 s, winter 2021; DvCjMCfwuxw 1550 to 1617 s, June 2022; OjzSDbX0YUs 348 to 390 s, 2025; wuWGuacOEuI 1 to 160 s, January 2021; xEuxbuI0ZPc 604 to 760 s, April 2024).
# Photos looked at on Wikimedia Commons: "Broadway Tower Condominiums, SLC, UT, west side 2024-09-01.jpg" (Xnatedawgx, CC BY-SA 4.0); "Sampson Apartments.JPG", "First Church of Christ Scientist 1.JPG" and "2.JPG" (Stephaniet, CC BY-SA 3.0); "Immanuel Baptist Church SLC.jpg" (Tricia Simpson, CC BY-SA 3.0).
# Colours are set darker and greyer than the films show them, the sun of the game brightens them. Faces nobody has seen are plain walls on purpose; the report lists them. Y is metres above 1291 m.
from south3rd import *
from south3rd import _en
del LANDMARKS
en = _en
SG = (.13, .15, .16)
def wing(w, a, c, y0, y1, out, m, val=.28):
    """A cloth awning over a shop front: slope, valance, two closed ends."""
    w.quad([(a, y0, out), (c, y0, out), (c, y1, .03), (a, y1, .03)], w.N(0, out, y1 - y0), m); w.face(a, c, y0 - val, y0, out, m)
    if w.s.lod: return
    w.quad([(c, y0, out), (a, y0, out), (a, y1, .03), (c, y1, .03)], w.N(0, -out, y0 - y1), m)
    for u, s in ((a, -1), (c, 1)): w.s.fan([w.p(u, y0 - val, out), w.p(u, y0, out), w.p(u, y1, .03), w.p(u, y0 - val, out - .02)], [(0, 1, 2)], w.N(s, 0, 0), m); w.s.fan([w.p(u, y0, out), w.p(u, y1, .03), w.p(u, y0, .03)], [(0, 1, 2)], w.N(s, 0, 0), m)
def shut(b, q, low, T, m, dirs='nesw'): [F(b.side(*q, d), m, low, T) for d in dirs]
def lids(b, q, R, T, m, roof='roofwhite', t=.25): flat(b, rect(*q), R, T, m, roof, t)
def glassy(w, a, c, y0, y1, n, ys=(), fr=KF, o=.02, **k): pane3(w, a, c, y0, y1, o, n, ys, fr, .06, .07, **dict(dict(lit=.45, glass=SG), **k))
# ---------------------------------------------------------------- Paradise Palm, 315, E3 Modern, 307 to 315 East (way/595951975), OyG77ZHLktA 1 to 19 s. North and east walls: not seen.
rc('jpb', '#4d342b', '#41291f', .3, .35); en('jpt', '#2e2420', .9); en('jps', '#c4bfb2', .8, grime=.3); en('jpg', '#174a45', .6); en('jpw', '#a9a89f', .9, 'plaster', 3., grime=.35); en('jpm', '#245f58', .9); en('jpl', '#1f5a3c', .9); en('jpn', '#6fa03f', .9); en('jpr', '#7a2420', .6); en('jpc', '#2b1d18', .6); en('jpk', '#141516', .5); en('jph', '#6f7f8d', .6); en('jpq', '#c9785a', .8)
def paradise(b):
    b.m = B = 'enjpb'; b.small = .35; low, g, R, T = 12.3, 14.05, 20.5, 21.4; q = (-1013., 101., -985., 132.); s = b.side(*q, 's'); W = 'enwhfr'; y1 = 17.55
    BY = [(1.0, 5.3, 4, W), (8.0, 11.3, 3, W), (11.9, 16.0, 2, W), (17.3, 19.4, 1, KF), (21.2, 27.1, 3, KF)]; u = 0.
    for a, c, n, fr in BY + [(28., 28., 0, 0)]:
        s.face(u, a, low, y1, 0, B)
        if n: s.face(a, c, low, g + .45, 0, B); glassy(s, a, c, g + .45, y1, n, (.72,), fr, -.12 if not b.lod else .01); u = c
        if n and not b.lod: [s.quad([(e, g + .45, -.12), (e, g + .45, 0), (e, y1, 0), (e, y1, -.12)], s.N(t, 0, 0), B) for e, t in ((a, 1), (c, -1))]; s.quad([(a, y1, -.12), (c, y1, -.12), (c, y1, 0), (a, y1, 0)], s.N(0, -1, 0), B)
    s.face(0, s.L, y1, T, 0, B)
    if not b.lod:
        for a, c, k in ((1.0, 5.3, 12), (11.9, 16.0, 12)): [s.box(a + (c - a) * j / k - .02, a + (c - a) * j / k + .02, g + .45 + .72 * (y1 - g - .45), y1, -.1, -.03, W, bottom=False) for j in range(1, k)]; [s.box(a, c, y - .02, y + .02, -.1, -.04, W, bottom=False, sides=False) for y in (g + .45 + .815 * (y1 - g - .45), g + .45 + .905 * (y1 - g - .45))]
        [s.face(8.4 + 1.05 * k, 9.1 + 1.05 * k, 15.4, 15.46, -.02, 'enjpm') for k in range(3)]; door(s, 6.3, g + .1, 1, 1.05, 2.4, .0, 'enjpr'); door(s, 20.25, g + .1, 1, 1.0, 2.5, .0, 'enjpk'); s.box(11.36, 11.78, 14.9, 17.2, .02, .06, 'enjpq')
        for a in (.0, 7.0, 16.2, 27.25): s.box(a, a + .72, low, 17.75, 0, .16, B); s.box(a - .05, a + .77, 17.75, 18.0, 0, .22, W); s.box(a + .06, a + .66, 18.0, 18.18, 0, .18, W); s.box(a - .03, a + .75, low, g + .35, 0, .2, W)
        s.box(1.1, 6.7, 18.0, 19.0, 0, .08, 'enjpg'); ftext(s, 'PARADISE PALM', 3.9, 18.42, .42, .09, W, 'Arial', 'bold', .04); ftext(s, 'INDOOR GARDEN', 3.9, 18.18, .15, .09, W, 'Arial', 'bold', .06); ftext(s, 'EST. 1977', 6.2, 18.12, .12, .09, W, 'Arial', 'bold', .07)
        s.box(17.1, 20.8, 18.15, 18.85, 0, .07, 'enjpc'); ftext(s, 'WINE & COCKTAIL ACCESSORIES', 18.95, 18.56, .16, .08, W, 'Arial', 'bold', .06); ftext(s, 'GIFTS and ETC', 18.95, 18.34, .15, .08, W, 'Georgia', 'normal', .06); ftext(s, '315   TEA', 18.95, 18.19, .11, .08, W, 'Arial', 'bold', .07)
        s.box(21.0, 27.1, 17.9, 19.1, 0, .08, 'enjpk'); s.face(23.0, 26.9, 18.4, 18.95, .09, 'enjph'); ltr(s, 'E3', 22.0, 18.25, .62, .08, .04, W, None, 'Arial', 'bold'); ftext(s, 'MODERN', 24.95, 18.52, .34, .1, W, 'Arial', 'bold', .05); ftext(s, 'Art Gallery   Hifi Vacuum Tube Audio   Furniture', 24.95, 18.1, .15, .09, W, 'Arial', 'normal', .07)
        for u in (2.4, 4.9, 9.4, 12.2, 14.9, 17.9, 20.2, 22.8, 25.6): s.box(u - .24, u + .24, 19.65, 20.13, 0, .05, 'enjps'); s.poly(ell(u, 19.89, .15, .15, 9), .055, B); s.poly(ell(u, 19.89, .08, .08, 7), .06, 'enjps')
        [s.box(.25 + .5 * k, .43 + .5 * k, 20.55, 20.78, 0, .16, 'enjpt', bottom=True) for k in range(56)]
        for u in (3.2, 13.8, 24.): b.bar(s.p(u, 20.9, .3), s.p(u, 21.9, .75), .015, RU, 3); [s.quad([(u, 21.88 - .06 * j, .72), (u + .6, 21.88 - .06 * j, .72), (u + .6, 21.82 - .06 * j, .72), (u, 21.82 - .06 * j, .72)], s.N(), m) for j, m in enumerate(('enjpr', 'enjpq', 'enysg' if False else 'enjpn', 'enjpl', 'enyiv'))]
    s.box(-.05, s.L + .05, 20.78, 21.05, 0, .3, 'enjpt', always=True); s.box(-.05, s.L + .05, T - .1, T + .05, -.3, .12, 'enjpt', always=True)
    w = b.side(*q, 'w'); F(w, 'enjpw', low, T); a, c = 22.2, 30.7; w.face(a, c, g - .1, 18.55, .02, 'enjpm'); w.face(a, c, 18.55, 19.35, .03, 'enjpt')
    if not b.lod:
        ftext(w, 'ORCHIDS - PLANT CARE SERVICE - BONSAI', (a + c) / 2, 18.84, .24, .04, W, 'Arial', 'bold', .06); rnd_ = random.Random(7)
        for k in range(44):
            u, v, l, t = a + .7 + rnd_.random() * (c - a - 1.4), g + .2 + rnd_.random() * 2.9, .8 + rnd_.random() * .8, rnd_.random() * 2.4 + .4; d, n = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
            P = [(u + d[0] * l * x + n[0] * l * y, v + d[1] * l * x + n[1] * l * y) for x, y in ((0, 0), (.35, -.2), (.7, -.14), (1.1, 0), (.7, .14), (.35, .2))]; all(a < p[0] < c and g < p[1] < 18.5 for p in P) and w.poly(ccw3(P), .024 + .0006 * k, ('enjpl', 'enjpn', 'enjpl', 'enjpg')[k % 4])
    shut(b, q, low, T, B, 'ne'); lids(b, q, R, T, B)
# ---------------------------------------------------------------- Ute Car Wash (way/595952053), OyG77ZHLktA 15 to 17 s, DvCjMCfwuxw 1582 to 1590 s. North and west: not seen. The writing on the sign is copied in plain letters.
en('jur', '#7c4030', .9, 'slate', 2., grime=.3); rc('jub', '#5a3b31', '#4c2f27', .3); en('juo', '#b0562a', .7); en('juk', '#b23a2e', .6)
def ute(b):
    b.m = B = 'enjub'; b.small = .3; low, g, R = 12.4, 14.35, 17.75; q = (-1036., 113.4, -1013.1, 122.3); s = b.side(*q, 's'); U = [.4, 6., 11.6, 17.2, 22.5]; y1 = 16.85; b.top(rect(*q), R - .02, 'roof'); shut(b, q, low, R, B, 'new')
    for k, u in enumerate(U): s.face(max(0, u - .4), min(s.L, u + .4), low, y1, 0, B)
    for k, (a, c) in enumerate(zip(U, U[1:])):
        a += .4; c -= .4; d = -.9 if not b.lod else .0
        if k == 1: s.face(a, c, low, g + .7, 0, B); glassy(s, a, c, g + .7, y1, 3, (), ZF, .01)
        else: s.face(a, c, low, y1, d, 'dark'); b.lod or [s.quad([(e, low, d), (e, low, 0), (e, y1, 0), (e, y1, d)], s.N(t, 0, 0), B) for e, t in ((a, 1), (c, -1))]; b.lod or s.quad([(a, g + .02, 0), (c, g + .02, 0), (c, g + .02, d), (a, g + .02, d)], (0, 1, 0), CP_)
    o = 1.0; Q = (q[0] - o, q[1] - .1, q[2], q[3] + o); s.face(0, s.L, y1, R, 0, B)
    b.quad([(Q[0], y1 + .22, Q[3]), (Q[2], y1 + .22, Q[3]), (Q[2], R, q[3]), (q[0], R, q[3])], (0, .7, 1), 'enjur'); b.quad([(Q[0], y1 + .22, Q[1]), (Q[0], y1 + .22, Q[3]), (q[0], R, q[3]), (q[0], R, q[1])], (-1, .7, 0), 'enjur')
    b.quad([(Q[0], y1, Q[3]), (Q[2], y1, Q[3]), (Q[2], y1 + .22, Q[3]), (Q[0], y1 + .22, Q[3])], (0, 0, 1), 'enwhfr'); b.quad([(Q[0], y1, Q[1]), (Q[0], y1, Q[3]), (Q[0], y1 + .22, Q[3]), (Q[0], y1 + .22, Q[1])], (-1, 0, 0), 'enwhfr'); b.lod or b.top([(Q[0], q[3]), (Q[2], q[3]), (Q[2], Q[3]), (Q[0], Q[3])], y1, 'enwhfr', down=True); b.lod or b.top(rect(Q[0], Q[1], q[0], q[3]), y1, 'enwhfr', down=True)
    x, z = -1036.2, 132.6; b.box(x, 11.8, z, .34, 5.4, .34, RD_)
    def f(w, o):
        m = w.L / 2; [ftext(w, t, m, y, h, o, c, 'Arial', 'bold', .05) for t, y, h, c in (('UTE', 20.15, .72, 'enjuk'), ('CAR', 19.35, .5, 'ensblk'), ('WASH', 18.7, .5, 'ensblk'), ('ON BROADWAY', 18.38, .15, 'enjuk'))]
        C = [(m - .8, 17.65), (m + .8, 17.65), (m + .8, 17.9), (m + .42, 17.95), (m + .25, 18.15), (m - .3, 18.15), (m - .48, 17.95), (m - .8, 17.9)]; w.poly(ccw3(C), o, 'enjuk'); [w.poly(ell(m + s * .48, 17.66, .13, .13, 8), o + .01, 'ensblk') for s in (-1, 1)]
        H = [(-.35, 0), (.2, 0), (.25, .3), (.5, .42), (.42, .6), (.52, .8), (.35, 1.15), (.05, 1.3), (-.35, 1.2), (-.55, .8), (-.5, .35)]; w.poly(ccw3([(m + u, 21.1 + v) for u, v in H]), o - .02, 'enjuo'); w.poly(ccw3([(m - .55, 22.0), (m + .42, 22.05), (m + .38, 22.2), (m - .56, 22.15)]), o - .01, 'enwhfr')
    cab(b, (x, z - 1.1), (x, z + 1.1), 17.2, 21.1, .4, 'enwhfr', RD_, f, .07)
# ---------------------------------------------------------------- 243 to 247 East: Jitterbug Antiques, Abyss, D'Anlii Tailoring (way/595951110), OyG77ZHLktA 32 to 46 s. North and west: not seen.
en('jaf', '#8f8b93', .6, grime=.2); en('jaw', '#4a4b4e', .95, 'none', 3., course=.2, block=.4, joint=.012, js=.6, grime=.25); en('jak', '#17181a', .9); en('jap', '#8d8c88', .85, 'concrete', 3., grime=.3); en('jab', '#8a6a2c', .45, 'metal', 2.); en('jag', '#1f2a24', .7); en('jal', '#9d9c99', .9); en('jah', '#1c1b1c', .9); en('jas', '#c9c7c2', .9); en('jac', '#b08a8a', .9); en('jar', '#a02a26', .6)
def jitter(b):
    b.m = W = 'enjaw'; b.small = .35; low, g, R, T = 11., 12.65, 16.4, 16.9; q = (-1178., 112.8, -1159.1, 132.); s = b.side(*q, 's'); L = s.L; yb = 15.55; WT, K, PR = 'enwhfr', 'enjak', 'enjap'
    s.face(0, L, yb, T, 0, 'enjaf'); b.lod or [s.box(k * 1.18 - .015, k * 1.18 + .015, yb, T, 0, .012, RD_, bottom=False) for k in range(1, 16)]; s.box(-.03, L + .03, T - .06, T + .06, -.3, .06, 'enjaf', always=True)
    BY = [(.5, 3.6, 2, 'enjag'), (4.7, 8.0, 2, 'enjag'), (8.9, 10.5, 1, 'enjak'), (11.5, 13.3, 1, 'enjak'), (14.2, 16.0, 1, 'enjak'), (17.1, 18.5, 1, 'enjak')]; u = 0.
    for a, c, n, m in BY + [(L, L, 0, 0)]:
        s.face(u, a, low, yb, 0, PR)
        if n: s.face(a, c, low, g + .55, 0, m); glassy(s, a, c, g + .55, yb, n, (), KF, .01); u = c
    if not b.lod:
        for u in (4.15, 11.0, 16.55): s.face(u - .5, u + .5, g - .1, yb, .015, 'dark'); door(s, u, g + .05, 1, .9, 2.1, .02, KF)
        [s.box(16.12 + .13 * k, 16.15 + .13 * k, g + .1, 14.9, .12, .15, 'enjab', bottom=False) for k in range(8)]; [s.box(16.05, 17.1, y, y + .04, .12, .15, 'enjab', bottom=False) for y in (g + .15, 14.85)]
        ftext(s, 'JITTERBUG ANTIQUES', 2.05, 14.7, .24, .1, 'enjar', 'Arial', 'bold', .06) if False else ftext(s, 'JITTERBUG', 2.05, 14.05, .3, .1, 'enjar', 'Arial', 'bold', .06); ftext(s, 'ANTIQUES & COLLECTIBLES', 2.05, 13.8, .16, .1, 'enjar', 'Arial', 'bold', .07); ftext(s, 'BUY & SELL', 6.35, 14.1, .24, .1, 'enjar', 'Arial', 'bold', .06); ftext(s, 'LIONEL TRAINS', 6.35, 13.85, .18, .1, 'enjar', 'Arial', 'bold', .07); ftext(s, 'Antiques', 6.35, 13.4, .24, .1, 'redglow', 'Brush Script MT', 'normal', .06)
    for a, c, t in ((.15, 8.35, 0), (8.45, 13.6, 1), (13.7, 18.75, 2)):
        wing(s, a, c, 14.95, 15.75, 1.25, K, .42)
        if b.lod: continue
        m = (a + c) / 2
        if t == 0: ftext(s, 'JITTERBUG ANTIQUES', m, 14.63, .27, 1.262, WT, 'Arial', 'bold', .05)
        if t == 1: ftext(s, 'ABYSS', m, 14.72, .2, 1.262, WT, 'Arial', 'bold', .06); ftext(s, 'fine jewelry & body piercing', m, 14.57, .12, 1.262, WT, 'Arial', 'normal', .08)
        if t == 2: ftext(s, "D'Anlii", m - .8, 14.64, .28, 1.262, WT, 'Brush Script MT', 'normal', .05); ftext(s, 'Tailoring', m + .9, 14.66, .2, 1.262, WT, 'Georgia', 'normal', .06)
    e = b.side(*q, 'e'); F(e, W, low, T); LG, HR, SK = 'enjal', 'enjah', 'enjas'
    # the woman of the mural: shoulders and top, neck, face, rolled hair, lace wheels at her feet
    P = lambda L_, o, m: e.poly(ccw3([(6.6 + u * 1.0, g + v) for u, v in L_]), o, m)
    P([(-2.3, .5), (2.4, .5), (2.1, 1.5), (1.1, 1.95), (-1.0, 1.95), (-2.0, 1.45)], .012, 'enjac'); P([(-.42, 1.8), (.45, 1.8), (.36, 2.5), (-.34, 2.5)], .016, LG); P([(-.75, 2.35), (.9, 2.3), (1.15, 2.9), (1.0, 3.6), (.45, 4.0), (-.35, 3.98), (-.95, 3.55), (-1.05, 2.9)], .018, HR); e.poly(ell(6.62, g + 2.92, .52, .66, 14), .022, SK)
    if not b.lod:
        e.poly(ell(6.35, g + 3.62, .62, .3, 12), .026, HR); e.poly(ell(7.0, g + 3.68, .5, .27, 12), .027, 'enjaw'); [e.poly(ell(6.62 + d, g + 3.0, .11, .05, 7), .026, HR) for d in (-.2, .22)]; e.poly(ell(6.64, g + 2.55, .14, .045, 7), .026, HR); P([(-2.9, 1.2), (-2.2, 1.45), (-2.0, .5), (-2.6, .5)], .02, LG); P([(2.2, 1.45), (2.95, 1.15), (2.7, .5), (2.1, .5)], .02, LG)
        for u, r in ((3.6, .75), (5.1, .55), (8.2, .6), (9.8, .8), (12.4, .7)):
            for j, (k, m) in enumerate(((1., LG), (.82, W), (.66, LG), (.4, W), (.24, LG))): e.poly([(x, max(y, g + .05)) for x, y in ell(u, g + .5, r * k, r * k, 14)], .014 + .003 * j, m)
    shut(b, q, low, T, PR, 'nw'); lids(b, q, R, T, PR)
# ---------------------------------------------------------------- 235 to 241 East, City Barbers and neighbours (way/595951166): the cream front with its moulding and dark awning; the upper windows were not in any film. North and west: not seen.
en('jcf', '#a89c82', .85, 'plaster', 3., grime=.35); en('jcm', '#c4bda9', .75, grime=.3)
def front235(b):
    b.m = W = 'enjcf'; b.small = .35; low, g, R, T = 10.5, 12.1, 18.1, 18.45; q = (-1191., 121.2, -1178.6, 131.8); s = b.side(*q, 's'); L = s.L; F(s, W, low, T); M = 'enjcm'
    s.box(-.05, L + .05, T - .35, T + .08, -.25, .22, M, always=True); s.box(0, L, 15.6, 15.85, 0, .1, M, always=True)
    for a, c in ((.5, 3.6), (4.6, 7.8), (8.8, 11.9)): s.face(a, c, g + .1, g + .5, .012, M); glassy(s, a, c, g + .5, 14.95, 2, (), KF, .015); wing(s, a - .15, c + .15, 14.55, 15.4, .95, 'enjak', .22)
    if not b.lod: s.box(8.15, 8.27, 13.4, 14.2, .05, .17, 'enwhfr'); [s.box(8.14, 8.28, 13.45 + .2 * k, 13.54 + .2 * k, .04, .18, 'enjar') for k in range(4)]
    shut(b, q, low, T, W, 'new'); lids(b, q, R, T, W)
# ---------------------------------------------------------------- Henries Dry Cleaners, 223 East (way/595951409), DvCjMCfwuxw 1564 to 1566 s. The foot of the front, north and west: not seen.
en('jhp', '#8a8171', .92, 'plaster', 3., grime=.35); en('jhd', '#2c2b2a', .6)
def henries(b):
    b.m = W = 'enjhp'; b.small = .35; low = 10.4; a, m, c, z0, z1 = -1220., -1209.6, -1197., 111., 130.4
    P1 = [(a, z0), (m, z0), (m, z1), (a + 3.4, z1), (a, z1 - 3.4)]; P2 = rect(m, z0, c, z1); flat(b, cw(P1), 15.2, 15.6, W, 'roofwhite', .25); flat(b, P2, 16., 16.4, W, 'roofwhite', .25); [F(w, W, low, 15.6) for w in b.walls(cw(P1)) if abs(w.p(0, 0, 0)[0] - m) + abs(w.p(w.L, 0, 0)[0] - m) > .1]; shut(b, (m, z0, c, z1), low, 16.4, W, 'nesw')
    s = b.side(m, z0, c, z1, 's'); lays(s, [(u, 14.7, .9, .6, 1, 1) for u in (2.2, 4.9, 7.6, 10.3)], .02)
    v = b.wall((a + 3.4, z1), (a, z1 - 3.4)); v = v if v.N()[2] > 0 else b.wall((a, z1 - 3.4), (a + 3.4, z1)); S = b.side(a + 3.4, z0, m, z1, 's'); S.box(.15, S.L - .25, 14.3, 15.1, 0, .08, 'enjhd', always=True); b.lod or ftext(S, 'DRY CLEANERS', S.L / 2, 14.55, .42, .09, 'enwhfr', 'Arial', 'bold', .05)
# ---------------------------------------------------------------- 251 East, flats behind three wine-red porches (way/595952013), OyG77ZHLktA 28 to 31 s. North and west: not seen.
en('jfw', '#451a1f', .75, grime=.2); rc('jfb', '#54382f', '#472e27', .3, .35); en('jfo', '#74594a', .95, 'stone', 1.6, grime=.35); en('jfk', '#1b1b1c', .5)
def flats251(b):
    b.m = B = 'enjfb'; V, O_, W, K = 'enjfw', 'enjfo', 'enwhfr', 'enjfk'; b.small = .35; low, g, R, T = 11., 12.7, 24.2, 24.75; x0, x1, z0, zf, zs = -1154., -1141.5, 101.2, 128.7, 132.; FY = (14.3, 17.55, 20.8); top = 23.95; q = (x0, z0, x1, zf)
    lids(b, q, R, T, B); shut(b, q, low, T, B, 'nw'); s = b.side(*q, 's'); F(s, B, low, T); lays(s, [(u, y + .75, 1.5, 1.6, 2, 2) for y in FY for u in (3.0, 9.5)], .02, None); b.lod or [door(s, 6.25, y + .05, 1, 1.0, 2.2, .02, W) for y in FY]
    # the porch: orange stone feet, decks with a white line, square posts, iron rails, parapet with three round holes
    p = (x0, zf, x1, zs); v = b.side(*p, 's'); L = v.L; U = (.3, 4.25, 8.25, L - .3); [F(b.side(*p, d), O_, low, FY[0]) for d in 'esw']
    for y in FY[1:] + (top,): b.box((x0 + x1) / 2, y - .45, (zf + zs) / 2 + .1, x1 - x0 + .3, .45, zs - zf + .3, V, V, ) if b.lod else [X.box(-.15 if d == 's' else -.0, X.L + .15, y - .45, y, -.2, .15, V) for d in 'esw' for X in (b.side(*p, d),)]
    for k, y in enumerate(FY):
        b.top(rect(*p), y, 'enwedk') if k == 0 or not b.lod else None; n = (FY + (top,))[k + 1] - .45
        if not b.lod: k and b.top(rect(*p), y - .3, V, down=True); [v.box(u - .2, u + .2, y, n, -.42, -.02, V) for u in U]; [v.box(a + .2, c - .2, h, h + .05, -.24, -.2, K) for a, c in zip(U, U[1:]) for h in (y + .1, y + .9)]; [v.box(a + .2 + (c - a - .4) * j / 24, a + .215 + (c - a - .4) * j / 24, y + .1, y + .9, -.23, -.21, K, bottom=False) for a, c in zip(U, U[1:]) for j in range(1, 24)]
        else: [v.box(u - .2, u + .2, y, n, -.42, -.02, V, always=True) for u in U]
        if k: v.box(-.18, L + .18, y - .08, y - .02, 0, .18, W, always=True)
        for d in 'ew':
            X = b.side(*p, d)
            if not b.lod: [X.box(.3, X.L - .1, h, h + .05, -.24, -.2, K) for h in (y + .1, y + .9)]; [X.box(.3 + .16 * j, .315 + .16 * j, y + .1, y + .9, -.23, -.21, K, bottom=False) for j in range(1, 18)]
    b.lod or b.top(rect(*p), top - .4, V, down=True); wing(v, .15, L - .15, 22.9, top - .45, .75, K, .3); v.box(-.3, L + .3, top - .05, top + .15, -.3, .45, V, always=True)
    C = [ell(L / 2 + d, 24.7, .2, .2, 12) for d in (-.9, 0., .9)]; v.poly([(0, top), (L, top), (L, 25.2), (0, 25.2)], 0, V, () if b.lod else C); b.lod or [v.quad([(*A[k], .02), (*A[(k + 1) % 12], .02), (*E[(k + 1) % 12], .02), (*E[k], .02)], v.N(), W) for d in (-.9, 0., .9) for A, E in ((ell(L / 2 + d, 24.7, .3, .3, 12), ell(L / 2 + d, 24.7, .2, .2, 12)),) for k in range(12)]
    v.poly([(0, top), (0, 25.2), (L, 25.2), (L, top)], -.15, V) if False else v.quad([(L, top, -.15), (0, top, -.15), (0, 25.2, -.15), (L, 25.2, -.15)], v.N(0, 0, -1), V) if b.lod else None; [F(b.side(*p, d), V, top, 25.2) for d in 'ew']; b.top(rect(*p), top + .01, 'roof'); v.box(-.05, L + .05, 25.2, 25.3, -.2, .08, V, always=True)
    # east wall: wine-red banded end piece, white sashes under low arches, two stacks of white bays, the fire escape, orange stone foot
    e = b.side(*q, 'e'); EL = e.L; F(e, B, 14.3, T); e.box(0, EL, low, 14.3, 0, .06, O_, always=True)
    if not b.lod: [e.box(0, 2.6, 14.6 + .62 * k, 14.95 + .62 * k, 0, .035, V, bottom=False) for k in range(16)]; [e.face(u - .5, u + .5, 13.2, 13.95, .07, 'dark', G1(1., .75, 2, 1, WH), 1, 1) for u in (4.4, 10.6, 13.4, 17.4, 24.6)]
    SM = [(u, y + .85, .85, 1.6, 1, 2) for y in FY for u in (3.9, 9.6, 11.4, 13.2, 19.8, 25.4)]; lays(e, SM, .02, W if False else None, None if b.lod else W); b.lod or [e.poly([(u - .5, y + h), (u + .5, y + h), (u + .32, y + h + .2), (u, y + h + .27), (u - .32, y + h + .2)], .02, 'enjfo' if False else 'enjpt') for u, y, a, h, _, _ in SM]
    for u in (6.8, 22.6):
        for y in FY:
            e.box(u - 1.15, u + 1.15, y + .3, y + 2.75, 0, .65, W, always=True); e.face(u - .95, u + .95, y + .95, y + 2.5, .66, 'dark', G1(1.9, 1.55, 3, 2, WH, fw=.1, lit=.45), 1, 1)
        b.lod or [e.box(u - 1.15, u + 1.15, y - .5, y + .3, 0, .55, B) for y in FY[1:]]
    if not b.lod:
        u0, u1 = 15.6, 18.6
        for y in FY[1:]: e.box(u0, u1, y + .1, y + .16, 0, 1.0, K); [e.box(u0, u1, y + h, y + h + .04, .96, 1., K, bottom=False) for h in (.6, 1.05)]; [e.box(u0 + .5 * j, u0 + .5 * j + .025, y + .1, y + 1.05, .97, .995, K, bottom=False) for j in range(7)]
        [b.bar(e.p(16.0, FY[1] + .1, o), e.p(18.1, FY[2] + .1, o), .03, K, 3) for o in (.35, .8)]; [b.bar(e.p(16.4 + d, 14.9, .85), e.p(16.4 + d, FY[1] + 1., .85), .02, K, 3) for d in (0., .4)]; [e.box(16.4, 16.8, 15.2 + .33 * j, 15.22 + .33 * j, .84, .86, K) for j in range(8)]; door(e, 20.9, g + .1, 1, 1., 2.1, .07, ZF)
# ---------------------------------------------------------------- the cup and its birds, the public sculpture in the tapered island of 300 South, OyG77ZHLktA 20 to 24 s (plain shapes; its height is an estimate)
en('jkw', '#c9cac8', .4); en('jkb', '#5f93b4', .5); en('jkc', '#2f86a0', .5); en('jkr', '#9c3a34', .5)
def birds(b):
    x, z, g = -1103., 157., 12.9; b.m = 'enjkw'; b.small = .2; n = 6 if b.lod else 16; b.box(x, g - 2., z, .9, 2.25, .9, CP_); b.bar((x, g, z), (x, g + 3.3, z), .09, 'enjfk', 4 if b.lod else 7); y = g + 3.3
    b.lathe(x, z, [(.12, y), (.5, y + .04), (1.05, y + .2), (1.05, y + .24), (.45, y + .1)], 'enjkw', n); b.lathe(x, z, [(.28, y + .1), (.34, y + .2), (.66, y + .5), (.8, y + 1.0), (.82, y + 1.15), (.74, y + 1.15), (.7, y + 1.)], 'enjkw', n); b.top(circle(x, z, .72, n), y + 1.02, 'enjkw')
    if not b.lod: A = [(.76, .95), (1.12, .98), (1.22, .75), (1.08, .5), (.68, .48)]; [b.bar((x + p, y + v, z), (x + r, y + w, z), .05, 'enjkw', 5) for (p, v), (r, w) in zip(A, A[1:])]
    for s, dx, dz, yy in ((1, -.55, .1, y + 1.55), (-1, .5, -.15, y + 1.95)):
        c = (x + dx, yy, z + dz); b.bar((c[0], y + 1.05, c[2]), (c[0], yy, c[2]), .025, 'enjfk', 3)
        R_ = [(0., .0), (.13, .12), (.2, .32), (.2, .5), (.14, .72), (.15, .85), (.1, 1.0), (.0, 1.06)]; k = 3 if b.lod else 8; ring_ = [[(c[0] + s * (t - .5) * 1.0, c[1] + r * math.sin(2 * math.pi * j / k) + (t - .5) * .5, c[2] + r * math.cos(2 * math.pi * j / k)) for j in range(k)] for r, t in R_]
        for P0, P1 in zip(ring_, ring_[1:]):
            for j in range(k): a_ = 2 * math.pi * (j + .5) / k; Q_ = [P0[j], P0[(j + 1) % k], P1[(j + 1) % k], P1[j]]; b.quad(Q_, (0, math.sin(a_), math.cos(a_)), 'enjkb')
        T_ = (c[0] - s * .5, c[1] - .25, c[2])
        for m, W2 in (('enjkb', [(T_[0], T_[1], T_[2] - .04), (T_[0], T_[1], T_[2] + .04), (T_[0] - s * .55, T_[1] - .1, T_[2] + .2), (T_[0] - s * .55, T_[1] - .1, T_[2] - .2)]),): [b.quad(W2 if h > 0 else W2[::-1], (0, h, 0), m) for h in (1, -1)]
        for t in (-1, 1):
            Q_ = [(c[0] + s * .2, c[1] + .15, c[2] + t * .15), (c[0] - s * .25, c[1] - .02, c[2] + t * .15), (c[0] - s * .45, c[1] + .55, c[2] + t * .95), (c[0] - s * .1, c[1] + .65, c[2] + t * .95)]; [b.quad(Q_ if h > 0 else Q_[::-1], (0, h, 0), 'enjkc') for h in (1, -1)]
            Z_ = [(c[0] + s * .1, c[1] + .24, c[2] + t * .32), (c[0] - s * .2, c[1] + .12, c[2] + t * .32), (c[0] - s * .28, c[1] + .34, c[2] + t * .6), (c[0] + s * .0, c[1] + .44, c[2] + t * .6)]; b.lod or b.quad(Z_, (0, 1, 0), 'enjkr')
        q_ = ring_[-1][0]; b.lod or b.bar((q_[0] - s * .02, q_[1], c[2]), (q_[0] + s * .16, q_[1] - .02, c[2]), .03, 'enjab', 3)
# ---------------------------------------------------------------- Wells Fargo, 381 East (ways 595951729 and 1116077508), OyG77ZHLktA 1 s in the distance, DvCjMCfwuxw 1612 to 1617 s. North and west: not seen; the number of fields on the east side is an estimate.
rc('jwb', '#7d5f54', '#6f5349', .25, .25); en('jwc', '#b5ab98', .85, grime=.3); en('jwy', '#c79a26', .5); en('jws', '#1c1d1e', .8)
def wells(b):
    b.m = B = 'enjwb'; C, D = 'enjwc', 'enjws'; b.small = .4; low, g, R, T = 14.6, 16.6, 25.0, 25.35; q = (-860.4, 81.2, -833.6, 131.2); lids(b, q, R, T, C); units(b, [(-846., 104., 11., 2.6, 27.), (-843.5, 113., 2.2, 2.6, 26.6), (-848., 118., 2.4, 2.4, 26.2), (-844.5, 124., 2.8, 2.8, 26.8)], R)
    for d, n in (('s', 4), ('e', 7), ('n', 0), ('w', 0)):
        w = b.side(*q, d); L = w.L; P = [.55 + (L - 1.1) * k / n for k in range(n + 1)] if n else [.55, L - .55]
        w.face(0, L, 23.95, T, 0, C); w.face(0, L, 20.0, 21.35, 0, C)
        if not n: w.face(0, L, 21.35, 23.95, 0, C); w.face(0, L, low, 20.0, 0, B)
        for a, c in zip(P, P[1:]) if n else ():
            a += .55; c -= .55; o = -.45 if not b.lod else .0; k = 6; w.face(a, c, 21.35, 23.95, o, 'dark', G1((c - a) / k, 2.6, 1, 1, ZF and BK, fw=.09, lit=.4, glass=SG), k, 1)
            if not b.lod: w.quad([(a, 21.35, 0), (c, 21.35, 0), (c, 21.35, o), (a, 21.35, o)], (0, 1, 0), C); w.quad([(a, 23.95, o), (c, 23.95, o), (c, 23.95, 0), (a, 23.95, 0)], (0, -1, 0), C); [w.box(a + (c - a) * j / k - .06, a + (c - a) * j / k + .06, 21.35, 23.95, o, -.05, D, bottom=False) for j in range(1, k)]
            open_ = d == 's' and a < 13; o2 = (-3. if open_ else -1.2) if not b.lod else 0.; w.face(a, c, low, 20.0, o2, D if open_ else 'dark', None if open_ else G1((c - a) / 3, 3.4, 1, 1, BK, fw=.07, lit=.5, glass=SG), 1 if open_ else 3, 1)
            if not b.lod: w.quad([(a, g, 0), (c, g, 0), (c, g, o2), (a, g, o2)], (0, 1, 0), CP_); w.quad([(a, 20., o2), (c, 20., o2), (c, 20., 0), (a, 20., 0)], (0, -1, 0), C); [w.quad([(e, low, o2), (e, low, 0), (e, 20., 0), (e, 20., o2)], w.N(t, 0, 0), B) for e, t in ((a, 1), (c, -1))]
        for u in P: w.box(u - .55, u + .55, low, 26.0, -.55, .12, B, always=True)
    if not b.lod:
        for d in 'se':
            w = b.side(*q, d); u = w.L - 1.7 if d == 's' else 2.2; w.box(u - 1.5, u + 1.5, 23.65, 25.55, .12, .2, B); [ltr(w, t, u, y, .72, .2, .1, 'enjwy', None, 'Rockwell', 'bold', tol=.04, fit=2.6) for t, y in (('WELLS', 24.7), ('FARGO', 23.85))]
# ---------------------------------------------------------------- Burt Brothers Tire & Service, the old Firestone station, 204 East (way/595951362), OjzSDbX0YUs 312 to 348 s, DvCjMCfwuxw 1552 s. South and east: not seen; the insides of the bays are plain dark.
en('kbw', '#b9bab7', .55, grime=.2); en('kbr', '#8e1f1c', .5); en('kbg', '#8f918f', .85, 'concrete', 3., grime=.3); en('kby', '#c9a227', .5); en('kbb', '#1b2a55', .5); en('kbk', '#161719', .5); en('kbd', '#7e8283', .6, 'metal', 2., course=.45)
def burt(b):
    b.m = W = 'enkbw'; RD, BKK = 'enkbr', 'enkbk'; b.small = .35; low, g, R, T, S = 9.3, 11.05, 17.35, 17.6, 16.25; x0, z0, x1, z1 = -1277., 172.2, -1231., 210.; bx, bz = -1273.4, 183.2
    # the free roof: soffit, white fascia all round, four round posts red below and white above
    b.top(rect(x0, z0, x1, z1), R, 'roofwhite'); b.parapet(rect(x0, z0, x1, z1), R, T - R, .25, W)
    for d in 'nesw': w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, S, T, 0, W); d in 'nw' and w.box(-.04, w.L + .04, T - .1, T + .04, -.3, .06, W, always=True)
    b.lod or b.top(rect(x0, z0, x1, bz), S, W, down=True); b.lod or b.top(rect(x0, bz, bx, z1), S, W, down=True)
    for x in (-1275.3, -1262., -1248., -1235.): [b.bar((x, p, z0 + .7), (x, q, z0 + .7), .13, m, 4 if b.lod else 8) for p, q, m in ((low, 12.85, RD), (12.85, S, W))]
    # the station behind it: tall white-framed office at the corner, red band under the soffit, bays with roller doors
    c = 3.2; BP = [(bx + c, bz), (x1, bz), (x1, z1), (bx, z1), (bx, bz + c)]; Y = 15.25
    n = b.side(bx + c, bz, x1, z1, 'n'); L = n.L; w = b.side(bx, bz + c, x1, z1, 'w'); v = b.wall((bx + c, bz), (bx, bz + c)); v = v if v.N()[0] < 0 else b.wall((bx, bz + c), (bx + c, bz)); GS = dict(lit=.55, glass=(.18, .21, .22))
    def office(X, a, e, k): X.face(a, e, low, g + .55, 0, 'enkbg'); glassy(X, a, e, g + .55, Y, k, (.68,), 'enwhfr', .01, **GS); X.face(a, e, Y, S, 0, RD)
    office(v, 0, v.L, 3); office(n, L - 7.2, L, 5); office(w, 0, 9.5, 7); w.face(9.5, w.L, low, S, 0, W); F(b.side(bx, bz, x1, z1, 's'), W, low, S); F(b.side(bx, bz, x1, z1, 'e'), W, low, S)
    D = [(.8 + 6.2 * k, 6.2 + 6.2 * k) for k in range(5)]; u = 0.
    for k, (a, e) in enumerate(D + [(L - 7.2, L - 7.2)]):
        n.face(u, a, low, S, 0, W); u = e
        if k > 4: continue
        n.face(a, e, 15., S, 0, W); dp = 0. if b.lod else -.35
        if k in (1, 3): n.face(a, e, low, 15., dp if b.lod else -2.6, 'dark'); b.lod or (n.quad([(a, g, 0), (e, g, 0), (e, g, -2.6), (a, g, -2.6)], (0, 1, 0), 'enkbg'), n.quad([(a, 15., -2.6), (e, 15., -2.6), (e, 15., 0), (a, 15., 0)], (0, -1, 0), W), [n.quad([(q, low, -2.6), (q, low, 0), (q, 15., 0), (q, 15., -2.6)], n.N(t, 0, 0), W) for q, t in ((a, 1), (e, -1))])
        else: n.face(a, e, low, 15., dp, 'enkbd'); b.lod or n.face(a + .3, e - .3, 13., 13.55, dp + .02, 'dark', G1(1.2, .55, 1, 1, WH), 4, 1)
    # letters on the fascia, all seen from 300 South: from the corner to the east
    if not b.lod:
        f = b.side(x0, z0, x1, z1, 'n'); U = lambda x: x1 - x; ltr(f, 'B', U(-1253.4), 16.55, .72, 0, .06, RD, None, 'Arial Black', 'normal'); ltr(f, 'RIDGESTONE', U(-1257.7), 16.55, .72, 0, .06, BKK, None, 'Arial Black', 'normal', tol=.03, fit=6.6)
        ltr(f, 'GOODYEAR', U(-1247.), 16.6, .62, 0, .06, 'enkbb', None, 'Arial', 'bold', tol=.03, fit=4.6); f.poly(ell(U(-1241.), 16.92, 1.25, .5, 18), .03, 'enkby'); ftext(f, 'TIRE &', U(-1241.), 16.97, .3, .04, 'enkbb', 'Arial', 'bold', .05); ftext(f, 'SERVICE', U(-1241.), 16.62, .28, .04, 'enkbb', 'Arial', 'bold', .05)
        ftext(f, 'QUICK CARE', U(-1235.4), 16.95, .42, .03, RD, 'Arial', 'bold', .05); ftext(f, 'by BURT BROTHERS', U(-1235.4), 16.62, .2, .03, RD, 'Arial', 'bold', .06)
    # the ribbed corner block with its slanted red panels
    q = (x0 - .35, z0 - .35, x0 + 9.6, z0 + 6.6); t0, t1 = S - .15, 18.35
    for d in 'nw':
        X = b.side(*q, d); X.face(0, X.L, t0, t1, 0, W); b.lod or [X.box(0, X.L, y, y + .07, 0, .06, W) for y in (t0, t0 + .28, t1 - .36, t1 - .1)]; far = d == 'w'
        a, e = (.5, X.L - .3) if far else (.3, X.L - .5); sl = .35; X.poly([(a, t0 + .3), (e - sl, t0 + .3), (e, t1 + .3), (a + sl, t1 + .3)], .13, RD); b.lod or X.edge([(a, t0 + .3), (e - sl, t0 + .3), (e, t1 + .3), (a + sl, t1 + .3)], 0, .13, RD); m = (a + e) / 2
        if not b.lod: ftext(X, 'BURT BROTHERS', m, t0 + 1.35, .62 if not far else .42, .14, 'enwhfr', 'Arial Black', 'normal', .04); ftext(X, 'TIRE & SERVICE', m, t0 + .7, .44 if not far else .3, .14, 'enwhfr', 'Arial', 'bold', .05)
    b.top(rect(*q), t1, W); F(b.side(*q, 'e'), W, T, t1); F(b.side(*q, 's'), W, T, t1)
    # the upright sign that goes through the canopy
    x, za, zb = -1250., 170.95, 172.95; b.box(x, S - .6, (za + zb) / 2, .3, .6, .3, W)
    def fs(X, o):
        m = X.L / 2; [X.box(p, p + .05, 15.75, 24.75, 0, o, W) for p in (.16, X.L - .21)]
        for i, ch in enumerate('Firestone'): ltr(X, ch, m, 23.6 - .97 * i, .8, o, .03, 'enwhfr', None, 'Old English Text MT', 'normal', tol=.03)
    cab(b, (x, za), (x, zb), 15.5, 25., .5, RD, W, fs, .07)
# ---------------------------------------------------------------- Broadway Tower Condominiums, 230 East (ways 595951370 and 1527724941 to 1527724945): the west side from Xnatedawgx's photo, the street side from OjzSDbX0YUs 349 to 353 s. South: not seen; on the east side only the kind of balcony is known, not the count.
rc('ktb', '#5a5047', '#4e453d', .25, .2); en('ktc', '#8b887f', .9, 'concrete', 3., grime=.3); en('ktd', '#26282a', .6); en('ktr', '#85827a', .7); en('ktp', '#7f7a70', .95, 'stone', 2., grime=.35)
def btower(b):
    b.m = B = 'enktb'; C, D, RL = 'enktc', 'enktd', 'enktr'; b.small = .4; low, g, T, R = 9.3, 11.3, 42.3, 41.9; O = [(-1221.5, 172.), (-1212., 172.), (-1212., 177.), (-1205., 177.), (-1205., 186.), (-1195.5, 186.), (-1195.5, 223.), (-1221.5, 223.)]; nF = 10; Y = [15.7 + 2.62 * k for k in range(nF)]
    b.top(cw(O), R, 'roofwhite'); b.parapet(cw(O), R, T - R, .3, B); shut(b, (-1212., 185., -1203., 192.), R, 47.5, B); b.top(rect(-1212., 185., -1203., 192.), 47.5, 'roof')
    L1, L2 = (-1212., 172., -1205., 177.), (-1205., 172., -1198., 186.); b.top(rect(*L1), 39.5, 'roofwhite'); b.top(rect(*L2), 34.3, 'roofwhite')
    def col(w, a, c, kind, m=B):
        """One upright stack of openings: a recessed strip with dark glass, slabs and pale rails, or white-framed windows."""
        if kind == 'w': w.face(a, c, Y[0] + .1, Y[-1] + 2.2, .02, 'dark', G1((c - a) / 2, 2.62, 1, 1, (.2, .16, .13), fw=.5, lit=.4), 2, nF) if b.lod else [w.face(a, c, y + .55, y + 2.05, .02, 'dark', G1(c - a, 1.5, max(1, round((c - a) / 1.1)), 1, WH, lit=.45, glass=SG), 1, 1) for y in Y]; return
        dp = 0. if b.lod else -1.1; y0, y1 = Y[0], Y[-1] + 2.3; w.face(a, c, y0, y1, dp + .015, 'dark', G1((c - a) / 2, 2.62, 1, 1, ((.2, .19, .17) if b.lod else WH if kind == 'W' else BK), fw=.45 if b.lod else .09, lit=.45, glass=SG), 2, nF)
        if b.lod: [w.face(a, c, y - .1, y + .85, .05, RL if m == B else m) for y in Y[::2]] if False else None; return
        [w.quad([(e, y0, dp), (e, y0, 0), (e, y1, 0), (e, y1, dp)], w.N(t, 0, 0), m) for e, t in ((a, 1), (c, -1))]
        for y in Y: w.box(a, c, y - .16, y, dp, .04, C, bottom=True); w.box(a, c, y + .12, y + .95, -.05, .03, RL if m == B else m, top=None)
    def side_(w, L_, m, v0):
        u = 0.; y0, y1 = Y[0], Y[-1] + 2.3; w.face(0, w.L, v0, y0, 0, m); w.face(0, w.L, y1, T, 0, m)
        for a, c, k in [q for q in L_ if q[2] != 'w']: w.face(u, a, y0, y1, 0, m); u = c; col(w, a, c, k)
        w.face(u, w.L, y0, y1, 0, m); [col(w, a, c, k) for a, c, k in L_ if k == 'w']; b.lod or [w.box(0, w.L, y - .2, y - .12, 0, .02, C, bottom=False) for y in Y[1:]] if False else None
    side_(b.side(-1221.5, 172., -1195.5, 223., 'w'), [(.4, 3.4, 'b'), (10.6, 15.4, 'W'), (16.8, 18.2, 'b'), (21.4, 24.6, 'w'), (27.1, 31.9, 'W'), (34.8, 36.2, 'b'), (39.6, 44.4, 'W'), (46.6, 49.6, 'w')], B, low)
    side_(b.side(-1221.5, 186., -1195.5, 223., 'e'), [(2.5, 8.5, 'b'), (11., 17., 'b'), (19.5, 25.5, 'b'), (28., 34., 'b')], B, low); F(b.side(-1221.5, 172., -1195.5, 223., 's'), B, low, T)
    # north: grey concrete, three steps
    def nw_(q, u, top, y0=15.6):
        w = b.side(*q, 'n'); F(w, C, low, top); L = w.L
        for y in Y:
            if y + 2.3 < top: w.face(.5, L * .48, y + .1, y + 2.25, .02, 'dark', G1(L * .24, 2.15, 1, 1, WH, lit=.4, glass=SG), 2, 1); w.box(.4, L * .5, y - .12, y + .9, 0, .3, C, always=not b.lod or y < 40.) if not b.lod else None; w.face(L * .6, L - .7, y + .55, y + 2.0, .02, 'dark', G1(L * .4 - .7, 1.45, 2, 1, WH, lit=.45, glass=SG), 1, 1)
    nw_((-1221.5, 172., -1212., 223.), 0, T); nw_((-1212., 172., -1205., 223.), 0, 39.5); nw_((-1205., 172., -1198., 223.), 0, 34.3); w = b.side(-1212., 177., -1205., 223., 'n'); w.face(0, w.L, 39.5, T, 0, C); w = b.side(-1205., 186., -1195.5, 223., 'n'); w.face(0, w.L, 34.3, T, 0, C); w.face(0, 2.5, low, 34.3, 0, C)
    for q, y0, y1 in (((-1212., 172., -1205., 177.), 39.5, 39.5), ((-1205., 172., -1198., 186.), low, 34.3)): w = b.side(*q, 'e'); w.face(0, w.L, y0 if y0 < y1 else low, y1, 0, B)
    w = b.wall((-1205., 177.), (-1205., 186.)); w = w if w.N()[0] > 0 else b.wall((-1205., 186.), (-1205., 177.)); w.face(0, w.L, 34.3, T, 0, B); w = b.wall((-1212., 172.), (-1212., 177.)); w = w if w.N()[0] > 0 else b.wall((-1212., 177.), (-1212., 172.)); w.face(0, w.L, 39.5, T, 0, B)
    # street: rough concrete with a black slit and wall lamps, the entrance slab with its letters; the low strip along the west side
    p = (-1226.7, 172.6, -1221.5, 223.); shut(b, p, low, 18.5, C, 'nsw'); b.top(rect(*p), 18.5, 'roof'); q = (-1221.5, 171.2, -1198., 172.); [F(b.side(*q, d), 'enktp', low, 15.3) for d in 'new']; b.top(rect(*q), 15.3, C); n = b.side(*q, 'n')
    U = lambda x: -1198. - x; a, c = U(-1199.5), U(-1210.8); n.face(a + .8, c - .8, g + .1, 14.7, .02, 'dark', G1(2.2, 2.9, 1, 1, BK, fw=.05, lit=.7, glass=SG), 4, 1); s = (-1211.4, 167.6, -1198.8, 171.25); [F(b.side(*s, d), C, 14.85, 16.1) for d in 'new']; b.top(rect(*s), 16.1, C); b.top(rect(*s), 14.85, C, down=True); [b.box(x, low, 168.2, .4, 14.85 - low, .4, C) for x in (-1210.8, -1199.4)]
    if not b.lod:
        f = b.side(*s, 'n'); ltr(f, 'BROADWAY TOWER', f.L / 2, 15.5, .4, 0, .05, 'enwhfr', None, 'Arial', 'normal', fit=8.5); ltr(f, 'CONDOMINIUMS', f.L / 2, 15.02, .3, 0, .05, 'enwhfr', None, 'Arial', 'normal', fit=8.5); n.box(U(-1214.4), U(-1214.05), 11.6, 14.9, 0, .05, D); [n.box(U(x) - .12, U(x) + .12, 13.4, 13.8, 0, .16, 'lampglow') for x in (-1213., -1217., -1220.)]
    w = b.side(*p, 'w'); b.lod or [w.face(u, u + 2.6, 13., 15.6, .02, 'dark') for u in (4., 12., 20., 28., 36., 44.)] if False else None
# ---------------------------------------------------------------- 242 East (ASLDA, way/595951195) under the dark glass box of 250 East (way/595951383), OjzSDbX0YUs 353 to 354 s, DvCjMCfwuxw 1571 s. South, and the box's west and east sides beyond the first panes: not seen.
en('kap', '#b0ada2', .9, 'plaster', 3., grime=.3); en('kab', '#161b26', .5, 'metal', 2.); en('kao', '#b5602c', .5); en('kay', '#c08a3a', .5)
def aslda(b):
    b.m = W = 'enkap'; K, FL = 'enkab', 'enkao'; b.small = .35; low, g, T, R = 10., 11.75, 16.2, 15.95; O = [(-1192., 172.), (-1177.2, 172.), (-1174., 175.2), (-1174., 207.), (-1192., 207.)]; b.top(cw(O), R, 'roofwhite'); b.parapet(cw(O), R, T - R, .25, W); [F(w, W, low, T) for w in b.walls(cw(O))]
    n = b.side(-1192., 172., -1177.2, 207., 'n'); L = n.L; glassy(n, .4, 8.4, g + .1, 14.9, 5, (.75,), KF, .015); b.lod or door(n, 6.9, g + .1, 1, 1.05, 2.3, .08, KF); n.face(9.6, 13.8, 13.3, 14.9, .015, 'dark', G1(1.4, 1.6, 1, 1, BK, glass=SG), 3, 1); v = b.wall((-1177.2, 172.), (-1174., 175.2)); v = v if v.N()[0] > 0 else b.wall((-1174., 175.2), (-1177.2, 172.))
    if not b.lod: m = v.L / 2; ftext(v, 'ASLDA', m + .2, 14.7, .62, .02, 'enkbk', 'Arial', 'normal', .04); v.poly([(m - 1.75, 14.95), (m - 1.5, 14.7), (m - 1.25, 14.95), (m - 1.5, 15.2)], .02, 'enkbk'); ftext(v, 'SALT LAKE DERMATOLOGY', m, 14.4, .17, .02, 'enkbk', 'Arial', 'normal', .07); ftext(v, '& AESTHETICS', m, 14.15, .17, .02, 'enkbk', 'Arial', 'normal', .07)
    # the box above and behind: five rows of tall panes in a blue-black frame, dark soffit
    q = (-1185., 175., -1163., 214.5); y0, y1 = 16.9, 25.3; b.top(rect(*q), y1 - .3, 'roof'); b.parapet(rect(*q), y1 - .3, .3, .25, K); b.top(rect(*q), y0, K, down=True) if not b.lod else None
    for d in 'nesw':
        w = b.side(*q, d); N = round(w.L / 1.5); w.face(0, w.L, y0, y1, 0, K)
        if d != 's': w.face(.25, w.L - .25, y0 + .35, y1 - .3, .02, 'dark', G1((w.L - .5) / N, (y1 - y0 - .65) / 5, 1, 1, (.035, .045, .07), fw=.05, lit=.35, mirror=.35, glass=(.10, .13, .19)), N, 5)
    w = b.side(*q, 'n')
    if not b.lod: m = 4.6; w.poly(ccw3([(m - .1, 20.), (m + .5, 20.5), (m + .75, 21.4), (m + .35, 22.3), (m + .45, 23.2), (m - .1, 22.7), (m - .55, 21.9), (m - .3, 21.3), (m - .75, 21.6), (m - .7, 20.7)]), .04, FL); w.poly(ccw3([(m - .05, 20.35), (m + .3, 20.8), (m + .3, 21.4), (m, 21.9), (m - .1, 21.3), (m - .35, 20.8)]), .05, 'enkay')
    e = b.side(-1174., 175.2, -1165., 188., 'n'); F(e, 'dark', low, y0); b.lod or b.top(rect(-1185., 207., -1163., 214.5), y0, K, down=True); shut(b, (-1183., 207., -1165., 213.), low, y0, W, 'ews')
    if not b.lod: s = b.side(-1192., 172., -1186., 207., 'n'); s.box(s.L - .9, s.L - .3, 13.1, 15.4, .06, .1, 'enwhfr'); ftext(s, 'SLPY', s.L - .6, 14.8, .22, .11, 'enkbk', 'Arial', 'bold', .06); s.poly(ccw3([(s.L - .75, 13.4), (s.L - .45, 13.4), (s.L - .38, 13.9), (s.L - .6, 14.6), (s.L - .82, 13.9)]), .11, FL)
# ---------------------------------------------------------------- Torrent Cycle, 252 East (way/595952091), OjzSDbX0YUs 355 to 357 s, DvCjMCfwuxw 1574 s. East and south: not seen.
en('kcg', '#3b3e42', .85, 'plaster', 3., grime=.2)
def torrent(b):
    b.m = G_ = 'enkcg'; WT = 'enwhfr'; b.small = .35; low, g, T, R = 10.3, 12.1, 17.1, 16.85; q = (-1165., 172., -1150.3, 193.5); r = (-1165., 193.5, -1150.3, 207.); shut(b, q, low, T, G_); lids(b, q, R, T, G_); shut(b, r, low, 16.3, G_, 'esw'); lids(b, r, 16.1, 16.3, G_); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L
    # the entrance at the north-west corner: dark glass with the slanted bars
    a = L - 4.4; n.face(a, L - .3, g + .05, 15.1, .015, 'dark', G1(1.35, 3., 1, 1, BK, glass=SG, lit=.5), 3, 1); w.face(.3, 2.9, g + .05, 15.1, .015, 'dark', G1(1.3, 3., 1, 1, BK, glass=SG, lit=.5), 2, 1)
    if not b.lod:
        door(n, L - 2.35, g + .05, 1, 1.05, 2.3, .03, KF)
        for X, p, e in ((n, a, L - .3), (w, .3, 2.9)):
            for k in range(int((e - p) / .42)): u = p + .42 * k; X.quad([(u, 13.6, .06), (u + .09, 13.6, .06), (min(e, u + .75), 15.1, .06), (min(e, u + .75) - .09, 15.1, .06)], X.N(), WT)
        ltr(n, 'TORRENT', L / 2 - 1.5, 15.75, .62, 0, .07, WT, None, 'Arial', 'bold', fit=3.7); ltr(n, 'CYCLE', L / 2 + 2.35, 15.75, .62, 0, .07, WT, None, 'Arial', 'bold', fit=2.6); n.poly([(L / 2 + .45, 15.75), (L / 2 + .62, 15.75), (L / 2 + .95, 16.37), (L / 2 + .78, 16.37)], .05, 'enkbr'); ltr(w, 'TORRENT CYCLE', 8., 15.75, .55, 0, .07, WT, None, 'Arial', 'bold', fit=6.2)
# ---------------------------------------------------------------- Sampson Apartments, 276 East (way/595951557): Stephaniet's photo, OjzSDbX0YUs 357 to 364 s. South and east walls: not seen.
rc('ksb', '#6b3f2e', '#5b3527', .25, .3); en('ksw', '#c6c3b8', .65, grime=.2); en('kss', '#6b4538', .95, 'stone', 1.6, grime=.35); en('ksr', '#1f2021', .5)
def sampson(b):
    b.m = B = 'enksb'; W, ST, K = 'enksw', 'enkss', 'enksr'; b.small = .3; low, g, R, T = 11., 12.8, 24.85, 25.35; q = (-1096.8, 174.6, -1075.2, 185.4); yf = 14.1; FY = (14.1, 17.75, 21.4); n = b.side(*q, 'n'); L = n.L; m = L / 2; lids(b, q, R, T, B); shut(b, q, low, T, B, 'es')
    P = ((1.6, 6.8), (L - 6.8, L - 1.6)); pd = 2.55; o0 = .0
    n.face(0, L, low, T, 0, B) if b.lod else None; US = (8.3, L - 8.3); hs = [op(u, y + .75, 1.05, 1.75, B, 1, (.5,), WF_, .12, .05, lit=.45, blinds=.35) for y in FY for u in US] + [Hole(m, FY[1] + .2, 2.1, 5.9, 1, .45, None, B, back=B), Hole(m, yf, 1.3, 2.5, 0, .35, None, B, back='dark')]; b.lod or wall3(n, 0, L, low, T, hs, B)
    if b.lod: lays(n, [(u, y + .75, 1.05, 1.75, 1, 2) for y in FY for u in US], .02); lays(n, [(m, FY[1] + .7, 1.6, 4.8, 2, 4)], .02)
    else:
        for h in hs[:6]: n.box(h.x - .62, h.x + .62, h.y - .12, h.y, 0, .08, W, bottom=False); n.poly([(h.x - .14, h.y + h.h), (h.x + .14, h.y + h.h), (h.x + .2, h.y + h.h + .4), (h.x - .2, h.y + h.h + .4)], .03, W); n.poly([(h.x - .72, h.y + h.h), (h.x - .5, h.y + h.h), (h.x - .5, h.y + h.h + .3), (h.x - .78, h.y + h.h + .3)], .02, W); n.poly([(h.x + .5, h.y + h.h), (h.x + .72, h.y + h.h), (h.x + .78, h.y + h.h + .3), (h.x + .5, h.y + h.h + .3)], .02, W)
        n.box(0, L, low, yf - .1, 0, .07, ST); [n.face(m + s * .5 - .4, m + s * .5 + .4, y, y + 1.7, -.43, 'dark', G1(.8, 1.7, 1, 2, WH, lit=.45), 1, 1) for y in (FY[1] + .8, FY[2] + .35) for s in (-1, 1)]
        # quoins round the tall arch, a diamond in the brick, the name on the white gabled hood
        for k in range(10): d = .52 if k % 2 else .34; y = FY[1] + .2 + .485 * k; [n.box(*sorted((m + s * 1.05, m + s * (1.05 + d))), y, y + .46, 0, .035, W, bottom=False) for s in (-1, 1)]
        yc = FY[1] + .2 + 4.85; e = lambda r, t: (m + r * math.cos(t), yc + r * math.sin(t), .035); [n.quad([e(1.05, t), e(1.45, t), e(1.45, t + .26), e(1.05, t + .26)], n.N(), W) for t in [math.pi * k / 9 + .03 for k in range(9)]]; [n.quad([(m, y - .32, .03), (m + .32, y, .03), (m, y + .32, .03), (m - .32, y, .03)], n.N(), W) for y in (FY[2] - .05,)] if False else None
        door(n, m, yf, 1, 1.1, 2.3, -.33, 'enjpc'); gx, hy = 1.35, yf + 2.75; hood = [(m - gx, hy), (m + gx, hy), (m + gx, hy + .35), (m, hy + 1.15), (m - gx, hy + .35)]; slab_(n, hood, .9, .12, W); [n.quad([(m, hy + 1.18, 0), (m, hy + 1.18, 1.1), (m + s * (gx + .15), hy + .3, 1.1), (m + s * (gx + .15), hy + .3, 0)], n.N(s * .5, 1, 0), W) for s in (-1, 1)]; [n.box(m + s * 1.12 - .08, m + s * 1.12 + .08, hy - .7, hy, 0, .75, W) for s in (-1, 1)]; ftext(n, 'SAMPSON', m, hy + .42, .22, 1.03, K, 'Georgia', 'bold', .06); ftext(n, '276', m, hy + .1, .24, 1.03, K, 'Georgia', 'bold', .06); n.box(m - 1.1, m + 1.1, low, yf - .05, 0, 1.6, CP_); [n.box(m - 1.1, m + 1.1, low, yf - .05 - .3 * k, 1.6 + .3 * (k - 1), 1.6 + .3 * k, CP_) for k in (1, 2, 3)]
    n.box(-.1, L + .1, T - .75, T - .05, 0, .4, W, always=True); n.box(-.1, L + .1, T - .05, T + .06, -.3, .5, W, always=True); b.lod or [n.box(.1 + .5 * k, .27 + .5 * k, T - .93, T - .75, 0, .32, W, bottom=True) for k in range(43)]
    for a, c in P:
        z0 = 174.6 - pd; x1, x0 = -1075.2 - a, -1075.2 - c; p = (x0, z0, x1, 174.6); v = b.side(*p, 'n'); l = v.L; [F(b.side(*p, d), ST, low, yf) for d in 'new']; b.top(rect(*p), yf, CP_); tops = (FY[1], FY[2], 24.)
        for k, y in enumerate(tops):
            r = (x0 - .15, z0 - .15, x1 + .15, 174.6); [F(b.side(*r, d), W, y - .45, y) for d in 'new']; b.top(rect(*r), y, W if k == 2 else CP_); b.lod or b.top(rect(*r), y - .45, W, down=True); b.lod or [X.box(-.1, X.L + .1, y - .1, y, 0, .12, W) for X in (b.side(*r, d) for d in 'new')]
        for x in (x0 + .32, x1 - .32): b.box(x, yf, z0 + .32, .62, FY[1] - .45 - yf, .62, B, None)
        for k in (1, 2):
            y0, y1 = FY[k], tops[k] - .45
            for x, s in ((x0 + .22, 1), (x1 - .22, -1)):
                for dx, dz in (((0, 0), (.42 * s, 0), (0, .42)) if not b.lod else ((.1 * s, .1),)): cols(b, x + dx, z0 + .22 + dz, y0, y1, .12, W, 8)
            if not b.lod: [v.box(.75, l - .75, h, h + .05, -.24, -.2, K) for h in (y0 + .12, y0 + .85)]; [v.box(.75 + (l - 1.5) * j / 20, .765 + (l - 1.5) * j / 20, y0 + .12, y0 + .85, -.23, -.21, K, bottom=False) for j in range(1, 20)]; [b.bar((x, h, z0 + .7), (x, h, 174.5), .025, K, 3) for x in (x0 + .2, x1 - .2) for h in (y0 + .15, y0 + .85)]
        b.lod or [(v2.face(1.1, 2.1, y + .02, y + 2.25, .02, 'dark', G1(1., 2.2, 1, 1, WH), 1, 1), v2.face(2.7, 4.3, y + .7, y + 2.2, .02, 'dark', G1(1.6, 1.5, 2, 2, WH, lit=.5), 1, 1)) for y in FY for v2 in (b.side(x0, 174.6, x1, 180., 'n'),)]
    w = b.side(*q, 'w'); F(w, B, low, T); b.lod or w.box(0, w.L, low, yf - .1, 0, .07, ST); L_w = [(u, y + .75, .95, 1.65, 1, 2) for y in FY for u in (2.4, 5.4, 8.6)]; lays(w, L_w, .02, None, None if b.lod else W); w.box(-.05, w.L, T - .1, T + .05, -.3, .08, W, always=True)
# ---------------------------------------------------------------- Family Justice Center, 300 East (way/595951660), OjzSDbX0YUs 365 to 367 s, DvCjMCfwuxw 1589 s. South and west: not seen.
rc('ljb', '#5a463b', '#4c3b32', .3, .25); en('ljr', '#3c322c', .92, 'slate', 1.8, grime=.3); en('ljt', '#2f2621', .8, 'wood', 2.); en('ljs', '#a39a88', .9, 'stone', 2.4, grime=.3)
def justice(b):
    b.m = B = 'enljb'; RF, TB, ST = 'enljr', 'enljt', 'enljs'; b.small = .35; low, g, E, K = 11.2, 13.9, 22., 24.9; q = (-1033.2, 187., -1014.7, 214.6); shut(b, q, low, E, B); hipr(b, (-1034., 186.2, -1013.9, 215.4), E, (-1024.2, 196., -1023.4, 205.6), K, RF, TB, .3); chim(b, -1023., 187.3, 1.7, 1.1, low, 26.2, B, 'enljs')
    n, e = b.side(*q, 'n'), b.side(*q, 'e')
    # the terrace on the second floor: dark glass behind a brick parapet under open beams
    p = (-1033.2, 183.6, -1014.7, 187.); shut(b, p, low, 18.6, B, 'new'); b.top(rect(*p), 17.7, 'roof'); n.face(.8, 8., 18.0, 20.8, .02, 'dark', G1(1.2, 2.8, 1, 1, BK, glass=SG), 6, 1); n.face(10.8, 17.6, 18.0, 20.8, .02, 'dark', G1(1.13, 2.8, 1, 1, BK, glass=SG), 6, 1); b.box(-1023.95, 21., 183.9, 18.5, .3, .25, TB, TB, bottom=True)
    b.lod or [b.box(-1032.9 + 1.12 * k, 21.3, 185.4, .14, .2, 3.8, TB, TB, bottom=True) for k in range(17)]; [b.box(x, 18.5, 183.9, .2, 2.5, .2, TB) for x in (-1033., -1027., -1021., -1014.9)]
    v = b.side(*p, 'n'); v.face(12.6, 14.9, g + .3, 17.6, .03, ST) ; lays(v, [(u, g + 1.0, 1.5, 1.7, 2, 1) for u in (3., 6.6, 10.2)], .02, None, None if b.lod else ST)
    # the low porch along the east side: slim posts, dark roof, rail
    x1 = -1009.4; b.quad([(-1014.7, 18.3, 188.), (-1014.7, 18.3, 213.4), (x1, 17.4, 213.4), (x1, 17.4, 188.)], (.2, 1, 0), RF); b.side(-1014.7, 188., x1, 213.4, 'e').face(0, 25.4, 17.15, 17.41, 0, TB); b.lod or b.quad([(-1014.7, 18.1, 188.), (-1014.7, 18.1, 213.4), (x1, 17.15, 213.4), (x1, 17.15, 188.)], (-.2, -1, 0), TB); b.box((x1 - 14.7 - 1000.) / 2, low, 200.7, 5.2, g + .25 - low, 25.2, CP_, CP_)
    for k in range(8): b.box(x1 - .2, g + .2, 188.2 + 25. * k / 7, .14, 17.2 - g - .2, .14, TB)
    b.lod or [b.bar((x1 - .2, g + h, 188.2), (x1 - .2, g + h, 213.2), .03, TB, 3) for h in (.55, 1.15)]; lays(e, [(u, y, 1.4, 1.6, 2, 1) for y in (15.0, 19.2) for u in (4., 10., 16., 22.)], .02)
# ---------------------------------------------------------------- YWCA, 322 East (way/595951096), OjzSDbX0YUs 368 to 370 s: only the blank west gable and the roofs. The other faces: not seen.
en('lyw', '#a3957f', .92, 'plaster', 3., grime=.3); en('lyc', '#c5c1b5', .75, grime=.2); en('lyr', '#4a4c4b', .92, 'slate', 1.8, grime=.3)
def ywca(b):
    b.m = W = 'enlyw'; C, RF = 'enlyc', 'enlyr'; b.small = .4; low = 12.4; q = (-1005., 181., -982.8, 190.); zc = 185.5; [F(b.side(*q, d), W, low, 23.3) for d in 'ns']; roof_(b, *q, 23.3, 24.4, 'x', zc, RF, .3)
    for d in 'we': w = b.side(*q, d); w.poly([(0, low), (9., low), (9., 23.7), (8., 23.7), (8., 24.2), (6., 24.2), (6., 24.75), (3., 24.75), (3., 24.2), (1., 24.2), (1., 23.7), (0, 23.7)], 0, W); b.lod or [w.box(a, c, y, y + .1, -.3, .06, C) for a, c, y in ((0, 1.05, 23.7), (.95, 3.05, 24.2), (2.95, 6.05, 24.75), (5.95, 8.05, 24.2), (7.95, 9., 23.7))]
    r = (-1000.6, 190., -985., 212.6); [F(b.side(*r, d), W, low, 22.6) for d in 'esw']; roof_(b, *r, 22.6, 24.3, 'z', -994.5, RF, .3); s = b.side(*r, 's'); s.poly([(0, 22.5), (s.L, 22.5), (6.1, 24.25)], 0, W); b.box(-994.5, 23.7, 202., 1.5, 1.7, 1.5, C, None); b.frustum(rect(-995.6, 200.9, -993.4, 203.1), 25.4, rect(-994.52, 201.98, -994.48, 202.02), 26.5, RF, RF)
    for t, y in (((-1004.6, 190., -1000.6, 212.6), 19.4), ((-985., 190., -982.7, 212.6), 19.4), ((-1007.1, 212.6, -981.5, 220.8), 20.6), ((-1004.5, 177.5, -992.5, 181.), 18.4)): shut(b, t, low, y, W); lids(b, t, y - .2, y, C)
# ---------------------------------------------------------------- Lolie Eccles Early Education Center, 344 East (way/595951259), OjzSDbX0YUs 372 to 376 s: seen from the north-west; the count of the windows along the west side is an estimate. South and east: not seen.
en('les', '#8f8a7e', .92, 'stone', 2.2, course=.45, block=.9, joint=.02, js=.6, grime=.3); en('lep', '#a39e91', .9, 'plaster', 3., grime=.3); en('ler', '#54302a', .92, 'slate', 1.8, grime=.3); en('lec', '#b3afa4', .8, 'concrete', 3., grime=.25); en('lew', '#bdbab0', .6)
def eccles(b):
    b.m = P_ = 'enlep'; S_, RF, C, W = 'enles', 'enler', 'enlec', 'enlew'; b.small = .4; low, g, E = 13.6, 15.4, 23.35; q = (-933., 171.6, -917.2, 213.); fl = 19.3; xm = -927.
    b.top(rect(xm, 171.6, -917.2, 213.), 23.55, 'roof'); roof_(b, -933., 171.6, xm, 209.6, E, 25.35, 'z', -930.4, RF, .35); b.top(rect(-933., 209.6, xm, 213.), 23.6, 'roof')
    for d in 'nesw': w = b.side(*q, d); w.face(0, w.L, low, fl, 0, S_); w.face(0, w.L, fl, 24.05 if d == 'e' else 23.6, 0, P_); d in 'nw' and w.box(-.05, w.L + .05, fl - .12, fl + .12, 0, .1, C, always=True)
    w = b.side(*q, 'w'); U = (3.2, 8.6, 14., 19., 23., 27., 31., 35., 39.); lays(w, [(u, g + .95, 2.0, 2.2, 3 if k % 2 else 2, 2) for k, u in enumerate(U)], .02, None, None if b.lod else C); lays(w, [(u, 20.4, 1.9, 1.9, 3, 2) for u in U], .02, None, None if b.lod else C)
    for z in (190.5, 198.5, 206.):
        u = z - 171.6; w.poly([(u - 2.6, E - .3), (u + 2.6, E - .3), (u, 25.5)], .3, P_); [b.quad([(-933.65, E - .35, z + s * 2.9), (-930.4, E - .35, z + s * 2.9), (-930.4, 25.6, z), (-933.65, 25.6, z)], (0, 1, s * .7), RF) for s in (-1, 1)]; b.lod or w.box(u - 2.6, u + 2.6, E - .42, E - .28, 0, .36, W)
    b.lod or [b.bar((-933.25, y, 171.6), (-933.25, y, 213.), .03, 'enrtud', 3) for y in (g + .45, g + .95)]; b.lod or [b.bar((-933.25, g - .4, 171.8 + 2.05 * k), (-933.25, g + .95, 171.8 + 2.05 * k), .025, 'enrtud', 3) for k in range(21)]
    # the roof turret with its louvres
    b.box(-930.4, 24.2, 192.3, 1.7, 2.6, 1.7, W, None); b.lod or [b.side(-931.25, 191.45, -929.55, 193.15, d).face(.3, 1.4, 25.6, 26.6, .02, 'enrtud') for d in 'nesw']; b.frustum(rect(-931.55, 191.15, -929.25, 193.45), 26.8, rect(-930.42, 192.28, -930.38, 192.32), 28.2, RF, RF)
    # the north end: two pointed gables, an arched window, pale concrete with a pattern of diamonds
    n = b.side(*q, 'n'); a, c = 0., 6.2; n.box(a, c, low, 24.6, 0, .35, C, always=True); m = 3.1; n.poly([(a, 24.6), (c, 24.6), (m, 27.9)], .35, C); [b.quad([n.p(m, 28., .5), n.p(m, 28., -4.), n.p(m + s * 3.35, 24.5, -4.), n.p(m + s * 3.35, 24.5, .5)], n.N(s, .9, 0), RF) for s in (-1, 1)]
    if not b.lod:
        for i in range(6):
            for j in range(3): u, y = .75 + .94 * i, 20.2 + .94 * j; n.quad([(u, y - .4, .37), (u + .4, y, .37), (u, y + .4, .37), (u - .4, y, .37)], n.N(), 'enlep')
        n.box(.7, 5.5, 18.4, 18.95, .35, .42, W); ftext(n, 'Lolie Eccles', m, 18.6, .24, .43, 'enrtud', 'Georgia', 'bold', .05); ftext(n, 'Early Education Center', m, 18.45, .12, .43, 'enrtud', 'Georgia', 'normal', .07)
    n.face(1.2, 5., g + .3, 18.1, .37, 'dark', G1(1.27, 2.4, 1, 2, WH, lit=.5), 3, 1); u = 12.9; n.poly([(u - 2.6, 23.3), (u + 2.6, 23.3), (u, 27.2)], .1, P_); [b.quad([n.p(u, 27.3, .3), n.p(u, 27.3, -3.2), n.p(u + s * 2.8, 23.2, -3.2), n.p(u + s * 2.8, 23.2, .3)], n.N(s, .7, 0), RF) for s in (-1, 1)]
    A = ell(u, 22.4, 1.05, 1.05, 11, 0, math.pi) + [(u - 1.05, 20.3), (u + 1.05, 20.3)]; n.poly(ccw3(A), .03, 'dark'); b.lod or ([n.box(u + d - .04, u + d + .04, 20.3, 23.4 if d == 0 else 23.1, .03, .07, W) for d in (-.5, 0., .5)], n.box(u - 1.05, u + 1.05, 21.7, 21.8, .03, .07, W)); lays(n, [(u, g + .95, 2.4, 2.3, 3, 2), (8.6, g + .95, 1.8, 2.3, 2, 2), (8.6, 20.4, 1.6, 1.9, 2, 2)], .02, None, None if b.lod else C)
# ---------------------------------------------------------------- former First Church of Christ, Scientist, 352 East (way/595951108): Stephaniet's two photos of 2013. South: not seen; the west and east sides only as far as the photos show them.
en('lcb', '#5c332a', .88, 'brick', 3., course=.075, block=.22, joint=.006, js=.3, var=.12, alt=lin('#53302a'), grime=.2); en('lcs', '#7d786d', .95, 'stone', 1.7, var=.4, grime=.35); en('lcr', '#5b5f60', .92, 'slate', 1.8, grime=.3); en('lcw', '#b9b6ab', .7, grime=.25); en('lcg', '#2c3a44', .3); en('lcd', '#4a2c1c', .6, 'wood', 1.5); en('lcq', '#6f4a3c', .35)
def scientist(b):
    b.m = B = 'enlcb'; ST, RF, W, GL = 'enlcs', 'enlcr', 'enlcw', 'enlcg'; b.small = .35; low, g, E, K = 14.1, 15.95, 24.3, 28.4; q = (-912.4, 181.2, -894.4, 207.5); x0, z0, x1, z1 = q; xc = (x0 + x1) / 2; yf = 17.7; hb = 3.7
    [F(b.side(*q, d), B, yf, E) for d in 'nesw']; [b.side(*q, d).box(0, b.side(*q, d).L, low, yf, 0, .12, ST, always=True) for d in 'nesw']; hipr(b, (x0 - .7, z0 - .7, x1 + .7, z1 + .7), E, (xc - .2, z0 + 9., xc + .2, z1 - 9.), 28.3, RF, W, .3)
    b.lod or [X.box(.2 + .55 * k, .4 + .55 * k, E - .62, E - .3, 0, .55, W, bottom=True) for X in (b.side(*q, d) for d in 'nw') for k in range(int(X.L / .55))]; b.lod or [b.side(*q, d).box(0, b.side(*q, d).L, E - .95, E - .66, 0, .1, W) for d in 'new']
    def stone_arch(w, u, y, r, o, t, wd, m=ST, n=9, gl=None, base=0.):
        """A half-round hood of thickness wd round a light of radius r, straight legs down by base."""
        n = 5 if b.lod else n
        if gl: w.poly(ccw3(ell(u, y, r, r, 5 if b.lod else 11, 0, math.pi) + ([(u - r, y - base), (u + r, y - base)] if base else [])), o + .01, gl)
        A, I = ell(u, y, r + wd, r + wd, n, 0, math.pi), ell(u, y, r, r, n, 0, math.pi); [w.quad([(*I[k], o + t), (*A[k], o + t), (*A[k + 1], o + t), (*I[k + 1], o + t)], w.N(), m) for k in range(n - 1)]; b.lod or w.edge(ccw3(A), o, o + t, m); b.lod or w.edge(ccw3(I), o, o + t, m, True)
    # the projecting centre: round entrance arch, three arched lights, gable between two stone turrets
    p = (xc - hb, z0 - 1.6, xc + hb, z0 + .5); [F(b.side(*p, d), B, yf, E + .2) for d in 'ew']; [b.side(*p, d).box(0, 2.1, low, yf, 0, .12, ST, always=True) for d in 'ew']; n = b.side(*p, 'n'); m = hb; yt = 28.7
    n.poly([(0, yf), (2 * hb, yf), (2 * hb, E + .2), (hb, yt), (0, E + .2)], 0, B); n.face(0, 2 * hb, low, yf, .1, ST); [b.quad([(xc, yt, z0 - 1.6), (xc, yt, z0 + 9.), (xc + s * hb, E + .2, z0 + 9.), (xc + s * hb, E + .2, z0 - 1.6)], (s, .85, 0), RF) for s in (-1, 1)]; [w_.box(0, w_.L, 0, 0, 0, 0, W) for w_ in ()]
    [n.poly(ccw3([(m + s * hb, E + .1), (m + s * (hb + .2), E + .35), (m, yt + .45), (m, yt + .02)]), .14, ST) for s in (-1, 1)]; [n.quad([(m + s * (hb + .2), E + .35, .14), (m + s * (hb + .2), E + .35, -.4), (m, yt + .45, -.4), (m, yt + .45, .14)], n.N(s, .8, 0), ST) for s in (-1, 1)]
    for s in (-1, 1): x = xc + s * hb; b.lathe(x, z0 - 1.6, [(.62, E - 2.6), (.62, 26.2), (.78, 26.3), (.78, 26.6), (.45, 27.2), (.02, 28.1)], ST, 6 if b.lod else 9)
    n.box(m - 2.55, m + 2.55, yf - .1, yf + .05, 0, .16, ST); stone_arch(n, m, 18.9, 1.5, .02, .28, .95, ST, 11, 'enlcd', 1.7); [n.box(m + s * 1.98 - .48, m + s * 1.98 + .48, low, 18.9, 0, .3, ST) for s in (-1, 1)]; n.face(m - 1.5, m + 1.5, 16.9, 18.9, .16, 'enlcd'); b.lod or [n.box(m + d - .04, m + d + .04, 16.9, 20.3 if d == 0 else 19.9, .16, .2, ZF) for d in (-.75, 0., .75)]
    for d in (-1.75, 0., 1.75): stone_arch(n, m + d, 23.2, .52, .02, .14, .3, ST, 9, GL, 1.7); b.lod or n.box(m + d - .03, m + d + .03, 21.5, 23.7, .03, .06, W)
    n.box(m - 2.6, m + 2.6, 21.2, 21.45, 0, .18, ST); b.lod or n.poly(ell(m, 26.4, .55, .55, 12), .06, ST); b.lod or stairs(n, m - 2.4, m + 2.4, g, 16.9, 0, 2.6, CP_)
    # the side bays on the street and the first ones round the corner: half-round hood over the arched light, a square stained window below
    N, w, e = b.side(*q, 'n'), b.side(*q, 'w'), b.side(*q, 'e')
    for X, u in ((N, 2.7), (N, N.L - 2.7), (w, 4.4), (w, 21.6), (e, 4.7), (e, 21.9)):
        stone_arch(X, u, 22.2, 1.15, .02, .2, .45, ST, 9, GL, .9); X.box(u - 1.6, u + 1.6, 21.05, 21.3, 0, .2, ST); X.face(u - 1.1, u + 1.1, 18.5, 20.3, .03, 'enlcq'); b.lod or ([X.box(u + d - .035, u + d + .035, 18.5, 20.3, .03, .07, W) for d in (-1.07, 0., 1.07)], [X.box(u - 1.1, u + 1.1, y, y + .07, .03, .07, W) for y in (18.5, 19.7, 20.24)], X.box(u - 1.3, u + 1.3, 18.25, 18.45, 0, .14, ST), X.box(u - 1.3, u + 1.3, 20.35, 20.65, 0, .1, ST), X.box(u - .035, u + .035, 21.3, 23.35, .03, .07, W))
    for X, u0 in ((w, 196. - z0), (e, z1 - 196.)):
        h = 3.6; X.poly([(u0 - h, E), (u0 + h, E), (u0, 28.1)], .05, B); [b.quad([X.p(u0, 28.2, .4), X.p(u0, 28.2, -8.6), X.p(u0 + s * (h + .3), E - .1, -8.6), X.p(u0 + s * (h + .3), E - .1, .4)], X.N(s, .9, 0), RF) for s in (-1, 1)]; stone_arch(X, u0, 25.2, .8, .06, .1, .25, ST, 9, GL)
    b.box(-904., 27.6, 189.8, 1.1, 3.6, 1.1, B, ST); K_ = 'enalfr' if False else 'enrtud'; zf = 176.6
    for a, c in ((x0 - 1., xc - 2.2), (xc + 2.2, x1 + 1.)): [b.bar((a, y, zf), (c, y, zf), .025, K_, 3) for y in (g + .15, g + 1.05)] if not b.lod else None; b.lod or [b.bar((a + (c - a) * k / 26, g - .6, zf), (a + (c - a) * k / 26, g + 1.15, zf), .014, K_, 3) for k in range(27)]
# ---------------------------------------------------------------- the houses 352, 362 to 364, 368 and 376 East with their picket fence, OjzSDbX0YUs 377 to 391 s. Behind the gardens: only the north and west fronts were seen; the sides hidden by trees are plain.
en('lhw', '#b3ae9f', .85, grime=.25); en('lhr', '#50524f', .92, 'slate', 1.8, grime=.3); en('lhm', '#8fa795', .85, grime=.25); en('lht', '#c4c2b8', .7, grime=.2); rc('lhb', '#4b302a', '#402924', .3, .3); en('lhk', '#26292a', .8); en('lho', '#8a4a3a', .7)
def picket(b, x0, x1, z, g0, g1, W='enlht'):
    """White picket fence along the footway."""
    n = int((x1 - x0) / .16); y = lambda x: g0 + (g1 - g0) * (x - x0) / (x1 - x0)
    if b.lod: b.quad([(x0, g0 - .3, z), (x1, g1 - .3, z), (x1, g1 + .75, z), (x0, g0 + .75, z)], (0, 0, -1), W); return
    [b.quad([(x0, y(x0) + h, z), (x1, y(x1) + h, z), (x1, y(x1) + h + .07, z), (x0, y(x0) + h + .07, z)][::d], (0, 0, d), W) for h in (.25, .7) for d in (1, -1)]
    for k in range(n): x = x0 + .16 * k; b.quad([(x, y(x) - .3, z - .02), (x + .09, y(x) - .3, z - .02), (x + .09, y(x) + .92, z - .02), (x, y(x) + .92, z - .02)], (0, 0, -1), W)
    [b.box(x0 + (x1 - x0) * k / 5, y(x0 + (x1 - x0) * k / 5) - .5, z + .06, .13, 1.6, .13, W, W) for k in range(6)]
def house352(b):
    b.m = W = 'enlhw'; T_, RF = 'enlht', 'enlhr'; b.small = .3; low, g, E, K = 14.2, 16., 23.3, 26.7; q = (-889.5, 179., -878.9, 194.5); shut(b, q, low, E, W); hipr(b, (-890.1, 178.4, -878.3, 195.1), E, (-884.6, 184.6, -883.8, 188.8), K, RF, T_, .22); dorm(b, 'n', -886.2, 179.4, 1.7, 23.9, 1.2, 2.6, W, T_, RF, 'gable', .8, .2); dorm(b, 'w', -888.6, 187.4, 1.6, 23.9, 1.1, 2.4, W, T_, RF, 'gable', .8, .2); chim(b, -880.4, 184., .9, .8, 22., 28.2, W, T_)
    n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L; by = (-882.6, 177.6, -879.2, 179.); [F(b.side(*by, d), W, low, 22.9) for d in 'new']; b.top(rect(-882.9, 177.3, -878.9, 179.), 22.95, RF); lays(b.side(*by, 'n'), [(1.7, y, 1.9, 1.75, 2, 2) for y in (17.4, 20.8)], .02, None, None if b.lod else T_)
    lays(n, [(8.2, 20.8, 1.1, 1.7, 1, 2), (5.2, 20.8, 1.1, 1.7, 1, 2), (8.6, 17.3, 1.4, 1.8, 2, 2)], .02, None, None if b.lod else T_); b.lod or door(n, 5.4, 16.75, 1, 1., 2.2, .02, 'enlhk'); lays(w, [(u, y, 1.0, 1.7, 1, 2) for u, y in ((3., 20.8), (6.4, 20.8), (10.2, 20.8), (3., 17.4), (6.4, 17.4))], .02, None, None if b.lod else T_)
    p = (-890., 176.4, -883., 179.); [F(b.side(*p, d), W, low, 16.7) for d in 'new']; b.top(rect(*p), 16.7, 'enwedk'); hipr(b, (-890.3, 176.1, -882.8, 179.05), 19.75, (-890.29 + 1., 179.0, -883.6, 179.04), 20.5, RF, T_, .25); [cols(b, x, 176.75, 16.7, 19.5, .09, T_, 7) for x in (-889.7, -887.6, -885.5, -883.3)]; balu(b, (-889.6, 176.75), (-885.6, 176.75), 16.7, .8, T_, .22); b.lod or b.box(-884.4, low, 175.7, 1.6, 2.2, 1.4, CP_, CP_)
    picket(b, -892., -878.5, 172.4, 15.8, 16.)
def houses362(b):
    b.m = M_ = 'enlhm'; T_, RF, K_ = 'enlht', 'enlhr', 'enlhk'; b.small = .3; low, g = 14.3, 16.1; q = (-876.8, 176., -863.6, 191.5); shut(b, q, low, 24., M_); lids(b, q, 23.6, 24., M_); shut(b, (-871.7, 191.5, -863.6, 194.7), low, 23.2, M_, 'esw'); b.top(rect(-871.7, 191.5, -863.6, 194.7), 23.2, 'roof')
    n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L; w.poly([(0, 24.), (6., 24.), (6., 24.35), (3., 24.35), (3., 24.75), (0, 24.75)], .0, M_); w.quad([(3., 24., -.25), (0, 24., -.25), (0, 24.75, -.25), (3., 24.75, -.25)], w.N(0, 0, -1), M_); w.box(0, 3., 24.7, 24.8, -.25, .05, T_)
    if not b.lod: [w.face(1.2 + .28 * i, 1.48 + .28 * i, 22.4 + .28 * j, 22.68 + .28 * j, .02, 'enlho' if (i + j) % 2 else T_) for i in range(4) for j in range(4)]
    # two-storey porch: four square white posts, dark rails, bracketed white cornice with its slots
    p = (-876.8, 173., -863.6, 176.); v = b.side(*p, 'n'); fl = (16.6, 19.9); X = (-876.5, -872.3, -868.1, -863.9); [F(b.side(*p, d), M_, low, fl[0]) for d in 'new']; b.top(rect(*p), fl[0], 'enwedk'); [F(b.side(*p, d), T_, fl[1] - .35, fl[1]) for d in 'new']; b.top(rect(*p), fl[1], 'enwedk'); b.lod or b.top(rect(*p), fl[1] - .35, T_, down=True); r = (-877.1, 172.7, -863.3, 176.); [F(b.side(*r, d), T_, 22.6, 23.35) for d in 'new']; b.top(rect(*r), 23.35, 'roof'); b.lod or b.top(rect(*r), 22.6, T_, down=True)
    R_ = b.side(*r, 'n'); b.lod or ([R_.face(.35 + .82 * k, .85 + .82 * k, 22.8, 23.0, .012, K_) for k in range(16)], [R_.box(.05 + .82 * k, .2 + .82 * k, 22.7, 23.3, 0, .16, T_) for k in range(17)], R_.box(-.1, R_.L + .1, 23.3, 23.42, -.2, .25, T_))
    for x in X: b.box(x, fl[0], 173.25, .24, 22.6 - fl[0], .24, T_)
    for y in fl:
        if not b.lod:
            for a, c in zip(X, X[1:]):
                if y == fl[0] and a == X[1]: continue
                [b.bar((a, y + h, 173.25), (c, y + h, 173.25), .028, K_, 3) for h in (.12, .9)]; [b.bar((a + (c - a) * k / 18, y + .12, 173.25), (a + (c - a) * k / 18, y + .9, 173.25), .012, K_, 3) for k in range(1, 18)]
            [b.bar((x, y + h, 173.3), (x, y + h, 176.), .028, K_, 3) for x in (X[0], X[3]) for h in (.12, .9)]
        lays(n, [(u, y + .55, 1.3, 1.8, 2, 2) for u in (2.0, 11.2)], .02, None, None if b.lod else T_); b.lod or [door(n, u, y + .04, 1, .95, 2.1, .02, T_) for u in (5.2, 8.0)]
    lays(w, [(u, y, .9, 1.5, 1, 2) for u in (7.6, 11.4) for y in (17.4, 20.6)], .02, None, None if b.lod else T_); b.lod or (b.box(-871.6, low, 170.3, 2.0, fl[0] - low - .1, 5., CP_, CP_), b.box(-875.4, 15.2, 170.6, .12, 2.6, .12, T_), b.box(-875.4, 17.2, 170.6, 1.1, .9, .5, T_, RF))
    picket(b, -878.3, -872.9, 172.2, 15.95, 16.05); picket(b, -870.4, -863.2, 172.2, 16.05, 16.15)
def house368(b):
    b.m = B = 'enlhb'; T_, RF = 'enlht', 'enlhr'; b.small = .3; low, g, E, K = 14.5, 16.3, 22.8, 26.3; q = (-862.4, 178., -850.6, 193.4); shut(b, q, low, E, B); hipr(b, (-862.9, 177.6, -850.1, 193.9), E, (-857.1, 183.8, -856., 187.6), K, RF, T_, .25); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L
    for a, c, yt in ((.4, 4.8, 25.7), (6.9, 11.4, 25.9)):
        m, h = (a + c) / 2, (c - a) / 2; n.box(a, c, low, E, 0, .9, B, always=True); n.poly([(a, E), (c, E), (m, yt)], .9, B); [b.quad([n.p(m, yt + .1, 1.2), n.p(m, yt + .1, -5.), n.p(m + s * (h + .3), E - .25, -5.), n.p(m + s * (h + .3), E - .25, 1.2)], n.N(s, .75, 0), RF) for s in (-1, 1)]; b.lod or [n.poly(ccw3([(m + s * (h + .3), E - .5), (m + s * (h + .3), E - .2), (m, yt + .15), (m, yt - .15)]), 1.2, T_) for s in (-1, 1)]; lays(n, [(m, y, 1.7, 1.7, 2, 2) for y in (17.5, 20.7)] + [(m, 23.6, .7, .9, 1, 1)], .92, None, None if b.lod else T_)
    a, c = 4.8, 6.9; b.lod or door(n, 5.85, 16.8, 1, 1., 2.2, .02, 'enlhk'); n.box(3.6, 8.1, 19.6, 19.85, 0, 2.2, T_, always=True); [n.box(u - .09, u + .09, low, 19.6, 1.95, 2.15, T_) for u in (3.75, 7.95)]; b.lod or ([n.box(3.6, 8.1, h, h + .06, 2.1, 2.16, T_) for h in (19.95, 20.65)], [n.box(3.6 + .225 * k, 3.65 + .225 * k, 19.9, 20.65, 2.1, 2.15, T_, bottom=False) for k in range(21)], door(n, 5.85, 19.9, 1, .95, 2.1, .02, T_)); n.box(3.6, 8.1, low, 16.75, 0, 2.2, CP_, always=True)
    [chim(b, x, z, .8, .8, 22.5, 27.2, B) for x, z in ((-851.6, 181.6), (-861.2, 187.5))]; lays(w, [(u, y, .9, 1.6, 1, 2) for u in (4., 9.) for y in (17.5, 20.6)], .02, None, None if b.lod else T_); s = (-862.4, 193.4, -858., 202.); shut(b, s, low, 19.7, B, 'esw'); b.top(rect(*s), 19.7, RF); picket(b, -862.6, -850., 172.2, 16.15, 16.35)
def house376(b):
    b.m = W = 'enlht'; K_ = 'enlhk'; b.small = .3; low, g, R, T = 14.6, 16.4, 24.7, 25.05; q = (-848., 177.7, -833.2, 193.3); shut(b, q, low, T, W); lids(b, q, R, T, W); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L = n.L
    for X in (n, w): X.box(-.35, X.L + .35, 24.55, 24.8, 0, .55, K_, always=True); X.box(-.1, X.L + .1, 23.9, 24.1, 0, .1, K_); b.lod or [X.box(.25 + .9 * k, .4 + .9 * k, 24.1, 24.55, 0, .42, K_) for k in range(int(X.L / .9))]
    H_ = [(u, y, 1.0, 2.1) for u in (2.2, 3.5, 11.2, 12.5) for y in (17.4, 21.0)] + [(7.35, 21.0, 1.0, 2.1)]
    for X, S in ((n, H_), (w, [(u, y, 1.0, 2.1) for u in (3.2, 4.5, 10.8, 12.1) for y in (17.4, 21.0)])):
        lays(X, [(u, y, a, h, 1, 2) for u, y, a, h in S], .02)
        for u, y, a, h in S:
            if b.lod: continue
            A = ell(u, y + h, .5, .3, 7, 0, math.pi); X.poly(ccw3(A), .021, 'dark'); O_, I = ell(u, y + h, .68, .5, 7, 0, math.pi), ell(u, y + h, .5, .3, 7, 0, math.pi); [X.quad([(*I[k], .1), (*O_[k], .1), (*O_[k + 1], .1), (*I[k + 1], .1)], X.N(), K_) for k in range(6)]; [X.box(u + s * .59 - .09, u + s * .59 + .09, y + h - .35, y + h, 0, .1, K_) for s in (-1, 1)]; X.box(u - .62, u + .62, y - .1, y, 0, .09, K_)
    n.box(5.7, 9., low, 16.9, 0, 1.9, CP_, always=True); n.box(5.6, 9.1, 19.9, 20.2, 0, 2., W, K_, always=True); [cols(b, n.p(u, 0, 1.75)[0], n.p(u, 0, 1.75)[2], 16.9, 19.9, .11, W, 7) for u in (5.9, 8.8)]; b.lod or door(n, 7.35, 16.95, 2, .75, 2.2, .02, K_)
# ================================================================ 200 South, 200 to 500 East
# ---------------------------------------------------------------- the old Public Safety Building on the corner of 300 East, now being turned into flats (way/127834901), wuWGuacOEuI 45 to 78 s, xEuxbuI0ZPc 640 to 680 s. North: not seen. The state shown is the old front.
en('msw', '#a7b1b8', .75, 'none', 3., course=0., grime=.3); en('msb', '#4d6590', .8, 'none', 3., grime=.2); en('msp', '#847a72', .9, 'concrete', 3., grime=.3); en('msg', '#5f6364', .5, 'metal', 2.); en('msf', '#7d5a3a', .9, 'brick', 1.2, grime=.2); en('msk', '#232526', .6)
def safety(b):
    b.m = W = 'enmsw'; BL, PR, GR = 'enmsb', 'enmsp', 'enmsg'; b.small = .4; low, g, R, T = 15.0, 17.1, 48.9, 49.3; q = (-1033., -131.8, -987.4, -109.8); H = 3.9; Y = [22.2 + H * k for k in range(7)]; GN = dict(lit=.35, glass=(.10, .24, .23), mirror=.3)
    lids(b, q, R, T, W); p = (-1009., -122., -988.4, -112.); shut(b, p, R, 52.5, W); b.top(rect(*p), 52.5, 'roofwhite'); [w.face(.6, w.L - .6, 50.4, 51.8, .02, 'dark', G1(1.4, 1.4, 1, 1, WH, **GN), round((w.L - 1.2) / 1.4), 1) for w in (b.side(*p, 's'), b.side(*p, 'e'), b.side(*p, 'w'))]
    t = (-1008., -131.8, -986.4, -120.6); shut(b, t, low, 57., W); b.top(rect(*t), 57., 'roofwhite'); e = b.side(*t, 'e'); e.face(0, e.L - 2.2, low, 55.9, .03, BL); e.face(e.L - 2.2, e.L, low, 57., .03, W); s = b.side(*t, 's'); s.face(s.L - 1.2, s.L, T, 55.9, .03, BL); shut(b, (-996., -131.8, -987.2, -125.), 57., 59.4, W); b.top(rect(-996., -131.8, -987.2, -125.), 59.4, W)
    # east: seven bands of green-blue glass in two groups between white panels
    e = b.side(*q, 'e'); L = 11.; e.face(0, L, low, T, 0, W); e.face(L, e.L, low, T, 0, W)
    for y in Y: [e.face(a, c, y, y + 1.75, .02, 'dark', G1((c - a) / n, 1.75, 1, 1, WH, **GN), n, 1) for a, c, n in ((1.1, 6.3, 4), (6.9, 10.7, 3))]
    b.lod or [e.box(0, L, y - .1, y, 0, .06, PR, bottom=False) for y in Y]; e.face(0, L, low, 21.4, .03, 'enmsf'); e.face(1.1, 10.7, 17.4, 20.6, .05, 'dark', G1(1.6, 3.2, 1, 1, BK, lit=.4, glass=SG), 6, 1)
    # south: bands of glass behind metal sun grilles, stone piers at the east end with the name between them
    s = b.side(*q, 's'); L = s.L; x = L - 5.6; s.face(0, L, 21.4, T, 0, W); s.face(0, L, low, 21.4, 0, PR)
    for y in Y:
        s.face(.8, x - .4, y - .2, y + 1.9, .02, 'dark', G1(1.35, 2.1, 1, 1, WH, **GN), round((x - 1.2) / 1.35), 1); s.face(x + 1.0, L - 1.0, y, y + 1.75, .02, 'dark', G1(1.8, 1.75, 1, 1, WH, **GN), 2, 1) if y > 26. else None
        if b.lod: s.face(.6, x - .2, y + 1.55, y + 2.35, .75, GR); continue
        for k in range(5): h = y + 2.5 - .23 * k; s.quad([(.6, h, .35 + .17 * k), (x - .2, h, .35 + .17 * k), (x - .2, h - .15, .43 + .17 * k), (.6, h - .15, .43 + .17 * k)], s.N(0, .5, .8), GR); s.quad([(x - .2, h, .35 + .17 * k), (.6, h, .35 + .17 * k), (.6, h - .15, .43 + .17 * k), (x - .2, h - .15, .43 + .17 * k)], s.N(0, -.5, -.8), GR)
        [b.bar(s.p(u, y + 2.55, .3), s.p(u, y + 1.4, 1.12), .035, GR, 3) for u in [.8 + (x - 1.2) * k / 6 for k in range(7)]]
    for a in (x, L - .95): s.box(a, a + .95, low, T + .1, 0, .75, PR, always=True)
    o = -.0; s.face(1., x - .6, 17.5, 20.9, .03, 'dark', G1(1.9, 3.4, 1, 1, ZF and BK, lit=.55, glass=SG), 18, 1); s.box(.5, L, 21.1, 21.45, 0, 1.0, PR, always=True)
    if not b.lod: m = x + 2.8; [ftext(s, t_, m, y, .34, .03, 'enmsk', 'Arial', 'bold', .05) for t_, y in (('SALT LAKE CITY', 24.6), ('PUBLIC SAFETY', 24.0), ('BUILDING', 23.4))]; ftext(s, 'POLICE        FIRE', m, 22.5, .24, .03, 'enmsk', 'Arial', 'bold', .06)
    # west: white level bands and dark green glass, no grilles
    w = b.side(*q, 'w'); F(w, W, 21.4, T); w.face(0, w.L, low, 21.4, 0, PR); [w.face(.7, w.L - .7, y - .1, y + 1.9, .02, 'dark', G1(1.37, 2., 1, 1, WH, **GN), 15, 1) for y in Y]; b.lod or [w.box(0, w.L, y - .3, y - .1, 0, .18, W, bottom=True) for y in Y]; w.face(1., w.L - 1., 17.5, 20.9, .03, 'dark', G1(2., 3.4, 1, 1, BK, lit=.5, glass=SG), 10, 1); n = b.side(*q, 'n'); F(n, W, low, T)
# ---------------------------------------------------------------- the empty shop with the olive long-stone band, 315 East (way/595952110), wuWGuacOEuI 46 to 68 s. The writing sprayed on the east wall is left out. North and west: not seen.
en('mev', '#5f594a', .95, 'none', 3., course=.095, block=.45, joint=.012, js=.6, var=.3, alt=lin('#6b6352'), grime=.3); en('mew', '#aaa8a2', .9, 'plaster', 3., grime=.45); en('meb', '#a9adb0', .8, grime=.25); en('meg', '#7e8286', .95, 'brick', 1.2, grime=.25)
def empty(b):
    b.m = W = 'enmew'; V, BD, GB = 'enmev', 'enmeb', 'enmeg'; b.small = .35; low, g = 16.0, 17.85; q = (-980.8, -139.8, -959.4, -109.4); s = b.side(*q, 's'); L = s.L; y0, y1, y2 = 20.5, 22.6, 23.5; b.quad([(q[0], 21.6, q[1]), (q[0], 21.6, q[3]), (-970., 23.2, q[3]), (-970., 23.2, q[1])], (0, 1, 0), 'roofwhite'); b.quad([(-970., 23.2, q[1]), (-970., 23.2, q[3]), (q[2], 22.2, q[3]), (q[2], 22.2, q[1])], (0, 1, 0), 'roofwhite')
    T1 = [(0, y0), (L, y0), (L, y2), (0, y1)]; s.poly(T1, 0, V); s.quad([(L, y0, -.3), (0, y0, -.3), (0, y1, -.3), (L, y2, -.3)], s.N(0, 0, -1), V); s.quad([(0, y1, -.35), (L, y2, -.35), (L, y2, .06), (0, y1, .06)][::-1], (0, 1, 0), 'enwhfr'); s.quad([(0, y1 - .16, .06), (L, y2 - .16, .06), (L, y2, .06), (0, y1, .06)], s.N(), 'enwhfr')
    # shop front: grey brick foot, white upright boards, olive piers, a thin white shed roof over the footway
    s.box(-.1, L + .15, y0 - .12, y0 + .1, 0, 1.5, 'enwhfr', always=True); P = [(0, .7), (6.8, 7.6), (14.2, 15.1), (L - 2.5, L - 1.9), (L - .5, L)]; u = 0.
    for (a, c), (a2, c2) in zip(P, P[1:]):
        s.face(a, c, low, y0, 0, V); s.face(c, a2, low, g + .5, 0, GB); s.face(c, a2, g + .5, y0, -.12 if not b.lod else 0, BD)
        if not b.lod: n = max(1, round((a2 - c) / 1.15)); [s.box(c + (a2 - c) * k / n - .02, c + (a2 - c) * k / n + .02, g + .5, y0, -.12, -.08, 'enrtub', bottom=False) for k in range(1, n)]
    s.face(P[-1][0], L, low, y0, 0, V)
    if not b.lod: a, c = L - 1.75, L - .6; door(s, (a + c) / 2, g + .05, 1, 1.05, 2.2, 0, 'enysg' if False else ZF); s.poly([(6.9, low), (7.15, low), (7.7, y0), (7.35, y0)], .9, 'enconcp'); s.poly([(6.9, low), (7.15, low), (7.7, y0), (7.35, y0)][::-1], .7, 'enconcp'); s.quad([(7.15, low, .7), (7.15, low, .9), (7.7, y0, .9), (7.7, y0, .7)], s.N(1, 0, 0), 'enconcp'); s.quad([(6.9, low, .9), (6.9, low, .7), (7.35, y0, .7), (7.35, y0, .9)], s.N(-1, 0, 0), 'enconcp')
    e = b.side(*q, 'e'); e.poly([(0, low), (e.L, low), (e.L, 22.35), (.4, 22.35), (.4, y2), (0, y2)], 0, W); e.face(.6, e.L, low, g + 2., .015, 'enmeb' if False else GB if False else 'enjap'); w = b.side(*q, 'w'); F(w, W, low, 21.7); n = b.side(*q, 'n'); n.poly([(0, low), (n.L, low), (n.L, 21.6), (10.6, 23.2), (0, 22.2)], 0, W)
# ---------------------------------------------------------------- Twilite Lounge, 347 East (way/595952131), wuWGuacOEuI 21 to 37 s. North and west: not seen.
en('mtk', '#1b1c1d', .85, 'none', 3., course=.2, block=.4, joint=.012, js=.7, grime=.15); en('mtb', '#1a1b1c', .8, 'wood', 1.5); rc('mtr', '#54342b', '#40302c', .25, .45); en('mto', '#8a4f20', .7); en('mtl', '#3a3833', .7); en('mtu', '#a22c36', .6); en('mty', '#b59a5a', .6, 'metal', 2.)
def twilite(b):
    b.m = K = 'enmtk'; BD, BR, W = 'enmtb', 'enmtr', 'enwhfr'; b.small = .3; low, g, R, T = 17.0, 18.95, 22.85, 23.05; q = (-920., -135.8, -909.6, -110.9); lids(b, q, R, T, K); shut(b, q, low, T, K, 'nwe'); s, e = b.side(*q, 's'), b.side(*q, 'e'); L = s.L
    s.box(0, L, low, 21.9, 0, .02, K, None) if False else F(s, BR, low, 21.9); s.box(0, L, 21.9, 24.6, -.35, 0, BR, always=True); s.box(-.06, L + .06, 24.6, 24.72, -.42, .07, W, always=True)
    s.face(.9, L - .9, 22.75, 24.05, .02, 'enmtk'); s.face(1., L - 1., 22.85, 23.95, .03, 'enmto'); b.lod or [ftext(s, 'TWILITE LOUNGE', L / 2, 23.08, .72, .04, 'enmtl', 'Arial', 'bold', .04)]
    # porch: shed roof with white edge, black posts, board rail, dark windows with their neon
    z1 = -108.6; o = 2.3; b.quad([s.p(-.2, 22.05, o + .2), s.p(L + .2, 22.05, o + .2), s.p(L + .2, 22.6, 0), s.p(-.2, 22.6, 0)], (0, 1, .25), 'roof'); s.box(-.2, L + .2, 21.72, 22.07, o, o + .2, W, always=True); b.lod or s.quad([(L + .2, 21.8, o), (-.2, 21.8, o), (-.2, 21.8, 0), (L + .2, 21.8, 0)], (0, -1, 0), BD); [b.lod or s.quad([(u, 21.72, 0), (u, 21.72, o + .2), (u, 22.07, o + .2), (u, 22.55, 0)][::d], s.N(d, 0, 0), W) for u, d in ((-.2, -1), (L + .2, 1))]
    s.box(0, L, low, g + .35, 0, o, CP_, always=True); s.box(0, 7.4, g + .35, g + 1.35, o - .12, o, BD, always=True); [s.box(u - .09, u + .09, g + .35, 21.75, o - .2, o - .02, BD) for u in (.1, 3.7, 7.4, L - .1)]; b.lod or ([s.box(u, u + .06, g + .35, g + 1.4, 0, o, BD) for u in (.02, L - .1)], [s.box(0, 7.4, g + .35 + .2 * k, g + .37 + .2 * k, o, o + .015, K, bottom=False) for k in range(1, 5)])
    s.face(.3, L - .3, g + .35, 21.7, .02, BD); glassy(s, .7, 3.6, g + 1.1, 21.4, 2, (), KF, .03, m='dark'); glassy(s, 4.2, 7.1, g + 1.1, 21.4, 2, (), KF, .03); b.lod or (door(s, 8.7, g + .4, 1, 1., 2.2, .03, KF), ftext(s, 'OPEN', 2.2, 20.5, .16, .12, 'redglow', 'Arial', 'bold', .06), ftext(s, 'Twilite', 5.7, 21.0, .28, .1, 'enmtl', 'Brush Script MT', 'normal', .05), ftext(s, 'LOUNGE', 5.7, 20.75, .2, .1, 'enmtl', 'Arial', 'bold', .06))
    # east wall: the red crown cap, its line of writing, a pipe
    m = 3.6
    if b.lod: e.poly(ell(m, 21.05, .85, .85, 8), .02, 'enmtu')
    else:
        r = [(m + (.95 if k % 2 else .86) * math.cos(math.pi * k / 21), 21.05 + (.95 if k % 2 else .86) * math.sin(math.pi * k / 21)) for k in range(42)]; e.poly(r, .02, 'enmtu'); e.quad([(m - .72, 20.72, .03), (m + .7, 20.92, .03), (m + .7, 21.3, .03), (m - .72, 21.1, .03)], e.N(), 'enmtk'); ltr(e, 'UINTA', m, 20.87, .3, .035, .005, W, None, 'Rockwell', 'bold', rise=.14); e.poly([(m - .5, 21.2), (m + .5, 21.38), (m + .1, 21.62), (m - .1, 21.48), (m - .3, 21.55)], .03, W)
        ftext(e, 'EARTH, WIND', m, 19.85, .24, .02, W, 'Rockwell', 'bold', .06); ftext(e, 'AND BEER', m, 19.55, .24, .02, W, 'Rockwell', 'bold', .06); b.bar(e.p(.7, 22.7, .1), e.p(.7, 18.6, .1), .06, 'enrtub', 6); e.box(7.2, 12.2, low, T, 0, .05, BD); e.box(9.4, 9.9, 20.9, 21.7, .05, .2, BD); b.lathe(-912.6, -114.5, [(.06, R), (.06, R + .5)], 'enrtub', 5); b.lathe(-912.6, -114.6, [(.05, 23.5), (.5, 23.75), (.62, 23.9)], W, 10)
    b.box(-912.8, R, -119.6, 1.7, 1.25, 1.7, 'enmty', 'enmty')
# ---------------------------------------------------------------- 353 East (way/595951082), wuWGuacOEuI 5 to 21 s. The names of the shops could not be read. North and west: not seen.
en('mhp', '#7f735b', .92, 'plaster', 3., grime=.45); en('mhw', '#8b8678', .95, 'none', 3., course=.2, block=.4, joint=.012, js=.6, grime=.5); en('mhr', '#562c20', .7)
def shops353(b):
    b.m = P_ = 'enmhp'; WL, RD = 'enmhw', 'enmhr'; b.small = .4; low, g, R, T = 17.3, 19.3, 25.95, 26.15; q = (-908.9, -145.3, -894.4, -117.2); shut(b, q, low, T, WL, 'nwe'); lids(b, q, R, T, P_); s = b.side(*q, 's'); L = s.L; yb = 21.75; s.face(0, L, low, yb, -2.6 if not b.lod else 0, 'dark', G1(1.6, 2.4, 1, 1, BK, lit=.35, glass=SG), 9, 1)
    # the upper floor leans out: plaster frame, two rows of dark glass, red-brown band
    lean = lambda y: .35 + (y - yb) * .27; Q = lambda a, c, y0, y1, d, m, pat=None, nx=1, ny=1: b.quad([s.p(a, y0, lean(y0) + d), s.p(c, y0, lean(y0) + d), s.p(c, y1, lean(y1) + d), s.p(a, y1, lean(y1) + d)], s.N(0, -.25, 1), m, pat, [(0, 0), ((c - a), 0), ((c - a), (y1 - y0)), (0, (y1 - y0))] if pat else None)
    Q(0, L, yb, T + .1, 0, P_); k = 10; Q(.5, L - .5, 22.45, 25.1, .02, 'dark', G1((L - 1.) / k, 1.32, 1, 1, (.16, .10, .09), fw=.05, lit=.3, glass=SG)); Q(.5, L - .5, 21.95, 22.7, .035, RD)
    if not b.lod:
        [Q(.5 + (L - 1.) * j / k - .03, .5 + (L - 1.) * j / k + .03, 21.95, 25.1, .07, 'enmhr' if False else ZF) for j in range(k + 1)]; Q(.5, L - .5, 23.75, 23.81, .07, ZF); s.quad([(L, yb, lean(yb)), (0, yb, lean(yb)), (0, yb, -2.6), (L, yb, -2.6)], (0, -1, 0), P_); [s.quad([(u, yb, 0), (u, yb, lean(yb)), (u, T + .1, lean(T + .1)), (u, T + .1, 0)][::d], s.N(d, 0, 0), WL) for u, d in ((0, -1), (L, 1))]; s.quad([(0, g, 0), (L, g, 0), (L, g, -2.6), (0, g, -2.6)], (0, 1, 0), CP_); [s.box(u - .3, u + .3, low, yb, -.6, 0, WL) for u in (.3, L - .3)]
    s.quad([(0, T + .1, lean(T + .1)), (L, T + .1, lean(T + .1)), (L, T + .1, -.3), (0, T + .1, -.3)], (0, 1, 0), P_); e = b.side(*q, 'e'); e.box(-.0, e.L, T - .1, T + .08, -.3, .08, P_, always=True); b.lod or b.bar(e.p(.9, 25.9, .1), e.p(.9, g, .1), .06, 'enrtub', 5)
# ---------------------------------------------------------------- Crown Burger, 363 East (way/595951833), xEuxbuI0ZPc 698 to 710 s: brick, the deep orange-red band, the crown sign on its pole. North and east: not seen.
rc('mcb', '#5f3e33', '#52352b', .3, .25); en('mco', '#7c3322', .7, 'none', 3., grime=.2); en('mcw', '#5a3324', .6); en('mcy', '#c8a24a', .5); en('mcg', '#33452a', .95)
def crown(b):
    b.m = B = 'enmcb'; OR, W, BR = 'enmco', 'enwhfr', 'enmcw'; b.small = .35; low, g, R, T = 17.9, 19.75, 24.2, 24.45; q = (-877.6, -137.6, -858.4, -109.8); lids(b, q, R, T, B); o = .9
    for d in 'nesw':
        w = b.side(*q, d); L = w.L; F(w, B, low, T); w.box(-.9 if d in 'sw' else 0, L + (.9 if d in 'sw' else 0), 22.85, T + .02, 0, .9 if d in 'sw' else .1, OR, always=True)
        if d in 'sw':
            n = 5 if d == 's' else 5; a0 = .9; st = (L - 1.8) / n if d == 's' else 3.6
            for k in range(n): a = a0 + st * k; glassy(w, a + .45, a + st - .1, g + .75, 22.75, 2, (), ZF, .02)
            b.lod or [w.box(a0 + st * k - .25, a0 + st * k + .35, low, 22.85, 0, .22, B) for k in range(n + 1)]
    b.lod or door(b.side(*q, 'w'), 20.5, g + .05, 2, .9, 2.3, .02, ZF); units(b, [(-868., -131., 2.4, 2.2, 26.), (-866., -121., 2.2, 2.4, 25.8), (-872., -118., 1.6, 1.6, 25.4)], R)
    b.box(-868., low, -106.9, 15.6, g + .75 - low, 1.1, 'enmcg', 'enmcg')
    # the sign: a brown shield with the name under a white crown, on two posts
    x, z = -851.5, -105.8; [b.box(x + d, 17.6, z, .2, 21.6 - 17.6, .2, W) for d in (-.55, .55)]
    for a, c in (((x - 1.5, z), (x + 1.5, z)), ((x + 1.5, z), (x - 1.5, z))):
        w = b.wall(a, c); m = 1.5; S_ = [(m - 1.35, 21.9), (m - 1.0, 21.35), (m, 21.1), (m + 1.0, 21.35), (m + 1.35, 21.9), (m + 1.35, 23.1), (m - 1.35, 23.1)]; w.poly(S_, .16, BR); w.edge(S_, 0, .16, W); C = [(m - 1.35, 23.1), (m + 1.35, 23.1), (m + 1.6, 24.5), (m + .8, 23.95), (m, 24.75), (m - .8, 23.95), (m - 1.6, 24.5)]; w.poly(C, .16, W); w.edge(C, 0, .16, W)
        if not b.lod: ftext(w, 'CROWN', m, 22.45, .5, .17, 'enmcy', 'Georgia', 'bold', .05); ftext(w, 'BURGERS', m, 21.85, .46, .17, 'enmcy', 'Georgia', 'bold', .05); w.face(m - 1.2, m + 1.2, 23.2, 23.32, .17, 'enmcy')
# ---------------------------------------------------------------- Anthony's Fine Art, the former Immanuel Baptist Church, 401 East (way/595951236): Tricia Simpson's photo of the south front, xEuxbuI0ZPc 706 to 752 s for the west side. North and east: not seen.
rc('mab', '#634336', '#55392e', .3, .25); en('mac', '#b7b1a0', .8, grime=.3); en('mas', '#6b5046', .95, 'stone', 1.6, course=.5, block=1.0, joint=.02, js=.5, grime=.3); en('mar', '#55585a', .92, 'slate', 1.8, grime=.3); en('mak', '#232a33', .6); en('mag', '#a88a4a', .5)
def anthony(b):
    b.m = B = 'enmab'; C, ST, RF = 'enmac', 'enmas', 'enmar'; b.small = .4; low, g, yf, E = 18.9, 20.8, 24.15, 33.4; q = (-791.6, -136., -766., -118.6); r = (-794.6, -146.8, -767.6, -136.); shut(b, q, yf, E, B); shut(b, r, yf, E, B, 'new'); [b.side(*p_, d).box(0, b.side(*p_, d).L, low, yf, 0, .15, ST, always=True) for p_, ds in ((q, 'esw'), (r, 'new')) for d in ds]
    ent = lambda w, a, c, o=0.: (w.box(a, c, 32.0, 32.95, 0, o + .12, C, always=True), w.box(a - .1, c + .1, 32.95, 33.55, 0, o + .55, C, always=True)); [ent(b.side(*p_, d), 0, b.side(*p_, d).L) for p_, ds in ((q, 'esw'), (r, 'new')) for d in ds]
    hipr(b, (-792.1, -146.9, -765.5, -118.1), 33.55, (-779.6, -138., -778.4, -127.), 36.9, RF, C, 0); b.top(rect(*r), 33.5, 'roof')
    # portico: six columns, the middle gap twice as wide, full entablature, pediment
    p = (-787.3, -118.6, -770.5, -112.); s = b.side(*p, 's'); L = s.L; [F(b.side(*p, d), ST, low, yf) for d in 'esw']; b.top(rect(*p), yf, CP_); X = [.65 + v for v in (0., 2.9, 5.7, 9.8 + 0., 12.65, 15.5)]; k = L / 16.8; ye = 32.4
    for u in X:
        x, _, z = s.p(u, 0, -.75)
        if b.lod: b.bar((x, yf, z), (x, ye, z), .5, C, 5); continue
        b.box(x, yf, z, 1.25, .22, 1.25, C, C); b.lathe(x, z, [(.6, yf + .22), (.6, yf + .38), (.5, yf + .5), (.5, yf + 2.8), (.42, ye - .75), (.44, ye - .68), (.62, ye - .3), (.62, ye - .22)], C, 14); b.box(x, ye - .22, z, 1.3, .22, 1.3, C, C, bottom=True); [b.box(x + sx * .42, ye - .55, z + .42, .3, .32, .22, C) for sx in (-1, 1)]
    P = rect(p[0] - .15, p[1], p[2] + .15, p[3] + .15); [w.face(0, w.L, ye, 34.1, 0, C) for w in b.walls(P)]; b.lod or b.top(P, ye, C, down=True); [w.box(-.1, w.L + .1, 34.1, 34.6, -.2, .5, C, always=True) for w in b.walls(P) if abs(w.p(0, 0, 0)[2] - p[1]) + abs(w.p(w.L, 0, 0)[2] - p[1]) > .2]; b.lod or [s.box(.05 + .42 * j, .25 + .42 * j, 33.86, 34.1, .15, .42, C, bottom=True) for j in range(40)]
    m = L / 2; s.poly([(-.3, 34.6), (L + .3, 34.6), (m, 36.45)], .1, C); [b.quad([s.p(m, 36.95, .65), s.p(m, 36.95, -14.), s.p(m + t * (m + .75), 34.6, -14.), s.p(m + t * (m + .75), 34.6, .65)], s.N(t * .28, 1, 0), RF) for t in (-1, 1)]; [s.poly(ccw3([(m + t * (m + .75), 34.6), (m, 36.95), (m, 36.45), (m + t * (m - 1.1), 34.6)]), .64, C) for t in (-1, 1)]
    # the wall behind the columns: wide door in the middle, windows with pale heads in two rows, tall niche windows by the ends
    v = b.side(*q, 's'); U = lambda u: u + (p[0] - q[0]); v.face(U(m - 1.35), U(m + 1.35), yf, 27.4, .03, 'dark', G1(1.35, 3.2, 2, 3, WH, lit=.6), 2, 1); v.box(U(m - 1.7), U(m + 1.7), 27.4, 27.9, 0, .2, C)
    LW = [(U(u), y, 1.35, h, 2, 2) for u in (m - 5.0, m + 5.0) for y, h in ((25.0, 1.9), (29.0, 2.3))] + [(U(m), 29.0, 1.5, 2.3, 2, 2), (U(m - 7.6), 29., 1.1, 2.3, 1, 2), (U(m + 7.6), 29., 1.1, 2.3, 1, 2)]; lays(v, LW, .02, C, None if b.lod else C, .35)
    for u in (m - 7.6, m + 7.6): A = ell(U(u), 27.5, .8, .8, 9, 0, math.pi) + [(U(u) - .8, 24.4), (U(u) + .8, 24.4)]; v.poly(ccw3(A), .03, 'enlcg')
    # the two flank pieces of the front: small stained window, balcony with balusters under a half-round head
    for a, c in ((0.15, p[0] - q[0] - .1), (v.L - (q[2] - p[2]) + .1, v.L - .1)):
        x = (a + c) / 2; v.box(a, c, 28.45, 28.95, 0, .3, C, always=True); lays(v, [(x, 25.2, .95, 1.5, 1, 1)], .02, C, None if b.lod else C, .3)
        if a < 1.: v.poly(ccw3(ell(x, 30.4, 1.35, .95, 11, 0, math.pi) + [(x - 1.35, 29.), (x + 1.35, 29.)]), .02, 'enmak'); v.box(x - 1.5, x + 1.5, 29.6, 29.75, .05, .3, C); b.lod or [v.box(x - 1.4 + .28 * j, x - 1.28 + .28 * j, 28.95, 29.6, .12, .24, C, bottom=False) for j in range(11)]
    # west side: the round-headed balcony again, then flat white half-columns between tall windows
    w = b.side(*q, 'w'); WL = w.L; x = WL - 2.7; w.box(x - 2.3, x + 2.3, 28.45, 28.95, 0, .35, C, always=True); w.poly(ccw3(ell(x, 30.4, 1.6, 1.05, 11, 0, math.pi) + [(x - 1.6, 29.), (x + 1.6, 29.)]), .02, 'enmak'); w.box(x - 1.8, x + 1.8, 29.6, 29.75, .05, .32, C); b.lod or [w.box(x - 1.7 + .28 * j, x - 1.58 + .28 * j, 28.95, 29.6, .12, .24, C, bottom=False) for j in range(13)]; lays(w, [(x, 25.2, 1.6, 1.9, 2, 2)], .02, C, None if b.lod else C, .3)
    H = [1. + 2.75 * j for j in range(5)]; [w.face(u - .42, u + .42, yf, 32., .1, C) if b.lod else w.box(u - .42, u + .42, yf, 32., 0, .32, C, None) for u in H]; b.lod or [(w.box(u - .55, u + .55, yf, yf + .3, 0, .45, C), w.box(u - .55, u + .55, 31.6, 32., 0, .5, C)) for u in H]; lays(w, [(u + 1.375, y, 1.25, h, 2, k_) for u in H[:-1] for y, h, k_ in ((24.9, 2.3, 2), (28.6, 2.9, 3))], .02, None, None if b.lod else C)
    # double stair before the porch: low blocks, pale balustrade, two lamps; the name board on the lawn
    if not b.lod:
        z0 = p[3]; balu(b, (s.p(3.4, 0, .1)[0], z0 - .12), (s.p(L - 3.4, 0, 0)[0], z0 - .12), yf, .95, C, .3)
        for t in (-1, 1):
            c_ = m + t * (m - 1.4); [s.box(c_ - 1.3, c_ + 1.3, low, yf - .33 * j, .3 * (j - 1) if j else 0, .3 * j if j else .01, ST) for j in range(1, 10)]; [s.box(c_ + e_ * 1.6 - .28, c_ + e_ * 1.6 + .28, low, yf - .5, 0, 2.0, ST, C) for e_ in (-1, 1)]
            l_ = s.p(m + t * 2.9, 0, .3); b.box(l_[0], low, l_[2], .8, yf + 1. - low, .8, ST, C); b.bar((l_[0], yf + 1., l_[2]), (l_[0], yf + 3.2, l_[2]), .05, 'enrtud', 5); b.lathe(l_[0], l_[2], [(.05, yf + 3.2), (.2, yf + 3.35), (.22, yf + 3.6), (.05, yf + 3.85)], 'lampglow', 8)
    n = b.side(-793.4, -108.6, -788.4, -108., 's'); [F(b.side(-793.4, -108.6, -788.4, -108., d), B, low, 22.3) for d in 'nesw']; b.top(rect(-793.4, -108.6, -788.4, -108.), 22.3, C); n.face(.35, 4.65, 21.2, 22.15, .02, 'enmak'); b.lod or ftext(n, "Anthony's", 2.5, 21.55, .52, .03, 'enmag', 'Georgia', 'italic' if False else 'bold', .05); b.lod or ftext(n, 'ANTIQUES & FINE ART', 2.5, 21.32, .15, .03, 'enmag', 'Arial', 'normal', .07) if False else None
# ---------------------------------------------------------------- the Violin Making School, 302 to 304 East (ways 595951608 and 595951738), and Peter Prier & Sons, 308 East (way/595951306), wuWGuacOEuI 82 to 100 s, xEuxbuI0ZPc 664 to 680 s. South sides: not seen; the painted picture on the west wall is only an ochre field here.
en('mvs', '#6b635a', .95, 'slate', .9, var=.6, alt=lin('#544d46'), grime=.35); en('mvb', '#3d2a1f', .8, 'wood', 2.); en('mvg', '#a8743a', .5); en('mvw', '#b9b7b0', .9, 'none', 3., course=.2, block=.4, joint=.008, js=.4, grime=.3); en('mvo', '#857a62', .92, 'plaster', 3., grime=.3); en('mvv', '#6e3420', .6); en('mvd', '#2f2621', .8, 'wood', 2.); en('mvr', '#4a453f', .92, 'slate', 1.8, grime=.3); en('mvc', '#b5b0a0', .9)
def violins(b):
    b.m = W = 'enmvw'; SH, BD, GD, VI = 'enmvs', 'enmvb', 'enmvg', 'enmvv'; b.small = .3; low, g = 14.6, 16.4; q = (-1035.6, -69.2, -1022.9, -48.2); y0, y1, y2 = 19.45, 20.35, 24.9; shut(b, q, low, y1, W)
    o, i = .75, .75; A, C_ = (q[0] - o, q[1] - o, q[2] + o, q[3] + .1), (q[0] + i, q[1] + i, q[2] - i, q[3] - .3); b.frustum(rect(*A), y1, rect(*C_), y2, SH, 'roofwhite'); b.lod or b.top(rect(*A), y1, 'enmvd', down=True)
    def vio(w, u, y, h, m, o_, txt=False):
        """The outline of a violin body: two round bouts and a waist."""
        S = [(0, 0), (.24, .02), (.33, .14), (.32, .3), (.2, .44), (.19, .54), (.27, .66), (.27, .86), (.16, .98), (0, 1.)]; w.poly(ccw3([(u + a * h, y + c * h) for a, c in S] + [(u - a * h, y + c * h) for a, c in S[-2:0:-1]]), o_, m)
    n, w, e = b.side(*q, 'n'), b.side(*q, 'w'), b.side(*q, 'e'); L = n.L
    # north front, u from the east: brown carved board the full width, glass with curtains, two glass doors
    n.box(-.3, L + .3, y0, y1 - .02, 0, .5, BD, always=True); b.lod or ltr(n, 'VIOLIN MAKING SCHOOL', L / 2, y0 + .22, .45, .5, .04, GD, None, 'Rockwell', 'bold', tol=.03, fit=7.6); P = [(.25, 2.9), (4.4, 7.4), (8.9, L - .3)]
    for a, c in P: n.face(a, c, low, g + .4, .02, 'enrtud'); glassy(n, a, c, g + .4, y0, 2, (), WF_, .02, blinds=.0) ; b.lod or [n.face(x, x + .55, g + .55, y0 - .1, .035, 'enmvc') for x in (a + .15, c - .7)]
    b.lod or [(door(n, u, g + .05, 1, 1., 2.4, .02, KF), n.face(u - .12, u + .12, g + 1.5, g + 1.62, .05, 'enmvg')) for u in (3.65, 8.15)]; n.face(3.15, 4.15, g + 2.5, y0, .02, 'dark') ; n.face(7.65, 8.65, g + 2.5, y0, .02, 'dark')
    # window strip in the mansard
    k = (o + i) / (y2 - y1); ob = lambda y: o - (y - y1) * k; a, c, v0, v1 = 4.2, L - 1.4, 21.9, 23.2; n.box(a, c, v0 - .12, v1 + .12, ob(v1) - .4, ob(v0) + .06, 'enmvd', always=True); n.face(a + .1, c - .1, v0, v1, ob(v0) + .07, 'dark', G1((c - a - .2) / 7, 1.3, 1, 1, BK, lit=.4, glass=SG), 7, 1)
    b.lod or vio(e, e.L - 2.2, g + 1.0, 1.5, VI, .02); w.box(-.3, w.L, y0, y1 - .02, 0, .5, BD, always=True); w.face(.3, 5.4, low, g + .4, .02, 'enrtud'); w.face(.3, 5.4, g + .4, y0, .02, 'enmeb'); b.lod or [w.box(x - .04, x + .04, g + .4, y0, .02, .07, ZF) for x in (.34, 2.0, 3.7, 5.36)]; w.face(5.6, w.L - .2, low, y0, .015, 'enmvo')
    # the white house of Peter Prier & Sons: dark gable, dark sashes, small white awning, the violin sign and the bronze player
    h = (-1021.8, -65.8, -1011., -54.4); W2 = 'enlhw' if False else 'enmvw'; DK, RF = 'enmvd', 'enmvr'; E, K = 23.4, 25.95; g2 = 16.75; [F(b.side(*h, d), W, low, E) for d in 'nesw']; roof_(b, *h, E, K, 'z', -1016.4, RF, .5); v = b.side(*h, 'n'); m = v.L / 2; v.poly([(0, E), (v.L, E), (m, K)], .02, DK); s2 = b.side(*h, 's'); s2.poly([(0, E), (v.L, E), (m, K)], 0, W)
    [v.poly(ccw3([(m + t * (m + .5), E - .42), (m + t * (m + .5), E - .1), (m, K + .1), (m, K - .3)]), .5, DK) for t in (-1, 1)]; b.lod or [b.quad([v.p(m + t * (m + .5), E - .25, .5), v.p(m, K, .5), v.p(m, K, 0), v.p(m + t * (m + .5), E - .25, 0)], v.N(-t * .3, -1, 0), DK) for t in (-1, 1)]; back = (-1021.8, -54.4, -1011., -49.); shut(b, back, low, 23.4, W, 'esw'); b.top(rect(*back), 23.4, 'roof')
    S_ = [(u, y, a_, h_, 2, 1) for u, y, a_, h_ in ((1.7, 20.9, 1.2, 1.7), (3.9, 20.9, 1.1, 1.7), (7.8, 20.9, 1.9, 1.7), (1.6, 17.6, 1.4, 1.7), (8., 17.6, 1.9, 1.9))]
    for u, y, a_, h_, nx, ny in S_: v.face(u - a_ / 2, u + a_ / 2, y, y + h_, .04, 'dark', G1(a_, h_, nx, 2, ZF and BK, fw=.09, lit=.45), 1, 1); b.lod or v.box(u - a_ / 2 - .12, u + a_ / 2 + .12, y - .1, y + h_ + .12, 0, .03, DK)
    if not b.lod:
        v.face(m - .4, m + .4, 24.0, 24.6, .03, 'dark'); door(v, 3.9, g2 + .1, 1, 1., 2.1, .02, 'enmvd'); wing(v, 3.2, 4.6, 19.2, 19.7, .9, 'enwhfr', .15); u = 6.0; v.box(u - .05, u + .05, 19.9, 20., 0, .9, 'enrtud'); vio(v, u, 17.9, 2.15, VI, .16); v.edge(ccw3(ell(u, 18.5, .6, .55, 14)), 0, .15, VI) if False else None; [ftext(v, t, u, y, .15, .17, 'enwhfr', 'Georgia', 'bold', .07) for t, y in (('PETER PRIER', 18.95), ('& SONS', 18.72), ('VIOLINS', 18.35))]
        v.box(7.5, 8.5, 18.8, 19.15, .06, .1, 'enmsk'); ftext(v, 'OPEN', 8., 18.87, .2, .11, 'redglow', 'Arial', 'bold', .06); X_ = v.p(6.6, 0, 2.2); b.box(X_[0], low, X_[2], .8, g2 + .5 - low, .8, 'enconcp', 'enconcp'); b.lathe(X_[0], X_[2], [(.2, g2 + .5), (.16, g2 + 1.), (.24, g2 + 1.35), (.2, g2 + 1.6), (.08, g2 + 1.7), (.13, g2 + 1.85), (.02, g2 + 2.02)], 'enmsk', 7); b.bar((X_[0] - .1, g2 + 1.5, X_[2] - .15), (X_[0] + .5, g2 + 1.62, X_[2] - .3), .04, 'enmsk', 4)
        zf = v.p(0, 0, 1.6)[2]; [b.bar((h[0], y, zf), (h[2], y, zf), .02, 'enwhfr', 3) for y in (g2 + .1, g2 + .85)]; [b.bar((h[0] + (h[2] - h[0]) * j / 40, g2 - .2, zf), (h[0] + (h[2] - h[0]) * j / 40, g2 + .85, zf), .012, 'enwhfr', 3) for j in range(41)]
# ---------------------------------------------------------------- 275 East, the white brick offices (way/595951935), wuWGuacOEuI 100 to 142 s. North and west: not seen.
en('mbw', '#a9a7a1', .9, 'none', 3., course=.1, block=.3, joint=.014, js=.8, var=.08, grime=.3); en('mbd', '#4a4b4e', .9, 'brick', 1.2, grime=.2); en('mbk', '#1e1f21', .5)
def brick275(b):
    b.m = W = 'enmbw'; D, K = 'enmbd', 'enmbk'; b.small = .4; low, g, R, T = 14.3, 16.2, 28., 28.9; q = (-1117.6, -139., -1075.7, -109.3); shut(b, q, low, T, W); lids(b, q, R, T, W); Y = (17.3, 20.95, 24.6)
    def wn(w, us): [w.face(u - .62, u + .62, y, y + 2.5, .02, 'dark', G1(1.24, 2.5, 1, 1, BK, lit=.35, glass=SG), 1, 1) for u in us for y in Y]; b.lod or [w.box(u - .66, u + .66, y - .1, y, 0, .05, W, bottom=False) for u in us for y in Y]
    s, e = b.side(*q, 's'), b.side(*q, 'e'); wn(e, (2.6, 8.0, 10.6, 15.0, 17.5, 20.0, 24.4, 27.2)); wn(s, (2.4, 6.2, 10., 13.8, 28.2, 32., 35.8, 39.6))
    for w in (s, e): b.lod or [w.box(0, w.L, y, y + .32, 0, .05, W) for y in (20.2, 23.85, 27.5)]; w.box(-.05, w.L + .05, T - .12, T + .04, -.3, .06, W, always=True)
    # the entrance: dark brick recess, glass, a steel canopy, ramp and rails
    a, c = 17.2, 24.6; s.face(a, c, low, 28.2, .03, D); [s.face(u - .55, u + .55, y, y + 2.5, .04, 'dark', G1(1.1, 2.5, 1, 1, BK, lit=.4, glass=SG), 1, 1) for u in (18.6, 20.9, 23.2) for y in Y[1:]]; s.face(a + .6, c - .6, 17.0, 19.7, .04, 'dark', G1(1.24, 2.7, 1, 1, BK, lit=.6, glass=SG), 5, 1); s.box(a + .2, c - .2, 20.0, 20.16, 0, 2.0, K, always=True); s.box(a - 1.5, c + 7.5, low, 16.95, 0, 2.0, CP_, always=True)
    if not b.lod:
        [s.box(a + .2, c - .2, 20.0, 20.25, o, o + .06, K) for o in (.6, 1.2, 1.97)]; [s.box(a + .2 + 1.4 * j, a + .28 + 1.4 * j, 19.9, 20.25, 0, 2., K) for j in range(6)]; [b.bar(s.p(c - .4, 16.95 + h, 1.95), s.p(c + 7.4, 16.95 + h, 1.95), .025, K, 3) for h in (.2, .45, .7, .95)]; [b.bar(s.p(c - .4 + 1.3 * j, 16.95, 1.95), s.p(c - .4 + 1.3 * j, 17.9, 1.95), .025, K, 3) for j in range(7)]; [s.box(a + .3, a + 2.7, low, 16.95 - .19 * j, 2. + .3 * (j - 1), 2. + .3 * j, CP_) for j in range(1, 4)]; [s.box(u - .1, u + .1, 19.7, 20.0, 0, .2, K) for u in (8.1, 30.1, 37.7)]
# ---------------------------------------------------------------- 257 East, the sand-coloured tower with the cut corners (ways 595951359 and 1526302277, 1526302278), wuWGuacOEuI 95 to 150 s. North: not seen.
en('mdc', '#8d8478', .9, 'concrete', 4., grime=.2); en('mdb', '#2f5a86', .45, 'metal', 2.); en('mdg', '#5b626d', .5)
def tower257(b):
    b.m = C = 'enmdc'; BL = 'enmdb'; b.small = .5; low, g, R, T = 14.0, 16.0, 68.8, 71.4; O = [(-1169.2, -179.8), (-1153.9, -179.8), (-1136.5, -162.3), (-1136.3, -126.8), (-1153.5, -109.3), (-1169.2, -109.3)]; O = cw(O); b.top(O, R, 'roof'); b.parapet(O, R, T - R, .4, C); H = 4.2; Y = [25.4 + H * k for k in range(11)]; GB_ = dict(glass=(.16, .20, .27), mirror=.4, lit=.35)
    for w in b.walls(O):
        L = w.L; N = w.N(); F(w, C, low, T); fr = L < 30 and abs(N[0]) > .1 and N[2] > .1; k = max(2, round(L / 1.7))
        [w.face(.5 if y < Y[-2] else 1.6, L - (.5 if y < Y[-2] else 1.6), y, y + 1.75, .03, 'dark', G1((L - 1.) / k, 1.75, 1, 1, (.09, .10, .12), fw=.05, **GB_), k, 1) for y in Y]; m = max(2, round(L / 5.)); [w.face(L * (j + .5) / m - 1.7, L * (j + .5) / m + 1.7, 21.9, 23.4, .03, 'dark', G1(1.7, 1.5, 1, 1, (.09, .10, .12), **GB_), 2, 1) for j in range(m)]
        n = max(1, round(L / 8.)); [w.face(L * j / n + .7, L * (j + 1) / n - .7, 16.2, 20.6, -.0 + .03, 'dark', G1(1.6, 4.4, 1, 1, (.09, .10, .12), **GB_), 4, 1) for j in range(n)]; b.lod or [w.box(max(0, L * j / n - .7), min(L, L * j / n + .7), low, 20.9, 0, .5, C) for j in range(n + 1)]; b.lod or w.box(0, L, 20.6, 21.3, 0, .5, C)
    # low wing to the west, blue steel arbour and the two number boards at the cut corner by the street
    p = (-1175.2, -179.8, -1169.2, -118.8); shut(b, p, low, 26.2, C, 'nsw'); b.top(rect(*p), 26.2, 'roof'); f = (-1149.5, -107.8, -1138.6, -106.9)
    [b.box(-1150. + 4.4 * j, low, -110.2 + 0., .35, 19.7 - low, .35, BL) for j in range(4)]; b.box(-1143.4, 19.7, -110.2, 14.2, .3, .35, BL, BL, bottom=True); b.lod or [b.box(-1149.9 + 1.17 * j, 20., -110.2, .12, .16, 1.7, BL, BL, bottom=True) for j in range(12)]
    for x, z in ((-1152.4, -107.4), (-1137.2, -108.6)): b.box(x, 15., z, 2.6, 4.0, .25, BL, BL); s = b.side(x - 1.3, z - .12, x + 1.3, z + .12, 's'); b.lod or ftext(s, '257', 1.3, 17.6, .85, .02, 'enwhfr', 'Arial', 'bold', .05)
    b.box(-1144.4, low, -107.9, 9.8, 17.1 - low, .5, 'enconcp', 'enconcp')
# ---------------------------------------------------------------- Bell Plaza, 250 East (ways 595951903, 1319343738 to 1319343740), wuWGuacOEuI 85 to 147 s: north and east; the west side of the tower like them; the names on it could not be read. South: not seen.
en('mpd', '#46515c', .4); en('mpw', '#a9aeb2', .8, grime=.2); en('mpr', '#9aa0a5', .6, 'metal', 2.)
def bellplaza(b):
    b.m = D = 'enmpd'; W = 'enmpw'; b.small = .5; low, R, T = 13.0, 81.4, 81.9; O = [(-1176.1, -45.2), (-1183.5, -40.), (-1203.2, -26.), (-1206.4, -23.8), (-1236.9, -23.6), (-1237., -43.4), (-1218.6, -57.2), (-1206., -66.6), (-1176.4, -67.1)]; O = cw(O); yb = 21.9; nF = 14; H = (T - .4 - yb) / nF
    b.top(O, R, 'roof'); b.parapet(O, R, T - R, .3, D); u_ = (-1217., -50., -1196., -36.); shut(b, u_, R, 85.2, 'enmpr'); b.top(rect(*u_), 85.2, 'roof'); b.lod or b.top(O, yb, W, down=True); I = grow(O, -2.2)
    for w in b.walls(O):
        L = w.L; k = max(1, round(L / 1.45)); w.face(0, L, yb, T, 0, 'dark', G1(L / k, H, 1, 1, (.10, .13, .16) if b.lod else (.34, .40, .46), fw=.32 if b.lod else .04, glass=(.50, .61, .68), mirror=.35, lit=.15), k, nF); [w.face(0, L, yb + H * j, yb + H * j + 1.15, .03, D) for j in range(nF)] if not b.lod else None; w.box(0, L, yb - 1.1, yb, -.5, .05, W, always=True); n = max(1, round(L / 7.5)); [w.box(L * j / n - .5, L * j / n + .5, low, yb - 1.1, -1.0, .02, W, always=not b.lod or j % 2 == 0) for j in range(n + 1)] if L > 4 and not b.lod else None
    for w in b.walls(I): w.face(0, w.L, low, yb, 0, 'dark', G1(1.8, 4., 1, 1, BK, lit=.5, glass=SG), max(1, round(w.L / 1.8)), 2)
    # the low triangle to the north-west and the three-storey one to the south-east, both in stone
    P1 = cw([(-1237., -43.4), (-1237.1, -70.1), (-1228.8, -70.1), (-1218.6, -57.2)]); [F(w, W, low, 19.8) for w in b.walls(P1)]; b.top(P1, 19.7, 'roofwhite'); P2 = cw([(-1173.8, -37.4), (-1181.9, -37.4), (-1183.5, -40.), (-1203.2, -26.), (-1199.6, -21.), (-1174., -21.)]); [F(w, W, low, 28.) for w in b.walls(P2)]; b.top(P2, 27.7, 'roofwhite')
# ---------------------------------------------------------------- the list
def LL(id, name, q, G, fn, ways, off=2., out=None, **k):
    """One landmark over the rectangle q: ground read round it on the four sides."""
    x0, z0, x1, z1 = q; xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
    return L_(id, name, (xm, zm), G, fn, gr((x0 - off, zm), (x1 + off, zm), (xm, z0 - off), (xm, z1 + off)), ways, out or [rect(*q)], **k)
LANDMARKS = [
    LL('paradise_palm_307e', 'Paradise Palm and E3 Modern', (-1013., 101., -985., 132.), 14.1, paradise, [595951975]),
    LL('ute_car_wash', 'Ute Car Wash', (-1036., 113.4, -1013.1, 122.3), 14.3, ute, [595952053]),
    LL('jitterbug_243e', 'Jitterbug Antiques, Abyss and D\'Anlii Tailoring', (-1178., 112.8, -1159.1, 132.), 12.6, jitter, [595951110]),
    LL('front_235e_300s', '235 to 241 East 300 South', (-1191., 121.2, -1178.6, 131.8), 12.1, front235, [595951166]),
    LL('henries_223e', 'Henries Dry Cleaners', (-1220., 111., -1197., 130.4), 12.0, henries, [595951409]),
    LL('flats_251e_300s', '251 East 300 South', (-1154., 101.2, -1141.5, 132.), 12.7, flats251, [595952013]),
    LL('broadway_birds', 'The cup and the birds, 300 South', (-1104., 156., -1102., 158.), 12.9, birds, []),
    LL('wells_fargo_381e', 'Wells Fargo, 381 East 300 South', (-860.4, 81.2, -833.6, 131.2), 16.6, wells, [595951729, 1116077508]),
    LL('burt_brothers_204e', 'Burt Brothers Tire & Service', (-1277., 172.2, -1231., 210.), 11.1, burt, [595951362]),
    LL('broadway_tower_230e', 'Broadway Tower Condominiums', (-1226.7, 168., -1195.5, 223.), 11.3, btower, [595951370, 1527724941, 1527724942, 1527724943, 1527724944, 1527724945], out=[[(-1226.7, 172.), (-1198., 172.), (-1198., 186.), (-1195.5, 186.), (-1195.5, 223.), (-1226.7, 223.)]]),
    LL('aslda_242e', '242 and 250 East 300 South', (-1192., 172., -1163., 214.5), 11.7, aslda, [595951195, 595951383], out=[[(-1192., 172.), (-1177., 172.), (-1174., 175.), (-1165.1, 175.), (-1165.1, 214.5), (-1185., 214.5), (-1185., 207.), (-1192., 207.)]]),
    LL('torrent_252e', 'Torrent Cycle', (-1165., 172., -1150.3, 207.), 12.1, torrent, [595952091]),
    LL('sampson_276e', 'Sampson Apartments', (-1097., 172., -1075., 185.4), 12.8, sampson, [595951557]),
    LL('justice_center_300e', 'Family Justice Center', (-1033.2, 183.6, -1009.2, 214.6), 13.9, justice, [595951660], out=[[(-1033.2, 183.6), (-1014.7, 183.6), (-1014.7, 188.), (-1009.4, 188.), (-1009.4, 213.4), (-1014.7, 214.6), (-1033.2, 214.6)]]),
    LL('ywca_322e', 'YWCA Utah', (-1007.1, 177.5, -981.5, 220.8), 14.4, ywca, [595951096]),
    LL('eccles_center_344e', 'Lolie Eccles Early Education Center', (-933., 171.6, -917.2, 213.), 15.4, eccles, [595951259]),
    LL('christ_scientist_352e', 'First Church of Christ, Scientist (former)', (-912.4, 179.6, -894.4, 207.5), 15.9, scientist, [595951108]),
    LL('house_352e_300s', '352 East 300 South, house', (-890., 176.4, -878.9, 194.5), 16., house352, [595951340]),
    LL('houses_362e_300s', '362 and 364 East 300 South', (-876.8, 173., -863.6, 194.7), 16.1, houses362, [595951430, 595951289]),
    LL('house_368e_300s', '368 East 300 South', (-862.4, 176.5, -850.6, 202.), 16.3, house368, [595951584]),
    LL('house_376e_300s', '376 East 300 South', (-848., 176., -833.2, 193.3), 16.4, house376, [595951328]),
    LL('public_safety_building', 'Salt Lake City Public Safety Building (former)', (-1033., -131.8, -987.4, -109.8), 17.1, safety, [127834901]),
    LL('shop_315e_200s', '315 East 200 South, empty shop', (-980.8, -139.8, -959.4, -109.4), 17.8, empty, [595952110]),
    LL('twilite_lounge', 'Twilite Lounge', (-920., -135.8, -909.6, -108.6), 18.9, twilite, [595952131]),
    LL('shops_353e_200s', '353 East 200 South', (-908.9, -145.3, -894.4, -116.), 19.3, shops353, [595951082]),
    LL('crown_burger_363e', 'Crown Burger', (-877.6, -137.6, -858.4, -109.8), 19.7, crown, [595951833]),
    LL('anthonys_401e', "Anthony's Fine Art (former Immanuel Baptist Church)", (-794.6, -146.8, -766., -110.), 20.8, anthony, [595951236], out=[[(-794.6, -146.8), (-767.6, -146.8), (-766., -136.), (-766., -118.6), (-770.5, -118.6), (-770.5, -110.), (-787.3, -110.), (-787.3, -118.6), (-791.6, -118.6), (-791.6, -136.), (-794.6, -136.)]]),
    LL('violins_302e', 'Violin Making School and Peter Prier & Sons', (-1035.6, -69.2, -1011., -48.2), 16.5, violins, [595951608, 595951738, 595951306]),
    LL('offices_275e_200s', '275 East 200 South', (-1117.6, -139., -1075.7, -109.3), 16.2, brick275, [595951935]),
    LL('bell_plaza', 'Bell Plaza', (-1237.1, -70.1, -1173.8, -21.), 15.2, bellplaza, [595951903, 1319343738, 1319343739, 1319343740], out=[[(-1237.1, -70.1), (-1228.8, -70.1), (-1218.6, -57.2), (-1206., -66.6), (-1176.4, -67.1), (-1176.1, -45.2), (-1173.8, -37.4), (-1174., -21.), (-1199.6, -21.), (-1237., -23.6)]]),
]
