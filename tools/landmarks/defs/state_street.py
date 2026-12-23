# State Street, South Temple to 400 South: the buildings on both sides that had no model of their own.
# Plan: OSM set right by the lidar's edges; heights and roofs: lidar. Faces: docs/observed_downtown.md section 2 with its films (looked at in the player only) and freely licensed
# photographs (photos/state_street and Wikimedia Commons: Plandome, Astra Tower, Maverik Base Camp, Liberty Sky, Belvedere, O.C. Tanner; looked at on the page only, nothing kept).
# A face that no picture shows is a plain wall.
import random
import kit
from kit import *
from defs.apartments import cheek, flat, bars
from defs.trolley_north import units, ell, clawn, G, osm
from defs.south4th_east import S, E, Wd, N, one, wallpq, LM, DK, RM
from defs.south4th_mid import *
from defs.side_200_500e import aw, rose, box4, WH, BL, SH, NO
from defs.main_street import row, wins, trims, ST, SW, OF

pl('s9wh', '#dcdcd6', .55); pl('s9grw', '#c3c3bd', .5); pl('s9blk', '#2c2624', .5); pl('s9dk', '#3a3a3e', .5); pl('s9mid', '#77777a', .5); mat('s9let', hx('#f2f0ea', .75), .6, 'none', 2.); kit.GLOW.add('s9let'); mat('s9wt', hx('#f2f0ea', .62), .7, 'none', 2.)
mat('s9red', hx('#c23a28', .6), .7, 'none', 2.); mat('s9yel', hx('#e2b41e', .75), .5, 'none', 2.); mat('s9rail', hx('#9aa0a4', .5), .45, 'metal', 2.); mat('s9steel', hx('#4a4e54', .45), .5, 'metal', 2.); mat('s9cgl', (.24, .33, .33), .12, 'none', 2.)
SG = dict(frame=(.05, .055, .06), glass=(.16, .20, .22), mirror=.22, lit=.7, cool=.5, blinds=.1); TG = dict(frame=(.10, .13, .13), glass=(.20, .34, .31), mirror=.3, lit=.35, cool=.6, blinds=.3); BG = dict(frame=(.30, .33, .36), glass=(.12, .22, .36), mirror=.42, lit=.3, cool=.75, blinds=.2)
def grid(q, u0, u1, y0, y1, m, n, f, W, H, st=SG, px=1, py=1, d=.14, o=0., arch=0, s=None):
    """A field of n by f equal windows W by H, each in the middle of its cell (or s above the cell's foot)."""
    c, h = (u1 - u0) / n, (y1 - y0) / f; s = (h - H) / 2 if s is None else s; q.face(u0, u1, y0, y1, o, m, Pat(c, h, (c - W) / 2, (c + W) / 2, s, s + H, d, arch, px, py, **st), n, f)
def post(b, x, z, y0, y1, r, m, k=8): b.lathe(x, z, [(r, y0), (r, y1)], m, 4 if b.lod else k)
def slab(b, P, y0, y1, m, top=None): b.extrude(P, y0, y1, m, top or m); b.top(P, y0, m, down=True)

# ================================================================ Hotel Plandome, the Jackalope and the low Newhouse Realty building
pl('s9pl', '#e6d3a4', .56); pl('s9plg', '#c9c9c4', .5); bk('s9raw', '#8a5442', '#6f4335', .48, var=.4); mat('s9jk', hx('#5b86a0', .5), .75, 'none', 2.); bk('s9jt', '#b4946e', '#a08260', .5); bk('s9nh', '#7d6450', '#6f5846', .48); pl('s9nhw', '#c9d4dc', .52); pl('s9sgn', '#25272c', .45)
def plandome(b):
    far = b.lod; X0, X1, Z0, Z1 = -1585.5, -1557.9, 356.1, 373.6; Y, C = 's9pl', 's9plg'; R, T = 12.4, 13.5
    P = rect(X0, Z0, X1, Z1); b.top(P, R, 'roofwhite'); b.parapet(P, R, T - R, .35, Y)
    def front(q, n):
        L = q.L; p = L / n; q.face(0, L, 4.3, 10.9, 0, Y); q.face(0, L, 10.9, 12.2, 0, C); q.face(0, L, 12.2, T, 0, Y); q.face(0, L, -1.6, 4.3, 0, 's9blk')
        for y in (4.55, 8.15): grid(q, 0, L, y, y + 2.3, Y, n, 1, 1.55, 2.2, SW, 2, 2, .2, .02)
        trims(q, [(3.65, 4.35, .3, C), (11.95, 12.3, .85, C), (13.35, 13.55, .1, C)]); grid(q, .3, L - .3, .1, 3.5, 's9blk', n, 1, p - .7, 3.0, SG, 2, 2, .12, .02, s=.1)
        if far: return
        for k in range(n + 1):
            u = p * k; a, c = max(0, u - .5), min(L, u + .5); q.box(a, c, 4.35, 10.1, 0, .16, Y, bottom=False); q.box(max(0, u - .56), min(L, u + .56), 10.1, 10.75, 0, .24, C); q.boss(min(max(u, .3), L - .3), 10.45, .3, .3, .24, .42, C, 6); q.box(max(0, u - .25), min(L, u + .25), 12.3, 13.35, 0, .12, C, bottom=False)
        for k in range(n):
            u = p * (k + .5); q.box(u - .85, u + .85, 6.8, 7.0, 0, .12, C, bottom=False); q.box(u - .8, u + .8, 7.25, 7.95, .0, .05, Y, bottom=False); q.box(u - .9, u + .9, 8.0, 8.16, 0, .14, C, bottom=False); q.face(p * k + .35, p * (k + 1) - .35, 2.65, 2.75, .05, 's9dk')
        q.dentils(0, L, 11.7, 11.95, 0, .5, .75, .5, C)
        [clawn(q, p * k + .4, p * (k + 1) - .4, 2.75, 3.5, .9, 's9sgn') for k in range(n) if k % 3 == 1 and (n > 6 or k < 4)]
    e, s = E(b, Z0, Z1, X1), S(b, X0, X1, Z1); front(e, 6); front(s, 8); n, w = N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0)
    n.face(0, n.L, -1., T, 0, 's9raw'); w.face(0, w.L, -1.6, T, 0, 's9raw'); n.face(.9, 11.6, 9.6, 12.9, .02, 's9sgn')
    if far: n.face(1.6, 10.8, 10.3, 12.3, .03, 's9jt'); return
    n.text('Hotel Plandome', 6.2, 11.45, 1.1, .05, .06, 's9plg', 'Times New Roman', 'bold', simp=.04); n.text('EUROPEAN', 6.2, 10.1, .8, .05, .06, 's9plg', 'Arial', 'bold', simp=.04)
    e.text('Santo', 1.7, 2.85, .62, .06, .1, 's9let', 'Segoe Script', 'bold', simp=.05); s.text('Santo', s.L - 1.8, 2.85, .62, .06, .1, 's9let', 'Segoe Script', 'bold', simp=.05); e.text('B A R B E R S H O P', e.L - 2.2, 2.95, .3, .06, .1, 's9let', 'Arial', 'bold', simp=.05)
    c = s.L * 4.5 / 8; [s.box(c + d - .28, c + d + .28, -1.4, .35, .2, 1.3, C) for d in (-1.6, 1.6)]; [s.box(c + d - .2, c + d + .2, .35, .85, .35, 1.2, C) for d in (-1.6, 1.6)]; [b.lathe(*s.p(c + d, 0, 1.1)[::2], [(.24, .75), (.28, 1.0), (.16, 1.25), (0, 1.3)], C, 6) for d in (-1.6, 1.6)]     # the two lions
    [s.box(c - 1.3, c + 1.3, -1.4, -1.4 + .3 * i, 0, 1.2 - .35 * i, 's9grw', bottom=False) for i in (1, 2, 3)]
    b.bar((-1562., R, 366.), (-1562., R + 4.6, 366.), .05, 's9rail'); [b.box(-1562. + dx, R + 3.5, 366. + dz, .25, 1.1, .12, 's9wh') for dx, dz in ((.35, 0), (-.35, 0), (0, .35))]
    b.box(-1579., R, 361., 2.4, 1.2, 1.8, 's5grey')
def jackalope(b):
    far = b.lod; X0, X1, Z0, Z1 = -1585., -1557.85, 348.1, 356.1; b.top(rect(X0, Z0, X1, Z1), 5.4, 'roofwhite'); e = E(b, Z0, Z1, X1); L = e.L; e.face(0, L, 3.0, 6.15, 0, 's9jt'); e.face(0, L, -.8, 3.0, 0, 's9sgn'); e.box(0, L, 6.0, 6.2, -.25, .06, 's9grw', always=True); Wd(b, Z0, Z1, X0).face(0, L, -.8, 5.4, 0, 's9nh')
    e.face(.25, L - .25, 3.35, 5.0, .04, 's9jk'); one(e, .6, 3.6, .3, 2.7, .02, 's9sgn', 3, 1, SG); one(e, 4.1, 5.2, -.6, 2.4, .02, 's9sgn', 1, 2, SG); one(e, 5.6, 7.6, .3, 2.7, .02, 's9sgn', 2, 1, SG)
    if far: return
    e.box(.1, L - .1, 3.0, 3.25, 0, .35, 's9sgn'); e.text('THE JACKALOPE', L / 2 - .6, 3.85, .6, .05, .1, 's9wt', 'Rockwell', 'bold', simp=.03)
    u, v = L - .85, 3.55; e.poly([(u - .25, v), (u + .2, v), (u + .28, v + .4), (u + .1, v + .62), (u - .12, v + .62), (u - .3, v + .35)], .05, 's9wt')           # head with two antlers
    for g in (-1, 1): [e.band([(u + g * a, v + c) for a, c in I], [(u + g * a, v + c) for a, c in O], .05, 's9wt') for I, O in (([(.05, .6), (.22, .85), (.2, 1.2)], [(.12, .58), (.31, .84), (.26, 1.22)]), ([(.22, .82), (.42, 1.02)], [(.24, .75), (.48, .98)]))]
def newhouse(b):
    far = b.lod; X1 = -1557.8; arc = [(-1561.3 + 3.5 * math.cos(a), 322.6 - 3.5 * math.sin(a)) for a in [math.pi / 2 * k / (2 if far else 5) for k in range(3 if far else 6)]]; P = [(-1648.4, 345.6), (-1648.4, 319.1)] + arc[::-1] + [(X1, 348.1), (-1585., 348.1), (-1585., 342.1), (-1591., 342.1), (-1591., 345.6)]
    b.top(P, 6.45, 'roofwhite')
    if not far: b.parapet(P, 6.45, .35, .25, 's9nh')
    for q in b.walls(P): q.face(0, q.L, -1., 6.8, 0, 's9nh')
    e = E(b, 322.6, 348.1, X1); n = N(b, -1648.4, -1561.3, 319.1); e.box(8.6, e.L, 3.1, 3.5, 0, 1.6, 's9dk', always=True); n.box(0, 60., 3.1, 3.5, 0, 1.4, 's9dk', always=True); grid(e, 9., e.L - .4, -.2, 3.0, 's9nh', 5, 1, 2.8, 2.7, SG, 2, 1, .1, .02); grid(n, .6, 60., 0., 3.0, 's9nh', 12, 1, 3.6, 2.4, SG, 2, 1, .1, .02)
    e.face(.1, 8.4, -.7, 6.6, .04, 's9nhw'); one(e, .5, 4.1, .1, 3.3, .06, 's9nhw', 2, 1, SG); one(e, 4.5, 8.0, -.5, 3.3, .06, 's9nhw', 2, 1, SG); one(e, .5, 8.0, 3.8, 5.8, .06, 's9nhw', 5, 1, SG)
    units(b, [(-1630., 334., 2.5, 2.5, 1.4), (-1621., 322.5, 5.4, 1.8, 1.8), (-1621., 327., 5.4, 1.8, 1.8), (-1621., 332., 5.4, 1.8, 1.8), (-1621., 336., 5.4, 1.8, 1.8), (-1600., 334., 2., 2., 1.2), (-1570., 328., 1.6, 1.6, 1.4)], 6.45, 's5grey')
def plandome_row(b): plandome(b); jackalope(b); newhouse(b)

# ================================================================ 273 to 299 South: the white side wall with its worn painting, Arempa's and the fronts beside it
pl('s9iw', '#d8d8d2', .56); pl('s9are', '#3f4146', .5); bk('s9iwb', '#6b5648', '#5d4a3e', .5, course=.3, block=.6); bk('s9deck', '#6a6a68', '#62625f', .5, course=0, block=0); pl('s9dkw', '#c4c2ba', .55)
PASTEL = []
for i, c in enumerate(('#c98a92', '#a9b6c8', '#9fb8a4', '#c7a07a', '#8f8aa6', '#b5b0a8')): mat(f's9p{i}', hx(c, .55), .85, 'plaster', 2.4, grime=.35); PASTEL.append(f's9p{i}')
def blots(q, u0, u1, y0, y1, seed, mats, n, r0=.4, r1=1.1, o=.02):
    """Soft worn patches of colour of our own, after the look of the wall painting (no copy)."""
    r = random.Random(seed)
    for i in range(n if not q.s.lod else max(2, n // 7)):
        R = r.uniform(r0, r1) * (1 if not q.s.lod else 1.7); a, c = R * r.uniform(1., 1.7), R * r.uniform(.7, 1.1); a = min(a, (u1 - u0) / 2.1); c = min(c, (y1 - y0) / 2.1); u, v = r.uniform(u0 + a, u1 - a), r.uniform(y0 + c, y1 - c); k = r.randint(5, 7); t = r.random() * 6
        q.poly([(u + a * r.uniform(.72, 1.) * math.cos(t + 2 * math.pi * j / k), v + c * r.uniform(.72, 1.) * math.sin(t + 2 * math.pi * j / k)) for j in range(k)], o + .008 * (i % 6), mats[i % len(mats)])
def international(b):
    far = b.lod; X0, X1, Z0, Z1 = -1593., -1557.8, 273.6, 299.1; ZM = 286.; P = rect(X0, Z0, X1, Z1); T = 7.1; D = 's9are'
    b.top(rect(X0, ZM, X1, Z1), 6.4, 'roofwhite'); b.top(rect(X0, Z0, X1, ZM), 7.0, 'roofwhite'); S(b, X0, X1, ZM).face(0, 35.2, 6.4, 7.2, 0, D)
    e, s, n, w = E(b, Z0, Z1, X1), S(b, X0, X1, Z1), N(b, X0, X1, Z0), Wd(b, Z0, Z1, X0); L = e.L
    s.face(0, s.L - 4.2, -1.6, 6.9, 0, 's9iw'); s.face(s.L - 4.2, s.L, -1.6, 6.9, 0, D); n.face(0, n.L, -1., T, 0, 's9iw'); w.face(0, w.L, -1.6, T, 0, 's9iw')
    blots(s, 1., s.L - 5., -.6, 6.4, 7, PASTEL, 80, .45, 1.35); s.poly([(s.L - 8.2, -1.3)] + [(s.L - 6.6, -1.3)] + [(s.L - 7.4 + .8 * math.cos(math.pi * k / 6), 1.5 + .8 * math.sin(math.pi * k / 6)) for k in range(7)], .05, 's9sgn')
    e.face(0, 12.6, -1., 6.95, 0, D); e.face(12.6, 19.2, -1., T, 0, 's9iwb'); e.face(19.2, L, -1., T, 0, 's9sgn'); trims(e, [(6.85, 7.15, .08, 's9dk')])
    for u0, u1, y0, y1, k in ((.5, 3.4, .1, 3.2, 2), (3.7, 4.8, -.8, 3.2, 1), (5.1, 6.1, .1, 3.2, 1), (6.9, 9.4, .1, 3.2, 2), (9.7, 10.8, -.8, 3.2, 1), (11.0, 12.3, .1, 3.2, 1), (13.2, 15.4, .3, 3.0, 2), (15.8, 17.0, -.7, 2.8, 1), (17.4, 18.8, .3, 3.0, 1), (19.6, 22.2, .1, 2.9, 2), (22.6, 23.7, -.7, 2.9, 1), (24.0, 25.2, .1, 2.9, 1)): one(e, u0, u1, y0, y1, .02, 's9sgn', k, 1, SG)
    e.box(.2, 6.3, 3.55, 3.68, 0, .06, 's9yel'); e.box(19.3, L - .1, 3.1, 3.35, 0, 1.7, 's9sgn', always=True); e.quad([(19.7, 3.4, 1.5), (24.6, 3.4, 1.5), (24.6, 4.9, .7), (19.7, 4.9, .7)], e.N(0, .45, 1), 's9let')
    if far: return
    e.quad([(24.6, 3.35, .5), (24.6, 3.35, 1.5), (24.6, 4.9, .7), (24.6, 4.9, .5)], e.N(1, 0, 0), 's9sgn'); e.quad([(19.7, 3.35, .5), (19.7, 3.35, 1.5), (19.7, 4.9, .7), (19.7, 4.9, .5)], e.N(-1, 0, 0), 's9sgn')
    e.text("AREMPA'S", 3.95, 4.3, .62, .03, .08, 's9let', 'Arial', 'bold', simp=.04); e.disc(.95, 4.6, .42, .02, .06, 's9let', 10); e.disc(9.6, 4.6, .4, .02, .06, 's9let', 10)
    for u, y, m in ((13.35, 3.5, 's9red'), (14.6, 3.5, 's9wt'), (15.85, 3.5, 's9red'), (17.1, 3.5, 's9wt')): e.face(u, u + 1.05, y, y + 1.5, .03, m); e.face(u + .2, u + .85, y + .5, y + 1.05, .06, 's9wt' if m == 's9red' else 's9red')
    units(b, [(-1575., 278., 1.6, 1.6, 1.), (-1579., 285., 2.2, 1.5, .9), (-1571., 292., 1.6, 1.4, .8), (-1566., 281., 1.2, 1.2, .8), (-1584., 291., 1.5, 1.5, .8)], 6.9, 's5grey')

# ================================================================ On Top with the hen in the bucket, the gate beside it, the car deck behind
pl('s9ot', '#4b4c50', .5); mat('s9hen', hx('#e8c22a', .8), .55, 'none', 2.); mat('s9drs', hx('#c5283e', .65), .6, 'none', 2.); mat('s9pnk', hx('#e79fb4', .7), .6, 'none', 2.); mat('s9ywl', hx('#c9a43c', .5), .85, 'plaster', 2.4, grime=.4)
def hen(b, x, z, y):
    """The painted figure on the roof edge: a woman with a hen's head, arms on her hips, in a yellow bucket. It looks to the street (east)."""
    k = 12; b.lathe(x, z, [(.75, y), (.75, y + .25), (.62, y + .3)], 's9pnk', k); b.lathe(x, z, [(.86, y + .3), (1.12, y + 1.55)], 's9hen', k); b.lathe(x, z, [(1.12, y + 1.5), (1.2, y + 1.55), (1.2, y + 1.75), (1.0, y + 1.75), (.8, y + 1.7)], 's9wt', k)
    b.lathe(x, z, [(1.0, y + 1.7), (.92, y + 2.1), (.44, y + 2.95), (.62, y + 3.4), (.56, y + 3.8), (.2, y + 3.95)], 's9drs', k); b.lathe(x, z, [(.2, y + 3.9), (.42, y + 4.12), (.5, y + 4.45), (.4, y + 4.82), (0, y + 4.98)], 's9hen', k)
    b.lathe(x, z, [(.42, y + 4.8), (.44, y + 4.86), (.2, y + 4.92), (.18, y + 5.15), (0, y + 5.18)], 's9pnk', 8)
    if b.lod: return
    b.lathe(x + .62, z, [(.12, y + 4.3), (.16, y + 4.42), (.05, y + 4.52)], 's9red', 6); b.bar((x + .4, y + 4.45, z), (x + .85, y + 4.35, z), .07, 's9red')
    for g in (-1, 1): b.bar((x, y + 3.65, z + g * .5), (x + .1, y + 3.05, z + g * 1.12), .11, 's9drs'); b.bar((x + .1, y + 3.08, z + g * 1.12), (x + .15, y + 2.8, z + g * .5), .09, 's9hen'); q = b.radial(x, z, 1., g * .35, .5); [q.disc(.5 + u, v, .055, 0, o, 's9wt', 5) for u, v, o in ((-.12, y + 3.35, .64), (.1, y + 3.6, .62), (.0, y + 3.05, .53), (-.2, y + 2.6, .68), (.12, y + 2.35, .84), (-.1, y + 2.05, .97))]; q.disc(.5 + g * .02, y + 4.55, .06, 0, .5, 's9sgn', 6)
def on_top(b):
    far = b.lod; X0, X1, Z0, Z1 = -1593., -1557.75, 248.35, 263.2; D = 's9ot'; b.top(rect(-1583.7, Z0, X1, Z1), 6.1, 'roof'); b.top(rect(X0, Z0, -1583.7, 257.7), 6.1, 'roofwhite'); b.top(rect(X0, 257.7, -1583.7, Z1), 3.9, 'roofwhite')
    e = E(b, Z0, Z1, X1); L = e.L; e.face(0, L, -.6, 6.8, 0, D); S(b, -1583.7, X1, Z1).face(0, 25.95, -1.5, 6.8, 0, 's9iw'); S(b, X0, -1583.7, Z1).face(0, 9.3, -1.5, 3.9, 0, 's9iw'); S(b, X0, -1583.7, 257.7).face(0, 9.3, 3.9, 6.4, 0, 's9iw'); Wd(b, 257.7, Z1, -1583.7).face(0, 5.5, 3.9, 6.8, 0, 's9iw'); Wd(b, Z0, Z1, X0).face(0, L, -1., 6.1, 0, 's9iw')
    trims(e, [(3.6, 3.85, .5, 's9sgn'), (6.6, 6.85, .1, 's9sgn')]); [one(e, u0, u1, y0, 3.3, .02, 's9sgn', k, 1, SG) for u0, u1, y0, k in ((.6, 3.6, .3, 2), (4., 7., .3, 2), (7.4, 9.2, -.4, 2), (9.6, 12.2, .3, 2), (12.6, 14.4, .3, 1))]
    bars(e, [(0, -7.), (0, -.1), (L, -.1), (L, -7.)], 6.8, 1.05, 's9rail', .5, .012); hen(b, -1558.95, 260., 6.8)
    # the gate: two pieces of wall with round-headed barred openings, a yellow and white painted wall far behind
    g = E(b, Z1, 273.6, X1 - .1); M = g.L
    for a in (0, M / 2):
        c = a + M / 4; H = Hole(c, -.9, 3.2, 5.0, 1); ring = H.ring(4 if far else 10); g.poly([(a, -.9), (a + M / 2, -.9), (a + M / 2, 5.7), (a, 5.7)], 0, 's9dk', [ring])
        if far: continue
        g.edge(ring, -.35, 0, 's9dk', True); [g.box(c - 1.5 + .375 * i - .02, c - 1.5 + .375 * i + .02, -.9, 2.5 + math.sqrt(max(0, 2.56 - (.375 * i - 1.5) ** 2)), -.2, -.16, 's7blk', bottom=False, sides=False) for i in range(9)]
    g.box(0, M, 5.6, 5.85, -.4, .1, 's9sgn', always=True); h = E(b, Z1, 273.6, -1583.); h.face(0, M, -1.2, 3.4, 0, 's9ywl'); h.face(0, M, 1.0, 2.0, .02, 's9iw')
    # car deck
    P = [(-1635.4, 246.6), (-1623.1, 246.6), (-1623.1, 238.6), (-1593., 238.6), (-1593., 253.7), (-1598., 253.7), (-1598., 298.7), (-1635.4, 298.7)]; b.top(rect(-1615.3, 238.6, -1598., 298.7), 18.8, 's5grey'); b.top(rect(-1598., 238.6, -1593., 253.7), 17.6, 's5grey'); b.top(rect(-1635.4, 246.6, -1615.3, 298.7), 19.6, 's5grey'); b.top(rect(-1623.1, 238.6, -1615.3, 246.6), 17.6, 's5grey')
    for q in b.walls(P):
        if q.n[1] < -.5 and q.L > 20.: continue          # against The 324
        f = 6; h = 20.4 / f; n = max(1, round(q.L / 7.5)); c = q.L / n; q.face(0, q.L, -2., -.6, 0, 's9dkw'); q.face(0, q.L, -.6, -.6 + 20.4, 0, 's9dkw', Pat(c, h, .28, c - .28, 1.15, h - .32, .5, 0, 1, 1, frame=(.05, .05, .05), glass=(.045, .047, .05), mirror=.0, lit=.55, cool=.4, blinds=0.), n, f)
    q = E(b, 238.6, 298.7, -1615.3); q.face(0, 60.1, 18.4, 20.4, 0, 's9dkw'); units(b, [(-1625., 249.5, 10., 5., 4.), (-1629.6, 295.5, 3., 5., 3.6)], 19.6, 's9mid')

# ================================================================ The 324, corner of 300 South: red-brown brick, long window bands, cut corner
bk('s9hf', '#96543f', '#8a4a38', .5, js=.06, var=.2); bk('s9hfd', '#5a3a32', '#52342c', .5)
RB = dict(frame=(.05, .055, .055), glass=(.24, .33, .31), mirror=.34, lit=.45, cool=.8, blinds=.35)
def the324(b):
    far = b.lod; P = [(-1565.3, 172.4), (-1557.7, 179.6), (-1557.7, 248.3), (-1593., 248.3), (-1593., 238.6), (-1622.1, 238.6), (-1622.1, 172.4)]; H, T = 23.0, 24.0; B = 's9hf'; b.top(P, H, 'roofwhite'); b.parapet(P, H, T - H, .4, B); F = [5.2 + 3.72 * k for k in range(5)]
    for i, q in enumerate(b.walls(P)):
        L = q.L; back = q.n[0] < -.5 or q.n[1] > .5; q.face(0, L, 4.2, T, 0, B)
        if back and L < 12.: q.face(0, L, -3., 4.2, 0, B); continue
        if back: q.face(0, L, -3., 4.2, 0, B); n = max(1, round(L / 7.2)); c = L / n; [grid(q, 0, L, y + .6, y + 2.6, B, n, 1, 4.4, 1.5, RB, 3, 1, .1, .02) for y in F]; continue
        q.face(0, L, -3., 4.2, 0, 's9hfd'); n = max(1, round(L / 5.6)); c = L / n; grid(q, 0, L, -1.6, 3.9, 's9hfd', n, 1, c - 1.3, 4.5, SG, 3, 2, .3, .02, s=.6); trims(q, [(3.9, 4.5, .12, B)])
        if q.n[0] > .9:              # State Street: a field of single bays at the north end, two long bands after the upright joints
            u = L - 11.2; [grid(q, u + .4, L - .3, y + .4, y + 2.7, B, 2, 1, 4.4, 1.9, RB, 3, 1, .22, .02) for y in F]; [grid(q, a, a + (u - .6) / 2 - .6, y + .4, y + 2.7, B, 1, 1, (u - .6) / 2 - 1.2, 1.9, RB, 10, 1, .22, .02) for a in (.5, .5 + (u - .6) / 2) for y in F]
            if not far: [q.box(a - .1, a + .1, 4.5, 23.4, 0, .02, 's9hfd', bottom=False) for a in (.3 + (u - .6) / 2, u, L - 5.75)]
            q.face(1.2, 3.4, T - 1.55, T - .75, .03, 's8grn')
        elif q.n[1] < -.9:
            [grid(q, .4, L - .4, y + .4, y + 2.7, B, round(L / 7.), 1, 5.8, 1.9, RB, 4, 1, .22, .02) for y in F]
            if not far: q.text('HF Sinclair', 5.4, T - 1.7, 1.25, .02, .12, 's9let', 'Arial', 'bold', simp=.03)
            else: q.face(1.8, 9., T - 1.6, T - .6, .05, 's9let')
        else: [grid(q, .3, L - .3, y + .4, y + 2.7, B, 1, 1, L - 1.8, 1.9, RB, 5, 1, .22, .02) for y in F]
        if not far: [q.box(max(0, c * k - .65), min(L, c * k + .65), -3., 3.9, 0, .35, B, bottom=False) for k in range(n + 1)]
    b.box(-1572., H, 232., 18., 4.5, 10., B, 'roofwhite'); units(b, [(-1609., 233.5, 13., 6., 5.8), (-1600., 200., 4., 3., 2.), (-1588., 190., 3., 3., 1.6)], H, 's5grey')

# ================================================================ 268 South, corner of 300 South: the old stone front, celticbank
bk('s9cb', '#a08c76', '#8f7c68', .5, course=.42, block=.95, joint=.03, js=.35, var=.35); mat('s9cbs', hx('#a8947e', .5), .85, 'plaster', 2., grime=.4); mat('s9cbn', hx('#d2cabb', .55), .8, 'plaster', 2., course=.9, block=1.8, joint=.012, js=.2, grime=.2); pl('s9cgy', '#8d9698', .5); mat('s9cbm', hx('#4a8fc0', .6), .5, 'none', 2.); kit.GLOW.add('s9cbm')
CW = dict(frame=(.36, .38, .38), glass=(.22, .30, .33), mirror=.34, lit=.4, cool=.7, blinds=.25)
def state268(b):
    far = b.lod; X0, X1, Z0, Z1 = -1596.4, -1559.1, 68.5, 132.2; T, C = 's9cb', 's9cbs'; ZG = 95.; H = 15.2
    P = [(X0, Z0), (X1, Z0), (X1, 129.8), (-1561.4, Z1), (X0, Z1)]; b.top([(-1561., Z0), (X1, Z0), (X1, 129.8), (-1561.4, Z1), (-1583., Z1), (-1583., 77.), (-1573., 77.), (-1573., 89.5), (-1561., 89.5)], H - .3, 'roof'); K = [(X0, Z0), (-1561., Z0), (-1561., 89.5), (-1573., 89.5), (-1573., 77.), (-1583., 77.), (-1583., Z1 - 2.), (X0, Z1 - 2.)]; b.top(K, 22.1, 'roofwhite')
    for q in b.walls(K):          # the set back glass floors
        L = q.L; q.face(0, L, H - .4, 22.4, 0, 's9cbn'); n = max(1, round(L / 1.6))
        if L > 3. and q.n[0] + q.n[1] > .5: grid(q, .2, L - .2, H - .1, 21.6, 's9cbn', n, 2, L / n - .12, 2.9, CW, 1, 2, .1, .02)
    b.box(-1576.6, H - .3, 98.5, 7.2, 4.5, 9., 's5grey'); flat(S(b, X0, -1583., Z1), 0, 13.4, H - .3, -2., 0, 's5grey')
    def old(q, u0, u1, groups):
        """Groups of three narrow bays between flat piers."""
        q.face(u0, u1, -1.2, H, 0, T); n = groups; c = (u1 - u0) / n
        if far: grid(q, u0, u1, 10.1, 13.2, T, n * 3, 1, 1.5, 2.6, ST, 1, 1, .3, .02, 1); grid(q, u0, u1, 6., 9.2, T, n * 3, 1, 1.5, 2.3, ST, 1, 1, .3, .02)
        for g in range(n):
            a = u0 + c * g; w = (c - 1.3) / 3; q.face(a + .65, a + c - .65, .1, 4.5, .02, T, Pat(c - 1.3, 4.4, .05, c - 1.35, .2, 4.35, .3, 0, 3, 2, **SG), 1, 1)
            if far: continue
            grid(q, a + .65, a + c - .65, 5.7, 9.1, T, 3, 1, w - .75, 2.5, ST, 2, 2, .3, .02); grid(q, a + .65, a + c - .65, 9.7, 13.2, T, 3, 1, w - .7, 2.9, ST, 1, 2, .3, .02, 1, .2)
            for k in range(3): u = a + .65 + w * (k + .5); q.box(u - w / 2 + .25, u + w / 2 - .25, 5.95, 6.12, 0, .16, C, bottom=False); q.box(u - w / 2 + .2, u + w / 2 - .2, 8.72, 9.05, 0, .12, C, bottom=False); h = Hole(u, 9.9, w - .7, 2.9, 1); r, o = h.ring(8), h.ring(8, .22); q.band(r[2:] + r[:1], o[2:] + o[:1], .08, C)
            [q.box(max(0, u - .6), min(q.L, u + .6), -1.2, 13.4, 0, .22, T, bottom=False) for u in ((a, a + c) if g == n - 1 else (a,))]; [q.box(a + .65 + w * k - .13, a + .65 + w * k + .13, 5.4, 12.2, 0, .14, C, bottom=False) for k in (1, 2)]
        for y0, y1, o in ((4.7, 5.35, .4), (9.35, 9.6, .28), (13.5, 13.8, .3), (14.35, 14.75, 1.0)): q.box(u0, u1, y0, y1, 0, o, C, always=o > .35)
        if not far: m = round((u1 - u0) / 1.5); [q.prism(u0 + (k + .5) * (u1 - u0) / m, .3, [(0, 13.8), (.3, 13.85), (.85, 14.3), (.85, 14.35), (0, 14.35)], C) for k in range(m)]
    e, s, c = E(b, Z0, 129.8, X1), S(b, X0, -1561.4, Z1), wallpq(b, (-1561.4, Z1), (X1, 129.8), (-1570., 120.)); U = 129.8 - ZG; old(e, 0, U, 3); old(s, 3.2, s.L, 3)
    L = c.L; c.face(0, L, -2.6, H, 0, T); one(c, .25, L - .25, .0, 4.3, .04, T, 2, 2, SG, .3); one(c, .6, L - .6, 6., 8.6, .04, T, 2, 2, ST, .3); c.face(.35, L - .35, 9.8, 13., .04, T, Pat(L - .7, 3.2, .1, L - .8, .1, 3.1, .3, 1, 3, 1, **ST), 1, 1); [c.box(-.1, L + .1, y0, y1, 0, o, C, always=o > .35) for y0, y1, o in ((4.7, 5.35, .4), (13.5, 13.8, .3), (14.35, 14.75, 1.0))]
    # the northern half: pale stone over a wall of square panes, the glass joint in the south
    a, z = U, e.L; e.face(a, z, 10.2, H, 0, 's9cbn'); e.face(a, z, -2., 10.2, -.0, 's9cgy'); n = 12; grid(e, a + .3, z - .3, .9, 10., 's9cgy', n, 4, (z - a - .6) / n - .12, 2.15, CW, 1, 1, .08, .02); grid(e, a + .8, z - .8, 11., 14., 's9cbn', 6, 1, 1.7, 2.3, CW, 2, 1, .2, .02); s.face(0, 3.2, -2.6, H, 0, 's9cgy'); grid(s, .1, 3.1, -2.2, H - .3, 's9cgy', 2, 5, 1.4, 3.2, {**CW, 'glass': (.30, .44, .40)}, 1, 1, .06, .02)
    if not far: [e.box(a + .3 + (z - a - .6) / n * k - .06, a + .3 + (z - a - .6) / n * k + .06, .9, 10., .02, .2, 's9rail', bottom=False) for k in range(0, n + 1, 2)]; e.box(a, z, 10.1, 10.4, 0, .25, 's9cbn')
    N(b, X0, X1, Z0).face(0, X1 - X0, -1.6, 22.2, 0, 's9cbn'); w = Wd(b, Z0, Z1, X0); w.face(0, w.L, -2.6, 22.2, 0, 's9cbn')
    if not far:
        for q, u in ((e, 4.6), (s, s.L - 4.6)):
            q.text('celticbank', u + .5, 4.82, .62, .42, .5, 's9let', 'Arial', 'bold', simp=.04); q.poly([(u - 2.6, 4.85), (u - 1.9, 4.85), (u - 2.0, 5.2), (u - 2.35, 5.45), (u - 2.75, 5.3)], .5, 's9cbm')
        for x, zz, w, d in ((-1571.5, 127., 20., 3.), (-1561., 116., 2.2, 15.), (-1565.5, 105., 10., 2.8)): b.box(x, H - .3, zz, w, .9, d, 's9cbs', 's9cb')      # planting beds of the aerial photo; the lidar's trees are not on it

# ================================================================ Marriott City Center, 220 South
pl('s9mt', '#c9ab8d', .5); mat('s9mb', hx('#9a948c', .5), .8, 'plaster', 2., course=.9, block=1.8, joint=.012, js=.2, grime=.3); pl('s9mtl', '#d6c4a6', .5)
MG = dict(frame=(.24, .27, .27), glass=(.20, .36, .36), mirror=.34, lit=.32, cool=.1, blinds=.45); MW = dict(frame=(.30, .31, .31), glass=(.16, .24, .26), mirror=.3, lit=.6, cool=.2, blinds=.1)
def marriott(b):
    far = b.lod; M, B = 's9mt', 's9mb'; Y0 = 13.4
    T = cw([(-1580., -69.6), (-1555.6, -69.6), (-1555.6, -56.6), (-1557.2, -56.6), (-1557.2, -36.7), (-1555.6, -36.7), (-1555.6, -19.6), (-1557.2, -19.6), (-1557.2, 8.6), (-1555.6, 8.6), (-1555.6, 21.4), (-1580.2, 21.4), (-1580.2, 8.1), (-1578.3, 8.1), (-1578.3, -23.9), (-1581.9, -23.9), (-1581.9, -49.), (-1578., -49.), (-1578., -56.6), (-1580., -56.6)])
    b.top(T, 40.1, 'roofwhite'); b.top([(-1589.2, -67.5), (-1580., -67.5), (-1580., -56.6), (-1578., -56.6), (-1578., -49.), (-1581.9, -49.), (-1581.9, -23.9), (-1578.3, -23.9), (-1578.3, 8.1), (-1580.2, 8.1), (-1580.2, 21.4), (-1579., 21.4), (-1579., 45.8), (-1589.3, 45.8)], Y0, 's5grey')
    for q in b.walls(T):
        L = q.L; head = q.n[0] > .5 and 12 < L < 18; end = abs(q.n[1]) > .5 and L > 20; q.face(0, L, Y0 - .1, 42.7 if head or end else 40.6, 0, M)
        if L < 6.: continue
        if head:      # on State Street: two tall strips in the middle, single windows beside them, four squares on top
            c = L / 2; grid(q, c - 3.5, c + 3.5, 14.6, 36.4, M, 2, 7, 2.1, 2.92, MG, 2, 2, .3, .02)
            for a in (c - 5.3, c + 5.3): grid(q, a - .95, a + .95, 14.6, 36.4, M, 1, 7, 1.15, 1.35, MG, 2, 1, .15, .02)
            grid(q, c - 6., c + 6., 38.4, 41.8, M, 4, 1, 1.7, 1.7, MG, 2, 2, .15, .02); q.box(0, L, 37.3, 38.1, 0, .22, B, always=True)
        elif end: grid(q, 1.5, L - 1.5, 14.6, 36.4, M, 6, 7, 1.15, 1.35, MG, 2, 1, .15, .02); q.box(0, L, 37.3, 38.1, 0, .22, B, always=True); grid(q, 1.5, L - 1.5, 38.4, 41.8, M, 6, 1, 1.7, 1.7, MG, 2, 2, .15, .02)
        else:
            n = round(L / 3.6); grid(q, 0, L, 14.2, 39.4, M, n, 8, 1.9, 3.02, MG, 2, 2, .3, .02); q.box(0, L, 39.5, 40.6, 0, .25, 's9mtl', always=True)
            if not far: [q.box(L * k / n - .3, L * k / n + .3, 14.2, 39.4, 0, .16, M, bottom=False) for k in range(1, n, 2)]
    for z0, z1, x0, zt in ((-69.6, -56.6, -1580., None), (-49., -19.6, -1581.9, -36.7), (8.6, 21.4, -1580.2, None)):       # heads: walls over the long roof, wide flat eaves on struts, low hip
        R = [(x0, z0), (-1565., z0), (-1565., zt), (-1555.6, zt), (-1555.6, z1), (x0, z1)] if zt else rect(x0, z0, -1555.6, z1)
        for q in b.walls(R):
            if q.n[0] > .5 and 12 < q.L < 18: continue
            if (q.n[1] < 0 and z0 < -60 or q.n[1] > 0 and z1 > 20) and q.L > 20: continue
            q.face(0, q.L, 40.1, 42.7, 0, M)
        slab(b, grow(R, 1.7), 42.6, 42.95, 's9mtl')
        if zt: b.box(-1573., 42.9, -34.5, 11., 2.4, 25., 'roofwhite')
        else: b.frustum(grow(R, .2), 42.9, grow(R, -4.6), 45.2, 'roofwhite', 'roofwhite')
        if not far: [b.bar(q.p(q.L * (k + .5) / 5, 41.2, .05), q.p(q.L * (k + .5) / 5, 42.6, 1.5), .06, 's9steel') for q in b.walls(R) if q.n[0] > .5 and 12 < q.L < 18 for k in range(5)]
    # grey stone base, two storeys
    f = -1557.2; DR = dict(frame=(.05, .05, .05), glass=(.05, .052, .055), mirror=.02, lit=.9, cool=.05, blinds=0)
    for z0, z1, x, k in ((-69.6, -56.6, -1555.6, 2), (-56.6, -36.7, f, 3), (-36.7, -19.6, -1555.6, 2), (-19.6, 8.6, f, 4), (8.6, 21.4, -1555.6, 2), (21.4, 30.4, f, 1)):
        q = E(b, z0, z1, x); L = q.L; q.face(0, L, -3., 13.5, 0, B); q.box(0, L, 12.6, 13.5, 0, .25, B, always=True); q.box(0, L, 6.6, 7.1, 0, .14, B); grid(q, 0, L, 7.8, 11.8, B, k, 1, 5., 3.7, MW, 4, 3, .3, .03); door = -45. < z0 < 5.
        grid(q, 0, L, -1.6, 5.8, B, k, 1, 5.6 if door else 5., 7.2 if door else 4.8, DR if door else MW, 1 if door else 4, 1 if door else 6, .4, .03)
        if x > f: [cheek(q, u, -3., 13.5, -1.6, 0, d, B) for u, d in ((0, -1), (L, 1))]
    b.top(rect(-1579., 21.4, f, 30.4), Y0, 's5grey'); e = E(b, -40., -17., -1555.6); u0, u1 = 0., 23.; e.box(u0, u1, 5.9, 6.25, -.5, 4.6, 's9steel', always=True); e.box(u0 + .2, u1 - .2, 6.25, 6.45, 4.3, 4.5, 's9rail')
    if not far:
        [b.bar(e.p(u, 10.6, .0), e.p(u, 6.4, 4.4), .045, 's9rail') for u in [u0 + 1. + (u1 - u0 - 2.) * k / 4 for k in range(5)]]
        for k, m in enumerate(('s9red', 's9wt', 's8blu', 's9wt')):
            u = u0 + 3.6 + 4.6 * k; b.bar(e.p(u, 6.4, 3.9), e.p(u, 10.4, 5.4), .04, 's9rail')
            for d, g in ((0, 1), (-.01, -1)): e.quad([(u, 9.0, 4.9 + d), (u + .9, 8.3, 5.0 + d), (u + .9, 9.4, 5.2 + d), (u, 10.2, 5.3 + d)], e.N(0, -.3 * g, g), m)
        e.text('Marriott', 19.5, 6.5, .9, 4.55, 4.62, 's8letr', 'Arial', 'bold', simp=.05)
    # corner pavilion with the hipped roof, west strip, south side
    P = rect(-1579., 30.4, -1555.9, 45.); b.top(P, 14.6, 's5grey'); b.frustum(grow(P, -1.4), 15.1, grow(P, -5.2), 18.4, 'roofwhite', 'roofwhite')
    for q in b.walls(P):
        L = q.L; q.face(0, L, -3.8, 15.1, 0, B)
        if q.n[0] > .5 or q.n[1] > .5: n = round(L / 7.4); grid(q, 0, L, 7.2, 12.6, B, n, 1, 5.2, 4.2, MW, 4, 4, .3, .02); grid(q, 0, L, -2., 5.8, B, n, 1, 5.2, 5.2, MW, 4, 7, .3, .02); q.box(0, L, 6.3, 6.8, 0, .14, B); q.box(-.3, L + .3, 14.4, 15.1, 0, .35, B, always=True)
        if q.n[0] > .5: q.box(.8, L - .8, 5.7, 5.95, 0, 1.9, 's9steel', always=True)
    b.parapet(P, 14.6, .5, .4, B); s = S(b, -1589.3, -1579., 45.8); s.face(0, s.L, -4.5, Y0 + .4, 0, B); one(s, 1.4, 9., -4.2, .6, .03, B, 1, 1, NO, .5); E(b, 45., 45.8, -1579.).face(0, .8, -4., Y0 + .4, 0, B)
    if not far: s.face(2.9, 4.4, 1.6, 3.1, .06, 's8blu'); s.text('P', 3.65, 1.85, 1., .07, .1, 's9let', 'Arial', 'bold', simp=.05)
    w = Wd(b, -67.5, 45.8, -1589.3); w.face(0, w.L, -2., Y0 + .4, 0, B); grid(w, 2., w.L - 2., 7.2, 12.2, B, 15, 1, 4.6, 2.6, MW, 4, 2, .2, .02); N(b, -1589.3, -1580., -67.5).face(0, 9.3, -1., Y0 + .4, 0, B); q = N(b, -1580., f, -69.6); q.face(0, q.L, -1., Y0, 0, B); grid(q, 1., 21.8, 7.2, 12.2, B, 4, 1, 3.4, 2.8, MW, 3, 2, .2, .02)
    units(b, [(-1584.5, -57., 4., 6., 1.6), (-1584., 9., 3., 6., 1.8)], Y0, 's5grey')

# ================================================================ Astra Tower, 200 South: white frames and blue glass on a white eight storey foot
pl('s9aw', '#dfdfdb', .6); pl('s9ag', '#77736e', .5); pl('s9agd', '#4c4642', .5); mat('s9tim', hx('#b8743c', .55), .7, 'wood', 1.6); mat('s9agl', hx('#4d86b8', .45), .1, 'none', 2.)
for i, c in enumerate(('#1f2c4e', '#31456f', '#6f86ad', '#aebfd6', '#e6e2d2')): mat(f's9m{i}', hx(c, .55), .8, 'plaster', 2.4, grime=.2)
AG = dict(frame=(.10, .13, .17), glass=(.11, .24, .42), mirror=.5, lit=.3, cool=.6, blinds=.3); AW = dict(frame=(.09, .10, .11), glass=(.10, .16, .22), mirror=.34, lit=.35, cool=.3, blinds=.35)
def astra(b):
    far = b.lod; W, G = 's9aw', 's9ag'; XW, XM, XE, ZN, ZM, ZS = -1608.3, -1578.5, -1558.5, -164., -131.4, -109.; ft = 3.27; P0, P1 = 28., 29.8; CR, TP = 123.3, 133.2; m = XM - XW
    # ground floor behind round white columns
    b.top(rect(XW, ZN, XM, ZM), 22.8, 's5grey'); b.top(rect(XW, ZM, XM, ZS), P0, 's5grey'); g = 2.6; e, s = E(b, ZN + 12., ZS - g, XE - g), S(b, XW + 8., XE - g, ZS - g)
    for q in (e, s): q.face(0, q.L, -2.6, 4.7, 0, 's9agd'); grid(q, .3, q.L - .3, -1.9, 4.5, 's9agd', round(q.L / 3.4), 1, 3., 5.6, SG, 2, 1, .1, .02, s=.1)
    b.top([(XE - g, ZN + 12.), (XE, ZN + 12.), (XE, ZS), (XW + 8., ZS), (XW + 8., ZS - g), (XE - g, ZS - g)], 4.6, W, down=True)
    for i in range(6): post(b, XE - .75, ZS - .8 - 8. * i, -2.6, 4.7, .55, W, 10)
    for i in range(1, 6): post(b, XE - .8 - 7.6 * i, ZS - .75, -2.7, 4.7, .55, W, 10)
    S(b, XW, XW + 8., ZS).face(0, 8., -2.8, 4.7, 0, W); E(b, ZN, ZN + 12., XE).face(0, 12., -2., 4.7, 0, 's9agd'); E(b, ZS - g, ZS, XW + 8.).face(0, g, -2.8, 4.7, 0, W); S(b, XE - g, XE, ZN + 12.).face(0, g, -2., 4.7, 0, 's9agd')
    # eight storey foot
    s = S(b, XW, XE, ZS); L = s.L; grid(s, 0, m, 4.6, 26.6, W, 8, 6, 1.75, 1.9, AW, 2, 1, .5); grid(s, m, L, 4.6, 26.6, W, 5, 6, 2.75, 2.9, {**AW, 'glass': (.14, .24, .34)}, 2, 1, .4); s.face(0, L, 26.6, P0, 0, W)
    e = E(b, ZN, ZS, XE); M = e.L; grid(e, 0, 20., 4.6, 26.6, W, 5, 6, 2.75, 2.9, AW, 2, 1, .4); e.face(0, 20., 26.6, P0, 0, W); e.face(20., 23., 4.6, P0, 0, 's9agd'); e.face(23., M, 4.6, 12., 0, G); e.face(M - 12., M, 4.6, 12., .02, 's9agd')
    w = Wd(b, ZN, ZS, XW); K = ZM - ZN; w.face(0, K, -1.6, 22.8, 0, W); w.face(K, w.L, -2.8, P0, 0, W); grid(w, K + 1., w.L - 1., 4.6, 26.6, W, 5, 6, 1.75, 1.9, AW, 2, 1, .4, .02)
    n = N(b, XW, XE, ZN); n.face(0, 20., -1.6, 12., 0, 's9agd'); n.face(20., n.L, -1.6, 22.8, 0, 's9agd'); N(b, XW, XM, ZM).face(0, m, 22.8, P0, 0, W)
    # the painted wall in the west: night blue with clouds of our own drawing
    w.face(.6, K - .6, 4.2, 22.3, .03, 's9m0'); blots(w, .8, K - .8, 4.4, 14., 21, ['s9m1', 's9m2', 's9m3', 's9m1'], 26, 1.2, 3.4, .04); blots(w, 14., 28., 10., 21.5, 5, ['s9m3', 's9m4', 's9m2'], 12, 1., 2.4, .09); w.disc(6., 18.4, 1.9, .03, .05, 's9m4', 8 if far else 16)
    # the middle wing: a glass box over an open terrace
    b.top(rect(XW, ZM, XM, ZS), 68., 's5grey'); q = S(b, XW + .5, XM, ZS); q.face(0, q.L, P0, P1 + 1.4, -2.4, 's9agd'); q.box(0, q.L, P1 + 1.2, P1 + 1.6, -2.5, .5, 's9tim', always=True); q.face(0, q.L, P1 + 1.6, 69.2, .5, 's9agl', Pat(1.55, ft, .05, 1.5, .5, ft - .05, .05, 0, 1, 1, **AG), 19, 11); cheek(q, 0, P1 + 1.6, 69.2, -.1, .5, -1, W); q.face(-.5, 0, P0, 69.2, 0, W)
    q = Wd(b, ZM, ZS, XW); q.face(0, q.L, P0, 69.2, 0, W); N(b, XW, XM, ZM).face(0, m, P0, 69.2, 0, W, Pat(3.3, 3.4, .55, 2.75, .35, 3.05, .2, 0, 2, 1, **AW), 9, 12)
    for k in range(6): d = abs(k - 2); grid(q, 1.3 + 3.35 * k, 4.6 + 3.35 * k, 31.4 + 3.27 * d, 67.4, W, 1, 11 - d, 1.9, 2.3, AW, 2, 1, .2, .02)       # stepped windows
    # the tower
    b.top(rect(XM, ZN, XE, ZS), CR, 's5grey'); fl = round((CR - P0) / ft); s, e, n, w = S(b, XM, XE, ZS), E(b, ZN, ZS, XE), N(b, XM, XE, ZN), Wd(b, ZN, ZS, XM); s.face(0, 20., P0, P1, -2., 's9agd'); s.face(0, 20., 71.6, 74.2, -2., 's9agd')
    for y0, y1, o in ((P1, 71.6, 1.1), (74.2, CR, .6)):
        s.box(0, 20., y0 - .1, y0 + .3, -2.1, o, 's9tim', always=True); s.face(0, 20., y0 + .3, y1, o, 's9agl', Pat(1.54, ft, .05, 1.49, .5, ft - .05, .05, 0, 1, 1, **AG), 13, round((y1 - y0 - .3) / ft)); [cheek(s, u, y0 + .3, y1, 0, o, d, 's9agl') for u, d in ((0, -1), (20., 1))]; flat(s, 0, 20., y1, -2.1, o, W)
    c = M * 9 / 17; y = P0 + ft * 11; grid(e, 0, c, P0, CR, W, 9, fl, 2.35, 2.95, AW, 2, 1, .2); grid(e, c, M, P0, y, G, 8, 11, 2.2, 2.9, AW, 2, 1, .2); grid(e, c, M, y, CR, W, 8, fl - 11, 2.35, 2.95, AW, 2, 1, .2); grid(e, 23., M, 12., P0, G, 10, 5, 2.2, 2.8, AW, 2, 1, .2)
    grid(n, 0, 20., 12., CR, W, 6, fl + 5, 2.35, 2.9, AW, 2, 1, .2); w.face(0, M, 22.8, CR, 0, W); grid(w, 5., 8.4, 26., CR, W, 1, fl + 1, 2.2, 2.7, AW, 2, 1, .2, .02); grid(w, 20., 30., 26., CR, W, 3, fl + 1, 2.2, 2.7, AW, 2, 1, .2, .02); grid(w, 34., 53., 69.4, CR, W, 6, 16, 2.2, 2.7, AW, 2, 1, .2, .02)
    for q in (s, e, n, w):          # the open crown
        k = max(3, round(q.L / 6.6)); o = .6 if q is s else 0; q.box(0, q.L, TP - 2., TP, o - .9, o, W, always=True)
        for i in range(k + 1): u = min(max(q.L * i / k, .45), q.L - .45); q.box(u - .45, u + .45, CR, TP - 2., o - .9, o, W, bottom=False, always=True)
    b.box(-1568.5, CR, -137., 9., 6., 30., 's9agd', 's5grey')

# ================================================================ 150 to 158 South: Impact Hub, Jeanie's Smoke Shop, the pawn shop
bk('s9js', '#8a5a3c', '#6f4a34', .5, var=.45); bk('s9pw', '#b8a68c', '#a5937a', .5); mat('s9ih', hx('#b3aca0', .52), .8, 'plaster', 2., grime=.35); pl('s9ihb', '#25262a', .5); mat('s9ihr', hx('#c81f38', .6), .6, 'none', 2.)
def state150(b):
    far = b.lod; XF = -1558.65; U = 's9ih'
    row(b, 1, XF, [(-197.3, -179.4, [(0, 14., 18.9), (14., 32., 18.2), (32., 50., 17.4), (50., 52.4, 6.)], 's9ihb'), (-179.4, -170.9, [(0, 22., 7.6), (22., 38.5, 4.6)], 's9js'), (-170.9, -164., [(0, 9., 4.7), (9., 34., 5.2), (34., 44., 9.8)], 's9pw')])
    # Impact Hub: pale stone frame of three bays, five storeys
    e = E(b, -197.3, -179.4, XF); L = e.L; p = L / 3; e.face(0, L, -.9, 19.3, 0, 's9ihb'); e.face(.25, L - .25, 4.4, 17.3, .05, U); e.face(0, L, -.9, 4.4, .05, 's9wh')
    for y in (4.9, 8.2, 11.4): grid(e, .5, L - .5, y, y + 2.7, U, 3, 1, 4.8, 2.35, OF, 3, 2, .3, .07)
    for k in (0, 2): grid(e, .6 + p * k, p * (k + 1) - .6, 14.7, 16.9, U, 3, 1, 1.05, 1.75, OF, 1, 2, .25, .07, 1)
    e.face(p + .7, 2 * p - .7, 14.6, 16.9, .07, U, Pat(p - 1.4, 2.3, .1, p - 1.5, .05, 2.25, .25, 1, 3, 1, **OF), 1, 1)
    grid(e, .3, L - .3, -.7, 3.6, 's9wh', 3, 1, 5., 3.7, SG, 4, 2, .3, .07); trims(e, [(4.0, 4.5, .3, 's9wh'), (14.1, 14.4, .25, U), (17.2, 17.5, .3, U)])
    if not far:
        [e.box(max(0, p * k - .5), min(L, p * k + .5), 4.5, 17.2, 0, .3, U, bottom=False) for k in range(4)]; [e.box(p * k + .5, p * (k + 1) - .5, y, y + .2, 0, .16, U) for k in range(3) for y in (7.65, 10.9, 14.1)]
    s = S(b, -1611., XF, -179.4); u = s.L - 4.3; s.face(u - 2.3, u + 2.3, 12.2, 16.8, .03, 's9wt'); s.face(u - 2.1, u + 2.1, 12.4, 16.6, .07, 's9ihr')
    if not far:
        s.text('IMPACT', u, 14.85, .74, .1, .11, 's9wt', 'Arial', 'bold', simp=.03); s.text('HUB', u, 13.0, 1.3, .1, .11, 's9wt', 'Arial', 'bold', simp=.03); r = random.Random(4)
        for i in range(9): a = u - 3.2 + i * .62; s.poly([(a, 10.1 + r.uniform(0, .2)), (a + .5, 10. + r.uniform(0, .2)), (a + .62, 10.7), (a + .3, 11.0 + r.uniform(0, .3)), (a - .05, 10.8)], .03, 's9grw')
    # Jeanie's
    e = E(b, -179.4, -170.9, XF); L = e.L; e.face(0, L, -.9, 7.9, 0, 's9js'); e.face(.2, L - .2, 3.0, 4.2, .1, 's9sgn'); e.box(.2, L - .2, 4.15, 4.3, 0, .2, 's9sgn'); e.box(0, L, 7.6, 7.95, -.2, .15, 's9js', always=True)
    [e.face(u - 1.3, u + 1.3, 4.7, 6.9, .02, 's9js', Pat(2.6, 2.2, .1, 2.5, .05, 2.15, .16, 2, 1, 1, frame=(.10, .06, .045), glass=(.115, .07, .05), mirror=0., lit=0., cool=0., blinds=0.), 1, 1) for u in (2.3, L - 2.3)]
    one(e, .4, 3.2, -.2, 2.8, .03, 's9sgn', 2, 1, SG); one(e, 3.5, 4.9, -.8, 2.8, .03, 's9sgn', 1, 1, {**SG, 'glass': (.45, .07, .06), 'lit': 1., 'cool': 0.}); one(e, 5.2, L - .4, -.2, 2.8, .03, 's9sgn', 2, 1, SG)
    if not far: e.text("Jeanie's Smoke Shop", L / 2, 3.35, .56, .11, .12, 's9let', 'Segoe Script', 'bold', simp=.05)
    # Pawn Brokers Exchange
    e = E(b, -170.9, -164., XF); L = e.L; e.face(0, L, -1., 5.0, 0, 's9pw'); e.box(.1, L - .1, 2.9, 4.2, 0, .55, 's8red', always=True); one(e, .5, 4.0, -.1, 2.7, .03, 's9pw', 3, 1, SG); one(e, 4.5, 5.7, -.9, 2.7, .03, 's9pw', 1, 1, SG); Q = [b.side(XF - 2.2, -168.9, XF + .3, -168.5, d) for d in 'sne']
    for g in Q[:2]: g.face(0, 2.5, 5.0, 9.0, 0, 's8red'); g.face(.3, 2.2, 5.4, 8.6, .02, 's9let')
    Q[2].face(0, .4, 4.9, 9., 0, 's8red')
    if not far: e.text('PAWN', 1.25, 3.3, .6, .56, .58, 's9let', 'Arial', 'bold', simp=.04); e.text('BROKERS EXCHANGE', 4.65, 3.38, .3, .56, .58, 's9let', 'Arial', 'bold', simp=.05); [g.text('PAWN', 1.25, 6.7, .6, .05, .06, 's8red', 'Arial', 'bold', simp=.05) for g in Q[:2]]

# ================================================================ 132 South: the old Orpheum theatre with the statue, and the brick wing beside it
bk('s9or', '#c2ab84', '#b39c78', .54, js=.08); mat('s9ors', hx('#cdbf9f', .54), .8, 'plaster', 2., grime=.35); bk('s9ob', '#7c4a3a', '#6d4133', .5); bk('s9oh', '#a89a84', '#988a74', .48)
OW = dict(frame=(.50, .50, .47), glass=(.16, .22, .27), mirror=.34, lit=.4, cool=.5, blinds=.2)
def orpheum(b):
    far = b.lod; XF, XB, XR = -1557.3, -1568.7, -1627.7; ZN, ZM, ZS = -245.3, -213.4, -199.; B, C = 's9or', 's9ors'; T = 14.9
    b.top(rect(XB, ZN + .9, XF, ZM), 14.2, 'roofwhite'); b.top(rect(-1573.7, ZM, XF, ZS + 1.3), 13.6, 'roofwhite'); b.top(rect(XR, -242.6, XB, -223.6), 15.7, 'roof'); b.quad([(XR, 15., -223.6), (-1573.7, 13., -223.6), (-1573.7, 13., -204.6), (XR, 15., -204.6)], (0, 1, 0), 'roof'); b.box((XB - 1573.7) / 2, 13., -218.5, 5., 3.4, 10., 's9oh', 'roof')
    n = N(b, XR, XB, -242.6); n.face(0, n.L, -.8, 16., 0, 's9oh'); w = Wd(b, -242.6, -204.6, XR); w.face(0, w.L, -1.6, 16., 0, 's9oh'); s = S(b, XR, -1573.7, -204.6); s.face(0, s.L, -1.6, 15.2, 0, 's9oh'); S(b, XR, XB, -223.6).face(0, XB - XR, 13., 16., 0, 's9oh'); N(b, XB, XF, ZN).face(0, XF - XB, -.6, T, 0, 's9oh'); Wd(b, ZM, ZS + 1.3, -1573.7).face(0, 15.7, 0., 14.4, 0, 's9ob'); S(b, -1573.7, XF - .9, ZS + 1.3).face(0, 15.5, -1.6, 14.4, 0, 's9ob')
    # old front: middle bay with the great arch, a wing of brick with paired windows on both sides
    e = E(b, ZN, ZM, XF); L = e.L; c = L / 2; m = 4.9; e.face(0, L, 4.3, T, 0, B); e.face(0, L, -1., 4.3, 0, 's9wh'); e.face(c - m, c + m, 4.3, 14.2, .12, C); e.face(c - 3.4, c + 3.4, 6.3, 11.7, .14, C, Pat(6.8, 5.4, .1, 6.7, .1, 5.3, .5, 1, 4, 3, **OW), 1, 1)
    for a in (0, c + m): W = c - m; grid(e, a + .5, a + W - .5, 5.3, 7.7, B, 2, 1, 3.0, 2.0, OW, 2, 2, .2, .02); grid(e, a + .5, a + W - .5, 8.6, 11.6, B, 2, 1, 3.0, 2.5, OW, 2, 2, .2, .02, 2)
    trims(e, [(4.0, 4.6, .3, C), (8.05, 8.25, .1, C), (12.2, 12.6, .22, C), (13.5, 13.85, .9, C), (T - .15, T + .05, .1, C)])
    [one(e, u0, u1, y0, 3.5, .03, 's9wh', k, 1, SG) for u0, u1, y0, k in ((.7, 5.1, .1, 4), (5.6, 10., .1, 4), (c - 4.4, c - 2.2, .1, 2), (c - 1.7, c + 1.7, -.8, 3), (c + 2.2, c + 4.4, .1, 2), (L - 10., L - 5.6, .1, 4), (L - 5.1, L - .7, .1, 4))]
    # curved pediment with the figure on its pedestal
    R = 3.9; k = 4 if far else 9; A = [(c + R * math.cos(math.pi * (.12 + .76 * i / k)), 13.6 + (R - .9) * math.sin(math.pi * (.12 + .76 * i / k))) for i in range(k + 1)]; O = [(c + (x - c) * 1.16, 13.6 + (y - 13.6) * 1.2) for x, y in A]; e.poly([(c - 4.5, 13.85), (c + 4.5, 13.85)] + A, .1, C)
    e.band(A, O, .8, C); [e.quad([(*O[i], .8), (*O[i + 1], .8), (*O[i + 1], -.5), (*O[i], -.5)], e.N(0, 1, 0), C) for i in range(k)]; [e.quad([(*A[i], .8), (*A[i + 1], .8), (*A[i + 1], .1), (*A[i], .1)], e.N(0, -1, 0), C, ao=.6) for i in range(k)]; x, _, z = e.p(c, 0, -.1); b.box(x, 16.4, z, 1.5, 1.2, 1.7, C); b.statue(x, 17.6, z, 2.7, 's9wt', True, (1, 0))
    if not far:
        h = Hole(c, 6.3, 6.8, 5.4, 1); r, o = h.ring(12), h.ring(12, .45); e.band(r[2:] + r[:1], o[2:] + o[:1], .3, C); e.boss(c, 11.9, .5, .7, .14, .5, C, 6); [e.oval(c + g * 1.5, 14.7, .55, .75, .1, .35, C) for g in (-1, 1)]; [e.box(a - .45, a + .45, 4.6, 12.2, 0, .24, C, bottom=False) for a in (.45, c - m, c + m, L - .45)]; [e.box(a - .52, a + .52, 11.5, 12.2, 0, .34, C) for a in (.52, c - m, c + m, L - .52)]
        for a in (0, c + m):
            for i in range(2): uu = a + .5 + (c - m - 1.) * (i + .5) / 2; e.box(uu - 1.7, uu + 1.7, 5.3, 5.5, 0, .16, C, bottom=False); e.box(uu - 1.7, uu + 1.7, 8.7, 8.85, 0, .16, C, bottom=False); e.box(uu - 1.65, uu + 1.65, 7.6, 7.95, 0, .1, C, bottom=False); e.prism(uu, .4, [(0, 11.1), (.2, 11.1), (.28, 11.8), (0, 11.8)], C)
        q = round(L / 1.35); [e.prism((i + .5) * L / q, .26, [(0, 12.7), (.25, 12.75), (.75, 13.4), (.75, 13.5), (0, 13.5)], C) for i in range(q)]; e.text('WORKBOX', c, 3.72, .34, .06, .1, 's9sgn', 'Arial', 'bold', simp=.05)
    # brick wing: white window strips over two storeys, a glass joint to the south
    e = E(b, ZM, ZS, XF); L = e.L; e.face(0, L, -1.2, 14.4, 0, 's9ob')
    for u in (1.9, 5.35, 8.9, 12.4): e.face(u - 1.35, u + 1.35, 4.9, 12., .05, 's9wh'); one(e, u - 1.15, u + 1.15, 5.1, 8.2, .07, 's9wh', 2, 2, OW, .12); one(e, u - 1.15, u + 1.15, 8.7, 11.8, .07, 's9wh', 2, 2, OW, .12)
    grid(e, .4, L - .4, -.9, 3.8, 's9sgn', 4, 1, 2.9, 4., SG, 2, 2, .3, .02, s=.5); trims(e, [(4.1, 4.5, .15, 's9wh'), (12.5, 12.8, .15, 's9wh'), (13.8, 14.4, .5, 's9wh')]); q = E(b, ZS, ZS + 1.3, XF - .9); q.face(0, 1.3, -1.4, 14.4, 0, 's9steel', Pat(1.3, 3.0, .08, 1.22, .06, 2.94, .05, 0, 1, 1, **CW), 1, 5); S(b, XF - .9, XF, ZS).face(0, .9, -1.4, 14.4, 0, 's9ob')
    if not far: [e.face(.6 + 1.02 * i, 1.05 + 1.02 * i, 13.05, 13.45, .03, 's9sgn') for i in range(13)]
    b.box(-1556., -.8, -247.6, 1.3, 4.4, .4, 's8teal')          # turquoise pillar by the passage in the north

# ================================================================ Federal Reserve Bank, 120 South
mat('s9fr', hx('#c2a08c', .52), .75, 'plaster', 2., course=.75, block=1.5, joint=.012, js=.15, grime=.2, alt=hx('#b8957f', .52), var=.15); mat('s9frb', hx('#6b4a44', .5), .4, 'plaster', 2., course=.75, block=1.5, joint=.01, js=.15, grime=.15); mat('s9frs', hx('#5a2f2c', .5), .6, 'none', 2.)
FW = dict(frame=(.52, .52, .50), glass=(.15, .20, .25), mirror=.3, lit=.35, cool=.75, blinds=.4)
def fedres(b):
    far = b.lod; X0, X1, Z0, Z1 = -1588.4, -1558.85, -310.4, -262.; A, D, V = 's9fr', 's9frb', 's9frs'; T = 16.1; b.top(rect(X0, Z0, X1, Z1), 15.5, 'roofwhite'); b.parapet(rect(X0, Z0, X1, Z1), 15.5, .6, .4, A)
    def strips(q, us):
        p = us[1] - us[0]; a, c = us[0] - p / 2, us[-1] + p / 2; n = len(us); q.face(a, c, 5.3, 14.2, .02, A, Pat(p, 4.45, p / 2 - .95, p / 2 + .95, 0, 4.45, .1, 0, 1, 1, frame=(.115, .05, .046), glass=(.115, .05, .046), mirror=0., lit=0., cool=0., blinds=0.), n, 2)
        for y in (5.9, 10.4): [one(q, u - .8, u + .8, y, y + 2.9, .03, V, 2, 1, FW, .1) for u in us]
        if not far: [q.box(u + g - .14, u + g + .14, 5.0, 14.4, 0, .2, A, bottom=False) for u in us for g in (-1.1, 1.1)]
    e, n, s, w = E(b, Z0, Z1, X1), N(b, X0, X1, Z0), S(b, X0, X1, Z1), Wd(b, Z0, Z1, X0)
    for q in (e, n, s, w): q.face(0, q.L, 4.4, T, 0, A); q.face(0, q.L, -2.6, 4.4, 0, D); trims(q, [(4.3, 4.65, .14, A), (15.7, 16.1, .1, A)])
    strips(e, [9.2 + 3.95 * k for k in range(10)]); strips(n, [2.6 + 3.9 * k for k in range(5)]); [one(e, u - .75, u + .75, y, y + 2.6, .03, A, 2, 1, FW, .15) for u in (1.9, 5.6) for y in (6., 10.5)]
    grid(e, 2., 17., 1.3, 3.2, D, 5, 1, 1.1, 1.5, FW, 1, 1, .15, .02); grid(e, 30., 47., 1.3, 3.2, D, 5, 1, 1.1, 1.5, FW, 1, 1, .15, .02); one(e, 19., 27.4, -1.6, 3.0, .03, D, 6, 1, SG, .3); e.box(18., 28.4, 3.05, 3.55, 0, 3.0, 's9wh', always=True); n.box(3., 9., 3.05, 3.6, 0, 2., 's9wh', always=True); one(n, 3.6, 8.4, -.6, 3.0, .03, D, 4, 1, SG, .2); one(n, 22., 27.4, -.6, 3.4, .03, D, 1, 8, NO, .3)
    b.top(rect(-1593.4, -309.2, X0, -299.3), 10.2, 's5grey'); [q.face(0, q.L, -1.6, 10.5, 0, A) for q in (Wd(b, -309.2, -299.3, -1593.4), S(b, -1593.4, X0, -299.3), N(b, -1593.4, X0, -309.2))]
    P = rect(-1576., -291., -1563., -272.); [q.face(0, q.L, 15.5, 20., 0, A) for q in b.walls(P)]; b.top(P, 19.9, 's5grey'); b.bar((-1561.5, 15.6, -296.), (-1561.5, 25.5, -296.), .07, 's9rail')
    if far: return
    n.text('FEDERAL RESERVE BANK', 6., 3.22, .26, 2.02, 2.03, 's9sgn', 'Arial', 'bold', simp=.08); n.text('120', 6., 5.0, .5, .02, .05, 's9sgn', 'Arial', 'bold', simp=.05)
    for i in range(16): z = Z0 + 1.5 + 3.05 * i; g = G(-1555.4, z) - 1312.; b.lathe(-1555.4, z, [(.3, g - .1), (.3, g + .7), (.2, g + .85), (0, g + .88)], 's9grw', 6)
    for z in (-304., -297., -276., -268.): g = G(-1557., z) - 1312.; b.box(-1557.2, g - .3, z, 1.5, .95, 4.2, 's9grw', 's7hed')

# ================================================================ 70 South, corner of 100 South: the white stone cube
mat('s9cu', hx('#ddd4c0', .56), .75, 'plaster', 2., course=1.0, block=2.0, joint=.012, js=.12, grime=.2); mat('s9cug', hx('#a89f8e', .5), .8, 'plaster', 2., course=1., block=2., joint=.012, js=.12, grime=.25)
UW = dict(frame=(.14, .13, .12), glass=(.13, .15, .16), mirror=.2, lit=.35, cool=.6, blinds=.3)
def state70(b):
    far = b.lod; A = 's9cu'; X0, X1, ZN, ZS = -1612., -1558., -407., -351.6; b.top(rect(X0, ZN, X1, -371.5), 26.9, 'roofwhite'); b.top(rect(X0, -371.5, X1, ZS), 28.1, 'roofwhite'); e, s, n, w = E(b, ZN, ZS, X1), S(b, X0, X1, ZS), N(b, X0, X1, ZN), Wd(b, ZN, ZS, X0); T = 29.8
    for q in (e, s, n, w): q.face(0, q.L, -4., T, 0, A)
    if not far: b.parapet(rect(X0, ZN, X1, ZS), 27., T - 27., .5, A)
    for q, a, c in ((e, 1.5, e.L - 1.5), (s, 1.5, s.L - 1.5)):
        k = 10; grid(q, a, c, -1.4, 27.8, A, k, 6, 1.5, 2.0, UW, 2, 1, .45, .02); d = (c - a) / k; q.box(0, q.L, 29.1, 29.8, 0, .24, A, always=True)
        if not far: [q.box(a + d * i + g - .16, a + d * i + g + .16, -1.6, 29.1, 0, .22, A, bottom=False) for i in range(k + 1) for g in (-.75, 0, .75) if .2 < a + d * i + g < q.L - .2]
    u = 1.5 + 5.24 * 5.5; e.box(u - 3.2, u + 3.2, -4., 12., 0, .4, A, always=True); one(e, u - 1.7, u + 1.7, -2.4, 3.2, .42, 's9cug', 2, 2, SG, .4); e.face(u - 1.7, u + 1.7, 3.6, 11., .42, 's9cug')       # tall carved panel with the entrance
    if not far: [e.box(u - 1.5 + .75 * i - .12, u - 1.5 + .75 * i + .12, 3.8, 10.8, .42, .56, A, bottom=False) for i in range(5)]
    for P, y in ([(-1570., -385.5), (-1559.6, -385.5), (-1559.6, -371.5), (-1563., -371.5), (-1563., -357.5), (-1590.5, -357.5), (-1590.5, -371.5), (-1570., -371.5)], 33.1), (rect(-1612., -392., -1600., -369.5), 37.4), (rect(-1609., -360., -1593., -352.4), 32.4): [q.face(0, q.L, 26.9, y, 0, 's9cug') for q in b.walls(P)]; b.top(P, y, 's5grey')
    b.box(-1604.5, 37.4, -375., 9., 2.7, 7., 's9cug', 's5grey')
    P = [(-1582., ZN), (-1582., -413.2), (-1574.4, -413.2), (-1574.4, -417.7), (X1, -417.7), (X1, ZN)]; b.top(P, 6.6, 's5grey'); [q.face(0, q.L, -2., 7., 0, A) for q in b.walls(P) if q.n[1] < .5]; q = E(b, -417.7, ZN, X1); one(q, 1.2, q.L - 1.2, -1., 4.6, .03, A, 4, 1, SG, .3)

# ================================================================ City Creek: the glass hall on State Street and the grey stone front beside it
pl('s9ck', '#8f8f8c', .5); mat('s9ckd', hx('#33383e', .5), .5, 'metal', 2.); mat('s9ckr', hx('#3a4048', .5), .7, 'metal', 2.)
mat('s9mm', hx('#dcd6ca', .56), .75, 'plaster', 2., course=1.15, block=1.7, joint=.012, js=.12, grime=.2)
KG = dict(frame=(.10, .12, .14), glass=(.14, .28, .40), mirror=.45, lit=.75, cool=.3, blinds=0.)
def creek(b):
    far = b.lod; X0, X1, ZN, ZS = -1609., -1557., -493., -477.4; y = lambda x: 10.1 + (x - X0) * 4.6 / (X1 - X0); R = [(X0 - 1., ZN - 1.), (X1 + 1.8, ZN - 1.), (X1 + 1.8, ZS + .5), (X0 - 1., ZS + .5)]
    b.quad([(x, y(x) + .3, z) for x, z in R], (0, 1, 0), 's9ckr', None, [(0, 0), (54, 0), (54, 17), (0, 17)]); b.quad([(x, y(x), z) for x, z in R], (0, -1, 0), 's9ckd', None, [(0, 0), (54, 0), (54, 17), (0, 17)])
    for (a, c), (d, f) in zip(R, R[1:] + R[:1]): l = math.hypot(d - a, f - c); m = ((f - c) / l, 0, -(d - a) / l); b.quad([(a, y(a), c), (d, y(d), f), (d, y(d) + .3, f), (a, y(a) + .3, c)], m, 's9ckd')
    e = E(b, ZN, ZS, X1); L = e.L; H = y(X1); e.face(0, L, -.8, H, 0, 's9ckd', Pat(L / 7, (H + .8) / 5, .06, L / 7 - .06, .05, (H + .8) / 5 - .05, .08, 0, 1, 1, **KG), 7, 5)
    for q, a, c, v in ((N(b, X0, X1, ZN), y(X1), y(X0), 6.9), (S(b, X0, X1, ZS), y(X0), y(X1), -1.)): q.s.quad([q.p(0, v), q.p(q.L, v), q.p(q.L, c), q.p(0, a)], q.N(), 's9ckd', Pat(2.6, 3.4, .06, 2.54, .05, 3.35, .06, 0, 1, 1, **KG), [(0, 0), (q.L, 0), (q.L, c - v), (0, a - v)])
    Wd(b, ZN, ZS, X0).face(0, L, -1., 10.1, 0, 's9ck'); e.box(1.5, L - 1.5, 3.7, 4.5, 0, 1.7, 's9ckd', always=True)
    if not far: [post(b, X1 + 1.1, z, -.8, y(X1 + 1.1), .16, 's9rail', 6) for z in (ZN + .6, -485.2, ZS - .6)]; [e.box(L * k / 7 - .07, L * k / 7 + .07, -.8, H, 0, .2, 's9ckd', bottom=False) for k in range(8)]; e.text('CITY CREEK', L / 2, 3.85, .52, 1.72, 1.78, 's9let', 'Arial', 'bold', simp=.04)
    X2 = -1558.8; Q = [(X0, ZN), (X0, -508.4), (-1596.8, -508.4), (-1596.8, -509.2), (X2, -509.2), (X2, ZN)]; b.top(Q, 7.3, 's5grey'); q = E(b, -509.2, ZN, X2); M = q.L; q.face(0, M, -.4, 7.9, 0, 's9mm'); q.box(0, M, 7.6, 7.95, -.3, .1, 's9mm', always=True)      # MR. MAC (film IsA4qHy9Gss, 272 to 277 s): pale stone panels, four dark windows, a thin dark canopy through them, black letters
    q.box(0, M, -.6, .55, 0, .06, 's9sgn', always=True)
    for u, w in ((4.6, 2.5), (8.0, 2.4), (11.3, 2.3), (14.3, 2.0)): one(q, u - w / 2, u + w / 2, .1, 4.9, .07, 's9sgn', 2, 2, SG, .2); q.box(u - w / 2 - .35, u + w / 2 + .35, 2.95, 3.1, .02, 1.1, 's9ckd', always=True)
    if not far: q.text('MR. MAC', 10.2, 5.75, .72, .05, .12, 's9sgn', 'Arial', 'bold', simp=.05); q.box(1.75, 2.0, 2.6, 3.7, 0, .16, 's9sgn')
    P = [(-1634., -508.4), (X0, -508.4), (X0, -476.), (-1624.5, -474.4), (-1627.2, -475.4), (-1629.6, -477.5), (-1631., -481.1), (-1631.2, -501.3), (-1634., -501.3)]; b.top(P, 7.2, 'roofwhite'); [q.face(0, q.L, -1.2, 7.4, 0, 's9ck') for q in b.walls(P) if q.n[0] < .5]; units(b, [(-1614., -485., 4., 16., 2.6), (-1602., -501., 10., 8., 1.6)], 7.2, 's5grey')

# ================================================================ Enbridge, 333 South, and Mountain America, 325 South
pl('s9en', '#e0bd7e', .54); bk('s9eno', '#cf8f58', '#c4844f', .52, js=.05, var=.12); pl('s9eng', '#8f979c', .5); mat('s9sun', hx('#a9b2b8', .5), .5, 'metal', 2.); pl('s9mac', '#ddb878', .54); mat('s9hod', hx('#4c5058', .5), .6, 'metal', 2.)
EW = dict(frame=(.30, .34, .36), glass=(.14, .22, .27), mirror=.32, lit=.35, cool=.6, blinds=.4); EG = dict(frame=(.28, .33, .35), glass=(.20, .34, .36), mirror=.4, lit=.35, cool=.6, blinds=.2)
def shaded(q, us, ys, W, H, m, st=EW, shade=True):
    """Pairs of windows with a metal sun shade over each pair. us: middles of the pairs."""
    for y in ys:
        wins(q, us, y, W, H, m, st, 2, 1)
        if shade and not q.s.lod: [q.box(u - W / 2 - .15, u + W / 2 + .15, y + H * .78, y + H * .78 + .06, .02, .7, 's9sun', sides=False) for u in us]
def enbridge(b):
    far = b.lod; Y, O = 's9en', 's9eno'; X0, X1, Z0, Z1 = -1505.1, -1437.5, 246.8, 285.; TX0, TX1, TZ0, TZ1 = -1511.7, -1493., 276.4, 286.2; FY = [6.3 + 3.8 * k for k in range(5)]
    b.top(rect(X0, Z0, X1, Z1), 25., 'roofwhite'); b.parapet(rect(X0, Z0, X1, Z1), 25., .5, .3, 's9eng')
    s, w, e, n = S(b, TX1, X1, Z1), Wd(b, Z0, TZ0, X0), E(b, Z0, Z1, X1), N(b, X0, X1, Z0)
    for q in (s, w, e, n):
        L = q.L; q.face(0, L, -1.6, 21.6, 0, Y); q.face(0, L, 21.6, 25.5, 0, 's9eng'); c = 5.55; n_ = max(1, int(L / c)); o = (L - n_ * c) / 2; us = [o + c * (k + .5) for k in range(n_)]
        if q is s: q.face(c * 3 + o, c * 8 + o, 5.2, 21.6, .015, O)
        elif q is w: q.face(0, L, 5.2, 21.6, .015, O)
        shaded(q, us, FY[:4], 3.4, 2.1, O if q is w else Y, EW, q is s or q is w); wins(q, us, FY[4] + .1, 3.4, 2., 's9eng', EW, 2, 1); q.box(-.1, L + .1, 25.1, 25.5, 0, .6, 's9eng', always=True)
        grid(q, 0, L, -1., 4.6, Y, max(2, round(L / 2.6)), 1, .85, 4.2, SG, 1, 2, .4, .02)
        if not far: [q.box(0, L, y - .85, y - .75, 0, .05, 's9eng', bottom=False) for y in FY[1:4]]
    U = rect(-1495., 247.2, -1457., 270.3); [q.face(0, q.L, 25., 30.4, 0, 's9eng') for q in b.walls(U)]; b.top(U, 30.1, 'roofwhite'); q = S(b, -1495., -1457., 270.3); grid(q, 0, 38., 26., 29.2, 's9eng', 10, 1, 2.9, 1.9, EW, 2, 1, .12, .02)
    P = rect(X1, 246.6, -1430.9, 284.); b.top(P, 7.8, 'roofwhite'); [q.face(0, q.L, -1.6, 8.1, 0, Y) for q in b.walls(P) if q.n[0] > -.5]
    # corner tower: open foot on columns, glass bay at the corner, flat roof reaching out to the street
    T = rect(TX0, TZ0, TX1, TZ1)
    for q in b.walls(T): q.face(0, q.L, 25. if q.n[0] > .5 else 5.2, 28.6, 0, Y)
    E(b, Z1, TZ1, TX1).face(0, TZ1 - Z1, 5.2, 25., 0, Y); b.top(rect(TX0, TZ0, TX1, TZ1), 5.2, 's9eng', down=True); s = S(b, TX0, TX1, TZ1); w = Wd(b, TZ0, TZ1, TX0); shaded(s, [6.6 + 3.1 * k for k in range(4)], FY[:4], 1.7, 2.1, Y, EW); grid(s, 5., 18.2, 21.2, 24.6, Y, 4, 1, 1.9, 2.4, EW, 2, 1, .12, .02)
    s.box(.2, 4.6, 7.6, 23.4, 0, .9, 's9eng', front=False, always=True); s.face(.2, 4.6, 7.6, 23.4, .9, 's9eng', Pat(1.47, 1.98, .05, 1.42, .06, 1.92, .06, 0, 1, 1, **EG), 3, 8); w.box(1.2, w.L, 7.6, 23.4, 0, .9, 's9eng', front=False, always=True); w.face(1.2, w.L, 7.6, 23.4, .9, 's9eng', Pat(1.45, 1.98, .05, 1.4, .06, 1.92, .06, 0, 1, 1, **EG), 6, 8)
    slab(b, rect(TX0 - 2.6, TZ0 - 1., TX1 + .3, TZ1 + 1.4), 28.6, 29.2, 's9eng'); [b.box(x, -1.6, z, .7, 6.8, .7, Y) for x, z in ((TX0 + .5, TZ1 - .5), (TX0 + 5., TZ1 - .5), (TX0 + 9.5, TZ1 - .5), (TX0 + 14., TZ1 - .5), (TX0 + .5, TZ0 + .5), (TX1 - .5, TZ1 - .5))]; q = S(b, TX0 + 3., TX1, TZ0 + 2.); q.face(0, q.L, -1.6, 5.2, 0, 's9sgn', Pat(2.6, 6.4, .08, 2.52, .3, 6.2, .1, 0, 1, 2, **SG), 6, 1)
    # wide flat canopy on round steel columns along State Street, pergola
    slab(b, rect(-1518.2, 270., -1505., 276.6), 5., 5.8, 's9sun'); slab(b, rect(-1516.5, 261.9, -1505.1, 269.6), 3.3, 3.6, 's9sun') if far else [b.box(-1511., 3.3, 262.6 + 1.0 * k, 11., .3, .16, 's9sun') for k in range(8)]
    [post(b, x, z, -1.2, 5., .42, 's9sun', 10) for x, z in ((-1516.6, 271.4), (-1516.6, 275.2), (-1509.6, 271.4))]
    if not far: s.text('ENBRIDGE', 11.8, 25.6, 1.15, .02, .1, 's9let', 'Arial', 'bold', simp=.04); s.poly([(6.1, 25.5), (7.2, 25.5), (7.5, 26.2), (6.9, 26.9), (6.2, 26.6)], .08, 's9yel')
def macu(b):
    far = b.lod; Y, D = 's9mac', 's9hod'; X0, X1, Z0, Z1 = -1517., -1484.2, 228.8, 261.6; b.top([(X0, Z0), (X1, Z0), (X1, 246.8), (-1505.1, 246.8), (-1505.1, Z1), (X0, Z1)], 12.2, 'roofwhite'); w, n = Wd(b, Z0, Z1, X0), N(b, X0, X1, Z0); L = w.L
    for q in (w, n, S(b, X0, -1505.1, Z1), E(b, Z0, 246.8, X1)): q.face(0, q.L, -2., 12.4, 0, Y)
    slab(b, rect(X0 - .9, Z0 - .9, X1, 246.8), 12.35, 12.7, 's9eng'); slab(b, rect(X0 - .9, 246.8, -1505.1, Z1), 12.35, 12.7, 's9eng'); q = w; p = (L - 4.6) / 5
    # glass bay on the north-west corner
    for q, a, c in ((w, 0, 4.4), (n, n.L - 4.4, n.L)): q.box(a, c, 3.2, 11.6, 0, .6, D, always=True); q.face(a + .1, c - .1, 3.5, 11.5, .62, D, Pat(1.4, 2.65, .05, 1.35, .05, 2.6, .05, 0, 1, 1, **EG), 3, 3)
    for k in range(5):       # one wide window a bay on two storeys, the lower in a dark metal box with a green glass rail
        u = 4.6 + p * (k + .5); one(w, u - 2., u + 2., 8.0, 11.3, .02, Y, 3, 2, EW, .2); one(w, u - 2.1, u + 2.1, -1.3, 2.5, .02, 's9sgn', 4, 1, SG, .3)
        w.box(u - 2.6, u + 2.6, 3.0, 4.0, 0, .9, D, always=True); one(w, u - 2.1, u + 2.1, 4.0, 7.2, .03, D, 3, 1, EW, .2)
        if not far: [w.box(u + d - .1, u + d + .1, 4.0, 7.2, 0, .5, D) for d in (-2.4, 2.4)]; w.box(u - 2.6, u + 2.6, 7.1, 7.3, 0, .9, D); w.face(u - 2.5, u + 2.5, 4.0, 4.95, .88, 's9cgl'); [w.box(u - 2.2, u + 2.2, y, y + .06, 0, .8, 's9sun', sides=False) for y in (10.5, 6.4)]
    u = 4.6 + p * 3.5; w.box(u - 2.4, u + 2.4, 2.5, 2.75, 0, 2.2, 's9sgn', always=True); [wins(n, [3.5 + 4.6 * k for k in range(5)], y, 2.6, 2.4, Y, EW, 2, 2) for y in (4.2, 8.2)]
    if not far: w.text('325', u, 2.85, .5, 1.6, 1.66, 's9let', 'Arial', 'bold', simp=.06)
def enbridge_macu(b): enbridge(b); macu(b)

# ================================================================ 311 and 325 South: Brighton Bank
pl('s9bg', '#585a5e', .5); pl('s9bw', '#d4d4d0', .55); mat('s9bo', hx('#cf4a30', .55), .7, 'plaster', 2.6, grime=.15); mat('s9bt', hx('#6fb4c4', .55), .5, 'none', 2.)
BB = dict(frame=(.07, .075, .08), glass=(.12, .15, .16), mirror=.32, lit=.4, cool=.7, blinds=.35)
def brighton(b):
    far = b.lod; G, W = 's9bg', 's9bw'; X0, X1, Z0, Z1 = -1517.7, -1492.4, 173.2, 212.7; T = 17.1; P = rect(X0, Z0, X1, Z1); b.top(P, 16.6, 'roofwhite'); b.box(-1503., 16.6, 185.5, 3.8, 2.6, 11., 's9eng', 'roofwhite'); b.parapet(P, 16.6, .5, .4, G); w, s, n, e = Wd(b, Z0, Z1, X0), S(b, X0, X1, Z1), N(b, X0, X1, Z0), E(b, Z0, Z1, X1)
    for q in (w, s, n, e): q.face(0, q.L, -2.2, T, 0, G)
    def bandwin(q, a, c, d=1):
        """A bay between dark piers: white band and ribbon window by turns, four floors."""
        for y in (3.1, 6.9, 10.7): q.box(a, c, y, y + 1.7, 0, .12, W, always=True); one(q, a, c, y + 1.75, y + 3.7, .02, G, max(2, round((c - a) / 1.6)), 1, BB, .15)
        one(q, a, c, -1.4, 2.9, .02, G, max(2, round((c - a) / 1.8)), 1, SG, .3)
    us = [(1.2, 8.), (9., 17.4), (23.6, 31.6), (32.6, 38.6)]; [bandwin(w, *u) for u in us]; [bandwin(s, *u) for u in ((3.6, 12.), (13.2, 23.6))]; [bandwin(n, *u) for u in ((1.4, 11.8), (13., 23.8))]; bandwin(e, 2., 18.); bandwin(e, 21., 37.6)
    w.box(18., 19.6, -2.2, 16.4, 0, .9, 's9bo', always=True); w.face(19.8, 22.4, -1.6, 16.2, .03, G, Pat(1.3, 4.45, .06, 1.24, .1, 4.4, .1, 0, 1, 2, **BB), 2, 4); w.box(22.5, 23.2, -2.2, 16.4, 0, .5, 's9bo', always=True); s.box(1.4, 3., -2.2, 16.4, 0, .5, 's9bo', always=True)
    w.box(24., 37., 2.35, 2.75, 0, 1.4, 's9bt', always=True); one(w, 33., 38.4, -1.9, 2.3, .06, G, 1, 1, NO, .5)
    if far: return
    w.text('Brighton Bank', 28.4, 3.35, 1.0, .13, .24, 's9let', 'Rockwell', 'bold', simp=.04); s.text('Brighton Bank', 7.5, 14.9, 1.1, .02, .14, 's9let', 'Rockwell', 'bold', simp=.04); w.face(35., 36.4, 3.4, 4.6, .14, 's8grn')
    M = lambda t: [(10.4 + 2.6 * x, 3.5 + 1.3 * y) for x, y in t]; w.poly(M([(0, 0), (1, 0), (1, .55), (.72, .95), (.52, .62), (.3, 1.), (0, .5)]), .15, 's9let'); w.poly(M([(.03, .5), (.3, .93), (.42, .72), (.3, .6), (.2, .66)]), .18, 's9red'); w.poly(M([(.52, .56), (.72, .9), (.97, .52), (.78, .62)]), .18, 's9red'); w.face(10.6, 12.8, 3.68, 3.98, .18, 's9mid')

# ================================================================ Broadway Centre, 111 East Broadway: blue glass on a stone foot with steel rings
mat('s9bc', hx('#cfc3b4', .54), .75, 'plaster', 2., course=.7, block=1.4, joint=.012, js=.2, grime=.2); pl('s9bcw', '#e6e0d4', .56); mat('s9bgl', hx('#3f74a8', .4), .1, 'none', 2.); pl('s9ken', '#1c2c4c', .5)
QG = dict(frame=(.44, .48, .52), glass=(.10, .23, .42), mirror=.55, lit=.3, cool=.65, blinds=.2); KW = dict(frame=(.34, .38, .38), glass=(.17, .27, .25), mirror=.25, lit=.8, cool=.4, blinds=0.)
def broadway(b):
    far = b.lod; C, B0 = 's9bgl', 's9bc'; BY = 7.0; H = 53.4
    arc = [(-1505.7 - 6. * math.sin(a), 120.1 + 6. * math.cos(a)) for a in [math.pi / 2 * k / (3 if far else 8) for k in range((3 if far else 8) + 1)]]
    def glass(P, y0, y1, seen=None):
        for q in b.walls(P):
            if seen and not seen(q): continue
            n = max(1, round(q.L / 1.53)); f = max(1, round((y1 - y0) / 1.92)); q.face(0, q.L, y0, y1, 0, C, Pat(q.L / n, 1.92, .045, q.L / n - .045, .045, 1.875, .04, 0, 1, 1, **QG), n, f)
    M = [(-1499.5, 88.2), (-1473.8, 88.2), (-1473.8, 113.9), (-1480., 113.9), (-1480., 119.9), (-1486.4, 119.9), (-1486.4, 132.), (-1499.3, 132.), (-1499.3, 126.1), (-1499.3, 113.9), (-1517.8, 113.9), (-1517.8, 100.1), (-1505.6, 100.1), (-1505.6, 94.3), (-1499.5, 94.3)]
    glass(M, BY, H + .4, lambda q: not (abs(q.n[0] + 1) < .01 and 12. < q.L < 13. and q.p(0, 0)[2] < 115.)); b.top(M, H, 'roofwhite')
    for x0, z0, x1, z1, y in ((-1505.6, 88.2, -1499.5, 94.3, 45.9), (-1511.7, 94.3, -1505.6, 100.1, 49.), (-1480., 113.9, -1473.8, 119.9, 45.9), (-1486.4, 119.9, -1480., 125.9, 49.7)): R = rect(x0, z0, x1, z1); west = x0 < -1490; glass(R, BY, y, lambda q: (q.n[0] < -.5 or q.n[1] < -.5) if west else (q.n[0] > .5 or q.n[1] > .5)); b.top(R, y - .3, 'roofwhite')
    # rounded bay at the corner, taller, with the name on top
    R = [(-1499.3, 113.9), (-1499.3, 126.1), (-1505.7, 126.1)] + arc[1:-1] + [(-1511.7, 120.1), (-1511.7, 113.9)]; b.top(R, 57.6, 'roofdark')
    for q in b.walls(R):
        if q.n[0] > .5 or q.n[1] < -.5: q.face(0, q.L, H, 58.3, 0, C); continue
        n = max(1, round(q.L / 1.53)); q.face(0, q.L, BY, 53.8, 0, C, Pat(q.L / n, 1.92, .045, q.L / n - .045, .045, 1.875, .04, 0, 1, 1, **QG), n, 24); q.face(0, q.L, 53.8, 58.3, 0, 's9ken')
    K = rect(-1503.4, 100.1, -1486., 118.1); [q.face(0, q.L, H, 58.3, 0, C, Pat(1.5, 2.4, .05, 1.45, .05, 2.35, .04, 0, 1, 1, **QG), round(q.L / 1.5), 2) for q in b.walls(K)]; b.top(K, 58.2, 'roofwhite'); D = [(-1492.6, 100.6), (-1486.2, 106.4), (-1491.7, 112.4), (-1498.2, 105.8)]; [q.face(0, q.L, 58.2, 62.5, 0, C, Pat(1.45, 2.1, .05, 1.4, .05, 2.05, .04, 0, 1, 1, **QG), 6, 2) for q in b.walls(D)]; b.top(D, 62.4, 'roofwhite')
    x = -2.275
    for t, v in zip('Ken Garff', (.722, .556, .611, .278, .778, .556, .389, .333, .333)):        # every letter on its own bit of the curve
        a = .785 - (x + v / 2) * 1.92 / 6.; q = b.radial(-1505.7, 120.1, -math.sin(a), math.cos(a), 2.); x += v
        if not far and t != ' ': q.text(t, 2., 55.1, 1.4, 6.02, 6.2, 's9let', 'Arial', 'bold', simp=.03)
    if far: a = .785; b.radial(-1505.7, 120.1, -math.sin(a), math.cos(a), 3.).face(.4, 5.6, 55.2, 56.4, 6.25, 's9let')
    # stone foot, one bay each with a steel ring on cross bars over the glass
    F = [(-1517.8, 75.), (-1440.2, 75.), (-1440.2, 132.4), (-1451., 132.4), (-1451., 126.3), (-1457., 126.3), (-1457., 120.1), (-1462.9, 120.1), (-1462.9, 113.9), (-1473.8, 113.9), (-1473.8, 119.9), (-1480., 119.9), (-1480., 125.9), (-1486.4, 125.9), (-1486.4, 132.), (-1499.3, 132.), (-1499.3, 126.1), (-1505.7, 126.1)] + arc[1:-1] + [(-1511.7, 120.1), (-1511.7, 113.9), (-1517.8, 113.9)]
    b.top([(-1517.8, 75.), (-1440.2, 75.), (-1440.2, 132.4), (-1451., 132.4), (-1451., 126.3), (-1457., 126.3), (-1457., 120.1), (-1462.9, 120.1), (-1462.9, 113.9), (-1473.8, 113.9), (-1473.8, 88.2), (-1505.6, 88.2), (-1505.6, 94.3), (-1511.7, 94.3), (-1511.7, 100.1), (-1517.8, 100.1)], 7.4, 'roofwhite')
    for q in b.walls(F):
        L = q.L; west = q.n[0] < -.5 and q.n[1] < .5; south = q.n[1] > .5 and abs(q.n[0]) < .1; q.face(0, L, -2.8, 7.8, 0, B0)
        if L < 2.8 and not (abs(q.n[0]) < .1 or abs(q.n[1]) < .1): q.face(0, L, -2., 5.2, .02, 's9rail', Pat(L, 2.4, .04, L - .04, .05, 2.35, .05, 0, 1, 1, **KW), 1, 3); q.box(0, L, 6.4, 7.1, 0, .12, 's9bcw', always=True); continue
        q.box(0, L, 6.4, 7.1, 0, .12, 's9bcw', always=True)
        if not (west or south) or L < 4.: continue
        n = max(1, round(L / 6.3)); c = L / n
        for k in range(n):
            u = c * (k + .5); h = min(c / 2 - .7, 2.5); one(q, u - h, u + h, -2.2 if south else -1.2, 5.7, .02, 's9rail', 4, 3, KW, .4)
            if far: continue
            N0 = 12; r, y = 1.05, 4.35; q.band(ell(u, y, r - .19, r - .19, N0), ell(u, y, r, r, N0), .34, 's9rail', closed=True); q.edge(ell(u, y, r, r, N0), .2, .34, 's9rail'); q.box(u - h, u + h, y - .05, y + .05, .24, .3, 's9rail', sides=False); q.box(u - .05, u + .05, y - 1., 5.7, .24, .3, 's9rail', sides=False)

# ================================================================ The Aster, 265 South: two buildings with a stair court between them
mat('s9rib', hx('#8f9296', .5), .5, 'metal', 2., course=0); pl('s9rid', '#6d7074', .5); pl('s9asw', '#d9dcdc', .55); pl('s9asd', '#43464b', .5); bk('s9asb', '#d29a58', '#c78f50', .52, js=.06, var=.12)
AS = dict(frame=(.05, .06, .06), glass=(.16, .34, .24), mirror=.28, lit=.4, cool=.15, blinds=.35)
def ribs(q, u0, u1, y0, y1, step=.62, m='s9rid'):
    if not q.s.lod: n = round((u1 - u0) / step); [q.box(u0 + (u1 - u0) * (i + .5) / n - .06, u0 + (u1 - u0) * (i + .5) / n + .06, y0, y1, 0, .07, m, bottom=False, top=0) for i in range(n)]
def flats(q, y0, f, h, seed, u0=0., u1=None):
    """Panels in white and charcoal by turns, tall green tinted windows of uneven rhythm."""
    u1 = q.L if u1 is None else u1; r = random.Random(seed); n = max(1, round((u1 - u0) / 4.6)); c = (u1 - u0) / n; q.face(u0, u1, y0, y0 + f * h, .0, 's9asw')
    for k in range(n):
        a = u0 + c * k; m = r.choice(('s9asw', 's9asd', 's9asd')); q.face(a + .15, a + c - .15, y0, y0 + f * h, .02, m); W = r.choice((2.6, 3.4)); grid(q, a + .15, a + c - .15, y0, y0 + f * h, m, 1, f, min(W, c - .8), h - .75, AS, 2 if W < 3 else 3, 2, .12, .025)
    if not q.s.lod: [q.box(u0 + c * k - .1, u0 + c * k + .1, y0, y0 + f * h, 0, .16, 's9asw', bottom=False) for k in range(n + 1)]; [q.box(u0, u1, y0 + h * 2 * k - .1, y0 + h * 2 * k + .1, 0, .14, 's9asw') for k in range(1, f // 2 + 1)]
def aster(b):
    far = b.lod; Rb, Dk, Br = 's9rib', 's9asd', 's9asb'; h = 3.05
    # north building
    T = [(-1516.6, 21.), (-1465., 21.), (-1465., 38.2), (-1480.2, 41.2), (-1481.8, 42.9), (-1501., 42.9), (-1501., 39.8), (-1513.6, 39.8), (-1513.6, 31.), (-1516.6, 31.)]; b.top(T, 39.5, 'roofwhite'); b.box(-1502.5, 39.5, 35., 21., 3.1, 7.6, Dk, 'roofwhite')
    for q in b.walls(T):
        L = q.L; q.face(0, L, -.8, 40.3, 0, Dk)
        if q.n[0] < -.5 and L > 9.5: q.face(0, L, -.8, 40.3, .02, Rb); ribs(q, 0, L, 5.2, 40.3, .85); grid(q, .4, L - .4, 4.6, 38.2, Rb, 2, 11, 1.7, 2.1, AS, 2, 1, .12, .03); one(q, 1., L - 1., -.6, 3.6, .05, Rb, 3, 1, SG, .3); q.box(.3, L - .3, 3.9, 4.2, 0, 2.2, 's9asw', always=True)
        elif L > 6.: flats(q, 8.8, 10, h, int(L * 7) % 50); q.face(0, L, 39.3, 40.3, .03, 's9asw')
    if not far:      # balconies towards the court
        q = Wd(b, 31., 39.8, -1513.6); [balc(q, 5.6, 8.6, 9. + h * k, 1.3, 's9eng', 's7blk') for k in range(10)]
    LW = [(-1516.6, 31.), (-1513.6, 31.), (-1513.6, 39.8), (-1501., 39.8), (-1501., 44.4), (-1516.6, 48.2)]; b.top(LW, 9.1, 'roofwhite')
    for q in b.walls(LW):
        L = q.L
        if q.n[0] > .5 and L > 8. or L < 5. and q.n[1] < 0: continue
        q.face(0, L, -1.8, 4.1, 0, Br); q.face(0, L, 4.1, 9.5, .05, Rb); ribs(q, 0, L, 4.15, 9.45); q.box(0, L, 9.4, 9.6, -.2, .12, 's9rid', always=True); k = max(1, round(L / 3.6)); grid(q, 0, L, 4.4, 8.4, Rb, k, 1, 1., 2.6, AS, 1, 2, .12, .06); grid(q, 0, L, -1., 3., Br, k, 1, 2.4, 3.2, SG, 2, 1, .2, .02)
    P = [(-1516.6, 17.), (-1459.2, 17.), (-1459.2, 37.), (-1465., 37.), (-1465., 21.), (-1516.6, 21.)]; b.top(P, 5.8, 'roofwhite'); [q.face(0, q.L, -2., 6.1, 0, Br if q.n[0] < -.5 else Dk) for q in b.walls(P) if not (q.n[1] > .5 and q.L > 20.)]
    w = Wd(b, 31., 48.2, -1516.6)
    if not far:
        w.text('THE', 4.3, 6.75, 1.6, .14, .34, 's9let', 'Rockwell', 'bold', simp=.035); w.text('ASTER', 11.9, 6.75, 1.6, .14, .34, 's9let', 'Rockwell', 'bold', simp=.035); [w.quad([(7.35 + .05 * c - .11 * s, 7.6 + .05 * s + .11 * c, .36), (7.35 + 1.0 * c - .11 * s, 7.6 + 1.0 * s + .11 * c, .36), (7.35 + 1.0 * c + .11 * s, 7.6 + 1.0 * s - .11 * c, .36), (7.35 + .05 * c + .11 * s, 7.6 + .05 * s - .11 * c, .36)], w.N(), 's8letr') for c, s in [(math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)) for i in range(8)]]
        w.poly([(9. + 3.9 * x, 3.55 + .4 * y) for x, y in ((-1, -.6), (-.96, -1), (.96, -1), (1, -.6), (1, .6), (.96, 1), (-.96, 1), (-1, .6))], .14, 's9sgn'); w.text('Burritos, Breakfast & Limes Co', 9., 3.42, .34, .15, .16, 's9let', 'Arial', 'bold', simp=.07)
    else: w.face(3.6, 13.8, 6.8, 8.4, .12, 's9let')
    # south building
    Q = [(-1517., 61.8), (-1506., 59.6), (-1506.6, 56.6), (-1483.8, 51.9), (-1455.4, 51.6), (-1455.4, 71.3), (-1467.5, 71.3), (-1467.5, 69.9), (-1486.4, 69.9), (-1486.4, 66.2), (-1503., 69.5), (-1503., 75.), (-1517., 75.)]; b.top(Q, 25.6, 'roofwhite'); b.box(-1505.4, 25.6, 71.3, 4.4, 3.6, 7., Dk, 'roofwhite')
    for q in b.walls(Q):
        L = q.L; q.face(0, L, -2.4, 26.6, 0, Dk); street = q.n[0] < -.5 and L > 10.
        if L > 6.: flats(q, 4.6, 7, h, 3 + int(L * 3) % 40); q.box(-.05, L + .05, 26.2, 27.2, -.3, .1, 's9asw' if street else Dk, always=True); grid(q, .3, L - .3, -1.9, 4.2, Dk, max(1, round(L / 3.2)), 1, 2.8, 5.6, SG, 2, 2, .2, .02, s=.3)
        if street: q.box(.2, L + .8, 4.1, 4.4, 0, 3.2, 's9asw', always=True)
    # stair court with plant beds
    if not far: [b.box(-1511. + 5. * i, G(-1511. + 5. * i, 53.5 - i) - 1306.9 - .3, 53. - 1. * i, 3.6, .9, 2.6, 's5grey', 's7hed') for i in range(5)]

# ================================================================ Maverik Base Camp, 185 South: cream bands, red crown
pl('s9mv', '#d9c49a', .55); pl('s9mvr', '#c03a30', .55); mat('s9mvt', hx('#7a4630', .5), .7, 'wood', 1.6)
VG = dict(frame=(.09, .10, .115), glass=(.09, .14, .19), mirror=.36, lit=.35, cool=.6, blinds=.35)
def maverik(b):
    far = b.lod; X0, X1, Z0, Z1 = -1517.5, -1486.7, -146.1, -108.8; C = 's9mv'; P = chamfer(X0, Z0, X1, Z1, 4.); fl = 3.24; y0, T = 8.6, 46.; b.top(P, 45.2, 'roofwhite'); b.parapet(P, 45.2, T - 45.2, .5, 's9mvr'); [b.box(x, 45.2, z, w, h, d, 's9mv', 's5grey') for x, z, w, h, d in ((-1499.8, -128., 11., 4.7, 24.), (-1507., -124., 3., 2.2, 16.), (-1490., -124., 6., 1.6, 11.))]
    for q in b.walls(P):
        L = q.L; cut = L < 7.; q.face(0, L, y0, 41.5, 0, C); q.face(0, L, 41.5, T, 0, 's9mvr'); sw = cut and q.n[0] < 0 and q.n[1] > 0; n = 1 if cut else 4 if L < 25 and abs(q.n[0]) < .5 else 4; c = L / n
        q.face(0, L, y0, y0 + fl * 11, .02, C, Pat(c, fl, .45 if not cut else .3, c - (.45 if not cut else .3), 1.35, 3.1, .9 if sw else .22, 0, 1 if sw else 5, 1, **(dict(frame=(.05, .05, .055), glass=(.05, .055, .06), mirror=.05, lit=.5, cool=.3, blinds=0.) if sw else VG)), n, 11)
        # two lowest floors: columns, dark glass set back, open at the corner
        q.face(0, L, 7.6, y0, 0, C); q.face(0, L, 4.0, 5.0, 0, C); m = NO if sw else SG
        for a, z in ((-2.4, 4.0), (5.0, 7.6)): q.face(0, L, a, z, 0, C, Pat(c, z - a, .55, c - .55, .05, z - a - .05, .8, 0, 1 if sw else 4, 1, **m), n, 1)
        if not far: [q.box(0, L, y0 + fl * k + 1.28, y0 + fl * k + 1.38, .02, .1, C, bottom=False, sides=False) for k in range(0, 11)]
        t = {(-1): 'MAVERIK', 1: 'BASE CAMP'}
        if not cut and (q.n[0] < -.5 or q.n[1] > .5):
            if far: q.face(L / 2 - 6., L / 2 + 6., 42.7, 44.8, .05, 's9let')
            else: q.text('MAVERIK', L / 2 - 6.0, 42.9, 1.3, .02, .16, 's9let', 'Arial Black', 'normal', simp=.03); q.text('BASE CAMP', L / 2 + 5.3, 42.9, 1.3, .02, .16, 's9let', 'Arial Black', 'normal', simp=.03)
        if sw:
            q.box(-.6, L + .6, 4.6, 5.5, 0, 1.0, C, always=True)
            if not far: q.text('185 SOUTH STATE', L / 2, 4.82, .5, 1.02, 1.08, 's9sgn', 'Arial', 'bold', simp=.05)
    w = Wd(b, Z0 + 4., Z1 - 4., X0); u0, u1 = 9., 28.6; w.box(u0, u1, -2.4, 3.9, 0, .9, 's9mvt', always=True); [one(w, u0 + .7 + 6.3 * k, u0 + 6.4 + 6.3 * k, -1.6, 2.2, .93, 's9mvt', 3, 1, {**SG, 'lit': 1.}, .2) for k in range(3)]
    if not far: w.text("ADVENTURE'S FIRST STOP", u0 + 5.2, 2.75, .56, .92, 1., 's8grn', 'Arial', 'bold', simp=.05); w.text('MAVERIK', u1 - 4.2, 2.65, .8, .92, 1., 's8letr', 'Arial Black', 'normal', simp=.04)
    P = rect(-1513.5, -153.3, -1505., Z0); b.top(P, 4.5, 's5grey'); [q.face(0, q.L, -1.6, 4.8, 0, C) for q in b.walls(P) if q.n[1] < .5]

# ================================================================ Liberty Sky, 151 South: concrete frames, blue glass, stacks of balconies
pl('s9lb', '#cdc6b6', .54); pl('s9lbg', '#a9a7a2', .5); mat('s9lbb', hx('#3fb4d8', .6), .6, 'none', 2.); mat('s9lbr', hx('#7d8286', .45), .5, 'metal', 2.)
LG = dict(frame=(.30, .33, .34), glass=(.13, .28, .40), mirror=.45, lit=.4, cool=.1, blinds=.35); LC = {**LG, 'glass': (.18, .34, .32)}
def liberty(b):
    far = b.lod; A, Gc = 's9lb', 's9lbg'; Z0, Z1 = -188.1, -168.6; fl = 3.2; y0 = 8.2; n = 19; T = y0 + fl * n; xw, xm, xe, x3 = -1516.6, -1502., -1466.5, -1455.3
    def tower(P, h, roof='roofwhite'):
        for q in b.walls(P): q.face(0, q.L, -2.6, h, 0, A)
        b.top(P, h - .6, roof)
    W, M_, E_ = rect(xw, Z0, xm, Z1), rect(xm, -191.6, xe, -167.3), rect(xe, Z0, x3, Z1 - .3); tower(W, 69.6); tower(M_, 74.4); tower(E_, 73.6)
    # the wide flat roof edge over the middle part, it rises to the west
    O = grow(M_, .8); ix, iz0, iz1 = xm + 7., -188.2, -170.6; y = lambda x: 77.2 + (xe - x) * 3. / 36.; ox0, ox1, oz0, oz1 = xm - .8, xe + .8, -192.4, -166.5
    for x0, x1, z0, z1 in ((ox0, ix, oz0, oz1), (ix, ox1, oz0, iz0), (ix, ox1, iz1, oz1)): R = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; b.quad([(x, y(x), z) for x, z in R], (0, 1, 0), 'roofwhite', None, [(x - ox0, z - oz0) for x, z in R])
    for q, x0, x1 in ((S(b, ix, ox1, iz0), 0, 0), (N(b, ix, ox1, iz1), 0, 0)): q.s.quad([q.p(0, y(q.p(0, 0)[0]) - 1.), q.p(q.L, y(q.p(q.L, 0)[0]) - 1.), q.p(q.L, y(q.p(q.L, 0)[0])), q.p(0, y(q.p(0, 0)[0]))], q.N(), 's9lbw')
    E(b, iz0, iz1, ix).face(0, iz1 - iz0, y(ix) - 1., y(ix), 0, 's9lbw'); b.box(-1478., 74., -178., 12., 3.1, 8., Gc, 's5grey')
    for q in b.walls(O): p0, p1 = q.p(0, 0), q.p(q.L, 0); q.quad([(0, y(p0[0]) - .9, 0), (q.L, y(p1[0]) - .9, 0), (q.L, y(p1[0]), 0), (0, y(p0[0]), 0)], q.N(), 's9lbw'); q.quad([(0, y(p0[0]) - .9, 0), (q.L, y(p1[0]) - .9, 0), (q.L, y(p1[0]) - 1., -1.4), (0, y(p0[0]) - 1., -1.4)], (0, -1, 0), 's9tim')
    [b.box(x, 74., z, .5, y(x) - 74.6, .5, A) for x, z in ((xm + .4, -191.2), (xm + .4, -167.7), (xe - .4, -167.7), (xe - .4, -191.2))]
    def gl(q, u0, u1, st=LG, a=y0, k=n, px=None): c = u1 - u0; q.face(u0, u1, a, a + fl * k, .03, A, Pat(c, fl, .1, c - .1, .32, fl - .04, .1, 0, px or max(1, round(c / 1.5)), 1, **st), 1, k)
    def stack(q, u0, u1, d=1.6, k=n):
        if far: q.box(u0, u1, y0, y0 + fl * k, 0, .9, Gc, always=False); return gl(q, u0, u1, LC)
        gl(q, u0, u1, LC)
        for i in range(k): v = y0 + fl * i; q.box(u0, u1, v - .22, v + .02, 0, d, Gc); q.face(u0, u1, v + .12, v + 1.05, d - .04, 's9lbr'); [cheek(q, u, v + .12, v + 1.05, 0, d - .04, e, 's9lbr') for u, e in ((u0, -1), (u1, 1))]
    w = Wd(b, Z0, Z1, xw); L = w.L; stack(w, 0, 5.4); gl(w, 6., 12.6); stack(w, 13.4, L)
    s = S(b, xw, xm, Z1); stack(s, 0, 4.6); gl(s, 5.4, 8.2, LC); gl(s, 10., 13.8); s.box(8.4, 9.8, y0, T + .6, 0, .5, A, always=True); s.face(5.9, 7.9, 6.6, 23., .2, 's9lbb')
    m = S(b, xm, xe, -167.3); c = m.L / 6
    for q in (m, N(b, xm, xe, -191.6)): [stack(q, c * k + .8, c * (k + 1) - .8, 1.5, 20) if k in (0, 3, 5) else gl(q, c * k + .5, c * (k + 1) - .5, LC if k % 2 else LG, y0, 20) for k in range(6)]; ([q.box(max(0, c * k - .3), min(q.L, c * k + .3), y0, 74., 0, .3, A, bottom=False) for k in range(7)] if not far else None)
    nn = N(b, xw, xm, Z0); gl(nn, 1., 6.8); stack(nn, 9.6, nn.L); s2 = S(b, xe, x3, Z1 - .3); gl(s2, .8, 5.4, LC); stack(s2, 6., 11.); n2 = N(b, xe, x3, Z0); gl(n2, 1., 10.2); e = E(b, Z0, Z1 - .3, x3); gl(e, 1., 6.4, LC); gl(e, 7.4, 12., LG); gl(e, 13., e.L - 1., LC)
    # two storey foot
    for q in (w, s, m): k = max(1, round(q.L / 6.5)); grid(q, .3, q.L - .3, -1.9, 4.4, A, k, 1, q.L / k - 2., 4.8, {**SG, 'glass': (.16, .30, .28)}, 3, 2, .3, .03); grid(q, .3, q.L - .3, 4.9, 7.8, A, k, 1, q.L / k - 2., 2.2, {**SG, 'glass': (.16, .30, .28)}, 3, 1, .2, .03); q.box(-.1, q.L + .1, 7.8, 8.2, 0, .3, A, always=True)
    P = rect(-1493.4, -205.4, -1477.8, -191.6); b.top(P, 7.2, 's5grey'); [q.face(0, q.L, -2.2, 7.5, 0, Gc) for q in b.walls(P) if q.n[1] < .5]
    if not far: q = s; down(q, 'LIBERTY SKY', 6.9, 21.8, 1.1, .21, .22, 's9let', 'Arial', 'bold')
pl('s9lbw', '#d6d4ce', .55)

# ================================================================ Wallace F. Bennett Federal Building, 125 South
pl('s9bf', '#e4e6e4', .58); pl('s9bfg', '#a6aaac', .5); mat('s9bfb', hx('#8a7a6a', .5), .8, 'stone', 2., grime=.3)
FG = dict(frame=(.32, .37, .37), glass=(.18, .34, .32), mirror=.38, lit=.4, cool=.75, blinds=.3)
def bennett(b):
    far = b.lod; X0, X1, Z0, Z1 = -1490.6, -1394.6, -303.1, -261.; W, Q = 's9bf', 's9bfg'; T, y0 = 34.4, 5.2; fl = (33.4 - y0) / 7; P = rect(X0, Z0, X1, Z1); b.top(P, 33.3, 'roofwhite'); b.parapet(P, 33.3, T - 33.3, .4, W); b.box(-1462.5, 33.3, -283., 25., 7.1, 24., Q, 's5grey'); b.top(rect(X0, Z0, X1, Z1), y0, Q, down=True)
    for q in b.walls(P):
        L = q.L; q.face(0, L, y0, T, 0, W); n = 5 if L < 60 else 14; c = L / n; west = q.n[0] < -.5; q.face(0, L, y0, 33.4, .02, W, Pat(c, fl, .12, c - .12, .55, fl - .02, .15, 0, 5, 2, **FG), n, 7); d = 1.1 if west else .5
        [q.box(0, L, y0 + fl * k - .1, y0 + fl * k + .5, 0, d, W, always=True) for k in range(8)]
        if not far: [q.box(max(0, c * k - .16), min(L, c * k + .16), y0, 33.6, 0, d + .1, W if west else Q, bottom=False) for k in range(n + 1)]; [q.box(0, L, y0 + fl * k + 2.4, y0 + fl * k + 2.5, .1, d * .8, Q, sides=False) for k in range(7)]
        if q.n[1] > .5:
            q.box(17., 21.6, y0, 33.6, 0, .75, Q, always=True)          # upright grey strip with dark squares
            [q.face(18., 20.6, y0 + fl * k + .9, y0 + fl * k + 2.6, .78, 's9sgn') for k in range(7)]
        # open foot: glass wall set back, white posts and slanting struts
        i = q; g = -3.; i.face(3., L - 3., -5., y0, g, 's9sgn', Pat(2.6, y0 + 5., .06, 2.54, .1, y0 + 4.9, .08, 0, 1, 3, **SG), round((L - 6) / 2.6), 1)
        for k in range(n + 1):
            u = min(max(c * k, .5), L - .5); a = G(q.p(u, 0, 0)[0], q.p(u, 0, 0)[2]) - 1313.5; q.box(u - .3, u + .3, a - .4, y0, -.7, -.1, W, bottom=False, always=True)
            if not far and west and k < n: [b.bar(q.p(u + c / 2, a, -.4), q.p(u + c / 2 + e * (c / 2 - .4), y0 - .1, -.4), .16, W) for e in (-1, 1)]
    w = Wd(b, -301.1, -279.5, X0); w.box(0, w.L, 4.0, 4.9, 0, 3.4, W, always=True)
    if not far:
        w.text('WALLACE F. BENNETT', 10.8, 4.5, .3, 3.42, 3.44, 's9sgn', 'Arial', 'bold', simp=.08); w.text('FEDERAL BUILDING', 10.8, 4.1, .3, 3.42, 3.44, 's9sgn', 'Arial', 'bold', simp=.08)
        for x, z, k in ((-1508.6, -288., 1), (-1508.4, -284.2, 0), (-1509.5, -298., 1), (-1508., -295., 0)):         # block figures of the fountain
            y = G(x, z) - 1313.5; b.box(x, y - .2, z, 1.5, 1.3, 1.5, 's9bfb', a=.3); b.box(x + .1, y + 1.1, z, 1.1, 1.2, 1.0, 's9bfb', a=.7 * k); b.box(x, y + 2.3, z + .1, .7, .9, .7, 's9bfb', a=.2)
        y = G(-1512., -268.) - 1313.5; b.bar((-1512., y - .3, -268.), (-1512., y + 11., -268.), .07, 's9rail'); b.quad([(-1512., y + 9.2, -268.), (-1512., y + 9.2, -265.6), (-1512., y + 10.8, -265.6), (-1512., y + 10.8, -268.)], (-1, 0, 0), 's9red')

# ================================================================ Social Hall Heritage Museum: the glass pavilion
def socialhall(b):
    far = b.lod; P = rect(-1514.6, -453.4, -1486.4, -440.2); D = 's9ckd'; slab(b, grow(P, 1.3), 2.75, 3.15, D)
    for q in b.walls(P): n = round(q.L / 1.55); q.face(0, q.L, -1.4, 2.75, 0, D, Pat(q.L / n, 4.15, .04, q.L / n - .04, .3, 4.1, .05, 0, 1, 1, **{**SG, 'glass': (.16, .24, .24), 'lit': 1.}), n, 1)
    if not far: [post(b, x, z, -1.4, 2.75, .09, 's9steel', 6) for x in (-1515.6, -1508.4, -1501.2, -1493.6, -1485.6) for z in (-454.4, -439.2)]

# ================================================================ The Belvedere, 29 South
bk('s9bv', '#a67059', '#8f5e4a', .5, var=.35); mat('s9bvs', hx('#d6c4a0', .54), .8, 'plaster', 2., grime=.3); mat('s9bvg', hx('#8a8780', .5), .85, 'stone', 2., course=.5, block=1.1, joint=.02, js=.4, grime=.35); mat('s9grn', hx('#2f7a5c', .5), .5, 'metal', 2.); mat('s9gcl', hx('#7fae9a', .5), .2, 'none', 2.); mat('s9tl1', hx('#5a7a8a', .5), .4, 'none', 2.); mat('s9tl2', hx('#c79a4a', .55), .4, 'none', 2.); mat('s9lmp', (.8, .7, .5), .5, 'none', 2.); kit.GLOW.add('s9lmp')
BV = dict(frame=(.52, .52, .48), glass=(.17, .20, .21), mirror=.24, lit=.4, cool=.05, blinds=.55)
def belvedere(b):
    far = b.lod; B, C = 's9bv', 's9bvs'; NW = rect(-1518.5, -490.7, -1467.6, -479.4); SW = [(-1518.5, -473.8), (-1518.5, -461.9), (-1485.9, -461.2), (-1474., -459.4), (-1467.6, -458.2), (-1467.6, -473.8)]; K = [(-1498.6, -479.4), (-1498.6, -473.8), (-1488.6, -473.8), (-1488.6, -479.4)]; H, T = 31.4, 32.3; F = [1.3 + 3.42 * k for k in range(9)]
    b.top(NW, H, 'roof'); b.top(SW, H, 'roof'); b.box(-1493.4, H, -476.6, 9.4, 2.6, 7., B, 'roof'); [b.parapet(P, H, T - H, .35, B) for P in (NW, SW)]; [q.face(0, q.L, -2., T, 0, B) for q in b.walls(K) if abs(q.n[0]) > .5]
    for P in (NW, SW):
        for q in b.walls(P):
            L = q.L; q.face(0, L, -2.4, T, 0, B); q.face(0, L, -2.4, .3, .04, 's9bvg'); q.box(-.03, L + .03, 30.5, 30.85, 0, .14, C); q.box(-.03, L + .03, T - .2, T, 0, .1, C, always=True); q.box(0, L, 4.1, 4.35, 0, .08, C)
            if L < 3.: continue
            if q.n[0] < -.5:           # street end: three windows a floor, balconies on the first and the top storey
                us = [2.4, L / 2, L - 2.4]
                for k in range(1, 9): wins(q, us, F[k], 1.7, 1.9, B, BV, 2, 2, C)
                q.face(.6, L - .6, .3, 4.1, .06, C)
                for u, t in zip(us, ('s9tl1', 's9tl2', 's9tl1')): one(q, u - 1.0, u + 1.0, .5, 2.2, .08, C, 1, 1, SG, .3); q.face(u - 1.0, u + 1.0, 2.45, 3.75, .09, t)
                if not far:
                    for u in us: q.oval(u, 3.1, .5, .5, .09, .16, 's9tl2', 8); [q.box(u + g * 1.35 - .14, u + g * 1.35 + .14, .3, 3.95, 0, .2, C, bottom=False) for g in (-1, 1)]
                    for y in (4.35, 25.1): q.box(.7, L - .7, y - .3, y - .02, 0, 1.25, C); bars(q, [(.8, .1), (.8, 1.18), (L - .8, 1.18), (L - .8, .1)], y, .95, 's7blk', .22, .012); [q.prism(u, .3, [(0, y - 1.1), (.3, y - 1.), (1., y - .4), (1., y - .3), (0, y - .3)], C) for u in (1.3, L / 2 - 1.8, L / 2 + 1.8, L - 1.3)]
            else:
                n = max(1, round(L / 4.55)); c = L / n; W = 2.5 if L > 8 else 1.5
                for k in range(9): wins(q, [c * (i + .5) for i in range(n)], F[k], W, 1.8, B, BV, 4 if W > 2 else 2, 2)
                if not far and q.n[1] > .5: [q.box(0, L, F[k] - .14, F[k] - .02, 0, .08, C, sides=False) for k in range(1, 9)]
    # the long green arched canopy over the court
    x0, x1, zc, r, ys = -1519.6, -1498.8, -476.6, 1.9, 2.2; k = 4 if far else 8; A = [(zc + r * math.cos(math.pi * i / k), ys + r * math.sin(math.pi * i / k)) for i in range(k + 1)]
    for (z, y), (c, d) in zip(A, A[1:]): m = ((d - y), -(c - z)); l = math.hypot(*m); nn = (0, -m[1] * -1 / l if False else abs(c - z) / l, ((z + c) / 2 - zc) / r); b.quad([(x0, y, z), (x1, y, z), (x1, d, c), (x0, d, c)], nn, 's9gcl', None, [(0, 0), (20, 0), (20, .7), (0, .7)]); b.quad([(x0, y - .02, z), (x1, y - .02, z), (x1, d - .02, c), (x0, d - .02, c)], tuple(-v for v in nn), 's9gcl', None, [(0, 0), (20, 0), (20, .7), (0, .7)])
    if not far:
        w = Wd(b, zc - 2.3, zc + 2.3, x0)
        for i in range(6): x = i * (x1 - x0) / 5; w.band([(2.3 + 1.86 * math.cos(math.pi * j / 8), ys + 1.86 * math.sin(math.pi * j / 8)) for j in range(9)], [(2.3 + 2.06 * math.cos(math.pi * j / 8), ys + 2.06 * math.sin(math.pi * j / 8)) for j in range(9)], -x + .02, 's9grn')
        for z in (zc - r, zc + r):
            b.box((x0 + x1) / 2, ys - .15, z, x1 - x0, .3, .16, 's9grn')
            for i in range(6): x = x0 + .1 + i * (x1 - x0 - .2) / 5; g = G(x, z) - 1320.5; b.bar((x, g - .2, z), (x, ys, z), .07, 's9grn', 4)
        w.box(.9, 3.7, ys + .1, ys + .75, -.1, .04, 's9grn'); w.text('29', 2.3, ys + .2, .45, .05, .06, 's9let', 'Times New Roman', 'bold', simp=.05); [b.lathe(x0 - .2, zc + g * 2.7, [(0, 1.2), (.22, 1.35), (.24, 1.5), (.0, 1.75)], 's9lmp', 6) for g in (-1, 1)]; [(b.lathe(x0 - .6, zc + g * 2.7, [(.34, -.5), (.34, .2), (.42, .3), (.42, .4), (0, .4)], C, 8), b.lathe(x0 - .6, zc + g * 2.7, [(0, .4), (.36, .6), (.4, .8), (.3, 1.05), (0, 1.15)], C, 8)) for g in (-1, 1)]

# ================================================================ O.C. Tanner, 15 South: the old Hansen Planetarium and City Library
mat('s9oc', hx('#e2dccb', .6), .75, 'plaster', 2., course=.62, block=1.3, joint=.014, js=.2, grime=.2); mat('s9ocp', hx('#e2dccb', .6), .75, 'plaster', 2., grime=.2); mat('s9ocr', hx('#a8705c', .5), .6, 'stone', 2., grime=.2); mat('s9ocd', hx('#3a2e26', .5), .5, 'wood', 1.6); mat('s9slt', hx('#4a4c50', .5), .8, 'slate', 2.)
TW = dict(frame=(.10, .085, .07), glass=(.15, .19, .21), mirror=.28, lit=.6, cool=.05, blinds=.1)
def tanner(b):
    far = b.lod; A, C = 's9oc', 's9ocp'; X0, X1, Z0, Z1 = -1504.9, -1488.4, -523.4, -497.6; H = 12.5; P = rect(X0, Z0, X1, Z1); XB, ZB0, ZB1 = -1509.5, -518.8, -503.4; TB = 9.3
    for q in b.walls(P): q.face(0, q.L, -2.6, H, 0, A); q.box(-.05, q.L + .05, 8.5, 9.0, 0, .22, C, always=True); q.box(-.1, q.L + .1, H - .8, H - .3, 0, .5, C, always=True); q.box(-.02, q.L + .02, -2.6, 1.2, 0, .14, C)
    b.hip(P, H - .5, 4.6, 7.9, 's9slt', 's9slt', 1.1); b.top(grow(P, 1.1), H - .5, C, down=True); w = Wd(b, Z0, Z1, X0); L = w.L
    for q, us in ((w, (2.3, L - 2.3)), (S(b, X0, X1, Z1), (2.8, 8.2, 13.6)), (N(b, X0, X1, Z0), (2.8, 8.2, 13.6)), (E(b, Z0, Z1, X1), (3., 8., 13., 18., 23.))):
        for u in us: aw(q, u, 2.0, 1.7, 3.0, .02, A, 1, 2, 3, None if far else C, .22, TW); one(q, u - .8, u + .8, 5.9, 7.7, .02, A, 2, 2, TW); one(q, u - .8, u + .8, 9.3, 11.3, .02, A, 2, 2, TW)
        if not far: m = round(q.L / 1.3); [q.prism((k + .5) * q.L / m, .22, [(0, H - 1.2), (.2, H - 1.15), (.42, H - .6), (0, H - .6)], C) for k in range(m)]
    # the bowed front: three doors, half columns, arched windows over them, balustrade with balls
    B = [(X0, ZB0), (XB + 1.2, ZB0), (XB, ZB0 + 1.2), (XB, ZB1 - 1.2), (XB + 1.2, ZB1), (X0, ZB1)]; b.top(B, TB, C); f = Wd(b, ZB0 + 1.2, ZB1 - 1.2, XB); M = f.L
    for q in b.walls(B):
        if q.n[0] > .5: continue
        q.face(0, q.L, -2.6, TB, 0, A); q.box(-.08, q.L + .08, 7.9, 8.3, 0, .3, C); q.box(-.12, q.L + .12, 8.8, 9.3, 0, .55, C, always=True); q.box(0, q.L, 10.05, 10.25, -.3, .05, C, always=True); q.box(0, q.L, 9.3, 9.45, -.3, .05, C)
        if not far: m = round(q.L / .42); [q.box((k + .5) * q.L / m - .08, (k + .5) * q.L / m + .08, 9.45, 10.05, -.2, -.06, C, bottom=False, top=0) for k in range(m)]
    cs = [M / 2 + d for d in (-4.1, 0, 4.1)]
    for u in cs: one(f, u - .95, u + .95, .25, 3.5, .06, C, 2, 1, dict(frame=(.05, .035, .025), glass=(.08, .07, .06), mirror=.15, lit=1., cool=0., blinds=0.), .3); aw(f, u, 4.5, 1.9, 3.0, .04, A, 1, 2, 2, None if far else C, .24, TW)
    for u in [M / 2 + d for d in (-6.1, -2.05, 2.05, 6.1)]:
        x, _, z = f.p(u, 0, .28); b.lathe(x, z, [(.55, .3), (.55, .55), (.44, .7), (.38, 7.1), (.42, 7.15), (.6, 7.6), (.6, 7.9)], C, 10)
        if not far: f.box(u - .6, u + .6, -.4, .35, 0, .95, C); b.lathe(*f.p(u, 0, -.12)[::2], [(.12, 10.25), (.3, 10.5), (.32, 10.7), (.2, 10.9), (0, 11.)], C, 8)
    # curved gable of the attic with its round-headed window
    k = 4 if far else 8; R = 3.1; c = L / 2; V = 12.4; g = [(c + R * math.cos(math.pi * i / k), V + 2.3 * math.sin(math.pi * i / k)) for i in range(k + 1)]; w.poly([(c - 4.2, 9.), (c + 4.2, 9.), (c + 4.2, V)] + g + [(c - 4.2, V)], .35, C); aw(w, c, 9.7, 2.1, 3.3, .38, C, 1, 2, 3, None if far else C, .3, TW)
    O = [(c + (x - c) * 1.12, V + (y - V) * 1.14) for x, y in g]; w.band(g, O, .7, C); [w.quad([(*O[i], .7), (*O[i + 1], .7), (*O[i + 1], -2.2), (*O[i], -2.2)], None, C) for i in range(k)]; [cheek(w, u, 9., V, 0, .35, e, C) for u, e in ((c - 4.2, -1), (c + 4.2, 1))]
    if not far:
        [aw(w, c + d, 9.5, 1.2, 1.9, .02, A, 1, 1, 2, C, .16, TW) for d in (-6.4, 6.4)]; [w.boss(c + d, 13.5, .5, .4, .36, .6, C, 6) for d in (-1.6, 1.6)]; w.boss(c, 14.7, .8, .7, .6, 1.0, C, 6); f.text('OC TANNER', M / 2, 3.72, .34, .06, .12, 's8gold', 'Georgia', 'bold', simp=.05)
        for i in range(6): f.box(M / 2 - 5.6 - .35 * i, M / 2 + 5.6 + .35 * i, -2.4, .3 - .3 * (i + 1) + .02, 0, .9 + .42 * i + .4, 's9ocr', bottom=False) if i else f.box(M / 2 - 5.6, M / 2 + 5.6, -2.4, .3, 0, 1.3, 's9ocr', bottom=False)
        for d in (-7.8, 7.8): x, _, z = f.p(M / 2 + d, 0, 3.6); y = G(x, z) - 1322.5; b.bar((x, y - .2, z), (x, y + 3.2, z), .06, 's7blk'); b.lathe(x, z, [(0, y + 3.2), (.26, y + 3.4), (.26, y + 3.65), (0, y + 3.85)], 's9lmp', 8)

LANDMARKS = [
    LM('plandome_row', 'Hotel Plandome, the Jackalope and the Newhouse Realty Building', (-1590., 346.), 1300.4, plandome_row, 265, [(-1554., 365.), (-1554., 352.), (-1554., 332.), (-1571., 377.), (-1600., 316.), (-1640., 316.)], 224526151, 1527740756, 227710678),
    LM('state_273_299s', "Arempa's and the International Bar row", (-1575., 286.), 1300.4, international, 250, [(-1554., 297.), (-1554., 286.), (-1554., 275.), (-1575., 302.)], 227710705),
    LM('on_top', 'On Top with the hen in the bucket, and the car deck behind it', (-1595., 262.), 1301.0, on_top, 265, [(-1554., 252.), (-1554., 268.), (-1616., 302.), (-1639., 270.)], 227710708, 227710703),
    LM('the_324', 'The 324, HF Sinclair', (-1590., 208.), 1304.1, the324, 250, [(-1554., 185.), (-1554., 210.), (-1554., 245.), (-1590., 169.), (-1620., 169.)], 224505514),
    LM('state_268s', '268 South State, Celtic Bank', (-1578., 100.), 1304.1, state268, 300, [(-1555., 72.), (-1555., 100.), (-1555., 128.), (-1580., 136.), (-1594., 136.)], 1305347831),
    LM('marriott_city_center', 'Salt Lake City Marriott City Center', (-1572., -12.), 1308.2, marriott, 265, [(-1552., -66.), (-1552., -20.), (-1552., 20.), (-1552., 42.), (-1575., 50.)], 223923170),
    LM('astra_tower', 'Astra Tower', (-1583., -136.), 1311.3, astra, 265, [(-1554., -160.), (-1554., -112.), (-1580., -105.), (-1604., -105.), (-1612., -140.)], 995054717, 1434208034, 1434208035, 1434208036),
    LM('state_150_158s', "Impact Hub, Jeanie's Smoke Shop and Pawn Brokers Exchange", (-1582., -181.), 1311.3, state150, 280, [(-1555., -192.), (-1555., -175.), (-1555., -167.)], 232903277, 232903276, 227685040),
    LM('state_132s', 'Old Orpheum Theatre, 132 South State', (-1590., -222.), 1311.3, orpheum, 300, [(-1554., -240.), (-1554., -222.), (-1554., -204.), (-1590., -246.)], 227685039),
    LM('federal_reserve', 'Federal Reserve Bank, 120 South State', (-1575., -286.), 1312.0, fedres, 280, [(-1555., -266.), (-1555., -290.), (-1555., -308.), (-1575., -313.)], 227685038),
    LM('state_70s', '70 South State', (-1585., -384.), 1317.8, state70, 260, [(-1555., -354.), (-1555., -385.), (-1555., -414.), (-1585., -348.), (-1609., -348.)], 33192198),
    LM('creek_pavilion', 'City Creek on State Street', (-1595., -492.), 1321.5, creek, 260, [(-1553., -479.), (-1553., -491.), (-1553., -506.)], 1281061866),
    LM('enbridge', 'Enbridge and Mountain America, 325 to 333 South State', (-1475., 257.), 1302.1, enbridge_macu, 265, [(-1520., 234.), (-1520., 256.), (-1520., 280.), (-1480., 289.), (-1440., 289.)], 172456540, 172456538),
    LM('brighton_bank', 'Brighton Bank, 311 South State', (-1505., 193.), 1302.3, brighton, 280, [(-1521., 176.), (-1521., 195.), (-1521., 210.), (-1505., 170.)], 595951852, 595951889),
    LM('broadway_centre', 'Broadway Centre', (-1479., 104.), 1303.8, broadway, 265, [(-1521., 78.), (-1521., 104.), (-1513., 127.), (-1490., 135.), (-1455., 131.)], 595951078),
    LM('the_aster', 'The Aster', (-1487., 45.), 1305.5, aster, 265, [(-1520., 20.), (-1520., 36.), (-1520., 46.), (-1520., 68.)], 1147771473, 1147771471),
    LM('maverik_base_camp', 'Maverik Base Camp', (-1502., -127.), 1310.2, maverik, 280, [(-1521., -142.), (-1521., -114.), (-1502., -105.), (-1483., -127.)], 595951347),
    LM('liberty_sky', 'Liberty Sky', (-1486., -179.), 1310.2, liberty, 265, [(-1520., -186.), (-1520., -171.), (-1485., -164.), (-1485., -208.)], 835836211),
    LM('bennett_federal', 'Wallace F. Bennett Federal Building', (-1442., -282.), 1313.5, bennett, 265, [(-1497., -300.), (-1497., -265.), (-1445., -257.), (-1445., -307.)], 595951312),
    LM('social_hall_museum', 'Social Hall Heritage Museum', (-1500., -447.), 1320.5, socialhall, 150, [(-1518., -452.), (-1518., -441.)], 172543268),
    LM('the_belvedere', 'The Belvedere', (-1493., -475.), 1320.5, belvedere, 265, [(-1521., -485.), (-1521., -476.), (-1521., -466.), (-1470., -456.)], 595951404),
    LM('oc_tanner', 'O.C. Tanner, 15 South State', (-1498., -510.), 1322.5, tanner, 300, [(-1514., -520.), (-1514., -502.), (-1498., -494.)], 595951391),
]
