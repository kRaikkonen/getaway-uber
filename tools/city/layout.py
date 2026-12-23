# Roads -> streets, blocks, lots, land use, ground height, points of interest, lamps, trees, furniture places.
import numpy as np, math, collections, os
from scipy import ndimage as ndi
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union, substring
from shapely.strtree import STRtree
from shapely import affinity
from PIL import Image, ImageDraw
from pyproj import Transformer
import roads as R
from roads import B

from area import F, EAST                                          # the baked fields
W2, H2 = int((F['x1'] - F['x0']) / 2), int((F['z1'] - F['z0']) / 2)
W1, H1 = W2 * 2, H2 * 2
WALK = 4.4                                                 # pavement (kerb to the inner edge)
KERB = .15                                                       # six inches, the American kerb; also in city.json
PLATFORM = .21                                                   # top of a TRAX platform above the street beside it (lidar: 17 to 22 cm; the low-floor cars' step is 8 inches)
FAR = 'D:/rally/RallyGame/WorldData/Utah_Wasatch/far/'
UTM = Transformer.from_crs(4326, 26912, always_xy=True)
LAT0, LON0, MLAT, MLON = 40.7642, -111.87, 111052., 84313.74365909823

def to_utm(x, z):
    e, n = UTM.transform(LON0 + np.asarray(x) / MLON, LAT0 - np.asarray(z) / MLAT); return e, n

def far_height():
    h = np.fromfile(FAR + 'far_h.r16', '<u2').reshape(4097, 4097).astype(np.float32)
    return (h + 4476) * .0625 + 1000.                      # metres above sea; row 0 south, 10 m
def far_sample(h, x, z, order=1):
    e, n = to_utm(x, z); return ndi.map_coordinates(h, [(n - 4520960 + 20480) / 10, (e - 441344 + 20480) / 10], order=order, mode='nearest')

def grid(step):
    n = (W2, H2) if step == 2 else (W1, H1)
    return np.meshgrid(F['x0'] + (np.arange(n[0]) + .5) * step, F['z0'] + (np.arange(n[1]) + .5) * step)

def bil(a, x, z, step=2):
    r = ndi.map_coordinates(a, [np.atleast_1d((np.asarray(z) - F['z0']) / step - .5), np.atleast_1d((np.asarray(x) - F['x0']) / step - .5)], order=1, mode='nearest'); return r if np.ndim(x) else float(r[0])

def raster(polys, step=1, sup=1):
    im = Image.new('L', (W1 * sup // step, H1 * sup // step)); d = ImageDraw.Draw(im); k = sup / step
    T = lambda r: [((x - F['x0']) * k - .5, (z - F['z0']) * k - .5) for x, z in r.coords]
    for g in sorted((g for p in polys for g in geoms(p)), key=lambda g: -Polygon(g.exterior).area):     # a piece may lie in another's hole
        d.polygon(T(g.exterior), fill=1)
        for i in g.interiors: d.polygon(T(i), fill=0)
    return np.asarray(im) > 0

def dxz(a):
    """A height grid as differences in x and z: a quarter of the download. unpack() of cityQuery.ts puts it back together."""
    a = a.astype(np.int32); return np.diff(np.diff(a, axis=1, prepend=0), axis=0, prepend=0)

def geoms(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon' and p.area > .01]

def project(p, X, Z):
    """Nearest point of a polyline for many points: distance, foot, station."""
    a, b = p[:-1], p[1:]; best = np.full(X.shape, 1e9); fx = np.zeros(X.shape); fz = np.zeros(X.shape); st = np.zeros(X.shape); s0 = 0.
    for (ax, az), (bx, bz) in zip(a, b):
        dx, dz = bx - ax, bz - az; L2 = dx * dx + dz * dz
        if L2 < 1e-9: continue
        t = np.clip(((X - ax) * dx + (Z - az) * dz) / L2, 0, 1); qx, qz = ax + t * dx, az + t * dz; d = np.hypot(X - qx, Z - qz); m = d < best
        best[m] = d[m]; fx[m] = qx[m]; fz[m] = qz[m]; st[m] = (s0 + t * math.sqrt(L2))[m]; s0 += math.sqrt(L2)
    return best, fx, fz, st

def trim_ends(edges, pos, say=print):
    """A cul-de-sac that ends at a retaining wall ends above it (or below): its last metres are not on the slope."""
    import geo
    d = ndi.gaussian_filter(np.asarray(geo.lidar('dem')).reshape(H2, 4, W2, 4).mean((1, 3)).astype(np.float64), 1.); deg = collections.Counter(k for e in edges for k in (e['a'], e['b'])); n = 0
    for e in edges:
        for q, k in enumerate((e['a'], e['b'])):
            if deg[k] != 1 or k[0] == 'cut': continue
            l = LineString(e['p']); L = l.length; a, b = np.array(l.interpolate(0 if q == 0 else L).coords[0]), np.array(l.interpolate(6 if q == 0 else L - 6).coords[0]); u = (b - a) / 6; f = lambda s: bil(d, *(a + u * s)); s = np.arange(-12, min(20, L * .3), 1.); g = np.array([abs(f(v + 3) - f(v - 3)) / 6 for v in s]); bad = np.nonzero(g > .16)[0]
            if not len(bad): continue
            c = float(s[bad[-1]] + 14)
            if not 1 < c < L * .4: continue
            p = substring(l, c, L) if q == 0 else substring(l, 0, L - c); e['p'] = np.asarray(p.coords); e['len'] = p.length; pos[k] = np.array(p.coords[0 if q == 0 else -1]); n += 1
    say('ends drawn back from a step in the ground', n)

def stops(g, plats, say=print):
    """The ground under the light rail's platforms and the tracks beside them as the lidar has it (its bare ground is the platform's top there):
    level across, along the platform as surveyed; the correction runs out over some metres."""
    import geo, shapely
    d = geo.lidar('dem'); X, Z = grid(2); big = lambda p, r: (slice(max(0, int((p.bounds[1] - r - F['z0']) / 2)), int((p.bounds[3] + r - F['z0']) / 2) + 1), slice(max(0, int((p.bounds[0] - r - F['x0']) / 2)), int((p.bounds[2] + r - F['x0']) / 2) + 1))
    num, den, top = np.zeros_like(g), np.zeros_like(g), np.zeros_like(g); flat = []
    for p in plats:
        q = np.asarray(p.minimum_rotated_rectangle.exterior.coords)[:4]; e = [q[1] - q[0], q[2] - q[1]]; t = max(e, key=lambda v: np.hypot(*v)); L = np.hypot(*t); t = t / L; c = q.mean(0)
        x, z = np.meshgrid(np.arange(p.bounds[0], p.bounds[2], .5), np.arange(p.bounds[1], p.bounds[3], .5)); m = shapely.contains_xy(p.buffer(-.7), x, z); x, z = x[m], z[m]; i, j = ((x - F['x0']) * 2).astype(int), ((z - F['z0']) * 2).astype(int); ok = (i >= 0) & (j >= 0) & (i < d.shape[1]) & (j < d.shape[0]); x, z, i, j = x[ok], z[ok], i[ok], j[ok]
        if len(x) < 40: continue
        s = (np.stack([x, z], 1) - c) @ t; h = np.array(d[j, i], float) - PLATFORM; S = np.arange(-L / 2 + 3, L / 2 - 2.9, 3.); H = np.array([np.median(h[np.abs(s - v) < 4]) if (np.abs(s - v) < 4).any() else np.nan for v in S]); G = np.array([np.median(bil(g, x[np.abs(s - v) < 4], z[np.abs(s - v) < 4])) if (np.abs(s - v) < 4).any() else np.nan for v in S]); k = ~np.isnan(H)
        if k.sum() < 4: continue
        S, H, G = S[k], ndi.gaussian_filter1d(H[k], 1.5), G[k]; off = float(np.median(H - G))
        w = big(p, 18); xx, zz = X[w], Z[w]; r = shapely.distance(p, shapely.points(xx, zz)); a = np.clip((16 - r) / 12.5, 0, 1); a = a * a * (3 - 2 * a); n = a / (.5 + r) ** 2; sc = (xx - c[0]) * t[0] + (zz - c[1]) * t[1]; num[w] += n * np.interp(sc, S, H - G); den[w] += n; top[w] = np.maximum(top[w], a)      # where two platforms face each other each counts by its nearness
        flat.append((w, np.clip(1.6 - r, 0, 1), np.interp(sc, S, H))); say('platform', [round(float(v)) for v in c], 'ground corrected by', round(off, 2))
    g = g + top * num / np.maximum(den, 1e-9)
    for w, a, h in flat: g[w] = g[w] * (1 - a) + h * a
    return g

def ground(edges, pos, plats=()):
    """The lidar's bare ground (0.5 m survey, 2 m cells); along every street the cross-section is levelled, except near crossings,
    where the plain smooth surface (both grades at once) is already right. Metres above sea."""
    import geo
    X, Z = grid(2); d = np.asarray(geo.lidar('dem')).reshape(H2, 4, W2, 4).mean((1, 3)).astype(np.float64); base = ndi.gaussian_filter(d, 2.6)
    acc = np.zeros_like(base); wsum = np.zeros_like(base)
    for e in edges:
        p = np.asarray(R.densify(e['p'], 12)); hw = e['w'] / 2; reach = hw + WALK + 16
        x0, z0 = p.min(0) - reach; x1, z1 = p.max(0) + reach
        i0, i1 = max(0, int((x0 - F['x0']) / 2)), min(W2, int((x1 - F['x0']) / 2) + 1); j0, j1 = max(0, int((z0 - F['z0']) / 2)), min(H2, int((z1 - F['z0']) / 2) + 1)
        if i1 <= i0 or j1 <= j0: continue
        sx, sz = X[j0:j1, i0:i1], Z[j0:j1, i0:i1]; d, fx, fz, st = project(p, sx, sz); L = LineString(p).length
        k = np.clip((np.minimum(st, L - st) - 12) / 34, 0, 1); k = k * k * (3 - 2 * k)
        w = np.clip((reach - d) / 16, 0, 1); w = w * w * (3 - 2 * w)
        corr = bil(base, fx, fz) - base[j0:j1, i0:i1]
        ww = w * (1 if e['m']['t'] != 'alley' else .3) / (1 + (d / hw) ** 4)
        acc[j0:j1, i0:i1] += ww * corr * k * w; wsum[j0:j1, i0:i1] += ww
    street = ndi.gaussian_filter(base, 4.); near = np.clip(wsum * 3, 0, 1); base = base * (1 - near) + street * near      # streets are built smooth
    g = ndi.gaussian_filter(base + acc / np.maximum(wsum, 1e-3) * np.clip(wsum * 50, 0, 1), 1.4)
    if len(plats): g = stops(g, plats)
    # where a street of the map crosses a step in the ground (split carriageways on two levels drawn as one, an end at a retaining wall), a ramp
    for k_ in range(24):
        m = np.zeros_like(g); n = 0
        for e in edges:
            if e['m']['t'] == 'alley': continue
            p = np.asarray(R.densify(e['p'], 3)); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; r = np.stack([-t[:, 1], t[:, 0]], 1); f = lambda o: bil(g, p[:, 0] + o[:, 0], p[:, 1] + o[:, 1])
            up = np.abs(f(t * 3) - f(-t * 3)) / 6; bend = np.abs(f(t * 4) + f(-t * 4) - 2 * f(t * 0)) / 16; across = np.abs(f(r * 4) - f(-r * 4)) / 8; s = np.arange(len(p)) * 3; across[(s < 57) | (s > s[-1] - 57)] = 0
            if (across > .08).any():                                                     # lay the street level across again there: smoothing had pulled a wall's foot into it
                q = p[across > .06]; hw = e['w'] / 2; x0, z0 = q.min(0) - hw - 20; x1, z1 = q.max(0) + hw + 20; i0, i1 = max(0, int((x0 - F['x0']) / 2)), min(W2, int((x1 - F['x0']) / 2) + 1); j0, j1 = max(0, int((z0 - F['z0']) / 2)), min(H2, int((z1 - F['z0']) / 2) + 1); sx, sz = X[j0:j1, i0:i1], Z[j0:j1, i0:i1]; dd, fx, fz, _ = project(p, sx, sz); dq, _, _, _ = project(q if len(q) > 1 else np.vstack([q, q + .1]), sx, sz)
                w = np.clip((hw + 4 - dd) / 4, 0, 1) * np.clip((hw + 16 - dq) / 12, 0, 1); g[j0:j1, i0:i1] += w * .8 * (bil(g, fx, fz) - g[j0:j1, i0:i1]); n += 1
            for x, z in p[(up > .188) | (bend > .017)]: m[min(max(int((z - F['z0']) / 2), 0), H2 - 1), min(max(int((x - F['x0']) / 2), 0), W2 - 1)] = 1; n += 1
        if not n: break
        w = np.clip(ndi.gaussian_filter(ndi.maximum_filter(m, 13), 4) * 1.3, 0, 1); g = g * (1 - w) + ndi.gaussian_filter(g, 5 + k_ * .4) * w
    if k_: print('ground eased at steps, passes', k_, 'left', n)
    return g + crown(edges)

def crown(edges):
    """Streets are higher in the middle, so that water runs to the gutters: how much, the lidar's cross-sections say, one number for a street between two crossings; towards the crossings it runs out."""
    import geo
    X, Z = grid(2); D = np.asarray(geo.lidar('dem')); out = np.zeros((H2, W2)); at = lambda q: D[np.clip((q[:, 1] - F['z0']) * 2, 0, D.shape[0] - 1).astype(int), np.clip((q[:, 0] - F['x0']) * 2, 0, D.shape[1] - 1).astype(int)].astype(np.float64); found = []
    for e in edges:
        if e['m']['t'] == 'alley' or e.get('trax') or e['w'] < 7 or e['len'] < 50: continue
        hw = e['w'] / 2; P, N = [], []
        for s in np.arange(16, e['len'] - 16, 2.): c, t, n = frame(e, s, 1); P.append(c); N.append(n)
        if len(P) < 6: continue
        P, N = np.array(P), np.array(N); mid = np.mean([at(P + N * o) for o in (-.8, 0, .8)], 0); low = np.mean([at(P + N * hw * f) for f in (-.88, -.8, .8, .88)], 0); H = float(np.median(mid - low)) / .7; H = min(H, .03 * hw, .28)
        if H < .025: continue
        found.append(H); p = np.asarray(R.densify(e['p'], 12)); x0, z0 = p.min(0) - hw; x1, z1 = p.max(0) + hw; i0, i1 = max(0, int((x0 - F['x0']) / 2)), min(W2, int((x1 - F['x0']) / 2) + 2); j0, j1 = max(0, int((z0 - F['z0']) / 2)), min(H2, int((z1 - F['z0']) / 2) + 2)
        if i1 <= i0 or j1 <= j0: continue
        d, _, _, st = project(p, X[j0:j1, i0:i1], Z[j0:j1, i0:i1]); k = np.clip((np.minimum(st, e['len'] - st) - hw - 2) / 22, 0, 1); k = k * k * (3 - 2 * k); out[j0:j1, i0:i1] = np.maximum(out[j0:j1, i0:i1], H * k * np.clip(1 - (d / hw) ** 2, 0, 1))
    print('streets with a crown', len(found), 'of up to m', np.percentile(found, [10, 50, 90]).round(2)); return out

def bowl():
    """The outline of Rice-Eccles Stadium as its model has it (tools/landmarks/defs/stadium.py, OUT)."""
    import ast, re
    return Polygon(ast.literal_eval(re.search(r'^OUT = (\[.*?\])$', open(os.path.dirname(os.path.abspath(__file__)) + '/../landmarks/defs/stadium.py', encoding='utf8').read(), re.S | re.M).group(1))).buffer(0)
def hollow(g):
    """Inside the stadium the ground lies below its pitch (1411.2 m in the lidar); the model has its own floor, and nobody drives in."""
    import shapely
    X, Z = grid(2); m = shapely.contains_xy(bowl().buffer(-4), X, Z); g[m] = np.minimum(g[m], 1410.6); return g

def streets(edges, stubs, isles=(), more=()):
    """The roadway (kerb to kerb) and the blocks between."""
    def strip(e): return LineString(e['p']).buffer(e['w'] / 2, cap_style='flat', join_style='mitre')
    st = [e for e in edges if e['m']['t'] != 'alley']
    ends = collections.defaultdict(list)
    for e in st + stubs:
        ends[e['a']].append(e); ends[e['b']].append(e)
    discs = []
    for e in st + stubs:
        for k, q in ((e['a'], e['p'][0]), (e['b'], e['p'][-1])):
            if len(ends[k]) > 1: discs.append(Point(q).buffer(min(f['w'] for f in ends[k]) / 2))
            elif e in st: discs.append(Point(q).buffer(max(e['w'] / 2, 7.5)))               # a turning place
    u = unary_union([strip(e) for e in st + stubs] + discs + list(more))
    u = u.buffer(5.5, quad_segs=9).buffer(-5.5, quad_segs=9).buffer(-1).buffer(1, quad_segs=4).simplify(.03)
    if isles: u = u.difference(unary_union(list(isles)))
    out = []
    for g in geoms(u): out.append(Polygon(g.exterior, [i for i in g.interiors if Polygon(i).area > (90 if not isles else 30)]))
    return MultiPolygon(out)

def frame(e, s, side):
    """Point on the centre line, unit along, unit towards the side (1 right of a->b)."""
    l = LineString(e['p']); s = min(max(s, 0), l.length); p = l.interpolate(s); q0, q1 = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); t = np.array([q1.x - q0.x, q1.y - q0.y]); t /= np.hypot(*t)
    n = np.array([-t[1], t[0]]) * side; return np.array([p.x, p.y]), t, n

def rect(c, t, n, a, b, d0, d1):
    return Polygon([tuple(c + t * u + n * v) for u, v in ((a, d0), (b, d0), (b, d1), (a, d1))])

def head(d): return math.atan2(d[0], -d[1])

GEO = dict(
    garage=[(-111.8911, 40.7672, '城溪地下车库'), (-111.8846, 40.7588, '图书馆广场车库'), (-111.8715, 40.7665, '七百东街车厂'), (-111.8510, 40.7598, '大学体育场车库')],
    fuel=[(-111.8882, 40.7602, 'State 街加油站'), (-111.8745, 40.7602, '七百东街加油站'), (-111.8794, 40.7694, '南圣殿街加油站'), (-111.8625, 40.7650, '一千一百东街加油站'), (-111.8543, 40.7585, '大学路加油站')],
    hide=[(-111.8866, 40.7625, '老城停车楼'), (-111.8785, 40.7605, '自助洗车隧道'), (-111.8700, 40.7702, '大道区桥洞'), (-111.8660, 40.7640, '九百东街洗车隧道'), (-111.8590, 40.7672, '联邦高地停车楼'), (-111.8580, 40.7612, '东区桥洞')],
    paint=[(-111.8819, 40.7640, '三百东街喷漆店'), (-111.8625, 40.7618, '一千一百东街喷漆厂')],
    impound=[(-111.8900, 40.7585, '市中心警方扣押场'), (-111.8690, 40.7660, '中区警方扣押场'), (-111.8555, 40.7655, '东区警方扣押场')],
    breaker=[(-111.8911, 40.7650, '脚手架'), (-111.8882, 40.7628, '脚手架'), (-111.8819, 40.7694, '水塔'), (-111.8745, 40.7672, '广告牌'), (-111.8790, 40.7602, '水塔'), (-111.8685, 40.7602, '广告牌'), (-111.8625, 40.7694, '水塔'), (-111.8543, 40.7650, '脚手架'), (-111.8543, 40.7612, '广告牌'), (-111.8660, 40.7650, '水塔')])
# lot: along the street, depth behind the pavement; work radius
LOT = dict(garage=(18, 19), fuel=(34, 24), deck=(27, 24), wash=(13, 22), paint=(16, 17), impound=(36, 30))
RADIUS = dict(garage=10, fuel=13, hide=11, paint=9, impound=16, breaker=10, stop=7)

def views(M, edges, others):
    """What one sees of a landmark M from the streets: rays from every street within 75 m that meet a wall within 40 degrees of square on, with no other building between."""
    P = np.asarray(M.exterior.coords)[:-1]; cw = -1 if M.exterior.is_ccw else 1; near = [e for e in edges if e['m']['t'] != 'alley' and LineString(e['p']).distance(M) < 75]; out = []; T = STRtree(others) if len(others) else None; core = M.buffer(-.3)
    if not near: return out
    for a, b in zip(P, np.roll(P, -1, 0)):
        L = math.dist(a, b)
        if L < 3: continue
        u = (b - a) / L; n = np.array([u[1], -u[0]])
        if core.contains(Point((a + b) / 2 + n)): n = -n
        for k in np.arange(min(L / 2, 1.5), L, 4.):
            p = a + u * k
            for e in near:
                l = LineString(e['p']); s = l.intersection(Polygon([p + n * .2, p + n * 80 + u * 67, p + n * 80 - u * 67]))
                if s.is_empty: continue
                for g in (o for o in getattr(s, 'geoms', [s]) if o.geom_type == 'LineString'):
                    for d in np.arange(.5, max(g.length, .6), 7.):
                        q = g.interpolate(d); r = LineString([p + n * .3, (q.x, q.y)])
                        if r.length < 75 and not r.intersects(core) and not (T is not None and len(T.query(r, predicate='intersects'))): out.append(r)
    return out

def places(edges, bl, garage, roadway, lots_osm, canopies, say=print, models=(), fronts=()):
    """The game's places. Fuel: the real filling stations. Underpasses: real passages through buildings. The others have no counterpart
    in the city: they stand on open car parks (never on a building), nearest to where the prototype has them."""
    T = STRtree(bl); taken = []; lots = []; pois = []; FT = STRtree(list(fronts)) if len(fronts) else None; seen = {}
    def hides(q):
        """The largest share of the views of one landmark that a lot q would stand in."""
        w = 0.
        for j in FT.query(q, predicate='dwithin', distance=75) if FT is not None else ():
            if j not in seen: M = fronts[j]; seen[j] = [M] if M.area < 25 else views(M, edges, [bl[i] for i in T.query(M.buffer(90)) if bl[i].intersection(M).area < .3 * min(bl[i].area, M.area)])
            v = seen[j]
            if v and v[0].geom_type == 'LineString': w = max(w, sum(r.intersects(q) for r in v) / len(v))
        return w
    al = unary_union([LineString(e['p']).buffer(4.) for e in edges if e['m']['t'] == 'alley']); inner = box(B['x0'] + 6, B['z0'] + 6, B['x1'] - 6, B['z1'] - 6)
    lanes = unary_union([LineString(e['p']) for e in edges if e['m']['t'] == 'alley'])
    st = [e for e in edges if e['m']['t'] != 'alley' and e['m']['n'] != 'Roundabout' and e['len'] > 60 and not e.get('trax')]; MT = STRtree(list(models)) if len(models) else None; park = unary_union(lots_osm)
    def lot(kind, w, d, lon, lat, minw=9):
        tx, tz = (lon - LON0) * MLON, -(lat - LAT0) * MLAT; best = None
        for e in st:
            if e['w'] < minw or LineString(e['p']).distance(Point(tx, tz)) > 760: continue
            for side in (1,) if e['lay'] and e['lay']['oneway'] else (1, -1):
                for s in np.arange(18 + w / 2, e['len'] - 18 - w / 2, 4.):
                    c, t, n = frame(e, s, side); k = math.dist(c, (tx, tz))
                    if k > 760 or (best and k > best[0]): continue
                    for back in (WALK, WALK + 3, WALK + 7):
                        f = e['w'] / 2 + back; q = rect(c, t, n, -w / 2, w / 2, f, f + d)
                        if not inner.contains(q) or q.distance(roadway) < WALK - .6 or q.intersects(al) or any(q.distance(o) < 3 for o in taken): continue
                        clear = q.buffer(.6, join_style='mitre').union(rect(c, t, n, -3, 3, e['w'] / 2, f))
                        if any(bl[j].intersects(clear) for j in T.query(clear)): continue
                        o = Point(c + n * (f + d / 2))
                        if lanes.distance(o) < LineString(e['p']).distance(o) + 2: continue      # its way in comes from its own street, not from a lane beside it
                        k2 = k + (0 if park.intersection(q).area > .6 * q.area else 260) + (back - WALK) * 6
                        if MT is not None and (j := MT.query_nearest(q, max_distance=24, return_distance=True)[1]).size: k2 += 18 * (24 - float(j[0]))        # not in front of a building the workshop has built after the real one
                        if (best is None or k2 < best[0]) and hides(q) < .04: best = (k2, e, s, side, c, t, n, q, f, k)
        if not best: raise RuntimeError(f'no lot for {kind}')
        k2, e, s, side, c, t, n, q, f, k = best; taken.append(q); return dict(kind=kind, x=0, z=0, w=w, d=d, front=[*(c + n * f)], t=[*t], n=[*n], poly=q, dist=k, kerb=e['w'] / 2, c=c, edge=e, s=s, side=side, back=f - e['w'] / 2)
    # real filling stations: the canopy itself; its lot lies under it
    left = list(canopies); fuel = []
    for lon, lat, name in GEO['fuel']:
        tx, tz = (lon - LON0) * MLON, -(lat - LAT0) * MLAT; k = min(range(len(left)), key=lambda i: math.dist(left[i]['c'], (tx, tz))); c = left.pop(k); fuel.append((c, name))
    for c, name in fuel: l = min((LineString(e['p']) for e in edges), key=lambda l: l.distance(Point(c['c']))); q = l.interpolate(l.project(Point(c['c']))); o = np.array(c['t']) * (0 if c['w'] >= 11 else 2.45 if (np.array([q.x, q.y]) - c['c']) @ np.array(c['t']) >= 0 else -2.45); pois.append(dict(kind='fuel', name=name, x=c['c'][0] + o[0], z=c['c'][1] + o[1], heading=c['h'], r=RADIUS['fuel'], sub='fuel')); taken.append(c['g'].buffer(6)); lots.append(dict(kind='canopy', poi=len(pois) - 1, w=c['w'], d=c['d'], front=[*c['f']], t=[*c['t']], n=[*c['n']], poly=c['g'], dist=0, real=c['name']))
    for kind in ('impound', 'garage', 'paint', 'hide'):
        for i, (lon, lat, name) in enumerate(GEO[kind]):
            sub = kind if kind != 'hide' else ('deck' if '停车' in name else 'wash' if '洗车' in name else 'bridge')
            if sub == 'bridge': continue
            w, d = LOT[sub]; o = lot(sub, w, d, lon, lat, 9); depth = {'garage': 9.5, 'deck': 12, 'wash': 11, 'paint': 9, 'impound': 15}[sub]
            c = np.array(o['front']) + np.array(o['n']) * depth; hd = head(-np.array(o['n']))
            pois.append(dict(kind=kind, name=name, x=c[0], z=c[1], heading=hd, r=RADIUS[kind], sub=sub)); lots.append(dict(o, poi=len(pois) - 1))
    # underpasses: where a lane really runs through a building
    pas = [e for e in edges if e['m'].get('passage')]; spots = []
    for e in pas:
        l = LineString(e['p']); hit = [l.intersection(bl0) for bl0 in e['m']['roofs']]; hit = [h for h in hit if h.length > 3]
        for h in hit: m = h.interpolate(h.length / 2) if h.geom_type == 'LineString' else h.centroid; s = l.project(m); c, t, n = frame(e, s, 1); spots.append((c, t, h.length))
    say('passages', [(round(float(c[0])), round(float(c[1])), round(L)) for c, t, L in spots])
    for lon, lat, name in GEO['hide']:
        if '桥洞' not in name: continue
        tx, tz = (lon - LON0) * MLON, -(lat - LAT0) * MLAT; k = min(range(len(spots)), key=lambda i: math.dist(spots[i][0], (tx, tz)) - 25 * min(spots[i][2], 25)); c, t, L = spots.pop(k)
        pois.append(dict(kind='hide', name=name, x=c[0], z=c[1], heading=head(t), r=RADIUS['hide'], sub='passage')); taken.append(Point(c).buffer(8))
        spots = [s for s in spots if math.dist(s[0], c) > 120]
    # breakers stand on the pavement of the bigger streets, never before a building the workshop has built after the real one (14 m to either side, 45 m deep behind them)
    spots = []
    for i, (lon, lat, name) in enumerate(GEO['breaker']):
        tx, tz = (lon - LON0) * MLON, -(lat - LAT0) * MLAT; best = None
        for e in st:
            if e['w'] < 12: continue
            for side in (1,) if e['lay'] and e['lay']['oneway'] else (1, -1):
                for s in np.arange(34, e['len'] - 34, 5.):
                    c, t, n = frame(e, s, side); k = math.dist(c, (tx, tz)); hw = e['w'] / 2
                    if k > 420 or (best and k > best[0]) or any(math.dist(c, o) < 170 for o in spots): continue
                    q = rect(c, t, n, -5, 5, hw + .4, hw + 5.2)
                    if q.intersects(al) or any(q.distance(o) < 12 for o in taken) or any(bl[j].intersects(q) for j in T.query(q)): continue
                    if MT is not None and len(MT.query(rect(c, t, n, -14, 14, hw, hw + 45), predicate='intersects')): continue
                    best = (k, e, s, c + n * (hw + 2.8), t, n, q)
        k, e, s, c, t, n, q = best; taken.append(q); spots.append(c)
        kind = 'scaffold' if name == '脚手架' else 'tower' if name == '水塔' else 'billboard'
        pois.append(dict(kind='breaker', name=name, x=c[0], z=c[1], heading=head(-n), r=RADIUS['breaker'], sub=kind))
    # kerb places
    stops = []; rng = np.random.default_rng(5); cand = []
    for e in edges:
        if e['m']['t'] == 'alley' or e['len'] < 70 or e['w'] < 9: continue
        for side in (1,) if e['lay'] and e['lay']['oneway'] else (1, -1):
            for s in np.arange(26, e['len'] - 26, 14): cand.append((e, s, side))
    rng.shuffle(cand)
    for e, s, side in cand:
        if len(stops) >= (140 if EAST else 96): break
        c, t, n = frame(e, s, side); q = c + n * (e['w'] / 2 - 1.5)
        if not (B['x0'] + 25 < q[0] < B['x1'] - 25 and B['z0'] + 25 < q[1] < B['z1'] - 25): continue
        if not roadway.contains(Point(q).buffer(1.2)): continue
        if any(math.dist(q, o) < 165 for o in stops) or any(o.distance(Point(q)) < 14 for o in taken): continue
        stops.append(tuple(q)); pois.append(dict(kind='stop', name=(e['m']['n'] or '小街') + f' {int(abs(q[0]) // 10) * 10 + 100}', x=q[0], z=q[1], heading=head(t * side), r=RADIUS['stop'], sub=''))
    garages = [(p['x'], p['z']) for p in pois if p['kind'] == 'garage']; spawns = []
    cand = sorted(cand, key=lambda c: -c[0]['w'])
    for e, s, side in cand:
        if side < 0 or len(spawns) >= (18 if EAST else 14) or e['w'] < 13: continue
        c, t, n = frame(e, s, 1); q = c + n * (e['w'] / 4 if not (e['lay'] and e['lay']['oneway']) else 0)
        if min(math.dist(q, g) for g in garages) < 320 or any(math.dist(q, (o['x'], o['z'])) < 330 for o in spawns) or not B['x0'] + 60 < q[0] < B['x1'] - 60: continue
        spawns.append(dict(x=q[0], z=q[1], heading=head(t)))
    return pois, lots, spawns
