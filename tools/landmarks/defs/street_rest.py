# Street buildings that still had no model of their own: 400 South by 850 East, Deseret Building, Sinclair, 207 S 600 E, 1002 E South Temple, 24 S 1100 E, 275 S 400 E, 734 E 200 S,
# Fine Arts West, Maverik 508 E, Junior League, 722 E, the first houses east of 600 East, the Wilshire, three houses on 500 South, 261 E 300 S, 351 S 300 E.
# Plan: OSM set right by the lidar's edges; heights and roofs: lidar. Faces: docs/observed_*.md with their films (looked at in the player only) and, for 351 S, a photograph on Wikimedia
# Commons (Farragutful, looked at on the page only). A face that no picture shows is a plain wall.
import kit
from kit import *
from defs.apartments import cheek, flat, bars
from defs.trolley_north import units, ell, clawn, G, osm, Home
from defs.south4th_east import S, E, Wd, N, one, wallpq, LM, DK, RM
from defs.south4th_mid import *
from defs.side_200_500e import aw, rose, box4, WH, BL, SH, NO
from defs.main_street import row, wins, trims, ST, SW, OF

pl('r1wt', '#e4e2da', .55); pl('r1wtw', '#d9d6cc', .52); pl('r1dk', '#2e2f33', .5); mat('r1blk', (.018, .018, .02), .5, 'none', 2.); pl('r1con', '#b4b0a6', .5); mat('r1gls', (.05, .06, .07), .15, 'none', 2.)
mat('r1let', hx('#f0eee6', .75), .6, 'none', 2.); kit.GLOW.add('r1let'); mat('r1red', hx('#c0282c', .6), .6, 'none', 2.); mat('r1gold', hx('#c79a3c', .6), .5, 'none', 2.); mat('r1rl', hx('#8d9296', .5), .45, 'metal', 2.); mat('r1grn', hx('#17865a', .55), .5, 'none', 2.)
def roofmat(n, c): mat(n, c, .92, 'plaster', 2., course=.14, block=.33, joint=.012, js=.4, grime=.3, alt=tuple(v * .8 for v in c), var=.3)
roofmat('r1rg', (.17, .17, .165)); roofmat('r1rlt', (.40, .39, .36)); roofmat('r1rbr', (.185, .125, .095)); roofmat('r1rtn', (.22, .185, .145)); roofmat('r1rgb', (.15, .135, .12)); roofmat('r1rdk', (.085, .088, .095))
DG = dict(frame=(.04, .04, .045), glass=(.12, .15, .165), mirror=.26, lit=.5, cool=.35, blinds=.1); WG = dict(frame=(.56, .56, .53), glass=(.16, .20, .22), mirror=.22, lit=.32, cool=.1, blinds=.45)

def sides(b, x0, z0, x1, z1): return N(b, x0, x1, z0), E(b, z0, z1, x1), S(b, x0, x1, z1), Wd(b, z0, z1, x0)
_bars = bars
def bars(w, *a, **k):
    """A railing hangs between its posts: it must not be drawn down to the ground."""
    n = len(w.s.P); _bars(w, *a, **k); w.s.free.append((n, len(w.s.P)))
def out(b, p, q, inn):
    """The wall between p and q that looks away from inn."""
    t = (q[0] - p[0], q[1] - p[1]); return Wall(b, q, p) if -t[1] * (inn[0] - p[0]) + t[0] * (inn[1] - p[1]) < 0 else Wall(b, p, q)
def win(w, u, y, W, H, m, st=WG, px=1, py=2, c='r1wt', arch=0, lint=True): wins(w, [u], y, W, H, m, st, px, py, None if w.s.lod else c, c if lint and not w.s.lod and not arch else None, arch, .1, .14, .02, .1)
def grid(q, u0, u1, y0, y1, m, n, f, W, H, st=DG, px=1, py=1, d=.14, o=0., arch=0, s=None):
    c, h = (u1 - u0) / n, (y1 - y0) / f; s = (h - H) / 2 if s is None else s; q.face(u0, u1, y0, y1, o, m, Pat(c, h, (c - W) / 2, (c + W) / 2, s, s + H, d, arch, px, py, **st), n, f)
def bare(h):
    """The roof only: the walls of the next roof are drawn apart."""
    class _: pass
    o = h.box; h.box = lambda *a, **k: None
    def back(): h.box = o
    return back
def pgable(h, x0, x1, z0, z1, e, t, roof, board, post=(), f=.5, pm='r1wt', wp=.22, way=1, vb=.3, bm='r1wt', fm='r1con'):
    """An open porch under a gable, front at z1 (way 1, south) or z0 (way -1, north): roof, gable field, posts, floor."""
    b, d, c = h.b, h.dy, (x0 + x1) / 2; F = z1 if way > 0 else z0; K = z0 if way > 0 else z1; zf = F - way * .35
    h.slab([(x0, e + d, z0), (x0, e + d, z1), (c, t + d, z1), (c, t + d, z0)], roof); h.slab([(x1, e + d, z0), (x1, e + d, z1), (c, t + d, z1), (c, t + d, z0)], roof)
    b.tri([(x0, e + d - .05, zf), (x1, e + d - .05, zf), (c, t + d - .05, zf)], (0, 0, way), board, uv=[(x0 - c, e), (x1 - c, e), (0, t)])
    for g, x in ((-1, x0), (1, x1)): b.quad([(x, e + d - vb, F), (x, e + d + .02, F), (c, t + d + .02, F), (c, t + d - vb, F)], (0, 0, way), bm)
    if b.lod: return zf
    b.quad([(x0, e + d - .06, z0), (x1, e + d - .06, z0), (x1, e + d - .06, z1), (x0, e + d - .06, z1)], (0, -1, 0), bm, ao=.6)
    b.box(c, d - 1.2, (K + zf) / 2, x1 - x0 - .5, f + 1.2, abs(zf - K), fm, 'r1con'); b.box(c, e + d - .4, zf, x1 - x0 - .3, .35, .22, bm)
    for x in post: b.box(x, d + f, zf, wp, e - f - .3, wp, pm)
    return zf
def loft(b, P, m, k=8, side=(1, 0, 0)):
    """A smooth body along a line in an upright plane: P = [(x, y, z, r)], side: across that plane."""
    P = [np.array(p, float) for p in P]; s = np.array(side, float); R = []
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)][:3] - P[max(i - 1, 0)][:3]; t /= np.linalg.norm(t); u = np.cross(t, s); u /= np.linalg.norm(u); R.append([(tuple(p[:3] + p[3] * (math.cos(a) * s + math.sin(a) * u)), tuple(math.cos(a) * s + math.sin(a) * u)) for a in [2 * math.pi * j / k for j in range(k)]])
    for A, C in zip(R, R[1:]):
        for j in range(k): l = (j + 1) % k; q = [A[j], A[l], C[l], C[j]]; b.quad([v[0] for v in q], None, m, None, None, None, [v[1] for v in q])

# ================================================================ 400 South, north side: 845 East (brick house), Wasatch Vision Clinic, Heart of Gold Tattoo
pl('r1hg', '#3d4650', .5); mat('r1neo', (1., .06, .05), .5, 'none', 2.); kit.GLOW.add('r1neo'); bk('r1wv', '#a5845a', '#94734a', .5); bk('r1hb', '#a96244', '#96563c', .5); pl('r1hbp', '#a08a68', .48); mat('r1eye', hx('#1f3f74', .6), .5, 'none', 2.); mat('r1eyl', hx('#5fa3d8', .6), .5, 'none', 2.)
def row400(b):
    far = b.lod
    # ---- Heart of Gold: the slanted dark band goes round the front and its ends
    X0, X1, Z0, Z1 = 305.4, 315.7, 351.4, 367.6; f = .85; P = rect(X0, Z0, X1, Z1); b.top(P, 4.15, 'roofwhite'); n, e, s, w = sides(b, X0, Z0, X1, Z1); L = s.L
    b.top(rect(X0, Z0, X1, 363.4), 5.0, 'roofwhite'); S(b, X0, X1, 363.4).face(0, L, 4.1, 5.0, 0, 'r1wt'); n.face(0, L, -.4, 5.0, 0, 'r1con'); e.face(0, e.L, -.4, 5., 0, 'r1wtw'); s.face(0, L, -.4, 3.3, 0, 'r1wt')
    A = [(X0 - .1, Z1 - 4.4), (X0 - .1, Z1 + 1.), (X1 + .1, Z1 + 1.), (X1 + .1, Z1 - 4.4)]; B = [(X0 + .15, Z1 - 4.4), (X0 + .15, Z1 + .15), (X1 - .15, Z1 + .15), (X1 - .15, Z1 - 4.4)]; y0, y1 = 3.05, 4.95
    for i in range(3): b.quad([(A[i][0], y0, A[i][1]), (A[i + 1][0], y0, A[i + 1][1]), (B[i + 1][0], y1, B[i + 1][1]), (B[i][0], y1, B[i][1])], ((-1, .12, 0), (0, .42, .9), (1, .12, 0))[i], 'r1hg')
    b.quad([(A[0][0], y0, Z1), (A[0][0], y0, Z1 + 1.), (A[2][0], y0, Z1 + 1.), (A[2][0], y0, Z1)], (0, -1, 0), 'r1hg', ao=.6); b.top([(X0 + .15, Z1 - .2), (X1 - .15, Z1 - .2), (X1 - .15, Z1 + .15), (X0 + .15, Z1 + .15)], y1, 'r1hg')
    b.quad([(X0 + .15, 4.1, Z1 - .2), (X1 - .15, 4.1, Z1 - .2), (X1 - .15, y1, Z1 - .2), (X0 + .15, y1, Z1 - .2)], (0, 0, -1), 'r1hg')
    s.face(.75, 7.05, f, 3.05, .02, 'r1blk', Pat(1.26, 2.2, .04, 1.22, .04, 2.16, .12, 0, 1, 1, **{**DG, 'lit': .8}), 5, 1)
    if not far:
        k0 = len(b.P)                                                                      # drawn upright, then leaned back on to the band
        for t, y, h in (('TATTOO', 3.2, .88), ('HEART of GOLD', 4.3, .44)): s.text(t, L / 2, y, h, .02, .02, 'r1gold', 'Rockwell', 'bold', simp=.05); s.text(t, L / 2 - .045, y + .045, h, .035, .035, 'r1let', 'Rockwell', 'bold', simp=.05)
        for i in range(k0, len(b.P)): x, y, z = b.P[i]; b.P[i] = (x, y, z + 1. - .85 * (y - y0) / (y1 - y0) + .02)
        u, v = 3.9, 1.95; w_ = s; w_.band(ell(u, v, .5, .56, 14)[::-1], ell(u, v, .57, .63, 14)[::-1], .06, 'r1neo', closed=True); w_.poly([(u, v - .3), (u + .28, v + .02), (u + .26, v + .2), (u + .12, v + .26), (u, v + .15), (u - .12, v + .26), (u - .26, v + .2), (u - .28, v + .02)], .06, 'r1neo')
        s.text('HEART OF GOLD', u, v + .66, .13, .06, .06, 'r1neo', 'Arial', 'bold', simp=.07); s.text('TATTOO', u, v - .84, .16, .06, .06, 'r1neo', 'Arial', 'bold', simp=.07)
        u, v = 6.4, 2.2; s.poly([(u, v - .26), (u + .24, v), (u + .22, v + .16), (u + .1, v + .2), (u, v + .11), (u - .1, v + .2), (u - .22, v + .16), (u - .24, v)], .06, 'r1gold')
        s.box(5.75, 7.0, 1.0, 1.3, .05, .07, 'r1blk'); s.text('WALK-INS', 6.38, 1.17, .1, .075, .075, 'r1let', 'Arial', 'bold', simp=.08); s.text('WELCOME', 6.38, 1.03, .1, .075, .075, 'r1let', 'Arial', 'bold', simp=.08)
        s.box(7.5, 9.55, 2.0, 2.32, 0, .03, 'r1dk'); s.text('SALT LAKE CITY', 8.52, 2.08, .16, .035, .035, 'r1let', 'Rockwell', 'bold', simp=.06); s.text('HEART OF GOLD', 8.52, 2.42, .16, .02, .02, 'r1dk', 'Rockwell', 'bold', simp=.06); s.text('ESTABLISHED 2010', 8.52, 1.8, .11, .02, .02, 'r1dk', 'Rockwell', 'bold', simp=.08)
        for u in (7.8, 9.25): s.box(u - .3, u + .3, 2.38, 2.41, 0, .025, 'r1dk'); s.box(u - .3, u + .3, 1.72, 1.75, 0, .025, 'r1dk')
        b.box((X0 + X1) / 2, -.2, 369.2, L, f + .15, 3.2, 'r1con')
        for x0, x1, t in ((305.6, 310.4, 'CUSTOM TATTOOING'), (313.4, 316., None)):
            b.box((x0 + x1) / 2, -1., 371.3, x1 - x0, 1.9, .25, 'r1hg'); q = S(b, x0, x1, 371.43)
            if t: q.text(t, q.L / 2, .42, .3, .01, .01, 'r1let', 'Rockwell', 'bold', simp=.06)
        [b.box(311.9, -.9, 370.9 + .32 * i, 2.8, 1.5 - .28 * i, .34, 'r1con') for i in range(4)]
        for x in (310.55, 313.25): b.bar((x, 1.75, 369.3), (x, 1.75, 370.6), .025, 'r1blk'); b.bar((x, 1.75, 370.6), (x, .85, 372.), .025, 'r1blk'); b.bar((x, -.4, 372.), (x, .85, 372.), .025, 'r1blk'); b.bar((x, .8, 369.3), (x, 1.75, 369.3), .025, 'r1blk')
    # ---- Wasatch Vision Clinic: two brick fields, two white window columns
    X0, X1, Z0, Z1 = 293.2, 305.4, 349.6, 369.7; H = 6.75; b.top(rect(X0, Z0, X1, Z1), 6.55, 'roofwhite'); n, e, s, w = sides(b, X0, Z0, X1, Z1); L = s.L
    n.face(0, L, -.4, H, 0, 'r1wv'); w.face(0, w.L, -.9, H, 0, 'r1wv'); e.face(0, e.L, 0, H, 0, 'r1wtw'); s.face(0, L, -.9, H, 0, 'r1wv'); s.box(-.2, L + .1, 6.35, H + .05, -.2, .45, 'r1wt', always=True); s.box(-.02, .5, -.9, 6.4, 0, .06, 'r1wt', bottom=False)
    for a, c in ((.5, 3.1), (8.2, 10.8)):
        s.face(a, c, -.5, 6.35, .03, 'r1wt'); one(s, a + .15, c - .15, 4.0, 5.9, .05, 'r1wt', 2, 1, WG); one(s, a + .1, c - .1, -.35, 2.45, .05, 'r1wt', 2, 1, DG)
        if not far: s.box(a - .06, a, -.5, 6.35, 0, .1, 'r1wt', bottom=False); s.box(c, c + .06, -.5, 6.35, 0, .1, 'r1wt', bottom=False)
    if not far:
        q = wallpq(b, (295.6, Z1 + 1.55), (295.6, Z1 + .15), (290., Z1 + .8)); r = wallpq(b, (295.54, Z1 + .15), (295.54, Z1 + 1.55), (300., Z1 + .8))       # the sign stands out from the wall and reads from both sides
        b.box(295.57, 2.75, Z1 + .85, .05, 2.05, 1.45, 'r1wt')
        for k in (q, r):
            [k.text(t, .7, y, .3, .01, .01, 'r1eye', 'Arial', 'bold', simp=.06) for t, y in (('Wasatch', 4.45), ('Vision', 4.1), ('Clinic', 3.75))]
            k.poly(ell(.7, 3.2, .62, .36, 12), .012, 'r1eye'); k.poly(ell(.7, 3.2, .33, .33, 10), .022, 'r1eyl'); k.poly(ell(.7, 3.2, .15, .15, 8), .032, 'r1blk')
    # ---- 845 East: low red-brown brick house, porch under the front gable
    h = Home(b, 1330., 1330., 'r1hb', 'r1wt', .45); h.G(273., 356., 283.9, 366., 'z', 3.75, 2.85, 7.3, 278.1, 'r1rlt', gable='r1hb'); h.F(273.3, 365.4, 276.2, 368.2, 4.0, 'r1rlt')
    zf = pgable(h, 275.9, 283.9, 365.6, 369.3, 3.7, 6.05, 'r1rlt', 'r1hbp', (276.3, 279., 281., 283.4), .75, 'r1hbp', .42, fm='r1hbp'); h.C(282.6, 361.9, 7.4, .75, 'r1hb')
    s = S(b, 276.3, 283.5, 365.62); s.face(0, s.L, .7, 3.7, .01, 'r1hb'); one(s, 1.2, 2.2, .75, 2.95, .03, 'r1wt', 1, 1, DG); one(s, 3.4, 5.6, 1.4, 2.9, .03, 'r1wt', 2, 1, WG)
    e = E(b, 356.4, 365.6, 283.45)
    win(e, 1.4, 2.0, 1.1, .7, 'r1hb', WG, 1, 1); win(e, 4.6, 1.1, 1.0, 1.75, 'r1hb')
    if not far:
        b.box(279.9, .75, zf, 7.2, .1, .3, 'r1hbp'); q = S(b, 276.3, 283.6, zf + .1); [q.box(u - .05, u + .05, .8, 1.45, -.1, 0, 'r1hbp', bottom=False) for u in [.4 + .28 * i for i in range(16)] if not 2.4 < u < 4.]; q.box(.2, 2.6, 1.45, 1.6, -.15, .05, 'r1hbp'); q.box(4.6, 7.1, 1.45, 1.6, -.15, .05, 'r1hbp')
        for x0, x1 in ((272.8, 278.), (280.2, 284.6)): b.box((x0 + x1) / 2, -2.6, 371.7, x1 - x0, 2.2, .3, 'r1con')
        [b.box(279.1, -2., 371.6 - .33 * i, 2.1, .85 + .3 * i, .36, 'r1con') for i in range(7)]

# ================================================================ Deseret Building, Main Street and 100 South
mat('r1ds', hx('#cdbfa6', .56), .82, 'plaster', 2.4, course=.6, block=1.4, joint=.012, js=.18, grime=.3); mat('r1dsp', hx('#d3c6ae', .56), .8, 'plaster', 2.4, grime=.3); mat('r1brz', hx('#4a3c30', .5), .5, 'metal', 2., metal=.4)
def deseret(b):
    """Lidar: the street cornice ends at 50.7 and stands about a metre outside the walls; behind it lie a 53.4 block in the north, a 51.9 one in the east and a well of 49.5."""
    far = b.lod; A, C = 'r1ds', 'r1dsp'; X0, X1, Z0, Z1, XN, ZN = -1758.6, -1733.3, -371.4, -349.9, -1745.5, -362.4; P = [(X0, Z0), (XN, Z0), (XN, ZN), (X1, ZN), (X1, Z1), (X0, Z1)]; T = 49.4
    BS = dict(frame=(.075, .06, .045), glass=(.10, .10, .10), mirror=.2, lit=.55, cool=.1, blinds=.15); WN = dict(frame=(.06, .055, .05), glass=(.11, .12, .13), mirror=.24, lit=.3, cool=.4, blinds=.35)
    b.top(P, 49.5, 'roof'); b.parapet(P, 49.5, .9, .5, C)
    for x0, z0, x1, z1, y in ((-1754.2, -371.3, XN, -362., 53.4), (-1751., -362., -1738.2, -351.3, 51.9), (-1757., -369., -1754.2, -359., 51.8)):
        b.top(rect(x0, z0, x1, z1), y, 'roof'); [q.face(0, q.L, 49.5, y, 0, C) for q in b.walls(rect(x0, z0, x1, z1))]
    for q in b.walls(P):
        if not (q.n[0] < -.5 or q.n[1] > .5): q.face(0, q.L, -1., 50.4, 0, C); continue
        n = 5 if q.n[0] < -.5 else 6; L = q.L; p = L / n; hp = p / 2
        # the foot: great bronze windows between fluted half columns
        q.face(0, L, -1., .85, 0, C); q.face(0, L, .85, 5.2, 0, C, Pat(p, 4.35, .75, p - .75, 0, 4.15, .45, 0, 3, 2, **BS), n, 1); q.face(0, L, 5.2, 8.2, 0, C, Pat(p, 3., .75, p - .75, .8, 2.8, .45, 0, 3, 1, **BS), n, 1)
        q.box(0, L, 8.2, 8.95, 0, .25, C); q.box(-.3, L + .3, 8.95, 9.4, 0, .7, C, always=True); q.box(-.1, L + .1, 12.35, 12.7, 0, .35, C, always=True); q.box(0, L, 41.1, 41.45, 0, .3, C, always=True)
        for k in range(n + 1):
            u = p * k
            if k in (0, n): a, c = (0, 1.05) if k == 0 else (L - 1.05, L); q.box(a, c, -.6, 8.2, 0, .22, C, bottom=False)
            else: q.column(u, .4, 8.1, .5, .12, C, 12); q.box(u - .75, u + .75, -.6, .4, 0, .75, C, bottom=False)
        # above: pairs of windows in even rows
        for y0, y1, f, s_, h in ((9.4, 12.35, 1, .75, 1.85), (12.7, 41.1, 9, .95, 1.85), (41.45, 47.6, 2, .65, 2.)):
            for k in range(n): c = p * (k + .5); q.face(c - 1.5, c + 1.5, y0, y1, 0, A, Pat(1.5, (y1 - y0) / f, .19, 1.31, s_, s_ + h, .28, 0, 1, 2, **WN), 2, f)
            for k in range(n + 1): a, c = max(0, p * k - hp + 1.5), min(L, p * k + hp - 1.5); q.face(a, c, y0, y1, 0, A)
        q.face(0, L, 47.6, T, 0, C); q.box(-.3, L + .3, 49., 49.5, -.2, .5, C, always=True); q.box(-.6, L + .6, 49.5, 50.2, -.2, .85, C, always=True); q.box(-.8, L + .8, 50.2, 50.7, -.5, 1.0, C, always=True)
        for k in range(n + 1):
            a, c = max(0, p * k - .62), min(L, p * k + .62); q.box(a, c, 41.45, 47.3, 0, .16, C, bottom=False)
            if far: continue
            q.box(a + .1, c - .1, 9.75, 12., 0, .12, C); q.boss(min(max(p * k, .6), L - .6), 10.9, .34, .55, .12, .3, C, 6)
        if far: continue
        q.box(0, L, 47.3, 47.6, 0, .22, C); m = round(L / 1.12); [q.box((k + .5) * L / m - .16, (k + .5) * L / m + .16, 48.5, 49., 0, .45, C, bottom=True) for k in range(m)]
        [q.box(0, L, y, y + .14, 0, .07, C, bottom=False, sides=False) for y in [13.5 + 3.1556 * i for i in range(9)]]
        [q.box(p * (k + .5) - 1.5, p * (k + .5) + 1.5, 44.5, 44.95, 0, .1, C, bottom=False) for k in range(n)]
        u = hp if q.n[1] > .5 else L - hp; [q.text(t, u, y, .32, .06, .14, 'r1blk', 'Rockwell', 'bold', simp=.05) for t, y in (('CACHE', 5.72), ('VALLEY', 5.31), ('BANK', 4.9))]
        if q.n[0] < -.5: q.text('First Security', L / 2, 47.85, .75, .02, .02, 'r1con', 'Georgia', 'bold', simp=.05)

# ================================================================ Sinclair, 210 South 700 East: canopy, price sign, the green dinosaur
mat('r1teal', hx('#128a6a', .55), .4, 'none', 2.); mat('r1dino', hx('#0f8a68', .5), .22, 'none', 2.); mat('r1cwt', hx('#eeeeea', .7), .5, 'none', 2.); kit.GLOW.add('r1cwt'); mat('r1cred', (.52, .03, .035), .5, 'none', 2.); kit.GLOW.add('r1cred'); mat('r1led', (1., .10, .06), .5, 'none', 2.); kit.GLOW.add('r1led'); mat('r1lgr', (.12, .9, .4), .5, 'none', 2.); kit.GLOW.add('r1lgr')
def dino(b, x, y, z, m):
    """Tail to the north, head to the south, on its own four feet."""
    Q = [(0, .66, .02), (.4, .34, .06), (.85, .2, .1), (1.35, .34, .18), (1.8, .66, .32), (2.25, .92, .44), (2.75, 1.0, .46), (3.15, 1.08, .37), (3.42, 1.38, .23), (3.56, 1.72, .165), (3.62, 1.98, .15), (3.76, 2.12, .16), (3.98, 2.12, .125), (4.12, 2.07, .05)]
    loft(b, [(x, y + v, z - 2.1 + s, r) for s, v, r in (Q[::2] + Q[-1:] if b.lod else Q)], m, 5 if b.lod else 9)
    for s in (2.1, 3.0):
        for g in (-1, 1): b.lathe(x + g * .27, z - 2.1 + s + g * .06, [(.17, y), (.13, y + .2), (.13, y + .45), (.24, y + .85)], m, 4 if b.lod else 7)
pl('r1mint', '#8fcdb6', .55); pl('r1sea', '#3fa98e', .55)
def sinclair(b):
    far = b.lod; X0, X1, Z0, Z1 = -136.1, -121.4, -62.1, -33.3; Y0, Y1 = 3.95, 4.95; P = rect(X0, Z0, X1, Z1); b.top(P, 4.8, 'roofwhite'); b.top(P, Y0, 'r1wt', down=True); b.parapet(P, 4.8, .13, .12, 'r1wt')
    for q in b.walls(P):
        L = q.L; q.face(0, L, Y0, Y1, 0, 'r1wt')
        # the wave: green from the far end, a pale tongue at the front end
        if q.n[0] > .5:
            sw = lambda p, e, o, m: q.poly([(p, Y1 - .03), (p + 1.5, Y0 + .03), (e - 1.3, Y0 + .03), (e, Y1 - .03)], o, m)
            sw(11.2, L - .6, .012, 'r1mint'); sw(12.4, L - 2.0, .02, 'r1sea'); far or (q.text('Sinclair', 4.2, Y0 + .2, .72, .02, .02, 'r1cred', 'Brush Script MT', 'bold', simp=.05), q.box(0, L, Y1 - .07, Y1 + .02, 0, .04, 'r1wt'), q.box(0, L, Y0 - .02, Y0 + .05, 0, .04, 'r1wt'))
            continue
        a = 4.6 if L > 20 else 4.4; q.poly([(a, Y1 - .02), (a + 1.6, Y0 + .02), (L, Y0 + .02), (L, Y1 - .02)], .012, 'r1teal') if q.n[0] < -.5 or q.n[1] < -.5 else q.poly([(0, Y0 + .02), (L - a - 1.6, Y0 + .02), (L - a, Y1 - .02), (0, Y1 - .02)], .012, 'r1teal')
        if far: continue
        u = 2.4 if q.n[0] < -.5 or q.n[1] < -.5 else L - 2.4
        q.text('Sinclair', u, Y0 + .28, .62, .02, .02, 'r1cred', 'Brush Script MT', 'bold', simp=.05) if L > 20 else dinof(q, u - .6, Y0 + .2, .62)
    for x in (-132.6, -124.9):
        for z in (-56.5, -47.7, -39.): b.box(x, -.6, z, .4, 4.6, .4, 'r1wt')
    if not far: [b.top(rect(x - .3, z - .3, x + .3, z + .3), Y0 - .02, 'lampglow', down=True) for x in (-132.6, -124.9) for z in (-60., -52., -43.5, -35.5)]
    K = (-130.4, -52.2, -127.1, -45.9); b.top(rect(*K), 3.7, 'roofwhite')
    for d in 'nsew':
        q = b.side(*K, d); L = q.L; q.face(0, L, -.6, 3.7, 0, 'r1wt'); q.box(0, L, 2.72, 3.72, 0, .22, 'r1wt', always=True); q.box(.25, L - .25, 1.35, 2.62, 0, .03, 'r1gls', always=True)
        if far: continue
        [q.box(u - .035, u + .035, 1.35, 2.62, .03, .06, 'r1wt') for u in np.linspace(.25, L - .25, max(2, round(L / 1.5)) + 1)]; q.box(0, L, -.6, .05, 0, .05, 'r1con'); q.box(0, L, 2.7, 2.76, .2, .24, 'r1sea')
        if d in 'ew': dinof(q, L / 2 + .2, 2.92, .62, .23)
        if d == 's': q.box(.7, 1.75, .05, 2.2, .03, .07, 'r1gls'); q.box(.62, .7, .05, 2.28, 0, .1, 'r1sea'); q.box(1.75, 1.83, .05, 2.28, 0, .1, 'r1sea')
        if d == 'e': q.box(.8, 1.35, 1.75, 2.3, .04, .06, 'r1led'); q.box(1.6, 2.2, 1.6, 2.3, .04, .06, 'r1teal')
    # price sign on two posts, turned a little to the traffic on 200 South
    a, d = (-134.7, -66.4), (-133., -68.4); l = math.hypot(d[0] - a[0], d[1] - a[1])
    for g in (0, 1): p = (a[0] + (d[0] - a[0]) * g, a[1] + (d[1] - a[1]) * g); b.box(p[0], 0, p[1], .22, 10.7, .22, 'r1rl')
    for A, D, inn in ((a, d, (-120., -55.)), (d, a, (-150., -80.))):
        q = out(b, A, D, inn); q.face(.1, l - .1, 4.7, 10.5, .12, 'r1teal'); q.face(.1, l - .1, 7.7, 8.3, .13, 'r1wt')
        if far: continue
        c = l / 2; q.poly([(c - 1.05, 9.75), (c - .65, 8.85), (c + .65, 8.85), (c + 1.05, 9.75), (c + .75, 10.02), (c - .75, 10.02)], .14, 'r1wt'); q.text('Sinclair', c, 9.42, .42, .15, .15, 'r1cred', 'Brush Script MT', 'bold', simp=.05); dinof(q, c - .3, 8.95, .42, .15)
        q.text('DINOCARE', c, 7.86, .27, .14, .14, 'r1teal', 'Arial', 'bold', simp=.06); q.text('UNLEADED', c, 7.32, .2, .14, .14, 'r1wt', 'Arial', 'bold', simp=.07); q.text('DIESEL', c, 6.05, .2, .14, .14, 'r1wt', 'Arial', 'bold', simp=.07)
        for y, t, m in ((6.4, '4.09', 'r1led'), (5.05, '3.95', 'r1lgr')): q.face(.4, l - .4, y, y + .82, .14, 'r1blk'); q.text(t, c - .1, y + .14, .54, .15, .15, m, 'Consolas', 'bold', simp=.07); q.text('9', l - .62, y + .4, .28, .15, .15, m, 'Consolas', 'bold', simp=.08)
    b.top([p for p in [(a[0] - .1, a[1]), (d[0] - .1, d[1]), (d[0] + .1, d[1]), (a[0] + .1, a[1])]], 10.5, 'r1rl')
    y = G(-110.3, -67.6) - 1327.2; b.lathe(-110.3, -67.6, [(1.9, y - .1), (1.8, y + .06), (0, y + .08)], 'r1con', 6 if far else 12, sx=.6, sz=1.15); dino(b, -110.3, y + .06, -67.7, 'r1dino')
def dinof(q, u, v, h, o=.02):
    """The small flat dinosaur of the firm's mark."""
    k = h / .62; q.poly([(u + x * k, v + y * k) for x, y in ((-.62, .06), (-.3, .1), (-.12, 0), (-.04, 0), (-.02, .14), (.12, .14), (.14, 0), (.22, 0), (.26, .22), (.34, .5), (.5, .54), (.5, .62), (.3, .62), (.2, .42), (.06, .34), (-.16, .32), (-.34, .16))], o, 'r1teal')

# ================================================================ The two neighbours of Moda Newhouse on 500 South, from the user's own panoramas (24 December); outline and height: OSM and lidar. Sides not in the pictures are plain brick.
# Their walls stand a hand's breadth outside the plain house of the city's bake, which they hide until the next bake leaves it out.
mat('r1tan', (.265, .185, .120), .92, 'brick', 1.8, course=.1, block=.3, joint=.012, js=.5, grime=.25, alt=(.22, .15, .10), var=.35); mat('r1tbr', (.190, .135, .100), .92, 'brick', 1.8, course=.1, block=.3, joint=.012, js=.5, grime=.25, alt=(.16, .115, .085), var=.35); mat('r1rust', (.205, .045, .034), .85, 'plaster', 2.4, grime=.2); mat('r1fas', (.33, .37, .41), .5, 'metal', 3.); mat('r1sil', (.44, .47, .50), .6, 'none', 2.); mat('r1stl', (.022, .024, .028), .5, 'none', 2.)
GN = dict(frame=(.03, .03, .032), glass=(.16, .20, .23), mirror=.3, lit=.35, cool=.5, blinds=.1)
def office560(b):
    """560 East 500 South: one tall storey over a half-sunk one, tan brick, tall dark windows in groups, a thin roof plate standing far out."""
    far = b.lod; X0, X1, Z0, Z1 = -423.35, -391.05, 659.75, 678.45; T = 6.95; o = 1.2
    for d in 'nesw': q = b.side(X0, Z0, X1, Z1, d); q.face(0, q.L, -1.6, T, 0, 'r1tan')
    R = rect(X0 - o, Z0 - o, X1 + o, Z1 + o); b.top(R, T, 'r1sil', down=True); b.top(R, T + .55, 'roofwhite')
    for d in 'nesw': q = b.side(X0 - o, Z0 - o, X1 + o, Z1 + o, d); q.face(0, q.L, T, T + .55, 0, 'r1fas'); far or q.box(0, q.L, T + .47, T + .6, 0, .04, 'r1stl', bottom=False)
    def bay(q, u0, u1, n):
        for v0, v1 in ((3.0, T - .05), (.35, 1.75)): q.face(u0, u1, v0, v1, .03, 'r1stl', Pat(u1 - u0, v1 - v0, .03, u1 - u0 - .03, .03, v1 - v0 - .03, .1, 0, n, 1, **GN), 1, 1)
        q.face(u0, u1, 1.75, 3.0, .04, 'r1sil')
        if not far: [q.box(u0 + (u1 - u0) * k / n - .05, u0 + (u1 - u0) * k / n + .05, .2, T, .02, .16, 'r1stl', bottom=False) for k in range(n + 1)]; q.box(u0, u1, 1.72, 1.8, .03, .1, 'r1stl'); q.box(u0, u1, 2.95, 3.03, .03, .1, 'r1stl')
    n = b.side(X0, Z0, X1, Z1, 'n'); bay(n, 8.4, 23.5, 9); bay(n, 28.4, 30.5, 2); n.box(1.7, 4., .55, T, 0, .04, 'r1stl', always=True); n.face(1.8, 3.9, .6, 5.6, .06, 'r1stl', Pat(2.1, 5., .05, 2.05, .05, 4.95, .1, 0, 2, 2, **{**GN, 'lit': .8}), 1, 1)
    if not far: n.box(5.6, 6.5, 3.2, 4.3, 0, .06, 'r1blk'); n.box(5.75, 6.35, 3.4, 4.1, .06, .08, 'r1sil'); n.box(1.4, 4.4, -.4, .55, 0, 1.6, 'r1con')
    w = b.side(X0, Z0, X1, Z1, 'w'); [bay(w, a, c, 2) for a, c in ((1.0, 2.5), (10.4, 12.), (16., 17.3))]
def studio520(b):
    """520 East 500 South: brown brick wings, a rust-red front with two rows of glass behind a dark steel frame that carries a flat plate."""
    far = b.lod; E = .22; XW, XE, ZB, ZS = -500.1 - E, -474.3 + E, 675.7 - E, 697.3 + E; A, C, ZF = -492.9 - E, -480.2 + E, 671.3 - .3; T = 6.35
    P = rect(XW, ZB, XE, ZS); b.top(P, T - .15, 'roofwhite'); b.parapet(P, T - .15, .15, .25, 'r1stl'); f = rect(A, ZF, C, ZB + 1.); b.top(f, T - .1, 'roofwhite')
    for d in 'nesw': q = b.side(XW, ZB, XE, ZS, d); q.face(0, q.L, -1.4, T, 0, 'r1tbr'); far or q.box(0, q.L, T - .1, T + .03, 0, .05, 'r1stl', bottom=False)
    n = b.side(XW, ZB, XE, ZS, 'n'); far or [n.box(XE - x - .07, XE - x + .07, -.6, T - .1, 0, .03, 'r1stl') for x in (-477.4, -496.6)]
    for d in 'ew': q = b.side(A, ZF, C, ZB, d); q.face(0, q.L, -1., T, 0, 'r1rust')
    q = b.side(A, ZF, C, ZB, 'n'); L = q.L; g0, g1 = 2.2, L - 2.35; q.face(0, L, -1., T, 0, 'r1rust')
    for v0, v1, m, r in ((3.45, 5.3, 7, 1), (.12, 2.45, 7, 1)): q.face(g0, g1, v0, v1, .03, 'r1stl', Pat(g1 - g0, v1 - v0, .04, g1 - g0 - .04, .04, v1 - v0 - .04, .1, 0, m, r, **{**GN, 'lit': .7, 'blinds': 0}), 1, 1)
    # the steel frame before it and the plate, wider to the west
    b.box((A + C) / 2 - .75, 5.95, ZF - 1.1, C - A + 1.7, .42, 3.2, 'r1stl', 'roofdark', bottom=True)
    if not far:
        for u in (g0, (g0 + g1) / 2, (g0 + g1) / 2 + 2.1, g1): q.box(u - .09, u + .09, -.2, 5.95, 2.1, 2.28, 'r1stl', bottom=False)
        q.box(g0, g1, 5.3, 5.42, 2.1, 2.25, 'r1stl'); q.box(g0, g1, 2.6, 2.72, 2.1, 2.25, 'r1stl'); c = g0 + 2.9; [q.box(c + k, c + k + .07, .12, 2.3, .05, .1, 'r1sil') for k in (-.95, -.03, .88)]; q.box(c - .95, c + .95, 2.25, 2.33, .05, .1, 'r1sil')
        for x in (-484.2, -486.8, -489.4): b.box(x, -.3, 667.6, .95, .85, .6, 'r1con')
    b.box(-481.3, 5.95, ZF + 1.6, 2.2, 1., 3.2, 'r1rust', 'r1rust'); b.box(-477.1, -.6, 673.6, 6., 1.45, 3.2, 'r1con', 'r1dk')
# ================================================================ 207 South 600 East, four storeys of grey plaster
pl('r1g7', '#87847a', .5); mat('r1ln', (.055, .055, .06), .8, 'none', 2.)
def flats207(b):
    far = b.lod; X0, X1, Z0, Z1 = -305., -271., -62., -38.5; T = 13.35; P = rect(X0, Z0, X1, Z1); b.top(P, 13.1, 'roofwhite'); n, e, s, w = sides(b, X0, Z0, X1, Z1); M = 'r1g7'; F = (3.55, 6.55, 9.55); LO = dict(frame=(.10, .10, .10), glass=(.05, .055, .06), mirror=.06, lit=.35, cool=.1, blinds=.2)
    for q in (n, e, s, w): q.face(0, q.L, -1.6, T, 0, M); q.box(-.03, q.L + .03, T - .12, T + .04, -.25, .05, 'r1con', always=True)
    b.box(-281., 13.1, -49., 5.4, 2.4, 4.2, M)
    for u, W in ((3.4, 1.5), (8.4, 2.7)): grid(w, u - W / 2 - .15, u + W / 2 + .15, F[0], F[0] + 9., M, 1, 3, W, 1.25 if W < 2 else 1.6, WG, 2 if W < 2 else 2, 1 if W < 2 else 2, .08, .01, s=.95)
    w.face(7.2, 12.4, -1., 2.35, .01, 'r1ln')
    k = lambda x: x - X0; L = n.L                                                          # the north side from its west end: loggias in groups of two, narrow white windows between
    for a, c in ((4.5, 7.7), (8.1, 9.7), (21.4, 24.6), (25., 26.7), (30.2, 32.)): grid(n, L - c, L - a, F[0], F[0] + 9., M, 1, 3, c - a - .02, 2.1, LO, 2 if c - a > 2 else 1, 1, .5, .01, s=.45)
    for a, W in ((11.8, 1.4), (18.4, 1.4), (27.5, .8)): grid(n, L - a - W / 2 - .1, L - a + W / 2 + .1, F[0], F[0] + 9., M, 1, 3, W, 1.3, WG, 2 if W > 1 else 1, 1, .08, .01, s=1.0)
    n.face(L - 12.4, L - 7.6, .1, 2.3, .01, 'r1ln'); [n.face(L - a - 1.8, L - a, .2, 1.5, .01, 'r1ln') for a in (21.8, 27.5)]
    if not far:
        for a, c in ((4.5, 7.7), (8.1, 9.7), (21.4, 24.6), (25., 26.7), (30.2, 32.)):
            for y in F:
                q0, q1 = L - c, L - a; n.box(q0, q1, y + 1.35, y + 1.42, .0, .06, 'r1blk', bottom=False); [n.box(q0 + (q1 - q0) * (i + .5) / 9 - .02, q0 + (q1 - q0) * (i + .5) / 9 + .02, y + .5, y + 1.35, .02, .05, 'r1blk', bottom=False, top=False, sides=False) for i in range(9)]; n.box(q0 - .02, q1 + .02, y + .36, y + .46, 0, .05, M)
    units(b, [(-297., -50., 2.2, 2., 1.2), (-288., -44., 2.2, 2., 1.2)], 13.1)

# ================================================================ 1002 East South Temple: red-brown brick, cream stone field with the cross on the cut corner
bk('r1ho', '#85604f', '#735245', .46); mat('r1hoc', hx('#cfc3ab', .55), .8, 'plaster', 2.4, grime=.3)
def hosp1002(b):
    far = b.lod; M, C = 'r1ho', 'r1hoc'; T, R = 19.2, 15.7; Q = [(666., -536.8), (672.8, -543.5), (683.4, -543.5), (683.4, -524.), (666., -524.)]; b.top(Q, T - .4, 'roof'); b.parapet(Q, T - .4, .4, .35, C); NW, SWg = rect(683.4, -543.5, 726., -528.), rect(666., -524., 681., -493.8)
    b.top(NW, R - .4, 'roof'); b.top(SWg, R - .4, 'roof'); ST2 = dict(frame=(.20, .20, .19), glass=(.10, .12, .13), mirror=.24, lit=.35, cool=.4, blinds=.4); F, H = 1.75, 3.45
    def strip(q, u0, u1, n, f, y1):
        """Upright cream strips with a dark window on each floor, brick between them."""
        c = (u1 - u0) / n; q.face(u0, u1, F + H * f, y1, 0, M); q.face(u0, u1, -2.2, F, .06, C, Pat(c, F + 2.2, c / 2 - .7, c / 2 + .7, 2.55, 3.55, .12, 0, 2, 1, **ST2), n, 1)
        for i in range(n): a = u0 + c * i; q.face(a, a + c / 2 - .75, F, F + H * f, 0, M); q.face(a + c / 2 + .75, a + c, F, F + H * f, 0, M); q.face(a + c / 2 - .75, a + c / 2 + .75, F, F + H * f, -.1, C, Pat(1.5, H, .12, 1.38, .85, 2.75, .1, 0, 2, 2, **ST2), 1, f)
    strip(N(b, 683.4, 726., -543.5), 0, 42.6, 13, 4, R); strip(Wd(b, -524., -493.8, 666.), 0, 30.2, 9, 4, R)
    for q in (E(b, -543.5, -528., 726.), S(b, 681., 726., -528.), E(b, -524., -493.8, 681.), S(b, 666., 681., -493.8)): q.face(0, q.L, -2.2, R, 0, M)
    n1 = N(b, 672.8, 683.4, -543.5); w1 = Wd(b, -536.8, -524., 666.); strip(n1, 0, n1.L, 3, 4, T); strip(w1, 0, w1.L, 4, 4, T); E(b, -543.5, -524., 683.4).face(0, 19.5, R - .4, T, 0, M); S(b, 666., 683.4, -524.).face(0, 17.4, R - .4, T, 0, M)
    d = out(b, (666., -536.8), (672.8, -543.5), (680., -530.)); L = d.L; c = L / 2; d.face(0, L, -2.2, T, 0, M); d.face(c - 3.4, c + 3.4, -1., 17., .08, C); grid(d, c - 3.0, c + 3.0, 6.0, 16.35, C, 4, 3, 1.25, 1.9, ST2, 2, 2, .15, .1); aw(d, c, .2, 3.4, 4.3, .1, C, 2, 4, 2, None if far else C, .5, {**DK, 'lit': .9}, .5)
    d.box(c - .16, c + .16, 17., 18.9, .0, .2, C); d.box(c - .6, c + .6, 18.05, 18.35, 0, .2, C)
    for q in (n1, w1, d):
        for y in (17.2, 17.65): q.box(.0 if q is not d else 0, q.L if q is not d else c - 3.5, y, y + .14, 0, .05, C, bottom=False); q.box(c + 3.5, q.L, y, y + .14, 0, .05, C, bottom=False) if q is d else None
    for q in (N(b, 683.4, 726., -543.5), Wd(b, -524., -493.8, 666.)): q.box(0, q.L, R - .25, R + .05, -.3, .08, C, always=True)
    if not far:
        d.box(c - 3.4, c - 2.9, -1., 17., .08, .28, C, bottom=False); d.box(c + 2.9, c + 3.4, -1., 17., .08, .28, C, bottom=False); d.box(c - 3.4, c + 3.4, 5.1, 5.5, .08, .35, C); [d.box(c - 2.6 - .3 * i, c + 2.6 + .3 * i, -1.8, .2 - .18 * i, .1, 1.6 + .34 * i, 'r1con', bottom=False) for i in range(4)]
    units(b, [(704., -536., 6., 4., 2.), (673., -508., 3.4, 4., 1.8)], R - .4)

# ================================================================ 24 South 1100 East, seen from South Temple: pink-brown brick under a metal slope
bk('r1pb', '#b18a7a', '#a07a6a', .5, var=.2); mat('r1ms', (.16, .155, .15), .6, 'metal', 2., course=99., block=.45, joint=.02, js=-.6, grime=.2)
def office1100(b):
    far = b.lod; M = 'r1pb'; P = [(822.8, -546.), (848.8, -546.), (848.6, -489.8), (814.6, -489.8), (814.6, -506.8), (822.8, -506.8)]; I = [(828.6, -540.2), (843., -540.2), (842.8, -495.6), (820.4, -495.6), (820.4, -501.), (828.6, -501.)]; Y, T = 12.1, 15.4
    b.frustum(P, Y, I, T, 'r1ms'); b.top(I, 11.9, 'roofwhite'); DB = dict(frame=(.05, .05, .055), glass=(.08, .10, .115), mirror=.3, lit=.3, cool=.7, blinds=.2)
    if not far: [q.face(0, q.L, 0, T - 11.9, 0, 'r1ms') for q in [Wall(b, p, r, 11.9) for p, r in zip(I[1:] + I[:1], I)]]
    for q in b.walls(P): q.face(0, q.L, -1.2, Y, 0, M); q.box(-.1, q.L + .1, Y - .25, Y + .05, -.2, .25, 'r1ms', always=True)
    def bays(q, u0, u1, n): grid(q, u0, u1, 8.3, 11., M, n, 1, 3.3, 1.45, DB, 3, 1, .2, .01); grid(q, u0, u1, 1.2, 7.6, M, n, 1, 3.3, 4.6, DB, 3, 3, .35, .01)
    w = Wd(b, -546., -506.8, 822.8); bays(w, 1.4, w.L - 8., 6); grid(w, w.L - 8., w.L - .6, 8.3, 11., M, 1, 1, 6.2, 1.45, DB, 5, 1, .2, .01); n = N(b, 822.8, 848.8, -546.); bays(n, 1.4, n.L - 1.4, 4)
    w.box(w.L - 9.4, w.L - .2, 3.5, 3.85, 0, 4.2, 'r1grn', always=True); one(w, w.L - 7.6, w.L - 1.8, -.2, 3.2, .02, M, 4, 1, {**DB, 'lit': .9})
    if not far: [w.box(u - .22, u + .22, -.6, 3.5, 3.6, 4.04, M, bottom=False) for u in (w.L - 9., w.L - .6)]
    units(b, [(835.5, -531., 3.4, 7., 1.6), (835.5, -509., 4.5, 10., 2.8)], 11.9)

# ================================================================ 273 and 275 South 400 East: one dark grey block of flats
pl('r1g4', '#5c5d5f', .5); pl('r1g4d', '#45464a', .48)
def flats275(b):
    far = b.lod; X0, X1, Z0, Z1 = -789.2, -780.8, 108.5, 132.; T = 10.2; P = rect(X0, Z0, X1, Z1); b.top(P, 9.9, 'roof'); M = 'r1g4'; n, e, s, w = sides(b, X0, Z0, X1, Z1)
    for q in (n, e, s, w): q.face(0, q.L, -1.2, T, 0, M); q.box(-.03, q.L + .03, T - .1, T + .05, -.2, .04, 'r1g4d', always=True)
    p = 4.7; F = (.75, 3.65, 6.6)
    for k in range(5):
        u = .5 + p * (k + .5) - .3
        for i, y in enumerate(F):
            if k == 3 and i == 0: continue
            win(w, u, y, 1.2, 1.7, M, WG, 1, 2, 'r1g4d')
            if not far: w.box(u - .85, u + .85, y + 1.7, y + 1.95, 0, .08, 'r1g4d', bottom=False)
        if not far: w.box(u - .7, u + .7, 9.0, 9.3, 0, .06, 'r1g4d', bottom=False)
    u = .5 + p * 3.5 - .3; one(w, u - .7, u + .7, -.1, 2.3, .02, M, 1, 1, DG); clawn(w, u - 1.35, u + 1.35, 2.5, 3.35, 1.5, 'r1blk')
    if not far: w.box(u - 1.2, u + 1.2, -.9, -.1, 0, 1.5, 'r1con')
    for y in F: win(s, 1.3, y, .9, 1.7, M, WG, 1, 2, 'r1g4d')
    units(b, [(-786., 114., 1.2, 1.2, 1.), (-784., 126., 1.2, 1.2, 1.)], 9.9)

# ================================================================ 734 East 200 South: olive Victorian house with a pointed turret
mat('r1ol', dull(hx('#a29a66', .5), .25), .85, 'plaster', 2.8, course=.14, block=99., joint=.012, js=.3, grime=.3); pl('r1olt', '#b5ad7e', .5); pl('r1old', '#5b5236', .48)
def house734(b):
    far = b.lod; h = Home(b, 1331.3, 1331.3, 'r1ol', 'r1olt', .4); R = 'r1rgb'; h.G(8., -57.4, 21.9, -40.4, 'z', 7.8, 7.5, 11.5, 16.1, R); h.S(8.1, -47.5, 16., -40.6, 'x', 10.0, 11.65, R); h.G(15.2, -61.5, 21.8, -56.6, 'z', 7.4, 7.6, 9.85, 18.4, R); h.G(17., -51.4, 22.2, -47.4, 'x', 8.5, 8.5, 9.9, -49.4, R)
    h.F(8.3, -40.6, 21.7, -28.9, 4.8, 'roofwhite', 2.5); zt, xt = -58.3, 14.1
    b.lathe(xt, zt, [(1.55, -.4), (1.55, 9.9)], 'r1ol', 4 if far else 8, a0=math.pi / 8, a1=math.pi / 8 + 2 * math.pi, flat=True); b.lathe(xt, zt, [(2.0, 9.75), (1.35, 10.75), (.55, 12.4), (.04, 13.75)], R, 4 if far else 8, a0=math.pi / 8, a1=math.pi / 8 + 2 * math.pi, flat=True)
    n, e, s, w = sides(b, 8.4, -57., 21.5, -40.8)
    for z in (-51.6, -48.9, -44.6): u = z + 57.; [win(w, u, y, .95, 1.85, 'r1ol', WG, 1, 2, 'r1wt', 2) for y in (1.1, 4.8)]
    q = N(b, 15.6, 21.4, -61.1); win(q, 2.9, 1.1, 1.9, 1.9, 'r1ol', WG, 2, 2); win(q, 2.9, 4.7, 1.7, 1.8, 'r1ol', WG, 2, 2); win(q, 2.9, 7.55, .8, .9, 'r1ol', WG, 1, 1)
    for a in (-1, 0, 1): x, z = xt + (a * .7071 if a else 0) * 1.43, zt - (.7071 if a else 1) * 1.43; t = out(b, (x - .5 * (.7071 if a else 1), z - .5 * a * .7071), (x + .5 * (.7071 if a else 1), z + .5 * a * .7071), (xt, zt)); [one(t, .12, .88, y, y + 1.7, .03, 'r1olt', 1, 2, WG) for y in ((4.7, 7.7) if a else (1.2, 4.7, 7.7))]
    if not far:
        b.bar((xt, 13.7, zt), (xt, 14.5, zt), .03, 'r1blk'); b.bar((xt - .22, 14.15, zt), (xt + .22, 14.15, zt), .025, 'r1blk')
        q.box(0, q.L, 4.15, 4.35, 0, .06, 'r1olt'); w.box(0, w.L, 4.15, 4.35, 0, .06, 'r1olt')
    # porch at the north-west corner: small gable, turned posts, arched board
    zf = pgable(h, 8.6, 12.8, -61.5, -56.8, 3.0, 4.35, R, 'r1ol', (8.9, 10., 11.5, 12.5), .6, 'r1wt', .14, -1, .2); one(N(b, 9., 12.6, -57.), 1.2, 2.3, .6, 2.8, .02, 'r1wt', 1, 1, DG)
    if not far:
        q = N(b, 8.8, 12.6, zf); c = q.L / 2; q.band([(c + 1.25 * math.cos(t), 2.05 + .5 * math.sin(t)) for t in [math.pi * i / 8 for i in range(9)]], [(c + 1.45 * math.cos(t), 2.05 + .72 * math.sin(t)) for t in [math.pi * i / 8 for i in range(9)]], .1, 'r1wt')
        n0 = len(b.P)
        for x0, z0, x1, z1 in ((5.4, -64.6, 9.4, -64.6), (11.4, -64.6, 22.6, -64.6), (5.4, -64.6, 5.4, -30.)):
            L = math.hypot(x1 - x0, z1 - z0); g = [G(x, z) - 1331.3 for x, z in ((x0, z0), (x1, z1))]
            for y in (.25, 1.3): b.bar((x0, g[0] + y, z0), (x1, g[1] + y, z1), .02, 'r1blk')
            m = round(L / .42); [b.bar((x0 + (x1 - x0) * i / m, g[0] + (g[1] - g[0]) * i / m, z0 + (z1 - z0) * i / m), (x0 + (x1 - x0) * i / m, g[0] + (g[1] - g[0]) * i / m + 1.5, z0 + (z1 - z0) * i / m), .013, 'r1blk', 3) for i in range(m + 1)]
        b.free.append((n0, len(b.P)))

# ================================================================ Fine Arts West, 274 University Street: a former church on the slope above 1300 East
bk('r1fa', '#7e4538', '#6d3a2f', .5, var=.2); pl('r1fab', '#c9c5ba', .5)
def fineartswest(b):
    far = b.lod; M = 'r1fa'; h = Home(b, 1406.1, 1406.1, M, 'r1wt', .3); R = 'r1rtn'; BR = dict(frame=(.58, .58, .55), glass=(.14, .17, .18), mirror=.2, lit=.5, cool=.2, blinds=.35)
    h.G(1427., 99.6, 1471.8, 111.8, 'x', 9.55, 9.5, 11.15, 105.8, R); h.S(1428.4, 96.2, 1469.8, 100.2, 'z', 3.2, 4.0, R); h.G(1429., 96.2, 1440.4, 100.4, 'z', 3.9, 3.9, 6.4, 1434.8, R); h.G(1459.4, 96.2, 1471.4, 100.4, 'z', 4.4, 5.0, 6.7, 1465.4, R); h.F(1441.4, 111.2, 1459.4, 119.2, 4.65, 'roofwhite')
    h.G(1409.4, 111., 1431., 128.2, 'x', 3.75, 3.45, 6.05, 119.2, R); h.F(1410., 109.6, 1417., 112., 4.35, R); h.G(1427.4, 111.4, 1442., 129.8, 'z', 4.15, 4.25, 6.5, 1434.6, R); h.G(1458.9, 111.4, 1472.4, 129.6, 'z', 4.85, 4.95, 6.65, 1465.7, R)
    b.box(1458.7, -.5, 116.2, 5., 14.9, 6.2, M, 'r1con'); b.box(1413.4, 3., 118.8, 3.4, 4.0, 2.4, M, 'r1con'); b.box(1434.8, 3.5, 126.6, 2.7, 4.1, 1.5, M, 'r1con')
    e = E(b, 99.9, 111.5, 1471.5); one(e, 2.6, 7.7, 3.3, 9.0, .03, M, 5, 4, BR, .12); w = Wd(b, 99.9, 111.5, 1427.3); one(w, 3.6, 8., 8.2, 9.5, .03, M, 6, 1, BR, .1)
    v = Wd(b, 111.3, 127.9, 1409.7); [one(v, u - 1.1, u + 1.1, -3.1, 4.1, .04, 'r1wt', 2, 5, BR, .1) for u in (6.0, 10.2)]; one(v, 1.4, 2.5, 1.0, 2.9, .03, 'r1wt', 1, 2, BR); one(v, 13.2, 15.3, -3.3, -1.0, .03, 'r1wt', 3, 2, BR)
    s = S(b, 1409.7, 1427.7, 127.9); L = s.L                                                # 300 South: raised gallery with white rails, white doors behind it
    grid(s, 7.4, L, .5, 3.35, M, 3, 1, 2.6, 2.3, BR, 3, 1, .1, .02, s=.1); one(s, 1.6, 3.6, -3.2, -1., .03, 'r1wt', 3, 2, BR); grid(s, 9., L - .6, -2.9, -.2, M, 3, 1, 1.6, 1.8, DG, 2, 1, .1, .02); s.box(6.9, L, .22, .48, 0, 1.7, 'r1wt', always=True)
    if not far: bars(s, [(6.95, .1), (6.95, 1.64), (L, 1.64)], .48, 1.0, 'r1wt', .22, .02); [s.box(u - .07, u + .07, -3.2, .22, 1.5, 1.64, 'r1wt', bottom=False) for u in (7.2, 12.2, 17.2)]
    s = S(b, 1427.7, 1441.7, 129.5); one(s, 2.6, 3.6, 2.3, 3.1, .03, M, 1, 1, DG); one(s, 4.7, 5.6, -1.6, .7, .03, 'r1wt', 1, 1, dict(frame=(.6, .6, .57), glass=(.55, .55, .52), mirror=.02, lit=0., cool=0., blinds=1.)); one(s, 9.6, 13.2, .9, 4.2, .04, 'r1wt', 4, 3, BR)
    if not far: s.box(6., 8.4, -2., 5.9, 0, .25, M, bottom=False)
    e = E(b, 111.7, 129.3, 1472.12); e.face(5.2, 16.6, .9, 4.4, .02, 'r1fab', Pat(1.425, 3.5, .06, 1.365, .5, 3.4, .08, 0, 1, 1, **{**BR, 'blinds': .8}), 8, 1); e.box(4.6, 17.2, 4.4, 4.8, 0, 2.2, 'r1wt', always=True); e.box(16.6, 17.2, .5, 4.4, 0, 2.2, 'r1fab')
    if not far:
        [e.box(u - .08, u + .08, .8, 4.4, 2., 2.16, 'r1wt', bottom=False) for u in (4.8, 8.8, 12.8)]; [e.box(4.6, 12., -.2, .85 - .17 * i, 0, 2.2 + .32 * i, 'r1con', bottom=False) for i in range(4)]
        E(b, 99.9, 111.5, 1471.52).box(5.3, 6.2, 9.85, 9.97, 0, .06, 'r1wt'); E(b, 99.9, 111.5, 1471.52).box(5.4, 6.1, 9.62, 9.74, 0, .06, 'r1wt')
        q = rect(1456.3, 113.2, 1461.1, 119.2); [[g.box(0, g.L, 14.4 + y, 14.45 + y, -.08, -.04, 'r1rl') for y in (.45, .9)] + [g.box(u - .03, u + .03, 14.4, 15.3, -.08, -.04, 'r1rl', bottom=False) for u in [g.L * i / 4 for i in range(5)]] for g in b.walls(q)]

# ================================================================ 300 South: Maverik 508 East and the Junior League next to it
mat('r1mv', hx('#a3232b', .55), .45, 'none', 2.); kit.GLOW.add('r1mv'); pl('r1jl', '#d8cfb8', .54)
def mount(q, u, v, h): q.poly([(u - .75 * h, v), (u - .42 * h, v), (u - .08 * h, v + .62 * h), (u - .2 * h, v + .86 * h)], .02, 'r1let'); q.poly([(u - .3 * h, v), (u + .75 * h, v), (u + .12 * h, v + h)], .02, 'r1let')
def maverik508(b):
    far = b.lod; h = Home(b, 1312., 1312., 'r1wtw', 'r1wt'); h.F(-542.4, 208.9, -520.9, 221.5, 3.9, 'tnroof', .3); h.F(-545.2, 214., -542.2, 220.4, 2.6, 'tnroof'); n = N(b, -538.3, -524.2, 208.2); b.box(-531.2, -.8, 208.6, 14.1, 5.6, .8, 'r1wtw', 'r1wt'); units(b, [(-536., 214.6, 1.5, 1.6, 1.4), (-526.6, 215.2, 1.7, 1.6, 1.4)], 3.6)
    grid(n, 1.2, n.L - 1.2, .1, 2.9, 'r1wtw', 5, 1, 2.1, 2.5, {**DG, 'lit': 1.}, 2, 1, .1, .01, s=.1); n.box(0, n.L, 3.2, 4.3, 0, .15, 'r1mv', always=True)
    P = rect(-546.9, 182.5, -530.1, 190.4); b.top(P, 4.45, 'tnroof'); b.top(P, 3.7, 'r1wt', down=True); b.parapet(P, 4.45, .25, .15, 'r1mv')
    for q in b.walls(P):
        q.face(0, q.L, 3.7, 4.7, 0, 'r1mv')
        if far: continue
        if q.L > 10: q.text('MAVERIK', 2.0 if q.n[1] > 0 else q.L - 2.0, 3.98, .42, .02, .02, 'r1let', 'Arial Black', 'normal', simp=.05); q.text("ADVENTURE'S FIRST STOP", q.L / 2, 3.99, .4, .02, .02, 'r1let', 'Arial Narrow', 'bold', simp=.05); mount(q, 2.2 if q.n[1] < 0 else q.L - 1.6, 3.83, .72)
        else: q.text('MAVERIK', 3., 3.92, .55, .02, .02, 'r1let', 'Arial Black', 'normal', simp=.05); mount(q, 6.7, 3.82, .75)
    for x in (-542.6, -534.4):
        b.box(x, -1., 186.4, .55, 4.75, .55, 'r1blk')
        if not far: b.box(x + 1.3, -.8, 186.4, 1.0, 1.9, .6, 'r1blk'); b.box(x + 1.3, 1.1, 186.4, 1.0, .35, .6, 'r1mv'); b.box(x + .7, -1., 186.4, 3.4, .35, 1.2, 'r1con')
def juniorleague(b):
    far = b.lod; h = Home(b, 1313.8, 1313.8, 'r1jl', 'r1wt', .35); h.G(-501.9, 190.3, -487.8, 221.7, 'z', 6.05, 5.95, 7.35, -494.9, 'r1rbr'); b.box(-497.8, 6.4, 205.8, 1.6, 1., 1.2, 'r1rbr') if not far else None
    n = N(b, -501.55, -488.15, 190.65); L = n.L; W = {**DG, 'blinds': .3}
    for u in (1.7, 3.9, 9.4, 11.6): one(n, u - .85, u + .85, 3.55, 5.0, .03, 'r1jl', 1, 1, W)
    for u in (9.4, 11.6): one(n, u - .85, u + .85, .5, 2.1, .03, 'r1jl', 1, 1, W)
    one(n, 7.2, 8.2, -.1, 2.15, .03, 'r1jl', 1, 1, W); grid(n, .9, 6.6, 1.4, 2.1, 'r1jl', 6, 1, .85, .6, W, 1, 1, .06, .02, s=.05)
    if not far: n.text('J', 6.75, 3.9, 1.2, .02, .1, 'r1red', 'Georgia', 'bold', simp=.04); n.box(6.2, 7.25, 3.68, 3.76, .02, .08, 'r1red')

# ================================================================ 722 East 300 South
bk('r1br7', '#7a3a2c', '#682f24', .45)
def house722(b):
    far = b.lod; M = 'r1br7'; h = Home(b, 1324.9, 1324.9, M, 'r1wt', .4); h.H(-31.2, 181.2, -20.3, 192.8, 6.0, 9.15, 3.4, 'r1rlt'); h.C(-22.4, 185.6, 9.7, .8, M); h.S(-19.4, 176.9, -8.9, 203.6, 'z', 8.65, 7.35, 'r1rlt')
    n = N(b, -19., -9.3, 177.3); L = n.L; one(n, 2.4, 3.5, .1, 2.4, .02, 'r1wt', 1, 1, DG); win(n, 5.6, .9, 1.1, 1.8, M); win(n, 8.4, .9, 1.1, 1.8, M); [win(n, u, 4.4, 1.1, 1.7, M) for u in (2.95, 5.6, 8.4)]
    aw(n, 2.95, 2.4, 1.9, .95, .55, 'r1wt', 1, 1, 1, None, .1, dict(frame=(.56, .56, .53), glass=(.5, .5, .47), mirror=.02, lit=.5, cool=0., blinds=1.), .1)
    if not far:
        r = [(2.95 + 1.05 * math.cos(math.pi * i / 6), 2.4 + 1.05 * math.sin(math.pi * i / 6)) for i in range(7)]; [n.quad([(*r[i], .6), (*r[i + 1], .6), (*r[i + 1], 0), (*r[i], 0)], None, 'r1wt') for i in range(6)]; n.box(1.9, 4., 2.25, 2.42, 0, .6, 'r1wt'); [n.text('7' if i == 0 else '2', 6.95, 2.9 - .62 * i, .5, .02, .06, 'r1let', 'Arial', 'bold', simp=.05) for i in range(3)]; n.box(2.2, 3.7, -.6, .1, 0, 1.1, 'r1con')

# ================================================================ 300 South, the first houses east of 600 East
pl('r1ta', '#c3ab88', .5); pl('r1cr', '#dccba6', .54); pl('r1pg', '#c5c8aa', .52); pl('r1tn', '#cdb78e', .53)
def houses600(b):
    far = b.lod; gy = 1318.8
    # 602: tan, white windows and a white hood on the 600 East side; its north front stands behind trees
    h = Home(b, gy, 1318.18, 'r1ta', 'r1wt', .5); d = h.dy; h.H(-307.9, 178.8, -296., 197.4, 7.35, 10.75, 5.4, 'r1rgb'); h.H(-304.4, 179.9, -299.6, 185., 9.0, 9.75, 1.6, 'r1rgb'); h.S(-307.8, 176.8, -296.2, 179.2, 'z', 4.2, 4.7, 'r1rgb', open_='n'); h.C(-296.7, 190.7, 11.1); h.C(-306.7, 182.4, 10.7)
    w = Wd(b, 179.3, 196.9, -307.4)
    for u in (3., 6.2, 13.2): win(w, u, d + 1.1, 1.0, 1.7, 'r1ta'); win(w, u, d + 4.5, 1.0, 1.7, 'r1ta')
    win(w, 9.7, d + 4.5, 1.0, 1.7, 'r1ta')
    if not far: w.box(8.4, 11., d + 3.3, d + 3.55, 0, 1.1, 'r1wt'); [w.box(u - .06, u + .06, d + 2.7, d + 3.3, 0, .8, 'r1wt') for u in (8.6, 10.8)]
    one(w, 9.2, 10.3, d + .4, d + 2.6, .02, 'r1wt', 1, 1, DG)
    # 612: low cream house, pale roof, porch with a glazed door towards the west end
    h = Home(b, gy, 1318.76, 'r1cr', 'r1wt', .4); h.G(-288., 177.9, -277.2, 189., 'x', 3.3, 3.75, 6.85, 184.2, 'r1rlt'); h.G(-287.7, 187., -283.2, 192.3, 'z', 3.7, 3.7, 4.5, -285.5, 'r1rlt'); h.S(-283.3, 187.9, -277.6, 190.8, 'z', 4.0, 2.6, 'r1rlt')
    n = N(b, -287.6, -277.6, 178.3); win(n, 1.6, 1.1, 1.1, 1.5, 'r1cr', WG, 1, 1); win(n, 3.2, 1.1, 1.1, 1.5, 'r1cr', WG, 1, 1); win(n, 5.8, 1.1, 1.9, 1.5, 'r1cr', WG, 2, 1); one(n, 7.6, 9., .4, 2.7, .02, 'r1wt', 2, 1, DG); w = Wd(b, 178.3, 188.6, -287.6); win(w, 3.2, 1.1, 1.9, 1.5, 'r1cr', WG, 2, 1)
    if not far:
        n.box(7.2, 9.6, -.6, .35, 0, 1.5, 'r1con'); n.box(7.1, 9.7, 2.85, 3.05, 0, 1.6, 'r1wt'); [n.box(u - .05, u + .05, .35, 2.85, 1.4, 1.5, 'r1blk', bottom=False) for u in (7.3, 8.3, 9.5)]; bars(n, [(9.55, .1), (9.55, 1.45), (8.5, 1.45)], .35, .9, 'r1blk', .3); bars(n, [(0., 3.4), (7., 3.4)], -.4, 1.1, 'r1blk', .3)
    # 616, 618: pale green double house, grey hips, a small gable with an attic window over the porch
    h = Home(b, gy, 1319.15, 'r1pg', 'r1wt', .45); d = h.dy; h.H(-273.4, 179.6, -262.7, 196.5, 3.2, 6.5, 4.2, 'r1rlt'); h.C(-264.2, 182., 6.6, .7); h.S(-273.4, 177.4, -262.8, 180.2, 'z', 2.75, 3.6, 'r1rlt', open_='n'); h.G(-270.6, 178.6, -265.6, 183., 'z', 3.9, 3.9, 5.7, -268.1, 'r1rlt', gable='r1pg')
    n = N(b, -273., -263.1, 180.05); [win(n, u, d + 1., 1.2, 1.6, 'r1pg', WG, 1, 2) for u in (1.6, 8.3)]; [one(n, u - .5, u + .5, d + .4, d + 2.6, .02, 'r1wt', 1, 1, DG) for u in (4., 5.9)]; one(N(b, -270., -266.2, 179.03), 1.3, 2.5, d + 4.2, d + 4.8, .03, 'r1wt', 3, 1, WG)
    # 624: tall tan house with a round corner bay, brown hips and dormers
    h = Home(b, gy, 1319.5, 'r1tn', 'r1wt', .5); d = h.dy; h.H(-260.2, 180., -248.2, 195.2, 7.1, 10.1, 4.4, 'r1rbr'); h.G(-260.2, 184., -248.2, 191., 'x', 7.3, 7.3, 9.45, 187.5, 'r1rbr', gable='r1tn'); h.F(-259.9, 195., -248.4, 200.6, 6.75, 'tnroof'); h.S(-254.3, 177.7, -248.3, 180.3, 'z', 3.9, 4.6, 'r1rbr', open_='n'); h.C(-259.2, 182.8, 10.6, 1.1, 'r1br7'); h.C(-253., 192., 9.6, .8, 'r1br7')
    x, z = -257.4, 180.6; k = 5 if far else 10; b.lathe(x, z, [(1.9, -.6), (1.9, d + 7.)], 'r1tn', k, a0=math.pi, a1=2 * math.pi); b.lathe(x, z, [(2.4, d + 7.05), (.05, d + 8.7)], 'r1rbr', k, a0=math.pi, a1=2 * math.pi); b.lathe(x, z, [(2.4, d + 6.85), (2.4, d + 7.05)], 'r1wt', k, a0=math.pi, a1=2 * math.pi)
    for a in (-1, 0, 1): c, s_ = math.cos(-math.pi / 2 + a * .95), math.sin(-math.pi / 2 + a * .95); q = out(b, (x + 1.93 * c + .5 * s_, z + 1.93 * s_ - .5 * c), (x + 1.93 * c - .5 * s_, z + 1.93 * s_ + .5 * c), (x, z)); [one(q, .1, .9, d + y, d + y + 1.8, .0, 'r1wt', 1, 2, WG) for y in (1.1, 4.5)]
    n = N(b, -259.7, -248.7, 180.5); [win(n, u, d + y, 1., 1.8, 'r1tn') for u, y in ((2.2, 1.), (2.2, 4.5), (5., 4.5))]; one(n, 4.4, 5.4, d + .4, d + 2.6, .02, 'r1wt', 1, 1, DG); w = Wd(b, 180.5, 194.7, -259.7); [win(w, u, d + y, 1., 1.8, 'r1tn') for u in (4.2, 7., 11.) for y in (1., 4.5)]; one(Wd(b, 184.5, 190.5, -259.66), 1.9, 4.1, d + 7.4, d + 8.4, .03, 'r1wt', 3, 1, WG)
    h.H(-256.6, 179.8, -253.2, 184., 8.6, 9.4, 1.4, 'r1rbr'); one(N(b, -256., -253.8, 180.28), .2, 2., d + 7.8, d + 8.45, .03, 'r1wt', 3, 1, WG)

# ================================================================ The Wilshire: tan concrete, dark strips of windows, the corner bowed towards University Boulevard
pl('r1wi', '#c9b99a', .53); pl('r1wib', '#b8a888', .52)
def wilshire(b):
    far = b.lod; M = 'r1wi'; H, T = 3.35, 25.1; XE = 587.; C = [(570.8, 426.4), (574., 426.6), (577.6, 428.2), (580.8, 431.), (583.6, 434.4), (585.8, 438.2), (587., 442.6), (587., 447.)]; D = [(590.4, 472.), (592., 474.6), (593.4, 478.), (594.2, 482.4)]
    P = C + [(589.6, 447.), (589.6, 453.), (587., 453.), (587., 472.)] + D + [(594.2, 495.6), (570.8, 495.6)]; b.top(P, 23.8, 'roofwhite'); BD = dict(frame=(.09, .09, .095), glass=(.10, .125, .14), mirror=.3, lit=.35, cool=.5, blinds=.25); c0 = (579., 460.); F0 = 1.65
    def strip(q, u0, u1, px): q.face(u0, u1, F0, F0 + 7 * H, 0, M, Pat(u1 - u0, H, 0., None, .75, 2.55, .12, 0, px, 1, **BD), 1, 7); q.face(u0, u1, F0 + 7 * H, T, 0, M); q.face(u0, u1, -1.6, F0, 0, M)
    for q in b.walls(P):
        x, z = (q.a[0] + q.b[0]) / 2 if hasattr(q, 'b') else q.p(q.L / 2, 0)[0], q.p(q.L / 2, 0)[2]
        if q.n[0] < -.9 and q.L > 40:                                                      # west side: a plain field, then groups of small strips, deep loggias in the south half
            q.face(0, q.L, -1.6, T, 0, M); grid(q, 0.05, 2.2, F0, F0 + 7 * H, M, 1, 7, 2.0, 1.7, BD, 2, 1, .12, .01, s=.8)
            for u0, u1, n, W, h_ in ((13., 28., 3, 4.0, 1.1), (30., 39., 2, 3.8, 1.9), (45., 60., 3, 4., 1.1)): grid(q, u0, u1, F0, F0 + 7 * H, M, n, 7, W, h_, BD, 3, 1, .3 if h_ > 1.5 else .12, .01)
            continue
        if q.n[0] > .15 and z < 447.05 or (q.n[1] < -.9 and x < 575): strip(q, 0, q.L, max(1, round(q.L / 1.25))); continue
        if z > 471.9 and q.n[0] > .15:
            if q.L > 10: strip(q, 5.6, q.L, 6); q.face(0, 5.6, -1.6, T, 0, M)
            else: strip(q, 0, q.L, max(1, round(q.L / 1.25)))
            continue
        q.face(0, q.L, -1.6, T, 0, M)
    if not far:
        b.parapet(P, 23.8, T - 23.8, .35, M)
        for q in b.walls(P):
            z = q.p(q.L / 2, 0)[2]
            if q.n[0] > .15 and (z < 447.05 or z > 471.9) and q.L < 10 : [q.box(0, q.L, F0 + H * i + 2.6, F0 + H * i + 2.75, 0, .08, 'r1wib', bottom=False, sides=False) for i in range(7)]
    b.top(rect(575.8, 495.6, 592.2, 507.2), 21.4, 'roofwhite'); b.top(rect(570.8, 495.6, 575.8, 506.8), 6.9, 'roofwhite')
    for q in sides(b, 575.8, 495.6, 592.2, 507.2)[1:]: q.face(0, q.L, -1.6, 22., 0, M)
    for q in (S(b, 570.8, 575.8, 506.8), Wd(b, 495.6, 506.8, 570.8)): q.face(0, q.L, -1.6, 7.2, 0, M)
    grid(E(b, 495.6, 507.2, 592.2), .6, 2.2, F0, F0 + 6 * H, M, 1, 6, 1.1, 1.2, BD, 1, 1, .1, .01); units(b, [(580., 458., 5., 9., 1.6), (580., 440., 4., 5., 1.4), (584., 501.5, 5., 5., 2.2)], 22.6)

# ================================================================ 500 South, north side: 1319, 1323 and 1331 East
pl('r1b19', '#d8cdb2', .54); bk('r1b23', '#9a4a34', '#86402c', .5); bk('r1b31', '#b9835a', '#a26a44', .52, var=.5); mat('r1tim', hx('#a8432c', .5), .8, 'none', 2.)
def houses500(b):
    far = b.lod; g = 1397.8
    # 1319: low grey hip with a wide dormer, open porch with slatted rails
    h = Home(b, g, g, 'r1b19', 'r1wt', .5); h.box(1419.5, 592., 1430., 607.2, 3.05); f = bare(h); h.H(1419.2, 591.8, 1430.2, 610., 3.05, 5.5, 5.2, 'r1rg'); f(); h.H(1421.8, 602.6, 1427.6, 607.4, 4.75, 5.55, 1.6, 'r1rg')
    s = S(b, 1420., 1429.5, 606.7); one(s, 3.9, 4.9, .7, 2.8, .02, 'r1wt', 1, 1, DG); win(s, 1.8, 1.2, 1.9, 1.5, 'r1b19', WG, 2, 1); win(s, 7.2, 1.2, 1.9, 1.5, 'r1b19', WG, 2, 1); one(S(b, 1422.3, 1427.1, 606.92), .6, 4.2, 4.05, 4.65, .02, 'r1wt', 5, 1, WG); w = Wd(b, 592.5, 606.7, 1420.); win(w, 9., 1.1, 1.6, 1.5, 'r1b19', WG, 2, 1); win(E(b, 592.5, 606.7, 1429.5), 4., 1.1, 1.6, 1.5, 'r1b19', WG, 2, 1)
    if not far:
        b.box(1424.7, -1.2, 608.2, 9.7, 1.8, 3., 'r1b19', 'r1con'); [b.box(x, .6, 609.4, .34, 2.3, .34, 'r1b19') for x in (1420.2, 1423.4, 1426., 1429.2)]; q = S(b, 1420.2, 1429.2, 609.4); bars(q, [(0, 0), (3.2, 0)], .6, .85, 'r1b19', .2, .03); bars(q, [(5.8, 0), (9., 0)], .6, .85, 'r1b19', .2, .03)
        [b.box(1424.7, -1.6, 610.1 + .33 * i, 2.4, 1.95 - .24 * i, .36, 'r1con') for i in range(6)]
        for x in (1423.1, 1426.3): q = E(b, 609.8, 612.2, x); bars(q, [(0, 0), (2.4, 0)], .1, .8, 'r1b19', .3, .025)
    # 1323: gable to the street with white boards and red timbers, porch on white lattice posts
    h = Home(b, g, g, 'r1b23', 'r1wt', .45); h.G(1431., 594., 1443., 608., 'z', 3.35, 3.35, 5.75, 1437., 'r1rg'); h.S(1435., 591.9, 1441.6, 594.6, 'z', 2.9, 3.5, 'r1rg'); h.C(1441.6, 603., 5.9, .9, 'r1b23')
    zf = pgable(h, 1431., 1443., 607.6, 611., 3.35, 5.8, 'r1rg', 'r1wt', (), .6, vb=.42, fm='r1b23'); s = S(b, 1431., 1443., zf + .02); c = 6.
    for a in (-1, 1): one(s, c + a * .85 - .45, c + a * .85 + .45, 4.0, 4.75, .02, 'r1tim', 1, 1, WG)
    q = S(b, 1431.4, 1442.6, 607.56); one(q, 5., 6.1, .6, 2.8, .02, 'r1wt', 1, 1, DG); win(q, 2.6, 1.1, 2., 1.6, 'r1b23', WG, 2, 1); win(q, 8.6, 1.1, 2., 1.6, 'r1b23', WG, 2, 1); e = E(b, 594.4, 607.6, 1442.55); [win(e, u, 1.1, 1.2, 1.4, 'r1b23', WG, 1, 1) for u in (3.4, 9.6)]
    if not far:
        s.box(.6, 11.4, 3.55, 3.7, 0, .05, 'r1tim'); [s.box(c + u - .06, c + u + .06, 3.7, t, 0, .05, 'r1tim', bottom=False) for u, t in ((0, 5.4), (-1.6, 4.8), (1.6, 4.8), (-3., 4.25), (3., 4.25))]
        for a in (-1, 1): s.quad([(c + a * 3.05, 3.7, .06), (c + a * 2.9, 3.7, .06), (c + a * 1.55, 4.75, .06), (c + a * 1.7, 4.75, .06)], s.N(), 'r1tim')
        for x in (1433., 1435.3, 1438.7, 1441.):
            for d in (-.24, .24): b.box(x + d, .6, zf, .09, 2.5, .09, 'r1wt')
            q = S(b, x - .24, x + .24, zf + .05); [q.quad([(0, y, 0), (.05, y, 0), (.48, y + .5, 0), (.43, y + .5, 0)] if i % 2 else [(.43, y, 0), (.48, y, 0), (.05, y + .5, 0), (0, y + .5, 0)], q.N(), 'r1wt') for i, y in enumerate((.6, 1.1, 1.6, 2.1, 2.6))]
        [b.box(1437., -1.2, 611. + .33 * i, 2.8, 1.65 - .22 * i, .36, 'r1con') for i in range(5)]
    # 1331: steep brick gable to the street, one wide window with a white arched head
    h = Home(b, g, g, 'r1b31', 'r1wt', .35); h.G(1455., 597.4, 1463.4, 606., 'z', 4.35, 4.3, 6.85, 1459., 'r1rbr'); h.G(1454.9, 604.4, 1463.7, 609.9, 'x', 5.0, 4.2, 7.05, 606.6, 'r1rbr'); h.G(1454.9, 606.4, 1461.5, 610.5, 'z', 3.3, 3.3, 6.85, 1458.2, 'r1rbr'); h.C(1462.2, 608.9, 7.4, .8, 'r1b31')
    s = S(b, 1455.25, 1461.15, 610.15); aw(s, 2.95, .95, 2.9, 2.0, .03, 'r1b31', 2, 3, 2, None if far else 'r1wt', .16, WG, .12); one(S(b, 1461.2, 1463.3, 609.55), .5, 1.5, .3, 2.4, .03, 'r1wt', 1, 1, DG); w = Wd(b, 597.8, 610., 1455.3); win(w, 5., 1.1, 1.3, 1.5, 'r1b31', WG, 2, 1)

# ================================================================ 261 East 300 South: plain orange-brown brick block behind maples
bk('r1b61', '#a5623c', '#935434', .5)
def block261(b):
    far = b.lod; X0, X1, Z0, Z1 = -1125.2, -1097.4, 102.8, 132.6; M = 'r1b61'; P = rect(X0, Z0, X1, Z1); I = rect(X0 + 3.8, Z0, X1 - 3.8, Z1 - 3.8); b.top(P, 12., 'roof'); Y = 12.45; n, e, s, w = sides(b, X0, Z0, X1, Z1)
    for q in (n, e, s, w): q.face(0, q.L, -1.2, Y if q is not n else 12.3, 0, M); q.box(-.05, q.L + .05, Y - .3, Y, -.2, .06, 'r1wib', always=True) if q is not n else None
    a = 3.8; yi = 14.2
    b.quad([(X0, Y, Z0), (X0, Y, Z1), (X0 + a, yi, Z1 - a), (X0 + a, yi, Z0)], (-.45, .9, 0), 'r1wib'); b.quad([(X1, Y, Z0), (X1, Y, Z1), (X1 - a, yi, Z1 - a), (X1 - a, yi, Z0)], (.45, .9, 0), 'r1wib'); b.quad([(X0, Y, Z1), (X1, Y, Z1), (X1 - a, yi, Z1 - a), (X0 + a, yi, Z1 - a)], (0, .9, .45), 'r1wib')
    for p, q, m in (((X0 + a, Z0), (X0 + a, Z1 - a), (1, 0, 0)), ((X1 - a, Z0), (X1 - a, Z1 - a), (-1, 0, 0)), ((X0 + a, Z1 - a), (X1 - a, Z1 - a), (0, 0, -1))): b.quad([(p[0], 12., p[1]), (q[0], 12., q[1]), (q[0], yi, q[1]), (p[0], yi, p[1])], m, 'r1wib')
    for x, g in ((X0, 1), (X1, -1)): b.quad([(x, 12., Z0), (x + g * a, 12., Z0), (x + g * a, yi, Z0), (x, Y, Z0)], (0, 0, -1), 'r1wib')
    for u in (15.6, 22.): [one(w, u - .8, u + .8, y, y + 1.7, .02, M, 2, 1, DG) for y in (1.3, 5., 8.7)]
    units(b, [(-1111., 112., 3., 3., 1.6), (-1107., 121., 2.4, 2.4, 1.4)], 12.)

# ================================================================ 351 South 300 East: green brick house beside the Orthodox church
mat('r1gb', hx('#3a4a38', .42), .8, 'brick', 2., course=.075, block=.22, joint=.012, js=-.4, grime=.25); pl('r1gbt', '#cfcdbf', .54)
def house351(b):
    far = b.lod; h = Home(b, 1303.6, 1303.6, 'r1gb', 'r1gbt', .7); T = 'r1gbt'; h.H(-1030., 298.4, -1016.2, 307.8, 7.15, 9.85, 4.6, 'r1rdk'); h.F(-1016.95, 301.6, -1014.4, 307.6, 7.3, 'r1rdk'); h.H(-1029.2, 300.9, -1025.6, 305.3, 8.45, 9.3, 1.9, 'r1rdk'); w = Wd(b, 298.9, 307.3, -1029.3); s = S(b, -1029.3, -1016.9, 307.3); L = w.L; M = 'r1gb'
    one(Wd(b, 301.6, 304.6, -1028.52), .3, 2.7, 7.6, 8.4, .03, 'r1rgb', 2, 1, DG)
    for q in (w, s): q.box(0, q.L, 6.3, 7.1, 0, .1, T, always=True)
    for u in (1.7, 4.2, 6.7): win(w, u, 4.2, 1.05, 2.0, M, WG, 1, 2, T)
    one(w, 1.1, 2.2, .75, 3.0, .02, T, 1, 1, DG); win(w, 5.4, 1.1, 2.0, 1.9, M, WG, 2, 2, T); win(s, 1.9, 4.3, .8, 1.6, M, WG, 1, 2, T); win(s, 1.9, 1.3, .95, 2.0, M, WG, 1, 2, T); win(s, 6., 4.3, 1.05, 1.7, M, WG, 1, 2, T); win(s, 6., 1.2, 1.05, 1.9, M, WG, 1, 2, T); win(s, 9.6, 4.3, 1.05, 1.7, M, WG, 1, 2, T); win(s, 9.6, 1.2, 1.05, 1.9, M, WG, 1, 2, T)
    b.quad([(-1031.9, 3.7, 298.7), (-1029.3, 4.2, 298.7), (-1029.3, 4.2, 307.5), (-1031.9, 3.7, 307.5)], (-.19, .98, 0), 'r1rdk'); b.extrude(rect(-1031.9, 298.7, -1029.3, 307.5), 3.3, 3.7, T, T); b.top(rect(-1031.9, 298.7, -1029.3, 307.5), 3.3, T, down=True); b.extrude(rect(-1031.6, 298.9, -1029.3, 307.3), -.8, .7, M, 'r1con')
    if not far:
        for q, us in ((w, (0, L)), (s, (0,))):
            for u in us: a, c = (u, u + .75) if u == 0 else (u - .75, u); [q.box(a, c, y, y + .5, 0, .05, M, bottom=False) for y in [.9 + .62 * i for i in range(8)]]; q.box(a - .1 if u == 0 else a, c if u == 0 else c + .1, 5.85, 6.3, 0, .16, T)
            q.dentils(0, q.L, 6.8, 6.94, .1, .2, .22, .5, T)
        for z in (299.2, 301.7, 304.4, 307.): b.lathe(-1031.4, z, [(.17, .7), (.13, 1.), (.12, 3.0), (.2, 3.3)], 'r1wt', 6)
        q = Wd(b, 299.2, 307., -1031.4); bars(q, [(0, 0), (1.9, 0)], .7, .8, 'r1wt', .2, .025); bars(q, [(3., 0), (7.8, 0)], .7, .8, 'r1wt', .2, .025); [b.box(-1032.1 - .3 * i, -.8, 301.65, .34, 1.25 - .22 * i, 1.1, 'r1con') for i in range(4)]

LANDMARKS = [
    LM('east400s_845_853e', '845 East, Wasatch Vision Clinic, Heart of Gold Tattoo', (295., 361.), 1330.0, row400, 290, [(279., 374.), (299., 374.), (311., 374.), (290., 360.)], 346691215, 346691228, 455584438),
    LM('deseret_building', 'Deseret Building, 79 South Main', (-1746., -360.), 1315.4, deseret, 290, [(-1763., -360.), (-1746., -345.), (-1735., -345.)], 33192119),
    LM('sinclair_210s_700e', 'Sinclair, 210 South 700 East', (-126., -52.), 1327.2, sinclair, 290, [(-138., -70.), (-118., -50.), (-139., -50.), (-114., -64.)], 595951414),
    LM('office_560e_500s', '560 East 500 South', (-407., 669.), 1307.8, office560, 250, [(-407., 656.), (-426., 668.), (-389., 668.)], 593160761),
    LM('studio_520e_500s', '520 East 500 South', (-487., 684.), 1306.8, studio520, 250, [(-487., 666.), (-503., 685.), (-472., 685.)], 593161797),
    LM('flats_207s_600e', '207 South 600 East', (-288., -50.), 1322.8, flats207, 250, [(-308., -50.), (-288., -65.), (-300., -65.), (-268., -50.)], 595951997),
    LM('south_temple_1002e', '1002 East South Temple', (690., -528.), 1365.1, hosp1002, 295, [(664., -545.), (700., -547.), (722., -547.), (662., -510.)], 172156871),
    LM('office_24s_1100e', '24 South 1100 East', (833., -518.), 1371.3, office1100, 250, [(820., -530.), (835., -549.), (852., -520.), (818., -512.)], 573002012),
    LM('flats_275s_400e', '273 and 275 South 400 East', (-785., 120.), 1308.5, flats275, 220, [(-792., 112.), (-792., 128.), (-785., 135.)], 595951264),
    LM('house_734e_200s', '734 East 200 South', (15., -45.), 1331.3, house734, 290, [(15., -65.), (4., -50.), (25., -50.)], 509349846),
    LM('fine_arts_west', 'Fine Arts West, 274 University Street', (1441., 113.), 1406.1, fineartswest, 295, [(1475., 105.), (1475., 120.), (1450., 132.), (1406., 118.)], 133337011),
    LM('maverik_508e', 'Maverik, 508 East 300 South', (-534., 202.), 1312.0, maverik508, 200, [(-549., 186.), (-538., 180.), (-528., 194.), (-531., 206.)], 595951398, 462897279),
    LM('junior_league', 'Junior League, 526 East 300 South', (-495., 206.), 1313.8, juniorleague, 150, [(-495., 188.), (-504., 206.), (-485., 206.)], 462897278),
    LM('house_722e_300s', '722 East 300 South', (-20., 190.), 1324.9, house722, 200, [(-14., 174.), (-26., 178.), (-6., 190.)], 509349918),
    LM('houses_602_624e_300s', '602, 612, 618 and 624 East 300 South', (-278., 188.), 1318.8, houses600, 290, [(-302., 174.), (-282., 175.), (-268., 175.), (-254., 175.), (-311., 188.)], 595951367, 595951895, 595951396, 595951325, 595951872),
    LM('the_wilshire', 'The Wilshire', (582., 465.), 1342.1, wilshire, 295, [(567., 440.), (590., 435.), (597., 485.), (584., 510.)], 230129469),
    LM('houses_500s_1319e', '1319, 1323 and 1331 East 500 South', (1441., 602.), 1397.8, houses500, 290, [(1425., 614.), (1437., 614.), (1458., 613.), (1447., 600.)], 346949379, 346949380, 346949381),
    LM('block_261e_300s', '261 East 300 South', (-1111., 118.), 1304.2, block261, 150, [(-1111., 136.), (-1128., 118.), (-1094., 118.)], 595952086),
    LM('house_351s_300e', '351 South 300 East', (-1023., 303.), 1303.6, house351, 250, [(-1034., 303.), (-1012., 303.)], 595951103),
]
