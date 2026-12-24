"""Crowns the county lidar and the NAIP picture show and the game had no tree for: a tree each, with its trunk in the collision list.
Sources: lidar 2023 (UGRC, CC BY 4.0), NAIP (public domain), OSM. Clear of roadways, houses, models, car parks' bays, drives, walks, places' ways in.
  python -X utf8 tools/city/trees_lidar.py <folder with treesat.bin.gz, city.bin, city.json>... [--dry]      (safe to run again; run after a bake and after solids_fit.py)"""
import sys, os, json, gzip, pickle, math
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from affine import Affine
from rasterio import features
import shapely
from shapely.geometry import Polygon, LineString, Point
sys.path.insert(0, 'tools/city'); import furnish, geo, thin
OUT = [a.rstrip('/') + '/' for a in sys.argv[1:] if a[0] != '-']; DRY = '--dry' in sys.argv; C = 'tools/city/.cache_east/'; X0, Z0 = -2120., -930.; say = lambda *a: print(*a, flush=True)
st = pickle.load(open(C + 'state.pkl', 'rb')); H = np.asarray(np.load(C + 'h_h.npy', mmap_mode='r')); N = np.asarray(np.load(C + 'naip.npy', mmap_mode='r')).astype(np.int16)
def trees(d): q = np.frombuffer(gzip.decompress(open(d + 'treesat.bin.gz', 'rb').read()), '<u2').reshape(8, -1); return np.cumsum(q.astype(np.uint16), axis=1, dtype=np.uint16)
Q8 = trees(OUT[0]); T = np.stack([Q8[0] / 10 - 2200, Q8[2] / 28 - 1000, Q8[3] / 100, Q8[4] / 1000], 1)
more = [(r[0], r[2], r[4], r[5]) for r in json.load(open('public/city/outskirts.json', encoding='utf8'))['trees']]
lots = json.load(open('shots/tmp/lot_trees.json')) if os.path.exists('shots/tmp/lot_trees.json') else []; A = np.vstack([T, np.array(more), np.array([(r[0], r[2], r[4], r[5]) for r in lots]).reshape(-1, 4)]); say('trees', len(T), '+', len(more), '+', len(lots), 'in car parks')
def mask(gs): gs = [(g, 1) for g in gs if g is not None and not g.is_empty]; return features.rasterize(gs, out_shape=H.shape, transform=Affine(.5, 0, X0, 0, .5, Z0), fill=0, dtype='uint8', all_touched=True) > 0
J = json.load(open(OUT[0] + 'city.json', encoding='utf8')); outl = [Polygon(np.array(r).reshape(-1, 2)).buffer(0) for r in json.load(open('public/city/landmarks/outlines.json', encoding='utf8')) if r and len(r) >= 6]
built = mask([b['g'] for b in st['B']] + outl); wall = nd.distance_transform_edt(~built) * .5
mid = [LineString(np.array(e['p']).reshape(-1, 2)) for e in J['graph']['edges']]; near = shapely.STRtree(mid); way = []
for p in J['pois']:
    q = Point(p['x'], p['z']); way.append(q.buffer(6)); r = mid[near.nearest(q)]; way.append(LineString([q, r.interpolate(r.project(q))]).buffer(3))
way += [Point(s['x'], s['z']).buffer(5) for s in J['spawns']]
keep = mask([st['roadway'].buffer(.8)] + [m.buffer(2.6) for m in mid] + [l.buffer(w / 2 + .4) for l, w, *_ in st['service']] + [p.buffer(.3) for p in st['parking_osm']] + [d.buffer(.4) for d in st['drives']] + [l.buffer(w / 2 + .3) for l, w, *_ in st['walks']] + way)
green = nd.uniform_filter((2 * N[..., 1] - N[..., 0] - N[..., 2]).astype(np.float32), 5); f = nd.uniform_filter(H, 3)
R_ = np.asarray(np.load(C + 'plane_r.npy', mmap_mode='r')); rough = nd.maximum_filter(np.minimum(R_, 3.), 3) > .22; roof = nd.binary_dilation(~np.isnan(np.asarray(np.load(C + 'model.npy', mmap_mode='r'))), iterations=2)      # a roof is flat, a crown is not; roofs of houses pulled down since count too
crown = nd.binary_opening((f > 3.5) & (H < 32) & (green > 8) & ~built & rough & ~roof & (wall > 2.5), np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.6); yy, xx = np.nonzero(crown); P = np.stack([xx * .5 + X0 + .25, yy * .5 + Z0 + .25], 1)
def bare(A): d, i = cKDTree(A[:, :2]).query(P); return d > np.maximum(4.5, .5 * A[i, 2] + 1)      # farther from every tree than half that tree's height
b0 = bare(A); say('crown m2', len(P) // 4, 'without a tree near: %.1f %%' % (100 * b0.mean()))
g = np.zeros(H.shape, bool); g[yy[b0], xx[b0]] = 1; g = nd.binary_opening(g, np.ones((3, 3))); sm = nd.gaussian_filter(np.where(crown, H, 0), 1.4); pk = (nd.maximum_filter(sm, size=9) == sm) & g; pz, px = np.nonzero(pk); o = np.argsort(-sm[pz, px])
stand = ~keep & (wall > 1.6); dd, (jz, jx) = nd.distance_transform_edt(~stand, return_indices=True); post = np.array([p[:2] for p in st['posts']] + [s['p'][0][:2] for s in json.load(open('public/city/dressing.json', encoding='utf8')) if s['kind'] not in ('bed', 'greens', 'cover') and s['p']], float); PK = cKDTree(post); TR = cKDTree(A[:, :2]); new = []; why = dict(near_tree=0, no_room=0, thing=0, edge=0)
for k in o:
    a, b = pz[k], px[k]; w = H[max(0, a - 2):a + 3, max(0, b - 2):b + 3]; h = float(w.max())
    if dd[a, b] * .5 > min(3., .2 * h + .5): why['no_room'] += 1; continue
    a, b = jz[a, b], jx[a, b]; x, z = b * .5 + X0 + .25, a * .5 + Z0 + .25; r = float(np.clip(.27 * h, 1.3, 6.)); r = min(r, max(1., float(wall[a, b]) + .3))
    if not (J['bounds']['x0'] - 40 < x < J['bounds']['x1'] + 40 and Z0 + 5 < z < 921): why['edge'] += 1; continue
    d, i = TR.query((x, z))
    if d < max(3., .45 * (r + A[i, 3])) or any(math.hypot(x - n[0], z - n[2]) < max(3., .5 * (r + n[5])) for n in new): why['near_tree'] += 1; continue
    if PK.query((x, z))[0] < .9: why['thing'] += 1; continue
    tone, nd_ = furnish.tone(x, z, r); shp = 2 if nd_ and h > 5 and h / (2 * r) > 1.15 else 1 if h / (2 * r) > 1.75 else 0
    G = st['g']; u, v = (x - X0) / 2 - .5, (z - Z0) / 2 - .5; i0, j0 = int(u), int(v); p, q = u - i0, v - j0; y = float((G[j0, i0] * (1 - p) + G[j0, i0 + 1] * p) * (1 - q) + (G[j0 + 1, i0] * (1 - p) + G[j0 + 1, i0 + 1] * p) * q) + .15
    new.append([x, y, z, shp, h, r, tone, (x * 12.9898 + z * 78.233) % 6.283])
# what of the bare crown each one stands for: less than 12 m2 is a branch or a shrub beside a tree the game has; the crown gets the size of its share
n = np.array(new).reshape(-1, 8); B_ = P[b0]; d, i = cKDTree(n[:, [0, 2]]).query(B_); ok = d < 1.6 + .33 * n[i, 4]; area = np.bincount(i[ok], minlength=len(n)) * .25; n[:, 5] = np.minimum(n[:, 5], np.clip(np.sqrt(area / math.pi) * 1.15, 1., 8.)); say('peaks', len(n), 'with less than 12 m2', int((area < 12).sum())); n = n[(area >= 24) & (n[:, 4] < 25)]; m = len(n); n = np.array(thin.clean(n.tolist(), st['B'], [False] * len(n), say)).reshape(-1, 8); n = np.array(thin.wires(n.tolist(), st['B'], [False] * len(n), say)).reshape(-1, 8); n = n[~((n[:, 0] < -1400) & (np.abs(n[:, 2] - 889) < 5))]; say('wires and poles left out', m - len(n)); new = n.tolist(); say('new trees', len(n), 'left out', why); np.save('shots/tmp/trees_new.npy', n)
if len(n): say('height', np.percentile(n[:, 4], [5, 50, 95]).round(1), 'shapes', np.bincount(n[:, 3].astype(int))); say('crown without a tree near after: %.1f %%' % (100 * bare(np.vstack([A, n[:, [0, 2, 4, 5]]])).mean()))
if DRY or not len(n): sys.exit()
q8 = np.round(np.stack([(n[:, 0] + 2200) * 10, n[:, 1] * 100, (n[:, 2] + 1000) * 28, n[:, 4] * 100, n[:, 5] * 1000, n[:, 6] * 1000, n[:, 7] * 1000, n[:, 3]], 0)).clip(0, 65535).astype('<u2')
for d in OUT:
    q = np.concatenate([trees(d), q8], 1); q = q[:, np.lexsort((q[0], (q[2] / 28 - 1000) // 64))]; open(d + 'treesat.bin.gz', 'wb').write(gzip.compress(np.diff(q, axis=1, prepend=np.uint16(0)).astype('<u2').tobytes(), 9, mtime=0))
    J = json.load(open(d + 'city.json', encoding='utf8')); b = gzip.open(d + 'city.bin').read(); at, cnt = J['bin']['posts']; po = np.frombuffer(b, '<f4', cnt, at); own = J['own']; R = np.array([.0187, .0187, .0145]); add = np.array([[t[0], t[2], min(.45, max(.06, R[int(t[3])] * t[4]))] for t in new if t[4] > 3.4], '<f4').ravel()
    SE = np.concatenate([po[:own[2]], add, po[own[2]:]]).astype('<f4'); out = b''; s = {}                 # the last posts stop the player's car alone: they stay last
    for k, (a, c) in J['bin'].items():
        size = 4 if k in ('posts', 'ringOff', 'ringXZ') else {'wear': 2, 'height': 2, 'sdf': 1, 'surf': 1}[k]; raw = SE.tobytes() if k == 'posts' else b[a:a + c * size]; out += b'\0' * (-len(out) % 4); s[k] = [len(out), int(SE.size) if k == 'posts' else c]; out += raw
    J.update(bin=s, own=[own[0], own[1], own[2] + len(add), own[3] + len(add)]); open(d + 'city.bin', 'wb').write(gzip.compress(out, 9, mtime=0)); json.dump(J, open(d + 'city.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); say('written', d, 'trees', q.shape[1], 'posts', SE.size // 3)
