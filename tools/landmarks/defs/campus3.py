# University of Utah, third part. Plans: OSM; heights: lidar; faces: campus videos, looked at in the browser only.
from kit import *

# ---- University Campus Store, 270 S 1500 East. Campus drone tour (CampusMania), 14:55 to 15:46: south face and the porch on the east side seen whole.
#      Unseen, therefore plain brick: the north face, the west side beyond the corner, the east side north of the sign wall. Logos of other firms on the posters are left out.
mat('csbrick', (.142, .080, .060), .9, 'brick', 1.7, grime=.3); mat('csred', (.36, .020, .034), .5, 'none', 9., grime=.1); mat('cswhite', (.60, .60, .59), .5, 'none', 9., grime=.1); mat('csconc', (.36, .35, .31), .85, 'concrete', 3., grime=.45)
mat('cssilver', (.50, .50, .49), .45, 'none', 9.); mat('csedge', (.16, .165, .165), .5, 'metal', 3., grime=.15); mat('csblack', (.022, .022, .024), .5, 'none', 9.); mat('csrust', (.115, .045, .032), .7, 'metal', 2.); mat('cslight', (.36, .38, .30), .75, 'none', 9., grime=.2)
BLOCKU = [(0, 1), (0, .82), (.07, .82), (.07, .25), (.22, 0), (.78, 0), (.93, .25), (.93, .82), (1, .82), (1, 1), (.6, 1), (.6, .82), (.66, .82), (.66, .3), (.6, .2), (.4, .2), (.34, .3), (.34, .82), (.4, .82), (.4, 1)]
def store(b):
    b.m = 'csbrick'; b.small = .5; b.floodf = lambda x, y, z, n: .10 if n[2] > .5 and z > 90 else .03; T, H = 5.1, 8.75
    P = [(1873.97, 95.33), (1873.91, 79.96), (1881.28, 72.28), (1871.34, 62.19), (1880.45, 53.17), (1880.47, 51.52), (1901.6, 51.52), (1901.6, 9.2), (1911.5, 9.2), (1911.34, 51.66), (1911.22, 95.32)]
    G = dict(frame=(.42, .42, .40), glass=(.34, .38, .38), mirror=.16, fw=.07, room=3, lit=1., cool=.4, blinds=0.)
    for w in b.walls(P):
        L = w.L
        if w.n[1] > .9 and L > 30:                                             # the south face; u = x - 1873.97
            d0, d1, dt = 30.5, 33.1, 3.55
            w.face(0, d0, 0, T, 0); w.face(d1, L, 0, T, 0); w.face(d0, d1, dt, T, 0); w.face(d0, d1, 0, dt, -1.3, 'cswhite', Pat((d1 - d0) / 2, dt, .04, None, .35, None, .05, 0, 1, 2, **G))
            for u, k in ((d0, 1), (d1, -1)): w.quad([(u, 0, -1.3), (u, 0, 0), (u, dt, 0), (u, dt, -1.3)], w.N(k, 0, 0), 'csbrick', None, None, .7)
            w.quad([(d0, dt, -1.3), (d1, dt, -1.3), (d1, dt, 0), (d0, dt, 0)], (0, -1, 0), 'cswhite', None, None, .6)
            w.poly([(11.55 + 2. * x, 2.85 + 1.95 * y) for x, y in BLOCKU], .16, 'csred'); w.edge([(11.55 + 2. * x, 2.85 + 1.95 * y) for x, y in BLOCKU], 0, .16, 'csred') if not b.lod else 0
            w.text('CAMPUS STORE', 16.95, 3.85, .53, .02, .12, 'cswhite', 'DejaVu Sans', 'bold'); w.text('THE UNIVERSITY OF UTAH', 16.95, 3.1, .31, .02, .08, 'cswhite', 'DejaVu Serif', 'normal')
            w.box(10.75, 20.75, .72, 2.72, 0, .05, 'cswhite', bottom=False, always=True); w.face(11.0, 20.5, .85, 2.6, .07, 'csred')
            for u in (11.35, 12.0, 19.15, 19.8): w.quad([(u - .1, .85, .09), (u + .22, .85, .09), (u + .5, 2.6, .09), (u + .18, 2.6, .09)], None, 'cswhite') if not b.lod else 0
            w.text('RED ZONE', 15.75, 1.45, .85, .08, .10, 'cswhite'); w.text('The official store of Utah Athletics', 15.75, 1.0, .2, .08, .09, 'cswhite', 'DejaVu Sans', 'normal')
            w.box(3.7, 6.75, .85, 3.9, 0, .05, 'cswhite', bottom=False, always=True); w.quad([(4.35, 1.2, .07), (5.25, 1.2, .07), (5.5, 2.95, .07), (4.1, 2.95, .07)], None, 'csred'); w.face(4.05, 5.55, 2.95, 3.1, .08, 'csred')
            w.face(7.1, 8.05, .1, 3.2, .04, 'csedge', Pat(.95, 3.1, .08, .87, .08, 3.02, .05, 0, 1, 2, **G)); w.face(22.1, 23.1, -.05, 3.15, .05, 'cswhite'); w.face(22.25, 22.95, 1.0, 1.9, .07, 'cslight'); w.face(22.25, 22.95, 2.45, 2.95, .07, 'csred')
            w.text('UNIVERSITY', 28.0, 2.75, .3, .02, .06, 'cssilver', 'DejaVu Sans', 'normal'); w.text('CREDIT UNION', 27.9, 2.3, .3, .02, .06, 'cssilver', 'DejaVu Sans', 'normal'); w.box(27.4, 28.2, .9, 1.7, 0, .08, 'cssilver', bottom=False)
            for t, v in (('UNIVERSITY', 4.2), ('CAMPUS STORE', 3.75), ('POST OFFICE', 3.3)): w.text(t, 35.2, v, .3, .02, .06, 'cssilver', 'DejaVu Sans', 'normal')
        elif w.n[0] > .9 and w.a[1] > 90:                                      # the east side south of the hall; u = 95.32 - z
            a0, a1 = 1.7, 11.3; w.face(0, L, 0, T, 0); k = 8; c = (a1 - a0) / k
            w.box(a0 - .05, a1 + .05, .3, 1.62, 0, .3, 'csconc', bottom=False, always=True)
            w.face(a0, a1, 1.62, 4.3, .03, 'cslight', Pat(c, 2.68 / 4, .05, c - .05, .05, .62, .05, 0, 1, 1, **{**G, 'frame': (.36, .38, .30)}), k, 4)
            for i in range(5):                                                 # red film over the southern panes
                for j in range(4): w.face(a0 + i * c + .06, a0 + (i + 1) * c - .06, 1.62 + j * .67 + .06, 1.62 + (j + 1) * .67 - .05, .05, 'csred') if not b.lod else 0
            z = lambda v: 95.32 - v
            w.face(z(81.9), z(76.9), .8, 3.6, .04, 'csred')                    # the red wall sheet beside the doors
            p0, p1 = z(81.9), z(68.1)
            w.box(p0, p1, 3.6, 4.45, 0, 2.95, 'cslight', 'roofwhite', always=True); w.box(p0 - .06, p1 + .06, 4.45, 4.6, 0, 3.02, 'csedge', 'roofwhite', always=True); w.quad([(p0, 3.59, 0), (p1, 3.59, 0), (p1, 3.59, 2.95), (p0, 3.59, 2.95)], (0, -1, 0), 'cswhite', None, None, .6)
            for i in range(4):                                                 # four wrapped columns
                u = p0 + .4 + i * (p1 - p0 - .8) / 3; f = dict(bottom=False, always=True)
                w.box(u - .3, u + .3, 0, 1.12, 2.1, 2.72, 'csconc', **f); w.box(u - .32, u + .32, 1.12, 1.4, 2.07, 2.75, 'csblack', **f); w.box(u - .32, u + .32, 1.4, 3.25, 2.07, 2.75, 'csred', **f); w.box(u - .32, u + .32, 3.25, 3.6, 2.07, 2.75, 'csblack', **f)
            for i in range(9): u = p0 + 4.3 + i * 1.02; w.box(u - .05, u + .05, 3.95, 4.32, 2.95, 4.5, 'csred', always=i % 4 == 0)
            w.box(p0 + 4.2, p1 - 1.1, 4.32, 4.37, 2.95, 4.4, 'csred') if not b.lod else 0
            v0, v1 = z(72.8), z(68.1); w.box(v0, v1, .5, 3.6, 0, 1.6, 'cslight', 0, bottom=False, front=False); w.face(v0, v1, .5, 3.6, 1.6, 'cslight', Pat((v1 - v0) / 4, 3.1, .04, None, .25, None, .05, 0, 1, 2, **G)); w.face(z(75.9), z(73.4), .5, 3.4, .04, 'cslight', Pat(1.25, 2.9, .04, None, .2, None, .05, 0, 1, 2, **G)); w.face(z(76.7), z(76.1), 1.7, 2.6, .05, 'cssilver')
        else: w.face(0, L, 0, T, 0)
        w.box(-.03, L + .03, T - .02, T + .16, -.25, .06, 'csedge', always=True)
    b.top(P, T, 'roofwhite'); Q = rect(1877.95, 9.05, 1901.6, 51.52)
    for w in b.walls(Q): w.face(0, w.L, T if w.n[0] > .9 or w.n[1] > .9 else 0, H, 0); w.box(-.03, w.L + .03, H - .02, H + .14, -.25, .06, 'csedge', always=True)
    b.top(Q, H, 'roofwhite'); b.extrude(rect(1882.75, 15.6, 1897., 35.2), H, 9.8, 'cswhite', 'roofwhite')
    for z in (17.9, 22.8, 27.8, 32.7):                                         # four red wing beams over the raised hall, lowest in the middle
        for s, xs in ((1, (1889.95, 1898.2)), (-1, (1881.7, 1889.95))):
            w = b.wall((xs[0], z + .28), (xs[1], z + .28)); f = lambda u: 0.75 * (w.L - u if s > 0 else u) / w.L; q = lambda o: [(0, 9.5 + f(0), o), (w.L, 9.5 + f(w.L), o), (w.L, 10.05 + f(w.L), o), (0, 10.05 + f(0), o)]; A = q(0); C = q(-.56)
            w.quad(A, None, 'csred'); w.quad([C[1], C[0], C[3], C[2]], None, 'csred'); w.quad([A[3], A[2], C[2], C[3]], None, 'csred'); w.quad([C[0], C[1], A[1], A[0]], None, 'csred', None, None, .7)
            e = 1 if s > 0 else 0; w.quad([A[1], C[1], C[2], A[2]] if e else [C[0], A[0], A[3], C[3]], w.N(1 if e else -1, 0, 0), 'csred')
    b.box(1903.2, T, 85.2, 2., 1.15, 1.7, 'machine'); b.box(1905.3, T, 85.2, 1.9, 1.25, 1.9, 'csrust')
    w = b.wall((1923.4, 62.9), (1912.0, 62.9)); w.box(0, w.L, 0, 3.35, -.4, 0, 'csbrick', 'csconc', bottom=False, always=True); w.quad([(w.L, 0, -.4), (0, 0, -.4), (0, 3.35, -.4), (w.L, 3.35, -.4)], None, 'csbrick'); w.box(1.2, w.L, .4, 1.65, 0, .55, 'csconc', bottom=False)
    w.text('UNIVERSITY CAMPUS STORE', 5.8, 2.6, .42, .02, .08, 'cssilver', 'DejaVu Sans', 'normal')

# ---- Building 72, Entertainment Arts & Engineering, 332 S 1400 East. "University of Utah Walking Tour", 6:08 to 7:40, with the street-facts row way/33633009.
#      Seen: the east face whole and close; the north and south faces aslant. Unseen: the west face (plain brick), the link. The lower storey under the terrace is glass by OSM's part way/1322608647 (glass, near black); the long roof light is its way/1322608648 (gabled, glass).
mat('eaebrick', (.198, .088, .062), .9, 'brick', 1.7, grime=.25); mat('eaeedge', (.050, .046, .045), .5, 'metal', 3.); mat('eaepanel', (.40, .40, .39), .6, 'none', 3., course=.86, block=30., joint=.018, js=.5, grime=.15); mat('eaealu', (.40, .41, .41), .45, 'none', 9., grime=.1)
mat('eaedark', (.030, .034, .034), .35, 'metal', 3., grime=.1); mat('eaepave', (.40, .38, .33), .9, 'concrete', 3., course=1.5, block=1.5, joint=.015, js=.25, grime=.3); mat('eaedome', (.05, .055, .05), .35, 'none', 9.)
def eae(b):
    b.m = 'eaebrick'; b.small = .5; b.floodf = None; x0, x1, z0, z1 = 1562.4, 1578.8, 195.7, 284.2; T, C, Y = 4.45, -3.35, .3; P = rect(x0, z0, x1, z1)
    D = dict(frame=(.035, .038, .038), glass=(.17, .22, .21), mirror=.42, fw=.03, room=2, lit=.5, cool=.6, blinds=0.); W = dict(frame=(.42, .43, .43), glass=(.34, .43, .40), mirror=.22, fw=.11, room=0, lit=.6, cool=.6, blinds=0.)
    # the east face; u = z1 - z
    w = b.side(x0, z0, x1, z1, 'e'); L = w.L; z = lambda v: z1 - v; r0, r1, d, h = z(230.), z(224.), 2.5, 3.6; hs = [Hole(z(v), .75, 2.1, 2.35, 0, .16, Pat(1.05, 2.35, .03, 1.02, .03, 2.32, .05, 0, 1, 1, **W), 'eaealu') for v in (214., 204.)]
    w.face(0, r0, 0, T, 0); w.face(r0, r1, h, T, 0); w.holes(r1, L, 0, T, hs, 'eaebrick')
    if not b.lod:
        for q in hs: w.box(q.x - 1.05, q.x + 1.05, 2.42, 2.52, -.16, -.08, 'eaealu'); w.box(q.x - 1.12, q.x + 1.12, .66, .75, -.1, .05, 'eaealu')
        w.disc(z(198.6), 1.05, .2, 0, .06, 'csred', 12); w.disc(z(198.6), 1.05, .09, .06, .2, 'csred', 8); w.box(z(197.6), z(197.1), .35, .8, 0, .16, 'csred')
    for u, k in ((r0, 1), (r1, -1)): w.quad([(u, 0, -d), (u, 0, 0), (u, h, 0), (u, h, -d)], w.N(k, 0, 0), 'eaepanel', None, [(0, 0), (d, 0), (d, h), (0, h)], .85)
    w.quad([(r0, h, -d), (r1, h, -d), (r1, h, 0), (r0, h, 0)], (0, -1, 0), 'eaepanel', None, None, .7); w.quad([(r0, .14, 0), (r1, .14, 0), (r1, .14, -d), (r0, .14, -d)], (0, 1, 0), 'eaepave')
    g = {**D, 'frame': (.36, .37, .37), 'mirror': .25, 'room': 3, 'lit': 1.}; a, e = r1 - 1.75, r1 - .55
    w.face(r0, a, 0, 2.6, -d, 'eaealu', Pat((a - r0) / 3, 2.6, .04, None, .2, None, .05, 0, 1, 1, **{**g, 'fw': .05})); w.face(a, e, 0, 2.6, -d, 'eaealu', Pat(e - a, 2.6, .10, e - a - .10, .3, 2.5, .05, 0, 1, 1, **g)); w.face(e, r1, 0, 2.6, -d, 'eaealu', Pat(r1 - e, 2.6, .04, None, .2, None, .05, 0, 1, 2, **{**g, 'fw': .05}))
    w.face(r0, a, 2.6, h, -d, 'eaealu', Pat((a - r0) / 3, 1., .04, None, .04, None, .05, 0, 1, 1, **{**g, 'fw': .05})); w.face(a, r1, 2.6, h, -d, 'eaealu', Pat(r1 - a, 1., .04, None, .04, None, .05, 0, 1, 1, **{**g, 'fw': .05}))
    w.text('BLDG 72', (a + e) / 2 + .1, 2.92, .17, -d + .01, -d + .02, 'cswhite', 'DejaVu Sans', 'normal')
    # the south face: eleven tall dark panels over a second glazed band, dark below, where the ground falls to the court
    w = b.side(x0, z0, x1, z1, 's'); L = w.L; e0, e1 = .55, L - 1.35; c = (e1 - e0) / 11
    w.face(0, e0, C, T, 0); w.face(e1, L, C, T, 0); w.face(e0, e1, 1.55, T, -.12, 'eaedark', Pat(c, T - 1.55, .02, c - .02, .03, T - 1.6, .02, 0, 1, 1, **D), 11, 1); w.face(e0, e1, -.35, 1.55, -.12, 'eaedark', Pat(c, 1.9, .02, c - .02, .03, 1.86, .02, 0, 1, 1, **{**D, 'mirror': .32}), 11, 1); w.face(e0, e1, C, -.35, -.6, 'eaedark', Pat(c * 1.1, -.35 - C, .06, None, .3, None, .05, 0, 1, 1, **{**D, 'mirror': .2, 'glass': (.12, .15, .15)}), 10, 1)
    w.quad([(e0, -.35, -.6), (e1, -.35, -.6), (e1, -.35, -.12), (e0, -.35, -.12)], (0, -1, 0), 'eaedark')
    for u, k in ((e0, 1), (e1, -1)): w.quad([(u, C, -.6), (u, C, 0), (u, T, 0), (u, T, -.6)], w.N(k, 0, 0), 'eaebrick', None, None, .8)
    # the north face: mirror-dark glass between slim posts on a low concrete base
    w = b.side(x0, z0, x1, z1, 'n'); L = w.L; w.box(-.04, L + .04, 0, .65, -.1, .06, 'csconc', bottom=False, always=True); w.face(0, L, .65, T, 0, 'eaedark', Pat(L / 9, T - .65, .025, None, .02, None, .03, 0, 1, 1, **D), 9, 1)
    for u in (.14, L - .14): w.box(u - .1, u + .1, .75, T, 0, .06, 'eaedark', bottom=False)
    w = b.side(x0, z0, x1, z1, 'w'); w.face(0, w.L, C, T, 0)
    for w in b.walls(P): w.box(-.08, w.L + .08, T, T + .26, -.3, .1, 'eaeedge', always=True)
    b.top(P, T + .02, 'roofwhite'); b.gableroof(1569.2, 201., 1573., 276., T, .62, 'z', 'mlglass', 'eaealu')
    # the terrace over the court, with its two rows of round lights, and the low glass link
    Q = [(1554.1, 195.7), (x0, 195.7), (x0, 287.9), (1556.2, 287.9), (1556.2, 289.6), (1554.1, 289.6)]
    for w in b.walls(Q):
        w.face(0, w.L, C, Y, 0, 'csconc')
        if w.n[0] < -.9 and w.L > 50:
            for a, e in ((.6, 38.7), (46.8, w.L - .6)): w.face(a, e, C, -.35, .03, 'eaedark', Pat(1.5, 3., .03, None, .1, None, .04, 0, 1, 1, **{**D, 'mirror': .25}))
    b.top(Q, Y, 'eaepave')
    n0 = len(b.P)                                                              # two rows of domed roof lights, confirmed by the user, 2026-12-22; they stand on the terrace: no footing
    for z in (197.4, 203.6, 210., 216.8, 223.3, 229.4, 235.8, 241.8, 247.8, 253.9, 260.1, 266., 272.5, 279.6, 285.6):
        for x in (1556.6, 1561.): b.lathe(x, z, [(.72, Y), (.72, Y + .3), (.6, Y + .34), (.5, Y + .68), (.0, Y + .86)], 'eaedome', 10) if not b.lod else 0
    b.free.append((n0, len(b.P)))
    for w in b.walls(rect(1547.9, 234.6, 1554.1, 242.3)): w.face(0, w.L, C, -.2, 0, 'eaealu', Pat(1.05, 3.15, .04, None, .1, None, .05, 0, 1, 1, **{**g, 'fw': .05}))
    b.top(rect(1547.9, 234.6, 1554.1, 242.3), -.2, 'mlglass')
mat('mlglass', (.16, .24, .28), .12, 'none', 9., metal=.5, grime=0.)
LANDMARKS = [
    dict(id='campus_store', name='University Campus Store', at=(1893., 52.), ground=1429.2, fn=store, flood=(1., .86, .66), refs=[(1893, 97, 1429.1), (1914, 85, 1429.9)], skip=[33633164, *range(1551576115, 1551576126), 1551576131], clear=[rect(1873.6, 8.2, 1915., 96.4)], outline=[rect(1874, 52, 1911.4, 95.3), rect(1878, 9.1, 1911.5, 52), rect(1911.3, 68, 1914.3, 82)]),
    dict(id='building_72', name='Building 72, Entertainment Arts & Engineering', at=(1566., 242.), ground=1412.1, fn=eae, flood=(1., .86, .66), refs=[(1582, 240, 1412.0), (1582, 210, 1412.2)], skip=[33633009, 1322608634, 1322608647, 1322608648, 1322608649], clear=[rect(1553.6, 194.5, 1581., 289.8)], outline=[rect(1554.1, 195.7, 1578.8, 288)]),
]
