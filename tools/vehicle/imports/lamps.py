"""Outlines of the separate light pieces of an imported car, for the lamp art: python tools/vehicle/imports/lamps.py <id> [corners=6] [least area cm2=2]
Car frame, right half (|x|), metres; every connected piece of the lamp classes: triangles, box, convex hull of its front (or rear) view."""
import sys, os, json, gzip, numpy as np; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import ConvexHull
H = os.path.dirname(os.path.abspath(__file__)); D = f'{H}/out/{sys.argv[1]}'; K = int(sys.argv[2]) if len(sys.argv) > 2 else 6; LEAST = float(sys.argv[3]) * 1e-4 if len(sys.argv) > 3 else 2e-4
J = json.load(open(D + '/car.json')); F = json.load(open(D + '/info.json', encoding='utf-8')); B = gzip.open(D + '/mesh.binz').read(); wb = F['wheelbase']
def hull(q, n):
    h = q[ConvexHull(q).vertices]
    while len(h) > n: a = [abs(np.cross(h[i] - h[i - 1], h[(i + 1) % len(h)] - h[i - 1])) for i in range(len(h))]; h = np.delete(h, int(np.argmin(a)), 0)
    return h
np.cross = lambda a, b: a[0] * b[1] - a[1] * b[0]
rows = []
for r in J['renderers']:
    m = J['materials'][r['mats'][0]]
    if m['cls'] not in ('lamp', 'reflector', 'drl', 'taillamp', 'lens', 'amberlens', 'taillens'): continue
    e = J['meshes'][r['mesh']]; P = np.frombuffer(B, '<f4', e['vc'] * 3, e['off']).reshape(-1, 3) * [1, 1, -1]; s = e['subs'][0]; I = np.frombuffer(B, '<i4', s[1], s[0]).reshape(-1, 3); w = np.unique(np.round(P, 4), axis=0, return_inverse=True)[1].ravel(); n, l = connected_components(coo_matrix((np.ones(len(I) * 2), (np.r_[w[I[:, 0]], w[I[:, 1]]], np.r_[w[I[:, 1]], w[I[:, 2]]])), shape=(w.max() + 1,) * 2), False); l = l[w[I[:, 0]]]; o = np.argsort(l, kind='stable'); st = np.r_[0, np.cumsum(np.bincount(l))]
    for k in range(n):
        q = P[I[o[st[k]:st[k + 1]]]].reshape(-1, 3); lo, hi = q.min(0), q.max(0); mid = (lo + hi) / 2
        if hi[0] < .01 or abs(mid[2]) < wb / 2 or (hi - lo)[:2].min() < 1e-3: continue
        q[:, 0] = np.maximum(q[:, 0], 0)
        try: full = ConvexHull(q[:, :2]); h = hull(q[:, :2], K)
        except Exception: continue
        if full.volume >= LEAST: rows.append(('front' if mid[2] < 0 else 'rear', m['cls'], m['name'].split('_', 2)[2], m['src'], st[k + 1] - st[k], full.volume, lo, hi, h))
for r in sorted(rows, key=lambda r: (r[0], r[1], -r[5])): print(r[0], r[1].ljust(9), (r[2] + ' <' + r[3][-28:] + '>').ljust(46), f'{r[4]:5d} tris {r[5] * 1e4:6.1f} cm2', 'x', r[6][0].round(3), r[7][0].round(3), 'y', r[6][1].round(3), r[7][1].round(3), 'z', r[6][2].round(3), r[7][2].round(3), '[' + ', '.join(f'[{a:.3f}, {b:.3f}]' for a, b in r[8]) + ']')
print(len(rows), 'pieces')
