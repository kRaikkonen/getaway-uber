# Trees and thin things. To the crown finder a power line, a timber pole, the arm of a lamp or a pole sign is as good a treetop as any. In the lidar
# (heights every half metre) they are thin: a piece no wider than 1.9 m that falls away to the ground at its rim. Such a "tree" goes. If something
# wide stands under it (a crown under the wires, looked for in the heights below 9 m with the wires' own cells filled from
# beside them), the tree stays and gets that crown's height. Surveyed trees (OSM) never go, but a wire's height does.
#   clean(trees, B, sure, say) -> kept rows; row: x y z shape height radius hue turn
import math
import numpy as np
from scipy.ndimage import binary_dilation, binary_opening, grey_opening, label
from shapely.geometry import Point
from shapely.strtree import STRtree
from layout import F

N = 9                                                          # half the window, cells of half a metre
def disc(n): v = np.arange(n) - n // 2; return v[:, None] ** 2 + v[None] ** 2 <= (n / 2) ** 2 + .3
DISC, DISK, SMALL = disc(5), disc(7), np.ones((4, 4), bool)                                   # 2.5 m across: what this does not fit into is thin; 3.5 m: not even a bundle of six wires holds it
_o = np.arange(-3, 4); NEAR = (_o[:, None] ** 2 + _o[None] ** 2) <= 9.5          # 1.5 m round the trunk

def widths(m):
    q = np.argwhere(m) * .5; e = np.linalg.eigvalsh(np.cov((q - q.mean(0)).T) + np.eye(2) * .0208) if len(q) > 2 else np.array([.0208, .0208]); return np.sqrt(e * 12)

def look(h, o, O, x, z):
    """(thin?, the height of what is wide there, do wires or the edge of something long cross?, nothing but that?); None at the edge of the map"""
    a, b = int((z - F['z0']) * 2), int((x - F['x0']) * 2); s = slice(a - N, a + N + 1), slice(b - N, b + N + 1); w, q = h[s], o[s]
    if a < N or b < N or w.shape != (2 * N + 1, 2 * N + 1): return None
    W = O[s]; k = slice(N - 3, N + 4); c = np.where(NEAR, w[k, k], 0); top = float(np.sort(c.ravel())[-3]); wide = float(np.where(NEAR, q[k, k], 0).max())
    if top < 4.5: return False, wide, False, False
    wide2 = float(np.where(NEAR, W[k, k], 0).max())
    L, _ = label(w - W > 3.); ids = set(np.unique(np.where(NEAR, L[k, k], 0))) - {0}; ws = widths(np.isin(L, list(ids))) if ids else (0, 0); wire = bool(ids) and ws[1] > 9. and ws[0] < 3.6; bare = wire and ws[1] > 13. and wide2 < 3.
    i = np.unravel_index(np.argmax(c), c.shape); L, _ = label(w >= .62 * top); m = L == L[i[0] + N - 3, i[1] + N - 3]; area = m.sum() * .25; w0, w1 = widths(m)
    p = np.pad(m, 1); rim = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m; fall = float((w[rim] < .45 * top).mean()) if rim.any() else 0.
    if top >= 12 and wide < .4 * top: return True, wide2, wire, bare                      # nothing 2.5 m wide at 40 % of its height
    if top >= 9: return (area <= 7 and fall >= .8) or (w0 <= 1.9 and w1 >= max(2.4, 1.8 * w0) and fall >= .4 and area <= 9), wide2 if wire else wide, wire, bare
    return w0 <= 1.7 and w1 >= max(2.6, 2.2 * w0) and fall >= .7 and area <= 7, wide2 if wire else wide, wire, bare      # below 9 m a narrow shrub is easily wronged: stricter

def under(h, x, z):
    """The height of a small crown under wires, 0 if there is none: at least 2 m wide."""
    a, b = int((z - F['z0']) * 2), int((x - F['x0']) * 2); w = h[a - 7:a + 8, b - 7:b + 8]
    if a < 7 or b < 7 or w.shape != (15, 15): return 0.
    ok = w < 9; l = np.where(ok, w, 0.)
    for i, j in np.argwhere(~ok): k = slice(max(0, i - 2), i + 3), slice(max(0, j - 2), j + 3); l[i, j] = np.percentile(w[k][ok[k]], 40) if ok[k].sum() >= 6 else 0.      # what stands beside the wire, not the wire
    m = NEAR & (grey_opening(l, footprint=SMALL)[4:11, 4:11] >= 1.9); v = l[4:11, 4:11][m]
    if (m & ok[4:11, 4:11]).sum() < 5: return 0.
    return float(np.percentile(v, 85)) if len(v) >= 6 and np.percentile(v, 85) >= 2.4 else 0.

def clean(trees, B, sure, say=print, log=None):
    import shape
    h = np.asarray(shape.heights()[1], np.float32); o = grey_opening(h, footprint=DISC); O = grey_opening(h, footprint=DISK); G = STRtree([b['g'] for b in B]); out = []; gone = low = 0
    for t, s in zip(trees, sure):
        r = look(h, o, O, t[0], t[2]) if t[4] >= 4 else None
        if r is None or not (r[0] or r[2]) or t[4] < r[1] + (3 if r[2] else 2): out.append(t); continue
        wide = r[1] if G.query_nearest(Point(t[0], t[2]), return_distance=True)[1][0] > .6 else 0.      # right at a house what is wide is its roof
        small = under(h, t[0], t[2]) if wide < 3 and G.query_nearest(Point(t[0], t[2]), return_distance=True)[1][0] > 1.2 else 0.
        if wide >= 3 or s or small:
            t = list(t); H = max(wide, 4.5 if s else small or 3.); 
            if log is not None: log.append((t[0], t[2], t[4], H))
            t[5] = float(min(t[5], max(1.1, .42 * H))); t[4] = float(H); low += 1; out.append(t)
        elif r[0] or r[3]: gone += 1; log is not None and log.append((t[0], t[2], t[4], 0.))
        else: out.append(t)
    say('trees that were wires, poles, lamps or signs', gone, 'crowns under wires brought down', low, 'left', len(out)); return out

def edges(trees, B, sure, say=print, log=None):
    """Trees that got the height of the roof they stand beside: outside the wall (1.6 m; wherever the lidar has a smooth roof as
    high as the tree, too: some towers stand metres off their outline) and within 3 m of the trunk nothing reaches half that height.
    It comes down to what stands there; one the crown finder made up goes, if nothing does."""
    import shape, shapely, geo
    RO = np.load(geo.C + 'plane_r.npy', mmap_mode='r'); h = np.asarray(shape.heights()[1], np.float32); W = [b['g'].buffer(1.6, join_style='mitre') for b in B]; G = STRtree(W); g = np.arange(-6, 7); zz, xx = np.meshgrid(g, g, indexing='ij'); m = xx ** 2 + zz ** 2 <= 38; out = []; gone = low = 0
    for t, s in zip(trees, sure):
        a, b = int((t[2] - F['z0']) * 2), int((t[0] - F['x0']) * 2); near = G.query(Point(t[0], t[2]).buffer(5.), predicate='intersects') if t[4] >= 9 else []
        if not len(near) or a < 11 or b < 11 or a + 11 > h.shape[0] or b + 11 > h.shape[1]: out.append(t); continue
        w = h[a - 10:a + 11, b - 10:b + 11]; roof = (np.asarray(RO[a - 10:a + 11, b - 10:b + 11]) < .1) & (w > .72 * t[4])     # smooth and as high as the tree, or higher (the crown finder looks no higher than 36 m: a tower's wall comes out as a poplar of 36 m)
        if t[4] < 20: roof = binary_dilation(roof, iterations=3)[4:17, 4:17] if roof.sum() >= 20 else np.zeros((13, 13), bool)
        else:                                                                          # a tower: all that hangs together with a smooth roof within 9 m and is over half as high as the tree is its wall
            q = np.s_[max(0, a - 18):a + 19, max(0, b - 18):b + 19]; w = h[q]; lab, _ = label(w > .5 * t[4], np.ones((3, 3))); sm = binary_opening((np.asarray(RO[q]) < .1) & (w > .72 * t[4]), np.ones((5, 5))); n_ = np.bincount(lab[sm], minlength=lab.max() + 1); n_[0] = 0
            roof = binary_dilation((n_ >= 160)[lab], iterations=2); i, j = min(a, 18), min(b, 18); roof = roof[i - 6:i + 7, j - 6:j + 7]
        if not roof[4:9, 4:9].any() and min(W[k].distance(Point(t[0], t[2])) for k in near) >= 1.9: out.append(t); continue
        c = h[a - 6:a + 7, b - 6:b + 7][m][~shapely.contains_xy(shapely.unary_union([W[k] for k in near]), t[0] + xx[m] * .5, t[2] + zz[m] * .5) & ~roof[m]]
        if len(c) < 20 and t[4] > 20 and roof[m].mean() > .6: c = np.zeros(20)
        if len(c) < 20 or (top := float(np.percentile(c, 90))) >= .45 * t[4]: out.append(t); continue
        if log is not None: log.append((t[0], t[2], t[4], max(top, 4.5) if s else top if top >= 3.5 else 0.))
        if not s and top < 3.5: gone += 1; continue
        t = list(t); t[4] = max(top, 4.5 if s else 3.5); t[5] = float(min(t[5], max(1.3, .42 * t[4]))); low += 1; out.append(t)
    say('trees with the height of the roof beside them: out', gone, 'brought down to what stands there', low, 'left', len(out)); return out

# the high lines of the city: name, runs along (0 = x, 1 = z), from, to, where it stands across (points along it), half its width. Found by a search for straight speckled bands in the lidar.
LINES = [('200 South', 0, -1050, -95, [(0, -75.)], 3.2), ('900 South', 0, -2125, 645, [(-2110, 891.2), (-235, 890.4), (0, 889.8), (150, 888.2), (515, 887.2)], 3.),
         ('300 East', 1, -60, 955, [(0, -1065.3)], 1.9), ('850 East', 1, -555, -100, [(0, 624.8)], 1.6), ('1000 East', 1, -245, 955, [(0, 866.)], 2.2)]

def wires(trees, B, sure, say=print, log=None):
    """Under a band of wires the crown finder takes the wires for trees (200 South 9 to 12 m, 900 South up to 21 m high). What stands there shows at both sides of the band:
    a tree with a crown there gets that height, one without goes; the surveyed ones stay and only come down."""
    import shape, shapely
    h = np.asarray(shape.heights()[1], np.float32); W = [b['g'].buffer(.8, join_style='mitre') for b in B]; G = STRtree(W); k = np.arange(-20, 21); zz, xx = np.meshgrid(k, k, indexing='ij'); out = []; count = {}
    for t, s in zip(trees, sure):
        hit = None
        for n, ax, lo, hi, pts, half in LINES:
            u, v = (t[0], t[2]) if ax == 0 else (t[2], t[0]); c0 = float(np.interp(u, [p[0] for p in pts], [p[1] for p in pts]))
            if lo < u < hi and abs(v - c0) < half + .5: hit = n, ax, c0, half; break
        a, b = int((t[2] - F['z0']) * 2), int((t[0] - F['x0']) * 2)
        if not hit or t[4] < 5 or a < 20 or b < 20 or a + 21 > h.shape[0] or b + 21 > h.shape[1]: out.append(t); continue
        n, ax, c0, half = hit; q = count.setdefault(n, [0, 0, 0]); q[2] += 1; X, Z = t[0] + xx * .5, t[2] + zz * .5; U, V = (X - t[0], Z - c0) if ax == 0 else (Z - t[2], X - c0); v = (t[2] if ax == 0 else t[0]) - c0
        ok = (np.abs(V) > half) & (np.abs(V) < half + 4.8) & (np.hypot(U, (V - v) * .6) < 3.6)
        for j in G.query(Point(t[0], t[2]).buffer(10)): ok &= ~shapely.contains_xy(W[j], X, Z)
        c = h[a - 20:a + 21, b - 20:b + 21][ok]; c = c[c > 2.8]; was = t[4]
        if len(c) >= 14:
            H = max(3.6, float(np.percentile(c, 85))); t = list(t)
            if H < was - .8: q[1] += 1; t[4] = H
            t[5] = float(np.clip(min(t[5], max(1.3, .45 * t[4])) if H >= was - .8 else max(t[5], (len(c) / 4 / 1.6) ** .5), 1.2, max(1.3, .45 * t[4])))
            if not s and any(math.hypot(t[0] - o[0], t[2] - o[2]) < 3. and o[4] > 3 for o in out[-400:]): q[0] += 1; t[4] = 0.
        elif s: t = list(t); t[4] = min(t[4], 4.); t[5] = min(t[5], 1.5); q[1] += 1
        else: q[0] += 1; t = list(t); t[4] = 0.
        if log is not None: log.append((t[0], t[2], was, t[4]))
        if t[4] > 0: out.append(t)
    say('trees that were wires (out, brought down, looked at)', count, 'left', len(out)); return out
