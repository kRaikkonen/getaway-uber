# Trees and walls. The lidar sees balconies, bays and eaves outside a building's outline as something rough and high, and the crown finder took
# many of them for trees: as tall as the building, in its face. Those go. The crowns of the trees that do stand near a wall end at the wall.
#   clean(trees, B, sure, say) -> kept rows; row: x y z shape height radius hue turn; sure: surveyed one by one (OSM), never dropped
#   python treewalls.py   does it to the published city from the kept state (until the next bake calls clean itself)
import numpy as np, math
from shapely.geometry import Point
from shapely.ops import nearest_points
from shapely.strtree import STRtree
import geo
from layout import F
EDGE = .25                                                      # leaves may touch a wall, no more

def clean(trees, B, sure, say=print):
    D = np.load(geo.C + 'delit.npy', mmap_mode='r'); G = [b['g'] for b in B]; H = np.array([max(b.get('h80') or 0, b.get('H') or 0) for b in B]); T = STRtree(G); out = []; gone = cut = moved = 0
    HH = np.load(geo.C + 'h_h.npy', mmap_mode='r'); RO = np.load(geo.C + 'plane_r.npy', mmap_mode='r'); roofs = 0
    def roof(x, z, h):                                           # m2 of smooth surface as high as the tree close by: that is a roof, whatever the map's outline says
        i, j = int((x - F['x0']) * 2), int((z - F['z0']) * 2); w = slice(max(0, j - 8), j + 9), slice(max(0, i - 8), i + 9); q = np.asarray(HH[w]); return float(((np.asarray(RO[w]) < .1) & (q > .72 * h) & (q < 1.15 * h)).sum()) * .25
    def leafy(x, z):                                             # how strongly coloured the photo is there: walls and pavements are grey
        i, j = int(x - F['x0']), int(z - F['z0']); q = np.asarray(D[max(0, j - 1):j + 2, max(0, i - 1):i + 2]).reshape(-1, 3)
        if not len(q): return 1.
        m = np.median(q, 0); return float((m.max() - m.min()) / (m.max() + 1e-6))
    for t, s in zip(trees, sure):
        t = list(t); x, z, h, r = t[0], t[2], t[4], t[5]; p = Point(x, z); near = []
        if not s and h > 5 and roof(x, z, h) > 14: roofs += 1; continue
        for j in T.query(p.buffer(max(r, 2.2) + .5)):
            if H[j] >= 3: near.append((-G[j].boundary.distance(p) if G[j].contains(p) else G[j].distance(p), j))
        if not near: out.append(t); continue
        d, j = min(near); rel = h / H[j]
        if d < 2.2 and not s and H[j] > 15 and h > 15: gone += 1; continue      # no tree that tall grows out of the foot of a tower
        if d < 2.2 and H[j] > 4.5 and .7 < rel < 1.3:
            c = leafy(x, z)
            if not s and c < (.45 if .8 < rel < 1.08 else .3): gone += 1; continue
            if s and h > 8 and c < .3: h = t[4] = 4.5; r = t[5] = 1.3   # a real tree, but the wall's height
        if d < 1.1:                                             # a trunk in the wall's shadow: a step away from it
            a = nearest_points(G[j].boundary, p)[0]; v = np.array([x - a.x, z - a.y]) * (1 if d > 0 else -1); n = np.hypot(*v)
            if n < .05: gone += 1; continue
            q = np.array([a.x, a.y]) + v / n * 1.1; p2 = Point(*q)
            if all(G[k].distance(p2) > 1. for k in T.query(p2.buffer(1.1)) if H[k] >= 3): x, z = t[0], t[2] = float(q[0]), float(q[1]); p = p2; moved += 1; d = 1.1
            elif not s: gone += 1; continue
        w = min([G[k].distance(p) for k in T.query(p.buffer(r + .5)) if H[k] >= 3] or [99.]) + EDGE
        if w < r: r = t[5] = max(.9, w); t[4] = min(h, 9 * r); t[3] = 1 if t[3] == 0 and t[4] / (2 * r) > 1.75 else t[3]; cut += 1
        out.append(t)
    say('trees that were roofs beyond the outline', roofs, 'balconies or eaves', gone, 'crowns ended at a wall', cut, 'trunks moved off a wall', moved, 'left', len(out)); return out

if __name__ == '__main__':
    import pickle, gzip; from scipy.spatial import cKDTree; from area import TREE, PUB
    st = pickle.load(open(geo.C + 'state.pkl', 'rb')); TR = st['furn']['trees']; S = np.array([geo.spot(e) for e in geo.elements('slc') if e.get('tags', {}).get('natural') == 'tree' and e['type'] == 'node'])
    T = np.array(clean(TR, st['B'], cKDTree(S).query(np.array(TR)[:, [0, 2]])[0] < 2.6))
    q8 = np.round(np.stack([(T[:, 0] + 2200) * TREE, T[:, 1] * 100, (T[:, 2] + 1000) * 28, T[:, 4] * 100, T[:, 5] * 1000, T[:, 6] * 1000, T[:, 7] * 1000, T[:, 3]], 0)[:, np.lexsort((T[:, 0], T[:, 2] // 64))]).clip(0, 65535).astype('<u2')
    open(PUB + 'treesat.bin.gz', 'wb').write(gzip.compress(np.diff(q8, axis=1, prepend=0).astype('<u2').tobytes(), 9, mtime=0))
