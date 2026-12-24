"""Green and brown blots inside car parks: the ground's classes come from the photo, and where a parked car, a tree's or a building's shadow
lay on the tar they came out as lawn or soil. In the finished public/city/ground.bin those triangles become tar again, their joints too.
A blot stays where the map draws green, where a tree stands in it, or where the lidar has low plants on it. Run after every bake.
/d/rally/geo/.venv python -X utf8 tools/city/lot_ground.py"""
import gzip, sys, json, pickle, collections, numpy as np
sys.path.insert(0, 'tools/city')
from layout import F
from shapely import STRtree, points, polygons, box
from shapely.ops import unary_union
C = 'tools/city/.cache_east/'; f = 'public/city/ground.bin'; g = json.load(open('public/city/scene.json', encoding='utf8'))['ground']; b = np.frombuffer(gzip.open(f).read(), np.uint8).copy()
n, m = g['n'], g['tri'] * 3; o = 0
def planes(k, w):
    global o
    q = b[o:o + k * w].reshape(w, k).astype(np.int64); o += k * w; v = sum(q[j] << (8 * j) for j in range(w)); return (v >> 1) ^ -(v & 1)
dx, dz, di = planes(n, 4), planes(n, 4), planes(m, 4); o += g['roads'][0] * g['roads'][1] * 16; o += n * 6; mo = o; mat = b[mo:mo + n * 4].reshape(n, 4); o += n * 4
X, Z = np.cumsum(dx) * .01, np.cumsum(dz) * .01; h = -1; idx = np.empty(m, np.int64)
for i, a in enumerate(di.tolist()): q = h + 1 - a; h = max(h, q); idx[i] = q
T = idx.reshape(-1, 3); K = mat[T[:, 0]]; sel = np.where((K[:, 0] == 5) & ((K[:, 1] == 3) | (K[:, 1] == 4)))[0]; cx, cz = X[T[sel]].mean(1), Z[T[sel]].mean(1); area = np.abs((X[T[sel, 1]] - X[T[sel, 0]]) * (Z[T[sel, 2]] - Z[T[sel, 0]]) - (X[T[sel, 2]] - X[T[sel, 0]]) * (Z[T[sel, 1]] - Z[T[sel, 0]])) / 2
st = pickle.load(open(C + 'state.pkl', 'rb')); U = st['U']; flat = lambda v: [q for w in (v if isinstance(v, (list, tuple)) else [v]) for q in getattr(w, 'geoms', [w]) if q.geom_type == 'Polygon']
park = [p for p in flat(unary_union(st['parking_osm'])) if p.area > 150]; P = points(np.c_[cx, cz]); 
bays = pickle.load(open(C + 'lots_bays.pkl', 'rb')); bays = [q for q in (bays[0] if isinstance(bays, tuple) else bays) if hasattr(q, 'buffer')]; more = unary_union([q.buffer(3.6, join_style='mitre') for q in bays]).buffer(3.).buffer(-3.); park = flat(unary_union(park + flat(more))); print(len(bays), 'bays')      # bays the map has no car park for, and their aisles
inp = np.zeros(len(sel), bool); inp[STRtree(park).query(P, predicate='intersects')[0]] = True
grn = np.zeros(len(sel), bool); grn[STRtree([q for k in ('grass', 'plants', 'turf') for q in flat(U[k])]).query(P, predicate='intersects')[0]] = True
# blots: triangles of one class that share corners
sub = np.where(inp & ~grn)[0]; key = {}; par = list(range(len(sub)))
def find(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i, s in enumerate(sub):
    for v in T[sel[s]]:
        k = (int(round(X[v] * 100)), int(round(Z[v] * 100))); j = key.setdefault(k, i); par[find(i)] = find(j)
G = collections.defaultdict(list); [G[find(i)].append(s) for i, s in enumerate(sub)]
lid = np.load(C + 'h_h.npy', mmap_mode='r'); trees = STRtree(points([(t[0], t[1]) for t in json.load(open('public/city/scene.json', encoding='utf8')).get('trees', [])] or [(9e9, 9e9)])); fix = []; kept = 0
D = np.load(C + 'delit.npy', mmap_mode='r'); SH = np.load(C + 'shadow.npy', mmap_mode='r'); print('shadow', SH.shape, SH.dtype); lawn = 0; BT = STRtree(bays); onbay = np.zeros(len(sel), bool); onbay[BT.query(P, predicate='intersects')[0]] = True; near = np.zeros(len(sel), bool); near[BT.query(P, predicate='dwithin', distance=7.)[0]] = True
for q in G.values():
    q = np.array(q); A = area[q].sum(); j, i = ((cz[q] - F['z0']) * 2).astype(int), ((cx[q] - F['x0']) * 2).astype(int); H = np.asarray(lid[j, i]); plants = np.average((H > .25) & (H < 2.), weights=area[q] + 1e-6)
    v, sh = np.asarray(D[j // 2, i // 2]), np.asarray(SH[j // 2, i // 2]) > .5; lit = ~sh; gr = (v[:, 1] > v[:, 0] * 1.03) & (v[:, 1] > v[:, 2] * 1.2)
    w = area[q] + 1e-6; bay = np.average(onbay[q], weights=w); shade = np.average(sh & (H < 2.7), weights=w)
    if lit.any() and gr[lit].mean() > .35 and lit.mean() > .12 and bay < .6: kept += A; lawn += A; continue      # green where the sun reaches it: a lawn
    if plants > .35 or A > 400 or not (bay > .45 or shade > .7 and np.average(near[q], weights=w) > .8): kept += A; continue
    fix += q.tolist()
fix = np.array(fix); tri = T[sel[fix]]; print(len(G), 'blots in', len(park), 'car parks; tar again', round(area[fix].sum()), 'm2, kept', round(kept), 'm2, of it sunlit lawn', round(lawn)); np.save('shots/tmp/lotfix.npy', np.c_[cx[fix], cz[fix], area[fix]])
pts = np.c_[X[tri.ravel()], Z[tri.ravel()]]; mat = mat.copy(); mat[np.unique(tri), 1] = 2; b[mo:mo + n * 4] = mat.ravel()
# the joints round them
nr, np_ = g['rib']; o = (o + 3) & ~3; at = np.frombuffer(b[o:o + nr * 8].tobytes(), np.int32).reshape(nr, 2); o += nr * 8
def half():
    global o
    q = b[o:o + np_].astype(np.int64) | (b[o + np_:o + 2 * np_].astype(np.int64) << 8); o += np_ * 2; return (q >> 1) ^ -(q & 1)
rx, rz = half(), half(); cnt = np.frombuffer(b[o:o + nr * 2].tobytes(), np.uint16); o += nr * 2; io = o; info = b[io:io + nr * 4].reshape(nr, 4).copy()
from scipy.spatial import cKDTree
tr = cKDTree(np.unique(pts.round(2), axis=0)); k = 0; done = 0
for r in range(nr):
    c = int(cnt[r])
    if info[r, 0] == 2 and (info[r, 1] in (3, 4) or info[r, 2] in (3, 4)):
        L = np.c_[at[r, 0] + np.cumsum(rx[k:k + c]), at[r, 1] + np.cumsum(rz[k:k + c])] * .01
        if (tr.query(L)[0] < .06).mean() > .7:
            for w in (1, 2):
                if info[r, w] in (3, 4): info[r, w] = 2
            done += 1
    k += c
b[io:io + nr * 4] = info.ravel(); print(done, 'joints'); open(f, 'wb').write(gzip.compress(b.tobytes(), 9, mtime=0))
