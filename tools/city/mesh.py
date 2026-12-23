# The ground as triangles: streets with their surveyed lines, kerbs, yards cut along what the map draws (walks, lanes, car parks, lawns),
# and the paint (crossings, stop lines, arrows, parking bays) as thin polygons on top. Also scene.json: what stands in the streets.
import numpy as np, math, json, gzip, collections, os
import shapely
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union, substring
from shapely.strtree import STRtree
from shapely.prepared import prep
import layout as Y, roads as R, scene, houses, relief, seams, roadmarks, exact
from layout import F, WALK, KERB, PLATFORM, geoms, frame
from roads import B

ROAD, CROSS, WALKS, KERBS, GRASS, YARD, PLAZA, GRAVEL, POI, DRIVE, TRACK, TURF, PAINT, SEAM = range(14)
CELL = 128
TEX = 176; STEP = .25                                            # the table of street lines: 2 texels of numbers, then one per 0.25 m across

class Mesh:
    def __init__(s): s.x, s.z, s.dy, s.u, s.v, s.m, s.i = [], [], [], [], [], [], []; s.n = 0; s.rib = []
    def ribbon(s, kind, a, b, h, pts, f=None):
        """A long thing of one profile (kerb, curb of the tracks, joint between two materials): only its line is sent, the game draws it out. h: its height in m; f: the share of it at each point."""
        pts = np.asarray(pts, float); s.rib.append((kind, a, b, int(round(h * 200)), pts, np.ones(len(pts)) if f is None else np.asarray(f)))
    def add(s, xz, dy, uv, mat, tri):
        xz = np.asarray(xz, float).reshape(-1, 2); k = len(xz)
        s.x.append(xz[:, 0]); s.z.append(xz[:, 1]); s.dy.append(np.broadcast_to(np.asarray(dy, float), (k,))); uv = np.broadcast_to(np.asarray(uv, float), (k, 2)); s.u.append(uv[:, 0]); s.v.append(uv[:, 1])
        s.m.append(np.broadcast_to(np.asarray(mat, np.uint8), (k, 4))); s.i.append(np.asarray(tri, np.int64).reshape(-1, 3) + s.n); s.n += k
    def poly(s, g, dy, mat, cell, uvf=None, tree=None):
        """A polygon cut into cells (the ground is not flat), each triangulated. tree: cells.Tree, smaller cells where the ground bends."""
        for p in geoms(g):
            if p.area < .004: continue
            x0, z0, x1, z1 = p.bounds; pp = prep(p)
            for i in range(int(x0 // cell), int(x1 // cell) + 1):
                for j in range(int(z0 // cell), int(z1 // cell) + 1):
                  for a0, b0, w0 in (tree.leaves(i, j) if tree else ((i * cell, j * cell, cell),)):
                    c = box(a0, b0, a0 + w0, b0 + w0); more = tree.beside(a0, b0, w0) if tree else ()
                    if pp.contains(c): parts = [c]
                    elif pp.intersects(c): parts = geoms(p.intersection(c))
                    else: continue
                    for q in parts:
                        if q.area < .001: continue
                        if len(q.exterior.coords) > 5: q = q.simplify(.012)
                        if more: q = tree.stitch(q, more)
                        r = np.asarray(q.exterior.coords)[:-1]
                        if len(r) == 4 and not q.interiors and q.area > w0 * w0 * .999: tri = [[0, 1, 2], [0, 2, 3]]
                        else:
                            t = shapely.constrained_delaunay_triangles(q); V = {}; vs = []; tri = []
                            for g3 in t.geoms:
                                ids = []
                                for c3 in g3.exterior.coords[:3]:
                                    k = (round(c3[0], 3), round(c3[1], 3))
                                    if k not in V: V[k] = len(vs); vs.append(c3[:2])
                                    ids.append(V[k])
                                if len(set(ids)) == 3: tri.append(ids)
                            r = np.array(vs)
                            if not tri: continue
                        s.add(r, dy, uvf(r) if uvf else (0, 0), mat, tri)
    def strip(s, rows, dys, us, vs, mats):
        """rows: (n, k, 2) points; between neighbours a quad. us (k,), vs (n,), dys (k,) or (n, k), mats (k-1) one per column."""
        n, k, _ = rows.shape
        for c in range(k - 1):
            q = rows[:, c:c + 2].reshape(-1, 2); a = np.arange(n - 1) * 2
            tri = np.concatenate([np.stack([a, a + 1, a + 3], 1), np.stack([a, a + 3, a + 2], 1)])
            s.add(q, np.tile(dys[c:c + 2], n) if np.ndim(dys) == 1 else dys[:, c:c + 2].reshape(-1), np.stack([np.tile(us[c:c + 2], n), np.repeat(vs, 2)], 1), mats[c], tri)
    def done(s):
        x, z, dy, u, v = [np.concatenate(a) for a in (s.x, s.z, s.dy, s.u, s.v)]; m = np.concatenate(s.m); i = np.concatenate(s.i)
        w = np.stack([np.round(x * 1000), np.round(z * 1000), np.round(dy * 10000), np.round(u * 200), np.round(v * 200)], 1).astype(np.int64); w = np.column_stack([w, m.astype(np.int64) @ np.array([1, 256, 65536, 1 << 24])]); _, first, inv = np.unique(w, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); x, z, dy, u, v, m, i = x[first], z[first], dy[first], u[first], v[first], m[first], inv[i]      # one vertex for all cells and pieces that meet there
        # all triangles face up
        a = (x[i[:, 1]] - x[i[:, 0]]) * (z[i[:, 2]] - z[i[:, 0]]) - (x[i[:, 2]] - x[i[:, 0]]) * (z[i[:, 1]] - z[i[:, 0]])
        flip = (a > 0) & (m[i[:, 0], 0] != KERBS); i[flip] = i[flip][:, [0, 2, 1]]
        keep = (np.abs(a) > 1e-4) | (m[i[:, 0], 0] == KERBS); i = i[keep]
        cx, cz = np.floor((x[i].mean(1) - F['x0']) / CELL).astype(int), np.floor((z[i].mean(1) - F['z0']) / CELL).astype(int)
        key = cz * 1000 + cx; o = np.argsort(key, kind='stable'); i, key = i[o], key[o]; ks, st = np.unique(key, return_index=True); en = np.append(st[1:], len(key))
        # vertices in the order of use: compresses better and caches better
        flat = i.reshape(-1); _, first, inv = np.unique(flat, return_index=True, return_inverse=True); rank = np.empty(len(first), np.int64); rank[np.argsort(first)] = np.arange(len(first)); order = flat[np.sort(first)]; i = rank[inv].reshape(-1, 3)
        return x[order], z[order], dy[order], u[order], v[order], m[order], i, [[int(k % 1000), int(k // 1000), int(a) * 3, int(b - a) * 3] for k, a, b in zip(ks, st, en)]

def trims(edges):
    """Where each street's strip begins and ends: clear of everything that crosses it."""
    st = [e for e in edges if e['m']['t'] != 'alley']; at = collections.defaultdict(list)
    for e in st: at[e['a']].append(e); at[e['b']].append(e)
    strips = [LineString(e['p']).buffer(e['w'] / 2 + .3, cap_style='flat', join_style='mitre') for e in st]; T = STRtree(strips); idx = {id(e): i for i, e in enumerate(st)}
    for e in st:
        l = LineString(e['p']); L = l.length; e['trim'] = [0., 0.]; e['cross'] = [1, 1]
        for end, k in enumerate((e['a'], e['b'])):
            others = [o for o in at[k] if o is not e]
            if not others: e['cross'][end] = 0; continue
            if len(others) == 1 and abs(others[0]['w'] - e['w']) < 1.1:
                o = others[0]; p = e['p'] if end == 0 else e['p'][::-1]; q = o['p'] if o['a'] == k else o['p'][::-1]; u, v = p[1] - p[0], q[1] - q[0]
                if np.dot(u, v) / (np.hypot(*u) * np.hypot(*v)) < -.97: e['cross'][end] = 0; continue
            near = [strips[j] for j in T.query(Point(l.coords[0 if end == 0 else -1]).buffer(45)) if j != idx[id(e)]]; s = 0.; hw = e['w'] / 2 + 1
            near = [g for g in near if g.distance(Point(l.coords[0 if end == 0 else -1])) < 3]
            while s < L * .47:
                c, t, n = frame(e, s if end == 0 else L - s, 1); x = LineString([tuple(c - n * hw), tuple(c + n * hw)])
                if not any(g.intersects(x) for g in near): break
                s += .5
            e['trim'][end] = min(s + 4.2, L * .47)
    return st

def table_row(e, L, ends, trax):
    """One street in the table: [width, length, where its lines begin at either end] [node kinds, tracks] then across: nearest line (distance, kind), nearest lane middle."""
    r = np.zeros((TEX, 4), np.float32); r[0] = [e['w'], L, ends[0], ends[1]]; r[1] = [ends[2], ends[3], 0, 1 if e['marks'] else 0]; x = (np.arange(TEX - 2) - (TEX - 2) / 2 + .5) * STEP; r[2:, 0] = 9.; r[2:, 2] = 9.
    M = [(o, k) for o, k in e['marks']]
    if M: o = np.array([m[0] for m in M]); d = x[:, None] - o[None]; j = np.abs(d).argmin(1); r[2:, 0] = o[j]; r[2:, 1] = np.array([m[1] for m in M])[j]
    else: r[2:, 0] = 99.
    c = []
    if e['lay']:
        for sg in (1, -1):
            if (e['lay']['f'] if sg > 0 else e['lay']['b']):
                try: c += [m * sg for m in scene.lanes_of(e, sg)[0]]
                except Exception: pass
    if e['m']['n'] == 'Main Street' and e['lay'] and e['p'][0][1] > -600:               # its cycle lanes are painted green; where cars share the lane (osm: shared_lane), a green band in its middle
        for o, k in M:
            if k == 6: s_ = min((q for q, kk in M if kk == 5), key=lambda q: abs(q - o), default=o); r[2:, 3] = np.maximum(r[2:, 3], (x > min(o, s_)) & (x < max(o, s_)))
        if not any(k == 6 for _, k in M) and c and any('shared_lane' in str(t) for t in e['lay']['tags']):
            for sg in (1, -1):
                l_ = [m for m in c if m * sg > 0]
                if l_: m = max(l_, key=abs); r[2:, 3] = np.maximum(r[2:, 3], np.abs(x - m) < .75)
    if c: c = np.array(c); r[2:, 2] = c[np.abs(x[:, None] - c[None]).argmin(1)]
    else: r[2:, 2] = 99.
    return r

def run(st, OUT, say, only=None):
    """only: a box; the yards of that part alone (to look at a change quickly)."""
    edges, stubs, road, pos = st['edges'], st['stubs'], st['roadway'], st['pos']; M = Mesh(); fbox = box(F['x0'], F['z0'], F['x1'], F['z1'])
    import geo; from rasterio import features; from rasterio.transform import from_origin; DL = np.load(geo.C + 'delit.npy', mmap_mode='r')
    def tar(g):
        """How light the tar is there in the aerial photo (its shadows taken out): median over what is grey, for cars and crowns are not. A byte, 255 = .4."""
        x0, z0, x1, z1 = g.bounds; i0, i1, j0, j1 = max(0, int(x0 - F['x0'])), int(x1 - F['x0']) + 1, max(0, int(z0 - F['z0'])), int(z1 - F['z0']) + 1; a = np.asarray(DL[j0:j1, i0:i1])
        if a.size < 60: return 0
        m = features.rasterize([g.buffer(-1.) if g.area > 60 and not g.buffer(-1.).is_empty else g], a.shape[:2], transform=from_origin(F['x0'] + i0, F['z0'] + j0, 1, -1), fill=0) > 0; a = a[m]
        if len(a) < 12: return 0
        s = a.max(1) - a.min(1); a = a[s < .22 * a.max(1)] if (s < .22 * a.max(1)).sum() > 8 else a; return int(np.clip(np.median(a @ np.array([.3, .59, .11])), .075, .2) / .4 * 255)
    import trax; TR, PL = st['osm']['tracks'], st['osm']['platforms']; bed = trax.beds(TR, PL); whole = unary_union([bed] + PL); under = bed.buffer(-.3); prep(whole)
    S = trims(edges + stubs); strips = []; rows_ = []
    for e in edges + stubs: e.pop('stop', None); e.setdefault('marks', []); e.setdefault('lay', None); e.setdefault('trax', False)
    zeb = st['cross_paint']; bars = scene.lines_at(st, say) + roadmarks.along(st, say) + roadmarks.tapers(st) + exact.paint(say) + exact.brick(); I = st['iron']; bays = st['bays'] if only and 'bays' in st else scene.bays(st, say); ends = {}
    Z = [z[0].buffer(1.7, cap_style='flat') for z in st['zebra'] if z[1] != 'no']; ZT = STRtree(Z)
    for rid, e in enumerate(S):
        l = LineString(e['p']); a, b = e['trim']; L = l.length - a - b; node = lambda k: 2 if k in st['signal'] else 1
        if L < 2: rows_.append(np.zeros((TEX, 4), np.float32)); continue
        n = max(1, int(math.ceil(L / 8))); hw = e['w'] / 2; lat = np.array([-hw, 0, hw]); xs = []
        for j in range(n + 1): c, t, nn = frame(e, a + L * j / n, 1); xs.append(c[None] + nn[None] * lat[:, None])
        xs = np.array(xs); mat = [ROAD, rid & 255, rid >> 8, tar(LineString(xs[:, 1]).buffer(hw, cap_style='flat'))]; vs = np.linspace(0, L, n + 1)
        if not e['trax']: M.strip(xs, np.zeros(3), lat, vs, [mat] * 2)
        else:                                                                       # the street on either side of its tracks
            iv = []
            for x in xs:
                g = LineString([x[0], x[2]]).intersection(whole); u = (x[2] - x[0]) / (2 * hw); q = [float((np.array(c) - x[1]) @ u) for p in getattr(g, 'geoms', [g]) for c in p.coords] if not g.is_empty else []; iv.append((min(q) + .3, max(q) - .3) if q else None)
            for j in range(n):
                A, C = iv[j], iv[j + 1]
                for a0, a1, c0, c1 in ([(-hw, A[0], -hw, C[0]), (A[1], hw, C[1], hw)] if A and C else [(-hw, 0, -hw, 0), (0, hw, 0, hw)]):
                    if max(a1 - a0, c1 - c0) < .05: continue
                    f = lambda i, o: xs[i, 1] + (xs[i, 2] - xs[i, 0]) / (2 * hw) * o
                    M.add([f(j, a0), f(j, a1), f(j + 1, c1), f(j + 1, c0)], 0, [(a0, vs[j]), (a1, vs[j]), (c1, vs[j + 1]), (c0, vs[j + 1])], mat, [[0, 1, 2], [0, 2, 3]])
        strips.append(Polygon(np.vstack([xs[:, 0], xs[::-1, -1]])).buffer(0)); q_ = []
        for q, k in enumerate((e['a'], e['b'])):                 # the lines stop at the stop line, before the crossing or at the corner
            s0 = e['trim'][q] + (.6 if e['cross'][q] else 0); stop = (e.get('stop') or [None, None])[q]
            for j in ZT.query(l):
                x = Z[j].intersection(l)
                if x.is_empty: continue
                lo, hi = sorted(l.project(Point(v)) for v in (x.coords[0], x.coords[-1])) if x.geom_type == 'LineString' else (0, 0); d0, d1 = (lo, hi) if q == 0 else (l.length - hi, l.length - lo)
                if d0 < 26 + e['trim'][q] and d1 < l.length * .45: s0 = max(s0, d1 + .7)
            if stop is not None: s0 = max(s0, stop + .1)
            q_.append(s0 - a if q == 0 else L - (s0 - b))
        if e.get('hand'):                                                          # part of this street is drawn by hand: the table's lines end where that begins
            h0, h1 = e['hand']; q_ = [q_[0], min(q_[1], h0 - a)] if h0 > l.length - h1 else [max(q_[0], h1 - a), q_[1]]
        for q, (T, _) in e.get('taper', {}).items(): q_[q] = max(q_[0], T - a) if q == 0 else min(q_[1], L - T + b)     # there the lines swing over, in paint
        rows_.append(table_row(e, L, [q_[0], q_[1], 0 if not e['cross'][0] else node(e['a']), 0 if not e['cross'][1] else node(e['b'])], e['trax']))
    # what lies between the strips, and medians cut out of them
    rest = road.intersection(fbox).difference(unary_union(strips)).difference(under).buffer(.015, join_style='mitre'); [M.poly(g, 0, [CROSS, 0, 0, tar(g)], 16) for g in geoms(rest)]; say('streets', M.n, 'vertices')
    warn, tot_, rl_ = trax.mesh(M, TR, bed, TRACK, 2, PL, .004, unary_union(strips)); say('tracks', round(tot_), 'm on their bed,', round(rl_), 'm of crossing rails', len(PL), 'platforms', len(warn), 'warning strips')
    # ---- kerbs round every block and island; lower where a lane, a car park's way or a crossing meets them
    RL = st['relief']; blocks = [g for g in geoms(fbox.difference(road)) if g.area > 1.5]; ramps = []; plates = []; lots = [l for l in st['lots'] if l['kind'] != 'canopy']
    for K in RL['rings']:
        P, s, f = K['p'], K['s'], K['f']; line = LineString(P); d = np.diff(P, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; nn = np.stack([-d[:, 1], d[:, 0]], 1); prev = np.roll(nn, 1, 0); nv = nn + prev; nv = np.vstack([nv, nv[:1]]); nl = (nv * np.vstack([nn, nn[:1]])).sum(1); nv = nv / np.clip(nl, .6, 4)[:, None]; k0 = 0
        while k0 < len(d):
            k1 = k0
            while k1 < len(d) and K['edge'][k1] == K['edge'][k0]: k1 += 1
            if not K['edge'][k0]: M.ribbon(0, 0, 0, PLATFORM if K['plat'] else KERB, P[k0:k1 + 1], f[k0:k1 + 1])
            k0 = k1
        low = (f[:-1] < .999) | (f[1:] < .999); k0 = 0
        while k0 < len(low):
            k1 = k0
            while k1 < len(low) and low[k1] == low[k0]: k1 += 1
            if low[k0] and not K['edge'][k0]:
                m = (s[k0] + s[k1]) / 2; walk = any(a <= m <= b and k == 'walk' for a, b, k, _ in K['iv']); D = .5 if K['thin'] else 1.5 if walk else 1.35; rows = P[k0:k1 + 1][:, None] + nv[k0:k1 + 1][:, None] * np.array([.16, D])[None, :, None]; g = f[k0:k1 + 1]
                M.strip(rows, np.stack([KERB * (g + (1 - g) * .16 / D) - .004, np.full(len(g), KERB - .006)], 1), np.array([.16, D]), s[k0:k1 + 1], [[DRIVE, int(walk), 0, 0]]); ramps.append(Polygon(np.vstack([rows[:, 0], rows[::-1, 1]])).buffer(0))
            k0 = k1
        for a, b, k, t in K['iv']:
            if not t or K['thin']: continue
            m = (a + b) / 2; c, e_ = np.array(line.interpolate(m).coords[0]), np.array(line.interpolate(m + .3).coords[0]); u = (e_ - c) / (math.dist(e_, c) + 1e-9); n = np.array([-u[1], u[0]]); q = [c + u * x + n * y for x, y in ((-.61, .3), (.61, .3), (.61, .91), (-.61, .91))]
            plates.append((q, [KERB * (relief.LOW + (1 - relief.LOW) * y / 1.5) + .004 for y in (.3, .3, .91, .91)]))
    say('kerbs', len(RL['rings']), 'ramps', len(ramps), 'plates with domes', len(plates))
    for p, y in RL['curbs']: q, s = relief.ring_points(p, [.22, LineString(p).length - .22], 6.); M.ribbon(1, int(y), 0, relief.CURB_H, q, np.clip(np.minimum(s, s[-1] - s) / .22, 0, 1))
    # ---- the yards: every spot has one material, and a line where two meet
    fb2 = fbox if only is None else box(*only); yard = unary_union([g.buffer(-.155, join_style='mitre', mitre_limit=2.5) for g in blocks if g.area > 3 and g.intersects(fb2)]).difference(unary_union(ramps)).intersection(fb2); lot_u = unary_union([l['poly'].buffer(.02, join_style='mitre') for l in lots] or [Polygon()]); yard = yard.difference(lot_u).difference(Y.bowl().buffer(-2.)); platU = unary_union(PL)
    [M.poly(g, KERB - .3, [YARD, 0, 0, 1], 32) for g in geoms(yard.simplify(.25)) if g.area > 2]; say('yards from afar', M.n, 'vertices')          # 1 in the last place: this one is drawn in the distance only, coloured by the photo
    import cells; tree = cells.Tree(st, say); A = seams.partition(st, yard, say); close = seams.close(st); hb = fb2.exterior; walls = [g for b in st['B'] for g in geoms(b['g'])]
    for c, o, q in seams.lines(A, yard, walls, lambda m: shapely.distance(hb, shapely.points(m)) < .3, say, tree=tree): M.ribbon(2, c, o, KERB - .006, q)
    PP = prep(platU)
    for code, G in A.items():
        n0 = M.n
        for g, uvf, sx, sy in (seams.slabs(G, st['walks'], code, st['edges'] + st['stubs'], close) if code in (scene.CONCRETE, scene.PAVING) else [(g, None, 0, 0) for g in G]): M.poly(g, (PLATFORM if PP.contains(g.representative_point()) else KERB) - .006, [YARD, code, sx, sy], 16, uvf, tree)
        say(' ', {v: k for k, v in scene.ORDER}.get(code, code), round(sum(g.area for g in G)), 'm2', M.n - n0, 'vertices')
    for l in lots:
        f, t, n = np.array(l['front']), np.array(l['t']), np.array(l['n']); M.poly(l['poly'].buffer(.03, join_style='mitre'), KERB - .002, [POI, ['garage', 'fuel', 'deck', 'wash', 'paint', 'impound'].index(l['kind']), 0, 0], 12, lambda r: np.stack([(r - f) @ t, (r - f) @ n], 1))
    # ---- raised crossings: a slab with two slopes on the street
    tops = []
    for q in RL['tables']:
        c, t = np.array(q['c']), np.array(q['t']); n = np.array([-t[1], t[0]]); a = q['flat'] + q['ramp']; lat = np.array([-q['hw'], -q['hw'] + .3, 0, q['hw'] - .3, q['hw']]); S_ = np.array([-a, -q['flat'], q['flat'], a]); tops.append((c, t, n, q))
        rows = c + t * S_[:, None, None] + n * lat[None, :, None]; H = np.where(np.abs(S_) < a - .01, q['h'], .003)[:, None] * np.array([0, 1, 1, 1, 0])[None] + .003; tb = tar(Polygon([rows[0, 0], rows[0, -1], rows[-1, -1], rows[-1, 0]]))
        M.strip(rows, H, lat + 50, S_ + a, [[YARD, scene.CONCRETE, 150, 0] if q['conc'] else [CROSS, 0, 0, max(1, int(tb * .8))]] * 4)
        for sg in (1, -1):                                                        # white triangles on the slope, pointing at the slab, two to a lane
            m = q['hw'] / 2; side = [(-m, 1)] + [(m, 1)] if q['one'] else [(sg * m, 1)]
            for o, _ in side:
                for k in (-1, 1):
                    o2 = o + k * min(.75, m * .45); w = .42; bars.append(([tuple(c - t * sg * (a - .12) + n * (o2 - w)), tuple(c - t * sg * (a - .12) + n * (o2 + w)), tuple(c - t * sg * (q['flat'] + .12) + n * o2)], 0))
    def up(r):                                                                     # how high the street stands at these points
        h = np.zeros(len(r))
        for c, t, n, q in tops:
            v = r - c; a, b = np.abs(v @ t), np.abs(v @ n); h = np.maximum(h, q['h'] * np.clip((q['flat'] + q['ramp'] - a) / q['ramp'], 0, 1) * np.clip((q['hw'] - b) / .3, 0, 1))
        return h + (.004 if (h > 0).any() else 0)
    # ---- paint
    n0 = M.n; inside = prep(road)
    TT = STRtree([Point(c).buffer(q['hw'] + 4) for c, t, n, q in tops] or [Point(1e6, 0)])
    for P, dy2 in ((zeb + bars, 0.), (bays, KERB - .006), (warn, PLATFORM - .004)):
        for poly, col in P:
            r = np.asarray(poly)
            if col == 2: M.add(r, dy2, [(0, 0), (math.dist(r[0], r[1]), 0), (math.dist(r[0], r[1]), .6), (0, .6)], [PAINT, 2, 1, 0], [[0, 1, 2], [0, 2, 3]]); continue
            if dy2 == 0 and len(TT.query(Point(r.mean(0)), predicate='within')) and (up(r) > 0).any():      # over a raised crossing: in small pieces
                if len(r) == 3: M.add(r, up(r), (0, 0), [PAINT, col, 0, 0], [[0, 1, 2]]); continue
                na, nb = [max(1, int(math.ceil(math.dist(r[i], r[j]) / .7))) for i, j in ((0, 1), (0, 3))]; g = np.array([(r[0] * (1 - i / na) + r[1] * i / na) * (1 - j / nb) + (r[3] * (1 - i / na) + r[2] * i / na) * j / nb for j in range(nb + 1) for i in range(na + 1)]); M.add(g, up(g), (0, 0), [PAINT, col, 0, 0], [t for j in range(nb) for i in range(na) for o in [j * (na + 1) + i] for t in ((o, o + 1, o + na + 2), (o, o + na + 2, o + na + 1))]); continue
            if col == 9: M.add(r, dy2, [(p[0], p[1]) for p in (r - np.floor(r[0]))], [PAINT, 9, 0, 0], [[0, 1, 2], [0, 2, 3]]); continue      # a crossing in brick
            Lx = max(math.dist(r[0], r[1]), .1); k = max(1, int(Lx / 9)) if len(r) == 4 else 1
            if dy2 == 0 and not inside.contains(Point(r.mean(0))): continue
            for i in range(k):
                q = r if k == 1 else np.array([r[0] + (r[1] - r[0]) * i / k, r[0] + (r[1] - r[0]) * (i + 1) / k, r[3] + (r[2] - r[3]) * (i + 1) / k, r[3] + (r[2] - r[3]) * i / k]); M.add(q, dy2, (0, 0), [PAINT, col, 0, 0], [[0, 1, 2], [0, 2, 3]] if len(q) == 4 else [[0, 1, 2]])
    for q, y in plates: M.add(q, y, [(0, 0), (1.22, 0), (1.22, .61), (0, .61)], [PAINT, 2, 0, 0], [[0, 1, 2], [0, 2, 3]])
    # ---- lids, valve covers, inlets, patches (iron.py): u, v are metres from the corner of the thing
    a8 = np.arange(12) * math.tau / 12; fan = [[0, i, i + 1] for i in range(1, 11)]
    for k, x, z, h, mm in I['lids']: o = np.stack([np.cos(a8), np.sin(a8)], 1); r_, R_ = ((.36, .50) if k == 0 else (.11, .20)); c, s_ = math.cos(h), math.sin(h); q = np.array([x, z]) + np.stack([o[:, 0] * c - o[:, 1] * s_, o[:, 0] * s_ + o[:, 1] * c], 1) * R_; M.add(q, up(q) + .002, o * R_ + 1., [PAINT, 3 if k == 0 else 4, 0, 0], fan)
    for x, z, tx, tz, nx, nz in I['inlets']:
        c, t, n = np.array([x, z]), np.array([tx, tz]), np.array([nx, nz]); M.add([c - t * .46 + n * .045, c + t * .46 + n * .045, c + t * .46 + n * .47, c - t * .46 + n * .47], 0., [(0, 0), (.92, 0), (.92, .425), (0, .425)], [PAINT, 5, 0, 0], [[0, 1, 2], [0, 2, 3]])
        M.add([c - t * .62 + n * .014, c + t * .62 + n * .014, c + t * .62 + n * .006, c - t * .62 + n * .006], [.02, .02, .115, .115], [(0, 0), (1.24, 0), (1.24, .1), (0, .1)], [PAINT, 6, 0, 0], [[0, 1, 2], [0, 2, 3]])
    for x, z, tx, tz, hl, w, mm in I['patches']:
        c, t, n = np.array([x, z]), np.array([tx, tz]), np.array([-tz, tx]); k = max(1, round(hl / 2)); g_ = np.array([c + t * hl * (2 * i / k - 1) + n * w * s_ for i in range(k + 1) for s_ in (-1, 1)]); M.add(g_, -.004, [(2 * hl * i / k, w * (s_ + 1)) for i in range(k + 1) for s_ in (-1, 1)], [PAINT, 8, int(min(255, hl * 30)), int(min(255, w * 100))], [t_ for i in range(k) for t_ in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))])
    say('paint', M.n - n0, 'vertices')
    x, z, dy, u, v, m, i, ch = M.done(); say('ground', len(x), 'vertices', len(i), 'triangles', len(ch), 'chunks')
    T = np.stack(rows_).astype('<f4')
    fold = lambda a, w: np.frombuffer(((a.astype(np.int64) << 1) ^ (a.astype(np.int64) >> 63)).astype(f'<u{w}').tobytes(), np.uint8).reshape(len(a), w).T.tobytes()      # byte planes, small numbers of either sign small: a third less to send (src/city/ground.ts, enc 2)
    dif = lambda a, w=4: (lambda d: fold(d if w > 2 else (d + 32768) % 65536 - 32768, w))(np.diff(a.astype(np.int64), prepend=0)); i_ = i.reshape(-1).astype(np.int64); below = np.r_[-1, np.maximum.accumulate(i_)[:-1]] + 1 - i_
    blob = [dif(np.round(x * 100)), dif(np.round(z * 100)), fold(below, 4), T.tobytes(), dif(np.round(u * 100), 2), dif(np.round(np.where(np.isin(m[:, 0], (YARD, PAINT)), np.clip(v, 0, 327) * 100, np.clip(v, 0, 3270) * 10)), 2), fold(np.round(dy * 1000), 2), m.tobytes()]
    i16 = lambda a: fold(np.concatenate([np.diff(np.round(p[:, a] * 100).astype(np.int32), prepend=int(round(p[0, a] * 100))) for *_, p, f in M.rib]), 2); rb = [np.array([[round(p[0, 0] * 100), round(p[0, 1] * 100)] for *_, p, f in M.rib], '<i4').tobytes(), i16(0), i16(1), np.array([len(r[4]) for r in M.rib], '<u2').tobytes(), np.array([r[:4] for r in M.rib], np.uint8).tobytes(), np.concatenate([np.round(np.clip(f, 0, 1) * 255) for *_, f in M.rib]).astype(np.uint8).tobytes()]; blob += [b'\0' * (-sum(map(len, blob)) % 4)] + rb; say('ribbons', len(M.rib), 'points', sum(len(r[4]) for r in M.rib))
    open(OUT + 'ground.bin', 'wb').write(gzip.compress(b''.join(blob), 9, mtime=0))
    if not only:
        from area import TREE; T = np.array(st['furn']['trees']); q8 = np.round(np.stack([(T[:, 0] + 2200) * TREE, T[:, 1] * 100, (T[:, 2] + 1000) * 28, T[:, 4] * 100, T[:, 5] * 1000, T[:, 6] * 1000, T[:, 7] * 1000, T[:, 3]], 0)[:, np.lexsort((T[:, 0], T[:, 2] // 64))]).clip(0, 65535).astype('<u2'); open(OUT + 'treesat.bin.gz', 'wb').write(gzip.compress(np.diff(q8, axis=1, prepend=0).astype('<u2').tobytes(), 9, mtime=0))
    J = dict(iron=1, n=len(x), tri=len(i), cell=CELL, chunks=ch, roads=[TEX, len(rows_)], rib=[len(M.rib), sum(len(r[4]) for r in M.rib)], enc=2)
    if only: J0 = json.load(open(OUT + 'scene.json', encoding='utf8')); J0['ground'] = J; json.dump(J0, open(OUT + 'scene.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); return
    import far; far.neighbours(st, say); houses.pack(*st['meshes'], st['rows'], OUT, say)
    json.dump(dict(ground=J, buildings=[], furn=furn(st), names=dict(size=st['atlas'], rects=[None if r is None else [round(v, 5) for v in r] for r in st['rects']])), open(OUT + 'scene.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
    say('ground.bin', os.path.getsize(OUT + 'ground.bin'), 'scene.json', os.path.getsize(OUT + 'scene.json'))

def furn(st):
    r = lambda row: [round(float(v), 2) for v in row]
    f = st['furn']; g = st['g']
    # where streets leave the map: a barrier across
    ends = []
    for e in st['stubs']:
        l = LineString(e['p']); b = box(B['x0'], B['z0'], B['x1'], B['z1']).exterior; x = l.intersection(b)
        for p in ([x] if x.geom_type == 'Point' else getattr(x, 'geoms', [])):
            if p.geom_type != 'Point': continue
            c, t, n = frame(e, l.project(p), 1); ends.append(r([c[0], Y.bil(g, *c), c[1], Y.head(t), e['w']]))
    return dict(lamps=[r(l) for l in f['lamps']], signals=[r(l) for l in f['signals']], poles=[[r(p) for p in q] for q in f['poles']], small=[r(l) for l in f['small']], ends=ends, wire=[[r(p) for p in q] for q in f['wire']], masts=[r(l) for l in f['masts']], fences=st.get('barriers', []))
