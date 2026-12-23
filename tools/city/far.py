# The land beyond the baked rectangle: rings from its edge out to the Wasatch crest with the real heights, the satellite photo and
# the slopes resampled to the same (direction, ring) map, so that texels lie where they are seen; and plain houses and trees in the
# neighbouring blocks no survey reaches (outskirts.json, buildings.bin).
import numpy as np, math, json, gzip
from PIL import Image
from scipy import ndimage as ndi
import layout as Y
from layout import F
from area import EAST, TREE
Image.MAX_IMAGE_PIXELS = None
CX, CZ = ((F['x0'] + F['x1']) / 2 if EAST else 60.), -90.
OFF = np.array([-3, 0, 14, 34, 62, 100, 150, 215, 300, 410, 550, 720, 930, 1190, 1500, 1870, 2300, 2800, 3350, 3950, 4600, 5300, 6050, 6850, 7700, 8600, 9550, 10550, 11600, 12750, 14000, 15400, 17000, 18800, 20800, 23000.])
M = 448
def angles(n):
    """More of them towards the mountains (north by east to south): compass angle by share."""
    a = np.linspace(-180, 180, 3601); w = .32 + 1. * np.exp(-((a - 78) / 62.) ** 4) + .35 * np.exp(-((a - 78) / 95.) ** 4); c = np.cumsum(w); c = (c - c[0]) / (c[-1] - c[0]); return np.radians(np.interp(np.linspace(0, 1, n), c, a))
def edge(th):
    dx, dz = np.sin(th), -np.cos(th); tx = np.where(dx > 0, (F['x1'] - CX) / np.maximum(dx, 1e-9), (F['x0'] - CX) / np.minimum(dx, -1e-9)); tz = np.where(dz > 0, (F['z1'] - CZ) / np.maximum(dz, 1e-9), (F['z0'] - CZ) / np.minimum(dz, -1e-9)); return np.minimum(tx, tz)

def land(st):
    """Heights over y = 0 anywhere: the city's own ground at its edge, then the open country's."""
    H = Y.far_height(); base = st['base']; g = st['g']; Hs = ndi.gaussian_filter(H, 1.6)
    def height(x, z):
        ox = np.maximum(np.maximum(F['x0'] - x, x - F['x1']), 0); oz = np.maximum(np.maximum(F['z0'] - z, z - F['z1']), 0); o = np.hypot(ox, oz); k = np.clip(o / 120, 0, 1); k = k * k * (3 - 2 * k)
        a = Y.bil(g, np.clip(x, F['x0'] + 1, F['x1'] - 1), np.clip(z, F['z0'] + 1, F['z1'] - 1)); b = np.where(o < 1500, Y.far_sample(Hs, x, z), Y.far_sample(H, x, z)) - base; return a * (1 - k) + b * k
    return H, height

def outskirts(st):
    """No survey reaches here: plain houses and halls in the city's own grid, up to 600 m out. Invented, and recorded as such. Returns boxes and trees."""
    H, height = land(st); rng = np.random.default_rng(14); out = []; trees = []
    def outside(x, z, m): return x < F['x0'] - m or x > F['x1'] + m or z < F['z0'] - m or z > F['z1'] + m
    for ix in range(-24, 42):
        for iz in range(-16, 16):
            bx, bz = -2024 + ix * 121., -835 + iz * 121.
            ox, oz = max(F['x0'] - bx - 121, bx - F['x1'], 0), max(F['z0'] - bz - 121, bz - F['z1'], 0); D = math.hypot(ox, oz)
            if D > 620 or (EAST and bx > 2050): continue
            slope = abs(float(height(np.array([bx + 110.]), np.array([bz + 50.]))[0] - height(np.array([bx]), np.array([bz + 50.]))[0])) / 110; east = bx > 1500
            if slope > .16 or (east and bz < 500 and rng.random() < .82): continue
            down = bx < -1700; per = 5 if not down else 2
            for row in (0, 1):
                for k in range(per):
                    cx = bx + 14 + (k + .5) * (93 / per); cz = bz + (26 if row == 0 else 90)
                    if not outside(cx, cz, 9) or rng.random() < (.12 + D / 1300): continue
                    if down: hl, hw, h, ty = 19 + rng.uniform(-4, 3), 17 + rng.uniform(-3, 5), float(rng.choice([5, 8, 8, 12, 16, 24], p=[.32, .26, .16, .13, .08, .05])), 'commercial'
                    else: cx += rng.uniform(-1, 1); cz += rng.uniform(-3, 3); hl, hw, h, ty = rng.uniform(4.2, 6.6), rng.uniform(5, 8), float(rng.choice([3.4, 3.8, 5.8, 6.3])), 'house'
                    ys = height(np.array([cx - hl, cx + hl, cx]), np.array([cz - hw, cz + hw, cz])); out.append((cx, cz, hl, hw, float(ys.min()) - .4, float(ys[2]) + h, ty, float(ys[2])))
                    for _ in range(2):
                        a, b = cx + rng.uniform(-11, 11), cz + (-17 if row == 0 else 17) * rng.uniform(.6, 1.25)
                        if outside(a, b, 3) and rng.random() < .85: trees.append([a, b])
    if EAST:                                                     # round the campus the map goes on: real houses at their places, as plain boxes of the same size
        import geo
        L = geo.big('dsm') - geo.big('dem')
        for e in geo.elements('buildings'):
            if e['type'] == 'node' or not e.get('tags', {}).get('building'): continue
            x, z = geo.spot(e)
            if x < 2150 or not outside(x, z, 0): continue
            a = geo.area(e)
            if a is None or a.area < 40: continue
            x0, z0, x1, z1 = a.bounds
            if x1 > F['x0'] and x0 < F['x1'] and z1 > F['z0'] - 1 and z0 < F['z1'] + 1: continue        # it reaches into the surveyed field and is there already
            k = math.sqrt(a.area / ((x1 - x0) * (z1 - z0))); hl, hw = (x1 - x0) / 2 * k, (z1 - z0) / 2 * k; c = a.representative_point(); E_, N_ = geo.utm(np.array([c.x]), np.array([c.y])); r, q = int((4514000 - N_[0]) * 2), int((E_[0] - 424000) * 2)
            t = L[r - 3:r + 4, q - 3:q + 4] if 3 < r < 3996 and 3 < q < 13996 else np.zeros(0); h = float(np.nanmedian(t)) if t.size and np.nanmedian(t) > 2.5 else 6. if a.area < 400 else 10.
            ys = height(np.array([x - hl, x + hl, x]), np.array([z - hw, z + hw, z])); ty = 'house' if a.area < 380 and h < 10 else 'commercial'; out.append((x, z, hl, hw, float(ys.min()) - .4, float(ys[2]) + h, ty, float(ys[2])))
    return out, np.array(trees), height

def neighbours(st, say):
    import houses, facts
    M_ = st['meshes'][0]; rows = st['rows']; new = []; rng = np.random.default_rng(15); boxes, _, _ = outskirts(st)
    for n, (cx, cz, hl, hw, y0, y1, ty, yg) in enumerate(boxes):
        r = dict(facts.TYPES[ty]); c = np.array(r['col']) * rng.uniform(.75, 1.1); r.update(col=tuple(c), H=y1 - yg, y0=yg + 1., b=-1 - n, type=ty, gf=0); k = len(rows); rows.append(r); new.append(r)
        q = [np.array(p) for p in ((cx - hl, cz - hw), (cx + hl, cz - hw), (cx + hl, cz + hw), (cx - hl, cz + hw))]; rc = (.13, .12, .115) if ty == 'house' else (.4, .39, .37)
        for i in range(4): a, b = q[i], q[(i + 1) % 4]; m = (a + b) / 2 - (cx, cz); M_.wall(a, b, y0 - 1, y0 - 1, y1, y1, 0, math.dist(a, b), houses.WALL, k, m / np.hypot(*m), y1, y0 - 1)
        P = [(p[0], y1, p[1]) for p in q]
        if ty == 'house':                                                             # a hipped roof
            o = min(hl, hw); up = o * .5; ax = hl >= hw; e = [(cx - (hl - o) * ax, y1 + up, cz - (hw - o) * (not ax)), (cx + (hl - o) * ax, y1 + up, cz + (hw - o) * (not ax))]
            for t in ([(P[0], P[1], e[1]), (P[0], e[1], e[0]), (P[1], P[2], e[1]), (P[2], P[3], e[0]), (P[2], e[0], e[1]), (P[3], P[0], e[0])] if ax else [(P[1], P[2], e[1]), (P[1], e[1], e[0]), (P[2], P[3], e[1]), (P[3], P[0], e[0]), (P[3], e[0], e[1]), (P[0], P[1], e[0])]): M_.tri(list(t), houses.SLATE, k, rc)
        else: M_.tri([P[0], P[1], P[2]], houses.ROOF, k, rc); M_.tri([P[0], P[2], P[3]], houses.ROOF, k, rc)
    houses.finish_rows(new, None, 12); say('invented neighbours beyond the survey', len(new))

def run(st, OUT, say):
    H, height = land(st)
    th = angles(M + 1); R = edge(th)[None] + OFF[:, None]; X = CX + np.sin(th)[None] * R; Z = CZ - np.cos(th)[None] * R; y = height(X.ravel(), Z.ravel()).reshape(X.shape) - .12; y[0] -= .5
    rows = len(OFF); v = np.stack([X, y, Z], -1).astype('<f4'); open(OUT + 'far.bin', 'wb').write(gzip.compress(v.tobytes(), 9, mtime=0))
    # the two maps
    W, Q = 4096, 1024; t = angles(W + 1); t = (t[:-1] + t[1:]) / 2; s = (np.arange(Q) + .5) / Q * (rows - 1); o = np.interp(s, np.arange(rows), OFF); r = edge(t)[None] + o[:, None]; x = CX + np.sin(t)[None] * r; z = CZ - np.cos(t)[None] * r
    sat = Image.open(Y.FAR + 'far_sat.jpg').convert('RGB'); n = sat.size[0]; S = np.asarray(sat); e, nn = Y.to_utm(x.ravel(), z.ravel()); u = (e - 441344 + 20480) / 40960 * n - .5; w = (1 - (nn - 4520960 + 20480) / 40960) * n - .5
    foot = np.clip(np.hypot(np.gradient(x, axis=1), np.gradient(z, axis=1)) / 2.5, 1, 8).ravel(); col = np.zeros((W * Q, 3), np.float32); wt = 0
    for dx, dz in ((-.33, -.33), (.33, -.33), (-.33, .33), (.33, .33), (0, 0)):
        a = np.clip((w + dz * foot), 0, n - 1).astype(np.int32); b = np.clip((u + dx * foot), 0, n - 1).astype(np.int32); c = S[a, b].astype(np.float32) / 255; col += np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); wt += 1
    col /= wt; lum = col @ np.array([.2126, .7152, .0722]); m = lum.mean(); say('photo mean', col.mean(0).round(3))
    c = lum[:, None] + (col - lum[:, None]) * 1.05; green = np.clip((c[:, 1] - np.maximum(c[:, 0], c[:, 2])) / (lum + 1e-3) * 6, 0, 1)[:, None]; rust = np.array([1.35, .92, .45]) * lum[:, None]
    hx = x.ravel(); k = np.sin(hx / 410) * np.sin(z.ravel() / 370) * .5 + .5; c = c * (1 - green * (.35 + .4 * k[:, None])) + rust * green * (.35 + .4 * k[:, None]); c = (.105 * np.clip(c / m, 0, None) ** 1.45); srgb = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
    Image.fromarray((srgb.reshape(Q, W, 3).clip(0, 1) * 255 + .5).astype(np.uint8)).save(OUT + 'tex/far.jpg', quality=86)
    d = 12.; X2, Z2 = x[::2, ::2].ravel(), z[::2, ::2].ravel(); f = lambda a, b: Y.far_sample(H, a, b); gx = (f(X2 + d, Z2) - f(X2 - d, Z2)) / (2 * d); gz = (f(X2, Z2 + d) - f(X2, Z2 - d)) / (2 * d); l = 1 / np.sqrt(1 + gx * gx + gz * gz)
    wide = ndi.gaussian_filter(H, 14); occ = np.clip(.5 + (f(X2, Z2) - Y.far_sample(wide, X2, Z2)) / 90, 0, 1); N = np.stack([-gx * l * .5 + .5, -gz * l * .5 + .5, occ], -1).reshape(Q // 2, W // 2, 3); Image.fromarray((N * 255 + .5).astype(np.uint8)).save(OUT + 'tex/far_n.jpg', quality=90, subsampling=0)
    _, P, height = outskirts(st); rng = np.random.default_rng(16); hy = height(P[:, 0], P[:, 1]) - .1
    T = [[round(float(a), 1), round(float(h), 2), round(float(b), 1), 0, round(float(rng.uniform(5, 11)), 1), round(float(rng.uniform(2, 4)), 1), round(float(rng.uniform(.2, .8)), 2), round(float(rng.uniform(0, 6.28)), 2)] for (a, b), h in zip(P, hy)]
    json.dump(dict(trees=T, treeScale=TREE, far=dict(m=M + 1, rows=rows)), open(OUT + 'outskirts.json', 'w'), separators=(',', ':')); say('rings', v.shape, 'trees beyond the survey', len(T))
