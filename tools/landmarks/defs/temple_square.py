# Temple Square: Temple, Tabernacle, Assembly Hall
from kit import *
import evidence as E
from kit import flatholes as kitflat, coarse
mat('granite', (.44, .438, .425), .82, 'plaster', 2.4, course=.62, block=1.35, joint=.03, js=.55, grime=.35, alt=(.39, .385, .37), var=.18)
mat('trim', (.50, .495, .48), .8, 'plaster', 2.4, grime=.25)
TW = Pat(1, 1, fw=.30, frame=(.50, .49, .47), px=1, py=1, room=2, glass=(.6, .66, .7), mirror=.10, lit=.75, cool=.1, blinds=0)
TB = Pat(1, 1, fw=.62, frame=(.50, .49, .47), px=1, py=1, room=2, glass=(.6, .66, .7), mirror=.10, lit=.75, cool=.1, blinds=0)
TL = Pat(1, 1, fw=.2, frame=(.50, .49, .47), px=1, py=2, room=2, glass=(.6, .66, .7), mirror=.12, lit=.7, cool=.1, blinds=0)
TS = Pat(1, 1, fw=.10, frame=(.50, .49, .46), px=1, py=2, room=2, glass=(.55, .6, .65), mirror=.12, lit=.7, cool=.1, blinds=0)
DOOR = Pat(1, 1, fw=.16, frame=(.20, .085, .035), px=2, py=3, room=2, lit=0., glass=(1.6, .6, .22), mirror=.04, depth=0)

def flood(y0=0.):
    """Floodlights round the foot and on the masts: strong low down, still there at the top."""
    def f(x, y, z, n): return (.30 + .55 * math.exp(-max(y, 0) / 26.)) * (1. if n[1] < .4 else .35) * (1. if n[1] > -.5 else 1.2)
    return f

def oct_turret(b, x, z, r, y0, y1, y2, m='granite'):
    """The eight-sided shaft on a tower's corner with collar and pinnacle."""
    a = math.pi / 8; b.lathe(x, z, [(r, y0), (r, y1)], m, 8, a0=a, a1=a + 2 * math.pi, flat=True)
    if b.lod: b.lathe(x, z, [(r, y1), (0, y2)], m, 4); return
    h = y2 - y1; b.lathe(x, z, [(r, y1), (r * 1.28, y1 + h * .06), (r * 1.28, y1 + h * .24), (r * 1.05, y1 + h * .25), (r * .95, y1 + h * .27), (r * .12, y1 + h * .90)], m, 8, a0=a, a1=a + 2 * math.pi, flat=True)
    b.lathe(x, z, [(0, y1 + h * .87), (r * .26, y1 + h * .92), (r * .2, y1 + h * .97), (0, y2)], m, 6)
    for k in range(8): t = a + math.pi / 8 + k * math.pi / 4; b.box(x + math.cos(t) * r * 1.12, y1 + h * .24, z + math.sin(t) * r * 1.12, r * .4, h * .07, r * .4, m, a=t)

def spire(b, x, z, w, y0, y1, ball, m='granite'):
    b.frustum(chamfer(x - w / 2, z - w / 2, x + w / 2, z + w / 2, w * .29), y0, chamfer(x - w * .1, z - w * .1, x + w * .1, z + w * .1, w * .058), y1, m, m)
    if not b.lod:
        for k in range(8):                                                   # raised ribs on the arrises
            t = math.pi / 8 + k * math.pi / 4; R0, R1 = w * .541, w * .108; b.bar((x + math.cos(t) * R0, y0, z + math.sin(t) * R0), (x + math.cos(t) * R1, y1, z + math.sin(t) * R1), .07, m)
        b.lathe(x, z, [(w * .11, y1 - .15), (w * .15, y1), (w * .15, y1 + .12), (w * .08, y1 + .2)], m, 8)
    b.lathe(x, z, [(0, y1 + .12), (ball * .72, y1 + .12 + ball * .3), (ball, y1 + .12 + ball), (ball * .72, y1 + .12 + ball * 1.7), (0, y1 + .12 + ball * 2)], m, 10)

def fartower(b, x0, z0, x1, z1, sides, T):
    """The same tower from afar: flat walls with their windows, square corner turrets, the stages, the pinnacles and the spire."""
    m = 'granite'; tr = T['tr']; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; S3 = T['strings'][3]; e = .45; top = T['top']; ye = S3 + (top - S3) * .6
    for d in 'nesw':
        w = b.side(x0 + e, z0 + e, x1 - e, z1 - e, d); L = w.L; c = L / 2; full = sides[d] != 'in'; pw = T['pw']; cw2 = c - (tr * 2 - e) - pw + .05
        kitflat(w, 0, L, T['holes'](sides[d], c), 0 if full or x1 - x0 < 10 else 24., ye, m)
        if full:
            for sg in (-1, 1): a = c + sg * (cw2 + pw / 2); w.face(a - pw / 2, a + pw / 2, 0, top, .42, m); q = a - sg * pw / 2; w.quad([(q, 0, 0), (q, 0, .42), (q, top, .42), (q, top, 0)], w.N(-sg, 0, 0), m)
    b.top(rect(x0 + e, z0 + e, x1 - e, z1 - e), ye, 'roofdark')
    def pin(x, z, r, y0, y1, y2, sx, sz):
        q = r * .9; b.lathe(x, z, [(r * 1.2, y1), (0, y2)], m, 4, a0=math.pi / 4, a1=math.pi * 2.25, flat=True)
        for d in (('e' if sx > 0 else 'w'), ('s' if sz > 0 else 'n')) if y0 is not None else (): w = b.side(x - q, z - q, x + q, z + q, d); w.face(0, w.L, y0, y1, 0, m)
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): pin(cx + sx * ((x1 - x0) / 2 - tr), cz + sz * ((z1 - z0) / 2 - tr), tr, 0, top - .2, T['pin'], sx, sz)
    y = ye
    for wd, yt, yp, tt in T['stages']:
        b.extrude(rect(cx - wd / 2, cz - wd / 2, cx + wd / 2, cz + wd / 2), y, yt - .4, m, m); q = wd / 2 - tt * .55; y = yt - .4
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): pin(cx + sx * q, cz + sz * q, tt * 1.25, None, yt - .4, yp, sx, sz)
    w, y1, ball = T['spire']; b.frustum(chamfer(cx - w / 2, cz - w / 2, cx + w / 2, cz + w / 2, w * .29), y, [(cx, cz)], y1 + w * .3, m); b.lathe(cx, cz, [(0, y1 + .1), (ball, y1 + .12 + ball), (0, y1 + .12 + ball * 2)], m, 4)
    return cx, cz, y1 + .12 + ball * 2

def tower(b, x0, z0, x1, z1, sides, T):
    """One of the six towers. sides: how every face is dressed; T: its measures."""
    if b.lod: return fartower(b, x0, z0, x1, z1, sides, T)
    m = 'granite'; tr, pw, dy = T['tr'], T['pw'], T['dy']; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; S0, S1, S2, S3 = T['strings']; e = .45     # e: the core lies behind the pilasters
    core = rect(x0 + e, z0 + e, x1 - e, z1 - e); top = T['top']
    b.top(core, S3 + .6, 'roofdark')
    for d in 'nesw':
        w = b.side(x0 + e, z0 + e, x1 - e, z1 - e, d); L = w.L; c = L / 2; kind = sides[d]; cw2 = L / 2 - (tr * 2 - e) - pw + .05
        hs = T['holes'](kind, c)
        for h in hs:
            h.mat = 'trim'
            if not b.lod and kind != 'in' and h.arch == 1: w.box(c - .22, c + .22, h.y + h.h - .05, h.y + h.h + .85, 0, .42, 'trim'); w.box(c - .5, c + .5, h.y + h.h + .72, h.y + h.h + .92, 0, .5, 'trim')
        cuts = [0.] + [y for y in (S0, S1, S2) if not any(h.y < y < h.y + h.h for h in hs)] + [S3 + (top - S3) * .45]
        for lo, hi in zip(cuts[:-1], cuts[1:]): w.holes(0, L, lo, hi, [h for h in hs if lo - .01 <= h.y < hi], m)
        if kind == 'in': continue
        for sg in (-1, 1):                                                   # flat buttresses between corner turret and window bay
            a = c + sg * (cw2 + pw / 2); u0, u1 = a - pw / 2, a + pw / 2; w.box(u0, u1, 0, S1, 0, .42, m, shade=True); w.slope(u0, u1, S1, S1 + .35, 0, .42, m) if False else None; w.box(u0, u1, S1, S3, 0, .30, m, shade=True); w.box(u0, u1, S3, top + .75 * T['cr'], 0, .34, m)
            if not b.lod:
                for y in (S1 - 1.05, S2 - 1.0): w.disc(a, y, .48, .3, .52, m, 12)                          # moonstones and sunstones
                w.disc(a, 1.6, .62, .42, .58, m, 14)                                                        # earthstone
                w.box(u0 - .06, u1 + .06, top + .75 * T['cr'], top + .75 * T['cr'] + .18, 0, .42, m)
        w.box(c - cw2, c + cw2, S3 + (top - S3) * .10, S3 + (top - S3) * .45, 0, .14, m)
        for y, h, o in ((S0, .28, .16), (S1, .38, .22), (S2, .30, .18), (S3, .42, .30)): w.box(0, L, y - h, y, 0, .42 + o, m, shade=True); w.slope(0, L, y, y + .22, .2, .42 + o, m, False)
        if not b.lod:
            n = max(4, round(cw2 * 2 / .55))
            for k in range(n): w.disc(c - cw2 + cw2 * 2 * (k + .5) / n, S3 - .85, .19, 0, .09, m, 8)                  # ring frieze
            for k in range(4): star(w, c - cw2 + cw2 * 2 * (k + .5) / 4, S3 + (top - S3) * .27, .36, .14, .26, m)
        w.merlons(c - cw2, c + cw2, S3 + (top - S3) * .45, S3 + (top - S3) * .72, -.35, .22, cw2 * 2 / 5.6, .56, m)
    for sx, sz in ((x0 + tr, z0 + tr), (x1 - tr, z0 + tr), (x1 - tr, z1 - tr), (x0 + tr, z1 - tr)):
        oct_turret(b, sx, sz, tr, 0, top - .2, T['pin'])
        for y, o in ((S0, .1), (S1, .17), (S2, .1), (S3, .2)):
            if not b.lod: b.lathe(sx, sz, [(tr, y - .4), (tr + o, y - .3), (tr + o, y), (tr, y + .25)], m, 8, a0=math.pi / 8, a1=math.pi / 8 + 2 * math.pi, flat=True)
        if not b.lod: b.lathe(sx, sz, [(tr + .16, 0), (tr + .16, S1 - 6.9), (tr, S1 - 6.4)], m, 8, a0=math.pi / 8, a1=math.pi / 8 + 2 * math.pi, flat=True)
    y = S3 + .5
    for wd, yt, yp, tt in T['stages']:                                       # the setbacks above, each with battlement and pinnacles
        r = rect(cx - wd / 2, cz - wd / 2, cx + wd / 2, cz + wd / 2); b.extrude(r, y, yt - .6, m, m); b.moulding(r, yt - 1.25, [(0, 0), (.16, .12), (.16, .3), (0, .4)], m)
        for w in b.walls(r, 0): w.dentils(tt * 2, w.L - tt * 2, yt - 1.55, yt - 1.27, 0, .12, .42, .5, m); w.merlons(tt * 1.6, w.L - tt * 1.6, yt - .85, yt, -.3, .12, (w.L - tt * 3.2) / 5.6, .56, m)
        q = wd / 2 - tt * .55
        for a, c in ((-q, -q), (q, -q), (q, q), (-q, q)): oct_turret(b, cx + a, cz + c, tt, y, yt - .5, yp)
        y = yt - .7
    w, y1, ball = T['spire']; spire(b, cx, cz, w, y, y1, ball); return cx, cz, y1 + .12 + ball * 2

def star(w, u, v, r, o0, o1, m):
    ring = [(u + (r if k % 2 == 0 else r * .42) * math.sin(math.pi * k / 5), v + (r if k % 2 == 0 else r * .42) * math.cos(math.pi * k / 5)) for k in range(10)][::-1]
    w.poly(ring, o1, m); w.edge(ring, o0, o1, m)

def temple(b):
    m = b.m = 'granite'; b.small = .8; b.floodf = flood(); far = b.lod; coarse(b, .1, 6, .06); X0, X1, Z0, Z1 = -1875.6, -1819.0, -710.4, -674.2; zc = (Z0 + Z1) / 2; body = 15.1
    AR = lambda x, y, w, h, t=.6, seg=8, p=TW: Hole(x, y, w, h, 1, .55, p, trim=(t, .22), sill=(.62, .3, .3), seg=seg)
    def corner(kind, c): return [] if kind == 'in' else [AR(c, y, 1.45, h, .5) for y, h in ((1.1, 4.8), (7.8, 4.2), (14.7, 4.0), (21., 4.1), (27.6, 4.2))]
    def centre(kind, c):
        if kind == 'in': return []
        if kind == 'side': return [Hole(c, 30.4, 1.5, 2.6, 4, .5, TS, trim=(.35, .14))]
        return [AR(c, 1.7, 2.3, 9.8, .8, 12, TB), AR(c, 14.7, 2.3, 10.2, .8, 12, TB), Hole(c, 27.8, 2.1, 7.4, 1, .18, None, back='tablet', trim=(.35, .12), seg=12)]
    mat('tablet', (.42, .37, .26), .6, 'plaster', 3.2, course=.58, block=.7, joint=.2, js=.22, grime=.2)
    ends = {}
    for east in (True, False):
        k = 0 if east else -1.; kc = 0 if east else -2.6
        CO = dict(tr=.66, pw=1.75, dy=k, strings=(7.1, 14.2, 27.1 + k, 35.3 + k), top=39.6 + k, cr=.8, pin=42.9 + k, holes=corner, stages=[(6.1, 42.7 + k, 46.1 + k, .42), (4.1, 46.2 + k, 49.2 + k, .34)], spire=(2.55, 53.3 + k, .42))
        CE = dict(tr=.74, pw=1.7, dy=kc, strings=(12.6, 14.2, 27.3, 38.3 + kc), top=42.4 + kc, cr=1., pin=46.2 + kc, holes=centre, stages=[(7.7, 46.2 + kc, 49.7 + kc, .5), (5.6, 50.3 + kc, 53.2 + kc, .4)], spire=(3.6, 61.1 + kc, .52))
        if not east: CE['strings'] = (12.6, 14.2, 27.0, 36.0)
        d = 'e' if east else 'w'; o = 'w' if east else 'e'; a0, a1 = (X1 - 9.06 - .45, X1 - .45) if east else (X0 + .45, X0 + 9.06 + .45); c0, c1 = (X1 - 10.4, X1) if east else (X0, X0 + 10.4)
        full = {d: 'full', o: 'in', 'n': 'full', 's': 'full'}
        tower(b, a0, Z0, a1, Z0 + 9.06, {**full, 's': 'in', o: 'in'}, CO); tower(b, a0, Z1 - 9.06, a1, Z1, {**full, 'n': 'in', o: 'in'}, CO)
        cx, cz, yt = tower(b, c0, zc - 5.4, c1, zc + 5.4, {d: 'full', o: 'in', 'n': 'in', 's': 'in'}, CE)
        for x, z in ((( a0 + a1) / 2, Z0 + 4.53), ((a0 + a1) / 2, Z1 - 4.53)): far or b.lathe(x, z, [(.1, 54. + k), (.05, 55.2 + k), (.32, 55.4 + k), (.05, 55.7 + k), (.03, 57.3 + k)], 'dark', 6)
        if east: b.statue(cx, yt - .05, cz, 4.0, 'gold', True, (1, 0)); 
        else: far or b.lathe(cx, cz, [(.1, yt), (.05, yt + 1.4), (.35, yt + 1.6), (.05, yt + 1.9), (.03, yt + 3.4)], 'dark', 6)
        # the walls between the towers, set back: door, oval, arch, oval
        for z0, z1 in ((Z0 + 9.0, zc - 5.35), (zc + 5.35, Z1 - 9.0)):
            if far: z0, z1 = z0 - .5, z1 + .5
            xf = X1 - 3.4 if east else X0 + 3.4; w = b.wall((xf, z0), (xf, z1)) if east else b.wall((xf, z1), (xf, z0)); c = w.L / 2
            (w.holes if not far else lambda u0, u1, v0, v1, hs, m: kitflat(w, u0, u1, hs, v0, 28.7, m))(0, w.L, 0, 27.6, [Hole(c, 1.5, 2.3, 4.9, 1, .5, DOOR, back='wood', trim=(.4, .15)), Hole(c, 9.4, 1.9, 2.9, 4, .45, TS, trim=(.32, .14)), Hole(c, 14.4, 1.65, 3.9, 1, .5, TW, trim=(.45, .15), sill=(.3, .25, .18)), Hole(c, 21.6, 1.9, 2.9, 4, .45, TS, trim=(.32, .14))], m)
            for y in (7.1, 14.2, 20.2, 27.): w.box(0, w.L, y - .3, y, 0, .3, m, shade=True)
            if far: w.box(c - 1.8, c + 1.8, 0, 1., 0, 1.6, m, always=True); continue
            w.merlons(0, w.L, 27.6, 29.5, -.5, .15, 1.45, .56, m)
            for k2 in range(5): w.box(c - 1.5 - k2 * .06, c + 1.5 + k2 * .06, 0, 1.5 - k2 * .3, 0, .6 + k2 * .35, m)
            if not b.lod: w.box(c - .06, c + .06, 1.5, 6.0, -.5, -.42, 'dark')
    # the long walls: nine buttresses, eight bays; basement light, tall arch, oval, tall arch, oval, battlement
    xa, xb = X0 + 9.0, X1 - 9.0; b.top(rect(xa, zc - body, xb, zc + body), 28.6 if far else 27.7, 'roof')
    b.gableroof(xa, zc - body + 1.2, xb, zc + body - 1.2, 27.8, 2.2, 'x', 'machine', None, 0, False)
    for d in 'ns':
        w = b.side(xa, zc - body, xb, zc + body, d); n = 8; p = w.L / n; hs = []
        for k in range(n):
            c = (k + .5) * p; t = lambda y, h, wd=1.85: Hole(c, y, wd, h, 1, .75, TL, trim=(.42, .16), sill=(.3, .28, .2), seg=8)
            hs += [Hole(c, .35, 1.6, 1.35, 1, .5, TS, seg=6), t(3.0, 7.0), Hole(c, 11.1, 1.5, 2.2, 4, .5, TS, trim=(.3, .14), seg=7), t(14.6, 6.0), Hole(c, 21.7, 1.5, 2.2, 4, .5, TS, trim=(.3, .14), seg=7)]
        if far:
            kitflat(w, 0, w.L, hs[:5], 0, 28.7, m, n)
            for k in range(n + 1): u0, u1 = max(0, k * p - .72), min(w.L, k * p + .72); w.box(u0, u1, 0, 29.9, 0, .75, m, always=True)
            continue
        for k in range(n):
            for lo, hi in ((0, 2.4), (2.4, 10.6), (10.6, 14.2), (14.2, 21.1), (21.1, 27.6)): w.holes(k * p, (k + 1) * p, lo, hi, [h for h in hs[k * 5:k * 5 + 5] if lo <= h.y < hi], m)
        for k in range(n + 1):
            c = k * p; u0, u1 = max(0, c - .72), min(w.L, c + .72); w.box(u0 - (.12 if k else 0), u1 + (.12 if k < n else 0), 0, 2.4, 0, 1.05, m, shade=True); w.box(u0, u1, 2.4, 13.8, 0, .85, m, shade=True); w.slope(u0, u1, 13.8, 14.2, .6, .85, m); w.box(u0, u1, 13.8, 26.4, 0, .6, m, shade=True); w.box(u0, u1, 26.4, 29.9, 0, .45, m)
            if not b.lod: [w.disc(c, y, .5, o, o + .16, m, 12) for y, o in ((1.3, 1.05), (12.9, .85), (25.4, .6)) if .5 < c < w.L - .5]
        for y, o in ((2.4, 1.15), (14.2, .3), (26.4, .75)): w.box(0, w.L, y - .3, y, 0, o * .35 if o > 1 else .22, m)
        for k in range(n): w.merlons(k * p + .75, (k + 1) * p - .75, 27.6, 29.5, -.5, .15, .95, .56, m)
        if not b.lod: w.dentils(0, w.L, 26.9, 27.3, 0, .2, .55, .5, m)

# ---------------------------------------------------------------- Tabernacle: 44 sandstone piers under one aluminium shell
mat('shell', (.50, .51, .52), .62, 'metal', 3., course=1.1, block=2.6, joint=.035, js=.22, metal=.12, grime=.35, alt=(.46, .47, .48), var=.3); mat('pier', (.32, .245, .195), .9, 'plaster', 2.4, course=.42, block=.8, joint=.03, js=.4, grime=.5, alt=(.38, .31, .255), var=.35); mat('fascia', (.56, .55, .515), .6, 'plaster', 2.5, course=.5, block=60., joint=.02, js=.25, grime=.3)
TBW = Pat(1, 1, fw=.09, frame=(.52, .51, .47), px=4, py=4, room=2, glass=(.6, .66, .66), mirror=.1, lit=.8, cool=.05, blinds=0)
def tabernacle(b):
    xa, xb, z = -1965., -1932.6, -692.2; b.small = .5; b.floodf = lambda x, y, zz, n: .5 * math.exp(-y / 9.) + .05
    prof = [(23.7, 6.0), (23.7, 7.1), (23.2, 7.3), (23.2, 7.95), (22.6, 8.2), (22.35, 9.2), (21.6, 11.0), (20.4, 13.2), (18.7, 15.0), (16.9, 16.7), (15.1, 18.0), (11.5, 20.0), (7.7, 21.35), (4., 22.2), (0., 22.6)]
    def shell(prof, m, seg):
        """The profile carried round a stadium outline."""
        ring = [(xa, a) for a in np.linspace(math.pi / 2, math.pi * 1.5, seg + 1)] + [(xb, a) for a in np.linspace(-math.pi / 2, math.pi / 2, seg + 1)]; ring.append(ring[0]); run = [0]
        for i in range(1, len(prof)): run.append(run[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        s = 0.
        for (c0, a0), (c1, a1) in zip(ring[:-1], ring[1:]):
            L = 22 * abs(a1 - a0) if c0 == c1 else abs(c1 - c0)
            for i in range(len(prof) - 1):
                (r0, y0), (r1, y1) = prof[i], prof[i + 1]; l = math.hypot(r1 - r0, y1 - y0); nr, ny = (y1 - y0) / l, (r0 - r1) / l
                if b.lod and i % 2 == 1 and i > 4: pass
                P = lambda c, a, r, y: (c + math.cos(a) * r, y, z + math.sin(a) * r); N = lambda a: (math.cos(a) * nr, ny, math.sin(a) * nr); q = [P(c1, a1, r0, y0), P(c0, a0, r0, y0), P(c0, a0, r1, y1), P(c1, a1, r1, y1)]
                b.fan(q, [(0, 1, 2), (0, 2, 3)], N((a0 + a1) / 2 if c0 == c1 else a0), m, None, [(s + L, run[i]), (s, run[i]), (s, run[i + 1]), (s + L, run[i + 1])], normals=[N(a1), N(a0), N(a0), N(a1)] if l < 9 else None)
            s += L
    if b.lod: prof = prof[:1] + prof[3:6] + prof[7::2] + [prof[-1]]
    shell(prof[:5] if not b.lod else prof[:2], 'fascia', 14 if not b.lod else 6); shell(prof[4:] if not b.lod else prof[1:], 'shell', 14 if not b.lod else 6)
    inner = [(xa + 20.4 * math.cos(a), z + 20.4 * math.sin(a)) for a in np.linspace(math.pi / 2, math.pi * 1.5, 11)] + [(xb + 20.4 * math.cos(a), z + 20.4 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)]
    for w in b.walls(inner): w.face(0, w.L, 0, 6.2, 0, 'white', Pat(4.7, 6.2, .7, 4., .15 if w.L > 20 else 1.2, 5.2, .15, 0, 4, 4, .08, (.5, .49, .45), 2, (.6, .66, .66), .1, lit=.8, cool=.05), ao=.6)
    b.top([(p[0], p[1]) for p in grow(inner, 3.2)], 6.0, 'fascia', down=True, ao=.6)
    P = 2 * (xb - xa) + 2 * math.pi * 22.1; n = 44
    for k in range(n):                                                       # piers 2.7 m deep, 0.95 m wide, their long sides pointing at the middle
        s = (k + .5) * P / n; L1 = xb - xa; arc = math.pi * 22.1
        if s < L1: x, a = xa + s, -math.pi / 2
        elif s < L1 + arc: a = -math.pi / 2 + (s - L1) / 22.1; x = xb
        elif s < 2 * L1 + arc: a = math.pi / 2; x = xb - (s - L1 - arc)
        else: a = math.pi / 2 + (s - 2 * L1 - arc) / 22.1; x = xa
        cx, cz = x + math.cos(a) * 21.65, z + math.sin(a) * 21.65; b.box(cx, 0, cz, 2.6, 5.2, .95, 'pier', a=a)
        if not b.lod: b.box(cx, 5.2, cz, 2.85, .3, 1.25, 'fascia', a=a, bottom=True); b.box(cx, 5.5, cz, 3.0, .55, 1.45, 'fascia', a=a, bottom=True); b.box(cx, 0, cz, 2.75, .5, 1.1, 'pier', a=a)
    for x, h in ((-1962.6, 24.6), (-1937., 24.8)): b.box(x, 22., -692.2, 3.2, h - 22.4, 5.2, 'white', 'shell'); b.box(x, h - .5, -692.2, 3.7, .35, 5.8, 'white', 'shell', bottom=True)
    b.box(-1949.8, 22.3, -691.5, 21., .9, 1.0, 'white')

# ---------------------------------------------------------------- Assembly Hall: dark rubble granite, white wooden spires
mat('rubble', (.205, .198, .186), .9, 'concrete', 2.4, course=.40, block=.8, joint=.045, js=.45, grime=.4, alt=(.265, .255, .235), var=.35); mat('shingle', (.145, .115, .09), .92, 'slate', 2.6); mat('painted', (.62, .615, .59), .55, 'plaster', 2.5, grime=.15); mat('siding', (.62, .615, .59), .55, 'plaster', 2.5, course=.24, block=80., joint=.02, js=.3, grime=.15)
AW = Pat(1, 1, fw=.13, frame=(.6, .59, .56), px=2, py=2, room=2, glass=(.6, .64, .64), mirror=.1, lit=.8, cool=.05, blinds=0)
def assembly(b):
    b.small = .45; b.floodf = lambda x, y, z, n: .45 * math.exp(-y / 14.) + .12
    X0, X1, Z0, Z1 = -1985.2, -1948.0, -626.9, -605.8; gx0, gx1 = -1968.4, -1959.2; gz0, gz1 = -621.1, -611.5; zc, xc = -616.4, -1964.; R = 'rubble'; W = 'painted'; EV = 10.6
    def pinn(x, z, y, top, r=.5, m2=R):
        """A stone pier's white spirelet: eight-sided lantern, ring of small gables, needle."""
        t = math.pi / 8; h = top - y; b.lathe(x, z, [(r * 1.25, y), (r * 1.25, y + .15), (r, y + h * .06), (r * .92, y + h * .33), (r * 1.25, y + h * .36), (r * .98, y + h * .46), (r * .1, y + h * .93)], W, 8, t, t + 2 * math.pi, True)
        if b.lod: return
        for k in range(8): a = k * math.pi / 4 + math.pi / 4 * 0; c = math.cos(a), math.sin(a); d = (-c[1], c[0]); P = lambda s, yy, o: (x + c[0] * r * o + d[0] * s * r * .52, yy, z + c[1] * r * o + d[1] * s * r * .52); b.tri([P(-1, y + h * .34, 1.22), P(1, y + h * .34, 1.22), P(0, y + h * .46, 1.16)], None, W)
        b.lathe(x, z, [(0, y + h * .91), (r * .22, y + h * .94), (0, y + h)], W, 6)
    def pier(x, z, s, y): b.box(x, 0, z, s + .35, 2.2, s + .35, R); b.box(x, 2.2, z, s, y - 2.2, s, R); b.lod or (b.box(x, y - 2.6, z, s + .3, .3, s + .3, R), b.box(x, y - .35, z, s + .3, .35, s + .3, R))
    win = lambda u: [Hole(u, 1.3, 1.75, 2.1, 2, .35, AW, trim=(.18, .1), sill=(.3, .18, .15), mat=W, seg=6), Hole(u, 5.4, 1.75, 3.5, 2, .35, AW, trim=(.18, .1), sill=(.3, .18, .15), mat=W, seg=6)]
    def bays(w, n):
        p = w.L / n; hs = [h for k in range(n) for h in win((k + .5) * p)]
        for lo, hi in ((0, 4.4), (4.4, EV)): w.holes(0, w.L, lo, hi, [h for h in hs if lo <= h.y < hi], R, trimmat=W)
        w.box(0, w.L, EV, EV + .95, 0, .28, W, shade=R); w.box(0, w.L, EV + .95, EV + 1.2, 0, .5, W); w.dentils(0, w.L, EV + .2, EV + .75, .28, .36, .5, .55, W)
        w.box(0, w.L, EV + 1.2, EV + 1.3, .1, .3, W); w.box(0, w.L, EV + 1.85, EV + 1.97, .1, .3, W)
        for k in range(int(w.L / .42)): w.box(k * .42 + .1, k * .42 + .22, EV + 1.3, EV + 1.85, .15, .25, W, bottom=False) if not b.lod else None
    N, S = lambda a, c: b.wall((a, Z0), (c, Z0)), lambda a, c: b.wall((c, Z1), (a, Z1))
    for f in (N, S): bays(f(X0, gx0), 3); bays(f(gx1, X1), 2)
    for w in (b.wall((X1, Z0), (X1, gz0)), b.wall((X1, gz1), (X1, Z1)), b.wall((X0, gz0), (X0, Z0)), b.wall((X0, Z1), (X0, gz1))): bays(w, 1)
    def gable(w):
        """A gabled front with its porch, rose window and white barge boards."""
        L, c, ap, e = w.L, w.L / 2, 18.2, 9.3; hs = [Hole(c, 0, 2.4, 3.9, 2, .5, DOOR, trim=(.28, .12), mat=W, seg=6), *[Hole(c + q, 5.6, .85, 3., 3, .3, AW, trim=(.18, .1), mat=W, seg=6) for q in (-3.2, 0, 3.2)]]
        w.poly([(0, 0), (L, 0), (L, e), (c, ap), (0, e)], 0, R, [h.ring(2 if b.lod else 6) for h in hs] + ([] if b.lod else [Hole(c, 11.9, 2.3, 2.3, 4).ring(8)]))
        for h in hs + ([] if b.lod else [Hole(c, 11.9, 2.3, 2.3, 4, .25, Pat(1, 1, fw=.1, frame=(.6, .59, .56), px=1, py=1, room=2, glass=(.4, .42, .5), mirror=.08, lit=1., cool=.1), trim=(.28, .2), mat=W)]):
            d = 0 if b.lod else h.depth; r = h.ring(2 if b.lod else (8 if h.arch == 4 else 6)); d and w.edge(r, -d, 0, W, True, .75); w.poly(r, -d, 'dark', pat=like(h.pane, h.w, h.h), uv0=(h.x - h.w / 2, h.y))
            if not b.lod: g, o = h.trim; q = h.ring(8 if h.arch == 4 else 6, g); A, Q = (r, q) if h.arch == 4 else (r[1:] + r[:1], q[1:] + q[:1]); cl = h.arch == 4; w.band(A, Q, o, W, closed=cl); w.edge(Q, 0, o, W, closed=cl)
        if not b.lod:                                                       # the star in the rose
            for k in range(6): a0, a1 = k * math.pi / 3 + math.pi / 2, (k + 2) * math.pi / 3 + math.pi / 2; b.bar(w.p(c + 1.1 * math.cos(a0), 13.05 + 1.1 * math.sin(a0), -.18), w.p(c + 1.1 * math.cos(a1), 13.05 + 1.1 * math.sin(a1), -.18), .04, W)
            t2 = [w.p(c, 17.0, .2), w.p(c, 14.4, .2)]; b.bar(t2[1], t2[0], .1, W)
        for q in (-1, 1):
            k = (ap - e) / c; q0, q1 = (c + q * (c + .1), e - .1 * k), (c, ap); wd = 1.0
            ring = [q0, q1, (c, ap + .45), (q0[0] + q * .1, q0[1] + .35)]; low = [(q0[0], q0[1] - wd), (c, ap - wd * 1.55), q1, q0]; rr = ccw(low + []); w.poly(ccw([low[0], low[1], ring[2], ring[3]]), .35, W); w.edge(ccw([low[0], low[1], ring[2], ring[3]]), 0, .35, W)
            if not b.lod:
                for j in range(9): t = (j + .7) / 9.4; u, v = q0[0] + (c - q0[0]) * t, q0[1] + (ap - q0[1]) * t - .75; w.box(u - .13, u + .13, v - .25, v + .35, .35, .44, R)
        pw, pa, pe, po = 3.0, 11.0, 6.3, 2.0                                     # porch hood on brackets
        for q in (-1, 1):
            w.quad([(c + q * pw, pe, 0), (c + q * pw, pe, po), (c, pa, po), (c, pa, 0)], None, 'shingle'); w.quad([(c + q * pw, pe - .15, 0), (c + q * pw, pe - .15, po), (c, pa - .15, po), (c, pa - .15, 0)], w.N(-q * (pa - pe), -pw, 0), W, ao=.6)
            r = ccw([(c + q * pw, pe - .25), (c, pa - .2), (c, pa - 1.2), (c + q * (pw - .3), pe - .75)]); w.poly(r, po, W); w.edge(r, po - .15, po, W)
        b.bar(w.p(c, pa, po), w.p(c, pa + 1.5, po), .07, W)
    gable(b.wall((gx0, Z0 - 2.4), (gx1, Z0 - 2.4))); gable(b.wall((gx1, Z1 + 2.4), (gx0, Z1 + 2.4))); gable(b.wall((X1 + 2.7, gz0), (X1 + 2.7, gz1))); gable(b.wall((X0 - 2.7, gz1), (X0 - 2.7, gz0)))
    for x0, z0, x1, z1 in ((gx0, Z0 - 2.4, gx0, Z0), (gx1, Z0 - 2.4, gx1, Z0), (gx0, Z1, gx0, Z1 + 2.4), (gx1, Z1, gx1, Z1 + 2.4)): q = 1 if x0 == gx1 else -1; b.quad([(x0, 0, z0), (x0, 0, z1), (x0, 9.8, z1), (x0, 9.8, z0)], (q, 0, 0), R, None, [(0, 0), (2.4, 0), (2.4, 9.8), (0, 9.8)])
    for x, z, q in ((X1, gz0, -1), (X1, gz1, 1), (X0 - 2.7, gz0, -1), (X0 - 2.7, gz1, 1)): b.quad([(x, 0, z), (x + 2.7, 0, z), (x + 2.7, 9.8, z), (x, 9.8, z)], (0, 0, q), R, None, [(0, 0), (2.7, 0), (2.7, 9.8), (0, 9.8)])
    # roofs: hipped body, the crossing gables
    b.frustum(rect(X0 - .2, Z0 - .2, X1 + .2, Z1 + .2), EV + 1.1, [( -1975.4, zc), (-1959., zc), (-1959., zc + .02), (-1975.4, zc + .02)], 18.5, 'shingle')
    b.gableroof(gx0 - .2, Z0 - 2.6, gx1 + .2, Z1 + 2.6, 9.3, 9.1, 'z', 'shingle', None, 0, False); b.gableroof(X0 - 2.9, gz0 - .2, X1 + 2.9, gz1 + .2, 9.3, 9.1, 'x', 'shingle', None, 0, False)
    for x, z in ((X0, Z0), (-1979.6, Z0), (-1974., Z0), (-1953.7, Z0), (X1, Z0), (X0, Z1), (-1979.6, Z1), (-1974., Z1), (-1953.7, Z1), (X1, Z1)): pier(x, z, 1.35, 13.0); pinn(x, z, 13.0, 18.2)
    for x, z in ((gx0, Z0 - 2.4), (gx1, Z0 - 2.4), (gx0, Z1 + 2.4), (gx1, Z1 + 2.4), (X0 - 2.7, gz0), (X0 - 2.7, gz1), (X1 + 2.7, gz0), (X1 + 2.7, gz1)): pier(x, z, 1.5, 14.4); pinn(x, z, 14.4, 20.4, .56)
    for x, z in ((xc, Z0 - 1.7), (xc, Z1 + 1.7), (X0 - 2., zc), (X1 + 2., zc)): b.box(x, 16.8, z, 1.2, 2.0, 1.2, 'dark'); pinn(x, z, 18.7, 24.8, .56)
    # the white tower on the crossing
    t = math.pi / 8; oc = lambda pr, m, fl=True: b.lathe(xc - .3, zc, pr, m, 8, t, t + 2 * math.pi, fl); oc([(5.0, 16.8), (5.0, 18.4), (4.5, 18.7), (4.3, 19.7), (3.7, 20.1), (3.5, 21.6)], 'siding'); oc([(3.05, 21.6), (3.05, 27.6)], W); oc([(3.3, 27.4), (3.4, 27.8), (2.9, 27.9)], W); oc([(2.95, 27.9), (2.95, 29.6), (2.75, 31.), (2.3, 32.4), (1.75, 33.2), (1.1, 33.7), (.75, 34.2), (.45, 35.2), (.62, 35.3), (.3, 35.6), (.15, 36.), (.1, 37.), (0, 37.7)], 'siding')
    for k in range(8):
        a = k * math.pi / 4; c = math.cos(a), math.sin(a); d = (-c[1], c[0]); r = 2.82; A, C = (xc - .3 + c[0] * r - d[0] * 1.17, zc + c[1] * r - d[1] * 1.17), (xc - .3 + c[0] * r + d[0] * 1.17, zc + c[1] * r + d[1] * 1.17); w = b.wall(A, C, 21.6) if (C[1] - A[1]) * c[0] - (C[0] - A[0]) * c[1] > 0 else b.wall(C, A, 21.6)
        if k % 2 == 0:                                                        # four faces with a pointed light under a gable
            w.box(0, w.L, 0, 6.2, 0, .35, W); u = w.L / 2; w.poly(Hole(u, 1.3, .8, 3.6, 3).ring(6), .38, 'dark', pat=like(Pat(1, 1, fw=.08, frame=(.6, .59, .56), px=2, py=4, room=2, lit=1., cool=0., glass=(.4, .4, .4)), .8, 3.6), uv0=(u - .4, 1.3))
            for q in (0, 1): w.box(q * (w.L - .3), q * (w.L - .3) + .3, 0, 5.6, .35, .55, W)
            w.s.tri([w.p(-.35, 6.0, .6), w.p(w.L + .35, 6.0, .6), w.p(u, 10., .6)], w.N(), W)
            for q in (-1, 1): e0 = u + q * (u + .35); w.quad([(e0, 6., .6), (e0, 6., -1.6), (u, 10., -1.6), (u, 10., .6)], None, 'slate2')
        elif not b.lod: w.box(.1, .5, 0, 5.8, 0, .25, W); w.box(w.L - .5, w.L - .1, 0, 5.8, 0, .25, W); w.box(.2, w.L - .2, -1.7, -.3, 0, .8, W)
mat('slate2', (.10, .11, .125), .8, 'slate', 2.2)

LANDMARKS = [
    dict(id='salt_lake_temple', name='Salt Lake Temple', at=(-1847.3, -692.3), ground=1321.0, fn=temple, flood=(.75, .70, .60), refs=[(-1785, -690, 1321.7), (-1785, -670, 1321.6), (-1845, -625, 1318.2), (-1920, -690, 1318.1)], outline=rect(-1876, -711, -1818, -673)),
    dict(id='tabernacle', name='Salt Lake Tabernacle', at=(-1948.8, -692.2), ground=1317.0, fn=tabernacle, flood=(.8, .62, .42), refs=[(-1949, -725, 1317.), (-1995, -690, 1316.)], outline=rect(-1988, -715, -1911, -669)),
    dict(id='assembly_hall', name='Assembly Hall', at=(-1966.5, -616.4), ground=1316.3, fn=assembly, flood=(.8, .7, .55), refs=[(-1966, -640, 1316.4), (-1940, -616, 1316.6)], outline=rect(-1988, -629, -1945, -603)),
]
