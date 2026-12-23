# TRAX light rail stations. The platforms' tops, their yellow warning strips, tracks, masts and wires belong to the city (tools/city); here stands what is built on the platforms.
# Places: OSM (platforms, shelters; the city draws them there; the lidar has the same things 1.0 to 1.7 m further south-east). Heights and sizes: lidar 2023. Looks: Wikimedia Commons, An Errant Knight, Aug 2017 and Oct 2016 (CC BY-SA 4.0):
# "Northeast / Northwest / Southeast / Southwest at Trolley station", "East along platform at Trolley station", "Ticket vending machine at Trolley station", "Trolley & TRAX mosaic bench", "Bird mosaic bench"; "Northeast / Northwest at Library station", "Library station passenger platform station sign & public art",
# "Library station passenger shelter", "West along north / south passenger platform at Library station"; "Northeast / Southeast at 900 East station", "West at sculpture at 900 East station"; "Inside passenger shelter at City Center station"; 900 East Station 1 (Mx. Granger, CC0)
import numpy as np
import kit
from shops import *
PLAT = .21                                                                                # tools/city/layout.py PLATFORM
_G = np.fromfile('D:/rally/Getaway/public/city/ground.r16', '<u2').reshape(940, 3210) / 100.      # the street's height under the stations as the game has it: 2 m cells from x -2120, z -930
def G(x, z):
    i, j = min(max((x + 2120.) / 2 - .5, 0.), 3208.), min(max((z + 930.) / 2 - .5, 0.), 938.); a, b = int(i), int(j); s, t = i - a, j - b
    return float((_G[b, a] * (1 - s) + _G[b, a + 1] * s) * (1 - t) + (_G[b + 1, a] * (1 - s) + _G[b + 1, a + 1] * s) * t)
mat('txdark', lin('#3b4448'), .5, 'none', 3., grime=.25); mat('txblack', lin('#23282a'), .5, 'none', 3.); mat('txcol', lin('#8b8a84'), .33, 'none', 3., metal=.55, grime=.15); mat('txbase', lin('#96928a'), .9, 'concrete', 2., grime=.35); mat('txslab', lin('#8f8b83'), .9, 'concrete', 2.4, grime=.35)
mat('txgreen', lin('#1f7d62'), .45, 'none', 3.); mat('txyel', lin('#d8a53a'), .8, 'none', 3.); mat('txwhite', lin('#eceff0'), .5, 'none', 3.); mat('txnavy', lin('#1d2c78'), .5, 'none', 3.); mat('txred', lin('#c8202c'), .5, 'none', 3.); mat('txblue', lin('#1f3f9c'), .5, 'none', 3.); mat('txgrey', lin('#b9bcbd'), .45, 'none', 3.)
mat('txbin', lin('#9ea5a6'), .4, 'metal', 1.2, metal=.6); mat('txsoffit', lin('#6d7270'), .5, 'none', 3.); mat('txtan', lin('#cbbd9c'), .6, 'none', 3.); mat('txbook', lin('#35564f'), .55, 'none', 3.); mat('txart', lin('#5d6165'), .4, 'none', 3., metal=.4); mat('txgranite', lin('#a08c80'), .8, 'concrete', 1.2, grime=.2); mat('txglobe', (.95, .90, .80), .5, 'none', 9.); kit.GLOW.add('txglobe'); mat('txamber', (1., .35, .08), .5, 'none', 9.); kit.GLOW.add('txamber')
SKY = dict(fw=.055, frame=(.05, .055, .055), glass=(.52, .58, .56), mirror=.22, room=0, lit=.75, cool=.3, depth=.02)
DENT = Pat(.30, .16, .08, .22, 0., .13, .06, frame=(.03, .034, .036), room=0, glass=(.25, .28, .28), mirror=.02, lit=0.)
GL = dict(fw=.05, frame=(.05, .055, .058), glass=(.60, .68, .70), mirror=.25, room=0, lit=.5, cool=.35, depth=.03)
class Loc:
    """A frame on the platform: a along it, c across it to the right of a (a east: c south; a south: c west)."""
    def __init__(s, b, p, q): d = math.dist(p, q); s.b, s.o, s.t = b, p, ((q[0] - p[0]) / d, (q[1] - p[1]) / d); s.n = (-s.t[1], s.t[0]); s.yaw = math.atan2(s.t[1], s.t[0]); s.L = d; s.col = 'txcol'
    def at(s, a, c): return s.o[0] + s.t[0] * a + s.n[0] * c, s.o[1] + s.t[1] * a + s.n[1] * c
    def rel(s, p): x, z = p[0] - s.o[0], p[1] - s.o[1]; return x * s.t[0] + z * s.t[1], x * s.n[0] + z * s.n[1]
    def y(s, a, c=0.): return G(*s.at(a, c)) + PLAT
    def box(s, a, y, c, la, h, lc, m, top=None, bottom=False): s.b.box(*(lambda p: (p[0], y, p[1]))(s.at(a, c)), la, h, lc, m, top, s.yaw, bottom)
    def pt(s, a, y, c): x, z = s.at(a, c); return x, y, z
    def wall(s, k, pos, lo, hi):
        """A face that looks to +c -c +a -a; u runs left to right from outside, from lo to hi or back."""
        A = s.at; return s.b.wall(*{'+c': (A(hi, pos), A(lo, pos)), '-c': (A(lo, pos), A(hi, pos)), '+a': (A(pos, lo), A(pos, hi)), '-a': (A(pos, hi), A(pos, lo))}[k])
    def faces(s, a0, a1, c0, c1): return s.wall('+c', c1, a0, a1), s.wall('-c', c0, a0, a1), s.wall('+a', a1, c0, c1), s.wall('-a', a0, c0, c1)
    def quad(s, q, *k, **kk): s.b.quad([s.pt(*p) for p in q], *k, **kk)
def ftext(w, txt, u, v, h, o, m, font='DejaVu Sans', weight='bold', tol=.045):
    """Flat letters with few triangles, centred on u, foot at v."""
    if w.s.lod: return
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; from shapely.geometry import Polygon
    t = TextPath((0, 0), txt, size=h * 1.37, prop=FontProperties(family=font, weight=weight)); e = t.get_extents(); P = sorted((Polygon(q).buffer(0) for q in t.to_polygons(closed_only=True) if len(q) > 3), key=lambda p: -p.area); out = []
    for p in P:
        for i, q in enumerate(out):
            if q.contains(p.representative_point()): out[i] = q.difference(p); break
        else: out.append(p)
    for p in out:
        for g in getattr(p.simplify(h * tol), 'geoms', [p.simplify(h * tol)]):
            if g.geom_type != 'Polygon' or g.area < h * h * .002: continue
            r = lambda c: [(x - (e.x0 + e.x1) / 2 + u, y + v) for x, y in list(c.coords)[:-1]]
            w.poly(r(g.exterior) if g.exterior.is_ccw else r(g.exterior)[::-1], o, m, [r(i) for i in g.interiors])
def dot(w, u, v, r, o, m, n=6): w.poly([(u + r * math.cos(k * 2 * math.pi / n), v + r * math.sin(k * 2 * math.pi / n)) for k in range(n)], o, m)
def roof(L, a0, a1, c0, c1, y, n, top=None, sof=.82, ld=None):
    """The heavy dark fascia with its dentils, the flat edge and n glazed pyramids. y: the platform; rim height as the lidar has it."""
    b = L.b; r = y + (top or 3.33); s = r - sof; D = 'txdark'
    if b.lod: return farroof(L, a0, a1, c0, c1, s, r, n)
    for w in L.faces(a0 + .1, a1 - .1, c0 + .1, c1 - .1): w.face(0, w.L, s, r - .28, 0, 'txdark')
    for w in L.faces(a0 + .05, a1 - .05, c0 + .05, c1 - .05):
        if b.lod: w.face(0, w.L, r - .28, r, 0, D)
        else: w.face(0, w.L, r - .28, r - .12, 0, D, DENT)
    if not b.lod:
        for w in L.faces(a0, a1, c0, c1): w.face(0, w.L, r - .12, r, 0, D)
        L.quad([(a0, r - .12, c0), (a1, r - .12, c0), (a1, r - .12, c1), (a0, r - .12, c1)], (0, -1, 0), D)
    L.quad([(a0 + .1, s, c0 + .1), (a1 - .1, s, c0 + .1), (a1 - .1, s, c1 - .1), (a0 + .1, s, c1 - .1)], (0, -1, 0), 'txsoffit'); L.quad([(a0, r, c0), (a1, r, c0), (a1, r, c1), (a0, r, c1)], (0, 1, 0), 'txblack')
    m = .55; w = (a1 - a0 - 2 * m) / n; cc = (c0 + c1) / 2; e = (c1 - c0) / 2 - m; h = .68 if n > 1 else .5; k = .3
    for i in range(n):
        p, q = a0 + m + i * w, a0 + m + (i + 1) * w; g = (p + q) / 2; A, B = (g - k, r + h, cc), (g + k, r + h, cc)
        P = lambda u, px: Pat(u, math.hypot(e, h), px=px, py=1, **SKY)
        for z, f in ((cc + e, 1), (cc - e, -1)): L.quad([(p, r + .02, z), (q, r + .02, z), B, A], None if f > 0 else None, 'txblack', P(w, 4), [(0, 0), (w, 0), (w / 2 + k, math.hypot(e, h)), (w / 2 - k, math.hypot(e, h))]) if f > 0 else L.quad([(q, r + .02, z), (p, r + .02, z), A, B], None, 'txblack', P(w, 4), [(0, 0), (w, 0), (w / 2 + k, math.hypot(e, h)), (w / 2 - k, math.hypot(e, h))])
        sl = math.hypot(w / 2 - k, h); pe = Pat(2 * e, sl, px=3, py=1, **SKY)
        L.quad([(p, r + .02, cc - e), (p, r + .02, cc + e), A, A], None, 'txblack', pe, [(0, 0), (2 * e, 0), (e, sl), (e, sl)]); L.quad([(q, r + .02, cc + e), (q, r + .02, cc - e), B, B], None, 'txblack', pe, [(0, 0), (2 * e, 0), (e, sl), (e, sl)])
def farroof(L, a0, a1, c0, c1, s, r, n):
    """The same roof far away: a box and one long glazed hip."""
    for w in L.faces(a0, a1, c0, c1): w.face(0, w.L, s, r, 0, 'txdark')
    L.quad([(a0, s, c0), (a1, s, c0), (a1, s, c1), (a0, s, c1)], (0, -1, 0), 'txsoffit'); m = .5; e = (c1 - c0) / 2 - m; c = (c0 + c1) / 2; h = .6; P = [(a0 + m, r, c - e), (a1 - m, r, c - e), (a1 - m, r, c + e), (a0 + m, r, c + e)]; A, B = (a0 + m + e, r + h, c), (a1 - m - e, r + h, c); L.quad([(a0, r, c0), (a1, r, c0), (a1, r, c1), (a0, r, c1)], (0, 1, 0), 'txblack')
    L.quad([P[3], P[2], B, A], None, 'txart'); L.quad([P[1], P[0], A, B], None, 'txart'); L.b.tri([L.pt(*q) for q in (P[0], P[3], A)], None, 'txart'); L.b.tri([L.pt(*q) for q in (P[2], P[1], B)], None, 'txart')
def post(L, a, c, y, h, m='txcol', s=.40):
    if L.b.lod: L.b.bar(L.pt(a, y - .3, c), L.pt(a, y + h, c), s * .5, m, 3); return
    L.box(a, y - .3, c, s, h + .3, s, m)
    L.box(a, y - .3, c, s + .1, .3 + .48, s + .1, 'txbase')
def bench(L, a, y, c, f):
    """A dark metal seat; f: which way one sits."""
    if L.b.lod: return
    L.box(a, y + .42, c, 1.7, .05, .45, 'txblack', None, True); [L.box(a + k, y, c, .06, .42, .4, 'txblack') for k in (-.7, .7)]; L.box(a, y + .5, c - f * .2, 1.7, .35, .04, 'txblack')
def tickets(L, a, y, c, f):
    """The ticket machine: grey front, blue head; f: -1 looks to -a, 1 to +a."""
    if L.b.lod: return
    L.box(a, y, c, .72, 2.0, .92, 'txgrey')
    w = L.wall('+a' if f > 0 else '-a', a + f * .36, c - .46, c + .46); w.box(-.04, .96, y + 1.72, y + 2.04, 0, .1, 'txblue'); ftext(w, 'Tickets', .46, y + 1.8, .15, .12, 'txwhite')
    w.box(.05, .87, y + 1.42, y + 1.68, 0, .02, 'txwhite'); w.box(.1, .5, y + 1.05, y + 1.33, 0, .03, 'dark'); w.box(.58, .68, y + .5, y + 1.4, 0, .03, 'txblue'); w.box(.15, .45, y + .4, y + .52, 0, .03, 'dark')
def lamp(L, a, c, h=3.9):
    y = L.y(a, c); b = L.b; x, z = L.at(a, c)
    if b.lod: b.bar((x, y, z), (x, y + h, z), .07, 'txdark', 3); b.bar((x, y + h, z), (x, y + h + .5, z), .17, 'txglobe', 3); return
    b.lathe(x, z, [(.2, y), (.2, y + .12), (.13, y + .3), (.09, y + .7), (.07, y + h - .15), (.12, y + h)], 'txdark', 6)
    b.lathe(x, z, [(.10, y + h), (.21, y + h + .2), (.2, y + h + .36), (.09, y + h + .5), (.02, y + h + .62)], 'txglobe', 7)
def tidy(L, a, c):
    y = L.y(a, c); x, z = L.at(a, c)
    if not L.b.lod: L.b.lathe(x, z, [(.24, y), (.29, y + .75), (.31, y + .8), (.2, y + .92), (.0, y + .95)], 'txbin', 8)
def board(L, a, c, name, addr, face=None, low='txgrey'):
    """The station's name on two posts, a map under it; seen from both sides of the platform's length."""
    b = L.b; y = L.y(a, c); 
    if b.lod: L.quad([(a, y + 1.4, c - .55), (a, y + 1.4, c + .55), (a, y + 2.3, c + .55), (a, y + 2.3, c - .55)], None, 'txwhite'); return
    [L.box(a, y - .2, c + k, .09, 2.55, .09, 'txblack') for k in (-.6, .6)]; L.box(a, y + 2.3, c, .16, .09, 1.35, 'txblack')
    L.box(a, y + 1.45, c, .08, .85, 1.12, 'txwhite'); L.box(a, y + .55, c, .08, .8, 1.12, low)
    for k in ('+a', '-a'):
        w = L.wall(k, a + (.041 if k == '+a' else -.041), c - .56, c + .56); ftext(w, name, .56, y + 1.9, .19 if len(name) < 8 else .155 if len(name) < 10 else .105 if len(name) < 15 else .066, .02, 'txnavy', 'DejaVu Serif', 'normal'); addr and ftext(w, addr, .56, y + 1.65, .085, .02, 'txnavy', 'DejaVu Sans', 'normal', .15)
PAINT = ('pwgreen', 'pwyellow', 'pworange', 'pwred', 'pwblue', 'pwviolet', 'pwsky')
for _n, _c in zip(PAINT, ('#8a9c78', '#c9bb84', '#bd9272', '#a87468', '#71879f', '#8b8096', '#aebcbe')): mat(_n, lin(_c), .3, 'none', 3.)
def wash(w, u0, u1, v0, v1, nu, nv, seed):
    """Panes painted by children (Trolley): every pane a ground colour with two or three washes over it, as the pictures of 2017 and 2026 show; the exact figures are not copied."""
    import random; R = random.Random(seed); du, dv = (u1 - u0) / nu, (v1 - v0) / nv
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = u0 + i * du + .05, u0 + (i + 1) * du - .05, v0 + j * dv + .05, v0 + (j + 1) * dv - .05; C = R.sample(PAINT, 4); w.face(a, b, c, d, .012, C[0]); m = c + (d - c) * R.uniform(.3, .6)
            w.poly([(a, c), (b, c), (b, m + .1 * R.uniform(-1, 1)), ((a + b) / 2, m + .16 * R.uniform(-1, 1)), (a, m)], .024, C[1])
            for q in (2, 3):                                                                  # brush marks: long, uneven, leaning
                x, y, l, h, t = R.uniform(a + .3, b - .3), R.uniform(c + .22, d - .22), R.uniform(.16, .28), R.uniform(.05, .11), R.uniform(-.5, .5)
                w.poly([(x + l * math.cos(k * math.pi / 4) * R.uniform(.75, 1.) - h * t * math.sin(k * math.pi / 4), y + h * math.sin(k * math.pi / 4) * R.uniform(.7, 1.) + l * .3 * t * math.cos(k * math.pi / 4)) for k in range(8)], .024 + .012 * (q - 1), C[q])
def drawing(w, k, u0, u1, v0, v1):
    """The big drawings on the screens of Trolley's high blocks, in plain shapes. k 'w': rainbow with a blue middle, houses, a saw-toothed green shape; 'e': old tram on yellow and blue, red hall on a green hill, shop front."""
    U = lambda t: u0 + t * (u1 - u0); V = lambda t: v0 + t * (v1 - v0); P = lambda q, o, m: w.poly([(U(a), V(b)) for a, b in q], o, m)
    w.face(u0, u1, v0, v1, .010, 'pwsky' if k == 'w' else 'pwyellow')
    if k == 'w':
        for r, m in ((.30, 'pwred'), (.26, 'pworange'), (.22, 'pwyellow'), (.18, 'pwgreen'), (.14, 'pwblue')): P([(.33 + r * math.cos(t * math.pi / 8), .30 + 1.6 * r * math.sin(t * math.pi / 8)) for t in range(9)], .016 + (.30 - r) * .12, m)
        P([(0, 0), (1, 0), (1, .22), (.8, .34), (.62, .22), (.5, .33), (.38, .22), (.2, .32), (0, .24)], .040, 'pwgreen')
        for x, m, r in ((.70, 'txwhite', 'pwred'), (.88, 'txgrey', 'pwviolet')): P([(x - .07, .2), (x + .07, .2), (x + .07, .45), (x - .07, .45)], .052, m); P([(x - .09, .45), (x + .09, .45), (x, .62)], .052, r); P([(x - .02, .2), (x + .02, .2), (x + .02, .34), (x - .02, .34)], .066, 'pwblue')
    else:
        P([(0, 0), (1, 0), (1, .12), (0, .12)], .013, 'pwblue'); P([(.34, .1), (.70, .1), (.66, .24), (.52, .34), (.38, .24)], .024, 'pwgreen')
        P([(.05, .16), (.29, .16), (.29, .46), (.05, .46)], .024, 'pworange'); P([(.03, .46), (.31, .46), (.27, .54), (.07, .54)], .024, 'pwred'); [P([(x, .3), (x + .045, .3), (x + .045, .43), (x, .43)], .036, 'txwhite') for x in (.07, .125, .18, .235)]; [dot(w, U(x), V(.15), .06, .036, 'txblack', 7) for x in (.11, .23)]
        P([(.42, .3), (.62, .3), (.62, .5), (.58, .6), (.52, .5), (.46, .6), (.42, .5)], .036, 'pwred'); [dot(w, U(x), V(.4), .035, .050, 'pwyellow', 5) for x in (.46, .52, .58)]
        P([(.75, .12), (.95, .12), (.95, .55), (.75, .55)], .024, 'pwviolet'); P([(.77, .16), (.93, .16), (.93, .38), (.77, .38)], .036, 'pwsky'); P([(.74, .42), (.96, .42), (.96, .5), (.74, .5)], .036, 'pwgreen')
    if True:                                                                                  # the bars lie over the paint
        for t in (1 / 3, 2 / 3): w.box(U(t) - .025, U(t) + .025, v0, v1, 0, .075, 'txblack', always=False)
        t = .66 if k == 'w' else .7; w.box(u0, u1, V(t) - .025, V(t) + .025, 0, .075, 'txblack', always=False)
def shelter(L, A, name, addr, lines, tick=0, line_c=0., amber=True, seat=0, far=None, paint=0, shift=0.):
    """The long shelter, 15.1 x 3.9 m: eight steel-clad posts, a glass screen with seats on both sides in the middle, three glazed pyramids."""
    b = L.b; y = L.y(A); a0, a1, c0, c1 = A - 7.55, A + 7.55, -1.93, 1.93; roof(L, a0, a1, c0, c1, y, 3); s = y + 2.51; r = y + 3.33
    for k in (-6.5, -2.9, 2.9, 6.5): [post(L, A + k, c, y, 2.52, L.col) for c in (-1.42, 1.42)]
    # the screen
    for k in ('+c', '-c'):
        w = L.wall(k, .04 if k == '+c' else -.04, A - 2.5, A + 2.5); w.face(0, w.L, y + .38, y + 2.1, 0, 'txblack', Pat(1.25 if paint else 1., 1.72, px=1, py=2, **GL), 4 if paint else 5, 1)
        if paint and not b.lod: wash(w, 0, w.L, y + .38, y + 2.1, 4, 2, paint * 10 + (k == '+c'))
        if not b.lod: w.box(0, w.L, y + 2.14, y + 2.4, 0, .03, 'txtan'); ftext(w, f'{name}   {addr}'.strip(), w.L / 2, y + 2.2, .13, .05, 'txblack', 'DejaVu Serif', 'normal', .13)
    if not b.lod:
        L.box(A, y - .2, 0, 5.2, .58, .3, 'txbase'); L.box(A, y + 2.1, 0, 5.1, .06, .12, 'txblack')
        for e in (-2.55, 2.55):                                                       # the short panes across its ends
            for k in ('+a', '-a'): w = L.wall(k, A + e + (.03 if k == '+a' else -.03), -.85, .85); w.face(0, w.L, y + .38, y + 2.1, 0, 'txblack', Pat(.85, 1.72, px=1, py=2, **GL), 2, 1); paint and wash(w, 0, w.L, y + .38, y + 2.1, 2, 2, paint * 10 + 2 + (k == '+a') + (e > 0) * 2)
            L.box(A + e, y - .2, 0, .25, .58, 1.7, 'txbase')
        for k in (-1.3, 1.3): [bench(L, A + k, y, f * .5, f) for f in (1, -1) if seat in (0, f)]
    if tick: tickets(L, A + tick * 4.7, y, 0, tick)
    if b.lod: return
    # the boards on the fascia
    for f, W in (('-a', L.wall('-a', a0 + .1, c0, c1)), ('+a', L.wall('+a', a1 - .1, c0, c1))):
        for u, t in zip((.68, 3.18), lines if f == '-a' or far is None else far):
            if not t: continue
            W.box(u - .62, u + .62, s + .06, s + .38, 0, .04, 'txwhite', always=False)
            t = t if isinstance(t, tuple) else (('txred', t),); q = .26 / len(t)
            for i, (m, l) in enumerate(t): v = s + .35 - q * (i + .5); dot(W, u - .54, v, min(.045, q * .4), .06, m, 5); ftext(W, 'to ' + l, u + .05, v - .035, .07 if len(t) < 3 else .06, .06, 'txblack', 'DejaVu Sans', 'normal', .17)
        if not b.lod: W.box(1.5, 2.36, s + .06, s + .38, 0, .04, 'txwhite'); [dot(W, 1.62 + .2 * i, s + .22, .075, .06, 'txgreen' if i == 3 else 'txred') for i in range(4)]
    for k in ('+c', '-c'):
        if b.lod: continue
        W = L.wall(k, 1.83 if k == '+c' else -1.83, a0, a1); u = W.L / 2 + (shift if k == '+c' else -shift); W.box(u - .95, u + .95, s + .05, s + .43, 0, .04, 'txwhite'); ftext(W, 'UTA', u - .55, s + .14, .19, .06, 'txblue'); ftext(W, 'TRAX', u + .52, s + .14, .19, .06, 'txblue'); dot(W, u - .08, s + .24, .13, .06, 'txblue', 8); W.box(u - .27, u + .11, s + .2, s + .28, .06, .08, 'txred')
        if amber: v = W.L * (.27 if k == '+c' else .73); W.box(v - .6, v + .6, s - .28, s - .02, -.5, -.3, 'dark'); W.face(v - .5, v + .5, s - .2, s - .1, -.295, 'txamber')
def rails(L, pts, m='txgreen'):
    """The green railings of the ramps: posts, two rails and a mesh between them."""
    b = L.b
    for p, q in zip(pts, pts[1:]):
        P, Q = L.pt(*p), L.pt(*q); up = lambda R, h: (R[0], R[1] + h, R[2]); l = math.dist(P, Q)
        if b.lod: b.quad([up(P, .8), up(Q, .8), up(Q, 1.05), up(P, 1.05)], None, m); continue
        for h, r in ((1.05, .028), (.6, .018), (.14, .018)): b.bar(up(P, h), up(Q, h), r, m, 3 if r < .02 else 4)
        n = max(1, round(l / 1.6))
        for i in range(n + 1): R = tuple(P[j] + (Q[j] - P[j]) * i / n for j in range(3)); b.bar(R, up(R, 1.07), .03, m, 3)
def highblock(L, A, C, e, end, low=0, rail='txgreen', away=0, inward=False, on=False, paint=None):
    """The high block for wheelchairs at a platform's end, its small shelter and the ramp that falls away from the platform. e: -1 at the low end of a, 1 at the high one; end: where the city's platform stops; low: 1 where the platform goes on beside the block; away: the side of c without a track (0: as on an island platform); inward: the ramp falls towards the platform's middle; on: the city's platform lies under it."""
    b = L.b; y = L.y(A, C); f = y + .75; i, o = A - e * 2.75, A + e * 2.5; c0, c1 = C - 1.35, C + 1.35; S = 'txslab'; lo, hi = min(i, o), max(i, o)
    L.box((lo + hi) / 2, y - .6, C, hi - lo, f - y + .6, 2.7, S)
    # the ramp, one in nine; the street's own fall decides how long it gets
    g_ = away or -e; i0, o0, e0 = i, o, e; cr = C + (g_ * .5 if inward else 0); w0, w1 = cr - .85, cr + .85; s = .5
    if inward: o, e = i, -e                                                                                     # from here to the shelter: the ramp's top edge and the way it falls
    base = lambda s: L.y(o + e * s, C) + .01 if inward or on else G(*L.at(o + e * s, C)) + .03
    while s < 9. and f - s / 9. > base(s): s += .25
    q = o + e * s; g = f - s / 9.; T = [(o, f, w0), (q, g, w0), (q, g, w1), (o, f, w1)]; L.quad(T, (0, 1, 0), S)
    for c, k in ((w0, -1), (w1, 1)): L.quad([(o, y - .6, c), (q, y - .9, c), (q, g, c), (o, f, c)], (L.n[0] * k, 0, L.n[1] * k), S)
    n = L.t; L.quad([(q, y - .9, w0), (q, y - .9, w1), (q, g, w1), (q, g, w0)], (n[0] * e, 0, n[1] * e), S)
    edge = c1 if g_ > 0 else c0                                          # the side away from the track that the block serves
    [rails(L, [(o, f, c), (q, g, c)], rail) for c in (w0 + .06, w1 - .06)]
    if paint and not b.lod:                                                       # the row of small painted tiles under the ramp's edge: hands in red and orange, figures
        i0_ = len(b.P)
        for c, k in ((w0, -1), (w1, 1)):
            t = .05
            for j in range(int(s / .32)):
                if f - (t + .32) / 9. - .36 < base(t): break
                a, z = o + e * (t + .02), o + e * (t + .30); T = lambda t0, h, d=.012: L.pt(o + e * (t + t0), f - (t + t0) / 9. - h, c + k * d); m = ('mzred', 'mzorange', 'mzblue', 'mzred', 'mzyellow', 'txgreen')[(j * 5 + (k > 0)) % 6]; N = (L.n[0] * k, 0, L.n[1] * k)
                b.quad([T(.02, .33), T(.30, .33), T(.30, .05), T(.02, .05)], N, 'txtan'); b.quad([T(.09, .27, .014), T(.22, .27, .014), T(.25, .12, .014), T(.07, .12, .03)], N, m); t += .32
        b.free.append((i0_, len(b.P)))                                            # they hang on the wall: no plinth under them
    i, o, e = i0, o0, e0; h_ = edge - g_ * .07
    if not b.lod: rails(L, [(i + e * .08, f, h_), (o - e * .08, f, h_)] + ([(o - e * .08, f, C - g_ * 1.28)] if inward else []), rail)
    # its shelter: two dark posts, glass on three sides, one pyramid
    roof(L, A - 2.23, A + 2.23, C - 1.34, C + 1.34, y, 1, 3.72, .8); h = 3.72 - .8 - .75
    [L.box(A + k, f, C, .38, h, .38, 'txdark') if not b.lod else b.bar(L.pt(A + k, f, C), L.pt(A + k, f + h, C), .19, 'txdark', 3) for k in (-1.05, 1.05)]; j = C + g_ * .95
    for k in (('+c', '-c') if not b.lod else ('+c' if g_ > 0 else '-c',)): w = L.wall(k, j + (.03 if k == '+c' else -.03), A - 1.8, A + 1.8); w.face(0, w.L, f + .1, f + h, 0, 'txblack', Pat(1.2, h - .1, px=1, py=2, **GL), 3, 1); paint and not b.lod and drawing(w, paint, .06, w.L - .06, f + .14, f + h - .04)
    if not b.lod:
        for a in (A - 1.8, A + 1.8):
            u0, u1 = sorted((j, j - g_ * .95))
            for k in ('+a', '-a'): w = L.wall(k, a + (.03 if k == '+a' else -.03), u0, u1); w.face(0, w.L, f + .1, f + h, 0, 'txblack', Pat(.95, h - .1, px=1, py=2, **GL), 1, 1)
        W = L.wall('+c' if g_ > 0 else '-c', j + g_ * .05, A - 1.8, A + 1.8); W.box(.1, .55, f + .5, f + 1.05, 0, .02, 'txwhite')
    # the platform's own height between the city's platform and the block, and beside it where the pictures show it going on
    def slab(a0, a1, z0, z1, strip):
        a0, a1 = min(a0, a1), max(a0, a1); P = [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]; t = lambda p: L.y(*p) - .004; L.quad([(p[0], t(p), p[1]) for p in P], (0, 1, 0), S)
        for (p, r), v in zip(zip(P, P[1:] + P[:1]), ((-L.n[0], 0, -L.n[1]), (L.t[0], 0, L.t[1]), (L.n[0], 0, L.n[1]), (-L.t[0], 0, -L.t[1]))): L.quad([(p[0], t(p) - .7, p[1]), (r[0], t(r) - .7, r[1]), (r[0], t(r), r[1]), (p[0], t(p), p[1])], v, S)
        if strip: k = 1 if strip > 0 else -1; z = z1 if k > 0 else z0; L.quad([(p, t((p, c)) + .008, c) for p, c in ((a0, z - k * .62), (a1, z - k * .62), (a1, z - k * .02), (a0, z - k * .02))], (0, 1, 0), 'txyel')
    if inward: return
    if abs(end - i) > .1 and (end - i) * e < 0: slab(end, i, -2.3, 2.3, 0)
    if low and (o - end) * e > .1: slab(end, o, *((c1, 2.3) if g_ > 0 else (-2.3, c0)), g_)
def street(b, p, q, west, east, ends, name, addr, lines, tick=(0, 0), rail='txgreen', col='txcol', far=None, on=False, paint=False, shift=(0., 0.)):
    """A station of the 400 South kind: two long shelters on an island platform, a high block with its own shelter at either end."""
    L = Loc(b, p, q); end = lambda v: L.rel(v)[0] if isinstance(v, tuple) else L.rel((v, p[1]) if abs(L.t[0]) > .7 else (p[0], v))[0]; b.m = 'txdark'; L.col = col; b.small = .4; b.floodf = lambda x, y, z, n: .25
    shelter(L, 0., name, addr, lines, tick[0], far=far, paint=paint and 1, shift=shift[0]); shelter(L, L.L, name, addr, lines, tick[1], far=far, paint=paint and 2, shift=shift[1])
    A, C = L.rel(west); highblock(L, A, C, -1, end(ends[0]), 0 if on else 1, rail, on=on, paint=paint and 'w'); B, D = L.rel(east); highblock(L, B, D, 1, end(ends[1]), 0, rail, on=on, paint=paint and 'e')
    [board(L, a, c, name, addr, low='txblack' if paint else 'txgrey') for a, c in ((A + 4.6, C + .35), (B - 4.6, D - .35))]
    for a, s in ((-9.2, 1), (L.L + 9.2, -1)): lamp(L, a, .2); tidy(L, a - s * .9, -.35)
    return L, A, B
def books(L, a, c, n, dx=0., turn=.0, s=.42):
    """One of the bronze-green piles of books beside the sign at Library station."""
    y = L.y(a, c); b = L.b
    if b.lod: L.b.bar(L.pt(a, y, c), L.pt(a, y + n * .085, c), s * .5, 'txbook', 3); return
    for k in range(n): L.box(a + dx * math.sin(k * .55) + .015 * (k * 7 % 5 - 2), y + k * .085, c + .015 * (k * 3 % 5 - 2), s - .05 * (k * 5 % 3), .072, s - .12 + .04 * (k % 3), 'txbook')
# The boards at a shelter's two ends give each track's direction on that track's own side, so the order differs between the ends: seen at Trolley, Library, Temple Square, City Center and Courthouse. 900 East: only the west ends are read; Gallivan Plaza: only the south ends for certain; both keep one order.
def library(b):
    L, A, B = street(b, (-1244.13, 395.08), (-1193.95, 395.05), (-1265.72, 394.25), (-1173.7, 395.8), (-1263.4, -1178.7), 'Library', '225 E. 400 S.', ('DAYBREAK PARKWAY', 'UNIVERSITY MEDICAL'), (-1, 1), far=('UNIVERSITY MEDICAL', 'DAYBREAK PARKWAY'))
    a = A + 5.5; books(L, a - 1.0, -.55, 24, .05); books(L, a - 1.6, -.7, 9); books(L, a + .55, -.3, 17); books(L, a + 1.0, -.5, 8); books(L, a + .2, -.7, 7)
    c = L.L + 13.6; y = L.y(c); L.box(c, y, 0, 2.3, .62, 1.3, 'txgranite', 'txblack')                      # the granite tree box
def trolley(b):
    C_W, C_E = -.9, .9; L, A, B = street(b, (-279.75, 392.7), (-229.75, 392.7), (-301.0, 392.2), (-209.5, 393.5), (-299.1, -213.6), 'Trolley', '625 E. 400 S.', ('DAYBREAK PARKWAY', 'UNIVERSITY MEDICAL'), (-1, 1), far=('UNIVERSITY MEDICAL', 'DAYBREAK PARKWAY'), rail='txrail', paint=True, shift=(2.9, -2.9))      # places: lidar 2023
    if b.lod: return
    M = L.L / 2
    for A_, s_ in ((0., 1), (L.L, -1)):                                                      # the emergency call box on its thin post, before each screen
        a, c = A_ + s_ * 3.4, .55; y = L.y(a, c); L.box(a, y, c, .22, .03, .22, 'txgrey'); L.box(a, y, c, .06, 1.35, .06, 'txgrey'); L.box(a + s_ * .06, y + 1.05, c, .14, .42, .30, 'txyel'); L.box(a + s_ * .10, y + 1.09, c, .1, .34, .22, 'txgrey')
        w = L.wall('+a' if s_ > 0 else '-a', a + s_ * .155, c - .11, c + .11); w.box(.03, .19, y + 1.28, y + 1.40, 0, .006, 'txyel'); w.box(.05, .17, y + 1.32, y + 1.36, .006, .01, 'txred'); dot(w, .11, y + 1.18, .03, .012, 'txred', 6)
    for a, c in ((A + 5.6, C_W - .55), (B - 5.6, C_E + .55)):                                 # fare card posts beside the name boards
        y = L.y(a, c); L.box(a, y - .05, c, .24, 1.05, .2, 'txblack'); L.box(a, y + .62, c, .25, .3, .21, 'txgrey'); L.box(a, y + 1.0, c, .28, .07, .24, 'txnavy')
    for a, cols in ((M - 9.5, ('mzsky', 'txwhite', 'mzred', 'mzorange', 'mzyellow', 'mzsky')), (M - 5., ('mzyellow', 'mzorange', 'txgreen', 'txwhite', 'mzred', 'mzblue')), (M - .5, None), (M + 4., ('mzblue', 'mzsky', 'mzorange', 'mzsky', 'mzred', 'mzyellow')), (M + 8.5, ('txwhite', 'mzblue', 'mzyellow', 'mzred', 'mzsky', 'txgreen'))):       # five curved concrete benches with mosaic tops; the middle one has lost its tiles
        y = L.y(a); n = 6; R = 2.6
        for k in range(n):
            t0, t1 = (-.42 + .84 * k / n), (-.42 + .84 * (k + 1) / n); q = [(a + r * math.sin(t), .3 + r * math.cos(t) - R) for r, t in ((R - .3, t0), (R - .3, t1), (R + .3, t1), (R + .3, t0))]
            b.extrude([L.at(*p) for p in q], y + .28, y + .45, 'txbase', 'txbase'); g_ = lambda r0, r1, h, m: L.quad([(p[0], h, p[1]) for p in [(a + r * math.sin(t), .3 + r * math.cos(t) - R) for r, t in ((r0, t0), (r0, t1), (r1, t1), (r1, t0))]], (0, 1, 0), m); cols and (g_(R - .26, R + .26, y + .465, 'mzblue'), g_(R - .2, R + .2, y + .48, 'mzyellow')); i = [(a + r * math.sin(t), .3 + r * math.cos(t) - R) for r, t in ((R - .17, t0), (R - .17, t1), (R + .17, t1), (R + .17, t0))]; cols and L.quad([(p[0], y + .495, p[1]) for p in i], (0, 1, 0), cols[k % 6])
        for t in (-.24, .24): L.box(a + R * math.sin(t), y - .1, .3 + R * math.cos(t) - R, .3, .4, .45, 'txbase')
mat('mzyellow', lin('#dba63a'), .4, 'none', 3.); mat('mzred', lin('#c04a35'), .4, 'none', 3.); mat('mzblue', lin('#2b4aa8'), .4, 'none', 3.); mat('mzsky', lin('#86b4cf'), .4, 'none', 3.); mat('mzorange', lin('#e07f35'), .4, 'none', 3.)
def ring(b, c, u, v, r, t, m):
    n = 9; P = [tuple(c[i] + r * (math.cos(2 * math.pi * k / n) * u[i] + math.sin(2 * math.pi * k / n) * v[i]) for i in range(3)) for k in range(n)]; [b.bar(P[k], P[(k + 1) % n], t, m, 3) for k in range(n)]
def nine(b):
    L, A, B = street(b, (293.1, 393.02), (343.22, 392.75), (271.7, 392.28), (363.65, 393.75), (274.3, 358.6), '900 East', '875 E. 400 S.', ('DAYBREAK PARKWAY', 'UNIVERSITY MEDICAL'))
    # "The Place Between": chairs and bicycle wheels hung high between steel posts
    M = L.L / 2 - 2.5; y = L.y(M); X = 'txart'; Q = [(M - 1.6, .1), (M - .5, .5), (M + .7, -.3), (M + 1.7, .3)]
    for (a, c), h in zip(Q, (5.3, 6.1, 5.6, 5.9)): b.bar(L.pt(a, y - .3, c), L.pt(a, y + h, c), .09, X, 6 if not b.lod else 4)
    if b.lod: L.box(M, y + 3.0, .1, 3.2, 2.4, .1, X); return
    for h in (2.75, 3.6, 4.5, 5.2): b.bar(L.pt(M - 2.2, y + h, .1), L.pt(M + 2.2, y + h, .15), .045, X)
    import random; R = random.Random(5); t, n = (L.t[0], 0, L.t[1]), (L.n[0], 0, L.n[1])
    for k in range(15): ring(b, L.pt(M - 1.9 + 3.8 * R.random(), y + 2.8 + 2.3 * R.random(), -.35 + .8 * R.random()), t if R.random() < .7 else n, (0, 1, 0), .33, .014, X)
    for a, h in ((M - 1.7, 5.0), (M - 1.2, 4.1), (M + .6, 4.7), (M + 1.4, 3.2)):                                # chairs
        L.box(a, y + h, .1, .42, .05, .42, X, None, True); [b.bar(L.pt(a + i, y + h - .42, .1 + j), L.pt(a + i, y + h + (.5 if i < 0 else 0), .1 + j), .015, X, 3) for i in (-.19, .19) for j in (-.19, .19)]; [b.bar(L.pt(a - .19, y + h + g, -.09), L.pt(a - .19, y + h + g, .29), .015, X, 3) for g in (.2, .35, .5)]
SLC2 = (('txblue', 'SALT LAKE CENTRAL'), ('txlgreen', 'SALT LAKE AIRPORT')); SOU2 = (('txblue', 'DRAPER TOWN CTR'), ('txlgreen', 'W VALLEY CENTRAL')); mat('txlgreen', lin('#2f9a48'), .5, 'none', 3.); mat('txrail', lin('#33403f'), .45, 'none', 3.); mat('txbronze', lin('#5a5340'), .4, 'none', 3., metal=.6)
def seats(L, *P):
    if not L.b.lod: [L.box(a, L.y(a, c) - .1, c, 1.5, .62, .5, 'txgranite', 'txgranite') for a, c in P]          # the low stone seats beside the shelters
def temple(b):
    L, A, B = street(b, (-2118.37, -572.04), (-2068.43, -571.74), (-2138.9, -573.27), (-2046.63, -570.7), (-2135.8, -2051.7), 'Temple Square', '155 W. S. Temple', (SLC2, SOU2), (-1, 1), 'txrail', 'txdark', (SOU2, SLC2)); seats(L, (8.7, .5), (L.L - 8.7, -.5))
def city_center(b):
    L, A, B = street(b, (-1779.35, -429.95), (-1779.3, -379.85), (-1778.35, -450.1), (-1780.4, -358.8), (-446.4, -361.0), 'City Center', '55 S. Main St.', (SLC2, SOU2), (-1, 1), 'txrail', far=(SOU2, SLC2)); seats(L, (8.7, .5), (L.L - 8.7, -.5))
def gallivan(b):
    L, A, B = street(b, (-1779.35, 54.25), (-1779.25, 104.35), (-1778.0, 33.6), (-1780.6, 125.5), (25.8, 133.7), 'Gallivan Plaza', '255 S. Main St.', (SOU2, SLC2), (0, 1), 'txrail'); seats(L, (8.9, .5), (L.L - 8.9, -.5))
def courthouse(b):
    S3, N3 = (SOU2[0], ('txred', 'DAYBREAK PKWY'), SOU2[1]), SLC2 + (('txred', 'UNIV. MEDICAL'),)
    L, A, B = street(b, (-1778.75, 535.65), (-1778.7, 585.55), (-1777.5, 515.3), (-1780.3, 607.2), (518.5, 602.8), 'Courthouse', '450 S. Main St.', (N3, S3), (-1, 1), 'txrail', far=(S3, N3)); seats(L, (-8.6, 1.2), (8.6, .6), (L.L - 8.6, -.6))
    # two of the bronze pieces on the platform: a flower pot with a branch, a small clock tower on a three-cornered plinth
    M = L.L / 2; a, c = M + 2.6, .5; x, z = L.at(a, c); y = L.y(a, c); b.lathe(x, z, [(.27, y), (.42, y + .72), (.47, y + .72), (.47, y + .84), (.0, y + .82)], 'txbronze', 10)
    if b.lod: return
    [b.bar((x, y + .8, z), (x + i, y + h, z + j), .018, 'txbronze', 3) for i, j, h in ((.05, .02, 1.7), (.25, .1, 1.45), (-.2, .12, 1.4), (-.05, -.2, 1.55))]
    a = M - 2.2; y = L.y(a, -.3); P = [L.at(a + .62 * math.cos(k * 2 * math.pi / 3), -.3 + .62 * math.sin(k * 2 * math.pi / 3)) for k in range(3)]; b.extrude(P, y, y + .8, 'txbronze', 'txbronze'); L.box(a, y + .8, -.3, .34, .22, .34, 'txbronze'); x, z = L.at(a, -.3); b.lathe(x, z, [(.24, y + 1.02), (.08, y + 1.32), (.05, y + 1.5), (.0, y + 1.66)], 'txbronze', 4)
# ---- the University line. Commons: "Northeast / Northwest / Southeast / Southwest at Stadium station in Salt Lake City, Aug 17", "Northeast at passenger shelter at Stadium station in Salt Lake City, Aug 17" (An Errant Knight, CC BY-SA 4.0), "Stadium Station UTA Trax, October 15, 2023";
# "USouthCampusTRAXstation" (Griffinofwales, CC BY-SA 3.0); "TRAX Red Line to Daybreak at Fort Douglas Station" (vxla, CC BY 2.0), "Mario Capecchi Dr (The University of Utah) - panoramio" (zensan, CC BY 3.0), "Salt Lake City, Utah (2021) - 130 / 132" (Another Believer, CC BY-SA 4.0),
# "Marriott Honors Center / Community" (KOneill, CC BY-SA 4.0); "Red line Trax at University Medical Center / II" (Garrett, CC BY 2.0)
RED = ('DAYBREAK PARKWAY', 'UNIVERSITY MEDICAL'); mat('txsculpt', lin('#4a382d'), .5, 'none', 3., metal=.4)
def sides(b, name, addr, P, tick, rail, col):
    """A station with a platform on either side of the tracks. P: per platform the centres of its two long shelters, the side of c without a track, its high blocks (place, end -1 or 1), what the boards say at the low and the high end."""
    b.m = 'txdark'; b.small = .4; b.floodf = lambda x, y, z, n: .25; out = []
    for p, q, away, blocks, near, far in P:
        L = Loc(b, p, q); L.col = col; out.append(L); shelter(L, 0., name, addr, near, tick[0], seat=-away, far=far); shelter(L, L.L, name, addr, near, tick[1], seat=-away, far=far)
        for c, e in blocks: A, C = L.rel(c); highblock(L, A, C, e, 0, 0, rail, away, True)
        for a, s in ((-10.2, 1), (L.L + 10.2, -1)): lamp(L, a, away * .9); tidy(L, a + s * .9, away * 1.2)
        board(L, L.L / 2, away * .9, name, addr)
    return out
def stadium(b):
    W, E = sides(b, 'Stadium', '1349 E. 500 S.', [((1495.55, 476.3), (1495.5, 522.75), 1, [((1496.35, 548.6), 1)], (RED[0], None), (None, RED[0])), ((1507.4, 476.3), (1507.4, 522.75), -1, [((1506.6, 450.45), -1)], (None, RED[1]), (RED[1], None))], (-1, 1), 'txblack', 'txcol')
    # the raised strip between the tracks with its black posts and two yellow bars
    z0, z1 = 450.1, 546.; n = 36 if not b.lod else 8; Z = [z0 + (z1 - z0) * k / n for k in range(n + 1)]; x = 1501.5; Y = [G(x, z) for z in Z]
    for (a, h), (c, k) in zip(zip(Z, Y), zip(Z[1:], Y[1:])):
        b.quad([(x - .42, h + .17, a), (x + .42, h + .17, a), (x + .42, k + .17, c), (x - .42, k + .17, c)], (0, 1, 0), 'txslab')
        for s in (-1, 1): b.quad([(x + s * .42, h - .3, a), (x + s * .42, k - .3, c), (x + s * .42, k + .17, c), (x + s * .42, h + .17, a)], (s, 0, 0), 'txslab')
        if b.lod: b.quad([(x, h + .55, a), (x, k + .55, c), (x, k + .85, c), (x, h + .85, a)], (1, 0, 0), 'txyel')
        else: [b.bar((x, h + u, a), (x, k + u, c), .02, 'txyel', 3) for u in (.52, .85)]
    if not b.lod: [b.box(x, h + .1, z, .13, .95, .13, 'txblack') for z, h in zip(Z, Y)]
def south_campus(b):
    L, A, B = street(b, (2544., 447.1), (2585.25, 418.9), (2525.85, 458.65), (2602.05, 408.3), ((2519.2, 464.2), (2608.9, 402.9)), 'University South Campus', '', RED, (0, 1), 'txblack', 'txdark', RED[::-1], True)
    c = B - 4.3; y = L.y(c); L.box(c, y - .2, .75, 2.2, .65, 1.3, 'txslab', 'txblack')                          # the low planter before the high block
    # two dark bronze pieces of standing loops, seen from across the street only: size from the lidar, the turns approximate
    for p, F in (((2559.3, 436.7), ((-.45, .1), (.45, -.1))), ((2568.5, 430.4), ((0., 0.),))):
        a, c = L.rel(p); y = L.y(a, c)
        for i, (da, dc) in enumerate(F):
            for h, r, ry, t in ((.52, .2, .52, .35), (1.5, .24, .46, -.4)):
                n = 10 if not b.lod else 5; X = [L.pt(a + da + r * math.sin(k * 2 * math.pi / n) * math.cos(t + i), y + h + ry * math.cos(k * 2 * math.pi / n), c + dc + r * math.sin(k * 2 * math.pi / n) * math.sin(t + i)) for k in range(n)]; [b.bar(X[k], X[(k + 1) % n], .065, 'txsculpt', 4 if not b.lod else 3) for k in range(n)]
def fort_douglas(b): street(b, (2805.08, -47.68), (2823.65, -1.15), (2798.25, -66.88), (2830.98, 19.2), ((2798.05, -63.05), (2829.6, 16.4)), 'Fort Douglas', '', RED[::-1], (0, 0), 'txblack', 'txdark', RED)
def medical(b):
    sides(b, 'University Medical Center', '', [((2605.9, -608.3), (2634.9, -571.9), 1, [((2590.2, -629.), -1), ((2651.5, -552.15), 1)], (None, None), (None, None)), ((2614.9, -615.57), (2643.97, -579.15), -1, [((2598.2, -635.45), -1), ((2659.65, -558.55), 1)], (None, RED[0]), (None, None))], (-1, 0), 'txblack', 'txdark')
def slab_(a, c, w=3.6): d = math.dist(a, c); n = ((a[1] - c[1]) / d * w / 2, (c[0] - a[0]) / d * w / 2); return [(a[0] - n[0], a[1] - n[1]), (c[0] - n[0], c[1] - n[1]), (c[0] + n[0], c[1] + n[1]), (a[0] + n[0], a[1] + n[1])]
def stop(id, name, fn, a, c, skip, w=5., outline=None):
    """The entry of a station whose axis runs from a to c (its outermost pieces)."""
    P = [(a[0] + (c[0] - a[0]) * k / 4, a[1] + (c[1] - a[1]) * k / 4) for k in range(5)]; g = min(G(*p) for p in P); m = P[2]; d = math.dist(a, c); n = ((a[1] - c[1]) / d * w / 2, (c[0] - a[0]) / d * w / 2)
    return dict(id=id, name=name, at=(round(m[0], 1), round(m[1], 1)), ground=1291 + g, fn=lifted(fn, g), flood=(1., .9, .75), refs=[(*p, 1291 + G(*p)) for p in P], skip=skip, outline=outline or [(a[0] - n[0], a[1] - n[1]), (c[0] - n[0], c[1] - n[1]), (c[0] + n[0], c[1] + n[1]), (a[0] + n[0], a[1] + n[1])])
LANDMARKS = [
    stop('trax_library', 'Library station', library, (-1277., 395.), (-1163., 395.), [1382419007, 1382419008, 1382419164, 1382419165]),
    stop('trax_trolley', 'Trolley station', trolley, (-313., 392.1), (-200., 392.1), [1382419009, 1382419010, 1382419166, 1382419167]),
    stop('trax_900_east', '900 East station', nine, (261., 392.9), (374., 392.9), [1382419011, 1382419012, 1382419168, 1382419169]),
    stop('trax_temple_square', 'Temple Square station', temple, (-2150., -572.6), (-2036., -571.2), [1382419017, 1382419018, 1382419143, 1382419144]),
    stop('trax_city_center', 'City Center station', city_center, (-1779.4, -462.), (-1779.4, -347.), [1382419015, 1382419016, 1382419141, 1382419142]),
    stop('trax_gallivan', 'Gallivan Plaza station', gallivan, (-1779.3, 22.), (-1779.3, 137.), [1216304884, 1216304885, 1382419139, 1382419140]),
    stop('trax_courthouse', 'Courthouse station', courthouse, (-1778.8, 503.), (-1778.8, 619.), [1382419005, 1382419006, 1382419137, 1382419138]),
    stop('trax_stadium', 'Stadium station', stadium, (1501.5, 447.), (1501.5, 552.), [506131234, 506131247, 506131267, 506131284, 1230180181, 1230180182], outline=[rect(1493.4, 467., 1497.6, 551.2), rect(1505.2, 447.8, 1509.5, 532.)]),
    stop('trax_south_campus', 'University South Campus station', south_campus, (2517., 465.4), (2611., 401.6), [1229701168, 1551438287, 1230187069, 1230187070], 4.4),
    stop('trax_fort_douglas', 'Fort Douglas station', fort_douglas, (2794.4, -74.), (2834.4, 28.), [1382419013, 1382419014, 1382419172, 1382419173]),
    stop('trax_medical_center', 'University Medical Center station', medical, (2592.5, -634.), (2657.5, -553.), [563549628, 563550122, 563550445, 563550862, 1382419174, 1382419175, 1382419176, 1382419177], outline=[slab_((2588.6, -631.), (2653.1, -550.2)), slab_((2596.6, -637.5), (2661.2, -556.5))])]
