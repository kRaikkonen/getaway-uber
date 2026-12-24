# A small masonry shop. A landmark is a Python function that builds with these tools in the city's own frame (x east, z south, metres;
# y up from the landmark's ground). It is run twice: lod 0 with everything, lod 1 where small relief is left out.
# Walls carry a window pattern (drawn by the shader: true bays and floors, real depth by parallax) or real openings (holes, reveals, panes).
import math, json, struct, gzip, os, copy, sys
import numpy as np
import shapely
from shapely.geometry import Polygon

LAYER = dict(asphalt=0, concrete=2, grass=3, brick=7, plaster=8, stone=9, metal=11, roof=12, slate=13, wood=14, none=8)
# name: albedo rgb, roughness | texture layer, tile m | course m, block m, joint m, joint strength | metal, grime | second colour rgb, share of it from block to block
MAT = {}; MAT_AT = {}           # where a name was first registered
def mat(name, rgb, rough=.85, layer='plaster', tile=2.6, course=0., block=1.2, joint=.012, js=.35, metal=0., grime=.5, alt=None, var=0.):
    v = [*rgb, rough, LAYER[layer], tile, course, block, joint, js, metal, grime, *(alt or rgb), var]; f = sys._getframe(1); at = f'{os.path.basename(f.f_code.co_filename)}:{f.f_lineno}'
    while f.f_back and f.f_code.co_name != '<module>': f = f.f_back; at = f'{os.path.basename(f.f_code.co_filename)}:{f.f_lineno}'
    if name in MAT and MAT[name] != v:           # SystemExit on purpose: build.py steps over a file with an ordinary error, and the last one would silently recolour the other's models
        raise SystemExit(f"\nSTOPPED: the material '{name}' is registered twice with different values:\n   {MAT_AT[name]}  {MAT[name]}\n   {at}  {v}\nGive one of the two its own name.")
    MAT[name] = v; MAT_AT.setdefault(name, at); return name
mat('roof', (.34, .33, .31), .92, 'roof', 4.); mat('roofdark', (.13, .125, .12), .92, 'roof', 4.); mat('roofwhite', (.55, .55, .53), .9, 'roof', 4., grime=.3)
mat('machine', (.36, .36, .35), .5, 'metal', 2.4, metal=.35); mat('dark', (.045, .045, .048), .5, 'metal', 2.); mat('slab', (.32, .305, .275), .9, 'concrete', 3.)
mat('gold', (.95, .62, .20), .28, 'none', 9., metal=1., grime=.1); mat('bronze', (.17, .115, .065), .45, 'metal', 2., metal=.8); mat('verdigris', (.21, .33, .27), .75, 'metal', 2.4)
mat('white', (.62, .61, .58), .6, 'plaster', 2.5, grime=.25); mat('steel', (.42, .43, .44), .35, 'metal', 2., metal=.8); mat('wood', (.20, .095, .045), .6, 'wood', 1.6)
mat('lampglow', (1., .8, .55), .5, 'none', 9.); mat('redglow', (1., .05, .03), .5, 'none', 9.); mat('blueglow', (.1, .35, 1.), .5, 'none', 9.); mat('clock', (.72, .70, .62), .5, 'none', 9.)
GLOW = {'lampglow', 'redglow', 'blueglow', 'clock'}

class Pat:
    """A window pattern: cell w x h; the opening (x0 x1 y0 y1), its depth, arch 0 flat 1 round 2 segment 3 pointed; bars; what is behind."""
    def __init__(s, w, h, x0=0., x1=None, y0=0., y1=None, depth=.25, arch=0, px=1, py=1, fw=.06, frame=(.05, .05, .052), room=0, glass=(.62, .74, .78), mirror=.10, span=0, spanc=(.05, .055, .06), spanm=0., lit=.3, cool=.5, blinds=.5, cap=0., capc=None, top=0.):
        s.r = [w, h, x0, w if x1 is None else x1, y0, h if y1 is None else y1, depth, arch, px, py, fw, span, *frame, room, *glass, mirror, *spanc, spanm, lit, cool, blinds, cap, *(capc or frame), top]
    def key(s): return tuple(round(float(v), 4) for v in s.r)
def like(p, w, h):
    q = Pat(1, 1); r = list(p.r); sx, sy = w / r[0], h / r[1]; r[0] = w; r[1] = h; r[2] *= sx; r[3] *= sx; r[4] *= sy; r[5] *= sy; q.r = r; return q

class Hole:
    """A real opening in a wall: centre x, foot y, w, h (to the crown)."""
    def __init__(s, x, y, w, h, arch=0, depth=.35, pane=None, mat=None, trim=None, sill=None, back=None, seg=8):
        s.x, s.y, s.w, s.h, s.arch, s.depth, s.pane, s.mat, s.trim, s.sill, s.back, s.seg = x, y, w, h, arch, depth, pane, mat, trim, sill, back, seg
    def ring(s, seg, g=0.):
        """Counter-clockwise in (u right, v up); g: grown by."""
        a, b, y, t, r = s.x - s.w / 2 - g, s.x + s.w / 2 + g, s.y - (g if s.arch == 4 else 0), s.y + s.h + g, s.w / 2 + g
        if s.arch == 4: return [(s.x + r * math.cos(k / seg / 2 * 2 * math.pi), s.y + s.h / 2 + (s.h / 2 + g) * math.sin(k / seg / 2 * 2 * math.pi)) for k in range(seg * 2)]       # oval
        if s.arch == 1: return [(a, y), (b, y)] + [(s.x + r * math.cos(k / seg * math.pi), t - r + r * math.sin(k / seg * math.pi)) for k in range(seg + 1)]
        if s.arch == 2:
            f = s.w * .16; R = (r * r + f * f) / (2 * f); q = math.asin(min(1, r / R)); return [(a, y), (b, y)] + [(s.x + R * math.sin(q - 2 * q * k / seg), t - R + R * math.cos(q - 2 * q * k / seg)) for k in range(seg + 1)]
        if s.arch == 3:                                                                    # two arcs of radius w, struck from the springers
            R = 2 * r * .95; hh = math.sqrt(R * R - (R - r) ** 2); ys = t - hh; q = math.acos((R - r) / R); n = max(1, seg // 2); right = [(b - R + R * math.cos(q * k / n), ys + R * math.sin(q * k / n)) for k in range(n + 1)]
            return [(a, y), (b, y)] + right + [(2 * s.x - u, v) for u, v in right[-2::-1]]
        return [(a, y), (b, y), (b, t), (a, t)]

def cw(poly):
    """Outline so that the outside of the edge a -> b is (dz, -dx)."""
    p = [tuple(map(float, q)) for q in poly]
    if p[0] == p[-1]: p = p[:-1]
    A = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))); return p if A > 0 else p[::-1]
def rect(x0, z0, x1, z1): return cw([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
def circle(x, z, r, n=16, a0=0.): return cw([(x + r * math.cos(a0 + 2 * math.pi * k / n), z + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)])
def chamfer(x0, z0, x1, z1, c): return cw([(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)])
def grow(poly, d):
    """Mitred offset, same number of corners."""
    p = cw(poly); n = len(p); out = []
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]; l1 = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; l2 = math.hypot(c[0] - b[0], c[1] - b[1]) or 1
        n1 = ((b[1] - a[1]) / l1, -(b[0] - a[0]) / l1); n2 = ((c[1] - b[1]) / l2, -(c[0] - b[0]) / l2); k = 1 + n1[0] * n2[0] + n1[1] * n2[1]; k = max(k, .3); out.append((b[0] + (n1[0] + n2[0]) * d / k, b[1] + (n1[1] + n2[1]) * d / k))
    return out

class Wall:
    """The frame of one wall: u along it (seen from outside, left to right), v up from y0, o out."""
    def __init__(w, s, a, b, y0=0.):
        # seen from outside with the outside at (dz,-dx) of a -> b, left to right runs from b to a
        w.s, w.y0 = s, y0; w.L = math.hypot(a[0] - b[0], a[1] - b[1]); w.a = b; w.t = ((a[0] - b[0]) / w.L, (a[1] - b[1]) / w.L); w.n = (-w.t[1], w.t[0]); w.uo = 0.
    def p(w, u, v, o=0.): return (w.a[0] + w.t[0] * u + w.n[0] * o, w.y0 + v, w.a[1] + w.t[1] * u + w.n[1] * o)
    def N(w, du=0., dv=0., do=1.): l = math.sqrt(du * du + dv * dv + do * do) or 1; return ((w.t[0] * du + w.n[0] * do) / l, dv / l, (w.t[1] * du + w.n[1] * do) / l)
    def quad(w, q, n=None, mat=None, pat=None, uv=None, ao=None): return w.s.quad([w.p(*c) for c in q], n if n else None, mat, pat, uv if uv else [(c[0], c[1]) for c in q], ao)
    def face(w, u0, u1, v0, v1, o=0., mat=None, pat=None, n=None, f=None, ao=None):
        """A flat piece; with a pattern: n bays, f floors fitted into it (counted if not given)."""
        if u1 - u0 < .01 or v1 - v0 < .01: return
        if pat is None: return w.quad([(u0, v0, o), (u1, v0, o), (u1, v1, o), (u0, v1, o)], w.N(), mat, None, None, ao)
        n = n or max(1, round((u1 - u0) / pat.r[0])); f = f or max(1, round((v1 - v0) / pat.r[1])); q = like(pat, (u1 - u0) / n, (v1 - v0) / f); L, H = u1 - u0, v1 - v0
        w.quad([(u0, v0, o), (u1, v0, o), (u1, v1, o), (u0, v1, o)], w.N(), mat, q, [(0, 0), (L, 0), (L, H), (0, H)], ao)
    def box(w, u0, u1, v0, v1, o0, o1, mat=None, top=None, bottom=True, sides=True, front=True, pat=None, always=False, shade=False):
        """Something that stands out from o0 to o1."""
        s = w.s
        if s.lod and not always and (o1 - o0 < s.small or (u1 - u0) < s.small * .6 or v1 - v0 < s.small * .6): return
        if front: w.face(u0, u1, v0, v1, o1, mat, pat)
        d = o1 - o0
        if sides:
            for u, e in ((u0, -1), (u1, 1)):
                q = [(u, v0, o0), (u, v0, o1), (u, v1, o1), (u, v1, o0)]; w.quad(q, w.N(e, 0, 0), mat, None, [(0, v0), (d, v0), (d, v1), (0, v1)])
        if top != 0: w.quad([(u0, v1, o0), (u1, v1, o0), (u1, v1, o1), (u0, v1, o1)], (0, 1, 0), top or mat, None, [(u0, 0), (u1, 0), (u1, d), (u0, d)])
        if bottom and not s.lod: w.quad([(u0, v0, o0), (u1, v0, o0), (u1, v0, o1), (u0, v0, o1)], (0, -1, 0), mat, None, [(u0, 0), (u1, 0), (u1, d), (u0, d)], .7)
        if not s.lod and shade and pat is None and .12 <= d < 2.5 and abs(o0) < 1.:            # the dusk a projection leaves on the wall behind it
            m2 = shade if isinstance(shade, str) else mat; k = min(1.3 * d, 1.6); e = min(.8 * d, .8); o = o0 + .02
            if bottom and v0 > .3: w.quad([(u0, v0 - k, o), (u1, v0 - k, o), (u1, v0, o), (u0, v0, o)], w.N(), m2, None, None, [1., 1., .5, .5])
            if u1 - u0 < 3.5 and v1 - v0 > 1.:
                if u0 - e > 0: w.quad([(u0 - e, v0, o), (u0, v0, o), (u0, v1, o), (u0 - e, v1, o)], w.N(), m2, None, None, [1., .6, .6, 1.])
                if u1 + e < w.L: w.quad([(u1, v0, o), (u1 + e, v0, o), (u1 + e, v1, o), (u1, v1, o)], w.N(), m2, None, None, [.6, 1., 1., .6])
    def slope(w, u0, u1, v0, v1, o0, o1, mat=None, ends=True):
        """A weathering: from o1 at v0 back to o0 at v1."""
        if w.s.lod and o1 - o0 < w.s.small: return
        w.quad([(u0, v0, o1), (u1, v0, o1), (u1, v1, o0), (u0, v1, o0)], w.N(0, o1 - o0, v1 - v0), mat)
        if ends:
            for u, e in ((u0, -1), (u1, 1)): w.s.tri([w.p(u, v0, o0), w.p(u, v0, o1), w.p(u, v1, o0)], w.N(e, 0, 0), mat, uv=[(0, v0), (o1 - o0, v0), (0, v1)])
    def poly(w, ring, o=0., mat=None, holes=(), pat=None, uv0=None, ao=None):
        """A flat shape in (u, v)."""
        tri, vs = triangulate(ring, holes); k = uv0 or (0, 0); s = w.s; w.s.fan([w.p(u, v, o) for u, v in vs], tri, w.N(), mat, pat, [(u - k[0], v - k[1]) for u, v in vs], ao)
    def edge(w, ring, o0, o1, mat=None, inward=False, ao=None, closed=True, smooth=False):
        """The rim of a shape between two depths. ring counter-clockwise; inward: seen from inside (a reveal)."""
        n = len(ring); run = 0.
        for i in range(n if closed else n - 1):
            (a, b), (c, d) = ring[i], ring[(i + 1) % n]; l = math.hypot(c - a, d - b)
            if l < 1e-4: continue
            nu, nv = (d - b) / l, -(c - a) / l
            if inward: nu, nv = -nu, -nv
            w.quad([(a, b, o0), (c, d, o0), (c, d, o1), (a, b, o1)], w.N(nu, nv, 0), mat, None, [(run, 0), (run + l, 0), (run + l, abs(o1 - o0)), (run, abs(o1 - o0))], ao); run += l
    def band(w, inner, outer, o, mat=None, ao=None, closed=False):
        """The flat ring between two outlines with the same number of points."""
        n = len(inner)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; w.quad([(*inner[i], o), (*outer[i], o), (*outer[j], o), (*inner[j], o)], w.N(), mat, ao=ao)
    def holes(w, u0, u1, v0, v1, hs, mat=None, o=0., trimmat=None):
        """A wall with real openings: face, reveals, panes, archivolts, sills."""
        s = w.s; seg = lambda h: (2 if h.w < 3 else 3) if s.lod else h.seg; rings = [h.ring(seg(h)) for h in hs]
        w.poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], o, mat, rings)
        for h, r in zip(hs, rings):
            d = 0. if s.lod and h.depth < 1.2 else h.depth
            if d: w.edge(r, o - d, o, h.mat or mat, True, .72)
            if h.pane is not None: w.poly(r, o - d, h.back or 'dark', pat=like(h.pane, h.w, h.h), uv0=(h.x - h.w / 2, h.y))
            elif h.back: w.poly(r, o - d, h.back, uv0=(h.x - h.w / 2, h.y))
            if s.lod: continue
            if h.trim:
                g, out = h.trim[:2]; q = h.ring(seg(h), g); a, b = (r, q) if h.arch == 4 else (r[1:] + r[:1], q[1:] + q[:1]); m = trimmat or h.mat or mat; c = h.arch == 4
                w.band(a, b, o + out, m, closed=c); w.edge(b, o, o + out, m, False, closed=c); w.edge(a, o, o + out, m, True, .8, closed=c)
                if h.arch != 4: w.quad([(h.x + h.w / 2, h.y, o), (h.x + h.w / 2 + g, h.y, o), (h.x + h.w / 2 + g, h.y, o + out), (h.x + h.w / 2, h.y, o + out)], (0, -1, 0), m); w.quad([(h.x - h.w / 2 - g, h.y, o), (h.x - h.w / 2, h.y, o), (h.x - h.w / 2, h.y, o + out), (h.x - h.w / 2 - g, h.y, o + out)], (0, -1, 0), m)
            if h.sill: g, t, out = h.sill; w.box(h.x - h.w / 2 - g, h.x + h.w / 2 + g, h.y - t, h.y, o, o + out, trimmat or h.mat or mat)
    def column(w, u, v0, v1, r, o, mat=None, sides=8, r1=None, base=True):
        """A round or half round shaft standing at o."""
        s = w.s
        if s.lod and r < s.small: return
        x, y, z = w.p(u, v0, o); r1 = r1 or r * .86
        s.lathe(x, z, [(r, y), (r1, w.y0 + v1)], mat, sides if not s.lod else 6)
        if base and not s.lod: s.box(x, y, z, r * 2.5, r * .5, r * 2.5, mat); s.box(x, w.y0 + v1 - r * .7, z, r * 2.5, r * .7, r * 2.5, mat); s.lathe(x, z, [(r1, w.y0 + v1 - r * 1.5), (r * 1.25, w.y0 + v1 - r * .7)], mat, sides)
    def disc(w, u, v, r, o0, o1, mat=None, seg=16, pat=None):
        ring = [(u + r * math.cos(2 * math.pi * k / seg), v + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        w.poly(ring, o1, mat, uv0=(u, v), pat=pat)
        if not w.s.lod: w.edge(ring, o0, o1, mat)
    def dentils(w, u0, u1, v0, v1, o0, o1, step, share=.5, mat=None):
        if w.s.lod: return
        n = max(1, round((u1 - u0) / step)); d = (u1 - u0) / n
        for k in range(n): a = u0 + d * (k + .5 - share / 2); w.box(a, a + d * share, v0, v1, o0, o1, mat, bottom=False)
    def merlons(w, u0, u1, v0, v1, o0, o1, step, share=.55, mat=None, cap=None):
        """Battlements: n teeth, one at each end."""
        n = max(1, round((u1 - u0) / step - share)); d = (u1 - u0) / (n + share)
        if w.s.lod and d < 1.6: return w.box(u0, u1, v0, v0 + (v1 - v0) * .55, o0, o1, mat, always=True)
        for k in range(n + 1):
            a = u0 + d * k; w.box(a, a + d * share, v0, v1, o0, o1, mat, bottom=False, always=True)
            w.face(a, a + d * share, v0, v1, o0, mat) if False else w.quad([(a, v0, o0), (a + d * share, v0, o0), (a + d * share, v1, o0), (a, v1, o0)], w.N(0, 0, -1), mat)
            if cap and not w.s.lod: w.box(a - cap, a + d * share + cap, v1 - cap, v1 + cap * .5, o0 - cap, o1 + cap, mat)
    def gable(w, u0, u1, v0, h, o=0., mat=None): w.s.tri([w.p(u0, v0, o), w.p(u1, v0, o), w.p((u0 + u1) / 2, v0 + h, o)], w.N(), mat, uv=[(u0, v0), (u1, v0), ((u0 + u1) / 2, v0 + h)])
    def boss(w, u, v, ru, rv, o0, o1, mat=None, n=4, a0=0.):
        """A cut stone: a low pyramid on an n-sided foot, the unit of small carving."""
        if w.s.lod: return
        P = [(u + ru * math.cos(a0 + k * 2 * math.pi / n), v + rv * math.sin(a0 + k * 2 * math.pi / n)) for k in range(n)]
        for k in range(n): (a, c), (d, e) = P[k], P[(k + 1) % n]; m = ((a + d) / 2 - u, (c + e) / 2 - v); l = math.hypot(*m); w.s.tri([w.p(a, c, o0), w.p(d, e, o0), w.p(u, v, o1)], w.N(m[0] / l, m[1] / l, max(l / (o1 - o0), .3)), mat)
    def prism(w, u, wd, prof, mat=None, always=False):
        """A bracket: its side outline [(out, up)...] carried across the width wd."""
        if w.s.lod and not always: return
        tri, vs = triangulate(prof, ())
        for uu, e in ((u - wd / 2, -1), (u + wd / 2, 1)): w.s.fan([w.p(uu, v, o) for o, v in vs], tri, w.N(e, 0, 0), mat, None, [(o, v) for o, v in vs], None)
        n = len(prof); A = sum(prof[k][0] * prof[(k + 1) % n][1] - prof[(k + 1) % n][0] * prof[k][1] for k in range(n)); base = min(q[0] for q in prof)
        for k in range(n):
            (o0, v0), (o1, v1) = prof[k], prof[(k + 1) % n]; l = math.hypot(o1 - o0, v1 - v0)
            if o0 + o1 < 2 * base + .02 or l < 1e-4: continue
            nv, no = (-(o1 - o0) / l, (v1 - v0) / l) if A > 0 else ((o1 - o0) / l, -(v1 - v0) / l); w.quad([(u - wd / 2, v0, o0), (u + wd / 2, v0, o0), (u + wd / 2, v1, o1), (u - wd / 2, v1, o1)], w.N(0, nv, no), mat, ao=.62 if nv < -.5 else None)
    def oval(w, u, v, ru, rv, o0, o1, mat=None, n=10):
        """An oval shield: raised rim, sunk field, boss."""
        if w.s.lod: return
        R = [(u + ru * math.cos(k * 2 * math.pi / n), v + rv * math.sin(k * 2 * math.pi / n)) for k in range(n)]; Q = [(u + (a - u) * .74, v + (c - v) * .74) for a, c in R]; w.edge(R, o0, o1, mat); w.band(Q, R, o1, mat, closed=True); w.edge(Q, o0 + (o1 - o0) * .5, o1, mat, True, .6); w.boss(u, v, ru * .72, rv * .72, o0 + (o1 - o0) * .5, o1 + .04, mat, 8)
    def words(w, parts, u, gap, o0, o1, width=0.):
        """Several words of their own size, colour and face side by side, never over one another: parts (text, v, h, mat, font, weight), centred on u; width: made smaller to fit into it."""
        if w.s.lod: return
        from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
        W = [TextPath((0, 0), t, size=h * 1.37, prop=FontProperties(family=f, weight=k)).get_extents().width for t, v, h, m, f, k in parts]; q = min(1., (width - gap * (len(W) - 1)) / sum(W)) if width else 1.; a = u - (sum(W) * q + gap * (len(W) - 1)) / 2
        for x, (t, v, h, m, f, k) in zip(W, parts): w.text(t, a + x * q / 2, v, h * q, o0, o1, m, f, k); a += x * q + gap
    def text(w, txt, u, v, h, o0, o1, mat, font='DejaVu Sans', weight='bold', simp=.02):
        """Raised letters, centred on u, foot at v."""
        if w.s.lod: return
        from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
        t = TextPath((0, 0), txt, size=h * 1.37, prop=FontProperties(family=font, weight=weight)); t = t.interpolated(1); e = t.get_extents(); P = [Polygon(q) for q in t.to_polygons(closed_only=True) if len(q) > 3]; P = [p.simplify(h * simp).buffer(0) for p in P]
        P.sort(key=lambda p: -p.area); out = []
        for p in P:
            for i, q in enumerate(out):
                if q.contains(p.representative_point()): out[i] = q.difference(p); break
            else: out.append(p)
        dx = u - (e.x0 + e.x1) / 2
        for g in out:
            for q in getattr(g, 'geoms', [g]):
                r = [(a + dx, b + v) for a, b in ccw(q.exterior.coords)]; hs = [[(a + dx, b + v) for a, b in ccw(i.coords)] for i in q.interiors]
                w.poly(r, o1, mat, hs)
                if o1 - o0 > .02: w.edge(r, o0, o1, mat); [w.edge(i, o0, o1, mat, True) for i in hs]

def ccw(c):
    p = [tuple(q[:2]) for q in c]; p = p[:-1] if p[0] == p[-1] else p; A = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))); return p if A > 0 else p[::-1]
def triangulate(ring, holes=()):
    q = Polygon(ring, [h for h in holes]); q = q if q.is_valid else q.buffer(0); V = {}; vs = []; tri = []
    if not holes and len(ring) == 4: return [(0, 1, 2), (0, 2, 3)], list(ring)
    for t in shapely.constrained_delaunay_triangles(q).geoms:
        ids = []
        for c in t.exterior.coords[:3]:
            k = (round(c[0], 4), round(c[1], 4))
            if k not in V: V[k] = len(vs); vs.append((c[0], c[1]))
            ids.append(V[k])
        if len(set(ids)) == 3: tri.append(tuple(ids))
    return tri, vs

class B:
    """One landmark at one level of detail."""
    def __init__(s, lod, at=(0, 0)): s.at = at; s.lod = lod; s.small = .7; s.P, s.N, s.U, s.E, s.M, s.Q, s.I = [], [], [], [], [], [], []; s.mats, s.pats = {}, {}; s.m = 'slab'; s.seed = 0; s.floodf = None; s.fk = 1.; s.free = []
    def _mat(s, m): m = m or s.m; return s.mats.setdefault(m, len(s.mats))
    def _pat(s, p): return 0 if p is None else s.pats.setdefault(p.key(), len(s.pats) + 1)
    def fan(s, pts, tris, n, m, pat=None, uv=None, ao=None, normals=None):
        k = len(s.P); mi, pi = s._mat(m), s._pat(pat); s.seed = (s.seed * 73 + 41) % 251 if pat is not None else s.seed
        for i, p in enumerate(pts):
            nn = normals[i] if normals else n; f = s.floodf(p[0], p[1], p[2], nn) * s.fk if s.floodf else 0.
            s.P.append(p); s.N.append(nn); s.U.append(uv[i] if uv else (p[0] - s.at[0], p[2] - s.at[1])); s.E.append((1. if ao is None else ao[i] if isinstance(ao, (list, tuple)) else ao, min(1., max(0., f)), s.seed / 255)); s.M.append(mi); s.Q.append(pi)
        for a, b, c in tris:
            A, Bb, C = np.subtract(pts[b], pts[a]), np.subtract(pts[c], pts[a]), n if n is not None else normals[a]
            if np.dot(np.cross(A, Bb), C) < 0: b, c = c, b
            s.I.append((k + a, k + b, k + c))
    def quad(s, q, n=None, mat=None, pat=None, uv=None, ao=None, normals=None):
        if n is None and normals is None:
            c = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); l = np.linalg.norm(c); 
            if l < 1e-9: c = np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[0])); l = np.linalg.norm(c) or 1
            n = tuple(c / l)
        if uv is None: a = np.linalg.norm(np.subtract(q[1], q[0])); b = np.linalg.norm(np.subtract(q[3], q[0])); uv = [(0, 0), (a, 0), (a, b), (0, b)]
        s.fan(q, [(0, 1, 2), (0, 2, 3)], n, mat, pat, uv, ao, normals)
    def tri(s, t, n=None, mat=None, uv=None, ao=None):
        if n is None: c = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])); n = tuple(c / (np.linalg.norm(c) or 1))
        s.fan(t, [(0, 1, 2)], n, mat, None, uv or [(p[0] - s.at[0] + p[2] - s.at[1], p[1]) for p in t], ao)
    def wall(s, a, b, y0=0.): return Wall(s, a, b, y0)
    def walls(s, poly, y0=0.): p = cw(poly); return [Wall(s, p[i], p[(i + 1) % len(p)], y0) for i in range(len(p))]
    def side(s, x0, z0, x1, z1, d, y0=0.):
        """The wall of a rectangle that looks to n e s w."""
        a, b = dict(n=((x0, z0), (x1, z0)), e=((x1, z0), (x1, z1)), s=((x1, z1), (x0, z1)), w=((x0, z1), (x0, z0)))[d]; return Wall(s, a, b, y0)
    def top(s, poly, y, mat='roof', holes=(), down=False, ao=None):
        tri, vs = triangulate(cw(poly), holes); s.fan([(x, y, z) for x, z in vs], tri, (0, -1 if down else 1, 0), mat, None, None, ao)
    def extrude(s, poly, y0, y1, mat=None, top='roof', pat=None, f=None, n=None, skip=()):
        p = cw(poly)
        for i, w in enumerate(s.walls(p, y0)):
            if i in skip or w.L < .02: continue
            w.face(0, w.L, 0, y1 - y0, 0, mat, pat if w.L > (pat.r[0] * .7 if pat else 0) else None, (n if isinstance(n, int) else n[i]) if n else None, f)
        if top: s.top(p, y1, top)
    def frustum(s, p0, y0, p1, y1, mat=None, top=None):
        """Between two outlines with the same corners (a batter, a hipped roof, a spire: p1 may be one point)."""
        a = cw(p0); one = len(p1) == 1; b = [p1[0]] * len(a) if one else cw(p1); n = len(a)
        for i in range(n):
            j = (i + 1) % n; q = [(a[j][0], y0, a[j][1]), (a[i][0], y0, a[i][1]), (b[i][0], y1, b[i][1]), (b[j][0], y1, b[j][1])]; L = math.hypot(a[j][0] - a[i][0], a[j][1] - a[i][1]); h = math.hypot(y1 - y0, math.hypot((a[i][0] + a[j][0] - b[i][0] - b[j][0]) / 2, (a[i][1] + a[j][1] - b[i][1] - b[j][1]) / 2)); l = math.hypot(b[j][0] - b[i][0], b[j][1] - b[i][1])
            if L < .01 and l < .01: continue
            if one or l < .01: s.tri(q[:3], None, mat, [(0, 0), (L, 0), (L / 2, h)])
            else: s.quad(q, None, mat, None, [(0, 0), (L, 0), ((L + l) / 2, h), ((L - l) / 2, h)])
        if top and not one: s.top(b, y1, top)
    def box(s, x, y, z, w, h, d, mat=None, top=None, a=0., bottom=False):
        """Centred on x, z; foot at y."""
        c, q = math.cos(a), math.sin(a); p = [(x + c * u - q * v, z + q * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]; s.extrude(p, y, y + h, mat, top or mat or s.m)
        if bottom: s.top(p, y, mat, down=True)
    def radial(s, x, z, nx, nz, half, y0=0.):
        """A wall frame centred on (x, z) that looks to (nx, nz); its middle is u = half."""
        l = math.hypot(nx, nz); t = (nz / l, -nx / l); return Wall(s, (x + t[0] * half, z + t[1] * half), (x - t[0] * half, z - t[1] * half), y0)
    def lathe(s, x, z, prof, mat=None, sides=12, a0=0., a1=2 * math.pi, flat=False, sx=1., sz=1., pat=None):
        """A turned thing: prof [(radius, y)...] from the foot up."""
        if s.lod: sides = max(4, min(sides, 8))
        run = [0.]
        for i in range(1, len(prof)): run.append(run[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        for k in range(sides):
            A, C = a0 + (a1 - a0) * k / sides, a0 + (a1 - a0) * (k + 1) / sides; m = (A + C) / 2
            for i in range(len(prof) - 1):
                (r0, y0), (r1, y1) = prof[i], prof[i + 1]; l = math.hypot(r1 - r0, y1 - y0)
                if l < 1e-5: continue
                nr, ny = (y1 - y0) / l, (r0 - r1) / l; P = lambda t, r, y: (x + math.cos(t) * r * sx, y, z + math.sin(t) * r * sz); Nn = lambda t: (math.cos(t) * nr, ny, math.sin(t) * nr); R = max(r0, r1); u0, u1 = R * A, R * C
                if r1 < .004: s.fan([P(C, r0, y0), P(A, r0, y0), P(m, 0, y1)], [(0, 1, 2)], Nn(m), mat, None, [(-u1, run[i]), (-u0, run[i]), (-(u0 + u1) / 2, run[i + 1])], normals=None if flat else [Nn(C), Nn(A), Nn(m)])
                elif r0 < .004: s.fan([P(m, 0, y0), P(A, r1, y1), P(C, r1, y1)], [(0, 1, 2)], Nn(m), mat, None, None, normals=None if flat else [Nn(m), Nn(A), Nn(C)])
                else: s.fan([P(C, r0, y0), P(A, r0, y0), P(A, r1, y1), P(C, r1, y1)], [(0, 1, 2), (0, 2, 3)], Nn(m), mat, pat, [(-u1, run[i]), (-u0, run[i]), (-u0, run[i + 1]), (-u1, run[i + 1])], normals=None if flat else [Nn(C), Nn(A), Nn(A), Nn(C)])
    def moulding(s, poly, y, prof, mat=None, closed=True, cover=None, edges=None):
        """A profile [(out, up)...] from the foot upward carried round an outline with mitred corners; cover: a lid of that material inward."""
        if s.lod:
            if max(o for o, _ in prof) < s.small * .8: return
            o = max(o for o, _ in prof); prof = [(0, prof[0][1]), (o, prof[len(prof) // 2][1]), (o, prof[-1][1]), (0, prof[-1][1])]
        p = cw(poly) if closed else list(poly); n = len(p); rings = [grow(p, o) for o, _ in prof]; run = 0
        for i in range(n if closed else n - 1):
            if edges is not None and i not in edges: continue
            j = (i + 1) % n; L = math.hypot(p[j][0] - p[i][0], p[j][1] - p[i][1]); v = 0.
            for k in range(len(prof) - 1):
                a, b = rings[k], rings[k + 1]; h = math.hypot(prof[k + 1][0] - prof[k][0], prof[k + 1][1] - prof[k][1])
                if h < 1e-4: continue
                y0, y1 = y + prof[k][1], y + prof[k + 1][1]; dy, do = prof[k + 1][1] - prof[k][1], prof[k + 1][0] - prof[k][0]; nx, nz = (p[j][1] - p[i][1]) / L, -(p[j][0] - p[i][0]) / L
                s.quad([(a[j][0], y0, a[j][1]), (a[i][0], y0, a[i][1]), (b[i][0], y1, b[i][1]), (b[j][0], y1, b[j][1])], (nx * dy / h, -do / h, nz * dy / h), mat, None, [(0, v), (L, v), (L, v + h), (0, v + h)], .75 if -do / h < -.5 else None); v += h
        if cover: s.top(rings[-1], y + prof[-1][1], cover)
    def cornice(s, poly, y, h, out, mat=None, dent=0., edges=None, cover=None):
        """A classical cornice whose top is y."""
        s.moulding(poly, y - h, [(0, 0), (out * .18, h * .08), (out * .22, h * .38), (out * .85, h * .55), (out, h * .62), (out, h * .86), (out * .93, h), (0, h)], mat, edges=edges, cover=cover)
        if dent and not s.lod:
            for i, w in enumerate(s.walls(poly, y - h)):
                if edges is None or i in edges: w.dentils(0, w.L, h * .40, h * .56, 0, out * .62, dent, .5, mat)
    def parapet(s, poly, y, h, t=.3, mat=None):
        """Upstand round a roof: only its inner side and its top (the outer side belongs to the wall below, drawn to y + h)."""
        q = grow(poly, -t); p = cw(poly)
        if not s.lod:
            for w in s.walls(q, y): w.quad([(0, 0, 0), (w.L, 0, 0), (w.L, h, 0), (0, h, 0)], w.N(0, 0, -1), mat)
        n = len(p)
        for i in range(n): j = (i + 1) % n; s.quad([(p[i][0], y + h, p[i][1]), (p[j][0], y + h, p[j][1]), (q[j][0], y + h, q[j][1]), (q[i][0], y + h, q[i][1])], (0, 1, 0), mat)
    def hip(s, poly, y, h, run, mat='slate', top=None, eave=0.):
        """A roof that leans in on all sides."""
        s.frustum(grow(poly, eave), y, grow(poly, -run), y + h, mat, top)
    def gableroof(s, x0, z0, x1, z1, y, h, along='x', mat='slate', wall=None, eave=.0, ends=True):
        P = lambda u, v, yy: (u, yy, v) if along == 'x' else (v, yy, u); a0, a1, b0, b1 = (x0, x1, z0, z1) if along == 'x' else (z0, z1, x0, x1); m = (b0 + b1) / 2; k = h / (m - b0); e = eave
        for b, q in ((b0 - e, -1), (b1 + e, 1)):
            l = math.hypot(1, k); n = P(0, q * k / l, 1 / l); s.quad([P(a0 - e, b, y - e * k), P(a1 + e, b, y - e * k), P(a1 + e, m, y + h), P(a0 - e, m, y + h)], n, mat, None, [(0, 0), (a1 - a0, 0), (a1 - a0, (m - b0) * l), (0, (m - b0) * l)])
        if ends and wall:
            for a, q in ((a0, -1), (a1, 1)): s.tri([P(a, b0, y), P(a, b1, y), P(a, m, y + h)], P(q, 0, 0), wall, [(0, 0), (b1 - b0, 0), ((b1 - b0) / 2, h)])
    def statue(s, x, y, z, h, mat='gold', arm=True, face=(1, 0)):
        """A robed figure, face: the way it looks (x, z)."""
        r = h * .13; s.lathe(x, z, [(r * 1.15, y), (r * .95, y + h * .25), (r * .85, y + h * .5), (r * 1.1, y + h * .72), (r * .95, y + h * .80), (r * .38, y + h * .84)], mat, 8, sx=1., sz=1.)
        s.lathe(x, z, [(0, y + h * .83), (r * .55, y + h * .88), (r * .55, y + h * .94), (0, y + h)], mat, 6)
        if arm and not s.lod: s.bar((x, y + h * .74, z), (x + face[0] * h * .12, y + h * .95, z + face[1] * h * .12), h * .035, mat); s.bar((x + face[0] * h * .06, y + h * .93, z + face[1] * h * .06), (x + face[0] * h * .38, y + h * 1.04, z + face[1] * h * .38), h * .018, mat)
    def bar(s, a, b, r, mat=None, sides=4):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; e = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); e /= np.linalg.norm(e); f = np.cross(d, e)
        c = [math.pi / 4 + k * 2 * math.pi / sides for k in range(sides)]; q = r * 1.4142 if sides == 4 else r
        for k in range(sides):
            t, u = c[k], c[(k + 1) % sides]; A, C = e * math.cos(t) * q + f * math.sin(t) * q, e * math.cos(u) * q + f * math.sin(u) * q; n = (A + C) / np.linalg.norm(A + C); s.quad([tuple(a + A), tuple(a + C), tuple(b + C), tuple(b + A)], tuple(n), mat)
        if r > .08:
            for p, m in ((a, -d), (b, d)): s.fan([tuple(p + e * math.cos(t) * q + f * math.sin(t) * q) for t in c], [(0, i, i + 1) for i in range(1, sides - 1)], tuple(m), mat)

OUT = 'D:/rally/Getaway/public/city/landmarks/'
_text = Wall.text
def _free(w, *a, **k): n = len(w.s.P); _text(w, *a, **k); w.s.free.append((n, len(w.s.P)))     # letters hang, they never stand on the ground
Wall.text = _free
def planes(a):
    """Little endian integers, neighbours' differences, one byte plane after the other: gzip likes it."""
    a = np.asarray(a); d = np.diff(a.astype(np.int64), axis=0, prepend=0).astype(a.dtype); return b''.join(np.frombuffer(d[:, c].tobytes(), np.uint8).reshape(len(d), -1)[:, k].tobytes() for c in range(a.shape[1]) for k in range(a.itemsize))

def tops(b, at):
    """The highest surface over every square metre of the city's 1 m grid: [x0, z0, w, h, cm above the landmark's ground (0: nothing)]."""
    P = np.array(b.P); T = np.array(b.I); x0, z0 = np.floor(P[:, 0].min()), np.floor(P[:, 2].min()); W, H = int(np.ceil(P[:, 0].max()) - x0), int(np.ceil(P[:, 2].max()) - z0); out = np.zeros((H, W), np.float32)
    A, Bb, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; D = (Bb[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - Bb[:, 0]) * (A[:, 2] - C[:, 2])
    for a, q, c, d in zip(A, Bb, C, D):
        if abs(d) < .02: continue
        i0, i1 = max(0, math.ceil(min(a[0], q[0], c[0]) - x0 - .5)), min(W, math.floor(max(a[0], q[0], c[0]) - x0 - .5) + 1); j0, j1 = max(0, math.ceil(min(a[2], q[2], c[2]) - z0 - .5)), min(H, math.floor(max(a[2], q[2], c[2]) - z0 - .5) + 1)
        if i1 <= i0 or j1 <= j0: continue
        X = x0 + np.arange(i0, i1) + .5; Z = (z0 + np.arange(j0, j1) + .5)[:, None]; u = ((q[2] - c[2]) * (X - c[0]) + (c[0] - q[0]) * (Z - c[2])) / d; v = ((c[2] - a[2]) * (X - c[0]) + (a[0] - c[0]) * (Z - c[2])) / d; w = 1 - u - v
        y = np.where((u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6), u * a[1] + v * q[1] + w * c[1], 0); np.maximum(out[j0:j1, i0:i1], y, out=out[j0:j1, i0:i1])
    return [int(x0), int(z0), W, H], np.round(out.clip(0, 600) * 100).astype('<u2')

def thin(b, most=2950):
    """The far level: whole small pieces go, smallest first, until no more than so many triangles stay."""
    I = np.array(b.I)
    if len(I) <= most: return
    P = np.round(np.array(b.P) * 50).astype(np.int64); _, k = np.unique(P, axis=0, return_inverse=True); k = k.reshape(-1); par = np.arange(k.max() + 1)
    def root(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in k[I]:
        a = root(t[0]); par[root(t[1])] = a; par[root(t[2])] = a
    g = np.array([root(a) for a in k[I[:, 0]]]); size = {}
    for c in np.unique(g): q = P[I[g == c].reshape(-1)]; size[c] = float(np.linalg.norm(q.max(0) - q.min(0)))
    n = len(I); drop = set()
    for c in sorted(size, key=size.get):
        if n <= most: break
        drop.add(c); n -= int((g == c).sum())
    I = I[~np.isin(g, list(drop))]; u, inv = np.unique(I.reshape(-1), return_inverse=True); b.I = [tuple(t) for t in inv.reshape(-1, 3)]
    for a in 'PNUEMQ': v = getattr(b, a); setattr(b, a, [v[j] for j in u])

def coarse(b, tol=.3, big=8, least=.2):
    """For a far level: from here on turned things keep only the points of their profile that stand out by more than tol, on fewer sides; thinner than `least`: gone."""
    if not b.lod: return
    turn = b.lathe
    def keep(p):
        if len(p) < 3: return p
        (x0, y0), (x1, y1) = p[0], p[-1]; l = math.hypot(x1 - x0, y1 - y0); d = [abs((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / l if l > 1e-6 else math.hypot(x - x0, y - y0) for x, y in p]; k = max(range(len(p)), key=d.__getitem__)
        return keep(p[:k + 1])[:-1] + keep(p[k:]) if d[k] > tol and 0 < k < len(p) - 1 else [p[0], p[-1]]
    def lathe(x, z, prof, mat=None, sides=12, a0=0., a1=2 * math.pi, **k):
        r = max(q[0] for q in prof)
        if r < least: return
        turn(x, z, keep(list(prof)), mat, min(sides, 4 if r < 1. or a1 - a0 < 4. else 6 if r < 2. else big), a0, a1, **k)
    b.lathe = lathe
def flatholes(w, u0, u1, hs, v0, v1, mat, n=1):
    """A far wall: its openings (one above the other, repeated in n bays) as the pattern of flat pieces instead of cut out of it."""
    hs = sorted(hs, key=lambda h: h.y); c = [v0] + [(p.y + p.h + q.y) / 2 for p, q in zip(hs, hs[1:])] + [v1]; L = (u1 - u0) / n
    if not hs: return w.face(u0, u1, v0, v1, 0, mat)
    for h, lo, hi in zip(hs, c, c[1:]):
        if h.pane is None and h.back: w.face(u0, u1, lo, hi, 0, mat); [w.poly([(a + k * L, b) for a, b in h.ring(2)], .04, h.back) for k in range(n)]; continue
        q = Pat(1, 1); q.r = list((h.pane or Pat(1, 1, glass=(.05, .05, .05), mirror=.02, lit=0.)).r); q.r[:8] = [L, hi - lo, h.x - h.w / 2 - u0, h.x + h.w / 2 - u0, h.y - lo, h.y + h.h - lo, .3, 1 if h.arch else 0]; q.r[15] = 0; w.face(u0, u1, lo, hi, 0, mat, q, n, 1)

_G = None
def city_ground(x, z):
    """The city's own ground (ground.r16, 2 m), metres above y = 0; None before the city is baked."""
    global _G
    if _G is None:
        f = os.path.dirname(os.path.dirname(OUT)) + '/ground.r16'
        try: d = json.load(open(os.path.dirname(f) + '/city.json', encoding='utf8')); q = d['fields']; _G = (np.fromfile(f, '<u2').reshape(q['h2'], q['w2']) / 100., q['x0'], q['z0'], d['base'])
        except OSError: _G = ()
    if not _G: return None
    a, x0, z0, _ = _G; return float(a[min(a.shape[0] - 1, max(0, int((z - z0) / 2))), min(a.shape[1] - 1, max(0, int((x - x0) / 2)))])

def foot(b, ground, refs, deep=1.5, reach=6., low=.7):
    """Carries every wall that stands on the ground down below it: to `deep` under the lowest city ground within `reach` metres of the building,
    so that nothing shows light underneath where the lidar has a slope or a dig. Returns [open gap before, depth, quads]."""
    if city_ground(0, 0) is None: return [0, 0, 0]
    d = sorted(city_ground(x, z) - (g - _G[3]) for x, z, g in refs or []); up = ground - _G[3] + (d[len(d) // 2] if d else 0)
    P = np.array(b.P); I = np.array(b.I); lines = {}
    for t in I:
        q = P[t]; y = q[:, 1]; lo = y.min()
        if lo > low or (not b.lod and any(i <= t[0] < j for i, j in b.free)): continue
        e = [k for k in range(3) if y[k] < lo + .02]
        if len(e) != 2: continue
        n = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(n)
        if l < 1e-6 or abs(n[1]) > .35 * l: continue
        h = math.hypot(n[0], n[2]); n = (n[0] / h, n[2] / h); A, C = q[e[0]], q[e[1]]; tx, tz = -n[1], n[0]; u = sorted((A[0] * tx + A[2] * tz, C[0] * tx + C[2] * tz))
        if u[1] - u[0] > .01: lines.setdefault((round(n[0] * 60), round(n[1] * 60), round((A[0] * n[0] + A[2] * n[1]) * 25)), []).append((u[0], u[1], lo, n, A[0] * n[0] + A[2] * n[1], int(t[e[0]])))
    runs = []
    for L in lines.values():
        L.sort(key=lambda v: v[0]); cur = None
        for a, c, y, n, dd, k in L:
            if cur and a <= cur[1] + .03: cur[1] = max(cur[1], c); cur[2] = max(cur[2], y); cur[6] = min(cur[6], y)
            else: cur = [a, c, y, n, dd, k, y]; runs.append(cur)
    if not runs: return [0, 0, 0]
    # a coping, a railing or a letter above a lower wall face does not stand on the ground: only the lowest face of each place goes down
    Rn = np.array([[r[3][0], r[3][1], r[4], r[0], r[1], r[6]] for r in runs]); keep = []
    for r, q in zip(runs, Rn):
        o = np.minimum(Rn[:, 4], q[4]) - np.maximum(Rn[:, 3], q[3]); keep.append(not np.any((Rn[:, 0] * q[0] + Rn[:, 1] * q[1] > .995) & (np.abs(Rn[:, 2] - q[2]) < .6) & (o > .5 * (q[4] - q[3])) & (Rn[:, 5] < q[5] - .04)))
    runs = [r for r, k in zip(runs, keep) if k]
    pt = lambda u, n, dd, o=0.: (n[0] * (dd + o) - n[1] * u, n[1] * (dd + o) + n[0] * u); lowest, gap = 1e9, 0.; ring = [(reach * f * math.cos(a), reach * f * math.sin(a)) for f in (.0, .5, 1.) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    for a, c, y, n, dd, k, yl in runs:
        for u in np.linspace(a, c, max(2, int((c - a) / 2) + 1)):
            x, z = pt(u, n, dd); g = [city_ground(x + i, z + j) - up for i, j in ring]; lowest = min(lowest, min(g)); x, z = pt(u, n, dd, .4); gap = max(gap, yl - (city_ground(x, z) - up))
    y0 = min(lowest, 0.) - deep; f, b.floodf = b.floodf, None; inv = {v: k for k, v in b.mats.items()}; m = 0
    for a, c, y, n, dd, k, _ in runs:
        if b.lod and c - a < 2.: continue
        p, q = pt(a, n, dd), pt(c, n, dd); at = len(b.P); b.quad([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y, q[1]), (p[0], y, p[1])], (n[0], 0., n[1]), inv[b.M[k]], None, [(0, y0), (c - a, y0), (c - a, y), (0, y)]); m += 1
        for j in range(at, at + 4): b.E[j] = (min(b.E[k][0], .85), b.E[k][1], b.E[j][2])
    b.floodf = f; return [round(gap, 2), round(y0, 2), m]

def export(id, name, at, ground, fn, flood=(1., .82, .6), refs=None):
    """Runs fn(b) for both levels; writes <id>.bin.gz: u32 header length, JSON, then the planes."""
    lods = [];
    for lod in (0, 1):
        b = B(lod, at); fn(b); lods.append(b)
        if lod: thin(b, 2990 - 2 * foot(copy.deepcopy(b), ground, refs)[2])
        F = foot(b, ground, refs); G0 = F if not lod else G0
    mats, pats = {}, {}; V, off = [], 0; I = []
    for b in lods:
        mm = np.array([mats.setdefault(k, len(mats)) for k in b.mats]); pp = np.array([0] + [pats.setdefault(k, len(pats) + 1) for k in b.pats])
        P = np.array(b.P) - [at[0], 0, at[1]]; q = np.array(b.Q); m = np.array(b.M); i = np.array(b.I)
        # vertices in the order of use, equal ones once
        raw = np.concatenate([np.round(P * 100), pp[q][:, None], np.round(np.array(b.N) * 127), mm[m][:, None], np.round(np.array(b.U) * 100), np.round(np.array(b.E) * 255)], 1).astype(np.int64)
        u, first, inv = np.unique(raw, axis=0, return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty(len(order), np.int64); rank[order] = np.arange(len(order)); i = rank[inv.reshape(-1)[i]]
        i = i[(i[:, 0] != i[:, 1]) & (i[:, 1] != i[:, 2]) & (i[:, 0] != i[:, 2])]; raw = raw[first[order]]; V.append(raw); I.append(i + off); off += len(raw)
    R = np.concatenate(V); lo = R[:, :3].min(0); hi = R[:, :3].max(0); assert (hi - lo).max() < 65535, 'too big'; R[:, :3] -= lo; ulo = R[:, 8:10].min(0); uspan = R[:, 8:10].max() - ulo.min()
    if (R[:, 8:10].max(0) - ulo).max() > 65535: raise SystemExit(f'{id}: uv too long')
    R[:, 8:10] -= ulo; I0, I1 = I
    head = dict(id=id, name=name, x=round(at[0] + lo[0] / 100, 2), y=round(lo[1] / 100, 2), z=round(at[1] + lo[2] / 100, 2), size=[round(float(v) / 100, 2) for v in hi - lo], ground=round(ground, 2), at=[round(v, 2) for v in at], uv=[int(v) for v in ulo], verts=len(R), far=len(V[0]), tris=[len(I0), len(I1)], flood=flood,
                mats=[MAT[k] + [1. if k == 'clock' else 2. if k in GLOW else 0.] for k in mats], pats=[list(k) for k in pats], refs=refs or [])
    box, roof = tops(lods[0], at); head['roof'] = box
    ix = lambda i: planes(np.ascontiguousarray(i.reshape(-1, 1)).astype('<i4'))
    body = planes(R[:, :4].astype('<u2')) + planes(R[:, 4:8].astype('i1')) + planes(R[:, 8:10].astype('<u2')) + planes(R[:, 10:13].astype('u1')) + ix(I0) + ix(I1) + planes(roof.reshape(-1, 1))
    h = json.dumps(head).encode(); os.makedirs(OUT, exist_ok=True); g = gzip.compress(struct.pack('<I', len(h)) + h + body, 9); open(OUT + id + '.bin.gz', 'wb').write(g)
    print(f'{id:16s} lod0 {len(I0):6d}  lod1 {len(I1):5d}  verts {len(R):6d}  gap {G0[0]:.2f} foot {G0[1]:.1f}/{G0[2]}  {len(g) / 1024:.0f} kB  top {hi[1] / 100:.1f}'); return head

def rows(w, spec, mat, u0=0., u1=None, o=0., base=None):
    """Storeys on a wall, from below: (y0, y1, bays, window width, sill above y0, height, arch, panes across, panes up, extra Pat arguments)."""
    u1 = w.L if u1 is None else u1
    for q in spec:
        y0, y1, n = q[:3]
        if not n: w.face(u0, u1, y0, y1, o, q[3] if len(q) > 3 else mat); continue
        ww, a, h, arch, px, py = q[3:9]; k = {**(base or {}), **(q[9] if len(q) > 9 else {})}; c = (u1 - u0) / n; ww = min(ww, c * .96); w.face(u0, u1, y0, y1, o, k.pop('mat', mat), Pat(c, y1 - y0, (c - ww) / 2, (c + ww) / 2, a, a + h, k.pop('depth', .35), arch, px, py, k.pop('fw', .07), k.pop('frame', (.07, .065, .06)), **k), n, 1)
