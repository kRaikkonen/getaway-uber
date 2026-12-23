# University of Utah, seventh part: the chemistry buildings and the Skaggs Applied Science Building.
# Plans: OSM; heights: lidar (the applied science building is newer than the lidar: its heights are storeys counted off pictures); faces: walking tour 3U1SIz1-w5c, drives PaJEfsMMPRY and TPrGzfkYBs8, looked at in the browser only, and Commons.
from kit import *

mat('chbrick', (.200, .088, .062), .9, 'brick', 1.7, grime=.35); mat('chpale', (.390, .365, .315), .85, 'concrete', 3., course=2.4, block=2.4, joint=.02, js=.45, grime=.35); mat('chmetal', (.055, .050, .046), .5, 'metal', 2.4, grime=.15); mat('chcream', (.420, .390, .320), .85, 'concrete', 3., grime=.3); mat('chsoffit', (.500, .480, .430), .8, 'plaster', 3., grime=.2)
CH = dict(frame=(.05, .048, .045), glass=(.34, .42, .46), mirror=.18, fw=.08, room=0, lit=.45, cool=.6, blinds=.3)

# ---- Henry Eyring Chemistry Building. Tour 8:00 to 10:30: the fan-shaped lecture building with its sweeping canopy, the north-west part of the laboratory wing, its west end with the concrete core and the steel stacks.
#      The south and east sides of the wing and the low rooms behind are unseen: plain brick.
CAN = [(1700.5, 150.8), (1705.2, 147.8), (1711.1, 144.6), (1716.4, 143.35), (1722.5, 142.6), (1730.6, 143.2), (1737.8, 145.5), (1743.4, 148.2), (1748.8, 151.3)]
BOD = [(1702.0, 152.6), (1706.2, 150.9), (1711.7, 149.3), (1717.3, 148.5), (1723.0, 148.2), (1729., 148.5), (1735., 149.4), (1740.5, 150.7), (1745.5, 152.4)]
def eyring(b):
    b.m = 'chbrick'; b.small = .6; b.floodf = lambda x, y, z, n: .10 if z < 151 and y < 6 else 0.; X0, X1, Z0, Z1, T = 1691.4, 1758.7, 184.3, 215.7, 18.2
    # the laboratory wing
    w = b.side(X0, Z0, X1, Z1, 'n'); L = w.L; g = Pat(1.0, 3.6, .03, None, .06, 3.2, .1, 0, 1, 1, **CH); w.face(0, L, -2.4, T - .9)
    for k in range(9): u = 4.4 + k * 7.35; n = 3 if k % 2 == 0 else 2; w.box(u - n / 2, u + n / 2, 4.0, T - .9, 0, .02, 'chmetal', pat=Pat(1., 4.43, .04, None, .06, 3.9, .1, 0, 1, 1, **CH), always=True, sides=False, bottom=False, top=0)
    for d in 'esw': w = b.side(X0, Z0, X1, Z1, d); w.face(0, w.L, -2.6, T - .9)
    G = rect(X0 - .95, Z0 - .95, X1 + .95, Z1 + .95)
    for w in b.walls(G): w.face(0, w.L, T - .95, T, 0, 'chmetal')
    b.top(G, T - .95, 'chmetal', down=True, ao=.6); b.top(G, T, 'roofwhite')
    for x0, z0, x1, z1, y in ((1687., 195., 1691.5, 205., 17.4), (1758.7, 194.5, 1761.6, 205.8, 17.5)): b.extrude(rect(x0, z0, x1, z1), -2.4, y, 'chpale', 'roofwhite')
    b.extrude(rect(1759.6, 206., 1765.5, 215.), 0, 6.2, 'chbrick', 'roofwhite'); b.extrude([(1700., 195.), (1752., 195.), (1752., 203.), (1736., 203.), (1736., 207.), (1712., 207.), (1712., 203.), (1700., 203.)], T, 20.9, 'machine', 'roofwhite')
    for x in (1694.3, 1698.3): b.lathe(x, 199., [(1.15, T), (1.15, 26.)], 'steel', 14)
    if not b.lod:
        for x in (1692.4, 1700.2):
            for z in (197.2, 200.8): b.bar((x, T, z), (x, 24.4, z), .1, 'steel')
        for y in (21.4, 24.4): [b.bar((1692.4, y, z), (1700.2, y, z), .08, 'steel') for z in (197.2, 200.8)]
    b.lathe(1754., 199.5, [(.7, T), (.7, 23.5)], 'steel', 10)
    # the lecture building: piers and dark plates of glass under the canopy, pale panels at the sides
    P = [(1742.2, 174.), (1706.8, 174.)] + BOD
    for w in b.walls(P):
        L = w.L
        if w.n[1] < -.55 and L < 7: w.face(0, L, -1., .35, 0, 'chcream'); w.face(0, L, .35, 5.3, -.3, 'chcream', Pat(L / 2, 4.95, .35, L / 2 - .1, .05, None, .1, 0, 1, 1, **{**CH, 'room': 3, 'lit': 1., 'fw': .1}), 2, 1); w.box(-.25, .3, .35, 5.3, -.3, .25, 'chcream', always=True, top=0, bottom=False); w.box(L / 2 - .22, L / 2 + .22, .35, 5.3, -.3, .2, 'chcream', top=0, bottom=False); w.face(0, L, 5.3, 8., 0, 'chcream')
        else: w.face(0, L, -1., 7.6, 0, 'chpale'); w.face(0, L, 7.6, 8., .06, 'chmetal')
    b.top(P, 8., 'roofwhite'); C = CAN + BOD[::-1]; b.top(C, 6.1, 'roofwhite'); b.top(C, 5.35, 'chsoffit', down=True, ao=.85)
    for p, q in zip(CAN, CAN[1:]): w = Wall(b, p, q); w.face(0, w.L, 5.35, 6.12, 0, 'chmetal')
    for p, q in ((CAN[-1], BOD[-1]), (BOD[0], CAN[0])): w = Wall(b, p, q); w.face(0, w.L, 5.35, 6.12, 0, 'chmetal')
    if not b.lod:
        for k in range(1, 8): x, z = (CAN[k][0] + BOD[k][0]) / 2, (CAN[k][1] + BOD[k][1]) / 2; b.top(circle(x, z, .22, 8), 5.33, 'lampglow', down=True)
    b.extrude(rect(1700.5, 166., 1706.8, 174.), -1., 2.8, 'chpale', 'roofwhite')
    for x0, x1, y in ((1717.5, 1734., 8.), (1710., 1717.5, 7.6), (1734., 1739., 7.6), (1707., 1710., 3.8), (1739., 1741., 3.8)): b.extrude(rect(x0, 174., x1, 184.3), -1., y, 'chbrick', 'roofwhite')
    # the low rooms to the south, a balcony with glass on the link
    b.extrude(rect(1712., 215.7, 1761., 259.5), -1.5, 3.85, 'chbrick', 'roofwhite'); b.extrude(rect(1746.5, 219., 1757.5, 256.), 3.8, 5.2, 'machine', 'roofwhite')
    b.extrude([(1718., 215.7), (1731., 215.7)] + [(1724.5 + 6.5 * math.cos(math.radians(a)), 215.7 + 3.6 * math.sin(math.radians(a))) for a in range(25, 160, 26)], 3.8, 7.5, 'chpale', 'roofwhite')
    w = b.side(1700.5, 184., 1706.8, 184.2, 'n'); w.box(0, 6.3, 3.5, 3.9, 0, 1.6, 'chpale', always=True)
    if not b.lod: w.box(0, 6.3, 3.9, 5., 1.5, 1.56, 'cswhite' if 'cswhite' in MAT else 'white')

# ---- Thatcher Building for Biological and Biophysical Chemistry with the old north slab. "77A2053 MattCrawley.jpg" (Max Acee, CC BY-SA 4.0): the east end, the corner to the south, the curved glass; tour 8:34: the north-west side; drive 52:35: bands of dark blades to the south-west.
mat('thbrick', (.230, .098, .064), .9, 'brick', 1.7, grime=.25); mat('thgrey', (.330, .335, .335), .5, 'metal', 2.4, course=.14, block=60., joint=.02, js=.5, grime=.15); mat('thalu', (.540, .550, .550), .4, 'metal', 2.4, grime=.1); mat('thblade', (.075, .080, .085), .5, 'metal', 2.4, grime=.1)
TH = dict(frame=(.42, .43, .43), glass=(.30, .42, .54), mirror=.3, fw=.07, room=0, lit=.55, cool=.6, blinds=.2)
ARC = [(1728.3, 295.6), (1724.3, 294.9), (1720.2, 294.5), (1715.5, 294.1), (1710.8, 293.9), (1706., 293.8), (1701.3, 293.9), (1696.3, 294.4), (1691.3, 295.3)]
def thatcher(b):
    b.m = 'thbrick'; b.small = .6; b.floodf = lambda x, y, z, n: .06 if x > 1727 and y < 9 else 0.
    # the old slab: slots of glass over the full height to the north; plain ends
    o = rect(1682.3, 259.5, 1758.5, 271.); w = b.side(1682.3, 259.5, 1758.5, 271., 'n'); w.face(0, w.L, 3.9, 14.9, 0, 'chbrick', Pat(7.62, 11., 3.4, 4.2, .15, 10.7, .2, 0, 1, 6, **CH), 10, 1); w.face(0, w.L, 14.9, 15.7, 0, 'chbrick'); w.face(0, w.L, -2.5, 3.9, 0, 'chbrick')
    for d in 'we': w = b.side(1682.3, 259.5, 1758.5, 271., d); w.face(0, w.L, -2.5, 15.7, 0, 'chbrick'); w.box(0, w.L, -2.5, 1.6, 0, .1, 'chpale', always=True, bottom=False)
    b.top(o, 15.65, 'roofwhite'); b.extrude(rect(1696., 265., 1722.5, 271.5), 15.6, 19.2, 'chbrick', 'roofwhite'); b.extrude(rect(1726.5, 265., 1747., 271.), 15.6, 19.3, 'chbrick', 'roofwhite'); b.box(1708., 19., 269.5, 5., 3.4, 2.4, 'machine')
    for x in () if b.lod else (1702., 1705.5): b.lathe(x, 268., [(.9, 19.), (.9, 22.4), (.75, 23.), (.4, 23.4), (0, 23.5)], 'thbrick', 12)
    # the sloped roof towards the south, the plain brick wall under it with its pale base
    w = b.side(1724., 271., 1758.5, 276., 's'); w.face(3.5, w.L, -1.5, 15.8, 0, 'chbrick'); w.box(3.5, w.L, -1.5, 2.6, 0, .1, 'chpale', always=True, bottom=False); w.box(3.5, w.L, 15.3, 15.9, 0, .25, 'chmetal', always=True)
    e = b.side(1724., 271., 1758.5, 276., 'e'); e.poly([(0, -1.5), (5., -1.5), (5., 19.), (0, 15.8)], 0, 'chbrick'); b.quad([(1723.5, 15.9, 276.), (1758.5, 15.9, 276.), (1758.5, 19.1, 271.), (1723.5, 19.1, 271.)], (0, .84, .54), 'slab'); b.side(1723.5, 271., 1758.5, 271.05, 'n').face(0, 35., 15.6, 19.1, 0, 'chbrick')
    # the new block and its long east end
    b.extrude(rect(1684.5, 271., 1723.4, 287.2), 0, 20., 'thgrey', 'roofwhite'); w = b.side(1723.4, 276., 1728.3, 295.6, 'e'); L = w.L; T = 16.2; h = lambda ww, hh, px, py: Pat(ww, hh, 0, None, 0, None, .06, 0, px, py, **TH)
    H = [Hole(5.4, 6.9, 3.2, 6.9, 0, .15, None, None, None, None, 'thgrey'), Hole(10.3, 6.9, 1., 9.2, 0, .15, h(1., 9.2, 1, 7)), Hole(13.6, 8.6, 1.7, 4.9, 0, .15, None, None, None, None, 'thgrey')]
    if b.lod: w.face(0, L, -1., T)
    else:
        w.holes(0, L, -1., T, H)
        for c, y, ww, hh in ((5.4, 6.9, 3.2, 2.2), (5.4, 11., 3.2, 2.8), (13.6, 11.2, 1.7, 2.3)): w.face(c - ww / 2, c + ww / 2, y, y + hh, -.1, 'thalu', h(ww / (2 if ww > 2 else 1), hh, 1, 2), 2 if ww > 2 else 1, 1)
    w.box(0, L, -1., 1.2, 0, .08, 'chpale', always=True, bottom=False); w.box(-.05, L, T - .25, T, -.3, .06, 'thalu', always=True)
    for k in (0,): b.quad([(1723.4, T, 276.), (1728.3, T, 276.), (1728.3, T, 295.6), (1723.4, T, 294.8)], (0, 1, 0), 'roofwhite')
    b.side(1723.4, 276., 1728.3, 295.6, 'w').face(0, 19.6, 15.5, T, 0, 'thbrick')
    # the glass entrance with its white slab and the name
    X0, X1, Z0, Z1 = 1728.3, 1731.4, 285.8, 292.4; b.extrude(rect(X0, Z0, X1, Z1), -.6, 1.25, 'chpale', 'chpale'); q = b.side(X0, Z0, X1, Z1, 'e')
    for d in 'nes': k = b.side(X0, Z0, X1, Z1, d); k.face(0, k.L, 1.25, 4.4, 0, 'thalu', Pat(1.6, 3.15, .03, None, .03, None, .06, 0, 1, 2, **{**TH, 'room': 3, 'lit': 1.})); k.box(0, k.L, 4.4, 4.75, 0, .1, 'thalu', always=True); k.face(0, k.L, 4.75, 7.2, 0, 'thalu', Pat(1.6, 2.45, .03, None, .03, None, .06, 0, 1, 2, **{**TH, 'room': 3, 'lit': 1.})); k.box(0, k.L, 7.2, 7.65, 0, .3, 'thalu', always=True)
    b.top(rect(X0, Z0, X1, Z1), 7.6, 'thalu'); c = rect(1728.3, 288.4, 1733.9, 297.4); b.extrude(c, 4.45, 4.75, 'thalu', 'thalu'); b.top(c, 4.45, 'thalu', down=True, ao=.8); k = b.side(1728.3, 288.4, 1733.9, 297.4, 'e')
    if not b.lod: k.text('THATCHER BUILDING', 4.7, 4.77, .47, -.12, -.04, 'white', 'DejaVu Sans', 'bold')
    b.extrude(rect(1731.4, 284.6, 1731.9, 285.8), -.6, 7.6, 'chpale', 'chpale')
    n = 7 if not b.lod else 2
    for j in range(n): b.extrude(rect(1731.4 + 2.4 + j * 2.1 / n * 1., 288.6, 1731.4 + 2.4 + (j + 1) * 2.1 / n, 292.4), -.6, 1.25 - (j + 1) * 1.25 / (n + 1), 'chpale', 'chpale')
    b.extrude(rect(1731.4, 288.6, 1733.8, 292.4), -.6, 1.25, 'chpale', 'chpale')
    # the brick corner to the south, then the curved wall of blue glass with light bars
    for i, (p, q) in enumerate(zip(ARC, ARC[1:])):
        w = Wall(b, p, q); L = w.L
        if i == 0:
            w.face(0, L, -1.2, T, 0, 'thbrick', Pat(L, T + 1.2, L / 2 - .7, L / 2 + .7, 2.6, T - .3, .15, 0, 1, 8, **TH)); w.box(0, L, T - .25, T, -.3, .06, 'thalu', always=True); continue
        w.face(0, L, -1.2, .5, 0, 'chpale'); w.face(0, L, .5, 15.4, 0, 'thalu', Pat(L / 3, 1.24, .02, None, .02, None, .05, 0, 1, 1, **TH), 3, 12); w.box(0, L, 15.4, T, -.3, .06, 'thalu', always=True, sides=False)
        for y in (7.6, 11.5, 15.2):
            if b.lod: continue
            for o in (.35, .6, .85, 1.1): w.box(0, L, y, y + .07, o, o + .1, 'thalu', sides=False)
            for u in (.05, L / 2): w.box(u - .03, u + .03, y - .05, y + .09, 0, 1.2, 'thalu', top=0)
    b.top([(1690., 287.2), (1723.4, 287.2), (1723.4, 294.8)] + ARC[2:] + [(1690., 295.2)], 15.6, 'roofwhite')
    # the west tower: grey metal with bands of dark blades, blue glass at the corner
    V = [(1679., 276.), (1689.5, 276.), (1689.5, 294.4), (1686., 294.9), (1684.8, 292.8), (1680.6, 294.2), (1677.3, 287.8), (1679.9, 287.7), (1678.9, 280.)]
    for w in b.walls(V):
        if w.L < .3: continue
        L = w.L; s = w.n[0] < -.5 or w.n[1] > .5
        w.face(0, L, -1.5, 3.4, 0, 'thbrick'); w.face(0, L, 3.4, 18.6, 0, 'thgrey', Pat(1.5, 3.8, .04, None, 1.1, 3.2, .1, 0, 1, 1, **TH) if s else None)
        if s and not b.lod:
            for y in (3.6, 7.4, 11.2, 15.): [w.box(0, L, y + .22 * j, y + .22 * j + .06, .08, .3, 'thblade', sides=False) for j in range(4)]
    b.top(V, 18.5, 'roofwhite')
    for x in () if b.lod else (1705.2, 1707.7, 1710.2, 1712.7): b.lathe(x, 281.5, [(.55, 20.), (.55, 23.8)], 'white', 10)

# ---- L. S. Skaggs Applied Science Building (2025). Drive TPrGzfkYBs8 at 0:17 to 1:38 and completion pictures described in street_facts/campus.json; plan, columns and storeys from OSM's parts.
#      Heights are four storeys of 4.3 m, not measured. North side unseen but for the glass of its corridor.
mat('sabrick', (.460, .405, .320), .9, 'brick', 1.7, course=.2, block=.8, joint=.012, js=.6, var=.2, alt=(.40, .35, .27), grime=.15); mat('sagrey', (.270, .272, .275), .85, 'brick', 1.7, grime=.15); mat('saborder', (.420, .425, .430), .45, 'metal', 2.4, grime=.1); mat('salouvre', (.040, .043, .050), .5, 'metal', 2.4, course=.12, block=60., joint=.03, js=.7, grime=.1); mat('sasoffit', (.500, .500, .490), .5, 'metal', 2.4, grime=.1); mat('sascreen', (.400, .405, .410), .5, 'metal', 2.4, course=60., block=.3, joint=.03, js=.5, grime=.1); mat('saconc', (.380, .370, .345), .85, 'concrete', 3., grime=.25); mat('saletter', (.150, .150, .155), .4, 'metal', 2., grime=0.)
SA = dict(frame=(.045, .047, .052), glass=(.50, .60, .66), mirror=.22, fw=.07, room=0, lit=.6, cool=.6, blinds=.15)
def applied(b):
    b.m = 'sabrick'; b.small = .5; b.floodf = lambda x, y, z, n: .12 if y < 9 and x < 1545 else 0.; X0, X1, Xm, Z0, Z1, F, T = 1511.5, 1581.5, 1549.5, 89.8, 121.7, 8.6, 17.4; g = lambda w, h, **k: Pat(w, h, .02, None, .03, None, .06, 0, 1, 1, **{**SA, **k})
    # the glass hall under the west part, slim steel columns, the pale soffit
    H = [(1514.8, 89.9), (1514.8, 117.5), (1542.6, 117.5), (1542.6, 120.8), (1549.5, 120.8), (1549.5, 89.9)]
    for w in b.walls(H):
        if w.n[0] > .5 or w.L < 4: w.face(0, w.L, -1., F, 0, 'sabrick'); continue
        if w.n[1] > .5 and w.p(0, 0)[2] > 119: w.face(-1.7, w.L + .02, -1., F, .85, 'sabrick'); continue
        w.face(0, w.L, -2.5, .2, 0, 'saconc'); w.face(0, w.L, .2, F, 0, 'salouvre', g(1.3, 4.2, room=3, lit=1., cool=.4, blinds=0., fw=.09), None, 2)
    b.top(rect(X0, Z0, Xm, Z1), F, 'sasoffit', down=True, ao=.85); n0 = len(b.P)
    for x, z in [(1512.3, 90.5 + 6.2 * k) for k in range(6)] + [(1518.6 + 6.35 * k, 121.4) for k in range(4)][::2 if b.lod else 1]: b.lathe(x, z, [(.2, -2.5), (.2, F)], 'saborder', 10)
    b.free.append((n0, len(b.P)))
    if not b.lod:
        for i in range(5):
            for z in (119.6, ): b.top(circle(1517. + i * 6., z, .14, 8), F - .02, 'lampglow', down=True)
        for k in range(5): b.top(circle(1513.4, 93.5 + 6.2 * k, .14, 8), F - .02, 'lampglow', down=True)
    q = b.side(1524., 117.5, 1528.6, 120.2, 's'); b.extrude(rect(1524., 117.5, 1528.6, 120.2), -.5, 3.2, 'salouvre', 'salouvre'); q.face(.4, 4.2, .1, 2.8, .03, 'salouvre', g(.95, 2.7, room=3, lit=1.), 4, 1)
    b.extrude(rect(1510.6, 117.8, 1511.1, 123.2), -3., .9, 'saconc', 'saconc'); b.extrude(rect(1511.1, 122.7, 1541., 123.2), -2., .9, 'saconc', 'saconc')
    # west: one glazed front in a thin border, two bands of windows between bands of louvres
    w = b.side(X0, Z0, X1, Z1, 'w'); L = w.L; w.face(0, L, F, T, -.3, 'salouvre')
    for y in (10.0, 14.2): w.face(.25, L - .25, y, y + 2.2, -.26, 'salouvre', g(1.3, 2.2))
    for u0, u1, y0, y1 in ((0, L, F, F + .25), (0, L, T - .25, T), (0, .25, F, T), (L - .25, L, F, T)): w.box(u0, u1, y0, y1, -.3, .3, 'saborder', always=True)
    if not b.lod:
        for y0, y1 in ((F + .3, 10.), (12.2, 14.2), (16.4, T - .25)):
            m = round((y1 - y0) / .3)
            for j in range(m): y = y0 + (j + .5) * (y1 - y0) / m; w.quad([(.25, y - .05, .28), (L - .25, y - .05, .28), (L - .25, y + .1, .05), (.25, y + .1, .05)], w.N(0, .8, .6), 'thblade')
        for k in range(1, 8): w.box(L * k / 8 - .05, L * k / 8 + .05, F + .25, T - .25, -.25, .32, 'thblade', top=0, bottom=False)
    # south: cream brick, long low ribbons, the glass strip over all floors, the name
    w = b.side(X0, Z0, X1, Z1, 's'); L = w.L; xm = Xm - X0; rib = [(5.2, 17.2), (17.8, 29.8), (43.2, 50.4), (54.8, 62.)]; H = [Hole((a + c) / 2, y, c - a, 1.25, 0, .22, Pat(c - a, 1.25, 0, None, 0, None, .06, 0, round((c - a) / 1.33), 1, **SA)) for a, c in rib for y in (10.4, 14.4)]
    up = [h for h in H if h.x < xm - 2]; dn = [h for h in H if h.x > xm]; S = Hole(xm + 1.2, .6, 1.1, 16., 0, .25, Pat(1.1, 16., 0, None, 0, None, .06, 0, 1, 8, **{**SA, 'room': 3}))
    if b.lod: w.face(0, xm, F, T, 0, None, Pat(xm / 3, 4.1, 1., xm / 3 - .4, 1.6, 2.9, .2, 0, 8, 1, **SA), 3, 2); w.face(xm, L, F, T, 0, None, Pat(11., 4.1, 3., 10., 1.6, 2.9, .2, 0, 5, 1, **SA), 3, 2); w.face(xm, L, -1.5, F)
    else: w.holes(0, xm, F, T, up); w.holes(xm, L, -1.5, T, dn + [S]); w.text('L. S. SKAGGS APPLIED SCIENCE BUILDING', 11.6, 16.15, .5, .02, .08, 'saletter', 'DejaVu Sans', 'bold')
    # east: smooth grey brick, a pair of tall panes with a grey spandrel, a door; the link to the Stewart Building
    w = b.side(X0, Z0, X1, Z1, 'e'); L = w.L; w.face(0, L, 1., T, 0, 'sagrey'); w.face(L * .62, L * .62 + 2.6, 9.6, 16.4, .02, 'saborder', Pat(1.3, 3.4, .03, None, .9, 3.3, .08, 0, 1, 1, **SA), 2, 2); w.face(L * .4, L * .4 + 2.2, 3.7, 6.2, .03, 'saborder'); b.extrude(rect(X1, 93.3, 1593.5, 96.7), 3., 11.6, 'sascreen', 'roofwhite')
    w = b.side(X0, Z0, X1, Z1, 'n'); L = w.L; e = L - xm; w.face(e, L, F, T); w.face(0, e, -1., T); w.box(0, L, -1., 0, 0, .05, 'saconc'); b.top(rect(X0, Z0, X1, Z1), T - .6, 'roofwhite')
    for d in 'nesw':
        w = b.side(X0, Z0, X1, Z1, d); w.quad([(0, T - .6, -.35), (w.L, T - .6, -.35), (w.L, T, -.35), (0, T, -.35)], w.N(0, 0, -1), 'saborder'); w.quad([(0, T, -.35), (w.L, T, -.35), (w.L, T, 0), (0, T, 0)], (0, 1, 0), 'saborder')
    # on the roof: the ribbed screen with louvre fields, a roof over the terrace, the observatory's dome
    for d in 'nesw': w = b.side(1540.1, 94., 1577.3, 121.4, d); w.face(0, w.L, T - .6, 21.6, 0, 'sascreen'); n = round(w.L / 9.); [w.box(w.L * (k + .5) / n - 2.6, w.L * (k + .5) / n + 2.6, T + .8, 20.9, 0, .06, 'salouvre', always=True, sides=False, top=0, bottom=False) for k in range(n)]
    b.top(rect(1540.1, 94., 1577.3, 121.4), 21.4, 'roofwhite'); c = rect(1535.6, 94., 1540.1, 121.7); b.extrude(c, 21.1, 21.6, 'sascreen', 'roofwhite'); b.top(c, 21.1, 'sasoffit', down=True)
    for z in (94.3, 103., 112., 121.2): b.box(1535.9, T - .6, z, .3, 21.1 - T + .6, .3, 'saborder')
    b.lathe(1516.7, 93.9, [(2.25, T - .6), (2.25, 19.2), (2.2, 19.7), (1.9, 20.5), (1.35, 21.1), (.7, 21.4), (0, 21.5)], 'white', 18)

LANDMARKS = [
    dict(id='eyring_chemistry', name='Henry Eyring Chemistry Building', at=(1725., 200.), ground=1419.3, fn=eyring, flood=(1., .86, .66), refs=[(1722, 138, 1421.)], skip=[33632966], outline=[rect(1687., 184., 1765.5, 215.7), rect(1700.5, 143., 1748.8, 184.), rect(1712., 215.7, 1761., 259.4)]),
    dict(id='thatcher_building', name='Thatcher Building for Biological and Biophysical Chemistry', at=(1718., 278.), ground=1419.3, fn=thatcher, flood=(1., .86, .66), refs=[(1740, 290, 1420.3)], skip=[33632974], clear=[rect(1677., 259., 1734.2, 297.6)], outline=[rect(1677.4, 259.5, 1758.6, 276.), rect(1677.4, 276., 1731.4, 295.5)]),
    dict(id='skaggs_applied_science', name='L. S. Skaggs Applied Science Building', at=(1546., 106.), ground=1411.6, fn=applied, flood=(1., .88, .70), refs=[(1530, 128, 1411.2)], skip=[1322306448, 1526872301], clear=[rect(1510.4, 89., 1581.8, 123.4)], outline=[rect(1511.4, 89.7, 1581.6, 121.8)]),
]
