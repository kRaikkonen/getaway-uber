# Main Street, South Temple to 500 South: the street fronts that had no model of their own.
# Plan: OSM set right by the lidar's edges; heights and roofs: lidar. Faces: docs/observed_downtown.md section 1 with its films (looked at in the player only) and the freely
# licensed photographs on Wikimedia Commons of the Karrick, Lollin, McIntyre, Crandall (McCornick), Herald, Tracy, Felt, New Grand Hotel, Daynes and Whiskey Street fronts
# (looked at on the page only, nothing kept). A face that no picture shows is a plain wall.
import random
import kit
from kit import *
from defs.apartments import cheek, flat, bars
from defs.trolley_north import units, ell, clawn, G, osm
from defs.south4th_east import S, E, Wd, N, one, wallpq, LM, DK, RM
from defs.south4th_mid import *
from defs.side_200_500e import aw, rose, fire, box4, basket, WH, BL, SH, NO

ST = dict(frame=(.05, .055, .06), glass=(.17, .21, .24), mirror=.24, lit=.28, cool=.3, blinds=.35); SW = {**ST, 'frame': (.50, .50, .47)}; GN = {**SH, 'frame': (.035, .075, .062)}; RD = {**SH, 'frame': (.115, .022, .018)}; OF = {**ST, 'lit': .35, 'cool': .7}
def row(b, sg, xF, HS):
    """Neighbours wall to wall. sg +1: they face east, -1: west. HS from north to south: (z0, z1, [(depth0, depth1, height)], wall, roof). Fronts are drawn apart; every step between roofs gets its wall, nothing hidden is drawn."""
    X = lambda d: xF - sg * d; R = lambda p, q: (min(X(p), X(q)), max(X(p), X(q)))
    def at(h, d):
        for p, q, y in h[2]:
            if p <= d < q: return y
        return -1.2
    for z0, z1, segs, m, *r in HS:
        for p, q, y in segs:
            if q - p > .6 or not b.lod: a, c = R(p, q); b.top(rect(a, z0, c, z1), y, r[0] if r else 'roofwhite')
        for (p, q, y), t in zip(segs, segs[1:] + [(0, 0, -1.2)]):
            if y == t[2]: continue
            back = y > t[2]; w = (Wd if (sg > 0) == back else E)(b, z0, z1, X(q)); w.face(0, w.L, min(y, t[2]), max(y, t[2]), 0, m)
    for A, B in zip([None] + HS, HS + [None]):
        z = A[1] if A else B[0]; D = sorted({d for h in (A, B) if h for s in h[2] for d in s[:2]}); run = []
        for p, q in zip(D[:-1], D[1:]):
            ha, hb = (at(A, (p + q) / 2) if A else -1.2), (at(B, (p + q) / 2) if B else -1.2)
            if run and run[-1][2:] == [ha, hb]: run[-1][1] = q
            else: run.append([p, q, ha, hb])
        for p, q, ha, hb in run:
            if ha == hb or (b.lod and q - p < .6): continue
            a, c = R(p, q); (S if ha > hb else N)(b, a, c, z).face(0, c - a, min(ha, hb), max(ha, hb), 0, (A if ha > hb else B)[3])
def wins(w, us, y, W, H, m, st=ST, px=1, py=2, sill=None, lint=None, arch=0, g=.12, lh=.26, o=.02, d=.14):
    """A line of equal windows: one pattern over the line, sills and lintels in relief."""
    if len(us) > 1: p = us[1] - us[0]; w.face(us[0] - p / 2, us[-1] + p / 2, y - .1, y + H + .1, o, m, Pat(p, H + .2, (p - W) / 2, (p + W) / 2, .1, H + .1, d, arch, px, py, **st), len(us), 1)
    else: w.face(us[0] - W / 2 - .1, us[0] + W / 2 + .1, y - .1, y + H + .1, o, m, Pat(W + .2, H + .2, .1, W + .1, .1, H + .1, d, arch, px, py, **st), 1, 1)
    if w.s.lod: return
    for u in us:
        if sill: w.box(u - W / 2 - g, u + W / 2 + g, y - .16, y, 0, .12, sill, bottom=False)
        if lint: w.box(u - W / 2 - g, u + W / 2 + g, y + H, y + H + lh, 0, .07, lint, bottom=False)
def bay(w, uc, W, d):
    """The three walls of a slanted bay window, left to right, and its plan."""
    P = [w.p(u, 0, o)[::2] for u, o in ((uc - W / 2, 0), (uc - W / 2 + d, d), (uc + W / 2 - d, d), (uc + W / 2, 0))]; c = w.p(uc, 0, -1.)[::2]; return [wallpq(w.s, P[i], P[i + 1], c) for i in range(3)], P
def trims(w, L): [w.box(-.02, w.L + .02, y0, y1, 0, o, m, always=(y1 - y0) * o > .12) for y0, y1, o, m in L]
def up(q, t, u, v, h, m):
    """Letters that read upwards."""
    if q.s.lod: return
    k = len(q.s.P); q.text(t, u, v, h, .02, .05, m, 'Arial', 'bold'); P = q.s.P
    for i in range(k, len(P)): p = P[i]; a = (p[0] - q.a[0]) * q.t[0] + (p[2] - q.a[1]) * q.t[1] - u; y = p[1] - q.y0 - v - h / 2; o = (p[0] - q.a[0]) * q.n[0] + (p[2] - q.a[1]) * q.n[1]; P[i] = q.p(u - y, v + a, o)
def kiosk(b, x, z, y, low, eave, roof):
    k = 6; b.lathe(x, z, [(1.05, y - .3), (1.05, y + 1.15)], low, k, flat=True); b.lathe(x, z, [(.98, y + 1.15), (.98, y + 2.55)], 's8pst', k, flat=True); b.lathe(x, z, [(1.0, y + 2.5), (1.5, y + 2.55), (1.5, y + 2.85)], eave, k, flat=True); b.lathe(x, z, [(1.5, y + 2.85), (.75, y + 3.35), (.12, y + 3.7)], roof, k, flat=True)
    if not b.lod: [b.box(x + 1.02 * math.cos(a), y - .3, z + 1.02 * math.sin(a), .1, 2.9, .1, low) for a in [i * math.pi / 3 for i in range(6)]]
def fence(w, u0, u1, d=2.2, step=.28): bars(w, [(u0, .2), (u0, d), (u1, d), (u1, .2)], -.1, 1.05, 's7blk', step, .012)

pl('s8pst', '#5f6a70', .5); mat('s8gold', hx('#c79a3c', .7), .45, 'metal', 2.); pl('s8wh', '#dcd8cc', .55); pl('s8cre', '#d9cfb6', .55); pl('s8och', '#b98a3a', .5); pl('s8teal', '#2c6a68', .45); mat('s8red', hx('#c23a28', .6), .7, 'none', 2.); mat('s8blu', hx('#2f5f9e', .5), .7, 'none', 2.); mat('s8tan', hx('#c79a6a', .55), .8, 'none', 2.); pl('s8drk', '#34343a', .5); mat('s8letr', (.62, .035, .025), .5, 'none', 2.); kit.GLOW.add('s8letr')

# ================================================================ 120 to 128 South, facing east: Tamarind and the souvenir shop, Edinburgh Castle, the Beerhive
bk('s8bh', '#a5563a', '#8f4a34', .5, var=.35); mat('s8bhs', hx('#b9ac94', .5), .85, 'plaster', 2.4, grime=.35); pl('s8vio', '#6b6672', .5); mat('s8grn', hx('#5f9a6c', .45), .3, 'none', 2.); kit.GLOW.add('s8grn'); pl('s8fad', '#b7a68e', .55); mat('s8dgr', hx('#1f4634', .5), .7, 'none', 2.); pl('s8edl', '#7d4a3c', .5)
RDP = {**RD, 'frame': (.20, .042, .026)}
def doodles(w, u0, u1, y0, top, seed, step=2.35):
    """Close black line figures of our own on white, with spots of colour, after the look of the wall painting."""
    r = random.Random(seed); n = int((u1 - u0) / step)
    for i in range(n):
        u = u0 + (i + .5) * (u1 - u0) / n; h = top(u); k = int((h - y0) / step)
        for j in range(k):
            y = y0 + (j + .5) * (h - y0) / k; a, c = r.uniform(.85, 1.12), r.uniform(.8, 1.1); du, dy = r.uniform(-.1, .1), r.uniform(-.1, .1); t = r.random(); q = 5 + int(r.random() * 4); e = [(u + du + a * math.cos(x + t) * (1 + .22 * math.cos(3 * x + 5 * t)), y + dy + c * math.sin(x + t)) for x in [2 * math.pi * s / q for s in range(q)]]; f = [(u + du + (x - u - du) * .84, y + dy + (v - y - dy) * .84) for x, v in e]
            if t < .42: w.poly(f, .026, ('s8red', 's8blu', 's8tan')[int(t * 21) % 3])
            w.band(f, e, .03, 's7blk', closed=True)
            for s in range(1 + int(r.random() * 2)): x, v = u + du + r.uniform(-.3, .3), y + dy + r.uniform(-.25, .3); w.poly(ell(x, v, .13, .16, 5), .034, 's7blk')
            k0 = r.uniform(-.5, .5); w.quad([(u + 1.0 + .1 * k0, y + .75, .029), (u + 1.3 + .1 * k0, y + .7, .029), (u + 1.25, y + 1.45 + .2 * k0, .029), (u + .95, y + 1.3, .029)], w.N(), 's7blk') if i < n - 1 and j < k - 1 else None
            x = r.uniform(-.4, .4); w.quad([(u + x - .35, y - .3, .034), (u + x - .3, y - .36, .034), (u + x + .4, y - .2, .034), (u + x + .35, y - .13, .034)], w.N(), 's7blk')
def main120(b):
    far = b.lod; XF = -1798.7; A = [(0, .4, 10.9), (.4, 9, 10.3), (9, 22, 9.8), (22, 32, 9.2), (32, 42.6, 8.5)]
    row(b, 1, XF, [(-265.5, -254.3, A, 's7wht'), (-254.3, -248.2, [(0, .4, 10.8), (.4, 9, 10.4), (9, 20, 9.9), (20, 33, 9.2), (33, 42.6, 5.1)], 's8bhs'), (-248.2, -240., [(0, .5, 20.), (.5, 14, 19.0), (14, 27, 18.0), (27, 30.5, 14.7), (30.5, 33.4, 5.8)], 's8bh'), (-240., -236.8, [(1.5, 27, 18.2)], 's8bh')])
    # 120 and 122
    e = E(b, -265.5, -254.3, XF); L = e.L; e.face(0, L, -.6, 10.9, 0, 's8wh'); e.box(0, L, 10.75, 10.95, -.05, .08, 's5grey', always=True)
    wins(e, [1.3, 3.0, 4.7], 7.7, .95, 1.3, 's8wh', DK, 1, 2); one(e, .3, 2.6, .05, 3.2, .03, 's7blk', 2, 2, SH); one(e, 2.75, 3.75, .03, 3.2, .03, 's7blk', 1, 2, SH); one(e, 3.9, 5.2, .05, 3.2, .03, 's7blk', 1, 2, SH); one(e, 5.6, 7.6, .1, 2.9, .03, 's8wh', 2, 2, SH)
    e.box(8.0, 10.9, -.5, 3.3, 0, .75, 's7blk', always=True, bottom=False); one(E(b, -265.5, -254.3, XF + .75), 8.3, 10.6, .05, 2.5, .02, 's7blk', 3, 1, SH); e.box(.15, 5.3, 3.75, 6.3, 0, .14, 's8blu', always=True)
    if far: e.face(6.2, 10.6, 5.4, 6.0, .02, 's7blk')
    else:
        e.poly([(.4, 5.05), (5.1, 5.05), (4.5, 5.55), (4.0, 5.25), (3.1, 6.1), (2.5, 5.6), (1.8, 5.95), (1.0, 5.3)], .15, 's7wht'); e.text('UNIQUELY UTAH', 2.72, 4.45, .45, .14, .16, 's5txt', 'Arial', 'bold'); e.text('SOUVENIR CO.', 2.72, 3.9, .42, .14, .16, 's5txt', 'Arial', 'bold'); e.text('122', 4.5, 2.7, .16, .04, .05, 's5txt', 'Arial', 'bold', simp=0.05)
        e.text('tamarind', 8.6, 5.35, .74, .02, .05, 's7blk', 'Century Gothic', 'normal', simp=0.04); e.poly(ell(8.3, 7.5, .3, .75, 9, -.2), .03, 's7blk'); e.poly(ell(8.95, 7.75, .55, .22, 9, .5), .03, 's7blk'); e.text('NOW OPEN', 9.45, 2.75, .26, .77, .79, 's5txt', 'Arial', 'bold', simp=0.06)
    n = N(b, XF - 42.6, XF, -265.5); top = lambda u: next(y for p, q, y in A if p <= u <= q) - .15
    if far:
        for i, m in enumerate(('s8red', 's8blu', 's7blk', 's8tan', 's7blk', 's8red')): n.poly(ell(4 + 7 * i, 4.6 + (i % 2) * 1.6, 1.3, 1.1, 5), .03, m)
    else: doodles(n, .5, 42.2, .3, top, 5)
    b.box(-1799.4, -.6, -281.4, .3, 2.1, 29.6, 's7con'); c = E(b, -296.2, -266.6, -1799.3); bars(c, [(.1, 0), (c.L - .1, 0)], 1.5, .55, 's7blk', 1.6, .02)
    # Edinburgh Castle
    e = E(b, -254.3, -248.2, XF); L = e.L; e.face(0, L, 3.5, 10.8, 0, 's8cre'); e.box(0, L, 10.7, 10.88, -.05, .1, 's5grey', always=True); e.face(0, 1.05, -.6, 3.5, 0, 's8och'); e.face(L - 1.05, L, -.6, 3.5, 0, 's8och'); e.face(1.05, L - 1.05, -.6, 3.5, 0, 's7blk'); one(e, 1.1, 2.4, .5, 3.1, .02, 's7blk', 1, 1, SH); one(e, 2.5, 3.9, .03, 2.7, .02, 's7wht', 2, 1, {**SH, 'frame': (.55, .55, .53)}); one(e, 4.0, 5.0, .5, 3.1, .02, 's7blk', 1, 1, SH)
    e.box(-.02, L + .02, 3.35, 3.6, 0, 1.6, 's8drk', always=True); e.box(-.04, L + .04, 3.6, 3.68, 0, 1.64, 's7wht', always=True); e.box(2.4, 3.7, 2.85, 3.3, .75, .85, 's8och')
    if far: e.face(.8, 5.3, 8.0, 8.7, .02, 's8edl')
    else: e.text('Edinburgh Castle', L / 2, 8.1, .6, .01, .03, 's8edl', 'Old English Text MT', 'normal'); e.text('Scottish Imports', L / 2, 7.35, .36, .01, .03, 's8edl', 'Old English Text MT', 'normal', simp=0.05); e.poly([(1.6, 4.3), (4.5, 4.3), (4.5, 5.9), (4.25, 5.9), (4.25, 5.6), (3.9, 5.6), (3.9, 6.5), (3.2, 6.5), (3.2, 5.6), (2.3, 5.6), (2.3, 6.1), (1.6, 6.1)], .015, 's8fad')
    # the painted sign of the jeweller on the Beerhive's north wall
    n = N(b, XF - 7.6, XF, -248.2); n.box(.95, 7.35, 11.3, 16.2, 0, .1, 's8cre', always=True); n.box(1.05, 7.25, 11.4, 16.1, .1, .13, 's8dgr', always=True)
    if far: n.face(1.9, 6.4, 13.6, 14.9, .14, 's7wht')
    else: n.text('ESTABLISHED 1862', 4.15, 15.45, .3, .13, .15, 's8cre', 'Arial', 'normal', simp=0.06); n.text('Daynes', 4.15, 13.8, 1.1, .13, .16, 's7wht', 'Segoe Script', 'bold'); n.text('JEWELRY CO.', 4.7, 13.0, .5, .13, .16, 's7wht', 'Arial', 'bold', simp=0.05); n.text('DIAMONDS', 2.6, 12.35, .34, .13, .15, 's8cre', 'Arial', 'normal', simp=0.06); n.text('WATCHES', 2.6, 11.8, .34, .13, .15, 's8cre', 'Arial', 'normal', simp=0.06)
    # Beerhive
    e = E(b, -248.2, -240., XF); L = e.L; B, T = 's8bh', 's8bhs'; e.face(0, L, 4.5, 20., 0, B); e.face(0, L, -.6, 4.5, 0, T); trims(e, [(3.55, 4.45, .16, 's8vio'), (4.45, 4.7, .32, T), (8.55, 8.75, .1, T), (12.65, 12.85, .1, T), (16.9, 17.2, .16, T), (18.7, 19.1, .45, 's7rst'), (19.1, 19.5, .7, 's7rst')])
    for y in (5.7, 9.75, 13.85): wins(e, [1.35], y, 1.75, 2.4, B, SW, 2, 2, T, T, g=.15, lh=.34); wins(e, [L - 1.35], y, 1.75, 2.4, B, SW, 2, 2, T, T, g=.15, lh=.34)
    at = len(b.P); q, P = bay(e, L / 2, 3.1, .75)
    for i, k in enumerate(q):
        k.face(0, k.L, 4.7, 17.1, 0, 's8drk')
        for y in (5.6, 9.7, 13.8): one(k, .1, k.L - .1, y, y + 2.5, .02, 's8drk', 2 if i == 1 else 1, 2, SW)
        if not far: [k.box(0, k.L, y, y + .15, 0, .08, 's7blk') for y in (4.9, 8.75, 12.85, 16.8)]
    b.top(P, 17.1, 's8drk'); b.top(P, 4.7, 's8drk', down=True, ao=.6); b.free.append((at, len(b.P)))
    if not far: e.dentils(.2, L - .2, 18.3, 18.7, 0, .4, .55, .4, 's7rst'); [e.box(u - .3, u + .3, -.6, 3.55, 0, .2, T, bottom=False) for u in (.3, 2.75, 5.45, L - .3)]
    [one(e, a, c, .05, 2.75, .03, 's8red', 4, 4, RDP) for a, c in ((.65, 2.4), (3.1, 5.1), (5.8, 7.55))]; [e.face(a, c, 2.85, 3.4, .03, 's8grn') for a, c in ((.65, 2.4), (3.1, 5.1), (5.8, 7.55))]
    if far: e.face(1.6, 6.6, 3.8, 4.2, .18, 's8gold')
    else:
        e.text('BEERHIVE PUB', L / 2, 3.76, .5, .16, .19, 's8gold', 'Georgia', 'bold', simp=0.04); fence(e, .2, L - .2); p = e.p(L - .3, 0, .75); b.lathe(p[0], p[2], [(.1, 4.75), (.34, 4.85), (.36, 5.1), (.25, 5.4), (.05, 5.6)], 's8gold', 7); b.bar(e.p(L - .3, 5.65, 0), e.p(L - .3, 5.65, .9), .02, 's7blk')
    b.box(-1803.6, 19.0, -244.1, 3.2, 2.7, 4.4, B, 'roofwhite')
    # the glass slot towards the Kearns Building
    e = E(b, -240., -236.8, XF - 1.5); e.face(0, e.L, -.6, 18.2, 0, 's7blk'); one(e, .15, e.L - .15, .05, 3.0, .03, 's7blk', 2, 1, SH); one(e, .15, e.L - .15, 3.3, 18., .03, 's7blk', 2, 8, OF)

# ================================================================ The fenced lot and Ray's Barbershop, 144 South
bk('s8ora', '#b07c4c', '#9c6b42', .5, grime=.4); pl('s8rs', '#7a2a26', .5); pl('s8can', '#8f9092', .5)
def main144(b):
    far = b.lod; XF = -1799.6; row(b, 1, XF, [(-181.1, -166., [(0, .4, 6.9), (.4, 18, 6.5), (18, 44.4, 6.1)], 's8ora'), (-166., -159.4, [(0, .4, 9.4), (.4, 8, 9.1), (8, 26, 8.7), (26, 38.4, 6.6)], 's8drk')])
    e = E(b, -181.1, -166., XF); L = e.L; e.face(0, L, -.6, 6.9, 0, 's7wht'); e.box(0, L, 6.75, 6.95, -.05, .1, 's5grey', always=True); e.box(0, L, 3.05, 3.4, 0, 1.3, 's8can', always=True)
    r = random.Random(3)
    for i in range(6):
        a, c = .3 + i * 2.43, 2.55 + i * 2.43; e.face(a, c, 0, 3.0, .02, ('s8rs', 's7blk')[i % 2])
        if not far:
            for k in range(4): u, y = a + .55 + .35 * k, .55 + .62 * k; v = r.uniform(.25, .55); e.poly([(u - .35, y - .3), (u + v, y - .1), (u + .45, y + .35), (u - .1, y + v)], .03, ('s7blk', 's8red', 's8rs', 's8och')[(i * 3 + k) % 4] if i % 2 else ('s7blk', 's8red', 's7blk', 's8och')[(i + k) % 4])
    if far: e.face(6., 14., 4.4, 5.9, .02, 's7blk')
    else: e.text("RAY'S", 10.4, 5.35, .95, .02, .05, 's7blk', 'Segoe Print', 'bold'); e.text('BARBER SHOP', 10.4, 4.05, .85, .02, .05, 's7blk', 'Segoe Print', 'bold'); e.text('EST.', 6.6, 5.6, .3, .02, .04, 's7blk', 'Segoe Print', 'bold')
    e = E(b, -166., -159.4, XF); e.face(0, e.L, -.6, 9.4, 0, 's8drk')
    # the bare north wall with its painting, the iron fence along the footway
    n = N(b, XF - 44.4, XF, -181.1); n.face(12., 41., -.3, 2.7, .02, 's8red'); K = 5 if far else 26
    for i in range(K):
        u = 13.5 + (26. / K) * i; y = 1.2 + .55 * math.sin(i * 2.1); m = ('s7wht', 's7blk')[i % 2]
        if far: n.poly(ell(u, y, 1.6, .8, 5, i), .03, m)
        else: R_ = .55 + .3 * abs(math.sin(i * 1.3)); A = [i * 1.7 + .75 * k for k in range(7)]; n.band([(u + (R_ - .22 - .05 * k) * math.cos(t), y + (R_ - .22 - .05 * k) * math.sin(t)) for k, t in enumerate(A)], [(u + (R_ - .04 * k) * math.cos(t), y + (R_ - .04 * k) * math.sin(t)) for k, t in enumerate(A)], .03 + .003 * (i % 3), m)
    f = E(b, -203.6, -181.2, -1799.4); bars(f, [(.05, 0), (f.L - .05, 0)], .1, 1.75, 's7blk', .3, .012)
    if not far: [f.box(u - .04, u + .04, -.3, 1.95, -.04, .04, 's7blk') for u in [.05 + k * (f.L - .1) / 9 for k in range(10)]]

# ================================================================ 236 to 256 South: Karrick, Lollin, David Keith
bk('s8kb', '#a5563f', '#954c38', .5, js=.08); mat('s8ks', hx('#cfc6b2', .5), .85, 'plaster', 2.4, grime=.3); pl('s8kr', '#6e2a2a', .5); pl('s8km', '#4a4240', .5); mat('s8lo', hx('#b9ac98', .5), .85, 'plaster', 2.6, course=.62, block=1.5, joint=.012, js=.15, grime=.35); mat('s8dk', hx('#a99c88', .48), .88, 'plaster', 2.6, course=.55, block=1.4, joint=.014, js=.2, grime=.4); pl('s8gs', '#2f5a4e', .42); pl('s8kt', '#c09a78', .5); mat('s8amb', hx('#c98d4c', .42), .35, 'none', 2.); mat('s8gra', hx('#2c2c2e', .5), .35, 'stone', 1.2, grime=.2); mat('s8prt', hx('#c9c6bf', .5), .6, 'none', 2.)
def hbowl(b, w, u, y, r):
    """A half round balcony of dark metal on a bowl, with an iron rail."""
    at = len(b.P); n = 4 if b.lod else 8; pr = [(.12, -.95), (.55, -.75), (.88, -.35), (1., -.12), (1.05, 0)] if not b.lod else [(.2, -.9), (1.05, 0)]; A = [math.pi * i / n for i in range(n + 1)]; q = lambda k, v, a: (u + r * k * math.cos(a), y + v, .9 * r * k * math.sin(a))
    for (k0, v0), (k1, v1) in zip(pr[:-1], pr[1:]):
        for a, c in zip(A[:-1], A[1:]): m = (a + c) / 2; w.quad([q(k0, v0, c), q(k0, v0, a), q(k1, v1, a), q(k1, v1, c)], w.N(math.cos(m), -.6, math.sin(m)), 's8km')
    b.fan([w.p(*q(1.05, 0, a)) for a in A], [(0, i, i + 1) for i in range(1, n)], (0, 1, 0), 's8km')
    if not b.lod: bars(w, [(u + r * math.cos(a), .9 * r * math.sin(a)) for a in A], y, .95, 's7blk', .16, .012)
    b.free.append((at, len(b.P)))
def main236(b):
    far = b.lod; XF = -1799.6; row(b, 1, XF, [(14.1, 23., [(0, .5, 15.0), (.5, 28.5, 14.7)], 's8kt'), (23., 31.8, [(0, .4, 14.9), (.4, 8, 14.3), (8, 28.5, 13.9)], 's8lo'), (31.8, 71.8, [(0, .5, 16.4), (.5, 5., 16.0), (5., 12., 15.4), (12., 44.4, 10.3)], 's8dk')])
    # ---- Karrick Block, 1887
    e = E(b, 14.1, 23., XF); L = e.L; B, T, R_, M = 's8kb', 's8ks', 's8kr', 's8km'; e.face(0, L, 5.4, 15., 0, B); e.face(0, L, -.6, 5.4, 0, R_)
    for u in (.3, L - .3):
        e.box(u - .3, u + .3, -.6, 5.4, 0, .16, B, always=True, bottom=False)
        if not far: [e.box(u - .32, u + .32, y, y + .42, 0, .19, T) for y in (0, .95, 1.9, 2.85, 3.8, 4.75)]
    e.box(.6, L - .6, 3.95, 5.35, 0, .35, M, always=True); e.box(.5, L - .5, 5.25, 5.5, 0, .6, M, always=True)
    c = L / 2; one(e, .75, 3.0, .7, 2.0, .03, R_, 1, 1, SH); e.face(.8, 2.95, 2.1, 3.85, .04, 's8prt'); one(e, 3.35, 5.3, .03, 3.85, .02, R_, 2, 2, RD); one(e, 5.7, L - .75, .7, 2.0, .03, R_, 1, 1, SH); e.face(5.75, L - .8, 2.1, 3.85, .04, 's8prt')
    if not far:
        for a in (.8, 5.75): [e.quad([(a + .3 + .36 * k, 2.15, .05), (a + .5 + .36 * k, 2.15, .05), (a + .42 + .36 * k, 3.35, .05), (a + .28 + .36 * k, 3.4, .05)], e.N(), 's5grey') for k in range(5)]
        e.poly(ell(4.1, 1.55, .27, .62, 10), .045, 's7gls'); e.band(ell(4.1, 1.55, .27, .62, 10), ell(4.1, 1.55, .33, .69, 10), .05, 's8gold', closed=True); e.text('Wilson-Davis & Co. Inc.', 6.95, 1.6, .19, .04, .05, 's8gold', 'Georgia', 'bold', simp=0.07)
    for y, H in ((5.95, 2.75), (10.1, 2.35)): wins(e, [1.4], y, 1.05, H, B, SW, 1, 2, T, B); wins(e, [L - 1.4], y, 1.05, H, B, SW, 1, 2, T, B); aw(e, c, y - .3, 1.6, H + .55, .02, B, 2, 2, 2, None, st=ST)
    trims(e, [(9.15, 9.4, .14, T), (12.95, 13.5, .08, B), (13.55, 13.75, .2, T), (14.35, 14.95, .5, R_)]); [e.box(a, a + 2.0, 12.98, 13.45, 0, .12, 's7wht', always=True) for a in (.55, L - 2.55)]
    if not far:
        e.dentils(.6, L - .6, 13.75, 14.35, 0, .34, .52, .45, T); [e.text(t, u, 13.1, .23, .12, .14, R_, 'Arial', 'bold') for t, u in (('KARRICK', 1.55), ('BUILDING', L - 1.55))]
        for u in (2.55, L - 2.55): e.column(u, 9.8, 13.7, .33, .1, B, 8); [e.column(u, y, y + .16, .37, .1, T, 8, base=False) for y in (10.4, 11.3, 12.2, 13.0)]; p = e.p(u, 0, .1); b.lathe(p[0], p[2], [(.05, 8.9), (.2, 9.2), (.36, 9.8)], B, 8)
        for u in (.35, L - .35): e.box(u - .3, u + .3, 12.9, 14.4, 0, .42, R_, bottom=False); e.disc(u, 14.1, .16, .42, .46, 's7wht', 8)
    for u in (2.55, L - 2.55): p = e.p(u, 0, -.1); b.lathe(p[0], p[2], [(.34, 14.9), (.2, 15.3), (.42, 15.6), (.46, 16.1), (.2, 16.4), (.1, 16.75), (.03, 17.1)] if not far else [(.3, 14.9), (.45, 15.8), (.03, 17.1)], 's8pst', 8 if not far else 4)
    hbowl(b, e, c, 5.85, 1.5); hbowl(b, e, c, 9.75, 1.3)
    n = N(b, XF - 28.5, XF, 14.1); n.face(0, .7, -.6, 5.4, .02, B); [wins(n, [2.6], y, 1.3, 1.9, 's8kt', RD, 2, 2) for y in (6.2, 9.8)]
    # ---- Lollin Block, 1894
    e = E(b, 23., 31.8, XF); L = e.L; T = 's8lo'; e.face(0, L, -.6, 14.9, 0, T); us = [1.73 + 1.78 * k for k in range(4)]
    wins(e, us, 5.75, 1.34, 2.55, T, SW, 1, 2); wins(e, us, 9.75, 1.3, 2.3, T, SW, 1, 2, None, None, 1); trims(e, [(4.55, 4.75, .22, T), (5.4, 5.6, .16, T), (8.75, 9.0, .28, T), (9.35, 9.5, .16, T), (13.3, 13.5, .14, T), (13.7, 14.05, .5, T), (14.75, 14.95, .12, T)])
    if not far:
        [e.box(u - .12, u + .12, 5.6, 8.4, 0, .08, T, bottom=False) for u in [.84 + 1.78 * k for k in range(5)]]; e.box(.7, L - .7, 8.35, 8.55, 0, .14, T); [e.column(u, 9.5, 11.35, .13, .1, T, 6) for u in [.84 + 1.78 * k for k in range(5)]]
        for u in us: h = Hole(u, 9.75, 1.42, 2.35, 1); q, r = h.ring(8), h.ring(8, .2); I = [i for i, (x, y) in enumerate(q) if y > 11.2]; e.band([q[i] for i in I], [r[i] for i in I], .1, T)
        [e.disc(u, 12.6, .2, 0, .08, T, 8) for u in [2.62 + 1.78 * k for k in range(3)]]; e.dentils(.3, L - .3, 13.5, 13.7, 0, .22, .3, .5, T); e.text('LOLLIN', L / 2, 12.95, .28, 0, .04, T, 'Georgia', 'normal', simp=0.05); e.text('238', L / 2, 2.55, .16, .1, .12, 's5txt', 'Arial', 'bold', simp=0.05)
    e.face(.7, L - .7, -.6, 4.3, .03, 's8gs'); one(e, .8, L - .8, 3.6, 4.2, .05, 's8amb', 5, 1, {**GN, 'glass': (.34, .20, .09), 'lit': .9, 'blinds': 0.}); one(e, .85, 3.1, .75, 3.4, .05, 's8gs', 2, 1, GN); one(e, 3.3, 5.5, .05, 3.4, .05, 's8gs', 2, 2, GN); one(e, 5.7, L - .85, .75, 3.4, .05, 's8gs', 2, 1, GN)
    # ---- David Keith Building
    e = E(b, 31.8, 71.8, XF); L = e.L; T = 's8dk'; e.face(0, L, -.8, 16.4, 0, T); g = 4.; n_ = 10
    for y, H in ((5.95, 2.65), (10.35, 2.35)): e.face(0, L, y - .2, y + H + .2, .02, T, Pat(g, H + .4, .5, g - .5, .2, H + .2, .2, 0, 2, 2, **SW), n_, 1)
    trims(e, [(4.5, 4.75, .25, T), (5.4, 5.65, .15, T), (9.3, 9.6, .22, T), (13.3, 13.5, .18, T), (15.2, 15.45, .3, T), (15.45, 15.8, .5, T)])
    if not far:
        [e.box(max(0, g * k - .32), min(L, g * k + .32), 5.65, 13.3, 0, .16, T, bottom=False) for k in range(n_ + 1)]; [e.box(g * (k + .5) - .16, g * (k + .5) + .16, y, y + H, 0, .1, T, bottom=False) for k in range(n_) for y, H in ((5.95, 2.65), (10.35, 2.35))]; e.dentils(.3, L - .3, 14.95, 15.2, 0, .24, .5, .5, T)
    for uc in (L - 3.2, L / 2):        # low arched heads with a fan of leaves
        k = 3 if far else 8; rv = 3.2 if uc > L - 4 else 2.9; A = [(uc + 2.7 * math.cos(math.pi * i / k), 14.0 + rv * math.sin(math.pi * i / k)) for i in range(k + 1)]; I = [(uc + (u - uc) * .84, 14.0 + (y - 14.0) * .84) for u, y in A]; e.poly([(uc - 2.7, 13.9), (uc + 2.7, 13.9)] + A, .1, T); e.edge(A, -.35, .1, T, closed=False)
        if not far: e.band(I, A, .28, T); e.edge(I, .1, .28, T, True, closed=False); [e.quad([(uc - .06 + .15 * math.cos(a), 14.25, .13), (uc + .06 + .15 * math.cos(a), 14.25, .13), (uc + 1.15 * math.cos(a) + .16, 14.25 + 1.0 * math.sin(a), .2), (uc + 1.15 * math.cos(a) - .16, 14.25 + 1.0 * math.sin(a), .2)], e.N(0, .2, 1), T) for a in [math.pi * (i + 1) / 8 for i in range(7)]]
    e.face(.4, L - .4, -.8, 4.35, .05, 's8gs'); e.box(.4, L - .4, -.8, .75, .05, .14, 's8gra', always=True, bottom=False); e.box(.3, L - .3, 4.2, 4.45, 0, .4, 's8gs', always=True)
    m = 8 if far else 12; q = (L - .8) / m; e.face(.4, L - .4, 3.35, 4.2, .08, 's8gs', Pat(q, .85, .06, q - .06, .06, .79, .06, 0, 8, 2, **{**GN, 'glass': (.13, .24, .25)}), m, 1); e.face(.4, L - .4, .75, 3.3, .08, 's8gs', Pat(q, 2.55, .07, q - .07, .03, 2.5, .1, 0, 2, 1, **GN), m, 1)
    if far: e.face(29.5, 33.5, 3.3, 4.2, .42, 's8letr')
    else: e.text('KEYS ON MAIN', 31.6, 3.45, .72, .42, .5, 's8letr', 'Rockwell Extra Bold', 'bold', simp=0.04); [e.box(u - .45, u + .45, -.8, 4.35, .05, .2, T, bottom=False) for u in (L - 8.6, 13.4)]
    # on the footway: the white louvred vent and the green kiosk
    b.box(-1795.4, -.3, 20.6, 1.5, 1.2, 4.4, 's7wht', 's5grey'); kiosk(b, -1795.2, 14.6, .1, 's8teal', 's8teal', 's8teal')
    if not far: [b.box(-1795.4, y, 20.6, 1.54, .05, 4.1, 's5grey') for y in (.15, .3, .45, .6)]

# ================================================================ 252 to 272 South
bk('s8st', '#7c6a52', '#6d5c48', .5); mat('s8yel', hx('#d9972e', .6), .7, 'none', 2.); pl('s8bgr', '#5d6a78', .5); pl('s8pli', '#a9707a', .5); pl('s8pb', '#4a4440', .5); mat('s8tur', hx('#4fa899', .5), .6, 'none', 2.); bk('s8mk', '#7e5d49', '#6e4f3f', .5); mat('s8grs', hx('#3f8a3f', .5), .6, 'none', 2.); mat('s8til', hx('#9a5c34', .45), .5, 'plaster', 1.6, course=.12, block=.24, joint=.008, js=.3, grime=.3); mat('s8rol', hx('#8c8f94', .5), .6, 'metal', 2., course=.1, block=60., joint=.02, js=.05); pl('s8gst', '#7e7f82', .5)
TQ = {**SH, 'frame': (.06, .24, .20)}; WF = {**SH, 'frame': (.50, .50, .48)}
def main252(b):
    far = b.lod; XF = -1799.7; row(b, 1, XF, [(71.8, 82.4, [(0, .4, 14.1), (.4, 14, 13.7), (14, 28.6, 13.0), (28.6, 31.5, 5.8), (31.5, 42., 4.5)], 's8st'), (82.4, 90.2, [(0, .4, 12.1), (.4, 17, 11.7), (17, 27, 11.2), (27, 49., 10.3)], 's8cre'), (90.2, 96.1, [(0, .4, 11.9), (.4, 17, 11.5), (17, 27, 11.2), (27, 40.2, 10.3)], 's8mk'), (96.1, 104.1, [(0, .4, 9.2), (.4, 22, 8.4), (22, 34, 9.6), (34, 41, 8.8), (41, 47, 5.2)], 's8drk'), (104.1, 108.4, [(0, .4, 13.6), (.4, 15, 13.0), (15, 24, 11.8), (24, 33.3, 9.3)], 's8gst')])
    # 252: two very large round headed windows over the painted fascia
    e = E(b, 71.8, 82.4, XF); L = e.L; B = 's8st'; e.face(0, L, -.6, 14.1, 0, B)
    for u in (2.75, L - 2.75):
        aw(e, u, 6.0, 4.1, 6.3, .02, B, 1, 4, 5, 's8bhs', .32, ST, .3)
        if not far: e.box(u - 2.05, u + 2.05, 8.1, 8.75, .02, .12, B); [e.box(u + k - .09, u + k + .09, 6., 10.6, .02, .16, B, bottom=False) for k in (-.7, .7)]
    trims(e, [(5.2, 5.5, .25, 's8bhs'), (13.4, 13.7, .3, 's8bhs'), (13.7, 14.15, .5, 's8bhs'), (4.35, 5.2, .1, 's8bgr'), (3.35, 4.35, .22, 's8yel')])
    if not far:
        r = random.Random(8)
        for k in range(13): u = .7 + .74 * k + r.uniform(-.12, .12); h = r.uniform(.25, .42); t = r.uniform(-.25, .25); e.quad([(u - .1, 3.85 - h, .23), (u + .02, 3.85 - h, .23), (u + .1 + t, 3.85 + h, .23), (u - .02 + t, 3.85 + h, .23)], e.N(), 's7blk'); e.quad([(u - .3, 3.8 + t, .232), (u - .28, 3.68 + t, .232), (u + .3, 3.9 - t, .232), (u + .28, 4.0 - t, .232)], e.N(), 's7blk')
    e.face(0, L, -.6, .7, .02, 's8til'); [one(e, a, c, .7 if c - a > 1.4 else .05, 3.3, .04, 's7blk', 2 if c - a > 1.4 else 1, 1, NO) for a, c in ((.3, 4.0), (4.4, 5.5), (6.0, L - .3))]
    # 264 and 268: the cream moulded front, Pleiku below
    e = E(b, 82.4, 90.2, XF); L = e.L; C = 's8cre'; e.face(0, L, -.6, 12.1, 0, C); us = [L / 2 - 2.7 + 1.8 * k for k in range(4)]; wins(e, us, 7.6, 1.2, 2.6, C, DK, 1, 2, C)
    trims(e, [(4.55, 4.75, .2, C), (7.0, 7.25, .22, C), (10.9, 11.2, .25, C), (11.5, 12.1, .6, 's8km')])
    if not far:
        [e.prism(u, .3, [(0, 10.2), (.18, 10.3), (.42, 11.2), (.42, 11.5), (0, 11.5)], C) for u in [L / 2 - 3.6 + 1.8 * k for k in range(5)]]; [e.prism(u, .34, [(0, 5.9), (.3, 6.3), (.3, 6.95), (0, 6.95)], C) for u in (.4, L / 2, L - .4)]
        for a, c in ((.8, L / 2 - .4), (L / 2 + .4, L - .8)):
            for u0, u1, y0, y1 in ((a, c, 5.05, 5.11), (a, c, 6.55, 6.61), (a, a + .06, 5.05, 6.6), (c - .06, c, 5.05, 6.6)): e.face(u0, u1, y0, y1, .015, 's8pli')
    e.face(L / 2 + .3, L - .2, 0, 3.3, .04, 's8rol'); e.box(L / 2 + .2, L, 3.35, 4.45, 0, .12, 's7wht', always=True); e.box(.1, L / 2 + .1, 3.3, 4.45, 0, .16, 's8pb', always=True); one(e, .4, L / 2 - .1, .1, 3.2, .04, 's8tur', 4, 3, TQ)
    if far: e.face(.9, 3.2, 3.6, 4.1, .18, 's5txt')
    else: e.text('Pleiku', 2.0, 3.62, .62, .16, .19, 's5txt', 'Segoe Script', 'bold')
    # the market: brown brick, two round headed windows, boards one over the other
    e = E(b, 90.2, 96.1, XF); L = e.L; B = 's8mk'; e.face(0, L, -.6, 11.9, 0, B)
    for u in (1.6, L - 1.6): aw(e, u, 6.6, 2.4, 3.3, .02, B, 1, 2, 2, 's7wht', .16, WF)
    trims(e, [(11.4, 11.95, .25, 's8bhs')]); [e.box(a, c, y0, y1, 0, o, m, always=True) for a, c, y0, y1, o, m in ((.3, L - .3, 5.15, 5.95, .22, 's8yel'), (.3, L - .3, 4.3, 5.1, .2, 's8red'), (.3, L - .3, 3.55, 4.25, .18, 's8grs'))]
    if far: e.face(1., 4.8, 4.45, 4.95, .24, 's5txt')
    else:
        e.text('SHAWARMA SHACK', L / 2, 5.36, .42, .22, .24, 's7blk', 'Arial', 'bold', simp=0.05); e.text('MARKET', L / 2, 4.42, .56, .2, .22, 's5txt', 'Arial', 'bold'); e.text('Vape', 1.5, 3.65, .46, .18, .2, 's5txt', 'Arial', 'bold'); D = [(u, 2.95) for u in (2.45, 2.75, 3.05, 3.35)] + [(u, y) for u in (2.15, 3.65) for y in (.5, .85, 1.2, 1.55, 1.9, 2.25, 2.6, 2.95)]; [e.face(u - .05, u + .05, y - .05, y + .05, .07, 'bulbs') for u, y in D]
    one(e, .3, 2.0, .6, 3.3, .04, 's7blk', 2, 1, SH); one(e, 2.3, 3.5, .03, 2.8, .04, 's7blk', 1, 1, SH); one(e, 3.8, L - .3, .6, 3.3, .04, 's7blk', 2, 1, SH)
    # 270: the black front
    e = E(b, 96.1, 104.1, XF); L = e.L; e.face(0, L, -.6, 9.2, 0, 's7blk'); one(e, .7, L - .7, 5.2, 8.0, .03, 's8drk', 3, 1, DK); one(e, .5, 3.4, .1, 3.0, .03, 's7blk', 3, 1, SH); one(e, 3.8, 4.9, .03, 3.0, .03, 's7blk', 1, 1, SH); one(e, 5.2, L - .4, .6, 3.0, .03, 's7blk', 2, 1, SH); trims(e, [(3.35, 4.5, .15, 's8drk'), (9.0, 9.22, .12, 's8drk')])
    if far: e.face(4., 7.6, 3.65, 4.15, .17, 's8letr')
    else: e.text('SILVERSIDE', 5.6, 3.66, .5, .16, .22, 's8letr', 'Arial', 'bold'); e.text('270', 1.4, 3.75, .32, .16, .18, 's5txt', 'Arial', 'bold', simp=0.05); fence(e, .2, L - .2, 2.)
    # the narrow grey stone front beside the Clift Building
    e = E(b, 104.1, 108.4, XF); L = e.L; e.face(0, L, -.6, 13.6, 0, 's8gst'); clawn(e, .3, L - .3, 2.9, 3.7, 1.3, 's7blk'); one(e, .7, L - .7, .05, 2.8, .03, 's7blk', 2, 1, SH); trims(e, [(4.3, 4.55, .15, 's8gst'), (13.2, 13.62, .2, 's8gst')])

# ================================================================ The Melting Pot, the bank's drive-in and the kiosk of Market Street
bk('s8mp', '#5a4d45', '#4c413b', .5); pl('s8mag', '#b03a7c', .5); pl('s8pur', '#6b4a8c', .5); pl('s8pbl', '#9fc2d6', .5)
def meltingpot(b):
    far = b.lod; X0, X1, Z0, Z1 = -1826.2, -1798.3, 243.6, 264.2; B = 's8mp'; XR = -1848.7; b.top(rect(X0, Z0, X1 - .4, Z1), 10.5, 'roofwhite'); b.top(rect(XR, Z0, X0, Z1), 5.6, 'roofwhite'); b.top(rect(X1 - .4, Z0, X1, Z1), 11.0, B)
    e, n, s, w = E(b, Z0, Z1, X1), N(b, X0, X1, Z0), S(b, X0, X1, Z1), Wd(b, Z0, Z1, X0); e.face(0, e.L, -.6, 11., 0, B); n.face(0, n.L, -.8, 10.9, 0, B); s.face(0, s.L, -.8, 10.9, 0, B); w.face(0, w.L, 5.6, 10.9, 0, B); Wd(b, Z0, Z1, X1 - .4).face(0, w.L, 10.5, 11., 0, B)
    for q in (N(b, XR, X0, Z0), S(b, XR, X0, Z1), Wd(b, Z0, Z1, XR)): q.face(0, q.L, -.8, 5.8, 0, B)
    L = e.L; [wins(e, [u], 5.9, 2.2, 2.3, B, DK, 2, 1, 's8gst') for u in (3.6, 8.2, 12.8, 17.4)]; [one(e, a, c, .7, 3.4, .03, B, 3, 1, SH) for a, c in ((1.4, 5.6), (7.4, 11.4), (15.2, 19.2))]; one(e, 12.6, 14.2, .03, 2.9, .03, B, 2, 1, SH); trims(e, [(4.3, 4.55, .12, B), (10.8, 11.05, .12, B)]); trims(n, [(10.7, 10.95, .12, B)])
    n.box(.6, 4.2, 4.6, 8.8, 0, .9, 's7blk', always=True); q = N(b, X1 - 4.2, X1 - .6, Z0 - .9); one(q, .1, 3.5, 4.8, 8.6, .02, 's7blk', 3, 3, DK); [wins(n, [u], 5.9, 2.2, 2.3, B, DK, 2, 1, 's8gst') for u in (8., 13., 18.)]
    if far: e.face(1.2, 7.2, 9.0, 9.8, .03, 's5txt')
    else:
        e.text('The Melting Pot', 5.0, 8.95, .95, .06, .14, 's7lmp', 'Georgia', 'bold')
        # outside stair to the upper floor
        n.box(20.5, 23., 4.7, 4.85, 0, 1.3, 's7blk', always=True); bars(n, [(20.5, 1.25), (23., 1.25), (23., .05)], 4.85, 1.0, 's7blk', .28, .014); [b.bar(n.p(12.6, -.1, o), n.p(20.5, 4.75, o), .06, 's7blk') for o in (.15, 1.2)]; [n.box(12.9 + .75 * k, 13.45 + .75 * k, .3 + .46 * k, .36 + .46 * k, .15, 1.2, 's7blk', always=True) for k in range(10)]; units(b, [(-1812., 254., 2., 1.8, 1.2), (-1820., 257., 1.8, 1.8, 1.)], 10.5)
    # drive-in: the guard hut, the tube gate and the low sign of the bank
    y = .4; b.box(-1806.5, y - .8, 233.2, 1.9, 3.3, 2.4, 's7wht'); one(E(b, 232., 234.4, -1805.55), .3, 2.1, y + .9, y + 2.1, .02, 's7wht', 2, 1, NO); b.box(-1806.5, y + 2.5, 233.2, 2.4, .18, 2.9, 's5grey', bottom=True)
    if not far:
        [b.bar((-1802., h, 236.), (-1802., h, 241.4), .035, 's8pst') for h in (.55, 1.25)]; [b.bar((-1802., -.3, z), (-1802., 1.28, z), .035, 's8pst') for z in (236., 238.7, 241.4)]; q = E(b, 225., 227.6, -1801.); q.box(0, 2.6, .55, 1.45, -.12, 0, 's7wht'); q.text('ZIONS BANK', 1.3, 1.05, .24, 0, .02, 's8blu', 'Arial', 'bold', simp=0.06); q.text('DRIVE-IN', 1.3, .7, .2, 0, .02, 's8blu', 'Arial', 'bold', simp=0.06); [q.box(u - .05, u + .05, -.4, .55, -.1, 0, 's5grey') for u in (.3, 2.3)]
    kiosk(b, -1796.9, 282.8, -.4, 's8mag', 's8pur', 's8pbl')

# ================================================================ 151 to 169 South, facing west: Tracy Loan and Trust, Eva's Bakery, First National Bank, Salt Lake Herald
bk('s8ob', '#b09470', '#9a8060', .5, grime=.4); mat('s8tr', hx('#a5a39c', .5), .8, 'plaster', 2.4, course=.7, block=1.6, joint=.012, js=.12, grime=.35); mat('s8trc', hx('#b0aca4', .5), .6, 'stone', 1.6, grime=.25); mat('s8brz', hx('#3a3026', .5), .45, 'metal', 2., grime=.3); pl('s8evb', '#2f86b5', .5); mat('s8evy', hx('#e0a02e', .6), .8, 'plaster', 2.); pl('s8evt', '#c2a98a', .52); mat('s8fn', hx('#d2cfc6', .52), .7, 'plaster', 2.4, grime=.3); mat('s8fj', hx('#c9c6bc', .52), .75, 'plaster', 2.4, course=.5, block=8., joint=.05, js=.06, grime=.35); pl('s8dgd', '#234a3c', .45); mat('s8stl', hx('#1fb5a5', .55), .5, 'none', 2.)
CL = {**SH, 'frame': (.50, .50, .48)}; SV = {**SH, 'frame': (.36, .37, .38)}; BP = {**SH, 'frame': (.05, .19, .33)}
def herald(w, u0, u1, T):
    """One half of the Herald building: two windows a floor, a heavy bracketed cornice with a curved carved head."""
    c = (u0 + u1) / 2
    for y in (6.0, 9.75, 13.5, 17.1): wins(w, [c - 1.35, c + 1.35], y, 1.5, 2.2, T, ST, 1, 2, T, T)
    if not w.s.lod: [w.box(c + k - .16, c + k + .16, y + 2.1, y + 2.6, 0, .13, T) for y in (6.0, 9.75, 13.5) for k in (-1.35, 1.35)]; w.dentils(u0 + .1, u1 - .1, 20.0, 20.45, 0, .7, .55, .45, T); w.dentils(u0 + .1, u1 - .1, 19.75, 19.95, 0, .2, .3, .5, T)
    [w.box(u0 + (-.02 if o < .5 else -.3), u1 + (.02 if o < .5 else .3), y0, y1, -.3, o, T, always=True) for y0, y1, o in ((19.3, 19.6, .2), (20.45, 20.85, .85), (20.85, 21.1, 1.0))]
    k = 3 if w.s.lod else 8; A = [(c + 2.1 * math.cos(math.pi * i / k), 21.1 + 1.25 * math.sin(math.pi * i / k)) for i in range(k + 1)]; w.poly([(c - 2.1, 21.05), (c + 2.1, 21.05)] + A, .45, T); w.edge(A, -.3, .45, T, closed=False)
    if not w.s.lod: w.band([(c + (u - c) * .8, 21.1 + (y - 21.1) * .74) for u, y in A], A, .58, T); w.disc(c, 21.45, .32, .45, .6, T, 8); [w.disc(c + s, 21.35, .2, .45, .56, T, 6) for s in (-.8, .8)]
def main151(b):
    far = b.lod; XF = -1758.8; T = 's8fn'
    row(b, -1, XF, [(-190.8, -184.3, [(0, .4, 11.2), (.4, 33, 10.8), (33, 37.5, 8.8), (37.5, 41.3, 5.9)], 's8ob'), (-184.3, -174.1, [(0, .6, 10.0), (.6, 9, 10.0), (9, 34, 11.8), (34, 38, 10.9), (38, 44, 9.1)], 's8ob'), (-174.1, -167.5, [(0, .4, 7.0), (.4, 20, 5.8), (20, 46.4, 7.4)], 's8evt'), (-167.5, -159.5, [(0, .4, 13.3), (.4, 30, 12.7), (30, 42.4, 12.2)], 's8ob'), (-159.5, -149.3, [(0, .5, 17.9), (.5, 31.8, 16.9)], 's8ob'),
        (-149.3, -143.2, [(0, .4, 21.), (.4, 20, 20.9), (20, 37.6, 20.3)], T), (-143.2, -140.3, [(0, 8, 5.8), (8, 20, 20.9), (20, 37.6, 20.3)], T), (-140.3, -134.2, [(0, .4, 21.), (.4, 20, 20.9), (20, 37.6, 20.3)], T)])
    # the brick house on the Regent passage
    w = Wd(b, -190.8, -184.3, XF); w.face(0, w.L, -.6, 11.2, 0, 's8ob'); one(w, .6, w.L - .6, .4, 3.1, .03, 's7blk', 3, 1, SH); w.box(.2, w.L - .2, 3.5, 3.75, 0, 1.1, 's7blk', always=True); trims(w, [(10.9, 11.25, .15, 's8bhs')])
    if not far: bars(w, [(.25, .05), (.25, 1.05), (w.L - .25, 1.05), (w.L - .25, .05)], 3.75, .9, 's7blk', .3, .014)
    n = N(b, XF, XF + 41.3, -190.8); n.face(n.L - 9., n.L - 5., .4, 3.0, .03, 's7od')
    # ---- Tracy Loan and Trust, 1916: a small temple with two granite columns
    w = Wd(b, -184.3, -174.1, XF); L = w.L; T = 's8tr'; at = 1.55
    for a, c in ((0, 2.2), (L - 2.2, L)): w.face(a, c, -.6, 8.3, 0, T)
    w.face(0, L, 8.3, 10.0, 0, T); q = Wd(b, -184.3, -174.1, XF + at); q.face(2.2, L - 2.2, -.6, 8.3, 0, 's8brz'); flat(w, 2.2, L - 2.2, 8.3, -at, 0, T, True, .5); flat(w, 2.2, L - 2.2, .15, -at, 0, 's8trc'); cheek(w, 2.2, -.6, 8.3, -at, 0, 1, T); cheek(w, L - 2.2, -.6, 8.3, -at, 0, -1, T)
    one(q, 2.4, 3.9, .9, 8.0, .02, 's8brz', 2, 5, NO); one(q, L - 3.9, L - 2.4, .9, 8.0, .02, 's8brz', 2, 5, NO); one(q, 4.1, L - 4.1, 4.3, 8.0, .02, 's8brz', 3, 3, NO); one(q, 4.35, L - 4.35, .15, 2.9, .04, 's8brz', 2, 3, NO)
    for u in (3.25, L - 3.25): w.box(u - .7, u + .7, -.6, 1.35, -1.35, .05, 's8trc', always=True); w.column(u, 1.35, 7.75, .52, -.65, 's8trc', 6 if far else 14, .45); w.box(u - .6, u + .6, 7.75, 8.3, -1.25, .0, T, always=True)
    trims(w, [(8.3, 8.5, .12, T), (9.3, 9.45, .2, T), (9.45, 9.8, .55, T)])
    if not far:
        q.box(4.0, L - 4.0, 3.0, 3.25, 0, .3, 's8gold'); q.gable(4.0, L - 4.0, 3.25, .75, .25, 's8gold'); q.box(4.05, 4.3, .15, 3.0, 0, .22, 's8brz'); q.box(L - 4.3, L - 4.05, .15, 3.0, 0, .22, 's8brz'); w.box(0, L, 10.75, 10.95, -.35, .08, T, always=True); [w.box(u - .07, u + .07, 10., 10.75, -.2, 0, T, bottom=False) for u in [.75 + .42 * k for k in range(int((L - 1.5) / .42) + 1)]]; w.box(.0, .6, 9.8, 10.95, -.35, .05, T); w.box(L - .6, L, 9.8, 10.95, -.35, .05, T); w.box(.5, 1.7, 1.3, 3.1, 0, .1, 's8och'); w.box(.6, 1.6, 1.4, 3.0, .1, .12, 's8brz')
    else: w.face(0, L, 10., 10.9, 0, T)
    # ---- Eva's Bakery
    w = Wd(b, -174.1, -167.5, XF); L = w.L; w.face(0, L, 4.2, 7.0, 0, 's8evt'); w.face(0, L, -.6, 4.2, 0, 's7wht'); w.box(0, 4.75, -.6, 3.95, 0, .12, 's8evb', always=True, bottom=False); q = Wd(b, -174.1, -167.5, XF - .12); one(q, .25, 1.7, .75, 3.0, .02, 's8evb', 2, 3, BP); one(q, 1.85, 2.85, .05, 3.0, .02, 's8evb', 1, 3, BP); one(q, 3.0, 4.5, .75, 3.0, .02, 's8evb', 2, 3, BP); clawn(w, .1, 4.7, 3.05, 3.85, .95, 's8evy')
    if not far: [w.box(4.85 + .24 * k, 4.95 + .24 * k, -.5, 4.15, 0, .04, 's7wht', bottom=False, always=True) for k in range(8)]
    one(w, 5.0, L - .2, .8, 2.7, .06, 's7wht', 1, 1, SH); trims(w, [(6.8, 7.05, .15, 's8evt'), (4.15, 4.35, .12, 's7wht')])
    at_ = len(b.P); w.box(1.9, 4.2, 4.35, 5.85, .25, 1.35, 's8blu', always=True)
    if not far:
        v = Wd(b, -174.1, -167.5, XF - 1.35); v.text('McKAY', 3.05, 4.85, .52, .01, .05, 's7lmp', 'Segoe Script', 'bold'); [v.face(1.98 + .23 * k, 2.06 + .23 * k, y, y + .08, .015, 'bulbs') for k in range(10) for y in (4.45, 5.68)]
        for z, K in ((-172.2, N), (-169.9, S)): t = K(b, XF - 1.35, XF - .25, z); [t.face(.08 + .2 * i, .16 + .2 * i, 4.55 + .24 * j, 4.63 + .24 * j, .015, 'bulbs') for i in range(5) for j in range(5)]
    b.free.append((at_, len(b.P)))
    # ---- First National Bank, 159 South: white carved stone
    T = 's8fn'; w = Wd(b, -167.5, -159.5, XF); L = w.L; w.face(0, L, -.6, 13.3, 0, T); c3 = [1.4, 4.0, 6.6]
    for y, H in ((5.4, 2.7), (9.0, 2.4)):
        for u in c3: one(w, u - 1.0, u + 1.0, y, y + H, .02, T, 3, 2, SW, .2)
        if not far: [w.box(u - .16, u + .16, y - .2, y + H + .3, 0, .18, T, bottom=False) for u in (.16, 2.7, 5.3, L - .16)]
    trims(w, [(4.4, 4.7, .3, T), (8.3, 8.6, .16, T), (11.7, 11.95, .2, T), (12.1, 12.45, .5, T)]); w.box(2.8, 5.2, 4.7, 4.85, 0, .85, T, always=True)
    if not far:
        bars(w, [(2.85, .05), (2.85, .8), (5.15, .8), (5.15, .05)], 4.85, .8, 's7blk', .16, .012); w.dentils(.2, L - .2, 11.9, 12.1, 0, .3, .32, .5, T)
        A = [(4.0 + s * k, y) for s, k, y in ((-1, 2.4, 13.3), (-1, 2.3, 13.75), (-1, 1.2, 14.0), (-1, .5, 14.5), (1, .5, 14.5), (1, 1.2, 14.0), (1, 2.3, 13.75), (1, 2.4, 13.3))]; w.poly(A, .08, T); w.edge(A, -.35, .08, T, closed=False); [b.lathe(*w.p(u, 0, -.1)[::2], [(.16, 13.3), (.2, 13.6), (.08, 13.8), (.13, 14.0), (.02, 14.3)], T, 6) for u in (.35, L - .35)]
    b.bar((XF + .3, 13.3, -163.5), (XF + .3, 18.6, -163.5), .04, 's5grey'); one(w, .35, 3.4, .25, 4.0, .03, T, 3, 2, SV); one(w, 3.8, 4.8, .05, 2.9, .03, 's8dgd', 1, 1, {**DK, 'frame': (.02, .05, .035)}); one(w, 3.8, 4.8, 3.0, 4.0, .03, T, 1, 1, CL); one(w, 5.2, L - .35, .7, 4.0, .03, T, 2, 2, CL)
    # ---- 165 South
    w = Wd(b, -159.5, -149.3, XF); L = w.L; w.face(0, L, 5.0, 17.9, 0, T); w.face(0, L, -.6, 5.0, 0, 's8fj'); us = [L / 2 - 3. + 3. * k for k in range(3)]
    for y in (6.1, 9.7, 13.2): wins(w, us, y, 1.45, 2.1, T, ST, 1, 2, T, T)
    trims(w, [(4.85, 5.2, .3, T), (16.0, 16.25, .2, T), (16.7, 17.1, .7, T), (17.7, 17.95, .1, T)])
    if not far: w.dentils(.2, L - .2, 16.25, 16.7, 0, .5, .5, .45, T); w.box(L - 2.3, L - 1.3, 3.0, 3.3, .02, .12, 's7blk'); w.text('165', L - 1.8, 3.05, .2, .12, .14, 's5txt', 'Arial', 'bold', simp=0.05); w.box(1.3, 3.6, .35, .45, .5, .95, 's7od'); [w.box(u, u + .1, -.4, .35, .55, .9, 's7blk') for u in (1.5, 3.3)]
    one(w, .9, 5.9, .5, 4.2, .04, 's7blk', 4, 4, SH); aw(w, L - 1.8, .05, 1.2, 2.85, .03, 's8fj', 1, 1, 1, None, st=NO)
    if not far:
        for k, h in ((0, .9), (.5, 1.25), (1.05, .8)): [w.quad([(3.0 + k + s * .30 * h, 1.2 + j * .3 * h, .06), (3.0 + k + s * .24 * h, 1.2 + j * .3 * h, .06), (3.0 + k, 1.55 + j * .3 * h, .06), (3.0 + k, 1.62 + j * .3 * h, .06)], w.N(), 's5txt') for s in (-1, 1) for j in range(3)]
    # ---- Salt Lake Herald, 1905: two halves with a deep cleft
    w = Wd(b, -149.3, -134.2, XF); L = w.L; g0, g1 = 6.1, 9.0; [w.face(a, c, 5.4, 21., 0, T) for a, c in ((0, g0), (g1, L))]; w.face(0, L, -.6, 5.4, 0, 's8fj'); trims(w, [(5.2, 5.6, .35, T)]); w.face(g0, g1, 5.4, 5.8, 0, T); herald(w, 0, g0, T); herald(w, g1, L, T)
    r = Wd(b, -143.2, -140.3, XF + 8.); [wins(r, [1.45], y, 1.3, 2.1, T, ST, 1, 2) for y in (6.0, 9.75, 13.5, 17.1)]
    for q in (S(b, XF, XF + 8., -143.2), N(b, XF, XF + 8., -140.3)): [wins(q, [2.2, 5.6], y, 1.1, 2.1, T, ST, 1, 2) for y in (6.0, 9.75, 13.5, 17.1)]
    aw(w, 7.55, .05, 1.9, 3.9, .03, 's8fj', 1, 2, 2, T, .22, NO); one(w, .7, 5.2, .4, 4.3, .04, 's7blk', 4, 2, SH); one(w, 9.9, L - .7, .4, 4.3, .04, 's7blk', 4, 2, SH); clawn(w, 9.7, L - .5, 3.0, 4.4, 1.2, 's7blk')
    if not far:
        w.box(1.0, 4.9, 3.35, 4.15, .05, .09, 's7wht'); w.text('RESTAURANT', 2.95, 3.55, .42, .09, .11, 's8red', 'Arial', 'bold', simp=0.05); w.box(6.4, 8.7, 4.1, 5.2, 0, .25, T); w.disc(7.55, 4.65, .42, .25, .4, T, 8); w.disc(12., 3.75, .22, .55, .62, 's7wht', 6)
    [b.bar((XF + 1.6, 20.9, z), (XF + 1.6, 27.5, z), .05, 's5grey') for z in (-146.2, -137.2)]
    # the turquoise stele of the Regent passage
    b.box(-1757.6, -.4, -194.6, 1.15, 6.4, .4, 's8stl')
    for q in (S(b, -1758.2, -1757., -194.4), N(b, -1758.2, -1757., -194.8)): q.face(.12, 1.08, 2.3, 5.9, .02, 's7wht'); up(q, 'REGENT', .6, 4.1, .62, 's8gst')

# ================================================================ 315 to 331 South, facing west: the row that burnt in August 2025, and its neighbours
mat('s8eva', hx('#e2a91c', .62), .8, 'plaster', 2., grime=.15); bk('s8lb', '#7a4a3c', '#6b4034', .5, grime=.5); bk('s8wb', '#8a5240', '#7a4636', .5, grime=.4); bk('s8wt', '#a4805c', '#8f6d4e', .5, grime=.4, var=.6); mat('s8wst', hx('#b08a58', .48), .9, 'slate', 1.6, course=.12, block=.55, joint=.01, js=.6, grime=.35); mat('s8osb', hx('#c49a5c', .52), .9, 'plaster', 1.2, course=1.2, block=2.4, joint=.012, js=.3, grime=.4); mat('s8tarp', hx('#23558f', .5), .55, 'plaster', 1.4, grime=.5); pl('s8crb', '#d6cdb8', .52); mat('s8ylr', hx('#cfc48c', .52), .7, 'metal', 2., course=60., block=.2, joint=.03, js=.06, grime=.3); mat('s8bkr', hx('#26282a', .5), .6, 'metal', 2., course=60., block=.2, joint=.03, js=.06, grime=.2); mat('s8tly', hx('#b8924c', .5), .4, 'plaster', 1.6, course=.2, block=.42, joint=.012, js=.4, grime=.3); mat('s8tlo', hx('#a8663a', .5), .4, 'plaster', 1.6, course=.9, block=.3, joint=.012, js=.3, grime=.3); pl('s8agn', '#2f5a42', .45); mat('s8rub', hx('#4a443f', .45), .95, 'stone', 1.8, grime=.8); pl('s8rst', '#5b3e2e', .5); mat('s8org', hx('#c8622c', .55), .75, 'none', 2.); bk('s8whs', '#a4714f', '#8c5a42', .5, var=.7, js=.3); pl('s8pgr', '#b9cdb4', .52); pl('s8ppk', '#d8a0a4', .52)
def main315(b):
    far = b.lod; XF = -1758.8
    row(b, -1, XF, [(203.2, 208.5, [(0, .4, 7.0), (.4, 41, 6.4)], 's7tt'), (208.5, 214., [(0, .4, 6.7), (.4, 30, 6.2)], 's8lb'), (214., 218.7, [(0, .4, 6.7), (.4, 19, 6.2)], 's8lb'), (218.7, 225.6, [(0, .4, 6.8)], 's8lb'), (225.6, 232.2, [(0, .4, 7.6)], 's8lb'), (232.2, 240.2, [(0, .4, 6.2), (.4, 42, 5.5)], 's8lb'), (240.2, 247.6, [(0, .4, 6.2), (.4, 20, 5.2), (20, 47, 4.5)], 's8lb'), (247.6, 254.3, [(0, .4, 6.1), (.4, 20, 5.3), (20, 43, 4.5)], 's8lb')])
    # behind the two standing fronts only rubble
    b.box(-1748.5, -.5, 225.4, 19.6, 1.0, 12.8, 's8rub'); b.box(-1742., .5, 227., 7., .7, 6., 's8rub'); b.box(-1752., .5, 221.5, 5., .5, 4., 's8rub')
    # Cheers To You
    w = Wd(b, 203.2, 208.5, XF); L = w.L; w.face(0, L, 3.4, 7.0, 0, 's8drk'); w.face(0, L, -.6, 3.4, 0, 's8tlo'); w.box(.35, L - .35, 4.1, 5.9, 0, .2, 's7wht', always=True); one(w, .4, 2.7, .9, 3.0, .03, 's7blk', 2, 1, SH); one(w, 3.1, 4.2, .03, 2.8, .03, 's7blk', 1, 1, DK); trims(w, [(3.3, 3.5, .1, 's7blk')])
    if far: w.face(.8, 4.5, 4.6, 5.4, .22, 's8red')
    else: w.text('CHEERS', L / 2, 5.05, .62, .2, .23, 's7blk', 'Arial', 'bold', simp=0.04); w.text('TO YOU', L / 2, 4.3, .58, .2, .23, 's8red', 'Arial', 'bold', simp=0.04)
    # Eva
    w = Wd(b, 208.5, 214., XF); L = w.L; Y = 's8eva'; w.face(0, L, -.6, 6.7, 0, Y); w.box(0, L, 6.45, 7.0, -.1, .2, Y, always=True); [w.box(u - .16, u + .16, -.6, 4.4, 0, .18, Y, always=True, bottom=False) for u in (.16, 1.9, 3.5, L - .16)]; w.box(0, L, 4.35, 5.5, 0, .22, Y, always=True); YF = {**SH, 'frame': (.36, .22, .02)}; one(w, .4, 1.7, .9, 3.3, .03, Y, 1, 2, YF); one(w, 2.15, 3.3, .03, 3.3, .03, Y, 1, 2, YF); one(w, 3.7, L - .35, .9, 3.3, .03, Y, 1, 2, YF); clawn(w, .1, L - .1, 3.3, 4.3, 1.15, 's8drk')
    if far: w.face(1.6, 3.9, 4.6, 5.3, .24, 's7blk')
    else: w.text('Eva', L / 2, 4.55, .85, .22, .26, 's7blk', 'Segoe Script', 'bold')
    # Los Tapatios, closed
    w = Wd(b, 214., 218.7, XF); L = w.L; w.face(0, L, -.6, 6.7, 0, 's8lb'); w.face(.45, L - .45, 3.5, 6.2, .02, 's7blk'); w.face(.45, L - .45, -.5, 3.5, .03, 's8crb'); w.box(.6, L - .6, 3.75, 4.75, .02, .1, 's8org', always=True); w.poly([(1.2, .8), (2.2, .5), (3.3, .9), (3.0, 1.9), (3.4, 2.7), (2.4, 2.2), (1.6, 2.8), (1.7, 1.7)], .045, 's8org'); [w.box(a, c, -.6, 3.5, 0, .14, 's8lb', always=True, bottom=False) for a, c in ((0, .45), (L - .45, L))]
    if not far:
        w.text('NOW OPEN', L / 2, 5.55, .42, .03, .05, 's5txt', 'Arial', 'bold', simp=0.06); w.text('LOS TAPATIOS', L / 2, 4.06, .33, .1, .13, 's7blk', 'Rockwell', 'bold', simp=0.05)
        for u in (.95, L - .95): [w.s.tri([w.p(u - .05 * math.sin(a), 4.95, .035), w.p(u + .05 * math.sin(a), 4.95, .035), w.p(u + .45 * math.cos(a), 4.95 + .5 * math.sin(a), .035)], w.N(), 's7wht') for a in [math.pi * k / 6 for k in range(1, 6)]]
    # London Belle: the front wall alone
    w = Wd(b, 218.7, 225.6, XF); L = w.L; w.face(0, L, 4.7, 6.8, 0, 's8lb'); w.face(0, .55, -.6, 4.7, 0, 's8lb'); w.face(L - .55, L, -.6, 4.7, 0, 's8lb'); w.face(.55, L - .55, -.6, 4.7, -.02, 's8osb'); w.box(.4, L - .4, 4.25, 4.7, 0, .16, 's8rst', always=True); trims(w, [(6.6, 6.85, .1, 's8bhs')])
    if far: w.face(1.4, 5.5, 4.75, 5.2, .1, 's8gold')
    else:
        w.text('LONDON BELLE', L / 2, 4.72, .5, .06, .14, 's8gold', 'Rockwell', 'bold', simp=0.04)
        for u in (1.3, L / 2, L - 1.3): b.bar(w.p(u, 6.1, 0), w.p(u, 6.3, .7), .02, 's7blk'); b.lathe(*w.p(u, 0, .75)[::2], [(.22, 6.0), (.05, 6.25)], 's7wht', 7, flat=True)
    # Whiskey Street: rough stone band, brick above, blue sheet behind a folding grille
    w = Wd(b, 225.6, 232.2, XF); L = w.L; w.face(0, L, 5.6, 7.6, 0, 's8wb'); w.face(0, .75, -.6, 5.6, 0, 's8wt'); w.face(L - .75, L, -.6, 5.6, 0, 's8wt'); w.box(.6, L - .6, 4.15, 5.6, 0, .08, 's8wst', always=True); w.face(.75, L - .75, -.6, 4.2, -.02, 's8tarp'); trims(w, [(5.55, 5.8, .1, 's8wb'), (6.3, 6.5, .1, 's8wb'), (7.4, 7.62, .14, 's8wb')])
    if far: w.face(1.6, 5., 4.8, 5.3, .1, 's8rst')
    else:
        w.text('WHISKEY STREET', L / 2, 4.88, .42, .1, .16, 's8rst', 'Rockwell', 'bold', simp=0.04); w.box(1.9, L - 1.9, 4.3, 4.68, .08, .13, 's8rst'); w.text('cocktails & dining', L / 2, 4.4, .2, .13, .14, 's8cre', 'Georgia', 'normal', simp=0.08)
        r = random.Random(4); [w.quad([(u, 0, 0), (u + .06, 0, 0), (u + .16 + r.uniform(-.1, .1), 4.0, 0), (u + .05, 4.0, 0)], w.N(), 's7ga2') for u in [1.1 + .62 * k for k in range(8)]]
        d = (L - 1.7) / 11
        for i in range(11): a = .85 + d * i; [w.quad([(u0, y0, .06), (u0 + .03, y0, .06), (u1 + .03, y1, .06), (u1, y1, .06)], w.N(), 's7wht') for u0, u1 in ((a, a + d), (a + d, a)) for y0, y1 in ((.1, .75), (.75, 1.4), (1.4, 2.05))]
    # White Horse
    w = Wd(b, 232.2, 240.2, XF); L = w.L; w.face(0, L, -.6, 6.2, 0, 's8whs'); [w.box(u - .35, u + .35, -.6, 5.2, 0, .12, 's8whs', always=True, bottom=False) for u in (.35, L / 2, L - .35)]
    for a, c in ((.75, L / 2 - .4), (L / 2 + .4, L - .75)): one(w, a, c, .03, 2.9, .03, 's7blk', 4, 1, SH); one(w, a, c, 3.05, 4.3, .03, 's7blk', 6, 3, SH)
    trims(w, [(4.6, 5.3, .08, 's7blk'), (6.0, 6.25, .1, 's7blk')])
    if not far: fence(w, .2, L - .2)
    # Utah Book & Magazine
    w = Wd(b, 240.2, 247.6, XF); L = w.L; w.face(0, L, 3.3, 6.2, 0, 's8ylr'); w.face(0, L, -.6, 3.3, 0, 's8tly'); w.box(1.1, L - 1.1, 4.4, 5.5, 0, .12, 's8wh', always=True); clawn(w, .3, L - .3, 3.0, 3.6, .8, 's8agn'); one(w, .7, 2.6, .8, 2.9, .03, 's8tly', 1, 1, WF); one(w, 3.0, 4.2, .03, 2.7, .03, 's7wht', 2, 1, WF); one(w, 4.6, L - .5, .8, 2.9, .03, 's8tly', 2, 1, WF)
    if far: w.face(1.5, 5.9, 4.7, 5.2, .14, 's5grey')
    else:
        w.text('UTAH', L / 2, 5.2, .2, .12, .14, 's8gst', 'Arial', 'bold'); w.text('BOOK & MAGAZINE', L / 2, 4.82, .36, .12, .14, 's8gst', 'Arial', 'bold', simp=0.05); w.text('WE BUY & SELL USED BOOKS & MAGS', L / 2, 4.54, .17, .12, .14, 's8gst', 'Arial', 'bold', simp=0.08); w.text('327', 3.6, 2.45, .18, .05, .06, 's7blk', 'Arial', 'bold', simp=0.05); w.text('OPEN', 1.65, 2.35, .26, .05, .07, 's8letr', 'Arial', 'normal'); [w.face(4.8 + .1 * k, 6.4 - .1 * k, 2.55 - .3 * k, 2.75 - .3 * k, .05, 's8eva') for k in range(3)]
    # Bodega
    w = Wd(b, 247.6, 254.3, XF); L = w.L; w.face(0, L, 3.4, 6.1, 0, 's8bkr'); w.face(0, L, -.6, 3.4, 0, 's7wht'); one(w, .7, 3.0, .5, 3.2, .03, 's7blk', 1, 1, SH); one(w, 3.1, 4.1, .03, 3.2, .03, 's7blk', 1, 1, SH); one(w, 4.2, L - .9, .5, 3.2, .03, 's7blk', 1, 1, SH)
    if far: w.face(1.4, 5.3, 4.3, 5.2, .03, 's7wht')
    else:
        w.text('BODEGA', L / 2, 4.3, .95, .02, .1, 's7wht', 'Arial Black', 'bold'); fence(w, .2, L - .2); [w.face(a, c, 2.5, 3.1, .045, 's8pgr') for a, c in ((.75, 2.95), (4.25, L - .95))]
        for k in range(8): w.poly([(L - .85, .1 + .4 * k), (L - .05, .1 + .4 * k), (L - .05 - .4 * (k % 2), .5 + .4 * k), (L - .85 + .4 * (1 - k % 2), .5 + .4 * k)], .02, ('s8ppk', 's8eva', 's8pbl')[k % 3])

# ================================================================ Felt Building, 341 South
mat('s8ft', hx('#d6d2c8', .52), .45, 'plaster', 2.4, course=.42, block=.9, joint=.01, js=.12, grime=.3); pl('s8fs', '#a89a8e', .5); mat('s8fto', hx('#cbc6ba', .5), .55, 'stone', .8, grime=.5)
def felt(b):
    far = b.lod; X0, X1, Z0, Z1 = -1758.8, -1715.6, 254.3, 274.8; T, P_ = 's8ft', 's8fs'; b.top(rect(X0 + .5, Z0, X1, Z1), 20.5, 'roofwhite'); b.top(rect(X0, Z0, X0 + .5, Z1), 22.7, T); w = Wd(b, Z0, Z1, X0); L = w.L; w.face(0, L, -.6, 22.7, 0, T); E(b, Z0, Z1, X0 + .5).face(0, L, 20.5, 22.7, 0, P_); E(b, Z0, Z1, X1).face(0, L, -.6, 20.9, 0, P_)
    n = N(b, X0, X1, Z0); Ln = n.L; n.face(0, Ln, -.6, 20.9, 0, P_); n.face(Ln - 7.5, Ln, 20.9, 22.7, 0, P_); n.face(Ln - .7, Ln, -.6, 22.7, .02, T); S(b, X0, X0 + 7.5, Z0 + .3).face(0, 7.5, 20.5, 22.7, 0, P_); E(b, Z0, Z0 + .3, X0 + 7.5).face(0, .3, 20.5, 22.7, 0, P_); b.top(rect(X0, Z0, X0 + 7.5, Z0 + .3), 22.7, P_)
    for y in (6.9, 10.5, 14.1, 17.6): wins(n, [Ln - 5.9, Ln - 2.7], y, 1.2, 1.7, P_, ST, 1, 2, P_); n.face(1.5, Ln - 9.7, y - .1, y + 1.7, .02, P_, Pat(4., 1.8, .45, 3.55, .1, 1.7, .12, 0, 3, 2, **ST), None, 1)
    k = 6; e = .55; p = (L - 2 * e) / k                                                      # six bays, a pair of windows in each, round heads over the top floor
    for y in (5.9, 9.4, 12.9, 16.4): w.face(e, L - e, y - .1, y + 2.4, .02, T, Pat(p, 2.5, .42, p - .42, .1, 2.35, .25, 0, 2, 2, **{**ST, 'frame': (.045, .05, .055)}), k, 1)
    trims(w, [(5.0, 5.45, .25, T), (20.6, 20.9, .12, T), (21.6, 21.95, .35, T), (21.95, 22.35, .75, T), (22.35, 22.75, .5, T)])
    for i in range(k):
        c = e + p * (i + .5); r = p / 2 - .3; m = 4 if far else 10; A = [math.pi * q / m for q in range(m + 1)]; I, O = ([(c + (r + g) * math.cos(a), 18.85 + .82 * (r + g) * math.sin(a)) for a in A] for g in (0, .28)); w.band(I, O, .16, T)
        if not far: w.edge(I, .02, .16, T, True, closed=False); w.disc(c, 19.45, .42, .02, .14, 's8fto', 10); [w.disc(c + s * .85, 19.15, .2, .02, .1, 's8fto', 6) for s in (-1, 1)]; [w.box(c - p / 2 + .5, c + p / 2 - .5, y, y + .75, .02, .1, T, bottom=False) for y in (8.45, 11.95, 15.45)]
    if not far:
        [w.box(max(0, e + p * i - .24), min(L, e + p * i + .24), 5.45, 18.85, 0, .18, T, bottom=False) for i in range(k + 1)]; w.dentils(.2, L - .2, 21.3, 21.6, 0, .3, .5, .5, T); w.face(.3, L - .3, 20.95, 21.55, .02, 's8fto')
    q = (L - .8) / 5
    for i in range(5): a = .4 + q * i; one(w, a + .4, a + q - .4, .75 if i not in (1, 3) else .05, 4.0, .03, 's7blk', 3 if i not in (1, 3) else 4, 2, SH)
    w.box(.3, L - .3, 4.1, 4.95, 0, .12, 's7wht', always=True); w.face(0, L, -.6, .6, .02, 's8gra')
    if far: return
    w.text('FELT', L / 2 - 3.6, 4.25, .5, .12, .18, 's8gst', 'Arial', 'bold'); w.text('FELT', L - 2.4, 2.4, .34, .05, .06, 's5txt', 'Arial', 'bold'); w.text('BAR & EATERY', L - 2.4, 2.1, .16, .05, .06, 's5txt', 'Arial', 'bold', simp=0.07)
    for i in range(6):
        u = .4 + q * i; w.box(max(0, u - .32), min(L, u + .32), .6, 4.1, 0, .16, T, bottom=False)
        if 0 < i < 5: w.boss(u, 3.2, .2, .3, .16, .26, 's8fto', 6); b.lathe(*w.p(u, 0, .42)[::2], [(.05, 2.2), (.15, 2.3), (.16, 2.7), (.03, 2.85)], 's7lmp', 6)
    fence(w, 9.4, L - .4, 2.4, .3); [w.box(u - .22, u + .22, .3, .42, 1.1, 1.55, 's8eva') for u in (10.6, 12.4, 14.8, 16.6)]; [w.box(u - .22, u + .22, .42, .85, 1.1, 1.16, 's8eva') for u in (10.6, 12.4, 14.8, 16.6)]; units(b, [(-1746., 264., 2.6, 2.2, 1.8), (-1732., 268., 2.2, 2.2, 1.4)], 20.5)

# ================================================================ New Grand Hotel, corner of 400 South, 1910
bk('s8ng', '#a4513a', '#944834', .5, js=.09); bk('s8ngt', '#a88a62', '#967a56', .5, var=.5, grime=.4); pl('s8ngc', '#ddd6c4', .55); bk('s8ngd', '#4a3a34', '#3e302c', .5); mat('s8adg', hx('#6f7f3a', .48), .85, 'plaster', 2., grime=.4); mat('s8adr', hx('#a03a28', .5), .85, 'plaster', 2., grime=.4); mat('s8ady', hx('#dba63a', .52), .85, 'plaster', 2., grime=.4); pl('s8ngk', '#b98a72', .5); mat('s8ngo', hx('#cf4a2a', .55), .7, 'none', 2.); mat('s8ngv', hx('#6e5f78', .42), .5, 'none', 2.)
def newgrand400(b, q, R, FL, B, C):
    """The 400 South front, measured from a film that looks straight at it: six unequal parts, the shops, and a drive through the house at the east end."""
    far = b.lod; L = q.L; D = 's8ngd'; G0 = -.36; K, VG = 's7blk', {**ST, 'frame': (.052, .044, .058), 'glass': (.30, .25, .36), 'mirror': .08, 'lit': .5, 'blinds': 0.}
    q.face(0, L, 5.2, R, 0, B); q.face(0, 47.2, -.8, 5.2, 0, D); q.face(47.2, 51., 4.4, 5.2, 0, D); q.face(51., L, -.8, 5.2, 0, D)
    trims(q, [(4.62, 5.2, .1, D), (5.2, 5.42, .28, D), (20.35, 20.6, .2, C)])
    # windows: threes in the parts with white relief, pairs and single ones between them
    T3 = ((2.5, 3.5), (20.4, 3.3), (24.0, 3.3), (43.7, 4.1), (49.2, 3.7)); P2 = ((7., 2.1), (15.9, 2.2), (28.5, 2.2), (38.5, 2.5)); O1 = ((9.35, .95), (11.35, 1.7), (13.4, .95), (31.15, .95), (33.5, 1.75), (35.85, .95))
    if far: [q.face(0, L, y - .1, y + 2.4, .02, B, Pat(L / 14, 2.5, L / 28 - 1.25, L / 28 + 1.25, .1, 2.4, .1, 0, 2, 2, **SW), 14, 1) for y in FL]
    else: [one(q, u - W / 2, u + W / 2, y, y + 2.2, .02, C, n, 2, SW, .12) for y in FL for Q, n in ((T3, 3), (P2, 2), (O1, 1)) for u, W in Q]
    one(q, .5, 4.45, .82, 3.3, .03, K, 2, 1, SH); one(q, 5.1, 9.5, .05, 3.3, .03, K, 3, 1, SH); one(q, 14.5, 17.9, -.2, 3.3, .03, K, 2, 1, SH); one(q, 18.6, 25.8, -.2, 3.3, .03, K, 6, 1, SH); one(q, 26.6, 30.4, -.2, 3.3, .03, K, 3, 1, SH)
    one(q, 30.6, 34.5, -.2, 2.4, .03, K, 3, 1, SH); one(q, 35.3, 36.8, G0, 3.3, .03, K, 1, 1, SH); one(q, 36.9, 40.4, -.05, 3.3, .03, K, 1, 1, SH); one(q, 41.4, 46.3, G0, 3.3, .03, K, 4, 1, SH); one(q, 30.6, 34.5, 3.05, 4.55, .03, K, 3, 1, SH)
    for a, c in ((.5, 4.45), (5.1, 17.9), (18.6, 25.8), (26.6, 30.4), (35.3, 40.4), (41.4, 46.3)): one(q, a, c, 3.45, 4.5, .03, 's8ngv', round((c - a) * 2.2), 3, VG, .03)
    q.box(9.5, 14.5, 3.3, 3.6, .05, 1.9, K, always=True); q.face(9.6, 14.4, G0, 3.3, .04, K); q.box(.35, 4.5, 4.7, 5.22, .1, .2, K, always=True)
    # the drive through the house: open to the yard behind
    x0, x1, xm, z0, z1 = -1712.8, -1709., -1711.6, 363.2, 374.8; w = E(b, z0, z1, x0); w.face(0, w.L, -.8, 4.4, 0, D); m = Wd(b, z0, z1, x1); m.face(0, m.L, -.8, 4.4, 0, 's8drk'); b.top(rect(x0, z0, x1, z1), 4.4, 's8ngc', down=True)
    S(b, x0, xm, z0).face(0, xm - x0, -.8, 4.4, 0, D); b.quad([(x0, .38, z0), (x1, .38, z0), (x1, -.2, z1 + .3), (x0, -.2, z1 + .3)], (0, 1, .05), 's5grey')
    if far: return
    [m.poly([(c - r * (1.1 - .22 * k), .5 + r * .8 * k), (c + r * (1.1 - .22 * k), .5 + r * .8 * k), (c, .5 + r * .8 * k + r * 1.1)], .02 + .008 * k, ('s8pst', 's8bhs')[k % 2]) for c, r in ((8.6, .95), (4.6, .7)) for k in range(4)]         # the wall painting: pale trees on a dark ground, our own shapes
    for u in (.28, 4.8, 18.2, 26.2, 40.9, 46.8, L - .28): q.box(u - .28, u + .28, 5.42, 20.2, 0, .1, B, bottom=False)
    for a, c in ((0, .5), (4.45, 5.1), (17.9, 18.6), (25.8, 26.6), (34.5, 35.3), (40.5, 41.4), (46.3, 47.2), (51., L)): q.box(a, c, .3, 4.62, 0, .14, D, bottom=False); q.box(a, c, -.8, .3, 0, .2, 's8ngk', bottom=False)
    m = round(L / 1.9); [q.prism((k + .5) * L / m, .16, [(0, 20.6), (.3, 20.7), (1.0, 21.15), (1.0, 21.3), (0, 21.3)], C) for k in range(m)]
    for u in (2.5, 22.2, 43.7):         # white relief: a wavy band over the first row, a framed panel over the second
        z = [(u - 1.7 + .425 * k, 9.02 + .13 * (k % 2)) for k in range(9)]; q.band([(p, v - .09) for p, v in z], [(p, v + .1) for p, v in z], .04, C); r = lambda e: [(u - 1.7 - e, 12.72 - e), (u + 1.7 + e, 12.72 - e), (u + 1.7 + e, 13.14 + e), (u - 1.7 - e, 13.14 + e)]; q.band(r(0), r(.09), .04, C, closed=True)
    for u, W in ((9., 2.1), (36.2, 3.)):         # the two iron fire stairs
        for n, y in enumerate((6.1, 9.9, 13.6, 17.2)):
            q.box(u - W / 2, u + W / 2, y - .08, y, .02, 1., K, always=True); bars(q, [(u - W / 2, .05), (u - W / 2, 1.), (u + W / 2, 1.), (u + W / 2, .05)], y, .95, K, .62, .02)
            if n: k = .8 * (1 if n % 2 else -1); [b.bar(q.p(u - k, y - 3.75, o), q.p(u + k, y, o), .035, K) for o in (.35, .9)]
    # Apollo Burger, and the steps down to the Quarters bar under a scalloped canopy that hangs from two lion heads
    q.text('APOLLO', 1.22, 4.8, .3, .24, .24, 's8cre', 'Arial', 'bold', simp=.03); q.text('BURGER', 3.66, 4.8, .3, .24, .24, 's8cre', 'Arial', 'bold', simp=.03); q.poly([(2.12, 4.6), (2.3, 4.6), (2.42, 4.95), (2.56, 4.6), (2.76, 4.6), (2.5, 5.5)], .25, 's8red')
    for a, c, t in ((.5, 2.4, "LOCAL SINCE '84"), (2.5, 4.45, 'BREAKFAST'), (6.6, 8.2, 'SANDWICHES'), (8.3, 9.5, 'SALADS')): q.face(a, c, .38, .82, .05, 's8ngo'); q.text(t, (a + c) / 2, .52, .15, .06, .06, 's8cre', 'Arial', 'bold', simp=.08)
    for f in (Wd(b, 374.95, 375.75, -1755.25), E(b, 374.95, 375.75, -1755.2)): f.disc(.4, 2.9, .42, 0, .02, K, 10); f.disc(.4, 2.9, .3, 0, .03, 's8cre', 8)
    q.box(9.9, 14.1, 1.2, 3.1, .04, .3, K); q.text('QUARTERS', 12., 1.95, .46, .33, .33, 's8cre', 'Arial', 'normal', simp=.04); q.text('ARCADE BAR', 12., 1.66, .16, .32, .32, 's8cre', 'Arial', 'normal', simp=.1); [q.poly([(12. + e * .2, 1.3), (12. + e * 1.3, 1.62), (12. + e * 1.0, 1.36), (12. + e * .5, 1.24)], .32, 's8red') for e in (-1, 1)]
    [q.poly([(9.5 + 5 / 16 * k, 3.34), (9.5 + 5 / 16 * (k + 1), 3.34), (9.5 + 5 / 16 * (k + .5), 3.1)], 1.92, 's8ylr') for k in range(16)]; q.face(9.5, 14.5, 3.34, 3.44, 1.92, 's8ylr'); flat(q, 9., 15.7, G0 + .06, .2, 2.05, K); fence(q, 8.9, 15.8, 2.15, .55)
    for u in (9.65, 14.35): q.boss(u, 5.0, .27, .36, .1, .5, 's8och', 6); b.bar(q.p(u, 4.95, .4), q.p(u, 3.6, 1.7), .02, K)
    q.face(30.6, 34.5, 2.4, 3.05, .06, K); q.text('ON THE BLADE', 32.7, 2.55, .36, .08, .08, 's8cre', 'Arial', 'bold', simp=.04)
    # the tattoo shop: white curtains and hand painted letters on black glass
    [q.poly([(38.65 + e * 1.7, 3.2), (38.65 + e * 1.7, .85), (38.65 + e * 1.5, .85), (38.65 + e * 1.3, 1.9), (38.65 + e * .75, 3.2)], .05, 's8cre') for e in (-1, 1)]
    q.face(37.45, 39.85, 2.58, 2.94, .065, K); q.text('LONELY HEARTS', 38.65, 2.66, .2, .08, .08, 's8cre', 'Georgia', 'bold', simp=.05); q.text('CLUB', 39.1, 1.35, .3, .08, .08, 's8cre', 'Georgia', 'bold', simp=.05); q.text('TATTOO', 38.65, .35, .5, .08, .08, 's8cre', 'Georgia', 'bold', simp=.04)
    [q.face(a, c, 1.7, 3.2, .05, 's8wh') for a, c in ((41.5, 42.4), (45.2, 46.2))]
def newgrand(b):
    far = b.lod; X0, XM, X1, Z0, ZN, Z1 = -1760., -1711.6, -1707.9, 344.4, 363.2, 374.8; B, C, Y = 's8ng', 's8ngc', 's8ngt'; R = 21.3; FL = (6.3, 10.1, 13.8, 17.4)
    b.top(rect(X0, Z0, -1741.4, 359.), R, 'roofwhite'); b.top(rect(-1727., Z0, XM, 359.), R, 'roofwhite'); b.top([(X0, 359.), (XM, 359.), (XM, ZN), (X1, ZN), (X1, Z1), (X0, Z1)], R, 'roofwhite'); b.top(rect(-1741.4, Z0, -1727., 359.), 6.0, 'roofwhite')
    w, s = Wd(b, Z0, Z1, X0), S(b, X0, X1, Z1)
    def front(q, L, bays):
        """bays: t three part window, p a pair, f a pair beside the fire stairs"""
        q.face(0, L, 5.2, R, 0, B); q.face(0, L, -.8, 5.2, 0, 's8ngd'); n = len(bays); g = L / n
        if far: [q.face(0, L, y - .1, y + 2.4, .02, B, Pat(g, 2.5, g / 2 - 1.2, g / 2 + 1.2, .1, 2.4, .1, 0, 2, 2, **SW), n, 1) for y in FL]
        else:
            for i, k in enumerate(bays): u = g * (i + .5); h = 1.45 if k == 't' else 1.2; [one(q, u - h, u + h, y, y + 2.3, .02, C, 3 if k == 't' else 2, 2, SW, .12) for y in FL]
        trims(q, [(4.55, 5.2, .22, 's7wht'), (5.2, 5.5, .32, C), (9.35, 9.6, .08, B), (20.35, 20.6, .2, C)])
        for i in range(n): u = g * (i + .5); one(q, u - g / 2 + .45, u + g / 2 - .45, .7 if i % 3 != 1 else .05, 3.7, .03, 's7blk', 2, 1, {**SH, 'glass': (.13, .18, .15), 'blinds': .6}); q.face(u - g / 2 + .45, u + g / 2 - .45, 3.75, 4.5, .03, 's8drk')
        if far: return
        for i in range(n + 1): u = g * i; q.box(max(0, u - .4), min(L, u + .4), -.8, 4.55, 0, .16, 's8ngd', bottom=False); q.box(max(0, u - .28), min(L, u + .28), 5.5, 20.2, 0, .1, B, bottom=False)
        [q.box(g * (i + .5) - .8, g * (i + .5) + .8, y, y + .18, 0, .06, 's8bhs') for i, k in enumerate(bays) if k == 't' for y in (9.75, 13.45, 17.05)]; m = round(L / 1.45); [q.prism((k + .5) * L / m, .16, [(0, 20.6), (.3, 20.7), (1.0, 21.15), (1.0, 21.3), (0, 21.3)], C) for k in range(m)]
        for i, k in enumerate(bays):
            if k == 'f': fire(q, g * (i + .5), [6.1, 9.9, 13.6, 17.2], 2.9, 1.0)
    front(w, w.L, 'tpptppt'); newgrand400(b, s, R, FL, B, C)
    for q, a, c in ((w, 0, w.L), (s, 0, s.L)): q.box(a - (0 if q is w else 1.25), c + (1.25 if q is w else 0), 21.3, 21.75, -.4, 1.25, C, always=True)
    # the bare sides of tan brick, the old painted advertisement on the east end
    e = E(b, ZN, Z1, X1); L = e.L; e.face(0, L, -.8, R + .3, 0, Y); e.face(0, .7, -.8, R + .3, .02, B); n = N(b, XM, X1, ZN); n.face(0, 1.1, -.8, R + .3, 0, Y); n.face(1.1, n.L, 4.4, R + .3, 0, Y); e.face(.7, 9.5, 4.5, 5.8, .05, 's7wht'); q = E(b, Z0, ZN, XM); q.face(0, q.L, -.8, R + .3, 0, Y); [wins(q, [1.6 + 3.2 * k for k in range(6)], y, 1.1, 1.9, Y, SW, 1, 2, 's8bhs', None, 2) for y in FL]
    [wins(e, [L - 1.7], y, 1.2, 2.0, Y, SW, 1, 2, 's8bhs') for y in FL]
    for y0, y1, m in ((17.0, 20.6, 's8adg'), (13.4, 17.0, 's8adr'), (9.8, 13.4, 's7wht'), (8.4, 9.8, 's8adg')): e.face(1.2, 7.6, y0, y1, .025, m)
    if far: e.face(1.8, 7., 17.8, 20., .035, 's7wht')
    else:
        [e.face(1.2, 7.6, 9.8 + .72 * k, 10.16 + .72 * k, .03, 's8ady') for k in range(5)]; [e.text(t, 4.4, y, .85, .03, .04, 's8cre', 'Arial', 'bold') for t, y in (('NEW', 19.55), ('GRAND', 18.45), ('HOTEL', 17.35))]; e.text('DRINK', 4.4, 16.35, .32, .03, .04, 's8cre', 'Arial', 'normal', simp=0.06); e.text('Coca-Cola', 4.4, 14.7, .92, .03, .04, 's8cre', 'Segoe Script', 'bold'); e.text('At home - At work - At play', 4.4, 8.95, .36, .03, .04, 's8ady', 'Arial', 'normal', simp=0.08); e.poly([(3.9, 10.2), (4.5, 10.0), (5.6, 12.2), (5.75, 13.2), (5.45, 13.3), (5.0, 12.6)], .036, 's8brz')
    for x0, x1, z, k in ((X0, -1741.4, Z0, 12.), (-1727., XM, Z0, 9.), (-1741.4, -1727., 359., 6.)): q = N(b, x0, x1, z); q.face(0, q.L, k, R + .3, 0, Y)
    for q in (E(b, Z0, 359., -1741.4), Wd(b, Z0, 359., -1727.)): q.face(0, q.L, 6., R + .3, 0, Y)
    b.box(-1735., R, 361., 6.6, 5.6, 5., Y, 'roofwhite'); b.box(-1745., R, 351., 3., 3., 3., 's5grey')

# ================================================================ WaFd Bank, 405 South, with its annex and the low white house beyond
pl('s8wfw', '#d3d6d6', .52); mat('s8wfp', hx('#b9c3c6', .5), .4, 'none', 2.); bk('s8wfr', '#a5573f', '#985039', .5, js=.06, var=.2); mat('s8wfg', hx('#8fa79c', .48), .4, 'none', 2.); pl('s8wfl', '#dcdad4', .55)
WG = dict(frame=(.42, .44, .45), glass=(.20, .28, .36), mirror=.34, lit=.35, cool=.8, blinds=.35)
def wafd(b):
    far = b.lod; X0, X1, Z0, Z1 = -1758.8, -1716.6, 414., 441.; TX0, TX1, TZ0, TZ1 = -1757., -1724.6, 416.6, 430.; H = 48.2; K = 58.6; F_ = 's8wfr'
    # two storey base
    P = rect(X0, Z0, X1, Z1); b.top(P, 10.3, 'roofwhite')
    for q in b.walls(P):
        L = q.L; q.face(0, L, 4.9, 10.3, 0, 's8wfw'); q.face(0, L, -1., 4.9, 0, 's8drk'); n = round(L / 1.5)
        if q.n[0] < -.5 or q.n[1] < -.5: q.face(0, L, 6.2, 9.0, .02, 's8wfw', Pat(L / n, 2.8, .08, L / n - .08, .1, 2.7, .1, 0, 1, 1, **WG), n, 1); q.box(0, L, 4.4, 5.0, 0, .12, 's8drk', always=True)
        if q.n[1] < .5: m = n // 2; c = (L - .8) / m; q.face(.4, L - .4, .2, 4.2, .02, 's8drk', Pat(c, 4., .06, c - .06, .05, 3.95, .1, 0, 1, 1, **{**SH, 'cool': .6}), m, 1)
    # tower: a fine grid of light metal on the north, west and east
    fl = 11; p = (H - 10.3 - .9) / fl; b.top(rect(TX0, TZ0, TX1, TZ1), H - .2, 'roofwhite')
    for q in (N(b, TX0, TX1, TZ0), Wd(b, TZ0, TZ1, TX0), E(b, TZ0, TZ1, TX1)):
        n = round(q.L / 1.48); c = q.L / n; q.face(0, q.L, 10.3, H - .9, 0, 's8wfw', Pat(c, p, .07, c - .07, .95, p - .12, .12, 0, 1, 2, **WG), n, fl); q.face(0, q.L, H - .9, H, 0, 's8wfw')
        if not far: [q.box(0, q.L, 10.3 + p * i - .06, 10.3 + p * i + .06, 0, .1, 's8wfp', always=True) for i in range(1, fl + 1)]; [q.box(c * i - .05, c * i + .05, 10.3, H, 0, .16, 's8wfw', bottom=False, always=True) for i in range(0, n + 1)]
    # blind core of red brick: west part down to the ground
    b.top(rect(-1757.6, 430., -1738., 440.2), K, 'roofwhite'); b.top(rect(-1738., 430., -1724.6, 442.2), 52., 'roofwhite')
    w = Wd(b, 430., 440.2, -1758.95); w.face(0, w.L, -1., 10.4, 0, F_); w = Wd(b, 430., 440.2, -1757.6); w.face(0, w.L, 10.3, K, 0, F_); b.top(rect(-1758.95, 430., -1757.6, 440.2), 10.4, F_); N(b, -1758.95, X0, 430.).face(0, .15, -1., 10.4, 0, F_); S(b, -1757.6, -1738., 440.2).face(0, 19.6, 10.3, K, 0, F_); Wd(b, 440.2, 442.2, -1738.).face(0, 2., 10.3, 52., 0, F_); S(b, -1738., -1724.6, 442.2).face(0, 13.4, 10.3, 52., 0, F_); E(b, 430., 442.2, -1724.6).face(0, 12.2, 10.3, 52., 0, F_); E(b, 430., 440.2, -1738.).face(0, 10.2, 52., K, 0, F_); N(b, -1738., -1724.6, 430.).face(0, 13.4, H - .3, 52., 0, F_)
    n = N(b, -1757.6, -1738., 430.); n.face(0, n.L, H - .3, K, 0, F_); n.face(.6, n.L - .6, 54., 57.6, .02, 's8drk')
    if far: n.face(4., 15.5, 55., 56.8, .05, 's7wht')
    else: n.text('WaFd Bank', n.L / 2, 54.9, 2.0, .05, .2, 's7lmp', 'Arial', 'bold'); w = Wd(b, Z0, Z1, X0); w.text('WaFd Bank', 12.4, 4.5, .42, .12, .18, 's7lmp', 'Arial', 'bold')
    b.box(-1748., K, 435., 5., 1.6, 5., 's5grey'); b.bar((-1744., K, 434.), (-1744., K + 8., 434.), .08, 's5grey')
    # three storey annex: silver uprights, opaque grey-green panels and clear bands by turns
    b.top(rect(-1758.9, 440.4, -1733., 464.6), 12.3, 'roofwhite'); w = Wd(b, 440.4, 464.6, -1758.9); L = w.L; w.face(0, L, -1., 12.4, 0, 's8wfw'); e = E(b, 440.4, 464.6, -1733.); e.face(0, L, -1., 12.4, 0, 's8wfl'); s = S(b, -1758.9, -1733., 464.6); s.face(0, s.L, -1., 12.4, 0, 's8wfl')
    n = 20; c = (L - .6) / n; w.face(.6, L, .3, 3.0, .03, 's8wfw', Pat(c * 2, 2.7, .05, c * 2 - .05, .04, 2.66, .08, 0, 2, 1, **{**SH, 'glass': (.22, .34, .27), 'blinds': .9}), n // 2, 1)
    for y0, y1, g in ((3.5, 5.0, 1), (5.0, 7.3, 0), (7.3, 9.8, 1), (9.8, 12.0, 0)): w.face(.6, L, y0, y1, .03, 's8wfg') if g else w.face(.6, L, y0, y1, .03, 's8wfw', Pat(c, y1 - y0, .04, c - .04, .05, y1 - y0 - .05, .06, 0, 1, 1, **{**WG, 'glass': (.28, .36, .36)}), n, 1)
    if not far: [w.box(.6 + c * i - .035, .6 + c * i + .035, 3.4, 12.3, .03, .16, 's8wfp', bottom=False, always=True) for i in range(n + 1)]
    trims(w, [(3.1, 3.5, .14, 's8wfw'), (12.1, 12.45, .16, 's8wfw')])
    # 425: one low storey of white panels
    b.top(rect(-1758.8, 464.6, -1740.2, 490.7), 4.4, 'roofwhite'); w = Wd(b, 464.6, 490.7, -1758.8)
    for q in (w, S(b, -1758.8, -1740.2, 490.7), E(b, 464.6, 490.7, -1740.2)): q.face(0, q.L, -1., 4.8, 0, 's8wfl')
    [one(w, u, u + 3.4, .5, 2.4, .03, 's8wfl', 3, 1, {**SH, 'glass': (.18, .30, .24), 'blinds': .7}) for u in (1.6, 7.2, 12.8, 18.4)]; trims(w, [(4.6, 4.85, .1, 's8wfw')])

# ================================================================ City Creek Landing, north and south of the galleria
bk('s8cn', '#a5805c', '#987454', .5, course=.1, block=.42, js=.12); bk('s8cs', '#b8986a', '#aa8a60', .5, course=.1, block=.42, js=.12); mat('s8cb', hx('#d5ccb8', .52), .85, 'plaster', 2.8, grime=.3); mat('s8cg', hx('#8a7460', .48), .6, 'stone', 1., grime=.3); pl('s8col', '#6f6a50', .48); mat('s8cgl', hx('#6f9a8c', .42), .25, 'none', 2.); mat('s8hmr', (.55, .02, .03), .5, 'none', 2.); kit.GLOW.add('s8hmr')
OL = {**SH, 'frame': (.13, .125, .085)}; CW = dict(frame=(.16, .16, .13), glass=(.18, .23, .28), mirror=.28, lit=.45, cool=.1, blinds=.4)
def slats(w, u0, u1, y, d, m='s7blk'):
    """A steel canopy that rises to the street: frame, slats or glass, struts."""
    b = w.s; at = len(b.P); w.quad([(u0, y + .7, d), (u1, y + .7, d), (u1, y, .05), (u0, y, .05)], w.N(0, d, -.7), 's8cgl' if m != 's7blk' else 's8pst'); w.quad([(u1, y + .66, d), (u0, y + .66, d), (u0, y - .04, .05), (u1, y - .04, .05)], w.N(0, -d, .7), m, ao=.7)
    if not b.lod:
        for k in range(1, 6): v, o = y + .7 * k / 5, .05 + (d - .05) * k / 5; w.quad([(u0, v - .05, o), (u1, v - .05, o), (u1, v + .1, o), (u0, v + .1, o)], w.N(), m)
        n = max(2, round((u1 - u0) / 2.6)); [b.bar(w.p(u, y - 1.0, .05), w.p(u, y + .35, d * .55), .045, m) for u in [u0 + .2 + (u1 - u0 - .4) * k / n for k in range(n + 1)]]
    b.free.append((at, len(b.P)))
def shopbase(w, us, W, st=OL, top=8.6):
    """Tall framed openings through two storeys."""
    for u in us: one(w, u - W / 2, u + W / 2, .3, 4.6, .03, 's8col', 3, 2, st); one(w, u - W / 2, u + W / 2, 5.6, top, .03, 's8col', 3, 1, st); w.box(u - W / 2 - .2, u + W / 2 + .2, top, top + .4, 0, .12, 's8cb', always=not w.s.lod)
def landing_n(b):
    far = b.lod; X0, X1 = -1819.1, -1799.3; Z0, ZA, Z1 = -525.2, -507.2, -461.8; B, C = 's8cn', 's8cb'; row(b, 1, X1, [(Z0, ZA, [(0, 19.8, 19.6)], B), (ZA, Z1, [(0, .4, 30.9), (.4, 19.8, 30.2)], B)])
    b.box(-1804.5, 30.2, -489.5, 9., 3.2, 9., B, 'roofwhite')
    e = E(b, Z0, ZA, X1); L = e.L; e.face(0, L, -1., 19.6, 0, B); f = E(b, ZA, Z1, X1); M = f.L; f.face(0, M, -1.5, 30.9, 0, B)
    # north part: a pier with an olive window, then the white two storey frame of H&M
    e.box(.6, 11.6, -.8, 9.4, 0, .35, 's7wht', always=True, bottom=False); q = E(b, Z0, ZA, X1 + .35); [one(q, a, c, .4, 4.2, .02, 's7wht', 3, 1, CL) for a, c in ((1.2, 4.4), (4.9, 7.3), (7.8, 11.))]; [one(q, a, c, 5.2, 8.9, .02, 's7wht', 3, 2, CL) for a, c in ((1.2, 4.4), (4.9, 7.3), (7.8, 11.))]; one(e, 13., 16.6, .3, 7.6, .03, 's8col', 2, 3, OL); e.box(12.8, 16.8, 7.6, 8.1, 0, .12, C, always=True)
    [one(e, u - 1.5, u + 1.5, y, y + 2.6, .03, C, 3, 2, CW) for u in (3., 9., 15.) for y in (11.4, 15.)]
    if far: q.face(4.6, 7.6, 6.2, 8., .05, 's8hmr')
    else: q.text('H&M', 6.1, 6.0, 1.9, .06, .2, 's8hmr', 'Arial', 'bold'); t = N(b, X1 + .35, X1 + 1.35, ZA - 11.6); t.box(0, 1., 3.6, 4.4, -.1, 0, 's7wht'); t.text('H&M', .5, 3.75, .42, 0, .03, 's8hmr', 'Arial', 'bold')
    g = M / 9; us = [g * (k + .5) for k in range(9)]; shopbase(f, us, 3.5); f.box(0, M, -1.5, 1.2, 0, .1, 's8cg', always=True, bottom=False); [one(f, u - 1.75, u + 1.75, .3, 4.6, .13, 's8col', 3, 2, OL) for u in us]
    trims(e, [(10.2, 10.7, .3, C), (19.0, 19.65, .45, C)]); trims(f, [(10.2, 10.7, .3, C), (14.2, 14.4, .12, C), (26.4, 26.8, .3, C), (30.2, 30.95, .75, C)])
    for y in (11.3, 14.7, 18.0, 21.2, 24.1, 27.2): f.face(0, M, y - .1, y + 2.1, .02, B, Pat(g, 2.2, .75, g - .75, .1, 2.1, .16, 0, 4, 2, **CW), 9, 1)
    if not far: [f.box(max(0, g * k - .4), min(M, g * k + .4), 1.2, 26.4, 0, .16, B, bottom=False) for k in range(10)]; [f.box(u - .1, u + .1, 11.2, 26.3, .02, .1, B, bottom=False) for u in us]; [f.box(u - .12, u + .12, 5.0, 5.9, .16, .36, 's7lmp') for u in [g * k for k in range(1, 9)]]
    slats(f, 16.5, 33.5, 4.8, 2.2); slats(f, 36., 44.5, 4.8, 1.8, 's8col'); slats(f, 1., 9.6, 4.8, 1.8, 's8col'); f.box(33.9, 35.1, 4.2, 5.8, .3, 1.5, 's8drk')
def landing_s(b):
    far = b.lod; X1 = -1798.4; Z0, ZA, Z1 = -410.5, -388.6, -385.1; B, C = 's8cs', 's8cb'; row(b, 1, X1, [(Z0, -397., [(0, .4, 34.0), (.4, 20.1, 32.5), (20.1, 31.5, 19.6)], B), (-397., ZA, [(0, 12.5, 35.4), (12.5, 20.1, 34.6), (20.1, 25.5, 35.4), (25.5, 31.5, 19.)], B), (ZA, Z1, [(1.9, 12., 15.2)], B)])
    e = E(b, Z0, ZA, X1); L = e.L; e.face(0, L, -1.5, 34., 0, B); e.face(0, 8.4, 34., 35.4, 0, B); q = E(b, ZA, Z1, X1 - 1.9); q.face(0, q.L, -1.5, 15.2, 0, B); g = L / 5; us = [g * (k + .5) for k in range(5)]; st = {**OL, 'frame': (.24, .20, .12), 'glass': (.16, .26, .22)}
    shopbase(e, us, 3.0, st); e.box(0, L, -1.5, 1.2, 0, .1, 's8cg', always=True, bottom=False); [one(e, u - 1.5, u + 1.5, .2, 4.6, .13, 's8col', 3, 2, st) for u in us]; trims(e, [(10.2, 10.7, .3, C), (28.9, 29.4, .3, C), (33.2, 34.05, .8, C)])
    for y in (11.7, 15.2, 18.7, 22.2, 25.7, 29.9): e.face(0, L, y - .1, y + 2.2, .02, B, Pat(g, 2.3, .85, g - .85, .1, 2.2, .16, 0, 2, 2, **CW), 5, 1)
    if not far: [e.box(max(0, g * k - .45), min(L, g * k + .45), 1.2, 28.9, 0, .16, B, bottom=False) for k in range(6)]; [e.box(u - .3, u + .3, 11.6, 32.4, .02, .1, B, bottom=False) for u in us]; e.box(.05, .6, 1.7, 2.3, .16, .2, 's7blk'); e.text('66', .32, 1.95, .2, .2, .22, 's5txt', 'Arial', 'normal'); e.text('MAIN', .32, 1.76, .12, .2, .22, 's5txt', 'Arial', 'normal')
    slats(e, 13.4, 20.4, 5.0, 2.0, 's8col'); slats(e, 1.6, 7.6, 4.8, 1.6, 's8col')

# ================================================================ McIntyre Building, 68 South (1909), and the Crandall Building on the corner of 100 South
mat('s8mi', hx('#aba69c', .5), .75, 'plaster', 2.6, course=.9, block=1.8, joint=.012, js=.1, grime=.4); mat('s8mm', hx('#27302c', .55), .25, 'stone', 1.4, grime=.25); mat('s8mo', hx('#9f998c', .48), .85, 'stone', .7, grime=.55); mat('s8cr', hx('#aea084', .48), .88, 'plaster', 2.6, course=.62, block=1.5, joint=.022, js=.22, grime=.4); mat('s8crr', hx('#a0604e', .48), .95, 'stone', 1.1, course=.55, block=1.1, joint=.03, js=.35, grime=.4); pl('s8ccn', '#4a3a30', .5); mat('s8sub', hx('#e2cf22', .6), .6, 'none', 2.); mat('s8sbg', hx('#2f7a3a', .5), .6, 'none', 2.); mat('s8oaw', hx('#d8622a', .55), .8, 'none', 2.); mat('s8snr', hx('#b8452c', .55), .7, 'none', 2.); mat('s8hil', hx('#2c2226', .5), .7, 'none', 2.); pl('s8crw', '#d8cfba', .52); mat('s8crp', hx('#b58272', .5), .85, 'plaster', 2.4, course=.95, block=1.6, joint=.012, js=.15, grime=.35)
def mcintyre(b):
    far = b.lod; X0, XF, ZA, ZB, Z1 = -1846., -1799., -385., -369.2, -350.8; T, C = 's8mi', 's8cr'
    b.top(rect(-1841., ZA, XF, ZB), 35.6, 'roofwhite'); e = E(b, ZA, ZB, XF); L = e.L; e.face(0, L, 5.2, 35.6, 0, T); e.face(0, L, -.8, 5.2, 0, 's8mm'); N(b, -1841., XF, ZA).face(0, 42., -.8, 35.6, 0, T); Wd(b, ZA, ZB, -1841.).face(0, L, -.8, 35.6, 0, T); S(b, -1841., XF, ZB).face(0, 42., 6., 35.6, 0, T)
    p = L / 3; F = 3.64
    for j in range(7): y = 6.3 + F * j; e.face(0, L, y - .1, y + 2.35, .02, T, Pat(p, 2.45, .62, p - .62, .1, 2.35, .16, 0, 3, 2, **ST), 3, 1)
    trims(e, [(4.9, 5.35, .45, 's8teal'), (31.0, 31.25, .2, T), (33.3, 33.6, .3, T), (34.5, 34.9, 1.1, T), (34.9, 35.3, 1.3, T)])
    if not far:
        [e.box(max(0, p * k - .38), min(L, p * k + .38), 5.35, 31., 0, .3, T, bottom=False) for k in range(4)]; [e.box(p * k + u - .07, p * k + u + .07, 5.9, 30.9, .02, .12, T, bottom=False) for k in range(3) for u in (p / 2 - .75, p / 2 + .75)]
        for j in range(7):
            y = 5.45 + F * j
            for k in range(3): c = p * (k + .5); e.box(p * k + .4, p * (k + 1) - .4, y + .6, y + .75, .02, .16, T); [e.boss(c + s, y + .28, .5 if s == 0 else .28, .2, .02, .12, 's8mo', 5) for s in (-1.2, 0, 1.2)]
        m = round(L / .85); [e.prism((k + .5) * L / m, .34, [(0, 33.6), (.35, 33.7), (1.0, 34.3), (1.0, 34.5), (0, 34.5)], T) for k in range(m)]; e.text('McINTYRE', L / 2, 32.0, .78, 0, .06, 's8mo', 'Georgia', 'bold'); [e.boss(u, 32.3, .85, .7, 0, .18, 's8mo', 6) for u in (1.7, L - 1.7)]; [e.prism(u, .5, [(0, 35.3), (.9, 35.3), (.5, 36.0), (0, 36.1)], T) for u in (.3, L - .3)]
        e.text('MCINTYRE', L / 2, 4.12, .5, .03, .08, 's8gold', 'Georgia', 'normal', simp=0.04); e.box(.0, L, -.8, .75, 0, .08, 's8mm', always=True)
    one(e, .7, p - .3, .75, 3.8, .03, 's8mm', 2, 1, SH); one(e, p + .5, 2 * p - .5, .03, 3.8, .03, 's8mm', 3, 2, SH); one(e, 2 * p + .3, L - .7, .75, 3.8, .03, 's8mm', 2, 1, SH)
    b.box(-1808., 35.6, -379., 7., 3.9, 7., T, 'roofwhite')
    # ---- Crandall Building
    H = 28.2; XC0, XC1, ZC = -1830.6, -1809.6, -365.4; b.top([(X0, -370.4), (-1841., -370.4), (-1841., ZB), (XC0, ZB), (XC0, ZC), (XC1, ZC), (XC1, ZB), (XF, ZB), (XF, Z1), (X0, Z1)], 27.8, 'roofwhite'); b.top(rect(XC0, ZB, XC1, ZC), 6.8, 'roofwhite'); N(b, XC0, XC1, ZC).face(0, XC1 - XC0, 6.8, H, 0, C); E(b, ZB, ZC, XC0).face(0, ZC - ZB, 6.8, H, 0, C); Wd(b, ZB, ZC, XC1).face(0, ZC - ZB, 6.8, H, 0, C); Wd(b, -370.4, Z1, X0).face(0, Z1 + 370.4, -.8, H, 0, C); N(b, X0, -1841., -370.4).face(0, 5., -.8, H, 0, C); b.box(-1830.5, 27.8, -359.5, 5., 3.1, 5., C, 'roofwhite')
    e, s = E(b, ZB, Z1, XF), S(b, X0, XF, Z1)
    # Five even floors over a tall first storey with cloth awnings, low windows in red sandstone at the foot (film of December 2026)
    g = s.L / 15; ys = [9.25 + 3.78 * j for j in range(5)]; ua = g * 7.5; K = 's7blk'
    def upper(q, runs, au):
        q.face(0, q.L, -.9, H, 0, C)
        for us in runs: [wins(q, us, y, 1.35, 2.1, C, SW, 1, 2, None if far else C) for y in ys]
        for j, y in enumerate(ys):
            if q is s and j == 3: aw(q, au, y, 2.2, 2.35, .02, C, 1, 2, 2, C, .3, SW, .2)
            else: wins(q, [au - .8, au + .8], y, .9, 1.9, C, SW, 1, 2)
        trims(q, [(7.45, 7.7, .14, C), (7.7, 8.2, .38, C), (8.75, 8.95, .12, C), (23.55, 23.8, .2, C), (26.75, 27.0, .25, C), (27.2, 27.7, .7, C), (27.7, 28.25, .9, C)])
        if not far: q.dentils(.2, q.L - .2, 26.95, 27.2, 0, .45, .9, .55, C)
    def awn(q, u, W, m=K): one(q, u - W / 2, u + W / 2, 2.8, 7.0, .03, C, 1, 2, ST, .15); clawn(q, u - W / 2 - .08, u + W / 2 + .08, 4.4, 7.05, 1.25, m)
    def low(q, a, c): q.box(a, c, -.9, 1.95, 0, .1, 's8crp', always=True, bottom=False); q.box(a, c, 1.95, 2.2, 0, .16, C, always=True)
    upper(s, [[g * (i + .5) for i in range(7)], [g * (i + .5) for i in range(8, 15)]], ua); upper(e, [[1.8], [10.4], [13.9, 16.6]], 5.9)
    # 100 South: the souvenir shop, Subway, the arch, seven awnings
    wins(s, [g * (i + .5) for i in range(3)], 4.45, 2.2, 2.5, 's8crw', ST); s.box(.3, g * 3 + .1, 2.15, 4.3, 0, .5, K, always=True); one(s, .7, g * 3 - .2, -.85, 2.1, .03, K, 4, 1, SH); one(s, g * 3 + .4, g * 7 - .1, -.85, 2.3, .03, K, 8, 1, SH)
    [one(s, c - 1.75, c + 1.75, 4.35, 7., .03, 's8crw', 3, 1, ST, .2) for c in (g * 4, g * 6)]; s.prism(g * 5 + .15, g * 4 - .1, [(0, 2.3), (1.0, 2.3), (1.0, 3.45), (.62, 4.05), (0, 4.28)], 's8sub', always=True)
    aw(s, ua, -.85, 2.9, 6.1, .03, C, 1, 2, 2, C, .45, SH, .4); s.box(ua - 1.45, ua + 1.45, 2.85, 3.3, 0, .1, C, always=True); low(s, g * 8 + .1, s.L); [awn(s, g * (i + .5), 1.8, 's8oaw' if i == 14 else K) for i in range(8, 15)]; [one(s, g * (i + .5) - .95, g * (i + .5) + .95, -.4, 1.2, .12, K, 1, 1, SH) for i in range(8, 15)]
    # Main Street: Cotopaxi in black over two storeys, an awning, the arch between fluted piers, the orange awning of the corner
    e.box(12.7, e.L, -.9, 7.4, 0, .12, K, always=True); one(e, 13.2, 17.9, 4.9, 6.9, .14, K, 3, 1, SH); one(e, 13.2, 17.9, -.5, 3.7, .14, K, 4, 1, SH); awn(e, 10.4, 2.9); awn(e, 1.8, 1.8, 's8oaw'); low(e, 0, 12.7); [one(e, a, c, -.5, 1.75, .12, K, 2, 1, SH) for a, c in ((.9, 2.7), (4.7, 7.1), (8.95, 11.85))]
    aw(e, 5.9, 2.5, 2.5, 4.5, .03, C, 1, 2, 2, C, .4, SH, .35); [e.box(a, c, 2.2, 7.45, 0, .16, 's8crw', always=True, bottom=False) for a, c in ((3.7, 4.45), (7.35, 8.1))]
    if far: return
    e.box(4.65, 7.15, 4.3, 4.65, .02, .12, 's8crw'); [e.box(a + .12 + .2 * k, a + .22 + .2 * k, 2.4, 7.2, .16, .2, 's8crw', bottom=False) for a in (3.7, 7.35) for k in range(3)]; e.text('cotopaxi', 15.4, 4.05, .5, .16, .16, 's8cre', 'Arial', 'bold', simp=.03)
    a, c = .45, g * 3 - .05; s.face(a, c, 3.3, 4.15, .51, 's8snr'); s.poly([(a, 3.3)] + [(a + (c - a) * k / 9, 3.45 + (.42, .2, .5, .3, .45, .16, .38, .24, .5, .3)[k]) for k in range(10)][::1] + [(c, 3.3)], .52, 's8hil'); s.face(a, c, 2.25, 2.45, .51, 's8stl'); s.text('Salt Lake Souvenir & Gift', (a + c) / 2, 2.74, .45, .55, .55, 's8cre', 'Georgia', 'bold', simp=.04)
    [s.text('SUBWAY', g * 5 + 1.5 + d, 2.66 - d, .56, 1.02, 1.02, 's8sbg', 'Arial', 'bold', simp=.03) for d in (-.045, .05)]; s.text('SUBWAY', g * 5 + 1.5, 2.66, .56, 1.04, 1.04, 's8cre', 'Arial', 'bold', simp=.03); [s.box(u - .12, u + .12, 4.3, 7.05, 0, .12, 's8crw', bottom=False) for c in (g * 4, g * 6) for u in (c - 1.85, c - .72, c + .72, c + 1.85)]
    s.box(g * 14 - .1, g * 14 - .02, 3.2, 4.1, .1, .95, 's8oaw'); [f.disc(.42, 3.3, .42, 0, .03, 's8dgr', 10) for f in (E(b, Z1 + .3, Z1 + 1.14, XF - .5), Wd(b, Z1 + .3, Z1 + 1.14, XF - .55))]

# ================================================================ Frank E. Moss Courthouse, 350 South, 1905, 1912 and 1932: granite, fifteen fluted columns to Main Street
mat('s8most', hx('#cbcac6', .72), .75, 'plaster', 3., course=.62, block=1.5, joint=.014, grime=.35); mat('s8mob', hx('#b4b4b0', .66), .85, 'plaster', 2.4, course=.8, block=1.9, joint=.018, grime=.4); mat('s8mog', hx('#7f9c90', .5), .6, 'metal', 5., course=.6, block=6., joint=.04, js=.1, grime=.4); mat('s8moh', hx('#9a9a97', .62), .85, 'none', 2.); pl('s8mof', '#5c6260', .5); pl('s8moe', '#c0ad80', .5)
MO = dict(frame=(.10, .11, .11), glass=(.12, .15, .17), mirror=.22, lit=.3, cool=.4, blinds=.3)
def moss_old(b):
    far = b.lod; X0, X1, Z0, Z1 = -1855.2, -1800.2, 284.6, 366.2; T, B, F = 's8most', 's8mob', 's8mof'; C = 16.4; H = 18.4; V = 3.2; D = 4.62
    e, s, n, w = E(b, Z0, Z1, X1), S(b, X0, X1, Z1), N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0); L, Q = e.L, s.L; pv = 5.3
    # roofs: green metal leaning in to a ridge, two light courts
    a, c = grow(rect(X0, Z0, X1, Z1), -.5), rect(-1847.6, 292.2, -1807.8, 358.6); b.frustum(a, H - .3, c, 22., 's8mog'); cx0, cx1 = -1837., -1813.
    def lean(q, n_): b.quad(q, n_, 's8mog', None, [(p[0] - X0, p[2] - Z0) for p in q])
    A = (298.6, 311.6); lean([(-1847.6, 22., 292.2), (cx0, 19.6, A[0]), (cx1, 19.6, A[0]), (-1807.8, 22., 292.2)], (0, .93, .35)); lean([(cx0, 19.6, A[1]), (-1847.6, 21.8, 319.), (-1807.8, 21.8, 319.), (cx1, 19.6, A[1])], (0, .93, -.35)); lean([(-1847.6, 22., 292.2), (-1847.6, 21.8, 319.), (cx0, 19.6, A[1]), (cx0, 19.6, A[0])], (.2, .95, 0)); lean([(-1807.8, 21.8, 319.), (-1807.8, 22., 292.2), (cx1, 19.6, A[0]), (cx1, 19.6, A[1])], (-.2, .95, 0))
    lean([(-1838., 21.8, 319.), (-1838., 18.6, 327.6), (-1812.4, 18.6, 327.6), (-1812.4, 21.8, 319.)], (0, .93, .35)); [b.tri([(x, 22.2, 319.), (x, 22.2, 327.6), (x, 18.6, 327.6)], (k, 0, 0), 's8mog') for x, k in ((-1838., 1), (-1812.4, -1))]
    b.top(rect(-1847.6, 319., -1838., 358.6), 22.2, 'roofwhite'); b.top(rect(-1812.4, 319., -1807.8, 358.6), 22.2, 'roofwhite'); b.top(rect(-1838., 344.6, -1812.4, 358.6), 22.2, 'roofwhite')
    for z0, z1, ys, yn, yw, y in ((A[0], A[1], 19.6, 19.6, 19.6, 8.4), (327.6, 344.6, 22.2, 18.6, 22.2, 7.7)):
        i0, i1 = (cx0, cx1) if y > 8 else (-1838., -1812.4); b.top(rect(i0, z0, i1, z1), y, 'roofwhite')
        if not far: S(b, i0, i1, z0).face(0, i1 - i0, y, yn, 0, T); N(b, i0, i1, z1).face(0, i1 - i0, y, ys, 0, T); E(b, z0, z1, i0).face(0, z1 - z0, y, yw, 0, T); Wd(b, z0, z1, i1).face(0, z1 - z0, y, yw, 0, T)
    # stone faces, base, cornice, balustrade
    for q, segs in ((e, [(0, pv), (L - pv, L)]), (s, [(0, Q)]), (n, [(0, Q)]), (w, [(0, L)])):
        for u0, u1 in segs: q.face(u0, u1, V, C - 2.9, 0, T)
        q.face(0, q.L, C - 2.9, H, 0, T); q.face(-.1, q.L + .1, -3.2 if q is w else -1.6, V, .1, B); q.quad([(0, V, .1), (q.L, V, .1), (q.L, V, 0), (0, V, 0)], (0, 1, 0), B); q.box(0, q.L, C - 2.95, C - 2.7, 0, .1, T, bottom=False)
        if not far and q in (e, s): q.dentils(.1, q.L - .1, C - .95, C - .7, 0, .35, 1.3, .5, T)
        k = round(q.L / 4.6); g = q.L / k                                             # panels of small balusters between blocks
        if not far: q.face(g * 1., q.L - g, C + .75, H - .4, .02, T, Pat(g, H - C - 1.15, .55, g - .55, .1, H - C - 1.2, .3, 0, 9, 1, fw=.2, frame=(.50, .50, .485), glass=(.05, .055, .06), mirror=0, lit=0), k - 2, 1)
    b.moulding(rect(X0, Z0, X1, Z1), C - .75, [(.05, 0), (.45, .12), (.55, .3), (1.25, .42), (1.35, .75), (.2, .95), (.08, 1.05)] if not far else [(.05, 0), (1.3, .45), (1.3, .75), (.0, .95)], T); b.moulding(rect(X0, Z0, X1, Z1), H - .3, [(.0, 0), (.14, .05), (.14, .3), (-.5, .3)], T)
    # Main Street: the colonnade in front of a wall set back
    r = E(b, Z0 + pv, Z1 - pv, X1 - 1.7); R = r.L; k = 16; g = R / k
    r.face(0, R, V, C - 2.9, 0, T); r.face(0, R, V + .1, V + 10., .02, T, Pat(g, 9.9, g / 2 - .95, g / 2 + .95, .35, 9.4, .25, 0, 2, 5, **MO), k, 1)
    for i in range(k): u = g * (i + .5); r.box(u - .95, u + .95, 8.0, 9.5, .02, .12, 's8moe', always=True); None if far else r.poly([(u - .32, 8.95), (u - .1, 8.45), (u, 8.2), (u + .1, 8.45), (u + .32, 8.95), (u + .1, 9.0), (u, 9.2), (u - .1, 9.0)], .13, F)
    e.quad([(pv, V, -1.7), (L - pv, V, -1.7), (L - pv, V, 0), (pv, V, 0)], (0, 1, 0), B); e.quad([(pv, C - 2.9, 0), (L - pv, C - 2.9, 0), (L - pv, C - 2.9, -1.7), (pv, C - 2.9, -1.7)], (0, -1, 0), T)
    N(b, X1 - 1.7, X1, Z1 - pv).face(0, 1.7, V, C - 2.9, 0, T); S(b, X1 - 1.7, X1, Z0 + pv).face(0, 1.7, V, C - 2.9, 0, T)
    for i in range(15):
        u = L / 2 + (i - 7) * D; x, y, z = e.p(u, 0, -.85)
        if far: e.box(u - .62, u + .62, V, C - 2.9, -1.2, -.2, T, always=True, top=False, bottom=False); continue
        b.box(x, V, z, 1.7, .35, 1.7, T); b.lathe(x, z, [(.84, V + .35), (.71, V + .72), (.62, C - 3.75), (.80, C - 3.25)], T, 10); b.box(x, C - 3.25, z, 1.62, .36, 1.62, T)
        for j in (-2, -1, 0, 1, 2): t = j * .42; v = e.t; m = e.n; p = [(x + (v[0] * math.sin(t + d) + m[0] * math.cos(t + d)) * rr, yy, z + (v[1] * math.sin(t + d) + m[1] * math.cos(t + d)) * rr) for d, rr, yy in ((-.07, .712, V + .9), (.07, .712, V + .9), (.07, .627, C - 3.9), (-.07, .627, C - 3.9))]; b.quad(p, (v[0] * math.sin(t) + m[0] * math.cos(t), 0, v[1] * math.sin(t) + m[1] * math.cos(t)), 's8moh')
    # south: a window bay at each end, eight between nine pilasters
    def tall(q, u):
        q.face(u - 1.05, u + 1.05, 7.7, C - 3.1, .03, F, Pat(2.1, C - 10.8, .15, 1.95, .1, C - 10.9, .25, 0, 2, 4, **MO), 1, 1); q.box(u - .9, u + .9, 10.4, 11.6, .03, .12, 's8moe', always=True)
        if not far: q.poly([(u - .3, 11.25), (u - .1, 10.85), (u, 10.6), (u + .1, 10.85), (u + .3, 11.25), (u + .1, 11.25), (u, 11.42), (u - .1, 11.25)], .13, F); q.box(u - 1.05, u + 1.05, 7.35, 7.7, 0, .14, T, bottom=False)
        q.face(u - 1., u + 1., V + .5, V + 3.4, .03, F, Pat(2., 2.9, .15, 1.85, .1, 2.8, .25, 0, 2, 3, **MO), 1, 1)
    m0 = 9.; g = (Q - 2 * m0) / 8
    for u in [4.6, Q - 4.6] + [m0 + g * (i + .5) for i in range(8)]: tall(s, u)
    [s.box(m0 + g * i - .62, m0 + g * i + .62, V, C - 2.9, 0, .28, T, always=not i % 8, bottom=False) for i in range(9)]
    if not far: [s.box(m0 + g * i - .75, m0 + g * i + .75, C - 3.5, C - 2.95, .28, .42, T) for i in range(9)]; [s.face(u - .7, u + .7, .6, 1.9, .12, F, Pat(1.4, 1.3, .08, 1.32, .08, 1.22, .15, 0, 2, 1, **MO), 1, 1) for u in [m0 + g * (i + .5) for i in range(8)]]
    # north, Market Street: the end bay, a pier with a small window, columns before arched windows; the west half taken as the mirror of the seen half
    for u in (5.6, Q - 5.6): tall(n, u)
    for u in (8.7, Q - 14.7): n.box(u, u + 6., V, C, 0, .45, T, always=True, bottom=False); one(n, u + 2.2, u + 3.8, 11.2, 13.2, .48, F, 1, 2, MO, .1); one(n, u + 2.2, u + 3.8, 7.6, 9.6, .48, F, 1, 2, MO, .1); one(n, u + 2.1, u + 3.9, -.6 + 1.6, 4.4, .48, F, 2, 1, MO, .2); None if far else [n.box(u + d, u + d + 1.3, C - 3.6, C - 2.9, .45, .62, T) for d in (.1, 4.6)]
    for i in range(5):
        u = 15.6 + (Q - 31.2) / 5 * (i + .5); n.face(u - 1.35, u + 1.35, V + .4, C - 3.4, .03, F, Pat(2.7, C - V - 3.8, .12, 2.58, .1, C - V - 3.95, .3, 1, 3, 5, **MO), 1, 1)
    for i in range(6):
        u = 15.6 + (Q - 31.2) / 5 * i; u = min(max(u, 15.6), Q - 15.6)
        if far: n.box(u - .55, u + .55, V, C - 2.9, 0, .8, T, always=True, top=False, bottom=False)
        else: x, y, z = n.p(u, 0, .4); b.lathe(x, z, [(.8, V), (.66, V + .4), (.56, C - 3.7), (.75, C - 3.3), (.75, C - 2.9)], T, 10)
    # west: no picture; plain windows in the south side's order
    k = 14; g = (L - 6.) / k; w.face(3., L - 3., 7.7, C - 3.1, .02, T, Pat(g, C - 10.8, g / 2 - .9, g / 2 + .9, .1, C - 10.9, .2, 0, 2, 4, **MO), k, 1); w.face(3., L - 3., V + .5, V + 3.4, .02, T, Pat(g, 2.9, g / 2 - .9, g / 2 + .9, .1, 2.8, .2, 0, 2, 3, **MO), k, 1)
    # the stone house on the roof with three arched windows a side, the small white one at the north end
    t = rect(-1818.3, 352.2, -1806.9, 362.8); b.extrude(t, 20., 27.2, T, 'roofwhite'); b.moulding(t, 26.2, [(.02, 0), (.3, .15), (.3, .4), (.02, .5)], T); b.extrude(rect(-1812.8, 285.4, -1807., 291.6), 18.5, 24.5, 's7wht', 'roofwhite')
    for d in 'snew': q = b.side(-1818.3, 352.2, -1806.9, 362.8, d); g = q.L / 3; q.face(0, q.L, 22.6, 25.8, .02, T, Pat(g, 3.2, g / 2 - .65, g / 2 + .65, .2, 2.7, .25, 1, 2, 2, **MO), 3, 1)
    b.box(-1843., 22.2, 340., 4.6, 2.4, 9., T, 'roofwhite')
    if far: return
    e.text('FRANK E. MOSS UNITED STATES COURTHOUSE', L / 2, C - 2.35, .62, .0, .012, F, 'Times New Roman', 'bold', simp=.05); e.text('UNITED STATES', L / 2, 1.35, .95, .1, .115, 's8moh', 'Times New Roman', 'bold')
    for i in range(16): u = L / 2 + (i - 7.5) * D; e.face(u - .7, u + .7, .5, 1.1, .11, F) if abs(i - 7.5) > 1.6 else None
    # the eagle's head on the end block of the steps at the north end
    x, y, z = e.p(L - 11., 0, 2.1); b.box(x, .6, z, 1.1, 1.75, 1.3, B); b.box(x, 2.35, z - .2, .9, .8, .8, B); q = S(b, x - .5, x + .5, z + .65); q.prism(.5, .7, [(0, 1.3), (.22, 1.4), (.32, 1.8), (.55, 1.9), (.3, 2.15), (0, 2.25)], B); q.prism(.5, .22, [(.3, 1.72), (.62, 1.62), (.5, 1.95), (.25, 2.05)], B)
    [e.box(L - 11. + .42 * i, L - 5.4, 1.0 + .17 * i, 1.17 + .17 * i, .1, 1.5, B) for i in range(7)]

LANDMARKS = [
    LM('main_120_128s', "120 to 128 South Main, Edinburgh Castle and the Beerhive", (-1820., -251.), 1312.7, main120, 300, [(-1795., -260.), (-1795., -244.), (-1820., -268.), (-1849., -255.)], 1318861625, 1318861626, 1318861627, 1318861628),
    LM('main_144s', "Ray's Barbershop, 144 South Main", (-1820., -172.), 1310.4, main144, 200, [(-1796., -174.), (-1796., -163.), (-1820., -184.), (-1846., -172.)], 227735086, 1318861629),
    LM('main_236_256s', 'Karrick Block, Lollin Block and David Keith Building', (-1820., 43.), 1306.6, main236, 300, [(-1796., 18.), (-1796., 27.), (-1796., 52.), (-1796., 70.), (-1820., 11.), (-1846., 52.)], 172543261, 172543264, 172543254),
    LM('main_252_272s', '252 to 272 South Main', (-1822., 90.), 1305.6, main252, 300, [(-1796., 77.), (-1796., 89.), (-1796., 100.), (-1851., 89.)], 230132545, 230132546, 230132547, 230132548),
    LM('melting_pot_340s', 'The Melting Pot, 340 South Main', (-1822., 254.), 1302.0, meltingpot, 280, [(-1795., 254.), (-1812., 241.), (-1812., 267.), (-1851., 254.)], 230155222, 230155223),
    LM('main_151_169s', 'Tracy Loan and Trust, First National Bank and Salt Lake Herald', (-1738., -162.), 1310.9, main151, 300, [(-1762., -187.), (-1762., -171.), (-1762., -154.), (-1762., -140.), (-1738., -194.)], 361084609, 224554406, 1161196158, 1161196159, 224554408, 224554409),
    LM('main_315_331s', '315 to 331 South Main', (-1738., 229.), 1303.0, main315, 300, [(-1762., 206.), (-1762., 222.), (-1762., 236.), (-1762., 251.)], 230155432, 1528296047, 1528296048, 1474206388, 230155287, 1528296049),
    LM('felt_building', 'Felt Building, 341 South Main', (-1737., 264.5), 1302.2, felt, 260, [(-1762., 258.), (-1762., 271.), (-1713., 264.)], 224526148),
    LM('new_grand_hotel', 'New Grand Hotel', (-1734., 360.), 1299.7, newgrand, 260, [(-1763., 360.), (-1735., 378.), (-1705., 369.)], 224526149),
    LM('wafd_bank', 'WaFd Bank, 405 South Main', (-1738., 445.), 1298.6, wafd, 260, [(-1762., 422.), (-1762., 452.), (-1762., 478.), (-1738., 411.), (-1714., 428.)], 172543258, 406853568),
    LM('moss_old', 'Frank E. Moss Courthouse, 350 South Main', (-1827.7, 325.4), 1300.0, moss_old, 300, [(-1796., 325.), (-1828., 369.), (-1828., 281.), (-1860., 325.)], 33193718),
    LM('mcintyre_crandall', 'McIntyre and Crandall Buildings', (-1822., -368.), 1315.4, mcintyre, 290, [(-1796., -377.), (-1796., -358.), (-1822., -348.), (-1849., -360.)], 1318908404, 230153439),
]
