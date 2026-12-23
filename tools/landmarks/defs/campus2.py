# University of Utah, second part. Plans: OSM; heights: lidar; faces: Commons photographs, looked at in the browser only.
from kit import *
from campus3 import BLOCKU                                                      # brings the Campus Store's concrete along

# ---- Pioneer Memorial Theatre. "Uofu pioneermemorialtheatre.jpg" (Klubbit, public domain): the west front. The street-facts observer saw the sides: off-white boxes without windows.
mat('ptbrick', (.375, .335, .265), .88, 'brick', 1.8, grime=.35); mat('ptstone', (.36, .295, .25), .75, 'none', 2.4, course=1.1, block=2.2, joint=.01, js=.2, grime=.3); mat('ptwall', (.41, .39, .345), .85, 'plaster', 3., grime=.35)
mat('ptcopper', (.115, .165, .135), .6, 'none', 2.4, course=60., block=.62, joint=.05, js=.4, grime=.35); mat('ptletter', (.09, .07, .06), .6, 'none', 1.)
PG = dict(glass=(.42, .48, .46), mirror=.20, frame=(.52, .52, .50), fw=.08, lit=1., cool=.05, blinds=.0, room=3)
mat('ptglass', (.030, .040, .055), .3, 'none', 9.); mat('ptsteel', (.48, .485, .49), .4, 'metal', 2.4, course=.5, block=1.25, joint=.012, js=.5, grime=.1)
def foyer(b):
    """The south-west foyer (walking tour 6:20 to 7:10, looked at only): a sawtooth front of dark mirror glass under a deep white fascia, the entrance under a curved canopy of brushed panels."""
    C = [(1576.8, 167.3), (1576.8, 172.6), (1580.7, 172.6), (1580.7, 176.), (1584.2, 176.), (1584.2, 180.), (1587.7, 180.), (1587.7, 183.7), (1593.2, 183.7)]; GP = dict(glass=(.20, .28, .42), mirror=.42, frame=(.50, .50, .49), fw=.09, room=2, lit=.8, cool=.1, blinds=0.)
    for p, q in zip(C, C[1:]):
        w = Wall(b, q, p); L = w.L; w.face(0, L, .25, 7.4, .03, 'ptglass', Pat(L, 7.15, .12, L - .12, .02, 7.1, .08, 0, 2, 6, **GP), 1, 1); w.box(-.12, L + .12, 7.4, 8.8, 0, .22, 'white', always=True)
        if not b.lod: w.box(-.1, .1, 0, 7.4, 0, .16, 'white', top=0, bottom=False)
    x0, x1, z0, z1 = 1569.5, 1576.8, 167.3, 171.6; b.extrude(rect(x0, z0, x1, z1), 0, 4.6, 'ptbrick', 'roofwhite'); s = b.side(x0, z0, x1, z1, 's'); s.face(2.2, 6.6, .5, 2.95, -.0 + .02, 'ptglass', Pat(1.1, 2.45, .04, None, .06, None, .1, 0, 1, 1, **{**GP, 'frame': (.36, .36, .35)}), 4, 1); s.face(.4, 1.5, .9, 3.2, .02, 'ptglass', Pat(1.1, 2.3, .04, None, .04, None, .1, 0, 1, 3, **GP), 1, 1)
    # the canopy in stepped tiers on two round columns
    for k, (y0, y1, g) in enumerate(((3.0, 3.3, -.22), (3.3, 3.95, 0.), (3.95, 4.2, -.22)) if not b.lod else ((3.0, 4.1, 0.),)):
        A = [(1576.7, 171.4), (1569.4 - g, 171.4), (1569.0 - g, 173.2), (1569.7 - g * .7, 174.8 + g * .7), (1571.0, 175.5 + g), (1575.4, 175.5 + g), (1576.4 + g, 175.0 + g), (1576.7, 174.2)]; b.extrude(A, y0, y1, 'ptsteel', 'ptsteel'); 
        if k == 0: b.top(A, y0, 'white', down=True, ao=.8)
    f = Wall(b, (1575.4, 175.5), (1571.0, 175.5))
    if not b.lod: f.text('ROY W. & ELIZABETH E. SIMMONS', 2.2, 3.68, .15, .01, .05, 'ptletter', 'DejaVu Serif', 'normal'); f.text('PIONEER MEMORIAL THEATRE', 2.2, 3.39, .21, .01, .05, 'ptletter', 'DejaVu Serif', 'normal'); b.top(circle(1572.2, 173.4, .12, 8), 2.98, 'lampglow', down=True); b.top(circle(1574.8, 173.4, .12, 8), 2.98, 'lampglow', down=True)
    for x in (1570.6, 1575.6): b.lathe(x, 174.4, [(.16, -.3), (.16, 3.)], 'ptsteel', 12 if not b.lod else 5)
    for k in range(4 if not b.lod else 1): b.extrude(rect(1569.3, 171.4, 1576.4, 176.2 + .38 * k), -.8, .5 - .14 * (k + 1) + .14, 'csconc' if 'csconc' in MAT else 'slab', 'csconc' if 'csconc' in MAT else 'slab')
    if not b.lod:
        for x in (1569.5, 1572.9, 1576.2): b.bar((x, 1.35, 175.6), (x, .85, 177.4), .025, 'white'); b.bar((x, .4, 175.6), (x, 1.35, 175.6), .025, 'white'); b.bar((x, -.3, 177.4), (x, .85, 177.4), .025, 'white')
        v = b.side(x0, z0, x1, z1, 'w'); v.box(1.2, 3., 1.2, 3., 0, .06, 'machine'); v.text('P', 2.1, 1.5, 1.2, .06, .1, 'white', 'DejaVu Serif', 'bold')
def pioneer(b):
    b.m = 'ptwall'; b.small = .7; x0, x1, z0, z1 = 1563.0, 1568.6, 141.5, 160.6; b.floodf = lambda x, y, z, n: .25 * max(0, 1 - y / 16) if x < 1570 else .02
    b.extrude(rect(x1 - .4, z0, 1598.4, z1), 0, 15.8, 'ptwall', 'roofwhite', skip=(3,)); w = b.side(x1 - .4, z0, 1598.4, z1, 'w'); w.face(0, w.L, 9., 15.8, 0, 'ptbrick'); w.box(0, w.L, 15.3, 15.8, 0, .10, 'ptstone'); w.dentils(0, w.L, 14.95, 15.2, 0, .08, .42, .5, 'ptstone')
    b.extrude(rect(1598.4, 135.6, 1614.2, 168.), 0, 21.8, 'ptwall', 'roofwhite'); b.extrude(rect(1603.4, 146.5, 1609.2, 156.5), 21.8, 23.5, 'ptwall', 'roofwhite')
    w = b.side(x0, z0, x1, z1, 'w'); L = w.L; m = L / 2; a = 5.35
    w.face(0, m - a, 0, 7.5, 0, 'ptbrick'); w.face(m + a, L, 0, 7.5, 0, 'ptbrick'); w.box(-.05, m - a - .9, 0, .55, 0, .12, 'ptstone', bottom=False); w.box(m + a + .9, L + .05, 0, .55, 0, .12, 'ptstone', bottom=False)
    for u in (.45, m - a - .45, m + a + .45, L - .45): w.box(u - .45, u + .45, 0, 7.5, 0, .14, 'ptstone', bottom=False, always=True)
    w.box(m - a, m + a, 7.3, 7.5, -1.2, 0, 'ptstone'); d = 1.15; e = 2 * a
    for i in range(3): c0, c1 = m - a + i * e / 3 + (.5 if i else 0), m - a + (i + 1) * e / 3 - (.5 if i < 2 else 0); w.face(c0, c1, 0, 7.4, -d, 'ptstone', Pat(c1 - c0, 7.4, .02, None, .05, 7.35, .06, 0, 2, 4, **PG))
    for u, k in ((m - a, 1), (m + a, -1)): w.quad([(u, 0, -d), (u, 0, 0), (u, 7.4, 0), (u, 7.4, -d)], w.N(k, 0, 0), 'ptstone', None, None, .75)
    for i in (1, 2):
        u = m - a + i * e / 3; w.box(u - .5, u + .5, 0, 7.4, -d - .1, -d + .02, 'ptstone'); w.column(u, 0, 7.2, .52, -.35, 'ptstone', 16, .44)
    w.box(-.05, L + .05, 7.5, 9.1, -1.2, .05, 'ptstone', always=True, bottom=False); w.box(-.25, L + .25, 9.1, 9.75, -1., .45, 'ptstone', always=True)
    if not b.lod:
        for k in range(15): u = L * (k + .5) / 15; w.disc(u, 8.72, .26, .05, .09, 'ptstone', 12); w.box(u + .5, u + .72, 8.4, 9.05, .05, .10, 'ptstone')
        w.text('ROY W. & ELIZABETH E. SIMMONS PIONEER MEMORIAL THEATRE', m, 7.72, .36, .05, .08, 'ptletter', 'DejaVu Serif', 'normal')
    n0, n1 = (x0 - .4, z0 - .2), (x0 - .4, z1 + .2)                             # the hipped copper roof between front and hall
    b.quad([(n0[0], 9.75, n0[1]), (n1[0], 9.75, n1[1]), (x1, 12.2, z1 - 4.2), (x1, 12.2, z0 + 4.2)], None, 'ptcopper', None, [(0, 0), (19.5, 0), (15.3, 6.5), (4.2, 6.5)])
    b.tri([(n0[0], 9.75, n0[1]), (x1, 12.2, z0 + 4.2), (x1, 9.75, z0 - .2)], None, 'ptcopper', [(0, 0), (4, 4), (6, 0)]); b.tri([(n1[0], 9.75, n1[1]), (x1, 9.75, z1 + .2), (x1, 12.2, z1 - 4.2)], None, 'ptcopper', [(0, 0), (6, 0), (4, 4)])
    for dd in 'ns': v = b.side(x0, z0, x1, z1, dd); v.face(0, v.L, 0, 9.1, 0, 'ptbrick')
    for k in range(4): b.box(x0 - 1.2 - .45 * k, -.5, (z0 + z1) / 2, 2.4, .5 - .16 * k, 24., 'ptstone')
    gl = Pat(1.55, 9., .02, 1.53, .3, 8.4, .06, 0, 1, 4, **PG)                  # the foyers to the left and right: glass with white bars
    for za, zb, dd, h in ((135.6, 141.5, 'n', 9.7), (160.6, 167.3, 's', 10.4)):
        for q in ('w', dd): v = b.side(1563.2, za, 1576.8 if dd == 's' else 1581.2, zb, q); v.face(0, v.L, 0, 9., 0, 'ptstone', gl); v.face(0, v.L, 9., h, 0, 'ptstone')
        b.top(rect(1563.2, za, 1576.8 if dd == 's' else 1581.2, zb), h, 'roofwhite')
    b.extrude(rect(1581.2, 137.8, 1598.4, 141.5), 0, 7.4, 'ptwall', 'roofwhite'); b.extrude(rect(1614.2, 141.7, 1620.5, 162.6), 0, 6., 'ptwall', 'roofwhite')
    b.extrude([(1576.8, 160.6), (1598.4, 160.6), (1598.4, 168.), (1593.2, 168.), (1593.2, 183.7), (1587.7, 183.7), (1587.7, 180.), (1584.2, 180.), (1584.2, 176.), (1580.7, 176.), (1580.7, 172.6), (1576.8, 172.6)], 0, 8.7, 'ptwall', 'roofwhite'); b.extrude(rect(1583., 163., 1593., 172.), 8.7, 11., 'ptwall', 'roofwhite'); foyer(b); b.extrude(rect(1593.2, 168., 1623.2, 182.8), 0, 7.9, 'ptwall', 'roofwhite'); b.extrude(rect(1615.5, 163., 1623.2, 178.), 7.9, 9.9, 'ptwall', 'roof')

# ---- Joseph F. Merrill Engineering Building. "Merrill Engineering Building, University of Utah.jpg" (Ccoleman-soc, CC BY-SA 4.0), "... - DSC02417.JPG" (Daderot, CC0)
mat('meconc', (.34, .325, .285), .85, 'concrete', 3., grime=.4); mat('mepanel', (.50, .485, .45), .75, 'concrete', 3., grime=.25); mat('mewhite', (.52, .53, .53), .45, 'none', 9., grime=.12)
def merrill(b):
    b.m = 'meconc'; b.small = .6; b.floodf = lambda x, y, z, n: .05 if y < 4 else 0.; x0, x1, z0, z1 = 1955.7, 2065.0, -516.6, -449.0; P = rect(x0, z0, x1, z1); Y, T = 3.75, 10.9
    G = Pat(1.92, (T - Y) / 2, .06, 1.86, .06, (T - Y) / 2 - .04, .06, 0, 1, 2, fw=.05, frame=(.05, .055, .06), glass=(.30, .34, .37), mirror=.12, lit=.35, cool=.6, blinds=.35)
    for w in b.walls(P):
        n = 57 if w.L > 80 else 36; c = w.L / n; w.face(0, w.L, Y, T, 0, 'mewhite', G, n, 2); k3 = n // 3; e = w.L / k3
        w.face(0, w.L, -.2, 3.3, -.35, 'mepanel'); w.face(0, w.L, 2.72, 3.2, -.33, 'dark', Pat(e / 3, .48, .03, None, .03, .45, .04, 0, 1, 1, glass=(.3, .34, .37), mirror=.14, fw=.03, lit=.5, cool=.6)); w.box(0, w.L, 3.25, Y, -.35, .12, 'meconc', always=True)
        for k in range(k3 + 1): u = min(max(k * e, .2), w.L - .2); w.box(u - .2, u + .2, -.2, 3.3, -.35, .05, 'meconc', bottom=False)
        if not b.lod:
            for k in range(n + 1): u = min(max(k * c, .05), w.L - .05); w.box(u - .05, u + .05, Y, T, 0, .16, 'mewhite', 0, bottom=False)
        w.box(-.05, w.L + .05, T - .18, T, 0, .2, 'mewhite'); w.box(-.02, w.L + .02, (Y + T) / 2 - .06, (Y + T) / 2 + .06, 0, .1, 'mewhite')
    b.top(P, T, 'roof')
    for a, c in ((1972.8, 1990.3), (2031.4, 2048.8)): b.extrude(rect(a, -513.8, c, -452.3), T, 13.9, 'mewhite', 'roofwhite')
    w = b.side(x0, z0, x1, z1, 's'); u = w.L * .62; w.box(u - 4.6, u + 4.6, 3.2, 3.45, 0, 3.2, 'meconc', always=True); w.face(u - 2.7, u + 2.7, 0, 3.1, -.3, 'mewhite', Pat(1.35, 3.1, .02, None, .02, None, .05, 0, 1, 2, fw=.07, frame=(.5, .5, .48), glass=(.45, .5, .5), mirror=.14, room=3, lit=1., cool=.3))

# ---- Warnock Engineering Building. "Uofu warnockfront.jpg", "Uofu warnockside.jpg" (Klubbit, public domain), "Warnock Engineering Building.jpg" (Nathan Weston, CC BY-SA 3.0); campus drone tour (CampusMania).
#      The south part of the west side is unseen and repeats the east side.
mat('webbrick', (.136, .066, .050), .9, 'brick', 1.8, grime=.35); mat('webtrim', (.38, .375, .355), .6, 'none', 3., grime=.2); mat('webpanel', (.40, .40, .385), .55, 'none', 3., course=1.4, block=1.9, joint=.025, js=.4, grime=.15); mat('weblouv', (.42, .43, .43), .4, 'metal', 3., course=.32, block=30., joint=.05, js=.6, grime=.1); mat('webslot', (.055, .055, .055), .5, 'metal', 3., course=.9, block=9., joint=.04, js=.4)
def warnock(b):
    b.m = 'webbrick'; b.small = .7; b.floodf = lambda x, y, z, n: .03; x0, x1, z0, z1 = 2096.1, 2121.4, -421.6, -353.8; B, T = 7.6, 18.9; F = (T - B) / 3
    K = dict(frame=(.33, .33, .32), fw=.05, glass=(.28, .40, .50), mirror=.38, lit=.35, cool=.5, blinds=.1); G = Pat(1.75, F, .02, 1.73, .02, F - .02, .05, 0, 1, 3, **K); W = lambda ww, h, a, c, H=B / 2: Pat(c, H, (c - ww) / 2, (c + ww) / 2, a, a + h, .16, 0, 2, 1, **{**K, 'fw': .07, 'frame': (.36, .355, .335), 'mirror': .22})
    def low(w, u0, u1): c = (u1 - u0) / max(1, round((u1 - u0) / 4.6)); w.face(u0, u1, 0, B / 2, 0, 'webbrick', W(3.0, 2.4, 1.2, c)); w.face(u0, u1, B / 2, B - .35, 0, 'webbrick', W(3.0, 1.7, 1.35, c, B / 2 - .35)); w.box(u0 - .03, u1 + .03, B - .35, B, 0, .16, 'webtrim', always=True)
    def high(w, u0, u1): w.face(u0, u1, B, T, .05, 'webtrim', G, None, 3); w.box(u0, u1, T, T + .25, -.3, .15, 'webtrim', always=True)
    e = b.side(x0, z0, x1, z1, 'e'); a0, a1 = 37.2, 43.0                        # u from the south
    for w, cuts in ((e, ((0, a0), (a1, e.L))), (b.side(x0, z0, x1, z1, 'w'), ((0, 14.6), (39.5, e.L)))):
        for u0, u1 in cuts: low(w, u0, u1); high(w, u0, u1)
    w = b.side(x0, z0, x1, z1, 'w'); high(w, 14.6, 39.5); w.face(14.6, 39.5, 0, B, 0, 'webbrick')
    for d in 'ns':
        w = b.side(x0, z0, x1, z1, d); L = w.L; low(w, L - 7.8, L); high(w, L - 7.8, L); w.face(L - 9.8, L - 7.8, 0, T, -.8, 'webslot', Pat(2., T / 25, .1, 1.9, .05, T / 25 - .05, .05, glass=(.2, .24, .26), mirror=.2, fw=.03, lit=.2)); c = (L - 9.8) / 2
        w.face(0, L - 9.8, 0, B / 2 + .4, 0, 'webbrick', W(4.6, 2.4, 1.0, c, B / 2 + .4)); w.face(0, L - 9.8, B / 2 + .4, T, 0, 'webbrick', Pat(c, T - B / 2 - .4, (c - 4.6) / 2, (c + 4.6) / 2, .8, T - B / 2 - 2.6, .18, 0, 3, 8, **{**K, 'fw': .07, 'room': 0}), 2, 1); w.box(0, L - 9.8, T - .3, T + .3, -.3, .12, 'webtrim', always=True)
    # the entrance (campus drone tour, 9:05 to 9:26): a taller volume of glass set back behind the front, a two-storey porch with a canopy, a brick panel with the name and a white pier
    e.face(a0, a1, B - .4, T, -1.4, 'webtrim', Pat(1.75, 4.6, .02, 1.73, .02, None, .05, 0, 1, 3, **K), None, 3)
    for u, k in ((a0, 1), (a1, -1)): e.quad([(u, 0, -1.4), (u, 0, 0), (u, T + .25, 0), (u, T + .25, -1.4)], e.N(k, 0, 0), 'webtrim', None, None, .8)
    p0, p1, D = a0 - .5, 48.7, 4.0; m = a1 + .5; f = {**K, 'room': 3, 'lit': 1.}
    e.box(p0, p1, 7.35, 8.1, -1.4, D + .1, 'webtrim', 'roofwhite', always=True); e.box(p1 - 1.1, p1, 0, 7.35, 0, D + .1, 'webtrim', bottom=False, always=True)
    e.face(p0 + .3, m, 0, 7.35, D - .6, 'webtrim', Pat((m - p0 - .3) / 4, 3.67, .03, None, .03, None, .05, 0, 1, 2, **f), 4, 2); e.quad([(p0 + .3, 0, 0), (p0 + .3, 0, D - .6), (p0 + .3, 7.35, D - .6), (p0 + .3, 7.35, 0)], e.N(-1, 0, 0), 'webtrim', Pat(1.133, 3.675, .03, None, .03, None, .05, 0, 1, 2, **f), [(0, 0), (3.4, 0), (3.4, 7.35), (0, 7.35)])
    e.box(p0 - .1, m, 3.3, 4.1, D - .6, D + 2.3, 'webtrim', always=True)
    e.face(m, p1 - 1.1, 0, 5.5, D - .6, 'webbrick'); e.face(m, p1 - 1.1, 5.5, 7.35, D - .6, 'webtrim', Pat(1.2, 1.9, .03, None, .03, None, .05, 0, 1, 1, **f))
    if not b.lod: c = (m + p1 - 1.1) / 2 - .1; e.text('JOHN & MARVA WARNOCK', c, 2.38, .165, D - .59, D - .54, 'machine', 'DejaVu Serif', 'normal'); e.text('ENGINEERING BUILDING', c, 2.12, .165, D - .59, D - .54, 'machine', 'DejaVu Serif', 'normal'); e.text('WEB', p0 + 1.4, 2.8, .16, D - .59, D - .58, 'webtrim')   # as in the drone tour, 9:26: right of the doors at head height, clear of the canopy
    b.top(rect(x0, z0, x1, z1), T - .1, 'roofwhite'); b.extrude(rect(2103.2, -408., 2115.2, -356.4), T - .1, 23.5, 'weblouv', 'roofwhite'); q = rect(2115.2, z1 - 50., 2120., z1 - a0); b.extrude(q, T - .1, 22.2, 'webtrim', 'roofwhite', Pat(1.75, 3.4, .02, 1.73, .02, 3.38, .05, 0, 1, 2, **K), 1)
    b.extrude(rect(2083.3, -407., x0, -382.2), 0, 9.1, 'webpanel', 'roof', Pat(3.1, 4.55, .1, 3.0, .6, 3.9, .1, 0, 2, 2, **K), 2)

# ---- A. Ray Olpin University Union. South front: "Student Union, University of Utah - IMG 1821.JPG" (Daderot, public domain), "University Union building.jpg" (Pegiko, CC BY-SA 4.0).
#      All round: campus drone tour (CampusMania), 14:38 to 15:16: the north side with the UNION tower, stairs and terraces, the south-east wing with its glass park side, blind street side and south end.
#      Unseen, therefore plain: the east side of the north-east wing and its north end; the west end shows only its glazed top storey under the roof slab.
mat('unbrick', (.158, .094, .073), .9, 'brick', 1.8, grime=.3, alt=(.134, .079, .062), var=.3); mat('unwhite', (.53, .53, .51), .55, 'none', 9., grime=.2); mat('unmesh', (.215, .085, .070), .6, 'none', 9., grime=.1); mat('ungrey', (.33, .32, .31), .6, 'none', 9., grime=.2)
mat('unred', (.23, .040, .050), .5, 'none', 9.); mat('unbronze', (.030, .026, .022), .5, 'none', 9.); mat('unsand', (.170, .088, .070), .85, 'plaster', 2.4, course=.45, block=.9, joint=.02, js=.4, grime=.3); mat('undark', (.045, .042, .042), .5, 'metal', 3.)
UG = dict(frame=(.52, .52, .50), glass=(.36, .42, .44), mirror=.20, lit=.6, cool=.25, blinds=.1); UB = {**UG, 'frame': (.05, .05, .05)}
def union(b):
    b.m = 'unbrick'; b.small = .6; b.floodf = lambda x, y, z, n: .5 if n[2] < -.9 and z < -112 and 1962 < x < 1968 else .04; x0, x1, z0, z1 = 1949.4, 2049.5, -106., -74.4; H, E1 = 15.2, 14.1
    band = lambda w, u0, u1, y, h, o=0., c=1.3, G=UG: w.face(u0, u1, y, y + h, o, 'unwhite', Pat(c, h, .03, c - .03, .04, h - .04, .08, 0, 1, 2, fw=.06, **G))
    big = lambda w, u0, u1, y0, y1, o=.03: w.face(u0, u1, y0, y1, o, 'unwhite', Pat(1.25, (y1 - y0) / 3, .03, 1.22, .03, None, .07, 0, 1, 1, fw=.05, **{**UG, 'lit': .8}), None, 3)
    grid = lambda w, u0, u1, y0, y1, o=.02: w.face(u0, u1, y0, y1, o, 'undark', Pat(1.13, .96, .03, 1.10, .03, .93, .08, 0, 1, 1, fw=.04, **{**UB, 'room': 2}))
    # ---- the south front, the brick piers at its ends
    w = b.side(x0, z0, x1 - 3.2, z1, 's'); L = w.L; a = 8.6; e = L - 13.
    w.face(0, a, 0, H, 0, 'unbrick'); w.face(e, L, 0, H, 0, 'unbrick'); w.face(a, e, 10.5, 11.8, 0, 'unbrick'); band(w, a, e, 11.8, 2.75, -.06, 1.3, UB); grid(w, a, e, 3.75, 10.5, -.06)
    w.box(a, e, 3.3, 3.75, -.06, .12, 'unwhite'); w.face(a, e, 0, 3.3, -.06, 'unwhite', Pat(1.13, 3.3, .03, 1.10, .03, 3.25, .06, 0, 1, 2, fw=.05, **{**UG, 'room': 3, 'lit': 1.})); w.box(-.3, e + .8, 14.7, 15.4, -.5, .75, 'unwhite', always=True)
    c0, c1 = 1977.3 - x0, 2019.6 - x0; D = 4.7; g = Pat(1.13, 5.2, .04, 1.09, .04, 5.16, .03, 0, 1, 4, fw=.05, **{**UG, 'room': 2, 'lit': .9, 'mirror': .28})
    q = [(c0, 1.95, D), (c1, 1.95, D), (c1, 3.7, 0), (c0, 3.7, 0)]; ln = math.hypot(D, 1.75); n = round((c1 - c0) / 1.13); w.quad(q, w.N(0, D, 1.75), 'unwhite', like(g, (c1 - c0) / n, ln), [(0, 0), (c1 - c0, 0), (c1 - c0, ln), (0, ln)])
    w.face(c0, c1, 0, 1.95, D, 'unwhite', Pat(.75, 1.95, .03, .72, .04, 1.9, .04, 0, 1, 1, fw=.05, **{**UG, 'room': 3, 'lit': 1.}))
    for u, k in ((c0, -1), (c1, 1)): w.s.fan([w.p(u, 0, 0), w.p(u, 0, D), w.p(u, 1.95, D), w.p(u, 3.7, 0)], [(0, 1, 2), (0, 2, 3)], w.N(k, 0, 0), 'unwhite')
    w.box(c1 + 3., e + .5, 3.1, 3.4, 0, 3.4, 'meconc', always=True); w.face(c1 + 3., e + .5, 3.4, 4.4, 3.35, 'dark') if not b.lod else 0
    if not b.lod:                                                              # the round sign on the eastern pier: twelve bars and a star in the middle
        m, v = 2039.8 - x0, 14.6
        for k in range(12):
            t = k * math.pi / 6; c, i = math.cos(t), math.sin(t); r0, r1, h = .95, 1.55, .11; w.quad([(m + c * r0 + i * h, v + i * r0 - c * h, .06), (m + c * r1 + i * h, v + i * r1 - c * h, .06), (m + c * r1 - i * h, v + i * r1 + c * h, .06), (m + c * r0 - i * h, v + i * r0 + c * h, .06)], w.N(), 'unwhite')
        for k in range(4): t = k * math.pi / 4; c, i = math.cos(t), math.sin(t); w.quad([(m - c * .6 + i * .05, v - i * .6 - c * .05, .06), (m + c * .6 + i * .05, v + i * .6 - c * .05, .06), (m + c * .6 - i * .05, v + i * .6 + c * .05, .06), (m - c * .6 - i * .05, v - i * .6 + c * .05, .06)], w.N(), 'unwhite')
    # ---- the north side; U(x) turns a city x into u
    w = b.wall((1929., z0), (x1, z0)); U = lambda x: x1 - x; u1 = U(1978.2); F = 3.9
    w.face(0, U(2010.), 0, F, 0, 'unbrick'); w.face(0, u1, F, E1, 0, 'unbrick'); w.face(U(2010.), u1, 0, F, 0, 'unbrick'); w.box(0, u1, E1 - .05, E1 + .15, -.3, .06, 'ungrey', always=True)
    for xa, xb in ((2032.2, 2026.), (2018.2, 2007.), (1995.6, 1985.6), (1978.6, 1968.6)): big(w, U(xa), U(xb), 4.3, 9.6)
    for xa, xb in ((2026., 2018.2), (1985.6, 1978.6)):                         # the pierced screens between the windows
        w.face(U(xa), U(xb), 7.9, 9.6, .03, 'undark')
        if not b.lod:
            for k in range(7): v = 7.95 + k * .27; w.box(U(xa), U(xb), v, v + .07, .03, .12, 'unwhite', bottom=False)
            n = round((xa - xb) / .5)
            for k in range(n + 1): u = U(xa) + k * (xa - xb) / n; w.box(u - .035, u + .035, 7.95, 9.6, .03, .11, 'unwhite', bottom=False)
    for x in (2027.3, 1987.2, 1976.): w.face(U(x) - .9, U(x) + .9, F, F + 2.5, .09, 'unwhite', Pat(.9, 2.5, .04, None, .1, None, .04, 0, 1, 2, fw=.07, **{**UG, 'room': 3, 'lit': 1.}))
    for xa, xb in ((2027., 2016.), (1992., 1984.)): w.face(U(xa), U(xb), .2, 3.3, .03, 'undark')
    for xa, xb in ((2033., 2011.), (1993.5, 1973.)):                           # terraces before the windows, on posts, with rails
        w.box(U(xa), U(xb), F - .35, F, 0, 2.3, 'csconc', always=True)
        if not b.lod:
            for k in range(round((xa - xb) / 4.) + 1): u = U(xa) + .3 + k * (xa - xb - .6) / round((xa - xb) / 4.); w.box(u - .14, u + .14, 0, F - .35, 1.8, 2.1, 'csconc', bottom=False)
            for v in (.35, .7, 1.05): b.bar(w.p(U(xa), F + v, 2.25), w.p(U(xb), F + v, 2.25), .025, 'ungrey')
            for k in range(round((xa - xb) / 1.9) + 1): u = U(xa) + k * (xa - xb) / round((xa - xb) / 1.9); b.bar(w.p(u, F, 2.25), w.p(u, F + 1.05, 2.25), .025, 'ungrey')
    def stair(xa, xb, za, zb, ya, yb, n):                                      # straight flight down to the north
        for k in range(n):
            y = ya + (yb - ya) * (k + 1) / n; p, r = za + (zb - za) * k / n, za + (zb - za) * (k + 1) / n; b.quad([(xa, y, p), (xb, y, p), (xb, y, r), (xa, y, r)], (0, 1, 0), 'csconc'); b.quad([(xa, y - .17, r), (xb, y - .17, r), (xb, y, r), (xa, y, r)], (0, 0, -1), 'csconc')
        for x, e in ((xa, -1), (xb, 1)):
            b.quad([(x, ya - .45, za), (x, yb - .45, zb), (x, yb + .1, zb), (x, ya + .1, za)], (e, 0, 0), 'csconc')
            for v in (.5, .95): b.bar((x, ya + v, za), (x, yb + v, zb), .025, 'ungrey')
        b.quad([(xa, ya - .45, za), (xb, ya - .45, za), (xb, yb - .45, zb), (xa, yb - .45, zb)], (0, -1, 0), 'csconc', None, None, .5)
    if not b.lod:
        stair(2030.6, 2033., -108.3, -114.6, F, .6, 18); stair(1973.6, 1976.4, -108.3, -113.6, F, 1.35, 15); n0 = len(b.P)
        b.lathe(1976., -115.6, [(2.3, .95), (2.3, 1.35), (0, 1.35)], 'csconc', 16); b.lathe(1976., -115.6, [(1.3, -1.), (1.3, .95)], 'csconc', 12); b.free.append((n0, len(b.P)))
        for k in range(12): t0, t1 = (-math.pi * .9 + math.pi * 1.35 * k / 12, -math.pi * .9 + math.pi * 1.35 * (k + 1) / 12); b.bar((1976 + 2.25 * math.cos(t0), 2.35, -115.6 + 2.25 * math.sin(t0)), (1976 + 2.25 * math.cos(t1), 2.35, -115.6 + 2.25 * math.sin(t1)), .025, 'ungrey'); b.bar((1976 + 2.25 * math.cos(t0), 1.35, -115.6 + 2.25 * math.sin(t0)), (1976 + 2.25 * math.cos(t0), 2.35, -115.6 + 2.25 * math.sin(t0)), .025, 'ungrey')
        for k in range(8): b.box(1979.0 + .28 * k, -1., -115.2, .3, 2.1 - .24 * k, 2.2, 'csconc')
    # west of the break: a glazed top storey set back under the roof slab, a white-framed bay with the web address over the loading dock
    u2 = w.L; w.face(u1, u2, 10.9, 12.1, 0, 'unbrick'); w.face(u1, u2, 12.1, 14.5, -.9, 'undark', Pat(1.55, 2.4, .03, None, .03, None, .05, 0, 1, 1, fw=.05, **UB)); w.quad([(u1, 12.1, -.9), (u2, 12.1, -.9), (u2, 12.1, 0), (u1, 12.1, 0)], (0, 1, 0), 'ungrey'); w.quad([(u1, 0, -.9), (u1, 0, 0), (u1, E1, 0), (u1, E1, -.9)], w.N(1, 0, 0), 'unbrick')
    p0, p1, d1 = U(1961.6), U(1943.), U(1935.5)
    w.face(u1, p0, 0, 10.9, 0, 'unbrick'); w.face(d1, u2, 0, 10.9, 0, 'unbrick'); w.face(p1, d1, 3.7, 10.9, 0, 'unbrick'); w.face(p0, p1, 3.7, 4.1, 0, 'unbrick'); w.face(p0, d1, 0, 3.7, -3.5, 'undark', Pat(4.4, 3.7, .3, 4.1, 0, 3.2, .1, 0, 1, 5, fw=.03, frame=(.09, .09, .09), glass=(.1, .1, .1), mirror=.05, lit=0.)); w.quad([(p0, 3.7, -3.5), (d1, 3.7, -3.5), (d1, 3.7, 0), (p0, 3.7, 0)], (0, -1, 0), 'csconc', None, None, .5)
    for u, k in ((p0, 1), (d1, -1)): w.quad([(u, 0, -3.5), (u, 0, 0), (u, 3.7, 0), (u, 3.7, -3.5)], w.N(k, 0, 0), 'unbrick', None, None, .6)
    w.face(p0, p1, 4.1, 10.9, .02, 'unwhite'); w.face(p0 + .25, p1 - .25, 7.75, 10.65, .04, 'unwhite', Pat(1.5, 1.45, .03, None, .03, None, .06, 0, 1, 1, fw=.05, **{**UG, 'glass': (.5, .55, .55)}), None, 2); w.face(p0 + .25, p1 - .25, 4.35, 7.45, .04, 'unred')
    w.text('UNION.UTAH.EDU', (p0 + p1) / 2 + .3, 5.35, 1.15, .05, .09, 'unwhite'); big(w, U(1941.), U(1939.4), 4.6, 10.2)
    # the tower: brick-red panels in a pale grid, the letters one under the other
    for k, v in enumerate(b.walls(rect(1962.5, -116.2, 1967.5, -107.4))):
        N = v.n[1] < -.9; M = 'unmesh' if N else 'ungrey'
        if v.n[1] > .9: v.face(0, v.L, H, 15.4, 0, 'ungrey'); continue
        v.face(0, v.L, 0, 15.0, 0, M)
        if not b.lod:
            for i in range(13): y = .15 + i * 1.22; v.box(0, v.L, y - .035, y + .035, 0, .05, 'unwhite', 0, bottom=False)
            n = 4 if N else 7
            for i in range(1, n): u = i * v.L / n; v.box(u - .035, u + .035, 0, 15., 0, .05, 'unwhite', 0, bottom=False)
            v.box(0, .22, 0, 15., 0, .07, 'unwhite', 0, bottom=False); v.box(v.L - .22, v.L, 0, 15., 0, .07, 'unwhite', 0, bottom=False)
        if N: [v.text(c, v.L / 2, 11.35 - 2.55 * i, 2.1, .06, .12, 'unwhite') for i, c in enumerate('UNION')]
    b.extrude(rect(1962.35, -116.35, 1967.65, -107.4), 15., 15.3, 'unwhite', 'roofwhite')
    # ---- the west end and its short south side; the roof slab; the penthouses
    W = [(1929., z0), (1929., -83.2), (x0, -83.2), (x0, z1)]
    for p, r in zip(W[:-1], W[1:]):
        v = b.wall(r, p); v.face(0, v.L, 0, 11.6 if v.n[0] < -.9 and v.L > 15 or v.n[1] > .9 else H, 0, 'unbrick')
        if v.n[1] > .9 or v.L > 15: v.face(0, v.L, 11.6, 14.5, -.3, 'undark', Pat(1.55, 2.9, .03, None, .03, None, .05, 0, 1, 1, fw=.05, **UB)); v.quad([(0, 11.6, -.3), (v.L, 11.6, -.3), (v.L, 11.6, 0), (0, 11.6, 0)], (0, 1, 0), 'ungrey')
        if v.n[1] > .9: big(v, 3., 9.5, 5.6, 9.2); big(v, 3., 12., -2.4, .6)
    S = [(1927.4, -107.3), (1978.2, -107.0), (1978.2, -85.), (x1 - 3.2, -85.), (x1 - 3.2, z1), (x0, z1), (x0, -81.7), (1927.4, -81.7)]; b.extrude(S, 14.5, H, 'unwhite', 'roofwhite'); b.top(S, 14.5, 'unwhite', down=True, ao=.6)
    b.top(rect(1978., z0, x1, -84.9), E1, 'roofwhite'); v = b.side(x0, z0, x1, -84.9, 'e'); v.face(0, v.L, 0, E1, 0, 'unbrick'); b.extrude(rect(1931., -104.3, 1950., -84.6), H, 16.45, 'unwhite', 'roofwhite'); b.extrude(rect(1951., -97.4, 1961., -80.5), H, 19.1, 'unwhite', 'roofwhite'); b.extrude(rect(1950.2, -80.5, 1961., z1 - .3), H, 18.3, 'unbrick', 'roofwhite'); b.extrude(rect(2033.2, -80.6, x1 - 3.2, z1 + .02), H - 1.2, 18.8, 'unbrick', 'roofwhite'); b.extrude(rect(2032., -95., 2046.5, -82.), E1, 17.2, 'machine', 'roof')
    # ---- the north-east wing: a window band and two garage doors to the car park
    A = [(2037.6, z0), (2037.6, -132.1), (2052.1, -132.1), (2052.1, -142.1), (2064.5, -142.1), (2064.6, -92.2), (x1, -92.2), (x1, z0)]
    for w in b.walls(A):
        w.face(0, w.L, 0, 9.8, 0, 'unbrick'); w.box(-.05, w.L + .05, 9.45, 9.9, -.2, .12, 'unwhite', always=True)
        if w.n[0] < -.9 and w.L > 20:
            band(w, 5., w.L - 2.4, 5.9, 2.1, .03, 1.45)
            for u in (9.5, 16.5): w.face(u - 1.9, u + 1.9, .8, 3.9, .03, 'ungrey', Pat(3.8, .62, 0, 0, 0, 0, .01, top=.03))
    b.top(A, 9.85, 'roofwhite')
    # ---- the south-east wing: glass to the park, brick to the street and at the end, where a stair window stands over a door
    C = [(x1, -92.2), (2064.6, -92.2), (2064.8, -86.), (2069.1, -77.7), (2067.3, -76.7), (2093.1, -32.1), (2060., -12.8), (2052.6, -19.9), (2066.6, -34.4), (2042.9, -75.4), (x1, -75.4)]
    for w in b.walls(C):
        L = w.L; park = w.n[0] < -.6 and L > 9 or (w.n[1] > .5 and w.n[0] < -.5)
        if park:
            w.face(0, L, 11.5, 12.4, 0, 'unbrick'); grid(w, .3, L - .3, 4.6, 11.5, 0); w.face(0, .3, 0, 11.5, 0, 'unbrick'); w.face(L - .3, L, 0, 11.5, 0, 'unbrick'); w.face(.3, L - .3, 3.4, 4.6, 0, 'unbrick')
            w.face(.3, L - .3, 0, 3.4, -.05, 'undark', Pat(2.26, 3.4, .04, None, .05, None, .06, 0, 2, 2, fw=.05, **{**UB, 'room': 3, 'lit': 1.}))
        else: w.face(0, L, 0, 12.4, 0, 'unbrick')
        if w.n[1] > .8 and w.n[0] > .4 and L > 30:                             # the south end
            u = 17.; T = 4.6; w.box(u - 6., L - 13.2, -.4, T, 0, 5.2, 'unsand', 'unsand', bottom=False, always=True); w.box(u - 6.05, L - 13.15, T, T + .1, 4.9, 5.25, 'csconc', bottom=False)
            w.face(u - .75, u + .75, 7.9, 11.6, .03, 'unwhite', Pat(1.5, .92, .04, None, .04, None, .06, 0, 1, 1, fw=.05, **UG), 1, 4); w.box(u - 1.4, u + 1.4, 7.35, 7.55, 0, 1.6, 'undark'); w.face(u - .2, u + 1.7, T, T + 2.6, .05, 'unwhite', Pat(.95, 2.6, .05, None, .1, None, .05, 0, 1, 2, fw=.08, **{**UG, 'room': 3, 'lit': 1.}))
            w.text('A. RAY OLPIN', L - 3.6, 6.35, .3, .01, .06, 'unbronze', 'DejaVu Sans', 'bold'); w.text('UNIVERSITY UNION', L - 3.2, 5.9, .3, .01, .06, 'unbronze', 'DejaVu Sans', 'bold')
            if not b.lod:
                for v in (.5, 1.0): b.bar(w.p(u - 6., T + v, 5.1), w.p(L - 13.2, T + v, 5.1), .025, 'ungrey')
                for k in range(3): w.box(L - 8.6 + k * 1.9, L - 7.6 + k * 1.9, 3.9, 5.5, .5, 1., 'ungrey')
        w.box(-.05, L + .05, 12.0, 12.55, -.2, .14, 'unwhite', always=True)
    b.top(C, 12.45, 'roofwhite')
LANDMARKS = [
    dict(id='olpin_union', name='A. Ray Olpin University Union', at=(2010., -80.), ground=1440.1, fn=union, flood=(1., .86, .66), refs=[(2000, -55, 1440.1), (1990, -120, 1441.)], skip=[33168025], outline=[rect(1927.4, -107.5, 2049.5, -74.4), rect(2037.6, -132, 2064.6, -92)]),
    dict(id='pioneer_theatre', name='Pioneer Memorial Theatre', at=(1593., 158.), ground=1412.8, fn=pioneer, flood=(1., .8, .55), refs=[(1555, 151, 1412.8), (1600, 190, 1413.5)], skip=[33633019, *range(1322608650, 1322608661)], clear=[rect(1568.3, 167.2, 1577., 178.)], outline=[rect(1563, 135.6, 1614, 168), rect(1577, 160, 1623.2, 183.7), rect(1614, 141.7, 1620.5, 163)]),
    dict(id='merrill_engineering', name='Merrill Engineering Building', at=(2010., -483.), ground=1449.4, fn=merrill, flood=(1., .86, .66), refs=[(2010, -440, 1449.4)], skip=[33167834], outline=[rect(1955.7, -516.6, 2065, -449)]),
    dict(id='warnock_engineering', name='Warnock Engineering Building', at=(2105., -388.), ground=1455.0, fn=warnock, flood=(1., .86, .66), refs=[(2126, -388, 1455.0)], skip=[1278915832, 1278915831, 1278915827, 33632772], outline=[rect(2096.1, -421.6, 2121.4, -353.8), rect(2083.3, -407, 2097, -382.2)], clear=[rect(2095.2, -422.6, 2127.8, -352.8)]),
]
