# The south and east side of the campus: Student Life Center, Fort Douglas Museum and its twin, University Guest House, Huntsman Mental Health Institute, Natural History Museum of Utah,
# Marriott University Park. Plan: OSM; heights and roof edges: lidar. Faces: docs/observed_south_campus.md, films looked at in the player only, Commons photographs on their page only.
# A face that no picture shows is a plain wall.
import random
import kit
from kit import *
from campus6 import Loc
from defs.apartments import bars as _bars
from defs.trolley_north import G as GR, osm, lim
from defs.south4th_east import DK, RM
from defs.south4th_mid import hx

def bars(w, *a, **k): n = len(w.s.P); _bars(w, *a, **k); w.s.free.append((n, len(w.s.P)))
def WL(b, G, p, q): return Wall(b, G.p(*q), G.p(*p))                             # the wall from p (left) to q (right) seen from outside, in a building's own frame
def chain(b, G, pts): return [WL(b, G, p, q) for p, q in zip(pts[:-1], pts[1:])]
def curt(q, u0, u1, y0, y1, n, f, band, st, px=1, py=1, o=0., d=.06, m='cedk'):
    """A curtain wall: n bays, f floors, the lowest part of every floor (band) closed."""
    c, h = (u1 - u0) / n, (y1 - y0) / f; q.face(u0, u1, y0, y1, o, m, Pat(c, h, .04, c - .04, band, h - .05, d, 0, px, py, span=2, **st), n, f)
def fins(q, u0, u1, y0, y1, n, lean, o, m, seed=1, w=.13):
    """Slanting blades before the glass, each one flat strip."""
    if q.s.lod: return
    r = random.Random(seed)
    for k in range(n):
        u = u0 + (u1 - u0) * (k + .5) / n; s = lean * r.uniform(.3, 1.) * r.choice((1, 1, -.4)); a = min(max(u - s, u0), u1 - w); c = min(max(u + s, u0), u1 - w); q.quad([(a, y0, o), (a + w, y0, o), (c + w, y1, o), (c, y1, o)], q.N(), m)
def one(q, u0, u1, y0, y1, o, m, px, py, st, d=.1): q.face(u0, u1, y0, y1, o, m, Pat(u1 - u0, y1 - y0, .04, u1 - u0 - .04, .04, y1 - y0 - .04, d, 0, px, py, **st), 1, 1)
def bay(q, u0, u1, y0, y1, d, m, px, py, st, rim=.18):
    """A window box that stands out of the wall."""
    q.box(u0, u1, y0, y1, 0, d, m, front=False, always=True); q.face(u0, u1, y0, y1, d, m); one(q, u0 + rim, u1 - rim, y0 + rim, y1 - rim, d + .02, m, px, py, st, .12)
def lid(b, G, pts, y, h, m, top='roofwhite', t=.3): P = G.q(pts); b.top(P, y, top); b.parapet(P, y, h, t, m)
def rise(fn, d):
    """The model is written from its main floor; raised by d it stands on the lowest ground round it, so that what hangs in the air is not taken for a wall's foot."""
    def f(b): fn(b); b.P[:] = [(p[0], p[1] + d, p[2]) for p in b.P]
    return f
def at(id, name, G, uv, g, fn, most, refs, *ids, **k): c = G.p(*uv); return dict(id=id, name=name, at=c, ground=g, fn=lim(fn, most), refs=[(*G.p(*r), GR(*G.p(*r))) for r in refs], outline=osm(*ids), skip=list(ids), **k)

def flip(b, n0, q):
    """Letters set by hand: every triangle has to look the way of its wall."""
    n = q.N()
    for t in range(len(b.I)):
        i, j, k = b.I[t]
        if i >= n0 and np.dot(np.cross(np.subtract(b.P[j], b.P[i]), np.subtract(b.P[k], b.P[i])), n) < 0: b.I[t] = (i, k, j)

# ================================================================ George S. Eccles Student Life Center (way/335703104)
mat('ceter', (.205, .062, .033), .85, 'plaster', 2., course=.42, block=2.9, joint=.012, js=.25, grime=.2, alt=(.160, .047, .028), var=.55); mat('ceterd', (.085, .035, .026), .85, 'plaster', 2., grime=.2); mat('ceterg', hx('#b9a49a', .55), .8, 'plaster', 2., grime=.2)
mat('cesil', hx('#bfc2c6', .56), .45, 'metal', 2.4, course=3.6, block=2.5, joint=.014, js=.25, metal=.2, grime=.15); mat('cepl', hx('#cfd1d1', .55), .5, 'metal', 2.4, metal=.1, grime=.15); mat('cewh', hx('#e4e4e0', .6), .6, 'plaster', 2., grime=.2); mat('cegrn', hx('#b3cdc6', .52), .25, 'none', 2., course=3.6, block=.62, joint=.012, js=.3, grime=.1)
mat('cedk', hx('#34383a', .5), .5, 'metal', 2.); mat('cecon', hx('#b3aea3', .5), .9, 'concrete', 2.6, course=2.4, block=2.4, joint=.012, js=.2, grime=.35); mat('ceskl', hx('#3f8f90', .5), .2, 'none', 2.); mat('ceplt', hx('#e8e8e4', .62), .5, 'none', 2.)
SG = dict(frame=(.30, .32, .32), glass=(.34, .46, .46), mirror=.46, spanc=(.33, .40, .38), spanm=.05, lit=.6, cool=.35, blinds=.05); SD = dict(frame=(.10, .11, .11), glass=(.26, .34, .36), mirror=.38, spanc=(.11, .13, .13), spanm=.05, lit=.7, cool=.3, blinds=.05); SW = {k: v for k, v in SD.items() if k not in ('spanc', 'spanm')}
S2 = Loc((2731.6, -104.8), (2703.7, -150.))
def slabs(q, u0, u1, y0, y1, n, seed):
    """The darker and the pale strips among the orange tiles."""
    if q.s.lod: return
    r = random.Random(seed)
    for k in range(n): l = r.uniform(1.2, 2.9); u = r.uniform(u0, max(u0 + .1, u1 - l)); y = y0 + .42 * r.randrange(0, max(1, int((y1 - y0) / .42) - 1)); q.face(u, min(u + l, u1), y, y + .4, .012, 'ceterg' if k % 3 == 0 else 'ceterd')
def slc(b):
    G = S2; T, S = 'ceter', 'cesil'; b.m = S; b.small = .5; H = 14.9
    A, B_, C, D = (-20.3, -48.8), (11., -38.6), (30.5, -96.), (-2.5, -106.8); strip = [(27., -45.8), (28., -58.), (29.9, -70.), (31.9, -82.)]
    # roofs
    lid(b, G, [(-1, -42.4), (-1, -.5), (45, -.5), (45, -3), (56, -3), (56, -33.2), (71.2, -33.2), (70.7, -41.4), (55.8, -48.4), (50.3, -46.4), (27, -45.6), (11, -38.6)], 14.5, .4, S)
    lid(b, G, [B_, (27, -45.8), (28, -58), (29.9, -70), (31.9, -82), (35, -87), (35.4, -96.2), C], 14.1, .7, T)
    lid(b, G, [(48, -3), (67.5, -3), (67.5, -31), (56, -31), (56, -8), (48, -8)], 16.2, .5, T); lid(b, G, [A, B_, C, D], 16.9, .6, T)
    b.top(G.q([(56, -3), (56, -2.4), (72.9, -2.4), (74.5, -17.6), (71.2, -33.2), (67.5, -33.2), (67.5, -3)]), 12.05, 'roofwhite')
    x, z = G.p(39.8, -18.2); b.box(x, 14.5, z, 15.2, 3.1, 7.2, 'cewh', 'roofwhite', G.a); x, z = G.p(9.5, -84); b.box(x, 16.9, z, 8.4, 3.2, 14.6, 'cewh', 'roofwhite', G.a + math.atan2(10.3, 31.3))
    if not b.lod:
        for u in range(3, 33, 6):
            for v in (-24., -12.):
                p = [G.p(u + i, v + j) for i, j in ((0, -1.1), (3.4, -1.1), (3.4, 1.1), (0, 1.1))]; P = [(c[0], y, c[1]) for c, y in zip(p, (15.75, 15.75, 14.6, 14.6))]; b.quad(P, (G.v[0] * .45, .89, G.v[1] * .45), 'ceskl'); q = WL(b, G, (u + 3.4, v - 1.1), (u, v - 1.1)); q.face(0, 3.4, 14.5, 15.75, 0, 'cewh')
    # ---- east: smooth grey metal, three window boxes, the upright letters, the orange corner behind pleated panels
    q = WL(b, G, (-1, -.5), (45, -.5)); q.face(0, 46, -.8, H, 0, S)
    for a, c, y0, y1, px, py in ((6.5, 19.5, 5.2, 11.8, 9, 5), (26.5, 33.5, 5.2, 11.8, 5, 5), (37.6, 42.2, 3.4, 12.4, 3, 7)):
        bay(q, a, c, y0, y1, .55, S, px, py, SW); fins(q, a + .3, c - .3, y0 + .3, y1 - .3, px - 1, .35, .62, 'cedk', px, .08)
    for u in (8., 11.2, 15., 23., 28., 31.): one(q, u, u + (.55 if u != 11.2 else 1.3), .5, 2.7, .02, S, 1, 1, SW)
    q.box(37., 45.6, 3.0, 3.25, 0, 2.6, S, 'roofwhite', always=True); one(q, 38., 42.4, 0, 2.95, .02, 'cedk', 4, 1, RM)
    if not b.lod:                                                                   # the letters run upwards
        n0 = len(b.P)
        for txt, u, h in (('GEORGE S. ECCLES', 43.5, .38), ('STUDENT LIFE CENTER', 44.25, .54)):
            t = Wall(b, (0., 0.), (-1., 0.)); k = len(b.P); t.text(txt, 0, 0, h, .0, .0, 'cedk', simp=.05)
            for i in range(k, len(b.P)): p = b.P[i]; s = p[0] + 1.; b.P[i] = q.p(u - (p[1] - t.y0), 8.9 + s, .03); b.N[i] = q.N()
        b.free.append((n0, len(b.P)))
        flip(b, n0, q)
    q = WL(b, G, (45, -3), (67.5, -3)); q.face(0, 4., -.8, 16.7, 0, T); q.face(4., 22.5, 11.9, 16.7, 0, T); q.face(3., 4., 14.9, 16.7, 0, T); slabs(q, .2, 22., 12.3, 16.3, 12, 3); slabs(q, .1, 3.9, 1., 12., 5, 4)
    if not b.lod: q.face(6.6, 10.6, 13.3, 15.2, .03, 'cedk'); [q.box(6.6, 10.6, 13.35 + .31 * k, 13.45 + .31 * k, .03, .12, 'cepl', bottom=False, sides=False, top=0) for k in range(6)]
    q = WL(b, G, (45, -.5), (45, -3)); q.face(0, q.L, -.8, H, 0, S)
    n = 10; q = WL(b, G, (49, -2.4), (61, -2.4)); 
    if b.lod: q.face(0, 12, -1.6, 12.05, 0, 'cepl')
    else:
        for k in range(n): a, c = 12. / n * k, 12. / n * (k + 1); i, j = ((0., .28) if k % 2 == 0 else (.28, 0.)); q.quad([(a, -1.6, i), (c, -1.6, j), (c, 12.05, j), (a, 12.05, i)], q.N(-(j - i), 0, c - a), 'cepl')
        w = WL(b, G, (49, -3), (49, -2.4)); w.face(0, .6, -1.6, 12.05, 0, 'cepl')
    # ---- the glass that wraps the north end, one pier and a tall bay
    for k, q in enumerate(chain(b, G, [(61, -2.4), (72.9, -2.4), (74.5, -17.6), (71.2, -33.2)])):
        q.face(0, q.L, -3.6, 1.2, 0, 'cesil'); curt(q, 0, q.L, 1.2, 11.3, max(2, round(q.L / 1.5)), 3, .5, SG, 1, 1); q.box(0, q.L, 11.3, 12.05, 0, .25, 'cepl', 'roofwhite', always=True); fins(q, .2, q.L - .2, 1.2, 11.3, round(q.L / 1.7), .7, .14, 'ceplt', 7 + k)
    for p, r in (((67.5, -3), (67.5, -31)), ((67.5, -31), (56, -31))): q = WL(b, G, p, r); q.face(0, q.L, 12.05 if p[1] == -3 else 14.5, 16.7, 0, T); slabs(q, .3, q.L - .3, 12.6 if p[1] == -3 else 14.8, 16.4, 8, 9)
    q = WL(b, G, (56, -8), (48, -8)); q.face(0, 8, 14.5, 16.7, 0, T)
    q = WL(b, G, (71.2, -33.2), (70.7, -41.4)); q.face(0, 4.9, -3.6, H, 0, S); curt(q, 4.9, q.L, -3.6, H, 2, 5, .5, SD)
    # ---- the nose: a pale green screen in folds, a dark ribbon in it, dark glass at the ground, a glass eave
    N3 = [(70.7, -41.4), (70.6, -43.3), (63.4, -46.9), (55.8, -48.9), (50.3, -46.4)]
    for k, q in enumerate(chain(b, G, N3)):
        L = q.L; n = max(1, round(L / 1.5)); q.face(0, L, -3.6, -1.6, 0, 'cecon'); curt(q, 0, L, -1.6, 2.3, n, 1, .1, SD, 1, 2, -.35); q.quad([(0, 2.3, -.35), (L, 2.3, -.35), (L, 2.3, 0), (0, 2.3, 0)], (0, -1, 0), 'cegrn'); q.face(0, L, 2.3, 16.7, 0, 'cegrn')
        if 0 < k < 4 or b.lod: curt(q, 0 if k == 2 else L * .12, L if k == 2 else L * .9, 7., 10.4, max(1, n - 1), 1, .05, SD, 1, 1, .03)
        if k: fins(q, .1, L - .1, 2.3, 16.7, round(L / 1.15), .85, .16, 'ceplt', 20 + k, .16)
        if not b.lod: [q.face(0, L, y, y + .09, .05, 'ceplt') for y in (6., 11.4, 14.2)]
    o = N3; i = [(68.8, -41.4), (68.7, -42.2), (62.8, -45.2), (55.8, -47.2), (51., -45.)]; e = [(71.8, -41.2), (71.6, -44.), (63.8, -47.9), (55.8, -50.), (49.6, -47.2)]
    for k in range(4):
        P = [G.p(*c) for c in (i[k], i[k + 1], e[k + 1], e[k])]; b.quad([(p[0], 17.05, p[1]) for p in P], (0, 1, 0), 'cegrn'); b.quad([(p[0], 16.95, p[1]) for p in P], (0, -1, 0), 'cegrn')
        if not b.lod: q = WL(b, G, e[k], e[k + 1]); q.face(0, q.L, 16.93, 17.07, 0, 'ceplt')
    for p, r in zip(i[1:], i[:-1]): q = WL(b, G, p, r); q.face(0, q.L, 14.5, 16.95, 0, 'cegrn')
    # ---- the recessed link: a white frame, the terrace on the top floor, glass, the doors under a flat canopy
    q = WL(b, G, (50.3, -45.8), (27., -45.6)); L = q.L; W = 'cewh'
    q.box(0, .8, -.6, H, 0, .5, W, always=True); q.face(0, .8, -.6, H, 0, W); q.box(.8, L, 13.7, H, -.2, .5, W, always=True); q.face(.8, L, 8.4, 13.7, -3.2, 'cedk', Pat((L - .8) / 11, 5.3, .05, None, .05, 5.1, .06, 0, 1, 2, **SW), 11, 1); q.quad([(.8, 9.6, -3.2), (L, 9.6, -3.2), (L, 9.6, 0), (.8, 9.6, 0)], (0, 1, 0), 'cecon'); q.quad([(.8, 13.7, -3.2), (L, 13.7, -3.2), (L, 13.7, -.2), (.8, 13.7, -.2)], (0, -1, 0), W)
    q.quad([(.8, 9.6, -3.2), (.8, 9.6, 0), (.8, 13.7, 0), (.8, 13.7, -3.2)], q.N(1, 0, 0), W); q.quad([(L, 9.6, -3.2), (L, 9.6, 0), (L, 13.7, 0), (L, 13.7, -3.2)], q.N(-1, 0, 0), W)
    curt(q, .8, L, 4.2, 10.4, 14, 2, .3, SG, 1, 1, 0.); curt(q, .8, L, -.6, 4.2, 12, 1, .65, {**SD, 'room': 2, 'lit': .9}, 1, 2, -.3)
    c = G.q([(28.2, -53.6), (27.3, -45.7), (49.2, -45.9)]); b.extrude(c, 4.55, 4.95, 'cepl', 'roofwhite'); b.top(c, 4.55, 'cepl', down=True)
    for u, v in ((31., -51.4), (38., -49.), (45., -46.9)) if not b.lod else (): x, z = G.p(u, v); b.lathe(x, z, [(.13, -.4), (.13, 4.55)], 'cepl', 6)
    # ---- the long bar towards the court: three floors of glass behind slanting blades, the orange band above; pier with letters, glass bay
    for k, q in enumerate(chain(b, G, strip)):
        L = q.L; n = round(L / 1.45); curt(q, 0, L, -.6, 3.3, n, 1, .1, SD, 1, 1, -.7); q.quad([(0, 3.3, -.7), (L, 3.3, -.7), (L, 3.3, 0), (0, 3.3, 0)], (0, -1, 0), 'cegrn'); curt(q, 0, L, 3.3, 11.7, n, 2, 1.45, SG, 1, 1); q.face(0, L, 11.7, 14.8, .1, T); q.quad([(0, 11.7, 0), (L, 11.7, 0), (L, 11.7, .1), (0, 11.7, .1)], (0, -1, 0), T); slabs(WL(b, G, *[(p[0] + .1, p[1]) for p in strip[k:k + 2]]), .2, L - .2, 12., 14.6, 7, 30 + k); fins(q, .1, L - .1, 3.1, 11.7, round(L / 1.2), .8, .2, 'ceplt', 40 + k, .15)
    P5 = [(31.9, -82.), (35.4, -81.8), (35.6, -87.4), (37., -87.4), (37.4, -95.6), (30.5, -96.)]
    b.top(G.q([(31.9, -82.), (35.4, -81.8), (35.6, -87.4), (37., -87.4), (37.4, -95.6), (31., -96.)]), 14.9, 'roofwhite')
    for k, q in enumerate(chain(b, G, P5)):
        if k < 2: q.face(0, q.L, -1.2, H, 0, S)
        elif k == 2: curt(q, 0, q.L, -.5, H, 1, 4, .5, SG)
        else: n = round(q.L / 1.35); q.face(0, q.L, -2.4, -.4, 0, 'cecon'); curt(q, 0, q.L, -.4, H, n, 4, .45, {**SG, 'glass': (.14, .24, .27), 'mirror': .4}, 1, 1); fins(q, .1, q.L - .1, -.4, H, 5, 1.3, .12, 'ceplt', 50 + k, .11)
    if not b.lod:
        q = WL(b, G, (35.4, -81.8), (35.6, -87.4)); n0 = len(b.P)
        for txt, u, h in (('GEORGE S. ECCLES', 3.3, .40), ('STUDENT LIFE CENTER', 4.2, .60)):
            t = Wall(b, (0., 0.), (-1., 0.)); k = len(b.P); t.text(txt, 0, 0, h, .0, .0, 'cedk', simp=.05)
            for i in range(k, len(b.P)): p = b.P[i]; b.P[i] = q.p(u - p[1], 8.6 + p[0] + 1., .03); b.N[i] = q.N()
        b.free.append((n0, len(b.P))); flip(b, n0, q)
    # ---- the orange block
    q = WL(b, G, C, D); L = q.L; q.face(0, L, 2.6, 17.5, 0, T); slabs(q, .3, L - .3, 4., 17., 26, 60); one(q, 2.2, 3.3, 5., 13.2, .03, 'cedk', 1, 5, SW); q.box(6.6, 7.9, 3., 17.5, 0, .5, T, always=True); bay(q, 17.5, 29.5, 8.3, 13., 1., 'cepl', 7, 3, SW); fins(q, 17.9, 29., 8.6, 12.7, 6, .5, 1.07, 'ceplt', 61, .1)
    curt(q, 22.5, L, -5., 2.6, 7, 1, .8, SD, 1, 2, -.3); q.quad([(22.5, 2.6, -.3), (L, 2.6, -.3), (L, 2.6, 0), (22.5, 2.6, 0)], (0, -1, 0), T)
    q = WL(b, G, D, A); L = q.L; q.face(0, L, 1.8, 17.5, 0, T); slabs(q, .3, L - .3, 2.4, 17., 34, 62); q.face(30, L, -5., 1.8, 0, T); q.face(0, .9, -5., 1.8, 0, T); curt(q, .9, 30., -5., 1.8, 16, 1, 1., SD, 1, 2, -.5); q.quad([(.9, 1.8, -.5), (30, 1.8, -.5), (30, 1.8, 0), (.9, 1.8, 0)], (0, -1, 0), T); q.quad([(30, -5., -.5), (30, -5., 0), (30, 1.8, 0), (30, 1.8, -.5)], q.N(-1, 0, 0), T); bay(q, 3., 8., 5., 13., 1., 'cepl', 3, 5, SW)
    q.box(32., 46.5, -4., 14.9, 0, 2.8, T, 'roofwhite', always=True)                  # a lower part, seen from nowhere
    q = WL(b, G, A, (-1, -42.4)); L = q.L; q.face(0, L, -2., 17.5, 0, T); slabs(q, .3, L - .3, 4., 17., 14, 63)
    if not b.lod: [q.box(1.6 * k + .15, 1.6 * k + 1.65, -1.4, 3.5, 0, .22 if k % 2 else .32, 'cepl', bottom=False) for k in range(11)]; q.box(9.4, 9.7, 3.9, 4.1, 0, .3, 'cedk'); q.face(9.42, 9.68, 3.88, 3.9, .3, 'lampglow')
    q = WL(b, G, (-1, -42.4), B_); q.face(0, q.L, 14.5, 17.5, 0, T); q = WL(b, G, B_, C); q.face(0, q.L, 14.1, 17.5, 0, T); slabs(q, 6., q.L - 4., 14.4, 17., 12, 64)
    # ---- the south end: three floors of glass in the corner over the doors, a grey wall with a window box, a tall window at the end
    q = WL(b, G, (-1, -42.4), (-1, -.5)); L = q.L; q.face(12.6, L, -1.2, H, 0, S); curt(q, .3, 12.6, 3.7, 14.1, 8, 2, 1.25, SD, 1, 2, -.12); q.face(.3, 12.6, 14.1, H, 0, S); q.face(0, .3, -1.2, H, 0, S); curt(q, .3, 12.6, -.6, 3.7, 8, 1, .35, {**SD, 'room': 2, 'lit': 1.}, 1, 2, -.12)
    bay(q, 20.5, 31.5, 5.2, 11.8, .55, S, 8, 5, SW); fins(q, 20.9, 31., 5.5, 11.5, 7, .35, .62, 'cedk', 71, .08); bay(q, 36., 41., 3.6, 12., .4, S, 4, 6, SW); q.box(18.5, 35., -1., 3.1, 0, .35, 'cecon', bottom=False, always=True)
    for u in (20.3, 23., 25., 29.5, 32.): one(q, u, u + .8, .1, 2.7, .37, 'cecon', 1, 1, {**SW, 'lit': 1.})
    # ---- the pool hall under its thin wide roof, the terrace before it
    P = [(6.8, -105.6), (10.4, -122.8), (16.8, -121.6), (17.9, -127.), (40., -118.), (31., -97.4), (30.5, -96.2)]; Rf = [(5.9, -105.2), (9.7, -124.2), (16.2, -122.9), (17.3, -128.6), (41.6, -118.6), (32.3, -97.2)]
    c = G.q(Rf); b.extrude(c, 2.75, 3.1, 'cepl', 'roofwhite'); b.top(c, 2.75, 'cepl', down=True) if not b.lod else None
    for k, q in enumerate(chain(b, G, P[::-1][1:])):                                 # from the court round to the south
        L = q.L; q.face(0, L, -5.2, -3.9, 0, 'cecon'); curt(q, 0, L, -3.9, 2.75, max(1, round(L / 1.7)), 1, .1, {**SG, 'room': 2, 'lit': 1.}, 1, 3)
        if k in (1, 4) and not b.lod: q.box(0, 1.1, -5., 2.75, 0, .3, W)
    c = [(32.2, -97.4), (38.4, -99.4), (41.8, -109.4), (36.8, -109.8)]; b.extrude(G.q(c), -5., .1, 'cecon', 'cecon')
    for p, r in ((c[1], c[0]), (c[2], c[1])) if not b.lod else (): q = WL(b, G, p, r) if p[0] > r[0] and p[1] < -99 and r[1] > -99 else WL(b, G, r, p); bars(q, [(.1, -.1), (q.L - .1, -.1)], .1, 1.05, 'ceplt', .3)
# ================================================================ University Guest House (way/175300980)
from defs.campus8 import roof2, barge
mat('gubr', (.098, .051, .045), .9, 'plaster', 1.8, course=.075, block=.22, joint=.011, js=.12, grime=.25, alt=(.080, .042, .037), var=.35); mat('gured', (.170, .067, .049), .88, 'plaster', 1.8, course=.075, block=.22, joint=.010, js=.1, grime=.2, alt=(.150, .057, .042), var=.3); mat('gust', hx('#b5a898', .46), .9, 'concrete', 2.4, course=.9, block=1.8, joint=.014, js=.3, grime=.3)
mat('guwh', hx('#e0ddd2', .58), .7, 'plaster', 2., course=.18, block=60., joint=.012, js=.25, grime=.2); mat('gurf', hx('#77706a', .42), .93, 'slate', 2.2, course=.14, block=.33, joint=.012, js=.35, grime=.3, var=.3); mat('gumt', hx('#7d8286', .5), .5, 'metal', 2.4, course=1.2, block=2.4, joint=.014, js=.25, grime=.2); mat('gudk', hx('#4a4038', .45), .6, 'none', 2.); mat('gubd', (.165, .062, .046), .85, 'plaster', 2., grime=.2)
GW = dict(frame=(.56, .56, .53), glass=(.26, .32, .35), mirror=.3, lit=.4, cool=.1, blinds=.45); GD = dict(frame=(.08, .08, .085), glass=(.24, .30, .32), mirror=.36, lit=.6, cool=.2, blinds=.1)
U0 = Loc((2894.9, -216.1), (2881.6, -235.8)); GE, GF = 11.9, 3.02
def rows(q, u0, u1, y0, y1, m, n, f=None, st=None, W=1.95, o=0.):
    """Pairs of sash windows, one floor above the other."""
    f = f or round((y1 - y0) / GF); c, h = (u1 - u0) / n, (y1 - y0) / f; q.face(u0, u1, y0, y1, o, m, Pat(c, h, (c - W) / 2, (c + W) / 2, .95, 2.6, .1, 0, 2, 2, **(st or GW)), n, f)
def end(q, u0, u1, y, h, m, o=0., board=True): q.s.tri([q.p(u0, y, o), q.p(u1, y, o), q.p((u0 + u1) / 2, y + h, o)], q.N(), m, uv=[(u0, y), (u1, y), ((u0 + u1) / 2, y + h)]); barge(q.s, q, u0, u1, y, h, o + .36, False, 'fdwhite', .3) if board else None
def dormer(b, G, u, v, y, d):
    """A small gabled dormer that looks to +u -u +v -v."""
    if b.lod: return
    c = {'+u': (u - 2., v - .9, u, v + .9), '-u': (u, v - .9, u + 2., v + .9), '+v': (u - .9, v - 2., u + .9, v), '-v': (u - .9, v, u + .9, v + 2.)}[d]; q = G.w(b, *c, d); q.face(0, 1.8, y, y + 1.35, 0, 'guwh'); one(q, .35, 1.45, y + .2, y + 1.25, .02, 'guwh', 2, 2, GW); end(q, 0, 1.8, y + 1.35, .9, 'guwh', 0., False)
    for s in (('+v', '-v') if d[1] == 'u' else ('+u', '-u')): w = G.w(b, *c, s); w.face(0, w.L, y - .3, y + 1.35, 0, 'guwh')
    k = len(b.I); roof2(b, G, *c, y + 1.35, .9, d[1], 'gurf', .2, .2)
def guest(b):
    G = U0; B, R, T, W = 'gubr', 'gured', 'gust', 'guwh'; b.m = B; b.small = .5; far = b.lod
    q = lambda p, r: WL(b, G, p, r); roof = lambda *a: roof2(b, G, *a[:6], a[6], 'gurf', .45, .4)
    # roofs: the south wing, the long middle wing, the gabled block, the north wing
    for a in ((4, .3, 39, 21.2, GE, 3.2, 'u'), (.2, .3, 8., 21.2, GE, 3.1, 'v'), (-3.5, 5.2, 4., 12.8, GE, 2.9, 'u'), (32.3, -.4, 46.2, 20.6, GE, 3.2, 'v'), (31.8, 20.6, 49.4, 61, GE, 3.1, 'v'), (31.2, 20.4, 50.3, 27.8, GE, 3., 'u'), (31, 53.2, 49.8, 61.4, GE, 3., 'u'), (35.2, 58, 42.4, 64.2, GE, 2.4, 'v'),
              (49, 47, 57, 52, 11.2, 1.8, 'u'), (56, 40.6, 79, 59, 12.4, 3.8, 'u'), (56.2, 40.2, 62.6, 59.4, 12.4, 3.7, 'v'), (71.2, 40.2, 78.6, 59.4, 12.4, 3.7, 'v'), (78, 47, 85, 52, 11.2, 1.9, 'u'), (83.4, 31.2, 103., 61.6, GE, 3.2, 'v'), (83.4, 33, 103.2, 40, GE, 3., 'u'), (83.4, 53.6, 103.2, 61.6, GE, 3., 'u'), (91.8, 28.2, 98.8, 34, 11.4, 2.3, 'v'), (91.8, 58, 98.8, 65.2, 11.6, 2.4, 'v')): roof(*a)
    # ---- the south end: red walls set back under the eave, tall leaning stone piers with a lamp each, grey metal and glass between them
    w = q((32.3, 2.7), (.2, 2.7)); L = w.L; w.face(0, L, -2.4, GE, 0, R); curt(w, 8., 24., 3., 11.4, 9, 3, .5, GD, 1, 1, .04); one(w, 2., 3.3, 1., 2.6, .02, R, 2, 2, GD)
    w.box(10.2, 18.4, -2.2, 3.2, 0, 3.2, 'gumt', always=True); w.box(11.6, 17., 3.2, 7.4, 0, 1.9, 'gumt', always=True); one(w, 12.2, 16.4, 4., 6.5, 1.93, 'gumt', 3, 1, GD); w.box(18.4, 21.6, -2., .9, 0, 3., 'gumt', always=True); one(w, 12., 15.4, -.9, 1.6, 3.22, 'gumt', 2, 1, {**GD, 'room': 2, 'lit': 1.})
    for u in (.9, 7.2, 13.4, 22., 28.2):
        c = 1.35; b.frustum(G.r(u - c, -.5, u + c, 2.2), -2.4, G.r(u - .8, .15, u + .8, 2.0), 10.9, T, T); x, z = G.p(u, 1.1); b.box(x, 10.9, z, .5, .75, .5, 'gumt', a=G.a) if not far else None
        if not far: w = q((u + .3, -.14), (u - .3, -.14)); w.box(.15, .45, 3.7, 4.05, -.1, .16, 'gudk'); w.face(.18, .42, 4.05, 4.06, .1, 'lampglow'); w.quad([(.17, 4.055, 0), (.43, 4.055, 0), (.43, 4.055, .14), (.17, 4.055, .14)], (0, 1, 0), 'lampglow')
    w = q((8.2, .5), (.2, .5)); end(w, 0, 8., GE, 3.1, R)
    w = q((.2, 2.7), (.2, 21.4)); L = w.L; w.face(0, 10.2, -2.4, GE, 0, R); rows(w, .2, 2.4, 2.9, GE, R, 1, 3, GD, 1.0, .02)
    one(w, 10.3, 11.5, 0., 11.6, .03, 'gumt', 1, 6, GD); rows(w, 11.6, L, -.2, 5.84, T, 3, 2, GD, 1.7); rows(w, 11.6, L, 5.84, GE, R, 3, 2, GD, 1.7); w.face(11.6, L, -2.4, -.2, 0, T); w.face(10.2, 11.6, -2.4, GE, 0, R)
    if not far: [(w.box(u - .13, u + .13, 3.1, 3.4, 0, .14, 'gudk'), w.quad([(u - .12, 3.41, 0), (u + .12, 3.41, 0), (u + .12, 3.41, .13), (u - .12, 3.41, .13)], (0, 1, 0), 'lampglow')) for u in (11.75, 14., 16.4, 18.7)]
    w = q((-3.5, 5.2), (-3.5, 12.8)); w.face(0, 7.6, -2.4, GE, 0, R); end(w, 0, 7.6, GE, 2.9, R)
    for p, r in (((.2, 5.2), (-3.5, 5.2)), ((-3.5, 12.8), (.2, 12.8))): w = q(p, r); w.face(0, w.L, -2.4, GE, 0, R)
    w = q((.2, 21.4), (31.8, 21.4)); w.face(0, w.L, -.5, GE, 0, R); end(w, 0, 7.8, GE, 3.1, R)                                                  # to the garden: unseen
    # ---- brick with pale siding in the gables: the west gable, the side towards the car park
    w = q((46.2, -.3), (32.3, -.3)); rows(w, 0, w.L, -.2, 8.86, B, 4, 3); rows(w, 0, w.L, 8.86, GE, W, 4, 1); w.face(0, w.L, -2.4, -.2, 0, B); end(w, 0, w.L, GE, 3.2, W); w = q((32.3, -.3), (32.3, 2.7)); w.face(0, 3., -2.4, GE, 0, B)
    w = q((46.2, 20.6), (46.2, -.3)); rows(w, 0, w.L, -.2, GE, B, 6, 4); w.face(0, w.L, -2.4, -.2, 0, B); x = G.r(46.2, 8.2, 49.7, 13.4); b.extrude(x, -2., 4.4, T, 'roofwhite')
    w = q((49.4, 34.6), (49.4, 20.6)); rows(w, 0, w.L, -.2, GE, B, 4, 4); w.face(0, w.L, -2.4, -.2, 0, B); end(w, 6.8, 14.2, GE, 3., W); w = q((49.4, 20.6), (46.2, 20.6)); w.face(0, w.L, -2.4, GE, 0, B); w = q((49.4, 61.3), (49.4, 34.6)); w.face(0, w.L, 4., GE, 0, B); end(w, 0, 8.2, GE, 3., W)
    w = q((31.8, 21.4), (31.8, 61.3)); w.face(0, w.L, -.5, GE, 0, B); end(w, 31.6, 39.8, GE, 3., W, 0, False)                                                            # to the garden: unseen
    w = q((31.8, 61.3), (49.4, 61.3)); rows(w, 0, 3.4, -.2, GE, B, 1, 4); rows(w, 10.6, w.L, -.2, GE, B, 2, 4); w = q((35.2, 64.2), (42.4, 64.2)); rows(w, 0, 7.2, -.2, GE, B, 2, 4); end(w, 0, 7.2, GE, 2.4, W); w = q((35.2, 61.3), (35.2, 64.2)); w.face(0, 2.9, 1., GE, 0, B); w = q((42.4, 64.2), (42.4, 61.3)); w.face(0, 2.9, 1., GE, 0, B)
    # ---- links
    for v0, v1, y in ((47, 52, 11.2),):
        for a, c in ((49.4, 56.2), (78.8, 83.5)): [(w.face(0, w.L, 0, y, 0, W if d == '-v' else B)) for d in ('-v', '+v') for w in (G.w(b, a, v0, c, v1, d),)]
    b.extrude(G.r(49.4, 40, 56, 47), -1., 6.2, B, 'roofdark', None); b.extrude(G.r(49.4, 52, 56, 59.4), 1., 6.4, B, 'roofdark', None)
    # ---- the block with two gables and the white bay between them, the same on both sides
    H = 12.4; F = 3.13
    for v, s in ((40.2, -1), (59.4, 1)):
        P = (lambda u: (u, v)); a = [(56.2, 62.6), (71.2, 78.6)]
        for c, d in a:
            w = q(P(d), P(c)) if s < 0 else q(P(c), P(d)); rows(w, 0, w.L, -.15, H, B, 2, 4); w.face(0, w.L, -2., -.15, 0, B); end(w, 0, w.L, H, 3.7, W); w.box(0, w.L, H - .12, H + .1, 0, .4, 'gurf')
        v2 = v - s * 2.2; w = q((71.2, v2), (62.6, v2)) if s < 0 else q((62.6, v2), (71.2, v2)); w.face(0, w.L, -2., F * 2 - .15, 0, B); rows(w, 0, w.L, -.15, F * 2 - .15, B, 2, 2); rows(w, 0, w.L, F * 2 - .15, H, W, 2, 2)
        for u, d in ((62.6, '+u'), (71.2, '-u')): w = G.w(b, u, min(v, v2), u, max(v, v2), d); w.face(0, w.L, -2., H, 0, B)
        dormer(b, G, 66.9, v2 + s * .1, 12.75, '-v' if s < 0 else '+v')
    for u, d in ((56.2, '-u'), (78.6, '+u')): w = G.w(b, 56.2, 40.2, 78.6, 59.4, d); w.face(0, w.L, 0, H, 0, B)
    # ---- the north wing
    w = q((83.4, 31.2), (83.4, 61.6)); w.face(0, w.L, -2.4, GE, 0, B); rows(w, 0, 9., -.2, GE, W, 3, 4, None, 1.95, .02); end(w, 1.8, 8.8, GE, 3., W); end(w, 22.4, 30.4, GE, 3., W)
    w = q((103.2, 31.2), (83.4, 31.2)); w.face(0, 4.4, -3.6, GE, 0, B); rows(w, 11.4, w.L, -.2, GE, B, 2, 4); w.face(11.4, w.L, -3., -.2, 0, B); w = q((98.8, 28.2), (91.8, 28.2)); rows(w, 0, 7., -.2, 11.4, B, 2, 4); w.face(0, 7., -3.4, -.2, 0, B); end(w, 0, 7., 11.4, 2.3, W)
    for p, r in (((98.8, 31.2), (98.8, 28.2)), ((91.8, 28.2), (91.8, 31.2)), ((98.8, 65.2), (98.8, 61.6)), ((91.8, 61.6), (91.8, 65.2))): w = q(p, r); w.face(0, w.L, -3., 11.6, 0, B)
    w = q((103.2, 61.6), (103.2, 31.2)); w.face(0, w.L, -3.6, GE, 0, B); [end(w, a, a + 7.6, GE, 3., W) for a in (.2, 21.4)]                                           # the north end: unseen
    w = q((83.4, 61.6), (103.2, 61.6)); rows(w, 0, 8.4, -.2, GE, B, 2, 4); rows(w, 15.4, w.L, -.2, GE, B, 1, 4); w = q((91.8, 65.2), (98.8, 65.2)); rows(w, 0, 7., -.2, 11.6, B, 2, 4); end(w, 0, 7., 11.6, 2.4, W)
    for u, v, d in ((37., 30.5, '-u'), (37., 37.5, '-u'), (37., 45., '-u'), (45., 31., '+u'), (45., 37.5, '+u'), (45., 44.5, '+u'), (33.4, 59.4, '+v'), (45., 59.4, '+v'), (88., 60., '+v'), (100.8, 60., '+v'), (89., 45., '-u'), (87.6, 32.8, '-v')): dormer(b, G, u, v, 12.6, d)
    # ---- the entrance on the boulevard: a small gable on brick posts
    roof2(b, G, 56.4, 57.5, 63.6, 61.4, 6.6, 2.6, 'v', 'gurf', .4, .3); w = q((56.4, 61.4), (63.6, 61.4)); end(w, 0, 7.2, 6.6, 2.6, W); w.box(0, 7.2, 6., 6.6, -.4, 0, B, always=True); w.quad([(0, 6.0, -2), (7.2, 6.0, -2), (7.2, 6.0, 0), (0, 6.0, 0)], (0, -1, 0), W)
    for u in (0, 6.4): w.box(u, u + .8, 1., 6., -.8, 0, B, always=True)
    # ---- the tan stone front of two storeys and its open porch towards the car park
    b.extrude(G.r(50, 34.6, 63.8, 40.2), -2., 6.2, T, 'roofwhite', skip=()); w = q((63.8, 34.6), (50, 34.6)); [one(w, u, u + 1.9, y, y + 1.9, .02, T, 2, 2, GD) for u in (1.1, 4.4, 7.7, 11.) for y in (3.6, .1)]
    if not far:
        for u in (.55, 3.7, 7., 10.3, 13.35): w.box(u - .15, u + .15, 2.65, 2.95, 0, .16, 'gudk'); w.quad([(u - .13, 2.96, 0), (u + .13, 2.96, 0), (u + .13, 2.96, .15), (u - .13, 2.96, .15)], (0, 1, 0), 'lampglow'); w.quad([(u - .13, 2.64, 0), (u + .13, 2.64, 0), (u + .13, 2.64, .15), (u - .13, 2.64, .15)], (0, -1, 0), 'lampglow')
    b.extrude(G.r(63.8, 35.4, 72., 40.2), 2.35, 3.15, T, 'roofwhite'); b.top(G.r(63.8, 35.4, 72., 40.2), 2.35, T, down=True)
    for u in (66.4, 69., 71.6): x, z = G.p(u, 35.8); b.box(x, -2., z, .8, 4.35, .8, T, a=G.a)
    # ---- the low sign on the island by the boulevard
    if not far:
        w = q((31.6, 70.), (35.2, 68.4)); w.box(0, .8, 1., 5.2, -.35, .35, 'gubd'); w.box(3.1, 3.94, 1., 5.0, -.35, .35, 'gubd'); w.box(.8, 3.1, 3.55, 4.95, -.14, .14, 'fdwhite'); w.box(.8, 3.1, 4.95, 5.15, -.16, .16, 'gudk')
        for o, r in ((w, 0), (q((35.2, 68.4), (31.6, 70.)), 1)):
            c = 1.95 if not r else w.L - 1.95; k = .16
            for txt, y, h in (('UNIVERSITY', 4.55, .2), ('GUEST', 4.22, .2), ('HOUSE', 3.89, .2), ('Est. 1999', 3.64, .1)): o.text(txt, c, y, h, k, k, 'gudk', 'DejaVu Serif', 'normal', .05)
            o.text('Fort Douglas Historic District', c, 5.01, .09, k + .02, k + .02, 'fdwhite', 'DejaVu Sans', 'normal', .06)

# ================================================================ Fort Douglas Museum, 32 Potter Street (way/238500757)
mat('cfst', hx('#c2967a', .62), .95, 'stone', 2., course=.34, block=.62, joint=.02, js=.35, grime=.3, alt=hx('#aa7a62', .62), var=.6); mat('cfrf', hx('#6e6c6b', .4), .93, 'slate', 2.2, course=.14, block=.33, joint=.012, js=.35, grime=.3, var=.3); mat('cfbn', hx('#5a3c26', .5), .6, 'wood', 2., grime=.1); mat('cfgd', hx('#d8b45a', .7), .5, 'none', 2.); mat('cfbk', hx('#9a5540', .5), .9, 'brick', 1.8, grime=.3); mat('cfrd', hx('#8a2f28', .5), .6, 'wood', 2.)
F0 = Loc((3040., 25.2), (3066.3, 8.)); FS = dict(frame=(.60, .59, .56), glass=(.30, .35, .37), mirror=.3, fw=.07, room=1, lit=.4, cool=.05, blinds=.5)
def fdm(b):
    G = F0; Q, W, R = 'cfst', 'fdwhite', 'cfrf'; b.m = Q; b.small = .4; far = b.lod; q = lambda p, r: WL(b, G, p, r)
    sash = lambda w, u, y=1.7, W_=1.05, H=2.0: (one(w, u - W_ / 2, u + W_ / 2, y, y + H, .02, W, 2, 2, FS), far or w.box(u - W_ / 2 - .1, u + W_ / 2 + .1, y - .14, y, 0, .12, 'fdlintel', bottom=False))
    P3 = lambda u, v, y: (G.p(u, v)[0], y, G.p(u, v)[1]); X = 33.5; V = 13.2; r = 8.
    # the front range: one slope over the veranda, the ridge, the slope behind
    k = lambda pts, n, m: b.quad([P3(*p) for p in pts], (G.v[0] * n[0], n[1], G.v[1] * n[0]), m, None, [(p[0], abs(p[1] - r) * 1.09) for p in pts])
    k([(-.4, -.35, 4.05), (X + .4, -.35, 4.05), (X + .4, r, 7.65), (-.4, r, 7.65)], (-.4, .92), R); k([(-.4, V + .4, 4.95), (X + .4, V + .4, 4.95), (X + .4, r, 7.65), (-.4, r, 7.65)], (.44, .9), R)
    if not far: k([(-.4, -.35, 3.92), (X + .4, -.35, 3.92), (X + .4, 3.3, 5.45), (-.4, 3.3, 5.45)], (.4, -.92), W); w = q((X + .4, -.35), (-.4, -.35)); w.face(0, w.L, 3.88, 4.08, 0, W)
    w = q((X, 3.3), (0, 3.3)); w.face(0, X, -2.2, 5.5, 0, Q); [sash(w, u) for u in (2.2, 7.6, 10.2, 15.6, 18.6, 24.6, 27.6, 31.6)]
    for u in (4.8, 13., 21.6): w.face(u - .5, u + .5, .95, 3.15, .03, W); far or (w.box(u - .62, u + .62, 3.15, 3.27, 0, .08, W), w.box(u + .8, u + .95, 2.7, 2.95, 0, .16, 'gudk'), w.quad([(u + .8, 2.69, 0), (u + .95, 2.69, 0), (u + .95, 2.69, .15), (u + .8, 2.69, .15)], (0, -1, 0), 'lampglow'))
    if not far: w.box(8.4, 9.5, 1.35, 1.45, .1, .5, 'cfrd'); w.box(8.45, 8.55, .95, 1.35, .12, .48, 'cfrd'); w.box(9.35, 9.45, .95, 1.35, .12, .48, 'cfrd')
    b.extrude(G.r(0, 0, X, 3.3), -2.2, .95, Q, 'slab')
    # the veranda: posts with curved brackets, crossed railings, the steps
    w = q((X, .25), (0, .25)); n = 11; c = [.2 + (X - .4) * i / n for i in range(n + 1)]; gap = 5
    for u in c: w.box(u - .09, u + .09, .95, 4.1, -.09, .09, W, top=0, bottom=False, always=True)
    w.box(0, X, 3.86, 4.06, -.07, .07, W, top=0)
    if not far:
        for i, u in enumerate(c):
            for s in (-1, 1):
                if (i == 0 and s < 0) or (i == n and s > 0): continue
                p = [(.09, 2.75), (.22, 3.15), (.5, 3.55), (.95, 3.84)]; g = [(.09, 2.95), (.13, 3.3), (.36, 3.68), (.62, 3.86)]
                for j in range(3): e = [(u + s * p[j][0], p[j][1]), (u + s * p[j + 1][0], p[j + 1][1]), (u + s * g[j + 1][0], g[j + 1][1]), (u + s * g[j][0], g[j][1])]; w.quad([(*t, .03) for t in e], w.N(), W); w.quad([(*t, -.03) for t in e], w.N(0, 0, -1), W)
        for i in range(n):
            a, d = c[i] + .09, c[i + 1] - .09
            if i in (0, gap): continue
            for y in (1.08, 1.86): w.box(a, d, y, y + .09, -.04, .04, W)
            h = (a + d) / 2
            for a0, d0 in ((a, h), (h, d)):
                for y0, y1 in ((1.17, 1.86), (1.86, 1.17)): e = [(a0, y0 - .035), (d0, y1 - .035), (d0, y1 + .035), (a0, y0 + .035)]; w.quad([(*t, .015) for t in e], w.N(), W); w.quad([(*t, -.015) for t in e], w.N(0, 0, -1), W)
        a, d = c[gap] + .2, c[gap + 1] - .2; [w.box(a, d, -1.2, .95 - .19 * (j + 1), .25 + .3 * j, .25 + .3 * (j + 1), 'slab') for j in range(6)]
        for u in (a, d):
            for o in (.35, 2.05): y = .95 - .19 * (o - .25) / .3; w.box(u - .06, u + .06, y - .3, y + .95, o - .06, o + .06, W)
            for h in (.35, .85): e = [(u, .95 + h - .1, .3), (u, h - .2, 2.1), (u, h - .12, 2.1), (u, 1.03 + h - .1, .3)]; w.quad(e, w.N(1, 0, 0), W); w.quad(e, w.N(-1, 0, 0), W)
        # the board that hangs in a white frame at the kerb
        s = q((16.2, -1.7), (13., -1.7)); n0 = len(b.P); [s.box(u, u + .16, -.6, 3.5, -.08, .08, W) for u in (0, 3.04)]; s.box(-.3, 3.5, 3.3, 3.46, -.07, .07, W); s.box(.55, 2.65, 1.75, 3.1, -.04, .04, 'cfbn'); [s.box(u, u + .03, 3.1, 3.3, -.01, .01, 'gudk') for u in (.8, 2.4)]
        for t, m in ((s, 1.6), (q((13., -1.7), (16.2, -1.7)), 1.6)): [t.text(x, m, y, .27, .05, .05, 'cfgd', 'DejaVu Serif', 'bold', .05) for x, y in (('FORT', 2.72), ('DOUGLAS', 2.31), ('MUSEUM', 1.9))]
    # the gable ends: stone up to the ridge, two small quarter vents, white boards
    for u, a in ((X, '+u'), (0., '-u')):
        p, o = ((u, V), (u, 3.3)) if a == '+u' else ((u, 3.3), (u, V)); w = q(p, o); L = w.L; e = lambda v: L - (v - 3.3) if a == '+u' else v - 3.3
        w.poly(ccw([(e(3.3), -2.2), (e(V), -2.2), (e(V), 5.0), (e(r), 7.55), (e(3.3), 5.5)]), 0, Q); s = -1 if a == '+u' else 1
        for t in (-1, 1): c0 = e(r) + t * .28; w.poly(ccw([(c0, 5.75), (c0 + t * .62, 5.75), (c0 + t * .44, 6.2), (c0, 6.4)]), .03, W)
        if a == '+u': sash(w, e(6.4), 1.9); sash(w, e(10.4), 1.9)
        else: sash(w, e(6.4), 1.7); sash(w, e(10.4), 1.7)
        if not far:
            for v0, y0, v1, y1 in ((-.35, 4.0, r, 7.62), (r, 7.62, V + .4, 4.92)): g = [(e(v0), y0 - .24, .4), (e(v1), y1 - .24, .4), (e(v1), y1, .4), (e(v0), y0, .4)]; w.quad(g, w.N(), W); g = [(e(v0), y0 - .24, .28), (e(v1), y1 - .24, .28), (e(v1), y1 - .24, .4), (e(v0), y0 - .24, .4)]; w.quad(g, (0, -1, 0), W)
    # the wings behind, the flat roofs between them
    for u0, u1, v1, y, h, m in ((1.4, 7.6, 27.4, 4.5, 1.4, R), (11.4, 22.4, 29.8, 5.0, 2.8, 'cfbr'), (26.2, X, 25.0, 5.2, 1.9, R)):
        roof2(b, G, u0, 11., u1, v1, y, h, 'v', m, .35, .35); w = q((u0, v1), (u1, v1)); w.face(0, w.L, -2.4, y, 0, Q); end(w, 0, w.L, y, h, Q); L = v1 - V
        if not far: w.poly([(w.L / 2 + .55 * math.cos(math.pi * i / 6), y + .35 + .55 * math.sin(math.pi * i / 6)) for i in range(7)], .03, W)
        for a in ('+u', '-u'):
            w = q((u1, v1), (u1, V)) if a == '+u' else q((u0, V), (u0, v1)); w.face(0, L, -2.4, y, 0, Q)
            if (u1 == X and a == '+u') or (u0 == 1.4 and a == '-u'): n = 3; [sash(w, L * (i + .5) / n, 1.75) for i in range(n) if not (i == 1 and a == '+u')]; a == '+u' and w.face(L / 2 - .5, L / 2 + .5, 1.0, 3.1, .03, W)
    b.top(G.r(7.6, V, 11.4, 26.), 4.5, 'roofwhite'); b.top(G.r(22.4, V, 26.2, 28.2), 4.7, 'roofwhite'); b.top(G.r(26.2, 25., X, 29.4), 4.3, 'roofwhite')
    for p, o, y in (((7.6, 26), (11.4, 26), 4.7), ((22.4, 28.2), (26.2, 28.2), 4.9), ((26.2, 29.4), (X, 29.4), 4.5), ((X, 29.4), (X, 25.), 4.5)): w = q(p, o); w.face(0, w.L, -2.4, y, 0, Q)
    x, z = G.p(5.2, r + .4); b.box(x, 6.6, z, 1.1, 2.1, .7, 'cfbk', a=G.a); far or b.box(x, 8.45, z, 1.25, .15, .85, 'cfbk', a=G.a)
mat('cfbr', hx('#7d6552', .42), .93, 'slate', 2.2, course=.14, block=.33, joint=.012, js=.35, grime=.3, var=.3)

# ================================================================ Huntsman Mental Health Institute (way/33660777)
mat('hmbr', (.088, .055, .045), .9, 'plaster', 1.8, course=.075, block=.22, joint=.010, js=.1, grime=.25, alt=(.072, .045, .037), var=.3); mat('hmdk', (.008, .009, .010), .22, 'none', 2.); mat('hmsf', hx('#8d8a83', .5), .85, 'plaster', 2., grime=.25); mat('hmbl', hx('#24487a', .7), .6, 'none', 2.); mat('hmrd', hx('#b03a3a', .7), .6, 'none', 2.)
H0 = Loc((3937.6, 508.4), (3950.9, 531.9)); HG = dict(frame=(.05, .05, .055), glass=(.20, .23, .24), mirror=.36, spanc=(.008, .009, .010), spanm=.35, lit=.45, cool=.4, blinds=.2)
def small3(q, u0, u1, n, W=1.25, Hh=1.45, y0=.9, f=3, m='hmbr', o=0.):
    """Three rows of small square windows in the brick."""
    c, h = (u1 - u0) / n, 4.33; q.face(u0, u1, y0, y0 + h * f, o, m, Pat(c, h, (c - W) / 2, (c + W) / 2, 1.35, 1.35 + Hh, .16, 0, 1, 1, **HG), n, f)
def under(b, q, a, c, y0, y1, d, piers, m='hmbr', st=None):
    """An open ground floor: dark glass set back, a soffit, brick piers in front."""
    curt(q, a, c, y0, y1, max(1, round((c - a) / 1.6)), 1, .2, st or HG, 1, 2, -d); q.quad([(a, y1, -d), (c, y1, -d), (c, y1, 0), (a, y1, 0)], (0, -1, 0), 'hmsf')
    for u in piers: q.box(u - .55, u + .55, y0, y1, -.95, 0, m, top=0, bottom=False, always=True)
def hmhi(b):
    G = H0; B, K = 'hmbr', 'hmdk'; b.m = B; b.small = .6; far = b.lod; q = lambda p, r: WL(b, G, p, r); LO = -5.2; T = 14.95
    # ---- the north building: four storeys, the front bulges forward between two curves
    front = [(0., 14.), (20.5, 14.), (24., 14.7), (28., 16.7), (32., 18.2), (36., 18.8), (82., 18.8), (87.5, 17.4), (91., 14.), (117.4, 14.)]
    lid(b, G, [(0, 0), (117.4, 0)] + front[::-1], 14.4, .55, B, 'roofwhite'); lid(b, G, [(27, -23), (40.8, -23), (40.8, 0), (27, 0)], 14.4, .55, B, 'roofwhite'); lid(b, G, [(73.5, -24.8), (89, -24.8), (89, 0), (73.5, 0)], 14.4, .55, B, 'roofwhite')
    w = q((0, 14), (20.5, 14)); w.face(0, 20.5, 0., .9, 0, B); small3(w, 2., 20.5, 4); w.face(2., 20.5, 13.89, T, 0, B); w.face(0, 2., .9, T, 0, B)
    for p, r in zip(front[1:5], front[2:6]): w = q(p, r); L = w.L; w.face(0, L, .9, 1.7, 0, K); curt(w, 0, L, 1.7, 13.6, max(2, round(L / 1.5)), 3, 1.75, HG, 1, 1); w.face(0, L, 13.6, T, 0, K)
    w = q((36, 18.8), (82, 18.8)); w.face(0, 46, -.6, .9, 0, B); w.face(0, 46, 13.89, T, 0, B); small3(w, 0, 19., 6); w.face(19., 19.4, .9, 13.89, 0, B); w.face(19.4, 25.8, .9, 13.89, 0, B, Pat(6.4, 4.33, .1, 6.3, 1.2, 3.35, .16, 0, 4, 1, **HG), 1, 3); w.face(25.8, 27.6, .9, 13.89, 0, B)
    curt(w, 27.6, 32.4, -.6, 13.89, 3, 3, 1.4, HG, 1, 1, -1.3); [w.quad([(u, -.6, -1.3), (u, -.6, 0), (u, 13.89, 0), (u, 13.89, -1.3)], w.N(s, 0, 0), B) for u, s in ((27.6, 1), (32.4, -1))]; w.quad([(27.6, 13.89, -1.3), (32.4, 13.89, -1.3), (32.4, 13.89, 0), (27.6, 13.89, 0)], (0, -1, 0), 'hmsf'); small3(w, 32.4, 46, 4); w.box(29.7, 30.3, LO, 13.89, -1.2, 0, B, top=0, always=True)
    under(b, w, 0, 46, LO, -.6, 1.6, [2. + 5.25 * i for i in range(9)])
    for p, r in (((82, 18.8), (87.5, 17.4)), ((87.5, 17.4), (91, 14.))): w = q(p, r); w.face(0, w.L, LO, T, 0, B)
    w = q((91, 14), (117.4, 14)); w.face(0, w.L, 5.2, T, 0, B); small3(w, 2.4, 14., 3, y0=5.23, f=2, o=.01)
    # the low arcade along the foot, white roof, brick edge
    a0 = [(3.5, 14.), (3.5, 18.5), (36., 18.5), (32., 18.1), (28., 16.6), (24., 14.6), (20.5, 14.)]; b.top(G.q(a0), .85, 'roofwhite'); w = q((3.5, 18.5), (36., 18.5)); w.face(0, w.L, -.7, 1.15, 0, B); under(b, w, 0, w.L, LO, -.7, 3.4, [.6 + 5.2 * i for i in range(7)]); w = q((3.5, 14.), (3.5, 18.5)); w.face(0, 4.5, -.7, 1.15, 0, B)
    w = q((0, 14), (3.5, 14)); w.face(0, 3.5, LO, .9, 0, B)
    # two flat canopies on brick piers
    for u0, u1, v1, n in ((36.6, 45.6, 27., 2), (79., 91.3, 27.8, 2)):
        c = G.r(u0, 18.8, u1, v1); b.extrude(c, -.75, .95, B, 'roofwhite'); b.top(c, -.75, 'hmsf', down=True)
        for i in range(n): x, z = G.p(u0 + .9 + (u1 - u0 - 1.8) * i / (n - 1), v1 - .8); b.box(x, LO, z, 1.7, 4.5, 1.2, B, a=G.a)
    # the other sides were never seen: plain brick
    for p, r in (((0, 0), (0, 14)), ((27, 0), (0, 0)), ((27, -23), (27, 0)), ((40.8, -23), (27, -23)), ((40.8, 0), (40.8, -23)), ((73.5, 0), (40.8, 0)), ((73.5, -24.8), (73.5, 0)), ((89, -24.8), (73.5, -24.8)), ((89, 0), (89, -24.8)), ((117.4, 0), (89, 0)), ((117.4, 14), (117.4, 0))): w = q(p, r); w.face(0, w.L, LO, T, 0, B)
    b.extrude(G.r(89, -24.8, 98.7, 0), -1.5, 6.1, B, 'roofwhite')
    # ---- the link and the old building: a deep brick edge over dark glass, round at the corner
    LK = [(91., 14.), (91., 18.8), (105.8, 18.8), (105.8, 50.), (106.6, 53.6), (109.2, 56.6), (113., 58.2), (120., 58.3)]; E1 = 6.3
    b.top(G.q([(91, 14), (118.4, 14), (118.4, 24.2), (110.9, 24.3), (110.9, 41), (106, 41), (105.8, 18.8), (91, 18.8)]), 5.8, 'roofwhite'); b.parapet(G.q([(91, 14), (118.4, 14), (118.4, 24.2), (110.9, 24.3), (110.9, 41), (106, 41), (105.8, 18.8), (91, 18.8)]), 5.8, .5, .3, B)
    w = q((91, 18.8), (105.8, 18.8)); w.face(0, w.L, 2.9, E1, 0, B); under(b, w, 0, w.L, LO, 2.9, 2.2, [.7, 7.4, 14.1])
    w = q((105.8, 18.8), (105.8, 50.)); L = w.L; w.face(0, 22.2, 2.6, E1, 0, B); w.face(22.2, L, 2.6, 5.1, 0, B); under(b, w, 0, L, LO, 2.6, 1.8, [.7 + 5.95 * i for i in range(6)])
    for p, r in zip(LK[3:], LK[4:]): w = q(p, r); w.face(0, w.L, .9, 5.1, 0, B); under(b, w, 0, w.L, LO, .9, 2.6, [.5] if p[0] > 107 else [])
    for p, r in (((118.4, 14), (117.4, 14)), ((118.4, 24.2), (118.4, 14)), ((110.9, 24.3), (118.4, 24.2)), ((110.9, 41), (110.9, 24.3))): w = q(p, r); w.face(0, w.L, -4.4, E1, 0, B)
    old = [(110.9, 41), (134, 41), (134, 21), (151.2, 21), (151.2, 41), (187.8, 41), (187.6, 16.7), (204.7, 13.4), (205, 36), (202, 38), (207.4, 43.6), (209.7, 41), (225.5, 41), (228, 43.6), (233, 38), (230.1, 36), (230.2, 15), (247.4, 13.3), (247.4, 58.2), (120, 58.3)]
    P = old[:-1] + [(120., 58.3), (113., 58.2), (109.2, 56.6), (106.6, 53.6), (105.8, 50.), (105.8, 41.)]; b.top(G.q(P), 4.6, 'roof'); b.parapet(G.q(P), 4.6, .5, .3, B)
    for p, r in zip(old[:-1], old[1:]):
        w = q(r, p); w.face(0, w.L, -4.8, 5.1, 0, B)
    # low halls to the south-west, seen only from above
    b.extrude(G.r(143.9, 58.3, 209.4, 80), -5.2, .75, B, 'roof'); b.extrude(G.r(182, 58.3, 209.4, 72), .75, 3.8, B, 'roof'); b.extrude(G.q([(188, 80), (209.4, 80), (209.4, 113.2), (199, 113), (192, 108.5), (188.2, 100)]), -6.8, .75, B, 'roof')
    # roof machines, three flagpoles, the low sign on the lawn
    for u, v, L, d, h in ((62., 9.5, 24., 3.4, 1.7), (78., -12., 5., 12., 1.6), (102., 8., 5., 3., 2.4), (34., -14., 5., 6., 1.6)): x, z = G.p(u, v); b.box(x, 14.4, z, L, h, d, 'machine', a=G.a)
    if not far:
        for u in (94.5, 96.6, 98.7): x, z = G.p(u, 37.); b.lathe(x, z, [(.09, -4.6), (.05, 6.4), (0., 6.5)], 'steel', 6)
        for w in (q((108., 66.), (112.2, 66.2)), q((112.2, 65.7), (108., 65.5))):
            w.box(0, 4.2, -5.6, -3.3, -.22, .05, B); w.box(.2, 4., -3.3, -2.0, -.2, .02, 'gudk'); w.face(.3, 3.9, -3.2, -2.1, .04, 'fdwhite'); k = .055
            w.text('HUNTSMAN', 2.35, -2.62, .32, k, k, 'hmrd', 'DejaVu Sans', 'normal', .05); w.text('MENTAL HEALTH INSTITUTE', 2.35, -2.86, .14, k, k, 'hmbl', 'DejaVu Sans', 'normal', .06); w.text('UNIVERSITY OF UTAH', 2.2, -3.08, .10, k, k, 'hmsf', 'DejaVu Sans', 'normal', .07); w.text('Department of Psychiatry', 2.1, -3.85, .2, .07, .07, 'hmsf', 'DejaVu Sans', 'normal', .06)
            w.disc(.62, -2.62, .24, .05, .056, 'hmbl', 12); w.disc(.62, -2.62, .14, .05, .06, 'fdwhite', 10)

# ================================================================ Natural History Museum of Utah, the Rio Tinto Center (way/154223785)
mat('nhcu', hx('#64463f', .32), .55, 'metal', 2.4, course=.33, block=3.9, joint=.022, js=.35, metal=.25, grime=.2, alt=hx('#4c3532', .32), var=.8); mat('nhcg', hx('#7a6660', .38), .55, 'metal', 2.4, metal=.2, grime=.2); mat('nhcd', hx('#3b2b29', .34), .6, 'metal', 2.4, metal=.2); mat('nhgr', hx('#8b8f90', .5), .5, 'metal', 2.4, course=60., block=.32, joint=.03, js=.45, metal=.15, grime=.2)
mat('nhco', hx('#aeaca6', .46), .9, 'concrete', 2.6, course=.28, block=9., joint=.012, js=.22, grime=.35); mat('nhso', (.022, .030, .055), .22, 'none', 2., course=1.0, block=1.65, joint=.05, js=.6, metal=.2, grime=.1); mat('nhgn', hx('#6d6a4a', .5), .95, 'plaster', 2., grime=.3); mat('nhsf', hx('#55504c', .5), .8, 'plaster', 2.)
N1 = Loc((3938.8, -25.9), (3963.4, 24.8)); NG = dict(frame=(.16, .17, .175), glass=(.38, .46, .52), mirror=.62, lit=.6, cool=.3, blinds=0.); ND = dict(frame=(.05, .05, .055), glass=(.2, .23, .25), mirror=.35, lit=.7, cool=.3, blinds=.05)
def fold(q, top, bot, m, back=None, soff='nhsf'):
    """A folded skin between two broken lines (u, y, o); back: the wall behind, to which a soffit runs."""
    for i in range(len(top) - 1):
        a, c, d, e = bot[i], bot[i + 1], top[i + 1], top[i]
        for t in ((a, c, d), (a, d, e)):
            if len(set(t)) < 3: continue
            p = [q.p(*k) for k in t]; n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); l = np.linalg.norm(n)
            if l < 1e-6: continue
            n = n / l; n = n if np.dot(n, q.N()) > 0 else -n; q.s.tri(p, tuple(n), m, uv=[(k[0], k[1]) for k in t])
        if back is not None: q.quad([(a[0], a[1], back), (c[0], c[1], back), c, a], (0, -1, 0), soff)
def strips(q, top, bot, n, seed):
    """Paler and darker plates among the copper."""
    if q.s.lod: return
    r = random.Random(seed); at_ = lambda L, u: float(np.interp(u, [p[0] for p in L], [p[1] for p in L])); of = lambda L, u: float(np.interp(u, [p[0] for p in L], [p[2] for p in L]))
    for k in range(n):
        i = r.randrange(len(top) - 1); lo, hi = max(top[i][0], bot[i][0]) + .1, min(top[i + 1][0], bot[i + 1][0]) - .1; l = r.uniform(2., 4.6)
        if hi - lo < 2.2: continue
        l = min(l, hi - lo); u = r.uniform(lo, hi - l); y1 = min(at_(top, u), at_(top, u + l)) - .15; y0 = max(at_(bot, u), at_(bot, u + l)) + .15
        if y1 - y0 < 1.: continue
        y = y0 + .33 * r.randrange(0, max(1, int((y1 - y0 - .33) / .33))); f = lambda uu, yy: of(bot, uu) + (of(top, uu) - of(bot, uu)) * (yy - at_(bot, uu)) / (at_(top, uu) - at_(bot, uu)) + .06
        q.quad([(u, y, f(u, y)), (u + l, y, f(u + l, y)), (u + l, y + .31, f(u + l, y + .31)), (u, y + .31, f(u, y + .31))], q.N(), 'nhcg' if k % 5 < 3 else 'nhcd')
def nhmu(b):
    G = N1; C, M, K = 'nhcu', 'nhgr', 'nhco'; b.m = C; b.small = .6; far = b.lod; q = lambda p, r: WL(b, G, p, r); P3 = lambda u, v, y: (G.p(u, v)[0], y, G.p(u, v)[1])
    flat = lambda pts, y, m='roofwhite': b.top(G.q(pts), y, m)
    def bend(us, v0, v1, m='roofwhite'):                                              # a roof folded along lines across the building: us [(u, y)]
        for (a, y0), (c, y1) in zip(us[:-1], us[1:]): b.quad([P3(a, v0, y0), P3(c, v0, y1), P3(c, v1, y1), P3(a, v1, y0)], ((y0 - y1) * G.u[0], c - a, (y0 - y1) * G.u[1]) if c - a > 0 else (0, 1, 0), m)
    def cu(p, r, y0, y1, m=C): w = q(p, r); w.face(0, w.L, y0, y1, 0, m); return w
    # ---- roofs and the copper of the upper levels, stepping back up the hill
    bend([(0, .5), (6.5, 1.1), (9., 2.1), (42., 2.1), (45., .8), (49.5, 1.7), (55., 1.), (60., .6)], -17.5, .4)
    flat([(-16.5, -36.5), (-16.5, -17.5), (57, -17.5), (60.6, -8), (62, -28), (58, -36.5)], 3.4); flat([(-21, -55), (17, -55), (17, -36.5), (-21, -36.5)], 7.2); bend([(17., 7.2), (24., 11.9), (43., 11.9)], -55., -36.5); bend([(43., 11.9), (47., 9.4), (57., 9.4)], -55., -36.5, 'roofwhite')
    flat([(47, -57), (72, -57), (72, -51), (57, -47), (47, -47)], 9.45); flat([(57, -46.8), (79.5, -51), (83.5, -34.6), (61, -27.8)], 11.); flat([(87, -54.4), (106.6, -57), (110, -42), (90.5, -37)], 5.8)
    k = [P3(79.5, -51, 10.9), P3(87, -54.4, 5.8), P3(90.5, -37, 5.8), P3(83.5, -34.6, 10.9)]; b.quad(k, (G.u[0] * .55, .83, G.u[1] * .55), C)
    flat([(61, -27.8), (83.5, -34.6), (105, -40), (110, -24.4), (62, -8)], 4.); flat([(60, -7.5), (66.5, 8.3), (74., 6.), (67, -10)], 1.2); flat([(67, -10), (74, 6.), (81, 3.6), (75.5, -12.6)], 2.0); flat([(75.5, -12.6), (81, 3.6), (126.3, -11.4), (121.5, -25.4)], 3.)
    if not far: b.top(G.q([(61.6, -27.4), (69, -29.5), (68, -21), (73.6, -13), (62.4, -9.4)]), 4.06, 'nhgn')
    for p, r, y0, y1 in (((-16.5, -17.5), (0, -17.5), -12., 4.1), ((0, -17.5), (57, -17.5), .3, 4.1), ((-21, -36.5), (-16.5, -36.5), -10., 3.2), ((57, -17.5), (60.6, -8), .4, 4.1), ((62, -8), (75.5, -12.6), .8, 4.7), ((75.5, -12.6), (110, -24.4), 1.8, 4.7), ((-21, -36.5), (17, -36.5), 3.2, 7.9), ((61, -27.8), (83.5, -34.6), 3.8, 11.7), ((57, -36.5), (61, -27.8), 3.2, 11.7), ((83.5, -34.6), (90.5, -37), 3.9, 7.4), ((90.5, -37), (110, -42), 3.9, 6.4),
                         ((110, -42), (106.6, -57), -8., 6.4), ((110, -24.4), (105, -40), -10., 4.7), ((-21, -55), (-21, -36.5), -8.5, 7.9), ((-16.5, -36.5), (-16.5, -17.5), -9., 4.1), ((79.5, -51), (57, -46.8), 9., 11.7), ((106.6, -57), (72, -51.4), -4., 6.4), ((17, -55), (-21, -55), -4.5, 7.9), ((72, -57), (43, -57), 1., 10.), ((43, -57), (43, -54.9), -2., 10.), ((104.6, -40.6), (110, -42), -10., 4.)): cu(p, r, y0, y1)
    w = q((17, -36.5), (57, -36.5)); w.poly([(0, 3.2), (40, 3.2), (40, 10.2), (30, 10.2), (26, 12.6), (7, 12.6), (0, 7.9)], 0, C); one(w, 30.6, 39., 4.2, 8.2, .03, M, 5, 1, NG)
    w = q((43, -55), (17, -55)); w.poly([(0, -4.5), (26, -4.5), (26, 7.9), (19, 12.6), (0, 12.6)], 0, C)
    x, z = G.p(67.5, -65); b.lathe(x, z, [(9.9, 0.), (9.9, 10.)], K, 24); b.top(circle(x, z, 9.6, 8 if far else 24), 9.3, 'nhgn')
    # ---- solar panels in rows
    for u0, v0, u1, v1, y in ((-19, -52, 13, -45.5, 7.5), (-19, -43.6, -9, -40, 7.5), (-2, -43.6, 13, -40, 7.5), (26, -51, 37, -45, 12.2), (26, -44, 37, -39.6, 12.2), (-14, -31, 47, -26.2, 3.8), (-14, -25.3, 49, -20.6, 3.8), (10, -16, 41, -10, 2.4), (10, -9.4, 41, -2.6, 2.4), (47, -16, 53, -10, 2.0), (47, -9.4, 53, -2.6, 2.0)): b.top(G.r(u0, v0, u1, v1), y, 'nhso')
    for p, y in (([(79, -10), (117.5, -21.6), (120.6, -13), (81.6, .4)], 3.3), ([(61.5, -35), (80.4, -40.6), (81.8, -35.4), (63, -30.4)], 11.3), ([(66, -43), (78, -48.6), (79.8, -42.2), (67.2, -39)], 11.3), ([(87.6, -50), (104, -53.4), (105, -49), (88.8, -45)], 6.1), ([(89, -44), (105.4, -47.8), (106.4, -43.4), (90.4, -39)], 6.1), ([(71, -23), (80, -28), (81.4, -19), (74, -16)], 4.3), ([(83, -31.6), (91, -34), (94, -22.4), (86, -20)], 4.3), ([(92, -34), (103, -36.6), (105.4, -26), (95, -22.6)], 4.3)): b.top(G.q(p), y, 'nhso')
    # ---- the north half of the west front: a copper skin in leaning facets over glass, ribbed metal and board-marked concrete
    w = q((0, .4), (59.6, .4)); L = 59.6; D = -2.4
    top = [(0, 1.1, 0.), (7., 1.7, .3), (18., 2.7, 1.0), (42., 2.7, 1.2), (50., 2.2, .7), (L, 1.2, 0.)]; bot = [(0, -5.6, -.5), (8., -5., -.2), (20., -3.9, .3), (41., -3.4, .2), (52., -2.5, .5), (L, -2., .9)]
    fold(w, top, bot, C, D); strips(w, top, bot, 34, 5)
    if not far:
        for i in range(5): a, c = top[i], top[i + 1]; w.quad([(a[0], a[1], a[2]), (c[0], c[1], c[2]), (c[0], c[1], -.4), (a[0], a[1], -.4)], (0, 1, 0), 'nhcd')
    w.face(0, 6., -13.5, -4.6, D, M); one(w, 6., 24., -9.1, -4.4, D, M, 10, 1, ND); w.face(6., 24., -13.5, -9.1, D, K); w.face(24., 40.5, -9.1, -3., D, K); w.face(40.5, 57.4, -9.1, -2., D, M, Pat(3.38, 1.76, .04, 3.34, .04, 1.72, .08, 0, 1, 1, **NG), 5, 4); w.face(57.4, L, -9.1, -1.6, D, M)
    w.box(57.2, 58.6, -9.1, -2., D, .6, K, top=0, always=True); w.quad([(24., -9.1, D), (24., -9.1, .2), (24., -4.0, .2), (24., -3.6, D)], w.N(-1, 0, 0), K) if not far else None
    if not far:                                                                     # the slatted shade before the cafe
        for i in range(8): w.box(5.6, 23.6, -4.95 - .16 * i, -4.87 - .16 * i, -2.0 + .5 * i, -1.75 + .5 * i, 'nhcd', bottom=False, sides=False)
        for u in (7., 12.4, 17.8, 23.): x0, x1 = w.p(u, -5., -2.2), w.p(u, -6.1, 1.9); b.bar(x0, x1, .06, 'nhcd'); b.bar(w.p(u, -9.1, -.6), x1, .06, 'nhcd')
    # the plinth: terrace, slanting concrete walls, the way in below
    F = 3.4; w.quad([(0, -9.1, D), (L, -9.1, D), (L, -9.1, F), (0, -9.1, F)], (0, 1, 0), 'slab'); w.face(0, 31.5, -14.5, -8.2, F, K); w.face(31.5, 36.4, -10.6, -8.2, F, K); w.face(31.5, 36.4, -14.5, -13.4, F, K); w.face(36.4, 43., -17., -8.2, F, K); w.face(43., 54.4, -10.2, -8.2, F, K); w.face(54.4, L + 2., -17., -8.2, F, K)
    one(w, 31.5, 36.4, -13.4, -10.6, F - .9, 'nhsf', 3, 1, ND); one(w, 43., 54.4, -17., -10.2, F - 3.2, 'nhsf', 8, 2, {**ND, 'room': 2, 'lit': 1.}); w.quad([(43., -10.2, F - 3.2), (54.4, -10.2, F - 3.2), (54.4, -10.2, F), (43., -10.2, F)], (0, -1, 0), 'nhsf')
    for u, s in ((43., 1), (54.4, -1)): w.quad([(u, -17., F - 3.2), (u, -17., F), (u, -10.2, F), (u, -10.2, F - 3.2)], w.N(s, 0, 0), K)
    if not far:
        w.text('Natural History Museum of Utah', 48.7, -9.75, .5, F + .03, F + .03, 'nhcd', 'DejaVu Sans', 'normal', .06)
        w.poly([(26.5, -14.5), (31.4, -14.5), (31.4, -8.6), (30.2, -6.4), (28.6, -8.2)], F + .55, K); w.quad([(31.4, -14.5, F), (31.4, -14.5, F + .55), (31.4, -8.6, F + .55), (31.4, -8.6, F)], w.N(1, 0, 0), K)
    e = q((0, .4), (0, .4 + F)); e.face(0, F, -14.5, -8.2, 0, K)
    e = q((0, -17.5), (0, .4)); e.poly([(0, -9.), (15.5, -9.), (17.9, -5.6), (17.9, 1.1), (0, 1.1)], 0, C); e.face(0, 17.9, -14.5, -9., -.6, K); e.quad([(0, -9., -.6), (17.9, -9., -.6), (17.9, -9., 0), (0, -9., 0)], (0, -1, 0), 'nhsf')
    # ---- the fold between the halves: ribbed metal, one picture window, the copper coming down to the right
    w = q((60, -7.6), (66.5, 8.4)); L2 = w.L; w.poly([(0, -2.6), (8.6, -4.0), (14.4, -9.2), (15.6, -13.4), (L2, -13.4), (L2, 1.6), (0, 1.6)], .1, C); w.face(0, 15.8, -9.1, -2.4, -.9, M); w.face(0, L2, -17., -9.1, -.6, K); one(w, 8.2, 12.6, -8.2, -5.2, -.87, M, 1, 1, NG)
    w.quad([(0, -2.6, -.9), (8.6, -4., -.9), (8.6, -4., .1), (0, -2.6, .1)], (0, -1, 0), 'nhsf'); w.quad([(8.6, -4., -.9), (14.4, -9.2, -.9), (14.4, -9.2, .1), (8.6, -4., .1)], w.N(-.67, -.74, 0), 'nhsf')
    # ---- the south half: copper to the ground at the fold, then higher and higher over concrete and ribbed metal
    w = q((66.5, 8.4), (126.3, -11.4)); L3 = w.L; top = [(0, 1.6, .1), (10., 2.9, .7), (30., 3.7, .9), (50., 3.6, .6), (L3, 3.4, 0.)]; bot = [(0, -13.4, -1.), (12., -13.4, -.6), (15.6, -7.2, .1), (46., -5.6, .4), (L3, -2.4, .5)]
    fold(w, top, bot, C, -1.5); strips(w, top, bot, 44, 8); w.face(1., 15.6, -14.5, -13.2, -1.1, K); w.face(11.5, 47., -14.5, -5.4, -1.5, K); w.face(47., L3, -10.6, -2.2, -1.5, M); w.face(47., L3, -14.5, -10.6, -1.3, K)
    if not far:
        for i in range(4): a, c = top[i], top[i + 1]; w.quad([(a[0], a[1], a[2]), (c[0], c[1], c[2]), (c[0], c[1], -.5), (a[0], a[1], -.5)], (0, 1, 0), 'nhcd')
    w = q((126.3, -11.4), (121.5, -25.4)); w.poly([(0, -2.4), (w.L, .8), (w.L, 3.4), (0, 3.4)], .1, C); w.face(0, w.L, -10.6, 1., -1., M); w.face(0, w.L, -14.5, -10.6, -.8, K); w.quad([(0, -2.4, -1.), (w.L, .8, -1.), (w.L, .8, .1), (0, -2.4, .1)], (0, -1, 0), 'nhsf')
    w = q((121.5, -25.4), (110, -24.5)); w.face(0, w.L, -10.6, 3.4, 0, M)

# ================================================================ Salt Lake City Marriott University Park, 480 Wakara Way (way/1302990546)
mat('mabr', (.188, .138, .104), .9, 'plaster', 1.8, course=.075, block=.22, joint=.010, js=.1, grime=.25, alt=(.162, .118, .088), var=.3); mat('mawh', hx('#dedad0', .58), .7, 'plaster', 2., grime=.2); mat('mafr', hx('#6f7f8c', .5), .4, 'metal', 2.)
M0 = Loc((3284.7, 569.5), (3333.2, 557.5)); MG = dict(frame=(.10, .12, .14), glass=(.22, .30, .38), mirror=.42, spanc=(.16, .22, .28), spanm=.15, lit=.4, cool=.15, blinds=.35)
def marriott(b):
    G = M0; B, W = 'mabr', 'mawh'; b.m = B; b.small = .5; far = b.lod; q = lambda p, r: WL(b, G, p, r); T = 22.1; R = 21.7; F = 2.95
    T0 = [(0, 0), (50, 0), (64.5, -14.5), (64.5, -21.4), (96.7, -21.5), (96.7, -13.9), (102.6, -7.9), (70.6, 24), (64.6, 18), (64.6, 16.6), (50.9, 16.5), (50.9, 19.1), (0, 18.9)]
    lid(b, G, T0, R, T - R, B, 'roofwhite'); x, z = G.p(75, -6.7); b.box(x, R, z, 9., 5.2, 5., B, 'roofwhite', G.a); lid(b, G, [(64.5, -26.5), (96.7, -26.5), (96.7, -21.5), (64.5, -21.4)], 14.8, .6, B)
    def body(w, L, foot, last=None, groups=True, top=T, n4=4, ribbon=True):
        """Four rows of wide windows and a ribbon over them."""
        y0 = 6.35; w.face(0, L, foot, y0, 0, B); y1 = y0 + F * n4; n = max(1, round(L / 7.8)); c = L / n; W4 = 6.2 if c > 7 else c * .8
        w.face(0, L, y0, y1, 0, B, Pat(c, F, (c - W4) / 2, (c + W4) / 2, 1.05, 2.7, .16, 0, 4 if W4 > 4 else 2, 1, **MG), n, n4)
        if ribbon: w.face(0, L, y1, y1 + 1.05, 0, B); curt(w, .8, L - .8, y1 + 1.05, y1 + 2.7, max(1, round((L - 1.6) / 1.6)), 1, .02, MG, 1, 1, .02); w.face(0, .8, y1 + 1.05, y1 + 2.7, 0, B); w.face(L - .8, L, y1 + 1.05, y1 + 2.7, 0, B); w.face(0, L, y1 + 2.7, top, 0, B)
        else: w.face(0, L, y1, top, 0, B)
    # ---- south, the drive: recessed glass behind white columns, the blue glass bay, the canopy
    w = q((0, 19), (50.9, 19)); body(w, 43.6, 6.35); w.face(43.6, 50.9, 6.35, T, 0, B, Pat(7.3, F, 2.0, 5.2, 1.05, 2.7, .16, 0, 2, 1, **MG), 1, 5)
    w.box(0, 50.9, 5.6, 6.35, -.1, .12, W, always=True); curt(w, .4, 50.5, 1.2, 5.6, 26, 1, .1, {**MG, 'room': 2, 'lit': .9}, 1, 2, -2.2); w.quad([(0, 5.6, -2.2), (50.9, 5.6, -2.2), (50.9, 5.6, 0), (0, 5.6, 0)], (0, -1, 0), W)
    for u in [.5 + 7.13 * i for i in range(8)]: w.box(u - .35, u + .35, 1.2, 5.6, -.8, -.1, W, top=0, bottom=False, always=True)
    [w.face(a, c, 1.2, 5.6, 0, B) for a, c in ((-.0, .12),)]
    w = q((50.9, 16.5), (64.6, 16.5)); curt(w, .15, w.L - .15, 6.2, 21.2, 8, 5, .75, {**MG, 'glass': (.20, .32, .46), 'mirror': .5}, 1, 1); w.face(0, w.L, 21.2, T, 0, B); curt(w, 0, w.L, 2., 6.2, 8, 1, .1, {**MG, 'room': 2, 'lit': 1.}, 1, 2); [w.face(a, c, 6.2, 21.2, 0, B) for a, c in ((0, .15), (w.L - .15, w.L))]
    w = q((50.9, 19), (50.9, 16.5)); w.face(0, w.L, 1.2, T, 0, B); w = q((64.6, 16.5), (64.6, 18)); w.face(0, w.L, 1.2, T, 0, B)
    w = q((64.6, 18), (70.6, 24)); w.face(0, w.L, 1.5, T, 0, B); [one(w, 3.0, 5.4, 7.4 + F * i, 9.05 + F * i, .02, B, 2, 1, MG) for i in range(5)]
    w = q((70.6, 24), (102.6, -7.9)); body(w, w.L, 1.5)
    c = [(51.3, 16.6), (51.6, 30.9), (63.7, 31), (70.2, 24.3), (64.7, 18.2), (64.6, 16.6)]; b.extrude(G.q(c), 5.7, 8.1, B, 'roofwhite'); b.top(G.q(c), 5.7, W, down=True)
    for u, v in ((52.3, 30.2), (63., 30.2), (68.6, 24.6), (52.1, 22.)): x, z = G.p(u, v); b.box(x, 1.4, z, 1.2, 4.3, 1.2, B, a=G.a)
    if not far: w = q((51.6, 30.95), (63.7, 31.)); w.text('Marriott', 9.4, 6.35, 1.05, .04, .04, 'mawh', 'DejaVu Serif', 'bold', .03)
    # ---- north, the garden: the glass wall over the diagonal, the low glass roof on white columns
    w = q((50, 0), (0, 0)); L = w.L; body(w, L, 6.); w.face(28., L, 1., 6., 0, B); w.quad([(0, 6., 0), (28, 6., 0), (28, 4.2, 4.2), (0, 4.2, 4.2)], w.N(0, 4.2, 1.8), 'mafr'); w.box(0, 28, 1., 4.2, 0, 4.2, B, top=0, always=True); curt(w, 0, L, -4.4, 1., 22, 1, .1, {**MG, 'room': 2, 'lit': .9}, 1, 2, -.4)
    for u in [.6 + 5.36 * i for i in range(6)]: w.box(u - .32, u + .32, -4.4, 1., 3.4, 4.0, W, top=0, bottom=False, always=True)
    b.tri([w.p(28, 4.2, 0), w.p(28, 4.2, 4.2), w.p(28, 6., 0)], w.N(1, 0, 0), B)
    w = q((64.5, -14.5), (50, 0)); L = w.L; curt(w, .4, L - .4, 4.2, 21., 12, 6, .05, {**MG, 'glass': (.24, .34, .42), 'mirror': .5}, 1, 2); w.face(0, L, 21., T, 0, B); w.face(0, L, 1., 4.2, 0, B); [w.face(a, c, 4.2, 21., 0, B) for a, c in ((0, .4), (L - .4, L))]; curt(w, 0, L, -4.4, 1., 9, 1, .1, {**MG, 'room': 2, 'lit': .9}, 1, 2, -.3)
    w = q((96.7, -26.5), (64.5, -26.5)); body(w, w.L, -4.4, top=15.4, n4=3, ribbon=False)
    # ---- both ends, and what no picture shows, plain
    for p, r, y1 in (((0, 0), (0, 18.9), T), ((64.5, -26.5), (64.5, -14.5), 15.4), ((96.7, -13.9), (96.7, -26.5), 15.4), ((102.6, -7.9), (96.7, -13.9), T)): w = q(p, r); w.face(0, w.L, -4.4, y1, 0, B)
    w = q((64.5, -21.4), (64.5, -14.5)); w.face(0, w.L, 15.4, T, 0, B); w = q((96.7, -21.4), (64.5, -21.4)); w.face(0, w.L, 14.8, T, 0, B); w = q((96.7, -13.9), (96.7, -21.4)); w.face(0, w.L, 15.4, T, 0, B)
    b.extrude(G.r(-3.8, 8.4, 0, 19.9), -4.4, 18.1, B, 'roofwhite')
    w = q((-2.6, 24), (26.4, 24)); L = w.L; curt(w, 0, L, .4, 4.2, 14, 1, .1, MG, 1, 2); b.quad([w.p(0, 4.2, 0), w.p(L, 4.2, 0), w.p(L, 7.6, -4.9), w.p(0, 7.6, -4.9)], w.N(0, 4.9, 3.4), 'mafr', like(Pat(2.07, 6., .05, 2.02, .05, 5.95, .05, 0, 1, 3, **MG), L / 14, 5.96), [(0, 0), (L, 0), (L, 5.96), (0, 5.96)])      # the pool under its leaning glass
    for u, s in ((0, -1), (L, 1)): b.tri([w.p(u, 4.2, 0), w.p(u, 4.2, -4.9), w.p(u, 7.6, -4.9)], w.N(s, 0, 0), B); w.quad([(u, .4, 0), (u, .4, -4.9), (u, 4.2, -4.9), (u, 4.2, 0)], w.N(s, 0, 0), B)
    if not far:
        for i, u in enumerate((54.6, 57.6, 60.6)): x, z = G.p(u, 36.); b.lathe(x, z, [(.09, 1.6), (.05, 12.4), (0, 12.5)], 'steel', 6)

LANDMARKS = [
    at('student_life_center', 'George S. Eccles Student Life Center', S2, (20., -50.), 1470.4, slc, 600, [(20, 6), (60, 5), (45, -60), (78, -20), (-8, -20), (2, -115), (30, -132), (-26, -55)], 335703104),
    at('university_guest_house', 'University Guest House', U0, (52., 30.), 1487.5, guest, 600, [(20, -4), (46, -4), (-6, 14), (56, 20), (75, 34), (68, 66), (95, 70), (107, 46), (20, 26)], 175300980),
    at('fort_douglas_museum', 'Fort Douglas Military Museum', F0, (16., 14.), 1488.1, fdm, 300, [(4, -3), (16, -3), (30, -3), (37, 8), (37, 24), (17, 33), (4, 31)], 238500757),
    at('huntsman_mental_health', 'Huntsman Mental Health Institute', H0, (110., 30.), 1504.7, rise(hmhi, 5.), 480, [(-3, 7), (20, 24), (60, 30), (98, 34), (102, 45), (130, 64), (180, 84), (215, 90), (252, 40), (170, 30), (122, 10), (57, -10), (15, -8)], 33660777),
    at('natural_history_museum', 'Natural History Museum of Utah', N1, (50., -25.), 1533.6, rise(nhmu, 17.), 600, [(20, 8), (48, 12), (70, 16), (100, 4), (130, -14), (-4, -8), (-24, -45), (0, -62), (90, -62), (115, -45)], 154223785),
    at('marriott_university_park', 'Salt Lake City Marriott University Park', M0, (50., 2.), 1476.5, marriott, 600, [(20, 24), (57, 36), (90, 12), (20, -6), (50, -10), (80, -31), (-8, 10)], 1302990546),
]
