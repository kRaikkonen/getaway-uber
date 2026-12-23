"""The low green of the campus, plant by plant: bushes and hedges where the lidar has them (place and height measured), and low cover in
the planted beds osm outlines there. What cannot be known: the species. Uses the last bake's state; writes street_facts/greens_campus.json,
which dressing.py takes into public/city/dressing.json (no new bake needed).
/d/rally/geo/.venv python -X utf8 tools/city/campus_green.py"""
import os, sys, json, pickle, numpy as np
os.chdir('D:/rally/Getaway'); sys.path.insert(0, 'tools/city')
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
from shapely.geometry import box, LineString
from shapely.ops import unary_union
from shapely import STRtree
from layout import F
C = 'tools/city/.cache_east/'; X0, X1, Z0, Z1 = 1450, 3010, -760, 560          # Presidents Circle to the hospitals, Merrill Engineering to South Campus Drive
i0, i1, j0, j1 = (int((X0 - F['x0']) * 2), int((X1 - F['x0']) * 2), int((Z0 - F['z0']) * 2), int((Z1 - F['z0']) * 2))
st = pickle.load(open(C + 'state.pkl', 'rb')); area = box(X0, Z0, X1, Z1); W, H = i1 - i0, j1 - j0
def parts(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def ras(gs, grow=0.):
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); at = lambda c: [((x - X0) * 2 - .5, (z - Z0) * 2 - .5) for x, z in c]; gs = [g for g in gs if g.intersects(area)]
    for g in gs:
        for q in parts(g.buffer(grow) if grow else g):
            if len(q.interiors) == 0: d.polygon(at(q.exterior.coords), fill=1); continue
            t = Image.new('L', (W, H)); e = ImageDraw.Draw(t); e.polygon(at(q.exterior.coords), fill=1); [e.polygon(at(r.coords), fill=0) for r in q.interiors]; im.paste(1, mask=t.point(lambda v: v * 255))
    return np.asarray(im) > 0
layers = lambda k: [q for g in (st['U'][k] if isinstance(st['U'][k], (list, tuple)) else [st['U'][k]]) for q in parts(g)]
print({k: len(layers(k)) for k in st['U']})
h = np.asarray(np.load(C + 'h_h.npy', mmap_mode='r')[j0:j1, i0:i1]); photo = np.asarray(np.load(C + 'delit.npy', mmap_mode='r')[j0 // 2:j1 // 2, i0 // 2:i1 // 2]).repeat(2, 0).repeat(2, 1)
import geo, dry_water
drywater = [g for k in ('land', 'street', 'places') for e in geo.elements(k) if e['type'] != 'node' and (e['tags'].get('natural') == 'water' or e['tags'].get('amenity') == 'fountain') and (g := geo.area(e)) is not None and dry_water.dry(e['tags'], g)]
beds, lawn = ras(layers('plants') + drywater), ras(layers('grass'))
taken = ras(st['live'], .45) | ras([st['roadway']], .5) | ras([l.buffer(w / 2 + .3) for l, w in st['walks']]) | ras([s[0].buffer(s[1] / 2 + .4) for s in st['service']]) | ras(st['parking_osm'], .2) | ras(st['lots'] and [l['poly'] for l in st['lots']], 2)
walls = ras([LineString([(b[k], b[k + 1]) for k in range(2, len(b) - 1, 2)]).buffer(.6) for b in st['barriers'] if len(b) >= 6]); posts = np.zeros((H, W), bool)
for x, z, *_ in st['posts']:
    if X0 < x < X1 and Z0 < z < Z1: posts[min(H - 1, int((z - Z0) * 2)), min(W - 1, int((x - X0) * 2))] = True
posts = ndi.binary_dilation(posts, iterations=1)
r, g, b = photo[..., 0], photo[..., 1], photo[..., 2]; green = (g > r * .97) & (g > b * 1.12)
tall = ndi.binary_dilation(h > 2.7, iterations=3); low = ndi.gaussian_filter(np.where((h > .3) & (h < 2.6), h, 0), .7)
bush = (low > .32) & ~tall & ~taken & ~walls & ~posts & (beds | lawn & green)
lab, n = ndi.label(bush); size = np.bincount(lab.ravel()); bush &= (size[lab] >= 4)                       # a square metre or more: not a sign, not a person
pk = np.argwhere(bush & (low == ndi.maximum_filter(low, 3))); o = np.argsort(-low[pk[:, 0], pk[:, 1]]); pk = pk[o]; T = cKDTree(pk); keep = np.ones(len(pk), bool)
for i in range(len(pk)):
    if keep[i]:
        for j in T.query_ball_point(pk[i], 1.7): keep[j] &= j <= i
pk = pk[keep]; rng = np.random.default_rng(5); out = []; top = ndi.maximum_filter(np.where(h < 2.7, h, 0), 3)
for j, i in pk: out.append((X0 + (i + .5) / 2 + rng.uniform(-.12, .12), Z0 + (j + .5) / 2 + rng.uniform(-.12, .12), float(np.clip(top[j, i] / .76, .7, 2.8)), 0))
nb = len(out)
# the beds between and below: low cover, thinner where the photo shows bare bark; more of it is grass where the bed is pale
K = cKDTree([q[:2] for q in out]) if out else None; free = beds & ~taken & ~walls & ~posts
for z in np.arange(Z0 + .5, Z1, 1.05):
    for x in np.arange(X0 + .5, X1, 1.05):
        a, c = x + rng.uniform(-.4, .4), z + rng.uniform(-.4, .4); i, j = int((a - X0) * 2), int((c - Z0) * 2)
        if not (0 <= i < W and 0 <= j < H and free[j, i]) or K is not None and K.query((a, c))[0] < .9: continue
        if rng.random() > (.9 if green[j, i] or tall[j, i] else .45): continue
        out.append((a, c, rng.uniform(.6, .95), 2 if rng.random() < (.3 if green[j, i] else .65) else 0))
s = [v for x, z, q, k in out for v in (round(x * 10), round(z * 10), round(q * 10), k)]
json.dump([{'kind': 'greens', 'p': [[X0, Z0]], 's': s}], open('tools/city/street_facts/greens_campus.json', 'w'), separators=(',', ':'))
print('beds', round(beds.sum() / 4), 'm2; bushes from the lidar', nb, '; low cover in beds', len(out) - nb)
im = np.clip(photo ** .45 * 255, 0, 255).astype(np.uint8); im = Image.fromarray(im); d = ImageDraw.Draw(im)
for k, (x, z, q, t) in enumerate(out): d.point(((x - X0) * 2, (z - Z0) * 2), fill=(255, 40, 40) if k < nb else (255, 230, 0))
im.save('shots/greens.png')
