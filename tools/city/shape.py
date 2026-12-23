# Every building as the lidar saw it: its footprint (OSM) divided into flat levels and sloped planes, regularised to its own
# directions. Hand-surveyed building:parts divide it first where they exist. Output: volumes = polygon + base + plane of the top.
import numpy as np, math, collections, os, pickle, time
import shapely
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import Polygon, MultiPolygon, Point, box, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from rasterio import features
from rasterio.transform import from_origin
import geo, layout as Y
from layout import F, geoms
P = .5                                                          # metres a cell

def planes():
    """For every cell the plane of the calmest 2.5 m window that holds it (so edges do not spoil it): z, dz/dx, dz/dz, residual."""
    p = geo.C + 'plane_%s.npy'
    if os.path.exists(p % 'r'): return [np.load(p % k, mmap_mode='r') for k in ('z', 'gx', 'gy', 'r')]
    S = np.asarray(geo.lidar('dsm')).astype(np.float64); S = S - 1290.; n = 5; k = np.arange(n) - 2.; one = np.ones(n) / n; q = (k * k).mean()
    c = lambda a, u, v: ndi.correlate1d(ndi.correlate1d(a, u, axis=1, mode='nearest'), v, axis=0, mode='nearest')
    m = c(S, one, one); mx = c(S, k / n, one) / q; my = c(S, one, k / n) / q; v = c(S * S, one, one) - m * m - (mx * mx + my * my) * q; v = np.sqrt(np.maximum(v, 0)).astype(np.float32); m, mx, my = (a.astype(np.float32) for a in (m, mx, my))
    best = np.full(S.shape, 1e9, np.float32); out = [np.zeros(S.shape, np.float32) for _ in range(3)]
    for dy in (0, -2, -1, 1, 2):
        for dx in (0, -2, -1, 1, 2):
            sh = lambda a: np.roll(a, (-dy, -dx), (0, 1)); r = sh(v) + .004 * (abs(dx) + abs(dy)); b = r < best; best[b] = r[b]; x, y = sh(mx), sh(my); z = sh(m) - x * dx - y * dy; out[0][b] = z[b]; out[1][b] = x[b]; out[2][b] = y[b]
    d = dict(z=out[0], gx=out[1] / P, gy=out[2] / P, r=best); [np.save(p % k, v) for k, v in d.items()]; return planes()

def heights():
    """Surface over 1290 m and its height over the ground."""
    p = geo.C + 'h_%s.npy'
    if not os.path.exists(p % 'h'): S = np.asarray(geo.lidar('dsm')); np.save(p % 'h', (S - np.asarray(geo.lidar('dem'))).astype(np.float32)); np.save(p % 's', (S - 1290.).astype(np.float32))
    return np.load(p % 's', mmap_mode='r'), np.load(p % 'h', mmap_mode='r')

class Survey:
    def __init__(s):
        s.z, s.gx, s.gy, s.r = planes(); s.dsm, s.h = heights()
    def cell(s, x, y): return np.clip(((np.asarray(x) - F['x0']) / P).astype(int), 0, geo.W5 - 1), np.clip(((np.asarray(y) - F['z0']) / P).astype(int), 0, geo.H5 - 1)

def direction(g):
    """The footprint's own direction (radians, within +-45 degrees), by the length of its sides."""
    c = np.asarray(g.exterior.coords); d = np.diff(c, axis=0); L = np.hypot(*d.T); a = np.arctan2(d[:, 1], d[:, 0]) * 4; v = (L * np.exp(1j * a)).sum(); return float(np.angle(v) / 4) if abs(v) > .15 * L.sum() else 0.

def segment(z, gx, gy, r, inside, sy=P):
    """Cells of one plane together. Returns labels (-1 where nothing is sure)."""
    H, W = z.shape; ok = inside & (r < .16); idx = np.arange(H * W).reshape(H, W); I, J = [], []
    for (a, b, dx, dy) in ((np.s_[:, :-1], np.s_[:, 1:], P, 0), (np.s_[:-1, :], np.s_[1:, :], 0, P)):
        e = ok[a] & ok[b]; za = z[a] + gx[a] * dx + gy[a] * dy; zb = z[b] - gx[b] * dx - gy[b] * dy; e &= (np.abs(za - z[b]) < .16) & (np.abs(zb - z[a]) < .16) & (np.hypot(gx[a] - gx[b], gy[a] - gy[b]) < .13); I.append(idx[a][e]); J.append(idx[b][e])
    I, J = np.concatenate(I), np.concatenate(J); _, l = connected_components(coo_matrix((np.ones(len(I)), (I, J)), (H * W, H * W)), directed=False); l = l.reshape(H, W); l[~ok] = -1; return l

def fit(z, X, Y_, m, robust=2):
    x, y, v = X[m], Y_[m], z[m]
    if len(v) < 6: return np.array([np.median(v) if len(v) else 0., 0, 0])
    A = np.stack([np.ones(len(v)), x, y], 1); w = np.ones(len(v))
    for _ in range(robust + 1): p = np.linalg.lstsq(A * w[:, None], v * w, rcond=None)[0]; e = np.abs(A @ p - v); w = 1 / (1 + (e / .15) ** 2)
    return p

def unit(sv, g, flat=False, min_area=7., raw=False):
    """Divides one footprint polygon. Returns volumes [(polygon, [c, a, b] with z = c + a x + b y, parapet)], roof boxes, statistics."""
    th = direction(g); cx, cy = g.centroid.x, g.centroid.y
    if abs(th) < .012: th = 0.
    L = affinity.rotate(affinity.translate(g, -cx, -cy), -th, origin=(0, 0), use_radians=True); x0, y0, x1, y1 = L.bounds; x0 -= 2; y0 -= 2; x1 += 2; y1 += 2; W, H = int(math.ceil((x1 - x0) / P)), int(math.ceil((y1 - y0) / P)); X, Y_ = np.meshgrid(x0 + (np.arange(W) + .5) * P, y0 + (np.arange(H) + .5) * P)
    c, s = math.cos(th), math.sin(th); i, j = sv.cell(cx + X * c - Y_ * s, cy + X * s + Y_ * c); z, gx0, gy0, r, h, dsm = sv.z[j, i], sv.gx[j, i], sv.gy[j, i], sv.r[j, i], sv.h[j, i], sv.dsm[j, i]; gx, gy = gx0 * c + gy0 * s, -gx0 * s + gy0 * c
    inside = features.rasterize([L], (H, W), transform=from_origin(x0, y0, P, -P), all_touched=False, dtype=np.uint8) > 0
    n = int(inside.sum()); info = dict(cells=n, sure=0., void=0)
    if n < 12: return [], [], info
    low = inside & (h < 1.7); lab = segment(z, gx, gy, r, inside & ~low); ids, cnt = np.unique(lab[lab >= 0], return_counts=True); info['sure'] = float((lab >= 0).sum()) / n
    pl = {}; out = np.full((H, W), -1); k = 0; boxes = []; need = max(min_area / P / P, 0)
    big = [i_ for i_, q in sorted(zip(ids, cnt), key=lambda t: -t[1]) if q >= need]
    for l in big:
        m = lab == l; p = fit(z, X, Y_, m); e = np.abs(p[0] + p[1] * X[m] + p[2] * Y_[m] - z[m])
        if np.percentile(e, 90) > .45 and m.sum() > 160:                         # curved (a dome, a vault, a bowl): facets by direction and height
            a = np.arctan2(gy[m], gx[m]); sl = np.hypot(gx[m], gy[m]); zz = z[m]; q = np.where(sl < .08, 0, 1 + ((a + math.pi) / (2 * math.pi) * 12).astype(int) % 12) + 13 * np.clip(((zz - zz.min()) / max(1.2, np.ptp(zz) / 5)).astype(int), 0, 5)
            for u in np.unique(q):
                mm = np.zeros_like(m); mm[m] = q == u
                if mm.sum() >= 14: out[mm] = k; pl[k] = fit(z, X, Y_, mm); k += 1
            continue
        out[m] = k; pl[k] = p; k += 1
    # flat enough is flat; a slope runs along the building's own axes when it nearly does
    for q, p in pl.items():
        m = out == q; s_ = math.hypot(p[1], p[2])
        if s_ < .045 or flat: v = np.median(z[m]); pl[q] = np.array([v, 0., 0.])
        elif s_ < 4:
            a = math.atan2(p[2], p[1]); t = round(a / (math.pi / 2)) * math.pi / 2
            if abs(a - t) < .22: g1, g2 = math.cos(t) * s_, math.sin(t) * s_; pl[q] = np.array([np.median(z[m] - g1 * X[m] - g2 * Y_[m]), g1, g2])
    # planes that are the same after all
    if len(pl) > 1:
        fill = out.copy(); fm = fill < 0; fill = fill[tuple(ndi.distance_transform_edt(fm, return_distances=False, return_indices=True))] if fm.any() else fill
        near = ndi.distance_transform_edt(fm) * P if fm.any() else np.zeros(fill.shape); pairs = set()
        for u, v, w in ((fill[:, :-1], fill[:, 1:], near[:, 1:]), (fill[:-1], fill[1:], near[1:])): q = (u != v) & (w < 1.6); pairs.update(map(tuple, np.unique(np.stack([np.minimum(u[q], v[q]), np.maximum(u[q], v[q])], 1), axis=0).tolist()))
        smp = {}; size = {}
        for q in pl: yy, xx = np.nonzero(out == q); size[q] = len(yy); st = max(1, len(yy) // 60); smp[q] = (X[yy[::st], xx[::st]], Y_[yy[::st], xx[::st]])
        par = {q: q for q in pl}
        def root(q):
            while par[q] != q: q = par[q]
            return q
        ch = True
        while ch:
            ch = False
            for a, b in list(pairs):
                a, b = root(a), root(b)
                if a == b: continue
                if size[a] < size[b]: a, b = b, a
                pa, pb = pl[a], pl[b]; x, y = smp[b]; d = np.abs((pa[0] - pb[0]) + (pa[1] - pb[1]) * x + (pa[2] - pb[2]) * y)
                if np.percentile(d, 85) < (.35 if pa[1] == pa[2] == 0 and pb[1] == pb[2] == 0 else .28): par[b] = a; size[a] += size[b]; ch = True
        for q in list(pl):
            r_ = root(q)
            if r_ != q: out[out == q] = r_; del pl[q]
    # small things on the roof: machines, lift houses
    ids2 = [(l, q) for l, q in zip(ids, cnt) if q < need and q * P * P >= 1.6]
    if pl:
        ar = np.array([pl[q] for q in sorted(pl)]); ks = np.array(sorted(pl))
        for l, q in ids2:
            m = lab == l; yy, xx = np.nonzero(m); near = out[max(0, yy.min() - 5):yy.max() + 6, max(0, xx.min() - 5):xx.max() + 6]; near = near[near >= 0]
            if len(near) < 6: continue
            own = np.bincount(near).argmax(); p = pl[own]; up = float(np.median(z[m] - (p[0] + p[1] * X[m] + p[2] * Y_[m])))
            if .7 < up < 7: boxes.append((float(X[m].mean()), float(Y_[m].mean()), float(np.ptp(X[m]) + P) / 2, float(np.ptp(Y_[m]) + P) / 2, up, float(np.median(z[m]) - up)))
    # everything else: void where the ground shows, else the neighbouring plane that suits its height
    void = ndi.binary_opening(low, iterations=2); lv, nv = ndi.label(void)
    if nv: sz = ndi.sum(void, lv, np.arange(1, nv + 1)) * P * P; void = np.isin(lv, 1 + np.nonzero(sz > 12)[0])
    info['void'] = int(void.sum()); V = -2
    if not pl:
        if raw: return [], boxes, info
        m = inside & ~void & (h > 1.7)
        if m.sum() < 12: return [], boxes, info
        out[m] = 0; pl[0] = np.array([np.percentile(dsm[m], 40), 0, 0])                    # under trees: the lower part of what is seen
        info['blind'] = 1
    out[void] = V; todo = inside & (out == -1); ks = sorted(pl)
    if todo.any() and (len(ks) > 14 or z.size > 60000):
        i3 = ndi.distance_transform_edt(~((out >= 0)), return_distances=False, return_indices=True); w = out[tuple(i3)]; out[todo] = w[todo]
    elif todo.any():
        cost = np.full((len(ks),) + z.shape, 1e9, np.float32)
        for a, q in enumerate(ks): d = ndi.distance_transform_edt(out != q) * P; p = pl[q]; e = np.abs(p[0] + p[1] * X + p[2] * Y_ - dsm); cost[a] = d + np.minimum(e, 4) * .8 + (d > 12) * 50
        w = np.array(ks)[cost.argmin(0)]; out[todo] = w[todo]
    # calm the borders, carry them past the outline
    i2 = ndi.distance_transform_edt(~(inside & (out != -1)), return_distances=False, return_indices=True); out = out[tuple(i2)]; al = np.unique(out);
    if len(al) > 1:
        for size in (5, 5, 3):                                                   # the plane most of the neighbours belong to (one at a time: a convention centre has over a thousand)
            top = np.full(out.shape, -1., np.float32); win = np.zeros(out.shape, np.int32)
            for a, q in enumerate(al): f = ndi.uniform_filter((out == q).astype(np.float32), size, mode='nearest'); m = f > top; top[m] = f[m]; win[m] = a
            out = al[win]
        for q in list(al):                                                       # crumbs join their surroundings
            lq, nq = ndi.label(out == q)
            if not nq: continue
            sz = ndi.sum(out == q, lq, np.arange(1, nq + 1)) * P * P
            for u in np.nonzero(sz < 4.5)[0]:
                mm = lq == u + 1; ring = ndi.binary_dilation(mm, iterations=1) & ~mm; o = out[ring]
                if len(o): f = collections.Counter(o.tolist()).most_common(1)[0][0]; out[mm] = f
    polys = partition(out, x0, y0, H, W); vols = []
    back = lambda q: affinity.translate(affinity.rotate(q, th, origin=(0, 0), use_radians=True), cx, cy)
    for q, q_ in polys:
        if q == V: continue
        w = q_.intersection(L).buffer(0); p = pl[q]
        for o in geoms(w):
            if o.area < 1.2: continue
            ob = o.bounds; u0, v0, u1, v1 = max(0, int((ob[0] - x0) / P) - 1), max(0, int((ob[1] - y0) / P) - 1), min(W, int((ob[2] - x0) / P) + 2), min(H, int((ob[3] - y0) / P) + 2); sl = np.s_[v0:v1, u0:u1]; zc, dc = z[sl], dsm[sl]
            m = features.rasterize([o.buffer(-.1)] if o.area > 6 else [o], (v1 - v0, u1 - u0), transform=from_origin(x0 + u0 * P, y0 + v0 * P, P, -P), dtype=np.uint8) > 0; par = 0.
            if p[1] == p[2] == 0 and o.area > 25 and m.any():                   # a parapet: the outermost metre stands higher
                core = ndi.binary_erosion(m, iterations=4); rim = m & ~ndi.binary_erosion(m, iterations=2)
                if core.sum() > 20: e = np.percentile(dc[rim], 62) - np.median(dc[core]); par = float(e) if .25 < e < 3.2 else 0.; cc = core & (np.abs(zc - p[0]) < 1.2); pz = np.array([np.median(zc[cc]) if cc.any() else p[0], 0, 0])
                else: pz = p
            else: pz = p
            a, b = pz[1] * c - pz[2] * s, pz[1] * s + pz[2] * c; vols.append((back(o), np.array([pz[0] - a * cx - b * cy, a, b]), par))
    bx = [((cx + u * c - v * s), (cy + u * s + v * c), th, hu, hv, up, z0) for u, v, hu, hv, up, z0 in boxes]; return vols, bx, info

def partition(lab, x0, y0, H, W):
    """The label image as polygons that share their borders exactly, their sides straightened to the axes."""
    sh = collections.defaultdict(list)
    for g, v in features.shapes(lab.astype(np.int32), transform=from_origin(x0, y0, P, -P)): sh[int(v)].append(shapely.geometry.shape(g))
    if len(sh) == 1: k = next(iter(sh)); return [(k, box(x0 - 3, y0 - 3, x0 + W * P + 3, y0 + H * P + 3))]
    ks = list(sh); flat = [(k, g) for k in ks for g in sh[k]]; co = shapely.coverage_simplify(np.array([g for _, g in flat], dtype=object), 1.6, simplify_boundary=False)
    # vertices of nearly upright or nearly level sides get the side's common coordinate
    idx = {}; pts = []; E = set()
    def vid(c):
        k = (round(c[0], 3), round(c[1], 3))
        if k not in idx: idx[k] = len(pts); pts.append([c[0], c[1]])
        return idx[k]
    rings = []
    for g in co:
        rr = []
        for r in [g.exterior, *g.interiors]: v = [vid(c) for c in r.coords[:-1]]; rr.append(v); E.update((min(a, b), max(a, b)) for a, b in zip(v, v[1:] + v[:1]))
        rings.append(rr)
    pts = np.array(pts); par = [np.arange(len(pts)), np.arange(len(pts))]
    def find(p, a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b in E:
        d = np.abs(pts[a] - pts[b]); L = np.hypot(*d)
        if L < .9: continue
        for ax in (0, 1):
            if d[ax] < .28 * d[1 - ax] and d[ax] < 1.3: par[ax][find(par[ax], a)] = find(par[ax], b)
    new = pts.copy()
    for ax in (0, 1): rt = np.array([find(par[ax], a) for a in range(len(pts))]); s = np.bincount(rt, pts[:, ax], len(pts)); n = np.bincount(rt, minlength=len(pts)); new[:, ax] = s[rt] / n[rt]
    edge = (pts[:, 0] < x0 + .6) | (pts[:, 0] > x0 + W * P - .6) | (pts[:, 1] < y0 + .6) | (pts[:, 1] > y0 + H * P - .6); out = []
    # beyond the image the outer sides run on, so that the clip with the outline decides
    new[pts[:, 0] < x0 + .01, 0] = x0 - 3; new[pts[:, 0] > x0 + W * P - .01, 0] = x0 + W * P + 3; new[pts[:, 1] < y0 + .01, 1] = y0 - 3; new[pts[:, 1] > y0 + H * P - .01, 1] = y0 + H * P + 3
    for (k, _), rr in zip(flat, rings):
        q = Polygon(new[rr[0]], [new[r] for r in rr[1:] if len(r) > 2]) if len(rr[0]) > 2 else None
        if q is not None: out.append((k, q if q.is_valid else q.buffer(0)))
    return out

# ------------------------------------------------------------------ the whole city
def lvl(t, k):
    try: return float(str(t.get(k)).split(';')[0].replace('m', '').strip())
    except Exception: return None

def outlines(sv, say):
    """What stands: OSM's buildings that the lidar confirms, and what the lidar shows beside them."""
    B, parts = [], []; seen = set()
    for e in geo.elements('buildings'):
        t = e['tags']; g = geo.area(e); key = (e['type'], e['id'])
        if g is None or key in seen: continue
        seen.add(key); b = g.bounds
        if b[2] < F['x0'] + 3 or b[0] > F['x1'] - 3 or b[3] < F['z0'] + 3 or b[1] > F['z1'] - 3: continue
        if 'building' in t and t['building'] not in ('no', 'demolished', 'razed'): B.append(dict(id=key, t=t, g=g, src='osm'))
        elif 'building:part' in t and t['building:part'] != 'no': parts.append(dict(id=key, t=t, g=g))
    n0 = len(B); drop = []; keep = []
    for b in B:
        m, h, r = under(sv, b['g']); b['hmed'] = float(np.median(h)) if len(h) else 0.; b['h80'] = float(np.percentile(h, 80)) if len(h) else 0.
        (drop if len(h) < 8 or np.percentile(h, 75) < 1.6 else keep).append(b)
    say('OSM outlines', n0, 'standing', len(keep), 'gone or open', len(drop), collections.Counter(b['t']['building'] for b in drop).most_common(6)); B = keep
    # overlapping outlines: the smaller one is cut out of the larger
    T = STRtree([b['g'] for b in B]); order = sorted(range(len(B)), key=lambda i: B[i]['g'].area); g2 = [b['g'] for b in B]
    for i in order:
        for j in T.query(B[i]['g']):
            if j == i or B[j]['g'].area < B[i]['g'].area or (B[j]['g'].area == B[i]['g'].area and j < i): continue
            x = g2[j].intersection(g2[i])
            if x.area > .5: g2[j] = g2[j].difference(g2[i].buffer(.02))
    for b, g in zip(B, g2): gg = [q for q in geoms(g.buffer(0)) if q.area > 6]; b['g'] = MultiPolygon(gg) if len(gg) != 1 else gg[0]
    B = [b for b in B if not b['g'].is_empty]
    # the lidar's own: calm, high, outside every outline
    occ = features.rasterize([(b['g'].buffer(1.1), 1) for b in B], (geo.H5, geo.W5), transform=from_origin(F['x0'], F['z0'], P, -P), dtype=np.uint8) > 0
    calm = ndi.minimum_filter(sv.r, 3) < .09; m = calm & (sv.h > 2.4) & (sv.r < .2) & ~occ; m = ndi.binary_opening(m, np.ones((5, 5))); m = ndi.binary_closing(m, iterations=2) & ~occ; l, n = ndi.label(m); add = 0
    for k, sl in enumerate(ndi.find_objects(l)):
        q = l[sl] == k + 1; a = q.sum() * P * P
        if a < 24: continue
        hh = sv.h[sl][q]; rr = sv.r[sl][q]
        if np.median(rr) > .055: continue                                        # a hedge or a crown can be smooth, but not like this
        ps = [shapely.geometry.shape(g) for g, v in features.shapes(q.astype(np.uint8), mask=q, transform=from_origin(F['x0'] + sl[1].start * P, F['z0'] + sl[0].start * P, P, -P))]; g = max(ps, key=lambda p: p.area); g = regular(g)
        if g is None or g.area < 22: continue
        w = g.minimum_rotated_rectangle; c = np.asarray(w.exterior.coords); s1, s2 = np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))
        if min(s1, s2) < 3.4: continue                                           # a bus, a wall
        if not (F['x0'] + 4 < g.centroid.x < F['x1'] - 4): continue
        B.append(dict(id=('lidar', add), t={}, g=g, src='lidar', hmed=float(np.median(hh)), h80=float(np.percentile(hh, 80)))); add += 1
    say('added from the lidar', add); return B, parts, drop

def regular(g):
    """A raster outline squared to its own directions."""
    g = g.buffer(.6, join_style='mitre').buffer(-.6, join_style='mitre').simplify(.9)
    if g.geom_type != 'Polygon' or g.area < 10: return None
    r = g.minimum_rotated_rectangle
    if g.area > .86 * r.area: return r
    th = direction(g); q = affinity.rotate(g, -th, origin=(0, 0), use_radians=True); c = np.asarray(q.exterior.coords)[:-1]; n = len(c); par = [list(range(n)), list(range(n))]
    def find(p, a):
        while p[a] != a: a = p[a]
        return a
    for i in range(n):
        j = (i + 1) % n; d = np.abs(c[i] - c[j])
        for ax in (0, 1):
            if d[ax] < .35 * d[1 - ax]: par[ax][find(par[ax], i)] = find(par[ax], j)
    new = c.copy()
    for ax in (0, 1): rt = np.array([find(par[ax], a) for a in range(n)]); new[:, ax] = [c[rt == rt[a], ax].mean() for a in range(n)]
    q = Polygon(new).buffer(0); q = max(geoms(q), key=lambda p: p.area, default=None); return affinity.rotate(q, th, origin=(0, 0), use_radians=True) if q is not None else None

def under(sv, g):
    b = g.bounds; i0, j0 = max(0, int((b[0] - F['x0']) / P)), max(0, int((b[1] - F['z0']) / P)); i1, j1 = min(geo.W5, int((b[2] - F['x0']) / P) + 1), min(geo.H5, int((b[3] - F['z0']) / P) + 1)
    if i1 <= i0 or j1 <= j0: return (np.s_[0:1, 0:1], np.zeros((1, 1), bool)), np.zeros(0), np.zeros(0)
    m = features.rasterize([g], (j1 - j0, i1 - i0), transform=from_origin(F['x0'] + i0 * P, F['z0'] + j0 * P, P, -P), dtype=np.uint8) > 0; s = np.s_[j0:j1, i0:i1]; return (s, m), sv.h[s][m], sv.r[s][m]

_sv = None
def one(job):
    """One building: outline, its parts -> volumes."""
    global _sv
    if _sv is None: _sv = Survey()
    sv = _sv; b, mine = job; g = b['g']; vols, boxes, info = [], [], []
    if mine and unary_union([p['g'] for p in mine]).intersection(g).area > .45 * g.area:
        for p in mine:
            _, h, _ = under(sv, p['g']); p['h'] = float(np.percentile(h, 60)) if len(h) else 0.
            hh = lvl(p['t'], 'height'); lv = lvl(p['t'], 'building:levels'); p['top'] = hh if hh else (lv * 3.6 + (lvl(p['t'], 'roof:height') or 0) if lv else p['h'])
        mine.sort(key=lambda p: (-p['top'], p['g'].area)); done = Polygon()
        for p in mine:
            q = p['g'].intersection(g.buffer(.6)).difference(done); done = done.union(p['g'].buffer(.01))
            for w in geoms(q.buffer(-.12, join_style='mitre').buffer(.12, join_style='mitre')):
                if w.area < 2.5: continue
                sh = p['t'].get('roof:shape', ''); v, bx, i = unit(sv, w, flat=sh == 'flat', min_area=9. if sh == 'flat' else 6.); info.append(i); mn = lvl(p['t'], 'min_height'); ml = lvl(p['t'], 'building:min_level'); mn = mn if mn else ml * 3.6 if ml else 0.
                covered = any(o is not p and o['g'].intersection(w).area > .5 * w.area for o in mine if o['top'] < p['top'])
                vols += [dict(g=a, p=pl, par=pr, part=p, up=0. if covered or mn < 2 else mn) for a, pl, pr in v]; boxes += bx
        rest = g.difference(done)
    else: rest = g
    for w in geoms(rest.buffer(-.3, join_style='mitre').buffer(.3, join_style='mitre') if vols else rest):
        if w.area < (12 if vols else 3): continue
        v, bx, i = unit(sv, w); info.append(i); vols += [dict(g=a, p=pl, par=pr, part=None, up=0.) for a, pl, pr in v]; boxes += bx
    if not vols: return None
    n = sum(i['cells'] for i in info); b.update(vols=vols, boxes=boxes, sure=sum(i['cells'] * i['sure'] for i in info) / max(n, 1), blind=any(i.get('blind') for i in info), parts=len(mine)); return b

def run(say=print):
    from multiprocessing import Pool
    t0 = time.time(); sv = Survey(); B, parts, drop = outlines(sv, say); say('outlines', round(time.time() - t0)); T = STRtree([p['g'] for p in parts]); jobs = []
    for b in B: jobs.append((b, [parts[k] for k in T.query(b['g']) if parts[k]['g'].intersection(b['g']).area > .6 * parts[k]['g'].area]))
    order = np.argsort([-j[0]['g'].area for j in jobs])
    with Pool(8) as pool: out = [b for b in pool.imap_unordered(one, [jobs[i] for i in order], chunksize=4) if b]
    out.sort(key=lambda b: str(b['id'])); say('shaped', len(out), round(time.time() - t0)); say(check(sv, out, say)); pickle.dump(dict(B=out, drop=drop), open(geo.C + 'shapes.pkl', 'wb')); return out   # the pickle last: when it is there, model.npy is too

def check(sv, B, say):
    """The model's roofs against the lidar, cell by cell."""
    M = np.full((geo.H5, geo.W5), np.nan, np.float32); errs = []; per = []
    for b in B:
        be = []
        for v in b['vols']:
            (s, m), h, r = under(sv, v['g'])
            if not m.any(): continue
            y = F['z0'] + (np.arange(s[0].start, s[0].stop) + .5) * P; x = F['x0'] + (np.arange(s[1].start, s[1].stop) + .5) * P; t = v['p'][0] + v['p'][1] * x[None] + v['p'][2] * y[:, None]; e = (t - sv.dsm[s])[m]; tree = sv.r[s][m] > .3; be.append(np.stack([e, tree], 1)); M[s][m] = t[m]
        if be: be = np.concatenate(be); errs.append(be); b['err'] = float(np.median(np.abs(be[be[:, 1] == 0, 0]))) if (be[:, 1] == 0).any() else None
    e = np.concatenate(errs); a = np.abs(e[:, 0]); s = a[e[:, 1] == 0]; say('buildings', len(B), 'volumes', sum(len(b['vols']) for b in B), '| all roof cells: median', round(float(np.median(a)), 3), 'p95', round(float(np.percentile(a, 95)), 2), '| without trees over them: median', round(float(np.median(s)), 3), 'p95', round(float(np.percentile(s, 95)), 2), 'p90', round(float(np.percentile(s, 90)), 2)); np.save(geo.C + 'model.npy', M); return dict(median=float(np.median(s)), p95=float(np.percentile(s, 95)), median_all=float(np.median(a)), p95_all=float(np.percentile(a, 95)))
if __name__ == '__main__': run()
