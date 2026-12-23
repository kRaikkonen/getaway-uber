# Buildings the user named themself, 400 East to 700 East between 100 South and 300 South.
# Heights and outlines: 2023 lidar (about 1 m further south and east than the OpenStreetMap outlines). Looks: the rows of tools/city/street_facts/east.json and the
# videos named at each building, watched in the player; Y is metres above 1291 m, lifted() sets it on the landmark's ground. Faces nobody has seen are plain walls on purpose.
import kit
from shops import *
def calm(c, k=.62, g=.42): y = .3 * c[0] + .6 * c[1] + .1 * c[2]; return tuple(round(k * (v + (y - v) * g), 4) for v in c)
def en(n, h, r=.88, layer='none', tile=3., **k):
    """A colour read off a sunlit video frame; brick comes out too bright and too red in the game's light unless it is calmed."""
    c = lin(h); q = layer == 'brick' or n in ('pstone', 'psmooth', 'pbrown', 'pplast', 'pannex', 'dbrick', 'dspan', 'gplast', 'ywood')
    if q and k.get('alt'): k['alt'] = calm(k['alt'])
    return mat('en' + n, calm(c) if q else c, r, layer, tile, **{'grime': .25, **k})
def win(w, h, px=1, py=1, fw=.06, frame=(.62, .62, .60), lit=.35, mirror=.2, glass=(.34, .39, .42), **k): return Pat(w, h, .02, w - .02, .02, h - .02, .05, k.pop('arch', 0), px, py, fw, frame, **{**dict(room=2, glass=glass, mirror=mirror, lit=lit, cool=.35, blinds=.4), **k})
DK = dict(frame=(.03, .03, .033), blinds=.1)
def panes(w, hs, o=0.):
    for h in hs:
        if h.pane and h.w * h.h > 1.2: a, c = h.x - h.w / 2, h.x + h.w / 2; w.quad([(a, h.y, o + .04), (c, h.y, o + .04), (c, h.y + h.h, o + .04), (a, h.y + h.h, o + .04)], w.N(), h.back or 'dark', like(h.pane, h.w, h.h), [(0, 0), (h.w, 0), (h.w, h.h), (0, h.h)])
def wall(w, u0, u1, v0, v1, hs, m, o=0., trimmat=None):
    """Wall.holes near; far away only the panes, laid on a plain wall."""
    if not w.s.lod: return w.holes(u0, u1, v0, v1, hs, m, o, trimmat)
    w.face(u0, u1, v0, v1, o, m); panes(w, hs, o)
def sill(w, hs, m, g=.08, out=.08, t=.12):
    if not w.s.lod: [w.box(h.x - h.w / 2 - g, h.x + h.w / 2 + g, h.y - t, h.y, 0, out, m, bottom=False) for h in hs]
def flat(b, poly, y, top, m='slab', roof='roofwhite', t=.3): b.top(poly, y, roof); b.parapet(poly, y, top - y, t, m)
def units(b, L, y, m='machine'): [b.box(x, y, z, a, t - y, d, m) for x, z, a, d, t in L]
def F(w, m, y0, y1): w.face(0, w.L, y0, y1, 0, m)
def skin(b, q, m, hint=(0, 1, 0)):
    """A quad or triangle whose normal looks the way of hint."""
    n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); n = n / (np.linalg.norm(n) or 1); n = tuple(n if np.dot(n, hint) > 0 else -n); b.quad(q, n, m) if len(q) == 4 else b.tri(q, n, m)
def balk(w, u0, u1, y, o, m, h=1., step=.26, slab=None, d=1., t=.24):
    """A balcony: slab edge, upright bars, hand rail; o: how far its front stands out, d: how deep the slab is."""
    b = w.s
    if slab: w.box(u0, u1, y - t, y, o - d, o, slab, always=True)
    if b.lod: return
    w.box(u0, u1, y + h - .05, y + h, o - .07, o - .02, m, bottom=False); n = max(2, round((u1 - u0) / step))
    for k in range(n + 1): u = u0 + (u1 - u0) * k / n; w.face(max(u - .018, u0), min(u + .018, u1), y, y + h - .05, o - .04, m)
# ---------------------------------------------------------------- The Stansbury, 710 East 200 South (spAurbhXXg8 38.3 to 39.7 s; xEuxbuI0ZPc 917 to 929 s)
en('sbrick', '#a97a55', layer='brick', tile=1.2, alt=lin('#9d6e4a'), var=.3); en('sconc', '#cfc8ba', layer='concrete', tile=3., grime=.25); en('sbar', '#cbccc7', .5); en('sgrey', '#8f9391', layer='concrete', tile=3.); en('white', '#dedcd4', .7, 'plaster', 3.)
def stansbury(b):
    import named_fix; wall = named_fix.fwall
    b.m = 'ensbrick'; b.small = .5; B, C, R = 'ensbrick', 'ensconc', 'ensbar'; x0, x1, z0, z1 = -58.2, -29.4, -59.6, -31.6; low, Y0, H, n = 33., 42.3, 2.8, 8; top = Y0 + n * H; S = [Y0 + k * H for k in range(n)]
    door = win(4.2, 2.35, 4, 1, .05, lit=.45, mirror=.12); slot = win(1.4, 2.3, 1, 2, .07, lit=.4)
    def wide(u, W): return [Hole(u + W / 2, y + .02, W, H - .27, 0, 1.25, door, C) for y in S]
    def thin(u, W): return [Hole(u + W / 2, y + .1, W, 2.4, 0, .14, slot, C) for y in S]
    def rails(w, u, W, glazed=()):
        for k, y in enumerate(S):
            if n - 1 - k in glazed: w.face(u + .02, u + W - .02, y, y + H - .25, -.12 if not b.lod else .05, 'enwhite', win(W, H, 4, 2, .06, lit=.5, mirror=.25)); w.box(u - .06, u + W + .06, y - .24, y, -.1, .14, C, always=True)
            else: balk(w, u - .06, u + W + .06, y, .14, R, slab=C, d=.3)
    def ledges(w, u, W): [w.box(u - .15, u + W + .15, y - .22, y, 0, .16, C) for y in S]
    if b.lod:                                                                                                       # far away each stack is one pale strip with a pattern of panes and slab edges
        def strip(w, u, W, q): p = like(q, W, H - .3); p.r[1] = H; w.face(u, u + W, Y0 - .25, top - .25, .08, C, p, 1, n)
        wide = thin = lambda u, W: []; rails = lambda w, u, W, glazed=(): strip(w, u, W, door); ledges = lambda w, u, W: strip(w, u, W, slot)
    # west, from the north corner: narrow stack at the corner, brick, wide balconies, fin, narrow stack, broad brick panel, and the same again
    w = b.side(x0, z0, x1, z1, 'w'); T = ((3.6, 4.2, 8.7, 1.5), (16.2, 4.2, 21.3, 1.5)); hs = thin(.25, 1.1); [hs.extend(wide(u, W) + thin(u2, W2)) for u, W, u2, W2 in T]; wall(w, 0, w.L, Y0, top, hs, B)
    ledges(w, .25, 1.1); [(rails(w, u, W, (3, 5) if u < 9 else (1, 4)), ledges(w, u2, W2), w.box(u + W + .12, u2 - .12, Y0, top, 0, .3, B, always=True)) for u, W, u2, W2 in T]
    # south, from the west: corner stack, brick, two wide stacks beside a fin (the western one partly glazed in), brick, narrow stack, brick to the east corner
    w = b.side(x0, z0, x1, z1, 's'); L = w.L; hs = wide(.35, 1.9) + wide(7.4, 5.4) + wide(13.5, 5.4) + thin(22.2, 1.6); wall(w, 0, L, Y0, top, hs, B); rails(w, .35, 1.9); rails(w, 7.4, 5.4, (1, 2, 3, 4)); rails(w, 13.5, 5.4); ledges(w, 22.2, 1.6); w.box(12.9, 13.4, Y0, top, 0, .35, B, always=True)
    # north (xEuxbuI0ZPc 918.7 and 924 s, at a flat angle past the spruce): six metres of brick from the west corner, then white-edged balconies one above the other in two stacks; what lies east of them and the east side are not seen
    w = b.side(x0, z0, x1, z1, 'n'); u1, u2 = L - 11.8, L - 18.3; wall(w, 0, L, Y0, top, wide(u1, 5.4) + wide(u2, 5.4), B); rails(w, u1, 5.4, (2, 5)); rails(w, u2, 5.4, (3,)); w.box(u1 - .95, u1 - .15, Y0, top, 0, .3, B, always=True); F(b.side(x0, z0, x1, z1, 'e'), B, Y0, top)
    Q = rect(x0, z0, x1, z1); G = grow(Q, .35); b.top(G, Y0 - .45, C, down=True); b.extrude(G, Y0 - .45, Y0 - .02, C, C); b.top(G, top, C, down=True); b.extrude(G, top, top + 1.0, C, C); I = grow(Q, -.9); b.extrude(I, top + 1.0, top + 1.7, 'ensgrey', None, win(3.4, .7, 3, 1, .06, lit=.2, **DK)); K = grow(Q, .45); b.extrude(K, top + 1.7, top + 1.95, C, 'roofwhite'); b.top(K, top + 1.7, C, down=True)
    units(b, [(-42.2, -47.5, 8., 3.4, 69.8), (-43., -41.5, 4.6, 2.8, 69.6)], top + 1.95, 'ensgrey')
    # the open parking level: pale columns round the edge, a set-back core, a low grey concrete wall in front on the street sides
    for i in range(6):
        for j in range(5):
            if i in (0, 5) or j in (0, 4): b.box(x0 + .6 + (x1 - x0 - 1.2) * i / 5, low, z0 + .6 + (z1 - z0 - 1.2) * j / 4, .55, Y0 - .4 - low, .55, C)
    b.extrude(rect(x0 + 7, z0 + 6, x1 - 1.5, z1 - 6), low, Y0 - .4, 'ensgrey', None)
    for d in 'nw': w = b.side(x0 - .3, z0 - .3, x1, z1, d); [w.box(a, c, low, 39.7 if d == 'w' else 40.6, -.25, 0, 'ensgrey', always=True) for a, c in (((2., 13.), (14.2, 24.)) if d == 'w' else ((1., 24.),))]
    b.extrude(rect(-46., -64.2, -35., -59.6), low, 41.9, 'ensgrey', 'roofwhite')
# ---------------------------------------------------------------- Mount Tabor Lutheran Church, 175 South 700 East, 1963, Charles D. Peterson (spAurbhXXg8 39.9 to 40.5 s; xEuxbuI0ZPc 917 to 925 s)
en('tbrick', '#a55a40', layer='brick', tile=1.2, alt=lin('#94503a'), var=.3); en('tcone', '#cfcabd', .8, 'metal', 3., grime=.35); en('tslat', '#3f4a48', .75, 'metal', 2.); en('tfin', '#596663', .8); en('tdark', '#332b29', .9)
def tabor(b):
    b.m = 'entbrick'; b.small = .4; cx, cz, low = -51.8, -126.8, 38.2; n = 40 if not b.lod else 16; B, W = 'entbrick', 'entcone'; R = 10.3; P = lambda a, r, y: (cx + r * math.cos(a), y, cz + r * math.sin(a))
    b.lathe(cx, cz, [(R, low), (R, 44.0)], B, n); b.lathe(cx, cz, [(R, 44.0), (R - .25, 44.02)], W, n); b.lathe(cx, cz, [(R - .25, 44.0), (R - .25, 46.15)], 'entdark', n, pat=win(1.05, 2.1, 3, 1, .05, lit=.6, mirror=.12, frame=(.42, .40, .36), blinds=0.))
    b.lathe(cx, cz, [(R - .3, 46.1), (11.45, 46.2), (11.5, 46.5), (11.2, 46.62), (5.4, 47.55)], W, n)          # soffit, edge and the shallow cone
    b.lathe(cx, cz, [(5.45, 47.4), (4.7, 49.2), (4.1, 52.55)], 'entslat', 24); b.lathe(cx, cz, [(4.1, 52.5), (4.6, 52.6), (4.65, 52.9), (4.4, 53.05), (0, 53.15)], W, 24)
    b.bar((cx, 53.1, cz), (cx, 54.2, cz), .045, 'dark'); b.bar((cx - .25, 53.85, cz), (cx + .25, 53.85, cz), .04, 'dark')
    if not b.lod:
        for k in range(36): a = k * math.pi / 18; b.bar(P(a, 5.5, 47.45), P(a, 4.18, 52.5), .06, 'entfin', 3)
        for k in range(24):
            for j in (-1, 0, 1):
                a = k * math.pi / 12 + j * .035; x, _, z = P(a, R + .03, 0); tx, tz = -math.sin(a) * .07, math.cos(a) * .07
                if not 1.9 < a < 2.9: b.quad([(x + s * tx, y, z + s * tz) for s, y in ((-1, 42.6), (1, 42.6), (1, 43.9), (-1, 43.9))], (math.cos(a), 0, math.sin(a)), 'entdark')
    # the recessed round-headed door to the south-west under its small white hood
    a = math.radians(140); w = b.radial(cx + math.cos(a) * (R + .15), cz + math.sin(a) * (R + .15), math.cos(a), math.sin(a), 1.6); h = Hole(1.6, 39.9, 2.4, 2.9, 1, .12, win(2.4, 2.9, 2, 1, .08, arch=1, lit=.6, **DK), B)
    if b.lod: w.face(.4, 2.8, 39.9, 42.6, .05, 'entdark')
    else: w.holes(.1, 3.1, low, 43.3, [h], B); Q = h.ring(8, .28)[2:]; I = h.ring(8, 0.)[2:]; w.band(I, Q, .75, 'enwhite'); w.edge(Q, 0, .75, 'enwhite', closed=False); w.edge(I, 0, .75, 'enwhite', True, closed=False); [w.quad([(u, low, -.6), (u, low, 0), (u, 43.3, 0), (u, 43.3, -.6)], w.N(e, 0, 0), B) for u, e in ((.1, -1), (3.1, 1))]; w.quad([(.1, 43.3, -.6), (3.1, 43.3, -.6), (3.1, 43.3, 0), (.1, 43.3, 0)], (0, 1, 0), B)
    # the low flat wing to the north, its neck and the porch on posts
    for q, y in ((rect(-60., -149.5, -39.5, -144.), 44.6), (rect(-58., -145., -45., -136.), 44.2)): b.extrude(q, low, y - .5, B, None); b.extrude(grow(q, .5), y - .5, y, W, 'roofwhite'); b.top(grow(q, .5), y - .5, W, down=True)
    w = b.side(-60., -149.5, -39.5, -144., 'w'); w.face(.6, w.L - .6, 41.3, 43.6, .03, 'entdark', win(1.5, 2.3, 1, 1, lit=.5, **DK))
    [b.bar((x, low, z), (x, 44.1, z), .07, 'enwhite') for x, z in ((-60.3, -143.6), (-60.3, -139.8), (-60.3, -136.2))]; b.box(-59.4, 44.1, -140., 3., .28, 8.4, W, bottom=True)
    # white garden walls at the corner; the lettering could be read only in part and is left out
    b.box(-62.6, low, -113.6, .3, 41.2 - low, 4.6, 'enwhite', a=math.radians(35)); b.box(-57., low, -111.2, 2.6, 40.8 - low, .3, 'enwhite')
# ---------------------------------------------------------------- 279 South 700 East (spAurbhXXg8 37.95 to 38.73 s)
en('abrick', '#8a4f3e', layer='brick', tile=1.2, alt=lin('#7a4435'), var=.3); en('abrick2', '#a0644e', layer='brick', tile=1.2); en('acream', '#e2ddd0', .8, 'plaster', 3.); en('aplinth', '#b7aa90', layer='concrete', tile=2.6); en('astone', '#8b867c', layer='stone', tile=2.6)
for n, h in (('sunr', '#b8382e'), ('suny', '#d9a531'), ('sunb', '#3d6fa8')): en(n, h)
def a279(b):
    b.m = 'enabrick'; b.small = .4; x0, x1, z0, z1 = -66.7, -39.1, 121., 131.9; B, C = 'enabrick', 'enacream'; low, pl, top = 31.2, 34.6, 44.4; Y = (35.5, 38.35, 41.0); h = 1.5
    D, S = win(1.9, h, 4, 1, .07, lit=.45), win(1.0, h, 1, 2, .07, lit=.45); N = win(.65, 1.0, 1, 1, .07, lit=.3)
    w = b.side(x0, z0, x1, z1, 'w'); hs = [Hole(u, y, 1.5 if u < 4 else 1.9, h, 0, .14, D, C) for u in (2.1, 8.7) for y in Y] + [Hole(5.3, Y[2], .6, 1.1, 0, .14, N, C), Hole(5.3, 38.0, 1.5, 1.6, 0, .2, win(1.5, 1.6, 3, 1, .06, lit=.5), C), Hole(5.3, 34.65, 1.3, 2.3, 0, .35, win(1.3, 2.3, 2, 1, .08, lit=.7, **DK), 'enastone')]; wall(w, 0, w.L, pl, 42.7, hs, B); sill(w, hs[:7], C)
    if not b.lod:
        for s in (-1, 1): w.box(5.3 + s * .95 - .2, 5.3 + s * .95 + .2, 34.6, 37.1, 0, .16, 'enastone')
        w.box(4.0, 6.6, 37.1, 37.4, 0, .28, 'enastone'); T = [(4.1, 37.4), (6.5, 37.4), (5.3, 37.95)]; w.poly(T, .24, 'enastone'); w.edge(T, 0, .24, 'enastone')
        for k in range(6): a0, a1 = k * math.pi / 6, (k + 1) * math.pi / 6; w.poly([(5.3, 39.75), (5.3 + .8 * math.cos(a0), 39.75 + .95 * math.sin(a0)), (5.3 + .8 * math.cos(a1), 39.75 + .95 * math.sin(a1))], .04, ('ensunr', 'ensuny', 'ensunb')[k % 3])
        balk(w, 4.5, 6.1, 38.0, .25, 'tsblack', .8, .18, d=.25)
    [b.extrude(rect(x0 - .4 - .38 * (k + 1), z0 + 4.3, x0, z0 + 6.4), low, 34.6 - .3 * (k + .2), C, C) for k in range(4 if not b.lod else 1)]
    w = b.side(x0, z0, x1, z1, 's'); hs = []
    for u, W in ((1.9, 1.), (5.2, 1.9), (8.2, .65), (11., 1.9), (14.1, .65), (17., 1.9), (20.1, .65), (23., 1.9), (25.8, 1.)): hs += [Hole(u, y + (.35 if W < .8 else 0), W, h if W > .8 else 1., 0, .14, D if W > 1.5 else S if W > .8 else N, C) for y in Y]
    wall(w, 0, w.L, pl, 42.7, hs, B); sill(w, [q for q in hs if q.w > .8], C, out=.07)
    for y in Y[1:]: balk(w, .8, 3.2, y - .15, .95, 'tsblack', .85, .16, C, .95, .2)
    for d in 'ne': F(b.side(x0, z0, x1, z1, d), B, pl, 42.7)
    Q = rect(x0, z0, x1, z1); b.extrude(grow(Q, .08), low, pl, 'enaplinth', 'enaplinth'); b.extrude(Q, 42.7, top, 'enabrick2', None); b.extrude(grow(Q, .16), 42.7, 43.2, C, C); b.extrude(grow(Q, .42), 43.2, 43.5, C, C); b.top(grow(Q, .42), 43.2, C, down=True); flat(b, Q, 43.65, top, C)
# ---------------------------------------------------------------- Markea Court, 676 Markea Avenue (spAurbhXXg8 38 to 39 s)
en('mbrick', '#6a4037', layer='brick', tile=1.2, alt=lin('#5b362e'), var=.3); en('mgrey', '#8c8a85', .8, 'plaster', 3.); en('mdark', '#2c2725', .9)
def markea(b):
    b.m = 'enmbrick'; b.small = .4; x0, xe, z0, z1 = -124.8, -112.4, 66.6, 124.8; B = 'enmbrick'; n = 12; q = (z1 - z0) / n; top = lambda z: 43.75 if z < 77 else 43.45 if z < 87 else 43.1 if z < 101 else 42.75 if z < 118 else 42.95; gr = lambda z: 34.1 - 1.4 * (z - z0) / (z1 - z0); low = 30.3
    big, mid = win(2.6, 1.9, 3, 2, .08, lit=.45, mirror=.25), win(2.4, 1.9, 3, 1, .08, lit=.45, mirror=.25)
    for k in range(n):
        a, c = z0 + k * q, z0 + (k + 1) * q; m = (a + c) / 2; T = top(m); g = gr(m); xf = xe + (.9 if k % 2 else 0); w = b.side(x0, a, xf, c, 'e'); L = w.L; y3, y2, y1 = T - 2.75, T - 5.6, g + .3
        if k % 2: hs = [Hole(L / 2, y3, 2.9, 1.95, 0, .16, big, 'enwhite'), Hole(L / 2, y2, 2.6, 2.0, 0, .16, mid, 'enwhite'), Hole(L / 2, y1 + .5, 2.4, 1.6, 0, .16, mid, 'enwhite')]
        else: hs = [Hole(L / 2, y3 + .1, 2.4, 1.75, 0, .16, big, 'enwhite'), Hole(L / 2, y2 - .2, 3.2, 2.5, 0, 1.2, win(3.2, 2.5, 3, 1, .07, lit=.4, **DK), 'enmdark'), Hole(L / 2, g, 2.2, 2.4, 0, 1.1, win(2.2, 2.4, 2, 1, .08, lit=.6, **DK), 'enmdark')]
        wall(w, 0, L, low, T, hs, B)
        if k % 2: w.box(L / 2 - 1.45, L / 2 + 1.45, y3 - .75, y3 - .05, 0, .03, 'enmgrey'); [F(b.side(xe, a, xf, c, d), B, low, T) for d in 'ns']; b.top(rect(xe - .3, a, xf, c), T, 'enmgrey')
        else: balk(w, L / 2 - 1.6, L / 2 + 1.6, y2 - .2, .1, 'tsblack', .95, .22, 'enmgrey', .3); b.top(rect(xe - .3, a, xe, c), T, 'enmgrey')
        b.top(rect(x0, a, xe - .3, c), T - .3, 'roofwhite'); F(b.side(x0, a, xe, c, 'w'), B, low, T); w = b.side(x0, a, xe, c, 'e'); w.quad([(0, T - .3, -.3), (L, T - .3, -.3), (L, T, -.3), (0, T, -.3)], w.N(0, 0, -1), B)
        if k and abs(top(m) - top(m - q)) > .1: w = b.side(x0, a, xe, c, 'n'); w.face(0, w.L, T - .3, top(m - q), -.02, B); w = b.side(x0, a - q, xe, a, 's'); w.face(0, w.L, T - .3, top(m - q), .02, B)
    F(b.side(x0, z0, xe, z1, 'n'), B, low, top(z0)); w = b.side(-130.2, z1 - 1, xe + .9, z1 + .02, 's'); L = w.L; T = top(z1); hs = [Hole(L - 2.2, y, 2.6, 2.0, 0, .16, win(2.6, 2.0, 4, 3, .07, lit=.45, mirror=.25), 'enwhite') for y in (T - 2.75, T - 5.6)]; wall(w, 0, L, low, T, hs, B)
    [F(b.side(-130.2, 115.6, x0, z1, d), B, low, T) for d in 'nw']; b.top(rect(-130.2, 115.6, x0, z1), T - .3, 'roofwhite')
# ---------------------------------------------------------------- Belaire Gardens, the brick gable blocks east of 700 East; name confirmed by the user, 22 Dec 2026 (spAurbhXXg8 38.9 to 39.17 s)
en('bbrick', '#b5674a', layer='brick', tile=1.2, alt=lin('#a65c42'), var=.3); en('bcream', '#d3c7ad', .8, 'plaster', 3.); en('broof', '#5a4c42', .92, 'slate', 2.4); en('beave', '#352a24', .8)
def belaire(b):
    b.m = 'enbbrick'; b.small = .4; B, low = 'enbbrick', 32.8
    def block(x0, z0, x1, z1, eave, ridge, front=True):
        m = (z0 + z1) / 2; e = .7; k = (ridge - eave) / ((z1 - z0) / 2); E = 'enbeave'
        for d in 'ns': F(b.side(x0, z0, x1, z1, d), B, low, eave)
        for d in 'we':
            w = b.side(x0, z0, x1, z1, d); L = w.L; F(w, B, low, eave); w.gable(0, L, eave, ridge - eave, 0, B)
            if d == 'w' and front:
                for u in (L * .29, L * .71):
                    w.face(u - .55, u + .55, 35.4, eave + .2, .03, E if b.lod else 'enbcream')
                    if not b.lod: [(w.face(u - .45, u + .45, y + .95, y + 2.3, .05, E, win(.9, 1.35, 1, 1, .05, lit=.45)), w.box(u - .55, u + .55, y - .1, y + .05, .03, .08, E)) for y in (35.5, 38.0, 40.5) if y + 2.3 < eave + .3]
                for u in (.2, L * .5, L - .2): w.box(u - .2, u + .2, low, eave, 0, .3, B)
        for za, s in ((z0, -1), (z1, 1)):
            zz = za + s * e; yy = eave - k * e; skin(b, [(x0 - e, yy, zz), (x1 + .3, yy, zz), (x1 + .3, ridge, m), (x0 - e, ridge, m)], 'enbroof'); skin(b, [(x0 - e, yy - .28, zz), (x1 + .3, yy - .28, zz), (x1 + .3, yy, zz), (x0 - e, yy, zz)], E, (0, 0, s)); skin(b, [(x0 - e, yy - .28, zz), (x0 - e, yy, zz), (x0 - e, ridge, m), (x0 - e, ridge - .28, m)], E, (-1, 0, 0))
            if not b.lod: skin(b, [(x0 - e, yy - .28, zz), (x1 + .3, yy - .28, zz), (x1 + .3, yy - .28, za), (x0 - e, yy - .28, za)], E, (0, -1, 0)); skin(b, [(x0 - e, yy - .28, zz), (x0 - e, ridge - .28, m), (x0, ridge - .28, m), (x0, yy - .28, zz)], E, (0, -1, 0))
    block(-63.9, 41.9, -48.4, 47.6, 43.1, 44.0); block(-64.3, 48.4, -49.7, 54.2, 43.2, 44.15); block(-50.4, 55.3, -35.2, 62.4, 42.95, 44.15, False); block(-64.3, 63.4, -49.2, 69.9, 43.05, 44.15); block(-46.3, 63.4, -31.2, 69.9, 43.05, 44.15, False); block(-61.4, 70.7, -36., 76.9, 42.8, 43.95)
    b.extrude(rect(-61.8, 54.2, -50.4, 63.4), low, 43.0, B, 'roof'); b.extrude(rect(-49.2, 68.6, -46.3, 70.7), low, 43.0, B, 'roof'); w = b.side(-61.8, 54.2, -50.4, 63.4, 'w')
    for y in (35.5, 38.0, 40.5): w.face(1.2, w.L - 1.2, y, y + 2.15, .04, 'enbeave', win(2.2, 2.15, 2, 1, lit=.35, **DK)); balk(w, 1., w.L - 1., y, .5, 'tsblack', .95, .24, 'enbeave', .5)
# ---------------------------------------------------------------- McDonald's, 242 South 700 East (spAurbhXXg8 39 to 39.3 s)
en('cstone', '#6c6660', layer='stone', tile=2., course=.3, block=.7, alt=lin('#5d5650'), var=.4); en('clime', '#c3c53a', .5); en('croof', '#d8d487', .8); en('cgrey', '#3d3d3f', .6, 'metal', 2.); en('cyel', '#e3b62c', .5); en('cslat', '#77756f', .7, course=.22, block=8., joint=.03, js=1.); en('cred', '#6b4a41', layer='brick', tile=1.2); en('letter', '#e8e8e4', .5)
def mcd(b):
    import named_fix; named_fix.arch_sign(b)
    b.m = 'encstone'; b.small = .3; S, low = 'encstone', 32.6; Q = rect(-147.6, 33., -117.9, 47.7); b.extrude(Q, low, 39.9, S, None); b.extrude(Q, 39.9, 41.05, 'encred', None); flat(b, Q, 39.2, 41.05, 'encred', t=.45); units(b, [(-139.5, 41.5, 4., 3.5, 40.8), (-124.8, 37.8, 3., 3., 40.8), (-139.8, 36.2, 3., 2., 40.3), (-120.5, 42., 2.5, 3., 40.6)], 39.2)
    if not b.lod: b.side(-147.6, 33., -117.9, 47.7, 's').box(20., 28.6, 36.6, 38.4, 0, .08, 'encslat')
    # the head to 700 East under the curved blade
    x0, x1, z0, z1 = -117.9, -111.0, 32., 44.6; yb = lambda z: 41.42 - .013 * (z - 37.6) ** 2 - max(0, z - 41) * .1
    for d in 'nse': F(b.side(x0, z0, x1, z1, d), 'enwhite' if d == 'e' else S, low, 39.4)
    n = 10 if not b.lod else 4; Z = [z0 - .3 + (z1 - z0 + .6) * k / n for k in range(n + 1)]; X0, X1, xf = x0 - .2, x1 + .9, x1 + .1; g = 'encgrey'
    for a, c in zip(Z, Z[1:]):
        for y, s in ((0, 1), (-.3, -1)): skin(b, [(X0, yb(a) + y, a), (X1, yb(a) + y, a), (X1, yb(c) + y, c), (X0, yb(c) + y, c)], 'encroof' if s > 0 else g, (0, s, 0))
        b.quad([(X1, yb(a) - .3, a), (X1, yb(c) - .3, c), (X1, yb(c), c), (X1, yb(a), a)], (1, 0, 0), 'enclime'); b.quad([(xf, 39.4, a), (xf, 39.4, c), (xf, yb(c) - .3, c), (xf, yb(a) - .3, a)], (1, 0, 0), g)
    for z, s in ((Z[0], -1), (Z[-1], 1)): b.quad([(X0, yb(z) - .3, z), (X1, yb(z) - .3, z), (X1, yb(z), z), (X0, yb(z), z)], (0, 0, s), 'enclime'); z2 = z - s * .25; b.quad([(X0, 39.4, z2), (xf, 39.4, z2), (xf, yb(z) - .3, z2), (X0, yb(z) - .3, z2)], (0, 0, s), g)
    b.quad([(X0, 39.4, z0), (X0, 39.4, z1), (X0, yb(z1), z1), (X0, yb(z0), z0)], (-1, 0, 0), g)
    w = b.side(x0, z0, x1, z1, 'e'); G = win(2.0, 2.6, 1, 1, .07, lit=.85, mirror=.15, **{'room': 3, 'blinds': 0.}); [w.face(u, u + 1.85, 35.3, 37.7, .04, 'dark', G) for u in (.6, 2.65, 4.7, 6.75)]
    w.box(0, 8.8, low, 35.2, 0, .12, S, always=True)
    if b.lod: w.quad([(.4, 37.6, .9), (8.8, 37.6, .9), (8.8, 38.6, .1), (.4, 38.6, .1)], w.N(0, .8, 1), 'encyel')
    else:
        for k in range(28): a, c = .4 + 8.4 * k / 28, .4 + 8.4 * (k + 1) / 28; m = 'encyel' if k % 2 else 'enletter'; w.quad([(a, 37.75, .9), (c, 37.75, .9), (c, 38.6, .1), (a, 38.6, .1)], w.N(0, .8, .85), m); w.face(a, c, 37.5, 37.75, .9, m)
        w.text("McDonald's", 5.6, 39.75, .85, .12, .2, 'enletter')
        for s in (-1, 1): c = 9.4 + s * .17; A = [(c + .17 * math.cos(t), 38.65 + .62 * math.sin(t)) for t in [math.pi * k / 6 for k in range(7)]]; w.band([(c + (u - c) * .5, 38.65 + (v - 38.65) * .84) for u, v in A], A, .06, 'encyel')
    w.box(9.9, 12.5, low, 38.4, 0, .5, 'enwhite', always=True); w.face(10.25, 12.15, 34.8, 37.7, .52, 'dark', win(1.9, 2.9, 2, 1, .07, lit=.85, **{'room': 3, 'blinds': 0.}))
# ---------------------------------------------------------------- Salt Lake Art Museum, former B'nai Israel Temple, 249 South 400 East, 1891, Philip Meyer
# Commons: "B'nai Israel Temple, September 2016.jpg" (Beneathtimp, CC0), "B'nai Israel Temple Salt Lake City.JPG" (Stephaniet, CC BY-SA 3.0), "B'nai Israel Temple.JPG" (slc.history, CC BY-SA 3.0)
en('pstone', '#c9bfa8', .92, 'stone', 1.6, course=.42, block=.85, joint=.02, js=.7, grime=.35, alt=lin('#b8ad97'), var=.45); en('psmooth', '#c4baa3', .9, 'concrete', 2.6, course=.45, block=1.1, joint=.01, js=.3); en('pbrown', '#7d5f4a', .88, 'concrete', 2.6, grime=.35); en('pplast', '#a3a797', .9, 'plaster', 3., grime=.3); en('pslate', '#474d52', .8, 'slate', 1.8); en('pdome', '#3f474a', .75, 'slate', 1.4); en('pannex', '#9d9f97', .9, 'plaster', 3.)
def turret(b, x, z, y, r=.42, fin=True):
    """A stub turret with a domed cap."""
    b.box(x, y, z, r * 2.7, .22, r * 2.7, 'enpbrown'); b.lathe(x, z, [(r * .92, y + .2), (r * .92, y + 1.15), (r * 1.2, y + 1.25), (r * 1.15, y + 1.45), (r * .8, y + 1.85), (0, y + 2.05)] if not b.lod else [(r, y + .2), (r, y + 1.4), (0, y + 2.05)], 'enpbrown', 8 if not b.lod else 5)
    if fin and not b.lod: b.bar((x, y + 2., z), (x, y + 2.75, z), .035, 'enpbrown', 3); b.lathe(x, z, [(0, y + 2.6), (.13, y + 2.75), (0, y + 2.9)], 'enpbrown', 5)
def rake(w, u0, u1, v0, v1, m, out=.25, back=.5, t=.45, teeth=0):
    """The coping of a gable: its two sloping arms, foot v0, top v1."""
    b = w.s; c = (u0 + u1) / 2
    for a, s in ((u0, 1), (u1, -1)):
        l = math.hypot(c - a, v1 - v0); n = w.N(-(v1 - v0) * s / l, abs(c - a) / l, 0); w.quad([(a, v0, out), (c, v1, out), (c, v1, -back), (a, v0, -back)], n, m); w.quad([(a, v0 - t, out), (c, v1 - t, out), (c, v1, out), (a, v0, out)], w.N(), m)
        if not b.lod:
            w.quad([(a, v0 - t, 0), (c, v1 - t, 0), (c, v1 - t, out), (a, v0 - t, out)], tuple(-v for v in n), m, ao=.7)
            for k in range(1, teeth): u, v = a + (c - a) * k / teeth, v0 - t + (v1 - v0) * k / teeth; w.box(u - .1, u + .1, v - .3, v + .02, 0, out * .6, m)
def temple(b):
    b.m = 'enpstone'; b.small = .45; S, SM, BR, PL, SL, low = 'enpstone', 'enpsmooth', 'enpbrown', 'enpplast', 'enpslate', 17.2; x0, xw = -779.3, -778.1
    G = dict(frame=(.05, .055, .06), glass=(.10, .15, .19), mirror=.22, lit=.7, blinds=0., room=0); A = lambda u, y, w, h: Hole(u, y, w, h, 1, .28, win(w, h, 1, 3, .05, arch=1, **G), None, seg=6)
    def belt(w, u0=0., u1=None, m=SM): w.box(u0, w.L if u1 is None else u1, 24.75, 25.0, 0, .12, m)
    # front to 400 East: the wings, then the gabled middle that stands forward
    for za, zb, f in ((36.0, 39.8, -1), (48.4, 52.5, 1)):
        w = b.side(xw, za, -771.5, zb, 'w'); c = w.L / 2 + f * .15; hs = [A(c + s * .62, y, .82, h) for s in (-1, 1) for y, h in ((20.9, 2.7), (25.3, 2.8))]; wall(w, 0, w.L, low, 29.5, hs, S); belt(w); w.box(-.1, w.L + .1, 29.2, 29.55, 0, .3, BR, always=True); u = (0., .75) if f < 0 else (w.L - .75, w.L); w.box(*u, low, 29.2, 0, .1, SM)
    w = b.side(x0, 39.7, -770., 48.5, 'w'); L = w.L; c = L / 2; R = [(0, low), (L, low), (L, 32.75), (c, 36.35), (0, 32.75)]
    hs = [Hole(c, 25.3, 3.0, 5.0, 1, .35, win(3.0, 5.0, 3, 4, .10, arch=1, **{**G, 'glass': (.12, .20, .26)}), SM, (.45, .1), seg=10), Hole(c, 31.2, .9, .9, 4, .2, win(.9, .9, 2, 2, .06, **G), SM, (.16, .06), seg=6), A(.95, 21.0, .7, 2.5), A(L - .95, 21.0, .7, 2.5)]
    if b.lod: w.poly(R, 0, S); panes(w, hs[:1])
    else: pierced(w, R, hs, S, 0., SM); belt(w); [w.box(*u, low, 32.7, 0, .14, SM) for u in ((0, 1.05), (L - 1.05, L))]
    rake(w, 0, L, 32.75, 36.35, BR, .25, .9, .45, 7); w.quad([(0, 29., -.9), (L, 29., -.9), (L, 32.75, -.9), (0, 32.75, -.9)], w.N(0, 0, -1), S); b.tri([w.p(0, 32.75, -.9), w.p(L, 32.75, -.9), w.p(c, 36.35, -.9)], w.N(0, 0, -1), S)
    for u, e in ((0, -1), (L, 1)): w.quad([(u, low, -1.3), (u, low, 0), (u, 32.75, 0), (u, 32.75, -1.3)], w.N(e, 0, 0), S); X, _, Z = w.p(u - e * .45, 0, -.35); turret(b, X, Z, 32.75, .45)
    # the little aedicule on the ridge, on a corbel
    X, _, Z = w.p(c, 0, -.1); T = [(c - .95, 36.6), (c + .95, 36.6), (c, 37.45)]; w.box(c - .72, c + .72, 34.3, 36.6, -.8, .55, BR, always=True); w.quad([(c - .72, 34.3, -.8), (c + .72, 34.3, -.8), (c + .72, 36.6, -.8), (c - .72, 36.6, -.8)], w.N(0, 0, -1), BR); w.poly(T, .65, BR); w.edge(T, -.8, .65, BR); b.tri([w.p(*q, -.8) for q in T], w.N(0, 0, -1), BR)
    if not b.lod: w.prism(c, 1.0, [(0, 32.9), (.2, 33.2), (.5, 34.3), (0, 34.3)], BR); [w.face(c + s * .33 - .2, c + s * .33 + .2, 34.8, 36.2, .56, 'dark') for s in (-1, 1)]; b.lathe(X, Z, [(.12, 37.3), (.2, 37.6), (0, 37.85)], BR, 5)
    # porch: gabled stone front, round-arched door, steps between low walls
    P = b.side(-781.7, 41.6, -779.2, 46.6, 'w'); l = P.L; q = [(0, low), (l, low), (l, 23.55), (l - .7, 23.55), (l / 2, 25.35), (.7, 23.55), (0, 23.55)]; d = Hole(l / 2, 20.55, 2.2, 3.0, 1, .5, win(2.2, 3.0, 2, 2, .09, arch=1, lit=.8, **DK), SM, (.3, .1), seg=8)
    if b.lod: P.poly(q, 0, SM); panes(P, [d])
    else: pierced(P, q, [d], SM, 0., SM); P.edge(q[2:], -.5, .12, SM, closed=False); [P.slope(u - .45, u + .45, 21.9, 22.6, 0, .45, SM) for u in (.45, l - .45)]; [P.box(u - .45, u + .45, low, 21.9, 0, .45, SM) for u in (.45, l - .45)]
    [skin(b, [(-781.7, 23.55, z), (-779.2, 23.55, z), (-779.2, 25.35, 44.1), (-781.7, 25.35, 44.1)], SL) for z in (41.6, 46.6)]; [F(b.side(-781.7, 41.6, -779.2, 46.6, d_), S, low, 23.55) for d_ in 'ns']
    for za, zb in ((37.6, 42.3), (45.9, 50.6)): b.extrude(rect(-785., za, -781.6, zb), low, 20.5, 'slab', 'slab')
    [b.box(-782. - .36 * k, low, 44.1, .4, 20.5 - .24 * k - low, 3.6, 'slab') for k in range(6 if not b.lod else 1)]
    # south side: rock-faced corner bay with one window under a cross gable, plaster behind it, the transept; the north side is not seen: plain
    three = lambda c: [A(c + s * .95, y, .6, h) for s in (-1, 0, 1) for y, h in ((20.9, 2.5), (25.3, 2.6))]
    def line(xa, xb, z, f): return b.wall((xb, z), (xa, z)) if f > 0 else b.wall((xa, z), (xb, z))
    for f, z in ((1, 52.6), (-1, 35.9)):
        m = PL if f > 0 else S; w = line(xw, -771.4, z, f); L = w.L; c = L / 2; wall(w, 0, L, low, 29.4, [A(c, 25.3, .75, 2.6)] if f > 0 else [], S); w.gable(0, L, 29.4, 1.95, 0, S); belt(w)
        if f > 0: [w.box(*u, low, 29.4, 0, .1, SM) for u in ((0, .8), (L - .8, L))]
        rake(w, -.15, L + .15, 29.35, 31.55, BR, .2, .4, .4); x, _, zz = w.p(c, 0, -.1); b.box(x, 31.0, zz, .9, 1.3, .8, BR); b.frustum(rect(x - .55, zz - .5, x + .55, zz + .5), 32.3, [(x, zz)], 32.85, BR); x, _, zz = w.p(.45 if f > 0 else L - .45, 0, -.45); turret(b, x, zz, 29.5, .5)
        w.quad([(L if f > 0 else 0, low, -.4), (L if f > 0 else 0, low, 0), (L if f > 0 else 0, 29.4, 0), (L if f > 0 else 0, 29.4, -.4)], w.N(f, 0, 0), S); xm = (xw - 771.4) / 2
        for xx in (xw, -771.4): skin(b, [(xx, 29.4, z), (xm, 31.35, z), (xm, 31.35, z - f * 6.), (xx, 29.4, z - f * 2.)], SL)
        zz = z - f * .35; w = line(-771.4, -764.4, zz, f); wall(w, 0, w.L, low, 29.3, three(w.L / 2) if f > 0 else [], m); w.box(0, w.L, 29.05, 29.35, 0, .25, BR, always=True)
        w = line(-764.4, -755.5, 53.0 if f > 0 else 35.6, f); L = w.L; c = L / 2; R = [(0, low), (L, low), (L, 31.95), (c, 35.4), (0, 31.95)]
        if b.lod or f < 0: w.poly(R, 0, m); panes(w, three(c)) if f > 0 else 0
        else: pierced(w, R, three(c), m); [w.box(*u, low, 31.7, 0, .12, m) for u in ((0, .9), (L - .9, L))]; w.box(1., L - 1., 29.2, 29.36, 0, .08, BR)
        rake(w, 0, L, 31.95, 35.4, BR, .25, .5, .45)
        for u, e in ((0, -1), (L, 1)): w.quad([(u, low, -1.6), (u, low, 0), (u, 31.95, 0), (u, 31.95, -1.6)], w.N(e, 0, 0), m); x, _, zz = w.p(u - e * .45, 0, -.35); turret(b, x, zz, 31.9, .45, False)
        x, _, zz = w.p(c, 0, -.2); b.box(x, 34.9, zz, .95, 1.5, .8, BR); b.frustum(rect(x - .6, zz - .5, x + .6, zz + .5), 36.4, [(x, zz)], 37.0, BR)
        w = line(-755.5, -750.4, z - f * .35, f); wall(w, 0, w.L, low, 29.3, [A(w.L / 2, 25.3, .7, 2.6)] if f > 0 else [], m); w.box(0, w.L, 29.05, 29.35, 0, .25, BR, always=True)
    # roofs: nave, transept, the leaning east end; drum and dome over the crossing
    b.gableroof(-778.4, 36.3, -750.4, 51.9, 29.3, 5.85, 'x', SL, S); b.gableroof(-764.4, 36., -755.5, 52.6, 31.85, 3.3, 'z', SL)
    for xx, e in ((-764.4, -1), (-755.5, 1)): [b.quad([(xx, 29.3, z), (xx, 31.85, z), (xx, 31.85, z2), (xx, 29.3, z2)], (e, 0, 0), PL) for z, z2 in ((36., 40.), (48., 52.6))]
    F(b.side(-770., 36.3, -750.4, 51.9, 'e'), PL, low, 29.3); E0 = rect(-752., 39.3, -746.9, 48.8); b.extrude(E0, low, 30.4, PL, None); b.frustum(grow(E0, .2), 30.4, rect(-752., 43.6, -749.8, 44.6), 33.7, SL, SL)
    cx, cz = -759.7, 44.0; o = dict(a0=math.pi / 8, a1=math.pi / 8 + 2 * math.pi, flat=True); b.lathe(cx, cz, [(5.15, 31.), (5.15, 35.9)], PL, 8, **o); b.lathe(cx, cz, [(5.15, 35.6), (5.3, 35.9), (5.65, 36.15), (5.65, 36.45), (5.2, 36.6)], BR, 8, **o)
    Pf = [(5.3, 36.5), (5.0, 37.5), (4.35, 38.75), (3.4, 39.95), (2.2, 40.95), (1.0, 41.5), (0, 41.65)]; b.lathe(cx, cz, Pf if not b.lod else Pf[::2], 'enpdome', 16)
    if not b.lod:
        for k in range(8):
            a = math.pi / 8 + k * math.pi / 4
            for (r0, y0), (r1, y1) in zip(Pf, Pf[1:-1]): b.bar((cx + r0 * math.cos(a), y0 + .03, cz + r0 * math.sin(a)), (cx + r1 * math.cos(a), y1 + .03, cz + r1 * math.sin(a)), .07, 'enpdome', 3)
    b.lathe(cx, cz, [(.5, 41.5), (.4, 41.85), (0, 42.0)], BR, 8)
    # the low annex at the east end: no openings are on record, plain
    b.extrude(rect(-747., 35.9, -723.6, 53.), low, 24.05, 'enpannex', None); b.gableroof(-747., 35.9, -723.6, 53., 24.05, 3.1, 'x', SL, 'enpannex', .3); b.extrude(rect(-723.6, 37., -717.2, 52.), low, 24.2, 'enpannex', 'roof')
# ---------------------------------------------------------------- Phillips Gallery, 444 East 200 South (xEuxbuI0ZPc 773.5 to 779 s)
en('gbrick', '#a4583f', layer='brick', tile=1.2, grime=.4, alt=lin('#8f4a35'), var=.4); en('gplast', '#b9a891', .92, 'plaster', 2.6, grime=.5, course=.6, block=1.4, joint=0., js=0., alt=lin('#a78b74'), var=.4); en('gawn', '#234236', .9); en('gred', '#93302a', .6)
def phillips(b):
    b.m = 'engbrick'; b.small = .35; x0, x1, z0, z1, low = -688.3, -670.9, -68.2, -55.3, 19.6; B = 'engbrick'; T = 29.65
    old = win(3.0, 2.2, 6, 4, .04, lit=.6, mirror=.1, **DK); up = win(2.0, 1.7, 5, 3, .04, lit=.4, mirror=.1, **DK)
    w = b.side(x0, z0, x1, z1, 'n'); L = w.L; hs = [Hole(u, 22.7, 3.0, 2.3, 0, .2, old, B) for u in (2.2, 6.0, 15.0)] + [Hole(12.0, 22.7, 2.0, 2.3, 0, .2, old, B), Hole(9.2, 22.1, 1.3, 2.7, 0, .3, win(1.3, 2.7, 1, 2, .1, frame=lin('#93302a'), lit=.7, blinds=0.), 'engred')] + [Hole(1.9 + 3.4 * k, 26.5, 2.0, 1.75, 0, .2, up, B) for k in range(5)]
    wall(w, 0, L, low, T, hs, B)
    for a, c, y, h, o in ((.4, 7.8, 25.0, .75, 1.0), (10.8, 16.8, 25.0, .75, 1.0)) + tuple((.75 + 3.4 * k, 3.05 + 3.4 * k, 28.0, .5, .55) for k in range(5)): w.slope(a, c, y, y + h, .02, o, 'engawn'); w.face(a, c, y - .22, y, o, 'engawn')
    if not b.lod: [w.box(h.x - h.w / 2, h.x + h.w / 2, 22.1, 22.68, 0, .05, 'engawn') for h in hs[:4]]; [w.box(0, L, y, y + .22, 0, .05, B) for y in (25.9, 29.0)]
    w = b.side(x0, z0, x1, z1, 'w'); hs = [Hole(3.6, 22.9, 2.5, 1.8, 0, .2, old, 'engplast'), Hole(6.6, 26.5, 1.1, 1.4, 0, .2, win(1.1, 1.4, 1, 2, .06, lit=.4, **DK), 'engplast')]; wall(w, 0, w.L, low, T, hs, 'engplast'); w.face(0, 1.0, low, T, .02, B)
    [F(b.side(x0, z0, x1, z1, d), B, low, T) for d in 'es']; flat(b, rect(x0, z0, x1, z1), 29.35, T, B); b.extrude(rect(x0 + .6, z1, -677.6, -44.), low, 26.75, B, 'roof'); b.extrude(rect(-677.6, z1, x1, -46.5), low, 29.4, B, 'roofwhite')
# ---------------------------------------------------------------- Midtown Plaza, 230 South 500 East (xEuxbuI0ZPc 774 to 787 s, HgoQBiGIuQ0 1 to 3 s)
en('dbrick', '#b39f7c', .9, 'none', 3., course=.2, block=.2, joint=.02, js=.6, alt=lin('#a8946f'), var=.3); en('dspan', '#b8a480', .88, 'concrete', 3.); en('dbronze', '#3a332d', .5, 'metal', 2.)
def midtown(b):
    b.m = 'endbrick'; b.small = .4; O = [(-627.9, -15.8), (-627.9, -18.8), (-631.9, -22.8), (-660.6, -22.8), (-660.6, -68.1), (-641.8, -68.2), (-633., -60.9), (-632.9, -44.6), (-629.2, -44.6), (-621.2, -36.8), (-621.2, -33.), (-601.6, -33.1), (-592.6, -25.7), (-592.6, -2.), (-619.4, -2.), (-619.5, -11.2), (-622.3, -11.2), (-622.3, -15.8)]
    Q = cw([(x + 1.05, z + .9) for x, z in O]); low, g, T = 19.6, 26.7, 43.05; B = 'endbrick'; H = (T - 1.2 - g) / 4
    cur = Pat(1.15, H, .03, 1.12, .03, H - .03, .05, 0, 1, 3, .05, (.05, .04, .035), room=2, glass=(.13, .14, .16), mirror=.4, lit=.3, cool=.4, blinds=.3); band = Pat(1.5, 1.9, .03, 1.47, .03, 1.87, .06, 0, 1, 1, .05, (.04, .035, .03), room=2, glass=(.13, .14, .16), mirror=.3, lit=.4, cool=.5, blinds=.3)
    for w in b.walls(Q):
        L = w.L; nx, nz = w.n
        if nx < -.9 and L > 20:                                                                                 # west: continuous recessed dark window bands between spandrels
            F(w, B, low, 23.0)
            for k in range(5):
                y = 23.0 if k == 0 else g + (k - 1) * H + .9; y1 = y + (2.5 if k == 0 else 1.95); yn = T if k == 4 else g + k * H + .9; w.face(0, L, y, y1, -.6, 'endbronze', band); w.face(0, L, y1, yn, 0, 'endspan')
                if not b.lod: w.quad([(0, y, -.6), (L, y, -.6), (L, y, 0), (0, y, 0)], (0, 1, 0), 'endspan'); w.quad([(0, y1, -.6), (L, y1, -.6), (L, y1, 0), (0, y1, 0)], (0, -1, 0), 'endspan', ao=.6)
            for u in (0, L - 1.2): w.box(u, u + 1.2, low, T, -.6, .05, B, always=True)
        elif (nz < -.3 or nx > .3) and L > 6:                                                                   # north, east and the slanting sides: bronze curtain wall between ribbed piers
            n = max(1, round(L / 6.2)); q = L / n; F(w, 'endspan', low, g); w.face(0, L, T - 1.2, T, 0, B); w.face(1.2, L - 1.2, 22.8, 25.3, .03, 'endbronze', band)
            for k in range(n): w.face(k * q + .8, (k + 1) * q - .8, g, T - 1.2, .25, 'endbronze', cur, None, 4)
            for k in range(n + 1): a, c = max(0, k * q - .8), min(L, k * q + .8); w.box(a, c, g, T - 1.2, 0, .5, B, always=True)
        else: F(w, B, low, T)
    b.top(Q, 42.85, 'roofwhite'); b.parapet(Q, 42.85, .2, .4, B); b.extrude(rect(-623.2, -16., -619.4, -10.2), 42.8, 45.95, B, 'roofwhite'); units(b, [(-645.8, -38.5, 6., 7., 45.3), (-611., -18., 5.5, 7., 44.), (-615., -13., 3., 3., 43.9)], 42.85)
# ---------------------------------------------------------------- Salt Lake City Fire Station 1, 211 South 500 East (xEuxbuI0ZPc 805 to 820 s, HgoQBiGIuQ0 50 to 51.2 s)
en('fbrick', '#b39a80', layer='brick', tile=1.2, alt=lin('#a68d73'), var=.3); en('fpale', '#c9b9a0', .88, 'brick', 1.2); en('froof', '#2f5a48', .6, 'metal', 2.2, metal=.2); en('fred', '#b3261e', .5)
def fire(b):
    b.m = 'enfbrick'; b.small = .4; B, G, P = 'enfbrick', 'enfroof', 'enfpale'; low = 22.6; x0, x1, z0, z1 = -526.6, -501.2, -61.6, -43.; xr = -514.; U = (0, 1, 0)
    red = Pat(3.7, .72, .06, 3.64, .05, .67, .03, 0, 5, 1, .05, lin('#b3261e'), room=2, glass=(.3, .33, .34), mirror=.2, lit=.6, blinds=0.)
    def gate(w, u, y, W, H):
        """A red sectional door with one glazed row."""
        w.face(u - W / 2, u + W / 2, y - 1.5, y + H, .02, 'enfred'); w.face(u - W / 2 + .1, u + W / 2 - .1, y + H * .52, y + H * .52 + .72, .04, 'enfred', red, 1, 1)
        if not b.lod: [w.box(u - W / 2, u + W / 2, y + H * j / 5 - .03, y + H * j / 5, .02, .05, 'enfred') for j in range(1, 5)]
    # engine hall: north side to 200 South with a stepped parapet, south side to the yard as a pale gable
    w = b.side(x0, z0, x1, z1, 'n'); L = w.L; c = x1 - xr; F(w, B, low, 31.0); [gate(w, 1.2 + L * .9 * (k + .5) / 4, 25.95, 4.2, 4.2) for k in range(4)]; [w.box(u - .45, u + .45, low, 31.2, 0, .3, B, always=True) for u in [1.2 + L * .9 * k / 4 for k in range(5)]]
    R = [(0, 31.0), (L, 31.0), (L, 32.2), (c + 7.5, 32.2), (c + 7.5, 33.6), (c + 3.5, 33.6), (c + 3.5, 35.4), (c - 3.5, 35.4), (c - 3.5, 33.6), (c - 7.5, 33.6), (c - 7.5, 32.2), (0, 32.2)]; w.poly(R, 0, B); w.edge(R[1:], -.35, 0, P, closed=False); k = len(b.P); tri, vs = triangulate(R); b.fan([w.p(u, v, -.35) for u, v in vs], tri, w.N(0, 0, -1), B, None, vs)
    w = b.side(x0, z0, x1, z1, 's'); c = xr - x0; F(w, P, low, 31.0); w.poly([(0, 31.), (L, 31.), (c, 35.15)], 0, P); [gate(w, 3.0 + 6.45 * k, 25.0, 4.2, 4.4) for k in range(4)]
    if not b.lod: [w.box(u - .04, u + .04, 29.8, 31. + 4.1 * (1 - abs(u - c) / c) - .15, 0, .03, B) for u in (c - 9, c - 6, c - 3, c, c + 3, c + 6, c + 9)]
    [F(b.side(x0, z0, x1, z1, d), B, low, 31.) for d in 'ew']
    for xe in (x0 - .3, x1 + .5): skin(b, [(xe, 30.95, z0 + .3), (xr, 35.2, z0 + .3), (xr, 35.2, z1 + .6), (xe, 30.95, z1 + .6)], G); b.quad([(xe, 30.65, z1 + .6), (xr, 34.9, z1 + .6), (xr, 35.2, z1 + .6), (xe, 30.95, z1 + .6)], (0, 0, 1), 'encgrey'); skin(b, [(xe, 30.65, z1 + .6), (xr, 34.9, z1 + .6), (xr, 34.9, z1), (xe, 30.65, z1)], P, (0, -1, 0))
    # the lower west wing under its wide shallow roof with overhanging eaves
    a0, a1, c0, c1 = -545.6, -527.4, -62.8, -22.6
    for d in 'nesw':
        w = b.side(a0, c0, a1, c1, d); F(w, B, low, 28.4)
        if d in 'es' and not b.lod: [w.face(u - .55, u + .55, 26.4, 27.5, .03, P, win(1.1, 1.1, 1, 1, .08, lit=.5)) for u in [1.8 + 3.2 * k for k in range(5)]]
    E0, E1, N0, N1, xm, y0, yr, zn = -547., -526., -64.4, -21.8, -536.4, 28.0, 31.75, -53.; x2 = x0 + 1.5
    skin(b, [(E0, y0, N0), (xm, yr, zn), (xm, yr, N1), (E0, y0, N1)], G); skin(b, [(E1, y0, -42.4), (xm, yr, -42.4), (xm, yr, N1), (E1, y0, N1)], G); skin(b, [(xm, yr, zn), (E1, yr - .05, zn), (E1, y0, -42.4), (xm, yr, -42.4)], G); skin(b, [(E0, y0, N0), (xm, yr, zn), (xm, y0, N0)], G); skin(b, [(xm, y0, N0), (E1, y0, N0), (E1, yr - .05, zn), (xm, yr, zn)], G)
    b.tri([(E0 + .6, y0, N1 - .8), (E1 - .6, y0, N1 - .8), (xm, yr - .15, N1 - .8)], (0, 0, 1), B); b.top(rect(E0, N0, E1, N1), y0 - .25, P, down=True)
    for q, d in (((E0, N0, E1, N1), 'n'), ((E0, N0, E1, N1), 'w'), ((E0, N0, E1, N1), 's'), ((E0, -42.6, E1, N1), 'e')): w = b.side(*q, d); w.face(0, w.L, y0 - .25, y0 + .02, 0, 'encgrey')
    for xe in (E0, E1): b.quad([(xe, y0 - .25, N1), (xm, yr - .25, N1), (xm, yr, N1), (xe, y0, N1)], (0, 0, 1), 'encgrey')
# ---------------------------------------------------------------- Yoko Ramen and the corner house beside it, 473 East 300 South (iUR8QeqjAe0 2686 to 2687.6 s)
en('ybrick', '#a4553f', layer='brick', tile=1.2, alt=lin('#944934'), var=.3); en('yblue', '#7d8791', .8, 'brick', 1.2); en('ydark', '#4e555c', .8, 'plaster', 3.); en('yawn', '#5b5f62', .6, 'metal', 2.); en('ysign', '#33373b', .6); en('ywood', '#b58b5e', .8, 'wood', 1.4)
def yoko(b):
    b.m = 'enybrick'; b.small = .3; B, low, g = 'enybrick', 18.9, 24.5
    # corner house with cut corners
    Q = cw([(-600.3, 122.6), (-598.4, 122.6), (-598.4, 111.6), (-591.3, 111.6), (-591.3, 130.5), (-593.4, 132.6), (-598.1, 132.6), (-600.3, 130.5)]); sash = win(1.15, 1.95, 1, 2, .08, lit=.45, mirror=.25)
    for w in b.walls(Q):
        L = w.L; nx, nz = w.n; s = nz > .5 and L < 6; hs = [] if not s or nx > .1 else [Hole(L / 2, 25.35, 1.15, 1.95, 0, .16, sash, B)] if nx < -.1 else [Hole(L / 2 + e * 1.1, 25.35, 1.0, 1.95, 0, .16, sash, B) for e in (-1, 1)]
        wall(w, 0, L, g, 29.65, hs, B); sill(w, hs, B); F(w, 'enyblue' if nz > -.5 else B, low, g)
        if s and nx > -.1: w.face(.35, L - .35, 21.4, 23.6, .03, 'dark', shop(1.4, 2.2, 1, 2, lit=.8))
        if s or nx > .9:                                                                                        # corbelled cornice and the small pierced ornament
            w.box(-.05, L + .05, 29.35, 29.65, 0, .22, B, always=True)
            if not b.lod: w.dentils(0, L, 28.95, 29.35, 0, .16, .32, .5, B); w.box(0, L, 28.75, 28.95, 0, .08, B); [w.box(L / 2 + e * .28 - .1, L / 2 + e * .28 + .1, 28.2, 28.42, 0, .02, 'dark') for e in (-1, 0, 1) if s]
    b.top(Q, 29.2, 'roofwhite'); b.parapet(Q, 29.2, .45, .3, B); b.box(-596.0, 29.6, 132.2, .7, .7, .5, B)
    A = [(-599.2, 132.0), (-598.1, 133.9), (-592.9, 133.9), (-590., 131.0), (-590., 126.5), (-591.3, 126.5), (-591.3, 130.5), (-593.4, 132.6), (-598.1, 132.6)]; b.extrude(A, 23.75, 24.35, 'enyawn', 'enyawn'); b.top(A, 23.75, 'enyawn', down=True)
    # the house to the west: dark painted ground floor to the pavement, a covered white balcony above it
    x0, x1 = -608.3, -600.3; q = (x0, 111.8, x1, 128.3); b.extrude(rect(*q), low, 28.9, B, 'roofwhite'); w = b.side(*q, 's'); w.face(0, w.L, 24.6, 28.3, .03, 'encred'); w.box(0, w.L, 28.9, 29.45, -.4, .1, B, always=True)
    w.face(1.1, 3.2, 25.0, 27.4, .05, 'dark', win(2.1, 2.4, 2, 1, .08, lit=.5)); q = (x0, 128.3, x1 + .1, 132.7); b.extrude(rect(*q), low, g, 'enydark', 'enyawn'); w = b.side(*q, 's')
    w.face(4.0, 7.4, 21.9, 24.0, .03, 'enyawn', shop(3.4, 2.1, 3, 1, lit=.8)); w.face(.5, 3.2, 20.7, 23.8, .03, 'dark', shop(2.7, 3.1, 3, 1, lit=.7)); w.text('YO', 4.6, 21.0, .45, .02, .05, 'enletter'); w.text('KO', 6.5, 21.0, .45, .02, .05, 'enletter'); w.disc(5.55, 21.22, .34, 0, .04, 'enletter', 10)
    q = (x0 - .1, 128.3, x1, 131.4); skin(b, [(q[0], 28.75, q[1]), (q[2], 28.75, q[1]), (q[2], 28.35, q[3]), (q[0], 28.35, q[3])], 'enyawn'); F(b.side(*q, 's'), 'enwhite', 28.05, 28.36); w = b.side(*q, 'w'); w.poly([(0, 28.05), (w.L, 28.05), (w.L, 28.36), (0, 28.75)], 0, 'enwhite'); b.top(rect(*q), 28.05, 'enwhite', down=True)
    for x in (x0 + .08, -604.3, x1 - .1): b.box(x, g, 131.25, .16, 28.1 - g, .16, 'enwhite')
    for d in 'sw': w = b.side(x0, 128.3, x1, 131.35, d); balk(w, 0, w.L, g + .1, .02, 'enwhite', .95, .16, d=.05)
    b.box(-602.2, 24.65, 133.0, .14, 1.35, 2.4, 'enysign', bottom=True)                                             # the board that hangs across the pavement, read from the west
    for x, z in ((-602.28, 1), (-602.12, -1)): w = b.wall((x, 134.2), (x, 131.8)) if z > 0 else b.wall((x, 131.8), (x, 134.2)); w.text('YOKO', w.L / 2, 25.05, .5, .0, .03, 'enletter')
    w = b.side(-600.2, 130., -591., 134.6, 's')
    if not b.lod: [w.box(.8, 7.5, y, y + .12, -.05, 0, 'enywood') for y in (20.95, 21.45, 21.9)]; [w.box(.8 + k * .67 - .03, .8 + k * .67 + .03, 20.6, 22., -.05, 0, 'enywood') for k in range(11)]
# ---------------------------------------------------------------- Steel Encounters, 525 East 300 South (iUR8QeqjAe0 2693.2 to 2695 s)
en('ebrick', '#a98a63', layer='brick', tile=1.2, alt=lin('#9c7e58'), var=.3); en('ebrick2', '#7a5f49', layer='brick', tile=1.2); en('eband', '#dcd8cc', .75, 'plaster', 3.); en('esteel', '#6b4a38', .5, 'metal', 2.)
def steel(b):
    b.m = 'enebrick'; b.small = .3; x0, x1, z0, z1 = -496., -479.9, 90.2, 130.4; low, h0, h1, T = 21.2, 28.75, 29.45, 30.75; B = 'enebrick'
    for d in 'nesw':
        w = b.side(x0, z0, x1, z1, d); L = w.L; F(w, 'enebrick2' if d == 'e' else B, low, h0 if d in 'se' else h1)
        if d in 'se': w.face(0, L, h0, h1 + .1, -.15, 'dark', win(2.7, .7, 1, 1, .05, lit=.35, **{**DK, 'cool': .7})); w.quad([(0, h0, -.15), (L, h0, -.15), (L, h0, 0), (0, h0, 0)], (0, 1, 0), B)
        if d == 's':
            [w.box(u - .06, u + .06, low, h1, 0, .12, 'enesteel') for u in (.06, 5.4, 10.8, L - .06)]; w.face(6.4, 8.3, 23.4, 25.6, .04, 'enwhite', win(1.9, 2.2, 1, 1, .1, lit=.5)); w.face(1.4, 3.0, 23.0, 25.5, .04, 'dark')
        if d == 'e': w.box(1.6, 1.9, low, 28.3, 0, 1.0, B, always=True); [w.box(u - .06, u + .06, low, h1, 0, .12, 'enesteel') for u in (L * .25, L * .5, L * .75)]
    Q = grow(rect(x0, z0, x1, z1), 1.0); b.extrude(Q, h1, T, 'eneband', None); b.top(Q, h1, 'eneband', down=True); flat(b, Q, 30.6, T, 'eneband'); units(b, [(-487.5, 95.5, 3., 2., 32.), (-489., 107.5, 2., 2., 31.9), (-487.5, 110.5, 2.2, 3.5, 31.9), (-487.4, 122.3, 2.4, 2.4, 31.6)], 30.6)
# ---------------------------------------------------------------- Moda Bonneville, 260 South 500 East (HgoQBiGIuQ0 0.1 to 5.5 s from the air: south-east corner; 42 s: the court)
en('owhite', '#dfe3e8', .85, 'plaster', 3., grime=.15); en('ogrey', '#57544f', .7, 'plaster', 3., grime=.15); en('oblue', '#1d5cae', .75, 'plaster', 3., grime=.15); en('oochre', '#c9921f', .8, 'plaster', 3., grime=.15); en('owood', '#a8704c', .75, course=.2, block=9., joint=.012, js=.8, alt=lin('#9a6443'), var=.3); en('oblock', '#8d877f', .9, course=.2, block=.4, joint=.012, js=.5, alt=lin('#7f7971'), var=.35)
en('orib', '#4b4742', .5, 'metal', 1.2, metal=.3); en('ocyan', '#1ea6cf', .6); en('onavy', '#123a52', .6); en('osilver', '#c9ced2', .35, metal=.6); en('odeck', '#a89c8c', .9, 'concrete', 3.); en('obeam', '#3d2b20', .85, 'wood', 1.4)
def moda(b):
    b.m = 'enowhite'; b.small = .4; W, D, U, O, T_ = 'enowhite', 'enogrey', 'enoblue', 'enoochre', 'enowood'; low, d0, H, n, ye, top = 17.6, 26.6, 3.05, 5, 43.2, 44.2; Y = [d0 + H * k for k in range(n)]
    P = [(-690.5, 34.9), (-681.9, 34.9), (-681.9, 31.6), (-635.7, 31.6), (-635.7, 56.), (-632., 56.), (-632., 52.2), (-603.6, 52.2), (-603.6, 49.7), (-593.3, 49.7), (-593.3, 79.), (-604., 79.), (-604., 78.), (-650.3, 78.), (-650.3, 76.3), (-657.4, 76.3), (-657.4, 53.6), (-669., 53.6), (-669., 68.6), (-690.5, 68.6)]
    G = dict(frame=(.62, .64, .65), lit=.4, mirror=.22, glass=(.30, .40, .38), blinds=.5); gl = win(1., 1.9, 1, 1, .06, **G); dr = win(1.3, 2.3, 1, 1, .07, lit=.45, **{'frame': (.5, .5, .5), 'mirror': .15})
    def light(u, y, w, h=1.9): return Hole(u, y, w, h, 0, .1, gl, W)
    def split(w, L, east=True):
        """The bars of a window: one big light, beside it a narrow one in two."""
        if w.s.lod: return
        for h in L:
            if h.depth < .5 and h.w > 1.7: a = h.x + h.w * (.18 if east else -.18); e = h.x + (h.w / 2 if east else -h.w / 2); w.face(a - .035, a + .035, h.y, h.y + h.h, -.05, W); w.face(min(a, e), max(a, e), h.y + .62, h.y + .69, -.05, W)
    def deep(u, y, w): return Hole(u, y + .02, w, 2.6, 0, 1.25, dr, W)
    def lay(w, u0, u1, y0, y1, hs, m):
        a = [h for h in hs if u0 <= h.x < u1 and y0 - .01 <= h.y < y1]; wall(w, u0, u1, y0, y1, a, m); split(w, a)
    def rail_(w, u0, u1, y, o=.05, h=1.05, m='tsblack'): balk(w, u0, u1, y, o, m, h, .2 if u1 - u0 < 3 else .3, d=.05)
    def pierced_(w, u0, u1, y, o0, o1=None, h=1.05):
        """Grey sheet railing with short slits; its front may run at a slant from o0 to o1."""
        o1 = o0 if o1 is None else o1; q = lambda u, v, e=0.: w.p(u, v, o0 + (o1 - o0) * (u - u0) / (u1 - u0) + e); f = w.N(0, 0, 1); k = w.N(0, 0, -1)
        w.s.quad([q(u0, y), q(u1, y), q(u1, y + h), q(u0, y + h)], f, D); w.s.quad([q(u0, y, -.04), q(u1, y, -.04), q(u1, y + h, -.04), q(u0, y + h, -.04)], k, D)
        if w.s.lod: return
        import random; R = random.Random(int(u1 * 10 + y)); L = u1 - u0
        for i in range(int(L * 4)):
            a = u0 + .1 + (L - .7) * R.random(); v = y + .12 + .1 * R.randrange(9); w.s.quad([q(a, v, .012), q(a + .4, v, .012), q(a + .4, v + .028, .012), q(a, v + .028, .012)], f, 'enosilver')
    # ground floor and decks: white walls up to the terrace
    for w in b.walls(cw(P)): F(w, W, low, d0)
    for q in ((-669., 53.6, -657.4, 68.6), (-657.4, 68.6, -650.3, 80.7), (-650.3, 78., -604., 80.7), (-632., 49.6, -603.6, 52.2)): b.extrude(rect(*q), low, d0, W, 'enodeck')
    b.extrude(rect(-671.6, 68.6, -657.4, 80.7), low, 27.55, W, 'enodeck'); b.extrude(rect(-657.4, 76.3, -650.3, 79.4), d0, 33.5, W, 'roofwhite')
    # plain upper walls where nothing has been seen (north, west, inner corners), with their parapet
    for w in b.walls(cw(P)):
        nx, nz = w.n; mx, _, mz = w.p(w.L / 2, 0, 0); seen = nx > .9 and mx > -594 or nz > .9 and mz > 77.5 or nx < -.9 and -658 < mx < -657
        if not seen: F(w, W, d0, top)
    b.top(cw(P), 43.05, 'roofwhite'); b.parapet(cw(P), 43.05, top - 43.05, .3, W); b.extrude(rect(-691., 54., -685., 58.), 43., 46.7, W, 'roofwhite'); b.extrude(rect(-676.5, 48.5, -673.5, 51.), 43., 45.7, 'machine', 'machine')
    # east side to 500 East, u from the south-east corner
    w = b.side(-603.6, 49.7, -593.3, 79., 'e'); L = w.L; hs = []
    for k, y in enumerate(Y): hs += [light(1.85, y + .35, 1.7, 2.2), deep(4.3, y, 1.9), light(8.4, y + .7, 2.0), deep(12.2, y, 1.6), light(15.2, y + .7, 2.0), light(18.6, y + .7, 1.3), deep(22.2, y, 1.6), light(24.9, y + .7, 1.7)]
    g2, y2 = Y[2] - .25, Y[2] - .25; lay(w, 0, 7.2, d0, 41.75, hs, W); lay(w, 7.2, 17.8, d0, g2, hs, D); lay(w, 7.2, 17.8, g2, 41.75, hs, W); lay(w, 17.8, 19.4, d0, 41.75, hs, W); w.face(19.4, 21.1, d0, ye, 0, O); lay(w, 21.1, 23.3, d0, 41.75, hs, W); lay(w, 23.3, L, d0, y2, hs, W); lay(w, 23.3, L, y2, ye, hs, D); w.face(0, 19.4, 41.75, ye, 0, O); w.face(21.1, 23.3, 41.75, ye, 0, O)
    if not b.lod:
        for y in Y[:2]: w.face(9.45, 11.35, y + .1, y + 2.75, .025, T_); w.face(14.2, 16.2, y - .25, y + .68, .025, T_)
        for y in Y[2:]: w.face(23.6, 24.0, y + .1, y + 2.8, .025, T_); w.face(25.8, 26.6, y + .1, y + 2.8, .025, T_)
    for y in Y:
        for u in (12.2, 22.2): rail_(w, u - .8, u + .8, y)
    for y in Y[1:]:                                                                                                  # the corner balconies on dark slabs, their front at a slant
        A = [w.p(0, 0, .12), w.p(8.1, 0, 1.45), w.p(8.1, 0, 0), w.p(0, 0, 0)]; A = cw([(p[0], p[2]) for p in A]); b.extrude(A, y - .55, y + .02, D, D); b.top(A, y - .55, D, down=True); pierced_(w, .0, 8.1, y + .05, .10, 1.43)
        if not b.lod: b.quad([w.p(8.08, y + .05, 0), w.p(8.08, y + .05, 1.43), w.p(8.08, y + 1.1, 1.43), w.p(8.08, y + 1.1, 0)], w.N(1, 0, 0), D)
    # south side: white corner wall 9 m wide, the block pier, then bays of window, recess, window
    w = b.side(-602., 70., -593.3, 79., 's'); hs = [light(u, y + .7, ww) for y in Y for u, ww in ((1.0, 2.0), (5.35, 2.4))]; lay(w, 0, w.L, d0, 41.75, hs, W); w.face(0, w.L, 41.75, ye, 0, O); F(b.side(-604., 70., -602., 79., 's'), W, d0, ye)
    p = b.side(-604.1, 76., -601.9, 80.6, 's'); b.extrude(rect(-604.1, 76., -601.9, 80.6), low, 45.5, 'enoblock', 'roofwhite'); q = b.side(-604.1, 76., -601.9, 80.6, 'w'); a, c = 33.3, 42.0
    for v, L_1, L_2 in ((p, p.L, 0.), (q, q.L, 2.7)):
        v.face(L_2, L_1, a + 1.6, c - (1.2 if v is p else 0), .04, 'enocyan'); v.face(L_2, L_1, a, a + 1.6, .04, 'enonavy' if v is q else 'enocyan')
        if v is p: v.face(0, L_1, c - 1.2, c, .04, 'enonavy')
    if not b.lod:
        p.text('MODA', p.L / 2, c - .62, .34, .04, .05, 'enowhite'); p.text('BONNEVILLE', p.L / 2, c - .98, .2, .04, .05, 'enowhite'); q.text('MODA', 3.65, a + .9, .3, .04, .05, 'enowhite'); q.text('BONNEVILLE', 3.65, a + .55, .16, .04, .05, 'enowhite')
        for i, ch in enumerate('LEASING'): q.text(ch, 3.65, c - 1.15 - i * .92, .7, .04, .05, 'enowhite')
    w = b.side(-650.3, 60., -604., 78., 's'); L = w.L; hs = []; q = 6.6; N = int((L - 1.) // q); U1 = [L - 1.2 - q * k for k in range(N)]
    for u in U1:
        for y in Y: hs += [light(u - .4, y + .7, 2.0), deep(u - 3.2, y, 1.5)] + ([light(u - 5.2, y + .7, 1.4)] if u - 5.9 > 0 else [])
    lay(w, 0, L, d0, g2, hs, U); lay(w, 0, L, g2, 41.75, hs, W); w.face(0, L, 41.75, ye, 0, O)
    for u in U1:
        for y in Y:
            rail_(w, u - 3.95, u - 2.45, y)
            if y < Y[2] and not b.lod: w.face(u - 2.2, u - 1.42, y + .1, y + 2.75, .025, T_); w.face(u - 1.4, u + .6, y - .05 if y > d0 else y, y + .68, .025, T_)
    F(b.side(-657.4, 60., -650.3, 76.3, 's'), W, d0, top)
    # the court: blue wall with boards in the lower storeys, white above; timber pergola on the deck
    w = b.side(-657.4, 53.6, -640., 76.3, 'w'); L = w.L; hs = [light(u, y + .5, 1.6, 2.0) for u in (2.8, 8., 13.2, 18.4) for y in Y[:2]] + [Hole(5.4 + 5.2 * k, d0 + .05, 1.0, 2.3, 0, .12, win(1.0, 2.3, 1, 1, .08, lit=.5, **DK), U) for k in range(3)]; lay(w, 0, L, d0, g2, hs, U); w.face(0, L, g2, top, 0, W)
    if not b.lod: [w.face(u, u + 1.4, d0 + .05, g2 - .1, .025, T_) for u in (.3, 6.0, 11.2, 16.4)]
    x0, x1, z0, z1 = -668., -658.6, 63., 67.4
    for x in (x0, (x0 + x1) / 2, x1):
        for z in (z0, z1): b.box(x, d0, z, .3, 2.85, .3, 'enobeam') if not b.lod else b.bar((x, d0, z), (x, d0 + 2.4, z), .15, 'enobeam', 3)
    if not b.lod: [b.box((x0 + x1) / 2, d0 + 2.85, z, x1 - x0 + .6, .3, .2, 'enobeam', bottom=True) for z in (z0, z1)]; [b.box(x0 - .3 + (x1 - x0 + .6) * k / 12, d0 + 3.15, (z0 + z1) / 2, .08, .2, z1 - z0 + 1.2, 'enobeam', bottom=True) for k in range(13)]
    # the deep dark roof edge over the east and south sides
    for q in ((-593.6, 53.5, -591.7, 80.4), (-601.9, 78.6, -593.6, 80.4), (-650.3, 77.7, -604.1, 79.4)): b.extrude(rect(*q), ye, top, D, D); b.top(rect(*q), ye, D, down=True)
    # ground floor to 500 East: ribbed fascia with the terrace on it, white pillars, dark framed shop glass set back
    x, z, f0, f1 = -591.7, 80.7, 24.5, 26.55; A = rect(-601.9, 50.4, x, z); [b.top(q, f1, 'enodeck') for q in (rect(-593.3, 50.4, x, z), rect(-601.9, 79., -593.3, z))]; b.top(rect(-601.9, 79., -593.3, z), f0, W, down=True); b.top(rect(-593.3, 50.4, x, 79.), f0, W, down=True)
    for d in 'esn':
        w = b.side(-601.9, 50.4, x, z, d); u0, u1 = (0, w.L) if d != 'n' else (0, x + 593.3); w.face(u0, u1, f0, f1, 0, 'enorib')
        if not b.lod and d != 'n': [w.box(k * .32, k * .32 + .13, f0, f1 - .05, 0, .06, 'enorib', top=False, bottom=False) for k in range(int(w.L / .32))]
        if d != 'n': pierced_(w, .05, w.L - .05, f1 + .08, -.12)
    w = b.side(-601.9, 50.4, x, z, 'e'); e = b.side(-601.9, 50.4, -593.3, 79., 'e'); sg = win(1.6, 2.6, 1, 2, .07, lit=.8, mirror=.2, **{**DK, 'blinds': 0., 'room': 3})
    e.face(.2, e.L - 1.6, 21.75, f0, .03, 'dark', sg)
    for u in (.35, 11.2, 14.9, 18.6, 26.0, 29.9): w.box(u - .35, u + .35, 20.2, f0, -.7, 0, W, always=True)
    w.text('MODA', 10.9, 24.95, .98, .1, .22, 'enosilver', 'Arial'); w.text('BONNEVILLE', 15.65, 25.3, .56, .1, .2, 'enosilver', 'Arial')
    if not b.lod: w.box(13.2, 18.1, 25.05, 25.13, .1, .18, 'enosilver')
    s = b.side(-601.9, 50.4, -593.3, 79., 's'); s.face(3.4, 8.5, 21.6, f0, .03, 'dark', sg); s.face(.9, 1.9, 21.6, 23.8, .03, 'enonavy'); S = b.side(-601.9, 50.4, x, z, 's'); S.box(S.L - .7, S.L, 20.2, f0, -.7, 0, W, always=True)
    w = b.side(-650.3, 60., -604.1, 80.7, 's'); rail_(w, .1, w.L - .1, d0, -.05); [rail_(v, .1, v.L - .1, 27.55, -.05) for d in 'sw' for v in [b.side(-671.6, 68.6, -657.4, 80.7, d)]]
# ---------------------------------------------------------------- only the seen face is worked out: The Other Place, 469 East 300 South (iUR8QeqjAe0 2685.3 s, south side in deep shade)
en('hgrey', '#c3c3bd', .85, 'plaster', 3.); en('rgrey', '#d3d3cd', .8, 'none', 3., course=.45, block=2.4, joint=.012, js=.6); en('rdark', '#33363a', .6); en('rsail', '#c8b08a', .85); en('kbrick', '#5f3b34', layer='brick', tile=1.2, alt=lin('#52322c'), var=.3); en('kared', '#b3202a', .6); en('kpale', '#e2dbcf', .8)
def other(b):
    b.m = 'enhgrey'; b.small = .3; q = (-630., 119.8, -611.6, 132.4); low, M = 18.6, 'enhgrey'; G = win(1.9, 3.6, 4, 6, .045, lit=.6, mirror=.15, **{**DK, 'blinds': 0., 'room': 2}); w = b.side(*q, 's'); n = 7; c = w.L / n
    hs = [Hole(c * (k + .5), 21.4, 1.9, 3.6, 0, .22, G, M) for k in range(n)]; wall(w, 0, w.L, low, 27.35, hs, M); w.box(0, w.L, low, 21.3, 0, .1, M); w.box(0, w.L, 26.0, 26.2, 0, .1, M, bottom=True); [F(b.side(*q, d), M, low, 27.35) for d in 'new']; flat(b, rect(*q), 26.95, 27.35, M)
    units(b, [(-619., 121., 1., 1.4, 28.5), (-626.3, 127.7, 1.4, 1.2, 28.4)], 26.95)
# ---------------------------------------------------------------- Roux, 515 East 300 South (iUR8QeqjAe0 2693.2 s, south side partly hidden)
def roux(b):
    b.m = 'enrgrey'; b.small = .3; M, D, low = 'enrgrey', 'enrdark', 21.2; x0, x1, xe = -515.6, -508.4, -504.2; zs, zn, zm, ridge = 124.3, 107.7, 114., 119.; S = win(2.4, 1.0, 3, 1, .05, lit=.5, mirror=.2, **DK)
    b.extrude(rect(x0, zn, xe, 116.), low, 27.25, M, None); b.top(rect(x0, zn, xe, 116.), 26.95, 'roofwhite'); b.parapet(rect(x0, zn, xe, 116.), 26.95, .3, .3, M)
    Q = (x0, 116., xe, zs); [F(b.side(*Q, d), M, low, 26.6) for d in 'ew']; w = b.side(*Q, 's'); L = w.L; F(w, M, low, 26.6)
    # the long roof with its ridge from west to east, and the pitched part along the east side
    skin(b, [(x0 - .3, 26.6, zs + .4), (xe, 26.6, zs + .4), (xe, 29.1, ridge), (x0 - .3, 29.1, ridge)], 'enbroof'); skin(b, [(x0 - .3, 27.2, 115.6), (xe, 27.2, 115.6), (xe, 29.1, ridge), (x0 - .3, 29.1, ridge)], 'enbroof'); [b.tri([(x, 26.6, zs), (x, 26.6, 116.), (x, 29.05, ridge)], (n, 0, 0), M) for x, n in ((x0, -1), (xe, 1))]
    xr = -506.8; skin(b, [(x1, 27.6, zm), (xr, 29.15, zm), (xr, 29.15, zs + .4), (x1, 27.6, zs + .4)], 'enbroof'); skin(b, [(xe + .3, 27.6, zm), (xr, 29.15, zm), (xr, 29.15, zs + .4), (xe + .3, 27.6, zs + .4)], 'enbroof'); [(b.quad([(x1, 26.6, z), (xe, 26.6, z), (xe, 27.7, z), (x1, 27.6, z)], (0, 0, n), M), b.tri([(x1, 27.6, z), (xe, 27.7, z), (xr, 29.1, z)], (0, 0, n), M)) for z, n in ((zs, 1), (zm, -1))]
    F(b.side(x1, zm, xe, zs, 'e'), M, 26.6, 27.6)
    w.face(.5, 6.6, 25.2, 26.2, .03, D, S); w.face(7.6, L - .5, 25.2, 26.2, .03, D, S); w.face(.5, L - .5, 23.2, 24.6, .03, D, win(2.4, 1.4, 3, 1, .05, lit=.6, mirror=.2, **DK)); [w.box(u - .07, u + .07, low, 26.6, 0, .1, D) for u in (.1, 3.6, 7.2, L - .1)]
    # tan shade sails over the terrace, dark fence in front
    for a, c in ((-515., -510.8), (-510.2, -505.8)): q = [(a, 25.6, zs + .3), (c, 25.0, zs + .3), (c - .2, 24.9, 127.4), (a + .3, 25.5, 127.2)]; skin(b, q, 'enrsail'); skin(b, q, 'enrsail', (0, -1, 0)); b.bar((c - .2, low, 127.4), (c - .2, 25.0, 127.4), .05, D, 4); b.bar((a + .3, low, 127.2), (a + .3, 25.6, 127.2), .05, D, 4)
    b.box(-510., low, 128.2, 11.6, 24.5 - low, .1, D)
# ---------------------------------------------------------------- Kathmandu Grill, 212 South 700 East (spAurbhXXg8 39.2 to 39.5 s: south-east corner and east side; the letters on the north part cannot be read and are left out)
def kath(b):
    import named_fix; named_fix.market_sign(b, -113.9, -7.75, 'x', 35.35, 41.5)
    b.m = 'enkbrick'; b.small = .3; B, low = 'enkbrick', 33.4; P = cw([(-154., -30.), (-132.6, -30.), (-132.6, -27.), (-123.3, -27.), (-123.3, -13.4), (-125.6, -11.), (-154., -11.)]); G = win(1.6, 2.0, 3, 1, .06, lit=.6, mirror=.15, **DK)
    for w in b.walls(P):
        L = w.L; nx, nz = w.n; F(w, B, low, 41.9)
        if nx > .9 and L > 10:
            for u in (2.5, 6.2): w.face(u - 1.3, u + 1.3, 35.9, 38.1, .03, 'dark', G); awn(w, u - 1.6, u + 1.6, 38.0, 38.95, 1.0)
        elif nz > .5: u = L - 2.2 if L > 5 else L / 2; w.face(u - 1.2, u + 1.2, 35.9, 38.1, .03, 'dark', G); awn(w, u - 1.4, u + 1.4, 38.0, 38.95, 1.0)
    b.top(P, 40.15, 'roofwhite'); b.parapet(P, 40.15, 1.75, .4, B)
    for T, k in (((-128.6, -17.6, -123.2, -10.9), 'e'), ((-154.1, -17.6, -128.6, -11.), 'ws')): [w.box(0 if (T[0] < -150 or d == 'w') else 2.4, w.L, 41.9, 42.85, -.4, 0, B, always=True) for d in k for w in [b.side(*T, d)]]     # the parapet steps up at both southern corners
    w = b.wall((-125.6, -11.), (-123.3, -13.4)); w.box(0, w.L, 41.9, 42.85, -.4, 0, B, always=True); w = b.wall((-128.6, -11.), (-125.6, -11.)); w.box(0, w.L, 41.9, 42.85, -.4, 0, B, always=True)
def awn(w, u0, u1, y0, y1, o):
    """A small awning in red and white stripes."""
    if w.s.lod: return w.quad([(u0, y0, o), (u1, y0, o), (u1, y1, .03), (u0, y1, .03)], w.N(0, .7, .7), 'enkared')
    n = 2 * round((u1 - u0) / .5) + 1
    for k in range(n): a, c = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n; m = 'enkpale' if k % 2 else 'enkared'; w.quad([(a, y0, o), (c, y0, o), (c, y1, .03), (a, y1, .03)], w.N(0, .7, .7), m); w.face(a, c, y0 - .2, y0, o, m)
# ---------------------------------------------------------------- The Landing, formerly The Summit, 470 South 1300 East (row way/187614491: MLk2w4l98jU 2550 to 2564 s, 5Q2tDlBEVRY 353 to 383 s, Commons "The Landing, SLC, UT, east side 2024-09-01.jpg", Xnatedawgx, CC BY-SA 4.0)
en('lwhite', '#e0dcd2', .85, 'plaster', 3., grime=.25); en('lstrip', '#767d86', .8, 'plaster', 3.); en('lapron', '#8f98a2', .7); en('lpale', '#b4b7b8', .7); en('ldark', '#3b3f44', .6); en('lorange', '#d9652f', .6); en('lcream', '#f0e6da', .6); en('ldeck', '#7f8184', .9); en('lscreen', '#3f2c22', .8, 'wood', 1.6)
def landing(b):
    import named_fix; wall = named_fix.fwall
    b.m = 'enlwhite'; b.small = .4; W, low, H, T, par = 'enlwhite', 97.4, 2.72, 130.2, 131.25; Y = [103. + H * k for k in range(10)]; G = dict(frame=(.66, .66, .64), glass=(.33, .38, .41), lit=.4)
    one, two, cor = win(1.1, 1.35, 2, 1, .06, **G), win(2.2, 1.35, 3, 1, .06, **G), win(2.2, 1.65, 3, 1, .07, **G)
    def front(w, L_, first=0, m=W):
        """L_: (u, 1 single or 2 wide window); a window on every floor from first on."""
        hs = [Hole(u, y + .85, 1.1 * k, 1.35, 0, .12, one if k == 1 else two, 'enlpale') for u, k in L_ for y in Y[first:]]; wall(w, 0, w.L, low, par, hs, m)
    def back(w, L_):
        """The same for a wall far from any street: panes without reveals."""
        hs = [Hole(u, y + .85, 1.1 * k, 1.35, 0, .12, one if k == 1 else two, 'enlpale') for u, k in L_ for y in Y[1:]]; b.lod and wall(w, 0, w.L, low, par, hs, W); b.lod or (F(w, W, low, par), panes(w, hs))
    def bay(w, u0, u1, first=0, apron='enlapron'):
        """The glazed strip of a corner bay: apron and glass on every floor."""
        if w.s.lod: w.face(u0, u1, Y[first], T, .05, apron, Pat(u1 - u0, H, .05, u1 - u0 - .05, .95, 2.6, .05, 0, 3, 1, .07, G['frame'], room=2, glass=G['glass'], mirror=.2, lit=.4), 1, 10 - first); return
        w.box(u0, u1, Y[first], T, 0, .06, apron, always=True); [w.face(u0 + .06, u1 - .06, y + .95, y + 2.6, .07, 'dark', cor) for y in Y[first:]]
    # east front in three parts, the middle one a metre forward with the dark strip, the portal and the orange canopy
    e1 = b.side(1309.4, 569.6, 1324.4, 580.6, 'e'); e2 = b.side(1309.4, 580.6, 1325.3, 597.5, 'e'); e3 = b.side(1308.5, 597.5, 1324.4, 603.2, 'e')
    front(e3, [(3.8, 1)]); bay(e3, .02, 2.2); front(e1, [(1.4, 1), (4.2, 2), (7.2, 1)]); bay(e1, e1.L - 2.2, e1.L - .02); front(e2, [(1.4, 1), (4.4, 2), (12.6, 2), (15.5, 1)])
    c = 8.5; e2.box(c - 1.9, c + 1.9, 103., par, 0, .08, 'enlstrip', always=True); q = win(3., 1.5, 3, 1, .07, **G)
    for y in Y[1:]: e2.face(c - 1.5, c + 1.5, y + .85, y + 2.35, .1, 'dark', q); e2.face(c - 1.5, c + 1.5, y + .1, y + .8, .1, 'enlpale')
    e2.box(c - 1.9, c + 1.9, 102., 105.9, .08, .3, 'enldark', always=True); e2.face(c - 1.1, c + 1.1, 103.05, 105.5, .32, 'dark', win(2.2, 2.45, 2, 1, .08, lit=.9, **{**DK, 'blinds': 0.}))
    e2.box(c - 2.3, c + 2.3, 106.1, 106.45, .1, 2.9, 'enlorange', always=True); e2.text('THE LANDING', c, 106.5, .48, 2.7, 2.78, 'enlcream')
    if not b.lod: [b.bar(e2.p(c + s, 106.45, d), e2.p(c + s, 108.6, .1), .03, 'enldark', 4) for s in (-2., 2.) for d in (1.4, 2.7)]
    for d, q in (('n', (1309.4, 580.6, 1325.3, 597.5)), ('s', (1309.4, 580.6, 1325.3, 597.5))): w = b.side(*q, d); w.face(*((0, .95) if d == 'n' else (w.L - .95, w.L)), low, par, 0, W)
    # south front in three planes, corner bays at both ends and at the step
    s1 = b.side(1275.4, 588.2, 1288.7, 602.9, 's'); s2 = b.side(1288.7, 587.2, 1308.5, 603.9, 's'); s3 = b.side(1308.5, 587.2, 1324.4, 603.2, 's')
    front(s1, [(4.6, 1), (8.6, 2)]); bay(s1, .02, 2.2); front(s2, [(4.4, 1), (8.2, 2), (12.4, 1), (16.4, 2)]); bay(s2, .02, 2.2); front(s3, [(2.4, 1), (6.4, 2), (10.6, 1)]); bay(s3, s3.L - 2.2, s3.L - .02)
    b.side(1288.7, 587.2, 1308.5, 603.9, 'w').face(15.7, 16.7, low, par, 0, W); b.side(1288.7, 587.2, 1308.5, 603.9, 'e').face(0, .7, low, par, 0, W)
    # west face: blank blue-grey strip, a row of windows on either side of it, corner bays; it stands on the blank parking base
    w = b.side(1275.4, 588.2, 1288.7, 602.9, 'w'); front(w, [(3.7, 1), (11., 1)], 2); bay(w, .02, 2.2, 2); bay(w, w.L - 2.2, w.L - .02, 2); w.box(5.3, 9.4, 106.7, par, 0, .05, 'enlstrip', always=True)
    base = (1256.8, 577.3, 1276., 611.9); [F(b.side(*base, d), W, low, 106.95) for d in 'nesw']; flat(b, rect(*base), 106.7, 106.95, W); w = b.side(*base, 'w'); [w.face(u - .5, u + .5, 103.6, 104.3, .03, 'dark', win(1., .7, 1, 1, .06, lit=.3, **DK)) for u in (6., 13.5, 21., 28.5)]
    # north side (QEgqxrr_9hE 48 to 50 s and 78 s, from the air): the front wing has the corner strip and two columns of single windows, the wall behind it a wide window and singles; the west side of the front wing is not seen, plain
    w = b.side(1309.4, 569.6, 1324.4, 580.6, 'n'); front(w, [(5.4, 1), (12., 1)]); bay(w, .02, 2.2); w = b.side(1288.7, 587.2, 1309.4, 603.9, 'n'); back(w, [(2.4, 2), (7.2, 1), (11.2, 1), (15.2, 1)]); w = b.side(1275.4, 588.2, 1288.7, 602.9, 'n'); back(w, [(1.4, 1), (5.6, 1), (9.2, 1)]); bay(w, w.L - 2.2, w.L - .02, 1); F(b.side(1309.4, 569.6, 1324.4, 587.2, 'w'), W, low, par)
    for q in ((1275.4, 588.2, 1288.7, 602.9), (1288.7, 587.2, 1308.5, 603.9), (1308.5, 587.2, 1324.4, 603.2), (1309.4, 569.6, 1324.4, 587.2), (1324.3, 580.6, 1325.3, 597.5)): b.top(rect(*q), T, 'roofwhite')
    O = cw([(1275.4, 588.2), (1288.7, 588.2), (1288.7, 587.2), (1309.4, 587.2), (1309.4, 569.6), (1324.4, 569.6), (1324.4, 580.6), (1325.3, 580.6), (1325.3, 597.5), (1324.4, 597.5), (1324.4, 603.2), (1308.5, 603.2), (1308.5, 603.9), (1288.7, 603.9), (1288.7, 602.9), (1275.4, 602.9)]); b.parapet(O, T, par - T, .3, W)
    # the set-back top storeys: windows on the east and north sides from the same film, the other sides plain; roof terrace on the front wing with timber screens and orange loungers
    if not b.lod:
        for q, d, cols in (((1309., 583.5, 1323.3, 598.6), 'e', [(1.25, 2), (3.9, 1), (6.6, 2), (10., 2), (13.6, 2)]), ((1309., 583.5, 1323.3, 598.6), 'n', [(1.5, 2), (4.4, 1)]), ((1288.7, 587.2, 1309., 603.9), 'n', [(2.4, 2), (7.2, 1), (11.2, 1), (15.2, 1)])):
            w = b.side(*q, d); [w.face(u - .55 * k, u + .55 * k, y, y + 1.35, .03, 'enlpale', one if k == 1 else two) for u, k in cols for y in (131.35, 134.1)]
        b.top(rect(1309.7, 569.9, 1324.1, 583.5), T + .02, 'enldeck'); [b.box(x, T, z, a, 2., d, 'enlscreen') for x, z, a, d in ((1314., 577., 2.8, .15), (1312.7, 576., .15, 2.), (1319.6, 577., 2.2, .15), (1320.6, 578., .15, 2.))]; [b.box(x, T, z, .75, .45, 1.8, 'enlorange') for x, z in ((1314.4, 574.6), (1316.4, 574.4), (1318., 575.2), (1322.8, 571.2))]
    for q in ((1288.7, 587.2, 1309., 603.9), (1309., 583.5, 1323.3, 598.6)): b.extrude(rect(*q), T, 137.2, W, None); flat(b, rect(*q), 136., 137.2, W)
    b.extrude(rect(1310.6, 584., 1317.4, 592.6), 136., 140.9, W, 'roofwhite'); units(b, [(1300., 595., 3., 3., 138.2), (1292., 593., 2.4, 2., 137.6), (1282.8, 592.6, 2., 2., 132.5), (1282.8, 596.6, 2., 2., 132.4)], T)
# ---------------------------------------------------------------- Friendship Manor, 1320 East 500 South (row way/230130682: MLk2w4l98jU 2540 to 2577 s, 5Q2tDlBEVRY 346 to 352 s)
en('ntan', '#b3a893', .9, 'none', 3., course=6., block=.3, joint=.03, js=.6, alt=lin('#aa9f8a'), var=.2); en('nplain', '#b0a592', .9, 'concrete', 3.); en('ndark', '#3a3c3a', .7); en('npale', '#cfc8b8', .85, 'plaster', 3.); en('ngreen', '#9fb8a6', .3)
def manor(b):
    import named_fix; wall = named_fix.fwall; named_fix.manor_front(b, b.side(1395.6, 674.7, 1431., 691.4, 'n')); named_fix.manor_sign(b)
    b.m = 'enntan'; b.small = .4; M, D, low, H = 'enntan', 'enndark', 99.6, 2.65; lv = 139.7; R, rail_y = 142.35, 143.35; Y = [107.6 + H * k for k in range(12)]; G = dict(frame=(.30, .30, .28), glass=(.27, .32, .34), lit=.4, mirror=.15)
    P = cw([(1395.6, 674.7), (1431., 674.7), (1431., 679.4), (1435.4, 679.4), (1435.4, 714.8), (1417.4, 714.8), (1417.4, 711.4), (1415.7, 711.4), (1415.7, 694.3), (1398.7, 694.3), (1398.7, 691.4), (1395.6, 691.4)]); four, slim = win(2.8, 1.25, 4, 1, .06, **G), win(.7, 1.25, 1, 1, .06, **G)
    for w in b.walls(P):
        L = w.L; nx, nz = w.n; X = w.p(0, 0, 0)[0]
        if nz < -.9 or nx > .9:                                                                                     # north and east (YPsNXgLZTTs 25 to 27 s, 5Q2tDlBEVRY 348 to 354 s): smooth strips with a ribbon of panes in every storey between broad ribbed panels
            cols = [] if L < 20 else [(1.5, 1.95), (10.65, 4.4), (22.65, 4.4), (33.75, 1.95)] if nz < -.9 else [(2.7, 2.2), (14.25, 4.4), (24.25, 4.4), (30.3, 2.2)]; u0 = 0.
            for c, W in cols + [(L + .3, 0.)]:
                u1 = c - W / 2 - .3; F2 = w.face(u0, u1, low, lv, 0, M)
                if not b.lod: n = max(1, round((u1 - u0) / .72)); [w.box(u0 + (u1 - u0) * (k + .5) / n - .06, u0 + (u1 - u0) * (k + .5) / n + .06, 107.6 if nz < -.9 and L > 20 and u0 < 8 else 105., lv, 0, .09, M, 0, bottom=False) for k in range(n)]
                if not W: break
                wall(w, u1, c + W / 2 + .3, low, lv, [Hole(c, y + .9, W, 1.25, 0, .15, win(W, 1.25, 4 if W > 3 else 3, 1, .06, **G), 'ennplain') for y in Y], 'ennplain'); u0 = c + W / 2 + .3
                if not b.lod: [w.box(d - .13, d + .13, low, lv, 0, .25, 'ennplain', 0, bottom=False) for d in (u1, u0)]
            if L < 20 or nx > .9: w.box(0 if L < 20 else 31.8, L, lv, R - .3, -1.4, 0, M, 0, bottom=False, always=True)       # the blank north-east corner goes up to the roof
        elif nx < -.9 and X < 1396: F(w, 'ennplain', low, lv); w.face(L / 2 - .5, L / 2 + .5, Y[0], lv, .03, D, Pat(1., H, .08, .92, .55, 2.2, .06, 0, 1, 1, .06, G['frame'], room=2, glass=G['glass'], mirror=.15, lit=.35), 1, 12)
        elif nx < -.9 and 1398 < X < 1399.5:                                                                        # the set-back part at the south end with its stack of balconies
            F(w, 'ennplain', low, lv); [w.face(.35, L - .35, y + .1, y + 2.3, .03, 'dark', win(2.2, 2.2, 2, 1, .07, **G)) for y in Y]
            for y in Y: w.box(0, L, y - .2, y, 0, 1.4, D, always=True); balk(w, .02, L, y, 1.38, D, 1., .2, d=.05)
        else: F(w, 'ennplain', low, lv)
        # the open dark storey behind slim posts under a thin roof slab, a pale green glass rail on it
        w.face(.0, L, lv, R - .3, -1.4, D)
        if not b.lod: n = max(1, round(L / 2.7)); [w.box(L * k / n - .09, L * k / n + .09, lv, R - .3, -.25, -.05, 'ennplain', top=False, bottom=False) for k in range(n + 1)]
        w.face(.1, L - .1, R, rail_y, -.15, 'enngreen'); w.s.quad([w.p(L - .1, R, -.17), w.p(.1, R, -.17), w.p(.1, rail_y, -.17), w.p(L - .1, rail_y, -.17)], w.N(0, 0, -1), 'enngreen')
    b.top(P, lv, 'ennplain'); Q = grow(P, .25); b.extrude(Q, R - .3, R, 'ennpale', 'roofwhite'); b.top(Q, R - .3, 'ennpale', down=True)
    for q, y in (((1401.6, 680., 1418., 693.4), 146.5), ((1418., 685., 1425.6, 693.6), 150.7), ((1425.6, 687.4, 1429.6, 693.), 146.5), ((1418.2, 693.6, 1423.8, 714.4), 145.7)): b.extrude(rect(*q), R, y, 'ennpale', 'roofwhite')
    units(b, [(1421., 687.4, 5., 2.4, 153.2), (1431.6, 699., 2.6, 6., 145.2)], R)
# ---------------------------------------------------------------- First Unitarian Church, 569 South 1300 East (row way/506309768: kpmaQc9cIeY 0.8 to 3.4 s from the north-west in the air, 54.6 to 57.5 s the spire)
en('ubrick', '#624840', layer='brick', tile=1.2, alt=lin('#543e38'), var=.3); en('uwhite', '#eeeae0', .75, 'plaster', 3., grime=.2); en('uroof', '#43494a', .9, 'slate', 2.4); en('ucap', '#3b3634', .6, 'metal', 2.); en('ugreen', '#3d4f47', .6, 'metal', 2.); en('uletter', '#8f8a80', .6); en('unew', '#7a5a48', layer='brick', tile=1.2); en('upanel', '#1b2a45', .25, 'none', 3., course=1.68, block=1.0, joint=.035, js=-1.2, grime=.1)
def unitarian(b):
    b.m = 'enubrick'; b.small = .3; B, W, R, low = 'enubrick', 'enuwhite', 'enuroof', 98.3; GW = dict(frame=(.82, .81, .77), glass=(.30, .34, .37), lit=.6, mirror=.15, blinds=0.)
    # nave: ridge west to east, tall round-headed windows between brick piers on the north side, white downpipes
    x0, x1, z0, z1, ev, rd, zm = 1383.9, 1404., 821.2, 832.3, 107.2, 110.2, 826.7; n = b.side(x0, z0, x1, z1, 'n'); L = n.L; q = L / 5; tall = win(1.7, 4.3, 4, 8, .035, arch=1, **GW)
    hs = [Hole(q * (k + .5), 102., 1.7, 4.3, 1, .2, tall, B, (.1, .04)) for k in range(5)]; wall(n, 0, L, low, ev, hs, B, 0., W); [n.box(max(0, q * k - .3), min(L, q * k + .3), low, ev - .35, 0, .25, B) for k in range(6)]; n.box(0, L, ev - .35, ev, 0, .3, W, bottom=True)
    if not b.lod: [b.bar(n.p(q * k + .4, 101.2, .1), n.p(q * k + .4, ev - .3, .1), .05, W, 5) for k in (1, 2, 3, 4)]
    import named_fix; named_fix.court(b, B, W, x0, z1, ev, 1398.6, 1408.6, 847.3); w = b.side(x0, z0, x1, z1, 'w'); F(w, B, low, ev); w.gable(0, w.L, ev, rd - ev, 0, B)
    def roof(xa, za, xb, zb, y0, y1, along='x', e=.35):
        """Two roof planes with their edge, on rectangles whose ridge lies in the middle."""
        if along == 'x': m = (za + zb) / 2; Q = [([(xa, y0, z + s * e), (xb, y0, z + s * e), (xb, y1, m), (xa, y1, m)], (0, 0, s)) for z, s in ((za, -1), (zb, 1))]
        else: m = (xa + xb) / 2; Q = [([(x + s * e, y0, za), (x + s * e, y0, zb), (m, y1, zb), (m, y1, za)], (s, 0, 0)) for x, s in ((xa, -1), (xb, 1))]
        for k, h in Q: skin(b, k, R); a, c = k[0], k[1]; b.quad([(a[0], y0 - .2, a[2]), (c[0], y0 - .2, c[2]), c, a], h, W); i = (h[0] * (e + .02), h[2] * (e + .02)); skin(b, [(a[0], y0 - .2, a[2]), (c[0], y0 - .2, c[2]), (c[0] - i[0], y0 - .2, c[2] - i[1]), (a[0] - i[0], y0 - .2, a[2] - i[1])], W, (0, -1, 0))
    roof(x0 - .2, z0, x1, z1, ev, rd)
    # white portico gable on four columns
    p0, p1, a, c = 1382.4, 1383.9, 822.7, 830.9; w = b.side(p0, a, p1, c, 'w'); L = w.L; w.box(0, L, 106.2, 107.2, -1.5, 0, W, always=True); T = [(-.2, 107.2), (L + .2, 107.2), (L / 2, 109.35)]; w.poly(T, 0, W); [skin(b, [(p0 - .2, 107.2, z), (p1, 107.2, z), (p1, 109.45, (a + c) / 2), (p0 - .2, 109.45, (a + c) / 2)], R) for z in (a - .25, c + .25)]
    if not b.lod: w.box(-.25, L + .25, 107.1, 107.25, -.05, .2, W); w.edge(T[::1], 0, .15, W)
    w.text('UNITARIAN', L / 2, 106.5, .48, .0, .04, 'enuletter'); named_fix.portico(b, W, p0, p1, a, c)
    # steeple over the west end: boarded stage with balustrade and urns, stage with a round ornament, open belfry, bell-shaped cap, green spire
    X, Z = 1386., 827.1; sq = lambda r, y0, y1, m=W, top=W: b.extrude(rect(X - r, Z - r, X + r, Z + r), y0, y1, m, top)
    sq(1.85, 107.6, 111.); sq(2., 111., 111.15); ch = lambda r: kit.chamfer(X - r, Z - r, X + r, Z + r, r * .45); [b.extrude(ch(r), y0, y1, W, W) for r, y0, y1 in ((1.4, 111.15, 113.7), (1.6, 113.7, 113.9), (1.5, 116.1, 116.35))]
    for d in 'nesw':
        w = b.side(X - 1.85, Z - 1.85, X + 1.85, Z + 1.85, d)
        if not b.lod:
            [w.box(0, 3.7, y, y + .06, 0, .03, W) for y in (108.4, 109., 109.6, 110.2)]; w.box(.2, 3.5, 111.85, 111.95, -.15, -.03, W); [w.box(u - .04, u + .04, 111.15, 111.85, -.13, -.05, W, top=False, bottom=False) for u in np.arange(.4, 3.4, .28)]
            v = b.side(X - 1.4, Z - 1.4, X + 1.4, Z + 1.4, d); v.disc(1.4, 112.5, .62, 0, .06, W, 14); v.disc(1.4, 112.5, .48, .06, .08, 'enuletter', 14)
    for v in b.walls(ch(1.25)):                                                                                     # eight-sided belfry, an arch on each broad side
        if v.L < 1.2: v.face(0, v.L, 113.9, 116.1, 0, W)
        elif b.lod: v.face(0, v.L, 113.9, 116.1, 0, W); v.face(v.L / 2 - .42, v.L / 2 + .42, 114., 115.7, .03, 'dark')
        else: pierced(v, [(0, 113.9), (v.L, 113.9), (v.L, 116.1), (0, 116.1)], [Hole(v.L / 2, 113.95, .85, 1.75, 1, .3, None, W, seg=8)], W, 0., W)
    if not b.lod: b.lathe(X, Z, [(.42, 114.2), (.3, 114.75), (0, 114.9)], 'dark', 8)
    if not b.lod: [b.lathe(X + i * 1.75, Z + j * 1.75, [(.14, 111.15), (.14, 111.95), (.07, 112.05), (.17, 112.3), (.12, 112.5), (0, 112.7)], W, 7) for i in (-1, 1) for j in (-1, 1)]
    o = dict(a0=math.pi / 8, a1=math.pi / 8 + 2 * math.pi, flat=True); b.lathe(X, Z, [(1.45, 116.35), (1.3, 116.7), (.95, 117.0), (.75, 117.4), (.7, 117.7)], 'enucap', 8, **o); b.lathe(X, Z, [(.7, 117.7), (0, 121.)], 'enugreen', 8, **o)
    if not b.lod: b.bar((X, 120.8, Z), (X, 121.9, Z), .025, 'dark', 3); b.lathe(X, Z, [(0, 121.15), (.11, 121.26), (0, 121.37)], 'gold', 6); b.bar((X + .1, 121.6, Z), (X + .4, 121.6, Z), .03, 'dark', 3); [b.quad([(X + .1, 121.6 + e, Z), (X - .5, 121.75 + e, Z), (X - .5, 121.7 + e, Z), (X + .1, 121.5 + e, Z)], (0, 0, s), 'dark') for e in (0, -.12) for s in (-1, 1)]
    # the wing behind the nave to the south, hipped at its end (walls: named_fix.court), solar panels on its west slope and on the south slope of the nave
    a0, a1, c0, c1 = 1398.6, 1408.6, 832.3, 847.3; m = 1403.6
    for x, s in ((a0 - .3, -1), (a1 + .3, 1)): k = [(x, ev, c0 - (0 if s < 0 else 10.8)), (x, ev, c1 + .3), (m, 109.8, c1 - 4.6), (m, 109.8, 826.7)]; skin(b, k, R)
    skin(b, [(a0 - .3, ev, c1 + .3), (a1 + .3, ev, c1 + .3), (m, 109.8, c1 - 4.6)], R); b.top(rect(a0 - .3, c0, a1 + .3, c1 + .3), ev, W, down=True); b.quad([(a0 - .3, ev - .2, c0), (a0 - .3, ev - .2, c1 + .3), (a0 - .3, ev, c1 + .3), (a0 - .3, ev, c0)], (-1, 0, 0), W)
    if not b.lod:
        k = lambda x, z: (x, rd - (z - zm) * (rd - ev) / (z1 + .35 - zm) + .1, z); skin(b, [k(1387.6, 828.1), k(1398., 828.1), k(1398., 831.5), k(1387.6, 831.5)], 'enupanel'); k = lambda x, z: (x, ev + (x - a0 + .3) * (109.8 - ev) / (m - a0 + .3) + .1, z); skin(b, [k(1399.4, 833.6), k(1402.7, 833.6), k(1402.7, 841.2), k(1399.4, 841.2)], 'enupanel')
    # flat middle part, the plain modern block at the north-east corner with its slit window and slanting canopy
    b.extrude(rect(1408.6, 821., 1415., 847.3), low, 107.3, B, 'roofwhite'); b.extrude(rect(1404.2, 847.3, 1413.4, 849.7), low, 107.3, B, 'roofwhite'); b.extrude(rect(1409.4, 816., 1415., 821.), low, 107.15, 'enunew', 'roofwhite'); Q = (1404.6, 815.8, 1409.4, 821.2); b.extrude(rect(*Q), low, 108.5, 'enunew', 'roof'); w = b.side(*Q, 'n'); w.face(3.3, 3.65, 102.6, 107.2, .03, 'dark', win(.35, 4.6, 1, 4, .05, lit=.6, **DK)); b.box(1408., 107.3, 832.3, .9, 4.5, .9, B)
    w = b.side(1404.6, 815.8, 1415., 821., 'n'); A = [(1.6, 103.5, 0.), (5.6, 104.1, 0.), (5.6, 104.4, 1.9), (1.6, 103.8, 1.9)]; k = [w.p(*v) for v in A]; skin(b, k, 'enucap'); skin(b, k, 'enucap', (0, -1, 0))
    # the long two-storey wing on the east side; its west face north of the modern block shows from the north-west
    x0, x1, z0, z1, ev = 1415., 1425.4, 803.3, 848., 107.1; w = b.side(x0, z0, x1, 816., 'w'); L = w.L; sash = win(1.1, 1.7, 3, 4, .04, **GW); hs = [Hole(L * (k + .5) / 4, 104.8, 1.1, 1.7, 0, .14, sash, B) for k in range(4)]; wall(w, 0, L, 104.2, ev, hs, B); sill(w, hs, W); w.face(0, L, low, 104.2, .04, W); [w.face(L * (k + .5) / 4 - 1.1, L * (k + .5) / 4 + 1.1, 101.2, 103.7, .06, 'dark', win(2.2, 2.5, 4, 5, .05, **GW)) for k in range(4)]; w.box(0, L, 104.1, 104.35, 0, .12, W)
    w = b.side(x0, 816., x1, z1, 'w'); F(w, B, low, ev)
    for d in 'ns': w = b.side(x0, z0, x1, z1, d); F(w, B, low, ev); w.gable(0, w.L, ev, 2.6, 0, B)
    F(b.side(x0, z0, x1, z1, 'e'), B, low, ev); roof(x0, z0 - .25, x1, z1 + .25, ev, 109.75, 'z')
    if not b.lod:
        for za in (810., 820., 830.): k = lambda x, z: (x, ev + 2.65 * (x - x0 + .35) / 5.55 + .06, z); skin(b, [k(1416.2, za), k(1419.2, za), k(1419.2, za + 8.5), k(1416.2, za + 8.5)], 'enupanel')

def L_(id, name, at, G, fn, refs, skip, outline, **k): return dict(id=id, name=name, at=at, ground=1291 + G, fn=lifted(fn, G), flood=(1., .84, .62), refs=[(x, z, 1291 + y) for x, z, y in refs], skip=skip, outline=outline, **k)
LANDMARKS = [
    L_('stansbury', 'The Stansbury', (-43.8, -45.6), 38.7, stansbury, [(-62, -30, 35.4), (-26, -62, 39.2)], [455579234], [rect(-58.5, -60., -29., -31.)]),
    L_('mount_tabor', 'Mount Tabor Lutheran Church', (-51.8, -130.), 40.2, tabor, [(-66, -114, 39.2), (-36, -135, 40.9)], [455579366], [circle(-51.8, -126.8, 11.5, 12), rect(-60.5, -150., -39., -136.)]),
    L_('house_279_700e', '279 South 700 East', (-53., 126.5), 33.5, a279, [(-70, 134, 32.8), (-37, 118, 34.6)], [455579232], [rect(-67., 120.6, -38.8, 132.3)]),
    L_('markea_court', 'Markea Court', (-119., 95.), 33.1, markea, [(-109, 66, 34.1), (-109, 126, 32.6)], [455579233], [rect(-125., 66.4, -111.4, 125.), rect(-130.4, 115.4, -125., 125.)]),
    L_('belaire_gardens', 'Belaire Gardens', (-49., 60.), 35.4, belaire, [(-69, 41, 35.4), (-69, 78, 34.7)], [509349837], [rect(-66., 41.5, -31., 77.4)]),
    L_('mcdonalds_700e', "McDonald's, 242 South 700 East", (-129., 40.), 34.5, mcd, [(-107, 30, 34.7), (-107, 49, 34.3)], [769659337], [rect(-147.8, 32., -110.2, 48.)]),
    L_('moda_bonneville', 'Moda Bonneville', (-640., 62.), 21.3, moda, [(-693, 60, 20.8), (-655, 29, 21.4), (-589, 66, 21.7), (-640, 83, 21.4)], [595951723], [cw([(-690.8, 34.6), (-682.2, 34.6), (-682.2, 31.3), (-635.4, 31.3), (-635.4, 49.4), (-591.6, 49.4), (-591.6, 80.8), (-674.2, 80.8), (-674.2, 68.8), (-690.8, 68.8)])]),
    L_('kathmandu_grill', 'Kathmandu Grill', (-139., -20.5), 35.5, kath, [(-156, -12, 35.3), (-120, -28, 35.8)], [595951824], [cw([(-154.3, -30.2), (-132.4, -30.2), (-132.4, -27.2), (-123.1, -27.2), (-123.1, -13.3), (-125.5, -10.8), (-154.3, -10.8)])]),
    L_('the_landing', 'The Landing (formerly The Summit)', (1300., 590.), 102.0, landing, [(1327.5, 575, 103.2), (1300, 607, 101.5), (1254.5, 590, 99.3)], [187614491], [rect(1256.6, 577.1, 1276.2, 612.1), rect(1275.2, 587., 1325.5, 604.1), rect(1309.2, 569.4, 1325.5, 588.)]),
    L_('friendship_manor', 'Friendship Manor', (1415.5, 694.), 104., manor, [(1415, 671, 104.8), (1438, 695, 105.0), (1392.5, 683, 102.6)], [230130682], [rect(1395.4, 674.5, 1435.6, 694.5), rect(1415.5, 694., 1435.6, 715.)]),
    L_('first_unitarian', 'First Unitarian Church', (1404., 826.), 100.9, unitarian, [(1380.5, 827, 100.3), (1393, 818, 100.7), (1395, 836, 100.6)], [506309768], [rect(1382.2, 821., 1408.6, 832.5), rect(1398.4, 832., 1425.6, 848.), rect(1404.4, 815.6, 1415., 832.), rect(1414.8, 803.1, 1425.6, 848.2)]),
]
