# Old houses, small apartment blocks and churches between 500 East and 1300 East, one by one.
# Heights and outlines: 2023 lidar (about 1 m further south and east than the OpenStreetMap outlines), roofs also NAIP. Looks: the rows of tools/city/street_facts/east.json and the
# Wikimedia Commons photos named at each building, looked at in the browser. Y is metres above 1291 m. Faces no picture shows are plain walls on purpose.
import kit
from east_named import *
from trax import ftext
# one small set of trims and roofs for all of them
en('hw', '#e9e4d8', .75, grime=.2); en('hcr', '#ddd2b0', .8, grime=.2); en('hdk', '#40352f', .8); en('hgs', '#a8a59c', .9, 'concrete', 2.4); en('hrs', '#8a594d', layer='stone', tile=2.4); en('hch', '#7a4236', layer='brick', tile=1.2); en('hco', '#b9b4aa', .9, 'concrete', 2.4)
en('hrg', '#57585a', .92, 'slate', 2.4); en('hrb', '#77685b', .92, 'slate', 2.4); en('hrp', '#968d83', .92, 'slate', 2.4); en('hgg', '#4c5146', .75); en('hred', '#b52c34', .6); en('hro', '#6d2f28', .75)
def br(n, h, alt, var=.3, k=.76, g=.24): return mat('en' + n, calm(lin(h), k, g), .88, 'brick', 1.2, grime=.25, alt=calm(lin(alt), k, g), var=var)        # brick of these houses
HW, HC, HD, HS, RS, CH, CO = 'enhw', 'enhcr', 'enhdk', 'enhgs', 'enhrs', 'enhch', 'enhco'; RG, RB, RP, GG, RED_, RO = 'enhrg', 'enhrb', 'enhrp', 'enhgg', 'enhred', 'enhro'
WF, CF, DF = (.80, .78, .72), (.70, .64, .47), (.06, .05, .045)
def P1(w, h, px=1, py=2, frame=WF, **k): return win(w, h, px, py, k.pop('fw', .05), frame, k.pop('lit', .35), k.pop('mirror', .15), k.pop('glass', (.27, .31, .34)), **k)
def ho(u, y, w, h, m, px=1, py=2, frame=WF, arch=0, d=.12, **k): return Hole(u, y, w, h, arch, d, P1(w, h, px, py, frame, **k), m, None, None, None, 6)
def lint(w, hs, m, t=.28, g=.15, out=.04, s=True):
    """Flat stone lintels and sills."""
    if w.s.lod: return
    for h in hs:
        a, c = h.x - h.w / 2 - g, h.x + h.w / 2 + g; w.face(a, c, h.y + h.h, h.y + h.h + t, out, m) if not h.arch and t else None
        if s: w.box(a, c, h.y - .14, h.y, 0, .09, m, bottom=False)
def sash(w, L, m, g=.12, px=1, py=2, frame=WF, hood=0., **k):
    """Windows in wooden frames laid on a boarded or plastered wall. L: (centre, foot, width, height)."""
    for u, y, a, h in L:
        if not w.s.lod:
            w.box(u - a / 2 - g, u + a / 2 + g, y - g, y + h + g, 0, .05, m, bottom=False)
            if hood: w.box(u - a / 2 - g - .06, u + a / 2 + g + .06, y + h + g, y + h + g + .12, 0, hood, m)
        w.face(u - a / 2, u + a / 2, y, y + h, .06, 'dark', P1(a, h, px, py, frame, **k))
def hipr(b, R, y, T, top, m, trim, f=.22):
    """A hipped roof from the eave rectangle R up to the ridge or flat T, with its edge and its underside."""
    x0, z0, x1, z1 = R; a0, c0, a1, c1 = T
    for q, h in (([(x0, y, z0), (x1, y, z0), (a1, top, c0), (a0, top, c0)], (0, 1, -1)), ([(x0, y, z1), (x1, y, z1), (a1, top, c1), (a0, top, c1)], (0, 1, 1)), ([(x0, y, z0), (x0, y, z1), (a0, top, c1), (a0, top, c0)], (-1, 1, 0)), ([(x1, y, z0), (x1, y, z1), (a1, top, c1), (a1, top, c0)], (1, 1, 0))): skin(b, q if math.dist(q[2], q[3]) > .02 else q[:3], m, h)
    if a1 - a0 > .3 and c1 - c0 > .3: b.top(rect(*T), top, m)
    if f: [b.side(*R, d).face(0, (x1 - x0) if d in 'ns' else (z1 - z0), y - f, y, 0, trim) for d in 'nesw']; b.top(rect(*R), y - f, trim, down=True)
def gabr(b, R, y, top, al, m, trim, f=.22, ends='01', at=None):
    """A gable roof over R (its overhangs included), ridge along al, with raking boards at the ends named and an underside. at: where the ridge runs, if not in the middle."""
    x0, z0, x1, z1 = R if al == 'x' else (R[1], R[0], R[3], R[2]); c = at if at is not None else (z0 + z1) / 2; P = (lambda u, v, h: (u, h, v)) if al == 'x' else (lambda u, v, h: (v, h, u))
    for z, s in ((z0, -1), (z1, 1)):
        skin(b, [P(x0, z, y), P(x1, z, y), P(x1, c, top), P(x0, c, top)], m, P(0, s * .5, 1)); skin(b, [P(x0, z, y - f), P(x1, z, y - f), P(x1, z, y), P(x0, z, y)], trim, P(0, s, 0))
        if not b.lod: skin(b, [P(x0, z, y - f), P(x1, z, y - f), P(x1, c, top - f), P(x0, c, top - f)], trim, P(0, -s * .2, -1))
        for k, x, e in (('0', x0, -1), ('1', x1, 1)):
            if k in ends: skin(b, [P(x, z, y - f), P(x, c, top - f), P(x, c, top), P(x, z, y)], trim, P(e, 0, 0))
def gend(w, low, ye, yt, m, hs=(), uc=None, u0=0., u1=None, o=0.):
    """A gable wall with its windows."""
    u1 = u1 or w.L; r = [(u0, low), (u1, low), (u1, ye), (uc if uc is not None else (u0 + u1) / 2, yt), (u0, ye)]
    if w.s.lod or not hs: w.poly(r, o, m); panes(w, hs, o)
    else: pierced(w, r, hs, m, o)
def rl(b, a, c, y, h, m, step=.24, bw=.05):
    """A balustrade from a to c (x, z): rails and flat bars seen from both sides."""
    if b.lod: return
    w = b.wall(c, a); L = w.L; back = w.N(0, 0, -1); w.box(0, L, y + h - .07, y + h, -.04, .04, m); w.quad([(L, y + h - .07, -.04), (0, y + h - .07, -.04), (0, y + h, -.04), (L, y + h, -.04)], back, m); n = max(1, round(L / step))
    for k in range(n): u = L * (k + .5) / n; w.face(u - bw / 2, u + bw / 2, y, y + h - .07, 0, m); w.quad([(u + bw / 2, y, 0), (u - bw / 2, y, 0), (u - bw / 2, y + h - .07, 0), (u + bw / 2, y + h - .07, 0)], back, m)
def pst(b, x, z, y0, y1, r, m, n=8, cap=True):
    """A round column, or with n 4 a square post, with a plain foot and head."""
    if b.lod: b.bar((x, y0, z), (x, y1, z), r, m, 3); return
    if n == 4: b.box(x, y0, z, 2 * r, y1 - y0, 2 * r, m, 0)
    else: b.lathe(x, z, [(r, y0), (r * .86, y1)], m, n)
    if cap: b.box(x, y0, z, r * 2.6, .1, r * 2.6, m); b.box(x, y1 - .12, z, r * 2.7, .12, r * 2.7, m, 0, bottom=True)
def stairs(w, u0, u1, y0, y1, o, run, m, n=None):
    if w.s.lod: w.box(u0, u1, y0 - 1.6, (y0 + y1) / 2, o, o + run * .7, m, always=True); return
    n = n or max(2, round((y1 - y0) / .18)); [w.box(u0, u1, y0 - 1.6, y0 + (y1 - y0) * (k + 1) / n, o, o + run * (n - k) / n, m, bottom=False) for k in range(n)]
def chim(b, x, z, a, d, y0, y1, m=CH, cap=None):
    b.box(x, y0, z, a, y1 - y0, d, m)
    if not b.lod: b.box(x, y1 - .3, z, a + .16, .2, d + .16, cap or m, bottom=True)
NZ = dict(n=(0, -1), e=(1, 0), s=(0, 1), w=(-1, 0))
def dorm(b, d, x, z, a, y0, h, deep, m, trim, roof, kind='gable', rise=.6, ov=.2, wn=None, px=1, py=2, frame=WF):
    """A dormer: its front centred on (x, z) looking to d, a wide, h high, running `deep` back into the roof."""
    w = b.radial(x, z, *NZ[d], a / 2); t = y0 + h; w.box(0, a, y0, t, -deep, 0, m, top=0, bottom=False, always=True); ww, wh = wn or (a * .7, h * .75); sash(w, [(a / 2, y0 + (h - wh) * .5, ww, wh)], trim, .08, px, py, frame) if ww > .05 else None; p = w.p; N = w.N
    if kind == 'gable':
        c = a / 2; v = t - ov * rise / c; w.poly([(0, t), (a, t), (c, t + rise)], .0, m)
        for u, s in ((-ov, -1), (a + ov, 1)):
            skin(b, [p(u, v, ov), p(u, v, -deep), p(c, t + rise, -deep - rise), p(c, t + rise, ov)], roof, N(s * .4, 1, 0)); skin(b, [p(u, v - .14, ov), p(c, t + rise - .14, ov), p(c, t + rise, ov), p(u, v, ov)], trim, N())
            if not b.lod: skin(b, [p(u, v - .14, ov), p(u, v - .14, -deep), p(c, t + rise - .14, -deep), p(c, t + rise - .14, ov)], trim, N(-s * .4, -1, 0))
    elif kind == 'flat': w.box(-ov, a + ov, t, t + .18, -deep - .4, ov, trim, roof, always=True)
    else:
        q = [p(-ov, t, ov), p(a + ov, t, ov), p(a + ov, t, -deep), p(-ov, t, -deep)]; r0, r1 = p(a / 2, t + rise, -a / 2), p(a / 2, t + rise, -deep - rise); skin(b, [q[0], q[1], r0], roof, N(0, 1, 1)); skin(b, [q[0], q[3], r1, r0], roof, N(-1, 1, 0)); skin(b, [q[1], q[2], r1, r0], roof, N(1, 1, 0)); w.box(-ov, a + ov, t - .12, t, -deep, ov, trim, 0)
def segs(w, pts):
    """The faces of a bay whose outline runs from left to right through (u, o)."""
    Q = [w.p(u, 0, o) for u, o in pts]; return [w.s.wall((q[0], q[2]), (p[0], p[2])) for p, q in zip(Q, Q[1:])]
def lid(w, pts, y, rise, m, trim, ov=.15):
    """The small roof of a bay, leaning against the wall."""
    b = w.s; n = len(pts); c = (pts[0][0] + pts[-1][0]) / 2; lo = .02; O = [(u + (ov if u > c else -ov) * (1 if abs(u - c) > .1 else 0), o + (ov if o > .01 else lo)) for u, o in pts]; T = [((u - c) * .82 + c, lo) for u, o in pts]
    for i in range(n - 1): q = [w.p(O[i][0], y, O[i][1]), w.p(O[i + 1][0], y, O[i + 1][1]), w.p(T[i + 1][0], y + rise, lo), w.p(T[i][0], y + rise, lo)]; d = (O[i][1] - O[i + 1][1], O[i + 1][0] - O[i][0]); h = w.N(d[0], .6, d[1] + .01); skin(b, q, m, h); skin(b, [w.p(O[i][0], y - .16, O[i][1]), w.p(O[i + 1][0], y - .16, O[i + 1][1]), q[1], q[0]], trim, w.N(d[0], 0, d[1] + .01))
    if not b.lod: v = [w.p(u, y - .16, o) for u, o in O]; b.top([(p[0], p[2]) for p in v], y - .16, trim, down=True)
def awning(w, u, a, y, m, h=.85, out=.75):
    q = [(u - a / 2, y - h, out), (u + a / 2, y - h, out), (u + a / 2, y, .03), (u - a / 2, y, .03)]; w.quad(q, w.N(0, out, h), m)
    if not w.s.lod: w.quad(q[::-1], w.N(0, -out, -h), m)
def shade(w, u0, u1, y0, y1, o=.02): w.face(u0, u1, y0, y1, o, 'dark')
# ---------------------------------------------------------------- former Fire Station No. 8, 258 South 1300 East (way/133337037: "Firestation No. 8 Salt Lake City Utah.JPG", Stephaniet, CC BY-SA 3.0, 2013; the restaurant's lettering is of that date)
br('hfire', '#96573f', '#7d4636', .35); en('hfroof', '#aca398', .92, 'slate', 2.)
def fire(b):
    b.m = B = 'enhfire'; b.small = .4; R = 'enhfroof'; x0, x1, z0, z1, zr, low, rd = 1306.6, 1329.8, 70.9, 84.9, 77.35, 103., 118.4; y = lambda z: rd - .9375 * (z - zr); ES, EN = 110.9, 111.3; FR = (.42, .06, .06)
    skin(b, [(x0 - .2, ES, 85.35), (x1 + .15, ES, 85.35), (x1 + .15, rd, zr), (x0 - .2, rd, zr)], R, (0, 1, 1)); skin(b, [(x0 - .2, EN, 70.5), (x1 + .15, EN, 70.5), (x1 + .15, rd, zr), (x0 - .2, rd, zr)], R, (0, 1, -1))
    for z, e, s in ((85.35, ES, 1), (70.5, EN, -1)): skin(b, [(x0 - .2, e - .22, z), (1331.4 if s > 0 else x1, e - .22, z), (1331.4 if s > 0 else x1, e, z), (x0 - .2, e, z)], GG, (0, 0, s)); skin(b, [(x0, e - .22, z), (x1, e - .22, z), (x1, e - .22, z - s * .5), (x0, e - .22, z - s * .5)], GG, (0, -1, 0))
    # east front, main gable: louvre, a wide window half hidden by the tree, two former engine openings with red small-paned doors
    w = b.side(x0, z0, x1, z1, 'e'); r = [(0, low), (14., low), (14., 111.5), (7.55, 118.2), (0, 111.1)]; hs = [Hole(7.55, 115.4, .65, 1.2, 1, .12, None, B, None, None, GG, 6), ho(8.6, 113.1, 3.4, 1.3, B, 4, 2, DF), Hole(9.4, 107.6, 2.2, 3.2, 2, .25, P1(2.2, 3.2, 4, 5, FR, fw=.09, lit=.6), B, (.22, .05), None, None, 6), Hole(12.3, 107.6, 2.2, 3.2, 2, .25, P1(2.2, 3.2, 4, 5, FR, fw=.09, lit=.6), B, (.22, .05), None, None, 6)]
    if b.lod: w.poly(r, 0, B); panes(w, hs[1:])
    else: pierced(w, r, hs, B, 0., GG)
    for p, q in (((14.4, 111.1), (7.55, 118.4)), ((7.55, 118.4), (0, 111.2))): w.quad([(p[0], p[1] - .3, .16), (q[0], q[1] - .3, .16), (q[0], q[1], .16), (p[0], p[1], .16)] if q[0] > p[0] else [(q[0], q[1] - .3, .16), (p[0], p[1] - .3, .16), (p[0], p[1], .16), (q[0], q[1], .16)], w.N(), GG)
    # the lower gable before it, flush with the south wall
    f = (x1 - .6, 77.3, 1331.4, z1); w = b.side(*f, 'e'); hs = [Hole(2.1, 108.3, 2.0, 2.45, 1, .2, P1(2., 2.45, 1, 1, (.16, .18, .15), fw=.08, lit=.7), B, (.28, .06), None, None, 8), Hole(5.35, 107.6, 1.7, 3.1, 1, .3, P1(1.7, 3.1, 1, 1, FR, fw=.14, lit=.8), B, (.28, .06), None, None, 8), Hole(3.8, 112.45, .6, 1.1, 1, .12, None, B, None, None, GG, 6)]
    if b.lod: gend(w, low, 111.1, 114.5, B, hs[:2])
    else: pierced(w, [(0, low), (7.6, low), (7.6, 111.1), (3.8, 114.5), (0, 111.1)], hs, B, 0., GG)
    F(b.side(*f, 'n'), B, low, 111.1); F(b.side(*f, 's'), B, low, 111.); gabr(b, (x1 - 2.4, 76.85, 1331.6, 85.35), 110.9, 114.75, 'x', R, GG, .24, '1')
    w.box(0, .32, 107., 110.7, 0, .05, GG)
    if not b.lod: [w.face(.32, .5, 107.2 + k * .8, 107.6 + k * .8, .05, GG) for k in range(5)]
    ftext(w, 'MARKET STREET', 3.8, 111.42, .44, .08, RED_, 'DejaVu Serif'); ftext(w, 'Fresh Fish', 3.6, 111.05, .27, .05, HW, 'DejaVu Sans', 'normal'); w.box(0, 7.6, 107., 107.55, 0, 1.2, CO, bottom=False)
    # south side: narrow windows, single and in pairs, with sloping red awnings
    w = b.side(x0, z0, x1, z1, 's'); L = w.L; us = [2.4, 4.8] + [k + e for k in (7.2, 10.4, 13.6, 16.8, 20.) for e in (-.55, .55)]; hs = [ho(L - u, 108.2, .72, 2.1, B, 2, 4, (.18, .2, .17)) for u in us]; wall(w, 0, L, low, ES, hs, B); lint(w, hs, B, 0); [awning(w, h.x, .95, 109.75, RED_) for i, h in enumerate(hs) if i != 1]; w.box(0, L, low, 107.3, 0, .12, CO)
    F(b.side(x0, z0, x1, z1, 'n'), B, low, EN); b.side(x0, z0, x1, z1, 'w').poly([(0, low), (14., low), (14., 111.2), (zr - z0, 118.2), (0, 111.4)], 0, B)
    for a in (1321.6, 1311.2):                                                                                     # the two long slit dormers
        c, z = a + 6., 83.7; h = y(z); w = b.wall((c, z), (a, z)); w.box(0, 6., h - .1, h + .5, -.55, 0, GG, R); w.face(.1, 5.9, h + .06, h + .42, .02, 'dark', P1(1.45, .36, 1, 1, (.16, .18, .15), fw=.12), 4, 1)
# ---------------------------------------------------------------- Cluff Apartments, 1270 to 1280 East 200 South (way/133337028: "Cluff Apartments.jpg", Stephaniet, CC BY-SA 3.0, 2013; PaJEfsMMPRY 3760 s)
br('hcluff', '#84433b', '#74392f', .25); br('hcpier', '#5f3a33', '#54322c')
def stack(b, w, u0, u1, out, Y, top, low, brick, pier, trim, col, rail, step=.3, rs=.13, bw=.03):
    """Three storeys of porches in front of a wall: brick piers with two columns at the foot, pairs of columns above. Y: the three floors, top: the upper beam's top."""
    w.box(u0, u1, low, Y[0], 0, out, brick, trim, bottom=False, always=True); m = (u0 + u1) / 2; H = Y[1:] + [top]
    for k, (y, t) in enumerate(zip(Y, H)):
        w.box(u0 - .06, u1 + .06, t - .5, t, 0, out + .06, trim, always=True); w.face(m - 1.15, m + 1.15, y + .03, y + 2.25, .03, 'dark', P1(2.3, 2.2, 3, 1, (.5, .47, .42), lit=.5))
        q = lambda u, o: (lambda p: (p[0], p[2]))(w.p(u, 0, o))
        if k == 0: [w.box(a, a + .5, y, t - .5, out - .5, out, pier, 0, False, always=True) for a in (u0, u1 - .5)]; [pst(b, *q(u, out - .25), y, t - .5, rs, col, 6) for u in ((u0 + .85, u1 - .85) if not b.lod else ())]
        else: [pst(b, *q(u, out - .2), y, t - .5, rs, col, 6, False) for u in ((u0 + .2, u0 + .62, u1 - .62, u1 - .2) if not b.lod else (u0 + .3, u1 - .3))]; [pst(b, *q(u, .2), y, t - .5, rs, col, 6, False) for u in ((u0 + .2, u1 - .2) if not b.lod else ())]
        rl(b, q(u0 + .5, out - .15), q(u1 - .5, out - .15), y, .85, rail, step, bw); rl(b, q(u0 + .12, .3), q(u0 + .12, out - .3), y, .85, rail, step, bw); rl(b, q(u1 - .12, out - .3), q(u1 - .12, .3), y, .85, rail, step, bw)
def cluff(b):
    b.m = B = 'enhcluff'; b.small = .45; x0, x1, z0, low = 1307.3, 1337.6, -66.1, 103.; Y, top = [108.35, 111.7, 114.8], 117.75; R = 118.15
    P = cw([(x0, z0), (x1, z0), (x1, -51.6), (1330.6, -51.6), (1330.6, -55.2), (1313.4, -55.2), (1313.4, -51.6), (x0, -51.6)])
    w = b.wall(*[q for q in zip(P, P[1:] + P[:1]) if abs(q[0][1] - z0) < .01 and abs(q[1][1] - z0) < .01][0]); L = w.L; u = lambda x: x1 - x; g = lambda x, dy=0., h=1.55: [ho(u(x), y + .85 + dy, 1., h, B) for y in Y]
    # single windows in the narrow gaps and at the ends, two rows in the middle gap: one of them lights the stairs, half a storey off, over the entrance
    hs = g(1315.5) + g(1331.) + g(1324.4) + [ho(u(1322.), y + 2.35, 1., 1.4, B) for y in Y[:2]]; dr = Hole(u(1322.), 107.4, 1.3, 2.5, 0, .3, P1(1.3, 2.5, 1, 1, DF, lit=.8), HC); wall(w, 0, L, low, R, hs + [dr], B); lint(w, hs + [dr], HC, .32, .18); stairs(w, u(1322.) - .8, u(1322.) + .8, 107.1, 107.4, 0, .7, CO, 2)
    [stack(b, w, u(c), u(a), 2., Y, top, low, B, 'enhcpier', HC, HC, 'dark') for a, c in ((1309.9, 1314.1), (1316.8, 1320.7), (1325.4, 1329.4), (1332.1, 1336.))]
    [F(v, B, low, R) for v in b.walls(P) if not (abs(v.n[1] + 1) < .01 and v.L > 20)]; b.top(P, R, 'roofwhite')
    w.box(0, L, 117.45, 118.0, 0, .1, HC); w.box(-.35, L + .35, 118.0, 118.45, -.3, .5, HC, always=True); [w.box(u(c) - .3, u(a) + .3, 117.75, 118.4, .5, 2.4, HC, 'roofwhite', always=True) for a, c in ((1309.9, 1314.1), (1316.8, 1320.7), (1325.4, 1329.4), (1332.1, 1336.))]
    [b.extrude(rect(a, -55.2, c, -52.2), low, 115.9, B, 'roofwhite') for a, c in ((1314.8, 1318.8), (1325.8, 1329.2))]         # two blocks in the court at the back, lidar only
# ---------------------------------------------------------------- James G. McAllister House, 306 South Douglas Street (way/504916049: "James G. McAllister House.jpg", Stephaniet, and "James McAllister House.jpg", thwtgd, CC BY-SA 3.0, 2013)
en('hmca', '#91503e', course=.09, block=.4, joint=.016, js=.8, alt=lin('#804433'), var=.3); en('hplast', '#d9cf9f', .9, 'plaster', 3., grime=.2)
def mcallister(b):
    b.m = B = 'enhmca'; b.small = .4; x0, x1, z0, z1, low = 1215.9, 1224.1, 178.9, 192.3, 99.; bd, ev, rd = 105.75, 107.8, 110.1; K = (.30, .06, .05)
    w = b.side(x0, z0, x1, z1, 'e'); L = w.L; hs = [ho(1.75, 103.7, 2.1, 1.3, B, 2, 1, K), ho(9.9, 103.6, 3.0, 1.75, B, 2, 1, K)]; wall(w, 0, L, low, bd, hs, B); [w.box(h.x - h.w / 2 - .3, h.x + h.w / 2 + .3, h.y - .2, h.y, 0, .14, HS) for h in hs]; w.box(-.05, L + .05, bd - .12, bd + .06, -.1, .08, HS)
    w.face(0, L, bd, ev, 0, 'enhplast'); W2 = ((2.2, 1.9, 3), (6.0, 1.7, 2), (11.0, 3.3, 5))
    for u, a, n in W2: w.box(u - a / 2 - .1, u + a / 2 + .1, bd + .1, ev - .2, 0, .06, RO, bottom=False); w.face(u - a / 2, u + a / 2, bd + .2, ev - .32, .08, 'dark', P1(a, 1.5, n, 1, K, fw=.1))
    if not b.lod:
        for a, c in ((3.35, 4.95), (7.05, 9.15)): [w.face(*q, .03, RO) for q in ((a, c, bd + .28, bd + .36), (a, c, ev - .48, ev - .4), (a, a + .08, bd + .28, ev - .4), (c - .08, c, bd + .28, ev - .4))]
        w.box(6., 6.9, bd + .25, bd + .75, .08, .4, HW)                                                              # the air conditioner over the porch
    w.box(-.05, L + .05, low, 102.6, 0, .06, CO)
    for d in 'nws': v = b.side(x0, z0, x1, z1, d); F(v, B, low, bd); v.face(0, v.L, bd, ev, 0, 'enhplast')
    hipr(b, (x0 - .8, z0 - .8, x1 + .8, z1 + .8), ev, (1220., 183., 1220., 188.2), rd, RG, RO, .28)
    # porch: square brick piers with flared caps, red lattice at both sides of the opening, its own hipped roof; three steps
    a, c, o = 3.7, 8.1, 2.3; F0 = 102.95; w.box(a, c, low, F0, 0, o, CO, bottom=False, always=True); w.face(5.3, 6.5, F0, F0 + 2.15, .03, 'dark', P1(1.2, 2.1, 1, 1, K, lit=.7))
    for u in (a, c - .7): w.box(u, u + .7, F0, 104.75, o - .75, o, B, bottom=False, always=True); w.box(u - .1, u + .8, 104.75, 105.0, o - .85, o + .1, HC, always=True)
    if not b.lod:
        for u in (a + .85, c - 1.85): [w.face(u + k * .25, u + k * .25 + .05, F0, 104.95, o - .3, RO) for k in range(5)]; [w.face(u, u + 1.05, F0 + .25 + k * .35, F0 + .3 + k * .35, o - .29, RO) for k in range(6)]
    q = w.p(a - .6, 0, 0), w.p(c + .6, 0, o + .6); hipr(b, (x1 - .1, min(q[0][2], q[1][2]), q[1][0], max(q[0][2], q[1][2])), 105.2, (x1 - .1, z1 - 6.9, x1 + 1.1, z1 - 4.9), 106.35, RG, RO, .2); stairs(w, c - 2.2, c - .8, 102.2, F0, o, .9, CO, 3)
    # sun room at the north end
    s = (1216.2, 175.9, 1223.6, 178.9); top = 104.95
    for d in 'new': v = b.side(*s, d); F(v, B, low, 103.55); v.box(-.04, v.L + .04, 103.5, 103.62, 0, .07, HS); v.face(0, v.L, 103.55, top, 0, RO)
    v = b.side(*s, 'e'); v.face(.25, 2.75, 103.7, top - .12, .04, 'dark', P1(2.5, 1.2, 4, 1, K, fw=.12)); v = b.side(*s, 'n'); v.face(.15, .95, 103.7, top - .12, .04, 'dark', P1(.8, 1.2, 1, 1, K, fw=.12)); hipr(b, (1215.6, 175.4, 1224.2, 179.), top, (1217.8, 178.2, 1222., 179.), 105.85, RG, RO, .2)
# ---------------------------------------------------------------- Charles Baldwin House, 229 South 1200 East (way/504077479: "Charles Baldwin House.jpg", Stephaniet, CC BY-SA 3.0, 2013)
br('hbald', '#96604f', '#80503f', .3, .95, .1); en('hshin', '#b3a99f', .92, 'slate', 1.2); en('horg', '#a8703c', .55)
def baldwin(b):
    b.m = B = 'enhbald'; b.small = .35; S, D = 'enhshin', HD; low, F1, F2, ev = 94.4, 98.15, 101.25, 104.; x0, x1, z0, z1 = 1145.2, 1156.4, -4.1, 6.1; mid = -.7; T = (.10, .07, .07)
    hipr(b, (1146., z0 - .3, 1156.8, z1 + .3), ev, (1150.2, .9, 1152., .9), 108.7, RB, D, 0); gabr(b, (1150., z0 - .5, 1156.9, z1 + .1), 103.9, 107.3, 'z', RB, D, .2, '01')
    [F(b.side(x0, z0, x1, z1, d), B, low, ev) for d in 'nse']; [b.side(x0, z0, x1, z1, d).poly([(a, ev - .1), (c, ev - .1), ((a + c) / 2, 107.1)], .02, S) for d, a, c in (('n', 0., 6.4), ('s', 4.8, 11.2))]
    # west front, right part: arched window of rough stone with coloured glass, two tall sashes, the wide shingled gable with a pair of small lights
    w = b.side(x0, mid, x1, z1, 'w'); L = w.L; G = Hole(3.1, 98.6, 2.3, 2.25, 2, .2, P1(2.3, 2.25, 1, 1, (.26, .10, .07), fw=.12), B, (.42, .06), None, None, 6); hs = [ho(1.7, 101.7, 1.0, 1.75, B, 1, 2, T), ho(4.5, 101.7, 1.0, 1.75, B, 1, 2, T)]
    if b.lod: wall(w, 0, L, low, ev, [G] + hs, B)
    else: w.holes(0, L, low, ev, [G] + hs, B, 0., 'enhgs'); w.face(2.0, 4.2, 100.25, 100.33, -.14, (D))
    lint(w, hs, HS, .3); w.box(0, L, low, 98.1, 0, .1, RS); gabr(b, (x0 - .5, mid - .1, 1150., z1 + .3), 103.95, 106.55, 'x', RB, D, .24, '0'); w.poly([(0, 103.9), (L, 103.9), (L / 2 + .1, 106.35)], .03, S); sash(w, [(2.95, 104.3, .6, .7), (3.75, 104.3, .6, .7)], D, .08, 1, 1, (.25, .08, .08))
    # left part: the two-storey porch
    X, c = 1144.4, (z0 + mid) / 2; b.side(1147.2, z0, x1, mid, 'w').face(0, 3.4, low, ev, 0, B); b.side(x0, mid, x1, z1, 'n').face(L * 0 + x1 - 1147.2, x1 - x0, F1, ev, 0, B); w = b.side(X, z0, 1147.2, mid, 'w'); L = w.L; b.extrude(rect(X, z0, 1147.2, mid), low, F1, D, D)
    r = b.side(1147.2, z0, x1, mid, 'w'); r.box(1.55, 3.1, F1, F1 + 2.5, 0, .06, 'enhorg', always=True); r.face(1.75, 2.9, F1 + 1.2, F1 + 1.9, .08, 'dark', P1(1.15, .7, 2, 1, (.4, .24, .11), fw=.25)); r.face(1.65, 3., F1 + 2.1, F1 + 2.42, .08, 'dark'); sash(r, [(1.7, F2 + .5, 1., 1.5)], D, .08, 1, 2, T)
    for u in (.12, 1.5, 3.28): p = w.p(u, 0, -.12); pst(b, p[0], p[2], F1, 100.75, .08, D, 6)
    q = lambda u, o=-.12: (lambda p: (p[0], p[2]))(w.p(u, 0, o)); rl(b, q(.1), q(1.45), F1 + .05, .8, D, .16); rl(b, (1147.1, z0 + .1), (X + .2, z0 + .1), F1 + .05, .8, D, .16)
    w.box(0, L, 100.4, 100.75, -.2, -.05, D, always=True); w.box(0, L, F2, 102.15, -.16, 0, S, D, always=True)                     # spindle frieze and the shingled parapet
    [v.quad([(-.1, 100.75, .55), (v.L + .1, 100.75, .55), (v.L, F2 + .1, 0), (0, F2 + .1, 0)], v.N(0, .5, .5), S) for v in (w,)]; skin(b, [(X - .55, 100.75, z0 - .5), (1147.2, 100.75, z0 - .5), (1147.2, F2 + .1, z0), (X, F2 + .1, z0)], S, (0, 1, -1)); b.top(rect(X - .55, z0 - .5, 1147.2, mid), 100.74, D, down=True)
    p = [(1.35, 100.75), (3.35, 100.75), (2.35, 101.7)]; w.poly(p, .62, D); [skin(b, [w.p(u, 100.72, .72), w.p(2.35, 101.8, .72), w.p(2.35, 101.8, 0), w.p(u, 100.72, 0)], S, w.N(e, 1, 0)) for u, e in ((1.2, -1), (3.5, 1))]
    if not b.lod: w.face(.02, 3.38, F1 - .8, F1 - .12, .02, D); [w.boss(2.35 + .5 * math.cos(a), 100.8 + .5 * math.sin(a), .07, .3, .62, .68, S, 4, a) for a in (.4, .98, 1.57, 2.16, 2.74)]
    b.side(X, z0, 1147.2, mid, 'n').box(.0, 2.8, F2, 102.15, -.16, 0, S, D, always=True)
    for u in (.12, 3.28): p = w.p(u, 0, -.12); pst(b, p[0], p[2], 102.15, 103.9, .08, D, 6)
    if b.lod: w.box(0, L, 103.5, 103.9, -.2, 0, D, always=True)
    else: w.poly([(0, 103.0), (.25, 103.0), (.25, 103.35), (.9, 103.62), (2.5, 103.62), (3.15, 103.35), (3.15, 103.0), (3.4, 103.0), (3.4, 103.95), (0, 103.95)], -.05, D)
    gabr(b, (X - .4, z0 - .4, 1150., mid + .3), 103.95, 105.95, 'x', RB, D, .24, '0'); w.poly([(0, 103.9), (L, 103.9), (L / 2, 105.75)], 0, S); sash(w, [(L / 2, 104.35, .35, .8)], D, .06, 1, 1, T); stairs(w, 1.5, 3.2, 97.2, F1, 0, 1.4, HD, 5)
    chim(b, 1152.8, .9, .7, .7, 107., 109.6); E = (1156.4, -2.5, 1161.2, 4.3); [F(b.side(*E, d), B, low, 102.9) for d in 'ns']; gend(b.side(*E, 'e'), low, 102.9, 105.2, B); gabr(b, (1156., -2.8, 1161.4, 4.6), 102.8, 105.35, 'x', RB, D, .2, '1')
# ---------------------------------------------------------------- William A. Nelden House, 1172 East 100 South (way/573002433: "William A. Nelden House 1172 East 100 South Salt Lake City Utah USA.jpg", Jonathan Mauer, CC BY-SA 3.0, 2012, from the north-west)
en('hyel', '#d6b468', .85, course=.13, block=5., joint=.014, js=.7, grime=.35)
def nelden(b):
    b.m = B = 'enhyel'; b.small = .35; W = HW; low, F1, F2, ev, tp = 81.8, 85.35, 89.55, 93.15, 97.35; x0, x1, z0, z1 = 1078.1, 1093.5, -302.9, -290.7; Rr = (x0 - .55, z0 - .6, x1 + .55, z1 + .55); T = (1081.8, -297.4, 1088.6, -294.9); SW = dict(px=1, py=2)
    hipr(b, Rr, ev, T, tp, RP, W, .35); D = (x0, z0, x1, z1)
    for d in 'nesw':
        w = b.side(*D, d); L = w.L; F(w, B, low, ev); w.box(0, L, ev - .95, ev - .35, 0, .08, W, bottom=False)
        if not b.lod: [w.box(a, a + .5, F1 - .3, ev - .9, 0, .07, W, bottom=False) for a in (0, L - .5)]; n = round(L / .75); [w.box(L * (k + .5) / n - .1, L * (k + .5) / n + .1, ev - .62, ev - .36, .08, .6, W) for k in range(n)]
        w.box(-.05, L + .05, low, F1 - .3, 0, .06, HS)
    P_ = lambda a, h: dict(px=1, py=2)
    w = b.side(*D, 'n'); u = lambda x: x1 - x; sash(w, [(u(1079.6), F2 + .75, 1.05, 2.0), (u(1092.), F2 + .75, 1.05, 2.0), (u(1085.1), F2 + .75, .95, 1.9), (u(1086.4), F2 + .75, .95, 1.9), (u(1082.3), F2 + .75, .95, 1.9), (u(1079.6), F1 + .75, 1.1, 2.2), (u(1082.6), F1 + .6, 1.1, 2.3), (u(1089.), F1 + .6, 1.1, 2.3)], W, .14, hood=.12); w.face(u(1086.6), u(1085.), F1 + .02, F1 + 2.6, .04, 'dark', P1(1.6, 2.6, 2, 1, WF, fw=.14, lit=.6))
    w = b.side(*D, 'w'); sash(w, [(1.3, F2 + .75, 1.1, 2.0), (1.3, F1 + .5, 1.1, 2.1), (5.3, F2 + .75, 1., 1.9), (9.4, F2 + .75, .95, 1.6), (5.4, F1 + .5, 1., 2.1), (9.6, F1 + .5, 1., 2.0)], W, .14, hood=.12); w.face(7.0, 8.0, F1, F1 + 2.4, .04, 'dark', P1(1., 2.4, 1, 1, WF, fw=.14))
    # the north porch, straight at its ends and bowed in the middle
    zf, cx = -305.1, 1085.9; n = 8 if not b.lod else 4; arc = [(cx + 3. * math.cos(math.pi * k / n), zf - 1.85 * math.sin(math.pi * k / n)) for k in range(n + 1)]; Q = cw([(1080.6, z0), (1080.6, zf)] + arc[::-1] + [(1091.2, zf), (1091.2, z0)]); b.extrude(Q, low, F1, W, HS); C = grow(Q, .25); b.extrude(C, 88.7, 89.3, W, HS); b.top(C, 88.7, W, down=True)
    cols = [(1080.8, zf + .15), (1080.8, z0 - .3), (1091., zf + .15), (1091., z0 - .3)] + [(cx + 2.8 * math.cos(a), zf - 1.65 * math.sin(a)) for a in ((0, .7, 1.25, 1.9, 2.45, math.pi) if not b.lod else (.6, 2.5))]; [pst(b, x, z, F1, 88.7, .17, W) for x, z in cols]
    if not b.lod:
        ed = [q for q in zip(Q, Q[1:] + Q[:1]) if not (abs(q[0][1] - z0) < .01 and abs(q[1][1] - z0) < .01)]; [rl(b, q, p, 89.3, .85, W, .22, .07) for p, q in ed]; [rl(b, q, p, F1, .8, W, .24, .07) for i, (p, q) in enumerate(ed) if not (abs((p[0] + q[0]) / 2 - cx) < .8 and p[1] < zf)]
        for x, z in ((1080.6, zf), (1091.2, zf), (cx - 3., zf), (cx + 3., zf), (cx, zf - 1.85)): b.box(x, 89.3, z, .26, 1.05, .26, W); b.lathe(x, z, [(.06, 90.35), (.15, 90.55), (.12, 90.7), (0, 90.85)], W, 6)
    # the square porches at the west and, by the outline and the lidar, at the east
    for a, c, za, zc, s in ((1075.3, x0, -298.6, -293.3, -1), (x1, 1095.7, -298.6, -292., 1)):
        q = rect(a, za, c, zc); b.extrude(q, low, F1 - .3, W, HS); k = grow(q, .18); b.extrude(k, 88.55, 89.2, W, HS); b.top(k, 88.55, W, down=True); xo = a + .2 if s < 0 else c - .2; [pst(b, xo, z, F1 - .3, 88.55, .15, W) for z in ((za + .2, zc - .2) if b.lod or s > 0 else (za + .2, za + 1.9, zc - 1.9, zc - .2))]
        xe = a if s < 0 else c; rl(b, (xe, za), (xe, zc), 89.2, .85, W, .22, .07); [rl(b, (xe, z), (x0 if s < 0 else x1, z), 89.2, .85, W, .22, .07) for z in (za, zc)]
    # flat top with its balustrade, dormers with yellow cheeks, the tall chimney
    q = [(T[0], T[1]), (T[2], T[1]), (T[2], T[3]), (T[0], T[3])]; [rl(b, a, c, tp, .8, W, .25, .07) for a, c in zip(q, q[1:] + q[:1])]; rl(b, (1084., -302.9), (1087.6, -302.9), 93.6, .75, W, .25, .07)
    for d, x, z, deep in (('n', 1083., -302.7, 2.6), ('n', 1088.6, -302.7, 2.6), ('w', 1078.3, -298.2, 2.6), ('e', 1093.3, -297., 2.6)): dorm(b, d, x, z, 1.5, 93.7, 2.1, deep, B, W, RP, 'gable', .75, .15, (.8, 1.4), 2, 3)
    chim(b, 1086.2, -290.5, 1.1, 1.0, 93., 98.2)
    if not b.lod: b.box(1086.2, 97.5, -290.5, 1.5, .7, 1.4, CH, bottom=True)
    E = (1083.7, z1, 1091.1, -285.9); [F(b.side(*E, d), B, low, 92.2) for d in 'esw']; hipr(b, (1083.2, z1 - .5, 1091.6, -285.4), 92.2, (1087., z1 - .5, 1087.8, -289.2), 94.5, RP, W, .25); b.extrude(rect(1091.1, z1, 1093.6, -286.), low, 89.6, W, HS)
# ---------------------------------------------------------------- Almon A. Covey House, 1211 East 100 South (way/573002341: "Almon A. Covey House 1211 East 100 South Salt Lake City Utah USA.jpg", Jonathan Mauer, CC BY-SA 3.0, 2012)
br('hacov', '#8a5a44', '#6f4636', .4); en('hastu', '#a89a78', .9, 'plaster', 3.); en('hred2', '#a35f4e', .85)
def acovey(b):
    b.m = B = 'enhacov'; b.small = .35; low, F1, F2, ev, rd = 88.6, 92.45, 95.15, 98., 101.1; x0, x1, z0, z1 = 1183.5, 1197.6, -377.5, -362.6; C, S2 = HC, 'enhred2'; zf = -359.7
    b.extrude(rect(x0 - .3, -377.9, x1 + .1, -374.), 97.95, 98.3, C, RB); hipr(b, (x0 - 1.15, -374.6, x1 + 1.05, -360.9), ev, (1190.2, -370.4, 1191., -368.6), rd, RB, C, .2)
    for d in 'new': F(b.side(x0, z0, x1, z1, d), B, low, ev)
    w = b.side(x0, z0, x1, z1, 's'); L = w.L; hs = [ho(2.6, F1 + .7, 2.6, 1.5, B, 1, 2, CF, fw=.1), ho(11.5, F1 + .7, 2.6, 1.5, B, 1, 2, CF, fw=.1), Hole(7.05, F1, 1.5, 2.2, 0, .2, P1(1.5, 2.2, 2, 1, (.1, .05, .04), fw=.16, lit=.6), B)]; wall(w, 0, L, low, F2, hs, B); w.face(0, L, F2, ev, 0, 'enhastu')
    for u, a, n in ((2.6, 3.6, 3), (7.05, 2.9, 5), (11.5, 3.6, 3)): w.box(u - a / 2 - .12, u + a / 2 + .12, F2 + .35, ev - .25, 0, .06, C, bottom=False); w.face(u - a / 2, u + a / 2, F2 + .45, ev - .5, .08, 'dark', P1(a, 1.8, n, 1, CF, fw=.16))
    if not b.lod: [w.face(u - .07, u + .07, F2, ev - .2, .05, C) for u in (.1, 4.9, 9.2, L - .1)]
    # porch over the whole front: four brick piers up to the balcony rail, flat arched beams, the balcony, hood over the steps
    p = b.side(x0 - .6, z1, x1 + .6, zf, 's'); L = p.L; b.extrude(rect(x0 - .6, z1, x1 + .6, zf), low, F1, B, HS); U = (0., 5.0, 8.7, L - 1.35); t = 1.35
    for i, u in enumerate(U): p.box(u, u + t, F1, 96.05, -t * .8, 0, B, bottom=False, always=True); p.box(u - .08, u + t + .08, 96.05, 96.22, -t * .8 - .08, .08, S2, always=True)
    for u0, u1, o in ((U[0] + t, U[1], 0), (U[1] + t, U[2], 1), (U[2] + t, U[3], 0)):
        if b.lod: p.box(u0, u1, F2 - .5, F2, -.5, -.2, C, always=True)
        else: m = (u0 + u1) / 2; q = [(u0, 94.25), (u0 + .7, 94.75), (m, 94.95), (u1 - .7, 94.75), (u1, 94.25), (u1, F2), (u0, F2)]; p.poly(q, -.2, C); p.edge(q[:5], -.45, -.2, C, closed=False)
        q0, q1 = p.p(u0, 0, -.35), p.p(u1, 0, -.35); rl(b, (q0[0], q0[2]), (q1[0], q1[2]), F2, .9, C, .2, .08)
        if not o: p.box(u0, u1, F1, 93.35, -.4, 0, B, S2, always=True)
    b.top(rect(x0 - .6, z1, x1 + .6, zf - .5), F2 + .01, HS); b.top(rect(x0 - .6, z1, x1 + .6, zf - .45), F2 - .2, C, down=True); [b.side(x0 - .6, z1, x1 + .6, zf, d).box(.0, 2.9, F1, 93.35, -.4, 0, B, S2, always=True) for d in 'ew']
    p.box(U[1] + .4, U[2] + t - .4, 95.0, 95.2, -.2, 1.15, C, S2, always=True); stairs(p, U[1] + t, U[2], 91.4, F1, 0, 1.7, S2, 5); [p.box(u, u + 1.3, low, 92.75, 0, 1.7, B, S2, bottom=False, always=True) for u in (U[1] + .05, U[2])]
    if not b.lod: [b.lathe(*(lambda q: (q[0], q[2]))(p.p(u + .65, 0, 1.)), [(.15, 92.75), (.42, 93.1), (.3, 93.15), (0, 93.3)], 'enhred2', 7) for u in (U[1] + .05, U[2])]; ftext(b.side(x0 - .6, z1, x1 + .6, zf, 's'), '1', U[1] + .65, 94.5, .2, .03, C); [ftext(p, c, U[1] + .65, 94.2 - .3 * i, .2, .03, C) for i, c in enumerate('211')]
    p.box(0, L, low, 91.9, 0, .1, RS)
    # west side: the narrow sashes and the two-storey bay near the back
    w = b.side(x0, z0, x1, z1, 'w'); sash(w, [(u, y, .75, 1.6) for u in (8.4, 10.6, 13.) for y in (93.2, 95.9)], C, .1); w.box(3.2, 6.2, low, ev - .2, 0, .8, B, bottom=False, always=True); w.box(0, w.L, low, 92., 0, .1, RS)
    dorm(b, 's', 1190.6, -364.3, 3.6, 99.0, 1.05, 3., C, C, RB, 'hip', .45, .7, (2.6, .55), 7, 1, CF); chim(b, 1195.4, -366.5, .9, .9, 98.5, 101.6); [chim(b, 1184.8, z, .7, .7, 98.3, 101.) for z in (-373.3, -368.8)]
# ---------------------------------------------------------------- Hyrum T. Covey House, 1229 East 100 South (way/573002339: "1 Hyrum T. Covey House 1229 East 100 South Salt Lake City Utah 84102 USA.jpg", Jonathan Mauer, CC BY-SA 3.0, 2012)
br('hhcov', '#6f4433', '#a0664a', .45)
def hcovey(b):
    b.m = B = 'enhhcov'; b.small = .35; low, F1, F2, ev, rd = 89.6, 94., 96.95, 99.2, 102.; x0, x1, z0, z1 = 1205.6, 1219.4, -374.6, -363.2; C = HC; zf = -359.6
    hipr(b, (x0 - 1.2, -376., x1 + 1.2, z1 + 1.2), ev, (1211.4, -369.4, 1213.6, -367.6), rd, RB, RO, .16); b.top(rect(x0 - 1.1, -375.9, x1 + 1.1, z1 + 1.1), ev - .17, C, down=True)
    for d in 'ew': F(b.side(x0, z0, x1, z1, d), B, low, ev)
    N = (x0 - .7, -378.8, x1 - .7, z0); [F(b.side(*N, d), B, low, 99.45) for d in 'new']; b.top(rect(*N), 99.45, 'roofwhite')
    w = b.side(x0, z0, x1, z1, 's'); L = w.L; D = Hole(L / 2, F1, 3.2, 2.15, 0, .2, P1(3.2, 2.15, 4, 1, (.09, .05, .04), fw=.2, lit=.5), RO); hs = [D, ho(2.5, F1 + .6, 2.6, 1.45, B, 1, 2, CF, fw=.1), ho(L - 2.5, F1 + .6, 2.6, 1.45, B, 1, 2, CF, fw=.1), ho(2.7, 97.45, 2.0, 1.15, B, 1, 2, CF, fw=.1), ho(L - 2.7, 97.45, 2.0, 1.15, B, 1, 2, CF, fw=.1)]; wall(w, 0, L, low, ev, hs, B); lint(w, hs[1:], C, 0)
    P = [(L / 2 - 1.9, 0), (L / 2 - 1.1, .65), (L / 2 + 1.1, .65), (L / 2 + 1.9, 0)]
    for i, v in enumerate(segs(w, P)): v.face(0, v.L, F2, ev - .2, 0, C); v.face(.14, v.L - .14, 97.35, 98.75, .03, 'dark', P1(v.L, 1.4, 1, 1 if i == 1 else 2, CF, fw=.1))
    # porch under its own wide flat roof
    p = b.side(x0 - .2, z1, x1 + .2, zf, 's'); LL = p.L; b.extrude(rect(x0 - .2, z1, x1 + .2, zf), low, F1, B, HS); U = (0., 4.2, LL - 5.3, LL - 1.1)
    for u in U: p.box(u, u + 1.1, F1, 95.95, -1.1, 0, B, bottom=False, always=True); p.box(u - .1, u + 1.2, 95.95, 96.2, -1.2, .1, RO, always=True)
    [p.box(a + 1.1, c, F1, 94.75, -.45, -.05, B, RO, always=True) for a, c in ((U[0], U[1]), (U[2], U[3]))]; [b.side(x0 - .2, z1, x1 + .2, zf, d).box(0, 2.6, F1, 94.75, -.45, -.05, B, RO, always=True) for d in 'ew']
    b.extrude(rect(x0 - .25, z1, x1 + .25, zf + .05), 96.2, 96.75, C, None); Q = rect(x0 - 1.1, z1, x1 + 1.1, zf + .95); b.extrude(Q, 96.75, 96.95, RO, 'roofwhite'); b.top(Q, 96.75, C, down=True); b.top(rect(x0, z1, x1, zf), 96.2, C, down=True)
    if not b.lod:
        [p.box(0, LL, y, y + .05, .05, .08, RO) for y in (96.3, 96.62)]; ftext(p, '1229', LL / 2, 96.4, .17, .09, HD)
        for q, k in ((b.side(x0, z0, x1, z1, 's'), ev - .175),): [q.box(L * i / 9 - .05, L * i / 9 + .05, k - .05, k, 0, 1.15, RO) for i in range(10)]
        [w.face(L / 2 + s * 3.05 - .45, L / 2 + s * 3.05 + .45, 97.3, 98.8, .03, 'enhacov') for s in (-1, 1)]
    stairs(p, 5.4, LL - 5.4, 93.1, F1, 0, 1.6, CO, 5); [p.box(u, u + 1.1, low, 94.35, 0, 1.6, B, RO, bottom=False, always=True) for u in (4.25, LL - 5.35)]; stairs(p, 4.6, LL - 4.6, 92.2, 93.1, 1.6, 1.1, CO, 3); [p.slope(u, u + .4, 92.1, 93.35, 1.6, 3.2, CO) for u in (4.2, LL - 4.6)]; p.box(0, LL, low, 93.2, 0, .08, RS)
    if not b.lod: [b.lathe(*(lambda q: (q[0], q[2]))(p.p(u + .55, 0, .9)), [(.15, 94.35), (.4, 94.65), (.3, 94.7), (0, 94.95)], HS, 7) for u in (4.25, LL - 5.35)]
    dorm(b, 's', (x0 + x1) / 2, -365.2, 3.2, 100.2, .75, 2.6, C, RO, RB, 'flat', 0, .5, (2.6, .4), 5, 1, DF); [chim(b, x, z, .8, .8, 99.5, t, CH, HS) for x, z, t in ((1206.4, -366.3, 102.4), (1218.6, -366.3, 102.4), (1208.4, -372.7, 102.3), (1216.4, -373., 102.4))]
# ---------------------------------------------------------------- Tenth Ward Square, 420 South 800 East (way/291856073: "Tenth Ward Chapel (36686740571).jpg", "LDS Tenth Ward Chapel (36686741111).jpg", "Tenth Ward Meeting House (36686740171).jpg", Ben P L, CC BY-SA 2.0, 2017;
# "Tenth Ward Meeting House.JPG", Geographer, public domain, 2007; 5Q2tDlBEVRY 466 to 470 s)
br('htyel', '#d8c078', '#c9ae66', .25, .85, .08); br('htsal', '#bd8264', '#a56c50', .35); en('htstone', '#b5b3ab', .85, 'concrete', 2.4); en('htblue', '#5d6e80', .6, 'metal', 2.)
def tenth(b):
    b.m = B = 'enhtyel'; b.small = .45; S, M = 'enhtstone', 'enhtsal'; low, bs = 30., 34.9; CG = dict(frame=(.72, .72, .69), glass=(.36, .47, .54), lit=.5, mirror=.2, blinds=0.)
    # chapel: nave, two towers, the gable between them
    x0, x1, z0, z1, zr, rd, ev = 106.4, 127.9, 443.9, 459.1, 451.5, 45.5, 39.; gabr(b, (x0 - .15, z0 - .35, x1 - .3, z1 + .35), ev, rd, 'x', RP, HW, .2, '0'); [F(b.side(x0, z0, x1, z1, d), B, bs, ev + .1) for d in 'ns']; v = b.side(x0, z0, x1, z1, 'w'); gend(v, bs, ev + .2, rd - .2, B); [b.side(x0, z0, x1, z1, d).box(0, 15.2 if d == 'w' else 21.5, low, bs, 0, .1, RS, bottom=False, always=True) for d in 'nsw']
    NT, ST = (123.6, z0 - .5, 128.7, 449.1), (123.6, 454.4, 128.7, z1 + .2)
    w = b.side(x0, 449.1, x1, 454.4, 'e'); L = w.L; c = L / 2
    def pw(w, u, y, a, h, g, px, py, tr=True): return Hole(u, y, a, h, 3, .16, P1(a, h, px, py, CG['frame'], fw=.06, glass=CG['glass'], lit=.5), B, (g, .05) if tr else None, None, None, 6)
    big = [pw(w, c, 37.3, 2.5, 4.3, .4, 3, 4)] + [ho(c + k * .95, 35.75, .75, 1.35, S, 1, 1, CG['frame'], glass=CG['glass']) for k in (-1, 0, 1)]
    if b.lod: gend(w, bs, 43.2, rd, B, big[:1])
    else: pierced(w, [(0, bs), (L, bs), (L, 43.2), (c, rd), (0, 43.2)], big, B, 0., S); [w.face(a, d, y, t, .04, S) for a, d, y, t in ((c - 1.65, c + 1.65, 35.3, 35.72), (c - 1.65, c + 1.65, 37.12, 37.3), (c - 1.65, c - 1.33, 35.72, 37.12), (c + 1.33, c + 1.65, 35.72, 37.12))]
    [w.quad([(a, y0 - .1, .14), (d, y1 - .1, .14), (d, y1 + .15, .14), (a, y0 + .15, .14)], w.N(), S) for a, y0, d, y1 in ((0, 43.2, c, rd + .1), (c, rd + .1, L, 43.2))]
    if not b.lod:                                                                                               # the stepped arcade of little brick arches under the raking edge
        for k in range(8): u = L * (k + .5) / 8; y = 43.2 + (rd - 43.2) * (1 - abs(u - c) / c); w.box(u - .07, u + .07, y - 1.15, y - .45, 0, .08, B); w.box(u - L / 16, u + L / 16, y - .55, y - .25, 0, .08, B)
    v = b.side(x0, 449.1, x1, 454.4, 'e'); v.box(0, L, low, bs, 0, .15, RS, bottom=False, always=True); v.face(c - 1.6, c + 1.6, 33.0, 34.4, .17, 'dark', P1(1.06, 1.4, 1, 1, WF, fw=.3), 3, 1)
    def tower(q, top, door):
        for d in 'nesw':
            w = b.side(*q, d); L = w.L; c = L / 2; hs = []
            if d == 'e': hs = [Hole(c, 36.0 if not door else 34.6, 2.2, 5.0 if not door else 6.2, 3, .1, None, B, (.32, .05), None, S, 6)]
            if d == 'w': w.face(0, L, ev, top, 0, B); continue
            wall(w, 0, L, bs, top, [] if b.lod else hs, B, 0., S)
            if d == 'e':
                o = -.07 if not b.lod else .04
                if b.lod: w.face(c - 1.1, c + 1.1, hs[0].y, 40.5, .02, S)
                if door: w.face(c - .75, c + .75, 38.3, 40.1, o, 'dark', win(1.5, 1.8, 2, 2, .06, CG['frame'], .5, .2, CG['glass'], arch=3)); w.face(c - .85, c + .85, 34.6, 36.9, o, HD); w.face(c - .75, c + .75, 34.65, 36.75, o + .02, 'dark', P1(1.5, 2.1, 2, 1, (.13, .07, .05), fw=.2, lit=.7))
                else: w.face(c - .8, c + .8, 39.0, 40.15, o, 'dark', win(1.6, 1.15, 3, 1, .05, CG['frame'], .5, .2, CG['glass'], arch=1)); w.face(c - .8, c + .8, 36.2, 38.2, o, 'dark', P1(1.6, 2., 2, 1, CG['frame'], fw=.16, glass=CG['glass']))
                if not b.lod and door: [w.box(c + s * 1.75 - .1, c + s * 1.75 + .1, 36.6, 37.4, .05, .3, 'dark') for s in (-1, 1)]
            w.box(0, L, low, bs, 0, .12, RS, bottom=False, always=True)
            if not b.lod: w.box(0, L, 35.95, 36.1, 0, .05, S) if not door else None; w.face(c - .4, c + .4, top - 1.6, top - .5, .02, S); [w.box(a, a + .75, top - 1.9, top + .5, 0, .22, B) for a in (0, L - .75)]; [w.box(a - .06, a + .81, top + .5, top + .66, -.5, .28, S) for a in (0, L - .75)]; [w.box(a, a + .75, top - 2.1, top - 1.9, 0, .28, S) for a in (0, L - .75)]; w.box(c - .8, c + .8, top - .02, top + .3, -.4, .05, B, S)
        b.top(rect(*q), top - .4, 'roof'); b.parapet(rect(*q), top - .4, .4, .3, S)
    tower(NT, 45., True); tower(ST, 42.4, False); b.box(126.1, 44.6, 445.9, 1.7, 1., 1.7, B); b.lathe(126.1, 445.9, [(.95, 45.6), (0, 49.6)], 'enhtblue', 8 if not b.lod else 5, flat=True)
    # stairs to the main door with solid cheeks and iron rails; the lower doors at the south end
    w = b.side(*NT, 'e'); c = w.L / 2; stairs(w, c - 1.3, c + 1.9, 32.6, 34.6, .1, 4.2, CO, 11); q = [(.1, 30.8), (5.1, 30.8), (5.1, 32.9), (1.2, 35.3), (.1, 35.3)]; [w.prism(c + e, .25, q, CO, True) for e in (-1.45, 2.05)]
    if not b.lod: [b.bar(w.p(c + e, 35.3, 1.1), w.p(c + e, 36.2, 1.1), .025, 'dark', 3) or b.bar(w.p(c + e, 36.2, 1.1), w.p(c + e, 33.8, 5.), .03, 'dark', 3) or b.bar(w.p(c + e, 32.9, 5.), w.p(c + e, 33.8, 5.), .025, 'dark', 3) for e in (-1.45, 2.05)]
    w = b.side(*ST, 'e'); w.face(.8, 2.6, 32.5, 34.6, .14, 'dark', P1(1.8, 2.1, 2, 1, (.13, .07, .05), fw=.16, lit=.8)); b.extrude(rect(101.2, 448.6, x0, 454.6), low, 40.4, B, RP)
    # meeting house of 1873
    x0, x1, z0, z1, zr, rd, ev = 110.8, 128.6, 431.1, 442.4, 436.7, 42.75, 39.25; R = (x0 - .1, z0 - .55, x1 + .5, z1 + .55); gabr(b, R, ev - .05, rd, 'x', RP, HW, .34, '01'); y1 = lambda a: P1(1.1, 2.9, 3, 6, WF, fw=.05, arch=1)
    w = b.side(x0, z0, x1, z1, 'e'); L = w.L; c = L / 2; hs = [Hole(c, 33.4, 1.6, 3.5, 1, .12, None, M, None, None, HW, 6)] + [Hole(c + s * 3.4, 34.1, 1.2, 2.9, 1, .14, y1(0), M, (.12, .04), None, None, 6) for s in (-1, 1)]
    if b.lod: gend(w, low, ev, rd - .2, M, hs[1:]); w.face(c - .8, c + .8, 33.4, 36.8, .03, HW)
    else:
        pierced(w, [(0, low), (L, low), (L, ev), (c, rd - .2), (0, ev)], hs, M, 0., HW); lint(w, hs[1:], HS, 0); w.face(c - .7, c + .7, 36.1, 36.75, -.1, 'dark', win(1.4, .65, 4, 2, .04, WF, .5, arch=1)); [w.box(c + s * .36 - .24, c + s * .36 + .24, y, y + h, -.12, -.08, HW) for s in (-1, 1) for y, h in ((33.6, .8), (34.6, 1.3))]
        r = [(c + .85 * math.cos(k * math.pi / 8), 38.55 + .85 * math.sin(k * math.pi / 8)) for k in range(9)]; w.poly(r, .05, HW); w.edge(r, 0, .05, HW); ftext(w, 'TENTH WARD', c, 38.95, .13, .06, HD, 'DejaVu Serif'); ftext(w, 'MEETING HOUSE', c, 38.7, .12, .06, HD, 'DejaVu Serif')
        for s in (-1, 1): [w.prism(c + s * (5.55 - k * .95), .14, [(0, 0), (.4, .35), (.4, .5), (0, .5)], HW) if False else w.box(c + s * (5.35 - k * 1.05) - .09, c + s * (5.35 - k * 1.05) + .09, ev - .55 + k * 1.05 * .62, ev - .1 + k * 1.05 * .62, 0, .4, HW) for k in range(5)]
    stairs(w, c - 1.5, c + 1.5, 32.7, 33.4, 0, 1.1, RS, 3); S2 = [Hole(u, 34.1, 1.2, 2.9, 1, .14, y1(0), M, (.12, .04), None, None, 5) for u in (3., 8.9, 14.8)]
    for d in 'ns': v = b.side(x0, z0, x1, z1, d); wall(v, 0, v.L, low, ev, S2, M, 0., HW)
    F(b.side(x0, z0, x1, z1, 'w'), M, low, ev); b.side(x0, z0, x1, z1, 'w').gable(0, L, ev, rd - .2 - ev, 0, M)
    # annexe at the north end: only a corner of it is seen; roofs from the lidar
    x0, x1, z0, z1, ev = 98.7, 119.4, 413.9, 426.4, 38.7; [F(b.side(x0, z0, x1, z1, d), M, low, ev) for d in 'nsw']; e = b.side(x0, z0, x1, z1, 'e'); gend(e, low, ev, 41.6, M); gabr(b, (104.8, z0 - .3, x1 + .3, z1 + .3), ev - .05, 41.8, 'x', RP, HW, .2, '1'); gabr(b, (x0 - .2, z0 - .3, 111., 429.4), 38.2, 42.1, 'z', RP, HW, .2, '01'); Q = (x0, 426.4, 110.8, 429.2); [F(b.side(*Q, d), M, low, ev) for d in 'esw']; [b.side(x0, z0, 110.8, 429.2, d).gable(0, 12.1, 38.3, 3.6, .01, M) for d in 'ns']
    for x in (113.2, 117.): v = b.side(x - 1.4, z1 - .3, x + 1.4, z1 + .02, 's'); v.gable(0, 2.8, ev, 1.3, .0, M); gabr(b, (x - 1.6, 423.5, x + 1.6, z1 + .25), ev - .1, 40.2, 'z', RP, HW, .15, '1')
    # flat links; the entrance between meeting house and annexe with its white hood on brackets
    b.extrude(rect(98.8, 429.2, 110.8, 443.9), low, 38.15, M, 'roofwhite'); b.extrude(rect(95.8, 438.9, 106.4, 448.6), low, 38.2, M, 'roofwhite'); K = (110.8, z1, 119.2, 431.1); b.extrude(rect(*K), low, 37.3, 'enhplast', 'roofwhite'); w = b.side(*K, 'e'); c = w.L / 2; w.box(c - 1.5, c + 1.5, 33., 35.8, 0, .06, HW, always=True); w.face(c - .85, c + .85, 33.05, 35.1, .08, 'dark', P1(1.7, 2.05, 4, 4, WF, fw=.09, lit=.7)); w.face(c - .85, c + .85, 35.2, 35.6, .08, 'dark', P1(1.7, .4, 4, 1, WF, fw=.08))
    gabr(b, (119.2, z1 + .3, 120.7, 430.8), 36.2, 37.6, 'x', RP, HW, .22, '1'); [w.prism(c + s * 1.75, .12, [(0, 35.), (1.2, 36.0), (1.2, 36.15), (0, 36.15)], HW) for s in (-1, 1)]
    if not b.lod: v = b.side(119.2, z1 + .3, 120.6, 430.8, 'e'); [v.face(v.L / 2 + k * .3 - .1, v.L / 2 + k * .3 + .1, 36.05, 37.45 - abs(k) * .19, 0, HW) for k in range(-6, 7)]
# ---------------------------------------------------------------- Armstrong Mansion, 667 East 100 South (way/595951343: "Francis Armstrong House 667 E. 100 South Salt Lake City Utah 84102 USA.jpg", Jonathan Mauer, CC BY-SA 3.0, 2012)
br('harm', '#8a4a3a', '#733c30', .3); en('harms', '#a3937e', layer='stone', tile=2.4); en('harmw', '#cfc4b8', .8); en('harmg', '#3f5a40', .7); en('harmo', '#8c8f4e', .85, 'slate', 1.2); en('harmy', '#c49a52', .8); en('harmc', '#5f9180', .6)
def armstrong(b):
    b.m = B = 'enharm'; b.small = .4; S, W, R = 'enharms', 'enharmw', RP; G = (.10, .16, .10); low, F1, F2, ev = 43.8, 47.4, 50.9, 54.3; band = lambda w, a=0., c=None: [w.box(a, c or w.L, y, y + .28, 0, .06, S, bottom=False) for y in (F1 + .35, F1 + 2.7, F2 + .35, F2 + 2.4)] if not b.lod else 0
    x0, x1, z0, z1 = -132.8, -118.2, -372.6, -363.2; X, Z, r = -119.0, -365.4, 2.75; g0, g1 = -130.6, -121.6                      # the main block, the round corner bay, the street gable
    w = b.side(x0, z0, x1, z1, 's'); u = lambda x: x - x0; hs = [ho(u(-129.6), F2 + .75, .95, 1.65, B, 1, 2, G), ho(u(-125.2), F2 + .75, .95, 1.75, B, 1, 2, G), ho(u(-124.), F2 + .75, .95, 1.75, B, 1, 2, G), Hole(u(-127.7), F2, 1.0, 2.5, 0, .12, P1(1., 2.5, 1, 1, G, fw=.12), B), ho(u(-122.3), F1 + .7, 1.0, 1.9, B, 1, 2, G), Hole(u(-126.4), F1, 1.4, 2.4, 0, .2, P1(1.4, 2.4, 2, 1, G, fw=.16, lit=.6), B), ho(u(-129.4), F1 + .7, 1.4, 1.8, B, 2, 1, G)]
    gend(w, low, ev + .1, 60.1, B, hs, u((g0 + g1) / 2), u(g0), u(g1)); w.face(0, u(g0), low, ev, 0, B); w.face(u(g1), w.L, low, ev, 0, B); band(w); lint(w, hs[:5], S, .3)
    c, h = u((g0 + g1) / 2), 60.1 - ev; T = lambda y: 4.5 * (1 - (y - ev) / h); y = 55.25; w.poly([(c - T(y), y), (c + T(y), y), (c, 60.1)], .1, W); w.box(c - 4.2, c + 4.2, 54.45, 55.15, 0, .06, 'enharmy', bottom=False)        # pale half-timbered gable over the band of patterned brick
    sash(w, [(c - .75, 55.7, .65, 1.4), (c, 55.7, .65, 1.6), (c + .75, 55.7, .65, 1.4)], 'enharmg', .1, 1, 2, G)
    if not b.lod:
        [w.boss(c - 4. + .5 * k, 54.8, .22, .3, .06, .09, CH) for k in range(17)]; w.disc(c, 58.4, .62, .1, .2, W, 12); w.disc(c, 58.4, .42, .2, .24, S, 10); [w.disc(c + s * 2.1, 56.3, .3, .1, .16, S, 8) for s in (-1, 1)]; [w.quad([(c + s * 1.5, 57.6, .13), (c + s * 1.62, 57.6, .13), (c + s * .9, 58.9, .13), (c + s * .78, 58.9, .13)][:: 1 if s > 0 else -1], w.N(), S) for s in (-1, 1)]
        for a, e in ((u(-124.6), 1.4), (u(-127.7), .8)): w.slope(a - e, a + e, F2 + 2.65, F2 + 3.1, 0, .5, 'enharmc')
    gabr(b, (g0 - .3, -370., g1 + .3, z1 + .25), 54.15, 60.45, 'z', R, W, .3, '1')
    # main roof: ridge east-west behind the gable, falling to 700 East; the northern part with its own steep gable; the chimneys
    gabr(b, (x0 - .4, z0 - .3, -124.5, -363.9), 54.3, 59.8, 'x', R, W, .2, '0', -369.6); q = [(-117.7, 54., -375.6), (-117.7, 54., -362.9), (-125.3, 60., -369.), (-125.3, 60., -374.)]; skin(b, q, R, (1, 1, 0)); sk = lambda v, h: skin(b, v, R, h); sk([(-117.7, 54., -362.9), (-126., 54., -362.9), (-126., 60.2, -366.1), (-120.4, 60.2, -366.1)], (0, 1, 1)); sk([(-120.4, 60.2, -366.1), (-126., 60.2, -366.1), (-126., 58.6, -369.2), (-121.4, 57., -369.2)], (0, 1, -1)); sk([(-117.7, 54., -362.9), (-117.7, 54., -369.2), (-121.4, 57., -369.2), (-120.4, 60.2, -366.1)], (1, 1, 0)); skin(b, [(-117.7, 54., -375.6), (-125.3, 54., -375.6), (-125.3, 60., -374.)], R, (0, 1, -1))
    gabr(b, (-130.1, -378.9, -124.6, -368.), 58.2, 60.1, 'z', R, W, .2, '0'); N = (-129.8, -378.5, -124.9, -372.); [F(b.side(*N, d), B, low, 58.4) for d in 'ew']; gend(b.side(*N, 'n'), low, 58.4, 60., B); v = b.side(x0, z0, x1, z1, 'w'); gend(v, low, 54.6, 59.6, B, (), 3.0); F(b.side(x0, z0, x1, z1, 'n'), B, low, 54.)
    e = b.side(-124.9, -375.2, x1, -366.5, 'e'); hs = [ho(k, F2 + .75, .95, 1.7, B, 1, 2, G) for k in (2.2, 4.6, 7.)]; wall(e, 0, e.L, low, 54.4, hs, B); band(e); lint(e, hs, S, 0); F(b.side(-124.9, -375.2, x1, -366.5, 'n'), B, low, 54.); dorm(b, 'e', -118.2, -371.4, 1.9, 54.2, 2.1, 2.2, W, W, R, 'gable', .8, .2, (1., 1.4), 1, 2, G)
    # rear wing, the flat part and the lower wing to the west, its gable to the front
    Q = (-126., -381.3, x1, -375.2); [F(b.side(*Q, d), B, low, 53.) for d in 'new']; gabr(b, (-126.3, -381.6, -117.5, -375.2), 52.9, 55.2, 'z', R, W, .2, '0'); b.side(*Q, 'n').gable(0, 8.1, 53., 2., 0, B)
    Q = (x0, z1 - .5, -125.9, -360.8); v = b.side(*Q, 's'); hs = [ho(2.2, F2 + .4, .95, 1.6, B, 1, 2, G), ho(4.6, F2 + .4, .95, 1.6, B, 1, 2, G)]; b.extrude(rect(-135.4, -368.6, x0, -361.), low, 51., B, 'roofwhite')
    if True: gend(v, low, 54.9, 57., B, hs); band(v); [F(b.side(*Q, d), B, low, 54.9) for d in 'ew']; gabr(b, (x0 - .4, -366., -125.5, -360.4), 54.7, 57.15, 'z', R, W, .22, '1')
    # tower bay: brick with stone bands, the patterned band under its wide cornice, a low cone, two small dormers, the wooden lantern and the steep tiled cone
    n = 18 if not b.lod else 7; b.lathe(X, Z, [(r, low), (r, 54.45)], B, n); P = lambda a, q, y: (X + q * math.cos(a), y, Z + q * math.sin(a))
    if not b.lod: [b.lathe(X, Z, [(r + .06, y), (r + .06, y + .28)], S, n) for y in (F1 + .35, F1 + 2.7, F2 + .35, F2 + 2.4)]
    b.lathe(X, Z, [(r + .05, 53.5), (r + .05, 54.2)], 'enharmy', n)
    for a in (-.35, .55, 1.45, 2.3):
        v = b.radial(X + (r + .0) * math.cos(a), Z + (r + .0) * math.sin(a), math.cos(a), math.sin(a), .5); sash(v, [(.5, y, .8, 1.75) for y in (F1 + .75, F2 + .7)], 'enharmg', .1, 1, 2, G)
    if not b.lod: [b.radial(X + (r + .05) * math.cos(a), Z + (r + .05) * math.sin(a), math.cos(a), math.sin(a), .2).boss(.2, 53.85, .2, .3, 0, .06, CH) for a in np.arange(-1.1, 3.2, .17)]
    b.lathe(X, Z, [(r, 54.2), (r + .55, 54.45), (r + .6, 54.75), (r + .5, 54.85)], W, n); b.lathe(X, Z, [(r + .5, 54.85), (1.0, 57.6)], R, n)
    for a in (.35, 1.75): dorm(b, 's', *(lambda q: (q[0], q[2]))(P(a, r + .2, 0)), 1.1, 54.8, 1.5, 1.6, W, W, R, 'gable', .6, .15, (.6, 1.1), 1, 2, G) if a > 1 else dorm(b, 'e', *(lambda q: (q[0], q[2]))(P(a, r + .2, 0)), 1.1, 54.8, 1.5, 1.6, W, W, R, 'gable', .6, .15, (.6, 1.1), 1, 2, G)
    o = dict(a0=math.pi / 8, a1=math.pi / 8 + 2 * math.pi, flat=True); b.lathe(X, Z, [(1.15, 57.1), (1.15, 57.45), (1., 57.5), (1., 59.3), (1.4, 59.45), (1.4, 59.65)], W, 8 if not b.lod else 4, **o); b.lathe(X, Z, [(1.4, 59.65), (.75, 60.9), (.12, 63.)], 'enharmo', 8 if not b.lod else 4, **o); b.bar((X, 63., Z), (X, 64.4, Z), .04, 'dark', 3)
    if not b.lod:
        b.lathe(X, Z, [(0, 63.2), (.14, 63.35), (0, 63.5)], 'dark', 6)
        for k in range(8): a = k * math.pi / 4; v = b.radial(X + .93 * math.cos(a), Z + .93 * math.sin(a), math.cos(a), math.sin(a), .3); v.face(.1, .5, 57.75, 58.95, .03, 'dark', P1(.4, 1.2, 1, 2, G, arch=1)); v.disc(.3, 59.25, .3, 0, .22, W, 10) if k % 2 == 0 else None
        rl(b, (-127.2, -372.), (-127.2, -366.), 60., .7, W, .22, .14); v = w
    [chim(b, *q) for q in ((-124.3, -374.8, .8, 1., 57., 62.), (-124.3, -371.8, .8, 1., 58., 62.), (-131.8, -370., .8, .8, 56., 61.2), (-129.6, -366.4, .8, .8, 56., 61.4))[:3 if b.lod else 4]]
    # wooden porch with iron cresting on its flat roof
    p = b.side(-130.6, z1, -121.9, -360.6, 's'); L = p.L; b.extrude(rect(-125.8, z1, -121.9, -360.6), low, F1 - .1, S, S); a = 4.9; b.extrude(rect(-125.8, z1, -121.9, -360.4), 50.1, 50.7, W, 'roof'); b.top(rect(-125.8, z1, -121.9, -360.4), 50.1, W, down=True); [pst(b, x, -360.7, F1 - .1, 50.1, .12, W, 4) for x in (-125.5, -123.8, -122.1)]
    if not b.lod: rl(b, (-125.8, -360.5), (-121.9, -360.5), 50.7, .45, 'dark', .16, .03); rl(b, (-125.8, -360.6), (-121.9, -360.6), 49.6, .45, W, .3, .08)
# ---------------------------------------------------------------- Simon Bamberger House, 623 East 100 South (way/595951829: "Bamberger house salt lake city.jpg", NoeHill, 2011; "1 ..." and "3 Simon Bamberger House 623 East 100 South Salt Lake City 84102 Utah USA.jpg", Jonathan Mauer, 2012; CC BY-SA 3.0)
br('hbam', '#cdc2ac', '#c4b8a1', .3, .85, .1); en('hbamt', '#a39683', .8); en('hbamf', '#b8ab94', .9, 'slate', 1.)
def bamberger(b):
    b.m = B = 'enhbam'; b.small = .35; T, W = 'enhbamt', 'enhbam'; G = (.33, .28, .22); low, F1, F2, ev, rd = 41., 45.1, 48.75, 52.2, 56.8; x0, x1, z0, z1 = -254.9, -247., -371.5, -359.6; xb = -249.8; c = (x0 + x1) / 2; zb = -361.6
    gabr(b, (x0 - .5, z0, x1 + .5, z1 + .5), ev, rd, 'z', RB, T, .3, '01')
    v = b.side(x0, z0, x1, z1, 'w'); F(v, B, low, ev); v.box(-.0, .3, low, ev, 0, .05, T, bottom=False); F(b.side(x0, z0, x1, z1, 'e'), B, low, ev); gend(b.side(x0, z0, x1, z1, 'n'), 50., ev, 56.5, B)
    # the wooden two-storey bay: three tall sashes a floor between pilasters, panelled aprons, moulded band, bracketed cornice
    w = b.side(x0, z0, xb, z1, 's'); L = w.L; F(w, T, low, ev)
    for y, h in ((F1, 2.45), (F2, 2.3)):
        for k in range(3): u = L * (k + .5) / 3; w.box(u - .62, u + .62, y + .05, y + .5, 0, .05, W, bottom=False); w.face(u - .55, u + .55, y + .6, y + .6 + h, .02, 'dark', P1(1.1, h, 1, 2, G, fw=.07))
        [w.box(max(0, L * k / 3 - .16), min(L, L * k / 3 + .16), y, y + .6 + h, 0, .1, W, bottom=False) for k in range(4)]
    w.box(-.1, L + .1, F2 - .35, F2 - .02, 0, .22, W, always=True); w.box(-.05, L + .05, low, F1 - .02, 0, .06, HC); sash(v, [(v.L - 1.05, y + .6, .8, 2.3) for y in (F1, F2)], W, .1, 1, 2, G)
    g = b.side(x0, z0, x1, z1, 's'); g.box(-.35, g.L + .35, ev - .42, ev + .05, -.1, .42, T, always=True)
    if not b.lod: g.dentils(0, g.L, ev - .56, ev - .42, 0, .2, .3, .5, W); [g.box(L * k / 3 + e - .07, L * k / 3 + e + .07, ev - .95, ev - .42, .1, .38, T) for k in range(4) for e in ((-.12, .12) if 0 < k < 3 else (.12,) if k == 0 else (-.12,))]
    g.poly([(0, ev + .05), (g.L, ev + .05), (g.L / 2, 56.5)], .04, 'enhbamf'); sash(g, [(g.L / 2 + k * .85, ev + .75, .7, 1.35) for k in (-1, 0, 1)], T, .1, 1, 2, G)
    if not b.lod:
        for s in (-1, 1): g.box(g.L / 2 + s * 1.65 - .22, g.L / 2 + s * 1.65 + .22, ev + .75, ev + 2.05, .04, .1, HS)
    # the open porch of two storeys under the right third of the gable
    q = b.side(xb, z0, x1, zb, 's'); QL = q.L; F(q, B, low, ev); q.face(.6, 2.2, F1, F1 + 2.9, .04, 'dark', P1(1.6, 2.9, 2, 2, (.16, .09, .05), fw=.16, lit=.7)); q.face(.8, 1.8, F2, F2 + 2.5, .04, 'dark', P1(1., 2.5, 1, 1, G, fw=.14)); F(b.side(x0, zb, xb, z1, 'e'), T, low, ev)
    K = rect(xb, zb, x1, z1); b.extrude(K, low, F1, HC, HS); b.extrude(K, F2 - .5, F2, T, HS); b.top(K, F2 - .5, W, down=True); b.top(K, ev - .1, W, down=True); X = (xb + .2, x1 - .18); [pst(b, x, z1 - .2, y, t, .13, W, 8) for x in X for y, t in ((F1, F2 - .5), (F2, ev - .4))]; rl(b, (xb + .2, z1 - .2), (x1 - .18, z1 - .2), F2, .85, W, .18, .07); rl(b, (x1 - .15, z1 - .2), (x1 - .15, zb), F2, .85, W, .18, .07); rl(b, (x1 - .15, z1 - .2), (x1 - .15, zb), F1, .85, W, .18, .07)
    s = b.side(xb, zb, x1, z1, 's'); stairs(s, .35, 2.35, 43.9, F1, 0, 2.0, HS, 6); [s.prism(u, .3, [(0, 42.5), (2.3, 42.5), (2.3, 44.2), (.5, 45.4), (0, 45.4)], HC, True) for u in (.18, 2.55)]
    # cross gable to the west with a sash above and a second small porch and door below; rear wing; low addition with a roof balustrade
    k = (-257., -371.5, -254.9, -367.5); v = b.side(*k, 'w'); gend(v, low, 53.2, 55.2, B); [F(b.side(*k, d), B, low, 53.2) for d in 'ns']; gabr(b, (-257.4, -371.9, -251., -367.1), 53., 55.5, 'x', RB, T, .25, '0'); sash(b.side(*k, 's'), [(1.05, F2 + .5, .8, 2.)], T, .1, 1, 2, G); p = rect(-257., -367.5, x0, -365.2); b.extrude(p, low, 44.9, HC, HS); b.extrude(grow(p, .1), 47.4, 47.8, T, 'roof'); b.top(grow(p, .1), 47.4, T, down=True); [pst(b, -256.8, z, 44.9, 47.4, .11, W, 6) for z in (-365.4,)]; b.side(*k, 's').face(.6, 1.5, 44.9, 47.2, .04, 'dark', P1(.9, 2.3, 1, 1, G, fw=.14)); stairs(b.side(-257., -367.5, x0, -365.2, 's'), .4, 1.7, 44., 44.9, 0, 1.3, HS, 5)
    k = (-255., -379.1, -247.3, z0); [F(b.side(*k, d), B, low, 50.6) for d in 'new']; gabr(b, (-255.2, -379.3, -247.1, z0 + .1), 50.4, 54.3, 'z', RB, T, .22, '0'); b.side(*k, 'n').gable(0, 7.7, 50.6, 3.5, 0, B); k = rect(-259.7, -381.6, -255., -373.4); b.extrude(k, low, 46.7, B, 'roofwhite'); rl(b, (-259.7, -373.4), (-255., -373.4), 46.7, .7, W, .2, .07); rl(b, (-259.7, -381.6), (-259.7, -373.4), 46.7, .7, W, .2, .07); chim(b, -253.8, -372., .7, .7, 52., 56.6)
# ---------------------------------------------------------------- Royle House, 635 East 100 South (way/595951323: "Royle house in salt lake city.jpg", NoeHill, 2011; "James and Susan R. Langton House 648 E. 100 South Salt Lake City 84102 Utah USA.jpg", Jonathan Mauer, 2012, which shows this house; CC BY-SA 3.0)
en('hroy', '#cda39a', .85, course=.17, block=5., joint=.014, js=.6); en('hroyw', '#a87a74', .9); en('hroyg', '#4d6354', .8)
def royle(b):
    b.m = B = 'enhroy'; b.small = .35; W = HC; low, F1, F2, ev = 42., 45.75, 49.2, 53.; x0, x1, z0, z1 = -227.4, -219.2, -373.6, -361.; Q = (x0, z0, x1, z1)
    hipr(b, (x0 - .65, z0 - .6, x1 + .65, z1 + .65), ev, (-223.6, -369.5, -223., -365.2), 54.9, 'enhrg', W, .25)
    for d in 'nesw':
        w = b.side(*Q, d); L = w.L; F(w, B, low, ev); w.box(0, L, ev - 1.0, ev - .25, 0, .06, W, bottom=False); [w.box(a, a + .25, low, ev - 1., 0, .05, W, bottom=False) for a in (0, L - .25)]
        if not b.lod and d in 'se': n = 5 if d == 's' else 7; [w.prism(.3 + (L - .6) * k / (n - 1) + e, .1, [(.06, ev - .95), (.2, ev - .85), (.55, ev - .4), (.55, ev - .25), (.06, ev - .25)], 'dark') for k in range(n) for e in (-.11, .11)]
    w = b.side(*Q, 's'); sash(w, [(1.75, 49.9, .72, 1.9), (2.53, 49.9, .72, 1.9), (6.4, 49.9, 1.0, 1.9)], W, .14, hood=.1); P = [(.6, 0), (1.3, .85), (3.1, .85), (3.8, 0)]
    for i, v in enumerate(segs(w, P)): F(v, B, low, 48.1); [v.face(*q, .03, 'dark', P1(q[1] - q[0], 1.7, 1, 2, CF, fw=.12, arch=1)) for q in (((.1, v.L - .1, 46.2, 47.9),) if i != 1 else ((.1, .85, 46.2, 47.9), (.95, 1.7, 46.2, 47.9)))]
    lid(w, P, 48.3, .5, 'enhrg', W, .3)
    # one-storey wing and the long porch with its flat roof
    K = (x1, -373.2, -213.9, z1); [F(b.side(*K, d), B, low, 48.5) for d in 'ne']; v = b.side(*K, 's'); F(v, 'enhroyw', low, 48.5); hipr(b, (x1, -373.6, -213.5, z1 + .08), 48.5, (x1, -368.5, -216.4, -365.7), 50.1, 'enhrg', W, .2)
    a, c, zf = -223.4, -213.7, -358.; p = b.side(a, z1, c, zf, 's'); LL = p.L; b.extrude(rect(a, z1, c, zf), low, F1 - .3, 'enhroyw', HS); p.box(0, LL, F1 - .3, F1, -.1, .06, 'enhroyg', always=True); b.top(rect(a, z1, c, zf), F1, HS); R = rect(a - .3, z1, c + .35, zf + .35); b.extrude(R, 48.45, 48.75, W, 'roof'); b.top(R, 48.45, W, down=True); p.box(0, LL, 48.1, 48.45, -.3, -.05, W, always=True)
    [pst(b, x, zf - .25, F1, 48.1, .15, W, 4) for x in (a + .2, a + 2.1, a + 4.5, c - .25)]; rl(b, (a + 4.5, zf - .25), (c - .25, zf - .25), F1, .85, W, .22, .07); rl(b, (c - .2, zf - .3), (c - .2, z1), F1, .85, W, .22, .07); rl(b, (a, zf - .25), (a + 2.1, zf - .25), F1, .85, W, .22, .07)
    if not b.lod: p.face(4.6, LL, 44.75, F1 - .3, .03, W, P1(.14, .14, 1, 1, CF, fw=.05, glass=(.2, .13, .12), lit=0., mirror=0.))
    w.face(5.0, 6.0, F1, F1 + 2.2, .04, 'dark', P1(1., 2.2, 1, 1, CF, fw=.15, lit=.7)); stairs(p, 2.2, 4.4, 44.7, F1, 0, 1.8, CO, 6); b.bar(p.p(4.3, F1 + .85, .1), p.p(4.3, 45.6, 1.8), .025, 'dark', 3)
    K = (-223.6, -378.2, -215.6, -373.2); [F(b.side(*K, d), B, low, 48.8) for d in 'new']; hipr(b, (-223.9, -378.5, -215.3, -373.2), 48.8, (-221., -375.6, -217.5, -374.), 50., 'enhrg', W, .2); chim(b, -217., -371.8, .55, .55, 48.5, 51.4)
# ---------------------------------------------------------------- Langton House, 648 East 100 South (way/595952042: "James and Susan R. Langton House 648 East 100 South Salt Lake City Utah 84102 USA.jpg", Jonathan Mauer, CC BY-SA 3.0, 2012)
br('hlan', '#7d5a4a', '#684538', .4); en('hlanp', '#d3c7a0', .95, 'plaster', 2.); en('hlant', '#8d5a48', .85, 'slate', 1.6); en('hlans', '#a3968a', .9)
def langton(b):
    b.m = B = 'enhlan'; b.small = .4; W, P, R, S = HC, 'enhlanp', 'enhlant', 'enhlans'; low, F1, F2, ev, rd = 41.5, 45.95, 49.45, 52.3, 55.25; x0, x1, z0, z1 = -200.2, -189.1, -303.4, -287.8; D = dict(px=3, py=4)
    hipr(b, (x0 - 1.4, z0 - 1.5, x1 + 1.4, z1 + 1.4), ev, (-194.9, -298.2, -194.4, -291.2), rd, R, S, .2)
    for d in 'nesw': w = b.side(x0, z0, x1, z1, d); F(w, B, low, ev); w.dentils(0, w.L, ev - .45, ev - .25, 0, .12, .28, .5, W) if d in 'ne' else None
    cross = lambda w, u, y, a, h: [w.box(u - a / 2, u + a / 2, y + h * .25, y + h * .75, 0, .04, P, bottom=False), w.box(u - a * .3, u + a * .3, y, y + h, 0, .045, P, bottom=False)] if not b.lod else w.face(u - a / 2, u + a / 2, y, y + h, .03, P)
    w = b.side(x0, z0, x1, z1, 'n'); L = w.L
    for u in (3.3, 8.0): w.box(u - 1.2, u + 1.2, 50.3, 51.75, 0, .22, W, bottom=False); w.face(u - 1.08, u + 1.08, 50.42, 51.62, .24, 'dark', P1(.72, 1.2, 3, 4, (.5, .46, .36), fw=.05), 3, 1)
    [cross(w, u, 50.2, a, 1.6) for u, a in ((1.0, 1.4), (5.65, 1.9), (10.2, 1.3))]; dorm(b, 'n', -194.6, -302.4, 3.3, 53.0, 1.2, 2.6, B, W, R, 'hip', .55, .55, (2.6, .7), 3, 1, CF)
    # the porch: square brick piers, roughcast walls cut to flat pointed arches, turned balustrade, wide tiled roof; steps at the west end
    zf = -306.2; Q = (x0 - .1, zf, x1 + .1, z0); p = b.side(*Q, 'n'); LL = p.L; b.extrude(rect(*Q), low, F1, B, HS); t = 1.05; U = (0., 5.1, LL - 1.0 - 2.9, LL - t); top = 49.
    hipr(b, (x0 - 1.2, zf - 1.2, x1 + 1.3, z0 + .1), top, (x0 + .3, z0 - .4, x1 - .3, z0 + .1), 49.95, R, S, .2)
    def arch(v, a, c):
        if b.lod: v.box(a, c, 48.2, top, -.4, -.05, P, always=True); return
        m, s = (a + c) / 2, min(.7, (c - a) * .25); q = [(a, 47.75), (a + s * .35, 48.15), (m, 48.55), (c - s * .35, 48.15), (c, 47.75), (c, top - .2), (a, top - .2)]; v.poly(q, -.1, P); v.edge(q[:5], -.45, -.1, P, closed=False)
    for u in U: p.box(u, u + t, F1 - .1, 47.55, -t, 0, B, bottom=False, always=True); p.box(u - .1, u + t + .1, 47.55, 47.75, -t - .1, .1, W, always=True); p.box(u, u + t, 47.75, top - .2, -t, -.05, P, 0, always=True)
    for i, (a, c) in enumerate(((U[0] + t, U[1]), (U[1] + t, U[2]), (U[2] + t, U[3]))):
        if c - a < .3: continue
        arch(p, a, c); q0, q1 = p.p(a, 0, -.4), p.p(c, 0, -.4)
        if i < 2: rl(b, (q0[0], q0[2]), (q1[0], q1[2]), F1, .8, W, .2, .09)
    for d in 'ew': v = b.side(*Q, d); arch(v, .05 if d == 'w' else t, v.L - t if d == 'w' else v.L - .05) if False else arch(v, t if d == 'w' else .05, v.L - .05 if d == 'w' else v.L - t); a = b.side(*Q, d); q0, q1 = a.p(.6, 0, -.3), a.p(a.L - .6, 0, -.3); rl(b, (q0[0], q0[2]), (q1[0], q1[2]), F1, .8, W, .2, .09)
    w.face(8.4, 9.9, F1, F1 + 2.3, .04, 'dark', P1(1.5, 2.3, 2, 1, (.2, .12, .08), fw=.16, lit=.7)); w.face(2.2, 4.8, F1 + .6, F1 + 2.1, .04, 'dark', P1(2.6, 1.5, 3, 2, CF))
    a, c = U[2] + t - .1, U[3] + .1; stairs(p, a, c, 44.1, F1, 0, 3.2, CO, 11); [(p.box(u - .3, u + .3, low, 45.45, 3.2, 3.8, B, HS, bottom=False, always=True), p.prism(u, .22, [(0, 45.6), (3.2, 43.9), (3.2, 44.95), (0, 46.75)], W, True)) for u in (a - .15, c + .15)]
    # east side: roughcast fields between brick, two square oriels, narrow sashes, basement windows, red stone band
    w = b.side(x0, z0, x1, z1, 'e'); L = w.L; w.box(0, L, F1 - .35, F1 - .1, 0, .05, RS, bottom=False); [w.face(u - .55, u + .55, 44.6, 45.3, .03, 'dark', P1(1.1, .7, 2, 1, CF)) for u in (2., 5.4, 8.6, 11.8)]
    for u, a in ((1.9, 1.5), (6.4, 1.3), (12.2, 1.6)): w.box(u - a / 2, u + a / 2, F1 + .3, 49., 0, .035, P, bottom=False) if u != 6.4 else None; w.box(u - a / 2, u + a / 2, 49.7, 51.8, 0, .035, P, bottom=False)
    sash(w, [(4., 50.1, .6, 1.5), (8.6, 50.1, .6, 1.5), (10.2, 50.1, .6, 1.5), (14.6, 50.1, .8, 1.5), (4., 46.7, .6, 1.6), (10.4, 46.7, .6, 1.6)], W, .08, 1, 2, CF)
    for u, y, a, rf in ((L - 1.6, 46.7, 1.5, 0), (7., 46.5, 1.6, 1)):
        w.box(u - a / 2, u + a / 2, y - .1, y + 1.9, 0, .65, W, always=True); w.face(u - a / 2 + .12, u + a / 2 - .12, y + .15, y + 1.75, .67, 'dark', P1(a / 2 - .12, 1.6, 2, 5, (.5, .46, .36), fw=.05), 2, 1)
        if rf: w.slope(u - a / 2 - .3, u + a / 2 + .3, y + 1.9, y + 2.4, 0, 1., R)
        if not b.lod: [w.prism(u + s * a * .35, .14, [(0, y - .9), (.15, y - .8), (.55, y - .1), (0, y - .1)], W) for s in (-1, 1)]
    for x, z, t, m in ((-189.3, -298.2, 56.4, CH), (-190.4, -291., 55.6, HS), (-198.8, -289.4, 56.2, HS)): chim(b, x, z, .8, .8, 52.5, t, m)
    b.lathe(-189.3, -298.2, [(.95, 56.55), (.0, 57.0)], R, 4, a0=math.pi / 4, a1=math.pi * 2.25, flat=True); b.box(-189.3, 56.4, -298.2, 1., .16, 1., W)
    K = (-199.4, z1, -194., -284.9); [F(b.side(*K, d), B, low, 49.4) for d in 'esw']; hipr(b, (-199.8, z1, -193.6, -284.5), 49.4, (-198., z1, -195.4, z1 + .9), 50.6, R, S, .2)
# ---------------------------------------------------------------- Armista Apartments, 555 East 100 South, 1927 (way/595951776: "1 Armista Apartments 555 E. 100 South Salt Lake City Utah USA.jpg" and "2 ...", Jonathan Mauer, CC BY-SA 3.0, 2012)
br('harb', '#6b4742', '#3f2c2c', .35); en('harc', '#d5caa8', .85, 'concrete', 2.4, grime=.2); en('harbs', '#d9d0c2', .9, 'plaster', 3.)
def armista(b):
    b.m = B = 'enharb'; b.small = .4; C, E = 'enharc', 'enharbs'; low, bs, top = 35.2, 40.55, 50.35; Y = (41.5, 44.55, 47.55); P = [(-418.1, -403.8), (-405.4, -404.), (-404.9, -360.2), (-417.6, -360.)]; W3 = lambda u, y: Hole(u, y, 2.9, 1.65, 0, .13, P1(.97, 1.65, 3, 2, WF, fw=.07), B, None, None, None, 6)
    b.top(cw(P), 49.85, 'roof'); b.parapet(cw(P), 49.85, .5, .3, B)
    for w in b.walls(cw(P)):
        L = w.L; nx, nz = w.n
        if nz > .9:                                                                                                # south front: two outer strips with a group of three sashes a floor, a middle one with single sashes and the stone door
            c = L / 2; U = (2.6, L - 2.6); hs = [ho(u, y, 2.9, 1.65, B, 3, 2, WF, fw=.11) for u in U for y in Y] + [ho(c, y, 1.05, 1.6, B, 1, 2, WF) for y in Y[1:]]; door = Hole(c, 40.5, 1.6, 2.3, 0, .4, P1(1.6, 2.3, 2, 1, (.12, .08, .06), fw=.14, lit=.9), C); wall(w, 0, L, bs, 50.7, hs + [door], B); lint(w, hs, C, 0); w.quad([(L, 49.85, -.3), (0, 49.85, -.3), (0, 50.7, -.3), (L, 50.7, -.3)], w.N(0, 0, -1), B)
            if not b.lod: [w.face(u + s * 1.75 - .13, u + s * 1.75 + .13, y + d, y + d + .26, .03, C) for u in U for s in (-1, 1) for y in Y for d in (-.35, 1.75)]; [w.box(u + s * 1.98 - .04, u + s * 1.98 + .04, bs, 49.3, 0, .05, B) for u in U for s in (-1, 1)]
            w.box(-.1, L + .1, 49.35, 49.8, 0, .4, C, always=True); w.dentils(0, L, 49.15, 49.35, 0, .2, .3, .5, C); w.box(0, L, 50.6, 50.75, -.34, .04, C, always=True); w.box(c - 1.3, c + 1.3, 50.7, 51.05, -.3, 0, B, C, always=True)
            for s in (-1, 1): w.box(c + s * 1.1 - .28, c + s * 1.1 + .28, 40.5, 43., 0, .12, C, bottom=False, always=True)
            w.box(c - 1.4, c + 1.4, 42.8, 43.5, 0, .14, C, always=True); w.box(c - .9, c + .9, 43.5, 43.75, 0, .12, C); ftext(w, 'ARMISTA', c, 43.02, .26, .16, HD, 'DejaVu Serif')
            stairs(w, c - 1., c + 1., 39., 40.5, 0, 2.6, CO, 8); [w.prism(c + s * 1.2, .25, [(0, 37.5), (2.8, 37.5), (2.8, 39.7), (1.6, 39.9), (.4, 41.1), (0, 41.1)], E, True) for s in (-1, 1)]; [w.face(u + e - .4, u + e + .4, 39.4, 40.1, .1, 'dark', P1(.8, .7, 1, 1, WF)) for u in U for e in (-.8, .8)]
            if not b.lod: [(b.bar(w.p(c + s * 1.75, 42.5, 0), w.p(c + s * 1.75, 42.5, .4), .03, 'dark', 3), b.lathe(*(lambda q: (q[0], q[2]))(w.p(c + s * 1.75, 0, .4)), [(.08, 42.5), (.19, 42.7), (.17, 42.95), (0, 43.15)], HW, 7)) for s in (-1, 1)]
        elif nx > .9:                                                                                              # east side: narrow sashes in shallow strips, fire escape in the middle
            U = [2.6, 6.2, 9.8, 13.4, 17., 24.6, 28.2, 31.8, 35.4, 40.]; hs = [ho(u, y + .1, .85, 1.5, B, 1, 2, WF) for u in U for y in Y]; wall(w, 0, L, bs, top, hs, B); lint(w, hs, C, 0)
            if not b.lod:
                for y in (44.2, 47.2): w.box(19.2, 23., y - .08, y, 0, 1., 'dark'); balk(w, 19.2, 23., y, 1., 'dark', .95, .3)
                [w.quad([(a, p, .9), (c, q, .9), (c, q + .16, .9), (a, p + .16, .9)], w.N(), 'dark') for a, p, c, q in ((19.8, 44.2, 22.2, 47.1), (19.8, 41.2, 22.2, 44.1))]
        else: F(w, B, bs, top)
        w.box(0, L, low, bs, 0, .06, E, bottom=False, always=True)
    units(b, [(-411.8, z, 1.4, 2., 50.5) for z in (-396., -386., -374.)], 49.85)
# ---------------------------------------------------------------- Cornell Apartments, 101 and 111 South 600 East, one building (way/595951296 and 595951518: "Cornell Apts.JPG", Bobshaw25; "Cornell Apartments.JPG", Rcarst, 2014, CC BY-SA 3.0). The lidar has four stacks of porches, not five.
br('hcor', '#dfd3a8', '#d6c99c', .3, .85, .08); en('hcort', '#a98f77', .85); en('hcorc', '#a39da0', .75); en('hcorg', '#8f8c88', .9); en('hcorb', '#c9a08c', .9); en('hcora', '#8f2430', .8)
def cornell(b):
    b.m = B = 'enhcor'; b.small = .4; T, K, A = 'enhcort', 'enhcorc', 'enhcora'; low, Y, top, R = 37.4, [41.15, 44.45, 47.6], 50.6, 51.2; x0, x1, z0, z1 = -308.9, -297.7, -311.2, -279.8; P = rect(x0, z0, x1, z1); C = (-308.6, -301.5, -293., -284.9)
    w = b.side(x0, z0, x1, z1, 'w'); L = w.L; u = lambda z: z - z0; D = (-305.05, -289.); hs = [ho(u(z), y + .75, 1., 1.65, B, 1, 2, WF) for z in (-298.2, -296.4, -281.2) for y in Y] + [ho(u(z) + e, y + .75, .9, 1.65, B, 1, 2, WF) for z, e in ((-289.6, .0),) for y in Y[1:]] + [ho(u(-304.9), y + 2.2, .9, 1.45, B, 1, 2, WF) for y in Y[:2]]
    dr = [Hole(u(D[0]), 40.4, 1.2, 2.3, 0, .15, P1(1.2, 2.3, 1, 1, WF, fw=.16, lit=.8), HW), Hole(u(D[1]) - .1, 40.4, 1.2, 2.3, 0, .15, P1(1.2, 2.3, 1, 1, WF, fw=.16, lit=.8), HW)]; hs = [h for h in hs if not any(abs(h.x - d.x) < 1.2 and h.y < d.y + 3. for d in dr) or h.y > 43.]; wall(w, 0, L, low, 50.95, hs + dr, B); lint(w, hs, HS, .26, .12)
    for d in dr: awning(w, d.x, 1.9, 43.55, A, .75, 1.1); w.face(d.x - .95, d.x + .95, 42.55, 42.8, 1.1, A); ftext(w, 'CORNELL', d.x, 42.6, .16, 1.12, HW); stairs(w, d.x - .8, d.x + .8, 39.8, 40.4, 0, .9, CO, 3)
    for c in C:
        a, e, o = u(c) - 2.1, u(c) + 2.1, 1.75; stack(b, w, a, e, o, Y, top, low, B, B, T, K, T, .22, .12, .06); w.box(a, e, low, 40.3, o, o + .05, 'enhcorg', bottom=False); v = w.p(a, 0, 0), w.p(e, 0, o); xa, xc = v[1][0] - .45, x0 + 1.2
        gabr(b, (xa, c - 2.65, xc, c + 2.65), 50.75, 51.65, 'x', 'roofwhite', T, .22, '0'); q = b.radial(xa + .5, c, -1, 0, 2.1); q.gable(0, 4.2, 50.6, .8, 0, B)
    for d in 'nesw':
        v = b.side(x0, z0, x1, z1, d)
        if d != 'w': F(v, B, low, 50.95)
        v.box(0, v.L, 40.35, 40.95, 0, .03, 'enhcorb', bottom=False); v.box(0, v.L, low, 40.35, 0, .06, 'enhcorg', bottom=False)
    Q = grow(P, .45); b.top(Q, 50.95, T, down=True); b.extrude(Q, 50.95, 51.1, T, None); b.frustum(Q, 51.1, grow(P, -.3), 51.35, 'roofwhite'); b.top(grow(P, -.3), R + .1, 'roofwhite'); [b.box(-301., 51.2, z, .9, .8, .9, HW) for z in ((-306.4, -299.6, -293., -284.6) if not b.lod else ())]
# ---------------------------------------------------------------- Jeremiah Beattie House, 655 East 200 South (way/595951667: "Jeremiah Beattie.jpg", Sofiya Mykhalska; "Jeremiah Beattie House.JPG", Rcarst, 2014, CC BY-SA 3.0; the shop sign in the bay is of that year and left out)
br('hbea', '#7b7573', '#716b69', .25, .8, .1); en('hbeap', '#8d8987', .92, 'plaster', 3.)
def beattie(b):
    b.m = B = 'enhbea'; b.small = .35; W = HW; R = RP; low, F1, ev, rd = 34.6, 37.75, 42.35, 45.05; x0, x1, z0, z1 = -169.4, -162.4, -131.4, -119.9; gabr(b, (x0 - .5, z0 - .3, x1 + .5, z1 + .55), ev, rd, 'z', R, W, .28, '01')
    w = b.side(x0, z0, x1, z1, 's'); L = w.L; c = L / 2; hs = [ho(c + s * .5, 41.35, .72, 1.75, B, 1, 2, WF, 2) for s in (-1, 1)]; gend(w, low, ev + .3, rd - .15, B, hs)
    if not b.lod:
        w.box(c - 1.05, c + 1.05, 41.12, 41.32, 0, .16, W); [w.band(h.ring(6)[2:], h.ring(6, .16)[2:], .06, W) for h in hs]; [w.box(c + s - .08, c + s + .08, 41.3, 43.1, 0, .1, W) for s in (-1., 0., 1.)]; q = [(c - 1.2, 43.05), (c - .5, 43.55), (c, 43.3), (c + .5, 43.55), (c + 1.2, 43.05), (c + 1.2, 43.25), (c + .5, 43.8), (c, 43.55), (c - .5, 43.8), (c - 1.2, 43.25)]; w.poly(q, .2, W); w.edge(q, 0, .2, W)
    # the white three-sided bay with arched lights, the porch roof running on from it
    P = [(.25, 0), (.95, .95), (2.65, .95), (3.35, 0)]
    for i, v in enumerate(segs(w, P)): F(v, W, low, 40.4); n = 2 if i == 1 else 1; [v.face(v.L * k / n + .1, v.L * (k + 1) / n - .1, 38.25, 40.0, .03, 'dark', P1(v.L / n, 1.75, 1, 2, WF, arch=1)) for k in range(n)]; [v.prism(u, .1, [(0, 39.9), (.3, 40.35), (.3, 40.5), (0, 40.5)], W) for u in (.08, v.L - .08)]
    lid(w, P, 40.55, .55, R, W, .3); a, e, o = 3.5, L + .3, 1.7; w.box(a, e, low, F1, 0, o, HS, bottom=False, always=True); w.box(a, e, 39.95, 40.3, o - .2, o, W, always=True); w.quad([(a - .15, 40.3, o + .25), (e + .2, 40.3, o + .25), (e + .2, 41., 0), (a - .15, 41., 0)], w.N(0, .9, .35), R); w.box(a - .15, e + .2, 40.18, 40.3, 0, o + .25, W, 0, always=True)
    m = (a + e) / 2 + .3; w.poly([(m - .9, 40.3), (m + .9, 40.3), (m, 40.95)], o + .3, W); [skin(b, [w.p(m + s * 1.05, 40.28, o + .35), w.p(m, 41.05, o + .35), w.p(m, 41.05, .3), w.p(m + s * 1.05, 40.28, .3)], R, w.N(s, 1, 0)) for s in (-1, 1)]; ftext(w, '655', m, 40.02, .18, o + .03, HD)
    [b.bar(w.p(u, F1, o - .15), w.p(u, 39.95, o - .15), .035, 'dark', 3) for u in (a + .1, m - .75, m + .75, e - .1)]; w.face(m - .5, m + .5, F1, F1 + 2.05, .05, 'dark', P1(1., 2.05, 1, 1, (.45, .36, .25), fw=.24, lit=.6)); stairs(w, m - .75, m + .75, 37., F1, o, 1.1, CO, 4)
    if not b.lod: [(b.bar(w.p(m + s * .75, F1 + .85, o), w.p(m + s * .75, 37.9, o + 1.1), .025, HW, 3), b.bar(w.p(m + s * .75, 37., o + 1.1), w.p(m + s * .75, 37.9, o + 1.1), .025, HW, 3)) for s in (-1, 1)]
    w = b.side(x0, z0, x1, z1, 'w'); F(w, 'enhbeap', low, ev + .3); sash(w, [(2.0, 38.6, .8, 1.9)], W, .1); sash(w, [(4.9, 39.6, .6, .65), (7.2, 39.6, .6, .65)], W, .1, 1, 1); w.box(0, w.L, low, 37.35, 0, .06, HS, bottom=False)
    F(b.side(x0, z0, x1, z1, 'e'), B, low, ev + .3); gend(b.side(x0, z0, x1, z1, 'n'), low, ev + .3, rd - .15, B); b.extrude(rect(-168.6, -135.5, -163.2, z0), low, 41.3, B, R); chim(b, -165.9, -125.2, .55, .55, 44.6, 46.2)
# ---------------------------------------------------------------- Fortunato Anselmo House, 164 South 900 East (way/573002287: "Fortunato Anselmo.jpg", Sofiya Mykhalska, CC BY-SA 3.0, 2014)
br('hans', '#dedad3', '#d6d2ca', .3, .85, .05); en('hansg', '#5a6f70', .7)
def anselmo(b):
    b.m = B = 'enhans'; b.small = .35; W, D = HW, 'enhansg'; G = (.12, .17, .17); dk = dict(glass=(.12, .14, .15)); low, F1, F2, ev, rd = 50.4, 54.25, 57.7, 60.85, 64.55; x0, x1, z0, z1 = 351.2, 366.3, -159.1, -149.7; hipr(b, (x0 - .6, z0 - .6, x1 + .6, z1 + .6), ev, (355.9, -154.6, 361.4, -154.2), rd, RG, W, .22)
    w = b.side(x0, z0, x1, z1, 'e'); L = w.L; hs = [ho(u, F2 + .5, .85, 1.95, B, 1, 2, G, **dk) for u in (1.5, 2.8, 5.9, 7.4)] + [ho(2.7, F1 + .4, 2.0, 2.1, B, 1, 2, G, **dk), Hole(6.0, F1, 1.1, 2.3, 0, .2, P1(1.1, 2.3, 1, 1, (.12, .07, .05), fw=.2, lit=.6), B)]; wall(w, 0, L, low, ev, hs, B); lint(w, hs[:5], W, 0)
    o = 2.4; a, e = 0., 8.0; Q = rect(x1, -157.7, x1 + o, z1); b.extrude(Q, low, F1, B, HS); K = grow(Q, .3); b.extrude(K, 57.0, 57.55, W, 'roof'); b.top(K, 57., W, down=True); q = b.side(x1, -157.7, x1 + o, z1, 'e'); LL = q.L
    for u in (.25, .75, 3.9, 4.35, LL - .7, LL - .25): p = q.p(u, 0, -.25); pst(b, p[0], p[2], F1 + .75, 57., .13, W, 8 if not b.lod else 3); q.box(u - .2, u + .2, F1, F1 + .75, -.45, -.05, W, always=True)
    p = q.p(LL - .25, 0, -.8); pst(b, p[0], p[2], F1, 57., .13, W)
    if not b.lod: [v.dentils(0, v.L, 57.02, 57.16, .3, .4, .26, .5, W) for v in (q, b.side(x1, -157.7, x1 + o, z1, 'n'))]
    for a, c in ((.95, 3.7), (4.55, 5.4)): p0, p1 = q.p(a, 0, -.25), q.p(c, 0, -.25); rl(b, (p0[0], p0[2]), (p1[0], p1[2]), F1, .8, W, .17, .07)
    rl(b, (x1, z1 - .2), (x1 + o - .2, z1 - .2), F1, .8, W, .17, .07); stairs(q, 5.5, LL - .8, 53.3, F1, 0, 1.3, CO, 5); w.box(0, L, low, 53.9, 0, .08, B)
    w = b.side(x0, z0, x1, z1, 'n'); hs = [ho(u, y, .8, 1.9, B, 1, 2, G, **dk) for u, y in ((4.6, F2 + .4), (7., F2 + .4), (9.6, F2 + .4), (7.2, F1 + .8), (9.8, F1 + .8))]; wall(w, 0, w.L, low, ev, hs, B); lint(w, hs, W, 0)
    if not b.lod: h = Hole(2.4, 55.6, .8, 1.4, 1, .1, None); w.poly(h.ring(6), .02, D); w.band(h.ring(8)[2:], h.ring(8, .18)[2:], .07, D); w.face(2.1, 2.7, 55.65, 56.7, .04, 'dark', P1(.6, 1.05, 1, 1, G, arch=1))
    w.box(0, w.L, low, 53.9, 0, .08, B); [F(b.side(x0, z0, x1, z1, d), B, low, ev) for d in 'sw']; dorm(b, 'e', 365.0, -154.4, 2.3, 61.6, 1.15, 2.6, B, D, RG, 'hip', .55, .45, (1.7, .75), 4, 2, G); dorm(b, 'n', 360.4, -158.1, 2.1, 61.5, 1.1, 2.4, B, D, RG, 'hip', .5, .45, (1.5, .7), 4, 2, G); chim(b, 353.9, -150.3, 1.1, .8, 60., 65., B)
# ---------------------------------------------------------------- Frederick A. E. Meyer House, 929 East 200 South, 1873 (way/573002280: HABS UT-51, sheets 1, 2, 4, 5, 6, June 1968, and "Frederick A.E. Meyer House.jpg", P. Kent Fairbanks, August 1968; public domain).
# All pictures are black and white: today's paint is NOT KNOWN. The walls are of wood, so they are boards in a neutral grey-beige, trim a little lighter.
en('hmey', '#b9b3a8', .85, course=.2, block=5., joint=.014, js=.6); en('hmeyt', '#d2cdc3', .8)
def meyer(b):
    b.m = B = 'enhmey'; b.small = .35; W = 'enhmeyt'; low, F1, g = 53.4, 56.05, 55.75; x0, x1, z1 = 486., 493.2, -120.1; zr = -126.4; ev = 63.55; G = (.45, .43, .4); Q = (x0, zr, x1, z1); E = (x1, -129.9, 497.9, -119.9); eE = 61.3
    hipr(b, (x0 - .55, zr - .4, x1 + .55, z1 + .55), ev, (488.4, -123.6, 490.8, -122.9), 64.95, RG, W, .25)
    for d in 'esw':
        w = b.side(*Q, d); L = w.L; F(w, B, low, ev); w.box(0, L, ev - .95, ev - .25, 0, .05, W, bottom=False); [w.box(a, a + .22, low, ev - .9, 0, .05, W, bottom=False) for a in (0, L - .22)] if d != 'e' else None
        if not b.lod: n = {'s': 4, 'e': 3, 'w': 3}[d]; [w.prism(.25 + (L - .5) * k / (n - 1) + e, .1, [(.05, ev - .85), (.18, ev - .75), (.45, ev - .4), (.45, ev - .25), (.05, ev - .25)], W) for k in range(n) for e in (-.1, .1)]
    w = b.side(*Q, 's'); sash(w, [(2.15, 60.1, .8, 2.25), (3.05, 60.1, .8, 2.25), (6.0, 60.1, .85, 2.25)], W, .14, 1, 2, G, .28); P = [(.95, 0), (1.45, .75), (3.6, .75), (4.1, 0)]
    for i, v in enumerate(segs(w, P)): F(v, W, low, 59.15); n = 3 if i == 1 else 1; [v.face(v.L * (k + .12) / n, v.L * (k + .88) / n, 56.75, 58.95, .03, 'dark', P1(v.L / n, 2.2, 1, 2, G, arch=2)) for k in range(n)]
    lid(w, P, 59.3, .55, RG, W, .3)
    # the square porch in the corner of block and wing: fluted wooden columns, a flat roof, panelled double door under a transom
    p = rect(490.3, z1, 493.4, z1 + 1.7); b.extrude(p, low, F1, W, HS); K = grow(p, .15); b.extrude(K, 59.0, 59.55, W, 'roof'); b.top(K, 59., W, down=True); [pst(b, x, z, F1, 59., .14, W, 8) for x in (490.5, 493.2) for z in ((z1 + 1.5, z1 + .2) if not b.lod else (z1 + 1.5,))]; w.box(5.0, 6.9, F1, 58.85, 0, .06, W, bottom=False); w.face(5.3, 6.6, F1 + .05, 58.2, .08, 'dark', P1(1.3, 2.15, 2, 1, G, fw=.2, glass=(.3, .29, .27))); w.face(5.3, 6.6, 58.3, 58.7, .08, 'dark', P1(1.3, .4, 1, 1, G)); ftext(w, '929', 5.95, 58.42, .17, .1, HW)
    # wing of one and a half storeys with a steep dormer, two sashes with keystone hoods, porch roof of concave curve
    w = b.side(*E, 's'); LL = w.L; F(w, B, low, eE); sash(w, [(1.0, 56.4, .85, 2.2), (3.1, 56.4, .85, 2.2)], W, .14, 1, 2, G, .16); w.box(LL - .22, LL, low, eE, 0, .05, W, bottom=False)
    C = [(1.55, 59.0), (1.05, 59.12), (.5, 59.4), (.12, 59.95), (0, 60.05)] if not b.lod else [(1.55, 59.), (0, 60.05)]; [w.quad([(.2, y0, o0), (LL + .1, y0, o0), (LL + .1, y1, o1), (.2, y1, o1)], w.N(0, o0 - o1, y1 - y0), RG) for (o0, y0), (o1, y1) in zip(C, C[1:])]; w.box(.2, LL + .1, 58.85, 59., 1.4, 1.55, W, always=True); [pst(b, *(lambda q: (q[0], q[2]))(w.p(u, 0, 1.45)), F1 - .2, 58.85, .09, W, 6) for u in (LL - .1,)]
    gabr(b, (x1 - .1, -130., E[2] + .35, E[3]), eE, 63.4, 'x', RG, W, .22, '1')
    for a, c in ((0., 1.2), (3.0, LL + .35)): w.box(a, c, eE - .32, eE - .12, 0, .35, W, 0, always=True); w.quad([(a, eE - .12, .35), (c, eE - .12, .35), (c, eE, 0), (a, eE, 0)], w.N(0, .9, .3), RG)      # the eave stops at the dormer, whose window reaches below it
    e = b.side(*E, 'e'); gend(e, low, eE, 63.2, B); dorm(b, 's', x1 + 2.1, E[3] + .05, 1.7, 60.5, 1.0, 1.8, B, W, RG, 'gable', 1.35, .25, (.01, .01)); d = b.side(*E, 's'); d.face(1.78, 2.42, 60.55, 61.95, .1, 'dark', P1(.64, 1.4, 1, 2, G, arch=1))
    if not b.lod: d.band(Hole(2.1, 60.55, .64, 1.4, 1).ring(8)[2:], Hole(2.1, 60.55, .64, 1.4, 1).ring(8, .14)[2:], .13, W); rl(b, (x1 + .6, -125.), (E[2] - .1, -125.), 63.4, .5, 'dark', .16, .03)
    # east gable end: square bay window under a flared roof; behind it a three-part upper window and two small sashes
    P = [(1.2, 0), (1.2, .7), (3.5, .7), (3.5, 0)]; [F(v, W, low, 58.9) for v in segs(e, P)]; e.face(1.35, 3.35, 56.6, 58.7, .73, 'dark', P1(1., 2.1, 1, 2, G), 2, 1); lid(e, P, 59., .6, RG, W, .25); sash(e, [(5.6 + k * .75, 60.2, .62, 1.5) for k in (-1, 0, 1)], W, .1, 1, 2, G, .2); sash(e, [(7.4, 57., .7, 1.5), (9., 57., .7, 1.5)], W, .1, 1, 2, G)
    # west side of block and rear part
    v = b.side(*Q, 'w'); sash(v, [(4.4, 60.1, .85, 2.25)], W, .14, 1, 2, G, .28); K = (x0, -130., E[2], zr); r = b.side(*K, 'w'); F(r, B, low, 62.6); F(b.side(*K, 'n'), B, low, 62.6); F(b.side(*K, 'e'), B, low, 62.6); hipr(b, (x0 - .4, -130.4, E[2] + .4, -125.4), 62.6, (x0 + 1.4, -128.2, E[2] - 1.4, -126.4), 63.55, RP, W, .25); P = [(.5, 0), (1., .7), (2.6, .7), (3.1, 0)]; [F(q, W, low, 59.) for q in segs(r, P)]; [q.face(.12, q.L - .12, 56.7, 58.8, .03, 'dark', P1(.8, 2.1, 1 if q.L < 1 else 2, 2, G)) for q in segs(r, P)]; lid(r, P, 59.1, .5, RG, W, .25); sash(r, [(1.8 + k * .72, 60.2, .6, 1.6) for k in (-1, 0, 1)], W, .1, 1, 2, G, .2)
    [chim(b, *q) for q in ((486.6, -124.6, .6, .6, 63.2, 65.7), (492.4, -125.3, .6, .6, 63.2, 65.5), (491.6, -128.6, .55, .55, 62.8, 65.))]
# ---------------------------------------------------------------- Lewis A. Ramsey House, 128 South 1000 East (way/573001866: "Lewis A Ramsey House.jpg", Pow2clk, CC BY-SA 4.0, 2018)
br('hram', '#b3b4a2', '#a9aa98', .25, .85, .05); en('hrams', '#80523c', .92, 'slate', 1.1); en('hramr', '#78726a', .92, 'slate', 1.6)
def ramsey(b):
    b.m = B = 'enhram'; b.small = .35; W, S, R = HW, 'enhrams', 'enhramr'; low, F1, ev = 60.6, 64.35, 67.0; x0, x1, z0, z1 = 595.2, 609.6, -258.3, -247.2; zr = -253.4
    gabr(b, (599., z0 - .5, x1 + .45, z1 + .3), 66.9, 71.45, 'x', R, W, .3, '1', zr); gabr(b, (594.7, -258.9, 605.8, -246.7), 67., 72.3, 'z', R, W, .25, '01')
    # east front: painted brick below, a skirt of shingles, the shingled gable with a stepped three-part window
    w = b.side(x0, z0, x1, z1, 'e'); L = w.L; c = z1 - zr; hs = [ho(1.6, F1 + 1.2, 1.3, .8, B, 1, 1), Hole(3.75, F1, 1.0, 2.15, 0, .1, P1(1., 2.15, 1, 2, (.42, .04, .05), fw=.12, lit=.6), B), Hole(6.15, F1 + .95, .62, 1.0, 4, .12, P1(.62, 1., 1, 1, WF), B, (.28, .05), None, None, 6)]
    if b.lod: wall(w, 0, L, low, 66.95, hs[:2], B)
    else: w.holes(0, L, low, 66.95, hs, B, 0., W); [w.box(6.15 + a - .1, 6.15 + a + .1, F1 + 1.45 + d - .1, F1 + 1.45 + d + .1, .05, .1, W) for a, d in ((-.5, 0), (.5, 0), (0, -.68), (0, .68))]
    w.poly([(-.1, 67.3), (L + .1, 67.3), (c, 71.3)], .0, S); w.quad([(4.6, 66.85, .5), (L + .3, 66.85, .5), (L + .3, 67.35, .02), (4.6, 67.35, .02)], w.N(0, .5, .5), R); w.box(4.6, L + .3, 66.68, 66.85, 0, .5, W, 0); w.box(0, L, low, 64.25, 0, .08, RS)
    for u, a, y, t in ((c - .98, .75, 68.1, 1.35), (c, 1.0, 68.1, 1.95), (c + .98, .75, 68.1, 1.35)): sash(w, [(u, y, a, t)], W, .13, 1, 1); w.face(u - a / 2, u + a / 2, y + t * .62, y + t, .07, 'dark', P1(a, t * .38, 3, 2, WF, fw=.05))
    # the square bay window at the right
    P = [(7.75, 0), (7.75, .55), (10.7, .55), (10.7, 0)]; [(F(v, S, low + 3.5, 65.15), v.face(0, v.L, 65.15, 66.75, 0, W)) for v in segs(w, P)]; [(w.face(u - .62, u + .62, 65.25, 66.2, .58, 'dark', P1(1.24, .95, 1, 1)), w.face(u - .62, u + .62, 66.2, 66.65, .58, 'dark', P1(1.24, .45, 4, 2, WF, fw=.05))) for u in (8.5, 9.95)]
    # porch at the south end: low pedimented gable on white round columns, red-brown floor and steps on red sandstone piers
    a, e, o = -.3, 4.75, 2.0; p0, p1 = w.p(a, 0, 0), w.p(e, 0, o); xa, xb, za, zb = p0[0], p1[0], p1[2], p0[2]; b.extrude(rect(xa, za, xb, zb), F1 - .3, F1, S, S); b.top(rect(xa, za, xb, zb), F1 - .3, S, down=True); w.box(a, e, low, F1 - .3, .1, o - .25, HD, 0, always=True); [w.box(u, u + .5, low, F1 - .3, o - .5, o, RS, 0, always=True) for u in (a, e - .5, 1.6)]
    [pst(b, *(lambda q: (q[0], q[2]))(w.p(u, 0, o - .3)), F1, 66.35, .13, W, 8) for u in (a + .3, e - .3)]; pst(b, *(lambda q: (q[0], q[2]))(w.p(a + .3, 0, .5)), F1, 66.35, .13, W, 8); w.box(a, e, 66.35, 66.75, o - .45, o - .1, W, always=True); b.side(xa, za, xb, zb, 's').box(0, o, 66.35, 66.75, -.4, -.1, W, always=True)
    gabr(b, (xa - 1.8, za - .3, xb + .3, zb + .35), 66.75, 67.95, 'x', R, W, .22, '1'); w.poly([(a, 66.7), (e, 66.7), ((a + e) / 2, 67.75)], o - .05, S); b.top(rect(xa, za, xb, zb), 66.6, W, down=True); s0, s1 = w.p(a + .15, 0, .2), w.p(a + .15, 0, o - .4); rl(b, (s0[0], s0[2]), (s1[0], s1[2]), F1, .8, W, .17, .07); stairs(w, 2.4, 4.4, 63.6, F1, o, 1.2, S, 4); ftext(w, '128', 3.75, F1 + 2.25, .15, .03, W)
    dorm(b, 's', 603.6, -247.9, 2.3, 68.2, 1.1, 3., S, W, R, 'gable', .55, .3, (1.4, .8), 6, 2); chim(b, 605.6, -256.4, .9, .7, 68., 72.2, HS)
    for d in 'nsw':
        v = b.side(x0, z0, x1, z1, d); F(v, B, low, ev); v.box(0, v.L, low, 64.25, 0, .08, RS, bottom=False)
        if d != 'w': k = (600.25 - x0) if d == 's' else (x1 - 600.25); v.poly([(k - 5.2, 67.), (k + 5.2, 67.), (k, 72.)], .02, S)
    b.extrude(rect(590.8, -257.6, x0, z1), low, 67.1, B, R)
# ---------------------------------------------------------------- Frank M. Orem House, 274 South 1200 East (way/504077497: "Frank M. Orem House.jpg", Stephaniet, CC BY-SA 3.0, 2013)
br('hore', '#a95d42', '#9c5139', .25)
def orem(b):
    b.m = B = 'enhore'; b.small = .4; W = HC; low, F1, F2, ev, rd = 91., 96.05, 99.65, 102.25, 105.5; x0, x1, z0, z1 = 1075.4, 1091.2, 114.5, 125.5; X, Z, r = 1089.6, 123.9, 1.85
    hipr(b, (x0 - .7, z0 - .6, x1 + .6, z1 + .6), ev, (1080.2, 120., 1086.4, 120.2), rd, RG, W, .25); w = b.side(x0, z0, x1, z1, 'e'); L = w.L; n = 12 if not b.lod else 6; A = (-.25, math.pi / 2 + .25)
    hs = [ho(4.4, F2 + .7, 1.0, 1.6, B, 1, 2, WF), ho(6.8, F2 + .7, 1.0, 1.6, B, 1, 2, WF), ho(4.1, F1 + .7, 1.9, 1.7, B, 1, 2, CF, fw=.1), Hole(6.9, F1, 1.9, 2.3, 0, .15, P1(1.9, 2.3, 3, 1, (.42, .25, .11), fw=.14, lit=.8), W), ho(9.4, F1 + 1., 1.1, 1.3, B, 1, 1, WF)]; wall(w, 1.6, L, low, ev, hs, B); lint(w, hs[:3] + hs[4:], W, .2); w.box(1.6, L, F2 + .3, F2 + .5, 0, .06, W); w.box(1.6, L, ev - .7, ev - .25, 0, .08, W, bottom=False); w.dentils(1.6, L, ev - .4, ev - .25, .08, .22, .26, .5, W)
    b.lathe(X, Z, [(r, low), (r, ev)], B, n, *A); b.lathe(X, Z, [(r + .06, F2 + .3), (r + .06, F2 + .5)], W, n, *A) if not b.lod else None; b.lathe(X, Z, [(r + .08, ev - .7), (r + .08, ev - .25), (r + .75, ev - .1), (r + .75, ev + .12)], W, n, *A); b.lathe(X, Z, [(r + .75, ev + .12), (.0, ev + 1.9)], RG, n, *A)
    for a in (.35, 1.2): v = b.radial(X + r * math.cos(a), Z + r * math.sin(a), math.cos(a), math.sin(a), .5); sash(v, [(.5, F2 + .7, .8, 1.6), (.5, F1 + .7, .8, 1.7)], W, .1)
    s = b.side(x0, z0, x1, z1, 's'); s.face(0, s.L - 1.6, low, ev, 0, B); [F(b.side(x0, z0, x1, z1, d), B, low, ev) for d in 'nw']
    # the deep porch along the front that turns the south corner in a quarter circle
    q = 3.9; cx, cz = 1090.3, 124.4; m = 7 if not b.lod else 3; arc = [(cx + q * math.cos(math.pi / 2 * k / m), cz + q * math.sin(math.pi / 2 * k / m)) for k in range(m + 1)]; O = [(cx + q, z0 + .2)] + arc + [(cx - 2.6, cz + q)]; I = [(cx - 2.6, z1), (x1, z1), (x1, z0 + .2)]; Q = cw(O + I); b.extrude(Q, low, F1, B, HS); lo = cw([(x + (.3 if x > cx + .01 or i == 0 else 0) * 1., z + (.3 if z > cz + .5 else 0)) for i, (x, z) in enumerate(O)] + I); b.extrude(lo, 98.95, 99.45, W, 'roof'); b.top(lo, 98.95, W, down=True)
    qf = b.side(x1, z0 + .2, cx + q, cz, 'e'); stp = (qf.L - 7.6, qf.L - 5.2)
    for x, z in ((cx + q - .3, z0 + .5), (cx + q - .3, cz - 4.45), (cx + q - .3, cz - 1.9), (cx + (q - .3) * .72, cz + (q - .3) * .72), (cx - .2, cz + q - .35), (cx - 2.3, cz + q - .35)): b.box(x, F1, z, .55, 2.7, .55, B, 0, a=0. if abs(x - cx - (q - .3) * .72) > .1 else math.pi / 4); b.box(x, 98.75, z, .72, .2, .72, W, a=0. if abs(x - cx - (q - .3) * .72) > .1 else math.pi / 4)
    pts = O[1:] if not b.lod else O[1:]; seg_ = [((cx + q, cz - 4.45), (cx + q, cz))] + list(zip(pts, pts[1:])) + [((cx + q, z0 + .2), (cx + q, cz - 7.2))]
    for a, c in seg_:
        v = b.wall(c, a) if False else b.wall(*((a, c) if (lambda t: (t.n[0] * ((a[0] + c[0]) / 2 - cx + 1) + t.n[1] * ((a[1] + c[1]) / 2 - 118)) > 0)(b.wall(a, c)) else (c, a))); v.box(0, v.L, F1, 96.85, -.3, 0, B, 0, sides=False, always=True); v.box(-.02, v.L + .02, 96.85, 97., -.36, .06, W, always=True)
    e0 = b.side(x1, z0, cx + q, z1, 'e'); u0, u1 = z1 - (cz - 4.45) + .3, z1 - (cz - 7.2) - .1; stairs(e0, u0, u1, 95., F1, 0, 1.9, CO, 6)
    for u in (u0 - .3, u1 + .3):
        e0.box(u - .3, u + .3, low, 96.5, 0, 1.6, B, W, bottom=False, always=True)
        if not b.lod: p = e0.p(u, 0, 1.2); b.lathe(p[0], p[2], [(.1, 96.5), (.12, 96.6), (.32, 96.95), (.36, 97.1), (0, 97.05)], HS, 8)
    dorm(b, 'e', 1090.4, 120.1, 3., 102.9, 1.4, 3., W, W, RG, 'hip', .7, .4, (2., .9), 4, 1); dorm(b, 'w', 1076.2, 119.8, 3., 102.9, 1.4, 3., W, W, RG, 'hip', .7, .4, (.01, .01)); chim(b, 1082.3, 115.4, .8, .8, 102.4, 106.2); chim(b, 1087.3, 124.2, .8, .8, 102.4, 106.)
# ---------------------------------------------------------------- Carl M. Neuhausen House, 1265 East 100 South (way/573002050: "Carl M. Neuhausen House - 1265 East 100 South 84102 Salt Lake City Utah USA.jpg", Jonathan Mauer, CC BY-SA 3.0, 2012)
br('hneu', '#a5644b', '#96573f', .25); en('hneut', '#8d8263', .85, 'concrete', 2.4)
def neuhausen(b):
    b.m = B = 'enhneu'; b.small = .4; T, D = 'enhneut', HD; low, F1, F2, ev, rd = 93.6, 97.5, 100.9, 104.1, 109.5; x0, x1, z0, z1 = 1292.9, 1303.6, -379.2, -362.9; xm = 1298.1; zf = -361.7; G = (.13, .11, .08)
    hipr(b, (x0 - .5, z0 - .4, x1 + .4, z1 + .7), ev, (1297.9, -374.2, 1298.2, -366.6), rd, RG, D, .25); [F(b.side(x0, z0, x1, z1, d), B, low, ev) for d in 'new']
    # east half: the Dutch gable with its double-S outline and scrolled coping
    w = b.side(xm, z1 - 2., x1, zf, 's'); L = w.L; c = L / 2; half = [(c - .02, 103.6), (c - .02, 104.2), (c - .35, 104.35), (c - .5, 105.), (c - .95, 105.5), (c - 1.35, 106.1), (c - 1.4, 106.75), (c - 1.75, 106.9), (c - 1.8, 107.5), (c - 1.95, 108.1), (c - 2.3, 108.6), (c, 108.95)] if False else None
    prof = [(L / 2, 103.7), (L / 2, 104.2), (2.35, 104.35), (2.3, 104.9), (2.0, 105.45), (1.6, 105.85), (1.45, 106.3), (1.5, 106.7), (1.15, 106.8), (1.1, 107.3), (.9, 107.85), (.5, 108.3), (0, 108.5)] if not b.lod else [(L / 2, 103.7), (L / 2, 104.2), (1.5, 106.4), (.9, 107.9), (0, 108.5)]
    ring = [(0, low), (L, low)] + [(c + u, y) for u, y in prof] + [(c - u, y) for u, y in prof[-2::-1]]; hs = [ho(c, 105.3, .6, 1.3, B, 1, 2, G, 1), Hole(c - 1.05, F2 + .55, .8, 1.75, 0, .12, P1(.8, 1.75, 1, 2, G), T), Hole(c, F2 + .55, 1.0, 1.75, 0, .12, P1(1., 1.75, 1, 2, G), T), Hole(c + 1.05, F2 + .55, .8, 1.75, 0, .12, P1(.8, 1.75, 1, 2, G), T)]
    if b.lod: w.poly(ring, 0, B); panes(w, hs)
    else:
        pierced(w, ring, hs, B); up = ring[2:]; w.edge(up, -.35, .1, D, closed=False); inn = [(c + (u - c) * .93, y - .16) for u, y in up]; w.band(inn, up, .1, D); w.edge(inn, 0, .1, D, True, closed=False)
        [w.face(*q, .04, T) for q in ((c - 1.75, c + 1.75, F2 + .3, F2 + .53), (c - 1.75, c + 1.75, F2 + 2.32, F2 + 2.6), (c - 1.75, c - 1.47, F2 + .53, F2 + 2.32), (c + 1.47, c + 1.75, F2 + .53, F2 + 2.32), (c - .64, c - .51, F2 + .53, F2 + 2.32), (c + .51, c + .64, F2 + .53, F2 + 2.32))]; q = [(c - .75, F2 + 2.6), (c + .75, F2 + 2.6)] + [(c + .75 * math.cos(k * math.pi / 6), F2 + 2.6 + .45 * math.sin(k * math.pi / 6)) for k in range(1, 6)]; w.poly(q, .05, T); w.box(c - 1.85, c + 1.85, F2 + 2.58, F2 + 2.7, 0, .16, D)
        [w.box(c + s * .5 - .1, c + s * .5 + .1, 104.7 + k * .5, 104.95 + k * .5, 0, .06, T) for s in (-1, 1) for k in range(5)]; [w.boss(c + e, 100.95, .12, .3, 0, .06, D) for e in (-1.8, -.6, .6, 1.8)]
    w.quad([(L, 104., -.35), (0, 104., -.35), (c - 1.5, 106.4, -.35), (c + 1.5, 106.4, -.35)], w.N(0, 0, -1), B); w.quad([(c + 1.5, 106.4, -.35), (c - 1.5, 106.4, -.35), (c - .4, 108.35, -.35), (c + .4, 108.35, -.35)], w.N(0, 0, -1), B); gabr(b, (xm + .1, -366., x1 + .1, zf - .3), 104., 107.9, 'z', RG, D, 0., ''); [F(b.side(xm, z1 - 2., x1, zf, d), B, low, 104.1) for d in 'ew']
    # square tan bay window with one very large pane
    P = [(c - 1.75, 0), (c - 1.75, .8), (c + 1.75, .8), (c + 1.75, 0)]; [F(v, T, low, 100.35) for v in segs(w, P)]; [w.box(c - 1.75, c + 1.75, low, 97.7, .8, .84, B, bottom=False)]; w.face(c - .95, c + .95, 98.1, 100., .83, 'dark', P1(1.9, 1.9, 1, 1, G, fw=.08)); [w.face(c + s * 1.35 - .24, c + s * 1.35 + .24, 98.1, 100., .83, 'dark', P1(.48, 1.9, 1, 1, G)) for s in (-1, 1)]; w.box(c - 1.95, c + 1.95, 100.35, 100.65, 0, 1.0, D, always=True)
    # west half set back, two small sashes under dark eaves; the deep porch with its balcony parapet of pierced panels
    w = b.side(x0, z0, x1, z1, 's'); LL = xm - x0; hs = [Hole(u, F2 + .9, .8, 1.35, 0, .12, P1(.8, 1.35, 1, 2, G), T, (.18, .04)) for u in (1.6, 2.9)]; w.holes(0, LL, low, ev, hs, B, 0., T) if not b.lod else wall(w, 0, LL, low, ev, hs, B); w.box(0, LL, ev - .4, ev - .2, 0, .2, D)
    K = (x0 + .2, z1, xm + .3, -359.6); p = b.side(*K, 's'); PL = p.L; b.extrude(rect(*K), low, F1, B, HS); b.extrude(rect(*K), 99.75, 100.3, T, HS); b.top(rect(*K), 99.75, T, down=True); C = grow(rect(*K), .15); b.extrude(C, 100.3, 100.45, D, D); w.face(2., 3.4, F1, F1 + 2.2, .04, 'dark', P1(1.4, 2.2, 2, 1, (.05, .04, .04), fw=.18, lit=.6))
    for d in 'sew':
        v = b.side(*K, d); v.box(0, v.L, 100.45, 101.25, -.22, 0, T, always=True); v.box(-.05, v.L + .05, 101.2, 101.32, -.28, .06, D)
        if not b.lod and d != 'w': n = 3 if d == 's' else 2; [v.box(v.L * (k + .5) / n - .06, v.L * (k + .5) / n + .06, 100.5, 101.2, 0, .08, T) for k in range(-1 + 1, n)]; [v.disc(v.L * (k + 1) / (n + 1) + e, 100.85, .17, 0, .03, D, 8) for k in range(n) for e in (-.4, 0, .4)]
    if not b.lod: p.boss(PL - .3, 100.85, .25, .28, 0, .2, T, 8)
    ftext(p, '1265', PL / 2, 99.92, .2, .03, HW, 'DejaVu Serif'); [(p.box(u - .35, u + .35, F1, 98.4, -.6, 0, B, T, always=True), [pst(b, *(lambda q: (q[0], q[2]))(p.p(u + e, 0, -.3)), 98.4, 99.75, .11, D, 8) for e in (-.17, .17)]) for u in (.4, 2.3, PL - .4)]; p.box(.7, 2., F1, 98.25, -.4, -.1, B, T, always=True); stairs(p, 2.75, PL - .8, 96.5, F1, 0, 1.7, 'enhred2', 6); [p.box(u - .25, u + .25, low, 97.3, .2, 1.7, T, bottom=False, always=True) for u in (2.6, PL - .55)]
    # west and east: a cross gable, a polygonal bay and chimneys by the lidar only, plain
    gabr(b, (x0 - .3, -377.4, 1297.9, -373.8), 105.6, 107.8, 'x', RG, D, .2, '0'); v = b.side(x0, -377.1, 1297., -374.1, 'w'); gend(v, ev - .1, 105.8, 107.5, B); [F(b.side(x0, -377.1, 1297., -374.1, d), B, ev, 105.8) for d in 'ns']; q = cw([(x1 - .1, -372.8), (1304.6, -372.8), (1305.3, -371.6), (1305.3, -369.4), (1304.6, -368.2), (x1 - .1, -368.2)]); b.extrude(q, low, 106.6, B, None); b.frustum(grow(q, .25), 106.6, [(1300., -370.5)], 109., RG); b.top(grow(q, .25), 106.6, D, down=True)
    [chim(b, *k) for k in ((1293.4, -371., .8, 1., 103.5, 109.9), (1302.3, -377.2, .8, .8, 103., 109.4))]
# ---------------------------------------------------------------- Tenth East Senior Center, 237 South 1000 East (way/339480259: "Tenth East Senior Center.jpg", Dclemens1971, CC BY 4.0, October 2026)
en('hsen', '#b3aea6', .92, 'concrete', 2.4, course=.4, block=.4, joint=.03, js=.9, alt=lin('#a39e96'), var=.4); en('hsenc', '#5f8a7c', .65, 'metal', 2.); en('hsenb', '#6b5a48', .7, 'metal', 2.); en('hsens', '#d8d5cd', .85)
def senior(b):
    b.m = B = 'enhsen'; b.small = .4; C, S = 'enhsenc', 'enhsens'; low, RY = 54.6, 62.7; O = [(667.3, 1.), (715.8, 1.), (715.8, 16.), (694.4, 16.), (694.4, 56.), (668.4, 56.), (668.4, 16.), (667.3, 16.)]; b.top(cw(O), RY - .08, 'roofwhite'); b.top(cw(O), RY - .75, S, down=True); BZ = dict(frame=(.09, .07, .05), glass=(.13, .14, .15), fw=.07)
    for w in b.walls(cw(O)):
        F(w, C, RY - .75, RY)
        if not b.lod: n = max(1, round(w.L / 1.35)); q = w.L / n; [w.box(q * k + .08, q * (k + 1) - .08, RY - .66, RY - .1, 0, .04, C if k * 7 % 5 else 'enhsenb') for k in range(n)]
        w.box(-.02, w.L + .02, RY - .06, RY, -.3, .05, 'dark', always=True)
    I = [(668.8, 2.5), (714.3, 2.5), (714.3, 14.5), (692.9, 14.5), (692.9, 54.5), (669.9, 54.5), (669.9, 16.), (668.8, 16.)]; T = RY - .75
    for w in b.walls(cw(I)):
        if w.n[0] < -.9 and w.L > 30:                                                                              # west front, u from the north: recessed band of dark windows over a low white parapet, then blocks, the tall bronze slot with the door, blocks again
            L = w.L; a, c, d = 4., 21., 30.; w.face(0, a, low, T, 0, B); w.face(c, d - 1.4, low, T, 0, B); w.face(d + 1.4, L, low, T, 0, B); w.face(a, c, low, 60.3, 0, S); w.quad([(a, 60.3, -.9), (c, 60.3, -.9), (c, 60.3, 0), (a, 60.3, 0)], (0, 1, 0), S); w.face(a, c, 60.3, T, -.9, 'dark', P1(1.7, T - 60.3, 1, 1, **{**BZ, 'lit': .4}), 10, 1); [w.box(u - .08, u + .08, 60.3, T, -.5, -.3, S) for u in np.arange(a + 1.7, c, 3.4)]
            w.face(d - 1.4, d + 1.4, 58.6, T, -.7, 'dark', P1(1.4, T - 58.6, 1, 2, **{**BZ, 'lit': .7}), 2, 1); [w.quad([(u, low, -.9), (u, low, 0), (u, T, 0), (u, T, -.9)], w.N(e, 0, 0), B) for u, e in ((a, 1), (d - 1.4, 1), (c, -1), (d + 1.4, -1))]; w.box(d - 2., d + 2., low, 58.6, -.7, 1.3, CO, bottom=False, always=True); w.box(d - 2.2, d + 2.2, low, 58.4, 1.3, 1.7, CO, bottom=False, always=True)
        else: F(w, B, low, T)
    Q = rect(674.6, 13.2, 692.2, 40.3); b.extrude(Q, RY - .1, 64.75, S, 'roofwhite'); units(b, [(683.6, 3.6, 2.4, 3., 64.), (683., 9.6, 1.8, 1.6, 64.), (675., 47.6, 1.4, 1.8, 64.), (675., 52., 1.4, 1.4, 64.)], RY - .08)
# ---------------------------------------------------------------- Keyser-Cullen House, 941 East 500 South (way/506855000: "Keyser-Cullen House.jpg", Pow2clk, CC BY-SA 4.0, 2018). The aerial photo of 2023 has a very light roof on the west part where the picture of 2018 shows dark shingles and solar panels: made light, without panels.
en('hkey', '#dccba4', .92, 'plaster', 3., grime=.2); en('hkeyg', '#1f2f2d', .75); en('hkeyb', '#8a5a48', .9)
def keyser(b):
    b.m = B = 'enhkey'; b.small = .35; W, D = HW, 'enhkeyg'; low, F1, F2, ev = 42.6, 46.2, 49.35, 52.; x0, x1, z0, z1 = 521.3, 532.6, 587.2, 600.1; R = 'enhkeyr'; g0, g1, zg = 532.4, 538.2, 601.9
    hipr(b, (x0 - .4, z0 - .4, g0 + 1., z1 + .45), ev, (524.7, 591., g0 + 1., 596.5), 54.2, RP, W, .22); w = b.side(x0, z0, x1, z1, 's'); L = w.L; F(w, B, low, ev); U = (2.2, 4.1, 6.6, 8.7); sash(w, [(u, F2 + .75, .85, 1.55) for u in U], W, .1, 2, 2, hood=.18)
    for u in U: [w.box(u + s * .82 - .23, u + s * .82 + .23, F2 + .7, F2 + 2.35, 0, .05, D, bottom=False) if not b.lod else w.face(u + s * .82 - .23, u + s * .82 + .23, F2 + .7, F2 + 2.35, .03, D) for s in (-1, 1)]
    for u in (3.4, 6.2, 8.4): w.box(u - .72, u + .72, F1, F1 + 2.35, 0, .05, W, bottom=False); w.face(u - .62, u + .62, F1 + .02, F1 + 2.25, .07, 'dark', P1(1.24, 2.2, 2, 3, WF, fw=.1, lit=.6)); [w.face(u + s * .98 - .22, u + s * .98 + .22, F1 + .05, F1 + 2.25, .04, D) for s in (-1, 1)]
    w.box(10.0, 11.0, F1, F1 + 2.3, 0, .06, W, bottom=False); w.face(10.1, 10.9, F1, F1 + 2.2, .08, 'dark', P1(.8, 2.2, 1, 2, (.1, .12, .11), fw=.14, lit=.6))
    # the deep porch under a dark lean-to roof, white panelled posts, brick floor
    o = 2.3; w.box(-.5, L, low, F1, 0, o, 'enhkeyb', bottom=False, always=True); w.quad([(-.8, 48.75, o + .3), (L, 48.75, o + .3), (L, 49.55, 0), (-.8, 49.55, 0)], w.N(0, .9, .3), RG); w.box(-.8, L, 48.5, 48.75, 0, o + .3, W, 0, always=True); w.s.tri([w.p(-.8, 48.75, 0), w.p(-.8, 48.75, o + .3), w.p(-.8, 49.55, 0)], w.N(-1, 0, 0), W)
    for u in (-.2, 3.1, 6.4, 9.7): p = w.p(u, 0, o - .25); pst(b, p[0], p[2], F1, 48.5, .13, W, 4); w.box(u - .2, u + .2, F1, F1 + .6, o - .45, o - .05, W)
    p0, p1 = w.p(-.35, 0, .1), w.p(-.35, 0, o - .3); rl(b, (p0[0], p0[2]), (p1[0], p1[2]), F1, .8, W, .2, .08)
    # east wing with its gable to the street and the flat two-storey bay before it
    gabr(b, (g0 - .4, 589., g1 + .4, zg + .4), ev, 54.35, 'z', RG, D, .25, '1'); v = b.side(g0, z0, g1, zg, 's'); gend(v, low, ev + .1, 54.15, B); [F(b.side(g0, z0, g1, zg, d), B, low, ev) for d in 'ew']; c = v.L / 2; q0 = (c - 2.1, c + 2.1); v.box(*q0, low, 51.9, 0, 1.2, B, 0, bottom=False, always=True); sash(b.side(g0 + c - 2.1, zg, g0 + c + 2.1, zg + 1.2, 's'), [(2.1 + s * .95, y, 1.05, 1.85) for s in (-1, 1) for y in (F1 + .5, F2 + .5)], W, .1); v.box(q0[0] - .05, q0[1] + .05, 48.9, 49.1, 1.2, 1.28, W)
    v.box(q0[0] - .2, q0[1] + .2, 51.8, 52., 0, 1.4, W, 0, always=True); t = [v.p(q0[0] - .2, 52., 1.4), v.p(q0[1] + .2, 52., 1.4), v.p(q0[1] + .2, 52., 0), v.p(q0[0] - .2, 52., 0)]; r0, r1 = v.p(c - 1.2, 52.55, 0), v.p(c + 1.2, 52.55, 0); skin(b, [t[0], t[1], r1, r0], RG, v.N(0, 1, 1)); skin(b, [t[0], t[3], r0], RG, v.N(-1, 1, 0)); skin(b, [t[1], t[2], r1], RG, v.N(1, 1, 0))
    if not b.lod:
        for s in (-1, 1): [v.quad([(c + s * a, y, .1), (c + s * (a - .5), y + .38, .1), (c + s * (a - .62), y + .12, .1), (c + s * (a - .2), y - .16, .1)][:: -1 if s > 0 else 1], v.N(), D) for a, y in ((2.3, 52.75), (1.75, 53.2), (1.2, 53.6), (.75, 53.95))]; v.disc(c + s * 1.0, 53.05, .22, .04, .1, D, 8)
        v.box(c - .06, c + .06, 53., 54.1, .04, .14, D); v.box(c - 1.3, c + 1.3, 53.3, 53.42, .04, .12, D)
    # north wing, the low part to the east, the tall chimney with its flared top
    [F(b.side(x0, z0, x1, z1, d), B, low, ev) for d in 'nw']; K = (525.4, 582.2, 535., z0); [F(b.side(*K, d), B, low, 51.4) for d in 'new']; b.side(*K, 'n').gable(0, 9.6, 51.4, 2.2, 0, B); gabr(b, (525., 581.8, 535.4, 591.), 51.3, 53.85, 'z', RG, W, .22, '0'); b.extrude(rect(g1, 587., 540.4, 592.), low, 49.4, B, RG); b.box(526.8, 53.4, 597.2, .75, 2.5, .75, B); b.frustum(rect(526.42, 596.82, 527.18, 597.58), 55.6, rect(526.25, 596.65, 527.35, 597.75), 56.2, B, 'roofdark'); chim(b, 531.2, 590.7, .6, .6, 53.9, 55.4, B)
LANDMARKS = [
    L_('fire_station_8', 'Former Fire Station No. 8', (1318.2, 78.), 106.9, fire, [(1334, 78, 107.6), (1318, 89, 106.9), (1303, 80, 105.7)], [133337037], [rect(1306.2, 70.4, 1331.8, 85.5)]),
    L_('mcallister_house', 'James G. McAllister House', (1220., 184.), 102.2, mcallister, [(1229, 184, 102.4), (1219, 173, 102.1), (1212, 184, 101.3)], [504916049], [rect(1215., 175.2, 1225., 193.2)]),
    L_('baldwin_house', 'Charles Baldwin House', (1152., 1.), 97.2, baldwin, [(1141, 1, 96.7), (1152, 10, 97.4), (1164, 1, 97.8)], [504077479], [rect(1143.8, -4.7, 1161.5, 6.5)]),
    L_('nelden_house', 'William A. Nelden House', (1085.5, -296.), 84.5, nelden, [(1085, -310, 84.6), (1072, -296, 83.9), (1098, -296, 84.9)], [573002433], [rect(1074.8, -307.2, 1096., -285.2)]),
    L_('almon_covey_house', 'Almon A. Covey House', (1190.5, -368.), 91.6, acovey, [(1190, -356.5, 91.2), (1179, -369, 90.9), (1201, -369, 91.8)], [573002341], [rect(1182.2, -378.8, 1199., -357.8)]),
    L_('hyrum_covey_house', 'Hyrum T. Covey House', (1212.5, -368.), 92.4, hcovey, [(1212, -355.5, 92.2), (1201, -369, 91.8), (1223, -369, 92.7)], [573002339], [rect(1204.2, -379., 1220.8, -357.)]),
    L_('armstrong_mansion', 'Armstrong Mansion', (-125., -371.), 46.7, armstrong, [(-125, -356.5, 46.3), (-111, -368, 46.7), (-138, -368, 46.6)], [595951343], [rect(-133.4, -379.2, -116., -360.2), rect(-126.6, -381.8, -117.4, -375.), rect(-135.6, -368.8, -132., -360.8)]),
    L_('bamberger_house', 'Simon Bamberger House', (-252., -369.), 43.9, bamberger, [(-251, -354, 43.8), (-243.5, -368, 44.2), (-263, -368, 43.)], [595951829], [rect(-257.2, -379.4, -246.6, -357.4), rect(-260.2, -382.2, -254.8, -372.8)]),
    L_('royle_house', 'Royle House', (-220.6, -367.), 45., royle, [(-220, -354, 44.6), (-212, -367, 45.4), (-231, -367, 44.9)], [595951323], [rect(-228.1, -374.3, -213.2, -357.4), rect(-224., -378.6, -215.2, -373.)]),
    L_('langton_house', 'James and Susan R. Langton House', (-194.6, -296.), 44.1, langton, [(-194, -312, 44.1), (-185.5, -296, 44.3), (-203, -283, 44.1)], [595952042], [rect(-201.6, -307.6, -187.7, -284.4)]),
    L_('armista_apartments', 'Armista Apartments', (-411.5, -382.), 39., armista, [(-411, -356.5, 38.9), (-402, -382, 39.2), (-411, -408, 40.4)], [595951776], [rect(-418.4, -404.2, -404.6, -359.8)]),
    L_('cornell_apartments', 'Cornell Apartments', (-303., -295.5), 40.1, cornell, [(-314, -295, 39.5), (-303, -275.5, 39.9), (-293, -295, 40.6)], [595951296, 595951518], [rect(-311.4, -311.8, -296.3, -278.9)]),
    L_('beattie_house', 'Jeremiah Beattie House', (-165.9, -126.), 37.1, beattie, [(-166, -115, 36.8), (-160, -126, 37.2), (-172.5, -126, 37.)], [595951667], [rect(-170., -131.8, -161.8, -117.8), rect(-168.8, -135.7, -163., -131.)]),
    L_('anselmo_house', 'Fortunato Anselmo House', (359., -154.4), 53.1, anselmo, [(371, -154, 53.4), (359, -163, 53.1), (359, -146, 53.1), (347.5, -154, 52.9)], [573002287], [rect(350.5, -159.8, 369.2, -149.)]),
    L_('meyer_house', 'Frederick A. E. Meyer House', (492., -125.), 55.8, meyer, [(491, -115.5, 55.7), (501, -122, 55.9), (482.5, -122, 55.6)], [573002280], [rect(485., -130.6, 498.6, -118.)]),
    L_('ramsey_house', 'Lewis A. Ramsey House', (601., -252.8), 63.2, ramsey, [(614.5, -253, 63.6), (601, -242.5, 62.8), (601, -262, 63.2)], [573001866], [rect(590.6, -258.9, 611.9, -246.7)]),
    L_('orem_house', 'Frank M. Orem House', (1084., 120.), 94.6, orem, [(1097, 120, 95.1), (1084, 131, 94.7), (1071.5, 120, 93.7)], [504077497], [rect(1074.6, 113.8, 1094.6, 128.6)]),
    L_('neuhausen_house', 'Carl M. Neuhausen House', (1298.4, -370.), 96.6, neuhausen, [(1298, -356.5, 96.5), (1290, -368, 96.2), (1307.5, -375, 96.9)], [573002050], [rect(1292.3, -379.7, 1305.5, -359.4)]),
    L_('senior_center', 'Tenth East Senior Center', (688., 25.), 59., senior, [(664, 25, 58.9), (680, 59, 58.), (700, 30, 59.3), (690, -2, 59.3)], [339480259], [rect(667.2, .8, 716., 16.2), rect(668.2, 16., 694.6, 56.2)]),
    L_('keyser_cullen_house', 'Keyser-Cullen House', (530., 593.), 45.6, keyser, [(530, 607, 45.7), (518.5, 595, 44.8), (542, 603, 46.3), (530, 580, 45.4)], [506855000], [rect(520.4, 581.8, 540.6, 603.4)]),
]
