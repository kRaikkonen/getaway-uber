"""The street side of Smith's (400 South, x -553..-386): what the aerial photo and the lidar show between the kerb and the car park: the
lawn strip, the planted strip, the pale stones either side of the way in, the low wall (its height measured metre by metre) and every
shrub (place and height measured). Species and the wall's stone are not known. Appends to street_facts/smiths_edge.json, which dressing.py
takes in; also puts it into public/city/dressing.json.   /d/rally/geo/.venv python -X utf8 tools/city/smiths_edge.py"""
import sys, json, pickle, numpy as np
sys.path.insert(0, 'tools/city')
from layout import F
from scipy import ndimage as ndi
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
C = 'tools/city/.cache_east/'; h = np.load(C + 'h_h.npy', mmap_mode='r'); st = pickle.load(open(C + 'state.pkl', 'rb')); road = st['roadway'].buffer(.22); X0, X1, Z0, Z1 = -556, -384, 556, 624
drive = unary_union([s[0].buffer(s[1] / 2) for s in st['service'] if s[0].distance(Point(-491, 616)) < 3] + [box(-495.5, 600, -487.5, 624)])
smooth = lambda g: g.buffer(-1.2).buffer(1.2) if g.area > 12 else g
lawn = unary_union([box(-552.5, 618.7, -499.5, 623), box(-483.5, 618.7, X1, 623)]).difference(road).difference(drive)
stones = unary_union([Polygon([(-507.5, 607), (-503, 605.4), (-498, 606.4), (-496.2, 610), (-496.2, 616), (-507.5, 616)]), Polygon([(-486.6, 611), (-484, 608.2), (-480, 607.2), (-475.6, 608), (-475.6, 610.4), (-480.6, 611.4), (-480.6, 616), (-486.4, 616)])])
soil = unary_union([box(-552.5, 606, -545, 616), box(-545, 612.7, -507.5, 616), box(-480.6, 613.2, X1, 616), box(-553.4, 560, -551.4, 606)]).difference(road)
rows = []
def cover(g, what, y):
    for q in getattr(g, 'geoms', [g]):
        if q.area > 1: rows.append(dict(kind='cover', p=[[round(x, 2), round(z, 2)] for x, z in list(q.simplify(.05).exterior.coords)[:-1]], col=what, h=y))
for q in getattr(lawn, 'geoms', [lawn]): cover(q.buffer(-.4).buffer(.4), 'lawn', 0)
cover(stones.geoms[0].buffer(-.6).buffer(.6), 'stones', 0); cover(stones.geoms[1].buffer(-.4).buffer(.4), 'stones', 0); cover(soil, 'bark', 0)
# the wall: the highest cell under 1.9 m across its line, every 2 m, median of three
at = lambda x, z: float(h[int((z - F['z0']) * 2), int((x - F['x0']) * 2)]); xs = np.arange(-480.5, X1 + .1, 2.); top = []
for x in xs: v = [at(x + a, z) for a in (-.5, 0, .5) for z in (613.1,)]; v = [q for q in v if q < 1.9]; top.append(max(v) if v else np.nan)
top = np.array(top); ok = ~np.isnan(top); top = np.interp(xs, xs[ok], top[ok]); top = np.clip(ndi.median_filter(top, 5), .5, 1.45); print('wall', top.round(2).tolist())
for k in range(0, len(xs) - 1, 6): e = min(k + 6, len(xs) - 1); rows.append(dict(kind='low_wall', p=[[float(xs[k]), 613.05], [float(xs[e]), 613.05]], size=[.3, round(float(np.median(top[k:e + 1])), 2)], col='#8d8576'))
# shrubs: peaks of the low layer inside the planted ground
i0, i1, j0, j1 = [int(v) for v in ((X0 - F['x0']) * 2, (X1 - F['x0']) * 2, (Z0 - F['z0']) * 2, (Z1 - F['z0']) * 2)]; H = np.array(h[j0:j1, i0:i1]); low = np.where((H > .22) & (H < 1.9), H, 0); s = ndi.gaussian_filter(low, .5); green = unary_union([soil.difference(box(-481, 612.6, X1, 613.55)), stones]); s_ = []; have = []
for j, i in sorted(np.argwhere((s > .2) & (s == ndi.maximum_filter(s, 3))).tolist(), key=lambda q: -s[q[0], q[1]]):
    x, z = X0 + (i + .5) / 2, Z0 + (j + .5) / 2
    if not green.contains(Point(x, z)) or any((x - a) ** 2 + (z - b) ** 2 < 1.25 ** 2 for a, b in have): continue
    have.append((x, z)); s_ += [round(x * 10), round(z * 10), round(float(np.clip(H[max(0, j - 1):j + 2, max(0, i - 1):i + 2].clip(0, 1.9).max() / .72, .6, 2.)) * 10), 0]
print(len(have), 'shrubs measured')
# under the crowns of the street trees the lidar sees no shrubs; the planted strip goes on there as low cover
rng = np.random.default_rng(3)
for x in np.arange(-545, X1, 1.15):
    for z in (613.9, 615.1):
        a, b = x + rng.uniform(-.35, .35), z + rng.uniform(-.25, .25); q = Point(a, b)
        if at(a, b) > 2.2 and soil.contains(q) and not any((a - u) ** 2 + (b - v) ** 2 < 1 for u, v in have) and rng.random() < .7: s_ += [round(a * 10), round(b * 10), int(rng.integers(7, 11)), 0 if rng.random() < .75 else 2]
rows.append(dict(kind='greens', p=[[X0, Z0]], s=s_, note='smiths_edge')); json.dump(rows, open('tools/city/street_facts/smiths_edge.json', 'w'), separators=(',', ':'))
D = json.load(open('public/city/dressing.json', encoding='utf8')); D = [r for r in D if r.get('src') != 'smiths_edge']; D += [dict(r, src='smiths_edge') for r in rows]; json.dump(D, open('public/city/dressing.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print(len(rows), 'rows')
