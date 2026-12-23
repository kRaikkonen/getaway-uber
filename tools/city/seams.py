# The ground beside the streets as clean areas: what OSM draws keeps its line; what only the aerial photo shows is traced once, straightened
# along the streets and walks near it, its bends rounded, crumbs given to their neighbour. Every spot has one material, and where two
# materials meet there is a line (kind, points) from which the game makes the joint: turf over a dark gap, a sealed joint, a crumbled edge.
import numpy as np, math, collections
from scipy import ndimage as ndi
import shapely
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union, linemerge, polygonize
from shapely.strtree import STRtree
import scene
from layout import F, W1, H1, geoms
from scene import CONCRETE, ASPHALT, GRASS, PLANTS, WATER, PAVING, TURF, SAND
KERB_, SOFT, HARD = 9, (GRASS, PLANTS, TURF, SAND), (CONCRETE, PAVING, ASPHALT, 9)
Q = .5                                                                               # the classes are traced on this grid

def polys(g): return [p for p in geoms(g) if p.area > 1e-4] if not g.is_empty else []

def only(g): return MultiPolygon(polys(g))
def over(f, a, b, grid=.001):
    """An overlay on the millimetre grid: areas in, areas out."""
    a, b = only(a), only(b)
    try: return only(f(a, b, grid_size=grid))
    except shapely.GEOSException: return only(f(only(a.buffer(0)), only(b.buffer(0)), grid_size=grid * 2))

def straight(c, closed, axes, tol=.7, turn=15.):
    """A traced line made by a gardener's string: corners kept, sides turned to a near axis (street or walk), wide bends rounded."""
    l = LineString(c)
    if l.length < 3: return c if not closed else c
    p = np.asarray(l.simplify(tol).coords)
    if closed:                                                                       # begin a ring at its sharpest corner
        r = p[:-1]
        if len(r) < 3: return c
        a, b = r - np.roll(r, 1, 0), np.roll(r, -1, 0) - r; k = int(np.argmin((a * b).sum(1) / (np.hypot(*a.T) * np.hypot(*b.T) + 1e-9))); r = np.roll(r, -k, 0); p = np.vstack([r, r[:1]])
    n = len(p) - 1
    if n < 1: return c
    d = np.diff(p, axis=0); L = np.hypot(*d.T); m = (p[:-1] + p[1:]) / 2; th = np.arctan2(d[:, 1], d[:, 0])
    for i in range(n):
        if L[i] < 2.2: continue
        e = [((a - th[i] + math.pi / 4) % (math.pi / 2)) - math.pi / 4 for a in axes]; k = min(e, key=abs) if e else 9
        if abs(k) < math.radians(turn if L[i] < 12 else turn / 2): th[i] += k
    t = np.stack([np.cos(th), np.sin(th)], 1); q = [p[0]]
    for i in range(1, n):                                                            # the corners: where neighbouring sides meet
        a, b = t[i - 1], t[i]; x = a[0] * b[1] - a[1] * b[0]
        if abs(x) < .26: q.append(p[i]); continue
        s = ((m[i] - m[i - 1])[0] * b[1] - (m[i] - m[i - 1])[1] * b[0]) / x; v = m[i - 1] + a * s; q.append(v if math.dist(v, p[i]) < 1.6 + tol else p[i])
    q.append(p[-1]); q = np.array(q)
    for w in (.25, .25) if tol < 1.8 else ():                                                             # round: gentle bends wholly, corners at a quarter metre
        out = [q[0]]
        for i in range(1, len(q) - 1):
            a, b = q[i] - q[i - 1], q[i + 1] - q[i]; la, lb = np.hypot(*a), np.hypot(*b)
            if la < .05 or lb < .05: continue
            cs = (a @ b) / (la * lb); lim = .3 if cs < .5 or tol > 1 else 2.5
            if cs > .995: out.append(q[i]); continue
            out += [q[i] - a / la * min(la * w, lim), q[i] + b / lb * min(lb * w, lim)]
        out.append(q[-1]); q = np.array(out)
    return q

def doubt(st, X0, Z0, shape, tr):
    """Where the photo's class counts for nothing: right beside a house (the picture shows its wall and eaves leaning over), and in the yards of dwellings whatever looks like tar or dull paving (bare crowns, shade, brown lawn)."""
    from rasterio import features; import geo
    bb = box(X0, Z0, X0 + shape[1] * Q, Z0 + shape[0] * Q); near = [b for b in st['B'] if b['g'].intersects(bb)]; m = lambda L: features.rasterize(L or [Point(X0 - 99, 0).buffer(1)], shape, transform=tr, fill=0) > 0
    wall = m([b['g'].buffer(1.4) for b in near]); home = m([b['g'].buffer(15) for b in near if b.get('type') in ('house', 'detached', 'residential', 'terrace', 'garage', 'garages', 'shed') or b.get('type') == 'apartments' and b['g'].area < 420])
    k = int(1 / Q); i, j = int(round(X0 - F['x0'])), int(round(Z0 - F['z0'])); a = np.asarray(np.load(geo.C + 'delit.npy', mmap_mode='r')[j:j + shape[0] // k, i:i + shape[1] // k]); c = st['cover2'][j:j + shape[0] // k, i:i + shape[1] // k]; lum = a @ np.array([.3, .59, .11]); dull = (c == 0) | (c == 3) & ((lum < .19) | (a.max(2) - a.min(2) > .22 * a.max(2))); return wall | home & np.repeat(np.repeat(dull, k, 0), k, 1)

def close(st, reach=14.):
    """What a driver sees from near by: round every street and lane. Beyond it the ground is drawn more plainly."""
    return unary_union([st['roadway']] + [LineString(e['p']).buffer(2.6) for e in st['edges'] if e['m']['t'] == 'alley']).buffer(reach, quad_segs=3).simplify(1.)

def traced(st, taken, area, say, near):
    """The photo's classes where nobody drew anything, as polygons without gaps: [(class, polygon)]."""
    from rasterio import features; from rasterio.transform import from_origin
    x0, z0, x1, z1 = area.bounds; i0, j0 = max(0, int((x0 - F['x0']) // 1) - 6), max(0, int((z0 - F['z0']) // 1) - 6); i1, j1 = min(W1, int(x1 - F['x0']) + 7), min(H1, int(z1 - F['z0']) + 7); X0, Z0 = F['x0'] + i0, F['z0'] + j0
    k = int(1 / Q); c = st['cover2'][j0:j1, i0:i1]; tr = from_origin(X0, Z0, Q, -Q); shape = (c.shape[0] * k, c.shape[1] * k)
    occ = features.rasterize([g for g in polys(taken.intersection(box(X0, Z0, X0 + c.shape[1], Z0 + c.shape[0])))] or [Point(X0 - 99, 0).buffer(1)], shape, transform=tr, fill=0) > 0
    d = ndi.distance_transform_edt(~occ) * Q; sure = (d >= np.minimum(1.2, .9 * ndi.maximum_filter(d, 7))) & ~occ & ~doubt(st, X0, Z0, shape, tr)      # right beside a drawn line the photo's class is the line's own blur: ask a little further in
    up = lambda a: np.repeat(np.repeat(a, k, 0), k, 1); n = ndi.gaussian_filter(sure.astype(np.float32), 1.5 / Q * .8) + 1e-6
    # first soft or hard, finely; then what kind, over a wider reach: a bright patch in a car park is not a slab, a shaded one in a walk not tar
    disc = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .3; f = lambda a, s: ndi.gaussian_filter((a & sure).astype(np.float32), s / Q); soft = up((c == 1) | (c == 2)); hard = f(soft, 1.2) < .5 * ndi.gaussian_filter(sure.astype(np.float32), 1.2 / Q)
    tar = hard & (f(up(c == 0), 4.) > f(up(c == 3), 4.) * 1.1); tar = ndi.binary_opening(tar | ~hard & ndi.binary_dilation(tar, iterations=1), disc(3)) & hard; bed = ~hard & (f(up(c == 2), 2.) > f(up(c == 1), 2.) * 1.25); bed = ndi.binary_opening(bed, disc(1)); cls = np.where(hard, np.where(tar, 0, 3), np.where(bed, 2, 1)).astype(np.uint8)
    byroad = features.rasterize(polys(near.intersection(box(X0, Z0, X0 + c.shape[1], Z0 + c.shape[0]))) or [Point(X0 - 99, 0).buffer(1)], shape, transform=tr, fill=0) > 0
    hall = features.rasterize([b['g'].buffer(-.8) for b in st['B'] if b['g'].area > 400 and b.get('type') != 'roof'] or [Point(X0 - 99, 0).buffer(1)], shape, transform=tr, fill=0) > 0
    far = n < .02; ix = ndi.distance_transform_edt(far, return_distances=False, return_indices=True); cls = cls[ix[0], ix[1]]; cls[hall] = 3                 # nobody sees the ground under a big building
    for lim in (16, 40, 160):                                                             # crumbs take what lies round them (cells of a quarter square metre)
        lab = np.zeros(shape, np.int32); o = 0
        for q in range(4): a, m = ndi.label(cls == q); lab[a > 0] = a[a > 0] + o; o += m
        size = np.bincount(lab.reshape(-1)); small = size[lab] < lim
        if lim > 40: small &= np.bincount(lab.reshape(-1), weights=byroad.reshape(-1))[lab] == 0
        ix = ndi.distance_transform_edt(small, return_distances=False, return_indices=True); cls = cls[ix[0], ix[1]]
    rings = [Polygon(g['coordinates'][0], g['coordinates'][1:]) for g, v in features.shapes(cls, transform=tr)]; net = linemerge(unary_union([r.boundary for r in rings])); arcs = list(getattr(net, 'geoms', [net]))
    guide = [LineString(e['p']) for e in st['edges'] + st['stubs']] + [l for l, w in st.get('walks', [])]; G = STRtree(guide); out = []
    def axes(p):
        a = []
        for j in G.query(p.buffer(22)):
            g = guide[j]; s = g.project(p); u, v = g.interpolate(max(0, s - 2)), g.interpolate(min(g.length, s + 2)); a.append((g.distance(p), math.atan2(v.y - u.y, v.x - u.x)))
        return [v for _, v in sorted(a)[:3]] or [0.]
    shapely.prepare(near); frame = LineString(box(X0, Z0, X0 + c.shape[1], Z0 + c.shape[0]).exterior.coords)
    for l in arcs:
        c_ = np.asarray(l.coords); mid = l.interpolate(.5, normalized=True)
        if frame.distance(mid) < .3 and l.length > 30 and frame.buffer(.3).contains(l): out.append(l); continue
        i = min(len(c_) // 2, len(c_) - 1); a, b = c_[i - 1], c_[i]; m, n_ = (a + b) / 2, np.array([b[1] - a[1], a[0] - b[0]]); n_ /= np.hypot(*n_) + 1e-9
        s = {int(cls[min(max(int((v[1] - Z0) / Q), 0), shape[0] - 1), min(max(int((v[0] - X0) / Q), 0), shape[1] - 1)]) for v in (m + n_ * .2, m - n_ * .2)}; q = straight(c_, l.is_ring, axes(mid), *(((1.5, 24.) if s <= {0, 3} else (.7, 15.)) if near.intersects(mid) else (2.6, 30.) if s <= {0, 3} else (1.9, 24.))); out.append(LineString(q) if len(q) > 1 else l)
    faces = list(polygonize(unary_union(out + [frame]))); T = {0: ASPHALT, 1: GRASS, 2: PLANTS, 3: CONCRETE}; res = collections.defaultdict(list)
    for p in faces:
        r = p.representative_point(); i, j = min(max(int((r.x - X0) / Q), 0), shape[1] - 1), min(max(int((r.y - Z0) / Q), 0), shape[0] - 1); res[T[int(cls[j, i])]].append(p)
    say('  traced', len(arcs), 'lines', len(faces), 'areas'); return res

def partition(st, yard, say):
    """Every spot of the yards has one material. {class: geometry}, disjoint, without gaps."""
    U = st['U']; got = collections.OrderedDict(); taken = Polygon(); near = close(st); near = near.intersection(yard.envelope.buffer(20))
    for name, code in scene.ORDER[::-1]:
        g = U[name]
        if g.is_empty: continue
        g = over(shapely.union, over(shapely.intersection, g.simplify(.05), near), over(shapely.difference, g.simplify(.35), near))
        g = over(shapely.difference, over(shapely.intersection, g, yard), taken)
        if g.is_empty: continue
        got.setdefault(code, []).extend(polys(g)); taken = over(shapely.union, taken, g)
    say('  drawn areas'); rest = over(shapely.difference, yard, taken); parts = polys(rest)
    outside = taken.union(box(*yard.bounds).buffer(5).difference(yard.buffer(.01))); T = traced(st, outside, yard.envelope, say, near); PT = STRtree(parts)
    dips = [d for d in st.get('relief', {}).get('dips', []) if d[5] == 1.5]; corner = shapely.union_all([Point(d[0], d[1]) for d in dips]) if dips else None
    per = collections.defaultdict(list); drawn = shapely.union_all(got.get(ASPHALT, []) or [Polygon()]).buffer(.05); shapely.prepare(drawn)
    for code, P in T.items():
        for j, k in zip(*PT.query(P, predicate='intersects')): per[k] += [(code, q) for q in polys(shapely.intersection(P[j], parts[k], grid_size=.001))]
    for k, L in per.items():
        g = parts[k]; a = collections.Counter()
        if g.area < 70 and corner is not None and g.distance(corner) < 2.5: got.setdefault(CONCRETE, []).append(g); continue      # beside a lowered kerb: what looks like soil there is the plate with domes or a shadow
        for c, q in L: a[c] += q.area
        if g.area < 400 and g.buffer(-1.9).is_empty and a:                              # the strip between kerb and walk, between two lanes: one thing, and never tar (cars and crowns' shadows look like it)
            del a[ASPHALT]; soft = a[GRASS] + a[PLANTS]; c = (GRASS if a[GRASS] >= a[PLANTS] else PLANTS) if soft > .35 * max(sum(a.values()), 1e-6) else CONCRETE if a else None
            if c is None: c = CONCRETE
            if g.area < 160 or len(a) < 2: L = [(c, g)]
            else: L = [(c if d == ASPHALT else d, q) for d, q in L]
        if corner is not None: L = [x for c, q in L for x in ([(c, q)] if c != PLANTS or q.distance(corner) > 3.5 else [(CONCRETE, q)] if q.area < 70 else [(CONCRETE, v) for v in polys(q.intersection(corner.buffer(3.5)))] + [(c, v) for v in polys(q.difference(corner.buffer(3.5)))])]
        for c, q in L: got.setdefault(c, []).append(q) if c != ASPHALT or q.area > 150 or drawn.intersects(q) else got.setdefault('shade', []).append(q)
    say('  cut to the yards')
    # crumbs and slivers go to the neighbour they share most of their edge with
    items = [[c, p] for c, P in got.items() for p in P]
    for rnd in range(3):
        T_, own = bits([p for _, p in items]); a = np.array([p.area for _, p in items]); per = np.array([p.length for _, p in items]); off = ~shapely.intersects(near, [p for _, p in items]); weak = (a < 2.5) | (a / per < .16) & (a < 40) | off & ((a < 18) | (a / per < .45) & (a < 120)); bad = np.flatnonzero(np.array([c == 'shade' for c, _ in items]) | weak); join = 0; new = [c for c, _ in items]
        for i in bad:
            c, p = items[i]; b = p.buffer(.03); tot = collections.Counter()
            for u in T_.query(b):
                j = own[u]
                if j == i or items[j][0] == 'shade' or a[j] <= a[i] and weak[j]: continue
                tot[items[j][0]] += b.intersection(T_.geometries[u]).area
            if c == 'shade' and len(tot) > 1: tot.pop(ASPHALT, 0)
            if c == 'shade' and not tot: tot[CONCRETE] = 1
            if tot: k = tot.most_common(1)[0][0]; join += k != c; new[i] = k
        for i, c in enumerate(new): items[i][0] = c
        by = collections.defaultdict(list); [by[c].append(p) for c, p in items]; items = [[c, p] for c, P in by.items() for p in polys(shapely.union_all(P, grid_size=.001))]
        if not join: break
    say('  crumbs joined, areas', len(items)); return {c: [p for d, p in items if d == c] for c in dict.fromkeys(c for c, _ in items)}

def bits(P, most=160):
    """Big areas in small pieces, so that asking what lies at a point is quick: pieces, and which area each is of."""
    out, own = [], []; todo = [(p, i) for i, p in enumerate(P)]
    while todo:
        p, i = todo.pop()
        if p.is_empty or p.geom_type not in ('Polygon', 'MultiPolygon', 'GeometryCollection'): continue
        if p.geom_type != 'Polygon': todo += [(g, i) for g in p.geoms]; continue
        x0, z0, x1, z1 = p.bounds
        if shapely.get_num_coordinates(p) <= most or max(x1 - x0, z1 - z0) < 2: out.append(p); own.append(i); continue
        c = ((x0, z0, (x0 + x1) / 2, z1), ((x0 + x1) / 2, z0, x1, z1)) if x1 - x0 > z1 - z0 else ((x0, z0, x1, (z0 + z1) / 2), (x0, (z0 + z1) / 2, x1, z1))
        try: todo += [(shapely.clip_by_rect(p, *b), i) for b in c]
        except shapely.GEOSException: out.append(p); own.append(i)
    return STRtree(out), np.array(own)

def lines(P, yard, walls, edge, say, cell=16., tree=None):
    """Where two materials meet: [(soft or raised class, other class, points with the raised one on the left of travel... see side)]."""
    out = []; cls, geo_ = zip(*[(c, p) for c, L in P.items() for p in L]); T, own = bits(geo_); cls = np.array(cls); W, _ = bits(walls); tot = collections.Counter()
    for c, p in zip(cls, geo_):
        if c not in SOFT and c not in (CONCRETE, PAVING): continue
        for ri, r in enumerate([p.exterior, *p.interiors]):
            q = np.asarray(r.coords)
            if r.is_ccw != (ri == 0): q = q[::-1]                               # the area lies on the left in (x, z)
            pts = [q[:1]]                                                              # further points where the ground's cells are cut
            for a, b in zip(q[:-1], q[1:]):
                s = {1.}
                for k in (0, 1):
                    lo, hi = sorted((a[k], b[k]))
                    if hi - lo > 1e-6: s |= {(v * cell - a[k]) / (b[k] - a[k]) for v in range(math.ceil(lo / cell), math.floor(hi / cell) + 1)}
                if tree: s |= tree.along(a, b)
                pts.append(a + (b - a) * np.array(sorted(v for v in s if 1e-4 < v <= 1))[:, None])
            q = np.vstack(pts); d = np.diff(q, axis=0); L = np.hypot(*d.T); keep = L > .004; q = np.vstack([q[:-1][keep], q[-1:]]); d = np.diff(q, axis=0); L = np.hypot(*d.T)
            if len(d) < 3: continue
            n = np.stack([d[:, 1], -d[:, 0]], 1) / L[:, None]; m = (q[:-1] + q[1:]) / 2; o = shapely.points(m + n * .1); other = np.full(len(m), KERB_, int); i, j = T.query(o, predicate='intersects'); other[i] = cls[own[j]]
            inside = np.zeros(len(m), bool); i, j = W.query(shapely.points(m), predicate='intersects'); inside[i] = True; off = edge(m)
            ok = ~inside & ~off & (np.isin(other, HARD) | (c == GRASS) & (other == PLANTS) if c in SOFT else other == ASPHALT); key = np.where(ok, other, -1); k0 = 0
            while k0 < len(key):
                k1 = k0
                while k1 < len(key) and key[k1] == key[k0]: k1 += 1
                if key[k0] >= 0: out.append((int(c), int(key[k0]), q[k0:k1 + 1])); tot[int(c), int(key[k0])] += L[k0:k1].sum()
                k0 = k1
    say('  seams, m', {k: round(v) for k, v in tot.most_common()}, 'points', sum(len(q) for _, _, q in out)); return out

def slabs(G, walks, code, streets=(), near=None):
    """Concrete and paving in slabs that run along the walk they belong to and end at its edge: [(polygon, its own coordinates (across, along), slab across, slab along; in 2 cm)]."""
    one = .6 if code == PAVING else 1.5; quads = []; out = []; byte = lambda v: int(min(255, round(v * 50)))
    for l, w in walks:
        c = np.asarray(l.simplify(.15).coords)
        if len(c) < 2: continue
        d = np.diff(c, axis=0); L = np.hypot(*d.T); k = L > .05; c = np.vstack([c[:-1][k], c[-1:]]); d = np.diff(c, axis=0); L = np.hypot(*d.T)
        if not len(d): continue
        u = d / L[:, None]; n = np.stack([-u[:, 1], u[:, 0]], 1); s = np.concatenate([[0], np.cumsum(L)]); h = w / 2 + .06
        for i in range(len(d)):                                                      # a piece ends where the walk bends, on the bisector
            a, b = c[i] - u[i] * (h if i == 0 else 0), c[i + 1] + u[i] * (h if i == len(d) - 1 else 0); P = []
            for p, j, sg in ((a, i - 1, 1), (b, i + 1, 1)):
                m = n[i] if not 0 <= j < len(d) else n[i] + n[j]; k = m @ n[i]; m = m / k if k > .3 else n[i]; P.append((p + m * h, p - m * h))
            q = Polygon([P[0][0], P[1][0], P[1][1], P[0][1]])
            if q.is_valid and q.area > .05: quads.append((q, c[i] - n[i] * w / 2, u[i], n[i], s[i] % one, w))
    T = STRtree([q[0] for q in quads]) if quads else None
    SL = [LineString(e['p']) for e in streets]; ST = STRtree(SL) if SL else None
    def along(p):
        l = SL[ST.nearest(p)]; s = l.project(p); a, b = l.interpolate(max(0, s - 3)), l.interpolate(min(l.length, s + 3)); d = np.array([b.x - a.x, b.y - a.y]); return d / (np.hypot(*d) + 1e-9)
    def own(o, u, n, v0, ring=None):
        g = None if ring is None else np.stack([(ring - o) @ n, (ring - o) @ u + v0], 1); lo = None if g is None or np.ptp(g, axis=0).max() > 300 else np.floor(g.min(0) / 3) * 3
        def f(r):
            p = np.stack([(r - o) @ n, (r - o) @ u + v0], 1)
            if lo is not None: return p - lo
            return p - np.floor(p.min(0) / 3) * 3 if one == 1.5 else p - np.floor(p.min(0) / .6) * .6
        return f
    # where two walks cross the wider one goes first
    rank = lambda j: (-quads[j][5], j); only_ = {}
    def mine(j):
        if j not in only_:
            q = quads[j][0]; o = [quads[i][0] for i in T.query(q, predicate='intersects') if rank(i) < rank(j)]; only_[j] = over(shapely.difference, q, shapely.union_all(o)) if o else q
        return only_[j]
    def tiles(g, c=48.):                                                             # along lines where the ground is cut anyway
        out = []; todo = [g]
        while todo:
            p = todo.pop()
            if p.is_empty or p.geom_type != 'Polygon': todo += list(getattr(p, 'geoms', [])); continue
            x0, z0, x1, z1 = p.bounds; nx, nz = math.ceil(x1 / c - 1e-6) - math.floor(x0 / c + 1e-6), math.ceil(z1 / c - 1e-6) - math.floor(z0 / c + 1e-6)
            if nx <= 1 and nz <= 1: out.append(p); continue
            if nx >= nz: m = (math.floor(x0 / c + 1e-6) + nx // 2) * c; todo += [over(shapely.intersection, p, box(*b)) for b in ((x0 - 1, z0 - 1, m, z1 + 1), (m, z0 - 1, x1 + 1, z1 + 1))]
            else: m = (math.floor(z0 / c + 1e-6) + nz // 2) * c; todo += [over(shapely.intersection, p, box(*b)) for b in ((x0 - 1, z0 - 1, x1 + 1, m), (x0 - 1, m, x1 + 1, z1 + 1))]
        return out
    todo = [(g, True) for g in G] if near is None else [(q, n) for g in G for n, f in ((True, shapely.intersection), (False, shapely.difference)) for q in polys(over(f, g, near))]
    for g, fine in todo:                                                             # away from the streets a walk is one piece, not slab by slab
        used = []; js = T.query(g, predicate='intersects') if T is not None and fine else []
        if len(js): tl = tiles(g); TT = STRtree(tl)
        for j in js:
            q, o, u, n, v0, w = quads[j]; q = mine(j)
            if q.is_empty: continue
            ps = [over(shapely.intersection, tl[t], q) for t in TT.query(q, predicate='intersects')]
            if sum(p.area for p in ps) < .3: continue
            used.append(q); k = max(1, round(w / one)); ac = w / k if code == PAVING or k > 1 and w > 2.5 else 0
            def f(r, o=o, u=u, n=n, v0=v0 + 3, long=float(np.ptp(np.asarray(quads[j][0].exterior.coords) @ u))): p = np.stack([(r - o) @ n + .5 * 0, (r - o) @ u + v0], 1); p[:, 1] -= math.floor(min(0., p[:, 1].min()) / 3) * 3 if long < 300 else math.floor(p[:, 1].min() / 3) * 3; return p
            out += [(v, f, byte(ac), byte(one)) for p in ps for v in polys(p) if v.area > .004]
        for v in polys(over(shapely.difference, g, shapely.union_all(used)) if used else g):
            if v.area < .02: continue
            r = np.asarray(v.minimum_rotated_rectangle.exterior.coords) if v.area > .5 else np.array([[0, 0], [1, 0], [1, 1]]); a, b = r[1] - r[0], r[2] - r[1]; a = a if np.hypot(*a) > np.hypot(*b) else b; a = a / (np.hypot(*a) + 1e-9); q = along(v.representative_point()) if ST is not None else a; a = q if v.area > 60 or abs(q @ a) > .9 or abs(q @ a) < .43 else a; out.append((v, own(r[0], a, np.array([-a[1], a[0]]), 0., np.asarray(v.exterior.coords)), byte(one), byte(one)))
    return out
