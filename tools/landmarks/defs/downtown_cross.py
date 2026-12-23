# The cross streets of downtown between West Temple and 200 East: docs/observed_downtown.md, sections 3 to 6 (200 South, 100 South, 300 South, 400 South; the sources of the last two stand above their parts).
# Heights and outlines: 2023 lidar with OpenStreetMap. Looks: film watched in the player only (IsA4qHy9Gss of 16 December 2026: 200 South 2656 to 2760 s, 100 South 1739 to 1816 s).
# Looked at on Wikimedia Commons: "Capitol Theatre - Salt Lake City, Utah - 13 April 2025.jpg" (Beneathtimp, CC0); "Orpheum Theatre, Salt Lake City.jpg" (Marinainusa, CC BY-SA 4.0); "Stratford Hotel Salt Lake City Utah.jpg" (Paul Sableman, CC BY 2.0);
# "Kimpton Hotel Monaco Salt Lake City, south side 2024-09-01.jpg" (Xnatedawgx, CC BY-SA 4.0); "Slc marriott city creek.jpg" and "Slc regent building.jpg" (Ricardo630, CC BY-SA 3.0); "Salt Lake City, Utah (2021) - 082.jpg" (Another Believer, CC BY-SA 4.0);
# "Harmons grocery store at City Creek Center.JPG" (Rockford1963, CC BY-SA 3.0).
# Colours are set darker and greyer than the film shows them. Faces nobody has seen are plain walls on purpose; the report lists them. Wall paintings are calm fields in the seen tones, never the picture. Y is metres above 1291 m.
from south_temple import *
from south_temple import _en
del LANDMARKS
en = _en
en('x1k', '#17181a', .8); en('x1w', '#9b9a94', .7, 'concrete', 3., grime=.3); en('x1g', '#77766f', .85, 'concrete', 3., grime=.4); en('x1b', '#4a413d', .7, 'none', 3., course=.6, block=1.2, joint=.012, js=.4, grime=.3); en('x1p', '#83776b', .75, 'none', 3., grime=.2); en('x1l', '#5f4d42', .8); en('x1d', '#3a3431', .7, 'none', 4., course=1.5, block=3., joint=.015, js=.4, grime=.3); en('x1c', '#a0988a', .7, 'plaster', 3., grime=.35); en('x1h', '#696a69', .85, 'none', 3., course=.3, block=.6, joint=.006, js=.3, grime=.3); en('x1o', '#4a4334', .7); en('x1t', '#66797a', .6); en('x1u', '#2c6f9e', .6); en('x1n', '#7a4f1d', .5); en('x1r', '#7b2620', .6); en('x1m', '#6f6259', .9, 'none', 3., course=.15, block=.4, joint=.01, js=.3, grime=.4); en('x1s', '#1d5f9a', .6); en('x1i', '#c9c5ba', .6)
BG = (.34, .55, .78); GG = (.16, .30, .26)
def clad(b, q, low, T, m, R=None, dirs='nesw', roof='roofwhite'):
    """Four walls and a roof with a low parapet."""
    body(b, q, low, T, m, dirs); flat(b, rect(*q), T if R is None else R, T, m, roof, .3)
def lattice(w, u0, u1, v0, v1, du, k, o, t, m):
    """Thin crossing lines over a field, cut at its edges."""
    if w.s.lod: return
    n = int((u1 - u0 + (v1 - v0) / k) / du) + 2
    for s in (1, -1):
        for i in range(n):
            a = u0 - (v1 - v0) / k + i * du; P = []
            for v in (v0, v1): P.append([a + (v - v0) / k if s > 0 else a + (v1 - v) / k, v])
            (ua, va), (uc, vc) = sorted(P); g = (vc - va) / (uc - ua)
            if uc <= u0 or ua >= u1: continue
            if ua < u0: va += g * (u0 - ua); ua = u0
            if uc > u1: vc -= g * (uc - u1); uc = u1
            uc - ua > .05 and w.quad([(ua, va - t, o), (uc, vc - t, o), (uc, vc + t, o), (ua, va + t, o)], w.N(), m)
def soffit(w, a, c, y, o, m): w.s.lod or w.quad([(a, y, o), (c, y, o), (c, y, 0), (a, y, 0)], (0, -1, 0), m)
def decks(w, a, c, ys, h, top, m, cs=(), cw_=.6, d=1.4, dk='x1k'):
    """Open parking decks: parapets of height h at the levels ys, dark gaps between them, columns flush with the parapets."""
    dk = 'en' + dk; soffit(w, a, c, top, -d, m); w.face(a, c, ys[0], top, -d if not w.s.lod else -.05, dk)
    for y in ys: w.box(a, c, y, y + h, -d, 0, m, sides=False) if not w.s.lod else w.face(a, c, y, y + h, 0, m)
    for u in sorted({a + cw_ / 2, c - cw_ / 2, *cs}): w.box(u - cw_ / 2, u + cw_ / 2, ys[0], top, -d, -.01, m, bottom=False) if not w.s.lod else (u in cs and w.face(u - cw_ / 2, u + cw_ / 2, ys[0], top, 0, m))
def fields(w, L, o=.012): [w.poly(ccw3(r), o + .002 * k, m) for k, (r, m) in enumerate(L)]
# ---------------------------------------------------------------- 175 South West Temple (way 33192485): shops, four parking decks with curved upright fins, a blue glass box above. South and west fronts from the corner; north and east: only the south-east end seen, plain.
def wt175(b):
    b.m = W = 'enx1w'; b.small = .4; low = 14.6; q = (-2001.4, -184.3, -1961.3, -109.3); x0, z0, x1, z1 = q; D0, D1, T = 22.2, 33., 41.4; s, w = b.side(*q, 's'), b.side(*q, 'w')
    clad(b, q, 21., T, 'enx1g', 41., 'ne'); [F(b.side(*q, d), 'enx1b', low, 21.) for d in 'ne']; ys = [D0 + 2.7 * k for k in range(4)]
    for X, e in ((s, 1), (w, 0)):
        L = X.L; X.face(0, L, low, D0, 0, 'enx1b'); n = round(L / 6.6); p = L / n
        for k in range(n): X.face(p * k + 1., p * (k + 1) - 1., 17.4, 20.3, .03, 'dark', G1(p - 2., 2.9, 4, 1, (.45, .46, .46), lit=.3, glass=GG), 1, 1); b.lod or X.box(p * k + .7, p * (k + 1) - .7, 20.35, 20.55, 0, .9, 'enx1w')
        decks(X, 0, L, ys, 1.25, D1, 'enx1g', [L * j / 5 for j in range(1, 5)] if not b.lod else [])
        nn_ = max(5, round(L / 4.4)); [X.prism(L * (j + .6) / nn_, .22, [(0, D0 + .4), (.25, D0 + .2), (.75, D0 + 3.4), (.35, D0 + 6.6), (.95, D1 - .2), (0, D1)], W) for j in range(nn_)]
        X.box(0, L, D1 - .1, D1 + .6, 0, .35, W, always=True); X.face(.0, L, D1 + .6, T - .9, .25, 'dark', G1(1.55, 1.4, 1, 1, (.5, .55, .58), fw=.05, lit=.1, blinds=.1, glass=BG, mirror=.45), round(L / 1.55), 5); X.box(0, L, T - .9, T, 0, .45, W, always=True)
        for u in ((0, .9), (L - .9, L)): X.box(*u, 21., T - .9, 0, .4, W, always=True)
# ---------------------------------------------------------------- Jessie Eccles Quinney Ballet Centre (way 380829863). South and west fronts seen; north: plain.
def ballet(b):
    b.m = P = 'enx1p'; W = 'enx1w'; b.small = .4; low, g = 14.8, 17.; q = (-1950.3, -159.7, -1928.8, -108.05); x0, z0, x1, z1 = q; zf = -121.; s, w = b.side(*q, 's'), b.side(x0, z0, x1, z1, 'w'); L, D = s.L, w.L; U = D - (z1 - zf)
    b.top(rect(x0, zf, x1, z1), 36.5, 'roofwhite'); b.top(rect(x0, z0, x1, zf), 40.7, 'roofwhite'); F(b.side(x0, z0, x1, zf, 'n'), 'enx1g', low, 40.7); F(b.side(*q, 'e'), 'enx1g', 30., 36.5); b.side(x0, z0, x1, zf, 'e').face(0, zf - z0, 33., 40.7, 0, 'enx1g'); v = b.side(x0, z0, x1, zf, 's'); v.face(0, L, 36.5, 40.7, 0, W)
    # panel skin with the lattice, its long slot, the glass storey under the white slab
    k0, k1, gt = 24.2, 33.1, 35.6; w.face(0, U, low, 40.7, 0, 'enx1g'); X_ = [(s, 0, L), (w, U, D)]
    for X, a, c in X_:
        lo = 32. if X is w else k1; X.poly([(a, k0), (c, k0), (c, k1), (c - 3.2, k1), (c - 4.6, lo), (a, lo)] if X is w else [(a, k0), (c, k0), (c, k1), (a, k1)], 0, P); lattice(X, a, c, k0, lo, 1.45, 1.15, .015, .025, 'enx1l')
        X.face(a, c, lo, gt, -.35 if not b.lod else -.02, 'dark', G1((c - a) / round((c - a) / 1.6), gt - lo, 1, 1, (.4, .43, .42), lit=.4, glass=GG), round((c - a) / 1.6), 1)
        for t in range(5 if X is s else 3): u = a + .4 + (c - a - .8) * t / (4 if X is s else 2); b.lod or X.box(u - .35, u + .35, lo, gt, -.35, .1, W, bottom=False)
    s.face(2.2, 14.5, 29.6, 30.1, .02, 'enx1k')
    r = (x0 - .7, zf, x1 - .1, z1 + .9); [F(b.side(*r, d), W, gt, 36.5) for d in 'sw']; b.top(rect(*r), 36.52, W); b.lod or b.top(rect(*r), gt, W, down=True)
    # open ground storey behind white square columns, the flat white beam with the name
    for X, a, c in X_:
        i, j = (a + (1.6 if X is s and not b.lod else 0), c) if X is s else (a, c - (1.6 if not b.lod else 0)); o = -1.6 if not b.lod else 0.; X.face(i, j, low, 21.3, o, 'dark', G1((j - i) / round((j - i) / 2.6), 4.3, 1, 2, DK, lit=.5, glass=(.12, .13, .14)), round((j - i) / 2.6), 1); X.face(i, j, 21.3, k0, o, 'dark', G1((j - i) / round((j - i) / 2.6), 2.8, 1, 1, DK, lit=.4, glass=(.12, .13, .14)), round((j - i) / 2.6), 1)
        n = 5 if X is s else 3; [X.box(u - .42, u + .42, low, k0, -.9, -.06, W, bottom=False, always=True) for u in (a + .45 + (c - a - .9) * t / (n - 1) for t in range(n))]
        X.box(a, c, 21.2, 21.75, -1.6, .9, W, always=True)
    if not b.lod: b.top(rect(x0, zf, x1, z1), k0, 'enx1k', down=True); ftext(s, 'JESSIE ECCLES QUINNEY BALLET CENTRE', 14.3, 21.36, .26, .92, 'enx1k', 'Arial', 'bold', .05); X = b.side(x0, z0, x1 , z1, 'e'); X.face(0, 1.8, low, k0, -.02, W)
# ---------------------------------------------------------------- Janet Quinney Lawson Capitol Theatre (way 33302582): the south front after the photograph of April 2025, the lit board on the west side of the canopy from the film. Auditorium and stage house: lidar only, plain.
def capitol(b):
    b.m = C = 'enx1c'; H = 'enx1h'; M = 'enx1m'; O_ = 'enx1o'; b.small = .3; g = 17.45; low = 15.3; Y = lambda v: g + v; q = (-1928.8, -121., -1902.2, -108.1); x0, z0, x1, z1 = q; s = b.side(*q, 's'); L = s.L; T = 33.7; fr = 'enx1c'
    flat(b, rect(*q), 33.1, T, C, 'roof', .4); F(b.side(*q, 'e'), M, low, T); F(b.side(*q, 'w'), M, 30., T)
    A = (-1929., -166., -1901., -121.); xm = -1915.
    for d in 'ew': F(b.side(*A, d), M, low, 37.2)
    for d in 'sn': X = b.side(*A, d); gable_(b, X, 14., 14., 33. if d == 's' else low, 37.2, 39.9, M, None)
    roof_(b, *A, 37.2, 39.9, 'z', xm, 'enqsh' if False else 'roof', 0.); clad(b, (-1931., -190., -1908.1, -166.), low, 43.3, M, 42.9, roof='roof')
    # arcade, portal
    k = dict(lit=.4, blinds=.1); UA = (2.35, 7.3, 19.3, 24.25); hs = [op(u, Y(.35 if e else .05), a, 6.0 - (.35 if e else .05), C, 3, (.52,), KF, .45, .1, None, 1, **k) for u, a, e in ((2.35, 4.1, 1), (7.3, 3.8, 0), (19.3, 3.8, 0), (24.25, 4.1, 1))] + [op(13.3, Y(.05), 5.5, 3.6, C, 6, (.75,), 'enx1t', .9, .1, None, **k)]
    wall3(s, 0, L, low, Y(7.3), hs, C); s.face(0, L, Y(7.3), T, 0, H); lattice(s, .2, L - .2, Y(7.5), Y(13.5), .82, 1.05, .008, .028, C)
    if not b.lod:
        for u, a in zip(UA, (4.1, 3.8, 3.8, 4.1)):
            r = a / 2; s.band([(u + (r + .04) * math.cos(t), Y(6.) - r + (r + .04) * math.sin(t)) for t in [math.pi * j / 12 for j in range(13)]], [(u + (r + .5) * math.cos(t), Y(6.) - r + (r + .5) * math.sin(t)) for t in [math.pi * j / 12 for j in range(13)]], .1, C)
            [s.box(u + t * (r + .27) - .24, u + t * (r + .27) + .24, Y(-.4), Y(6.) - r, 0, .2, C, bottom=False) or s.box(u + t * (r + .27) - .32, u + t * (r + .27) + .32, Y(6.) - r - .3, Y(6.) - r + .05, 0, .3, C) for t in (-1, 1)]; s.box(u - r, u + r, Y(3.35), Y(3.65), -.4, .05, C)
        [s.poly([(u - .5, Y(5.9)), (u + .5, Y(5.9)), (u, Y(4.8))][::-1], .05, O_) for u in (4.85, 21.75)]
    [s.box(0, L, Y(y), Y(y + h), 0, o, C, always=h > .3) for y, h, o in ((6.5, .14, .1), (7.0, .4, .28))]
    b.lod or ftext(s, 'JANET QUINNEY LAWSON CAPITOL THEATRE', 4.9, Y(6.7), .22, .02, 'enx1k', 'Arial', 'bold', .05)
    # windows in threes with a round head in the middle, olive and gold hoods
    def three(u, y, a, two=0):
        h = 1.55; e = .52; m = .78 if not two else 1.62
        if b.lod: s.face(u - a / 2, u + a / 2, y, y + h + .3, .02, 'dark', G1(a / 3, h + .3, 1, 1, lin('#a0988a'), fw=.12, lit=.35), 3, 1); return
        s.box(u - a / 2 - .1, u + a / 2 + .1, y - .22, y, 0, .3, C); s.face(u - a / 2, u + a / 2, y, y + h, .03, 'dark', G1(a, h, 1, 1, DK, lit=.4, blinds=.4), 1, 1)
        for c in ((u,) if not two else (u - .44, u + .44)): r = m / 2 if not two else .36; P = [(c + r * math.cos(t), y + h + r * math.sin(t)) for t in [math.pi * j / 8 for j in range(9)]]; s.poly(P, .03, 'dark', pat=None); s.band([(c + (r + .02) * (p[0] - c) / r, y + h + (r + .02) * (p[1] - y - h) / r) for p in P], [(c + (r + .26) * (p[0] - c) / r, y + h + (r + .26) * (p[1] - y - h) / r) for p in P], .16, O_)
        for t in (-a / 2, -m / 2 - .13, m / 2 + .13, a / 2) + ((0.,) if two else ()): s.box(u + t - .11, u + t + .11, y, y + h, 0, .16, C, bottom=False)
        for t in (-1, 1): z = sorted((u + t * (m / 2 + .02), u + t * (a / 2 + .2))); s.box(*z, y + h, y + h + .28, 0, .2, C); s.box(z[0] + .1, z[1] - .1, y + h + .28, y + h + .5, 0, .12, O_, bottom=False)
    for u, a in ((2.6, 2.9), (7.4, 2.9), (19.2, 2.9), (24., 2.9)): three(u, Y(7.75), a); three(u, Y(11.2), a - .1)
    three(13.3, Y(7.75), 4.1, 1); three(13.3, Y(11.2), 2.8)
    if not b.lod:
        for u in (10.4, 16.2): b.lathe(*s.p(u, 0, .32)[::2], [(.16, Y(9.)), (.3, Y(9.12)), (.3, Y(9.35)), (.02, Y(9.62))], 'lampglow', 8); s.box(u - .32, u + .32, Y(7.4), Y(9.), 0, .55, C); s.poly(ell(u, Y(11.9), .38, .75, 10), .1, C); s.poly(ell(u, Y(11.95), .2, .42, 10), .13, 'enx1t')
        s.poly([(12.2, Y(10.5)), (14.4, Y(10.5)), (13.9, Y(11.)), (12.7, Y(11.))], .12, O_)
    s.box(0, L, Y(13.5), Y(14.5), 0, .1, O_, always=True); b.cornice(rect(*q), T, 1.75, 1.15, C, edges=[i for i, X in enumerate(b.walls(rect(*q))) if X.n[1] > .5 or abs(X.n[0]) > .5]); b.lod or [s.prism((j + .5) * L / 38, .3, [(0, Y(14.55)), (.35, Y(14.7)), (.85, Y(15.1)), (.85, Y(15.35)), (0, Y(15.35))], O_) for j in range(38)]
    # the canopy: curved board CAPITOL over a blue ribbon THEATRE, the lit board on its west side with a blue picture field
    a, c, z2 = 9.7, 16.9, 2.6; s.box(a, c, Y(3.65), Y(4.25), 0, z2, 'enx1t', always=True); [s.box(u - .3, u + .3, Y(0), Y(3.65), .05, .6, C, bottom=False) for u in (10.15, 16.45)]
    top = [(13.3 + 3.3 * math.cos(t), Y(4.6) + 1.7 * math.sin(t)) for t in [math.pi * j / 14 for j in range(15)]]; ring = [(a + .2, Y(4.25)), (c - .2, Y(4.25))] + top
    if b.lod: s.poly([(a + .2, Y(4.25)), (c - .2, Y(4.25)), (15.5, Y(6.)), (11.1, Y(6.))], z2 - .1, 'enx1t')
    else:
        slab_(s, ring, z2 - .35, .3, 'enx1t'); s.disc(13.3, Y(6.35), .55, z2 - .3, z2 - .02, C, 10); arc(s, 'CAPITOL', 13.3, Y(1.75), 3.45, 1.35, .82, z2 - .04, .06, 'enx1i'); rb = [(11.3 + 4. * j / 8, Y(4.05) + .22 * math.sin(math.pi * j / 8)) for j in range(9)]; [s.quad([(p[0], p[1], z2 + .05), (n[0], n[1], z2 + .05), (n[0], n[1] + .55, z2 + .05), (p[0], p[1] + .55, z2 + .05)], s.N(), 'enx1s') for p, n in zip(rb, rb[1:])]; ltr(s, 'THEATRE', 13.3, Y(4.16), .36, z2 + .05, .04, 'enx1i', None, 'DejaVu Serif', 'bold', 1., .02)
    w = b.side(x0 + a - .06, z1, x0 + a + .3, z1 + z2, 'w'); D = w.L; w.face(0, D, Y(3.55), Y(4.65), .03, 'blueglow' if not b.lod else 'enx1u'); P = [(0, Y(4.65)), (D, Y(4.65)), (D, Y(5.3))] + [(D / 2 + D / 2 * math.cos(t), Y(5.3) + .5 * math.sin(t)) for t in [math.pi * j / 8 for j in range(1, 8)]] + [(0, Y(5.3))]
    slab_(w, P, .0, .06, 'enx1n') if not b.lod else w.face(0, D, Y(4.65), Y(5.6), .03, 'enx1n'); b.lod or (ltr(w, 'CAPITOL', D / 2, Y(5.2), .38, .07, .04, 'lampglow', None, 'DejaVu Serif', 'bold', 1., .02), ltr(w, 'THEATRE', D / 2, Y(4.8), .26, .07, .04, 'enx1i', None, 'DejaVu Serif', 'bold', 1., .03))
# ---------------------------------------------------------------- 170 South Main annex (way 227685821): parking over shops in long dark bands. South front seen; the west end wall over the gap to the theatre plain; north: plain.
def annex170(b):
    b.m = B = 'enx1d'; b.small = .4; low, g = 15.4, 17.65; q = (-1899.8, -171., -1844.3, -112.5); x0, z0, x1, z1 = q; s = b.side(*q, 's'); L = s.L; z2, z3 = -117.2, -121.6
    clad(b, (x0, z0, x1, z3), low, 30.4, 'enx1g', 29.6, 'nw'); b.top(rect(x0, z3, x1, z2), 27.7, 'roof'); b.top(rect(x0, z2, x1, z1), 24.9, 'roof'); X = b.side(*q, 'w'); X.face(X.L - (z1 - z3), X.L - (z1 - z2), low, 27.7, 0, 'enx1g'); X.face(X.L - (z1 - z2), X.L, low, 25.1, 0, 'enx1g'); [b.side(x0, z0, x1, z, 's').face(0, L, y, y + 1.3, 0, B) for z, y in ((z2, 26.6), (z3, 29.4))]
    for z, y0, y1 in ((z2, 25.1, 26.6), (z3, 27.7, 29.4)): b.side(x0, z0, x1, z, 's').face(0, L, y0, y1, 0, 'enx1k')
    s.face(0, L, 23.5, 25.1, 0, B); soffit(s, 0, L, 23.5, -1.2, B); s.box(0, L, 20.7, 22.5, -4., 0, B, always=True) if not b.lod else s.face(0, L, 20.7, 22.5, 0, B); s.face(0, L, 22.5, 23.5, -1.2 if not b.lod else 0, 'enx1k'); s.face(0, 3.4, low, 20.7, 0, 'enx1g')
    D = -2.2 if not b.lod else 0.; bs = [(3.4, 9., 'g'), (9., 16.2, 'g'), (16.2, 24.2, 'u'), (24.2, 31.8, 'p'), (31.8, 40., 'g'), (40., 47.6, 'g'), (47.6, L, 'g')]
    for a, c, t in bs:
        s.face(a, c, low, 20.7, D, 'enx1d'); t == 'p' and s.face(a, c, low, 20.7, D + .02, 'enx1k')
        if t != 'p': s.face(a + .3, c - .3, g + .1, 20.3, D + .03, 'dark', G1((c - a - .6) / 3, 3.1, 1, 2, DK, lit=.55, glass=(.14, .15, .16)), 3, 1)
        b.lod or s.box(a - .22, a + .22, low, 20.7, -2.2, -.3, B, bottom=False)
    s.box(16.4, 24., 19.5, 20.6, -.35, -.05, 'enx1s', always=True)
    if not b.lod:
        b.top(rect(x0, z1 - 2.2, x1, z1), 20.7, 'enx1k', down=True); ftext(s, 'THE UPS STORE', 20.2, 19.8, .55, -.03, 'enx1i', 'Arial', 'bold', .05); s.box(12.2, 15.6, 19.55, 19.95, -.6, -.5, 'enpjg' if False else 'enx1k'); s.box(33., 39.4, 19.6, 20., -.45, -.3, 'enx1i'); ftext(s, "SIEGFRIED'S DELICATESSEN", 36.2, 19.7, .2, -.28, 'enx1k', 'Arial', 'bold', .05); ftext(s, 'PARKING', 28., 21.35, .6, .02, 'enx1i', 'Arial', 'bold', .05)
en('x2s', '#8a8c8d', .5, 'metal', 2., grime=.15); en('x2g', '#7d7a74', .75, 'concrete', 3., grime=.25); en('x2c', '#7c776d', .85, 'concrete', 3., grime=.35); en('x2t', '#2d6468', .85, 'plaster', 3., grime=.2); en('x2u', '#1e5f66', .85); rc('x2b', '#44322d', '#372824', .35, .4); rc('x2o', '#63432f', '#55382a', .35, .4); en('x2y', '#c9a01f', .7); en('x2n', '#5d7a35', .7); en('x2w', '#c4c0b5', .8); en('x2v', '#8f7442', .8, 'wood', 1.4); en('x2q', '#4e3522', .8, 'wood', 1.4); en('x2p', '#988358', .85, 'plaster', 3., grime=.25); en('x2r', '#8a3a22', .75); en('x2f', '#83422c', .85, 'plaster', 3., grime=.2); en('x2i', '#e2dfd6', .6); en('x2e', '#b3352a', .7); en('x2d', '#2c6d8f', .7); en('x2a', '#403d3a', .8)
def arc(w, txt, uc, vc, R, span, h, o, d, m, font='DejaVu Serif'):
    """Raised letters along the crown of a circle."""
    if w.s.lod: return
    n = len(txt)
    for i, ch in enumerate(txt): t = -span / 2 + span * (i + .5) / n; ch != ' ' and ltr(w, ch, uc + R * math.sin(t), vc + R * math.cos(t), h, o, d, m, None, font, 'bold', 1., .02, -math.tan(t) * h * .9)
def pales(b, x0, x1, z, g, m):
    """A picket fence seen from both sides: pointed pales on two rails."""
    if b.lod: return
    n = int((x1 - x0) / .17); w = b.side(x0, z - .1, x1, z, 's'); [w.box(0, w.L, g + h, g + h + .07, -.05, -.02, m) for h in (.25, .75)]
    for k in range(n): u = .17 * k; P = [(u, g - .5), (u + .1, g - .5), (u + .1, g + .95), (u + .05, g + 1.05), (u, g + .95)]; w.poly(P, 0, m)
    [w.box(w.L * k / 5 - .06, w.L * k / 5 + .06, g - .5, g + 1.1, -.12, .01, m, bottom=False) for k in range(6)]
# ---------------------------------------------------------------- Walker Center parking (way 227685037): ten levels behind thin upright metal strips. South front seen, the upper west side in passing; north and east: plain.
def walkerpark(b):
    b.m = W = 'enx2g'; b.small = .4; low = 16.4; q = (-1713.3, -146.8, -1679.2, -107.9); x0, z0, x1, z1 = q; T = 52.2; s = b.side(*q, 's'); L = s.L; b0 = 24.3
    clad(b, q, low, T, W, 51.5, 'ne'); X = b.side(*q, 'w'); F(X, W, low, 47.6); X.face(0, X.L, 47.6, T, 0, 'enx1d'); b.lod or X.face(X.L - 14., X.L - 12.4, 48.9, 50.4, .02, 'dark', G1(1.6, 1.5, 1, 1, DK, glass=BG, mirror=.4), 1, 1); clad(b, (x0, -166.2, x1, z0), low, 44.4, W, 43.4, 'nwe')
    if b.lod: s.face(0, L, b0, T, 0, 'enx2s'); [s.face(0, L, y, y + .9, .02, 'enx1k') for y in (27., 33., 39., 45.)]
    else:
        s.face(0, L, b0, T, -.7, 'enx1k'); [s.box(0, L, b0 + 2.74 * k, b0 + 2.74 * k + .9, -.7, -.42, 'enx1g', sides=False) for k in range(10)]; n = 62; [s.box(L * (k + .5) / n - .13, L * (k + .5) / n + .13, b0 - .3, T, -.4, .05 + .45 * abs(((k / n + .35) % 1.) - .5), 'enx2s', bottom=False) for k in range(n)]; [s.box(u, u + .3, b0, T, -.7, 0, W, bottom=False) for u in (0, L - .3)]; s.box(0, L, b0 - .5, b0, -1.8, 0, 'enx1k')
    D = -1.6 if not b.lod else 0.; s.face(0, L, low, b0 - .4, D, 'enx1k'); s.face(8.8, L - .6, 18.9, 22.6, D + .03, 'dark', G1(3.55, 3.7, 2, 1, DK, lit=.55, glass=(.13, .14, .15)), 7, 1); b.lod or [s.box(u - .35, u + .35, low, b0 - .5, -1.6, 0, 'enx1k', bottom=False) for u in (.35, 8.4, 15.6, 22.8, 30., L - .35)]; s.box(15.45, 15.75, 23.1, 28.5, .35, 1.4, 'enx1k', always=True); s.box(22.9, 29.9, 22.9, 23.6, 0, .15, 'enx1k', always=True)
    if not b.lod:
        ftext(s, 'PARIS BAGUETTE', 26.4, 23.05, .42, .17, 'enx2i', 'Arial', 'black', .03)
        for d_, t in (('w', -.02), ('e', .02)): X = b.side(x0 + 15.45, z1 + .35, x0 + 15.75, z1 + 1.4, d_); [ftext(X, ch, X.L / 2, 27.55 - .8 * i, .62, .02, 'enx2i', 'Arial', 'bold', .03) for i, ch in enumerate('REPEAL')]
# ---------------------------------------------------------------- 123 East 200 South (way 595951831): red-brown brick, the west wall a calm field of teal with one darker hill. East wall: hidden by the car park; north: not seen.
def shop123(b):
    b.m = B = 'enx2b'; b.small = .35; low, g, T = 15.4, 17.5, 23.3; q = (-1459.3, -131.4, -1450.8, -108.6); s, w = b.side(*q, 's'), b.side(*q, 'w'); L, D = s.L, w.L
    clad(b, q, low, T, B, 22.6, 'ne'); w.face(D - 4.2, D, low, T, 0, B); w.face(0, D - 4.2, low, 22.4, 0, 'enx2t'); w.face(0, D - 4.2, 22.4, T, 0, 'enx2b'); w.poly([(0, 17.2), (D - 4.2, 17.2), (D - 4.2, 18.4), (12.6, 20.), (8.4, 20.5), (3.6, 19.8), (0, 18.6)], .012, 'enx2u')
    k = dict(lit=.35, blinds=.2); wall3(s, 0, L, low, T, [op(1.75, g + .75, 1.7, 2.2, B, 2, (.7,), KF, .15, .07, (.08, .12, .08), **k), op(4.35, g + .05, 1.3, 2.7, B, 1, (.75,), KF, .5, .07, None, **k), op(6.85, g + .75, 1.9, 2.2, B, 2, (.7,), KF, .15, .07, (.08, .12, .08), **k)], B); [X.box(-.1, X.L + .1, T - .25, T, 0, .2, 'enx1k', always=True) for X in (s, w)]
    s.box(2.2, 6.6, 21.3, 22.2, 0, .1, 'enx2w', always=True); b.lod or (s.box(0, L, 20.9, 21.1, 0, .12, 'enx1k'), w.box(D - 3.8, D - .7, 21.3, 22.3, 0, .08, 'enx2w'))
# ---------------------------------------------------------------- 133 East (way 595951280): six parking decks over shops, a stair tower at each end of the front. South front and the upper west side seen; north and east: plain.
def park133(b):
    b.m = C = 'enx2c'; b.small = .4; low, g = 15.1, 17.1; q = (-1445.9, -156.6, -1394.35, -109.15); x0, z0, x1, z1 = q; T = 31.; s, w = b.side(*q, 's'), b.side(*q, 'w'); L, D = s.L, w.L; ys = [20.35 + 2.4 * k for k in range(5)]; a, c = 5.8, L - 6.2
    b.top(rect(*q), 30.6, 'roof'); [F(b.side(*q, d), C, low, T) for d in 'ne']; decks(s, a, c, ys, 1.1, T, C, [a + (c - a) * k / 5 for k in range(1, 5)], .7)
    w.face(0, D, low, 25.15, 0, C); w.face(0, 9., 25.15, T, 0, C); w.face(D - 5., D, 25.15, T, 0, C); decks(w, 9., D - 5., ys[2:], 1.1, T, C, [22., 34.] if not b.lod else [], .7)
    for i, (u0, u1) in enumerate(((0, a), (c, L))):
        X0, X1 = x0 + u0, x0 + u1; t = (X0, -114.4, X1, z1); s.face(u0, u1, 20.35 if i else low, 34.8, 0, C); b.top(rect(*t), 34.8, 'roof'); [b.side(*t, d).face(0, b.side(*t, d).L, T - .4, 34.8, 0, C) for d in 'nwe']; s.face(u0 + (1.1 if not i else .3), u1 - .3, 28.9, 33.7, .03, 'dark', G1((u1 - u0 - (1.4 if not i else .6)) / 3, 1.6, 1, 1, (.2, .21, .22), lit=.1, glass=BG if not i else (.16, .18, .2), mirror=.4 if not i else .2), 3, 3)
    # ground floor: the drive-in under a white and blue board, dark shop glass
    d = -1.4 if not b.lod else 0.; s.face(a, L, low, 20.35, d, 'enx1k'); [s.box(u - .4, u + .4, low, 20.35, -1.4, 0, C, bottom=False, always=True) for u in (a + .4, 13.8, 21.6, 29.4, 37.2, c, L - .4)]; b.lod or b.top(rect(x0 + a, z1 - 1.4, x1, z1), 20.35, C, down=True)
    [s.face(u0, u1, g - .2, 20.1, d + .03, 'dark', G1((u1 - u0) / 3, 3.2, 1, 2, DK, lit=.4, glass=(.13, .14, .15)), 3, 1) for u0, u1 in ((14.3, 21.1), (22.1, 28.9), (29.9, 36.7), (37.7, c - .5), (c + .5, L - .9))]
    s.box(a - .3, 14.4, 20.2, 21.5, 0, .3, 'enx2i', always=True); s.box(a - .3, 14.4, 20., 20.2, 0, .32, 'enx1s', always=True); b.lod or ftext(s, '133 EAST', (a + 14.1) / 2, 20.55, .6, .32, 'enx1k', 'Arial', 'bold', .04)
# ---------------------------------------------------------------- Bar-X, Beer Bar, Johnny's On Second, Stratford Apartments, 149 to 175 East (ways 595952121, 595951897, 595951998, 595951866): one row. South fronts and the Stratford's west wall seen; the backs plain; the Stratford's east side not seen, plain.
def barx(b):
    b.m = B = 'enx2o'; b.small = .35; z1 = -108.7; low = 14.; K = 'enx1k'
    # roofs and the plain backs
    A = [(-1394.2, -128.1, -1368.9, z1, 19.9, 21.2, B), (-1368.9, -130., -1354.45, z1, 20.1, 21.2, 'enx1g'), (-1354.45, -138.4, -1342.25, z1, 20.5, 20.9, 'enx1g'), (-1342.25, -136.2, -1315.95, z1, 29.3, 29.4, 'enx2p')]
    for i, (x0, z0, x1, z, R, T, m) in enumerate(A): b.top(rect(x0, z0, x1, z), R, 'roofwhite'); F(b.side(x0, z0, x1, z, 'n'), m, low, T); i == 0 and F(b.side(x0, z0, x1, z, 'w'), 'enx1g', low, T)
    for x, za, zc, y0, y1, d, m in ((-1354.45, -138.4, -130., low, 20.9, 'w', 'enx1g'), (-1342.25, -136.2, z1, 20.4, 29.4, 'w', 'enx2p')): F(b.side(x, za, x + 5, zc, 'w'), m, y0, y1)
    F(b.side(*A[3][:4], 'e'), 'enx2p', low, 29.4)
    # Bar-X: three bays between brick piers
    s = b.side(*A[0][:4], 's'); L = s.L; g = 16.6; p = L / 3; s.face(0, L, 18.95, 21., 0, B); s.box(0, L, 20.9, 21.2, -.3, .1, B, always=True); s.face(0, L, low, 18.95, 0 if b.lod else -.5, K)
    for k in range(4): u = min(max(k * p, .45), L - .45); s.box(u - .45, u + .45, low, 21.7, -.5, .22, B, always=True)
    for k in range(3):
        a, c = k * p + .5, (k + 1) * p - .5; s.face(a, c, g + .25, 18.9, (.01 if b.lod else -.47), 'dark', G1((c - a) / 4, 2.4, 1, 2, ((.45, .42, .36), DK, (.35, .28, .16))[k], lit=.7, glass=(.15, .15, .14)), 4, 1)
        if b.lod: continue
        s.box(a, c, 18.75, 19., -.5, .08, ('enx2w', K, 'enx2v')[k]); [s.box(u0, u1, 19.45, 20.6, 0, .07, B) for u0, u1 in (((a + .3, c - .3),) if k != 1 else ((a + .2, a + 2.), (c - 2., c - .2)))]
    s.box(1.3, 6.9, 19.55, 20.4, .06, .16, 'enx2w', always=True); s.box(p + 2.4, 2 * p - 2.4, 19.25, 20.95, 0, .2, 'enx2r', always=True)
    if not b.lod:
        ltr(s, 'BAR-X', 2 * p + 5., 19.35, 1.5, .1, .3, 'enx2y', 'enx2r', 'Arial', 'bold', 1.15, .02); X = b.side(-1394.2 + 2 * p + .55, z1, -1394.2 + 2 * p + .85, z1 + 1.35, 'w'); X.box(0, X.L, 18.8, 21.6, -.3, 0, 'enx2e'); [ftext(X, ch, X.L / 2, 20.65 - .85 * i, .72, .02, 'enx2y', 'Arial', 'bold', .03) for i, ch in enumerate('BAR')]; Y_ = b.side(-1394.2 + 2 * p + .55, z1, -1394.2 + 2 * p + .85, z1 + 1.35, 'e'); [ftext(Y_, ch, Y_.L / 2, 20.65 - .85 * i, .72, .02, 'enx2y', 'Arial', 'bold', .03) for i, ch in enumerate('BAR')]
        # the cloth roofs over the forecourt
        for k in range(3):
            u0 = 5.6 + 4.1 * k; u1 = u0 + 3.9; m = (u0 + u1) / 2; [s.quad([(u0, 19.1, o0), (u1, 19.1, o0), (u1, 18.7 + .0, o1), (u0, 18.7, o1)][::d], (0, d, 0), 'enx2w') for o0, o1 in ((.2, 3.9),) for d in (1, -1)]; s.face(u0, u1, 18.5, 18.72, 3.9, 'enx2w'); [b.bar(s.p(u, 16., 3.8), s.p(u, 18.7, 3.8), .05, K, 4) for u in (u0 + .1, u1 - .1)]
    # Beer Bar
    s = b.side(*A[1][:4], 's'); L = s.L; g = 16.3; s.face(0, L, 18.75, 21.2, .06, 'enx2n'); s.face(0, L, 18.4, 18.75, .08, 'enx2i'); s.face(0, L, low, 18.4, 0, K); s.face(3., L - .5, g + .2, 18.2, .02, 'dark', G1((L - 3.5) / 7, 1.9, 1, 1, DK, lit=.7, glass=(.15, .15, .13)), 7, 1); s.face(0, 2.7, low, 18.4, .03, 'enx2q')
    if not b.lod:
        ltr(s, 'BEER BAR', L / 2 + .2, 19.35, 1.1, .07, .14, 'enx2y', 'enx2r', 'Arial', 'bold', 1.25, .02); [s.poly(ccw3([(0, y), (1.35, y + .9), (1.35, y + 1.13), (0, y + .23)]), .04, 'enx2v') or s.poly(ccw3([(2.7, y), (1.35, y + .9), (1.35, y + 1.13), (2.7, y + .23)]), .04, 'enx2v') for y in (15.95, 16.4, 16.85)]
        n = 34; o = 3.4
        for k in range(n): u0, u1 = 2.4 + (L - 2.5) * k / n, 2.4 + (L - 2.5) * (k + 1) / n; k % 2 == 0 and [s.quad([(u0, 17.55, o), (u1, 17.55, o), (u1, 18.35, .1), (u0, 18.35, .1)][::d], s.N(0, d * 3.3, d * .8), 'enx2y') for d in (1, -1)]
        [b.bar(s.p(u, 15.6, o), s.p(u, 17.6, o), .05, K, 4) or b.bar(s.p(u, 17.55, o), s.p(u, 18.35, .1), .04, K, 4) for u in (2.4, 5.4, 8.4, 11.4, L - .1)]; b.bar(s.p(2.4, 17.55, o), s.p(L - .1, 17.55, o), .05, K, 4)
        pales(b, -1368.6, -1355., z1 + 4.2, 16.15, K)
    # Johnny's: one long black awning over a grey porch, three small umbrellas
    s = b.side(*A[2][:4], 's'); L = s.L; s.face(0, L, low, 20.9, 0, 'enx1g'); s.face(1., L - 1.6, 16.1, 18., .02, 'dark', G1((L - 2.6) / 5, 1.9, 1, 1, DK, lit=.5, glass=(.14, .14, .14)), 5, 1); s.box(L - .8, L, low, 20.9, 0, .15, 'enx2b', bottom=False); wing(s, .0, L - .1, 18.55, 20.3, 2.7, K, .4)
    if not b.lod:
        a = math.atan2(1.75, 2.67); ftext(s, "JOHNNY'S", 5.4, 18.68, .62, 2.72, 'enx2i', 'Arial', 'bold', .03) if False else None; s.box(3.3, 7.5, 18.75, 19.5, 2.2, 2.5, K); ftext(s, "JOHNNY'S", 5.4, 18.87, .5, 2.52, 'enx2i', 'Arial', 'bold', .03); [ftext(s, t, u, 18.27, .2, 2.72, 'enx2i', 'Arial', 'bold', .03) for t, u in (('POOL', 2.), ('MUSIC', 8.2), ('BEER', 9.8), ('PIZZA', 11.3))]
        for u, m in ((4.6, 'enx2d'), (7.4, 'enx2e'), (10., 'enx2i')): X = s.p(u, 0, 3.9); b.lathe(X[0], X[2], [(1.15, 18.), (.02, 18.55)], m, 8, flat=True); b.lathe(X[0], X[2], [(.03, 15.8), (.03, 18.4)], K, 4)
    # Stratford: cream walls, red-orange trim, the orange field with the white name on the west wall
    P_, R_ = 'enx2p', 'enx2r'; s = b.side(*A[3][:4], 's'); L = s.L; g = 15.9; w = b.side(*A[3][:4], 'w'); D = w.L; w.face(D - 10.7, D - .9, 21.8, 28.2, .015, 'enx1k'); w.face(D - 10.6, D - 1., 21.9, 28.1, .025, 'enx2f'); b.lod or (ltr(w, 'STRATFORD', D - 5.8, 25.9, 1.35, .03, .02, 'enx2i', None, 'Arial', 'bold', .88, .03), ltr(w, 'APARTMENTS', D - 5.6, 23.3, 1.25, .03, .02, 'enx2i', None, 'Arial', 'bold', .8, .03)) or None
    s.face(0, L, 19.9, 29.4, 0, P_); s.face(0, 4.3, low, 19.9, 0, P_); s.face(4.3, L, low, 19.9, 0 if b.lod else -.35, K); UW = [2., 6.3, 8.9, 11.9, 14.5, 17.5, 20.1, 24.4]; RD = lin('#8a3a22')
    if b.lod: [s.face(.7, L - .7, y, y + 2.05, .02, 'dark', G1((L - 1.4) / 8, 2.05, 1, 2, lin('#988358'), fw=.7, lit=.4), 8, 1) for y in (21.75, 25.1)]
    else:
        for y in (21.75, 25.1):
            for u in UW: s.face(u - .62, u + .62, y, y + 2.05, .02, 'dark', G1(1.24, 2.05, 1, 2, RD, fw=.09, lit=.4, blinds=.6, glass=SG2), 1, 1); s.box(u - .8, u + .8, y + 2.05, y + 2.4, 0, .1, R_); s.box(u - .72, u + .72, y - .16, y, 0, .12, R_, bottom=False)
    for y, h, o in ((20.95, .28, .16), (24.55, .1, .05), (28.05, .12, .08)): s.box(0, L, y, y + h, 0, o, R_, always=h > .2)
    b.moulding([(-1342.25, z1), (-1315.95, z1)], 28.35, [(0, 0), (.15, .12), (.2, .4), (.85, .6), (1., .95), (0, 1.05)], R_, closed=False) if False else (s.box(-.2, L + .2, 28.95, 29.45, -.4, .95, R_, always=True), s.box(0, L, 28.45, 28.95, 0, .3, R_, always=True))
    if not b.lod: [s.prism((k + .5) * L / 24, .28, [(0, 28.3), (.3, 28.45), (.8, 28.95), (0, 28.95)], R_) for k in range(24)]; [s.poly([(u - .3, 29.45), (u + .3, 29.45), (u + .18, 29.8), (u, 30.), (u - .18, 29.8)], .9, 'enx2e') for u in (L * (k + .5) / 34 for k in range(34))]
    s.box(4.6, L - .8, 20., 20.9, 0, .12, 'enx2d', always=True); s.box(4.3, L, 19.75, 20., -.35, .1, R_, always=True)
    for a, c in ((4.7, 9.6), (10.1, 13.6), (14.1, 19.), (19.5, L - .5)): s.face(a, c, g + .5, 19.7, 0.02 if b.lod else -.32, 'dark', G1((c - a) / 4, 3.2, 1, 2, RD, lit=.6, glass=(.16, .16, .15)), 4, 1); b.lod or (s.box(a, c, low, g + .5, -.34, -.02, 'enx2i', bottom=False), s.box(c, c + .45, low, 19.75, -.35, .02, P_, bottom=False))
    if not b.lod:
        ftext(s, 'SECOND & SECOND', L / 2 + 1.9, 20.14, .62, .14, 'enx2i', 'DejaVu Serif', 'bold', .03); door(s, 2.1, g + .05, 2, .95, 2.3, .02, 'enx2e'); s.face(1.15, 3.05, 18.35, 19., .02, K); rb = [(2.1 + r * math.cos(t), 18.25 + r * math.sin(t)) for r in (1.15,) for t in [math.pi * j / 10 for j in range(11)]]; s.band([(2.1 + .85 * (u - 2.1) / 1.15, 18.25 + .85 * (v - 18.25) / 1.15) for u, v in rb], rb, .25, 'enx2d'); s.edge(rb, 0, .25, 'enx2d', closed=False); ftext(s, '169', 2.1, 20.2, .3, .02, K, 'Arial', 'bold', .03); s.face(4.62, 4.63, g, g + .01, .0, K)
        s.box(9.4, 17.4, 19.1, 19.4, 0, 2.6, 'enx2a'); [b.bar(s.p(u, 15.4, 2.5), s.p(u, 19.1, 2.5), .05, K, 4) for u in (9.6, 17.2)]; [wing(s, a, c, 18.7, 19.6, .9, 'enx2a', .2) for a, c in ((18.2, 21.6), (22.2, 25.9))]
from apartments import bars
from masonry import monaco as _monaco, W0 as W0_
rc('x3b', '#42342e', '#362b27', .3, .3); rc('x3p', '#5e493b', '#523f34', .3, .3); rc('x3m', '#4f443c', '#433931', .35, .4); en('x3s', '#8d897f', .8, 'plaster', 3., grime=.35); en('x3g', '#7e7b73', .85, 'none', 3., course=.55, block=1.1, joint=.012, js=.3, grime=.35); rc('x3o', '#5f453a', '#594136', .15, .15); rc('x3f', '#58382f', '#4b3029', .35, .4); en('x3w', '#7a746a', .85, 'stone', 1.6, course=.45, block=.9, joint=.012, js=.35, grime=.35); en('x3r', '#502f2c', .85, 'plaster', 3., grime=.35); rc('x3t', '#6b5a4b', '#5f5042', .4, .4); en('x3u', '#3f2b31', .85, 'plaster', 3., grime=.3); en('x3c', '#8f8069', .85, 'plaster', 3., grime=.25); en('x3n', '#5f4a3a', .85); en('x3q', '#7b3a60', .8); en('x3e', '#7b2822', .6); en('x3v', '#8a8984', .8, 'none', 3., course=.6, block=3.2, joint=.012, js=.3, grime=.2); en('x3d', '#35373a', .6); en('x3x', '#77756d', .85, 'concrete', 3., grime=.3); en('x3h', '#56585a', .8); en('x3y', '#8b6a55', .8); en('x3l', '#8c5a33', .7)
def pits(w, L, y, h, d, m, px=2, ys=(), fr=KF, **k): return [op(u, y, a, h, m, px, ys, fr, d, .1, None, **k) for u, a in L]
# ---------------------------------------------------------------- AP1 Lofts, 77 West (way 35967083): dark brick piers, glass set back between them, black shop fronts. North and west fronts from the corner; east and south: not seen, plain.
def ap1(b):
    b.m = B = 'enx3b'; b.small = .4; low, g, T = 14., 16.5, 39.4; q = (-1999.2, -61.9, -1960.5, -29.6); n, w = b.side(*q, 'n'), b.side(*q, 'w'); K = 'enx1k'
    [F(b.side(*q, d), B, low, T) for d in 'es']; flat(b, rect(*q), 37.6, T, B, 'roofwhite', .5); k = dict(lit=.35, blinds=.3); f0 = 21.3; Y4 = [f0 + .5 + 3.55 * j for j in range(1, 5)]
    for X in (n, w):
        L = X.L; m = round((L - 2.4) / 5.8); p = (L - 2.4) / m; U = [(1.2 + p * (j + .5), p - 1.5) for j in range(m)]
        X.face(0, L, 38., T, 0, B); X.face(0, L, 20.3, f0, 0, B)
        for j in range(m + 1): u = 1.2 + p * j; a, c = (0, u + .75) if j == 0 else (u - .75, L) if j == m else (u - .75, u + .75); X.box(a, c, f0, 38., -1.1, 0, B, bottom=False, always=True) if not b.lod else X.face(a, c, f0, 38., 0, B)
        for u, a in U:
            X.face(u - a / 2, u + a / 2, f0, 38., -1.1 if not b.lod else 0, 'dark', G1(a / 3, 16.7 / 5, 1, 2, DK, lit=.35, blinds=.3, glass=(.2, .24, .27)), 3, 5)
            if not b.lod: [X.box(u - a / 2, u + a / 2, f0 + 3.34 * j - .35, f0 + 3.34 * j + .1, -1.1, -.75, B, sides=False) for j in range(1, 5)]; X.quad([(u - a / 2, f0, -1.1), (u + a / 2, f0, -1.1), (u + a / 2, f0, 0), (u - a / 2, f0, 0)], (0, 1, 0), B); X.quad([(u - a / 2, 38., -1.1), (u + a / 2, 38., -1.1), (u + a / 2, 38., 0), (u - a / 2, 38., 0)], (0, -1, 0), B)
        X.face(0, L, low, 20.3, -1.2 if not b.lod else 0, K); X.face(1., L - 1., g + .1, 19.7, -1.17 if not b.lod else .02, 'dark', G1((L - 2.) / (3 * m), 3.1, 1, 2, DK, lit=.6, glass=(.14, .15, .15)), 3 * m, 1)
        if not b.lod:
            for j in range(m + 1): u = 1.2 + p * j; X.box(max(0, u - .4), min(L, u + .4), low, 20.3, -1.2, -.02, 'enx3d', bottom=False)
            X.quad([(0, 20.3, -1.2), (L, 20.3, -1.2), (L, 20.3, 0), (0, 20.3, 0)], (0, -1, 0), K); X.box(0, .3, low, 20.3, -1.2, 0, 'enx3d'); X.box(L - .3, L, low, 20.3, -1.2, 0, 'enx3d')
    L = n.L; n.box(6., 14.6, 19.8, 20.2, 0, 1.6, K, always=True); n.box(17., 25.5, 19.9, 20.3, 0, 1.2, K)
    if not b.lod: ftext(n, 'AP1 LOFTS', 10.2, 19.87, .26, 1.62, 'enx2i', 'Arial', 'bold', .04); ltr(n, 'CUPLA COFFEE', 21.4, 20.4, .5, .9, .06, 'enx2i', None, 'Arial', 'bold', 1.1, .03); ltr(n, 'Matteo', L - 6.4, 20.5, 1.1, .02, .1, 'enx3e', None, 'DejaVu Serif', 'bold', 1., .02, .3); ltr(n, 'RISTORANTE ITALIANO', L - 6.2, 19.85, .36, .02, .06, 'enx2i', None, 'Arial', 'bold', 1., .03); [n.box(u, u + 1.8, g - .4, g + .75, 1.8, 2.5, 'enx3l') for u in (L - 4.6, L - 8.6, L - 12.6)]
# ---------------------------------------------------------------- American Plaza (way 35967096): orange-brown brick with deep square openings. North front and west wall seen; east: only its north end, plain; south: not seen, plain. The widths of the openings are estimates.
def amplaza(b):
    b.m = B = 'enx3p'; b.small = .4; low, g, T = 14., 16.6, 39.4; q = (-1947.2, -61.3, -1906.7, -30.); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L, D = n.L, w.L; K = 'enx1k'
    flat(b, rect(*q), 37.6, T, B, 'roofwhite', .5); [F(b.side(*q, d), B, low, T) for d in 'es']; k = dict(lit=.35, blinds=.3, glass=(.2, .24, .27)); C6 = [(4.6 + 5.5 * j, 3.7) for j in range(6)]
    hs = pits(n, C6, g + .05, 4.1, 1.6, B, 2, (.72,), **k) + pits(n, C6, 22.3, 5.4, .9, B, 2, (.3, .62), **k) + pits(n, C6, 29.3, 3.3, .9, B, 2, (.5,), **k) + pits(n, C6, 34., 2.9, .9, B, 2, (.5,), **k); wall3(n, 0, L, low, T, hs, B)
    s1, s2 = 12.2, 25.4; w.face(0, D, low, T, 0, B); [w.face(u - .55, u + .55, 21., 36.8, .02, 'dark', G1(1.1, 15.8, 1, 8, DK, lit=.2, blinds=.1, glass=(.2, .24, .27)), 1, 1) for u in (s1, s2)]
    n.box(24.3, 29., 20.9, 21.8, 0, .18, K, always=True); b.lod or (ftext(n, 'THRIFTHOOD', 26.65, 21.1, .52, .2, 'enx2i', 'Arial', 'black', .04), [b.lathe(-1957.5 + 3.1 * k, -64.6, [(.38, 15.6), (.34, 17.1), (.28, 17.35), (.02, 17.4)], 'enx3x', 8) for k in range(4)])
# ---------------------------------------------------------------- Hotel Monaco (Continental Bank): the tower of masonry.py with its low wing of brown brick and the canopy over the drive-in court (film 2664 to 2668 s; its south side from the Commons photograph). y = 0 is the footway.
def _lean(b, side):
    """Walls for the old tower with less work high up: arches of six pieces, wider dentils without hidden faces, no tops above the eye."""
    def f(*a):
        w = side(*a); box, holes = w.box, w.holes
        def box_(u0, u1, v0, v1, o0, o1, m=None, top=None, bottom=True, **k):
            if not w.s.lod and o1 - o0 < .1 and v0 > 9.: return w.face(u0, u1, v0, v1, o1, m)
            return box(u0, u1, v0, v1, o0, o1, m, 0 if v0 > 9. and o1 < .25 else top, bottom and (v0 < 9. or u1 - u0 > 5 or o1 - o0 > .3), **k)
        def holes_(u0, u1, v0, v1, hs, m=None, *r, **k):
            n = len(hs); c = (u1 - u0) / n
            if w.s.lod: return w.face(u0, u1, v0, v1, 0, m, Pat(c, 9., (c - 2.5) / 2, (c + 2.5) / 2, .5, 7.4, .35, 1, 2, 4, **{**W0_, 'room': 3, 'lit': .85, 'cool': 0.}), n, 1)
            for h in hs: h.seg = 6
            return holes(u0, u1, v0, v1, hs, m, *r, **k)
        w.box, w.holes = box_, holes_; w.edge_ = w.edge; w.edge = lambda R, o0, o1, *r, **k: None if min(p[1] for p in R) > 50. else w.edge_(R, o0, o1, *r, **k)
        def dent(u0, u1, v0, v1, o0, o1, step, share=.5, m=None):
            if w.s.lod: return
            n = max(1, round((u1 - u0) / (step * 2))); d = (u1 - u0) / n
            for k in range(n): a_ = u0 + d * (k + .5 - share / 2); w.face(a_, a_ + d * share, v0, v1, o1, m); [w.quad([(u, v0, o0), (u, v0, o1), (u, v1, o1), (u, v1, o0)], w.N(e, 0, 0), m) for u, e in ((a_, -1), (a_ + d * share, 1))]
        w.dentils = dent; boss = w.boss; w.boss = lambda u, v, ru, rv, o0, o1, m=None, n=4, a0=0.: boss(u, v, ru, rv, o0, o1, m, 4, a0); return w
    return f
def monaco2(b):
    ex, mo = b.extrude, b.moulding; b.extrude = lambda P, *a, **k: None if P[0][0] < -1860 else ex(P, *a, **k); b.moulding = lambda P, *a, **k: None if P[0][0] < -1860 else mo(P, *a, **k)
    b.side = _lean(b, b.side); _monaco(b); del b.extrude, b.moulding, b.side
    B, S_, K = 'enx3m', 'enx3s', 'enx1k'; b.small = .4; q = (-1866.2, -69., -1849.35, -38.6); n, w, s = (b.side(*q, d) for d in 'nws'); T = 14.3; b.top(rect(*q), 13.6, 'roof'); b.lod or b.parapet(rect(*q), 13.6, T - 13.6, .4, S_); k = dict(lit=.45, blinds=.35, glass=(.24, .28, .30)); Z = S_
    U3 = [2.2 + 3.72 * j for j in range(8)]; fr = 'enx1g'
    for X, tops, big, mid in ((n, (4.6, 8.7, 13.4), (4.6, 8.7, 13.4), ()), (w, U3, U3[:2], U3[2:]), (s, (2.6, 6.5, 10.4, 14.3), (), (2.6, 6.5, 10.4, 14.3))):
        L = X.L; X.face(0, L, -2., .9, 0, 'enx3g'); hs = [op(u, .95, 2.7, 7.1, B, 2, (.62,), fr, .35, .1, None, **k) for u in big] + [op(u, 5.2, 1.5, 2.2, B, 2, (), fr, .2, .08, None, **k) for u in mid] + [op(u, 10.1, 1.5, 2., B, 1, (.5,), fr, .2, .08, None, **k) for u in tops] + ([op(1.2, .1, 1.3, 7.2, B, 1, (.6,), K, .7, .1, None, **k)] if X is n else []); [(delattr(H, 'fr'), setattr(H, 'pane', G1(H.w, H.h, 1, 2, (.13, .125, .12), **k))) for H in hs if H.y > 10.]; wall3(X, 0, L, .9, T, hs, B)
        for u in big if not b.lod else (): [X.box(u + t * 1.55 - .2, u + t * 1.55 + .2, .9, 8.35, 0, .1, Z, bottom=False) for t in (-1, 1)]; X.box(u - 1.75, u + 1.75, 8.05, 8.45, 0, .12, Z); X.box(u - 1.35, u + 1.35, 5., 5.4, -.35, .02, Z)
        for u in mid if not b.lod else (): X.box(u - 1., u + 1., 7.4, 7.75, 0, .08, Z); X.box(u - .95, u + .95, 5., 5.2, 0, .1, Z, bottom=False)
        for u in tops if not b.lod else (): X.box(u - .95, u + .95, 12.1, 12.4, 0, .08, Z); X.box(u - .9, u + .9, 9.95, 10.1, 0, .1, Z, bottom=False)
        [X.box(-.05, L + .05, y, y + h, 0, o, S_, always=h > .35) for y, h, o in ((8.95, .4, .16), (12.95, .3, .18), (13.75, .55, .32))]; b.lod or X.box(0, L, .8, 1., 0, .08, S_, bottom=False)
    c = (-1879.6, -59.6, -1866.2, -51.4); [b.side(*c, d).face(0, b.side(*c, d).L, 3.9, 5., 0, K) for d in 'nws']; b.top(rect(*c), 5., 'enx3x'); b.lod or (b.top(rect(*c), 3.9, 'enx1g', down=True), [b.box(x, -1., z, .35, 4.9, .35, K) for x in (-1879.2, -1873.) for z in (-59.2, -51.8)], [ftext(b.side(*c, d), 'HOTEL MONACO', b.side(*c, d).L / 2 + (1. if d == 'n' else 0), 4.2, .5, .03, 'enx2i', 'DejaVu Serif', 'bold', .045) for d in 'nw'], [F_.face(.2 + .5 * j, .3 + .5 * j, 3.95, 4.05, .02, 'lampglow') for F_ in (b.side(*c, 'n'), b.side(*c, 'w')) for j in range(int((F_.L - .3) / .5))])
    if not b.lod: X = w.p(.6, 0, 1.1); Y_ = b.side(-1868.1, -66.6, -1866.3, -66.4, 'n'); slab_(Y_, [(0, 6.1), (.9, 5.2), (1.8, 6.1), (.9, 7.)], -.2, .2, K); ftext(Y_, 'MONACO', .9, 6., .22, .02, 'enx2i', 'DejaVu Serif', 'bold', .03); Y_ = b.side(-1868.1, -66.6, -1866.3, -66.4, 's'); Y_.poly([(0, 6.1), (.9, 5.2), (1.8, 6.1), (.9, 7.)], .0, K); ftext(Y_, 'MONACO', .9, 6., .22, .02, 'enx2i', 'DejaVu Serif', 'bold', .03); [b.bar((-1870.5 - 2. * j, -.5, -67.4), (-1870.5 - 2. * j, 9.5, -67.4), .05, K, 5) for j in range(3)]
# ---------------------------------------------------------------- BMO, 142 East (way 595951267): two storeys of smooth orange-brown brick, one big opening at the north-east corner. North and west sides seen; east and south: plain.
def bmo(b):
    b.m = B = 'enx3o'; b.small = .4; low, g, T = 13.4, 16.4, 28.9; q = (-1423.25, -69.35, -1402.25, -37.4); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L, D = n.L, w.L; K = 'enx1k'; G_ = dict(lit=.25, blinds=.1, glass=BG, mirror=.4)
    flat(b, rect(*q), 28.1, T, B, 'roofwhite', .4); [F(b.side(*q, d), B, low, T) for d in 'es']; clad(b, (-1419., -37.4, -1409.6, -27.6), low, 21.4, B, 20.7, 'wse')
    wall3(n, 0, L, low, T, [Hole(7.7, 21., 11.6, 6.6, 0, 1.3 if not b.lod else .05, G1(1.45, 3.3, 8, 2, DK, lit=.2, glass=BG, mirror=.4) if False else None, B), Hole(5.7, g + .05, 7.6, 4.95, 0, 1.3 if not b.lod else .05, None, B)], B)
    d = -1.3 if not b.lod else .03; n.face(1.9, 13.5, 21., 27.6, d, 'dark', G1(1.45, 3.3, 1, 1, DK, **G_), 8, 2); n.face(1.9, 9.5, g + .05, 21., d, 'dark', G1(1.9, 4.95, 1, 2, DK, lit=.5, glass=(.17, .2, .22)), 4, 1); b.lod or n.box(1.9, 9.5, 20.8, 21.2, -1.3, -1.1, K)
    F(w, B, low, T)
    for u, y0 in ((10.2, 17.6), (21.2, 17.6), (28.6, 17.6)): w.face(u - 2., u + 2., y0, 27.2, .02, 'dark', G1(1.35, 3.2, 1, 1, DK, **{**G_, 'glass': (.3, .36, .38)}), 3, 3); b.lod or w.box(u - 2., u + 2., 22., 22.5, 0, .05, K)
    for X, u, y, h in ((n, 15.7, 19.8, 1.5), (w, 4., 25.1, 1.7)): X.box(u - 2.1 * h / 1.5, u + 2.1 * h / 1.5, y, y + h, 0, .15, 'enx2i', always=True); b.lod or (ftext(X, 'BMO', u - .8 * h / 1.5, y + .32 * h, h * .4, .17, 'enx1s', 'DejaVu Serif', 'bold', .03), X.disc(u + 1.35 * h / 1.5, y + h / 2, h * .36, .1, .18, 'enx3e', 14))
# ---------------------------------------------------------------- Gossip Kitchen, FICE in the Guthrie building and Gallenson's, 152 to 166 East (ways 595951500, 595951886, 595951846): one row. North fronts and the Guthrie's west wall seen; the backs plain.
def gallenson(b):
    b.m = B = 'enx3f'; b.small = .35; low = 13.6; zf = -69.65; K = 'enx1k'; x0, x1, x2, x3, x4 = -1392.05, -1381.95, -1365.65, -1363.9, -1343.2; W = 'enx2i'
    # Gossip
    q = (x0, zf, x1, -44.5); n = b.side(*q, 'n'); L = n.L; g = 16.15; clad(b, q, low, 21.3, 'enx3u', 20.4, 'ws'); n.face(0, L, 19.3, 21.3, 0, 'enx3b'); n.face(0, L, 20.2, 21.3, .03, 'enx3c'); n.face(0, L, low, 19.3, 0 if b.lod else -.3, K); bs = [(.35, 1.9), (2.35, 3.9), (4.35, 6.), (6.45, 8.3)]
    for a, c in bs: n.face(a, c, g + .35, 19.2, .02 if b.lod else -.27, 'dark', G1(c - a, 2.7, 1, 2, WH, lit=.65, blinds=.1, glass=(.18, .18, .17)), 1, 1)
    soffit(n, 0, L, 19.3, -.3, 'enx3b'); n.box(L - 1.3, L, low, 21.6, 0, .25, 'enx3r', always=True); n.box(3.6, 9.8, 19.4, 21., .1, .32, 'enx3h', always=True)
    if not b.lod: [n.box(u - .22, u + .22, low, 19.3, -.3, .03, W, bottom=False) for u in (.12, 2.12, 4.12, 6.22, 8.55)]; n.box(0, 8.6, low, g + .3, -.3, 0, 'enx3b', bottom=False); ftext(n, 'GOSSIP', 6.9, 20.05, .72, .34, W, 'DejaVu Serif', 'normal', .03); ftext(n, 'KITCHEN', 6.9, 19.7, .2, .34, W, 'Arial', 'bold', .04); [n.box(-7.5, L - 1.2, g + h, g + h + .16, 3.3, 3.36, 'enx2q') for h in (.2, .5, .8)]; [n.box(u, u + .12, g - .6, g + 1.05, 3.2, 3.36, 'enx2q', bottom=False) for u in (-7.5, -4.6, -1.7, 1.2, 4.1, 7., L - 1.3)]
    # Guthrie building
    q = (x1, zf, x2, -44.5); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L, D = n.L, w.L; T = 29.; g = 16.1; f1 = 20.3; clad(b, q, low, T, 'enx3t', 28.4, 'es'); UW = [1.9, 3.75, 5.6, 7.45, 8.85, 10.7, 12.55, 14.4]; k = dict(lit=.35, blinds=.4, glass=(.24, .28, .3)); RF = (.10, .09, .085)
    w.face(0, D, 20.4, T, 0, 'enx3t'); w.face(0, 9.4, 21.4, 28.6, .02, 'enx3r'); w.face(9.4, 10., 20.4, T, .01, B) if False else None; w.face(1.6, 7.6, 24.7, 25.8, .035, W); w.box(-.05, .5, 20.4, T, 0, .04, B, bottom=False)
    for u in (12.6, 16.6, 21.): w.face(u - .5, u + .5, 24.6, 26.5, .02, 'dark', G1(1., 1.9, 1, 2, WH, lit=.3, blinds=.5), 1, 1)
    b.lod or (ftext(w, 'GUTHRIE', 4.7, 27.3, 1.05, .03, W, 'Arial', 'black', .04), ftext(w, 'BICYCLE CO.', 4.7, 26.1, .92, .03, W, 'Arial', 'black', .04))
    n.face(0, L, f1, 24.2 if b.lod else 21., 0, B); hs = [op(u, 21.1, 1.05, 2.75, B, 1, (.5,), 'enx3d', .18, .07, None, 1, **k) for u in UW] + [op(u, 25.2, 1.05, 2., B, 1, (.5,), 'enx3d', .18, .07, None, **k) for u in UW]
    if b.lod: [n.face(1., L - 1., y, y + h, .02, 'dark', G1((L - 2.) / 8, h, 1, 2, lin('#58382f'), fw=.42, lit=.35), 8, 1) for y, h in ((21.2, 2.6), (25.2, 2.))]; n.face(0, L, 24.2, T, 0, B)
    else:
        wall3(n, 0, L, 21., T, hs, B); C = 'enx3w'
        for u in UW: P = [(u + r * math.cos(t), 23.32 + r * math.sin(t)) for r in (.55, .9) for t in [math.pi * j / 8 for j in range(9)]]; n.band(P[:9], P[9:], .1, C); n.box(u - .65, u + .65, 25.05, 25.2, 0, .1, C, bottom=False); n.box(u - .62, u + .62, 27.2, 27.42, 0, .06, C, bottom=False)
        [n.box(a, c, 23.1, 23.34, 0, .1, C) for a, c in zip([0.] + [u + .55 for u in UW], [u - .55 for u in UW] + [L])]; [n.box(u - .22, u + .22, 21., 28.2, 0, .12, B, bottom=False) for u in (.22, 6.55, 9.75, L - .22)]
    n.box(-.05, L + .05, 28.3, 28.75, 0, .45, 'enx3w', always=True); n.box(0, L, 27.75, 27.95, 0, .12, 'enx3w'); r = [(6.3, 28.75), (10., 28.75), (10., 29.4), (8.9, 30.), (8.6, 30.5), (7.7, 30.5), (7.4, 30.), (6.3, 29.4)]; slab_(n, r, 0, .2, B) if not b.lod else n.poly(r, .02, B); b.lod or (n.box(7.5, 8.8, 30.45, 30.65, 0, .3, 'enx3w'), n.box(6.1, 10.2, 29.35, 29.5, 0, .28, 'enx3w'))
    S_ = 'enx3w'; wall3(n, 0, L, low, f1, [op(8.15, g + .05, 2., 3.2, S_, 1, (), KF, .9, .08, None, 1, **k)] + [op(u, g + .45, a, 3.2, S_, 1, (.74,), KF, .22, .09, (.06, .14, .1), lit=.6, blinds=.05, glass=(.17, .18, .18)) for u, a in ((1.75, 1.7), (3.75, 1.6), (5.75, 1.7), (11., 2.1), (13.2, 1.3), (15., 1.9))], S_); n.box(-.05, L + .05, f1 - .15, f1 + .3, 0, .3, S_, always=True)
    if not b.lod:
        r_ = [(8.15 + r * math.cos(t), 18.35 + r * math.sin(t)) for r in (1.02, 1.45) for t in [math.pi * j / 10 for j in range(11)]]; n.band(r_[:11], r_[11:], .12, S_); [n.box(u - .25, u + .25, low, f1 - .15, 0, .14, S_, bottom=False) for u in (.3, 6.75, 9.65, L - .3)]
        for a, c in ((1.2, 6.4), (9.9, 15.6)): [n.box(a, c, g + h, g + h + .13, 3.1, 3.3, 'enx3x') for h in (.05, .85)]; m = int((c - a) / .22); [n.box(a + .22 * j + .05, a + .22 * j + .15, g + .15, g + .87, 3.15, 3.25, 'enx3x', bottom=False) for j in range(m)]; [n.box(u - .15, u + .15, g - .5, g + 1.1, 3.05, 3.35, 'enx3x', bottom=False) for u in (a, c)]
    # the narrow gate to Gallenson's, then the painted front: broad calm fields
    b.side(x2, zf + .6, x3, zf + 1., 'n').face(0, x3 - x2, low, 20.3, 0, K); C = 'enx3c'; q = (x3, zf - .1, x4, -32.7); n, w, e = b.side(*q, 'n'), b.side(*q, 'w'), b.side(*q, 'e'); L = n.L; T = 21.; g = 15.7; b.top(rect(*q), 20.2, 'roofwhite'); F(b.side(*q, 's'), 'enx3x', low, T); F(w, C, low, T); F(e, C, low, T)
    wall3(n, 0, L, low, T, [op(8.6, g + .05, 2.6, 2.7, C, 2, (), KF, .9, .08, None, lit=.6, glass=(.17, .17, .16))], C); n.box(5.2, 15.6, 19., 20.9, 0, .28, K, always=True); n.box(11.2, 17.6, 16.5, 18.5, 0, .06, 'enx1k', always=True); n.face(11.4, 17.4, 16.6, 18.4, .08, 'enx3h')
    BL_ = [([(0, 17.2), (1.2, 16.9), (2.4, 18.), (3.6, 18.2), (4.4, 19.4), (3., 20.2), (1.4, 19.6), (0, 20.1)], 'enx3q'), ([(2.8, 13.8), (5.8, 13.8), (6.4, 15.9), (5.4, 17.2), (3.9, 16.7)], 'enx3n'), ([(4.2, 20.), (5.2, 19.4), (5.2, 21.), (3.4, 21.)], 'enx3n'), ([(17.8, 18.6), (19.2, 18.), (L, 18.8), (L, 20.2), (18.6, 20.4)], 'enx3q'), ([(18.2, 15.4), (20.2, 15.8), (L, 17.4), (19.2, 17.6), (17.9, 16.8)], 'enx3n'), ([(10.8, 13.8), (16.2, 13.8), (15., 15.8), (12.2, 16.1)], 'enx3y'), ([(15.6, 19.2), (17.2, 18.9), (18., 20.2), (17., 21.), (15.6, 21.)], 'enx3y')]
    fields(n, BL_ if not b.lod else BL_[::3]); fields(e, [([(2., 14.), (9., 14.), (8., 17.), (4., 18.2)], 'enx3n'), ([(12., 17.), (18., 16.4), (21., 19.), (15., 20.4)], 'enx3q')]) if not b.lod else None
    if not b.lod: ltr(n, "GALLENSON'S", 10.4, 19.3, 1.15, .28, .06, W, None, 'DejaVu Serif', 'bold', .92, .02); [n.box(5.4 + .6 * j, 5.5 + .6 * j, 18.86, 18.96, .1, .2, 'lampglow') for j in range(17)]; n.box(0, L, 20.95, 21.1, -.3, .06, 'enx3x')
# ---------------------------------------------------------------- 218 South 200 East (way 1076463034): six storeys, stone foot, pale and dark panels, balconies set into the corners. North front and west wall seen; the East front belongs to 200 East: not seen here, plain; south: plain.
def flats218(b):
    b.m = W = 'enx3v'; D_ = 'enx3d'; b.small = .4; low, g, T, F1 = 12.2, 15., 40.3, 19.9; q = (-1340.65, -68.3, -1318.35, -22.1); n, w = b.side(*q, 'n'), b.side(*q, 'w'); L, D = n.L, w.L; H = (T - .8 - F1) / 6; k = dict(lit=.35, blinds=.4, glass=(.3, .42, .55), mirror=.3)
    flat(b, rect(*q), 39.6, T, W, 'roofwhite', .3); [F(b.side(*q, d), W, low, T) for d in 'es']; b.box(-1331., 39.6, -36., 9., 4.2, 12., D_); Y = [F1 + .55 + H * j for j in range(6)]; [F(X, 'enx3w', low, F1) for X in (w,)]
    R_ = [(4.6, 7.6), (15.6, 18.4)]; dp = 1.7
    def loggia(X, a, c):
        if b.lod: X.face(a, c, F1, T, 0, D_); return
        X.face(a, c, F1, T - .4, -dp, D_); X.face(a, c, T - .4, T, 0, D_); X.box(a, a + .02, F1, T - .4, -dp, 0, D_); X.box(c - .02, c, F1, T - .4, -dp, 0, D_); X.quad([(a, T - .4, -dp), (c, T - .4, -dp), (c, T - .4, 0), (a, T - .4, 0)], (0, -1, 0), D_)
        for y in Y: X.box(a, c, y - .55, y - .3, -dp, -.02, 'enx3h'); X.face(a + .5, c - .4, y - .28, y + 2.1, -dp + .03, 'dark', G1(c - a - .9, 2.4, 2, 1, (.6, .6, .58), **k), 1, 1); bars(X, [(a, -.08), (c, -.08)], y - .3, 1.05, 'enx1k', .14, .012, .03)
    u = 0.
    for a, c, m in ((0, 4.6, D_), (7.6, 15.6, W), (18.4, L, 'enx3x')): n.face(a, c, F1, T, 0, m)
    [loggia(n, a, c) for a, c in R_]
    for y in Y: [n.face(a, c, y, y + 1.75, .02, 'dark', G1((c - a) / 2, 1.75, 1, 1, DK, **k), 2, 1) for a, c in ((1., 3.8), (8.7, 11.), (12.3, 14.6))]; b.lod or n.face(11., 12.3, y, y + 1.75, .015, 'enx3h')
    n.face(0, L, low, F1, 0, 'enx3w'); [n.box(0, L, y, y + .25, 0, .1, 'enx3x', always=True) for y in (F1 - .15,)]
    for a, c in ((.6, 3.9), (4.7, 8.), (8.8, 11.6), (18.6, 21.6)): n.face(a, c, g + .2, 18.7, .02, 'dark', G1((c - a) / 2, 3.5, 1, 2, DK, lit=.55, glass=(.15, .16, .17)), 2, 1); b.lod or n.box(a - .1, c + .1, 18.8, 19., 0, .5, D_)
    b.lod or (n.box(13.4, 14.8, g + .1, 17.4, 0, .05, 'enx3h'), n.box(12.8, 15., 18.3, 19.1, 0, .06, 'enx3h'))
    # west wall: a plain panel with one tall pale board (no words modelled), balconies, then windows
    w.face(0, 10., F1, T, 0, 'enx3x'); w.face(1.6, 6.6, 26.2, 38.2, .03, 'enx1g'); w.face(1.75, 6.45, 26.35, 38.05, .04, 'enx3h'); loggia(w, 10., 13.4); w.face(13.4, D, F1, T, 0, 'enx3x')
    for y in Y[1 if not b.lod else 2:]: w.face(14.6, 14.6 + 6 * 5., y, y + 1.6, .02, 'dark', Pat(5., 1.6, 1.3, 3.1, .02, 1.58, .05, 0, 2, 1, .07, (.7, .7, .68), **dict(room=2, glass=k['glass'], mirror=.25, lit=.35, cool=.35, blinds=.4)), 6, 1)
en('x4p', '#867468', .8, 'concrete', 3., grime=.25); en('x4q', '#7f695c', .8, 'none', 3., course=1.2, block=2.4, joint=.012, js=.3, grime=.3); en('x4t', '#6f5d51', .75, 'metal', 2., grime=.25); en('x4w', '#a19b92', .7); en('x4g', '#87857f', .8, 'none', 3., course=1.3, block=2.6, joint=.01, js=.25, grime=.25); en('x4s', '#8d9296', .45, 'metal', 3., grime=.1); en('x4d', '#3a3e44', .5, 'metal', 2.); rc('x4b', '#514a46', '#46403d', .3, .3); en('x4h', '#a29d93', .8, 'none', 3., course=2.75, block=5.5, joint=.02, js=.35, grime=.2); en('x4r', '#8b867b', .6, 'none', 3., course=.34, block=40., joint=.07, js=.75, grime=.15); en('x4m', '#5a5c5d', .5, 'none', 3., course=.34, block=40., joint=.07, js=.7, grime=.15); en('x4e', '#6b231f', .5); en('x4i', '#d2cdc2', .6)
TG = (.36, .66, .64)
# ---------------------------------------------------------------- Marriott City Creek (way 31553521, tower 736884424): pink-tan concrete, green-blue glass set back between slabs. South side from the film, north and west sides from the Commons photograph of 2013; the east end plain but for its cap, which was seen, the low roofs behind from lidar, their north and east walls plain.
def marriott_cc(b):
    b.m = P = 'enx4p'; b.small = .4; low, g = 19., 21.8; q = (-1995.2, -375.8, -1905.2, -352.3); x0, z0, x1, z1 = q; B0, T = 32.4, 67.; H = (63.2 - B0) / 11; Y = [B0 + H * j for j in range(11)]
    b.top(rect(*q), 65.3, 'roofwhite'); b.lod or b.parapet(rect(*q), 65.3, T - 65.3, .4, P); b.box(-1951., 65.3, -367., 14., 5.6, 9., P)
    L = x1 - x0; BY = [(3.4, 11.6)] + [(14.2 + 8.8 * k, 14.2 + 8.8 * k + 7.6) for k in range(7)] + [(L - 11.6, L - 3.4)]; d = -1.2 if not b.lod else .0
    for X in (b.side(*q, 's'), b.side(*q, 'n')):
        X.face(0, L, 63.2, T, 0, P); X.face(0, L, B0 - 2.6, B0, 0, P); u = 0.
        for a, c in BY + [(L, L)]:
            X.face(u, a, B0, 63.2, 0, P); u = c
            if a == c: continue
            X.face(a, c, B0, 63.2, d + (.02 if b.lod else 0), 'dark', G1((c - a) / 3, H, 1, 1, (.55, .5, .46), fw=.22 if b.lod else .07, lit=.3, blinds=.4, glass=TG, mirror=.42), 3, 11)
            if b.lod: continue
            soffit(X, a, c, 63.2, -1.2, P)
            for e, s_ in ((a, 1), (c, -1)): X.quad([(e, B0, -1.2), (e, B0, 0), (e, 63.2, 0), (e, 63.2, -1.2)], X.N(s_, 0, 0), P)
            for y in Y: X.quad([(a, y + .55, -1.2), (c, y + .55, -1.2), (c, y + .55, 0), (a, y + .55, 0)], (0, 1, 0), 'enx4w'); X.face(a, c, y - .1, y + .55, 0, 'enx4w'); X.quad([(a, y - .1, 0), (c, y - .1, 0), (c, y - .1, -1.2), (a, y - .1, -1.2)], (0, -1, 0), P)
    for X in (b.side(*q, 'w'), b.side(*q, 'e')):
        F(X, P, B0 - 3., T); X.box(-.6, X.L + .6, 63.4, T, 0, 1.6, P, always=True)
        if X.n[0] > 0: continue
        X.face(X.L / 2 - .8, X.L / 2 + .8, B0 + 1., 62.8, .02, 'dark', G1(1.6, (61.8 - B0) / 11, 1, 1, (.45, .38, .33), fw=.2, lit=.3, glass=TG), 1, 11); b.lod or ftext(X, 'Marriott', X.L / 2, 64.4, 1.7, 1.62, 'enx4e', 'DejaVu Sans', 'bold', .03)
    # the low storeys: pink piers, dark bays, a sloping metal roof
    b.top([(-2000.6, -413.8), (-1900., -414.4), (-1900., z0), (-1995.2, z0), (-1995.2, -365.4), (-2000.6, -365.4)], 31.8, 'roofwhite'); F(b.side(-2000.6, -414., -1900., -365., 'n'), P, low, 31.8); E_ = b.side(-1905., -414.4, -1900.1, -350.6, 'e'); F(E_, P, low, 28.4); b.side(-1905.2, -414.4, -1900.1, z0, 'e').face(0, 38.6, 28.4, 31.8, 0, P); b.top(rect(x1, z0, -1900.1, -350.6), 28.4, 'roofwhite')
    s = b.side(-1996.9, z1, -1900.1, -350.5, 's'); W_ = b.side(-2000.6, -413.9, -1990., -365.4, 'w'); F(b.side(-1996.9, z1, -1990., -350.5, 'w'), P, low, 27.6)
    b.quad([(-1996.9, 27.6, -350.5), (x1, 27.6, -350.5), (x1, 30.4, z1), (-1996.9, 30.4, z1)], (0, 1, .7), 'enx4t'); F(b.side(-2000.6, -370., -1995.2, -365.4, 's'), P, low, 31.8); W_.quad([(0, 27.6, .02), (W_.L, 27.6, .02), (W_.L, 31.8, -5.), (0, 31.8, -5.)], W_.N(0, 1.2, 1.), 'enx4t'); W_.face(0, W_.L, 27.4, 27.62, .02, P)
    for X, hs in ((s, [(6., 13.4, 0), (16.4, 23.8, 0), (26.8, 34.2, 0), (37.2, 44.6, 0), (48., 55., 1), (57.5, 64.5, 1), (67., 74., 1), (76.5, 83.5, 1), (86., 93.5, 1)]), (W_, [(2., 13., 2), (17., 24.4, 0), (27.4, 34.8, 0), (37.8, 45.2, 0)])):
        X.face(0, X.L, 26., 27.6, 0, 'enx4q'); X.face(0, X.L, low, 26., 0 if b.lod else -.9, 'enx4q')
        u = 0.
        for a, c, t in hs + [(X.L, X.L, 0)]:
            b.lod or X.box(u, a, low, 26., -.9, 0, 'enx4q', bottom=False); u = c
            if a == c: continue
            o = .02 if b.lod else -.87; t == 0 and X.face(a, c, g + 1., 25.8, o, 'dark', G1((c - a) / 3, 3., 1, 1, (.09, .08, .07), lit=.5, glass=(.15, .16, .16)), 3, 1); t == 2 and X.face(a, c, g - .2, 25.9, o, 'enx1k'); t == 1 and X.face(a, c, g, 25.8, o, 'enx4t')
        b.lod or X.quad([(0, 26., 0), (X.L, 26., 0), (X.L, 26., -.9), (0, 26., -.9)], (0, -1, 0), P)
    b.lod or (ltr(s, 'Marriott', 21., 26.3, .95, .05, .1, 'enx4e', None, 'DejaVu Sans', 'bold', 1., .02), ltr(W_, 'Marriott', 25., 26.3, .95, .05, .1, 'enx4e', None, 'DejaVu Sans', 'bold', 1., .02))
# ---------------------------------------------------------------- City Creek car park entrance (way 415547800): a strip of blue glass held out over round columns, the ramp at the east end. South and west fronts seen; north and east: plain.
def cc_ramp(b):
    b.m = W = 'enx4g'; b.small = .4; low, g, T = 20.2, 22.9, 35.; q = (-1880.3, -386.9, -1849.35, -351.5); x0, z0, x1, z1 = q; s, w = b.side(*q, 's'), b.side(*q, 'w'); L, D = s.L, w.L; K = 'enx1k'
    flat(b, rect(*q), 34.2, T, W, 'roofwhite', .4); [F(b.side(*q, d), W, low, T) for d in 'ne']; clad(b, (-1885.5, -386.9, x0, -378.2), low, 34.2, W, None, 'nws')
    for X, a, c in ((s, 0, L - 1.6), (w, D - 17., D)):
        X.face(0, X.L, 32.2, T, 0, W); X.face(a, c, 28., 32.2, .35 if not b.lod else .02, 'dark', G1((c - a) / round((c - a) / 2.1), 4.2, 1, 1, (.12, .15, .18), fw=.05, lit=.15, blinds=0., glass=BG, mirror=.45), round((c - a) / 2.1), 1)
        if not b.lod: X.quad([(a, 32.2, .35), (c, 32.2, .35), (c, 32.2, 0), (a, 32.2, 0)], (0, 1, 0), W); X.quad([(a, 28., .35), (c, 28., .35), (c, 28., -3.), (a, 28., -3.)], (0, -1, 0), 'enx2a')
    w.face(0, D - 17., low, 32.2, 0, W); s.face(L - 1.6, L, low, 32.2, 0, W)
    d = -3. if not b.lod else 0; s.face(0, L - 1.6, low, 28., d, K); w.face(D - 17., D, low, 28., d, K); s.face(4.5, 17., g, 27.6, d + .03, 'dark', G1(2.5, 4.6, 1, 2, DK, lit=.5, glass=(.15, .17, .18)), 5, 1); w.face(D - 15., D - 4., g, 27.6, d + .03, 'dark', G1(2.75, 4.6, 1, 2, DK, lit=.5, glass=(.15, .17, .18)), 4, 1)
    if not b.lod: [b.lathe(x, z, [(.42, 20.6), (.42, 28.)], W, 12) for x, z in ((x0 + .7, z1 - .7), (x0 + 6.2, z1 - .7), (x0 + 11.7, z1 - .7), (x0 + 17.2, z1 - .7), (x0 + .7, z1 - 8.), (x0 + .7, z1 - 15.))]; X = b.side(x0 + 18.2, z1 - 3., x1, z1, 'w'); X.face(0, 3., low, 28., 0, W)
    s.box(18.6, L - 1.6, 26.9, 27.9, -.3, .1, W, always=True); s.box(L + .1, L + 1.1, 25.4, 27.8, .6, .9, 'enx1s', always=True)
    b.lod or (ltr(s, 'CITY CREEK', 24.6, 27.1, .62, .1, .06, 'enx4i', None, 'DejaVu Serif', 'bold', 1.1, .03), ftext(s, 'P', L + .6, 26., 1.2, .92, 'enx4i', 'Arial', 'bold', .03))
# ---------------------------------------------------------------- The Regent (way 157327544 with its parts 425352410, 537184737): tower with a bowed glass side to the west, a dark blue shaft and open balconies on the south, two silver podiums. South and west from the film and two Commons photographs; east side of the tower: the photograph of 2013; north: plain.
def regent(b):
    b.m = S_ = 'enx4s'; K = 'enx4d'; b.small = .5; low, g = 21., 24.2; T = 103.4; T2 = 97.6; gl = dict(lit=.2, blinds=.2, glass=BG, mirror=.4); fl = 3.42
    OUT = [(-1706.4, -399.9), (-1711., -399.9), (-1713.1, -395.2), (-1714.9, -390.7), (-1716.7, -384.5), (-1717.6, -377.), (-1717., -369.9), (-1715.7, -363.8), (-1713.6, -358.5), (-1710.4, -353.6), (-1705.9, -355.6)]
    IN_ = [(-1706.4, -399.9), (-1708., -395.3), (-1709.2, -389.3), (-1710.1, -383.8), (-1710.4, -377.9), (-1710.1, -371.9), (-1709., -365.7), (-1707.4, -359.9), (-1705.9, -355.6)]
    if b.lod: OUT = [OUT[i] for i in (0, 1, 4, 6, 8, 9, 10)]; IN_ = [IN_[i] for i in (0, 4, 8)]
    b.top(OUT, T2, 'roofwhite'); y0 = 43.6; n = 16; H = (T2 - 1. - y0) / n
    for p, r in zip(OUT, OUT[1:]):
        w = b.wall(r, p) if b.wall(p, r).n[0] > 0 else b.wall(p, r)
        w.face(0, w.L, 41., T2 - 1., 0, 'dark', G1(w.L / max(1, round(w.L / 1.7)), (T2 - 1. - 41.) / n, 1, 1, (.5, .53, .56), fw=.09, **gl), max(1, round(w.L / 1.7)), n); w.face(0, w.L, T2 - 1., T2, 0, S_)
        if not b.lod: [w.quad([(0, y0 + H * j, .28), (w.L, y0 + H * j, .28), (w.L, y0 + H * j, 0), (0, y0 + H * j, 0)], (0, 1, 0), S_) or w.face(0, w.L, y0 + H * j - .25, y0 + H * j, .28, S_) for j in range(n)]
    for p, r in zip(IN_, IN_[1:]): w = b.wall(p, r); w = w if w.n[0] < 0 else b.wall(r, p); w.face(0, w.L, T2, T, 0, S_)
    MAIN = IN_[:-1] + [(-1705.9, -355.6), (-1703.8, -352.), (-1693.4, -355.4), (-1688.3, -356.5), (-1688.1, -400.)]; b.top(MAIN, T, 'roofwhite')
    sh = b.wall((-1703.8, -352.), (-1693.4, -355.4)); sh = sh if sh.n[1] > 0 else b.wall((-1693.4, -355.4), (-1703.8, -352.)); a_ = b.wall((-1705.9, -355.6), (-1703.8, -352.)); a_ = a_ if a_.n[0] < 0 else b.wall((-1703.8, -352.), (-1705.9, -355.6))
    a_.face(0, a_.L, low, T + 1.2, 0, S_); Lh = sh.L; m = 5.6
    sh.face(0, m, g + 5., T + 1.2, 0, 'dark', G1(1.4, (T - 3.8 - g) / 22, 1, 1, (.06, .09, .14), fw=.05, lit=.15, blinds=.1, glass=(.13, .26, .46), mirror=.35), 4, 22); sh.face(0, m, low, g + 5., 0, K)
    # balconies on the right half of the south side
    d = -1.7 if not b.lod else 0.; sh.face(m, Lh, low, T, d, 'enx1g'); N = 23; hh = (T - g) / N; sh.face(m + .5, Lh - .4, g + .4, T - .6, d + .03, 'dark', G1((Lh - m - .9) / 3, (T - 1. - g) / N, 1, 1, (.5, .53, .55), fw=.09 if not b.lod else .2, **gl), 3, N)
    if not b.lod:
        for j in range(5, N): y = g + hh * j; sh.box(m, Lh + .5, y - .22, y, d, .5, S_, sides=True); sh.quad([(m, y, .48), (Lh + .5, y, .48), (Lh + .5, y + 1.05, .48), (m, y + 1.05, .48)], sh.N(), 'dark', G1(1.7, 1.05, 1, 1, (.4, .45, .5), lit=0., blinds=0., glass=(.4, .55, .65), mirror=.4))
        X = b.wall((-1693.4, -355.4), (-1693.4, -357.4)); X = X if X.n[0] < 0 else b.wall((-1693.4, -357.4), (-1693.4, -355.4))
    e = b.side(-1700., -400., -1688.2, -356.5, 'e'); e.face(0, e.L, 40., T, 0, 'dark', G1(e.L / 14, (T - 40.) / 18, 1, 1, (.5, .53, .55), fw=.16, **gl), 14, 18); F(b.side(-1711., -399.95, -1688.1, -380., 'n'), S_, low, T2 if False else T); g_ = b.side(-1693.4, -360., -1688.3, -355.95, 's'); g_.face(0, 5.1, 40., T, -.02, 'dark', G1(1.7, hh, 1, 1, (.5, .53, .55), fw=.16, **gl), 3, 18)
    b.box(-1698., T, -378., 12., 1.6, 30., K); flat_ = [(-1706.6, -398.), (-1690., -398.), (-1690., -357.), (-1701.5, -354.)]; b.top(flat_, T + 1.62, 'roofwhite')
    # podiums: silver frames, two storeys of windows under a deep band of louvres
    W1, W2 = (-1732., -400., -1704., -350.), (-1691.6, -390.3, -1674.75, -354.05)
    b.top(rect(-1732., -400., -1704.9, -350.), 43.6, 'roofwhite'); b.top(rect(W2[0], W2[1], W2[2], W2[3]), 43.6, 'roofwhite'); F(b.side(*W1, 'n'), S_, low, 43.6); F(b.side(*W1, 'w'), S_, low, 43.6); F(b.side(-1706., -352.5, -1704.9, -350., 'e'), S_, low, 43.6); F(b.side(-1690., *W2[1:], 'n'), S_, low, 43.6)
    def pod(X, a, c, k, top=43.9):
        p = (c - a) / k; X.face(a, c, 42.4, top, 0, S_)
        X.face(a, c, low, 42.4, 0 if b.lod else -.6, S_)
        for y0, y1, r in ((g + .3, 29.4, 1), (30.4, 35.6, 2), (36.8, 42.4, 2)): X.face(a, c, y0, y1, .02 if b.lod else -.57, 'dark', G1(p / 4, (y1 - y0) / r, 1, 1, (.42, .45, .48), fw=.07, lit=.35, blinds=.2, glass=(.22, .3, .38), mirror=.25), 4 * k, r)
        if b.lod: return
        for j in range(k + 1): u = a + p * j; X.box(max(a, u - .45), min(c, u + .45), low, 42.4, -.6, 0, S_, bottom=False)
        X.box(a, c, 29.4, 30.4, -.6, 0, S_); X.box(a, c, 35.6, 36.8, -.6, 0, S_); [X.box(a, c, y, y + .12, -.3, -.12, K) for y in (39.9, 40.4, 40.9, 41.4, 41.9)]
    s1 = b.side(*W1, 's'); pod(s1, 0, 27.1, 3); s2 = b.side(*W2, 's'); pod(s2, 0, s2.L, 2); e2 = b.side(*W2, 'e'); pod(e2, 0, e2.L, 4)
    c = (-1690.6, -390.4, -1673.6, -352.8); [F(b.side(*c, d_), S_, 43.7, 44.6) for d_ in 'sewn']; b.top(rect(*c), 44.6, 'roofwhite'); b.lod or b.top(rect(*c), 43.7, S_, down=True)
    if not b.lod:
        ltr(s2, 'BRIO', s2.L / 2, 29.6, .95, .02, .1, 'enx4i', None, 'DejaVu Serif', 'bold', 1.1, .02)
        for X, a, c in ((s2, .4, s2.L - .4), (e2, 18., e2.L - .4)):
            n = 2 * round((c - a) / 1.) + 1
            for j in range(n): u0, u1 = a + (c - a) * j / n, a + (c - a) * (j + 1) / n; M = 'enx1k' if j % 2 == 0 else 'enx2i'; X.quad([(u0, 27.6, 1.7), (u1, 27.6, 1.7), (u1, 29.2, .05), (u0, 29.2, .05)], X.N(0, 1.6, 1.6), M); X.face(u0, u1, 27.3, 27.6, 1.7, M)
# ---------------------------------------------------------------- Cheesecake Factory and the white wall east of it (ways 230153664, 1025251117), with the red steel gate of Regent Street. South and west fronts seen; the rounded north-west side: plain brick.
def cheesecake(b):
    b.m = B = 'enx4b'; b.small = .4; low, g, T = 20.8, 23.8, 47.; K = 'enx1k'; P = [(-1634., -351.1), (-1657.4, -351.), (-1656.8, -375.9), (-1654., -389.6), (-1654.7, -394.1), (-1647.7, -404.4), (-1640.4, -408.3), (-1631.7, -412.7), (-1614., -414.6), (-1614., -407.2), (-1633.7, -407.3)]
    b.top(P, 46., 'roofwhite'); b.lod or b.parapet(cw(P), 46., 1., .4, B); ws = {round(w.L, 1): w for w in b.walls(cw(P))}
    q = (-1657.4, -376., -1634., -351.05); s, w = b.side(*q, 's'), b.side(*q, 'w')
    for X in b.walls(cw(P)):
        c = X.p(X.L / 2, 0)
        if X.n[1] > .9 and c[2] > -352 or X.n[0] < -.9 and c[2] > -377: continue
        if X.n[0] > .9 and c[2] > -407: continue
        F(X, B, low, T)
    fr = DK; gl = dict(lit=.35, blinds=.25, glass=(.24, .33, .42), mirror=.25)
    for X, k in ((s, 5), (w, 4)):
        L = X.L; p = L / k; X.face(0, L, 44.3, T, 0, B); X.box(-.1, L + .1, 46.5, 47., 0, .3, B, always=True); X.box(0, L, 31., 32.6, -.5, .02, B, always=True) if not b.lod else X.face(0, L, 31., 32.6, 0, B); X.face(0, L, low, 44.3, 0 if b.lod else -.5, B); soffit(X, 0, L, 44.3, -.5, B)
        r = 3 if X is s else 4
        for y0, y1, v in ((g + .3, 28.2, 1), (28.4, 31., 1), (32.6, 44.3, 3)): X.face(.6, L - .6, y0, y1, .02 if b.lod else -.47, 'dark', G1((L - 1.2) / k / r, (y1 - y0) / v, 1, 1, fr, fw=.09 if not b.lod else .16, **gl), k * r, v)
        if b.lod: [X.face(max(0, p * j - .8), min(L, p * j + .8), low, 47.6, .03, B) for j in range(k + 1)]; continue
        for j in range(k + 1): a, c = max(0, p * j - .8), min(L, p * j + .8); X.box(a, c, low, 47.6, -.5, .2, B, bottom=False); X.box(max(0, a - .1), min(L, c + .1), 47.6, 47.9, -.5, .35, 'enx4w')
        for j in range(k):
            wing(X, p * j + 1., p * (j + 1) - 1., 27.4, 28.6, 1.1, K, .3)
            if X is s or j < 2: X.poly(ell(p * j + .0 + (0 if j else .8), 30.2, .3, .7, 8), .24, 'enx4w') if j else None
        u = p * (2.5 if X is s else 2.5); X.box(u - 4.6, u + 4.6, 31.1, 32.5, .02, .22, B); ltr(X, 'The Cheesecake Factory', u, 31.25, 1.05, .24, .08, 'redglow', None, 'DejaVu Serif', 'bold', .74, .03)
    # the plain wall: eight levels of white panels, small dark louvres
    q = (-1633.95, -407.3, -1612., -351.65); X = b.side(*q, 's'); [F(b.side(*q, d), 'enx4h', low, 64.6) for d in 'swe']; F(b.side(*q, 'n'), 'enx4h', low, 64.6); flat(b, rect(*q), 64., 64.6, 'enx4h', 'roofwhite', .3)
    for u in (7.4, 15.):
        for y in range(5): b.lod or X.face(u - .9, u + .9, 32.4 + 5.6 * y, 34.2 + 5.6 * y, .02, 'enx2a')
    # gate of Regent Street: three concrete columns, a steel beam with rolled ends
    if not b.lod:
        z = -344.6; [b.box(x, 22., z, 1.0, 5.4, 1.0, 'enx1g') for x in (-1658.6, -1654.6, -1650.6)]; X = b.side(-1660.6, z - .2, -1648.6, z + .2, 's'); X.box(.6, 11.4, 27.4, 27.7, -.4, 0, 'enx4e')
        for u, r, t0, t1 in ((3., 1.05, -90, 200), (6.2, 1.25, -90, 220), (9.2, .95, -90, 200)):
            R = [[(u + (r - .32 * k) * (1 - .18 * j / 10) * math.cos(math.radians(t0 + (t1 - t0) * j / 10)), 27.7 + r + (r - .32 * k) * (1 - .18 * j / 10) * math.sin(math.radians(t0 + (t1 - t0) * j / 10))) for j in range(11)] for k in (0, 1)]; X.band(R[1], R[0], 0, 'enx4e'); X.edge(R[0], -.4, 0, 'enx4e', closed=False); Y_ = b.side(-1660.6, z - .2, -1648.6, z + .2, 'n'); f = lambda t: (12. - t[0], t[1]); Y_.band([f(t) for t in R[0]], [f(t) for t in R[1]], 0, 'enx4e')
# ---------------------------------------------------------------- Harmons, 135 East (way 172543260): ribbed metal over white stone, a glass stair at the corner, one long window strip. South front and south-west corner from film and photograph; the west side above the lower wing, north and east: plain.
def harmons(b):
    b.m = R_ = 'enx4r'; W = 'enx4h'; M = 'enx4m'; K = 'enx1k'; b.small = .4; low, g, T = 19.6, 22.6, 40.2; q = (-1471.25, -422.9, -1406.2, -351.9); x0, z0, x1, z1 = q; s, w = b.side(*q, 's'), b.side(*q, 'w'); L, D = s.L, w.L
    b.top(rect(*q), 39.6, 'roofwhite'); F(b.side(*q, 'n'), M, low, T); X = b.side(*q, 'e'); F(X, M, low, T); clad(b, (-1483.5, -428.7, x0, -362.4), low, 38., W, 37.6, 'nws'); clad(b, (x1, -400.6, -1395.6, -358.1), low, 30.2, M, 29.8, 'nse'); X = b.side(-1483.5, -428.7, x0, -362.4, 's'); X.face(0, X.L, 27.8, 38., .06, R_); w.face(0, D - 10.5, 37., T, 0, R_)
    # corner block, glass stair with the upright words
    w.face(D - 10.5, D, low, 27.4, 0, W); w.face(D - 10.5, D - .5, 27.4, T, 0, R_); w.face(D - 5.2, D - 4.7, 29., 37.4, .02, K); s.face(0, 7., low, 39.6, -.3 if not b.lod else 0, 'dark', G1(1.4, 3.4, 1, 1, (.4, .42, .43), lit=.55, blinds=0., glass=(.26, .33, .36), mirror=.25), 5, 5); b.lod or (w.box(D - .5, D, low, T, -.02, .02, 'enx4s'), s.box(0, .2, low, 39.6, -.3, .02, 'enx4s', bottom=False), s.box(6.8, 7., low, 39.6, -.3, 0, 'enx4s', bottom=False))
    if not b.lod: s.box(2.3, 4.7, 27.2, 38.6, -.28, -.2, 'enx2a'); [ftext(s, t, 0, 0, .1, 0, K) for t in ()]
    c = (x0 - 1.4, -371., -1452., z1 + 1.6); [F(b.side(*c, d), 'enx4w', 40.2, 40.7) for d in 'nesw']; b.top(rect(*c), 40.7, 'roofwhite'); b.lod or b.top(rect(*c), 40.2, 'enx4w', down=True); s.face(0, 7., 39.6, 40.2, 0, K)
    # the long front
    a = 7.; j_ = 23.4; s.face(a, j_, low, 27., 0, W); s.face(a, j_, 27., 39.4, .1, R_); s.face(j_, L, 26.8, 28.8, .1, M); s.face(j_, L, 30.9, 39.2, .1, M); s.face(j_, L, 28.8, 30.9, 0.02 if b.lod else -.25, 'dark', G1(1.5, 2.1, 1, 1, DK, lit=.4, blinds=.1, glass=(.2, .24, .27)), round((L - j_) / 1.5), 1); s.face(a, L, 39.2, T, -.3 if not b.lod else 0, K); s.box(a, L + .3, 40.1, 40.5, -1., .3, M, always=True)
    s.face(j_, L - 9.5, low, 26.8, -.4 if not b.lod else 0, K); s.face(j_ + .2, L - 9.7, g + .1, 26.4, -.37 if not b.lod else .02, 'dark', G1(2., 3.7, 1, 1, DK, lit=.6, blinds=0., glass=(.17, .2, .21)), round((L - 9.5 - j_) / 2.), 1); s.face(L - 9.5, L, low, 26.8, 0, W); s.face(a + 9., a + 14.4, 24.6, 25.2, .02, K)
    if not b.lod:
        for y0, y1 in ((26.8, 28.8), (30.9, 39.2)): s.quad([(j_, y0, .1), (L, y0, .1), (L, y0, -.4), (j_, y0, -.4)], (0, -1, 0), M)
        s.quad([(j_, 28.8, .1), (L, 28.8, .1), (L, 28.8, -.3), (j_, 28.8, -.3)], (0, 1, 0), M); s.quad([(a, 27., .1), (j_, 27., .1), (j_, 27., 0), (a, 27., 0)], (0, -1, 0), R_); s.box(j_ - 1., j_ + 9., 26.6, 26.9, 0, 1.5, 'enx4w'); s.box(15.4, 23., 37.3, 39.6, .1, .16, R_); ltr(s, 'HARMONS', 19.2, 38.1, 1.35, .16, .14, 'enx4i', None, 'DejaVu Serif', 'bold', .86, .02); s.box(15.6, 22.8, 37.35, 37.95, .1, .24, 'enx4e'); ftext(s, 'NEIGHBORHOOD GROCER', 19.2, 37.5, .32, .26, 'enx4i', 'Arial', 'bold', .04)
rc('x5k', '#3a3230', '#2f2927', .3, .3); en('x5p', '#a06a80', .7); en('x5w', '#969289', .75, 'plaster', 3., grime=.3); rc('x5v', '#36322d', '#2c2926', .25, .3); en('x5b', '#4a3a2e', .9, 'plaster', 3., grime=.35); en('x5c', '#a5a095', .75, 'plaster', 4., grime=.2); en('x5g', '#4a614d', .85, 'plaster', 4., grime=.2); en('x5s', '#8ea3ad', .85, 'plaster', 4., grime=.2); en('x5e', '#79684f', .85, 'plaster', 4., grime=.2); en('x5r', '#694439', .95, 'stone', 1.6, course=.5, block=.95, joint=.025, js=.6, grime=.35); en('x5t', '#6c4a3e', .85, 'plaster', 3., grime=.3); rc('x5m', '#4a3a34', '#40322d', .35, .3); en('x5f', '#66584d', .75, 'none', 3., course=1.6, block=3.2, joint=.012, js=.3, grime=.2); en('x5u', '#1d3358', .6); en('x5q', '#1f8d85', .6); en('x5a', '#76716a', .75, 'concrete', 3., grime=.25); en('x5z', '#8f887a', .8, 'none', 3., course=.7, block=1.4, joint=.012, js=.3, grime=.3); en('x5i', '#cdb98a', .6)
# ---------------------------------------------------------------- Why Kiki, Topshelf and The Ivy, 69 to 51 West (ways 1318861636, 1318861635, 227685828): one row, north fronts seen; backs, and the west side of Why Kiki: plain.
def kiki(b):
    b.m = K = 'enx5k'; BKK = 'enx1k'; b.small = .35; low = 19.; zf = -310.6; g = 21.3; x0, x1, x2, x3 = -1984., -1965., -1949.55, -1928.1
    b.top(rect(x0, -286., x0 + .01, zf + 24.6), 30., BKK) if False else None
    for q, R, T, m, d in (((x0, zf, x1, -286.), 30.6, 31.3, K, 'ws'), ((x1, zf, x2, -279.5), 35.8, 36.7, 'enx5w', 's'), ((x2, zf, x3, -291.8), 30.9, 31.5, 'enx5v', 'es'), ((-1936.9, -291.8, x3, -279.2), 25., 25.4, 'enx5v', 'esw')):
        b.top(rect(*q), R, 'roofwhite'); b.lod or b.parapet(rect(*q), R, T - R, .3, m); [F(b.side(*q, e), m if e != 's' else 'enx2a', low, T) for e in d]
    for d, z in (('w', -286.), ('e', -291.8)): X = b.side(x1, zf, x2, z, d); X.face(0, X.L, 30.6, 36.7, 0, 'enx5m')
    b.side(x1, -286., x2, -279.5, 'w').face(0, 6.5, low, 36.7, 0, 'enx5m'); b.side(x1, -291.8, x2, -279.5, 'e').face(0, 12.3, low, 36.7, 0, 'enx5m')
    # Why Kiki
    n = b.side(x0, zf, x1, -286., 'n'); L = n.L; n.face(0, L, 26.4, 31.3, 0, K); n.face(0, L, low, 24.5, -.3 if not b.lod else 0, BKK); n.box(0, L, 24.5, 26.4, -.3, .18, 'enx5p', always=True); wins(n, [2.1 + 3.7 * k for k in range(5)], (27.4,), 1.5, 2.1, 2, 2, DK, wc='#3a3230', sill='enx5v', lit=.3)
    [n.face(a, c, g - .1, 24.2, .02 if b.lod else -.27, 'dark', G1((c - a) / 3, 3., 1, 1, DK, lit=.65, glass=(.17, .16, .16)), 3, 1) for a, c in ((.7, 6.), (7.3, 11.6), (12.9, 18.3))]; b.lod or (ltr(n, 'WHY KIKI', L / 2, 24.9, 1.05, .19, .05, BKK, None, 'Comic Sans MS', 'bold', 1.35, .02), n.box(0, L, 31.05, 31.3, -.3, .12, BKK), [n.box(u - .25, u + .25, low, 24.5, -.3, 0, K, bottom=False) for u in (.35, 6.65, 12.25, L - .35)])
    # Topshelf: pale moulded front, two wide windows in threes with a flat bow, a row of narrow ones above
    W = 'enx5w'; n = b.side(x1, zf, x2, -279.5, 'n'); L = n.L; k = dict(lit=.35, blinds=.35); n.face(0, L, 25.6, 26.6, 0, W); U2 = (4., 11.45); U3 = [u + t for u in U2 for t in (-2.1, 0, 2.1)]
    if b.lod: n.face(0, L, 26.6, 36.7, 0, W); [n.face(.8, L - .8, y, y + h, .02, 'dark', G1((L - 1.6) / m, h, 1, 1, lin('#969289'), fw=f, lit=.35), m, 1) for y, h, m, f in ((27.1, 3.4, 2, .5), (32., 2.5, 6, .5))]
    else:
        wall3(n, 0, L, 26.6, 36.7, [op(u, 27., 5.4, 3.7, W, 3, (.68,), 'enx5w', .35, .16, None, 2 if False else 0, **k) for u in U2] + [op(u, 32., 1.35, 2.5, W, 1, (.55,), 'enx5w', .25, .1, None, **k) for u in U3], W)
        for y, h, o in ((25.6, .3, .2), (26.5, .22, .35), (30.95, .35, .16), (31.55, .2, .24), (34.95, .25, .12), (35.5, .6, .4), (36.1, .6, .75)): n.box(-.02, L + .02, y, y + h, 0, o, W)
        n.dentils(0, L, 35.2, 35.5, 0, .35, .22, .45, W); [n.box(u - .38, u + .38, 26.6, 35., 0, .14, W, bottom=False) for u in (.5, L / 2, L - .5)]; [n.box(u - .2, u + .2, 31.75, 34.9, 0, .1, W, bottom=False) for u in (2.95, 5.05, 10.4, 12.5)]
    n.face(0, L, low, 25.6, 0, BKK) if b.lod else wall3(n, 0, L, low, 25.6, [op(11.6, g + .3, 5.6, 2.9, BKK, 3, (), KF, .3, .08, None, lit=.55, glass=(.16, .16, .15)), op(4., g, 5.6, 3.9, BKK, 3, (.7,), KF, .5, .1, None, lit=.5, glass=(.16, .16, .15))], BKK); b.lod or (ftext(n, 'TOPSHELF', 11.6, 24.7, .55, .02, 'enx2i', 'Arial', 'black', .03), [n.box(u - .3, u + .3, low, 25.6, 0, .2, W, bottom=False) for u in (.3, L / 2, L - .3)])
    # The Ivy
    V = 'enx5v'; n = b.side(x2, zf, x3, -291.8, 'n'); L = n.L; n.face(0, L, 25.2, 31.5, 0, V); n.face(.5, L - .5, 26.9, 29.5, .01, 'enx5b'); n.face(0, L, low, 25.2, 0 if b.lod else -.3, V); wins(n, [1.6 + 2.62 * k for k in range(8)], (27.4,), 1.15, 1.55, 1, 1, DK, .03, wc='#4a3a2e', sill=V, lit=.4)
    BY = [(.6, 4.6), (5.2, 7.2), (7.8, 13.6), (14.2, L - .6)]; [n.face(a, c, g + (.1 if c - a < 3 else .5), 24.6, .02 if b.lod else -.27, 'dark', G1((c - a) / max(1, round((c - a) / 1.8)), 3., 1, 1, DK, lit=.6, glass=(.18, .19, .17)), max(1, round((c - a) / 1.8)), 1) for a, c in BY]
    if not b.lod:
        [n.box(a, c, low, 25.2, -.3, 0, V, bottom=False) for a, c in ((0, .6), (4.6, 5.2), (7.2, 7.8), (13.6, 14.2), (L - .6, L))]; n.box(0, L, 24.6, 25.2, -.3, .05, V); n.box(0, L, 31.2, 31.5, -.3, .15, V)
        for u in (3., 10.7, 17.6): X = [n.p(u, 25.6, 0), n.p(u, 25.95, .3), n.p(u, 25.9, .75), n.p(u, 25.55, .85)]; [b.bar(a, c, .025, 'enx5w', 4) for a, c in zip(X, X[1:])]; P_ = n.p(u, 0, .85); b.lathe(P_[0], P_[2], [(.24, 25.32), (.06, 25.58)], 'enx5w', 8)
# ---------------------------------------------------------------- Dinwoodey Building, 37 West (way 1004511261): a smooth pale box held out over the footway storey, three glass block windows. North front seen; the west wall a calm field of slopes and sky; east and south: plain.
def dinwoodey(b):
    b.m = C = 'enx5c'; b.small = .4; low, g, T, y0 = 19.6, 22.2, 48.6, 27.6; q = (-1911.95, -309.9, -1892.25, -274.9); n, w, e, s = (b.side(*q, d) for d in 'nwes'); L, D = n.L, w.L
    flat(b, rect(*q), 47.6, T, C, 'roofwhite', .4); n.face(0, L, y0, T, 0, C); F(s, 'enx2a', low, T); F(e, C, low, T); w.face(0, D, y0, T, 0, C)
    d = 3.2 if not b.lod else 0.; w.face(d, D, low, y0, 0, 'enx5m'); n.face(0, L, low, y0, -d, 'enx1k'); n.face(1.2, L - 1.2, g + .1, 26.4, -d + .02, 'dark', G1((L - 2.4) / 6, 4.1, 1, 1, DK, lit=.55, glass=(.16, .17, .18)), 6, 1); b.lod or (b.top(rect(q[0], q[1], q[2], q[1] + d), y0, C, down=True), [b.box(x, low, -309.2, .55, y0 - low, .55, 'enx1k') for x in (-1911.4, -1902.1, -1892.8)])
    for u in (3.4, 9.85, 16.3): n.face(u - 2.3, u + 2.3, 31.8, 36.8, .02, 'dark', G1(.46, .5, 1, 1, (.42, .42, .4), fw=.035 if not b.lod else .02, lit=.25, blinds=0., glass=(.4, .42, .4), mirror=.12), 10, 10); b.lod or (n.box(u - 2.4, u + 2.4, 31.6, 31.8, 0, .06, C, bottom=False), n.face(u - .7, u + .7, 29.7, 30.3, .02, 'enx2a'))
    G_, S_, E_ = 'enx5g', 'enx5s', 'enx5e'; fields(w, [([(0, y0 + 9.), (D, y0 + 5.), (D, T), (0, T)], S_), ([(0, y0), (D, y0), (D, y0 + 6.), (D - 9., y0 + 11.), (D - 17., y0 + 8.), (8., y0 + 14.), (0, y0 + 11.)], G_), ([(6., y0), (24., y0), (20., y0 + 4.), (13., y0 + 5.5)], E_), ([(D - 12., T - 5.), (D - 6., T - 6.4), (D - 1.5, T - 4.6), (D - 4., T - 2.6), (D - 9., T - 2.4)], 'enx5c')])
# ---------------------------------------------------------------- The Brownstone, 22 East, and Priority Dispatch, 110 Regent Street (ways 431093728, 224509151), wall to wall. North fronts seen, with the blue glass north-east corner; east wall of the tower beyond the corner and both backs: plain.
def brownstone(b):
    b.m = S_ = 'enx5r'; T_ = 'enx5t'; b.small = .35; low, g = 20.4, 23.45; q = (-1711., -310.25, -1699.5, -285.8); n = b.side(*q, 'n'); L = n.L; T = 40.9; K = 'enx1k'; k = dict(lit=.35, blinds=.35, glass=(.24, .28, .3)); fr = 'enx5b'
    flat(b, rect(*q), 39.4, T, 'enx5m', 'roofwhite', .4); [F(b.side(*q, d), 'enx5m', low, T) for d in 'sw']; m = 6.2; hs = []
    for y, h, arch in ((28.3, 2.7, 0), (32.1, 2.6, 0), (35.8, 2.7, 1)): hs += [op(1.5, y, .9, h, S_, 1, (.5,), fr, .3, .08, None, arch, **k), op(3.1, y, .9, h, S_, 1, (.5,), fr, .3, .08, None, arch, **k), op(5.6, y, 1.2, h, S_, 1, (.5,), fr, .3, .08, None, arch, **k), op(8.9, y, 2.4, h, S_, 3 if arch else 2, (.6,), fr, .3, .08, None, arch, **k)]
    if b.lod: F(n, S_, low, T); [n.face(.7, L - .7, y, y + 2.6, .02, 'dark', G1((L - 1.4) / 4, 2.6, 1, 2, lin('#694439'), fw=.6, lit=.35), 4, 1) for y in (28.3, 32.1, 35.8)]; n.face(7.2, 10.6, 24.4, 27.2, .02, 'dark')
    else:
        wall3(n, 0, L, low, T, hs + [op(8.9, 24.3, 2.9, 3.1, S_, 1, (.74,), K, .3, .09, (.1, .2, .12), lit=.55, blinds=.05, glass=(.16, .16, .15)), op(5.6, g + .75, 1.5, 3.1, S_, 1, (.7,), K, .8, .09, None, 1, **k), op(2.3, 24.3, 1.6, 2.6, S_, 2, (.7,), K, .3, .08, (.08, .16, .1), 1, **k)], S_)
        for y, h, o in ((27.65, .35, .22), (31.35, .3, .16), (35.1, .3, .16), (38.75, .3, .18), (40.3, .6, .45)): n.box(-.03, L + .03, y, y + h, 0, o, T_)
        for u, a in ((1.5, .9), (3.1, .9), (5.6, 1.2), (8.9, 2.4)):
            r = a / 2; P = [(u + rr * math.cos(t), 38.5 - r + rr * math.sin(t)) for rr in (r + .03, r + .3) for t in [math.pi * j / 10 for j in range(11)]]; n.band(P[:11], P[11:], .1, T_); [n.box(u - r - .12, u + r + .12, y, y + .28, 0, .1, T_) for y in (31., 34.7)]; [n.box(u - r - .1, u + r + .1, y - .18, y, 0, .12, T_, bottom=False) for y in (28.3, 32.1, 35.8)]
        r = .75; P = [(5.6 + rr * math.cos(t), g + 3.85 - r + rr * math.sin(t)) for rr in (.8, 1.2) for t in [math.pi * j / 10 for j in range(11)]]; n.band(P[:11], P[11:], .14, T_); [n.box(u - .26, u + .26, low, 38.7, 0, .16, S_, bottom=False) for u in (.26, 7.05, L - .26)]; n.box(7.7, 10.1, 24.45, 25.05, -.28, -.2, K); ftext(n, 'BROWNSTONE', 8.9, 24.6, .3, -.18, 'enx2i', 'Arial', 'bold', .03); stairs(n, 4.7, 6.5, g - .1, g + .7, .02, 1.3, T_); [b.bar(n.p(u, g + 1.7, .1), n.p(u, g + .95, 1.5), .03, K, 4) or b.bar(n.p(u, g - .3, 1.5), n.p(u, g + .95, 1.5), .03, K, 4) for u in (4.65, 6.55)]
        n.box(L - .9, L, 27.9, T, .0, .04, 'enx5m', bottom=False)
    # Priority Dispatch: stone frame, bronze glass
    q = (-1699.5, -310.85, -1674.95, -275.6); x0, z0, x1, z1 = q; n, e, w, s = (b.side(*q, d) for d in 'news'); L = n.L; T = 64.; FR = 'enx5f'; flat(b, rect(*q), 60.3, T if False else 61.2, FR, 'roofwhite', .4); X = b.side(x0, z0, x1, z1, 'w'); X.face(0, X.L, 39.5, 61.2, 0, FR); X.face(X.L - .6, X.L, low, 61.2, 0, FR); b.side(x0, -285.8, x1, z1, 'w').face(0, z1 + 285.8, low, 39.5, 0, FR); F(s, FR, low, 61.2)
    cz = 4.4; e.face(cz, e.L, low, 61.2, 0, FR); bl = dict(lit=.25, blinds=.15, glass=BG, mirror=.42); H = 3.95; Y0 = 28.6; N = 8; d = -.9 if not b.lod else 0.
    e.face(0, cz, 27.6, 61.2, 0, 'dark', G1(cz / 3, H, 1, 1, DK, **bl), 3, 8); n.face(0, cz, 27.6, 61.2, 0, 'dark', G1(cz / 3, H, 1, 1, DK, **bl), 3, 8)
    n.face(cz, L, 27.4, 61.2, d, FR); C_ = [cz + .5 + (L - cz - 1.) * j / 3 for j in range(4)]
    for j in range(N):
        y = Y0 + H * j; t = y + H - 1.15 if j < N - 1 else 60.; n.face(cz + 1., L - 1., y, t, d + .02, 'dark', G1((L - cz - 2.) / 12, t - y, 1, 2, (.13, .1, .08), fw=.06, lit=.4, blinds=.3, glass=(.24, .19, .15), mirror=.16), 12, 1)
        if not b.lod: n.box(cz, L, t if j < N - 1 else 60., Y0 + H * (j + 1) if j < N - 1 else 61.2, -.9, 0, FR)
    n.box(cz - .3, L, 27.2, Y0, -.9, .25, FR, always=True); [n.box(max(cz, u - .55), min(L, u + .55), low, 61.2, -.9, .02, FR, bottom=False, always=True) for u in C_]
    o = -1.4 if not b.lod else 0.; n.face(0, L, low, 27.4, o, FR); n.face(cz + 1., C_[2] - .6, g, 27., o + .03, 'dark', G1(2.2, 3.5, 1, 1, (.13, .1, .08), lit=.5, glass=(.2, .18, .16)), 6, 1); n.face(C_[2] + .7, L - 1.1, 23.5, 27., o + .03, 'dark', G1(2., 3.5, 1, 1, (.13, .1, .08), lit=.4, glass=(.18, .2, .22)), 3, 1); n.face(.3, cz, g - .1, 27., o + .03, 'dark', G1(2., 3.5, 1, 1, DK, lit=.4, glass=(.2, .28, .34)), 2, 1); e.face(0, cz, low, 27.6, 0 if b.lod else -.01, 'enx1k')
    n.face(C_[2] + .7, L - 1.1, 23.2, 24.1, o + .06, 'enx5u')
    if not b.lod:
        b.top(rect(x0, z0, x1, z0 + 1.4), 27.35, FR, down=True); ltr(n, 'Priority Dispatch', C_[1] + .6, 27.45, 1., .26, .08, 'enx2i', None, 'Arial', 'bold', 1., .02); u = (C_[2] + L) / 2; ftext(n, 'SALT LAKE CITY', u + 1.6, 23.7, .26, o + .08, 'enx2i', 'Arial', 'bold', .03); ftext(n, 'POLICE DEPARTMENT', u - 1.4, 23.7, .26, o + .08, 'enx2i', 'Arial', 'bold', .03); [ftext(n, c, u + .15, 26.4 - .26 * i, .2, o + .08, 'enx2i', 'Arial', 'bold', .04) for i, c in enumerate('CENTRAL')]
    b.box(-1669.2, 22., -312.2, 1.3, 6.2, .45, 'enx5q')
# ---------------------------------------------------------------- The Capital Grille, 40 East (way 227854249): grey-tan bands with long window strips, the ground storey set back under a dark steel canopy. North and west fronts seen, the south and east plain.
def grille(b):
    b.m = A_ = 'enx5a'; K = 'enx1k'; b.small = .4; low, g, T = 20.2, 23.1, 37.6; q = (-1660.85, -312.75, -1618.6, -287.); x0, z0, x1, z1 = q; n, w = b.side(*q, 'n'), b.side(*q, 'w'); b.top(rect(*q), 37.1, 'roofwhite'); b.lod or b.parapet(rect(*q), 37.1, .5, .3, A_); F(b.side(*q, 's'), A_, low, T)
    e = (x1, -310.4, -1613.95, -287.); b.top(rect(*e), 37.1, 'roofwhite'); [F(b.side(*e, d), A_, low if d != 'n' else 27.7, T) for d in 'nes']; b.side(*q, 'e').face(0, 2.4, 27.7, T, 0, A_)
    for X, k in ((n, 5), (w, 3)):
        L = X.L; p = L / k; [X.face(0, L, a, c, 0, A_) for a, c in ((27.7, 28.8), (31.7, 33.), (35.9, T))]; d = -.45 if not b.lod else 0.
        for y0, y1 in ((28.8, 31.7), (33., 35.9)):
            X.face(0, L, y0, y1, d, 'dark', G1(p / 4, 1.45, 1, 1, (.2, .21, .22), lit=.3, blinds=.2, glass=(.38, .46, .52), mirror=.38), 4 * k, 2)
            b.lod or (X.quad([(0, y0, 0), (L, y0, 0), (L, y0, d), (0, y0, d)], (0, 1, 0), A_), X.quad([(0, y1, d), (L, y1, d), (L, y1, 0), (0, y1, 0)], (0, -1, 0), A_))
        for j in range(k + 1): a, c = max(0, p * j - .45), min(L, p * j + .45); X.box(a, c, 28.7, 36., -.45, -.0, A_, bottom=False, always=True)
        o = -1.6 if not b.lod else 0.; X.face(0, L, low, 27.7, o, K); X.face(.8, L - .8, g + .1, 26.7, o + .03, 'dark', G1((L - 1.6) / (4 * k), 3.5, 1, 1, DK, lit=.65, blinds=.05, glass=(.18, .18, .17)), 4 * k, 1)
        X.box(-1.5 if X is w else 0, L + (0 if X is w else 1.5), 27., 27.35, -.2, 1.5, 'enx3d', always=True); b.lod or [X.box(max(0, p * j - .4), min(L, p * j + .4), low, 27.7, -1.6, -.05, 'enx5z', bottom=False) for j in range(k + 1)]
    if not b.lod:
        b.top(rect(x0, z0, x1, z0 + 1.6), 27.7, 'enx3d', down=True); X = b.side(*e, 'n'); ltr(n, 'THE CAPITAL GRILLE', 17., 27.4, .75, 1.3, .06, 'enx5i', None, 'DejaVu Serif', 'bold', 1., .03); ltr(n, 'THE CAPITAL GRILLE', 5.6, 36.25, .85, .02, .06, K, None, 'DejaVu Serif', 'bold', 1., .03); X.box(3.6, 4.65, low, 27.7, -1., 0, 'enx5z'); b.top(rect(e[0], e[1], e[2], e[3]), 27.7, A_, down=True)
    b.side(e[0], -305., e[2], e[3], 'n').face(0, e[2] - e[0], low, 27.7, 0, 'enx5z')
# ================================================================ 300 South (Broadway) between West Temple and 200 East: film IsA4qHy9Gss 2846 to 2964 s; from Wikimedia Commons "Heber M Wells Building, SLC, UT, NW side 2024-09-01.jpg",
# "Broadway Media Building, SLC, UT west side 2024-09-01.jpg", "Broadway Media Building, SLC, UT, NE corner 2024-09-01.jpg" (all Xnatedawgx, CC BY-SA 4.0) and "50w broadway slc.jpg" (Ricardo630, CC BY-SA 4.0, 2015).
en('x6w', '#a9a69d', .8, 'plaster', 3., grime=.3); en('x6g', '#4f5152', .85, 'none', 3., course=.2, block=.4, joint=.008, js=.25, grime=.3); en('x6h', '#323436', .7); en('x6b', '#6f7678', .85, 'plaster', 3., grime=.35); en('x6d', '#2e2825', .85, 'plaster', 3., grime=.3); en('x6r', '#7a2028', .7); en('x6s', '#424548', .7, 'none', 3., course=.12, block=40., joint=.02, js=.5, grime=.2); en('x6y', '#c4bca3', .7); en('x6gp', '#8f8b82', .8, 'plaster', 3., grime=.3); en('x6o', '#c06a22', .7)
en('x6c', '#7f7a70', .85, 'concrete', 3., grime=.35); en('x6k', '#1d1e20', .6); en('x6p', '#83888c', .35, 'metal', 2., grime=.1); en('x6m', '#5d6063', .5, 'metal', 2., course=1.6, block=2.4, joint=.02, js=.4, grime=.15); en('x6f', '#6b6760', .7); en('x6u', '#96603a', .45); en('x6n', '#4c443d', .75, 'plaster', 3., grime=.25); en('x6z', '#34393d', .75, 'none', 3., course=.6, block=1.2, joint=.012, js=.35, grime=.25)
rc('x6q', '#6b6050', '#615748', .35, .3); en('x6e', '#9a907b', .8, 'plaster', 3., course=3.6, block=40., joint=.02, js=.3, grime=.3); en('x6j', '#94948f', .85, 'none', 3., course=2., block=3.35, joint=.02, js=.35, grime=.3); en('x6a', '#8d8d89', .85, 'concrete', 3., grime=.35); en('x6i', '#4f382f', .85, 'plaster', 3., grime=.25); rc('x6l', '#3b302b', '#332a26', .35, .35); en('x6v', '#7b7a74', .85, 'concrete', 3., grime=.45); en('x6x', '#9f9780', .8, 'plaster', 3., grime=.3); en('x6t', '#26282a', .55, 'none', 3., course=.6, block=1.2, joint=.012, js=.3, grime=.15)
FR6 = (.42, .44, .45); LG = (.42, .60, .55)
def ringw(b, P): return [b.wall(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def glz(w, a, c, y0, y1, o, n, m, g, fr=DK, **k): w.face(a, c, y0, y1, o, 'dark', G1((c - a) / n, (y1 - y0) / m, 1, 1, fr, glass=g, **k), n, m)
def under(w, a, c, y0, y1, d, m, n, dk=(.10, .11, .12), ends=(1, 1), lit=.4):
    """A storey set back under the wall: glass at the depth d, a soffit and the two returns."""
    if w.s.lod: w.face(a, c, y0 - 2., y0, 0, m); return glz(w, a, c, y0, y1, 0, n, 1, dk, lit=lit)
    w.face(a, c, y0 - 2., y0, -d, m); glz(w, a, c, y0, y1, -d, n, 1, dk, lit=lit); soffit(w, a, c, y1, -d, m)
    for u, e, s in ((a, ends[0], 1), (c, ends[1], -1)): e and w.quad([(u, y0 - 2., 0), (u, y0 - 2., -d), (u, y1, -d), (u, y1, 0)], w.N(s, 0, 0), m)
# ---------------------------------------------------------------- State Liquor and Wine Store, 167 East and 179 East (ways 1313099156, 595952037, 595951151): one row. South fronts seen; the east wall on 200 East, the backs and the west side of the store: plain.
def liquor(b):
    b.m = K = 'enx1k'; b.small = .35; low, g = 9.7, 11.7; W = 'enx6w'; I = 'enx2i'
    q = (-1386.6, 99.2, -1366.9, 131.55); T = 21.7; s = b.side(*q, 's'); L = s.L; flat(b, rect(*q), 21.1, T, 'enx6d', 'roofwhite', .4); F(b.side(*q, 'e'), 'enx6d', 14., T); F(b.side(*q, 'n'), 'enx1g', low, T); F(b.side(*q, 'w'), K, low, T)
    s.face(0, L, low, g + .3, 0, K); s.face(0, L, g + .3, T, 0, K); glz(s, .15, L, g + .3, T - .5, .03, 12, 4, (.13, .22, .19), (.004, .005, .005), mirror=.32, lit=.12, fw=.05); s.box(0, L, T - .5, T, 0, .18, W, always=True)
    ltr(s, 'State Liquor & Wine Store', L / 2 + 1.3, T + .04, 1.02, .02, .1, I, None, 'DejaVu Serif', 'bold', 1., .03, fit=16.2)
    a = (-1392.2, 99.2, -1386.6, 127.3); clad(b, a, low, 21.3, K, 21., dirs='nsw'); X = b.side(*a, 's'); glz(X, .5, 5.4, g + .1, 15.6, .02, 4, 1, (.10, .12, .12), lit=.3); slabq(b, (-1392.6, 127.3, -1386.4, 132.4), 15.9, 16.6, 'enx6k'); b.lod or ftext(X, '151', 1.1, 14.2, .4, .04, I, 'Arial', 'bold', .04)
    # 167 East: the grey shop, Michael Berry, the shuttered shop with the pale sign box
    q = (-1366.9, 107.6, -1341.6, 132.35); T = 17.9; s = b.side(*q, 's'); L = s.L; G_ = 'enx6g'; flat(b, rect(*q), 16.6, T, G_, 'roof', .35); F(b.side(*q, 'n'), G_, low, T); F(b.side(*q, 'e'), G_, 15., T); F(b.side(*q, 'w'), G_, low, T); s.face(0, L, low, T, 0, G_)
    s.face(.45, 5.9, 14.1, 14.9, .02, K); s.face(.45, 5.9, g - .3, 14.1, .03, 'enx6b'); s.box(0, 6.4, 15., 15.35, 0, .16, 'enx6h', always=True)
    s.box(6.4, 17.2, 15.2, T - .08, 0, .1, 'enx6h', always=True); s.box(6.4, 17.2, 14.75, 15.2, 0, .05, G_)
    if not b.lod:
        ftext(s, 'Michael Berry', 11.9, 16.35, 1.05, .12, I, 'Segoe Script', 'normal', .02); ftext(s, 'GALLERY OF CUSTOM FRAMING', 12.4, 15.62, .3, .12, I, 'Arial', 'bold', .05)
        for u in (8.1, 13.3): s.face(u, u + 1.15, g, 14.05, .02, 'enx6b'); s.face(u + .02, u + 1.13, g + .02, 14.02, .03, G_)
    s.box(17.2, L, 14.55, 15.55, 0, .14, 'enx6r', always=True); s.box(17.35, L - .3, 15.6, T + .15, 0, .5, 'enx6y', always=True); s.face(17.5, L - .3, g - .3, 14.55, .02, 'enx6s')
    for u in (17.2, L - .3): s.box(u, u + .3, low, 14.55, 0, .12, 'enx6r', bottom=False)
    b.lod or [s.face(18.3, 20., 16.15 + .45 * k, 16.42 + .45 * k, .52, 'enx6o') for k in range(3)]
    # 179 East: white, the wide shutter, then black shop glass under two small framed boards; the painted name begins with RU and was not read
    q = (-1341.6, 109.1, -1316.35, 132.3); T = 17.5; s = b.side(*q, 's'); L = s.L; flat(b, rect(*q), 16.6, T, W, 'roof', .35); [F(b.side(*q, d), W, low, T) for d in 'new']; d = .3 if not b.lod else -.02
    wall3(s, 0, L, low, T, [Hole(6.2, g + .3, 10.7, 2.9, 0, .3, None, W), Hole(18.8, g + .4, 11.9, 2.75, 0, .3, None, W)] if not b.lod else [], W); s.face(.85, 11.55, g + .3, 14.9, -d + .01, 'enx6s'); glz(s, 12.85, 24.75, g + .4, 14.85, -d + .01, 5, 1, (.10, .11, .11), lit=.35)
    if not b.lod:
        s.face(12.22, 12.3, g, T, .01, 'enx6h')
        for u in (14.2, 15.9): s.box(u - .6, u + .6, 15.1, 16., 0, .05, 'enx1g'); s.face(u - .5, u + .5, 15.2, 15.9, .06, W)
# ---------------------------------------------------------------- Broadway Center parking (way 1082159555): decks, the round steel corner with its two tubes, blue glass over the black front of Copper Common. South and east seen; north and west: plain.
def bcpark(b):
    b.m = C = 'enx6c'; K = 'enx6k'; P_ = 'enx6p'; b.small = .4; low, g = 9.9, 12.1; x0, z0, x1, z1 = -1440.3, 75.3, -1402.75, 132.15; r = 5.; cx, cz = x1 - r, z1 - r; ys = [18.9 + 3.26 * k for k in range(6)]; h = 1.45; T = ys[5] + h
    k_ = 8 if not b.lod else 3; A = [(cx + r * math.cos(math.pi / 2 * k / k_), cz + r * math.sin(math.pi / 2 * k / k_)) for k in range(k_ + 1)]; R = [(x0, z0), (x1, z0)] + A + [(x0, z1)]; b.top(R, 35.4, 'roofwhite'); b.lod or b.parapet(R, 35.4, T - 35.4, .35, C)
    e, s = b.wall((x1, z0), (x1, cz)), b.wall((cx, z1), (x0, z1)); D, L = e.L, s.L; F(b.side(x0, z0, x1, z1, 'n'), C, low, T); F(b.side(x0, z0, x1, z1, 'w'), C, low, T)
    decks(e, .9, D, ys, h, T, C, [9.5, 18., 26.5, 35., 43.5], .7); e.face(0, D, low, ys[0], 0, C); [e.face(a, c, g, 17.2, .03, m) for a, c, m in ((1.2, 10.5, K), (13., 24., 'enx1k'))]; e.box(0, .9, low, T, -1.4, 0, C, always=True) if not b.lod else e.face(0, .9, low, T, 0, C)
    decks(s, 7., L - .95, ys[3:], h, T, C, [15.2, 23.4], .7); s.box(L - .95, L, 17.6, T, -1.4, 0, C, always=True) if not b.lod else s.face(L - .95, L, 17.6, T, 0, C)
    glz(s, 7., L - .95, 17.6, ys[3], .02, 8, 7, BG, FR6, mirror=.45, lit=.08, fw=.05); q = (x0, 122., x0 + 7., z1 + .05); [b.side(*q, d).face(0, 7. if d in 'ns' else z1 - 121.95, 35.4 if d != 's' else 17.6, 37.9, 0, C) for d in 'nesw']; b.top(rect(*q), 37.9, 'roofwhite'); glz(b.side(*q, 's'), 0, 7., 17.6, 37.7, .02, 3, 13, BG, (.6, .62, .63), mirror=.45, lit=.08, fw=.06)
    # ground floor: black, the pale sign board at its west end, a black screen before the terrace
    s.face(0, L, low, 17.6, 0, K); glz(s, .6, L - .6, g + .2, 15.8, .03, 12, 1, (.08, .08, .08), lit=.45); s.box(8.9, L, 16.1, 17.6, 0, .25, K, always=True); s.box(.2, 8.9, 16., 17.6, 0, .32, 'enx6f', always=True); b.lod or ltr(s, 'COPPER COMMON', 4.55, 16.42, .72, .32, .05, 'enx6u', None, 'DejaVu Serif', 'bold', 1., .02, fit=7.6); s.box(11., L - 1., g - .5, g + 1., 1.7, 1.76, 'enx1k')
    # the round corner: steel panels, rings, two upright tubes, the bright band above the shop front
    n = 9; Q = (0, math.pi / 2); b.lathe(cx, cz, [(4.6, 17.6), (4.6, T - 1.5)], 'enx6m', n, *Q); b.lathe(cx, cz, [(4.6, T - 1.5), (r, T - 1.5), (r, T)], C, n, *Q); b.lathe(cx, cz, [(r, low), (r, 16.1), (5.25, 16.1), (5.25, 17.6)], K, n, *Q); b.lathe(cx, cz, [(4.6, 17.65), (5.3, 17.65), (5.3, 18.95), (4.6, 18.95)], P_, n, *Q)
    if not b.lod:
        [b.lathe(cx, cz, [(4.62, y), (4.82, y), (4.82, y + .12), (4.62, y + .12)], 'enx1g', n, *Q) for y in (21.6, 24.4, 27.2, 30., 32.8)]
        [b.lathe(cx + 4.45 * math.cos(t), cz + 4.45 * math.sin(t), [(.72, 18.95), (.72, T - 1.5)], P_, 10) for t in (.72, 1.12)]
# ---------------------------------------------------------------- Gallivan parking (way 172283998): six cream decks over a row of shops with a long flat canopy; Spitz at the west end. South front seen; west: the sign on its post only; north and east: plain.
def gallpark(b):
    b.m = C = 'enx6gp'; K = 'enx1k'; P_ = 'enx6p'; I = 'enx2i'; b.small = .4; low, g = 11.2, 13.4; q = (-1700.2, 77., -1605.85, 132.1); x0, z0, x1, z1 = q; ys = [18.1 + 3. * k for k in range(6)]; h = 1.5; T = 34.6; s = b.side(*q, 's'); L = s.L; p = 9.4
    b.top(rect(*q), 33.4, 'roofwhite'); b.lod or b.parapet(rect(*q), 33.4, 1.2, .35, C); [F(b.side(*q, d), C, low, T) for d in 'new']; s.face(0, L, low, ys[0], 0, 'enx1g'); decks(s, 0, 84.6, ys, h, T, C, [p * j for j in range(1, 9)], .95)
    b.lod or [s.face(p * j - .47, p * j + .47, y + .25, y + 1.2, .01, 'enx6n') for j in range(1, 9) for y in ys[1:]]
    # stair at the east end behind glass, the brown end pier, the hanging Wells Fargo Center sheet
    s.face(84.6, 91.6, ys[0], T, 0, C); glz(s, 85.3, 91., g + .3, 17.2, .02, 4, 2, LG, FR6, lit=.4); glz(s, 85.6, 90.8, 18.9, 21.4, .02, 4, 1, (.55, .62, .62), FR6, lit=.4); s.box(91.6, L, low, T, 0, .3, 'enx6n', always=True)
    s.box(74.5, 86.3, 22.7, 34., .1, .28, 'enx1s', always=True); b.lod or (ftext(s, 'WELLS FARGO', 80.4, 26.4, 1.25, .3, I, 'Arial', 'bold', .04), ftext(s, 'CENTER', 78.4, 24.5, 1.25, .3, I, 'Arial', 'bold', .04))
    # the row of shops: (from, to, kind)
    for a, c, t in ((1.6, 6.6, 'd'), (8., 26., 'g'), (27., 34.4, 'd'), (35.2, 42., 'd'), (43., 57.4, 'g'), (58.4, 68., 'g'), (69., 77., 'g'), (78., 84.2, 'd')):
        if t == 'd': s.face(a, c, g - .3, 17.3, .02, K)
        else: glz(s, a, c, g + .25, 17.2, .03, round((c - a) / 1.9), 1, (.10, .11, .11), lit=.55); s.face(a, c, g - .6, g + .25, .03, K)
    b.lod or [s.box(p * j - .5, p * j + .5, low, ys[0], 0, .3, C, bottom=False) for j in range(1, 9)]
    for a, c in ((8.4, 41.4), (43.6, 84.)): s.box(a, c, 17.72, 17.95, 0, 2.7, 'enx1g', always=True); b.lod or (s.box(a, c, 17.6, 18.08, 2.7, 2.95, P_), [b.bar(s.p(u, 19.2, 0), s.p(u, 18., 2.3), .05, P_, 4) for u in [a + 1. + (c - a - 2.) * k / 5 for k in range(6)]])
    s.box(13.4, 19.4, 18.1, 19.35, 2.45, 2.6, I, always=True); s.box(59., 65.2, 18.1, 18.95, 2.45, 2.6, K); s.box(35.4, 41.8, 16.5, 17.25, .02, .15, K); s.box(.2, .42, 22., 26.6, .15, 1.75, I, always=True)
    if not b.lod:
        ftext(s, 'S P I T Z', 16.4, 18.42, .72, 2.62, 'enx3e', 'Arial', 'normal', .02); ftext(s, 'BOBA', 60.7, 18.3, .5, 2.62, I, 'Arial', 'bold', .04); ftext(s, 'GURU', 63.3, 18.3, .5, 2.62, 'enx2y', 'Arial', 'bold', .04); ftext(s, "CLEARANCE 6'10\"", 38.6, 16.72, .34, .17, I, 'Arial', 'bold', .05)
        for u in (28.4, 45.): s.box(u, u + 1., 15.3, 16.9, .3, .36, 'enx1s'); ftext(s, 'P', u + .5, 16.3, .42, .38, I, 'Arial', 'bold', .04)
        s.box(8.6, 18.6, g - .5, g + 1.05, 2.9, 2.96, K); t = lambda j: .5 if j // 4 % 2 else -.25; [s.poly([(8.7 + .62 * j, g + .05), (9. + .62 * j, g + .05), (9. + .62 * j + t(j), g + 1.), (8.7 + .62 * j + t(j), g + 1.)], 2.97, 'enx6o' if j % 2 else I) for j in range(1, 15)]; [s.box(u, u + .1, g - .4, g + 2.6, 2.85, 2.95, 'enx3e' if k % 2 else 'enx1s', bottom=False) for k, u in enumerate((8.6, 11.9, 15.2, 18.5))]
    clad(b, (-1695.1, 68.4, -1624.2, 77.), low, 21.7, C, 21.4, 'new'); clad(b, (-1686., 70.2, -1674., 78.2), 21.4, 42., C, 41.7, roof='roofwhite')
# ---------------------------------------------------------------- Broadway Media Building, 50 West (way 35967063): a tan brick slab with ten strips of dark glass between cream fins on its long sides, a cream bay with dark glass on the ends; two storeys at the corner with Ruth's Chris. After the photographs of 2015 and 2024; the poster is left out.
def bmedia(b):
    b.m = B = 'enx6q'; E = 'enx6e'; b.small = .45; low, g = 10.8, 13.; q = (-1951.95, 86.3, -1929.8, 129.5); T = 60.3; NG = (.15, .165, .19); Z = 'enx6z'; gk = dict(lit=.2, mirror=.32, fw=.04); TF = (.05, .05, .055); I = 'enx6k'
    b.top(rect(*q), 59.3, 'roofwhite'); b.lod or b.parapet(rect(*q), 59.3, 1., .4, B); W = {d: b.side(*q, d) for d in 'nesw'}; rows_ = 22 if not b.lod else 11
    for d in 'ew':
        X = W[d]; D = X.L; a, c = 4.2, D - 4.2; p = (c - a) / 10; F(X, B, low, T)
        if b.lod: X.face(a, c, 13.4, 56.3, .02, 'dark', G1(p, 3.9, 1, 1, lin('#9a907b'), glass=NG, fw=.42, lit=.2, mirror=.3), 10, 11); X.face(a, c, 56.3, 57.3, .02, E); continue
        glz(X, a, c, 13.4, 56.3, .05, 30, 22, NG, TF, **gk); X.box(a - .3, c + .3, 56.3, 57.3, 0, .55, E); [X.box(max(a - .3, a + p * j - .42), min(c + .3, a + p * j + .42), low, 56.3, 0, .55, E, bottom=False, top=0) for j in range(11)]
        if d == 'w':
            ltr(X, 'BROADWAY', D / 2 - 6.1, 57.75, 1.95, .05, .12, I, None, 'Arial', 'normal', 1., .02, fit=9.); ltr(X, 'MEDIA', D / 2 + 4.7, 57.75, 1.95, .05, .12, I, None, 'Arial', 'normal', 1., .02, fit=6.)
            [X.face(D / 2 - 1.2 + .5 * j, D / 2 - .85 + .5 * j, 57.75, 57.75 + v, .06, m) for j, (v, m) in enumerate(((.7, 'enx3e'), (1.3, 'enx2n'), (1.9, 'enx1s'), (1.4, 'enx2y'), (.8, 'enx3q')))]
    for d in 'ns':
        X = W[d]; F(X, B, low, T); X.box(7.1, 15., low, 58.9, 0, .75, E, always=True); a, c, i, j = (8., 11.1, 12.4, 13.4) if d == 's' else (11., 14.1, 8.7, 9.7); u = 11.75 if d == 's' else 10.35
        glz(X, a, c, 17.6, 57.2, .77, 3 if not b.lod else 1, rows_, NG, TF, **gk); glz(X, i, j, 17.6, 57.2, .77, 1, rows_, NG, TF, **gk); b.lod or X.box(u - .35, u + .35, low, 57.2, .75, 1., E, bottom=False)
    s = W['s']; s.box(0, 7.1, low, 27.2, 0, .08, Z, always=True); s.face(7.1, 15., low, 17.6, .8, Z); glz(s, 8., 14.2, g + .1, 16.6, .82, 4, 1, (.10, .11, .12), lit=.5); X = W['w']; X.face(X.L - 4.1, X.L, 23.6, 27.2, .03, Z)
    # glass link under a white slab
    k = (-1972.1, 103.7, -1951.95, 127.6); x = b.side(*k, 's'); clad(b, k, low, 22., B, 21.8, 'n'); x.face(0, x.L, low, 22., 0, 'enx1w'); glz(x, .3, x.L - .3, 17.6, 21.6, .03, 9, 1, LG, FR6, lit=.4); glz(x, .3, x.L - .3, g + .1, 17.1, .03, 9, 1, (.12, .13, .14), lit=.6); slabq(b, (-1972., 126.8, -1950.6, 131.2), 22.6, 23.5, 'enx1w'); b.lod or [b.lathe(xx, 130.4, [(.24, low), (.24, 22.6)], 'enx6p', 8) for xx in (-1969.4, -1962.8, -1956.2)]
    # the corner house: cream frame, brick fields beside dark strips
    k = (-1999.7, 103.7, -1972.1, 131.9); flat(b, rect(*k), 25.3, 25.9, E, 'roofwhite', .5); F(b.side(*k, 'n'), B, low, 25.9); F(b.side(*k, 'e'), B, 21.8, 25.9); b.side(*k, 'e').face(0, 4.3, low, 21.8, 0, B)
    for d, N_ in (('s', [(0, 5.6, 1), (5.6, 11.2, 0), (11.2, 16.8, 0), (16.8, 22.2, 0), (22.2, 27.6, 0)]), ('w', [(0, 6.9, 0), (6.9, 14., 1), (14., 20.8, 0), (20.8, 28.2, 1)])):
        X = b.side(*k, d); L = X.L; X.face(0, L, low, 25.9, 0, B); X.box(0, L, 23.7, 25.9, 0, .4, E, always=True); X.box(0, L, 17.3, 17.9, 0, .4, E, always=True); glz(X, .5, L - .5, g + .2, 17.3, .02, 14, 1, (.10, .11, .12), lit=.45)
        for a, c, t in N_: glz(X, c - (2.1 if t else 1.1), c - .3, 17.9, 23.7, .02, 1, 2, NG, lit=.25); t and glz(X, a + .3, a + 1.2, 17.9, 23.7, .02, 1, 2, NG, lit=.25); X.box(max(0, a - .35), a + .35, low, 23.7, 0, .4, E, bottom=False, always=True)
        X.box(L - .35, L, low, 23.7, 0, .4, E, bottom=False, always=True); u = 6.2 if d == 's' else L - 8.2
        b.lod or (ftext(X, "RUTH'S", u - 4.3, 24.45, .75, .42, I, 'Arial', 'bold', .04), ftext(X, 'CHRIS', u, 24.35, 1., .42, 'enx3e', 'Arial', 'black', .04), ftext(X, 'STEAK HOUSE', u + 5.35, 24.45, .55, .42, I, 'Arial', 'bold', .04))
    clad(b, (-1999.7, 91.5, -1972., 103.7), low, 18.2, B, 17.8, 'new')
# ---------------------------------------------------------------- Heber M. Wells Building, 160 East (way 595952140): smooth concrete panels, five long dark slits, the ground floor set back. North, north-east and north-west sides seen; the south half: not seen, plain.
def heber(b):
    b.m = J = 'enx6j'; b.small = .5; low, g, T = 10., 12.4, 40.9; P = [(-1388.5, 180.6), (-1350.6, 180.4), (-1332.6, 199.2), (-1333., 209.2), (-1350.7, 227.), (-1350.8, 236.8), (-1388.1, 236.6), (-1406.6, 218.6), (-1406.6, 208.1), (-1388.4, 189.7)]
    b.top(P, 39.9, 'roofwhite'); b.lod or b.parapet(P, 39.9, 1., .4, J); f0 = 16.2
    for i, w in enumerate(ringw(b, P)):
        L = w.L; c, e = {0: (L - 9.2, (0, 1)), 1: (L, (1, 0)), 8: (L, (1, 1))}.get(i, (0., None))
        if not c: F(w, J, low, T); continue
        w.face(0, L, f0, T, 0, J); c < L and w.face(c, L, low, f0, 0, J); under(w, 0, c, g, f0, 3., J, max(3, round(c / 2.4)), ends=e); n = round(c / 1.75)
        for y in (36.1, 32.05, 28., 23.95, 19.9): w.face(0, c, y, y + 1.3, .02, 'dark', G1(c / n, 1.3, 1, 1, DK, lit=.25, blinds=.1, glass=(.13, .16, .20), mirror=.3, fw=.04), n, 1); b.lod or w.box(0, c, y + 1.3, y + 1.38, 0, .06, J, sides=False)
    clad(b, (-1379., 198.2, -1349.4, 218.6), 39.9, 45.6, J, 45.3, roof='roofwhite')
# ---------------------------------------------------------------- 140 East, Workforce Services (way 595952138): a concrete grid that steps down at its north-west end and along the east side, a brown block with ribbon windows behind. North, north-east and east seen; west and south: plain.
def dws(b):
    b.m = A = 'enx6a'; Y = 'enx6i'; b.small = .45; low, g = 8.6, 11.9; f = [16.9 + 4.25 * k for k in range(6)]; Tk = lambda k: f[k] + .55; GL = (.36, .52, .70)
    q = (-1462.4, 176., -1427., 236.2); T = Tk(5) + .4; Pq = [(-1462.4, 176.), (-1436.2, 176.), (-1427., 185.1), (-1427., 236.2), (-1462.4, 236.2)]; b.top(Pq, 38.6, 'roofwhite'); b.lod or b.parapet(Pq, 38.6, T - 38.6, .4, Y); [F(X, Y, low, T) for X in ringw(b, Pq)]
    for d, a, c, ks in (('n', 28., 35.1, (2, 3, 4)), ('n', 19., 26., (4,)), ('e', 10., 42., (3, 4)), ('e', 10., 33.6, (2,)), ('e', 10., 24., (1,))): X = b.side(*q, d); [X.face(a, c, f[k] + 1., f[k] + 3.1, .03, 'dark', G1(1.6, 2.1, 1, 1, DK, lit=.3, blinds=.25, glass=GL, mirror=.35), round((c - a) / 1.6), 1) for k in ks]
    clad(b, (-1450., 191., -1435., 212.6), 38.6, 42.8, Y, 42.6)
    def grid(X, k, n, open_=()):
        """k storeys over the open ground floor, n bays; the storeys in open_ are frames without glass."""
        c = X.L; p = c / n
        if b.lod: X.face(0, c, 16.2, Tk(k), 0, A); X.face(0, c, low, 16.2, 0, A); X.face(.4, c - .4, g, 15.8, .02, 'enx1k'); [X.face(0, c, f[i] + .85, f[i] + 3.6, .02, 'dark', G1(p, 2.75, 1, 1, lin('#7f7e79'), fw=.5, lit=.35, glass=GL, mirror=.3), n, 1) for i in range(k)]; return
        hs = [Hole(p * (j + .5), f[i] + .85, p - 1., 2.75, 0, 2.2 if i in open_ else .45, None if i in open_ else like(G1(p - 1., 2.75, 3, 2, (.25, .26, .27), lit=.35, blinds=.2, glass=GL, mirror=.35, fw=.05), p - 1., 2.75), A, None, None, 'enx1k' if i in open_ else None) for i in range(k) for j in range(n)]
        X.holes(0, c, 16.2, Tk(k), hs, A); X.face(0, c, low, 16.2, -2.4, 'enx1k'); glz(X, 0, c, g + .1, 15.9, -2.38, n * 2, 1, (.10, .11, .12), lit=.5); soffit(X, 0, c, 16.2, -2.4, A); [X.box(max(0, p * j - .45), min(c, p * j + .45), low, 16.2, -.9, 0, A, bottom=False) for j in range(n + 1)]
    for x0, x1, k, o in ((-1444., -1435.8, 5, ()), (-1453.2, -1444., 4, ()), (-1462.4, -1453.2, 1, (0,))): grid(b.wall((x0, 172.95), (x1, 172.95)), k, 2, o); b.top(rect(x0, 172.95, x1, 176.), Tk(k), A); k < 5 and b.wall((x1, 176.), (x1, 172.95)).face(0, 3.05, Tk(k), Tk({4: 5, 1: 4}[k]), 0, A)
    grid(b.wall((-1435.8, 172.95), (-1423.7, 184.9)), 5, 4); b.top([(-1435.8, 172.95), (-1423.7, 184.9), (-1427., 185.1), (-1436.2, 176.)], Tk(5), A)
    for z0, z1, k in ((184.9, 194., 5), (194., 203., 4), (203., 212., 3), (212., 218.5, 2), (218.5, 227., 1)): grid(b.wall((-1423.6, z0), (-1423.6, z1)), k, 2); b.top(rect(-1427., z0, -1423.6, z1), Tk(k), A); b.wall((-1423.6, z1), (-1427., z1)).face(0, 3.4, Tk(k - 1) if k > 1 else low, Tk(k), 0, A)
    clad(b, (-1423.6, 199., -1419.5, 213.), low, 21.5, A, 21.5, 'nes'); clad(b, (-1466.55, 173., -1462.4, 242.), low, 17.6, A, 17.2, 'nsw'); clad(b, (-1462.4, 236.2, -1435.5, 242.2), low, 17.6, A, 17.2, 'es')
# ---------------------------------------------------------------- 30 East: Strada and its neighbours (way 35919412), dark brick below, a storey of slanting glass with one pointed glass gable; the parking deck behind it (no way in OpenStreetMap, lidar). North front and the east walls seen; west and south: plain.
def strada(b):
    b.m = B = 'enx6l'; V = 'enx6v'; K = 'enx1k'; I = 'enx2i'; b.small = .4; low, g = 10.2, 12.5; q = (-1707.7, 172., -1661.75, 189.7); n = b.side(*q, 'n'); L = n.L; f1, f2, ev, T = 16.8, 20.8, 24.4, 26.4; GX = (.24, .33, .33); fr = (.10, .11, .11); SK = (.30, .42, .48)
    e, w = b.side(*q, 'e'), b.side(*q, 'w'); D = e.L; e.poly([(0, low), (D, low), (D, ev), (D - 2.4, T), (0, T)], 0, V); w.poly([(0, low), (D, low), (D, T), (2.4, T), (0, ev)], 0, V); b.top(rect(q[0], q[1] + 2.4, q[2], q[3]), T, 'roofwhite'); F(b.side(*q, 's'), V, low, T)
    c0, c1, pk = 21.4, 30.2, 30.7; um = (c0 + c1) / 2; f3 = f2 + .8
    for a, c in ((0, c0), (c1, L)): m = round((c - a) / 1.7); glz(n, a, c, f3, ev, 0, m, 1, GX, fr, lit=.35, mirror=.25); n.quad([(a, ev, 0), (c, ev, 0), (c, T, -2.4), (a, T, -2.4)], n.N(0, 2.4, 2.), 'dark', like(G1((c - a) / m, 3.1, 1, 1, fr, lit=.1, glass=SK, mirror=.4), (c - a) / m, 3.1), [(0, 0), (c - a, 0), (c - a, 3.12), (0, 3.12)])
    n.poly([(c0, f3), (c1, f3), (c1, 25.6), (um, pk), (c0, 25.6)], .02, 'dark', pat=like(G1(1.47, 1.65, 1, 1, fr, lit=.3, glass=GX, mirror=.3), 1.47, 1.65), uv0=(c0, f3)); xg = [n.p(u, 0, 0)[0] for u in (c0, um, c1)]
    for i, sg in ((0, 1), (2, -1)):
        h = math.hypot(5.1, 4.4); b.quad([(xg[i], 25.6, 172.), (xg[i], 25.6, 184.), (xg[1], pk, 184.), (xg[1], pk, 172.)], (sg * 5.1 / h, 4.4 / h, 0), 'dark', like(G1(1.5, 1.7, 1, 1, fr, lit=.1, glass=SK, mirror=.4), 1.5, 1.7), [(0, 0), (12, 0), (12, 6.7), (0, 6.7)])
        X = b.wall((xg[i], 172.), (xg[i], 184.)) if sg > 0 else b.wall((xg[i], 184.), (xg[i], 172.)); X.face(0, 12., ev, 25.6, 0, K)
    b.fan([(xg[0], T, 184.), (xg[2], T, 184.), (xg[2], 25.6, 184.), (xg[1], pk, 184.), (xg[0], 25.6, 184.)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], (0, 0, 1), K)
    # brick storey, the steel band with its rail, the shops
    N9 = [(L * (k + .5) / 9, L / 9 - .95) for k in range(9)]; n.box(0, L, f2, f3, 0, .5, 'enx6h', always=True); hs = [Hole(u, f1 + .75, a, 2.55, 0, .3, like(G1(a, 2.55, 4, 1, fr, lit=.35, glass=(.14, .17, .17), mirror=.2), a, 2.55), B) for u, a in N9] + [Hole(u, g + .35, a, 3.3, 0, .35, like(G1(a, 3.3, 3, 1, fr, lit=.55, glass=(.11, .12, .12)), a, 3.3), B) for u, a in N9]
    wall3(n, 0, L, low, f2, hs, B)
    if not b.lod: [n.box(0, L, y, y + .05, .45, .5, 'enx1g', bottom=False) for y in (f2 + 1.1, f2 + 1.4, f2 + 1.75)]; [n.box(u, u + .06, f3, f2 + 1.75, .44, .5, 'enx1g', bottom=False) for u in [(L - .06) * k / 24 for k in range(25)]]
    n.box(25., 35.4, 16.5, 17.2, 0, 1.4, 'enx1w', always=True)
    if b.lod: wing(n, 1.1, 9.7, 15.4, 16.4, 1.3, 'enx1s')
    else:
        [wing(n, 1.1 + 8.6 * k / 9, 1.1 + 8.6 * (k + 1) / 9, 15.4, 16.4, 1.3, ('enx1s', I, 'enx1n', I, 'enx1s', I, 'enx1n', I, 'enx1s')[k]) for k in range(9)]; n.box(3.2, 7.2, 16.65, 17.55, .02, .12, K)
        n.box(10.8, 20.2, 15.75, 15.85, .05, .1, 'enx3e'); n.box(35.7, 45.6, 16.35, 17.5, .02, .1, B); ltr(n, 'STRADA', 38.3, 16.75, .78, .1, .08, 'enx3e', None, 'Arial', 'bold', 1., .03, fit=4.2); ltr(n, 'Matteo', 43.1, 16.7, .9, .1, .08, 'enx3e', None, 'DejaVu Serif', 'bold', 1., .02, 0., .25, 3.6); ftext(n, 'RISTORANTE ITALIANO', 41.6, 16.4, .22, .12, I, 'Arial', 'bold', .05); [n.box(N9[k][0] - 1.9, N9[k][0] - .9, g + .4, g + 3.4, -.33, -.3, 'enx6y') for k in (7, 8)]
    # the deck
    d = (-1698.3, 189.7, -1661.5, 272.); D2 = 26.3; ed = b.side(*d, 'e'); M = ed.L; b.top(rect(*d), 25.2, 'roofwhite'); b.lod or b.parapet(rect(*d), 25.2, D2 - 25.2, .3, V); [F(b.side(*d, k), V, low, D2) for k in 'sw']; b.side(*d, 's').face(0, 1, low, low + .1, 0, V); Y4 = (13.6, 16.7, 19.8, 22.9)
    if b.lod: F(ed, V, low, D2); [ed.face(M - a - 4.7, M - a + 4.7, y, y + 1.6, .02, K) for a in (6.2, 25.8) for y in Y4]
    else: ed.holes(0, M, low, D2, [Hole(M - zc, y, 4.1, 1.6, 0, 1.4, None, V, None, None, K) for zc in (3.9, 8.6, 23.4, 28.2) for y in Y4], V)
    clad(b, (-1705.2, 189.7, -1698.3, 199.4), low, 29.2, V, 29., 'nsw')
# ---------------------------------------------------------------- 35 West (way 227710692): a cream front with a row of round-arched windows, black shop band; east wall with balconies. North and east seen; west and south: plain.
def w35(b):
    b.m = C = 'enx6x'; V = 'enx6w'; b.small = .4; low, g, T = 10.4, 12.9, 31.6; q = (-1899.2, 172., -1879.65, 181.9); r = (-1899.2, 181.9, -1881.3, 222.2); n, e = b.side(*q, 'n'), b.side(*q, 'e'); L = n.L
    flat(b, rect(*q), 31., T, C, 'roofwhite', .4); flat(b, rect(*r), 30., 30.4, V, 'roofwhite', .3); F(b.side(*q, 'w'), C, low, T); F(b.side(*r, 'w'), V, low, 30.4); F(b.side(*r, 's'), V, low, 30.4); F(b.side(*q, 's'), C, 30., T); b.side(*q, 's').face(L - 1.7, L, low, 30., 0, V)
    F(e, V, low, T); e.face(0, e.L, low, 18.2, .02, 'enx6b'); e.box(5.6, 9.2, 28.2, 29.3, .02, .14, 'enx3e')
    U = [(1.7, 1.25), (3.8, 1.25), (5.8, 1.25), (7.7, 1.25), (10.3, .95), (11.6, .95), (15., .95), (16.2, .95), (17.4, .95), (18.6, .95)]
    hs = [Hole(u, y, a, h, ar, .28, like(G1(a, h, 1, 2, (.30, .29, .27), lit=.4, blinds=.4, glass=(.20, .24, .26)), a, h), C, None, (.08, .14, .1), None, 8) for u, a in U for y, h, ar in ((18.6, 2., 0), (22.2, 2.5, 1), (27., 2.1, 0))]
    wall3(n, 0, L, 17.4, T, hs, C); n.face(0, L, low, 17.4, 0, 'enx6t'); [glz(n, a, c, g + .5, 16.6, .02, 2, 1, (.13, .14, .14), lit=.55) for a, c in ((.8, 4.6), (5.6, 9.2), (14.6, 16.6), (17.2, 19.))]
    b.lod or n.face(10.2, 13.8, g, 16.7, .02, 'enx1k'); n.box(0, L, 17.3, 18.25, 0, 1.3, 'enx6h', always=True); n.box(12.5, 13.5, 18.4, 23.6, .1, 1.5, 'enx6k', always=True); n.box(0, L, 25.4, 25.7, 0, .14, C); n.box(0, L, 30.75, T, 0, .85, C, always=True); n.box(0, L, 29.9, 30.2, 0, .12, C)
    b.lod or [n.prism((j + .5) * L / 26, .24, [(0, 30.15), (.2, 30.25), (.7, 30.75), (0, 30.75)], C) for j in range(26)]
    x = b.side(*r, 'e'); F(x, V, low, 30.4); wins(x, [2.2, 5., 9.6, 11.4, 15.2, 20.9, 26.6, 32.4, 36.2], (13.6, 17.8, 22.1, 26.4), .75, 1.9, 1, 1, DK, gl=(.22, .27, .31), wc='#a9a69d')
    for u in (16.9, 23.4, 30.):
        for y in (21.7, 26.): glz(x, u - 1.2, u + 1.2, y + .1, y + 2.4, .03, 2, 1, (.24, .32, .38), lit=.4); b.lod or (x.box(u - 1.6, u + 1.6, y - .2, y, 0, 1.35, 'enx1g'), x.box(u - 1.6, u + 1.6, y + .95, y + 1.02, 1.28, 1.35, 'enx1k'), [x.box(u - 1.6 + .4 * j, u - 1.55 + .4 * j, y, y + .95, 1.29, 1.33, 'enx1k', bottom=False, sides=False) for j in range(9)])
# ================================================================ 400 South between Main and 200 East, north side: film i9aaVb5cjjA 2826 to 2868 s; City Centre also from Wikimedia Commons "Slc city center i building.jpg" (Ricardo630, CC BY-SA 3.0, 2013: shape only, the concrete was still red-brown).
en('x7b', '#231c19', .75, 'none', 3., course=.14, block=40., joint=.012, js=.4, grime=.2); en('x7k', '#17181a', .7); rc('x7d', '#33261f', '#2c211c', .35, .3); en('x7w', '#56352a', .75, 'none', 3., course=.16, block=40., joint=.012, js=.4, grime=.2); en('x7t', '#a08a64', .85, 'plaster', 3., grime=.3); en('x7o', '#b9812a', .7); en('x7g', '#3f7a35', .7); en('x7s', '#9c8a6c', .85); en('x7u', '#543a68', .7)
rc('x7r', '#563a30', '#4a3129', .35, .3); en('x7c', '#a39c8c', .8, 'concrete', 3., grime=.25); en('x7l', '#a98a45', .5); en('x7a', '#521a1c', .85); en('x7e', '#a59b80', .8, 'plaster', 3., grime=.25); en('x7i', '#a5a7a5', .55); en('x7m', '#141619', .7, 'none', 3., course=.3, block=40., joint=.03, js=.5, grime=.1); en('x7j', '#454a4e', .85, 'concrete', 3., grime=.35); en('x7v', '#a02c86', .7); en('x7y', '#d0ae2c', .7); en('x7p', '#908c84', .85, 'concrete', 3., grime=.3)
BB = (.13, .125, .12); SH = (.10, .11, .12)
# ---------------------------------------------------------------- The Green Pig, 31 East, and Momo's beside it (ways 227710693, 981864883). South and east sides seen (the east one only at a sharp angle); west and north: plain.
def greenpig(b):
    b.m = K = 'enx7k'; B = 'enx7b'; D = 'enx7d'; W = 'enx7w'; I = 'enx2i'; b.small = .35; low, g = 6.7, 8.45; x0, z0, x1, z1 = -1683.7, 352.8, -1668.5, 374.4; T = 13.95
    P = [(x0, z0), (x1, z0), (x1, 372.7), (-1670.1, z1), (x0, z1)]; b.top(P, 13.6, 'roof'); s, e, c = b.wall((-1670.1, z1), (x0, z1)), b.wall((x1, z0), (x1, 372.7)), b.wall((x1, 372.7), (-1670.1, z1))
    F(b.side(x0, z0, x1, z1, 'n'), D, low, 16.5); F(b.side(x0, z0, x1, z1, 'w'), D, low, T)
    for w, n, k0 in ((s, 4, 0), (e, 6, 3), (c, 1, 0)):
        L = w.L; p = L / n; w.face(0, L, low, 13.45, 0, D); w.box(0, L, 13.3, T, 0, .22, W, always=True); w.box(0, L, 13., 13.2, 0, .18, K); w.box(0, L, 12.2, 12.38, 0, .12, K); w.box(0, L, 11.02, 11.25, 0, .12, K, always=True); w.face(0, L, low, 11.05, .01, K)
        for j in range(n):
            a, q_ = p * j + .22, p * (j + 1) - .22; d = w is c
            if not d: w.face(a, q_, g + .35, 11., .03, B); b.lod or [w.face(a + .12 + (q_ - a) * i / 3, a - .12 + (q_ - a) * (i + 1) / 3, g + .75, 10.85, .05, 'dark', G1((q_ - a) / 3 - .24, 2.1, 1, 1, BB, glass=SH, lit=.5, fw=.06)) for i in range(3)]
            else: glz(w, a, q_, g + .1, 11., .03, 2, 1, SH, BB, lit=.5, fw=.1)
            glz(w, a, q_, 11.28, 12.16, .03, 5 if not d else 3, 1, (.14, .17, .18), BB, lit=.45, fw=.05)
    # terrace on the roof: rails, posts and the sail; the taller block at the back
    clad(b, (x0, z0, x1, 357.2), 13., 16.5, D, 16.2, 'swe'); Q = [(x1 - .12, 357.3), (x1 - .12, 372.6), (-1670.2, z1 - .12), (x0 + .1, z1 - .12)]
    if not b.lod:
        for i in range(3):
            r = b.wall(Q[i], Q[i + 1]); n = max(1, round(r.L / 2.4)); [r.box(0, r.L, y, y + .05, -.05, 0, K) for y in (14.35, 14.65, 14.95)]; [r.box(r.L * j / n - .03, r.L * j / n + .03, T, 15., -.06, 0, K, bottom=False) for j in range(n + 1)]
    H = [(-1677.5, 360.5), (-1669.3, 360.5), (-1669.3, 371.5), (-1677.5, 371.5)]; b.lod or [b.bar((x, 13.6, z), (x, 17.1, z), .08, K, 4) for x, z in H]
    for up in (1, 0):
        y = [17.2, 16.6, 17.2, 16.6]; V = [(x, y[i], z) for i, (x, z) in enumerate(H)]
        for t in ((0, 1, 2), (0, 2, 3)): b.fan([V[i] for i in t], [(0, 2, 1) if up else (0, 1, 2)], (0, 1 if up else -1, 0), 'enx7s')
    # corner sign, street number, red umbrellas, the fence with its cloths
    s.box(s.L - 1.5, s.L + .75, 12.05, 14.15, .24, .42, 'enx7g', always=True); s.box(s.L - 1.42, s.L + .67, 12.13, 14.07, .42, .44, I, always=True)
    if not b.lod:
        u = s.L - .37; ftext(s, 'GREEN', u, 13.55, .4, .45, 'enx7g', 'Arial', 'bold', .03); ftext(s, 'PIG', u, 12.22, .42, .45, 'enx7g', 'Arial', 'bold', .03); oval = lambda x, y, rx, ry, n: s.poly([(x + rx * math.cos(2 * math.pi * k / n), y + ry * math.sin(2 * math.pi * k / n)) for k in range(n)], .45, 'enx7g')
        oval(u, 13.12, .56, .24, 14); oval(u + .55, 13.2, .22, .17, 10); [s.face(u + q_, u + q_ + .13, 12.74, 12.98, .45, 'enx7g') for q_ in (-.42, -.2, .16, .36)]; ftext(c, '31 East', c.L / 2, 11.35, .42, .14, 'enx7g', 'Arial', 'bold', .03)
        for u in (3.4, 8.6): x, _, z = s.p(u, 0, 1.6); b.lathe(x, z, [(1.45, 10.75), (.05, 11.35)], 'enx3e', 8); b.lathe(x, z, [(.05, 11.33), (1.45, 10.73)], 'enx3e', 8); b.bar((x, g - .2, z), (x, 11.3, z), .03, K, 4)
        for j in range(6): s.box(.4 + 2. * j, 2.3 + 2. * j, g + .15, g + 1., 2.75, 2.79, (I, 'enx7u')[j % 2]); s.box(.32 + 2. * j, .4 + 2. * j, low, g + 1.1, 2.74, 2.8, K, bottom=False)
    # Momo's: tan, the orange-yellow board
    q = (-1687.6, 357.8, x0, 373.); m = b.side(*q, 's'); clad(b, q, low, 12.4, 'enx7t', 12.1, 'nsw'); m.box(.1, m.L, 11., 12.25, 0, .14, 'enx7o', always=True); glz(m, .3, 2.2, g + .8, 10.7, .02, 1, 1, SH, BB, lit=.5); m.face(2.6, 3.6, g, 10.6, .02, 'enx1w')
    if not b.lod: ftext(m, "Momo's", 2.05, 11.35, .75, .16, 'enx7k', 'Brush Script MT', 'normal', .02); [m.face(2.72 + .2 * j, 2.77 + .2 * j, g + .15, 10.45, .03, 'enx7k') for j in range(5)]
# ---------------------------------------------------------------- Exchange Plaza and 51 East (ways 227710684, 33193770). South fronts, the round corner and the west side seen; the east wall and the backs: plain.
def exchange(b):
    b.m = R = 'enx7r'; C = 'enx7c'; K = 'enx7k'; O = 'enx7l'; A = 'enx7a'; b.small = .35; low, g = 6.7, 8.5; x0, z0, x1, z1 = -1648.2, 348.8, -1607.95, 374.05; r = 3.95; cx, cz = x0 + r, z1 - r; H = 14.3; T = 16.75; GX = (.12, .115, .11)
    n = 9 if not b.lod else 2; at = lambda t, q=r: (cx + q * math.cos(t), cz + q * math.sin(t)); arc_ = [at(math.pi / 2 * (1 + k / n)) for k in range(n + 1)]; P = [(x0, z0), (x1, z0), (x1, z1)] + arc_; b.top(P, 16., 'roof'); b.lod or b.parapet(P, 16., T - 16., .35, R)
    s, w = b.wall((x1, z1), (cx, z1)), b.wall((x0, cz), (x0, z0)); F(b.side(x0, z0, x1, z1, 'n'), R, low, T); F(b.side(x0, z0, x1, z1, 'e'), R, low, T); cv = [b.wall(arc_[k], arc_[k + 1]) for k in range(n)]
    def bay(X, a, c, m):
        """One wide bay between brick piers: bronze glass, a transom, a stone foot."""
        glz(X, a, c, g + .3, 11.55, .02, m, 1, GX, BB, lit=.45, fw=.07); glz(X, a, c, 11.75, H, .02, m, 1, GX, BB, lit=.35, fw=.07); X.face(a, c, 11.55, 11.75, .03, K); X.face(a, c, low, g + .3, .03, C)
    def pier(X, a, c):
        if b.lod: return X.face(a, c, low, H, .06, R)
        X.box(a, c, g + .9, H, 0, .28, R, always=True, bottom=False); X.box(a - .05, c + .05, low, g + .9, 0, .34, C, bottom=False)
    for X, base, m, k0 in ((s, 3., 6, 0), (w, .3, 4, 1)):
        L = X.L; X.face(0, L, low, T, 0, R); p = (L - base) / m
        for j in range(m): bay(X, base + p * j + .32, base + p * (j + 1) - .33, 3); pier(X, base + p * (j + 1) - .33 - (.0 if j == m - 1 else 0), min(L, base + p * (j + 1) + .32))
        pier(X, max(0, base - .33), base + .32)
        X.box(0, L, H, H + .22, 0, .34, C, always=True); X.box(0, L, 15.45, 15.62, 0, .3, C); X.box(0, L, 15.62, 15.95, 0, .62, C, always=True); X.box(0, L, T - .18, T, 0, .2, C)
        if not b.lod: [X.box(.12 + .45 * j, .34 + .45 * j, 15.42, 15.62, .3, .52, C, top=0) for j in range(int((L - .3) / .45) + 1)]; [X.box(base + p * j - .5, base + p * j + .5, 15.95, T + .15, 0, .24, R, bottom=False) for j in range(1, m)]
    pier(s, .85, 1.5)
    # the curve: three glass bays between thin stone posts, the letters above
    for k, X in enumerate(cv): X.face(0, X.L, low, T, 0, R); X.face(0, X.L, low, g + .3, .02, C); glz(X, 0, X.L, g + .3, 11.55, .02, 1, 1, GX, BB, lit=.45, fw=.05); glz(X, 0, X.L, 11.75, H, .02, 1, 1, GX, BB, lit=.35, fw=.05)
    q = (math.pi / 2, math.pi); m = 9 if not b.lod else 2; b.lod or b.lathe(cx, cz, [(r + .06, 11.55), (r + .06, 11.75)], K, m, *q); b.lod or b.lathe(cx, cz, [(r, H), (r + .34, H), (r + .34, H + .22), (r, H + .22)], C, m, *q); b.lathe(cx, cz, [(r, 15.45), (r + .3, 15.45), (r + .3, 15.62), (r + .62, 15.62), (r + .62, 15.95), (r, 15.95)][3 if b.lod else 0:], C, m, *q); b.lod or b.lathe(cx, cz, [(r, T - .18), (r + .2, T - .18), (r + .2, T), (r, T)], C, m, *q)
    if not b.lod:
        for t in (.02, .35, .68, .98): x, z = at(math.pi / 2 * (1 + t), r + .1); b.lathe(x, z, [(.16, low), (.16, H)], C, 6)
        name = 'EXCHANGE PLAZA'; wd = {'E': .9, 'X': 1., 'C': 1.05, 'H': 1.05, 'A': 1., 'N': 1.05, 'G': 1.1, ' ': .6, 'P': .95, 'L': .85, 'Z': .9}; tot = sum(wd[c] for c in name); u = 0.
        for ch in name:
            t = math.pi - (.05 + .9 * (u + wd[ch] / 2) / tot) * math.pi / 2; u += wd[ch]; d = .25
            if ch != ' ': X = b.wall(at(t - d / r, r + .06), at(t + d / r, r + .06)); ftext(X, ch, X.L / 2, 14.72, .5, .02, O, 'DejaVu Serif', 'bold', .03)
        ltr(s, 'INTERNET PROPERTIES', 12.2, 14.72, .5, .02, .05, O, None, 'DejaVu Serif', 'bold', 1., .03, fit=8.2)
    p = (s.L - 3.) / 6; wing(s, 3.35, 3. + p - .35, 11.4, 12.9, 1.3, A); s.face(3.4, 3. + p - .4, g + .5, 11.4, .04, 'enx7s'); X = b.wall(at(math.pi * .68, r + .05), at(math.pi * .835, r + .05)); wing(X, 0, X.L, 11.4, 12.9, 1.2, A); b.lod or ftext(X, 'LAW OFFICE', X.L / 2, 11.14, .2, 1.22, 'enx2i', 'Arial', 'bold', .04)
    # 51 East: four cream piers, close upright bars before dark glass
    q = (x1, 349., -1588.1, 374.2); E = 'enx7e'; V = 'enx7i'; T = 17.2; x = b.side(*q, 's'); L = x.L; flat(b, rect(*q), 16.7, T, E, 'roofwhite', .35); [F(b.side(*q, d), E, low, T) for d in 'new']; x.face(0, L, low, T, 0, K); x.box(0, L, 15.65, T, 0, .32, E, always=True); p = (L - .75) / 3
    glz(x, .5, L - .5, 11.75, 15.65, .02, 21, 1, (.12, .15, .19), BB, lit=.2, mirror=.2); glz(x, .5, L - .5, g + .05, 11., .02, 12, 1, SH, BB, lit=.45); x.box(0, L, 11.05, 11.6, 0, .12, K)
    for j in range(4): x.box(p * j, p * j + .75, low, 15.65, 0, .32, E, bottom=False, always=True); b.lod or x.box(p * j + .28, p * j + .47, 11.2, 11.65, .32, .48, 'enx7w')
    for j in range(3):
        a, c = p * j + .75, p * (j + 1)
        if b.lod: x.face(a, c, 11.75, 15.65, .04, 'dark', G1((c - a) / 14, 3.9, 1, 1, lin('#a5a7a5'), glass=(.12, .15, .19), fw=.13, lit=.1), 14, 1); continue
        [x.box(a + (c - a) * (i + .5) / 14 - .06, a + (c - a) * (i + .5) / 14 + .06, 11.75, 15.65, .1, .24, V, bottom=False, top=0) for i in range(14)]; [x.box(a, c, y, y + .1, .12, .2, V, sides=False) for y in (12.7, 14.6)]
    b.lod or ftext(x, 'XMISSION', 2 * p + 3.7, 10.1, .42, .05, V, 'Arial', 'bold', .04)
# ---------------------------------------------------------------- City Centre 1, 175 East (way 595951861 and its parts): three stepped decks of dark grey concrete, glass set back behind piers, the dark tower on its open storey. South side and the south-east corner seen; the pitch of the piers and the west steps of the tower are estimates; north: plain.
def citycentre(b):
    b.m = J = 'enx7j'; K = 'enx7k'; V = 'enx1w'; b.small = .45; low, g = 6.8, 8.9; far = b.lod; NG = (.10, .12, .14); BZ = (.07, .068, .066)
    def ring(xw, zs, xe, xn, zn, d=0.):
        """The outline of a deck with its cut corner on 200 East, drawn in by d."""
        return [(xw + d, 300. + d), (-1384.8 - d, 300. + d), (-1384.8 - d, 327. + d), (-1351. - d, 327. + d), (-1351. - d, 337. + d), (xe - d, 337. + d), (xe - d, zn - d), (xn - d, zn - d), (xn - d, zs - d), (xw + d, zs - d)]
    lev = [((-1408.6, 373.4, -1316.9, -1324.4, 363.9), 12.2, 14.3), ((-1407., 371., -1318., -1326.1, 362.2), 16.1, 18.), ((-1403., 368.6, -1319.1, -1327.8, 360.5), 19.9, 21.9)]
    for i, (a, y0, y1) in enumerate(lev):
        P = ring(*a); W = ringw(b, P); y = low if i == 0 else lev[i - 1][2]; I_ = ringw(b, ring(*a, 1.7)); b.top(P, y1, 'roofwhite' if i == 2 else 'enx7p')
        for j, w in enumerate(W):
            L = w.L; n = max(1, round(L / 6.5)); see = j in (4, 5, 6, 7, 8, 9)
            if far: w.face(0, L, y0, y1, 0, J); w.face(0, L, y, y0, 0, 'dark', G1(6.5, y0 - max(y, g), 1, 1, lin('#454a4e'), glass=NG, fw=.4, lit=.3), n, 1) if see else w.face(0, L, y, y0, 0, J); continue
            w.box(0, L, y0, y1, -.4, 0, J, bottom=False, top=0, sides=False); w.quad([(0, y0, -1.7), (L, y0, -1.7), (L, y0, 0), (0, y0, 0)], (0, -1, 0), J)
            X = I_[j]; M = X.L
            if not see: X.face(0, M, y, y0, 0, J); continue
            m = max(1, round(M / 1.6)); yb = max(y, g) if i == 0 else y; i == 0 and X.face(0, M, low, g + .3, .02, J); glz(X, 0, M, yb, y0, .01, m, 1, NG, BZ, lit=.35)
            [w.box(max(0, L * k / n - .3), min(L, L * k / n + .3), y, y0, -.9, -.3, J, bottom=False, top=0) for k in range(n + 1)]
            w.box(0, L, y1 + .95, y1 + 1.02, -.2, -.13, V, sides=False); w.box(0, L, y1 + .5, y1 + .54, -.19, -.14, V, sides=False); [w.box(L * k / (2 * n) - .03, L * k / (2 * n) + .03, y1, y1 + .95, -.2, -.14, V, bottom=False, top=0) for k in range(1, 2 * n)]
    # north wing, flat steps at the cut corner
    for q, d in (((-1402.8, 288., -1385.2, 300.), 'new'),): clad(b, q, low, 21.9, J, 21.6, d)
    far or [b.lathe(-1322.4, 367.3, [(7.4 - 1.1 * k, low if k == 0 else g - .35 + .2 * k), (7.4 - 1.1 * k, g - .15 + .2 * k), (6.3 - 1.1 * k, g - .15 + .2 * k)], 'enx7p', 14, 0, math.pi / 2) for k in range(3)]
    # the tower: an open storey, then bronze-black glass
    t = (-1391., 327.2, -1351., 367.); y0, y1 = 25.5, 48.6; body(b, (t[0] + 3, t[1] + 3, t[2] - 3, t[3] - 3), 21.9, y0, K); b.top(rect(*t), y0, J, down=True)
    if not far: [b.box(x, 21.9, z, 1.1, y0 - 21.9, 1.1, J) for x, z in [(t[0] + .8 + 7.68 * k, zz) for k in range(6) for zz in (t[1] + .8, t[3] - .8)] + [(xx, t[1] + .8 + 9.6 * k) for k in range(1, 4) for xx in (t[0] + .8, t[2] - .8)]]
    def tow(q, y, top, dirs, rf='roof'):
        for d in dirs: X = b.side(*q, d); L = X.L; glz(X, 0, L, y, top, 0, max(1, round(L / 1.6)), max(1, round((top - y) / 1.92)), (.12, .13, .14), BZ, lit=.18, mirror=.3, fw=.07)
        b.top(rect(*q), top - .3, rf); far or b.parapet(rect(*q), top - .3, .3, .3, K)
    tow(t, y0, y1, 'nesw'); tow((-1379., 367., -1351., 369.6), y0, 40.4, 'esw'); tow((-1391., 367., -1379., 369.6), y0, 33.4, 'sw')
    for q, top in (((-1395., 327.2, -1391., 367.), 40.1), ((-1399., 327.2, -1395., 367.), 29.1), ((-1403., 327.2, -1399., 367.), 25.6)): tow(q, 21.9, top, 'nsw')
    b.top(rect(-1379., 367., -1351., 369.6), y0, J, down=True); clad(b, (-1379., 339., -1367., 350.), 48.2, 52.6, K, 52.3)
    # black metal porch with the name, the canopy on the west side, the sign of the gym
    q = (-1407.5, 370.6, -1395.5, 376.4); s = b.side(*q, 's'); slabq(b, q, 11.8, 15.6, 'enx7m'); far or [b.box(x, low, z, .4, 11.8 - low, .4, K) for x in (-1407., -1396.) for z in (371.2, 375.9)]; far or ltr(s, 'CITYCENTRE', s.L / 2, 13.25, 1., .02, .1, V, None, 'Arial', 'bold', 1., .03, fit=9.6)
    slabq(b, (-1414., 339., -1408., 358.), 13.8, 14.4, J); far or [b.box(-1413.4, low, z, .4, 13.8 - low, .4, J) for z in (340., 348.5, 357.)]
    if not far:
        for w, u in ((b.wall((-1316.9, 373.4), (-1408.6, 373.4)), 44.6), (b.wall((-1408.6, 373.4), (-1408.6, 300.)), 40.)):
            ftext(w, 'planet fitness', u + 1., 12.8, 1.05, .03, 'enx7v', 'Arial', 'bold', .03); w.poly([(u - 4.6 + .8 * math.cos(math.pi * k / 7), 13.25 + .8 * math.sin(math.pi * k / 7)) for k in range(14)], .03, 'enx7y')
LANDMARKS = [
    LL('west_temple_175', '175 South West Temple', (-2001.4, -184.3, -1961.3, -109.3), 16.6, wt175, [33192485]),
    LL('ballet_centre', 'Jessie Eccles Quinney Ballet Centre', (-1950.4, -159.8, -1928.8, -108.), 17., ballet, [380829863]),
    LL('capitol_theatre', 'Janet Quinney Lawson Capitol Theatre', (-1931., -190.5, -1901., -105.5), 17.4, capitol, [33302582]),
    LL('main_170_annex', '170 South Main annex: UPS Store, Siegfried\'s', (-1899.8, -171., -1844.3, -112.5), 17.6, annex170, [227685821]),
    LL('walker_parking', 'Walker Center parking', (-1713.4, -166.4, -1679.1, -107.9), 18.6, walkerpark, [227685037]),
    LL('shop_123e_200s', '123 East 200 South', (-1459.4, -131.4, -1450.8, -108.6), 17.4, shop123, [595951831]),
    LL('parking_133e', '133 East parking', (-1446., -156.7, -1394.35, -109.1), 17., park133, [595951280]),
    LL('bar_x_stratford', "Bar-X, Beer Bar, Johnny's On Second and Stratford Apartments", (-1394.2, -138.4, -1315.9, -108.7), 15.9, barx, [595952121, 595951897, 595951998, 595951866], clear=[rect(-1394.2, -108.7, -1318., -103.)]),
    LL('ap1_lofts', 'AP1 Lofts', (-1999.2, -62., -1960.5, -29.5), 16., ap1, [35967083]),
    LL('american_plaza', 'American Plaza', (-1947.3, -61.4, -1906.6, -29.8), 16., amplaza, [35967096]),
    LL('bmo_142e', 'BMO, 142 East 200 South', (-1423.3, -69.4, -1402.2, -27.5), 15.8, bmo, [595951267]),
    LL('gallensons_row', "Gossip Kitchen, FICE (Guthrie building) and Gallenson's", (-1392.1, -69.8, -1343.2, -32.6), 15.7, gallenson, [595951500, 595951886, 595951846], clear=[rect(-1399.6, -73.2, -1366., -69.6)]),
    LL('flats_218_200e', '218 South 200 East', (-1340.7, -68.4, -1318.3, -22.), 14.6, flats218, [1076463034]),
    dict(id='monaco', name='Continental Bank (Hotel Monaco)', at=(-1830., -58.), ground=1308.4, fn=monaco2, flood=(1., .85, .65), refs=[(-1795, -60, 1308.4)], outline=[rect(-1866.2, -69., -1799, -54.4), rect(-1866.2, -57, -1849.3, -38.6)]),
    LL('marriott_city_creek', 'Salt Lake Marriott Downtown at City Creek', (-2000.6, -414.5, -1899.9, -350.4), 21.4, marriott_cc, [31553521, 736884424], clear=[rect(-2000.6, -414.5, -1900., -350.4)]),
    LL('city_creek_ramp', 'City Creek car park entrance', (-1885.5, -387., -1849.3, -351.4), 22.7, cc_ramp, [415547800]),
    LL('regent_tower', 'The Regent', (-1732.2, -400.2, -1674.7, -349.9), 24., regent, [157327544, 1318908406, 425352410, 537184737, 1318908407]),
    LL('cheesecake_regent', 'Cheesecake Factory and Regent Street gate', (-1657.4, -414.6, -1611.9, -351.), 23.6, cheesecake, [230153664, 1025251117]),
    LL('harmons_city_creek', 'Harmons City Creek', (-1483.6, -428.8, -1395.5, -351.8), 22.4, harmons, [172543260]),
    LL('why_kiki_row', 'Why Kiki, Topshelf and The Ivy', (-1984., -310.8, -1928., -279.2), 21., kiki, [1318861636, 1318861635, 227685828]),
    LL('dinwoodey', 'Dinwoodey Building', (-1912., -310., -1892.2, -274.9), 21.8, dinwoodey, [1004511261]),
    LL('brownstone_priority', 'The Brownstone and Priority Dispatch', (-1711., -310.9, -1674.9, -275.5), 23., brownstone, [431093728, 224509151], clear=[rect(-1669.9, -312.5, -1668.5, -311.9)]),
    LL('capital_grille', 'The Capital Grille', (-1660.9, -312.8, -1613.9, -286.9), 23., grille, [227854249]),
    LL('liquor_row_151e', 'State Liquor and Wine Store, 167 and 179 East 300 South', (-1392.2, 99.2, -1316.3, 132.4), 11.6, liquor, [1313099156, 595952037, 595951151]),
    LL('broadway_center_parking', 'Broadway Center parking and Copper Common', (-1440.3, 75.3, -1402.7, 132.2), 12., bcpark, [1082159555]),
    LL('gallivan_parking', 'Gallivan parking and Spitz', (-1700.2, 68.4, -1605.85, 132.1), 13.2, gallpark, [172283998]),
    LL('broadway_media', 'Broadway Media Building', (-1999.7, 86.3, -1929.8, 131.9), 12.8, bmedia, [35967063, 1586847429, 1586847426, 1586847428, 1586847427, 1434770742]),
    LL('heber_wells', 'Heber M. Wells Building', (-1406.6, 180.4, -1332.6, 236.8), 12.2, heber, [595952140]),
    LL('workforce_140e', '140 East 300 South', (-1466.6, 172.9, -1419.4, 242.2), 10.1, dws, [595952138]),
    LL('strada_30e', 'Strada, 30 East 300 South, and its parking deck', (-1707.7, 172., -1661.5, 272.), 11.9, strada, [35919412]),
    LL('broadway_35w', '35 West 300 South', (-1899.2, 172., -1879.6, 222.2), 11.7, w35, [227710692]),
    LL('green_pig', "The Green Pig and Momo's", (-1687.6, 352.8, -1668.5, 374.4), 8.3, greenpig, [227710693, 981864883]),
    LL('exchange_plaza', 'Exchange Plaza and 51 East 400 South', (-1648.2, 348.8, -1588.1, 374.2), 8.4, exchange, [227710684, 33193770]),
    LL('city_centre_1', 'City Centre 1, 175 East 400 South', (-1409.1, 288., -1316.9, 373.4), 8.6, citycentre, [595951861, 1528300335, 1528300336, 1528300337, 1528300338, 1528300339, 1528300340, 1528300341]),
]
