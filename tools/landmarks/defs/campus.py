# University of Utah. Plans: OSM; heights: lidar; faces: Commons photographs, looked at in the browser only (file names, authors, licences by each building).
from kit import *
import kit

def frame4(n, e, s):
    """A turned square from three corners (north, east, south)."""
    return cw([n, e, s, (n[0] + s[0] - e[0], n[1] + s[1] - e[1])])

# ---- J. Willard Marriott Library. "Uofu marriottlibraryside.jpg", "Uofu marriottlibraryfront.jpg" (Klubbit, public domain),
#      "Salt Lake City, Utah (2021) - 143.jpg", "- 144.jpg" (Another Believer, CC BY-SA 4.0). The letters IMAGINE U of 2021 hung for a while only: left out.
mat('mlconc', (.375, .345, .285), .85, 'concrete', 3., course=30., block=7.9, joint=.02, js=.3, grime=.35); mat('mlpanel', (.30, .275, .225), .7, 'none', 3., course=1.1, block=30., joint=.025, js=.45, grime=.2)
mat('mlwhite', (.58, .58, .56), .5, 'none', 9., grime=.1); mat('mlsand', (.132, .061, .048), .8, 'plaster', 2.4, course=.62, block=1.25, joint=.012, js=.4, grime=.3, alt=(.112, .051, .040), var=.4)
mat('mlraw', (.29, .28, .255), .88, 'concrete', 3., course=1.45, block=2.9, joint=.02, js=.35, grime=.55); mat('mlhouse', (.43, .43, .42), .55, 'metal', 3., course=1.0, block=3.2, joint=.02, js=.4, grime=.15); mat('mlroof', (.20, .205, .205), .92, 'roof', 4.)
def marriott(b):
    P = frame4((2023.8, 130.9), (2071.7, 202.2), (2000.2, 251.0)); b.m = 'mlconc'; b.small = .9; b.floodf = lambda x, y, z, n: .10 if y < 11 else .02
    R0, R1, G0, G1, PL = 18.15, 19.55, 10.35, 18.0, 6.7; OUT, CORE = grow(P, -1.7), grow(P, -6.2); HS = [.965, 1.09, 1.09, 1.2, 1.09, 1.12, 1.095]
    green = lambda w: Pat(w / 2, 1.09, 0, w / 2, 0, 1.09, .05, fw=.03, frame=(.16, .18, .17), glass=(1.6, 1.9, 1.8), mirror=.13, room=2, lit=.75, cool=.35, blinds=.0, top=0)
    blue = lambda w: Pat(w / 2, 1.2, 0., .01, 0., .01, .05, span=2, spanc=(.235, .32, .33), spanm=.12, lit=0., cap=.03, capc=(.16, .18, .17))
    low = Pat(1.95, 3.5, .04, 1.91, .1, 3.4, .06, 0, 1, 2, fw=.06, frame=(.06, .06, .058), glass=(.42, .46, .46), mirror=.12, room=2, lit=1., cool=.25, blinds=.1); low2 = like(low, 1.95, 4.2)
    def glazed(w, u0, u1, o, plain=False):
        y = G1
        for k, h in enumerate(HS):
            h *= (G1 - G0) / sum(HS); w.face(u0, u1, y - h, y, o, 'mlpanel', blue(u1 - u0) if k in (3, 6) else green(u1 - u0), 1 if u1 - u0 < 2 else 2, 1); y -= h
    for i, w in enumerate(b.walls(OUT)):
        L = w.L; e = 3.1; c = (L - 2 * e) / 10; g = 1.9
        w.face(0, L, G0 - .02, G1 + .2, -1.5, 'mlpanel')                       # the wall set back between the glass boxes
        for k in range(10):
            u0, u1 = e + k * c + g / 2, e + (k + 1) * c - g / 2; glazed(w, u0, u1, 0)
            for u, d in ((u0, -1), (u1, 1)):
                w.box(u - .13, u + .13, G0, G1, -.1, .1, 'mlwhite')
                if (k, d) in ((0, -1), (9, 1)):                                # the end boxes have glass cheeks towards the corner column
                    q = b.wall(w.p(u, 0, 0)[::2], w.p(u, 0, -1.6)[::2]) if d < 0 else b.wall(w.p(u, 0, -1.6)[::2], w.p(u, 0, 0)[::2])
                    q = q if q.n[0] * w.t[0] * d + q.n[1] * w.t[1] * d > 0 else b.wall((q.a[0] + q.t[0] * q.L, q.a[1] + q.t[1] * q.L)[::1], q.a) if False else q
                    glazed(q, 0, q.L, 0)
                else: w.quad([(u, G0, -1.5), (u, G0, 0), (u, G1, 0), (u, G1, -1.5)], w.N(d, 0, 0), 'mlpanel', None, [(0, G0), (1.5, G0), (1.5, G1), (0, G1)], [.6, 1, 1, .6])
            w.quad([(u0, G0, -1.6), (u1, G0, -1.6), (u1, G0, 0), (u0, G0, 0)], (0, -1, 0), 'mlconc', None, None, .6)
            # the columns under each box, and the steel-stiff V braces of the second, third, eighth and ninth bays
            lo = -.4 if i in (S1, S2) else PL - .6
            for u in (u0 + .55, u1 - .55): w.box(u - .32, u + .32, lo, G0, -2.3, -1.4, 'mlconc', 0, bottom=False)
            if k in (1, 2, 7, 8) and not b.lod:
                m = (u0 + u1) / 2
                for d in (-1, 1): b.bar(w.p(m + d * 1.75, PL - .3, -1.2), w.p(m + d * .25, G0, -1.2), .24, 'mlconc')
        w.quad([(0, G0, -7), (L, G0, -7), (L, G0, -1.5), (0, G0, -1.5)], (0, -1, 0), 'mlconc', None, None, .45)
        w.quad([(-2, R0, -3), (L + 2, R0, -3), (L + 2, R0, 1.75), (-2, R0, 1.75)], (0, -1, 0), 'mlconc', None, None, .62)
    w = b.walls(OUT)[EAST]; m = w.L / 2; w.box(m - 6.9, m + 6.9, G0 - .85, G0 - .02, -1.5, .5, 'mlname', always=True); w.text('J WILLARD MARRIOTT LIBRARY', m, G0 - .62, .4, .51, .54, 'mlwhite', 'DejaVu Serif', 'normal')      # the name over the plaza doors (campus drone tour, 4:06)
    for x, z in grow(P, -3.2): b.box(x, -.4, z, 1.7, R0 + .4, 1.7, 'mlconc', a=.98)
    for i, w in enumerate(b.walls(CORE)):                                      # the glass storey under the boxes; on the low sides one more below
        w.face(0, w.L, PL, G0, 0, 'mlconc', low); w.face(0, w.L, 0, PL, 0, 'mlraw')
        if i in (S1, S2): w.face(3., w.L - 3., 2.3, PL - .5, .03, 'mlconc', low2)
    b.extrude(P, R0, R1, 'mlconc', 'mlroof')
    b.top(grow(P, -1.8), PL - .15, 'slab')
    for q, h in (([(2004.4, 163.4), (2025.2, 149.6), (2057., 196.6), (2036.6, 210.)], 23.3), ([(1992.2, 172.4), (2023.2, 218.8), (2005.2, 231.6), (1993.2, 214.2), (2001., 208.6), (1994., 198.), (1984.2, 204.), (1971.2, 186.)], 23.3)): b.extrude(q, R1, h, 'mlhouse', 'mlroof')
    if not b.lod:                                                              # four glass pyramids over the hall
        for x, z in ((2011.6, 188.6), (2016.4, 185.2), (2015.2, 194.2), (2020., 190.8)):
            q = [(x + r * math.cos(.98 + a), z + r * math.sin(.98 + a)) for a, r in ((.785, 3.9), (2.356, 3.9), (3.927, 3.9), (5.498, 3.9))]; b.frustum(q, R1 + .1, [(x, z)], R1 + 2.6, 'mlglass')
    # the round terrace on the west: red sandstone slabs on a drum, planted roof
    A = [(1945.2, 196.7), (1946.5, 203.2), (1949.4, 211.), (1953.2, 218.8), (1956.7, 225.2), (1959.7, 229.4), (1964.7, 235.8), (1969.4, 240.7), (1974.9, 245.7)]; back = [(1992.5, 233.9), (1960.5, 186.3)]; T = cw(A + back)
    for w in b.walls(T):
        m = w.p(w.L / 2, 0)[::2]; red = min(math.dist(m, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)) for p, q in zip(A[:-1], A[1:])) < .3
        w.face(0, w.L, -.3, 6.75, 0, 'mlsand' if red else 'mlraw')
        if not red and abs(w.n[1]) > .5 and w.n[1] > 0 and w.L > 12: w.face(w.L * .12, w.L * .40, 0, 3.0, .03, 'dark'); w.face(w.L * .58, w.L * .84, 3.6, 5.0, .03, 'mlraw', Pat(1.6, 1.4, .02, 1.58, .02, 1.38, .06, fw=.05, glass=(.4, .5, .48), mirror=.2, room=1))
        if red: w.box(0, w.L, 6.75, 6.95, -.45, .05, 'mlconc', bottom=False, sides=False, always=True); w.face(0, w.L, 7.0, 7.9, -.2, 'mlconc', Pat(2.2, .9, .03, 2.17, .03, .87, .01, fw=0., glass=(.5, .62, .6), mirror=.18, room=2, lit=0.)) if not b.lod else 0
    b.top(T, 6.75, 'mlgreen')
S1, S2 = 1, 2; EAST = 0; mat('mlname', (.075, .050, .045), .6, 'none', 9., grime=.2)
mat('mlglass', (.16, .24, .28), .12, 'none', 9., metal=.5, grime=0.); mat('mlgreen', (.13, .125, .065), .95, 'grass', 4.)

# ---- Social and Behavioral Science tower. "University of Utah Social and Behavioral Sciences Building - ... - DSC02423.JPG" (Daderot, CC0): the north-east face.
#      The south-west face is taken to be alike (unseen); the two narrow ends carry the stairs and are plain in the photograph as far as it shows them.
mat('sbconc', (.255, .230, .178), .9, 'concrete', 3., course=30., block=6.6, joint=.012, js=.2, grime=.5); mat('sbrib', (.215, .194, .150), .92, 'concrete', 3., course=30., block=.22, joint=.05, js=.45, grime=.5)
def social(b):
    N, E, S = (1992.4, 291.8), (2013.9, 323.5), (1999.0, 333.5); W = (N[0] + S[0] - E[0], N[1] + S[1] - E[1]); P = cw([N, E, S, W]); b.m = 'sbconc'; b.small = .8; b.floodf = lambda x, y, z, n: .05
    pod = cw([(1999.3, 342.3), (1962.9, 287.2), (1990.9, 268.5), (2027.6, 323.)]); Y0 = 4.5; F = 3.32; f0 = 12.35 - 1.72; e = 1.9
    b.extrude(pod, 0, Y0, 'sbconc', 'slab')
    for w in b.walls(pod): w.box(0, w.L, Y0, Y0 + .95, -.3, 0, 'sbconc', bottom=False, sides=False, always=True); w.quad([(0, Y0, -.3), (w.L, Y0, -.3), (w.L, Y0 + .95, -.3), (0, Y0 + .95, -.3)], w.N(0, 0, -1), 'sbconc')
    G = dict(glass=(.36, .38, .38), mirror=.12, frame=(.06, .055, .05), fw=.03, lit=.35, cool=.55, blinds=.35)
    for w in b.walls(P):
        L = w.L
        if L < 25:                                                             # an end: ribbed concrete between bands at the floors, and the stair shaft in front
            w.face(0, L, Y0, 48., 0, 'sbrib')
            for k in range(12): y = min(f0 - 1.5 + k * F, 47.4); w.box(0, L, y, y + .55, 0, .06, 'sbconc')
            w.box(4.6, L - 4.6, Y0, 50., 0, 1.7, 'sbrib', 'sbconc', bottom=False, always=True); continue
        c = (L - 2 * e) / 5; blank = {(8, 0), (8, 3), (8, 4), (4, 0), (4, 3), (1, 1)} if w.n[0] > 0 else set()
        for u0, u1 in ((0, e), (L - e, L)):
            w.face(u0, u1, Y0, 48., -.5, 'sbrib')
            for k in range(12): y = min(f0 - 1.5 + k * F, 47.4); w.box(u0, u1, y, y + .55, -.5, -.44, 'sbconc')
        w.face(e, L - e, Y0, 8.9, -4., 'sbconc', Pat(1.65, 4.4, .05, 1.6, .05, 4.3, .06, 0, 1, 2, **{**G, 'room': 2, 'lit': 1.}), ao=.6); w.quad([(e, 8.9, -4.), (L - e, 8.9, -4.), (L - e, 8.9, 0), (e, 8.9, 0)], (0, -1, 0), 'sbconc', None, None, .5)
        w.face(e, L - e, 8.9, f0 - .95, 0, 'sbconc')
        for i in range(6): w.box(e + i * c - .3, e + i * c + .3, Y0, 42.75, -.5 if i in (0, 5) else 0, .35, 'sbconc', bottom=False, always=True); w.quad([(e + i * c - .3, Y0, 0), (e + i * c + .3, Y0, 0), (e + i * c + .3, 8.9, 0), (e + i * c - .3, 8.9, 0)], w.N(0, 0, -1), 'sbconc') if not b.lod else 0
        for u, d in ((e + .0, 1), (L - e, -1)): w.quad([(u, Y0, -4.), (u, Y0, 0), (u, 8.9, 0), (u, 8.9, -4.)], w.N(d, 0, 0), 'sbconc', None, None, .6)
        for k in range(9):
            y = f0 + k * F
            for i in range(5):
                u0, u1 = e + i * c + .3, e + (i + 1) * c - .3; m = (u1 - u0) / 8
                if (k, i if w.n[0] > 0 else 9) in blank: w.face(u0, u1, y - .95, y + F - .95, 0, 'sbconc'); w.box(u0 + .1, u1 - .1, y - .75, y + 1.72, 0, .05, 'sbrib'); continue
                w.face(u0, u1, y - .95, y, 0, 'sbconc'); w.face(u0, u1, y, y + 1.72, -.28 if not b.lod else 0, 'sbconc', Pat(m, 1.72, .05, m - .05, .02, 1.70, .05, 0, 1, 1, **G), 8, 1); w.face(u0, u1, y + 1.72, y + F - .95, 0, 'sbconc')
                if b.lod: continue
                w.quad([(u0, y, -.28), (u1, y, -.28), (u1, y, 0), (u0, y, 0)], (0, 1, 0), 'sbconc', None, None, .8); w.quad([(u0, y + 1.72, -.28), (u1, y + 1.72, -.28), (u1, y + 1.72, 0), (u0, y + 1.72, 0)], (0, -1, 0), 'sbconc', None, None, .5)
                for j in range(9): u = u0 + j * m; a, z = max(u - .09, u0), min(u + .09, u1); w.box(a, z, y - .95, y + 1.72, -.28, .14, 'sbconc', top=0, bottom=False); w.quad([(a, y - .95, 0), (z, y - .95, 0), (z, y - .95, .14), (a, y - .95, .14)], (0, -1, 0), 'sbconc', None, None, .6)
        y = f0 + 9 * F                                                         # the tenth floor: wide panes over plain panels; then the crown, which stands out
        w.face(e, L - e, y - .95, y + .35, 0, 'sbconc')
        for i in range(5): u0, u1 = e + i * c + .3, e + (i + 1) * c - .3; w.face(u0, u1, y + .35, y + 1.85, -.1, 'sbconc', Pat((u1 - u0) / 3, 1.5, .04, (u1 - u0) / 3 - .04, .02, 1.48, .05, 0, 1, 1, **G), 3, 1)
        for i in range(6): w.face(e + i * c - .3, e + i * c + .3, 42.0, 42.75, .02, 'sbconc')
        o = .85; w.box(e - .7, L - e + .7, 42.75, 48., -.5, o, 'sbconc', always=True, front=False); w.face(e - .7, L - e + .7, 42.75, 43.9, o, 'sbconc'); w.face(e - .7, L - e + .7, 45.95, 48., o, 'sbconc')
        w.box(e - .8, L - e + .8, 42.72, 43.15, o, o + .18, 'sbconc')
        for i in range(5):
            u0, u1 = e + i * c, e + (i + 1) * c; m = (u1 - u0 - .3) / 8; w.face(u0, u1, 43.9, 45.95, o - .01, 'sbconc', Pat(m, 2.05, .07, m - .07, .02, 1.95, .28, 0, 1, 1, **G), 8, 1)
            if not b.lod: w.box(u0 + .1, u1 - .1, 46.05, 47.95, o, o + .16, 'sbconc')
        w.face(e - .7, e, 43.9, 45.95, o, 'sbconc'); w.face(L - e, L - e + .7, 43.9, 45.95, o, 'sbconc')
    b.top(P, 46.9, 'roof')
    for w in b.walls(P): w.quad([(0, 46.9, -.35), (w.L, 46.9, -.35), (w.L, 48., -.35), (0, 48., -.35)], w.N(0, 0, -1), 'sbconc') if not b.lod else 0; w.quad([(0, 48., -.35), (w.L, 48., -.35), (w.L, 48., 0), (0, 48., 0)], (0, 1, 0), 'sbconc')
    k = grow(P, -3.0); b.extrude(k, 46.9, 50.4, 'sbconc', 'roof'); q = [(P[i][0] * .42 + 1996.3 * .58, P[i][1] * .42 + 311.2 * .58) for i in range(4)]; b.extrude(q, 50.4, 54.8, 'sbrib', 'roof')

# ---- S.J. Quinney College of Law, 383 S University Street. "Sjquinney law univ of utah.jpg" (Ricardo630, CC BY-SA 4.0): from the south-west;
#      "SJ Quinney College of Law (36017237813).jpg" (Ben P L, CC BY-SA 2.0): the south face. North and east faces are unseen: panels and window rows as on the known ones.
mat('lawterra', (.092, .053, .041), .75, 'none', 3., course=.62, block=1.5, joint=.014, js=.35, grime=.2); mat('lawgrey', (.31, .295, .265), .8, 'concrete', 3., course=4.45, block=3.1, joint=.02, js=.3, grime=.3)
mat('lawrib', (.215, .217, .212), .55, 'metal', 2.4, course=60., block=.42, joint=.03, js=.5, grime=.2); mat('lawdark', (.040, .040, .040), .5, 'metal', 2.4, course=60., block=.42, joint=.03, js=.5, grime=.1); mat('lawbrick', (.245, .163, .098), .9, 'brick', 1.6, grime=.35); mat('lawmesh', (.27, .275, .275), .45, 'metal', 2., course=.07, block=1.6, joint=.03, js=.5, metal=.4, grime=.1); mat('lawwhite', (.50, .49, .455), .6, 'none', 9., grime=.15)
LG = dict(glass=(.50, .62, .60), mirror=.24, frame=(.12, .13, .125), fw=.05, lit=.45, cool=.5, blinds=.2)
def law(b):
    b.m = 'lawterra'; b.small = .8; b.floodf = lambda x, y, z, n: .06 if y < 8 else .01; B0, FH, T, TT = 7.6, 4.45, 27.9, 22.3; xw, xm, xs, xe = 1514.8, 1543.3, 1538.3, 1596.7; z0, zn, zm, z1 = 308., 327.5, 343.9, 361.; F0 = 8.3
    rows4 = lambda w, u0, u1, n=1, m='lawgrey', o=0., f=4, y=F0, hh=2.9, span=0: w.face(u0, u1, y, y + f * FH, o, m, Pat((u1 - u0) / n, FH, .06, (u1 - u0) / n - .06, .75, .75 + hh, .12, 0, max(1, round((u1 - u0) / n / 1.4)), 1, span=span, spanc=(.33, .42, .40), spanm=.15, **LG), n, f)
    # ---- the north wing with its hood over the west end
    w = b.side(xw, z0, xe, zn, 'w'); L = w.L
    w.face(0, L, T - 1.2, T, 0, 'lawterra'); w.face(0, .9, B0, T, 0, 'lawterra'); w.face(L - .9, L, B0, T, 0, 'lawterra'); w.face(0, L, B0, F0, 0, 'lawterra')
    w.face(.9, L - .9, F0, T - 1.2, -1.6, 'lawwhite', Pat((L - 1.8) / 11, FH, .03, None, .6, None, .05, 0, 1, 1, span=2, spanc=(.40, .46, .45), spanm=.12, **LG), 11, 4)
    w.quad([(.9, F0, -1.6), (L - .9, F0, -1.6), (L - .9, F0, 0), (.9, F0, 0)], (0, 1, 0), 'lawwhite'); w.quad([(.9, T - 1.2, -1.6), (L - .9, T - 1.2, -1.6), (L - .9, T - 1.2, 0), (.9, T - 1.2, 0)], (0, -1, 0), 'lawwhite', None, None, .6)
    for u, d in ((.9, 1), (L - .9, -1)): w.quad([(u, F0, -1.6), (u, F0, 0), (u, T - 1.2, 0), (u, T - 1.2, -1.6)], w.N(d, 0, 0), 'lawwhite', None, None, .75)
    b.top(rect(xw, z0, xw + 4.5, zn), B0, 'lawwhite', down=True, ao=.6); w = b.side(xw + 4.5, z0, xe, zn - .02, 'w'); w.face(0, w.L, 0, B0, 0, 'lawbrick', Pat(2.3, B0, .1, 2.2, 5.9, 7.3, .1, 0, 2, 1, **LG))
    w = b.side(xw, z0, xm, zn, 's'); a = [0, 9.4, 11.3, 13.3, 19.6, 22.9, w.L]
    w.face(0, a[1], B0, T, 0, 'lawterra'); rows4(w, a[1], a[2], 1, 'lawgrey', 0, span=2); w.face(a[2], a[3], F0, T, 0, 'lawterra'); w.face(a[3], a[4], F0, F0 + 4 * FH, 0, 'lawgrey'); rows4(w, a[4], a[5], 1, 'lawgrey', 0, span=2); w.face(a[5], a[6], F0, F0 + 4 * FH, 0, 'lawgrey')
    w.face(a[1], a[2], F0 + 4 * FH, T, 0, 'lawterra'); w.face(a[3], a[6], F0 + 4 * FH, T, 0, 'lawterra'); w.face(a[1], a[6], B0, F0, 0, 'lawterra')
    w.face(4.5, 15.5, 0, B0, -.02, 'lawbrick', Pat(2.2, B0, .06, 2.14, 5.9, 7.4, .1, 0, 2, 1, **LG)); w.face(15.5, w.L, 0, B0, 0, 'lawterra')
    # ---- the court side: five storeys of glass behind dark sunshades, the entrance under a slab
    w = b.side(xm, zn, xe, zm, 'w'); gl = Pat(w.L / 9, FH, .03, None, .7, None, .05, 0, 1, 1, span=2, spanc=(.34, .43, .41), spanm=.15, **LG)
    w.face(0, w.L, F0, F0 + 4 * FH, 0, 'lawwhite', gl, 9, 4); w.face(0, w.L, F0 + 4 * FH, T, 0, 'lawterra'); w.face(0, w.L, 0, F0, -1.0, 'lawwhite', Pat(1.8, 4.1, .04, 1.76, .05, 4.05, .06, 0, 1, 2, **{**LG, 'room': 2, 'lit': 1.}))
    if not b.lod:
        for k in range(4):
            for j in range(4): w.box(.1, w.L - .1, F0 + k * FH + 1.0 + j * .62, F0 + k * FH + 1.10 + j * .62, .25, .62, 'lawmetal')
    w.box(-6., w.L + 1.5, B0 - .2, F0, -1., 3.2, 'lawterra', always=True)
    # ---- the south wing: a terracotta frame, three glazed storeys on brick piers, an open terrace under a roof of sunshades
    w = b.side(xs, zm, xe, z1, 'w'); L = w.L; c = 10.6
    w.face(0, c, 0, B0, 0, 'lawterra'); w.face(0, c, B0, 28.9, 0, 'lawterra'); w.face(c, L, 28.0, 28.9, 0, 'lawterra'); w.face(c, L, B0, F0, 0, 'lawterra'); rows4(w, c, L, 1, 'lawwhite', -.05, 3, F0, 3.0, 2); w.face(c, L, F0 + 3 * FH, TT + 1.0, -.05, 'lawwhite', Pat(1.5, .5, .02, None, .02, None, .01, 0, span=2, spanc=(.36, .42, .41), spanm=.2, **LG))
    w = b.side(xs, zm, xm, z1, 'n'); w.face(0, w.L, 0, 28.9, 0, 'lawterra')
    w = b.side(xs, zm, xe, z1, 's'); L = w.L; q = [0, 33., 49., 52., L]
    w.face(0, q[2], B0, F0, 0, 'lawterra'); w.box(0, L, 28.0, 28.9, -7.6, 0, 'lawterra', 'lawshade', bottom=False, sides=False, always=True); w.quad([(0, 28., -7.6), (L, 28., -7.6), (L, 28., 0), (0, 28., 0)], (0, -1, 0), 'lawshade', None, None, .7)
    w.face(0, q[1], F0, F0 + 3 * FH, -.35, 'lawgrey', Pat(3.0, FH, .45, 2.55, .5, 4.1, .12, 0, 2, 2, **LG), 11, 3); w.face(0, q[1], F0 + 3 * FH, TT + 1., -.35, 'lawgrey')
    rnd = np.random.RandomState(7)
    for k in range(3):
        y = F0 + k * FH; keep = [1 if j < 2 or rnd.rand() < .52 else 0 for j in range(20)] if k < 2 else [1] * 20
        j = 0
        while j < 20:
            e = j
            while e < 20 and keep[e] == keep[j]: e += 1
            if keep[j]: u0, u1 = q[1] * j / 20, q[1] * e / 20; v1 = y + FH - .1 if k < 2 else y + FH + 1.0; v0 = y + .05 if k < 2 else y + 1.9; w.box(u0 + .03, u1 - .03, v0, v1, .10, .16, 'lawmesh', always=True, bottom=False, top=0)
            j = e
        w.box(0, q[1], y - .06, y + .06, -.35, .2, 'lawwhite')
    rows4(w, q[1], q[2], 5, 'lawgrey', 0., 3, F0, 2.4); w.face(q[1], q[2], F0 + 3 * FH, TT + 1.1, 0, 'lawgrey'); w.face(q[2], q[3], 0, 28., 0, 'lawterra'); rows4(w, q[3], q[3] + 2.4, 1, 'lawgrey', -.3, 4, F0, 3.2, 2); w.face(q[3], q[3] + 2.4, 0, F0, -.3, 'lawterra'); w.face(q[3] + 2.4, L, 0, 28., -.3, 'lawrib'); w.face(q[3], q[3] + 2.4, F0 + 4 * FH, 28., -.3, 'lawterra')
    for uu, d, y1, o in ((q[1], -1, TT + 1.1, -.35), (q[3], 1, 28., -.3)): w.quad([(uu, 0 if d > 0 else F0, o), (uu, 0 if d > 0 else F0, 0), (uu, y1, 0), (uu, y1, o)], w.N(d, 0, 0), 'lawterra' if d > 0 else 'lawgrey')
    b.top(rect(xs, z1 - 5.2, xs + q[2], z1), B0, 'lawwhite', down=True, ao=.62); b.side(xs + q[2] - .1, zm, xe, z1 - 5.0, 's').face(0, 3.2, 0, B0, 0, 'lawterra'); v = b.side(xs + 1.5, zm, xs + q[2], z1 - 5.0, 's'); v.face(0, v.L, 0, B0, 0, 'lawgrey', Pat(2.4, B0, .05, 2.35, .1, B0 - .3, .08, 0, 2, 4, **{**LG, 'room': 2, 'lit': 1.}))
    v = b.side(xs + 1.5, z1 - 9.6, xs + q[2], z1 - 5.0, 'w'); v.face(0, v.L, 0, B0, 0, 'lawgrey', Pat(2.3, B0, .05, 2.25, .1, B0 - .3, .08, 0, 2, 4, **{**LG, 'room': 2, 'lit': 1.})); b.top(rect(xs, z1 - 9.6, xs + 1.5, z1), B0, 'lawwhite', down=True, ao=.6)
    for k in range(6):
        x = xs + 3.4 + k * 7.6; b.box(x, -.3, z1 - 1.5, 2.5, B0 + .3, 1.5, 'lawbrick') if x < xs + q[2] - 1 else 0
        if x < xs + q[2] - 1: b.box(x, TT, z1 - 6.6, 1.1, 28. - TT, 1.6, 'lawbrick')
    # ---- east (walking tour 3:30 to 4:20 and drives, looked at only): grey ribbed panels with windows in pairs and single, a long open porch on square piers, the sign wall, the entrance under the north-east corner
    w = b.side(xw, z0, xe, z1, 'e'); L = w.L; C = F0 - 1.2; p0, p1, D = 3., 41., 7.4; pr = dict(**LG); G1 = 3.3
    w.face(0, L, F0 + 4 * FH, T, 0, 'lawterra'); w.face(0, 6.5, C, F0 + 4 * FH, 0, 'lawrib', Pat(3.25, FH, .6, 2.65, .8, 3.6, .15, 0, 2, 1, **LG), 2, 4); w.face(6.5, 9.5, C, F0 + 4 * FH, 0, 'lawterra'); w.face(7.4, 8.4, 9., 25.4, .02, 'lawterra', Pat(1., 16.4, .02, None, .02, None, .1, 0, 1, 5, **LG), 1, 1); u = 9.5
    for k in range(5): w.face(u, u + 4.3, F0, F0 + 4 * FH, 0, 'lawrib', Pat(4.3, FH, 1.05, 3.25, .8, 3.6, .15, 0, 2, 1, **LG), 1, 4); w.face(u + 4.3, u + 6.9, F0, F0 + 4 * FH, 0, 'lawrib', Pat(2.6, FH, .9, 1.7, .8, 3.6, .15, 0, 1, 1, **LG), 1, 4); u += 6.9
    w.face(u, L, F0, F0 + 4 * FH, 0, 'lawterra'); w.box(0, L, C, F0, 0, 1., 'lawterra', always=True); w.face(0, p0, 0, C, 0, 'lawbrick'); w.face(p1, 45.5, 0, C, 0, 'lawbrick'); w.face(45.5, L, 0, C, -1.6, 'lawwhite', Pat(1.9, C, .04, None, G1 + .1, C - .05, .08, 0, 1, 2, **{**LG, 'room': 2, 'lit': 1.}))
    w.quad([(45.5, 0, -1.6), (45.5, 0, 0), (45.5, C, 0), (45.5, C, -1.6)], w.N(1, 0, 0), 'lawbrick'); w.quad([(45.5, C, -1.6), (L, C, -1.6), (L, C, 0), (45.5, C, 0)], w.N(0, -1, 0), 'lawwhite', None, None, .7)
    w.face(p0, p1, 0, C, -D, 'lawbrick', Pat(4.75, C, .5, 4.25, G1 + .3, C - .4, .1, 0, 3, 2, **{**LG, 'room': 2, 'lit': .9})); w.quad([(p0, C, -D), (p1, C, -D), (p1, C, 0), (p0, C, 0)], w.N(0, -1, 0), 'lawwhite', None, None, .65); w.quad([(p0, G1, -D), (p1, G1, -D), (p1, G1, 0), (p0, G1, 0)], w.N(0, 1, 0), 'csconc' if 'csconc' in MAT else 'slab')
    for uu, d in ((p0, 1), (p1, -1)): w.quad([(uu, 0, -D), (uu, 0, 0), (uu, C, 0), (uu, C, -D)], w.N(d, 0, 0), 'lawbrick', None, None, .8)
    for k in range(5): uu = p0 + 4.75 + k * 7.1; w.box(uu - .9, uu + .9, 1., C, -1.8, 0, 'lawbrick', top=0, bottom=False, always=True); w.box(uu - 1.05, uu + 1.05, 0, G1 + .7, -1.95, .15, 'lawwhite', bottom=False) if not b.lod else None
    w.box(p0 + 6., p0 + 10.6, 2., G1 + 1.15, -.35, 0, 'lawwhite', bottom=False)
    if not b.lod: w.text('U  S.J. QUINNEY COLLEGE OF LAW', p0 + 8.3, G1 + .55, .24, .01, .05, 'lawmetal', 'DejaVu Sans', 'bold')
    # ---- north: the brown storey over the whole length with a long strip of glass, grey walls with narrow windows in pairs, a brown block in the eastern part, a brown pier at the west corner
    w = b.side(xw, z0, xe, zn, 'n'); L = w.L; S = F0 + 3 * FH; e = L - 4.5
    w.face(0, L, S, T, 0, 'lawterra'); w.face(L * .35, L * .8, S + 1.1, S + 4.4, .02, 'lawterra', Pat(1.5, 3.3, .02, None, .02, None, .08, 0, 1, 2, **LG), None, 1); w.face(0, L * .06, 0, S, 0, 'lawdark')
    for u0, u1, m in ((L * .06, L * .25, 'lawrib'), (L * .25, L * .4, 'lawterra'), (L * .4, L - 2., 'lawrib')): n = max(1, round((u1 - u0) / 4.4)); w.face(u0, u1, F0, S, 0, m, Pat((u1 - u0) / n, FH, 1.3, 3.0, .9, 3.4, .15, 0, 2, 1, **LG) if m != 'lawterra' else None, n, 3); w.face(u0, min(u1, e), 0, F0, 0, m, Pat((u1 - u0) / n, F0, 1.3, 3.0, 4.9, 7.2, .15, 0, 2, 1, **LG) if m != 'lawterra' else None, None, 1)
    w.face(L - 2., L, B0, S, 0, 'lawterra'); w.face(e, L - 2., B0, F0, 0, 'lawterra')
    # ---- roofs
    b.top([(xw, z0), (xe, z0), (xe, 347.), (xm, 347.), (xm, zn), (xw, zn)], 27.5, 'roofwhite'); b.top(rect(xs, 347., xe, z1 - .4), TT, 'roof'); b.side(xs, zm, xe, 347., 's').face(0, xe - xs, TT, 27.9, 0, 'lawgrey', Pat(3.65, 5.6, .1, 3.55, .1, 3.2, .1, 0, 2, 1, **LG)); b.top(rect(xs, zm, xm, 347.), 28.9, 'roofwhite')
    b.extrude(rect(1569., 322.6, 1595., 346.9), 27.5, 29.8, 'lawgrey', 'roofwhite'); b.extrude(rect(1554., 326.5, 1564.4, 341.8), 27.5, 29.1, 'lawgrey', 'lawpv')
mat('lawmetal', (.06, .058, .055), .5, 'none', 9.); mat('lawshade', (.075, .085, .095), .4, 'metal', 2., course=.9, block=1.7, joint=.05, js=.5, metal=.3); mat('lawpv', (.02, .035, .035), .2, 'none', 9., course=1.0, block=1.3, joint=.12, js=-3., grime=0.)

# ---- David P. Gardner Hall, Presidents Circle. "Uofu gardnerhall.jpg" (Klubbit, public domain), "Gardner Hall UofU Nov 2010.jpg" (Scott Catron, CC BY-SA 2.0): the south front.
#      The flanks repeat the front's rows (unseen); the concert hall behind is plain (unseen), its masses from the lidar.
mat('gardner', (.375, .335, .262), .8, 'concrete', 2.6, course=.56, block=1.35, joint=.012, js=.3, grime=.4); mat('gardnerp', (.385, .345, .27), .75, 'none', 2.6, grime=.35); mat('gardnerstep', (.27, .27, .265), .85, 'concrete', 3., grime=.4); mat('gardnerdoor', (.20, .15, .095), .55, 'wood', 1.6)
GG = dict(frame=(.045, .075, .065), fw=.09, glass=(.34, .50, .46), mirror=.13, lit=.35, cool=.2, blinds=.3)
def gardner(b):
    b.m = 'gardner'; b.small = .7; b.floodf = lambda x, y, z, n: .22 * max(0, 1 - y / 20) if z > -210 else .02; x0, x1, z0, z1 = 1520.0, 1558.5, -204.1, -173.1; E = 16.0; T = 17.95
    def wall(w, cols, wide, portico=False):
        """cols: axes of the pairs; wide: which of them have the broad windows below; the ends have one narrow axis between pilasters."""
        L = w.L; m = L / 2; H = []; f = lambda u, y, ww, h, px, py: Hole(u, y, ww, h, 0, .28, Pat(ww, h, 0, ww, 0, h, .05, 0, px, py, **GG), 'gardnerp', None, (.08, .16, .10))
        for u in cols: H += [f(m + u - .78, 12.45, 1.06, 1.85, 1, 2), f(m + u + .78, 12.45, 1.06, 1.85, 1, 2)]
        for u in wide: H += [f(m + u, 4.1, 2.1, 2.6, 3, 2), f(m + u, 8.0, 2.05, 1.85, 3, 2), f(m + u, .75, 1.8, .95, 2, 1)]
        for u in (-m + 2.7, m - 2.7): H += [f(m + u, 12.45, 1.06, 1.85, 1, 2), f(m + u, 8.0, 1.0, 1.85, 1, 2), f(m + u, 4.1, 1.05, 2.6, 1, 2)]
        if portico: H += [Hole(m + u, 2.3, 1.95, 3.9, 0, .5, Pat(1.95, 3.9, 0, 1.95, 0, 3.9, .06, 0, 2, 3, **{**GG, 'frame': (.17, .125, .08), 'fw': .2}), 'gardnerp', (.22, .10)) for u in (-3.25, 0, 3.25)] + [Hole(m + u, 7.95, .95, 1.6, 0, .35, Pat(.95, 1.6, 0, .95, 0, 1.6, .05, 0, 3, 5, **{**GG, 'fw': .05}), 'gardnerp', (.12, .06)) for u in (-3.25, 0, 3.25)]
        w.holes(0, L, 0, E, H, 'gardner')
        w.box(-.12, L + .12, 0, .55, 0, .14, 'gardnerp', bottom=False); w.box(-.1, L + .1, 2.55, 2.85, 0, .14, 'gardnerp'); w.box(-.08, L + .08, 11.55, 11.8, 0, .12, 'gardnerp')
        for u in wide: w.box(m + u - 1.45, m + u + 1.45, 10.45, 10.72, 0, .26, 'gardnerp'); w.box(m + u - 1.25, m + u + 1.25, 10.25, 10.45, 0, .12, 'gardnerp')
        for u in (.72, 4.55, L - 4.55, L - .72):
            w.box(u - .5, u + .5, 2.85, 14.75, 0, .16, 'gardnerp', bottom=False); w.box(u - .62, u + .62, 2.85, 3.25, .16, .26, 'gardnerp')
            if not b.lod: [w.boss(u + d * .3, 14.1 + e * .28, .2, .22, .16, .34, 'gardnerp', 5) for d in (-1, 0, 1) for e in (0, 1)]; w.box(u - .6, u + .6, 14.6, 14.75, .16, .36, 'gardnerp')
    P = rect(x0, z0, x1, z1); wall(b.side(x0, z0, x1, z1, 's'), [-11.9, -7.95, -4., 0, 4., 7.95, 11.9], [-11.9, -7.95, 7.95, 11.9], True)
    for d in 'ew': wall(b.side(x0, z0, x1, z1, d), [-7.9, -3.95, 0, 3.95, 7.9], [-7.9, -3.95, 0, 3.95, 7.9])
    b.side(x0, z0, x1, z1, 'n').face(0, x1 - x0, 0, E, 0, 'gardner')
    b.moulding(P, E, [(0, -1.2), (.10, -1.15), (.10, -.35), (.28, -.25), (.28, 0), (.75, .12), (.88, .42), (.88, .55), (0, .75)], 'gardnerp'); b.extrude(P, E, T, 'gardnerp', None); b.top(P, 17.45, 'roofwhite')
    for w in b.walls(P):
        w.quad([(0, 17.4, -.4), (w.L, 17.4, -.4), (w.L, T, -.4), (0, T, -.4)], w.N(0, 0, -1), 'gardnerp'); w.quad([(0, T, -.4), (w.L, T, -.4), (w.L, T, 0), (0, T, 0)], (0, 1, 0), 'gardnerp'); w.dentils(0, w.L, E - .28, E - .02, .28, .42, .42, .5, 'gardnerp'); n = round(w.L / 3.9)
        if not b.lod and abs(w.n[1]) + abs(w.n[0]) and w.n[1] > -.5: [w.boss(w.L * k / n, T + .16, .26, .26, -.2, .12, 'gardnerp', 6) for k in range(n + 1)]
    q = rect(1530., -196.2, 1550., -181.6); b.frustum(q, 17.45, rect(1536.5, -190.5, 1543.5, -187.5), 20.6, 'mlhouse', 'roofwhite')       # the lantern roof
    # the portico: four Ionic columns, entablature with the name, pediment, the stairs
    w = b.side(x0, z0, x1, z1, 's'); m = w.L / 2 - .1; D = 4.5; yb = 2.3
    for u in (-4.9, -1.65, 1.65, 4.9): w.column(m + u, yb, 10.55, .46, D - .75, 'gardnerp', 14, .40); w.box(m + u - .62, m + u + .62, 10.55, 10.9, D - 1.35, D - .15, 'gardnerp'); w.box(m + u - .5, m + u + .5, yb, 10.9, 0, .2, 'gardnerp', bottom=False)
    if not b.lod: [w.oval(m + u + e * .5, 10.62, .2, .2, D - .16, D - .05, 'gardnerp', 8) for u in (-4.9, -1.65, 1.65, 4.9) for e in (-1, 1)]
    w.box(m - 5.7, m + 5.7, 10.9, 12.0, 0, D - .2, 'gardnerp', always=True); w.box(m - 6.2, m + 6.2, 12.0, 12.35, 0, D + .35, 'gardnerp', always=True)
    w.poly([(m - 6.0, 12.35), (m + 6.0, 12.35), (m, 14.35)], D - .35, 'gardnerp')
    for d in (-1, 1): a, c = (m + d * 6.3, 12.35), (m, 14.45); w.quad([(a[0], a[1], 0), (a[0], a[1], D + .4), (c[0], c[1], D + .4), (c[0], c[1], 0)], None if False else w.N(d * .32, 1, 0), 'roofwhite'); w.quad([(a[0], a[1], D + .4), (c[0], c[1], D + .4), (c[0], c[1] - .38, D + .4), (a[0] - d * 1.1, a[1], D + .4)], w.N(), 'gardnerp')
    if not b.lod: w.text('GARDNER HALL', m, 11.18, .5, D - .19, D - .15, 'gardnerdoor', 'DejaVu Serif', 'normal')
    w.box(m - 5.9, m + 5.9, -.5, yb, 0, D, 'gardnerstep', bottom=False, always=True); n = 14 if not b.lod else 3; W = 4.9
    for k in range(n): w.box(m - W, m + W, -.6, yb - (k + 1) * yb / (n + 1), D + k * 5.4 / n, D + (k + 1) * 5.4 / n, 'gardnerstep', bottom=False, sides=False, always=True)
    for u in (-5.5, 5.5): w.box(m + u - .6, m + u + .6, -.6, yb + .85, D - 1., D + 1.3, 'gardnerp', bottom=False, always=True); w.box(m + u - .3, m + u + .3, -.6, .8, D + 1.3, D + 6., 'gardnerp', bottom=False, always=True)
    # the lower side wings
    for a, c, d in ((1514.7, x0, 'w'), (x1, 1563.3, 'e')):
        R = rect(a, -198.2, c, -173.4); b.top(R, 12.0, 'roofwhite')
        for dd in ('s', d, 'n'): w = b.side(a, -198.2, c, -173.4, dd); k = max(1, round(w.L / 4.1)); rows(w, [(0, 2.7, k, 1.0, .75, .95, 0, 1, 1), (2.7, 7.2, k, 1.05, 1.4, 2.6, 0, 1, 2), (7.2, 12.6, k, 1.05, .8, 1.85, 0, 1, 2)], 'gardner', base=GG); w.box(-.1, w.L + .1, 2.55, 2.85, 0, .14, 'gardnerp'); w.box(-.3, w.L + .3, 11.4, 11.85, 0, .4, 'gardnerp', always=True)
    # the concert hall behind
    b.extrude(rect(1525., -212.8, 1553.1, -204.1), 0, 16.3, 'gardnerp', 'roofwhite'); b.extrude(rect(1525.1, -257.6, 1553.2, -212.8), 0, 21.9, 'gardner', 'roofwhite'); b.extrude(rect(1525.2, -278.3, 1553.4, -257.6), 0, 14.6, 'gardner', 'roofwhite')
    for a, c in ((1515.6, 1525.1), (1553.2, 1562.8)): b.extrude(rect(a, -267.9, c, -212.8), 0, 8.8, 'gardner', 'roofwhite')
    b.moulding(rect(1525.1, -257.6, 1553.2, -212.8), 21.3, [(0, -.3), (.3, -.1), (.3, .2), (0, .3)], 'gardnerp')
LANDMARKS = [
    dict(id='gardner_hall', name='David P. Gardner Hall', at=(1539., -220.), ground=1411.9, fn=gardner, flood=(1., .82, .6), refs=[(1508, -190, 1411.9), (1539, -160, 1411.9)], skip=[33632569], outline=[rect(1514.7, -204, 1563.3, -173), rect(1515.6, -278, 1562.8, -204)]),
    dict(id='quinney_law', name='S.J. Quinney College of Law', at=(1556., 335.), ground=1408.7, fn=law, flood=(1., .82, .6), refs=[(1508, 345, 1408.7), (1560, 372, 1409.5), (1604, 330, 1412.4)], skip=[504042652], outline=[rect(1514.8, 308, 1596.7, 327.5), rect(1543.3, 327, 1596.7, 344), rect(1538.3, 343.9, 1596.7, 361)]),
    dict(id='marriott_library', name='J. Willard Marriott Library', at=(2006., 195.), ground=1431.0, fn=marriott, flood=(1., .86, .66), refs=[(1935, 215, 1431.), (1990, 262, 1433.)], skip=[33632388], outline=[[(2023.8, 130.9), (2071.7, 202.2), (2000.2, 251.0), (1952.3, 179.7)]]),
    dict(id='social_science', name='Social and Behavioral Science Building', at=(1995., 305.), ground=1429.3, fn=social, flood=(1., .86, .66), refs=[(1955, 300, 1429.3)], skip=[33633160], outline=[[(1999.3, 342.3), (1962.9, 287.2), (1990.9, 268.5), (2027.6, 323.)]]),
]
