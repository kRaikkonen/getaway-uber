# The ground is drawn in cells of 16 m: right where it is even, but beside a step (a deck, a bank, a ramp) the drawn surface lay up to some metres
# above or below the ground on which things stand and cars drive. There the cells are halved until the two agree.
import numpy as np, collections
from shapely.geometry import Polygon
import layout as Y
from layout import F, W1, H1, geoms

class Tree:
    def __init__(s, st, say=print, tol=.4, cell=16, least=1):
        """tol: how far the drawn ground may lie off, m; a square metre here or there does not count (few)."""
        g = st['g']; s.cell = cell; s.least = least; s.x0 = int(F['x0'] // cell) * cell; s.z0 = int(F['z0'] // cell) * cell; nx, nz = -(-(int(F['x1']) - s.x0) // cell) * cell, -(-(int(F['z1']) - s.z0) // cell) * cell
        X, Z = np.meshgrid(s.x0 + np.arange(nx) + .5, s.z0 + np.arange(nz) + .5); H = Y.bil(g, X.ravel(), Z.ravel()).reshape(X.shape); V = Y.bil(g, *[a.ravel() for a in np.meshgrid(s.x0 + np.arange(nx + 1.), s.z0 + np.arange(nz + 1.))]).reshape(nz + 1, nx + 1)
        off = np.zeros((nz, nx), bool); i, j = int(F['x0']) - s.x0, int(F['z0']) - s.z0; off[:j] = off[:, :i] = True; off[j + H1:] = off[:, i + W1:] = True
        off[j:j + H1, i:i + W1] |= (np.asarray(st['sdf'])[:H1, :W1] > .5) | (np.asarray(Y.raster([q for b in st['B'] for q in geoms(b['g'].buffer(-.8))], 1))[:H1, :W1] > 0); s.split = {}; w = cell; n = collections.Counter()
        while w > least:                                                        # corners as Mesh.poly cuts a whole cell: from (x1, z0) to (x0, z1)
            u, v = (np.arange(nx) % w + .5) / w, ((np.arange(nz) % w + .5) / w)[:, None]; k0, k1 = np.arange(nx) // w * w, np.arange(nz) // w * w; f = lambda a, b: V[np.ix_(k1 + b * w, k0 + a * w)]; a, b, c, d = f(0, 0), f(1, 0), f(1, 1), f(0, 1)
            e = np.abs(np.where(u + v > 1, c + (d - c) * (1 - u) + (b - c) * (1 - v), a + (b - a) * u + (d - a) * v) - H); e[off] = 0; e = (e > tol).reshape(nz // w, w, nx // w, w).sum((1, 3)) > min(3, w * w / 8); s.split[w] = e; n[w] = int(e.sum()); w //= 2
        for w in sorted(s.split)[:-1]:                                          # a small cell is only there if the larger one is cut
            s.split[2 * w] |= s.split[w].reshape(nz // w // 2, 2, nx // w // 2, 2).any((1, 3))
        s.memo = {}; say('  finer ground, cells cut', {w: int(e.sum()) for w, e in s.split.items()})
    def cut(s, x, z, w):
        e = s.split.get(w); i, j = int(x - s.x0) // w, int(z - s.z0) // w; return e is not None and 0 <= j < e.shape[0] and 0 <= i < e.shape[1] and bool(e[j, i])
    def leaves(s, i, j):
        if (i, j) not in s.memo:
            out = []
            def go(x, z, w):
                if s.cut(x, z, w): h = w // 2; [go(x + a, z + b, h) for b in (0, h) for a in (0, h)]
                else: out.append((x, z, w))
            go(i * s.cell, j * s.cell, s.cell); s.memo[i, j] = out
        return s.memo[i, j]
    def size(s, x, z):
        w = s.cell
        while w > s.least and s.cut(x, z, w): w //= 2
        return w
    def beside(s, x, z, w):
        """Corners of smaller neighbours on this cell's sides: [(axis that is fixed, its value, [points along the other])]."""
        out = []
        for k, c, at in ((0, x, lambda t: (x - .5, t)), (0, x + w, lambda t: (x + w + .5, t)), (1, z, lambda t: (t, z - .5)), (1, z + w, lambda t: (t, z + w + .5))):
            t = (z if k == 0 else x); end = t + w; p = []
            while t < end:
                q = s.size(*[np.floor(v) for v in at(t + .25)]); q = min(q, w); t = (t // q + 1) * q
                if t < end: p.append(float(t))
            if p: out.append((k, float(c), p))
        return out
    @staticmethod
    def stitch(q, more):
        def ring(r):
            c = list(r.coords); out = [c[0]]
            for a, b in zip(c[:-1], c[1:]):
                for k, v, ts in more:
                    if abs(a[k] - v) < 1e-6 and abs(b[k] - v) < 1e-6:
                        lo, hi = sorted((a[1 - k], b[1 - k])); t = [t for t in ts if lo + 1e-4 < t < hi - 1e-4]
                        out += [(v, t_) if k == 0 else (t_, v) for t_ in (t if a[1 - k] < b[1 - k] else t[::-1])]; break
                out.append(b)
            return out
        p = Polygon(ring(q.exterior), [ring(r) for r in q.interiors]); return p if p.is_valid else q
    def along(s, a, b):
        """Where the line from a to b crosses the sides of small cells: shares of its length."""
        L = float(np.hypot(*(b - a))); out = set()
        if L < 1e-6: return out
        for t in np.arange(0, L, .5):
            p = a + (b - a) * min(1., (t + .25) / L); w = s.size(np.floor(p[0]), np.floor(p[1]))
            if w == s.cell: continue
            for k in (0, 1):
                if abs(b[k] - a[k]) > 1e-6:
                    for v in (np.floor(p[k] / w) * w, np.floor(p[k] / w) * w + w):
                        u = (v - a[k]) / (b[k] - a[k])
                        if 0 < u < 1: out.add(float(u))
        return out
