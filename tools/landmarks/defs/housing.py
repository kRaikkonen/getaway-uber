# Student housing of the University of Utah on Fort Douglas: Peterson Heritage Center, Chapel Glen 802 to 804, Sage Point.
# Heights, roofs and outlines: lidar 2023; colours: NAIP and the videos. Seen in "The University of Utah | UofU | 8K Campus Drone Tour" (YouTube kKFJDqsn7V4, watched only): 764..795 s,
# "VeeTravels" walking tour (3U1SIz1-w5c, watched only): 2560..2745 s, "SagePoint" by UtahVolleyball (tt9HbGd66js, watched only): 10..34 s, 303 s; campus.json. Plans: OpenStreetMap.
import kit
from kit import *

class Fr:
    """A turned frame: s along a -> c, o to the side given by flip (1: the outside of a -> c is -o). Walls and roofs are named by (s, o)."""
    def __init__(f, b, a, c, flip=1):
        l = math.hypot(c[0] - a[0], c[1] - a[1]); f.b, f.a, f.t = b, a, ((c[0] - a[0]) / l, (c[1] - a[1]) / l); f.n = (-f.t[1] * flip, f.t[0] * flip)
    def P(f, s, o): return (f.a[0] + f.t[0] * s + f.n[0] * o, f.a[1] + f.t[1] * s + f.n[1] * o)
    def V(f, s, o, y): x, z = f.P(s, o); return (x, y, z)
    def ring(f, *q): return cw([f.P(*p) for p in q])
    def rect(f, s0, o0, s1, o1): return f.ring((s0, o0), (s1, o0), (s1, o1), (s0, o1))
    def wall(f, s0, o0, s1, o1, ds, do):
        """The wall between two points that looks to (ds, do)."""
        A, C = f.P(s0, o0), f.P(s1, o1); w = f.b.wall(A, C); n = (f.t[0] * ds + f.n[0] * do, f.t[1] * ds + f.n[1] * do); return w if w.n[0] * n[0] + w.n[1] * n[1] > 0 else f.b.wall(C, A)
    def up(f, q, mat, pat=None, uv=None, down=False, ao=None):
        """A sloping piece [(s, o, y)...], three or four corners, seen from above; uv measured along the first edge and up the slope."""
        p = [np.array(f.V(*c)) for c in q]; n = np.cross(p[1] - p[0], p[2] - p[0]); n = n / np.linalg.norm(n); n = -n if (n[1] < 0) != down else n
        if uv is None: e = p[1] - p[0]; e = e / np.linalg.norm(e); g = np.cross(n, e); g = g if np.dot(g, p[2] - p[0]) > 0 else -g; uv = [(float(np.dot(c - p[0], e)) + 40., float(np.dot(c - p[0], g))) for c in p]
        f.b.fan([tuple(c) for c in p], [(0, 1, 2)] if len(p) == 3 else [(0, 1, 2), (0, 2, 3)], tuple(n), mat, pat, uv, ao)
    def box(f, s0, o0, s1, o1, y0, y1, mat, top=None): f.b.extrude(f.rect(s0, o0, s1, o1), y0, y1, mat, top or mat)

mat('phbrick', (.41, .262, .160), .9, 'brick', 1.6, course=.075, block=.21, joint=.008, js=.3, grime=.3, alt=(.335, .20, .115), var=.35); mat('phcap', (.36, .27, .18), .8, 'concrete', 3., grime=.3); mat('phroof', (.098, .084, .072), .62, 'metal', 3., metal=.08, grime=.2)
mat('phfascia', (.062, .045, .033), .7, 'metal', 3., metal=.2, grime=.2); mat('phflat', (.44, .345, .25), .92, 'roof', 4., grime=.35); mat('phred', (.42, .012, .022), .7, 'none', 9.); mat('phfw', (.74, .73, .70), .5, 'none', 9.); mat('phblack', (.018, .018, .020), .4, 'metal', 3.); mat('phsteel', (.14, .125, .11), .5, 'metal', 2., metal=.5)
PHG = dict(glass=(.11, .115, .12), mirror=.20, frame=(.02, .02, .022), lit=.55, cool=.15, blinds=0.)

def peterson(b):
    """The dining hall of the residence halls: a dark hipped metal roof over a tall window and an arched door, flat tan brick wings with tall slots, a low round end."""
    B, C, far = 'phbrick', 'phcap', b.lod; b.m = B; b.small = .5; b.floodf = lambda x, y, z, n: .14 * math.exp(-max(y, 0) / 6.) if n[1] < .5 else 0.
    f = Fr(b, (3227.49, -230.17), (3261.15, -182.88), -1); LOW = -2.6; R = 11.5
    G = lambda w, h, px, py, **k: Pat(w, h, .03, w - .03, .03, h - .03, .12, 0, px, py, .05, **{**PHG, **k})
    def plain(s0, o0, s1, o1, ds, do, y1=R, y0=LOW): w = f.wall(s0, o0, s1, o1, ds, do); w.face(0, w.L, y0, y1, 0, B); return w
    def slots(w, us, wd):
        w.holes(0, w.L, LOW, R, [Hole(u, .75, wd, 9.35, 0, .55, G(wd, 9.35, 1, 5)) for u in us], B)
        if not far:
            for u in us:                                                                 # a steel grille shades the upper third of every slot
                w.box(u - wd / 2 - .15, u + wd / 2 + .15, 8.55, 8.62, .0, 1.15, 'phsteel', always=True); [w.box(u + k * wd / 5 - .03, u + k * wd / 5 + .03, 8.40, 8.55, 0, 1.15, 'phsteel') for k in (-2.5, -1.25, 0, 1.25, 2.5)]
                w.box(u - wd / 2, u + wd / 2, 4.6, 5.1, -.5, -.42, 'phblack')
            w.box(us[0] - wd / 2 - .3, us[-1] + wd / 2 + .3, 8.38, 8.50, 1.10, 1.22, 'phsteel')
    def banner(w, u): w.box(u - .03, u + .03, 3.9, 8.3, .12, .85, 'phred', always=True)
    # the two wings
    w = f.wall(.9, .55, 19.4, .55, 0, -1); u0 = lambda s: abs(math.hypot(w.p(0, 0)[0] - f.P(s, .55)[0], w.p(0, 0)[2] - f.P(s, .55)[1])); S = [4.4, 7.6, 10.8, 14.0, 17.2]; slots(w, sorted(u0(s) for s in S), 2.0); [banner(w, u0(s)) for s in (9.2, 12.4, 15.6)]
    w = f.wall(40.3, .55, 55.5, .55, 0, -1); S = [42.9, 45.9]; slots(w, sorted(u0(s) for s in S), 1.8); banner(w, u0(44.4))
    plain(.9, .55, .9, 13.4, -1, 0); plain(19.4, .55, 19.4, 6., 1, 0); plain(40.3, .55, 40.3, 6., -1, 0); plain(55.5, .55, 55.5, 28., 1, 0); plain(46.9, 28., 55.5, 28., 0, 1); plain(46.9, 28., 46.9, 29.8, 1, 0); plain(41., 29.8, 46.9, 29.8, 0, 1)
    fl = [f.ring((.9, .55), (19.4, .55), (19.4, 13.4), (.9, 13.4)), f.ring((11.6, 13.4), (19.4, 13.4), (19.4, 34.6), (11.6, 34.6)), f.ring((40.3, .55), (55.5, .55), (55.5, 28.), (46.9, 28.), (46.9, 29.8), (40.3, 29.8))]
    for q in fl: b.top(q, R - .06, 'phflat')
    for a, c, d in (((.9, .55), (19.4, .55), (0, -1)), ((40.3, .55), (55.5, .55), (0, -1)), ((55.5, .55), (55.5, 28.), (1, 0)), ((.9, .55), (.9, 13.4), (-1, 0)), ((46.9, 28.), (55.5, 28.), (0, 1))):
        w = f.wall(*a, *c, *d); w.box(0, w.L, R - .22, R + .04, -.35, .06, C, always=True)
    # the north wing: a parapet all round, the plant, a brick roof house
    H = 12.6; w = plain(-12.7, 13.4, 11.6, 13.4, 0, -1, H); plain(-12.7, 13.4, -12.7, 34.6, -1, 0, H); plain(-12.7, 34.6, 16.6, 34.6, 0, 1, R); w = f.wall(-12.7, 34.6, 11.6, 34.6, 0, 1); w.face(0, w.L, R, H, 0, B); plain(11.6, 13.4, 11.6, 34.6, 1, 0, H, R - .1)
    q = f.rect(-12.7, 13.4, 11.6, 34.6); b.top(q, R - .06, 'phflat'); b.parapet(q, R - .06, H - R + .06, .35, B)
    f.box(1.6, 28.3, 11.6, 34.6, R - .1, 14.75, B, 'phflat')
    if not far: w = f.wall(1.6, 28.3, 11.6, 28.3, 0, -1); w.face(1.4, 2.4, R, R + 2.1, .03, 'phfascia'); [f.b.moulding(f.rect(1.6, 28.3, 11.6, 34.6), 14.55, [(0, 0), (.06, 0), (.06, .22), (0, .22)], C)]
    for s0, o0, s1, o1, h in ((1.2, 15.4, 5.4, 16.8, 1.5), (1.9, 17.8, 6.6, 19.2, 1.7), (-8.6, 22.0, -4.4, 23.4, 1.0), (-1.8, 23.6, 3.0, 25.2, 1.5), (3.4, 24.4, 4.8, 25.8, 1.4)): f.box(s0, o0, s1, o1, R, R + h, 'machine')
    f.box(-15.6, 20.4, -12.7, 34., LOW, 5.6, B, 'phflat')                                   # a low piece on the north side, seen by the lidar only
    # the low round end on the south
    arc = [(55.5, 1.3), (58.6, 1.6), (60.4, 5.), (61.7, 9.6), (62.1, 14.6), (61.5, 20.6), (59.4, 24.6), (56.3, 27.6), (55.5, 27.6)]
    if not far:                                                                          # the round wall drawn finer
        k = [arc[1], *arc[1:-1], arc[-2]]; arc = [arc[0], *[tuple(.5 * (2 * k[i][j] + (k[i + 1][j] - k[i - 1][j]) * t + (2 * k[i - 1][j] - 5 * k[i][j] + 4 * k[i + 1][j] - k[i + 2][j]) * t * t + (3 * k[i][j] - k[i - 1][j] - 3 * k[i + 1][j] + k[i + 2][j]) * t ** 3) for j in (0, 1)) for i in range(1, len(k) - 2) for t in (0, 1 / 3, 2 / 3)], *arc[-2:]]
    for a, c in zip(arc[:-1], arc[1:]):
        m = ((a[0] + c[0]) / 2 - 56., (a[1] + c[1]) / 2 - 14.5); w = f.wall(*a, *c, *m); w.face(0, w.L, LOW, 7.4, 0, B); w.quad([(0, 5.9, -.4), (w.L, 5.9, -.4), (w.L, 7.4, -.4), (0, 7.4, -.4)], w.N(0, 0, -1), B); w.box(0, w.L, 7.3, 7.45, -.42, .06, C, always=True)
    b.top(f.ring(*arc), 5.9, 'phflat')
    # the hall: side recesses of dark glass, the front between brick piers, the arch, the great window
    for s0, s1 in ((19.4, 21.0), (39.0, 40.3)): w = f.wall(s0, 5., s1, 5., 0, -1); w.face(0, w.L, LOW, .3, 0, B); w.face(0, w.L, .3, 13.7, 0, B, Pat(w.L, 2.2, .05, w.L - .05, .04, 2.16, .12, 0, 1, 1, .05, **PHG), 1, 6)
    for s, d in ((21., -1), (39., 1)): plain(s, 1.6, s, 5., d, 0, 13.7)
    w = f.wall(21., 1.6, 39., 1.6, 0, -1); m = w.L / 2; T = 13.75; ww = 4.85
    w.holes(0, w.L, LOW, 6.5, [Hole(m, .1, 7.6, 4.75, 1, .6, None, seg=18)], B); f0 = Hole(m, .1, 7.6, 4.75, 1, .6)
    w.poly(f0.ring(18 if not far else 4), -.6, 'phblack', pat=G(7.6, 4.75, 1, 1), uv0=(m - 3.8, .1))
    if not far:
        for u in (-1.9, -.48, .48, 1.9): h = .95 + math.sqrt(max(0, 3.8 ** 2 - u * u)); w.box(m + u - .06, m + u + .06, .1, h, -.6, -.5, 'phfw')
        w.box(m - 3.72, m + 3.72, 2.45, 2.55, -.6, -.52, 'phfw'); w.box(m - .42, m + .42, 1., 4.6, -.6, -.54, 'phred', always=True); w.box(m - .30, m + .30, .15, .95, -.6, -.54, 'phfw'); w.text('U', m, 2.0, .42, -.54, -.52, 'phfw', font='DejaVu Serif')
        n = 18; r = Hole(m, .1, 7.6, 4.75, 1).ring(n); q = Hole(m, .1, 7.6, 4.75, 1).ring(n, .3); w.band(r[1:] + r[:1], q[1:] + q[:1], .015, 'phcap')
        w.text('PETERSON', m - 5.9, 2.75, .20, .0, .02, 'phblack'); w.text('HERITAGE CENTER', m - 5.9, 2.4, .20, .0, .02, 'phblack')
    for u0_, u1_ in ((0, m - ww - 1.95 - .15), (m - ww - .75, m - ww), (m + ww, m + ww + .75), (m + ww + 2.1, w.L)): w.face(u0_, u1_, 6.5, T, 0, B)
    for q in (-1, 1):                                                                        # a small window between two piers on each side
        a, c = sorted((m + q * (ww + .75), m + q * (ww + 2.1))); w.face(a, c, 6.5, 9.4, 0, B); w.face(a, c, 9.4, T, -.25, 'phblack', G(1.35, T - 9.4, 1, 3))
        w.quad([(a, 9.4, -.25), (a, T, -.25), (a, T, 0), (a, 9.4, 0)], w.N(1, 0, 0), B); w.quad([(c, 9.4, -.25), (c, T, -.25), (c, T, 0), (c, 9.4, 0)], w.N(-1, 0, 0), B); w.quad([(a, 9.4, -.25), (c, 9.4, -.25), (c, 9.4, 0), (a, 9.4, 0)], (0, 1, 0), C)
        if not far: v = m + q * (ww + .38); w.box(v - .13, v + .13, 10.2, T, 0, .02, 'phblack', always=True); w.box(v - .3, v + .3, 9.0, 9.25, 0, .35, 'phblack'); v = m + q * (ww + 2.6); w.box(v - .13, v + .13, 10.2, T, 0, .02, 'phblack', always=True)
    w.face(m - ww, m + ww, 7.35, T, -.3, 'phblack', Pat(ww * 2 / 11, (T - 7.35) / 3, 0.02, ww * 2 / 11 - .02, .02, (T - 7.35) / 3 - .02, .08, 0, 1, 1, .035, **{**PHG, 'lit': .8}), 11, 3); w.face(m - ww, m + ww, 6.5, 7.2, 0, B); w.box(m - ww - .05, m + ww + .05, 7.2, 7.38, -.3, .12, C, always=True)
    for q in (-1, 1): w.quad([(m + q * ww, 7.35, -.3), (m + q * ww, T, -.3), (m + q * ww, T, 0), (m + q * ww, 7.35, 0)], w.N(-q, 0, 0), B)
    if not far:
        for u in (-4.45, -2.35, -.62, .62, 2.35, 4.45): w.box(m + u - .055, m + u + .055, 7.35, T, -.3, -.18, 'phfw')
        w.box(m - ww, m + ww, 9.15, 9.24, -.3, -.2, 'phfw')
    # the back of the hall: plain, nobody saw it
    plain(18.4, 34.6, 18.4, 43.6, -1, 0, 13.7); plain(41., 29.8, 41., 43.6, 1, 0, 13.7); plain(18.4, 43.6, 41., 43.6, 0, 1, 13.7); w = f.wall(16.6, 34.6, 18.4, 34.6, 0, 1)
    for s, o0, o1, d in ((19.4, 5., 34.6, -1), (40.3, 5., 29.8, 1)): w = f.wall(s, o0, s, o1, d, 0); w.face(0, w.L, R - .1, 13.7, 0, B)
    # the roof: standing seams, a deep fascia over the great window
    s0, s1, o0, o1, ya, yt, m0, oa, ob = 16.75, 42.45, .35, 44.9, 13.88, 17.98, 29.6, 12.9, 32.4; seam = None if far else Pat(.55, 40., 0., .01, 0., .01, .05, cap=.09, capc=(.036, .031, .027)); r = 'phroof'
    if far: f.b.top(f.rect(s0, o0, s1, o1), ya - .16, 'phfascia', down=True)
    else: b.top(f.rect(s0, o0, s1, o1), ya - .16, 'phfascia', down=True, ao=.6)
    f.up([(s0, o0, ya), (s1, o0, ya), (m0, oa, yt)], r, seam); f.up([(s0, o1, ya), (s1, o1, ya), (m0, ob, yt)], r, seam); f.up([(s0, o0, ya), (s0, o1, ya), (m0, ob, yt), (m0, oa, yt)], r, seam); f.up([(s1, o0, ya), (s1, o1, ya), (m0, ob, yt), (m0, oa, yt)], r, seam)
    for a, c, d in (((s0, o0), (s1, o0), (0, -1)), ((s0, o1), (s1, o1), (0, 1)), ((s0, o0), (s0, o1), (-1, 0)), ((s1, o0), (s1, o1), (1, 0))): w = f.wall(*a, *c, *d); w.face(0, w.L, ya - .16, ya, 0, 'phfascia')
    w = f.wall(21., o0, 39., o0, 0, -1); w.box(0, w.L, ya - .72, ya + .02, -1.1, .22, 'phfascia', always=True, pat=None if far else Pat(.6, .74, 0., .01, 0., .01, .05, cap=.07, capc=(.03, .022, .016)))
    if not far:
        for p, q in (((s0, o0, ya), (m0, oa, yt)), ((s1, o0, ya), (m0, oa, yt)), ((s0, o1, ya), (m0, ob, yt)), ((s1, o1, ya), (m0, ob, yt)), ((m0, oa, yt), (m0, ob, yt))): b.bar(f.V(p[0], p[1], p[2] + .04), f.V(q[0], q[1], q[2] + .04), .075, r)
        for k in range(3):                                                                   # snow guards over the front
            o = 1.5 + k * .55; y = ya + (o - o0) * (yt - ya) / (oa - o0); t = (o - o0) * (m0 - s0) / (oa - o0); n = int((s1 - s0 - 2 * t - .8) / 1.1)
            for j in range(n + 1): s = s0 + t + .4 + (k % 2) * .55 + j * 1.1; f.up([(s - .07, o, y + .03), (s + .07, o, y + .03), (s + .07, o + .03, y + .15), (s - .07, o + .03, y + .15)], 'phfw')

# --- blocks with gabled roofs: one roof is a heap of sloping planes, each over its own patch of the plan; the walls end where the roof above them is
def sloped(f, planes, outline, inset, mat, trim, fasc=.24, soffit=True):
    """planes: [(patch polygon in (s, o), height function)]; draws the roof cut to the outline, its white edge boards and the underside; returns height(s, o)."""
    from shapely.geometry import Point
    b = f.b; O = Polygon(outline); R = [(p if hasattr(p, 'geom_type') else Polygon(p).buffer(0), h) for p, h in planes]; RB = [(p.buffer(.02), h) for p, h in R]; [shapely.prepare(p) for p, _ in RB]
    def tops_(s, o):
        s, o = np.asarray(s, float), np.asarray(o, float); return np.max([np.where(shapely.contains_xy(p, s, o), h(s, o), -99.) for p, h in RB], axis=0)
    def top(s, o, many=False):
        v = tops_(s, o); return v if many else float(v) if v > -90 else None
    def over(h, k):
        """Where plane k lies above plane h: a half plane, cut to a big square."""
        f0 = lambda s, o: k(s, o) - h(s, o) - .004; c = f0(0., 0.); gs, go = f0(1., 0.) - c, f0(0., 1.) - c; l = math.hypot(gs, go)
        if l < 1e-6: return Polygon([(-300, -300), (300, -300), (300, 300), (-300, 300)]) if c > 0 else Polygon()
        gs, go, c = gs / l, go / l, c / l; x, y = -c * gs, -c * go; return Polygon([(x - go * 400, y + gs * 400), (x + go * 400, y - gs * 400), (x + go * 400 + gs * 400, y - gs * 400 + go * 400), (x - go * 400 + gs * 400, y + gs * 400 + go * 400)])
    for i, (p, h) in enumerate(R):                                                            # only what is seen from above is drawn
        p = p.intersection(O)
        for j, (r, k) in enumerate(R):
            if j != i and p.intersects(r): v = over(h, k); p = p.difference(r.intersection(v)) if not v.is_empty else p; p = p.difference(r) if j < i and abs(k(1., 2.) - h(1., 2.)) + abs(k(9., 5.) - h(9., 5.)) + abs(k(3., 11.) - h(3., 11.)) < 1e-6 else p
        for g in getattr(p, 'geoms', [p]):
            if g.geom_type != 'Polygon' or g.area < .05: continue
            g = shapely.set_precision(g, .001); g = g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda v: v.area)
            c = [tuple(q) for q in g.exterior.coords[:-1]]; ho_ = [[tuple(q) for q in i_.coords[:-1]] for i_ in g.interiors]; e = .5; s0, o0 = g.representative_point().coords[0]; hs, ho = (h(s0 + e, o0) - h(s0 - e, o0)), (h(s0, o0 + e) - h(s0, o0 - e)); l = math.hypot(hs, ho) or 1; k = math.hypot(1, l); t = (-ho / l, hs / l)
            n = (-(hs * f.t[0] + ho * f.n[0]) / k, 1 / k, -(hs * f.t[1] + ho * f.n[1]) / k); tri, vs = triangulate(c, ho_)
            b.fan([f.V(s, o, h(s, o)) for s, o in vs], tri, n, mat, None, [(s * t[0] + o * t[1] + 90., (s * hs + o * ho) / l * k + 90.) for s, o in vs])
    n = len(outline)
    for i in range(n):
        a, c = outline[i], outline[(i + 1) % n]; pr = profile(top, a, c, O)
        L = math.hypot(c[0] - a[0], c[1] - a[1]); q = (-(c[1] - a[1]) / L, (c[0] - a[0]) / L); q = q if O.contains(Point((a[0] + c[0]) / 2 + q[0] * .1, (a[1] + c[1]) / 2 + q[1] * .1)) else (-q[0], -q[1])
        for (u, y), (v, z) in zip(pr[:-1], pr[1:]):
            A, C = [(a[0] + (c[0] - a[0]) * t / L, a[1] + (c[1] - a[1]) * t / L) for t in (u, v)]; nn = (-(q[0] * f.t[0] + q[1] * f.n[0]), 0, -(q[0] * f.t[1] + q[1] * f.n[1]))
            b.quad([f.V(*A, y - fasc), f.V(*C, z - fasc), f.V(*C, z + .02), f.V(*A, y + .02)], nn, trim)
            if soffit and not b.lod: w = inset + .02; p = [f.V(*A, y - fasc), f.V(*C, z - fasc), f.V(C[0] + q[0] * w, C[1] + q[1] * w, z - fasc), f.V(A[0] + q[0] * w, A[1] + q[1] * w, y - fasc)]; m = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); m = m / (np.linalg.norm(m) or 1); b.quad(p, tuple(m if m[1] < 0 else -m), trim, ao=.7)
    return top
def profile(top, a, c, O):
    """Height of the roof along a -> c, as few points as will do: [(run, y)...]."""
    from shapely.geometry import LineString, Point
    L = math.hypot(c[0] - a[0], c[1] - a[1]); q = (-(c[1] - a[1]) / L, (c[0] - a[0]) / L); q = q if O.contains(Point((a[0] + c[0]) / 2 + q[0] * .1, (a[1] + c[1]) / 2 + q[1] * .1)) else (-q[0], -q[1]); m = max(4, int(L / .05)); k = np.arange(m + 1) / m; t = k.clip(.02 / L, 1 - .02 / L); y = top(a[0] + (c[0] - a[0]) * t + q[0] * .015, a[1] + (c[1] - a[1]) * t + q[1] * .015, True); out = [(L * u, v) for u, v in zip(k, y) if v > -90]
    return list(LineString(out).simplify(.06).coords)
def pane(w, u, y, wd, h, trim, sash, pat, t=.13):
    """A window set flush in a boarded or brick wall: glass, a raised surround."""
    w.face(u - wd / 2, u + wd / 2, y, y + h, .015, sash, pat, 1, 1)
    if not w.s.lod: a = [(u - wd / 2, y), (u + wd / 2, y), (u + wd / 2, y + h), (u - wd / 2, y + h)]; c = [(u - wd / 2 - t, y - t), (u + wd / 2 + t, y - t), (u + wd / 2 + t, y + h + t), (u - wd / 2 - t, y + h + t)]; w.band(a, c, .05, trim, closed=True); w.edge(c, 0, .05, trim); w.edge(a, .015, .05, trim, True, .75)

mat('cgboard', (.47, .468, .45), .7, 'plaster', 3., course=.125, block=4.2, joint=.014, js=.45, grime=.22); mat('cgtrim', (.58, .58, .565), .6, 'none', 9.); mat('cgbrick', (.29, .130, .085), .95, 'stone', 1.6, course=.2, block=.4, joint=.01, js=.4, grime=.3, alt=(.24, .102, .066), var=.35); mat('cglouvre', (.12, .055, .04), .6, 'metal', 2., course=.06, block=9., joint=.02, js=.8); mat('cgroof', (.185, .160, .135), .93, 'slate', 3., course=.15, block=.3, joint=.012, js=.45, alt=(.145, .125, .107), var=.5, grime=.2)
CGG = dict(glass=(.13, .15, .165), mirror=.22, frame=(.62, .62, .61), lit=.4, cool=.15, blinds=.6, room=1)

def chapel(b, a, c, flip, y0, p, seen, lows):
    """Chapel Glen: a U of white boarded wings over a brick base; every wing end, corner and entrance has its own steep gable, all ridges at one height."""
    f = Fr(b, a, c, flip); far = b.lod; b.m = 'cgboard'; b.small = .3; b.floodf = None
    R, km, kg, sL, sR, hw, oR1, oR2, oF1, oF2, oC1, oC2, sG1, sM, sG2, oS1, oS2, oX1, oX2, oE1, oE2, cL, cR = p; d = 1 if oF1 < oF2 and oC1 < oC2 else -1; E = R - km * hw; yb = E - 7.3; LG = 4.9; sF, sC = sM + d * LG, sM - d * LG; I = .3; far0 = 60.
    # outline of the roof
    dl = oS1 - 2.75; dr = oS2 - 2.75
    out = [(cL - oF1, oF1), (sF, oF1), (sF, oF2), (cR + oF2, oF2), (cR + dr, dr), (sR + hw, dr), (sR + hw, oE2), (sR - hw, oE2), (sR - hw, oC2), (sC, oC2), (sC, oC1), (sL + hw, oC1), (sL + hw, oE1), (sL - hw, oE1), (sL - hw, dl), (cL - dl, dl)]
    P = []; add = lambda poly, h: P.append((poly, h)); q = lambda s0, o0, s1, o1: [(s0, o0), (s1, o0), (s1, o1), (s0, o1)]; g = (R - E) / kg
    lo, hi = min(oF1, oF2) - 1, max(oC1, oC2) + 1
    jl = (sL, oR1); jr = (sR, oR2); al, bl = (cL - oF1, oF1), (cL - dl, dl); ar, br = (cR + oF2, oF2), (cR + dr, dr)
    add([al, (sM, oF1), (sM, oR1), jl], lambda s, o: R - km * (oR1 - o)); add(q(sL, oR1, sM, oC1), lambda s, o: R - km * (o - oR1)); add([(sM, oF2), ar, jr, (sM, oR2)], lambda s, o: R - km * (oR2 - o)); add(q(sM, oR2, sR, oC2), lambda s, o: R - km * (o - oR2))
    add([(sM, oF1), (max(sF, sM), oF1), (max(sF, sM), oR1), (sM, oR1)] if d > 0 else [(sF, oF2), (sM, oF2), (sM, oR2), (sF, oR2)], lambda s, o: R - 40.) if False else None
    def tri3(A, B_, J, ya, yj):                                                              # the corner facet, falling from the ridge to its own eave
        nx, no = (B_[1] - A[1]), -(B_[0] - A[0]); l = math.hypot(nx, no); dj = ((J[0] - A[0]) * nx + (J[1] - A[1]) * no) / l; return lambda s, o: ya + (yj - ya) * (((s - A[0]) * nx + (o - A[1]) * no) / l) / dj
    eL = R - km * (oR1 - oF1); eR = R - km * (oR2 - oF2)
    add([al, bl, jl], tri3(al, bl, jl, eL, R)); add([ar, br, jr], tri3(ar, br, jr, eR, R))
    add([(sL - hw - 1, dl), bl, jl, (sL, oX1), (sL - hw, oX1)], lambda s, o: R - km * (sL - s)); add(q(sL, oR1, sL + hw, oX1), lambda s, o: R - km * (s - sL)); add([br, (sR + hw + 1, dr), (sR + hw, oX2), (sR, oX2), jr], lambda s, o: R - km * (s - sR)); add(q(sR - hw, oR2, sR, oX2), lambda s, o: R - km * (sR - s))
    # the steep gables: front corners, the entrance right through, the sides, the wing ends
    G = g + .1
    for s0, o0, o1 in ((sG1, oF1, oR1), (sG2, oF2, oR2)): add(q(s0 - G, o0, s0, o1), lambda s, o, s0=s0: R - kg * (s0 - s)); add(q(s0, o0, s0 + G, o1), lambda s, o, s0=s0: R - kg * (s - s0))
    zl, zr = (LG, G) if d < 0 else (G, LG); add(q(sM - zl, lo, sM, (oR1 + oR2) / 2), lambda s, o: R - kg * (sM - s)); add(q(sM, lo, sM + zr, (oR1 + oR2) / 2), lambda s, o: R - kg * (s - sM)); zl, zr = zr, zl
    add(q(sM - zl, (oR1 + oR2) / 2, sM, hi), lambda s, o: R - kg * (sM - s)); add(q(sM, (oR1 + oR2) / 2, sM + zr, hi), lambda s, o: R - kg * (s - sM))
    for o0, s0, s1 in ((oS1, sL - hw, sL), (oS2, sR, sR + hw)): add(q(s0, o0 - 2.8, s1, o0), lambda s, o, o0=o0: R - kg * (o0 - o)); add(q(s0, o0, s1, o0 + G), lambda s, o, o0=o0: R - kg * (o - o0))
    for s0, oX, oE in ((sL, oX1, oE1), (sR, oX2, oE2)):
        add(q(s0 - hw, oX - G, s0 + hw, oX), lambda s, o, oX=oX: R - kg * (oX - o)); add(q(s0 - hw, oX, s0 + hw, oE), lambda s, o, oX=oX: R - kg * (o - oX)); w = 2.6
        add(q(s0 - w, oX, s0, oE), lambda s, o, s0=s0: R - 1.9 - 1.5 * (s0 - s)); add(q(s0, oX, s0 + w, oE), lambda s, o, s0=s0: R - 1.9 - 1.5 * (s - s0))
    top = sloped(f, P, out, I, 'cgroof', 'cgtrim')
    # walls: outline moved in under the eaves
    from shapely.geometry import box
    ccwo = sum(out[i][0] * out[(i + 1) % 16][1] - out[(i + 1) % 16][0] * out[i][1] for i in range(16)) > 0; W = grow(out, -I); W = W if ccwo else W[::-1]; k0 = min(range(16), key=lambda k: math.hypot(W[k][0] - out[0][0], W[k][1] - out[0][1])); W = W[k0:] + W[:k0]; O = Polygon(W)
    B1 = Pat(1.1, 1.45, .035, 1.065, .035, 1.415, .06, 0, 1, 2, .05, **CGG); BN = Pat(.42, 1.45, .03, .39, .03, 1.42, .06, 0, 1, 2, .045, **CGG); B3 = Pat(2.35, 1.35, .03, 2.32, .03, 1.32, .06, 0, 3, 2, .06, **CGG); B2 = Pat(1.15, 1.35, .03, 1.12, .03, 1.32, .06, 0, 2, 2, .05, **CGG); K = dict(S=(1.1, 1.45, B1), N=(.42, 1.45, BN), M=(.75, 1.4, Pat(.75, 1.4, .03, .72, .03, 1.37, .06, 0, 1, 2, .045, **CGG)), T=(2.35, 1.35, B3), P=(1.15, 1.35, B2))
    row = lambda r: E - .45 - 2.7 * r - 1.45
    show = seen['show']
    def wall(i, wins, hole=None, always=False):
        """Edge i of the outline; wins: (place along the axis, kind, rows[, shift]); place: s, or o on the side walls, or a share 0..1 on the corners."""
        A, C = W[i], W[(i + 1) % 16]; mid = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2); t = ((C[0] - A[0]), (C[1] - A[1])); L = math.hypot(*t); m = (-t[1] / L, t[0] / L); m = m if not O.contains(shapely.Point(mid[0] + m[0] * .1, mid[1] + m[1] * .1)) else (-m[0], -m[1]); w = f.wall(*A, *C, *m); rev = abs(w.p(0, 0)[0] - f.P(*A)[0]) + abs(w.p(0, 0)[2] - f.P(*A)[1]) > .05; pr = profile(top, A, C, O); pr = [(w.L - u, y) for u, y in pr][::-1] if rev else pr
        full = Polygon([(0, LOW), (w.L, LOW), *pr[::-1]]).buffer(0); hr = box(*hole) if hole else None
        if hole: u0, u1 = sorted((U(w, i, A, C, hole[0]), U(w, i, A, C, hole[1]))); hr = box(u0, hole[2], u1, hole[3]); full = full.difference(hr)
        for part, m_ in ((full.intersection(box(-1, LOW - 1, 99, yb)), 'cgbrick'), (full.intersection(box(-1, yb, 99, 99)), 'cgboard')):
            for g_ in getattr(part, 'geoms', [part]):
                if g_.geom_type == 'Polygon' and g_.area > .01: w.poly(ccw(g_.exterior.coords), 0, m_)
        for at, kind, rows, *sh in wins if i in show else []:
            wd, h, pt = K[kind]; u = U(w, i, A, C, at)
            if kind in 'TP' or i in (3, 15): e_ = E - .3 if kind != 'P' else E - .35; w.face(u - wd / 2 - .3, u + wd / 2 + .3, (hole[3] if hole else yb) + .05, e_, .008, 'cgtrim')     # smooth white panels between the storeys
            for r in rows: pane(w, u, row(r) + (sh[0] if sh else 0) + (1.45 - h), wd, h, 'cgtrim', 'dark', pt)
        return w, (lambda at: U(w, i, A, C, at))
    def U(w, i, A, C, at):
        if i in (3, 15): p_ = (A[0] + (C[0] - A[0]) * at, A[1] + (C[1] - A[1]) * at)
        elif abs(C[0] - A[0]) > abs(C[1] - A[1]): p_ = (at, A[1])
        else: p_ = (A[0], at)
        x, z = f.P(*p_); q0 = w.p(0, 0); return (x - q0[0]) * w.t[0] + (z - q0[2]) * w.t[1]
    LOW = lows - 0.; r3 = (0, 1, 2); r4 = (0, 1, 2, 3.05); hi4 = lambda k: r4 if k in seen else r3
    near = [(sM - d * 16., 'S', r3), (sM - d * 12.5, 'S', r3), (sM - d * 8.95, 'S', r3), (sM - d * 5.5, 'S', r3), (sM - d * 2.8, 'N', r3), (sM + d * .1, 'T', r3)]; off = [(sM + d * 8., 'S', r3), (sM + d * 11.7, 'S', r3), (sM + d * 15.4, 'S', r3)]; e1, e2 = (sG1 + .4, 'S', r3), (sG2 - .3, 'S', r3)
    SW = {}
    F1, uf1 = wall(0, [e1, *(near if d > 0 else off)]); F2, uf2 = wall(2, [e2, *(off if d > 0 else near)]); wall(1, [])
    wall(3, [(.17, 'S', hi4('cr')), (.55, 'S', hi4('cr')), (.72, 'S', hi4('cr'))]); wall(15, [(.28, 'S', hi4('cl')), (.45, 'S', hi4('cl')), (.83, 'S', hi4('cl'))]); wall(4, []); wall(14, [])
    for i, oS, oX, k in ((13, oS1, oX1, 'sl'), (5, oS2, oX2, 'sr')): SW[i] = wall(i, [(oS + .2, 'S', hi4(k)), (oS + 6.3, 'S', seen.get('mid', hi4(k))), (oS + 10., 'S', seen.get('mid', hi4(k))), (oX + .3, 'S', r3), *([(oX - .5, 'S', (3.05,)), (oX + 1.8, 'S', (3.05,))] if k in seen else [])])
    for i, s0, k in ((12, sL, 'el'), (6, sR, 'er')):
        w, u = wall(i, [(s0, 'P', r3), (s0 - 5.2, 'M', (1, 2)), (s0 + 5.2, 'M', (1, 2)), *([(s0 - 5.2, 'M', (3.05,))] if k in seen else [])])
        if k in seen: entrance(w, u(s0), LOW + 1.9, 1.7, far)
    for i, o0, oX, k in ((11, oC1, oX1, 'dl'), (7, oC2, oX2, 'dr')):
        w, u = wall(i, [(o0 + 1.1, 'S', r3), (o0 + 4.3, 'S', r3), (oX + .2, 'S', r3), (oX + 2.4, 'S', (0, 1), -.95)])
        if k in seen: v = u(oX + 2.6); w.face(v - .5, v + .5, yb - 1.4, yb + .75, .02, 'cgtrim'); w.face(v - .32, v + .32, yb - .3, yb + .55, .03, 'dark')
    cr = [(sR - hw - k, 'S', r3) for k in (2.1, 5.4, 8.7, 12.)]; cl = [(sL + hw + k, 'S', r3) for k in (2.1, 5.4, 8.7, 12.)]
    if d > 0: cl = [(sM - k, 'S', r3) for k in (5.3 + .5, 8.6, 12.1)]
    else: cr = [(sM + k, 'S', r3) for k in (5.3 + .5, 8.6, 12.1, 15.5)]
    # the entrance on the court: a porch cut into the gable, white posts on brick feet
    i = 8 if d > 0 else 10; g0 = seen.get('court', y0) - y0; yt = row(1) - .45; h0, h1 = sM - 2.6, sM + 2.6; lst = [(sM, 'T', (0, 1)), *(cr if d > 0 else cl)]; w, u = wall(i, lst, (h0, h1, g0 - .6, yt) if 'court' in seen else None); wall(18 - i, cl if d > 0 else cr); wall(9, [])
    if 'court' in seen: porch(w, u, sM, d, g0, yt, *sorted((u(h0), u(h1))), seen, far)
    # over the long foot of the entrance gable the wall behind shows up to its own eave
    for o_, y_, s1, n_, in ((oF2 if d > 0 else oF1, E, sF, -1), (oC1 if d > 0 else oC2, E, sC, 1)):
        q_ = 1 if s1 > sM else -1; k = f.wall(sM + q_ * (g - .15), o_ - n_ * I, s1, o_ - n_ * I, 0, n_); A, C = sorted(((U(k, 1, (sM + q_ * (g - .15), o_ - n_ * I), (s1, o_ - n_ * I), v), v) for v in (sM + q_ * (g - .15), s1)), key=lambda t: t[0]); z = lambda v: min(E + .1, R - kg * abs(v - sM)) - .12
        k.poly([(A[0], z(A[1])), (C[0], z(C[1])), (C[0], E + .1), (A[0], E + .1)], 0, 'cgboard'); w_ = f.wall(sM + q_ * g, o_, s1, o_, 0, n_); w_.box(0, w_.L, E - .22, E + .03, -.32, 0, 'cgtrim', always=True)
    # small things seen from the air
    if not far:
        ww, u = (F1, uf1) if d > 0 else (F2, uf2)
        for v, w_ in ((sM - d * 19.7, ww), (sM - d * 7.2, ww)): k = u(v); w_.box(k - .05, k + .05, LOW, E - .2, 0, .1, 'cgtrim', always=True)
        if 'doors' in seen: v = u(sM - 15.2); entrance(ww, v, seen['doors'] - y0, 1.9, far); v = u(sM - 12.6); y = seen['doors'] - y0; ww.box(v - 1., v + 1., y, y + 2.15, 0, .05, 'cgtrim', always=True); ww.box(v - .02, v + .02, y, y + 2.1, .05, .06, 'dark', always=True)
        if 'service' in seen:                                                               # the lane side of 804: a double door and a louvre in the brick
            w_, u = SW[13]; y = seen['service'] - y0; v = u(18.4); w_.face(v - .95, v + .95, y, y + 2.15, .03, 'cgtrim'); w_.box(v - .012, v + .012, y, y + 2.1, .03, .035, 'dark', always=True); v = u(15.6); w_.face(v - .45, v + .45, y + .35, y + 2.0, .03, 'cglouvre'); [w_.box(k - .05, k + .05, y, E - .2, 0, .1, 'cgtrim', always=True) for k in (u(20.0), u(11.5))]
        for s, o, h, r in seen.get('vents', ()): b.lathe(*f.P(s, o), [(r * 1.7, top(s, o) - .3), (r, top(s, o) + .3), (r, top(s, o) + h), (r * 1.5, top(s, o) + h), (0, top(s, o) + h + .15)], 'cgtrim', 8)
def porch(w, u, sM, d, g0, yt, a_, c_, seen, far):
    """The way in from the court: a deep opening under the gable, white posts on brick feet, a flat white porch before it."""
    D = -2.2
    w.face(a_, c_, g0 - .6, yt, D, 'cgbrick'); w.quad([(a_, g0 - .6, D), (a_, g0 - .6, 0), (a_, yt, 0), (a_, yt, D)], w.N(1, 0, 0), 'cgbrick'); w.quad([(c_, g0 - .6, D), (c_, g0 - .6, 0), (c_, yt, 0), (c_, yt, D)], w.N(-1, 0, 0), 'cgbrick'); w.quad([(a_, yt, D), (c_, yt, D), (c_, yt, 0), (a_, yt, 0)], (0, -1, 0), 'cgtrim', ao=.7); w.quad([(a_, g0 + .05, D), (c_, g0 + .05, D), (c_, g0 + .05, .1), (a_, g0 + .05, .1)], (0, 1, 0), 'slab')
    m = (a_ + c_) / 2; w.face(m - 1., m + 1., g0 + .05, g0 + 2.4, D + .03, 'dark', Pat(1., 2.35, .05, .95, .05, 2.3, .06, 0, 1, 1, .08, **CGG), 2, 1); w.box(a_ - .1, c_ + .1, yt - .02, yt + .34, 0, .1, 'cgtrim', always=not far)
    for v in ((a_ + .28, a_ + 1.75, c_ - .28) if not far else (a_ + .28, c_ - .28)): w.box(v - .14, v + .14, g0 + .8, yt, -.34, -.06, 'cgtrim', always=True); w.box(v - .26, v + .26, g0 - .3, g0 + .8, -.46, .06, 'cgbrick')
    if 'porch' in seen:
        v0, v1 = sorted((u(sM + 2.9), u(sM - 5.1))); w.box(v0, v1, yt - .05, yt + .30, .1, 1.7, 'cgtrim', always=True)
        if not far: [w.box(v - .08, v + .08, g0 - .4, yt - .05, 1.45, 1.6, 'cgtrim') for v in (v0 + .2, v0 + 2.8, v1 - 2.8, v1 - .2)]
def entrance(w, u, y, wd, far):
    """A glazed door under a little white barrel roof."""
    w.face(u - wd / 2, u + wd / 2, y, y + 2.15, .02, 'dark', Pat(wd / 2, 2.15, .06, wd / 2 - .06, .05, 2.1, .06, 0, 1, 2, .07, **CGG), 2, 1)
    if far: return
    a = [(u + (wd / 2 + .35) * math.cos(t), y + 2.35 + .55 * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]]; w.poly(a, 1.2, 'cgtrim'); w.edge(a, 0, 1.2, 'cgtrim'); w.quad([(a[-1][0], y + 2.35, 0), (a[0][0], y + 2.35, 0), (a[0][0], y + 2.35, 1.2), (a[-1][0], y + 2.35, 1.2)], (0, -1, 0), 'cgtrim', ao=.7)

C2 = (16.58, .573, 1.60, -.99, 47.69, 7.49, 7.43, 9.36, 0., 1.8, 14.8, 16.8, 1.42, 23.94, 44.9, 10.89, 12.39, 24.6, 25.93, 28.4, 29.6, 0., 44.6)
C3 = (16.55, .574, 1.57, .86, 49.9, 7.55, 5.55, 7.63, -1.6, .5, 12.8, 14.7, 4.1, 26.44, 47.1, 8.3, 10.6, 22.13, 24.6, 25.9, 28.3, .0, 48.8)
C4 = (16.09, .571, 1.58, -1.63, 47.36, 7.35, 6.92, 6.15, -.4, -1.15, 14.3, 13.5, 2.3, 22.68, 45.6, 8.7, 10.54, 22.72, 23.8, 26.5, 27.9, -1.1, 47.1)
def chapel802(b): chapel(b, (3029.15, -288.14), (3057.1, -248.46), -1, 202., C2, dict(show=(0, 2, 3, 15, 7, 11), cl=1, cr=1, doors=203.5, vents=[(12.2, 5.2, 2., .2), (20., 5.4, 1.1, .14), (20.8, 4.6, .8, .12), (28.6, 7.2, .5, .4)]), .4)
def chapel803(b): chapel(b, (3030.92, -346.26), (3069.7, -373.17), 1, 206., C3, dict(show=(15, 13, 12, 6, 11, 7, 8, 10), cl=1, sl=1, el=1, dr=1, porch=1, court=209.9), -1.4)
def chapel804(b): chapel(b, (3126.13, -356.92), (3154.9, -320.21), 1, 208., C4, dict(show=(13, 12, 6, 11, 7, 8, 10), mid=(0, 1), service=211.2, court=211.35, vents=[(-5.3, 23.6, 1.1, .2), (-5.3, 21.6, 1., .2)]), 0.)

# --- Sage Point: five blocks from one kit of parts. Every roof is hipped at one pitch (4 1/2 in 12, fitted to the lidar): a heap of hips over the
# rectangles of the plan; the walls stand a metre behind the eaves
mat('sgstuc', (.46, .325, .18), .9, 'plaster', 3., grime=.25); mat('sgbrick', (.385, .225, .125), .9, 'brick', 1.6, course=.075, block=.3, joint=.008, js=.25, grime=.25, alt=(.345, .195, .105), var=.3); mat('sgdark', (.30, .175, .105), .9, 'brick', 1.6, course=.075, block=.3, joint=.008, js=.25, grime=.25, alt=(.265, .15, .088), var=.3)
mat('sgrough', (.30, .155, .10), .95, 'stone', 1.6, course=.2, block=.4, joint=.012, js=.5, grime=.3, alt=(.25, .12, .075), var=.4); mat('sgstone', (.40, .20, .115), .95, 'stone', 1.4, course=.24, block=.5, joint=.02, js=.6, grime=.3, alt=(.33, .155, .085), var=.4); mat('sgeave', (.60, .545, .43), .7, 'none', 9.)
SGW = {'SE': (1, 0), 'NW': (-1, 0), 'NE': (0, 1), 'SW': (0, -1)}; ROUGH, BRICK, STUC, DARK = 'sgrough', 'sgbrick', 'sgstuc', 'sgdark'
def sage(b, d):
    """d: a, c two points of the frame's s axis; y0; hips [(eave, [rects])]; free: rects that only shape the roof; thin: eaves without a step in the wall; up: the hips that stand above their neighbours;
    T sill of the top storey; bands [(up to, material)]; faces [(side, line, from, to, bands or None, [parts])]. Heights above y = 0 of the city."""
    from shapely.geometry import LineString, Point, box
    from shapely.ops import unary_union
    f = Fr(b, d['a'], d['c'], -1); far = b.lod; b.m = STUC; b.small = .3; b.floodf = None; y0 = d['y0']; K = .371; T = d['T'] - y0; FA = .24; low = d['low'] - y0; row = lambda r: T - 2.75 * r
    P = {}
    for E, rects in d['hips']:
        for a0, c0, a1, c1 in rects:
            m = min(a1 - a0, c1 - c0) / 2 - 1e-5; e = E - y0
            for key, poly in (((e, 1, 0, a0), [(a0, c0), (a0, c1), (a0 + m, c1 - m), (a0 + m, c0 + m)]), ((e, -1, 0, a1), [(a1, c0), (a1, c1), (a1 - m, c1 - m), (a1 - m, c0 + m)]), ((e, 0, 1, c0), [(a0, c0), (a1, c0), (a1 - m, c0 + m), (a0 + m, c0 + m)]), ((e, 0, -1, c1), [(a0, c1), (a1, c1), (a1 - m, c1 - m), (a0 + m, c1 - m)])): P.setdefault(key, []).append(Polygon(poly))
    pl = [(unary_union(v).buffer(.0005, join_style=2).simplify(.002), (lambda s, o, e=e, i=i, j=j, c=c: e + K * (i * s + j * o - (i + j) * c))) for (e, i, j, c), v in P.items()]
    full = unary_union([box(*r) for _, R in d['hips'] for r in R if r not in d.get('free', ())]).simplify(.01); base_ = unary_union([box(*r) for _, R in d['hips'] for r in R if r not in d.get('free', ()) and r not in d.get('thin', ())]).simplify(.01); ring = lambda g: [tuple(p) for p in g.exterior.coords[:-1]]
    top = sloped(f, pl, ring(full), 1., 'cgroof', 'sgeave', FA); IN = base_.buffer(-1., join_style=2, mitre_limit=5).simplify(.06); IN = shapely.set_precision(IN, .1).simplify(.01); W = ring(IN)
    hip = lambda R, s, o: max([e + K * min(s - r[0], r[2] - s, o - r[1], r[3] - o) for e, r in R if r[0] < s < r[2] and r[1] < o < r[3]] or [-99.])
    # hips that stand above the roof beside them: their own eave and the wall under it
    for E, r in d.get('up', ()):
        e = E - y0; R = [(g - y0, q) for g, rr in d['hips'] for q in rr if q != r]; I = (r[0] + 1., r[1] + 1., r[2] - 1., r[3] - 1.); deep = full.buffer(-.05)
        for side, (ds, do) in SGW.items():
            line = r[2] if ds > 0 else r[0] if ds < 0 else r[3] if do > 0 else r[1]; a0, a1 = (r[1], r[3]) if ds else (r[0], r[2]); pt = lambda v, k=0.: (line - ds * k, v) if ds else (v, line - do * k); vs = np.arange(a0 + .01, a1, .1); ok = [deep.contains(Point(pt(v, -.1))) and hip(R, *pt(v, -.03)) < e - .05 for v in vs]
            if not any(ok): continue
            lo, hi = float(vs[ok.index(True)]), float(vs[len(ok) - 1 - ok[::-1].index(True)]); w = f.wall(*pt(lo), *pt(hi), ds, do); w.box(0, w.L, e - FA, e + .02, -1.02 if not far else -.05, 0, 'sgeave', always=True); l2, h2 = max(lo, a0 + 1.), min(hi, a1 - 1.)
            base = min(hip(R, *pt(v, 1.)) for v in (l2 + .05, (l2 + h2) / 2, h2 - .05)); base = base if base > 0 else e - 3.
            if e - FA - base > .15 and h2 - l2 > .3: w = f.wall(*pt(l2, 1.), *pt(h2, 1.), ds, do); w.face(0, w.L, base - .4, e - FA, 0, d.get('upmat', BRICK))
    GL = lambda wd, h, px=2, py=3: Pat(wd, h, .03, wd - .03, .03, h - .03, .06, 0, px, py, .022, **{**CGG, 'glass': (.23, .26, .28), 'frame': (.45, .45, .44), 'blinds': .75}); used = set()
    def glass(w, u, y, wd, h, o=.02, px=2): w.face(u - wd / 2, u + wd / 2, y, y + h, o, 'dark', GL(wd, h, px), 1, 1)
    def part(w, U, q, ye, at):
        """One part on a wall; ye: the underside of the eave above it."""
        kind, u = q[0], U(q[1])
        if kind == 'w':
            for r in q[2]: wd, h, dy = (q[3] if len(q) > 3 else (1.0, 1.65, 0.)); pane(w, u, row(r) + dy, wd, h, 'cgtrim', 'dark', GL(wd, h), .075)
        elif kind == 'p':                                                                   # a pair with stucco between and below, as on 220
            g = q[3]
            if len(q) > 4: w.box(u - g / 2 + .6, u + g / 2 - .6, row(max(q[2])) - .15, d['bands'][-2][0] - y0 + .1, 0, .03, STUC, always=True)
            for v in (u - g / 2, u + g / 2): [pane(w, v, row(r), 1., 1.65, 'cgtrim', 'dark', GL(1., 1.65), .075) for r in q[2]]
        elif kind == 's':                                                                   # a white panelled strip: n windows side by side, several storeys
            n, rows_, wd, yb = q[2:6]; dp = q[6] if len(q) > 6 else .10; w.box(u - wd / 2, u + wd / 2, yb - y0, ye + .02, 0, dp, 'cgtrim', always=True); k = (wd - .3) / n; h = q[7] if len(q) > 7 else 1.65
            if far and len(rows_) > 1: m0 = (k - .22) / 2; w.face(u - n * k / 2, u + n * k / 2, row(rows_[-1]) - .5, row(rows_[0]) + 2.25, dp + .015, 'cgtrim', Pat(k, 2.75, .11, k - .11, .5, .5 + h, .06, 0, 2, 3, .022, **{**CGG, 'glass': (.23, .26, .28), 'frame': (.45, .45, .44), 'blinds': .75}), n, len(rows_)); return
            for r in rows_: [glass(w, u + (i - (n - 1) / 2) * k, row(r), k - .22, h, dp + .015) for i in range(n)]
        elif kind == 'b':                                                                   # a white bay with canted sides, hanging clear of the ground
            rows_, yb, H, F, nf = q[2:7]; D = .75; c = [(u + H, 0.), (u + F, D), (u - F, D), (u - H, 0.)]; yb -= y0; g = lambda p: (w.p(p[0], 0, p[1])[0], w.p(p[0], 0, p[1])[2])
            for i, (p, r_) in enumerate(zip(c[:-1], c[1:])):
                v = b.wall(g(p), g(r_)); v.face(0, v.L, yb, ye + .02, 0, 'cgtrim'); n = nf if i == 1 else 1; k = v.L / n
                for r in rows_: [glass(v, (j + .5) * k, row(r), k - .26, 1.7, .015, 2 if i == 1 else 1) for j in range(n)]
            if not far: b.fan([w.p(x, yb, z) for x, z in c], [(0, 1, 2), (0, 2, 3)], (0, -1, 0), 'cgtrim', ao=.7)
        elif kind == 'v':                                                                   # the bay in the middle of 260's court: two broad faces meeting in a point
            rows_, yb = q[2:4]; yb -= y0; c = [(u + 1.6, 0.), (u + 1.6, .45), (u, .95), (u - 1.6, .45), (u - 1.6, 0.)]; g = lambda p: (w.p(p[0], 0, p[1])[0], w.p(p[0], 0, p[1])[2])
            for i, (p, r_) in enumerate(zip(c[:-1], c[1:])):
                v = b.wall(g(p), g(r_)); v.face(0, v.L, yb, ye + .02, 0, 'cgtrim')
                if i in (1, 2): [glass(v, v.L / 2, row(r) - .1, 1.3, 2.05) for r in rows_]
        elif kind == 'a':                                                                   # two ground storey windows under one flat arch
            y = row(q[2]); a = [(u + 1.05, y - .1), (u + 1.05, y + 1.5), (u + .6, y + 1.72), (u, y + 1.8), (u - .6, y + 1.72), (u - 1.05, y + 1.5), (u - 1.05, y - .1)]; w.poly(a, .05, 'cgtrim'); w.edge(a, 0, .05, 'cgtrim') if not far else None
            for v in (-.5, .5): glass(w, u + v, y, .8, 1.5, .065)
        elif kind == 'g': y, n, wd, h = q[2:6]; y -= y0; w.box(u - wd / 2, u + wd / 2, y - .3, y + h + .25, 0, .06, 'cgtrim', always=True); k = wd / n; [glass(w, u + (i - (n - 1) / 2) * k, y, k - .2, h, .075) for i in range(n)]                             # a white glazed ground storey
        elif kind == 'r': y, wd, h = q[2:5]; w.face(u - wd / 2, u + wd / 2, y - y0, y - y0 + h, .03, 'cgdoor')                                                  # a white roll-up door
        elif kind == 'h' and not far: y = q[2] - y0; w.box(u - .17, u + .17, y - .16, y + .14, 0, .3, 'sgeave')                                                # a vent hood or lamp
        elif kind == 'd' and not far: w.box(u - .05, u + .05, low, ye - .9, 0, .1, 'cgtrim', bottom=False, always=True); b.bar(w.p(u, ye - .92, .06), w.p(u, ye + .02, .92), .05, 'cgtrim')          # a down pipe, bent in from the eave
        elif kind == 'canopy':                                                              # 260: a flat white roof over the glazed door, low stone walls left and right
            y = q[2] - y0; t = q[3] - y0; w.box(u - 2.1, u + 2.1, t - .32, t, 0, 2.3, 'cgtrim', always=True); glass(w, u - .55, y + .05, 1., 2.3, .05); glass(w, u + .55, y + .05, 1., 2.3, .05); w.box(u - 1.75, u + 1.75, y - .3, t - .3, 0, .035, 'cgtrim', always=True); w.box(u - 2.1, u + 2.1, low, y + .03, .04, 2.6, 'slab', always=True)
            for v in (-1, 1): a0, a1 = sorted((u + v * 1.75, u + v * 4.6)); w.box(a0, a1, low, y + 1.25, 1.9, 2.35, 'sgstone', 'slab', always=True); a0, a1 = sorted((u + v * 1.65, u + v * 2.15)); w.box(a0, a1, low, t - .32, 1.75, 2.25, 'sgstone')
        elif kind == 'porch':                                                               # 295: a shingled porch on white posts, the house number over the door
            y = q[2] - y0; e, t = y + 2.62, y + 3.3; X, Y, D = 3.0, 1.9, 1.95; w.quad([(u - X, e, D), (u + X, e, D), (u + Y, t, .3), (u - Y, t, .3)], w.N(0, D - .3, t - e), 'cgroof')
            for v in (-1, 1): s_ = [(u + v * X, e, 0), (u + v * X, e, D), (u + v * Y, t, .3), (u + v * Y, t, 0)]; w.quad(s_, w.N(v * (t - e), X - Y, 0), 'cgroof'); w.box(u + v * (X - .25) - .07, u + v * (X - .25) + .07, y - .1, e - .2, D - .3, D - .16, 'cgtrim', always=True)
            w.box(u - X - .03, u + X + .03, e - .2, e, 0, D + .03, 'cgtrim', always=True); w.box(u - 1.15, u + 1.15, y, y + 2.42, 0, .05, 'cgtrim', always=True); glass(w, u, y + .1, .72, 1.95, .065, 1)
            for v in (-.83, .83): glass(w, u + v, y + .1, .32, 1.95, .065, 1)
            if not far:
                w.text(q[3], u, y + 2.12, .22, .05, .065, 'dark'); w.box(u - 3.1, u + 3.1, low, y + .03, .05, D + .2, 'slab')
                for v in (-3.35, 3.35): w.box(u + v - .16, u + v + .16, y + 2.55, y + 3.25, .0, .2, 'dark', always=True); w.box(u + v - .11, u + v + .11, y + 2.62, y + 3.18, .2, .215, 'lampglow')
    def face(side, line, lo, hi, bands, parts, o_=0., roofw=None):
        ds, do = SGW[side]; pt = lambda v, k=0.: (line + ds * k, v) if ds else (v, line + do * k); w = f.wall(*pt(lo, o_), *pt(hi, o_), ds, do); q0 = w.p(0, 0)
        def U(v): x, z = f.P(*pt(v, o_)); return (x - q0[0]) * w.t[0] + (z - q0[2]) * w.t[1]
        return w, U, pt
    for i in range(len(W)):
        A, C = W[i], W[(i + 1) % len(W)]; L = math.hypot(C[0] - A[0], C[1] - A[1]); m = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)
        if L < .05: continue
        along = 1 if abs(C[0] - A[0]) < abs(C[1] - A[1]) else 0; line = m[1 - along]; lo, hi = sorted((A[along], C[along])); t = .1; side = next(k for k, (x, z) in SGW.items() if (x != 0) == (along == 1) and not IN.contains(Point(m[0] + x * t, m[1] + z * t)))
        w, U, pt = face(side, line, lo, hi, None, None); spec = [(j, e) for j, e in enumerate(d['faces']) if e[0] == side and abs(e[1] - line) < .4 and e[2] < m[along] < e[3]]; bands = next((e[4] for _, e in spec if e[4]), d['bands']); pr = profile(top, pt(lo), pt(hi), IN); pr = [(U(lo + u), y) for u, y in pr]; pr = sorted(pr, key=lambda t: t[0]); ln = np.array(pr)
        eave = lambda v: float(np.interp(U(v), ln[:, 0], ln[:, 1])) - K * 1. - FA                    # the soffit hangs a metre further out, on the edge of the same slope
        whole = Polygon([(0, low), (w.L, low), *pr[::-1]]).buffer(0); y = low - 1.
        for t_, m_ in bands:
            y1 = min(t_ - y0, 99.); g = whole.intersection(box(-1, y, 999, y1)); [w.poly(ccw(h.exterior.coords), 0, m_) for h in getattr(g, 'geoms', [g]) if h.geom_type == 'Polygon' and h.area > .01]; y = y1
            if not far and t_ < 900 and w.L > 2. and y1 < ln[:, 1].min() - .5: w.box(0, w.L, y1 - .05, y1 + .05, 0, .05, STUC if m_ != ROUGH else m_, sides=False, bottom=False)
        for j, e in spec:
            for k, q in enumerate(e[5]):
                if q[0] == 'box' and lo <= (q[1] + q[2]) / 2 <= hi:                                 # a piece of the wall that stands forward under the same eave
                    a0, a1 = sorted((U(q[1]), U(q[2]))); y = low; ye = eave((q[1] + q[2]) / 2)
                    for t_, m_ in q[4]: y1 = min(t_ - y0, ye); w.box(a0, a1, y, y1, 0, q[3], m_, top=0, bottom=False, always=True); y = y1
                    used.add((j, k)); w2, U2, _ = face(side, line, lo, hi, None, None, q[3])
                    for k2, q2 in enumerate(e[5]):
                        if q2[0] != 'box' and q[1] < q2[1] < q[2]: part(w2, U2, q2, ye, None); used.add((j, k2))
            for k, q in enumerate(e[5]):
                if (j, k) not in used and q[0] != 'box' and lo - .01 <= q[1] <= hi + .01: part(w, U, q, eave(q[1]), None); used.add((j, k))
    miss = [(d['faces'][j][:2], q) for j, e in enumerate(d['faces']) for k, q in enumerate(e[5]) if (j, k) not in used]
    if miss: print('   parts without a wall:', miss)
    if not far:
        for s, o, h, r in d.get('vents', ()): y = top(s, o); b.lathe(*f.P(s, o), [(r, y - .3), (r, y + h * .75), (r * 1.35, y + h * .75), (0, y + h)], 'steel', 7)
mat('cgdoor', (.60, .60, .59), .6, 'metal', 2., course=.3, block=9., joint=.02, js=.5)
R2, R3, R4 = (0, 1), (0, 1, 2), (0, 1, 2, 3); SM = (.55, 1.1, .55)
WING = lambda c: [('box', c - 4.6, c + 4.6, .6, [(215.75, BRICK), (999., STUC)]), ('w', c - 6.35, R3), ('w', c - 2.85, R3), ('b', c, R3, 209.95, 1.3, .8, 1), ('w', c + 2.85, R3), ('w', c + 6.35, R3), ('h', c - 2.85, 213.1), ('h', c + 2.85, 213.1)]
SIDE = lambda c: [('w', c - 3.3, R3), ('s', c, 2, R2, 2.3, 213.2), ('a', c, 2), ('w', c + 3.3, R3)]
S220 = dict(a=(3301.25, 7.40), c=(3332.77, 58.45), y0=208., low=206.4, T=218.45, bands=[(212.6, ROUGH), (218.0, BRICK), (999., STUC)], upmat=STUC,
    hips=[(217.95, [(0, 1.2, 27.6, 18.8)]), (218.2, [(8.6, .1, 20.2, 20)]), (220.68, [(27.3, 1.2, 50.3, 18.8), (30.9, 1.2, 50.3, 44.5), (30.9, 1.2, 47.3, 66.9), (29.8, 44.7, 47.3, 66.9), (28.5, 47.8, 48.5, 59.3), (32.8, 50, 44.1, 68.1)]), (221.33, [(39.6, 0, 51.5, 11.9)])],
    up=[(220.68, (27.3, 1.2, 50.3, 18.8)), (221.33, (39.6, 0, 51.5, 11.9))],
    faces=[('NW', 1., 2, 18, [(209.4, ROUGH), (999., BRICK)], [('box', 6.0, 14.2, .35, [(209.4, ROUGH), (999., STUC)]), ('w', 7.1, (1, 2, 3)), ('s', 10., 3, (1, 2, 3), 2.9, 210.0), ('w', 12.9, (1, 2, 3))]),
        ('NW', 31.9, 17, 46, None, [('w', 20.0, R4), ('p', 25.2, R3, 2.4, 1), ('p', 32.95, R3, 2.3, 1), ('p', 39.75, R3, 2.3, 1), ('w', 24.0, (3,), SM), ('w', 26.4, (3,), SM), ('w', 38.6, (3,), SM), ('w', 40.9, (3,), SM), ('w', 44.4, R3), ('g', 33.6, 208.6, 1, 1.2, 2.1), ('h', 35.6, 211.6), ('d', 28.6), ('d', 36.2), ('d', 43.2)]),
        ('NW', 30.8, 45, 49, [(212.6, ROUGH), (999., STUC)], [('w', 47.5, R3)]), ('NW', 29.5, 48, 59, [(212.6, ROUGH), (999., STUC)], [('w', 50.3, R3), ('s', 53.55, 2, R3, 2.3, 212.6), ('w', 56.8, R3)]), ('NW', 30.8, 58, 66, [(212.6, ROUGH), (999., BRICK)], [('w', 59.6, R3), ('w', 63.0, R3)]), ('NW', 33.8, 65, 68, [(212.6, ROUGH), (999., BRICK)], []),
        ('SE', 50.5, .5, 11, [(999., ROUGH)], [('s', 4.6, 3, R3, 4.5, 212.4), ('g', 4.6, 208.6, 3, 4.5, 2.9), ('w', 8.9, R3), ('w', 8.9, (3,), SM), ('h', 8.9, 212.2)]), ('SW', 1., 40, 51, [(999., ROUGH)], [('s', 46.9, 3, R3, 4.5, 212.4), ('g', 46.9, 208.6, 3, 4.5, 2.9), ('w', 42.6, R3)]), ('NE', 10.9, 49, 51, [(999., ROUGH)], []), ('NW', 40.6, 1, 3, [(999., ROUGH)], []),
        ('SE', 49.3, 10, 44, None, [('s', 11.75, 1, R4, 1.3, 209.7), ('p', 17.6, R3, 2.1, 1), ('p', 25.1, R3, 2.2, 1), ('w', 17.0, (3,), SM), ('w', 24.6, (3,), SM), ('d', 20.6), ('d', 28.4), ('h', 18.4, 212.2), ('h', 25.9, 212.2)]),
        ('SW', 1.1, 9, 20, [(209.4, ROUGH), (999., BRICK)], [('w', 11.4, (1, 2, 3)), ('s', 14.4, 2, (1, 2, 3), 2.3, 210.0), ('w', 17.4, (1, 2, 3))]), ('SW', 2.2, 0, 41, None, [('w', 37.4, R3), ('w', 32.6, R3), ('d', 39.6)])],
    vents=[(9.7, 7.8, .7, .25), (18., 7.9, .6, .25), (35.4, 7.3, .7, .3), (38., 13.2, 1.1, .4), (41.7, 22.4, .6, .25), (38.4, 43.9, 2.2, .3), (40.9, 57.3, .8, .25), (37.4, 57.3, .8, .25)])
S260 = dict(a=(3345.90, 55.61), c=(3377.49, 106.63), y0=208.5, low=206.8, T=216.2, bands=[(212.55, BRICK), (999., STUC)],
    hips=[(218.5, [(1.2, .7, 18.8, 24), (5, .7, 18.8, 33), (5, 24.6, 63.3, 33), (11.3, .7, 18.8, 41.4), (49.8, .7, 57.1, 41.4), (49.8, .7, 63.3, 33), (49.8, .7, 67.3, 24), (0, 9.3, 19.9, 20.9), (48.5, 9.4, 68.5, 20.9), (7.5, 0, 12.6, 20), (56.1, 0, 61, 20)]), (218.68, [(11.3, 24.6, 57.1, 41.4), (23.7, 23.4, 44.7, 42.6)]), (219.85, [(30.0, 23.2, 38.4, 42.6)])], up=[(219.85, (30.0, 23.2, 38.4, 42.6))], thin=[(7.5, 0, 12.6, 20), (56.1, 0, 61, 20)],
    faces=[('SW', 1.7, 1, 19, None, WING(10.05)), ('SW', 1.7, 50, 67, None, WING(58.55)),
        ('SE', 17.8, 1, 11, None, [('w', 8.0, R3), ('d', 9.9)]), ('NW', 50.8, 1, 11, None, [('w', 8.0, R3), ('d', 10.0)]), ('SE', 18.9, 10, 21, [(215.75, BRICK), (999., STUC)], SIDE(15.1)), ('NW', 49.5, 10, 21, [(215.75, BRICK), (999., STUC)], SIDE(15.15)), ('SE', 17.8, 19, 26, None, [('w', 22.6, R3)]), ('NW', 50.8, 19, 26, None, [('w', 22.6, R3)]),
        ('SW', 25.6, 17, 25, None, [('w', 21.3, R3), ('w', 23.2, R3)]), ('SW', 25.6, 43, 52, None, [('w', 45.3, R3), ('w', 47.2, R3)]), ('SW', 24.4, 24, 32, None, [('w', 26.95, R3), ('w', 28.9, R3), ('h', 27.9, 213.1)]), ('SW', 24.4, 36, 45, None, [('w', 39.6, R3), ('w', 41.55, R3), ('h', 40.6, 213.1)]),
        ('SW', 24.2, 30, 38, [(999., BRICK)], [('v', 34.2, R2, 213.05), ('canopy', 34.2, 210.3, 213.05), ('d', 31.3), ('d', 37.1)])],
    vents=[(7.5, 11.1, .6, .22), (12.3, 11.1, .7, .22), (60.9, 12., .7, .25), (58.3, 25., 1.5, .3), (15.9, 32.5, 1.1, .3), (30.8, 33.9, 1.3, .4), (25.6, 34.5, 1., .3), (42.6, 34.6, 1., .3), (54.5, 36.3, 1.1, .25)])
S290 = dict(a=(3377.93, 129.87), c=(3409.57, 180.85), y0=206., low=204.5, T=217.7, bands=[(208.75, ROUGH), (217.3, BRICK), (999., STUC)],
    hips=[(219.98, [(1.7, 9.5, 19.4, 47.1), (9.9, 1.4, 19.4, 65.5), (9.9, 1.4, 45.8, 18.9), (4.8, 4.5, 45.8, 18.9), (1.7, 9.5, 45.8, 18.9), (5, 4.5, 19.4, 65.5), (3.8, 47.7, 21.4, 65.5), (6.2, 47.7, 19., 70.9), (25.4, 0, 37.2, 20.1), (2.6, 50.9, 22.7, 62.4), (10, 55, 15.2, 71.5)]), (220.25, [(.5, 25, 19.4, 34.7)]), (221.2, [(4.8, 4.5, 17., 16.7)])], up=[(221.2, (4.8, 4.5, 17., 16.7))],
    faces=[('NW', 2.7, 10, 27, None, [('p', 15.6, (0,), 3.0), ('p', 15.75, (1, 2, 3), 2.3), ('p', 22.2, (0,), 3.0), ('p', 22.4, (1, 2, 3), 2.3), ('d', 10.7)]), ('NW', 1.5, 25, 34, None, [('s', 29.85, 2, R4, 2.3, 208.9)]),
        ('NW', 5.8, 5, 11, [(208.75, ROUGH), (999., BRICK)], [('s', 7.0, 2, R4, 2.9, 208.75)]), ('SW', 5.5, 5, 11, [(208.75, ROUGH), (999., BRICK)], [('s', 7.3, 2, R4, 2.9, 208.75), ('d', 10.7)]), ('SW', 10.5, 1, 6, [(208.75, ROUGH), (999., BRICK)], []),
        ('SW', 2.4, 10, 27, None, [('p', 14.4, R4, 1.6), ('p', 20.2, R4, 1.6), ('w', 24.6, R4), ('d', 26.1)]), ('SW', 1., 26, 37, None, [('w', 28.2, R4), ('s', 31.3, 2, R4, 2.3, 208.9), ('w', 34.4, R4)])],
    vents=[(35.8, 7.8, 1.5, .4), (20.3, 7.9, .9, .3), (30.3, 8.3, .7, .22), (30.1, 12.3, .8, .22), (12.8, 24., .9, .25), (8., 32.1, 1.1, .4), (13.2, 38.6, .8, .22), (15.2, 57., .9, .3), (10.2, 7.8, .7, .3)])
S265 = dict(a=(3252.78, 8.54), c=(3285.92, 58.55), y0=205.5, low=203.8, T=214.35, bands=[(208.25, ROUGH), (999., BRICK)],
    hips=[(216.57, [(0, 5, 22, 18), (5.5, 1.6, 23.5, 21.6), (23.9, 1, 59, 18), (5.5, 1.9, 77, 18), (30.1, 0, 54.6, 18), (39.1, 0, 44.3, 20.6), (59.3, 1.9, 77.1, 21.9), (62, 4.9, 80.8, 18.9)]), (217.05, [(36.3, 0, 46.3, 19.1)])], up=[(217.05, (36.3, 0, 46.3, 19.1))],
    faces=[('NW', 1., 5, 18, None, [('w', 14.05, R3), ('b', 11.5, R3, 208.45, 1.35, .95, 2), ('w', 8.95, R3)]), ('SE', 79.8, 5, 19, None, [('s', 10.5, 1, R3, 1.7, 208.5), ('s', 13.3, 1, R3, 1.7, 208.5), ('h', 8.0, 211.3), ('h', 15.8, 211.3)]), ('NE', 20.6, 6, 23, None, [('s', 8.0, 1, R3, 1.7, 208.5)]), ('NE', 17.9, 75, 80, None, [('d', 76.6)])],
    vents=[(12.8, 6.8, .9, .3), (32.6, 6.5, .7, .25), (46.7, 7.1, 1., .3), (50.2, 7.8, .8, .25), (70.2, 7.2, .6, .25), (38.5, 11.8, 1.3, .45), (44.6, 12.6, 1., .35), (12.7, 16.1, .8, .25), (70.2, 16.6, .7, .22)])
SWB = [(206.5, DARK), (212.1, BRICK), (999., STUC)]
S295 = dict(a=(3277.95, 100.93), c=(3311.52, 150.65), y0=202.9, low=201.2, T=212.55, bands=[(208.9, DARK), (999., STUC)],
    hips=[(214.8, [(52, 0, 69.7, 35.8), (52, 0, 66.5, 40.9), (23.9, 26.7, 61.7, 44.2), (23.9, 26.7, 66.5, 40.9), (23.9, 26.7, 69.7, 35.8), (52, 0, 61.7, 44.2), (52, 26.7, 69.7, 44.2), (50.8, 8.8, 70.9, 20.5), (5.5, 24.6, 23.4, 42.1), (8.6, 23.5, 20.3, 43.4), (8, 28.5, 40, 40.9), (0, 27, 18, 39.9)]), (215.3, [(36.4, 26.7, 46.3, 45.4)])], free=[(52, 26.7, 69.7, 44.2)], up=[(215.3, (36.4, 26.7, 46.3, 45.4))],
    faces=[('NE', 43.2, 45, 61, None, [('w', 59., R3), ('w', 57.1, R3), ('w', 52.7, R3), ('w', 50.7, R3), ('w', 47.4, R3), ('d', 58.0), ('d', 45.7)]), ('NE', 44.4, 37, 46, [(999., BRICK)], [('s', 41.35, 2, R2, 3.5, 209.95, .35, 1.95), ('porch', 41.35, 206.6, '814')]),
        ('NE', 43.2, 24, 38, None, [('w', 35.3, R3), ('w', 33.3, R3), ('w', 29., R3), ('w', 27.1, R3), ('h', 28.05, 209.35), ('d', 37.)]), ('NE', 41.1, 19, 24, [(209.65, DARK), (999., STUC)], [('w', 20.9, R3), ('d', 19.7), ('h', 20.9, 209.3)]), ('NE', 42.4, 9, 20, [(209.65, DARK), (999., STUC)], [('w', 17.5, R3), ('b', 14.45, R2, 209.0, 1.35, .7, 1), ('a', 14.45, 2), ('w', 11.4, R3), ('h', 17.5, 209.25), ('h', 11.4, 209.25)]),
        ('NW', 53., 19, 28, SWB, [('w', 21.4, R3), ('w', 24.1, R3)]), ('NW', 51.8, 9, 20, SWB, [('w', 17.8, R3), ('s', 14.65, 2, R3, 2.3, 206.6), ('w', 11.4, R3), ('r', 12.0, 203.05, 2.5, 2.6)]), ('NW', 53., 0, 10, SWB, [('w', 8.4, R3), ('r', 7.9, 203.05, 2.5, 2.6)]),
        ('SW', 1., 52, 70, SWB, []), ('SW', 9.8, 51, 54, SWB, []), ('NE', 19.5, 51, 54, SWB, []), ('SE', 68.7, 0, 36, SWB, []), ('SE', 69.9, 9, 21, SWB, []), ('SW', 9.8, 68, 71, SWB, []), ('NE', 19.5, 68, 71, SWB, [])],
    vents=[(60.1, 9.6, 2., .3), (58.5, 13.2, .8, .3), (63.4, 13.3, .7, .25), (63.2, 25.5, .8, .3), (15.1, 31.3, .7, .22), (55.5, 32.8, 1., .3), (50.1, 32.7, .9, .3), (32.5, 33., .7, .3), (39.6, 32.9, .7, .22), (14.9, 35.8, .8, .25), (39., 37.6, 1., .4)])

LANDMARKS = [
    dict(id='peterson_heritage', name='Peterson Heritage Center', at=(3255., -222.), ground=1503., fn=peterson, flood=(1., .84, .62), skip=[33967918, 1290437145], clear=[[(3261.2, -182.9), (3244.6, -206.8), (3227.5, -230.2), (3238.0, -238.0), (3231.3, -248.9), (3248.5, -260.5), (3263.6, -236.3), (3261.4, -234.9), (3275.7, -213.3), (3278.4, -209.1), (3276.9, -208.0), (3282.5, -200.8), (3280.1, -192.5), (3275.2, -188.2), (3270.9, -185.4), (3261.2, -182.9)], [(3275.7, -213.3), (3287.5, -221.5), (3284.8, -225.6), (3285.2, -228.2), (3284.2, -232.5), (3280.9, -236.9), (3276.0, -239.3), (3273.7, -242.7), (3263.6, -236.3), (3261.4, -234.9), (3275.7, -213.3)]], refs=[(3228, -205, 1502.7), (3262, -181, 1503.2), (3245, -196, 1503.1)], outline=[rect(3230, -258, 3282, -186)]),
    dict(id='chapel_glen_802', name='Chapel Glen 802', at=(3052.0, -278.0), ground=1493.0, fn=chapel802, flood=(1., .86, .66), skip=[238579096], clear=[[(3046.3, -310.7), (3030.5, -300.1), (3029.2, -288.1), (3057.1, -248.5), (3068.5, -246.9), (3085.4, -258.7), (3077.2, -270.8), (3065.4, -263.8), (3044.3, -291.1), (3054.9, -298.5), (3046.3, -310.7)]], refs=[(3040, -262, 1494.0), (3075, -248, 1496.4), (3060, -275, 1496.8)], outline=[[(3046.3, -310.7), (3030.5, -300.1), (3029.2, -288.1), (3057.1, -248.5), (3068.5, -246.9), (3085.4, -258.7), (3077.2, -270.8), (3065.4, -263.8), (3044.3, -291.1), (3054.9, -298.5), (3046.3, -310.7)]]),
    dict(id='chapel_glen_803', name='Chapel Glen 803', at=(3062.0, -350.0), ground=1497.0, fn=chapel803, flood=(1., .86, .66), skip=[238579095], clear=[[(3093.1, -356.5), (3082.9, -371.0), (3069.7, -373.2), (3030.9, -346.3), (3028.9, -336.8), (3039.6, -319.8), (3052.2, -328.4), (3044.5, -339.8), (3073.4, -357.9), (3080.9, -348.0), (3093.1, -356.5)]], refs=[(3024, -338, 1497.1), (3060, -372, 1501.7), (3064, -345, 1500.9)], outline=[[(3093.1, -356.5), (3082.9, -371.0), (3069.7, -373.2), (3030.9, -346.3), (3028.9, -336.8), (3039.6, -319.8), (3052.2, -328.4), (3044.5, -339.8), (3073.4, -357.9), (3080.9, -348.0), (3093.1, -356.5)]]),
    dict(id='chapel_glen_804', name='Chapel Glen 804', at=(3130.0, -328.0), ground=1499.0, fn=chapel804, flood=(1., .86, .66), skip=[238579094], clear=[[(3099.0, -347.6), (3116.6, -359.4), (3126.1, -356.9), (3141.1, -338.7), (3154.9, -320.2), (3153.9, -316.3), (3151.7, -311.6), (3153.0, -305.4), (3136.6, -295.0), (3128.0, -309.1), (3140.0, -315.2), (3129.0, -330.8), (3127.8, -332.5), (3119.5, -344.1), (3107.3, -335.9), (3099.0, -347.6)]], refs=[(3140, -352, 1503.4), (3158, -318, 1502.6), (3118, -335, 1501.6)], outline=[[(3099.0, -347.6), (3116.6, -359.4), (3126.1, -356.9), (3141.1, -338.7), (3154.9, -320.2), (3153.9, -316.3), (3151.7, -311.6), (3153.0, -305.4), (3136.6, -295.0), (3128.0, -309.1), (3140.0, -315.2), (3129.0, -330.8), (3127.8, -332.5), (3119.5, -344.1), (3107.3, -335.9), (3099.0, -347.6)]]),
    dict(id='sage_point_220', name='Sage Point, 220 S Connor Road', at=(3345.0, 16.0), ground=1499.0, fn=lambda b: sage(b, S220), flood=(1., .86, .66), skip=[33967625], clear=[[(3327.4, 50.8), (3321.1, 40.7), (3322.1, 40.0), (3312.0, 23.6), (3311.0, 24.2), (3304.9, 14.3), (3305.8, 13.7), (3301.3, 6.4), (3315.9, -2.6), (3316.2, -2.8), (3320.7, 4.5), (3321.8, 3.8), (3328.0, 13.8), (3326.9, 14.4), (3332.6, 23.5), (3354.6, 9.9), (3353.9, 8.8), (3356.6, 7.2), (3355.9, 6.2), (3365.8, 0.2), (3366.4, 1.2), (3372.7, -2.6), (3374.3, -0.1), (3375.5, -0.8), (3381.4, 8.8), (3380.4, 9.4), (3382.1, 12.1), (3375.6, 16.1), (3376.3, 17.1), (3366.4, 23.2), (3365.8, 22.2), (3362.8, 24.1), (3364.3, 26.6), (3336.8, 43.5), (3337.5, 44.6)]], refs=[(3320, 42, 1499.2), (3359, 5, 1501.7), (3366, 25, 1500.8)], outline=[[(3327.4, 50.8), (3321.1, 40.7), (3322.1, 40.0), (3312.0, 23.6), (3311.0, 24.2), (3304.9, 14.3), (3305.8, 13.7), (3301.3, 6.4), (3315.9, -2.6), (3316.2, -2.8), (3320.7, 4.5), (3321.8, 3.8), (3328.0, 13.8), (3326.9, 14.4), (3332.6, 23.5), (3354.6, 9.9), (3353.9, 8.8), (3356.6, 7.2), (3355.9, 6.2), (3365.8, 0.2), (3366.4, 1.2), (3372.7, -2.6), (3374.3, -0.1), (3375.5, -0.8), (3381.4, 8.8), (3380.4, 9.4), (3382.1, 12.1), (3375.6, 16.1), (3376.3, 17.1), (3366.4, 23.2), (3365.8, 22.2), (3362.8, 24.1), (3364.3, 26.6), (3336.8, 43.5), (3337.5, 44.6)]]),
    dict(id='sage_point_260', name='Sage Point, 260 S Connor Road', at=(3381.0, 75.0), ground=1499.5, fn=lambda b: sage(b, S260), flood=(1., .86, .66), skip=[33967592], clear=[[(3380.9, 112.3), (3377.6, 107.0), (3377.0, 107.3), (3374.4, 103.2), (3375.0, 102.8), (3371.6, 97.4), (3379.0, 92.8), (3378.4, 91.8), (3388.2, 85.7), (3388.8, 86.7), (3391.9, 84.8), (3391.4, 84.1), (3389.2, 80.6), (3388.2, 81.2), (3384.0, 74.3), (3383.5, 74.6), (3382.5, 73.1), (3381.0, 70.7), (3381.5, 70.3), (3377.2, 63.3), (3378.2, 62.7), (3375.6, 58.5), (3372.5, 60.4), (3373.1, 61.4), (3363.2, 67.5), (3362.7, 66.5), (3355.3, 71.1), (3352.0, 65.8), (3351.4, 66.1), (3348.8, 61.9), (3349.4, 61.5), (3346.1, 56.1), (3353.4, 51.6), (3352.7, 50.6), (3362.6, 44.4), (3363.3, 45.5), (3365.8, 43.9), (3367.8, 47.1), (3375.5, 42.4), (3378.8, 47.7), (3386.0, 43.3), (3392.5, 53.8), (3393.5, 53.2), (3397.3, 59.5), (3396.5, 60.0), (3399.5, 64.8), (3400.3, 64.2), (3404.5, 71.0), (3403.5, 71.6), (3410.1, 82.2), (3403.0, 86.6), (3406.3, 91.8), (3399.1, 96.3), (3398.6, 96.6), (3400.7, 100.0), (3400.0, 100.4), (3398.1, 101.6), (3398.7, 102.7), (3388.9, 108.8), (3388.2, 107.7)]], refs=[(3377, 110, 1499.5), (3347, 60, 1499.5), (3400, 104, 1500.5)], outline=[[(3380.9, 112.3), (3377.6, 107.0), (3377.0, 107.3), (3374.4, 103.2), (3375.0, 102.8), (3371.6, 97.4), (3379.0, 92.8), (3378.4, 91.8), (3388.2, 85.7), (3388.8, 86.7), (3391.9, 84.8), (3391.4, 84.1), (3389.2, 80.6), (3388.2, 81.2), (3384.0, 74.3), (3383.5, 74.6), (3382.5, 73.1), (3381.0, 70.7), (3381.5, 70.3), (3377.2, 63.3), (3378.2, 62.7), (3375.6, 58.5), (3372.5, 60.4), (3373.1, 61.4), (3363.2, 67.5), (3362.7, 66.5), (3355.3, 71.1), (3352.0, 65.8), (3351.4, 66.1), (3348.8, 61.9), (3349.4, 61.5), (3346.1, 56.1), (3353.4, 51.6), (3352.7, 50.6), (3362.6, 44.4), (3363.3, 45.5), (3365.8, 43.9), (3367.8, 47.1), (3375.5, 42.4), (3378.8, 47.7), (3386.0, 43.3), (3392.5, 53.8), (3393.5, 53.2), (3397.3, 59.5), (3396.5, 60.0), (3399.5, 64.8), (3400.3, 64.2), (3404.5, 71.0), (3403.5, 71.6), (3410.1, 82.2), (3403.0, 86.6), (3406.3, 91.8), (3399.1, 96.3), (3398.6, 96.6), (3400.7, 100.0), (3400.0, 100.4), (3398.1, 101.6), (3398.7, 102.7), (3388.9, 108.8), (3388.2, 107.7)]]),
    dict(id='sage_point_290', name='Sage Point, 290 S Connor Road', at=(3417.0, 124.0), ground=1497.0, fn=lambda b: sage(b, S290), flood=(1., .86, .66), skip=[33967568], clear=[[(3402.9, 167.0), (3398.3, 159.7), (3397.2, 160.4), (3391.0, 150.3), (3392.1, 149.8), (3390.0, 146.4), (3384.0, 136.4), (3386.7, 134.8), (3383.9, 130.6), (3388.2, 127.8), (3386.5, 125.3), (3399.8, 117.1), (3399.2, 116.1), (3401.8, 114.4), (3401.6, 113.9), (3404.3, 112.2), (3404.6, 112.7), (3407.3, 110.9), (3408.0, 111.9), (3418.5, 105.4), (3420.4, 108.1), (3420.7, 107.9), (3420.1, 106.8), (3422.7, 105.3), (3422.2, 104.2), (3432.0, 98.1), (3432.6, 99.1), (3435.2, 97.5), (3436.5, 99.5), (3441.1, 96.7), (3443.1, 99.9), (3443.5, 99.6), (3446.3, 103.9), (3446.0, 104.2), (3447.9, 107.5), (3443.8, 110.0), (3443.2, 110.4), (3444.5, 112.6), (3441.9, 114.2), (3442.6, 115.1), (3432.8, 121.2), (3432.1, 120.2), (3429.7, 121.7), (3427.6, 118.5), (3426.9, 118.9), (3427.8, 120.3), (3427.3, 120.7), (3403.9, 135.4), (3407.0, 140.4), (3408.1, 139.7), (3414.2, 149.8), (3413.2, 150.4), (3417.8, 157.8), (3412.4, 161.0), (3412.7, 161.5), (3408.4, 164.1), (3408.1, 163.6)]], refs=[(3396, 163, 1497.7), (3438, 97, 1500.7), (3412, 164, 1497.1)], outline=[[(3402.9, 167.0), (3398.3, 159.7), (3397.2, 160.4), (3391.0, 150.3), (3392.1, 149.8), (3390.0, 146.4), (3384.0, 136.4), (3386.7, 134.8), (3383.9, 130.6), (3388.2, 127.8), (3386.5, 125.3), (3399.8, 117.1), (3399.2, 116.1), (3401.8, 114.4), (3401.6, 113.9), (3404.3, 112.2), (3404.6, 112.7), (3407.3, 110.9), (3408.0, 111.9), (3418.5, 105.4), (3420.4, 108.1), (3420.7, 107.9), (3420.1, 106.8), (3422.7, 105.3), (3422.2, 104.2), (3432.0, 98.1), (3432.6, 99.1), (3435.2, 97.5), (3436.5, 99.5), (3441.1, 96.7), (3443.1, 99.9), (3443.5, 99.6), (3446.3, 103.9), (3446.0, 104.2), (3447.9, 107.5), (3443.8, 110.0), (3443.2, 110.4), (3444.5, 112.6), (3441.9, 114.2), (3442.6, 115.1), (3432.8, 121.2), (3432.1, 120.2), (3429.7, 121.7), (3427.6, 118.5), (3426.9, 118.9), (3427.8, 120.3), (3427.3, 120.7), (3403.9, 135.4), (3407.0, 140.4), (3408.1, 139.7), (3414.2, 149.8), (3413.2, 150.4), (3417.8, 157.8), (3412.4, 161.0), (3412.7, 161.5), (3408.4, 164.1), (3408.1, 163.6)]]),
    dict(id='sage_point_265', name='Sage Point, 265 S Fort Douglas Boulevard', at=(3284.0, 36.0), ground=1496.5, fn=lambda b: sage(b, S265), flood=(1., .86, .66), skip=[33967620], clear=[[(3298.2, 69.0), (3295.7, 70.6), (3286.0, 55.9), (3287.1, 55.2), (3286.6, 54.5), (3285.2, 55.6), (3282.9, 52.2), (3281.9, 52.9), (3268.2, 32.5), (3269.0, 32.0), (3265.7, 26.8), (3267.3, 25.7), (3267.0, 25.2), (3265.8, 25.9), (3256.1, 11.0), (3258.8, 9.2), (3255.8, 4.6), (3266.6, -2.5), (3269.7, 2.0), (3272.7, 0.1), (3282.2, 14.5), (3282.6, 15.1), (3279.4, 17.2), (3286.6, 27.8), (3287.5, 27.2), (3289.0, 29.4), (3290.4, 28.6), (3293.2, 33.0), (3292.0, 33.7), (3292.5, 34.6), (3293.1, 35.5), (3292.1, 36.1), (3299.3, 46.8), (3302.5, 44.7), (3312.4, 59.5), (3311.7, 60.0), (3309.8, 61.1), (3311.9, 64.2), (3300.4, 72.1)]], refs=[(3286, 59, 1496.5), (3272, -3, 1497.8), (3314, 62, 1498.2)], outline=[[(3298.2, 69.0), (3295.7, 70.6), (3286.0, 55.9), (3287.1, 55.2), (3286.6, 54.5), (3285.2, 55.6), (3282.9, 52.2), (3281.9, 52.9), (3268.2, 32.5), (3269.0, 32.0), (3265.7, 26.8), (3267.3, 25.7), (3267.0, 25.2), (3265.8, 25.9), (3256.1, 11.0), (3258.8, 9.2), (3255.8, 4.6), (3266.6, -2.5), (3269.7, 2.0), (3272.7, 0.1), (3282.2, 14.5), (3282.6, 15.1), (3279.4, 17.2), (3286.6, 27.8), (3287.5, 27.2), (3289.0, 29.4), (3290.4, 28.6), (3293.2, 33.0), (3292.0, 33.7), (3292.5, 34.6), (3293.1, 35.5), (3292.1, 36.1), (3299.3, 46.8), (3302.5, 44.7), (3312.4, 59.5), (3311.7, 60.0), (3309.8, 61.1), (3311.9, 64.2), (3300.4, 72.1)]]),
    dict(id='sage_point_295', name='Sage Point, 295 S Fort Douglas Boulevard', at=(3322.0, 114.0), ground=1493.9, fn=lambda b: sage(b, S295), flood=(1., .86, .66), skip=[33967615], clear=[[(3316.1, 157.6), (3306.2, 142.8), (3311.8, 139.1), (3312.9, 138.4), (3313.5, 138.0), (3312.8, 136.9), (3322.6, 130.5), (3323.2, 131.4), (3328.3, 128.1), (3312.6, 104.5), (3314.0, 103.6), (3313.5, 102.8), (3310.2, 105.0), (3308.7, 102.8), (3307.8, 103.3), (3301.3, 93.8), (3302.4, 93.0), (3300.5, 90.5), (3302.5, 89.1), (3299.4, 84.7), (3310.1, 77.5), (3313.2, 82.1), (3315.1, 80.8), (3316.9, 83.3), (3317.8, 82.7), (3324.4, 92.3), (3323.3, 93.1), (3325.0, 95.5), (3324.1, 96.3), (3324.4, 96.7), (3327.1, 94.8), (3334.1, 105.1), (3334.9, 104.5), (3339.9, 111.7), (3340.6, 112.7), (3339.5, 113.4), (3348.0, 126.3), (3345.5, 127.8), (3348.1, 132.0), (3344.1, 134.9), (3344.0, 135.0), (3345.8, 137.6), (3333.1, 146.1), (3333.7, 147.1), (3324.0, 153.6), (3323.3, 152.6)]], refs=[(3311, 142, 1493.9), (3316, 80, 1497.6), (3334, 149, 1495.8)], outline=[[(3316.1, 157.6), (3306.2, 142.8), (3311.8, 139.1), (3312.9, 138.4), (3313.5, 138.0), (3312.8, 136.9), (3322.6, 130.5), (3323.2, 131.4), (3328.3, 128.1), (3312.6, 104.5), (3314.0, 103.6), (3313.5, 102.8), (3310.2, 105.0), (3308.7, 102.8), (3307.8, 103.3), (3301.3, 93.8), (3302.4, 93.0), (3300.5, 90.5), (3302.5, 89.1), (3299.4, 84.7), (3310.1, 77.5), (3313.2, 82.1), (3315.1, 80.8), (3316.9, 83.3), (3317.8, 82.7), (3324.4, 92.3), (3323.3, 93.1), (3325.0, 95.5), (3324.1, 96.3), (3324.4, 96.7), (3327.1, 94.8), (3334.1, 105.1), (3334.9, 104.5), (3339.9, 111.7), (3340.6, 112.7), (3339.5, 113.4), (3348.0, 126.3), (3345.5, 127.8), (3348.1, 132.0), (3344.1, 134.9), (3344.0, 135.0), (3345.8, 137.6), (3333.1, 146.1), (3333.7, 147.1), (3324.0, 153.6), (3323.3, 152.6)]]),
]
