# Main Street, State Street and 400 South, second half: 143 South Main (Tribune), 170 South Main, Gateway Tower West ("Beneficial Tower" in OSM, 15 West South Temple), 215 South State, Zions Bank at 700 East, KeyBank Tower (36 South State)
import kit, math, numpy as np
from kit import *
# ---------------------------------------------------------------- 143 South Main, the Salt Lake Tribune Building of 1924, now Neumont College
# photos: Commons "Tribune building slc.jpg" (CC BY-SA 4.0, Ricardo630), "Tribune Building Salt Lake City Utah.JPG" (CC BY-SA 3.0, Stephaniet); driving video ypB8tCnoslk 1650-1668 (south wall blank, flags black and yellow)
mat('trib', (.305, .183, .098), .88, 'brick', 1.6, course=.075, block=.21, joint=.008, js=.35, grime=.4, alt=(.225, .125, .064), var=.75); mat('tribside', (.275, .178, .115), .9, 'brick', 1.6, course=.075, block=.21, joint=.008, js=.3, grime=.55, alt=(.215, .137, .088), var=.6)
mat('tribterra', (.455, .275, .175), .55, 'none', 2., course=.9, block=.8, joint=.012, js=.3, grime=.35); mat('tribbase', (.365, .178, .085), .6, 'plaster', 2., course=.95, block=1.1, joint=.012, js=.3, grime=.35, alt=(.325, .158, .074), var=.4); mat('tribfoot', (.120, .060, .040), .7, 'stone', 2., grime=.4); mat('triblet', (.045, .038, .034), .5, 'metal', 2.)
mat('flagblack', (.012, .012, .013), .8, 'none', 2.); mat('flagyellow', (.62, .40, .012), .8, 'none', 2.)
def tribune(b):
    b.small = .3; b.floodf = lambda x, y, z, n: .5 if y < 7.6 and n[0] < -.5 else 0.; x0, x1, z0, z1 = -1759., -1743., -220.75, -197.2; H = 40.; A = 7.45; s = 3.36; T = 36.85; B, C, K = 'trib', 'tribterra', 'tribbase'
    G = dict(glass=(.50, .54, .60), mirror=.22, frame=(.016, .013, .012), fw=.075, lit=.35, cool=.5, blinds=.55, room=1)
    w = b.side(x0, z0, x1, z1, 'w'); L = w.L; c = L / 5; q = -.22
    for i in range(10):                                                         # nine floors of paired windows between piers
        u0 = i * c / 2; a = 1.27 if i % 2 == 0 else c / 2 - 1.27; w.face(u0, u0 + c / 2, A, A + 9 * s, q, B, Pat(c / 2, s, a - .77, a + .77, .30, 2.46, .22, 0, 1, 2, **G), 1, 9)
        if not b.lod: [w.box(u0 + a - .84, u0 + a + .84, A + k * s + .18, A + k * s + .30, q, q + .10, C, bottom=False) for k in range(9)]; [w.box(u0 + a + e - .15, u0 + a + e + .15, A + 7 * s + 2.72, A + 7 * s + 3.36, q, q + .04, C) for e in (-.4, 0, .4)]
    w.face(0, L, A + 9 * s, H, q, C)
    for i in range(6):
        u = i * c; lo, hi = max(0, u - .52), min(L, u + .52); a, e = max(0, u - .30), min(L, u + .30); w.box(lo, hi, A, T, q, -.08, B, top=0, bottom=False, always=True); w.box(a, e, A, T, -.08, 0, B, top=0, bottom=False)
        m = min(max(u, .22), L - .22)
        if not b.lod: w.box(m - .07, m + .07, A, T, 0, .06, C, top=0, bottom=False); w.boss(m, T + .05, .24, .42, 0, .22, C, 6); w.box(m - .22, m + .22, T + .4, H - .1, 0, .12, C); [w.box(m + e_ - .05, m + e_ + .05, T + .6, H - .5, .12, .17, C, bottom=False) for e_ in (-.13, 0, .13)]
        w.box(lo, hi, T, H, q, 0, C, always=True)
        x, y, z = w.p(m, 0, -.22); b.lathe(x, z, [(.44, H), (.44, H + .16), (.34, H + .22), (.34, H + .34), (.20, H + .62), (.25, H + .80), (.14, H + .95), (.18, H + 1.12), (0, H + 1.38)], C, 7)
    for i in range(5):
        u = (i + .5) * c; w.box(u - .27, u + .27, A, T, q, -.10, B, top=0, bottom=False)
        if b.lod: continue
        [w.box(u + e_ - .06, u + e_ + .06, A, T, -.10, -.04, B, top=0, bottom=False) for e_ in (-.14, .14)]; w.boss(u, T + .05, .17, .30, -.1, .08, C, 5); w.box(u - .17, u + .17, T + .3, H - .1, q, .02, C); x, y, z = w.p(u, 0, -.15); b.lathe(x, z, [(.26, H), (.26, H + .1), (.14, H + .34), (.17, H + .5), (0, H + .78)], C, 6)
        for t in (-1, 1): u2 = u + t * c / 4 + t * .02; [w.box(u2 + e_ - .13, u2 + e_ + .13, T + .75, H - .75, q, q + .07, C) for e_ in (-.33, .33)]; w.boss(u2, T + .45, .22, .24, q, q + .1, C, 5); w.box(u2 - .70, u2 + .70, T - .06, T + .08, q, -.06, C)
    if not b.lod: [w.box(0, L, H - a, H - e, q, o, C) for a, e, o in ((.42, .30, -.10), (.24, .02, .02))]
    # ---- the base: arch, three shop bays, arch, in smooth terracotta
    ar = lambda u: Hole(u, 0, 3.15, 5.55, 1, .75, None, back='void', trim=(.30, .14), mat=K, seg=12); sh = lambda u: Hole(u, .28, 3.72, 5.2, 0, .45, None, back='triblet', mat=K); us = [c / 2 + .1] + [c * k for k in (1.5, 2.5, 3.5)] + [L - c / 2 - .1]; w.holes(0, L, 0, A, [ar(us[0]), sh(us[1]), sh(us[2]), sh(us[3]), ar(us[4])], K, .06)
    S = dict(glass=(.22, .26, .26), mirror=.22, frame=(.02, .017, .016), lit=.9, cool=.15, blinds=0, room=2)
    for u in us[1:4]: w.face(u - 1.86, u + 1.86, .28, 2.85, -.33, 'triblet', Pat(3.72, 2.57, .05, 3.67, .05, 2.5, .04, 0, 2, 1, .06, **S), 1, 1); w.face(u - 1.86, u + 1.86, 3.2, 5.48, -.33, 'triblet', Pat(3.72, 2.28, .05, 3.67, .05, 2.23, .04, 0, 2, 1, .06, **S), 1, 1)
    for u in (us[0], us[4]):
        w.box(u - 1.57, u + 1.57, 2.75, 3.35, -.69, -.40, 'triblet', always=True); w.face(u - 1.57, u + 1.57, 0, 2.75, -.62, 'triblet', Pat(3.14, 2.75, .05, 3.09, .03, 2.7, .04, 0, 4, 1, .07, **S), 1, 1); ys = 5.55 - 1.575; R = 1.57; w.poly([(u - R, 3.35), (u + R, 3.35)] + [(u + R * math.cos(k * math.pi / 10), ys + R * math.sin(k * math.pi / 10)) for k in range(11)], -.62, 'triblet', pat=Pat(3.14, 2.2, .02, 3.12, 0, 2.19, .04, 0, 6, 1, .05, **S), uv0=(u - R, 3.35))
    w.text('143', us[4], 2.9, .3, -.40, -.38, 'white')
    if not b.lod:
        for u, hw in [(0.3, .3), (L - .3, .3)] + [(c * k, .42) for k in (1, 4)]: [w.box(u - hw + (e_ + .12) * 2 * hw, u - hw + (e_ + .30) * 2 * hw, .7, 7., .06, .13, K, bottom=False) for e_ in (0, .29, .58)]; w.box(u - hw, u + hw, 0, .75, .06, .16, 'tribfoot')
        for k in (2, 3): u = c * k; w.box(u - .45, u + .45, 0, .9, .06, .10, 'tribfoot'); w.box(u - .45, u + .45, 4.7, 5.48, .06, .10, K); [w.box(u + e_ - .07, u + e_ + .07, 4.75, 5.5, .10, .17, K) for e_ in (-.28, 0, .28)]
        def frame(a, e, y, t, o=.06): [w.box(*r, o, o + .05, K) for r in ((a, e, y, y + .07), (a, e, t - .07, t), (a, a + .07, y, t), (e - .07, e, y, t))]
        m = L / 2; frame(m - 4.6, m + 4.6, 5.72, 6.62); frame(m - 4.45, m + 4.45, 5.82, 6.52); [frame(m + e_ - .4, m + e_ + .4, 5.75, 6.55) for e_ in (-5.5, 5.5)]; w.text('NEUMONT UNIVERSITY', m, 5.98, .40, .06, .12, 'triblet', 'DejaVu Sans', 'normal')
    b.moulding(rect(x0 - .06, z0 - .0, x1, z1), 0, [(0, 6.98), (.05, 7.0), (.05, 7.12), (.16, 7.16), (.20, 7.28), (.16, 7.40), (.04, 7.46), (-.3, 7.46)], K, closed=False, edges=(3,))
    for k, u in enumerate((c * .5 + .1, c * 1.5 - .35, c * 2.5 - .35, c * 3.5 - .35, L - c * .5 - .4)):                                 # five flags on slanted poles
        p0, p1 = w.p(u, 7.9, .1), w.p(u, 11.0, 2.0); b.bar(p0, p1, .035, 'dark', 5); m_ = 'flagblack' if k % 2 == 0 else 'flagyellow'
        if b.lod: continue
        P = lambda t, h: w.p(u + .4 * h + .22 * math.sin(h * 2.4 + k), 7.9 + 3.1 * t - h, .1 + 1.9 * t - .30 * h); b.lathe(p1[0], p1[2], [(0, p1[1] - .07), (.07, p1[1]), (0, p1[1] + .07)], 'white', 6)
        for i in range(4):
            r, t = i * .5, (i + 1) * .5; Q = [P(.42, r), P(.97, r), P(.97, t), P(.42, t)]; n = w.N(.9, 0, .25 * (-1) ** i); b.quad(Q, n, m_); b.quad(Q[::-1], tuple(-v for v in n), m_)
    # ---- the other walls: brick, blank to the south and to the yard
    S_ = 'tribside'; w = b.side(x0, z0, x1, z1, 's'); w.face(0, w.L, 0, H, 0, S_); w.box(0, .8, A, H - .5, 0, .10, B, bottom=False); w = b.side(x0, z0, x1, z1, 'e'); w.face(0, w.L, 0, H, 0, S_)
    w = b.side(x0, z0, x1, z1, 'n'); L = w.L; N_ = dict(G, blinds=.4); w.face(0, L, 0, A, 0, S_); w.face(0, L, H - .3, H, 0, S_)
    r = -.35; w.face(3.2, L - 1.3, A, H - .3, r, B, Pat(L - 4.5, s, L - 6.3 - 3.2 + .0, L - 5.2 - 3.2, .3, 2.4, .2, 0, 1, 2, **N_), 1, 9); w.box(0, 3.2, A, H - .3, r, 0, B, always=True, front=False); w.box(L - 1.3, L, A, H - .3, r, 0, B, always=True); w.face(0, 3.2, A, H - .3, 0, B, Pat(3.2, s, 1.1, 2.1, .3, 2.4, .2, 0, 1, 2, **N_), 1, 9)
    P = rect(x0, z0, x1, z1); b.top(P, 39.3, 'roof'); b.parapet(P, 39.3, .7, .35, C)
    # ---- stair and lift tower, shafts, the low rear building
    b.extrude(rect(-1749., -202.9, -1736.1, z1 - .02), 10., 44.9, S_, 'roof'); b.parapet(rect(-1749., -202.9, -1736.1, z1 - .02), 44.9, .55, .3, S_); b.extrude(rect(-1743.2, -215.8, -1736.2, -212.1), 10., 37.4, S_, 'roof')
    b.extrude(rect(-1743.2, -221.2, -1711.7, -197.1), 0, 11.1, S_, 'roof'); b.extrude(rect(-1736.3, -215.7, -1717.4, -212.3), 11., 14.8, 'machine', 'roof'); b.extrude(rect(-1719.8, -220.9, -1712, -215.7), 11., 14.6, S_, 'roof')
    for x, z, a, d, h in ((-1753.4, -209., 1.6, 6., 1.7), (-1754.2, -202.3, 2.6, 2.6, 2.4), (-1746.2, -214.6, 1.5, 4.8, 1.9), (-1754.3, -215.6, 2.4, 2., 1.7), (-1747., -209.6, 2.2, 1.5, 1.)): b.box(x, 39.25, z, a, h, d, 'machine', 'machine')
    for x, z, a, d, h in ((-1723.5, -207.6, 13., .9, 2.), (-1722., -205., 11., 1., 1.6), (-1739.2, -205.6, 6.6, 2., 1.2)): b.box(x, 11.05, z, a, h, d, 'machine', 'machine')

# ---------------------------------------------------------------- 170 South Main, the U.S. Bank Building (Wells Fargo Plaza, First Interstate) at 200 South
# photos: Commons "Slc us bank building.jpg" (2013, CC BY-SA 3.0, Ricardo630), "Salt lake city main street 2009.jpg" (north side; public domain, UtahStizzle); driving videos ypB8tCnoslk 1618-1655, iUR8QeqjAe0 1480-1540
mat('uspanel', (.172, .147, .127), .5, 'none', 4., grime=.15); mat('usdark', (.050, .036, .030), .35, 'stone', 2.4, course=1.4, block=1.8, joint=.012, js=.4, grime=.15); mat('uspier', (.150, .120, .100), .5, 'none', 3., course=1.3, block=9., joint=.02, js=.4); mat('usred', (.62, .012, .030), .5, 'none', 9.); mat('ussign', (.72, .72, .72), .5, 'none', 9.); mat('usback', (.30, .30, .30), .8, 'concrete', 3., grime=.5); mat('senor', (.75, .42, .03), .5, 'none', 9.); kit.GLOW |= {'usred', 'ussign', 'senor'}
def fil(P, r, n=6):
    """An outline whose corners are rounded with tangents of length r[i], in n flat pieces."""
    out = []
    for i, p in enumerate(P):
        if not r[i]: out.append(p); continue
        a, c = P[i - 1], P[(i + 1) % len(P)]; u, v = [np.array(q) - p for q in (a, c)]; u, v = u / np.linalg.norm(u), v / np.linalg.norm(v); s, e = np.array(p) + u * r[i], np.array(p) + v * r[i]; w = (u + v) / np.linalg.norm(u + v); half = math.acos(float(np.clip(u @ v, -1, 1))) / 2; R = r[i] * math.tan(half); m = np.array(p) + w * R / math.sin(half); a0 = math.atan2(*(s - m)[::-1]); a1 = math.atan2(*(e - m)[::-1]); d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(float(m[0] + R * math.cos(a0 + d * k / n)), float(m[1] + R * math.sin(a0 + d * k / n))) for k in range(n + 1)]
    return out
def shield(w, u, v, k, o, red='usred', white='ussign'):
    """The bank's sign: a red shield with 'us', then 'bank'; k: height of the shield."""
    P = [(u, v + k * .16), (u + k * .7, v), (u + k * 1.4, v + k * .16), (u + k * 1.4, v + k), (u, v + k)]; w.poly(P, o + .3, red); w.edge(P, o, o + .3, red); w.text('us', u + k * .7, v + k * .32, k * .54, o + .3, o + .36, white, 'Arial', 'black'); w.text('bank', u + k * 2.92, v + k * .18, k * .74, o + .1, o + .34, white, 'Arial', 'black')
    if w.s.lod: w.face(u + k * 1.5, u + k * 4.3, v + k * .25, v + k * .75, o + .3, white)
def usbank(b):
    M = 'uspanel'; b.small = .4; xw, xe, zn, zs = -1844.2, -1797.85, -154.95, -108.75; s = 3.95; V = 9.2; top = 64.3
    C = [(xw, zs), (-1827.2, zs), (xe, -137.6), (xe, zn), (-1828.8, zn), (xw, -138.4)]; T = cw(fil(C, [0, 5.8, 5.8, 0, 5.8, 5.8])); G = dict(glass=(.26, .36, .50), mirror=.34, frame=(.02, .018, .017), fw=.045, lit=.45, cool=.65, blinds=.12, cap=.035, capc=(.045, .038, .034))
    for w in b.walls(T):
        L = w.L; west = w.n[0] < -.99; n = max(1, round(L / 1.85)); c = L / n; pat = Pat(c, s, 0, c, 1.62, 3.76, .10, 0, 1, 1, **G); pl = Pat(c, s, 0, .01, 0, .01, .02, cap=.035, capc=(.045, .038, .034)); b.m = M
        ends = (0, 0)
        if L > 9 and not west: g = w.p(0, 0)[0], w.p(0, 0)[2]; f = w.p(L, 0)[0], w.p(L, 0)[2]; ends = tuple(1 if min(math.hypot(q[0] - x, q[1] - z) for x, z in ((xw, zs), (xe, zn))) < .1 else 0 for q in (g, f))
        u0, u1 = ends[0] * 1.5 * c, L - ends[1] * 1.5 * c; full = Pat((u1 - u0) / max(1, round((u1 - u0) / 1.85)), s, 0, None, 1.62, 3.76, .10, 0, 1, 1, **G)
        if west: w.face(0, L, V, top, 0, 'usback', pl, n, 14)
        else:
            w.face(u0, u1, V, V + 13 * s, 0, M, full, None, 13); w.face(0, L, V + 13 * s, top, 0, M, pl, n, 1)
            for a, e in ((0, u0), (u1, L)): w.face(a, e, V, V + 13 * s, 0, M, Pat(c, s, 0, .01, 0, .01, .02, cap=.035, capc=(.045, .038, .034)), None, 13)
            if not b.lod: [w.box(u0, u1, V + k * s + 1.50, V + k * s + 1.64, 0, .03, 'uspier', bottom=False) for k in range(13)] if L > 9 else 0
    b.top(T, 61.7, 'roof'); b.parapet(T, 61.7, top - 61.7, .35, M)
    # ---- on the roof: the diagonal block of the lifts, plant beside it
    b.extrude([(-1818., -148.2), (-1811.3, -142.), (-1821.5, -131.3), (-1828.2, -137.6)], 61.6, 66.2, M, 'roof'); b.extrude([(-1829.2, -136.6), (-1827.6, -134.8), (-1835., -128.4), (-1836.8, -130.2)], 61.6, 65.2, 'machine', 'machine'); b.extrude([(-1822.5, -130.5), (-1821.2, -128.8), (-1828.4, -123.2), (-1829.6, -125.)], 61.6, 64.6, 'machine', 'machine'); b.extrude([(-1829.5, -125.4), (-1828.2, -121.2), (-1832., -120.2), (-1836.8, -124.2)], 61.6, 63.8, 'machine', 'machine')
    # ---- the skirt of dark glass over a granite band on round piers
    Q = [(xe, zn), (xe, -143.8), (-1798.4, -140.8), (-1798.9, -126.2), (-1801., -121.9), (-1806., -116.2), (-1811., -111.9), (-1816., -109.4), (-1821., -108.8), (-1830., zs), (xw, zs)]; F = 3.75; K = 5.35; ct = cw(Q + [(xw, zn)]); D = 'usdark'
    for i in range(len(Q) - 1):
        w = b.wall(Q[i + 1], Q[i]) if Wall(b, Q[i], Q[i + 1]).p(0, 0, 1)[0] < Wall(b, Q[i], Q[i + 1]).p(0, 0, 0)[0] - 1 else b.wall(Q[i], Q[i + 1])
        w.face(0, w.L, F, K, 0, D); w.box(0, w.L, F - .12, F + .02, -.5, .03, 'uspier')
        a, e = Q[i], Q[i + 1]
        def inner(p):                                                           # the nearest point of the tower's foot
            t = [np.array(q) for q in T]; best = None
            for j in range(len(t)):
                d = t[(j + 1) % len(t)] - t[j]; k = float(np.clip((np.array(p) - t[j]) @ d / (d @ d), 0, 1)); q = t[j] + d * k; l = float(np.linalg.norm(q - p))
                if best is None or l < best[0]: best = (l, q)
            return best[1]
        m = max(1, round(w.L / 1.85)); P = [np.array(w.p(w.L * k / m, 0, 0))[[0, 2]] for k in range(m + 1)] if not b.lod else [np.array(w.p(w.L * k, 0, 0))[[0, 2]] for k in (0, 1)]
        for p, q in zip(P, P[1:]):
            r, t = inner(p), inner(q); h = math.hypot(V - K, float(np.linalg.norm((r + t) / 2 - (p + q) / 2))); l = float(np.linalg.norm(q - p)); b.quad([(p[0], K, p[1]), (q[0], K, q[1]), (t[0], V, t[1]), (r[0], V, r[1])], None, 'dark', Pat(1.85, h, 0, 1.85, 0, h, .05, 0, 1, 1, .05, (.03, .027, .025), 0, (.10, .10, .10), .085, lit=.25, cool=.4), [(0, 0), (1.85 if not b.lod else l, 0), (1.85 if not b.lod else l, h), (0, h)])
    b.top(ct, F, 'usdark', down=True, ao=.5); inn = grow(ct, -3.2); GG = dict(glass=(.17, .18, .18), mirror=.17, frame=(.10, .09, .08), lit=.9, cool=.25, blinds=0, room=3)
    for w in b.walls(inn): w.face(0, w.L, 0, F, 0, D, Pat(1.8, F, .02, 1.78, .12, F - .3, .05, 0, 1, 1, .06, **GG), None, 1)
    for i in range(len(Q) - 1):
        a, e = np.array(Q[i]), np.array(Q[i + 1]); l = float(np.linalg.norm(e - a)); n = max(1, round(l / 7.4))
        for k in range(n): p = a + (e - a) * (k + .5) / n; g = grow(ct, -1.15); c = min(((np.hypot(*(np.array(x) - p)), x) for x in [tuple(np.array(g[j]) + (np.array(g[(j + 1) % len(g)]) - g[j]) * t) for j in range(len(g)) for t in np.linspace(0, 1, 40)]), key=lambda z: z[0])[1]; b.lathe(float(c[0]), float(c[1]), [(.62, 0), (.62, F)], 'uspier', 12)
    d = b.wall(*[Q[4], Q[6]]) if Wall(b, Q[4], Q[6]).n[0] > 0 else b.wall(Q[6], Q[4]); m = d.L / 2; w = d
    b.extrude(grow([Q[3], Q[5], Q[7], (-1819., -114.), (-1806., -127.)], -.6), -.3, .30, 'uspier', 'slab')
    # ---- signs: on the diagonal, on the north side, and small above the door
    for w in b.walls(T):
        if w.L > 25 and w.n[0] > .5 and w.n[1] > .5: shield(w, w.L / 2 - 6.6, 61.0, 3.0, .02)
        if w.L > 20 and w.n[1] < -.99: shield(w, 2.9, 61.0, 3.0, .02)
    for i, (t, sz) in {5: ('', 0), 3: ('MI BUENA VIDA', .5)}.items():
        w = [w for w in (b.wall(Q[i], Q[i + 1]), b.wall(Q[i + 1], Q[i])) if w.n[0] > 0][0]
        if t: w.text(t, w.L / 2, 4.3, sz, 0, .08, 'ussign')
        else: shield(w, w.L / 2 - 2.1, 4.08, .95, .02)
    # ---- the low wing behind the north-west corner
    b.extrude(rect(xw, zn, -1822., -134.), 0, 14., 'usback', 'roof'); w = b.side(xw, zn, xe, zs, 'n'); w.face(0, w.L, 0, V, 0, M); w = b.side(xw, zn, xe, zs, 'w'); w.face(0, w.L, 0, V, 0, 'usback')

# ---------------------------------------------------------------- Beneficial Tower (Gateway Tower West), 15 West South Temple, at the corner of Main
# photos: Commons "City Creek Center - Salt Lake City - 23 July 2026.jpg" (south and west; CC0, Beneathtimp), "City Creek Center, skybridge - Salt Lake City, Utah - 6 July 2024.jpg" (south, east; CC0, Beneathtimp), "Downtown Salt Lake City - panoramio.jpg" (north; CC BY-SA 3.0, hakkun); driving video MLk2w4l98jU 1186-1192 (foot of the north side)
mat('gtstone', (.300, .290, .280), .6, 'none', 4., course=1.457, block=2.1, joint=.02, js=.3, grime=.2, alt=(.275, .266, .257), var=.4); mat('gtrib', (.36, .35, .338), .6, 'none', 4., course=1.457, block=9., joint=.02, js=.3, grime=.2); mat('gtwhite', (.42, .47, .52), .35, 'none', 9.); mat('gtroof', (.50, .52, .53), .45, 'metal', 2.4, metal=.2, course=30., block=.45, joint=.03, js=.35, grime=.1); mat('gtglass', (.03, .035, .045), .3, 'none', 9.); mat('gtcan', (.018, .018, .02), .5, 'none', 2.); mat('gtsill', (.42, .43, .43), .4, 'metal', 2., metal=.2); mat('gtkey', (.60, .02, .03), .5, 'none', 2.); mat('gtfoot', (.022, .020, .021), .3, 'stone', 2., course=1.2, block=1.6, joint=.01, js=.4); mat('gtlouvre', (.20, .20, .20), .6, 'metal', 2., course=.25, block=9., joint=.06, js=.5)
def gateway(b):
    S, R = 'gtstone', 'gtrib'; f = 4.37; A = 69.4; b.small = .4; W = dict(glass=(.30, .38, .50), mirror=.30, frame=(.20, .205, .21), fw=.055, lit=.4, cool=.65, blinds=.1); WG = dict(W, lit=.35)
    def glass(w, u0, u1, y0, y1, o=0., rows=None): n = max(1, round((u1 - u0) / 2.3)); w.face(u0, u1, y0, y1, o, 'gtglass', Pat((u1 - u0) / n, f, 0, None, 0, None, .04, 0, 2, 3, **WG), n, rows or max(1, round((y1 - y0) / f)))
    def cells(w, a, e, y0, y1, n, wh=1.76, ww=2.5, px=2): m = e - a; w.face(a, e, y0, y1, 0, S, Pat(m, (y1 - y0) / n, (m - ww) / 2, (m + ww) / 2, ((y1 - y0) / n - wh) / 2, ((y1 - y0) / n + wh) / 2, .22, 0, px, 1, **W), 1, n)
    def run(w, u, mods, m, yb, ys, D, tops=(79.3, 83.4), ends=(1, 1), low=None, h=75.):
        """A granite front before the glass body: 'c' two windows a floor and low, 't' the same and tall, 's' a glass strip up to a ledge, 'n' a narrow column."""
        u0 = u; n = round((A - yb) / f); prev = 0.; tl = []
        for k in mods:
            e = u + (m if k != 'n' else m * .55); ww = 2.5 if k != 'n' else 1.15; px = 2 if k != 'n' else 1
            if k == 's':
                q = round((A - ys) / f); cells(w, u, e, yb, ys, round((ys - yb) / f)) if ys > yb + 1 else 0; w.face(u, e, ys, 67.8, 0, S, Pat(e - u, f, (e - u - 2.75) / 2, (e - u + 2.75) / 2, 0, None, .2, 0, 3, 3, **W), 1, q); w.face(u, e, 67.8, A, 0, S); T = h
            else: cells(w, u, e, yb, A, n, ww=ww, px=px); T = tops[1 if k == 't' or (k == 'n' and 't' in mods) else 0]
            w.face(u, e, A, 72.5, 0, S, Pat(e - u, 3.1, (e - u - ww) / 2, (e - u + ww) / 2, .92, 2.68, .22, 0, px, 1, **W), 1, 1); w.face(u, e, 72.5, 75., 0, S); w.box((u + e - ww) / 2, (u + e + ww) / 2, 72.55, 74.95, 0, .04, 'gtwhite', bottom=False)
            if T > 80: w.face(u, e, 75., T, 0, S, Pat(e - u, T - 75, (e - u - ww) / 2, (e - u + ww) / 2, .1, 6., .22, 0, px, 4, **W), 1, 1)
            elif T > 76: w.face(u, e, 75., T, 0, S, Pat(e - u, T - 75, (e - u - ww) / 2, (e - u + ww) / 2, .1, 1.8, .22, 0, px, 1, **W), 1, 1)
            w.quad([(u, T, 0), (e, T, 0), (e, T, -D), (u, T, -D)], (0, 1, 0), S)
            if T != prev and (prev or ends[0]): lo = prev if prev else (low or yb); w.quad([(u, min(lo, T), 0), (u, max(lo, T), 0), (u, max(lo, T), -D), (u, min(lo, T), -D)], w.N(-1 if T > prev else 1, 0, 0), S, None, [(0, min(lo, T)), (0, max(lo, T)), (D, max(lo, T)), (D, min(lo, T))])
            tl.append((u, e, k, T)); prev = T; u = e
        if ends[1]: w.quad([(u, low or yb, 0), (u, low or yb, -D), (u, prev, -D), (u, prev, 0)], w.N(1, 0, 0), S, None, [(0, yb), (D, yb), (D, prev), (0, prev)])
        for (a, e, k, T), nx in zip(tl, tl[1:] + [None]):                         # piers: over the ledge they stand free, with a sloping head
            if nx and k == 's' and nx[2] == 's': w.box(e - .62, e + .62, 75., 78.6, -D, .06, S, always=True); w.prism(e, 1.24, [(-D, 78.6), (.06, 78.6), (-.5, 79.6), (-D, 79.6)], S)
            if nx and not b.lod: [w.box(e + s * .32 - .1, e + s * .32 + .1, yb, min(max(T, nx[3]), 79.), 0, .13, R, top=R, bottom=False) for s in (-1, 1)]
        if not b.lod: [w.box(q - .12, q + .12, yb, tl[i][3] - .8, 0, .13, R, bottom=False) for q, i in ((u0 + .35, 0), (u - .35, -1))]
        return tl
    # ---- the glass body: octagon with steps, and the higher ring that comes forward at the north-east corner
    ring = [(-1853.3, -542.5), (-1845.8, -549.9), (-1811.7, -549.9), (-1808.8, -550.3), (-1806.6, -550.3), (-1800.5, -544.2), (-1800.5, -541.9), (-1800.5, -526.), (-1804., -522.3), (-1845.8, -522.25), (-1853.2, -529.8)]; inner = [(-1849.9, -541.1), (-1843.3, -547.7), (-1816.7, -547.7), (-1816.7, -549.7), (-1806.7, -550.2), (-1800.6, -544.1), (-1801.2, -534.1), (-1802.1, -531.), (-1808.6, -524.4), (-1843.3, -524.4), (-1849.9, -531.)]
    for w in b.walls(ring): glass(w, 0, w.L, .0, 82.6, 0, 19); w.face(0, w.L, 82.6, 83.2, 0, 'gtwhite')
    b.top(ring, 83.2, 'roofdark')
    for w in b.walls(inner): w.face(0, w.L, 83.2, 85.7, 0, 'gtglass', Pat(1.15, 2.5, 0, None, .1, 2.4, .04, 0, 1, 1, **WG), None, 1); w.box(-.1, w.L + .1, 85.7, 86.5, 0, .25, 'gtwhite')
    b.top(inner, 86.4, 'roofwhite'); e8 = cw([(-1848.9, -540.3), (-1842.2, -547.), (-1810., -547.), (-1802.9, -540.3), (-1802.9, -532.2), (-1810., -525.3), (-1842.2, -525.3), (-1848.9, -532.2)]); t4 = rect(-1841., -540.3, -1809.7, -531.6); P = [(-1842.2, -547.), (-1810., -547.), (-1802.9, -540.3), (-1802.9, -532.2), (-1810., -525.3), (-1842.2, -525.3), (-1848.9, -532.2), (-1848.9, -540.3)]; q = [(-1841., -540.3), (-1809.7, -540.3), (-1809.7, -531.6), (-1841., -531.6)]; y, H = 86.5, 91.9
    v = lambda p, h: (p[0], h, p[1])
    for i, (a, e) in enumerate(((0, 1), (2, 3), (4, 5), (6, 7))): p0, p1, q0, q1 = P[a], P[e], q[i], q[(i + 1) % 4]; L = math.dist(p0, p1); l = math.dist(q0, q1); d = math.hypot(H - y, math.dist(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2))); b.quad([v(p1, y), v(p0, y), v(q0, H), v(q1, H)], None, 'gtroof', None, [(0, 0), (L, 0), ((L + l) / 2, d), ((L - l) / 2, d)]); p2 = P[(e + 1) % 8]; L = math.dist(p1, p2); b.tri([v(p2, y), v(p1, y), v(q1, H)], None, 'gtroof', [(0, 0), (L, 0), (L / 2, d)])
    for w in b.walls(e8): w.face(0, w.L, 86.3, 86.5, 0, 'gtwhite')
    well = [(-1829., -537.), (-1813.7, -537.), (-1813.7, -531.7), (-1829., -531.7)]; b.top(t4, H, 'gtroof', [well]); b.top(well, 88., 'roofdark')
    for w in b.walls(well): w.quad([(0, 88., 0), (0, H, 0), (w.L, H, 0), (w.L, 88., 0)], tuple(-k for k in w.N()), 'gtlouvre')
    if not b.lod: b.bar((-1809.7, H, -538.), (-1809.7, H + 2.6, -538.), .05, 'steel'); b.bar((-1841., H, -540.), (-1841., H + 1.8, -540.), .05, 'steel')
    # ---- north: seven granite bays, four strips, down to the shops on South Temple
    n = b.wall((-1847.9, -551.65), (-1809.3, -551.65)); m = n.L / 8.55; tl = run(n, 0, 'nttsssscc', m, A - 14 * f, A - 14 * f, 1.8, low=0.)
    def shops(w, us, y=A - 14 * f, bank=2):
        for i, (a, e) in enumerate(us):
            m_ = e - a; h_ = m_ / 2 - .72; c = (a + e) / 2; DK_ = dict(W, room=0, lit=.9, cool=.15, blinds=0., glass=(.10, .11, .12), mirror=.20, frame=(.30, .30, .30))
            w.face(a, e, 0, .55, 0, 'gtfoot'); w.face(a, e, .55, 4.15, 0, S, Pat(m_, 3.6, m_ / 2 - h_, m_ / 2 + h_, 0, 3.5, .3, 0, 1, 1, **DK_), 1, 1); w.face(a, e, 4.15, 5.3, 0, S, Pat(m_, 1.15, m_ / 2 - h_, m_ / 2 + h_, .3, 1.1, .2, 0, 2, 1, **DK_), 1, 1); w.face(a, e, 5.3, y, 0, S, Pat(m_, y - 5.3, m_ / 2 - h_, m_ / 2 + h_, .95, y - 5.45, .2, 0, 2, 1, **W), 1, 1)
            w.box(c - h_ - .1, c + h_ + .1, 4.12, 4.4, 0, 1.15, 'gtcan', always=True); w.quad([(c - h_, 5.3, .06), (c + h_, 5.3, .06), (c + h_, 6.2, .34), (c - h_, 6.2, .34)], w.N(0, -.3, 1), 'gtsill')
            if b.lod: continue
            w.quad([(c - h_, 6.2, 0), (c + h_, 6.2, 0), (c + h_, 6.2, .34), (c - h_, 6.2, .34)], (0, 1, 0), 'gtsill'); [w.box(c + s_ * (h_ + .05) - .06, c + s_ * (h_ + .05) + .06, .55, y - .15, 0, .1, 'gtsill', bottom=False) for s_ in (-1, 1)]
            if i < bank: w.text('KeyBank', c + .4, 5.5, .5, .36, .36, 'dark', 'Arial', 'bold', simp=.04); w.box(c - h_ + .35, c - h_ + .6, 5.5, 5.95, .3, .4, 'gtkey')
    us = [(a, e) for a, e, k, T in tl]; shops(n, us[1:]); n.face(us[0][0], us[0][1], 0, 8.22, 0, S)
    if not b.lod: [n.box(e - .5, e + .5, 0, 1.1, 0, .16, 'gtfoot') for a, e in us]; [(n.boss(e, 4.9, .28, .22, .1, .55, 'steel', 6), n.box(e - .1, e + .1, 2.1, 4.5, .1, .26, 'lampglow')) for a, e in us[1:-1]]
    # ---- south: over the roofs of City Creek
    s = b.wall((-1808.2, -520.8), (-1846.4, -520.8)); run(s, 0, 'nccssssstt', s.L / 9.55, A - 11 * f, A - 9 * f, 1.7); s.quad([(0, A - 11 * f, 0), (s.L, A - 11 * f, 0), (s.L, A - 11 * f, -1.5), (0, A - 11 * f, -1.5)], (0, -1, 0), S)
    # ---- the two lower blocks to the west, the middle bay of the east side
    for z0, z1, zs in ((-551.6, -540., -547.9), (-532.2, -520.8, -524.7)):
        r = rect(-1852.6, z0, -1849.4, z1); top = 74.2
        for d in 'nsw': w = b.side(-1852.6, z0, -1849.4, z1, d); (cells(w, 0, w.L, A - 15 * f, A, 15, ww=1.1, px=1) if d != 'w' else w.face(0, w.L, 0, A, 0, S)); w.face(0, w.L, A, top, 0, S); d != 'w' and w.face(0, w.L, 0, A - 15 * f, 0, S)
        za, zb = min(zs, z1 if z0 < -545 else z0), max(zs, z1 if z0 < -545 else z0); w = b.side(-1854.55, za, -1852.6, zb, 'w'); h = w.L / 2; [cells(w, k * h, k * h + h, A - 14 * f, A + f, 15, ww=2.2) for k in (0, 1)]; w.face(0, w.L, 0, A - 14 * f, 0, S); w.face(0, w.L, A + f, top, 0, S)
        for d in 'ns': w2 = b.side(-1854.55, za, -1849.4, zb, d); w2.face(0, w2.L, 0, top, 0, S)
        b.top(rect(-1854.55, za, -1849.4, zb), top, 'roof'); b.top(r, top - .02, 'roof')
        if not b.lod: [w.box(q - .1, q + .1, A - 14 * f, top - .5, 0, .13, R, bottom=False) for q in (.35, h - .32, h + .32, w.L - .35)]
    e_ = b.wall((-1799.2, -539.2), (-1799.2, -528.7)); tl = run(e_, .65, 'tt', 4.6, A - 14 * f, 0, 1.5, tops=(79.3, 81.6), low=0.); shops(e_, [(a, e) for a, e, k, T in tl]); [e_.face(a, c, 0, 81.6, 0, S) for a, c in ((0, .65), (9.85, 10.5))]
    b.top([(-1799.2, -539.2), (-1799.2, -528.7), (-1800.7, -528.7), (-1800.7, -539.2)], 81.6, S); [b.side(-1800.7, -539.2, -1799.2, -528.7, d).face(0, 1.5, 0, 81.6, 0, S) for d in 'ns']
    # ---- granite at the foot of the glass corners; three fins on the north-east corner
    for w in b.walls(ring):
        if w.n[0] > .3 and w.n[1] < -.3:
            for k in (.12, .5, .88): w.box(w.L * k - .22, w.L * k + .22, 67., 86.4, 0, .55, S, always=True)
        for y0, y1, o in ((0, 1., .12), (4.2, 4.9, .10), (8.2, 9.0, .06), (67.8, A, .06)): w.box(0, w.L, y0, y1, 0, o, 'gtfoot' if y0 == 0 else S, bottom=y0 > 0)
        w.face(0, w.L, 72.5, 75., .05, 'gtwhite')

# ---------------------------------------------------------------- 215 South State, the banded office tower at the corner of 200 South
# only the driving video MLk2w4l98jU 284-297 (west and south sides); the north and east sides were never seen and stay plain
mat('ss', (.43, .375, .30), .75, 'concrete', 3.2, course=30., block=6.0, joint=.012, js=.25, grime=.2); mat('ssroof', (.42, .39, .34), .92, 'roof', 4.); mat('ssgran', (.215, .165, .130), .3, 'none', 4., course=1.3, block=9., joint=.01, js=.3, grime=.15); mat('ssbrick', (.092, .043, .032), .8, 'brick', 1.6, course=.09, block=.3, joint=.01, js=.25, grime=.25); mat('ssglass', (.02, .025, .03), .3, 'none', 9.); mat('sscanopy', (.13, .20, .175), .15, 'none', 4., course=30., block=1.5, joint=.05, js=.5); mat('ssdark', (.03, .026, .024), .7, 'none', 4.)
def state215(b):
    S = 'ss'; f = 3.83; Y = lambda k: 12.9 + f * k; b.small = .5; x0, x1, z0, z1 = -1517.2, -1486., -68.5, -25.1
    G = dict(glass=(.38, .52, .72), mirror=.42, frame=(.42, .42, .42), fw=.028, lit=.35, cool=.75, blinds=.12); R = Pat(1.52, f, 0, None, 1.05, 2.65, .10, 0, 1, 1, **G); D = dict(glass=(.30, .36, .42), mirror=.22, frame=(.05, .045, .04), fw=.05, lit=.6, cool=.5, blinds=0., room=3)
    def ribs(w, u0, u1, k0, k1, cap=0.):
        w.face(u0, u1, Y(k0), Y(k1), 0, S, R, None, k1 - k0); w.face(u0, u1, Y(k1), Y(k1) + cap, 0, S)
    def hollow(w, u0, u1, v0, v1, d, back='ssglass', pat=None, side='ssgran', ceil='ssdark', floor=S):
        """A recess: back wall, reveals, ceiling and floor."""
        w.face(u0, u1, v0, v1, -d, back, pat); w.quad([(u0, v1, 0), (u1, v1, 0), (u1, v1, -d), (u0, v1, -d)], (0, -1, 0), ceil, ao=.6)
        if v0 > 1: w.quad([(u0, v0, 0), (u1, v0, 0), (u1, v0, -d), (u0, v0, -d)], (0, 1, 0), floor, ao=.6)
        for u, e in ((u0, 1), (u1, -1)): w.quad([(u, v0, 0), (u, v1, 0), (u, v1, -d), (u, v0, -d)], w.N(e, 0, 0), side, ao=.7)
    # ---- the shaft: storeys of 3.83 m, a ribbon of panes in each; steps down to the south-east on lines at 45 degrees
    A = [(x0, z1), (x0, z0), (-1503., z0), (-1503., -57.4), (-1497.4, -57.4), (-1497.4, -36.2), (-1505.9, -36.4)]; d1, d2, d3 = (-1508.6, z1), (-1497.8, z1), (-1486., -37.2); W = lambda a, e: b.wall(a, e); T = [(k, Y(k)) for k in range(12)]
    w = b.side(x0, z0, x1, z1, 'w'); L = w.L; c = (L - 1.3) / 5; ribs(w, 0, L, 0, 11, 57. - Y(11))
    s = b.side(x0, z0, x1, z1, 's'); ribs(s, 0, 8.6, 0, 9, .8); ribs(s, 8.6, 19.4, 0, 7, .8); ribs(s, 19.4, s.L, 0, 6, .8)
    for a, e, k0, k1, cap in ((A[6], A[0], 9, 11, 57. - Y(11)), (A[5], A[6], 9, 11, 57. - Y(11)), ((-1497.3, -36.2), d1, 7, 9, .8), (d3, d2, 6, 7, .8), (d3, (-1497.3, -36.9), 7, 8, .8), ((-1486.1, -47.2), (-1497.3, -36.2), 8, 10, .8)): q = b.wall(a, e); ribs(q, 0, q.L, k0, k1, cap)
    n = b.side(x0, z0, x1, z1, 'n'); n.face(0, n.L, 7.89, 52., 0, S); n.face(n.L - 14.2, n.L, 52., 57., 0, S); n.face(0, n.L - 6., -1.5, 7.89, 0, S)
    e = b.side(x0, z0, x1, z1, 'e'); hs = [(z1, -37.2, Y(6) + .8), (-37.2, -47.2, Y(8) + .8), (-47.2, z0, Y(10) + .8)]; [e.face(z1 - a, z1 - k, -1.5, h, 0, S) for a, k, h in hs]
    for p, y in ((A, 56.), ([(-1503., z0), (-1486., z0), (-1486., -47.2), (-1497.4, -36.2), (-1497.4, -57.4), (-1503., -57.4)], Y(10)), ([(-1486., -47.2), (-1486., -37.2), (-1497.3, -36.9)], Y(8)), ([A[0], A[6], (-1497.4, -36.2), d1], Y(9)), ([d1, (-1497.4, -36.2), d3, d2], Y(7)), ([d2, d3, (x1, z1)], Y(6))): b.top(p, y, 'ssroof')
    for a, k in ((A[2], A[3]), (A[3], A[4]), (A[4], A[5])): q = b.wall(a, k); q.face(0, q.L, Y(10), 57., 0, S)
    b.extrude(rect(-1502.2, -66.8, -1498.2, -61.4), Y(10), 58.9, 'machine', 'machine'); b.extrude(rect(-1501.4, -54.4, -1498.6, -49.6), 56., 58., 'machine', 'machine'); b.extrude(rect(-1509.6, -42.4, -1506., -39.8), 56., 57.6, 'machine', 'machine')
    if not b.lod: pr = [(A[i], A[(i + 1) % 7]) for i in range(7)]; [q.quad([(0, 56., -.02), (q.L, 56., -.02), (q.L, 57., -.02), (0, 57., -.02)], q.N(0, 0, -1), S) for q in (b.wall(*p) for p in pr)]
    # ---- the west foot: one bay open at the south corner, ribbons, two bays open at the north corner, shops behind granite piers
    cs = [.65 + c * i for i in range(6)]; bk = dict(back='ssglass', pat=Pat(1.6, 2.65, 0, None, .1, 2.5, .05, 0, 1, 1, **dict(D, lit=.4)))
    w.face(0, L, 11.72, 12.9, 0, S); w.face(0, cs[4] + .65, 9.07, 11.72, 0, S, Pat(1.52, 2.65, 0, None, 1.05, 2.65, .10, 0, 1, 1, **G), None, 1); w.face(0, L, 7.89, 9.07, 0, S)
    hollow(w, cs[4] + .65, L - 1.3, 9.07, 11.72, 2.6, **bk); w.face(cs[2] + .65, cs[4] + .65, 5.24, 7.89, 0, S, Pat(1.52, 2.65, 0, None, 1.05, 2.65, .10, 0, 1, 1, **G), None, 1); hollow(w, cs[4] + .65, L - 1.3, 5.24, 7.89, 1.2, **bk); w.face(0, L, 3.7, 5.24, 0, S)
    w.face(cs[2] - .65, L, 0, 3.7, -2.6, 'ssglass', Pat(2.1, 3.7, .03, 2.07, .05, 3.1, .05, 0, 1, 1, **dict(D, lit=.95, cool=.3))); w.quad([(0, 3.7, 0), (L, 3.7, 0), (L, 3.7, -6), (0, 3.7, -6)], (0, -1, 0), 'ssdark', ao=.6)
    for i, u in enumerate(cs): w.box(u - .65, u + .65, 0 if i < 3 else -.1, 3.7, -1.3, 0, 'ssgran', always=True, bottom=False, top=0)
    for i in (0, 1, 5): w.box(cs[i] - .65, cs[i] + .65, 5.24, 7.89 if i < 5 else 11.72, -1.3, 0.02, 'ssgran', always=True, bottom=False, top=0)
    w.box(cs[4] - .65, cs[4] + .65, 5.24, 11.72, -.2, .02, 'ssgran', always=True, bottom=False, top=0)
    xi, zi = x0 + 6., z0 + cs[2]; q = b.wall((xi, zi), (xi, z0)); q.face(0, q.L, 5.24, 7.89, 0, 'ssglass', bk['pat']); q.face(0, q.L, 0, 3.7, 0, 'ssgran', Pat(4., 3.7, .5, 3.5, 0, 3., .2, 0, 2, 1, **D)); q = b.wall((x0, zi), (xi, zi)); q.face(0, 6., 0, 7.89, 0, 'ssgran')
    sl = rect(x0, z0, xi, zi); b.top(sl, 5.24, S); b.top(sl, 7.89, 'ssdark', down=True, ao=.6); n.face(n.L - 6., n.L, 3.7, 5.24, 0, S); n.box(n.L - 6., n.L - 5., 0, 7.89, -1., 0, 'ssgran', always=True, top=0, bottom=False)
    for i, v in ((0, 0.), (0, 5.24)): n.box(n.L - 1.3, n.L, v, 3.7 if v == 0 else 7.89, -1.3, .01, 'ssgran', always=True, top=0, bottom=False)
    # ---- the south foot over the little square: the open storey, a light band, a brick front with doors, the glass roof along the street
    xl = -1505.1 - x0; s.face(0, xl, 11.72, 12.9, 0, S); hollow(s, 1.3, xl, 9.07, 11.72, 2.6, **bk); s.face(0, xl, 7.76, 9.07, 0, S); hollow(s, 0, xl, 0., 7.76, .9, back='ssdark')
    for u in (.65, 8.4): s.box(u - .65, u + .65, 9.07, 11.72, -1.3, .02, 'ss' if u > 1 else 'ssgran', always=True, bottom=False, top=0)
    z2, H = -12.5, 5.4; hl = lambda: [Hole(u, 0, 4.1, 3.3, 0, .62, None) for u in (3.2, 8.6)]
    for q in (b.wall((x0 + .05, z2), (x0 + .05, z1)), b.wall((x0 + 1.35, z1), (x0 + 1.35, z2))): q.holes(0, q.L, -1., H, hl() if q.n[0] < 0 else [Hole(q.L - h.x, 0, h.w, h.h, 0, .62, None) for h in hl()], 'ssbrick'); q.n[0] < 0 and [q.box(u - .09, u + .09, 2.2, 2.75, 0, .1, 'white') for u in (.4, 5.9, q.L - .4)]
    b.wall((x0 + 1.35, z2), (x0 + .05, z2)).face(0, 1.3, -1., H, 0, 'ssbrick'); b.top(rect(x0 + .05, z1, x0 + 1.35, z2), H, 'ssbrick')
    if not b.lod: [w.box(cs[i] + j - .55, cs[i] + j + .55, 0, 3.7, 0, .05, 'ssbrick', bottom=False, top=0) for i in (3, 4, 5) for j in (0,)]
    for yy, d_ in ((4.42, 1), (4.34, -1)): b.quad([(-1517.1, yy, -39.5), (-1517.1, yy, z2), (-1519.7, yy, z2), (-1519.7, yy, -39.5)], (0, d_, 0), 'sscanopy', None, [(0, 0), (27, 0), (27, 2.6), (0, 2.6)])
    q = b.wall((-1519.7, z2), (-1519.7, -39.5)); q.face(0, q.L, 4.27, 4.46, 0, 'steel')
    if not b.lod:
        for k in range(11): z = -39.4 + k * 2.685; b.bar((-1517., 4.25, z), (-1519.65, 4.3, z), .06, 'steel')
        q.text('215 SOUTH STATE', 9.8, 4.5, 1.0, -.35, -.2, 'white', 'Arial', 'normal')
    # ---- the low wing: three terraces that step back at 45 degrees, fascias with dark glass between
    F = [(0., 3.6, 5.6), (5.6, 7.6, 9.7), (9.7, 11.2, 13.6)]; gl = lambda h: Pat(1.52, h, 0, None, .0, None, .10, 0, 1, 1, **G)
    def bands(q, u0, u1, k0, k1, dark=()):
        for k in range(k0, k1):
            lo, a, h = F[k]; q.face(u0, u1, a, h, 0, S)
            if k in dark: hollow(q, u0, u1, lo, a, 2.2, back='ssdark')
            else: q.face(u0, u1, lo, a, -.12, 'ssglass', gl(a - lo) if k else Pat(2.1, 3.6, .03, 2.07, .05, 3.2, .05, 0, 1, 1, **D))
            if k == 0: [q.box(u - .5, u + .5, 0, 3.6, -.12, .02, 'ssgran', always=True, bottom=False, top=0) for u in np.linspace(u0 + .5, u1 - .5, max(2, round((u1 - u0) / 5.5) + 1))]
    p1, p2, p3 = ((x0, -2.), (-1499.6, -19.6)), ((x0, 3.9), (-1499.6, -13.7)), ((x0, 10.2), (-1499.6, -7.3))
    for (a, e_), k in ((p1, 0), (p2, 1), (p3, 2)): q = b.wall(a, e_); bands(q, 0, q.L, k, k + 1); (not b.lod and k < 2) and [q.box(0, q.L, F[k][2] + h, F[k][2] + h + .05, -.15, -.1, 'dark') for h in (.45, .9)]
    v = b.wall((x0, 16.7), (x0, -2.)); bands(v, 0, 5.9, 0, 1); bands(v, 5.9, 12.2, 0, 2); bands(v, 12.2, v.L, 0, 3, dark=(1,))
    b.top([p1[0], p1[1], p2[1], p2[0]], 5.3, 'ssroof'); b.top([p2[0], p2[1], p3[1], p3[0]], 9.3, 'ssroof'); q = b.wall((-1499.6, -7.3), (-1499.6, -19.6)); bands(q, 0, q.L, 1, 3); q = b.wall((-1499.6, -19.6), (-1505.1, z1)); bands(q, 0, q.L, 0, 3)
    LP = [(-1505.1, z1), (-1499.6, -19.6), (-1499.6, -7.3), (x0, 10.2), (x0, 16.7), (x1, 16.7), (x1, z1)]; b.top(LP, 13., 'ssroof'); e = b.wall((x1, z1), (x1, 16.7)); e.face(0, e.L, -1.5, 13.6, 0, S)
    t = b.wall((x1, 16.7), (x0, 16.7)); t.holes(0, t.L, -1.5, 13.6, [Hole(u, .3, 3.6, 2.8, 0, .8, None, back='ssdark') for u in (4.5, 10.5, 22.)], S); U = [(-1504.9, 16.7), (-1505., 10.5), (-1492.8, -1.8), (x1, -1.7), (x1, 16.7)]
    b.extrude(U, 13., 17.8, S, None); b.top(U, 13., 'ssroof'); b.top(rect(-1499.3, 10.6, x1, 16.7), 16.9, 'ssroof'); q = b.wall((-1499.3, 10.6), (x1, 10.6)); q.face(0, q.L, 13., 17.2, 0, S); q = b.wall((-1499.3, 16.6), (-1499.3, 10.6)); q.face(0, q.L, 13., 17.4, 0, S)
    if not b.lod: [b.extrude(rect(*r), 13., h, 'machine', 'machine') for r, h in (((-1490., -24., -1487.4, -18.5), 14.4), ((-1489.8, -1., -1486.4, 6.5), 15.1), ((-1499., 6.8, -1493.5, 9.8), 14.5), ((-1495.4, 1., -1493., 4.5), 15.4))]

# ---------------------------------------------------------------- Zions Bank, 701 East 400 South: a round pavilion under 24 radial vaults
# driving videos 5Q2tDlBEVRY 479-485 (from the south-east), ypB8tCnoslk 1349-1352 (from the south-west); the north and east were never seen and stay plain
mat('zbcream', (.50, .455, .375), .75, 'concrete', 2.6, grime=.3); mat('zbroof', (.085, .115, .130), .8, 'metal', 2.6, grime=.35); mat('zbglass', (.018, .018, .020), .25, 'none', 9.); mat('zbbar', (.085, .078, .066), .5, 'metal', 2.); mat('zbjoint', (.075, .068, .058), .95, 'concrete', 1.5)
mat('zbrock1', (.34, .305, .245), .9, 'stone', 1.3, grime=.3); mat('zbrock2', (.27, .245, .20), .9, 'stone', 1.3, grime=.3); mat('zbrock3', (.40, .355, .28), .9, 'stone', 1.3, grime=.3); mat('zbwall', (.31, .28, .23), .9, 'concrete', 2.6, grime=.3); mat('zbblue', (.012, .075, .32), .45, 'none', 9.); mat('zbwhite', (.66, .66, .64), .5, 'none', 9., grime=.15); mat('zbled', (.02, .02, .022), .35, 'none', 9.)
def zions(b):
    b.small = .4; cx, cz, R, Rg = -46.2, 353.8, 10.25, 9.25; N_ = 24; q = 4 if b.lod else 8; tau = 2 * math.pi; C = 'zbcream'
    P = lambda r, a: (cx + r * math.cos(a), cz + r * math.sin(a)); G = dict(glass=(.10, .13, .16), mirror=.30, frame=(.09, .085, .075), fw=.035, lit=.95, cool=0., blinds=0., room=3)
    # the vaults: at the rim a ridge 0.9 m over the valley, flat towards the middle, the whole roof falling inward to 3.65 m
    ridge = lambda r: 3.65 + .073 * r; dip = lambda r: .82 * max(0., (r - 2.) / (R - 2.)) ** 1.8; B1 = math.radians(66); th = [B1 * (2 * k / q - 1) for k in range(q + 1)]; S = [(1 + math.sin(t) / math.sin(B1)) / 2 for t in th]; Y = [(math.cos(t) - math.cos(B1)) / (1 - math.cos(B1)) for t in th]; top = lambda r, k: ridge(r) - dip(r) * (1 - Y[k]); rs = [R, 5., 2.] if b.lod else [R, 7.6, 4.6, 2.]
    def ch(r, a0, a1, s): (x, z), (X, Z) = P(r, a0), P(r, a1); return x + (X - x) * s, z + (Z - z) * s
    def up(t): n = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])); n = n / (np.linalg.norm(n) or 1); return tuple(n if n[1] > 0 else -n)
    for i in range(N_):
        a0, a1 = tau * i / N_, tau * (i + 1) / N_; deg = 15 * i
        for r0, r1 in zip(rs, rs[1:]):
            m = q if r0 > 5 else 2
            for k in range(m):
                k0, k1 = k * q // m, (k + 1) * q // m; pt = lambda r, j: (*ch(r, a0, a1, S[j]), top(r, j)); A, B_, D, E = pt(r0, k0), pt(r0, k1), pt(r1, k1), pt(r1, k0); b.quad([(v[0], v[2], v[1]) for v in (A, B_, D, E)], up([(v[0], v[2], v[1]) for v in (A, B_, D)]), 'zbroof')
        x, z = P(2., a0); X, Z = P(2., a1); b.tri([(x, top(2., 0), z), (X, top(2., q), Z), (cx, 3.65, cz)], (0, 1, 0), 'zbroof')
        # the rim: a white band along the arch, the vault running back under it, the wall below. Seen from outside u runs against the angle
        w = b.wall(P(R, a0), P(R, a1)); L = w.L; g = b.wall(P(Rg, a0), P(Rg, a1)); l = g.L; hi = [(S[k] * L, top(R, k)) for k in range(q + 1)]; lo = [(.10 * L + .80 * L * S[k], 3.28 + .84 * Y[k]) for k in range(q + 1)]
        w.poly([(0, 3.20), (lo[0][0], 3.20)] + lo[1:-1] + [(lo[-1][0], 3.20), (L, 3.20)] + hi[::-1], 0, C); arc = [(lo[0][0] / L, 3.20)] + [(u / L, v) for u, v in lo[1:-1]] + [(lo[-1][0] / L, 3.20)]
        for (s0, v0), (s1, v1) in zip(arc, arc[1:]): f, h = w.p(s0 * L, v0), w.p(s1 * L, v1); j, c = g.p(s1 * l, v1), g.p(s0 * l, v0); b.quad([f, h, j, c], w.N((v1 - v0), -(s1 - s0) * L, 0), C, ao=[.95, .95, .6, .6])
        for s0, s1 in ((0, arc[0][0]), (arc[-1][0], 1)): b.quad([w.p(s0 * L, 3.20), w.p(s1 * L, 3.20), g.p(s1 * l, 3.20), g.p(s0 * l, 3.20)], (0, -1, 0), C, ao=.7)
        shape = lambda y: [(0, y), (l, y), (l, 3.03)] + [(s * l, v) for s, v in arc[::-1]] + [(0, 3.03)]; glazed = 90 <= deg < 210; stone = deg < 75 or deg >= 210
        if deg == 75:                                                           # the dark way in beside the end of the glass
            r = b.wall(P(8.1, a0), P(8.1, a1)); r.face(0, r.L, -1., 4.1, 0, 'zbglass', Pat(r.L / 2, 5.1, .03, None, 1., 3.4, .05, 0, 1, 1, **G), 2, 1); [b.quad([(P(8.1, a)[0], -1., P(8.1, a)[1]), (P(Rg, a)[0], -1., P(Rg, a)[1]), (P(Rg, a)[0], 4.1, P(Rg, a)[1]), (P(8.1, a)[0], 4.1, P(8.1, a)[1])], (-e * math.sin(a), 0, e * math.cos(a)), 'zbglass') for a, e in ((a0, 1), (a1, -1))]; b.quad([(P(Rg, a0)[0], 4.05, P(Rg, a0)[1]), (P(Rg, a1)[0], 4.05, P(Rg, a1)[1]), (P(8.1, a1)[0], 4.05, P(8.1, a1)[1]), (P(8.1, a0)[0], 4.05, P(8.1, a0)[1])], (0, -1, 0), 'zbglass')
        elif glazed or deg < 75: g.poly(shape(-1.), 0, 'zbglass', pat=Pat(l / 2, 5.4, 0, None, .0, None, .04, 0, 1, 1, **G), uv0=(0, -1.))
        else: g.poly(shape(-1.), 0, 'zbwall')
        if glazed:
            for y in (.92, 2.92): g.box(0, l, y - .025, y + .025, 0, .05, 'zbbar', bottom=False)
            for u in (.03, l / 2): g.box(u - .022, u + .022, -1., 3.05 if u < 1 else 2.92, 0, .06, 'zbbar', bottom=False, top=0)
            g.box(0, l, -1., .06, 0, .08, 'zbglass', bottom=False)
            if deg == 90: g.box(l - .06, l + .06, -1., 3.1, -.1, .45, 'zbbar', bottom=False, top=0, always=True)
        if deg < 75:                                                            # big flat stones, 2.65 m high, under a dark strip
            Ro = 9.72; r = b.wall(P(Ro, a0), P(Ro, a1)); r.face(0, r.L, -1., 2.65, 0, 'zbjoint' if not b.lod else 'zbrock1'); b.quad([(*[p[0]], 2.65, p[1]) for p in (P(Ro, a0), P(Ro, a1), P(Rg - .1, a1), P(Rg - .1, a0))], (0, 1, 0), 'zbrock2')
            if deg == 60: p, n_ = P(Ro, a1), P(8.1, a1); b.quad([(p[0], -1., p[1]), (n_[0], -1., n_[1]), (n_[0], 2.65, n_[1]), (p[0], 2.65, p[1])], None, 'zbrock2')
    if not b.lod:                                                               # the joints of the stone wall, laid out flat and cut at the corners of the bays
        from scipy.spatial import Voronoi
        rn = np.random.RandomState(7); l = b.wall(P(9.72, 0), P(9.72, tau / N_)).L; W = 5 * l; pts = np.array([((i + .5 * (j % 2) + rn.uniform(-.33, .33)) * .74, (j + .5 + rn.uniform(-.33, .33)) * .52 - .3) for j in range(-1, 7) for i in range(-1, int(W / .74) + 2)]); V = Voronoi(pts); at = len(b.P)
        for k, reg in enumerate(V.point_region):
            ids = V.regions[reg]
            if -1 in ids or not ids: continue
            cell = Polygon(V.vertices[ids]).buffer(-.028, join_style=2)
            for i in range(5):
                c = cell.intersection(shapely.box(i * l, -.6, i * l + l, 2.65))
                if c.is_empty or c.area < .01: continue
                r = b.wall(P(9.75, tau * i / N_), P(9.75, tau * (i + 1) / N_)); r.poly(kit.ccw([(l - (u - i * l), v) for u, v in c.exterior.coords]), 0, 'zbrock%d' % (1 + k * 7 % 3))
        b.free.append((at, len(b.P))); r = b.wall(P(9.75, math.radians(45)), P(9.75, math.radians(60))); r.box(.10, 2.05, 1.52, 2.27, 0, .05, 'zbbar'); [r.text(t, 1.075, v, .15, .05, .06, 'zbcream', 'Times New Roman') for t, v in (('ZIONS', 2.05), ('FIRST NATIONAL', 1.82), ('BANK', 1.59))]
    # ---- the flat drive-through roof to the north-west, on posts
    K = [(-53.5, 331.2), (-47.2, 331.2), (-41.6, 343.3), (-49.4, 343.3)]; b.extrude(K, 3.3, 4.05, 'zbwhite', 'zbroof'); b.top(K, 3.3, 'zbwhite', down=True, ao=.7)
    for x, z in ((-51.9, 334.), (-50.1, 338.8), (-46.5, 334.), (-44.2, 338.8)): b.box(x, -.3, z, .34, 3.6, .34, 'zbwhite')
    # ---- the pole sign at the corner of 700 East, as it stood in 2025: post with a spreading head, screen, blue board
    s = b.radial(-63.8, 367.9, -1, 1, 1); y0 = -.75; u = 1.
    for o, e in ((.16, 1), (-.16, -1)):
        k = s if e > 0 else b.radial(-63.8, 367.9, 1, -1, 1); k.poly([(u - .24, y0), (u + .24, y0), (u + .38, y0 + 4.6), (u + 1.25, y0 + 5.0), (u - 1.25, y0 + 5.0), (u - .38, y0 + 4.6)], .16, 'zbwhite'); ring = [(u + v[0], y0 + v[1]) for v in ((-1.62, 5.05), (-.8, 4.98), (.8, 4.98), (1.62, 5.05), (1.70, 5.62), (1.55, 6.10), (.75, 6.32), (-.75, 6.32), (-1.55, 6.10), (-1.70, 5.62))]; k.poly(ring, .20, 'zbblue'); k.box(u - 1.08, u + 1.08, y0 + 3.45, y0 + 4.55, 0, .24, 'zbled', always=True)
        if e > 0: k.edge(ring, -.20, .20, 'zbblue'); [k.quad([(a, c, -.16), (a, c, .16), (d, f, .16), (d, f, -.16)], k.N(1 if a > u else -1, 0, 0), 'zbwhite') for a, c, d, f in ((u + .24, y0, u + .38, y0 + 4.6), (u - .24, y0, u - .38, y0 + 4.6), (u + .38, y0 + 4.6, u + 1.25, y0 + 5.), (u - .38, y0 + 4.6, u - 1.25, y0 + 5.))]
        k.text('ZIONS', u, y0 + 5.70, .36, .20, .23, 'zbwhite', 'Times New Roman'); k.text('BANK', u, y0 + 5.20, .36, .20, .23, 'zbwhite', 'Times New Roman')

# ---------------------------------------------------------------- KeyBank Tower, 36 South State, the old Beneficial Life Tower
# photos: Commons "Slc key bank tower.jpg" (south and east; CC BY-SA 3.0), "Keybank building.JPG" (west and south; public domain), "Key Bank Tower and Eagle Gate Plaza.jpg" (east and north; CC BY 2.0), "Key Bank Bldg 5286.jpg", "Wrld Trd Ctr & Key Bank Tower 5289 panorama.jpg" (west foot; both CC BY-SA 4.0); driving video MLk2w4l98jU 325-357 (south and east, glass foot)
mat('kbcream', (.52, .495, .44), .8, 'concrete', 3., course=3.67, block=3.2, joint=.02, js=.3, grime=.2); mat('kbpanel', (.028, .027, .030), .4, 'none', 4.); mat('kbstone', (.50, .465, .40), .75, 'concrete', 3., course=.9, block=2.4, joint=.015, js=.35, grime=.2); mat('kbgrey', (.155, .145, .138), .45, 'metal', 2.6, metal=.2, course=30., block=2.7, joint=.015, js=.3, grime=.15); mat('kbglass', (.02, .025, .03), .3, 'none', 9.); mat('kbred', (.42, .012, .018), .5, 'none', 9.); mat('kbtext', (.045, .05, .058), .5, 'none', 9.)
def keybank(b):
    b.small = .5; C, K = 'kbcream', 'kbgrey'; x0, x1, z0, z1 = -1619.1, -1561.4, -475.9, -445.2; B, y0, f, T = 26.7, 28.8, 3.67, 109.; P = rect(x0, z0, x1, z1); n = 20
    W = dict(glass=(.30, .34, .40), mirror=.20, frame=(.02, .019, .02), fw=.05, lit=.4, cool=.6, blinds=.35)
    def key(w, u, v, s):                                                        # the red key: a bow of four rounds with a cross cut out, shaft, two teeth
        r = .27 * s; R = Polygon([(u + .5 * s + .30 * s * math.cos(a) , v + .5 * s + .30 * s * math.sin(a)) for a in np.linspace(0, 6.283, 9)[:-1]])
        for a, c in ((-1, 0), (1, 0), (0, 1), (0, -1)): R = R.union(shapely.Point(u + .5 * s + a * .25 * s, v + .5 * s + c * .25 * s).buffer(r, 4))
        R = R.union(shapely.box(u + .8 * s, v + .36 * s, u + 2.15 * s, v + .64 * s)).union(shapely.box(u + 1.55 * s, v, u + 1.75 * s, v + .5 * s)).union(shapely.box(u + 1.87 * s, v + .02 * s, u + 2.10 * s, v + .5 * s)); k = .06 * s; q = .19 * s; X = shapely.box(u + .5 * s - q, v + .5 * s - k, u + .5 * s + q, v + .5 * s + k).union(shapely.box(u + .5 * s - k, v + .5 * s - q, u + .5 * s + k, v + .5 * s + q)); o = kit.ccw(R.simplify(.03).exterior.coords); w.poly(o, .28, 'kbred', [kit.ccw(X.exterior.coords)]); w.edge(o, 0, .28, 'kbred')
    for w, m, us in ((b.side(x0, z0, x1, z1, 's'), 18, 29.4), (b.side(x0, z0, x1, z1, 'e'), 9, 2.7), (b.side(x0, z0, x1, z1, 'n'), 18, 4.), (b.side(x0, z0, x1, z1, 'w'), 9, 2.7)):
        L = w.L; bay = 3.2; e = (L - m * bay) / 2; low = 12. if w.n[1] < -.5 else B - 1.; w.face(0, L, low, y0, 0, C); w.face(0, L, y0 + n * f, T, 0, C); w.face(0, e, y0, y0 + n * f, 0, C); w.face(L - e, L, y0, y0 + n * f, 0, C)
        w.face(e, L - e, y0, y0 + n * f, 0, C, Pat(bay, f, .375, 2.825, 1.12, 2.95, .16, 0, 2, 1, span=1, spanc=(.028, .027, .030), **W), m, n)
        for k in range(n + 1): w.quad([(e, y0 + k * f + (.35 - 1.07 if k else 0.), .05), (L - e, y0 + k * f + (.35 - 1.07 if k else 0.), .05), (L - e, y0 + k * f + (.35 if k < n else 0.), .05), (e, y0 + k * f + (.35 if k < n else 0.), .05)], w.N(), C)
        if not b.lod: key(w, us, 103.0, 2.9); w.text('KeyBank', us + 6.7 + 8.9, 103.1, 2.95, 0, .3, 'kbtext', 'Arial')
    pit = [(-1600.2, -474.2), (-1582.6, -474.2), (-1582.6, -446.8), (-1600.2, -446.8)]; b.top(P, 107.8, 'roofwhite', [pit]); b.top(pit, 102.3, 'roof'); b.parapet(P, 107.8, T - 107.8, .35, C)
    for w in b.walls(pit): w.quad([(0, 102.3, 0), (0, 107.8, 0), (w.L, 107.8, 0), (w.L, 102.3, 0)], tuple(-v for v in w.N()), C)
    for a, h in (((-1604.2, -463.8, -1594.2, -457.2), 108.8), ((-1594.2, -463.8, -1583.6, -457.4), 109.5), ((-1593.2, -456.2, -1583.8, -450.2), 109.8), ((-1599.8, -474., -1590.6, -468.8), 105.2)): b.extrude(rect(*a), 102.3, h, 'machine', 'machine')
    for x in (-1612.2, -1570.2):
        for z in (-470.2, -451.2): b.box(x, 107.7, z, 2.6, 1.9, 5., 'machine', 'machine')
    if not b.lod: [b.bar((x, 108.9, z), (x, 108.9 + h, z), .05, 'steel') for x, z, h in ((-1598., -445.6, 3.5), (-1592., -445.6, 4.5), (-1584., -445.6, 3.), (-1561.9, -462., 3.), (-1561.9, -455., 2.4))]
    # ---- the glass foot of 2011 round the south side: open hall behind deep piers, two tiers of glass between grey posts, a grey roof edge
    X0, X1, Z0, Z1 = -1624.7, -1557., -466.9, -440.7; G = dict(glass=(.40, .52, .66), mirror=.42, frame=(.06, .06, .065), fw=.04, lit=.6, cool=.5, blinds=0.); H = dict(glass=(.30, .30, .30), mirror=.10, frame=(.05, .045, .04), fw=.06, lit=.9, cool=.15, blinds=0., room=3)
    for d, m in (('s', 12), ('e', 5), ('w', 5)):
        w = b.side(X0, Z0, X1, Z1, d); L = w.L; e = .7; c = (L - 2 * e) / m; w.face(0, L, 9.2, 11.3, .02, K); w.face(0, L, 16.8, 18., .02, K); w.face(0, L, 25., B, 0, K); w.quad([(0, 9.2, 0), (L, 9.2, 0), (L, 9.2, -4.4), (0, 9.2, -4.4)], (0, -1, 0), 'kbpanel', ao=.6)
        for v0, v1, q in ((11.3, 16.8, 3), (18., 25., 3)): w.face(0, L, v0, v1, -.1, 'kbglass', Pat(c / 4, (v1 - v0) / q, .0, None, 0, None, .04, 0, 1, 1, **G), 4 * m + 1, q)
        w.face(0, L, -1.5, 9.2, -4.4, 'kbpanel', Pat(c / 2, 5.35, .1, c / 2 - .1, 0, 5., .1, 0, 1, 2, **H), 2 * m, 2)
        for k in range(m + 1):
            u = e + c * k; w.box(u - .45, u + .45, -1.5, 9.2, -3.2, -.05, K, always=True, bottom=False, top=0); w.box(u - .28, u + .28, 9., 25.8, 0, .30, K, always=True, top=0)
            if not b.lod: w.boss(u, 9.1, .16, .8, .3, .5, 'steel', 6); w.box(u - .5, u + .5, 9., 11.3, 0, .12, K, bottom=False, top=0)
        if not b.lod and d != 'w': [w.box(e + c * k + .6, e + c * (k + 1) - .6, 7.5, 7.62, -.3, 1.7, 'kbglass') for k in range(m)]
    b.moulding(rect(X0, Z0, X1, Z1), 0, [(0, 25.7), (.95, 25.95), (.95, 26.45), (.6, 26.75), (-.4, 26.75)], K); b.lod and [w.box(0, w.L, 25.7, 26.75, 0, .9, K, always=True) for w in (b.side(X0, Z0, X1, Z1, d) for d in 'sew')]
    ring = [(X0, Z0), (X0, Z1), (X1, Z1), (X1, Z0), (x1, Z0), (x1, z1), (x0, z1), (x0, Z0)]; b.top(ring, B, 'roof')
    for d in 'ew': w = b.side(x0, z0, x1, z1, d); (w.face(0, 9., -1.5, B, .02, 'kbstone') if d == 'w' else w.face(w.L - 9., w.L, -1.5, B, .02, 'kbstone'))
    for a, e_ in (((X0, Z0), (x0, Z0)), ((x1, Z0), (X1, Z0))): w = b.wall(a, e_); w.face(0, w.L, -1.5, 25.7, 0, 'kbstone')
    w = b.side(x0, z0, x1, z1, 'n'); w.face(0, w.L, -1.5, 12., 0, 'kbstone')

# photos: Commons "Enos Wall Mansion, front - Salt Lake City, Utah - 27 April 2025.jpg", "Enos Wall Mansion, southeast corner - ...jpg", "Enos Wall Mansion, west wing - ...jpg" (all CC0, Beneathtimp); the north and west sides, the rear and the wall toward the church were never seen and stay plain
mat('ewstucco', (.560, .510, .415), .85, 'plaster', 2.6, grime=.3); mat('ewtrim', (.640, .610, .530), .75, 'plaster', 2.2, grime=.3); mat('ewstone', (.520, .465, .375), .85, 'concrete', 2.2, grime=.45); mat('ewtile', (.420, .120, .060), .75, 'none', 1.6, course=.32, block=.24, joint=.03, js=.7, var=.4, alt=(.34, .10, .055)); mat('ewiron', (.035, .033, .032), .5, 'none', 1.); mat('ewpanel', (.600, .590, .555), .8, 'concrete', 3., course=2.7, block=2.9, joint=.02, js=.4, grime=.3); mat('ewmarble', (.085, .115, .095), .3, 'none', 1.5, grime=.5); mat('ewbrick', (.270, .100, .070), .88, 'brick', 1.7, grime=.4); mat('ewglobe', (.80, .77, .68), .4, 'none', 1.)
def monson(b):
    """The Enos A. Wall mansion, rebuilt by Richard Kletting in 1904, now the Thomas S. Monson Center: cream stucco, two tall storeys behind a giant Ionic portico, an attic storey set back, balustrades on both roofs; and the 1950s wing beside the church."""
    S, T, K, I = 'ewstucco', 'ewtrim', 'ewstone', 'ewiron'; b.m = S; b.small = .5; b.floodf = lambda x, y, z, n: .30 if x > -823 and z > -622 and y < 7 else .10; B0 = -1.6; A = 6.8; H = 8.55
    G = dict(glass=(.40, .44, .45), mirror=.12, frame=(.50, .45, .34), fw=.06, room=1, lit=.35, cool=.1, blinds=.6)
    gw = lambda u, y=.75, w=1.3, h=2.25: Hole(u, y, w, h, 0, .28, Pat(1, 1, px=1, py=2, **G), mat=T, trim=(.17, .05)); fw = lambda u, w=1.25: Hole(u, 4.15, w, 2.2, 2, .28, Pat(1, 1, px=2 if w > 1.2 else 1, py=1, **G), mat=T, trim=(.19, .06), seg=6); aw = lambda u, w=1.15: Hole(u, 9.9, w, 1.75, 0, .25, Pat(1, 1, px=1, py=2, **G), mat=T, trim=(.17, .05))
    def balcony(w, u, hw=.85, d=.42):
        w.box(u - hw, u + hw, 3.95, 4.10, 0, d, T, always=False); [w.prism(u + s * hw * .72, .16, [(0, 3.55), (.12, 3.6), (d * .8, 3.95), (0, 3.95)], T) for s in (-1, 1)]
        if b.lod: return
        for a, c in ((w.p(u - hw + .04, 0, d - .04), w.p(u + hw - .04, 0, d - .04)), (w.p(u - hw + .04, 0, .02), w.p(u - hw + .04, 0, d - .04)), (w.p(u + hw - .04, 0, d - .04), w.p(u + hw - .04, 0, .02))):
            for y in (4.2, 5.0): b.bar((a[0], y, a[2]), (c[0], y, c[2]), .018, I, 3)
            n = max(2, round(math.hypot(a[0] - c[0], a[2] - c[2]) / .19)); [b.bar((a[0] + (c[0] - a[0]) * k / n, 4.1, a[2] + (c[2] - a[2]) * k / n), (a[0] + (c[0] - a[0]) * k / n, 5.0, a[2] + (c[2] - a[2]) * k / n), .011, I, 3) for k in range(n + 1)]
    def key(w, u, y): w.prism(u, .24, [(.04, y - .06), (.12, y - .02), (.22, y + .34), (.04, y + .40)], T)
    def rail(pts, y, h=.95, step=.40, pier=.46, every=3.6, m=K):
        """A balustrade along an open line of points."""
        n0 = len(b.P)
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / every)); dx, dz = (x1 - x0) / L, (z1 - z0) / L; at = lambda t: (x0 + dx * t, z0 + dz * t); an = math.atan2(dz, dx); mx, mz = at(L / 2)
            if b.lod: b.box(mx, y, mz, L, h * .8, .16, m, a=an); continue
            b.box(mx, y, mz, L, .16, .24, m, a=an); b.box(mx, y + h - .17, mz, L, .15, .26, m, a=an, bottom=True)
            for k in range(n + 1): px, pz = at(L * k / n); b.box(px, y, pz, pier, h, pier, m, a=an); b.box(px, y + h, pz, pier + .1, .09, pier + .1, m, a=an)
            for k in range(n):
                g = L / n - pier; q = max(1, round(g / (step if mz > -639 and (mx > -816 or mz > -629) else .8)))
                for i in range(q): px, pz = at(L * k / n + pier / 2 + g * (i + .5) / q); b.bar((px, y + .16, pz), (px, y + h - .17, pz), .072, m)
        if y < 1: b.free.append((n0, len(b.P)))
    def ionic(x, z, y0, y1, r, nx, nz):
        b.lathe(x, z, [(r * 1.32, y0), (r * 1.32, y0 + .12), (r, y0 + .32)], T, 12); b.lathe(x, z, [(r, y0 + .32), (r * .97, y0 + (y1 - y0) * .4), (r * .82, y1 - .42)], T, 14); w = b.radial(x, z, nx, nz, 1.); w.y0 = 0.
        if b.lod: return
        b.lathe(x, z, [(r * .82, y1 - .42), (r * 1.0, y1 - .16)], T, 12); q = r * 1.12
        for v in (w, b.radial(x, z, -nx, -nz, 1.)):
            v.box(1 - r * .95, 1 + r * .95, y1 - .30, y1 - .10, 0, r * 1.02, T); [(v.disc(1 + s * r * 1.02, y1 - .30, .19, r * .6, r * 1.12, T, 10)  ) for s in (-1, 1)]; v.boss(1, y1 - .18, .12, .12, r, r * 1.25, T, 6)
        b.box(x, y1 - .10, z, q * 2.05, .10, q * 2.05, T)
    # ---- the body, from the south wall round by west, north and east
    P = [(-803.9, -620.6), (-817.6, -620.6), (-818.9, -622.0), (-818.7, -625.2), (-817.8, -627.2), (-817.8, -630.8), (-821.3, -630.8), (-821.3, -637.3), (-817.8, -637.3), (-817.8, -647.8), (-803.9, -647.8), (-803.9, -637.5), (-801.9, -637.5), (-801.9, -630.4), (-803.9, -630.4), (-803.9, -627.2), (-802.05, -625.5), (-802.2, -623.0)]
    W = [b.wall(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]; m = 6.65
    us = {0: [m - 4.3, m, m + 4.3], 1: [W[1].L / 2], 10: [2.4, 7.4], 13: [], 14: [W[13].L / 2], 15: [W[14].L / 2 + .1], 17: [W[17].L / 2]}
    us = {0: [m - 4.3, m, m + 4.3], 10: [W[10].L - 2.3], 13: [1.0], 14: [1.6], 15: [W[15].L / 2], 17: [W[17].L / 2 + .1]}
    for i, w in enumerate(W):
        u = us.get(i, []); hs = []
        for k, v in enumerate(u):
            wd = .62 if i == 15 else 1.25
            hs += [fw(v, wd)] + ([Hole(v, .02, 1.95, 3.0, 0, .35, Pat(1, 1, px=2, py=1, glass=(.10, .10, .10), mirror=.08, frame=(.03, .028, .026), fw=.10, room=2, lit=1., cool=.1), mat=T, trim=(.24, .08))] if i == 0 and k == 1 else [gw(v, w=wd)])
        if i == 12: hs = [fw(w.L / 2), Hole(w.L / 2, .02, 1.9, 3.0, 0, .35, Pat(1, 1, px=2, py=1, glass=(.10, .10, .10), mirror=.08, frame=(.03, .028, .026), fw=.10, room=2, lit=1., cool=.1), mat=T, trim=(.24, .08)), gw(1.1, w=.9), gw(w.L - 1.1, w=.9)]; u = [w.L / 2]
        w.holes(0, w.L, B0, A, hs, S)
        for k, v in enumerate(u): balcony(w, v, 1.65 if (i == 0 and k == 1) or i == 12 else .5 if i == 15 else .88); key(w, v, 6.38)
        if i == 16 and not b.lod: v = w.L / 2; w.box(v - .62, v + .62, 1.6, 5.2, 0, .05, T); w.disc(v, 5.45, .62, 0, .07, T, 16); w.disc(v, 5.45, .36, .07, .075, 'dark', 14)
        if i in (0, 12):                                                      # pilasters behind the columns
            for v in ((.55, m - 2.2, m + 2.2, w.L - .55) if i == 0 else (.3, w.L - .3)): w.box(v - .40, v + .40, .0, A - .35, 0, .14, T); w.box(v - .52, v + .52, A - .42, A, 0, .22, T); b.lod or [w.disc(v + s * .42, A - .30, .15, .1, .26, T, 8) for s in (-1, 1)]
        if i not in (0, 12): w.box(0, w.L, B0, .35, 0, .10, T, bottom=False)
    # ---- entablature, cornice and balustrade go round portico and porch as well
    Q = [(-804.9, -615.3), (-817.6, -615.3), *P[1:13], (-796.9, -637.5), (-796.9, -630.4), *P[14:], (-804.9, -620.6)]; Q = [q for k, q in enumerate(Q) if q != Q[k - 1]]
    for w in b.walls(Q): w.face(0, w.L, A, H, 0, S)
    b.moulding(Q, 0, [(0, A), (.05, A), (.05, A + .22), (.09, A + .24), (.09, A + .42), (.15, A + .48), (0, A + .52)], T); b.moulding(Q, 0, [(0, 7.80), (.14, 7.88), (.16, 8.02), (.52, 8.12), (.58, 8.24), (.60, 8.32), (.68, 8.42), (.68, H), (0, H + .02)], T, cover='roofwhite')
    b.lod or [w.dentils(0, w.L, 7.92, 8.11, 0, .46, .56, .45, T) for w in b.walls(Q) if w.L > 1.5 and w.n[1] > -.5]
    for q in (rect(-817.6, -620.6, -804.9, -615.3), rect(-801.9, -637.5, -796.9, -630.4)): b.top(q, A, S, down=True, ao=.6)
    R = grow(Q, .28); rail(R[2 if 0 else 0:] + R[:1], H, .98)
    # ---- the two porches
    for x in (-817.15, -813.5, -809.1, -805.4): ionic(x, -615.85, .05, A, .47, 0, 1)
    for z in (-637.0, -635.6, -632.3, -630.9): ionic(-797.45, z, .05, A, .42, 1, 0)
    F = [(-801.0, -615.35), (-821.4, -615.35), (-821.4, -628.6), (-801.0, -628.6)]; b.extrude(F, B0, .05, T, 'slab'); b.extrude(rect(-803., -638.0, -796.3, -629.9), B0, .05, T, 'slab')
    rail([(-821.2, -627.), (-821.2, -615.55), (-817.9, -615.55)], .05, .9); rail([(-804.6, -615.55), (-801.2, -615.55), (-801.2, -628.4)], .05, .9); rail([(-816.5, -615.55), (-814.15, -615.55)], .05, .9, every=3.); rail([(-808.45, -615.55), (-806.05, -615.55)], .05, .9, every=3.)
    for k in range(8): b.box(-811.3, -2.8, -615.15 + k * .33, 3.8, 2.85 - (k + 1) * .16, .33, 'slab')
    for x in (-813.75, -808.85):
        b.box(x, -2.8, -613.9, 1.05, 2.85, 2.9, T); b.lathe(x, -613.1, [(.24, .05), (.24, .25), (.13, .4), (.10, 1.9), (.16, 2.1), (.13, 2.2)], I, 8); b.lathe(x, -613.1, [(.06, 2.2), (.19, 2.32), (.23, 2.45), (.17, 2.62), (0, 2.70)], 'ewglobe', 10)
    if not b.lod: b.radial(-796.2, -633.95, 1, 0, 4.).text('THOMAS S. MONSON CENTER', 4., 7.36, .24, -.72, -.705, 'dark', 'DejaVu Sans', 'normal')
    # ---- the attic storey
    arc = lambda cx, cz, r, a0, a1, n=5: [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cz + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]; h = math.pi / 2
    U = [*arc(-805.3, -621.3, 1.1, 0, h), *arc(-815.9, -621.3, 1.1, h, 2 * h), (-817., -630.9), *arc(-819.6, -631.7, .8, h, 2 * h), (-820.4, -636.4), (-816., -636.4), (-816., -646.4), (-804.2, -646.4), (-804.2, -637.3), (-802.7, -637.3), *arc(-803.6, -632.1, .9, 0, h), (-805., -631.2), (-805., -626.4), (-804.2, -626.4)]
    n = len(U); E = {5: [1.9, 5.3, 8.7], 11: [], 12: []}; y1 = 12.45
    for i in range(n):
        a, c = U[i], U[(i + 1) % n]
        if math.hypot(a[0] - c[0], a[1] - c[1]) < .02: continue
        w = b.wall(a, c); L = w.L; u = []
        if w.n[1] > .99 and L > 5: u = [L / 2 - 3.4, L / 2, L / 2 + 3.4]
        elif w.n[0] > .99: u = [L / 2] if L < 5.6 else [L / 4, L * 3 / 4] if L < 8 else [L - 1.8, L - 5.]
        elif w.n[0] > .99 or (w.n[0] > .9 and L > 2): u = [L / 2]
        w.holes(0, L, H - .1, y1, [aw(v) for v in u], S); [key(w, v, 11.68) for v in u]
    b.moulding(U, 0, [(0, 11.95), (.05, 11.98), (.05, 12.14), (0, 12.18)], T); b.moulding(U, 0, [(0, 12.35), (.10, 12.42), (.12, 12.62), (.40, 12.76), (.50, 12.94), (.52, 13.12), (0, 13.15)], T, cover='roofwhite')
    if not b.lod: [w.dentils(0, w.L, 12.44, 12.60, 0,   .24, .52, .5, T) for w in b.walls(U) if w.L > 1.4 and w.n[1] > -.5]
    V = grow(U, .12); V = [v for k, v in enumerate(V) if math.hypot(v[0] - V[k - 1][0], v[1] - V[k - 1][1]) > .02]; J = [V[k] for k in (0, 5, 6, 11, 12)] + V[13:]; keep = [J[0]]
    for v in V[1:]: 
        if math.hypot(v[0] - keep[-1][0], v[1] - keep[-1][1]) > .75: keep.append(v)
    rail(keep + keep[:1], 13.13, .98)
    # ---- the red tile roof with its cross wings, the chimneys
    b.frustum(rect(-816.4, -646.0, -805.3, -621.1), 13.55, rect(-811.0, -641.3, -810.7, -625.7), 16.2, 'ewtile', 'ewtile')
    for x0, x1, zc in ((-807., -803.3, -634.3), (-819.8, -815., -633.7)): b.gableroof(min(x0, x1), zc - 2.6, max(x0, x1), zc + 2.6, 13.7, 1.35, 'x', 'ewtile', S, .1)
    for x, z, t in ((-815.2, -625.4, 16.8), (-807.3, -625.4, 16.8), (-817.0, -641.8, 17.1), (-806.9, -641.8, 16.8), (-807.4, -646.6, 16.0), (-818.8, -633.6, 17.0)):
        b.box(x, H if z == -641.8 and x < -816 else 13.2, z, .95, t - .55 - (H if z == -641.8 and x < -816 else 13.2), .95, T); b.box(x, t - .55, z, 1.15, .14, 1.15, T); b.box(x, t - .41, z, .9, .2, .9, T)
        w = b.radial(x, z, 0, 1, 1.); rr = [(1 - .58, t - .21), (1 + .58, t - .21), (1 + .3, t - .02), (1, t + .05), (1 - .3, t - .02)]; b.lod or (w.poly(rr, .58, T), w.edge(rr, -.58, .58, T), b.radial(x, z, 0, -1, 1.).poly(rr, .58, T))
    # ---- the low wing beside the church, the link, the brick house at the back
    X0, X1 = -841.9, -828.4; g0 = -3.6; RB = dict(glass=(.34, .42, .42), mirror=.16, frame=(.36, .37, .36), fw=.045, room=2, lit=.4, cool=.5, blinds=.35)
    for w, d in ((b.side(-839.4, -604.2, X1, -600.6, 's'), 's'), (b.side(-839.4, -604.2, X1, -600.6, 'w'), 'w')):
        if d == 's': w.holes(0, w.L, g0, 3.05, [Hole(5.6, g0 + .02, 1.75, 6.5, 0, .14, Pat(1, 1, px=2, py=4, **RB), mat='machine')], 'ewpanel')
        else: w.face(0, w.L, g0, 3.05, 0, 'ewpanel')
    w = b.side(X0, -647.2, X1, -600.6, 'e'); L = w.L; w.face(0, .45, g0, 3.05, 0, 'ewpanel'); w.face(.45, 3.9, 1.15, 3.05, -.12, S, Pat(1.15, 1.9, .03, 1.12, .03, 1.87, .05, 0, 1, 1, **RB), 3, 1); w.face(.45, 3.9, -1.3, 1.15, -.12, S, Pat(.86, 2.45, .03, .83, .05, 2.36, .05, 0, 1, 1, **{**RB, 'lit': 1.}), 4, 1); w.face(.45, 3.9, g0, -1.3, -.12, 'slab'); w.face(3.9, 6.5, g0, 3.05, .03, 'ewmarble'); w.quad([(3.9, g0, .03), (3.9, 3.05, .03), (3.9, 3.05, -.12), (3.9, g0, -.12)], w.N(-1, 0, 0), 'ewmarble')
    e = L - 16.9; w.face(6.5, e, g0, .95, 0, S); w.box(6.5, e, .83, .97, 0, .10, T); w.face(6.5, e, .97, 3.05, -.05, S, Pat(1.05, 2.08, .02, 1.03, .03, 2.05, .06, 0, 1, 2, **RB), 22, 1); w.face(e, L, g0, 3.05, 0, S); b.lod or [w.face(a, a + 1.5, -1.05, -.45, .02, 'dark') for a in (9.5, 14.5, 19.5)]
    for d in 'nw': w = b.side(X0, -647.2, X1, -604.2, d); w.face(0, w.L, g0, 4.75, 0, S)
    w = b.side(X0, -647.2, -839.4, -604.2, 's'); w.face(0, w.L, g0, 4.75, 0, S)
    b.extrude(rect(-839.9, -647.0, -827.35, -600.1), 3.05, 3.42, T, 'roofwhite'); b.top(rect(-839.9, -604.2, -827.35, -600.1), 3.05, T, down=True, ao=.7); b.top(rect(-828.4, -647., -827.35, -600.1), 3.05, T, down=True, ao=.7); b.extrude(rect(X0, -647.2, -828.75, -604.3), 3.4, 4.78, S, 'roofwhite'); b.box(-834., 4.7, -636.5, 5., 1.3, 15., 'machine', 'machine')
    w = b.wall((-821.3, -630.6), (X1, -630.6)); w.holes(0, w.L, B0 - .5, 4.0, [Hole(1.6, .35, 1.35, 2.35, 0, .2, Pat(1, 1, px=1, py=2, **RB), mat=T, trim=(.16, .05)), Hole(5.0, 1.35, 1.35, 1.3, 0, .2, Pat(1, 1, px=1, py=1, **RB), mat=T, trim=(.16, .05))], S); w.box(0, w.L, 3.62, 4.0, 0, .12, T, always=True); w = b.wall((X1, -637.), (-821.3, -637.)); w.face(0, w.L, B0, 4.0, 0, S); b.top(rect(X1, -637., -821.3, -630.6), 4.0, 'roofwhite')
    b.extrude([(-830.3, -650.3), (-830.3, -666.6), (-814.2, -666.6), (-814.2, -661.2), (-819.5, -660.8), (-823., -659.), (-825.2, -655.6), (-825.4, -650.3)], -.6, 8.4, 'ewbrick', 'roofwhite'); b.box(-830.8, -.6, -657.2, 1.6, 17.6, 1.6, 'ewbrick')

LANDMARKS = [
    dict(id='south_main_143', name='143 South Main (Tribune Building)', at=(-1751., -209.), ground=1312.0, fn=tribune, flood=(1., .66, .36), refs=[(-1763., -218., 1312.2), (-1763., -200., 1311.74), (-1735., -196., 1311.6), (-1709., -210., 1312.08)], skip=[224554407], outline=rect(-1758., -219.7, -1712.6, -198.2)),
    dict(id='us_bank_170', name='170 South Main (U.S. Bank Building)', at=(-1821., -132.), ground=1309.7, fn=usbank, flood=(0, 0, 0), refs=[(-1795., -150., 1309.88), (-1795., -120., 1309.33), (-1812., -108., 1309.23), (-1826., -104., 1308.98), (-1846., -112., 1308.93), (-1820., -157., 1310.52)], skip=[33193213], outline=[(-1843., -110.), (-1822., -110.), (-1812., -113.), (-1802., -123.), (-1800., -128.), (-1799.2, -153.6), (-1843., -153.6)]),
    dict(id='beneficial_tower', name='Beneficial Tower (15 West South Temple)', at=(-1826., -536.), ground=1318.6, fn=gateway, flood=(0, 0, 0), refs=[(-1797., -550., 1319.59), (-1797., -522., 1318.9), (-1830., -518., 1318.51), (-1857., -535., 1317.92), (-1830., -556., 1318.68)], skip=[33192009], outline=rect(-1852., -550., -1801., -522.5)),
    dict(id='south_state_215', name='215 South State', at=(-1502., -26.), ground=1307.7, fn=state215, flood=(0, 0, 0), refs=[(-1522., -60., 1308.21), (-1522., -20., 1307.19), (-1522., 14., 1306.43), (-1500., 19., 1305.54), (-1483., -20., 1307.53), (-1500., -72., 1308.12)], skip=[595952093], clear=[rect(-1518.6, -69.6, -1487.5, 14.)], outline=rect(-1516., -67., -1487., 15.)),
    dict(id='zions_bank_700e', name='Zions Bank, 700 East', at=(-46., 354.), ground=1321.1, fn=zions, flood=(0, 0, 0), refs=[(-58., 354., 1321.07), (-46., 366., 1320.87), (-34., 354., 1321.06), (-36., 344., 1321.22), (-54., 330., 1321.24)], skip=[292146728, 347014370], outline=circle(-46.2, 353.8, 9.2, 16)),
    dict(id='keybank_tower', name='KeyBank Tower (36 South State)', at=(-1590., -460.), ground=1317.5, fn=keybank, flood=(0, 0, 0), refs=[(-1590., -436., 1317.49), (-1552., -455., 1319.51), (-1632., -450., 1317.23), (-1625., -436., 1317.44)], skip=[1281061869, 1434288211, 1434288212], outline=rect(-1623., -474., -1559., -442.5)),
    dict(id='monson_center', name='Thomas S. Monson Center (Enos Wall Mansion)', at=(-815., -630.), ground=1338.6, fn=monson, flood=(1., .80, .55), refs=[(-810., -610., 1337.29), (-800., -620., 1337.58), (-822., -615., 1337.43), (-845., -610., 1335.85), (-810., -652., 1338.87), (-835., -597., 1336.3)], skip=[566876564], clear=[rect(-843., -668., -795.5, -599.)], outline=[rect(-842., -647.3, -827.5, -600.2), rect(-821.5, -648., -796.8, -615.3), rect(-830.4, -666.7, -814.1, -650.2)]),
]
