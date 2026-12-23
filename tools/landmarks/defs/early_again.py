# Six early models built again where they had fallen behind: 222 South Main (its foot), One Utah Center (its low wings and north-west foot), the Masonic Temple (its front to South Temple),
# City Creek Center (Main Street, with the cast-iron front of the ZCMI store), Tenth Ward Square (the 400 South side) and the Cluff Apartments (the 1300 East and south sides).
# The towers, the glass roofs and the bridge are the old models' own. Heights and outlines: 2023 lidar with OpenStreetMap. Films watched in the player only, photographs on Wikimedia Commons looked at, nothing saved; both named at each building.
# Faces nobody has seen are plain walls on purpose. Unless said otherwise y is metres above the landmark's own ground, as in the old files.
from downtown_gaps import *
from trolley_north import lim
import glass as _g, towers_main, historic, city_creek as _cc, east_houses as _eh, main_street as _ms                       # their materials and helpers
from east_named import L_ as _en_L
del LANDMARKS
def under_(w, a, c, y0, y1, d, m, glass, n, low=-2., lit=.6, ends=(1, 1), mirror=.2):
    """A storey set back under the wall: glass, soffit, returns; far away it stays in the wall."""
    if w.s.lod: w.face(a, c, low, y0, 0, m); w.face(a, c, y0, y1, 0, 'dark', G1((c - a) / n, y1 - y0, 1, 1, (.05, .05, .055), glass=glass, lit=lit, mirror=mirror), n, 1); return
    w.face(a, c, low, y0, -d, m); w.face(a, c, y0, y1, -d, 'dark', G1((c - a) / n, y1 - y0, 1, 1, (.05, .05, .055), glass=glass, lit=lit, mirror=mirror), n, 1); soffit(w, a, c, y1, -d, m)
    for u, e, s in ((a, ends[0], 1), (c, ends[1], -1)): e and w.quad([(u, low, 0), (u, low, -d), (u, y1, -d), (u, y1, 0)], w.N(s, 0, 0), m)
# ---------------------------------------------------------------- 222 South Main: the tower as in glass.py; the podium to Main Street new.
# Seen: film IsA4qHy9Gss 1386 to 1395 s; "222 building salt lake city.jpg" (Jonathan Mauer, CC BY-SA 4.0), "222 South Main Street in Salt Lake City, Utah.jpg" (Jonathan Mauer, CC BY-SA 3.0), "222 South Main SLC 2025.jpg" (Weekly-Document8334, CC BY 4.0),
# "Slc 222 south main.jpg" (Ricardo630, CC BY-SA 3.0). Not seen: the podium's south and back walls, plain; the shop sign at the north end was not readable and is left out. Estimates: the exact widths of the window pairs.
en('z1p', '#7b7877', .5, 'concrete', 3., course=3.7, block=2.7, joint=.03, js=.45, grime=.15); en('z1w', '#d9d8d2', .5); en('z1l', '#c9c8c0', .5)
def tower222(b):
    P, W, near = 'enz1p', 't2white', not b.lod; b.m = P; b.small = .8; b.floodf = lambda x, y, z, n: .15 * math.exp(-y / 8.); Y = 15.6; N = 18; F = (88.0 - Y) / N; G2 = _g.G2
    pat = Pat(1.5, F, .02, 1.48, .12, F - .95, .06, 0, 1, 1, span=1, spanc=(.30, .36, .39), spanm=.3, **G2); lan = Pat(1.5, 3.6, .03, 1.47, .05, 3.55, .05, 0, 1, 1, **{**G2, 'lit': 1., 'room': 2, 'blinds': 0., 'mirror': .38, 'cool': .25})
    prism = [(-1820., -46.9), (-1806.2, -46.9), (-1800.4, -28.2), (-1800.4, -26.3), (-1806.8, 9.3), (-1820., 9.4)]; slab = rect(-1842.9, -41.8, -1828.6, 8.8); mid = rect(-1828.6, -40., -1820., 7.6)
    def lines(w, y1, n):
        for j in range(n + 1) if near else ():
            for e in (0., .95): w.box(0, w.L, Y + j * F - e - .06, Y + j * F - e + .06, 0, .14, W, bottom=True, sides=False)
    for Q, top in ((slab, 88.9), (mid, 93.8)):
        n = N if top < 90 else N + 1; r = 87.8 if top < 90 else 92.6
        for w in b.walls(Q):
            if Q is slab or w.n[1] > .5: w.face(0, w.L, 0, Y, 0, 't2panel')
            w.face(0, w.L, Y, top, 0, W, pat, None, (top - Y) / F); w.L > 5 and lines(w, top, n)
        b.top(Q, r, 'roof'); b.parapet(Q, r, top - r, .3, W)
    for w in b.walls(prism):
        if w.L < 3: w.face(0, w.L, Y - 1, 96.2, 0, 'dark'); w.box(w.L / 2 - .35, w.L / 2 + .35, 15.6, 97.2, .1, 1.3, 'blade', always=True); continue
        if w.n[1] > .9: w.face(0, w.L, 0, Y, 0, P)
        w.face(0, w.L, 0, 88., 0, W, None) if w.n[0] < -.9 else w.face(0, w.L, Y, 88., 0, W, pat, None, N); w.face(0, w.L, 88., 95.2, 0, W, lan, None, 2); lines(w, 88., N) if w.n[0] > -.9 else None; w.box(0, w.L, 95.1, 95.3, -.12, .12, W, always=True)
        if near: k = round(w.L / 6); [w.quad([(q * w.L / k - .1, 88, -.3), (q * w.L / k + .1, 88, -.3), (q * w.L / k + .1, 95.2, -.3), (q * w.L / k - .1, 95.2, -.3)], w.N(0, 0, -1), W) for q in range(k + 1)]; w.quad([(w.L, 91., -.06), (0, 91., -.06), (0, 95.2, -.06), (w.L, 95.2, -.06)], w.N(0, 0, -1), W)
    b.top(prism, 92.3, 'roof'); near and (b.box(-1814., 92.3, -29, 8, 1.2, 8, 'white'), b.box(-1812., 92.3, -8, 9, .8, 16, 'white'))
    # the podium: folded panels, two staggered rows of blue windows in wide and narrow pairs, a deep portal with the number, the south half hanging over a glass hall
    x0, x1, z0, z1 = -1828.5, -1799.8, -48.3, 7.6; c = 3.2; pod = [(x0, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1), (x0, z1)]; n_, ch, e, s, _ = ringw(b, pod); w = e; L = w.L; V = 'eny1w'; blue = dict(glass=(.36, .50, .66), mirror=.42, lit=.35, cool=.5, blinds=.2)
    n_.face(0, n_.L, -2., Y, 0, P); s.face(0, s.L, -2., Y, 0, P); ch.face(0, ch.L, -2., Y, 0, P); b.top(pod, Y - .5, 'roofwhite'); near and b.parapet(pod, Y - .5, .5, .4, P); F_ = (.045, .045, .05)
    glz(ch, 1.3, 1.95, 6.2, 13.9, .03, 1, 1, (.05, .055, .06), F_, lit=.2); glz(ch, 1.95, 3.4, 6.2, 13.9, .03, 1, 1, **{'g': blue['glass'], 'fr': F_, 'lit': .3, 'mirror': .45})
    A, B = 22.4, 30.6; w.face(0, A, 5., Y, 0, P); w.face(B, L, 5., Y, 0, P); w.face(A, B, 14.3, Y, 0, P)
    for y0_, y1_, off in ((10.6, 14.1, .9), (6.2, 9.7, 0.)):
        for a, c_, k in ((.6, A - .5, 3), (B + .6, L - .5, 3)):
            q = (c_ - a - .9) / k
            for i in range(k): u = a + off + i * q; glz(w, u, u + q * .56, y0_, y1_, .03, 1, 1, blue['glass'], F_, lit=.35, mirror=.42); near and glz(w, u + q * .62, u + q * .86, y0_, y1_, .03, 1, 1, (.22, .30, .38), F_, lit=.35, mirror=.35)
    if near:
        d = 3.; t = 1.; w.quad([(A, 5., 0), (B, 5., 0), (B - t, 5., -d), (A + t, 5., -d)], (0, 1, 0), P); w.quad([(A + t, 14.3, -d), (B - t, 14.3, -d), (B, 14.3, 0), (A, 14.3, 0)], (0, -1, 0), P); glz(w, A + t, B - t, 5., 14.3, -d, 4, 2, (.10, .13, .15), F_, lit=.5, mirror=.3)
        for u, v, k in ((A, A + t, 1), (B, B - t, -1)): w.quad([(u, 5., 0), (v, 5., -d), (v, 14.3, -d), (u, 14.3, 0)], w.N(k * d, 0, t), P)
        w.text('222', (A + B) / 2, 5.05, 1.7, -1.1, -.85, 'enz1w', 'DejaVu Sans', 'bold', .03); w.face(A, B, 4.6, 5., 0, P); soffit(w, A, B, 4.6, -3., P)
    else: glz(w, A, B, 5., 14.3, .02, 2, 2, (.10, .13, .15), F_, lit=.5)
    under_(w, A, B, .35, 4.6, 3., P, (.20, .24, .26), 5, lit=.8, ends=(0, 1)); near and w.box(B - 1.9, B - 1.1, -2., 4.6, -1.2, -.4, 'enz1l', bottom=False)
    # south: the hall, with its long thin white canopy; north: dark clerestory, white ledge, dark shops between grey piers
    under_(w, .5, A, -.1, 4.85, 3.4, P, (.62, .68, .68), 10, lit=1., ends=(1, 0), mirror=.14); w.face(0, .5, -2., 5., 0, P); w.box(.3, A + .6, 4.85, 5.1, 0, 1., 'enz1w', always=True); w.face(B, L, 4.9, 5., 0, P)
    if near:
        glz(w, B, L, 3.95, 4.9, -.3, 9, 1, (.07, .08, .09), F_, lit=.25); soffit(w, B, L, 4.9, -.8, P); w.box(B, L, 3.62, 3.95, -.8, .45, 'enz1w'); w.face(B, L, -2., .4, -.8, P); glz(w, B, L, .4, 3.62, -.8, 9, 1, (.13, .15, .16), F_, lit=.6)
        [w.box(u - .3, u + .3, -2., 4.9, -.8, .02, P, bottom=False, top=0) for u in np.linspace(B + .3, L - .3, 6)]
        ftext(w, 'UMB BANK', 45.6, 14.45, .72, .06, 'enz1l', 'Arial', 'bold'); ftext(w, 'CBRE', 12.6, 14.45, .8, .06, 'enz1l', 'DejaVu Serif', 'bold')
    else: w.face(B, L, -2., .4, 0, P); glz(w, B, L, .4, 4.9, 0, 6, 1, (.10, .12, .13), F_, lit=.5)

# ---------------------------------------------------------------- One Utah Center: the tower as in towers_main.py, its granite a little greyer; the low wings (two storeys: set-back dark shops between broad piers, long ribbon windows above) and the recess at the north-west foot new.
# Seen: film IsA4qHy9Gss 1377 to 1393 s; "UtahOne.jpg" (Skyguy414, public domain), "Slc utah one center.jpg" (Ricardo630, CC BY-SA 3.0). Not seen: the back of the low wings to the east; they carry the same frame, the lidar gives their two storeys.
mat('z2granite', (.262, .212, .186), .5, 'plaster', 3., course=1.88, block=1.35, joint=.02, js=.25, grime=.15, alt=(.245, .198, .174), var=.3); mat('z2light', (.42, .375, .34), .5, 'plaster', 3., course=.94, block=1.35, joint=.02, js=.25, grime=.1); en('z2g', '#8d8279', .6, 'plaster', 3., course=1.9, block=2.6, joint=.02, js=.3, grime=.2)
def oneutah2(b):
    G, Li, near = 'z2granite', 'z2light', not b.lod; b.m = G; b.small = .7; b.floodf = lambda x, y, z, n: .4 * math.exp(-y / 8.) + (.45 if y > 86 else 0); F = 3.77; Y0 = 13.; N = 20; EV = Y0 + N * F
    bg = dict(glass=(.20, .20, .24), mirror=.22, frame=(.24, .15, .06), lit=.10, cool=.2, blinds=0); black = Pat(1.35, F / 2, .03, 1.32, .03, F / 2 - .03, .02, 0, 1, 1, **bg, fw=.02)
    win_ = lambda p: Pat(p, F, .75, p - .75, .95, 2.85, .12, 0, 2, 1, glass=(.42, .5, .58), mirror=.24, frame=(.10, .08, .07), fw=.06, lit=.3, cool=.4, blinds=.3); low = Pat(3.9, 6.5, .5, 3.4, 0, 5.2, .5, 0, 2, 2, room=3, lit=.8, cool=.1, glass=(.4, .4, .4), mirror=.15, frame=(.08, .06, .05))
    def granite(w, n, y0=Y0, y1=EV, floors=N, ground=True):
        L = w.L; p = L / n
        if ground: w.face(0, L, 0, 6.5, 0, G, low); w.face(0, L, 6.5, Y0, 0, G, Pat(p, 6.5, .75, p - .75, 2.2, 4.9, .15, 0, 2, 2, glass=(.42, .5, .58), mirror=.24, frame=(.10, .08, .07), lit=.3), n, 1)
        w.face(0, L, y0, y1, 0, G, win_(p), n, floors)
        if b.lod: return
        pale = Pat(p, .88, .75, p - .75, 0, 0, .01, span=1, spanc=(.42, .375, .34))
        for j in range(floors):
            v = y0 + j * F; w.quad([(0, v + .05, .012), (L, v + .05, .012), (L, v + .93, .012), (0, v + .93, .012)], w.N(), G, pale, [(0, 0), (L, 0), (L, .879), (0, .879)])
            for a, c in [(0, .75), (L - .75, L)] + [(i * p - .75, i * p + .75) for i in range(1, n)]: w.quad([(a, v + 1.9, .014), (c, v + 1.9, .014), (c, v + 2.85, .014), (a, v + 2.85, .014)], w.N(), Li)
    for (x0, z0, x1, z1), d in (((-1758.7, -47.1, -1744.2, -30.9), 'w'), ((-1737.3, -69., -1721.1, -54.1), 'n'), ((-1721.1, -54., -1713.7, -38.1), 'e'), ((-1744.2, -30.9, -1728.7, -23.6), 's')):
        for q in {'w': 'wns', 'n': 'new', 'e': 'ens', 's': 'sew'}[d]:
            w = b.side(x0, z0, x1, z1, q); granite(w, 4 if q == d else max(1, round((14.5 if q != d and d in 'wn' else 7.4) / 3.65)))
            if q == d:                                                       # the gable with its round window
                L = w.L; c = L / 2; r = [(c + 1.55 * math.cos(k * math.pi / 10), EV + 2.6 + 1.55 * math.sin(k * math.pi / 10)) for k in range(20)]; pk = 6.4; w.poly([(0, EV), (L, EV), (L, EV + .5), (c, EV + pk), (0, EV + .5)], 0, G, [r] if near else [])
                if near: w.edge(r, -.5, 0, Li, True, .7); w.poly(r, -.5, 'dark', pat=Pat(3.1, 3.1, 0, None, 0, None, 0, 0, 2, 2, **bg, fw=.08), uv0=(c - 1.55, EV + 1.05)); g = [(c + 1.95 * math.cos(k * math.pi / 10), EV + 2.6 + 1.95 * math.sin(k * math.pi / 10)) for k in range(20)]; w.band(r, g, .12, Li, closed=True); w.edge(g, 0, .12, Li)
                for s in (-1, 1): w.quad([(c + s * (c + .25), EV + .25, .3), (c, EV + pk + .15, .3), (c, EV + pk + .15, -.5), (c + s * (c + .25), EV + .25, -.5)], None, Li); w.quad([(c + s * c, EV + .1, .3), (c, EV + pk + .15, .3), (c, EV + pk - .5, .3), (c + s * c, EV - .5, .3)], w.N(), Li)
        b.gableroof(x0, z0, x1, z1, EV + .4, 5.9, 'x' if d in 'we' else 'z', 'oucopper', None, 0, False)
    dk = (.07, .07, .075); cu = 1.8
    def glassy(q, sides, ext=None):
        for d in sides:
            w = b.side(*q, d); w.face(0, w.L, Y0, 92.3, 0, 'dark', black)
            r = Hole(w.L / 2, 8.2, 2.7, 2.7, 4, .4, Pat(1, 1, px=2, py=2, fw=.1, **bg), trim=(.3, .1), mat=Li, seg=8); w.holes(0, w.L, 6.5, Y0, [r], G) if near else w.face(0, w.L, 6.5, Y0, 0, G)
            if ext and near: a, c = ext[d]; soffit(w, 0, w.L, 6.5, -cu, G); w.face(a, c, -2., .3, -cu, G); glz(w, a, c, .3, 6.5, -cu, 3, 2, dk, (.10, .08, .06), lit=.7)
            else: w.face(0, w.L, 0, 6.5, 0, G, low)
        b.top(rect(*q), 92.3, 'roof')
    QA, QB = (-1751.6, -54.1, -1744.2, -47.1), (-1744.2, -61.4, -1737.3, -54.1); glassy(QA, 'nw', dict(n=(-cu, QA[2] - QA[0] - cu), w=(cu, 7.))); glassy(QB, 'nw', dict(n=(0, QB[2] - QB[0] - cu), w=(cu, 7.3 + cu)))
    near and [b.box(x, -2., z, 1.15, 8.5, 1.15, G, 0) for x, z in ((-1751., -53.5), (-1743.6, -60.8), (-1744.2, -54.1), (-1751., -47.7), (-1737.9, -60.8))]
    glassy((-1721.1, -61.3, -1717.4, -54.), 'ne'); glassy((-1728.7, -30.9, -1717.6, -27.3), 'se')
    for p in (rect(-1755.3, -30.9, -1744.2, -23.6), rect(-1728.7, -27.3, -1717.6, -23.5), rect(-1717.6, -38.1, -1713.8, -27.3), rect(-1721.1, -65.1, -1713.7, -54.)):
        for w in b.walls(p): granite(w, max(1, round(w.L / 3.7)), 9.2 + F - .0, 9.2 + F + 19 * F, 19, False); w.face(0, w.L, 9., 9.2 + F, 0, G)
        b.top(p, Y0 + 19 * F, 'roof')
    core = rect(-1744.2, -54.1, -1721.1, -30.9); b.extrude(core, 84, 96.0, 'dark', None, black); b.moulding(core, 95.6, [(0, 0), (.25, .1), (.25, .5), (0, .5)], 'oucopper'); b.frustum(grow(core, .2), 96.0, [(-1732.65, -42.5)], 108.9, 'oucopper')
    # the low wings: grey-brown frame, dark shops set back between broad piers, one long dark ribbon above
    K = 'enz2g'
    def wing_(P, see=None, top=9.2):
        for i, w in enumerate(ringw(b, cw(P))):
            L = w.L
            if L < 3. or (see and i not in see): w.face(0, L, -2., top, 0, K); continue
            n = max(1, round(L / 6.2)); q = (L - 1.2) / n; w.face(0, L, 7.9, top, 0, K); w.face(0, L, 4.2, 5.3, 0, K)
            if b.lod: glz(w, .6, L - .6, 5.3, 7.9, 0, n, 1, dk, lit=.3); w.face(0, L, -2., .3, 0, K); glz(w, 0, L, .3, 4.2, 0, n, 1, dk, lin('#8d8279'), fw=.6, lit=.5); continue
            glz(w, .6, L - .6, 5.3, 7.9, -.22, max(2, round(L / 2.1)), 1, dk, (.12, .11, .10), lit=.4, mirror=.28); w.quad([(0, 5.3, -.22), (L, 5.3, -.22), (L, 5.3, 0), (0, 5.3, 0)], (0, 1, 0), K); [w.box(u - .35, u + .35, 5.3, 7.9, -.22, 0, K, 0, False) for u in ([.35, L - .35] + ([.6 + q * (n // 2)] if n > 2 else []))]
            w.face(0, L, -2., .25, -1.3, K); glz(w, .5, L - .5, .25, 4.2, -1.3, max(2, round(L / 2.1)), 1, dk, (.10, .09, .08), lit=.7); soffit(w, 0, L, 4.2, -1.3, K); [w.box(.6 + q * j - .6, .6 + q * j + .6, -2., 4.2, -1.3, 0, K, 0, False) for j in range(n + 1)]
        b.top(P, top - .4, 'roof'); near and b.parapet(P, top - .4, .4, .3, K)
    wing_([(-1758.8, -5.4), (-1744.2, -5.4), (-1737.1, .9), (-1713.8, 1.), (-1713.8, -27.3), (-1717.6, -27.3), (-1717.6, -23.5), (-1755.3, -23.6), (-1755.3, -30.9), (-1758.8, -31.)]); wing_(rect(-1713.8, -55.3, -1706.8, -36.5)); wing_(rect(-1721., -69., -1713.7, -65.))
    if near: w = b.side(*QB, 'n'); ftext(w, 'ONE UTAH CENTER', w.L / 2, 6.8, .55, .06, 'gold', 'DejaVu Serif'); w = b.side(*QA, 'n'); ftext(w, '201', w.L / 2, 6.75, .85, .06, 'gold', 'DejaVu Serif')
# ---------------------------------------------------------------- Salt Lake Masonic Temple, 650 East South Temple (way 595952044): the hall behind as in historic.py; the front to South Temple new: eight papyrus columns, seven bays of three storeys, steps between two sphinxes.
# Seen: film T728u9DOa6I 642 to 649 s; "Salt Lake Masonic Temple.jpeg" (Tricia Simpson, CC BY-SA 3.0), "Salt Lake Masonic Temple (front view).JPG" and "Sphinx at Salt Lake Masonic Temple, Utah.JPG" (Paul Kao, CC BY-SA 3.0).
# Not seen: the south side (plain, with the heights of the lidar) and the northern half of the east side (as the west). The relief over the columns is a plain winged disc.
en('z3s', '#a9a08e', .8, 'concrete', 3., course=1.1, block=2.2, joint=.014, js=.3, grime=.35); en('z3g', '#85817a', .85, 'concrete', 3., course=.75, block=1.7, joint=.016, js=.35, grime=.4); en('z3d', '#8f4f20', .6, 'wood', 1.4); en('z3k', '#8c8170', .85)
def masonic2(b):
    K, S, Q, near = 'mtbrick', 'enz3s', 'enz3g', not b.lod; b.m = K; b.small = .7; b.floodf = lambda x, y, z, n: .6 * max(.1, 1 - y / 26.); H = 20.4; SA = historic.SASH
    M = [(-223.7, -538.8), (-166.7, -538.6), (-166.5, -502.6), (-187.3, -502.5), (-187.3, -501.3), (-219.2, -501.2), (-219.2, -503.3), (-224.5, -503.3), (-224.5, -508.5), (-223.6, -508.5)] if near else [(-223.7, -538.8), (-166.7, -538.6), (-166.5, -502.), (-223.7, -502.)]
    slot = lambda m, d=.45: Pat(m, 11.6, m / 2 - .62, m / 2 + .62, .3, 11.2, d, 0, 2, 5, fw=.08, frame=(.10, .15, .14), glass=(.45, .48, .42), mirror=.12, lit=.4, cool=.05, blinds=.5, room=1, span=1, spanc=(.13, .19, .17))
    def cavetto(P, y, o=.9, h=1.5, edges=None): b.moulding(P, 0, [(0, y - h - .35), (.16, y - h - .3), (.16, y - h - .05), (.02, y - h), (.10, y - h * .6), (.35, y - h * .25), (o, y - .12), (o, y), (-.3, y)], S, edges=edges)
    b.extrude(M, -2., 3.4, S, None); b.extrude(M, 3.4, H, K, 'roofwhite'); near and b.moulding(M, 0, [(0, 3.2), (.22, 3.3), (.22, 3.6), (0, 3.75)], S); cavetto(M, H + .75, .7, 1.4); near and b.parapet(M, H, .75, .4, S)
    for w in b.walls(M):
        if w.L < 30 or abs(w.n[0]) < .9: continue
        we = w.n[0] < 0; a, c = (8., w.L - 2.) if we else (2., w.L - 8.); n = max(3, round((c - a) / 4.6)); m = (c - a) / n; w.face(a, c, 5.0, 16.6, .02, K, slot(m), n, 1); w.face(a, c, .2, 2.9, .02, S, Pat(m, 2.7, m / 2 - .62, m / 2 + .62, .6, 2.2, .35, 0, 2, 1, **SA), n, 1)
        if near: [w.box(a + (k + .5) * m + s * .95 - .22, a + (k + .5) * m + s * .95 + .22, 4.6, 16.4, 0, .16, S) for k in range(n) for s in (-1, 1)]; [w.box(a + (k + .5) * m - 1.35, a + (k + .5) * m + 1.35, 16.3, 17.2, 0, .28, S) for k in range(n)]
        if we and near: [glz(w, 3.6, 4.7, y, y + 1.3, .03, 2, 1, (.12, .14, .15), (.10, .15, .14), lit=.4) for y in (8.4, 11.6)]
    # the hall's shoulders beside the front: a stone foot with small windows, plain brick
    n_ = b.wall((-223.7, -538.8), (-166.7, -538.6)); near and [glz(n_, u - .6, u + .6, 1.3, 2.8, .03, 2, 1, (.12, .14, .15), (.45, .45, .42), lit=.4) for u in (2.6, 5.2, n_.L - 7.6, n_.L - 4.4)]
    # what the lidar shows at the south: a higher block over the middle, a corner pier, a low porch; all plain
    b.extrude(rect(-196., -531., -188.6, -526.), H, 23., K, 'roof'); r = rect(-196.2, -510.5, -189.4, -503.2); b.extrude(r, 20.4, 27.6, K, 'roof'); near and cavetto(r, 28.0, .5, 1.1); b.extrude(rect(-197.6, -502.6, -187.3, -498.2), -2., 7.3, K, 'roof'); r = rect(-225.3, -509.3, -218.4, -502.3); b.extrude(r, -2, 22.4, S, 'roof'); near and cavetto(r, 22.9, .6, 1.4)
    # the front
    X0, X1, Z0, Z1 = -212.5, -174.4, -542.9, -538.6; R = rect(X0, Z0, X1, Z1); w, e, we = (b.side(X0, Z0, X1, Z1, d) for d in 'new'); L = w.L; g0, g1, T = 4.2, 14.1, 17.7; p = 4.55; c = L / 2; U = [c + (k - 3.5) * p for k in range(8)]
    for x in (e, we): x.face(0, x.L, -2., g0, 0, Q); x.face(0, x.L, g0, g1, 0, K); x.face(0, x.L, g1, T, 0, S)
    w.face(0, L, -2., g0, 0, Q); w.face(0, L, g0, g1, -.5 if near else 0, K); w.face(0, L, g1, T, 0, S); b.top(R, T - .2, 'roofwhite'); cavetto(R, T, .95, 1.55, [i for i, q in enumerate(b.walls(R)) if q.n[1] < .5]); near and soffit(w, 0, L, g1, -.5, S)
    near and w.quad([(0, g0, -.5), (L, g0, -.5), (L, g0, 0), (0, g0, 0)], (0, 1, 0), Q); near and w.box(0, L, g0 - .28, g0, 0, .1, Q)
    for a, d in ((0, U[0] - 1.35), (U[-1] + 1.35, L)): w.box(a, d, g0, g1, -.5, .02, S, bottom=False, always=True) if near else w.face(a, d, g0, g1, .02, S)
    dark, fr = (.10, .115, .13), (.20, .17, .13)
    for k in range(7):                                                       # a bay: a stone strip with three windows; in the middle three doors below, grilles in the foot of the others
        u = (U[k] + U[k + 1]) / 2; door = 2 <= k <= 4; o = -.36 if near else .02
        w.box(u - 1.2, u + 1.2, g0, g1, -.5, o, S, 0, False) if near else w.face(u - 1.2, u + 1.2, g0, g1, o, S)
        for y, h in ((4.7 if not door else g0 + .05, 2.9 if not door else 3.1), (8.75, 2.3), (12.0, 1.75)):
            if door and y < 5: w.face(u - .85, u + .85, y, y + h, o + .02, 'enz3d', Pat(.85, 3.1, .14, .71, .9, 2.9, .06, 0, 1, 3, room=2, lit=.9, cool=.05, glass=(.3, .3, .28), mirror=.15, frame=(.30, .15, .06)), 2, 1); continue
            glz(w, u - .8, u + .8, y, y + h, o + .02, 3, 1, dark, fr, lit=.45)
            if near and h > 2 and y > 8: w.box(u - 1., u + 1., y - .22, y, o, o + .14, S)
        if not door and near: w.box(u - 1.15, u + 1.15, .9, 3.7, 0, .06, S, bottom=False); glz(w, u - .9, u + .9, 1.0, 3.5, .08, 5, 3, (.07, .075, .08), (.42, .40, .35), lit=.2)
    for u in U:                                                              # a column: square plinth, swelling foot, shaft, bands, bell
        x, _, z = w.p(u, 0, -.05); w.box(u - .85, u + .85, g0, g0 + .75, -.5, .62, S, always=True) if near else None
        if near: b.lathe(x, z, [(.70, g0 + .75), (.82, g0 + 1.6), (.80, g0 + 2.2), (.71, g1 - 2.0), (.78, g1 - 1.95), (.78, g1 - 1.6), (.71, g1 - 1.55), (.88, g1 - .7), (.88, g1 - .35), (.7, g1 - .3), (.7, g1)], S, 10)
        else: w.box(u - .6, u + .6, g0, g1, 0, .6, S, 0, False, always=True)
    y = g1 + .95                                                             # the winged disc
    if near:
        w.disc(c, y, .42, .02, .16, 'enz3k', 10)
        for s in (-1, 1): r = [(c + s * .4, y - .28), (c + s * 3.6, y - .1), (c + s * 4.6, y + .3), (c + s * 3.2, y + .42), (c + s * .4, y + .3)]; w.poly(r if s > 0 else r[::-1], .08, 'enz3k'); w.edge(r if s > 0 else r[::-1], 0, .08, 'enz3k')
        w.box(0, L, g1, g1 + .18, 0, .1, S, bottom=True)
    # steps between two stone blocks with the sphinxes, who look to the street
    m = 14; a, d = c - 5.3, c + 5.3; run = .56; rise = (g0 - .55) / m
    if near: [w.box(a, d, -2., g0 - k * rise, k * run + .3, (k + 1) * run + .3, 'enz3g', bottom=False, sides=False) for k in range(m)]; w.box(a, d, -2., g0, 0, .3, Q, bottom=False, sides=False)
    else: w.slope(a, d, .5, g0, 0, m * run, Q)
    for s in (-1, 1):
        u = c + s * 6.8; w.box(u - 1.5, u + 1.5, -2., g0 - .1, 0, 1.7, Q, bottom=False, always=True); w.box(u - 1.5, u + 1.5, -2., 3.35, 1.7, 5.6, Q, bottom=False, always=True)
        if not near: continue
        x, _, z = w.p(u, 0, 3.6); y = 3.35; f = lambda o: z - o                 # o: towards the street
        w.box(u - .85, u + .85, y, y + .18, 1.8, 5.45, Q, bottom=False); y += .18
        b.lathe(x, f(-1.0), [(.62, y), (.68, y + .45), (.45, y + .85), (0, y + 1.0)], S, 8, sz=1.25); b.box(x, y, f(-.1), .95, .82, 1.7, S)
        [(b.box(x + k * .36, y, f(1.15), .28, .32, 1.5, S), b.box(x + k * .58, y, f(-1.0), .26, .55, 1.0, S)) for k in (-1, 1)]
        q = lambda v, a0, a1: [(x - v, f(a1)), (x + v, f(a1)), (x + v, f(a0)), (x - v, f(a0))]
        b.frustum(q(.52, -.1, .75), y + .5, q(.40, .0, .62), y + 1.2, S); b.frustum(q(.55, -.05, .66), y + 1.05, q(.30, .05, .60), y + 1.95, S, S); b.box(x, y + 1.2, f(.66), .36, .52, .18, S)
        for t in (.5,): p0 = w.p(c + s * 4.9, g0 + .9, .4); p1 = w.p(c + s * 4.9, 1.4, m * run + .2); b.bar(p0, p1, .035, 'dark', 3); [b.bar(w.p(c + s * 4.9, yy - .9, oo), w.p(c + s * 4.9, yy, oo), .03, 'dark', 3) for yy, oo in ((g0 + .9, .4), (1.4, m * run + .2))]
# ---------------------------------------------------------------- City Creek Center: courts, glass roofs, bridge and brick blocks as in city_creek.py; Main Street new: the cast-iron front of the ZCMI store (1876, put back in 2012), the brick beside it, the white building at the south, the stone corners at the arches.
# Seen: film IsA4qHy9Gss 1264 to 1313 s; "ZCMI Cast Iron Front, Salt Lake City 2023-09-25.jpg" and "... 01.jpg" (Schwerdf, CC BY 4.0), "ZCMI Façade - City Creek Center - Salt Lake City, Utah - 16 June 2024.jpg" (Beneathtimp, CC0), "ZCMI Building (1).jpg" and "(4).jpg" (Tamanoeconomico, CC BY-SA 4.0),
# "Historic ZCMI in Salt Lake (45839237865).jpg" (Ben P L, CC BY-SA 2.0), "Skybridge 5299.jpg" (Chris Light, CC BY-SA 4.0), "City Creek Center from Main Street - 28 Mar 2012.jpg" (Mangoman88, CC0).
# Not seen: the white building's south, east and north sides, plain; the walls inside the arcades and the courts, plain patterns as before. Estimates: the length of each glass field in the white front.
en('z4k', '#a59c88', .6, 'none', 3., grime=.2); en('z4i', '#857c69', .6); en('z4g', '#9c8656', .4); en('z4c', '#d3ccba', .7); en('z4b', '#c08a62', .88, 'brick', 1.2, grime=.2, alt=lin('#ad7650'), var=.35); en('z4r', '#a05238', .88, 'brick', 1.2, grime=.2, alt=lin('#8e4630'), var=.35); en('z4n', '#7d6e62', .75, 'concrete', 3., course=.9, block=1.8, joint=.012, js=.3, grime=.25)
en('z4w', '#e4e3de', .5, 'none', 3., course=3.2, block=4.4, joint=.02, js=.25, grime=.15); en('z4v', '#dcdbd6', .5, 'metal', 2., course=.42, block=9., joint=.13, js=.75); en('z4s', '#d8cdb2', .8, 'concrete', 3., course=1., block=2.2, joint=.012, js=.25, grime=.2); en('z4m', '#6b4a3c', .6, 'concrete', 3.); en('z4e', '#c22a2e', .5)
IRON = dict(glass=(.33, .43, .50), mirror=.30, frame=(.10, .115, .11), lit=.45, cool=.3, blinds=.3)
def zcmi(b, w):
    """The cast-iron front. u from the north end, 44 m; three storeys of seven, seven and seven bays."""
    K, I, G, near = 'enz4k', 'enz4i', 'enz4g', not b.lod; L = w.L; MA, MB = 13.7, L - 13.7; ST = ((.8, 6.3), (7.3, 11.3), (12.3, 16.)); d = .32 if near else 0.
    parts = [(.35, MA - .25, 2.55), (MA + .3, MB - .3, 3.), (MB + .25, L - .35, 2.55)]; X = []
    w.face(0, L, -2., .8, 0, 'enz4n')
    for a, c, mid in parts:                                                  # seven bays, the middle one wider
        q = (c - a - mid) / 6; us = [a + q * i for i in range(4)]; us += [us[-1] + mid + q * i for i in range(4)]; X.append(us)
        for j, (y0, y1) in enumerate(ST):
            H = y1 - y0
            if not near: glz(w, a, c, y0, y1, 0, 7, 1, IRON['glass'], lin('#a59c88'), fw=.12, mirror=.3, lit=.45); continue
            pat = lambda W, h, px, a: Pat(W, h, .05, W - .05, -.1 if a else 0., h - .12 if a else h + .1, .05, 2 * a, px, 1, fw=.045, room=2, **IRON)       # the arched head as a piece of its own: the pattern's low arch only holds for squat openings
            [w.face(us[i], us[k], v0, v1, -d, K, pat((us[k] - us[i]) / n, v1 - v0, px, a), n, 1) for i, k, n, px in ((0, 3, 3, 2), (3, 4, 1, 3), (4, 7, 3, 2)) for v0, v1, a in ((y0, y1 - 1.3, 0), (y1 - 1.3, y1, 1))]
    # the storeys' beams, right across
    for y0, y1 in ((6.3, 7.3), (11.3, 12.3)):
        w.face(0, L, y0, y1, 0, K)
        if near: w.box(0, L, y1 - .3, y1 - .06, 0, .28, K); w.box(0, L, y0 + .3, y0 + .42, 0, .05, I, sides=False); soffit(w, 0, L, y0, -d, K); w.quad([(0, y1, -d), (L, y1, -d), (L, y1, 0), (0, y1, 0)], (0, 1, 0), K)
    if near:
        for us in X:                                                         # columns with gilt capitals, square plinths at the footway
            for k, u in enumerate(us):
                t = .17 if k in (0, 7) else .12
                for j, (y0, y1) in enumerate(ST): w.box(u - t, u + t, y0, y1, -d, .02, K, 0, False); w.box(u - t - .07, u + t + .07, y1 - .58, y1 - .3, -.1, .10, G, K); j or w.box(u - t - .1, u + t + .1, -1.5, 1.7, -d, .14, I, bottom=False)
        for u in (0., MA - .25, MB - .3, L - .4): w.box(u, u + .5 if u else .35, .0, 16., -d, .16, K, 0, False)
    # frieze and cornice of the wings; higher and gilded over the middle, with the pediment
    for a, c, y0, y1, o in ((-.15, MA - .1, 16., 18., .85), (MB + .1, L + .15, 16., 18., .85), (MA - .1, MB + .1, 16., 19.2, 1.05)):
        h = y1 - y0; e = c - a; w.face(a, c, y0, y1 - .55, 0 if near else .05, K); w.box(a, c, y1 - .55, y1 - .28, 0, o * .8, K, 0, always=True); w.box(a - .05, c + .05, y1 - .28, y1, 0, o, K, always=True); near and (w.dentils(a, c, y1 - .95, y1 - .55, 0, o * .62, .82, .32, G), w.box(a, c, y1 - 1.12, y1 - 1., 0, .12, I, sides=False), w.box(a, c, y0 + .02, y0 + .16, 0, .1, K))
    if near:
        for u in list(np.linspace(.1, MA - 1., 5)) + list(np.linspace(MB + 1., L - .1, 5)): w.box(u - .14, u + .14, 18., 18.5, .2, .5, I, bottom=False)
        c = L / 2; y = 16.95; w.face(MA + .5, MB - .5, 16.35, 17.75, .02, 'enz4c'); w.box(c - 2.7, c + 2.7, 16.4, 17.7, 0, .12, I); w.text('ZCMI', c, 16.62, .92, .12, .2, G, 'DejaVu Serif', 'bold', .03)
        for u, t in ((c - 5.6, '1868'), (c + 5.6, '1999')): w.disc(u, 17.05, .68, .02, .14, G, 14); w.disc(u, 17.05, .54, .14, .17, I, 14); ftext(w, t, u, 16.88, .36, .19, G, 'DejaVu Serif')
    c = L / 2; a, e, y0, y1 = MA - .5, MB + .5, 19.2, 22.7; O = [(a, y0), (e, y0), (c, y1)]; J = [(a + 2.4, y0 + .32), (e - 2.4, y0 + .32), (c, y1 - .82)]
    if near:
        w.band(J, O, 1.05, K, closed=True); w.edge(J, .1, 1.05, G, True); w.poly(J, .1, 'enz4c'); r = [(a + 1.1, y0 + .16), (e - 1.1, y0 + .16), (c, y1 - .42)]; w.band(J, r, 1.07, G, closed=True)
    else: w.poly(O, 1.0, 'enz4c')
    [w.quad([(p[0], p[1], -3.), (q[0], q[1], -3.), (q[0], q[1], 1.05), (p[0], p[1], 1.05)], w.N(s * (y1 - y0), c - a, 0), 'ccbronze' if 0 else K) for p, q, s in ((O[0], O[2], -1), (O[2], O[1], 1))]; w.quad([(a, 17.5, -3.), (e, 17.5, -3.), (e, y0, -3.), (a, y0, -3.)], w.N(0, 0, -1), K); w.s.tri([w.p(*O[0], -3.), w.p(*O[1], -3.), w.p(*O[2], -3.)], w.N(0, 0, -1), K)
    # the entrance in the middle under a flat canopy
    w.box(c - 4.7, c + 4.7, 5.3, 5.62, 0, 1.9, I, always=True)
    if near: w.face(c - 4.4, c + 4.4, .5, 4.2, -.2, 'dark', G1(1.1, 3.7, 1, 1, (.10, .07, .05), glass=(.14, .13, .11), lit=.9), 8, 1); w.box(c - 4.4, c + 4.4, 4.2, 5.3, -.3, -.12, I, bottom=True); ftext(w, "macy's", c + .5, 6.42, 1., .14, 'enz1w', 'DejaVu Sans', 'normal'); s = [(c - 2.6 + (.46 if k % 2 == 0 else .19) * math.sin(k * math.pi / 5), 6.85 + (.46 if k % 2 == 0 else .19) * math.cos(k * math.pi / 5)) for k in range(10)]; w.poly(s[::-1], .16, 'enz4e')
def brickface(w, a, c, H, k='enz4b', wins=(), shop=True, stone='cccream'):
    """Orange brick beside the iron front: cream bands, the windows seen, dark shop glass."""
    w.face(a, c, -2., .7, 0, 'enz4n'); w.face(a, c, .7, H, 0, k); w.box(a, c, H - .7, H, 0, .2, stone, bottom=True); w.s.lod or [w.box(a, c, y - .2, y + .2, 0, .06, stone, sides=False) for y in (6.9, 12.)]
    if shop: glz(w, a + .5, c - .5, .9, 5.2, .03, max(1, round((c - a) / 2.2)), 1, (.10, .11, .11), (.06, .05, .045), lit=.85)
    for u, y, W, h, px, py in wins: w.s.lod or w.box(u - W / 2 - .2, u + W / 2 + .2, y - .2, y + h + .2, 0, .06, stone, bottom=False); glz(w, u - W / 2, u + W / 2, y, y + h, .08, px, py, (.20, .27, .30), (.08, .07, .06), lit=.4, mirror=.28)
def creek2(b):
    C, near = _cc, not b.lod; b.m = 'cccream'; b.small = .7; b.floodf = lambda x, y, z, n: .22 * max(0., 1 - y / 26.)
    NW = [(-1798.6, -444.2), (-1804.4, -444.8), (-1829.8, -446.7), (-1851.2, -450.1), (-1871.9, -454.), (-1880., -455.3), (-1881.1, -464.4), (-1884.6, -471.8), (-1892.4, -479.1), (-1892.6, -497.6), (-1884.4, -497.7), (-1884.4, -502.), (-1870.2, -501.9), (-1870.6, -484.6), (-1868.5, -484.6), (-1868.6, -471.6), (-1843.2, -470.9), (-1843.2, -467.), (-1819.1, -465.8), (-1819.1, -461.7), (-1799.2, -462.)]
    SW = [(-1866., -413.5), (-1858.2, -413.5), (-1858.1, -411.4), (-1844.3, -409.), (-1829.9, -410.2), (-1798.6, -410.6), (-1798.5, -425.6), (-1805.1, -426.2), (-1835.3, -429.4), (-1857.8, -433.), (-1875.4, -436.6), (-1884.1, -439.), (-1890.3, -433.6), (-1885.3, -423.6), (-1885.7, -396.4), (-1863.9, -395.5), (-1863.9, -400.1), (-1865.5, -400.1)]
    SE = [(-1658.7, -408.7), (-1669.7, -390.4), (-1688.2, -390.4), (-1688.1, -400.), (-1732.2, -400.2), (-1732.2, -409.), (-1759.1, -409.), (-1758.6, -426.2), (-1733.1, -425.2), (-1719.7, -424.2), (-1694.9, -421.9), (-1679.7, -419.9), (-1665., -418.2)]
    NE = [(-1758.2, -460.9), (-1759.3, -460.7), (-1759.2, -443.3), (-1723.4, -443.4), (-1721.8, -466.3), (-1702., -464.7), (-1703.9, -442.1), (-1681.7, -438.), (-1674.8, -437.1), (-1669.8, -439.7), (-1670., -471.2), (-1758.4, -471.2)]
    if not near:                                                             # fewer corners far away
        NW = [(-1798.6, -444.2), (-1851.2, -450.1), (-1880., -455.3), (-1892.5, -479.), (-1892.5, -499.), (-1870.2, -501.9), (-1868.6, -471.), (-1799.2, -462.)]; SW = [(-1798.6, -410.6), (-1798.5, -425.6), (-1835.3, -429.4), (-1884.1, -439.), (-1885.7, -396.4), (-1863.9, -396.), (-1858.2, -411.)]
        SE = [(-1658.7, -408.7), (-1669.7, -390.4), (-1688.2, -390.4), (-1688.1, -400.), (-1732.2, -409.), (-1759.1, -409.), (-1758.6, -426.2), (-1694.9, -421.9), (-1665., -418.2)]; NE = [(-1759.3, -443.3), (-1723.4, -443.4), (-1721.8, -466.3), (-1702., -464.7), (-1703.9, -442.1), (-1669.8, -439.7), (-1670., -471.2), (-1759.3, -471.2)]
    zones = [(-1871., -456., -1805., -443.), (-1874., -437., -1805.2, -425.), (-1752., -446., -1684., -436.), (-1752., -426.5, -1684., -418.), (-1724., -467., -1701., -444.)]
    FAR = Pat(6., 6.6, .9, 5.1, 1.4, 5.4, .2, 0, 1, 1, lit=.5, glass=(.42, .60, .60), mirror=.2, frame=(.20, .21, .20), fw=.1)
    corners = {(-1798.6, -444.2): 'n', (-1798.5, -425.6): 's', (-1758.4, -471.2): 'tall'}
    for P in (NW, SW, SE, NE):
        P = cw(P); H = 20.5
        for i, w in enumerate(b.walls(P)):
            mx, _, mz = w.p(w.L / 2, 0); L = w.L; blank = any(x0 < mx < x1 and z0 < mz < z1 for x0, z0, x1, z1 in zones); main = abs(w.n[0]) > .95 and -1800 < mx < -1757 and L > 9
            if mz < -470.5 and mx > -1758.4 and P[0][0] > -1770 and L > 50: continue                                   # against the store
            if not near:
                if blank or L < 5 or not main: w.face(0, L, 0, H + .9, 0, 'ccbrick', None if blank or L < 5 else FAR); continue
            if main and mz < -461. and mx > -1770:                                                                        # the brick with the tall windows
                brickface(w, 0, L, 22.9, wins=[(L * .28, 8., 1.7, 10., 1, 5), (L * .28 + 2.1, 8., 1.7, 10., 1, 5), (L * .78, 8., 1.7, 10., 1, 5)]); near and [w.box(u, u + 1.1, 4.3, 4.7, .03, .12, 'enz4e') for u in (2.6, 6.8)]; continue
            if main and mx < -1790:
                if mz < -440:                                                                                             # north-west corner: brown-grey stone, brick, tall clear glass at the arch
                    w.face(0, L, -2., 21.4, 0, 'enz4n') if not near else (w.face(0, 5.2, -2., 21.4, 0, 'enz4n'), C.front(b, w, 5.2, L, 21.4), w.face(5.2, L, -2., 0, 0, 'enz4n'), w.face(5.2, L, 7.3, 9.5, .012, 'enz4r')); glz(w, .9, 4.6, .8, 14.5, .03, 2, 5, (.40, .52, .52), (.10, .10, .10), lit=.9, mirror=.24); continue
                C.front(b, w, 0, L, 21.4) if near else w.face(0, L, 0, 21.4, 0, 'enz4r', FAR); w.box(0, L, -2., 1.1, 0, .12, 'enz4m', bottom=False)      # south-west corner: pale piers on granite, a lantern
                if near: [w.box(u - .55, u + .55, 1.1, 13.6, 0, .24, 'enz4s', bottom=False) for u in (.6, L * .33, L * .67, L - .6)]; x, _, z = w.p(L * .67, 0, .5); b.box(x, 4., z, .34, .8, .34, 'lamphead' if 'lamphead' in kit.MAT else 'enz1w'); w.box(L * .67 - .05, L * .67 + .05, 4.8, 4.95, .2, .6, 'dark')
                continue
            if near and (main or mz > -392 or mx > -1672 or mx < -1883 or mz < -495): C.front(b, w, 0, L, H + .9, blank)              # to the streets: with its trims
            elif near: w.face(0, L, 0, 6.6, 0, 'cccream', None if blank or L < 5 else C.SHOP); w.box(0, L, 6.4, 7.3, 0, .22, 'cccream'); w.face(0, L, 7.3, H - .8, 0, 'ccbrick', None if blank or L < 5 else Pat(6., 6.1, .9, 5.1, .75, 5.05, .35, 0, 3, 2, room=0, lit=.35, cool=.3, blinds=.4, glass=(.42, .62, .60), mirror=.22, frame=(.20, .215, .20), fw=.10, cap=.3, capc=(.44, .40, .325))); w.box(0, L, H - .8, H + .9, 0, .4, 'cccream')
            else: w.face(0, L, 0, H + .9, 0, 'ccbrick', FAR)
        b.top(P, H, 'roofwhite'); near and b.parapet(P, H, .9, .35, 'cccream')
    # the department store: to South Temple as before; to Main Street brick, the iron front, brick
    M = [(-1760.4, -524.9), (-1760.4, -475.9), (-1758.4, -475.9), (-1758.4, -471.2), (-1670., -471.2), (-1670., -524.9)]; Mp = Pat(8., 8.4, 1.1, 6.9, 1.4, 7.2, .5, 0, 2, 3, room=0, lit=.4, **{**C.GR, 'cool': .3})
    for w in b.walls(M):
        if w.n[0] < -.9 or w.L < 5: continue
        if w.n[1] > .9: w.face(0, w.L, 0, 17.9, 0, 'cccream'); continue
        w.face(0, w.L, 0, 6.6, 0, 'cccream', C.SHOP); w.box(0, w.L, 6.4, 7.2, 0, .25, 'cccream'); w.face(0, w.L, 7.2, 16.6, 0, 'cccream', like(Mp, 8., 9.4)); w.box(0, w.L, 16.6, 17.9, 0, .5, 'cccream', always=True)
    b.top(M, 17.1, 'roofwhite'); near and b.parapet(M, 17.1, .8, .35, 'cccream'); b.extrude(rect(-1740, -494, -1705, -471.2), 17.1, 22.7, 'cccream', 'roofwhite'); b.extrude(rect(-1705, -494, -1683, -471.2), 17.1, 24.7, 'cccream', 'roofwhite'); b.extrude(rect(-1683, -500, -1670, -471.2), 17.1, 20.4, 'cccream', 'roofwhite')
    zcmi(b, b.wall((-1760.5, -476.), (-1760.5, -520.))); w = b.wall((-1760.4, -520.), (-1760.4, -524.9)); brickface(w, 0, w.L, 17.9, wins=[(1.9, 8.2, 1.7, 2.3, 2, 2), (1.9, 13., 1.7, 2.3, 2, 2)])
    if near: w.box(w.L - .75, w.L - .45, 8., 14.6, 0, .85, 'dark'); q = b.side(-1761.3, -520.75, -1760.4, -520.45, 'n'); vtext(q, "macy's", .72, 8.5, .62, 0, .03, 'enz1w', 'dark', 4.2); q = b.side(-1761.3, -520.75, -1760.4, -520.45, 's'); vtext(q, "macy's", .72, 8.5, .62, 0, .03, 'enz1w', 'dark', 4.2)
    w = b.wall((-1759.6, -471.2), (-1759.6, -476.)); brickface(w, 0, w.L, 17.4, wins=[(2.4, 8.2, 2.2, 2.4, 2, 2), (2.4, 13., 2.2, 2.4, 2, 2)]); w = b.wall((-1758.4, -471.2), (-1759.6, -471.2)); w.face(0, w.L, -2., 17.9, 0, 'enz4b')
    # the white building at the south end: smooth panels, tall fields of clear greenish glass, long white louvres under the edge
    q = (-1759.8, -409., -1732., -372.5); W = 'enz4w'; H = 21.6; [F(b.side(*q, d), W, -2., H) for d in 'nes']; w = b.side(*q, 'w'); L = w.L; b.top(rect(*q), H - .5, 'roofwhite'); near and b.parapet(rect(*q), H - .5, .5, .3, W); w.face(0, L, -2., H, 0, W); w.face(.6, L - .6, 18.4, 21., .02, 'enz4v')
    near and [w.box(.6, L - .6, y, y + .12, 0, .28, 'enz1w') for y in (18.4, 19.25, 20.1, 20.95)]; n = 3; m = L / n
    for k in range(n): glz(w, k * m + .8, (k + 1) * m - .8, 7.4, 16.8, .03, 5, 3, (.42, .62, .60), (.62, .64, .62), lit=.8, mirror=.26); glz(w, k * m + .8, (k + 1) * m - .8, .9, 5.6, .03, 5, 1, (.30, .38, .38), (.30, .31, .30), lit=.9)
    near and w.box(0, L, 5.9, 6.4, 0, .5, W)
    # roofs of glass
    WN = [(-1804.4, -444.8), (-1829.8, -446.7), (-1851.2, -450.1), (-1871.9, -454.)]; WS = [(-1805.1, -426.2), (-1829.8, -428.8), (-1853.6, -432.3), (-1875.4, -436.6)]; e = lambda p, q: (lambda l: ((p[0] - q[0]) / l, (p[1] - q[1]) / l))(math.dist(p, q)); V = _cc.vault if near else vaultfar
    V(b, [(-1799.6, -444.3)] + WN + [(-1876.6, -454.9)], [(-1799.6, -425.7)] + WS + [(-1879.6, -437.5)], [(((-1799.6, -444.3), (-1799.6, -425.7), (1, 0)), 1.3), (((-1876.6, -454.9), (-1879.8, -437.5), e((-1876, -446), (-1866, -444.4))), 1.3)])
    EN = [(-1752.5, -443.4), (-1723.4, -443.2), (-1703.9, -442.1), (-1681.7, -438.)]; ES = [(-1752.7, -426.1), (-1721., -424.4), (-1701., -422.6), (-1684.1, -420.5)]
    V(b, [(-1758.2, -443.4)] + EN + [(-1677.6, -437.4)], [(-1758.2, -426.1)] + ES + [(-1680., -419.9)], [(((-1758.2, -443.4), (-1758.2, -426.1), (-1, 0)), 1.3), (((-1677.6, -437.4), (-1680., -419.9), e((-1678.8, -428.6), (-1689., -430))), 1.3)])
    b.quad([(-1723.4, 20.4, -443.4), (-1721.8, 20.4, -466.3), (-1702., 20.4, -464.7), (-1703.9, 20.4, -442.1)], (0, 1, 0), 'ccbronze', Pat(1.75, 1.75, .04, 1.71, .04, 1.71, .03, 0, 1, 1, room=2, lit=1., **{**C.GR, 'mirror': .42}), [(0, 0), (0, 23), (20, 23), (20, 0)])
    bridge(b)
def vaultfar(b, N, S, ends):
    """The barrel of glass with four facets, the end windows as plain shapes."""
    G = Pat(1.75, 1.75, .04, 1.71, .04, 1.71, .03, 0, 1, 1, room=2, lit=1., **{**_cc.GR, 'mirror': .42, 'glass': (.30, .48, .56), 'cool': .1}, fw=.05); N, S = [N[0], N[len(N) // 2], N[-1]], [S[0], S[len(S) // 2], S[-1]]; prof = [(0, 20.6), (.22, 25.2), (.5, 26.6), (.78, 25.2), (1, 20.6)]; row = lambda k: [(N[k][0] + (S[k][0] - N[k][0]) * t, y, N[k][1] + (S[k][1] - N[k][1]) * t) for t, y in prof]
    for k in range(2):
        A, B_ = row(k), row(k + 1); l = math.dist(A[2], B_[2]); [b.quad([A[j], A[j + 1], B_[j + 1], B_[j]], (0, 1, 0), 'ccbronze', G, [(0, j * 5), (0, j * 5 + 5), (l, j * 5 + 5), (l, j * 5)]) for j in range(4)]
    for (n, s, out), deep in ends: w = b.wall(n, s); w = w if w.n[0] * out[0] + w.n[1] * out[1] > 0 else b.wall(s, n); L = w.L; w.poly([(.4, 0), (L - .4, 0), (L - .2, 19.), (L * .78, 25.4), (L / 2, 26.8), (L * .22, 25.4), (.2, 19.)], .6, 'ccbronze', (), G)
def bridge(b):
    """The glass bridge over Main Street and the green canopy of the western court, as in city_creek.py, with fewer facets."""
    GR = _cc.GR; near = not b.lod; xa, xb, za, zb = -1798.2, -1758.6, -439.7, -430.3; c = -1779.; bw = Pat(1.6, 1.75, .02, 1.58, .02, 1.73, .03, 0, 1, 1, fw=.03, room=2, lit=1., **{**GR, 'glass': (.52, .74, .70), 'mirror': .40, 'cool': .6}); n = 14 if near else 2; y = lambda x: 5.3 + .55 * (1 - ((x - c) / 20.) ** 2)
    for z, m, o in ((za, -1, -1), (zb, 1, 1)):
        for k in range(n):
            x0, x1 = xa + (xb - xa) * k / n, xa + (xb - xa) * (k + 1) / n; near and b.quad([(x0, y(x0) - .55, z - m * .6), (x1, y(x1) - .55, z - m * .6), (x1, y(x1), z), (x0, y(x0), z)], (0, -.4, m), 'ccbeam'); b.quad([(x0, y(x0), z), (x1, y(x1), z), (x1, y(x1) + 1.35, z), (x0, y(x0) + 1.35, z)], (0, 0, m), 'ccbeam')
        w = b.side(xa, za, xb, zb, 'n' if m < 0 else 's'); mid = w.L / 2; w.face(0, w.L, 6.6, 11.5, -.05, 'ccbronze', bw); near and w.box(0, w.L, 11.25, 11.5, -.1, .12, 'ccbronze', always=True); w.face(mid - 4.6, mid + 4.6, 6.9, 12.0, .9, 'ccbronze', bw)
        if near: w.box(mid - 4.7, mid + 4.7, 11.9, 12.2, -.2, 1.05, 'ccbronze', always=True, bottom=True); w.box(mid - 4.6, mid + 4.6, 6.7, 6.95, 0, .95, 'ccbronze', bottom=True)
        for s in (-1, 1): w.quad([(mid + s * 4.6, 6.9, 0), (mid + s * 4.6, 6.9, .9), (mid + s * 4.6, 12., .9), (mid + s * 4.6, 12., 0)], w.N(s, 0, 0), 'ccbronze')
        if near: w.y0 += 5.95; w.text('CITY  CREEK', mid, .1, .72, .02, .10, 'ccbronze'); w.y0 -= 5.95
    for k in range(n): x0, x1 = xa + (xb - xa) * k / n, xa + (xb - xa) * (k + 1) / n; b.quad([(x0, y(x0) - .55, za + .6), (x1, y(x1) - .55, za + .6), (x1, y(x1) - .55, zb - .6), (x0, y(x0) - .55, zb - .6)], (0, -1, 0), 'ccbeam')
    rf = Pat(1.6, 1.6, .03, 1.57, .03, 1.57, .03, 0, 1, 1, fw=.03, room=2, lit=1., **{**GR, 'mirror': .4}); [b.quad([(x0, h, za - g), (x1, h, za - g), (x1, h, zb + g), (x0, h, zb + g)], (0, 1, 0), 'ccbronze', rf, [(0, 0), (x1 - x0, 0), (x1 - x0, zb - za), (0, zb - za)]) for x0, x1, h, g in ((xa, xb, 11.5, 0), (c - 4.6 + .5, c + 4.6 + .5, 12.2, .9))]
    k = 4 if b.lod else 14; pt = lambda t, r: (-1897.5 + r * math.cos(t), -457.5 + r * math.sin(t))
    for i in range(k):
        t0, t1 = -1.05 + 2.15 * i / k, -1.05 + 2.15 * (i + 1) / k; p0, p1, q0, q1 = pt(t0, 16.2), pt(t1, 16.2), pt(t0, 20.5), pt(t1, 20.5); [b.quad([(p0[0], h + .3, p0[1]), (p1[0], h + .3, p1[1]), (q1[0], h, q1[1]), (q0[0], h, q0[1])], (0, s, 0), 'ccgreen') for h, s in (((10.6, 1), (10.4, -1)) if near else ((10.6, 1),))]; near and b.quad([(p0[0], 10.6, p0[1]), (p1[0], 10.6, p1[1]), (p1[0], 11.0, p1[1]), (p0[0], 11.0, p0[1])], (-math.cos(t0), 0, -math.sin(t0)), 'ccbronze')
        if i % 3 == 1 and near: r = pt(t0, 17.4); b.lathe(r[0], r[1], [(.22, 0), (.22, 10.5)], 'ccbronze', 8)
# ---------------------------------------------------------------- Tenth Ward Square: chapel and meeting house as in east_houses.py; the annexe on 400 South with its windows, wall gables and the two white porch hoods.
# Seen: film IsA4qHy9Gss 3703.5 to 3706 s (west and north sides); "Tenth Ward Meeting House.JPG" (Geographer, public domain), "Tenth Ward Meeting House (36686740171).jpg", "LDS Tenth Ward Chapel (36686741111).jpg", "Tenth Ward Chapel (36686740571).jpg" (Ben P L, CC BY-SA 2.0).
# Not seen: the annexe's east end and court side, plain; the lower west wall behind the shrubs. Estimates: the exact places of the windows, read between the branches.
def tenth2(b):
    _eh.tenth(b); M, near = 'enhtsal', not b.lod; b.small = .45; n = b.side(98.7, 413.9, 119.4, 426.4, 'n'); we = b.side(98.7, 413.9, 110.8, 429.2, 'w'); u = lambda x: 119.4 - x; WN = [(104.4, 33.9, 1.5, 2.1), (100.9, 33.9, 1.5, 2.1), (111.6, 33.8, 1.5, 2.1), (117.4, 33.8, 1.6, 2.2)]; UP = [(102.6, 37.1, 1., 1.6), (106.6, 37.1, 1., 1.6)]; DO = (111.7, 114.6, 117.5)
    fr = (.62, .62, .58); gl = (.22, .28, .33)
    def wi(w, c, y, a, h, o=.03):
        glz(w, c - a / 2, c + a / 2, y, y + h, o + .02, 1, 2, gl, fr, fw=.09, lit=.4, mirror=.22); near and (w.box(c - a / 2 - .1, c + a / 2 + .1, y - .14, y, 0, o + .1, 'enhw', bottom=False), w.face(c - a / 2 - .1, c + a / 2 + .1, y + h, y + h + .22, o, 'enhgs'))
    [wi(n, u(x), y, a, h) for x, y, a, h in WN + UP]; [wi(we, z, y, a, h) for z, y, a, h in ((2.6, 33.8, 1.4, 2.1), (10.6, 33.8, 1.4, 2.1))]
    # wall gables with an upper window, white boards along the edge; one on the west side, three on the north
    for w, c, ev in [(n, u(x), 38.7) for x in DO] + [(we, 6.6, 38.2)]:
        p = [(c - 1.15, ev - .6), (c + 1.15, ev - .6), (c + 1.15, ev + .35), (c, ev + 1.35), (c - 1.15, ev + .35)]; w.poly(p, .06, M); wi(w, c, ev - 1.6, .95, 1.75, .07)
        for s in (-1, 1): a, t, e = (c + s * 1.4, ev + .22), (c, ev + 1.5), .35; near and w.quad([(a[0], a[1] - .25, e), (t[0], t[1] - .25, e), (*t, e), (*a, e)], w.N(), 'enhw'); w.quad([(*a, e), (*t, e), (*t, -1.9), (*a, -1.9)], w.N(s * 1.28, 1.4, 0), 'enhrp')
    # white copings and the chimney of the end gable
    c = u(104.75)
    for s in (-1, 1): a, t = (c + s * 6.2, 38.25), (c, 42.2); near and n.quad([(a[0], a[1] - .3, .36), (t[0], t[1] - .3, .36), (t[0], t[1] + .08, .36), (a[0], a[1] + .08, .36)], n.N(), 'enhw')
    b.box(104.75, 40.5, 415., .95, 3.1, .8, M, 'enhw')
    # two doors under white segment hoods on brackets, steps and black rails
    for x in (108.6, 114.4):
        c = u(x); y = 33.35; n.face(c - .55, c + .55, y, y + 2.15, .04, 'dark', G1(.55, 2.15, 1, 3, (.62, .60, .55), fw=.12, glass=(.25, .27, .28), lit=.6), 2, 1); n.box(c - 1.3, c + 1.3, 31., y, 0, 1.5, 'enhgs', bottom=False, always=True)
        if not near: n.quad([(c - 1.4, y + 2.5, 1.3), (c + 1.4, y + 2.5, 1.3), (c + 1.4, y + 3.2, 0), (c - 1.4, y + 3.2, 0)], n.N(0, 1, .5), 'enhw'); continue
        R = [(c - 1.45 + 2.9 * k / 6, y + 2.45 + .62 * math.sin(math.pi * k / 6)) for k in range(7)]
        for (a0, b0), (a1, b1) in zip(R, R[1:]): n.quad([(a0, b0, 1.35), (a1, b1, 1.35), (a1, b1, 0), (a0, b0, 0)], n.N(-(b1 - b0), a1 - a0, 0), 'enhrp'); n.quad([(a0, b0 - .22, 1.35), (a1, b1 - .22, 1.35), (a1, b1, 1.35), (a0, b0, 1.35)], n.N(), 'enhw'); n.quad([(a0, b0 - .22, 0), (a1, b1 - .22, 0), (a1, b1 - .22, 1.35), (a0, b0 - .22, 1.35)], n.N(b1 - b0, a0 - a1, 0), 'enhw')
        n.poly([R[0], R[-1]] + R[-2:0:-1], 1.28, 'enhw'); [n.prism(c + s * 1.3, .1, [(0, y + 1.5), (1.15, y + 2.25), (1.15, y + 2.42), (0, y + 2.42)], 'enhw') for s in (-1, 1)]
        [n.box(c + 1.3 + .3 * k, c + 1.6 + .3 * k, 31., y - .2 * (k + 1), .1, 1.4, 'enhgs', bottom=False) for k in range(3)]
        for p, q in (((c - 1.28, 1.45), (c + 1.28, 1.45)), ((c - 1.28, .1), (c - 1.28, 1.45))): rl(b, (lambda t: (t[0], t[2]))(n.p(p[0], 0, p[1])), (lambda t: (t[0], t[2]))(n.p(q[0], 0, q[1])), y, .9, 'dark', .3, .03)
        b.bar(n.p(c + 1.28, y + .9, 1.42), n.p(c + 2.3, y + .25, 1.42), .025, 'dark', 3)
# ---------------------------------------------------------------- Cluff Apartments (The Hillside), 1270 East 200 South: the front as in east_houses.py; the sides to 1300 East and to the south.
# Seen: film 36YPDxrLuyg 215.5 to 219 s (east and south sides). A fir hides the southern third of the east side: only its ground-floor window shows, the rest there is plain. Not seen: the west side; the middle of the court.
en('z6y', '#cdbf9c', .85, 'plaster', 3., grime=.3); en('z6t', '#6f5a45', .8, 'wood', 1.6); en('z6a', '#7d8486', .7)
def cluff2(b):
    _eh.cluff(b); B, C, near = 'enhcluff', 'enhcr', not b.lod; b.small = .45; Y = [108.35, 111.7, 114.8]; e = b.side(1307.3, -66.1, 1337.6, -51.6, 'e'); s = b.side(1330.6, -55.2, 1337.6, -51.6, 's'); L = e.L; gl = (.20, .24, .27); fr = (.55, .53, .47)
    def wi(w, u, y, a, h, px, lint_=True): glz(w, u - a / 2, u + a / 2, y, y + h, .02, px, 2 if h > 1.2 else 1, gl, fr, fw=.06, lit=.4, mirror=.2); near and (w.box(u - a / 2 - .15, u + a / 2 + .15, y - .16, y, 0, .1, C, bottom=False), lint_ and w.face(u - a / 2 - .15, u + a / 2 + .15, y + h, y + h + .32, .04, C))
    for y in Y: wi(e, L - 1.35, y + .75, 1., 1.7, 1); wi(e, L - 3.2, y + 1.4, .8, 1.0, 1); wi(e, L - 5.3, y + .75, 1.5, 1.7, 2)
    wi(e, L - 9.4, Y[0] + .75, 1., 1.7, 1); e.box(1.3, L + .3, 117.45, 118.0, 0, .12, C, always=True); e.box(1.0, L + .35, 118., 118.45, -.3, .62, C, always=True); near and e.box(.12, .26, 104.5, 118., 0, .14, C, bottom=False)
    for y in Y: wi(s, 2.9, y + 1.25, .8, .8, 1, False)
    if near: s.face(2.5, 3.3, 117.1, 117.4, .03, 'enz6a'); [e.box(u - .32, u + .32, Y[k] + .75, Y[k] + 1.2, .02, .4, 'enhw') for u, k in ((L - 1.5, 0), (L - 5.6, 0), (L - 5.6, 2))]
    # the court at the back: cream walls, galleries and an open timber stair, a grey awning over the top landing
    w = b.wall((1330.6, -55.2), (1313.4, -55.2)); W = w.L; w.face(0, W, 103., 117.9, .03, 'enz6y'); q = b.wall((1329.2, -52.2), (1325.8, -52.2)); q.face(0, q.L, 103., 115.9, .03, 'enz6y'); h = b.side(1325.8, -55.2, 1329.2, -52.2, 'e'); h.face(0, h.L, 103., 115.9, .03, 'enz6y')
    if near:
        [glz(q, .5, 1.6, y + .9, y + 2.2, .05, 1, 2, gl, fr, lit=.4) for y in Y]; z0, z1 = -52.1, -50.4
        for k, y in enumerate(Y): b.box(1328., y - .2, (z0 + z1) / 2, 4.6, .2, z1 - z0, 'enz6t', bottom=True); rl(b, (1325.7, z1), (1330.3, z1), y, .95, 'enz6t', .35, .05); k and [b.bar((1326.2, Y[k - 1], z), (1329.6, y - .1, z), .09, 'enz6t', 4) for z in (z1 + .1, z1 + 1.)]
        [b.box(x, 103., z1, .16, 118.2 - 103. - .9, .16, 'enz6t') for x in (1325.8, 1330.2)]; skin(b, [(1325.6, 116.9, z1 + .5), (1330.4, 116.9, z1 + .5), (1330.4, 117.8, z0), (1325.6, 117.8, z0)], 'enz6a')
# ---------------------------------------------------------------- City Creek Landing, 50 and 66 South Main (ways 172543249, 172543246): bulk, storeys and the H&M front as in main_street.py; the brick lighter, the ground floors with tan piers, green glass doors in tan-gold frames and the glass canopies new.
# Seen: film IsA4qHy9Gss 1280 to 1313 s and, for the H&M front and the plate, the notes of ojQ8RSFur_M in docs/observed_downtown.md. Not seen: the backs, plain. Estimates: where each canopy begins and ends, read between the trees.
en('z5n', '#d6a682', .88, 'brick', 1.2, grime=.25, alt=lin('#c49470'), var=.35, course=.1, block=.42); en('z5s', '#dcb488', .88, 'brick', 1.2, grime=.25, alt=lin('#cba377'), var=.35, course=.1, block=.42); en('z5p', '#ac9073', .85, 'concrete', 3., course=1.5, block=9., joint=.012, js=.25, grime=.25)
en('z5g', '#a3bfb4', .2); en('z5u', '#93b0a4', .3); en('z5o', '#4d4a38', .5, 'metal', 2.); en('z5b', '#1c1d1e', .5, 'metal', 2.); en('z5t', '#a98650', .5)
GOLD = dict(frame=(.30, .205, .09), glass=(.24, .42, .36), mirror=.2, lit=.75, cool=.35, blinds=0.)
def canopy(w, u0, u1, y, d, m, slats_=False):
    """A glass canopy that rises to the street: green panes on dark ribs, a front beam, curved brackets; slats_: the deep black ones, with steel slats below the glass."""
    b = w.s; at = len(b.P); r = .8; q = lambda u, t, e=0.: (u, y + r * t + e, .05 + (d - .05) * t); n = max(2, round((u1 - u0) / 1.5)); L = u1 - u0
    w.quad([q(u0, 1), q(u1, 1), q(u1, 0), q(u0, 0)], w.N(0, d, -r), 'enz5g'); w.quad([q(u1, 1, -.05), q(u0, 1, -.05), q(u0, 0, -.05), q(u1, 0, -.05)], w.N(0, -d, r), 'enz5u'); w.quad([(u0, y + r - .16, d), (u1, y + r - .16, d), (u1, y + r + .06, d), (u0, y + r + .06, d)], w.N(), m)
    if not b.lod:
        for i in range(n + 1): u = u0 + L * i / n; [w.quad([(u + s * .05, y - .14, .05), (u + s * .05, y + r - .14, d), (u + s * .05, y + r + .05, d), (u + s * .05, y + .05, .05)][::s], w.N(s, 0, 0), m) for s in (-1, 1)]; w.quad([(u - .05, y + r - .14, d), (u + .05, y + r - .14, d), (u + .05, y - .14, .05), (u - .05, y - .14, .05)], w.N(0, -d, r), m); w.quad([(u - .05, y + r + .05, d), (u + .05, y + r + .05, d), (u + .05, y + .05, .05), (u - .05, y + .05, .05)], w.N(0, d, -r), m)
        for t in ((.14, .28, .42, .56, .70, .84) if slats_ else (.5,)): _, v, o = q(0, t); w.quad([(u0, v - .13, o), (u1, v - .13, o), (u1, v + .03, o), (u0, v + .03, o)], w.N(), m)
        k = max(1, round(L / 5.5))
        for i in range(k + 1): u = u0 + .25 + (L - .5) * i / k; w.prism(u, .14, [(.05, y - 1.5), (.2, y - 1.5), (.35, y - .7), (.8, y - .1), (d * .7, y + r * .7 - .14), (.05, y - .1)], m)
    b.free.append((at, len(b.P)))
def shopfront(w, us, g, B, top=10.2, y1=8.6, plate=None):
    """Tan piers through two storeys; between them green glass doors in tan-gold frames, a tan panel, dark windows above."""
    P = 'enz5p'; far = w.s.lod; O = _ms.OL; W = g - 1.9
    for u in us:
        glz(w, u - W / 2, u + W / 2, .1, 4.3, .03, 4, 1, GOLD['glass'], GOLD['frame'], lit=.75, mirror=.2, fw=.09); glz(w, u - W / 2, u + W / 2, 5.5, y1, .03, 3, 1, (.17, .23, .24), (.13, .125, .085), lit=.5, mirror=.26, fw=.09)
        if not far: w.box(u - W / 2, u + W / 2, 3.1, 3.24, 0, .1, 'enz5t', sides=False); w.box(u - W / 2, u + W / 2, 4.3, 5.5, 0, .12, P, sides=False); w.box(u - W / 2, u + W / 2, y1, y1 + .4, 0, .14, 's8cb')
    for k in range(len(us) + 1): u = us[0] - g / 2 + g * k; a, c = max(0, u - .95), min(w.L, u + .95); w.box(a, c, -1.5, top, 0, .4, P, bottom=False, always=True) if not far else w.face(a, c, -1.5, top, .05, P); far or w.box(a - .04, c + .04, -1.5, 1.2, 0, .5, 's8cg', bottom=False)
def landing_n2(b):
    one, E, N, C, CW, trims, hm = _ms.one, _ms.E, _ms.N, 's8cb', _ms.CW, _ms.trims, 's7wht'; far = b.lod; X0, X1 = -1819.1, -1799.3; Z0, ZA, Z1 = -525.2, -507.2, -461.8; B = 'enz5n'; _ms.row(b, 1, X1, [(Z0, ZA, [(0, 19.8, 19.6)], B), (ZA, Z1, [(0, .4, 30.9), (.4, 19.8, 30.2)], B)])
    b.box(-1804.5, 30.2, -489.5, 9., 3.2, 9., B, 'roofwhite'); e = E(b, Z0, ZA, X1); L = e.L; e.face(0, L, -1., 19.6, 0, B); f = E(b, ZA, Z1, X1); M = f.L; f.face(0, M, -1.5, 30.9, 0, B)
    # H&M as before
    e.box(.6, 11.6, -.8, 9.4, 0, .35, hm, always=True, bottom=False); q = E(b, Z0, ZA, X1 + .35); [one(q, a, c, y, t, .02, hm, 3, p, _ms.CL) for y, t, p in ((.4, 4.2, 1), (5.2, 8.9, 2)) for a, c in ((1.2, 4.4), (4.9, 7.3), (7.8, 11.))]; one(e, 13., 16.6, .3, 7.6, .03, 's8col', 2, 3, _ms.OL); e.box(12.8, 16.8, 7.6, 8.1, 0, .12, C, always=True)
    [one(e, u - 1.5, u + 1.5, y, y + 2.6, .03, C, 3, 2, CW) for u in (3., 9., 15.) for y in (11.4, 15.)]
    if far: q.face(4.6, 7.6, 6.2, 8., .05, 's8hmr')
    else: q.text('H&M', 6.1, 6.0, 1.9, .06, .2, 's8hmr', 'Arial', 'bold'); t = N(b, X1 + .35, X1 + 1.35, ZA - 11.6); t.box(0, 1., 3.6, 4.4, -.1, 0, hm); t.text('H&M', .5, 3.75, .42, 0, .03, 's8hmr', 'Arial', 'bold')
    g = M / 9; us = [g * (k + .5) for k in range(9)]; shopfront(f, us, g, B)
    trims(e, [(10.2, 10.7, .3, C), (19.0, 19.65, .45, C)]); trims(f, [(10.2, 10.7, .45, C), (14.2, 14.4, .12, C), (26.4, 26.8, .3, C), (30.2, 30.95, .75, C)])
    for y in (11.3, 14.7, 18.0, 21.2, 24.1, 27.2): f.face(0, M, y - .1, y + 2.1, .02, B, Pat(g, 2.2, .75, g - .75, .1, 2.1, .16, 0, 4, 2, **CW), 9, 1)
    if not far: [f.box(max(0, g * k - .4), min(M, g * k + .4), 10.7, 26.4, 0, .16, B, bottom=False) for k in range(10)]; [f.box(u - .1, u + .1, 11.2, 26.3, .02, .1, B, bottom=False) for u in us]; [f.box(u - .12, u + .12, 6.4, 7.3, .4, .62, 's7lmp') for u in [g * k for k in range(1, 9)]]
    canopy(f, 10.6, 34.6, 4.9, 2.6, 'enz5b', True); canopy(f, 36., 44.6, 4.7, 1.9, 'enz5o'); canopy(f, .8, 9.4, 4.7, 1.9, 'enz5o'); f.box(34.9, 36., 4.2, 5.8, .4, 1.5, 's8drk')
def landing_s2(b):
    E, C, CW, trims = _ms.E, 's8cb', _ms.CW, _ms.trims; far = b.lod; X1 = -1798.4; Z0, ZA, Z1 = -410.5, -388.6, -385.1; B = 'enz5s'; _ms.row(b, 1, X1, [(Z0, -397., [(0, .4, 34.0), (.4, 20.1, 32.5), (20.1, 31.5, 19.6)], B), (-397., ZA, [(0, 12.5, 35.4), (12.5, 20.1, 34.6), (20.1, 25.5, 35.4), (25.5, 31.5, 19.)], B), (ZA, Z1, [(1.9, 12., 15.2)], B)])
    e = E(b, Z0, ZA, X1); L = e.L; e.face(0, L, -1.5, 34., 0, B); e.face(0, 8.4, 34., 35.4, 0, B); q = E(b, ZA, Z1, X1 - 1.9); q.face(0, q.L, -1.5, 15.2, 0, B); g = L / 5; us = [g * (k + .5) for k in range(5)]; shopfront(e, us, g, B); trims(e, [(10.2, 10.7, .45, C), (28.9, 29.4, .3, C), (33.2, 34.05, .8, C)])
    for y in (11.7, 15.2, 18.7, 22.2, 25.7, 29.9): e.face(0, L, y - .1, y + 2.2, .02, B, Pat(g, 2.3, .85, g - .85, .1, 2.2, .16, 0, 2, 2, **CW), 5, 1)
    if not far: [e.box(max(0, g * k - .45), min(L, g * k + .45), 10.7, 28.9, 0, .16, B, bottom=False) for k in range(6)]; [e.box(u - .3, u + .3, 11.6, 32.4, .02, .1, B, bottom=False) for u in us]; e.box(.14, .84, 1.75, 2.75, .4, .45, 'enz5b'); ftext(e, '66', .49, 2.2, .36, .46, 'enz1l', 'Arial', 'bold'); ftext(e, 'MAIN', .49, 1.92, .17, .46, 'enz1l', 'Arial', 'bold')
    canopy(e, 9.2, 21.4, 5.1, 2.4, 'enz5b', True); canopy(e, 1.2, 8.2, 4.7, 1.9, 'enz5o')
LANDMARKS = [
    dict(id='tower_222', name='222 South Main', at=(-1821., -18.), ground=1307.6, fn=tower222, flood=(.9, .95, 1.), refs=[(-1795, -18, 1307.6)], outline=[rect(-1842, -41, -1801, 7)]),
    dict(id='one_utah', name='One Utah Center', at=(-1732., -34.), ground=1308.9, fn=lim(oneutah2, 370), flood=(1., .78, .55), refs=[(-1762, -34, 1308.9)], outline=[rect(-1757, -46, -1708, -1), rect(-1750, -68, -1715, -46)]),
    dict(id='masonic_temple', name='Salt Lake Masonic Temple', at=(-195., -521.), ground=1341.2, fn=lim(masonic2, 245), flood=(1., .84, .6), refs=[(-195, -492, 1340.)], outline=[rect(-222, -537, -168, -504), rect(-211, -549, -176, -537)]),
    dict(id='city_creek', name='City Creek Center', at=(-1779., -440.), ground=1317.4, fn=lim(creek2, 300), skip=[425356648, 425356649, 1027556068, 1027556069, 1433958840, 1433958841, 1382419016, 415547803], clear=[rect(-1798.4, -441, -1759.4, -428)], flood=(1., .84, .6), refs=[(-1779, -412, 1316.5)], outline=[rect(-1870, -462, -1801, -412), rect(-1880, -425, -1868, -400), rect(-1886, -495, -1872, -475), rect(-1757, -520, -1672, -400), rect(-1759, -408, -1733, -373)]),
    _en_L('tenth_ward', 'Tenth Ward Square', (113., 436.), 32.6, lim(tenth2, 230), [(133, 436, 33.0), (113, 463, 32.4), (113, 410, 32.8), (95, 425, 32.2)], [291856073], [rect(98.4, 413.4, 119.8, 430.), rect(98.4, 429., 133.6, 459.5), rect(95.6, 438.6, 107., 448.8)]),
    _en_L('cluff_apartments', 'Cluff Apartments (The Hillside)', (1322.4, -59.), 107.2, lim(cluff2, 235), [(1322, -71, 107.0), (1341, -60, 107.9), (1303, -50, 105.7)], [133337028], [rect(1306.8, -68.6, 1338.2, -51.2)]),
    _ms.LM('city_creek_landing_n', 'City Creek Landing, 50 South Main', (-1809., -493.), 1318.3, landing_n2, 255, [(-1796., -516.), (-1796., -485.), (-1822., -485.)], 172543249),
    _ms.LM('city_creek_landing_s', 'City Creek Landing, 66 South Main', (-1813., -398.), 1316.0, landing_s2, 240, [(-1795., -400.), (-1821., -390.)], 172543246)]
