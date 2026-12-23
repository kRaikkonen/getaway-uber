# The blocks east of Temple Square: Eagle Gate, the Church Administration Building, the Beehive House with the President's office, the Lion House; and the Masonic Temple
from kit import *
mat('egbronze', (.026, .031, .033), .42, 'none', 2., metal=.3, grime=.15)
mat('cagranite', (.375, .37, .355), .75, 'concrete', 3., course=.72, block=1.5, joint=.012, js=.35, grime=.35); mat('caplain', (.385, .38, .365), .7, 'concrete', 3., grime=.35); mat('caspandrel', (.10, .11, .105), .5, 'metal', 2.)
mat('bhwhite', (.42, .42, .395), .7, 'plaster', 2.6, grime=.25); mat('bhwall', (.375, .37, .33), .8, 'plaster', 2.6, grime=.3); mat('bhroof', (.055, .058, .06), .9, 'slate', 3., course=.18, block=.3, joint=.012, js=.5, alt=(.075, .075, .075), var=.6); mat('bhgreen', (.018, .032, .026), .6, 'wood', 1.6); mat('bhrubble', (.205, .198, .186), .9, 'concrete', 2.4, course=.40, block=.8, joint=.045, js=.45, grime=.4, alt=(.265, .255, .235), var=.35)
mat('mtbrick', (.31, .245, .17), .85, 'brick', 1.1, grime=.3); mat('mtstone', (.40, .33, .235), .8, 'concrete', 3., course=1.1, block=2.2, joint=.014, js=.3, grime=.35); mat('mtcolour', (.10, .15, .14), .7, 'plaster', 2.)
SASH = dict(glass=(.50, .56, .56), mirror=.13, frame=(.38, .38, .36), fw=.06, lit=.35, cool=.05, blinds=.5, room=1)

def gate(b):
    M = 'egbronze'; b.m = M; b.small = .1; b.floodf = lambda x, y, z, n: .55 if y > 5 else .2; c = (-1540., -599.7)
    def ring(p, d, w, h):                                                    # four corners of a rib's section at p: d along, w wide, h deep below
        l = math.hypot(*d); s = (-d[1] / l, d[0] / l); return [(p[0] + s[0] * w / 2, p[1], p[2] + s[1] * w / 2), (p[0] - s[0] * w / 2, p[1], p[2] - s[1] * w / 2), (p[0] - s[0] * w / 2 * .7, p[1] - h, p[2] - s[1] * w / 2 * .7), (p[0] + s[0] * w / 2 * .7, p[1] - h, p[2] + s[1] * w / 2 * .7)]
    def tube(R, f):
        for A, B_ in zip(R, R[1:]):
            m = [sum(q[k] for q in A + B_) / 8 for k in range(3)]
            for j in range(4):
                q = [A[j], A[(j + 1) % 4], B_[(j + 1) % 4], B_[j]]; e = [sum(v[k] for v in q) / 4 - m[k] for k in range(3)]; b.quad(q, tuple(e), M)
    for x, z in ((-1552.2, -603.8), (-1552.2, -595.2), (-1527.5, -604.1), (-1527.5, -595.2)):
        d = (c[0] - x, c[1] - z); L = math.hypot(*d); d = (d[0] / L, d[1] / L); pt = lambda s, y: (x + d[0] * s, y, z + d[1] * s)
        T = [(0, 5.75, 1.0, 1.35), (.10, 5.80, .95, 1.25), (.22, 6.0, .85, 1.1), (.38, 6.45, .75, .95), (.55, 7.15, .66, .82), (.72, 8.2, .58, .72), (.86, 9.4, .52, .64), (.975, 10.6, .48, .60)]; T = T[::2] + T[-1:] if b.lod else T
        tube([ring(pt(t * L - (.55 if t == 0 else 0), y), d, w, h) for t, y, w, h in T], 0)
        a = lambda y, r0, r1, w: [(x + d[0] * s_ - d[1] * w_, y, z + d[1] * s_ + d[0] * w_) for s_, w_ in ((r0, -w), (r1, -w), (r1, w), (r0, w))]       # the leg, wide above, narrow at its shoe
        P = [a(-.4, -.38, .38, .42), a(.35, -.38, .38, .42), a(.45, -.33, .33, .36), a(4.6, -.55, .75, .50), a(5.75, -.55, 1.5, .50)]
        for A, B_ in zip(P, P[1:]):
            for j in range(4): q = [A[j], A[(j + 1) % 4], B_[(j + 1) % 4], B_[j]]; m = [sum(v[k] for v in A + B_) / 8 for k in range(3)]; b.quad(q, tuple(sum(v[k] for v in q) / 4 - m[k] for k in range(3)), M)
    b.lathe(*c, [(.30, 9.5), (.62, 9.75), (.72, 10.2), (.74, 10.7), (.58, 11.05), (.34, 11.3), (.12, 11.4)], M, 10)      # the hive where the ribs meet
    b.lathe(c[0], c[1], [(.14, 11.3), (.32, 11.55), (.40, 11.9), (.30, 12.3), (.20, 12.5), (.02, 12.75)], M, 8, sz=1.25)
    for s in (-1, 1):                                                         # the wings, spread east and west, and the tail
        W = [(0., 12.05, .75), (.9, 12.42, .95), (1.9, 12.45, .85), (2.7, 12.15, .55), (3.15, 11.85, .15)]
        for (u0, y0, w0), (u1, y1, w1) in zip(W, W[1:]):
            q = lambda u, y, w, k: (c[0] + s * u, y, c[1] + k * w * .5 + .1); [b.quad([q(u0, y0 + o, w0, -1), q(u1, y1 + o, w1, -1), q(u1, y1 + o, w1, 1), q(u0, y0 + o, w0, 1)], (0, n, 0), M) for o, n in ((.06, 1), (-.06, -1))]; [b.quad([q(u0, y0 - .06, w0, k), q(u1, y1 - .06, w1, k), q(u1, y1 + .06, w1, k), q(u0, y0 + .06, w0, k)], (0, 0, k), M) for k in (-1, 1)]
    b.box(c[0], 11.5, c[1] - .75, .5, .1, .9, M); b.lathe(c[0], c[1] + .38, [(.17, 12.35), (.17, 12.6), (.03, 12.75)], M, 6)

def ionic(b, w, u, v0, v1, r, o):
    """A fluted Ionic column before a wall."""
    C = 'caplain'; w.box(u - r * 1.35, u + r * 1.35, v0, v0 + .35, o - r * 1.35, o + r * 1.35, C); x, y, z = w.p(u, 0, o); y = w.y0
    b.lathe(x, z, [(r * 1.28, y + v0 + .35), (r * 1.28, y + v0 + .6), (r * 1.05, y + v0 + .75), (r, y + v0 + 1.), (r * .97, y + v0 + (v1 - v0) * .45), (r * .84, y + v1 - 1.05)], C, 8 if b.lod else 20, flat=not b.lod)
    w.box(u - r * 1.0, u + r * 1.0, v1 - 1.05, v1 - .35, o - r * .9, o + r * .9, C); w.box(u - r * 1.32, u + r * 1.32, v1 - .35, v1, o - r * 1.1, o + r * 1.1, C, always=True)
    if not b.lod:
        for s in (-1, 1):                                                      # volutes: rolls lying back to front
            cx, cy, R = u + s * r * 1.08, v1 - .78, r * .50; n = 10; P = [(cx + R * math.cos(k * 2 * math.pi / n), cy + R * math.sin(k * 2 * math.pi / n)) for k in range(n)]
            for k in range(n): p, q = P[k], P[(k + 1) % n]; w.quad([(p[0], p[1], o + r * .95), (q[0], q[1], o + r * .95), (q[0], q[1], o - r * .95), (p[0], p[1], o - r * .95)], w.N((p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy, 0), C)
            w.disc(cx, cy, R, o + r * .9, o + r * .95, C, 10); w.disc(cx, cy, R * .45, o + r * .9, o + r * 1.05, C, 8)

def admin(b):
    G, C = 'cagranite', 'caplain'; b.m = G; b.small = .8; b.floodf = lambda x, y, z, n: .75 * max(.25, 1 - y / 40.); x0, z0, x1, z1 = -1647.6, -648.2, -1617.2, -598.8; Y0, Y1, Y2, H = 3.9, 14.9, 18.6, 23.0
    R = rect(x0, z0, x1, z1); base = Pat(4.3, Y0, 1.3, 3.0, .9, 3.1, .45, 0, 2, 1, **SASH)
    for d in 'nsew':
        w = b.side(x0, z0, x1, z1, d); L = w.L; long = d in 'ew'; n = 8 if long else 4; e = 5.0 if long else 4.7; m = (L - 2 * e) / (n + 1)
        w.face(0, L, -1.2, Y0, 0, G, None); w.face(e, L - e, .0, Y0 - .2, .02, G, Pat(m, Y0 - .2, m / 2 - .95, m / 2 + .95, .9, 3.1, .45, 0, 2, 1, **SASH), n + 1, 1); w.box(0, L, Y0 - .35, Y0, 0, .22, C)
        w.face(0, e, Y0, Y2, 0, G); w.face(L - e, L, Y0, Y2, 0, G)
        # the great order in antis: four floors of dark metal bays behind the columns
        D = 1.9; [w.quad([(u, Y0, 0), (u, Y0, -D), (u, Y1, -D), (u, Y1, 0)], w.N(s, 0, 0), G, None, [(0, Y0), (D, Y0), (D, Y1), (0, Y1)]) for u, s in ((e, 1), (L - e, -1))]; w.quad([(e, Y0, 0), (L - e, Y0, 0), (L - e, Y0, -D), (e, Y0, -D)], (0, 1, 0), C); w.quad([(e, Y1, 0), (L - e, Y1, 0), (L - e, Y1, -D), (e, Y1, -D)], (0, -1, 0), C)
        F = (Y1 - Y0) / 3; w.face(e, L - e, Y0, Y1, -D, G, Pat(m, F, m / 2 - 1.05, m / 2 + 1.05, .02, F - .02, .3, 0, 2, 2, glass=(.40, .50, .48), mirror=.14, frame=(.16, .17, .16), fw=.08, lit=.35, cool=.1, blinds=.45, room=0, span=1, spanc=(.10, .11, .105), top=0), n + 1, 3)
        if not b.lod: [w.box(e, L - e, Y0 + k * F - .55, Y0 + k * F + .25, -D, -D + .12, C) for k in (1, 2)]
        for k in range(n): ionic(b, w, e + m * (k + 1), Y0, Y1, .60, -.85)
        for u in (e - .55, L - e + .55): w.box(u - .5, u + .5, Y0, Y1, 0, .12, C)                # antae
        if d == 's':                                                          # the door
            c = L / 2; w.box(c - 1.9, c + 1.9, .0, 4.6, 0, .45, C, always=True); w.box(c - 2.3, c + 2.3, 4.5, 5.0, 0, .8, C, bottom=True); w.face(c - 1.1, c + 1.1, .3, 3.9, .47, 'bronze', Pat(2.2, 3.6, .1, 2.1, .05, 3.5, .12, 0, 2, 3, room=2, lit=1., cool=.05, glass=(.5, .45, .35), frame=(.10, .07, .04)))
            for k in range(3): w.box(c - 3.4 - k * .4, c + 3.4 + k * .4, -.6, .3 - k * .15, 0, 1.6 + k * .4, C)
        w.face(e, L - e, Y1, Y2, 0, C); w.box(0, L, Y1 + 1.0, Y1 + 1.12, 0, .10, C)
        w.face(0, L, Y2, H, -.75, G); w.box(0, L, H - .95, H - .7, -.75, -.55, C)
    b.moulding(R, 0, [(0, Y2 - 1.7), (.25, Y2 - 1.55), (.30, Y2 - 1.1), (1.15, Y2 - .95), (1.20, Y2 - .45), (1.45, Y2 - .1), (1.45, Y2 + .05), (-.75, Y2 + .15)], C)
    if not b.lod: [b.side(x0, z0, x1, z1, d).dentils(0, (z1 - z0 if d in 'ew' else x1 - x0), Y2 - 1.45, Y2 - 1.12, .25, .7, .55, .5, C) for d in 'sew']
    S = rect(x0 + .75, z0 + .75, x1 - .75, z1 - .75); b.top(S, 22.4, 'roofwhite'); b.parapet(S, 22.4, .7, .5, C); b.extrude(rect(-1636.9, -631., -1624.6, -606.2), 22.4, 27.2, 'white', 'roofwhite', Pat(4., 4.8, .9, 3.1, 1.2, 3.2, .1, 0, 2, 1, lit=.1)); b.extrude(rect(-1624.6, -634., -1618.6, -625.5), 22.4, 25.6, 'white', 'roofwhite')

def shuttered(b, w, u, y, ww=1.05, hh=1.9, sh='bhgreen', px=2, py=2, o=0.):
    w.face(u - ww / 2, u + ww / 2, y, y + hh, o + .03, 'bhwhite', Pat(ww, hh, .08, ww - .08, .08, hh - .08, .10, 0, px, py, **{**SASH, 'fw': .05}))
    if not b.lod: w.box(u - ww / 2 - .1, u + ww / 2 + .1, y + hh, y + hh + .14, o, o + .10, 'bhwhite'); w.box(u - ww / 2 - .1, u + ww / 2 + .1, y - .1, y, o, o + .12, 'bhwhite')
    if sh and not b.lod: [w.box(u + s * (ww / 2 + .30) - .26, u + s * (ww / 2 + .30) + .26, y, y + hh, o, o + .06, sh) for s in (-1, 1)]

def beehive(b):
    W, V, R = 'bhwhite', 'bhwall', 'bhroof'; b.m = V; b.small = .35; b.floodf = lambda x, y, z, n: .3; X0, X1, Z0, Z1 = -1575.6, -1558.5, -612.5, -598.5; E = 7.55; D = 2.5
    bx0, bx1, bz1 = X0 + 1.2, X1 - D, Z1 - D; b.extrude(rect(X0, Z0, X1, Z1), -1.4, .35, 'bhrubble', 'slab')
    body = rect(bx0, Z0, bx1, bz1); b.extrude(body, .35, E, V, None)
    for d, bays in (('s', 5), ('e', 3), ('w', 3)):
        w = b.side(bx0, Z0, bx1, bz1, d); m = w.L / bays
        for k in range(bays):
            for y in (1.05, 4.75):
                if d == 's' and k == 2: w.box(m * 2.5 - .75, m * 2.5 + .75, y - .65, y + 2.0, 0, .10, W); w.face(m * 2.5 - .5, m * 2.5 + .5, y - .6, y + 1.75, .12, 'bhgreen', Pat(1., 2.35, .15, .85, 1.4, 2.2, .05, 0, 2, 1, **SASH))
                else: shuttered(b, w, m * (k + .5), y)
    # the two-storey verandah: square giant posts, a railed gallery
    def posts(p, q, n, skip0=False):
        w = b.wall(p, q, 0) if 0 else None; L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        for k in range(n + 1):
            if skip0 and k == 0: continue
            x, z = p[0] + d[0] * L * k / n, p[1] + d[1] * L * k / n; b.box(x, .35, z, .42, E - .35, .42, W, None); b.box(x, E - .35, z, .58, .35, .58, W, None); b.box(x, .35, z, .56, .3, .56, W)
        if not b.lod:
            for k in range(int(L / .22)): t = (k + .5) * .22; b.box(p[0] + d[0] * t, 4.0, p[1] + d[1] * t, .06, .75, .06, W, None)
        c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); s = lambda t: (L if abs(d[0]) > .5 else t, L if abs(d[1]) > .5 else t); b.box(c[0], 4.72, c[1], s(.14)[0], .10, s(.14)[1], W, bottom=True); b.box(c[0], 3.95, c[1], s(.10)[0], .08, s(.10)[1], W)
    i = .3; posts((X0 + i, Z1 - i), (X1 - i, Z1 - i), 6); posts((X1 - i, Z1 - i), (X1 - i, Z0 + i), 4, True)
    for r in (rect(X0, bz1, X1, Z1), rect(bx1, Z0, X1, bz1)): b.extrude(r, 3.55, 3.9, W, 'slab'); b.quad([(p[0], 3.55, p[1]) for p in r], (0, -1, 0), W); b.quad([(p[0], E, p[1]) for p in r], (0, -1, 0), W)
    e = .35; b.extrude(rect(X0 - .1, Z0, X1 + .1, Z1 + .1), E, E + .5, W, None); b.extrude(rect(X0 - e, Z0 - e, X1 + e, Z1 + e), E + .5, E + .72, W, W, bottom=True) if 0 else b.extrude(rect(X0 - e, Z0 - e, X1 + e, Z1 + e), E + .5, E + .72, W, None); b.quad([(p[0], E + .5, p[1]) for p in rect(X0 - e, Z0 - e, X1 + e, Z1 + e)], (0, -1, 0), W)
    # truncated roof, pediments east and west, the deck with its cresting, chimneys, the lantern with the hive
    y0, yd, zm = E + .72, 10.3, -606.4; za, zb = zm - 3.0, zm + 2.8; xa, xb = X0 - e, X1 + e
    b.quad([(xa, y0, Z1 + e), (xb, y0, Z1 + e), (xb, yd, zb), (xa, yd, zb)], (0, 1, 1), R); b.quad([(xa, y0, Z0 - e), (xb, y0, Z0 - e), (xb, yd, za), (xa, yd, za)], (0, 1, -1), R)
    for x, s in ((X0, -1), (X1, 1)):
        P = [(x, y0, Z1 + e), (x, y0, Z0 - e), (x, yd + .1, za), (x, yd + 1.75, zm), (x, yd + .1, zb)]; b.quad([P[0], P[1], P[2], P[4]], (s, 0, 0), W); b.tri([P[4], P[2], P[3]], (s, 0, 0), W)
        for (ya_, za_), (yb_, zb_) in (((y0, Z1 + e), (yd + 1.75, zm)), ((y0, Z0 - e), (yd + 1.75, zm))): b.bar((x + s * .28, ya_, za_), (x + s * .28, yb_, zb_), .26, W); b.bar((x + s * .1, ya_ + .15, za_), (x + s * .1, yb_ + .15, zb_), .24, W)
        b.bar((x + s * .28, y0 + .05, Z1 + e), (x + s * .28, y0 + .05, Z0 - e), .2, W)
        w = b.side(X0, Z0, X1, Z1, 'e' if s > 0 else 'w'); c = w.L / 2; w.poly([(c - .75, y0 + 1.3), (c + .75, y0 + 1.3), (c, y0 + 2.05)], .05, 'dark')
        for z in (zm - 3.1, zm + 2.6): b.box(x - s * 1.4, y0 + 1., z, 1.0, 13.6 - y0 - 1. - .0, .75, 'bhwall', 'dark'); b.box(x - s * 1.4, 13.3, z, 1.15, .3, .9, 'bhwall')
        b.quad([(x, yd, zb), (x, yd, za), (x - s * 2.2, yd + 1.9, za), (x - s * 2.2, yd + 1.9, zb)], (s, 1, 0), R)
    dk = rect(X0 + 1.9, za, X1 - 1.9, zb); b.extrude(dk, yd - .4, 12.0, W, 'roof'); b.extrude(rect(X0 + 1.7, za - .2, X1 - 1.7, zb + .2), 11.9, 12.1, W, 'roof')
    if not b.lod:
        for w in b.walls(dk): w.y0 = 12.1; [w.box(k * .45, k * .45 + .05, 0, .62, -.1, -.05, 'bhwhite') for k in range(int(w.L / .45) + 1)]; w.box(0, w.L, .42, .47, -.1, -.05, 'bhwhite')
    q = rect(-1569.4, -608.4, -1565.6, -604.6); b.extrude(q, 12.0, 14.5, W, None, Pat(1.9, 2.5, .55, 1.35, .7, 1.9, .1, 0, 2, 2, **SASH)); b.extrude(rect(-1569.7, -608.7, -1565.3, -604.3), 14.5, 14.8, W, 'roof'); b.lathe(-1567.5, -606.5, [(.62, 14.8), (.66, 15.05), (.60, 15.35), (.44, 15.65), (.2, 15.85), (.02, 15.9)], 'bhwhite', 10)
    if not b.lod:
        for w in b.walls(q): w.y0 = 14.8; [w.box(k * .47, k * .47 + .07, 0, .5, .0, .07, W) for k in range(9)]; w.box(0, w.L, .45, .52, 0, .08, W)
    # the rear wing, higher windows, its hipped roof
    r = [(-1572.4, -635.2), (-1563.4, -635.2), (-1563.4, -626.1), (-1561.1, -626.1), (-1559.7, -623.), (-1559.7, -617.3), (-1561.1, -614.6), (-1561.1, Z0), (-1572.4, Z0)]; b.extrude(r, -1., 8.4, V, None)
    for d, us in (('e', (2.4, 5.4, 8.2)), ('w', (3., 7., 11., 15., 19.))):
        for u in us:
            w = b.side(-1572.4, -635.2, -1559.7 if d == 'e' else -1563., Z0, d)
            if d == 'e': w = b.wall((-1559.7, -617.3), (-1559.7, -623.), 0) if u == us[0] else None
            if w is None: continue
            for k in ((w.L * .25, w.L * .75) if d == 'e' else (u,)): [shuttered(b, w, k, y, sh=None) for y in (1.0, 4.6)]
    b.moulding(r, 0, [(0, 7.9), (.15, 8.0), (.35, 8.25), (.35, 8.45), (0, 8.5)], W); b.frustum(rect(-1572.7, -628., -1560.6, Z0 + 1.5), 8.45, rect(-1567.6, -623.5, -1564.6, Z0 + 1.5), 11.6, R, R); b.extrude(rect(-1572.4, -635.2, -1563.4, -626.1), 4.4, 5.0, W, 'roof') if 0 else b.gableroof(-1572.7, -635.5, -1563.1, -627., 8.45, 1.6, 'z', R, V)
    # the President's office and its little neighbour: two gables behind one porch
    for x0, x1, h, rd, y in ((-1593., -1583.4, 4.2, 3.0, -1.), (-1583.4, -1575.6, 3.6, 2.0, -1.)):
        b.extrude(rect(x0, -608.4, x1, -597.7), y, h, V, None); b.gableroof(x0, -608.6, x1, -597.68, h, rd, 'z', R, V, .3); b.bar((x0 - .3, h - .1, -597.5), ((x0 + x1) / 2, h + rd, -597.5), .13, W); b.bar((x1 + .3, h - .1, -597.5), ((x0 + x1) / 2, h + rd, -597.5), .13, W); w = b.side(x0, -608.4, x1, -597.7, 's'); L = w.L
        if rd > 2.5: [shuttered(b, w, L / 2 + s * 1.25, h + .15, .95, 1.35, None) for s in (-1, 1)]
        for k in range(3): u = L * (k + .5) / 3; w.box(u - .62, u + .62, .3 if k == 1 else .75, 2.85, 0, .08, W) if not b.lod else None; w.face(u - .5, u + .5, .3 if k == 1 else .85, 2.75, .10, W, Pat(1., 2.45 if k == 1 else 1.9, .08, .92, .9 if k == 1 else .06, 2.35 if k == 1 else 1.84, .08, 0, 3, 3, **SASH))
    b.quad([(-1593.4, 3.55, -597.7), (-1576.2, 3.55, -597.7), (-1576.2, 3.15, -595.3), (-1593.4, 3.15, -595.3)], (0, 1, .1), R); b.quad([(-1593.4, 3.4, -597.7), (-1576.2, 3.4, -597.7), (-1576.2, 3.0, -595.3), (-1593.4, 3.0, -595.3)], (0, -1, 0), W); b.box(-1584.8, 3., -595.35, 17.2, .22, .12, W); b.extrude(rect(-1593.4, -597.7, -1576.2, -595.2), -1., .25, 'bhrubble', 'wood')
    for k in range(7): b.box(-1593.1 + k * 2.78, .25, -595.5, .16, 2.8, .16, W, None)
    b.box(-1583.6, 4.2, -602.5, .9, 3.6, .9, V, 'dark')

def lion(b):
    W, V, R = 'bhwhite', 'bhwall', 'bhroof'; b.m = V; b.small = .4; b.floodf = lambda x, y, z, n: .3; x0, x1, z0, z1, xr = -1609.0, -1594.4, -636.2, -601.3, -1600.6; E = 6.7; H = 11.4; Q = rect(x0, z0, x1, z1)
    b.extrude(Q, -1.6, 1.4, 'bhrubble', None); b.extrude(Q, 1.4, E, V, None); b.box((x0 + x1) / 2, 1.4, z1 + .02, x1 - x0, .16, .1, W); b.extrude(rect(-1603.7, -640.3, x1, z0), -1.6, 6.4, V, None); b.gableroof(-1604., -640.6, x1 + .3, z0 + 1., 6.4, 3.9, 'z', R, V)
    for z, s in ((z1, 1), (z0, -1)): b.tri([(x0, E, z), (x1, E, z), (xr, H, z)], (0, 0, s), V)
    e = .4
    for x, s in ((x0 - e, -1), (x1 + e, 1)):
        k = (H - E) / abs((x0 if s < 0 else x1) - xr); y = E - k * e; b.quad([(x, y, z0 - e), (x, y, z1 + e), (xr, H, z1 + e), (xr, H, z0 - e)], (s, 1, 0), R); b.quad([(x, y - .12, z0 - e), (x, y - .12, z1 + e), (xr, H - .2, z1 + e), (xr, H - .2, z0 - e)], (-s, -1, 0), W)
        for z in (z0 - e, z1 + e): b.bar((x, y - .1, z), (xr, H - .1, z), .15, W)
        b.bar((x, y - .1, z0 - e), (x, y - .1, z1 + e), .1, W)
    # ten steep gables along the west, twice as many small gothic lights
    n = 10; m = (z1 - z0) / n; w = b.side(x0, z0, x1, z1, 'w'); we = b.side(x0, z0, x1, z1, 'e'); yv = 6.3; yp = 8.7; xi = lambda y: x0 + (y - E) / ((H - E) / (xr - x0))
    for k in range(n):
        c = z0 + (k + .5) * m; a = m * .42; b.tri([(x0, yv, c - a), (x0, yv, c + a), (x0, yp, c)], (-1, 0, 0), V); u = abs(c - w.p(0, 0)[2])
        for s in (-1, 1): b.quad([(x0 - .4, yv - .25, c + s * (a + .15)), (x0 - .4, yp + .12, c), (xi(yp) + .3, yp + .12, c), (xi(yv), yv - .1, c + s * (a + .15))], (0, 1, s * 1.4), R); b.bar((x0 - .42, yv - .3, c + s * (a + .15)), (x0 - .42, yp + .06, c), .08, W)
        w.face(u - .42, u + .42, 5.6, 7.7, .03, W, Pat(.84, 2.1, .08, .76, .08, 2.0, .10, 3, 2, 2, **SASH)); [shuttered(b, w, u, y, 1.0, 1.75) for y in (2.2,)]; w.face(u - .45, u + .45, -.2, .9, .03, W, Pat(.9, 1.1, .08, .82, .08, 1.02, .1, 0, 2, 1, **SASH))
        if k < 7: [shuttered(b, we, 8 + k * 3.6, y, 1., 1.75) for y in (2.2, 4.6)]
    w = b.side(x0, z0, x1, z1, 's'); f = lambda x: abs(x - w.p(0, 0)[0])
    for x in (-1606.8, -1603.9, -1598.0, -1596.0): shuttered(b, w, f(x), 2.1, 1., 1.9); 
    for x in (-1605.4, -1603., -1600.6, -1598.2, -1596.0): shuttered(b, w, f(x), 5.1, .95, 1.7)
    for x in (-1602., -1599.4): shuttered(b, w, f(x), 8.1, .8, 1.3)
    # the porch and the lion upon it
    c = -1600.8; b.extrude(rect(c - 2.2, z1, c + 2.2, z1 + 3.0), -1., .9, 'bhrubble', 'slab'); b.extrude(rect(c - 2.3, z1, c + 2.3, z1 + 3.1), 3.9, 4.5, W, W); b.quad([(c - 2.3, 3.9, z1), (c + 2.3, 3.9, z1), (c + 2.3, 3.9, z1 + 3.1), (c - 2.3, 3.9, z1 + 3.1)], (0, -1, 0), W)
    for x in (c - 1.95, c + 1.95):
        for z in (z1 + 2.75, z1 + .3): b.box(x, .9, z, .34, 3.0, .34, W, None)
    w.face(f(c) - .6, f(c) + .6, .9, 3.6, .04, 'bhgreen', Pat(1.2, 2.7, .1, 1.1, 1.5, 2.5, .08, 0, 2, 2, **SASH)); [b.box(c, -.9 - .0, z1 + 3. + .35 * (k + 1) - .2, 3.0, 1.55 - k * .32, .36, 'slab') for k in range(4)]
    S = 'cagranite'; z = z1 + 1.9; b.box(c, 4.5, z, .8, .2, 2.1, S); b.frustum(rect(c - .32, z - .85, c + .32, z + .35), 4.7, rect(c - .22, z - .75, c + .22, z + .3), 5.25, S, S); [b.box(c + k * .24, 4.7, z + .65, .17, .2, .75, S) for k in (-1, 1)]; [b.lathe(c + k * .3, z - .6, [(.24, 4.7), (.22, 4.95), (.05, 5.15)], S, 6) for k in (-1, 1)]     # a couchant lion
    b.lathe(c, z + .38, [(.24, 4.75), (.33, 5.05), (.35, 5.35), (.27, 5.6), (.05, 5.7)], S, 8, sz=.8); b.box(c, 5.12, z + .72, .26, .34, .22, S); b.box(c, 5.12, z + .86, .16, .16, .14, S)
    for x, zz, h in ((-1604.6, -606., 12.6), (-1597., -612., 12.4), (-1604., -622., 12.4), (-1597., -630., 12.4)): b.box(x, 7.4, zz, .9, h - 7.4, .9, V, 'dark'); b.box(x, h - .25, zz, 1.1, .25, 1.1, V)

def masonic(b):
    K, S, C = 'mtbrick', 'mtstone', 'mtcolour'; b.m = K; b.small = .7; b.floodf = lambda x, y, z, n: .6 * max(.1, 1 - y / 26.)
    M = [(-223.7, -538.8), (-166.7, -538.6), (-166.5, -502.6), (-187.3, -502.5), (-187.3, -501.3), (-219.2, -501.2), (-219.2, -503.3), (-224.5, -503.3), (-224.5, -508.5), (-223.6, -508.5)]; H = 20.4
    slot = lambda m, d=.45: Pat(m, 11.6, m / 2 - .62, m / 2 + .62, .3, 11.2, d, 0, 2, 5, fw=.08, frame=(.10, .15, .14), glass=(.45, .48, .42), mirror=.12, lit=.4, cool=.05, blinds=.5, room=1, span=1, spanc=(.13, .19, .17))
    def cavetto(P, y, o=.9, h=1.5): b.moulding(P, 0, [(0, y - h - .35), (.16, y - h - .3), (.16, y - h - .05), (.02, y - h), (.10, y - h * .6), (.35, y - h * .25), (o, y - .12), (o, y), (-.3, y)], S)
    b.extrude(M, -2., 3.4, S, None); b.extrude(M, 3.4, H + .0, K, 'roofwhite'); b.moulding(M, 0, [(0, 3.2), (.22, 3.3), (.22, 3.6), (0, 3.75)], S); cavetto(M, H + .75, .7, 1.4); b.parapet(M, H, .75, .4, S)
    for w in b.walls(M):
        if w.L < 12: continue
        n = max(3, round((w.L - 4) / 4.6)); m = (w.L - 4) / n; w.face(2, w.L - 2, 5.0, 16.6, .02, K, slot(m), n, 1); w.face(2, w.L - 2, .2, 2.9, .02, S, Pat(m, 2.7, m / 2 - .62, m / 2 + .62, .6, 2.2, .35, 0, 2, 1, **SASH), n, 1)
        if not b.lod: [(w.box(2 + (k + .5) * m + s * .95 - .22, 2 + (k + .5) * m + s * .95 + .22, 4.6, 16.4, 0, .16, S), None) for k in range(n) for s in (-1, 1)]; [w.box(2 + (k + .5) * m - 1.35, 2 + (k + .5) * m + 1.35, 16.3, 17.2, 0, .28, S) for k in range(n)]
    b.extrude(rect(-212.5, -544.2, -174.4, -538.6), -1., 17.6, K, 'roofwhite', None); b.extrude(rect(-196., -531., -188.6, -526.), H, 23., K, 'roof')
    # the pylon of the entrance: battered, lotus columns in a deep portal, the winged sun over it
    px0, px1, pz0, pz1 = -198.0, -186.9, -510.2, -498.2; P = rect(px0, pz0, px1, pz1); T = rect(px0 + .7, pz0 + .5, px1 - .7, pz1 - .7); y1 = 22.3
    w = b.side(px0, pz0, px1, pz1, 's'); c = w.L / 2; pw, ph = 2.75, 11.4
    for d in 'new': q = b.side(px0, pz0, px1, pz1, d); t = .7 if d != 'n' else .5; q.quad([(0, -2, 0), (q.L, -2, 0), (q.L - .7, y1, -t), (.7, y1, -t)], None, S)
    f = lambda v: -.7 * max(0, v) / y1
    for u0, u1, v0, v1 in ((0, c - pw, -2, ph), (c + pw, w.L, -2, ph), (0, w.L, ph, y1)):
        g = lambda u, v: (min(max(u, .7 * max(0, v) / y1), w.L - .7 * max(0, v) / y1), v, f(v)); w.quad([g(u0, v0), g(u1, v0), g(u1, v1), g(u0, v1)], None, S)
    dp = -3.2; [w.quad([(u, 0, 0), (u, 0, dp), (u, ph, dp), (u, ph, f(ph))], w.N(s, 0, 0), S, None, [(0, 0), (-dp, 0), (-dp, ph), (0, ph)]) for u, s in ((c - pw, 1), (c + pw, -1))]; w.quad([(c - pw, ph, 0), (c + pw, ph, 0), (c + pw, ph, dp), (c - pw, ph, dp)], (0, -1, 0), C); w.face(c - pw, c + pw, 0, ph, dp, S); w.face(c - 1.3, c + 1.3, 1.4, 5.6, dp + .06, 'bronze', Pat(2.6, 4.2, .1, 2.5, .05, 4.1, .1, 0, 2, 3, room=2, lit=1., cool=0., glass=(.55, .45, .3), frame=(.1, .07, .04))); w.face(c - 1.6, c + 1.6, 6.6, 10.4, dp + .05, C, Pat(3.2, 3.8, .1, 3.1, .1, 3.7, .1, 0, 4, 3, room=2, lit=1., cool=0., glass=(.55, .45, .3), frame=(.1, .12, .1)))
    for s in (-1, 1):
        x, _, z = w.p(c + s * 1.55, 0, -.9); b.lathe(x, z, [(.75, .0), (.75, 1.5), (.52, 1.55), (.60, 2.3), (.56, 7.8), (.50, 8.6), (.60, 8.75), (.95, 9.9), (1.0, 10.15), (.62, 10.2), (.62, ph)], S, 8 if b.lod else 14)
    w.box(c - pw - .5, c + pw + .5, ph, ph + .5, -.5, .25, S); w.box(c - pw - .7, c + pw + .7, ph + .5, ph + 1.7, -.6, .55, S, always=True); w.disc(c, ph + 1.1, .42, .5, .64, 'gold'); [w.poly([(c + s * .4, ph + .85), (c + s * 2.9, ph + 1.05), (c + s * 2.9, ph + 1.4), (c + s * .4, ph + 1.4)][::s], .6, C) for s in (-1, 1)]
    cavetto(T, 23.0, .8, 1.6); b.top(T, 22.6, 'roof'); b.extrude(rect(-196.2, -510.5, -189.4, -503.2), 20.4, 27.3, K, 'roof'); cavetto(rect(-196.2, -510.5, -189.4, -503.2), 28.0, .5, 1.1); b.top(rect(-196.2, -510.5, -189.4, -503.2), 27.6, 'roof')
    for r in (rect(-225.3, -509.3, -218.4, -502.3),): b.extrude(r, -2, 22.0, S, 'roof'); cavetto(r, 22.9, .6, 1.4); b.top(r, 22.4, 'roof')
    # steps between two sphinxes
    for k in range(8): b.box((px0 + px1) / 2, -2., pz1 + .35 + .36 * k, 6.6, 3.3 - k * .22, .37, S)
    for s in (-1, 1):
        x = (px0 + px1) / 2 + s * 4.4; b.box(x, -2., pz1 + 1.9, 2.1, 4.0, 4.6, S); y = 2.0; z = pz1 + 1.9
        b.box(x, y, z - .5, 1.05, 1.0, 2.6, S); [b.box(x + k * .36, y, z + 1.3, .3, .42, 1.5, S) for k in (-1, 1)]; b.frustum(rect(x - .55, z + .1, x + .55, z + 1.1), y + .4, rect(x - .42, z + .3, x + .42, z + .95), y + 1.7, S); b.frustum(rect(x - .62, z + .25, x + .62, z + .95), y + 1.45, rect(x - .34, z + .35, x + .34, z + .95), y + 2.55, S, S); b.box(x, y + 1.75, z + .98, .42, .6, .2, S)
LANDMARKS = [
    dict(id='eagle_gate', name='Eagle Gate', at=(-1540., -599.7), ground=1325.7, fn=gate, flood=(1., .85, .62), refs=[(-1552, -599, 1325.7)], outline=rect(-1540.5, -600.2, -1539.5, -599.2)),
    dict(id='church_admin', name='Church Administration Building', at=(-1632.4, -623.5), ground=1324.4, fn=admin, flood=(1., .92, .78), refs=[(-1632, -594, 1324.8)], outline=rect(-1646, -647, -1619, -600)),
    dict(id='beehive_house', name='Beehive House', at=(-1570., -611.), ground=1325.5, fn=beehive, flood=(1., .86, .64), refs=[(-1566, -594, 1325.6)], outline=[rect(-1574, -611, -1560, -600), rect(-1571, -634, -1564, -612), rect(-1592, -607, -1577, -599)]),
    dict(id='lion_house', name='Lion House', at=(-1601.7, -619.), ground=1324.6, fn=lion, flood=(1., .86, .64), refs=[(-1601, -596, 1324.9)], outline=rect(-1607, -638, -1596, -603))]
