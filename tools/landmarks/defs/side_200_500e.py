# Side streets and churches between 200 and 500 East, and two places on 100 South farther east.
# Plan: OSM set right by the lidar's edges; heights and roofs: lidar. Faces: docs/observed_shops.md sections 10 and 11 with their films and the freely licensed photographs
# on Wikimedia Commons named there (looked at on the page only, nothing kept); St Mark also after the measured drawings of the Historic American Buildings Survey (UT-41, public domain).
# A face that no picture shows is a plain wall.
import kit
from kit import *
from defs.apartments import cheek, flat, bars
from defs.trolley_north import wn, grid, units, lim, ell, arcs, clawn, G, osm, Home
from defs.south4th_east import S, E, Wd, N, coping, one, wallpq, LM, DK, PL, RM
from defs.south4th_mid import *           # hx, dull, bk, pl, down, balc and its small paints

WH = dict(frame=(.56, .56, .54), glass=(.20, .24, .26), mirror=.2, lit=.35, cool=.05, blinds=.5); BL = {**WH, 'frame': (.04, .045, .06)}; CH = dict(frame=(.40, .37, .30), glass=(.10, .12, .17), mirror=.16, lit=.35, cool=.05, blinds=0.); SH = {**RM, 'lit': .7}; NO = dict(frame=(.05, .05, .055), glass=(.10, .12, .13), mirror=.24, lit=.08, cool=.4, blinds=0.)
mat('s7lmp', (.36, .33, .27), .5, 'none', 2.); kit.GLOW.add('s7lmp')      # lamp glass: white by day, lit at night
mat('s7gls', (.035, .045, .065), .2, 'none', 2.); mat('s7blk', (.018, .018, .019), .5, 'none', 2.); pl('s7crm', '#e8e0c8'); pl('s7wht', '#ecebe6'); pl('s7con', '#a9a7a1', .5)

def aw(w, u, y, W, H, o, m, arch=3, px=2, py=3, trim=None, g=.18, st=CH, depth=.18):
    """A window with an arched head (1 round, 2 flat arch, 3 pointed) and a flat stone frame."""
    w.face(u - W / 2, u + W / 2, y, y + H, o, m, Pat(W, H, 0, W, 0, H, depth, arch, px, py, **st), 1, 1)
    if trim and not w.s.lod: h = Hole(u, y, W, H, arch); q, r = h.ring(6), h.ring(6, g); w.band(q[1:] + q[:1], r[1:] + r[:1], o + .03, trim)
def rose(w, u, y, r, o, trim, m='s7gls', n=12):
    k = 6 if w.s.lod else n; w.poly(ell(u, y, r, r, k), o + .02, m)
    if w.s.lod: return
    w.band(ell(u, y, r, r, k), ell(u, y, r * 1.22, r * 1.22, k), o + .05, trim, closed=True)
def tracery(w, u, y, r, o, m):
    if not w.s.lod: w.band(ell(u, y, r * .22, r * .22, 8), ell(u, y, r * .34, r * .34, 8), o + .06, m, closed=True); [w.quad([(u + r * (.34 * math.cos(a) + .05 * math.sin(a)), y + r * (.34 * math.sin(a) - .05 * math.cos(a)), o + .06), (u + r * (math.cos(a) + .05 * math.sin(a)), y + r * (math.sin(a) - .05 * math.cos(a)), o + .06), (u + r * (math.cos(a) - .05 * math.sin(a)), y + r * (math.sin(a) + .05 * math.cos(a)), o + .06), (u + r * (.34 * math.cos(a) - .05 * math.sin(a)), y + r * (.34 * math.sin(a) + .05 * math.cos(a)), o + .06)], w.N(), m) for a in [k * math.pi / 4 for k in range(8)]]
def gwall(w, u0, u1, y0, ye, yr, m, cap, t=.5, c=None, k=.26):
    """A gable wall that stands up over the roof behind it, with a stone coping."""
    c = (u0 + u1) / 2 if c is None else c; w.poly([(u0, y0), (u1, y0), (u1, ye), (c, yr), (u0, ye)], 0, m)
    for a, b_, ya, yb, s in ((u0, c, ye, yr, -1), (c, u1, yr, ye, 1)):
        n = w.N(s * (yr - ye), abs(b_ - a), 0); w.quad([(a, ya, .07), (b_, yb, .07), (b_, yb, -t), (a, ya, -t)], n, cap); w.quad([(a, ya - k, .07), (b_, yb - k, .07), (b_, yb, .07), (a, ya, .07)], w.N(), cap)
        if not w.s.lod: w.quad([(b_, yb - .8, -t), (a, ya - .8, -t), (a, ya, -t), (b_, yb, -t)], w.N(0, 0, -1), m)
def cross(b, x, y, z, h, m, ax='x', t=.1):
    if b.lod: return b.box(x, y, z, t * 1.6, h, t * 1.6, m)
    b.box(x, y, z, t, h, t, m); k = h * .56; b.box(x, y + h * .62, z, *((k, t, t) if ax == 'x' else (t, t, k)), m, bottom=True)
def sqdome(b, x, z, prof, m):
    """A dome over a square: rings of half width and height."""
    P = prof[::2] + ([prof[-1]] if len(prof) % 2 == 0 else []) if b.lod else prof
    for (r, y), (q, v) in zip(P[:-1], P[1:]): b.frustum(rect(x - r, z - r, x + r, z + r), y, rect(x - q, z - q, x + q, z + q), v, m)
    b.top(rect(x - P[-1][0], z - P[-1][0], x + P[-1][0], z + P[-1][0]), P[-1][1], m)
def box4(b, P, y0, y1, m, top=None, y=None):
    for w in b.walls(P): w.face(0, w.L, y0, y1, 0, m)
    if top: b.top(P, y1 - .3 if y is None else y, top)
def fire(w, u, ys, W=2.6, d=1.0):
    """Iron fire stairs: landings and slanting flights."""
    if w.s.lod: return
    for i, y in enumerate(ys):
        w.box(u - W / 2, u + W / 2, y - .08, y, .02, d, 's7blk', always=True); bars(w, [(u - W / 2, .05), (u - W / 2, d), (u + W / 2, d), (u + W / 2, .05)], y, .95, 's7blk', .3, .016)
        if i: k = .8 * (1 if i % 2 else -1); [w.s.bar(w.p(u - k, ys[i - 1], o), w.p(u + k, y, o), .035, 's7blk') for o in (.35, .9)]

def basket(w, u, y, o):
    """A hanging basket: leaves below, some blossom on top."""
    p = w.p(u, 0, o); w.s.lathe(p[0], p[2], [(.06, y), (.27, y + .2), (.25, y + .38)], 's7hed', 6); w.s.lathe(p[0], p[2], [(.25, y + .38), (.17, y + .52), (.03, y + .56)], 's7flo', 6)

# ================================================================ Gourmandise, 250 South 300 East
mat('s7red', hx('#d2283a', .6), .8, 'plaster', 2., grime=.1); mat('s7hed', (.018, .045, .012), .95, 'plaster', 1.2, grime=.5); mat('s7flo', (.20, .045, .09), .9, 'plaster', .6, grime=.6)
def stripes(w, u0, u1, y0, y1, d):
    if w.s.lod: return clawn(w, u0, u1, y0, y1, d, 's5grey')
    n = max(4, round((u1 - u0) / .32)); k = (u1 - u0) / n
    for i in range(n): w.quad([(u0 + k * i, y0, d), (u0 + k * (i + 1), y0, d), (u0 + k * (i + 1), y1, .02), (u0 + k * i, y1, .02)], w.N(0, d, y1 - y0), 's7wht' if i % 2 else 's7blk')
    for u, e in ((u0, -1), (u1, 1)): w.s.tri([w.p(u, y0, .02), w.p(u, y0, d), w.p(u, y1, .02)], w.N(e, 0, 0), 's7blk')
def gourmandise(b):
    far = b.lod; X0, X1, Z0, ZM, Z1 = -1124.6, -1093.4, 31.6, 38.2, 47.4; b.top(rect(X0, Z0, X1 - 1.2, ZM), 4.1, 'roofwhite'); b.top(rect(X0, ZM, X1, Z1), 4.4, 'roofwhite')
    e, d, s = E(b, ZM, Z1, X1), E(b, Z0, ZM, X1 - 1.2), S(b, X0, X1, Z1); e.face(0, e.L, -.6, 5.0, 0, 's7wht'); s.face(0, s.L, -1.6, 5.0, 0, 's7wht'); d.face(0, d.L, -.6, 4.5, 0, 's7blk'); N(b, X0, X1 - 1.2, Z0).face(0, X1 - 1.2 - X0, -.8, 4.5, 0, 's7wht'); w = Wd(b, Z0, Z1, X0); w.face(0, w.L, -1.8, 4.6, 0, 's7wht'); cheek(e, e.L, -.6, 5.0, -1.2, 0, 1, 's7wht'); [q.box(0, q.L, 4.92, 5.08, -.25, .08, 's7blk', always=True) for q in (e, s)]
    # front: windows behind the terrace, the big script, the striped awnings and the entrance beside it
    one(e, .8, 8.4, .8, 2.7, .03, 's7wht', 5, 1, SH); one(d, .6, 2.6, .05, 2.5, .03, 's7blk', 2, 1, SH); one(d, 3.2, 6.2, .8, 2.5, .03, 's7blk', 3, 1, SH); stripes(d, .15, 6.4, 2.95, 4.1, .75)
    if far: e.face(1.2, 7., 3.7, 4.3, .03, 's7blk')
    else: e.text('Gourmandise', 4.6, 3.6, .86, .03, .1, 's7blk', 'Segoe Script', 'bold')
    # terrace: black frame, red sails with a hanging edge, hedge in planters
    D = 4.7
    for a, c in ((.2, 3.9), (4.3, 9.0), (9.6, 15.6)):
        z = 0 if a < 9.5 else -1.2; e.quad([(a, 2.75, D), (c, 2.75, D), (c, 3.0, .1), (a, 3.0, .1)], (0, 1, 0), 's7red'); e.quad([(c, 2.74, D), (a, 2.74, D), (a, 2.99, .1), (c, 2.99, .1)], (0, -1, 0), 's7red', ao=.7); e.quad([(a, 2.45, D), (c, 2.45, D), (c, 2.8, D), (a, 2.8, D)], e.N(), 's7red')
    e.box(-.1, 15.8, 2.8, 2.92, D - .06, D + .06, 's7blk', always=True)
    for u in (0, 4.1, 9.2, 15.7): e.box(u - .06, u + .06, -.6, 2.85, D - .06, D + .06, 's7blk')
    for a, c in ((-.1, 9.2), (11.4, 15.9)): e.box(a, c, -.6, .35, D - .1, D + .8, 's7blk', always=True, bottom=False); e.box(a + .06, c - .06, .35, 1.25, D - .04, D + .74, 's7hed', always=True, bottom=False)
    if not far: [basket(e, u, 1.65, D) for u in (1.6, 4.1, 6.8, 9.2, 13.)]; units(b, [(-1099., 43.6, 2.2, 1.6, 1.), (-1106., 36., 1.8, 1.8, .8), (-1116., 40., 2.4, 1.6, 1.), (-1111., 45., 1.6, 1.2, .8)], 4.4)
    # long side to the car park: a row of small square windows, the white wing far back with its awning and letter
    grid(s, 8.6, 30.8, 0, 4.7, [10. + 2.1 * k for k in range(10)], [1.5], 1.15, 1.25, 's7wht', .01, 1, py=2, **{k: v for k, v in WH.items()}); s.box(1.2, 7.6, -1.6, 4.4, 0, 1.0, 's7wht', always=True, bottom=False); q = S(b, X0 + 1.2, X0 + 7.6, Z1 + 1.); stripes(q, .5, 5.9, 2.4, 3.3, .8)
    if not far: q.text('g', 5.4, 3.35, .8, .02, .06, 's7blk', 'Segoe Script', 'bold')

# ================================================================ Salt & Olive, 270 South 300 East
bk('s7so', '#96604f', '#85523f'); pl('s7an', '#3e4146', .55); pl('s7rst', '#6b4030', .5)
def saltolive(b):
    far = b.lod; X0, X1, Z0, Z1 = -1123.4, -1075.2, 83.4, 99.; k = 3 if far else 8; A = [(Z0 + (Z1 - Z0) * i / k, 4.2 + 1.25 * (1 - (2 * i / k - 1) ** 2)) for i in range(k + 1)]
    for (z, y), (q, v) in zip(A[:-1], A[1:]): b.quad([(X0, y, z), (X1 - .3, y, z), (X1 - .3, v, q), (X0, v, q)], (0, (q - z), -(v - y)), 'tnroof')
    e = E(b, Z0, Z1, X1); L = e.L; e.poly([(0, -.6), (L, -.6)] + [(L - (z - Z0), y + .15) for z, y in A][::1], 0, 's7so'); w = Wd(b, Z0, Z1, X0); w.poly([(0, -1.), (L, -1.)] + [(z - Z0, y) for z, y in A][::-1], 0, 's7so'); [q.face(0, q.L, -1., 4.25, 0, 's7so') for q in (S(b, X0, X1, Z1), N(b, X0, X1, Z0))]
    # over the whole width the deep canopy on brackets
    e.box(-.1, L + .1, 3.05, 4.35, 0, 1.45, 's7an', always=True)
    e.face(.7, 4.6, .1, 2.8, .03, 's7an'); one(e, 6.2, 9.4, .05, 2.9, .03, 's7blk', 4, 3, SH); one(e, 11., 14.4, .05, 2.9, .03, 's5grey', 4, 5, SH)
    if far: return e.face(6., 13., 3.4, 4., 1.47, 's5txt')
    e.text('SALT & OLIVE', 9.6, 3.36, .74, 1.45, 1.58, 's5txt', 'Arial', 'bold'); e.text('270', 7.8, 2.45, .22, .05, .07, 's5txt', 'Arial', 'bold')
    for u in (1., 5.3, 10.2, 15.): b.bar(e.p(u, 2.0, .03), e.p(u, 3.05, 1.25), .05, 's7rst'); b.bar(e.p(u, 2.95, .03), e.p(u, 2.95, 1.35), .05, 's7rst'); b.bar(e.p(u, 1.9, .05), e.p(u, 3., .05), .05, 's7rst')
    units(b, [(-1084., 91.6, 1.6, 1.6, .9), (-1096., 91., 1.6, 1.6, 1.4), (-1107., 91., 1.6, 1.6, 1.4)], 5.1)

# ================================================================ 202 to 208 East 500 South: Fountain Records, Baby's Bagels, Taco Taco
bk('s7ft', '#a5745a', '#8a6250', .5, var=.5); bk('s7fr', '#8f5a4c', '#7b4a3e', .5); bk('s7bp', '#e8a48c', '#dd9880', .56, js=.06, var=.2, grime=.1); mat('s7hp', hx('#e0409c', .6), .7, 'none', 2.); mat('s7gal', hx('#17223c', .7), .6, 'none', 2.); mat('s7ga2', hx('#2f8fb4', .5), .6, 'none', 2.); mat('s7ga3', hx('#7a3f86', .5), .6, 'none', 2.); bk('s7tt', '#6b3d34', '#5b332c', .5); pl('s7tq', '#3aa6a0', .55); pl('s7tg', '#8d8a86', .5); mat('s7cre', hx('#efe2bf', .62), .6, 'none', 2.)
def fountain(b):
    far = b.lod; X0, X1, Z0, Z1 = -1276.2, -1264.3, 653.6, 672.4; ZU = 654.8; H = 10.9; U = rect(X0, ZU, X1, Z1); b.top(U, 10.2, 'roofwhite'); n, w = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0); v = N(b, X0, X1, ZU); L = n.L
    v.face(0, L, 4.3, H, 0, 's7ft'); wu = Wd(b, ZU, Z1, X0); wu.face(0, wu.L, 4.0, H, 0, 's7ft'); w.face(0, w.L, -.6, 4.0, 0, 's7fr'); w.face(0, ZU - Z0, 4.0, 4.35, 0, 's7fr'); [q.face(0, q.L, -.6, H - .3, 0, 's7ft') for q in (S(b, X0, X1, Z1), E(b, ZU, Z1, X1))]; e = E(b, Z0, ZU, X1); e.face(0, e.L, -.6, 4.35, 0, 's7bp'); b.top(rect(X0, Z0, X1, ZU), 4.35, 's7blk')
    [q.box(-.15 if q is wu else -.1, q.L + .1, H - .25, H + .02, 0, .3, 's7blk', always=True) for q in (v, wu)]
    [one(v, u - W / 2, u + W / 2, y, y + 1.6, .02, 's7ft', 2 if W > 1.2 else 1, 1, BL) for u, W in ((2.2, 1.6), (5.8, 1.1), (9.4, 1.6)) for y in (5.4, 8.3)]; [one(wu, u - W / 2, u + W / 2, y, y + 1.6, .02, 's7ft', 2 if W > 1.2 else 1, 1, BL) for u, W in ((2.2, 1.6), (6.2, 1.6), (10.4, 1.6), (14.6, 1.6)) for y in (5.4, 8.3)]
    # Baby's Bagels: the whole shop front in salmon pink, its script straight on the wall
    c = 10.4; n.face(0, c, -.6, 4.35, 0, 's7bp'); n.face(c, L, -.6, 4.35, 0, 's7fr'); n.box(0, c, 4.25, 4.42, 0, .06, 's7blk', always=True)
    [n.box(a, d, -.6, 2.9, 0, .22, 's7bp', always=True, bottom=False) for a, d in ((-.05, .5), (3.0, 3.5), (4.55, 5.0), (9.55, 10.4))]
    one(n, .7, 2.8, .85, 2.75, .03, 's7bp', 2, 1, {**SH, 'frame': (.018, .018, .02)}); one(n, 3.6, 4.5, .03, 2.75, .03, 's7bp', 1, 2, DK); one(n, 5.1, 6.1, .03, 2.75, .03, 's7bp', 1, 2, DK); one(n, 6.4, 9.4, .75, 2.9, .03, 's7bp', 2, 2, {**SH, 'frame': (.018, .018, .02)})
    if far: n.face(2., 8.6, 3.2, 3.8, .03, 's7hp')
    else:
        n.text("Baby's Bagels", 5.2, 3.12, .92, .02, .05, 's7hp', 'Segoe Script', 'bold'); [n.disc(u, 3.5, .2, .02, .05, 's7hp', 8) for u in (1.3, 9.2)]; n.text('204', 5.6, 2.5, .2, .03, .06, 's5txt', 'Arial', 'bold')
        for u in (1.2, 3.8, 6.6, 9.): b.bar(n.p(u, 4.2, .05), n.p(u, 4.5, .55), .02, 's7bp'); p = n.p(u, 4.35, .6); b.lathe(p[0], p[2], [(.16, 4.25), (.03, 4.45)], 's7bp', 6, flat=True)
        n.box(1., 2.6, -.4, .35, .3, .8, 's7rst'); n.box(6.6, 9.2, -.4, .35, .3, .8, 's7rst')
    # the corner board with its letters, and Fountain Records along 200 East
    B = 's7gal'; n.box(c + .15, L + .02, 1.0, 4.2, 0, .07, B, always=True); w.box(-.07, .62, 1.0, 4.2, 0, .07, B, always=True); w.box(.75, 6.6, 3.1, 4.15, 0, .08, B, always=True); one(w, .95, 2.6, .85, 3.05, .03, 's7fr', 2, 2, SH); one(w, 3.0, 6.4, .85, 3.05, .03, 's7fr', 2, 2, SH); w.box(.8, 6.5, .7, .85, 0, .12, 's7fr')
    if far: w.face(1.2, 6.2, 3.35, 3.9, .1, 's7cre')
    else: w.text('FOUNTAIN', 3.7, 3.3, .72, .08, .12, 's7cre', 'Arial', 'bold'); [q.text(ch, u, 3.7 - .36 * i, .3, .07, .1, 's5txt', 'DejaVu Sans', 'bold') for q, u in ((w, .28), (n, c + .8)) for i, ch in enumerate('records')]; w.box(.9, 2.9, -.5, .4, .5, 1.1, 's7rst')
    # the painted night sky behind a low brick wall, under an iron pergola
    w.face(8.0, 16.4, 1.0, 3.6, .03, B)
    if not far: [w.poly(ell(u, y, a, c_, 9, t), .04 + .002 * i, m) for i, (u, y, a, c_, t, m) in enumerate(((9.4, 2.4, .8, .7, .2, 's7ga2'), (11.2, 1.9, 1.0, .5, .5, 's7ga3'), (12.7, 2.7, .9, .6, .1, 's7ga2'), (14.6, 2.2, 1.1, .7, .3, 's7ga3'), (15.5, 2.9, .5, .4, 0, 's7ga2')))]; [w.box(u - .05, u + .05, 3.6, 3.7, 0, 1.7, 's7blk') for u in (8.2, 10.2, 12.2, 14.2, 16.2)]; w.box(8., 16.4, 3.55, 3.7, 1.6, 1.7, 's7blk')
    w.box(8.0, 16.4, -.6, .95, 0, .4, 's7fr', always=True, bottom=False)
    # Taco Taco, the dark red neighbour
    a0, a1, z0, z1 = X1, -1254.2, 653.9, 674.6; b.top(rect(a0, z0, a1, z1), 4.4, 'roofwhite'); t = N(b, a0, a1, z0); [q.face(0, q.L, -.6, 4.6, 0, 's7tt') for q in (E(b, z0, z1, a1), S(b, a0, a1, z1))]; W_ = Wd(b, Z1, z1, a0); W_.face(0, W_.L, -.6, 4.6, 0, 's7tt'); t.face(0, t.L, -.6, 3.9, 0, 's7tt'); t.box(0, t.L, 3.9, 4.9, -.3, .03, 's7tg', always=True)
    TQ_ = {**SH, 'frame': (.05, .22, .21)}; one(t, .8, 4.0, .7, 2.7, .03, 's7tt', 3, 1, TQ_); one(t, 4.6, 5.7, .03, 2.7, .03, 's7tt', 1, 2, TQ_); one(t, 6.3, 9.3, .7, 2.7, .03, 's7tt', 3, 1, TQ_)
    if far: t.face(2.4, 7.8, 3.1, 3.6, .03, 's5txt')
    else: t.text('TACO TACO', 5.16, 3.06, .56, .02, .04, 's7tq', 'Arial', 'bold'); t.text('TACO TACO', 5.1, 3.1, .56, .04, .07, 's5txt', 'Arial', 'bold'); units(b, [(-1259., 668., 1.8, 1.6, .9), (-1260., 661., 1.6, 1.6, .8)], 4.4); units(b, [(-1271., 664., 2., 2., .9)], 10.2)

# ================================================================ The Leonardo, 209 East 500 South (the old city library)
mat('s7lc', hx('#a0a09e', .52), .9, 'concrete', 3., course=60., block=2.95, joint=.05, js=.18, grime=.35); pl('s7ls', '#c6c3bc', .52)
def leonardo(b):
    far = b.lod; X0, X1, Z0, Z1 = -1261.2, -1193.8, 566.2, 604.; T = 14.8; R = rect(X0, Z0, X1, Z1); b.top(R, T, 'roofwhite'); b.top(R, T - .95, 's7ls', down=True, ao=.6); [q.face(0, q.L, T - .95, T + .05, 0, 's7ls') for q in b.walls(R)]
    B = rect(X0 + 2., Z0 + 2., X1 - 2., Z1 - 2.); C = rect(X0 + 4.4, Z0 + 4.4, X1 - 4.4, Z1 - 4.4); K = rect(X0 + 2.7, Z0 + 2.7, X1 - 2.7, Z1 - 2.7); b.top(B, 12.4, 's7ls'); b.top(B, 4.3, 's7ls', down=True, ao=.5); at = len(b.P)
    for q in b.walls(B): q.quad([(0, 4.3, 0), (q.L, 4.3, 0), (q.L + .35, 12.4, .35), (-.35, 12.4, .35)], q.N(0, -.04, 1), 's7lc'); q.quad([(-.35, 12.4, .35), (q.L + .35, 12.4, .35), (q.L, 12.4, 0), (0, 12.4, 0)], (0, 1, 0), 's7ls')
    b.free.append((at, len(b.P)))
    for q in b.walls(K): n = round(q.L / 2.95); q.face(0, q.L, 12.35, T - .9, 0, 's7blk', Pat(q.L / n, 1.5, .08, q.L / n - .08, .05, 1.45, .1, 0, 1, 1, **NO), n, 1)
    for q in b.walls(C): n = round(q.L / 5.9); q.face(0, q.L, -.8, 4.35, 0, 's7blk', Pat(q.L / n, 5.15, .1, q.L / n - .1, .9, 5.0, .15, 0, 4, 1, **NO), n, 1)
    if not far:
        for q in b.walls(rect(X0 + 2.3, Z0 + 2.3, X1 - 2.3, Z1 - 2.3)): n = round(q.L / 5.9); [q.box(q.L * i / n - .18, q.L * i / n + .18, -.8, 4.3, -.25, .15, 's7con', bottom=False) for i in range(n)]
    b.extrude(rect(-1229.4, 576.4, -1210.8, 592.8), T, 16.8, 's7ls', 'roofwhite'); b.top(rect(-1246., 575.6, -1237.4, 583.6), T + .03, 's7gls'); at = len(b.P); D = rect(-1243.8, 603., -1222.4, 609.7); b.top(D, 4.0, 'roofwhite'); b.top(D, 3.5, 's7ls', down=True, ao=.6); [q.face(0, q.L, 3.5, 4.05, 0, 's7ls') for q in b.walls(D)]; b.free.append((at, len(b.P)))
    [b.box(x, -.8, 608.8, .35, 4.3, .35, 's7con') for x in (-1243., -1233.1, -1223.2)]

# ================================================================ Oquirrh, 368 East 100 South
bk('s7oq', '#6e4438', '#5c382e', .5); mat('s7om', hx('#b18a86', .52), .85, 'plaster', 2.8, grime=.35); mat('s7ow', hx('#c9c4ba', .55), .9, 'slate', 2., course=.22, block=.14, joint=.01, js=.5, grime=.4); mat('s7od', hx('#8b5f3c', .5), .8, 'wood', 1.6, course=.2, block=60., joint=.01, js=.5, grime=.3); pl('s7oc', '#b9b19f')
def oquirrh(b):
    far = b.lod; X0, X1, Z0, Z1 = -876.6, -864.4, -310.8, -295.8; n = N(b, X0, X1, Z0); L = n.L
    b.quad([(X0, 4.75, Z0 + .3), (X1, 4.75, Z0 + .3), (X1, 4.0, Z1), (X0, 4.0, Z1)], (0, 1, -.05), 'roofwhite'); st = [(0, 5.0), (2.4, 5.0), (2.4, 5.35), (4.5, 5.35), (4.5, 5.7), (6.3, 6.35), (8.1, 5.7), (8.1, 5.35), (9.9, 5.35), (9.9, 5.0), (L, 5.0)]
    n.poly([(0, -.5), (L, -.5)] + st[::-1], 0, 's7oq'); S(b, X0, X1, Z1).face(0, L, -.6, 4.1, 0, 's7oq')
    for q in (E(b, Z0, Z1, X1), Wd(b, Z0, Z1, X0)): r = q.n[0] > 0; q.quad([(0, -.6, 0), (q.L, -.6, 0), (q.L, 5.0 if r else 4.1, 0), (0, 4.1 if r else 5.0, 0)], q.N(), 's7oq')
    for (u, y), (v, h) in zip(st[:-1], st[1:]):
        if u != v and not far: n.quad([(u, y, .08), (v, h, .08), (v, h, -.3), (u, y, -.3)], n.N(-(h - y), v - u, 0), 's7oc'); n.quad([(u, y - .14, .08), (v, h - .14, .08), (v, h, .08), (u, y, .08)], n.N(), 's7oc'); n.quad([(v, h - .9, -.3), (u, y - .9, -.3), (u, y, -.3), (v, h, -.3)], n.N(0, 0, -1), 's7oq')
    n.poly([(4.75, 5.05), (7.85, 5.05), (7.85, 5.55), (6.3, 6.1), (4.75, 5.55)], .02, 's7wht'); [n.face(a, c, 3.95, 4.5, .02, 's7om') for a, c in ((.3, 4.6), (5.2, 7.1), (7.7, 11.9))]
    # glass and the pale rough boards below
    n.box(0, L, 3.55, 3.7, 0, .06, 's7rst'); one(n, .3, 4.0, 2.85, 3.5, .03, 's7oq', 2, 1, SH); one(n, 4.2, 7.05, 2.85, 3.5, .03, 's7oq', 1, 1, SH); one(n, 7.6, 11.9, 2.85, 3.5, .03, 's7oq', 4, 1, SH); n.face(0, L, -.5, 2.8, .02, 's7ow'); one(n, .3, 2.0, .6, 2.75, .04, 's7ow', 1, 1, SH); one(n, 2.4, 3.6, .03, 2.7, .05, 's7wht', 1, 1, {**DK, 'frame': (.5, .5, .49)}); one(n, 4.1, 7.0, .6, 2.75, .04, 's7ow', 1, 1, SH); one(n, 9.8, 11.8, .6, 2.75, .04, 's7ow', 2, 1, SH); n.face(8.2, 9.4, 0, 2.6, .04, 's7od'); n.face(7.15, 7.5, 2.75, 3.5, .06, 's7crm')
    if far: return
    n.text('OQUIRRH', 6.3, 5.2, .24, .03, .04, 's5grey', 'DejaVu Sans', 'normal'); n.text('RESTAURANT', 6.3, 4.72, .28, .03, .09, 's5txt', 'DejaVu Serif', 'bold'); n.text('368', 7.32, 3.05, .13, .06, .07, 's7blk', 'DejaVu Serif', 'normal'); n.text('Open', 3.2, 3.0, .32, .05, .06, 'redglow', 'Segoe Script', 'normal')
    for u in (1.3, 3.5, 9.2, 11.2): b.bar(n.p(u, 5.1, .05), n.p(u, 5.25, .6), .02, 's5grey'); p = n.p(u, 0, .65); b.lathe(p[0], p[2], [(.17, 4.9), (.04, 5.2)], 's5grey', 6, flat=True)
    units(b, [(-870., -300., 1.8, 1.6, 1.)], 4.2)

# ================================================================ Hope Lodge, 375 East 100 South
pl('s7hb', '#cdbca8', .54); pl('s7ho', '#a5694a', .5); mat('s7hs', hx('#8c8074', .5), .9, 'stone', 2., course=.14, block=.5, joint=.012, js=.45, grime=.3, alt=hx('#74695e', .5), var=.5); mat('s7hr', hx('#4d5256', .5), .9, 'slate', 2., course=.16, block=.3, joint=.012, js=.35, grime=.3); pl('s7ht', '#6a3a26', .5)
def hopelodge(b):
    far = b.lod; H = 12.9; g = 3.4; W = rect(-919.8, -375.2, -875.6, -352.8); A = [(-857.4, -399.2), (-835.4, -395.7), (-840.5, -367.6), (-862., -371.4)]
    b.top(W, H - .2, 'roofwhite'); b.top(A, H - .2, 'roofwhite'); b.extrude(rect(-923.4, -372.4, -919.8, -361.3), -.6, 12.1, 's7hb', 'roofwhite')
    # the storeys: narrow upright windows, orange-brown fields over and between them, on a stone foot
    def rows(q, us, y0, both=True):
        for u in us:
            q.face(u - .75, u + .75, y0 + 6.7, y0 + 7.5, .03, 's7ho'); one(q, u - .75, u + .75, y0 + 4.6, y0 + 6.7, .03, 's7hb', 2, 2, BL)
            if both: q.face(u - .75, u + .75, y0 + 3.0, y0 + 4.6, .03, 's7ho'); one(q, u - .75, u + .75, y0 + .9, y0 + 3.0, .03, 's7hb', 2, 2, BL)
    for q in b.walls(W):
        q.face(0, q.L, -1., H, 0, 's7hb')
        if q.n[1] < -.9: rows(q, [3.2 + 6.1 * k for k in range(7)], g + .5); q.box(0, q.L, g - .6, g + .9, 0, .08, 's7hs', always=True)
        if q.n[1] > .9: q.box(0, q.L, -1., 1.3, 0, .08, 's7hs', always=True, bottom=False)
    for q in b.walls(A):
        q.face(0, q.L, 0, H, 0, 's7hb')
        if q.n[0] < -.8: rows(q, [3. + 5.2 * k for k in range(5)], 4.6, False); q.box(0, q.L, 3.6, 8.4, 0, .1, 's7hs', always=True); one(q, 5., 20., 4.7, 7.3, .12, 's7blk', 9, 1, {**SH, 'lit': .5}); q.box(4., 21., 7.5, 7.7, 0, 1.8, 's7blk', always=True)
    # the middle: roofs falling away from the slanting wall, the glazed sitting room at the street corner
    M = [(-875.8, -374.), (-869.6, -377.6), (-861.8, -371.4), (-840.8, -367.6), (-843., -362.), (-846.4, -352.6), (-858.5, -363.2), (-875.8, -361.2)]; b.top(M, H - .1, 's7hr')
    for q in b.walls(M): q.face(0, q.L, -1. if q.n[1] > 0 or q.n[0] > .5 else 3., H, 0, 's7hb')
    s = wallpq(b, (-858.5, -363.2), (-846.4, -352.6), (-862., -371.)); e = wallpq(b, (-846.4, -352.6), (-843., -362.), (-862., -371.)); fr = {**SH, 'frame': (.10, .028, .014), 'lit': .8}
    for q, a, c in ((s, 5.2, 15.6), (e, .4, 9.6)): q.box(a - .3, min(c + .4, q.L), -1., 2.4, 0, .15, 's7hs', always=True, bottom=False); one(q, a, c, 2.6, 6.4, .06, 's7ht', 5, 2, fr); one(q, a, c, 7.0, 12.0, .06, 's7ht', 5, 3, fr); q.box(a - .2, c + .2, 6.4, 7.0, 0, .2, 's7ht', always=True)
    at = len(b.P); V = [(-857., -362.), (-845.8, -350.6), (-841.2, -362.6), (-848., -366.)]; b.top(V, H + .35, 's7hr'); b.top(V, H, 's7ht', down=True, ao=.7); [q.face(0, q.L, H, H + .36, 0, 's7ht') for q in b.walls(V)]; b.free.append((at, len(b.P)))
    # terrace over the lower storey, the long slanting wall like a chimney
    T = [(-875.8, -361.2), (-858.5, -363.2), (-853.4, -358.7), (-872.9, -355.), (-872.9, -352.6), (-875.8, -352.6)]; b.top(T, 8.4, 'tnslab'); [q.face(0, q.L, -1., 8.6, 0, 's7hs') for q in b.walls(T) if q.n[1] > .3]
    D = [(-871.2, -375.4), (-870., -376.6), (-849.6, -357.6), (-850.8, -356.4)]; b.extrude(D, 8., 14.4, 's7hs', None); b.extrude(D, 14.4, 15.8, 's7ho', 'roofwhite')
    # the porch to the car park: broad low roof on stone pillars
    c = (-872.9, -380.2); P = [(-868.6, -372.2), (-880.6, -379.4), (-874.0, -388.0), (-864.6, -379.8)]; z0 = 8.0; at = len(b.P); b.top(P, z0 - .35, 's7ht', down=True, ao=.6); [q.face(0, q.L, z0 - .35, z0, 0, 's7ht') for q in b.walls(P)]; ap = (-870.6, z0 + 1.2, -379.); Q = cw(P)
    for i in range(4):
        p, r = Q[i], Q[(i + 1) % 4]; v = np.cross(np.subtract((r[0], z0, r[1]), (p[0], z0, p[1])), np.subtract(ap, (p[0], z0, p[1]))); v = v / np.linalg.norm(v) * (1 if v[1] > 0 else -1); b.tri([(p[0], z0, p[1]), (r[0], z0, r[1]), ap], tuple(v), 's7hr')
    b.free.append((at, len(b.P))); [b.box(x, 3., z, .9, 4.7, .9, 's7hs') for x, z in ((-877.4, -379.6), (-873.6, -384.6))]
    q = wallpq(b, (-861.8, -371.4), (-869.6, -377.6), (-862., -365.)); one(q, .8, 5.2, 4.6, 7.2, .05, 's5txt', 4, 2, SH); one(q, .8, 6., 8.9, 11.6, .05, 's7ht', 4, 2, fr)
    if not far: units(b, [(-905., -362., 2., 1.6, .9), (-885., -366., 2., 1.6, .9), (-847., -391., 2., 1.6, .9), (-850., -379., 2., 1.6, .9)], H - .2)
    # brick garden wall with the name at the corner
    k = wallpq(b, (-845.6, -349.2), (-840.8, -351.6), (-844., -355.)); k.box(0, k.L, .4, 2.7, -.4, 0, 's7ho', always=True, bottom=False); k.box(-.05, k.L + .05, 2.7, 2.81, -.45, .05, 's5txt', always=True)
    if not far: k.text('HOPE LODGE', k.L / 2, 2.0, .42, 0, .05, 's7blk', 'Arial', 'bold')

# ================================================================ Cathedral Church of St. Mark, 231 East 100 South
mat('s7ms', hx('#a08c74', .52), .92, 'stone', 2., course=.24, block=.62, joint=.018, js=.45, grime=.35, alt=hx('#8d7862', .52), var=.45); mat('s7mp', hx('#c09c88', .54), .85, 'stone', 2., course=.45, block=.9, joint=.008, js=.2, grime=.25); mat('s7mr', hx('#8b8e8f', .5), .85, 'slate', 2., course=.22, block=.3, joint=.012, js=.4, grime=.3, alt=hx('#777f80', .5), var=.5); pl('s7md', '#83503f', .5)
def stmark(b):
    far = b.lod; m, p, r = 's7ms', 's7mp', 's7mr'; XR = -1213.7; X0, X1 = -1219.6, -1207.8; ev, rd = 8.4, 14.5; k = (rd - ev) / (XR - X0)
    # nave: steep slates, four windows between buttresses on each side, tiny dormers
    for x, s in ((X0 - .3, -1), (X1 + .3, 1)): b.quad([(x, ev - .2, -363.2), (x, ev - .2, -385.), (XR, rd, -385.), (XR, rd, -363.2)], (s * k, 1, 0), r)
    for w in (Wd(b, -380., -363., X0), E(b, -380., -363., X1)):
        L = w.L; w.face(-.4, L + .4, -1., ev, 0, m); w.box(0, L, ev - .35, ev - .1, 0, .25, p); e = w.n[0] > 0
        for i in range(4):
            u = 2.1 + 3.9 * i; u = L - u if not e else u; aw(w, u, 3.3, 1.45, 3.5, .02, m, 3, 2, 3, p)
        for i in range(5):
            u = .3 + 3.9 * i; u = L - u if not e else u; w.box(u - .35, u + .35, -1., 5.6, 0, .75, m, always=True, bottom=False)
            if not far: w.slope(u - .35, u + .35, 5.6, 6.5, 0, .75, p)
        if not far:
            for i in range(4):
                u = 2.1 + 3.9 * i; y = ev + 2.; o = -2. / k; w.s.tri([w.p(u - .45, y, o + .02), w.p(u + .45, y, o + .02), w.p(u, y + .75, o + .02)], w.N(), 's7gls'); h = .75 / k; [w.s.tri([w.p(u + g * .5, y - .05, o + .08), w.p(u, y + .85, o + .08), w.p(u, y + .85, o - h)], w.N(g * .8, .6, 0), r) for g in (-1, 1)]
    # street gable with rose and bell cote, one chimney stack beside it
    f = S(b, X0 - .35, X1 + .35, -362.7); L = f.L; c = L / 2; gwall(f, 0, L, -1., ev, rd + .7, m, p); rose(f, c, 10.3, 1.35, .02, p); tracery(f, c, 10.3, 1.35, .02, p)
    [f.box(a, a + .9, -1., 7., 0, .7, m, always=True, bottom=False) for a in (0, L - .9)]
    x, z = XR, -363.; b.box(x, rd - .6, z, 2.9, 1.9, 1.0, p); at = len(b.P)
    [b.box(x + d, rd + 1.3, z, .62, 2.6, .85, p) for d in (-.95, .95)]; q = S(b, x - 1.26, x + 1.26, z + .42)
    for v in (q, N(b, x - 1.26, x + 1.26, z - .42)): v.poly([(0, 17.6), (.63, 17.6)] + [(1.26 + .64 * math.cos(t), 17.6 + .75 * math.sin(t)) for t in np.linspace(math.pi, 0, 5 if far else 9)] + [(2.52, 17.6), (2.52, 18.3), (1.26, 20.4), (0, 18.3)], .0, p)
    for s in (-1, 1): b.quad([(x + s * 1.55, 18.05, z - .6), (x + s * 1.55, 18.05, z + .6), (x, 20.65, z + .6), (x, 20.65, z - .6)], (s * .85, .5, 0), p)
    b.free.append((at, len(b.P))); cross(b, x, 20.5, z, 1.7, p)
    if not far: b.lathe(x, z, [(.42, 16.4), (.34, 16.9), (.12, 17.3)], 's7blk', 8)
    b.box(x + 4., 9.6, z - .4, .9, 4.6, .9, p); b.box(x + 4., 14.2, z - .4, 1.1, .35, 1.1, p)
    # transepts, each with a gable, rose and two windows
    for w in (Wd(b, -390.2, -379.8, -1224.2), E(b, -390.2, -379.8, -1203.6)):
        L = w.L; gwall(w, 0, L, -1., 8.6, 15., m, p); c = L / 2; rose(w, c, 9.6, 1.05, .02, p); tracery(w, c, 9.6, 1.05, .02, p); [aw(w, u, 3.3, 1.2, 3.4, .02, m, 3, 2, 3, p) for u in (c - 2.1, c + 2.1)]
    for a, c in ((-1224.2, X0 + .1), (X1 - .1, -1203.6)): S(b, a, c, -379.82).face(0, c - a, -1., 8.7, 0, m)
    for a, c in ((-1224., XR), (XR, -1203.8)): b.quad([(a, 8.5, -379.6), (c, 8.5, -379.6), (c, 14.4, -385.), (a, 14.4, -385.)], (0, .67, .73), r)
    # the later, flatter roof over the choir
    C = rect(-1224.8, -398.2, -1203.2, -385.); T = rect(-1220., -394.6, -1207.4, -385.); [q.face(0, q.L, -1., 8.5, 0, m) for q in b.walls(C) if q.n[1] < .5]; b.quad([(-1224.8, 8.5, -398.2), (-1224.8, 8.5, -385.), (-1220., 13.4, -385.), (-1220., 13.4, -394.6)], (-.7, .7, 0), r); b.quad([(-1203.2, 8.5, -398.2), (-1203.2, 8.5, -385.), (-1207.4, 13.4, -385.), (-1207.4, 13.4, -394.6)], (.7, .7, 0), r); b.quad([(-1224.8, 8.5, -398.2), (-1203.2, 8.5, -398.2), (-1207.4, 13.4, -394.6), (-1220., 13.4, -394.6)], (0, .6, -.8), r); [b.quad([(a, 13.4, -394.6), (a, 13.4, -385.), (XR, 14.8, -385.), (XR, 14.8, -394.6)], (0, 1, 0), r) for a in (-1220., -1207.4)]; b.tri([(-1220., 13.4, -394.6), (-1207.4, 13.4, -394.6), (XR, 14.8, -394.6)], (0, 0, -1), r)
    # porch gable to 100 South with the great red door
    h = Home(b, 1313.5, 1313.5, m, p, .3); g0, g1, zf = -1218.4, -1209.1, -356.4; [b.quad([(a, 3.4, zf - .3), (a, 3.4, -362.7), (XR, 8.8, -362.7), (XR, 8.8, zf - .3)], (s, .8, 0), r) for a, s in ((g0 - .2, -1), (g1 + .2, 1))]; [q.face(0, q.L, -1., 3.5, 0, m) for q in (Wd(b, -362.7, zf, g0), E(b, -362.7, zf, g1))]
    f = S(b, g0 - .2, g1 + .2, zf); L = f.L; c = XR - g0 + .2; gwall(f, 0, L, -1., 3.6, 9.2, m, p, .45, c); H_ = Hole(c, .9, 2.9, 4.6, 3); R = H_.ring(8); f.poly(R, .03, 's7md'); f.band(R[1:] + R[:1], (Q := H_.ring(8, .5))[1:] + Q[:1], .08, p); rose(f, c, 7.1, .55, .02, p); f.box(c - 2., c + 2., -.8, .9, 0, .5, p, always=True, bottom=False)
    if not far:
        [f.box(c - 2., c + 2., -.9, .9 - .17 * i, .2 + .32 * i, .52 + .32 * i, p, bottom=False) for i in range(1, 6)]; f.box(c - 1.45, c + 1.45, 3.2, 3.32, .03, .07, 's7md'); f.box(c - .02, c + .02, .9, 3.2, .03, .05, 's7blk')
        for y in (1.35, 2.75): [f.box(min(a, d), max(a, d), y, y + .1, .03, .07, 's7blk') for a, d in ((c - 1.4, c - .25), (c + .25, c + 1.4))]; [f.box(c + s * .7 - .04, c + s * .7 + .04, y - .28, y + .38, .03, .07, 's7blk') for s in (-1, 1)]
        f.box(c - .12, c + .12, 5.75, 6.25, .15, .4, 's7blk')
    # the open arcade east of the porch
    X = -1188.6; at = len(b.P); D = rect(g1, -359.5, X, -356.3); b.top(D, 3.75, p); b.top(D, 3.4, p, down=True, ao=.6); [q.face(0, q.L, 3.4, 3.8, 0, p) for q in b.walls(D)]
    n = 4
    for z in (-359.2, -356.6):
        for v in (S(b, g1, X, z + .12), N(b, g1, X, z - .12)):
            st = (X - g1) / n
            for i in range(n):
                a = st * i; q = [(a + .22, 1.6), (a + .5, 2.35), (a + 1.2, 2.95), (a + st / 2, 3.25), (a + st - 1.2, 2.95), (a + st - .5, 2.35), (a + st - .22, 1.6)]
                if far: v.face(a, a + st, 3.0, 3.45, 0, p)
                else: v.poly([(a, 1.6)] + q + [(a + st, 1.6), (a + st, 3.42), (a, 3.42)], 0, p)
    b.free.append((at, len(b.P))); [b.box(g1 + (X - g1) * i / n, -1., z, .42, 2.7, .42, p) for i in range(n + 1) for z in (-359.2, -356.6)]
    # parish hall behind: two wings and the link, in plain stone
    h.G(-1212.2, -428.6, -1183., -412., 'x', 6.9, 6.9, 13., -420., r); h.G(-1189.4, -428.4, -1178., -383., 'z', 6.6, 9.8, 12.7, -1183.6, r); h.G(-1204., -396., -1186., -387., 'x', 7., 7., 10.8, -391.4, r); h.F(-1204., -400.8, -1189., -395., 6.); h.F(-1200.6, -388., -1188.6, -382.4, 5.9)

# ================================================================ First United Methodist, 203 South 200 East
mat('s7uw', hx('#dfc39a', .5), .85, 'plaster', 2.8, grime=.35); mat('s7us', hx('#d18f74', .5), .85, 'plaster', 2.8, grime=.3); mat('s7ud', hx('#4a3630', .5), .55, 'metal', 2., grime=.4); mat('s7ur', hx('#9a917f', .5), .9, 'slate', 2., course=.16, block=.3, joint=.012, js=.3, grime=.3); mat('s7uf', hx('#8a4d40', .5), .9, 'stone', 2., course=.3, block=.7, joint=.015, js=.4, grime=.3)
def curl(w, u0, u1, y0, ye, yr, m, t):
    """A gable with a curved outline: shoulders, sweeps and a round head."""
    c = (u0 + u1) / 2; h = (u1 - u0) / 2; H = yr - ye; R = [(1., 0), (.86, .10), (.80, .30), (.62, .42), (.44, .60), (.30, .82), (.16, .95), (0, 1.)]; R = R[::2] + R[-1:] if w.s.lod else R; r = [(c + a * h, ye + v * H) for a, v in R]; l = [(c - a * h, ye + v * H) for a, v in R[::-1][1:]]; ring = r + l; w.poly([(u0, y0), (u1, y0)] + ring, 0, m)
    for (a, y), (d, v) in zip(ring[:-1], ring[1:]): w.quad([(d, v, .12), (a, y, .12), (a, y, -.5), (d, v, -.5)], w.N(y - v if a > d else 0, max(.05, a - d), 0), t); w.quad([(d, v - .3, .12), (a, y - .3, .12), (a, y, .12), (d, v, .12)], w.N(), t); w.quad([(a, y - 1.6, -.5), (d, v - 1.6, -.5), (d, v, -.5), (a, y, -.5)], w.N(0, 0, -1), m)
    w.box(c - .2, c + .2, yr - .1, yr + .7, -.35, .05, t)
def methodist(b):
    far = b.lod; m, t = 's7uw', 's7us'; ev, dk = 9.4, 15.; P = [(-1274.5, -60.), (-1251.2, -60.), (-1251.2, -29.1), (-1269.2, -29.1), (-1274.5, -34.5)]
    for q in b.walls(P): q.face(0, q.L, -1., ev, 0, m); q.box(0, q.L, -1., 1.6, 0, .12, 's7uf', always=True, bottom=False); q.box(0, q.L, ev - .35, ev, 0, .3, t, always=True); q.box(0, q.L, 4.6, 4.85, 0, .08, t)
    A, B_, C, D = (-1267.4, dk, -60.), (-1256.4, dk, -60.), (-1256.4, dk, -35.4), (-1267.4, dk, -35.4); w0, w1 = -1274.7, -1251.
    b.quad([(w0, ev, -60.), (w0, ev, -34.5), D, A], (-.62, .78, 0), 's7ur'); b.quad([(w1, ev, -60.), (w1, ev, -28.9), C, B_], (.7, .7, 0), 's7ur'); b.quad([(-1269.2, ev, -28.9), (w1, ev, -28.9), C, D], (0, .75, .66), 's7ur'); b.tri([(w0, ev, -34.5), (-1269.2, ev, -28.9), D], (-.5, .75, .4), 's7ur'); b.top(rect(-1267.4, -60., -1256.4, -35.4), dk, 'roofwhite'); b.extrude(ell(-1262.4, -55.8, 5., 5., 8, math.pi / 8), dk, 16.6, 's7wht', 'roofwhite')
    # gables: north, west (and the small one of the side door), east
    def cross_roof(x0, z0, x1, z1, ax, e, r):
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        for s in (-1, 1):
            if ax == 'z': b.quad([(cx + s * (x1 - x0) / 2, e, z0), (cx + s * (x1 - x0) / 2, e, z1), (cx, r, z1), (cx, r, z0)], (s * (r - e), (x1 - x0) / 2, 0), 's7ur')
            else: b.quad([(x0, e, cz + s * (z1 - z0) / 2), (x1, e, cz + s * (z1 - z0) / 2), (x1, r, cz), (x0, r, cz)], (0, (z1 - z0) / 2, s * (r - e)), 's7ur')
    n = N(b, -1268.4, -1258.6, -65.4); curl(n, 0, n.L, -1., 9.6, 14.9, m, t); [q.face(0, q.L, -1., 9.7, 0, m) for q in (Wd(b, -65.4, -60., -1268.4), E(b, -65.4, -60., -1258.6))]; cross_roof(-1268.4, -65., -1258.6, -56., 'z', 9.6, 14.2)
    w = Wd(b, -59., -49.4, -1275.2); curl(w, 0, w.L, -1., 9.8, 15.7, m, t); [q.face(0, q.L, -1., 9.9, 0, m) for q in (N(b, -1275.2, -1274.4, -59.), S(b, -1275.2, -1274.4, -49.4))]; cross_roof(-1274.8, -59., -1265., -49.4, 'x', 9.8, 15.)
    e = E(b, -59., -49.6, -1250.9); curl(e, 0, e.L, 0, 9.6, 15., m, t); cross_roof(-1260., -59., -1251.2, -49.6, 'x', 9.6, 14.4); d = Wd(b, -48.7, -42., -1275.9); curl(d, 0, d.L, -1., 7.6, 12.8, m, t); [q.face(0, q.L, -1., 8.3, 0, m) for q in (N(b, -1275.9, -1274.4, -48.7), S(b, -1275.9, -1274.4, -42.))]; cross_roof(-1275.5, -48.7, -1268., -42., 'x', 7.9, 12.3)
    for q in (n, w):
        c = q.L / 2; aw(q, c, 5.5, 2.3, 3.9, .03, m, 1, 3, 4, t, .4); [aw(q, c + s * 3., 5.5, 1.1, 2.8, .03, m, 1, 1, 3, t, .3) for s in (-1, 1)]; [one(q, c + s - .7, c + s + .7, 1.9, 4.2, .03, m, 2, 2, CH) for s in (-2.9, 0, 2.9)]; rose(q, c, 11.7, .55, .02, t)
    # great tower: shallow upright fields with round heads, small windows, wide toothed cornice, dark dome and cross
    T = rect(-1276.6, -68., -1268.8, -60.2); cx, cz = -1272.7, -64.1
    for q in b.walls(T):
        L = q.L; q.face(0, L, -1., 22.8, 0, m); q.box(-.12, L + .12, -1., 1.6, 0, .14, 's7uf', always=True, bottom=False); q.box(-.1, L + .1, 6.2, 6.6, 0, .16, t, always=True)
        for u in (L * .3, L * .7):
            H_ = Hole(u, 7.2, 1.7, 14., 1); R = H_.ring(8); q.poly(R, .02, m)
            if not far: q.band(R[1:] + R[:1], (Q := H_.ring(8, .22))[1:] + Q[:1], .1, t)
            [aw(q, u, y, .75, 1.5, .04, m, a, 1, 2, t, .14) for y, a in ((7.9, 2), (15.2, 2), (18.6, 1))]
        q.box(-.25, L + .25, 22.2, 22.7, 0, .3, t, always=True); q.box(-.8, L + .8, 22.9, 23.5, -.2, .85, m, always=True)
        if not far: q.dentils(-.2, L + .2, 22.65, 22.95, 0, .6, .75, .5, m)
        if q.n[1] < -.9 or q.n[0] < -.9:
            aw(q, L / 2, .9, 2.3, 4.2, .04, m, 1, 2, 2, t, .55, {**CH, 'frame': (.10, .04, .02)}); q.poly([(L / 2 - 2.4, 3.4), (L / 2 - 1.7, 3.4)] + [(L / 2 + 1.7 * math.cos(a), 3.9 + 1.7 * math.sin(a)) for a in np.linspace(math.pi, 0, 7)] + [(L / 2 + 1.7, 3.4), (L / 2 + 2.4, 3.4), (L / 2 + 2., 5.2), (L / 2, 6.9), (L / 2 - 2., 5.2)], .16, t)
            if not far: [q.s.lathe(*(lambda p: (p[0], p[2]))(q.p(L / 2 + s * 2.3, 0, .55)), [(.06, 3.2), (.24, 3.5), (.24, 3.75), (.06, 3.95)], 's7lmp', 6) for s in (-1, 1)]
    b.top(grow(T, .8), 23.5, 's7ud'); sqdome(b, cx, cz, [(4.1, 23.5), (4.1, 24.6), (3.8, 25.6), (3.1, 26.6), (2., 27.4), (.8, 27.9), (.3, 28.5), (.16, 29.4)], 's7ud'); cross(b, cx, 29.3, cz, 2.4, 's5grey', 'x', .16)
    q = N(b, -1276.6, -1268.8, -68.); q.box(2., 5.8, -1., .9, 0, 1.6, 's7uf', always=True, bottom=False)
    if not far: [q.box(2., 5.8, -1., .9 - .18 * i, 1.6 + .32 * (i - 1), 1.6 + .32 * i, 's7uf', bottom=False) for i in range(1, 7)]
    # small tower at the north-east corner
    T = rect(-1258.7, -66.5, -1252., -60.2)
    for q in b.walls(T):
        L = q.L; q.face(0, L, -1., 11.6, 0, m); q.box(-.1, L + .1, -1., 1.6, 0, .12, 's7uf', always=True, bottom=False); q.box(-.5, L + .5, 11.4, 11.9, -.2, .5, m, always=True); q.box(0, L, 6.2, 6.5, 0, .12, t)
        if q.n[1] < -.9: aw(q, L / 2, .8, 1.7, 3.5, .04, m, 1, 2, 2, t, .45, {**CH, 'frame': (.10, .04, .02)}); [aw(q, L / 2 + s * 1.2, 7.4, .9, 2.4, .03, m, 1, 1, 3, t, .2) for s in (-1, 1)]
    b.top(grow(T, .5), 11.9, 's7ud'); sqdome(b, -1255.35, -63.35, [(3.4, 11.9), (3.3, 13.), (2.6, 14.2), (1.4, 15.), (.3, 15.5), (.12, 16.4)], 's7ud')

# ================================================================ Saints Peter and Paul Orthodox Church, 355 South 300 East
bk('s7pb', '#8a5040', '#774336', .5, js=.16, var=.5); bk('s7pb2', '#9c6a4c', '#80493a', .5, js=.2, var=.6); mat('s7gl2', (.22, .27, .29), .25, 'none', 2.); pl('s7pr', '#8c3833', .52); mat('s7pg', hx('#dcc383', .62), .4, 'metal', 2., metal=.35, grime=.15); mat('s7ps', hx('#8c5c4e', .48), .92, 'stone', 2., course=.35, block=.7, joint=.03, js=.4, grime=.35)
def peterpaul(b):
    far = b.lod; m = 's7pb'; Z0, Z1, ZR = 308.6, 320.4, 314.6; ev, rd = 8.1, 12.7
    for z, s in ((Z0 - .3, -1), (Z1 + .3, 1)): b.quad([(-1026., ev - .1, z), (-994., ev - .1, z), (-994., rd, ZR), (-1026., rd, ZR)], (0, 1, s * .75), 's7mr')
    [q.face(0, q.L, -1., ev, 0, m) for q in (N(b, -1024., -994., Z0), S(b, -1024., -994., Z1))]; e = E(b, Z0, Z1, -994.); e.poly([(0, 6.), (e.L, 6.), (e.L, ev), (Z1 - ZR, rd), (0, ev)], 0, m); b.extrude(rect(-994., Z0 + .2, -987.9, Z1 - .2), -1., 7.7, m, 'tnroof'); b.box(-989.2, 7., 316.2, 1.2, 7.6, 1.6, m)
    # west front: gable between the towers with a white edge, round window in a white ring, carved stone over it
    w = Wd(b, 311.4, 317.8, -1026.6); L = w.L; gwall(w, 0, L, 0, 10.7, 13.7, m, 's7crm', .5); w.poly(ell(L / 2, 9.3, 1.25, 1.25, 14 if not far else 7), .03, 's7gl2'); w.band(ell(L / 2, 9.3, 1.25, 1.25, 16), ell(L / 2, 9.3, 1.62, 1.62, 16), .1, 's7crm', closed=True) if not far else None; w.box(L / 2 - 1.25, L / 2 + 1.25, 11.55, 11.95, 0, .08, 's7pr'); w.box(L / 2 - .85, L / 2 + .85, 11.6, 12.1, 0, .1, 's7crm')
    for z in (309.8, 319.4):
        T = rect(-1027., z - 2.25, -1022.5, z + 2.25)
        for q in b.walls(T):
            c = q.L / 2; q.face(0, q.L, -1., 9.75, 0, m); q.face(0, q.L, 9.75, 12.1, 0, 's7pr'); q.box(-.12, q.L + .12, 9.6, 9.85, 0, .14, 's7crm', always=True)
            if not far: q.dentils(0, q.L, 11.8, 12.1, 0, .22, .5, .4, 's7crm')
            if q.n[0] < -.9: aw(q, c, 6.7, .85, 1.7, .03, m, 1, 2, 3, 's7crm', .1, WH); aw(q, c, 3.2, .85, 1.7, .03, m, 1, 2, 3, 's7crm', .1, WH); q.box(c - .6, c + .6, 6.55, 6.7, 0, .12, 's7crm'); q.box(c - .6, c + .6, 3.05, 3.2, 0, .12, 's7crm')
            if q.n[0] < -.9 or z < 312 and q.n[1] < -.9 or z > 312 and q.n[1] > .9: q.face(c - 1.2, c + 1.2, 9.85, 11.6, .03, 's7crm', Pat(.8, 1.75, .11, .69, .12, 1.6, .3, 1, 1, 1, **NO), 3, 1)
        O = grow(T, .95); b.extrude(O, 12.1, 12.32, 's7crm', 's5grey'); b.top(O, 12.1, 's7crm', down=True, ao=.6); b.lathe(-1024.75, z, [(2.12, 12.3), (2.25, 12.8), (2.12, 13.5), (1.6, 14.3), (.85, 14.9), (.12, 15.2)], 's7pg', 16 if not far else 6)
        x = -1024.75; b.box(x, 15.1, z, .09, 1.55, .09, 's7pg')
        if not far: [b.box(x, y, z, .09, .09, W, 's7pg', bottom=True) for y, W in ((16.2, 1.), (16.45, .4))]; b.bar((x, 15.75, z - .22), (x, 15.55, z + .22), .045, 's7pg')
    # brick porch: raised middle of its parapet, white round arch, picture of the two saints, gold letters
    Q = rect(-1030.2, 310.9, -1026.4, 318.3); b.top(Q, 6.6, 'roofwhite'); p = Wd(b, 310.9, 318.3, -1030.2); c = p.L / 2; [q.face(0, q.L, -1., 6.9, 0, 's7pb2') for q in b.walls(Q) if abs(q.n[1]) > .5]; [q.box(-.05, q.L + .05, 6.75, 6.95, -.3, .1, 's7crm', always=True) for q in b.walls(Q) if abs(q.n[1]) > .5]
    R = [(p.L, 6.9), (p.L - .9, 6.9), (p.L - 1.5, 7.35), (1.5, 7.35), (.9, 6.9), (0, 6.9)]; p.poly([(0, -1.), (p.L, -1.)] + R, 0, 's7pb2')
    for (u, y), (v, h) in zip(R[:-1], R[1:]): p.quad([(v, h - .2, .1), (u, y - .2, .1), (u, y, .1), (v, h, .1)], p.N(), 's7crm'); p.quad([(v, h, .1), (u, y, .1), (u, y, -.3), (v, h, -.3)], p.N(y - h if u < v else h - y, abs(u - v), 0), 's7crm')
    H_ = Hole(c, .5, 2.6, 5., 1); R = H_.ring(10); p.poly(R, .03, 's7crm'); one(p, c - 1.05, c + 1.05, .5, 2.9, .05, 's7blk', 2, 1, DK); p.face(c - 1.25, c + 1.25, 3.35, 3.8, .3, 's7blk'); p.box(c - 1.75, c + 1.75, 3.05, 3.3, 0, .4, 's7crm', always=True); p.box(c - 1.75, c + 1.75, 3.85, 4.1, 0, .4, 's7crm', always=True); p.box(c - 1.75, c + 1.75, 3.3, 3.85, 0, .28, 's7crm'); p.band(R[1:] + R[:1], (V := H_.ring(10, .55))[1:] + V[:1], .22, 's7crm'); [p.box(c + s * 1.5 - .24, c + s * 1.5 + .24, -.6, 3.05, 0, .36, 's7crm', always=True) for s in (-1, 1)]
    if not far:
        p.text('SAINTS PETER AND PAUL ORTHODOX CHURCH', c, 3.53, .11, .3, .31, 's7pg', 'Arial Narrow', 'bold')
        for s in (-.42, .42): p.disc(c + s, 4.75, .27, .04, .06, 's7pg', 8); p.disc(c + s, 4.75, .15, .06, .07, 's7tan2', 8); p.face(c + s - .32, c + s + .32, 4.12, 4.55, .05, 's7pr' if s < 0 else 's7tq')
        [p.box(c + s * 2.6 - .15, c + s * 2.6 + .15, 2.5, 3.1, 0, .3, 's7blk') for s in (-1, 1)]; [p.box(a, a + .45, -1., 1.2, 0, .35, 's7pb2', bottom=False) for a in (0, p.L - .45)]; [p.slope(a, a + .45, 1.2, 1.75, 0, .35, 's7crm') for a in (0, p.L - .45)]; p.box(c - 1.6, c + 1.6, -.9, .5, 0, 1.4, 's7con', bottom=False); [p.box(c - 1.6, c + 1.6, -.9, .5 - .17 * i, 1.4 + .3 * (i - 1), 1.4 + .3 * i, 's7con', bottom=False) for i in range(1, 4)]
    # low red sandstone wall with globe lamps
    v = Wd(b, 305.4, 324.2, -1035.2)
    for a, d in ((0, 7.4), (11., 18.8)): v.box(a, d, -.8, .75, -.4, 0, 's7ps', always=True, bottom=False)
    for u in (0., 7.2, 11.2, 18.4): v.box(u - .4, u + .4, -.8, 1.3, -.6, .15, 's7ps', always=True, bottom=False); q = v.p(u, 0, -.22); b.lathe(q[0], q[2], [(.05, 1.3), (.27, 1.55), (.27, 1.75), (.05, 2.)], 's7lmp', 8 if not far else 5)
    if not far: [bars(v, [(a, -.2), (d, -.2)], .75, .75, 's7blk', .35, .02) for a, d in ((0, 6.8), (11.6, 18.8))]
pl('s7tan2', '#c98f68')

# ================================================================ Trinity A.M.E. Church, 239 East 600 South
bk('s7tr', '#823238', '#762c32', .5, js=.08, var=.2, grime=.2); pl('s7ty', '#dfd6a0', .52); pl('s7tf', '#a3adb5', .5); pl('s7tdr', '#b01820', .52); mat('s7tsh', hx('#7f8a84', .5), .9, 'slate', 2., course=.18, block=.25, joint=.012, js=.4, grime=.3)
def trinity(b):
    far = b.lod; m, t = 's7tr', 's7ty'; X0, X1, Z0, Z1 = -1172.7, -1159.2, 836.4, 854.2; XR = -1165.9; ev, rd = 4.95, 11.1
    b.quad([(X0, ev, Z0), (X0, ev, Z1 + .3), (XR, rd, Z1 + .3), (XR, rd, 843.4)], (-.6, .8, 0), 's7tsh'); b.quad([(X1, ev, Z0), (X1, ev, Z1 + .3), (XR, rd, Z1 + .3), (XR, rd, 843.4)], (.6, .8, 0), 's7tsh'); b.tri([(X0, ev, Z0), (X1, ev, Z0), (XR, rd, 843.4)], (0, .8, -.6), 's7tsh')
    a0, a1 = X0 + .45, X1 - .45; w, e, s, n = Wd(b, Z0 + .4, Z1, a0), E(b, Z0 + .4, Z1, a1), S(b, a0, a1, Z1), N(b, a0, a1, Z0 + .4)
    for q in (w, e, n): q.face(0, q.L, -.8, ev + .25, 0, m); q.box(0, q.L, -.8, 1.3, 0, .06, 's7tf', always=True, bottom=False); q.box(0, q.L, ev - .1, ev + .12, 0, .5, t)
    c = XR - a0; L = s.L; s.poly([(0, -.8), (L, -.8), (L, ev + .3), (c, rd - .1), (0, ev + .3)], 0, m); s.box(0, L, -.8, 1.3, 0, .06, 's7tf', always=True, bottom=False)
    for a, d, y, v in ((-.45, c, ev, rd), (c, L + .45, rd, ev)): s.quad([(a, y - .32, .34), (d, v - .32, .34), (d, v + .03, .34), (a, y + .03, .34)], s.N(), t); s.quad([(d, v - .32, 0), (a, y - .32, 0), (a, y - .32, .34), (d, v - .32, .34)][::-1], s.N(0, -1, 0), t, ao=.6)
    aw(s, 7.7, 2.7, 1.9, 2.9, .03, m, 2, 3, 3, t, .12); [aw(s, u, 2.7, .95, 2.1, .03, m, 2, 1, 3, t, .1) for u in (5.3, 10.9)]; [aw(w, u, 2.3, .8, 2.3, .03, m, 2, 1, 3, t, .08) for u in (2., 4.6, 7.2, 9.8, 12.4)]; [one(w, u - .5, u + .5, .1, .9, .08, 's7tf', 2, 1, CH) for u in (3.3, 8.5)]
    if not far: s.box(c - .12, c + .12, 7.6, 8.7, 0, .05, 's7wht'); s.box(c - .42, c + .42, 8.05, 8.28, 0, .055, 's7wht'); arcs(s, 7.7, 4.95, 1.35, 1.1, .1, math.pi - .1, .24, .1, 's7tf', 8); s.box(0, L, 2.45, 2.6, 0, .05, 's7wht')
    # tower at the west corner with its tall shingled spire
    T = rect(-1173.0, 852.0, -1168.3, 856.7); H = 6.8
    for q in b.walls(T):
        q.face(0, q.L, -.8, H, 0, m); q.box(-.02, q.L + .02, -.8, 1.3, 0, .06, 's7tf', always=True, bottom=False); q.box(-.3, q.L + .3, H - .45, H + .05, 0, .3, t, always=True); u = q.L / 2
        if q.n[1] > .9 or q.n[0] < -.9 or q.n[0] > .9: q.s.tri([q.p(u - 1.25, H, .3), q.p(u + 1.25, H, .3), q.p(u, H + 1.75, .3)], q.N(), t); q.s.tri([q.p(u - .9, H + .1, .33), q.p(u + .9, H + .1, .33), q.p(u, H + 1.35, .33)], q.N(), 's7tsh'); [q.s.tri([q.p(u + g * 1.3, H, .34), q.p(u, H + 1.8, .34), q.p(u, H + 1.8, -1.6)], q.N(g * .8, .6, 0), 's7tsh') for g in (-1, 1)]
        if q.n[1] > .9: q.box(u - 1.0, u + 1.0, 1.2, 4.1, 0, .05, t); q.face(u - .85, u - .02, 1.25, 3.3, .07, 's7tdr'); q.face(u + .02, u + .85, 1.25, 3.3, .07, 's7tdr'); one(q, u - .85, u + .85, 3.4, 4.0, .07, t, 3, 1, CH); q.box(u - .1, u + .1, 4.9, 5.7, 0, .05, 's7wht'); q.box(u - .38, u + .38, 5.2, 5.4, 0, .055, 's7wht'); q.box(u - 1.3, u + 1.3, -.8, 1.2, 0, 1.2, 's7con', always=True, bottom=False); [q.box(u - 1.3, u + 1.3, -.8, 1.2 - .2 * i, 1.2 + .3 * (i - 1), 1.2 + .3 * i, 's7con', bottom=False) for i in range(1, 6)] if not far else None
        if q.n[0] < -.9: aw(q, u, 2.3, .7, 2.3, .03, m, 2, 1, 3, t, .08)
    c = ((T[0][0] + T[2][0]) / 2, (T[0][1] + T[2][1]) / 2); b.frustum(grow(T, .35), H, [c], 13.9, 's7tsh'); cross(b, c[0], 13.8, c[1], 1.2, 's7blk', 'x', .08)

# ================================================================ Hollywood Apartments, 234 East 100 South, and Lincoln Arms, 242 East
bk('s7hw', '#8c8a78', '#838170', .52, course=.24, block=60., js=.06, joint=.025, var=.2, grime=.25); mat('s7dkr', hx('#5e1c18', .55), .6, 'wood', 1.6); bk('s7la', '#6e4a48', '#5e3c3e', .5, js=.2, var=.5); pl('s7lg', '#8c907a', .5); pl('s7lr', '#8a3a34', .5)
def hollywood(b):
    far = b.lod; X0, X1 = -1199.2, -1180.4; H = 13.2; h = -309.8; P = [(X0, h), (X1, h), (X1, -294.), (-1186.6, -294.), (-1186.6, -291.2), (X1, -291.2), (X1, -271.8), (X0, -271.8), (X0, -291.2), (-1193., -291.2), (-1193., -294.), (X0, -294.)]; b.top(P, 12.9, 'roofwhite'); m = 's7hw'
    for q in b.walls(P): q.face(0, q.L, -1.2, H, 0, m)
    n = N(b, X0, X1, h); L = n.L; c = L / 2; n.box(-.3, L + .3, H - .3, H + .05, 0, .75, 's7blk', always=True); [n.box(a, d, .95, 1.15, 0, .06, 's7wht', always=True) for a, d in ((0, c - 1.45), (c + 1.45, L))]
    if not far: n.dentils(0, L, H - .6, H - .3, 0, .55, 1.1, .35, 's7blk')
    for k in range(3):
        y = 2.3 + 3.45 * k
        for u in (c - 7., c - 3.7, c + 3.7, c + 7.): one(n, u - 1.05, u + 1.05, y, y + 1.75, .03, m, 3, 1, WH); n.box(u - 1.15, u + 1.15, y - .16, y, 0, .1, 's7wht')
        if not far: [n.face(a, d, y + 2.15, y + 2.4, .03, 's7wht') for a, d in ((.4, c - 5.5), (c - 5.1, c - 2.5), (c + 2.5, c + 5.1), (c + 5.5, L - .4))]
    [one(n, u - .9, u + .9, -.3, .7, .03, m, 3, 1, WH) for u in (c - 7., c - 3.7, c + 3.7, c + 7.)]; [one(n, c - .85, c + .85, y, y + 2.1, .03, m, 3, 1, WH) for y in (5.0, 8.45)]
    # the porch: paired square piers, heavy white beam, two balconies with white balusters
    for s in (-1, 1):
        for o in (.35, 1.45): n.box(c + s * 1.75 - .28, c + s * 1.75 + .28, -1., 3.9, o - .28, o + .28, m, always=True, bottom=False); n.box(c + s * 1.75 - .34, c + s * 1.75 + .34, 1.25, 1.4, o - .34, o + .34, 's7wht'); n.box(c + s * 1.75 - .34, c + s * 1.75 + .34, 3.55, 3.9, o - .34, o + .34, 's7wht')
    n.face(c - 1.4, c + 1.4, -.2, 3.4, .03, 's7dkr'); one(n, c - .5, c + .5, .0, 2.2, .05, 's7dkr', 1, 1, DK); one(n, c - 1.2, c + 1.2, 2.5, 3.3, .05, 's7dkr', 2, 1, DK); n.box(c - 2.3, c + 2.3, 3.9, 4.75, 0, 1.95, 's7wht', always=True); n.box(c - 1.9, c + 1.9, 7.85, 8.15, 0, 1.3, 's7wht', always=True)
    for W, y, o in ((2.2, 4.75, 1.85), (1.85, 8.15, 1.25)):
        if far: n.face(c - W, c + W, y, y + .9, o, 's7wht'); continue
        n.box(c - W, c + W, y + .78, y + .92, o - .15, o + .05, 's7wht', always=True); [n.box(c + s * W - .1, c + s * W + .1, y, y + .92, .05, o + .05, 's7wht') for s in (-1, 1)]; k = round(2 * W / .28); [n.box(c - W + 2 * W * i / k - .05, c - W + 2 * W * i / k + .05, y, y + .8, o - .1, o, 's7wht') for i in range(1, k)]
    if not far: n.box(c + 1.5, c + 1.98, 2.0, 3., 1.73, 1.76, 's7wht'); [n.text(ch, c + 1.75, 2.72 - .3 * i, .24, 1.76, 1.78, 's7blk', 'Arial', 'bold') for i, ch in enumerate('234')]; units(b, [(-1190., -300., 1.2, 1.2, .8), (-1188., -280., 1.4, 1.2, .9)], 12.9)
def lincoln(b):
    far = b.lod; X0, X1, Z0, Z1 = -1178., -1165.4, -308.6, -283.8; m = 's7la'; H = 12.1; P = [(X0, Z0), (X1, Z0), (X1, Z1), (-1169.6, Z1), (-1169.6, -286.2), (-1173.6, -286.2), (-1173.6, Z1), (X0, Z1)]; ht = lambda z: 11.75 - 1.15 * (z - Z0) / (Z1 - Z0); b.quad([(X0, ht(Z0), Z0), (X1, ht(Z0), Z0), (X1, ht(-286.2), -286.2), (X0, ht(-286.2), -286.2)], (0, 1, .05), 'roofwhite'); [b.quad([(a, ht(-286.2), -286.2), (d, ht(-286.2), -286.2), (d, ht(Z1), Z1), (a, ht(Z1), Z1)], (0, 1, .05), 'roofwhite') for a, d in ((X0, -1173.6), (-1169.6, X1))]
    for q in b.walls(P): z = [q.p(u, 0, 0)[2] for u in (0, q.L)]; h = [H if v < Z0 + .1 and q.n[1] < -.9 else ht(v) + .25 for v in z]; q.poly([(0, -1.2), (q.L, -1.2), (q.L, h[1]), (0, h[0])], 0, m)
    n = N(b, X0, X1, Z0); L = n.L; c = L / 2; n.box(0, L, -1., 1.35, 0, .05, 's7lr', always=True, bottom=False)
    for k in range(3):
        y = 2.1 + 3.3 * k; [one(n, u - .85, u + .85, y, y + 1.8, .03, m, 2, 2, WH) for u in (c - 3.6, c + 3.6)]
        if k: one(n, c - .75, c + .75, y, y + 1.5, .03, m, 3, 2, WH)
    [one(n, u - .75, u + .75, .1, .9, .07, 's7lr', 2, 1, WH) for u in (c - 3.6, c + 3.6)]
    # entrance: white frame with side lights, red name panel, grey-green side pieces
    n.box(c - 1.95, c + 1.95, -1., 4.3, 0, .16, m, always=True, bottom=False); n.box(c - 1.5, c + 1.5, 4.3, 4.6, 0, .2, 's7lr'); one(n, c - 1.35, c + 1.35, 0, 2.75, .18, 's5txt', 3, 1, {**DK, 'frame': (.5, .5, .48)}); [n.face(c + s * 1.65 - .24, c + s * 1.65 + .24, .2, 3.9, .18, 's7lg') for s in (-1, 1)]; n.face(c - 1.35, c + 1.35, 3.2, 3.95, .18, 's7lr')
    if not far: n.text('LINCOLN ARMS', c, 3.46, .2, .18, .2, 's7crm', 'DejaVu Serif', 'bold'); n.text('242', c, 2.88, .2, .18, .2, 's7pg', 'Arial', 'bold')

# ================================================================ Ashby Apartments, 358 East 100 South
bk('s7ab', '#6b4238', '#58342d', .5, js=.18, var=.5)
def ashby(b):
    far = b.lod; X0, X1, Z0, Z1 = -895.1, -883.2, -308.8, -273.6; m = 's7ab'; n = N(b, X0, X1, Z0); L = n.L; c = L / 2; b.quad([(X0, 11.3, Z0 + .3), (X1, 11.3, Z0 + .3), (X1, 10.2, Z1), (X0, 10.2, Z1)], (0, 1, .03), 'roofwhite')
    for q in (E(b, Z0, Z1, X1), Wd(b, Z0, Z1, X0)): r = q.n[0] > 0; q.quad([(0, -1.4, 0), (q.L, -1.4, 0), (q.L, 11.7 if r else 10.5, 0), (0, 10.5 if r else 11.7, 0)], q.N(), m)
    S(b, X0, X1, Z1).face(0, L, -1.4, 10.5, 0, m); R = [(L, 11.7), (c + 2., 11.7), (c + 2., 11.3 + .9)] + [(c + 1.35 * math.cos(a), 12.1 + .75 * math.sin(a)) for a in np.linspace(0, math.pi, 4 if far else 8)] + [(c - 2., 12.2), (c - 2., 11.7), (0, 11.7)]; n.poly([(0, -1.), (L, -1.)] + R, 0, m); n.edge(R[1:-1], -.35, .05, 's7oc', closed=False) if not far else None
    for k in range(3): y = 2.2 + 3.05 * k; [one(n, u - 1.35, u + 1.35, y, y + 1.75, .03, m, 4, 2, {**WH, 'frame': (.6, .6, .58)}) for u in (c - 3.9, c + 3.9)]
    [one(n, u - 1.1, u + 1.1, -.1, .8, .03, m, 4, 1, WH) for u in (c - 3.9, c + 3.9)]; aw(n, c, 6.5, 1.35, 3.3, .03, m, 1, 3, 4, 's7wht', .1, WH); one(n, c - .75, c + .75, 3.9, 5.4, .03, m, 3, 2, WH); one(n, c - .9, c + .9, .1, 2.6, .03, 's7wht', 3, 1, DK); n.box(c - 1.9, c + 1.9, 3.0, 3.35, 0, 1.2, 's7wht', always=True); [n.box(c + s * 1.5 - .12, c + s * 1.5 + .12, -1., 3., .9, 1.14, 's7wht') for s in (-1, 1)]
    n.box(c - 1.5, c + .1, 3.4, 4.05, 1.0, 1.1, 's7blk', always=True); e = E(b, Z0, Z1, X1); [one(e, e.L - 4., e.L - 2.6, y, y + 1.6, .03, m, 2, 2, WH) for y in (5.4, 8.4)]
    if far: return
    n.text('ASHBY', c - .7, 3.55, .34, 1.1, 1.12, 's7crm', 'Arial', 'bold'); p = n.p(c + 3., 0, 2.6); b.lathe(p[0], p[2], [(.14, -1.), (.08, .3), (.07, 3.4)], 's7blk', 6)
    for i in range(5): a = i * math.pi / 2; d = 0 if i == 4 else .45; y = 3.75 if i == 4 else 3.3; b.lathe(p[0] + d * math.cos(a), p[2] + d * math.sin(a), [(.03, y - .2), (.17, y), (.03, y + .2)], 's7lmp', 6)

# ================================================================ Smith Apartments, 228 South 300 East
bk('s7sm', '#c0a06a', '#ae8e5c', .52, js=.12); bk('s7sf', '#7b6249', '#6b543f', .5, js=.15); pl('s7sb', '#7c4a30', .5)
def smith(b):
    far = b.lod; X0, X1 = -1110.3, -1075.2; ZA, ZB, ZC, ZD = -16.5, -6.6, -1.9, 8.2; XC = -1098.6; H = 12.5; m = 's7sm'; P = [(X0, ZA), (X1, ZA), (X1, ZB), (XC, ZB), (XC, ZC), (X1, ZC), (X1, ZD), (X0, ZD)]; b.top(P, 12.1, 'roofwhite')
    for q in b.walls(P): q.face(0, q.L, -.8, 1.7, 0, 's7sf'); q.face(0, q.L, 1.7, H, 0, m)
    D = {**DK, 'lit': .4, 'blinds': .5}
    def bay(q, u, ys=(2.0, 5.05, 8.1)):
        for i, y in enumerate(ys):
            q.face(u - 1.25, u + 1.25, y + .05, y + 2.35, .03, m, Pat(2.5, 2.3, .04, 2.46, .04, 2.26, .12, 0, 3, 2, **{**D, 'frame': (.09, .045, .028)}), 1, 1); q.box(u - 1.8, u + 1.8, y - .28, y - .02, 0, 1.25, 's7sb', always=True)
            if not far: bars(q, [(u - 1.75, .05), (u - 1.75, 1.2), (u + 1.75, 1.2), (u + 1.75, .05)], y - .02, .95, 's7blk', .3, .015)
        q.box(u - 1.5, u + 1.5, -.6, 1.7, 0, .9, 's7sf', always=True, bottom=False)
    for z0, z1, ub, uw in ((ZC, ZD, 6.7, 2.0), (ZA, ZB, 3.2, 7.9)):
        e = E(b, z0, z1, X1); bay(e, ub); [one(e, uw - .65, uw + .65, y, y + 1.45, .03, m, 2, 2, D) for y in (2.9, 5.95, 9.)]; one(e, uw - .6, uw + .6, .3, 1.1, .06, 's7sf', 2, 1, D); e.box(.6, e.L - .6, H - .55, H - .3, 0, 1.0, 's7sb', always=True)
        if not far: e.dentils(.8, e.L - .8, H - .8, H - .55, 0, .8, .9, .3, 's7sb'); e.box(0, e.L, H - .05, H + .15, -.3, .06, 's7sb')
    for q in (S(b, XC, X1, ZB), N(b, XC, X1, ZC)):
        s = q.n[1] > 0; us = [2.2 + 3.6 * k for k in range(6)]; grid(q, 0, q.L, 1.7, 11.2, us, [2.9, 5.95, 9.], 1.2, 1.45, m, .01, 1, **{k: v for k, v in D.items()}); q.box(0, q.L, H - .5, H - .25, 0, .8, 's7sb', always=True)
    c = E(b, ZB, ZC, XC); bay(c, c.L / 2, (5.05, 8.1)); one(c, c.L / 2 - .9, c.L / 2 + .9, .2, 2.6, .05, 's7sb', 2, 1, DK)
    if not far: [q.box(u - .25, u + .25, H - .1, H + 1., -1.2, -.6, m) for q, u in ((E(b, ZC, ZD, X1), 9.4), (E(b, ZA, ZB, X1), .6))]; units(b, [(-1104., -4., 2., 2., .9)], 12.1)

# ================================================================ Piccardy, 115 South 300 East
bk('s7pi', '#5d483c', '#4b3a31', .5, js=.16, var=.5); pl('s7pc', '#d9d2c0', .54); mat('s7pt', hx('#7a5a50', .5), .85, 'slate', 2., course=.25, block=.25, joint=.012, js=.4, grime=.3); pl('s7pst', '#a59b88', .52)
def piccardy(b):
    far = b.lod; X0, X1, Z0, Z1 = -1032.8, -989.8, -279.6, -262.8; XF = -1025.6; m = 's7pi'; F = rect(X0, Z0, XF, Z1); P = [(XF, -277.6), (-997.6, -277.6), (-997.6, -279.6), (X1, -279.6), (X1, Z1), (-997.4, Z1), (-997.4, -264.6), (XF, -264.6)]; b.top(P, 13.5, 'roofwhite'); H = 13.0
    for q in b.walls(P): q.face(0, q.L, -1., 14., 0, m)
    for q in b.walls(F): q.face(0, q.L, -1., 3.1, 0, 's7pc'); q.face(0, q.L, 3.1, H if q.n[0] < .5 else 13.6, 0, m)
    # tile roof along the street, a small gable in the middle
    b.quad([(X0 - .35, H, Z0 - .3), (X0 - .35, H, Z1 + .3), (-1030., 15.2, Z1 - 1.6), (-1030., 15.2, Z0 + 1.6)], (-.55, .8, 0), 's7pt'); b.quad([(XF, 13.6, Z0 - .3), (XF, 13.6, Z1 + .3), (-1030., 15.2, Z1 - 1.6), (-1030., 15.2, Z0 + 1.6)], (.4, .9, 0), 's7pt'); [b.fan([(X0 - .35, H, z), (XF, 13.6, z), (-1030., 15.2, v)], [(0, 1, 2)], (0, .6, s), 's7pt') for z, v, s in ((Z0 - .3, Z0 + 1.6, -1), (Z1 + .3, Z1 - 1.6, 1))]
    w = Wd(b, Z0, Z1, X0); L = w.L; c = L / 2; D = {**WH, 'glass': (.13, .18, .19), 'frame': (.36, .36, .33)}; w.box(-.3, L + .3, H - .2, H + .05, 0, .4, 's7wht', always=True); w.box(c - 1.45, c + 1.45, -1., H - .4, 0, .12, m, always=True, bottom=False); gwall(w, c - 1.75, c + 1.75, 11., H + .1, 14.8, m, 's7wht', 1.6)
    for s in (-1, 1):
        a = c + s * 6.45; w.box(a - 1.5, a + 1.5, 3.1, H - .4, 0, .2, m, always=True); w.box(a - 1.55, a + 1.55, -1., 3.15, 0, .28, 's7pc', always=True, bottom=False)
        for i, y in enumerate((3.95, 7.0, 10.05)):
            one(w, a - .7, a + .7, y, y + 1.65, .22, m, 2, 1, D)
            for u in (2.35, 3.7): one(w, c + s * u - .5, c + s * u + .5, y, y + 1.65, .03, m, 2, 2, D)
        one(w, a - .7, a + .7, .7, 2.4, .3, 's7pst', 2, 2, D); [one(w, c + s * u - .5, c + s * u + .5, .7, 2.4, .06, 's7pst', 2, 2, D) for u in (2.35, 3.7)]
        if not far:
            for u in (2.35, 3.7): v = c + s * u; w.poly([(v - .5, 11.75)] + [(v + .5, 11.75)] + [(v + .5 * math.cos(t), 11.75 + .5 * math.sin(t)) for t in np.linspace(0, math.pi, 7)], .03, 's7wht')
            w.dentils(c + s * 3.2 - 1.5, c + s * 3.2 + 1.5, H - .75, H - .3, 0, .1, .32, .55, 's7pst')
    w.box(0, L, 3.0, 3.2, 0, .12, 's7pst')
    for y in (4.1, 7.2, 10.2): one(w, c - .5, c + .5, y, y + 1.55, .15, m, 2, 2, D)
    [w.poly([(c - .55, y), (c + .55, y), (c + .45, y + .55), (c, y + 1.15), (c - .45, y + .55)], .15, 's7wht') for y in (5.75, 11.8)]
    # the stone doorway with the dark name board
    w.box(c - 1.5, c + 1.5, -1., 3.3, 0, .5, 's7pst', always=True, bottom=False); one(w, c - .85, c + .85, .05, 2.55, .52, 's7blk', 2, 2, {**DK, 'frame': (.09, .045, .028)}); w.box(c - 1.05, c + 1.05, 3.35, 4.1, .4, .5, 's7blk', always=True)
    if not far: w.text('Piccardy', c, 3.55, .5, .5, .53, 's5txt', 'Segoe Script', 'normal'); [w.box(c + s * 1.35 - .14, c + s * 1.35 + .14, 3.3, 4.3, .2, .48, 's7pst') for s in (-1, 1)]

# ================================================================ Los Gables, 125 and 135 South 300 East
bk('s7gb', '#804a3e', '#724036', .5, js=.12); bk('s7gt', '#a98a66', '#967856', .5, js=.14); mat('s7gs', hx('#81766a', .48), .92, 'stone', 2., course=.42, block=.55, joint=.03, js=.6, grime=.35, alt=hx('#6f6156', .48), var=.6); pl('s7gc', '#cfc3a6'); mat('s7gd', hx('#2c3a36', .6), .9, 'slate', 2., course=.2, block=.25, joint=.012, js=.35, grime=.3); pl('s7tb', '#3a2a22', .5); pl('s7tb2', '#8a2824', .5); mat('s7gbl', hx('#3f97a8', .55), .55, 'none', 2.)
def losgables(b):
    far = b.lod; m = 's7gb'
    for z0, z1, tim, si in ((-255.6, -238.4, 's7tb', -1), (-231.9, -214.7, 's7tb2', 1)):
        X0, XF, X1 = -1032.0, -1026.2, -986.6; F = rect(X0, z0, XF, z1); B_ = rect(XF, z0 + 2.2, X1, z1 - 2.2); b.top(rect(XF, z0 + 2.2, X1, z1 - 2.2), 12.7, 'roofwhite'); W_ = {**WH, 'frame': (.62, .62, .6)}
        b.extrude(rect(-993.2, z0 + .3, X1, z1 - .3), -1., 13., 's7gt', 'roofwhite')
        for q in b.walls(B_):
            if q.n[0] > .5: continue
            if q.n[1] * si > .5: grid(q, 0, q.L, -1., 13., [2.6 + 3.9 * k for k in range(8)], [.6, 3.5, 6.4, 9.3], 1.1, 1.5, 's7gt', 0, 1, **{k: v for k, v in WH.items()}); fire(q, 14.3 if si > 0 else 18.6, [3.2, 6.1, 9.0])
            else: q.face(0, q.L, -1., 13., 0, 's7gt')
        w = Wd(b, z0, z1, X0); L = w.L; c = L / 2
        for q in b.walls(F):
            if q.n[0] < .5: q.face(0, q.L, -1., 3.7, 0, 's7gs')
            q.face(0, q.L, 3.7 if q.n[0] < .5 else 11., 12.4, 0, m)
        # steep slate roof behind the parapets
        b.quad([(X0 + .5, 12.0, z0 + .4), (X0 + .5, 12.0, z1 - .4), (-1029.6, 14., z1 - 1.8), (-1029.6, 14., z0 + 1.8)], (-.75, .65, 0), 's7gd'); b.quad([(XF, 12.5, z0 + .4), (XF, 12.5, z1 - .4), (-1029.6, 14., z1 - 1.8), (-1029.6, 14., z0 + 1.8)], (.4, .9, 0), 's7gd'); [b.tri([(X0 + .5, 12., z), (XF, 12.5, z), (-1029.6, 14., v)], (0, .7, s), 's7gd') for z, v, s in ((z0 + .4, z0 + 1.8, -1), (z1 - .4, z1 - 1.8, 1))]
        w.box(2.9, L - 2.9, -1., 12.4, 0, .35, m, always=True, bottom=False); w.box(2.85, L - 2.85, -1., 3.7, 0, .42, 's7gs', always=True, bottom=False); w.box(2.8, c - 1.7, 12.35, 12.55, -.1, .45, 's7gc'); w.box(c + 1.7, L - 2.8, 12.35, 12.55, -.1, .45, 's7gc'); w.box(2.85, L - 2.85, 3.65, 3.85, 0, .5, 's7gc')
        q = Wd(b, z0, z1, X0 - .4); gwall(q, c - 1.55, c + 1.55, 3.7, 12.3, 14.0, m, 's7gc', .6)
        for s in (-1, 1):
            u = c + s * 4.; [one(q, u - .98, u + .98, y, y + 1.55, .03, m, 4, 2, W_) for y in (4.2, 7.1, 9.9)]; one(q, u - .98, u + .98, .5, 1.9, .06, 's7gs', 4, 2, W_)
            if not far: n = 5; q.poly([(u - .98, 11.45), (u + .98, 11.45), (u + .6, 11.68), (u, 11.76), (u - .6, 11.68)], .03, 's7wht')
            # half-timbered bays at the outer ends
            a = c + s * (c - 1.35); w.box(a - 1.25, a + 1.25, 6.6, 12.0, 0, .5, 's7gc', always=True); v = Wd(b, z0, z1, X0 - .5); v.poly([(a - 1.25, 12.), (a + 1.25, 12.), (a, 14.)], 0, 's7gc'); [b.quad([v.p(a + g * 1.5, 11.8, .15), v.p(a, 14.2, .15), v.p(a, 14.2, -2.6), v.p(a + g * 1.5, 11.8, -2.6)], v.N(g * .8, .6, 0), 's7gd') for g in (-1, 1)]
            [one(v, a - .7, a + .7, y, y + 1.4, .04, 's7wht', 2, 2, W_) for y in (7.0, 9.8)]; one(w, a - .8, a + .8, 4.2, 5.8, .03, m, 3, 2, W_); one(w, a - .8, a + .8, .5, 1.8, .08, 's7gs', 3, 2, W_); v.box(a - 1.3, a + 1.3, 6.45, 6.7, -.5, .06, tim, always=True)
            if not far: [v.box(p - .08, p + .08, y0, y1, 0, .05, tim) for p, y0, y1 in ((a - 1.17, 6.7, 12.), (a + 1.17, 6.7, 12.), (a - .85, 8.6, 9.6), (a - .3, 8.6, 9.6), (a + .3, 8.6, 9.6), (a + .85, 8.6, 9.6), (a, 11.5, 13.9), (a - .5, 11.5, 12.9), (a + .5, 11.5, 12.9))]; [v.box(a - 1.25, a + 1.25, y, y + .14, 0, .055, tim) for y in (8.5, 9.6, 11.4)]
            w.box(c + s * 5.1 - .7, c + s * 5.1 + .7, 12.4, 13.7, -1.6, -.9, m, always=True)
        # middle: pointed strip of windows in stone, over the rubble porch with its pointed door
        [one(q, c - .65, c + .65, y, y + 1.45, .03, 's7gc', 2, 2, {**W_, 'glass': (.12, .20, .32)}) for y in (7.0, 9.7)]; q.face(c - .65, c + .65, 8.5, 9.65, .03, 's7gc'); H_ = Hole(c, 9.7, 1.3, 2.9, 3); q.poly([(c - .65, 11.2), (c + .65, 11.2), (c + .4, 12.1), (c, 12.6), (c - .4, 12.1)], .03, 's7wht')
        if not far: h = Hole(c, 6.6, 1.35, 6., 3); R, V = h.ring(6), h.ring(6, .2); q.band(R[1:] + R[:1], V[1:] + V[:1], .06, 's7gc')
        q.box(c - 2.4, c + 2.4, -1., 6.0, 0, .9, 's7gs', always=True, bottom=False); q.box(c - 2.5, c + 2.5, 5.95, 6.15, 0, 1., 's7gc', always=True); d = Wd(b, z0, z1, X0 - 1.3); aw(d, c, 1.2, 1.9, 3.6, .02, 's7gs', 3, 2, 3, 's7gc', .28, DK); d.box(c - 2.4, c + 2.4, -1., 1.2, 0, 2.2, 's7gs', always=True, bottom=False)
        if not far: d.box(c - 1.75, c + 1.75, 5.1, 5.75, .02, .08, 's7gbl'); d.text('NOW LEASING', c, 5.28, .3, .08, .1, 's5txt', 'DejaVu Serif', 'bold'); bars(d, [(c - 2.35, .1), (c - 2.35, 2.1), (c + 2.35, 2.1), (c + 2.35, .1)], 1.2, .95, 's7blk', .3); [q.box(c + s * 4. - .3, c + s * 4. + .3, 2.5, 3.1, .02, .09, 's7gc') for s in (-1, 1)]
    # the low hall between: a wide white arch under battlements
    z0, z1 = -238.5, -231.8; b.top(rect(-1031.4, z0 - .1, -1015.6, z1 + .1), 4.6, 'tnroof'); E(b, z0, z1, -1015.6).face(0, z1 - z0, -1., 4.7, 0, m); w = Wd(b, z0, z1, -1031.4); L = w.L; c = L / 2; w.face(0, L, -1., 5.2, 0, m); w.face(0, L, -1., 2.1, .03, 's7gs')
    w.poly([(c - 3.05, 2.1), (c + 3.05, 2.1)] + [(c + 3.05 * math.cos(t), 2.1 + 2.75 * math.sin(t)) for t in np.linspace(0, math.pi, 7 if far else 15)], .04, 's7wht'); [one(w, a, d, .55, 2.05, .06, 's7gs', 3, 2, WH) for a, d in ((c - 2.9, c - 1.1), (c + .9, c + 2.9))]; w.face(c - .95, c - .1, 0, 2.05, .06, 's7wht'); w.face(c, c + .8, 0, 2.05, .06, 's7lr')
    if not far: w.merlons(0, L, 5.2, 5.65, -.3, .05, .95, .5, m, .05)

# ================================================================ Palace Apartments, 145 South 300 East
bk('s7pa', '#8c5241', '#7b4638', .5, js=.12)
def palace(b):
    far = b.lod; X0, X1, Z0, Z1 = -1032.6, -1000.4, -208.4, -191.2; m = 's7pa'; H = 13.0; P = rect(X0, Z0, X1, Z1); b.top(P, 12.4, 'roofwhite'); b.extrude(rect(X1, -206.2, -997.4, -193.4), -1., 11.2, m, 'roofwhite')
    D = {**DK, 'lit': .4, 'blinds': .55, 'frame': (.45, .45, .42)}
    for q in b.walls(P):
        if abs(q.n[1]) > .5: us = [2.4 + 3.1 * k for k in range(10)]; grid(q, 0, q.L, -1., H, us, [1.95, 5.1, 8.25], 1.0, 1.7, m, 0, 1, **{k: v for k, v in D.items()}); [one(q, u - .5, u + .5, .1, .8, .03, m, 1, 1, D) for u in us]; [q.box(u - .55, u + .55, 1.82, 1.95, 0, .08, 's7gc') for u in us]; fire(q, 10.2, [5., 8.15]); fire(q, 22.6, [5., 8.15])
        else: q.face(0, q.L, -1., H, 0, m)
        q.box(0, q.L, H - .12, H + .05, -.3, .05, 's7pst', always=True)
    # the white porch over the whole front: three decks between square columns
    o = 3.2; w = Wd(b, Z0, Z1, X0); a, c = 2.0, w.L - 2.0; f = Wd(b, Z0, Z1, X0 - o); C = [a + .4, a + .4 + (c - a - .8) / 3, a + .4 + 2 * (c - a - .8) / 3, c - .4]
    for y0, y1, e in ((4.0, 4.6, 0), (7.2, 7.8, 0), (10.6, 11.2, .7)): w.box(a - e, c + e, y0, y1, 0, o + e, 's7wht', always=True)
    b.top([(X0 - o - .7, Z0 + a - .7), (X0, Z0 + a - .7), (X0, Z0 + c + .7), (X0 - o - .7, Z0 + c + .7)], 11.22, 'roofwhite')
    for u in C:
        for y0, y1 in ((-1., 4.), (4.6, 7.2), (7.8, 10.6)): w.box(u - .4 + (.05 if y0 > 0 else 0), u + .4 - (.05 if y0 > 0 else 0), y0, y1, o - .75, o, 's7wht', always=True, bottom=False)
    for i in range(3):
        u0, u1 = C[i] + .4, C[i + 1] - .4; m0 = (u0 + u1) / 2
        for k, y in enumerate((1.35, 4.6, 7.8)):
            if i == 1 and k == 0: one(w, m0 - 1.1, m0 + 1.1, .3, 3.1, .04, 's7gc', 3, 2, DK); continue
            if k == 0: w.box(u0 - .8, u1 + .8, .95, 1.35, 0, o - .15, 's7wht', always=True); one(w, m0 - 1., m0 + 1., .1, .85, .03, m, 2, 1, D)
            one(w, m0 - 1.35, m0 + .1, y + .65, y + 2.3, .04, 's7gc', 1, 2, D); one(w, m0 + .5, m0 + 1.35, y + .05, y + 2.3, .04, 's7gc', 1, 1, DK); bars(f, [(u0, -.3), (u1, -.3)], y, .95, 's7blk', .16, .018)
    for y in (1.95, 5.1, 8.25): [one(w, u - .75, u + .75, y, y + 1.65, .03, 's7gc', 1, 2, D) for u in (1.0, w.L - 1.0)]
    w.box(C[1] + .4, C[2] - .4, -1., .3, 0, o + .4, 's7con', always=True, bottom=False)

# ================================================================ McRae House, 452 East 500 South
bk('s7mb', '#6e3e39', '#613531', .5, js=.14); pl('s7me', '#d9d0ae', .52); mat('s7mrf', hx('#a39c92', .5), .9, 'slate', 2., course=.16, block=.3, joint=.012, js=.3, grime=.3)
def mcrae(b):
    far = b.lod; h = Home(b, 1303.9, 1303.9, 's7mb', 's7me', 1.0); h.H(-667.2, 659.6, -654.7, 673., 7.4, 10.2, 5.6, 's7mrf'); X0, X1, Z0 = -666.2, -655.7, 660.6; n = N(b, X0, X1, Z0); L = n.L; c = L / 2; BR = {**WH, 'glass': (.18, .22, .26)}
    b.extrude(rect(-663.4, 672., -655.6, 675.8), -.6, 6.6, 's7mb', 'roofwhite'); [b.box(x, 6.8, 665.2, .75, 4.1, .75, 's7mb') for x in (X0 + .2, X1 - .2)]; [b.box(x, 10.9, 665.2, .95, .2, .95, 's7me') for x in (X0 + .2, X1 - .2)]
    [one(n, u - 1.05, u + 1.05, 4.9, 6.5, .03, 's7me', 2, 1, BR) for u in (c - 3.2, c + 3.2)]; one(n, c - .95, c + .95, 4.4, 6.5, .03, 's7me', 3, 2, BR); one(n, c - 4.6, c - 2., 1.3, 3.1, .03, 's7me', 3, 1, BR); one(n, c + 2., c + 4.6, 1.3, 3.1, .03, 's7me', 3, 1, BR); one(n, c - 1., c + 1., .75, 3.0, .03, 's7dkr', 3, 1, DK)
    # porch: cream columns on brick piers, lettered beam, iron rail above
    P = rect(X0 - .3, 657.2, X1 + .3, Z0); at = len(b.P); b.top(P, 4.2, 'tnroof'); b.top(P, 3.4, 's7me', down=True, ao=.6); [q.box(0, q.L, 3.4, 4.2, -.1, 0, 's7me', always=True) for q in b.walls(P)]; b.free.append((at, len(b.P))); b.extrude(rect(X0 - .1, 657.5, X1 + .1, Z0), -.7, .75, 's7mb', 'tnslab'); f = N(b, X0 - .3, X1 + .3, 657.2); m = f.L / 2
    for g in ((.5,), (m - 1.75, m - 1.25), (m + 1.25, m + 1.75), (f.L - .5,)):
        k = sum(g) / len(g); f.box(k - .5, k + .5, -.7, 1.6, -.9, -.12, 's7mb', always=True, bottom=False); [f.box(u - .15, u + .15, 1.6, 3.4, -.65, -.35, 's7me', always=True, bottom=False) for u in g]
    if not far:
        bars(f, [(.1, -3.2), (.1, -.15), (f.L - .1, -.15), (f.L - .1, -3.2)], 4.2, .85, 's7blk', .18, .02); [f.box(a, d, .75, 1.45, -.45, -.3, 's7mb') for a, d in ((1., m - 2.), (m + 2., f.L - 1.))]; [f.box(m - 1.1, m + 1.1, -.7, .75 - .19 * i, -.1 + .3 * (i - 1), -.1 + .3 * i, 's7con', bottom=False) for i in range(1, 4)]
        f.dentils(.3, f.L - .3, 3.25, 3.4, -.1, .02, .8, .3, 's7me')
    # wide low dormer
    q = N(b, X0, X1, 662.3); q.box(c - 1.8, c + 1.8, 8.2, 9.4, -2., 0, 's7me', always=True); one(q, c - 1.5, c + 1.5, 8.5, 9.2, .02, 's7blk', 3, 1, BR); q.box(c - 2.2, c + 2.2, 9.35, 9.5, -2.4, .45, 's7me', always=True)

# ================================================================ University Ward Chapel, 160 University Street
bk('s7wb', '#d8c79c', '#cbb98c', .54, js=.08, var=.25, grime=.25); pl('s7wc', '#e8dfc2', .55); mat('s7mt', hx('#5c9b95', .55), .5, 'plaster', 1., grime=.5); mat('s7mb2', hx('#26406a', .6), .5, 'plaster', .8, grime=.6); mat('s7mg', hx('#d3ae5a', .6), .5, 'plaster', .8, grime=.4); mat('s7mre', hx('#93392f', .6), .5, 'plaster', .8, grime=.6)
def teeth(w, a, c, y, h=.85, step=.62):
    """The parapet's stepped, toothed band."""
    w.box(a, c, y, y + h * .7, -.3, .12, 's7wc', always=True)
    if not w.s.lod: w.merlons(a, c, y + h * .7, y + h, -.2, .12, step, .5, 's7wc'); w.dentils(a, c, y - .3, y, 0, .1, step, .45, 's7wc')
def uward(b):
    far = b.lod; m = 's7wb'; X0, X1, Z0, Z1 = 1445., 1472.4, -205., -193.6; P = rect(X0, Z0, X1, Z1); b.top(P, 10., 'roofwhite'); zr = (Z0 + Z1) / 2; [b.quad([(X0, 10.05, z), (X1 - .4, 10.05, z), (X1 - .4, 11., zr), (X0, 11., zr)], (0, 1, s * .2), 'tnroof') for z, s in ((Z0 + .8, -1), (Z1 - .8, 1))]
    e, s, n, w = E(b, Z0, Z1, X1), S(b, X0, X1, Z1), N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0); L = e.L; c = L / 2; [q.face(0, q.L, -2., 10.1, 0, m) for q in (s, n)]; w.face(0, w.L, 0, 11., 0, m)
    for q in (s, n):
        teeth(q, 0, q.L, 10.0)
        for i in range(8): u = 1. + 3.75 * i; q.box(min(u, q.L - .7) - .35, min(u, q.L - .7) + .35, -2., 9.6, 0, .5, m, always=True, bottom=False)
    # east front: the picture in its arch over the white doors, between broad piers
    e.poly([(0, -1.5), (L, -1.5), (L, 10.6), (c, 11.5), (0, 10.6)], 0, m); [e.box(a, a + 1.7, -1.5, 10.3, 0, .55, m, always=True, bottom=False) for a in (0, L - 1.7)]
    for a, d, y, v in ((0, c, 10.5, 11.4), (c, L, 11.4, 10.5)):
        e.quad([(a, y - .5, .14), (d, v - .5, .14), (d, v + .35, .14), (a, y + .35, .14)], e.N(), 's7wc'); e.quad([(a, y + .35, .14), (d, v + .35, .14), (d, v + .35, -.4), (a, y + .35, -.4)], e.N(0, 1, 0), 's7wc')
        if not far: k = 8; [e.box(a + (d - a) * (i + .25) / k, a + (d - a) * (i + .75) / k, (yy := y + (v - y) * (i + .5) / k + .3), yy + .4, -.2, .14, 's7wc') for i in range(k)]
    H_ = Hole(c, 4.1, 6.2, 6.0, 2); R = H_.ring(10); e.poly(R, .03, 's7mt'); e.band(R[1:] + R[:1], (V := H_.ring(10, .3))[1:] + V[:1], .1, 's7wc')
    if far: e.face(c - .6, c + .6, 5.4, 8.6, .05, 's7wht'); e.face(c - 3., c + 3., 4.2, 5.6, .05, 's7mb2')
    else:
        e.poly([(c - 3.0, 4.15), (c + 3.0, 4.15), (c + 3.0, 6.), (c + 2., 6.6), (c + 1.1, 5.9), (c - 1.1, 5.9), (c - 2., 6.6), (c - 3., 6.)], .045, 's7mb2'); e.poly(ell(c, 8., 1.5, 1.7, 14), .045, 's7mg'); e.poly([(c - .75, 5.), (c + .75, 5.), (c + .5, 7.2), (c + 1.3, 8.1), (c + 1.1, 8.3), (c + .35, 7.9), (c - .35, 7.9), (c - 1.1, 8.3), (c - 1.3, 8.1), (c - .5, 7.2)], .06, 's7wht'); e.disc(c, 8.25, .26, .05, .07, 's7tan2', 8)
        for i in range(12):
            u = c - 2.75 + .5 * i
            if abs(u - c) < .8: continue
            y = 5.5 + .5 * abs(math.sin(i * 2.1)); e.poly([(u - .22, 4.2), (u + .22, 4.2), (u + .17, y), (u - .17, y)], .055, ('s7mre', 's7mg', 's7mt', 's7wht')[i % 4]); e.disc(u, y + .15, .15, .05, .065, 's7tan2', 6)
    e.box(c - 1.7, c + 1.7, -1., 3.6, 0, .18, 's7wc', always=True, bottom=False); one(e, c - 1.15, c + 1.15, .3, 3.0, .2, 's7wht', 2, 3, {**WH, 'glass': (.5, .5, .48), 'mirror': .05, 'lit': .1}); e.box(c - 2.4, c + 2.4, -1.5, .3, 0, 1.5, 's7con', always=True, bottom=False); [e.box(c - 2.4, c + 2.4, -1.5, .3 - .17 * i, 1.5 + .32 * (i - 1), 1.5 + .32 * i, 's7con', bottom=False) for i in range(1, 4)] if not far else None
    # the wing of two storeys, the low glass link
    W_ = [(1432., -206.4), (1445., -206.4), (1445., -193.6), (1451.4, -193.6), (1451.4, -167.6), (1432., -167.6)]; b.top(W_, 8.2, 'tnroof'); [q.face(0, q.L, -3.4, 8.3, 0, m) for q in b.walls(W_)]; q = E(b, -187., -167.6, 1451.4); teeth(q, 0, q.L, 8.2, .75); us = [1.6 + 3.2 * k for k in range(6)]; [q.face(u - 1.05, u + 1.05, y, y + 1.9, .03, m, Pat(1.05, 1.9, .1, .95, .05, 1.85, .12, 0, 2, 3, **BL), 2, 1) for u in us for y in (1.3, 5.2)]; [q.box(u + 1.35, u + 1.85, -1.5, 8.1, 0, .22, m, always=True, bottom=False) for u in us[:-1]]
    K = rect(1451.4, -193.7, 1464.2, -186.8); b.top(K, 4.3, 'roofwhite'); [r.face(0, r.L, -1.5, 4.5, 0, 's7wc') for r in b.walls(K) if r.n[1] > .5 or r.n[0] > .5]; r = E(b, -193.7, -186.8, 1464.2); one(r, .4, 6.6, .4, 3.7, .03, 's7wht', 6, 1, {**BL, 'frame': (.5, .5, .48)}); r = S(b, 1451.4, 1464.2, -186.8); one(r, 6., 12.4, .4, 3.7, .03, 's7wht', 6, 1, {**BL, 'frame': (.5, .5, .48)}); one(r, 1.4, 4.8, .1, 2.9, .03, 's7wht', 4, 1, DK); r.box(.4, 5.8, 3.3, 3.6, 0, 2.4, 's7wc', always=True); [r.box(u - .1, u + .1, -1., 3.3, 2.1, 2.3, 's7wc') for u in (.7, 5.5)]

# ================================================================ Kahve Cafe and The Wise Dragonfly, 57 South 600 East
bk('s7kb', '#975a48', '#864e3e', .5, js=.14); pl('s7ko', '#8f8c72', .5); pl('s7ke', '#4c4a3a', .5); mat('s7kr', hx('#d9803f', .6), .6, 'none', 2.); pl('s7kc', '#cfcab2', .52)
def kahve(b):
    far = b.lod; m = 's7kb'; h = Home(b, 1334.0, 1334.0, m, 's7ke', .75); h.H(-302.9, -416.9, -285.4, -404.9, 7.3, 10.1, 5.9, 's7hr'); b.box(-294., 8.4, -414.4, .7, 2.7, .7, m); X, Z0, Z1 = -302.25, -416.2, -405.45; w = Wd(b, Z0, Z1, X); L = w.L; w.box(5.3, L, -.6, 7.3, 0, .35, m, always=True, bottom=False)
    if not far: [w.box(a, a + .5, .2 + .72 * i, .2 + .72 * i + .45, .35, .42, m) for a in (5.32, L - .5) for i in range(10)]
    v = Wd(b, Z0, Z1, X - .35); G_ = {**BL, 'frame': (.17, .16, .10), 'glass': (.30, .32, .32)}; one(v, 7.6, 9.3, 4.7, 6.9, .03, 's7ko', 2, 2, G_); one(w, 2.4, 4.0, 4.9, 6.5, .03, 's7ko', 2, 1, G_); one(w, 2.2, 4.8, .9, 3.2, .03, 's7blk', 3, 1, SH); one(v, 6.4, 9.2, 1.4, 3.1, .03, 's7ko', 2, 1, BL)
    # the porch over the full width, balcony on top
    D = 3.2; at = len(b.P); w.box(-.2, 9.3, 3.35, 4.0, 0, D, 's7ko', always=True); w.box(-.35, 9.45, 4.0, 4.14, 0, D + .15, 's7ke', always=True); b.free.append((at, len(b.P))); w.box(-.1, 9.2, -.6, .9, 0, D - .1, 's7kb', always=True, bottom=False)
    for u in (.15, 2.75, 5.9, 8.95):
        w.box(u - .28, u + .28, .9, 1.75, D - .6, D - .04, 's7ko', always=True); p = w.p(u, 0, D - .32); b.lathe(p[0], p[2], [(.18, 1.75), (.19, 2.3), (.15, 3.2), (.24, 3.35)], 's7kc', 8 if not far else 4); w.box(u - .24, u + .24, 4.14, 5.2, D - .5, D - .02, 's7ko', always=True)
    f = Wd(b, Z0, Z1, X - D)
    for y, us in ((.9, ((.45, 2.45), (6.2, 8.65))), (4.14, ((.4, 2.5), (3., 5.65), (6.15, 8.7)))):
        for a, d in us:
            if far: f.face(a, d, y + .1, y + .9, -.25, 's7ko'); continue
            f.box(a, d, y + .8, y + .92, -.32, -.18, 's7ko'); f.box(a, d, y + .1, y + .2, -.3, -.2, 's7ko'); k = round((d - a) / .22); [f.box(a + (d - a) * (i + .3) / k, a + (d - a) * (i + .7) / k, y + .2, y + .8, -.28, -.22, 's7ko') for i in range(k)]
    f.box(3., 5.6, 4.3, 5.2, -.16, -.1, 's7kr', always=True); f.box(6.7, 8.2, 4.55, 5.15, -.16, -.1, 's7od', always=True); f.face(.6, 4.2, 3.42, 3.95, .02, 's7kc')
    if not far:
        f.text('Kahve', 4.3, 4.5, .42, -.1, -.08, 's7blk', 'DejaVu Serif', 'normal'); f.text('CAFE', 4.3, 4.36, .1, -.1, -.08, 's7blk', 'Arial', 'normal'); f.text('The Wise', 2.6, 3.52, .36, .02, .04, 's7blk', 'Times New Roman', 'bold')
        f.quad([(3., .9, 0), (4.2, .9, 0), (4.2, 0, 3.6), (3., 0, 3.6)], f.N(0, .97, .25), 's7con'); [f.box(4.5, 5.6, -.6, .9 - .18 * i, .3 * (i - 1), .3 * i, 's7con', bottom=False) for i in range(1, 6)]
        x, z = -309.6, -414.6; b.lathe(x, z, [(.14, -.4), (.07, .4), (.06, 3.)], 's7blk', 6)
        for d, y in ((0, 3.), (-.5, 2.7), (.5, 2.7)): b.lathe(x, z + d, [(.10, y), (.2, y + .42)], 's7lmp', 6, flat=True); b.lathe(x, z + d, [(.26, y + .42), (.04, y + .65)], 's7blk', 6, flat=True)
        b.bar((x, 2.65, z - .5), (x, 2.65, z + .5), .03, 's7blk')

# ================================================================ Oasis Cafe and Golden Braid Books, 151 South 500 East
mat('s7ox', hx('#aa8860', .5), .92, 'plaster', 2., grime=.45); pl('s7og', '#4d6a55', .5); mat('s7ot', hx('#a8604a', .5), .85, 'metal', 2., course=99., block=.45, joint=.03, js=.3, grime=.3); mat('s7ow2', hx('#7d5f42', .5), .85, 'wood', 1.6, grime=.35)
def oasiscafe(b):
    far = b.lod; X0, X1, Z0, Z1 = -544.3, -517.9, -198.3, -160.6; m = 's7ox'; P = rect(X0, Z0, X1, Z1); b.top(P, 5.0, 'roofwhite'); [q.face(0, q.L, -1.6, 5.3, 0, m) for q in b.walls(P)]
    b.extrude(rect(-521.4, -198.3, -513.4, -186.2), -.4, 8.3, m, 'roofwhite'); C = rect(-544.3, -198., -538.2, -192.); b.extrude(C, 5., 6.1, m, None); b.frustum(C, 6.1, [(-541.2, -195.)], 7.3, 's7ot'); b.extrude(rect(-544.5, -202., -540.2, Z0), -1., 4.8, m, 'tnroof')
    for z in (-187.8, -173.): R = rect(-529.6, z - 2.4, -524.4, z + 2.4); b.extrude(R, 5., 5.6, m, None); b.frustum(R, 5.6, [(-527., z)], 7.4, 's7ot')
    # west side: windows with green frames under the long boarded terrace roof
    w = Wd(b, Z0, Z1, X0); L = w.L; g = {**SH, 'frame': (.05, .095, .065), 'lit': .8}
    for i in range(8): u = 3. + 4.55 * i; one(w, u - .9, u + .9, .85, 2.95, .03, 's7og', 3, 3, g) if i != 4 else one(w, u - .95, u + .95, .02, 2.7, .03, 's7og', 2, 3, g)
    D = 3.9; at = len(b.P); w.quad([(-3.6, 3.35, D), (L, 3.35, D), (L, 4.1, 0), (-3.6, 4.1, 0)], w.N(0, .98, .2), 's7ot'); w.quad([(L, 3.25, D), (-3.6, 3.25, D), (-3.6, 4., 0), (L, 4., 0)], (0, -1, 0), 's7ow2', ao=.7); w.box(-3.6, L, 3.1, 3.36, D - .1, D + .02, 's7ow2', always=True); b.free.append((at, len(b.P)))
    for a, d in ((-3.4, 16.), (19.4, L - .1)): w.box(a, d, -.6, .8, D - .4, D - .1, m, always=True, bottom=False)
    n = 12; [w.box(u - .11, u + .11, -.6, 3.15, D - .36, D - .14, 's7ow2') for u in [-3.3 + (L + 3.2) * i / n for i in range(n + 1)]]
    if not far: [basket(w, u, 2.2, D + .3) for u in [-3.3 + (L + 3.2) * i / n for i in range(0, n + 1, 2)]]; [w.box(5.3 + 4.55 * i - .08, 5.3 + 4.55 * i + .08, 2.5, 2.8, 0, .15, 's7lmp') for i in range(7)]

LANDMARKS = [
    LM('gourmandise', 'Gourmandise', (-1108., 39.5), 1304.3, gourmandise, 240, [(-1086., 40.), (-1108., 50.), (-1127., 40.), (-1108., 29.)], 152963645),
    LM('salt_and_olive', 'Salt & Olive', (-1099., 91.), 1304.8, saltolive, 200, [(-1072., 91.), (-1099., 101.), (-1126., 91.)], 595951539),
    LM('fountain_records_202e', 'Fountain Records, Baby\'s Bagels and Taco Taco', (-1265., 664.), 1297.8, fountain, 270, [(-1270., 651.), (-1279., 662.), (-1259., 651.), (-1265., 677.)], 593161470, 593160840),
    LM('the_leonardo', 'The Leonardo', (-1227.5, 585.), 1299.2, leonardo, 230, [(-1230., 563.), (-1230., 612.), (-1264., 585.), (-1191., 585.)], 35919623),
    LM('oquirrh_368e', 'Oquirrh Restaurant', (-870.5, -303.), 1317.2, oquirrh, 220, [(-870., -313.), (-870., -293.), (-879., -303.)], 595951112),
    LM('hope_lodge', 'Hope Lodge', (-880., -374.), 1318.0, hopelodge, 290, [(-900., -350.), (-900., -378.), (-833., -380.), (-875., -390.), (-848., -347.)], 595951310),
    LM('st_mark_cathedral', 'Cathedral Church of St. Mark', (-1201., -393.), 1313.5, stmark, 290, [(-1214., -353.), (-1200., -352.), (-1204., -370.), (-1175., -400.), (-1200., -431.)], 595952116, 1422963361),
    LM('first_united_methodist', 'First United Methodist Church', (-1264., -48.), 1305.8, methodist, 290, [(-1272., -72.), (-1279., -50.), (-1258., -26.), (-1248., -50.)], 595951428),
    LM('sts_peter_and_paul', 'Saints Peter and Paul Orthodox Church', (-1010., 314.), 1303.5, peterpaul, 280, [(-1037., 314.), (-1005., 323.), (-986., 314.), (-1005., 306.)], 595951339),
    LM('trinity_ame', 'Trinity A.M.E. Church', (-1166., 846.), 1297.2, trinity, 240, [(-1168., 860.), (-1157., 846.), (-1175., 846.), (-1166., 834.)], 593162453),
    LM('hollywood_apartments', 'Hollywood Apartments', (-1190., -291.), 1311.2, hollywood, 240, [(-1190., -313.), (-1190., -269.), (-1202., -290.)], 595951781),
    LM('lincoln_arms', 'Lincoln Arms Apartments', (-1171.7, -296.), 1312.0, lincoln, 220, [(-1172., -312.), (-1172., -281.)], 595951131),
    LM('ashby_apartments', 'Ashby Apartments', (-889., -291.), 1317.0, ashby, 220, [(-889., -312.), (-898., -290.), (-881., -290.), (-889., -271.)], 595951434),
    LM('smith_apartments', 'Smith Apartments', (-1092.7, -4.), 1305.5, smith, 270, [(-1072., -4.), (-1090., -19.), (-1090., 11.), (-1113., -4.)], 595952043),
    LM('piccardy_apartments', 'Piccardy Apartments', (-1011., -271.), 1311.9, piccardy, 260, [(-1036., -272.), (-1010., -283.), (-1010., -260.), (-987., -272.)], 595951077),
    LM('los_gables', 'Los Gables Apartments', (-1009., -235.), 1311.0, losgables, 290, [(-1036., -247.), (-1036., -223.), (-1005., -258.), (-1005., -212.), (-984., -235.)], 595951169, 595952100),
    LM('palace_apartments', 'Palace Apartments', (-1016., -200.), 1309.9, palace, 270, [(-1039., -200.), (-1015., -211.), (-1015., -188.), (-995., -200.)], 595952137),
    LM('mcrae_house', 'McRae House', (-660.7, 666.5), 1303.9, mcrae, 240, [(-660., 654.), (-669., 665.), (-652., 665.), (-660., 679.)], 593161125),
    LM('university_ward_chapel', 'University Ward Chapel', (1451., -187.), 1407.0, uward, 280, [(1476., -199.), (1455., -165.), (1429., -185.), (1458., -183.)], 471854922),
    LM('kahve_cafe', 'Kahve Cafe and The Wise Dragonfly', (-295., -411.), 1334.0, kahve, 260, [(-308., -411.), (-295., -403.), (-295., -419.), (-282., -411.)], 595951426),
    LM('oasis_cafe', 'Oasis Cafe and Golden Braid Books', (-531., -180.), 1319.0, oasiscafe, 270, [(-551., -181.), (-530., -204.), (-511., -181.), (-530., -158.)], 18429048, 1431833758),
]
