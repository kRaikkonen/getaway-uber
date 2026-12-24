"""City Creek Center's west parking entrance: the ramp in the middle of West Temple beside Nordstrom, open to the south, both lanes, down under the crossing.
What each part is based on:
  Lidar 0.5 m (2013-23, on disk): place, width (7.7 m) and fall of the ramp to z -447.8, heights of parapets, cap, crossing and planter, the sign's arm (24.2) and top (26.2), the two trees and bushes.
  Aerial photo 0.4 m (NAIP, on disk): colours of floor, cap and paving, the yellow lines on both sides, the hatched wedge south of the mouth, the planter's outline.
  "City creek center parking construction.jpg" (Paul Sableman, 2010, Wikimedia Commons, looked at): the walls with a thin reddish joint under the coping and a lower plinth along the
    street, the dark railing (double end posts, broad top rail, second rail, thin slanting blades like grass), the sign at the south end of the east wall: post with a ball, blue panel with a
    curved top, P in a white ring, WEST, red disc with a white arrow, arms over the way in with CITY CREEK standing on them, under them a red-brown tube 7'-6" CLEARANCE.
  "Salt Palace - 12 September 2012.JPG" (Mangoman88, Commons, looked at): the panel's back, deep blue with light blue blades of grass; the railing close up.
  "Slc marriott city creek.jpg" (Commons, looked at): the panel's narrow side is grey, the tube hangs on two chains, nothing is written on its back.
  "City creek nordstrom.jpg" (Ricardo630) and two pictures by John Martin K (Commons, looked at): the median's low pale planter wall with shrubs; no way in for cars in Nordstrom's wall.
  OpenStreetMap: node 3701656330 (entrance, maxheight 7'4"; the sign of 2010 says 7'-6", which is what is written here), tunnel way 1030759145, garden way 1235226294, crossing island 1353412417.
Estimates: everything behind the portal (length, bay for turning, ceiling, lamps, dark walls; see tools/city/below/citycreek_west.json), the depth of the portal's beam, spacing of the blades.
Left out because no source shows them: a bar or lamps on the portal's face, barriers and ticket posts, the small red sign at the foot of the panel (unreadable)."""
import json, os, math, random
import numpy as np, kit
from kit import mat, rect, Wall
W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../city/below/citycreek_west.json'), encoding='utf8'))
G0 = 15.5                                                     # the landmark's own nought lies below the tunnel's floor (kit.foot would carry every wall near it into the ground)
mat('ccwfloor', (.37, .355, .315), .92, 'concrete', 3., course=4.6, block=3.85, joint=.014, js=.35, grime=.7); mat('ccwwall', (.41, .385, .335), .88, 'concrete', 3., course=40., block=3.65, joint=.012, js=.4, grime=.6)
mat('ccwcope', (.45, .425, .37), .85, 'concrete', 2.6, course=40., block=3.65, joint=.01, js=.35, grime=.4); mat('ccwred', (.27, .125, .08), .85, 'plaster', 2.); mat('ccwrail', (.030, .026, .022), .45, 'none', 9., metal=.4, grime=.3)
mat('ccwin', (.33, .32, .30), .9, 'concrete', 3., course=40., block=5., joint=.012, js=.3, grime=.7); mat('ccwend', (.10, .10, .10), .9, 'concrete', 3.); mat('ccwtan', (.35, .255, .165), .9, 'concrete', 2., course=.2, block=.2, joint=.006, js=.3, grime=.4)
mat('ccwsoil', (.085, .06, .042), 1., 'concrete', 2.2); mat('ccwyellow', (.56, .37, .05), .75, 'asphalt', 3., grime=.6); mat('ccwpale', (.62, .62, .59), .6, 'plaster', 3., grime=.2)
mat('ccwblue', (.012, .062, .27), .42, 'none', 9., grime=.15); mat('ccwsky', (.10, .30, .58), .5, 'none', 9., grime=.1); mat('ccwstop', (.42, .018, .016), .45, 'none', 9., grime=.1); mat('ccwtube', (.17, .042, .026), .5, 'none', 9., grime=.3); mat('ccwgrey', (.23, .235, .24), .5, 'none', 9.)

XW, XE, ZM, ZP = -2022.15, -2014.45, -411.6, -449.6           # inner faces of the walls, mouth, face of the portal
WO, WL, EO = -2022.50, -2022.85, -2013.75                     # west wall's outer face, its plinth's; east wall's outer face
LINE = [(z, y) for s in W['floor'] for _, z, y in s['line']]
def floor(z): p = sorted(LINE); return float(np.interp(z, [q[0] for q in p], [q[1] for q in p]))
def street(x, z):
    """The city's street there (tools/city/below/citycreek_west_ground.py puts it at the survey's height)."""
    if kit.city_ground(0, 0) is None: return 21.6
    a, x0, z0, _ = kit._G; u, v = (x - x0) / 2 - .5, (z - z0) / 2 - .5; i, j = int(u), int(v); u -= i; v -= j; return float((a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v)
def line(x): c = np.polyfit([-414., -422., -430., -438., -446., -452.], [street(x, z) for z in (-414., -422., -430., -438., -446., -452.)], 1); return lambda z: float(c[0] * z + c[1])

def body(b, x0, x1, za, zc, top, low, m, ao=None, cap=None, skip='', inside=None):
    """A long wall from za (south) to zc (north), its top and foot running with the street. ao: (top, foot); inside: material of the side that looks into the trough."""
    H = lambda f, z: (f(z) if callable(f) else f) - G0; a = ao or (1., 1.)
    for d, x, n in (('w', x0, -1), ('e', x1, 1)):
        if d in skip: continue
        b.quad([(x, H(low, za), za), (x, H(low, zc), zc), (x, H(top, zc), zc), (x, H(top, za), za)], (n, 0, 0), m, None, [(0, H(low, za)), (za - zc, H(low, zc)), (za - zc, H(top, zc)), (0, H(top, za))], [a[1], a[1], a[0], a[0]])
    for d, z, n in (('s', za, 1), ('n', zc, -1)):
        if d not in skip: b.quad([(x0, H(low, z), z), (x1, H(low, z), z), (x1, H(top, z), z), (x0, H(top, z), z)], (0, 0, n), m, None, [(0, H(low, z)), (x1 - x0, H(low, z)), (x1 - x0, H(top, z)), (0, H(top, z))])
    if 't' not in skip: b.quad([(x0, H(top, za), za), (x1, H(top, za), za), (x1, H(top, zc), zc), (x0, H(top, zc), zc)], (0, 1, 0), cap or m, None, [(0, 0), (0, x1 - x0), (za - zc, x1 - x0), (za - zc, 0)])

def railing(b, a, c, low, h, seed, post=1.95):
    """a -> c in plan, foot height low(z or x), h up to the top rail; blades of grass between the bottom and the second rail."""
    L = math.hypot(c[0] - a[0], c[1] - a[1]); t = ((c[0] - a[0]) / L, (c[1] - a[1]) / L); P = lambda s, y: (a[0] + t[0] * s, low(a[1] + t[1] * s) - G0 + y, a[1] + t[1] * s); K = 'ccwrail'
    n = 12 if L > 20 else 4; run = [L * k / n for k in range(n + 1)] if not b.lod else [0, L]
    for s0, s1 in zip(run, run[1:]):
        for y, w, d in ((h - .045, .09, .045),) + (() if b.lod else ((h - .19, .035, .035), (.05, .035, .035))):
            p, q = P(s0, y), P(s1, y); o = (-t[1] * w / 2, t[0] * w / 2); ring = lambda e, u, v: (e[0] + o[0] * u, e[1] + d * v, e[2] + o[1] * u)
            for (u0, v0, u1, v1, nn) in ((-1, 0, -1, 1, (-o[0], 0, -o[1])), (1, 0, 1, 1, (o[0], 0, o[1])), (-1, 1, 1, 1, (0, 1, 0)), (-1, 0, 1, 0, (0, -1, 0))): l = math.hypot(*nn); b.quad([ring(p, u0, v0), ring(q, u0, v0), ring(q, u1, v1), ring(p, u1, v1)], tuple(v / l for v in nn), K)
    if b.lod: return
    m = max(1, round(L / post)); at = [.05, .19] + [L * k / m for k in range(1, m)] + [L - .19, L - .05]                   # doubled at the ends, as in the picture
    for s in at: x, y, z = P(s, 0); b.box(x, y, z, .055, h - .04, .055, K)
    r = random.Random(seed); s = .3
    while s < L - .25: u = r.uniform(-.09, .09); b.bar(P(s, .07), P(min(L - .03, max(.03, s + u)), h - .18), .0065, K, 3); s += r.uniform(.085, .165)

def lettered(w, back, txt, u, v, h, o0, o1, m, font='DejaVu Sans', weight='bold'):
    """Letters cut out of a plate: also to be seen from behind, mirrored there."""
    b = w.s; k, i = len(b.P), len(b.I); w.text(txt, u, v, h, o0, o1, m, font, weight)
    if not back or b.lod: return
    n = w.N(); T = [t for t in b.I[i:] if all(np.dot(b.N[q], n) > .99 for q in t)]; d = o1 - o0
    for t in T: b.fan([tuple(np.subtract(b.P[q], np.multiply(n, d))) for q in t], [(0, 1, 2)], tuple(-c for c in n), m, None, [(0, 0), (.1, 0), (0, .1)])

def sign(b):
    x, z = -2014.10, -410.95; S = 21.40 - G0; K = 'ccwrail'; b.box(x, S - .6, z, .17, 5.72, .17, K); b.lathe(x, z, [(.05, S + 5.1), (.13, S + 5.2), (.155, S + 5.33), (.13, S + 5.46), (0, S + 5.54)], K, 10)
    for dz in (-.13, .13): b.bar((x, 24.15 - G0, z + dz), (-2018.45, 24.15 - G0, z + dz), .045, K)                       # the arms, height from the lidar
    y0, y1, u0, u1 = 24.24 - G0, 26.2 - G0, -2015.34, -2014.30; f = b.side(u0, z - .07, u1, z + .07, 's'); r = b.side(u0, z - .07, u1, z + .07, 'n'); c = f.L
    ring = lambda q: [(0, y0), (c, y0), (c, y1 - .16)] + [(c / 2 + c / 2 * math.cos(t), y1 - .16 + .16 * math.sin(t)) for t in np.linspace(0, math.pi, 3 if b.lod else 9)[1:-1]] + [(0, y1 - .16)]
    f.poly(ring(f), 0, 'ccwblue'); r.poly(ring(r), 0, 'ccwblue'); f.edge(ring(f), -.14, 0, 'ccwgrey')
    if b.lod: return
    m = c / 2; f.disc(m, y1 - .52, .33, 0, .01, 'ccwpale', 24); f.disc(m, y1 - .52, .275, .01, .02, 'ccwblue', 24); f.text('P', m, y1 - .71, .37, .02, .03, 'ccwpale'); f.text('WEST', m, y1 - 1.13, .17, 0, .01, 'ccwpale')   # whole centimetres: finer steps are lost in the file
    f.disc(m, y1 - 1.50, .27, 0, .01, 'ccwpale', 24); f.disc(m, y1 - 1.50, .235, .01, .02, 'ccwstop', 24); q = math.sqrt(.5); A = lambda l, s: (m + (-l - s) * q * .17, y1 - 1.50 + (-l + s) * q * .17)
    f.poly([A(-1, -.17), A(-1, .17), A(.1, .17), A(.1, .55), A(1, 0), A(.1, -.55), A(.1, -.17)][::-1], .03, 'ccwpale')
    rr = random.Random(4)
    for k in range(15): a = .06 + (c - .12) * k / 14; h = rr.uniform(.5, 1.5); e = rr.uniform(-.13, .13); e = min(c - .04, max(.04, a + e)) - a; r.poly([(a, y0 + .03), (a + .022, y0 + .03), (a + e, y0 + h)], .01, 'ccwsky')
    w = b.side(-2018.4, z - .02, -2015.42, z + .02, 's'); lettered(w, True, 'CITY CREEK', w.L / 2, 24.20 - G0, .34, -.04, 0, 'ccwpale', 'DejaVu Sans', 'normal')
    cy = 21.26 + 2.286 + .10 - G0; b.bar((-2017.2, cy, z), (-2014.7, cy, z), .10, 'ccwtube', 12)                          # its underside 7'-6" over the way in
    for a in (-2016.9, -2015.0): b.bar((a, cy + .09, z), (a, 24.12 - G0, z), .011, 'ccwgrey', 3)
    w = b.side(-2017.2, z - .1, -2014.7, z + .1, 's'); w.text("7'-6\" CLEARANCE", w.L / 2, cy - .055, .115, 0, .01, 'ccwpale')

DUSK = [1., 1., 1., 1., 1., 1.]                              # how much of its colour a face keeps behind the portal, 1: the light knows the roof itself (indoors() in src/render/relief.ts)
def dusk(z): return float(np.interp(z, [-468., -462., -457., -453., -451., ZP], DUSK))
LAMPS = [(-2018.3, -453.6, 20.9), (-2018.3, -461.5, 20.3), (-2018.3, -467., 20.3), (-2019., -473.5, 20.3), (-2012.2, -473.5, 20.3), (-2019., -479., 20.3), (-2012.2, -479., 20.3)]      # x, z, ceiling
def lamplight(x, y, z, n):
    """The ceiling lamps' light on a surface, for the landmark's flood channel (it shines at night): each a small bright field that looks down."""
    t = 0.
    for a, c, h in LAMPS:
        d = (a - x, h - G0 - .15 - y, c - z); r = max(.7, math.sqrt(sum(v * v for v in d))); up = d[1] / r
        t += 1.6 * max(up, 0.) * max(0., sum(p * q for p, q in zip(d, n)) / r) / r ** 2 + .012 * max(0., 1 - r / 9.)                         # and what floor and walls throw back
    return min(1., t / max(.12, dusk(z)) * DUSK[0])
def tunnel(b):
    """An estimate: straight on, then a bay in which a car can turn round, dark walls at its end."""
    X0, X1, ZB, ZE = XW, -2008.5, -468., -482.; low = 16.6; F = lambda x, z: floor(z) - G0
    def sheet(us, vs, put, n, m, k, uv):
        """A surface in patches, so that the falling light can go over it: put(u, v) a point, k a share of dusk()."""
        for u0, u1 in zip(us, us[1:]):
            for v0, v1 in zip(vs, vs[1:]): q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; p = [put(*c) for c in q]; b.quad(p, n, m, None, [uv(*c) for c in q], [min(1., k * dusk(c[2])) for c in p])
    cut = lambda a, c, step: [a, c] if b.lod else [float(v) for v in np.linspace(a, c, max(1, round(abs(c - a) / step)) + 1)]
    flat = lambda x, z: (x + 2018, z + 450); b.floodf = None if b.lod else lamplight; across = cut(XW, XE, 1.55)
    zs = [ZP, -458., ZB] if b.lod else [ZP, -451., -452.5] + cut(-453.8, -458., 1.4) + cut(-458., ZB, 1.45)[1:]
    sheet(across, zs, lambda x, z: (x, F(x, z), z), (0, 1, 0), 'ccwfloor', 1., flat)
    for run, c in (([v for v in zs if v >= -458.001], 20.9 - G0), ([v for v in zs if v <= -457.999], 20.3 - G0)):
        sheet(across, run, lambda x, z, c=c: (x, c, z), (0, -1, 0), 'ccwin', .8, flat)
        for x, n in ((XW, 1), (XE, -1)): sheet(run, [0, 1] if b.lod else [0, .5, 1], lambda z, v, x=x, c=c: (x, low - G0 + (c - low + G0) * v, z), (n, 0, 0), 'ccwin', .95, lambda z, v: (z, v * 4))
    b.quad([(XW, 20.3 - G0, -458.), (XE, 20.3 - G0, -458.), (XE, 20.9 - G0, -458.), (XW, 20.9 - G0, -458.)], (0, 0, 1), 'ccwin', None, None, dusk(-458.) * .8)
    xs, zs = cut(X0, X1, 1.7), cut(ZB, -471., 1.5) + cut(-471., ZE, 1.6)[1:]
    sheet(xs, zs, lambda x, z: (x, F(x, z), z), (0, 1, 0), 'ccwfloor', 1., flat); sheet(xs, zs, lambda x, z: (x, 20.3 - G0, z), (0, -1, 0), 'ccwin', .8, flat); v = [0, 1] if b.lod else [0, .5, 1]; H = lambda t: low - G0 + (20.3 - low) * t
    for x, n, m in ((X0, 1, 'ccwin'), (X1, -1, 'ccwend')): sheet(zs, v, lambda z, t, x=x: (x, H(t), z), (n, 0, 0), m, .95 if m == 'ccwin' else 2., lambda z, t: (z, t * 4))
    for z, a, n, m in ((ZE, X0, 1, 'ccwend'), (ZB, XE, -1, 'ccwin')): sheet([a, X1] if b.lod else cut(a, X1, 1.7), v, lambda x, t, z=z: (x, H(t), z), (0, 0, n), m, .95 if m == 'ccwin' else 2., lambda x, t: (x + 2018, t * 4))
    b.floodf = None
    if b.lod: return
    for x, z, c in LAMPS: b.box(x, c - G0 - .13, z, 1.25, .09, .22, 'lampglow', bottom=True); b.box(x, c - G0 - .04, z, 1.32, .04, .3, 'ccwgrey')

def ramp(b):
    w, e = line(-2023.), line(-2013.); up = lambda f, h: (lambda z: f(z) + h); low = 16.3
    # floor, from a lip over the asphalt at the mouth to the portal
    zs = [-412.6] + [z for _, z, _ in W['floor'][0]['line'] if ZP < z < -412.7] + [ZP]; zs = zs if not b.lod else [-412.6, -417., -427., ZP]; Y = lambda z: floor(z) - G0
    lip = [[(x, max(floor(z), street(x, z)) + d - G0, z) for x in (XW, -2019.3, -2016.5, -2015., XE)] for z, d in ((-411.4, .014), (-412.0, .014), (-412.6, 0.))]; lip[2] = [(x, Y(z), z) for x, _, z in lip[2]]
    for p, q in zip(lip, lip[1:]):
        for i in range(4): b.quad([p[i], p[i + 1], q[i + 1], q[i]], (0, 1, 0), 'ccwfloor', None, [(x + 2018, z + 450) for x, _, z in (p[i], p[i + 1], q[i + 1], q[i])])
    for a, c in zip(zs, zs[1:]):
        k, l = (float(np.interp(z, [ZP, -440., -425.], [.82, .94, 1.])) for z in (a, c)); b.quad([(XW, Y(a), a), (XE, Y(a), a), (XE, Y(c), c), (XW, Y(c), c)], (0, 1, 0), 'ccwfloor', None, [(XW + 2018, a + 450), (XE + 2018, a + 450), (XE + 2018, c + 450), (XW + 2018, c + 450)], [k, k, l, l])
    # west: wall and plinth; the joint under its coping
    body(b, WO, XW, ZM, ZP, up(w, .59), low, 'ccwwall', (1., .8), 'ccwcope', 'n'); body(b, WL, WO, ZM, -452.75, up(w, .19), up(w, -.9), 'ccwcope', skip='e')
    body(b, XE, EO, -410.6, ZP, up(e, .25), low, 'ccwwall', (1., .8), 'ccwcope', 'n')
    # the portal's beam and the cap over it: a tray of tan paving between rims, its front the beam's face
    T = 22.6; x0, x1 = WO, EO; z0, z1 = -452.75, ZP; f = b.side(x0, z0, x1, z1, 's'); f.face(0, f.L, 20.9 - G0, T - G0, 0, 'ccwwall')
    for d in 'new': q = b.side(x0, z0, x1, z1, d); q.face(0, q.L, 21.2 - G0, T - G0, 0, 'ccwwall')
    if b.lod: b.top(rect(x0, z0, x1, z1), T - G0, 'ccwtan')
    else:
        b.top(rect(x0, z0, x1, z1), T - G0, 'ccwcope', [rect(x0 + .3, z0 + .3, x1 - .3, z1 - .3)[::-1]]); b.top(rect(x0 + .3, z0 + .3, x1 - .3, z1 - .3), T - G0 - .04, 'ccwtan')
        for s, x in ((w, WO), (e, EO)):
            n = -1 if x == WO else 1; h = .47 if x == WO else .13
            for xx, nn in ((x, n), (XW if x == WO else XE, -n)): b.quad([(xx + nn * .004, s(z) + h - G0 + d, z) for z, d in ((ZM, 0), (ZP, 0), (ZP, .022), (ZM, .022))], (nn, 0, 0), 'ccwred')
    railing(b, (-2022.32, ZM), (-2022.32, ZP + .1), up(w, .59), .66, 1); railing(b, (-2014.2, ZM), (-2014.2, ZP + .1), up(e, .25), .75, 2); railing(b, (-2022.32, -449.78), (-2014.2, -449.78), lambda z: T, .45, 3)

BED = [(-2022.85, -458.35), (-2013.55, -458.35), (-2013.6, -461.6), (-2014.55, -464.6), (-2016.45, -470.3), (-2018.55, -476.4), (-2020.2, -480.5), (-2021.4, -483.35), (-2022.75, -483.35)]
def median(b):
    """The crossing's flat island and the planter north of it (trees and bushes: tools/city/below/citycreek_west_median.py)."""
    P = kit.cw(BED); Q = kit.grow(P, -.26); H = lambda p: street(*p) + float(np.interp(p[1], [-483., -475., -462.], [.34, .40, .47])) - G0; n = len(P)
    for i in range(n):
        j = (i + 1) % n; a, c, q, r = P[i], P[j], Q[j], Q[i]; L = math.hypot(c[0] - a[0], c[1] - a[1]); nn = ((c[1] - a[1]) / L, 0, -(c[0] - a[0]) / L); g = lambda p, d: street(*p) - G0 + d
        b.quad([(a[0], g(a, -.5), a[1]), (c[0], g(c, -.5), c[1]), (c[0], H(c), c[1]), (a[0], H(a), a[1])], nn, 'ccwcope', None, [(0, 0), (L, 0), (L, .9), (0, .9)]); b.quad([(a[0], H(a), a[1]), (c[0], H(c), c[1]), (q[0], H(c), q[1]), (r[0], H(a), r[1])], (0, 1, 0), 'ccwcope', None, [(0, 0), (L, 0), (L, .26), (0, .26)])
        if not b.lod: b.quad([(r[0], H(a) - .14, r[1]), (q[0], H(c) - .14, q[1]), (q[0], H(c), q[1]), (r[0], H(a), r[1])], tuple(-v for v in nn), 'ccwcope', None, None, .7)
    from shapely.geometry import Polygon, box
    S = Polygon(Q)
    for g, m, d in ((S.intersection(box(-2030, -462.2, -2005, -450)), 'ccwtan', -.03), (S.intersection(box(-2030, -490, -2005, -462.2)), 'ccwsoil', -.12)):
        tri, vs = kit.triangulate(kit.cw(list(g.exterior.coords)[:-1])); b.fan([(x, street(x, z) + float(np.interp(z, [-483., -475., -462.], [.34, .40, .47])) - G0 + d, z) for x, z in vs], tri, (0, 1, 0), m)
    if b.lod: return
    lay(b, [(-2023.35, -458.1), (-2013.5, -458.1), (-2013.5, -453.1), (-2023.35, -453.1)], 'ccwfloor', .022)
    # yellow lines along the median, and the hatched wedge south of the mouth (aerial photo)
    for x, a, c in ((-2023.25, -411., -458.), (-2013.38, -410., -458.)): stripe(b, (x, a), (x, c), .11)
    mid = lambda z: -2020.52 + 1.87 * (z + 571.53) / 243.4 + .3                                                           # the street's own double line, west of the wedge
    stripe(b, (-2018.6, -411.6), (-2015.1, -393.), .11); stripe(b, (-2015.1, -393.), (mid(-355.), -355.), .11)
    for k in range(8):
        z = -404.5 + 5.6 * k; l = mid(z); r = float(np.interp(z + 1.2, [-411.6, -393., -355.], [-2018.6, -2015.1, mid(-355.)])); r - l > .5 and stripe(b, (l, z - (r - l) * .45), (r - .05, z + 1.2), .3)
_drawn = None
def drawn(x, z):
    """The street as it is drawn: its triangles are up to 14 m long and lie a few centimetres above or below the height field; paint has to lie on them."""
    global _drawn
    if _drawn is None:
        import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../city')); import groundbin
        g = groundbin.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../public/city')); X, Z = g['x'], g['z']; q = g['tri']; near = lambda v, a, c: (v[q].max(1) > a) & (v[q].min(1) < c); q = q[near(X, -2024., -2012.) & near(Z, -462., -350.)]
        _drawn = np.array([[[X[k], Z[k], street(X[k], Z[k]) + g['y'][k]] for k in t] for t in q])
    a, b, c = _drawn[:, 0], _drawn[:, 1], _drawn[:, 2]; D = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); D = np.where(abs(D) < 1e-6, 1e9, D)
    u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 1])) / D; v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 1])) / D; w = 1 - u - v; on = (u > -1e-3) & (v > -1e-3) & (w > -1e-3)
    return float((u * a[:, 2] + v * b[:, 2] + w * c[:, 2])[on].max()) if on.any() else street(x, z)
def lay(b, q, m, d): b.quad([(x, max(street(x, z), drawn(x, z)) - G0 + d, z) for x, z in q], (0, 1, 0), m, None, [(x + 2018, z + 450) for x, z in q])
def stripe(b, a, c, w):
    L = math.hypot(c[0] - a[0], c[1] - a[1]); n = max(1, round(L / 1.2)); o = (-(c[1] - a[1]) / L * w / 2, (c[0] - a[0]) / L * w / 2); P = [(a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n) for k in range(n + 1)]
    for p, q in zip(P, P[1:]): lay(b, [(p[0] - o[0], p[1] - o[1]), (p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]), (q[0] - o[0], q[1] - o[1])], 'ccwyellow', .02)

def city_creek_west_ramp(b): ramp(b); tunnel(b); median(b); sign(b)
LANDMARKS = [dict(id='city_creek_west_ramp', name='City Creek Center, west parking entrance', at=(-2018.3, -440.), ground=1291. + G0, fn=city_creek_west_ramp, flood=(3.4, 3.0, 2.45), refs=[], outline=rect(WL, -452.75, EO, -411.))]
