# The buildings as geometry: every volume of shape.py becomes walls (only where nothing stands before them) and a roof; parapets, roof
# machinery and name boards are the finer part. Written as buildings.bin (planar, delta coded) + rows of facade parameters.
import numpy as np, math, json, gzip, collections, os
import shapely
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union, polygonize
from shapely.strtree import STRtree
from shapely.prepared import prep
import layout as Y, geo, facts
from exact_data import NO_BOARD
from layout import F, geoms, KERB
BASE = 1.0                                                       # shape.py counts from 1290 m, the city from 1291 m
WALL, SHOP, BLIND, ROOF, SLATE, TRIM, MACHINE, AWNING, SIGN, STANDS, DARK, SLAB, GOLD, BRICKP = range(14)
CELL = 192
CODE = dict(house=4, garage=4, apartments=8, hotel=8, office=1, tower=0, commercial=2, oldbrick=2, retail=2, industrial=9, university=6, school=6, church=7, civic=7, parking=10, roof=9, plain=2)

class Out:
    """Walls and triangles, main or near."""
    def __init__(s): s.w, s.t = [], []
    def wall(s, a, b, ya0, yb0, ya1, yb1, u0, L, part, row, n, top, low, both=0): s.w.append((a[0], a[1], b[0], b[1], ya0, yb0, ya1, yb1, u0, L, part, row, n[0], n[1], top, low))
    def tri(s, P, part, row, col): s.t.append((P, part, row, col))      # P: 3 x (x, y, z)

def tri_poly(p):
    r = []
    for t in getattr(shapely.constrained_delaunay_triangles(p), 'geoms', []):
        c = list(t.exterior.coords)[:3]; r.append([(q[0], q[1]) for q in c])
    return r

def dressing(M, D, r, A, C, N, LL, ua, y0, foot, top, street, crown):
    """What street-level pictures show standing out from a wall: a cornice, balconies, awnings (only where the street facts say so)."""
    A, C = np.asarray(A), np.asarray(C); L = math.dist(A, C)
    if L < .8: return
    u = (C - A) / L; k = r['i']
    def box(O, s0, s1, a, b, o0, o1, part, col=(.3, .3, .3)):              # along s0..s1, height a..b, out o0..o1
        P = lambda s, o: A + u * s + N * o; w = lambda p, q, n, l: O.wall(p, q, a, a, b, b, 0, l, part, k, n, 0, 0); w(P(s0, o1), P(s1, o1), N, s1 - s0); w(P(s0, o0), P(s0, o1), -u, o1 - o0); w(P(s1, o0), P(s1, o1), u, o1 - o0)
        for y, f in ((b, 1), (a, -1)):
            q = [(*P(s0, o0), 0), (*P(s1, o0), 0), (*P(s1, o1), 0), (*P(s0, o1), 0)]; q = [(p[0], y, p[1]) for p in q][::f]
            for t in ((0, 1, 2), (0, 2, 3)): O.tri([q[j] for j in t], part if part != DARK else SLAB, k, col if f > 0 else (-1, 0, 0))
    if r.get('crown') == 1 and crown: box(M, -.0, L, top - .75, top + .12, 0, .5, TRIM); box(D, 0, L, top - 1.15, top - .75, 0, .22, TRIM)
    if not street: return
    gf = r['gf'] if r['front'] else 0.; H = r['H']; marg = min(.45, LL * .08); bw = max(r['bay'], 1.); nb = max(math.floor((LL - 2 * marg) / bw + .5), 1); bay = (LL - 2 * marg) / nb; nf = max(math.floor((H - gf) / r['st'] + .45), 1); fh = (H - gf) / nf
    if r.get('balcony'):
        ev = r['balcony']; st_ = max(1, math.ceil(3. / bay))
        for f in range(1 if not gf else 0, nf):
            y = y0 + gf + f * fh
            if y < foot + 2.6 or y > top - 1.6: continue
            for b in range(0, nb, st_ * ev):
                s0 = marg + b * bay - ua + .25; s1 = s0 + min(st_, nb - b) * bay - .5
                if s0 < 0 or s1 > L or s1 - s0 < 1.2: continue
                box(D, s0, s1, y - .18, y, 0, 1.4, SLAB); P = lambda s, o: A + u * s + N * o
                for p, q, n in ((P(s0, 1.36), P(s1, 1.36), N), (P(s0, 0), P(s0, 1.36), -u), (P(s1, 0), P(s1, 1.36), u)): D.wall(p, q, y, y, y + 1.07, y + 1.07, 0, 1., DARK, k, n, 0, 0)
    if r.get('awning') and gf:
        c = tuple(r['awning']); nb = max(math.floor((LL - 2 * marg) / 4.6 + .5), 1); bay = (LL - 2 * marg) / nb; y = y0 + min(gf - 1.15, 3.1)
        for b in range(nb):
            s0 = marg + b * bay - ua + bay * .06; s1 = s0 + bay * .88
            if s0 < 0 or s1 > L or y < foot + 2.3: continue
            P = lambda s, o, h: (*(A + u * s + N * o),); p = [(A + u * s + N * o, h) for s, o, h in ((s0, .02, y + .75), (s1, .02, y + .75), (s1, 1.25, y), (s0, 1.25, y))]; q = [(a[0], h, a[1]) for a, h in p]
            for t in ((0, 1, 2), (0, 2, 3)): D.tri([q[j] for j in t], AWNING, k, c)
            a, d = p[3][0], p[2][0]; D.wall(a, d, y - .28, y - .28, y, y, 0, s1 - s0, AWNING, k, N, 0, 0)

def build(st, say):
    B, rows = st['B'], st['rows']; road = st['roadway']; M, D = Out(), Out(); model = np.load(geo.C + 'model.npy', mmap_mode='r'); g = st['g']; skip = st['skip']; fronts = []; stat = collections.Counter(); eaves = collections.defaultdict(list); T = STRtree([b['g'] for b in B]); open_ = prep(unary_union([road.buffer(2)] + st['parking_osm'])); pas = st['passages']
    def mod(x, z): return model[min(max(int((z - F['z0']) * 2), 0), geo.H5 - 1), min(max(int((x - F['x0']) * 2), 0), geo.W5 - 1)] - BASE
    ground = lambda x, z: float(Y.bil(g, x, z)); st['walls_of'] = collections.defaultdict(list)
    for bi, b in enumerate(B):
        if '%s/%s' % b['id'] in skip: stat['modelled by hand'] += 1; continue
        vs = []
        for v in b['vols']:
            w = v['g'].simplify(.06); w = w if w.is_valid and w.area > .5 else v['g']
            if b['type'] == 'roof': v['up'] = 1.
            if pas is not None and w.intersects(pas) and not v['up']:
                x = w.intersection(pas); w2 = w.difference(pas); vs += [dict(v, g=q, up=0.) for q in geoms(w2) if q.area > .5] + [dict(v, g=q, up=4.3, arch=True) for q in geoms(x) if q.area > .5]; continue
            vs += [dict(v, g=q) for q in geoms(w)]
        if not vs: continue
        c0 = b['g'].centroid; y0 = b['y0'] - BASE; gy = y0; lows = min(ground(x, z) for p in geoms(b['g']) for x, z in list(p.exterior.coords)[:-1:max(1, len(p.exterior.coords) // 12)]) - .6
        for v in vs:
            p = v['p']; v['h'] = lambda x, z, p=p: p[0] + p[1] * x + p[2] * z - BASE; v['flat'] = math.hypot(p[1], p[2]) < .06; q = v['g'].representative_point(); t = v['h'](q.x, q.y); v['par_'] = min(float(v['par'] or 0), 1.6) if v['flat'] else 0.
            if b['type'] == 'roof': v['bot'] = t - .45
            elif v.get('arch'): v['bot'] = ground(q.x, q.y) + 4.3
            elif v['up']: v['bot'] = min(y0 + v['up'], t - .5)
            else: v['bot'] = None
            if v['bot'] is not None and v['bot'] > t - .3: v['bot'] = t - .4
        # every piece of every outline once, with what lies on its two sides
        lines = unary_union([LineString(r.coords) for v in vs for r in [v['g'].exterior, *v['g'].interiors]]); VT = STRtree([v['g'] for v in vs]); segs = []
        for l in ([lines] if lines.geom_type == 'LineString' else lines.geoms):
            c = list(l.coords); segs += list(zip(c[:-1], c[1:]))
        ring = [(np.array(p), np.array(q)) for gg in geoms(b['g']) for r in [gg.exterior, *gg.interiors] for p, q in zip(list(r.coords)[:-1], list(r.coords)[1:])]
        for a, c in segs:
            a, c = np.array(a), np.array(c); L = math.dist(a, c)
            if L < .06: continue
            u = (c - a) / L; n = np.array([u[1], -u[0]]); m = (a + c) / 2; e = min(.04, L / 4); side = []
            for s in (1, -1): q = Point(m + n * s * e); side.append(next((vs[k] for k in VT.query(q) if vs[k]['g'].contains(q)), None))
            if side[0] is None and side[1] is None or side[0] is side[1]: continue
            for hi, lo, s in ((side[0], side[1], -1), (side[1], side[0], 1)):          # the wall of `hi`, seen from the side of `lo`
                if hi is None: continue
                N = n * s; ha, hc = hi['h'](*a), hi['h'](*c); par = hi['par_']; bots = []
                if lo is None:
                    q = m + N * .75; other = mod(*q); gap = False; low = None
                    if not np.isnan(other) and other > gy + 2 and not b['type'] == 'roof':
                        o2 = [mod(*(a + (c - a) * k + N * .75)) for k in (.15, .5, .85)]
                        if not any(np.isnan(o) for o in o2) and not any(b['g'].contains(Point(a + (c - a) * k + N * .75)) for k in (.15, .5, .85)): low = min(o2) - .25; gap = True
                    la = lc = low if low is not None else hi['bot'] if hi['bot'] is not None else lows
                    if hi['bot'] is not None: la = lc = max(la, hi['bot'])
                else:
                    la, lc = lo['h'](*a), lo['h'](*c)
                    if lo['bot'] is not None and hi['bot'] is None: bots = [(lows, lo['bot'])]            # below a floating neighbour
                    if hi['bot'] is not None: la, lc = max(la, hi['bot']), max(lc, hi['bot'])
                    gap = False
                spans = [(la, lc, ha + par, hc + par)] + [(x, x, y_, y_) for x, y_ in bots]
                for sa, sc, ta, tc in spans:
                    if max(ta - sa, tc - sc) < (.22 if lo is not None else .12): continue
                    A, C = a, c
                    if ta < sa or tc < sc:                                                     # the planes cross on the way
                        k = (ta - sa) / ((ta - sa) - (tc - sc)); X = a + (c - a) * k; y = ta + (tc - ta) * k
                        if ta < sa: A, sa, ta = X, y, y
                        else: C, sc, tc = X, y, y
                    if math.dist(A, C) < .05: continue
                    # along which long edge does it lie?
                    best = None
                    for p, q in (ring if lo is None else [(np.array(p), np.array(q)) for r in [hi['g'].exterior, *hi['g'].interiors] for p, q in zip(list(r.coords)[:-1], list(r.coords)[1:])]):
                        LL = math.dist(p, q)
                        if LL < .3: continue
                        w = (q - p) / LL
                        if abs(w[0] * u[0] + w[1] * u[1]) < .995: continue
                        k = (m - p) @ w; dd = abs((m - p) @ np.array([-w[1], w[0]]))
                        if dd < .3 and -.2 < k < LL + .2 and (best is None or dd < best[0] - .02 or LL > best[1]): best = (dd, LL, p, w)
                    if best: _, LL, p, w = best; ua, uc = (A - p) @ w, (C - p) @ w
                    else: LL, ua, uc = L, 0., math.dist(A, C)
                    H_ = max(ta, tc) - min(sa, sc); part = WALL; ty = b['type']
                    if lo is not None and max(ta - sa, tc - sc) < (1.9 if ty in ('house', 'apartments') else 3.3) or lo is not None and lo['bot'] is not None and not bots or hi.get('arch') and False: part = BLIND
                    if ty in ('roof', 'garage') and part == WALL: part = BLIND
                    if part == WALL and lo is None:
                        w1 = Point(m + N * 1.6)
                        if any(k != bi and B[k]['g'].contains(w1) for k in T.query(w1)): part = BLIND
                        elif LL > 3 and any(open_.contains(Point(m + N * d)) for d in (3, 6, 10, 14)): part = SHOP; st['walls_of'][bi].append((A, C, N, LL, hi['row']))
                    M.wall(A, C, sa, sc, ta, tc, ua, LL, part, hi['row'], N, min(ta, tc), max(sa, sc)); stat['walls'] += 1
                    if lo is None: eaves[hi['row']].append((min(ta, tc) - rows[hi['row']]['y0'] + BASE, math.dist(A, C)))
                    if part != BLIND and lo is None and any(rows[hi['row']].get(q) for q in ('crown', 'balcony', 'awning')): dressing(M, D, dict(rows[hi['row']], i=hi['row']), A, C, N, LL, min(ua, uc), rows[hi['row']]['y0'] - BASE, max(sa, sc), min(ta, tc), part == SHOP, min(ta, tc) > max(q['h'](q['g'].representative_point().x, q['g'].representative_point().y) for q in vs) - 4)
                if par > .15 and max(ha - la, hc - lc) > .3:                                       # behind the parapet, and its coping
                    o = .3; i0, i1 = a - N * o, c - N * o; D.wall(i0, i1, ha - .05, hc - .05, ha + par, hc + par, 0, L, BLIND, hi['row'], -N, 0, 0); q = [(a[0], ha + par, a[1]), (c[0], hc + par, c[1]), (i1[0], hc + par, i1[1]), (i0[0], ha + par, i0[1])]
                    for t in ((0, 1, 2), (0, 2, 3)): D.tri([q[k] for k in t], TRIM, hi['row'], (.3, .3, .3))
        for v in vs:
            sl = not v['flat'] and b['type'] in ('house', 'garage', 'church', 'plain', 'apartments', 'civic', 'university', 'school'); col = tuple(v['roof'])
            for t in tri_poly(v['g']):
                M.tri([(x, v['h'](x, z), z) for x, z in t], SLATE if sl else ROOF, v['row'], col); stat['roof triangles'] += 1
                if v['bot'] is not None: M.tri([(x, v['bot'], z) for x, z in t][::-1], SLAB, v['row'], (-1, 0, 0))
        for x, z, th, hx, hz, up, z0 in b['boxes']:
            if up < .5: continue
            u, n = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)]); c = np.array([x, z]); y = z0 - BASE; big = up > 2.4 and hx * hz * 4 > 10; O = M if big else D; row = vs[0]['row']; q = [c - u * hx - n * hz, c + u * hx - n * hz, c + u * hx + n * hz, c - u * hx + n * hz]
            for i in range(4): p, r = q[i], q[(i + 1) % 4]; m = (p + r) / 2 - c; O.wall(p, r, y - .1, y - .1, y + up, y + up, 0, math.dist(p, r), MACHINE, row, m / (np.hypot(*m) or 1), 0, 0)
            for t in ((0, 1, 2), (0, 2, 3)): O.tri([(q[k][0], y + up, q[k][1]) for k in t], ROOF, row, tuple(vs[0]['roof']))
            stat['roof boxes'] += 1
        if b['type'] == 'roof':               # plain posts: at its corners, over the pumps on their islands
            for v in vs[:1]:
                r = np.asarray(max(geoms(b['g']), key=lambda q: q.area).minimum_rotated_rectangle.exterior.coords)[:4]; cc = r.mean(0)
                if b['g'].area > 2500: continue
                can = next((l for l in st['lots'] if l['kind'] == 'canopy' and l['poly'].distance(b['g']) < .1), None)
                if can: import furnish; r = [np.array(can['front']) + np.array(can['t']) * x + np.array(can['n']) * can['d'] * k for x in furnish.pumps(can) for k in furnish.rows_of(can)]
                for p in r:
                    p = p if can else p + (cc - p) / np.hypot(*(cc - p)) * 1.; y1 = v['h'](*p) - .4; yg = ground(*p) - .3
                    if y1 - yg > 14: continue                                       # a roof over a terrace high up, not one on posts from the street
                    inroad = road.contains(Point(p))
                    if inroad and b['t'].get('amenity') != 'shelter' or not b['g'].contains(Point(p)): continue
                    if not inroad: st['pillars'].append((p[0], p[1], .16))
                    hp = .16 if b['g'].area > 150 else .075
                    q = [p + np.array(o) * hp for o in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    for i in range(4): k, l = q[i], q[(i + 1) % 4]; m = (k + l) / 2 - p; M.wall(k, l, yg, yg, y1, y1, 0, .3, MACHINE, v['row'], m / np.hypot(*m), 0, 0)
    for k, l in eaves.items():                                                         # storeys of a house with a pitched roof end at its eaves, not at its ridge
        r = rows[k]
        if r['type'] not in ('house', 'garage'): continue
        l.sort(); c = np.cumsum([q[1] for q in l]); e = l[int(np.searchsorted(c, c[-1] * .4))][0]
        if e > 2.: n = max(1, round(e / (r['st'] if r.get('own') else 2.9))); r['st'] = float(np.clip(e / n, 2.3, 4.4))
    say('buildings', dict(stat)); return M, D

def cols(q):
    f, b = facts.colour(q.get('col'), 1.) if q.get('col') else None, facts.colour(q.get('bg'), 1.) if q.get('bg') else None; return [(*(f if f is not None else (.62, .6, .55)), *(b if b is not None else (.02, .02, .02)), 1. if b is not None else 0.)]
def boards(st, D, say):
    """The names, as plain boards where the map has them: on the nearest wall towards a street."""
    n = 0; rect, (AW, AH) = st['rects'], st['atlas']; rows = st['rows']; used = collections.defaultdict(list); st['fronts'] = []; B = st['B']; road = st['roadway']
    for text, bi, x, z, shop, *more in sorted(st['namelist'], key=lambda t: -t[4]):
        q0 = more[0] if more else {}; shop = min(shop, 1); face = dict(N=(0, -1), S=(0, 1), E=(1, 0), W=(-1, 0)).get(str(q0.get('face', ''))[:1]); at = q0.get('at', '')
        r = rect[st['names_index'][text]]
        if r is None or '%s/%s' % B[bi]['id'] in st['skip'] or (text, '%s/%s' % B[bi]['id']) in NO_BOARD: continue
        W = [w for w in st['walls_of'].get(bi, []) if math.dist(w[0], w[1]) > 1.6]
        if not W: continue
        P = np.array([x, z]); best = None
        for a, c, N, LL, row in W:
            L = math.dist(a, c); u = (c - a) / L; k = np.clip((P - a) @ u, .8, L - .8); q = a + u * k; dist = math.dist(P, q); m = (a + c) / 2; s = road.distance(Point(q)); score = dist + s * .6 - (min(L, 20) * .4 if not shop else 0) if not face else -(N @ np.array(face)) * 200 + s - min(L, 30) * .5
            if best is None or score < best[0]: best = (score, a, c, N, L, row, k, u)
        _, a, c, N, L, row, k, u = best; asp = (r[2] - r[0]) * AW / ((r[3] - r[1]) * AH); R_ = rows[row]; h = .62 if shop else .85; w = h * asp
        if at == 'parapet': h = float(np.clip(R_['H'] * .032, .85, 3.6)); w = h * asp       # the one lit name near the top of a tower
        if w > L - .3: w = L - .3; h = w / asp
        if h < .2: continue
        k = min(max(k, w / 2 + .15), L - w / 2 - .15); q = a + u * k; gy = float(Y.bil(st['g'], *(q + N))) + KERB; y = gy + (min(R_['gf'], 4.4) - .1 - h if R_['gf'] > 3 else 2.9); y = max(y, gy + 2.5)
        ty = min(R_['H'] + R_['y0'] - 1. - h - .15, y)
        if ty < gy + 1.7: continue
        if at == 'parapet': ty = R_['H'] + R_['y0'] - 1. - h - .5
        if at == 'blade': p = q + N * .15; used[bi].append((q, .4, ty)); D.sign = getattr(D, 'sign', []); [D.sign.append((*(p if e > 0 else p + N * w), *(p + N * w if e > 0 else p), ty, ty + h, r, row, *(u * e), 1, *cols(q0))) for e in (1, -1)]; n += 1; continue
        while any(math.dist(q, o[0]) < (w + o[1]) / 2 + .15 and abs(ty - o[2]) < h + .05 for o in used[bi]): ty += h + .12
        if ty > R_['H'] + R_['y0'] - 1. - h + .02: continue
        used[bi].append((q, w, ty)); p0, p1 = q - u * w / 2 + N * .09, q + u * w / 2 + N * .09
        right = np.array([-N[1], N[0]]) * -1                                              # reading direction seen from outside
        if (p1 - p0) @ np.array([N[1], -N[0]]) < 0: p0, p1 = p1, p0
        D.sign = getattr(D, 'sign', []); D.sign.append((p0[0], p0[1], p1[0], p1[1], ty, ty + h, r, row, N[0], N[1], 1 if at == 'parapet' else shop, *cols(q0))); n += 1
        if shop: st['fronts'].append((q[0], q[1], N[0], N[1]))
    say('name boards', n, 'shop lights', len(st['fronts'])); return n

def pack(M, D, rows, OUT, say, F=F):
    """buildings.bin: for the tall houses, the low ones and the near parts: walls, triangles, signs; sorted by cell."""
    A, L_ = Out(), Out(); hi = np.array([r['H'] >= 15 for r in rows])
    for w in M.w: (A if hi[int(w[11])] else L_).w.append(w)
    for t in M.t: (A if hi[t[2]] else L_).t.append(t)
    head = dict(cell=CELL, rows=len(rows), sets=[]); blobs = []; enc = lambda a, s: np.diff(np.round(np.asarray(a, float) * s).astype(np.int64), prepend=0).astype('<i4').tobytes(); u16 = lambda a, s=1, o=0: np.clip(np.round((np.asarray(a, float) + o) * s), 0, 65535).astype('<u2').tobytes()
    key = lambda x, z: (np.floor((np.asarray(z) + 1600) / CELL).astype(int) * 1000 + np.floor((np.asarray(x) + 3200) / CELL).astype(int))
    for O in (A, L_, D):
        W = np.array(O.w, float).reshape(-1, 16); k = key((W[:, 0] + W[:, 2]) / 2, (W[:, 1] + W[:, 3]) / 2); o = np.argsort(k * 100000 + W[:, 11], kind='stable'); W, k = W[o], k[o]
        tk = key([np.mean([p[0] for p in t[0]]) for t in O.t], [np.mean([p[2] for p in t[0]]) for t in O.t]); to = np.argsort(np.asarray(tk) * 100000 + np.array([t[2] for t in O.t]), kind='stable'); tk = np.asarray(tk)[to]; TT = [O.t[i] for i in to]
        # shared corners of triangles of one row and colour
        V, I, Vd = [], [], {}
        for P, part, row, col in TT:
            for x, y, z in P:
                q = (round(x, 2), round(y, 2), round(z, 2), part, row, col)
                if q not in Vd: Vd[q] = len(V); V.append(q)
                I.append(Vd[q])
        sg = getattr(O, 'sign', []); sk = key([(s[0] + s[2]) / 2 for s in sg], [(s[1] + s[3]) / 2 for s in sg]) if sg else np.zeros(0, int); so = np.argsort(sk, kind='stable'); sg = [sg[i] for i in so]; sk = sk[so]
        cells = sorted(set(k) | set(tk) | set(sk)); tab = []
        for c in cells: tab.append([int(c % 1000), int(c // 1000), int(np.searchsorted(k, c)), int(np.searchsorted(k, c, 'right')), int(np.searchsorted(tk, c)), int(np.searchsorted(tk, c, 'right')), int(np.searchsorted(sk, c)), int(np.searchsorted(sk, c, 'right'))])
        head['sets'].append(dict(walls=len(W), verts=len(V), tris=len(TT), signs=len(sg), cells=tab)); V = np.array([(v[0], v[1], v[2], v[3], v[4], *v[5]) for v in V], float).reshape(-1, 8)
        for c in range(4): blobs.append(enc(W[:, c], 100))
        for c in range(4, 8): blobs.append(u16(W[:, c], 100, 60))
        blobs += [u16(W[:, 8], 100, 5), u16(W[:, 9], 100), u16(W[:, 11]), u16(W[:, 14], 100, 60), u16(W[:, 15], 100, 60), W[:, 10].astype(np.uint8).tobytes(), np.round(W[:, 12:14] * 127).astype(np.int8).tobytes()]
        blobs += [enc(V[:, 0], 100), enc(V[:, 2], 100), u16(V[:, 1], 100, 60), u16(V[:, 4]), V[:, 3].astype(np.uint8).tobytes(), np.clip(np.sqrt(np.clip(V[:, 5:8], 0, 1)) * 255, 0, 255).astype(np.uint8).tobytes(), np.where(V[:, 5] < 0, 1, 0).astype(np.uint8).tobytes(), np.diff(np.array(I, np.int64), prepend=0).astype('<i4').tobytes()]
        blobs += [np.array([[s[0], s[1], s[2], s[3], s[4], s[5], *s[6], s[7], s[8], s[9], s[10], *s[11]] for s in sg], '<f4').tobytes()]
    P = np.array([[r['bay'], r['st'], r['w'], r['h'], r['sill'], r['rev'], r['pan'], r['tr'], r['layer'], r['tile'], r['mir'], r['lit'], *r['tint'], r['frame'], r['code'], r['seed'], r['H'], r['gf'], *r['col'], r['seed2'], *r.get('col2', (0, 0, 0)), r.get('where2', 0), r['y0'] - BASE, r['front'], r.get('crown', 0), 0] for r in rows], '<f4'); blobs.append(P.tobytes()); head['stride'] = P.shape[1]
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-(len(h) + 4) % 4); body = []; n = 4 + len(h)
    for b in blobs: body.append(b); pad = -len(b) % 4; body.append(b'\0' * pad)
    raw = len(h).to_bytes(4, 'little') + h + b''.join(body); open(OUT + 'buildings.bin.gz', 'wb').write(gzip.compress(raw, 9, mtime=0)); s = head['sets']; say('buildings.bin', len(raw), 'raw', os.path.getsize(OUT + 'buildings.bin.gz'), 'gz', [(q['walls'], q['tris'], q['verts'], q['signs']) for q in s], 'vertices', sum(q['walls'] * 4 + q['verts'] + q['signs'] * 4 for q in s))

def finish_rows(rows, B, seedbase=11):
    import blank_walls; blank_walls.blank(rows, B)
    rng = np.random.default_rng(seedbase); per = {}
    for r in rows:
        s = per.setdefault(r['b'], rng.random(2)); r['seed'], r['seed2'] = float(s[0]), float(s[1]); r['layer'] = facts.L_[r['lay']]; r['code'] = {'plaster': 3, 'board': 4, 'brick': 5}.get(r['lay'], 3) if r['type'] in ('house', 'garage') else 0 if r['mir'] >= .2 and r['w'] >= .85 else 7 if r.get('ashlar') else CODE[r['type']]
        g = r['gf'] if r['gf'] in (0, 1, 2) else 0; r['front'] = g; r['gf'] = 0. if not g or r['H'] < 3.4 else float(np.clip(r['st'], 3.1, 5.2)) if r['H'] > r['st'] * 1.6 else float(min(r['H'] - .35, 4.6))
    return rows
