# Cathedral of the Madeleine, 1909: Kyune sandstone, two crowned towers, rose window, copper roofs
from kit import *
mat('kyune2', (.165, .127, .098), .92, 'concrete', 2.6, course=.42, block=.9, joint=.045, js=.5, grime=.55, alt=(.205, .155, .118), var=.55); mat('kyune2s', (.245, .195, .142), .85, 'plaster', 2.4, course=.5, block=1.2, joint=.02, js=.3, grime=.5, alt=(.235, .19, .152), var=.3); mat('cap', (.42, .38, .32), .8, 'plaster', 2., grime=.4)
mat('greencopper', (.085, .112, .102), .6, 'metal', 2.4, course=30., block=.55, joint=.05, js=.4, grime=.5)
ST = dict(room=2, glass=(.5, .5, .55), mirror=.07, lit=.9, cool=.2, blinds=0, frame=(.24, .20, .16), fw=.12); LV = dict(room=2, glass=(.12, .11, .1), mirror=.04, lit=0., blinds=0, frame=(.2, .165, .13), fw=.1)
R, S, XC = 'kyune2', 'kyune2s', -988.6

def gablets(w, c, h, v0, v1, o0, o1, m, both=True):
    """The two raking copings of a gable: from c +- h at v0 to c at v1."""
    for s in (-1, 1): w.quad([(c + s * h, v0, o1), (c, v1, o1), (c, v1, o0), (c + s * h, v0, o0)], None, m)

def tower(b, x0, x1, z0, z1):
    for w in b.walls(rect(x0, z0, x1, z1)):
        L, c = w.L, w.L / 2
        w.face(0, L, -3, 1.4, 0, S); rows(w, [(1.4, 7.6, 1, 2.0, 1., 3.6, 1, 1, 2, ST), (7.6, 13.3, 3, .9, 1.7, 2.6, 1, 1, 1, LV)], R)
        tw = [Hole(c + q * 1.35, 19.3, 1.6, 5.6, 1, .55, Pat(1, 1, px=1, py=4, **ST), trim=(.35, .16), sill=(.2, .3, .2), mat=S) for q in (-1, 1)]; w.holes(0, L, 13.3, 26.2, tw, R)
        be = Hole(c, 30., 2.7, 6.9, 1, .7, Pat(1, 1, px=2, py=7, **LV), trim=(.5, .2), sill=(.3, .4, .25), mat=S, seg=10); w.holes(0, L, 26.2, 38.3, [be], R)
        if not b.lod: w.box(c - .13, c + .13, 30., 34.9, -.6, -.2, S); w.disc(c, 35.6, .62, -.65, -.3, S, 12)
        for y, h, o in ((1.4, .4, .3), (13.4, .4, .3), (19., .5, .3), (26.2, .35, .25), (29.6, .5, .35), (38.4, .5, .55)): w.box(0, L, y - h, y, 0, o, S)
        w.dentils(.8, L - .8, 26.6, 28.9, 0, .28, .62, .5, S); w.dentils(.8, L - .8, 37.3, 37.95, 0, .35, .55, .5, S)
        for q in (0, 1):                                                     # corner buttresses with their gablets
            a = q * (L - 1.5); w.box(a, a + 1.5, -3, 18.6, 0, .85, R); w.box(a, a + 1.5, 18.6, 29.4, 0, .6, R); w.box(a + .1, a + 1.4, 29.4, 37.6, 0, .35, R)
            if not b.lod:
                for y, o in ((18.6, .95), (29.4, .7)): w.gable(a - .1, a + 1.6, y, 1.6, o, S); gablets(w, a + .75, .85, y, y + 1.6, 0, o, S)
        # the crown: a gabled dormer on each side between corner turrets
        g = 1.85; h = Hole(c, 39.6, 1.3, 3.5, 1).ring(6); w.face(0, L, 38.3, 41.4, -.35, R)
        w.poly([(c - g, 38.3), (c + g, 38.3), (c + g, 43.2), (c, 46.2), (c - g, 43.2)], .1, R, [] if b.lod else [h]); w.poly(h, .12 if b.lod else -.25, 'dark', pat=Pat(1.1, 3.3, px=2, py=3, **LV), uv0=(c - .55, 39.6))
        gablets(w, c, g + .15, 43., 46.5, -.9, .25, 'cap')
        for s in (-1, 1): w.quad([(c + s * g, 38.3, .1), (c + s * g, 38.3, -.9), (c + s * g, 43.2, -.9), (c + s * g, 43.2, .1)], w.N(s, 0, 0), R)
        w.quad([(c - g, 38.3, -.9), (c + g, 38.3, -.9), (c + g, 43.2, -.9), (c - g, 43.2, -.9)], w.N(0, 0, -1), R); w.s.tri([w.p(c - g, 43.2, -.9), w.p(c + g, 43.2, -.9), w.p(c, 46.2, -.9)], w.N(0, 0, -1), R); w.box(0, L, 41., 41.5, -.5, -.1, S)
        if not b.lod: w.box(c - .08, c + .08, 46.4, 47.5, -.3, -.15, 'cap'); w.box(c - .3, c + .3, 47., 47.15, -.3, -.15, 'cap')
    b.top(rect(x0, z0, x1, z1), 40.3, 'roofdark')
    for x in (x0 + .55, x1 - .55):
        for z in (z0 + .55, z1 - .55): b.lathe(x, z, [(1.05, 37.6), (1.1, 38.6), (.92, 38.9), (.92, 42.2), (1.15, 42.6), (1.15, 43.)], R, 10); b.lathe(x, z, [(1.12, 43.), (.75, 43.5), (.7, 43.8), (.42, 44.5), (.2, 45.2), (.33, 45.6), (0, 45.9)], 'cap', 10)
        for z, q in ((z0, -1), (z1, 1)):
            if not b.lod: b.bar((x, 38.1, z + q * .5), (x, 38.2, z + q * 1.9), .16, S)

def front(b):
    """The gabled front between the towers: portals under gables, the rose, a small triple light."""
    zf = -604.4; w = b.wall((-980.9, zf), (-996.3, zf)); L, c = w.L, w.L / 2; rose = Hole(c, 14.0, 6.4, 6.4, 4); r = rose.ring(5 if b.lod else 12); tri3 = [] if b.lod else [Hole(c + s * 1.3, 25.2, .95, 2.2 + (s == 0), 1).ring(5) for s in (-1, 0, 1)]
    w.poly([(0, -3), (L, -3), (L, 23.8), (c, 32.4), (0, 23.8)], 0, R, [r] + tri3); d = 0 if b.lod else .6
    w.poly(r, -d, 'dark', pat=Pat(6.4, 6.4, 0, 6.4, 0, 6.4, .0, 0, 1, 1, .0, room=2, glass=(.4, .5, .6), mirror=.07, lit=1., cool=.3), uv0=(c - 3.2, 14.)); gablets(w, c, c + .1, 23.9, 32.6, -.7, .3, S)
    if not b.lod:
        g = rose.ring(12, .55); w.edge(r, -d, 0, S, True, .7); w.band(r, g, .2, S, closed=True); w.edge(g, 0, .2, S)
        for k in range(12): a = k * math.pi / 6; b.bar(w.p(c + .75 * math.cos(a), 17.2 + .75 * math.sin(a), -.45), w.p(c + 3.1 * math.cos(a), 17.2 + 3.1 * math.sin(a), -.45), .085, S); a2 = a + math.pi / 12; w.disc(c + 2.55 * math.cos(a2), 17.2 + 2.55 * math.sin(a2), .28, -.6, -.4, S, 6)
        w.disc(c, 17.2, .85, -.6, -.35, S, 12); h = Hole(c, 13.6, 7.9, 8.2, 1); q = h.ring(12); g = h.ring(12, .5); q, g = q[1:] + q[:1], g[1:] + g[:1]; w.band(q, g, .3, S); w.edge(g, 0, .3, S, closed=False); w.edge(q, 0, .3, S, True, closed=False)
        for h in tri3: w.edge(h, -.4, 0, S, True, .7); w.poly(h, -.4, 'dark')
        w.box(c - 2.6, c + 2.6, 24.8, 25.2, 0, .3, S); w.box(0, L, 11.6, 12.0, 0, .35, S); w.box(c - .16, c + .16, 32.4, 35., -.4, -.1, 'cap'); w.box(c - .75, c + .75, 33.7, 34., -.4, -.1, 'cap')
        for s in (-1, 1):
            for k in range(8): w.box(c + s * (.9 + k * .82) - .2, c + s * (.9 + k * .82) + .2, 31. - k * .92, 31.5 - k * .92, 0, .22, S)
    pz = -602.2; b.extrude(rect(-996.3, -604.4, -980.9, pz), -3, 2.6, S, S); y0 = 2.6
    for u, wd, hh, ap in ((-988.6, 5.6, 5.4, 11.4), (-993.6, 3.9, 3.6, 8.2), (-983.6, 3.9, 3.6, 8.2)):
        q = b.wall((u + wd / 2, pz), (u - wd / 2, pz)); c = wd / 2; ev = y0 + hh * .85; h = Hole(c, y0, wd * .58, hh, 1); k = h.ring(5 if b.lod else 10); pn = Pat(1, 1, px=2, py=3, fw=.1, frame=(.1, .045, .025), room=2, glass=(.5, .3, .2), mirror=.04, lit=.3)
        q.poly([(0, y0), (wd, y0), (wd, ev), (c, ap), (0, ev)], 0, R, [k]); q.poly(k, 0 if b.lod else -1.4, 'wood', pat=like(pn, h.w, h.h), uv0=(c - h.w / 2, y0))
        if not b.lod:
            q.edge(k, -1.4, 0, S, True, .65)
            for g0, o in ((0, .16), (.3, .3)): A, B2 = h.ring(10, g0), h.ring(10, g0 + .28); A, B2 = A[1:] + A[:1], B2[1:] + B2[:1]; q.band(A, B2, o, S); q.edge(B2, 0, o, S, closed=False)
        gablets(q, c, c + .15, ev - .2, ap + .2, -2.3, .4, 'greencopper')
        for s in (-1, 1): q.quad([(c + s * c, y0, 0), (c + s * c, y0, -2.2), (c + s * c, ev, -2.2), (c + s * c, ev, 0)], q.N(s, 0, 0), R); b.lathe(u + s * c, pz + .1, [(.32, y0), (.32, ev - .3), (.4, ev), (0, ev + 1.2)], S, 8)
    for k in range(9): b.box(XC, -3, pz + .4 + k * .42, 13. + k * .3, 5.6 - k * .6, .9, S)

def cathedral(b):
    b.m = R; b.small = .5; b.floodf = lambda x, y, z, n: .5 * math.exp(-max(y, 0) / 22.) + .15
    tower(b, -1004., -996.3, -612., -603.5); tower(b, -980.9, -973.2, -612., -603.5); front(b)
    EV, RI = 18.3, 30.2; x0, x1 = -1000.2, -976.9
    for d in 'ew':
        w = b.side(x0, -634., x1, -612., d); rows(w, [(-4, 5.5, 3, 1.3, 5.6, 2., 1, 1, 1, ST), (5.5, EV - 1.2, 3, 2.7, 1.4, 7.6, 1, 2, 4, ST)], R); w.face(0, w.L, EV - 1.2, EV, 0, S); w.dentils(0, w.L, EV - .9, EV - .4, 0, .3, .55, .5, S); w.box(0, w.L, EV - .4, EV, 0, .5, S)
        for k in range(4): u = min(max(k * w.L / 3, .5), w.L - .5); w.box(u - .55, u + .55, -4, 12.5, 0, .9, R); w.box(u - .4, u + .4, 12.5, 16.2, 0, .5, R); w.box(u - .8, u + .8, 5., 5.5, 0, 1., S)
        if not b.lod:
            for k in range(3): h = Hole((k + .5) * w.L / 3, 6.9, 2.7, 7.6, 1); r, g = h.ring(8), h.ring(8, .4); r, g = r[1:] + r[:1], g[1:] + g[:1]; w.band(r, g, .18, S); w.edge(g, 0, .18, S, closed=False)
        t = b.side(-1003.4, -649., -974.1, -634., d); L = t.L; c = L / 2; t.face(0, L, -4, 5.5, 0, R); t.holes(0, L, 5.5, 18.8, [Hole(c, 7.2, 4.4, 9., 1, .6, Pat(1, 1, px=3, py=5, **ST), trim=(.6, .2), mat=S, seg=10)], R); b.tri([t.p(0, 18.8), t.p(L, 18.8), t.p(c, 27.2)], t.N(), R); t.box(0, L, 5.1, 5.5, 0, .3, S); t.box(0, L, 18.4, 18.8, 0, .25, S); gablets(t, c, c + .2, 18.7, 27.6, -.7, .3, S)
        for s in (-1, 1): u = c + s * (c - .6); t.box(u - .6, u + .6, -4, 16., 0, .7, R)
        for z, q in ((-634., 1), (-649., -1)): x = -1003.4 if d == 'w' else -977.1; b.quad([(x, -4, z), (x + 3.0, -4, z), (x + 3.0, 18.8, z), (x, 18.8, z)], (0, 0, q), R, None, [(0, 0), (3, 0), (3, 22.8), (0, 22.8)])
    b.gableroof(x0 - .4, -649.3, x1 + .4, -604.8, EV, RI - EV, 'z', 'greencopper', None, 0, False); b.gableroof(-1003.6, -649.2, -973.9, -633.8, 18.8, 8.4, 'x', 'greencopper', None, 0, False)
    w = b.wall((x0, -649.), (x1, -649.)); w.face(0, w.L, -4, EV, 0, R); b.tri([w.p(0, EV), w.p(w.L, EV), w.p(w.L / 2, RI)], w.N(), R)
    ap = [(-996.0, -649.), (-996., -654.), (-991.9, -658.8), (-985.6, -658.8), (-981.2, -654.), (-981.2, -649.)]
    for a, c in zip(ap[:-1], ap[1:]): w = b.wall(a, c); w.face(0, w.L, -4, 6., 0, R); w.face(0, w.L, 6, 17., 0, R, Pat(4.5, 11, 1.2, 3.3, 1.5, 9., .4, 1, 2, 4, **ST), 1, 1); w.box(0, w.L, 16.5, 17., 0, .4, S); b.tri([w.p(0, 17., .3), w.p(w.L, 17., .3), (XC, 24.6, -650.)], None, 'greencopper')
    for x in (-1003.2, -980.9): b.extrude(rect(x, -660, x + 7.1, -649), -4, 8.6, R, None, Pat(3.5, 6, 1.1, 2.4, 1.8, 4.4, .3, 1, 1, 2, **ST), 1); b.hip(rect(x, -660, x + 7.1, -649), 8.6, 3., 3.4, 'greencopper', 'greencopper', .3)
    if not b.lod:
        for z in (-616., -622.5, -629.):
            for s in (-1, 1): x = XC + s * 5.2; b.gableroof(min(x, x - s * 3), z - .9, max(x, x - s * 3), z + .9, 25.6, 1.1, 'x', 'greencopper', None, .1, False); b.box(x - s * 1., 23.5, z, 2., 2.1, 1.5, 'dark')
    z = -641.3; t = math.pi / 8; o8 = lambda p, m='greencopper': b.lathe(XC, z, p, m, 8, t, t + 2 * math.pi, True); o8([(2.0, 26.5), (2.0, 31.2), (2.2, 31.4), (1.85, 31.6)]); o8([(1.7, 31.6), (1.7, 34.2)], 'dark'); o8([(2.25, 34.1), (2.0, 34.6), (1.3, 37.), (.75, 39.6), (.42, 41.2), (.5, 41.4), (.2, 41.7), (.5, 42.3), (.15, 42.8), (.35, 43.3), (0, 43.7)])
    if not b.lod: [b.bar((XC + math.cos(t + k * math.pi / 4) * 1.9, 31.4, z + math.sin(t + k * math.pi / 4) * 1.9), (XC + math.cos(t + k * math.pi / 4) * 1.9, 34.3, z + math.sin(t + k * math.pi / 4) * 1.9), .12, 'greencopper') for k in range(8)]

LANDMARKS = [dict(id='madeleine', name='Cathedral of the Madeleine', at=(-988.6, -630.), ground=1336.6, fn=cathedral, flood=(1.0, .78, .5), refs=[(-988, -595, 1334.1), (-1010, -608, 1334.8), (-1010, -640, 1338.9), (-968, -640, 1339.)], outline=rect(-1003, -659, -974, -603))]
