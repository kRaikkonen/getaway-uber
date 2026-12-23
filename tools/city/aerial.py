# The aerial photo without its light: the sun of the flight is found from the shadows the lidar surface would cast, shadowed cells are
# lifted to the level of the lit ones, and what remains is colour (roofs, ground) and ground cover (grass, paving, asphalt, soil).
import numpy as np, math, os
from scipy import ndimage as ndi
from PIL import Image
from shapely.geometry import LineString
import geo, layout as Y, shape
from layout import F
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)

def cast(H, az, el, step=1., reach=320.):
    """Shadow of a height field (1 m cells) for a sun at compass heading az, elevation el: True in shadow."""
    dx, dz = math.sin(az), -math.cos(az); t = math.tan(el); S = np.zeros(H.shape, bool); s = 1.; h, w = H.shape
    while s < reach:
        i, j = int(round(dx * s)), int(round(dz * s)); a = np.s_[max(0, -j):h - max(0, j), max(0, -i):w - max(0, i)]; b = np.s_[max(0, j):h - max(0, -j), max(0, i):w - max(0, -i)]
        S[a] |= H[b] - np.float32(s * t - .6) > H[a] + np.float32(1.2); s += step if s < 40 else 2.5
    return S

def run(say=print):
    p = geo.C + 'delit.npy'
    if os.path.exists(p) and os.path.exists(geo.C + 'cover.npy'): return np.load(p, mmap_mode='r'), np.load(geo.C + 'cover.npy', mmap_mode='r')
    A = lin(np.asarray(geo.aerial()).reshape(geo.H5 // 2, 2, geo.W5 // 2, 2, 3).astype(np.float32).mean((1, 3)) / 255).astype(np.float32)        # 1 m, linear
    s, h = shape.heights(); H = np.asarray(s).reshape(geo.H5 // 2, 2, geo.W5 // 2, 2).max((1, 3)); hh = np.asarray(h).reshape(geo.H5 // 2, 2, geo.W5 // 2, 2).max((1, 3)); L = A.mean(-1)
    # the sun: the heading and height whose shadow map explains the photo best (downtown window)
    w = np.s_[250:1250, 150:1150]; g = hh[w] < 1.; best = None; Lw = np.log(L[w] + .01); Hw = H[w]
    for az in np.arange(140, 226, 8.):
        for el in (24, 29, 34, 40): m = cast(Hw, math.radians(az), math.radians(el), 2.); v = Lw[g & ~m].mean() - Lw[g & m].mean() if (g & m).sum() > 5e3 else 0; q = v * math.sqrt((g & m).mean() * (g & ~m).mean()); best = (q, az, el) if best is None or q > best[0] else best
    _, a0, e0 = best
    for az in np.arange(a0 - 6, a0 + 6.1, 2.):
        for el in np.arange(e0 - 4, e0 + 4.1, 2.): m = cast(Hw, math.radians(az), math.radians(el), 2.); v = Lw[g & ~m].mean() - Lw[g & m].mean(); q = v * math.sqrt((g & m).mean() * (g & ~m).mean()); best = (q, az, el) if q > best[0] else best
    _, az, el = best; say('sun of the photo: heading', az, 'height', el, 'contrast', round(float(best[0]), 2))
    # only what is solid throws a lasting shadow: the trees were half bare on the day of the flight
    r = np.asarray(shape.planes()[3]).reshape(geo.H5 // 2, 2, geo.W5 // 2, 2).min((1, 3)); solid = ndi.binary_opening((r < .12) & (hh > 2.), np.ones((4, 4))); solid = ndi.binary_dilation(solid, iterations=2) & (hh > 1.8); G_ = H - hh; HS = np.where(solid, H, G_)
    S = cast(HS, math.radians(az), math.radians(el)); soft = np.clip(ndi.gaussian_filter(S.astype(np.float32), 1.0), 0, 1); gr = hh < 1.
    k = np.array([np.median(A[gr & (soft < .02)][:, c]) / np.median(A[gr & (soft > .98)][:, c]) for c in range(3)]); say('shadow lift', k.round(2))
    lm, sm = np.log(np.median(L[gr & (soft < .02)])), np.log(np.median(L[gr & (soft > .98)])); dark = np.clip((lm - .35 * (lm - sm) - np.log(ndi.uniform_filter(L, 3) + 1e-4)) / (.4 * (lm - sm)), 0, 1); near = np.clip(ndi.uniform_filter(soft, 7) * 2.2, 0, 1)      # dark and where a shadow may be
    D = A * (1 + (k - 1) * (near * dark)[..., None]); S = (near * dark) > .5
    # slopes face the sun more or less: undo it for roofs
    gy, gx = np.gradient(ndi.gaussian_filter(H, 1.)); n = 1 / np.sqrt(1 + gx * gx + gy * gy); sd = (math.sin(az * math.pi / 180) * math.cos(math.radians(el)), math.sin(math.radians(el)), -math.cos(az * math.pi / 180) * math.cos(math.radians(el))); mu = np.clip((-gx * sd[0] + sd[1] - gy * sd[2]) * n, .12, 1); steep = (np.hypot(gx, gy) < 1.4) & (hh > 1.5) & ~S; D[steep] *= (((sd[1] * .82 + .18) / (mu[steep] * .82 + .18)) ** .8)[:, None]
    # one scale: clean concrete pavement is about 0.30, bright membrane 0.65
    ref = np.percentile(D[gr].mean(-1), 50); D = np.clip(D * (.155 / ref), 0, .85).astype(np.float32); say('median ground albedo set, 95 % roof', np.percentile(D[hh > 3].mean(-1), 95).round(2))
    # ---- cover: 0 asphalt, 1 paving, 2 grass, 3 soil / leaves / planting. Each kind learned from where OSM's surveyors drew it.
    from rasterio import features; from rasterio.transform import from_origin; tf = from_origin(F['x0'], F['z0'], 1, -1)
    ras = lambda gs: features.rasterize(gs, lum.shape, transform=tf, dtype=np.uint8) > 0 if gs else np.zeros(lum.shape, bool)
    lum = D.mean(-1); Sm = np.stack([ndi.median_filter(D[..., c], 3) for c in range(3)], -1); l3 = Sm.mean(-1) + 1e-3; X = np.stack([np.log(l3), (Sm[..., 1] - Sm[..., 0]) / l3, (Sm[..., 2] - Sm[..., 0]) / l3], -1); land, st = geo.elements('land'), geo.elements('street')
    ar = lambda f: [g for g in (geo.area(e) for e in land if e['type'] == 'way' and f(e['tags'])) if g is not None]; ln = lambda f, w: [LineString(geo.line(e)).buffer(w) for e in st if e['type'] == 'way' and len(geo.line(e)) > 1 and f(e['tags'])]
    T = [ras(ln(lambda t: t.get('highway') in ('residential', 'tertiary', 'secondary', 'primary') and t.get('surface') == 'asphalt', 2.)) | ras(ar(lambda t: t.get('amenity') == 'parking' and t.get('surface') == 'asphalt')), ras(ln(lambda t: t.get('footway') == 'sidewalk' and t.get('surface') == 'concrete', .6)), ras([g.buffer(-.8) for g in ar(lambda t: t.get('landuse') == 'grass' or t.get('leisure') == 'pitch' and t.get('surface') == 'grass')]), ras([g.buffer(-.6) for g in ar(lambda t: t.get('landuse') == 'flowerbed' or t.get('natural') == 'wood')])]
    pr = [.34, .30, .27, .09]; P_ = []
    for q, m in enumerate(T): m = m & gr & (soft < .02); v = X[m]; mu, C_ = np.median(v, 0), np.cov(v[np.abs(v - np.median(v, 0)).max(1) < 1.2].T) + np.eye(3) * 2e-3; d = X - mu; P_.append(np.log(pr[q]) - .5 * np.log(np.linalg.det(C_)) - .5 * np.einsum('...i,ij,...j->...', d, np.linalg.inv(C_), d)); say('  cover', q, int(m.sum()), mu.round(2))
    P_ = np.stack(P_); P_ = np.stack([ndi.uniform_filter(v, 3) for v in P_]); cov = P_.argmax(0).astype(np.uint8); own = [float((cov[m & gr & (soft < .02)] == q).mean()) for q, m in enumerate(T)]; say('  recognised', np.round(own, 2))
    np.save(p, D); np.save(geo.C + 'cover.npy', cov); np.save(geo.C + 'shadow.npy', S); say('cover shares on open ground', [round(float((cov[gr] == q).mean()), 2) for q in range(4)]); return D, cov
if __name__ == '__main__':
    D, cov = run(); Image.fromarray((srgb(np.clip(D * 1.6, 0, 1)) * 255).astype(np.uint8)).crop((250, 700, 1450, 1500)).save('D:/rally/Getaway/shots/delit.png'); pal = np.array([[70, 70, 75], [200, 195, 185], [60, 140, 50], [170, 120, 60]], np.uint8); Image.fromarray(pal[np.asarray(cov)]).crop((250, 700, 1450, 1500)).save('D:/rally/Getaway/shots/cover.png')
