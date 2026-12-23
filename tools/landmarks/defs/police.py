# Salt Lake City Public Safety Building (GSBS Architects, 2013), 475 South 300 East: police and fire headquarters.
# Heights and plan: lidar, OSM parts. Hidden sizes (set-back of the stone walls, ribbon windows, leaning columns, soffit) were read from two photos whose cameras were solved
# against lidar corners: "Salt Lake City, Utah (2021) - 177/178.jpg" (Another Believer, CC BY-SA 4.0). Plaza side: "Entrance to Salt Lake City Public Safety Building, Aug 17.jpg"
# and "... sign, Aug 17.jpg" (An Errant Knight, CC BY-SA 4.0). Words on materials: Architect Magazine, Metal Construction News. y = 0 is the plaza, 1301.975 m.
# Not seen in any source: the east side (service court); it repeats the stone bands of the south side.
import kit
from kit import *
mat('ps_stone', (.35, .325, .31), .8, 'concrete', 3., course=.45, block=1.5, joint=.012, js=.45, grime=.3, alt=(.29, .265, .25), var=.5)
mat('ps_metal', (.52, .52, .51), .42, 'none', 3., course=1.5, block=3., joint=.018, js=.35, metal=.25, grime=.15)          # Mica Platinum panels: fascia, soffit
mat('ps_soffit', (.35, .365, .385), .5, 'none', 3., course=1.5, block=1.5, joint=.02, js=.45, metal=.15, grime=.15)
mat('ps_steel', (.60, .585, .54), .5, 'none', 3., grime=.15); mat('ps_mullion', (.50, .52, .53), .4, 'none', 3., metal=.3, grime=.1)
mat('ps_pv', (.035, .05, .085), .3, 'none', 2., course=1.0, block=1.7, joint=.05, js=-.6); mat('ps_pvglass', (.05, .065, .085), .25, 'none', 2., course=.62, block=1.05, joint=.13, js=-.9)
mat('ps_under', (.20, .22, .22), .6, 'none', 2., course=.62, block=1.05, joint=.13, js=-.9, alt=(.30, .33, .33), var=.4); mat('ps_conc', (.36, .35, .325), .85, 'concrete', 3., course=2.4, block=2.4, joint=.02, js=.3)
mat('ps_chrome', (.75, .77, .80), .12, 'none', 9., js=0., metal=1., grime=0.); mat('ps_wire', (.36, .345, .32), .5, 'none', 3., metal=.3)

MAIN = [(-1027.1, 559.6), (-1012.8, 562.9), (-1004.7, 564.5), (-1002.4, 564.6), (-999.6, 564.0), (-997.1, 562.5), (-995.3, 560.9), (-994.0, 559.2), (-993.2, 557.3), (-992.4, 555.2), (-991.9, 552.9), (-991.2, 551.2)]     # the S-curve on the plaza
UP4 = MAIN + [(-990.5, 550.3), (-988.6, 548.4), (-986.9, 547.2), (-985.0, 546.2), (-983.0, 545.5), (-980.5, 545.4), (-951.6, 545.4)]
UP3 = MAIN + [(-990.6, 549.0), (-990.7, 547.5), (-990.7, 545.7), (-990.5, 543.8), (-989.9, 542.0), (-988.9, 539.9), (-987.6, 538.3), (-986.3, 537.2), (-984.5, 536.1), (-982.9, 535.5), (-981.0, 535.1), (-954.4, 535.1)]
UP2 = MAIN + [(-990.6, 549.0), (-990.7, 547.5), (-991.1, 545.6), (-991.8, 543.6), (-993.0, 541.5), (-994.1, 539.2), (-994.6, 536.9), (-994.7, 534.2), (-994.6, 532.2), (-994.1, 530.0), (-993.0, 527.7), (-991.6, 525.5), (-989.9, 523.8), (-988.0, 522.4), (-984.9, 520.9), (-981.6, 520.3), (-954.4, 520.3)]
WX, SZ, EX = -1027.1, 600.0, -951.6; TOP, SOF = 19.0, 17.9
G = dict(glass=(.30, .50, .60), mirror=.44, frame=(.42, .44, .45), fw=.055, lit=.35, cool=.5, blinds=.15, room=1)

def out(path, d, ends=(None, None)):
    """An open line moved outward (outside is (dz, -dx)); the ends slide along x = const if given."""
    n = len(path); r = []
    for i, p in enumerate(path):
        a, c = path[max(0, i - 1)], path[min(n - 1, i + 1)]; ns = []
        for u, v in ((a, p), (p, c)):
            l = math.hypot(v[0] - u[0], v[1] - u[1])
            if l > 1e-6: ns.append(((v[1] - u[1]) / l, -(v[0] - u[0]) / l))
        nx, nz = sum(q[0] for q in ns) / len(ns), sum(q[1] for q in ns) / len(ns); k = max(nx * nx + nz * nz, .3); q = [p[0] + nx * d / k, p[1] + nz * d / k]
        e = ends[0] if i == 0 else ends[1] if i == n - 1 else None
        if e is not None and abs(ns[0][1]) > .1: q[1] += (e - q[0]) * -ns[0][0] / ns[0][1]; q[0] = e
        r.append(tuple(q))
    return r

def skin(b, path, y0, y1, o0, o1, mt, pat=None, ends=(None, None)):
    """A leaning band along an open line: o0 out at y0, o1 out at y1; smooth round the curve."""
    A, C = out(path, o0, ends), out(path, o1, ends); n = len(path); run = [0.]; lean = (o0 - o1) / (y1 - y0) if y1 > y0 else 0
    for i in range(1, n): run.append(run[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))
    seg = [((path[i + 1][1] - path[i][1]) / (run[i + 1] - run[i]), -(path[i + 1][0] - path[i][0]) / (run[i + 1] - run[i])) for i in range(n - 1)]; nn = []
    for i in range(n):
        q = [seg[k] for k in (i - 1, i) if 0 <= k < n - 1 and run[k + 1] - run[k] < 6] or [seg[min(i, n - 2)]]; x, z = sum(s[0] for s in q), sum(s[1] for s in q); l = math.sqrt(x * x + z * z) or 1; k = 1 / math.sqrt(1 + lean * lean); nn.append((x / l * k, lean * k, z / l * k))
    T = run[-1]; k = 1. if pat is None else max(1, round(T / pat.r[0])) * pat.r[0] / T; h = math.hypot(y1 - y0, o1 - o0)
    if pat is not None: h = pat.r[1] * max(1, round(h / pat.r[1]))
    for i in range(n - 1):
        long = run[i + 1] - run[i] >= 6; m = (seg[i][0] / math.sqrt(1 + lean * lean), lean / math.sqrt(1 + lean * lean), seg[i][1] / math.sqrt(1 + lean * lean)); u0, u1 = (T - run[i + 1]) * k, (T - run[i]) * k
        b.quad([(C_[0], y, C_[1]) for C_, y in ((A[i + 1], y0), (A[i], y0), (C[i], y1), (C[i + 1], y1))], None if not long else m, mt, pat, [(u0, 0), (u1, 0), (u1, h), (u0, h)], normals=None if long else [nn[i + 1], nn[i], nn[i], nn[i + 1]])

def ledge(b, path, y, h, o0, o1, mt, ends=(None, None), under=True):
    """A flat strip that stands out from o0 to o1."""
    A, C = out(path, o0, ends), out(path, o1, ends); skin(b, path, y, y + h, o1, o1, mt, None, ends)
    for i in range(len(path) - 1):
        b.quad([(A[i][0], y + h, A[i][1]), (A[i + 1][0], y + h, A[i + 1][1]), (C[i + 1][0], y + h, C[i + 1][1]), (C[i][0], y + h, C[i][1])], (0, 1, 0), mt)
        if under: b.quad([(A[i][0], y, A[i][1]), (A[i + 1][0], y, A[i + 1][1]), (C[i + 1][0], y, C[i + 1][1]), (C[i][0], y, C[i][1])], (0, -1, 0), mt, ao=.7)

def thin(p):
    from shapely.geometry import LineString
    return [tuple(q) for q in LineString(p).simplify(.8).coords]

def police(b):
    MAIN, UP2, UP3, UP4 = [thin(q) if b.lod else q for q in (globals()['MAIN'], globals()['UP2'], globals()['UP3'], globals()['UP4'])]
    b.small = .6; S, M, W = 'ps_stone', 'ps_metal', 'ps_mullion'; b.m = S; b.floodf = lambda x, y, z, n: (.35 if n[1] < -.5 else .16 * math.exp(-max(y, 0) / 9.)) if z < 566 or n[1] < -.5 else .10 * math.exp(-max(y, 0) / 6.)
    # ---- stone sides under the great roof: three ribbon windows right round the corners
    body = [(WX, 559.6), (WX, SZ), (EX, SZ), (EX, 545.4)]; bands = ((-3., 1.15), (3.2, 5.6), (7.7, 10.1), (12.2, 14.6))
    for a, c in ((body[0], body[1]), (body[1], body[2]), (body[2], body[3])):
        w = b.wall(c, a, 0.); south = a == body[1]; doors = [(w.L - (w.L - (-1001.4 - WX)), 1.5)] if south else []
        for v0, v1 in bands: w.face(0, w.L, v0, v1, 0, S)
        for v0, v1 in ((1.15, 3.2), (5.6, 7.7), (10.1, 12.2)):
            n = round(w.L / 1.52); w.face(0, w.L, v0, v1, -.16 if not b.lod else 0, 'dark', Pat(w.L / n, v1 - v0, 0, None, 0, None, .04, 0, 1, 1, **G), n, 1)
            if b.lod: continue
            for v, m in ((v0, 1), (v1, -1)): w.quad([(0, v, -.16), (w.L, v, -.16), (w.L, v, 0), (0, v, 0)], w.N(0, m, 0), S, ao=.6)
            w.box(0, w.L, v1 - .56, v1 - .47, -.14, .42, W, bottom=True); w.box(0, w.L, v1 - .10, v1, -.14, .10, W, bottom=True)                              # the sunshade across the upper third
        for u, d in doors:
            if not b.lod: w.box(u - .1, u + d + .1, -3., 2.75, 0, .12, W, bottom=False); w.face(u, u + d, .0, 2.45, .13, 'dark', Pat(d, 2.45, .06, d - .06, .05, 2.4, .04, 0, 1, 1, **{**G, 'mirror': .2}), 1, 1)
        # the open gallery of the top floor: parapet, rail, grey piers, the glass set back in the shade
        w.box(0, w.L, 14.5, 14.62, -.5, .03, M, always=True, bottom=False); w.quad([(0, 13.6, -.5), (w.L, 13.6, -.5), (w.L, 14.6, -.5), (0, 14.6, -.5)], w.N(0, 0, -1), S)
        if not b.lod:
            w.box(0, w.L, 15.05, 15.10, -.35, -.29, 'ps_steel'); [w.box(u - .02, u + .02, 14.6, 15.05, -.34, -.30, 'ps_steel') for u in np.arange(.3, w.L, 1.8)]
        px = [599.5, 595.0, 585.8, 576.0, 566.5] if a == body[0] else [-1021.9, -1011.6, -1001.1, -990.5, -980.2, -969.8, -959.5] if south else [554., 564., 574., 584., 594.]
        for q in px:
            u = (q - a[0]) if south else abs(q - (c if a == body[0] else c)[1]); u = w.L - u if a == body[0] else u; u = min(max(u, .5), w.L - .5)
            if a == body[0]: u = q - 559.6
            w.box(u - .5, u + .5, 14.6, SOF, -1.0, -.5 + .15, M, bottom=False, always=True)
    In = [(WX + 3.4, 562.6), (WX + 3.4, SZ - 3.4), (EX - 3.4, SZ - 3.4), (EX - 3.4, 547.2)]; pat4 = Pat(1.55, SOF - 13.6, 0, None, .02, None, .05, 0, 1, 2, **{**G, 'mirror': .25})
    for a, c in zip(In, In[1:]): w = b.wall(c, a, 13.6); w.face(0, w.L, 0, SOF - 13.6, 0, 'dark', pat4)
    b.top([(WX + .2, 560), (WX + .2, SZ - .2), (EX - .2, SZ - .2), (EX - .2, 546), (-981, 546), (-993, 559), (-1002, 565)], 13.6, 'slab')
    # ---- the glass on the plaza leans back 13 degrees and swings through an S; the wing steps down to the north
    lean = lambda y: 2.0 - .235 * y; c1 = Pat(1.52, 4.6, 0, None, .55, None, .05, 0, 1, 2, span=1, spanc=(.40, .43, .45), spanm=.25, **G)
    ew = (WX, None)
    for k in range(2): skin(b, UP2, k * 4.7, (k + 1) * 4.7, lean(k * 4.7), lean((k + 1) * 4.7), 'dark', like(c1, 1.52, 4.7), ew)
    e2 = lean(9.4)
    skin(b, UP2, -3., 0., lean(0), lean(0), 'ps_conc', None, ew)
    s = lambda y: e2 - .20 * (y - 9.4); skin(b, UP3, 9.4, 13.8, s(9.4), s(13.8), 'dark', like(c1, 1.52, 4.4), ew); skin(b, UP4, 13.8, 18.2, s(13.8), s(18.2), 'dark', like(c1, 1.52, 4.4), ew)
    for P_, y, o in ((UP2, 4.7, lean(4.7)), (UP2, 9.15, lean(9.15)), (UP3, 13.55, s(13.55))) if not b.lod else (): ledge(b, P_, y - .13, .5, o - .3, o + .22, M, ew, not b.lod)
    if not b.lod:
        for P_, y0, y1, f in ((UP2, 0, 9.2, lean), (UP3, 9.6, 13.5, s), (UP4, 13.9, SOF, s)):                                                                                # every fourth mullion stands proud
            L_ = LineRun(P_); n = round(L_.T / 6.08); A, C = LineRun(out(P_, f(y0) + .05, ew)), LineRun(out(P_, f(y1) + .05, ew))
            for k in range(n + 1): p, q = A.at(k / n), C.at(k / n); b.bar((p[0], y0, p[1]), (q[0], y1, q[1]), .055, W)
    b.tri([(WX, -3., 557.5), (WX, -3., 559.6), (WX, 8.6, 559.6)], (-1, 0, 0), M)                                                            # the cheek between leaning glass and stone
    # terraces of the wing, their planted roofs and the metal fascias
    r2 = out(UP2, lean(9.4), ew); r3 = out(UP3, s(13.8), ew); r4 = out(UP4, s(13.8), ew); i2 = min(range(len(UP2)), key=lambda i: math.dist(UP2[i], (-991.2, 551.2))); i3 = min(range(len(UP3)), key=lambda i: math.dist(UP3[i], (-991.2, 551.2)))
    b.top(r2[i2:] + [(-954.4, 546.), (-985, 548)], 9.4, 'roof'); b.top(r3[i3:] + [(-954.4, 548.), (-985, 549)], 13.8, 'roof')
    for P_, y, o in ((UP2[i2:], 9.4, lean(9.4)), (UP3[i3:], 13.8, s(13.8))):
        ledge(b, P_, y - .05, .55, o - .35, o + .22, M, (None, None), not b.lod)
    # the stone blade that closes the wing on the east side, its north edge leaning with the glass
    for z0, z1, y1 in ((518.4, 534.6, 10.1), (534.6, 546., 14.9)):
        lz = 2.1 if y1 < 11 else 1.0; ring = lambda x: [(x, -3., z0), (x, -3., z1), (x, y1, z1), (x, y1, z0 + lz)]
        for x, nx in ((-954.5, -1), (-951.9, 1)): b.quad(ring(x), (nx, 0, 0), S, None, [(z0, -3), (z1, -3), (z1, y1), (z0 + lz, y1)])
        b.quad([(-951.9, -3., z0), (-954.5, -3., z0), (-954.5, y1, z0 + lz), (-951.9, y1, z0 + lz)], None, S); b.quad([(-954.5, y1, z0 + lz), (-951.9, y1, z0 + lz), (-951.9, y1, z1), (-954.5, y1, z1)], (0, 1, 0), M)
    # the tall slab between hall and offices, the great stair behind the glass beside it
    b.bar((-997.9, 0., 560.6), (-998.6, 18.0, 563.6), .42, M, 4)
    # ---- the roof: flat, thin at the edge, its lower side bevelled
    N = out(UP4, -.25, (-1030.3, -949.9)); N[0] = (-1030.3, 558.7); R = cw(N + [(-949.9, 608.5), (-1030.3, 608.5)]); Ri = grow(R, -2.2); b.top(Ri, SOF, 'ps_soffit', down=True, ao=.8); b.frustum(Ri, SOF, R, 18.55, 'ps_soffit'); b.extrude(R, 18.55, TOP + .12, M, None); b.top(R, TOP, 'roofwhite'); b.parapet(R, TOP, .12, .5, M)
    for x0, z0, x1, z1 in ((-1025.2, 588.4, -986., 605.), (-984.2, 588.4, -952.4, 605.), (-1025.2, 567.8, -1000., 578.), (-1025.2, 578.6, -1013., 587.4), (-1000., 573.2, -967.4, 587.), (-998.7, 568., -989.6, 573.), (-963.7, 567.6, -952.4, 587.4)):
        if b.lod: b.top(rect(x0, z0, x1, z1), TOP + .2, 'ps_pv')
        else: b.extrude(rect(x0, z0, x1, z1), TOP, TOP + .28, 'ps_steel', 'ps_pv')
    b.extrude(rect(-1011., 582., -1001.8, 586.8), TOP, 22.2, M, 'roof'); b.box(-1007.5, 22.2, 583.3, 3.5, 1.6, 1.6, 'machine')
    b.extrude(rect(-966.2, 551.5, -959.2, 565.8), TOP, 20.35, M, 'machine'); [b.box(-973.2, TOP, z, 5.4, .75, 1.7, 'machine') for z in ((552.5, 555.5, 558.5, 561.5) if not b.lod else ())]; b.lod or b.box(-969.3, TOP, 573.5, 3.4, 1.5, 3.4, 'machine')
    # ---- the leaning columns along 500 South
    for x, t0, t1 in ((-1022.0, -1025.9, -1021.4), (-1007.2, -1011.0, -1001.4), (-987.0, -990.5, -980.3), (-965.6, -969.0, -958.8)):
        for t in (t0, t1): b.bar((x, -2., 600.8), (t, SOF + .1, 604.3), .21, 'ps_steel', 8 if not b.lod else 3)
    # ---- service court on the east: two roofs of the garage ramp, the radio mast
    for z0, z1 in ((588., 592.2), (594.2, 598.4)): b.extrude(rect(-950.6, z0, -938., z1), 3.3, 3.8, 'ps_conc', 'roofwhite'); b.top(rect(-950.6, z0, -938., z1), 3.3, 'ps_conc', down=True); b.box(-938.5, -2., (z0 + z1) / 2, .5, 5.3, z1 - z0, 'ps_conc')
    q = [(-948.2, 558.6), (-945.0, 560.2), (-948.2, 561.8)]; f = lambda k, y: (-947.1 + (q[k][0] + 947.1) * (1 - .55 * y / 34), y, 560.2 + (q[k][1] - 560.2) * (1 - .55 * y / 34))
    for k in range(3 if not b.lod else 1):
        b.bar(f(k, -1), f(k, 33.8), .09 if not b.lod else .16, 'ps_steel')
        if b.lod: continue
        for j in range(17): b.bar(f(k, j * 2), f((k + 1) % 3, (j + 1) * 2 - .2), .035, 'ps_steel'); b.bar(f(k, j * 2), f((k + 1) % 3, j * 2), .035, 'ps_steel')
    canopy(b); plaza(b)

class LineRun:
    def __init__(s, p): s.p = p; s.r = [0.]; [s.r.append(s.r[-1] + math.hypot(c[0] - a[0], c[1] - a[1])) for a, c in zip(p, p[1:])]; s.T = s.r[-1]
    def at(s, t):
        d = min(max(t, 0), 1) * s.T; i = next((i for i in range(len(s.p) - 1) if s.r[i + 1] >= d), len(s.p) - 2); k = (d - s.r[i]) / ((s.r[i + 1] - s.r[i]) or 1); a, c = s.p[i], s.p[i + 1]; return (a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k)

LEAF = [(-996.7, 553.7), (-998.5, 550.8), (-1001.8, 545.9), (-1005.4, 541.9), (-1010.3, 536.5), (-1017.0, 529.9), (-1019.8, 527.8), (-1026.0, 523.9), (-1027.8, 521.1), (-1028.4, 517.9), (-1028.1, 515.0), (-1027.2, 512.8), (-1025.3, 510.6), (-1023.7, 509.4), (-1020.4, 508.5), (-1015.9, 509.3), (-1013.7, 510.6), (-1011.2, 513.5), (-1008.9, 516.6), (-1006.0, 520.8), (-1002.8, 525.4), (-1001.0, 528.4), (-999.2, 531.0), (-997.1, 534.8), (-995.3, 539.0), (-993.8, 543.2), (-993.0, 545.3), (-991.2, 551.2)]
AXIS = [(-1021, 508.6), (-1015.5, 520), (-1007.5, 532), (-1000, 542), (-994, 552.4)]
def canopy(b):
    """The leaf of photovoltaic glass (30 kW): lidar gives its surface, two wings that rise from a valley; pipes and V legs on concrete cones as in the photo."""
    from shapely.geometry import LineString, Point
    ax = LineString(AXIS); sh = Polygon(LEAF); E = 'ps_steel'
    def st(x, z): s = ax.project(Point(x, z)); q, r = ax.interpolate(s), ax.interpolate(min(s + .1, ax.length)); p = ax.interpolate(max(s - .1, 0)); t = (r.x - p.x) * (z - q.y) - (r.y - p.y) * (x - q.x); return s, math.copysign(q.distance(Point(x, z)), t)
    def Y(x, z): s, t = st(x, z); tv = np.interp(s, [0, 8, 12, 16, 20, 28, 52], [8, 4, 2, .2, -.3, -2, -2]); v = np.interp(s, [0, 8, 12, 16, 20, 28, 36, 44, 52], [8.15, 7.8, 7.65, 7.55, 7.44, 7.18, 6.94, 6.68, 6.5]); return float(v + (.185 * (tv - t) if t < tv else .055 * (t - tv)))
    n = 26 if not b.lod else 7; rows = []
    A, C = LineRun(LEAF[:15][::-1]), LineRun(LEAF[14:])                                            # both edges from the round tip to the building
    for i in range(n + 1):
        t = (i / n) ** 1.0; p, q = A.at(t), C.at(t); rows.append([(p[0] + (q[0] - p[0]) * k / 6, p[1] + (q[1] - p[1]) * k / 6) for k in range(7)] if not b.lod else [(p[0] + (q[0] - p[0]) * k / 2, p[1] + (q[1] - p[1]) * k / 2) for k in range(3)])
    P3 = lambda p, d=0.: (p[0], Y(*p) - d, p[1]); run = 0.
    for i in range(n):
        a, c = rows[i], rows[i + 1]; L = A.T / n; wa, wc = math.dist(a[0], a[-1]), math.dist(c[0], c[-1]); m = len(a) - 1
        for k in range(m):
            uv = [(wa * (k / m - .5), run), (wa * ((k + 1) / m - .5), run), (wc * ((k + 1) / m - .5), run + L), (wc * (k / m - .5), run + L)]; q = [a[k], a[k + 1], c[k + 1], c[k]]
            if wa < .05: q, uv = [q[0], q[2], q[3]], [uv[0], uv[2], uv[3]]
            if len(q) == 3: b.tri([P3(p) for p in q], (0, 1, 0), 'ps_pvglass', uv); b.tri([P3(p, .12) for p in q], (0, -1, 0), 'ps_under', uv)
            else: b.quad([P3(p) for p in q], (0, 1, 0), 'ps_pvglass', None, uv); b.quad([P3(p, .12) for p in q], (0, -1, 0), 'ps_under', None, uv, .9)
        run += L
        if not b.lod and i % 2: [b.bar(P3(a[k], .42), P3(a[k + 1], .42), .10, E, 6) for k in range(1, 5)]
        for e in ((0, -1) if not b.lod else ()): b.bar(P3(a[e], .06), P3(c[e], .06), .17, 'ps_chrome' if 0 else 'ps_mullion', 6 if not b.lod else 4)
        if i:
            for k in (1, 5) if not b.lod else (): b.bar(P3(a[k], .45), P3(c[k], .45), .17, E, 6)
            if not b.lod: b.bar(P3(a[3], .45), P3(c[3], .45), .13, E, 6)
    if not b.lod: [b.bar(P3(rows[1][k], .45), P3(rows[1][k + 1], .45), .17, E, 6) for k in range(1, 5)]
    at = lambda t, w: (lambda p, q: (p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w))(A.at(t), C.at(t))
    for j in range(8 if not b.lod else 3):
        t = .19 + j * (.10 if not b.lod else .26)
        for w0, w1 in ((.32, 1 / 6), (.68, 5 / 6)):
            f = at(t, w0)
            if not b.lod: b.lathe(f[0], f[1], [(.56, -1.), (.34, 1.0), (0, 1.0)], 'ps_conc', 10)
            for d in ((-.032, .032) if not b.lod else (0,)): g = at(t + d, w1); b.bar((f[0], .95, f[1]), (g[0], Y(*g) - .45, g[1]), .14, E, 8 if not b.lod else 3)

def plaza(b):
    if b.lod: return
    x, y, z, r = -1029.7, .63, 528., .98; i0 = len(b.P); D = lambda i, j: (math.sin(j * math.pi / 14) * math.cos(i * math.pi / 14), -math.cos(j * math.pi / 14), math.sin(j * math.pi / 14) * math.sin(i * math.pi / 14))      # the mirror ball, round to the ground
    for i in range(28):
        for j in range(14): q = [D(i + 1, j), D(i, j), D(i, j + 1), D(i + 1, j + 1)]; b.fan([(x + r * n[0], y + r * n[1], z + r * n[2]) for n in q], [(0, 1, 2), (0, 2, 3)], None, 'ps_chrome', None, [(0, 0)] * 4, normals=q)
    b.free.append((i0, len(b.P)))                                       # it touches the ground at a point: no plinth
    # the sign wall at the pavement of 300 East: words and look from the photo, place and height from lidar
    b.extrude(rect(-1046.5, 519.3, -1045.9, 524.5), -2.5, -.05, 'ps_conc', 'ps_conc'); w = b.side(-1046.5, 519.3, -1045.9, 524.5, 'w', -1.45); w.box(.55, w.L - .4, .22, 1.22, 0, .06, 'ps_metal')
    for t, v, h in (('SALT LAKE CITY PUBLIC SAFETY BUILDING', .90, .125), ('POLICE & FIRE DEPARTMENTS', .64, .125), ('475 South 300 East', .40, .095)): w.text(t, w.L / 2 + .07, v, h, .06, .085, 'machine')
    # low concrete walls of the planted terraces west and south (air photo; levels from lidar), the steps to the south door
    import evidence as ev; lv = lambda x, z: ev.ground(x, z) - 1301.975 + .32
    for x, z0, zs, xe in ((-1033.3, 553., 598., None), (-1035.7, 551., 602., None), (-1038., 551., 609.4, -1001.), (-1040.2, 549.5, 611., -1001.), (-1042.3, 549.5, 612.7, -1001.)):
        n = 6
        for k in range(n): a, c = z0 + (zs - z0) * k / n, z0 + (zs - z0) * (k + 1) / n; b.extrude(rect(x - .2, a, x + .2, c + (.2 if xe and k == n - 1 else 0)), -3., lv(x, (a + c) / 2), 'ps_conc', 'ps_conc')
        if xe:
            for k in range(4): a, c = x + .2 + (xe - x - .2) * k / 4, x + .2 + (xe - x - .2) * (k + 1) / 4; b.extrude(rect(a, zs - .2, c, zs + .2), -3., lv((a + c) / 2, zs), 'ps_conc', 'ps_conc')
    for k in range(5): b.extrude(rect(-1001., 609.4 + k * .42, -992.5, 609.82 + k * .42), -3., -1.12 - k * .15, 'ps_conc', 'ps_conc')
    for x in (-1000.9, -996.8, -992.6): b.bar((x, -.1, 609.3), (x, -.85, 611.8), .025, 'ps_steel', 6); [b.bar((x, y - 1.2, z), (x, y, z), .022, 'ps_steel', 6) for y, z in ((-.12, 609.4), (-.83, 611.7))]
    cx, cz = -1016.5, 615.                                                                              # the wire vase on its concrete post beside 500 South
    b.lathe(cx, cz, [(.55, -3.), (.55, 2.2), (0, 2.2)], 'ps_conc', 12); prof = [(.75, 2.3), (1.15, 3.1), (1.0, 3.9), (.8, 4.3), (1.25, 4.9), (2.0, 5.7), (1.75, 6.5), (1.25, 7.2), (1.35, 8.2), (1.3, 9.0)]
    for k in range(28):
        c, s = math.cos(k * math.pi / 14), math.sin(k * math.pi / 14); [b.bar((cx + c * p[0], p[1], cz + s * p[0]), (cx + c * q[0], q[1], cz + s * q[0]), .028, 'ps_wire') for p, q in zip(prof, prof[1:])]
    for rr, y in prof[::2] + [prof[-1]]: b.lathe(cx, cz, [(rr - .05, y - .05), (rr + .05, y - .05), (rr + .05, y + .05), (rr - .05, y + .05)], 'ps_wire', 20)

LANDMARKS = [dict(id='public_safety', name='Salt Lake City Public Safety Building', at=(-991., 564.), ground=1301.975, fn=police, flood=(1., .9, .75), skip=[230597962, 1526308494, 1526308495, 1526308496, 1427782429], clear=[[(-1032.5, 557.), (-990., 543.), (-949., 543.), (-949., 609.5), (-1032.5, 609.5)]], outline=[UP4 + [(EX, SZ), (WX, SZ)], UP2[11:] + [(-952., 520.3), (-952., 546.)]])]
