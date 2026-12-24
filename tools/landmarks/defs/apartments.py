# Two apartment houses on the south side of 500 South: Seasons at Library Square (310 E) and Moda Newhouse (540 E).
# Plan: OSM corrected by the lidar's edges; heights: lidar; roofs: NAIP; faces: videos watched in the player (ids in street_facts/east.json).
# Seasons: the north and west fronts are seen in full, of the south side only the west end. Its other faces and its court are plain walls.
# Moda: the north front is seen but for the west half of its west wing. All its other sides are plain walls.
from kit import *

# ---------------------------------------------------------------- shared
class Turned:
    """A wall frame turned a quarter to the right about (u0, v0): what is written on it reads downward."""
    def __init__(s, w, u0, v0): s.w, s.s, s.y0, s.u0, s.v0 = w, w.s, w.y0, u0, v0
    def p(s, u, v, o=0.): return s.w.p(s.u0 + v, s.v0 - u, o)
    def N(s, du=0., dv=0., do=1.): return s.w.N(dv, -du, do)
    def quad(s, q, n=None, mat=None, pat=None, uv=None, ao=None): return s.s.quad([s.p(*c) for c in q], n if n else None, mat, pat, uv if uv else [(c[0], c[1]) for c in q], ao)
    poly = Wall.poly; edge = Wall.edge; text = Wall.text
def cheek(w, u, y0, y1, o0, o1, e, mat, ao=None):
    """A wall that runs into the depth at u, seen from the side e (+1: from the right)."""
    w.quad([(u, y0, o0), (u, y0, o1), (u, y1, o1), (u, y1, o0)], w.N(e, 0, 0), mat, None, [(o0, y0), (o1, y0), (o1, y1), (o0, y1)], ao)
def flat(w, u0, u1, y, o0, o1, mat, down=False, ao=None): w.quad([(u0, y, o0), (u1, y, o0), (u1, y, o1), (u0, y, o1)], (0, -1 if down else 1, 0), mat, None, None, ao)
def bars(w, pts, y, h, mat, step=.15, r=.011, rail=.03):
    """An open railing along points (u, o): two rails and thin uprights."""
    if w.s.lod: return
    for (a, p), (c, q) in zip(pts[:-1], pts[1:]):
        L = math.hypot(c - a, q - p); n = w.N(-(q - p), 0, c - a) if abs(c - a) > .01 else w.N(1 if a > w.L / 2 else -1, 0, 0)
        for v0, v1 in ((y + .06, y + .10), (y + h - .05, y + h)): w.quad([(a, v0, p), (c, v0, q), (c, v1, q), (a, v1, p)], n, mat); w.quad([(a, v0, p - .001), (c, v0, q - .001), (c, v1, q - .001), (a, v1, p - .001)], tuple(-k for k in n), mat)
        m = max(1, round(L / step)); du, do = (c - a) / L * r, (q - p) / L * r
        for k in range(m + 1):
            t = k / m; u, o = a + (c - a) * t, p + (q - p) * t; w.quad([(u - du, y + .08, o - do), (u + du, y + .08, o + do), (u + du, y + h - .03, o + do), (u - du, y + h - .03, o - do)], n, mat); w.quad([(u - du, y + .08, o - do), (u + du, y + .08, o + do), (u + du, y + h - .03, o + do), (u - du, y + h - .03, o - do)], tuple(-k2 for k2 in n), mat)

# ---------------------------------------------------------------- Seasons at Library Square
mat('seasstucco', (.52, .495, .455), .85, 'plaster', 2.6, grime=.35); mat('seastaupe', (.225, .198, .183), .85, 'plaster', 2.6, grime=.35); mat('seaswhite', (.66, .66, .65), .5, 'none', 2., grime=.12)
mat('seasbrick', (.142, .096, .079), .92, 'brick', 2.2, grime=.45, alt=(.115, .079, .067), var=.35); mat('seascoping', (.070, .058, .053), .7, 'none', 2.); mat('seascap', (.10, .098, .10), .5, 'metal', 2., metal=.3)
mat('seasbar', (.055, .040, .032), .6, 'none', 2.); mat('seasrail', (.040, .038, .038), .5, 'none', 2.); mat('seaspanel', (.62, .575, .50), .8, 'plaster', 2.6, grime=.2); mat('seasdoor', (.075, .052, .044), .6, 'metal', 2., course=.55, block=9., joint=.02, js=.5)
mat('seassolar', (.022, .030, .055), .25, 'none', 2., course=1.0, block=1.65, joint=.05, js=.6, metal=.2, grime=.1); mat('seaspave', (.42, .34, .25), .9, 'concrete', 3.)
SB, SF = 4.85, 3.25; ST = SB + 4 * SF; SR = 18.1; SK = dict(frame=(.66, .66, .65), fw=.055, glass=(.42, .50, .50), mirror=.16, lit=.32, cool=.25, blinds=.6); HEAD = ST - .45      # podium, storey, top ceiling, roof, foot of the panel over the balconies
def swin(w, u, v, W, H, px=1, py=1, o=.02, **k): w.face(u - W / 2, u + W / 2, v, v + H, o, 'seaswhite', Pat(W, H, .04, W - .04, .04, H - .04, .08, 0, px, py, **{**SK, **k}), 1, 1)
def taupe(w, u0, u1, cols, o=0., W=1.05, px=1):
    """A recessed piece of wall from the podium to its low parapet; cols: the middles of its columns of windows."""
    e = [u0] + [(a + c) / 2 for a, c in zip(cols[:-1], cols[1:])] + [u1]
    for k, c in enumerate(cols): L = e[k + 1] - e[k]; w.face(e[k], e[k + 1], SB, ST, o, 'seastaupe', Pat(L, SF, c - W / 2 - e[k], c + W / 2 - e[k], .85, 2.45, .10, 0, px, 1, **SK), 1, 4)
    if not cols: w.face(u0, u1, SB, ST, o, 'seastaupe')
    w.face(u0, u1, ST, SR + .4, o, 'seastaupe'); w.box(u0, u1, SR + .4, SR + .5, o - .3, o + .05, 'seascap', sides=False)
def stack(w, u0, u1, d, D, out, y1=None):
    """Four balconies one over the other between u0 and u1; out: -1 or 1, the end that is open to the side over the depth d, 0: neither."""
    b = w.s; y1 = y1 or HEAD; L = u1 - u0; a = .30 if L > 3 else .25; W = min(2.1, L - .9); c = (u0 + u1) / 2 - .25 * (out or 0)
    w.face(u0, u1, SB, SB + 4 * SF, -D, 'seasstucco', Pat(L, SF, c - W / 2 - u0, c + W / 2 - u0, .10, 2.25, .08, 0, 2, 1, **SK), 1, 4, ao=.68)
    for u, e, k in ((u0, 1, -1), (u1, -1, 1)):
        if k == out: cheek(w, u, SB, y1, -D, -d, e, 'seasstucco', .6) if D > d + .01 else None
        else: cheek(w, u, SB, y1, -D, 0, e, 'seasstucco', [.6, .95, .95, .6])
    flat(w, u0, u1, y1, -D, 0, 'seasstucco', True, .55)
    for k in range(4):
        y = SB + k * SF
        if b.lod: w.face(u0, u1, y - .30, y, 0, 'seasstucco') if k else None; continue
        if k: flat(w, u0, u1, y - .30, -D, 0, 'seasstucco', True, .55); w.face(u0, u1, y - .30, y, 0, 'seasstucco')
        flat(w, u0, u1, y, -D, 0, 'slab', ao=.7)
        if out and k: cheek(w, u0 if out < 0 else u1, y - .30, y, -d, 0, out, 'seasstucco')
        P = [(u0 + .02, -.06), (u1 - .02, -.06)] if not out else [(u0 + .06, -d), (u0 + .06, -.06), (u1 - .02, -.06)] if out < 0 else [(u0 + .02, -.06), (u1 - .06, -.06), (u1 - .06, -d)]; bars(w, P, y, 1.05, 'seasrail')
    if out:
        u = u0 if out < 0 else u1 - .20; w.face(u, u + .20, SB, y1, 0, 'seasstucco'); cheek(w, u, SB, y1, -.20, 0, -1, 'seasstucco'); cheek(w, u + .20, SB, y1, -.20, 0, 1, 'seasstucco')
def sbay(w, u0, u1, dl, dr, wl, wr):
    """A pale bay that stands out: a corner stack of balconies at each end, plain wall between, a panel and a thin dark cap over all. dl, dr: how far it stands out at each side."""
    D = 1.55; stack(w, u0, u0 + wl, dl, D, -1); stack(w, u1 - wr, u1, dr, D, 1); t = 19.1
    w.face(u0 + wl, u1 - wr, SB, HEAD, 0, 'seasstucco'); w.face(u0, u1, HEAD, t, 0, 'seasstucco'); cheek(w, u0, HEAD, t, -dl, 0, -1, 'seasstucco'); cheek(w, u1, HEAD, t, -dr, 0, 1, 'seasstucco')
    for u, e, d in ((u0, -1, dl), (u1, 1, dr)): cheek(w, u, SR, t, -2.2, -d, e, 'seasstucco')
    w.quad([(u0, SR, -2.2), (u1, SR, -2.2), (u1, t, -2.2), (u0, t, -2.2)], w.N(0, 0, -1), 'seasstucco'); w.box(u0 - .15, u1 + .15, t, t + .16, -2.3, .22, 'seascap', always=True)
def tallwin(w, c, W, px, v0=1.35, H=2.45, o=0.):
    """The tall windows of the ground floor: white frames, a row of low panes at the foot."""
    f = .62; w.face(c - W / 2, c + W / 2, v0 + f, v0 + H, o + .02, 'seaswhite', Pat(W, H - f, .06, W - .06, .03, H - f - .06, .10, 0, px, 1, **{**SK, 'blinds': .2, 'lit': .5}), 1, 1)
    w.face(c - W / 2, c + W / 2, v0, v0 + f, o + .02, 'seaswhite', Pat(W, .62, .06, W - .06, .06, .56, .10, 0, px, 1, **{**SK, 'blinds': .2, 'lit': .5}), 1, 1)
NX = (-1034.1, -984.6); SW_ = -1034.1; RX = -1032.9; RZ = 656.3; ZN0 = 655.; ZS0 = 725.6
COURT = [(-1015.2, 676.), (-1008.3, 676.), (-1008.3, 673.2), (-1005.6, 673.2), (-1005.6, 694.), (-1006.8, 694.), (-1006.8, 705.4), (-1017.4, 705.4), (-1017.4, 676.)]
def seasons(b):
    b.m = 'seasstucco'; b.small = .8; b.floodf = lambda x, y, z, n: .10 * math.exp(-max(y, 0) / 5.) if z < 656 or x < -1032 else 0.
    E = [(-984.6, 655.9), (-984.6, 664.9), (-986.3, 664.9), (-986.3, 667.2), (-984.3, 667.2), (-984.3, 677.9), (-986.2, 677.9), (-986.2, 680.), (-985.2, 680.), (-985.2, 684.6), (-984.2, 684.6), (-984.2, 694.6), (-986., 694.6), (-986., 696.4), (-1000., 696.4), (-1000., ZS0)]
    # ---- north front (u runs from the east end to the 300 East corner)
    n = b.side(NX[0], ZN0, NX[1], 700., 'n'); U = lambda x: NX[1] - x; d = RZ - ZN0
    n.face(U(-984.6), U(-991.4), SB, ST, -.9, 'seastaupe', Pat(3.4, SF, .9, 2.5, .85, 2.45, .10, 0, 2, 1, **SK), 2, 4); n.face(U(-984.6), U(-991.4), ST, SR + .4, -.9, 'seastaupe'); n.box(U(-984.6), U(-991.4), SR + .4, SR + .5, -1.2, -.85, 'seascap', sides=False)
    sbay(n, U(-991.4), U(-1000.5), .9, .9, 2.4, 3.1)
    taupe(n, U(-1000.5), U(-1003.4), [U(-1001.9)], -.9); taupe(n, U(-1003.4), U(-1007.8), [U(-1005.4)], -d); cheek(n, U(-1003.4), SB, SR + .4, -d, -.9, 1, 'seastaupe')
    sbay(n, U(-1007.8), U(-1017.6), d, d, 2.5, 3.2)
    taupe(n, U(-1017.6), U(-1020.3), [U(-1018.75)], -d)
    # the pale wall beside the tower, its balconies, the tower's taupe corner with the great windows
    t = 18.95; u0, u1, u2, u3 = U(-1020.3), U(-1023.5), U(-1027.7), U(-1033.8)
    n.face(u0, u1, SB, t, 0, 'seasstucco'); cheek(n, u0, SB, t, -3., 0, -1, 'seasstucco'); n.box(u0 - .05, u1, t, t + .10, -.4, .06, 'seascap', always=True); n.quad([(u0, SR, -.35), (u1, SR, -.35), (u1, t, -.35), (u0, t, -.35)], n.N(0, 0, -1), 'seasstucco')
    stack(n, u1 + .15, u2 - .15, 0, 1.55, 0); n.face(u1, u1 + .15, SB, HEAD, 0, 'seasstucco'); n.face(u2 - .15, u2, SB, HEAD, 0, 'seasstucco'); n.face(u1, u2, HEAD, 18.5, 0, 'seasstucco')
    n.face(u2, u3, SB, 18.5, 0, 'seastaupe'); s0, s1 = u3 - .55 - 4.4, u3 - .55
    n.face(s0, s1, SB + .35, SB + 3 * SF + 2.95, .05, 'seaswhite', Pat(4.4, SF, .06, 4.34, .55, 2.50, .10, 0, 3, 1, **SK), 1, 4)
    # ---- west front (u runs from the 500 South corner southward)
    w = b.side(SW_, ZN0, -1000., ZS0, 'w'); V = lambda z: z - ZN0; r = RX - SW_
    w.face(0, V(661.7), SB, 18.5, -.3, 'seastaupe'); w.face(.85, 2.85, SB + .35, SB + 3 * SF + 2.95, -.25, 'seaswhite', Pat(2., SF, .06, 1.94, .55, 2.50, .10, 0, 2, 1, **SK), 1, 4)
    a, c = V(661.7), V(668.3); h = 21.85; w.face(a, c, SB, h, .1, 'seasstucco'); cheek(w, a, SB, h, -3.8, .1, -1, 'seasstucco'); cheek(w, c, SB, h, -3.8, .1, 1, 'seasstucco'); w.quad([(a, SR, -3.8), (c, SR, -3.8), (c, h, -3.8), (a, h, -3.8)], w.N(0, 0, -1), 'seasstucco'); w.box(a - .1, c + .12, h, h + .12, -3.9, .22, 'seascap', always=True)
    if not b.lod:
        for k in range(1, 4): swin(w, a + 1.05, SB + k * SF - .6, .45, 1.45, o=.12); swin(w, c - .85, SB + k * SF - SF + .95, .45, 1.45, o=.12)
    taupe(w, c, V(674.7), [V(672.9)], -r, .9)
    sbay(w, V(674.7), V(684.1), r, r, 3.1, 2.7); taupe(w, V(684.1), V(687.), [V(685.55)], -r, .9); sbay(w, V(687.), V(696.8), r, r, 3.2, 2.9)
    taupe(w, V(696.8), V(699.9), [V(698.35)], -r, .9); sbay(w, V(699.9), V(709.8), r, r, 3.2, 2.9); taupe(w, V(709.8), V(713.8), [V(711.8)], -r, .9); sbay(w, V(713.8), V(722.8), r, r, 3.1, 2.7); taupe(w, V(722.8), V(ZS0), [V(724.3)], -r, .5)
    # ---- ground floor: the podium stands in line with the bays
    P = [(NX[0], ZN0), (NX[1], ZN0)] + E[1:] + [(NX[0], ZS0)]; b.top(P, SB, 'roof')
    g0, g1, e0, e1 = U(-990.4), U(-998.4), U(-1018.1), U(-1022.4)
    n.face(0, g0, 0, SB, 0, 'seasstucco'); n.face(g1, e0, 0, SB, 0, 'seasstucco'); n.face(g0, g1, 3.5, SB, 0, 'seasstucco'); n.face(e0, e1, 3.45, SB, 0, 'seasstucco')
    for q0, q1, y, D, m in ((g0, g1, 3.5, 1.2, 'seasstucco'), (e0, e1, 3.45, 1.4, 'seasstucco')): cheek(n, q0, 0, y, -D, 0, 1, m, .7); cheek(n, q1, 0, y, -D, 0, -1, m, .7); flat(n, q0, q1, y, -D, 0, m, True, .5); flat(n, q0, q1, .02, -D, 0, 'slab', ao=.7)
    n.face(g0, g1, 0, 3.5, -1.2, 'seasstucco', ao=.7); n.face(g0 + .9, g1 - .9, 0, 2.95, -1.15, 'seasdoor', ao=.75)
    n.face(e0, e1, 0, 3.45, -1.4, 'seaswhite', Pat((e1 - e0) / 3, 3.45, .06, (e1 - e0) / 3 - .06, .10, 3.3, .08, 0, 1, 2, **{**SK, 'blinds': 0., 'lit': .7}), 3, 1, ao=.7)
    for x, W, px in ((-1004.4, 2.0, 2), (-1008.6, 2.7, 3), (-1013.7, 2.9, 3)): tallwin(n, U(x), W, px, .95, 2.75)
    q = V(ZS0); dd = 1.25; w.face(c, q - 2.4, dd, SB, 0, 'seasstucco'); w.face(c, q - 2.4, 0, dd, 0, 'seasbrick'); w.face(q - 2.4, q, 0, SB, .03, 'seasbrick'); w.box(c, q - 2.4, dd, dd + .08, 0, .05, 'seascoping', sides=False)
    for z, W, px in ((673.1, 3.3, 4), (677.6, 2., 2), (681.6, 2., 2), (685.55, 3.3, 4), (690., 2., 2), (694., 2., 2), (698.35, 3.3, 4), (703., 2., 2), (707., 2., 2), (711.8, 3.3, 4), (716.3, 2., 2), (721., 2., 2)): tallwin(w, V(z), W, px, dd + .1)
    # a white doorway next to the brick corner
    k = V(669.95); w.box(k - 1.05, k + 1.05, 0, 3.45, 0, .22, 'seaswhite', front=False, always=False); w.face(k - 1.05, k + 1.05, 0, 3.45, .22, 'seaswhite', Pat(2.1, 3.45, .5, 1.6, .05, 2.3, .15, 0, 1, 1, **{**SK, 'lit': .8, 'blinds': 0.})); w.box(k - 1.3, k + 1.3, 3.45, 3.7, 0, .95, 'seaswhite')
    # the brick corner, one storey, stands a little before the walls above it
    x0, x1, z0, z1, o = -1034.5, -1022.4, 654.65, 668.45, 5.0; R = rect(x0, z0, x1, z1); bn, be, bs, bw = [b.side(x0, z0, x1, z1, s) for s in 'nesw']
    for p in (bn, be, bs, bw): p.face(0, p.L, 0, o, 0, 'seasbrick') if p is not be and p is not bs else None
    be.face(be.L - 1.8, be.L, 0, o, 0, 'seasbrick'); bs.face(0, .45, 0, o, 0, 'seasbrick'); b.moulding(R, o, [(0, -.16), (.07, -.16), (.07, 0.), (-.5, 0.)], 'seascoping') if not b.lod else None
    b.top(rect(x0, z0, x1, ZN0 + .05), o, 'seascoping'); b.top(rect(x0, z0, SW_ + .35, z1), o - .003, 'seascoping')
    tallwin(bn, bn.L - 2.95, 4.4, 3, .75, 3.05); tallwin(bn, bn.L - 8.2, 2.5, 2, .75, 3.05)
    swin(bw, 2.35, .75, 1.95, 3.05, 2, 1, .02, blinds=1., lit=.2); swin(w, a + 1.05, 5.02, .45, .53, o=.12) if not b.lod else None
    # ---- the lantern on the corner
    lx0, lx1, lz0, lz1, y0, y1 = -1033.8, -1023.5, 655., 663.4, 18.5, 22.15
    for s in 'nesw':
        l = b.side(lx0, lz0, lx1, lz1, s); L = l.L if s != 'w' else 661.7 - lz0; l.face(0, L, y0 if s in 'nw' else SR, y1, 0, 'seaspanel'); m = 3 if s in 'ns' else 2
        if b.lod: continue
        for v, t in ((y0, .16), (y0 + 1.2, .13), (y0 + 2.35, .13)): l.box(0, L, v, v + t, 0, .07, 'seasbar', always=True)
        for j in range(m + 1):
            u = .1 + (L - .2) * j / m; l.box(u - .10, u + .10, y0, y1, 0, .09, 'seasbar', always=True)
            for q in (-1, 1):
                if .3 < u + q * .34 < L - .2: l.box(u + q * .34 - .05, u + q * .34 + .05, y0 + 2.48, y1, 0, .08, 'seasbar', always=True)
    b.extrude(rect(lx0 - .95, lz0 - .95, lx1 + .95, lz1 + .95), y1, y1 + .30, 'seascap', 'roofdark'); b.top(rect(lx0 - .95, lz0 - .95, lx1 + .95, lz1 + .95), y1, 'seaspanel', down=True, ao=.6)
    # ---- the sides nobody has seen: plain walls on the lidar's outline; of the south side the west end is known (brick, a doorway for cars, pale wall above)
    for (xa, za), (xb, zb) in zip(E[:-1], E[1:]): p = b.wall((xa, za), (xb, zb)); p.face(0, p.L, 0, SR + .4, 0, 'seasstucco')
    p = b.wall((NX[1], ZN0), (NX[1], 655.9)); p.face(0, p.L, 0, SB, 0, 'seasstucco')
    S = b.side(SW_, 700., -1000., ZS0, 's'); S.face(r, S.L, SB, SR + .4, 0, 'seasstucco'); q0, q1 = 6.6, 11.6; S.face(0, 6.2, 0, SB, 0, 'seasbrick'); S.face(6.2, q0, 0, SB, 0, 'seasstucco'); S.face(q1, S.L, 0, SB, 0, 'seasstucco'); S.face(q0, q1, 2.9, SB, 0, 'seasstucco')
    S.face(q0, q1, 0, 2.9, -.35, 'machine', ao=.75); cheek(S, q0, 0, 2.9, -.35, 0, 1, 'seasstucco', .7); cheek(S, q1, 0, 2.9, -.35, 0, -1, 'seasstucco', .7); flat(S, q0, q1, 2.9, -.35, 0, 'seasstucco', True, .6); S.box(0, S.L, SB - .1, SB, 0, .04, 'seascoping', sides=False)
    # ---- roof, court, sun panels, machines
    top = [(RX, ZN0 + .9), (-1020.3, ZN0 + .9), (-1020.3, RZ), (-1003.4, RZ), (-1003.4, 655.9)] + E + [(RX, ZS0)]; b.top(top, SR, 'roofwhite', holes=[COURT[::-1]])
    for i, p in enumerate(b.walls(E + [(-1032.9, ZS0)])[:len(E)]): p.quad([(0, SR, -.3), (p.L, SR, -.3), (p.L, SR + .4, -.3), (0, SR + .4, -.3)], p.N(0, 0, -1), 'seasstucco') if not b.lod else None; p.box(0, p.L, SR + .4, SR + .5, -.3, .05, 'seascap', sides=False, always=True)
    C = cw(COURT); b.top(C, SB + .02, 'seaspave')
    for i in range(len(C)):
        (xa, za), (xb, zb) = C[i], C[(i + 1) % len(C)]; p = b.wall((xb, zb), (xa, za)); p.face(0, p.L, SB, SR, 0, 'seasstucco', ao=[.55, .55, 1., 1.])
    px = [(1512, 138, 1592, 160), (1560, 160, 1598, 196), (1632, 137, 1666, 158), (1598, 200, 1668, 217), (1390, 200, 1445, 220), (1365, 222, 1415, 268), (1470, 196, 1520, 216), (1365, 313, 1445, 350), (1572, 262, 1612, 290), (1632, 262, 1668, 285), (1580, 308, 1668, 332), (1412, 392, 1452, 424), (1375, 405, 1410, 440), (1600, 368, 1668, 392), (1408, 458, 1432, 485), (1368, 488, 1450, 535), (1515, 488, 1552, 530), (1405, 567, 1482, 600), (1532, 565, 1567, 602)]
    for a, c, e, f in px:
        x0, x1, z0, z1 = [-1060 + (k - 1143) / 7.14 for k in (a, e)] + [640 + (k - 10) / 7.14 for k in (c, f)]; b.box((x0 + x1) / 2, SR, (z0 + z1) / 2, x1 - x0, .30, z1 - z0, 'seaswhite', 'seassolar')
    for x, z, ww, dd2, hh in ((-1000.4, 717., 1.8, .8, 3.), (-985.8, 669., 2.2, 1.6, 1.9), (-1011.8, 663.7, 2., 1.4, 2.4), (-1022., 690., 1.4, 1.4, 1.1), (-1006., 720., 1.4, 1.4, 1.1)): b.box(x, SR, z, ww, hh, dd2, 'machine')

# ---------------------------------------------------------------- Moda Newhouse
mat('modabrick', (.060, .053, .054), .9, 'brick', 2.2, grime=.35, alt=(.078, .069, .069), var=.35); mat('modasoldier', (.082, .074, .075), .9, 'none', 2., course=9., block=.10, joint=.012, js=.6); mat('modawhite', (.58, .585, .59), .8, 'plaster', 2.6, course=3.25, block=4.4, joint=.02, js=.30, grime=.25)
mat('modatrim', (.63, .635, .64), .6, 'none', 2., grime=.15); mat('modapanel', (.47, .49, .51), .4, 'none', 2., course=9., block=.42, joint=.012, js=.35); mat('modarail', (.030, .032, .037), .4, 'none', 2.); mat('modaconc', (.36, .355, .335), .85, 'concrete', 3., course=.6, block=2.4, joint=.012, js=.25)
mat('modacopper', (.36, .115, .045), .45, 'none', 1.); mat('modateal', (.018, .075, .115), .6, 'none', 1.); mat('modahedge', (.060, .105, .035), .95, 'grass', 1.4); mat('modarose', (.42, .36, .25), .95, 'grass', .7)
MY, MF = .55, 3.25; MR = 13.5; MK = dict(frame=(.68, .685, .69), fw=.07, glass=(.42, .47, .48), mirror=.16, lit=.32, cool=.25, blinds=.75); MF_ = lambda k: MY + k * MF
def mwin(w, c, v, W, H, px=2, py=1, o=.02, **k): w.face(c - W / 2, c + W / 2, v, v + H, o, 'modatrim', Pat(W, H, .05, W - .05, .05, H - .05, .10, 0, px, py, **{**MK, **k}), 1, 1)
def bond(w, u0, u1, v, o=0., h=.32):
    """A course of bricks on end, a finger proud of the wall."""
    if not w.s.lod: w.box(u0, u1, v, v + h, o, o + .02, 'modasoldier', bottom=False, sides=False, always=True)
def strip(w, c, W, f0, f1, o):
    """The tall window of the wings: in each storey two high lights over two low ones, pale metal between the storeys."""
    for k in range(f0, f1):
        y = MF_(k); w.face(c - W / 2, c + W / 2, y + .62, y + 2.62, o + .05, 'modatrim', Pat(W, 2.0, .08, W - .08, .08, 1.95, .10, 0, 2, 1, **MK), 1, 1); w.face(c - W / 2, c + W / 2, y + .05, y + .62, o + .05, 'modatrim', Pat(W, .57, .08, W - .08, .06, .50, .10, 0, 2, 1, **MK), 1, 1) if not w.s.lod else w.face(c - W / 2, c + W / 2, y + .05, y + .62, o + .05, 'modatrim')
        if k < f1 - 1: w.face(c - W / 2, c + W / 2, y + 2.62, y + MF + .05, o + .035, 'modapanel')
    if not w.s.lod: cheek(w, c - W / 2, MF_(f0) + .05, MF_(f1 - 1) + 2.62, o, o + .05, -1, 'modatrim'); cheek(w, c + W / 2, MF_(f0) + .05, MF_(f1 - 1) + 2.62, o, o + .05, 1, 'modatrim'); w.box(c - W / 2 - .04, c + W / 2 + .04, MF_(f1 - 1) + 2.62, MF_(f1 - 1) + 2.70, o, o + .07, 'modatrim')
CORN = [(0, -1.0), (.06, -1.0), (.06, -.84), (0, -.84), (0, -.34), (.16, -.30), (.16, -.20), (.34, -.16), (.34, 0.), (0, 0.)]
def moda(b):
    b.m = 'modawhite'; b.small = .7; b.floodf = lambda x, y, z, n: .10 * math.exp(-max(y, 0) / 5.) if z < 665 else 0.
    zw, zc = 662.4, 664.2; xe0, xe1, xw0, xw1 = -445.5, -434.5, -467., -456.1; xm0, xm1 = -441.6, -435.1; tb = MF_(3) + .12; tb2 = MF_(2) + .12; t = 14.7; tc = 13.95
    n = b.side(xw0, zw, xe1, 700., 'n'); U = lambda x: xe1 - x
    # ---- east wing: a brick block three storeys high before the white wall, and a narrower part with brick for two storeys
    a, c = U(xm1), U(xm0); m = (a + c) / 2; n.face(0, U(xe0), tb2, t, 0, 'modawhite'); n.face(0, a, 0, tb2, 0, 'modawhite'); n.face(c, U(xe0), 0, tb2, .04, 'modabrick')
    n.box(a, c, 0, tb, 0, .32, 'modabrick', 'modasoldier', bottom=False, always=True); strip(n, m, 2.0, 0, 3, .32); mwin(n, m, tb + .02, 2.25, 1.75)
    for k in (1, 2): bond(n, a, m - 1., MF_(k) - .35, .32); bond(n, m + 1., c, MF_(k) - .35, .32)
    n.box(a - .04, c + .04, tb - .14, tb + .03, .28, .36, 'modasoldier', bottom=False, always=False); n.box(a - .04, c + .04, tb, tb + .06, 0, .37, 'modasoldier', always=True); n.box(c, U(xe0) + .02, tb2, tb2 + .10, 0, .09, 'modasoldier', always=True); bond(n, c, U(xe0), MF_(1) - .35, .04)
    q = c + .75
    strip(n, q, 1.15, 0, 2, .04); [mwin(n, q, MF_(k) + .75, 1.2, 1.55) for k in (2, 3)]
    v0, v1, k0, k1 = MF_(2) + .75, MF_(3) + 1.95, c + 1.85, c + 3.35                       # the letting banner (its telephone number is left out)
    if not b.lod:
        n.box(k0, k1, v0, v1, .0, .03, 'modateal', always=True); T = Turned(n, (k0 + k1) / 2 + .02, (v0 + v1) / 2 + .55); T.text('LEASING', 0., 0., .42, .03, .045, 'modatrim', 'Bahnschrift')
        n.text('MODA', (k0 + k1) / 2, v0 + .42, .27, .03, .045, 'modacopper', 'Bahnschrift'); n.text('NEWHOUSE', (k0 + k1) / 2, v0 + .18, .13, .03, .045, 'modatrim', 'Bahnschrift')
    cheek(n, U(xe0), 0, tb2, zw - zc, .04, 1, 'modabrick'); cheek(n, U(xe0), tb2, t, zw - zc - 3., 0, 1, 'modawhite')
    # ---- west wing, from the user's own panorama (24 December): two pairs of windows and an inset balcony on every floor, the middle pair a tall strip through the two brick storeys, a glazed door under the balconies
    g, h = U(xw1), U(xw0); c1, c2, v0, W = g + 1.95, g + 5.25, g + 7.65, 1.95; v1 = v0 + W; D = 1.35
    for u0, u1 in ((g, v0), (v1, h)): n.face(u0, u1, tb2, t, 0, 'modawhite'); n.face(u0, u1, 0, tb2, .04, 'modabrick'); n.box(u0 - .02 if u0 == g else u0, u1, tb2, tb2 + .10, 0, .09, 'modasoldier', always=True)
    n.face(v0, v1, 0, MF_(1) - .28, .04, 'modabrick'); n.face(v0, v1, MF_(4) - .45, t, 0, 'modawhite')
    for k in (2, 3): [mwin(n, u, MF_(k) + .75, 1.75, 1.6) for u in (c1, c2)]
    [mwin(n, c1, MF_(k) + .7, 1.75, 1.7, o=.06) for k in (0, 1)]; strip(n, c2, 2.05, 0, 2, .04); mwin(n, (v0 + v1) / 2, MY - .3, 1.8, 2.6, 2, 2, .07, blinds=0., lit=.7)
    bond(n, g, c2 - 1.03, MF_(1) - .35, .04); bond(n, c2 + 1.03, v0, MF_(1) - .35, .04)
    for y0, y1, mm in ((MF_(1) - .28, tb2, 'modabrick'), (tb2, MF_(4) - .45, 'modawhite')): cheek(n, v0, y0, y1, -D, .04, 1, mm, [.55, .9, .9, .55]); cheek(n, v1, y0, y1, -D, .04, -1, mm, [.55, .9, .9, .55])
    for k in (1, 2, 3):
        y = MF_(k); n.face(v0, v1, y, min(y + MF, MF_(4) - .45), -D, 'modabrick' if k < 2 else 'modawhite', Pat(W, min(MF, MF_(4) - .45 - y), .3, W - .2, .05, 2.2, .08, 0, 2, 1, **{**MK, 'blinds': .4}), 1, 1, ao=.65); n.box(v0 - .05, v1 + .05, y - .28, y, 0, .12, 'modatrim', always=True); flat(n, v0, v1, y, -D, 0, 'slab', ao=.7); flat(n, v0, v1, y - .28, -D, 0, 'modatrim', True, .5)
        if b.lod: n.face(v0, v1, y + .1, y + 1.05, .07, 'modarail'); continue
        for a_, c_, o_ in ((y + .10, y + .97, .07), (y + 1.0, y + 1.06, .10)): n.box(v0 - .04, v1 + .04, a_, c_, o_ - .03, o_, 'modarail', always=True)
    flat(n, v0, v1, MF_(4) - .45, -D, 0, 'modawhite', True, .5); cheek(n, g, 0, tb2, zw - zc, .04, -1, 'modabrick'); cheek(n, g, tb2, t, zw - zc - 3., 0, -1, 'modawhite')
    # ---- the middle, set back: brick for three storeys, a stack of balconies at each end
    r = b.side(xw1, zc, xe0, 700., 'n'); L = r.L; e, W = 1.05, 2.05; I = [(0, e), (L - e, L)]; M = (e + W, L - e - W)
    for u0, u1 in I + [M]: r.face(u0, u1, 0, tb, 0, 'modabrick'); r.face(u0, u1, tb, tc, 0, 'modawhite'); bond(r, u0, u1, tb - .28); r.box(u0, u1, tb, tb + .06, 0, .04, 'modasoldier', sides=False)
    for u0 in (e, L - e - W):
        u1 = u0 + W; r.face(u0, u1, 0, MF_(1) - .28, 0, 'modabrick'); mwin(r, (u0 + u1) / 2, MY + .35, W - .1, 2.35, 2, 2, blinds=.1, lit=.6); r.face(u0, u1, MF_(4) - .45, tc, 0, 'modawhite'); D = 1.35
        for y0, y1, mm in ((MF_(1) - .28, tb, 'modabrick'), (tb, MF_(4) - .45, 'modawhite')): cheek(r, u0, y0, y1, -D, 0, 1, mm, [.55, .9, .9, .55]); cheek(r, u1, y0, y1, -D, 0, -1, mm, [.55, .9, .9, .55])
        for k in (1, 2, 3):
            y = MF_(k); r.face(u0, u1, y, min(y + MF, MF_(4) - .45), -D, 'modabrick' if k < 3 else 'modawhite', Pat(W, min(MF, MF_(4) - .45 - y), .35, W - .25, .05, 2.15, .08, 0, 2, 1, **{**MK, 'blinds': .4}), 1, 1, ao=.65)
            r.box(u0 - .16, u1 + .16, y - .28, y, 0, .48, 'modatrim', always=True); flat(r, u0, u1, y, -D, 0, 'slab', ao=.7)
            if k: flat(r, u0, u1, y - .28, -D, 0, 'modatrim', True, .5)
            if b.lod: r.face(u0 - .1, u1 + .1, y + .1, y + 1.05, .42, 'modarail'); continue
            for v, vv, oo in ((y + .10, y + .97, .40), (y + 1.0, y + 1.06, .43)): r.box(u0 - .10, u1 + .10, v, vv, oo - .03 if oo < .42 else .37, oo, 'modarail', always=True)
            for u, s_ in ((u0 - .10, -1), (u1 + .10, 1)): cheek(r, u, y + .10, y + 1.06, 0, .40, s_, 'modarail'); cheek(r, u - s_ * .02, y + .10, y + 1.06, 0, .40, -s_, 'modarail')
        flat(r, u0, u1, MF_(4) - .45, -D, 0, 'modawhite', True, .5)
    C = (M[0] + M[1]) / 2
    for k in (1, 2, 3): mwin(r, C, MF_(k) + .85, 1.65, 1.45)
    # ---- the portal: two broad piers, a beam with the name, a second opening, a stepped cornice
    P0, P1, pw, O = C - 2.5, C + 2.5, 1.1, zc - 662.15; y = lambda v: MY + v
    for u in (P0, P1 - pw): r.box(u, u + pw, 0, y(5.85), 0, O, 'modatrim', bottom=False, top=0, always=True)
    r.box(P0, P1, y(5.85), y(6.55), 0, O, 'modatrim', always=True); r.box(P0 - .10, P1 + .10, y(6.45), y(6.62), 0, O + .10, 'modatrim', always=False); r.box(P0 - .22, P1 + .22, y(6.62), y(6.90), 0, O + .22, 'modatrim', always=True)
    r.box(P0 + pw, P1 - pw, y(2.95), y(3.95), 0, O - .05, 'modatrim', always=True); r.box(P0 + pw - .25, P1 - pw + .25, y(2.98), y(4.0), O - .05, O + .14, 'modatrim', always=True)
    if not b.lod:
        oo = O + .14; r.text('MODA', C - .78, y(3.28), .40, oo, oo + .05, 'modacopper', 'Bahnschrift'); r.text('NEWHOUSE', C + .74, y(3.40), .215, oo, oo + .05, 'modacopper', 'Bahnschrift'); r.box(C + .08, C + 1.40, y(3.28), y(3.325), oo, oo + .04, 'modacopper', always=True)
        for u in (P0 + pw / 2, P1 - pw / 2): r.box(u - .11, u + .11, y(1.75), y(2.12), O, O + .13, 'steel', always=True)
    r.face(C - .95, C + .95, MY, y(2.30), .03, 'steel', Pat(1.9, 2.3, .06, 1.84, .06, 2.24, .08, 0, 3, 1, **{**MK, 'frame': (.10, .095, .09), 'blinds': 0., 'lit': 1.}), 1, 1); mwin(r, C - .05, y(.05), .95, 2.2, 1, 1, .05, blinds=0., lit=1.)
    # ---- the other sides, never seen: plain walls on the lidar's outline
    Q = [(xw0, zw), (xw1, zw), (xw1, zc), (xe0, zc), (xe0, zw), (xe1, zw), (xe1, 684.), (-432.1, 684.), (-432.1, 701.4), (-455., 701.4), (-455., 721.), (-464.7, 721.), (-464.7, 706.2), (-463.6, 706.2), (-463.6, 703.6), (-466.7, 703.6), (-466.7, 689.2), (-458.2, 689.2), (-458.2, 681.7), (-467., 681.7)]
    for i, (p, k) in enumerate(zip(Q, Q[1:] + Q[:1])):
        if i > 4: w = b.wall(p, k); w.face(0, w.L, 0, tc, 0, 'modawhite')
        if i == len(Q) - 1:                                                             # to the west (the panorama): the brick goes round the corner for 7.5 m, three rows of small windows
            L = w.L; Y = (lambda z: z) if w.a[1] < w.a[1] + 1 and abs(w.a[1] - zw) < .1 else (lambda z: L - z); e0, e1 = sorted((Y(0.), Y(7.5))); w.face(e0, e1, 0, tb2, .04, 'modabrick'); w.box(e0, e1, tb2, tb2 + .10, 0, .09, 'modasoldier', always=True)
            for z, k, W_, H_, up, px in [(2., 3, .8, 1.6, .75, 1), (2., 2, .8, 1.6, .75, 1), (2., 1, .8, 1.6, .75, 1), (2., 0, 1.1, 2.3, .1, 1), (5.2, 1, .7, .9, 1.2, 1), (5.2, 0, .7, .9, 1.2, 1)] + [(11., k, 1.7, 1.6, .75, 2) for k in (1, 2, 3)] + [(17.8, k, .8, .9, 1.2, 1) for k in (0, 1, 2)]: mwin(w, Y(z), MF_(k) + up, W_, H_, px, 1, .06 if k < 2 and z < 7.5 else .02)
    b.top(Q, MR, 'roofwhite'); b.parapet(Q, MR, tc - MR, .3, 'modatrim')
    for x0, x1 in ((xe0, xe1), (xw0, xw1)):                                       # the raised parapets of the wings, with their cornice
        R = rect(x0, zw, x1, zc + 3.); b.parapet(R, MR, t - MR, .3, 'modawhite'); b.moulding(R, t, CORN, 'modatrim', edges=(0, 1, 3)) if not b.lod else b.moulding(R, t, [(0, -.3), (.34, -.3), (.34, 0), (0, 0)], 'modatrim', edges=(0, 1, 3)); w = b.side(x0, zw, x1, zc + 3., 's'); w.face(0, w.L, MR, t, 0, 'modawhite')
        w = b.side(x0, zw, x1, zc + 3., 'e' if x0 == xe0 else 'w'); w.face(0, w.L, tc, t, 0, 'modawhite')
    b.moulding([(xw1, zc), (xe0, zc)], tc, [(0, -.22), (.12, -.18), (.12, 0.), (0, 0.)], 'modatrim', closed=False) if not b.lod else None
    for x, z in ((-465.9, 678.), (-465.2, 705.)): b.box(x, MR, z, 1.6, 1.7, 1.6, 'machine')
    # ---- the forecourt: a terrace, three broad steps on the entrance's axis, concrete planters with roses, steel handrails
    ax = xe0 - C; zt = 656.4; b.extrude([(xw0, zt), (ax - 1.45, zt), (ax - 1.45, zt + .05), (ax + 1.45, zt + .05), (ax + 1.45, zt), (xe1, zt), (xe1, zw), (xe0, zw), (xe0, zc), (xw1, zc), (xw1, zw), (xw0, zw)], -.3, MY, 'modaconc', 'modaconc')
    if b.lod: return
    for k in range(3): b.extrude(rect(ax - 1.45, zt - .38 * (3 - k), ax + 1.45, zt + .06), -.3, MY - .16 * (3 - k), 'modaconc', 'modaconc')
    for x0, x1 in ((ax + 1.5, xe1 + .3), (xw0 - .3, ax - 1.5)):
        z0, z1, y1 = zt - 1.15, zt + 1.25, 1.10; b.extrude(rect(x0, z0, x1, z1), -.4, y1, 'modaconc', None)
        q = grow(rect(x0, z0, x1, z1), -.22); o = cw(rect(x0, z0, x1, z1))
        for i in range(4): j = (i + 1) % 4; b.quad([(o[i][0], y1, o[i][1]), (o[j][0], y1, o[j][1]), (q[j][0], y1, q[j][1]), (q[i][0], y1, q[i][1])], (0, 1, 0), 'modaconc')
        X0, X1, Z0, Z1 = q[0][0], q[1][0], q[0][1], q[2][1]; b.extrude(rect(X0 + .05, Z0 + .05, X1 - .05, Z1 - .05), y1 - .1, y1 + .16, 'modahedge', 'modahedge')   # (the roses on it are real leaves: city/trolley_edge.py)
    for s in (-1, 1):
        x = ax + s * 1.32; b.bar((x, -.1, zt - 1.05), (x, .82, zt - 1.05), .02, 'steel'); b.bar((x, MY, zt + .25), (x, MY + .92, zt + .25), .02, 'steel'); b.bar((x, .82, zt - 1.05), (x, MY + .92, zt + .25), .02, 'steel')

LANDMARKS = [
    dict(id='seasons_library_square', name='Seasons at Library Square', at=(-1009., 690.), ground=1299.6, fn=seasons, flood=(1., .86, .66), refs=[(-1024, 652, 1299.6), (-1036.5, 664, 1299.6)], skip=[415862616], clear=[[[-1036., 653.4], [-982.6, 653.4], [-982.6, 698.], [-998.6, 698.], [-998.6, 727.4], [-1036., 727.4]]], outline=[rect(-1034.5, 654.6, -984.3, 696.4), rect(-1034.1, 696.4, -1000., 725.6)]),
    dict(id='moda_newhouse', name='Moda Newhouse', at=(-450., 690.), ground=1307.1, fn=moda, flood=(1., .90, .76), refs=[(-450, 652, 1307.18), (-460, 654, 1307.1)], skip=[593162254], clear=[[[-469., 660.8], [-431.8, 660.8], [-430.4, 683.], [-430.4, 702.8], [-453.2, 702.8], [-453.2, 722.6], [-467., 722.6], [-469., 704.]]], outline=[rect(-467., 662., -434.5, 684.), rect(-466.7, 684., -432.1, 701.4), rect(-464.7, 701.4, -455., 721.)])]
