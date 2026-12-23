# Plazas on a deck: the ground beside a retaining wall is level up to the wall and level again below it. layout.ground smooths the lidar over
# some 5 m (right for streets), which made a slope of such a step. Here both sides keep their own height, and what stands at the edge (walls, stairs, the
# mouths of the garage below) is listed with the heights the lidar has. Metres above y = 0 (1291.0 m).
import numpy as np, shapely
from scipy import ndimage as ndi
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
import geo
from layout import F, W2, H2, KERB, grid, geoms

# American Plaza, 44 West 300 South (osm way/705603829, layer 1, over the parking of way/1078329815): a deck at 16.55, 3.4 m above the car park to the west and above 300 South.
DECKS = [dict(name='American Plaza', level=16.55, area=(-1990., 27., -1850., 134.), fade=4.5,
    deck=[(-1922.9, 22.), (-1899.6, 22.), (-1899.6, 32.), (-1884.3, 32.), (-1884.3, 30.8), (-1859.1, 30.8), (-1859.1, 34.3), (-1861.2, 34.3), (-1861.2, 37.7), (-1867.3, 37.7), (-1869.3, 39.9), (-1869.3, 47.), (-1875., 47.), (-1875., 108.), (-1890., 112.),
          (-1890., 121.2), (-1916.2, 121.2), (-1916.2, 126.4), (-1917.4, 126.4), (-1917.4, 128.7), (-1919.7, 128.7), (-1919.7, 126.4), (-1922.9, 126.4)],
    parts=[[(-1987., 45.), (-1915., 45.), (-1915., 71.3), (-1964.1, 71.3), (-1964.1, 66.3), (-1987., 66.3)]],      # the walk south of the Hilton, 15.6: above the car park, below the deck
    gap=[((-1931., 104., -1922.9, 128.), 14.6), ((-1927., 61., -1922.9, 71.3), 15.65)],                                                                       # beside Broadway Media the lidar's bare ground is only filled in between wall and deck: not above this; and under the steps
    # top of the wall, its line; where the lidar saw a parapet its top
    walls=[(16.6, [(-1922.9, 34.5), (-1922.9, 62.1)]), (16.6, [(-1922.9, 71.3), (-1922.9, 123.4)]), (17.6, [(-1922.9, 123.4), (-1922.9, 126.4), (-1922.4, 126.4)]), (17., [(-1905.5, 121.2), (-1916.2, 121.2), (-1916.2, 126.4), (-1917.4, 126.4)]),
           (16.6, [(-1917.4, 126.4), (-1917.4, 128.7), (-1919.7, 128.7), (-1919.7, 126.4)]), (17.5, [(-1884.3, 32.), (-1899.6, 32.)]), (16.6, [(-1899.6, 32.), (-1899.6, 25.)]), (17.75, [(-1859.1, 30.8), (-1859.1, 34.3)]), (16.6, [(-1859.1, 34.3), (-1861.2, 34.3)]),
           (16., [(-1922.9, 71.3), (-1964.1, 71.3), (-1964.1, 66.3)]), (15.6, [(-1964.1, 66.3), (-1975., 66.3)])],
    # steps, top, width, line from the upper to the lower end (osm way/705603828: 19 steps, 705603826: 8; 1316175725: the lidar's slope)
    stairs=[(19, 16.55, 2.6, (-1921.1, 126.4), (-1921.1, 132.2)), (8, 16.55, 3.3, (-1861.2, 36.), (-1859., 36.)), (6, 16.55, 9., (-1922.9, 66.7), (-1925.9, 66.7))],
    # the ways into the garage below: height (assumed), line, with the open side on the right when one looks along it from below
    mouths=[(2.5, (-1905.7, 121.2), (-1915.8, 121.2)), (2.3, (-1964.1, 66.5), (-1964.1, 71.1))]),
    # Natural History Museum: the court before the way in lies at 243.3, the terrace beside it at 247.85, a wall between them. North of the wall's corner the terrace is part of the model: there the ground stays on the court's level right up to it
    dict(name='Natural History Museum', level=247.85, area=(3915., -34., 3976., 48.), fade=5., parts=[], stairs=[], mouths=[],
    deck=[(3964.3, 26.6), (3956.5, 30.4), (3957.5, 40.6), (3962.8, 39.7), (3966.1, 30.3)],
    gap=[([(3959.0, 8.8), (3948.2, 14.0), (3956.2, 30.6), (3967.0, 25.3)], 243.35), ([(3953.7, -2.0), (3942.9, 3.2), (3948.2, 14.0), (3959.0, 8.8)], 246.)],
    walls=[(248.7, [(3961.2, 28.1), (3956.5, 30.4), (3957.5, 40.6)])])]

def polygon(d): return Polygon(d['deck']).buffer(0)

def levels(g, base, sdf=None, say=print):
    """g: the ground (2 m cells, metres above y = 0), corrected in place."""
    X, Z = grid(2); D = np.asarray(geo.lidar('dem')).reshape(H2, 4, W2, 4).mean((1, 3)).astype(np.float64) - base
    for d in DECKS:
        P = polygon(d); a = d['area']; w = (slice(int((a[1] - 30 - F['z0']) / 2), int((a[3] + 30 - F['z0']) / 2)), slice(int((a[0] - 30 - F['x0']) / 2), int((a[2] + 30 - F['x0']) / 2))); x, z, v = X[w], Z[w], D[w].copy(); has = lambda p: shapely.contains_xy(p, x, z)
        for b, top in d['gap']: m = has(Polygon(b) if len(b[0:1]) and isinstance(b[0], tuple) else box(*b)); v[m] = np.minimum(v[m], top)
        own = [Polygon(p) for p in d['parts']]; new = np.zeros_like(v); full = np.zeros(v.shape, bool)
        def mean(m, far=60):                                                    # the lidar's heights of one level alone, smoothed among themselves and carried on a little beyond its edge
            for s in (.8, 2., 5., far):
                n = ndi.gaussian_filter(m * 1., s); q = ndi.gaussian_filter(np.where(m, v, 0.), s); r = q / np.maximum(n, 1e-12) if s == .8 else np.where(n0 > .02, r, q / np.maximum(n, 1e-12)); n0 = n if s == .8 else np.maximum(n0, n)
            return r
        rest = ~has(P.buffer(1., join_style='mitre')) & ~has(unary_union(own).buffer(1., join_style='mitre')); new = mean(rest)
        for p in own: k = has(p.buffer(-1.7, join_style='mitre').union(p.intersection(box(-1e5, -1e5, 1e5, p.bounds[1] + 4)))); new = np.where(k, mean(has(p.buffer(-.8, join_style='mitre').difference(P.buffer(.2)))), new)
        k = has(P.buffer(-1.7, join_style='mitre')); new = np.where(k, d['level'], new); d['high'] = [(float(p), float(q)) for p, q in zip(x[k], z[k])]
        r = shapely.distance(box(*a), shapely.points(x, z)); f = np.clip(1 - r / d['fade'], 0, 1); f = f * f * (3 - 2 * f)
        if sdf is not None: f = f * np.clip(-np.asarray(sdf)[::2, ::2][:H2, :W2][w] / 3, 0, 1)
        old = g[w].copy(); g[w] = old * (1 - f) + (new - KERB) * f; say(d['name'], 'ground changed by', round(float((g[w] - old).min()), 2), 'to', round(float((g[w] - old).max()), 2), 'm, cells', int((np.abs(g[w] - old) > .3).sum()))
    return g

def things():
    """(rows for the game: 12 wall [top, line], 13 mouth [height, line], 14 stairs [steps, top, width, line], 15 deck beside the wall [level, triangles]; what stops a car)"""
    rows, rings = [], []; r2 = lambda c: [round(float(v), 2) for p in c for v in p]
    for d in DECKS:
        P = polygon(d); H = {(round(x), round(z)) for x, z in d['high']}; whole = unary_union([box(x, z, x + 2, z + 2) for x, z in d['high'] if all((round(x + a), round(z + b)) in H for a, b in ((2, 0), (0, 2), (2, 2)))] or [Polygon()])
        near = unary_union([LineString(l).buffer(4.4) for t, l in d['walls']] + [LineString(s[3:]).buffer(s[2] / 2 + 2.5) for s in d['stairs']]); rim = P.difference(whole.buffer(-.06, join_style='mitre')).intersection(near).buffer(-.02).buffer(.02, join_style='mitre')
        for t, l in d['walls']:
            rows.append([12, t] + r2(l))
            for p, q in zip(l[:-1], l[1:]):
                p, q = np.array(p), np.array(q); L = float(np.hypot(*(q - p))); n = np.array([p[1] - q[1], q[0] - p[0]]) / L * .2; rings.append([p + n, q + n, q - n, p - n])
        for h, p, q in d['mouths']: rows.append([13, h] + r2([p, q]))
        for n, t, w, p, q in d['stairs']:
            rows.append([14, n, t, w] + r2([p, q])); rings.append(np.asarray(LineString([p, q]).buffer(w / 2, cap_style='flat').exterior.coords)[:-1])
        for g in geoms(rim):
            if g.area < .3: continue
            rows.append([15, d['level'] + .02] + r2([c for t in shapely.constrained_delaunay_triangles(g).geoms if t.area > 1e-3 for c in t.exterior.coords[:3]]))
            rings += [np.asarray(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms if t.area > .5]
    return rows, rings
