# Wooden utility poles and their lines as the lidar sees them: something thin and tall (a cross on top: the cross-arm, a dotted line: the wires).
# Two poles belong together when thin things hang over the way between them; a row counts when at least three such poles stand in line. A pole that
# a tree hides is put back where the gap is about twice the usual one.
import numpy as np, math, collections
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import shapely, shape
from shapely.geometry import LineString
from shapely.strtree import STRtree
from layout import F, W1, H1

def seen(st):
    """Thin tall cells of the surface (x, z, height), and the places where enough of them stand together to be a pole's head: x, z, height, cells, share of crowns and roofs round about."""
    h = np.asarray(shape.heights()[1]); op = ndi.grey_opening(h, footprint=np.ones((3, 3))); q = np.argwhere((h > 6.) & (h < 42) & (op < .4 * h)); C = np.stack([F['x0'] + (q[:, 1] + .5) / 2, F['z0'] + (q[:, 0] + .5) / 2, h[q[:, 0], q[:, 1]]], 1)
    near = lambda G, r: np.isin(np.arange(len(C)), STRtree(shapely.points(C[:, :2])).query(G, predicate='dwithin', distance=r)[1]) if len(G) else np.zeros(len(C), bool)
    C = C[~near([b['g'] for b in st['B']], .7) & ~near([LineString(r) for r in st['osm']['rails']], 8.)]
    full = ndi.uniform_filter((op > 3.).astype(np.float32), 13); at = lambda M, x, z: M[np.clip((z - F['z0']) * 2, 0, M.shape[0] - 1).astype(int), np.clip((x - F['x0']) * 2, 0, M.shape[1] - 1).astype(int)]
    T = cKDTree(C[:, :2]); n = np.array([len(v) for v in T.query_ball_point(C[:, :2], 1.3)]); out = []; used = np.zeros(len(C), bool); fu = at(full, C[:, 0], C[:, 1])
    for i in np.lexsort((-C[:, 2], -n)):
        if n[i] < 4 or used[i]: continue
        j = T.query_ball_point(C[i, :2], 2.2); used[j] = True; k = [m for m in j if C[m, 2] > C[i, 2] - 2.5]; out.append((*C[k, :2].mean(0), C[k, 2].max(), n[i], fu[i]))
    M = np.zeros((H1 * 2, W1 * 2), bool); M[((C[:, 1] - F['z0']) * 2).astype(int), ((C[:, 0] - F['x0']) * 2).astype(int)] = True
    return np.array(out), ndi.binary_dilation(M, iterations=1), op > 3., at

def rows(st, other, say):
    """other: lamps and signals (x, z). [([(x, z, height, seen)], share of the wire seen)]: each row a line of poles."""
    P, thin, crown, at = seen(st); d, _ = cKDTree(np.array(other)).query(P[:, :2]); P = P[(d > 2.) & (P[:, 2] > 7.) & (P[:, 2] < 40) & (P[:, 4] < .55)]; K = cKDTree(P[:, :2]); E = K.query_pairs(92, output_type='ndarray'); A, B_ = P[E[:, 0], :2], P[E[:, 1], :2]; L = np.hypot(*(B_ - A).T); k = L > 17; E, A, B_, L = E[k], A[k], B_[k], L[k]
    s = np.linspace(0, 1, 121)[None, :]; W = np.zeros(len(E)); N = np.zeros(len(E))
    for i in range(0, len(E), 20000):
        a, b, l = A[i:i + 20000], B_[i:i + 20000], L[i:i + 20000, None]; x, z = a[:, :1] + (b - a)[:, :1] * s, a[:, 1:] + (b - a)[:, 1:] * s; free = (s * l > 3) & ((1 - s) * l > 3) & ~at(crown, x, z); N[i:i + 20000] = (free * l / 121).sum(1); W[i:i + 20000] = (free & at(thin, x, z)).sum(1) / np.maximum(free.sum(1), 1)
    ok = (W > .3) & (N > 10); E, L, W = E[ok], L[ok], W[ok]; nb = collections.defaultdict(list)
    for (i, j), l, w in zip(E.tolist(), L, W): nb[i].append((j, l, w)); nb[j].append((i, l, w))
    used = set(); out = []
    def walk(row, W_):
        while True:
            a = P[row[-1], :2]; u = a - P[row[-2], :2]; u = u / np.hypot(*u); c = [(l - 30 * w, j, w) for j, l, w in nb[row[-1]] if j not in used and j not in row and (P[j, :2] - a) @ u > .996 * l]
            if not c: return
            _, j, w = min(c); row.append(j); W_.append(w)
    for m in np.argsort(-W * np.minimum(L, 50)):
        i, j = E[m].tolist()
        if i in used or j in used: continue
        r, q = [i, j], [float(W[m])]; walk(r, q); r.reverse(); walk(r, q); a = P[r, :2]; run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a, axis=0).T))]); n = P[r, 3]; hh = P[r, 2]
        # among what hangs there the poles: the thickest and highest heads, 27 to 64 m apart
        low = np.array([np.median(hh[max(0, k - 3):k + 4]) for k in range(len(r))]); v = np.minimum(n, 12) - 5.5 + np.clip(hh - low, -2, 2); best = v.copy(); prev = -np.ones(len(r), int)
        for k in range(len(r)):
            for t in range(k):
                g = run[k] - run[t]
                if 27 < g < 92 and best[t] + v[k] - max(0, g - 55) * .08 > best[k]: best[k] = best[t] + v[k] - max(0, g - 55) * .08; prev[k] = t
        k = int(np.argmax(best)); R = []
        while k >= 0: R.append(r[k]); k = prev[k]
        used |= set(r)
        if len(R) >= 3: out.append((R, float(np.mean(q))))
    # a street has one such line on a side: of two lines a few metres apart the better one
    keep = []; G = []
    for r, w in sorted(out, key=lambda o: -len(o[0]) * o[1]):
        l = LineString(P[r, :2])
        if any(l.intersection(g.buffer(6)).length > .4 * min(l.length, g.length) for g in G): continue
        G.append(l); keep.append((r, w))
    res = []
    for r, w in keep:
        gap = [math.dist(P[a, :2], P[b, :2]) for a, b in zip(r[:-1], r[1:])]; R = []
        for k, m in enumerate(r):
            R.append((P[m, 0], P[m, 1], P[m, 2], 1))
            if k + 1 < len(r) and gap[k] > 58: q = (P[m, :2] + P[r[k + 1], :2]) / 2; R.append((q[0], q[1], (P[m, 2] + P[r[k + 1], 2]) / 2, 0))
        res.append((R, w))
    say('utility poles: heads seen', len(P), 'spans', len(E), 'in rows', sum(len(r) for r, _ in res), 'rows', len(res), 'put back', sum(1 for r, _ in res for q in r if not q[3])); return res
