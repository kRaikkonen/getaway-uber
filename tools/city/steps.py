#   python tools/city/steps.py [area ... | all]      retaining walls, sunken courts, ramps and deck edges: the ground beside them on its true level
# The game's ground is one height field on a 2 m grid, smoothed over some 5 m: every retaining wall became a slope. This finds the walls in the 0.5 m lidar,
# lets both sides keep their own level right up to the line and writes finer ground (0.5 m, tiles of 16 m) for the places that need it, and the wall lines.
#   public/city/steps.bin.gz   int16, centimetres, 33 x 33 nodes a tile (row z, column x), one below the other, sent as differences (header DXZ2, width, rows); the same measure as the game's field (CityQuery.base: without the kerb's 15 cm)
#   public/city/steps.json     tiles [i, j] in that order (x0 + 16 i, z0 + 16 j); walls: line, ground on both sides, top, thickness
# Sources: lidar bare ground and surface (UGRC), OpenStreetMap (houses, retaining walls, steps), the baked city.
import sys, os, json, gzip, math, functools, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, contourpy, shapely
from scipy import ndimage as ndi, sparse
from scipy.sparse import csgraph, linalg as sla
from shapely.geometry import LineString, Polygon, box, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
import geo
from area import F, ROOT, PUB
BASE = 1291.0; S = .5; CELL = 16; N = 33
FINE = .03                                                                       # how closely the new ground follows the lidar's little lumps (every one of them costs triangles)
LEAST = 1.1                                                                      # lower walls stay the soft step they are in the game's field
WORTH = 40                                                                       # a tile is written if at so many of its 1089 points the ground was wrong by more than 25 cm
AREAS = dict(library=(1930, 64, 2100, 330), store=(1812, 44, 1850, 106), stadium=(1630, 392, 1964, 622))      # what the game has; 'all' would be 13600 tiles: far too many

# ------------------------------------------------------------------ the baked city
@functools.cache
def city():
    """The game's own field as CityQuery.base reads it (cells of 2 m, values in the middle of a cell) and the distance to the kerb."""
    J = json.load(open(PUB + 'city.json', encoding='utf8')); b = gzip.open(PUB + 'city.bin').read(); f = J['fields']; o, n = J['bin']['height']
    g = np.cumsum(np.cumsum(np.frombuffer(b, '<u2', n, o).reshape(f['h2'], f['w2']), 0, dtype=np.uint16), 1, dtype=np.uint16).astype(np.float64) * J['heightScale']
    o, n = J['bin']['sdf']; s = np.cumsum(np.cumsum(np.frombuffer(b, 'u1', n, o).reshape(f['h1'], f['w1']), 0, dtype=np.uint8), 1, dtype=np.uint8).view(np.int8); return g, s * .1
def game(x, z): return ndi.map_coordinates(city()[0], [(np.asarray(z) - F['z0']) / 2 - .5, (np.asarray(x) - F['x0']) / 2 - .5], order=1, mode='nearest')
def street(x, z): return ndi.map_coordinates(city()[1], [np.asarray(z) - F['z0'] - .5, np.asarray(x) - F['x0'] - .5], order=1, mode='nearest')      # + inside the kerbs

@functools.cache
def houses():
    """Outlines of the map's buildings and of the landmarks."""
    out = []
    for e in geo.elements('slc'):
        t = e.get('tags') or {}
        if t.get('building') in (None, 'no', 'roof') or t.get('location') == 'underground': continue
        try: g = geo.area(e)
        except Exception: g = None
        if g is not None and not g.is_empty: out.append(g)
    out += [Polygon(np.reshape(r, (-1, 2))).buffer(0) for r in json.load(open(PUB + 'landmarks/outlines.json')) if len(r) > 5]; return out
@functools.cache
def osm_lines(key, *values): return [LineString(a) for e in geo.elements('slc') if e['type'] == 'way' and (e.get('tags') or {}).get(key) in values and len(a := geo.line(e)) > 1]

# ------------------------------------------------------------------ what the eye had to settle (lidar surface, aerial photo)
#   deck: (outline, level): ground on a deck, which the lidar's bare ground leaves out   out: outlines in which found lines are dropped   add: lines by hand, the high side on the left as one walks along x east z south
FIX = dict(
    deck=[  # library: the terrace over the lower floor
        ([(2036.6, 238.8), (2029.8, 229.5), (2044.8, 220.8), (2048.4, 225.5), (2052.8, 220.1), (2065.5, 213.8), (2076.1, 206.7), (2080, 215), (2076, 230), (2070.5, 238.8)], 147.0)],
    out=[  # library
        [(1940, 66), (2006, 66), (2006, 92), (1967, 92), (1967, 123), (1960, 123), (1949, 104.5), (1940, 88)],
        [(1954, 169), (1963.5, 162), (1979, 156), (1990, 143.8), (1997, 143.8), (2000, 153), (1975, 172)],
        [(2030, 140.5), (2046, 140.5), (2049, 162), (2034, 162)],
        [(1930, 106), (1938, 106), (1953, 122), (1954.5, 150), (1944, 166), (1946, 178), (1930, 178)],
        [(2046, 166), (2062, 166), (2080, 185), (2082, 212), (2076, 246), (2026, 253), (2020, 228), (2050, 212)],
        [(2033.5, 276), (2044, 276), (2052, 291), (2054, 301), (2042, 304), (2030.5, 290), (2030.5, 286)],
        [(2120, 190), (2145, 190), (2145, 215), (2120, 215)],
        # library, north-east: stairs and beds between them, the lines do not agree with the photo; west: a low bed
        [(2058, 82), (2114, 82), (2114, 150), (2062, 122)], [(1962, 129), (1974, 129), (1972, 141), (1964, 146)], [(1998, 243), (2036, 262), (2036, 267), (2008, 267)], [(2050, 298), (2068, 298), (2068, 318), (2050, 318)],
        # campus store
        [(1818, 44), (1842, 44), (1842, 78), (1836, 103), (1820, 90)], [(1828, 105), (1834, 105), (1834, 115), (1828, 115)],
        # stadium: hook at the tunnel's south mouth
        [(1628, 408.3), (1637, 408.3), (1637, 414), (1628, 414)],
        [(1668, 566), (1682, 566), (1682, 578), (1668, 578)],                                 # stadium, south-west: a low curved bed
        # City Creek Center's ramp from West Temple: made with below.json
        [(-2070, -530), (-1960, -530), (-1960, -380), (-2070, -380)],
        ],
    add=[  # library
        [(1948.5, 71.4), (1966, 75.3), (1984, 78.8), (1994, 80.9), (1999.3, 83.9), (2002, 88.5), (1947.2, 88.2), (1945.8, 93), (1962.6, 121), (1965.6, 121)],
        [(1957.5, 167), (1962, 164.3), (1968, 165.5), (1973.3, 162.8), (1976, 158.6), (1978.5, 158), (1980.3, 161.2), (1993.4, 152.3), (1993.7, 146), (1994.8, 143.9), (1998, 142.7)],
        [(1936.5, 107.5), (1941, 112.5), (1946, 121), (1949.5, 129), (1950.8, 136), (1950.8, 148), (1949.5, 153), (1944, 158.5), (1938.5, 163.5), (1936.8, 168), (1937.4, 171.5), (1940.5, 175)],
        [(2035.6, 139.3), (2036.8, 141.6), (2038.8, 147), (2041.3, 153.8), (2043, 157.6), (2035.5, 162.6)],
        [(2044.5, 177.4), (2052, 172.6), (2056.2, 171.4), (2058, 177), (2063.5, 182), (2071.3, 190), (2074.4, 197.5), (2074.2, 206.6), (2065.5, 213.8), (2053, 220.2), (2048.6, 225.4), (2044.2, 220.6)],
        [(2029.4, 231), (2035.6, 239.7), (2069.6, 239), (2072.4, 243.8), (2056, 247.6), (2040, 250.4), (2030.5, 250.3)],
        [(2000.8, 245.2), (2003.2, 248.8), (2010.8, 261.6), (2012.2, 264.4), (2014.5, 264.7), (2018, 263.9), (2023, 264.1), (2034.1, 265.4)],
        # campus store: the loading dock's round wall, the ramp's west wall
        [(1823.2, 53.4), (1831, 53.2), (1834.3, 54.6), (1837.2, 57), (1839.2, 60), (1840.2, 63.5), (1840, 67), (1838.8, 70.2), (1836.6, 73.2), (1833.2, 76.6)],
        [(1834.6, 101), (1832.5, 94), (1831, 90), (1828.2, 83), (1825.6, 75.2), (1823, 74.6)],
        ],
    keep=[(1964, 155)])

# ------------------------------------------------------------------ one window of the survey
def disc(r): y, x = np.mgrid[-r:r + 1, -r:r + 1]; return x * x + y * y <= r * r + .5
class Window:
    """Lidar cells (0.5 m, values in the middle) over x0 z0 x1 z1."""
    def __init__(w, x0, z0, x1, z1):
        x0, z0, x1, z1 = max(x0, F['x0']), max(z0, F['z0']), min(x1, F['x1']), min(z1, F['z1']); w.x0, w.z0, w.x1, w.z1 = x0, z0, x1, z1
        i0, i1, j0, j1 = (int(round(v)) for v in ((x0 - F['x0']) / S, (x1 - F['x0']) / S, (z0 - F['z0']) / S, (z1 - F['z0']) / S)); q = (slice(j0, j1), slice(i0, i1))
        w.D = np.asarray(geo.lidar('dem')[q]).astype(np.float64) - BASE; w.T = np.asarray(geo.lidar('dsm')[q]).astype(np.float64) - BASE; w.q = q
        w.x = x0 + (np.arange(w.D.shape[1]) + .5) * S; w.z = z0 + (np.arange(w.D.shape[0]) + .5) * S; w.box = box(x0, z0, x1, z1); w.sure = []
        w.plane = planar(w.D); w.fill = filled(w.plane)
        for p, lev in FIX['deck']:
            if Polygon(p).intersects(w.box): m = w.mask([Polygon(p)]); w.D[m] = np.maximum(w.D[m], lev); w.fill &= ~m; w.sure.append(p)
    def at(w, a, x, z, order=1): return ndi.map_coordinates(a, [(np.asarray(z) - w.z0) / S - .5, (np.asarray(x) - w.x0) / S - .5], order=order, mode='nearest')
    def nodes(w, polys): v = Window.__new__(Window); v.x0, v.z0, v.box = w.x0 - S / 2, w.z0 - S / 2, w.box; v.D = np.empty((w.D.shape[0] + 1, w.D.shape[1] + 1), bool); return v.mask(polys)
    def mask(w, polys):
        import rasterio.features
        g = [p for p in polys if not p.is_empty and p.intersects(w.box)]
        return rasterio.features.rasterize(g, w.D.shape, transform=rasterio.Affine(S, 0, w.x0, 0, S, w.z0)).astype(bool) if g else np.zeros(w.D.shape, bool)

def planar(D):
    """Where the lidar has no ground of its own (under houses, bridges): plane triangles between far points, without the centimetre of noise real ground has."""
    y, x = np.mgrid[-1:2, -1:2].astype(float); E = D - D.mean(); m = ndi.uniform_filter(E, 3); sx, sy = ndi.correlate(E, x / 6), ndi.correlate(E, y / 6); r = np.sqrt(np.maximum(ndi.uniform_filter(E * E, 3) - m * m - (sx ** 2 + sy ** 2) * 6 / 9, 0)); return r < .0012
def filled(p):
    p = ndi.gaussian_filter(p.astype(np.float64), 2.5) > .42; p = ndi.binary_opening(p, disc(3)); return ndi.binary_closing(np.pad(p, 8), disc(5))[8:-8, 8:-8]

def clipped(D, T, fill):
    """The surface as far as it is ground: the bare ground stops a metre or two short of a wall's edge (what grows there goes with the plants), the surface does
    not. So: the surface, cut off at the highest bare ground near by; under crowns and roofs the bare ground."""
    d = np.where(fill, np.nan, D); hi = ndi.maximum_filter(np.where(fill, -1e9, D), footprint=disc(7)); lo = ndi.minimum_filter(np.where(fill, 1e9, D), footprint=disc(7)); hi = np.maximum(hi, D); big = np.clip((hi - lo - 1.2) / .6, 0, 1)
    low = T < hi + 2.2; low = ndi.binary_opening(low, disc(1)); G = np.where(low & (big > 0), D + (np.minimum(T, hi) - D).clip(0) * big, D); return G

# ------------------------------------------------------------------ the lines
def resample(P, d=.5):
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, int(round(L[-1] / d)) + 1); t = np.linspace(0, L[-1], n); return np.stack([np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])], 1)
def length(P): return float(np.hypot(*np.diff(np.asarray(P), axis=0).T).sum())
def closed(P): return len(P) > 8 and np.hypot(*(P[0] - P[-1])) < .8
def normals(P, s=2.):
    """Unit normals of a line sampled every half metre, from its smoothed course (left of the way it runs, x east z south)."""
    m = 'wrap' if closed(P) else 'nearest'; Q = np.stack([ndi.gaussian_filter1d(P[:, k], s, mode=m) for k in (0, 1)], 1) if len(P) > 4 else P; t = np.gradient(Q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; return np.stack([t[:, 1], -t[:, 0]], 1)
def runs(m):
    d = np.diff(np.r_[0, m.astype(int), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def measure(w, G, P):
    """Along a line: n (to the high side), the step over 1 m, how steep the ground goes on above and below, the step over 2 m."""
    n = normals(P); g = lambda o: w.at(G, P[:, 0] + n[:, 0] * o, P[:, 1] + n[:, 1] * o)
    if np.median(g(1.) - g(-1.)) < 0: P = P[::-1]; n = normals(P)
    return P, n, g(.5) - g(-.5), (g(2.1) - g(.8)) / 1.3, (g(-.8) - g(-2.1)) / 1.3, g(1.) - g(-1.)

def trace(w, G, bad):
    """Lines along which the ground steps: the zero contour of the ground minus the middle of the lowest and highest point near by."""
    f = disc(3); hi, lo = ndi.maximum_filter(G, footprint=f), ndi.minimum_filter(G, footprint=f); d = G - (hi + lo) / 2; m = (hi - lo < .4) | bad
    out = []
    for P in contourpy.contour_generator(w.x, w.z, np.ma.array(d, mask=m), line_type='Separate').lines(0.):
        if length(P) < 1.5: continue
        P, n, c, a, b, H = measure(w, G, resample(P))
        good = (c > .6) & (a < .62 * c) & (b < .62 * c); weak = (c > .38) & (a < .9 * c) & (b < .9 * c); weak = ndi.binary_closing(np.pad(weak | good, 5), np.ones(5))[5:-5] if len(P) > 6 else weak | good
        for i, j in runs(weak):
            if good[i:j].sum() >= 3 and j - i > 3: out.append(P[i:j])
    return out

def join(L, gap=2.6):
    """Pieces that go on in each other's direction (the high side always on the left) become one."""
    from scipy.spatial import cKDTree
    L = [np.asarray(l) for l in L]; unit = lambda v: v / (np.hypot(*v) + 1e-9)
    for turn_ in range(3):
        if len(L) < 1: break
        E, B = np.array([l[-1] for l in L]), np.array([l[0] for l in L]); C = []
        for i, js in enumerate(cKDTree(B).query_ball_point(E, gap)):
            a = L[i]; ta = unit(a[-1] - a[max(0, len(a) - 6)])
            for j in js:
                b = L[j]; v = b[0] - a[-1]; r = np.hypot(*v)
                if i == j and (len(a) < 16 or r < .8): continue
                q = r + 1.2 * (1 - ta @ unit(b[min(len(b) - 1, 5)] - b[0])) + (1.2 * (1 - v @ ta / r) if r > .7 else 0)
                if q < gap: C.append((q, i, j))
        nxt, prv = {}, {}
        for q, i, j in sorted(C):
            if i in nxt or j in prv: continue
            nxt[i] = j; prv[j] = i
        if not nxt: break
        out, done = [], set()
        for s in [i for i in range(len(L)) if i not in prv] + list(range(len(L))):           # chains first, then rings
            if s in done: continue
            c, i = [], s
            while i is not None and i not in done: done.add(i); c.append(L[i]); i = nxt.get(i)
            out.append(np.vstack(c + ([c[0][:1]] if i == s else [])))
        L = out
    return L

def edge(w, G, P):
    """The wall's true edge: the lidar's bare ground stops short of it, its surface does not. Where the surface falls to the lower level on a clean line beside the traced one, the line goes there."""
    P, n, c, a, b, H = measure(w, G, resample(P)); t = np.arange(-1.5, 5.01, .125); X = P[:, None, 0] - n[:, None, 0] * t; Z = P[:, None, 1] - n[:, None, 1] * t; T, D = w.at(w.T, X, Z), w.at(G, X, Z)
    hi, lo = D[:, 0], np.minimum(D[:, 16], D[:, 28]); mid = (hi + lo) / 2; o = np.full(len(P), np.nan)
    for i in range(len(P)):
        if hi[i] - lo[i] < 1.1: continue
        up = T[i] > mid[i]; k = np.where(up[:-1] & ~up[1:])[0]
        for q in k:
            if np.median(T[i, q + 4:q + 10] - D[i, q + 4:q + 10]) < max(.5, .25 * (hi[i] - lo[i])) and (T[i, q + 1:q + 10] < mid[i]).all() and T[i, max(0, q - 5):q].max(initial=0) < hi[i] + 2.4: f = (T[i, q] - mid[i]) / (T[i, q] - T[i, q + 1]); o[i] = t[q] + f * .125; break
    ok = np.isfinite(o)
    if ok.sum() < 5: return P, 0.
    med = np.array([np.nanmedian(o[max(0, i - 4):i + 5]) if ok[max(0, i - 4):i + 5].sum() > 4 else np.nan for i in range(len(P))]); mad = np.array([np.nanmedian(np.abs(o[max(0, i - 4):i + 5] - med[i])) if np.isfinite(med[i]) else np.nan for i in range(len(P))])
    ok &= (mad < .22) & (np.abs(o - med) < .5)
    if ok.sum() < 5 or ok.mean() < .3: return P, float(ok.mean())
    k = np.where(ok)[0]; far = np.abs(np.arange(len(P))[:, None] - k).min(1); q = np.interp(np.arange(len(P)), k, o[k]) * np.clip(1 - (far - 6) / 8, 0, 1); q = ndi.gaussian_filter1d(q, 2.5); return P - n * q[:, None], float(ok.mean())

def tls(P): c = P.mean(0); u = np.linalg.svd(P - c, full_matrices=False)[2][0]; return c, u
def corners(P, tol):
    """Douglas-Peucker: indices kept."""
    k = [0, len(P) - 1]; st = [(0, len(P) - 1)]
    while st:
        i, j = st.pop()
        if j - i < 2: continue
        a, b = P[i], P[j]; u = b - a; l = np.hypot(*u); d = np.abs(u[0] * (P[i:j + 1, 1] - a[1]) - u[1] * (P[i:j + 1, 0] - a[0])) / l if l > .5 else np.hypot(*(P[i:j + 1] - a).T); m = int(d.argmax())
        if d[m] > tol and 0 < m < j - i: k.append(i + m); st += [(i, i + m), (i + m, j)]
    return sorted(set(k))
def straight(P, tol):
    """A line of straight pieces: each the best line through its points, meeting in clean corners."""
    k = corners(P, tol); f = []
    for i, j in zip(k[:-1], k[1:]): e = 1 if j - i > 5 else 0; f.append(tls(P[i + e:j + 1 - e]) if j - i > 1 else (P[i], (P[j] - P[i]) / (np.hypot(*(P[j] - P[i])) + 1e-9)))
    foot = lambda p, l: l[0] + l[1] * ((p - l[0]) @ l[1]); V = [foot(P[k[0]], f[0])]
    for i in range(1, len(k) - 1):
        a, b = f[i - 1], f[i]; p = P[k[i]]; cr = a[1][0] * b[1][1] - a[1][1] * b[1][0]; q = None
        if abs(cr) > .17: s = ((b[0] - a[0])[0] * b[1][1] - (b[0] - a[0])[1] * b[1][0]) / cr; q = a[0] + a[1] * s
        V.append(q if q is not None and np.hypot(*(q - p)) < 1.3 else (foot(p, a) + foot(p, b)) / 2)
    V.append(foot(P[k[-1]], f[-1])); V = np.array(V)
    while len(V) > 3 and not closed(P):                                                       # little hooks at the ends
        s, a = np.hypot(*np.diff(V, axis=0).T), turn(V)
        if s[0] < 1.8 and a[0] > .7: V = V[1:]
        elif s[-1] < 1.8 and a[-1] > .7: V = V[:-1]
        else: break
    if closed(P): V[0] = V[-1] = (V[0] + V[-1]) / 2
    return V
def turn(V):
    t = np.diff(V, axis=0); a = np.arctan2(t[:, 1], t[:, 0]); return np.abs((np.diff(a) + np.pi) % (2 * np.pi) - np.pi)
def clean(P, tol=.42):
    """Straight pieces and corners; what bends on and on becomes a smooth curve."""
    from scipy.interpolate import splprep, splev
    V = straight(P, tol)
    if len(V) < 3: return V
    c = [0] + [i + 1 for i, a in enumerate(turn(V)) if a > math.radians(38)] + [len(V) - 1]; out = [V[0]]
    for i, j in zip(c[:-1], c[1:]):
        L = np.hypot(*np.diff(V[i:j + 1], axis=0).T)
        if j - i < 2 or L.min() > 9: out += list(V[i + 1:j + 1]); continue
        a, b = (int(np.hypot(*(P - v).T).argmin()) for v in (V[i], V[j]))
        if b - a < 8: out += list(V[i + 1:j + 1]); continue
        Q = np.vstack([V[i], P[a + 1:b], V[j]]); wt = np.ones(len(Q)); wt[[0, -1]] = 20
        tck = splprep(Q.T, w=wt, s=len(Q) * .2 ** 2, k=3)[0]; R = np.stack(splev(np.linspace(0, 1, max(8, int(L.sum() * 4))), tck), 1); out += list(R[corners(R, .045)][1:])
    return np.array(out)

def over_stairs(P, steps, side=5.5, on=1.2):
    """Points of a line that lie across a flight of steps: that is the flight, no wall."""
    m = np.zeros(len(P), bool); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9
    for s in steps:
        c = np.asarray(s.coords)
        if np.hypot(*(P - c.mean(0)).T).min() > 60: continue
        for a, b in zip(c[:-1], c[1:]):
            u = b - a; l = np.hypot(*u)
            if l < .3: continue
            u /= l; v = P - a; k = v @ u; d = np.abs(v[:, 0] * u[1] - v[:, 1] * u[0]); m |= (k > -on) & (k < l + on) & (d < side) & (np.abs(t @ u) < .5)
    return m
def reach(P, others, far=2.6):
    """Ends that stop just short of a house or of another wall go up to it; into a house 1.6 m, so that the step has its wall until nobody sees it."""
    P = np.asarray(P)
    if closed(P) or not others: return P
    for e in (0, 1):
        p, q = (P[0], P[1]) if e == 0 else (P[-1], P[-2]); u = (p - q) / (np.hypot(*(p - q)) + 1e-9); ray = LineString([p, p + u * far]); best = None
        for g in others:
            x = ray.intersection(g.boundary if g.geom_type.endswith('Polygon') else g)
            if not x.is_empty: d = Point(p).distance(x); best = d if best is None or d < best else best
        far_ = None if best is None else best + .25
        for g in others:
            if g.geom_type.endswith('Polygon'):
                d = -g.distance(Point(p)) if not g.contains(Point(p)) else g.boundary.distance(Point(p)); k = 1.6 - d if d >= 0 else (best or 0) + 1.6
                if d > -far and d < 1.6 and g.contains(Point(p + u * k)): far_ = max(far_ or 0, k)
        if far_ is not None and far_ > .02: r = p + u * far_; P = np.vstack([r, P]) if e == 0 else np.vstack([P, r])
    return P

# ------------------------------------------------------------------ the ground beside them
def smooth(a): a = np.clip(a, 0, 1); return a * a * (3 - 2 * a)
def cuts(L, x0, z0, nx, nz):
    """Which links between neighbouring nodes a wall crosses: (along x, along z)."""
    cx, cz = np.zeros((nz, nx - 1), bool), np.zeros((nz - 1, nx), bool)
    for P in L:
        Q = (np.asarray(P) - [x0, z0]) / S + 1e-5
        for (ax, az), (bx, bz) in zip(Q[:-1], Q[1:]):
            for j in range(max(0, math.ceil(min(az, bz))), min(nz - 1, math.floor(max(az, bz))) + 1):
                if az != bz:
                    i = math.floor(ax + (bx - ax) * (j - az) / (bz - az))
                    if 0 <= i < nx - 1: cx[j, i] = True
            for i in range(max(0, math.ceil(min(ax, bx))), min(nx - 1, math.floor(max(ax, bx))) + 1):
                if ax != bx:
                    j = math.floor(az + (bz - az) * (i - ax) / (bx - ax))
                    if 0 <= j < nz - 1: cz[j, i] = True
    return cx, cz
def links(cx, cz):
    nz, nx = cx.shape[0], cz.shape[1]; k = np.arange(nz * nx).reshape(nz, nx); a = np.r_[k[:, :-1][~cx], k[:-1][~cz]]; b = np.r_[k[:, 1:][~cx], k[1:][~cz]]; return a, b, nz * nx

def ground(w, G, L, hs=(), sure=()):
    """Heights at the nodes (every 0.5 m from x0, z0 on), each side of a wall by itself: clean ground as measured, the metre or two at the wall carried on from it.
    Under a house nothing is known (the lidar's surface there only spans from one side to the other): there the level outside runs on, each place taking that of the
    nearest open ground, so that levels meet deep inside the outline and never at it. sure: outlines whose heights are set by hand."""
    nx, nz = w.D.shape[1] + 1, w.D.shape[0] + 1; e = np.pad(G, 1, mode='edge'); V = (e[1:, 1:] + e[:-1, 1:] + e[1:, :-1] + e[:-1, :-1]) / 4
    X, Z = w.x0 + np.arange(nx) * S, w.z0 + np.arange(nz) * S; C = inward(L, hs); cx, cz = cuts(C, w.x0, w.z0, nx, nz); a, b, n = links(cx, cz)
    near, tall = np.ones((nz, nx), bool), np.ones((nz, nx), bool)
    for P in L: q = np.round((resample(P, .25) - [w.x0, w.z0]) / S).astype(int); q = q[(q[:, 0] >= 0) & (q[:, 0] < nx) & (q[:, 1] >= 0) & (q[:, 1] < nz)]; near[q[:, 1], q[:, 0]] = False; tall[q[:, 1], q[:, 0]] &= np.subtract(*sides(X, Z, V, resample(P, .25), 2.5)).max(initial=0) < 3.5
    dist = ndi.distance_transform_edt(near) * S; big = ndi.distance_transform_edt(tall) * S < 6 if not tall.all() else ~tall
    gz, gx = np.gradient(G, S); steep = np.hypot(gx, gz) > .85; lift = clipped(G, w.T, w.fill) - G; deep = lift > 1.5; lift = lift > .35; up = lambda m: ndi.maximum_filter(np.pad(m, 1, mode='edge'), 2)[1:, 1:]
    dirty = (dist < 1.1) | ((dist < 7) & up(deep)) | ((dist < 6) & ndi.binary_dilation(up(steep) | up(lift)) & (np.hypot(*np.gradient(ndi.gaussian_filter(V, 1.5), S)) > .12)) | (big & (np.hypot(*np.gradient(ndi.gaussian_filter(V, 1.), S)) > .3))
    home = w.nodes(hs); dark = home | up(w.fill) | (w.nodes([g.buffer(6) for g in hs]) & ndi.binary_dilation(up(w.plane))) | (w.nodes([g.buffer(1.2) for g in hs]) & ndi.binary_dilation(up(steep)))
    if len(sure): dark &= ~w.nodes([Polygon(p) for p in sure])
    known = ~dark & ~dirty; U = V.copy(); wt = np.where(dark, 1e-6, np.where(dirty, 2e-4, FINE))
    if dark.any() and known.any():
        rim = known & ndi.binary_dilation(~known, iterations=2); act = ~known | rim; m = act.ravel()[a] & act.ravel()[b]; A = sparse.csr_matrix((np.ones(m.sum()), (a[m], b[m])), (n, n)); s = np.where(rim.ravel())[0]
        d, _, src = csgraph.dijkstra(A, directed=False, indices=s, min_only=True, return_predecessors=True); ok = dark.ravel() & (src >= 0); U.ravel()[ok] = V.ravel()[src[ok]]; wt.ravel()[ok] = .05
    A = sparse.coo_matrix((np.ones(len(a)), (a, b)), (n, n)); A = A + A.T; wt = wt.ravel(); M = sparse.diags(np.asarray(A.sum(1)).ravel() + wt) - A
    h = sla.cg(M.tocsr(), wt * U.ravel(), x0=U.ravel(), rtol=0, atol=2e-5, maxiter=6000, M=sparse.diags(1 / M.diagonal()))[0].reshape(nz, nx); return X, Z, h, dist, (a, b, n), dirty | dark
def inward(L, hs, far=3.5, back=.25):
    """The lines as they divide the ground: where one ends at a house it goes on some way under it; and a little to the high side, so that the half metre in which the mesh goes from one level to the other lies under the coping and not before the wall."""
    T = STRtree(list(hs)) if len(hs) else None; out = []
    for P in L:
        P = np.asarray(P, float); ends = [None, None]
        for e, (p, q) in enumerate(((P[0], P[1]), (P[-1], P[-2]))):
            if T is None or closed(P): continue
            for k in T.query(Point(p).buffer(.6)):
                g = hs[k]
                if g.distance(Point(p)) > .5: continue
                u = (p - q) / (np.hypot(*(p - q)) + 1e-9); c = p + u * far
                if not g.contains(Point(c)):                                                 # not straight on: to the middle of the house
                    r = g.boundary.interpolate(g.boundary.project(Point(p))); v = [np.array([r.x, r.y]) + far * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 25)]; v = [(g.boundary.distance(Point(a)), i) for i, a in enumerate(v) if g.contains(Point(a))]
                    c = None if not v else np.array([r.x, r.y]) + far * np.array([math.cos(max(v)[1] * math.pi / 12), math.sin(max(v)[1] * math.pi / 12)])
                if c is not None: ends[e] = c; break
        P = np.vstack([a for a in (ends[0], P, ends[1]) if a is not None]); R = resample(P, .25); out.append(R + normals(R, 1.) * back)
    return out

def left(r, tan=1.73, cover=.8):
    """Steps of the new ground that no wall stands before: every pair of neighbouring nodes steeper than 60 degrees that lies neither at a wall line nor at or under a house, in groups (x0, z0, x1, z1, highest step, pairs)."""
    f, X, Z, w = r['f'], r['X'], r['Z'], r['w']; from_ = unary_union([LineString(l) for l in r['L']]) if r['L'] else None; bad = np.zeros(f.shape); own = w.nodes([g.buffer(1.) for g in r['houses']])
    for ax in (0, 1):
        d = np.abs(np.diff(f, axis=ax)); j, i = np.where(d > tan * S); x, z = X[i] + (S / 2 if ax else 0), Z[j] + (0 if ax else S / 2); far = shapely.distance(shapely.points(x, z), from_) > cover if from_ is not None else np.ones(len(x), bool); k = far & ~own[j, i]; np.maximum.at(bad, (j[k], i[k]), d[j[k], i[k]])
    l, n = ndi.label(ndi.binary_dilation(bad > 0, iterations=3)); out = []
    for q, s in enumerate(ndi.find_objects(l), 1):
        m = (l[s] == q) & (bad[s] > 0); out.append((float(X[s[1].start + 3 if s[1].start else 0]), float(Z[s[0].start + 3 if s[0].start else 0]), float(X[min(len(X), s[1].stop) - 1]), float(Z[min(len(Z), s[0].stop) - 1]), round(float(bad[s][m].max()), 2), int(m.sum())))
    return out

def blend(X, Z, h, dist, net, L, H, keep=None):
    """Into the game's own field away from the walls; streets keep the game's."""
    XX, ZZ = np.meshgrid(X, Z); g = game(XX, ZZ); st = street(XX, ZZ); a, b, n = net
    f = np.zeros(h.shape)
    for lo, r in ((0, 3.), (1.2, 4.5), (2.4, 6.), (4., 8.)):                                  # the higher the wall, the wider the old slope that has to go
        tag = np.ones(h.shape, bool)
        for P, q in zip(L, H):
            if q >= lo: k = np.round((resample(P, .25) - [X[0], Z[0]]) / S).astype(int); k = k[(k[:, 0] >= 0) & (k[:, 0] < len(X)) & (k[:, 1] >= 0) & (k[:, 1] < len(Z))]; tag[k[:, 1], k[:, 0]] = False
        if not tag.all(): f = np.maximum(f, 1 - smooth((ndi.distance_transform_edt(tag) * S - r) / 4.5))
    if keep is not None:                                                                    # and where the old field is still wrong at that distance (decks, wide courts), on as far as it is
        m = f > .98; more = ndi.binary_dilation(m, iterations=40, mask=m | ((np.abs(h - g) > .3) & keep)); f = np.maximum(f, 1 - smooth((ndi.distance_transform_edt(~more) * S - .5) / 4.5))
    s = np.where((st >= -.05).ravel())[0]
    if len(s):
        A = sparse.coo_matrix((np.full(len(a), S), (a, b)), (n + 1, n + 1)); A = sparse.csr_matrix(A + sparse.coo_matrix((np.full(len(s), 1e-6), (np.full(len(s), n), s)), (n + 1, n + 1))); d = csgraph.dijkstra(A, directed=False, indices=n, limit=5.)[:n].reshape(h.shape); f = f * smooth(np.where(np.isfinite(d), d, 9.) / 3.); f[st >= -.05] = 0
    d = (h - g) * f; return g + d * smooth((np.abs(d) - .04) / .08), g                      # what differs by less than 4 cm is left alone

def sides(X, Z, h, P, o=.75):
    P = np.asarray(P); t = np.gradient(P, axis=0) if len(P) > 2 else np.repeat(P[1:] - P[:1], 2, 0); t = t / (np.hypot(*t.T)[:, None] + 1e-9); n = np.stack([t[:, 1], -t[:, 0]], 1); g = lambda o: ndi.map_coordinates(h, [(P[:, 1] + n[:, 1] * o - Z[0]) / S, (P[:, 0] + n[:, 0] * o - X[0]) / S], order=0, mode='nearest'); return g(o), g(-o)

# ------------------------------------------------------------------ the whole map, piece by piece
BLOCK = 320.                                                                     # what one window is responsible for: whole tiles
def blocks(x0=F['x0'], z0=F['z0'], x1=F['x1'], z1=F['z1']):
    for j in range(math.floor((z0 - F['z0']) / BLOCK), math.ceil((z1 - F['z0']) / BLOCK)):
        for i in range(math.floor((x0 - F['x0']) / BLOCK), math.ceil((x1 - F['x0']) / BLOCK)): yield i, j
def core(b): return F['x0'] + BLOCK * b[0], F['z0'] + BLOCK * b[1], F['x0'] + BLOCK * (b[0] + 1), F['z0'] + BLOCK * (b[1] + 1)
def around(c, m): return c[0] - m, c[1] - m, c[2] + m, c[3] + m
def near_houses(w, m=8): return [houses()[k] for k in house_tree().query(w.box.buffer(m))]
@functools.cache
def house_tree(): return STRtree(houses())

def pieces(b):
    """Raw lines of one block."""
    c = core(b); w = Window(*around(c, 24)); L = []
    for P in trace(w, w.D, w.fill | w.mask([g.buffer(-1) for g in near_houses(w)])):
        m = (P[:, 0] >= c[0]) & (P[:, 0] < c[2]) & (P[:, 1] >= c[1]) & (P[:, 1] < c[3]); L += [P[i:j] for i, j in runs(m) if j - i > 1]
    return L
def finish(P):
    """One raw line -> clean lines with the step's height."""
    if length(P) < 3: return []
    a, b = P.min(0) - 14, P.max(0) + 14; w = Window(*np.floor(np.r_[a, b])); P = measure(w, w.D, resample(edge(w, w.D, P)[0]))[0]; m = ~over_stairs(P, osm_lines('highway', 'steps')) & (street(P[:, 0], P[:, 1]) < 0)
    if (o := [Polygon(q) for q in FIX['out'] if Polygon(q).intersects(w.box)]): m &= ~shapely.contains_xy(unary_union(o), P)
    out = []
    for i, j in runs(m):
        if (j - i) * S <= 3: continue
        q = clean(P[i:j]); H = height(w, q); a, c = sharp(w, q); known = any(LineString(q).distance(Point(p)) < 3 for p in FIX['keep']) or any(LineString(q).buffer(2.5).contains(g) or LineString(q).within(g.buffer(2.5)) for g in osm_lines('barrier', 'retaining_wall') if g.distance(LineString(q)) < 2)
        if known or H > LEAST and length(q) * H > 8 and a > .44 and c > .42: out.append((q, H))
    return out
def sharp(w, q):
    """Wall or bank: how much of the difference in height over 6 m falls within one metre, and that fall."""
    r = resample(q); n = normals(r); o = np.arange(-3, 3.01, .25); D = w.at(w.D, r[:, None, 0] + n[:, None, 0] * o, r[:, None, 1] + n[:, None, 1] * o); c = (D[:, 4:] - D[:, :-4]).max(1); return float(np.median(c / np.maximum(np.median(D[:, -5:], 1) - np.median(D[:, :5], 1), .3))), float(np.median(c))
def height(w, q):
    r = resample(q); n = normals(r); G = clipped(w.D, w.T, w.fill); f = lambda A, o: w.at(A, r[:, 0] + n[:, 0] * o, r[:, 1] + n[:, 1] * o); return float(np.median(np.median([f(G, o) for o in (1., 1.5, 2.)], 0) - np.median([f(w.D, o) for o in (-1., -1.5, -2.)], 0)))
def lines(pool, win=None):
    """All wall lines (line, height of the step), the ones by hand included."""
    B = list(blocks(*win) if win else blocks()); L = join([p for q in pool.map(pieces, B) for p in q]); out = [q for l in pool.map(finish, L, chunksize=8) for q in l]
    for a in FIX['add']:
        a = np.array(a, float)
        if win is None or box(*win).intersects(LineString(a)): w = Window(*np.floor(np.r_[a.min(0) - 14, a.max(0) + 14])); out.append((a, max(.6, height(w, a))))
    return out
def solve(a):
    """The new ground of one block: heights, blended into the old field."""
    b, L = a; c = core(b); w = Window(*around(c, 32)); hs = near_houses(w); R = [(l, h) for l, h in L if LineString(l).intersects(w.box)]
    if not R: return b, None
    X, Z, h, dist, net, dirty = ground(w, w.D, [l for l, _ in R], hs, w.sure); up = lambda m: ndi.maximum_filter(np.pad(m, 1, mode='edge'), 2)[1:, 1:]
    f, g = blend(X, Z, h, dist, net, [l for l, _ in R], [q for _, q in R], ~(up(w.fill) & ~w.nodes([q.buffer(2) for q in hs])) & ~w.nodes([q.buffer(-3) for q in hs])); r = dict(f=f, g=g, X=X, Z=Z, w=w, L=[l for l, _ in R], houses=hs)
    n = int(BLOCK / CELL); T = {}
    for j in range(n):
        for i in range(n):
            q = (slice(k := int(32 / S) + j * 32, k + N), slice(m := int(32 / S) + i * 32, m + N)); a, o = f[q], g[q]
            if a.shape == (N, N) and (np.abs(a - o) > .005).any(): T[b[0] * n + i, b[1] * n + j] = (np.round(a * 100).astype(np.int32), np.round(o * 100).astype(np.int32))
    return b, (T, [s for s in left(r) if c[0] <= s[0] < c[2] and c[1] <= s[1] < c[3]])

def shade(D, lo=None, hi=None):
    gz, gx = np.gradient(D, S); l = 1 / np.sqrt(1 + gx * gx + gz * gz); h = np.clip((gx * .5 + gz * .4 + .75) * l, 0, 1); lo, hi = np.percentile(D, [2, 98]) if lo is None else (lo, hi); n = np.clip((D - lo) / max(hi - lo, 1), 0, 1)
    return np.uint8(255 * np.clip(h[..., None] * (.5 + .6 * np.stack([n, 1 - abs(n - .5) * 1.2, 1 - n], -1)), 0, 1))
def view(x0, z0, x1, z1, A, L):
    """What was written, as plan() draws it."""
    w = Window(x0, z0, x1, z1); X, Z = np.meshgrid(w.x, w.z); g = game(X, Z); f = Tiles(A)(X.ravel() - S / 2 + 1e-4, Z.ravel() - S / 2 + 1e-4).reshape(X.shape); q = w.box; return dict(w=w, G=w.D, f=np.where(np.isfinite(f), f, g), g=g, L=[l for l in L if LineString(l).intersects(q)], houses=near_houses(w, 0))
def plan(r, out, k=5., pics='nhf', number=True, win=None):
    """Check pictures side by side: n aerial, h bare ground, s surface, f the new ground, o the game's old one; the walls over them."""
    from PIL import Image, ImageDraw, ImageFont
    w = r['w']; x0, z0, x1, z1 = win or (w.x0, w.z0, w.x1, w.z1); a, b, c, d = (int(round(v / S)) for v in (x0 - w.x0, x1 - w.x0, z0 - w.z0, z1 - w.z0)); q = (slice(c, d), slice(a, b)); A = dict(n=lambda: np.asarray(geo.aerial()[w.q])[q], h=lambda: shade(r['G'][q]), s=lambda: shade(w.T[q]), f=lambda: shade(r['f'][q]), o=lambda: shade(r['g'][q])); im = []
    for p in pics:
        i = Image.fromarray(A[p]()).resize((int((x1 - x0) * k), int((z1 - z0) * k)), 2 if p == 'n' else 0); e = ImageDraw.Draw(i); T = lambda c: [((x - x0) * k, (z - z0) * k) for x, z in c]
        for g in r['houses']: [e.line(T(y.exterior.coords), fill=(255, 255, 0)) for y in getattr(g, 'geoms', [g])]
        [e.line(T(l.coords), fill=(0, 255, 255), width=2) for l in osm_lines('highway', 'steps') if l.intersects(w.box)]
        if p != 'f' or number:
            for n, l in enumerate(r['L']):
                e.line(T(l), fill=(255, 0, 0), width=2); [e.point(t, fill=(255, 255, 255)) for t in T(l)]; t = T(l)[len(l) // 2]
                if number: e.text((t[0] + 3, t[1] - 5), str(n), fill=(255, 255, 255) if p == 'n' else (0, 0, 0))
        for g in np.arange(math.ceil(x0 / 20) * 20, x1, 20): e.text(((g - x0) * k, 0), str(int(g)), fill=(255, 0, 0))
        for g in np.arange(math.ceil(z0 / 20) * 20, z1, 20): e.text((0, (g - z0) * k - 5), str(int(g)), fill=(255, 0, 0))
        im.append(i)
    o = Image.new('RGB', (sum(i.width + 4 for i in im), im[0].height)); x = 0
    for i in im: o.paste(i, (x, 0)); x += i.width + 4
    o.save(out)

# ------------------------------------------------------------------ what the game reads
def parapet(w, P, hi):
    """Height of a wall's top above the ground behind it, where the surface shows one that runs level; else nan."""
    n = normals(P); o = np.arange(-.75, .76, .25); T = w.at(w.T, P[:, None, 0] + n[:, None, 0] * o, P[:, None, 1] + n[:, None, 1] * o, 0).max(1) - hi; out = np.full(len(P), np.nan)
    for i in range(len(P)):
        q = T[max(0, i - 4):i + 5]; m = np.median(q)
        if .3 < m < 1.7 and np.median(np.abs(q - m)) < .07: out[i] = m
    return out
def rails(w, P, hi, lo, wall, t, u):
    """At which points a guard rail belongs: a drop of more than 30 inches (0.76 m, the building code), no parapet, and behind the edge a floor one walks on, not shrubs."""
    n = normals(P); f = lambda o: np.abs(w.at(w.T, P[:, 0] + n[:, 0] * o, P[:, 1] + n[:, 1] * o) - w.at(w.D, P[:, 0] + n[:, 0] * o, P[:, 1] + n[:, 1] * o)); free = np.median([f(o) for o in (1., 1.5, 2., 2.5)], 0) < .22
    m = (hi - lo > .76) & ndi.median_filter(free, 11, mode='nearest') & (street(P[:, 0], P[:, 1]) < -.5); return [bool(m[np.abs(u - v).argmin()]) and not np.isfinite(wall) for v in t]
def slim(q, rail):
    """Points between which nothing happens go; rail: stretches (from point, to point) of the line with a guard rail."""
    a = np.c_[np.array(q['p']), q['hi'], q['lo'], q['top']]; k = [0]; n = len(a)
    for i in range(1, n - 1):
        j = k[-1]; s = lambda m: np.hypot(*(a[m, :2] - a[j, :2])); f = [s(m) / max(s(i + 1), 1e-6) for m in range(j + 1, i + 1)]; e = np.abs(a[j + 1:i + 1] - (a[j] + (a[i + 1] - a[j]) * np.array(f)[:, None]))
        if (e > [.03, .03, .05, .05, .05]).any() or rail[i] != rail[i + 1]: k.append(i)
    k.append(n - 1); r = [rail[i] for i in k]
    for c in ('p', 'hi', 'lo', 'top'): q[c] = [q[c][i] for i in k]
    g = [[int(i), int(j) - 1] for i, j in runs(np.array(r)) if j - i > 1]
    if g: q['rail'] = g
class Tiles:
    """The written ground as one surface: nearest node of a place (nan where no tile is)."""
    def __init__(t, A): t.A = A
    def __call__(t, x, z):
        i, j = np.round((np.asarray(x) - F['x0']) / S).astype(int), np.round((np.asarray(z) - F['z0']) / S).astype(int); return np.array([t.A[k][b % 32, a % 32] / 100. if (k := (a // 32, b // 32)) in t.A else np.nan for a, b in zip(i, j)])
def area_of(p):
    for n, (x0, z0, x1, z1) in AREAS.items():
        if x0 <= p[0] < x1 and z0 <= p[1] < z1: return n
    return f'{int((p[0] - F["x0"]) // 480)}_{int((p[1] - F["z0"]) // 480)}'
def wall(l, H, T):
    P = resample(l, .5); n = normals(P); g = lambda o: (lambda v: np.where(np.isfinite(v), v, game(P[:, 0] + n[:, 0] * o, P[:, 1] + n[:, 1] * o)))(T(P[:, 0] + n[:, 0] * o, P[:, 1] + n[:, 1] * o)); hi, lo = (ndi.median_filter(g(o), 5, mode='nearest') for o in (.75, -.75))
    w = Window(*np.floor(np.r_[P.min(0) - 8, P.max(0) + 8])); top = parapet(w, P, hi); wall = np.nanmedian(top) if np.isfinite(top).mean() > .6 else np.nan
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]; t = [0.]                       # at the points of the line and every 4 m between
    for a, b in zip(s[:-1], s[1:]): m = max(1, math.ceil((b - a) / 4)); t += [a + (b - a) * k / m for k in range(1, m + 1)]
    t = np.array(t); Q = np.stack([np.interp(t, s, l[:, k]) for k in (0, 1)], 1); u = np.linspace(0, s[-1], len(P)); f = lambda a: np.interp(t, u, ndi.gaussian_filter1d(a, 1.5, mode='nearest')); h, k = f(hi), f(lo); y = h + (wall if np.isfinite(wall) else .1); num = lambda a: [round(float(v), 2) for v in a]
    q = dict(p=[num(v) for v in Q], hi=num(h), lo=num(np.minimum(h, k)), top=num(y), w=.7 if (h - k).max() > 2.5 else .6 if (h - k).max() > 1.2 else .5, area=area_of(Q[len(Q) // 2]))
    if np.isfinite(wall): q['parapet'] = round(float(wall), 2)
    slim(q, rails(w, P, hi, lo, wall, t, u)); return q
def write(R, L):
    T = {k: v for _, r in R if r for k, v in r[0].items()}; n = {k: int((np.abs(a - o) > 25).sum()) for k, (a, o) in T.items()}; keys = sorted((k for k in T if n[k] >= WORTH), key=lambda k: (k[1], k[0])); A = {}
    e = np.arange(N) * S
    for i, j in keys:                                                                        # beside a tile that is not worth it the ground comes back to the old one within 3 m
        d = np.full((N, N), 9.)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (i + a, j + b) not in n or n[i + a, j + b] < WORTH: x = e if a < 0 else e[::-1] if a > 0 else e * 0; z = e if b < 0 else e[::-1] if b > 0 else e * 0; d = np.minimum(d, np.hypot(x[None], z[:, None]))
        t, o = T[i, j]; A[i, j] = np.round(o + (t - o) * smooth(d / 3)).astype(np.int32)
    for i, j in keys:                                                                        # edges: the same on both sides, and the game's field where no neighbour follows
        for s, (di, dj) in {(slice(None), 0): (-1, 0), (slice(None), N - 1): (1, 0), (0, slice(None)): (0, -1), (N - 1, slice(None)): (0, 1)}.items():
            if (i + di, j + dj) not in A: A[i, j][s] = T[i, j][1][s]
        for s, (di, dj) in {(0, 0): (-1, -1), (0, N - 1): (1, -1), (N - 1, 0): (-1, 1), (N - 1, N - 1): (1, 1)}.items():
            if any(k not in A for k in ((i + di, j), (i, j + dj), (i + di, j + dj))): A[i, j][s] = T[i, j][1][s]
    for i, j in keys:
        if (i + 1, j) in A: A[i + 1, j][:, 0] = A[i, j][:, -1]
        if (i, j + 1) in A: A[i, j + 1][0] = A[i, j][-1]
    a = np.concatenate([A[k] for k in keys]).astype(np.int64); d = np.diff(np.diff(a, axis=0, prepend=0), axis=1, prepend=0)      # as differences, which cityQuery.ts (grid, undelta) puts together again
    z = gzip.compress(struct.pack('<III', 0x325a5844, N, len(a)) + (d & 0xffff).astype('<u2').tobytes(), 9, mtime=0); W = [wall(l, h, Tiles(A)) for l, h in L]; W = [q for q in W if max(np.subtract(q['hi'], q['lo'])) > .4]
    J = json.dumps(dict(cell=CELL, tiles=[[int(i), int(j)] for i, j in keys], walls=W), separators=(',', ':')); open(PUB + 'steps.bin.gz', 'wb').write(z); open(PUB + 'steps.json', 'w', encoding='utf8').write(J)
    print(len(keys), 'tiles,', len(W), 'walls', round(sum(length(q['p']) for q in W)), 'm | steps.bin.gz', round(len(z) / 1024, 1), 'kB, steps.json', round(len(J) / 1024, 1), 'kB, gzipped', round(len(gzip.compress(J.encode(), 9)) / 1024, 1)); return A, W

def survey(want, pool):
    """Lines and ground of the named areas (or 'all') -> lines with heights, blocks."""
    reg = [AREAS[n] for n in want if n in AREAS]; inside = lambda l, a: a[0] <= (m := resample(l)[len(resample(l)) // 2])[0] < a[2] and a[1] <= m[1] < a[3]
    L = lines(pool) if 'all' in want else [q for a in reg for q in lines(pool, around(a, 30)) if inside(q[0], a)]
    C = [LineString(l) for l, _ in L]; T = STRtree(C); O = house_tree(); L = [(reach(l, [houses()[k] for k in O.query(C[i].buffer(4))] + [C[k] for k in T.query(C[i].buffer(4)) if k != i]), h) for i, (l, h) in enumerate(L)]
    B = sorted({b for l, _ in L for b in blocks(*around(np.r_[l.min(0), l.max(0)], 20))}); return L, [r for r in pool.imap_unordered(solve, [(b, [q for q in L if box(*around(core(b), 40)).intersects(LineString(q[0]))]) for b in B]) if r[1]]

if __name__ == '__main__':
    from multiprocessing import Pool
    import pickle, time
    t0 = time.time(); want = sys.argv[1:] or list(AREAS)
    with Pool(8) as pool: L, R = survey(want, pool)
    bare = sorted((s for _, r in R for s in r[1]), key=lambda s: -s[4]); A, W = write(R, L); pickle.dump(dict(L=L, A=A, W=W, bare=bare), open(geo.C + 'steps.pkl', 'wb'))
    os.makedirs(ROOT + '/shots/steps', exist_ok=True); [plan(view(*AREAS[n], A, [np.array(q['p']) for q in W]), f'{ROOT}/shots/steps/{n}.png', 6., 'nf') for n in want if n in AREAS]
    print('steps without a wall:', len(bare), *bare[:80], sep='\n   '); print(round(time.time() - t0), 's')
