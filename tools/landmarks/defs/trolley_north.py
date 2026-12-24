# North of Trolley station: 400 South to 300 South between 500 East and 740 East.
# Plan: OSM corrected by the lidar's edges; heights: lidar (each house has its own ground); roofs: NAIP.
# Faces: films watched in the player only, nothing kept (ypB8tCnoslk 1337-1407 s, early 2025; 5Q2tDlBEVRY 465-532 s, October 2024;
#   iUR8QeqjAe0 2682-2736 s (300 South); spAurbhXXg8 37.0-37.8 s (700 East); i9aaVb5cjjA 3024-3152 s, Planes and Trains, September 2026: the newest, signs follow it) and "Taco Bell on East 400 South in Salt Lake City, Aug 17.jpg", An Errant Knight, CC BY-SA 4.0, Wikimedia Commons.
# A face that none of them shows stays a plain wall. Where a frame shows known corners its camera was solved against the lidar (.cache/cam1.py) and storeys, windows and balconies read from it.
import kit
from kit import *
from defs.apartments import Turned, cheek, flat, bars

mat('tnwhite', (.47, .485, .495), .82, 'plaster', 2.8, grime=.35); mat('tnframe', (.60, .605, .60), .5, 'none', 2., grime=.1); mat('tncap', (.42, .425, .43), .6, 'metal', 2.); mat('tnroof', (.50, .505, .50), .9, 'roof', 4., grime=.3)
mat('tndark', (.042, .044, .049), .75, 'none', 2., grime=.2); mat('tnjoint', (.30, .305, .31), .7, 'none', 2., grime=.1); mat('tnfascia', (.040, .041, .045), .6, 'metal', 2.); mat('tnbar', (.030, .031, .034), .5, 'none', 2.)
mat('tnred', (.185, .028, .028), .7, 'none', 2., course=.45, block=9., joint=.02, js=.45, grime=.2); mat('tnslab', (.30, .295, .28), .9, 'concrete', 3.); mat('tnunit', (.33, .335, .335), .5, 'metal', 2.4, metal=.35)
mat('tnnet', (.042, .044, .049), .7, 'none', 2., course=1.05, block=9999., joint=.05, js=-5.5, grime=.15); mat('tnnetr', (.26, .038, .032), .7, 'none', 2., course=1.05, block=9999., joint=.05, js=-1.6, grime=.15)
WK = dict(frame=(.60, .605, .60), fw=.05, glass=(.46, .52, .54), mirror=.14, lit=.33, cool=.3, blinds=.65)

def wn(w, u, v, W, H, px=2, py=1, o=.02, m='tnframe', **k): w.face(u - W / 2, u + W / 2, v, v + H, o, m, Pat(W, H, .05, W - .05, .05, H - .05, .09, 0, px, py, **{**WK, **k}), 1, 1)
def grid(w, u0, u1, y0, y1, us, floors, W, H, m, o=0., f=1, **k):
    """A wall with flush windows: us their middles, floors their sills. Far away one pattern over all."""
    if not us or not floors: return w.face(u0, u1, y0, y1, o, m)
    if not w.s.lod: w.face(u0, u1, y0, y1, o, m); [wn(w, u, v, W, H, o=o + .02, **k) for u in us for v in floors]; return
    n = len(us); p = (floors[-1] - floors[0]) / (len(floors) - 1) if len(floors) > 1 else y1 - y0; a = floors[0] - (p - H) / 2; e = a + p * len(floors); L = (u1 - u0) / n; q = (L - min(W, .9 * L)) / 2; a, e = max(a, y0), min(e, y1)
    w.face(u0, u1, a, e, o, m, Pat(L, p, q, L - q, (p - H) / 2, (p + H) / 2, .1, 0, 2, 1, **{**WK, **{i: j for i, j in k.items() if i not in ('px', 'py')}}), n, len(floors)); w.face(u0, u1, y0, a, o, m); w.face(u0, u1, e, y1, o, m)
def balcony(w, u0, u1, y, d, o=0., h=1.05, t=.16, m='tnbar', slab='tnfascia', step=.2):
    if w.s.lod: return
    w.box(u0, u1, y - t, y, o, o + d, slab, 'tnslab'); bars(w, [(u0 + .03, o), (u0 + .03, o + d - .03), (u1 - .03, o + d - .03), (u1 - .03, o)], y, h, m, step, .012, .03)
def awn(w, u, y, W, d, m='tnbar', t=.07):
    if not w.s.lod: w.box(u - W / 2, u + W / 2, y, y + t, 0, d, m)
def roofset(b, poly, y, p, mat='tnroof', cap='tncap', t=.3): b.top(poly, y, mat); b.parapet(poly, y, p, t, cap)
def units(b, L, y, m='tnunit'):
    for x, z, w, d, h in L:
        if b.lod and max(w, d) < 2.4: continue
        b.box(x, y, z, w, h, d, m)

# ================================================================ The Essex, 350 South 600 East
FE = [2.45 + 3.15 * k for k in range(6)]; WE = 21.9                                        # floors of the six storeys over the podium, flat roof
def lim(fn, most):
    """The far level of these houses: no more than so many triangles, the smallest pieces go first."""
    def f(b):
        fn(b)
        if b.lod: kit.thin(b, most)
    return f
def net(w, u0, u1, y0, y1, step=1.45, o=0., m='tnnet', first=None):
    """Large panels with pale joints like a net."""
    w.face(u0, u1, y0, y1, o, m)
    if w.s.lod: return
    n = max(1, round((u1 - u0) / step)); [w.face(u0 + (u1 - u0) * i / n - .025, u0 + (u1 - u0) * i / n + .025, y0, y1, o + .008, 'tnjoint') for i in range(1, n)]
def essex(b):
    far = b.lod; S = lambda x0, x1, z: b.side(x0, z - 5, x1, z, 's'); E = lambda z0, z1, x: b.side(x - 5, z0, x, z1, 'e'); head = lambda k: FE[k] + 2.15; sill = lambda k: head(k) - 1.25
    def door(w, u, k, o=0.): wn(w, u, FE[k] + .05, .95, 2.1, 1, 1, o + .02, 'tnbar', frame=(.04, .042, .045)) if not far else None
    def french(w, u, k, o=0.):
        """A narrow French door in a dark surround, a small dark balcony, a flat hood."""
        w.face(u - .8, u + .8, FE[k] - .1, FE[k] + 2.55, o + .012, 'tndark'); door(w, u, k, o); balcony(w, u - .85, u + .85, FE[k], .75, o, step=.25); w.box(u - 1.05, u + 1.05, FE[k] + 2.5, FE[k] + 2.72, o, o + .75, 'tnfascia')
    # ---- west end: two steps of white wall, the name
    P7 = [(-441.3, 286.2), (-417., 286.2), (-417., 285.1), (-389.6, 285.1), (-389.6, 281.9), (-394.4, 281.9), (-394.4, 237.2), (-382.6, 237.2), (-382.6, 246.6), (-373.6, 246.6), (-373.1, 253.3), (-373.1, 264.7), (-373.1, 270.2), (-373.1, 288.7), (-384.1, 288.7), (-384.1, 296.2), (-391.9, 296.2), (-391.9, 306.2), (-401.4, 306.2), (-401.4, 303.7), (-414.7, 303.7), (-414.7, 306.2), (-424.2, 306.2), (-424.2, 305.4), (-431.3, 305.4), (-431.3, 303.6), (-437.4, 303.6), (-437.4, 300.4), (-441.3, 300.4)]
    b.top(P7, WE, 'tnroof'); W = b.walls(P7)
    for w in W:                                                                             # the faces nobody saw: plain; the seen ones are drawn below
        x, z = (w.a[0] + w.p(w.L, 0)[0]) / 2, (w.a[1] + w.p(w.L, 0)[2]) / 2; n = w.n
        if n[1] > .9 and z > 300 or n[0] > .9 and abs(x + 373.1) < .6: continue
        if n[1] < -.9 and abs(z - 303.7) < .1: continue
        w.face(0, w.L, 0, WE + (1.4 if z > 303 else .35), 0, 'tnwhite')
    if not far: b.parapet(P7, WE, .35, .3, 'tncap')
    w = S(-441.3, -437.4, 300.4); w.face(0, 3.9, 0, FE[0], 0, 'tnwhite'); net(w, 0, 3.9, FE[0], WE + .35); [wn(w, 2.5, sill(k), 1.5, 1.25) for k in range(6) if not far]; S(-437.4, -431.3, 303.6).face(0, 6.1, 0, WE + .35, 0, 'tnwhite')
    w = S(-437.4, -431.3, 303.6)
    if not far:
        w.face(.9, 5.0, 10.3, 21.4, .03, 'tnframe'); w.text('EXPERIENCE', 2.95, 20.2, .36, .03, .05, 'tnfascia'); w.poly([(2.2, 18.5), (2.34, 18.5), (3.7, 19.85), (3.56, 19.85)], .04, 'tnfascia'); w.poly([(2.2, 19.85), (3.56, 18.5), (3.7, 18.5), (2.34, 19.85)], .045, 'tnfascia'); w.text('THE', 2.95, 17.75, .3, .03, .05, 'tnfascia'); w.text('ESSEX', 2.95, 16.6, .85, .03, .05, 'tnfascia', weight='normal')
        w.face(.9, 5.0, 11.1, 15.9, .045, 'tndark'); w.face(1.4, 4.5, 13.52, 13.58, .05, 'tnframe'); w.face(.9, 5.0, 10.3, 11.1, .045, 'tnred')
        for t, y, h in (('NEWLY', 14.75, .72), ('RENOVATED', 13.9, .46), ('NOW', 12.4, .72), ('AVAILABLE', 11.5, .46)): w.text(t, 2.95, y, h, .045, .06, 'tnframe')
    # ---- the red stack
    def red(x0, x1, z, d, hood, k1, fin=True):
        w = S(x0, x1, z); L = x1 - x0; w.face(0, L, 0, FE[0], 0, 'tnwhite'); w.face(0, L, FE[0], hood + (1.1 if hood > 20 else 0), 0, 'tnred')
        w.box(-.1, L + .1, hood - .55, hood, 0, d + .35, 'tnfascia', always=True)
        for k in range(k1):
            if not far: wn(w, L * .30, FE[k] + .05, .95, 2.1, 1, 1, .02, 'tnbar', frame=(.04, .042, .045)); wn(w, L * .68, FE[k] + .05, 1.7, 2.1, 2, 1, .02, 'tnframe')
            if far: w.face(0, L, FE[k] - .3, FE[k] + .75, d, 'tndark'); continue
            w.box(0, L, FE[k] - .3, FE[k], 0, d, 'tnfascia', 'tnslab'); bars(w, [(.03, d - .04), (L - .03, d - .04)], FE[k], 1.05, 'tnbar', .3, .02, .05)
        if fin: w.box(-.1, .4, 0, hood, 0, d, 'tnfascia', always=True)
    red(-431.3, -424.2, 305.4, 1.4, 21.3, 6)
    # ---- the two white bays; mid, right, left columns
    def bay(x0, z, bal, no=()):
        w = S(x0, x0 + 9.5, z); U = (1.25, 4.55, 8.0); w.face(0, 9.5, 0, FE[0], 0, 'tnwhite')
        if far: grid(w, 0, 9.5, FE[0], 23.3, U, [sill(k) for k in range(6)], 1.2, 1.25, 'tnwhite')
        else:
            w.face(0, 9.5, FE[0], 23.3, 0, 'tnwhite')
            for k in range(6):
                for j, u in enumerate(U):
                    if (k, j) in no: continue
                    if (k, j) in bal: french(w, u, k)
                    else: wn(w, u, sill(k), 1.12, 1.25)
        for x, n in ((x0 + 9.5, 'e'), (x0, 'w')):
            q = b.side(x0, 302.7, x0 + 9.5, z, n); q.face(0, q.L, WE - .4 if n == 'w' and x0 < -420 else 0, 23.3, 0, 'tnwhite')
        q = S(x0, x0 + 9.5, z); b.box(x0 + 4.75, WE + 1.35, z - .15, 9.5, .05, .3, 'tncap') if not far else None
    bay(-424.2, 306.2, {(5, 1), (4, 0), (3, 1), (2, 0)}); bay(-401.4, 306.2, {(5, 1), (3, 1), (4, 2), (2, 2)})
    # ---- the dark field with its light joints; on its left a recess with a stack of balconies under a flat hood
    r = S(-414.7, -410.4, 303.7); r.face(0, 4.3, 0, FE[0], 0, 'tnwhite'); net(r, 0, 4.3, FE[0], 21.); r.box(-.0, 5.0, 20.75, 21.35, 0, 2.05, 'tnfascia', always=True); r.box(0, 4.3, 0, FE[0], 0, 1.7, 'tnwhite', 'tnslab', always=True)
    for k in range(6):
        if far: break
        if k == 5: door(r, 1.6, k); wn(r, 3., sill(k), 1.3, 1.25); r.box(2.9, 3.6, FE[5], 20.75, 1.2, 1.65, 'tndark'); balcony(r, .02, 4.28, FE[k], 1.7)
        elif k in (2, 4): french(r, 2.1, k)
        else: wn(r, 2.1, sill(k), 1.5, 1.25)
    w = S(-410.4, -401.4, 305.4); U = (.9, 3.9, 7.1); top = 21.9; lo = (4.6, 8.9)          # loggia of the top storey
    w.face(0, 9., 0, FE[0], 0, 'tnwhite')
    if far: grid(w, 0, 9., FE[0], top, U, [sill(k) for k in range(6)], 1.4, 1.25, 'tnnet')
    else:
        w.holes(0, 9., FE[5] - .3, top, [Hole((lo[0] + lo[1]) / 2, FE[5], lo[1] - lo[0], 2.7, 0, 1.7, None, 'tndark', back='tndark')], 'tnnet'); net(w, 0, 9., FE[0], FE[5] - .3)
        wn(w, 7.4, FE[5] + .05, 1.0, 2.1, 1, 1, -1.68); wn(w, 5.8, sill(5), 1.3, 1.25, 2, 1, -1.68); bars(w, [(lo[0], -.05), (lo[1], -.05)], FE[5], 1.05, 'tnbar', .16); w.box(lo[0] - .1, lo[0] + .6, FE[5], 20.9, -.4, .04, 'tndark'); w.box(lo[0] - .4, 9.1, 20.85, 21.45, 0, .6, 'tnfascia'); flat(w, *lo, FE[5] + .02, -1.7, 0, 'tnslab')
        for k in range(6):
            for j, u in enumerate(U):
                if k == 5 and j == 2: continue
                french(w, u, k) if (k, j) in {(4, 2), (3, 0), (3, 1), (2, 2)} else wn(w, u, sill(k), 1.5, 1.25)
        w.box(-3.4, 3.2, .75, 1.95, 0, .04, 'tnunit'); [w.face(-3.3 + i * .33, -3.12 + i * .33, .85 + j * .27, 1.0 + j * .27, .045, 'tndark') for i in range(20) for j in range(4)]     # the pierced screen before the garage
    w.box(0, 9., top - .02, top + .02, -1.7, .05, 'tncap'); cheek(w, 0, 0, 20.8, -1.7, 0, -1, 'tndark'); b.top(rect(-410.4, 303.7, -401.4, 305.4), top, 'tnroof')
    # ---- south-east piece: loggia of the top storey under a dark flat roof that runs round the corner
    red(-391.9, -384.6, 305.2, 1.1, 18.75, 5, False); T = FE[5]; H = 21.6; XQ = -382.5
    w = S(-384.6, XQ, 305.2); w.face(0, 2.1, 0, FE[0], 0, 'tnwhite'); net(w, 0, 2.1, FE[0], T + .9, 1., 0, 'tnnetr'); w = E(298.4, 305.2, XQ); w.face(0, 6.8, 0, 15., 0, 'tnwhite'); net(w, 0, 6.8, 15., T + .9, 1.3, 0, 'tnnetr')
    b.top([(-391.9, 296.2), (-384.1, 296.2), (-384.1, 288.7), (-373.6, 288.7), (-373.6, 298.4), (-384.1, 298.4), (-384.1, 305.2), (-391.9, 305.2)], H, 'tnroof')
    hood = [(-391.9, 305.9), (-383.4, 305.9), (-383.4, 299.1), (-372.9, 299.1), (-372.9, 288.7), (-383., 288.7), (-383., 297.), (-391.9, 297.)]; b.extrude(hood, H - .55, H + .02, 'tnfascia', None); b.top(hood, H + .02, 'tnroof'); b.top(hood, H - .55, 'tnfascia', down=True, ao=.6)
    for w, L in ((S(-391.9, -384.1, 303.3), 7.8), (S(-384.1, -375.5, 296.6), 8.6), (E(288.7, 296.6, -375.5), 7.9), (E(296.6, 303.3, -385.9), 6.7)): w.face(0, L, T, H - .5, 0, 'tndark', ao=.75)
    if not far:
        w = S(-391.9, -384.1, 303.3); wn(w, 2.2, T + .05, 1.7, 2.1); wn(w, 5.3, T + .05, 1.7, 2.1); w = S(-384.1, -375.5, 296.6); wn(w, 3., T + .05, 1.7, 2.1); wn(w, 6.4, sill(5), 1.2, 1.25)
        w = E(288.7, 296.6, -375.5); wn(w, w.L - 2.3, T + .05, 1., 2.1, 1); wn(w, w.L - 5.2, T + .05, 1.8, 2.1)
    b.box(-373.95, 15.3, 298.05, .7, H - .5 - 15.3, .7, 'tnwhite'); b.top([(-391.9, 296.2), (-384.1, 296.2), (-384.1, 288.7), (-373.6, 288.7), (-373.6, 298.4), (-384.1, 298.4), (-384.1, 305.2), (-391.9, 305.2)], T + .02, 'tnslab')
    for w in (S(XQ, -373.6, 298.4), E(288.7, 298.4, -373.6)):
        w.face(0, w.L, 0, T, 0, 'tnwhite')
        if not far: bars(w, [(.05, -.06), (w.L - .05, -.06)], T, 1.05, 'tnframe', .3)
    if not far:
        w = E(288.7, 298.4, -373.6)
        for k in range(5): wn(w, w.L - 2.2, sill(k), 1.1, 1.25); french(w, w.L - 5.4, k) if k else None; wn(w, w.L - 8.3, sill(k), 1.1, 1.25)
    # the net of dark panels, four storeys on the podium at the corner
    Q = [(XQ, 298.4), (-373.6, 298.4), (-373.6, 305.2), (XQ, 305.2)]; b.top(Q, 15.3, 'tnroof'); b.parapet(Q, 15.3, .35, .3, 'tncap')
    for w, us in ((S(XQ, -373.6, 305.2), (1.05, 6.7)), (E(298.4, 305.2, -373.6), (1.3,))):
        w.face(0, w.L, 0, FE[0], 0, 'tnwhite'); net(w, 0, w.L, FE[0], 15.65)
        if not far: [wn(w, u, sill(k), 1.5, 1.25) for u in us for k in range(4)]
    if not far: [french(w, 4.6, k) for k in range(1, 4)]
    # ---- east face of the tall arm: dark, loggias one above the other beside the terrace, a thick dark edge; then the white stair tower
    w = E(270.2, 288.7, -373.1); z = lambda v: 288.7 - v; w.face(0, w.L, 0, FE[0], 0, 'tnwhite'); w.face(0, w.L, FE[0], 23.5, 0, 'tndark'); q = b.side(-374.1, 264.7, -373.1, 288.7, 's'); q.face(0, 1., WE, 23.5, 0, 'tndark'); w.box(-.2, w.L, 22.6, 23.5, 0, .7, 'tnfascia', always=True); b.quad([(-373.6, WE, 264.7), (-373.6, WE, 288.7), (-373.6, 23.5, 288.7), (-373.6, 23.5, 264.7)], (-1, 0, 0), 'tnwhite'); b.box(-373.35, 23.5, 276.7, .5, .05, 24., 'tncap') if not far else None; E(264.7, 270.2, -373.1).face(0, 5.5, 21., 23.5, 0, 'tnwhite')
    if not far:
        for u in (.3, 6.4): w.box(u - .2, u + .2, FE[0], 22.6, 0, 1.3, 'tndark')
        for k in range(6): w.box(.3, 6.4, FE[k] - .25, FE[k], 0, 1.3, 'tnfascia', 'tnslab'); bars(w, [(.5, 1.25), (6.2, 1.25)], FE[k], 1.05, 'tnbar', .35); wn(w, 2., FE[k] + .05, 1.7, 2.1); wn(w, 4.8, sill(k), 1.2, 1.25); wn(w, 9.2, sill(k), 1.1, 1.25); french(w, 12.6, k)
    w = E(246.6, 264.7, -373.1); w.face(0, w.L, 0, WE + .35, 0, 'tnwhite')
    T2 = [(-373.1, 264.7), (-367.4, 264.7), (-367.4, 270.2), (-373.1, 270.2)]; b.extrude(T2, 0, 22.4, 'tnwhite', 'tnroof')          # stairs and bridge to the low wing
    # ---- north end, stepped
    for x0, x1, z0, z1, y in ((-393.6, -382.6, 230.1, 237.2, 18.4), (-382.6, -374., 230.1, 237.2, 15.2), (-382.6, -373.6, 237.2, 246.6, 18.35)): R = rect(x0, z0, x1, z1); b.extrude(R, 0, y + .35, 'tnwhite', None); b.top(R, y, 'tnroof'); (b.parapet(R, y, .35, .3, 'tncap') if not far else None)
    # ---- deck between the wings, low wing: dark panels with light joints
    b.extrude(rect(-373.6, 230.1, -367.4, 264.7), 0, 2.45, 'tnwhite', 'tnslab'); b.extrude(rect(-373.6, 270.2, -367.4, 305.1), 0, 2.45, 'tnwhite', 'tnslab')
    J = [(-367.4, 230.1), (-356.6, 230.1), (-356.6, 237.), (-355.7, 237.), (-355.7, 246.5), (-356.6, 246.5), (-356.6, 249.), (-355.7, 249.), (-355.7, 258.8), (-356.6, 258.8), (-356.6, 265.5), (-360.6, 265.5), (-365.1, 265.5), (-365.1, 269.6), (-356.6, 269.6), (-356.6, 276.2), (-355.7, 276.2), (-355.7, 286.3), (-356.6, 286.3), (-356.6, 288.2), (-355.7, 288.2), (-355.7, 298.3), (-356.6, 298.3), (-356.6, 305.1), (-367.4, 305.1)]
    if far: J = [(-367.4, 230.1), (-356., 230.1), (-356., 265.5), (-365.1, 265.5), (-365.1, 269.6), (-356., 269.6), (-356., 305.1), (-367.4, 305.1)]
    b.top(J, 12.5, 'tnroof'); b.extrude(rect(-365.1, 265.5, -360.6, 269.6), 0, 9., 'tndark', 'tnroof'); b.extrude(rect(-360.6, 265.6, -356.6, 269.5), 0, 6., 'tndark', 'tnroof')
    for w in b.walls(J): w.face(0, w.L, 0, 12.9, 0, 'tnnet') if w.L < 3 or far else net(w, 0, w.L, 0, 12.9)
    if not far:
        b.parapet(J, 12.5, .4, .3, 'tncap'); w = S(-367.4, -356.6, 305.1); [wn(w, u, sill(k), 1.5, 1.25) for u in (1.8, 7.6) for k in range(3)]
    # stacks of loggias under flat dark hoods along both long sides: the southern ones seen, the others by the lidar's edges
    for x, sd, zz in ((-355.7, 'e', ((288.2, 298.3), (276.2, 286.3), (249., 258.8), (237., 246.5))), (-367.4, 'w', ((289.5, 299.5), (280.6, 287.4), (242.4, 247.4)))):
        for z0, z1 in zz:
            if far and (sd == 'w' or z0 < 276): continue
            w = b.side(x - 3, z0, x, z1, 'e') if sd == 'e' else b.side(x, z0, x + 3, z1, 'w'); L = z1 - z0
            if far: w.face(-.5, L + .5, 11.75, 12.35, 1.9, 'tnfascia'); w.quad([(-.5, 12.35, 0), (L + .5, 12.35, 0), (L + .5, 12.35, 1.9), (-.5, 12.35, 1.9)], (0, 1, 0), 'tnfascia'); continue
            w.box(-.5, L + .5, 11.75, 12.35, 0, 1.9, 'tnfascia', always=True)
            for u in (.25, L - .25): w.box(u - .25, u + .25, 0, 11.75, 0, 1.5, 'tndark')
            for k in range(3): w.box(.5, L - .5, FE[k] - .25, FE[k], 0, 1.45, 'tnfascia', 'tnslab'); w.box(.5, L - .5, FE[k] + .1, FE[k] + 1.05, 1.38, 1.42, 'tnrail')
    if not far:
        units(b, [(-433.5, 299.5, 2.2, 1.8, 1.2), (-414., 300., 2., 1.8, 1.6), (-401., 299., 1.2, 1.2, 2.4), (-390., 299., 1.4, 1.4, 2.4), (-384., 246., 1.6, 5., .9), (-388., 272., 1.8, 1.8, 1.1)], WE); b.box(-376., WE, 272., 5.5, 2.3, 3.2, 'tnwhite', 'tnroof')
    # ---- parking deck behind: concrete, a row of small roofs along its west edge, lamps
    D = rect(-442.2, 228.7, -395.8, 283.7); b.extrude(D, 0, 2.2, 'tnslab', 'tnslab'); b.top(D, 1.65, 'tnslab') if False else None
    if not far:
        for z0, z1 in ((236.2, 240.), (240., 248.), (250., 256.), (258., 263.), (267.2, 274.), (278., 283.6))[1:]: b.box(-439.9, 4.25, (z0 + z1) / 2, 4.2, .14, z1 - z0, 'tnfascia'); [b.bar((x, 1.6, z), (x, 4.3, z), .05, 'tnbar') for x in (-441.6,) for z in (z0 + .4, z1 - .4)]
# ================================================================ The DeWitt, 352 South 500 East
mat('tnbeige', (.40, .385, .335), .85, 'plaster', 2.8, grime=.35); mat('tnbrown', (.070, .046, .040), .75, 'none', 2., course=.18, block=9., joint=.014, js=.5, grime=.2); mat('tnconc', (.33, .325, .315), .9, 'concrete', 3.); mat('tnhole', (.012, .012, .013), .9, 'none', 2.)
FD = [4.75 + 3.1 * k for k in range(6)]
def dewitt(b):
    far = b.lod; S = lambda x0, x1, z: b.side(x0, z - 5, x1, z, 's'); E = lambda z0, z1, x: b.side(x - 5, z0, x, z1, 'e'); R = 23.4; X = -592.2; sl = lambda k: FD[k] + .4; WH = (.95, 1.85)
    O = [(-633.8, 249.8), (-607.6, 249.8), (-607.6, 247.6), (X, 247.6), (X, 272.1), (-609.6, 272.1), (-609.6, 284.3), (X, 284.3), (X, 307.1), (-599., 307.1), (-599., 305.2), (-622.7, 305.2), (-622.7, 308.1), (-633.8, 308.1)]
    b.top(O, R, 'tnroof')
    for w in b.walls(O):
        n = w.n; x, z = w.p(w.L / 2, 0)[0], w.p(w.L / 2, 0)[2]
        if n[0] > .9 and abs(x - X) < .1 or n[1] > .9 and (abs(z - 305.2) < .1 or abs(z - 307.1) < .1 or abs(z - 272.1) < .1): continue
        w.face(0, w.L, 0, R + .35, 0, 'tndark' if abs(x + 609.6) < .1 else 'tnbeige')     # north, west, the notch: not seen
    if not far: b.parapet(O, R, .35, .3, 'tncap')
    # ---- south front: beige, black balconies hung in two columns
    w = S(-622.7, -599., 305.2); U = [-618.9, -603.2]; w.face(0, w.L, 0, FD[0], 0, 'tndark')
    if far: grid(w, 0, w.L, FD[0], R + .35, [3.8, 19.5], [sl(k) for k in range(6)], 1.1, 1.85, 'tnbeige')
    else:
        w.face(0, w.L, FD[0], R + .35, 0, 'tnbeige')
        for k in range(6):
            for u in U: wn(w, u + 622.7, sl(k), 1.05, 1.75, 1, 2)
            for c in (-614.7, -609.4):
                u = c + 622.7; wn(w, u - .55, FD[k] + .05, .95, 2.2, 1, 1, .02, 'tnbar', frame=(.04, .042, .045)); wn(w, u + .75, sl(k), 1.05, 1.85, 1, 2); balcony(w, u - 1.6, u + 1.6, FD[k], 1.45)
        for u in (3., 9., 15., 21.): wn(w, u, .9, 1.3, 1.6, 2, 2) if u > 14 else None
    # ---- the corner: balconies that turn it, a brown field, a white pier and eave
    S(-599., X, 307.1).face(0, 6.8, 0, FD[0], 0, 'tndark'); w = S(-599., X, 307.1); e = E(284.3, 307.1, X); Z = lambda z: 307.1 - z
    for w_, a, c in ((w, 0, .6), ): w_.face(a, c, FD[0], R + .35, 0, 'tnwhite')
    w.box(0, 6.8, R - .15, R + .35, 0, .25, 'tnwhite', always=True); e.box(0, 2.3, R - .15, R + .35, 0, .25, 'tnwhite', always=True)
    if far:
        grid(w, .6, 6.8, FD[0], R - .15, [2.2, 4.9], [FD[k] + .1 for k in range(6)], 1.6, 2.2, 'tndark'); e.face(0, 2.3, FD[0], R - .15, 0, 'tndark')
    else:
        q = S(-598.4, -593.6, 305.); q.face(0, 4.8, FD[0], R - .15, 0, 'tndark', ao=.8); c2 = E(304.8, 305., -593.6); cheek(w, .6, FD[0], R - .15, -2.1, 0, 1, 'tndark', .8)
        q2 = E(304.8, 307.1, -593.6); flat(w, .6, 6.8, R - .15, -2.1, 0, 'tndark', True, .55); cheek(e, 2.3, FD[0], R - .15, -1.4, 0, -1, 'tndark', .8); b.box(-593.6, FD[0], 304.9, .14, R - .15 - FD[0], .2, 'tndark')
        for k in range(6):
            wn(q, 1.5, FD[k] + .05, 1., 2.2, 1, 1, .02, 'tnbar', frame=(.04, .042, .045)); wn(q, 3.5, FD[k] + .05, 1.8, 2.2, 2, 1)
            P = [(-598.4, 305.), (X + .5, 305.), (X + .5, 307.7), (-598.4, 307.7)]; b.extrude(P, FD[k] - .22, FD[k], 'tnfascia', 'tnslab'); b.top(P, FD[k] - .22, 'tnfascia', down=True, ao=.6)
            bars(w, [(.65, .56), (7.25, .56)], FD[k], 1.05, 'tnbar', .16); bars(e, [(-.55, .46), (2.1, .46)], FD[k], 1.05, 'tnbar', .16)
    u0, u1 = Z(304.8), Z(301.8); e.face(u0, u1, FD[2], R + .35, 0, 'tnbrown')
    # ---- east front: white over two dark storeys, a strip of windows, the dark blade with the name, a white block with a dark step
    a, c = Z(301.8), Z(291.2)
    if far: grid(e, a, c, FD[2], R + .35, [6., 13.6], [sl(k) for k in range(2, 6)], 1., 1.85, 'tnwhite'); grid(e, u0, c, FD[0], FD[2], [6., 13.6], [sl(0), sl(1)], 1., 1.85, 'tndark')
    else:
        e.face(a, c, FD[2], R + .35, 0, 'tnwhite'); e.face(u0, c, FD[0], FD[2], 0, 'tndark'); e.face(Z(293.95), Z(293.), FD[2] + .4, R - .5, .015, 'tndark')
        for k in range(6): wn(e, Z(293.48), sl(k), .85, 1.85, 1, 2, .03); wn(e, Z(301.25), sl(k), .95, 1.85, 1, 2) if k > 1 else None
        e.box(Z(298.95), Z(295.6), 12.9, 22., .02, .10, 'tnhole'); T = Turned(e, Z(298.2), 13.4); T = Turned(e, 0, 0)
        class Up(Turned):                                                                   # what is written on it reads upward
            def p(s, u, v, o=0.): return s.w.p(s.u0 - v, s.v0 + u, o)
            def N(s, du=0., dv=0., do=1.): return s.w.N(-dv, du, do)
        Up(e, Z(297.35), 13.2).text('NOW LEASING', 4.2, 0, .86, .10, .13, 'tnframe'); Up(e, Z(296.15), 13.2).text('THEDEWITTSLC.COM', 4.2, 0, .55, .10, .13, 'tnframe'); e.text('DeWitt', Z(297.2), 22.35, .55, .02, .08, 'tnfascia')
    e.face(c, Z(289.75), 4.75, R + 1.3, .0, 'tnhole'); e.face(0, 2.3, 0, FD[0], 0, 'tndark')
    g, h = Z(289.75), Z(284.3)
    for y0, y1, x1, m, o in ((4.75, 13.3, h, 'tnwhite', 0), (13.3, 14.3, h, 'tnwhite', .25), (14.3, 16.5, h - .4, 'tnhole', 0), (16.5, 17.5, h, 'tnwhite', .25), (17.5, R, h, 'tnwhite', 0), (R, R + 1.3, h, 'tndark', 0)): e.face(g, x1, y0, y1, 0, m); (e.box(g, x1 + .5, y0, y1, 0, o, m) if o else None)
    b.quad([(X - .3, R, 284.3), (X - .3, R, 291.2), (X - .3, R + 1.3, 291.2), (X - .3, R + 1.3, 284.3)], (-1, 0, 0), 'tnwhite'); b.box(X - .15, R + 1.3, 287.75, .3, .05, 6.9, 'tncap')
    if not far:
        e.box(Z(290.9), Z(289.3), 7.6, 15.2, .02, .30, 'tnwhite')
        for i, t in enumerate('DEWITT'): e.text(t, Z(290.1), 12.55 - i * .92, .7, .30, .34, 'tnfascia')
        e.box(Z(290.5), Z(289.7), 13.7, 14.8, .30, .32, 'tnfascia'); e.box(Z(290.45), Z(289.75), 13.75, 14.75, .31, .33, 'tnwhite')
    # ---- the street floor: concrete beam and piers before a dark opening
    e.box(Z(302.8), h, 4.15, 4.75, 0, .5, 'tnconc', always=True); e.face(2.3, h, 0, 4.15, -.9, 'tnhole'); [e.box(Z(z) - .5, Z(z) + .5, 0, 4.15, -.9, .1, 'tnconc', always=True) for z in (302.3, 290., 284.9)]; e.box(2.3, Z(302.8), 0, 4.75, -.9, 0, 'tndark', always=True)
    b.top(rect(-609.6, 272.1, X, 284.3), 4.6, 'tnslab'); E(272.1, 284.3, X).face(0, 12.2, 0, 5.1, 0, 'tnconc')
    # ---- north part: white, a corner of loggias, one dark storey between two white bands, the dark head with the big window
    w = S(-609.6, X, 272.1); U = 13.6; e = E(247.6, 272.1, X); Z = lambda z: 272.1 - z; a, d = Z(267.7), Z(258.2); L = 24.5; O = 14.3, 16.5
    w.face(0, U, 0, R + .35, 0, 'tnwhite') if not far else grid(w, 0, U, 0, R + .35, [5.2, 9.1], [sl(k) for k in range(6)], 1.2, 1.85, 'tnwhite')
    if not far:
        for k in range(6): u = 5.2; wn(w, u - .5, FD[k] + .05, .95, 2.2, 1, 1, .02, 'tnbar', frame=(.04, .042, .045)); wn(w, u + .7, sl(k), 1., 1.85, 1, 2); wn(w, 9.1, sl(k), 1., 1.85, 1, 2); balcony(w, u - 1.6, u + 1.6, FD[k], 1.4)
    J = [(-596., 267.7), (X, 267.7), (X, 272.1), (-596., 272.1)]
    if far: w.face(U, 17.4, FD[0], R, 0, 'tndark'); e.face(0, a, FD[0], R, 0, 'tndark')
    else:
        q, v = S(-596., X, 267.7), E(267.7, 272.1, -596.); q.face(0, 3.8, FD[0], R, 0, 'tndark', ao=.8); v.face(0, 4.4, FD[0], R, 0, 'tnbrown', ao=.8); b.box(X - .1, FD[0], 272., .16, R - FD[0], .16, 'tnbar')
        for k in range(6): wn(q, 1.9, FD[k] + .05, 2.6, 2.3, 3, 1); wn(v, 2.4, FD[k] + .05, 1., 2.2, 1, 1); bars(w, [(U + .05, -.06), (17.34, -.06)], FD[k], 1.05, 'tnbar', .16); bars(e, [(.06, -.06), (a, -.06)], FD[k], 1.05, 'tnbar', .16)
    for y0, y1, m in ((R - .5, R + .35, 'tnwhite'), (FD[5] - .25, FD[5], 'tnfascia'), (16.5, 17.5, 'tnwhite'), (13.3, 14.3, 'tnwhite'), (FD[2] - .25, FD[2], 'tnfascia'), (FD[1] - .25, FD[1], 'tnfascia'), (FD[0] - .3, FD[0], 'tnwhite')): w.face(U, 17.4, y0, y1, .02, m); e.face(0, a, y0, y1, .02, m); (b.top(J, y0, 'tnfascia', down=True, ao=.6), b.top(J, min(y1, FD[4]) if y1 > 17 and y1 < 18 else min(y1, FD[3]) if 14 < y1 < 15 else y1, 'tnslab')) if not far and y1 < 23 else None
    if not far: b.top(J, R - .5, 'tnfascia', down=True, ao=.6)
    if far: grid(e, a, d, 17.5, R + .35, [Z(266.6), Z(261.)], [sl(4), sl(5)], .9, 1.8, 'tnwhite'); grid(e, d, L, 16.5, R + 1.6, [Z(255.), Z(250.8)], [sl(4), sl(5) + .4], 2., 2.4, 'tndark'); grid(e, a, L, *O, [Z(266.6), Z(261.), Z(256.4), Z(250.4)], [sl(3)], .95, 1.85, 'tndark'); grid(e, a, L, 4.65, 14.3, [Z(265.), Z(259.), Z(253.)], [sl(k) for k in range(3)], 2.2, 1.85, 'tnwhite')
    else:
        e.face(a, d, 16.5, R + .35, 0, 'tnwhite'); e.face(d, L, 16.5, R + 1.6, 0, 'tndark'); e.face(a, L, *O, 0, 'tndark'); e.face(a, L, 4.65, 14.3, 0, 'tnwhite'); e.box(a, d, 16.5, 17.5, 0, .1, 'tnwhite')
        for k in range(6):
            for z in (266.8, 261.): wn(e, Z(z), sl(k), .85, 1.75, 1, 2)
            if k in (3, 4): wn(e, Z(256.4), sl(k), 1., 1.85, 1, 2); wn(e, Z(250.4), sl(k), 1., 1.85, 1, 2) if k < 4 else None
            if k < 3: e.face(Z(256.9), Z(248.7), FD[k] + .1, FD[k] + 2.45, .02, 'tndark'); [wn(e, Z(z), sl(k), 1.2, 1.85, 1, 2, .04) for z in (255.9, 249.7)]
        e.box(Z(254.4), Z(248.2), 19.6, 24.6, 0, .12, 'tnfascia'); e.face(Z(254.2), Z(248.4), 23.3, 24.5, .13, 'tnunit'); wn(e, Z(251.3), 19.8, 5.8, 3.4, 3, 1, .13, 'tnbar', frame=(.04, .042, .045), blinds=0)
    e.box(0, L, 3.8, 4.65, 0, 1.2, 'tnwhite', always=True); e.face(0, L, 0, 3.8, 0, 'tndark', Pat(L / 6, 3.8, .15, L / 6 - .15, .4, 3.4, .1, 0, 2, 1, frame=(.04, .042, .045), fw=.06, room=5, glass=(.4, .46, .47), mirror=.16, lit=.7, cool=.5, blinds=.1), 6, 1); w.face(U, 17.4, 0, FD[0], 0, 'tndark')
    for x0, z0, z1, y, m in ((X, 258.2, 272.1, R + .35, 'tnwhite'), (X, 247.6, 258.2, R + 1.6, 'tndark')): b.quad([(x0 - .3, R, z0), (x0 - .3, R, z1), (x0 - .3, y, z1), (x0 - .3, y, z0)], (-1, 0, 0), m); b.box(x0 - .15, y, (z0 + z1) / 2, .3, .05, z1 - z0, 'tncap' if m == 'tnwhite' else 'tnfascia')
    b.quad([(X, R, 258.2), (X - .3, R, 258.2), (X - .3, R + 1.6, 258.2), (X, R + 1.6, 258.2)], (0, 0, 1), 'tndark'); b.box(-600., R, 247.75, 15.5, 1.65, .3, 'tndark', 'tnfascia')
    b.extrude([(-609., 254.2), (-597.4, 254.2), (-597.4, 272.), (-601., 272.), (-601., 262.), (-609., 262.)], R, 27., 'tndark', 'tnroof'); b.box(-604.6, 27., 257.6, 2.6, 1.1, 2.4, 'tnunit')
    if not far:
        units(b, [(-624., 270., 1.2, 1.2, 1.1), (-618., 266., 1.2, 1.2, 1.1), (-621., 283., 1.2, 1.2, 1.1), (-616., 294., 1.2, 1.2, 1.1), (-608., 292., 1.2, 1.2, 1.1), (-626., 255., 1.2, 1.2, 1.1), (-619., 301., 1.2, 1.2, 1.1)], R)
        for x, z in ((-598.6, 253.), (-593.4, 253.), (-598.6, 249.), (-593.4, 249.)): b.bar((x, R, z), (x, R + 2.6, z), .06, 'tnbar')
        b.extrude(rect(-599., 248.6, -593., 253.4), R + 2.6, R + 2.75, 'tnfascia'); b.top(rect(-599., 248.6, -593., 253.4), R + 2.6, 'tnfascia', down=True)
# ================================================================ Elevate On 5th, 343 South 500 East
mat('tnele', (.50, .515, .53), .8, 'none', 2., course=.2, block=99., joint=.012, js=.25, grime=.3); mat('tnblue', (.175, .20, .235), .82, 'none', 2., course=.2, block=99., joint=.012, js=.3, grime=.35); mat('tnfin', (.145, .16, .18), .7, 'none', 2., grime=.25); mat('tnrail', (.022, .024, .032), .55, 'none', 2.); mat('tnorange', (.42, .045, .028), .6, 'none', 2.)
FV = [1.0 + 3.1 * k for k in range(6)]
def elevate(b):
    far = b.lod; X0, X1, N0, N1, S0, S1, XL = -549.4, -459.6, 229.3, 247.5, 263.6, 282.8, -478.4; HD = 19.45; doors = [0]
    def two(w, u0, u1, top, split=7., o=0.): w.face(u0, u1, -.5, split, o, 'tnblue'); w.face(u0, u1, split, top, o, 'tnele')
    def stack(w, u0, u1, bays=1, seen=True, d=1.45, top=HD, fins=True):
        """Balconies one above the other between two grey fins under a flat dark hood."""
        w.box(u0 - .7, u1 + .7, top, top + .22, 0, d + .45, 'tnfascia', always=True)
        if far: w.face(u0, u1, FV[0] - .2, top, .05, 'tndark'); [w.box(u0, u1, y - .2, y + .9, 0, d, 'tnrail', 'tnslab', always=True) for y in FV]; return
        w.face(u0, u1, FV[0], top, .03, 'tndark', ao=.75)
        for u in ([u0, u1] if fins else []): w.box(u - .32, u + .02 if u == u0 else u + .32, -.5, top - .9, 0, .5, 'tnfin'); w.box(u - .16, u + .16, -.5 if u == u0 else FV[0], top, d - .28, d + .02, 'tnframe' if u != u0 else 'tnfin')
        for i in range(1, bays): u = u0 + (u1 - u0) * i / bays; w.box(u - .12, u + .12, FV[0], top, 0, d, 'tnframe')
        for y in FV:
            w.box(u0, u1, y - .2, y, 0, d, 'tnframe', 'tnslab')
            for i in range(bays):
                a, c = u0 + (u1 - u0) * i / bays + .12, u0 + (u1 - u0) * (i + 1) / bays - .12; w.box(a, c, y + .08, y + 1.08, d - .07, d - .02, 'tnrail')
                if seen: wn(w, (a + c) / 2 + .35, y + .03, 2.2, 2.15, 2, 1, .05, lit=.45)
    hi = lambda z, s: 20.0 + (z - N0) * 1.7 / (N1 - N0) if s == 'n' else 20.0 + (S1 - z) * 2.0 / (S1 - S0)
    # ---- roofs: each arm one slope falling outwards; the link flat
    b.quad([(X0, hi(N0, 'n'), N0), (X0, hi(N1, 'n'), N1), (X1, hi(N1, 'n'), N1), (X1, hi(N0, 'n'), N0)], (0, 1, 0), 'tnroof'); b.quad([(X0, hi(S0, 's'), S0), (X0, hi(S1, 's'), S1), (X1, hi(S1, 's'), S1), (X1, hi(S0, 's'), S0)], (0, 1, 0), 'tnroof'); b.top(rect(XL, N1, X1, S0), 20.2, 'tnroof')
    # ---- south front
    w = b.side(X0, 278., X1, S1, 's'); U = lambda x: x - X0; L = X1 - X0; T = 20.7; ST = [(-542.4, -538.6, 1), (-532.5, -528.4, 1), (-520.6, -516.3, 1), (-513.3, -508.9, 1), (-502.1, -494.1, 2), (-487.2, -479.4, 2), (-474.2, -470., 1)]; WN = (-546.3, -536.8, -533.9, -526.3, -521.9, -514.6, -506.8, -503.2, -491.9, -488.9, -478.1, -475.4, -467.6, -463.)
    a = U(-542.7); two(w, 0, a, T, 12.1); two(w, a, L, T); w.box(0, L, T - .55, T, 0, .12, 'tnframe', always=True)
    for x in WN:
        for k in range(6):
            if not far and not (x == -546.3 and k == 0): wn(w, U(x), FV[k] + .9, 1.65, 1.35, 2, 1, .03)
    if far: w.face(0, L, 2., 19., .02, 'tnele', Pat(L / 13, 3.1, L / 26 - .9, L / 26 + .9, .9, 2.25, .1, 0, 2, 1, **WK), 13, 5.5)
    for x0, x1, n in ST: stack(w, U(x0), U(x1), n)
    if not far:
        w.box(U(-548.6), U(-547.3), 8.2, 9.5, .02, .12, 'tnbeige'); w.box(U(-548.6), U(-547.95), 3.6, 8.2, .02, .12, 'tnorange'); w.box(U(-547.95), U(-547.3), 3.6, 8.2, .02, .12, 'tnfascia'); w.text('ELEVATE', U(-547.95), 8.75, .26, .12, .14, 'tnfascia')
        for i, c in enumerate('LEASING'): w.text(c, U(-548.27), 7.5 - i * .62, .46, .12, .14, 'tnframe')
    # ---- west ends: a segment arch between two tall stacks of balconies, the name upright on the dark wall
    for z0, z1, s in ((N0, N1, 'n'), (S0, S1, 's')):
        w = b.side(X0, z0, X0 + 5, z1, 'w'); L = z1 - z0; two(w, 0, L, 19.6, 12.1); A = [(L * i / 10, 19.6 + 2.8 * (1 - (abs(i - 5) / 5) ** 2) ** .8) for i in range(11)]
        for (u0, y0), (u1, y1) in zip(A, A[1:]): b.quad([(X0, 19.6, z0 + u0), (X0, 19.6, z0 + u1), (X0, y1, z0 + u1), (X0, y0, z0 + u0)], (-1, 0, 0), 'tnfin'); b.quad([(X0, y0, z0 + u0), (X0, y1, z0 + u1), (X0 + 1.4, y1, z0 + u1), (X0 + 1.4, y0, z0 + u0)], (0, 1, 0), 'tnframe'); b.quad([(X0 + 1.4, 19.6, z0 + u0), (X0 + 1.4, 19.6, z0 + u1), (X0 + 1.4, y1, z0 + u1), (X0 + 1.4, y0, z0 + u0)], (1, 0, 0), 'tnele')
        for a, c in ((1.2, 6.2), (L - 6.6, L - 1.0)): stack(w, a, c, 1, True, 1.7, 19.9)
        w.face(L / 2 - 2.2, L / 2 + 1.9, -.5, 19.6, .06, 'tndark')
        if not far and s == 's': [w.text(c, L / 2 + .8, 11.6 - i * .72, .5, .08, .14, 'tnframe') for i, c in enumerate('ELEVATE ON 5TH') if c != ' ']
    if not far:
        b.box(X0 + 1.9, 21.6, S0 + 8., .3, .9, .3, 'tnunit'); w = b.side(X0 + 1.5, S0, X0 + 3, S1, 'w'); w.disc(8., 23.2, 1.15, 0, .1, 'tnframe', 20); [w.box(8 + i * .55 - .13, 8 + i * .55 + .13, 22.4, 24., .1, .16, 'tnunit') for i in (-1, 0, 1)]
    # ---- north, court and east: not seen; the lidar shows the same hoods and stacks, so these stand here on plain walls
    w = b.side(X0, N0, X1, N1, 'n'); two(w, 0, X1 - X0, 20.6)
    for a, c in ((-542.6, -537.4), (-531.2, -525.9), (-521.6, -516.), (-509.6, -505.2), (-499.4, -494.8), (-489.2, -480.8), (-474.7, -469.3)): stack(w, X1 - c, X1 - a, 2 if c - a > 7 else 1, False, 1.2)
    w = b.side(X0, 240., XL, N1, 's'); two(w, 0, XL - X0, 22.3)
    for a, c in ((-533.2, -524.9), (-517.7, -508.8), (-502.2, -493.8), (-487.2, -479.)): stack(w, a - X0, c - X0, 2, False, 2.2)
    w = b.side(X0, S0, XL, S1, 'n'); two(w, 0, XL - X0, 22.6)
    for a, c in ((-532.7, -524.9), (-517.7, -510.3), (-503.2, -495.3), (-489.7, -481.3)): stack(w, XL - c, XL - a, 2, False, 1.4)
    w = b.side(XL, N1, X1, S0, 'w'); two(w, 0, S0 - N1, 20.5); w = b.side(XL, N0, X1, S1, 'e'); two(w, 0, S1 - N0, 20.5)
    for a, c in ((231.2, 235.3), (243.2, 246.8), (252.6, 256.4), (260.3, 266.8), (274.7, 279.8)): stack(w, S1 - c, S1 - a, 1, False, 1.1)
    for s, z0, z1 in (('n', N0, N1), ('s', S1, S0)):
        for x, n in ((X1, 1), (XL, -1)): b.quad([(x, 20.2, z0), (x, 20.2, z1), (x, hi(z1, s) + .3, z1), (x, hi(z0, s) + .3, z0)], (n, 0, 0), 'tnele')
    if not far: units(b, [(-526., 239., 1., 1., .5), (-468., 241., 5., 3., 1.4), (-466., 270., 4., 2.5, 1.2), (-468.5, 256., 1.6, 6., 1.4), (-509., 239.5, 1., 1., .5), (-496., 239.5, 1., 1., .5)], 21.2)
# ================================================================ KFC and A&W, 555 East 400 South
mat('tnkfcr', (.40, .022, .036), .55, 'none', 2., grime=.1); mat('tnkfcb', (.030, .032, .037), .7, 'none', 2., course=.18, block=99., joint=.01, js=.5, grime=.15); mat('tnawo', (.56, .165, .028), .65, 'none', 2., grime=.2); mat('tnplain', (.55, .56, .565), .8, 'plaster', 2.8, grime=.35); mat('tncmu', (.26, .265, .26), .9, 'none', 2., course=.2, block=.4, joint=.012, js=.3); mat('tnawb', (.115, .035, .018), .5, 'none', 2.)
SH = dict(frame=(.60, .605, .60), glass=(.34, .40, .42), mirror=.16, lit=.9, cool=.35, blinds=0, room=5)
def swan(w, u, v, out=1.1, up=.45):
    """A black arm that bends over the edge and holds a small lamp before the wall."""
    if w.s.lod: return
    a, c, e = w.p(u, v, .05), w.p(u, v + up, .25), w.p(u, v + up, out); w.s.bar(a, c, .025, 'tnbar'); w.s.bar(c, e, .025, 'tnbar'); w.box(u - .1, u + .1, v + up - .14, v + up, out - .12, out + .16, 'tnbar')
def arcs(w, u, v, ru, rv, a0, a1, t, o, m, n=8):
    P = [(u + math.cos(a0 + (a1 - a0) * i / n) * ru, v + math.sin(a0 + (a1 - a0) * i / n) * rv) for i in range(n + 1)]; R = [(u + math.cos(a0 + (a1 - a0) * i / n) * (ru - t), v + math.sin(a0 + (a1 - a0) * i / n) * (rv - t)) for i in range(n + 1)]
    for i in range(n): w.quad([(*R[i], o), (*R[i + 1], o), (*P[i + 1], o), (*P[i], o)] if a1 < a0 else [(*P[i], o), (*P[i + 1], o), (*R[i + 1], o), (*R[i], o)], w.N(), m)
def ell(u, v, ru, rv, n=18, a0=0.): return [(u + ru * math.cos(a0 + 2 * math.pi * i / n), v + rv * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
def kfc(b):
    far = b.lod; S = lambda x0, x1, z: b.side(x0, z - 4, x1, z, 's'); E = lambda z0, z1, x: b.side(x - 4, z0, x, z1, 'e'); X = -413.4; Z = 369.4; R = 4.2; H = 5.7
    P = [(-428., 344.), (X, 344.), (X, 365.4), (-417.5, 365.4), (-417.5, 368.9), (-422.5, 368.9), (-426.7, 368.9), (-426.7, 359.4), (-428., 359.4)]; b.top(P, R, 'tnroof')
    if not far: b.parapet(P, R, H - R, .25, 'tnkfcb')
    # ---- south, from the west: the orange front with a segment head, white wall, black tower with the stripes
    w = S(-422.5, -417.5, 368.9); w.face(0, 5., 1.2, H, 0, 'tnplain'); w.face(0, 5., 0, 1.2, .0, 'tnkfcb'); w.box(0, 5., H - .28, H + .05, 0, .15, 'tnkfcb'); wn(w, 2.5, .5, 3.4, 1.85, 2, 1, .03, 'tnkfcb', **SH); swan(w, .9, H - .2); swan(w, 4., H - .2)
    w = S(-426.9, -422.4, 369.4); L = 4.5; n = 2 if far else 10; A = [(L * i / n, 5.75 + .75 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    w.poly([(0, 0), (L, 0)] + A[::-1], 0, 'tnawo')
    for n_, x in (('w', -426.9), ('e', -422.4)): q = b.side(-426.9, 365.6, -422.4, 369.4, n_); q.face(0, 3.8, 0, 5.75, 0, 'tnawo')
    for (u0, y0), (u1, y1) in zip(A, A[1:]): w.quad([(u0, y0, .22), (u1, y1, .22), (u1, y1, -3.8), (u0, y0, -3.8)], (0, 1, 0), 'tnframe'); w.quad([(u0, y0 - .42, .22), (u1, y1 - .42, .22), (u1, y1, .22), (u0, y0, .22)], w.N(), 'tnframe'); (w.quad([(u0, y0 - .42, 0), (u1, y1 - .42, 0), (u1, y1 - .42, .22), (u0, y0 - .42, .22)], (0, -1, 0), 'tnframe') if not far else None)
    w.poly([(L, 0), (0, 0)][::-1] and [(0, 4.2), (L, 4.2)] + A[::-1], -3.8, 'tnplain') if False else None
    if not far:
        wn(w, 2.3, .6, 2.35, 1.75, 1, 1, .03, 'tnawo', **{**SH, 'frame': (.56, .165, .028)}); [w.box(a, c, y, d, 0, .14, 'tnawo') for a, c, y, d in ((.95, 1.1, .4, 2.5), (3.5, 3.65, .4, 2.5), (.95, 3.65, 2.36, 2.52))]; w.box(0, .55, 0, 2.6, 0, .12, 'tnawo'); w.box(4., L, 0, 2.6, 0, .12, 'tnawo')
        for r, m, o in ((1.0, 'tnframe', .16), (.94, 'tnawb', .17), (.80, 'tnkfcr', .175)): w.poly(ell(2.2, 5.25, 1.55 * r, .62 * r), o, m)
        w.edge(ell(2.2, 5.25, 1.55, .62), 0, .16, 'tnframe'); w.text('A&W', 2.2, 4.95, .62, .175, .2, 'tnframe', 'DejaVu Serif', 'bold'); w.box(.35, 4.1, 4.15, 4.6, 0, .1, 'tnframe'); w.text('ALL AMERICAN FOOD', 2.22, 4.27, .22, .1, .12, 'tnkfcr')
    w = S(-417.5, X, Z); w.face(0, 4.1, 0, 6.5, 0, 'tnkfcb'); T = rect(-417.5, 365.4, X, Z)
    for n_ in 'wn': q = b.side(-417.5, 365.4, X, Z, n_); q.face(0, q.L, R if n_ == 'n' else 0, 6.5, 0, 'tnkfcb')
    b.top(T, 6.5, 'tnkfcb')
    if far: w.face(.5, 3.6, 3.6, 6.45, .05, 'tnkfcr'); w.face(1.3, 2.8, 3.6, 6.45, .06, 'tnframe')
    else:
        w.box(.5, 3.6, 3.6, 6.45, 0, .12, 'tnframe'); [w.face(.5 + .62 * i, .5 + .62 * (i + 1), 3.6, 6.45, .125, 'tnkfcr') for i in (0, 2, 4)]; u, v = 2.05, 5.2; F = 'tnfascia'
        w.poly(ell(u, v, .62, .92), .13, 'tnframe'); arcs(w, u, v + .1, .64, .85, .1, math.pi - .1, .07, .135, F); arcs(w, u, v, .60, .92, math.pi + .3, math.pi * 1.32, .05, .135, F, 3); arcs(w, u, v, .60, .92, -.3 * math.pi, -.3, .05, .135, F, 3)
        for s_ in (-1, 1): arcs(w, u + s_ * .23, v + .1, .19, .15, 0, 2 * math.pi, .04, .136, F, 10); w.face(u + s_ * .23 - .15, u + s_ * .23 + .15, v + .30, v + .36, .136, F); w.face(u + s_ * .23 - .06, u + s_ * .23 + .06, v + .07, v + .13, .136, F); w.poly([(u, v - .33), (u + s_ * .3, v - .27), (u + s_ * .28, v - .38), (u, v - .42)][::s_], .136, F); w.poly([(u, v - 1.15), (u + s_ * .34, v - .98), (u + s_ * .34, v - 1.34)][::s_], .136, F)
        w.poly([(u - .14, v - .55), (u, v - .95), (u + .14, v - .55)], .136, F); w.box(u - .06, u + .06, v - 1.6, v - 1.15, .12, .137, F)
        wn(w, 2.05, .4, 2.8, 1.85, 2, 1, .03, 'tnkfcb', **SH); [swan(w, u, 6.4, .9, .25) for u in (.7, 1.6, 2.5, 3.4)]
    # ---- east: the tower with its letters, white wall, the red entrance
    w = E(365.4, Z, X); w.face(0, 4., 0, 6.5, 0, 'tnkfcb')
    if not far: w.face(.95, 3.65, .1, 5.5, .02, 'tnhole'); w.text('KFC', 2.35, 4.3, .8, .02, .16, 'tnframe'); wn(w, 1.95, .15, 2.1, 1.85, 1, 1, .05, 'tnframe', **SH); swan(w, 2.2, 6.4, .9, .25)
    w = E(344., 365.4, X); L = w.L; z = lambda v: 365.4 - v; w.face(0, L, .7, H, 0, 'tnplain'); w.face(0, L, 0, .7, 0, 'tnkfcb'); w.box(0, L, H - .25, H + .05, 0, .16, 'tnkfcb', always=True)
    b.box(X + .2 - .3, 0, 355.45, .9, 5.85, 3.65, 'tnkfcr', 'tnkfcr'); 
    if not far:
        w.box(0, L, H - .38, H - .25, 0, .05, 'tnkfcr'); w.text('WORLD FAMOUS CHICKEN', z(361.95), 4.25, .4, .02, .1, 'tnfascia', weight='bold'); [w.disc(z(359.2) + i * .3, 4.45, .09, .02, .1, 'tnfascia', 8) for i in range(3)]
        for a, c in ((361.85, 363.7), (358.2, 360.45)): wn(w, z((a + c) / 2), .15, c - a, 1.8, 2, 1, .03, 'tnkfcb', **SH)
        wn(w, z(355.6), .05, 1.7, 2.1, 2, 1, .37, 'tnframe', **SH); [swan(w, u, H - .1, 1.2, .35) for u in (1.5, 4.5, 7.5, 13.5, 16., 18.5)]
    # ---- north and west: not seen
    for a, c in (((X, 344.), (-428., 344.)), ((-428., 344.), (-428., 359.4)), ((-428., 359.4), (-426.7, 359.4)), ((-426.7, 359.4), (-426.7, 365.6))):
        n_ = 'n' if a[1] == c[1] == 344. else 's' if a[1] == c[1] else 'w'; q = b.side(min(a[0], c[0]), min(a[1], c[1]), max(a[0], c[0]) + (.01 if a[0] == c[0] else 0), max(a[1], c[1]) + (.01 if a[1] == c[1] else 0), n_); q.face(0, q.L, 0, H, 0, 'tnplain')
    if not far: units(b, [(-421., 349.7, 3.2, 3.2, 1.9), (-419.7, 366.3, 1., 1., .8), (-424.5, 352., .9, .9, .7), (-419.5, 356., .8, .8, .7)], R); b.bar((-416.4, R, 354.5), (-416.4, R + 1.1, 354.5), .18, 'tnunit')

# ================================================================ Burger King, 575 East 400 South
mat('tntan', (.33, .265, .195), .85, 'plaster', 2.8, course=1.25, block=999., joint=.03, js=.35, grime=.3); mat('tnpink', (.50, .115, .17), .6, 'none', 2., grime=.25); mat('tnbkbr', (.21, .125, .085), .88, 'brick', 2., course=.075, block=.22, joint=.010, js=-.4, grime=.3); mat('tnblue', (.012, .03, .13), .5, 'none', 2.) if False else None; mat('tnbkblue', (.010, .022, .10), .5, 'none', 2.); mat('tnbun', (.62, .27, .02), .5, 'none', 2.); mat('tnmaroon', (.13, .014, .022), .55, 'none', 2.)
def bkdisc(w, u, v, r, o):
    w.disc(u, v, r, o, o + .16, 'tnframe', 24 if not w.s.lod else 10)
    if w.s.lod: return
    o += .165; arcs(w, u + .05 * r, v, .93 * r, .93 * r, math.pi * .62, math.pi * 1.95, .13 * r, o, 'tnbkblue', 18)
    for s_, a0 in ((1, 0), (-1, math.pi)): w.poly([(u + .62 * r * math.cos(a0 + math.pi * i / 10), v + s_ * 0 + (.36 if s_ > 0 else -.40) * r + .38 * r * math.sin(a0 + math.pi * i / 10)) for i in range(11)], o, 'tnbun')
    w.text('BURGER', u, v + .03 * r, .27 * r, o, o + .02, 'tnkfcr', 'Arial Rounded MT Bold'); w.text('KING', u, v - .34 * r, .32 * r, o, o + .02, 'tnkfcr', 'Arial Rounded MT Bold')
def hung(w, u0, u1, y, d, n=0, up=1.0, m='tnframe'):
    """A flat canopy on slanted rods."""
    w.box(u0, u1, y, y + .2, 0, d, m, always=True)
    if not w.s.lod: [w.s.bar(w.p(u, y + .2, d - .15), w.p(u, y + .2 + up, .02), .03, m) for u in [u0 + (u1 - u0) * (i + .5) / n for i in range(n)]]
def burger(b):
    far = b.lod; S = lambda x0, x1, z: b.side(x0, z - 4, x1, z, 's'); E = lambda z0, z1, x: b.side(x - 4, z0, x, z1, 'e'); W = lambda z0, z1, x: b.side(x, z0, x + 4, z1, 'w'); X = -375.6; Z = 364.4; WX = -388.6; R = 3.65; H = 4.95
    P = [(-389.7, 340.2), (X, 340.2), (X, Z), (WX, Z), (WX, 356.), (-389.7, 356.)]; b.top(P, R, 'tnroof'); b.parapet(P, R, H - R, .25, 'tncap') if not far else None; b.extrude(rect(-389.5, 340.4, X - .2, 343.6), R, 5.1, 'tntan', 'tnroof')
    def tan(w, u0, u1, o=0., red=True):
        w.face(u0, u1, .95, H, o, 'tntan'); w.face(u0, u1, 0, .95, o, 'tnbkbr')
        if o: w.box(u0, u1, 0, H, 0, o, 'tntan', front=False)
        w.box(u0, u1, H - .12, H + .05, o, o + .1, 'tncap')
        if red: w.box(u0, u1, 4.35, 4.68, o, o + .07, 'tnmaroon' if red == 1 else 'tnkfcr')
    # ---- south: door and window under a hung canopy, the black corner tower with the round sign, pink base
    w = S(WX, X, Z); u = lambda x: x - WX; tan(w, 0, u(-378.8), 0., 2); w.face(u(-378.8), 13., 0, 6., 0, 'tnkfcb')
    if not far:
        wn(w, u(-382.0), .0, 1.35, 2.2, 1, 1, .03, 'tnkfcb', **SH); wn(w, u(-379.9), 1.05, 1.8, 1.15, 1, 1, .03, 'tnkfcb', **SH); wn(w, u(-386.4), 1., 2.6, 1.3, 2, 1, .03, 'tnframe', **SH); hung(w, u(-383.1), u(-378.9), 2.4, 1.1, 2)
    hung(w, u(-379.), 13. + 1.2, 2.5, 1.2); w.box(u(-378.1), 13.06, 0, 2.5, 0, .06, 'tnpink', always=True)
    if not far: w.box(u(-377.4), u(-376.3), 1.0, 2.15, .06, .10, 'tnhole'); w.box(u(-377.2), u(-376.5), 1.05, 2.05, .10, .115, 'tnframe')
    bkdisc(w, u(-377.1), 4.75, 1.02, .02)
    # ---- east
    w = E(340.2, Z, X); z = lambda v: Z - v; tan(w, 0, w.L); w.box(0, 2.7, 0, 6., 0, .03, 'tnkfcb', always=True); w.box(0, 1.95, 0, 2.5, .03, .07, 'tnpink', always=True); hung(w, -1.2, 3.3, 2.5, 1.2, 2)
    w.box(z(356.75), z(353.4), 2.5, 6.05, 0, .5, 'tnkfcb', always=True); bkdisc(w, z(355.05), 4.7, 1.05, .5)
    w.box(z(353.35), z(347.7), 2.6, 3.5, 0, .06, 'tnbkbr', always=True)
    hung(w, z(362.3) + .5, z(353.3), 2.35, 1.1, 5)
    if not far:
        w.box(z(355.4), z(347.6), 2.3, 2.42, 0, .75, 'tnframe'); w.text('HOME OF THE WHOPPER', z(351.4), 2.44, .62, .5, .58, 'tncap', 'Arial', 'black'); w.box(.5, 1.5, 1.1, 2.1, .07, .10, 'tnhole')
        for a, m in ((361., 1.3), (359.2, 1.1), (357.7, 1.1)): wn(w, z(a), .9, m, 1.35, 1, 1, .03, 'tnkfcb', **SH)
        w.box(z(347.4), z(346.3), 0, 2.1, .0, .05, 'tnslab'); [w.box(z(a) - .22, z(a) + .22, 2.75, 3.0, 0, .3, 'tnframe') for a in (346.1, 341.7)]
        w.box(0, w.L, H - .12, H + .05, 0, .1, 'tncap'); w.face(z(357.) + 3.7, w.L, 4.30, 4.72, .072, 'tntan')
    # ---- west: two bays that stand out, glass and canopies between, the black sign block, service window
    w = W(356., Z, WX); tan(w, 0, w.L, 0., 2); w2 = W(340.2, 356., -389.7); tan(w2, 0, w2.L, 0., 2); n = b.side(-389.7, 352., WX, 356., 's'); n.face(0, 1.1, 0, H, 0, 'tntan')
    if not far:
        wn(w, 2.6, .5, 3.6, 1.75, 3, 1, .03, 'tnframe', **SH); hung(w, .4, 4.8, 2.45, 1.2, 3); wn(w2, 13., .5, 2.8, 1.75, 2, 1, .03, 'tnframe', **SH); hung(w2, 11.3, 14.7, 2.45, 1.2, 2); wn(w2, 9.6, 1., 1.3, 1.2, 1, 1, .03, 'tnframe', **SH)
    w2.box(6.3, 9., 0, 6., 0, .4, 'tnkfcb', always=True); bkdisc(w2, 7.65, 4.7, 1.0, .4); hung(w2, 6., 9.3, 2.45, 1.4)
    w = b.side(-389.7, 340.2, X, 342., 'n'); tan(w, 0, w.L, 0., False)                       # north: not seen
    # ---- the towers behind
    for x0, z0, x1, z1 in ((-378.8, 361.7, X, Z), ): T = rect(x0, z0, x1, z1); [b.side(x0, z0, x1, z1, n_).face(0, x1 - x0 if n_ == 'n' else z1 - z0, R, 6., 0, 'tnkfcb') for n_ in 'nw']; b.top(T, 6., 'tnkfcb')
    b.box(X - .2, H, 355.07, .4, 1.1, 3.35, 'tnkfcb'); b.box(-389.5, H, 348.35, .4, 1.05, 2.7, 'tnkfcb')
    if not far: units(b, [(-380.8, 347.7, 2., 1.6, 1.5), (-383.3, 354.2, 1.6, 1.8, 1.), (-383., 360.7, 1.2, 1.2, 1.), (-386., 349., 1., 1., .8), (-382.5, 344.6, 1., 1., .8)], R)

# ================================================================ Walgreens, 531 East 400 South
mat('tnbrick', (.27, .098, .055), .88, 'brick', 2., course=.075, block=.24, joint=.010, js=-.35, grime=.35, alt=(.20, .068, .040), var=.25); mat('tncream', (.47, .43, .335), .85, 'plaster', 2.8, course=2.4, block=9999., joint=.02, js=.3, grime=.3); mat('tnawn', (.078, .122, .103), .5, 'metal', 2., course=0, metal=.1); mat('tnawl', (.11, .165, .14), .5, 'metal', 2., metal=.1); mat('tnsand', (.33, .27, .195), .85, 'plaster', 2.6, grime=.3); mat('tnscript', (.32, .014, .026), .45, 'none', 2.); mat('tnmort', (.016, .05, .22), .45, 'none', 2.); mat('tnpost', (.055, .06, .065), .6, 'none', 2.)
def awning(w, u0, u1, y0, y1, d, m='tnawn', rib='tnawl', step=.42, front=.0, ends=True):
    """A sheet metal awning with standing seams."""
    w.quad([(u0, y0, d), (u1, y0, d), (u1, y1, 0), (u0, y1, 0)], (0, d, y1 - y0) if False else w.N(0, .8, .6), m)
    w.quad([(u1, y0, d - .01), (u0, y0, d - .01), (u0, y1 - .03, 0), (u1, y1 - .03, 0)], (0, -1, 0), m, ao=.6)
    if w.s.lod: return
    n = max(1, round((u1 - u0) / step))
    for i in range(n + 1): u = u0 + (u1 - u0) * i / n; w.s.bar(w.p(u, y0 + .02, d), w.p(u, y1 + .02, .02), .022, rib)
    if ends: [w.poly([(u, y0), (u + .001, y0), (u, y1)], 0, m) if False else w.s.tri([w.p(u, y0, 0), w.p(u, y0, d), w.p(u, y1, 0)], w.N(e, 0, 0), m) for u, e in ((u0, -1), (u1, 1))]
def between(b, p, q):
    """The wall from p to q as seen from outside, p at its left."""
    for w in b.walls([p, q, ((p[0] + q[0]) / 2 - (q[1] - p[1]) * -1. * .5, (p[1] + q[1]) / 2 - (q[0] - p[0]) * .5)]):
        if math.hypot(w.a[0] - p[0], w.a[1] - p[1]) < .01 or math.hypot(w.p(w.L, 0)[0] - q[0], w.p(w.L, 0)[2] - q[1]) < .01 and math.hypot(w.a[0] - p[0], w.a[1] - p[1]) < .01: return w
def walgreens(b):
    far = b.lod; X0, X1, Z0, Z1 = -494.4, -462.4, 304.8, 347.0; XT, ZT = -490.4, 343.4; R = lambda z: 5.5 + (z - 305) * .018; H = 7.15
    P = [(X0, 309.6), (-489.9, Z0), (X1, Z0), (X1, Z1), (XT, Z1), (X0, ZT)]; b.quad([(X0, 5.5, Z0), (X0, 6.25, Z1), (X1, 6.25, Z1), (X1, 5.5, Z0)], (0, 1, 0), 'tnroof') if False else b.top(P, 6., 'tnroof')
    def brick(w, a, c, h, band=4.9):
        w.face(a, c, 0, .85, 0, 'tnsand'); w.face(a, c, .85, h, 0, 'tnbrick'); w.box(a, c, h - .05, h + .08, -.25, .06, 'tncream', always=True)
        if band: w.face(a, c, band, band + .4, .015, 'tnsand')
    def lamp(w, u, y=2.3):
        if not far: w.box(u - .11, u + .11, y, y + .85, 0, .2, 'tnframe')
    # ---- south: cream wall, three striped awnings, red letters; brick to the east with a cream pier
    w = b.side(-488.6, Z1 - 4, X1, Z1, 's'); u = lambda x: x + 488.6; C = u(-469.6)
    w.face(0, C, 0, H, 0, 'tncream'); w.box(0, C, H - .35, H, 0, .12, 'tncream', always=True); w.box(0, C, H, H + .06, -.3, .16, 'tncap'); brick(w, C, w.L, 6.45, 4.2); w.box(u(-466.6), u(-465.7), 0, 4.2, 0, .12, 'tncream')
    for a, c in ((-487.4, -482.0), (-481.4, -475.9), (-475.5, -469.9)):
        awning(w, u(a), u(c), 2.8, 4.05, 1.3)
        w.face(u(a) + .25, u(c) - .25, 1.25, 3.3, .02, 'tnkfcb', Pat(u(c) - u(a) - .5, 2.05, .06, u(c) - u(a) - .56, .06, 1.99, .1, 0, 3, 1, **SH), 1, 1); w.face(u(a) + .25, u(c) - .25, .0, 1.2, .02, 'tnbrick'); w.box(u(a) + .2, u(c) - .2, 1.17, 1.27, 0, .08, 'tnsand')
    [lamp(w, u(x)) for x in (-487.9, -481.7, -475.7, -469.75)]
    if not far: w.text('Walgreens', u(-476.2), 5.35, 1.0, .02, .16, 'tnkfcr', 'Brush Script MT', 'normal'); w.text('PHARMACY', u(-478.2), 4.35, .5, .02, .12, 'tnkfcr', 'Arial', 'black'); w.text('PHOTO', u(-473.7), 4.35, .5, .02, .12, 'tnkfcr', 'Arial', 'black')
    # ---- entrance tower: two brick piers, the big window with the sign, a cream head; awning round it
    t = between(b, (X0, ZT), (XT, Z1)); q = b.side(XT, Z1 - 4, -488.6, Z1, 's'); v = b.side(X0, 341.2, X0 + 4, ZT, 'w'); L = t.L; T = 8.0
    for w_, a, c in ((t, 0, L), (q, 0, 1.8), (v, 0, 2.2)): w_.face(a, c, 0, .85, 0, 'tnsand') if w_ is not t else None; w_.face(a, c, .85 if w_ is not t else 0, T - .55, 0, 'tnbrick'); w_.box(a - .08, c + .08, T - .55, T, 0, .12, 'tncream', always=True); w_.box(a - .12, c + .12, T, T + .08, -.2, .2, 'tncap')
    K = [(X0, 341.2), (X0, ZT), (XT, Z1), (-488.6, Z1), (-488.6, 341.2)]; b.top(K, T, 'tnroof'); b.side(X0, 341.2, -488.6, Z1, 'e').face(0, Z1 - 341.2, 6., T, 0, 'tnbrick'); b.side(X0, 341.2, -488.6, Z1, 'n').face(0, 5.8, 6., T, 0, 'tnbrick')
    t.box(.5, L - .5, 4.15, 7.0, 0, .05, 'tnsand'); wn(t, L / 2, 4.25, L - 1.15, 2.65, 4, 3, .06, 'tnframe', **{**SH, 'glass': (.42, .52, .54), 'mirror': .2}); 
    awning(t, -.4, L + .45, 2.95, 3.98, 1.35, ends=False); awning(q, -.35, 1.75, 2.95, 3.98, 1.35, ends=False); awning(v, .0, 2.5, 2.95, 3.98, 1.35, ends=False)
    t.face(.35, L - .35, 0, 2.95, .02, 'tnkfcb', Pat(L - .7, 2.95, .05, L - .75, .05, 2.2, .1, 0, 4, 1, **{**SH, 'fw': .09}), 1, 1); wn(q, .95, .75, .85, 2.0, 1, 1, .02, 'tnsand', **SH); lamp(q, 1.65)
    if not far: 
        # the blue mortar with a white blossom branch behind the big window, the house number and the dark posts: the user's photograph of 24 December
        c = L / 2; t.poly([(c - .42, 4.6), (c + .42, 4.6), (c + .36, 4.8), (c + .5, 5.15), (c + .56, 5.8), (c + .72, 6.15), (c - .72, 6.15), (c - .56, 5.8), (c - .5, 5.15), (c - .36, 4.8)], .075, 'tnmort'); t.poly([(c - .78, 6.1), (c - .5, 6.1), (c - .62, 6.62), (c - .82, 6.7)], .075, 'tnmort')
        for x, y in ((-.18, 4.95), (.02, 5.02), (.14, 5.2), (.2, 5.45), (.26, 5.7), (.34, 5.95)): t.poly(ell(c + x, y, .075, .075, 6), .085, 'tnframe')
        for x, y in ((.42, 6.3), (.56, 6.45), (.62, 6.62)): t.poly(ell(c + x, y, .06, .06, 6), .085, 'tnscript')
        t.text('531', c, 2.4, .24, .05, .06, 'tnframe', 'Arial', 'bold')
        for o, k, n_ in ((t, 0, 5), (w, u(-487.2), 7)):
            for i in range(n_): p = o.p(k + .3 + i * ((L - .6) / 4 if o is t else 2.75), 0, 2.0); y = G(p[0], p[2]) - 1311.2; b.lathe(p[0], p[2], [(.075, y - .1), (.075, y + 1.0), (.045, y + 1.08), (.005, y + 1.1)], 'tnpost', 8)
    # ---- west: cream over brick piers, a long awning; brick to the north
    w = b.side(X0, 309.6, X0 + 4, 341.2, 'w'); z = lambda v: v - 309.6; M = z(320.5); brick(w, 0, M, 6.2); w.face(M, w.L, 0, .85, 0, 'tnsand'); w.face(M, w.L, .85, 2.9, 0, 'tnbrick'); w.face(M, w.L, 2.9, 6.2, 0, 'tncream'); w.box(M, w.L, 6.2 - .3, 6.25, -.25, .1, 'tncream', always=True)
    awning(w, M, w.L + .1, 2.95, 3.98, 1.35, step=.5)
    for i in range(5):
        a = M + .5 + i * 4.1
        if not far: w.box(a - .45, a, 0, 2.9, 0, .12, 'tncream'); wn(w, a + 1.75, 1.2, 2.9, 1.65, 3, 1, .02, 'tnkfcb', **SH)
    if not far: w.text('Walgreens', z(333.), 5.0, .8, .02, .14, 'tnscript', 'Brush Script MT', 'normal'); w.text('PHARMACY  PHOTO', z(333.), 4.35, .35, .02, .1, 'tnscript', 'Arial', 'black')
    # ---- east: long blank brick with a sand band; the drive-through room on its north end
    w = b.side(X1 - 4, Z0, X1, Z1, 'e'); brick(w, 0, w.L, 6.4); w.box(.0, .9, 0, 6.4, 0, .1, 'tnbrick'); (w.box(26., 26.8, 0, 1.6, 0, .4, 'tnframe') if not far else None)
    D = rect(X1, 307.4, -456.8, 316.3); b.top(D, 5.45, 'tnroof')
    for n_ in 'nes': q = b.side(X1, 307.4, -456.8, 316.3, n_); q.face(0, q.L, 3.4, 6.1, 0, 'tnbrick'); q.face(0, q.L, 4.9, 5.3, .015, 'tnsand'); q.box(0, q.L, 6.05, 6.18, -.25, .06, 'tncream', always=True); [q.box(a, a + .8, 0, 3.4, -.8, 0, 'tnbrick', always=True) for a in (0, q.L - .8)]
    b.top(D, 3.4, 'tndark', down=True, ao=.5)
    q = b.side(X1, 307.4, -456.8, 316.3, 's'); awning(q, .1, q.L, 3.0, 4.2, 1.2); (q.text('DRIVE THRU', q.L / 2, 3.15, .3, 1.1, 1.22, 'tnkfcr', 'Arial', 'black') if not far else None)
    # ---- north, chamfer: not seen, brick
    for w in (b.side(-489.9, Z0, X1, Z0 + 4, 'n'), between(b, (-489.9, Z0), (X0, 309.6))): brick(w, 0, w.L, 6.2)
    if not far:
        w = b.side(-489.9, Z0, X1, Z0 + 4, 'n'); w.box(20.0, 23.8, 2.6, 2.8, 0, 1.6, 'tnfascia')
        units(b, [(-484.4, 337.4, 3.4, 2.4, 1.6), (-468.2, 343.2, 1.4, 2., 1.3), (-466.2, 333., 1.5, 3., 1.5), (-473.4, 326.6, 2.8, 2.2, 1.6), (-483.2, 317., 3., 1.6, 1.4), (-471.8, 315.4, 1.2, 1.2, 1.4), (-466.8, 310.2, 3.4, 2., 1.4), (-481.8, 310.2, 1.2, 2., 1.2)], 6.)

# ================================================================ Healing Mountain and Vara, 363 South 500 East
mat('tnbrickd', (.215, .078, .050), .88, 'brick', 2., course=.075, block=.24, joint=.010, js=-.45, grime=.4, alt=(.15, .052, .036), var=.3)
def healing(b):
    far = b.lod; H = 5.75; P = [(-548.3, 293.4), (-530.4, 293.4), (-530.4, 298.05), (-524.2, 298.05), (-524.2, 323.6), (-533.4, 323.6), (-533.4, 327.8), (-539.1, 327.8), (-539.1, 323.6), (-548.3, 323.6)]
    b.top(P, 5.6, 'tnroof')
    for w in b.walls(P): w.face(0, w.L, 0, H, 0, 'tnbrickd'); w.box(0, w.L, H - .12, H + .08, -.2, .07, 'tnfascia' if w.n[0] < -.9 and w.L > 20 else 'tnframe', always=True)
    S = lambda x0, x1, z: b.side(x0, z - 4, x1, z, 's'); E = lambda z0, z1, x: b.side(x - 4, z0, x, z1, 'e'); slit = lambda w, u, y0=1.5, y1=4.6, W=.42: wn(w, u, y0, W, y1 - y0, 1, 2, .02, 'tnframe') if not far else None
    w = b.side(-548.3, 293.4, -544., 323.6, 'w')
    for z in (320.9, 311.2, 306.7, 301.9, 300.4, 298.8, 297.3): slit(w, z - 293.4)
    w = S(-548.3, -539.1, 323.6)
    if not far:
        w.box(.4, 4.5, 4.6, 5.55, 0, .14, 'tnframe'); w.text('HEALING MOUNTAIN', 2.7, 5.13, .27, .14, .16, 'tnbkblue'); w.text('MASSAGE SCHOOL', 2.7, 4.74, .27, .14, .16, 'tnbkblue'); w.poly([(.62, 4.78), (1.15, 4.78), (.88, 5.38)], .15, 'tnbkblue')
        for a in (2.1, 5.9): w.box(a, a + .85, 2., 4.55, 0, .06, 'tnframe'); w.poly(ell(a + .42, 3.4, .22, .7, 10), .07, 'tnunit')
        w.box(7.2, 9.1, 2.75, 2.95, 0, 1.6, 'tnbrown')
    w = S(-539.1, -533.4, 327.8); w.box(0, 5.7, 4.65, 5.65, 0, .12, 'tnfascia'); w.face(.1, 5.6, .9, 4.65, .03, 'tnframe')
    if not far: w.text('VARA', 1.9, 4.86, .58, .12, .15, 'tnframe', 'Segoe UI', 'normal'); w.text('SALON', 4.3, 5.18, .27, .12, .15, 'tnframe', 'Segoe UI', 'normal'); w.text('SUITES', 4.3, 4.83, .27, .12, .15, 'tnframe', 'Segoe UI', 'normal')
    w = S(-533.4, -524.2, 323.6); w.face(.3, 2.6, 0, 3., .02, 'tnkfcb'); w.box(.1, 2.9, 3., 3.2, 0, 1.4, 'tnframe', always=True); (wn(w, 1.4, .05, 1.9, 2.4, 2, 1, .03, 'tnframe', **SH) if not far else None); slit(w, 6.1, 1.2, 4.2, .55)
    w = E(298.05, 323.6, -524.2); [slit(w, 323.6 - z, 1.4, 4.4, .5) for z in (321., 317.6)]
    # the glazed porch on the east side under a flat white roof that rises outwards
    x0, x1, z0, z1 = -524.2, -520.65, 306., 313.2
    for n_ in 'nes': q = b.side(x0, z0, x1, z1, n_); q.face(0, q.L, 0, 4.5, 0, 'tnframe', Pat(q.L / 3, 4.5, .1, q.L / 3 - .1, .3, 4.2, .1, 0, 1, 2, **SH), 3, 1)
    b.quad([(x0, 4.75, z0 - .6), (x0, 4.75, z1 + 1.), (x1 + 1., 5.1, z1 + 1.), (x1 + 1., 5.1, z0 - .6)], (0, 1, 0), 'tnframe'); b.quad([(x0, 4.55, z1 + 1.), (x0, 4.55, z0 - .6), (x1 + 1., 4.85, z0 - .6), (x1 + 1., 4.85, z1 + 1.)], (0, -1, 0), 'tnframe')
    for za, n in ((z1 + 1., 1), (z0 - .6, -1)): b.quad([(x0, 4.55, za), (x1 + 1., 4.85, za), (x1 + 1., 5.1, za), (x0, 4.75, za)], (0, 0, n), 'tnframe')
    b.quad([(x1 + 1., 4.85, z1 + 1.), (x1 + 1., 4.85, z0 - .6), (x1 + 1., 5.1, z0 - .6), (x1 + 1., 5.1, z1 + 1.)], (1, 0, 0), 'tnframe')
    if not far: units(b, [(-540., 298., 1.4, 3., 1.1), (-534.2, 307.4, 2.6, 1.8, 1.6), (-537.3, 314., 2., 3., 1.), (-528., 305.2, 1.4, 1.4, 1.5), (-529., 317.2, 2., 1.5, 1.5), (-543., 319., 1., 1.4, 1.2), (-531., 315., 1.4, 1., .8)], 5.6)

# ================================================================ Jimmy John's, 605 East 400 South
mat('tnjgrey', (.30, .30, .31), .8, 'plaster', 2.8, grime=.25); mat('tnjlt', (.40, .41, .42), .8, 'plaster', 2.8, grime=.2); mat('tnjdark', (.045, .045, .05), .8, 'plaster', 2.8, grime=.3); mat('tnjawn', (.018, .018, .02), .6, 'metal', 2.); mat('tnjred', (.42, .035, .03), .55, 'none', 2.); mat('tnjpale', (.55, .54, .50), .6, 'none', 2.)
def jjmark(w, u, v, r, o):
    if w.s.lod: return
    w.disc(u, v, r, o, o + .1, 'tnunit', 20); w.poly(ell(u, v, r * .82, r * .82, 20), o + .11, 'tnfascia'); w.poly(ell(u, v, r * .62, r * .62, 16), o + .12, 'tnframe'); w.text('JJ', u, v - r * .3, r * .62, o + .12, o + .14, 'tnjred', 'Rockwell', 'bold')
def jimmyjohns(b):
    far = b.lod; X0, X1, Z0, Z1 = -302.3, -291.2, 357.8, 369.0; H = 4.95; b.top(rect(X0, Z0, X1, Z1), 4.55, 'tnroof')
    for n in 'nesw':
        w = b.side(X0, Z0, X1, Z1, n); L = w.L; front = n in 'sw'; w.face(0, L, 0, 1.0, 0, 'tnjgrey'); w.face(0, L, 1.0, 3.45, 0, 'tnjdark' if front else 'tnjgrey'); w.face(0, L, 3.45, H, 0, 'tnjlt'); w.box(0, L, H, H + .07, -.25, .05, 'tnfascia', always=True)
        if front: w.box(0, L, 3.4, 3.55, 0, .06, 'tnjdark')
    s = b.side(X0, Z0, X1, Z1, 's'); u = lambda x: x - X0
    s.box(.4, 10.9, 3.55, 4.95, 0, .12, 'tnjlt', always=True)
    def awning_(w, a, c, d=1.35):
        w.quad([(a, 2.75, d), (c, 2.75, d), (c, 3.45, 0), (a, 3.45, 0)], w.N(0, .85, .5), 'tnjawn'); w.quad([(c, 2.75, d - .01), (a, 2.75, d - .01), (a, 3.4, 0), (c, 3.4, 0)], (0, -1, 0), 'tnjawn', ao=.6); w.box(a, c, 2.6, 2.77, d - .02, d + .02, 'tnjred', always=True)
        for k, e in ((a, -1), (c, 1)): w.s.tri([w.p(k, 2.75, 0), w.p(k, 2.75, d), w.p(k, 3.45, 0)], w.N(e, 0, 0), 'tnjawn')
        if not far:
            for i in range(int((c - a) / 1.15)): w.box(a + .25 + i * 1.15, a + 1.0 + i * 1.15, 2.655, 2.715, d + .02, d + .03, 'tnjpale')
    awning_(s, 0, 11.1); w = b.side(X0, Z0, X1, Z1, 'w'); awning_(w, 6.2, 11.2)
    for a, c, y0, n_ in ((.15, 7.7, 1.0, 5), (9.6, 10.95, .05, 2)): s.face(a, c, y0, 2.45, .03, 'tnkfcb', Pat(c - a, 2.45 - y0, .05, c - a - .05, .05, 2.4 - y0, .08, 0, n_, 1, **SH), 1, 1)
    s.face(7.9, 9.5, 1.0, 2.6, .02, 'tnjgrey'); w.face(5.6, 11.05, 1.0, 2.45, .03, 'tnkfcb', Pat(5.45, 1.45, .05, 5.4, .05, 1.4, .08, 0, 4, 1, **SH), 1, 1); w.box(.6, 3.6, 2.45, 2.75, 0, 1.5, 'tnjawn', always=True)
    if not far:
        jjmark(s, u(-299.35), 4.25, .42, .13); s.text("JIMMY JOHN'S", u(-296.0), 4.0, .52, .13, .3, 'tnframe', 'Rockwell', 'bold'); s.text('FREE SMELLS', 2.9, 1.75, .17, .05, .06, 'tnjred', 'Arial', 'normal'); jjmark(b.side(X0, Z0, X1, Z1, 'e'), 1.2, 4.2, .4, 0)
        [w.box(a, a + .14, 2.85, 3.2, 0, .14, 'tnunit') for a in (3.9, 5.2)]
        # the annexe ladder on the east side, patio rail and two parasols
        e = b.side(X0, Z0, X1, Z1, 'e'); [e.box(a, a + .05, .4, 5.6, .15, .2, 'tnfascia') for a in (4.0, 4.5)]; [e.box(4.05, 4.5, .6 + i * .4, .64 + i * .4, .15, .19, 'tnfascia') for i in range(12)]; units(b, [(-297.2, 361., 2.2, 1.3, 1.1)], 4.55)
        R = [(-299.6, 369.2), (-299.6, 372.3), (-288.4, 372.3), (-288.4, 366.)]
        for p, q in zip(R, R[1:]):
            L = math.hypot(q[0] - p[0], q[1] - p[1]); g = [G(*p) - 1315.4, G(*q) - 1315.4]; [b.bar((p[0], g[0] + h, p[1]), (q[0], g[1] + h, q[1]), .025, 'tnfascia') for h in (.12, .95)]
            for i in range(int(L / .14)): t = i * .14 / L; x, z, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, g[0] + (g[1] - g[0]) * t; b.quad([(x - .01, y + .12, z - .01), (x + .01, y + .12, z + .01), (x + .01, y + .95, z + .01), (x - .01, y + .95, z - .01)], (.7, 0, .7) if L < 6 and p[0] == q[0] else (0, 0, 1), 'tnfascia')
        for x in (-295.4, -291.4):
            z, y = 370.9, G(x, 370.9) - 1315.4; b.bar((x, y, z), (x, y + 2.55, z), .025, 'tnunit'); b.box(x, y, z, .55, .06, .55, 'tnfascia', 'tnfascia'); b.box(x, y + .7, z, .8, .05, .8, 'tnfascia', 'tnfascia')
            for i in range(8): a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4; p, q = [(x + 1.25 * math.cos(a), y + 2.05, z + 1.25 * math.sin(a)) for a in (a0, a1)]; m = (a0 + a1) / 2; b.tri([p, q, (x, y + 2.6, z)], (.4 * math.cos(m), .9, .4 * math.sin(m)), 'tnjawn'); b.tri([q, p, (x, y + 2.58, z)], (0, -1, 0), 'tnjawn'); b.quad([(p[0], y + 1.9, p[2]), (q[0], y + 1.9, q[2]), q, p], (math.cos(m), 0, math.sin(m)), 'tnjred')
    # the old ice cream cone, painted black, on its sign at the corner of 600 East
    x0, x1, z0, z1 = -306.4, -305.75, 364.0, 369.6; g = -.05
    b.extrude([(x0, 364.6), (x1, 364.6), (x1, 367.4), (x0, 367.4)], g, 3.3, 'tnjgrey')
    P = [(x0 - .15, 363.9), (x1 + .15, 363.9)] + [((x0 + x1) / 2 + .475 * math.cos(t), 369.1 + .5 * math.sin(t)) for t in (.0, .5, 1.05, 1.57, 2.1, 2.64, 3.14)]
    b.extrude(P, 3.0, 4.55, 'tnjawn', 'tnjawn'); b.top(P, 3.0, 'tnjawn', down=True)
    cx, cz = (x0 + x1) / 2, 365.4; n = 6 if far else 14; prof = [(4.5, .16), (5.8, .5), (6.05, .62), (6.5, .74), (6.72, .8), (6.8, .7)]
    def lathe(prof, cx, cz, m, dz=0.):
        for (ya, ra), (yb, rb) in zip(prof, prof[1:]):
            for i in range(n):
                a, c = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m_ = (a + c) / 2; q = [(cx + ra * math.cos(a), ya, cz + ra * math.sin(a)), (cx + ra * math.cos(c), ya, cz + ra * math.sin(c)), (cx + rb * math.cos(c), yb, cz + rb * math.sin(c)), (cx + rb * math.cos(a), yb, cz + rb * math.sin(a))]
                b.quad(q, (math.cos(m_), (ra - rb) / max(.05, yb - ya) * .8, math.sin(m_)), m)
    lathe(prof, cx, cz, 'tnjawn')
    for zz, yy, r in ((365.75, 7.25, .85), (364.75, 6.95, .72)): lathe([(yy + r * math.sin(t), max(.01, r * math.cos(t))) for t in ((-.7, .3, 1., 1.57) if far else (-.8, -.4, 0, .4, .8, 1.2, 1.57))], cx, zz, 'tnjawn')
    if not far:
        for i in range(7): y = 4.7 + i * .16; lathe([(y, .17 + (y - 4.5) * .27), (y + .05, .21 + (y - 4.5) * .27)], cx, cz, 'tnjawn')
        for n_ in 'we':
            q = b.side(x0 - .15, 363.9, x1 + .15, 369.1, n_); k = q.L / 2; sgn = -1; jjmark(q, k - 1.45, 3.78, .5, .01); q.text('JIMMY', k + .75, 3.85, .5, .01, .05, 'tnframe', 'Rockwell', 'bold'); q.text("JOHN'S", k + .75, 3.22, .5, .01, .05, 'tnframe', 'Rockwell', 'bold')
# ================================================================ Taco Bell, 621 East 400 South
mat('tntbw', (.40, .42, .39), .85, 'plaster', 2.6, grime=.25); mat('tntbd', (.050, .056, .060), .85, 'plaster', 2.6, grime=.3); mat('tntbg', (.115, .125, .125), .8, 'plaster', 2.6, grime=.25); mat('tntile', (.50, .185, .085), .8, 'metal', 2., course=.30, block=.26, joint=.035, js=.55, grime=.25, alt=(.42, .15, .07), var=.25); mat('tnbell', (.10, .035, .17), .5, 'none', 2.)
def bellmark(w, u, v, h, o):
    W = h * .42; w.box(u - W, u + W, v, v + h * .55, 0, o, 'tnbell'); w.poly(ell(u, v + h * .55, W, h * .45, 14), o, 'tnbell'); w.edge(ell(u, v + h * .55, W, h * .45, 14), 0, o, 'tnbell'); w.poly([(x, y) for x, y in ell(u - W * .1, v + h * .5, W * .62, h * .2, 12)], o + .01, 'tnframe')
def portal(b, w, u, W, d, yo, top, dw, door, sign=True):
    """An arched portal standing d in front of the wall: two piers, an arched head with a thick dark rim."""
    far = b.lod; n = 5 if far else 12; ys = top - 1.05; R = [(u + W / 2 * math.cos(t), ys + 1.05 * math.sin(t)) for t in [math.pi * i / n for i in range(n + 1)]]
    for a, c in ((u - W / 2, u - dw / 2), (u + dw / 2, u + W / 2)): w.box(a, c, 0, yo, 0, d, 'tntbw', always=True); w.box(a - .03, c + .03, 0, .95, 0, d + .04, 'tntbd', always=True)
    w.poly([(u - W / 2, yo), (u + W / 2, yo)] + R, d, 'tntbw'); w.quad([(u - dw / 2, yo, 0), (u + dw / 2, yo, 0), (u + dw / 2, yo, d), (u - dw / 2, yo, d)], (0, -1, 0), 'tntbw', ao=.6)
    S = [(u + W / 2 - .06, yo - .2)] + [(u + (W / 2 - .06) * math.cos(t), ys + .99 * math.sin(t)) for t in [math.pi * i / n for i in range(n + 1)]] + [(u - W / 2 + .06, yo - .2)]; O = [(u + W / 2 + .22, yo - .2)] + [(u + (W / 2 + .22) * math.cos(t), ys + 1.27 * math.sin(t)) for t in [math.pi * i / n for i in range(n + 1)]] + [(u - W / 2 - .22, yo - .2)]
    for (p, q, r_, s) in zip(S, S[1:], O[1:], O):
        w.quad([(s[0], s[1], d + .1), (r_[0], r_[1], d + .1), (q[0], q[1], d + .1), (p[0], p[1], d + .1)], w.N(0, 0, 1), 'tntbd'); m = (s[0] + r_[0] - 2 * u, s[1] + r_[1] - 2 * ys if s[1] > ys + .01 or r_[1] > ys + .01 else 0.)
        w.quad([(s[0], s[1], d + .1), (r_[0], r_[1], d + .1), (r_[0], r_[1], -1.6), (s[0], s[1], -1.6)], w.N(m[0], m[1], 0), 'tntbd')
    wn(w, u, .05, dw, yo - .08, 2 if door else 1, 1, .04, 'tnkfcb', **SH) if not far else w.face(u - dw / 2, u + dw / 2, 0, yo, .04, 'tnkfcb')
    if sign and not far: bellmark(w, u, yo + .75, .95, d + .08); w.text('TACO BELL', u, yo + .28, .3, d + .02, d + .14, 'tnfascia', 'Arial', 'black')
def tacobell(b):
    far = b.lod; E0, E1, F0, F1 = -264.6, -252.2, 349.7, 367.3; X0, X1, Z0, Z1 = -263.5, -253.3, 350.4, 366.1; r0, r1, s0, s1 = -262.7, -254.1, 351.3, 365.1; T = 5.25
    b.top(rect(r0 + .5, s0 + .4, r1 - .5, s1 - .5), 4.55, 'tnroof')
    for n, sl in (('n', .9), ('e', 1.9), ('s', 2.2), ('w', 1.9)):
        w = b.side(E0, F0, E1, F1, n); L = w.L; w.face(0, L, 2.95, 3.12, 0, 'tntbw'); w.face(0, L, 3.12, 3.7, 0, 'tntbg'); w.box(0, L, 3.68, 3.85, -.1, .08, 'tntbw', always=True); w.face(0, L, 2.9, 2.95, 0, 'tntbw')
        q = b.side(r0, s0, r1, s1, n); a, c = w.p(0, 3.85, 0), w.p(L, 3.85, 0); e, f = q.p(0, 4.85, 0), q.p(q.L, 4.85, 0); b.quad([a, c, f, e], (w.n[0] * .6, .8, w.n[1] * .6), 'tntile'); q.box(0, q.L, 4.82, T, -.5, .12, 'tntbd', always=True)
        v = b.side(X0, Z0, X1, Z1, n); v.face(0, v.L, 0, .95, 0, 'tntbd'); v.face(0, v.L, .95, 2.95, 0, 'tntbg' if n in 'n' else 'tntbw')
    b.top(rect(E0, F0, E1, F1), 2.95, 'tntbw', down=True, ao=.7)
    s, e, w = b.side(X0, Z0, X1, Z1, 's'), b.side(X0, Z0, X1, Z1, 'e'), b.side(X0, Z0, X1, Z1, 'w'); us = lambda x: x - X0; ue = lambda z: Z1 - z; uw = lambda z: z - Z0
    portal(b, s, us(-259.2), 3.9, 1.3, 2.75, 5.35, 2.0, True); portal(b, e, ue(359.0), 3.7, 1.15, 2.6, 4.8, 1.35, True); portal(b, w, uw(357.7), 3.7, 1.5, 2.45, 4.8, 1.0, False)
    for q, a, c, m in ((s, us(-256.2), us(-254.35), 2), (s, us(-263.1), us(-261.5), 2), (e, .45, 3.3, 3), (e, 3.7, 4.6, 1), (w, uw(361.0), uw(365.8), 4)): q.face(a, c, .55 if q is s else .95, 2.8, .03, 'tnkfcb', Pat(c - a, 2.8 - (.55 if q is s else .95), .05, c - a - .05, .05, 2.75 - (.55 if q is s else .95), .1, 0, m, 1, **SH), 1, 1)
    if not far: s.box(us(-255.6), us(-254.75), 1.0, 2.3, .03, .1, 'tnbkblue'); s.box(us(-261.0), us(-260.55), 1.95, 2.5, .03, .06, 'tnorange'); [q.box(q.L - 5.2 if q is e else .4, q.L - .4 if q is e else 4.6, .95, 1.1, 0, .12, 'tntbd') for q in (e, w)]; units(b, [(-258.9, 355.5, 2.4, 2.6, 1.75), (-258.0, 363.2, 2.2, 3.2, 1.95), (-256.2, 356., 1., 1., 1.1), (-259.8, 360.1, 1., .8, .9)], 4.55)
    # cold store at the back
    b.extrude(rect(-260.2, 343.5, -257.3, Z0), 0, 3.0, 'tntbw', 'tnroof')
# ================================================================ The block with Massage Envy and T-Mobile, 655 and 665 East 400 South
mat('tnsnd', (.40, .285, .155), .88, 'plaster', 2.6, course=3.1, block=9999., joint=.025, js=.45, grime=.3); mat('tnochre', (.285, .19, .082), .88, 'plaster', 2.6, grime=.3); mat('tnsndcap', (.47, .37, .23), .85, 'plaster', 2.6, grime=.3); mat('tnblk', (.016, .017, .021), .55, 'metal', 2.); mat('tnfrieze', (.060, .046, .032), .8, 'plaster', 2.6); mat('tnmag', (.42, .010, .10), .45, 'none', 2.)
def clawn(w, u0, u1, y0, y1, d, m='tnblk'):
    """A sloping cloth awning with closed ends and a short valance."""
    N = w.N(0, d, y1 - y0); w.quad([(u0, y0, d), (u1, y0, d), (u1, y1, .02), (u0, y1, .02)], N, m)
    if w.s.lod: return
    w.quad([(u1, y0 - .1, d), (u0, y0 - .1, d), (u0, y1 - .04, .01), (u1, y1 - .04, .01)], w.N(0, -1, 0), m, ao=.6); w.quad([(u0, y0 - .14, d), (u1, y0 - .14, d), (u1, y0, d), (u0, y0, d)], w.N(0, 0, 1), m)
    for u, e in ((u0, -1), (u1, 1)): w.quad([(u, y0 - .14, d), (u, y0, d), (u, y1, .02), (u, y0 - .14, .02)] if e < 0 else [(u, y0, d), (u, y0 - .14, d), (u, y0 - .14, .02), (u, y1, .02)], w.N(e, 0, 0), m)
def wall3(b, p, q, inside):
    """The wall from p to q (seen from outside p is at the left)."""
    for w in b.walls([p, q, inside]):
        a, c = w.p(0, 0, 0), w.p(w.L, 0, 0)
        if math.hypot(a[0] - p[0], a[2] - p[1]) < .02 and math.hypot(c[0] - q[0], c[2] - q[1]) < .02: return w
def goose(w, u, v):
    if w.s.lod: return
    P = [(0, .15), (.45, .28), (.62, .1), (.62, -.05)]
    for (a, c), (d, e) in zip(P, P[1:]): w.s.bar(w.p(u, v + c, a), w.p(u, v + e, d), .02, 'tnblk')
    p = w.p(u, v - .22, .62); w.s.box(p[0], p[1], p[2], .36, .16, .36, 'tnblk', 'tnblk')
def m655(b):
    far = b.lod; X0, X1, Z0, Z1 = -177.4, -151.3, 340.6, 368.6; XL, ZS = -160.0, 369.1; C0, C1 = (-154.7, 369.1), (-151.3, 366.2); H, HE = 7.95, 7.62; mid = (-165., 355.)
    b.top([(X0, Z0), (X1, Z0), (X1, C1[1]), (C0[0], Z1), (X0, Z1)], 6.75, 'tnroof')
    GL = dict(frame=(.62, .63, .62), glass=(.20, .27, .33), mirror=.3, lit=.4, cool=.5, blinds=.3, room=3.4)
    def top(w, h, m): w.box(0, w.L, h - .22, h, -.28, .14, 'tnsndcap', always=True); w.box(0, w.L, h - .85, h - .22, 0, .05, m, always=True) if m == 'tnfrieze' else None; w.box(0, w.L, h - .5, h - .42, 0, .05, m) if m != 'tnfrieze' and not far else None
    # ---- west: seven bays, flat piers with their own caps, a black steel ledge
    w = b.side(X0, Z0, X0 + 5, Z1, 'w'); z = lambda v: v - Z0; w.face(0, w.L, 0, H, 0, 'tnsnd'); top(w, H, 'tnsndcap'); w.box(-.1, w.L + .5, 5.93, 6.13, 0, .75, 'tnblk', always=True)
    for a, c in ((340.6, 341.3), (351.75, 352.9), (355.45, 356.65), (364.15, 365.35)): w.box(z(a), z(c), 0, H + .12, 0, .22, 'tnsnd', always=not far)
    for i, m in enumerate((343.1, 346.8, 350.5, 354.3, 358.2, 362.1)):
        u = z(m); W = 1.5 if i < 5 else 1.65; wn(w, u, 4.38, W, 1.3, 3, 2, .02, 'tnsndcap', **GL)
        clawn(w, u - 1.3, u + 1.3, 2.72, 3.42, 1.05); wn(w, u, .05, 1.9 if i % 2 else 2.0, 2.75, 2, 1, .02, 'tnblk', **SH)
        if not far: w.box(u - .12, u + .12, 6.45, 6.75, 0, .16, 'tnblk'); (w.s.bar(w.p(u - .9, 6.1, .7), w.p(u - .9, 6.7, .02), .02, 'tnblk'), w.s.bar(w.p(u + .9, 6.1, .7), w.p(u + .9, 6.7, .02), .02, 'tnblk'))
        if i < 5: goose(w, z(m) + 1.85, 3.3)
    clawn(w, z(365.6), w.L - .1, 2.72, 3.42, 1.05); wn(w, z(367.0), .05, 1.9, 2.75, 2, 2, .02, 'tnblk', **SH)
    if not far:
        w.disc(z(357.9), 7.08, .34, 0, .1, 'tnblk', 18); w.disc(z(357.9), 7.08, .24, .1, .13, 'tnunit', 14); w.text('MARINES', z(360.7), 6.82, .52, .02, .16, 'tnunit', 'Arial', 'black'); w.text('Massage Envy', z(345.4), 3.72, .5, .02, .12, 'tnframe', 'Franklin Gothic Medium', 'normal'); w.box(z(353.95), z(354.55), 3.72, 4.1, 0, .05, 'tnkfcr')
    # ---- south, light part
    w = b.side(X0, Z1 - 4, XL, Z1, 's'); u = lambda x: x - X0; w.face(0, w.L, 0, H, 0, 'tnsnd'); top(w, H, 'tnsndcap'); w.box(-.6, w.L, 5.93, 6.13, 0, .45, 'tnblk', always=True)
    w.box(1.9, 16.9, 4.5, 5.7, 0, .06, 'tnblk', always=True); [wn(w, a, 4.6, 1.8, 1.0, 2, 3, .07, 'tnblk', **{**GL, 'glass': (.12, .17, .24)}) for a in ((12.95,) if far else (4.0, 8.4, 12.95))]
    for i, (a, c) in enumerate(((-175.4, -172.8), (-171.6, -169.2), (-168.2, -165.9), (-164.75, -161.85))): clawn(w, u(a), u(c), 2.72, 3.4, 1.1); wn(w, u((a + c) / 2), .05, c - a - .35, 2.85, 2 if i == 2 else 3, 1 if i == 2 else 2, .02, 'tnsndcap' if i == 2 else 'tnblk', **SH)
    if not far:
        for x in (-176.45, -161.0): goose(w, u(x), 3.55); w.disc(u(x) - .15, 2.2, .36, .02, .1, 'tnfrieze', 18)
        w.box(9.1, 9.35, 6.6, 6.9, 0, .2, 'tnblk'); w.box(15.6, 15.85, 6.6, 6.9, 0, .2, 'tnblk')
    # ---- the T-Mobile end: ochre, a dark frieze under a pale cap, magenta plates, a chamfer with the black door
    s = b.side(XL, ZS - 4, C0[0], ZS, 's'); c = wall3(b, C0, C1, mid); e = b.side(X1 - 4, Z0, X1, C1[1], 'e')
    for w in (s, c, e):
        w.face(0, w.L, 0, HE, 0, 'tnochre'); top(w, HE, 'tnfrieze')
        if not far: [w.box(0, w.L, v, v + .05, 0, .025, 'tnfrieze') for v in (3.25, 5.84)]
    b.side(XL, Z1, C0[0], ZS, 'w').face(0, ZS - Z1, 0, H, 0, 'tnsnd'); s.box(.75, 4.2, 0, 3.25, 0, .05, 'tnblk', always=True); wn(s, 2.5, .05, 3.3, 3.1, 3, 3, .06, 'tnblk', **{**SH, 'frame': (.02, .02, .025), 'glass': (.12, .10, .15)})
    def plate(w, a, d, y0, y1, t): w.box(a, d, y0, y1, 0, .16, 'tnmag', always=True); (w.text(t, (a + d) / 2, y0 + (y1 - y0) * .24, (y1 - y0) * .56, .16, .22, 'tnframe', 'Rockwell' if len(t) == 1 else 'Arial', 'black') if not far else None)
    plate(s, .3, 3.9, 5.95, 6.7, 'T Mobile'); L = c.L; plate(c, L / 2 - .5, L / 2 + .5, 5.32, 6.22, 'T'); plate(e, .55, 4.4, 5.55, 6.3, 'T Mobile')
    c.box(L / 2 - 1.1, L / 2 + 1.1, 0, 3.3, 0, .05, 'tnblk', always=True); wn(c, L / 2, .05, 2.1, 3.2, 2, 2, .06, 'tnblk', **{**SH, 'frame': (.02, .02, .025), 'glass': (.10, .09, .12)}); c.box(.2, L - .2, 2.08, 2.22, 0, 1.25, 'tnblk', always=True)
    if not far:
        for a in (.75, L - .75): c.s.bar(c.p(a, 2.2, 1.15), c.p(a, 4.0, .05), .022, 'tnblk'); c.text('T', L / 2 + (a - L / 2) * .4, 1.35, .3, .07, .08, 'tnframe', 'Rockwell', 'bold')
        for w, a in ((s, 4.75), (c, L - .45), (e, 1.5)): w.box(a - .11, a + .11, 2.35, 3.0, 0, .16, 'tnframe')
    ue = lambda v: C1[1] - v
    for a, d in ((365.95, 365.25), (363.0, 361.95)): wn(e, ue((a + d) / 2), .9 if a < 364 else .05, a - d, 2.3 if a < 364 else 3.1, 1, 1, .02, 'tnblk', **SH)
    for v in (360.6, 357.3, 351.5, 348.9): e.box(ue(v) - .3, ue(v) + .3, .4, 6.77, 0, .02, 'tnfrieze', always=True) if not far else None
    wn(e, ue(355.6), .4, 1.0, 2.4, 1, 1, .02, 'tnblk', **SH)
    if not far: wn(e, ue(352.6), .4, 1.0, 2.2, 1, 1, .02, 'tnblk', **SH); clawn(e, ue(353.3), ue(351.95), 2.75, 3.25, .8, 'tnkfcr'); [e.box(ue(v) - .1, ue(v) + .1, 2.3, 2.75, 0, .2, 'tnblk') for v in (358.9, 354.6)]; [e.s.bar(e.p(ue(v), 7.2, .05), e.p(ue(v), 7.0, .5), .05, 'tnfrieze') for v in (362, 357.3, 351.5, 346)]
    # ---- north, not seen
    w = b.side(X0, Z0, X1, Z0 + 4, 'n'); w.face(0, w.L, 0, HE, 0, 'tnochre'); w.box(0, w.L, HE - .22, HE, -.28, .1, 'tnsndcap', always=True)
    if far: return
    units(b, [(-172.4, 351.4, 2.2, 3., 1.35), (-172.4, 356.3, 2.4, 1.8, .8), (-172.4, 361.4, 2., 1.6, .7), (-169., 346.5, 1.3, 1.5, .7), (-164.4, 347.3, 1.6, 1.4, .7), (-163.8, 361., 1.8, 3.6, 1.8), (-166.8, 365.4, 2.2, 1.4, .8), (-156.6, 356.4, 2., 1.8, 1.2)], 6.75)
    # the terrace towards 400 South: plaster piers with stone caps and black rails between them
    zp, X = 371.5, [-176.3 + 2.42 * i for i in range(11)]
    for i, x in enumerate(X):
        y = G(x, zp) - 1318.4; b.box(x, y - .3, zp, .7, 1.75, .7, 'tnsnd', 'tnsndcap'); b.box(x, y + 1.35, zp, .82, .14, .82, 'tnsndcap', 'tnsndcap')
        if i in (0, 10): continue
        a, c_, y2 = X[i - 1] + .35, x - .35, G(X[i - 1], zp) - 1318.4; [b.bar((a, y2 + h, zp), (c_, y + h, zp), .022, 'tnblk') for h in (.15, .95, 1.1)]
        for k in range(1, 13): t = k / 13; xx = a + (c_ - a) * t; yy = y2 + (y - y2) * t; b.quad([(xx - .012, yy + .15, zp), (xx + .012, yy + .15, zp), (xx + .012, yy + 1.1, zp), (xx - .012, yy + 1.1, zp)], (0, 0, 1), 'tnblk'); b.quad([(xx + .012, yy + .15, zp), (xx - .012, yy + .15, zp), (xx - .012, yy + 1.1, zp), (xx + .012, yy + 1.1, zp)], (0, 0, -1), 'tnblk')

# ================================================================ Jiffy Lube, 675 East 400 South
mat('tnjlw', (.50, .51, .52), .8, 'plaster', 2.8, grime=.2); mat('tnjlg', (.175, .165, .145), .88, 'plaster', 2.8, grime=.3); mat('tnjlf', (.55, .56, .57), .5, 'metal', 2.); mat('tnjlp', (.030, .024, .062), .5, 'none', 2.); mat('tnjlm', (.115, .012, .024), .5, 'none', 2.)
def jiffy(b):
    far = b.lod; T = 5.5
    N, S = rect(-130.7, 347.0, -119.6, 363.4), rect(-132.5, 363.4, -118.6, 368.9); NW, SW_ = rect(-129.9, 347.5, -120.3, 363.4), rect(-131.7, 363.4, -119.4, 368.1)
    b.top(N, 4.75, 'tnroof'); b.top(S, 4.6, 'tnroof')
    for P, y, W in ((N, 3.95, NW), (S, 3.9, SW_)):
        b.top(P, y, 'tnjlf', down=True, ao=.6)
        for w in b.walls(P):
            if w.L < 1: continue
            if P is N and w.p(0, 0, 0)[2] > 363 and w.p(w.L, 0, 0)[2] > 363: continue
            for y0, y1, o0, o1 in ((y, T - .32, 0, 0), (T - .32, T - .1, 0, -.07), (T - .1, T, -.07, -.28)): w.quad([(-o0, y0, o0), (w.L + o0, y0, o0), (w.L + o1, y1, o1), (-o1, y1, o1)], w.N(0, .05 + (y0 > y) * .5 + (o1 < -.1) * 1.5, 1), 'tnjlf')
            w.quad([(w.L - .28, T, -.28), (.28, T, -.28), (.28, 4.6, -.28), (w.L - .28, 4.6, -.28)][::1], w.N(0, 0, -1), 'tnjlf')
        for w in b.walls(W):
            if P is N and w.p(0, 0, 0)[2] > 363 and w.p(w.L, 0, 0)[2] > 363: continue
            w.face(0, w.L, 0, 1.0, 0, 'tnjlg'); w.face(0, w.L, 1.0, y, 0, 'tnjlw')
    def logo(w, u, v, h, name=True):
        if far: return
        w.disc(u, v, h * .62, .06, .09, 'tnframe', 18); w.poly(ell(u, v, h * .5, h * .5, 16), .1, w_m[0]); w.poly(ell(u - h * .1, v - h * .08, h * .17, h * .17, 10), .11, 'tnframe'); w.box(u + h * .02, u + h * .12, v - h * .2, v + h * .35, .1, .115, 'tnframe')
        if name: w.text('jiffy lube', u + h * 2.65, v - h * .32, h * .8, .06, .08, 'tnframe', 'Arial', 'normal')
    w_m = ['tnjlp']; w = b.side(-132.5, 363.4, -118.6, 368.9, 'w'); w.box(.0, 4.9, 4.2, 4.95, 0, .06, 'tnjlp', always=True); logo(w, 2.3, 4.56, .52)
    w = b.side(-130.7, 347.0, -119.6, 363.4, 'w'); w.box(.4, w.L, 4.35, 4.95, 0, .06, 'tnjlp', always=True); w = b.side(-130.7, 347.0, -119.6, 363.4, 'e'); w.box(0, w.L - .4, 4.35, 4.95, 0, .06, 'tnjlp', always=True)
    w_m[0] = 'tnjlm'; w = b.side(-132.5, 363.4, -118.6, 368.9, 's'); w.box(1.1, 13.4, 4.15, 4.85, 0, .06, 'tnjlm', always=True); logo(w, 1.75, 4.5, .5, False); logo(w, 10.7, 4.5, .5)
    # ---- west: three bays with rolled doors and the dark way in; mirrored on the east where cars drive out
    for side in 'we':
        w = b.side(-129.9, 347.5, -120.3, 363.4, side); u = (lambda z: z - 347.5) if side == 'w' else (lambda z: 363.4 - z)
        for a, c in ((349.0, 351.4), (352.5, 355.1), (356.2, 359.0)):
            p, q = sorted((u(a), u(c))); w.face(p, q, 0, 3.8, .02, 'tntbd'); w.box(p, q, 3.2, 3.8, .0, .06, 'tnunit', always=True)
            if not far: [w.box(k - .11, k + .11, 0, 3.9, 0, .1, 'tntbg') for k in (p - .1, q + .1)]
        if side == 'w' and not far: w.face(u(359.9), u(361.3), 0, 3.75, .02, 'tntbd'); w.box(u(359.75), u(359.9), 0, 3.85, 0, .1, 'tntbg'); [w.box(u(k) - .3, u(k) + .3, 1.2, 2.2, 0, .05, 'tnjlp') for k in (348.4, 351.95, 355.65, 359.45)]
    if far: return
    w = b.side(-131.7, 363.4, -119.4, 368.1, 'w'); w.box(.25, .95, 1.15, 2.1, 0, .05, 'tnjlp'); w.box(1.15, 2.1, 1.15, 2.1, 0, .05, 'tnfascia'); w.box(2.5, 3.1, 1.5, 2.1, 0, .22, 'tnunit'); w.box(3.0, 3.35, .6, 1.4, 0, .2, 'tnunit'); w.s.bar(w.p(3.2, .3, .12), w.p(3.2, 2.9, .12), .035, 'tnunit')
    w = b.side(-131.7, 363.4, -119.4, 368.1, 's'); [wn(w, x + 131.7, .3, .85, 1.6, 1, 2, .03, 'tntbd', **SH) for x in (-123.5, -120.75)]; [w.box(x + 131.7, x + 131.74, 0, 3.9, 0, .02, 'tnfascia') for x in (-128.3, -122.4)]; w.box(5., 5.12, 0, 3.4, 0, .1, 'tnunit')
    units(b, [(-124.6, 366., 1.8, 2., .9)], 4.6)

# ================================================================ The shops behind the car park, 613 East 400 South
mat('tnsal', (.42, .225, .145), .88, 'plaster', 2.6, grime=.25); mat('tnsalb', (.275, .130, .078), .88, 'brick', 2., course=.2, block=.4, joint=.010, js=.4, grime=.3); mat('tnsalc', (.52, .40, .29), .85, 'plaster', 2.6, grime=.25); mat('tnshopb', (.022, .024, .026), .6, 'metal', 2.); mat('tnzred', (.20, .016, .022), .5, 'none', 2.); mat('tngold', (.62, .42, .10), .5, 'none', 2.); mat('tnjgreen', (.012, .13, .075), .7, 'none', 2.); mat('tnadv', (.03, .30, .05), .5, 'none', 2.)
mat('tnsplit', (.30, .182, .118), .95, 'brick', 1.6, course=.2, block=.4, joint=.016, js=.9, grime=.3, alt=(.24, .145, .095), var=.4); mat('tnpeach', (.41, .245, .17), .9, 'plaster', 3., grime=.25); mat('tnoval', (.42, .46, .42), .6, 'none', 2.)
def shops613(b):
    far = b.lod; R = 6.3; zp = 295.3; F = 298.8; ZW = 302.9
    b.top([(-305.1, 268.7), (-282.3, 268.7), (-282.3, 273.4), (-249.3, 273.4), (-249.3, zp), (-282.3, zp), (-282.3, 300.), (-301.3, 300.), (-301.3, 274.), (-305.1, 274.)], R, 'tnroof'); b.top(rect(-305.1, 274., -301.3, ZW), 4.6, 'tnroof'); b.top(rect(-301.3, 300., -282.3, ZW), 5.6, 'tnroof'); b.top(rect(-282.3, zp, -249.3, F), 5.0, 'tnroof')
    def cap(w, a, c, h, d=.12, t=.22, always=True): w.box(a, c, h - t, h, -.25, d, 'tnsalc', always=always)
    def back(x0, z0, x1, z1, n, y0, h, m='tnsal'): w = b.side(x0, z0, x1, z1, n); w.face(0, w.L, y0, h, 0, m); cap(w, 0, w.L, h); return w
    # the plain sides and the high parapet of the main roof
    back(-305.1, 268.7, -282.3, 280., 'n', 0, 7.1); back(-282.3, 273.4, -249.3, 280., 'n', 0, 7.0); back(-290., 268.7, -282.3, 273.4, 'e', 0, 7.1); back(-260., 273.4, -249.3, zp, 'e', 0, 7.4); back(-305.1, 268.7, -290., 274., 'w', 0, 7.1); back(-301.3, 274., -290., 300., 'w', 4.6, 7.1); back(-301.3, 290., -282.3, 300., 's', 5.6, 7.1)
    # ---- west low part along 600 East: three arched-in bays not seen, plain brick base and plaster
    w = b.side(-305.1, 274., -300., ZW, 'w'); w.face(0, w.L - 2.4, 0, 3.9, 0, 'tnsalb'); w.face(w.L - 2.4, w.L - .8, 3.1, 3.9, 0, 'tnsplit'); w.face(w.L - .8, w.L, 0, 3.9, 0, 'tnsplit'); w.face(0, w.L, 3.9, 6.2, 0, 'tnsal'); cap(w, 0, w.L, 6.2); w.box(0, w.L, 3.85, 4.05, 0, .07, 'tnsalc', always=True)
    # ---- the south front of the west block, from the user's own photograph (24 December; an older year of the shops): an arcade of split-faced block, red shop windows behind it, plaster peaks above, the middle entrance in a tower
    s = b.side(-305.1, 290., -282.3, ZW, 's'); u = lambda x: x + 305.1; A, C = u(-296.2), u(-290.9); D = 2.4; SP, PL = 'tnsplit', 'tnpeach'
    def shop(w, a, c, h, o=0., m=3, r=2, red=False): w.face(a, c, 0, h, o + .02, 'tnshopb', Pat(c - a, h, .06, c - a - .06, .06, h - .06, .1, 0, m, r, **{**SH, 'frame': (.30, .018, .03) if red else (.05, .05, .052), 'glass': (.22, .27, .29)}), 1, 1)
    s.face(0, s.L, 0, 3.1, -D, 'tnsalb'); b.quad([s.p(0, 3.1, -D), s.p(s.L, 3.1, -D), s.p(s.L, 3.1, 0), s.p(0, 3.1, 0)], (0, -1, 0), PL)
    for a, c, k in ((0, A, 1), (C, s.L, 0)):
        s.box(a, c, 3.1, 4.4, -.7, 0, SP, 0, always=True); s.box(a, c, 4.4, 4.62, 0, .1, 'tnsalc', always=True)
        for m in ((0, .95), (4.3, 5.2)) if k else ((18.1, 18.9), (s.L - .95, s.L)): s.box(*m, 0, 3.1, -.8, 0, SP, 0, bottom=False, always=True); s.box(m[0] - .08, m[1] + .08, 0, .25, -.88, .08, 'tnsalc')
        ed = [(0, 7.2), (2., 7.2), (3.1, 6.3), (4.3, 6.65), (5.5, 6.3), (6.9, 6.85), (8.2, 5.9), (A, 6.25)] if k else [(C, 6.6), (C + 1.5, 6.6), (C + 2.7, 6.), (C + 3.5, 6.4), (C + 4.6, 5.9), (C + 5.9, 6.5), (C + 7.5, 6.05), (s.L, 6.2)]
        s.poly([(a, 4.6), (c, 4.6)] + ed[::-1], 0, PL)
        for p, q in zip(ed, ed[1:]):
            s.quad([(p[0], p[1], .1), (q[0], q[1], .1), (q[0], q[1], -.25), (p[0], p[1], -.25)], s.N(0, 1, 0), 'tnsalc'); s.quad([(q[0], 5.6, -.25), (p[0], 5.6, -.25), (p[0], p[1], -.25), (q[0], q[1], -.25)], s.N(0, 0, -1), PL)
            if not far: s.quad([(p[0], p[1] - .1, .1), (q[0], q[1] - .1, .1), (q[0], q[1], .1), (p[0], p[1], .1)], s.N(0, 0, 1), 'tnsalc')
    for a, c in ((A, A + .85), (C - .85, C)): s.box(a, c, 0, 7.15, -D, .8, SP, always=True); far or s.box(a - .06, c + .06, 0, .3, .8, .88, 'tnsalc')
    s.box(A + .85, C - .85, 3.9, 7.15, -.6, .8, SP, always=True); s.box(A, C, 6.93, 7.15, -.6, .92, 'tnsalc', always=True); b.quad([s.p(A, 3.9, -D), s.p(C, 3.9, -D), s.p(C, 3.9, .8), s.p(A, 3.9, .8)], (0, -1, 0), PL); s.face(A + .85, C - .85, 0, 3.9, -1.5, 'tnsalb')
    for a, c, h, o, m, r in ((1.3, 3.2, 2.7, -D, 2, 2), (3.4, 4.2, 2.5, -D, 1, 2), (5.4, 8.6, 2.6, -D, 4, 2), (A + .95, C - .95, 3.75, -1.5, 5, 4), (C + .2, C + 2.6, 2.6, -D, 3, 2), (C + 3.1, C + 4., 2.5, -D, 1, 2), (19.3, 21.4, 2.6, -D, 3, 2)): shop(s, a, c, h, o, m, r, True)
    e = b.side(-290., 290., -282.3, ZW, 'e'); e.face(0, .8, 0, 6.45, 0, SP); e.face(.8, D, 3.1, 6.45, 0, SP); e.face(D, ZW - 298.8, 0, 6.45, 0, 'tnsalb')
    if not far:
        s.words([('Zupas', 5.0, 1.1, 'tnzred', 'Brush Script MT', 'normal')], 4.6, 0, 0, .16, 2.9); s.poly([(4.9 + .85 * math.cos(k * math.pi / 10), 6.2 + .2 * math.sin(k * math.pi / 10)) for k in range(20)], .12, 'tngold'); s.text('CAFE', 4.9, 6.1, .2, .12, .14, 'tnblk', 'Arial', 'bold'); s.box(6.3, 8.0, 5.05, 5.7, 0, .1, 'tnsalc'); s.text('SOUPS SALADS', 7.15, 5.42, .15, .1, .12, 'tnzred', 'Arial', 'bold'); s.text('SANDWICHES', 7.15, 5.16, .15, .1, .12, 'tnzred', 'Arial', 'bold')
        M = (A + C) / 2; ov = lambda r: [(M + 1.6 * r * math.cos(k * math.pi / 14), 5.45 + .68 * r * math.sin(k * math.pi / 14)) for k in range(28)]; s.poly(ov(1.), .9, 'tnoval'); s.edge(ov(1.), .8, .9, 'tnsalc'); s.words([('TONYBURGERS', 5.3, .5, 'tnzred', 'Arial', 'black')], M, 0, .9, 1., 3.9); s.text('AND SALADS', M, 4.95, .18, .9, .92, 'tnblk', 'Arial', 'bold')
        s.words([('Sport', 5.05, .62, 'tnzred', 'Arial', 'black'), ('Clips', 5.05, .62, 'tnframe', 'Arial', 'black')], 19.4, .06, 0, .16, 4.4); s.box(18.4, 20.4, 4.72, 4.97, 0, .12, 'tnframe'); s.text('HAIRCUTS', 19.4, 4.77, .16, .12, .13, 'tnblk', 'Arial', 'bold')
    # ---- the front of the east block: low shops with awnings between two towers
    f = b.side(-282.3, 290., -255.2, F, 's'); v = lambda x: x + 282.3; f.face(0, f.L, 0, 4.3, 0, 'tnsalb'); f.face(0, f.L, 4.3, 5.6, 0, 'tnsal' if False else 'tnsalb'); cap(f, 0, f.L, 5.6); f.box(0, f.L, 4.3, 4.45, 0, .06, 'tnsalc'); p = b.side(-282.3, 285., -249.3, zp, 's'); p.face(0, p.L, 5.0, 7.3, 0, 'tnsalb'); cap(p, 0, p.L, 7.3); b.side(-260., zp, -255.2, F, 'e').face(0, F - zp, 0, 5.6, 0, 'tnsalb')
    for a, c in ((-280.1, -274.2), (-263.4, -257.2)):
        T = rect(a, zp - .3, c, 299.35)
        for q in b.walls(T): q.face(0, q.L, 0, 7.75, 0, 'tnsalb'); cap(q, 0, q.L, 7.75, .14, .3)
        b.top(T, 7.7, 'tnroof'); q = b.side(a, 290., c, 299.35, 's'); q.box(1.0, q.L - .9, 0, 4.2, 0, .03, 'tnshopb', always=True); shop(q, 1.05, q.L - .95, 2.6, .04, 5)
        if not far: [q.box(1.0, q.L - .9, 2.7 + i * .25, 2.74 + i * .25, .03, .06, 'tntbg') for i in range(6)]
        if a < -270 and not far: L = q.L; q.text('PIZZERIA', L / 2 - 1.6, 4.98, .34, .02, .1, 'tnframe', 'Rockwell', 'bold'); q.text('LIMONE', L / 2 + 1.65, 4.98, .34, .02, .1, 'tnframe', 'Rockwell', 'bold'); q.disc(L / 2 + .12, 5.15, .52, 0, .12, 'tngold', 20)
        elif not far: q.text('BODY20', q.L / 2, 4.95, .72, .02, .16, 'tnframe', 'Arial', 'black')
    for a, c in ((-282.0, -280.4), (-274.0, -271.2), (-270.4, -266.9), (-266.5, -263.6), (-256.9, -255.4)): shop(f, v(a), v(c), 3.0 if a < -271 else 2.7, 0, 4 if c - a > 2 else 2)
    for a, c in ((-270.7, -266.75), (-266.5, -263.5)): f.box(v(a), v(c), 2.5, 3.5, 0, .75, 'tnjgreen', always=True)
    if not far: f.text('jamba', v(-267.2), 4.5, .62, .02, .12, 'tnframe', 'Segoe Script', 'bold'); [goose2(f, v(x), 4.2) for x in (-281.6, -280.7, -273.6, -272.7, -271.8)]
    q = b.side(-255.2, 285., -249.3, zp + .05, 's'); q.face(0, q.L, 0, 7.8, 0, 'tnsalb'); q.box(-.1, q.L + .15, 7.3, 7.8, -.4, .3, 'tnsalc', always=True); q.box(0, q.L, 6.85, 7.0, 0, .08, 'tnsalc'); q.box(0, 3.4, 4.6, 4.8, 0, .07, 'tnsalc'); shop(q, 3.3, 5.2, 2.6, 0, 2); b.side(-260., 285., -249.3, zp, 'e').face(0, zp - 285., 7.3, 7.8, 0, 'tnsalb')
    if far: return
    q.box(2.9, 4.5, 5.5, 5.85, 0, .1, 'tnframe'); q.box(4.2, 5.3, 5.35, 6.1, 0, .08, 'tnadv')
    units(b, [(-292.4, 270.6, 1.4, 1.4, 1.0), (-294.6, 275.5, 1.6, 2., 1.2), (-291.9, 278., 2., 2.2, 1.6), (-284.6, 277.8, 1., 1., 1.2), (-296., 283., 1.4, 2.4, 1.2), (-289.6, 284., 1.4, 2.4, 1.1), (-293.3, 290.6, 1.8, 1.4, 1.1), (-284.6, 286.5, 1.4, 1.4, 1.), (-275.2, 284., 2.4, 2., 1.5), (-265.3, 284., 1.6, 2., 1.3), (-256., 284., 2., 2.4, 1.4), (-272.4, 289.6, 3.6, 1.4, 1.4)], R)
def goose2(w, u, v):
    P = [(0, .3), (.4, .42), (.55, .25), (.55, .1)]
    for (a, c), (d, e) in zip(P, P[1:]): w.s.bar(w.p(u, v + c, a), w.p(u, v + e, d), .015, 'tnblk')
    p = w.p(u, v - .05, .55); w.s.box(p[0], p[1], p[2], .3, .15, .3, 'tnblk', 'tnblk')
# ================================================================ The big shop at the back, 645 East 400 South (Spirit Halloween in the film of September 2026)
mat('tnbm', (.205, .130, .100), .88, 'brick', 2., course=.2, block=.4, joint=.012, js=-.45, grime=.3, alt=(.16, .10, .078), var=.25); mat('tnbmd', (.105, .068, .054), .88, 'brick', 2., course=.2, block=.4, joint=.012, js=-.4, grime=.3, alt=(.08, .052, .042), var=.25); mat('tnbmc', (.47, .43, .36), .85, 'plaster', 2.6, grime=.25); mat('tngaw', (.010, .185, .095), .7, 'none', 2.); mat('tnmaw', (.052, .020, .022), .7, 'none', 2.); mat('tnspo', (.68, .20, .010), .5, 'none', 2.); mat('tnspy', (.75, .55, .02), .5, 'none', 2.)
def shop645(b):
    far = b.lod; X0, X1, Z0, Z1 = -241.6, -176.6, 263.6, 298.8; XW, ZW = -249.1, 272.7; H = 8.95
    P = [(XW, Z0), (X1, Z0), (X1, Z1), (X0, Z1), (X0, ZW), (XW, ZW)]
    for p, (q0, q1) in (([(XW, Z0), (X1, Z0), (X1, 281.), (X0, 281.), (X0, ZW), (XW, ZW)], (8.05, 0)), ([(X0, 281.), (X1, 281.), (X1, Z1), (X0, Z1)], (8.65, 0))): b.top(p, q0, 'tnroof')
    def cor(w, a, c, h, d=.22): w.box(a, c, h - .42, h - .16, -.3, d * .55, 'tnbmc', always=True); w.box(a, c, h - .16, h, -.3, d, 'tnbmc', always=True)
    for w in b.walls(P): w.face(0, w.L, 0, H, 0, 'tnbm'); cor(w, 0, w.L, H)
    GL = dict(frame=(.62, .66, .66), glass=(.30, .37, .38), mirror=.2, lit=.8, cool=.4, blinds=0, room=6)
    s = b.side(X0, Z1 - 5, X1, Z1, 's'); u = lambda x: x - X0
    for a, c, z in ((-241.7, -233.1, 299.3), (-214.25, -204.75, 300.25), (-185.2, -176.5, 299.3)):
        T = rect(a, 295.5, c, z); b.top(T, 9.7, 'tnroof')
        for w in b.walls(T): w.face(0, w.L, 0, 10.05, 0, 'tnbm'); cor(w, -.1, w.L + .1, 10.05, .3)
    def win(w, a, c, y0, y1, nx, ny, o=0.): wn(w, (a + c) / 2, y0, c - a, y1 - y0, nx, ny, o + .02, 'tnbmc', **GL)
    def drop(w, a, c, y0, y1, m, o=0.): w.quad([(a, y0, o + .55), (c, y0, o + .55), (c, y1, o + .05), (a, y1, o + .05)], w.N(0, .3, 1), m); (([w.quad([(k, y0, o), (k, y0, o + .55), (k, y1, o + .05), (k, y1, o)] if e < 0 else [(k, y0, o + .55), (k, y0, o), (k, y1, o), (k, y1, o + .05)], w.N(e, 0, 0), m) for k, e in ((a, -1), (c, 1))]) if not far else None)
    c = b.side(-214.25, 290., -204.75, 300.25, 's'); e = b.side(-185.2, 290., -176.5, 299.3, 's')
    # green awnings over narrow windows, wide windows between them
    for x in (-233.3, -227.6, -215.7, -203.7): win(s, u(x) - .85, u(x) + .85, .25, 4.85, 2, 4); drop(s, u(x) - .9, u(x) + .9, 4.8, 6.75, 'tngaw')
    win(s, u(-222.6), u(-217.3), .25, 4.15, 5, 3); win(s, u(-201.6), u(-194.4), .25, 4.15, 7, 3); win(s, u(-232.2), u(-228.7), .25, 4.15, 4, 3)
    win(c, 2.6, 6.9, .05, 3.9, 4, 2)
    for x in (.7, 7.2): win(c, x, x + 1.6, .25, 4.85, 2, 4); drop(c, x - .05, x + 1.65, 4.8, 6.75, 'tngaw')
    c.box(.12, 8.95, 7.25, 8.85, 0, .22, 'tnspo', always=True)
    for a, d in ((-193.25, -191.55), (-190.95, -187.75), (-187.15, -185.45)): win(s, u(a) + .05, u(d) - .05, .1, 4.85, 2 if d - a < 2 else 4, 4); drop(s, u(a), u(d), 4.8, 6.7, 'tnmaw')
    win(e, 1.1, 7.6, 4.8, 5.85, 7, 1); win(e, 1.1, 7.6, .3, 4.05, 7, 3)
    if far: return
    c.text('SPIRIT HALLOWEEN', 5.2, 7.8, .56, .22, .26, 'tnspy', 'Cooper Black', 'normal'); c.disc(.95, 8.05, .55, .22, .25, 'tnfascia', 18); c.disc(.95, 8.15, .33, .25, .27, 'tnframe', 14)
    s.box(u(-194.1), u(-193.9), .1, 8.4, 0, .1, 'tnfascia'); [s.box(u(x) - .12, u(x) + .12, 4.9, 5.4, 0, .25, 'tnblk') for x in (-224.6, -194.9)]
    # the wall that closes the lane beside 613 East, with the yellow parking banner
    w = b.side(XW, ZW - 4, X0, ZW, 's'); w.text('PARKING   PARKING', w.L / 2 + .2, 4.55, .62, .02, .04, 'tnspy', 'Arial', 'black'); [w.box(k, k + .1, 4.55, 5.1, .02, .04, 'tnspy') for k in (.25, .45, 7.0, 7.2)]; w.face(.3, 6.4, .0, 1.1, .02, 'tnblk'); w.box(3.4, 3.9, 4.1, 4.4, 0, .3, 'tnblk')
    units(b, [(-232.6, 285.7, 3., 3.4, 1.75), (-211.2, 286., 3.2, 3.6, 1.6), (-203.2, 286., 2., 2.2, 1.2), (-189.6, 286., 2.8, 2.6, 1.6), (-181.2, 286.2, 2.8, 2.6, 1.7), (-208.2, 276.3, 2.4, 2., 1.1), (-181., 276.4, 2.8, 2.4, 1.2), (-232.6, 275., 2., 2.4, .9), (-232.6, 267.4, 2.4, 3., 1.), (-215.6, 267., 2.6, 1.6, .9), (-185.8, 267.6, 2.6, 2.4, 1.), (-197.4, 267.4, 1.6, 1.4, .8), (-201., 285.5, 1., 1., .8)], 8.3)
# ================================================================ Zao Asian Cafe and Verizon, 639 East 400 South
mat('tnzgreen', (.12, .42, .05), .5, 'none', 2.); mat('tnlime', (.38, .58, .06), .6, 'none', 2.); mat('tngrey', (.13, .135, .14), .5, 'none', 2.)
def zao(b):
    far = b.lod; X0, X1, Z0, Z1 = -235.3, -219.1, 323.9, 343.5; H = 7.4; T = rect(-227.1, 323.0, -218.5, 330.7); b.top(rect(X0, Z0, X1, Z1), 6.45, 'tnroof'); b.top(T, 6.6, 'tnroof'); b.parapet(T, 6.6, 2.9, .3, 'tnframe')
    def cor(w, h, d=.2): w.box(0, w.L, h - .36, h - .14, -.3, d * .5, 'tnbmc', always=True); w.box(0, w.L, h - .14, h, -.3, d, 'tnbmc', always=True)
    D = dict(frame=(.045, .046, .05), glass=(.16, .20, .21), mirror=.25, lit=.9, cool=.2, blinds=0, room=6)
    for n in 'nesw': w = b.side(X0, Z0, X1, Z1, n); w.face(0, w.L, 0, H, 0, 'tnbm'); w.box(0, w.L, 0, .9, 0, .05, 'tnbmd', always=True); cor(w, H)
    for w in b.walls(T): w.face(0, w.L, 0, 6.35, 0, 'tnbm'); w.box(0, w.L, 6.35, 6.6, 0, .12, 'tnbmc', always=True); w.face(0, w.L, 6.6, 9.6, 0, 'tnframe'); w.box(0, w.L, 9.2, 9.36, 0, .1, 'tncap'); w.box(0, w.L, 9.36, 9.6, -.3, .22, 'tncap', always=True)
    e = b.side(X0, Z0, X1, Z1, 'e'); u = lambda z: Z1 - z
    e.box(u(333.4), u(330.7), 0, H + .12, 0, .5, 'tnbm', always=True); e.box(u(333.4), u(330.7), H, H + .14, -.3, .62, 'tnbmc')
    for a, c, n_ in ((341.9, 338.6, 3), (337.2, 333.7, 3)): wn(e, u((a + c) / 2), .05, a - c, 3.45, n_, 2, .02, 'tnblk', **D); clawn(e, u(a) - .2, u(c) + .2, 3.45, 4.75, .85)
    t = b.side(-227.1, 323.0, -218.5, 330.7, 'e'); wn(t, t.L / 2, .05, 5.4, 3.3, 5, 2, .02, 'tnblk', **SH); t.box(.9, t.L - .9, 3.45, 3.65, 0, 1.1, 'tnblk', always=True)
    w = b.side(X0, Z0, X1, Z1, 'w'); v = lambda z: z - Z0
    for a, c in ((328.0, 332.8), (335.2, 340.2)): w.box(v(a), v(c), .3, 5.4, 0, .1, 'tnframe', always=True)
    if far: return
    e.text('zao', u(341.0), 5.55, 1.05, .05, .22, 'tnzgreen', 'Arial', 'black'); e.text('asian cafe', u(336.5), 5.6, .52, .05, .16, 'tnframe', 'Arial', 'normal'); e.box(u(338.3), u(338.0), .3, 1.75, .04, .09, 'tnzgreen')
    t.text('verizon', 3.2, 7.65, .72, .03, .16, 'tngrey', 'Arial', 'bold'); t.box(5.35, 5.55, 7.7, 8.25, .03, .14, 'tnkfcr'); t.box(5.55, 5.75, 8.05, 8.55, .03, .14, 'tnkfcr')
    w.text('zao', v(337.7), 4.25, .75, .1, .22, 'tnzgreen', 'Arial', 'black'); w.text('asian cafe', v(337.7), 3.75, .36, .1, .16, 'tnblk', 'Arial', 'bold'); w.text('verizon', v(330.4), 4.3, .55, .1, .2, 'tngrey', 'Arial', 'bold'); [w.box(v(z), v(z) + .5, 6.1, 6.2, 0, .9, 'tnunit') for z in (330., 338.)]
    s = b.side(X0, Z0, X1, Z1, 's'); s.box(5.3, 5.42, 0, 6.4, 0, .1, 'tnfascia'); s.box(12.2, 12.5, 2.7, 3.1, 0, .2, 'tnblk')
    for z in (340.6, 336.6):
        x = -216.6; y = G(x, z) - 1318.0; b.bar((x, y, z), (x, y + 2.5, z), .025, 'tnunit')
        for i in range(8): p, q = [(x + 1.3 * math.cos(a), y + 2.1, z + 1.3 * math.sin(a)) for a in (i * math.pi / 4, (i + 1) * math.pi / 4)]; m = (i + .5) * math.pi / 4; b.tri([p, q, (x, y + 2.55, z)], (.4 * math.cos(m), .9, .4 * math.sin(m)), 'tnlime'); b.tri([q, p, (x, y + 2.53, z)], (0, -1, 0), 'tnlime')
        b.box(x, y, z, .7, .75, .7, 'tnblk', 'tnblk')
    units(b, [(-228.2, 328.6, 2.4, 2.6, 1.3), (-227.9, 337.4, 2.2, 2.6, 1.3), (-223.6, 335.6, 4.2, 1.2, 1.1), (-231.4, 338.6, 1.2, 1.3, 1.1), (-230.5, 341.4, 1.6, 2.4, 1.1)], 6.45)
# ================================================================ IHOP, 635 East 400 South
mat('tnihb', (.010, .115, .46), .7, 'none', 2.); mat('tnihw', (.56, .60, .57), .5, 'metal', 2.); mat('tnihp', (.055, .045, .20), .5, 'none', 2.); mat('tnihu', (.10, .28, .56), .7, 'none', 2.); mat('tnihk', (.58, .10, .22), .6, 'none', 2.)
def ihop(b):
    far = b.lod; X0, X1, XB, Z0, Z1 = -235.3, -220.4, -218.8, 345.9, 368.1; H = 6.6
    n = 2 if far else 6; c0 = (-223.9, 361.5); arc = [(c0[0] + 5.1 * math.sin(math.pi / 2 * i / n) ** 1.0, 361.5 + 4.9 * math.cos(math.pi / 2 * i / n)) for i in range(n, -1, -1)]
    P = [(X0, Z0), (X1, Z0), (X1, 356.0), (XB, 356.0)] + arc + [(-223.9, Z1), (X0, Z1)]; b.top(P, 6.25, 'tnroof')
    GL = dict(frame=(.60, .65, .62), glass=(.24, .31, .33), mirror=.22, lit=.95, cool=.1, blinds=.2, room=5)
    def cor(w, a, c, h, d=.16): w.box(a, c, h - .3, h - .12, -.28, d * .5, 'tnbmc', always=True); w.box(a, c, h - .12, h, -.28, d, 'tnbmc', always=True)
    def body(w): w.face(0, w.L, 0, H, 0, 'tnbm'); (w.box(0, w.L, 0, .55, 0, .07, 'tnbmc'), w.box(0, w.L, 5.0, 5.2, 0, .02, 'tnbmd')) if not far else None
    W = b.walls(P); mid = [w for w in W if w.p(w.L / 2, 0, 0)[2] > 361.5 and w.p(w.L / 2, 0, 0)[0] > -223.9 + .01 and w.L < 5]
    for w in W: body(w); (cor(w, 0, w.L, H) if not (abs(w.p(1, 0, 0)[0] - XB) < .01) else None)
    # ---- south: three wide white windows under blue awnings
    s = b.side(X0, Z0, -223.9, Z1, 's'); u = lambda x: x - X0
    for a, c in ((-233.6, -231.4), (-230.5, -228.1), (-227.0, -224.5)): wn(s, u((a + c) / 2), .35, c - a, 3.55, 3, 2, .02, 'tnihw', **GL); clawn(s, u(a) - .15, u(c) + .15, 3.95, 4.95, .95, 'tnihb')
    # ---- the round corner: white glazing with a violet band and small lights over it
    for w in mid: w.face(.03, w.L - .03, .55, 4.75, .04, 'tnihw', Pat(w.L - .06, 4.2, .08, w.L - .14, .1, 3.0, .08, 0, 1 if w.L < 2 else 3, 1, **GL), 1, 1); w.box(0, w.L, 3.6, 4.0, .02, .09, 'tnihp', always=True); wn(w, w.L / 2, 4.08, w.L - .16, .58, 1 if w.L < 2 else 3, 1, .06, 'tnihw', **GL)
    # ---- east: the door bay with its curved gable and ring, then three awnings
    e = b.side(X0, 356.0, XB, 361.5, 'e'); L = e.L; k = 3 if far else 12; R = [(L * i / k, 6.6 + 1.05 * math.sin(math.pi * i / k) ** 1.6) for i in range(k + 1)]
    e.poly([(0, H - .3), (L, H - .3)] + R[::-1], .0, 'tnbm')
    for p, q in zip(R, R[1:]): e.quad([(p[0], p[1] - .02, .22), (q[0], q[1] - .02, .22), (q[0], q[1] + .2, .22), (p[0], p[1] + .2, .22)], e.N(0, 0, 1), 'tnbmd'); e.quad([(p[0], p[1] + .2, .22), (q[0], q[1] + .2, .22), (q[0], q[1] + .2, -.4), (p[0], p[1] + .2, -.4)], e.N(0, 1, 0), 'tnbmc'); e.quad([(q[0], 6.2, -.4), (p[0], 6.2, -.4), (p[0], p[1] + .2, -.4), (q[0], q[1] + .2, -.4)], e.N(0, 0, -1), 'tnbm')
    wn(e, L / 2, .05, 2.2, 3.55, 2, 1, .03, 'tnihw', **GL); wn(e, L / 2 - 1.95, .6, .8, 3.0, 1, 2, .03, 'tnihw', **GL); wn(e, L / 2 + 1.95, .6, .8, 3.0, 1, 2, .03, 'tnihw', **GL); clawn(e, L / 2 - 1.45, L / 2 + 1.45, 3.7, 4.75, 1.0, 'tnihb')
    if not far:
        o = [(L / 2 + .46 * math.cos(a), 5.85 + .46 * math.sin(a)) for a in [i * math.pi / 9 for i in range(19)]]; i_ = [(L / 2 + .24 * math.cos(a), 5.85 + .24 * math.sin(a)) for a in [i * math.pi / 9 for i in range(19)]]
        for p, q, r, t in zip(o, o[1:], i_[1:], i_): e.quad([(p[0], p[1], .16), (q[0], q[1], .16), (r[0], r[1], .16), (t[0], t[1], .16)], e.N(0, 0, 1), 'tnunit'); e.quad([(p[0], p[1], 0), (q[0], q[1], 0), (q[0], q[1], .16), (p[0], p[1], .16)], e.N(p[0] - L / 2, p[1] - 5.85, 0), 'tnunit')
        e.poly(ell(L / 2, 5.85, .24, .24, 14), .03, 'tnbmd')
    q = b.side(X0, Z0, X1, 356.0, 'e'); v = lambda z: 356.0 - z; q.box(0, 1.1, 0, 3.75, 0, .9, 'tnbmc', always=True)
    for a, c in ((354.6, 352.6), (352.1, 349.6), (349.1, 346.5)): wn(q, v((a + c) / 2), 1.0, a - c - .1, 2.7, 3, 2, .02, 'tnihw', **{**GL, 'frame': (.05, .05, .055)}); clawn(q, v(a) - .1, v(c) + .1, 3.75, 4.75, .9, 'tnihb')
    if far: return
    q.box(v(349.95), v(348.7), 5.45, 5.95, 0, .18, 'tnkfcr'); q.text('RESTAURANT', v(349.32), 5.62, .13, .18, .19, 'tnframe', 'Arial', 'bold'); q.text('IHOP', v(347.6), 5.4, .72, .05, .22, 'tnihu', 'Arial Rounded MT Bold', 'normal'); arcs(q, v(347.45), 5.42, .62, .42, math.pi * 1.1, math.pi * 1.9, .09, .2, 'tnkfcr', 8) if False else None
    w = max(mid, key=lambda k: k.L * 0 + abs(k.n[0] + k.n[1] - 1.4142) * -1); w.text('IHOP', w.L / 2, 5.3, .7, .05, .25, 'tnihu', 'Arial Rounded MT Bold', 'normal'); w.box(w.L / 2 - .75, w.L / 2 + .75, 5.02, 5.12, .05, .2, 'tnkfcr')
    # ---- the patio before the round corner: low wall, rail, banner, blue parasols
    F = [(-224.6, 370.6), (-217.4, 370.6), (-215.4, 367.6), (-215.4, 363.4)]; g0 = 1317.5
    for p, r in zip(F, F[1:]):
        y0, y1 = G(*p) - g0, G(*r) - g0; L_ = math.hypot(r[0] - p[0], r[1] - p[1]); d = ((r[0] - p[0]) / L_, (r[1] - p[1]) / L_); t = (-d[1] * .1, d[0] * .1); yt = .25
        b.extrude([(p[0] - t[0], p[1] - t[1]), (r[0] - t[0], r[1] - t[1]), (r[0] + t[0], r[1] + t[1]), (p[0] + t[0], p[1] + t[1])], min(y0, y1) - .3, yt, 'tnbmc', 'tnbmc')
        for h in (.12, 1.0): b.bar((p[0], yt + h, p[1]), (r[0], yt + h, r[1]), .022, 'tnihp')
        for i in range(int(L_ / .16)): x, z = p[0] + d[0] * i * .16, p[1] + d[1] * i * .16; [b.quad([(x - d[0] * .012 * sg, yt + .12, z - d[1] * .012 * sg), (x + d[0] * .012 * sg, yt + .12, z + d[1] * .012 * sg), (x + d[0] * .012 * sg, yt + 1., z + d[1] * .012 * sg), (x - d[0] * .012 * sg, yt + 1., z - d[1] * .012 * sg)], (-d[1] * sg, 0, d[0] * sg), 'tnihp') for sg in (1, -1)]
    k_ = b.side(-224.6, 360., -217.4, 370.6, 's'); k_.box(2.5, 5.2, .4, 1.25, .03, .06, 'tnihk'); k_.text('Kids Eat Free!', 3.85, .85, .28, .06, .07, 'tnframe', 'Arial', 'black')
    for x, z in ((-221.9, 368.9), (-219.2, 368.3)):
        b.bar((x, .1, z), (x, 2.5, z), .025, 'tnunit'); b.box(x, .1, z, .8, .74, .8, 'tnblk', 'tnblk')
        for i in range(8): p, r = [(x + 1.35 * math.cos(a), 2.1, z + 1.35 * math.sin(a)) for a in (i * math.pi / 4, (i + 1) * math.pi / 4)]; m = (i + .5) * math.pi / 4; b.tri([p, r, (x, 2.6, z)], (.4 * math.cos(m), .9, .4 * math.sin(m)), 'tnihu'); b.tri([r, p, (x, 2.58, z)], (0, -1, 0), 'tnihu')
    units(b, [(-230.7, 351.2, 3., 3.6, 1.6), (-224.6, 350.6, 1.6, 2.6, 1.4), (-228.6, 359., 2.2, 2.6, 1.3), (-228.4, 363.6, 2., 2.2, 1.4), (-225.6, 346.9, 1.4, 1., .7)], 6.2)
# ================================================================ Shops at 358 South 700 East
mat('tnshb', (.29, .175, .125), .88, 'brick', 2., course=.2, block=.4, joint=.012, js=-.35, grime=.3, alt=(.24, .14, .10), var=.25); mat('tnplum', (.030, .022, .055), .7, 'none', 2.); mat('tnwine', (.17, .022, .026), .7, 'none', 2.); mat('tnwood', (.34, .145, .050), .7, 'plaster', 2.8, course=.25, block=9999., joint=.015, js=.35, grime=.2); mat('tnyel', (.62, .45, .17), .85, 'plaster', 2.6, grime=.2); mat('tnthai', (.62, .27, .045), .5, 'none', 2.); mat('tnups', (.60, .33, .03), .4, 'none', 2.)
def shops358(b):
    far = b.lod; H = 6.3; X0, X1, ZF = -172.9, -114.6, 298.4
    P = [(X0, 276.9), (-137.6, 276.9), (-137.6, 270.1), (X1, 270.1), (X1, 291.2), (-121.9, ZF), (X0, ZF)]; b.top(P, 5.8, 'tnroof')
    def cap(w, a, c, h, d=.14): w.box(a, c, h - .3, h - .1, -.28, d * .5, 'tnbmc', always=not far); w.box(a, c, h - .1, h, -.28, d, 'tnbmc', always=True)
    W = b.walls(P)
    for w in W: w.face(0, w.L, 0, H - .05, 0, 'tnshb'); cap(w, 0, w.L, H - .05)
    s = b.side(X0, 290., -121.9, ZF, 's'); u = lambda x: x - X0
    GL = dict(frame=(.62, .64, .62), glass=(.24, .29, .30), mirror=.2, lit=.9, cool=.3, blinds=0, room=6)
    for a, c, z, h in ((-162.2, -155.9, 299.5, 7.1), (-144.4, -137.9, 299.4, 7.1), (-173.4, -169.4, 298.9, 6.4)):
        T = rect(a, 295.5, c, z); b.top(T, h - .3, 'tnroof')
        for w in b.walls(T): w.face(0, w.L, 0, h, 0, 'tnshb'); cap(w, 0, w.L, h)
    k = b.side(-162.2, 290., -155.9, 299.5, 's'); q = b.side(-144.4, 290., -137.9, 299.4, 's')
    def front(w, a, c, h, nx, ny, o=0.): wn(w, (a + c) / 2, .05, c - a, h, nx, ny, o + .02, 'tnihw', **GL)
    # Kokonut and the UPS Store in the raised pieces
    front(k, 1.0, 5.2, 4.0, 5, 3); clawn(k, .8, 5.3, 3.85, 4.75, .9, 'tnplum'); k.box(1.45, 4.3, 5.25, 6.3, 0, .16, 'tnblk', always=True)
    front(q, 1.0, 5.4, 4.0, 5, 3); clawn(q, .85, 5.45, 3.75, 4.5, .9)
    # flat black canopies between a row of transom lights and the shop windows
    for a, c in ((-168.4, -162.9), (-155.3, -151.0), (-150.4, -146.0), (-137.6, -131.7)): front(s, u(a), u(c), 4.5, 6, 4)
    for a, c in ((-169.2, -162.4), (-155.8, -145.6), (-137.8, -131.3)): s.box(u(a), u(c), 3.55, 3.85, 0, 1.1, 'tnblk', always=True)
    s.box(u(-137.75), u(-131.4), 4.75, 5.95, 0, .16, 'tnblk', always=True); s.box(u(-134.1), u(-131.4), 4.75, 5.95, .1, .18, 'tnthai', always=True)
    for a, c in ((-130.7, -128.1), (-126.9, -124.3)): clawn(s, u(a), u(c), 3.6, 4.5, .8, 'tnwine'); front(s, u(a) + .15, u(c) - .15, 3.7, 3, 3)
    # ---- the corner to 700 East: a wooden panel wider at the top, a yellow pier, a white canopy
    d = wall3(b, (-121.9, ZF), (X1, 291.2), (-140., 285.)); L = d.L
    d.poly([(1.6, 3.3), (L - 1.5, 3.3), (L - 1.2, 8.6), (.5, 8.6)], .55, 'tnwood'); d.quad([(.5, 8.6, .55), (L - 1.2, 8.6, .55), (L - 1.2, 8.6, -.7), (.5, 8.6, -.7)], d.N(0, 1, 0), 'tnwood'); d.quad([(1.6, 3.3, -.7), (1.6, 3.3, .55), (.5, 8.6, .55), (.5, 8.6, -.7)], d.N(-1, 0, 0), 'tnwood'); d.quad([(L - 1.5, 3.3, .55), (L - 1.5, 3.3, -.7), (L - 1.2, 8.6, -.7), (L - 1.2, 8.6, .55)], d.N(1, 0, 0), 'tnwood'); d.quad([(L - 1.2, 5.8, -.7), (.5, 5.8, -.7), (.5, 8.6, -.7), (L - 1.2, 8.6, -.7)], d.N(0, 0, -1), 'tnwood')
    d.box(L - 1.5, L + .1, 0, 7.4, -.5, .4, 'tnyel', always=True); d.box(2.2, L - .6, 3.25, 3.65, 0, 2.0, 'tnframe', always=True); wn(d, L / 2 + .3, .05, L - 3.6, 3.1, 6, 2, .03, 'tnblk', **SH)
    if far: return
    d.poly(ell(L / 2 - .1, 5.9, 1.35, .75, 22), .57, 'tnjdark'); d.poly(ell(L / 2 - .1, 5.9, 1.15, .58, 22), .58, 'tnwood'); d.text('GR', L / 2 - .1, 5.95, .42, .58, .62, 'tnjdark', 'Georgia', 'bold'); d.text('KITCHEN', L / 2 - .1, 5.6, .26, .58, .62, 'tnjdark', 'Georgia', 'bold')
    k.text('KOKONUT', 2.88, 5.68, .42, .16, .2, 'tnframe', 'Arial', 'black'); k.text('ISLAND GRILL', 2.88, 5.38, .17, .16, .19, 'tnframe', 'Arial', 'bold'); k.disc(2.88, 6.28, .2, .05, .15, 'tngold', 12)
    s.box(u(-155.3), u(-151.4), 4.75, 5.35, 0, .1, 'tnblk'); s.text('THE JOINT', u(-154.15), 4.9, .34, .1, .14, 'tnframe', 'Arial', 'black'); s.text('chiropractic', u(-152.3), 4.92, .26, .1, .13, 'tnframe', 'Arial', 'normal')
    s.text('Nails', u(-149.4), 4.85, .55, .02, .12, 'tnbkblue', 'Brush Script MT', 'normal'); s.text('Spa', u(-146.9), 4.85, .55, .02, .12, 'tnbkblue', 'Brush Script MT', 'normal'); s.text('7', u(-148.05), 4.85, .8, .02, .12, 'tnkfcr', 'Arial', 'black')
    q.text('THE UPS STORE', 3.72, 5.55, .46, .02, .14, 'tngold', 'Arial', 'bold'); q.poly([(.95, 5.35), (1.25, 5.6), (1.25, 6.2), (.65, 6.2), (.65, 5.6)], .06, 'tnups')
    s.text('TOP', u(-136.6), 5.0, .72, .16, .2, 'tnframe', 'Arial', 'black'); s.text('THAI', u(-132.8), 5.0, .72, .18, .22, 'tnframe', 'Arial', 'black'); s.disc(u(-134.7), 5.3, .4, .16, .2, 'tnbmc', 16)
    for x in (-173., -169.6, -145.3, -131., -123.6): s.box(u(x) - .1, u(x) + .1, 3.9, 4.4, 0, .25, 'tnblk') if x > -169 else None
    units(b, [(-166.4, 281.2, 2.2, 2.6, 1.3), (-164.5, 284., 4., 1.4, 1.1), (-166.2, 288.6, 2.4, 2.8, 1.3), (-159.6, 285.4, 1.4, 1.6, .9), (-159.4, 288.4, 1.6, 2.2, .9), (-156.6, 283.4, 1.4, 3., 1.), (-152.4, 288.2, 1.8, 2.2, .9), (-147., 288., 2., 2.2, 1.), (-139.2, 286.6, 4.6, 1.6, 1.4), (-136.3, 290.6, 2.2, 2.6, 1.5), (-134.2, 274.4, 2.8, 2.6, 1.4), (-134.2, 281.4, 1.6, 2., 1.), (-126.4, 274.2, 2.8, 2.4, 1.2), (-125., 285.6, 2.8, 2.6, 1.3), (-120.9, 282., 1.8, 5.4, 1.3), (-117.2, 285.4, 3.2, 3.8, 1.5)], 5.8)

# ================================================================ Seven 65 Lofts, 765 East 400 South
mat('tnshg', (.125, .12, .115), .92, 'plaster', 2., course=.14, block=.33, joint=.012, js=.45, grime=.3, alt=(.095, .092, .088), var=.35); mat('tnlsage', (.175, .20, .165), .85, 'none', 2., grime=.2); mat('tnltan', (.38, .335, .255), .88, 'plaster', 2.6, grime=.3); mat('tnlgrn', (.18, .21, .19), .85, 'plaster', 2.6, course=9., block=.30, joint=.012, js=.5, grime=.3); mat('tnlred', (.165, .032, .023), .85, 'plaster', 2.6, grime=.25); mat('tnldoor', (.24, .022, .018), .6, 'none', 2.); mat('tnlbeam', (.36, .17, .065), .8, 'plaster', 2., grime=.2)
LW = dict(frame=(.62, .62, .58), glass=(.24, .29, .32), mirror=.22, lit=.4, cool=.15, blinds=.6, room=3.2)
def ridge(b, a0, a1, c, w0, w1, y, h, along, m='tnshg', rake=(1, 1), o=0.):
    """A gable roof as it is seen: slabs of shingle, white boards along the slopes. c: line of the ridge, w0/w1: run to either side, y: eave, h: rise."""
    P = lambda u, v, yy: (u, yy, v) if along == 'x' else (v, yy, u)
    for s_, w in ((-1, w0), (1, w1)):
        l = math.hypot(w, h); n = P(0, s_ * h / l, 1); n = (n[0], w / l, n[2]) if along == 'x' else (n[0], w / l, n[2]); n = (0, w / l, s_ * h / l) if along == 'x' else (s_ * h / l, w / l, 0)
        b.quad([P(a0, c + s_ * w, y), P(a1, c + s_ * w, y), P(a1, c, y + h), P(a0, c, y + h)], n, m, None, [(0, 0), (a1 - a0, 0), (a1 - a0, l), (0, l)])
        if b.lod: continue
        b.quad([P(a0, c + s_ * w, y - .2), P(a1, c + s_ * w, y - .2), P(a1, c, y + h - .2), P(a0, c, y + h - .2)], (-n[0], -n[1], -n[2]), 'tnframe', ao=.6); b.quad([P(a0, c + s_ * w, y - .2), P(a1, c + s_ * w, y - .2), P(a1, c + s_ * w, y), P(a0, c + s_ * w, y)], (0, 0, s_) if along == 'x' else (s_, 0, 0), 'tnframe')
        for a, e, on in ((a0, -1, rake[0]), (a1, 1, rake[1])):
            if on: k = (e, 0, 0) if along == 'x' else (0, 0, e); b.quad([P(a, c + s_ * w, y - .22), P(a, c, y + h - .22), P(a, c, y + h + .02), P(a, c + s_ * w, y + .02)], k, 'tnframe')
def ctower(b, x0, x1, z0, z1, h, flues=2):
    b.extrude(rect(x0, z0, x1, z1), 0, h, 'tnlred', 'tnlred'); b.extrude(rect(x0 - .1, z0 - .1, x1 + .1, z1 + .1), h, h + .16, 'tnframe', 'tnframe')
    if not b.lod: [b.lathe((x0 + x1) / 2 + (i - .5) * .8, (z0 + z1) / 2, [(.17, h + .16), (.17, h + .75)], 'tnblk', 8) for i in range(flues)]
def skin(w, a, c, h, y=2.4):
    w.face(a, c, 0, y, 0, 'tnlgrn'); w.face(a, c, y, h, 0, 'tnltan')
def rail(w, a, c, y, d, o=0., lattice=False):
    if w.s.lod: return
    w.box(a, c, y - .32, y, o, o + d, 'tnlbeam' if not lattice else 'tnframe'); Q = [(a, o), (a, o + d - .04), (c, o + d - .04), (c, o)]; m = 'tnframe' if lattice else 'tnlbeam'
    for (p, q), (r, t) in zip(Q, Q[1:]):
        for h in ((.12, .95) if lattice else (.95,)): w.s.bar(w.p(p, y + h, q), w.p(r, y + h, t), .03, m)
        L = math.hypot(r - p, t - q); n = max(1, round(L / (.55 if lattice else .16)))
        for i in range(n):
            f0, f1 = i / n, (i + 1) / n; A = lambda f, yy: w.p(p + (r - p) * f, yy, q + (t - q) * f)
            if lattice: w.s.bar(A(f0, y + .12), A(f1, y + .95), .018, m); w.s.bar(A(f1, y + .12), A(f0, y + .95), .018, m)
            else: w.s.bar(A(f0, y), A(f0, y + .95), .012, 'tnblk')
def loftA(b, xc, zr, f):
    """A house of the front rows: 31 m long, ridge along x; f=1 looks south."""
    far = b.lod; Z = lambda v: zr + f * v; o = 's' if f > 0 else 'n'; r = 'n' if f > 0 else 's'; sd = lambda a, c, v0, v1, d: b.side(a, min(Z(v0), Z(v1)), c, max(Z(v0), Z(v1)), d)
    # main roof (with the open well between the two halves), the pair of front gables, the two gables at the back
    ridge(b, xc - 15.8, xc + 15.8, zr, 6.2 if f < 0 else 5.4, 6.2 if f > 0 else 5.4, 5.35, 4.05, 'x')
    for s in (-1, 1): ridge(b, *sorted((Z(1.6), Z(9.1))), xc + s * 4.6, 4.5, 4.5, 5.05, 3.1, 'z', rake=(f < 0, f > 0)); ridge(b, *sorted((Z(-1.6), Z(-8.4))), xc + s * 11.95, 3.85, 3.85, 5.25, 2.9, 'z', rake=(f > 0, f < 0))
    # walls
    for d in 'we':
        w = b.side(xc - 15.2, zr - 7.9 if f > 0 else zr - 5.6, xc + 15.2, zr + 5.6 if f > 0 else zr + 7.9, d); L = w.L; m = 7.9 if (d == 'w') == (f > 0) else 5.6; skin(w, 0, L, 5.3); w.poly([(m - 5.3, 5.3), (m + 5.3, 5.3), (m, 9.2)], 0, 'tnltan')
        if not far: [wn(w, m + u, y, 1.0, 1.4, 1, 2, .02, 'tnframe', **LW) for u in (-2.6, 2.6) for y in (.7, 3.55)]; wn(w, m, 6.3, 1.1, .8, 2, 1, .02, 'tnframe', **LW)
    for s in (-1, 1):
        a, c = sorted((xc + s * 15.2, xc + s * 8.7)); w = sd(a, c, 0, 5.6, o); skin(w, 0, w.L, 5.35); k = lambda u: u if s < 0 and f > 0 or s > 0 and f < 0 else w.L - u
        wn(w, k(1.35), 3.35, .85, 1.75, 1, 2, .02, 'tnframe', **LW); wn(w, k(1.6), .55, 1.3, 1.5, 2, 1, .02, 'tnframe', **LW)
        if not far:
            w.box(k(4.25) - .5, k(4.25) + .5, 2.65, 4.85, 0, .06, 'tnldoor'); w.box(k(4.25) - .62, k(4.25) + .62, 2.65, 4.97, 0, .04, 'tnframe'); w.box(k(5.5) - .5, k(5.5) + .5, .05, 2.2, 0, .05, 'tnldoor')
            u0, u1 = sorted((k(2.5), k(6.4))); rail(w, u0, u1, 2.65, 1.9)
            for e in (.0, .95):   # the open stairs, dark steel, two flights
                p0, p1, p2 = (k(5.9), .0, 3.3 - e), (k(3.6), 1.35, 3.3 - e), (k(5.9), 2.62, 2.35 - e * .3); w.s.bar(w.p(*p0), w.p(*p1), .05, 'tnblk'); w.s.bar(w.p(p1[0], p1[1], p1[2] - .9 * (e == 0) * 0), w.p(p2[0], p2[1], p2[2] - .4), .05, 'tnblk'); w.s.bar(w.p(p0[0], 1.0, p0[2]), w.p(p1[0], 2.35, p1[2]), .025, 'tnblk')
            for i in range(8): t = i / 7; w.box(*sorted((k(5.9 - 2.3 * t) - .14, k(5.9 - 2.3 * t) + .14)), 1.35 * t, 1.35 * t + .05, 2.3, 3.3, 'tnblk')
        # back wings and the flank walls of both kinds of gable
        a, c = sorted((xc + s * 15.2, xc + s * 8.7)); w = sd(a, c, -7.9, 0, r); skin(w, 0, w.L, 5.3); w.poly([(0, 5.3), (w.L, 5.3), (w.L / 2, 7.85)], 0, 'tnltan'); [wn(w, w.L / 2, y, 1.7, 1.9 if y < 3 else 1.6, 2, 1, .02, 'tnframe', **LW) for y in (.15, 3.2)]
        if not far: rail(w, w.L / 2 - 1.5, w.L / 2 + 1.5, 2.95, 1.3, 0, True)
        w = sd(a, c, -7.9, -4.9, 'e' if s < 0 else 'w'); skin(w, 0, w.L, 5.3)
        a, c = sorted((xc + s * 8.7, xc)); w = sd(a, c, 5.6, 8.7, 'w' if s < 0 else 'e'); skin(w, 0, w.L, 5.1)
        w = sd(a, c, 0, 8.7, o); L = w.L; g = (lambda u: u) if (s < 0) == (f > 0) else (lambda u: L - u); w.face(0, L, 0, 2.55, 0, 'tnlgrn'); w.face(0, L, 2.55, 5.1, 0, 'tnltan'); w.poly([(g(0), 5.1), (g(L), 5.1), (g(4.1), 8.0)] if g(0) < g(L) else [(g(L), 5.1), (g(0), 5.1), (g(4.1), 8.0)], 0, 'tnltan')
        wn(w, g(5.0), 2.95, 1.75, 2.05, 2, 1, .02, 'tnframe', **LW); wn(w, g(5.0), .25, 1.75, 2.0, 2, 1, .02, 'tnframe', **LW); w.box(*sorted((g(L), g(L - 1.15))), 0, 2.35, 0, .03, 'tnjdark', always=True)
        if not far: rail(w, *sorted((g(3.35), g(6.9))), 2.95, 1.25, 0, True); w.box(0, L, 2.5, 2.62, 0, .05, 'tnframe'); w.box(g(3.4) - .1, g(3.4) + .1, 4.5, 4.85, 0, .15, 'tnblk')
        ctower(b, xc + s * 6.45 - .98, xc + s * 6.45 + .98, *sorted((Z(8.2), Z(10.0))), 9.75); ctower(b, xc + s * 15.5 - .9, xc + s * 15.5 + .9, *sorted((Z(2.9), Z(5.3))), 9.75)
        if not far: ctower(b, xc + s * 1.9 - .5, xc + s * 1.9 + .5, *sorted((Z(-4.3), Z(-3.3))), 9.6)
    w = sd(xc - 8.7, xc + 8.7, -4.9, 0, r); skin(w, 0, w.L, 5.4); w.face(w.L / 2 - 1.2, w.L / 2 + 1.2, 0, 5.4, .02, 'tnjdark'); [wn(w, w.L / 2 + u, y, 1.5, 1.5, 2, 1, .02, 'tnframe', **LW) for u in ((-4, 4) if far else (-6.6, -3.2, 3.2, 6.6)) for y in (.7, 3.4)]
    if not far: [w.box(w.L / 2 + s * 4.9 - .5, w.L / 2 + s * 4.9 + .5, 2.65, 4.8, 0, .06, 'tnldoor') for s in (-1, 1)]; rail(w, w.L / 2 - 6., w.L / 2 + 6., 2.65, 1.6)
def loftend(b, d, xr, zc, s, X):
    """The outer end as seen from 700 East (spAurbhXXg8 37.1): French window and sage board balcony, timber landing with red doors, open steel stair."""
    m = d.L / 2 + (.5 if s > 0 else -.5); wn(d, m, 2.95, 1.6, 2.05, 2, 1, .03, 'tnframe', **LW); wn(d, m, .5, 1.6, 1.5, 2, 1, .03, 'tnframe', **LW)
    if b.lod: return
    d.box(0, d.L, 2.3, 2.5, 0, .05, 'tnltan'); d.box(m - 1.7, m + 1.7, 2.6, 2.92, 0, 1.2, 'tnltan', 'tnslab')
    for y0, y1 in ((3.62, 3.85), (3.02, 3.14)): d.box(m - 1.7, m + 1.7, y0, y1, 1.12, 1.2, 'tnlsage'); [d.box(e - .04, e + .04, y0, y1, 0, 1.15, 'tnlsage') for e in (m - 1.66, m + 1.66)]
    for i in range(14): u = m - 1.6 + 3.2 * i / 13; d.quad([(u - .05, 3.14, 1.15), (u + .05, 3.14, 1.15), (u + .05, 3.62, 1.15), (u - .05, 3.62, 1.15)], d.N(), 'tnlsage')
    e = b.side(min(X(-5.5), X(-2)), zc + 3.2, max(X(-5.5), X(-2)), zc + 12.3, 'w' if s > 0 else 'e'); k = (lambda z: z) if s > 0 else (lambda z: e.L - z); a, c = sorted((k(0), k(4.6))); rail(e, a, c, 2.72, 2.5)
    for z in (1.2, 3.7): e.box(k(z) - .5, k(z) + .5, 2.72, 4.85, 0, .05, 'tnldoor'); e.box(k(z) - .62, k(z) + .62, 2.72, 4.97, 0, .035, 'tnframe'); e.box(k(z) - .5, k(z) + .5, .05, 2.2, 0, .05, 'tnldoor')
    for z in (0.3, 4.3): e.box(k(z) - .09, k(z) + .09, -1., 2.45, 2.2, 2.38, 'tnlbeam')
    for o in (1.35, 2.35): e.s.bar(e.p(k(4.6), 2.6, o), e.p(k(8.6), .1, o), .06, 'tnblk'); e.s.bar(e.p(k(4.6), 3.6, o), e.p(k(8.6), 1.1, o), .025, 'tnblk')
    for i in range(10): t = (i + .5) / 10; z = 4.6 + 4. * t; q = sorted((k(z - .15), k(z + .15))); e.box(q[0], q[1], 2.6 - 2.5 * t, 2.65 - 2.5 * t, 1.35, 2.35, 'tnblk')
def loftB(b, xr, zc, s, y=0.):
    """Half a house of the back row: ridge along z; s=1: the back wing on the west, the front wing on the east."""
    far = b.lod; X = lambda u: xr + s * u; S = lambda a, c: sorted((X(a), X(c)))
    ridge(b, zc - 3.6, zc + 10.9, xr, 6.0, 6.0, 5.45, 4.35, 'z'); ridge(b, *S(-9.0, -2.4), zc, 3.7, 3.7, 5.7, 2.9, 'x', rake=(s > 0, s < 0)); ridge(b, *S(2.4, 9.2), zc + 7.6, 3.9, 3.9, 5.6, 2.9, 'x', rake=(s < 0, s > 0))
    b.quad([(X(-6.), 5.05, zc + 12.7), (X(6.), 5.05, zc + 12.7), (X(6.), 6.7, zc + 10.7), (X(-6.), 6.7, zc + 10.7)], (0, .77, .64), 'tnshg'); b.quad([(X(-6.), 5.05, zc + 12.7), (X(6.), 5.05, zc + 12.7), (X(6.), 4.85, zc + 12.7), (X(-6.), 4.85, zc + 12.7)], (0, 0, 1), 'tnframe')
    M = rect(*[v for v in (S(-5.5, 5.5)[0], zc - 3.2, S(-5.5, 5.5)[1], zc + 12.3)]); W = [(M, 5.5), (rect(S(-8.6, -5.5)[0], zc - 3.2, S(-8.6, -5.5)[1], zc + 3.2), 5.7), (rect(S(5.5, 8.8)[0], zc + 4.2, S(5.5, 8.8)[1], zc + 11.1), 5.6)]
    for P, h in W: [skin(w, 0, w.L, h) for w in b.walls(P)]
    n = b.side(M[0][0], zc - 3.2, M[1][0], zc + 10.6, 's'); n = b.side(min(X(-5.5), X(5.5)), zc, max(X(-5.5), X(5.5)), zc + 10.6, 's'); n.poly([(.3, 5.5), (n.L - .3, 5.5), (n.L / 2, 9.6)], 0, 'tnltan'); wn(n, n.L / 2, 7.1, 1.5, .85, 2, 1, .02, 'tnframe', **LW)
    q = b.side(min(X(-5.5), X(5.5)), zc - 3.2, max(X(-5.5), X(5.5)), zc, 'n'); q.poly([(0, 5.5), (q.L, 5.5), (q.L / 2, 9.5)], 0, 'tnltan')
    d = b.side(min(X(-8.6), X(0)), zc - 3.2, max(X(-8.6), X(0)), zc + 3.2, 'w' if s > 0 else 'e'); d.poly([(0, 5.7), (d.L, 5.7), (d.L / 2, 8.4)], 0, 'tnltan'); loftend(b, d, xr, zc, s, X); e = b.side(min(X(8.8), X(0)), zc + 4.2, max(X(8.8), X(0)), zc + 11.1, 'e' if s > 0 else 'w'); e.poly([(0, 5.6), (e.L, 5.6), (e.L / 2, 8.3)], 0, 'tnltan')
    g = b.side(min(X(-5.5), X(5.5)), zc, max(X(-5.5), X(5.5)), zc + 12.3, 's'); L = g.L
    if not far: g.face(L / 2 - 1.2, L / 2 + 1.2, 2.5, 5., .02, 'tnlgrn'); [wn(g, L / 2 + u, .5, 1.6, 1.5, 2, 1, .02, 'tnframe', **LW) for u in (-3.4, 3.4)]; [g.box(L / 2 + u - 1.9, L / 2 + u + 1.9, 2.45, 2.6, 0, .08, 'tnframe') for u in (-3.4, 3.4)]
    ctower(b, *S(-4.4, -2.5), zc + 11.0, zc + 12.9, 10.2)
    if not far: ctower(b, *S(8.4, 9.5), zc + 5.2, zc + 6.6, 9.8)
def lofts_se(b): loftA(b, 34.4, 345.3, 1); loftA(b, 34.4, 325.9, -1)
def lofts_sw(b): loftA(b, -4.6, 345.0, 1); loftA(b, -4.6, 325.4, -1)
def deckB(b, x0, x1, z0, z1): b.extrude(rect(x0, z0, x1, z1), 0, 3.1, 'tnlgrn', 'tnlbeam')
def lofts_nw(b): loftB(b, -56.2, 285.3, 1); loftB(b, -36.6, 285.3, -1); deckB(b, -49.6, -43.2, 284.4, 288.6)
def lofts_n(b): loftB(b, -16.9, 285.1, 1); loftB(b, 2.4, 285.1, -1); deckB(b, -10.0, -4.6, 284.4, 288.6)
def lofts_ne(b): loftB(b, 22.1, 285.0, 1); loftB(b, 42.8, 291.2, -1)
# ================================================================ The Mercer Downtown, 556 East 300 South
# Seen: north and west side of the west arm (iUR8QeqjAe0 2694-2700). The plan and the lidar mirror it for the east arm, so the model does too; court and south side unseen, plain.
mat('tnmcr', (.47, .40, .245), .88, 'plaster', 2.8, grime=.3); mat('tnmcrb', (.45, .385, .235), .85, 'plaster', 2.8, course=99., block=.42, joint=.05, js=-.35, grime=.3); mat('tnmbr', (.175, .080, .055), .9, 'brick', 2., course=.075, block=.22, joint=.012, js=-.8, grime=.25); mat('tnmw', (.56, .55, .51), .7, 'plaster', 2.8, grime=.3)
FM = [-.1, 2.9, 5.95, 9.0]; WM = dict(frame=(.60, .60, .57), glass=(.10, .20, .34), mirror=.3, lit=.4, cool=.15, blinds=.4)
def mercer(b):
    far = b.lod; T = 13.55
    def corn(w, a, c, thick=False, e=.0):
        if far: w.box(a, c, 12.3 if thick else 11.95, T if thick else 12.65, 0, .4, 'tnmw', always=True); return
        for y0, y1, d in (((12.25, 12.5, .12), (12.5, 13.1, .28), (13.1, T, .5)) if thick else ((11.95, 12.2, .14), (12.2, 12.42, .28), (12.42, 12.65, .42), (13.3, T, .16))): w.box(a - d * e, c + d * e, y0, y1, 0, d, 'tnmw')
    def wall(w, a, c, brick=True, bat=(), top=T):
        if far: w.face(a, c, -3.4, FM[1] - .1, 0, 'tnmbr' if brick else 'tnmcr'); w.face(a, c, FM[1] - .1, top, 0, 'tnmcr'); return
        w.face(a, c, -3.4, FM[0] + .05, 0, 'tnslab'); w.face(a, c, FM[0] + .05, FM[1] - .1, 0, 'tnmbr' if brick else 'tnmcr'); w.face(a, c, FM[1] - .1, 8.72, 0, 'tnmcrb' if bat else 'tnmcr'); w.face(a, c, 8.72, top, 0, 'tnmcr')
        w.box(a, c, 8.72, 9.08, 0, .06, 'tnmw')
    def rl(w, pts, y, h=1.05):
        if far: return
        for (u0, o0), (u1, o1) in zip(pts, pts[1:]):
            L = math.hypot(u1 - u0, o1 - o0); n = max(1, round(L / .17)); q = (u1 - u0, o1 - o0); A = lambda t, v: w.p(u0 + q[0] * t, v, o0 + q[1] * t)
            for v0, v1 in ((y + .06, y + .12), (y + h - .07, y + h)):
                b.quad([A(0, v0), A(1, v0), A(1, v1), A(0, v1)], None, 'tnmw')
            b.quad([A(0, y + h), A(1, y + h), w.p(u1 - q[1] / L * .06, y + h, o1 + q[0] / L * .06), w.p(u0 - q[1] / L * .06, y + h, o0 + q[0] / L * .06)], (0, 1, 0), 'tnmw')
            for i in range(n + 1):
                t = i / n; s = .03 / L if i % 9 else .05 / L; b.quad([A(t - s, y + .12), A(t + s, y + .12), A(t + s, y + h - .07), A(t - s, y + h - .07)], None, 'tnmw')
    D = lambda w, u, y, W=.95, n=1, H=2.15, o=.02: (w.box(u - W / 2 - .12, u + W / 2 + .12, y, y + H + .14, o - .02, o + .03, 'tnmw'), wn(w, u, y + .05, W, H, n, 1, o + .04, 'tnframe', **WM))
    for s in (-1, 1):
        X = lambda u: -424.35 + s * u
        def Nw(u0, u1, z): x0, x1 = sorted((X(u0), X(u1))); return b.side(x0, z, x1, z + 3, 'n'), (lambda u: x1 - X(u))
        def Ow(z0, z1, u): x = X(u); return (b.side(x, z0, x + 3, z1, 'w'), lambda z: z - z0) if s < 0 else (b.side(x - 3, z0, x, z1, 'e'), lambda z: z1 - z)
        def Iw(z0, z1, u): x = X(u); return (b.side(x - 3, z0, x, z1, 'e'), lambda z: z1 - z) if s < 0 else (b.side(x, z0, x + 3, z1, 'w'), lambda z: z - z0)
        S = lambda f, a, c: sorted((f(a), f(c)))
        # the long outer side: windows, balconies let into the wall (white beside the top one, brick beside the lower ones)
        w, f = Ow(180.1, 208.9, 25.4); wins = (182.9, 186.4, 192.7, 195.9, 202.2, 205.7); bal = (189.85, 199.0)
        if far:
            grid(w, 0, w.L, FM[0], T, [w.L * (i + .5) / 8 for i in range(8)], [y + .85 for y in FM], 1.5, 1.45, 'tnmcr', **WM); w.face(0, w.L, -3.4, FM[0], 0, 'tnslab')
        else:
            for k, y in enumerate(FM):
                y0 = FM[0] + .05 if k == 0 else y - .15; y1 = T if k == 3 else FM[k + 1] - .15; m = 'tnmbr' if k == 0 else 'tnmcr'
                w.holes(0, w.L, y0, y1, [Hole(f(z), y + .02, 2.5, 2.6, 0, 1.5, None, 'tnmcr' if k == 3 else 'tnmbr', back='tnmcr') for z in bal], m)
                for z in wins: wn(w, f(z), y + .8, 1.6, 1.5, 2, 1, .03, 'tnframe', **WM); w.box(f(z) - .9, f(z) + .9, y + .66, y + .8, 0, .07, 'tnmw')
                for z in bal:
                    D(w, f(z), y + .02, 1.1, 1, 2.1, -1.48); w.box(f(z) - 1.55, f(z) + 1.55, y - .22, y + .02, 0, .16, 'tnmw')
                    for e in (-1, 1): w.box(f(z) + e * 1.42 - .17, f(z) + e * 1.42 + .17, y + .02, y + 2.75, 0, .13, 'tnmw' if k == 3 else 'tnmbr')
                    rl(w, [(f(z) - 1.25, .05), (f(z) + 1.25, .05)], y + .02)
            w.face(0, w.L, -3.4, FM[0] + .05, 0, 'tnslab'); w.box(0, w.L, 8.72, 9.0, 0, .05, 'tnmw')
        corn(w, 0, w.L, e=1); w, f = Nw(25.4, 20.3, 180.1); wall(w, 0, w.L); corn(w, 0, w.L)
        # corner: three open floors round a brick pier, roof terrace, the set-back top floor with its ribbon of glass
        w, f = Ow(173.9, 180.1, 20.3); w.face(0, w.L, FM[3], T, 0, 'tnmcr'); corn(w, 0, w.L)
        if not far:
            a, c = S(f, 174.5, 177.6); w.box(a - .1, c + .1, FM[3] + .1, 11.35, 0, .05, 'tnmw'); w.face(a, c, FM[3] + .15, 11.28, .07, 'tnframe', Pat((c - a) / 4, 2.1, .04, (c - a) / 4 - .04, .05, 2.05, .06, 0, 1, 1, **{**WK, **WM}), 4, 1); D(w, f(178.4), FM[3], .9, 1, 2.2)
            for z in (174.7, 176.6, 178.5): w.box(f(z) - .07, f(z) + .07, 11.6, 11.8, 0, .14, 'tnblk')
        for k in range(3):
            y = FM[k]; w, f = Ow(173.9, 180.1, 22.15); w.face(0, w.L, y, FM[k + 1] - .3, 0, 'tnmbr' if k == 0 else 'tnmcr')
            if not far: D(w, f(175.6), y, 2.0, 2); D(w, f(178.6), y, .9)
        w, f = Nw(22.15, 16.15, 173.9); wall(w, 0, w.L, bat=1); w.face(*S(f, 20.3, 16.15), FM[3], T, .01, 'tnmcr'); corn(w, *S(f, 20.3, 16.15))
        for k in range(4):
            y = FM[k]; R = rect(min(X(20.3), X(24.05)), 173.2, max(X(20.3), X(24.05)), 180.1); b.extrude(R, y - .34, y, 'tnmw', 'tnslab'); b.top(R, y - .34, 'tnmw', down=True, ao=.6)
            if far: continue
            q = b.side(min(X(22.15), X(24.05)), 173.2, max(X(22.15), X(24.05)), 180., 'w' if s < 0 else 'e'); g = (lambda z: z - 173.2) if s < 0 else (lambda z: 180. - z); c = [(g(180.), -.07), (g(173.5), -.07), (g(173.27), -.07), (g(173.27), -1.9 if k < 3 else -3.7)]; rl(q, c[::-1] if s < 0 else c, y, 1.1)
        b.box(X(23.75), -3.4, 176.6, .5, 3.3, 6.8, 'tnslab'); b.extrude(rect(min(X(20.3), X(24.)), 173.3, max(X(20.3), X(24.)), 180.1), -3.4, FM[0] - .3, 'tnslab', None)
        b.box(X(23.72), FM[0], 173.55, .62, FM[2] - .3 - FM[0], .62, 'tnmbr'); b.box(X(23.72), FM[2], 173.55, .48, FM[3] - .3 - FM[2], .48, 'tnmw')
        # the narrow balconies between corner and bay under a white slab
        x0, x1 = sorted((X(19.7), X(16.15)))
        b.extrude(rect(x0 - .2, 172.4, x1, 173.9), FM[3] - .35, FM[3], 'tnmw', 'tnmw'); b.top(rect(x0 - .2, 172.4, x1, 173.9), FM[3] - .35, 'tnmw', down=True); b.extrude(rect(x0, 172.6, x1, 173.9), -3.4, FM[0] - .2, 'tnslab', None)
        for u in (19.45, 16.45)[:1 if far else 2]:
            b.box(X(u), FM[0], 172.85, .5, FM[2] - .3 - FM[0], .5, 'tnmbr'); b.box(X(u), FM[2], 172.85, .4, FM[3] - .35 - FM[2], .4, 'tnmw')
        w, f = Nw(19.7, 16.15, 173.9)
        for k in range(3):
            y = FM[k]; b.extrude(rect(x0, 172.6, x1, 173.9), y - .3, y, 'tnmw', 'tnslab'); b.top(rect(x0, 172.6, x1, 173.9), y - .3, 'tnmw', down=True, ao=.6)
            if not far: D(w, f(18.4), y, .9, 1); wn(w, f(17.1), y + .85, .8, 1.3, 1, 1, .03, 'tnframe', **WM); e = f(19.7), f(16.15); rl(w, [(e[0], .05), (e[0], 1.24), (e[1], 1.24)] if e[0] < e[1] else [(e[1], 1.24), (e[0], 1.24), (e[0], .05)], y)
        if not far: a, c = S(f, 19.6, 16.6); w.box(a - .1, c + .1, FM[3] + .15, 11.5, 0, .06, 'tnmw'); w.face(a, c, FM[3] + .2, 11.45, .08, 'tnframe', Pat((c - a) / 5, 2.25, .035, (c - a) / 5 - .035, .04, 2.21, .06, 0, 1, 2, **{**WK, **WM}), 5, 1)
        # the bay: battens under the belt, plain above, the thick cornice
        w, f = Nw(16.15, 8.25, 172.8); wall(w, 0, w.L, bat=1); corn(w, 0, w.L, True, 1)
        for u, W in ((14.9, 1.0), (12.6, 1.5), (9.7, 1.0)):
            for k in (1, 2, 3): wn(w, f(u), FM[k] + .7, W, 1.65, 1 if W < 1.2 else 2, 1, .03, 'tnframe', **WM); w.box(f(u) - W / 2 - .1, f(u) + W / 2 + .1, FM[k] + .55, FM[k] + .7, 0, .08, 'tnmw')
        for z1, g in ((173.9, Ow), (176.4, Iw)): w, f = g(172.8, z1, 16.15 if g is Ow else 8.25); wall(w, 0, w.L, bat=1); corn(w, 0, w.L, True)
        # inner corner: terrace over three open floors again (lidar), then the plain court wall
        w, f = Nw(8.25, 4.35, 176.4); wall(w, 0, w.L); corn(w, 0, w.L); x0, x1 = sorted((X(8.25), X(4.35)))
        for k in range(3 if far else 0, 4):
            R = rect(x0, 174., x1, 176.4); b.extrude(R, FM[k] - .3, FM[k], 'tnmw', 'tnslab'); b.top(R, FM[k] - .3, 'tnmw', down=True, ao=.6); e = f(8.25), f(4.35); rl(w, [(e[0], 2.34), (e[1], 2.34), (e[1], .05)] if e[0] < e[1] else [(e[1], .05), (e[1], 2.34), (e[0], 2.34)], FM[k])
            if not far: D(w, f(6.4), FM[k], 1.8, 2)
        b.extrude(rect(x0, 174., x1, 176.4), -3.4, FM[0] - .3, 'tnslab', None)
        if not far: b.box(X(4.7), FM[0], 174.35, .6, FM[2] - .3 - FM[0], .6, 'tnmbr'); b.box(X(4.7), FM[2], 174.35, .46, FM[3] - .3 - FM[2], .46, 'tnmw')
        w, f = Iw(176.4, 199.6, 4.35); wall(w, 0, w.L); corn(w, 0, w.L)
        # south end
        w, f = Ow(208.9, 215.5, 24.3); wall(w, 0, w.L); corn(w, 0, w.L); q = b.side(*(X(24.3), 215.5, X(13.6), 216) if s < 0 else (X(13.6), 215.5, X(24.3), 216), 's'); q = b.side(min(X(24.3), X(13.6)), 210, max(X(24.3), X(13.6)), 215.5, 's'); wall(q, 0, q.L); corn(q, 0, q.L)
        q = b.side(min(X(24.3), X(25.4)), 200, max(X(24.3), X(25.4)), 208.9, 's'); q.face(0, q.L, -3.4, T, 0, 'tnmcr')
        O = [(X(25.4), 180.1), (X(20.3), 180.1), (X(20.3), 173.9), (X(16.15), 173.9), (X(16.15), 172.8), (X(8.25), 172.8), (X(8.25), 176.4), (X(4.35), 176.4), (X(4.35), 199.6), (X(0), 199.6), (X(0), 200.6), (X(13.6), 200.6), (X(13.6), 215.5), (X(24.3), 215.5), (X(24.3), 208.9), (X(25.4), 208.9)]
        O = O if s > 0 else O[::-1]; b.top(O, 13.05, 'tnroof')
        if not far:
            for i in range(len(O)):                                                        # inner side of the parapet
                p, q = O[i], O[(i + 1) % len(O)]
                if abs(p[0] + 424.35) < .1 and abs(q[0] + 424.35) < .1: continue
                W = b.wall(q, p); W.face(0, W.L, 13.05, T, -.25, 'tnmcr'); b.quad([W.p(0, T, 0), W.p(W.L, T, 0), W.p(W.L, T, -.25), W.p(0, T, -.25)], (0, 1, 0), 'tnmw')
            b.box(X(17.4), T - .3, 174.8, 2.6, 1.3, 1.5, 'tnmw'); b.box(X(17.4), T + .8, 174.8, 3.1, .3, 2.0, 'tnmw'); b.box(X(20.6), T - .3, 180.9, 1.6, 1.2, 1.6, 'tnmw'); b.box(X(20.6), T + .7, 180.9, 2.1, .3, 2.1, 'tnmw')
            units(b, [(X(12.6), 187.5, 5., 2.6, .4), (X(13.), 198.2, 4., 4., .5)], 13.05)
    # the court's end, its canopy, the higher middle of the south side
    w = b.side(-428.7, 199.6, -420.0, 203, 'n'); wall(w, 0, w.L); corn(w, 0, w.L); b.box(-424.3, 3.4, 197.6, 6.4, .5, 4., 'tnmw')
    Q = rect(-437.95, 200.6, -410.75, 216.9); b.top(Q, 14.25, 'tnroof'); C = rect(-429.2, 199.9, -417.6, 217.0); b.top(C, 15.65, 'tnroof')
    for w in b.walls(Q):
        n = w.n[1]
        if n > .5: w.face(0, w.L, -3.4, 14.65, 0, 'tnmcr'); w.box(0, w.L, 14.1, 14.65, 0, .35, 'tnmw', always=True)
        else: w.face(0, w.L, 13., 14.65, 0, 'tnmcr'); w.box(0, w.L, 14.4, 14.65, 0, .12, 'tnmw')
    for w in b.walls(C): w.face(0, w.L, 13. if w.n[1] < .5 else -3.4, 16.2, 0, 'tnmcr'); w.box(0, w.L, 15.75, 16.2, 0, .3, 'tnmw', always=True)
    if not far: b.parapet(Q, 14.25, .4, .25, 'tnmw'); b.parapet(C, 15.65, .55, .25, 'tnmw'); [b.box(x, y, 212.3, 1.6, 2., 1.8, 'tnmw') for x, y in ((-436.2, 14.25), (-411.2, 14.25), (-418.7, 15.65))]
# ================================================================ The small houses: roofs read from the lidar metre by metre, roof colours from the air photo; walls plain where nobody saw them
for _n, _c in dict(tnra=(.21, .20, .165), tnrb=(.36, .34, .30), tnrc=(.44, .44, .42), tnrd=(.16, .195, .19), tnre=(.175, .145, .125), tnrf=(.085, .10, .095), tnrg=(.34, .29, .20), tnrh=(.25, .26, .245)).items(): mat(_n, _c, .92, 'plaster', 2., course=.14, block=.33, joint=.012, js=.4, grime=.3, alt=tuple(v * .8 for v in _c), var=.3)
mat('tnlimeh', (.36, .40, .12), .88, 'plaster', 2.8, course=.16, block=99., joint=.012, js=.35, grime=.3); mat('tnhw', (.33, .32, .295), .9, 'plaster', 2.8, grime=.35); mat('tnhf', (.45, .445, .42), .8, 'none', 2., grime=.25); mat('tnhc', (.21, .095, .065), .9, 'brick', 2., course=.075, block=.22, joint=.012, js=-.6, grime=.3); mat('tnhg', (.27, .265, .25), .9, 'plaster', 2.8, grime=.4)
class Home:
    """One house in a group. gy: the group's ground, g: the house's own; heights of the parts are above g."""
    def __init__(s, b, gy, g, wall='tnhw', trim='tnhf', o=.35): s.b, s.gy, s.dy, s.w, s.t, s.o = b, gy, g - gy, wall, trim, o
    def base(s, x0, z0, x1, z1): return min(G(x, z) for x in (x0, x1) for z in (z0, z1)) - s.gy - .35
    def band(s, ring):
        """The board along the eaves and a soffit behind it. ring: (x, y, z), clockwise from above as rect gives it."""
        b = s.b
        if b.lod: return
        cx, cz = sum(p[0] for p in ring) / len(ring), sum(p[2] for p in ring) / len(ring)
        for (a, y, c), (d, v, e) in zip(ring, ring[1:] + ring[:1]):
            n = (c - e, 0, d - a); l = math.hypot(n[0], n[2]) or 1
            if n[0] * ((a + d) / 2 - cx) + n[2] * ((c + e) / 2 - cz) < 0: n = (-n[0], 0, -n[2])
            n = (n[0] / l, 0, n[2] / l); b.quad([(a, y - .2, c), (d, v - .2, e), (d, v, e), (a, y, c)], n, s.t); k = s.o + .02
            b.quad([(a, y - .2, c), (d, v - .2, e), (d - n[0] * k, v - .2, e - n[2] * k), (a - n[0] * k, y - .2, c - n[2] * k)], (0, -1, 0), s.t, ao=.6)
    def box(s, x0, z0, x1, z1, top, mat=None, o=None):
        o = s.o if o is None else o; y0 = s.base(x0, z0, x1, z1); R = rect(x0 + o, z0 + o, x1 - o, z1 - o)
        for w in s.b.walls(R): w.face(0, w.L, y0, s.dy + top, 0, mat or s.w)
        return R
    def slab(s, q, m):
        c = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); l = np.linalg.norm(c)
        if l < 1e-6: c = np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[0])); l = np.linalg.norm(c)
        c = c / l * (1 if c[1] > 0 else -1); u = np.subtract(q[1], q[0]); u = u / np.linalg.norm(u); v = np.cross(c, u); s.b.quad(q, tuple(c), m, None, [(float(np.dot(np.subtract(p, q[0]), u)), abs(float(np.dot(np.subtract(p, q[0]), v)))) for p in q])
    def H(s, x0, z0, x1, z1, e, t, run, m, wall=None):
        d = s.dy; r = min(run, (x1 - x0) / 2, (z1 - z0) / 2); s.box(x0, z0, x1, z1, e - .1, wall); A = [(x0, e + d, z0), (x1, e + d, z0), (x1, e + d, z1), (x0, e + d, z1)]; B = [(x0 + r, t + d, z0 + r), (x1 - r, t + d, z0 + r), (x1 - r, t + d, z1 - r), (x0 + r, t + d, z1 - r)]
        for i in range(4):
            j = (i + 1) % 4
            if math.dist(B[i], B[j]) < .02: v = np.cross(np.subtract(A[j], A[i]), np.subtract(B[i], A[i])); v = v / np.linalg.norm(v) * (1 if v[1] > 0 else -1); s.b.tri([A[i], A[j], B[i]], tuple(v), m)
            else: s.slab([A[i], A[j], B[j], B[i]], m)
        if x1 - x0 - 2 * r > .05 and z1 - z0 - 2 * r > .05: s.b.top([(p[0], p[2]) for p in B], t + d, m)
        s.band(A)
    def G(s, x0, z0, x1, z1, ax, e0, e1, t, c, m, wall=None, gable=None):
        """A gable roof: ridge at c along ax, eaves e0 (north or west) and e1."""
        d, o, b = s.dy, s.o, s.b; P = (lambda u, v, y: (u, y + d, v)) if ax == 'x' else (lambda u, v, y: (v, y + d, u)); a0, a1, b0, b1 = (x0, x1, z0, z1) if ax == 'x' else (z0, z1, x0, x1)
        s.box(x0, z0, x1, z1, min(e0, e1) - .05, wall); k0, k1 = (t - e0) / (c - b0), (t - e1) / (b1 - c); lo = min(e0, e1) - .05
        for y, b_, q in ((e0, b0, -1), (e1, b1, 1)):
            s.slab([P(a0, b_, y), P(a1, b_, y), P(a1, c, t), P(a0, c, t)], m)
            if y - .05 > lo + .3: w = b.side(*((a0 + o, b_ - o * q - 1, a1 - o, b_ - o * q) if q > 0 else (a0 + o, b_ + o, a1 - o, b_ + o + 1)), 's' if q > 0 else 'n') if ax == 'x' else b.side(*((b_ - o - 1, a0 + o, b_ - o, a1 - o) if q > 0 else (b_ + o, a0 + o, b_ + o + 1, a1 - o)), 'e' if q > 0 else 'w'); w.face(0, w.L, lo + d, y - .05 + d, 0, wall or s.w)
            if not b.lod:
                N = (0, 0, q) if ax == 'x' else (q, 0, 0); b.quad([P(a0, b_, y - .2), P(a1, b_, y - .2), P(a1, b_, y), P(a0, b_, y)], N, s.t); j = b_ - q * (o + .02); b.quad([P(a0, b_, y - .2), P(a1, b_, y - .2), P(a1, j, y - .2), P(a0, j, y - .2)], (0, -1, 0), s.t, ao=.6)
                for a, e in ((a0, -1), (a1, 1)):
                    N = (e, 0, 0) if ax == 'x' else (0, 0, e); b.quad([P(a, b_, y - .2), P(a, c, t - .2), P(a, c, t + .02), P(a, b_, y + .02)], N, s.t); j = a - e * (o + .02); b.quad([P(a, b_, y - .2), P(a, c, t - .2), P(j, c, t - .2), P(j, b_, y - .2)], (0, -1, 0), s.t, ao=.6)
        for a, e in ((a0 + o, -1), (a1 - o, 1)):
            N = (e, 0, 0) if ax == 'x' else (0, 0, e); f0, f1 = b0 + o, b1 - o; R = [P(a, f0, lo), P(a, f1, lo), P(a, f1, e1 + k1 * o - .05), P(a, c, t - .05), P(a, f0, e0 + k0 * o - .05)]; b.fan(R, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], N, gable or wall or s.w, None, [((p[2] if ax == 'x' else p[0]) - (b0 if abs(b0) > 450 else 0), p[1]) for p in R])
    def S(s, x0, z0, x1, z1, ax, ya, yb, m, wall=None, open_=False):
        d = s.dy; y = (lambda x, z: ya if x == x0 else yb) if ax == 'x' else (lambda x, z: ya if z == z0 else yb); A = [(x, y(x, z) + d, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; s.slab(A, m); s.band(A); o = s.o; y0 = s.base(x0, z0, x1, z1)
        if open_: s.posts(x0, z0, x1, z1, min(ya, yb), open_); return
        R = rect(x0 + o, z0 + o, x1 - o, z1 - o); f = lambda x, z: ya + (yb - ya) * ((x - x0) / (x1 - x0) if ax == 'x' else (z - z0) / (z1 - z0)) - .06 + d
        for w in s.b.walls(R): p, q = w.p(0, 0), w.p(w.L, 0); w.quad([(0, y0, 0), (w.L, y0, 0), (w.L, f(q[0], q[2]), 0), (0, f(p[0], p[2]), 0)], w.N(), wall or s.w)
    def F(s, x0, z0, x1, z1, y, m='tnroof', p=.0, wall=None):
        d = s.dy; R = rect(x0, z0, x1, z1); y0 = s.base(x0, z0, x1, z1)
        for w in s.b.walls(R): w.face(0, w.L, y0, d + y + p, 0, wall or s.w); w.box(0, w.L, d + y + p - .22, d + y + p + .02, 0, .06, s.t)
        s.b.top(R, d + y, m)
        if p and not s.b.lod: s.b.parapet(R, d + y, p, .22, s.t)
    def posts(s, x0, z0, x1, z1, y, sides):
        """An open porch: posts at the free corners, a floor."""
        d = s.dy; b = s.b; y0 = s.base(x0, z0, x1, z1); b.extrude(rect(x0 + .3, z0 + .3, x1 - .3, z1 - .3), y0, d + .45, s.w, 'tnslab')
        if b.lod: return
        n = {'n': ((x0, z0), (x1, z0)), 's': ((x0, z1), (x1, z1)), 'w': ((x0, z0), (x0, z1)), 'e': ((x1, z0), (x1, z1))}
        for side in sides:
            (a, c), (e, f) = n[side]; k = max(1, round(math.hypot(e - a, f - c) / 3.2)); mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
            for i in range(k + 1): x, z = a + (e - a) * i / k, c + (f - c) * i / k; b.box(x + (.5 if x < mx - .1 else -.5 if x > mx + .1 else 0), d + .45, z + (.5 if z < mz - .1 else -.5 if z > mz + .1 else 0), .16, y - .2 - .45, .16, s.t)
    def C(s, x, z, y, w=.8, m='tnhc', y0=2.5):
        if not s.b.lod: s.b.box(x, s.dy + y0, z, w, y - y0, w, m); s.b.box(x, s.dy + y - .02, z, w + .14, .12, w + .14, 'tnslab')
def homes_580(b):
    gy = 1316.6; h = Home(b, gy, 1316.96, 'tnlimeh', 'tnhf'); h.H(-360.4, 170.9, -351.6, 177.9, 2.7, 4.25, 3., 'tnrh')     # the lime green cottage behind its timber fence (iUR8 2704-2706)
    h = Home(b, gy, 1316.84); h.H(-364.3, 179.6, -353., 189., 6.4, 9., 4.4, 'tnrd'); h.S(-364.3, 187.6, -353., 194.8, 'z', 7.0, 5.6, 'tnrh'); h.S(-364.3, 176.9, -355., 180., 'z', 2.9, 3.6, 'tnrh'); h.F(-368.6, 180., -364.2, 194.6, 3.8, 'tnrd'); h.F(-368.6, 194.6, -359.6, 209.4, 2.65, 'tnra')
    h = Home(b, gy, 1316.15); h.F(-394.6, 175.2, -385.9, 201.8, 3.72, 'tnroof', .1)
    h = Home(b, gy, 1316.51); h.H(-361.2, 212.3, -352.2, 220.9, 6.6, 8.75, 3., 'tnra'); h.F(-367.9, 212.9, -361.1, 218.3, 6.0, 'tnre'); h.F(-366.9, 218.3, -360.2, 222.4, 6.15); h.S(-369.6, 212.9, -367.8, 219.2, 'x', 3.4, 3.9, 'tnre')
def homes_602(b):
    gy = 1318.8; h = Home(b, gy, 1318.18, 'tnhw', 'tnhf', .5); h.H(-307.9, 178.8, -296., 197.4, 7.35, 10.75, 5.4, 'tnra'); h.H(-304.4, 179.9, -299.6, 185., 9.0, 9.75, 1.6, 'tnra'); h.S(-307.8, 176.8, -296.2, 179.2, 'z', 4.2, 4.7, 'tnra', open_='n'); h.C(-296.7, 190.7, 11.1); h.C(-306.7, 182.4, 10.7)
    h = Home(b, gy, 1318.76); h.G(-287.8, 178.1, -277.4, 188.2, 'x', 3.3, 4.0, 6.85, 184.4, 'tnrb'); h.G(-287.7, 187., -283.2, 192.3, 'z', 3.7, 3.7, 4.5, -285.5, 'tnrb'); h.S(-283.3, 187.9, -277.6, 190.8, 'z', 4.0, 2.6, 'tnrb')
    h = Home(b, gy, 1318.64); h.G(-287.3, 199.6, -280., 208.1, 'x', 2.8, 2.6, 5.0, 204.7, 'tnrb'); h.G(-280.1, 199.6, -275.4, 208.1, 'x', 2.8, 2.8, 4.2, 204.7, 'tnrb'); h.S(-281.4, 187.5, -276.4, 199.8, 'x', 2.95, 2.2, 'tnrb')
    h = Home(b, gy, 1319.15); h.H(-273.4, 178.1, -262.7, 196.5, 3.1, 6.5, 4.2, 'tnrc'); h.C(-264.2, 182., 6.6, .7)
    h = Home(b, gy, 1319.5, 'tnhw', 'tnhf', .5); h.H(-260.2, 180., -248.2, 195.2, 7.1, 10.1, 4.4, 'tnre'); h.G(-260.2, 184., -248.2, 191., 'x', 7.3, 7.3, 9.45, 187.5, 'tnre'); h.H(-258.4, 178.7, -254.2, 184., 7.0, 8.7, 2., 'tnre'); h.F(-259.9, 195., -248.4, 200.6, 6.75, 'tnroof'); h.S(-254.3, 177.7, -248.3, 180.3, 'z', 3.9, 4.6, 'tnre', open_='n'); h.C(-259.2, 182.8, 9.8)
    h = Home(b, gy, 1319.5); h.F(-256., 201.9, -250.2, 216.2, 3.35, 'tnrf')
    h = Home(b, gy, 1317.5); h.F(-305., 207.9, -289.8, 218.2, 4.75, 'tnroof', .1)
    h = Home(b, gy, 1319.); h.S(-267.2, 224., -260.8, 256., 'x', 2.55, 2.85, 'tnrc')
def homes_630(b):
    gy = 1320.3; h = Home(b, gy, 1319.92, o=.45); h.H(-246.6, 179.5, -235., 192.5, 6.2, 9.1, 4.3, 'tnrg'); h.H(-243.2, 177.6, -235.2, 187., 5.7, 8.05, 3.7, 'tnrg'); h.S(-245.6, 177.8, -243., 180.2, 'z', 2.5, 2.9, 'tnrg', open_='n'); h.S(-245.6, 192.1, -238.1, 194.9, 'z', 3.5, 3.2, 'tnrc'); h.C(-244.8, 188.3, 9.1); h.C(-237.8, 184.4, 8.5)
    h = Home(b, gy, 1320.45, o=.45); h.H(-233.4, 179.2, -222.2, 194.6, 6.0, 8.8, 4.2, 'tnrh'); h.S(-232.2, 176.5, -223.3, 179.6, 'z', 3.7, 4.6, 'tnrh', open_='n'); h.S(-232., 194.2, -225.6, 196.6, 'z', 5.4, 3.6, 'tnrh'); h.C(-231.4, 188.5, 9.1); h.C(-224.1, 184.7, 8.9)
    h = Home(b, gy, 1320.6, o=.45); h.H(-220.2, 179.4, -209.2, 190.4, 6.3, 9.3, 4.2, 'tnrd'); h.H(-217.2, 177.9, -209.3, 186., 6.2, 8.35, 3.6, 'tnrd'); h.S(-219.8, 177.8, -217., 180., 'z', 3.5, 4.0, 'tnrd', open_='n'); h.H(-220.2, 189., -209.5, 195.6, 2.4, 5.2, 4.4, 'tnrd'); h.C(-219., 187.4, 8.)
    h = Home(b, gy, 1320.8); h.G(-205.5, 180.2, -194.2, 187.4, 'x', 3.6, 3.2, 5.35, 183.7, 'tnrd'); h.G(-200.8, 181.6, -194., 190.6, 'z', 3.4, 3.4, 5.3, -197.3, 'tnrd'); h.S(-205.5, 187., -194.4, 192.4, 'z', 3.3, 2.5, 'tnrd')
    h = Home(b, gy, 1320.55); h.H(-206.2, 199.5, -193., 216.6, 2.9, 5.85, 5.7, 'tnrh')                                    # 315 and 317 South Vincent Court, a double house
    h = Home(b, gy, 1320.2); h.G(-222.5, 206.4, -211., 218.9, 'z', 2.5, 2.6, 4.15, -216.8, 'tnrh'); h.S(-221., 218.6, -210.8, 222.9, 'z', 2.95, 2.7, 'tnrc')
    h = Home(b, gy, 1320.); h.S(-247.6, 214., -240., 223.6, 'x', 4.35, 4.15, 'tnrc'); h.F(-240., 210., -235.8, 223.6, 3.5, 'tnrb'); h.F(-235.2, 212.8, -226.8, 221., 3.6, 'tnrf'); h.F(-234.9, 226.2, -227.4, 235., 2.5, 'tnrb')
def shops_323(b):
    gy = 1317.4; h = Home(b, gy, 1317.6); h.F(-304., 223.3, -284.6, 239., 5.3, 'tnroof', .1); h.F(-306., 233., -304., 236.2, 5.3, 'tnroof', .1); h.F(-284.6, 224.4, -281.4, 236.8, 4.4, 'tnroof', .1)
    if not b.lod: units(b, [(x, 230.9, 1.7, 1.7, 1.2) for x in (-298.2, -292.6, -287.2)], 5.5)
    h = Home(b, gy, 1317.2); h.S(-304.6, 242.6, -292.3, 257.2, 'x', 8.0, 7.35, 'tnroof'); h.F(-292.4, 244.8, -289.8, 254., 7.2, 'tnroof'); h.F(-306.3, 245.2, -304.6, 254.4, 3.9, 'tnroof'); h.F(-289.9, 242.6, -287., 247., 3.4, 'tnroof')
    if not b.lod: units(b, [(-300.4, 249., 1.2, 5., .5), (-297.5, 248., 1., 1.6, 1.)], 7.6)

# ================================================================ East end of 300 South, Linden Avenue: lidar roofs, plain walls
def homes_710(b):
    gy = 1325.3; h = Home(b, gy, 1324.6); h.H(-43.6, 177.9, -35.6, 191.9, 2.5, 4.55, 3.1, 'tnrg')
    h = Home(b, gy, 1324.7); h.F(-44.4, 198.3, -34.9, 204.9, 4.85, 'tnrb')
    h = Home(b, gy, 1324.9, o=.45); h.H(-31.2, 181.2, -20.3, 192.8, 6.0, 9.15, 3.4, 'tnrc'); h.C(-22.4, 185.6, 9.7); h.S(-19.4, 176.9, -8.9, 203.6, 'z', 8.65, 7.35, 'tnrc')
    h = Home(b, gy, 1325.3, o=.45); h.H(-9.1, 181.4, 4.1, 193.4, 6.3, 10.35, 3.7, 'tnrc'); h.S(-7.2, 193., 3.6, 198.9, 'z', 4.9, 3.75, 'tnrc'); h.S(-5.6, 179.8, -.6, 181.8, 'z', 2.7, 3.2, 'tnrc', open_='n')
    h = Home(b, gy, 1325.6, o=.45); h.H(6.6, 182.6, 16.1, 194.4, 6.1, 10., 3.9, 'tnra'); h.G(6.9, 193., 16., 198.6, 'z', 5.3, 5.3, 7.3, 12., 'tnra'); h.S(7.8, 198.3, 12.9, 201.2, 'z', 4.8, 3.6, 'tnra'); h.S(10.3, 180.2, 16., 182.9, 'z', 2.6, 3.4, 'tnra', open_='n')
    h = Home(b, gy, 1326.4, o=.45); h.G(35.9, 179.6, 46.5, 192.8, 'x', 6.6, 6.5, 10.85, 186.1, 'tnra'); h.H(39.8, 178.2, 46.5, 184., 6.4, 8.8, 2.8, 'tnra'); h.S(36.2, 177.5, 40., 180., 'z', 3.4, 4.1, 'tnra', open_='n'); h.S(37.3, 192.4, 43.2, 196.1, 'z', 4.6, 3.5, 'tnra'); h.F(46.4, 181., 49.2, 191.2, 2.9, 'tnrc')
def flats_740(b):
    far = b.lod; x0, x1, z0, z1 = 18.7, 33.4, 174.4, 211.7; ya, yb = 12.55, 11.0; f = lambda z: ya + (yb - ya) * (z - z0) / (z1 - z0); R = rect(x0, z0, x1, z1)
    for w in b.walls(R): p, q = w.p(0, 0), w.p(w.L, 0); w.quad([(0, -2., 0), (w.L, -2., 0), (w.L, f(q[2]) + .4, 0), (0, f(p[2]) + .4, 0)], w.N(), 'tnhg'); (b.quad([w.p(0, f(p[2]) + .4, 0), w.p(w.L, f(q[2]) + .4, 0), w.p(w.L, f(q[2]) + .4, -.3), w.p(0, f(p[2]) + .4, -.3)], (0, 1, 0), 'tnhf'), b.quad([w.p(0, f(p[2]) - .1, -.3), w.p(w.L, f(q[2]) - .1, -.3), w.p(w.L, f(q[2]) + .4, -.3), w.p(0, f(p[2]) + .4, -.3)], (-w.n[0], 0, -w.n[1]), 'tnhg')) if not far else None
    b.quad([(x0, f(z0), z0), (x1, f(z0), z0), (x1, f(z1), z1), (x0, f(z1), z1)], (0, 1, 0), 'tnroof'); b.box(26.4, 12., 181.6, 3.2, 1.55, 2.2, 'tnunit')
def homes_linden(b):
    gy = 1324.3; h = Home(b, gy, 1323.6); h.H(-29.8, 254.5, -18.7, 267., 3.75, 6.25, 3.5, 'tnrc'); h.S(-28.8, 248.2, -18.1, 255.2, 'z', 2.3, 3.8, 'tnra')
    h = Home(b, gy, 1324.); h.G(-14.1, 251.3, -4.2, 263.6, 'z', 2.9, 3.1, 5.85, -8.9, 'tnrf'); h.S(-13., 263.2, -4.4, 265.6, 'z', 2.9, 2.3, 'tnrf'); h.F(-18.9, 247.9, -11.1, 251.4, 2.95, 'tnrh'); h.C(-12., 262.2, 5.6, .7)
    h = Home(b, gy, 1324.2); h.G(-2.9, 247.2, 7.4, 259.6, 'z', 3.85, 3.7, 6.9, 2.4, 'tnrc'); h.G(-2.9, 258.8, 3.8, 263.8, 'z', 3.8, 4.1, 5.6, .7, 'tnrc'); h.S(3.4, 259.2, 7.4, 263.3, 'z', 3.9, 2.8, 'tnrc'); h.G(3., 251.2, 7.3, 256., 'x', 4.1, 4.1, 6.2, 253.6, 'tnrc'); h.S(-3.1, 244.7, 7.2, 247.5, 'z', 2.8, 3.4, 'tnrc', open_='n')
    h = Home(b, gy, 1324.4); h.G(9.6, 247.1, 20.1, 265.7, 'z', 6.55, 6.5, 8.15, 14.8, 'tnrb')
    h = Home(b, gy, 1324.7); h.G(21.4, 248.6, 31.7, 265.4, 'z', 3.9, 3.9, 6.75, 26.55, 'tnra'); h.S(22., 238., 31.3, 248.9, 'z', 3.2, 4.0, 'tnrc')
    h = Home(b, gy, 1325.); h.G(36.4, 248., 47.6, 266.2, 'z', 3.9, 3.9, 8.0, 42., 'tnrf'); h.S(37., 245.6, 47., 248.3, 'z', 3.2, 3.9, 'tnrf', open_='n')
    h = Home(b, gy, 1325.4); h.S(48.4, 246., 57.7, 262.6, 'z', 3.75, 4.5, 'tnrc')
    h = Home(b, gy, 1323.4); h.S(-36.6, 249., -30.8, 255.6, 'x', 3.9, 2.8, 'tnra')
    h = Home(b, gy, 1322.8); h.F(-48.8, 252.2, -42.4, 261., 4.6, 'tnra')
    h = Home(b, gy, 1324.3); h.F(-43.6, 216.6, 15.9, 222.4, 3.2, 'tnrc'); h = Home(b, gy, 1325.4); h.F(17.4, 217.4, 35.6, 229.6, 3.35, 'tnrc'); h.F(11.4, 223.2, 17.4, 231.6, 3.1, 'tnrh')

# ================================================================ 700 East, west side: 302, 314, 320 and 328 South (spAurbhXXg8 37.2-37.8)
mat('tnbkp', (.145, .094, .079), .9, 'brick', 2., course=.075, block=.22, joint=.012, js=-.5, grime=.3); mat('tnbkd', (.055, .038, .033), .7, 'metal', 2.); mat('tnwbr', (.50, .51, .51), .85, 'brick', 2., course=.075, block=.22, joint=.012, js=.25, grime=.25); mat('tnmred', (.165, .050, .040), .6, 'metal', 2.); mat('tnsgr', (.255, .24, .21), .9, 'plaster', 2.8, grime=.45); mat('tnstuc', (.34, .32, .285), .9, 'plaster', 2.8, grime=.3)
WO = dict(frame=(.10, .09, .08), glass=(.20, .24, .26), mirror=.2, lit=.4, cool=.1, blinds=.6)
def brown320(b):
    far = b.lod; x0, x1, z0, z1 = -145.7, -116., 214.6, 228.2; T = 9.2; c = 1.25; L = x1 - x0; R0, R1 = 12.9, 17.4
    b.top(rect(x0 + c, z0, x1 - c, z1 - .3), 8.7, 'tnroof')
    s = b.side(x0, z0, x1, z1, 's'); u = lambda e: L - e                                       # e: metres from the east corner, as the film shows them
    for a, d, l, r in ((0, u(R1), c, .9), (u(R0), L, .9, c)):                                # the two brick fronts with their corners cut off
        s.poly([(a, -1.5), (d, -1.5), (d, T - 1.15), (d - r, T), (a + l, T), (a, T - 1.15)], 0, 'tnbkp'); s.quad([(a, T - 1.15, 0), (a + l, T, 0), (a + l, T, -.5), (a, T - 1.15, -.5)], (-.7, .7, 0), 'tnbkd'); s.quad([(d, T - 1.15, 0), (d - r, T, 0), (d - r, T, -.5), (d, T - 1.15, -.5)], (.7, .7, 0), 'tnbkd')
    s.face(u(R1), u(R0), -1.5, 8.05, -1.6, 'tnbkd'); s.box(u(R1), u(R0), 7.8, 8.1, -1.6, -.1, 'tnbkd', always=True)
    for k in (u(R1), u(R0)): s.quad([(k, -1.5, -1.6), (k, -1.5, 0), (k, 8.05, 0), (k, 8.05, -1.6)], (1 if k == u(R1) else -1, 0, 0), 'tnbkp')
    if not far:
        for y in (2.35, 5.25): s.box(u(R1), u(R0), y - .2, y, -1.6, -.15, 'tnbkd', 'tnslab'); bars(s, [(u(R1) + .05, -.2), (u(R0) - .05, -.2)], y, 1.05, 'tnbar', .16)
        for e in (14.4, 15.9): s.box(u(e) - .06, u(e) + .06, -1., 7.8, -.32, -.2, 'tnbkd')
        for y in (2.4, 5.3): s.box(u(16.6) - .48, u(16.6) + .48, y, y + 2.1, -1.6, -1.54, 'tnjdark')
        for e in (6.7, 23.6): s.box(u(e) - .16, u(e) + .16, -1., T - .05, 0, .12, 'tnbkd')
        for e in (3.4, 26.8, 12.2, 18.1): s.box(u(e) - .1, u(e) + .1, 4.9, 5.1, 0, .2, 'tnjpale')
    for e in (10.4, 19.9):
        s.face(u(e) - .68, u(e) + .68, 2.0, 8.0, .02, 'tnbkd')
        for y in (2.95, 5.85): wn(s, u(e), y, 1.2, 1.75, 2, 1, .04, 'tnframe', **WO)
    for d in 'enw':                                                                          # north, west and the street end: nobody saw them, the film shows no window beside the corner
        w = b.side(x0, z0, x1, z1, d); k = (c if d != 'n' else 0); w.poly([(0, -1.5), (w.L, -1.5), (w.L, T - (1.15 if k else 0)), (w.L - k, T), (k, T), (0, T - (1.15 if k else 0))], 0, 'tnbkp')
    if not far:
        b.box(-131.1, 8.7, 221.6, 7.4, 1.5, 5.8, 'tnunit', 'tnroof'); b.box(-131.2, 10.2, 218.9, 3.8, .9, 1.4, 'tnunit'); w = b.side(x0, z0, x1, z1, 'n'); b.box((x0 + x1) / 2, 8.7, z0 + .15, L, .5, .3, 'tnbkd')
    else: b.box(-131.1, 8.7, 221.6, 7.4, 1.5, 5.8, 'tnunit', 'tnroof')
def arch(w, u, v, r=.48):
    for q, o, m in ((r, .03, 'tnframe'), (r - .07, .04, 'tnjdark')): w.poly([(u + q * math.cos(math.pi * i / 8), v + q * math.sin(math.pi * i / 8)) for i in range(9)], o, m)
def white314(b):
    far = b.lod; x0, x1, z0, z1 = -123.6, -111.9, 198.5, 211.7; zm = 205.1; T = 11.35; F = (.85, 3.95, 7.05)
    b.extrude(rect(-126.3, z0 + .2, x0, z1 - .2), -1.5, 9.95, 'tnwbr', 'tnroof'); b.top(rect(x0, z0, x1, z1), 10.95, 'tnroof')
    for d in 'nesw':
        w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, -1.5, T, 0, 'tnwbr'); w.box(0, w.L, T - .12, T + .02, 0, .08, 'tnhf')
        if d in 'sn':                                                                       # small windows with arched heads, vents over them; the south side seen, the north side made like it
            k = (lambda u: u) if d == 'n' else (lambda u: w.L - u)
            for u in (4.3, 8.4):
                for y in F: wn(w, k(u), y + .9, .95, 1.45, 1, 2, .03, 'tnframe', **WO); arch(w, k(u), y + 2.33) if not far else None
                w.box(k(u) - .5, k(u) + .5, 10.35, 10.75, 0, .03, 'tnjdark')
            a, c = sorted((k(-.55), k(2.1))); w.box(a, c, 9.62, 9.92, 0, .55, 'tnhf', always=True); w.box(a, c, 9.35, 9.62, 0, .22, 'tnhf')
    if not far: b.parapet(rect(x0, z0, x1, z1), 10.95, .4, .25, 'tnwbr')
    e = b.side(x0, z0, x1, z1, 'e'); m = z1 - zm; e.box(-.55, e.L + .55, 9.62, 9.92, 0, .6, 'tnhf', always=True); e.box(-.2, e.L + .2, 9.3, 9.62, 0, .25, 'tnhf')
    for u in (1.65, e.L - 1.65):
        for y in F: wn(e, u, y + .75, 1.15, 1.8, 1, 2, .03, 'tnframe', **WO)
    # the portico: square pillars through three storeys, balconies between them, a flat gable on top
    D = 2.35; W = 3.0
    for u in (m - W + .3, m + W - .3): b.box(x1 + D - .35, -1.5, z1 - u, .62, 10.9, .62, 'tnwbr'); b.box(x1 + D - .35, 9.05, z1 - u, .8, .25, .8, 'tnhf') if not far else None
    e.box(m - W - .1, m + W + .1, 9.35, 9.75, 0, D + .1, 'tnhf', always=True); e.box(m - W - .45, m + W + .45, 9.75, 9.95, 0, D + .45, 'tnhf', always=True)
    y0, y1 = 9.95, 11.15; q = [(m - W - .45, y0), (m + W + .45, y0), (m, y1)]; e.poly(q, D + .2, 'tnwbr')
    for a, n in ((m - W - .45, (0, .95, .32)), (m + W + .45, (0, .95, -.32))): b.quad([e.p(a, y0, 0), e.p(a, y0, D + .5), e.p(m, y1 + .05, D + .5), e.p(m, y1 + .05, 0)], (n[0], n[1], n[2]), 'tnroof')
    if not far:
        for a in (m - W - .45, m + W + .45): b.quad([e.p(a, y0 - .02, D + .5), e.p(a, y0 + .22, D + .5), e.p(m, y1 + .12, D + .5), e.p(m, y1 - .12, D + .5)], (1, 0, 0), 'tnhf')
        for k, y in enumerate(F):
            e.box(m - W + .1, m + W - .1, y - .28, y, 0, D - .1, 'tnhf', 'tnslab')
            if k: bars(e, [(m - W + .3, .05), (m - W + .3, D - .4), (m + W - .3, D - .4), (m + W - .3, .05)], y, 1.0, 'tnbar', .14)
            e.box(m - .5, m + .5, y, y + 2.15, 0, .05, 'tnjdark'); wn(e, m - 1.75, y + .8, .95, 1.45, 1, 2, .03, 'tnframe', **WO); wn(e, m + 1.75, y + .8, .95, 1.45, 1, 2, .03, 'tnframe', **WO)
        e.box(m - 1.2, m + 1.2, .0, F[0], D - .1, D + .5, 'tnslab'); e.box(m - 1.2, m + 1.2, -.3, .4, D + .5, D + 1., 'tnslab')
def house328(b):
    h = Home(b, 1321.2, 1321.2, 'tnstuc', 'tnbkd', .4); far = b.lod
    h.H(-131.3, 247., -114.9, 257.9, 2.75, 5.45, 3.4, 'tnrf')
    for x0, x1, ax in ((-125.2, -119.3, 0), (-130.6, -126.6, 1)):                             # white dormers over the south side, the eastern one with a low gable
        w = b.side(x0, 249., x1, 257.2, 's'); L = w.L; w.face(0, L, 3., 5.1, 0, 'tnhf'); [b.side(x0, 252., x1, 257.2, d).face(0, 5.2, 3., 5.1, 0, 'tnhf') for d in 'we']
        if ax: h.S(x0 - .25, 252., x1 + .25, 257.5, 'z', 5.6, 5.1, 'tnrf', wall='tnhf'); wn(w, L / 2, 3.65, .9, 1.0, 1, 2, .03, 'tnframe', **WO)
        else:
            w.poly([(0, 5.1), (L, 5.1), (L / 2, 5.75)], 0, 'tnhf'); wn(w, L / 2 + .3, 3.75, 1.3, 1.15, 2, 1, .03, 'tnframe', **WO); c = (x0 + x1) / 2
            for a, q in ((x0 - .35, -1), (x1 + .35, 1)): h.slab([(a, 5.05, 247.6), (a, 5.05, 257.6), (c, 5.85, 257.6), (c, 5.85, 247.6)], 'tnrf')
            w.quad([(-.35, 4.9, .4), (L / 2, 5.7, .4), (L / 2, 5.88, .4), (-.35, 5.08, .4)], w.N(), 'tnbkd'); w.quad([(L + .35, 4.9, .4), (L / 2, 5.7, .4), (L / 2, 5.88, .4), (L + .35, 5.08, .4)], w.N(), 'tnbkd')
    w = b.side(-130.9, 247.4, -115.3, 257.5, 's')
    wn(w, 3.0, .95, 1.5, 1.1, 2, 1, .03, 'tnframe', **WO); wn(w, 7.0, .55, 1.9, 1.6, 2, 1, .03, 'tnframe', **WO)
    if not far:
        w.box(2.1, 3.9, .8, .92, 0, .08, 'tnhf'); w.box(9.4, 10.4, .1, 2.2, 0, .05, 'tnjdark'); wn(w, 12.4, 1., .8, 1., 1, 1, .03, 'tnframe', **WO); w.box(14.1, 14.9, .1, 2.15, 0, .05, 'tnjdark')
        for a, c in ((5.6, 11.6), (13.5, 15.9)): b.quad([w.p(a, 2.95, 0), w.p(c, 2.95, 0), w.p(c, 2.4, 1.2), w.p(a, 2.4, 1.2)], (0, .9, .4), 'tnrf'); b.quad([w.p(a, 2.4, 1.2), w.p(c, 2.4, 1.2), w.p(c, 2.25, 1.2), w.p(a, 2.25, 1.2)], (0, 0, 1), 'tnbkd'); w.box(a, c, 2.25, 2.3, 0, 1.2, 'tnbkd')
        b.box(-127.2, 4.5, 251.6, 1.6, 1.7, 1.4, 'tnsand')                                    # the big pale cooler box on the ridge
    h.F(-135.2, 247.4, -131.4, 251.8, 2.1, 'tnrh')
def shop302(b):
    far = b.lod; x0, x1, z0, z1 = -118.6, -109.9, 172.4, 188.9; o = .42; R = rect(x0, z0, x1, z1); b.top(R, 3.45, 'tnroof')
    for d in 'nesw':
        w = b.side(x0, z0, x1, z1, d); L = w.L; w.face(0, L, -1.5, 2.45, 0, 'tnsgr'); w.quad([(-o, 2.4, o), (L + o, 2.4, o), (L, 3.8, 0), (0, 3.8, 0)], (w.n[0] * .95, .3, w.n[1] * .95), 'tnmred'); b.quad([w.p(-o, 2.4, o), w.p(L + o, 2.4, o), w.p(L, 2.4, 0), w.p(0, 2.4, 0)], (0, -1, 0), 'tnsgr', ao=.6)
        if far: continue
        w.quad([(0, 3.8, 0), (L, 3.8, 0), (L, 3.8, -.15), (0, 3.8, -.15)], (0, 1, 0), 'tnmred'); w.quad([(0, 3.4, -.15), (L, 3.4, -.15), (L, 3.8, -.15), (0, 3.8, -.15)], (-w.n[0], 0, -w.n[1]), 'tnmred')
        n = round((L + 2 * o) / .42)
        for i in range(n + 1): t = -o + (L + 2 * o) * i / n; s = min(max(t, 0), L); b.quad([w.p(t - .02, 2.42, o + .035), w.p(t + .02, 2.42, o + .035), w.p(s + .02, 3.8, .035), w.p(s - .02, 3.8, .035)], (w.n[0], .3, w.n[1]), 'tnmred')
    e = b.side(x0, z0, x1, z1, 'e'); s = b.side(x0, z0, x1, z1, 's')                          # the street side: a patch of brick, a timber rail, one window by the 300 South corner
    if not far:
        e.face(1.0, 4.6, -1.5, 2.4, .01, 'tnbkbr'); [e.box(a, c, .55, .67, 0, .05, 'tnwood') for a, c in ((4.8, 8.6), (8.8, 14.))]; e.box(e.L - 1.1, e.L, -.5, 2.4, 0, .02, 'tnbkbr')
        [s.box(a, c, .75, .87, 0, .05, 'tnwood') for a, c in ((.5, 7.9),)]
    wn(e, e.L - 2.1, .75, 1.45, 1.55, 1, 1, .03, 'tnframe', **WO)
# ================================================================ 700 East, east side: 315 and 335 South, 327 South, Council Crest (spAurbhXXg8 37.4-37.6)
mat('tnccb', (.068, .038, .033), .9, 'brick', 2., course=.075, block=.22, joint=.012, js=-.5, grime=.3); mat('tnbung', (.33, .315, .285), .9, 'plaster', 2.8, grime=.35); mat('tnccc', (.22, .25, .28), .6, 'metal', 2.)
def bungalow315(b):
    far = b.lod; h = Home(b, 1323.3, 1323.3, 'tnbung', 'tnhf', .35)
    h.G(-66.3, 208.6, -55.3, 214.2, 'x', 3.3, 3.5, 5.3, 211.4, 'tnre'); h.G(-63.7, 211.4, -55.9, 220.5, 'z', 3.75, 2.75, 5.35, -61.3, 'tnre')
    b.quad([(-66.2, 2.75, 213.4), (-63.4, 3.45, 213.4), (-63.4, 3.45, 219.4), (-66.2, 2.75, 219.4)], (-.24, .97, 0), 'tnre'); b.extrude(rect(-66., 213.6, -63.4, 219.2), -1., .35, 'tnslab', 'tnslab')
    if not far:                                                                              # the porch on the corner: turned white posts with brackets, a low rail
        b.quad([(-66.2, 2.72, 213.4), (-63.4, 3.42, 213.4), (-63.4, 3.42, 219.4), (-66.2, 2.72, 219.4)], (.24, -.97, 0), 'tnhf', ao=.7); w = b.side(-66.05, 213.6, -63.4, 219.2, 'w'); w.box(0, w.L, 2.5, 2.74, -.12, .05, 'tnframe'); s = b.side(-66.05, 213.6, -63.4, 219.25, 's'); s.poly([(0, 2.5), (s.L, 2.5), (s.L, 3.4), (0, 2.74)], 0, 'tnframe')
        for u in (.1, 1.95, 3.75, w.L - .1):
            w.box(u - .07, u + .07, .35, 2.5, -.14, 0, 'tnframe')
            for q in (-1, 1):
                if 0 < u + q * .5 < w.L: w.poly([(u, 2.0), (u + q * .5, 2.5), (u, 2.5)] if q > 0 else [(u, 2.0), (u, 2.5), (u + q * .5, 2.5)], -.05, 'tnframe')
        s.box(2.2, 2.34, .35, 2.7, -.14, 0, 'tnframe'); bars(w, [(2.0, -.08), (w.L - .1, -.08), (w.L - .1, -2.5)], .35, .85, 'tnframe', .16)
        f = b.side(-63.35, 211.8, -56.2, 220.15, 'w'); f.box(4.2, 5.15, .4, 2.5, 0, .05, 'tnldoor'); wn(f, 2.8, 1.0, 1., 1.4, 1, 2, .03, 'tnframe', **WO)
    s = b.side(-63.35, 211.8, -56.25, 220.15, 's')
    for u, W, H in ((2.55, .95, 1.35), (6.1, .85, 1.1)): s.box(u - W / 2 - .12, u + W / 2 + .12, 1.05, 1.05 + H + .24, 0, .04, 'tnframe'); wn(s, u, 1.17, W, H, 1, 2, .06, 'tnframe', **WO)
def crest(b):
    far = b.lod; x0, x1, z0, z1 = -63.2, -49.7, 175.1, 200.3; f = lambda z: 11.35 - .7 * (z - z0) / (z1 - z0); R = rect(x0, z0, x1, z1)
    b.quad([(x0, f(z0) - .15, z0), (x1, f(z0) - .15, z0), (x1, f(z1) - .15, z1), (x0, f(z1) - .15, z1)], (0, 1, 0), 'tnroof')
    for w in b.walls(R):
        p, q = w.p(0, 0), w.p(w.L, 0); a, c = f(p[2]) + .12, f(q[2]) + .12; w.quad([(0, -1.5, 0), (w.L, -1.5, 0), (w.L, c, 0), (0, a, 0)], w.N(), 'tnccb')
        for o, n in ((.14, w.N()), (-.2, tuple(-v for v in w.N()))): w.quad([(-.1, a - .3, o), (w.L + .1, c - .3, o), (w.L + .1, c + .04, o), (-.1, a + .04, o)], n, 'tnccc') if not (far and o < 0) else None
        w.quad([(-.1, a + .04, .14), (w.L + .1, c + .04, .14), (w.L + .1, c + .04, -.2), (-.1, a + .04, -.2)], (0, 1, 0), 'tnccc')
    s = b.side(x0, z0, x1, z1, 's')
    for k in range(3):                                                                       # the south side: a triple, a small one half a flight lower, a double pair, a single
        y = 8.4 - 2.8 * k; k3 = dict(WO, frame=(.60, .60, .58)); wn(s, 3.7, y, 2.3, 1.35, 3, 1, .03, 'tnframe', **k3); wn(s, 9.7, y, 2.5, 1.35, 4, 1, .03, 'tnframe', **k3); wn(s, 12.4, y, .8, 1.35, 1, 1, .03, 'tnframe', **k3)
        if y > 3: wn(s, 6.8, y - .75, .95, 1.2, 1, 1, .03, 'tnframe', **k3)
    if not far: s.box(s.L - .32, s.L - .2, .2, 10.4, 0, .12, 'tnframe'); units(b, [(-56.5, 182.4, 1.4, 1.2, .8)], 11.)
def terrace327(b):
    far = b.lod; P = [(-64.9, 230.3), (-57.4, 230.3), (-57.4, 229.2), (-33.2, 229.2), (-33.2, 230.2), (-25.7, 230.2), (-25.7, 243.8), (-64.9, 243.8)]; b.extrude(P, -1.5, 9.4, 'tnhg', None); b.top(P, 9.1, 'tnroof')
    if not far: b.parapet(P, 9.1, .3, .25, 'tnhf')
def house335(b): h = Home(b, 1322.7, 1322.7, o=.4); h.G(-63.6, 250.4, -51.4, 262.7, 'z', 4.2, 4.3, 8.05, -57.3, 'tnrf')
# ================================================================ West end of 300 South and 500 East: Yoshi's, Alta Moda, Maverik, Junior League, the walk-ups (iUR8QeqjAe0 2682-2698)
mat('tnyob', (.028, .029, .033), .8, 'plaster', 2., course=.17, block=99., joint=.012, js=-.6, grime=.2); mat('tnyom', (.060, .078, .088), .85, 'plaster', 2.4, grime=.2); mat('tnyoa', (.20, .24, .25), .85, 'none', 2.); mat('tnyor', (.50, .045, .025), .7, 'none', 2.); mat('tnyoo', (.62, .27, .05), .7, 'none', 2.); mat('tnyol', (.18, .33, .45), .7, 'none', 2.); mat('tnyow', (.55, .55, .52), .7, 'none', 2.); mat('tnalt', (.155, .225, .245), .85, 'plaster', 2.8, grime=.3); mat('tnalw', (.42, .435, .42), .85, 'plaster', 2.8, course=.19, block=99., joint=.012, js=.35, grime=.3); mat('tnorb', (.33, .175, .095), .9, 'brick', 2., course=.075, block=.22, joint=.012, js=-.4, grime=.3); mat('tnbrn', (.13, .066, .05), .9, 'brick', 2., course=.075, block=.22, joint=.012, js=-.5, grime=.3); mat('tnivo', (.52, .49, .38), .88, 'plaster', 2.8, grime=.3); mat('tnmrn', (.115, .030, .028), .7, 'none', 2., grime=.2); mat('tngrs', (.20, .29, .25), .9, 'plaster', 2., course=.14, block=.33, joint=.012, js=.4, grime=.3)
def yoshis(b):
    far = b.lod; x0, x1, z0, z1, xr = -516.7, -508.3, 173.6, 194.3, -513.; h = Home(b, 1313.2, 1313.2, 'tnyom', 'tnyob', .35); zp = 178.4; h.G(x0, zp, x1, z1, 'z', 3.35, 3.35, 4.9, xr, 'tnre', gable='tnyob')
    for x, q in ((x0, -1), (x1, 1)):                                                         # the roof runs on over an open terrace in front
        h.slab([(x, 3.35, z0), (x, 3.35, zp), (xr, 4.9, zp), (xr, 4.9, z0)], 'tnre'); n = (-q * .34, -.94, 0); b.quad([(x, 3.2, z0), (x, 3.2, zp), (xr, 4.75, zp), (xr, 4.75, z0)], n, 'tnyob', ao=.6); b.quad([(x, 3.12, z0), (x, 3.12, zp), (x, 3.36, zp), (x, 3.36, z0)], (q, 0, 0), 'tnyob')
    w = b.side(x0 + .35, z0 + .15, x1 - .35, z1, 'n'); L = w.L; k = x1 - .35 - xr; w.poly([(-.35, 3.3), (0, 2.75), (L, 2.75), (L + .35, 3.3), (k, 4.87)], 0, 'tnyob'); w.poly([(-.35, 3.3), (k, 4.87), (L + .35, 3.3), (L, 2.75), (0, 2.75)][::-1], -.12, 'tnyob') if False else None; b.quad([(x0 + .35, 2.75, z0 + .15), (x1 - .35, 2.75, z0 + .15), (x1 - .35, 2.75, z0 + .4), (x0 + .35, 2.75, z0 + .4)], (0, -1, 0), 'tnyob')
    s = b.side(x0 + .35, z0, x1 - .35, z0 + .4, 's'); s.poly([(0, 2.75), (L, 2.75), (L, 3.3), (L - k, 4.87) if False else (xr - x0 - .35, 4.8), (0, 3.3)], 0, 'tnyob')
    if not far:
        b.extrude(rect(x0 + .3, z0 + .1, x1 - .3, zp), -.8, .08, 'tnslab', 'tnslab')
        for x in (x0 + .5, xr, x1 - .5): b.box(x, .08, z0 + .3, .18, 2.7, .18, 'tnyob')
        for x in (x0 + .5, x1 - .5): b.box(x, .08, (z0 + zp) / 2, .18, 3.1, .18, 'tnyob')
        r = b.side(x0 + .4, z0 + .2, x1 - .4, zp, 'n'); bars(r, [(0, 0), (r.L, 0)], .08, 1., 'tnbar', .16); r = b.side(x0 + .4, z0 + .2, x1 - .4, zp, 'w'); bars(r, [(0, 0), (r.L, 0)], .08, 1., 'tnbar', .16)
        f = b.side(x0 + .35, zp + .35, x1 - .35, z1, 'n'); wn(f, 2.3, .3, 2.6, 2.1, 3, 1, .03, 'tnyob', **{**WO, 'frame': (.03, .03, .032)}); f.box(4.6, 5.6, .1, 2.25, 0, .04, 'tnyob')
    w = b.side(x0 + .35, zp + .35, x1, z1 - .35, 'w'); L = w.L; w.face(0, 1.3, -.2, 3.2, .015, 'tnsand')
    if far: w.face(6., 14., .4, 2.9, .02, 'tnyor'); return
    # the wall painting on the car-park side: rows of scales, flames in red, orange and pale blue, white blossoms (its middle hides behind a tree in the film); a black upright board with the name
    for j in range(7):
        for i in range(5): u = 1.75 + i * .82 + (.41 if j % 2 else 0); arcs(w, u, .35 + j * .4, .38, .38, 0, math.pi, .04, .02, 'tnyoa', 5)
    w.box(1.7, 2.2, .75, 2.75, 0, .06, 'tnyob'); [w.text(c, 1.95, 2.42 - i * .32, .24, .06, .07, 'tnyow', 'Arial', 'bold') for i, c in enumerate(('Y', 'O', 'S', 'H', 'I', 'S'))]
    def tongue(u, v, l, t, a, m, o):
        """One flame: a bent blade that ends in a point."""
        c, q = math.cos(a), math.sin(a); f = lambda x, y: (u + x * c - y * q, min(3.1, max(-.1, v + x * q + y * c))); A = [f(l * i / 6, .35 * l * math.sin(i / 6 * 2.4) + t * (1 - i / 6) ** .7) for i in range(7)]; B = [f(l * i / 6, .35 * l * math.sin(i / 6 * 2.4) - t * (1 - i / 6) ** .7) for i in range(6)]; w.poly(B + A[::-1], o, m)
    for i, (u, v, l, t, a, m) in enumerate(((9.2, 1.5, 3.3, .55, 2.85, 'tnyor'), (9.0, 2.2, 2.6, .4, 3.05, 'tnyor'), (9.3, .7, 2.6, .42, 2.95, 'tnyoo'), (9.6, 1.9, 2.0, .35, 2.4, 'tnyol'), (10.4, 1.2, 2.0, .4, 1.9, 'tnyoo'), (10.8, 1.5, 2.1, .45, 1.2, 'tnyor'), (11.4, 1.0, 2.4, .42, .5, 'tnyol'), (11.6, 1.6, 2.3, .4, .2, 'tnyor'), (11.0, .5, 2.8, .34, .05, 'tnyoo'))): tongue(u, v, l, t, a, m, .02 + i * .003)
    for u, v in ((8.6, .7), (10.2, 1.1), (12.2, .6)): [w.poly(ell(u + .24 * math.cos(t), v + .24 * math.sin(t), .18, .18, 8), .055, 'tnyow') for t in (.3, 1.56, 2.8, 4.1, 5.3)]; w.poly(ell(u, v, .1, .1, 6), .06, 'tnyob')
def altamoda(b):
    far = b.lod; h = Home(b, 1314.6, 1314.6, 'tnalw', 'tnyob', .3); h.G(-469.1, 174.6, -451.2, 195.1, 'z', 4.5, 4.45, 5.9, -460.3, 'tnrh', gable='tnalt')
    n = b.side(-468.8, 174.9, -451.5, 194.8, 'n'); n.face(0, n.L, -1., 4.42, .01, 'tnalt')
    if not far: [n.text(t, 9.0, y, .75, .02, .06, 'tnyob', 'Arial', 'normal') for t, y in (('alta', 2.75), ('moda', 1.85))]
    w = b.side(-468.8, 174.9, -451.5, 194.8, 'w')                                           # clerestory under the eaves, boards at the north end, plain pale wall behind
    w.face(4.2, w.L, -1., 3.05, .012, 'tnalw'); w.face(3.6, w.L - .5, 3.2, 4.1, .02, 'tnjdark', Pat(1.5, .9, .06, 1.44, .05, .85, .06, 0, 1, 1, **{**WK, **WO}))
    if not far: w.box(7.6, 9.4, .9, 1.9, 0, .06, 'tnyob'); w.box(3.4, w.L, 3.05, 3.2, 0, .1, 'tnhf')
    h.F(-461.5, 196.6, -451.5, 221.1, 4.25, 'tnroof'); h.F(-461.5, 196.6, -451.5, 202.5, 4.5, 'tnroof'); b.box(-455.2, 4.25, 208.6, 3.4, 1.1, 1.7, 'tnunit') if not far else None
def juniorleague(b): h = Home(b, 1313.8, 1313.8, o=.5); h.G(-501.8, 190.4, -487.9, 221.5, 'z', 6.05, 5.95, 7.35, -495.3, 'tnre'); b.box(-497.8, 6.4, 205.8, 1.6, 1., 1.2, 'tnunit') if not b.lod else None
def maverik(b):
    h = Home(b, 1312., 1312.); h.F(-542.4, 208.9, -520.9, 221.5, 3.95, 'tnroof', .3); h.F(-538.3, 208.2, -524.2, 209.6, 5.75, 'tnroof'); h.F(-545.2, 214., -542.2, 220.4, 2.6, 'tnroof')
    if not b.lod: units(b, [(-536., 214.6, 1.5, 1.6, 1.4), (-526.6, 215.2, 1.7, 1.6, 1.4), (-527., 217.6, 3., .9, .4)], 3.95)
    R = rect(-546.8, 182.6, -530.2, 190.2); b.extrude(R, 3.75, 4.65, 'tnhf', 'tnroof'); b.top(R, 3.75, 'tnhf', down=True)
    for x in (-542.6, -534.4): b.box(x, -1., 186.4, .45, 4.8, .45, 'tnhf')
def walkup460(b):
    """460 East: cream stucco, maroon trim, three open floors behind giant columns under a green hipped roof."""
    far = b.lod; x0, x1, z0, z1 = -641.4, -629.2, 173., 187.; F = (1.0, 3.95, 6.9); T = 11.2; xm = (x0 + x1) / 2; b.top(rect(x0, z0, x1, z1), 10.75, 'tnroof')
    for d in 'nesw':
        w = b.side(x0, z0, x1, z1, d); w.face(0, w.L, -1.5, T, 0, 'tnivo'); w.box(-.05, w.L + .05, T - .16, T + .04, 0, .1, 'tnmrn', always=d == 'n')
        if d in 'ew':
            k = (lambda z: z) if d == 'w' else (lambda z: w.L - z)
            for u in (3.0, 7.0, 11.0):
                if not far: w.box(k(u) - .55, k(u) + .55, 10.05, 10.5, 0, .04, 'tnmrn')
                for y in F: wn(w, k(u), y + .85, .95, 1.55, 1, 2, .03, 'tnmrn', **{**WO, 'frame': (.12, .04, .035)})
            a, c = sorted((k(-.8), k(1.7))); w.box(a, c, 9.35, 9.55, 0, .8, 'tnmrn', always=True)
    n = b.side(x0, z0, x1, z1, 'n'); n.box(-.8, n.L + .8, 9.35, 9.55, 0, .8, 'tnmrn', always=True)
    for u in (1.35, n.L - 1.35):
        for y in F: wn(n, u, y + .7, 1.0, 1.75, 1, 2, .03, 'tnmrn', **{**WO, 'frame': (.12, .04, .035)})
    b.quad([(x0 - .8, 9.55, z0 - .8), (x1 + .8, 9.55, z0 - .8), (x1, 10.0, z0), (x0, 10.0, z0)], (0, .85, -.5), 'tngrs')
    m, W, D = n.L / 2, 3.15, 2.2; a, c = m - W, m + W; R = [n.p(a - .5, 0, 0), n.p(c + .5, 0, 0), n.p(c + .5, 0, D + .5), n.p(a - .5, 0, D + .5)]; X = sorted(p[0] for p in R); Z = sorted(p[2] for p in R)
    n.box(a - .3, c + .3, 9.0, 9.4, 0, D + .2, 'tnivo', always=True); n.box(a - .5, c + .5, 9.4, 9.58, 0, D + .5, 'tnmrn', always=True); q = [(X[0], 9.58, Z[0]), (X[-1], 9.58, Z[0]), (X[-1], 9.58, Z[-1]), (X[0], 9.58, Z[-1])]; t = [(X[0] + 1.8, 10.5, Z[-1] - .6), (X[-1] - 1.8, 10.5, Z[-1] - .6)]
    b.quad([q[0], q[1], t[1], t[0]], (0, .9, -.42), 'tngrs'); b.quad([q[0], t[0], (t[0][0], 10.5, Z[-1]), q[3]], (-.45, .89, 0), 'tngrs'); b.quad([q[1], t[1], (t[1][0], 10.5, Z[-1]), q[2]], (.45, .89, 0), 'tngrs')
    for u in (a + .32, c - .32):
        x, _, z = n.p(u, 0, D - .32)
        if far: b.box(x, -1., z, .6, 10., .6, 'tnivo')
        else: b.box(x, -1., z, .85, 1.6, .85, 'tnivo'); b.lathe(x, z, [(.36, .6), (.40, .75), (.34, .9), (.29, 8.55)], 'tnivo', 12); b.box(x, 8.55, z, .85, .22, .6, 'tnivo'); b.box(x, 8.77, z, .72, .25, .72, 'tnivo')
    if not far:
        for k, y in enumerate(F):
            n.box(a, c, y - .3, y, 0, D - .55, 'tnmrn' if k else 'tnslab', 'tnslab'); n.box(m - .5, m + .5, y, y + 2.15, 0, .05, 'tnjdark'); [wn(n, m + q * 1.75, y + .75, .95, 1.6, 1, 2, .03, 'tnmrn', **{**WO, 'frame': (.12, .04, .035)}) for q in (-1, 1)]
            if k: bars(n, [(a + .1, .05), (a + .1, D - .6), (c - .1, D - .6), (c - .1, .05)], y, .95, 'tnjoint', .15)
        for e in (a - .15, c + .15): n.box(e - .25, e + .25, -1., 9., 0, .12, 'tnivo')
        n.box(m - 1.1, m + 1.1, -.8, .5, D - .5, D + .3, 'tnslab'); n.box(m - 1.1, m + 1.1, -.8, .15, D + .3, D + .9, 'tnslab')
def walkups(b):
    far = b.lod; gy = 1311.5
    def blk(P, y, d, wall, p=.35, cap='tnhf'):
        b.extrude(P, -1.8 + min(d, 0), y + d + p, wall, None); b.top(P, y + d, 'tnroof'); [w.box(0, w.L, y + d + p - .2, y + d + p + .03, 0, .1, cap) for w in b.walls(P)]
        if not far: b.parapet(P, y + d, p, .25, cap)
    blk([(-625.4, 171.4), (-612.9, 171.4), (-612.9, 186.6), (-625.4, 186.6)], 13.05, -.3, 'tnorb'); blk(rect(-620.4, 186.6, -616.7, 189.1), 11.75, -.3, 'tnorb', .1); [blk(rect(x, 186.6, x + 4.2, 190.9), 2.95, -.3, 'tnorb', .1) for x in (-625.2, -616.)]
    blk([(-612., 171.7), (-596.2, 171.7), (-596.2, 176.4), (-590.9, 176.4), (-590.9, 192.2), (-601.2, 192.2), (-601.2, 189.6), (-603.6, 189.6), (-603.6, 184.3), (-606.2, 184.3), (-606.2, 183.), (-609., 183.), (-609., 181.), (-612., 181.)], 13.8, 0, 'tnbrn')
    blk(rect(-607.9, 193.4, -594.9, 206.5), 12.6, -.3, 'tnhg', .2); blk(rect(-610.6, 199., -607.9, 202.2), 11.35, -.3, 'tnhg', .1); blk(rect(-612.4, 193.4, -607.9, 196.6), 3.0, -.3, 'tnhg', .1)
    h = Home(b, gy, 1310.9, 'tnhg'); h.S(-612.8, 208.9, -597.7, 221.4, 'x', 7.75, 8.7, 'tnroof'); h.S(-614.7, 209.2, -612.8, 213., 'x', 3.6, 4.6, 'tnroof'); h.S(-614.7, 216.2, -612.8, 221.2, 'x', 3.6, 4.6, 'tnroof'); h.S(-597.7, 210.2, -595.6, 218.3, 'x', 4.3, 3.6, 'tnroof')
def shop326(b):
    far = b.lod; h = Home(b, 1310.4, 1310.4); h.F(-625.4, 227.4, -597.1, 246.4, 4.9, 'tnroof'); h.F(-627.7, 241.9, -625.4, 246.4, 4.1, 'tnroof'); b.extrude(rect(-597.1, 227.4, -596., 238.6), 3.7, 4.15, 'tnhf', 'tnroof'); units(b, [(-619.2, 233.9, 3., 2.2, .8), (-609.4, 233.4, 3.4, 2.8, 1.2)], 4.9)
def house358(b): h = Home(b, 1309.4, 1309.4, o=.4); h.H(-617.6, 311.4, -601., 322.4, 5.6, 9.6, 5., 'tnrf')
import evidence
_O = {b['id']: b['p'] for b in evidence.osm()}
G = lambda x, z: round(float(evidence.ground(x, z)), 2)
def osm(*ids): return [[(round(x, 1), round(z, 1)) for x, z in (_O[i][:-1] if _O[i][0] == _O[i][-1] else _O[i])] for i in ids]
LANDMARKS = [
    dict(id='essex_apartments', name='The Essex', at=(-399., 268.), ground=1315.1, flood=(1., .93, .82), fn=lim(essex, 370), refs=[(-420., 311., 1314.47), (-380., 311., 1315.73), (-350., 270., 1315.73)], outline=osm(595951281, 461068444), skip=[595951281, 461068444, 1528889397, 1528889398, 1528889399, 1528889400, 1528889401, 1528889402, 1528889403, 1528889404, 1528889406, 1528889407, 1528889408]),
    dict(id='dewitt_apartments', name='The DeWitt', at=(-613., 278.), ground=1309.8, flood=(1., .93, .82), fn=lim(dewitt, 430), refs=[(-586., 300., G(-586., 300.)), (-586., 250., G(-586., 250.)), (-610., 312., G(-610., 312.))], outline=osm(595951305), skip=[595951305, 1528889394, 1528889395]),
    dict(id='elevate_on_5th', name='Elevate On 5th', at=(-505., 256.), ground=1312.9, flood=(1., .93, .82), fn=lim(elevate, 470), refs=[(-545., 290., G(-545., 290.)), (-500., 290., G(-500., 290.)), (-456., 288., G(-456., 288.)), (-455., 240., G(-455., 240.)), (-505., 225., G(-505., 225.)), (-555., 240., G(-555., 240.)), (-520., 256., G(-520., 256.))], outline=osm(227678193), skip=[227678193]),
    dict(id='kfc_aw_555e', name="KFC and A&W", at=(-420., 357.), ground=1312.9, flood=(1., .93, .82), fn=lim(kfc, 430), refs=[(-428., 372., G(-428., 372.)), (-411., 370., G(-411., 370.)), (-411., 345., G(-411., 345.)), (-430., 345., G(-430., 345.))], outline=osm(595951678), skip=[595951678]),
    dict(id='burger_king_575e', name='Burger King', at=(-382., 352.), ground=1314.1, flood=(1., .93, .82), fn=lim(burger, 430), refs=[(-389., 367., G(-389., 367.)), (-373., 366., G(-373., 366.)), (-373., 341., G(-373., 341.)), (-392., 342., G(-392., 342.))], outline=osm(595951153), skip=[595951153]),
    dict(id='walgreens_531e', name='Walgreens', at=(-478., 326.), ground=1311.2, flood=(1., .93, .82), fn=lim(walgreens, 430), refs=[(-497., 349., G(-497., 349.)), (-460., 349., G(-460., 349.)), (-454., 305., G(-454., 305.)), (-496., 306., G(-496., 306.))], outline=osm(595951909), skip=[595951909]),
    dict(id='healing_363s_500e', name='Healing Mountain and Vara', at=(-536., 310.), ground=1310.6, flood=(1., .93, .82), fn=lim(healing, 430), refs=[(-550., 326., G(-550., 326.)), (-522., 326., G(-522., 326.)), (-520., 298., G(-520., 298.)), (-550., 292., G(-550., 292.))], outline=osm(230156844), skip=[230156844]),
    dict(id='jimmy_johns_605e', name="Jimmy John's", at=(-297., 363.), ground=1315.4, flood=(1., .93, .82), fn=lim(jimmyjohns, 470), refs=[(-303., 370., G(-303., 370.)), (-290.5, 370., G(-290.5, 370.)), (-290.5, 357., G(-290.5, 357.))], outline=osm(595951191), skip=[595951191]),
    dict(id='taco_bell_621e', name='Taco Bell', at=(-258.4, 358.5), ground=1316.4, flood=(1., .93, .82), fn=lim(tacobell, 470), refs=[(-265., 368., G(-265., 368.)), (-252., 368., G(-252., 368.)), (-252., 349., G(-252., 349.)), (-265., 349., G(-265., 349.))], outline=osm(595951480), skip=[595951480]),
    dict(id='shops_655e_400s', name='655 and 665 East 400 South', at=(-164.4, 354.8), ground=1318.4, flood=(1., .93, .82), fn=lim(m655, 480), refs=[(-178.5, 370., G(-178.5, 370.)), (-153., 370.5, G(-153., 370.5)), (-150., 341., G(-150., 341.)), (-178.5, 340., G(-178.5, 340.))], outline=osm(595951594), skip=[595951594]),
    dict(id='jiffy_lube_675e', name='Jiffy Lube', at=(-125.5, 358.), ground=1319.9, flood=(1., .93, .82), fn=lim(jiffy, 480), refs=[(-133., 369.5, G(-133., 369.5)), (-118., 369.5, G(-118., 369.5)), (-119., 346., G(-119., 346.)), (-131.5, 346., G(-131.5, 346.))], outline=osm(595952136), skip=[595952136]),
    dict(id='shops_613e', name='613 East 400 South', at=(-277.2, 285.), ground=1316.75, flood=(1., .93, .82), fn=lim(shops613, 480), refs=[(-306., 304., G(-306., 304.)), (-270., 300., G(-270., 300.)), (-248., 297., G(-248., 297.)), (-248., 272., G(-248., 272.)), (-306., 267., G(-306., 267.))], outline=osm(595952075), skip=[595952075]),
    dict(id='shop_645e_400s', name='645 East 400 South', at=(-211., 281.), ground=1318.95, flood=(1., .93, .82), fn=lim(shop645, 480), refs=[(-240., 301., G(-240., 301.)), (-205., 302., G(-205., 302.)), (-177., 301., G(-177., 301.)), (-175.5, 263., G(-175.5, 263.)), (-243., 290., G(-243., 290.))], outline=osm(595951293), skip=[595951293]),
    dict(id='zao_verizon_639e', name='Zao Asian Cafe and Verizon', at=(-227.2, 333.5), ground=1318.0, flood=(1., .93, .82), fn=lim(zao, 480), refs=[(-218., 344., G(-218., 344.)), (-236.5, 344., G(-236.5, 344.)), (-236.5, 323., G(-236.5, 323.)), (-217., 322., G(-217., 322.))], outline=osm(595951422) + osm(595951571), skip=[595951422, 595951571]),
    dict(id='ihop_635e', name='IHOP', at=(-227.2, 357.), ground=1317.5, flood=(1., .93, .82), fn=lim(ihop, 490), refs=[(-236.5, 369., G(-236.5, 369.)), (-217.5, 366., G(-217.5, 366.)), (-218., 345., G(-218., 345.)), (-236.5, 345., G(-236.5, 345.))], outline=osm(595951427), skip=[595951427]),
    dict(id='shops_358s_700e', name='358 South 700 East', at=(-143.7, 284.), ground=1319.8, flood=(1., .93, .82), fn=lim(shops358, 480), refs=[(-174., 300., G(-174., 300.)), (-150., 301., G(-150., 301.)), (-122., 300., G(-122., 300.)), (-113.4, 270., G(-113.4, 270.)), (-145., 275., G(-145., 275.)), (-174., 276., G(-174., 276.))], outline=osm(595951080), skip=[595951080]),
    dict(id='seven65_lofts_se', name='Seven 65 Lofts', at=(34.4, 335.6), ground=1323.6, flood=(1., .92, .8), fn=lim(lofts_se, 490), refs=[(18., 356., G(18., 356.)), (52., 356., G(52., 356.)), (52., 316., G(52., 316.)), (17., 316., G(17., 316.))], outline=osm(509349875) + osm(509349926), skip=[509349875, 509349926]),
    dict(id='seven65_lofts_sw', name='Seven 65 Lofts', at=(-4.6, 335.2), ground=1323.0, flood=(1., .92, .8), fn=lim(lofts_sw, 490), refs=[(-22., 356., G(-22., 356.)), (13., 356., G(13., 356.)), (13., 316., G(13., 316.)), (-22., 316., G(-22., 316.))], outline=osm(620480377) + osm(620480379), skip=[620480377, 620480379]),
    dict(id='seven65_lofts_nw', name='Seven 65 Lofts', at=(-46.4, 290.), ground=1322.2, flood=(1., .92, .8), fn=lim(lofts_nw, 490), refs=[(-66., 299., G(-66., 299.)), (-30., 299., G(-30., 299.)), (-45., 281., G(-45., 281.))], outline=osm(509349914), skip=[509349914]),
    dict(id='seven65_lofts_n', name='Seven 65 Lofts', at=(-7.3, 290.), ground=1323.0, flood=(1., .92, .8), fn=lim(lofts_n, 490), refs=[(-25., 299., G(-25., 299.)), (9., 299., G(9., 299.)), (-7., 281., G(-7., 281.))], outline=osm(509349886), skip=[509349886]),
    dict(id='seven65_lofts_ne', name='Seven 65 Lofts', at=(32., 293.), ground=1323.7, flood=(1., .92, .8), fn=lim(lofts_ne, 490), refs=[(14., 299., G(14., 299.)), (33., 305., G(33., 305.)), (52., 304., G(52., 304.))], outline=osm(509349872) + osm(509349878), skip=[509349872, 509349878]),
    dict(id='mercer_556e_300s', name='The Mercer Downtown', at=(-424.35, 195.), ground=1316., flood=(1., .92, .8), fn=lim(mercer, 418), refs=[(-452., 172., G(-452., 172.)), (-396., 172., G(-396., 172.)), (-452., 218., G(-452., 218.)), (-396., 219., G(-396., 219.))], outline=osm(595951244), skip=[595951244]),
    dict(id='houses_580e_300s', name='580 East 300 South and neighbours', at=(-375., 197.), ground=1316.6, fn=lim(homes_580, 490), refs=[(-372., 172., G(-372., 172.)), (-350., 196., G(-350., 196.))], outline=osm(595951451, 595951416, 595951612, 595951248), skip=[595951451, 595951416, 595951612, 595951248]),
    dict(id='houses_602e_300s', name='602 to 624 East 300 South', at=(-278., 215.), ground=1318.8, fn=lim(homes_602, 490), refs=[(-309., 176., G(-309., 176.)), (-248., 202., G(-248., 202.)), (-262., 260., G(-262., 260.))], outline=osm(595951367, 595951895, 595951683, 595951325, 595951396, 595951872, 595951316, 595951105, 1584747096), skip=[595951367, 595951895, 595951683, 595951325, 595951396, 595951872, 595951316, 595951105, 1584747096]),
    dict(id='houses_630e_300s', name='630 to 644 East 300 South, Vincent Court', at=(-220., 205.), ground=1320.3, fn=lim(homes_630, 490), refs=[(-247., 177., G(-247., 177.)), (-193., 218., G(-193., 218.)), (-248., 225., G(-248., 225.))], outline=osm(595951369, 595951358, 595951411, 595951241, 595951651, 595952072, 595951180, 595952005, 595952135, 1584747097), skip=[595951369, 595951358, 595951411, 595951241, 595951651, 595952072, 595951180, 595952005, 595952135, 1584747097]),
    dict(id='shops_323s_600e', name='323 and 331 South 600 East', at=(-294., 240.), ground=1317.4, fn=lim(shops_323, 490), refs=[(-308., 240., G(-308., 240.)), (-280., 240., G(-280., 240.))], outline=osm(595951969, 595951375), skip=[595951969, 595951375]),
    dict(id='houses_710e_300s', name='710 to 744 East 300 South', at=(2., 190.), ground=1325.3, fn=lim(homes_710, 490), refs=[(-45., 176., G(-45., 176.)), (50., 176., G(50., 176.)), (-20., 206., G(-20., 206.))], outline=osm(509349876, 509349897, 509349918, 509349913, 509349900, 509349885), skip=[509349876, 509349897, 509349918, 509349913, 509349900, 509349885]),
    dict(id='flats_740e_300s', name='740 East 300 South', at=(26., 193.), ground=1326.1, fn=flats_740, refs=[(17., 173., G(17., 173.)), (35., 213., G(35., 213.))], outline=osm(509349928), skip=[509349928]),
    dict(id='houses_linden_avenue', name='Linden Avenue', at=(5., 245.), ground=1324.3, fn=lim(homes_linden, 490), refs=[(-45., 262., G(-45., 262.)), (58., 246., G(58., 246.)), (20., 215., G(20., 215.))], outline=osm(509349911, 509349884, 509349912, 509349874, 509349931, 509349904, 509349921, 509349916, 509349903, 509349891, 509349907, 509349881, 509349908), skip=[509349911, 509349884, 509349912, 509349874, 509349931, 509349904, 509349921, 509349916, 509349903, 509349891, 509349907, 509349881, 509349908]),
    dict(id='flats_320s_700e', name='320 South 700 East', at=(-130.9, 221.4), ground=1321.8, fn=lim(brown320, 460), refs=[(-115., 230., G(-115., 230.)), (-147., 230., G(-147., 230.))], outline=osm(595951171), skip=[595951171]),
    dict(id='flats_314s_700e', name='314 South 700 East', at=(-118., 205.), ground=1322.6, fn=lim(white314, 460), refs=[(-108., 205., G(-108., 205.)), (-128., 205., G(-128., 205.))], outline=osm(595951627), skip=[595951627]),
    dict(id='house_328s_700e', name='328 and 330 South 700 East', at=(-123., 252.4), ground=1321.2, fn=lim(house328, 460), refs=[(-113., 252., G(-113., 252.)), (-134., 258., G(-134., 258.))], outline=osm(595951433, 595951149), skip=[595951433, 595951149, 595951159]),
    dict(id='shop_302s_700e', name='302 South 700 East', at=(-114.2, 180.6), ground=1323.05, fn=lim(shop302, 460), refs=[(-108., 172., G(-108., 172.)), (-108., 190., G(-108., 190.))], outline=osm(455578439), skip=[455578439]),
    dict(id='house_315s_700e', name='315 South 700 East', at=(-60.6, 214.4), ground=1323.3, fn=lim(bungalow315, 460), refs=[(-67., 221., G(-67., 221.)), (-54., 208., G(-54., 208.))], outline=osm(509349896), skip=[509349896]),
    dict(id='council_crest_706e', name='Council Crest Apartments', at=(-56.4, 187.7), ground=1323.9, fn=lim(crest, 460), refs=[(-65., 174., G(-65., 174.)), (-48., 202., G(-48., 202.))], outline=osm(455578443), skip=[455578443]),
    dict(id='terrace_327s_700e', name='327 South 700 East', at=(-45.3, 236.5), ground=1323.2, fn=lim(terrace327, 460), refs=[(-67., 245., G(-67., 245.)), (-24., 228., G(-24., 228.))], outline=osm(1507581724), skip=[1507581724]),
    dict(id='house_335s_700e', name='335 South 700 East', at=(-57.4, 256.5), ground=1322.7, fn=lim(house335, 460), refs=[(-65., 264., G(-65., 264.)), (-50., 249., G(-50., 249.))], outline=osm(509349925), skip=[509349925]),
    dict(id='yoshis_516e_300s', name="Yoshi's Japanese Grill", at=(-512.5, 184.), ground=1313.2, fn=lim(yoshis, 460), refs=[(-518., 173., G(-518., 173.)), (-507., 173., G(-507., 173.)), (-518., 195., G(-518., 195.))], outline=osm(415547781), skip=[415547781]),
    dict(id='alta_moda_536e', name='Alta Moda', at=(-460., 195.), ground=1314.6, fn=lim(altamoda, 460), refs=[(-471., 174., G(-471., 174.)), (-450.5, 222., G(-450.5, 222.))], outline=osm(595951219, 595951128), skip=[595951219, 595951128]),
    dict(id='junior_league_526e', name='Junior League of Salt Lake City', at=(-494.8, 206.), ground=1313.8, fn=lim(juniorleague, 460), refs=[(-503., 189., G(-503., 189.)), (-486., 223., G(-486., 223.))], outline=osm(462897278), skip=[462897278]),
    dict(id='maverik_508e_300s', name='Maverik, 508 East 300 South', at=(-534., 202.), ground=1312., fn=lim(maverik, 460), refs=[(-548., 181., G(-548., 181.)), (-519., 223., G(-519., 223.))], outline=osm(462897279, 595951398), skip=[462897279, 595951398]),
    dict(id='walkup_460e_300s', name='460 East 300 South', at=(-635.3, 180.), ground=1310.8, fn=lim(walkup460, 460), refs=[(-643., 171., G(-643., 171.)), (-628., 189., G(-628., 189.))], outline=osm(595951858), skip=[595951858]),
    dict(id='walkups_480e_300s', name='470 and 480 East 300 South', at=(-606., 195.), ground=1311.5, fn=lim(walkups, 460), refs=[(-627., 170., G(-627., 170.)), (-589., 193., G(-589., 193.)), (-616., 223., G(-616., 223.))], outline=osm(595951332, 595951447, 595951686, 595951701), skip=[595951332, 595951447, 595951686, 595951701]),
    dict(id='shop_326s_500e', name='326 South 500 East', at=(-611., 237.), ground=1310.4, fn=lim(shop326, 460), refs=[(-629., 247., G(-629., 247.)), (-595., 226., G(-595., 226.))], outline=osm(595951257), skip=[595951257]),
    dict(id='house_358s_500e', name='358 South 500 East', at=(-609.3, 316.9), ground=1309.4, fn=lim(house358, 460), refs=[(-619., 310., G(-619., 310.)), (-600., 324., G(-600., 324.))], outline=osm(595951237), skip=[595951237]),
]
# No film or photo shows a single face of these: the city's own houses stand there until somebody has seen them.
UNSEEN = set('''houses_602e_300s houses_630e_300s houses_710e_300s houses_linden_avenue house_335s_700e terrace_327s_700e house_358s_500e flats_740e_300s shops_323s_600e shop_326s_500e junior_league_526e maverik_508e_300s'''.split())
LANDMARKS = [L for L in LANDMARKS if L['id'] not in UNSEEN]
