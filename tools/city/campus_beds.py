"""The planted beds the ground's mesh paved over. A bed counts when the map's surveyors drew it AND the aerial photo shows planting (or a
tree's crown over it): it gets soil and a low stone edge along its surveyed outline (rows 'bed' of dressing), and keeps its plants. Plants
that stand on real paving and in no such bed go. Input: shots/tmp/plantcls.npy (which ground each plant stands on), the last bake's state.
/d/rally/geo/.venv python -X utf8 tools/city/campus_beds.py"""
import sys, json, pickle, numpy as np
sys.path.insert(0, 'tools/city')
from layout import F
from shapely.geometry import Point, Polygon
from shapely import STRtree, points
C = 'tools/city/.cache_east/'; cov = np.load(C + 'cover.npy', mmap_mode='r'); h = np.load(C + 'h_h.npy', mmap_mode='r'); D = np.load(C + 'delit.npy', mmap_mode='r')
A = np.load('shots/tmp/plantcls.npy'); P = A[:, :2] / 10; hard = np.isin(A[:, 4], (1, 2, 6)); wet = A[:, 4] == 5; st = pickle.load(open(C + 'state.pkl', 'rb'))
pl = st['U']['plants']; pl = [q for g in (pl if isinstance(pl, (list, tuple)) else [pl]) for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']; tr = STRtree(pl); a, b = tr.query(points(P), predicate='intersects')
i, j = (P[:, 0] - F['x0']).astype(int), (P[:, 1] - F['z0']).astype(int); soft = np.isin(np.asarray(cov)[j, i], (2, 3)); d = np.asarray(D)[j, i]; green = (d[:, 1] > d[:, 0] * .97) & (d[:, 1] > d[:, 2] * 1.12); tall = np.asarray(h)[j * 2, i * 2] > 2.7
keep = ~hard & ~wet; rows = []; area = 0
for k in np.unique(b):
    q = a[b == k]; n = hard[q].sum()
    if n < 5 or n < len(q) * .5: continue
    see = (soft | green | tall)[q].mean(); ok = see >= .5; g = pl[k].buffer(-.12).simplify(.12)
    print('bed' if ok else 'paved', len(q), 'plants', round(pl[k].area), 'm2, planting seen on', round(float(see), 2), 'at', round(pl[k].centroid.x), round(pl[k].centroid.y), 'holes', len(pl[k].interiors))
    if not ok or g.is_empty: continue
    keep[q] = True; area += g.area
    for r in getattr(g, 'geoms', [g]):
        if r.area > 1.5: rows.append(dict(kind='bed', p=[[round(x, 2), round(z, 2)] for x, z in list(r.exterior.coords)[:-1]], edge='stone', edge_h=.13, plants='none'))
print(len(rows), 'beds', round(area), 'm2; plants kept', keep.sum(), 'of', len(A), '; from hard ground gone', int((hard & ~keep).sum()))
good = {(int(x), int(z)) for x, z in A[keep][:, :2]}; known = {(int(x), int(z)) for x, z in A[:, :2]}
def filt(rs):
    for r in rs:
        if r['kind'] == 'greens': s = np.array(r['s']).reshape(-1, 4); r['s'] = s[[(int(x), int(z)) in good for x, z in s[:, :2]]].ravel().tolist()
    return rs
json.dump(filt(json.load(open('shots/tmp/dress_head.json', encoding='utf8'))) + rows, open('public/city/dressing.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
json.dump(filt(json.load(open('shots/tmp/greens_head.json', encoding='utf8'))) + rows, open('tools/city/street_facts/greens_campus.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
